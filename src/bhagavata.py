"""Bhagavata Purana, full text. python3 src/bhagavata.py 10 1 2 3
Joins src/bhagavata/SS-NN.txt (translation) with the Sanskrit into bhagavata-SS-NN.json and marks the chapter ready.
Text file lines:  S|summary_hi|summary_en   and   verse|hi|en.   Then run python3 build.py.
Sanskrit: sanskritdocuments.org text (Sahib45-here dataset), every verse compared letter by letter with GRETIL."""
import csv, json, re, sys, collections, urllib.request
from pathlib import Path
ROOT = Path(__file__).resolve().parent.parent
C = Path.home() / "bhp"; C.mkdir(exist_ok=True)
D = "https://raw.githubusercontent.com/Sahib45-here/Bhagavata-Puran-Sanskrit-Dataset-for-NLP/main/data/"
SRC = {"p.csv": D + "bhagavata_padas.csv", "sp.csv": D + "bhagavata_speakers.csv",
       "g.txt": "https://raw.githubusercontent.com/tokushige-koyasan/gretil-corpus/main/3_purana/sa_bhAgavatapurANa.txt"}
for n, u in SRC.items():
    if not (C / n).exists(): urllib.request.urlretrieve(u, C / n)
P, SP = collections.defaultdict(list), {}
for r in csv.DictReader(open(C / "p.csv", encoding="utf-8-sig")):
    P[int(r["canto"]), int(r["chapter"]), int(r["verse"])].append((int(r["pada"]), r["itrans"].strip(), r["sanskrit"].strip()))
for r in csv.DictReader(open(C / "sp.csv", encoding="utf-8-sig")):
    SP[int(r["canto"]), int(r["chapter"]), int(r["verse"])] = r["sanskrit"].strip(" ।|")
G, buf = {}, []
for l in open(C / "g.txt", encoding="utf-8"):
    l = l.strip().replace("&amp;", "&")
    if not l or re.match(r"BhP_\S+/0", l): continue
    if not buf or buf[-1] != l: buf.append(l)
    m = re.search(r"// BhP_(\d+)\.(\d+)\.(\d+)", l)
    if m:
        k = tuple(map(int, m.groups())); G[k] = (G.get(k, "") + " " + " ".join(buf)).strip(); buf = []
