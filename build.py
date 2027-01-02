import re
#!/usr/bin/env python3
"""Static, indexable pages for the Puranas reader (12 Dec 2026).

Reads shiv-index.json and shiv-<khanda>-NN.json and writes one plain HTML page per chapter,
in Hindi (/puranas/shiv-purana/...) and English (/puranas/en/shiv-purana/...), plus a page per
khanda, two home pages, sitemap.xml and 404.html. Run: python3 build.py
"""
import hashlib, json, html, re, time
from pathlib import Path

ROOT = Path(__file__).resolve().parent
SITE = "https://gitagraph.com/puranas/"
P = "shiv-purana"
# url slug, short Hindi name, short English name (as people search them)
KH = {
    "mahatmya": ("mahatmya", "माहात्म्य", "Mahatmya"),
    "vidyeshvara": ("vidyeshvara-samhita", "विद्येश्वर संहिता", "Vidyeshvara Samhita"),
    "srishti": ("srishti-khand", "रुद्र संहिता सृष्टि खंड", "Rudra Samhita Srishti Khand"),
    "sati": ("sati-khand", "रुद्र संहिता सती खंड", "Rudra Samhita Sati Khand"),
    "parvati": ("parvati-khand", "रुद्र संहिता पार्वती खंड", "Rudra Samhita Parvati Khand"),
    "kumara": ("kumara-khand", "रुद्र संहिता कुमार खंड", "Rudra Samhita Kumara Khand"),
    "yuddha": ("yuddha-khand", "रुद्र संहिता युद्ध खंड", "Rudra Samhita Yuddha Khand"),
    "shatarudra": ("shatarudra-samhita", "शतरुद्र संहिता", "Shatarudra Samhita"),
    "kotirudra": ("kotirudra-samhita", "कोटिरुद्र संहिता", "Kotirudra Samhita"),
    "uma": ("uma-samhita", "उमा संहिता", "Uma Samhita"),
    "kailasa": ("kailasa-samhita", "कैलास संहिता", "Kailasa Samhita"),
    "vayaviya1": ("vayaviya-samhita-purva", "वायवीय संहिता पूर्व भाग", "Vayaviya Samhita Purva Bhaga"),
    "vayaviya2": ("vayaviya-samhita-uttara", "वायवीय संहिता उत्तर भाग", "Vayaviya Samhita Uttara Bhaga"),
}
UI = {
    "hi": dict(name="शिव पुराण", ch="अध्याय", prev="← पिछला अध्याय", next="अगला अध्याय →", start="पढ़ना शुरू करें",
               cont="जहाँ छोड़ा था, वहाँ से पढ़ें", soon="जल्द", map="मानचित्र पर देखें", other="EN", eyebrow="पुराण · मूल और अनुवाद",
               suffix="संस्कृत श्लोक और हिंदी अर्थ", all="सभी अध्याय", home="शिव महापुराण",
               tag={"purana": "पुराण में", "tradition": "व्यापक परम्परा", "place": "आज वह स्थान"}),
    "en": dict(name="Shiv Purana", ch="Chapter", prev="← Previous", next="Next →", start="Start reading",
               cont="Continue where you left off", soon="soon", map="View on map", other="हिं", eyebrow="Puranas · text and translation",
               suffix="Sanskrit with English meaning", all="All chapters", home="Shiv Mahapurana",
               tag={"purana": "In the Purana", "tradition": "Wider tradition", "place": "The place today"}),
}
e = lambda s: html.escape(str(s or ""), quote=True)
T = lambda o, k, l: o.get(f"{k}_{l}") or o.get(f"{k}_en") or ""
pad = lambda n: f"{int(n):02d}"


def paras(s, cap=280):
    out, cur = [], ""
    for sent in re.split(r"(?<=[।.?!])\s+", (s or "").strip()):
        bits = re.split(r"(?<=;)\s+", sent) if len(sent) > 320 else [sent]
        for b in bits:
            if cur and len(cur) + len(b) > cap:
                out.append(cur); cur = b
            else:
                cur = (cur + " " + b).strip()
    if cur: out.append(cur)
    return out

def clip(s, n):
    s = re.sub(r"\s+", " ", str(s or "")).strip()
    return s if len(s) <= n else s[: n - 1].rsplit(" ", 1)[0] + "…"


def rel(lang, *parts):
    """path below /puranas/ for a page; Hindi is the main language"""
    return ("" if lang == "hi" else "en/") + "".join(p + "/" for p in parts)


