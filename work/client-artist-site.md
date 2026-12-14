---
slug: client-artist-site
title: Website for a local artist
one_line: A local artist had no website. Now they own one.
dates: Built June 2026 · live since June 2026
status: live
role: Design, build, deploy
stack: []
order: 1
---

## The problem

A working local artist had no website. Everything lived on social platforms, with no single place that was theirs and nothing that would survive a platform changing its rules or an account going away. Booking inquiries had nowhere to land.

## What I built

I designed and built a one-page site around the music: a full-screen opening, the releases, and a direct way to reach the artist. It is deliberately one page, because an artist site that asks a visitor to navigate is a site that loses them.

I did the whole thing (design, build, and deploy onto the artist's own hosting) and locked down the parts of the platform that are exposed by default. I keep a versioned copy of the site and a written restore runbook, so it can be rebuilt from scratch if the host ever loses it.

The brief reached me secondhand, so the first thing I did was write down what I thought was asked for and get it confirmed before building anything.

## Result

Live on the artist's own domain. Built and maintained for the client. The client's name and site stay confidential here.

## Stack & implementation

A custom theme for a content management system, hand-written, with no page builder and no purchased template. Server-side templates with a hardened functions file.

Two things worth naming. The host serves pages through a full-page cache with a seven-day lifetime, so a deploy that skips the cache purge looks like it silently failed. The runbook makes that step explicit rather than institutional knowledge. And rather than editing theme files on a host where file editing is disabled, I built a small companion plugin that loads before everything else and redirects author-enumeration probes before anything else runs.

The source is a git repository with an installable release artifact, so a restore is an upload, not a rebuild.
