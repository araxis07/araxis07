"""Collect one validated, public-only GitHub snapshot for both sites."""
import collections
import datetime as dt
import json
import os
from pathlib import Path
import subprocess
import sys
from urllib.parse import urlencode
from urllib.request import Request, urlopen
from zoneinfo import ZoneInfo

ROOT = Path(__file__).resolve().parents[1]
OWNER = 'araxis07'
API = 'https://api.github.com'

def get_json(url):
    headers = {'Accept': 'application/vnd.github+json', 'User-Agent': 'araxis07-profile-stats'}
    if os.environ.get('GITHUB_TOKEN'):
        headers['Authorization'] = 'Bearer ' + os.environ['GITHUB_TOKEN']
    with urlopen(Request(url, headers=headers), timeout=30) as res:
        return json.load(res)

def collect(today, fetch=get_json):
    path = ROOT / 'data/github-stats.json'
    snapshot = json.loads(path.read_text())
    listing = f'{API}/users/{OWNER}/repos?per_page=100'
    rows = []
    page = 1
    while True:
        batch = fetch(listing if page == 1 else f'{listing}&page={page}')
        if not isinstance(batch, list):
            raise ValueError('Invalid repository response')
        rows.extend(r for r in batch if not r['private'] and r['owner']['login'].lower() == OWNER)
        if len(batch) < 100:
            break
        page += 1
    if not rows or len({r['id'] for r in rows}) != len(rows):
        raise ValueError('Missing or duplicate repositories')
    snapshot['repositories'] = [
        dict(name=r['name'], full_name=r['full_name'], url=r['html_url'], private=False,
             fork=r['fork'], archived=r['archived'], language=r['language'], stars=r['stargazers_count'],
             forks=r['forks_count'], created_at=r['created_at'], updated_at=r['updated_at'],
             default_branch=r['default_branch']) for r in sorted(rows, key=lambda r:r['name'].lower())
    ]
    snapshot['sources']['repository_listing'] = listing
    for key, endpoint, query, field in [
        ('pull_requests', 'issues', 'is:pr', 'authored_public_pull_requests'),
        ('issues', 'issues', 'is:issue', 'authored_public_issues'),
        ('merged', 'issues', 'is:merged is:pr', 'merged_public_pull_requests'),
        ('commits', 'commits', f'author-date:{today.year}-01-01..{today}', 'public_commits_ytd'),
    ]:
        url = f'{API}/search/{endpoint}?' + urlencode({'q':f'author:{OWNER} {query} is:public','per_page':1})
        result = fetch(url)
        if result.get('incomplete_results') is not False or not isinstance(result.get('total_count'), int):
            raise ValueError(f'Incomplete {key} results')
        snapshot[field] = result['total_count']
        snapshot['sources'][key] = url
    if snapshot['merged_public_pull_requests'] > snapshot['authored_public_pull_requests']:
        raise ValueError('Inconsistent pull request counts')
    snapshot['snapshot_date'] = today.isoformat()
    snapshot['methodology']['commits'] = 'Public commits attributed to araxis07 in GitHub commit search for this calendar year. This count differs from the contributions calendar.'
    return snapshot

def save(snapshot):
    path = ROOT / 'data/github-stats.json'
    temporary = path.with_suffix('.tmp')
    temporary.write_text(json.dumps(snapshot, ensure_ascii=False, indent=2)+'\n')
    temporary.replace(path)
    repos = snapshot['repositories']
    languages = collections.Counter(r['language'] or 'Unclassified' for r in repos)
    summary = {k:snapshot[k] for k in ('owner','snapshot_date','authored_public_pull_requests',
               'authored_public_issues','merged_public_pull_requests','public_commits_ytd')}
    summary.update(total=len(repos), stars=sum(r['stars'] for r in repos),
                   languages=sorted(languages.items(), key=lambda p:(-p[1],p[0])))
    (path.parent/'public-summary.json').write_text(json.dumps(summary,ensure_ascii=False,indent=2)+'\n')

if __name__ == '__main__':
    save(collect(dt.datetime.now(ZoneInfo('Asia/Bangkok')).date()))
    subprocess.run([sys.executable, str(ROOT/'scripts/build_profile.py')], check=True)