SPK = {"राजोवाच": ("राजा परीक्षित ने कहा", "King Parikshit said"), "शुक उवाच": ("शुकदेव ने कहा", "Shukadeva said"), "सूत उवाच": ("सूत ने कहा", "Suta said"),
       "वसुदेव उवाच": ("वसुदेव ने कहा", "Vasudeva said"), "देवक्युवाच": ("देवकी ने कहा", "Devaki said"), "भगवानुवाच": ("भगवान ने कहा", "The Lord said"),
       "नन्द उवाच": ("नंद ने कहा", "Nanda said"), "गर्ग उवाच": ("गर्ग ने कहा", "Garga said"),
       "नागपत्न्य ऊचुः": ("नाग की पत्नियों ने कहा", "The serpent's wives said"), "कालिय उवाच": ("कालिय ने कहा", "Kaliya said"), "ऋषिरुवाच": ("ऋषि ने कहा", "The sage said"),
       "बादरायणिरुवाच": ("शुकदेव ने कहा", "Shukadeva said"), "परीक्षिदुवाच": ("राजा परीक्षित ने कहा", "King Parikshit said"),
       "गोप्य ऊचुः": ("गोपियों ने कहा", "The gopis said"), "इन्द्र उवाच": ("इंद्र ने कहा", "Indra said"), "सुरभिरुवाच": ("सुरभि ने कहा", "Surabhi said"),
       "सैरन्ध्र्युवाच": ("त्रिवक्रा ने कहा", "Trivakra said"), "चाणूर उवाच": ("चाणूर ने कहा", "Chanura said"), "गोप्युवाच": ("गोपी ने कहा", "The gopi said"),
       "उद्धव उवाच": ("उद्धव ने कहा", "Uddhava said"), "रुक्मिण्युवाच": ("रुक्मिणी ने कहा", "Rukmini said"), "ब्राह्मण उवाच": ("ब्राह्मण ने कहा", "The brahmin said"),
       "बलराम उवाच": ("बलराम ने कहा", "Balarama said"), "यदुरुवाच": ("राजा यदु ने कहा", "King Yadu said"), "पिङ्गलोवाच": ("पिंगला ने कहा", "Pingala said"),
       "गजेन्द्र उवाच": ("गजेंद्र ने कहा", "Gajendra said"), "मैत्रेय उवाच": ("मैत्रेय ने कहा", "Maitreya said"), "विदुर उवाच": ("विदुर ने कहा", "Vidura said"),
       "देवा ऊचुः": ("देवताओं ने कहा", "The gods said"), "मुनय ऊचुः": ("मुनियों ने कहा", "The sages said"), "नारद उवाच": ("नारद ने कहा", "Narada said"),
       "ध्रुव उवाच": ("ध्रुव ने कहा", "Dhruva said"), "मनुरुवाच": ("मनु ने कहा", "Manu said"), "धनद उवाच": ("कुबेर ने कहा", "Kubera said"),
       "सुनन्दनन्दावूचतुः": ("सुनंद और नंद ने कहा", "Sunanda and Nanda said"),
       "ब्रह्मोवाच": ("ब्रह्मा ने कहा", "Brahma said"), "युधिष्ठिर उवाच": ("युधिष्ठिर ने कहा", "Yudhishthira said"), "प्रह्लाद उवाच": ("प्रह्लाद ने कहा", "Prahlada said"), "प्रह्राद उवाच": ("प्रह्लाद ने कहा", "Prahlada said"), "हिरण्यकशिपुरुवाच": ("हिरण्यकशिपु ने कहा", "Hiranyakashipu said"), "गुरुपुत्र उवाच": ("गुरु के पुत्र ने कहा", "The guru's son said"), "रुद्र उवाच": ("रुद्र ने कहा", "Rudra said"), "ऋषय ऊचुः": ("ऋषियों ने कहा", "The sages said"), "पितर ऊचुः": ("पितरों ने कहा", "The ancestors said"), "सिद्धा ऊचुः": ("सिद्धों ने कहा", "The siddhas said"), "विद्याधरा ऊचुः": ("विद्याधरों ने कहा", "The vidyadharas said"), "नागा ऊचुः": ("नागों ने कहा", "The serpents said"), "मनव ऊचुः": ("मनुओं ने कहा", "The Manus said"), "प्रजापतय ऊचुः": ("प्रजापतियों ने कहा", "The lords of creatures said"), "गन्धर्वा ऊचुः": ("गंधर्वों ने कहा", "The gandharvas said"), "चारणा ऊचुः": ("चारणों ने कहा", "The charanas said"), "यक्षा ऊचुः": ("यक्षों ने कहा", "The yakshas said"), "किम्पुरुषा ऊचुः": ("किंपुरुषों ने कहा", "The kimpurushas said"), "वैतालिका ऊचुः": ("वैतालिकों ने कहा", "The bards said"), "किन्नरा ऊचुः": ("किन्नरों ने कहा", "The kinnaras said"), "विष्णुपार्षदा ऊचुः": ("विष्णु के पार्षदों ने कहा", "Vishnu's attendants said"), "यम उवाच": ("यमराज ने कहा", "Yama said"), "दैत्यपुत्रा ऊचुः": ("दैत्य बालकों ने कहा", "The daitya boys said"), "शिव उवाच": ("शिव ने कहा", "Shiva said"),
       "गुरुरुवाच": ("गुरु बृहस्पति ने कहा", "The guru Brihaspati said"), "अदितिरुवाच": ("अदिति ने कहा", "Aditi said"), "कश्यप उवाच": ("कश्यप ने कहा", "Kashyapa said"),
       "बलिरुवाच": ("बलि ने कहा", "Bali said"), "शुक्र उवाच": ("शुक्राचार्य ने कहा", "Shukracharya said"), "विन्ध्यावलिरुवाच": ("विंध्यावलि ने कहा", "Vindhyavali said"),
       "विष्णुदूता ऊचुः": ("विष्णु के दूतों ने कहा", "Vishnu's messengers said"), "यमदूता ऊचुः": ("यमदूतों ने कहा", "Yama's messengers said"),
       "शङ्कर उवाच": ("शिव ने कहा", "Shiva said"), "अम्बरीष उवाच": ("अंबरीष ने कहा", "Ambarisha said"), "दुर्वासा उवाच": ("दुर्वासा ने कहा", "Durvasa said")}
