/*! 꼬마일레븐 FC v140b(hotfix) — 이름 풀 정리(어색한 감독·선수 이름) · 유소년 코칭 500원 · 상단바 금화 즉시 차감. 이전: v140 — 경량화(사기·전술 연구소·각성 감춤) · 등급별 잠재 고정(69/79/89/100) · 리그별 AI 실제 전력 통일(2부 70~79 · 1부 80~89/최상위 89~91) · 7개 언어 문구. 이전: v139 — 오픈 선물 금카드(OVR 69 · 수비 2·미드 3) · 1부 승격 보너스 5,000원 · 2부 AI 전력 상향 · 900원 스킨 구매는 상점으로. 이전: v138 — 성향 변경권(990원) · 스카우트 광고 무료 갱신(하루 3회) · 반칙/프리킥 지점 수정 · 대표팀 차출 1~2경기 결장 · 순위표 조직력/전력 칩 · 가독성 전수 수정 · 금색 MOM 배지. 이전: v137 — 은퇴식 전용 일러스트(story-retire.webp) · 고별전 입장 수익 승 600·무 500·패 400원 · 고별전은 체력/컨디션 소모 0. 이전: v136 — 동(브론즈) 등급 청록→파랑 통일 · 마이팀 벤치 얼굴 32px · 유소년 승격 시즌 1명 · 유소년 오디션 시즌 2회. 이전: v135 — 정식 오픈 레전드 수비수 선물 · 초상화 700장 보정. 축구 구단 경영 RPG 서비스워커(오프라인 캐시, 네트워크 우선) */
var CACHE = 'dot-soccer-v140-20261209-2';
self.addEventListener('install', function (e) {
  e.waitUntil(
    caches.open(CACHE).then(function (c) {
      return c.addAll([
        './', './index.html', './manifest.webmanifest',
        './css/style.css?v=140&b=155', './js/data.js?v=140&b=155', './js/i18n.js?v=140&b=155', './js/i18n-dict.js?v=140&b=155',
        './js/i18n/mt-en.js?v=140&b=155', './js/i18n/mt-ja.js?v=140&b=155', './js/i18n/mt-zhtw.js?v=140&b=155',
        './js/i18n/mt-vi.js?v=140&b=155', './js/i18n/mt-es.js?v=140&b=155', './js/i18n/mt-pt.js?v=140&b=155',
        './js/i18n/mtx-en.js?v=140&b=155', './js/i18n/mtx-ja.js?v=140&b=155', './js/i18n/mtx-zhtw.js?v=140&b=155', './js/i18n/mtx-vi.js?v=140&b=155', './js/i18n/mtx-es.js?v=140&b=155', './js/i18n/mtx-pt.js?v=140&b=155',
        './js/i18n/patx-en.js?v=140&b=155', './js/i18n/patx-ja.js?v=140&b=155', './js/i18n/patx-zhtw.js?v=140&b=155', './js/i18n/patx-vi.js?v=140&b=155', './js/i18n/patx-es.js?v=140&b=155', './js/i18n/patx-pt.js?v=140&b=155',
        './js/i18n/names.js?v=140&b=155',
        './js/i18n/en.js?v=140&b=155', './js/i18n/ja.js?v=140&b=155', './js/i18n/zhtw.js?v=140&b=155',
        './js/i18n/vi.js?v=140&b=155', './js/i18n/es.js?v=140&b=155', './js/i18n/pt.js?v=140&b=155', './js/i18n/v112-en.js?v=140&b=155', './js/i18n/v112-ja.js?v=140&b=155', './js/i18n/v112-zhtw.js?v=140&b=155', './js/i18n/v112-vi.js?v=140&b=155', './js/i18n/v112-es.js?v=140&b=155', './js/i18n/v112-pt.js?v=140&b=155', './js/i18n/v113-en.js?v=140&b=155', './js/i18n/v113-ja.js?v=140&b=155', './js/i18n/v113-zhtw.js?v=140&b=155', './js/i18n/v113-vi.js?v=140&b=155', './js/i18n/v113-es.js?v=140&b=155', './js/i18n/v113-pt.js?v=140&b=155',
        './js/pvp.js?v=140&b=155', './js/v108.js?v=140&b=155', './js/v107.js?v=140&b=155', './js/v109.js?v=140&b=155', './js/v112.js?v=140&b=155', './js/v113.js?v=140&b=155', './js/match.js?v=140&b=155', './js/bgm.js?v=140&b=155', './js/game.js?v=140&b=155', './js/iap.js?v=140&b=155',
        './css/v122.css?v=140&b=155', './css/v123.css?v=140&b=155', './css/v124.css?v=140&b=155', './css/v125.css?v=140&b=155', './css/v126.css?v=140&b=155', './css/v127.css?v=140&b=155', './css/v128.css?v=140&b=155', './css/v129.css?v=140&b=155', './css/v130.css?v=140&b=155', './css/v131.css?v=140&b=155', './css/v132.css?v=140&b=155', './css/v133.css?v=140&b=155', './css/v121.css?v=140&b=155', './css/v114.css?v=140&b=155', './css/v120.css?v=140&b=155', './js/v114.js?v=140&b=155',
        './js/i18n/v114-en.js?v=140&b=155', './js/i18n/v121-en.js?v=140&b=155', './js/i18n/v114-ja.js?v=140&b=155', './js/i18n/v114-zhtw.js?v=140&b=155',
        './js/i18n/v114-vi.js?v=140&b=155', './js/i18n/v114-es.js?v=140&b=155', './js/i18n/v114-pt.js?v=140&b=155',
        './js/i18n/v133-en.js?v=140&b=155', './js/i18n/v134-en.js?v=140&b=155', './js/i18n/v134-ja.js?v=140&b=155', './js/i18n/v134-zhtw.js?v=140&b=155',
        './js/i18n/v134-vi.js?v=140&b=155', './js/i18n/v134-es.js?v=140&b=155', './js/i18n/v134-pt.js?v=140&b=155', './js/i18n/v133-ja.js?v=140&b=155', './js/i18n/v133-zhtw.js?v=140&b=155',
        './js/i18n/v133-vi.js?v=140&b=155', './js/i18n/v133-es.js?v=140&b=155', './js/i18n/v133-pt.js?v=140&b=155',
        './js/v135.js?v=140&b=155', './css/v135.css?v=140&b=155', './css/v137.css?v=140&b=155', './css/v138.css?v=140&b=155', './assets/story/story-retire.webp',
        './js/i18n/v138-en.js?v=140&b=155', './js/i18n/v138-ja.js?v=140&b=155', './js/i18n/v138-zhtw.js?v=140&b=155',
        './js/i18n/v138-vi.js?v=140&b=155', './js/i18n/v138-es.js?v=140&b=155', './js/i18n/v138-pt.js?v=140&b=155', './js/i18n/v140-en.js?v=140&b=155', './js/i18n/v140-ja.js?v=140&b=155', './js/i18n/v140-zhtw.js?v=140&b=155', './js/i18n/v140-vi.js?v=140&b=155', './js/i18n/v140-es.js?v=140&b=155', './js/i18n/v140-pt.js?v=140&b=155', './js/i18n/v140b-en.js?v=140&b=155', './js/i18n/v140b-ja.js?v=140&b=155', './js/i18n/v140b-zhtw.js?v=140&b=155', './js/i18n/v140b-vi.js?v=140&b=155', './js/i18n/v140b-es.js?v=140&b=155', './js/i18n/v140b-pt.js?v=140&b=155',
        './js/i18n/v135-en.js?v=140&b=155', './js/i18n/v135-ja.js?v=140&b=155', './js/i18n/v135-zhtw.js?v=140&b=155',
        './js/i18n/v135-vi.js?v=140&b=155', './js/i18n/v135-es.js?v=140&b=155', './js/i18n/v135-pt.js?v=140&b=155',
        './assets/buildings/bldg_tactics.webp', './assets/buildings/bldg_medical.webp',
        './assets/buildings/bldg_youth.webp', './assets/buildings/bldg_training.webp',
        './assets/buildings/bldg_hof.webp', './assets/buildings/bldg_smatch_stadium.webp',
        './assets/buildings/bldg_smatch_arena.webp', './assets/buildings/bldg_smatch_hall.webp',
        './assets/buildings/bldg_mkt_nego.webp', './assets/buildings/bldg_mkt_scout.webp',
        './assets/buildings/bldg_mkt_out.webp',
        './assets/ui/tab-home.webp?v=140&b=155', './assets/ui/tab-smatch.webp?v=140&b=155',
        './assets/ui/tab-squad.webp?v=140&b=155', './assets/ui/tab-club.webp?v=140&b=155',
        './assets/ui/tab-shop.webp?v=140&b=155',
        './assets/emblems/em-flame.webp?v=140&b=155', './assets/emblems/em-star.webp?v=140&b=155',
        './assets/emblems/em-bolt.webp?v=140&b=155', './assets/emblems/em-crown.webp?v=140&b=155',
        './assets/emblems/em-ball.webp?v=140&b=155', './assets/emblems/em-wave.webp?v=140&b=155',
        './assets/emblems/em-claw.webp?v=140&b=155', './assets/emblems/em-moon.webp?v=140&b=155',
        './assets/emblems/em-laurel.webp?v=140&b=155',
        './assets/hero-banner.jpg', './assets/secretaries/sec_haneul.webp', './assets/secretaries/sec_haneul_full.webp',
        './assets/secretaries/sec_haneul_full_2.webp', './assets/secretaries/sec_haneul_full_3.webp',
        './assets/secretaries/sec_junho.webp', './assets/secretaries/sec_junho_full_1.webp',
        './assets/secretaries/sec_junho_full_2.webp', './assets/secretaries/sec_junho_full_3.webp',
        './assets/lobby/title-splash.webp?v=140&b=155',
        './assets/opening/op-1.webp?v=140&b=155', './assets/opening/op-2.webp?v=140&b=155',
        './assets/opening/op-3.webp?v=140&b=155', './assets/opening/op-4.webp?v=140&b=155',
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
