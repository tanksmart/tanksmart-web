#!/usr/bin/env python3
"""One check before publishing TankSmart.
Rebuilds all generated pages, then checks:
  1. JavaScript syntax (inline scripts in every page, assets/*.js, sw.js, Netlify functions)
  2. HTML: duplicate ids, unclosed or stray block tags
  3. Local links and files (href/src to /..., must exist)
  4. Browser tests in tests/ (calculator, vignettes, history, place search, tabs, dialog, analytics, offline)
Usage: python3 tools/check.py [--no-build] [--no-browser]"""
import os, re, sys, glob, subprocess, tempfile, threading, functools, http.server
from html.parser import HTMLParser
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); os.chdir(ROOT)
args = sys.argv[1:]; problems = []
def step(t): print('\n== ' + t, flush=True)
if '--no-build' not in args:
    step('Build')
    for cmd in (['node', 'tools/extract_data.js'], ['python3', 'tools/split_languages.py'], ['python3', 'tools/build_countries.py']):
        r = subprocess.run(cmd, capture_output=True, text=True)
        if r.returncode: problems.append('build failed: ' + ' '.join(cmd) + '\n' + r.stderr[-800:])
        else: print((r.stdout.strip().splitlines() or ['ok'])[-1])
pages = sorted(f for f in glob.glob('**/*.html', recursive=True) if not f.startswith(('node_modules/', 'tests/', '.netlify/')))
print('pages:', len(pages))

step('1. JavaScript syntax')
tmp = tempfile.mkdtemp(); seen = {}; n = 0
for f in pages:
    for s in re.findall(r'<script(?![^>]*\bsrc=)(?![^>]*type="application/(?:ld\+)?json")[^>]*>(.*?)</script>', open(f, encoding='utf-8').read(), re.S):
        if not s.strip(): continue
        k = hash(s)
        if k in seen: continue
        seen[k] = f; n += 1
        p = os.path.join(tmp, 'x.js'); open(p, 'w', encoding='utf-8').write(s)
        r = subprocess.run(['node', '--check', p], capture_output=True, text=True)
        if r.returncode: problems.append('JS syntax in ' + f + ': ' + r.stderr.strip().splitlines()[-1])
for f in glob.glob('assets/**/*.js', recursive=True) + ['sw.js'] + glob.glob('netlify/functions/*.*js'):
    if '/leaflet/' in f: continue
    n += 1; r = subprocess.run(['node', '--check', f], capture_output=True, text=True)
    if r.returncode: problems.append('JS syntax in ' + f + ': ' + r.stderr.strip().splitlines()[-1])
print('scripts checked:', n)

step('2. HTML structure')
VOID = {'area', 'base', 'br', 'col', 'embed', 'hr', 'img', 'input', 'link', 'meta', 'source', 'track', 'wbr', 'path', 'circle', 'rect', 'line', 'polyline', 'polygon', 'stop', 'use', 'ellipse'}
CHECK = {'div', 'section', 'main', 'nav', 'header', 'footer', 'ul', 'ol', 'table', 'form', 'article', 'aside', 'details', 'button', 'a', 'select', 'label'}
class P(HTMLParser):
    def __init__(s, f):
        super().__init__(); s.f = f; s.ids = {}; s.stack = []
    def handle_starttag(s, t, a):
        a = dict(a)
        if 'id' in a and a['id']:
            if a['id'] in s.ids: problems.append('%s: duplicate id "%s"' % (s.f, a['id']))
            s.ids[a['id']] = 1
        if t in CHECK: s.stack.append(t)
    def handle_endtag(s, t):
        if t in CHECK:
            if t in s.stack:
                while s.stack and s.stack[-1] != t: problems.append('%s: <%s> not closed before </%s>' % (s.f, s.stack.pop(), t))
                s.stack.pop()
            else: problems.append('%s: stray </%s>' % (s.f, t))
for f in pages:
    h = open(f, encoding='utf-8').read()
    h = re.sub(r'<script\b.*?</script>', '', h, flags=re.S); h = re.sub(r'<style\b.*?</style>', '', h, flags=re.S)
    pp = P(f); pp.feed(h)
    for t in pp.stack: problems.append('%s: <%s> never closed' % (f, t))
    if '<html lang=' not in h[:400]: problems.append(f + ': missing <html lang>')
print('pages parsed:', len(pages))

step('3. Local links and files')
redirects = open('_redirects').read() if os.path.exists('_redirects') else ''
bad = set(); nlinks = 0
for f in pages:
    h = re.sub(r'<script\b.*?</script>', '', open(f, encoding='utf-8').read(), flags=re.S)
    for u in re.findall(r'(?:href|src)="(/[^"#?]*)', h):
        if u.startswith('//') or u.startswith('/api/') or u.startswith('/.netlify/'): continue
        nlinks += 1; path = u.lstrip('/')
        if path == '' or path.endswith('/'): path += 'index.html'
        if not os.path.exists(path) and not os.path.exists(path + '.html') and u not in redirects:
            bad.add('%s -> %s' % (f, u))
for x in sorted(bad)[:40]: problems.append('missing file: ' + x)
if len(bad) > 40: problems.append('... and %d more missing links' % (len(bad) - 40))
print('links checked:', nlinks)

if '--no-browser' not in args:
    step('4. Browser tests')
    port = 8765
    class Quiet(http.server.SimpleHTTPRequestHandler):
        def log_message(self, *a): pass
    srv = http.server.ThreadingHTTPServer(('127.0.0.1', port), functools.partial(Quiet, directory=ROOT))
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    for t in sorted(glob.glob('tests/t_*.py')):
        r = subprocess.run(['python3', t, 'http://localhost:%d' % port], capture_output=True, text=True, timeout=600)
        lines = [l for l in r.stdout.splitlines() if l.startswith(('PASS', 'FAIL', 'RESULT'))]
        print('\n'.join('  ' + l for l in lines))
        if r.returncode: problems.append('browser test failed: ' + t + ('' if lines else '\n' + r.stderr[-600:]))
    srv.shutdown()

step('Result')
if problems:
    print('PROBLEMS (%d):' % len(problems)); [print(' - ' + p) for p in problems]; sys.exit(1)
print('All checks passed.')
