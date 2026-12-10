/*! 꼬마일레븐 FC v141e — 기본(평면) 뷰 투영·골키퍼 위치를 배경 사진 실측에 정밀 정합 · 창단 첫 감독 모달 문구. 이전: v141b — 표시 xG 실제 축구 기준(빗나간 슈팅도 찬스만큼) · 첫 시작/초기화 후 오픈 선물 즉시 표시 · 터치라인 압박·수비 라인 5단계 · 드로어 불투명 · CB 간격·줄 맞춤. 이전: v141 — 신규 여성 비서 2종(김다정·차유나 · 2,500원 · 전신 5컷) · 8대 장면 일러스트(협상·오피셜·우승·계약·빅매치·월드컵·클럽 월드컵·진급) 배너. 이전: v140c — 비서 전신 흰 공백·흰 테 전수 제거(12명 × 5포즈 = 60장) · 전신 일러스트 4·5번(승리·분석) 24장 추가. 이전: v140b — 이름 풀 정리 · 유소년 코칭 500원 · 상단바 금화 즉시 차감. 이전: v140 — 경량화(사기·전술 연구소·각성 감춤) · 등급별 잠재 고정(69/79/89/100) · 리그별 AI 실제 전력 통일(2부 70~79 · 1부 80~89/최상위 89~91) · 7개 언어 문구. 이전: v139 — 오픈 선물 금카드(OVR 69 · 수비 2·미드 3) · 1부 승격 보너스 5,000원 · 900원 스킨 구매는 상점으로. 축구 구단 경영 RPG 서비스워커(오프라인 캐시, 네트워크 우선) */
var CACHE = 'dot-soccer-v141e-20261210-1';
self.addEventListener('install', function (e) {
  e.waitUntil(
    caches.open(CACHE).then(function (c) {
      return c.addAll([
        './', './index.html', './manifest.webmanifest',
        './css/style.css?v=141&b=161', './js/data.js?v=141&b=161', './js/i18n.js?v=141&b=161', './js/i18n-dict.js?v=141&b=161',
        './js/i18n/mt-en.js?v=141&b=161', './js/i18n/mt-ja.js?v=141&b=161', './js/i18n/mt-zhtw.js?v=141&b=161',
        './js/i18n/mt-vi.js?v=141&b=161', './js/i18n/mt-es.js?v=141&b=161', './js/i18n/mt-pt.js?v=141&b=161',
        './js/i18n/mtx-en.js?v=141&b=161', './js/i18n/mtx-ja.js?v=141&b=161', './js/i18n/mtx-zhtw.js?v=141&b=161', './js/i18n/mtx-vi.js?v=141&b=161', './js/i18n/mtx-es.js?v=141&b=161', './js/i18n/mtx-pt.js?v=141&b=161',
        './js/i18n/patx-en.js?v=141&b=161', './js/i18n/patx-ja.js?v=141&b=161', './js/i18n/patx-zhtw.js?v=141&b=161', './js/i18n/patx-vi.js?v=141&b=161', './js/i18n/patx-es.js?v=141&b=161', './js/i18n/patx-pt.js?v=141&b=161',
        './js/i18n/names.js?v=141&b=161',
        './js/i18n/en.js?v=141&b=161', './js/i18n/ja.js?v=141&b=161', './js/i18n/zhtw.js?v=141&b=161',
        './js/i18n/vi.js?v=141&b=161', './js/i18n/es.js?v=141&b=161', './js/i18n/pt.js?v=141&b=161', './js/i18n/v112-en.js?v=141&b=161', './js/i18n/v112-ja.js?v=141&b=161', './js/i18n/v112-zhtw.js?v=141&b=161', './js/i18n/v112-vi.js?v=141&b=161', './js/i18n/v112-es.js?v=141&b=161', './js/i18n/v112-pt.js?v=141&b=161', './js/i18n/v113-en.js?v=141&b=161', './js/i18n/v113-ja.js?v=141&b=161', './js/i18n/v113-zhtw.js?v=141&b=161', './js/i18n/v113-vi.js?v=141&b=161', './js/i18n/v113-es.js?v=141&b=161', './js/i18n/v113-pt.js?v=141&b=161',
        './js/pvp.js?v=141&b=161', './js/v108.js?v=141&b=161', './js/v107.js?v=141&b=161', './js/v109.js?v=141&b=161', './js/v112.js?v=141&b=161', './js/v113.js?v=141&b=161', './js/match.js?v=141&b=161', './js/bgm.js?v=141&b=161', './js/game.js?v=141&b=161', './js/iap.js?v=141&b=161',
        './css/v122.css?v=141&b=161', './css/v123.css?v=141&b=161', './css/v124.css?v=141&b=161', './css/v125.css?v=141&b=161', './css/v126.css?v=141&b=161', './css/v127.css?v=141&b=161', './css/v128.css?v=141&b=161', './css/v129.css?v=141&b=161', './css/v130.css?v=141&b=161', './css/v131.css?v=141&b=161', './css/v132.css?v=141&b=161', './css/v133.css?v=141&b=161', './css/v121.css?v=141&b=161', './css/v114.css?v=141&b=161', './css/v120.css?v=141&b=161', './js/v114.js?v=141&b=161',
        './js/i18n/v114-en.js?v=141&b=161', './js/i18n/v121-en.js?v=141&b=161', './js/i18n/v114-ja.js?v=141&b=161', './js/i18n/v114-zhtw.js?v=141&b=161',
        './js/i18n/v114-vi.js?v=141&b=161', './js/i18n/v114-es.js?v=141&b=161', './js/i18n/v114-pt.js?v=141&b=161',
        './js/i18n/v133-en.js?v=141&b=161', './js/i18n/v134-en.js?v=141&b=161', './js/i18n/v134-ja.js?v=141&b=161', './js/i18n/v134-zhtw.js?v=141&b=161',
        './js/i18n/v134-vi.js?v=141&b=161', './js/i18n/v134-es.js?v=141&b=161', './js/i18n/v134-pt.js?v=141&b=161', './js/i18n/v133-ja.js?v=141&b=161', './js/i18n/v133-zhtw.js?v=141&b=161',
        './js/i18n/v133-vi.js?v=141&b=161', './js/i18n/v133-es.js?v=141&b=161', './js/i18n/v133-pt.js?v=141&b=161',
        './js/v135.js?v=141&b=161', './css/v141b.css?v=141&b=161', './js/i18n/v141b-en.js?v=141&b=161', './js/i18n/v141b-ja.js?v=141&b=161', './js/i18n/v141b-zhtw.js?v=141&b=161', './js/i18n/v141b-vi.js?v=141&b=161', './js/i18n/v141b-es.js?v=141&b=161', './js/i18n/v141b-pt.js?v=141&b=161', './js/i18n/v141e-en.js?v=141&b=161', './js/i18n/v141e-ja.js?v=141&b=161', './js/i18n/v141e-zhtw.js?v=141&b=161', './js/i18n/v141e-vi.js?v=141&b=161', './js/i18n/v141e-es.js?v=141&b=161', './js/i18n/v141e-pt.js?v=141&b=161', './css/v135.css?v=141&b=161', './css/v137.css?v=141&b=161', './css/v138.css?v=141&b=161', './assets/story/story-retire.webp',
        './js/i18n/v138-en.js?v=141&b=161', './js/i18n/v138-ja.js?v=141&b=161', './js/i18n/v138-zhtw.js?v=141&b=161',
        './js/i18n/v138-vi.js?v=141&b=161', './js/i18n/v138-es.js?v=141&b=161', './js/i18n/v138-pt.js?v=141&b=161', './js/i18n/v140-en.js?v=141&b=161', './js/i18n/v140-ja.js?v=141&b=161', './js/i18n/v140-zhtw.js?v=141&b=161', './js/i18n/v140-vi.js?v=141&b=161', './js/i18n/v140-es.js?v=141&b=161', './js/i18n/v140-pt.js?v=141&b=161', './js/i18n/v140b-en.js?v=141&b=161', './js/i18n/v140b-ja.js?v=141&b=161', './js/i18n/v140b-zhtw.js?v=141&b=161', './js/i18n/v140b-vi.js?v=141&b=161', './js/i18n/v140b-es.js?v=141&b=161', './js/i18n/v140b-pt.js?v=141&b=161',
        './js/i18n/v135-en.js?v=141&b=161', './js/i18n/v135-ja.js?v=141&b=161', './js/i18n/v135-zhtw.js?v=141&b=161',
        './js/i18n/v135-vi.js?v=141&b=161', './js/i18n/v135-es.js?v=141&b=161', './js/i18n/v135-pt.js?v=141&b=161',
        './assets/buildings/bldg_tactics.webp', './assets/buildings/bldg_medical.webp',
        './assets/buildings/bldg_youth.webp', './assets/buildings/bldg_training.webp',
        './assets/buildings/bldg_hof.webp', './assets/buildings/bldg_smatch_stadium.webp',
        './assets/buildings/bldg_smatch_arena.webp', './assets/buildings/bldg_smatch_hall.webp',
        './assets/buildings/bldg_mkt_nego.webp', './assets/buildings/bldg_mkt_scout.webp',
        './assets/buildings/bldg_mkt_out.webp',
        './assets/ui/tab-home.webp?v=141&b=161', './assets/ui/tab-smatch.webp?v=141&b=161',
        './assets/ui/tab-squad.webp?v=141&b=161', './assets/ui/tab-club.webp?v=141&b=161',
        './assets/ui/tab-shop.webp?v=141&b=161',
        './assets/emblems/em-flame.webp?v=141&b=161', './assets/emblems/em-star.webp?v=141&b=161',
        './assets/emblems/em-bolt.webp?v=141&b=161', './assets/emblems/em-crown.webp?v=141&b=161',
        './assets/emblems/em-ball.webp?v=141&b=161', './assets/emblems/em-wave.webp?v=141&b=161',
        './assets/emblems/em-claw.webp?v=141&b=161', './assets/emblems/em-moon.webp?v=141&b=161',
        './assets/emblems/em-laurel.webp?v=141&b=161',
        './assets/hero-banner.jpg', './assets/secretaries/sec_haneul.webp', './assets/secretaries/sec_haneul_full.webp',
        './assets/secretaries/sec_haneul_full_2.webp', './assets/secretaries/sec_haneul_full_3.webp',
        './assets/secretaries/sec_haneul_full_4.webp', './assets/secretaries/sec_haneul_full_5.webp',
        './assets/secretaries/sec_junho.webp', './assets/secretaries/sec_junho_full_1.webp',
        './assets/secretaries/sec_junho_full_2.webp', './assets/secretaries/sec_junho_full_3.webp',
        './assets/secretaries/sec_junho_full_4.webp', './assets/secretaries/sec_junho_full_5.webp',
        './assets/lobby/title-splash.webp?v=141&b=161',
        './assets/opening/op-1.webp?v=141&b=161', './assets/opening/op-2.webp?v=141&b=161',
        './assets/opening/op-3.webp?v=141&b=161', './assets/opening/op-4.webp?v=141&b=161',
        './assets/lobby/stadium-night.webp', './assets/lobby/locker-tactics.webp',
        './assets/lobby/youth-night.webp', './assets/lobby/trophy-room.webp',
        './assets/lobby/transfer-stage.webp',
        './assets/cutin/cutin-goal-shot.webp', './assets/cutin/cutin-gk-save.webp',
        './assets/cutin/cutin-header.webp', './assets/cutin/cutin-celebration.webp',
        './assets/story/story-callup.webp', './assets/story/story-release.webp',
        './assets/story/story-national.webp', './assets/story/story-offer.webp',
        './assets/story/story-negotiate.webp', './assets/story/story-signed.webp',
        './assets/story/story-champion.webp', './assets/story/story-contract.webp',
        './assets/story/story-bigmatch.webp', './assets/story/story-worldcup.webp',
        './assets/story/story-clubwc.webp', './assets/story/story-promote.webp',
        './css/v141.css?v=141&b=161',
        './js/i18n/v141-en.js?v=141&b=161', './js/i18n/v141-ja.js?v=141&b=161', './js/i18n/v141-zhtw.js?v=141&b=161',
        './js/i18n/v141-vi.js?v=141&b=161', './js/i18n/v141-es.js?v=141&b=161', './js/i18n/v141-pt.js?v=141&b=161',
        './assets/secretaries/sp_11.webp', './assets/secretaries/sp_12.webp',
        './assets/secretaries/sp_11_full_1.webp', './assets/secretaries/sp_11_full_2.webp',
        './assets/secretaries/sp_11_full_3.webp', './assets/secretaries/sp_11_full_4.webp',
        './assets/secretaries/sp_11_full_5.webp', './assets/secretaries/sp_12_full_1.webp',
        './assets/secretaries/sp_12_full_2.webp', './assets/secretaries/sp_12_full_3.webp',
        './assets/secretaries/sp_12_full_4.webp', './assets/secretaries/sp_12_full_5.webp'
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
