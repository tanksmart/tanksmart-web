"""Core flows: calculator, vignettes, history, clear, Romania age, analytics consent, offline, back navigation."""
import sys, json, re
from playwright.sync_api import sync_playwright
BASE = sys.argv[1] if len(sys.argv) > 1 else 'http://localhost:8765'
fails = []
def ok(name, cond, extra=''):
    print(('PASS ' if cond else 'FAIL ') + name + (' ' + str(extra) if extra != '' else ''))
    if not cond: fails.append(name)
P = {'Lju': {'name': 'Ljubljana', 'more': 'Slovenija', 'lon': 14.5058, 'lat': 46.0569},
     'Pre': {'name': 'Prešernov trg', 'more': 'Ljubljana', 'lon': 14.506, 'lat': 46.051},
     'Bel': {'name': 'Beljak', 'more': 'Avstrija', 'lon': 13.85, 'lat': 46.61},
     'Buk': {'name': 'București', 'more': 'Romunija', 'lon': 26.1, 'lat': 44.43}}
R = {(14.506, 46.051): {'km': 3, 'min': 8, 'countries': [{'iso': 'si', 'km': 3}], 'line': [[46.0569, 14.5058], [46.051, 14.506]]},
     (13.85, 46.61): {'km': 99, 'min': 70, 'countries': [{'iso': 'si', 'km': 60}, {'iso': 'at', 'km': 39}], 'line': [[46.05, 14.5], [46.3, 14.2], [46.61, 13.85]]},
     (26.1, 44.43): {'km': 1100, 'min': 700, 'countries': [{'iso': 'si', 'km': 100}, {'iso': 'hr', 'km': 100}, {'iso': 'rs', 'km': 400}, {'iso': 'ro', 'km': 500}], 'line': [[46, 14.5], [44.43, 26.1]]}}
def places(r):
    for k, v in P.items():
        if k in r.request.url: return r.fulfill(json={'places': [v]})
    r.fulfill(json={'places': []})
def route(r): r.fulfill(json=R[tuple(json.loads(r.request.post_data)['to'])])
with sync_playwright() as p:
    b = p.chromium.launch(executable_path='/usr/bin/google-chrome', args=['--no-sandbox'])
    ctx = b.new_context(viewport={'width': 390, 'height': 844}); ga = []
    ctx.route('**googletagmanager**', lambda r: (ga.append(1), r.abort()))
    ctx.route('https://tile.openstreetmap.org/**', lambda r: r.abort())
    pg = ctx.new_page(); errs = []; pg.on('pageerror', lambda e: errs.append(str(e)))
    pg.route('**/api/places**', places); pg.route('**/api/route', route)
    pg.goto(BASE + '/sl/', wait_until='domcontentloaded'); pg.wait_for_timeout(1000)
    ok('consent bar shown on first visit', pg.locator('#ts-consent').count() == 1)
    pg.click('#ts-consent button[data-v="0"]'); pg.wait_for_timeout(2000)
    ok('analytics not loaded after No', len(ga) == 0)
    def go(f, t):
        pg.fill('#rFrom', f); pg.wait_for_timeout(600); pg.locator('#ac-rFrom [role=option]').first.click()
        pg.fill('#rTo', t); pg.wait_for_timeout(600); pg.locator('#ac-rTo [role=option]').first.click(); pg.wait_for_timeout(500)
    pg.evaluate("showTab('calc')"); pg.fill('#consumption', '6,5')
    go('Lju', 'Pre'); ok('route fills km', pg.input_value('#km') == '3')
    pg.click('#btn-calc'); pg.wait_for_timeout(300)
    s = pg.inner_text('.rt-sum'); ok('3 km: total is fuel only', 'samo gorivo' in s, s.replace('\n', ' | ')[:80])
    pg.evaluate("setTrip(2)"); go('Lju', 'Bel'); pg.select_option('#country', 'Slovenia'); pg.click('#btn-calc'); pg.wait_for_timeout(300)
    ok('Slovenia + Austria cards', pg.locator('.rt-card').count() == 2)
    at = pg.locator('.rt-card').nth(1); at.locator('.rt-opt').nth(1).click(); pg.click('#btn-calc'); pg.wait_for_timeout(300); t1 = pg.inner_text('.rt-total')
    at = pg.locator('.rt-card').nth(1); at.locator('.rt-opt').nth(2).click(); pg.click('#btn-calc'); pg.wait_for_timeout(300); t2 = pg.inner_text('.rt-total')
    ok('changing vignette changes total', t1 != t2, (t1.replace('\n', ' '), t2.replace('\n', ' ')))
    n = pg.locator('.hist-item').count(); ok('history keeps one entry per route', n == 2, n)
    pg.locator('.hist-item').first.click(); pg.wait_for_timeout(500)
    ok('history restore gives same total', pg.inner_text('.rt-total') == t2)
    ok('history restore shows map link', pg.evaluate("document.getElementById('mapLink').classList.contains('show')"))
    ok('restore does not add history', pg.locator('.hist-item').count() == n)
    pg.locator('.hist-item').nth(1).locator('xpath=..').locator('button').last.click() if pg.locator('.hist-del').count() == 0 else pg.locator('.hist-del').last.click()
    pg.wait_for_timeout(200); ok('delete single history item', pg.locator('.hist-item').count() == n - 1)
    pg.click('#clr-rTo'); pg.wait_for_timeout(300); ok('clearing To clears auto km', pg.input_value('#km') == '')
    pg.evaluate("rtAge=null"); go('Lju', 'Buk'); pg.click('#btn-calc'); pg.wait_for_timeout(300)
    ro = pg.locator('.rt-card', has_text='Romun')
    ok('Romania: no preselected vignette until age chosen', ro.locator('select').input_value() == '' and all('Ni vključeno' in x for x in ro.locator('.rt-opt.on').all_inner_texts()), ro.locator('.rt-opt.on').all_inner_texts())
    ok('no page errors', not errs, errs)
    # back navigation
    q = ctx.new_page(); q.goto(BASE + '/sl/guides.html'); q.click('a.gcard[href="/sl/winter-tyres.html"]'); q.wait_for_load_state()
    q.click('#back-link'); q.wait_for_load_state(); ok('back link returns to guides', q.url.endswith('/sl/guides.html'), q.url)
    q.evaluate("window.scrollTo(0,4000)"); q.wait_for_timeout(300)
    # offline
    c2 = b.new_context(viewport={'width': 390, 'height': 844}); c2.route('**googletagmanager**', lambda r: r.abort())
    o = c2.new_page(); o.goto(BASE + '/sl/', wait_until='load'); o.wait_for_timeout(2500); o.reload(); o.wait_for_timeout(1200)
    c2.set_offline(True)
    o.goto(BASE + '/sl/'); o.wait_for_timeout(800); ok('offline: home page opens', o.locator('#tab-calc').count() == 1)
    o.goto(BASE + '/sl/winter-tyres.html'); o.wait_for_timeout(800); body = o.inner_text('body')
    ok('offline: unsaved subpage shows Slovenian offline page', len(body) > 20 and re.search(r'povezav', body, re.I) is not None, body[:80].replace('\n', ' '))
    b.close()
print('RESULT', 'OK' if not fails else 'FAILED: ' + ', '.join(fails)); sys.exit(1 if fails else 0)
