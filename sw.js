/*! 꼬마일레븐 FC v128 — 진짜 축구 움직임(포메이션별 고유 대형·터치라인 개입 즉시 반영+전술 화살표·블록 슬라이드·파포스트 쇄도·사이드 전환·개인 성향) · 변형 포메이션 좌표 정상화 + 세부 포지션 표기 · CAP/PK/FK/CK/ALL 배지 · 경기장 ALL 배지 · 폭죽·엠블럼 스킨 단품 900원 과금 · 보상형 광고 금화 1,000 · 팬 2,000명당 홈 입장료 +1%(최대 +10%). 이전: v127 — 📖 구단 백과사전 6탭 · 스카우팅 리포트 실제화 · 로비 빈 띠 제거. 이전: v126 — 체력 가격 개편 600원·개인 회복 60원. 이전: v125 — 개성(특기) 8종 실제 효과 + 상세보기 +효과 · 각성 잠재 +2/즉시 OVR +1 · 미출전 벤치 경험치 50% · 스페셜 비서 상시 버프 2줄 · 구단주 응원 팩 매 시즌 지원금 1,500. 축구 구단 경영 RPG 서비스워커(오프라인 캐시, 네트워크 우선) */
var CACHE = 'dot-soccer-v128-20261209-1';
self.addEventListener('install', function (e) {
  e.waitUntil(
    caches.open(CACHE).then(function (c) {
      return c.addAll([
        './', './index.html', './manifest.webmanifest',
        './css/style.css?v=128&b=143', './js/data.js?v=128&b=143', './js/i18n.js?v=128&b=143', './js/i18n-dict.js?v=128&b=143',
        './js/i18n/mt-en.js?v=128&b=143', './js/i18n/mt-ja.js?v=128&b=143', './js/i18n/mt-zhtw.js?v=128&b=143',
        './js/i18n/mt-vi.js?v=128&b=143', './js/i18n/mt-es.js?v=128&b=143', './js/i18n/mt-pt.js?v=128&b=143',
        './js/i18n/mtx-en.js?v=128&b=143', './js/i18n/mtx-ja.js?v=128&b=143', './js/i18n/mtx-zhtw.js?v=128&b=143', './js/i18n/mtx-vi.js?v=128&b=143', './js/i18n/mtx-es.js?v=128&b=143', './js/i18n/mtx-pt.js?v=128&b=143',
        './js/i18n/patx-en.js?v=128&b=143', './js/i18n/patx-ja.js?v=128&b=143', './js/i18n/patx-zhtw.js?v=128&b=143', './js/i18n/patx-vi.js?v=128&b=143', './js/i18n/patx-es.js?v=128&b=143', './js/i18n/patx-pt.js?v=128&b=143',
        './js/i18n/names.js?v=128&b=143',
        './js/i18n/en.js?v=128&b=143', './js/i18n/ja.js?v=128&b=143', './js/i18n/zhtw.js?v=128&b=143',
        './js/i18n/vi.js?v=128&b=143', './js/i18n/es.js?v=128&b=143', './js/i18n/pt.js?v=128&b=143', './js/i18n/v112-en.js?v=128&b=143', './js/i18n/v112-ja.js?v=128&b=143', './js/i18n/v112-zhtw.js?v=128&b=143', './js/i18n/v112-vi.js?v=128&b=143', './js/i18n/v112-es.js?v=128&b=143', './js/i18n/v112-pt.js?v=128&b=143', './js/i18n/v113-en.js?v=128&b=143', './js/i18n/v113-ja.js?v=128&b=143', './js/i18n/v113-zhtw.js?v=128&b=143', './js/i18n/v113-vi.js?v=128&b=143', './js/i18n/v113-es.js?v=128&b=143', './js/i18n/v113-pt.js?v=128&b=143',
        './js/pvp.js?v=128&b=143', './js/v108.js?v=128&b=143', './js/v107.js?v=128&b=143', './js/v109.js?v=128&b=143', './js/v112.js?v=128&b=143', './js/v113.js?v=128&b=143', './js/match.js?v=128&b=143', './js/bgm.js?v=128&b=143', './js/game.js?v=128&b=143', './js/iap.js?v=128&b=143',
        './css/v122.css?v=128&b=143', './css/v123.css?v=128&b=143', './css/v124.css?v=128&b=143', './css/v125.css?v=128&b=143', './css/v126.css?v=128&b=143', './css/v127.css?v=128&b=143', './css/v128.css?v=128&b=143', './css/v121.css?v=128&b=143', './css/v114.css?v=128&b=143', './css/v120.css?v=128&b=143', './js/v114.js?v=128&b=143',
        './js/i18n/v114-en.js?v=128&b=143', './js/i18n/v121-en.js?v=128&b=143', './js/i18n/v114-ja.js?v=128&b=143', './js/i18n/v114-zhtw.js?v=128&b=143',
        './js/i18n/v114-vi.js?v=128&b=143', './js/i18n/v114-es.js?v=128&b=143', './js/i18n/v114-pt.js?v=128&b=143',
        './assets/buildings/bldg_tactics.webp', './assets/buildings/bldg_medical.webp',
        './assets/buildings/bldg_youth.webp', './assets/buildings/bldg_training.webp',
        './assets/buildings/bldg_hof.webp', './assets/buildings/bldg_smatch_stadium.webp',
        './assets/buildings/bldg_smatch_arena.webp', './assets/buildings/bldg_smatch_hall.webp',
        './assets/buildings/bldg_mkt_nego.webp', './assets/buildings/bldg_mkt_scout.webp',
        './assets/buildings/bldg_mkt_out.webp',
        './assets/ui/tab-home.webp?v=128&b=143', './assets/ui/tab-smatch.webp?v=128&b=143',
        './assets/ui/tab-squad.webp?v=128&b=143', './assets/ui/tab-club.webp?v=128&b=143',
        './assets/ui/tab-shop.webp?v=128&b=143',
        './assets/emblems/em-flame.webp?v=128&b=143', './assets/emblems/em-star.webp?v=128&b=143',
        './assets/emblems/em-bolt.webp?v=128&b=143', './assets/emblems/em-crown.webp?v=128&b=143',
        './assets/emblems/em-ball.webp?v=128&b=143', './assets/emblems/em-wave.webp?v=128&b=143',
        './assets/emblems/em-claw.webp?v=128&b=143', './assets/emblems/em-moon.webp?v=128&b=143',
        './assets/emblems/em-laurel.webp?v=128&b=143',
        './assets/hero-banner.jpg', './assets/secretaries/sec_haneul.webp', './assets/secretaries/sec_haneul_full.webp',
        './assets/secretaries/sec_haneul_full_2.webp', './assets/secretaries/sec_haneul_full_3.webp',
        './assets/secretaries/sec_junho.webp', './assets/secretaries/sec_junho_full_1.webp',
        './assets/secretaries/sec_junho_full_2.webp', './assets/secretaries/sec_junho_full_3.webp',
        './assets/lobby/title-splash.webp?v=128&b=143',
        './assets/opening/op-1.webp?v=128&b=143', './assets/opening/op-2.webp?v=128&b=143',
        './assets/opening/op-3.webp?v=128&b=143', './assets/opening/op-4.webp?v=128&b=143',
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
