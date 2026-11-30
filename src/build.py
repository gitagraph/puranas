# Merge Sanskrit source (src/NN_sa.txt) + translation (src/NN_tr.json) + notes (src/NN_notes.json) -> data/shiv/sati/NN.json
import json, re, sys, os
D2A = str.maketrans('०१२३४५६७८९','0123456789')
SPK = {'सनत्कुमार उवाच':('सनत्कुमार ने कहा', 'Sanatkumara said'), 'नन्दिकेश्वर उवाच':('नंदिकेश्वर ने कहा', 'Nandikeshvara said'), 'ईश्वर उवाच':('ईश्वर ने कहा', 'The Lord said'), 'मुनय ऊचुः':('मुनियों ने कहा', 'The sages said'), 'मुनयः ऊचुः':('मुनियों ने कहा', 'The sages said'), 'विष्णुरुवाच':('विष्णु ने कहा', 'Vishnu said'), 'अच्युत उवाच':('अच्युत ने कहा', 'Achyuta said'), 'केतक उवाच':('केतकी ने कहा', 'Ketaki said'), 'ब्रह्मविष्णू ऊचतुः':('ब्रह्मा और विष्णु ने कहा', 'Brahma and Vishnu said'), 'ब्रह्माच्युतावूचतुः':('ब्रह्मा और विष्णु ने कहा', 'Brahma and Vishnu said'), 'ऋषय ऊचुः':('ऋषियों ने कहा', 'The sages said'), 'नारद उवाच':('नारद ने कहा','Narada said'),'सूत उवाच':('सूत ने कहा','Suta said'),'ब्रह्मोवाच':('ब्रह्मा ने कहा','Brahma said'),
       'पुरुष उवाच':('पुरुष ने कहा','The being said'),'शौनक उवाच':('शौनक ने कहा','Shaunaka said'),'ऋषय ऊचुः':('ऋषियों ने कहा','The sages said'),'धर्म उवाच':('धर्म ने कहा','Dharma said'),
       'शिव उवाच':('शिव ने कहा','Shiva said'),'काम उवाच':('काम ने कहा','Kama said'),'दक्ष उवाच':('दक्ष ने कहा','Daksha said'),'चञ्चुलोवाच':('चञ्चुला ने कहा','Chanchula said'),'बिन्दुग उवाच':('बिन्दुग ने कहा','Binduga said'),'ब्राह्मण उवाच':('ब्राह्मण ने कहा','The Brahmin said'),'पार्वत्युवाच':('पार्वती ने कहा','Parvati said'),'गिरिजोवाच':('गिरिजा ने कहा','Girija said'),'सन्ध्योवाच':('सन्ध्या ने कहा','Sandhya said'),'वसिष्ठ उवाच':('वसिष्ठ ने कहा','Vasishtha said'),'महेश्वर उवाच':('महेश्वर ने कहा','Maheshvara said'),'व्यास उवाच':('व्यास ने कहा','Vyasa said')}
def parse_sa(txt):
    lines=[l.strip() for l in txt.strip().split('\n') if l.strip()]
    title=lines[0].split('।')[1].strip()
    verses=[]; buf=[]; spk=None
    for l in lines[1:]:
        if re.fullmatch(r'[^॥।]+(वाच|ऊचुः|ऊचतुः|ूचतुः)\s*[।\-–]?\s*', l):
            spk=l.rstrip(' ।-–'); continue
        buf.append(l)
        m=re.search(r'॥\s*([०-९]+)\s*॥\s*$', l)
        if m:
            n=int(m.group(1).translate(D2A))
            text='\n'.join(buf); text=re.sub(r'\s*॥\s*[०-९]+\s*॥\s*$',' ॥',text)
            text=text.replace(' । ',' ।\n')
            v={'n':n,'sa':text}
            if spk: v['speaker_sa']=spk
            verses.append(v); buf=[]; spk=None
    return title, verses
def build(n):
    p=f'src/{K}-{n:02d}' if K!='sati' else f'src/{n:02d}'
    title, sa = parse_sa(open(p+'_sa.txt').read())
    tr=json.load(open(p+'_tr.json'))
    tv={v['n']:v for v in tr['verses']}
    ns=[v['n'] for v in sa]; assert ns==list(range(ns[0],ns[0]+len(sa))) and ns[0] in (0,1), 'sa numbering'
    assert set(tv)==set(v['n'] for v in sa), f'verse mismatch sa={len(sa)} tr={len(tv)}'
    out=[]
    for v in sa:
        t=tv[v['n']]; o={'n':v['n'],'sa':v['sa'],'hi':t['hi'],'en':t['en']}
        if 'speaker_sa' in v:
            o['speaker_sa']=v['speaker_sa']
            o['speaker_hi']=t.get('speaker_hi') or SPK.get(v['speaker_sa'],(v['speaker_sa'],v['speaker_sa']))[0]
            o['speaker_en']=t.get('speaker_en') or SPK.get(v['speaker_sa'],(v['speaker_sa'],v['speaker_sa']))[1]
        out.append(o)
    notes=json.load(open(p+'_notes.json')) if os.path.exists(p+'_notes.json') else {}
    d={'chapter':n,'title_sa':title,'title_hi':tr['title_hi'],'title_en':tr['title_en'],'summary_hi':tr['summary_hi'],'summary_en':tr['summary_en'],
       'verses':out,'notes':notes.get('notes',[]),'folds':notes.get('folds',[])}
    json.dump(d,open(f'shiv-{K}-{n:02d}.json','w'),ensure_ascii=False,indent=1)
    idx=json.load(open('shiv-index.json'))
    c=[k for k in idx['khandas'] if k['id']==K][0]['chapters'][n-1]; c['ready']=True; c['title_hi']=tr['title_hi']; c['title_en']=tr['title_en']
    json.dump(idx,open('shiv-index.json','w'),ensure_ascii=False,indent=1)
    # flag commentary-ish words
    bad=[v['n'] for v in out if re.search(r'teaches|lesson|in our lives|today we|सीख|शिक्षा देती',v['en']+v['hi'],re.I)]
    print(f'ch{n}: {len(out)} verses ok; speakers {sum(1 for v in out if "speaker_sa" in v)}; flagged {bad}')
K=sys.argv[1]
for a in sys.argv[2:]: build(int(a))
