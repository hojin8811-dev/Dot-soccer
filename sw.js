/*! 꼬마일레븐 FC v103 — 밸런스 대수술: 컨디션 게이트 40→30(드링크 1,200 유지) · 원정 중계권 2부 120→180(1부 260→320) · 사기 승+5/무-1/패-7(패배 시 실제 하락) · 1군 경기 EXP 1.5배(기본 70→105)와 골·도움 편중 완화(80/45→35/25) + DF·GK 클린시트 +40 · 결산 모달 재정 내역(시즌 종료 잔액·마지막 라운드 순수익·다음 시즌 지급 예정) · xG 결정 계수 +6% · 축구 구단 경영 RPG 서비스워커(오프라인 캐시, 네트워크 우선) */
var CACHE = 'dot-soccer-v103-20261207-1';
self.addEventListener('install', function (e) {
  e.waitUntil(
    caches.open(CACHE).then(function (c) {
      return c.addAll([
        './', './index.html', './manifest.webmanifest',
        './css/style.css?v=103&b=118', './js/data.js?v=103&b=118', './js/pvp.js?v=103&b=118', './js/match.js?v=103&b=118', './js/bgm.js?v=103&b=118', './js/game.js?v=103&b=118', './js/iap.js?v=103&b=118',
        './assets/ui/tab-home.webp?v=103&b=118', './assets/ui/tab-smatch.webp?v=103&b=118',
        './assets/ui/tab-squad.webp?v=103&b=118', './assets/ui/tab-club.webp?v=103&b=118',
        './assets/ui/tab-shop.webp?v=103&b=118',
        './assets/emblems/em-flame.webp?v=103&b=118', './assets/emblems/em-star.webp?v=103&b=118',
        './assets/emblems/em-bolt.webp?v=103&b=118', './assets/emblems/em-crown.webp?v=103&b=118',
        './assets/emblems/em-ball.webp?v=103&b=118', './assets/emblems/em-wave.webp?v=103&b=118',
        './assets/emblems/em-claw.webp?v=103&b=118', './assets/emblems/em-moon.webp?v=103&b=118',
        './assets/emblems/em-laurel.webp?v=103&b=118',
        './assets/hero-banner.jpg', './assets/secretaries/sec_haneul.webp', './assets/secretaries/sec_haneul_full.webp',
        './assets/lobby/title-splash.webp?v=103&b=118',
        './assets/opening/op-1.webp?v=103&b=118', './assets/opening/op-2.webp?v=103&b=118',
        './assets/opening/op-3.webp?v=103&b=118', './assets/opening/op-4.webp?v=103&b=118',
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
