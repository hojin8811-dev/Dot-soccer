/*! 꼬마일레븐 FC v121 — 전술판 MF 겹침 해소(밀집 포메이션 토큰 자동 배치) · 선택상자·입력 다크 에메랄드 통일 · 경기 후 비서 전신 브리핑(비주얼 노벨 대사창) · 토스트 콤팩트 · en 초기화/코치마크 번역. 이전: v120 에메랄드 데이 톤, v119 PK 골키퍼, v118 PK 무대, v117 감독별 고유 포메이션 3개, v116 가독성·이름 복구 · 축구 구단 경영 RPG 서비스워커(오프라인 캐시, 네트워크 우선) */
var CACHE = 'dot-soccer-v121-20261208-1';
self.addEventListener('install', function (e) {
  e.waitUntil(
    caches.open(CACHE).then(function (c) {
      return c.addAll([
        './', './index.html', './manifest.webmanifest',
        './css/style.css?v=121&b=136', './js/data.js?v=121&b=136', './js/i18n.js?v=121&b=136', './js/i18n-dict.js?v=121&b=136',
        './js/i18n/mt-en.js?v=121&b=136', './js/i18n/mt-ja.js?v=121&b=136', './js/i18n/mt-zhtw.js?v=121&b=136',
        './js/i18n/mt-vi.js?v=121&b=136', './js/i18n/mt-es.js?v=121&b=136', './js/i18n/mt-pt.js?v=121&b=136',
        './js/i18n/mtx-en.js?v=121&b=136', './js/i18n/mtx-ja.js?v=121&b=136', './js/i18n/mtx-zhtw.js?v=121&b=136', './js/i18n/mtx-vi.js?v=121&b=136', './js/i18n/mtx-es.js?v=121&b=136', './js/i18n/mtx-pt.js?v=121&b=136',
        './js/i18n/patx-en.js?v=121&b=136', './js/i18n/patx-ja.js?v=121&b=136', './js/i18n/patx-zhtw.js?v=121&b=136', './js/i18n/patx-vi.js?v=121&b=136', './js/i18n/patx-es.js?v=121&b=136', './js/i18n/patx-pt.js?v=121&b=136',
        './js/i18n/names.js?v=121&b=136',
        './js/i18n/en.js?v=121&b=136', './js/i18n/ja.js?v=121&b=136', './js/i18n/zhtw.js?v=121&b=136',
        './js/i18n/vi.js?v=121&b=136', './js/i18n/es.js?v=121&b=136', './js/i18n/pt.js?v=121&b=136', './js/i18n/v112-en.js?v=121&b=136', './js/i18n/v112-ja.js?v=121&b=136', './js/i18n/v112-zhtw.js?v=121&b=136', './js/i18n/v112-vi.js?v=121&b=136', './js/i18n/v112-es.js?v=121&b=136', './js/i18n/v112-pt.js?v=121&b=136', './js/i18n/v113-en.js?v=121&b=136', './js/i18n/v113-ja.js?v=121&b=136', './js/i18n/v113-zhtw.js?v=121&b=136', './js/i18n/v113-vi.js?v=121&b=136', './js/i18n/v113-es.js?v=121&b=136', './js/i18n/v113-pt.js?v=121&b=136',
        './js/pvp.js?v=121&b=136', './js/v108.js?v=121&b=136', './js/v107.js?v=121&b=136', './js/v109.js?v=121&b=136', './js/v112.js?v=121&b=136', './js/v113.js?v=121&b=136', './js/match.js?v=121&b=136', './js/bgm.js?v=121&b=136', './js/game.js?v=121&b=136', './js/iap.js?v=121&b=136',
        './css/v121.css?v=121&b=136', './css/v114.css?v=121&b=136', './css/v120.css?v=121&b=136', './js/v114.js?v=121&b=136',
        './js/i18n/v114-en.js?v=121&b=136', './js/i18n/v121-en.js?v=121&b=136', './js/i18n/v114-ja.js?v=121&b=136', './js/i18n/v114-zhtw.js?v=121&b=136',
        './js/i18n/v114-vi.js?v=121&b=136', './js/i18n/v114-es.js?v=121&b=136', './js/i18n/v114-pt.js?v=121&b=136',
        './assets/buildings/bldg_tactics.webp', './assets/buildings/bldg_medical.webp',
        './assets/buildings/bldg_youth.webp', './assets/buildings/bldg_training.webp',
        './assets/buildings/bldg_hof.webp', './assets/buildings/bldg_smatch_stadium.webp',
        './assets/buildings/bldg_smatch_arena.webp', './assets/buildings/bldg_smatch_hall.webp',
        './assets/buildings/bldg_mkt_nego.webp', './assets/buildings/bldg_mkt_scout.webp',
        './assets/buildings/bldg_mkt_out.webp',
        './assets/ui/tab-home.webp?v=121&b=136', './assets/ui/tab-smatch.webp?v=121&b=136',
        './assets/ui/tab-squad.webp?v=121&b=136', './assets/ui/tab-club.webp?v=121&b=136',
        './assets/ui/tab-shop.webp?v=121&b=136',
        './assets/emblems/em-flame.webp?v=121&b=136', './assets/emblems/em-star.webp?v=121&b=136',
        './assets/emblems/em-bolt.webp?v=121&b=136', './assets/emblems/em-crown.webp?v=121&b=136',
        './assets/emblems/em-ball.webp?v=121&b=136', './assets/emblems/em-wave.webp?v=121&b=136',
        './assets/emblems/em-claw.webp?v=121&b=136', './assets/emblems/em-moon.webp?v=121&b=136',
        './assets/emblems/em-laurel.webp?v=121&b=136',
        './assets/hero-banner.jpg', './assets/secretaries/sec_haneul.webp', './assets/secretaries/sec_haneul_full.webp',
        './assets/lobby/title-splash.webp?v=121&b=136',
        './assets/opening/op-1.webp?v=121&b=136', './assets/opening/op-2.webp?v=121&b=136',
        './assets/opening/op-3.webp?v=121&b=136', './assets/opening/op-4.webp?v=121&b=136',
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
