# traps.github.io

**R144: Shell coverage and publication repair** — [operator guide and validation](docs/nuclear-3d-studio/R144_SHELL_COVERAGE_AND_DEPLOYMENT_EN_ZH.md) · [mass-filter documentation](docs/nuclear-3d-studio/R141_MASS_FILTERS.md).

**R143: Shell explorer and shared physical gates** — [operator guide](docs/nuclear-3d-studio/R143_SHELL_GATE_WORKFLOW_EN_ZH.md) · [eight editable CSV/TXT recipes](static/data/examples/shell-workspace/recipes/).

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