# Book header (31 Dec): the Gitagraph mark is the one way back to the Library; the name beside it goes to the book's own home.
GG = ('<svg viewBox="0 0 120 120" width="28" height="28" aria-hidden="true" focusable="false"><rect class="bk" x="6" y="6" width="108" height="108" rx="26"/>'
      '<path class="ct" d="M87.49 38.1H74.86L75.07 98H73.99L65.47 92.5L65.9 38.1H45.82L46.04 75.87Q46.04 78.57 43.56 78.57Q41.83 78.57 39.08 76.84Q36.32 75.12 33.63 72.47Q30.93 69.83 29.09 66.97'
      'Q27.26 64.11 27.26 61.95Q27.26 60.98 27.9 60.22Q28.55 59.47 29.96 59.47H36.86L36.97 38.1H22.18L18.51 31.08V30H83.82L87.49 37.02Z"/><circle class="nd" cx="88.5" cy="33.6" r="11.5"/></svg>')
CSS_V = hashlib.md5((ROOT / "style.css").read_bytes()).hexdigest()[:10]   # the stylesheet link changes only when the file does
ICON = '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round"><circle cx="12" cy="12" r="4"/><path d="M12 2v2M12 20v2M4.9 4.9l1.4 1.4M17.7 17.7l1.4 1.4M2 12h2M20 12h2M4.9 19.1l1.4-1.4M17.7 6.3l1.4-1.4"/></svg>'



def _in_app(extra=""):
    """The script the online books carry for the Android app (granth-library/in_app.js)."""
    spec = __import__("importlib.util").util.spec_from_file_location("in_app", Path.home() / "Documents/gitagraph/granth-library/in_app.py")
    mod = __import__("importlib.util").util.module_from_spec(spec); spec.loader.exec_module(mod)
    return mod.tag(extra)

def og_image(path):
    """The share picture: a story's own, else its Purana's. Drawn by granth-library/og_cards.py into og/ (2 Jan 2027)."""
    bh, m = "bhagavata-purana" in path, re.search(r"/katha/([^/]+)/$", "/" + path)
    f = ROOT / "og" / (f"{'bhagavata' if bh else 'shiv'}-{m.group(1)}.jpg" if m else "x")
    if not f.exists():
        f = ROOT / "og" / ("bhagavata-purana.jpg" if bh else "shiv-purana.jpg")
    return (f'<meta property="og:image" content="{SITE}og/{f.name}?v={hashlib.md5(f.read_bytes()).hexdigest()[:10]}"><meta property="og:image:width" content="1200">'
            '<meta property="og:image:height" content="630"><meta name="twitter:card" content="summary_large_image">')


