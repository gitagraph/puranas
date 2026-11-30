# python3 src/grab.py <page_text_dump.json> <khanda> <chapter> : pull a worker's JSON block into src/<khanda>-NN_tr.json
import json, re, sys
dump, k, ch = sys.argv[1], sys.argv[2], int(sys.argv[3])
raw = open(dump).read()
try: raw = json.loads(raw)[0]['text']
except Exception: pass
for b in re.findall(r'json\n(\{"chapter".*?\]\})', raw, re.S):
    d = json.loads(b)
    if d['chapter'] != ch: continue
    for f in ('title_hi', 'title_en'):
        d[f] = re.sub(r'^(Chapter \d+|[^\s:]+ अध्याय)\s*:\s*', '', d[f])
    json.dump(d, open(f'src/{k}-{ch:02d}_tr.json', 'w'), ensure_ascii=False, indent=0)
    print(k, ch, len(d['verses']), d['title_en']); break
else: sys.exit(f'chapter {ch} not found')
