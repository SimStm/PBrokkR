---
type: Reference
title: OKF change bundles
description: Convention for knowledge/changes/.
tags: [changes, okf]
---

# OKF change bundles

```
knowledge/changes/<yyyy-MM-dd>/<feature-or-fix-name>/
  README.md      # summary, issues/tasks, affected repositories, product docs touched
  *.md           # optional: spec.md, plan.md, tasks.md, notes, measurements
```

1. One directory = one implementation set; follow-ups stay in the same directory.
2. Cross-repo work uses the same `<feature-or-fix-name>` in every repository.
3. Every file has OKF frontmatter (`type` required; `title`, `description`, `tags` preferred).
4. Link the bundle from `CHANGELOG.md`. Work before `2026-11-30` predates this convention: see `git log`.
