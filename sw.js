/*! 꼬마일레븐 FC v106 — 선수 개인 체력바(로테이션·벤치 자동 회복) · 기본 스폰서 제거 · 전술 연구소 가격 인하 + 선수 1명 전수(소모) · 특훈 특화 코스 5종 · 33세+ 노쇠 · U-18 상금 축소 · 2부 AI 소폭 상향 · 비서 경기 중 돌발 제보 · 축구 구단 경영 RPG 서비스워커(오프라인 캐시, 네트워크 우선) */
var CACHE = 'dot-soccer-v106-20261207-1';
self.addEventListener('install', function (e) {
  e.waitUntil(
    caches.open(CACHE).then(function (c) {
      return c.addAll([
        './', './index.html', './manifest.webmanifest',
        './css/style.css?v=106&b=121', './js/data.js?v=106&b=121', './js/pvp.js?v=106&b=121', './js/match.js?v=106&b=121', './js/bgm.js?v=106&b=121', './js/game.js?v=106&b=121', './js/iap.js?v=106&b=121',
        './assets/ui/tab-home.webp?v=106&b=121', './assets/ui/tab-smatch.webp?v=106&b=121',
        './assets/ui/tab-squad.webp?v=106&b=121', './assets/ui/tab-club.webp?v=106&b=121',
        './assets/ui/tab-shop.webp?v=106&b=121',
        './assets/emblems/em-flame.webp?v=106&b=121', './assets/emblems/em-star.webp?v=106&b=121',
        './assets/emblems/em-bolt.webp?v=106&b=121', './assets/emblems/em-crown.webp?v=106&b=121',
        './assets/emblems/em-ball.webp?v=106&b=121', './assets/emblems/em-wave.webp?v=106&b=121',
        './assets/emblems/em-claw.webp?v=106&b=121', './assets/emblems/em-moon.webp?v=106&b=121',
        './assets/emblems/em-laurel.webp?v=106&b=121',
        './assets/hero-banner.jpg', './assets/secretaries/sec_haneul.webp', './assets/secretaries/sec_haneul_full.webp',
        './assets/lobby/title-splash.webp?v=106&b=121',
        './assets/opening/op-1.webp?v=106&b=121', './assets/opening/op-2.webp?v=106&b=121',
        './assets/opening/op-3.webp?v=106&b=121', './assets/opening/op-4.webp?v=106&b=121',
        './assets/lobby/stadium-night.webp', './assets/lobby/locker-tactics.webp',
        './assets/lobby/youth-night.webp', './assets/lobby/trophy-room.webp',
        './assets/lobby/transfer-stage.webp',
        './assets/cutin/cutin-goal-shot.webp', './assets/cutin/cutin-gk-save.webp',
        './assets/cutin/cutin-header.webp', './assets/cutin/cutin-celebration.webp',
        './assets/story/story-callup.webp', './assets/story/story-release.webp',
        './assets/story/story-national.webp', './assets/story/story-offer.webp'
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
