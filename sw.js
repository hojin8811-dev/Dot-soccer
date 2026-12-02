/*! 꼬마일레븐 FC v73 — 포켓리그 톡-롤 드리블 · 크로스/패스 궤적 · 축구 구단 경영 RPG 서비스워커 (오프라인 캐시, 네트워크 우선) */
var CACHE = 'dot-soccer-v73-20261202';
self.addEventListener('install', function (e) {
  e.waitUntil(
    caches.open(CACHE).then(function (c) {
      return c.addAll([
        './', './index.html', './manifest.webmanifest',
        './css/style.css?v=73&b=76', './js/data.js?v=73&b=76', './js/pvp.js?v=73&b=76', './js/match.js?v=73&b=76', './js/bgm.js?v=73&b=76', './js/game.js?v=73&b=76',
        './assets/hero-banner.jpg',
        './assets/lobby/stadium-night.webp', './assets/lobby/locker-tactics.webp',
        './assets/lobby/youth-night.webp', './assets/lobby/trophy-room.webp',
        './assets/lobby/transfer-stage.webp',
        './assets/cutin/cutin-goal-shot.webp', './assets/cutin/cutin-gk-save.webp',
        './assets/cutin/cutin-header.webp', './assets/cutin/cutin-celebration.webp'
      ]).catch(function () {});
    }).then(function () { return self.skipWaiting(); })
  );
});

self.addEventListener('activate', function (e) {
  e.waitUntil(
    caches.keys().then(function (keys) {
      return Promise.all(keys.filter(function (k) { return k !== CACHE; }).map(function (k) {
        return caches.delete(k);
      }));
    }).then(function () { return self.clients.claim(); })
  );
});

/* 온라인이면 항상 최신 파일, 오프라인이면 캐시 */
self.addEventListener('fetch', function (e) {
  var req = e.request;
  if (req.method !== 'GET') { return; }
  var url = new URL(req.url);
  if (url.origin !== self.location.origin) { return; }
  e.respondWith(
    fetch(req, { cache: 'no-cache' }).then(function (res) {
      if (res && res.status === 200) {
        var copy = res.clone();
        caches.open(CACHE).then(function (c) { c.put(req, copy); }).catch(function () {});
      }
      return res;
    }).catch(function () {
      return caches.match(req).then(function (hit) {
        return hit || caches.match('./index.html');
      });
    })
  );
});
