/*! 꼬마일레븐 FC v107 — 감독별 특화 스킬트리 · 선수 성향 시너지 · 국가대표팀 월드컵 · AI 동반 성장 ·
    구장 프레스티지/전지훈련 골드 싱크 · 스페셜 비서 11명 상시 버프 2줄 · 골 폭죽/엠블럼 스킨 · 유저 대전 광장.

    이 파일은 '데이터 + 순수 계산 + 서버 클라이언트'만 담는다. 화면(HTML)과 게임 상태 저장은 game.js 가 맡고,
    경기 중 적용은 match.js 가 cfg.v107 을 읽어 처리한다. 로드 순서: data.js → pvp.js → v107.js → match.js → game.js.
    (v107.js 는 DS.LOCKER·DS.LOCK_FX 를 확장하므로 match.js 보다 먼저 로드되어야 한다) */
(function (global) {
  'use strict';

  var DS = global.DS || (global.DS = {});
  var V = {};
  DS.V107 = V;
  V.version = 'v107';

  /* ═══════════════════════════════════════════════════════════════
     ⓪ 저장 상태 · 마이그레이션
     ═══════════════════════════════════════════════════════════════ */
  function num(v, d) { return (typeof v === 'number' && isFinite(v)) ? v : d; }
  V.ensure = function (st) {
    if (!st) { return null; }
    var s = st.v107;
    if (!s || typeof s !== 'object') { s = st.v107 = {}; }
    if (typeof s.season !== 'number') { s.season = 0; }
    if (!s.mp || typeof s.mp !== 'object') { s.mp = { season: 0, earned: 0, total: 0 }; }
    if (typeof s.mp.season !== 'number') { s.mp.season = 0; }
    if (typeof s.mp.earned !== 'number') { s.mp.earned = 0; }
    if (typeof s.mp.total !== 'number') { s.mp.total = 0; }
    if (!s.syn || typeof s.syn !== 'object') { s.syn = {}; }
    if (!s.fire || typeof s.fire !== 'object') { s.fire = {}; }
    if (!s.fire.owned || typeof s.fire.owned.length !== 'number') { s.fire.owned = []; }
    if (s.fire.owned.indexOf('basic') < 0) { s.fire.owned.unshift('basic'); }
    if (typeof s.fire.on !== 'string' || !s.fire.on) { s.fire.on = 'basic'; }
    /* v207 — 황금 불꽃 1시즌 체험권(GOLDFIRE1). { key:'gold', season:N } — 그 시즌에만 유효 */
    if (s.fire.pass && (typeof s.fire.pass !== 'object' || !s.fire.pass.key)) { s.fire.pass = null; }
    if (!s.emb || typeof s.emb !== 'object') { s.emb = {}; }
    if (!s.emb.owned || typeof s.emb.owned.length !== 'number') { s.emb.owned = []; }
    if (s.emb.owned.indexOf('classic') < 0) { s.emb.owned.unshift('classic'); }
    if (typeof s.emb.on !== 'string' || !s.emb.on) { s.emb.on = 'classic'; }
    if (typeof s.prestige !== 'number') { s.prestige = 0; }
    if (!s.camp || typeof s.camp !== 'object') { s.camp = { season: 0, count: 0 }; }
    if (!s.wc || typeof s.wc !== 'object') { s.wc = { offeredSeason: 0, runs: 0, state: null, trophies: 0 }; }
    if (typeof s.wc.trophies !== 'number') { s.wc.trophies = 0; }
    if (!s.ai || typeof s.ai !== 'object') { s.ai = { bonus: 0, hist: [] }; }
    if (typeof s.ai.bonus !== 'number') { s.ai.bonus = 0; }
    if (!s.ai.hist || typeof s.ai.hist.length !== 'number') { s.ai.hist = []; }
    if (!s.plaza || typeof s.plaza !== 'object') {
      s.plaza = { url: '', clubId: '', token: '', name: '', day: '', used: 0, rank: null, defClaim: 0, list: [], ts: 0 };
    }
    if (typeof s.plaza.url !== 'string') { s.plaza.url = ''; }
    if (typeof s.plaza.used !== 'number') { s.plaza.used = 0; }
    if (typeof s.plaza.defClaim !== 'string' && typeof s.plaza.defClaim !== 'number') { s.plaza.defClaim = 0; }
    if (!s.log || typeof s.log.length !== 'number') { s.log = []; }
    return s;
  };
  V.log = function (s, text) {
    if (!s || !s.log) { return; }
    s.log.unshift('S' + (s.season || 0) + ' ' + text);
    if (s.log.length > 24) { s.log.pop(); }
  };

  /* ═══════════════════════════════════════════════════════════════
     ① 감독 스킬트리 — 시즌 누적 MP 로 풀리는 깊이 + 감독 성향별 전용 계열
     ═══════════════════════════════════════════════════════════════ */
  /* 노드 게이트: 각 계열 1~4단은 '누적 시즌'이 열어 준다.
     (v106까지는 MP만 있으면 1시즌에 16노드를 몰아 찍을 수 있었다 → 시즌 진행의 의미가 없었다) */
  V.NODE_SEASON = [1, 2, 3, 5];
  V.STYLE_SEASON = [2, 4, 6];
  /* 한 시즌에 벌 수 있는 MP 상한 — 시즌이 깊어질수록 조금씩 늘어난다(8 → 최대 20).
     v145 — 호진 님: 20시즌 실측 MP 569 적립(스킬 16/19 뒤 300+ 사장) → 적립량을 절반으로.
       예전 12 + 2×(시즌−1) · 최대 40 → 이제 8 + 1×(시즌−1) · 최대 20. 시즌 후반에도 500+ 쌓이지 않는다.
       남는 MP 는 v145 의 '승부처 1경기 부스트'(MP 12)로 경기에 쓰거나 교환소에서 금화로 바꾼다. */
  V.mpCap = function (season) {
    var s = Math.max(1, Math.round(num(season, 1)));
    return Math.min(20, 8 + (s - 1));
  };
  /* MP 적립 — 상한을 넘는 MP는 버린다(다음 시즌에 새로 채워진다). 반환값 = 실제 적립량 */
  V.mpEarn = function (st, n, why) {
    var s = V.ensure(st), add = Math.max(0, Math.round(num(n, 0)));
    if (!s || !add) { return 0; }
    var season = Math.max(1, Math.round(num(st.season, 1)));
    if (s.mp.season !== season) { s.mp.season = season; s.mp.earned = 0; }
    var cap = V.mpCap(season), left = Math.max(0, cap - s.mp.earned);
    var use = Math.min(add, left);
    s.mp.earned += use;
    s.mp.total += use;
    V._pendingMp = (V._pendingMp || 0);          /* game.js 의 v42.mp 에 반영할 양 */
    return use;
  };
  /* 현재 시즌 MP 현황 — UI 표시용 */
  V.mpState = function (st) {
    var s = V.ensure(st), season = Math.max(1, Math.round(num(st && st.season, 1)));
    if (!s) { return { season: season, earned: 0, cap: V.mpCap(season), left: V.mpCap(season) }; }
    if (s.mp.season !== season) { s.mp.season = season; s.mp.earned = 0; }
    var cap = V.mpCap(season);
    return { season: season, earned: s.mp.earned, cap: cap, left: Math.max(0, cap - s.mp.earned), total: s.mp.total };
  };

  /* 감독 성향별 전용 계열 — 일반 4계열(공격·수비·유소년·모멘텀)은 공용,
     다섯 번째 계열만 감독의 전술 철학에 따라 달라진다(트리 정체성). */
  var STYLE_BRANCH = {
    balanced: {
      key: 'sb_bal', name: '균형 설계', icon: '⚖️', color: '#7b8f4a',
      nodes: [
        { k: 'sb1', name: '두 가지 무기', cost: 6, desc: '우리 슛 정확도 +1.5%p · 상대 결정력 −2%', fx: { acc: 0.015, oppXg: 0.02 } },
        { k: 'sb2', name: '경기 중 재정비', cost: 10, desc: '시작 모멘텀 +8 · 카드 코스트 −1', fx: { momStart: 8, cardCost: 1 }, req: 'sb1' },
        { k: 'sb3', name: '완성형 팀', cost: 15, desc: '전 포지션 적성 보정 — 태클 +3 · 슛 +1.5%p', fx: { def: 3, acc: 0.015 }, req: 'sb2' }
      ]
    },
    gegenpress: {
      key: 'sb_gegen', name: '압박 사냥꾼', icon: '🐺', color: '#c8432f',
      nodes: [
        { k: 'sg1', name: '첫 압박 각', cost: 6, desc: '압박 수치 +7 · 태클 +2', fx: { press: 7, def: 2 } },
        { k: 'sg2', name: '역습 3초', cost: 10, desc: '탈취 뒤 슛 시도 +5% · 시작 모멘텀 +6', fx: { shotProb: 0.05, momStart: 6 }, req: 'sg1' },
        { k: 'sg3', name: '90분 사냥', cost: 15, desc: '압박 +9 · 상대 슛 정확도 −1.5%p', fx: { press: 9, oppAcc: 0.015 }, req: 'sg2' }
      ]
    },
    tikitaka: {
      key: 'sb_tiki', name: '점유의 설계', icon: '🧩', color: '#3d8f5c',
      nodes: [
        { k: 'st1', name: '삼각 간격', cost: 6, desc: '세트피스 xG +3% · 패스 실수 −', fx: { setpiece: 0.03 } },
        { k: 'st2', name: '점유 사다리', cost: 10, desc: '박스 안 xG +0.03 · 시작 모멘텀 +6', fx: { boxXg: 0.03, momStart: 6 }, req: 'st1' },
        { k: 'st3', name: '지배하는 90분', cost: 15, desc: '상대 결정력 −3% · 카드 코스트 −2', fx: { oppXg: 0.03, cardCost: 2 }, req: 'st2' }
      ]
    },
    counter: {
      key: 'sb_counter', name: '역습 설계도', icon: '🗡️', color: '#2a6b97',
      nodes: [
        { k: 'sc1', name: '낮은 블록', cost: 6, desc: '상대 슛 정확도 −2%p · 태클 +3', fx: { oppAcc: 0.02, def: 3 } },
        { k: 'sc2', name: '한 번의 스프린트', cost: 10, desc: '슛 시도 +5% · 슛 정확도 +1%p', fx: { shotProb: 0.05, acc: 0.01 }, req: 'sc1' },
        { k: 'sc3', name: '결정적 한 방', cost: 15, desc: '박스 안 xG +0.04 · 상대 결정력 −2%', fx: { boxXg: 0.04, oppXg: 0.02 }, req: 'sc2' }
      ]
    },
    wingplay: {
      key: 'sb_wing', name: '측면 공장', icon: '🌪️', color: '#a87513',
      nodes: [
        { k: 'sw1', name: '겹치는 윙', cost: 6, desc: '세트피스 xG +3% · 슛 시도 +3%', fx: { setpiece: 0.03, shotProb: 0.03 } },
        { k: 'sw2', name: '크로스 타이밍', cost: 10, desc: '박스 안 xG +0.03 · 시작 모멘텀 +5', fx: { boxXg: 0.03, momStart: 5 }, req: 'sw1' },
        { k: 'sw3', name: '터치라인 지배', cost: 15, desc: '슛 정확도 +1.5%p · 슛 시도 +4%', fx: { acc: 0.015, shotProb: 0.04 }, req: 'sw2' }
      ]
    },
    direct: {
      key: 'sb_direct', name: '직선 돌파', icon: '➡️', color: '#c8432f',
      nodes: [
        { k: 'sd1', name: '한 번에 앞으로', cost: 6, desc: '슛 시도 +6% · 슛 정확도 +1%p', fx: { shotProb: 0.06, acc: 0.01 } },
        { k: 'sd2', name: '공중 결투', cost: 10, desc: '박스 안 xG +0.03 · 태클 +2', fx: { boxXg: 0.03, def: 2 }, req: 'sd1' },
        { k: 'sd3', name: '몸으로 버티기', cost: 15, desc: '상대 결정력 −2% · 시작 컨디션 +3', fx: { oppXg: 0.02, startCond: 3 }, req: 'sd2' }
      ]
    },
    hybrid3241: {
      key: 'sb_hybrid', name: '변형 대형', icon: '🔀', color: '#8a5cd6',
      nodes: [
        { k: 'sh1', name: '3-2-4-1 전환', cost: 6, desc: '카드 코스트 −2 · 시작 모멘텀 +5', fx: { cardCost: 2, momStart: 5 } },
        { k: 'sh2', name: '인버티드 풀백', cost: 10, desc: '세트피스 xG +3% · 압박 +5', fx: { setpiece: 0.03, press: 5 }, req: 'sh1' },
        { k: 'sh3', name: '두 얼굴의 팀', cost: 15, desc: '슛 정확도 +1.5%p · 상대 슛 정확도 −1.5%p', fx: { acc: 0.015, oppAcc: 0.015 }, req: 'sh2' }
      ]
    }
  };
  V.STYLE_BRANCH = STYLE_BRANCH;

  /* 감독 스킬트리 전체 — 일반 4계열 + 그 감독 성향 전용 계열 */
  V.tree = function (style) {
    var br = [], i, base = (DS.MGR_SKILLS || []);
    for (i = 0; i < base.length; i++) {
      br.push({ key: base[i].key, name: base[i].name, icon: base[i].icon, color: base[i].color, nodes: base[i].nodes, style: false });
    }
    var sb = STYLE_BRANCH[style] || STYLE_BRANCH.balanced;
    br.push({ key: sb.key, name: sb.name, icon: sb.icon, color: sb.color, nodes: sb.nodes, style: true, styleKey: style });
    return br;
  };
  /* 노드 잠금 사유 — '선행' / '시즌 N' / '' (구매 가능) */
  V.nodeGate = function (node, season, styleNode) {
    if (!node) { return { ok: false, need: 0, why: '' }; }
    var idx = -1, list = styleNode ? V.STYLE_SEASON : V.NODE_SEASON;
    /* 노드의 계열 내 순번은 req 사슬로 알 수 있다 — 여기서는 비용 서열을 쓴다 */
    var costs = styleNode ? [6, 10, 15] : [4, 7, 11, 16];
    idx = costs.indexOf(node.cost);
    if (idx < 0) { idx = node.req ? 1 : 0; }
    var need = list[Math.min(list.length - 1, idx)] || 1;
    var s = Math.max(1, Math.round(num(season, 1)));
    return { ok: s >= need, need: need, why: s >= need ? '' : '시즌 ' + need };
  };
  /* 원정 성향 키 → 전용 계열 키 (없는 성향은 balanced) */
  V.styleOf = function (style) { return STYLE_BRANCH[style] ? style : 'balanced'; };

  /* ═══════════════════════════════════════════════════════════════
     ①-b 선수 성향(라커룸) 확장 — 기존 4종 + 테크니션·조율자·저돌적
     ═══════════════════════════════════════════════════════════════ */
  /* 기존 키(fight/crea/dev/calm)는 옛 세이브 호환을 위해 그대로 두고 이름만 다듬는다. */
  var LOCK_ADD = [
    { key: 'tech', name: '테크니션', color: '#5A5AF0', desc: '발밑이 좋다. 돌파·스루패스·감아차기 상승.' },
    { key: 'tune', name: '조율자', color: '#C05CFF', desc: '동료를 살린다. 패스 오차 감소·압박 가담.' },
    { key: 'bold', name: '저돌적', color: '#FFD60A', desc: '물러서지 않는다. 슛 시도·압박 +, 체력 소모 ↑.' }
  ];
  var LOCK_FX_ADD = {
    tech: { shoot: 0.04, through: 0.10, dribble: 0.14, cross: 0.04, err: 0.05, train: 1.10,
      label: '돌파 +14% · 스루패스 +10% · 슛 +4%', trainLabel: '훈련 성장 ×1.10' },
    tune: { through: 0.12, press: 0.04, err: 0.10, stamina: 0.02, train: 1.06,
      label: '스루패스 +12% · 패스 오차 −10%', trainLabel: '훈련 성장 ×1.06' },
    bold: { shoot: 0.12, press: 0.12, tackle: 0.06, stamina: -0.03, train: 1.04,
      label: '슛 시도 +12% · 압박 +12% · 체력 소모 +3%', trainLabel: '훈련 성장 ×1.04' }
  };
  (function patchLocker() {
    var i;
    if (DS.LOCKER) {
      for (i = 0; i < DS.LOCKER.length; i++) {
        if (DS.LOCKER[i].key === 'fight') { DS.LOCKER[i].name = '투지'; DS.LOCKER[i].desc = '지는 순간을 견디지 못한다. 추격·결승 골 확률과 압박이 오른다.'; }
      }
      for (i = 0; i < LOCK_ADD.length; i++) {
        var dup = false, j;
        for (j = 0; j < DS.LOCKER.length; j++) { if (DS.LOCKER[j].key === LOCK_ADD[i].key) { dup = true; } }
        if (!dup) { DS.LOCKER.push(LOCK_ADD[i]); }
      }
    }
    DS.LOCK_FX = DS.LOCK_FX || {};
    for (var k in LOCK_FX_ADD) {
      if (Object.prototype.hasOwnProperty.call(LOCK_FX_ADD, k) && !DS.LOCK_FX[k]) { DS.LOCK_FX[k] = LOCK_FX_ADD[k]; }
    }
  })();

  /* ═══════════════════════════════════════════════════════════════
     ①-c 감독 성향 × 전술 × 선발 성향 시너지
     조건을 만족하면 경기 계수(정확도·압박·수비·상대 결정력)가 붙는다.
     fx 는 v42 경기 페이로드에 그대로 더해진다.
     ═══════════════════════════════════════════════════════════════ */
  var SYNERGY = [
    { k: 'ironwall', name: '철벽 라인', need: { mgr: ['counter', 'direct'], traits: { dev: 2, calm: 1 } },
      fx: { def: 4, oppXg: 0.03 }, txt: '수비형·직선 감독 + 헌신·냉정 3명 — 태클 +4 · 상대 결정력 −3%' },
    { k: 'presswolf', name: '사냥꾼 팩', need: { mgr: ['gegenpress'], traits: { fight: 2, bold: 2 } },
      fx: { press: 8, shotProb: 0.04 }, txt: '압박 감독 + 투지·저돌적 4명 — 압박 +8 · 슛 시도 +4%' },
    { k: 'triangle', name: '삼각 지배', need: { mgr: ['tikitaka'], traits: { tune: 2, tech: 2 } },
      fx: { setpiece: 0.04, oppXg: 0.02 }, txt: '점유 감독 + 조율자·테크니션 4명 — 세트피스 xG +4%' },
    { k: 'touchline', name: '터치라인 공장', need: { mgr: ['wingplay'], traits: { tech: 2, crea: 2 } },
      fx: { acc: 0.02, boxXg: 0.03 }, txt: '측면 감독 + 테크니션·창의 4명 — 슛 정확도 +2%p · 박스 xG +0.03' },
    { k: 'spearhead', name: '창끝 집중', need: { mgr: ['direct'], traits: { fight: 2, bold: 2 } },
      fx: { boxXg: 0.04, acc: 0.015 }, txt: '직선 감독 + 투지·저돌적 4명 — 박스 xG +0.04 · 정확도 +1.5%p' },
    { k: 'chameleon', name: '변형 카멜레온', need: { mgr: ['hybrid3241', 'balanced'], traits: { tune: 2 }, tactic: ['balanced', 'counter'] },
      fx: { cardCost: 2, momStart: 8 }, txt: '변형·균형 감독 + 조율자 2명 · 균형/역습 전술 — 카드 −2 · 모멘텀 +8' },
    { k: 'counterpunch', name: '한 방 카운터', need: { mgr: ['counter'], traits: { bold: 2, tech: 1 }, tactic: ['counter', 'balanced'] },
      fx: { shotProb: 0.05, acc: 0.015 }, txt: '역습 감독 + 저돌적·테크니션 3명 · 역습 전술 — 슛 시도 +5% · 정확도 +1.5%p' },
    { k: 'fullpress', name: '전원 압박', need: { mgr: ['gegenpress'], traits: { dev: 3 } },
      fx: { press: 6, oppAcc: 0.02 }, txt: '압박 감독 + 헌신 3명 — 압박 +6 · 상대 정확도 −2%p' }
  ];
  V.SYNERGY = SYNERGY;

  /* 선발 11명 → 성향 개수 */
  V.lockCount = function (players) {
    var c = {}, i, k;
    for (i = 0; i < (players || []).length; i++) {
      k = players[i] && players[i].lock;
      if (k) { c[k] = (c[k] || 0) + 1; }
    }
    return c;
  };
  /* 발동 시너지 목록 — mgrStyle: 감독 전술 철학, tactic: 우리 전술(S.tactics), players: 선발 */
  V.syn = function (mgrStyle, tactic, players) {
    var cnt = V.lockCount(players), out = [], i, r, ok, key, need, tf;
    for (i = 0; i < SYNERGY.length; i++) {
      r = SYNERGY[i]; ok = false;
      if (r.need.mgr && r.need.mgr.indexOf(mgrStyle) >= 0) {
        ok = true;
        if (r.need.tactic && r.need.tactic.indexOf(tactic) < 0) { ok = false; }
        if (ok && r.need.traits) {
          for (key in r.need.traits) {
            if (!Object.prototype.hasOwnProperty.call(r.need.traits, key)) { continue; }
            need = r.need.traits[key];
            if ((cnt[key] || 0) < need) { ok = false; }
          }
        }
        /* 성향 시너지는 최소 2명의 서로 다른 성향이 함께 있어야 한다(단일 성향 스택 방지) */
        if (ok) {
          tf = 0;
          for (key in r.need.traits) { if (Object.prototype.hasOwnProperty.call(r.need.traits, key) && (cnt[key] || 0) > 0) { tf += 1; } }
          if (tf < 2) { ok = false; }
        }
      }
      if (ok) { out.push({ k: r.k, name: r.name, txt: r.txt, fx: r.fx }); }
    }
    return out;
  };
  /* 시너지 fx 합산 → 경기 페이로드에 더할 값 */
  V.synFx = function (list) {
    var out = { acc: 0, shotProb: 0, setpiece: 0, boxXg: 0, def: 0, press: 0, oppXg: 0, oppAcc: 0, cardCost: 0, momStart: 0 };
    var i, j, f, k;
    for (i = 0; i < (list || []).length; i++) {
      f = list[i].fx || {};
      for (k in f) {
        if (Object.prototype.hasOwnProperty.call(f, k) && typeof out[k] === 'number') { out[k] += f[k]; }
      }
    }
    return out;
  };

  /* ═══════════════════════════════════════════════════════════════
     ③ 스페셜 비서 11명 — v125 개편 (호진님: "그림만 바뀌면 누가 사ㅋㅋ")
        · 1번 줄 **공통**: 경기 수익 +5% — 스페셜 비서면 누구든 늘 켜진다.
        · 2번 줄 **개성**: 비서 역할에 맞는 상시 효과 1줄(11명 각각 다르게).
        · v107~v124의 포메이션 조건('4-4-2 일 때 …')은 **폐지** — 포메이션이 안 맞아도 항상 작동한다.
        · game.js(수입·스폰서·팬·EXP·유소년·훈련·이적 할인·회복·상금·후보)와
          match.js(상대 결정력)가 secSub(id, key) 한 곳으로 읽는다.
     ═══════════════════════════════════════════════════════════════ */
  var SEC_COMMON = { k: 'income', v: 0.05, label: '경기 수익 +5%' };
  var SEC = {
    /* 비서실 매니저 — 보고 정리 그 자체 */
    sec_haneul: { own: { k: 'exp', v: 0.06, label: '경기 EXP +6%' } },
    /* 수석 비서 — 구단 계약·보고 */
    sec_yerin: { own: { k: 'sponsor', v: 0.04, label: '스폰서 수입 +4%' } },
    /* 응원단장 — 관중석 */
    sec_yunseul: { own: { k: 'fans', v: 0.10, label: '팬 획득 +10%' } },
    /* 데이터 분석관 — 상대 분석 */
    sec_sera: { own: { k: 'oppxg', v: 0.02, label: '상대 결정력 −2%' } },
    /* 트레이닝 코치 — 몸만들기 */
    sec_ideon: { own: { k: 'train', v: 0.05, label: '훈련 성장 +5%' } },
    /* 미디어 담당 — 상금·인터뷰 */
    sec_jua: { own: { k: 'prize', v: 0.03, label: '시즌 상금 +3%' } },
    /* 스카우트 — 후보 발굴 */
    sec_hayun: { own: { k: 'scout', v: 1, label: '스카우트 후보 +1명' } },
    /* 전술 보조 — 전술 카드 */
    sec_somi: { own: { k: 'card', v: 2, label: '전술 카드 코스트 −2' } },
    /* 의전 비서 — 협상 자리 */
    sec_harin: { own: { k: 'nego', v: 0.04, label: '이적 영입 할인 4%' } },
    /* 메디컬 트레이너 — 회복 */
    sec_segyeong: { own: { k: 'recover', v: 1, label: '경기 후 컨디션 회복 +1' } },
    /* 명예·시상 담당 — 기록과 유소년 */
    sec_chaerin: { own: { k: 'youth', v: 0.05, label: '유소년 성장 +5%' } },
    /* ═════════ v141 신규 2명 — v175 2,200원으로 13명 통일(원래 2,500원 단품). 공통 경기 수익 +8%(기존 +5%) + 개성 2줄 ═════════
       common 으로 그 비서만의 공통 줄을 갈아끼울 수 있다(없으면 SEC_COMMON = +5%). */
    /* v207 — 호진 님 지시 "김다정 차유나 가격내렸으니 능력조정":
       다른 2,200원 스페셜 비서와 같은 '공통 경기 수익 +5% + 고유 특기 1줄'로 맞췄다.
       sp_11 은 회복 +2 를 빼고 훈련 성장 +8%(구 +6%), sp_12 는 이적 할인 8% 를 빼고 팬 획득 +12%(구 +10%).
       (구 +8% 공통줄·개성 2줄은 v207 에서 폐기 — common 을 두지 않아 SEC_COMMON +5% 를 쓴다) */
    /* 후생·멘탈 매니저 — 훈련 성장 */
    sp_11: { own: { k: 'train', v: 0.08, label: '훈련 성장 +8%' } },
    /* 수석 협상 실장 — 팬 */
    sp_12: { own: { k: 'fans', v: 0.12, label: '팬 획득 +12%' } }
  };
  V.SEC_COMMON = SEC_COMMON;
  V.SEC = SEC;
  /* 공통 줄 — 그 비서가 자기만의 공통 줄(common)을 가지면 그걸, 아니면 SEC_COMMON */
  V.secCommon = function (id) { var d = SEC[id]; return (d && d.common) ? d.common : SEC_COMMON; };
  V.sec = function (id) { var d = SEC[id]; return d ? { common: V.secCommon(id), own: d.own, own2: d.own2 || null } : null; };
  /* 비서 한 명의 줄들(공통 → 개성 → 개성 2). 비서실·상점·결제 확인이 같은 배열을 읽는다. */
  V.secLines = function (id) {
    var d = SEC[id];
    if (!d) { return []; }
    var out = [V.secCommon(id), d.own];
    if (d.own2) { out.push(d.own2); }
    return out;
  };
  /* 포메이션 가족 비교 — 4-3-3W 같은 변형도 4-3-3 으로 친다 */
  V.formFam = function (f) { return String(f || '').replace(/[DWC]$/, ''); };
  /* v125 — 포메이션 조건 폐지: 하위 호환용으로 남긴다(항상 null). */
  V.secActive = function () { return null; };
  /* 지금 모신 비서의 키별 실제 계수(공통 + 개성 + 개성 2 합산) */
  V.secSub = function (id, key) {
    var d = SEC[id], v = 0;
    if (!d) { return 0; }
    if (V.secCommon(id).k === key) { v += V.secCommon(id).v; }
    if (d.own.k === key) { v += d.own.v; }
    if (d.own2 && d.own2.k === key) { v += d.own2.v; }
    return v;
  };

  /* ═══════════════════════════════════════════════════════════════
     ④ 골 폭죽 스킨 · 엠블럼 스킨 — 상점 구매/장착
     ═══════════════════════════════════════════════════════════════ */
  /* 골 폭죽 스킨은 match.js 의 V105.skins 에 합쳐진다(aurora·galaxy 는 v107 신규). */
  /* v128 — 폭죽·엠블럼 스킨 8종을 **인앱 과금 단품 900원 통일**로 전환 (호진님: "폭죽 엠블럼 스킨도 과금으로" · "단품 900 통일").
     · `iap: 900` = 상점(iap.js) 단품 가격. 비소모성 · 계정(기기) 영구 보유 → 새 게임·다른 슬롯에서도 그대로.
     · v207 — 기본 무료는 `기본` 폭죽 · `클래식` 엠블럼뿐. `황금 불꽃`·`오로라`는 900원 상품(황금 불꽃만 1시즌 체험권).
     · v127까지 **금화로 산 스킨은 세이브(v.fire.owned / v.emb.owned)에 남아 있으므로 계속 장착**할 수 있다(호환 보호). */
  /* v207 — 호진 님 지시 "황금불꽃 오로라도 과금으로하고 쿠폰으로 1시즌 선물로 주자" · "스킨 900 원이야".
     기본 무료 골 폭죽은 '기본' 1종만 남기고, 황금 불꽃·오로라는 상점 [폭죽 · 문장] 탭에서 900원.
     황금 불꽃은 체험권 쿠폰(GOLDFIRE1)으로 1시즌만 쓸 수 있다(오로라는 체험권 없음). */
  V.FIRE = {
    basic: { key: 'basic', name: '기본', price: 0, iap: 0, desc: '기본 지급 — 은은한 흰 스파크' },
    gold: { key: 'gold', name: '황금 불꽃', price: 0, iap: 900, desc: '금빛 스파크가 골망을 수놓는다' },
    ember: { key: 'ember', name: '불씨', price: 0, iap: 900, desc: '주황 불티가 천천히 흩날린다' },
    lightning: { key: 'lightning', name: '번개', price: 0, iap: 900, desc: '푸른 번개가 골망을 가른다' },
    aurora: { key: 'aurora', name: '오로라', price: 0, iap: 900, desc: '초록·보라 커튼이 물결친다' },
    galaxy: { key: 'galaxy', name: '은하', price: 0, iap: 900, desc: '별가루가 은하수처럼 퍼진다' }
  };
  V.EMB = {
    classic: { key: 'classic', name: '클래식', price: 0, iap: 0, desc: '기본 — 유니폼 색 테두리' },
    gold: { key: 'gold', name: '황금 문장', price: 0, iap: 900, desc: '금테 + 금빛 광채' },
    neon: { key: 'neon', name: '네온', price: 0, iap: 900, desc: '형광 시안 글로우' },
    emerald: { key: 'emerald', name: '에메랄드', price: 0, iap: 900, desc: '짙은 초록 + 크림 링' },
    holo: { key: 'holo', name: '홀로그램', price: 0, iap: 900, desc: '무지갯빛 그라데이션 링' }
  };
  V.SKIN_IAP = 900;                                  /* 단품 가격 — iap.js 상품표가 이 값을 읽는다 */
  V.skinProductId = function (kind, key) { return 'skin_' + (kind === 'emb' ? 'emb' : 'fire') + '_' + key; };

  /* ═══════════════════════════════════════════════════════════════
     ②-b 구장 프레스티지(골드 싱크) · 특급 해외 전지훈련
     시설 시스템은 v53에서 사라졌으므로 '구장 프레스티지'로 후반 골드 싱크를 만든다.
     ═══════════════════════════════════════════════════════════════ */
  /* v114 — 장기 밸런스: 8단계 총액 668,000 → 420,000 (약 63%).
     15시즌 실측에서 프레스티지 3단(합 70,000)도 현금 0~2.5만 때문에 영구히 막혔다.
     수입 보강과 함께 '3~4시즌치 리그 수입으로 8단 도달'이 되도록 내리되, 완전히 싸지진 않게(엔드게임 싱크 유지). */
  /* v144 — 호진님 확정: 8단계 비용 일괄 **30% 삭감**(합계 420,000 → 294,000).
     8,000→5,600 · 14,000→9,800 · 22,000→15,400 · 34,000→23,800 · 49,000→34,300 · 68,000→47,600 · 93,000→65,100 · 132,000→92,400 */
  var PRESTIGE = [
    { lv: 1, name: '관중석 증축', cost: 5600, fx: { mday: 0.03, fans: 0.02 }, desc: '홈 매치데이 +3% · 승리 팬 +2%' },
    { lv: 2, name: '조명 타워', cost: 9800, fx: { mday: 0.03, fans: 0.02 }, desc: '홈 매치데이 +3% · 승리 팬 +2%' },
    { lv: 3, name: '하이브리드 잔디', cost: 15400, fx: { startCond: 2, mday: 0.02 }, desc: '경기 시작 전원 컨디션 +2 · 매치데이 +2%' },
    { lv: 4, name: '전광판', cost: 23800, fx: { fans: 0.04, rep: 1 }, desc: '승리 팬 +4% · 시즌 명성 +1' },
    { lv: 5, name: '스카이박스', cost: 34300, fx: { mday: 0.05, sponsor: 0.03 }, desc: '매치데이 +5% · 스폰서 +3%' },
    { lv: 6, name: '실내 훈련동', cost: 47600, fx: { train: 0.05 }, desc: '훈련·경기 EXP +5%' },
    { lv: 7, name: '클럽 뮤지엄', cost: 65100, fx: { fans: 0.06, rep: 2 }, desc: '승리 팬 +6% · 시즌 명성 +2' },
    { lv: 8, name: '프레스티지 아레나', cost: 92400, fx: { mday: 0.06, startCond: 3 }, desc: '매치데이 +6% · 시작 컨디션 +3' }
  ];
  V.PRESTIGE = PRESTIGE;
  V.prestigeOf = function (lv) {
    var i;
    for (i = 0; i < PRESTIGE.length; i++) { if (PRESTIGE[i].lv === lv) { return PRESTIGE[i]; } }
    return null;
  };
  V.prestigeNext = function (lv) { return V.prestigeOf(Math.max(1, Math.round(num(lv, 0)) + 1)); };
  /* 보유 프레스티지 효과 합산 */
  V.prestigeFx = function (lv) {
    var out = { mday: 0, fans: 0, sponsor: 0, startCond: 0, train: 0, rep: 0 }, i, j, p, k;
    var n = Math.max(0, Math.min(PRESTIGE.length, Math.round(num(lv, 0))));
    for (i = 0; i < n; i++) {
      p = PRESTIGE[i];
      for (k in p.fx) {
        if (Object.prototype.hasOwnProperty.call(p.fx, k) && typeof out[k] === 'number') { out[k] += p.fx[k]; }
      }
    }
    return out;
  };

  /* 특급 해외 전지훈련 — 시즌 2회까지, 1회 6,500골드. 전 선수 EXP +900 · 컨디션 +8 */
  V.CAMP = { cost: 6500, perSeason: 2, exp: 900, cond: 8, fans: 300 };

  /* ═══════════════════════════════════════════════════════════════
     ②-a 국가대표팀 임시 감독(월드컵) — 4시즌마다
     ═══════════════════════════════════════════════════════════════ */
  V.WC = {
    every: 4,
    firstAt: 4,
    /* 가상의 국가대표팀 8팀 — 실명·실제 단체 대신 게임 톤의 창작 국가
       v124 — 대회 위계: 국가대표 월드컵은 **끝판왕**. base 86~93 (실효 strength+8 = 94~101) 로
       클럽 월드컵(82~88 · 실효 90~96)보다 한 단계 위다. */
    rounds: ['8강', '4강', '결승'],
    teams: [
      { id: 'nt_1', name: '청룡 공화국', short: '청룡', country: 'JP', strength: 93, formation: '4-3-3', style: 'gegenpress', emblem: 'bolt', kit: { shirt: '#1f4fa8', trim: '#f0e6cc' } },
      { id: 'nt_2', name: '백호 연방', short: '백호', country: 'KR', strength: 91, formation: '4-2-3-1', style: 'tikitaka', emblem: 'claw', kit: { shirt: '#e8e8ee', trim: '#1b2a4a' } },
      { id: 'nt_3', name: '붉은 사막', short: '사막', country: 'MX', strength: 92, formation: '4-4-2', style: 'counter', emblem: 'flame', kit: { shirt: '#b8392c', trim: '#f0d8a0' } },
      { id: 'nt_4', name: '설원 왕국', short: '설원', country: 'DE', strength: 86, formation: '5-3-2', style: 'counter', emblem: 'moon', kit: { shirt: '#dbe9f4', trim: '#2a6b97' } },
      { id: 'nt_5', name: '해양 제국', short: '해양', country: 'PT', strength: 90, formation: '4-1-4-1', style: 'wingplay', emblem: 'wave', kit: { shirt: '#1b7f88', trim: '#f4e7b8' } },
      { id: 'nt_6', name: '알프스 연방', short: '알프스', country: 'FR', strength: 88, formation: '3-5-2', style: 'direct', emblem: 'crown', kit: { shirt: '#2a7a45', trim: '#f0e6cc' } },
      { id: 'nt_7', name: '초원 연맹', short: '초원', country: 'AR', strength: 87, formation: '4-2-2-2', style: 'wingplay', emblem: 'star', kit: { shirt: '#c8a02a', trim: '#243a2a' } },
      { id: 'nt_8', name: '섬나라 연합', short: '섬연', country: 'EN', strength: 89, formation: '4-4-1-1', style: 'balanced', emblem: 'ball', kit: { shirt: '#6a34c0', trim: '#ffffff' } }
    ],
    reward: [
      { money: 9000, rep: 12, mp: 3, fans: 400, label: '8강 승리' },
      { money: 14000, rep: 18, mp: 4, fans: 700, label: '4강 승리' },
      { money: 32000, rep: 40, mp: 8, fans: 2000, label: '월드컵 우승' }
    ]
  };
  V.wcDue = function (season) {
    var s = Math.max(1, Math.round(num(season, 1)));
    return s >= V.WC.firstAt && s % V.WC.every === 0;
  };
  V.wcTeam = function (round) {
    var list = V.WC.teams, i = Math.max(0, Math.min(list.length - 1, Math.round(num(round, 0)) * 2));
    return list[i % list.length];
  };
  /* 월드컵 상태 — 수락하면 3경기(8강·4강·결승). 지면 탈락. */
  V.wcOpen = function (st, season) {
    var s = V.ensure(st);
    if (!s) { return null; }
    if (!V.wcDue(season)) { return null; }
    if (s.wc.offeredSeason >= season) { return null; }
    return { season: season };
  };
  V.wcNew = function (st, season) {
    var s = V.ensure(st);
    s.wc.offeredSeason = season;
    s.wc.state = { season: season, round: 0, alive: true, results: [], started: true };
    s.wc.runs = (s.wc.runs || 0) + 1;
    return s.wc.state;
  };
  V.wcNext = function (st) {
    var s = V.ensure(st), w = s && s.wc.state;
    if (!w || !w.started || !w.alive || w.round >= V.WC.rounds.length) { return null; }
    return { round: w.round, stage: V.WC.rounds[w.round], team: V.wcTeam(w.round), open: true };
  };
  /* 경기 결과 반영 — {stage, win, draw, gf, ga} */
  V.wcApply = function (st, gf, ga) {
    var s = V.ensure(st), w = s && s.wc.state, out = null;
    if (!w || !w.alive || w.started !== true) { return null; }
    var win = gf > ga, draw = gf === ga;
    var round = w.round, stg = V.WC.rounds[round] || '결승';
    out = { round: round, stage: stg, win: !!win, gf: gf, ga: ga, champion: false, reward: null, eliminated: false };
    w.results.push({ stage: stg, gf: gf, ga: ga, win: !!win });
    /* 월드컵은 녹아웃 — 무승부는 승부차기 결과(res.pkSo)가 finishMatch 에서 먼저 정리된다.
       여기서는 '승리가 아니면 탈락'으로 단순하게 둔다(무승부는 승부차기 패로 처리됨). */
    if (!win) {
      w.alive = false;
      out.eliminated = true;
    } else {
      out.reward = V.WC.reward[round] || null;
      w.round = round + 1;
      if (w.round >= V.WC.rounds.length) {
        w.alive = false;
        out.champion = true;
        s.wc.trophies = (s.wc.trophies || 0) + 1;
        /* v148 ② — 트로피 캐비닛 '최근 우승 시즌' 기록(구세이브 방어) */
        if (!Array.isArray(s.wc.seasons)) { s.wc.seasons = []; }
        s.wc.seasons.push(s.season || 0);
      }
    }
    return out;
  };

  /* ═══════════════════════════════════════════════════════════════
     ②-c AI 동반 성장(동적 스케일링)
     우리 전력이 오르면 다음 시즌 AI 도 따라 오른다. 격차가 벌어지면 더 오르고,
     우리가 뒤처지면 따라잡기만 한다.
     v114 — 상한 +12 → +6 · 한 시즌 최대 +2 → +1 · 기준선 1부 60/2부 52 → 74/70.
     15시즌 실측: 기준선이 60/52 라 우리가 2부에 머물러도 +8이 1·2부 전 구단에 얹혀
     '우리 76 고정 vs AI 90' 이 만들어졌고 1부 우승이 영구히 잠겼다. 이제 보너스는
     우리 전력이 기준선을 넘을 때만 따라오는 폭(+6)으로만 작동한다.
     ═══════════════════════════════════════════════════════════════ */
  V.AI_CAP = 6;
  V.AI_STEP = 1;
  V.AI_BASE = { 1: 74, 2: 70 };
  V.aiNext = function (st, ourPower, myRank, div) {
    var s = V.ensure(st), p = num(ourPower, 60);
    var prev = num(s.ai.bonus, 0);
    /* 기준선: 1부 74 · 2부 70 → 그 위로 3마다 +1, 아래로 6마다 -1 */
    var base = (div === 1 ? V.AI_BASE[1] : V.AI_BASE[2]);
    var want = Math.round((p - base) / 3);
    want = Math.max(0, Math.min(V.AI_CAP, want));
    var next;
    if (want > prev) { next = prev + Math.min(V.AI_STEP, want - prev); }     /* 한 시즌 최대 +1 */
    else if (want < prev) { next = Math.max(want, prev - 1); }        /* 완만하게 내려온다 */
    else { next = prev; }
    s.ai.bonus = next;
    s.ai.hist.push({ season: st.season, our: Math.round(p), ai: next, rank: myRank || 0 });
    if (s.ai.hist.length > 16) { s.ai.hist.shift(); }
    return next;
  };
  V.aiBonus = function (st) {
    var s = V.ensure(st);
    return s ? Math.max(0, Math.min(V.AI_CAP, Math.round(num(s.ai.bonus, 0)))) : 0;
  };

  /* ═══════════════════════════════════════════════════════════════
     ⑤ 유저 대전 광장 클라이언트 (Cloudflare Workers + D1)
     · 서버 주소(PVP_API_URL)가 없으면 로컬 목(mock) 어댑터로 조용히 동작한다.
     · 모든 요청은 8초 타임아웃 — 오프라인·서버 미배포 상태에서도 화면이 멈추지 않는다.
     ═══════════════════════════════════════════════════════════════ */
  var PL = V.plaza = {};
  PL.DAILY_LIMIT = 5;
  PL.DEFENSE_REWARD = 400;      /* 방어 성공 1회 보상(골드) — 하루 1회 수령 */
  PL.TIERS = [
    { k: 'bronze', name: '브론즈', min: 0, gold: 0, color: '#a8784a' },
    { k: 'silver', name: '실버', min: 60, gold: 500, color: '#9fb0c0' },
    { k: 'gold', name: '골드', min: 140, gold: 1200, color: '#d9a93a' },
    { k: 'platinum', name: '플래티넘', min: 240, gold: 2200, color: '#7fd7c4' },
    { k: 'diamond', name: '다이아', min: 360, gold: 3800, color: '#7fb0ff' }
  ];
  PL.tierOf = function (pts) {
    var p = Math.max(0, num(pts, 0)), t = PL.TIERS[0], i;
    for (i = 0; i < PL.TIERS.length; i++) { if (p >= PL.TIERS[i].min) { t = PL.TIERS[i]; } }
    return t;
  };
  PL.nextTier = function (pts) {
    var p = Math.max(0, num(pts, 0)), i;
    for (i = 0; i < PL.TIERS.length; i++) { if (p < PL.TIERS[i].min) { return PL.TIERS[i]; } }
    return null;
  };
  PL.base = function (st) {
    var s = V.ensure(st);
    var url = (s && s.plaza && s.plaza.url) || '';
    if (!url && global.DS_PVP_API_URL) { url = String(global.DS_PVP_API_URL); }
    return String(url || '').replace(/\/+$/, '');
  };
  PL.mode = function (st) { return PL.base(st) ? 'remote' : 'local'; };
  function todayKey() {
    var d = new Date();
    return d.getFullYear() + '-' + (d.getMonth() + 1) + '-' + d.getDate();
  }
  PL.daily = function (st) {
    var s = V.ensure(st), day = todayKey();
    if (!s) { return { used: 0, limit: PL.DAILY_LIMIT, left: PL.DAILY_LIMIT, day: day }; }
    if (s.plaza.day !== day) { s.plaza.day = day; s.plaza.used = 0; }
    return { used: s.plaza.used, limit: PL.DAILY_LIMIT, left: Math.max(0, PL.DAILY_LIMIT - s.plaza.used), day: day };
  };
  PL.useDaily = function (st) {
    var s = V.ensure(st), d = PL.daily(st);
    if (!s || d.left <= 0) { return false; }
    s.plaza.used += 1;
    return true;
  };

  /* ── HTTP ── */
  function req(st, method, path, body) {
    var base = PL.base(st);
    if (!base) { return Promise.reject(new Error('NO_SERVER')); }
    var ctl = (typeof AbortController !== 'undefined') ? new AbortController() : null;
    var timer = ctl ? global.setTimeout(function () { ctl.abort(); }, 8000) : 0;
    var opt = { method: method, headers: { 'Content-Type': 'application/json' } };
    if (ctl) { opt.signal = ctl.signal; }
    if (body) { opt.body = JSON.stringify(body); }
    return (global.fetch ? global.fetch(base + path, opt) : Promise.reject(new Error('NO_FETCH')))
      .then(function (r) {
        if (timer) { global.clearTimeout(timer); }
        return r.json().then(function (j) {
          if (!r.ok || j.ok === false) { throw new Error((j && (j.error || j.message)) || ('HTTP ' + r.status)); }
          return j;
        });
      }, function (e) {
        if (timer) { global.clearTimeout(timer); }
        throw e;
      });
  }

  /* ── 로컬 목 어댑터 (서버 미배포에서도 전체 흐름 동작) ── */
  var MOCK_KEY = 'dot-soccer-v107-plaza-mock';
  function mockRead() {
    try {
      var raw = global.localStorage && global.localStorage.getItem(MOCK_KEY);
      var d = raw ? JSON.parse(raw) : null;
      if (!d || typeof d !== 'object') { d = {}; }
      d.clubs = d.clubs || [];
      d.matches = d.matches || [];
      return d;
    } catch (e) { return { clubs: [], matches: [] }; }
  }
  function mockWrite(d) {
    try { global.localStorage.setItem(MOCK_KEY, JSON.stringify(d)); } catch (e) { /* 저장 실패 무시 */ }
  }
  function seedMock(d) {
    if (d.clubs.length) { return d; }
    var preset = (DS.Pvp && DS.Pvp.presets) ? DS.Pvp.presets() : [];
    var i, r;
    for (i = 0; i < preset.length; i++) {
      r = preset[i];
      d.clubs.push({
        id: 'mock-' + (i + 1), name: r.snap.club, power: r.snap.power,
        formation: r.snap.formation, style: r.snap.style, code: r.code,
        rank: 0, pts: 40 + i * 25, wins: 3 + i, losses: 2
      });
    }
    return d;
  }
  function mockRanks(d) {
    var list = d.clubs.slice().sort(function (a, b) { return (b.pts || 0) - (a.pts || 0); });
    var i;
    for (i = 0; i < list.length; i++) { list[i].rank = i + 1; }
    return list;
  }

  /* ── 공개 API ── */
  /* 내 구단 등록 — ctx = {name, power, formation, style, code, kit, emblem} */
  PL.register = function (st, ctx) {
    var s = V.ensure(st);
    ctx = ctx || {};
    if (PL.mode(st) === 'remote') {
      return req(st, 'POST', '/api/clubs', ctx).then(function (j) {
        s.plaza.clubId = j.club.id || '';
        s.plaza.token = j.token || '';
        s.plaza.name = ctx.name || '';
        s.plaza.ts = Date.now();
        if (j.club) { s.plaza.rank = { rank: j.club.rank || 0, pts: j.club.pts || 0, tier: PL.tierOf(j.club.pts || 0).k }; }
        return { ok: true, mode: 'remote', club: j.club, token: j.token || '' };
      });
    }
    var d = seedMock(mockRead()), i, hit = -1, id = s.plaza.clubId || ('me-' + Date.now().toString(36));
    for (i = 0; i < d.clubs.length; i++) { if (d.clubs[i].id === id) { hit = i; } }
    var row = { id: id, name: ctx.name || '내 구단', power: Math.round(ctx.power || 60), formation: ctx.formation || '4-4-2',
      style: ctx.style || 'balanced', code: ctx.code || '', kit: ctx.kit || null, emblem: ctx.emblem || 'bolt',
      pts: (hit >= 0 ? d.clubs[hit].pts : 30) || 30, wins: (hit >= 0 ? d.clubs[hit].wins : 0) || 0,
      losses: (hit >= 0 ? d.clubs[hit].losses : 0) || 0, mine: true };
    if (hit >= 0) { d.clubs[hit] = row; } else { d.clubs.push(row); }
    mockWrite(d);
    s.plaza.clubId = id; s.plaza.token = 'mock'; s.plaza.name = row.name; s.plaza.ts = Date.now();
    var ranked = mockRanks(d), i2;
    for (i2 = 0; i2 < ranked.length; i2++) { if (ranked[i2].id === id) { row = ranked[i2]; } }
    s.plaza.rank = { rank: row.rank || 0, pts: row.pts || 0, tier: PL.tierOf(row.pts || 0).k };
    return Promise.resolve({ ok: true, mode: 'local', club: row, token: 'mock' });
  };
  /* 광장 상대 목록 — 내 구단은 뺀다 */
  PL.list = function (st, limit) {
    var s = V.ensure(st);
    if (PL.mode(st) === 'remote') {
      return req(st, 'GET', '/api/clubs?limit=' + (limit || 12)).then(function (j) {
        s.plaza.list = (j.clubs || []).filter(function (c) { return !c.mine; });
        s.plaza.ts = Date.now();
        return { ok: true, mode: 'remote', clubs: s.plaza.list, season: j.season || null };
      });
    }
    var d = seedMock(mockRead()), list = mockRanks(d), out = [], i;
    for (i = 0; i < list.length && out.length < (limit || 12); i++) {
      if (list[i].id === s.plaza.clubId) { continue; }
      out.push(list[i]);
    }
    s.plaza.list = out;
    s.plaza.ts = Date.now();
    return Promise.resolve({ ok: true, mode: 'local', clubs: out, season: null });
  };
  /* 대전 결과 보고 — 일일 한도(5)는 클라이언트와 서버가 같이 강제한다 */
  PL.report = function (st, rec) {
    var s = V.ensure(st), d = PL.daily(st);
    rec = rec || {};
    if (d.left <= 0) { return Promise.resolve({ ok: false, error: 'DAILY_LIMIT', daily: d }); }
    if (PL.mode(st) === 'remote') {
      return req(st, 'POST', '/api/matches', {
        clubId: s.plaza.clubId, token: s.plaza.token, oppId: rec.oppId || '',
        gf: rec.gf || 0, ga: rec.ga || 0, oppName: rec.oppName || '', defense: !!rec.defense
      }).then(function (j) {
        s.plaza.used = (j.daily && typeof j.daily.used === 'number') ? j.daily.used : s.plaza.used + 1;
        s.plaza.rank = j.rank || s.plaza.rank;
        return { ok: true, mode: 'remote', result: j.result, daily: j.daily || d, rank: j.rank,
          defense: j.defense, points: j.points };
      });
    }
    var md = seedMock(mockRead()), i, me = null, opp = null;
    for (i = 0; i < md.clubs.length; i++) {
      if (md.clubs[i].id === s.plaza.clubId) { me = md.clubs[i]; }
      if (md.clubs[i].id === rec.oppId) { opp = md.clubs[i]; }
    }
    if (!me) { return Promise.resolve({ ok: false, error: 'NOT_REGISTERED', daily: d }); }
    var win = (rec.gf || 0) > (rec.ga || 0), draw = (rec.gf || 0) === (rec.ga || 0);
    var pts = win ? 14 : (draw ? 5 : -6);
    me.pts = Math.max(0, (me.pts || 0) + pts);
    if (win) { me.wins = (me.wins || 0) + 1; } else if (!draw) { me.losses = (me.losses || 0) + 1; }
    if (opp) {
      var opts = opp.pts || 0;
      opp.pts = Math.max(0, opts + (win ? -4 : (draw ? 1 : 6)));
      if (!win && !draw) { opp.wins = (opp.wins || 0) + 1; }
    }
    md.matches.unshift({ ts: Date.now(), me: s.plaza.clubId, opp: rec.oppId || '', gf: rec.gf || 0, ga: rec.ga || 0, res: win ? 'W' : (draw ? 'D' : 'L') });
    if (md.matches.length > 60) { md.matches.length = 60; }
    mockWrite(md);
    var ranked = mockRanks(md), rank = 0;
    for (i = 0; i < ranked.length; i++) { if (ranked[i].id === me.id) { rank = ranked[i].rank; } }
    s.plaza.used = d.used;
    s.plaza.rank = { rank: rank, pts: me.pts, tier: PL.tierOf(me.pts).k };
    return Promise.resolve({ ok: true, mode: 'local', result: win ? 'W' : (draw ? 'D' : 'L'),
      daily: { used: s.plaza.used, limit: PL.DAILY_LIMIT, left: Math.max(0, PL.DAILY_LIMIT - s.plaza.used) },
      rank: s.plaza.rank, points: pts });
  };
  /* 방어 성공 보상 수령 — 하루 1회 */
  PL.claimDefense = function (st) {
    var s = V.ensure(st), day = todayKey();
    if (!s) { return Promise.resolve({ ok: false, error: 'NO_STATE' }); }
    if (s.plaza.defClaim === day) { return Promise.resolve({ ok: false, error: 'ALREADY', gold: 0 }); }
    if (PL.mode(st) === 'remote') {
      return req(st, 'POST', '/api/defense/claim', { clubId: s.plaza.clubId, token: s.plaza.token }).then(function (j) {
        s.plaza.defClaim = day;
        return { ok: true, mode: 'remote', gold: j.gold || PL.DEFENSE_REWARD, defenses: j.defenses || 0 };
      });
    }
    var md = seedMock(mockRead()), i, me = null;
    for (i = 0; i < md.clubs.length; i++) { if (md.clubs[i].id === s.plaza.clubId) { me = md.clubs[i]; } }
    if (!me) { return Promise.resolve({ ok: false, error: 'NOT_REGISTERED' }); }
    s.plaza.defClaim = day;
    return Promise.resolve({ ok: true, mode: 'local', gold: PL.DEFENSE_REWARD, defenses: Math.max(1, me.wins || 0) });
  };
  /* 랭킹표 — 서버가 있으면 서버 순위, 없으면 목 순위 */
  PL.ranking = function (st) {
    var s = V.ensure(st);
    if (PL.mode(st) === 'remote') {
      return req(st, 'GET', '/api/ranking').then(function (j) { return { ok: true, mode: 'remote', rows: j.rows || [], season: j.season || null }; });
    }
    var md = seedMock(mockRead()), list = mockRanks(md), rows = [], i;
    for (i = 0; i < list.length && i < 10; i++) {
      rows.push({ rank: list[i].rank, name: list[i].name, pts: list[i].pts || 0, tier: PL.tierOf(list[i].pts).k, me: list[i].id === s.plaza.clubId });
    }
    return Promise.resolve({ ok: true, mode: 'local', rows: rows, season: null });
  };
})(typeof window !== 'undefined' ? window : this);
