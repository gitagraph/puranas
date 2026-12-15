# python3 src/mk.py <khanda> <n> < compact.txt   lines: T|hi|en  S|hi|en  @n|spk_hi|spk_en  n|hi|en
import sys,json,subprocess
k,n=sys.argv[1],int(sys.argv[2]); d={'chapter':n,'verses':[]}; sp={}
for l in sys.stdin.read().split('\n'):
    l=l.strip()
    if not l: continue
    a=l.split('|')
    if a[0]=='T': d['title_hi'],d['title_en']=a[1].strip(),a[2].strip()
    elif a[0]=='S': d['summary_hi'],d['summary_en']=a[1].strip(),a[2].strip()
    elif a[0].startswith('@'): sp[int(a[0][1:])]=(a[1].strip(),a[2].strip())
    else:
        v={'n':int(a[0]),'hi':a[1].strip(),'en':'|'.join(a[2:]).strip()}
        if v['n'] in sp: v['speaker_hi'],v['speaker_en']=sp[v['n']]
        d['verses'].append(v)
json.dump(d,open(f'src/{k}-{n:02d}_tr.json','w'),ensure_ascii=False,indent=0)
r=subprocess.run(['python3','src/build.py',k,str(n)],capture_output=True,text=True); print((r.stdout+r.stderr).strip()[-300:])
