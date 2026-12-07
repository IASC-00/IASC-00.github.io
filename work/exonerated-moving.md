---
slug: exonerated-moving
title: Exonerated Moving & Logistics
one_line: Brand, imagery, and website for a new Philadelphia moving company built on second-chance hiring.
url: https://exoneratedmovers.com
dates: Built June 2026 · updated through July
status: live
role: Brand, imagery, build, deploy
stack: [WordPress, PHP, Custom theme, Responsive CSS]
order: 2
---

## The problem

A new Philadelphia moving and logistics company was starting from nothing: no name treatment, no colors, no photography, no website. It also had a harder problem than most new businesses. The company hires people coming out of incarceration, and that mission had to read as serious and dignified rather than as charity — to customers who mostly care whether their furniture arrives intact.

## What I built

I built the brand first, because the site could not be designed until the company knew what it looked like. That meant a color direction, typefaces, and a full set of imagery produced in-house rather than bought from a stock library, so the company did not look like every other moving company using the same three photos.

Then I designed and built the site and deployed it. The founder's own story runs on its own page, with the homepage leading into it — the mission gets room to be told properly instead of being compressed into a banner.

The version that is live is not the version I first shipped. After launch the owner and his business partner came back with a real list: different mission wording, a different set of company values, a reworked commitments section in their words rather than mine, and a request to move the founder's story onto its own page with the homepage leading into it. I made those changes and redeployed. Some of the copy on the site is theirs verbatim, because on the parts of the business they know better than I do, their wording was better than mine.

There is still an open list of things I am waiting on them for — real hours, confirmed services, testimonials — and the site says nothing I cannot support until those arrive.

## Result

Live and public since June 2026. Built and maintained for the client: a brand the company owns, a site that explains what it does and who it hires, and a quote request form.

## Stack & implementation

Custom WordPress theme, hand-built from a static source tree that a build script packages into an installable theme. No page builder.

The imagery was generated locally on my own hardware and then put through a grading pass I wrote, because the raw output has a flat, synthetic look that reads as fake to anyone paying attention. Composition-first prompting plus that pass is what got the images to a usable bar.

Two operational details that mattered more than the code: the host caches full pages aggressively, so same-filename asset swaps are invisible until the cache is purged — the build script now emits a version query string to force the update. And the theme deploys through an upload-and-replace flow, so I keep the source tree, the build script, and the packaged theme in one repository.
