"""Merge ChatGPT's entry/site records (schema gitagraph-tirth) into the map's data.json (28 Dec 2026)."""
import json, glob, os, sys
SRC = sys.argv[1] if len(sys.argv) > 1 else 'content'
seed = json.load(open('places_seed.json'))
E_ = {json.load(open(f))['id']: json.load(open(f)) for f in glob.glob(f'{SRC}/entry/*.json')}
S_ = {json.load(open(f))['id']: json.load(open(f)) for f in glob.glob(f'{SRC}/site/*.json')}
txt = lambda o: o.get('text') if isinstance(o, dict) and 'text' in o else o
ENT = {'mahakaleshwar': 'mahakala', 'grishneshwar': 'ghushmeshwar'}
for p in seed['jyotirlinga']:
    e = E_.get(ENT.get(p['id'], p['id']))
    if not e: continue
    cands = (e.get('identifications') or {}).get('candidates') or []
    sids = [c.get('siteId') for c in cands if c.get('siteId')] or [k for k in S_ if k.startswith(p['id'])]
    s = S_.get(sids[0]) if sids else None
    # every site of the entry comes from the site records: the first is the main pin, the rest are dashed second pins
    locs = [(sid, (S_.get(sid) or {}).get('location') or {}) for sid in sids]
    if locs and locs[0][1].get('lat') is not None:
        p['lat'], p['lon'] = locs[0][1]['lat'], locs[0][1]['lon']
    def where(sid, lang):
        a = (S_.get(sid) or {}).get('administration') or {}
        parts = [(a.get(k) or {}).get(lang) for k in ('locality', 'region')]
        return ', '.join(x for x in parts if x)
    if sids and all(where(x, 'en') for x in sids):
        p['place_hi'] = ' · '.join(where(x, 'hi') for x in sids)
        p['place_en'] = ' · '.join(where(x, 'en') for x in sids)
    alts = [(sid, l) for sid, l in locs[1:] if l.get('lat') is not None]
    if alts:
        p['alt'] = [[l['lat'], l['lon']] for sid, l in alts]
        p['altthumb'] = [f'img/{sid}-t.webp' for sid, l in alts]
        p['altname'] = [(S_.get(sid) or {}).get('name', {}).get('text') for sid, l in alts]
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
json.dump(seed, open('merged.json', 'w'), ensure_ascii=False)
print('merged', [p['id'] for p in seed['jyotirlinga'] if p.get('lead')])
