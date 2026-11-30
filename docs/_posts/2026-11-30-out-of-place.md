---
layout: post
title: "Out of Place"
date: 2026-11-30
categories: [ACAP]
excerpt: "An ACAP that reports when something is left behind, taken away or moved, with a before and after image. Runs on the camera."
image: /assets/outofplace.png
---

**Out of Place** is an ACAP for Axis cameras that reports when something in the scene changes and stays changed: garbage dumped next to the bins, a cart left in an emergency exit, equipment taken from its shelf. Each change is reported once, with a crop of the change and the same crop of how the scene normally looks.

{% include get-acap.html dl="outofplace-aarch64|Out of Place (aarch64)" github="https://github.com/pandosme/OutOfPlace" note="Signed package for aarch64 cameras with AXIS OS 12.11 or later." %}

## Who it is for

Integrators who need to know that something is out of place within a minute or two, where a missed or extra report is not dangerous. Typical places are recycling and garbage rooms, emergency exits and corridors, loading docks, lobbies, shops and equipment rooms. It is not a certified safety or security system.

## How it works

The app learns the normal scene for 5 minutes and then compares each part of the picture with it. A change only counts if it started with movement, such as someone putting something down, and it is reported when it is at least as large as a minimum object size and has stayed still for a set time (60 seconds by default). About a minute later the change becomes part of the normal scene, so the next change is reported as well, for example when the dumped bags are collected.

The app detects changes in appearance. It does not recognise objects and uses no neural network. People and vehicles that the camera's object detection tracks are left out, and lights switched on and off, IR day/night switching, dusk and clouds are not reported.

![Out of Place Monitor page](/assets/outofplace-monitor.png)

The Monitor page shows the live view and the latest detections. In each detection, the left image is the change and the right image is the normal scene.

## Output

- **Camera event** *Out of Place: Change detected*, for camera rules such as recording, notifications or outputs.
- **MQTT**: one message per detection with the changed share of the area, the time and optional JPEG crops, plus a retained state topic.
- **HTTP API** for status, detections, images and settings.

## Good to know

Mount the camera firmly, since moving it requires relearning the scene. Objects that look like the background, or that are very small in the picture, can be missed. Test it on your own scene, by day and by night, before you rely on it. Setup and the MQTT topics are described in the [GitHub repository](https://github.com/pandosme/OutOfPlace).