def page(lang, path, other_path, title, desc, body, crumbs, extra_ld=None):
    if len(desc) < 110 and "bhagavata" not in path:   # short search snippets get one sentence about the text (Bing, 28 Dec)
        desc = desc.rstrip(" .।") + ("। शिव पुराण, संस्कृत श्लोक और हिंदी अर्थ के साथ।" if lang == "hi" else ". The Shiv Purana in Sanskrit with English meaning.")
    depth = path.count("/")
    up = "../" * depth
    url, alt = SITE + path, SITE + other_path
    hi_url, en_url = (url, alt) if lang == "hi" else (alt, url)
    # language: saved choice (gg-lang, shared with the whole site) wins everywhere;
    # first-time visitors get English on hub pages; chapter/story pages from search keep their language
    hub = not re.search(r"/(\d+|katha/[^/]+)/$", "/" + path) or path.endswith("katha/")
    pref = f"""<script>(function(){{try{{var q=location.search;if(/[?&]app=1/.test(q))sessionStorage.setItem('gg-app','1');var m=q.match(/[?&]lang=(hi|en)/);if(m)localStorage.setItem('gg-lang',m[1]);var g=localStorage.getItem('gg-lang'),w=g||({'"en"' if hub else 'null'});if(w&&w!=='{lang}'&&!/bot|crawl|spider|slurp|lighthouse/i.test(navigator.userAgent))location.replace('{up}{other_path}'+location.hash)}}catch(e){{}}}})();</script>"""
    # inside the Android app: its theme as well (this reader keeps its own theme setting), and links back to its offline pages
    # (app 1.8 sends app=1 and does not carry the Puranas main page: for it the closing script points the mark to its Library and the name to this Purana's first page)
    inapp = _in_app("if(a=q.match(/[?&]theme=(dark|light)(&|$)/))L.setItem('theme',a[1]);")
    home18 = (up if lang == "hi" else up + "en/") or "./"   # this Purana's first page in this language
    ld = [{"@context": "https://schema.org", "@type": "BreadcrumbList", "itemListElement": [
        {"@type": "ListItem", "position": i + 1, "name": n, "item": SITE + p} for i, (n, p) in enumerate(crumbs)]}]
    if extra_ld:
        ld.append(extra_ld)
    return f"""<!DOCTYPE html>
<html lang="{lang}" data-theme="light">
<head>
<meta charset="utf-8">
{inapp}{pref}
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{e(title)}</title>
<meta name="description" content="{e(desc)}">
<link rel="canonical" href="{url}">
<link rel="alternate" hreflang="hi" href="{hi_url}">
<link rel="alternate" hreflang="en" href="{en_url}">
<link rel="alternate" hreflang="x-default" href="{hi_url}">
<meta property="og:type" content="article"><meta property="og:title" content="{e(title)}">
<meta property="og:description" content="{e(desc)}"><meta property="og:url" content="{url}"><meta property="og:site_name" content="Gitagraph">{og_image(path)}
<script>try{{document.documentElement.dataset.theme=localStorage.getItem('theme')||'light'}}catch(e){{}}</script>
<link rel="stylesheet" href="{up}fonts.css">
<link rel="stylesheet" href="{up}style.css?v={CSS_V}">
<script type="application/ld+json">{json.dumps(ld, ensure_ascii=False)}</script>
</head>
<body>
<header class="top">
  <a class="gg" href="{up}../library/" aria-label="Gitagraph Library" title="Gitagraph Library">{GG}</a>
  <a class="brand" href="{up}../library/puranas/">Puranas</a>
  <div class="ctrl">
    <a class="btn" id="lang" href="{up}{other_path}" hreflang="{'en' if lang == 'hi' else 'hi'}" aria-label="Language">{UI[lang]['other']}</a>
    <button id="theme" aria-label="Theme">{ICON}</button>
  </div>
</header>
<main id="app">
{body}
</main>
<script>
(function(){{var S={{get:function(k,d){{try{{return localStorage.getItem(k)||d}}catch(e){{return d}}}},set:function(k,v){{try{{localStorage.setItem(k,v)}}catch(e){{}}}}}};
document.getElementById('theme').onclick=function(){{var t=S.get('theme','light')==='light'?'dark':'light';S.set('theme',t);document.documentElement.dataset.theme=t}};
document.getElementById('lang').onclick=function(){{S.set('gg-lang','{'en' if lang == 'hi' else 'hi'}')}};
try{{if(sessionStorage.getItem('gg-app')==='1'){{document.querySelector('.gg').href='https://localhost/library/';document.querySelector('.brand').href='{home18}'}}}}catch(e){{}}
var here=document.body.getAttribute('data-last');if(here)S.set('last2',here);
var c=document.getElementById('cont');if(c){{var l=S.get('last2','');if(l){{c.href='{up}'+('{lang}'==='hi'?'':'en/')+l;c.textContent=c.getAttribute('data-cont')}}}}
}})();
</script>
<script type='module' src='https://static.cloudflareinsights.com/beacon.min.js' data-cf-beacon='{{"token": "5852937eae214157a2270e532146efed"}}'></script>
<script src="{up}../shared/share.js" defer></script>
</body>
</html>
"""


def note_html(n, lang):
    m = n.get("map")
    link = f'<div><a href="https://www.google.com/maps/search/?api=1&amp;query={html.escape(m)}" target="_blank" rel="noopener">{UI[lang]["map"]} ↗</a></div>' if m else ""
    return f'<aside class="note"><div class="tag">{UI[lang]["tag"].get(n.get("tag"), "")}</div><b>{e(T(n, "title", lang))}</b>{e(T(n, "text", lang))}{link}</aside>'


# home page order of the story cards: the most-searched first, then the rest in katha.json order
HOME_FIRST = ["ganesh-janm", "shiv-parvati-vivah", "12-jyotirlinga", "daksha-yagya-sati-dahan", "shivratri-vrat-katha"]
# the 12 Jyotirlingas as dots at their real positions (from the map page), for the map card
MAP_DOTS = ("<svg viewBox=\"0 0 100 100\" fill=\"currentColor\" aria-hidden=\"true\">" + "".join(f'<circle cx="{x}" cy="{y}" r="3.6"/>' for x, y in [
    (21, 45), (54, 67), (42, 36), (43, 40), (55, 5), (33, 53), (70, 28), (33, 50), (84, 31), (16, 39), (55, 95), (39, 50)]) + "</svg>")


def fest(st, lang):
    """A link from a story to its festival page on the main site (festivals-reader), when katha.json names one (1 Jan 2027)."""
    f = st.get("festival")
    if not f:
        return ""
    site = "../../../../" if lang == "hi" else "../../../../../"      # from <book>/katha/<slug>/ up to gitagraph.com/
    return f'<p><a class="pill ghost" href="{site}{"hi/" if lang == "hi" else ""}{f["path"]}">{e(f[lang])} →</a></p>'


def kcard(st, lang, href):
    svg = f'<svg viewBox="0 0 200 120" fill="currentColor" aria-hidden="true">{st["art"]}</svg>'
    return f'<a class="kcard" href="{href}" style="--c:{st["color"]}"><span class="kart">{svg}</span><b>{e(T(st, "title", lang))}</b></a>'


