---
slug: demo-infrastructure
title: Hosting that stays up
one_line: I run my own hardened production server with automatic HTTPS and four apps that don't go down. The same setup I'd run for a client.
url: https://decipher.iswain.dev
extra_urls: [https://crm.iswain.dev, https://rag.iswain.dev, https://audit.iswain.dev]
dates: Built July 2026
status: live
role: Architecture, provisioning, deploy
stack: []
order: 4
---

## The problem

Software that is live is only useful if it stays live, and most cheap hosting quietly fails at exactly that. Platforms reclaim inactive services, credits run out, and free tiers put an application to sleep so the first visitor waits thirty seconds or gives up. You usually find out because someone tells you your site is down.

I learned this on my own applications (four of them went dark across three different platforms), and it is the same failure a small business hits when the person who set up their site is no longer around and something silently expires.

## What I built

Infrastructure I control, running four applications continuously.

Each one is isolated so a fault in one cannot touch the others. A single entry point handles the domains and renews the HTTPS certificates automatically, with no annual scramble over an expired certificate. Everything restarts by itself after a reboot or a crash, which means recovery does not depend on me being awake.

The server is closed to everything except the three ports it needs, with automatic security patching and automatic banning of repeated login attempts. Deploying an update is one command, so a change is never postponed because deploying is a chore.

## Result

Four applications running continuously, with no sleeping, no cold starts, and nothing that expires on a schedule I do not control. The whole thing runs for a fraction of what the equivalent managed platforms charge.

This is the part of the work that clients usually pay for after something has already broken. It is also exactly what an ongoing care arrangement covers: the site stays up, the certificates renew, the patches land, and nobody has to remember to check.

## Stack & implementation

A Linux server on a small cloud instance. A container orchestration file runs one service per application plus a web server with automatic HTTPS acting as a reverse proxy, which handles free certificates and maps each subdomain to its container. Containers are set to restart unless explicitly stopped, so the whole stack survives a reboot without intervention.

Hardening is a firewall limited to ports 22, 80, and 443, automatic banning of repeated failed logins, unattended upgrades, and key-only SSH with a dedicated deploy key, with no password authentication.

Secrets live in an environment file that is substituted at run time rather than in any image. One application keeps a named volume for its database; the rest are stateless and seed themselves on start, which means a rebuild is never a data-loss risk.

The honest tradeoff: this is one server with no redundancy, so a host failure takes all four demos down at once. For demo software that is the right trade. The alternative was four services that were already failing independently, and this one is cheaper and predictable.
