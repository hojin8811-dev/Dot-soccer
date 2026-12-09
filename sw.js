/*! 꼬마일레븐 FC v131 — 구단 상점 '금화 충전' 4단계(1,200→5,000 · 3,300→15,000 · 5,500→30,000 · 9,900→65,000, 소모성·현재 구단 즉시 지급) · 감독 영입가 5,000/15,000/30,000/65,000 · 동 감독 EXP 너프(유소년 +5%·선수 +0%) · 은/금/레전드 성향 핵심 라인 버프(+1/+2/+2) · 전술 카드 24종 상향 · 등급별 사용 한도 동3/은4/금5/레6 · 수동 쿨타임 폐지 · [자동] 6장 덱 무작위·등급 간격(28/21/17/14분) 균등 발동. 이전: v130 — 경기 중 체력 구간 패널티(주황 -10%·빨강 -20%) · 시작 체력 N → N분에 빨강 · 능력치가 그대로 나오는 판정 · 컨디션/체력 표기 분리. 축구 구단 경영 RPG 서비스워커(오프라인 캐시, 네트워크 우선) */
var CACHE = 'dot-soccer-v131-20261209-1';
self.addEventListener('install', function (e) {
  e.waitUntil(
    caches.open(CACHE).then(function (c) {
      return c.addAll([
        './', './index.html', './manifest.webmanifest',
        './css/style.css?v=131&b=146', './js/data.js?v=131&b=146', './js/i18n.js?v=131&b=146', './js/i18n-dict.js?v=131&b=146',
        './js/i18n/mt-en.js?v=131&b=146', './js/i18n/mt-ja.js?v=131&b=146', './js/i18n/mt-zhtw.js?v=131&b=146',
        './js/i18n/mt-vi.js?v=131&b=146', './js/i18n/mt-es.js?v=131&b=146', './js/i18n/mt-pt.js?v=131&b=146',
        './js/i18n/mtx-en.js?v=131&b=146', './js/i18n/mtx-ja.js?v=131&b=146', './js/i18n/mtx-zhtw.js?v=131&b=146', './js/i18n/mtx-vi.js?v=131&b=146', './js/i18n/mtx-es.js?v=131&b=146', './js/i18n/mtx-pt.js?v=131&b=146',
        './js/i18n/patx-en.js?v=131&b=146', './js/i18n/patx-ja.js?v=131&b=146', './js/i18n/patx-zhtw.js?v=131&b=146', './js/i18n/patx-vi.js?v=131&b=146', './js/i18n/patx-es.js?v=131&b=146', './js/i18n/patx-pt.js?v=131&b=146',
        './js/i18n/names.js?v=131&b=146',
        './js/i18n/en.js?v=131&b=146', './js/i18n/ja.js?v=131&b=146', './js/i18n/zhtw.js?v=131&b=146',
        './js/i18n/vi.js?v=131&b=146', './js/i18n/es.js?v=131&b=146', './js/i18n/pt.js?v=131&b=146', './js/i18n/v112-en.js?v=131&b=146', './js/i18n/v112-ja.js?v=131&b=146', './js/i18n/v112-zhtw.js?v=131&b=146', './js/i18n/v112-vi.js?v=131&b=146', './js/i18n/v112-es.js?v=131&b=146', './js/i18n/v112-pt.js?v=131&b=146', './js/i18n/v113-en.js?v=131&b=146', './js/i18n/v113-ja.js?v=131&b=146', './js/i18n/v113-zhtw.js?v=131&b=146', './js/i18n/v113-vi.js?v=131&b=146', './js/i18n/v113-es.js?v=131&b=146', './js/i18n/v113-pt.js?v=131&b=146',
        './js/pvp.js?v=131&b=146', './js/v108.js?v=131&b=146', './js/v107.js?v=131&b=146', './js/v109.js?v=131&b=146', './js/v112.js?v=131&b=146', './js/v113.js?v=131&b=146', './js/match.js?v=131&b=146', './js/bgm.js?v=131&b=146', './js/game.js?v=131&b=146', './js/iap.js?v=131&b=146',
        './css/v122.css?v=131&b=146', './css/v123.css?v=131&b=146', './css/v124.css?v=131&b=146', './css/v125.css?v=131&b=146', './css/v126.css?v=131&b=146', './css/v127.css?v=131&b=146', './css/v128.css?v=131&b=146', './css/v129.css?v=131&b=146', './css/v130.css?v=131&b=146', './css/v131.css?v=131&b=146', './css/v121.css?v=131&b=146', './css/v114.css?v=131&b=146', './css/v120.css?v=131&b=146', './js/v114.js?v=131&b=146',
        './js/i18n/v114-en.js?v=131&b=146', './js/i18n/v121-en.js?v=131&b=146', './js/i18n/v114-ja.js?v=131&b=146', './js/i18n/v114-zhtw.js?v=131&b=146',
        './js/i18n/v114-vi.js?v=131&b=146', './js/i18n/v114-es.js?v=131&b=146', './js/i18n/v114-pt.js?v=131&b=146',
        './assets/buildings/bldg_tactics.webp', './assets/buildings/bldg_medical.webp',
        './assets/buildings/bldg_youth.webp', './assets/buildings/bldg_training.webp',
        './assets/buildings/bldg_hof.webp', './assets/buildings/bldg_smatch_stadium.webp',
        './assets/buildings/bldg_smatch_arena.webp', './assets/buildings/bldg_smatch_hall.webp',
        './assets/buildings/bldg_mkt_nego.webp', './assets/buildings/bldg_mkt_scout.webp',
        './assets/buildings/bldg_mkt_out.webp',
        './assets/ui/tab-home.webp?v=131&b=146', './assets/ui/tab-smatch.webp?v=131&b=146',
        './assets/ui/tab-squad.webp?v=131&b=146', './assets/ui/tab-club.webp?v=131&b=146',
        './assets/ui/tab-shop.webp?v=131&b=146',
        './assets/emblems/em-flame.webp?v=131&b=146', './assets/emblems/em-star.webp?v=131&b=146',
        './assets/emblems/em-bolt.webp?v=131&b=146', './assets/emblems/em-crown.webp?v=131&b=146',
        './assets/emblems/em-ball.webp?v=131&b=146', './assets/emblems/em-wave.webp?v=131&b=146',
        './assets/emblems/em-claw.webp?v=131&b=146', './assets/emblems/em-moon.webp?v=131&b=146',
        './assets/emblems/em-laurel.webp?v=131&b=146',
        './assets/hero-banner.jpg', './assets/secretaries/sec_haneul.webp', './assets/secretaries/sec_haneul_full.webp',
        './assets/secretaries/sec_haneul_full_2.webp', './assets/secretaries/sec_haneul_full_3.webp',
        './assets/secretaries/sec_junho.webp', './assets/secretaries/sec_junho_full_1.webp',
        './assets/secretaries/sec_junho_full_2.webp', './assets/secretaries/sec_junho_full_3.webp',
        './assets/lobby/title-splash.webp?v=131&b=146',
        './assets/opening/op-1.webp?v=131&b=146', './assets/opening/op-2.webp?v=131&b=146',
        './assets/opening/op-3.webp?v=131&b=146', './assets/opening/op-4.webp?v=131&b=146',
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