def katha_pages(idx, urls):
    """Famous stories (katha.json): one page per story naming it as people search for it, with the chapters that
    tell it, plus an index of all the stories. Hindi at shiv-purana/katha/<slug>/, English under en/ (28 Dec 2026)."""
    K = json.loads((ROOT / "katha.json").read_text(encoding="utf-8"))["stories"]
    kh = {k["id"]: k for k in idx["khandas"]}
    for lang in ("hi", "en"):
        L, oth = UI[lang], ("en" if lang == "hi" else "hi")
        home_rel, ip = rel(lang), rel(lang, P, "katha")
        rows = ""
        for st in K:
            sp = rel(lang, P, "katha", st["slug"])
            items, n_ch = "", 0
            for kid, a, b in st["chapters"]:
                k = kh[kid]; slug, sh_hi, sh_en = KH[kid]
                for c in k["chapters"]:
                    if not (a <= c["n"] <= b) or not c.get("ready"):
                        continue
                    d = json.loads((ROOT / f"shiv-{kid}-{pad(c['n'])}.json").read_text(encoding="utf-8"))
                    items += (f'<a href="../../{slug}/{c["n"]}/"><span class="num">{c["n"]}</span><span class="t">{e(T(d, "title", lang))}</span><span></span>'
                              f'<small>{e(sh_hi if lang == "hi" else sh_en)} · {e(clip(T(d, "summary", lang), 220))}</small></a>')
                    n_ch += 1
            t, alt = T(st, "title", lang), T(st, "alt", lang)
            svg = f'<svg viewBox="0 0 200 120" fill="currentColor" aria-hidden="true">{st["art"]}</svg>'
            body = (f'<div class="crumb"><a href="../">{"शिव पुराण की कथाएँ" if lang == "hi" else "Stories of the Shiv Purana"}</a><span>{n_ch} {L["ch"]}</span></div>'
                    f'<div class="khero" style="--c:{st["color"]}">{svg}</div><p class="eyebrow">{e(L["name"])}</p><h1>{e(t)}</h1><p class="lede">{e(T(st, "intro", lang))}</p>{fest(st, lang)}'
                    + (f'<p><a class="pill" href="{"../../../" if lang == "hi" else "../../../../"}tirth/">{"मानचित्र पर देखें →" if lang == "hi" else "See them on the map →"}</a></p>' if st["slug"] == "12-jyotirlinga" else "")
                    + f'<p class="label">{"इस कथा के अध्याय, श्लोक दर श्लोक" if lang == "hi" else "The chapters that tell it, shloka by shloka"}</p><div class="toc">{items}</div>')
            title = (f"{t}: शिव पुराण से ({alt}) | संस्कृत श्लोक और हिंदी अर्थ" if lang == "hi"
                     else f"{t} in the Shiv Purana ({alt}) | Sanskrit with English meaning")
            (ROOT / sp).mkdir(parents=True, exist_ok=True)
            (ROOT / sp / "index.html").write_text(page(lang, sp, rel(oth, P, "katha", st["slug"]), title, clip(T(st, "intro", lang), 158), body,
                                                       [(L["name"], home_rel), ("कथाएँ" if lang == "hi" else "Stories", ip), (t, sp)]), encoding="utf-8")
            urls.append(sp)
            rows += kcard(st, lang, f'{st["slug"]}/')
        body = (f'<div class="crumb"><a href="../../">{e(L["home"])}</a><span>{len(K)}</span></div><p class="eyebrow">{e(L["name"])}</p>'
                f'<h1>{"शिव पुराण की प्रमुख कथाएँ" if lang == "hi" else "The great stories of the Shiv Purana"}</h1><p class="lede">{"हर कथा के साथ वे अध्याय जिनमें वह कही गई है, श्लोक दर श्लोक।" if lang == "hi" else "Each story with the chapters that tell it, shloka by shloka."}</p><div class="kgrid">{rows}</div>')
        title = ("शिव पुराण की प्रमुख कथाएँ: गणेश जन्म, 12 ज्योतिर्लिंग और भी | मूल श्लोक और हिंदी अर्थ" if lang == "hi"
                 else "Stories of the Shiv Purana: Ganesha's birth, the 12 Jyotirlingas and more | Sanskrit with English")
        (ROOT / ip).mkdir(parents=True, exist_ok=True)
        (ROOT / ip / "index.html").write_text(page(lang, ip, rel(oth, P, "katha"), title,
            "शिव पुराण की प्रसिद्ध कथाएँ, हर कथा के अध्याय श्लोक दर श्लोक, हिंदी अर्थ के साथ।" if lang == "hi" else "The famous stories of the Shiv Purana, each with the chapters that tell it, shloka by shloka.",
            body, [(L["name"], home_rel), ("कथाएँ" if lang == "hi" else "Stories", ip)]), encoding="utf-8")
        urls.append(ip)


