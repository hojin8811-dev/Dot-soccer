/*! 꼬마일레븐 FC v133 — 경제·금화·파산 패치(시즌 흑자 절반 INCOME_K 0.75→0.62 · 금화 충전 팩 2배 이상 10,000/35,000/70,000/150,000 · 보상형 광고 금화 1,000→500 · 1~3시즌 파산 보호/4시즌부터 실제 파산 · 리그 순위표 승·무·패 열 · 하프타임 교체창 하단 버튼 고정 · U-18 득점왕 폭주 완화 · 오프시즌 체력 회복 +45·최소 90). 이전: v132 — 1시즌 실전 시뮬 점검 패치(빠른 진행 하프타임 시트 정리 · 33세+ 노쇠 완만화 · 결산 지급 예정 승격/시상식 보너스 포함 · 수석코치 슈팅 문구). 이전: v131 — 구단 상점 '금화 충전' 4단계 · 감독 영입가 · 동 감독 EXP 너프 · 성향 핵심 라인 버프 · 전술 카드 24종 상향 · 등급별 사용 한도 · 수동 쿨타임 폐지. 축구 구단 경영 RPG 서비스워커(오프라인 캐시, 네트워크 우선) */
var CACHE = 'dot-soccer-v133-20261209-1';
self.addEventListener('install', function (e) {
  e.waitUntil(
    caches.open(CACHE).then(function (c) {
      return c.addAll([
        './', './index.html', './manifest.webmanifest',
        './css/style.css?v=133&b=148', './js/data.js?v=133&b=148', './js/i18n.js?v=133&b=148', './js/i18n-dict.js?v=133&b=148',
        './js/i18n/mt-en.js?v=133&b=148', './js/i18n/mt-ja.js?v=133&b=148', './js/i18n/mt-zhtw.js?v=133&b=148',
        './js/i18n/mt-vi.js?v=133&b=148', './js/i18n/mt-es.js?v=133&b=148', './js/i18n/mt-pt.js?v=133&b=148',
        './js/i18n/mtx-en.js?v=133&b=148', './js/i18n/mtx-ja.js?v=133&b=148', './js/i18n/mtx-zhtw.js?v=133&b=148', './js/i18n/mtx-vi.js?v=133&b=148', './js/i18n/mtx-es.js?v=133&b=148', './js/i18n/mtx-pt.js?v=133&b=148',
        './js/i18n/patx-en.js?v=133&b=148', './js/i18n/patx-ja.js?v=133&b=148', './js/i18n/patx-zhtw.js?v=133&b=148', './js/i18n/patx-vi.js?v=133&b=148', './js/i18n/patx-es.js?v=133&b=148', './js/i18n/patx-pt.js?v=133&b=148',
        './js/i18n/names.js?v=133&b=148',
        './js/i18n/en.js?v=133&b=148', './js/i18n/ja.js?v=133&b=148', './js/i18n/zhtw.js?v=133&b=148',
        './js/i18n/vi.js?v=133&b=148', './js/i18n/es.js?v=133&b=148', './js/i18n/pt.js?v=133&b=148', './js/i18n/v112-en.js?v=133&b=148', './js/i18n/v112-ja.js?v=133&b=148', './js/i18n/v112-zhtw.js?v=133&b=148', './js/i18n/v112-vi.js?v=133&b=148', './js/i18n/v112-es.js?v=133&b=148', './js/i18n/v112-pt.js?v=133&b=148', './js/i18n/v113-en.js?v=133&b=148', './js/i18n/v113-ja.js?v=133&b=148', './js/i18n/v113-zhtw.js?v=133&b=148', './js/i18n/v113-vi.js?v=133&b=148', './js/i18n/v113-es.js?v=133&b=148', './js/i18n/v113-pt.js?v=133&b=148',
        './js/pvp.js?v=133&b=148', './js/v108.js?v=133&b=148', './js/v107.js?v=133&b=148', './js/v109.js?v=133&b=148', './js/v112.js?v=133&b=148', './js/v113.js?v=133&b=148', './js/match.js?v=133&b=148', './js/bgm.js?v=133&b=148', './js/game.js?v=133&b=148', './js/iap.js?v=133&b=148',
        './css/v122.css?v=133&b=148', './css/v123.css?v=133&b=148', './css/v124.css?v=133&b=148', './css/v125.css?v=133&b=148', './css/v126.css?v=133&b=148', './css/v127.css?v=133&b=148', './css/v128.css?v=133&b=148', './css/v129.css?v=133&b=148', './css/v130.css?v=133&b=148', './css/v131.css?v=133&b=148', './css/v132.css?v=133&b=148', './css/v133.css?v=133&b=148', './css/v121.css?v=133&b=148', './css/v114.css?v=133&b=148', './css/v120.css?v=133&b=148', './js/v114.js?v=133&b=148',
        './js/i18n/v114-en.js?v=133&b=148', './js/i18n/v121-en.js?v=133&b=148', './js/i18n/v114-ja.js?v=133&b=148', './js/i18n/v114-zhtw.js?v=133&b=148',
        './js/i18n/v114-vi.js?v=133&b=148', './js/i18n/v114-es.js?v=133&b=148', './js/i18n/v114-pt.js?v=133&b=148',
        './js/i18n/v133-en.js?v=133&b=148', './js/i18n/v133-ja.js?v=133&b=148', './js/i18n/v133-zhtw.js?v=133&b=148',
        './js/i18n/v133-vi.js?v=133&b=148', './js/i18n/v133-es.js?v=133&b=148', './js/i18n/v133-pt.js?v=133&b=148',
        './assets/buildings/bldg_tactics.webp', './assets/buildings/bldg_medical.webp',
        './assets/buildings/bldg_youth.webp', './assets/buildings/bldg_training.webp',
        './assets/buildings/bldg_hof.webp', './assets/buildings/bldg_smatch_stadium.webp',
        './assets/buildings/bldg_smatch_arena.webp', './assets/buildings/bldg_smatch_hall.webp',
        './assets/buildings/bldg_mkt_nego.webp', './assets/buildings/bldg_mkt_scout.webp',
        './assets/buildings/bldg_mkt_out.webp',
        './assets/ui/tab-home.webp?v=133&b=148', './assets/ui/tab-smatch.webp?v=133&b=148',
        './assets/ui/tab-squad.webp?v=133&b=148', './assets/ui/tab-club.webp?v=133&b=148',
        './assets/ui/tab-shop.webp?v=133&b=148',
        './assets/emblems/em-flame.webp?v=133&b=148', './assets/emblems/em-star.webp?v=133&b=148',
        './assets/emblems/em-bolt.webp?v=133&b=148', './assets/emblems/em-crown.webp?v=133&b=148',
        './assets/emblems/em-ball.webp?v=133&b=148', './assets/emblems/em-wave.webp?v=133&b=148',
        './assets/emblems/em-claw.webp?v=133&b=148', './assets/emblems/em-moon.webp?v=133&b=148',
        './assets/emblems/em-laurel.webp?v=133&b=148',
        './assets/hero-banner.jpg', './assets/secretaries/sec_haneul.webp', './assets/secretaries/sec_haneul_full.webp',
        './assets/secretaries/sec_haneul_full_2.webp', './assets/secretaries/sec_haneul_full_3.webp',
        './assets/secretaries/sec_junho.webp', './assets/secretaries/sec_junho_full_1.webp',
        './assets/secretaries/sec_junho_full_2.webp', './assets/secretaries/sec_junho_full_3.webp',
        './assets/lobby/title-splash.webp?v=133&b=148',
        './assets/opening/op-1.webp?v=133&b=148', './assets/opening/op-2.webp?v=133&b=148',
        './assets/opening/op-3.webp?v=133&b=148', './assets/opening/op-4.webp?v=133&b=148',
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
