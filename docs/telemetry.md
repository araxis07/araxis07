# Public GitHub activity

The README and [portfolio](https://araxis07.github.io/#telemetry) share a dated set of public GitHub metrics. The [full snapshot](../data/github-stats.json) includes the source URLs. The [small summary](../data/public-summary.json) feeds the portfolio. Its built-in dated figures remain visible if the fetch fails.

## Counting rules

- Count current public repositories owned by `araxis07`, including forks and archives. Group each once by its GitHub primary language. Unclassified repositories count toward the total. Shares measure repository counts and say nothing about proficiency or lines of code.
- Group that same public set by the UTC year in `created_at`. Deleted or private repositories are excluded even for earlier years.
- Sum the current star counts of the public set.
- Count PRs and issues authored across public repositories using GitHub search. Count merged PRs as a subset of authored PRs.
- Count indexed public commits by author date, from January 1 through the snapshot date. GitHub search and the profile contribution calendar use different definitions.
- The seven featured projects are selected by hand. Their images and case studies are pinned to reviewed revisions.

## Refresh

The [GitHub Actions workflow](../.github/workflows/refresh-profile.yml) is scheduled for Mondays at 02:17 UTC (09:17 in Bangkok). It also supports manual runs. The job uses the repository token to fetch public data and commit only the regenerated files. Incomplete search results and duplicate repository IDs fail the job before publication.

Run locally with Python 3.9 or later and system timezone data. The first command needs network access. The second reproduces the profile using the stored data alone.

```sh
python3 scripts/refresh_github_stats.py
python3 scripts/build_profile.py
```

The local commands do not push changes. Edit the generator and the source data before rebuilding the README. Keep [system-map.json](../data/system-map.json) synchronized with the portfolio when adding projects.
