#!/usr/bin/env python3
"""Update the two data-backed sections of the hand-edited profile."""
from collections import Counter
from html import escape
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
ASSETS = ROOT / "assets" / "work"


def project_map(data):
    rows = []
    for branch in data["branches"]:
        projects = [
            f"[{p['name']}](https://github.com/araxis07/{p['repo']})"
            for p in branch["projects"]
        ]
        rows.append(f"- **{branch['label'].title()}** · " + " · ".join(projects))
    return "\n".join(rows)


def activity(data):
    repos = data["repositories"]
    counts = Counter(row["language"] or "Unclassified" for row in repos)
    languages = sorted(counts.items(), key=lambda item: (-item[1], item[0]))
    stats = (
        f"Public snapshot · **{data['snapshot_date']}**\n\n"
        f"Owned repositories: {len(repos)} · Stars: {sum(r['stars'] for r in repos)} · "
        f"Pull requests authored: {data['authored_public_pull_requests']} · "
        f"Issues authored: {data['authored_public_issues']}"
    )
    return stats, languages


def language_chart(languages, ink, accent, surface):
    rows = []
    for i, (language, count) in enumerate(languages):
        y = 49 + 27 * i
        bar = 158 * count / languages[0][1]
        rows.append(
            f'<text x="14" y="{y}">{escape(language)}</text>'
            f'<rect x="154" y="{y-9}" width="{bar:.1f}" height="7" rx="2" fill="{accent}"/>'
            f'<text x="350" y="{y}" text-anchor="end">{count}</text>'
        )
    height = 40 + 27 * len(rows)
    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 368 {height}" '
        f'width="368" height="{height}" role="img" aria-label="Repositories by primary language">\n'
        f'<rect width="100%" height="100%" rx="6" fill="{surface}"/>\n'
        f'<g font-family="system-ui, sans-serif" font-size="14" fill="{ink}">\n'
        '<text x="14" y="22" font-weight="600">Repositories by primary language</text>\n'
        + "\n".join(rows) + "\n</g>\n</svg>\n"
    )


def replace_section(text, name, body):
    start, end = f"<!-- {name} START -->", f"<!-- {name} END -->"
    if text.count(start) != 1 or text.count(end) != 1:
        raise ValueError(f"Expected one pair of {name} markers in README.md")
    before, section = text.split(start)
    _, after = section.split(end)
    return f"{before}{start}\n{body}\n{end}{after}"


def main():
    readme = ROOT / "README.md"
    projects = json.loads((ROOT / "data/system-map.json").read_text())
    snapshot = json.loads((ROOT / "data/github-stats.json").read_text())
    text = replace_section(readme.read_text(), "PROJECT MAP", project_map(projects))
    stats, languages = activity(snapshot)
    alt = escape(", ".join(f"{name}: {count}" for name, count in languages), quote=True)
    chart = (
        '<picture>\n  <source media="(prefers-color-scheme: dark)" '
        'srcset="assets/work/languages-dark.svg">\n'
        f'  <img src="assets/work/languages-light.svg" width="368" alt="Public repositories by primary language. {alt}">\n'
        '</picture>'
    )
    text = replace_section(text, "ACTIVITY", f"{stats}\n\n{chart}")
    ASSETS.mkdir(parents=True, exist_ok=True)
    for theme, ink, accent, surface in [
        ("light", "#562135", "#c3829e", "#ffe7de"),
        ("dark", "#ffe7de", "#e9b1cd", "#562135"),
    ]:
        (ASSETS / f"languages-{theme}.svg").write_text(language_chart(languages, ink, accent, surface))
    readme.write_text(text)


if __name__ == "__main__":
    main()
