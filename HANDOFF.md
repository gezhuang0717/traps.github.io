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

## 29 December 2026 · [Heatmap iteration](README.md)

Branch baseline 18fb8fee7ca25e0225c8c454711b277f8cc368f8. Compared shared sources with main 04d59713e67b33b9849e0d2a957647977969a766. The template retains the translated mass-filter link. Run [the Node test](tests/periodic-heatmap.test.cjs) and node --check on all three changed scripts. Both passed locally. The chart template retains all 130 input, select, button and canvas tags. Browser rendering and deployment remain unchecked. Next run the [workflow](.github/workflows/hugo.yml) and the [manual checks](README.md) on [CoN_PT](https://gezhuang0717.github.io/traps.github.io/CoN_PT/).
