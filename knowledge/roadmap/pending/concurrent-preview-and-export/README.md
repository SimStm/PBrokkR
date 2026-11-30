---
type: Concept
title: "Preview stays responsive during an export"
description: "Preview stays responsive during an export."
tags: [roadmap, concurrent-preview-and-export]
---

# Preview stays responsive during an export

**Status:** proposed · **Priority:** 3 · **Created:** 2026-11-30 · **Updated:** 2026-11-30 · **Depends on:** — · **Origin:** README "Known limitations" at the 2026-11-30 bootstrap

## What exists today

One `threading.Lock` in `AppState` serialises every run: a 2048 px export blocks the preview for about 5 s.

## Proposal

Run exports in a worker with their own cache and a job id (`POST /api/export` -> 202 + polling), keep the preview path on its own lock, and cancel a stale preview when a newer one arrives.

## Open questions

- Is a progress indicator for exports wanted?

## Draft acceptance

- A preview request during an export answers in preview time.
- Byte parity with the CLI still holds.
