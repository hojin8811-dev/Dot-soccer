/*! 꼬마일레븐 FC v146 — 초반 패스미스(상대 발밑 직조준 제거·기본 패스 성공률 상향) + 최전방 '고립'(상대 골대 앞에 박히던 CF) 수정. 이전: v145 — 감독 승급 사다리·최초 2부 우승 금카드·승부처 1경기 부스트·협상 시트 유지. 이전: v144 — 로비 붕괴·창단 드래프트 푸터·결과서 2단·30일 감독 패스·스킵권. 이전: v143 — 경기장 움직임·전술판 GK/AM·유소년 확률. 이전: v142b — 유저용 문구 정리(버전·테스트·내부 어휘 분리) · v142 — 📬 우편함 · 공지 탭(오픈 선물·점검·이벤트 보상을 한 곳에서 · DS.Mail 구조). 이전: v141e — 기본(평면) 뷰 투영·골키퍼 위치 정합 · 초대 감독 문구 · 오픈 선물 닫기 자동 지급. 이전: v141 — 신규 비서 2종 · 8대 장면 일러스트. 이전: v141b — 표시 xG · 오픈 선물 즉시 표시 · 터치라인 5단계. 축구 구단 경영 RPG 서비스워커(오프라인 캐시, 네트워크 우선) */
var CACHE = 'dot-soccer-v151-20261211-1';
/* v150 — 실제 MP3 BGM(lobby·match) 연결 · 버튼음·경기 효과음 강화 */
self.addEventListener('install', function (e) {
  e.waitUntil(
    caches.open(CACHE).then(function (c) {
      return c.addAll([
        './', './index.html', './manifest.webmanifest',
        './css/style.css?v=151&b=175', './js/data.js?v=151&b=175', './js/i18n.js?v=151&b=175', './js/i18n-dict.js?v=151&b=175',
        './js/i18n/mt-en.js?v=151&b=175', './js/i18n/mt-ja.js?v=151&b=175', './js/i18n/mt-zhtw.js?v=151&b=175',
        './js/i18n/mt-vi.js?v=151&b=175', './js/i18n/mt-es.js?v=151&b=175', './js/i18n/mt-pt.js?v=151&b=175',
        './js/i18n/mtx-en.js?v=151&b=175', './js/i18n/mtx-ja.js?v=151&b=175', './js/i18n/mtx-zhtw.js?v=151&b=175', './js/i18n/mtx-vi.js?v=151&b=175', './js/i18n/mtx-es.js?v=151&b=175', './js/i18n/mtx-pt.js?v=151&b=175',
        './js/i18n/patx-en.js?v=151&b=175', './js/i18n/patx-ja.js?v=151&b=175', './js/i18n/patx-zhtw.js?v=151&b=175', './js/i18n/patx-vi.js?v=151&b=175', './js/i18n/patx-es.js?v=151&b=175', './js/i18n/patx-pt.js?v=151&b=175',
        './js/i18n/names.js?v=151&b=175',
        './js/i18n/en.js?v=151&b=175', './js/i18n/ja.js?v=151&b=175', './js/i18n/zhtw.js?v=151&b=175',
        './js/i18n/vi.js?v=151&b=175', './js/i18n/es.js?v=151&b=175', './js/i18n/pt.js?v=151&b=175', './js/i18n/v112-en.js?v=151&b=175', './js/i18n/v112-ja.js?v=151&b=175', './js/i18n/v112-zhtw.js?v=151&b=175', './js/i18n/v112-vi.js?v=151&b=175', './js/i18n/v112-es.js?v=151&b=175', './js/i18n/v112-pt.js?v=151&b=175', './js/i18n/v113-en.js?v=151&b=175', './js/i18n/v113-ja.js?v=151&b=175', './js/i18n/v113-zhtw.js?v=151&b=175', './js/i18n/v113-vi.js?v=151&b=175', './js/i18n/v113-es.js?v=151&b=175', './js/i18n/v113-pt.js?v=151&b=175',
        './js/pvp.js?v=151&b=175', './js/v108.js?v=151&b=175', './js/v107.js?v=151&b=175', './js/v109.js?v=151&b=175', './js/v112.js?v=151&b=175', './js/v113.js?v=151&b=175', './js/match.js?v=151&b=175', './js/bgm.js?v=151&b=175', './js/game.js?v=151&b=175', './js/iap.js?v=151&b=175',
        './css/v122.css?v=151&b=175', './css/v123.css?v=151&b=175', './css/v124.css?v=151&b=175', './css/v125.css?v=151&b=175', './css/v126.css?v=151&b=175', './css/v127.css?v=151&b=175', './css/v128.css?v=151&b=175', './css/v129.css?v=151&b=175', './css/v130.css?v=151&b=175', './css/v131.css?v=151&b=175', './css/v132.css?v=151&b=175', './css/v133.css?v=151&b=175', './css/v121.css?v=151&b=175', './css/v114.css?v=151&b=175', './css/v120.css?v=151&b=175', './js/v114.js?v=151&b=175',
        './js/i18n/v114-en.js?v=151&b=175', './js/i18n/v121-en.js?v=151&b=175', './js/i18n/v114-ja.js?v=151&b=175', './js/i18n/v114-zhtw.js?v=151&b=175',
        './js/i18n/v114-vi.js?v=151&b=175', './js/i18n/v114-es.js?v=151&b=175', './js/i18n/v114-pt.js?v=151&b=175',
        './js/i18n/v133-en.js?v=151&b=175', './js/i18n/v134-en.js?v=151&b=175', './js/i18n/v134-ja.js?v=151&b=175', './js/i18n/v134-zhtw.js?v=151&b=175',
        './js/i18n/v134-vi.js?v=151&b=175', './js/i18n/v134-es.js?v=151&b=175', './js/i18n/v134-pt.js?v=151&b=175', './js/i18n/v133-ja.js?v=151&b=175', './js/i18n/v133-zhtw.js?v=151&b=175',
        './js/i18n/v133-vi.js?v=151&b=175', './js/i18n/v133-es.js?v=151&b=175', './js/i18n/v133-pt.js?v=151&b=175',
        './js/v135.js?v=151&b=175', './css/v141b.css?v=151&b=175', './js/i18n/v141b-en.js?v=151&b=175', './js/i18n/v141b-ja.js?v=151&b=175', './js/i18n/v141b-zhtw.js?v=151&b=175', './js/i18n/v141b-vi.js?v=151&b=175', './js/i18n/v141b-es.js?v=151&b=175', './js/i18n/v141b-pt.js?v=151&b=175', './js/i18n/v141e-en.js?v=151&b=175', './js/i18n/v141e-ja.js?v=151&b=175', './js/i18n/v141e-zhtw.js?v=151&b=175', './js/i18n/v141e-vi.js?v=151&b=175', './js/i18n/v141e-es.js?v=151&b=175', './js/i18n/v141e-pt.js?v=151&b=175',
        './js/i18n/v142b-en.js?v=151&b=175', './js/i18n/v142b-ja.js?v=151&b=175', './js/i18n/v142b-zhtw.js?v=151&b=175',
        './js/i18n/v142b-vi.js?v=151&b=175', './js/i18n/v142b-es.js?v=151&b=175', './js/i18n/v142b-pt.js?v=151&b=175',
        './js/i18n/v143-en.js?v=151&b=175', './js/i18n/v143-ja.js?v=151&b=175', './js/i18n/v143-zhtw.js?v=151&b=175',
        './js/i18n/v143-vi.js?v=151&b=175', './js/i18n/v143-es.js?v=151&b=175', './js/i18n/v143-pt.js?v=151&b=175',
        './js/i18n/v144-en.js?v=151&b=175', './js/i18n/v144-ja.js?v=151&b=175', './js/i18n/v144-zhtw.js?v=151&b=175',
        './js/i18n/v144-vi.js?v=151&b=175', './js/i18n/v144-es.js?v=151&b=175', './js/i18n/v144-pt.js?v=151&b=175',
        './js/i18n/v145-en.js?v=151&b=175', './js/i18n/v145-ja.js?v=151&b=175', './js/i18n/v145-zhtw.js?v=151&b=175',
        './js/i18n/v145-vi.js?v=151&b=175', './js/i18n/v145-es.js?v=151&b=175', './js/i18n/v145-pt.js?v=151&b=175',
        './js/i18n/v148-en.js?v=151&b=175',
        './js/i18n/v148-ja.js?v=151&b=175',
        './js/i18n/v148-zhtw.js?v=151&b=175',
        './js/i18n/v148-vi.js?v=151&b=175',
        './js/i18n/v148-es.js?v=151&b=175',
        './js/i18n/v148-pt.js?v=151&b=175',
        './js/i18n/v151-en.js?v=151&b=175', './js/i18n/v151-ja.js?v=151&b=175', './js/i18n/v151-zhtw.js?v=151&b=175',
        './js/i18n/v151-vi.js?v=151&b=175', './js/i18n/v151-es.js?v=151&b=175', './js/i18n/v151-pt.js?v=151&b=175',
        './css/v143.css?v=151&b=175', './css/v144.css?v=151&b=175', './css/v145.css?v=151&b=175', './css/v135.css?v=151&b=175', './css/v137.css?v=151&b=175', './css/v138.css?v=151&b=175', './assets/story/story-retire.webp',
        './js/i18n/v138-en.js?v=151&b=175', './js/i18n/v138-ja.js?v=151&b=175', './js/i18n/v138-zhtw.js?v=151&b=175',
        './js/i18n/v138-vi.js?v=151&b=175', './js/i18n/v138-es.js?v=151&b=175', './js/i18n/v138-pt.js?v=151&b=175', './js/i18n/v140-en.js?v=151&b=175', './js/i18n/v140-ja.js?v=151&b=175', './js/i18n/v140-zhtw.js?v=151&b=175', './js/i18n/v140-vi.js?v=151&b=175', './js/i18n/v140-es.js?v=151&b=175', './js/i18n/v140-pt.js?v=151&b=175', './js/i18n/v140b-en.js?v=151&b=175', './js/i18n/v140b-ja.js?v=151&b=175', './js/i18n/v140b-zhtw.js?v=151&b=175', './js/i18n/v140b-vi.js?v=151&b=175', './js/i18n/v140b-es.js?v=151&b=175', './js/i18n/v140b-pt.js?v=151&b=175',
        './js/i18n/v135-en.js?v=151&b=175', './js/i18n/v135-ja.js?v=151&b=175', './js/i18n/v135-zhtw.js?v=151&b=175',
        './js/i18n/v135-vi.js?v=151&b=175', './js/i18n/v135-es.js?v=151&b=175', './js/i18n/v135-pt.js?v=151&b=175',
        './assets/buildings/bldg_tactics.webp', './assets/buildings/bldg_medical.webp',
        './assets/buildings/bldg_youth.webp', './assets/buildings/bldg_training.webp',
        './assets/buildings/bldg_hof.webp', './assets/buildings/bldg_smatch_stadium.webp',
        './assets/buildings/bldg_smatch_arena.webp', './assets/buildings/bldg_smatch_hall.webp',
        './assets/buildings/bldg_mkt_nego.webp', './assets/buildings/bldg_mkt_scout.webp',
        './assets/buildings/bldg_mkt_out.webp',
        './assets/ui/tab-home.webp?v=151&b=175', './assets/ui/tab-smatch.webp?v=151&b=175',
        './assets/ui/tab-squad.webp?v=151&b=175', './assets/ui/tab-club.webp?v=151&b=175',
        './assets/ui/tab-shop.webp?v=151&b=175',
        './assets/emblems/em-flame.webp?v=151&b=175', './assets/emblems/em-star.webp?v=151&b=175',
        './assets/emblems/em-bolt.webp?v=151&b=175', './assets/emblems/em-crown.webp?v=151&b=175',
        './assets/emblems/em-ball.webp?v=151&b=175', './assets/emblems/em-wave.webp?v=151&b=175',
        './assets/emblems/em-claw.webp?v=151&b=175', './assets/emblems/em-moon.webp?v=151&b=175',
        './assets/emblems/em-laurel.webp?v=151&b=175',
        './assets/hero-banner.jpg', './assets/secretaries/sec_haneul.webp', './assets/secretaries/sec_haneul_full.webp',
        './assets/secretaries/sec_haneul_full_2.webp', './assets/secretaries/sec_haneul_full_3.webp',
        './assets/secretaries/sec_haneul_full_4.webp', './assets/secretaries/sec_haneul_full_5.webp',
        './assets/secretaries/sec_junho.webp', './assets/secretaries/sec_junho_full_1.webp',
        './assets/secretaries/sec_junho_full_2.webp', './assets/secretaries/sec_junho_full_3.webp',
        './assets/secretaries/sec_junho_full_4.webp', './assets/secretaries/sec_junho_full_5.webp',
        './assets/lobby/title-splash.webp?v=151&b=175',
        './assets/opening/op-1.webp?v=151&b=175', './assets/opening/op-2.webp?v=151&b=175',
        './assets/opening/op-3.webp?v=151&b=175', './assets/opening/op-4.webp?v=151&b=175',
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
        './css/v141.css?v=151&b=175',
        './css/v142.css?v=151&b=175', './css/v142c.css?v=151&b=175', './js/v142.js?v=151&b=175',
        './js/i18n/v142c-en.js?v=151&b=175', './js/i18n/v142c-ja.js?v=151&b=175', './js/i18n/v142c-zhtw.js?v=151&b=175',
        './js/i18n/v142c-vi.js?v=151&b=175', './js/i18n/v142c-es.js?v=151&b=175', './js/i18n/v142c-pt.js?v=151&b=175',
        './js/i18n/v142-en.js?v=151&b=175', './js/i18n/v142-ja.js?v=151&b=175', './js/i18n/v142-zhtw.js?v=151&b=175',
        './js/i18n/v142-vi.js?v=151&b=175', './js/i18n/v142-es.js?v=151&b=175', './js/i18n/v142-pt.js?v=151&b=175',
        './js/i18n/v141-en.js?v=151&b=175', './js/i18n/v141-ja.js?v=151&b=175', './js/i18n/v141-zhtw.js?v=151&b=175',
        './js/i18n/v141-vi.js?v=151&b=175', './js/i18n/v141-es.js?v=151&b=175', './js/i18n/v141-pt.js?v=151&b=175',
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
  /* v150 — BGM 음원(assets/bgm/*.mp3)은 서비스워커가 가로막지 않는다.
     <audio> 의 Range 요청·대용량 파일은 캐시 전략과 맞지 않아 그대로 네트워크로 보낸다
     (오프라인이면 bgm.js 가 합성 BGM 으로 폴백한다). */
  if (url.pathname.indexOf('/assets/bgm/') >= 0) { return; }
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
