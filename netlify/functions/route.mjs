// TankSmart route helper (Netlify Function).
// /api/places?q=Split&lang=sl   -> up to 6 place suggestions in Europe
// /api/route (POST {from:[lon,lat], to:[lon,lat]}) -> distance, time and the countries on the way
// The openrouteservice key stays here on the server (environment variable ORS_API_KEY),
// it never reaches the browser. Route and place data: openrouteservice.org, © OpenStreetMap contributors.

// api.openrouteservice.org was switched off on 24. 11. 2026; the same key works on api.heigit.org
const ROUTING = 'https://api.heigit.org/openrouteservice';
const GEOCODE = 'https://api.heigit.org/pelias/v1';

// openrouteservice country ids -> ISO code (only the countries TankSmart covers, plus Liechtenstein and Turkey)
// Source: openrouteservice docs, technical-details/country-list
const COUNTRY = {
  180: 'si', 49: 'hr', 23: 'ba', 175: 'rs', 118: 'mk', 132: 'me', 106: 'xk', 2: 'al',
  11: 'at', 97: 'it', 88: 'hu', 30: 'bg', 78: 'gr', 162: 'ro', 52: 'cz', 179: 'sk', 159: 'pl',
  74: 'de', 193: 'ch', 70: 'fr', 200: 'nl', 17: 'be', 213: 'gb', 94: 'ie', 187: 'es', 160: 'pt',
  117: 'lu', 53: 'dk', 192: 'se', 148: 'no', 69: 'fi', 89: 'is', 63: 'ee', 110: 'lv', 116: 'lt',
  124: 'mt', 171: 'sm', 4: 'ad', 130: 'mc', 211: 'ua', 129: 'md', 16: 'by', 115: 'li', 206: 'tr'
};

// Europe, roughly: keeps suggestions and routes on the map TankSmart covers
const BOX = { minLon: -25, minLat: 34, maxLon: 45, maxLat: 72 };
const LANGS = ['en', 'sl', 'hr', 'de', 'es', 'it', 'cs', 'uk'];

function json(body, status = 200, extra = {}) {
  return new Response(JSON.stringify(body), {
    status,
    headers: { 'content-type': 'application/json; charset=utf-8', 'cache-control': 'no-store', ...extra }
  });
}

// Only answer pages of TankSmart itself, so other sites cannot use up the daily quota
function allowed(req) {
  const src = req.headers.get('origin') || req.headers.get('referer') || '';
  let host = '';
  try { host = new URL(src).hostname; } catch (e) { return false; }
  return host === 'tanksmart.eu' || host === 'www.tanksmart.eu' || host === 'localhost' ||
    host === 'tanksmart.netlify.app' || /--tanksmart\.netlify\.app$/.test(host);
}

function inBox(p) {
  return Array.isArray(p) && p.length === 2 && p.every((x) => typeof x === 'number' && isFinite(x)) &&
    p[0] >= BOX.minLon && p[0] <= BOX.maxLon && p[1] >= BOX.minLat && p[1] <= BOX.maxLat;
}

async function places(url, key) {
  const q = (url.searchParams.get('q') || '').trim().slice(0, 80);
  const lang = LANGS.includes(url.searchParams.get('lang')) ? url.searchParams.get('lang') : 'en';
  if (q.length < 3) return json({ places: [] });
  const p = new URLSearchParams({
    text: q, size: '10', lang, layers: 'locality,localadmin,borough,neighbourhood,address,street,venue',
    'boundary.rect.min_lon': BOX.minLon, 'boundary.rect.min_lat': BOX.minLat,
    'boundary.rect.max_lon': BOX.maxLon, 'boundary.rect.max_lat': BOX.maxLat
  });
  const r = await fetch(`${GEOCODE}/autocomplete?${p}`, { headers: { Authorization: key, Accept: 'application/json' } });
  if (!r.ok) return json({ error: 'places', status: r.status }, r.status === 429 ? 429 : 502);
  const d = await r.json();
  const seen = new Set();
  const out = [];
  // towns first, then addresses and streets
  const rank = { locality: 0, localadmin: 1, borough: 2, neighbourhood: 3, venue: 4, address: 5, street: 6 };
  const feats = (d.features || []).slice().sort((a, b) =>
    (rank[(a.properties || {}).layer] ?? 9) - (rank[(b.properties || {}).layer] ?? 9));
  for (const f of feats) {
    if (out.length >= 7) break;
    const pr = f.properties || {};
    const isAddr = ['address', 'street', 'venue'].includes(pr.layer);
    const c = (f.geometry && f.geometry.coordinates) || [];
    if (!inBox(c)) continue;
    const name = pr.name || pr.label || '';
    const more = [isAddr ? (pr.locality || pr.localadmin || '') : '', pr.region || pr.county || '', pr.country || ''].filter((x, i, a) => x && x !== name && a.indexOf(x) === i).join(', ');
    const id = name + '|' + more;
    if (!name || seen.has(id)) continue;
    seen.add(id);
    out.push({ name, more, addr: isAddr ? 1 : 0, lon: Math.round(c[0] * 1e5) / 1e5, lat: Math.round(c[1] * 1e5) / 1e5 });
  }
  return json({ places: out }, 200, { 'cache-control': 'public, max-age=86400' });
}

