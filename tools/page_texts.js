// Prints the small per-page text tables (back link, Ko-fi box, footer links) of one multilingual page as JSON.
const fs = require('fs');
const s = fs.readFileSync(process.argv[2], 'utf8');
function grab(re) {
  const m = s.match(re); if (!m) return null;
  let j = s.indexOf('{', m.index), d = 0, k = j, q = null;
  for (; k < s.length; k++) {
    const c = s[k];
    if (q) { if (c === '\\') { k++; continue; } if (c === q) q = null; continue; }
    if (c === "'" || c === '"' || c === '`') { q = c; continue; }
    if (c === '{') d++; else if (c === '}') { d--; if (!d) break; }
  }
  try { return eval('(' + s.slice(j, k + 1) + ')'); } catch (e) { return null; }
}
process.stdout.write(JSON.stringify({
  back: grab(/(?:const|var) backTexts = \{/), kofi: grab(/(?:const|var) kofiTexts = \{/),
  pl: grab(/var _pl = \{/), gl: grab(/var _gl = \{/)
}));
