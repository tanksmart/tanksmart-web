/* TankSmart: Google Analytics loads only after the visitor allows it.
   Choice is kept in this browser (ts_stats = '1' allowed, '0' declined). */
(function () {
  var KEY = 'ts_stats';
  var T = {
    sl: ['Statistika obiska (Google Analytics) pomaga izboljševati TankSmart. Jo dovoliš?', 'Dovolim', 'Ne', 'Več o tem'],
    en: ['Visit statistics (Google Analytics) help improve TankSmart. Do you allow them?', 'Allow', 'No', 'More about this'],
    hr: ['Statistika posjeta (Google Analytics) pomaže poboljšavati TankSmart. Dopuštaš li je?', 'Dopuštam', 'Ne', 'Više o tome'],
    de: ['Die Besuchsstatistik (Google Analytics) hilft, TankSmart zu verbessern. Erlaubst du sie?', 'Erlauben', 'Nein', 'Mehr dazu'],
    es: ['Las estadísticas de visitas (Google Analytics) ayudan a mejorar TankSmart. ¿Las permites?', 'Permitir', 'No', 'Más información'],
    it: ['Le statistiche delle visite (Google Analytics) aiutano a migliorare TankSmart. Le consenti?', 'Consenti', 'No', 'Maggiori informazioni'],
    cs: ['Statistika návštěv (Google Analytics) pomáhá zlepšovat TankSmart. Povolíš ji?', 'Povolit', 'Ne', 'Více o tom'],
    uk: ['Статистика відвідувань (Google Analytics) допомагає покращувати TankSmart. Дозволяєш її?', 'Дозволити', 'Ні', 'Детальніше']
  };
  function get() { try { return localStorage.getItem(KEY); } catch (e) { return null; } }
  function set(v) { try { localStorage.setItem(KEY, v); } catch (e) {} }
  var gaTimer = null;
  function loadGA() {
    gaTimer = null;
    if (get() !== '1') return;
    if (window.__tsGA) return; window.__tsGA = true;
    var s = document.createElement('script'); s.async = true;
    s.src = 'https://www.googletagmanager.com/gtag/js?id=G-89GFL248FV';
    document.head.appendChild(s);
  }
  function stopGA() {
    // switch off analytics that may already be running on this page and remove its cookies
    clearTimeout(gaTimer); gaTimer = null;
    window['ga-disable-G-89GFL248FV'] = true;
    var host = location.hostname.split('.'), domains = [''];
    for (var i = 0; i < host.length - 1; i++) domains.push('; domain=.' + host.slice(i).join('.'));
    document.cookie.split(';').forEach(function (c) {
      var n = c.split('=')[0].trim();
      if (n === '_ga' || n.indexOf('_ga_') === 0 || n === '_gid' || n === '_gat') {
        domains.forEach(function (d) { document.cookie = n + '=; expires=Thu, 01 Jan 1970 00:00:00 GMT; path=/' + d; });
      }
    });
  }
  function lang() { var l = (document.documentElement.lang || 'en').slice(0, 2); return T[l] ? l : 'en'; }
  function bar() {
    if (document.getElementById('ts-consent')) return;
    var t = T[lang()];
    var d = document.createElement('div');
    d.id = 'ts-consent'; d.setAttribute('role', 'region'); d.setAttribute('aria-label', t[3]);
    d.style.cssText = 'position:fixed;left:12px;right:12px;bottom:12px;z-index:300;max-width:640px;margin:0 auto;background:#1a1f26;color:#eef1f5;border:1px solid #f2c744;padding:14px 16px;font:14px/1.5 system-ui,sans-serif;box-shadow:0 6px 24px rgba(0,0,0,.45)';
    d.innerHTML = '<p style="margin:0 0 10px">' + t[0] + ' <a href="/' + lang() + '/privacy.html" style="color:#f2c744">' + t[3] + '</a></p>' +
      '<div style="display:flex;gap:8px;justify-content:flex-end"><button type="button" data-v="0" style="min-height:40px;padding:0 16px;background:transparent;color:#eef1f5;border:1px solid #5e6670;font:inherit;cursor:pointer">' + t[2] + '</button>' +
      '<button type="button" data-v="1" style="min-height:40px;padding:0 16px;background:#f2c744;color:#13161b;border:none;font:inherit;font-weight:600;cursor:pointer">' + t[1] + '</button></div>';
    d.addEventListener('click', function (e) {
      var v = e.target && e.target.getAttribute && e.target.getAttribute('data-v');
      if (v === null || v === undefined) return;
      set(v); d.remove(); if (v === '1') { window['ga-disable-G-89GFL248FV'] = false; loadGA(); } else stopGA();
    });
    document.body.appendChild(d);
  }
  window.tsConsentReset = function () { clearTimeout(gaTimer); gaTimer = null; try { localStorage.removeItem(KEY); } catch (e) {} bar(); };
  function start() {
    var v = get();
    if (v === '1') gaTimer = setTimeout(loadGA, 1500);
    else if (v !== '0') bar();
  }
  if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', start); else start();
})();
