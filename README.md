# traps.github.io

## Figure settings and Spectroscopy Trail · 27 December 2026

[Lab · RFQ workbench](https://gezhuang0717.github.io/traps.github.io/lab/#rfq-workbench) · [Trail in English](https://gezhuang0717.github.io/traps.github.io/lab/#spectroscopy-trail) · [中文闯关](https://gezhuang0717.github.io/traps.github.io/zh-hans/lab/#spectroscopy-trail)

The shared [figure controls](static/js/figure-style.js) save appearance as **CSV or TXT**. JSON is optional. Reopening a style restores text sizes, marker diameter, line width, image width and filename prefix. Export measurements separately. The [eight teaching questions](static/js/spectroscopy-games.js) use local scoring and link to atomic and nuclear sources.

图形样式优先使用 CSV 或 TXT 保存，也可读取已有的 JSON。样式文件只包含外观设置，测量数据需要单独导出。光谱闯关包含八道教学题，答题后可查看解析和来源。

[Maintenance handoff](HANDOFF.md) · [Contributor instructions](AGENTS.md) · [Figure tests](tests/figure_style.test.cjs) · [Trail tests](tests/spectroscopy-games.test.cjs) · [Release workflow](.github/workflows/hugo.yml)


[EN](docs/website/REGISTER_EN.md) · [中文](docs/website/REGISTER_ZH.md)

**R144: Shell explorer** — [coverage and plotting guide](docs/nuclear-3d-studio/R144_SHELL_COVERAGE_AND_DEPLOYMENT_EN_ZH.md) · [editable recipes](static/data/examples/shell-workspace/recipes/).

Personal academic site of Zhuang Ge, built with [Hugo](https://gohugo.io/). One set of content, three interchangeable themes.

| Theme | Config | Look |
|---|---|---|
| [Congo](https://github.com/jpanther/congo) | `sites/congo` | Light profile homepage, sapphire colours (same theme as mengkel.github.io) |
| [Blowfish](https://github.com/nunocoracao/blowfish) | `sites/blowfish` | Dark ocean scheme, gradient header, table of contents, recent posts |
| [PaperMod](https://github.com/adityatelange/hugo-PaperMod) | `sites/papermod` | Minimal profile card with buttons, auto light/dark |

Public source repository: <https://gezhuang0717.github.io>
Live website: <https://gezhuang0717.github.io>

## Structure

```
content/<language>/  public Markdown pages (en, zh, fi, de, ja, fr)
  _index.md         homepage bio
  research.md       research themes
  publications.md   publication list
  projects.md, talks.md, cv.md
  posts/            blog
assets/img/       profile image (processed by Congo/Blowfish)
static/img/       profile image (PaperMod); put cv.pdf in static/
site.yaml         public site configuration and theme choice
sites/<theme>/    generated theme configuration
themes/           git submodules (added by setup.sh)
```

## Local preview

Requires Hugo **extended** ≥ 0.163 and Git.

```bash
./setup.sh                                                   # once
hugo server --configDir sites/congo    --themesDir themes    # or blowfish / papermod
```

Open the local preview URL printed by Hugo.

## Publication

Validated changes to `main` automatically publish to GitHub Pages through `.github/workflows/hugo.yml`. The publishing workflow runs data, privacy and link checks before deployment. GitHub Pages must use **GitHub Actions** as its build source in repository Settings → Pages.

The selected theme is configured by `live_theme` in the public `site.yaml` (regenerate theme configurations before building).

## Common edits

- Bio: `content/<language>/_index.md`; headline and social links: edit the public `site.yaml`, then regenerate site configuration.
- Colours and theme selection: edit the public site/theme configuration; do not edit generated files by hand.
- Replace `assets/img/zhuang-ge.png` and `static/img/zhuang-ge.png` with a photo.
- Add a blog post in `content/<language>/posts/` using the existing public-content workflow.

## Nuclear Data Studio

See [feature coverage and release acceptance](docs/nuclear-3d-studio/FEATURE_ACCEPTANCE.md) and [numerical validation](docs/nuclear-3d-studio/CORE_VALIDATION.md). Full-precision ± display remains the default. The shared assets are pinned to the canonical scientific release. Browser validation gates the deployment.

## 2026-12-29 · Element heatmaps and chart controls / 元素热图与核素图控件

In Periodic table, choose **Colour by → Property heat map**. Automatic follows a numeric cell property and otherwise shows mass. Choose a specific heatmap property to keep the colours fixed while changing cell text. Try density with Cividis and atomic mass in the cells. Grey indicates unavailable data. The colour key reports the actual scale. The chart keeps its isotope jump table. Expand chain options to change series, filters and axes. Full precision is the initial AME display. Selecting official rounding requests the additional table.

在元素周期表中选择“着色方式 → 性质热图”。自动模式跟随格内的数值属性，非数值属性则按原子质量着色。也可固定热图属性，例如用 Cividis 显示密度，格内显示原子质量。灰色表示缺少数据。核素图保留同位素跳转表，展开链图选项可调整数据系列、筛选和坐标轴。AME 默认显示完整精度，勾选官方舍入值后再加载相应数据。

[Layout and colour calculations](static/js/periodic-table-core.js) · [Controls and exports](static/js/periodic-table.js) · [Chart](static/js/nuclide-chart.js) · [Template](layouts/_shortcodes/nuclide-chart.html) · [Styles](assets/css/custom.css) · [Theme](layouts/_partials/extend-head.html) · [Regression test](tests/periodic-heatmap.test.cjs)

Run `node tests/periodic-heatmap.test.cjs`. The branch checks cover 120 scale combinations and 116,820 computed layouts. Before release, build Hugo, inspect Fe and Og on phone, tablet and desktop in each host, then save, change and restore a setup and compare PNG/SVG with the screen. Check the first rounded-data request and both shortcut toggles.

已通过 120 组色标和 116,820 组布局计算测试。发布前仍须构建网站，实测各尺寸的 Fe 和 Og、设置保存与恢复、图片导出、舍入数据请求和两组快捷键。
