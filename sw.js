/*! 꼬마일레븐 FC v127 — 📖 구단 백과사전 6탭(성장·각성/성향·특기/전술·경기/체력·구단/대회·감독/유소년·이적) · 첫 브리핑 뒤 자동 열림 · [? 가이드] 진입 강화 · 로비 하단 빈 띠 제거. 이전: v126 — 체력 가격 개편 600원·개인 회복 60원. 이전: v125 — 개성(특기) 8종 실제 효과 + 상세보기 +효과 · 각성 잠재 +2/즉시 OVR +1 · 미출전 벤치 경험치 50% · 스페셜 비서 상시 버프 2줄 · 구단주 응원 팩 매 시즌 지원금 1,500. 이전: v122 — 비서 12명 전신 3포즈(보고마다 회전) · 새 기본 비서 강준호 · 한하늘 스페셜 승격. 이전: v120 에메랄드 데이 톤, v119 PK 골키퍼, v118 PK 무대, v117 감독별 고유 포메이션 3개, v116 가독성·이름 복구 · 축구 구단 경영 RPG 서비스워커(오프라인 캐시, 네트워크 우선) */
var CACHE = 'dot-soccer-v127-20261209-1';
self.addEventListener('install', function (e) {
  e.waitUntil(
    caches.open(CACHE).then(function (c) {
      return c.addAll([
        './', './index.html', './manifest.webmanifest',
        './css/style.css?v=127&b=142', './js/data.js?v=127&b=142', './js/i18n.js?v=127&b=142', './js/i18n-dict.js?v=127&b=142',
        './js/i18n/mt-en.js?v=127&b=142', './js/i18n/mt-ja.js?v=127&b=142', './js/i18n/mt-zhtw.js?v=127&b=142',
        './js/i18n/mt-vi.js?v=127&b=142', './js/i18n/mt-es.js?v=127&b=142', './js/i18n/mt-pt.js?v=127&b=142',
        './js/i18n/mtx-en.js?v=127&b=142', './js/i18n/mtx-ja.js?v=127&b=142', './js/i18n/mtx-zhtw.js?v=127&b=142', './js/i18n/mtx-vi.js?v=127&b=142', './js/i18n/mtx-es.js?v=127&b=142', './js/i18n/mtx-pt.js?v=127&b=142',
        './js/i18n/patx-en.js?v=127&b=142', './js/i18n/patx-ja.js?v=127&b=142', './js/i18n/patx-zhtw.js?v=127&b=142', './js/i18n/patx-vi.js?v=127&b=142', './js/i18n/patx-es.js?v=127&b=142', './js/i18n/patx-pt.js?v=127&b=142',
        './js/i18n/names.js?v=127&b=142',
        './js/i18n/en.js?v=127&b=142', './js/i18n/ja.js?v=127&b=142', './js/i18n/zhtw.js?v=127&b=142',
        './js/i18n/vi.js?v=127&b=142', './js/i18n/es.js?v=127&b=142', './js/i18n/pt.js?v=127&b=142', './js/i18n/v112-en.js?v=127&b=142', './js/i18n/v112-ja.js?v=127&b=142', './js/i18n/v112-zhtw.js?v=127&b=142', './js/i18n/v112-vi.js?v=127&b=142', './js/i18n/v112-es.js?v=127&b=142', './js/i18n/v112-pt.js?v=127&b=142', './js/i18n/v113-en.js?v=127&b=142', './js/i18n/v113-ja.js?v=127&b=142', './js/i18n/v113-zhtw.js?v=127&b=142', './js/i18n/v113-vi.js?v=127&b=142', './js/i18n/v113-es.js?v=127&b=142', './js/i18n/v113-pt.js?v=127&b=142',
        './js/pvp.js?v=127&b=142', './js/v108.js?v=127&b=142', './js/v107.js?v=127&b=142', './js/v109.js?v=127&b=142', './js/v112.js?v=127&b=142', './js/v113.js?v=127&b=142', './js/match.js?v=127&b=142', './js/bgm.js?v=127&b=142', './js/game.js?v=127&b=142', './js/iap.js?v=127&b=142',
        './css/v122.css?v=127&b=142', './css/v123.css?v=127&b=142', './css/v124.css?v=127&b=142', './css/v125.css?v=127&b=142', './css/v126.css?v=127&b=142', './css/v127.css?v=127&b=142', './css/v121.css?v=127&b=142', './css/v114.css?v=127&b=142', './css/v120.css?v=127&b=142', './js/v114.js?v=127&b=142',
        './js/i18n/v114-en.js?v=127&b=142', './js/i18n/v121-en.js?v=127&b=142', './js/i18n/v114-ja.js?v=127&b=142', './js/i18n/v114-zhtw.js?v=127&b=142',
        './js/i18n/v114-vi.js?v=127&b=142', './js/i18n/v114-es.js?v=127&b=142', './js/i18n/v114-pt.js?v=127&b=142',
        './assets/buildings/bldg_tactics.webp', './assets/buildings/bldg_medical.webp',
        './assets/buildings/bldg_youth.webp', './assets/buildings/bldg_training.webp',
        './assets/buildings/bldg_hof.webp', './assets/buildings/bldg_smatch_stadium.webp',
        './assets/buildings/bldg_smatch_arena.webp', './assets/buildings/bldg_smatch_hall.webp',
        './assets/buildings/bldg_mkt_nego.webp', './assets/buildings/bldg_mkt_scout.webp',
        './assets/buildings/bldg_mkt_out.webp',
        './assets/ui/tab-home.webp?v=127&b=142', './assets/ui/tab-smatch.webp?v=127&b=142',
        './assets/ui/tab-squad.webp?v=127&b=142', './assets/ui/tab-club.webp?v=127&b=142',
        './assets/ui/tab-shop.webp?v=127&b=142',
        './assets/emblems/em-flame.webp?v=127&b=142', './assets/emblems/em-star.webp?v=127&b=142',
        './assets/emblems/em-bolt.webp?v=127&b=142', './assets/emblems/em-crown.webp?v=127&b=142',
        './assets/emblems/em-ball.webp?v=127&b=142', './assets/emblems/em-wave.webp?v=127&b=142',
        './assets/emblems/em-claw.webp?v=127&b=142', './assets/emblems/em-moon.webp?v=127&b=142',
        './assets/emblems/em-laurel.webp?v=127&b=142',
        './assets/hero-banner.jpg', './assets/secretaries/sec_haneul.webp', './assets/secretaries/sec_haneul_full.webp',
        './assets/secretaries/sec_haneul_full_2.webp', './assets/secretaries/sec_haneul_full_3.webp',
        './assets/secretaries/sec_junho.webp', './assets/secretaries/sec_junho_full_1.webp',
        './assets/secretaries/sec_junho_full_2.webp', './assets/secretaries/sec_junho_full_3.webp',
        './assets/lobby/title-splash.webp?v=127&b=142',
        './assets/opening/op-1.webp?v=127&b=142', './assets/opening/op-2.webp?v=127&b=142',
        './assets/opening/op-3.webp?v=127&b=142', './assets/opening/op-4.webp?v=127&b=142',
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
