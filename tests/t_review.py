"""Dot review checks: stale place pick, tabs keyboard, feedback dialog focus, GA timer race, eq-no contrast."""
import sys, time
from playwright.sync_api import sync_playwright
BASE = sys.argv[1] if len(sys.argv) > 1 else 'http://localhost:8765'
PL = {'Mar': {'name': 'Maribor', 'more': 'Slovenija', 'lon': 15.64, 'lat': 46.55},
      'Kop': {'name': 'Koper', 'more': 'Slovenija', 'lon': 13.73, 'lat': 45.55}}
fails = []
def ok(name, cond, extra=''):
    print(('PASS ' if cond else 'FAIL ') + name + (' ' + str(extra) if extra else ''))
    if not cond: fails.append(name)
def places(r):
    q = r.request.url
    for k, v in PL.items():
        if k in q:
            if k == 'Kop': time.sleep(0.8)  # slow answer for the new query
            return r.fulfill(json={'places': [v]})
    r.fulfill(json={'places': []})
with sync_playwright() as p:
    b = p.chromium.launch(executable_path='/usr/bin/google-chrome', args=['--no-sandbox'])
    ctx = b.new_context(viewport={'width': 1200, 'height': 900})
    ga = []; ctx.route('**googletagmanager**', lambda r: (ga.append(1), r.abort()))
    ctx.route('https://tile.openstreetmap.org/**', lambda r: r.abort())
    ctx.add_init_script("try{localStorage.setItem('ts_stats','0')}catch(e){}")
    pg = ctx.new_page(); errs = []; pg.on('pageerror', lambda e: errs.append(str(e)))
    pg.route('**/api/places**', places); pg.route('**/api/route', lambda r: r.fulfill(json={'km': 0}))
    pg.goto(BASE + '/sl/', wait_until='domcontentloaded'); pg.wait_for_timeout(1000)
    # 1 stale suggestion
    pg.click('#rFrom'); pg.keyboard.type('Mar'); pg.wait_for_timeout(900)
    ok('Maribor suggestion shown', pg.locator('#ac-rFrom .ac-opt').count() == 1)
    pg.fill('#rFrom', 'Kop'); pg.keyboard.press('Enter'); pg.wait_for_timeout(100)
    ok('Enter right after typing does not pick Maribor', pg.input_value('#rFrom') == 'Kop', pg.input_value('#rFrom'))
    ok('old list closed', pg.locator('#ac-rFrom.open').count() == 0)
    pg.wait_for_timeout(1500)
    ok('Koper suggestion arrives', 'Koper' in pg.inner_text('#ac-rFrom'))
    pg.keyboard.press('Enter'); pg.wait_for_timeout(100)
    ok('Enter now picks Koper', pg.input_value('#rFrom') == 'Koper')
    pg.keyboard.press('Escape')
    # 2 tabs
    pg.focus('#tab-compare'); pg.keyboard.press('ArrowRight')
    ok('ArrowRight -> calc', pg.evaluate("document.activeElement.id") == 'tab-calc' and pg.get_attribute('#tab-calc', 'aria-selected') == 'true')
    pg.keyboard.press('End'); ok('End -> tolls', pg.evaluate("document.activeElement.id") == 'tab-tolls')
    pg.keyboard.press('ArrowRight'); ok('wraps to compare', pg.evaluate("document.activeElement.id") == 'tab-compare')
    ok('roving tabindex', pg.evaluate("[...document.querySelectorAll('[role=tab]')].map(t=>t.tabIndex).join()") == '0,-1,-1')
    ok('panel linked', pg.get_attribute('#content-compare', 'aria-labelledby') == 'tab-compare')
    ok('tablist label in sl', pg.get_attribute('#tablist', 'aria-label') == 'Razdelki')
    # 3 dialog
    pg.focus('#fb-open-btn'); pg.keyboard.press('Enter'); pg.wait_for_timeout(200)
    ok('dialog focus on textarea', pg.evaluate("document.activeElement.id") == 'fb-message')
    for _ in range(8): pg.keyboard.press('Tab')
    ok('focus stays in dialog', pg.evaluate("document.getElementById('fb-overlay').contains(document.activeElement)"))
    pg.keyboard.press('Shift+Tab'); ok('shift-tab stays in dialog', pg.evaluate("document.getElementById('fb-overlay').contains(document.activeElement)"))
    pg.keyboard.press('Escape'); pg.wait_for_timeout(100)
    ok('Escape closes', pg.locator('#fb-overlay.open').count() == 0)
    ok('focus back to opener', pg.evaluate("document.activeElement.id") == 'fb-open-btn', pg.evaluate("document.activeElement.id"))
    pg.click('#fb-open-btn'); pg.wait_for_timeout(100); pg.click('#fb-cancel-btn')
    ok('cancel returns focus to button', pg.evaluate("document.activeElement.id") == 'fb-open-btn')
    pg.set_viewport_size({'width': 390, 'height': 844}); pg.wait_for_timeout(200)
    pg.focus('#ft-fb'); pg.keyboard.press('Enter'); pg.wait_for_timeout(200)
    ok('phone: footer link opens dialog with focus inside', pg.evaluate("document.activeElement.id") == 'fb-message')
    pg.keyboard.press('Escape'); pg.wait_for_timeout(100)
    ok('phone: focus back to footer link', pg.evaluate("document.activeElement.id") == 'ft-fb')
    ok('no page errors', not errs, errs)
    # 4 GA timer race: consent '1' stored, user switches to No before 1.5 s
    c2 = b.new_context(); g2 = []; c2.route('**googletagmanager**', lambda r: (g2.append(1), r.abort()))
    c2.add_init_script("try{localStorage.setItem('ts_stats','1')}catch(e){}")
    q = c2.new_page(); q.goto(BASE + '/sl/privacy.html', wait_until='domcontentloaded'); q.wait_for_timeout(300)
    q.click('.consent-btn'); q.click('#ts-consent button[data-v="0"]'); q.wait_for_timeout(2500)
    ok('GA not loaded after quick No', len(g2) == 0 and not q.evaluate("!!document.querySelector('script[src*=googletagmanager]')"))
    c3 = b.new_context(); g3 = []; c3.route('**googletagmanager**', lambda r: (g3.append(1), r.abort()))
    c3.add_init_script("try{localStorage.setItem('ts_stats','1')}catch(e){}")
    r3 = c3.new_page(); r3.goto(BASE + '/sl/', wait_until='domcontentloaded'); r3.wait_for_timeout(2500)
    ok('GA still loads when allowed', len(g3) >= 1)
    # 5 eq-no contrast on Slovenia page
    s = c3.new_page(); s.goto(BASE + '/sl/slovenia.html', wait_until='domcontentloaded')
    cr = s.evaluate("""()=>{const el=document.querySelector('.eq-no'); if(!el) return null;
      const L=c=>{const m=c.match(/[\\d.]+/g).map(Number);const f=v=>{v/=255;return v<=.03928?v/12.92:Math.pow((v+.055)/1.055,2.4)};return .2126*f(m[0])+.7152*f(m[1])+.0722*f(m[2])};
      let bg=null,n=el; while(n){const c=getComputedStyle(n).backgroundColor; if(c&&!c.includes('0)')&&c!=='transparent'){bg=c;break} n=n.parentElement}
      const out=[]; el.querySelectorAll('*').forEach(x=>{if(x.childNodes.length&&x.textContent.trim()){const a=L(getComputedStyle(x).color),b=L(bg||'rgb(0,0,0)');out.push((Math.max(a,b)+.05)/(Math.min(a,b)+.05))}});
      const op=getComputedStyle(el).opacity; return {min:Math.min(...out),op}}""")
    ok('eq-no contrast >= 4.5 and no opacity', cr and cr['min'] >= 4.5 and cr['op'] == '1', cr)
    b.close()
print('RESULT', 'OK' if not fails else 'FAILED: ' + ', '.join(fails)); sys.exit(1 if fails else 0)
