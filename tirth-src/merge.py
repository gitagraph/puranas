"""Merge ChatGPT's entry/site records (schema gitagraph-tirth) into the map's data.json (28 Dec 2026)."""
import json, glob, os, sys
SRC = sys.argv[1] if len(sys.argv) > 1 else '/mnt/user-data/uploads/gitagraph/puranas/tirth-src/phase0'
seed = json.load(open('data.json'))
E_ = {json.load(open(f))['id']: json.load(open(f)) for f in glob.glob(f'{SRC}/entry/*.json')}
S_ = {json.load(open(f))['id']: json.load(open(f)) for f in glob.glob(f'{SRC}/site/*.json')}
txt = lambda o: o.get('text') if isinstance(o, dict) and 'text' in o else o
for p in seed['jyotirlinga']:
    e = E_.get(p['id'])
    if not e: continue
    cands = (e.get('identifications') or {}).get('candidates') or []
    sids = [c.get('siteId') for c in cands if c.get('siteId')] or [k for k in S_ if k.startswith(p['id'])]
    s = S_.get(sids[0]) if sids else None
    p['lead'] = txt(e.get('lead'))
    p['story'] = [txt(x) for x in e.get('story', [])]
    if e.get('identifications', {}).get('assessment') and len(sids) > 1:
        p['story'].append(txt(e['identifications']['assessment']))
    if s:
        g = s.get('geography', {})
        p['geo'] = [txt(x) for k in ('landscape', 'waters', 'hills') for x in (g.get(k) or [])]
        p['hist'] = [{'when': h['when'], 'text': h['event']} for h in s.get('history', [])]
        p['visit'] = [txt(v) for v in s.get('visit', [])]
    seen, src = set(), []
    for r in e.get('sources', []) + (s.get('sources', []) if s else []):
        k = r.get('url') or r.get('title')
        if k not in seen: seen.add(k); src.append({'title': r.get('title'), 'url': r.get('url')})
    p['sources'] = src
json.dump(seed, open('data.json', 'w'), ensure_ascii=False)
print('merged', [p['id'] for p in seed['jyotirlinga'] if p.get('lead')])
