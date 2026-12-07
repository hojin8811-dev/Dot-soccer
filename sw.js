/*! 꼬마일레븐 FC v104 — 테스트 기간 세이브 정리(1회성): saveFormat 없는 구세대 세이브를 부팅 때 한 번만 판정 — 1시즌 이상(season>1 · seasonOver · round>=38)만 살리고 saveFormat=2 를 찍어 다시 검사하지 않는다 · 시즌1 진행 중 세이브는 키를 지우고 창단식 새 게임으로 · 삭제된 구단에는 로비 첫 진입 1회 안내(확인 1개) · 축구 구단 경영 RPG 서비스워커(오프라인 캐시, 네트워크 우선) */
var CACHE = 'dot-soccer-v104-20261207-1';
self.addEventListener('install', function (e) {
  e.waitUntil(
    caches.open(CACHE).then(function (c) {
      return c.addAll([
        './', './index.html', './manifest.webmanifest',
        './css/style.css?v=104&b=119', './js/data.js?v=104&b=119', './js/pvp.js?v=104&b=119', './js/match.js?v=104&b=119', './js/bgm.js?v=104&b=119', './js/game.js?v=104&b=119', './js/iap.js?v=104&b=119',
        './assets/ui/tab-home.webp?v=104&b=119', './assets/ui/tab-smatch.webp?v=104&b=119',
        './assets/ui/tab-squad.webp?v=104&b=119', './assets/ui/tab-club.webp?v=104&b=119',
        './assets/ui/tab-shop.webp?v=104&b=119',
        './assets/emblems/em-flame.webp?v=104&b=119', './assets/emblems/em-star.webp?v=104&b=119',
        './assets/emblems/em-bolt.webp?v=104&b=119', './assets/emblems/em-crown.webp?v=104&b=119',
        './assets/emblems/em-ball.webp?v=104&b=119', './assets/emblems/em-wave.webp?v=104&b=119',
        './assets/emblems/em-claw.webp?v=104&b=119', './assets/emblems/em-moon.webp?v=104&b=119',
        './assets/emblems/em-laurel.webp?v=104&b=119',
        './assets/hero-banner.jpg', './assets/secretaries/sec_haneul.webp', './assets/secretaries/sec_haneul_full.webp',
        './assets/lobby/title-splash.webp?v=104&b=119',
        './assets/opening/op-1.webp?v=104&b=119', './assets/opening/op-2.webp?v=104&b=119',
        './assets/opening/op-3.webp?v=104&b=119', './assets/opening/op-4.webp?v=104&b=119',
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
