"""Route map: slow leaflet.css must not leave a half-drawn map; map refits after coming back from the calculator tab."""
import sys, json, time
from playwright.sync_api import sync_playwright
BASE = sys.argv[1] if len(sys.argv) > 1 else 'http://localhost:8765'
fails = []
def ok(n, c, x=''):
    print(('PASS ' if c else 'FAIL ') + n + (' ' + str(x) if x != '' else ''))
    if not c: fails.append(n)
P = {'Mos': {'name': 'Moškričeva ulica 28', 'more': 'Ljubljana', 'lon': 14.528, 'lat': 46.053},
     'Jur': {'name': 'Jurčkova cesta 28', 'more': 'Ljubljana', 'lon': 14.535, 'lat': 46.030}}
def places(r):
    for k, v in P.items():
        if k in r.request.url: return r.fulfill(json={'places': [v]})
    r.fulfill(json={'places': []})
def slow_css(r):
    time.sleep(1.5); r.continue_()
with sync_playwright() as p:
    b = p.chromium.launch(executable_path='/usr/bin/google-chrome', args=['--no-sandbox'])
    c = b.new_context(viewport={'width': 390, 'height': 844}); c.add_init_script("localStorage.setItem('ts_stats','0')")
    c.route('**googletagmanager**', lambda r: r.abort())
    c.route('https://tile.openstreetmap.org/**', lambda r: r.fulfill(status=200, content_type='image/png', body=b''))
    pg = c.new_page(); errs = []; pg.on('pageerror', lambda e: errs.append(str(e)))
    pg.route('**/assets/leaflet/leaflet.css', slow_css)
    pg.route('**/api/places**', places)
    pg.route('**/api/route', lambda r: r.fulfill(json={'km': 5, 'min': 10, 'countries': [{'iso': 'si', 'km': 5}], 'line': [[46.053, 14.528], [46.04, 14.53], [46.030, 14.535]]}))
    pg.goto(BASE + '/sl/', wait_until='domcontentloaded'); pg.wait_for_timeout(800)
    pg.fill('#rFrom', 'Mos'); pg.wait_for_timeout(600); pg.locator('#ac-rFrom [role=option]').first.click()
    pg.fill('#rTo', 'Jur'); pg.wait_for_timeout(600); pg.locator('#ac-rTo [role=option]').first.click()
    pg.wait_for_timeout(3000)
    def state():
        return pg.evaluate("""()=>{const el=document.getElementById('routeMap'),r=el.getBoundingClientRect(),cw=[el.clientWidth,el.clientHeight],s=rmap.getSize(),bb=rline.getBounds(),vb=rmap.getBounds();
          const tiles=[...el.querySelectorAll('.leaflet-tile')].filter(t=>{const q=t.getBoundingClientRect();return q.right>r.left&&q.left<r.right&&q.bottom>r.top&&q.top<r.bottom});
          return {el:cw,map:[s.x,s.y],inView:vb.contains(bb),zoom:rmap.getZoom(),
            tilesCover: tiles.length? Math.round(Math.min(...tiles.map(t=>t.getBoundingClientRect().left))-r.left)+','+Math.round(Math.max(...tiles.map(t=>t.getBoundingClientRect().right))-r.right) : 'none',
            tilePos: tiles.length? getComputedStyle(tiles[0]).position : ''}}""")
    s = state(); print(s)
    ok('map size equals box', s['map'] == s['el'], s)
    ok('whole route visible', s['inView'])
    def covered(x):
        if x['tilesCover'] == 'none': return False
        l, r = map(int, x['tilesCover'].split(',')); return l <= 1 and r >= -1
    ok('tiles cover the whole map', covered(s), s['tilesCover'])
    ok('leaflet styles applied to tiles', s['tilePos'] == 'absolute')
    pg.evaluate("showTab('calc')"); pg.wait_for_timeout(300); pg.evaluate("showTab('compare')"); pg.wait_for_timeout(600)
    s2 = state(); ok('after calculator tab and back: still fitted and covered', s2['map'] == s2['el'] and s2['inView'] and covered(s2), s2)
    ok('no page errors', not errs, errs)
    b.close()
print('RESULT', 'OK' if not fails else 'FAILED: ' + ', '.join(fails)); sys.exit(1 if fails else 0)
