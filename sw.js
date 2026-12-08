/*! 꼬마일레븐 FC v118 — PK 무대 그래픽 리뉴얼(야간 스타디움·관중석·광고판·원근 잔디·3D 골대/출렁이는 그물·키퍼 다이빙·공 잔상·골 폭죽·파워 조준 아크). 엔진·확률·xG·세이브 판정 무변경. 이전: v117 — 감독별 고유 포메이션 3개(주력·보편·특화). 모든 감독이 대형 3개를 들고 그 셋만 쓴다 — 마이팀 포메이션 칸은 3개 카드, 창단식·감독실·영입 카드에 3개 배지, 감독 교체 시 3개가 통째로 교체, 구세이브는 숙련도 보존한 채 자동 보정. 이전: v116 가독성·겹침·이름 복구 · v115 10시즌+ 장기 밸런스 · v114 건물 진입형 허브(캠퍼스 · 탭 순서 · 마이팀 4칸 · 벤치 ⓘ) · v113 하프타임 팀 토크 · v112 코믹 톤 · v109 7종 성향·국대 · v108 7개 언어·16개국 · v107 감독 스킬트리·월드컵·광장 · 축구 구단 경영 RPG 서비스워커(오프라인 캐시, 네트워크 우선) */
var CACHE = 'dot-soccer-v118-20261208-1';
self.addEventListener('install', function (e) {
  e.waitUntil(
    caches.open(CACHE).then(function (c) {
      return c.addAll([
        './', './index.html', './manifest.webmanifest',
        './css/style.css?v=118&b=133', './js/data.js?v=118&b=133', './js/i18n.js?v=118&b=133', './js/i18n-dict.js?v=118&b=133',
        './js/i18n/mt-en.js?v=118&b=133', './js/i18n/mt-ja.js?v=118&b=133', './js/i18n/mt-zhtw.js?v=118&b=133',
        './js/i18n/mt-vi.js?v=118&b=133', './js/i18n/mt-es.js?v=118&b=133', './js/i18n/mt-pt.js?v=118&b=133',
        './js/i18n/mtx-en.js?v=118&b=133', './js/i18n/mtx-ja.js?v=118&b=133', './js/i18n/mtx-zhtw.js?v=118&b=133', './js/i18n/mtx-vi.js?v=118&b=133', './js/i18n/mtx-es.js?v=118&b=133', './js/i18n/mtx-pt.js?v=118&b=133',
        './js/i18n/patx-en.js?v=118&b=133', './js/i18n/patx-ja.js?v=118&b=133', './js/i18n/patx-zhtw.js?v=118&b=133', './js/i18n/patx-vi.js?v=118&b=133', './js/i18n/patx-es.js?v=118&b=133', './js/i18n/patx-pt.js?v=118&b=133',
        './js/i18n/names.js?v=118&b=133',
        './js/i18n/en.js?v=118&b=133', './js/i18n/ja.js?v=118&b=133', './js/i18n/zhtw.js?v=118&b=133',
        './js/i18n/vi.js?v=118&b=133', './js/i18n/es.js?v=118&b=133', './js/i18n/pt.js?v=118&b=133', './js/i18n/v112-en.js?v=118&b=133', './js/i18n/v112-ja.js?v=118&b=133', './js/i18n/v112-zhtw.js?v=118&b=133', './js/i18n/v112-vi.js?v=118&b=133', './js/i18n/v112-es.js?v=118&b=133', './js/i18n/v112-pt.js?v=118&b=133', './js/i18n/v113-en.js?v=118&b=133', './js/i18n/v113-ja.js?v=118&b=133', './js/i18n/v113-zhtw.js?v=118&b=133', './js/i18n/v113-vi.js?v=118&b=133', './js/i18n/v113-es.js?v=118&b=133', './js/i18n/v113-pt.js?v=118&b=133',
        './js/pvp.js?v=118&b=133', './js/v108.js?v=118&b=133', './js/v107.js?v=118&b=133', './js/v109.js?v=118&b=133', './js/v112.js?v=118&b=133', './js/v113.js?v=118&b=133', './js/match.js?v=118&b=133', './js/bgm.js?v=118&b=133', './js/game.js?v=118&b=133', './js/iap.js?v=118&b=133',
        './css/v114.css?v=118&b=133', './js/v114.js?v=118&b=133',
        './js/i18n/v114-en.js?v=118&b=133', './js/i18n/v114-ja.js?v=118&b=133', './js/i18n/v114-zhtw.js?v=118&b=133',
        './js/i18n/v114-vi.js?v=118&b=133', './js/i18n/v114-es.js?v=118&b=133', './js/i18n/v114-pt.js?v=118&b=133',
        './assets/buildings/bldg_tactics.webp', './assets/buildings/bldg_medical.webp',
        './assets/buildings/bldg_youth.webp', './assets/buildings/bldg_training.webp',
        './assets/buildings/bldg_hof.webp', './assets/buildings/bldg_smatch_stadium.webp',
        './assets/buildings/bldg_smatch_arena.webp', './assets/buildings/bldg_smatch_hall.webp',
        './assets/buildings/bldg_mkt_nego.webp', './assets/buildings/bldg_mkt_scout.webp',
        './assets/buildings/bldg_mkt_out.webp',
        './assets/ui/tab-home.webp?v=118&b=133', './assets/ui/tab-smatch.webp?v=118&b=133',
        './assets/ui/tab-squad.webp?v=118&b=133', './assets/ui/tab-club.webp?v=118&b=133',
        './assets/ui/tab-shop.webp?v=118&b=133',
        './assets/emblems/em-flame.webp?v=118&b=133', './assets/emblems/em-star.webp?v=118&b=133',
        './assets/emblems/em-bolt.webp?v=118&b=133', './assets/emblems/em-crown.webp?v=118&b=133',
        './assets/emblems/em-ball.webp?v=118&b=133', './assets/emblems/em-wave.webp?v=118&b=133',
        './assets/emblems/em-claw.webp?v=118&b=133', './assets/emblems/em-moon.webp?v=118&b=133',
        './assets/emblems/em-laurel.webp?v=118&b=133',
        './assets/hero-banner.jpg', './assets/secretaries/sec_haneul.webp', './assets/secretaries/sec_haneul_full.webp',
        './assets/lobby/title-splash.webp?v=118&b=133',
        './assets/opening/op-1.webp?v=118&b=133', './assets/opening/op-2.webp?v=118&b=133',
        './assets/opening/op-3.webp?v=118&b=133', './assets/opening/op-4.webp?v=118&b=133',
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
