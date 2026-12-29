# Repository instructions

Read [README.md](README.md) and [HANDOFF.md](HANDOFF.md) before extending a feature. Check the latest main branch of **gezhuang0717/traps.github.io**. A checkout can have several remotes and a tracking branch unrelated to this site. Verify the destination and reconcile changes without resetting a dirty tree.

- Keep this repository limited to public website material. Keep private books, download links to private files, local paths, private research records and machine-specific logs out of the public tree.
- Maintain the existing six locales. Share validation and serialization in [figure-style.js](static/js/figure-style.js). Preserve CSV and TXT as the first choices and allow existing JSON files to reopen. Scientific data and uncertainties must be independent of drawing settings.
- Check every touched figure at its actual host and include a save, edit, load and comparison cycle. Keep the [Lab trail](layouts/_shortcodes/spectroscopy-games.html) in one place. Test answer locking and restart in [the game tests](tests/spectroscopy-games.test.cjs).
- Update the root README and every affected package README, these instructions and the handoff in the same delivery. Link changed sources, tests, current routes and evidence. Record the baseline, commands, results, open issues and next action. Use relative repository links. Preserve historical notes.
- Review the scoped diff before committing. For authorized releases, verify both the new GitHub commit and the live content. The [workflow](.github/workflows/hugo.yml) runs privacy, links, scientific tests and real browsers. Keep its non-cancelling queue and the pinned Studio manifest intact.

For the [periodic table](static/js/periodic-table.js), test independent heat and text properties with the [regression test](tests/periodic-heatmap.test.cjs). Preserve both element tables and check the [handoff](HANDOFF.md) before publishing.
