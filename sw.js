/*! 꼬마일레븐 FC v203 — 버그 4건(방출 차익·음수 표기·하프타임 클릭·버전 표기). v180 이전 — 경기력 체감 UP: 완급 대비·역할 연쇄 콤보·리드 패스·대형 변신·0.8초 태그. 축구 구단 경영 RPG 서비스워커(오프라인 캐시, 네트워크 우선) */
var CACHE = 'dot-soccer-v298-brand-20270101-1';
/* v151d — 마이팀 힌트·헤더 겹침, 방출 시트 하단, 창단 국가 16개, 결과서 폼 배지, 이적시장 표기, 포메이션 재배치 */
self.addEventListener('install', function (e) {
  /* v248 (감사 H1) — precache는 코어 셸만. 예전 445개·16.46MB 일괄 precache는
     v229 i18n 지연 로딩을 무효화하고 첫 설치를 무겁게 했다(옛 버전 쿼리까지 섞여 있었다).
     나머지 자산은 fetch 핸들러가 실제로 쓴 것만 런타임 캐시에 넣는다(네트워크 우선). */
  e.waitUntil(
    caches.open(CACHE).then(function (c) {
      return c.addAll([
        './',
        './index.html',
        './manifest.webmanifest',
        './css/bundle.css?v=298&b=330',
        './icons/icon-192.png?v=298&b=330',
        './icons/icon-512.png?v=298&b=330',
        './assets/brand/kkoma_mark_512.webp?v=298&b=330',
        './assets/brand/kkoma_mark_192.webp?v=298&b=330',
        './assets/brand/kkoma_mark_64.webp?v=298&b=330'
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