NB = "\u00a0"   # keeps a closing danda on the same line as its verse


def bhagavata_pages(urls):
    """Bhagavata Purana, stories first (29 Dec 2026): a home page and one page per story in bhagavata-katha.json.
    A chapter is live when bhagavata-index.json marks it "ready"; until then it shows "complete text coming"."""
    BP = "bhagavata-purana"
    idx = json.loads((ROOT / "bhagavata-index.json").read_text(encoding="utf-8"))
    K = json.loads((ROOT / "bhagavata-katha.json").read_text(encoding="utf-8"))["stories"]
    sk = {k["n"]: k for k in idx["skandhas"]}
    for lang in ("hi", "en"):
        hi, oth = lang == "hi", ("en" if lang == "hi" else "hi")
        name, ch_w, sk_w, v_w = ("भागवत पुराण", "अध्याय", "स्कंध", "श्लोक") if hi else ("Bhagavata Purana", "Chapter", "Skandha", "Verse")
        soon = "सम्पूर्ण पाठ जल्द" if hi else "Complete text coming"
        hp = rel(lang, BP)
        for st in K:
            sp = rel(lang, BP, "katha", st["slug"])
            t = T(st, "title", lang)
            svg = f'<svg viewBox="0 0 200 120" fill="currentColor" aria-hidden="true">{st["art"]}</svg>'
            verses = "".join(f'<div class="v"><div class="no">{sk_w} {a} · {ch_w} {b} · {v_w} {c}</div><div class="sa" lang="sa">{e(v["sa"]).replace(" ॥", NB + "॥").replace(" ।", NB + "।")}</div><div class="tr">{e(v[lang])}</div></div>'
                             for v in st["verses"] for a, b, c in [v["ref"]])
            items = ""
            for s, a, b in st["chapters"]:
                for c in sk[s]["chapters"]:
                    if a <= c["n"] <= b:
                        tag, small = (f'a href="../../skandha-{s}/{c["n"]}/"', "") if c.get("ready") else ('a class="soon"', f" · {soon}")
                        items += f'<{tag}><span class="num">{c["n"]}</span><span class="t">{e(T(c, "title", lang))}</span><span></span><small>{e(T(sk[s], "title", lang))}{small}</small></a>'
            body = (f'<div class="crumb"><a href="../../">{name}</a></div><div class="khero" style="--c:{st["color"]}">{svg}</div><p class="eyebrow">{name}</p>'
                    f'<h1>{e(t)}</h1><p class="lede">{e(T(st, "intro", lang))}</p>{fest(st, lang)}'
                    f'<p class="label">{"मुख्य श्लोक" if hi else "Key verses"}</p>{verses}'
                    f'<p class="label">{"यह कथा इन अध्यायों में है" if hi else "The chapters that tell it"}</p><div class="toc">{items}</div>')
            (ROOT / sp).mkdir(parents=True, exist_ok=True)
            (ROOT / sp / "index.html").write_text(page(lang, sp, rel(oth, BP, "katha", st["slug"]), f'{T(st, "seo", lang)} | {name}',
                clip(T(st, "intro", lang), 158), body, [(name, hp), (t, sp)]), encoding="utf-8")
            urls.append(sp)
        # full text: a page per skandha that has a finished chapter, and a page per finished chapter
        for k in idx["skandhas"]:
            ready = {c["n"] for c in k["chapters"] if c.get("ready")}
            if not ready:
                continue
            sn, seg = k["n"], f"skandha-{k['n']}"
            kp, kt = rel(lang, BP, seg), T(k, "title", lang)
            crumbs = [(name, hp), (kt, kp)]
            rows = "".join((f'<a href="{c["n"]}/"><span class="num">{c["n"]}</span><span class="t">{e(T(c, "title", lang))}</span><span></span></a>' if c["n"] in ready else
                            f'<a class="soon"><span class="num">{c["n"]}</span><span class="t">{e(T(c, "title", lang))}</span><span class="badge">{UI[lang]["soon"]}</span></a>') for c in k["chapters"])
            body = (f'<div class="crumb"><a href="../">{name}</a><span>{len(k["chapters"])} {"अध्याय" if hi else "chapters"}</span></div><p class="eyebrow">{name}</p><h1>{e(kt)}</h1><div class="toc">{rows}</div>')
            (ROOT / kp).mkdir(parents=True, exist_ok=True)
            (ROOT / kp / "index.html").write_text(page(lang, kp, rel(oth, BP, seg),
                f"भागवत पुराण {kt}: अध्याय सूची | संस्कृत श्लोक और हिंदी अर्थ" if hi else f"Bhagavata Purana {kt}: chapters | Sanskrit with English meaning",
                clip((f"भागवत पुराण {kt} के अध्याय, हर श्लोक संस्कृत और हिंदी अर्थ के साथ: " if hi else f"Chapters of the Bhagavata Purana, {kt}, each verse in Sanskrit with English: ")
                     + "; ".join(T(c, "title", lang) for c in k["chapters"] if c["n"] in ready), 158), body, crumbs), encoding="utf-8")
            urls.append(kp)
            for n in sorted(ready):
                d = json.loads((ROOT / f"bhagavata-{sn:02d}-{n:02d}.json").read_text(encoding="utf-8"))
                t, cp = T(d, "title", lang), rel(lang, BP, seg, str(n))
                vs = "".join((f'<span class="speaker">{e(T(v, "speaker", lang))}</span>' if v.get("speaker_en") else "")
                             + f'<div class="v" id="v{v["n"]}"><div class="no">{v["n"]}</div><div class="sa" lang="sa">{e(v["sa"]).replace(" ॥", NB + "॥").replace(" ।", NB + "।")}</div><div class="tr">{e(v[lang])}</div></div>' for v in d["verses"])
                pa = f'<a href="../{n - 1}/">{UI[lang]["prev"]}</a>' if n - 1 in ready else ""
                na = f'<a class="next" href="../{n + 1}/">{UI[lang]["next"]}</a>' if n + 1 in ready else ""
                body = (f'<div class="crumb"><a href="../">{name} · {e(kt)}</a><span>{ch_w} {n} / {len(k["chapters"])}</span></div><p class="chnum">{sn}.{n}</p><h1>{e(t)}</h1>'
                        f'<div class="sub">' + "".join(f"<p>{e(x)}</p>" for x in paras(T(d, "summary", lang))) + f'</div>{vs}<nav class="pager"><span>{pa}</span><span>{na}</span></nav>')
                title = f"भागवत पुराण स्कंध {sn} अध्याय {n}: {t} | संस्कृत श्लोक और हिंदी अर्थ" if hi else f"Bhagavata Purana Skandha {sn} Chapter {n}: {t} | Sanskrit with English meaning"
                desc = clip(T(d, "summary", lang), 158)
                art = {"@context": "https://schema.org", "@type": "Article", "headline": clip(title, 110), "description": desc, "inLanguage": lang, "url": SITE + cp,
                       "isPartOf": {"@type": "Book", "name": "Bhagavata Purana"}, "publisher": {"@type": "Organization", "name": "Gitagraph", "url": "https://gitagraph.com/"}}
                (ROOT / cp).mkdir(parents=True, exist_ok=True)
                (ROOT / cp / "index.html").write_text(page(lang, cp, rel(oth, BP, seg, str(n)), title, desc, body, crumbs + [(f"{ch_w} {n}", cp)], art), encoding="utf-8")
                urls.append(cp)
        cards = "".join(kcard(st, lang, f'katha/{st["slug"]}/') for st in K)
        rows = ""
        for k in idx["skandhas"]:
            live = any(c.get("ready") for c in k["chapters"])
            tag, go = (f'a href="skandha-{k["n"]}/"', ("पढ़ें" if hi else "Read") + " →") if live else ('a class="soon"', "जल्द" if hi else "soon")
            rows += f'<{tag}><b>{e(T(k, "title", lang))}</b><small>{len(k["chapters"])} {"अध्याय" if hi else "chapters"}</small><span class="go">{go}</span></a>'
        body = (f'<p class="eyebrow">{UI[lang]["eyebrow"]}</p><h1>{e(T(idx, "title", lang))}</h1><p class="lede">{e(T(idx, "about", lang))}</p>'
                f'<div class="kgrid">{cards}</div><h2 class="label">{UI[lang]["all"]}</h2><div class="khandas">{rows}</div>')
        title = "भागवत पुराण की कथाएँ: श्रीकृष्ण जन्म, पूतना वध और भी | मूल श्लोक और हिंदी अर्थ" if hi else "Bhagavata Purana stories: the birth of Krishna, Putana and more | Sanskrit with English"
        desc = ("श्रीमद्भागवत महापुराण की प्रसिद्ध कथाएँ: हर कथा का सार, मुख्य संस्कृत श्लोक हिंदी अर्थ के साथ, और वह स्कंध और अध्याय जहाँ वह आती है।" if hi
                else "The great stories of the Bhagavata Purana, each with a summary, key Sanskrit verses with English meaning, and the skandha and chapter it comes from.")
        (ROOT / hp).mkdir(parents=True, exist_ok=True)
        (ROOT / hp / "index.html").write_text(page(lang, hp, rel(oth, BP), title, desc, body, [(name, hp)]), encoding="utf-8")
        urls.append(hp)


