// Reads the data objects from index.html and writes tools/.data.json for build_countries.py.
// Run from the repo root: node tools/extract_data.js
const fs = require('fs');
const path = require('path');
const root = path.join(__dirname, '..');
const s = fs.readFileSync(path.join(root, 'index.html'), 'utf8');

function block(name, open, close) {
  const i = s.indexOf('var ' + name + ' = ' + open);
  if (i < 0) throw new Error('missing ' + name);
  let j = s.indexOf(open, i), d = 0;
  for (; j < s.length; j++) {
    if (s[j] === open) d++;
    else if (s[j] === close) { d--; if (d === 0) break; }
  }
  return eval('(' + s.slice(s.indexOf(open, i), j + 1) + ')');
}

const out = {
  prices: block('prices', '{', '}'),
  prev: block('pricesPrev', '{', '}'),
  motorway: block('motorway', '{', '}'),
  tolls: block('tolls', '[', ']'),
  region: block('countryRegion', '{', '}'),
  T: {},
};
const T = block('T', '{', '}');
for (const l of Object.keys(T)) {
  out.T[l] = { countries: T[l].countries, tips: T[l].tips, regions: T[l].regions, evLine: T[l].evLine,
               date: (T[l].noticePrices.split(':')[1] || '').split('·')[0].trim() };
}
fs.writeFileSync(path.join(__dirname, '.data.json'), JSON.stringify(out));
console.log('extract_data: ok');
