/* Holiday decoration: falling snowflakes and twinkling stars in the page header.
   Switches itself off from 7 January 2027. Remove this file and its <script> tags after the holidays. */
(function () {
  if (new Date() >= new Date('2027-01-07T00:00:00')) return;
  var box = document.querySelector('.hero') || document.querySelector('header');
  if (!box) return;
  var css = '.ts-xmas-host{position:relative;overflow:hidden}.ts-xmas-host>*:not(.ts-xmas){position:relative;z-index:1}' +
    '.ts-xmas{position:absolute;inset:0;pointer-events:none;z-index:0}' +
    '.ts-xmas .sf{position:absolute;top:-14px;color:#fff;opacity:.35;font-style:normal;animation:ts-fall linear infinite}' +
    '.ts-xmas .tw{position:absolute;line-height:0;animation:ts-tw ease-in-out infinite;filter:drop-shadow(0 0 3px rgba(255,215,94,.7))}' +
    '@keyframes ts-fall{to{transform:translateY(240px) rotate(120deg)}}' +
    '@keyframes ts-tw{0%,100%{opacity:.15;transform:scale(.6)}50%{opacity:1;transform:scale(1)}}' +
    '@media (prefers-reduced-motion:reduce){.ts-xmas .sf{display:none}.ts-xmas .tw{animation:none;opacity:.6}}';
  var st = document.createElement('style'); st.textContent = css; document.head.appendChild(st);
  var star = function (sz, col) {
    return '<svg viewBox="0 0 20 20" width="' + sz + '" height="' + sz + '"><path d="M10 0C10.8 6.5 13.5 9.2 20 10C13.5 10.8 10.8 13.5 10 20C9.2 13.5 6.5 10.8 0 10C6.5 9.2 9.2 6.5 10 0Z" fill="' + col + '"/></svg>';
  };
  var flakes = [[12,-5,13,9,3],[25,20,10,11,7],[38,60,14,8,1],[47,5,9,12,10],[58,45,12,10,4],[66,70,15,9,8],[73,15,11,13,2],[81,55,9,8,6],[89,30,13,11,11],[95,75,10,10,5],[5,40,12,12,9],[18,85,9,9,0],[52,90,11,13,12],[34,35,10,7,6]];
  var stars = [[6,9,12,'#fff3c4',2.4,.3],[30,4,10,'#ffd75e',2.9,1.1],[52,2,12,'#ffffff',2.1,2.0],[74,5,14,'#ffd75e',3.1,.6],[90,16,10,'#fff3c4',2.6,1.7],[14,37,8,'#ffd75e',2.2,.9],[62,41,10,'#ffffff',2.8,2.4],[86,48,12,'#ffd75e',2.5,1.4],[40,55,8,'#fff3c4',3.0,.2]];
  var h = '';
  flakes.forEach(function (f) {
    h += '<i class="sf" style="left:' + f[0] + '%;top:' + f[1] + '%;font-size:' + f[2] + 'px;animation-duration:' + f[3] + 's;animation-delay:-' + f[4] + 's">❄&#xFE0E;</i>';
  });
  stars.forEach(function (s) {
    h += '<b class="tw" style="left:' + s[0] + '%;top:' + s[1] + '%;animation-duration:' + s[4] + 's;animation-delay:-' + s[5] + 's">' + star(s[2], s[3]) + '</b>';
  });
  var layer = document.createElement('div'); layer.className = 'ts-xmas'; layer.setAttribute('aria-hidden', 'true'); layer.innerHTML = h;
  box.classList.add('ts-xmas-host'); box.insertBefore(layer, box.firstChild);
})();