// Google encoded polyline (precision 5), as openrouteservice returns it
function decode(str) {
  const pts = []; let i = 0, lat = 0, lon = 0;
  while (i < str.length) {
    for (const k of [0, 1]) {
      let shift = 0, res = 0, b;
      do { b = str.charCodeAt(i++) - 63; res |= (b & 0x1f) << shift; shift += 5; } while (b >= 0x20 && i < str.length);
      const dv = (res & 1) ? ~(res >> 1) : (res >> 1);
      if (k === 0) lat += dv; else lon += dv;
    }
    pts.push([lat / 1e5, lon / 1e5]);
  }
  return pts;
}

// keep at most n points, always the first and the last
function thin(pts, n) {
  if (pts.length <= n) return pts;
  const out = [], step = (pts.length - 1) / (n - 1);
  for (let k = 0; k < n; k++) out.push(pts[Math.round(k * step)]);
  return out;
}

async function route(req, key) {
  let b;
  try { b = await req.json(); } catch (e) { return json({ error: 'bad request' }, 400); }
  if (!b || !inBox(b.from) || !inBox(b.to)) return json({ error: 'bad request' }, 400);
  const r = await fetch(`${ROUTING}/v2/directions/driving-car`, {
    method: 'POST',
    headers: { Authorization: key, 'Content-Type': 'application/json', Accept: 'application/json' },
    body: JSON.stringify({ coordinates: [b.from, b.to], extra_info: ['countryinfo'], instructions: false, preference: 'recommended' })
  });
  if (!r.ok) {
    // 404 / 2010 etc.: no road between the two places (an island, a typo far away)
    return json({ error: 'route', status: r.status }, r.status === 429 ? 429 : 502);
  }
  const d = await r.json();
  const rt = d.routes && d.routes[0];
  if (!rt || !rt.summary) return json({ error: 'route' }, 502);
  const ci = (rt.extras && rt.extras.countryinfo) || { values: [], summary: [] };
  // order of countries along the route, distance per country from the summary
  const order = [];
  for (const v of ci.values || []) { if (!order.includes(v[2])) order.push(v[2]); }
  const dist = {};
  for (const s of ci.summary || []) dist[s.value] = (dist[s.value] || 0) + (s.distance || 0);
  const countries = order
    .map((id) => ({ iso: COUNTRY[id] || '', km: Math.round((dist[id] || 0) / 1000) }))
    .filter((c) => c.iso && c.km >= 2);
  return json({
    km: Math.round(rt.summary.distance / 100) / 10,
    min: Math.round((rt.summary.duration || 0) / 60),
    countries,
    line: typeof rt.geometry === 'string' ? thin(decode(rt.geometry), 400) : []
  });
}

export default async (req) => {
  const key = (typeof Netlify !== 'undefined' && Netlify.env.get('ORS_API_KEY')) || process.env.ORS_API_KEY;
  if (!key) return json({ error: 'not configured' }, 503);
  if (!allowed(req)) return json({ error: 'forbidden' }, 403);
  const url = new URL(req.url);
  try {
    if (url.pathname.endsWith('/places') && req.method === 'GET') return await places(url, key);
    if (url.pathname.endsWith('/route') && req.method === 'POST') return await route(req, key);
  } catch (e) {
    return json({ error: 'upstream' }, 502);
  }
  return json({ error: 'not found' }, 404);
};

export const config = { path: ['/api/places', '/api/route'] };
