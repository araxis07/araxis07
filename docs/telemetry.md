# Public GitHub telemetry

The GitHub activity section displays a dated snapshot and a self-hosted bar chart with light and dark variants. It does not depend on an external badge or chart service.

## Scope and definitions

- Repository inventory: current publicly visible repositories owned by `araxis07`, including archived repositories and forks. Private and deleted repositories are absent.
- Primary languages: each repository contributes once under GitHub's `language` field. Shares use the full inventory as the denominator. Null language values appear as `Unclassified`. This measures repository shares, not code-byte shares or proficiency.
- Stars: sum of `stargazers_count` over the public inventory.
- Public PRs and issues authored: GitHub issue-search totals for `author:araxis07 is:public`, separately filtered with `is:pr` and `is:issue`.

Source URLs, per-repository rows and the snapshot date are stored in [github-stats.json](../data/github-stats.json). The initial snapshot was collected through the connected GitHub tools; the refresh script uses the equivalent public REST data.

## Refresh

Run with Python 3.9 or later:

```sh
python scripts/refresh_github_stats.py
```

The script retrieves the public repository inventory and public authored PR/issue totals, updates the snapshot date in Asia/Tokyo, and rebuilds the local README and SVGs. GitHub's unauthenticated API rate limits apply. The script does not push changes or install a scheduled workflow.

Edit the introduction, work, experience and skills directly in README.md. The build updates only the marked project map and activity blocks, plus the two chart files in `assets/work/`. The project map reads `data/system-map.json`. To rebuild from the stored data without network access:

```sh
python scripts/build_profile.py
```
