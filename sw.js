/*! 꼬마일레븐 FC v203 — 버그 4건(방출 차익·음수 표기·하프타임 클릭·버전 표기). v180 이전 — 경기력 체감 UP: 완급 대비·역할 연쇄 콤보·리드 패스·대형 변신·0.8초 태그. 축구 구단 경영 RPG 서비스워커(오프라인 캐시, 네트워크 우선) */
var CACHE = 'dot-soccer-v233-20261220-1';
/* v151d — 마이팀 힌트·헤더 겹침, 방출 시트 하단, 창단 국가 16개, 결과서 폼 배지, 이적시장 표기, 포메이션 재배치 */
self.addEventListener('install', function (e) {
  e.waitUntil(
    caches.open(CACHE).then(function (c) {
      return c.addAll([
        './', './index.html', './manifest.webmanifest',
        './css/style.css?v=152&b=179', './js/data.js?v=152&b=179', './js/i18n.js?v=152&b=179', './js/i18n-dict.js?v=152&b=179',
        './js/i18n/mt-en.js?v=152&b=179', './js/i18n/mt-ja.js?v=152&b=179', './js/i18n/mt-zhtw.js?v=152&b=179',
        './js/i18n/mt-vi.js?v=152&b=179', './js/i18n/mt-es.js?v=152&b=179', './js/i18n/mt-pt.js?v=152&b=179',
        './js/i18n/mtx-en.js?v=152&b=179', './js/i18n/mtx-ja.js?v=152&b=179', './js/i18n/mtx-zhtw.js?v=152&b=179', './js/i18n/mtx-vi.js?v=152&b=179', './js/i18n/mtx-es.js?v=152&b=179', './js/i18n/mtx-pt.js?v=152&b=179',
        './js/i18n/patx-en.js?v=152&b=179', './js/i18n/patx-ja.js?v=152&b=179', './js/i18n/patx-zhtw.js?v=152&b=179', './js/i18n/patx-vi.js?v=152&b=179', './js/i18n/patx-es.js?v=152&b=179', './js/i18n/patx-pt.js?v=152&b=179',
        './js/i18n/names.js?v=152&b=179',
        './js/i18n/en.js?v=152&b=179', './js/i18n/ja.js?v=152&b=179', './js/i18n/zhtw.js?v=152&b=179',
        './js/i18n/vi.js?v=152&b=179', './js/i18n/es.js?v=152&b=179', './js/i18n/pt.js?v=152&b=179', './js/i18n/v112-en.js?v=152&b=179', './js/i18n/v112-ja.js?v=152&b=179', './js/i18n/v112-zhtw.js?v=152&b=179', './js/i18n/v112-vi.js?v=152&b=179', './js/i18n/v112-es.js?v=152&b=179', './js/i18n/v112-pt.js?v=152&b=179', './js/i18n/v113-en.js?v=152&b=179', './js/i18n/v113-ja.js?v=152&b=179', './js/i18n/v113-zhtw.js?v=152&b=179', './js/i18n/v113-vi.js?v=152&b=179', './js/i18n/v113-es.js?v=152&b=179', './js/i18n/v113-pt.js?v=152&b=179',
        './js/pvp.js?v=152&b=179', './js/v108.js?v=152&b=179', './js/v107.js?v=152&b=179', './js/v109.js?v=152&b=179', './js/v112.js?v=152&b=179', './js/v113.js?v=152&b=179', './js/match.js?v=152&b=179', './js/bgm.js?v=152&b=179', './js/game.js?v=152&b=179', './js/iap.js?v=152&b=179',
        './css/v122.css?v=152&b=179', './css/v123.css?v=152&b=179', './css/v124.css?v=152&b=179', './css/v125.css?v=152&b=179', './css/v126.css?v=152&b=179', './css/v127.css?v=152&b=179', './css/v128.css?v=152&b=179', './css/v129.css?v=152&b=179', './css/v130.css?v=152&b=179', './css/v131.css?v=152&b=179', './css/v132.css?v=152&b=179', './css/v133.css?v=152&b=179', './css/v121.css?v=152&b=179', './css/v114.css?v=152&b=179', './css/v120.css?v=152&b=179', './js/v114.js?v=152&b=179',
        './js/i18n/v114-en.js?v=152&b=179', './js/i18n/v121-en.js?v=152&b=179', './js/i18n/v114-ja.js?v=152&b=179', './js/i18n/v114-zhtw.js?v=152&b=179',
        './js/i18n/v114-vi.js?v=152&b=179', './js/i18n/v114-es.js?v=152&b=179', './js/i18n/v114-pt.js?v=152&b=179',
        './js/i18n/v133-en.js?v=152&b=179', './js/i18n/v134-en.js?v=152&b=179', './js/i18n/v134-ja.js?v=152&b=179', './js/i18n/v134-zhtw.js?v=152&b=179',
        './js/i18n/v134-vi.js?v=152&b=179', './js/i18n/v134-es.js?v=152&b=179', './js/i18n/v134-pt.js?v=152&b=179', './js/i18n/v133-ja.js?v=152&b=179', './js/i18n/v133-zhtw.js?v=152&b=179',
        './js/i18n/v133-vi.js?v=152&b=179', './js/i18n/v133-es.js?v=152&b=179', './js/i18n/v133-pt.js?v=152&b=179',
        './js/v135.js?v=152&b=179', './css/v141b.css?v=152&b=179', './js/i18n/v141b-en.js?v=152&b=179', './js/i18n/v141b-ja.js?v=152&b=179', './js/i18n/v141b-zhtw.js?v=152&b=179', './js/i18n/v141b-vi.js?v=152&b=179', './js/i18n/v141b-es.js?v=152&b=179', './js/i18n/v141b-pt.js?v=152&b=179', './js/i18n/v141e-en.js?v=152&b=179', './js/i18n/v141e-ja.js?v=152&b=179', './js/i18n/v141e-zhtw.js?v=152&b=179', './js/i18n/v141e-vi.js?v=152&b=179', './js/i18n/v141e-es.js?v=152&b=179', './js/i18n/v141e-pt.js?v=152&b=179',
        './js/i18n/v142b-en.js?v=152&b=179', './js/i18n/v142b-ja.js?v=152&b=179', './js/i18n/v142b-zhtw.js?v=152&b=179',
        './js/i18n/v142b-vi.js?v=152&b=179', './js/i18n/v142b-es.js?v=152&b=179', './js/i18n/v142b-pt.js?v=152&b=179',
        './js/i18n/v143-en.js?v=152&b=179', './js/i18n/v143-ja.js?v=152&b=179', './js/i18n/v143-zhtw.js?v=152&b=179',
        './js/i18n/v143-vi.js?v=152&b=179', './js/i18n/v143-es.js?v=152&b=179', './js/i18n/v143-pt.js?v=152&b=179',
        './js/i18n/v144-en.js?v=152&b=179', './js/i18n/v144-ja.js?v=152&b=179', './js/i18n/v144-zhtw.js?v=152&b=179',
        './js/i18n/v144-vi.js?v=152&b=179', './js/i18n/v144-es.js?v=152&b=179', './js/i18n/v144-pt.js?v=152&b=179',
        './js/i18n/v145-en.js?v=152&b=179', './js/i18n/v145-ja.js?v=152&b=179', './js/i18n/v145-zhtw.js?v=152&b=179',
        './js/i18n/v145-vi.js?v=152&b=179', './js/i18n/v145-es.js?v=152&b=179', './js/i18n/v145-pt.js?v=152&b=179',
        './js/i18n/v148-en.js?v=152&b=179',
        './js/i18n/v148-ja.js?v=152&b=179',
        './js/i18n/v148-zhtw.js?v=152&b=179',
        './js/i18n/v148-vi.js?v=152&b=179',
        './js/i18n/v148-es.js?v=152&b=179',
        './js/i18n/v148-pt.js?v=152&b=179',
        './js/i18n/v151-en.js?v=152&b=179', './js/i18n/v151-ja.js?v=152&b=179', './js/i18n/v151-zhtw.js?v=152&b=179',
        './js/i18n/v151-vi.js?v=152&b=179', './js/i18n/v151-es.js?v=152&b=179', './js/i18n/v151-pt.js?v=152&b=179',
        './js/i18n/v151c-en.js?v=152&b=179', './js/i18n/v151c-ja.js?v=152&b=179', './js/i18n/v151c-zhtw.js?v=152&b=179',
        './js/i18n/v151c-vi.js?v=152&b=179', './js/i18n/v151c-es.js?v=152&b=179', './js/i18n/v151c-pt.js?v=152&b=179',
        './js/i18n/v151d-en.js?v=152&b=179', './js/i18n/v151d-ja.js?v=152&b=179', './js/i18n/v151d-zhtw.js?v=152&b=179',
        './js/i18n/v151d-vi.js?v=152&b=179', './js/i18n/v151d-es.js?v=152&b=179', './js/i18n/v151d-pt.js?v=152&b=179',
        './js/i18n/v168-en.js?v=169&b=200', './js/i18n/v168-ja.js?v=169&b=200', './js/i18n/v168-zhtw.js?v=169&b=200',
        './js/i18n/v168-vi.js?v=169&b=200', './js/i18n/v168-es.js?v=169&b=200', './js/i18n/v168-pt.js?v=169&b=200',
        './js/i18n/v169-en.js?v=169&b=200', './js/i18n/v169-ja.js?v=169&b=200', './js/i18n/v169-zhtw.js?v=169&b=200',
        './js/i18n/v169-vi.js?v=169&b=200', './js/i18n/v169-es.js?v=169&b=200', './js/i18n/v169-pt.js?v=169&b=200', './css/v169.css?v=169&b=200',
        './js/i18n/v169b-en.js?v=169&b=200', './js/i18n/v169b-ja.js?v=169&b=200', './js/i18n/v169b-zhtw.js?v=169&b=200',
        './js/i18n/v169b-vi.js?v=169&b=200', './js/i18n/v169b-es.js?v=169&b=200', './js/i18n/v169b-pt.js?v=169&b=200', './css/v169b.css?v=169&b=200',
        './js/i18n/v170-en.js?v=170&b=201', './js/i18n/v170-ja.js?v=170&b=201', './js/i18n/v170-zhtw.js?v=170&b=201',
        './js/i18n/v170-vi.js?v=170&b=201', './js/i18n/v170-es.js?v=170&b=201', './js/i18n/v170-pt.js?v=170&b=201', './css/v170.css?v=170&b=201', './css/v171.css?v=171&b=202', './css/v172.css?v=173&b=204',
        './js/i18n/v172-en.js?v=173&b=204', './js/i18n/v172-ja.js?v=173&b=204', './js/i18n/v172-zhtw.js?v=173&b=204',
        './js/i18n/v172-vi.js?v=173&b=204', './js/i18n/v172-es.js?v=173&b=204', './js/i18n/v172-pt.js?v=173&b=204',
        './css/v173.css?v=173&b=204',
        './js/i18n/v173-en.js?v=173&b=204', './js/i18n/v173-ja.js?v=173&b=204', './js/i18n/v173-zhtw.js?v=173&b=204',
        './js/i18n/v173-vi.js?v=173&b=204', './js/i18n/v173-es.js?v=173&b=204', './js/i18n/v173-pt.js?v=173&b=204',
        './css/v174.css?v=174&b=205',
        './js/i18n/v174-en.js?v=174&b=205', './js/i18n/v174-ja.js?v=174&b=205', './js/i18n/v174-zhtw.js?v=174&b=205',
        './js/i18n/v174-vi.js?v=174&b=205', './js/i18n/v174-es.js?v=174&b=205', './js/i18n/v174-pt.js?v=174&b=205',
        './css/v175.css?v=178&b=209',
        './js/i18n/v175-en.js?v=178&b=209', './js/i18n/v175-ja.js?v=178&b=209', './js/i18n/v175-zhtw.js?v=178&b=209',
        './js/i18n/v175-vi.js?v=178&b=209', './js/i18n/v175-es.js?v=178&b=209', './js/i18n/v175-pt.js?v=178&b=209',
        './css/v176.css?v=178&b=209',
        './js/i18n/v176-en.js?v=178&b=209', './js/i18n/v176-ja.js?v=178&b=209', './js/i18n/v176-zhtw.js?v=178&b=209',
        './js/i18n/v176-vi.js?v=178&b=209', './js/i18n/v176-es.js?v=178&b=209', './js/i18n/v176-pt.js?v=178&b=209',
        './css/v177.css?v=178&b=209',
        './js/i18n/v177-en.js?v=178&b=209', './js/i18n/v177-ja.js?v=178&b=209', './js/i18n/v177-zhtw.js?v=178&b=209',
        './js/i18n/v177-vi.js?v=178&b=209', './js/i18n/v177-es.js?v=178&b=209', './js/i18n/v177-pt.js?v=178&b=209',
        './css/v178.css?v=178&b=209',
        './js/i18n/v178-en.js?v=178&b=209',
        './css/v179.css?v=179&b=210',
        './js/i18n/v179-en.js?v=179&b=210',
        './js/i18n/v180-tags.js?v=180&b=211',
        './js/i18n/v183-tags.js?v=183&b=214',
        './js/i18n/v184-tags.js?v=184&b=215',
        './css/v184.css?v=184&b=215',
        './css/v185.css?v=187&b=218',
        './js/i18n/v186-tags.js?v=187&b=218',
        './js/i18n/v187-tags.js?v=187&b=218',
        './css/v188.css?v=189&b=220',
        './js/v188.js?v=189&b=220',
        './css/v189.css?v=189&b=220',
        './js/i18n/v189-tags.js?v=189&b=220',
        './css/v190.css?v=190&b=221',
        './css/v191.css?v=191&b=222',
        './js/i18n/v191-tags.js?v=191&b=222',
        './css/v192.css?v=192&b=223',
        './js/i18n/v192-tags.js?v=192&b=223',
        './js/v192.js?v=192&b=223',
        './css/v193.css?v=193&b=224',
        './js/i18n/v193-tags.js?v=193&b=224',
        './css/v194.css?v=196&b=227',
        './js/i18n/v194-tags.js?v=196&b=227',
    './css/v195.css?v=196&b=227',
    './css/v196.css?v=196&b=227', './css/v197.css?v=197&b=228', './css/v198.css?v=198&b=229', './css/v199.css?v=200&b=231', './css/v201.css?v=201&b=232', './css/v204.css?v=204&b=235', './css/v205.css?v=205&b=236', './css/v206.css?v=206&b=237', './css/v207.css?v=207&b=238', './css/v208.css?v=208&b=239', './css/v225.css?v=226&b=257',
    './js/i18n/v195-tags.js?v=196&b=227',
    './js/i18n/v196-tags.js?v=196&b=227', './js/i18n/v197-tags.js?v=197&b=228', './js/i18n/v198-tags.js?v=198&b=229', './js/i18n/v199-tags.js?v=200&b=231', './js/i18n/v201-tags.js?v=201&b=232', './js/i18n/v204-tags.js?v=204&b=235', './js/i18n/v205-tags.js?v=205&b=236', './js/i18n/v207-tags.js?v=207&b=238', './js/i18n/v208-tags.js?v=208&b=239',
        './js/i18n/v180-en.js?v=180&b=211',
        './css/v181.css?v=181&b=212',
        './css/v182.css?v=182&b=213',
        './js/i18n/v182-en.js?v=182&b=213',
        './js/i18n/v182-ja.js?v=182&b=213',
        './js/i18n/v182-zhtw.js?v=182&b=213',
        './js/i18n/v182-vi.js?v=182&b=213',
        './js/i18n/v182-es.js?v=182&b=213',
        './js/i18n/v182-pt.js?v=182&b=213',
        './js/i18n/v181-en.js?v=181&b=212',
        './js/i18n/v181-ja.js?v=181&b=212',
        './js/i18n/v181-zhtw.js?v=181&b=212',
        './js/i18n/v181-vi.js?v=181&b=212',
        './js/i18n/v181-es.js?v=181&b=212',
        './js/i18n/v181-pt.js?v=181&b=212',
        './css/v143.css?v=152&b=179', './css/v144.css?v=152&b=179', './css/v145.css?v=152&b=179', './css/v157.css?v=157&b=184', './css/v158.css?v=160&b=188', './css/v161.css?v=161&b=189', './css/v168.css?v=169&b=200', './css/v135.css?v=152&b=179', './css/v137.css?v=152&b=179', './css/v138.css?v=152&b=179', './assets/story/story-retire.webp',
        './js/i18n/v138-en.js?v=152&b=179', './js/i18n/v138-ja.js?v=152&b=179', './js/i18n/v138-zhtw.js?v=152&b=179',
        './js/i18n/v138-vi.js?v=152&b=179', './js/i18n/v138-es.js?v=152&b=179', './js/i18n/v138-pt.js?v=152&b=179', './js/i18n/v140-en.js?v=152&b=179', './js/i18n/v140-ja.js?v=152&b=179', './js/i18n/v140-zhtw.js?v=152&b=179', './js/i18n/v140-vi.js?v=152&b=179', './js/i18n/v140-es.js?v=152&b=179', './js/i18n/v140-pt.js?v=152&b=179', './js/i18n/v140b-en.js?v=152&b=179', './js/i18n/v140b-ja.js?v=152&b=179', './js/i18n/v140b-zhtw.js?v=152&b=179', './js/i18n/v140b-vi.js?v=152&b=179', './js/i18n/v140b-es.js?v=152&b=179', './js/i18n/v140b-pt.js?v=152&b=179',
        './js/i18n/v135-en.js?v=152&b=179', './js/i18n/v135-ja.js?v=152&b=179', './js/i18n/v135-zhtw.js?v=152&b=179',
        './js/i18n/v135-vi.js?v=152&b=179', './js/i18n/v135-es.js?v=152&b=179', './js/i18n/v135-pt.js?v=152&b=179',
        './assets/buildings/bldg_tactics.webp', './assets/buildings/bldg_medical.webp',
        './assets/buildings/bldg_youth.webp', './assets/buildings/bldg_training.webp',
        './assets/buildings/bldg_hof.webp', './assets/buildings/bldg_smatch_stadium.webp',
        './assets/buildings/bldg_smatch_arena.webp', './assets/buildings/bldg_smatch_hall.webp',
        './assets/buildings/bldg_mkt_nego.webp', './assets/buildings/bldg_mkt_scout.webp',
        './assets/buildings/bldg_mkt_out.webp',
        './assets/ui/tab-home.webp?v=152&b=179', './assets/ui/tab-smatch.webp?v=152&b=179',
        './assets/ui/tab-squad.webp?v=152&b=179', './assets/ui/tab-club.webp?v=152&b=179',
        './assets/ui/tab-shop.webp?v=152&b=179',
        './assets/emblems/em-flame.webp?v=152&b=179', './assets/emblems/em-star.webp?v=152&b=179',
        './assets/emblems/em-bolt.webp?v=152&b=179', './assets/emblems/em-crown.webp?v=152&b=179',
        './assets/emblems/em-ball.webp?v=152&b=179', './assets/emblems/em-wave.webp?v=152&b=179',
        './assets/emblems/em-claw.webp?v=152&b=179', './assets/emblems/em-moon.webp?v=152&b=179',
        './assets/emblems/em-laurel.webp?v=152&b=179',
        './assets/hero-banner.jpg', './assets/secretaries/sec_haneul.webp', './assets/secretaries/sec_haneul_full.webp',
        './assets/secretaries/sec_haneul_full_2.webp', './assets/secretaries/sec_haneul_full_3.webp',
        './assets/secretaries/sec_haneul_full_4.webp', './assets/secretaries/sec_haneul_full_5.webp',
        './assets/secretaries/sec_junho.webp', './assets/secretaries/sec_junho_full_1.webp',
        './assets/secretaries/sec_junho_full_2.webp', './assets/secretaries/sec_junho_full_3.webp',
        './assets/secretaries/sec_junho_full_4.webp', './assets/secretaries/sec_junho_full_5.webp',
        './assets/lobby/title-splash.webp?v=152&b=179',
        './assets/opening/op-1.webp?v=152&b=179', './assets/opening/op-2.webp?v=152&b=179',
        './assets/opening/op-3.webp?v=152&b=179', './assets/opening/op-4.webp?v=152&b=179',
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
        './css/v141.css?v=152&b=179',
        './css/v142.css?v=152&b=179', './css/v142c.css?v=152&b=179', './js/v142.js?v=152&b=179',
        './js/i18n/v142c-en.js?v=152&b=179', './js/i18n/v142c-ja.js?v=152&b=179', './js/i18n/v142c-zhtw.js?v=152&b=179',
        './js/i18n/v142c-vi.js?v=152&b=179', './js/i18n/v142c-es.js?v=152&b=179', './js/i18n/v142c-pt.js?v=152&b=179',
        './js/i18n/v142-en.js?v=152&b=179', './js/i18n/v142-ja.js?v=152&b=179', './js/i18n/v142-zhtw.js?v=152&b=179',
        './js/i18n/v142-vi.js?v=152&b=179', './js/i18n/v142-es.js?v=152&b=179', './js/i18n/v142-pt.js?v=152&b=179',
        './js/i18n/v141-en.js?v=152&b=179', './js/i18n/v141-ja.js?v=152&b=179', './js/i18n/v141-zhtw.js?v=152&b=179',
        './js/i18n/v141-vi.js?v=152&b=179', './js/i18n/v141-es.js?v=152&b=179', './js/i18n/v141-pt.js?v=152&b=179',
        './assets/secretaries/sp_11.webp', './assets/secretaries/sp_12.webp',
        './assets/secretaries/sp_11_full_1.webp', './assets/secretaries/sp_11_full_2.webp',
        './assets/secretaries/sp_11_full_3.webp', './assets/secretaries/sp_11_full_4.webp',
        './assets/secretaries/sp_11_full_5.webp', './assets/secretaries/sp_12_full_1.webp',
        './assets/secretaries/sp_12_full_2.webp', './assets/secretaries/sp_12_full_3.webp',
        './assets/secretaries/sp_12_full_4.webp', './assets/secretaries/sp_12_full_5.webp',
        './assets/secretaries/sec_haneul_full_6.webp', './assets/secretaries/sec_haneul_full_7.webp', './assets/secretaries/sec_junho_full_6.webp', './assets/secretaries/sec_junho_full_7.webp', './assets/secretaries/sp_01_full_6.webp', './assets/secretaries/sp_01_full_7.webp', './assets/secretaries/sp_02_full_6.webp', './assets/secretaries/sp_02_full_7.webp', './assets/secretaries/sp_03_full_6.webp', './assets/secretaries/sp_03_full_7.webp', './assets/secretaries/sp_04_full_6.webp', './assets/secretaries/sp_04_full_7.webp', './assets/secretaries/sp_05_full_6.webp', './assets/secretaries/sp_05_full_7.webp', './assets/secretaries/sp_06_full_6.webp', './assets/secretaries/sp_06_full_7.webp', './assets/secretaries/sp_07_full_6.webp', './assets/secretaries/sp_07_full_7.webp', './assets/secretaries/sp_08_full_6.webp', './assets/secretaries/sp_08_full_7.webp', './assets/secretaries/sp_09_full_6.webp', './assets/secretaries/sp_09_full_7.webp', './assets/secretaries/sp_10_full_6.webp', './assets/secretaries/sp_10_full_7.webp', './assets/secretaries/sp_11_full_6.webp', './assets/secretaries/sp_11_full_7.webp', './assets/secretaries/sp_12_full_6.webp', './assets/secretaries/sp_12_full_7.webp'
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