SPV = {(4, 8, 65): ("राजा उत्तानपाद ने कहा", "King Uttanapada said"), (7, 10, 52): ("राजा युधिष्ठिर ने कहा", "King Yudhishthira said"), (8, 24, 46): ("राजा सत्यव्रत ने कहा", "King Satyavrata said")}   # speaker names that depend on the verse
MAP = [("R^i", "ṛ"), ("R^I", "ṝ"), ("L^i", "ḷ"), ("~N", "ṅ"), ("~n", "ñ"), ("Sh", "ṣ"), ("sh", "ś"), ("Th", "ṭh"), ("T", "ṭ"), ("Dh", "ḍh"), ("D", "ḍ"), ("N", "ṇ"),
       ("A", "ā"), ("I", "ī"), ("U", "ū"), ("M", "ṃ"), ("H", "ḥ"), (".a", "")]
def iast(s):
    s = s.replace("chCh", "\2").replace("Ch", "\3").replace("ch", "\1")
    for a, b in MAP: s = s.replace(a, b)
    return s.replace("\2", "cch").replace("\3", "ch").replace("\1", "c")
bare = lambda s: re.sub(r"[\s\-.]", "", s).replace("ṃ", "m")
FIX = json.loads((ROOT / "src/bhagavata/fixes.json").read_text(encoding="utf-8"))   # corrections to the Sanskrit source, by verse
def sanskrit(ref):
    L = P[ref]; g = re.sub(r"\s+", " ", re.sub(r"[/$&%*'’]", " ", re.sub(r"// BhP\S+ //", " ", G.get(ref, "")))).strip().lower()
    a, b = bare("".join(iast(t) for _, t, _ in L)), bare(g)
    fx = FIX.get(".".join(map(str, ref)), [])
    if a != b and not fx: print("DIFF", ref, "\n  itx", " / ".join(iast(t) for _, t, _ in L), "\n  gre", g)
    hy, n = set(), 0
    for ch in g:
        if ch == "-": hy.add(n)
        elif ch != " ": n += 1
    odd, pos, out = len(L) < 4 or all(p % 2 for p, _, _ in L), 0, []
    for i, (p, t, d) in enumerate(L):
        tw, dw = t.split(), d.split(); s = ""
        for j, x in enumerate(dw):
            s += x if not j or pos in hy else " " + x
            pos += len(bare(iast(tw[j]))) if j < len(tw) else 0
        if re.search(r"a[UI]", t) and not fx: print("HIATUS", ref, t, d)
        out.append(s + (" ॥" if i == len(L) - 1 else " ।" if odd or p % 2 == 0 else ""))
    s = "\n".join(out)
    for x, y in fx:
        assert x in s, (ref, x, s); s = s.replace(x, y)
    return s
def build(s, c):
    S, tr = None, {}
    for l in (ROOT / f"src/bhagavata/{s:02d}-{c:02d}.txt").read_text(encoding="utf-8").strip().split("\n"):
        k, h, e = l.split("|")
        if k == "S": S = (h, e)
        else: assert int(k) not in tr; tr[int(k)] = (h, e)
    ns = sorted(k[2] for k in P if k[:2] == (s, c))
    assert sorted(tr) == ns, (s, c, set(ns) ^ set(tr))
    V = []
    for n in ns:
        v = {"n": n, "sa": sanskrit((s, c, n)), "hi": tr[n][0], "en": tr[n][1]}
        if (s, c, n) in SP:
            x = SP[s, c, n]
            if x.startswith(("ॐ", "ओं")): v["sa"] = x.replace("ओं", "ॐ") + "\n" + v["sa"]   # a mantra, not a speaker
            else: h, e = SPV.get((s, c, n)) or SPK[re.sub(r"^श्री", "", x)]; v.update(speaker_sa=x, speaker_hi=h, speaker_en=e)
        V.append(v)
    ip = ROOT / "bhagavata-index.json"; idx = json.loads(ip.read_text(encoding="utf-8"))
    ch = idx["skandhas"][s - 1]["chapters"][c - 1]; ch["ready"] = True
    d = {"skandha": s, "chapter": c, "title_hi": ch["title_hi"], "title_en": ch["title_en"], "summary_hi": S[0], "summary_en": S[1], "verses": V}
    (ROOT / f"bhagavata-{s:02d}-{c:02d}.json").write_text(json.dumps(d, ensure_ascii=False, indent=1), encoding="utf-8")
    ip.write_text(json.dumps(idx, ensure_ascii=False, indent=1), encoding="utf-8")
    bad = [v["n"] for v in V if re.search(r"teaches|lesson|in our lives|today we|सीख|शिक्षा देती", v["en"] + v["hi"], re.I)]
    print(f"{s}.{c}: {len(V)} verses; flagged {bad}")
if __name__ == "__main__":
    for c in sys.argv[2:]: build(int(sys.argv[1]), int(c))
