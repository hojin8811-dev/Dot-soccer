/*! 꼬마일레븐 FC v130 — 경기 중 체력 구간 패널티(주황 -10%·빨강 -20%) · 시작 체력 N → N분에 빨강 · 능력치(패스·수비·슛·GK)가 그대로 나오는 판정 · 컨디션/체력 표기 분리 · 교체는 컨디션 우선 · 출전 시간 비례 컨디션 차감. 이전: v129 — 로비 하단 빈 띠 '완전' 제거(#screen-home 세로 flex 로 남는 높이를 정확히 분배) + 미니 버튼 글자 폭 보존(📺 회복 +10 (3/3) 말줄임 0) + 타일 제목 한 줄 고정(이적시장·스카우트 쪼개짐 0). 이전: v128 — 진짜 축구 움직임(포메이션별 고유 대형·터치라인 개입 즉시 반영+전술 화살표·블록 슬라이드·파포스트 쇄도·사이드 전환·개인 성향) · 변형 포메이션 좌표 정상화 + 세부 포지션 표기 · CAP/PK/FK/CK/ALL 배지 · 폭죽·엠블럼 스킨 단품 900원 과금 · 보상형 광고 금화 1,000 · 팬 2,000명당 홈 입장료 +1%(최대 +10%). 이전: v127 — 📖 구단 백과사전 6탭 · 스카우팅 리포트 실제화 · 로비 빈 띠 제거. 축구 구단 경영 RPG 서비스워커(오프라인 캐시, 네트워크 우선) */
var CACHE = 'dot-soccer-v130-20261209-1';
self.addEventListener('install', function (e) {
  e.waitUntil(
    caches.open(CACHE).then(function (c) {
      return c.addAll([
        './', './index.html', './manifest.webmanifest',
        './css/style.css?v=130&b=145', './js/data.js?v=130&b=145', './js/i18n.js?v=130&b=145', './js/i18n-dict.js?v=130&b=145',
        './js/i18n/mt-en.js?v=130&b=145', './js/i18n/mt-ja.js?v=130&b=145', './js/i18n/mt-zhtw.js?v=130&b=145',
        './js/i18n/mt-vi.js?v=130&b=145', './js/i18n/mt-es.js?v=130&b=145', './js/i18n/mt-pt.js?v=130&b=145',
        './js/i18n/mtx-en.js?v=130&b=145', './js/i18n/mtx-ja.js?v=130&b=145', './js/i18n/mtx-zhtw.js?v=130&b=145', './js/i18n/mtx-vi.js?v=130&b=145', './js/i18n/mtx-es.js?v=130&b=145', './js/i18n/mtx-pt.js?v=130&b=145',
        './js/i18n/patx-en.js?v=130&b=145', './js/i18n/patx-ja.js?v=130&b=145', './js/i18n/patx-zhtw.js?v=130&b=145', './js/i18n/patx-vi.js?v=130&b=145', './js/i18n/patx-es.js?v=130&b=145', './js/i18n/patx-pt.js?v=130&b=145',
        './js/i18n/names.js?v=130&b=145',
        './js/i18n/en.js?v=130&b=145', './js/i18n/ja.js?v=130&b=145', './js/i18n/zhtw.js?v=130&b=145',
        './js/i18n/vi.js?v=130&b=145', './js/i18n/es.js?v=130&b=145', './js/i18n/pt.js?v=130&b=145', './js/i18n/v112-en.js?v=130&b=145', './js/i18n/v112-ja.js?v=130&b=145', './js/i18n/v112-zhtw.js?v=130&b=145', './js/i18n/v112-vi.js?v=130&b=145', './js/i18n/v112-es.js?v=130&b=145', './js/i18n/v112-pt.js?v=130&b=145', './js/i18n/v113-en.js?v=130&b=145', './js/i18n/v113-ja.js?v=130&b=145', './js/i18n/v113-zhtw.js?v=130&b=145', './js/i18n/v113-vi.js?v=130&b=145', './js/i18n/v113-es.js?v=130&b=145', './js/i18n/v113-pt.js?v=130&b=145',
        './js/pvp.js?v=130&b=145', './js/v108.js?v=130&b=145', './js/v107.js?v=130&b=145', './js/v109.js?v=130&b=145', './js/v112.js?v=130&b=145', './js/v113.js?v=130&b=145', './js/match.js?v=130&b=145', './js/bgm.js?v=130&b=145', './js/game.js?v=130&b=145', './js/iap.js?v=130&b=145',
        './css/v122.css?v=130&b=145', './css/v123.css?v=130&b=145', './css/v124.css?v=130&b=145', './css/v125.css?v=130&b=145', './css/v126.css?v=130&b=145', './css/v127.css?v=130&b=145', './css/v128.css?v=130&b=145', './css/v129.css?v=130&b=145', './css/v130.css?v=130&b=145', './css/v121.css?v=130&b=145', './css/v114.css?v=130&b=145', './css/v120.css?v=130&b=145', './js/v114.js?v=130&b=145',
        './js/i18n/v114-en.js?v=130&b=145', './js/i18n/v121-en.js?v=130&b=145', './js/i18n/v114-ja.js?v=130&b=145', './js/i18n/v114-zhtw.js?v=130&b=145',
        './js/i18n/v114-vi.js?v=130&b=145', './js/i18n/v114-es.js?v=130&b=145', './js/i18n/v114-pt.js?v=130&b=145',
        './assets/buildings/bldg_tactics.webp', './assets/buildings/bldg_medical.webp',
        './assets/buildings/bldg_youth.webp', './assets/buildings/bldg_training.webp',
        './assets/buildings/bldg_hof.webp', './assets/buildings/bldg_smatch_stadium.webp',
        './assets/buildings/bldg_smatch_arena.webp', './assets/buildings/bldg_smatch_hall.webp',
        './assets/buildings/bldg_mkt_nego.webp', './assets/buildings/bldg_mkt_scout.webp',
        './assets/buildings/bldg_mkt_out.webp',
        './assets/ui/tab-home.webp?v=130&b=145', './assets/ui/tab-smatch.webp?v=130&b=145',
        './assets/ui/tab-squad.webp?v=130&b=145', './assets/ui/tab-club.webp?v=130&b=145',
        './assets/ui/tab-shop.webp?v=130&b=145',
        './assets/emblems/em-flame.webp?v=130&b=145', './assets/emblems/em-star.webp?v=130&b=145',
        './assets/emblems/em-bolt.webp?v=130&b=145', './assets/emblems/em-crown.webp?v=130&b=145',
        './assets/emblems/em-ball.webp?v=130&b=145', './assets/emblems/em-wave.webp?v=130&b=145',
        './assets/emblems/em-claw.webp?v=130&b=145', './assets/emblems/em-moon.webp?v=130&b=145',
        './assets/emblems/em-laurel.webp?v=130&b=145',
        './assets/hero-banner.jpg', './assets/secretaries/sec_haneul.webp', './assets/secretaries/sec_haneul_full.webp',
        './assets/secretaries/sec_haneul_full_2.webp', './assets/secretaries/sec_haneul_full_3.webp',
        './assets/secretaries/sec_junho.webp', './assets/secretaries/sec_junho_full_1.webp',
        './assets/secretaries/sec_junho_full_2.webp', './assets/secretaries/sec_junho_full_3.webp',
        './assets/lobby/title-splash.webp?v=130&b=145',
        './assets/opening/op-1.webp?v=130&b=145', './assets/opening/op-2.webp?v=130&b=145',
        './assets/opening/op-3.webp?v=130&b=145', './assets/opening/op-4.webp?v=130&b=145',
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
