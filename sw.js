/*! 꼬마일레븐 FC v111 — 감독 성향 배지(창단식 감독 카드·감독실 히어로·보유·영입 후보) · 창단 완료 후 오프닝 4컷 항상 표시 · 7종 성향 색 분리(빨주노초파남보) · 7종 성향 팀컬러(2·4·6·8·10 / 감독 ×1.5)·7각 상성 · 국가대표팀 개편(1부 우승 해금·전 구단 선발·국민 여론·5경기) · 7개 언어(한·영·일·번체·베트남·스페인·포르투갈) · 16개국 시작 리그 · 감독별 특화 스킬트리(시즌 게이트) · 선수 성향 시너지 · 4시즌마다 국가대표팀 월드컵 · AI 동반 성장 · 구장 프레스티지/전지훈련 골드 싱크 · 스페셜 비서 10명 메인+서브 · 골 폭죽/엠블럼 스킨 상점 · 유저 대전 광장 · 축구 구단 경영 RPG 서비스워커(오프라인 캐시, 네트워크 우선) */
var CACHE = 'dot-soccer-v111-20261208-1';
self.addEventListener('install', function (e) {
  e.waitUntil(
    caches.open(CACHE).then(function (c) {
      return c.addAll([
        './', './index.html', './manifest.webmanifest',
        './css/style.css?v=111&b=126', './js/data.js?v=111&b=126', './js/i18n.js?v=111&b=126', './js/i18n-dict.js?v=111&b=126',
        './js/i18n/mt-en.js?v=111&b=126', './js/i18n/mt-ja.js?v=111&b=126', './js/i18n/mt-zhtw.js?v=111&b=126',
        './js/i18n/mt-vi.js?v=111&b=126', './js/i18n/mt-es.js?v=111&b=126', './js/i18n/mt-pt.js?v=111&b=126',
        './js/i18n/mtx-en.js?v=111&b=126', './js/i18n/mtx-ja.js?v=111&b=126', './js/i18n/mtx-zhtw.js?v=111&b=126', './js/i18n/mtx-vi.js?v=111&b=126', './js/i18n/mtx-es.js?v=111&b=126', './js/i18n/mtx-pt.js?v=111&b=126',
        './js/i18n/patx-en.js?v=111&b=126', './js/i18n/patx-ja.js?v=111&b=126', './js/i18n/patx-zhtw.js?v=111&b=126', './js/i18n/patx-vi.js?v=111&b=126', './js/i18n/patx-es.js?v=111&b=126', './js/i18n/patx-pt.js?v=111&b=126',
        './js/i18n/names.js?v=111&b=126',
        './js/i18n/en.js?v=111&b=126', './js/i18n/ja.js?v=111&b=126', './js/i18n/zhtw.js?v=111&b=126',
        './js/i18n/vi.js?v=111&b=126', './js/i18n/es.js?v=111&b=126', './js/i18n/pt.js?v=111&b=126',
        './js/pvp.js?v=111&b=126', './js/v108.js?v=111&b=126', './js/v107.js?v=111&b=126', './js/v109.js?v=111&b=126', './js/match.js?v=111&b=126', './js/bgm.js?v=111&b=126', './js/game.js?v=111&b=126', './js/iap.js?v=111&b=126',
        './assets/ui/tab-home.webp?v=111&b=126', './assets/ui/tab-smatch.webp?v=111&b=126',
        './assets/ui/tab-squad.webp?v=111&b=126', './assets/ui/tab-club.webp?v=111&b=126',
        './assets/ui/tab-shop.webp?v=111&b=126',
        './assets/emblems/em-flame.webp?v=111&b=126', './assets/emblems/em-star.webp?v=111&b=126',
        './assets/emblems/em-bolt.webp?v=111&b=126', './assets/emblems/em-crown.webp?v=111&b=126',
        './assets/emblems/em-ball.webp?v=111&b=126', './assets/emblems/em-wave.webp?v=111&b=126',
        './assets/emblems/em-claw.webp?v=111&b=126', './assets/emblems/em-moon.webp?v=111&b=126',
        './assets/emblems/em-laurel.webp?v=111&b=126',
        './assets/hero-banner.jpg', './assets/secretaries/sec_haneul.webp', './assets/secretaries/sec_haneul_full.webp',
        './assets/lobby/title-splash.webp?v=111&b=126',
        './assets/opening/op-1.webp?v=111&b=126', './assets/opening/op-2.webp?v=111&b=126',
        './assets/opening/op-3.webp?v=111&b=126', './assets/opening/op-4.webp?v=111&b=126',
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
