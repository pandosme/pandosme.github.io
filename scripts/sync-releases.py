#!/usr/bin/env python3
"""Sync GitHub releases of catalog solutions into the site.

Reads docs/_data/catalog.yml, fetches the latest releases of each entry's repo
(github.com/pandosme/<repo>), and writes:

  docs/_data/releases.json   {repo: [{tag, version, name, date, url, notes}]}, newest first
  docs/_data/news.yml        one "acap" news item per release not seen before

A release counts as new when its tag is not in the previous releases.json. On the
first run (no releases.json yet) only releases from the last 14 days are announced.
A release already announced by hand (same version and solution in news.yml) is
skipped. Drafts and pre-releases are ignored.

  GITHUB_TOKEN=... python3 scripts/sync-releases.py [--dry-run]

Exit code 0 always when the sync ran; the workflow commits only if files changed.
"""
import argparse
import datetime
import json
import os
import re
import sys
import urllib.request

import yaml

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CATALOG = os.path.join(ROOT, "docs", "_data", "catalog.yml")
RELEASES = os.path.join(ROOT, "docs", "_data", "releases.json")
NEWS = os.path.join(ROOT, "docs", "_data", "news.yml")
OWNER = "pandosme"
KEEP = 10               # releases kept per repo
FIRST_RUN_DAYS = 14     # first run: announce only releases this recent
NOTES_MAX = 6000        # characters of release notes kept for the page
NEWS_TEXT_MAX = 300     # characters of release notes used for the news item


def github(path):
    req = urllib.request.Request(f"https://api.github.com{path}", headers={
        "Accept": "application/vnd.github+json",
        "X-GitHub-Api-Version": "2022-11-28",
        "User-Agent": "pandosme-site-sync",
    })
    token = os.environ.get("GITHUB_TOKEN")
    if token:
        req.add_header("Authorization", f"Bearer {token}")
    with urllib.request.urlopen(req, timeout=30) as res:
        return json.load(res)


def fetch_releases(repo):
    out = []
    for r in github(f"/repos/{OWNER}/{repo}/releases?per_page=30"):
        if r.get("draft") or r.get("prerelease") or not r.get("published_at"):
            continue
        tag = r["tag_name"]
        out.append({
            "tag": tag,
            "version": re.sub(r"^[vV]", "", tag),
            "name": r.get("name") or tag,
            "date": r["published_at"][:10],
            "url": r["html_url"],
            "notes": (r.get("body") or "").replace("\r\n", "\n").strip()[:NOTES_MAX],
        })
    out.sort(key=lambda x: x["date"], reverse=True)
    return out[:KEEP]


def news_text(notes):
    """First real sentence(s) of the release notes, as one plain line."""
    lines = []
    for line in notes.splitlines():
        line = line.strip()
        if not line or line.startswith("#") or line.startswith("**Full Changelog"):
            continue
        line = re.sub(r"^[-*+]\s+", "", line)
        lines.append(line)
        if sum(len(x) for x in lines) > NEWS_TEXT_MAX:
            break
    text = " ".join(lines)
    if len(text) > NEWS_TEXT_MAX:
        text = text[:NEWS_TEXT_MAX].rsplit(" ", 1)[0] + " ..."
    return text or "New release."


def already_announced(items, solution, version):
    for it in items or []:
        if str(it.get("version", "")).lstrip("vV") != version:
            continue
        link = str(it.get("link", ""))
        title = str(it.get("title", "")).lower()
        post_slugs = [re.sub(r"^\d{4}-\d{2}-\d{2}-", "", p) for p in solution.get("posts", [])]
        if f"/solutions/{solution['id']}/" in link or solution["name"].lower() in title \
                or (solution.get("repo") or "~").lower() in title \
                or any(slug and slug in link for slug in post_slugs):
            return True
    return False


def yaml_str(s):
    return json.dumps(s, ensure_ascii=False)   # JSON strings are valid YAML scalars


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--dry-run", action="store_true", help="print, change nothing")
    args = ap.parse_args()

    catalog = yaml.safe_load(open(CATALOG, encoding="utf-8")) or []
    previous = json.load(open(RELEASES, encoding="utf-8")) if os.path.exists(RELEASES) else None
    first_run = previous is None
    previous = previous or {}

    releases, failed = {}, []
    for repo in sorted({s["repo"] for s in catalog if s.get("repo")}):
        try:
            releases[repo] = fetch_releases(repo)
        except Exception as e:  # keep what we had; one repo must not stop the rest
            print(f"{repo}: {e}", file=sys.stderr)
            failed.append(repo)
            releases[repo] = previous.get(repo, [])

    news_src = open(NEWS, encoding="utf-8").read()
    news_items = (yaml.safe_load(news_src) or {}).get("items", [])
    cutoff = (datetime.date.today() - datetime.timedelta(days=FIRST_RUN_DAYS)).isoformat()

    new_entries = []
    for s in catalog:
        repo = s.get("repo")
        if not repo or s.get("status") == "retired" or repo in failed:
            continue
        seen = {r["tag"] for r in previous.get(repo, [])}
        for r in releases.get(repo, []):
            if r["tag"] in seen or (first_run and r["date"] < cutoff):
                continue
            if already_announced(news_items, s, r["version"]):
                continue
            new_entries.append((r["date"], s, r))

    new_entries.sort(key=lambda x: x[0], reverse=True)
    block = ""
    for date, s, r in new_entries:
        block += (f"  - date: {date}\n"
                  f"    type: acap\n"
                  f"    title: {yaml_str(s['name'] + ' ' + r['version'])}\n"
                  f"    version: {yaml_str(r['version'])}\n"
                  f"    text: {yaml_str(news_text(r['notes']))}\n"
                  f"    link: /solutions/{s['id']}/\n\n")
        print(f"news: {s['name']} {r['version']} ({date})")

    releases_json = json.dumps(releases, indent=1, ensure_ascii=False, sort_keys=True) + "\n"
    if args.dry_run:
        print(f"{len(releases)} repos, {sum(len(v) for v in releases.values())} releases, "
              f"{len(new_entries)} news items (dry run, nothing written)")
        return

    with open(RELEASES, "w", encoding="utf-8") as f:
        f.write(releases_json)
    if block:
        m = re.search(r"^items:\s*\n", news_src, re.M)
        if not m:
            sys.exit("news.yml has no 'items:' line")
        news_src = news_src[:m.end()] + block + news_src[m.end():]
        yaml.safe_load(news_src)   # refuse to write a broken file
        with open(NEWS, "w", encoding="utf-8") as f:
            f.write(news_src)
    print(f"{len(releases)} repos synced, {len(new_entries)} news items added"
          + (f"; failed: {', '.join(failed)}" if failed else ""))


if __name__ == "__main__":
    main()
