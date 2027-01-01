#!/usr/bin/env python3
"""Gifts version alignment check: version strings and change logs must agree.

Read-only. Run after tools/build.py and tools/check.py.
Fails if the version string differs across the data, built files and README,
or if the README change log and the chronology change log disagree.
"""
import json, pathlib, re, sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
D = json.load(open(ROOT / 'public' / 'data' / 'chronology.json', encoding='utf-8'))
M = json.load(open(ROOT / 'public' / 'data' / 'slice-manifest.json', encoding='utf-8'))
K = json.load(open(ROOT / 'public' / 'data' / 'slice.kissed-frogs.json', encoding='utf-8'))
page = (ROOT / 'public' / 'index.html').read_text(encoding='utf-8')
sw = (ROOT / 'public' / 'sw.js').read_text(encoding='utf-8')
readme = (ROOT / 'README.md').read_text(encoding='utf-8')

fails = []
v = D['version']
if not re.fullmatch(r'\d+\.\d+\.\d+', str(v)):
    fails.append(f'chronology version is not a semver string: {v!r}')

meta = re.search(r'<meta name="app-version" content="([^"]+)">', page)
found = {
    'slice-manifest.json': M.get('version'),
    'slice.kissed-frogs.json': K.get('version'),
    'public/index.html meta app-version': meta.group(1) if meta else None,
    'public/sw.js cache': (re.search(r'const CACHE="gifts-([^"]+)"', sw) or [None, None])[1],
}
for where, got in found.items():
    if got != v:
        fails.append(f'{where} version {got!r} does not match chronology version {v!r}')

page_versions = sorted(set(re.findall(r'Version (\d+\.\d+\.\d+)', page)))
if page_versions != [v]:
    fails.append(f'built page "Version ..." strings {page_versions} do not match {v!r}')

rows = re.findall(r'^\|\s*(\d+\.\d+\.\d+)\s*\|\s*(\d{4}-\d{2}-\d{2})\s*\|', readme, re.M)
cl = [(c['version'], c['date']) for c in D['changelog']]
if not cl or cl[0][0] != v:
    fails.append('chronology change log does not start with the current version')
if not rows or rows[0][0] != v:
    fails.append('README change log does not start with the current version')
if len(rows) != len(set(rows)):
    fails.append('README change log has duplicate version/date rows')
if len(cl) != len(set(cl)):
    fails.append('chronology change log has duplicate version/date entries')
if set(rows) != set(cl):
    only_readme = sorted(set(rows) - set(cl))
    only_chron = sorted(set(cl) - set(rows))
    fails.append(f'README and chronology change logs disagree; only README: {only_readme}; only chronology: {only_chron}')
for cv, cd in cl:
    if (cv, cd) not in rows:
        fails.append(f'change log entry {cv} ({cd}) missing or dated differently in README')

if fails:
    print('GIFTS ALIGNMENT CHECK FAILED')
    for f in fails:
        print('-', f)
    sys.exit(1)

versions = ', '.join(x[0] for x in cl)
print(f'gifts alignment ok: version {v} agrees across chronology.json, slice-manifest.json, '
      f'slice.kissed-frogs.json, public/index.html, public/sw.js and README.md; '
      f'change log versions agree: {versions}')