def main():
    idx = json.loads((ROOT / "shiv-index.json").read_text(encoding="utf-8"))
    urls, n_ch = [], 0
    stories = json.loads((ROOT / "katha.json").read_text(encoding="utf-8"))["stories"]
    assert set(HOME_FIRST) <= {st["slug"] for st in stories}
    stories.sort(key=lambda st: HOME_FIRST.index(st["slug"]) if st["slug"] in HOME_FIRST else len(HOME_FIRST))
    for lang in ("hi", "en"):
        L, oth = UI[lang], ("en" if lang == "hi" else "hi")
        # home: the stories first, then the map, then the full text as one row per khanda (28 Dec)
        cards = "".join(kcard(st, lang, f'{P}/katha/{st["slug"]}/') for st in stories)
        rows, first = "", None
        for k in idx["khandas"]:
            slug = KH[k["id"]][0]
            ready = [c for c in k["chapters"] if c.get("ready")]
            if not ready:
                continue
            first = first or f"{P}/{slug}/{ready[0]['n']}/"
            rows += (f'<a href="{P}/{slug}/"><b>{e(T(k, "title", lang))}</b><small>{len(ready)} {"अध्याय" if lang == "hi" else "chapters"}</small>'
                     f'<span class="go">{"पढ़ें" if lang == "hi" else "Read"} →</span></a>')
        tirth = ("" if lang == "hi" else "../") + "tirth/"
        map_t = "१२ ज्योतिर्लिंग का मानचित्र" if lang == "hi" else "Map of the 12 Jyotirlingas"
        body = (f'<p class="eyebrow">{L["eyebrow"]}</p><h1>{e(T(idx, "title", lang))}</h1><p class="lede">{e(T(idx, "about", lang))}</p>'
                f'<div class="pills"><a class="pill" id="cont" data-cont="{L["cont"]} →" href="{first}">{L["start"]} →</a>'
                f'<a class="pill ghost" href="{P}/katha/">{"प्रमुख कथाएँ" if lang == "hi" else "The great stories"} →</a>'
                f'<a class="pill ghost" href="{tirth}">{map_t} →</a></div>'
                f'<div class="kgrid">{cards}</div>'
                f'<a class="mapcard" href="{tirth}">{MAP_DOTS}<b>{map_t}</b><span class="go">→</span></a>'
                f'<h2 class="label">{L["all"]}</h2><div class="khandas">{rows}</div>')
        # old links were #/shiv/<khanda>/<n>: send them to the new page
        body += "<script>(function(){var m=location.hash.match(/^#\\/shiv\\/(\\w+)\\/(\\d+)/),s=" + json.dumps({k: v[0] for k, v in KH.items()}) + ";if(m&&s[m[1]])location.replace('" + P + "/'+s[m[1]]+'/'+m[2]+'/')})()</script>"
        home_rel = rel(lang)
        title = ("शिव पुराण: संपूर्ण शिव महापुराण संस्कृत श्लोक, हिंदी अर्थ के साथ" if lang == "hi"
                 else "Shiv Purana: the complete Shiv Mahapurana in Sanskrit with English meaning")
        desc = ("शिव महापुराण आरम्भ से, अध्याय दर अध्याय: हर मूल संस्कृत श्लोक के नीचे उसका हिंदी अर्थ। माहात्म्य, विद्येश्वर संहिता और रुद्र संहिता।" if lang == "hi"
                else "The Shiv Mahapurana from the beginning, chapter by chapter: every Sanskrit shloka with its English meaning. Mahatmya, Vidyeshvara Samhita and Rudra Samhita.")
        (ROOT / home_rel).mkdir(parents=True, exist_ok=True)
        (ROOT / home_rel / "index.html").write_text(page(lang, home_rel, rel(oth), title, desc, body, [(L["name"], home_rel)]), encoding="utf-8")
        urls.append(home_rel)
        for k in idx["khandas"]:
            slug, sh_hi, sh_en = KH[k["id"]]
            short = sh_hi if lang == "hi" else sh_en
            ready = [c for c in k["chapters"] if c.get("ready")]
            if not ready:
                continue
            kp = rel(lang, P, slug)
            crumbs = [(L["name"], home_rel), (short, kp)]
            rows = "".join(f'<a href="{c["n"]}/"><span class="num">{c["n"]}</span><span class="t">{e(c.get("sa"))}</span><span></span><small>{e(T(c, "title", lang))}</small></a>' for c in ready)
            body = (f'<div class="crumb"><a href="../../">{e(L["home"])}</a><span>{len(ready)} {L["ch"]}</span></div>'
                    f'<p class="eyebrow">{e(L["name"])}</p><h1>{e(T(k, "title", lang))}</h1>'
                    f'<p class="sub"><a href="../katha/">{"शिव पुराण की प्रमुख कथाएँ →" if lang == "hi" else "The great stories of the Shiv Purana →"}</a></p><div class="toc">{rows}</div>')
            title = (f"शिव पुराण {short}: सभी {len(ready)} अध्याय | {L['suffix']}" if lang == "hi"
                     else f"Shiv Purana {short}: all {len(ready)} chapters | {L['suffix']}")
            desc = clip(" ".join(T(c, "title", lang) for c in ready[:8]) and
                        (f"शिव पुराण {short} के अध्याय: " if lang == "hi" else f"Chapters of the Shiv Purana {short}: ") + "; ".join(T(c, "title", lang) for c in ready[:10]), 158)
            (ROOT / kp).mkdir(parents=True, exist_ok=True)
            (ROOT / kp / "index.html").write_text(page(lang, kp, rel(oth, P, slug), title, desc, body, crumbs), encoding="utf-8")
            urls.append(kp)
            for c in ready:
                n = c["n"]
                d = json.loads((ROOT / f"shiv-{k['id']}-{pad(n)}.json").read_text(encoding="utf-8"))
                notes = {}
                for x in d.get("notes", []):
                    notes.setdefault(x.get("after", 0), []).append(x)
                parts = [] if d["verses"] and d["verses"][0].get("n") == 0 else [note_html(x, lang) for x in notes.get(0, [])]
                for v in d["verses"]:
                    sp = f'<span class="speaker">{e(T(v, "speaker", lang))}</span>' if v.get("speaker_en") else ""
                    sa = e(v.get("sa"))
                    parts.append(f'{sp}<div class="v"><div class="no">{v.get("n") or "॥"}</div><div class="sa" lang="sa">{sa}</div><div class="tr">{e(v.get(lang))}</div></div>')
                    parts += [note_html(x, lang) for x in notes.get(v.get("n"), [])] if v.get("n") else []
                prev = next((x for x in ready if x["n"] == n - 1), None)
                nxt = next((x for x in ready if x["n"] == n + 1), None)
                pa = ('<a href="../%d/">%s</a>' % (n - 1, L["prev"])) if prev else ""
                na = ('<a class="next" href="../%d/">%s</a>' % (n + 1, L["next"])) if nxt else ""
                pager = f'<nav class="pager"><span>{pa}</span><span>{na}</span></nav>'
                cp = rel(lang, P, slug, str(n))
                body = (f'<div class="crumb"><a href="../">{e(T(k, "title", lang))}</a><span>{L["ch"]} {n} / {len(k["chapters"])}</span></div>'
                        f'<p class="chnum">{k["num"]}.{n}</p><h1 class="chtitle" lang="sa">{e(d.get("title_sa"))}</h1>'
                        f'<div class="sub"><p><b>{e(T(d, "title", lang))}</b></p>' + "".join(f"<p>{e(x)}</p>" for x in paras(T(d, "summary", lang))) + '</div>' + "".join(parts) + pager)
                ctitle = T(d, "title", lang)
                title = (f"शिव पुराण {short} अध्याय {n}: {ctitle} | {L['suffix']}" if lang == "hi"
                         else f"Shiv Purana {short} Chapter {n}: {ctitle} | {L['suffix']}")
                desc = clip(T(d, "summary", lang), 158)
                art = {"@context": "https://schema.org", "@type": "Article", "headline": clip(title, 110), "description": desc,
                       "inLanguage": lang, "url": SITE + cp, "isPartOf": {"@type": "Book", "name": "Shiv Mahapurana"},
                       "publisher": {"@type": "Organization", "name": "Gitagraph", "url": "https://gitagraph.com/"}}
                out = page(lang, cp, rel(oth, P, slug, str(n)), title, desc, body,
                           crumbs + [(f"{L['ch']} {n}", cp)], art)
                out = out.replace("<body>", f'<body data-last="{P}/{slug}/{n}/">', 1)
                (ROOT / cp).mkdir(parents=True, exist_ok=True)
                (ROOT / cp / "index.html").write_text(out, encoding="utf-8")
                urls.append(cp)
                n_ch += 1
    katha_pages(idx, urls)
    bhagavata_pages(urls)
    urls.append("tirth/")
    today = time.strftime("%Y-%m-%d")
    (ROOT / "sitemap.xml").write_text('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
                                      + "".join(f"<url><loc>{SITE}{u}</loc><lastmod>{today}</lastmod></url>\n" for u in urls) + "</urlset>\n", encoding="utf-8")
    (ROOT / "robots.txt").write_text("User-agent: *\nAllow: /\n", encoding="utf-8")
    print(f"{n_ch} chapter pages, {len(urls)} URLs in sitemap.xml")
    __import__("subprocess").run([__import__("sys").executable, str(Path.home() / "Documents/gitagraph/granth-library/sitemap_dates.py")], check=False)   # real dates in the sitemaps


if __name__ == "__main__":
    main()
