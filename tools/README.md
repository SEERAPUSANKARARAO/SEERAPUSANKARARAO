# Profile tooling

Everything visual in the profile is generated, so it stays consistent and is easy to change.

| File | Purpose |
|---|---|
| `theme.py` | Palette, type stacks and SVG helpers shared by every generator. Change a colour here and rebuild. |
| `build_assets.py` | Draws the hero banner, section bars, icons, skills panel, six project cards, two concept diagrams, buttons and the signature into `assets/`. |
| `generate_stats.py` | Reads the GitHub API and writes `assets/stats/*.svg` plus the "Recently pushed" table in `README.md`. |

```bash
python tools/build_assets.py      # no dependencies beyond the standard library
python tools/generate_stats.py    # needs $GITHUB_TOKEN or the gh CLI logged in
```

`.github/workflows/update-stats.yml` runs `generate_stats.py` daily and commits any change. If the
API call fails, the existing files are kept.

## Editing content

- **Project cards and skills:** edit `PROJECTS` and `ARSENAL` in `build_assets.py`, then rebuild.
- **Everything else:** edit `README.md` directly. Keep the `<!--RECENT_START-->` and `<!--RECENT_END-->` markers; the workflow rewrites what is between them.
- **Rule for new claims:** each skill, number or capability should be traceable to code or documentation in a repository.
