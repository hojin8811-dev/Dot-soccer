/*! 꼬마일레븐 FC v102c — 모달·버튼 글씨 가독성 긴급 패치(시트 28종 대비 4.5:1) · 오프닝 4컷은 창단 뒤로 · 창단식 광고 리롤(감독·선수 각 3회) · 드래프트 카드 나이 표시 · 창단식 3단계(C급 감독 택1·선수 드래프트) · 비서 안내 클릭 이동·친근한 톤 · 시작 컨디션 100 · U-18 2군 성장 ×1.2 · CF 포메이션 확장 · 시안 A BGM(로비·경기·빅매치 3테마 · 클라이맥스 레이어 · 사이드체인 펌핑 · 폰 스피커 EQ) · 왼쪽 플로팅 2.5D 독 · 2.5D 탭 아이콘 5종 · 2.5D 구단 엠블럼 9종 · 유소년 성장 완화 · 대표팀 차출 순환 · 빅클럽 오퍼 현실화 · 축구 구단 경영 RPG 서비스워커 (오프라인 캐시, 네트워크 우선) */
var CACHE = 'dot-soccer-v102c-20261207-1';
self.addEventListener('install', function (e) {
  e.waitUntil(
    caches.open(CACHE).then(function (c) {
      return c.addAll([
        './', './index.html', './manifest.webmanifest',
        './css/style.css?v=102&b=117', './js/data.js?v=102&b=117', './js/pvp.js?v=102&b=117', './js/match.js?v=102&b=117', './js/bgm.js?v=102&b=117', './js/game.js?v=102&b=117', './js/iap.js?v=102&b=117',
        './assets/ui/tab-home.webp?v=102&b=117', './assets/ui/tab-smatch.webp?v=102&b=117',
        './assets/ui/tab-squad.webp?v=102&b=117', './assets/ui/tab-club.webp?v=102&b=117',
        './assets/ui/tab-shop.webp?v=102&b=117',
        './assets/emblems/em-flame.webp?v=102&b=117', './assets/emblems/em-star.webp?v=102&b=117',
        './assets/emblems/em-bolt.webp?v=102&b=117', './assets/emblems/em-crown.webp?v=102&b=117',
        './assets/emblems/em-ball.webp?v=102&b=117', './assets/emblems/em-wave.webp?v=102&b=117',
        './assets/emblems/em-claw.webp?v=102&b=117', './assets/emblems/em-moon.webp?v=102&b=117',
        './assets/emblems/em-laurel.webp?v=102&b=117',
        './assets/hero-banner.jpg', './assets/secretaries/sec_haneul.webp', './assets/secretaries/sec_haneul_full.webp',
        './assets/lobby/title-splash.webp?v=102&b=117',
        './assets/opening/op-1.webp?v=102&b=117', './assets/opening/op-2.webp?v=102&b=117',
        './assets/opening/op-3.webp?v=102&b=117', './assets/opening/op-4.webp?v=102&b=117',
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
