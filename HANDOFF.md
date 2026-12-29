# Website handoff · 27 December 2026

[Overview](README.md) · [Agent instructions](AGENTS.md) · [Release checks](https://github.com/gezhuang0717/traps.github.io/actions/runs/52022088983)

## Current behavior

The figure change is [0a03bbf](https://github.com/gezhuang0717/traps.github.io/commit/0a03bbf2698067d6884c0f7546e098047a2925ad). The following Daily update 1e7d858 retains its files. Compare the latest main branch before editing. [Figure controls](static/js/figure-style.js) normalize a single settings object for CSV, TXT and optional JSON. Keep the schema identifier and field names stable. CSV includes a UTF-8 byte order mark on download. TXT uses tab-separated fields and also accepts name=value lines. Filename prefixes can contain commas, non-ASCII text and a literal equals sign. Invalid files should leave the last usable settings intact. A missing download helper produces a localized error.

| Entry | Source and checks | Expected behavior |
|---|---|---|
| [Mathieu in Lab](https://gezhuang0717.github.io/traps.github.io/lab/#rfq-workbench) | [Host](static/js/rfq-mathieu.js) · [Tests](tests/figure_style.test.cjs) | CSV and TXT first. JSON remains available. |
| [Nuclear chart](https://gezhuang0717.github.io/traps.github.io/lab/) | [Host](static/js/nuclide-chart.js) · [Layout](layouts/_shortcodes/nuclide-chart.html) | The chain panel omits JSON save but can read previous presets. |
| [Trail](https://gezhuang0717.github.io/traps.github.io/lab/#spectroscopy-trail) · [中文](https://gezhuang0717.github.io/traps.github.io/zh-hans/lab/#spectroscopy-trail) | [Questions](static/js/spectroscopy-games.js) · [Layout](layouts/_shortcodes/spectroscopy-games.html) · [Tests](tests/spectroscopy-games.test.cjs) | One instance per Lab page. The first selection counts. Eight correct answers yield 8/8. Restart returns 0/0. |

## Checks and next action

Run the following from the repository root with Node and Python 3.12 on PATH. The Python dependencies for the publication check are in the [workflow](.github/workflows/hugo.yml).

```sh
node --test tests/figure_style.test.cjs tests/spectroscopy-games.test.cjs
node --test tests/*.test.cjs
python tools/publish.py manuals
```

At the figure commit, all 22 focused checks passed. The full set passed in batches of 1,414 and 9. On volumes that write AppleDouble metadata, use a clean checkout for [catalogue checks](tests/chart_examples.test.cjs) so sidecar files are not treated as data. Do not edit pinned checks to accommodate local metadata. All 17 isolated browser file round trips across six locales passed. Both live game languages reached full score and reset.

For the next change, start on the Mathieu tab of the RFQ workbench. Set marker diameter to 7.2 px and filename prefix to “图, été”. Save each available format, change the marker to 9 and clear the prefix. Load each saved file in turn. Confirm 7.2 and the complete prefix return. Repeat with an invalid file, ensure the prior style survives, then check a mobile viewport. Confirm the current [deployment](https://github.com/gezhuang0717/traps.github.io/actions/workflows/hugo.yml) and compare the versioned script loaded by the live page to GitHub. Avoid assuming that a green unit-test job means Pages has refreshed.


## Italia Explorer V2 · 2026-12-29

[English post](content/en/posts/italia-explorer-v2.md) · [中文博文](content/zh/posts/italia-explorer-v2.md) · [FI](content/fi/posts/italia-explorer-v2.md) · [DE](content/de/posts/italia-explorer-v2.md) · [JA](content/ja/posts/italia-explorer-v2.md) · [FR](content/fr/posts/italia-explorer-v2.md)

[English route](https://gezhuang0717.github.io/traps.github.io/posts/italia-explorer-v2/) · [中文页面](https://gezhuang0717.github.io/traps.github.io/zh-hans/posts/italia-explorer-v2/) · [Publication checks](.github/workflows/hugo.yml) · [Runs](https://github.com/gezhuang0717/traps.github.io/actions/workflows/hugo.yml)

Baseline `effd89b47265f1b7c1ebc2c6dd9368b4117bf2f6`. Six articles link to one public guide. Anonymous `curl -qfsSL` checks returned HTTP 200 for the guide, illustration, museum record and four downloads. After deployment, verify the localized posts and blog indexes. Keep personal travel records outside this tree.

六个语种共用公开指南。指南、插画、馆藏资料与四份下载文件均已通过匿名访问检查。发布后核对各语种文章和博客索引，私人资料不入库。

## Prior README notes preserved for the publication check

## Figure settings and Spectroscopy Trail · 27 December 2026

[Lab · RFQ workbench](https://gezhuang0717.github.io/traps.github.io/lab/#rfq-workbench) · [Trail in English](https://gezhuang0717.github.io/traps.github.io/lab/#spectroscopy-trail) · [中文闯关](https://gezhuang0717.github.io/traps.github.io/zh-hans/lab/#spectroscopy-trail)

The shared [figure controls](static/js/figure-style.js) save appearance as **CSV or TXT**. JSON is optional. Reopening a style restores text sizes, marker diameter, line width, image width and filename prefix. Export measurements separately. The [eight teaching questions](static/js/spectroscopy-games.js) use local scoring and link to atomic and nuclear sources.

图形样式优先使用 CSV 或 TXT 保存，也可读取已有的 JSON。样式文件只包含外观设置，测量数据需要单独导出。光谱闯关包含八道教学题，答题后可查看解析和来源。

[Maintenance handoff](HANDOFF.md) · [Contributor instructions](AGENTS.md) · [Figure tests](tests/figure_style.test.cjs) · [Trail tests](tests/spectroscopy-games.test.cjs) · [Release workflow](.github/workflows/hugo.yml)


[EN](docs/website/REGISTER_EN.md) · [中文](docs/website/REGISTER_ZH.md)

**R144: Shell explorer** — [coverage and plotting guide](docs/nuclear-3d-studio/R144_SHELL_COVERAGE_AND_DEPLOYMENT_EN_ZH.md) · [editable recipes](static/data/examples/shell-workspace/recipes/).


The [README checks](tests/test_public_readme_contract.py) require a compact public introduction. Verify with `python -m pytest tests/test_public_readme_contract.py` before updating the index. The previous heading and all technical links remain above.
