// Prints the interface texts from index.html as JSON (T, CX, fbTexts, FBTXT, ARIA), for tools/split_languages.py.
const fs = require('fs');
const path = require('path');
const s = fs.readFileSync(path.join(__dirname, '..', 'index.html'), 'utf8');
function grab(name) {
  const i = s.indexOf('var ' + name + ' = {');
  if (i < 0) return null;
  let j = s.indexOf('{', i), d = 0, k = j, q = null;
  for (; k < s.length; k++) {
    const c = s[k];
    if (q) { if (c === '\\') { k++; continue; } if (c === q) q = null; continue; }
    if (c === "'" || c === '"' || c === '`') { q = c; continue; }
    if (c === '{') d++; else if (c === '}') { d--; if (!d) break; }
  }
  return eval('(' + s.slice(j, k + 1) + ')');
}
const out = {};
for (const n of ['T', 'CX', 'fbTexts', 'FBTXT', 'ARIA', 'RT', 'UI10']) out[n] = grab(n);
process.stdout.write(JSON.stringify(out));
