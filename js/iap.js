/*! 꼬마일레븐 FC v219 — 구단 상점 정식 공개 · 인앱결제(IAP) 구조 · TWA(Play Billing) 결제 연결
   ─────────────────────────────────────────────────────────────────────────────
   호진님 지시(2026-12-17): "관리자모드 없애고 상점열어서 오픈준비" · "스킨 900원이야"
   · v208 정식 오픈 — IAP_PUBLIC = true 로 **모든 유저에게 상점이 공개**된다.
   · **결제 안전장치(중요)**: 스토어 브리지(Android WebView · Play TWA)가 붙지 않은 일반 웹에서는
     유료 상품을 **절대 지급하지 않는다** — 예전 `IAP_TEST` 의 0.55초 '테스트 결제 성공' 시뮬레이션이
     공짜 지급 구멍이었다. 지금은 안내 문구만 띄우고 지급·해금 0.
   · 상품은 **확정 상품만** — 확률형 뽑기/가챠 없음.
       ① 스페셜 비서 13명 단품 2,200원 통일(v175 — 이전 1,900원 · v141 신규 2명 2,500원)
          — DS.SECRETARIES 의 잠금 슬롯과 1:1 · v122 한하늘 포함
          v125 — 카드·결제 확인에 2줄 버프(공통 경기 수익 +5% · 개성 1줄)를 함께 보여 준다.
          v175 — 13명 전원 번들 19,900원(단품 13명 28,600원 대비 약 30% 할인).
       ①-2 v175 — 첫 구매 입문 팩 900원 (계정당 1회 · 금화 5,000 + 컨디션 드링크 3장)
       ② 세이브 슬롯 확장 2~5번 1,900원 / 슬롯 (1번 무료)
       ③ 30일 감독 패스 3,900원 (30일 기간제 · 자동 갱신 없음 — 무제한 빠른 진행 · ×4 배속 · 전면 광고 제거 · 전술 프리셋 3칸)
       ④ 구단주 응원 팩 1,900원 (1회 · 구단주 뱃지 + 전용 엠블럼·유니폼 색 + 지원금 3,000)
       ⑤ (v144 통합) 예전 영구 패스 2종(감독 편의 패스 · 광고 제거 패스)은 상점에서 내렸다 — 이미 산 세이브만 인정
   · 결제 브리지는 어댑터 한 곳(Bridge)에 모은다 — Android WebView(window.AndroidBilling) ·
     TWA(navigator.getDigitalGoodsService) · 테스트(시뮬레이션). 실제 청구는 브리지가 없으면 없다.
   · v219 — TWA(Play 스토어 앱) 결제를 실제로 연다: PaymentRequest('https://play.google.com/billing') 로
     Play 결제 시트를 띄우고 purchaseToken 을 받는다. 영구 상품은 앱 셸(BillingAck)이 acknowledgePurchase() 를
     맡고, 소모성(금화 4종 · 성향 변경권)과 30일 감독 패스만 여기서 service.consume(token) 으로 소비해
     다시 살 수 있게 한다. [구매 복원] 은 listPurchases() 로 영구 상품 · 진행 중인 패스 · 미소비 소모성을 확인한다.
   · 구매(권한)는 세이브와 분리해 localStorage['dot-soccer-iap-v1'] 에 남긴다 — 세이브 슬롯을
     바꾸거나 게임을 초기화해도 산 상품은 그대로다(비소모성 상품의 정석).
   ───────────────────────────────────────────────────────────────────────────── */
