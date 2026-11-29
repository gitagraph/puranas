// Puranas — static reader. Data lives in data/<purana>/<khanda>/NN.json
const S = {
  get(k, d) { try { return localStorage.getItem(k) ?? d; } catch (e) { return d; } },
  set(k, v) { try { localStorage.setItem(k, v); } catch (e) {} }
};
let lang = S.get('lang', 'hi');
let view = S.get('view', 'story');
const app = document.getElementById('app');
const T = (o, k) => o[k + '_' + lang] ?? o[k + '_en'] ?? '';
const esc = s => String(s ?? '').replace(/[&<>"]/g, c => ({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'}[c]));
const pad = n => String(n).padStart(2, '0');
const ui = {
  hi: { story:'कथा', verses:'श्लोक', prev:'← पिछला अध्याय', next:'अगला अध्याय →', ch:'अध्याय', soon:'जल्द', cont:'जहाँ छोड़ा था, वहाँ से पढ़ें', stuti:'श्लोक — पढ़ने के लिए खोलें', map:'मानचित्र पर देखें',
        tag:{purana:'पुराण में', tradition:'व्यापक परम्परा', place:'आज वह स्थान'} },
  en: { story:'Story', verses:'Shlokas', prev:'← Previous', next:'Next →', ch:'Adhyaya', soon:'soon', cont:'Continue where you left off', stuti:'shlokas — tap to read', map:'View on map',
        tag:{purana:'In the Purana', tradition:'Wider tradition', place:'The place today'} }
};
const L = () => ui[lang];

function applyPrefs() {
  document.documentElement.lang = lang;
  document.getElementById('lang').textContent = lang === 'hi' ? 'EN' : 'हिं';
  const th = S.get('theme', 'light');
  document.documentElement.dataset.theme = th;
}
document.getElementById('lang').onclick = () => { lang = lang === 'hi' ? 'en' : 'hi'; S.set('lang', lang); applyPrefs(); route(); };
document.getElementById('theme').onclick = () => { S.set('theme', S.get('theme','light') === 'light' ? 'dark' : 'light'); applyPrefs(); };

const cache = {};
async function j(url) { if (!cache[url]) cache[url] = fetch(url).then(r => { if (!r.ok) throw r.status; return r.json(); }); return cache[url]; }

async function home() {
  const idx = await j('shiv-index.json');
  const last = S.get('last', '');
  let h = `<p class="eyebrow">${lang==='hi'?'पुराण · मूल और अनुवाद':'Puranas · text and translation'}</p>
    <h1>${esc(T(idx,'title'))}</h1><p class="lede">${esc(T(idx,'about'))}</p>`;
  if (last) h += `<a class="pill" href="#${last}">${L().cont} →</a>`;
  for (const k of idx.khandas) {
    h += `<p class="label">${esc(T(k,'title'))}</p><div class="toc">`;
    for (const c of k.chapters) {
      const label = `<span class="num">${c.n}</span><span class="t">${esc(c.sa)}</span>${c.ready?'<span></span>':`<span class="badge">${L().soon}</span>`}<small>${esc(T(c,'title') || '')}</small>`;
      h += c.ready ? `<a href="#/shiv/${k.id}/${c.n}">${label}</a>` : `<a class="soon">${label}</a>`;
    }
    h += `</div>`;
  }
  app.innerHTML = h;
}

function noteHtml(n) {
  return `<aside class="note"><div class="tag">${L().tag[n.tag] || ''}</div><b>${esc(T(n,'title'))}</b>${esc(T(n,'text'))}
    ${n.map ? `<div><a href="https://www.google.com/maps/search/?api=1&query=${encodeURIComponent(n.map)}" target="_blank" rel="noopener">${L().map} ↗</a></div>` : ''}</aside>`;
}

async function chapter(kid, n) {
  const idx = await j('shiv-index.json');
  const k = idx.khandas.find(x => x.id === kid);
  const d = await j(`shiv-${kid}-${pad(n)}.json`);
  S.set('last', `/shiv/${kid}/${n}`);
  const notesAt = {}; (d.notes || []).forEach(x => (notesAt[x.after] ||= []).push(x));
  const foldAt = {}; (d.folds || []).forEach(f => foldAt[f.from] = f);
  let body = '';
  if (view === 'story') {
    let para = [], out = '';
    const flush = () => { if (para.length) out += `<p>${para.join(' ')}</p>`; para = []; };
    for (let i = 0; i < d.verses.length; i++) {
      const v = d.verses[i];
      const f = foldAt[v.n];
      if (f) {
        flush();
        const inner = d.verses.filter(x => x.n >= f.from && x.n <= f.to);
        out += `<details class="fold"><summary>${esc(T(f,'label'))} · ${inner.length} ${L().stuti}</summary><p>${inner.map(x=>`<span class="vn">${x.n}</span>${esc(x[lang])}`).join(' ')}</p></details>`;
        inner.forEach(x => (notesAt[x.n]||[]).forEach(nn => out += noteHtml(nn)));
        i = d.verses.findIndex(x => x.n === f.to); continue;
      }
      if (v.speaker_en) { flush(); out += `<span class="speaker">${esc(T(v,'speaker'))}</span>`; }
      para.push(`<span class="vn">${v.n}</span>${esc(v[lang])}`);
      if (para.length >= 5) flush();
      if (notesAt[v.n]) { flush(); notesAt[v.n].forEach(nn => out += noteHtml(nn)); }
    }
    flush();
    body = `<div class="story">${out}</div>`;
  } else {
    body = d.verses.map(v => `${v.speaker_en ? `<span class="speaker">${esc(v.speaker_sa || T(v,'speaker'))}</span>` : ''}
      <div class="v"><div class="no">${k.num}.${n}.${v.n}</div><div class="sa">${esc(v.sa)}</div><div class="tr">${esc(v[lang])}</div></div>
      ${(notesAt[v.n]||[]).map(noteHtml).join('')}`).join('');
  }
  const prev = k.chapters.find(c => c.n === n - 1 && c.ready), next = k.chapters.find(c => c.n === n + 1 && c.ready);
  app.innerHTML = `<div class="crumb"><a href="#/">${esc(T(k,'title'))}</a><span>${L().ch} ${n} / ${k.chapters.length}</span></div>
    <p class="chnum">${k.num}.${n}</p><h1 class="chtitle">${esc(d.title_sa)}</h1><p class="sub">${esc(T(d,'title'))} — ${esc(T(d,'summary'))}</p>
    <div class="tabs"><button data-v="story" class="${view==='story'?'on':''}">${L().story}</button><button data-v="verses" class="${view==='verses'?'on':''}">${L().verses}</button></div>
    ${body}
    <nav class="pager"><span>${prev ? `<a href="#/shiv/${kid}/${n-1}">${L().prev}</a>` : ''}</span><span>${next ? `<a class="next" href="#/shiv/${kid}/${n+1}">${L().next}</a>` : ''}</span></nav>`;
  app.querySelectorAll('.tabs button').forEach(b => b.onclick = () => { view = b.dataset.v; S.set('view', view); route(); });
}

async function route() {
  const p = location.hash.replace(/^#/, '').split('/').filter(Boolean);
  try {
    if (p[0] === 'shiv' && p[1] && p[2]) await chapter(p[1], +p[2]);
    else await home();
  } catch (e) { app.innerHTML = `<p class="sub">Could not load (${esc(e)}).</p>`; }
  window.scrollTo(0, 0);
}
window.addEventListener('hashchange', route);
applyPrefs(); route();
