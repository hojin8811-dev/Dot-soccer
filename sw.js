/*! 꼬마일레븐 FC v101 — 두꺼운 앤틱 골드 UI 프레임 · 시안 A BGM(로비·경기·빅매치 3테마 · 클라이맥스 레이어 · 사이드체인 펌핑 · 폰 스피커 EQ) · 왼쪽 플로팅 2.5D 독 · 2.5D 탭 아이콘 5종 · 2.5D 구단 엠블럼 9종 · 유소년 성장 완화 · 대표팀 차출 순환 · 빅클럽 오퍼 현실화 · 축구 구단 경영 RPG 서비스워커 (오프라인 캐시, 네트워크 우선) */
var CACHE = 'dot-soccer-v101-20261207';
self.addEventListener('install', function (e) {
  e.waitUntil(
    caches.open(CACHE).then(function (c) {
      return c.addAll([
        './', './index.html', './manifest.webmanifest',
        './css/style.css?v=101&b=113', './js/data.js?v=101&b=113', './js/pvp.js?v=101&b=113', './js/match.js?v=101&b=113', './js/bgm.js?v=101&b=113', './js/game.js?v=101&b=113', './js/iap.js?v=101&b=113',
        './assets/ui/tab-home.webp?v=101&b=113', './assets/ui/tab-smatch.webp?v=101&b=113',
        './assets/ui/tab-squad.webp?v=101&b=113', './assets/ui/tab-club.webp?v=101&b=113',
        './assets/ui/tab-shop.webp?v=101&b=113',
        './assets/emblems/em-flame.webp?v=101&b=113', './assets/emblems/em-star.webp?v=101&b=113',
        './assets/emblems/em-bolt.webp?v=101&b=113', './assets/emblems/em-crown.webp?v=101&b=113',
        './assets/emblems/em-ball.webp?v=101&b=113', './assets/emblems/em-wave.webp?v=101&b=113',
        './assets/emblems/em-claw.webp?v=101&b=113', './assets/emblems/em-moon.webp?v=101&b=113',
        './assets/emblems/em-laurel.webp?v=101&b=113',
        './assets/hero-banner.jpg', './assets/secretaries/sec_haneul.webp', './assets/secretaries/sec_haneul_full.webp',
        './assets/lobby/title-splash.webp?v=101&b=113',
        './assets/opening/op-1.webp?v=101&b=113', './assets/opening/op-2.webp?v=101&b=113',
        './assets/opening/op-3.webp?v=101&b=113', './assets/opening/op-4.webp?v=101&b=113',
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
