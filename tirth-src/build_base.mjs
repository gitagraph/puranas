// Pre-projects the base map once (build time): neighbours, India (Survey-of-India-claim outline), ranges, rivers.
import fs from 'fs';
import { geoConicConformal, geoPath, geoArea } from 'd3-geo';
// d3-geo wants clockwise outer rings (the opposite of RFC 7946): flip any polygon that comes out larger than a hemisphere
const fix = g => { const one = c => { const pg = { type: 'Polygon', coordinates: c }; if (geoArea(pg) > 2 * Math.PI) c.forEach(r => r.reverse()); }; if (!g) return g; if (g.type === 'Polygon') one(g.coordinates); else if (g.type === 'MultiPolygon') g.coordinates.forEach(one); else if (g.type === 'Feature') fix(g.geometry); return g; };
const rd = f => JSON.parse(fs.readFileSync(f, 'utf8'));
const W = 1000, H = 1100;
const india = rd('india.json'), neigh = rd('neigh.json'), ranges = rd('ranges.json'), rivers = rd('rivers.json');
const proj = geoConicConformal().precision(1.5).parallels([12, 28]).rotate([-80, 0]).fitExtent([[10, 10], [W - 10, H - 10]],
  { type: 'FeatureCollection', features: (india.features || india.geometries.map(g => ({ type: 'Feature', geometry: g }))).map(f => fix(f)) });
const p = geoPath(proj).digits(1);
const P = (g) => p(fix(g)) || '';
let s = '';
const IN = (india.features||india.geometries).map(f => P(f)).join('');
s += `<defs><clipPath id="inclip"><path d="${IN}"/></clipPath></defs><g class="in"><path d="${IN}"/></g>`;
const HIGH = ['HIMALAYAS', 'KARAKORAM RA.', 'HINDU KUSH', 'Siwalik Hills'];
s += `<defs><pattern id="mt" width="14" height="10" patternUnits="userSpaceOnUse"><path d="M1 9l5-7 5 7" fill="none" stroke="#c9b89a" stroke-width=".9"/></pattern></defs>`;
s += `<g class="rg" clip-path="url(#inclip)">${ranges.features.filter(f => HIGH.includes(f.properties.NAME)).map(f => `<path d="${P(f)}"/>`).join('')}</g>`;
s += `<g class="rv" clip-path="url(#inclip)">${rivers.features.map(f => `<path class="r${f.properties.r}" d="${P(f)}"/>`).join('')}</g>`;
fs.writeFileSync('base.svg.txt', s);
const pr = proj.scale(), tr = proj.translate();
fs.writeFileSync('proj.json', JSON.stringify({ W, H, scale: pr, translate: tr, parallels: [12, 28], rotate: [-80, 0] }));
console.log('base', (s.length / 1024).toFixed(0), 'KB', 'scale', pr.toFixed(2));
const seed = rd(fs.existsSync('merged.json') ? 'merged.json' : 'places_seed.json');
for (const p of seed.jyotirlinga) { [p.x, p.y] = proj([p.lon, p.lat]).map(v => +v.toFixed(1)); if (p.alt) p.altxy = p.alt.map(([la, lo]) => proj([lo, la]).map(v => +v.toFixed(1))); }
fs.writeFileSync('data.json', JSON.stringify(seed));
