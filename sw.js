/*! 꼬마일레븐 FC v115 — 10시즌+ 장기 밸런스(주급 곡선·수입/승격 보호·AI 성장 상한·36/38세 은퇴·프레스티지 42만·MP 금화 전환·연구소 일괄 전수) 를 v114 건물 진입형 허브(클럽·S매치·이적시장 캠퍼스 · 탭 순서 · 마이팀 패널 4칸 · 벤치 ⓘ) 위에 병합. 이전: v113 하프타임 팀 토크 · 주간 디비전(로컬) · 교체창 실시간 체력 · 터치 영역 40px · 타이틀 캡션 겹침 · 협상 결과 줄 · v112 코믹 톤 패치(오프닝 4컷 내레이션 · 창단식 비서 대사 · 감독 50명 소개·한마디 · 라커룸 이벤트 · 경기 중 비서 제보 · 결과서 한 줄 평) · 감독 성향 배지 · 7종 성향 색 분리(빨주노초파남보) · 7종 성향 팀컬러(2·4·6·8·10 / 감독 ×1.5)·7각 상성 · 국가대표팀 개편 · 7개 언어(한·영·일·번체·베트남·스페인·포르투갈) · 16개국 시작 리그 · 감독별 특화 스킬트리(시즌 게이트) · 선수 성향 시너지 · 4시즌마다 국가대표팀 월드컵 · AI 동반 성장 · 구장 프레스티지/전지훈련 골드 싱크 · 스페셜 비서 10명 메인+서브 · 골 폭죽/엠블럼 스킨 상점 · 유저 대전 광장 · 축구 구단 경영 RPG 서비스워커(오프라인 캐시, 네트워크 우선) */
var CACHE = 'dot-soccer-v115-20261208-1';
self.addEventListener('install', function (e) {
  e.waitUntil(
    caches.open(CACHE).then(function (c) {
      return c.addAll([
        './', './index.html', './manifest.webmanifest',
        './css/style.css?v=115&b=130', './js/data.js?v=115&b=130', './js/i18n.js?v=115&b=130', './js/i18n-dict.js?v=115&b=130',
        './js/i18n/mt-en.js?v=115&b=130', './js/i18n/mt-ja.js?v=115&b=130', './js/i18n/mt-zhtw.js?v=115&b=130',
        './js/i18n/mt-vi.js?v=115&b=130', './js/i18n/mt-es.js?v=115&b=130', './js/i18n/mt-pt.js?v=115&b=130',
        './js/i18n/mtx-en.js?v=115&b=130', './js/i18n/mtx-ja.js?v=115&b=130', './js/i18n/mtx-zhtw.js?v=115&b=130', './js/i18n/mtx-vi.js?v=115&b=130', './js/i18n/mtx-es.js?v=115&b=130', './js/i18n/mtx-pt.js?v=115&b=130',
        './js/i18n/patx-en.js?v=115&b=130', './js/i18n/patx-ja.js?v=115&b=130', './js/i18n/patx-zhtw.js?v=115&b=130', './js/i18n/patx-vi.js?v=115&b=130', './js/i18n/patx-es.js?v=115&b=130', './js/i18n/patx-pt.js?v=115&b=130',
        './js/i18n/names.js?v=115&b=130',
        './js/i18n/en.js?v=115&b=130', './js/i18n/ja.js?v=115&b=130', './js/i18n/zhtw.js?v=115&b=130',
        './js/i18n/vi.js?v=115&b=130', './js/i18n/es.js?v=115&b=130', './js/i18n/pt.js?v=115&b=130', './js/i18n/v112-en.js?v=115&b=130', './js/i18n/v112-ja.js?v=115&b=130', './js/i18n/v112-zhtw.js?v=115&b=130', './js/i18n/v112-vi.js?v=115&b=130', './js/i18n/v112-es.js?v=115&b=130', './js/i18n/v112-pt.js?v=115&b=130', './js/i18n/v113-en.js?v=115&b=130', './js/i18n/v113-ja.js?v=115&b=130', './js/i18n/v113-zhtw.js?v=115&b=130', './js/i18n/v113-vi.js?v=115&b=130', './js/i18n/v113-es.js?v=115&b=130', './js/i18n/v113-pt.js?v=115&b=130',
        './js/pvp.js?v=115&b=130', './js/v108.js?v=115&b=130', './js/v107.js?v=115&b=130', './js/v109.js?v=115&b=130', './js/v112.js?v=115&b=130', './js/v113.js?v=115&b=130', './js/match.js?v=115&b=130', './js/bgm.js?v=115&b=130', './js/game.js?v=115&b=130', './js/iap.js?v=115&b=130',
        './css/v114.css?v=115&b=130', './js/v114.js?v=115&b=130',
        './js/i18n/v114-en.js?v=115&b=130', './js/i18n/v114-ja.js?v=115&b=130', './js/i18n/v114-zhtw.js?v=115&b=130',
        './js/i18n/v114-vi.js?v=115&b=130', './js/i18n/v114-es.js?v=115&b=130', './js/i18n/v114-pt.js?v=115&b=130',
        './assets/buildings/bldg_tactics.webp', './assets/buildings/bldg_medical.webp',
        './assets/buildings/bldg_youth.webp', './assets/buildings/bldg_training.webp',
        './assets/buildings/bldg_hof.webp', './assets/buildings/bldg_smatch_stadium.webp',
        './assets/buildings/bldg_smatch_arena.webp', './assets/buildings/bldg_smatch_hall.webp',
        './assets/buildings/bldg_mkt_nego.webp', './assets/buildings/bldg_mkt_scout.webp',
        './assets/buildings/bldg_mkt_out.webp',
        './assets/ui/tab-home.webp?v=115&b=130', './assets/ui/tab-smatch.webp?v=115&b=130',
        './assets/ui/tab-squad.webp?v=115&b=130', './assets/ui/tab-club.webp?v=115&b=130',
        './assets/ui/tab-shop.webp?v=115&b=130',
        './assets/emblems/em-flame.webp?v=115&b=130', './assets/emblems/em-star.webp?v=115&b=130',
        './assets/emblems/em-bolt.webp?v=115&b=130', './assets/emblems/em-crown.webp?v=115&b=130',
        './assets/emblems/em-ball.webp?v=115&b=130', './assets/emblems/em-wave.webp?v=115&b=130',
        './assets/emblems/em-claw.webp?v=115&b=130', './assets/emblems/em-moon.webp?v=115&b=130',
        './assets/emblems/em-laurel.webp?v=115&b=130',
        './assets/hero-banner.jpg', './assets/secretaries/sec_haneul.webp', './assets/secretaries/sec_haneul_full.webp',
        './assets/lobby/title-splash.webp?v=115&b=130',
        './assets/opening/op-1.webp?v=115&b=130', './assets/opening/op-2.webp?v=115&b=130',
        './assets/opening/op-3.webp?v=115&b=130', './assets/opening/op-4.webp?v=115&b=130',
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
