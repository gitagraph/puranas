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
  hi: { story:'कथा', verses:'श्लोक', prev:'← पिछला अध्याय', next:'अगला अध्याय →', ch:'अध्याय', soon:'जल्द', cont:'जहाँ छोड़ा था, वहाँ से पढ़ें', start:'पढ़ना शुरू करें', stuti:'श्लोक — पढ़ने के लिए खोलें', map:'मानचित्र पर देखें',
        tag:{purana:'पुराण में', tradition:'व्यापक परम्परा', place:'आज वह स्थान'} },
  en: { story:'Story', verses:'Shlokas', prev:'← Previous', next:'Next →', ch:'Adhyaya', soon:'soon', cont:'Continue where you left off', start:'Start reading', stuti:'shlokas — tap to read', map:'View on map',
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
  const first = idx.khandas.flatMap(k=>k.chapters.filter(c=>c.ready).map(c=>`/shiv/${k.id}/${c.n}`))[0];
  if (last || first) h += `<a class="pill" href="#${last||first}">${last?L().cont:L().start} →</a>`;
  for (const k of idx.khandas) {
    h += `<p class="label">${esc(T(k,'title'))}</p><div class="toc">`;
    for (const c of k.chapters) {
      const label = `<span class="num">${c.n}</span><span class="t">${esc(c.sa || (L().ch+' '+c.n))}</span>${c.ready?'<span></span>':`<span class="badge">${L().soon}</span>`}<small>${esc(T(c,'title') || '')}</small>`;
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
  const body = (d.verses[0].n===0?[]:(notesAt[0]||[])).map(noteHtml).join('') + d.verses.map(v => `${v.speaker_en ? `<span class="speaker">${esc(T(v,'speaker'))}</span>` : ''}
      <div class="v"><div class="no">${v.n||'॥'}</div><div class="sa">${esc(v.sa)}</div><div class="tr">${esc(v[lang])}</div></div>
      ${(notesAt[v.n]||[]).map(noteHtml).join('')}`).join('');
  const prev = k.chapters.find(c => c.n === n - 1 && c.ready), next = k.chapters.find(c => c.n === n + 1 && c.ready);
  app.innerHTML = `<div class="crumb"><a href="#/">${esc(T(k,'title'))}</a><span>${L().ch} ${n} / ${k.chapters.length}</span></div>
    <p class="chnum">${k.num}.${n}</p><h1 class="chtitle">${esc(d.title_sa)}</h1><div class="sub"><p><b>${esc(T(d,'title'))}</b></p>${paras(T(d,'summary')).map(x=>'<p>'+esc(x)+'</p>').join('')}</div>
    ${body}
    <nav class="pager"><span>${prev ? `<a href="#/shiv/${kid}/${n-1}">${L().prev}</a>` : ''}</span><span>${next ? `<a class="next" href="#/shiv/${kid}/${n+1}">${L().next}</a>` : ''}</span></nav>`;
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

function paras(s,cap=280){const out=[];let cur='';for(const sent of (s||'').trim().split(/(?<=[।.?!])\s+/)){const bits=sent.length>320?sent.split(/(?<=;)\s+/):[sent];for(const b of bits){if(cur&&cur.length+b.length>cap){out.push(cur);cur=b}else cur=(cur+' '+b).trim()}}if(cur)out.push(cur);return out}
