# Run from the repo root: python3 src/ingest.py <downloads_dir>
# Picks up <khanda>-NN.json bundles ({khanda,n,sa,tr}) saved from the source page,
# writes src/<khanda>-NN_sa.txt and _tr.json, then builds the chapter.
import json, os, re, subprocess, sys, glob
dl = sys.argv[1]
done = []
for f in sorted(glob.glob(os.path.join(dl, '*-[0-9][0-9].json'))):
    try: b = json.load(open(f, encoding='utf-8'))
    except Exception: continue
    if not isinstance(b, dict) or 'sa' not in b or 'tr' not in b: continue
    k, n = b['khanda'], int(b['n'])
    p = f'src/{k}-{n:02d}' if k != 'sati' else f'src/{n:02d}'
    if os.path.exists(p + '_tr.json'): continue
    tr = b['tr']
    if isinstance(tr, str):
        tr = re.sub(r'^\s*```(?:json)?\s*|\s*```\s*$', '', tr.strip())
        tr = json.loads(tr)
    for fld in ('title_hi', 'title_en'):
        tr[fld] = re.sub(r'^(Chapter \d+|[^\s:]+ अध्याय)\s*:\s*', '', tr.get(fld, ''))
    open(p + '_sa.txt', 'w', encoding='utf-8').write(b['sa'].strip() + '\n')
    json.dump(tr, open(p + '_tr.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=0)
    r = subprocess.run(['python3', 'src/build.py', k, str(n)], capture_output=True, text=True)
    print(f, '->', (r.stdout + r.stderr).strip().splitlines()[-1:])
    done.append(n)
print('ingested', done)
