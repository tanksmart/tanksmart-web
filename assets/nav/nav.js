/* TankSmart: "back" returns to the page you came from, and long pages get a back-to-top button. */
(function () {
  var L = { sl: ['Nazaj', 'Na vrh'], en: ['Back', 'Back to top'], hr: ['Natrag', 'Na vrh'], de: ['Zurück', 'Nach oben'], es: ['Volver', 'Volver arriba'], it: ['Indietro', 'Torna su'], cs: ['Zpět', 'Nahoru'], uk: ['Назад', 'Нагору'] };
  function t(i) { var l = (document.documentElement.lang || 'en').slice(0, 2); return (L[l] || L.en)[i]; }
  function sameSiteReferrer() {
    try {
      if (!document.referrer) return null;
      var r = new URL(document.referrer);
      if (r.host !== location.host) return null;
      if (r.pathname === location.pathname) return null;
      return r;
    } catch (e) { return null; }
  }
  function setupBack() {
    var a = document.getElementById('back-link'); if (!a) return;
    var r = sameSiteReferrer(); if (!r) return;
    var target = r.pathname + r.search + r.hash;
    var cur = a.getAttribute('href') || '';
    // came from somewhere other than the usual parent page: say "Back" and go there
    if (cur.split('?')[0] !== r.pathname) { a.textContent = '← ' + t(0); a.setAttribute('href', target); }
    a.addEventListener('click', function (e) {
      if (window.history.length > 1) { e.preventDefault(); window.history.back(); }
    });
  }
  function setupTop() {
    if (document.querySelector('.to-top')) return;
    var b = document.createElement('button');
    b.type = 'button'; b.className = 'ts-top'; b.textContent = '↑';
    b.setAttribute('aria-label', t(1));
    var wide = window.matchMedia && window.matchMedia('(min-width: 481px)').matches && document.getElementById('fb-open-btn');
    b.style.cssText = 'position:fixed;right:16px;bottom:' + (wide ? '76px' : '16px') + ';z-index:150;width:44px;height:44px;border-radius:50%;border:none;background:#f2c744;color:#13161b;font-size:1.2rem;font-weight:700;cursor:pointer;box-shadow:0 4px 14px rgba(0,0,0,.35);display:none';
    b.addEventListener('click', function () { window.scrollTo({ top: 0, behavior: 'smooth' }); });
    document.body.appendChild(b);
    var on = function () { b.style.display = (window.scrollY > 700 && document.body.scrollHeight > window.innerHeight * 2) ? 'block' : 'none'; };
    window.addEventListener('scroll', on, { passive: true }); on();
  }
  function start() { setupBack(); setupTop(); }
  // run after the page's own setup, which may rewrite the back link
  if (document.readyState === 'complete') setTimeout(start, 0); else document.addEventListener('DOMContentLoaded', function () { setTimeout(start, 0); });
})();