(function (global) {
  'use strict';

  var DS = global.DS = global.DS || {};

  var IAP_PUBLIC = true;           /* v208 정식 오픈 — 모든 유저에게 상점 공개 */
  var IAP_TEST = false;            /* v208 — 테스트 결제(공짜 지급 시뮬레이션) 폐지 */
  var KEY = 'dot-soccer-iap-v1';
  var WON = '원';
  var TAB_ORDER = ['gold', 'sec', 'pass', 'skin', 'club'];
  var TAB_NAME = { gold: '금화 충전', sec: '스페셜 비서', pass: '편의 · 패스', skin: '폭죽 · 문장', club: '구단 · 슬롯' };

  /* ═════════════ v175 — 스페셜 비서 단품 2,200원 통일 · 첫 구매 입문 팩 · 13명 전원 번들 ═════════════
     호진 님 확정(2026-12-14): "비서 가격 2,200원 통일" · "첫 구매 입문 팩 900원(금화 5,000 + 드링크 3)" ·
     "비서 13명 전원 번들 19,900원(단품 28,600원 대비 약 30% 할인)".
     · 가격은 이 세 상수에서만 바뀐다 — 비서 단품 가격은 DS.SECRETARIES[].price(전부 2,200)가 출처다. */
  var SEC_PRICE = 2200;                       /* 스페셜 비서 단품 통일 가격 */
  var STARTER_ID = 'starter_900', STARTER_PRICE = 900, STARTER_GOLD = 5000, STARTER_DRINKS = 3;
  var BUNDLE_ID = 'sec_bundle', BUNDLE_PRICE = 19900;
  function starterProduct() {
    return { id: STARTER_ID, kind: 'starter', tab: 'gold', price: STARTER_PRICE,
      gold: STARTER_GOLD, drinks: STARTER_DRINKS, ico: '🎁', name: '첫 구매 입문 팩',
      sub: '금화 5,000 + 컨디션 드링크 3장 · 계정당 1회',
      feats: ['금화 5,000 + 컨디션 드링크 3장 (지금 열려 있는 구단에 바로 지급)',
              '계정당 1회 — 한 번 사면 다시 구매할 수 없습니다'],
      buffs: ['금화 5,000', '드링크 3장'] };
  }
  function bundleProduct() {
    var arr = secList(), names = [], i;
    for (i = 0; i < arr.length; i++) { names.push(arr[i].name); }
    return { id: BUNDLE_ID, kind: 'bundle', tab: 'sec', price: BUNDLE_PRICE, ico: '👩‍👩‍👧',
      name: '스페셜 비서 13명 전원 번들', sub: '13명 전원 · 단품 28,600원 대비 약 30% 할인',
      count: arr.length, names: names,
      feats: ['13명 전원 일괄 해금 — 단품 28,600원 → 번들 19,900원 (8,700원 절약)',
              '구매 즉시 비서실 잠금 슬롯이 모두 열립니다'],
      buffs: ['13명 전원', '약 30% 할인'] };
  }
  /* 보유 스페셜 비서가 전원인가 — 번들 카드의 '보유 완료' 판정 */
  function secAllOwned() {
    var arr = secList(), i, n = 0;
    for (i = 0; i < arr.length; i++) { if (owns(arr[i].id)) { n += 1; } }
    return arr.length > 0 && n === arr.length;
  }

  /* ═════════════ v131 — 금화 충전 4단계 (소모성 · 반복 구매) ═════════════
     호진님: "금화 충전 1,200 → 5,000 / 3,300 → 15,000 / 5,500 → 30,000 / 9,900 → 65,000"
     v133 — 호진님 지시: "현질 팩을 2배 이상으로 올려라." 가격은 그대로 두고 지급 금화만 상향.
       1,200 → 10,000(×2.00) · 3,300 → 35,000(×2.33) · 5,500 → 70,000(×2.33) · 9,900 → 150,000(×2.31)
     v144 — 호진님 확정: 지급량을 **절반**으로. 1,200 → 5,000 · 3,300 → 17,500 · 5,500 → 35,000 · 9,900 → 75,000.
     v229 — 9,900 팩만 75,000 → 55,000 으로 추가 조정(호진님 결정).
     v231 — 1원당 환율 역전 해소(호진님 결정 2026-12-20): 3,300 → 15,000(4.55) · 5,500 → 27,500(5.00). 최종 4.17/4.55/5.00/5.56 단조 증가.
     · 소모성이라 owns(보유) 목록에 남기지 않는다(같은 상품을 몇 번이든 다시 산다).
     · 결제 즉시 **현재 열려 있는 구단(S)** 에 금화를 넣고 save() 한다. */
  /* v144 — 지급량 절반(호진님 확정 2026-12-11): 1,200 → 5,000 · 3,300 → 17,500 · 5,500 → 35,000 · 9,900 → 75,000.
     가격은 그대로, 지급 금화만 내려 1원당 금화를 v133의 절반으로 되돌린다. */
  var GOLD_PACKS = [
    { id: 'gold_1200', price: 1200, gold: 5000,  tag: '가볍게',  ico: '💰' },
    { id: 'gold_3300', price: 3300, gold: 15000, tag: '인기',    ico: '💰' },
    { id: 'gold_5500', price: 5500, gold: 27500, tag: '넉넉히',  ico: '💰' },
    { id: 'gold_9900', price: 9900, gold: 55000, tag: '최대',    ico: '🏆' }   /* v229 — 75,000→55,000 (레전드 2명 수준 과다 지급 조정, 호진님 결정) */
  ];
  var GOLD_NOTE = '현재 열려 있는 구단에 즉시 지급됩니다 (소모성 · 반복 구매 가능)';
  function goldList() {
    var out = [], i, g;
    for (i = 0; i < GOLD_PACKS.length; i++) {
      g = GOLD_PACKS[i];
      out.push({ id: g.id, kind: 'gold', tab: 'gold', price: g.price, gold: g.gold, name: '금화 ' + num(g.gold),
        sub: num(g.gold) + ' 금화 · ' + g.tag, tag: g.tag, ico: g.ico });
    }
    return out;
  }
  function goldPackOf(id) {
    var i;
    for (i = 0; i < GOLD_PACKS.length; i++) { if (GOLD_PACKS[i].id === id) { return GOLD_PACKS[i]; } }
    return null;
  }

  /* ═════════════════════════ 1. 상품표 (가격·구성은 여기 한 표에서만 바뀐다) ═════════════════════════ */
  /* 스페셜 비서 11명은 DS.SECRETARIES(premium)에서 이름·역할·일러스트를 그대로 당겨 쓴다(1:1 연동).
     v125 — 버프 2줄은 DS.V107.secLines(id) 에서 온다(비서실과 같은 출처). */
  function secList() {
    var out = [], i, s;
    var arr = (DS.SECRETARIES || []);
    for (i = 0; i < arr.length; i++) {
      s = arr[i];
      if (!s || s.premium !== true) { continue; }
      out.push(s);
    }
    return out;
  }

  /* ═════════ v144 — 패스 통합: '30일 감독 패스' 하나 ═════════
     호진님 확정(2026-12-11): 영구 패스 2종(감독 편의 패스 · 광고 제거 패스)을 상점 노출에서 빼고
     **30일 기간제 3,900원 · 자동 갱신 없음** 한 상품으로 통합한다.
     혜택 4가지 — ① 30일 무제한 빠른 진행(리그·FA컵 포함 전 경기 · 광고 없음) ② 배속 ×4 해금
                 ③ 전면 광고 제거 ④ 전술 프리셋 3칸.
     · 기간제라 구매할 때 owns['pass_30d'].until = now + 30일 을 남기고, owns() 가 만료를 판정한다.
       만료되면 자동으로 잠기고(다시 ×1·×2 · 프리셋 1칸 · 광고 나옴) 같은 상품을 다시 살 수 있다.
     · 예전 세이브가 이미 산 pass_coach · pass_noads · pass_speed 는 영구 그대로 인정한다(hidden 상품).
       상점에는 통합 상품만 보이고, 이 셋은 productOf/grant/restore 경로에서만 쓰인다. */
  var PASS_DAYS = 30, PASS_MS = 30 * 86400000;
  var PASSES = [
    { id: 'pass_30d', kind: 'pass', tab: 'pass', price: 3900, days: PASS_DAYS, name: '30일 감독 패스',
      sub: '30일 기간제 · 자동 갱신 없음 — 혜택 4가지',
      feats: ['⏭ 빠른 진행 무제한 — 리그·FA컵·친선·S매치·챌린지·타워·유저 대전까지, 광고 없이 30일',
              '⚡ 배속 ×4 해금 (×1 · ×2 는 누구나 무료)',
              '🚫 전면 광고 제거 — 리그 3경기마다 나오던 5초 광고가 나오지 않습니다',
              '💾 전술 프리셋 저장칸 1 → 3칸 (슬롯 2·3 개방)',
              '30일이 지나면 자동으로 잠기고, 다시 구매할 수 있습니다 (자동 갱신 없음)'],
      ico: '⏭' },
    /* ── 예전 영구 패스 3종 — 상점 카드에는 그리지 않는다(hidden). 이미 산 세이브만 인정. ── */
    { id: 'pass_coach', kind: 'pass', tab: 'pass', price: 3900, hidden: true, legacy: true,
      name: '감독 편의 패스', sub: '예전 영구 패스 · 30일 감독 패스와 같은 혜택', feats: [], ico: '⏭' },
    { id: 'pass_noads', kind: 'pass', tab: 'pass', price: 3900, hidden: true, legacy: true,
      name: '광고 제거 패스', sub: '예전 영구 패스 · 전면 광고 제거', feats: [], ico: '🚫' },
    { id: 'pass_speed', kind: 'pass', tab: 'pass', price: 1900, hidden: true, legacy: true,
      name: '고속 배속 패스', sub: '예전 영구 패스 · 배속 ×4', feats: [], ico: '⚡' }
  ];
  var ONCE = [
    { id: 'owner_pack', kind: 'once', tab: 'club', price: 1900, name: '구단주 응원 팩',
      sub: '구단주 뱃지 · 전용 엠블럼·유니폼 색 · 지원금 3,000 · 매 시즌 시작 지원금 1,500 · 오픈 금카드 1명',
      feats: ['헤더에 👑 구단주 전용 뱃지',
              '구단 꾸미기·창단식에 구단주 전용 엠블럼(월계관)과 유니폼 색 2종',
              '시작 지원금 금화 3,000 (시즌 수입의 1/9 수준 — 밸런스 영향 없음)',
              '매 시즌 개막마다 구단주 지원금 금화 1,500 (영구 · 시즌 로그에 남습니다)',
              '오픈 이벤트가 끝난 뒤에도 특별 금카드 1명 영입 (구단마다 1회 · OVR 69 · 주급 0원)'],
      ico: '👑' }
  ];

  /* ═════════ v128 — 폭죽 4종 · 엠블럼 4종 스킨 단품 900원 통일 ═════════
     호진님: "폭죽 엠블럼 스킨도 과금으로" · "단품 900 통일".
     가격·이름은 DS.V107.FIRE / EMB 한 표에서만 온다(게임 안 상점과 같은 출처).
     v207 — 기본 무료는 '기본' 폭죽과 '클래식' 엠블럼뿐. 황금 불꽃도 900원 상품이 됐다(체험권 GOLDFIRE1 은 1시즌). */
  function skinList() {
    var out = [], i, k, e, tbl;
    var kinds = [{ t: 'fire', label: '골 폭죽', ico: '🎆' }, { t: 'emb', label: '엠블럼', ico: '🛡' }];
    for (i = 0; i < kinds.length; i++) {
      tbl = (DS.V107 && ((kinds[i].t === 'fire') ? DS.V107.FIRE : DS.V107.EMB)) || {};
      for (k in tbl) {
        if (!tbl.hasOwnProperty(k)) { continue; }
        e = tbl[k];
        if (!e || !(e.iap > 0)) { continue; }
        out.push({ id: 'skin_' + kinds[i].t + '_' + k, kind: 'skin', tab: 'skin', price: e.iap,
          skinKind: kinds[i].t, skinKey: k, name: e.name, sub: kinds[i].label + ' 스킨 · ' + e.desc,
          ico: kinds[i].ico });
      }
    }
    return out;
  }

  function slotProducts() {
    var out = [], n;
    for (n = 2; n <= 5; n++) {
      out.push({ id: 'slot_' + n, kind: 'slot', tab: 'club', slot: n, price: 1900,
        name: '세이브 슬롯 ' + n + '번', sub: '1번은 무료 · ' + n + '번 슬롯 영구 개방',
        ico: '💾' });
    }
    return out;
  }

  function allProducts() {
    var out = [], i, list = secList();
    /* v175 — 첫 구매 입문 팩(금화 탭 맨 위) · 13명 전원 번들(비서 탭 맨 위) */
    out.push(starterProduct());
    out.push(bundleProduct());
    for (i = 0; i < list.length; i++) {
      /* v125 — 상점 카드·결제 확인이 같은 2줄 버프(공통 + 개성)를 읽는다.
         (호진님: "비서들은 과금할때 능력치 뭐 올라간다 설명해주고") */
      var lines = (DS.V107 && DS.V107.secLines) ? DS.V107.secLines(list[i].id) : [];
      out.push({ id: list[i].id, kind: 'secretary', tab: 'sec', price: (list[i].price > 0 ? list[i].price : SEC_PRICE),
        name: list[i].name + ' · ' + list[i].role, sub: list[i].tag,
        buffs: lines.map(function (x) { return x.label; }),
        buffKeys: lines.map(function (x) { return x.k; }),
        art: list[i].art, ico: '👩' });
    }
    out = out.concat(PASSES, ONCE, slotProducts(), skinList(), goldList(), ticketList());
    return out;
  }
  function productOf(id) {
    var list = allProducts(), i;
    for (i = 0; i < list.length; i++) { if (list[i].id === id) { return list[i]; } }
    return null;
  }
  function productsOf(tab) {
    var list = allProducts(), out = [], i;
    for (i = 0; i < list.length; i++) { if (list[i].tab === tab) { out.push(list[i]); } }
    return out;
  }

  /* ═════════ v138 — 성향 변경권 (990원 · 소모성) ═════════
     호진님: "990원 성향 변경권" — 1군 선수 1명의 성향(7종)을 원하는 것으로 바꾸는 이용권.
     · 소모성이라 보유 '장수'로 남는다(금화 팩과 같은 방식 — owns 가 아니라 st.tk).
     · 사는 즉시 장수가 늘고, [사용]을 눌러 선수·성향을 고르면 1장이 빠지며 즉시 세이브에 반영된다.
     · 상점이 열리지 않는 테스트 기간에도 관리자 상점에서 그대로 쓸 수 있다. */
  var TICKETS = [
    { id: 'personality_ticket', kind: 'ticket', tab: 'pass', price: 990, tk: 'personality',
      name: '성향 변경권', sub: '1군 선수 1명의 성향을 7종 중 원하는 것으로',
      feats: ['원하는 1군 선수를 고르고 7종 성향(투지·창의·헌신·냉정·기교·화합·패기) 중 하나로 바꿉니다',
              '지금 성향은 그대로 보여 주고, 다른 성향을 고르면 변경 즉시 저장됩니다',
              '팀컬러 시너지(같은 성향 3·5·7·9·11명)와 7각 상성도 같이 바뀝니다'],
      ico: '🎭' }
  ];
  var TK_NAME = { personality: '성향 변경권' };
  function ticketList() { return TICKETS.slice(); }
  function ticketOf(id) {
    var i;
    for (i = 0; i < TICKETS.length; i++) { if (TICKETS[i].id === id) { return TICKETS[i]; } }
    return null;
  }
  function ticketCount(k) {
    var t = store().tk;
    return (t && typeof t[k] === 'number') ? t[k] : 0;
  }
  function ticketAdd(k, n) {
    var st = store();
    st.tk[k] = ticketCount(k) + (typeof n === 'number' ? n : 1);
    persist();
    if (UI.open) { render(); }
    return st.tk[k];
  }
  function ticketUse(k, n) {
    var st = store(), have = ticketCount(k), want = (typeof n === 'number') ? n : 1;
    if (have < want) { return { ok: false, error: 'empty', have: have }; }
    st.tk[k] = have - want;
    st.log.push({ t: Date.now(), id: 'ticket_' + k, k: 'use', src: 'game' });
    while (st.log.length > 60) { st.log.shift(); }
    persist();
    if (UI.open) { render(); }
    return { ok: true, left: st.tk[k] };
  }

  /* ═════════════════════════ 2. 권한 저장 (세이브와 분리) ═════════════════════════ */
  function blank() { return { v: 1, owns: {}, ad: { n: 0, shown: 0, last: -1 }, log: [], tk: { personality: 0 }, rw: { day: '', gold: 0, cond: 0, scout: 0, skip: 0 } }; }  var ST = null;
  function store() {
    if (ST) { return ST; }
    try {
      var raw = global.localStorage.getItem(KEY), d = null;
      /* v230 — 구매 저장 JSON이 깨져도 권한이 조용히 사라지지 않게:
         ① 깨진 원본은 KEY+'.corrupt'에 보존 ② 마지막 정상 백업(KEY+'.bak')에서 복구 시도
         ③ 복구/실패 모두 플래그를 남겨 UI가 알릴 수 있게 한다. */
      if (raw) {
        try { d = JSON.parse(raw); }
        catch (eParse) {
          try { global.localStorage.setItem(KEY + '.corrupt', raw); } catch (eC) { /* 보존 실패 무시 */ }
          global.__DS_IAP_CORRUPT = 1;
          try {
            var bak = global.localStorage.getItem(KEY + '.bak');
            d = bak ? JSON.parse(bak) : null;
            if (d) { global.__DS_IAP_RECOVERED = 1; }
          } catch (eBak) { d = null; }
        }
      }
      if (!d || typeof d !== 'object' || d.v !== 1) { d = blank(); }
      if (!d.owns || typeof d.owns !== 'object') { d.owns = {}; }
      if (!d.ad || typeof d.ad !== 'object') { d.ad = { n: 0, shown: 0, last: -1 }; }
      if (typeof d.ad.n !== 'number') { d.ad.n = 0; }
      if (typeof d.ad.shown !== 'number') { d.ad.shown = 0; }
      if (typeof d.ad.last !== 'number') { d.ad.last = -1; }
      if (!Array.isArray(d.log)) { d.log = []; }
      if (!d.rw || typeof d.rw !== 'object') { d.rw = { day: '', gold: 0, cond: 0, scout: 0 }; }
      if (!d.tk || typeof d.tk !== 'object') { d.tk = {}; }
      if (typeof d.tk.personality !== 'number' || !isFinite(d.tk.personality)) { d.tk.personality = 0; }
      d.tk.personality = Math.max(0, Math.round(d.tk.personality));
      if (typeof d.rw.day !== 'string') { d.rw.day = ''; }
      if (typeof d.rw.gold !== 'number') { d.rw.gold = 0; }
      if (typeof d.rw.cond !== 'number') { d.rw.cond = 0; }
      if (typeof d.rw.scout !== 'number') { d.rw.scout = 0; }
      ST = d;
    } catch (e) { ST = blank(); }
    return ST;
  }
  function persist() {
    try {
      var prev = global.localStorage.getItem(KEY);
      if (prev) { try { JSON.parse(prev); global.localStorage.setItem(KEY + '.bak', prev); } catch (ePrev) { /* 깨진 값은 백업으로 덮지 않음 */ } }
      global.localStorage.setItem(KEY, JSON.stringify(store())); return true;
    }
    catch (e) { global.__DS_IAP_ERR = String((e && e.message) || e); return false; }
  }
  function owns(id) {
    var o = store().owns, e = o && o[id];
    if (!e || e.on === false) { return false; }
    /* v144 — 기간제(30일 감독 패스)는 until 이 지나면 미보유로 본다 → 자동 잠금·재구매 가능 */
    if (e.until && Date.now() >= e.until) { return false; }
    return true;
  }
  /* ── v144 — 30일 감독 패스 혜택 4종 (예전 영구 패스도 같은 혜택으로 인정) ── */
  function passUntil() { var e = store().owns['pass_30d']; return (e && e.until) ? e.until : 0; }
  function passDaysLeft() { var u = passUntil(); return u > Date.now() ? Math.ceil((u - Date.now()) / 86400000) : 0; }
  function passExpired() { var e = store().owns['pass_30d']; return !!(e && e.until && Date.now() >= e.until); }
  function passActive() { return owns('pass_30d'); }
  function skipUnlimited() { return owns('pass_30d') || owns('pass_coach'); }       /* ① 무제한 빠른 진행 */
  function speed4On() { return owns('pass_30d') || owns('pass_coach') || owns('pass_speed'); }  /* ② ×4 배속 */
  function adFree() { return owns('pass_30d') || owns('pass_noads'); }             /* ③ 전면 광고 제거 */
  function presetsOn() { return owns('pass_30d') || owns('pass_coach'); }          /* ④ 프리셋 3칸 */
  function dayText(ms) {
    var d = new Date(ms); function p2(n) { return (n < 10 ? '0' : '') + n; }
    return d.getFullYear() + '-' + p2(d.getMonth() + 1) + '-' + p2(d.getDate());
  }
  function ownsSlot(n) { return n === 1 || owns('slot_' + n); }
  function ownedCount() {
    var o = store().owns, k, c = 0;
    for (k in o) { if (o.hasOwnProperty(k) && o[k] && o[k].on !== false) { c++; } }
    return c;
  }
  /* v219 — 이 Play 구매 토큰으로 이미 상품을 지급했는지(복원 때 같은 소모성 토큰을 두 번 주지 않게) */
  function tokenSeen(token) {
    if (!token) { return false; }
    var l = store().log || [], o = store().owns || {}, i, k;
    for (i = 0; i < l.length; i++) { if (l[i] && l[i].token === token) { return true; } }
    for (k in o) { if (o.hasOwnProperty(k) && o[k] && o[k].token === token) { return true; } }
    return false;
  }
  function grant(id, src, token) {
    var p = productOf(id), st = store(), t = Date.now();
    if (!p) { return { ok: false, error: 'unknown_product' }; }
    /* v175 — 첫 구매 입문 팩: 계정당 1회. 금화·드링크는 게임 상태를 아는 game.js 가 넣는다. */
    if (p.kind === 'starter') { return grantStarter(p, src, token); }
    /* v175 — 13명 전원 번들: 번들 권한 + 비서 13명 권한을 한 번에 남긴다(단품 재구매 불가) */
    if (p.kind === 'bundle') { return grantBundle(p, src, token); }
    /* v131 — 금화 충전은 소모성: owns 에 넣지 않고 이력만 남긴다(반복 구매) */
    if (p.kind === 'gold') {
      return grantGold(p, src, token);
    }
    /* v138 — 이용권도 소모성: 장수만 늘리고 owns 에는 남기지 않는다 */
    if (p.kind === 'ticket') {
      var stT = store();
      stT.log.push({ t: t, id: id, k: 'ticket', src: src || 'test', n: 1, token: token || '' });
      while (stT.log.length > 60) { stT.log.shift(); }
      persist();
      var cnt = ticketAdd(p.tk, 1);
      return { ok: true, product: p, consumable: true, ticket: p.tk, count: cnt };
    }
    if (owns(id)) { return { ok: false, error: 'already', product: p }; }
    var ent = { at: t, src: src || 'test', token: token || '' };
    /* v144 — 30일 감독 패스는 구매 순간부터 30일 (자동 갱신 없음) */
    if (p.days) { ent.until = t + p.days * 86400000; }
    st.owns[id] = ent;
    st.log.push({ t: t, id: id, k: 'grant', src: src || 'test' });
    if (st.log.length > 60) { st.log.shift(); }
    persist();
    apply(id);
    return { ok: true, product: p };
  }
  function revoke(id) {
    delete store().owns[id];
    persist();
    apply(id);
  }
  /* ═════════════ v175 — 첫 구매 입문 팩 지급(금화 5,000 + 드링크 3장) ═════════════
     · 계정당 1회(비소모성). gold.js 쪽 지급은 game.js 의 iap.starterApply 가 맡고, 여기서는 권한·이력만 갖는다.
     · 게임 상태를 모르는 상태(부팅 전)라 지급이 밀리면 pending 으로 남기고 부팅 뒤 apply(null) 가 다시 부른다. */
  function grantStarter(p, src, token) {
    var st = store(), t = Date.now(), out = { ok: true, product: p, starter: true, gold: p.gold, drinks: p.drinks };
    if (owns(p.id)) { return { ok: false, error: 'already', product: p }; }
    st.owns[p.id] = { at: t, src: src || 'test', token: token || '' };
    st.log.push({ t: t, id: p.id, k: 'starter', src: src || 'test', gold: p.gold || 0, drinks: p.drinks || 0 });
    while (st.log.length > 60) { st.log.shift(); }
    try {
      if (DS.game && DS.game.iap && DS.game.iap.starterApply) {
        var r = DS.game.iap.starterApply(p.id);
        if (r) { out.gold = (r.gold != null ? r.gold : out.gold); out.drinks = (r.drinks != null ? r.drinks : out.drinks); out.money = r.money; }
        if (r && r.ok === false) { out.ok = false; out.error = r.error || 'starter_fail'; }
      } else { out.pending = true; }
    } catch (e) {
      out.ok = false; out.error = String((e && e.message) || e);
    }
    persist();
    if (UI.open) { render(); }
    return out;
  }
  function grantBundle(p, src, token) {
    var st = store(), t = Date.now(), arr = secList(), i, s, added = 0, had = 0;
    if (owns(p.id)) { return { ok: false, error: 'already', product: p }; }
    st.owns[p.id] = { at: t, src: src || 'test', token: token || '' };
    for (i = 0; i < arr.length; i++) {
      s = arr[i];
      if (owns(s.id)) { had += 1; continue; }
      st.owns[s.id] = { at: t, src: 'bundle', token: '' };
      added += 1;
    }
    st.log.push({ t: t, id: p.id, k: 'bundle', src: src || 'test', n: added });
    while (st.log.length > 60) { st.log.shift(); }
    persist();
    apply(null);
    return { ok: true, product: p, bundle: true, added: added, had: had, total: arr.length };
  }
  /* v131 — 금화 충전 지급: 지금 열려 있는 구단(S)에 즉시 넣고 저장한다.
     게임 상태를 아는 쪽은 game.js 라서 DS.game.iap.goldCharge(id) 에 맡기고,
     여기서는 구매 이력만 남긴다(소모성 · 반복 구매). */
  function grantGold(p, src, token) {
    var st = store(), t = Date.now(), out = { ok: true, product: p, consumable: true, gold: p.gold || 0 };
    st.log.push({ t: t, id: p.id, k: 'gold', src: src || 'test', gold: p.gold || 0, token: token || '' });
    while (st.log.length > 60) { st.log.shift(); }
    try {
      if (DS.game && DS.game.iap && DS.game.iap.goldCharge) {
        out.applied = DS.game.iap.goldCharge(p.id);
        if (out.applied && out.applied.money != null) { out.money = out.applied.money; }
        if (out.applied && out.applied.add != null) { out.gold = out.applied.add; }
        if (out.applied && out.applied.ok === false) { out.ok = false; out.error = out.applied.error || 'gold_fail'; }
      } else { out.pending = true; }
    } catch (e) {
      out.ok = false; out.error = String((e && e.message) || e);
    }
    persist();
    if (UI.open) { render(); }
    return out;
  }
  function resetAll() {
    ST = blank();
    persist();
    apply(null);
  }
  /* 상품 효과는 게임 상태를 가진 game.js 가 적용한다(iap.js 는 상품·권한만 안다). */
  function apply(id) {
    try {
      if (DS.game && DS.game.iap && DS.game.iap.apply) { DS.game.iap.apply(id); }
      else { global.__DS_IAP_PENDING = true; }
    } catch (e) { global.__DS_IAP_APPLY_ERR = String((e && e.message) || e); }
    /* 광고 브리지에도 알린다(없으면 무시) */
    if (id === 'pass_noads' && owns('pass_noads')) { bridgeAdsRemoved(); }
    if (id === 'pass_30d' && adFree()) { bridgeAdsRemoved(); }
    if (UI.open) { render(); }
  }

  /* ═════════════════════════ 3. 결제 브리지 어댑터 ═════════════════════════ */
  /* 계약(Android WebView) — 앱 쪽에서 아래 두 함수를 노출하면 그대로 붙는다.
       window.AndroidBilling.purchase(sku)  → 'ok' | 'cancel' | 'fail'  (동기로 돌려주거나)
       window.DS_IAP_RESULT(ok, sku, token, err)  ← 비동기 콜백(있으면 이쪽을 먼저 쓴다)
       window.AndroidBilling.restore()      → JSON 문자열 [{sku, token}, ...]
     Play TWA — v219: PaymentRequest(supportedMethods 'https://play.google.com/billing', data.sku) 로
       Play 결제 시트를 띄워 purchaseToken 을 받고, 소모성·기간제만 service.consume(token) 으로 소비한다.
       복원은 navigator.getDigitalGoodsService('https://play.google.com/billing').listPurchases(). */
  var TWA_STORE = 'https://play.google.com/billing';
  /* v219 — Play TWA 에서 결제 뒤 반드시 서비스가 consume(token) 해야 하는 상품(다시 팔 수 있어야 하는 것):
       금화 4종 · 성향 변경권 = 소모성(반복 구매) · pass_30d = 30일 뒤 만료되어 재구매해야 하는 기간제.
     영구 상품(비서 단품·번들·입문 팩·구단주 팩·슬롯·스킨)은 앱 셸(BillingAck)이 acknowledgePurchase() 만 하고
     여기서 consume 하지 않는다 — consume 하면 다시 살 수 있는 상품이 되어 버린다. */
  var TWA_CONSUME = {
    gold_1200: 1, gold_3300: 1, gold_5500: 1, gold_9900: 1,
    personality_ticket: 1,
    pass_30d: 1
  };
  function twaConsumable(id) { return !!TWA_CONSUME[id]; }
  function twaConsumeSkus() {
    var out = [], k;
    for (k in TWA_CONSUME) { if (TWA_CONSUME.hasOwnProperty(k)) { out.push(k); } }
    return out;
  }
  function twaService() {
    if (!(global.navigator && typeof global.navigator.getDigitalGoodsService === 'function')) {
      return global.Promise ? global.Promise.reject(new Error('no_digital_goods')) : null;
    }
    return global.navigator.getDigitalGoodsService(TWA_STORE);
  }
  /* Play 에서 구매 토큰을 소비한다(다시 살 수 있게). 성공 cb(true) · 실패 cb(false, 이유) */
  function twaConsume(token, cb) {
    cb = cb || function () {};
    if (!token) { return cb(false, 'no_token'); }
    if (!global.Promise) { return cb(false, 'no_promise'); }
    try {
      twaService().then(function (svc) {
        if (!svc || typeof svc.consume !== 'function') { return cb(false, 'no_consume'); }
        return svc.consume(token).then(function () { cb(true); });
      }).catch(function (e) { cb(false, String((e && e.message) || e || 'consume_fail')); });
    } catch (e2) { cb(false, String(e2)); }
  }
  /* Play 결제 시트(PaymentRequest + Digital Goods API) — 결과는 fin({ok, token, sku, cancel, error}) */
  function twaPay(id, fin) {
    var p = productOf(id), PR = global.PaymentRequest;
    if (!p) { fin({ ok: false, error: 'unknown_product' }); return; }
    if (typeof PR !== 'function' || !global.Promise) { fin({ ok: false, error: 'play_billing_unavailable' }); return; }
    var req;
    try {
      req = new PR(
        [{ supportedMethods: TWA_STORE, data: { sku: id } }],
        { total: { label: (p.name || '꼬마일레븐 FC'), amount: { currency: 'KRW', value: String(p.price) } } }
      );
    } catch (e1) { fin({ ok: false, error: 'play_billing_unavailable' }); return; }
    var can = true;
    try { can = req.canMakePayment ? req.canMakePayment() : true; } catch (e2) { can = true; }
    global.Promise.resolve(can).then(function (able) { return able !== false; }, function () { return true; }).then(function (able) {
      if (!able) { fin({ ok: false, error: 'play_billing_unavailable' }); return; }
      return req.show().then(function (resp) {
        var det = (resp && resp.details) || {};
        var token = det.purchaseToken || det.token || '';
        var sku = det.itemId || det.sku || id;
        try { if (resp && resp.complete) { resp.complete('success'); } } catch (e3) { /* 무시 */ }
        global.__DS_IAP_TWA_LAST = { sku: sku, token: token ? (String(token).slice(0, 10) + '…') : '' };
        if (!token) { fin({ ok: false, error: 'no_token' }); return; }
        if (sku && sku !== id) { fin({ ok: false, error: 'sku_mismatch' }); return; }
        fin({ ok: true, token: token, sku: sku });
      });
    }).catch(function (e4) {
      var nm = String((e4 && (e4.name || e4.code)) || '');
      var msg = String((e4 && e4.message) || e4 || '');
      if (/abort/i.test(nm) || /abort|cancel/i.test(msg)) { fin({ ok: false, cancel: true }); return; }
      fin({ ok: false, error: 'play_billing_failed: ' + (msg || nm || 'error') });
    });
  }
  var Bridge = {
    kind: function () {
      try {
        if (global.AndroidBilling && typeof global.AndroidBilling.purchase === 'function') { return 'webview'; }
        if (global.navigator && typeof global.navigator.getDigitalGoodsService === 'function') { return 'twa'; }
      } catch (e) { /* 무시 */ }
      return 'test';
    },
    label: function () {
      var k = this.kind();
      return k === 'webview' ? 'Android 결제' : (k === 'twa' ? 'Play 스토어 결제' : '스토어 결제');
    },
    /* cb({ok, cancel, token, error}) */
    purchase: function (id, cb) {
      var k = this.kind(), done = false;
      function fin(r) { if (done) { return; } done = true; cb(r || { ok: false, error: 'no_result' }); }
      if (k === 'webview') {
        global.DS_IAP_RESULT = function (ok, sku, token, err) {
          try { delete global.DS_IAP_RESULT; } catch (e) { global.DS_IAP_RESULT = null; }
          if (sku && sku !== id) { return; }
          fin(ok ? { ok: true, token: token || '' } : { ok: false, error: String(err || 'fail') });
        };
        try {
          var r = global.AndroidBilling.purchase(id);
          if (r === 'ok' || r === true) { fin({ ok: true, token: '' }); }
          else if (r === 'cancel') { fin({ ok: false, cancel: true }); }
          else if (r === 'fail' || r === false) { fin({ ok: false, error: 'fail' }); }
          else if (typeof r === 'string' && r.charAt(0) === '{') {
            var j = {}; try { j = JSON.parse(r); } catch (e2) { j = {}; }
            if (j.ok) { fin({ ok: true, token: j.token || '' }); }
            else { fin({ ok: false, error: String(j.error || 'fail'), cancel: !!j.cancel }); }
          }
          /* 그 밖(undefined·대기)는 DS_IAP_RESULT 콜백을 기다린다 */
        } catch (e3) { fin({ ok: false, error: String(e3) }); }
        global.setTimeout(function () { fin({ ok: false, error: 'timeout' }); }, 60000);
        return;
      }
      if (k === 'twa') {
        /* v219 — TWA: PaymentRequest('https://play.google.com/billing') 로 Play 결제 시트를 띄운다.
           결제가 끝나면 response.details.purchaseToken 을 돌려받아 fin({ok:true, token}) → doBuy 가 지급·consume. */
        twaPay(id, fin);
        return;
      }
      /* v208 — 브리지 없음(일반 웹) = **지급 없음**. 예전엔 0.55초 뒤 성공 처리해 공짜로 지급됐다. */
      fin({ ok: false, error: 'no_bridge' });
      return;
    },
    restore: function (cb) {
      var k = this.kind();
      if (k === 'webview' && global.AndroidBilling && typeof global.AndroidBilling.restore === 'function') {
        try {
          var r = global.AndroidBilling.restore(), list = [];
          if (typeof r === 'string' && r) { try { list = JSON.parse(r) || []; } catch (e) { list = []; } }
          else if (Array.isArray(r)) { list = r; }
          return cb({ ok: true, list: list });
        } catch (e2) { return cb({ ok: false, list: [], error: String(e2) }); }
      }
      if (k === 'twa') {
        try {
          twaService().then(function (svc) {
            if (!svc || !svc.listPurchases) { return cb({ ok: false, list: [], error: 'play_billing_unavailable' }); }
            return svc.listPurchases().then(function (arr) {
              cb({ ok: true, list: (arr || []).map(function (x) { return { sku: x.itemId || x.sku, token: x.purchaseToken || '' }; }) });
            });
          }).catch(function (e3) { cb({ ok: false, list: [], error: 'play_billing_unavailable' }); });
        } catch (e4) { cb({ ok: false, list: [], error: String(e4) }); }
        return;
      }
      cb({ ok: true, list: [], test: true });
    }
  };
  function bridgeAdsRemoved() {
    try { if (global.AndroidAds && typeof global.AndroidAds.setAdsRemoved === 'function') { global.AndroidAds.setAdsRemoved(true); } } catch (e) { /* 무시 */ }
  }

  /* ═════════════════════════ 4. 전면 광고 훅 (리그 3경기마다 · 5초 뒤 건너뛰기) ═════════════════════════ */
  /* AD_ON = false 한 줄이면 전면 광고 훅을 통째로 끈다(테스트 기간에 광고를 빼고 싶을 때)
     v94b — 테스트 기간에는 끈다. 출시할 때 이 한 줄만 true 로 되돌리면 3경기마다 광고가 다시 뜬다. */
  var AD_ON = false, AD_EVERY = 3, AD_SECONDS = 5, AD = { open: false, left: 0, timer: null, cb: null };
  /* v247 (감사 B3) — 5초 테스트 광고는 개발 편의용이라 기본 꺼짐.
     브리지(AndroidAds)가 없는 일반 웹에서 테스트 모달로 보상을 받던 경로를 막는다.
     개발/검수 때만 이 한 줄을 true 로 바꿔 켠다(URL 파라미터로는 못 켠다 — 유저가 붙일 수 있어서). */
  var AD_TEST = false;
  function adBridge() {
    try { return !!(global.AndroidAds && typeof global.AndroidAds.showRewarded === 'function'); }
    catch (e) { return false; }
  }
  function adTestAllowed() { return AD_TEST === true; }
  /* 리그 경기를 시작할 때 game.js 가 부른다. 이번 경기 전에 광고를 띄워야 하면 true(1회 소모). */
  function adDue(kind) {
    if (!AD_ON) { return false; }
    if (kind !== 'league') { return false; }
    var st = store();
    st.ad.n = (st.ad.n || 0) + 1;
    persist();
    if (adFree()) { return false; }
    if (st.ad.n % AD_EVERY !== 0) { return false; }
    st.ad.shown = (st.ad.shown || 0) + 1;
    st.ad.last = st.ad.n;
    persist();
    return true;
  }
  function adShow(cb) {
    AD.cb = cb || function () {};
    AD.open = true;
    AD.left = AD_SECONDS;
    buildAd();
    var root = el('m-iap-ad');
    if (root) { root.classList.add('on'); root.removeAttribute('aria-hidden'); }
    try { if (global.AndroidAds && typeof global.AndroidAds.showInterstitial === 'function') { global.AndroidAds.showInterstitial(); } } catch (e) { /* 무시 */ }
    adPaint();
    if (AD.timer) { global.clearInterval(AD.timer); }
    AD.timer = global.setInterval(function () {
      AD.left -= 1;
      adPaint();
      if (AD.left <= 0) { adStop(); }
    }, 1000);
  }
  function adStop() {
    if (AD.timer) { global.clearInterval(AD.timer); }
    AD.timer = null;
  }
  function adPaint() {
    var root = el('m-iap-ad');
    if (!root) { return; }
    var b = root.querySelector('.iad-skip'), t = root.querySelector('.iad-count'), bar = root.querySelector('.iad-bar i');
    var ready = AD.left <= 0;
    if (t) { t.textContent = ready ? '광고 종료' : AD.left + '초'; }
    if (b) {
      b.disabled = !ready;
      b.textContent = ready ? '건너뛰기 ✕' : '건너뛰기 (' + AD.left + ')';
    }
    if (bar) { bar.style.width = Math.max(0, Math.min(100, (1 - AD.left / AD_SECONDS) * 100)) + '%'; }
    global.__DS_AD_STATE = AD.open ? ('on:' + AD.left) : 'off';
  }
  function adClose(byUser) {
    if (!AD.open) { return false; }
    adStop();
    AD.open = false;
    var root = el('m-iap-ad');
    if (root) { root.classList.remove('on'); root.setAttribute('aria-hidden', 'true'); }
    var cb = AD.cb; AD.cb = null;
    global.__DS_AD_STATE = 'off';
    if (byUser) { toast('광고를 건너뛰었습니다'); }
    if (cb) { cb(); }
    return true;
  }
  function buildAd() {
    var root = el('m-iap-ad');
    if (!root) { return; }
    if (root.getAttribute('data-built') === '1') { return; }
    root.setAttribute('data-built', '1');
    root.innerHTML =
      '<div class="iad-card">' +
        '<div class="iad-top"><span class="iad-tag">AD · 광고</span></div>' +
        '<div class="iad-body"><div class="iad-art"><b>⚽</b><span class="iad-count">5초</span></div>' +
        '<div class="iad-txt"><b>리그 3경기마다 나오는 전면 광고 자리입니다</b>' +
        '<span>5초가 지나면 [건너뛰기]가 열립니다. 30일 감독 패스를 보유하면 이 화면이 나오지 않습니다.</span>' +
        '<div class="iad-bar"><i></i></div></div></div>' +
        '<div class="iad-foot"><button type="button" class="iad-skip" data-iap="ad-skip" disabled>건너뛰기 (5)</button>' +
        (visible() ? '<button type="button" class="iad-buy" data-iap="ad-buy" data-id="pass_30d">30일 감독 패스 · 3,900원</button>' : '') +
        '</div></div>';
  }

  /* ═════════════════════════ 4b. 보상형 광고 (하루 3회 · 금화 / 컨디션) ═════════════════════════
     호진님: "하루3번 광고보고 돈 수급하게" · "컨디션도 보상형 광고"
     · 유저가 직접 누르는 Rewarded Ad — 일일 3회(로컬 날짜 YYYY-MM-DD 기준, 자정에 자동 초기화).
     · Android 래퍼: window.AndroidAds.showRewarded(kind) → 끝나면 래퍼가
       window.__DS_REWARD_CB(true/false) 를 부르면 지급(중단이면 false → 미지급).
     · 일반 웹·테스트: 5초 카운트다운 테스트 광고 모달 — 5초 전에 닫으면 미지급,
       5초 뒤 [보상 받기]로 지급한다. AD_ON(자동 전면 광고)과는 완전히 별개다. */
  var REWARD_DEFS = {
    /* v169 ① — 하루 3회 · 1회 500 금화(최대 1,500).
       호진님 지시: v168 에서 600 으로 올렸던 금화 광고 보상을 **500 으로 원복**한다
       (v145 에서 내렸던 500 값 — 광고 시트·버튼·백과사전·사전 6개 언어까지 같은 값을 쓴다). */
    gold: { key: 'gold', name: '금화 지원금', ico: '💰', amount: 500, perDay: 3,
      line: '광고를 끝까지 보면 금화 500을 받습니다' },
    /* v201 ② — 광고 회복: 하루 2회 · +7. 무료 휴식(+5)·드링크(+10) 사이에 두어
       '광고만으로 컨디션 80+ 유지' 되던 구멍(+10 × 3회)을 없앨다. */
    cond: { key: 'cond', name: '팀 컨디션 회복', ico: '💚',
      amount: (global.DS && global.DS.V106 && global.DS.V106.adCondGain) || 7, perDay: 2,
      line: '광고를 끝까지 보면 팀 컨디션 +' + ((global.DS && global.DS.V106 && global.DS.V106.adCondGain) || 7) },
    /* v138 — 스카우트 사무소·이적시장 [광고 보고 무료 갱신] — 하루 3회 · 금화 차감 없음.
       지급은 game.js applyAdReward('scout') 이 매물 8명을 새로 뽑는다(금화 0). */
    scout: { key: 'scout', name: '스카우트 무료 갱신', ico: '🔭', amount: 0, perDay: 3,
      line: '광고를 끝까지 보면 이적시장 매물 8명을 무료로 새로 뽑습니다' },
    /* v144 — 무과금 유저의 [⏭ 빠른 진행] 스킵권. 광고 1회 = 스킵권 3장, 하루 3회(=최대 9경기).
       지급은 game.js applyAdReward('skip') 이 세이브(S.skip)에 3장을 더한다. */
    skip: { key: 'skip', name: '스킵권 3회', ico: '⏭', amount: 3, perDay: 3,
      line: '광고를 끝까지 보면 빠른 진행 스킵권 3장을 받습니다 (하루 3회 · 최대 9경기)' }
  };
  var RW = { open: false, kind: null, left: 0, timer: null, cb: null, day: '', pending: null };
  function todayKey() {
    var d = new Date();
    function p2(n) { return (n < 10 ? '0' : '') + n; }
    return d.getFullYear() + '-' + p2(d.getMonth() + 1) + '-' + p2(d.getDate());
  }
  function rwState() {
    var st = store(), t = todayKey();
    if (st.rw.day !== t) { st.rw = { day: t, gold: 0, cond: 0, scout: 0, skip: 0 }; persist(); }
    if (typeof st.rw.scout !== 'number') { st.rw.scout = 0; }
    if (typeof st.rw.skip !== 'number') { st.rw.skip = 0; }
    return st.rw;
  }
  function rewardDef(kind) { return REWARD_DEFS[kind] || REWARD_DEFS.gold; }
  function rewardUsed(kind) { var r = rwState(); return (r[kind] || 0); }
  function rewardLeft(kind) { var d = rewardDef(kind); return Math.max(0, d.perDay - rewardUsed(kind)); }
  function rwEl(id) { return global.document ? global.document.getElementById(id) : null; }
  function rwToast(msg) {
    try { if (DS.game && DS.game.toast) { DS.game.toast(msg); return; } } catch (e) { /* 무시 */ }
    try { global.console && global.console.log('[reward] ' + msg); } catch (e2) { /* 무시 */ }
  }
  function rewardBuild() {
    var root = rwEl('m-iap-rw');
    if (!root || root.getAttribute('data-built') === '1') { return; }
    root.setAttribute('data-built', '1');
    root.innerHTML =
      '<div class="iad-card rw-card">' +
        '<div class="iad-top"><span class="iad-tag">AD · 보상형 광고</span></div>' +
        '<div class="iad-body"><div class="iad-art rw-art"><b>📺</b><span class="iad-count rw-count">5초</span></div>' +
        '<div class="iad-txt"><b class="rw-title">광고를 보는 중…</b>' +
        /* v210 ⑥ — v208 QA B9: 5초 전에 닫으면 보상이 없다는 안내가 작은 회색 글씨뿐이었다 → 눈에 띄게 */
        '<span class="rw-sub" style="color:#ffd98a !important;font-weight:800;font-size:9.5px">5초가 지나면 [보상 받기]가 열립니다. 그 전에 닫으면 보상은 지급되지 않습니다.</span>' +
        '<div class="iad-bar"><i class="rw-bar"></i></div></div></div>' +
        '<div class="iad-foot">' +
        '<button type="button" class="iad-skip rw-close" data-iap="rw-close">닫기 · 보상 없음</button>' +
        '<button type="button" class="iad-buy rw-claim" data-iap="rw-claim" disabled>보상 받기</button>' +
        '</div></div>';
  }
  function rewardPaint() {
    var root = rwEl('m-iap-rw');
    if (!root) { return; }
    var b = root.querySelector('.rw-claim'), t = root.querySelector('.rw-count'), bar = root.querySelector('.rw-bar');
    var cbtn = root.querySelector('.rw-close');
    var ready = RW.left <= 0;
    /* v102b — '__free' 는 시청 확인용 광고(창단식 리롤) — 버튼 문구만 [광고 완료 · 적용] */
    var lab = RW.kind === '__free' ? '광고 완료 · 적용' : '보상 받기';
    if (t) { t.textContent = ready ? '완료' : RW.left + '초'; }
    if (cbtn) { cbtn.textContent = ready ? '닫기' : '닫기 · 보상 없음'; }   /* v210 ⑥ — 닫으면 보상이 없다는 걸 버튼에 적는다 */
    if (b) {
      b.disabled = !ready;
      b.textContent = ready ? lab : (lab + ' (' + RW.left + ')');
      b.setAttribute('data-iap', RW.kind === '__free' ? 'ad-apply' : 'rw-claim');
    }
    if (bar) { bar.style.width = Math.max(0, Math.min(100, (1 - RW.left / 5) * 100)) + '%'; }
    global.__DS_RW_STATE = RW.open ? ('on:' + RW.left) : 'off';
  }
  function rewardStop() {
    if (RW.timer) { global.clearInterval(RW.timer); }
    RW.timer = null;
  }
  function rewardOpen(kind) {
    var d = rewardDef(kind);
    RW.kind = d.key; RW.open = true; RW.left = 5;
    rewardBuild();
    var root = rwEl('m-iap-rw');
    if (root) {
      var tt = root.querySelector('.rw-title'); if (tt) { tt.textContent = d.ico + ' ' + d.name + ' — ' + d.line; }
      root.classList.add('on'); root.removeAttribute('aria-hidden');
    }
    rewardPaint();
    rewardStop();
    RW.timer = global.setInterval(function () {
      RW.left -= 1;
      rewardPaint();
      if (RW.left <= 0) { rewardStop(); }
    }, 1000);
  }
  function rewardClose() {
    if (!RW.open) { return false; }
    rewardStop();
    RW.open = false; RW.kind = null;
    var root = rwEl('m-iap-rw');
    if (root) { root.classList.remove('on'); root.setAttribute('aria-hidden', 'true'); }
    global.__DS_RW_STATE = 'off';
    return true;
  }
  /* 지급 — 브리지에서도 부를 수 있게 window.__DS_REWARD_CB 로 노출 */
  function rewardGrant(kind, ok) {
    /* v102b — '__free' 는 보상을 주지 않는 시청 확인 광고 — 화면에 있던 콜백만 부른다 */
    if (kind === '__free') {
      var fcb = RW.cb; RW.cb = null;
      if (!ok) {
        rwToast('광고를 끝까지 봐야 적용됩니다.');
        rewardClose();
        if (fcb) { fcb({ ok: false, error: 'cancel' }); }
        return { ok: false, error: 'cancel' };
      }
      rewardClose();
      if (fcb) { fcb({ ok: true }); }
      return { ok: true };
    }
    var d = rewardDef(kind);
    if (!ok) { rwToast('광고가 중단되어 보상을 받지 못했습니다.'); rewardClose(); return { ok: false }; }
    var left = rewardLeft(kind);
    if (left <= 0) { rwToast('오늘 ' + d.name + ' 보상은 모두 받았습니다 (내일 0시 초기화)'); rewardClose(); return { ok: false, error: 'limit' }; }
    var r = rwState();
    r[d.key] = (r[d.key] || 0) + 1;
    persist();
    var out = { ok: true, kind: d.key, amount: d.amount, used: r[d.key], left: rewardLeft(d.key) };
    try {
      if (DS.game && DS.game.applyAdReward) { out.applied = DS.game.applyAdReward(d.key, d.amount); }
    } catch (e) { global.__DS_RW_ERR = String((e && e.message) || e); }
    rewardClose();
    rwToast(d.ico + ' ' + d.name + ' · ' + (d.key === 'gold' ? num(d.amount) + ' 금화' :
      (d.key === 'scout' ? '매물 8명 새로 뽑기' : (d.key === 'skip' ? '스킵권 +3장' : '컨디션 +' + d.amount))) +
      ' — 오늘 ' + out.used + '/' + d.perDay);
    return out;
  }
  function rewardShow(kind, cb) {
    var d = rewardDef(kind);
    if (RW.open) { return { ok: false, error: 'busy' }; }
    if (rewardLeft(d.key) <= 0) {
      rwToast('오늘 ' + d.name + ' 보상은 모두 받았습니다 — 내일 0시에 다시 ' + d.perDay + '회 충전됩니다.');
      return { ok: false, error: 'limit' };
    }
    /* v247 B3 — 브리지 없음 + 테스트 플래그 꺼짐이면 보상 없이 차단(미출시·일반 웹) */
    if (!adBridge() && !adTestAllowed()) {
      rwToast('광고를 불러올 수 없습니다.');
      if (cb) { cb({ ok: false, error: 'no_bridge' }); }
      return { ok: false, error: 'no_bridge' };
    }
    RW.cb = cb || null;
    /* Android 래퍼 — showRewarded(kind) 후 __DS_REWARD_CB(true/false).
       콜백은 대기 중일 때 1회만 받는다(밖에서 임의 호출로 지급받는 경로 차단). */
    try {
      if (adBridge()) {
        RW.pending = d.key;
        global.__DS_REWARD_CB = function (ok) {
          if (RW.pending !== d.key) { return; }
          RW.pending = null;
          var r = rewardGrant(d.key, ok !== false); if (RW.cb) { RW.cb(r); RW.cb = null; }
        };
        global.AndroidAds.showRewarded(d.key);
        return { ok: true, bridge: 'android' };
      }
    } catch (e) { RW.pending = null; if (!adTestAllowed()) { rwToast('광고를 불러올 수 없습니다.'); if (cb) { cb({ ok: false, error: 'no_bridge' }); } return { ok: false, error: 'no_bridge' }; } }
    rewardOpen(d.key);
    return { ok: true, bridge: 'test' };
  }

  /* ── v102b — 시청 확인형 광고(하루 한도 없음) ─────────────────────────────
     창단식 감독 리롤 · 선수 리롤이 쓴다. 금화/컨디션 보상 카운터(RW defs)를 건드리지 않고
     같은 5초 테스트 광고 카드를 띄운 뒤 cb({ok:true/false}) 만 돌려준다(중단이면 ok:false).
     리롤 횟수 제한은 화면(game.js)이 갖는다 — 광고 자체는 하루 제한이 없다. */
  function adWatch(title, sub, ico, cb) {
    if (RW.open) { return { ok: false, error: 'busy' }; }
    if (!adBridge() && !adTestAllowed()) {
      rwToast('광고를 불러올 수 없습니다.');
      if (cb) { cb({ ok: false, error: 'no_bridge' }); }
      return { ok: false, error: 'no_bridge' };
    }
    /* Android 래퍼가 있으면 실제 보상형 광고에 'reroll' 종류로 넘긴다 */
    try {
      if (adBridge()) {
        RW.kind = '__free'; RW.cb = cb || null; RW.pending = '__free';
        global.__DS_REWARD_CB = function (ok) {
          if (RW.pending !== '__free') { return; }
          RW.pending = null;
          var f = RW.cb; RW.cb = null; RW.open = false; RW.kind = null;
          global.__DS_RW_STATE = 'off';
          if (f) { f({ ok: ok !== false }); }
        };
        global.AndroidAds.showRewarded('reroll');
        return { ok: true, bridge: 'android' };
      }
    } catch (e) { RW.pending = null; if (!adTestAllowed()) { rwToast('광고를 불러올 수 없습니다.'); if (cb) { cb({ ok: false, error: 'no_bridge' }); } return { ok: false, error: 'no_bridge' }; } }
    RW.kind = '__free'; RW.open = true; RW.left = 5; RW.cb = cb || null;
    rewardBuild();
    var root = rwEl('m-iap-rw');
    if (root) {
      var tg = root.querySelector('.iad-tag'); if (tg) { tg.textContent = 'AD · 광고 시청'; }
      var tt = root.querySelector('.rw-title'); if (tt) { tt.textContent = (ico || '📺') + ' ' + title; }
      var ss = root.querySelector('.rw-sub');
      if (ss) { ss.textContent = sub || '5초가 지나면 [광고 완료]가 열립니다. 그 전에 닫으면 적용되지 않습니다.'; }
      root.classList.add('on'); root.removeAttribute('aria-hidden');
    }
    rewardPaint();
    rewardStop();
    RW.timer = global.setInterval(function () {
      RW.left -= 1;
      rewardPaint();
      if (RW.left <= 0) { rewardStop(); }
    }, 1000);
    return { ok: true, bridge: 'test' };
  }

  /* ═════════════════════════ 5. 상점 UI ═════════════════════════ */
  var UI = { open: false, tab: 'gold', focus: null, busy: null, confirm: null };   /* v229 — 첫 탭은 입문 팩이 있는 금화 충전(19,900원 번들부터 보이지 않게) */
  function el(id) { return global.document ? global.document.getElementById(id) : null; }
  /* game.js 의 토스트를 빌려 쓴다(iap.js 는 화면 상태를 갖지 않는다) */
  function toast(msg) {
    try { if (DS.game && DS.game.toast) { DS.game.toast(msg); return; } } catch (e) { /* 무시 */ }
    try { global.console && global.console.log('[iap] ' + msg); } catch (e2) { /* 무시 */ }
  }
  function num(n) { return String(Math.round(n || 0)).replace(/\B(?=(\d{3})+(?!\d))/g, ','); }
  function won(n) { return num(n) + WON; }
  function esc(s) {
    return String(s == null ? '' : s).replace(/[&<>"']/g, function (c) {
      return { '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c];
    });
  }
  /* v134 — i18n 한 줄(상점도 비서실과 같은 문구를 본다) */
  function tr(s, vars) {
    try { return (DS.I18N && DS.I18N.t) ? DS.I18N.t(s, vars) : s; } catch (e) { return s; }
  }
  /* v134 — 보유 스페셜 비서 누적 보너스(보유 N/11명 · 경기 수익 +2N% · 경기 EXP +2N%) */
  function secOwnInfo() {
    var arr = DS.SECRETARIES || [], tot = 0, n = 0, i;
    for (i = 0; i < arr.length; i++) {
      if (!arr[i] || arr[i].premium !== true) { continue; }
      tot += 1;
      if (owns(arr[i].id)) { n += 1; }
    }
    return { n: n, tot: tot, pct: Math.round(n * 200) / 100 };
  }
  function admin() {
    try { return !!(DS.game && DS.game.admin && DS.game.admin.on && DS.game.admin.on()); } catch (e) { return false; }
  }
  function visible() { return IAP_PUBLIC || admin(); }
  /* ═════════════ v208 — 결제 가드 ═════════════
     실제 스토어 브리지(Android WebView · Play TWA)가 붙었을 때만 결제를 시작한다.
     브리지가 없으면(일반 웹 브라우저) 안내 문구만 띄우고 상품 지급·해금은 0 — 공짜 구매 구멍을 막는다. */
  function payable() {
    var k = Bridge.kind();
    return k === 'webview' || k === 'twa';
  }
  function noticeStore() {
    toast(tr('스토어 앱(Google Play) 정식 결제 연동 중입니다'));
  }

  function build() {
    var root = el('m-iap');
    if (!root || root.getAttribute('data-built') === '1') { return root; }
    root.setAttribute('data-built', '1');
    root.innerHTML =
      '<div class="iap-panel" role="dialog" aria-label="구단 상점">' +
        '<div class="iap-head">' +
          '<span class="iap-crest">🛒</span>' +
          '<div class="iap-tt"><b>구단 상점</b><span>확정 상품만 판매합니다 · 확률형 뽑기 없음</span></div>' +
          '<span class="iap-gate">' + tr('정식 오픈') + '</span>' +
          '<div class="iap-head-r"><span class="iap-own" id="iap-own">보유 0</span>' +
          '<button type="button" class="iap-x" data-iap="close" aria-label="상점 닫기">✕</button></div>' +
        '</div>' +
        '<div class="iap-tabs" id="iap-tabs">' + TAB_ORDER.map(function (k) {
          return '<button type="button" class="iap-tab" data-iap="tab" data-tab="' + k + '">' + TAB_NAME[k] + '</button>';
        }).join('') + '</div>' +
        '<div class="iap-body" id="iap-body"></div>' +
        '<div class="iap-foot"><span id="iap-foot-tx">구매는 이 기기의 스토어 계정으로 이뤄집니다 · 되돌리기는 스토어 환불 정책을 따릅니다</span>' +
        '<button type="button" class="iap-restore" data-iap="restore">🔄 구매 복원</button></div>' +
        '<div class="iap-confirm" id="iap-confirm" aria-hidden="true"></div>' +
      '</div>';
    return root;
  }

  function open(tab, focusId) {
    if (!visible()) {
      toast(tr('상점을 열 수 없습니다'));
      return false;
    }
    build();
    var root = el('m-iap');
    if (!root) { return false; }
    UI.open = true;
    UI.tab = (TAB_ORDER.indexOf(tab) >= 0) ? tab : 'gold';
    UI.focus = focusId || null;
    root.classList.add('on');
    root.setAttribute('aria-hidden', 'false');
    if (global.document.body) { global.document.body.classList.add('iap-open'); }
    render();
    return true;
  }
  function close() {
    UI.open = false;
    UI.confirm = null;
    var root = el('m-iap');
    if (root) { root.classList.remove('on'); root.setAttribute('aria-hidden', 'true'); }
    if (global.document.body) { global.document.body.classList.remove('iap-open'); }
    return true;
  }

  function render() {
    var root = el('m-iap');
    if (!root) { return; }
    var own = root.querySelector('#iap-own');
    if (own) { own.textContent = tr('보유') + ' ' + ownedCount(); }
    var tabs = root.querySelectorAll('.iap-tab'), i;
    for (i = 0; i < tabs.length; i++) {
      tabs[i].classList.toggle('on', tabs[i].getAttribute('data-tab') === UI.tab);
    }
    var body = root.querySelector('#iap-body');
    if (body) {
      body.innerHTML = UI.tab === 'gold' ? goldTabHTML() : (UI.tab === 'sec' ? secTabHTML() : (UI.tab === 'pass' ? passTabHTML() :
        (UI.tab === 'skin' ? skinTabHTML() : clubTabHTML())));
      var f = UI.focus ? body.querySelector('[data-pid="' + UI.focus + '"]') : null;
      if (f) { f.classList.add('focus'); }
    }
    renderConfirm();
  }

  function stateBtn(p) {
    if (UI.busy === p.id) { return '<button type="button" class="ib-buy busy" disabled>결제 중…</button>'; }
    if (p.kind === 'gold') {
      /* 소모성 — 보유 개념이 없다. 눌 때마다 다시 산다. */
      return '<button type="button" class="ib-buy gold" data-iap="buy" data-id="' + p.id + '">' + won(p.price) + '</button>';
    }
    /* v175 — 첫 구매 입문 팩: 사고 나면 '보유 완료'로 바뀌고 다시 못 산다(계정당 1회) */
    if (p.kind === 'starter') {
      if (owns(p.id)) { return '<button type="button" class="ib-buy owned" disabled>보유 완료 ✓</button>'; }
      return '<button type="button" class="ib-buy starter" data-iap="buy" data-id="' + p.id + '">' + won(p.price) + '</button>';
    }
    /* v175 — 13명 전원 번들: 번들을 샀거나 13명을 이미 다 가졌으면 '보유 완료' */
    if (p.kind === 'bundle') {
      if (owns(p.id) || secAllOwned()) { return '<button type="button" class="ib-buy owned" disabled>보유 완료 ✓</button>'; }
      return '<button type="button" class="ib-buy bundle" data-iap="buy" data-id="' + p.id + '">' + won(p.price) + '</button>';
    }
    if (owns(p.id)) {
      if (p.kind === 'secretary') { return '<button type="button" class="ib-buy owned" data-iap="pick" data-id="' + p.id + '">보유 · 이 비서로</button>'; }
      if (p.kind === 'skin') { return '<button type="button" class="ib-buy owned" data-iap="skinpick" data-id="' + p.id + '">보유 · 장착</button>'; }
      /* v144 — 30일 감독 패스: 이용 중에는 남은 일수(D-N)를 단추에 바로 적는다 */
      if (p.kind === 'pass' && p.days) { return '<button type="button" class="ib-buy owned" disabled>이용 중 · D-' + passDaysLeft() + '</button>'; }
      return '<button type="button" class="ib-buy owned" disabled>보유 중 ✓</button>';
    }
    return '<button type="button" class="ib-buy" data-iap="buy" data-id="' + p.id + '">' + won(p.price) + '</button>';
  }

  /* v128 — 스킨 탭: 폭죽 4종 · 엠블럼 4종 단품 900원 통일(비소모성 · 영구) */
  function skinTabHTML() {
    var list = productsOf('skin'), i, p, h = '';
    h += '<div class="iap-note"><b>' + esc(tr('폭죽 · 엠블럼 스킨')) + '</b><br>' +
      esc(tr('골 연출과 구단 문장을 바꾸는 꾸밈 상품입니다. 단품 900원 통일 · 한 번 사면 영구 보유(새 게임·다른 슬롯에서도 그대로). 무료는 기본 폭죽과 클래식 엠블럼뿐 — 황금 불꽃도 900원 상품입니다. 이미 보유한 스킨은 그대로 쓸 수 있습니다.')) + '</div>';
    h += '<div class="iap-grid kskin">';
    for (i = 0; i < list.length; i++) {
      p = list[i];
      h += '<div class="ib-card kskin' + (owns(p.id) ? ' have' : '') + '" data-pid="' + p.id + '">' +
        '<div class="ib-pass-top"><span class="sk-chip ' + p.skinKind + '-' + p.skinKey + '"></span>' +
        '<div class="ib-tt"><b>' + esc(p.name) + '</b><span>' + esc(p.skinKind === 'emb' ? '엠블럼 스킨' : '골 폭죽') + '</span></div>' +
        (owns(p.id) ? '<span class="ib-ownpin">보유</span>' : '') + '</div>' +
        '<div class="ib-skin-desc">' + esc(p.sub.split(' · ').pop()) + '</div>' +
        '<div class="ib-row">' + stateBtn(p) + '<span class="ib-term">영구 · 1회 결제</span></div></div>';
    }
    h += '</div>';
    return h;
  }

  /* v131 — 금화 충전 탭: 4단계 소모성 상품. 지급은 즉시·현재 구단 */
  function goldTabHTML() {
    var list = productsOf('gold'), i, p, h = '';
    var sp = starterProduct();
    /* v175 — 첫 구매 입문 팩 (900원 · 계정당 1회) — 금화 탭 맨 위 */
    h += '<div class="iap-grid kbundle kstarter">' +
      '<div class="ib-card kpass starter' + (owns(sp.id) ? ' have' : '') + '" data-pid="' + sp.id + '">' +
      '<div class="ib-pass-top"><span class="ib-ico">' + sp.ico + '</span>' +
      '<div class="ib-tt"><b>' + esc(tr(sp.name)) + '</b><span>' + esc(tr(sp.sub)) + '</span></div>' +
      (owns(sp.id) ? '<span class="ib-ownpin">' + esc(tr('보유 완료')) + '</span>' : '<span class="ib-ownpin once">' + esc(tr('계정당 1회')) + '</span>') + '</div>' +
      '<ul class="ib-feats">' + sp.feats.map(function (f) { return '<li>' + esc(tr(f)) + '</li>'; }).join('') + '</ul>' +
      '<div class="ib-row">' + stateBtn(sp) + '<span class="ib-term">' + esc(tr(owns(sp.id) ? '구매 완료 · 재구매 불가' : '1회 결제 · 계정 귀속')) + '</span></div></div></div>';
    /* v208 — 긴 안내문은 문장 하나를 통째로 tr() 에 넘긴다(문장 중간 <b> 가 문장을 토막내
       6개 언어에서 로마자로 떨어지던 자리). 굵게 보이던 라벨은 줄머리로 뺐다. */
    h += '<div class="iap-note gold-note"><b>💰 ' + esc(tr('금화 충전')) + '</b><br>' +
      esc(tr('지금 열려 있는 구단에 바로 들어가는 소모성 상품입니다 — 반복 구매할 수 있습니다. 결제가 끝나면 지금 구단의 금화가 늘고 세이브에 저장됩니다. 세이브 슬롯을 바꾸면 그 구단의 금화만 오갑니다. 큰 단계일수록 1원당 금화가 많습니다.')) + '</div>';
    h += '<div class="iap-grid kgold">';
    for (i = 0; i < list.length; i++) {
      p = list[i];
      if (p.kind !== 'gold') { continue; }
      var per = Math.round(p.gold / p.price * 1000) / 1000;
      h += '<div class="ib-card kgold' + (i === 2 ? ' pick' : '') + '" data-pid="' + p.id + '">' +
        '<div class="ib-gold-top"><span class="ib-gold-ico">' + p.ico + '</span>' +
        '<div class="ib-tt"><b>' + num(p.gold) + ' 금화</b><span>' + esc(p.tag) + ' · ' + won(p.price) + '</span></div></div>' +
        '<div class="ib-gold-bar"><i style="width:' + Math.round(p.gold / GOLD_PACKS[GOLD_PACKS.length - 1].gold * 100) + '%"></i></div>' +
        '<div class="ib-gold-per">' + esc(tr('1원당')) + ' <b>' + per.toFixed(2) + '</b> ' + esc(tr('금화')) + '</div>' +
        '<div class="ib-row">' + stateBtn(p) + '<span class="ib-term">' + esc(tr('소모성')) + ' · ' + esc(tr('반복 구매')) + '</span></div></div>';
    }
    h += '</div>';
    h += '<div class="iap-note">' + esc(tr('현재 보유 금화')) + ' <b>' + num(goldNow()) + '</b> — ' + esc(tr('충전하면 이 구단에 더해집니다.')) + '</div>';
    return h;
  }
  function goldNow() {
    try { if (DS.game && DS.game.iap && DS.game.iap.goldNow) { return DS.game.iap.goldNow(); } } catch (e) { /* 무시 */ }
    return 0;
  }

  function secTabHTML() {
    var list = productsOf('sec'), i, p, h = '';
    var b = bundleProduct(), own = secOwnInfo();
    h += '<div class="iap-note"><b>' + esc(tr('스페셜 비서 13명')) + '</b><br>' +
      esc(tr('비서실 잠금 슬롯과 그대로 연결됩니다. 사면 그 자리에서 해금되고, 보고·브리핑 대사와 일러스트가 바뀝니다. 누구나 경기 수익 +5%가 늘 켜지고 저마다 개성 효과 1줄이 붙습니다(포메이션 조건 없음). 인당 2,200원 · 13명 번들 19,900원 · 기본 비서(강준호)는 무료입니다.')) + '</div>';
    /* v175 — 13명 전원 번들 카드(비서 탭 맨 위) */    h += '<div class="iap-grid kbundle">' +
      '<div class="ib-card kpass bundle' + (owns(b.id) || secAllOwned() ? ' have' : '') + '" data-pid="' + b.id + '">' +
      '<div class="ib-pass-top"><span class="ib-ico">' + b.ico + '</span>' +
      '<div class="ib-tt"><b>' + esc(tr(b.name)) + '</b><span>' + esc(tr(b.sub)) + '</span></div>' +
      (owns(b.id) || secAllOwned() ? '<span class="ib-ownpin">' + esc(tr('보유 완료')) + '</span>' : '<span class="ib-ownpin sale">-30%</span>') + '</div>' +
      '<ul class="ib-feats">' + b.feats.map(function (f) { return '<li>' + esc(tr(f)) + '</li>'; }).join('') + '</ul>' +
      '<div class="ib-row">' + stateBtn(b) + '<span class="ib-term">1회 결제 · 계정 귀속</span></div></div></div>';
    /* v134 — 보유 누적 보너스 안내(비서실 시트와 같은 문구·같은 실효과) */
    h += '<div class="iap-note sec-own-note" data-sec-own="' + own.n + '"><b>' + tr('보유 누적 보너스') + '</b> — ' +
      tr('{n}/{m}명 · 경기 수익 +{a}% · 경기 EXP +{b}%', { n: own.n, m: own.tot, a: own.pct, b: own.pct }) +
      '<br><span class="tiny muted">' +
      tr('스페셜 비서를 한 명 보유할 때마다 경기 수익 +2% · 경기 EXP +2%가 누적됩니다 — 장착한 비서의 효과와 별개로 항상 적용') + '</span></div>';
    h += '<div class="iap-grid ksec">';
    for (i = 0; i < list.length; i++) {
      p = list[i];
      if (p.kind !== 'secretary') { continue; }
      h += '<div class="ib-card ksec' + (owns(p.id) ? ' have' : '') + '" data-pid="' + p.id + '">' +
        '<div class="ib-face" style="background-image:url(\'' + p.art + '?v=94&b=97\')"></div>' +
        '<div class="ib-tt"><b>' + esc(p.name.split(' · ')[0]) + '</b><span>' + esc(p.name.split(' · ')[1] || '스페셜 비서') + '</span></div>' +
        '<div class="ib-buffs">' +
        (p.buffs || []).map(function (t, k) {
          return '<span class="ib-bf ' + (k === 0 ? 'cm' : 'ow') + '">' + esc(t) + '</span>';
        }).join('') +
        '</div>' +
        stateBtn(p) + '</div>';
    }
    h += '</div>';
    return h;
  }

  /* v138 — 성향 변경권 카드: 가격·보유 장수·[사용하기] */
  function ticketCardsHTML() {
    var list = ticketList(), i, p, n, h = '';
    if (!list.length) { return ''; }
    h += '<div class="iap-note tk-note"><b>🎭 성향 변경권</b> — ' +
      tr('1군 선수 1명의 성향을 7종 중 원하는 것으로 바꿉니다. 한 장 쓰면 바로 세이브에 저장되고, 팀컬러 시너지·7각 상성도 함께 바뀝니다.') + '</div>';
    h += '<div class="iap-grid kpass kticket">';
    for (i = 0; i < list.length; i++) {
      p = list[i]; n = ticketCount(p.tk);
      h += '<div class="ib-card kpass tk' + (n > 0 ? ' have' : '') + '" data-pid="' + p.id + '">' +
        '<div class="ib-pass-top"><span class="ib-ico">' + p.ico + '</span><div class="ib-tt"><b>' + esc(tr(p.name)) + '</b><span>' + esc(tr(p.sub)) + '</span></div>' +
        '<span class="ib-ownpin tk">' + esc(tr('보유 {n}장', { n: n })) + '</span></div>' +
        '<ul class="ib-feats">' + p.feats.map(function (f) { return '<li>' + esc(tr(f)) + '</li>'; }).join('') + '</ul>' +
        '<div class="ib-row">' +
        '<button type="button" class="ib-buy' + (UI.busy === p.id ? ' busy' : '') + '" data-iap="buy" data-id="' + p.id + '"' + (UI.busy === p.id ? ' disabled' : '') + '>' + (UI.busy === p.id ? esc(tr('결제 중…')) : won(p.price)) + '</button>' +
        '<button type="button" class="ib-mini" data-iap="tkuse" data-k="' + p.tk + '"' + (n > 0 ? '' : ' disabled') + '>' + esc(tr('사용하기')) + '</button></div></div>';
    }
    h += '</div>';
    return h;
  }

  function passTabHTML() {
    var list = productsOf('pass'), i, p, h = '', act, left, exp;
    /* v138 — 성향 변경권(소모성 · 장수) — 패스 탭 맨 위에 둔다 */
    h += ticketCardsHTML();
    h += '<div class="iap-grid kpass">';
    for (i = 0; i < list.length; i++) {
      p = list[i];
      /* v140b — 성향 변경권(kind 'ticket')은 위 전용 카드에서만 그린다.
         v144 — 예전 영구 패스 3종(hidden)은 상점에 그리지 않는다(이미 산 세이브만 인정). */
      if (p.kind === 'ticket' || p.tk || p.hidden) { continue; }
      act = owns(p.id); left = passDaysLeft(); exp = passExpired();
      h += '<div class="ib-card kpass v144pass' + (act ? ' have' : '') + '" data-pid="' + p.id + '">' +
        '<div class="ib-pass-top"><span class="ib-ico">' + p.ico + '</span><div class="ib-tt"><b>' + esc(p.name) + '</b><span>' + esc(p.sub) + '</span></div>' +
        (act ? '<span class="ib-ownpin v144dday">D-' + left + '</span>' : (exp ? '<span class="ib-ownpin v144exp">만료</span>' : '')) + '</div>' +
        '<ul class="ib-feats">' + p.feats.map(function (f) { return '<li>' + esc(f) + '</li>'; }).join('') + '</ul>' +
        '<div class="ib-row">' + stateBtn(p) + '<span class="ib-term">30일 기간제 · 자동 갱신 없음</span></div>' +
        (act ? '<div class="tiny v144pass-note">남은 기간 <b>D-' + left + '</b> · ' + dayText(passUntil()) + ' 까지 — 끝나면 자동으로 잠기고, 같은 상품을 다시 살 수 있습니다.</div>' :
          (exp ? '<div class="tiny v144pass-note">지난번 패스가 끝났습니다 — 다시 구매하면 오늘부터 30일입니다.</div>' :
            '<div class="tiny v144pass-note">' + esc(tr('결제일부터 30일 · 자동 갱신 없음 · 끝나면 잠금이 그대로 풀립니다.')) + '</div>')) +
        '</div>';
    }
    h += '</div>';
    h += '<div class="iap-note">' + esc(tr('30일 감독 패스의 [⏭ 빠른 진행]은 실제 경기 엔진으로 90분을 끝까지 진행합니다. 골·평점·폼·결과서·승점이 정상 경기와 똑같이 남습니다. 무과금이면 광고 1회로 스킵권 3장(하루 3회 · 최대 9경기)을 받아 같은 [⏭ 빠른 진행]을 씁니다.')) + '</div>';
    return h;
  }

  function clubTabHTML() {
    var once = ONCE[0], i, h = '', rows = '', meta;
    h += '<div class="iap-grid kclub">';
    h += '<div class="ib-card kpass' + (owns(once.id) ? ' have' : '') + '" data-pid="' + once.id + '">' +
      '<div class="ib-pass-top"><span class="ib-ico">' + once.ico + '</span><div class="ib-tt"><b>' + esc(once.name) + '</b><span>' + esc(once.sub) + '</span></div>' +
      (owns(once.id) ? '<span class="ib-ownpin">보유</span>' : '') + '</div>' +
      '<ul class="ib-feats">' + once.feats.map(function (f) { return '<li>' + esc(f) + '</li>'; }).join('') + '</ul>' +
      '<div class="ib-row">' + stateBtn(once) + '<span class="ib-term">1회 결제 · 계정 귀속</span></div></div>';

    h += '<div class="ib-card slots"><div class="ib-pass-top"><span class="ib-ico">💾</span>' +
      '<div class="ib-tt"><b>' + esc(tr('세이브 슬롯')) + '</b><span>' + esc(tr('1번 무료')) + ' · ' + esc(tr('2~5번 1,900원 / 슬롯')) + '</span></div></div>';
    for (i = 1; i <= 5; i++) {
      meta = slotMeta(i);
      rows += '<div class="ib-slot' + (meta.cur ? ' cur' : '') + (ownsSlot(i) ? '' : ' lock') + '">' +
        '<span class="ib-slot-n">' + i + '</span>' +
        '<span class="ib-slot-tx">' + (meta.locked ? esc(tr('잠김')) + ' · ' + esc(tr('상점에서 개방')) :
          (meta.empty ? '비어 있음' : esc(meta.club) + ' · 시즌 ' + meta.season + ' · ' + num(meta.money) + '원 · ' + meta.round + 'R')) + '</span>' +
        (meta.locked ?
          '<button type="button" class="ib-mini buy" data-iap="buy" data-id="slot_' + i + '">' + won(1900) + '</button>' :
          '<button type="button" class="ib-mini" data-iap="slot-save" data-n="' + i + '"' + (meta.cur ? ' title="' + esc(tr('지금 플레이 중인 세이브')) + '"' : '') + '>' + esc(tr('저장')) + '</button>' +
          (meta.cur || meta.empty ? '' : '<button type="button" class="ib-mini" data-iap="slot-load" data-n="' + i + '">' + esc(tr('불러오기')) + '</button>')) +
        '</div>';
    }
    rows += '<div class="ib-slot-note">' + esc(tr('불러오면 그 슬롯의 구단으로 바로 이동합니다 — 지금 진행은 지금 슬롯에 그대로 남습니다')) + '</div>';
    h += rows + '</div></div>';
    return h;
  }

  function slotMeta(n) {
    try {
      if (DS.game && DS.game.iap && DS.game.iap.slotMeta) { return DS.game.iap.slotMeta(n); }
    } catch (e) { /* 아래 기본값 */ }
    return { n: n, locked: !ownsSlot(n), empty: n !== 1, cur: n === 1 };
  }
  function renderConfirm() {
    var c = el('iap-confirm');
    if (!c) { return; }
    if (!UI.confirm) { c.classList.remove('on'); c.setAttribute('aria-hidden', 'true'); c.innerHTML = ''; return; }
    var p = productOf(UI.confirm.id);
    if (!p) { UI.confirm = null; return renderConfirm(); }
    c.classList.add('on');
    c.setAttribute('aria-hidden', 'false');
    c.innerHTML =
      '<div class="ic-box"><div class="ic-top"><b>' + esc(p.name) + '</b><span>' + won(p.price) + '</span></div>' +
      '<div class="ic-mid"><div class="ic-art">' + (p.art ? '<i style="background-image:url(\'' + p.art + '?v=94&b=97\')"></i>' : '<b>' + p.ico + '</b>') + '</div>' +
      '<div class="ic-tx"><span>' + esc(p.sub || '') + '</span>' +
      (p.kind === 'gold' ? '<em class="ic-gold">' + esc(GOLD_NOTE) + '</em>' : '') +
      /* v175 — 입문 팩·번들 결제 확인: 구성과 1회 조건을 분명히 */
      (p.kind === 'starter' ? '<em class="ic-gold">금화 ' + num(p.gold) + ' + 드링크 ' + p.drinks + '장이 지금 열려 있는 구단에 바로 들어갑니다 · 계정당 1회</em>' : '') +
      (p.kind === 'bundle' ? '<div class="ic-names">' + esc((p.names || []).join(' · ')) + '</div>' : '') +
      /* v144 — 30일 기간제는 결제 확인 시트에도 기간·자동 갱신 없음·만료일을 적는다 */
      (p.kind === 'pass' && p.days ? '<em class="ic-term">' + esc(tr('30일 기간제 · 자동 갱신 없음')) + '</em>' +
        '<div class="ic-days">' + esc(tr('결제일부터 30일')) + ' · ' + esc(tr('만료 예정')) + ' <b>' + dayText(Date.now() + p.days * 86400000) +
        '</b> — ' + esc(tr('끝나면 자동으로 잠기고 다시 구매할 수 있습니다.')) + '</div>' : '') +
      ((p.buffs && p.buffs.length) ? '<div class="ic-buffs">' +
        p.buffs.map(function (t) { return '<span>' + esc(t) + '</span>'; }).join('') + '</div>' : '') +
      '<em class="ic-test real">' + esc(tr(Bridge.label())) + ' · ' + esc(tr('실제 결제가 진행됩니다')) + '</em>' + '</div></div>' +
      '<div class="ic-foot"><button type="button" class="ic-no" data-iap="ccancel">취소</button>' +
      '<button type="button" class="ic-yes" data-iap="cyes" data-id="' + p.id + '">' + won(p.price) + ' 결제</button></div></div>';
  }

  function askBuy(id) {
    if (!visible()) { return false; }
    if (!payable()) { noticeStore(); return false; }   /* v208 — 브리지 없으면 결제 자체를 시작하지 않는다 */
    var prod = productOf(id);
    if (prod && prod.kind === 'gold') {
      /* 소모성 — 보유 검사를 건너뛴다 */
      UI.confirm = { id: id };
      renderConfirm();
      return true;
    }
    if (owns(id) || (prod && prod.kind === 'bundle' && secAllOwned())) { toast('이미 보유한 상품입니다'); return false; }
    UI.confirm = { id: id };
    renderConfirm();
    return true;
  }

  function doBuy(id) {
    /* v208 — 이중 가드: 확인 시트를 거치지 않고 직접 불려도 브리지가 없으면 지급 0 */
    if (!payable()) { UI.confirm = null; renderConfirm(); noticeStore(); return false; }
    var p = productOf(id);
    if (!p) { return false; }
    UI.confirm = null;
    renderConfirm();
    UI.busy = id;
    render();
    Bridge.purchase(id, function (r) {
      UI.busy = null;
      if (!r || !r.ok) {
        render();
        if (r && r.cancel) { toast('결제를 취소했습니다'); }
        else if (r && r.error === 'no_bridge') { noticeStore(); }   /* v208 — 브리지 없음: 안내만 */
        else if (r && r.error === 'twa_confirm_needed') { toast('Play 결제 시트에서 결제를 마친 뒤 [구매 복원]을 눌러 주세요'); }
        /* v219 — TWA 결제 실패를 유저 말로 */
        else if (r && r.error === 'play_billing_unavailable') { toast('Play 스토어 결제를 시작할 수 없습니다 · Play 스토어 앱과 계정을 확인해 주세요'); }
        else if (r && r.error === 'no_token') { toast('결제 정보를 받지 못했습니다 · 잠시 뒤 [구매 복원]을 눌러 주세요'); }
        else if (r && r.error === 'sku_mismatch') { toast('결제한 상품 정보가 맞지 않습니다 · [구매 복원]으로 확인해 주세요'); }
        else { toast('결제를 마치지 못했습니다 · ' + ((r && r.error) || '알 수 없는 오류')); }
        return;
      }
      var g = grant(id, Bridge.kind(), r.token);
      render();
      if (g.ok && Bridge.kind() === 'twa' && r.token && twaConsumable(id)) {
        /* v219 — TWA 소모성(금화·성향 변경권)·30일 패스는 지급 뒤 Play 에서 소비해야 다시 살 수 있다.
           실패해도 지급은 이미 끝났고, 같은 토큰은 [구매 복원] 이 다시 찾아 consume 한다. */
        twaConsume(r.token, function (okC, errC) {
          global.__DS_IAP_CONSUME_LAST = okC ? 'ok' : String(errC || 'fail');
          if (!okC) { toast('결제는 완료됐지만 상품 마무리가 늦어지고 있습니다 · 잠시 뒤 [구매 복원]을 눌러 주세요'); }
        });
      }
      if (g.ok) {
        if (p.kind === 'gold') {
          toast('✅ 금화 ' + num(g.gold) + ' 충전 완료' + (g.money != null ? ' — 보유 ' + num(g.money) : ''));
        } else if (p.kind === 'starter') {
          toast('✅ 입문 팩 — 금화 ' + num(g.gold) + ' + 드링크 ' + g.drinks + '장' + (g.money != null ? ' · 보유 금화 ' + num(g.money) : ''));
        } else if (p.kind === 'bundle') {
          toast('✅ 비서 13명 번들 — ' + (g.added || 0) + '명 해금 (총 ' + (g.total || 13) + '명 보유)');
        } else if (p.kind === 'ticket') {
          toast('✅ ' + p.name + ' ' + (g.count != null ? g.count : 1) + '장 보유 — [사용하기]로 선수를 고르세요');
        } else if (p.kind === 'pass' && p.days) {
          toast('✅ 30일 감독 패스 시작 — D-' + passDaysLeft() + ' · 무제한 빠른 진행 · ×4 배속 · 광고 제거 · 프리셋 3칸');
        } else {
          toast('✅ ' + p.name + ' 해금 완료');
        }
      } else if (p.kind === 'gold') {
        toast('금화 충전에 실패했습니다 · ' + ((g && g.error) || '알 수 없는 오류'));
      } else if (p.kind === 'starter' || p.kind === 'bundle') {
        toast('상품 지급을 마치지 못했습니다 · ' + ((g && g.error) || '알 수 없는 오류'));
      } else { toast('이미 보유한 상품입니다'); }    });
    return true;
  }

  function restore() {
    if (!visible()) { return false; }
    if (!payable()) { noticeStore(); return false; }   /* v208 — 브리지 없으면 복원도 스토어 앱에서만 */
    Bridge.restore(function (r) {
      if (!r || !r.ok) {
        if (r && r.error === 'play_billing_unavailable') { toast('구매 복원을 할 수 없습니다 · Play 스토어 앱과 계정을 확인해 주세요'); return; }
        toast('구매 복원에 실패했습니다 · ' + ((r && r.error) || '')); return;
      }
      var list = r.list || [], i, id, tok, pd0, n = 0, miss = 0, consumeList = [];
      var isTwa = (Bridge.kind() === 'twa');
      for (i = 0; i < list.length; i++) {
        id = list[i] && (list[i].sku || list[i].id || list[i].itemId);
        tok = (list[i] && list[i].token) || '';
        if (!id || !productOf(id)) { miss += 1; continue; }
        pd0 = productOf(id);
        /* v219 — TWA 에 아직 남아 있는 소모성(금화·성향 변경권)·기간제 패스(30일) 구매 = 결제는 됐는데
           지급/소비(consume)를 마치지 못한 건. 같은 토큰을 이미 지급했으면 다시 주지 않고 consume 만 한다. */
        if (isTwa && twaConsumable(id)) {
          if (tok && !tokenSeen(tok) && grant(id, 'twa_restore', tok).ok) { n += 1; }
          if (tok) { consumeList.push(tok); }
          continue;
        }
        /* v131 — 소모성(금화 충전·성향 변경권)은 스토어 구매 복원 대상이 아니다(다시 지급하면 두 배) */
        if (pd0 && (pd0.kind === 'gold' || pd0.kind === 'ticket')) { continue; }
        if (owns(id)) { continue; }
        if (grant(id, 'restore', tok).ok) { n += 1; }
      }
      render();
      if (!n) { toast(list.length ? '이미 모두 복원되어 있습니다' : '복원할 구매가 없습니다'); }
      else { toast('구매 복원 — ' + n + '개 상품을 다시 열었습니다'); }
      for (i = 0; i < consumeList.length; i++) {
        twaConsume(consumeList[i], function (okC, errC) { global.__DS_IAP_CONSUME_LAST = okC ? 'ok' : String(errC || 'fail'); });
      }
      if (miss) { global.__DS_IAP_RESTORE_MISS = miss; }
    });
    return true;
  }

  /* ═════════════════════════ 6. 클릭 처리 (data-iap — game.js 의 data-act 와 겹치지 않는다) ═════════════════════════ */
  function onIapClick(ev) {
    var t = ev.target, a = null;
    while (t && t !== global.document && !(t.getAttribute && t.getAttribute('data-iap'))) { t = t.parentNode; }
    if (!t || !t.getAttribute) { return; }
    a = t.getAttribute('data-iap');
    if (!a) { return; }
    ev.preventDefault();
    ev.stopPropagation();
    if (a === 'close') { return close(); }
    if (a === 'tab') { UI.tab = t.getAttribute('data-tab') || 'gold'; UI.focus = null; return render(); }
    if (a === 'buy') { return askBuy(t.getAttribute('data-id')); }
    if (a === 'ccancel') { UI.confirm = null; return renderConfirm(); }
    if (a === 'cyes') { return doBuy(t.getAttribute('data-id')); }
    if (a === 'restore') { return restore(); }
    if (a === 'pick') {
      var pid = t.getAttribute('data-id');
      try { if (DS.game && DS.game.iap && DS.game.iap.pickSecretary) { DS.game.iap.pickSecretary(pid); } } catch (e) { /* 무시 */ }
      return;
    }
    if (a === 'skinpick') {
      var sid = t.getAttribute('data-id');
      try { if (DS.game && DS.game.iap && DS.game.iap.pickSkin) { DS.game.iap.pickSkin(sid); } } catch (e) { /* 무시 */ }
      return;
    }
    /* v138 — 성향 변경권 사용: 살포를 닫고 game.js 의 선수·성향 고르기 시트를 연다 */
    if (a === 'tkuse') {
      var tkk = t.getAttribute('data-k') || 'personality';
      if (ticketCount(tkk) <= 0) { toast('사용할 성향 변경권이 없습니다'); return render(); }
      close();
      try { if (DS.game && DS.game.iap && DS.game.iap.ticketOpen) { DS.game.iap.ticketOpen(tkk); } } catch (e) { /* 무시 */ }
      return;
    }
    if (a === 'slot-save' || a === 'slot-load') {
      var n = parseInt(t.getAttribute('data-n'), 10) || 1;
      if (a === 'slot-save') {
        var r1 = DS.game.iap.slotSave(n);
        if (r1 && r1.ok) { toast('세이브 슬롯 ' + n + '번에 저장했습니다'); render(); }
        else { toast('저장하지 못했습니다 · ' + ((r1 && r1.error) || '')); }
      } else {
        if (!global.confirm('세이브 슬롯 ' + n + '번을 불러올까요? 지금 진행은 지금 슬롯에 그대로 남습니다.')) { return; }
        var r2 = DS.game.iap.slotLoad(n);
        if (r2 && !r2.ok) { toast('불러오지 못했습니다 · ' + (r2.error || '')); }
      }
      return;
    }
    if (a === 'ad-skip') { return adClose(true); }
    /* v98 — 보상형 광고: 닫기(미지급) / 5초 뒤 보상 받기 · v102b 시청 확인 광고(ad-apply) */
    if (a === 'rw-close') { return rewardGrant(RW.kind, false); }
    if (a === 'rw-claim' || a === 'ad-apply') {
      if (RW.left > 0) { return; }
      var rwOut = rewardGrant(RW.kind, true);
      if (RW.cb) { RW.cb(rwOut); RW.cb = null; }
      return;
    }
    if (a === 'ad-buy') {
      /* 광고 화면에서 바로 30일 감독 패스를 산다 — 광고를 닫고 상점의 그 상품으로 */
      adClose(false);
      open('pass', t.getAttribute('data-id') || 'pass_30d');
      return askBuy(t.getAttribute('data-id') || 'pass_30d');
    }
  }

  /* v250 (감사 M1) — 안드로이드 뒤로가기(popstate)가 game.js 가드에서 여기로 넘긴다.
     위에 떠 있는 순서대로 하나만 닫고 true. 전면 광고는 건너뛰기 가능해진 뒤에만 닫힌다
     (뒤로가기로 광고를 공짜로 건너뛰지 못하게 — 그전에는 소비만 한다). */
  function backClose() {
    if (RW.open) { rewardGrant(RW.kind, false); return true; }
    if (AD.open) { if (AD.left <= 0) { adClose(true); } return true; }
    if (UI.open) {
      if (UI.confirm) { UI.confirm = null; renderConfirm(); }
      else { close(); }
      return true;
    }
    return false;
  }

  /* 키보드 Esc 로 닫기 — 상점·광고 모두 */
  function onKey(ev) {
    if (ev.key !== 'Escape') { return; }
    if (AD.open && AD.left <= 0) { adClose(true); return; }
    if (UI.open) { if (UI.confirm) { UI.confirm = null; renderConfirm(); } else { close(); } }
  }

  function bootIap() {
    build();
    buildAd();
    if (global.document && !global.document.__dsIapHooked) {
      global.document.__dsIapHooked = true;
      global.document.addEventListener('click', onIapClick, true);
      global.document.addEventListener('keydown', onKey);
    }
    /* game.js 가 준비됐으면 이미 산 상품을 세이브에 반영한다(비서 해금·지원금) */
    try { if (DS.game && DS.game.iap && DS.game.iap.apply) { DS.game.iap.apply(null); } } catch (e) { /* 무시 */ }
    try { if (adFree()) { bridgeAdsRemoved(); } } catch (e2) { /* 무시 */ }
  }

  /* ═════════════════════════ 7. 바깥에 내놓는 API (game.js · QA 하네스) ═════════════════════════ */
  DS.IAP = {
    PUBLIC: IAP_PUBLIC,
    TEST: IAP_TEST,
    PUBLIC_NO_BRIDGE: true,       /* v208 — 브리지 없는 웹에서는 유료 지급 0(검수용 표식) */
    payable: payable,
    KEY: KEY,
    TAB_NAME: TAB_NAME,
    products: allProducts,
    productsOf: productsOf,
    productOf: productOf,
    priceOf: function (id) { var p = productOf(id); return p ? p.price : 0; },
    /* v175 — 스페셜 비서 단품 통일 가격 · 첫 구매 입문 팩 · 13명 전원 번들 */
    secPrice: SEC_PRICE,
    starter: function () { return starterProduct(); },
    bundle: function () { return bundleProduct(); },
    secAllOwned: secAllOwned,
    /* v175 — Play Console 상품 등록표(상품 id · 종류 · 가격 · 이름). Play 상품 ID = 앱 상품 id 그대로.
       표는 docs/PLAY_IAP_SKUS.md 와 같은 내용을 코드에서도 읽을 수 있게 둔 것이다. */
    skuTable: function () {
      var list = allProducts(), out = [], i, p, t;
      for (i = 0; i < list.length; i++) {
        p = list[i];
        if (p.hidden) { continue; }
        /* v219 — pass_30d 는 구독이 아니라 일회성 인앱 상품(30일 뒤 만료, TWA 에서 consume 후 재구매).
           Play Console 에 구독 상품으로 등록하면 BillingClient(INAPP 전용) 가 보지 못한다. */
        t = p.kind === 'gold' ? 'consumable' : (p.kind === 'ticket' ? 'consumable' : (p.kind === 'starter' ? 'non_consumable_once' : (p.kind === 'pass' && p.days ? 'consumable_30d' : 'non_consumable')));
        out.push({ sku: p.id, kind: p.kind, type: t, price: p.price, name: p.name });
      }
      return out;
    },
    goldPacks: function () { return GOLD_PACKS.map(function (g) { return { id: g.id, price: g.price, gold: g.gold, tag: g.tag }; }); },
    goldPackOf: goldPackOf,
    goldNote: function () { return GOLD_NOTE; },
    owns: owns,
    ownedCount: ownedCount,
    ownsSlot: ownsSlot,
    visible: visible,
    admin: admin,
    open: open,
    close: close,
    backClose: backClose,
    isOpen: function () { return UI.open; },
    render: render,
    grant: grant,
    revoke: revoke,
    reset: resetAll,
    restore: restore,
    askBuy: askBuy,
    buy: doBuy,
    bridge: Bridge,
    /* v219 — TWA(Play Billing) 소모성 SKU 목록(검수·Console 등록 대조용) */
    twaConsumables: twaConsumeSkus,
    /* 광고 제어 — game.js 가 리그 경기 시작 때 부른다 */
    adDue: adDue,
    adShow: adShow,
    adClose: adClose,
    /* v138 — 성향 변경권(소모성 이용권) */
    ticketList: ticketList,
    ticketCount: ticketCount,
    ticketAdd: ticketAdd,
    ticketUse: ticketUse,
    /* v98 — 보상형 광고(하루 3회 · 금화/컨디션) */
    rewardDefs: function () { return REWARD_DEFS; },
    rewardLeft: rewardLeft,
    rewardUsed: rewardUsed,
    rewardShow: rewardShow,
    rewardGrant: rewardGrant,
    rewardState: function () {
      var r = rwState();
      return { day: r.day, today: todayKey(), gold: r.gold || 0, cond: r.cond || 0, scout: r.scout || 0, skip: r.skip || 0,
        leftGold: rewardLeft('gold'), leftCond: rewardLeft('cond'), leftScout: rewardLeft('scout'), leftSkip: rewardLeft('skip'), open: RW.open, left: RW.left };
    },
    rewardClose: rewardClose,
    /* v102b — 시청 확인 광고(창단식 감독·선수 리롤) — 보상 카운터 없음 */
    adWatch: adWatch,
    adBridge: adBridge, adTestAllowed: adTestAllowed,
    adState: function () { return { open: AD.open, left: AD.left, n: store().ad.n, shown: store().ad.shown, adEvery: AD_EVERY, owned: adFree() }; },
    /* 편의 기능 — game.js 가 판정한다(kind 화이트리스트) */
    quickOK: function (kind) {
      if (!skipUnlimited()) { return false; }
      return kind === 'smatch' || kind === 'challenge' || kind === 'tower' || kind === 'hof' || kind === 'farewell';
    },
    presetSlots: function () { return presetsOn() ? 3 : 1; },
    /* v144 — 30일 감독 패스 혜택 4종 (예전 영구 패스도 같은 혜택으로 인정) */
    pass: {
      active: passActive, unlimitedSkip: skipUnlimited, speed4: speed4On, adFree: adFree, presets: presetsOn,
      daysLeft: passDaysLeft, until: passUntil, expired: passExpired,
      days: PASS_DAYS, price: 3900, id: 'pass_30d',
      left: function () { return rewardLeft('skip'); }, leftOf: rewardLeft
    },
    state: function () {
      return {
        visible: visible(), admin: admin(), public: IAP_PUBLIC, bridge: Bridge.kind(), payable: payable(),
        owns: Object.keys(store().owns), owned: ownedCount(),
        ad: store().ad, presetSlots: presetsOn() ? 3 : 1,
        pass: { active: passActive(), daysLeft: passDaysLeft(), until: passUntil(), expired: passExpired(),
                unlimitedSkip: skipUnlimited(), speed4: speed4On(), adFree: adFree() },
        skipAdsLeft: rewardLeft('skip'),
        open: UI.open, tab: UI.tab, busy: UI.busy, confirm: UI.confirm && UI.confirm.id
      };
    }
  };

  if (global.document) {
    if (global.document.readyState === 'loading') {
      global.document.addEventListener('DOMContentLoaded', bootIap);
    } else { bootIap(); }
  }

})(window);
