// TankSmart service worker.
// Pages: always try the network first, so prices are fresh when online.
// If there is no connection, show the last saved copy (latest prices seen on this phone).
var VERSION = 'ts-v3';
var CORE = ['/', '/index.html', '/manifest.webmanifest', '/assets/logo/icon-192.png', '/assets/logo/favicon.svg'];

self.addEventListener('install', function (e) {
  e.waitUntil(caches.open(VERSION).then(function (c) { return c.addAll(CORE); }).then(function () { return self.skipWaiting(); }));
});

self.addEventListener('activate', function (e) {
  e.waitUntil(caches.keys().then(function (keys) {
    return Promise.all(keys.filter(function (k) { return k !== VERSION; }).map(function (k) { return caches.delete(k); }));
  }).then(function () { return self.clients.claim(); }));
});

self.addEventListener('fetch', function (e) {
  var req = e.request;
  if (req.method !== 'GET') return;
  var url = new URL(req.url);
  if (url.origin !== self.location.origin) return;
  if (url.pathname.indexOf('/api/') === 0) return; // place search and routes always go to the network

  if (req.mode === 'navigate' || (req.headers.get('accept') || '').indexOf('text/html') !== -1) {
    e.respondWith(fetch(req).then(function (res) {
      if (res.ok) { var copy = res.clone(); caches.open(VERSION).then(function (c) { c.put(req, copy); }); }
      return res;
    }).catch(function () {
      return caches.match(req, { ignoreSearch: true }).then(function (hit) {
        if (hit) return hit;
        // not saved yet: try the saved home page in the same language, then the English one
        var m = url.pathname.match(/^\/(sl|hr|de|es|it|cs|uk)\//);
        var tries = m ? ['/' + m[1] + '/', '/' + m[1] + '/index.html', '/index.html', '/'] : ['/index.html', '/'];
        return tries.reduce(function (p, path) {
          return p.then(function (r) { return r || caches.match(path, { ignoreSearch: true }); });
        }, Promise.resolve(null)).then(function (r) {
          return r || new Response('<!doctype html><meta charset="utf-8"><meta name="viewport" content="width=device-width"><title>TankSmart</title><p style="font-family:sans-serif;padding:24px">Offline. TankSmart</p>', { headers: { 'Content-Type': 'text/html; charset=utf-8' } });
        });
      });
    }));
    return;
  }

  // icons, flags and other files: use the saved copy, refresh it in the background
  e.respondWith(caches.match(req).then(function (hit) {
    var net = fetch(req).then(function (res) {
      if (res.ok) { var copy = res.clone(); caches.open(VERSION).then(function (c) { c.put(req, copy); }); }
      return res;
    }).catch(function () { return hit; });
    return hit || net;
  }));
});
