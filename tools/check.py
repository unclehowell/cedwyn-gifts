#!/usr/bin/env python3
"""Gifts flywheel check: run after every edit, before anything is called live.

Validates the catalogue slice against itself and the built page: row order,
record IDs, gift markers, holder names, counts quoted in the interpretation,
the slice manifest, the fallback redirect, and staleness of the review date.
"""
import collections, datetime, hashlib, json, pathlib, re, sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
D = json.load(open(ROOT / 'public' / 'data' / 'chronology.json', encoding='utf-8'))
page = (ROOT / 'public' / 'index.html').read_text(encoding='utf-8')
readme = (ROOT / 'README.md').read_text(encoding='utf-8')
fails = []

rows = D['rows']
sorts = [r['sort'] for r in rows]
if sorts != sorted(sorts) or len(set(sorts)) != len(sorts):
    fails.append('rows are not in unique chronological sort order')
for r in rows:
    if r.get('gift') not in (None, 'recorded', 'noprice', 'unchecked', 'none'):
        fails.append(f"bad gift marker on {r['sort']}: {r.get('gift')}")
    for h in r.get('band', []):
        if h not in D['holders']:
            fails.append(f"unknown holder {h} on {r['sort']}")
    if (not r['src'] and not r.get('ext_sources')) or any(not re.fullmatch(r'(EV|MR|MED)-\d{4}', s) for s in r['src']):
        fails.append(f"bad catalogue record IDs on {r['sort']}: {r['src']}")
    for field in ('date', 'event', 'title', 'custody', 'parcels', 'seen'):
        if not str(r.get(field, '')).strip():
            fails.append(f"empty {field} on {r['sort']}")

cnt = collections.Counter(r.get('gift') for r in rows)
if f"{cnt['unchecked']} grants" not in D['interpretation'] or f"{cnt['recorded']} transfers are recorded as gifts or estates" not in D['interpretation']:
    fails.append('interpretation does not quote the current unchecked count')
ids = sorted({s for r in rows for s in r['src']})

mp = ROOT / 'public' / 'data' / 'slice-manifest.json'
if not mp.exists():
    fails.append('slice manifest missing; run tools/build.py')
else:
    M = json.load(open(mp, encoding='utf-8'))
    raw = (ROOT / 'public' / 'data' / 'chronology.json').read_bytes()
    if M.get('catalogue_record_ids') != ids:
        fails.append('manifest catalogue IDs do not match the rows')
    if M.get('slice_sha256') != hashlib.sha256(raw).hexdigest():
        fails.append('manifest slice hash is stale; run tools/build.py')
    if M.get('version') != D['version'] or M.get('rows') != len(rows):
        fails.append('manifest version/row count does not match the data')

for needle in (f"Version {D['version']}", D['reviewed_as_of'], 'slice-manifest.json', 'id="q"'):
    if needle not in page:
        fails.append(f'built page is missing {needle!r}; run tools/build.py')
if '56 of 59' in readme.split('## Change log')[0] or page.count('56 of 59') > 1:
    fails.append('stale slot count 56 of 59 outside the change-log history')
if 'Tab agent' in readme or 'Tab agent' in page:
    fails.append('retired agent sign-off still present')
root_index = ROOT / 'index.html'
if not root_index.exists() or 'public/' not in root_index.read_text(encoding='utf-8'):
    fails.append('root index.html redirect to public/ missing (GitHub Pages fallback)')

reviewed = datetime.date.fromisoformat(D['reviewed_as_of'])
age = (datetime.date.today() - reviewed).days
if age > 45:
    fails.append(f'review is {age} days old; re-check rows against the catalogue and notes')

if fails:
    print('GIFTS CHECK FAILED')
    for f in fails:
        print('-', f)
    sys.exit(1)
print(f"gifts check ok: {len(rows)} rows, {len(ids)} catalogue records linked, "
      f"gift counts {dict(cnt)}, reviewed {D['reviewed_as_of']} ({age} days ago)")
