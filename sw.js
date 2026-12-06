/*! 꼬마일레븐 FC v96d — 원형 토큰 중계 연출 · 모달 다크 통일(방향 마커 · 공중볼 고도 · 패스 줄기 · 리시브 링 · 킥 아크 · 광각 카메라) · 관리자 전용 테스트 상점(IAP 브리지 · 스페셜 비서 단품 · 세이브 슬롯 · 편의/광고제거 패스 · 구단주 팩) · PK 직접 차기 · 오프닝 4컷 · 축구 구단 경영 RPG 서비스워커 (오프라인 캐시, 네트워크 우선) */
var CACHE = 'dot-soccer-v97-20261206b';
self.addEventListener('install', function (e) {
  e.waitUntil(
    caches.open(CACHE).then(function (c) {
      return c.addAll([
        './', './index.html', './manifest.webmanifest',
        './css/style.css?v=97&b=107', './js/data.js?v=97&b=107', './js/pvp.js?v=97&b=107', './js/match.js?v=97&b=107', './js/bgm.js?v=97&b=107', './js/game.js?v=97&b=107', './js/iap.js?v=97&b=107',
        './assets/hero-banner.jpg', './assets/secretaries/sec_haneul.webp', './assets/secretaries/sec_haneul_full.webp',
        './assets/lobby/title-splash.webp?v=97&b=107',
        './assets/opening/op-1.webp?v=97&b=107', './assets/opening/op-2.webp?v=97&b=107',
        './assets/opening/op-3.webp?v=97&b=107', './assets/opening/op-4.webp?v=97&b=107',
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
