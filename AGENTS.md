# Repository instructions

Read [README.md](README.md) and [HANDOFF.md](HANDOFF.md) before extending a feature. Check the latest main branch of **gezhuang0717/traps.github.io**. A checkout can have several remotes and a tracking branch unrelated to this site. Verify the destination and reconcile changes without resetting a dirty tree.

- Keep this repository limited to public website material. Keep private books, download links to private files, local paths, private research records and machine-specific logs out of the public tree.
- Maintain the existing six locales. Share validation and serialization in [figure-style.js](static/js/figure-style.js). Preserve CSV and TXT as the first choices and allow existing JSON files to reopen. Scientific data and uncertainties must be independent of drawing settings.
- Check every touched figure at its actual host and include a save, edit, load and comparison cycle. Keep the [Lab trail](layouts/_shortcodes/spectroscopy-games.html) in one place. Test answer locking and restart in [the game tests](tests/spectroscopy-games.test.cjs).
- Update the root README and every affected package README, these instructions and the handoff in the same delivery. Link changed sources, tests, current routes and evidence. Record the baseline, commands, results, open issues and next action. Use relative repository links. Preserve historical notes.
- Review the scoped diff before committing. For authorized releases, verify both the new GitHub commit and the live content. The [workflow](.github/workflows/hugo.yml) runs privacy, links, scientific tests and real browsers. Keep its non-cancelling queue and the pinned Studio manifest intact.


## Italia Explorer V2 · 2026-12-29

[English post](content/en/posts/italia-explorer-v2.md) · [中文博文](content/zh/posts/italia-explorer-v2.md) · [FI](content/fi/posts/italia-explorer-v2.md) · [DE](content/de/posts/italia-explorer-v2.md) · [JA](content/ja/posts/italia-explorer-v2.md) · [FR](content/fr/posts/italia-explorer-v2.md)

[English route](https://gezhuang0717.github.io/traps.github.io/posts/italia-explorer-v2/) · [中文页面](https://gezhuang0717.github.io/traps.github.io/zh-hans/posts/italia-explorer-v2/) · [Publication checks](.github/workflows/hugo.yml) · [Runs](https://github.com/gezhuang0717/traps.github.io/actions/workflows/hugo.yml)

Baseline `effd89b47265f1b7c1ebc2c6dd9368b4117bf2f6`. Six articles link to one public guide. Anonymous `curl -qfsSL` checks returned HTTP 200 for the guide, illustration, museum record and four downloads. After deployment, verify the localized posts and blog indexes. Keep personal travel records outside this tree.

六个语种共用公开指南。指南、插画、馆藏资料与四份下载文件均已通过匿名访问检查。发布后核对各语种文章和博客索引，私人资料不入库。
