# Publishing

How a solution gets from a repo to integrators, with as few hand steps as possible.
(Not part of the site: `docs/` is the site.)

## The pieces

| What | Where | Who updates it |
|---|---|---|
| Solutions catalog | `docs/_data/catalog.yml` | you, when a solution is added, changes requirements or is retired |
| Solution pages | `docs/solutions/<id>.md` (setup and integration notes) + `docs/_layouts/solution.html` | you, rarely |
| Releases on the site | `docs/_data/releases.json` | the **Sync releases** workflow, nightly |
| "ACAP update" news items | `docs/_data/news.yml` | the workflow adds one per new release; you add other news |
| Download links | `acaps.json` in the stats repo, served by `dl.juhlin.me` | you, only for a new download id |
| Page views and events | Umami at stats.juhlin.me | automatic; event names in the stats README |

## Releasing a new version (in the solution's repo)

1. Build and test on a camera.
2. Create a GitHub release. Tag `vX.Y.Z`, assets named as the download id expects
   (`<Name>_latest_<arch>.eap` or the versioned pattern in `acaps.json`).
3. Write the release notes with the template below. They show on the solution page
   and the first lines become the news item, so the first line should say what changed
   for the integrator.

That's all. Downloads point at the new assets immediately. The site and news follow
within a day (or run **Actions > Sync releases > Run workflow** for now). A
pre-release is ignored by the site, so use one for testing.

### Release notes template

```markdown
<One sentence: what this release means for someone running it.>

### New
- <feature, in terms of what the integrator can now do>

### Changed for you
- <settings, events, MQTT topics or payloads, HTTP API, compatibility (AXIS OS, chips)>
- <"Nothing: drop-in upgrade" when that is true>

### Fixed
- <problem as the user saw it>
```

Skip empty sections. "Full Changelog" links alone tell an integrator nothing.

## Adding a solution

1. Release it on GitHub (above) and add a download id to `acaps.json` in the stats
   repo, then push. `dl` picks it up within an hour.
2. Add an entry to `docs/_data/catalog.yml` (fields are described at the top of the
   file) and create `docs/solutions/<id>.md` (copy another one).
3. Optional: write the article in `docs/_posts/` and list it under `posts`.

## A video or article

Every YouTube description starts the same way, so viewers land on the page that lets
them act:

```text
<What it does, one or two sentences.>

Install it: https://pandosme.github.io/solutions/<id>/
Article: https://pandosme.github.io/<post url>
Source: https://github.com/pandosme/<repo>

Personal work, not an Axis product.
```

Add the video id to the catalog entry (`video:`). The solution page then shows it.

## Following up

- Umami, filtered on the event property `solution`, shows how far visitors get on each
  solution page: view, video, Install seen, download click, then the server-side
  `download`.
- Once a quarter: look at the solutions with the most and the fewest downloads. Mark
  the ones nobody uses as `status: retired` (they leave the index), and give the top
  ones the next video.
