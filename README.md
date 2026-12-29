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


## Italia Explorer V2 · 2026-12-29

[English post](content/en/posts/italia-explorer-v2.md) · [中文博文](content/zh/posts/italia-explorer-v2.md) · [FI](content/fi/posts/italia-explorer-v2.md) · [DE](content/de/posts/italia-explorer-v2.md) · [JA](content/ja/posts/italia-explorer-v2.md) · [FR](content/fr/posts/italia-explorer-v2.md)

[English route](https://gezhuang0717.github.io/traps.github.io/posts/italia-explorer-v2/) · [中文页面](https://gezhuang0717.github.io/traps.github.io/zh-hans/posts/italia-explorer-v2/) · [Publication checks](.github/workflows/hugo.yml) · [Runs](https://github.com/gezhuang0717/traps.github.io/actions/workflows/hugo.yml)

Baseline `effd89b47265f1b7c1ebc2c6dd9368b4117bf2f6`. Six articles link to one public guide. Anonymous `curl -qfsSL` checks returned HTTP 200 for the guide, illustration, museum record and four downloads. After deployment, verify the localized posts and blog indexes. Keep personal travel records outside this tree.

六个语种共用公开指南。指南、插画、馆藏资料与四份下载文件均已通过匿名访问检查。发布后核对各语种文章和博客索引，私人资料不入库。
