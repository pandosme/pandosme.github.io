---
layout: post
title: "Axis Device Data in Grafana"
date: 2026-12-10
categories: [ACAP]
excerpt: "Object paths, heatmaps, occupancy, counters and speed from Axis cameras in Grafana, using DataQ and dataq-store."
image: /assets/dataq-grafana-flow.jpg
---

Axis cameras know a lot about their scene: which objects pass, where they go, where they stop and how fast they move. This article shows how to get that data into Grafana dashboards with [DataQ](/acap/2025/01/18/DataQ.html) on the camera and [dataq-store](https://github.com/pandosme/dataq-store) on a Docker host. Everything in the video can be replicated with what is on GitHub.

{% include youtube.html id="85BxaNvoHGc" %}

<br/>

![DataQ Flow dashboard in Grafana](/assets/dataq-grafana-flow.jpg)

## How it fits together

```
Cameras (DataQ) ──MQTT──▶ broker ──▶ dataq-store ──▶ MongoDB
                                         │
                       Grafana ◀──REST───┘
```

1. **DataQ** runs on each camera and publishes object paths, scene snapshots and occupancy samples over MQTT.
2. **dataq-store** subscribes to the broker, stores the data in MongoDB and serves it read-only to Grafana through a REST API.
3. **Grafana** reads from the API and draws the dashboards.

Grafana cannot read MongoDB directly (the MongoDB datasource is Enterprise-only), which is why dataq-store has an API.

## The dashboards

dataq-store comes with ready-made dashboards in a Grafana folder called **DataQ**:

- **DataQ Flow:** paths drawn over the camera view, colored by label, with entry and exit points. A table counts objects per label and direction. Two heatmaps show where objects spend time (dwell) and where they move (placement). Camera, label, direction, minimum age and minimum dwell can be filtered.
- **Occupancy:** periodic occupancy averages by device, area, label and count mode.
- **Counter:** directional counts between named areas in a scene.
- **Speed:** maximum-speed distribution and speeding patterns.

## What you need

- Axis cameras with DataQ, publishing to an MQTT broker.
- A Docker host with Docker Compose v2 that can reach the broker.

The Compose stack brings its own MongoDB and Grafana with the dashboards, datasource and plugins already set up. It does not include an MQTT broker.

## Getting started

```bash
mkdir dataq-store && cd dataq-store
curl -fsSLO https://raw.githubusercontent.com/pandosme/dataq-store/main/docker-compose.yml
curl -fsSL https://raw.githubusercontent.com/pandosme/dataq-store/main/.env.example -o .env
chmod 600 .env
```

Set the broker address, the API token and the passwords in `.env` (every setting is explained in the file), then start the stack:

```bash
docker compose up -d --wait
```

Grafana is at `http://localhost:3300`. Cameras show up on their own when they first publish. Configuration, retention, remote access, backups and using a Grafana you already run are described in the [GitHub repository](https://github.com/pandosme/dataq-store).

## Air quality and device metrics

The video also shows air quality and device metrics in Grafana. That data does not go through dataq-store: it is collected by other agents and stored in InfluxDB, and Grafana reads it from there. Grafana can combine both sources in the same dashboards.

## Good to know

A busy camera produces about 1,700 paths per day, roughly 2 MB per camera per day before MongoDB compression, plus about 50 kB per snapshot. How long paths and snapshots are kept is set in `.env`. By default, Grafana and the API only listen on localhost. Put an HTTPS reverse proxy in front before you open them to other machines.
