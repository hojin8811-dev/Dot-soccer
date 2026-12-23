/*! 꼬마일레븐 FC v27 — 게임 데이터 · 선수 생성 · 픽셀 아트 (data.js) */
(function (global) {
  'use strict';

  var DS = global.DS || (global.DS = {});

  /* ─────────────────────────  v140 — 기능 스위치  ─────────────────────────
     부가 시스템 3종을 UI·게임 루프에서 감춘다. 세이브의 데이터(사기·교본·조각·
     각성 필드)는 지우지 않아 옛 세이브도 그대로 열리고, 값만 보이지 않는다.
     다시 열고 싶으면 이 값만 true 로 바꾸면 된다(코드 곳곳이 이 스위치를 읽는다). */
  DS.FEATURES = {
    morale: false,        /* ① 사기(라커룸 분위기) · 베테랑 멘토링(플레잉 코치) */
    tacticsLab: false,    /* ② 전술 연구소 — 훈련 교본 · 전술 조각 · 패시브 24종 */
    awakening: false,     /* ③ 각성(한계 돌파) — 각성 코어 */
    form: false           /* ④ v192 — 선수 폼/기복/폼 드라마 제거(세이브 p.form 은 호환용으로 보존, 판정·UI 미사용) */
  };
  DS.FEATURES_ON = function (k) { return !!(DS.FEATURES && DS.FEATURES[k]); };

  /* ─────────────────────────  기본 유틸  ───────────────────────── */
  function rnd(n) { return Math.floor(Math.random() * n); }
  function range(a, b) { return a + Math.random() * (b - a); }
  function irange(a, b) { return a + rnd(b - a + 1); }
  function pick(arr) { return arr[rnd(arr.length)]; }
  function clamp(v, a, b) { return v < a ? a : (v > b ? b : v); }
  function chance(p) { return Math.random() < p; }
  function fmt(n) { return String(Math.round(n)).replace(/\B(?=(\d{3})+(?!\d))/g, ','); }

  function hasJong(word) {
    if (!word) { return false; }
    var c = word.charCodeAt(word.length - 1);
    if (c < 0xac00 || c > 0xd7a3) { return false; }
    return ((c - 0xac00) % 28) !== 0;
  }
  function josa(word, pair) {
    var parts = pair.split('/');
    var tail = parts.length > 1 ? (hasJong(word) ? parts[0] : parts[1]) : parts[0];
    return word + tail;
  }
  function shuffle(arr) {
    var a = arr.slice(), i, j, t;
    for (i = a.length - 1; i > 0; i--) {
      j = rnd(i + 1); t = a[i]; a[i] = a[j]; a[j] = t;
    }
    return a;
  }

  DS.util = {
    rnd: rnd, range: range, irange: irange, pick: pick, clamp: clamp,
    chance: chance, fmt: fmt, hasJong: hasJong, josa: josa, shuffle: shuffle
  };

  /* ─────────────────────────  등급  ───────────────────────── */
  var RARITY = {
    dong:   { key: 'dong',   name: '동',     en: 'BRONZE', color: '#3478c6', light: '#bad6ff', stars: 2, base: [3, 5] },
    eun:    { key: 'eun',    name: '은',     en: 'SILVER', color: '#7d8b99', light: '#dbe4ed', stars: 3, base: [4, 6] },
    geum:   { key: 'geum',   name: '금',     en: 'GOLD',   color: '#c1911b', light: '#ffe7a4', stars: 4, base: [5, 7] },
    legend: { key: 'legend', name: '레전드', en: 'LEGEND', color: '#8248bf', light: '#e6d0ff', stars: 5, base: [6, 9] }
  };
  var RARITY_ORDER = ['dong', 'eun', 'geum', 'legend'];
  DS.RARITY = RARITY;
  DS.RARITY_ORDER = RARITY_ORDER;

  /* ─────────────────────────  포지션 (현대 13종)  ───────────────────────── */
  /* group: GK / DF / MF / FW, line: 0(골키퍼)~3(최전방), w: 평가 가중치 */
  var POS = {
    GK:  { key: 'GK',  name: '골키퍼',        short: 'GK',  group: 'GK', line: 0, color: '#2f6f9e', w: { s: 0.20, t: 0.22, p: 0.58 } },
    CB:  { key: 'CB',  name: '센터백',        short: 'CB',  group: 'DF', line: 1, color: '#2f6fbf', w: { s: 0.26, t: 0.26, p: 0.48 } },
    LB:  { key: 'LB',  name: '레프트백',      short: 'LB',  group: 'DF', line: 1, color: '#3a7ac8', w: { s: 0.40, t: 0.30, p: 0.30 } },
    RB:  { key: 'RB',  name: '라이트백',      short: 'RB',  group: 'DF', line: 1, color: '#3a7ac8', w: { s: 0.40, t: 0.30, p: 0.30 } },
    LWB: { key: 'LWB', name: '레프트 윙백',   short: 'LWB', group: 'DF', line: 1, color: '#4a86d4', w: { s: 0.46, t: 0.32, p: 0.22 } },
    RWB: { key: 'RWB', name: '라이트 윙백',   short: 'RWB', group: 'DF', line: 1, color: '#4a86d4', w: { s: 0.46, t: 0.32, p: 0.22 } },
    DM:  { key: 'DM',  name: '수비형 미드필더', short: 'DM', group: 'MF', line: 2, color: '#2f8f62', w: { s: 0.26, t: 0.36, p: 0.38 } },
    CM:  { key: 'CM',  name: '중앙 미드필더',  short: 'CM',  group: 'MF', line: 2, color: '#2f8f4a', w: { s: 0.30, t: 0.46, p: 0.24 } },
    AM:  { key: 'AM',  name: '공격형 미드필더', short: 'AM', group: 'MF', line: 2, color: '#43a34f', w: { s: 0.30, t: 0.56, p: 0.14 } },
    LWF: { key: 'LWF', name: '레프트 윙포워드', short: 'LWF', group: 'FW', line: 3, color: '#b93c2c', w: { s: 0.44, t: 0.40, p: 0.16 } },
    RWF: { key: 'RWF', name: '라이트 윙포워드', short: 'RWF', group: 'FW', line: 3, color: '#b93c2c', w: { s: 0.44, t: 0.40, p: 0.16 } },
    CF:  { key: 'CF',  name: '센터포워드',    short: 'CF',  group: 'FW', line: 3, color: '#d1482f', w: { s: 0.28, t: 0.52, p: 0.20 } },
    ST:  { key: 'ST',  name: '스트라이커',    short: 'ST',  group: 'FW', line: 3, color: '#c23428', w: { s: 0.34, t: 0.42, p: 0.24 } }
  };
  var POS_ORDER = ['GK', 'CB', 'LB', 'RB', 'LWB', 'RWB', 'DM', 'CM', 'AM', 'LWF', 'RWF', 'CF', 'ST'];
  var POS_LIST = POS_ORDER;
  DS.POS = POS;
  DS.POS_ORDER = POS_ORDER;
  DS.POS_LIST = POS_LIST;
  function posGroup(code) { return (POS[code] || POS.CM).group; }
  DS.posGroup = posGroup;
  DS.posName = function (code) { return POS[code] ? POS[code].name : code; };

  /* 포지션 적성 배치 (미니 피치 위 좌표 %, 위 = 상대 골대) */
  /* 적성 피치맵: 13 포지션, 좌우 완전 대칭 (위 = 상대 골대)
     중앙축 x=50 한 줄: AM → DM → GK (DM은 CM 두 자리 뒤쪽 정중앙)
     좌우 2자리: CM(좌 37 / 우 63), CB(좌 38 / 우 62) — 좌표는 왼쪽 자리 기준,
     오른쪽 자리는 슬롯 side:'R'로 x를 100 기준 뒤집어 그린다
     윙백(LWB/RWB)은 하프라인(y=50) 위 — CM(y=40)과 DM(y=56) 사이 중앙선에 걸친다
     좌우 날개: ST/CF · LWF/RWF · LB/RB 는 x=50 기준 정대칭 */
  var APT_LAYOUT = {
    ST:  { x: 41, y: 11 }, CF: { x: 59, y: 11 },
    LWF: { x: 11, y: 25 }, AM: { x: 50, y: 25 }, RWF: { x: 89, y: 25 },
    LWB: { x: 7,  y: 50 }, CM: { x: 37, y: 40 }, RWB: { x: 93, y: 50 },
    DM:  { x: 50, y: 56 },
    LB:  { x: 17, y: 71 }, CB: { x: 38, y: 71 }, RB: { x: 83, y: 71 },
    GK:  { x: 50, y: 87 }
  };
  DS.APT_LAYOUT = APT_LAYOUT;
  /* 피치맵 표시 슬롯(15개) — CM·CB는 좌우 한 자리씩 두 번 그린다.
     포지션 목록(APT_LIST)은 13종 그대로 두고 표시용으로만 2자리를 만든다. */
  var APT_MAP_SLOTS = [
    { code: 'ST' }, { code: 'CF' },
    { code: 'LWF' }, { code: 'AM' }, { code: 'RWF' },
    { code: 'LWB' }, { code: 'CM', side: 'L' }, { code: 'CM', side: 'R' }, { code: 'RWB' },
    { code: 'DM' },
    { code: 'LB' }, { code: 'CB', side: 'L' }, { code: 'CB', side: 'R' }, { code: 'RB' },
    { code: 'GK' }
  ];
  DS.APT_MAP_SLOTS = APT_MAP_SLOTS;
  var APT_LIST = POS_ORDER.slice();
  var APT_NEAR = {
    GK:  ['CB'],
    CB:  ['DM', 'LB', 'RB'],
    LB:  ['LWB', 'CB', 'CM'],
    RB:  ['RWB', 'CB', 'CM'],
    LWB: ['LB', 'LWF', 'CM'],
    RWB: ['RB', 'RWF', 'CM'],
    DM:  ['CM', 'CB'],
    CM:  ['DM', 'AM', 'LB'],
    AM:  ['CM', 'CF', 'LWF', 'RWF'],
    LWF: ['LWB', 'AM', 'CF', 'RWF'],
    RWF: ['RWB', 'AM', 'CF', 'LWF'],
    CF:  ['ST', 'AM', 'LWF', 'RWF'],
    ST:  ['CF', 'LWF', 'RWF']
  };
  DS.APT_LIST = APT_LIST;
  DS.APT_NEAR = APT_NEAR;

  /* ─────────────────────────  주발 (왼발 · 오른발 · 양발)  ───────────────────────── */
  /* 왼쪽 측면(LB·LWB·LWF)은 왼발잡이, 오른쪽 측면(RB·RWB·RWF)은 오른발잡이에게
     적성 보너스를 준다. 반대쪽은 감점하되 인버티드 윙어(RWF·LWF)만 -1로 살짝 허용. */
  var FOOT_LIST = ['왼발', '오른발', '양발'];
  var FOOT_COLOR = { '왼발': '#2f6fbf', '오른발': '#b93c2c', '양발': '#4d7a2a' };
  var FOOT_SIDE = { LB: 'L', LWB: 'L', LWF: 'L', RB: 'R', RWB: 'R', RWF: 'R' };
  DS.FOOT_LIST = FOOT_LIST;
  DS.FOOT_COLOR = FOOT_COLOR;
  DS.FOOT_SIDE = FOOT_SIDE;
  DS.footColor = function (f) { return FOOT_COLOR[f] || '#4d7a2a'; };

  function footAdjust(foot, code) {
    var side = FOOT_SIDE[code];
    if (!side) { return 0; }
    if (foot === '양발') { return 1; }
    if (foot === '왼발') { return side === 'L' ? 2 : (code === 'RWF' ? -1 : -2); }
    if (foot === '오른발') { return side === 'R' ? 2 : (code === 'LWF' ? -1 : -2); }
    return 0;
  }
  DS.footAdjust = footAdjust;

  /* 좌우 같은 줄 쌍 — 주발이 왼발이면 왼쪽 값이 오른쪽보다 항상 크거나 같게, 오른발이면 그 반대.
     어울리지 않는 반대쪽만 내리고, 주 포지션·같은 쪽 값은 건드리지 않는다.
     v51 — keep(현재 포지션)이 그 쌍에 있으면 건너뛴다. 돈을 내고(포지션 변경) 바꾼 포지션 적성 9를
     세이브 재로드 때 주발 규칙이 2로 되돌려 버리던 문제를 막는다. */
  var SIDE_PAIRS = [['LB', 'RB'], ['LWB', 'RWB'], ['LWF', 'RWF']];
  /* v54 — 외발(왼발/오른발)은 반대쪽 측면이 주 발 쪽보다 **항상 2점 이상 낮다**.
     유저 지시: "왼쪽, 오른쪽 두 개 다 막 9점 이렇게 나오는 애들이 있는데, 왼발이면 왼쪽에 9점,
     오른쪽에 7점 뭐 이런 식으로". 양발만 좌우 9~10이 함께 나올 수 있다.
     · keep(포지션 변경으로 바꾼 자리)이 그 쌍에 있으면 손대지 않는다 — 구매한 적성을 지킨다.
     · own(주 포지션)이 반대쪽(주 발이 아닌 쪽)이면 그 자리를 7 밑으로 떨어뜨리지 않는다.
       대신 주 발 쪽을 올려(최대 9) 차이를 만든다 — 왼발 오른쪽 윙어 = 왼쪽 9 · 오른쪽 7. */
  function enforceFootOrder(apt, foot, keep, own) {
    if (!apt || foot === '양발') { return apt; }
    var i, a, b, va, vb, main, wrong, tgt;
    for (i = 0; i < SIDE_PAIRS.length; i++) {
      a = SIDE_PAIRS[i][0]; b = SIDE_PAIRS[i][1];
      if (keep && (a === keep || b === keep)) { continue; }
      main = foot === '왼발' ? a : b;
      wrong = foot === '왼발' ? b : a;
      va = apt[main] || 1; vb = apt[wrong] || 1;
      if (vb <= va - 2) { continue; }
      tgt = va - 2;
      if (own === wrong && tgt < 7) {
        apt[main] = clamp(Math.min(9, Math.max(va, 9)), 1, 9);
        tgt = Math.min(apt[main] - 2, 7);
      }
      apt[wrong] = clamp(tgt, 1, 9);
    }
    return apt;
  }
  DS.enforceFootOrder = enforceFootOrder;

  /* 새 선수 — 주 포지션에 맞춰 왼발/오른발을 뽑는다 (중앙·GK는 현실 비율 68/22/10) */
  function pickFoot(pos) {
    var r = Math.random();
    if (FOOT_SIDE[pos] === 'L') { return r < 0.72 ? '왼발' : (r < 0.90 ? '양발' : '오른발'); }
    if (FOOT_SIDE[pos] === 'R') { return r < 0.72 ? '오른발' : (r < 0.90 ? '양발' : '왼발'); }
    return r < 0.68 ? '오른발' : (r < 0.90 ? '왼발' : '양발');
  }
  DS.pickFoot = pickFoot;

  function footSeed(str) {
    var h = 2166136261, i, s = String(str || '');
    for (i = 0; i < s.length; i++) { h ^= s.charCodeAt(i); h = (h * 16777619) >>> 0; }
    return (h >>> 0) / 4294967296;
  }
  /* 기존 세이브 마이그레이션 — id+이름 시드로 결정적 배정(새로고침해도 주발이 바뀌지 않는다).
     측면 선수는 주 발/양발만 — 주 포지션 적성과 주발이 어긋나 보이지 않게 한다. */
  DS.ensureFoot = function (p) {
    if (!p) { return '오른발'; }
    if (FOOT_LIST.indexOf(p.foot) >= 0) { return p.foot; }
    var pos = POS[p.pos] ? p.pos : 'CM';
    var r = footSeed((p.id || '') + '|' + (p.name || '') + '|foot');
    var foot;
    if (FOOT_SIDE[pos] === 'L') { foot = r < 0.82 ? '왼발' : '양발'; }
    else if (FOOT_SIDE[pos] === 'R') { foot = r < 0.82 ? '오른발' : '양발'; }
    else { foot = r < 0.68 ? '오른발' : (r < 0.90 ? '왼발' : '양발'); }
    p.foot = foot;
    if (p.apt) {
      var i, code;
      for (i = 0; i < APT_LIST.length; i++) {
        code = APT_LIST[i];
        if (!FOOT_SIDE[code]) { continue; }
        p.apt[code] = clamp((p.apt[code] || 1) + footAdjust(foot, code), 1, 9);
      }
      enforceFootOrder(p.apt, foot, p.pos);
    }
    return foot;
  };

  /* ─────────────────────────  포메이션 (현대 8종)  ───────────────────────── */
  /* x: 0(왼쪽)~100(오른쪽), y: 0(상대 골대)~100(우리 골대) / k: ☆ 핵심 자리 */
  /* press: 압박 강도, line: 수비 라인 높이, width: 공격 폭, tempo: 템포 */
  var FORMATIONS = {
    '4-2-3-1': {
      name: '4-2-3-1', tag: '게겐프레싱', desc: '두 줄 압박 · 즉시 탈취', key: 4,
      metrics: { press: 88, line: 78, width: 62, tempo: 84 },
      slots: [
        { pos: 'GK',  role: 'GK',  x: 50, y: 93 },
        { pos: 'LB',  role: 'LB',  x: 12, y: 76 },
        { pos: 'CB',  role: 'CB',  x: 36, y: 80, k: true },
        { pos: 'CB',  role: 'CB',  x: 64, y: 80 },
        { pos: 'RB',  role: 'RB',  x: 88, y: 76 },
        { pos: 'DM',  role: 'DM',  x: 34, y: 60, k: true },
        { pos: 'DM',  role: 'DM',  x: 66, y: 60 },
        { pos: 'LWF', role: 'LWF', x: 16, y: 38 },
        { pos: 'AM',  role: 'AM',  x: 50, y: 36, k: true },
        { pos: 'RWF', role: 'RWF', x: 84, y: 38 },
        { pos: 'ST',  role: 'ST',  x: 50, y: 17, k: true }
      ]
    },
    '3-4-2-1': {
      name: '3-4-2-1', tag: '윙백 오버래핑', desc: '스리백 · 측면 수적 우위', key: 3,
      metrics: { press: 74, line: 68, width: 90, tempo: 78 },
      slots: [
        { pos: 'GK',  role: 'GK',  x: 50, y: 93 },
        { pos: 'CB',  role: 'CB',  x: 26, y: 80 },
        { pos: 'CB',  role: 'CB',  x: 50, y: 82, k: true },
        { pos: 'CB',  role: 'CB',  x: 74, y: 80 },
        { pos: 'LWB', role: 'LWB', x: 7,  y: 56, k: true },
        { pos: 'CM',  role: 'CM',  x: 34, y: 58 },
        { pos: 'CM',  role: 'CM',  x: 66, y: 58 },
        { pos: 'RWB', role: 'RWB', x: 93, y: 56, k: true },
        { pos: 'AM',  role: 'AM',  x: 33, y: 34 },
        { pos: 'AM',  role: 'AM',  x: 67, y: 34 },
        { pos: 'ST',  role: 'ST',  x: 50, y: 17, k: true }
      ]
    },
    '4-3-3': {
      name: '4-3-3', tag: '폴스 나인', desc: '최전방 내려오며 중원 창출', key: 3,
      metrics: { press: 70, line: 66, width: 78, tempo: 76 },
      slots: [
        { pos: 'GK',  role: 'GK',  x: 50, y: 93 },
        { pos: 'LB',  role: 'LB',  x: 12, y: 75 },
        { pos: 'CB',  role: 'CB',  x: 36, y: 79 },
        { pos: 'CB',  role: 'CB',  x: 64, y: 79, k: true },
        { pos: 'RB',  role: 'RB',  x: 88, y: 75 },
        { pos: 'DM',  role: 'DM',  x: 50, y: 62, k: true },
        { pos: 'CM',  role: 'CM',  x: 28, y: 52 },
        { pos: 'CM',  role: 'CM',  x: 72, y: 52 },
        { pos: 'LWF', role: 'LWF', x: 18, y: 28 },
        { pos: 'CF',  role: 'CF',  x: 50, y: 24, k: true },
        { pos: 'RWF', role: 'RWF', x: 82, y: 28 }
      ]
    },
    '4-1-4-1': {
      name: '4-1-4-1', tag: '원볼란치', desc: '홀딩 미드필더가 전방 보호', key: 3,
      metrics: { press: 62, line: 58, width: 74, tempo: 64 },
      slots: [
        { pos: 'GK',  role: 'GK',  x: 50, y: 93 },
        { pos: 'LB',  role: 'LB',  x: 12, y: 76 },
        { pos: 'CB',  role: 'CB',  x: 36, y: 80 },
        { pos: 'CB',  role: 'CB',  x: 64, y: 80 },
        { pos: 'RB',  role: 'RB',  x: 88, y: 76 },
        { pos: 'DM',  role: 'DM',  x: 50, y: 64, k: true },
        { pos: 'LWF', role: 'LWF', x: 12, y: 44 },
        { pos: 'AM',  role: 'AM',  x: 40, y: 36 },
        { pos: 'CM',  role: 'CM',  x: 60, y: 48 },
        { pos: 'RWF', role: 'RWF', x: 88, y: 44 },
        { pos: 'ST',  role: 'ST',  x: 50, y: 19, k: true }
      ]
    },
    '4-4-2': {
      name: '4-4-2', tag: '다이아몬드', desc: '중앙 다이아몬드 · 정면 돌파', key: 4,
      metrics: { press: 66, line: 62, width: 46, tempo: 70 },
      slots: [
        { pos: 'GK',  role: 'GK',  x: 50, y: 93 },
        { pos: 'LB',  role: 'LB',  x: 12, y: 76 },
        { pos: 'CB',  role: 'CB',  x: 36, y: 80 },
        { pos: 'CB',  role: 'CB',  x: 64, y: 80, k: true },
        { pos: 'RB',  role: 'RB',  x: 88, y: 76 },
        { pos: 'DM',  role: 'DM',  x: 50, y: 64 },
        { pos: 'CM',  role: 'CM',  x: 26, y: 50 },
        { pos: 'CM',  role: 'CM',  x: 74, y: 50 },
        { pos: 'AM',  role: 'AM',  x: 50, y: 36, k: true },
        { pos: 'ST',  role: 'ST',  x: 40, y: 16 },
        { pos: 'CF',  role: 'CF',  x: 62, y: 24, k: true }
      ]
    },
    '3-5-2': {
      name: '3-5-2', tag: '투톱 압박', desc: '투톱이 수비수를 물고 늘어짐', key: 3,
      metrics: { press: 84, line: 70, width: 66, tempo: 80 },
      slots: [
        { pos: 'GK',  role: 'GK',  x: 50, y: 93 },
        { pos: 'CB',  role: 'CB',  x: 26, y: 80 },
        { pos: 'CB',  role: 'CB',  x: 50, y: 82, k: true },
        { pos: 'CB',  role: 'CB',  x: 74, y: 80 },
        { pos: 'LWB', role: 'LWB', x: 8,  y: 58 },
        { pos: 'DM',  role: 'DM',  x: 38, y: 60 },
        { pos: 'CM',  role: 'CM',  x: 50, y: 48 },
        { pos: 'DM',  role: 'DM',  x: 62, y: 60 },
        { pos: 'RWB', role: 'RWB', x: 92, y: 58 },
        { pos: 'ST',  role: 'ST',  x: 40, y: 17, k: true },
        { pos: 'CF',  role: 'CF',  x: 60, y: 26 }
      ]
    },
    '5-3-2': {
      name: '5-3-2', tag: '카운터', desc: '다섯 수비 → 한 번의 역습', key: 5,
      metrics: { press: 44, line: 40, width: 60, tempo: 58 },
      slots: [
        { pos: 'GK',  role: 'GK',  x: 50, y: 93 },
        { pos: 'LWB', role: 'LWB', x: 8,  y: 70 },
        { pos: 'CB',  role: 'CB',  x: 18, y: 82 },
        { pos: 'CB',  role: 'CB',  x: 50, y: 82, k: true },
        { pos: 'CB',  role: 'CB',  x: 82, y: 82 },
        { pos: 'RWB', role: 'RWB', x: 92, y: 70 },
        { pos: 'CM',  role: 'CM',  x: 26, y: 50 },
        { pos: 'DM',  role: 'DM',  x: 50, y: 58, k: true },
        { pos: 'CM',  role: 'CM',  x: 74, y: 50 },
        { pos: 'ST',  role: 'ST',  x: 40, y: 20, k: true },
        { pos: 'CF',  role: 'CF',  x: 60, y: 28 }
      ]
    },
    '4-2-2-2': {
      name: '4-2-2-2', tag: '하프스페이스', desc: '두 개의 하프스페이스 침투', key: 4,
      metrics: { press: 76, line: 72, width: 58, tempo: 82 },
      slots: [
        { pos: 'GK',  role: 'GK',  x: 50, y: 93 },
        { pos: 'LB',  role: 'LB',  x: 12, y: 76 },
        { pos: 'CB',  role: 'CB',  x: 36, y: 80 },
        { pos: 'CB',  role: 'CB',  x: 64, y: 80 },
        { pos: 'RB',  role: 'RB',  x: 88, y: 76 },
        { pos: 'DM',  role: 'DM',  x: 36, y: 60 },
        { pos: 'DM',  role: 'DM',  x: 64, y: 60, k: true },
        { pos: 'AM',  role: 'AM',  x: 30, y: 38 },
        { pos: 'AM',  role: 'AM',  x: 70, y: 38, k: true },
        { pos: 'ST',  role: 'ST',  x: 40, y: 16 },
        { pos: 'CF',  role: 'CF',  x: 60, y: 26, k: true }
      ]
    }
  };

  /* ─────────────────────────  감독 전용 변칙 포메이션 (v14 · 6종)  ─────────────────────────
     정통 8종으로는 표현되지 않는 감독의 색. morph 는 경기 중 실제 대형 변형을 지시한다.
       boxMid  : 공격 시 DM·풀백이 중앙 박스 미드필더로 좁혀 들어온다
       wbUp    : 윙백이 하프라인을 넘어 최전방까지 오버래핑
       diamond : 2선이 다이아몬드로 모이고 투톱과 연결
       fbIn    : 풀백이 인버티드로 중원에 합류
       wingHigh: 윙어가 터치라인을 붙잡고 최전방 유지 */
  FORMATIONS['3-2-4-1'] = {
    name: '3-2-4-1', tag: '박스 미드필더', desc: '공격 시 DM·윙백이 중앙 4각으로', key: 3, anom: true,
    morph: { boxMid: 1, wbUp: 1 },
    metrics: { press: 82, line: 76, width: 58, tempo: 82 },
    slots: [
      { pos: 'GK',  role: 'GK',  x: 50, y: 93 },
      { pos: 'CB',  role: 'CB',  x: 26, y: 81 },
      { pos: 'CB',  role: 'CB',  x: 50, y: 82, k: true },
      { pos: 'CB',  role: 'CB',  x: 74, y: 81 },
      { pos: 'DM',  role: 'DM',  x: 38, y: 62, k: true },
      { pos: 'DM',  role: 'DM',  x: 62, y: 62 },
      { pos: 'LWB', role: 'LWB', x: 12, y: 44 },
      { pos: 'AM',  role: 'AM',  x: 34, y: 36 },
      { pos: 'AM',  role: 'AM',  x: 66, y: 36, k: true },
      { pos: 'RWB', role: 'RWB', x: 88, y: 44 },
      { pos: 'ST',  role: 'ST',  x: 50, y: 16, k: true }
    ]
  };
  FORMATIONS['3-4-1-2'] = {
    name: '3-4-1-2', tag: '더블 볼란테', desc: '두 명의 6번이 전방을 보호', key: 3, anom: true,
    morph: { boxMid: 0.8, wbUp: 1 },
    metrics: { press: 70, line: 64, width: 66, tempo: 72 },
    slots: [
      { pos: 'GK',  role: 'GK',  x: 50, y: 93 },
      { pos: 'CB',  role: 'CB',  x: 26, y: 81 },
      { pos: 'CB',  role: 'CB',  x: 50, y: 82, k: true },
      { pos: 'CB',  role: 'CB',  x: 74, y: 81 },
      { pos: 'LWB', role: 'LWB', x: 8,  y: 58 },
      { pos: 'DM',  role: 'DM',  x: 34, y: 62, k: true },
      { pos: 'DM',  role: 'DM',  x: 66, y: 62 },
      { pos: 'RWB', role: 'RWB', x: 92, y: 58 },
      { pos: 'AM',  role: 'AM',  x: 50, y: 36, k: true },
      { pos: 'ST',  role: 'ST',  x: 40, y: 16 },
      { pos: 'CF',  role: 'CF',  x: 62, y: 23 }
    ]
  };
  FORMATIONS['4-1-3-2'] = {
    name: '4-1-3-2', tag: '전방 다이아', desc: '2선 다이아몬드 · 투톱 연결', key: 4, anom: true,
    morph: { diamond: 1, fbIn: 0.6 },
    metrics: { press: 72, line: 68, width: 50, tempo: 76 },
    slots: [
      { pos: 'GK',  role: 'GK',  x: 50, y: 93 },
      { pos: 'LB',  role: 'LB',  x: 12, y: 76 },
      { pos: 'CB',  role: 'CB',  x: 36, y: 80 },
      { pos: 'CB',  role: 'CB',  x: 64, y: 80, k: true },
      { pos: 'RB',  role: 'RB',  x: 88, y: 76 },
      { pos: 'DM',  role: 'DM',  x: 50, y: 64, k: true },
      { pos: 'LWF', role: 'LWF', x: 18, y: 46 },
      { pos: 'AM',  role: 'AM',  x: 50, y: 40, k: true },
      { pos: 'RWF', role: 'RWF', x: 82, y: 46 },
      { pos: 'ST',  role: 'ST',  x: 40, y: 16 },
      { pos: 'CF',  role: 'CF',  x: 60, y: 26, k: true }
    ]
  };
  FORMATIONS['5-2-2-1'] = {
    name: '5-2-2-1', tag: '더블 10번', desc: '두 명의 10번이 하프스페이스 점령', key: 5, anom: true,
    morph: { wbUp: 1, boxMid: 0.6 },
    metrics: { press: 58, line: 52, width: 64, tempo: 66 },
    slots: [
      { pos: 'GK',  role: 'GK',  x: 50, y: 93 },
      { pos: 'LWB', role: 'LWB', x: 8,  y: 70 },
      { pos: 'CB',  role: 'CB',  x: 18, y: 82 },
      { pos: 'CB',  role: 'CB',  x: 50, y: 82, k: true },
      { pos: 'CB',  role: 'CB',  x: 82, y: 82 },
      { pos: 'RWB', role: 'RWB', x: 92, y: 70 },
      { pos: 'DM',  role: 'DM',  x: 34, y: 62 },
      { pos: 'DM',  role: 'DM',  x: 66, y: 62, k: true },
      { pos: 'AM',  role: 'AM',  x: 36, y: 38 },
      { pos: 'AM',  role: 'AM',  x: 64, y: 38, k: true },
      { pos: 'ST',  role: 'ST',  x: 50, y: 16 }
    ]
  };
  FORMATIONS['3-3-1-3'] = {
    name: '3-3-1-3', tag: '비엘사식 초공격', desc: '세 명 최전방 · 전원 전진', key: 3, anom: true,
    morph: { wingHigh: 1 },
    metrics: { press: 94, line: 88, width: 84, tempo: 92 },
    slots: [
      { pos: 'GK',  role: 'GK',  x: 50, y: 93 },
      { pos: 'CB',  role: 'CB',  x: 26, y: 80 },
      { pos: 'CB',  role: 'CB',  x: 50, y: 82, k: true },
      { pos: 'CB',  role: 'CB',  x: 74, y: 80 },
      { pos: 'CM',  role: 'CM',  x: 30, y: 58 },
      { pos: 'DM',  role: 'DM',  x: 50, y: 62, k: true },
      { pos: 'CM',  role: 'CM',  x: 70, y: 58 },
      { pos: 'AM',  role: 'AM',  x: 50, y: 36 },
      { pos: 'LWF', role: 'LWF', x: 18, y: 22 },
      { pos: 'ST',  role: 'ST',  x: 50, y: 15, k: true },
      { pos: 'RWF', role: 'RWF', x: 82, y: 22 }
    ]
  };
  FORMATIONS['4-2-4'] = {
    name: '4-2-4', tag: '클래식 초공격', desc: '윙 2 + 투톱 · 측면 폭주', key: 4, anom: true,
    morph: { wingHigh: 1, fbIn: 0.2 },
    metrics: { press: 80, line: 74, width: 96, tempo: 88 },
    slots: [
      { pos: 'GK',  role: 'GK',  x: 50, y: 93 },
      { pos: 'LB',  role: 'LB',  x: 12, y: 78 },
      { pos: 'CB',  role: 'CB',  x: 36, y: 82 },
      { pos: 'CB',  role: 'CB',  x: 64, y: 82, k: true },
      { pos: 'RB',  role: 'RB',  x: 88, y: 78 },
      { pos: 'CM',  role: 'CM',  x: 36, y: 58 },
      { pos: 'CM',  role: 'CM',  x: 64, y: 58, k: true },
      { pos: 'LWF', role: 'LWF', x: 12, y: 28 },
      { pos: 'ST',  role: 'ST',  x: 40, y: 15, k: true },
      { pos: 'CF',  role: 'CF',  x: 60, y: 25 },
      { pos: 'RWF', role: 'RWF', x: 88, y: 28 }
    ]
  };

  DS.FORMATIONS = FORMATIONS;
  /* ═══════════════════════════════════════════════════════════════════════════
     v60 ④ — 포메이션 세분화 (호진님 추가 지시)
       "442도 st.2 cm.2 dm.2 cb.2 lb.1 rb.1 이렇게랑 st.2 am.2 dm.2 cb.2 wlb.1 wrb.1 이렇게 세분화"
       "442 뿐만이 아니라 모든 포메이션에 특화"
     → 가족(4-4-2 · 4-3-3 · 4-2-3-1 · 3-5-2 · 5-3-2 · 4-1-4-1 · 4-2-2-2 · 3-4-2-1 · 변칙)마다
       **포지션 구성이 분명히 다른 변형 2종**을 두고, 각 변형은 고유 전술 특화(metrics)를 갖는다.
       키 규칙: 같은 가족 안에서 `-D`(수비형 · 더블 볼란치/풀백) · `-W`(공격형 · 윙백/공미/투톱).
     ═══════════════════════════════════════════════════════════════════════════ */
  /* v79 — 호진님 "전수조사해서 고쳐": 42종 포메이션 전수 계측 결과
     · 마이팀 전술판은 원근 투영(sqPt)이라 **세로(x=폭)는 1.36~2.5px/단위로 압축**되고
       가로(y=깊이)는 4.2px/단위다. 토큰 지름 43px 를 비우려면
       같은 줄은 Δx≥32(앞)~17(뒤), 앞뒤 줄은 Δy≥11 이 필요하다.
     · 그래서 ① 깊이 줄(y)을 11~12 단위씩 벌리고 ② 폭(x)을 넓게 펼쳤다.
     · 옛 좌표: CB 36/64 · DM 38/62 · ST 38/62 는 24~28 차이라 앞쪽에서 33px 밖에 안 벌어졌다. */
  /* v128 — 변형 포메이션 좌표 전면 재계산 (호진님: "이게 무슨 포메지?")
     v79 좌표표는 **같은 포지션이 여럿일 때만** 좌우로 펴고, 포지션마다 고정 x·y 를 썼다. 그래서 변형 대형에서
       · `AM(50,36)` 과 `CF(50,27)` 처럼 **서로 다른 포지션이 같은 세로줄에 겹쳐** 토큰이 포개지고,
       · 한 명뿐인 `ST` 가 늘 x=32 로 치우쳐 투톱이 비대칭으로 보이고,
       · 윙백(LWB 6,63)과 윙어(LWF 8,30)가 같은 터치라인에 세로로 붙어 4-2-4처럼 읽혔다.
     v128 은 spec(포지션 11개)을 **깊이 줄(band)** 로 묶어 각 줄 안에서 좌→우로 고르게 펴고,
     깊이 줄 사이 간격을 최소 11단위(토큰 43px 기준) 이상 벌린다. 두 톱(ST+CF)은 대각으로 나눈다.
     결과: 어떤 변형이든 **spec 그대로의 대형**이 피치에 보이고 토큰이 겹치지 않는다. */
  var POS_Y = { GK: 94, LB: 70, RB: 70, LWB: 64, RWB: 64, CB: 83, DM: 58, CM: 46, AM: 35, LWF: 28, RWF: 28, ST: 12, CF: 23 };
  /* 측면 포지션은 자기 터치라인에 — 화면 왼쪽(x 작음)이 L, 오른쪽이 R */
  var WIDE_X = { LB: 10, LWB: 10, LWF: 7, RB: 90, RWB: 90, RWF: 93 };
  /* 중앙 포지션이 n명일 때 좌→우 좌표. 3 CB 는 18·50·82 로 펴고, 3 CM·AM 은 22·50·78 */
  var CENTER_X = {
    CB: { 1: [50], 2: [38, 62], 3: [18, 50, 82] },
    DM: { 1: [50], 2: [33, 67], 3: [26, 50, 74] },
    CM: { 1: [50], 2: [26, 74], 3: [22, 50, 78] },
    AM: { 1: [50], 2: [32, 68], 3: [22, 50, 78] },
    ST: { 1: [50], 2: [38, 62] },
    CF: { 1: [50], 2: [38, 62] }
  };
  /* 포지션 코드 배열 → 슬롯 좌표 (v128) */
  function v60Slots(spec) {
    var cnt = {}, i, p, out = [], seen = {};
    for (i = 0; i < spec.length; i++) { cnt[spec[i]] = (cnt[spec[i]] || 0) + 1; }
    for (i = 0; i < spec.length; i++) {
      p = spec[i];
      var x = 50, y = POS_Y[p] != null ? POS_Y[p] : 50;
      if (WIDE_X[p] != null) {
        x = WIDE_X[p];
      } else {
        var tbl = CENTER_X[p] || {}, n = cnt[p] || 1, k = seen[p] || 0;
        var xs = tbl[n] || tbl[1] || [50];
        x = xs[Math.min(k, xs.length - 1)];
        /* 두 톱(ST+CF)은 대각으로 나눈다 — 같은 세로줄에 서면 한 덩어리로 보인다 */
        if (p === 'ST' && cnt.ST === 1 && cnt.CF === 1) { x = 40; }
        if (p === 'CF' && cnt.ST === 1 && cnt.CF === 1) { x = 60; }
        /* 3 CB 는 가운데가 가장 깊게 — 양옆 CB 를 반 보 뒤로 */
        if (p === 'CB' && n >= 3) { y = (k === 1 ? 83 : 81); }
      }
      seen[p] = (seen[p] || 0) + 1;
      out.push({ pos: p, role: p, x: x, y: y });
    }
    /* 핵심 자리(k) — 자동 배치 가중치용. v128부터 피치에 ☆ 를 그리지 않고 `CAP` 배지를 쓴다. */
    var capIdx = [], j;
    for (j = 0; j < out.length; j++) { if (out[j].pos === 'CB' && !capIdx.length) { capIdx.push(j); } }
    for (j = 0; j < out.length; j++) { if ((out[j].pos === 'DM' || out[j].pos === 'CM' || out[j].pos === 'AM') && capIdx.length < 2) { capIdx.push(j); } }
    for (j = out.length - 1; j >= 0; j--) { if ((out[j].pos === 'ST' || out[j].pos === 'CF') && capIdx.length < 3) { capIdx.push(j); break; } }
    for (j = 0; j < capIdx.length; j++) { out[capIdx[j]].k = true; }
    return out;
  }
  /* 변형 정의 — fam: 가족 키 / kind: 'D'(수비형) 'W'(공격형) / spec: 11명 포지션 */
  var V60_VARIANTS = {
    '4-4-2D':   { fam: '4-4-2', kind: 'D', name: '4-4-2 더블DM', tag: '더블 볼란치', desc: '두 명의 6번이 수비 앞을 잠그고 투톱으로 한 번에',
      spec: ['GK', 'LB', 'CB', 'CB', 'RB', 'DM', 'DM', 'CM', 'CM', 'ST', 'CF'] },
    '4-4-2W':   { fam: '4-4-2', kind: 'W', name: '4-4-2 윙백·AM', tag: '윙백·공미', desc: '윙백이 터치라인을 타고 공미 두 명이 박스로 침투',
      spec: ['GK', 'CB', 'CB', 'LWB', 'RWB', 'DM', 'DM', 'AM', 'AM', 'ST', 'CF'] },
    '4-4-2S':   { fam: '4-4-2', kind: 'W', name: '4-4-1-1 섀도우', tag: '4-4-1-1 섀도우', desc: '원톱 아래 CF가 내려와 연결하고 윙어가 안쪽으로 파고든다',
      spec: ['GK', 'LB', 'CB', 'CB', 'RB', 'LWF', 'CM', 'CM', 'RWF', 'CF', 'ST'] },
    '4-3-3D':   { fam: '4-3-3', kind: 'D', name: '4-3-3 정통 1DM', tag: '원볼란치·윙어', desc: '한 명의 6번과 두 명의 8번, 윙어가 폭을 지킨다',
      spec: ['GK', 'LB', 'CB', 'CB', 'RB', 'DM', 'CM', 'CM', 'LWF', 'ST', 'RWF'] },
    '4-3-3W':   { fam: '4-3-3', kind: 'W', name: '4-3-3 2AM·윙백', tag: '공미 2명·윙백', desc: '풀백 대신 윙백, 중원에 공미 두 명을 세운 초공격',
      spec: ['GK', 'CB', 'CB', 'LWB', 'RWB', 'DM', 'AM', 'AM', 'LWF', 'CF', 'RWF'] },
    '4-2-3-1C': { fam: '4-2-3-1', kind: 'W', name: '4-2-3-1 섀도우', tag: 'CF 섀도우', desc: '원톱(ST) 아래 CF가 내려와 연결하고 양 윙이 박스로 파고든다',
      spec: ['GK', 'LB', 'CB', 'CB', 'RB', 'DM', 'DM', 'LWF', 'CF', 'RWF', 'ST'] },
    '4-2-3-1D': { fam: '4-2-3-1', kind: 'D', name: '4-2-3-1 더블DM', tag: '볼란치 안정', desc: '두 명의 6번과 중원 두 명 — 실점 없이 경기를 누른다',
      spec: ['GK', 'LB', 'CB', 'CB', 'RB', 'DM', 'DM', 'CM', 'CM', 'AM', 'ST'] },
    '4-2-3-1W': { fam: '4-2-3-1', kind: 'W', name: '4-2-3-1 윙백·양윙', tag: '윙백·양윙 공격', desc: '좌우 윙백(LWB·RWB)이 전진하고 윙어(LWF·RWF)·AM이 함께 박스로 침투',
      spec: ['GK', 'CB', 'CB', 'LWB', 'RWB', 'DM', 'DM', 'AM', 'LWF', 'RWF', 'ST'] },
    '3-5-2D':   { fam: '3-5-2', kind: 'D', name: '3-5-2 더블DM', tag: '더블DM·CF', desc: '스리백 앞에 6번 둘 · 처진 공격수와 원톱',
      spec: ['GK', 'CB', 'CB', 'CB', 'LWB', 'RWB', 'DM', 'DM', 'AM', 'ST', 'CF'] },
    '3-5-2W':   { fam: '3-5-2', kind: 'W', name: '3-5-2 윙백·ST+CF', tag: '윙백·투톱', desc: '윙백이 측면을 모두 쓰고 공미가 ST+CF 투톱을 받친다',
      spec: ['GK', 'CB', 'CB', 'CB', 'LWB', 'RWB', 'CM', 'CM', 'AM', 'ST', 'CF'] },
    '5-3-2D':   { fam: '5-3-2', kind: 'D', name: '5-3-2 수비형 풀백', tag: '풀백·더블DM', desc: '윙백 대신 풀백 — 다섯 수비를 최대한 낮게',
      spec: ['GK', 'LB', 'CB', 'CB', 'CB', 'RB', 'DM', 'DM', 'CM', 'ST', 'CF'] },
    '5-3-2W':   { fam: '5-3-2', kind: 'W', name: '5-3-2 윙백·공미', tag: '윙백·공미', desc: '측면 윙백이 올라가 역습의 폭을 만들고 CF가 원톱을 받친다',
      spec: ['GK', 'CB', 'CB', 'CB', 'LWB', 'RWB', 'DM', 'CM', 'AM', 'ST', 'CF'] },
    '4-1-4-1D': { fam: '4-1-4-1', kind: 'D', name: '4-1-4-1 더블 피벗', tag: '더블 피벗', desc: '홀딩 한 명을 둘로 늘려 중원을 잠근다',
      spec: ['GK', 'LB', 'CB', 'CB', 'RB', 'DM', 'DM', 'CM', 'CM', 'AM', 'ST'] },
    '4-1-4-1W': { fam: '4-1-4-1', kind: 'W', name: '4-1-4-1 윙백·2AM', tag: '윙백·2AM', desc: '윙백과 공미 둘로 4-1-4-1을 공격적으로',
      spec: ['GK', 'CB', 'CB', 'LWB', 'RWB', 'DM', 'CM', 'CM', 'AM', 'AM', 'ST'] },
    '4-2-2-2D': { fam: '4-2-2-2', kind: 'D', name: '4-2-2-2 더블DM', tag: '더블DM·2CM', desc: '하프스페이스 대신 중원 두 명으로 균형',
      spec: ['GK', 'LB', 'CB', 'CB', 'RB', 'DM', 'DM', 'CM', 'CM', 'ST', 'CF'] },
    '4-2-2-2W': { fam: '4-2-2-2', kind: 'W', name: '4-2-2-2 윙백·2AM', tag: '윙백·하프스페이스', desc: '윙백이 폭을 만들고 하프스페이스 두 명이 침투',
      spec: ['GK', 'CB', 'CB', 'LWB', 'RWB', 'DM', 'DM', 'AM', 'AM', 'ST', 'CF'] },
    '3-4-2-1D': { fam: '3-4-2-1', kind: 'D', name: '3-4-2-1 더블DM', tag: '스리백·더블DM', desc: '스리백 앞에 6번 둘 — 실점 억제형',
      spec: ['GK', 'CB', 'CB', 'CB', 'LWB', 'RWB', 'DM', 'DM', 'AM', 'AM', 'ST'] },
    '3-4-2-1W': { fam: '3-4-2-1', kind: 'W', name: '3-4-2-1 투톱 공격', tag: '스리백·투톱', desc: '중원 두 명(CM)이 올라가고 윙백이 폭을 열어 ST+CF 투톱이 박스를 나눠 갖는다',
      spec: ['GK', 'CB', 'CB', 'CB', 'LWB', 'RWB', 'CM', 'CM', 'AM', 'ST', 'CF'] },
    '4-2-4D':   { fam: '4-2-4', kind: 'D', name: '4-2-4 더블DM', tag: '더블DM·포포', desc: '공격수 넷은 두고 뒤를 6번 둘로 받친다',
      spec: ['GK', 'LB', 'CB', 'CB', 'RB', 'DM', 'DM', 'LWF', 'RWF', 'ST', 'CF'] },
    '4-2-4W':   { fam: '4-2-4', kind: 'W', name: '4-2-4 윙백·CF', tag: '윙백·포포', desc: '윙백과 윙어로 측면을 두 줄로 겹쳐 올린다',
      spec: ['GK', 'CB', 'CB', 'LWB', 'RWB', 'CM', 'CM', 'LWF', 'RWF', 'ST', 'CF'] },
    '4-1-3-2D': { fam: '4-1-3-2', kind: 'D', name: '4-1-3-2 더블DM', tag: '다이아·더블DM', desc: '전방 다이아 아래에 6번 두 명을 깐다',
      spec: ['GK', 'LB', 'CB', 'CB', 'RB', 'DM', 'DM', 'CM', 'AM', 'ST', 'CF'] },
    '4-1-3-2W': { fam: '4-1-3-2', kind: 'W', name: '4-1-3-2 윙백·2윙', tag: '다이아·윙백', desc: '윙백이 올라가고 윙어(LWF·RWF) 둘이 벌려 주며 AM이 다이아 꼭짓점을 맡는다',
      spec: ['GK', 'CB', 'CB', 'LWB', 'RWB', 'DM', 'LWF', 'AM', 'RWF', 'ST', 'CF'] },
    '3-2-4-1D': { fam: '3-2-4-1', kind: 'D', name: '3-2-4-1 더블DM', tag: '박스 미드필더·안정', desc: '박스 미드필더 대신 6번 둘로 중앙을 잠근다',
      spec: ['GK', 'CB', 'CB', 'CB', 'DM', 'DM', 'CM', 'LWB', 'RWB', 'AM', 'ST'] },
    '3-2-4-1W': { fam: '3-2-4-1', kind: 'W', name: '3-2-4-1 투톱', tag: '박스 미드필더·투톱', desc: '윙백 둘과 투톱으로 박스에 인원을 최대로',
      spec: ['GK', 'CB', 'CB', 'CB', 'LWB', 'RWB', 'DM', 'DM', 'AM', 'ST', 'CF'] },
    '3-4-1-2D': { fam: '3-4-1-2', kind: 'D', name: '3-4-1-2 더블DM', tag: '볼란테·안정', desc: '두 명의 6번과 처진 공격수로 실점을 줄인다',
      spec: ['GK', 'CB', 'CB', 'CB', 'LWB', 'RWB', 'DM', 'DM', 'AM', 'ST', 'CF'] },
    '3-4-1-2W': { fam: '3-4-1-2', kind: 'W', name: '3-4-1-2 2CM·투톱', tag: '볼란테·투톱', desc: '중원 두 명을 8번으로 올려 ST+CF 투톱을 받친다',
      spec: ['GK', 'CB', 'CB', 'CB', 'LWB', 'RWB', 'CM', 'CM', 'AM', 'ST', 'CF'] },
    '5-2-2-1D': { fam: '5-2-2-1', kind: 'D', name: '5-2-2-1 풀백·더블DM', tag: '5백 수비형', desc: '풀백 다섯에 6번 둘 — 골문 앞을 두껍게',
      spec: ['GK', 'LB', 'CB', 'CB', 'CB', 'RB', 'DM', 'DM', 'AM', 'AM', 'ST'] },
    '5-2-2-1W': { fam: '5-2-2-1', kind: 'W', name: '5-2-2-1 윙백·2AM', tag: '5백 공격형', desc: '윙백이 올라가 10번 둘을 받친다',
      spec: ['GK', 'CB', 'CB', 'CB', 'LWB', 'RWB', 'CM', 'DM', 'AM', 'AM', 'ST'] },
    '3-3-1-3D': { fam: '3-3-1-3', kind: 'D', name: '3-3-1-3 더블DM', tag: '초공격·안정', desc: '최전방 셋은 두고 중원에 6번 둘을 깐다',
      spec: ['GK', 'CB', 'CB', 'CB', 'DM', 'DM', 'CM', 'AM', 'LWF', 'ST', 'RWF'] },
    '3-3-1-3W': { fam: '3-3-1-3', kind: 'W', name: '3-3-1-3 2AM', tag: '초공격·2AM', desc: '공미 둘을 세워 최전방 셋을 더 강하게 받친다',
      spec: ['GK', 'CB', 'CB', 'CB', 'CM', 'CM', 'AM', 'AM', 'LWF', 'ST', 'RWF'] }
  };
  /* 가족 지표에서 변형 지표를 만든다 — 수비형은 라인·압박을 낮추고, 공격형은 폭·템포를 올린다 */
  function v60Metrics(base, kind) {
    /* v134 — D 변형의 라인 하강 폭을 줄인다(−4 → −2). 수비형 변형이 라인을 너무 내려
       공격이 자기 진영에서 끊기는 원인이었다(실측: 4-1-4-1D 라인 120 vs 4-2-3-1 103). */
    var d = kind === 'D' ? { press: -3, line: -2, width: -3, tempo: -3 } : { press: 4, line: 3, width: 4, tempo: 4 };
    return {
      press: clamp(base.press + d.press, 20, 99), line: clamp(base.line + d.line, 20, 99),
      width: clamp(base.width + d.width, 20, 99), tempo: clamp(base.tempo + d.tempo, 20, 99)
    };
  }
  (function () {
    var k, V, fam, slots;
    for (k in V60_VARIANTS) {
      if (!V60_VARIANTS.hasOwnProperty(k)) { continue; }
      V = V60_VARIANTS[k];
      fam = FORMATIONS[V.fam];
      slots = v60Slots(V.spec);
      FORMATIONS[k] = {
        name: V.name, tag: V.tag, desc: V.desc, key: fam ? fam.key : 4,
        variant: true, variantOf: V.fam, kind: V.kind, spec: V.spec.slice(),
        metrics: fam ? v60Metrics(fam.metrics, V.kind) : { press: 66, line: 62, width: 62, tempo: 68 },
        morph: fam && fam.morph ? fam.morph : null,
        slots: slots
      };
    }
  })();
  DS.VARIANT_FORMATIONS = V60_VARIANTS;
  /* 가족 키 — 변형이면 원래 가족을 돌려준다 */
  DS.familyOf = function (key) {
    var f = FORMATIONS[key];
    if (!f) { return '4-4-2'; }
    return f.variantOf || key;
  };
  /* 한 가족의 포메이션 목록 — [원형, ...변형] */
  DS.variantsOf = function (fam) {
    var out = [], k;
    fam = DS.familyOf(fam);
    if (FORMATIONS[fam]) { out.push(fam); }
    for (k in FORMATIONS) {
      if (FORMATIONS.hasOwnProperty(k) && FORMATIONS[k].variant && FORMATIONS[k].variantOf === fam) { out.push(k); }
    }
    return out;
  };
  /* 11명 포지션 구성 요약 — 'ST2 · CM2 · DM2 · CB2 · LB · RB' (공격 → 수비) */
  DS.formationLineup = function (key) {
    var f = FORMATIONS[key] || FORMATIONS['4-4-2'], cnt = {}, order = ['ST', 'CF', 'LWF', 'RWF', 'AM', 'CM', 'DM', 'CB', 'LWB', 'RWB', 'LB', 'RB'], i, out = [];
    for (i = 0; i < f.slots.length; i++) { cnt[f.slots[i].pos] = (cnt[f.slots[i].pos] || 0) + 1; }
    for (i = 0; i < order.length; i++) {
      if (cnt[order[i]]) { out.push(order[i] + (cnt[order[i]] > 1 ? cnt[order[i]] : '')); }
    }
    return out.join(' · ');
  };
  DS.formationCounts = function (key) {
    var f = FORMATIONS[key] || FORMATIONS['4-4-2'], cnt = {}, i;
    for (i = 0; i < f.slots.length; i++) { cnt[f.slots[i].pos] = (cnt[f.slots[i].pos] || 0) + 1; }
    return cnt;
  };
  /* 감독의 3축에 맞는 변형 — 압박/직선형은 공격형(-W), 역습/점유형은 수비형(-D) */
  DS.variantFor = function (fam, axes) {
    fam = DS.familyOf(fam);
    var want = (axes && (axes.press === 'press' || axes.press === 'direct')) ? 'W' : 'D';
    var k = fam + want;
    if (FORMATIONS[k]) { return k; }
    var vs = DS.variantsOf(fam);
    return vs.length > 1 ? vs[1] : fam;
  };

  /* ═══════════════════════════════════════════════════════════════════════════
     v74 — 포메이션 상성 매트릭스 (호진님: "오버롤 5 정도 차이는 전술로 메꿀 수 있게.
     정말 전술게임으로.. 포메이션마다 다른 포메이션 어디에 강하고 그 포메를 어떻게 쓰느냐에
     따라서 경기가 달라지는 걸 보고 싶어")

     14개 포메이션 가족을 '전술 성향' 8개 축으로 요약하고, 그 축끼리의 유불리를 규칙으로 푼다.
       wing      측면 과부하(윙백·윙어를 2대1로 겹치는 힘)
       wideFwd   최전방에 넓게 서는 공격수 수(3백 뒤 공간을 노리는 힘)
       center    중앙 점유·침투(하프스페이스·다이아몬드)
       flankDef  측면 수비 두께(5백·윙백 내려앉기)
       centerDef 중앙 수비 두께(더블 볼란치·3CB)
       lineH     수비 라인 높이(뒷공간 노출)
       sit       내려앉아 역습하는 정도
       siege     상대를 자기 진영에 가두는 압박·점유(지공)
       build     후방 빌드업 점유 성향
       twoLine   두 줄 블록 유지(4-4-2 · 4-1-4-1)
       attFwd    공격에 남기는 인원
     ══════════════════════════════════════════════════════════════════════════ */
  var MU_TRAITS = {
    /* v134 — 4-2-3-1 은 wing·space·siege·build 를 모두 갖고 있어 상성 합이 늘 1위였다(실측 16R 38점 · xG +0.9/경기).
       centerDef 2.0→1.7 · siege 1.4→1.2 · build 1.4→1.2 로 낮춰 '1강'을 없앤다. */
    '4-2-3-1': { nick: '두 줄 압박',      wing: 1.6, wideFwd: 2, center: 1.2, flankDef: 1.1, centerDef: 1.7, lineH: 1.5, sit: 0.2, siege: 1.2, build: 1.2, twoLine: 1.0, attFwd: 3, backN: 4 },
    '4-3-3':   { nick: '넓은 삼각',        wing: 1.6, wideFwd: 2, center: 1.0, flankDef: 1.1, centerDef: 1.3, lineH: 1.0, sit: 0.2, siege: 1.0, build: 1.2, twoLine: 0.6, attFwd: 3, backN: 4 },
    /* v134 — 4-1-4-1 두 줄 블록의 중앙 수비가 1.0(4-2-3-1 의 절반)이라 하프스페이스에 그대로 뚫렸다. 1.0 → 1.3. */
    '4-1-4-1': { nick: '두 줄 블록',       wing: 1.4, wideFwd: 2, center: 1.4, flankDef: 1.4, centerDef: 1.3, lineH: 0.7, sit: 0.5, siege: 1.1, build: 1.1, twoLine: 1.4, attFwd: 1, backN: 4 },
    '4-4-2':   { nick: '중앙 다이아',      wing: 0.6, wideFwd: 0, center: 1.5, flankDef: 0.4, centerDef: 1.5, lineH: 0.9, sit: 0.6, siege: 1.3, build: 1.1, twoLine: 1.2, attFwd: 2, backN: 4 },
    '4-2-2-2': { nick: '하프스페이스',     wing: 0.8, wideFwd: 0, center: 1.8, flankDef: 0.8, centerDef: 1.7, lineH: 1.3, sit: 0.2, siege: 1.2, build: 1.0, twoLine: 0.8, attFwd: 2, backN: 4 },
    '4-1-3-2': { nick: '전방 다이아',      wing: 0.5, wideFwd: 0, center: 1.7, flankDef: 0.4, centerDef: 1.0, lineH: 1.1, sit: 0.3, siege: 1.0, build: 1.0, twoLine: 0.8, attFwd: 2, backN: 4 },
    '3-5-2':   { nick: '윙백 과부하',      wing: 2.0, wideFwd: 0.4, center: 1.7, flankDef: 1.1, centerDef: 1.4, lineH: 1.2, sit: 0.2, siege: 0.8, build: 0.8, twoLine: 0.6, attFwd: 2, backN: 3 },
    '3-4-2-1': { nick: '윙백·두 10번',     wing: 2.0, wideFwd: 0.5, center: 1.6, flankDef: 1.2, centerDef: 0.8, lineH: 1.1, sit: 0.3, siege: 0.9, build: 0.9, twoLine: 0.6, attFwd: 1, backN: 3 },
    '3-2-4-1': { nick: '박스 미드필더',    wing: 1.8, wideFwd: 0.6, center: 1.8, flankDef: 1.0, centerDef: 1.2, lineH: 1.4, sit: 0.0, siege: 0.9, build: 1.0, twoLine: 0.5, attFwd: 1, backN: 3 },
    '3-4-1-2': { nick: '스리백 더블 볼란테', wing: 1.9, wideFwd: 0.4, center: 1.6, flankDef: 1.1, centerDef: 1.5, lineH: 1.0, sit: 0.4, siege: 0.9, build: 0.9, twoLine: 0.7, attFwd: 2, backN: 3 },
    /* v134 — 5-3-2 는 lineH 0 · siege 0 이라 상대 지공(siege>=1.2)에 −1.8 을 그대로 맞고
       자기 공격도 0 에서 출발했다(실측 16R 12점 · xG 9.8:20.5 · 5백인데 상대 xG 최다).
       lineH 0.5 · siege 0.3 · sit 1.4 로 다듬어 '버티다 한 방'이 실제로 되게 한다. */
    '5-3-2':   { nick: '5백 역습',         wing: 1.4, wideFwd: 0.3, center: 1.2, flankDef: 1.9, centerDef: 1.5, lineH: 0.5, sit: 1.4, siege: 0.3, build: 0.6, twoLine: 1.0, attFwd: 2, backN: 5 },
    '5-2-2-1': { nick: '5백·두 10번',      wing: 1.4, wideFwd: 0.3, center: 1.4, flankDef: 1.9, centerDef: 1.6, lineH: 0.5, sit: 1.6, siege: 0.1, build: 0.6, twoLine: 1.0, attFwd: 1, backN: 5 },
    '3-3-1-3': { nick: '초공격 3톱',       wing: 1.7, wideFwd: 2, center: 1.3, flankDef: 0.9, centerDef: 1.0, lineH: 1.9, sit: 0.0, siege: 0.6, build: 0.8, twoLine: 0.4, attFwd: 3, backN: 3 },
    '4-2-4':   { nick: '클래식 4톱',       wing: 1.7, wideFwd: 2, center: 0.8, flankDef: 0.7, centerDef: 0.6, lineH: 1.4, sit: 0.0, siege: 0.7, build: 0.8, twoLine: 0.5, attFwd: 4, backN: 4 }
  };
  /* 포메이션별 '이렇게 써야 살아나는' 지시 — 경기 중 터치라인 지시 4축과 대조해 궁합(fit)을 낸다.
     fit 이 낮으면 상성 보정이 30%만 남는다. 즉 같은 포메이션도 어떻게 쓰느냐로 판이 달라진다. */
  var MU_SCRIPT = {
    '4-2-3-1': { mentality: ['attacking', 'balanced'], line: ['high', 'standard'], press: ['high', 'normal'], focus: ['balance', 'center'] },
    '4-3-3':   { mentality: ['attacking', 'balanced'], line: ['high', 'standard'], press: ['high', 'normal'], focus: ['balance', 'left', 'right'] },
    '4-1-4-1': { mentality: ['balanced', 'defensive'], line: ['standard'], press: ['normal', 'low'], focus: ['balance', 'left', 'right'] },
    '4-4-2':   { mentality: ['balanced', 'defensive'], line: ['standard', 'deep'], press: ['normal', 'low'], focus: ['center', 'balance'] },
    '4-2-2-2': { mentality: ['attacking', 'balanced'], line: ['high', 'standard'], press: ['high', 'normal'], focus: ['center', 'balance'] },
    '4-1-3-2': { mentality: ['attacking'], line: ['standard', 'high'], press: ['normal', 'high'], focus: ['center'] },
    '3-5-2':   { mentality: ['balanced', 'attacking'], line: ['standard', 'high'], press: ['normal', 'high'], focus: ['left', 'right', 'balance'] },
    '3-4-2-1': { mentality: ['balanced', 'attacking'], line: ['standard', 'high'], press: ['normal', 'high'], focus: ['left', 'right', 'balance'] },
    '3-2-4-1': { mentality: ['attacking'], line: ['high'], press: ['high', 'normal'], focus: ['center', 'balance'] },
    '3-4-1-2': { mentality: ['balanced', 'attacking'], line: ['standard', 'high'], press: ['normal'], focus: ['left', 'right', 'balance'] },
    '5-3-2':   { mentality: ['defensive', 'balanced'], line: ['deep'], press: ['low', 'normal'], focus: ['balance', 'left', 'right'] },
    '5-2-2-1': { mentality: ['defensive', 'balanced'], line: ['deep', 'standard'], press: ['low', 'normal'], focus: ['balance', 'center'] },
    '3-3-1-3': { mentality: ['allout', 'attacking'], line: ['high'], press: ['high'], focus: ['balance', 'left', 'right'] },
    '4-2-4':   { mentality: ['attacking', 'allout'], line: ['high'], press: ['high', 'normal'], focus: ['left', 'right', 'balance'] }
  };
  var MU_AXIS_KO = {
    wing: '측면 과부하', space: '3백 뒷공간', block: '두 줄 블록', counter: '5백 역습',
    center: '중앙 점유', flankWall: '측면 봉쇄', siege: '지공 수세', wingLocked: '측면 막힘', centerBlocked: '중앙 막힘'
  };
  DS.MU_TRAITS = MU_TRAITS;
  DS.MU_SCRIPT = MU_SCRIPT;
  DS.MU_AXIS_KO = MU_AXIS_KO;
  DS.muTraitsOf = function (key) {
    var base = MU_TRAITS[DS.familyOf(key)] || MU_TRAITS['4-4-2'];
    var f = FORMATIONS[key], out, k;
    /* v134 — 변형(D/W)이 가족 특성을 그대로 쓰면 '수비형으로 바꿔도 수비가 그대로'였다.
       실측 16라운드: 4-4-2D · 4-1-4-1D 가 가족 표정 그대로 상대 측면에 뚫렸고,
       공격형(W) 변형만 wing·wideFwd 이득을 봤다. D 는 측면·중앙 수비·두 줄에 +, W 는 공격에 +. */
    if (!f || !f.variant) { return base; }
    out = {};
    for (k in base) { if (Object.prototype.hasOwnProperty.call(base, k)) { out[k] = base[k]; } }
    if (f.kind === 'D') {
      out.flankDef = Math.round((out.flankDef + 0.25) * 100) / 100;
      out.centerDef = Math.round((out.centerDef + 0.20) * 100) / 100;
      out.twoLine = Math.round((out.twoLine + 0.20) * 100) / 100;
      out.lineH = Math.max(0, Math.round((out.lineH - 0.30) * 100) / 100);
    } else {
      out.wing = Math.round((out.wing + 0.20) * 100) / 100;
      out.wideFwd = Math.round((out.wideFwd + 0.20) * 100) / 100;
    }
    return out;
  };
  /* 상성 판정 — 규칙 6개. 결과는 -2.0 ~ +2.0 (1.0 ≈ OVR 3점). */
  DS.matchupOf = function (myKey, oppKey) {
    var A = DS.muTraitsOf(myKey), B = DS.muTraitsOf(oppKey);
    var me = DS.familyOf(myKey), op = DS.familyOf(oppKey);
    var score = 0, axes = [];
    function add(v, ax) { score += v; axes.push({ ax: ax, v: Math.round(v * 100) / 100 }); }
    if (me !== op) {
      /* ① 측면 과부하 — 상대 측면 수비가 얇으면 2대1로 벌린다 */
      /* v134 — 상성 축·상한 완화(실측 16R: 4-2-3-1 계열 상성 +4.6 vs 4-4-2D −0.55 — 출발 전력 5 OVR 차).
         wing 1.2→1.0 / space 1.0→0.8 · 0.5→0.4 / counter 1.6→1.2 · 1.2→0.9 / siege −1.8→−1.0. */
      if (A.wing >= 1.4 && B.flankDef <= 0.5) { add(1.0, 'wing'); }
      else if (A.wing >= 1.4 && B.flankDef <= 0.85) { add(0.85, 'wing'); }
      else if (A.wing >= 1.4 && B.flankDef >= 1.7) { add(-0.4, 'wingLocked'); }
      /* ② 3백 뒤 공간 — 넓은 전방 3인이 3백 옆·뒤를 노린다 */
      if (B.backN === 3 && A.wideFwd >= 2) { add(0.8, 'space'); }
      else if (B.lineH >= 1.0 && A.attFwd >= 2 && A.wideFwd >= 1) { add(0.4, 'space'); }
      /* ③ 두 줄 블록 — 상대 후방 빌드업의 길목을 잠근다 */
      if (A.twoLine >= 1.2 && B.build >= 1.1) { add(0.7, 'block'); }
      /* ④ 5백 역습 — 상대 라인이 높고 전진 인원이 많으면 뒷공간이 열린다 */
      if (A.sit >= 1.2 && B.lineH >= 1.0 && B.attFwd >= 3) { add(1.2, 'counter'); }
      else if (A.sit >= 1.2 && B.lineH >= 1.0 && B.attFwd >= 2) { add(0.9, 'counter'); }
      if (A.sit >= 1.2 && B.siege >= 1.2) { add(-1.0, 'siege'); }
      /* ⑤ 중앙 점유 — 상대 중앙 수비가 얇으면 하프스페이스로 찌른다 */
      if (A.center >= 1.6 && B.centerDef <= 1.0) { add(0.8, 'center'); }
      else if (A.center >= 1.6 && B.centerDef >= 1.8) { add(-0.4, 'centerBlocked'); }
      /* ⑥ 측면 봉쇄 — 5백이 상대 측면 과부하를 두 줄로 받아낸다 */
      if (B.wing >= 1.5 && A.flankDef >= 1.7) { add(0.5, 'flankWall'); }
    }
    score = Math.max(-2, Math.min(2, Math.round(score * 100) / 100));
    var main = null, i;
    for (i = 0; i < axes.length; i++) {
      if (axes[i].v > 0 && (!main || axes[i].v > main.v)) { main = axes[i]; }
    }
    return { my: myKey, opp: oppKey, myFam: me, oppFam: op, score: score, axes: axes, main: main ? main.ax : null,
      label: DS.matchupLabel(score) };
  };
  DS.matchupLabel = function (score) {
    if (score >= 1.0) { return { key: 'up', cls: 'mu-up', icon: '⚡ 전술 우위', short: '전술 우위' }; }
    if (score >= 0.45) { return { key: 'up2', cls: 'mu-up2', icon: '↗ 우위', short: '약우위' }; }
    if (score <= -1.0) { return { key: 'down', cls: 'mu-down', icon: '⚠ 상성 열세', short: '상성 열세' }; }
    if (score <= -0.45) { return { key: 'down2', cls: 'mu-down2', icon: '↘ 열세', short: '약열세' }; }
    return { key: 'even', cls: 'mu-even', icon: '⚖ 호각', short: '호각' };
  };
  /* 전술 궁합 — 지금 지시(4축)가 이 포메이션의 문법에 얼마나 맞는가 (0~1). */
  DS.tacticFit = function (key, touch) {
    touch = touch || {};
    var sc = MU_SCRIPT[DS.familyOf(key)] || MU_SCRIPT['4-4-2'];
    var W = { mentality: 0.8, line: 1.4, press: 1.2, focus: 0.6 }, tot = 0, got = 0, k, i, v, ok;
    var hit = {};
    for (k in W) {
      if (!W.hasOwnProperty(k)) { continue; }
      tot += W[k];
      v = touch[k];
      /* touch 객체의 필드명은 pressing — 스크립트는 press 로 쓴다 */
      if (k === 'press' && (v == null)) { v = touch.pressing; }
      ok = false;
      for (i = 0; i < sc[k].length; i++) { if (sc[k][i] === v) { ok = true; } }
      hit[k] = ok;
      if (ok) { got += W[k]; }
    }
    return { fit: tot ? Math.round(got / tot * 100) / 100 : 0, hit: hit, want: sc };
  };
  /* 1줄 전술 팁 — "어디에 강하고 어떻게 쓰면 좋은지" */
  DS.matchupTips = function (myKey, oppKey) {
    var mu = DS.matchupOf(myKey, oppKey), sc = MU_SCRIPT[DS.familyOf(myKey)] || MU_SCRIPT['4-4-2'];
    var LAB = { defensive: '수비적', balanced: '균형', attacking: '공격적', allout: '총공세',
      deep: '라인 내리기', standard: '라인 유지', high: '라인 올리기',
      low: '압박 낮게', normal: '압박 보통', balance: '양쪽 루트', left: '좌측 루트', center: '중앙 루트', right: '우측 루트' };
    /* 압박은 라인과 같은 키(high/low/normal)를 쓰므로 따로 푼다 */
    var PRES = { low: '압박 낮게', normal: '압박 보통', high: '전방 압박' };
    var myT = DS.muTraitsOf(myKey), opT = DS.muTraitsOf(oppKey);
    var how = LAB[sc.mentality[0]] + ' · ' + LAB[sc.line[0]] + ' · ' + (PRES[sc.press[0]] || LAB[sc.press[0]]) + ' · ' + LAB[sc.focus[0]];
    var out = { how: how, line1: '', line2: '', badge: mu.label, score: mu.score, mu: mu };
    var a = mu.main;
    if (a === 'wing') { out.line1 = '상대 ' + DS.familyOf(oppKey) + ' · 측면 수비가 얇습니다 — 윙백·윙어로 터치라인 2대1을 만들면 크로스 찬스가 커집니다.'; }
    else if (a === 'space') { out.line1 = '상대 ' + DS.familyOf(oppKey) + ' · 수비 라인이 높습니다 — 투톱·윙어를 뒷공간에 먼저 뛰게 하세요.'; }
    else if (a === 'block') { out.line1 = '상대는 후방 빌드업을 즐깁니다 — 두 줄 블록으로 길목을 잠그고 전진 패스를 끊으세요.'; }
    else if (a === 'counter') { out.line1 = '상대는 라인을 높게 올립니다 — 내려앉아 있다가 탈취 즉시 뒷공간 한 방으로 뒤집으세요.'; }
    else if (a === 'center') { out.line1 = '상대 중앙 수비가 얇습니다 — 하프스페이스 2선 침투와 짧은 2:1로 중앙을 찌르세요.'; }
    else if (a === 'flankWall') { out.line1 = '상대 측면 과부하를 5백 두 줄로 받아냅니다 — 윙백은 내려서고 역습 한 방을 노리세요.'; }
    else if (a === 'siege') { out.line1 = '상대가 공을 오래 쥡니다 — 5백으로 버티다가 세트피스·역습 한 번에 거는 승부가 필요합니다.'; }
    else if (a === 'wingLocked') { out.line1 = '상대 측면이 두껍습니다 — 터치라인 대신 안쪽 컷인과 중앙 2:1로 방향을 바꾸세요.'; }
    else if (a === 'centerBlocked') { out.line1 = '상대 중앙이 두껍습니다 — 중앙 돌파 대신 반대편 전환과 측면 크로스로 우회하세요.'; }
    else { out.line1 = '상성은 호각입니다 — 지시로 상대 약점(' + (opT.flankDef <= 0.8 ? '측면' : opT.centerDef <= 1.0 ? '중앙' : '뒷공간') + ')을 먼저 찌르세요.'; }
    out.line2 = '추천 지시 — ' + how;
    /* 로비 한 줄용 짧은 문구 */
    var SHORT = {
      wing: '상대 측면이 얇다 — 윙백 2대1 크로스', space: '상대 라인 뒤가 열렸다 — 뒷공간 침투',
      block: '상대 빌드업 차단 — 두 줄 블록', counter: '내려서다 한 방 — 역습',
      center: '중앙 하프스페이스로 침투', flankWall: '5백 두 줄로 측면 봉쇄 후 역습',
      siege: '공을 내주고 세트피스·역습 승부', wingLocked: '측면 대신 안쪽 컷인',
      centerBlocked: '중앙 대신 반대편 전환'
    };
    out.short = SHORT[a] || ('상대 약점(' + DS.weakPointOf(oppKey) + ')을 먼저 찌르기');
    out.short2 = LAB[sc.line[0]] + ' · ' + (PRES[sc.press[0]] || LAB[sc.press[0]]);
    return out;
  };
  /* 감독·AI 용 짧은 한 줄: 상대 포메이션의 약점 */
  DS.weakPointOf = function (key) {
    var T = DS.muTraitsOf(key);
    if (T.flankDef <= 0.75) { return '측면'; }
    if (T.centerDef <= 1.0) { return '중앙'; }
    if (T.lineH >= 1.2) { return '뒷공간'; }
    return '세트피스';
  };

  DS.FORMATION_KEYS = ['4-2-3-1', '3-4-2-1', '4-3-3', '4-1-4-1', '4-4-2', '3-5-2', '5-3-2', '4-2-2-2'];
  DS.ANOMALY_KEYS = ['3-2-4-1', '3-4-1-2', '4-1-3-2', '5-2-2-1', '3-3-1-3', '4-2-4'];
  DS.ALL_FORMATION_KEYS = DS.FORMATION_KEYS.concat(DS.ANOMALY_KEYS);
  DS.isAnomaly = function (key) {
    var f = FORMATIONS[key];
    return !!(f && f.anom);
  };

  /* ─────────────────────────  감독 전술 철학 (v14 · 7종)  ─────────────────────────
     경기 엔진이 이 수치를 그대로 읽어 라인·압박·패스 선택·침투를 바꾼다.
       press/line/width/tempo : 포메이션 지표에 더해지는 보정
       counterPress           : 볼을 잃은 직후 즉시 달려드는 인원 (게겐프레싱)
       supportGap             : 볼 소유자 주변 삼각 지원 거리
       maxPass / shortBias / longBias : 패스 거리 취향
       throughBias / crossBias        : 스루패스 · 크로스 빈도
       blockBank / blockWidth         : 수비 시 두 줄 간격 · 폭
       longBallAfterWin              : 자기 진영에서 탈취 직후 전방 롱패스 확률 */
  var TACTIC_STYLES = {
    gegenpress: {
      key: 'gegenpress', name: '게겐프레싱', short: 'GEGEN', color: '#e2553f',
      line: '잃으면 3명이 즉시 달려들어 6초 안에 되찾는다',
      press: 14, line: 8, width: 2, tempo: 8,
      counterPress: 3, supportGap: 9.6, maxPass: 50,
      shortBias: 0.5, longBias: -0.4, throughBias: 1.2, crossBias: 0.9, shootBias: 1.08,
      runCount: 2, fwStay: 9, blockBank: 11.6, blockWidth: 0.96, longBallAfterWin: 0.08
    },
    tikitaka: {
      key: 'tikitaka', name: '티키타카', short: 'TIKI', color: '#38a86b',
      line: '짧은 패스로 삼각을 만들고 점유로 조른다',
      press: -4, line: 4, width: -2, tempo: -4,
      counterPress: 1, supportGap: 7.4, maxPass: 42,
      shortBias: 1.7, longBias: -1.3, throughBias: 0.7, crossBias: 0.6, shootBias: 0.88,
      runCount: 1, fwStay: 0, blockBank: 12.2, blockWidth: 0.90, longBallAfterWin: 0
    },
    /* v132 — v131까지 press/line -10 · width -8 · fwStay 15 · blockBank 8.2 였는데,
         실측(같은 스쿼드 8경기): 슛 12:69 · xG 3.1:12.9 · 점유 38% — 뒤 라인이 골문 앞까지
         내려앉고 최전방과 27단위 벌어져 공을 뺏어도 연결이 없었다(질식이 아니라 죽은 성향).
         동급 감독(m02)과 은급 감독(m10)이 나란히 최하위권이었다. 블록은 유지하되
         라인·압박을 올리고 최전방을 내려 간격을 붙인다(역습 성격은 longBallAfterWin 로 유지). */
    /* v134 — 위 v132 완화 뒤에도 실측 16라운드(같은 스쿼드·같은 일정·고정 난수)에서
       질식 역습 조합이 최하위(4-4-2D 13점 · 5-3-2 8점 / 4-2-3-1 균형 32점)였다.
       슛 50:88 · 상대 xG 22.7 — 뒤 라인이 여전히 너무 깊고, 탈취 뒤 최전방까지 거리가 남아
       역습이 박스 앞에서 끊긴다. v134 시험값(colTune1) */
    counter: {
      key: 'counter', name: '질식 역습', short: 'BLOCK', color: '#3f7fb8',
      line: '두 줄 블록으로 내려앉아 탈취 후 한 번에 찌른다',
      press: 4, line: 6, width: -2, tempo: 4,
      counterPress: 1, supportGap: 8.8, maxPass: 46,
      shortBias: 0.5, longBias: 0.1, throughBias: 1.75, crossBias: 1.0, shootBias: 1.05,
      runCount: 2, fwStay: 2, blockBank: 12.6, blockWidth: 0.92, longBallAfterWin: 0.45
    },
    wingplay: {
      key: 'wingplay', name: '측면 오버래핑', short: 'WING', color: '#c8a83a',
      line: '풀백·윙백이 터치라인을 타고 박스까지 올라간다',
      press: 2, line: 2, width: 14, tempo: 6,
      counterPress: 1, supportGap: 11.0, maxPass: 56,
      shortBias: -0.2, longBias: 0.4, throughBias: 0.9, crossBias: 2.3, shootBias: 1.0,
      runCount: 2, fwStay: 4, blockBank: 11.8, blockWidth: 1.14, longBallAfterWin: 0.16
    },
    hybrid3241: {
      key: 'hybrid3241', name: '가변 3-2-4-1', short: 'HYBRID', color: '#8a5cd6',
      line: '공격 시 DM·풀백이 중앙 4각, 수비 시 3-2 두 줄로 변형',
      press: 8, line: 6, width: 0, tempo: 6,
      counterPress: 2, supportGap: 9.2, maxPass: 48,
      shortBias: 0.9, longBias: -0.3, throughBias: 1.25, crossBias: 1.0, shootBias: 1.0,
      runCount: 2, fwStay: 5, blockBank: 10.4, blockWidth: 0.94, longBallAfterWin: 0.1
    },
    direct: {
      key: 'direct', name: '직선 롱볼', short: 'DIRECT', color: '#4aa8e0',
      line: '중원을 건너뛰고 최전방·측면으로 곧장 보낸다',
      press: 0, line: 0, width: 4, tempo: 10,
      counterPress: 0, supportGap: 12.0, maxPass: 66,
      shortBias: -1.1, longBias: 1.7, throughBias: 1.3, crossBias: 1.4, shootBias: 1.04,
      runCount: 1, fwStay: 7, blockBank: 10.8, blockWidth: 1.0, longBallAfterWin: 0.4
    },
    balanced: {
      key: 'balanced', name: '균형', short: 'BAL', color: '#9aa196',
      line: '라인과 간격을 지키며 상황에 맞춰 전환한다',
      press: 0, line: 0, width: 0, tempo: 0,
      counterPress: 0, supportGap: 10.5, maxPass: 55,
      shortBias: 0, longBias: 0, throughBias: 1, crossBias: 1, shootBias: 1.0,
      runCount: 1, fwStay: 0, blockBank: 12.6, blockWidth: 1.0, longBallAfterWin: 0.12
    }
  };
  DS.TACTIC_STYLES = TACTIC_STYLES;
  DS.STYLE_KEYS = ['gegenpress', 'tikitaka', 'counter', 'wingplay', 'hybrid3241', 'direct', 'balanced'];
  DS.tacticStyle = function (key) { return TACTIC_STYLES[key] || TACTIC_STYLES.balanced; };

  /* ─────────────────────────  v20 ③ — 상대 스카우팅 리포트  ─────────────────────────
     실제로 스폰될 원정 스쿼드(포지션·주발·롤)와 감독 철학을 그대로 읽어 FM식 리포트를 만든다.
     formation · style · players(그 경기에 뛸 11명)를 넘기면 리포트의 모든 문장이 그 데이터에서 나온다. */
  var LANE_KO = { left: '왼쪽', right: '오른쪽', center: '중앙' };
  /* 감독 철학 한 줄 요약 — TACTIC_STYLES.line은 수치 보정과 이름이 겹쳐 숫자만 남아 있어
     리포트용 문구는 여기서 따로 둔다. */
  var STYLE_DESC = {
    gegenpress: '잃으면 3명이 즉시 달려들어 되찾는다',
    tikitaka: '짧은 패스로 삼각을 만들고 점유로 조른다',
    counter: '낮은 두 줄 블록 뒤 탈취 한 번에 찌른다',
    wingplay: '풀백·윙백이 터치라인을 타고 박스까지 올라간다',
    hybrid3241: '공격 시 3-2-4-1로 변형되는 가변 빌드업',
    direct: '중원을 건너뛰는 직선 롱볼',
    balanced: '라인과 간격을 지키며 상황에 맞춰 전환한다'
  };
  /* ── v127 — 스카우팅 리포트: 좌·중·우를 '실제 선수 + 포메이션 + 전술'로 계산 ──
     호진님: 매번 "중앙 비중 ~% · DM 두 줄"만 반복돼 단조롭다.
     원인은 슬롯 x 위치와 FW/MF/DF 가중치만 더한 것 — ST·CM 이 중앙에 몰려 중앙이 늘 60~70%였다.
     이제 ⑴ 슬롯 x 에서 뽑은 좌우 성향 ⑵ 그 선수의 공격력(atk·spd·OVR) ⑶ 성향·개성·주발·롤
         ⑷ 포메이션의 측면/중앙 힘(MU_TRAITS wing·wideFwd·center) ⑸ 감독 전술(width·crossBias·key)
     을 곱한다. 윙어가 강한 팀·측면 전술 팀은 실제로 그쪽 비중이 가장 높게 나온다.
     팁은 최대 3줄 — ⑴ 포메이션 운영 + 주 루트 ⑵ 전술 카운터 ⑶ 경계 선수 저격. */
  var FORM_OPS = {
    '4-3-3':   { op: '윙어 1:1 돌파 · 풀백 오버래핑', exec: { left: '왼쪽 윙어↔풀백 2대1 오버랩을 끊고 컷백 길목을 먼저 지워라', right: '오른쪽 윙어↔풀백 2대1 오버랩을 끊고 컷백 길목을 먼저 지워라', center: '폴스나인이 내려오는 중앙 삼각을 DM으로 끊고 2선 침투를 따라가라' } },
    '4-2-3-1': { op: '10번 플레이메이커 중심 전개 · 2선 침투', exec: { left: '왼쪽 하프스페이스로 들어오는 10번과 윙어 사이 간격을 지워라', right: '오른쪽 하프스페이스로 들어오는 10번과 윙어 사이 간격을 지워라', center: '10번에게 등을 지게 하고, 원투 패스 길목에 DM을 세워라' } },
    '4-4-2':   { op: '투톱 연계 · 측면 크로스와 세컨볼', exec: { left: '왼쪽 크로스 지점을 겹쳐 막고 투톱의 세컨볼 자리를 선점해라', right: '오른쪽 크로스 지점을 겹쳐 막고 투톱의 세컨볼 자리를 선점해라', center: '투톱의 원투를 CB가 따라 나가지 말고 DM이 사이를 끊어라' } },
    '4-1-4-1': { op: '한 줄 4미드필더 블록 · 측면 전환 후 크로스', exec: { left: '왼쪽 전환 패스를 가로막고 미드필더 라인을 끌어올려라', right: '오른쪽 전환 패스를 가로막고 미드필더 라인을 끌어올려라', center: '홀딩 미드필더에게 공을 주게 두고 앞선 4명을 고립시켜라' } },
    '3-5-2':   { op: '윙백 전진 · 투톱 침투', exec: { left: '왼쪽 윙백이 올라간 뒤 공간으로 역습 — 그 뒤를 노려라', right: '오른쪽 윙백이 올라간 뒤 공간으로 역습 — 그 뒤를 노려라', center: '중앙 3미드필더의 삼각을 끊고 투톱에 대한 롱패스를 차단해라' } },
    '3-4-2-1': { op: '윙백 전진 · 두 10번 하프스페이스', exec: { left: '왼쪽 윙백-10번 라인을 2대1로 막고 안쪽으로 몰아라', right: '오른쪽 윙백-10번 라인을 2대1로 막고 안쪽으로 몰아라', center: '두 10번이 겹치는 하프스페이스를 DM이 먼저 선점해라' } },
    '3-2-4-1': { op: '박스 미드필더 4명 · 중앙 과부하', exec: { left: '왼쪽 박스 미드필더의 전진을 미드필더가 따라가며 지연해라', right: '오른쪽 박스 미드필더의 전진을 미드필더가 따라가며 지연해라', center: '중앙 4명의 과부하 — 수비 숫자를 맞추고 원터치 패스 길목을 끊어라' } },
    '5-3-2':   { op: '5백 역습 · 투톱 롱볼', exec: { left: '왼쪽 터치라인으로 몰고 롱볼 세컨볼을 CB가 먼저 걷어내라', right: '오른쪽 터치라인으로 몰고 롱볼 세컨볼을 CB가 먼저 걷어내라', center: '투톱에게 가는 직선 롱볼을 끊고 5백을 끌어내 공간을 만들어라' } },
    '5-2-2-1': { op: '5백 · 두 10번 역습', exec: { left: '왼쪽 10번의 역습 패스 길을 차단하고 라인을 올려라', right: '오른쪽 10번의 역습 패스 길을 차단하고 라인을 올려라', center: '두 10번에게 공이 가기 전에 압박으로 후방 패스를 유도해라' } },
    '3-3-1-3': { op: '3톱 초공격 · 풀백 뒤 공간', exec: { left: '왼쪽 3톱의 넓은 간격을 좁히지 말고 풀백 뒤로 역습해라', right: '오른쪽 3톱의 넓은 간격을 좁히지 말고 풀백 뒤로 역습해라', center: '3톱 사이 중앙 갭을 DM이 메우고 전방 압박을 건너뛰어라' } },
    '4-2-4':   { op: '4톱 · 측면 크로스 폭격', exec: { left: '왼쪽 크로스와 4톱의 박스 침입을 겹쳐 막아라', right: '오른쪽 크로스와 4톱의 박스 침입을 겹쳐 막아라', center: '중앙 4톱의 연계를 CB 라인을 유지한 채 끊어라' } },
    '4-2-2-2': { op: '하프스페이스 2명 · 투톱 연계', exec: { left: '왼쪽 하프스페이스 침투를 풀백이 안쪽으로 따라가라', right: '오른쪽 하프스페이스 침투를 풀백이 안쪽으로 따라가라', center: '투톱과 두 10번의 다이아몬드 중앙을 DM 두 줄로 닫아라' } },
    '4-1-3-2': { op: '전방 다이아 · 2선 침투', exec: { left: '왼쪽 2선 침투를 미드필더가 따라가고 크로스를 막아라', right: '오른쪽 2선 침투를 미드필더가 따라가고 크로스를 막아라', center: '전방 다이아의 중앙 원투를 CB가 끊고 2선 침투를 지연해라' } },
    '3-4-1-2': { op: '스리백 더블 볼란테 · 두 공격수', exec: { left: '왼쪽 윙백 전진 뒤 공간을 역습으로 노려라', right: '오른쪽 윙백 전진 뒤 공간을 역습으로 노려라', center: '더블 볼란테의 중앙 차단을 피해 측면 전환으로 우회해라' } }
  };
  DS.FORM_OPS = FORM_OPS;
  DS.scoutReport = function (opt) {
    opt = opt || {};
    var key = opt.formation || '4-4-2';
    var f = FORMATIONS[key] || FORMATIONS['4-4-2'];
    var st = TACTIC_STYLES[opt.style] || TACTIC_STYLES.balanced;
    var players = opt.players || [];
    var slots = f.slots || [];
    var mu = MU_TRAITS[key] || MU_TRAITS['4-4-2'];
    var ops = FORM_OPS[key] || FORM_OPS['4-4-2'];
    var lanes = { left: 0, center: 0, right: 0 };
    var star = { left: null, center: null, right: null };
    var WIDE = { LB: 1, RB: 1, LWB: 1, RWB: 1, LWF: 1, RWF: 1, LM: 1, RM: 1 };
    var MIDP = { DM: 1, CM: 1, AM: 1 };
    var i, k, s, p, g, ovr, atk, spd, pw, base, sx, side, opp, off, wmain, w, v;
    for (i = 0; i < slots.length; i++) {
      s = slots[i];
      if (!s || s.pos === 'GK') { continue; }
      /* 센터백은 공격 비중에서 뺀다(측면 수비수는 오버래핑 몫으로 남긴다) */
      g = posGroup(s.pos);
      if (g === 'DF' && !WIDE[s.pos]) { continue; }
      p = players[i] || null;
      ovr = p ? ratingOf(p) : 72;
      atk = (p && p.stats && typeof p.stats.atk === 'number') ? p.stats.atk : ovr;
      spd = (p && p.stats && typeof p.stats.spd === 'number') ? p.stats.spd : ovr;
      /* 실제 공격 가담 강도 — 공격력·속도, 없으면 OVR */
      pw = 0.55 + clamp(atk, 20, 99) / 100 * 0.55 + clamp(spd, 20, 99) / 100 * 0.25;
      base = g === 'FW' ? 2.40 : (g === 'MF' ? 1.35 : 0.75);
      if (WIDE[s.pos]) { base *= 1.25; }
      sx = (typeof s.x === 'number') ? s.x : 50;
      side = sx < 34 ? 'left' : (sx > 66 ? 'right' : 'center');
      opp = side === 'left' ? 'right' : 'left';
      off = Math.abs(sx - 50) / 50;                    /* 0 = 중앙, 1 = 터치라인 */
      wmain = side === 'center' ? 0 : 1;
      w = { left: 0, center: 0, right: 0 };
      if (wmain) {
        w[side] = 1 + off * 1.65;
        w.center = 0.72 + (1 - off) * 1.05;
        w[opp] = 0.12 + (1 - off) * 0.35;
      } else {
        w.center = 1.25; w.left = 0.42; w.right = 0.42;
      }
      if (MIDP[s.pos]) { w.center *= 1.15; }
      if (s.pos === 'ST' || s.pos === 'CF') { w.center *= 1.20; w.left *= 1.15; w.right *= 1.15; }
      /* 선수 성향(라커룸 7종) — 창의·기교는 측면, 화합·냉정은 중앙 */
      var lk = p && p.lock;
      if (lk === 'crea') { w.left *= 1.16; w.right *= 1.16; }
      else if (lk === 'tech') { w.left *= 1.12; w.right *= 1.12; }
      else if (lk === 'tune') { w.center *= 1.18; }
      else if (lk === 'calm') { w.center *= 1.08; }
      else if (lk === 'bold') { w[side] = (w[side] || 0) * 1.06; }
      /* 개성(특기) — 질풍·괴짜는 측면, 예술가·지휘관은 중앙 */
      var tr = p && p.trait;
      if (tr === 'gale' || tr === 'odd') { w.left *= 1.10; w.right *= 1.10; }
      else if (tr === 'artist' || tr === 'leader') { w.center *= 1.10; }
      /* 주발 — 같은 쪽 발이면 터치라인 유지, 반대발이면 안쪽으로 접는다 */
      var ft = (p && p.foot) ? String(p.foot).toUpperCase() : '';
      if (ft && wmain) {
        var nat = (side === 'left' && ft.indexOf('L') >= 0) || (side === 'right' && ft.indexOf('R') >= 0);
        if (nat) { w[side] *= 1.12; } else { w.center *= 1.16; }
      }
      /* 롤 — 윙백·윙어는 측면, 플레이메이커 계열은 중앙 */
      var rl = (p && p.role) ? String(p.role) : '';
      if (/WB|WF|LM|RM/.test(rl)) { w.left *= 1.10; w.right *= 1.10; }
      if (/AM|CM|DLP|AP|PM/.test(rl)) { w.center *= 1.08; }
      for (k in w) {
        if (!w.hasOwnProperty(k)) { continue; }
        v = w[k] * base * pw;
        if (!(v > 0)) { continue; }
        lanes[k] += v;
        if (!star[k] || v > star[k].v) { star[k] = { name: p ? p.name : s.pos, pos: s.pos, ovr: ovr, v: v }; }
      }
    }
    if (!(lanes.left + lanes.center + lanes.right)) { lanes.center = 1; }
    /* ⑷ 포메이션의 측면(wing·wideFwd)/중앙(center) 힘 */
    var wingF = 1 + Math.max(0, (mu.wing || 1) - 1) * 0.24 + Math.max(0, mu.wideFwd || 0) * 0.06;
    var cenF = 1 + Math.max(0, (mu.center || 1) - 1) * 0.30;
    /* 변형 대형 — W(윙백·윙어 두 줄)는 측면, D(더블 DM)는 중앙에 무게 */
    if (/W$/.test(key)) { wingF *= 1.16; cenF *= 0.92; }
    else if (/D$/.test(key)) { cenF *= 1.10; wingF *= 0.96; }
    lanes.left *= wingF; lanes.right *= wingF; lanes.center *= cenF;
    /* ⑸ 감독 전술 — width·crossBias·전술 key */
    var sW = (st.width || 0) / 50;
    if (sW) { lanes.left *= 1 + sW; lanes.right *= 1 + sW; lanes.center *= 1 - sW * 0.55; }
    if ((st.crossBias || 1) > 1.2) {
      var cb = (st.crossBias - 1) * 0.22;
      lanes.left *= 1 + cb; lanes.right *= 1 + cb;
    }
    if (st.key === 'tikitaka') { lanes.center *= 1.15; lanes.left *= 0.95; lanes.right *= 0.95; }
    else if (st.key === 'hybrid3241') { lanes.center *= 1.10; }
    else if (st.key === 'direct') { lanes.left *= 1.10; lanes.right *= 1.10; lanes.center *= 0.94; }
    else if (st.key === 'counter') { lanes.center *= 1.06; }
    /* 같은 포메이션·전술이라도 구단마다 조금 다르게 — 구단·감독 이름 해시로 ±4%(매번 같은 값) */
    var seed = key + '|' + (st.key || '') + '|' + (opt.teamId || opt.managerName || '') + '|' + ((players[0] && players[0].name) || '');
    var h = 0, si;
    for (si = 0; si < seed.length; si++) { h = (h * 31 + seed.charCodeAt(si)) >>> 0; }
    lanes.left *= 0.96 + ((h % 9) / 100);
    lanes.center *= 0.96 + (((h >> 4) % 9) / 100);
    lanes.right *= 0.96 + (((h >> 8) % 9) / 100);
    lanes.left = Math.max(0.01, lanes.left); lanes.center = Math.max(0.01, lanes.center); lanes.right = Math.max(0.01, lanes.right);
    var total = lanes.left + lanes.center + lanes.right || 1;
    var share = {
      left: Math.round(lanes.left / total * 100),
      center: Math.round(lanes.center / total * 100),
      right: Math.round(lanes.right / total * 100)
    };
    var diff = 100 - (share.left + share.center + share.right);
    if (diff) {
      var big = share.left >= share.center && share.left >= share.right ? 'left' : (share.right >= share.center ? 'right' : 'center');
      share[big] += diff;
    }
    var main = 'center';
    if (share.right > share.center && share.right >= share.left) { main = 'right'; }
    else if (share.left > share.center && share.left > share.right) { main = 'left'; }
    /* 위험 선수 — OVR · 공격 지표 · 전방 가중치 순 */
    var cand = [];
    for (i = 0; i < players.length; i++) {
      p = players[i];
      if (!p || p.pos === 'GK') { continue; }
      ovr = ratingOf(p);
      var x2 = i < slots.length ? slots[i].x : 50;
      var sd = x2 < 34 ? 'left' : (x2 > 66 ? 'right' : 'center');
      g = posGroup(p.pos);
      var threat = ovr + (g === 'FW' ? 11 : (g === 'MF' ? 6 : 0)) + ((p.stats && p.stats.atk) ? p.stats.atk * 0.14 : 0);
      /* v192 — 로비 스카우트 카드에 상대 에이스의 핵심 스탯/특기를 또렷하게 보여 준다. */
      var subMap = DS.subStats ? DS.subStats(p) : null, topKey = '', topVal = -1, topName = '', tk;
      if (subMap) {
        for (tk in subMap) {
          if (subMap.hasOwnProperty(tk) && typeof subMap[tk] === 'number' && subMap[tk] > topVal) { topVal = subMap[tk]; topKey = tk; }
        }
      }
      if (topKey && DS.subStatOf) { topName = (DS.subStatOf(topKey) || {}).name || ''; }
      var roleDef = (p.role && DS.roleOf) ? DS.roleOf(p.role) : null;
      cand.push({
        name: p.name, pos: p.pos, foot: p.foot || '', role: p.role || '', roleName: roleDef ? roleDef.name : '',
        ovr: ovr, lane: sd, laneKo: LANE_KO[sd], threat: Math.round(threat * 10) / 10, x: x2,
        skill: p.skill || '', topStat: topName ? { name: topName, val: topVal } : null
      });
    }
    /* v194 ② — 동점일 때 순서를 고정한다(위협도 → OVR → 이름).
       예전에는 threat 만 비교해, 같은 값이면 배열 순서에 따라 '에이스'가 달라 보였다. */
    cand.sort(function (a, b) {
      if (b.threat !== a.threat) { return b.threat - a.threat; }
      if (b.ovr !== a.ovr) { return b.ovr - a.ovr; }
      var an = String(a.name || ''), bn = String(b.name || '');
      return an < bn ? -1 : (an > bn ? 1 : 0);
    });
    var danger = cand.slice(0, 2);
    /* 팁 3줄 — ⑴ 포메이션 운영 + 실제 주 루트 ⑵ 전술 카운터 ⑶ 경계 선수 저격 */
    var tips = [];
    var laneKo = LANE_KO[main];
    tips.push(key + ' ' + ops.op + ' — ' + laneKo + ' ' + share[main] + '%로 전개, ' + ops.exec[main]);
    if (st.counterPress >= 3) { tips.push('상대 ' + st.name + ' · 후방 짧은 패스 대신 GK 롱킥·직선 롤로 1선을 건너뛰어라'); }
    else if (st.key === 'counter') { tips.push('상대 두 줄 블록 · 라인을 올려 조르되 탈취 직후 역습 대비 2명은 남겨라'); }
    else if (st.crossBias >= 1.8) { tips.push('상대 크로스 성향 ' + st.crossBias.toFixed(1) + ' · 겹쳐 오는 풀백과 윙어의 터치라인을 먼저 지워라'); }
    else if (st.key === 'tikitaka') { tips.push('상대 짧은 패스 위주 · 지시 "압박 강도: 전방 압박"으로 후방 빌드업을 끊어라'); }
    else if (st.key === 'direct') { tips.push('상대 직선 롱볼 · 수비 라인을 내리고 세컨볼을 선점해라'); }
    else { tips.push('상대 균형형 · 초반 15분은 라인을 지키며 패턴을 읽어라'); }
    if (danger[0]) {
      var d0 = danger[0], how;
      if (d0.pos === 'LWF' || d0.pos === 'RWF' || d0.pos === 'LWB' || d0.pos === 'RWB') { how = '풀백 1:1과 안쪽 커버를 겹쳐 터치라인으로 몰아라'; }
      else if (d0.pos === 'ST' || d0.pos === 'CF') { how = '볼을 받기 전에 CB가 몸을 붙이고 최종 라인을 벗어나지 마라'; }
      else if (d0.pos === 'AM' || d0.pos === 'CM') { how = 'DM을 그림자처럼 붙여 전진 패스를 받기 전에 끊어라'; }
      else { how = '볼을 받기 전에 몸을 붙여라'; }
      tips.push('경계: ' + d0.name + '(' + d0.pos + '·' + d0.laneKo + '·OVR ' + d0.ovr + ') — ' + how);
    }
    var press = clamp((f.metrics ? f.metrics.press : 70) + st.press, 20, 99);
    var depth = clamp((f.metrics ? f.metrics.line : 65) + st.line, 15, 99);
    return {
      formation: key, formationTag: f.tag || '', formationDesc: f.desc || '',
      op: ops.op, opsExec: ops.exec,
      styleKey: st.key, styleName: st.name, styleLine: STYLE_DESC[st.key] || STYLE_DESC.balanced, manager: opt.managerName || '',
      lanes: share, mainLane: main, mainLaneKo: laneKo,
      laneStar: star,
      danger: danger, press: press, depth: depth,
      highLine: depth >= 72, lowBlock: depth <= 54,
      tips: tips
    };
  };

  /* ─────────────────────────  현대 롤  ───────────────────────── */
  /* v57 — 초보자용 롤 설명.
     유저 요청: "움직임 설명도 모르는 사람이 많으니". '하프스페이스·수적 우위·빌드업·레지스타'
     같은 축구 용어 대신 **경기 중 그 선수가 어디로 뛰고 무엇을 하는지**를 그대로 적는다.
       desc — 한두 문장 요약(클럽 롤 목록·진화 모달 공용)
       run  — 진화 모달의 '경기 중 움직임' 한 줄(더 구체적인 장면)
       gain — 진화로 영구히 오르는 능력치(스피드/공격/수비 3종 + 8대 세부 스탯).
              v57부터 **기본기(s·t·p)와 OVR·잠재력은 건드리지 않는다**(v54 설계 그대로 —
              잠재 상한·성장 곡선·전력 밸런스가 흔들리지 않고, 반복 진화로 OVR을 파밍할 수 없다).
              p.roleBonus 에 담겨 레벨업·시즌 전환·statSheet 재계산에도 그대로 남는다. */
  var ROLES = [
    { key: 'poacher',   name: '포처',            en: 'Poacher',        pos: ['ST', 'CF'],          need: 3,
      desc: '골문 바로 앞에서만 기다리다가, 마지막 패스가 오면 문전에서 바로 슛을 때립니다.',
      run: '상대 수비 어깨 뒤에 붙어 있다가 골문 앞으로 쇄도합니다 — 우리 진영 수비에는 거의 내려오지 않습니다.',
      gain: { atk: 7, fin: 8 } },
    { key: 'false9',    name: '폴스 나인',        en: 'False 9',        pos: ['CF', 'ST', 'AM'],    need: 3,
      desc: '최전방에서 미드필드까지 내려와 공을 돌린 뒤, 수비수 뒤 빈 공간으로 다시 뛰어듭니다.',
      run: '공을 받으러 중앙까지 내려왔다가, 동료가 공을 잡으면 곧바로 골문 쪽으로 다시 달립니다.',
      gain: { atk: 4, pas: 9 } },
    { key: 'target',    name: '타겟맨',           en: 'Target Man',     pos: ['ST', 'CF'],          need: 3,
      desc: '수비수를 등으로 밀어내고 서서, 높이 오는 공을 머리로 동료에게 떨어뜨려 줍니다.',
      run: '골문 앞 중앙에 서서 수비수와 몸으로 버티고, 높은 공이 오면 머리로 떨어뜨리거나 돌려 줍니다.',
      gain: { atk: 5, phy: 10 } },
    { key: 'inverted',  name: '인버티드 윙어',    en: 'Inverted Winger', pos: ['LWF', 'RWF'],       need: 3,
      desc: '측면에서 시작해 안쪽으로 접어 들어와, 골문 근처에서 슛을 노립니다.',
      run: '측면에서 출발해 중앙으로 접어 들어오며, 골문 근처에서 오른발(왼발)로 감아차기를 노립니다.',
      gain: { atk: 6, drb: 6 } },
    { key: 'b2b',       name: '박스 투 박스',     en: 'Box to Box',     pos: ['CM', 'DM', 'AM'],    need: 3,
      desc: '우리 진영부터 상대 골문 앞까지 쉬지 않고 오르내리며, 공을 빼앗고 다시 받습니다.',
      run: '상대 공격을 우리 진영까지 따라 내려가 막고, 공을 잡으면 상대 골문 앞까지 다시 올라갑니다.',
      gain: { atk: 2, def: 3, phy: 7 } },
    { key: 'regista',   name: '레지스타',         en: 'Regista',        pos: ['DM', 'CM'],          need: 3,
      desc: '수비수 바로 앞에서 공을 가장 많이 받아, 한 박자 쉬고 앞으로 긴 패스를 넣습니다.',
      run: '중앙 뒤쪽에 서서 동료에게 공을 넘겨주고, 앞으로 길게 찔러주는 패스를 담당합니다.',
      gain: { pas: 12, def: 2 } },
    { key: 'mezzala',   name: '메짤라',           en: 'Mezzala',        pos: ['CM', 'AM'],          need: 4,
      desc: '중앙에서 측면 빈 공간으로 빠져나와 패스를 연결하고 중거리·침투 슛을 노립니다.',
      run: '중앙과 측면 사이를 오가며, 빈 곳으로 뛰어나가 공을 받고 중거리 슛·골문 침투를 노립니다.',
      gain: { atk: 3, pas: 6, drb: 4 } },
    { key: 'bpd',       name: '볼플레잉 수비수',  en: 'Ball-Playing CB', pos: ['CB'],               need: 3,
      desc: '수비수지만 공을 직접 몰고 나와, 골키퍼 대신 첫 패스를 시작합니다.',
      run: '우리 골문 앞에서 공을 받아 직접 앞으로 운반하고, 압박을 받으면 옆·앞으로 안전하게 넘깁니다.',
      gain: { def: 3, pas: 8 } },
    { key: 'ifb',       name: '인버티드 풀백',    en: 'Inverted Full-back', pos: ['LB', 'RB', 'LWB', 'RWB'], need: 4,
      desc: '측면 수비수인데, 공을 잡을 때는 중앙으로 들어와 미드필더처럼 패스를 받아 줍니다.',
      run: '수비할 때는 측면에 서고, 공격할 때는 중앙으로 접혀 들어가 미드필더처럼 패스를 받아 줍니다.',
      gain: { def: 3, pas: 5 } },
    { key: 'wingback',  name: '공격형 윙백',      en: 'Attacking Wing-back', pos: ['LWB', 'RWB', 'LB', 'RB'], need: 3,
      desc: '터치라인을 따라 상대 진영 끝까지 올라가 크로스를 올립니다.',
      run: '측면 끝까지 올라가 크로스를 올리고, 공을 잃으면 곧바로 자기 진영 측면으로 내려옵니다.',
      gain: { atk: 4, cro: 6 } },
    { key: 'sweeper',   name: '스위퍼 키퍼',      en: 'Sweeper Keeper', pos: ['GK'],                need: 3,
      desc: '골문을 비우고 수비 라인 뒤까지 나와 공을 쓸어내며, 짧은 패스로 공격을 시작합니다.',
      run: '골문 앞에만 있지 않고 수비수 뒤 빈 공간까지 나와 걷어내고, 잡은 공은 짧게 넘겨 공격을 시작합니다.',
      gain: { def: 4, pas: 8, gk: 6 } }   /* v58 — GK 는 이 세 상승치를 위치선정(def)·킥·배급(pas)·반사신경(gk)으로 받는다 */
  ];
  DS.ROLES = ROLES;
  DS.roleOf = function (key) {
    var i;
    for (i = 0; i < ROLES.length; i++) { if (ROLES[i].key === key) { return ROLES[i]; } }
    return null;
  };
  DS.rolesFor = function (pos) {
    var out = [], i;
    for (i = 0; i < ROLES.length; i++) { if (ROLES[i].pos.indexOf(pos) >= 0) { out.push(ROLES[i]); } }
    return out;
  };

  /* ── v57 — 롤 진화 상승치(영구 보너스) ──
     유저 요청: "롤 진화시 뭐가 플러스 되는지 알고싶어".
     · 상승치는 **스피드/공격/수비 3종(atk·def)** 과 **8대 세부 스탯(fin·pas·drb·cro·phy·gk)** 에만 붙는다.
       기본기(s·t·p)·OVR·잠재력은 건드리지 않는다 — v54 설계(롤 gain 은 OVR·전력을 흔들지 않는다) 그대로.
     · 저장 위치는 `p.roleBonus` 하나. `DS.statSheet()`·`DS.subStats()` 가 읽으므로 레벨업·특훈·
       시즌 전환·포지션 변경으로 능력치를 다시 계산해도 사라지지 않는다(v56까지는 p.stats.atk/def 를
       직접 더해 다음 재계산에 덮어써졌다).
     · 진화할 때마다 **새 롤의 상승치로 교체**한다(누적하지 않음) → 롤을 오가며 능력치를
       무한히 쌓는 악용이 불가능하다. */
  var ROLE_GAIN_LABEL = {
    atk: '공격', def: '수비',
    fin: '결정력', pas: '패스', drb: '드리블', cro: '크로스', phy: '몸싸움',
    gk: '반사신경'   /* v58 — GK 스탯이 'GK선방' 1종에서 6종으로 나뉘어, 롤 gk 상승치는 반사신경으로 들어간다 */
  };
  DS.ROLE_GAIN_LABEL = ROLE_GAIN_LABEL;
  DS.ROLE_GAIN_ORDER = ['atk', 'def', 'fin', 'pas', 'drb', 'cro', 'phy', 'gk'];
  /* 롤 gain 을 고정 키 순서의 {키: 0} 객체로 정규화한다(옛 세이브의 부분 필드도 안전) */
  function roleGainNorm(g) {
    var o = {}, i, k;
    for (i = 0; i < DS.ROLE_GAIN_ORDER.length; i++) {
      k = DS.ROLE_GAIN_ORDER[i];
      o[k] = (g && typeof g[k] === 'number' && isFinite(g[k])) ? g[k] : 0;
    }
    return o;
  }
  DS.roleGainNorm = roleGainNorm;
  /* 진화 모달용 — [{ k, label, v }] (0 제외) */
  DS.roleGainList = function (r) {
    var g = roleGainNorm(r && r.gain), out = [], i, k;
    for (i = 0; i < DS.ROLE_GAIN_ORDER.length; i++) {
      k = DS.ROLE_GAIN_ORDER[i];
      if (g[k]) { out.push({ k: k, label: ROLE_GAIN_LABEL[k] || k, v: g[k] }); }
    }
    return out;
  };
  /* 지금 선수에게 적용 중인 롤 보너스(없으면 null) */
  DS.roleBonusOf = function (p) {
    if (!p || !p.roleBonus) { return null; }
    return roleGainNorm(p.roleBonus);
  };
  DS.roleBonusTotal = function (p) {
    var b = DS.roleBonusOf(p), t = 0, i, k;
    if (!b) { return 0; }
    for (i = 0; i < DS.ROLE_GAIN_ORDER.length; i++) { k = DS.ROLE_GAIN_ORDER[i]; t += Math.abs(b[k]); }
    return t;
  };
  /* 진화 — 롤을 바꾸고 상승치를 새 롤 것으로 교체한다(누적 없음). */
  DS.applyRole = function (p, key) {
    var r = DS.roleOf(key);
    if (!p || !r) { return null; }
    p.role = key;
    p.roleBonus = roleGainNorm(r.gain);
    p._sub = null; p._subKey = null;
    p.stats = statSheet(p);
    return p.roleBonus;
  };
  /* 옛 세이브 보정 — 롤이 있는데 상승치가 없으면 지금 롤 기준으로 한 번 채운다(없을 때만). */
  DS.ensureRoleBonus = function (p) {
    if (!p || !p.role || p.roleBonus) { return false; }
    var r = DS.roleOf(p.role);
    if (!r) { return false; }
    p.roleBonus = roleGainNorm(r.gain);
    p._sub = null; p._subKey = null;
    p.stats = statSheet(p);
    return true;
  };
  /* v23 — 이적시장 매물은 포지션·등급·나이에 맞는 롤을 달고 나온다 (전부 '롤 없음'이던 문제 수정).
     등급이 높고 경험이 많을수록 상위 롤(need 높은 롤)이 붙는다. */
  DS.pickRoleFor = function (p) {
    if (!p) { return null; }
    var list = DS.rolesFor(p.pos) || [], i, pool = [], hi = [], lo = [];
    if (!list.length) { return null; }
    var rar = { dong: 0, eun: 1, geum: 2, legend: 3 }[p.rarity];
    if (typeof rar !== 'number') { rar = 0; }
    var age = p.age || 24;
    /* 상위 롤을 달 확률: 레전드 90% · 금 70% · 은 45% · 동 20% (30세 이상은 +15%p) */
    var pHi = (rar >= 3 ? 0.9 : (rar === 2 ? 0.7 : (rar === 1 ? 0.45 : 0.2))) + (age >= 30 ? 0.15 : 0);
    for (i = 0; i < list.length; i++) {
      if (list[i].need >= 4) { hi.push(list[i]); } else { lo.push(list[i]); }
    }
    if (!hi.length) { pool = lo; }
    else if (!lo.length) { pool = hi; }
    else { pool = (Math.random() < pHi) ? hi : lo; }
    if (!pool.length) { pool = list; }
    return pool[Math.floor(Math.random() * pool.length)].key;
  };

  /* ── v51 — 1군 포지션 변경 · v59부터 등급별 차등 비용 ──
     새 포지션에 맞는 전술 롤을 다시 고른다. 지금 롤이 새 포지션에서도 쓸 수 있으면 그대로 두고,
     아니면 기존 pickRoleFor 규칙(등급·나이)으로 새 포지션 롤을 고른다.
     롤이 없던 선수(Lv.3 미만)는 롤 없이 둔다 — 레벨업 후 진화 흐름을 건드리지 않는다. */
  /* v59 — 등급별 포지션 변경 비용(호진님 지시). 등급이 높을수록 비싸다.
     동 2,500 · 은 4,000 · 금 6,000 · 레전드 9,000 — 게임 안에서 포지션 변경 1회에 내는 금화. */
  DS.POS_CHANGE_COSTS = { dong: 2500, eun: 4000, geum: 6000, legend: 9000 };
  DS.POS_CHANGE_COST = 5000;   /* v51 값 — 등급을 모르는 선수·옛 세이브의 fallback */
  DS.posChangeCostFor = function (p) {
    var c = DS.POS_CHANGE_COSTS, k = p && p.rarity, v = c ? c[k] : null;
    if (typeof v === 'number' && v > 0) { return v; }
    return DS.POS_CHANGE_COST || 5000;
  };
  DS.roleForPos = function (p, pos) {
    if (!p || !p.role) { return null; }
    var list = DS.rolesFor(pos) || [], i;
    for (i = 0; i < list.length; i++) { if (list[i].key === p.role) { return p.role; } }
    var q = { pos: pos, rarity: p.rarity, age: p.age };
    return DS.pickRoleFor(q) || null;
  };

  /* ─────────────────────────  라커룸 성향  ───────────────────────── */
  var LOCKER = [
    { key: 'fight', name: '승부욕', color: '#F4364C', desc: '지는 순간을 견디지 못한다. 추격·결승 골 확률 상승.' },
    { key: 'crea',  name: '창의',   color: '#FF9A1F', desc: '예측 불가한 발상. 패스·찬스 창출 상승.' },
    { key: 'dev',   name: '헌신',   color: '#2FD07A', desc: '몸을 아끼지 않는다. 압박·태클·체력 유지 상승.' },
    { key: 'calm',  name: '냉정',   color: '#3FB6FF', desc: '흔들리지 않는다. 실점 후 집중력·수비 안정 상승.' }
  ];
  DS.LOCKER = LOCKER;
  DS.lockOf = function (key) {
    var i;
    for (i = 0; i < LOCKER.length; i++) { if (LOCKER[i].key === key) { return LOCKER[i]; } }
    return LOCKER[0];
  };
  /* ── v38 — 성향이 실제 플레이에 미치는 계수표 ──
     match.js(경기 AI)와 game.js(훈련·분위기 UI)가 같은 표를 읽는다. 값은 모두 '가산 계수'다.
     shoot/through/cross/press/tackle = 확률 가산, err = 패스 오차 감소율, stamina = 체력 소모 감소율,
     train = 훈련 성장 배율. */
  DS.LOCK_FX = {
    fight: { shoot: 0.10, press: 0.10, tackle: 0.05, stamina: 0,      err: 0,     train: 1.12,
      label: '슈팅 시도 +10% · 압박 +10%', trainLabel: '훈련 성장 ×1.12' },
    crea:  { shoot: 0.04, through: 0.16, cross: 0.08, dribble: 0.10, press: 0,  err: 0,     train: 1.06,
      label: '스루패스 +16% · 전환·크로스 +8%', trainLabel: '훈련 성장 ×1.06' },
    dev:   { press: 0.14, tackle: 0.10, stamina: 0.12, shoot: 0, through: 0, cross: 0, err: 0, train: 1.25,
      label: '압박 +14% · 태클 +10% · 체력 −12%', trainLabel: '훈련 성장 ×1.25' },
    calm:  { err: 0.14, tackle: 0.04, shoot: 0, through: 0, cross: 0, press: 0, stamina: 0.04, train: 1.08,
      label: '패스 오차 −14% · 실점 억제', trainLabel: '훈련 성장 ×1.08' }
  };
  DS.lockFxOf = function (key) {
    return DS.LOCK_FX[key] || { shoot: 0, press: 0, tackle: 0, stamina: 0, err: 0, train: 1, label: '', trainLabel: '' };
  };
  DS.lockCounts = function (list) {
    var c = { fight: 0, crea: 0, dev: 0, calm: 0 }, i, k;
    for (i = 0; i < (list || []).length; i++) {
      k = list[i] && list[i].lock;
      if (k && typeof c[k] === 'number') { c[k] += 1; }
    }
    return c;
  };
  /* 훈련 성장 배율 — 성향 + 성실/기복 개성(TRAITS)까지 반영 */
  DS.trainMultOf = function (p) {
    var m = DS.lockFxOf(p && p.lock).train || 1;
    /* v125 — 개성의 훈련 계수는 TRAITS.fx.train 한 곳에서 온다(성실 +10% · 기복 −6% · 투혼 +4%) */
    var fx = DS.traitFxOf(p);
    if (fx && typeof fx.train === 'number') { m *= 1 + fx.train; }
    return Math.round(m * 100) / 100;
  };
  /* ── v38 — 라커룸 분위기: 사기 + 최근 연승/연패 흐름 ──
     form 은 오래된 것 → 최신 순서의 'W'|'D'|'L' 배열. */
  DS.teamMood = function (morale, form) {
    var f = (form || []).slice(-5), i, w = 0, d = 0, l = 0, streak = 0, dir = '';
    for (i = f.length - 1; i >= 0; i--) {
      if (!dir) { dir = f[i]; streak = 1; }
      else if (f[i] === dir) { streak += 1; }
      else { break; }
    }
    for (i = 0; i < f.length; i++) {
      if (f[i] === 'W') { w++; } else if (f[i] === 'D') { d++; } else { l++; }
    }
    var delta = 0;
    if (dir === 'W') { delta = streak >= 3 ? 10 : (streak === 2 ? 6 : 3); }
    else if (dir === 'L') { delta = streak >= 3 ? -12 : (streak === 2 ? -8 : -4); }
    var score = clamp(Math.round((typeof morale === 'number' ? morale : 66) + delta), 0, 100);
    var label = score >= 78 ? '상승세' : (score >= 62 ? '안정' : (score >= 46 ? '보통' : (score >= 34 ? '흔들림' : '위기')));
    var color = score >= 78 ? '#2f8f62' : (score >= 62 ? '#3f7fb8' : (score >= 46 ? '#b07d1f' : '#c0432f'));
    var desc = dir === 'W' ? (streak + '연승 — 자신감이 붙어 압박·슈팅이 살아납니다')
      : (dir === 'L' ? (streak + '연패 — 실점 후 집중력이 떨어집니다. 일갈·휴식으로 사기를 올리세요')
        : '최근 흐름이 고릅니다. 전술 카드로 템포를 바꿔 보세요');
    /* 경기 결정력 계수 — 사기 66이 기준선(1.00), ±6% 상한 */
    var mult = clamp(1 + (score - 66) * 0.0017, 0.94, 1.06);
    return { score: score, label: label, color: color, desc: desc, delta: delta,
      streak: streak, dir: dir, win: w, draw: d, loss: l, form: f, mult: Math.round(mult * 1000) / 1000 };
  };

  /* 성향 시너지: 같은 성향 3명 이상이면 발동 */
  DS.lockSynergy = function (list) {
    var cnt = {}, i, k, out = [];
    for (i = 0; i < LOCKER.length; i++) { cnt[LOCKER[i].key] = 0; }
    for (i = 0; i < list.length; i++) { if (list[i] && list[i].lock) { cnt[list[i].lock] = (cnt[list[i].lock] || 0) + 1; } }
    for (i = 0; i < LOCKER.length; i++) {
      k = LOCKER[i].key;
      if (cnt[k] >= 3) {
        out.push({
          key: k, name: LOCKER[i].name, count: cnt[k],
          tier: cnt[k] >= 5 ? 2 : 1,
          value: cnt[k] >= 5 ? 6 : 3
        });
      }
    }
    return out;
  };

  /* ─────────────────────────  전술 카드  ───────────────────────── */
  /* cost: 모멘텀 소모, dur: 지속 초(경기 내부 시간) */
  /* ─────────────────────────  전술 카드 24종 (v131 상향)  ─────────────────────────
     cost: 모멘텀 소모, dur: 지속 초(경기 내부 시간 · 90분 = 168초)
     v131 — 카드 1장을 켜면 **경기장 안에서 바로 느껴지도록** 지속시간을 +4~6초 올리고
     코스트를 2~4 낮췄다(득점 밸런스는 엔진 계수로 따로 잡았다). affects = 발밑 오라가 붙는 라인. */
  var CARDS = [
    /* ── v173 — 보급형 기본 전술 카드 3장 (새 구단이 처음 받는 입문용 덱) ──
       호진 님 지시(2026-12-14): "새 구단은 보급형 기본 전술 카드 3장만 보유하고 시작" +
       "해금 카드보다 코스트가 높거나 지속시간이 짧은 입문용".
       효과 축(fx)은 해금 카드와 같은 계열을 쓰되, 같은 축의 상위 카드보다
       코스트가 높고(34/32/30) 지속이 짧다(14/16/16초) — 게겐프레싱 30/28 · 원톱 봉쇄 26/30 · 후방 빌드업 20/30.
       그래서 한 번 쓰면 모멘텀을 더 먹고 더 빨리 꺼진다. 나머지 24종은 잠금 상태로 시작한다. */
    { key: 'bpress',   name: '보급형 압박',      en: 'BASIC PRESS', tag: '압박', icon: 'press', basic: true,
      cost: 34, dur: 14, color: '#9ba65e', affects: 'ALL',
      desc: '전원이 한 발씩 나가 공을 몰아붙인다. 짧게 끝나는 입문용 압박이다.', fx: 'press' },
    { key: 'bguard',   name: '보급형 수비',      en: 'BASIC BLOCK', tag: '수비', icon: 'shield', basic: true,
      cost: 32, dur: 16, color: '#6b8aa6', affects: 'DF',
      desc: '수비 라인을 내려 골문 앞을 지킨다. 짧게 끝나는 입문용 수비다.', fx: 'def' },
    { key: 'bpass',    name: '보급형 짧은 패스', en: 'BASIC PASS',  tag: '전개', icon: 'boot', basic: true,
      cost: 30, dur: 16, color: '#6f9c78', affects: 'DF',
      desc: '골키퍼부터 짧게 이어 가며 점유를 지킨다. 짧게 끝나는 입문용 전개다.', fx: 'build' },
    { key: 'gegen',    name: '게겐프레싱',      en: 'GEGENPRESS',  tag: '압박', icon: 'press',
      cost: 30, dur: 28, color: '#e2553f', affects: 'ALL',
      desc: '전원이 앞으로 나가 6초 안에 공을 되찾는다. 태클 성공률 · 상대 패스 실패율 급증.', fx: 'press' },
    { key: 'halfspace', name: '하프스페이스 침투', en: 'HALF-SPACE', tag: '공격', icon: 'run',
      cost: 28, dur: 26, color: '#8a5cd6', affects: 'FW',
      desc: '윙어가 안쪽으로 접어 들어가 수비 라인 사이로 침투한다. 슈팅 정확도 상승.', fx: 'atk' },
    { key: 'isolate',  name: '원톱 봉쇄',       en: 'ISOLATE',     tag: '수비', icon: 'shield',
      cost: 26, dur: 30, color: '#3f7fb8', affects: 'DF',
      desc: '상대 최전방을 고립시켜 지원을 끊는다. 상대 공격 전개력 하락.', fx: 'def' },
    { key: 'build',    name: '후방 빌드업',      en: 'BUILD-UP',    tag: '전개', icon: 'boot',
      cost: 20, dur: 30, color: '#2f8f62', affects: 'DF',
      desc: '골키퍼가 짧게 시작해 수적 우위를 만든다. 점유율 · 패스 성공률 상승.', fx: 'build' },
    { key: 'joker',    name: '조커 타임',        en: 'JOKER TIME',  tag: '템포', icon: 'zap',
      cost: 24, dur: 24, color: '#e8a33a', affects: 'ALL',
      desc: '교체 선수와 함께 템포를 끌어올린다. 전 선수 이동 속도 상승.', fx: 'tempo' },
    { key: 'setpiece', name: '세트피스 트릭',    en: 'SET PIECE',   tag: '세트피스', icon: 'flag',
      cost: 28, dur: 10, color: '#b662c9', affects: 'FW',
      desc: '연습한 세트피스 패턴으로 결정적 한 번을 만든다. 즉시 고확률 슈팅.', fx: 'setpiece' },
    { key: 'linebreak', name: '뒷공간 침투',     en: 'LINE BREAK',  tag: '공격', icon: 'arrow',
      cost: 28, dur: 26, color: '#4aa8e0', affects: 'FW',
      desc: '수비 라인 뒤 공간으로 스루패스를 찔러 넣는다. 결정적 패스 확률 상승.', fx: 'through' },
    { key: 'trigger',  name: '선제 압박',        en: 'PRESS TRIGGER', tag: '압박', icon: 'target',
      cost: 22, dur: 22, color: '#c8c23a', affects: 'MF',
      desc: '백패스 순간을 신호로 전방 압박을 시작한다. 즉시 태클 2회 보장.', fx: 'trigger' },
    { key: 'tikitaka', name: '티키타카',         en: 'TIKI-TAKA',    tag: '전개', icon: 'pass',
      cost: 22, dur: 26, color: '#38a86b', affects: 'MF',
      desc: '짧은 원투패스로 상대를 벗겨낸다. 패스 속도·성공률 상승, 모멘텀 회복 증가.', fx: 'tiki' },
    { key: 'offside',  name: '오프사이드 트랩',  en: 'OFFSIDE TRAP', tag: '수비', icon: 'flag',
      cost: 24, dur: 22, color: '#2f7fb8', affects: 'DF',
      desc: '수비 라인이 동시에 전진해 상대 침투를 오프사이드로 잡아낸다.', fx: 'offside' },
    { key: 'longshot', name: '중거리 슛',        en: 'LONG RANGE',  tag: '공격', icon: 'bolt',
      cost: 28, dur: 24, color: '#d2691e', affects: 'MF',
      desc: '박스 밖에서도 과감하게 때린다. 슈팅 사거리·정확도가 크게 올라간다.', fx: 'longshot' },
    { key: 'roar',     name: '감독의 일갈',      en: 'TEAM TALK',   tag: '템포', icon: 'shout',
      cost: 18, dur: 18, color: '#c8a83a', affects: 'ALL',
      desc: '벤치의 일갈로 전 선수가 달아오른다. 즉시 모멘텀 회복 + 전원 스피드 상승.', fx: 'roar' },
    /* ── v39 — 전술 카드 6종 추가 (총 18종) ── */
    { key: 'false9',   name: '폴스 나인',       en: 'FALSE 9',     tag: '공격', icon: 'run',
      cost: 28, dur: 26, color: '#d1553f', affects: 'FW',
      desc: '최전방이 내려와 연계하고 2선이 그 자리로 침투한다. 슈팅 시도·스루패스 크게 상승.', fx: 'false9' },
    { key: 'invert',   name: '인버티드 풀백',   en: 'INVERTED FB', tag: '전개', icon: 'pass',
      cost: 22, dur: 30, color: '#2f8f9e', affects: 'DF',
      desc: '풀백이 중원으로 접어 들어와 수적 우위를 만든다. 점유율·짧은 패스 연결 상승.', fx: 'invert' },
    { key: 'counter',  name: '압박 후 역습',     en: 'COUNTER',     tag: '압박', icon: 'zap',
      cost: 28, dur: 24, color: '#e07f2f', affects: 'ALL',
      desc: '탈취한 순간 곧바로 세로로 찌른다. 되찾은 볼이 최전방 뒤공간으로 빠르게 향한다.', fx: 'counter' },
    { key: 'target',   name: '타겟맨 활용',     en: 'TARGET MAN',  tag: '공격', icon: 'target',
      cost: 24, dur: 28, color: '#a8762f', affects: 'FW',
      desc: '최전방이 볼을 등지고 지켜 세컨볼을 만든다. 크로스·헤더 결정력 상승.', fx: 'target' },
    { key: 'parkbus',  name: '파이브백 수비',   en: 'PARK THE BUS', tag: '수비', icon: 'shield',
      cost: 26, dur: 32, color: '#3a6f9e', affects: 'DF',
      desc: '수비 라인을 다섯 장으로 내려 박스를 잠근다. 리드 지키기·상대 결정력 하락.', fx: 'parkbus' },
    { key: 'jokersub', name: '슈퍼 조커',       en: 'SUPER SUB',   tag: '템포', icon: 'shout',
      cost: 20, dur: 26, color: '#b98a2f', affects: 'FW',
      desc: '후반 투입된 조커가 체력과 결정력을 끌어올린다. 후반 슈팅 정확도·체력 소모 개선.', fx: 'jokersub' },
    /* ── v131 — 전술 카드 6종 추가 (총 24종) ── */
    { key: 'sideover', name: '사이드 오버로드', en: 'SIDE OVERLOAD', tag: '공격', icon: 'run',
      cost: 28, dur: 26, color: '#d9a02f', affects: 'FW',
      desc: '윙어·풀백이 같은 측면에 겹쳐 서 수적 우위를 만든다. 크로스·컷백이 쏟아진다.', fx: 'sideov' },
    { key: 'acemark',  name: '에이스 대인 마킹', en: 'ACE MARK',   tag: '수비', icon: 'shield',
      cost: 26, dur: 30, color: '#c0432f', affects: 'DF',
      desc: '상대 최고 평점 키플레이어를 전담 수비가 따라붙어 지운다. 공을 못 잡게 만든다.', fx: 'acemark' },
    { key: 'control',  name: '템포 조절',       en: 'TEMPO CONTROL', tag: '전개', icon: 'pass',
      cost: 22, dur: 30, color: '#3f9e8f', affects: 'MF',
      desc: '공을 오래 쥐고 천천히 돌린다. 체력 소모가 크게 줄고 패스가 안정된다.', fx: 'control' },
    { key: 'sweeper',  name: '스위퍼 키퍼',     en: 'SWEEPER KEEPER', tag: '수비', icon: 'shield',
      cost: 24, dur: 28, color: '#2f7fb8', affects: 'GK',
      desc: '골키퍼가 라인 뒤로 나와 뒷공간을 쓸어담고, 잡은 공을 롱킥 역습으로 바로 넘긴다.', fx: 'sweeper' },
    { key: 'boxcut',   name: '박스 컷백',       en: 'BOX CUTBACK', tag: '공격', icon: 'arrow',
      cost: 28, dur: 24, color: '#2f8f62', affects: 'FW',
      desc: '측면을 돌파한 뒤 페널티 스팟 뒤로 잘라 넣는다. 달려드는 마무리 슈팅이 강해진다.', fx: 'boxcut' },
    { key: 'lastmin',  name: '라스트 미닛',     en: 'LAST MINUTE', tag: '템포', icon: 'zap',
      cost: 26, dur: 20, color: '#e2553f', affects: 'ALL',
      desc: '75분 이후·열세일 때 위력이 급증한다. 막판 전원이 올라가 마지막 한 골을 노린다.', fx: 'lastmin' }
  ];
  DS.CARDS = CARDS;
  DS.cardOf = function (key) {
    var i;
    for (i = 0; i < CARDS.length; i++) { if (CARDS[i].key === key) { return CARDS[i]; } }
    return null;
  };
  /* v173 — 새 구단은 '보급형 기본 전술 카드 3장'만 들고 시작한다(나머지 24종은 해금 대상). */
  DS.BASIC_CARDS = ['bpress', 'bguard', 'bpass'];
  DS.isBasicCard = function (key) { return DS.BASIC_CARDS.indexOf(key) >= 0; };
  /* v173 — 전술 덱 편성 화면의 단계별 해금 가격: 1장째 6,000 · 2장째 10,000 · 3장째부터 15,000 상한 고정.
     buys = 그 구단이 **지금까지 금화로 해금한 장수**(0부터). 기존 세이브의 자동 해금 카드는 세지 않는다 —
     그래서 새 구단도 기존 구단도 '첫 해금 6,000' 에서 같은 사다리로 시작한다. */
  DS.CARD_UNLOCK_PRICES = [6000, 10000, 15000];
  DS.cardUnlockPrice = function (buys) {
    var n = Math.max(0, Math.round(buys || 0));
    var P = DS.CARD_UNLOCK_PRICES;
    return P[Math.min(n, P.length - 1)];
  };
  DS.DEFAULT_DECK = DS.BASIC_CARDS.slice();
  /* v39 — 덱 편성 모달의 빠른 묶음 (v131 — 24종을 6개 묶음으로 나눠 한눈에 보여 준다) */
  /* v39 — 덱 목록에서 새 카드에 NEW 배지를 붙인다 */
  DS.NEW_CARDS = ['sideover', 'acemark', 'control', 'sweeper', 'boxcut', 'lastmin'];
  DS.NEW_CARDS_V39 = ['false9', 'invert', 'counter', 'target', 'parkbus', 'jokersub'];
  DS.CARD_GROUPS = [
    { key: 'basic',  name: '보급형', keys: ['bpress', 'bguard', 'bpass'] },
    { key: 'attack', name: '공격', keys: ['halfspace', 'linebreak', 'longshot', 'false9', 'target', 'sideover', 'boxcut'] },
    { key: 'press',  name: '압박', keys: ['gegen', 'trigger', 'counter'] },
    { key: 'defense', name: '수비', keys: ['isolate', 'offside', 'parkbus', 'acemark', 'sweeper'] },
    { key: 'build',  name: '전개', keys: ['build', 'tikitaka', 'invert', 'control'] },
    { key: 'tempo',  name: '템포·세트피스', keys: ['joker', 'roar', 'setpiece', 'jokersub', 'lastmin'] }
  ];

  /* ─────────────────────────  v22 — 전술 카드 고유 전략 일러스트  ─────────────────────────
     선수 얼굴 대신 카드마다 다른 전술보드 도트 일러스트(SVG)를 그린다.
     assets/tactics/{cardId}.webp 가 있으면 그 이미지가 먼저 표시되고, 없으면 이 SVG가 쓰인다. */
  var TACTIC_IMG = {};
  DS.TACTIC_IMG = TACTIC_IMG;
  var TART_CACHE = {};

  function tDot(x, y, c, r) {
    return '<circle cx="' + x + '" cy="' + y + '" r="' + (r || 3.4) + '" fill="' + c + '" stroke="#0a231d" stroke-width="1"/>';
  }
  function tBall(x, y) {
    return '<circle cx="' + x + '" cy="' + y + '" r="2.6" fill="#f6ffd9" stroke="#0a231d" stroke-width=".8"/>';
  }
  function tArrow(mid, x1, y1, x2, y2, w) {
    return '<path d="M' + x1 + ' ' + y1 + 'L' + x2 + ' ' + y2 + '" stroke="currentColor" stroke-width="' + (w || 2) + '" fill="none" stroke-linecap="round" marker-end="url(#a' + mid + ')"/>';
  }
  function tPath(d, w, dash) {
    return '<path d="' + d + '" stroke="currentColor" stroke-width="' + (w || 2) + '" fill="none" stroke-linecap="round"' + (dash ? ' stroke-dasharray="' + dash + '"' : '') + '/>';
  }
  function tFrame(key, accent, body) {
    var mid = key.replace(/[^a-z]/g, '');
    return '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 120 80" width="120" height="80">' +
      '<defs><marker id="a' + mid + '" viewBox="0 0 10 10" refX="7" refY="5" markerWidth="5" markerHeight="5" orient="auto-start-reverse">' +
      '<path d="M0 0L10 5L0 10z" fill="' + accent + '"/></marker></defs>' +
      '<rect width="120" height="80" rx="7" fill="#0d2c25"/>' +
      '<rect x="3" y="3" width="114" height="74" rx="4" fill="#17594a"/>' +
      '<rect x="3" y="3" width="114" height="74" rx="4" fill="#04140f" opacity=".18"/>' +
      '<g stroke="#eaffd8" stroke-opacity=".42" fill="none" stroke-width="1.2">' +
      '<rect x="11" y="7" width="98" height="66"/>' +
      '<path d="M11 40h98"/><circle cx="60" cy="40" r="9"/>' +
      '<path d="M38 7v11h44V7M38 73V62h44v11"/>' +
      '</g>' +
      '<g color="' + accent + '">' + body + '</g>' + '</svg>';
  }

  var TACTIC_ART = {
    /* 전방 압박 화살표 — 상대 진영에서 셋이 동시에 볼을 문다 */
    gegen: function () {
      return '<rect x="14" y="9" width="92" height="30" fill="currentColor" opacity=".13"/>' +
        tArrow('gegen', 38, 50, 52, 30) + tArrow('gegen', 60, 54, 60, 32) + tArrow('gegen', 82, 50, 68, 30) +
        tDot(38, 52) + tDot(60, 56) + tDot(82, 52) + tBall(60, 27);
    },
    /* 하프스페이스 침투 — 윙어가 안쪽 채널로 접어 들어간다 */
    halfspace: function () {
      return tPath('M40 8v64M80 8v64', 1.2, '3 4') +
        tPath('M16 54Q16 30 40 24', 2.2) + tPath('M104 54Q104 30 80 24', 2.2) +
        tDot(16, 56) + tDot(104, 56) + tDot(40, 24) + tDot(80, 24) + tBall(40, 24) +
        tPath('M40 24h40', 1.6, '3 3') +
        '<path d="M60 30l7-6-7-6" fill="none" stroke="currentColor" stroke-width="1.6"/>';
    },
    /* 원톱 고립 차단 — 최전방을 포위하고 지원선을 끊는다 */
    isolate: function () {
      return '<circle cx="60" cy="24" r="16" fill="none" stroke="currentColor" stroke-width="1.6" stroke-dasharray="3 3"/>' +
        tDot(48, 34) + tDot(72, 34) + tDot(60, 40) + tDot(60, 24, '#e9f4dd', 3) +
        '<path d="M30 12l10 10M40 12l-10 10M80 12l10 10M90 12l-10 10" stroke="currentColor" stroke-width="1.8"/>' +
        tPath('M60 58v12', 1.4, '3 3');
    },
    /* 골키퍼 빌드업 — 후방에서 짧은 패스 삼각형 */
    build: function () {
      return tDot(60, 68, '#e9f4dd') + tDot(42, 56) + tDot(78, 56) + tDot(60, 42) +
        tArrow('build', 55, 66, 45, 59, 1.8) + tArrow('build', 65, 66, 75, 59, 1.8) +
        tArrow('build', 45, 54, 56, 44, 1.8) + tArrow('build', 75, 54, 64, 44, 1.8) +
        tPath('M42 56L78 56', 1.2, '2 3') + tPath('M60 42v14', 1.2, '2 3');
    },
    /* 조커 타임 — 투입된 조커가 템포를 끌어올린다 */
    joker: function () {
      return '<path d="M64 12l-16 26h12l-6 22 22-28H62l8-20z" fill="currentColor" opacity=".92"/>' +
        '<path d="M26 56l8-8M30 64l8-8M90 56l-8-8M86 64l-8-8" stroke="currentColor" stroke-width="2" stroke-linecap="round"/>' +
        tDot(22, 64, '#e9f4dd', 2.6) + tDot(98, 64, '#e9f4dd', 2.6);
    },
    /* 세트피스 트릭 — 벽을 넘기는 프리킥 궤적 */
    setpiece: function () {
      return '<path d="M38 8h44" stroke="#dfefd2" stroke-opacity=".45" stroke-width="2"/>' +
        tPath('M58 52Q100 34 62 12', 2.2) +
        tDot(46, 42) + tDot(53, 42) + tDot(60, 42) + tDot(67, 42) + tDot(74, 42) +
        tBall(58, 54) + '<circle cx="62" cy="12" r="3" fill="none" stroke="currentColor" stroke-width="1.6"/>';
    },
    /* 라인 브레이크 — 수비 라인 사이로 스루패스 */
    linebreak: function () {
      return '<path d="M24 36h72" stroke="currentColor" stroke-width="1.4" stroke-dasharray="4 3" opacity=".8"/>' +
        tDot(30, 36) + tDot(50, 36) + tDot(70, 36) + tDot(90, 36) +
        tArrow('linebreak', 60, 62, 60, 16, 2.4) + tBall(60, 62) +
        tPath('M56 24l4-6 4 6', 1.6);
    },
    /* 압박 트리거 — 백패스 순간을 신호로 압박 개시 */
    trigger: function () {
      return tPath('M62 20Q46 30 48 44', 1.8, '3 3') + tBall(62, 20) +
        '<path d="M44 42l4 8 8-3-4-8z" fill="currentColor" opacity=".85"/>' +
        tArrow('trigger', 30, 56, 42, 46, 2) + tArrow('trigger', 74, 58, 54, 46, 2) +
        tDot(30, 58) + tDot(74, 60) +
        '<path d="M44 34l-4-4M48 30l-2-5M36 38l-5-2" stroke="currentColor" stroke-width="1.6" stroke-linecap="round"/>';
    },
    /* 티키타카 — 짧은 원투패스 연결망 */
    tikitaka: function () {
      var dots = [[40, 58], [60, 66], [80, 58], [50, 42], [70, 42], [60, 26]];
      var links = [[0, 1], [1, 2], [0, 3], [1, 3], [1, 4], [2, 4], [3, 4], [3, 5], [4, 5]];
      var s = '', i;
      for (i = 0; i < links.length; i++) {
        s += '<path d="M' + dots[links[i][0]][0] + ' ' + dots[links[i][0]][1] + 'L' + dots[links[i][1]][0] + ' ' + dots[links[i][1]][1] + '" stroke="currentColor" stroke-width="1.5" opacity=".85"/>';
      }
      for (i = 0; i < dots.length; i++) { s += tDot(dots[i][0], dots[i][1]); }
      return s + tBall(60, 26);
    },
    /* 오프사이드 트랩 — 라인을 동시에 올려 침투를 잡는다 */
    offside: function () {
      return '<path d="M20 44h80" stroke="currentColor" stroke-width="1.8" stroke-dasharray="4 3"/>' +
        tDot(32, 44) + tDot(52, 44) + tDot(72, 44) + tDot(92, 44) +
        tArrow('offside', 62, 54, 62, 46, 2) +
        '<path d="M100 16v22" stroke="currentColor" stroke-width="1.8"/>' +
        '<path d="M100 16l12 5-12 5z" fill="currentColor"/>' +
        '<circle cx="60" cy="22" r="3" fill="none" stroke="currentColor" stroke-width="1.6"/>';
    },
    /* 중거리 대포알 — 박스 외곽 슈팅 궤적 */
    longshot: function () {
      return '<path d="M36 62q24-10 24-30" stroke="currentColor" stroke-width="1.4" fill="none" stroke-dasharray="3 3" opacity=".8"/>' +
        tArrow('longshot', 60, 56, 60, 14, 2.6) + tBall(60, 56) +
        '<circle cx="60" cy="12" r="6" fill="none" stroke="currentColor" stroke-width="1.8"/>' +
        '<path d="M54 12h12M60 6v12" stroke="currentColor" stroke-width="1.2" opacity=".8"/>';
    },
    /* v39 가짜 9번 — 최전방이 내려와 연계하고 2선이 그 자리로 파고든다 */
    false9: function () {
      return tDot(60, 24, '#e9f4dd', 3.6) + tDot(60, 44) +
        tPath('M60 26v16', 1.6, '3 3') +
        tArrow('false9', 60, 26, 44, 52, 2) + tArrow('false9', 60, 26, 76, 52, 2) +
        '<path d="M40 58l8-6M44 62l8-4M76 58l-8-6M80 62l-8-4" stroke="currentColor" stroke-width="1.6" stroke-linecap="round"/>' +
        tDot(44, 54, '#e9f4dd', 2.6) + tDot(76, 54, '#e9f4dd', 2.6) + tBall(60, 24);
    },
    /* 인버티드 풀백 — 풀백이 중원으로 접어 삼각형을 만든다 */
    invert: function () {
      return tPath('M16 62Q34 46 48 44', 2) + tPath('M104 62Q86 46 72 44', 2) +
        tArrow('invert', 20, 60, 46, 45, 1.8) + tArrow('invert', 100, 60, 74, 45, 1.8) +
        tDot(20, 62, '#e9f4dd') + tDot(100, 62, '#e9f4dd') + tDot(48, 44) + tDot(72, 44) + tDot(60, 30) +
        tPath('M48 44L72 44L60 30Z', 1.4, '3 3') + tBall(60, 30);
    },
    /* 하이프레스 역습 — 탈취 후 최전방 뒤공간으로 한 번에 */
    counter: function () {
      return tDot(34, 56) + tDot(52, 44) + tDot(74, 26) +
        tArrow('counter', 34, 56, 50, 46, 2) + tArrow('counter', 52, 44, 72, 28, 2.2) +
        tBall(34, 56) +
        '<path d="M56 62l-10 10M56 62l10 10" stroke="currentColor" stroke-width="1.8" stroke-linecap="round"/>' +
        '<circle cx="74" cy="26" r="4" fill="none" stroke="currentColor" stroke-width="1.4" stroke-dasharray="2 2"/>';
    },
    /* 타겟맨 포스트 — 최전방이 볼을 지키고 2선이 세컨볼을 줍는다 */
    target: function () {
      return tDot(60, 26, '#e9f4dd', 4) + tBall(66, 20) +
        '<circle cx="60" cy="26" r="11" fill="none" stroke="currentColor" stroke-width="1.4" stroke-dasharray="3 3"/>' +
        tPath('M60 34v14', 1.6) + tArrow('target', 44, 58, 54, 44, 1.8) + tArrow('target', 84, 58, 68, 44, 1.8) +
        tDot(42, 60, '#e9f4dd', 2.8) + tDot(86, 60, '#e9f4dd', 2.8);
    },
    /* 파이브백 잠그기 — 다섯 장 수비 라인이 박스를 잠근다 */
    parkbus: function () {
      return '<rect x="30" y="10" width="60" height="26" rx="4" fill="currentColor" opacity=".18"/>' +
        '<path d="M26 40h68" stroke="currentColor" stroke-width="2" stroke-dasharray="5 3"/>' +
        tDot(30, 40) + tDot(45, 40) + tDot(60, 40) + tDot(75, 40) + tDot(90, 40) +
        tPath('M42 52v14M60 50v16M78 52v14', 1.4, '3 3') + tDot(60, 68, '#e9f4dd');
    },
    /* 슈퍼 조커 — 교체 투입된 조커가 후반을 뒤집는다 */
    jokersub: function () {
      return '<path d="M58 14l-14 24h11l-5 20 19-26H58l7-18z" fill="currentColor" opacity=".92"/>' +
        tArrow('jokersub', 84, 60, 66, 40, 2) + tArrow('jokersub', 34, 62, 46, 44, 2) +
        tDot(84, 62, '#e9f4dd', 2.8) + tDot(32, 64, '#e9f4dd', 2.8) +
        '<path d="M14 20h14M14 28h10" stroke="currentColor" stroke-width="1.6" stroke-linecap="round" opacity=".7"/>';
    },
    /* v131 — 사이드 오버로드: 한 측면에 윙어·풀백·미드가 겹쳐 서 수적 우위 */
    sideover: function () {
      return tDot(22, 30) + tDot(22, 44) + tDot(24, 58) +
        '<path d="M30 44h20M34 30h16" stroke="currentColor" stroke-width="1.4" stroke-dasharray="4 3"/>' +
        tArrow('sideover', 22, 44, 12, 22, 2.2) + tArrow('sideover', 24, 58, 14, 34, 1.6) +
        tDot(72, 34, '#e9f4dd', 2.6) + tDot(84, 50, '#e9f4dd', 2.6) + tDot(62, 60, '#e9f4dd', 2.6) +
        '<path d="M60 22v60" stroke="currentColor" stroke-width="1" opacity=".35" stroke-dasharray="3 4"/>';
    },
    /* v131 — 에이스 대인 마킹: 상대 에이스에 붙는 전담 수비수 */
    acemark: function () {
      return tDot(56, 36, '#ffb0a0', 4.2) + tDot(56, 48, '#9fc4e8', 3.4) +
        '<circle cx="56" cy="36" r="9" fill="none" stroke="currentColor" stroke-width="1.5" stroke-dasharray="3 2"/>' +
        tArrow('acemark', 76, 60, 62, 46, 2) + tDot(78, 62, '#e9f4dd', 2.6) +
        '<path d="M40 24l6 6M40 30l6-6" stroke="currentColor" stroke-width="1.6" stroke-linecap="round" opacity=".8"/>';
    },
    /* v131 — 템포 조절: 공을 오래 쥐며 원을 그린다 */
    control: function () {
      return '<circle cx="60" cy="42" r="21" fill="none" stroke="currentColor" stroke-width="1.6" stroke-dasharray="5 4" opacity=".85"/>' +
        tDot(60, 42, '#e9f4dd', 3.2) + tDot(39, 42) + tDot(81, 42) + tDot(60, 21) + tDot(60, 63) +
        tArrow('control', 45, 30, 34, 22, 1.6) + '<path d="M96 16v20M90 22h12M90 28h12" stroke="currentColor" stroke-width="1.3" opacity=".7"/>';
    },
    /* v131 — 스위퍼 키퍼: 라인 뒤로 나와 쓸어담고 롱킥 */
    sweeper: function () {
      return '<rect x="6" y="26" width="10" height="28" rx="2" fill="currentColor" opacity=".28"/>' +
        tDot(20, 40, '#ffd98a', 3.6) + tArrow('sweeper', 26, 40, 44, 40, 2) +
        tPath('M44 40q14 -12 30 -2', 1.4, '4 3') + tDot(78, 38, '#e9f4dd', 2.4) +
        tArrow('sweeper', 46, 58, 84, 34, 1.8) + '<path d="M50 56l6 4" stroke="currentColor" stroke-width="1.4"/>';
    },
    /* v131 — 박스 컷백: 측면 돌파 후 페널티 스팟 뒤로 잘라 넣는다 */
    boxcut: function () {
      return tDot(84, 20) + tPath('M84 20q4 22 -4 34', 2, '4 3') + tArrow('boxcut', 80, 54, 58, 44, 2.2) +
        tDot(56, 44, '#e9f4dd', 2.8) + tDot(50, 34, '#ffd98a', 2.8) + tDot(50, 54, '#ffd98a', 2.8) +
        '<rect x="28" y="28" width="30" height="32" rx="3" fill="none" stroke="currentColor" stroke-width="1.3" opacity=".6"/>' +
        '<path d="M38 44h8M42 40v8" stroke="currentColor" stroke-width="1.6" stroke-linecap="round"/>';
    },
    /* v131 — 라스트 미닛: 75분 이후 전원 전진, 마지막 한 골 */
    lastmin: function () {
      return '<circle cx="60" cy="40" r="24" fill="none" stroke="currentColor" stroke-width="1.2" opacity=".45"/>' +
        '<path d="M60 40V22M60 40l14 10M60 40l-16 8" stroke="currentColor" stroke-width="1.4" stroke-linecap="round" opacity=".6"/>' +
        tDot(60, 40, '#e9f4dd', 2.6) + tArrow('lastmin', 44, 60, 44, 42, 2) + tArrow('lastmin', 60, 63, 60, 46, 2) + tArrow('lastmin', 76, 60, 76, 42, 2) +
        '<text x="92" y="26" font-size="9" font-weight="800" fill="currentColor" text-anchor="middle">90</text>';
    },
    /* 라커룸 일갈 — 벤치의 외침이 전원을 달구다 */
    roar: function () {
      return '<path d="M30 34h12l12-9v30l-12-9H30z" fill="currentColor" opacity=".9"/>' +
        '<path d="M62 30q7 10 0 20M70 26q10 14 0 28M78 22q13 18 0 36" stroke="currentColor" stroke-width="1.8" fill="none" stroke-linecap="round"/>' +
        tArrow('roar', 34, 62, 34, 48, 1.8) + tArrow('roar', 60, 66, 60, 50, 1.8) + tArrow('roar', 86, 62, 86, 48, 1.8) +
        tDot(34, 63, '#e9f4dd', 2.4) + tDot(60, 67, '#e9f4dd', 2.4) + tDot(86, 63, '#e9f4dd', 2.4);
    }
  };

  /* 카드 색을 밝게 섞어 어두운 전술판 위에서도 화살표가 읽히게 한다 */
  function artShade(hex, amt) {
    var h = String(hex || '#c8f169').replace('#', '');
    if (h.length === 3) { h = h[0] + h[0] + h[1] + h[1] + h[2] + h[2]; }
    var r = parseInt(h.slice(0, 2), 16), g = parseInt(h.slice(2, 4), 16), b = parseInt(h.slice(4, 6), 16);
    r = Math.round(r + (255 - r) * amt); g = Math.round(g + (255 - g) * amt); b = Math.round(b + (255 - b) * amt);
    return 'rgb(' + r + ',' + g + ',' + b + ')';
  }
  DS.tacticArt = function (key) {
    var c = DS.cardOf(key);
    if (!c) { return ''; }
    if (!TART_CACHE[key]) {
      var fn = TACTIC_ART[key];
      var accent = { build: '#9df3c2', tikitaka: '#8ef0bd', gegen: '#ff9a7e' }[key] || artShade(c.color, 0.32);
      TART_CACHE[key] = tFrame(key, accent, fn ? fn() : '');
    }
    return TART_CACHE[key];
  };
  DS.tacticArtURI = function (key) {
    var svg = DS.tacticArt(key);
    return svg ? 'data:image/svg+xml;charset=utf-8,' + encodeURIComponent(svg) : '';
  };
  /* assets/tactics/{cardId}.webp 가 있으면 그 이미지, 없으면 SVG 폴백.
     이미지 유무는 부팅 시 한 번만 조용히 확인한다(404 콘솔 오류 없이). */
  DS.probeTacticArt = function (done) {
    /* assets/tactics/manifest.json = { "images": ["gegen", ...] }.
       등록된 카드만 webp 를 쓰고 나머지는 SVG 로 그린다 (없는 파일 404 요청을 만들지 않음). */
    if (!global.fetch) { if (done) { done(); } return; }
    global.fetch('assets/tactics/manifest.json', { cache: 'no-cache' })
      .then(function (r) { return r.ok ? r.json() : null; })
      .then(function (j) {
        if (j && j.images && j.images.length) {
          for (var i = 0; i < j.images.length; i++) { TACTIC_IMG[j.images[i]] = 1; }
        }
        if (done) { done(); }
      })
      .catch(function () { if (done) { done(); } });
  };
  DS.tacticArtHTML = function (key, cls) {
    var uri = DS.tacticArtURI(key);
    var src = TACTIC_IMG[key] ? ('assets/tactics/' + key + '.webp') : uri;
    return '<span class="tac-art ' + (cls || '') + '"><img src="' + src + '" alt="" data-svg="' + uri + '" ' +
      'onerror="this.onerror=null;this.src=this.getAttribute(\'data-svg\')"></span>';
  };

  /* ─────────────────────────  감독 특기 (버프 8종)  ───────────────────────── */
  /* v: 특기 레벨(2~8) — 수치 효과는 이 값을 기준으로 환산한다 */
  var MANAGER_TRAITS = {
    org:   { key: 'org',   name: '조직력 업',  icon: '🤝', color: '#2f8f62',
      desc: '패스 연계와 오프더볼 위치 선정이 좋아집니다.', mark: 'ORG' },
    atk:   { key: 'atk',   name: '공격 업',    icon: '⚡', color: '#d1482f',
      desc: '공격 전개가 빨라지고 슈팅 기회가 늘어납니다.', mark: 'ATK' },
    def:   { key: 'def',   name: '수비 업',    icon: '🛡️', color: '#3f7fb8',
      desc: '수비 라인이 촘촘해지고 상대 슈팅 확률이 줄어듭니다.', mark: 'DEF' },
    pass:  { key: 'pass',  name: '패스율 업',  icon: '🔁', color: '#38a86b',
      desc: '패스 성공률이 오르고 패스가 발밑에 붙습니다.', mark: 'PAS' },
    shoot: { key: 'shoot', name: '슛 업',      icon: '🎯', color: '#c1911b',
      desc: '슈팅 정확도와 결정력이 오릅니다.', mark: 'SHT' },
    jump:  { key: 'jump',  name: '점프볼 업',  icon: '🙌', color: '#8a5cd6',
      desc: '코너킥·크로스 공중볼 경합과 헤딩 슛이 강해집니다.', mark: 'JMP' },
    press: { key: 'press', name: '압박 업',    icon: '🔥', color: '#e2553f',
      desc: '전방 압박 강도와 태클 성공률이 오릅니다.', mark: 'PRS' },
    speed: { key: 'speed', name: '스피드 업',  icon: '💨', color: '#4aa8e0',
      desc: '전 선수 발이 빨라져 역습과 수비 복귀가 좋아집니다.', mark: 'SPD' }
  };
  var MANAGER_TRAIT_LIST = ['org', 'atk', 'def', 'pass', 'shoot', 'jump', 'press', 'speed'];
  DS.MANAGER_TRAITS = MANAGER_TRAITS;
  DS.MANAGER_TRAIT_LIST = MANAGER_TRAIT_LIST;
  DS.managerTrait = function (key) { return MANAGER_TRAITS[key] || MANAGER_TRAITS.org; };

  /* ─────────────────────────  감독 50명 (100% 가상 창작)  ───────────────────────── */
  /* rarity: 동/은/금/레전드 · formation: 고유 포메이션 · alt: 두 번째 포메이션
     tacticStyle: 전술 철학(경기 엔진이 실제 좌표·패스·압박을 바꾼다) · tacticLine: 1줄 전술 특징 · traits: 특기 1~2종 */
  var MANAGERS = [
    /* ── 동급 8명 ── */
    { id: 'm01', name: '김두식',  age: 58, rarity: 'dong', formation: '4-4-2', alt: '4-1-3-2', tacticStyle: 'balanced',
      tacticLine: '4-4-2 균형 — 화려함은 없지만 간격은 완벽하다',
      style: '무명의 장인', story: '동네 체육관에서 30년을 가르쳤다. 기본기와 똑같은 훈련의 반복 — 선수들은 지루해하다가, 이기고 나서야 그 이유를 안다.',
      traits: [{ k: 'org', v: 3 }] },
    { id: 'm02', name: '나승표',  age: 47, rarity: 'dong', formation: '4-1-4-1', alt: '5-2-2-1', tacticStyle: 'counter',
      tacticLine: '홀딩이 내려앉아 두 줄 블록 — 먼저 실점만 안 하면 이긴다',
      style: '짜임새 수비', story: '선수 시절 수비형 미드필더. “실점 줄이는 재주 하나로 밥 벌어 먹고 산다”고 스스로 말한다. 지금까지 사실이다.',
      traits: [{ k: 'def', v: 3 }] },
    { id: 'm03', name: '문태산',  age: 52, rarity: 'dong', formation: '3-5-2', alt: '3-3-1-3', tacticStyle: 'gegenpress',
      tacticLine: '전방에서부터 물고 늘어진다 — 상대가 지칠 때 그는 아직 워밍업이다',
      style: '산골 압박', story: '산악 마라톤 출신. 체력 훈련만큼은 누구에게도 지지 않는다고 자부하는데, 아직 이의를 제기한 선수는 없다.',
      traits: [{ k: 'press', v: 3 }] },
    { id: 'm04', name: '서재원',  age: 44, rarity: 'dong', formation: '4-3-3', alt: '3-2-4-1', tacticStyle: 'tikitaka',
      tacticLine: '짧은 패스 백 번 — 삼각 간격으로 점유를 조른다',
      style: '기본기 신봉자', story: '실업 리그에서 잔뼈가 굵었다. 패스 하나를 백 번 다시 시키는 걸로 유명하고, 선수들은 그 백 번을 세다가 축구를 이해한다.',
      traits: [{ k: 'pass', v: 3 }] },
    { id: 'm05', name: '하동철',  age: 55, rarity: 'dong', formation: '5-3-2', alt: '3-4-1-2', tacticStyle: 'direct',
      tacticLine: '공중볼 장인 — 롱볼·크로스로 머리 싸움을 건다',
      style: '공중볼 장인', story: '장신 센터백 출신. 코너킥 상황만 따로 연구하는 별난 지도자로, 연구 노트가 벌써 두 권째다.',
      traits: [{ k: 'jump', v: 3 }] },
    { id: 'm06', name: '고만복',  age: 61, rarity: 'dong', formation: '4-2-2-2', alt: '4-2-4', tacticStyle: 'direct',
      tacticLine: '두 줄로 나란히 밀어붙이는 직선 축구',
      style: '두 줄 공격', story: '“복잡하게 하면 실수만 는다”가 지론이다. 두 줄로 나란히 밀어붙이는 단순한 축구인데, 이상하게 자주 통한다.',
      traits: [{ k: 'atk', v: 3 }] },
    { id: 'm07', name: '진선우',  age: 39, rarity: 'dong', formation: '4-2-3-1', alt: '3-3-1-3', tacticStyle: 'gegenpress',
      tacticLine: '벤치에서 제일 크게 소리친다 — 전원 압박',
      style: '젊은 열정', story: '은퇴 3년 차 초보 감독. 벤치에서 제일 크게 소리치고 선수들과 같이 뛴다. 목이 쉬는 날 팀이 이긴다는 속설이 있다.',
      traits: [{ k: 'speed', v: 3 }] },
    { id: 'm08', name: '임재욱',  age: 49, rarity: 'dong', formation: '4-4-2', alt: '4-2-4', tacticStyle: 'wingplay',
      tacticLine: '측면에서 올리고 골문 앞에서 마무리 — 크로스 축구',
      style: '슛 하나만', story: '골문 앞 결정력만 파고든다. 연습장에 골대를 세 개나 세워 놨고, 선수들은 그중 어디로 넣어도 된다고 배운다.',
      traits: [{ k: 'shoot', v: 3 }] },
    /* ── 은급 10명 ── */
    { id: 'm09', name: '백인호',  age: 43, rarity: 'eun', formation: '4-2-3-1', alt: '3-2-4-1', tacticStyle: 'gegenpress',
      tacticLine: '구역별 압박 도면 — 잃으면 3명이 동시에 덮친다',
      style: '구역 압박 설계자', story: '구역 압박 타이밍을 도면으로 그려 지시한다. 선수들은 그 도면을 외우고 뛰는데, 도면을 잃어버린 날은 대체로 잘한다.',
      traits: [{ k: 'org', v: 4 }, { k: 'press', v: 3 }] },
    { id: 'm10', name: '오달수',  age: 50, rarity: 'eun', formation: '4-1-3-2', alt: '4-4-2', tacticStyle: 'counter',
      tacticLine: '투톱 움직임을 반대로 엮는 다이아 역습',
      style: '투톱 연출가', story: '두 공격수의 움직임을 서로 반대로 엮는 데 열광한다. 우리 수비수들은 늘 헷갈리고, 상대 수비수들은 더 헷갈린다.',
      traits: [{ k: 'atk', v: 4 }, { k: 'shoot', v: 3 }] },
    { id: 'm11', name: '차민서',  age: 37, rarity: 'eun', formation: '4-3-3', alt: '4-1-3-2', tacticStyle: 'tikitaka',
      tacticLine: '한 번의 패스로 라인을 가르는 전방 다이아 점유',
      style: '패스 마에스트로', story: '머릿속에 늘 완벽한 패스 한 장면이 있다. 그 장면이 실제로 나온 경기는 손에 꼽지만, 그 한 번이 트로피를 바꾼다.',
      traits: [{ k: 'pass', v: 4 }, { k: 'org', v: 3 }] },
    { id: 'm12', name: '노경필',  age: 54, rarity: 'eun', formation: '5-3-2', alt: '5-2-2-1', tacticStyle: 'counter',
      tacticLine: '골문 앞 다섯 — 로우 블록 후 한 번의 역습',
      style: '철벽 스리백', story: '“안 넣기면 이긴다”가 좌우명이다. 관중은 졸고 상대는 지친다. 승점은 결국 그에게 온다.',
      traits: [{ k: 'def', v: 4 }, { k: 'jump', v: 3 }] },
    { id: 'm13', name: '문정아',  age: 41, rarity: 'eun', formation: '3-4-2-1', alt: '3-2-4-1', tacticStyle: 'wingplay',
      tacticLine: '윙백을 미드필더처럼 — 측면 한 번 뚫리면 끝장',
      style: '측면 질주', story: '윙백을 미드필더처럼 쓴다. 측면이 뚫리면 그날은 끝장이라고 본인도 안다. 그래서 윙백을 한 명 더 뽑는다.',
      traits: [{ k: 'speed', v: 4 }, { k: 'pass', v: 3 }] },
    { id: 'm14', name: '서강토',  age: 46, rarity: 'eun', formation: '3-5-2', alt: '3-3-1-3', tacticStyle: 'wingplay',
      tacticLine: '크로스 3천 개의 감각 — 측면 공중볼 지배',
      style: '공중전 지배자', story: '크로스만 3천 개를 올려 보고 감각을 잡았다. 공중볼 경합은 그의 영지이고, 함부로 들어온 상대는 머리로 대가를 치른다.',
      traits: [{ k: 'jump', v: 4 }, { k: 'press', v: 3 }] },
    { id: 'm15', name: '이완수',  age: 62, rarity: 'eun', formation: '3-4-1-2', alt: '4-1-4-1', tacticStyle: 'tikitaka',
      tacticLine: '두 명의 6번이 균형을 잡는 고전 점유',
      style: '홀딩의 미학', story: '홀딩 미드필더 한 명이 전체 균형을 잡게 만드는 고전파. “6번이 두 명이면 감독은 편하다”는 말을 하루에 세 번 한다.',
      traits: [{ k: 'org', v: 4 }, { k: 'def', v: 3 }] },
    { id: 'm16', name: '한지예',  age: 35, rarity: 'eun', formation: '3-2-4-1', alt: '4-2-2-2', tacticStyle: 'hybrid3241',
      tacticLine: '공격 시 3-2-4-1 — 박스 침투 6경로',
      style: '박스 침투 요원', story: '박스로 들어가는 경로를 여섯 가지로 나눠 훈련시킨다. 선수들은 자기 경로만 알면 되고, 골키퍼는 어디로 와도 놀란다.',
      traits: [{ k: 'shoot', v: 4 }, { k: 'atk', v: 3 }] },
    { id: 'm17', name: '최동욱',  age: 57, rarity: 'eun', formation: '4-2-3-1', alt: '3-3-1-3', tacticStyle: 'gegenpress',
      tacticLine: '백패스가 나오면 벤치가 먼저 뛰어나온다',
      style: '전방 압박 교본', story: '상대 후방 빌드업을 읽는 눈이 남다르다. 백패스가 나오면 벤치에서 먼저 일어나고, 선수들은 그걸 신호로 안다.',
      traits: [{ k: 'press', v: 4 }, { k: 'speed', v: 3 }] },
    { id: 'm18', name: '석민관',  age: 48, rarity: 'eun', formation: '4-4-2', alt: '4-1-3-2', tacticStyle: 'tikitaka',
      tacticLine: '두 번 터치하면 벌점 — 원터치로 경기를 누른다',
      style: '원터치 축구', story: '두 번 터치하면 벌점을 준다. 덕분에 선수들은 생각보다 빠르게, 그리고 생각보다 정확하게 논다.',
      traits: [{ k: 'pass', v: 4 }, { k: 'shoot', v: 3 }] },
    /* ── 금급 9명 ── */
    { id: 'm19', name: '강태오',  age: 45, rarity: 'geum', formation: '4-2-3-1', alt: '3-3-1-3', tacticStyle: 'gegenpress',
      tacticLine: '잃으면 3초 안에 되찾는다 — 게겐프레싱 전도사',
      style: '게겐프레싱 전도사', story: '독일어 교재를 스스로 번역해 훈련에 옮겼다. 잃으면 3초 안에 되찾는 팀을 만들었고, 3초를 넘기면 그날 훈련이 늘어난다.',
      traits: [{ k: 'org', v: 6 }, { k: 'press', v: 5 }] },
    { id: 'm20', name: '백만호',  age: 52, rarity: 'geum', formation: '4-2-4', alt: '4-4-2', tacticStyle: 'direct',
      tacticLine: '윙 2 + 투톱, 골문을 향해 곧장',
      style: '득점 설계사', story: '리그 득점 1위 팀을 세 번 만들었다. 공격수의 버릇은 하루면 간파하고, 그 버릇을 상대에게 친절히 설명해 준다.',
      traits: [{ k: 'shoot', v: 6 }, { k: 'atk', v: 5 }] },
    { id: 'm21', name: '윤소라',  age: 38, rarity: 'geum', formation: '3-2-4-1', alt: '4-3-3', tacticStyle: 'hybrid3241',
      tacticLine: '짧은 패스 200개 — 중앙 4각으로 변형되는 점유',
      style: '티키타카 사제', story: '짧은 패스 200개를 3분 안에 성공시키는 훈련을 매일 돌린다. 덕분에 경기장이 늘 연습장처럼 보인다.',
      traits: [{ k: 'pass', v: 6 }, { k: 'org', v: 5 }] },
    { id: 'm22', name: '도정한',  age: 56, rarity: 'geum', formation: '5-3-2', alt: '5-2-2-1', tacticStyle: 'counter',
      tacticLine: '골문 앞 30미터 사수 — 두 줄 블록 후 롱패스',
      style: '로우 블록 장인', story: '골문 앞 30미터를 절대 내주지 않는 로우 블록의 대가. 강팀이 상대할 때 특히 무섭다는 평을 듣는다.',
      traits: [{ k: 'def', v: 6 }, { k: 'jump', v: 5 }] },
    { id: 'm23', name: '김세진',  age: 40, rarity: 'geum', formation: '3-4-2-1', alt: '4-2-4', tacticStyle: 'wingplay',
      tacticLine: '윙백을 최전방까지 — 측면 수적 우위',
      style: '윙백 오버래핑', story: '윙백을 최전방까지 밀어 올린다. 측면에서 숫자로 이기면 축구가 쉬워진다는 걸 몸으로 아는 지도자다.',
      traits: [{ k: 'speed', v: 6 }, { k: 'atk', v: 5 }] },
    { id: 'm24', name: '마재운',  age: 49, rarity: 'geum', formation: '3-5-2', alt: '5-2-2-1', tacticStyle: 'wingplay',
      tacticLine: '장신 자원 + 코너킥 제국 — 크로스·세트피스',
      style: '공중볼 제국', story: '장신 자원을 모아 세트피스 제국을 세웠다. 코너킥 한 번이 곧 득점 기회이고, 요즘은 스로인까지 연구 중이다.',
      traits: [{ k: 'jump', v: 6 }, { k: 'press', v: 5 }] },
    { id: 'm25', name: '성민규',  age: 43, rarity: 'geum', formation: '3-4-1-2', alt: '4-1-4-1', tacticStyle: 'balanced',
      tacticLine: '더블 볼란테 균형 — 절반씩 바꿔도 흔들리지 않는다',
      style: '균형의 귀재', story: '전술을 절반씩 바꿔도 흔들리지 않는 팀을 만든다. 균형 자체가 무기라서, 상대는 어디부터 겨냥할지 모른다.',
      traits: [{ k: 'def', v: 6 }, { k: 'org', v: 5 }] },
    { id: 'm26', name: '우지환',  age: 51, rarity: 'geum', formation: '4-2-2-2', alt: '4-1-3-2', tacticStyle: 'hybrid3241',
      tacticLine: '되살린 2-2 배열 — 하프스페이스에서 숫자로 누른다',
      style: '투톱 투메짤라', story: '없어진 줄 알았던 2-2 배열을 되살렸다. 하프스페이스에서 숫자로 누르는 축구를 해서 중원이 늘 붐빈다.',
      traits: [{ k: 'atk', v: 6 }, { k: 'shoot', v: 5 }] },
    { id: 'm27', name: '남궁혁',  age: 47, rarity: 'geum', formation: '3-3-1-3', alt: '4-2-4', tacticStyle: 'gegenpress',
      tacticLine: '전반 15분에 끝내는 최전방 3인 압박',
      style: '미친 압박', story: '전반 15분에 경기를 끝내려 한다. 후반 체력이 유일한 약점이고, 그래서 벤치에 얼음물을 아주 많이 쌓아 둔다.',
      traits: [{ k: 'press', v: 6 }, { k: 'speed', v: 5 }] },
    /* ── 레전드 5명 ── */
    { id: 'm28', name: '조영광',  age: 63, rarity: 'legend', formation: '4-3-3', alt: '3-2-4-1', tacticStyle: 'tikitaka',
      tacticLine: '패스 성공률 20년 1위 — 발에 붙어 도는 점유',
      style: '패스의 신', story: '리그 통산 패스 성공률 1위를 20년째 지킨다. 그의 팀은 공이 발에 붙어 다니고, 관중은 공이 어디 있는지 늘 안다.',
      traits: [{ k: 'pass', v: 8 }, { k: 'org', v: 7 }] },
    { id: 'm29', name: '하태봉',  age: 59, rarity: 'legend', formation: '5-2-2-1', alt: '5-3-2', tacticStyle: 'counter',
      tacticLine: '한 시즌 최소 실점 — 다섯 수비 두 줄 블록',
      style: '철벽의 전설', story: '한 시즌 최소 실점 기록을 세웠다. 상대 공격수들은 그 앞에서 작아지고, 심판도 골대를 한 번 더 확인한다.',
      traits: [{ k: 'def', v: 8 }, { k: 'jump', v: 7 }] },
    { id: 'm30', name: '유일한',  age: 55, rarity: 'legend', formation: '4-2-4', alt: '4-3-3', tacticStyle: 'direct',
      tacticLine: '찬스 한 번을 놓치지 않는 직선 초공격',
      style: '결정력의 화신', story: '슛 하나로 경기를 뒤집는 법을 안다. 찬스가 오면 절대 놓치지 않는 팀을 만들고, 그 찬스가 한 번뿐이라는 것도 안다.',
      traits: [{ k: 'shoot', v: 8 }, { k: 'atk', v: 7 }] },
    { id: 'm31', name: '문세진',  age: 46, rarity: 'legend', formation: '3-4-2-1', alt: '3-3-1-3', tacticStyle: 'wingplay',
      tacticLine: '손짓 한 번에 라인이 30미터 — 폭풍 윙백',
      style: '폭풍의 지휘자', story: '경기장을 세로로 찢는 윙백 축구의 완성자. 벤치에서 손짓 한 번이면 라인이 30미터 올라가고, 내려오라는 신호는 아직 본 적이 없다.',
      traits: [{ k: 'speed', v: 8 }, { k: 'press', v: 7 }] },
    { id: 'm32', name: '배영달',  age: 66, rarity: 'legend', formation: '4-4-2', alt: '4-1-4-1', tacticStyle: 'balanced',
      tacticLine: '무패 우승 두 번 — 화려함 없이 이기는 균형',
      style: '무패의 설계자', story: '한 시즌 무패 우승을 두 번 달성한 원로. 화려함 없이 이기는 법을 아는 몇 안 되는 사람이고, 인터뷰도 그만큼 짧다.',
      traits: [{ k: 'org', v: 8 }, { k: 'jump', v: 7 }] },
    /* ── v21 — 50명으로 확장 (동 5 · 은 6 · 금 5 · 레전드 2) ── */
    { id: 'm33', name: '구본재',  age: 51, rarity: 'dong', formation: '4-4-2', alt: '4-2-3-1', tacticStyle: 'balanced',
      tacticLine: '두 줄 간격만 지켜도 절반은 이긴다',
      style: '간격의 신앙', story: '지방 구단에서 20년을 버텼다. 화려한 전술 대신 줄 간격 하나를 끝까지 다듬는다. 그 하나가 그를 20년 살게 했다.',
      traits: [{ k: 'org', v: 3 }] },
    { id: 'm34', name: '탁영수',  age: 46, rarity: 'dong', formation: '4-1-4-1', alt: '3-5-2', tacticStyle: 'counter',
      tacticLine: '내려서 기다리다 한 번에 뒤집는다',
      style: '한 방의 사냥꾼', story: '강팀 상대로 유독 강하다. “먼저 넣지 말고 먼저 버텨라”가 지론이고, 버티는 동안 관중석은 조용히 지친다.',
      traits: [{ k: 'def', v: 3 }] },
    { id: 'm35', name: '편도현',  age: 38, rarity: 'dong', formation: '3-5-2', alt: '3-3-1-3', tacticStyle: 'gegenpress',
      tacticLine: '전방에서부터 세 명이 물고 늘어진다',
      style: '물고 늘어지기', story: '선수 시절 압박 하나로 이름을 남겼다. 후반 체력 관리가 영원한 숙제이고, 그는 아직도 그 숙제를 다음 주로 미룬다.',
      traits: [{ k: 'press', v: 3 }] },
    { id: 'm36', name: '허문석',  age: 57, rarity: 'dong', formation: '4-3-3', alt: '4-1-3-2', tacticStyle: 'tikitaka',
      tacticLine: '짧게 주고 짧게 받는다 — 점유가 곧 수비',
      style: '점유의 장인', story: '패스 하나를 백 번 반복시킨다. 선수들은 지루해하지만 결과는 늘 따라오고, 그 결과가 지루함을 이긴다.',
      traits: [{ k: 'pass', v: 3 }] },
    { id: 'm37', name: '길상호',  age: 60, rarity: 'dong', formation: '5-3-2', alt: '5-2-2-1', tacticStyle: 'direct',
      tacticLine: '크게 걷어내고 머리로 싸운다',
      style: '공중볼 노장', story: '장신 자원을 모으는 재주가 있다. 세트피스 한 번에 경기를 가져가며, 그 한 번을 위해 주말을 다 쓴다.',
      traits: [{ k: 'jump', v: 3 }] },
    { id: 'm38', name: '채유진',  age: 42, rarity: 'eun', formation: '4-2-3-1', alt: '3-2-4-1', tacticStyle: 'hybrid3241',
      tacticLine: '공격 시 3-2-4-1로 늘어나 중앙을 점령',
      style: '가변의 설계자', story: '수비와 공격의 모양을 완전히 바꿔 쓴다. 상대 분석관이 가장 싫어하는 유형이고, “판독이 안 된다”는 평가를 즐긴다.',
      traits: [{ k: 'org', v: 4 }, { k: 'pass', v: 3 }] },
    { id: 'm39', name: '오현우',  age: 49, rarity: 'eun', formation: '4-4-2', alt: '4-2-4', tacticStyle: 'wingplay',
      tacticLine: '터치라인 끝까지 붙잡고 크로스를 올린다',
      style: '측면 고집', story: '측면 한 줄만 판다. 상대가 알면서도 막기 어렵다는 평가를 받고, 그 평가를 본인이 제일 좋아한다.',
      traits: [{ k: 'speed', v: 4 }, { k: 'atk', v: 3 }] },
    { id: 'm40', name: '진하람',  age: 36, rarity: 'eun', formation: '3-4-1-2', alt: '4-1-4-1', tacticStyle: 'tikitaka',
      tacticLine: '더블 볼란테로 중원을 잠그고 짧게 돌린다',
      style: '중원 잠금', story: '두 명의 6번으로 중원을 잠근다. 경기 템포가 늘 같아서 상대는 졸고, 우리는 그 사이에 한 골을 넣는다.',
      traits: [{ k: 'pass', v: 4 }, { k: 'def', v: 3 }] },
    { id: 'm41', name: '표강일',  age: 53, rarity: 'eun', formation: '4-1-3-2', alt: '3-3-1-3', tacticStyle: 'direct',
      tacticLine: '투톱에게 곧장 넣고 두 번째 공을 노린다',
      style: '투톱 직선', story: '투톱의 몸싸움을 믿는다. 두 번째 공을 잡는 자리가 곧 득점이고, 그 자리를 매일 연습장에 그려 놓는다.',
      traits: [{ k: 'jump', v: 4 }, { k: 'atk', v: 3 }] },
    { id: 'm42', name: '남기범',  age: 44, rarity: 'eun', formation: '3-4-2-1', alt: '4-3-3', tacticStyle: 'counter',
      tacticLine: '스리백 두 줄 뒤에서 역습 한 번',
      style: '카운터 장인', story: '수비 숫자를 늘려 놓고 역습 타이밍만 노린다. 강팀일수록 잘 통해서, 상위권 구단들이 일정표에서 그의 이름을 먼저 찾는다.',
      traits: [{ k: 'def', v: 4 }, { k: 'speed', v: 3 }] },
    { id: 'm43', name: '서정후',  age: 47, rarity: 'eun', formation: '4-2-2-2', alt: '4-2-3-1', tacticStyle: 'gegenpress',
      tacticLine: '하프스페이스에서 숫자로 눌러 탈취한다',
      style: '하프스페이스 압박', story: '중앙 두 칸을 숫자로 채워 압박한다. 볼을 빼앗는 위치가 늘 좋아서, 상대는 왜 거기서 뺏겼는지 모른 채 돌아간다.',
      traits: [{ k: 'press', v: 4 }, { k: 'org', v: 3 }] },
    { id: 'm44', name: '권태산',  age: 54, rarity: 'geum', formation: '4-3-3', alt: '4-2-3-1', tacticStyle: 'wingplay',
      tacticLine: '윙어를 최전방에, 윙백이 그 뒤를 채운다',
      style: '측면 수적 우위', story: '측면 두 줄로 수적 우위를 만드는 데 집착한다. 크로스 숫자가 리그 1위이고, 그 기록은 본인이 직접 확인한다.',
      traits: [{ k: 'speed', v: 6 }, { k: 'atk', v: 5 }] },
    { id: 'm45', name: '천지안',  age: 41, rarity: 'geum', formation: '3-2-4-1', alt: '3-4-1-2', tacticStyle: 'hybrid3241',
      tacticLine: '박스 미드필더 4각 — 침투 경로를 미리 그려 둔다',
      style: '경로 설계자', story: '박스로 들어가는 경로를 도면처럼 그려 훈련한다. 상대는 늘 한 발 늦고, 그는 그 한 발을 조용히 세어 둔다.',
      traits: [{ k: 'atk', v: 6 }, { k: 'org', v: 5 }] },
    { id: 'm46', name: '하윤슬',  age: 39, rarity: 'geum', formation: '4-1-3-2', alt: '4-4-2', tacticStyle: 'tikitaka',
      tacticLine: '전방 다이아로 라인 사이를 계속 흔든다',
      style: '라인 사이의 마법사', story: '라인 사이 공간을 쓰는 법을 선수들에게 각인시킨다. 패스 각이 남달라서, 같은 자리에서도 다른 그림이 나온다.',
      traits: [{ k: 'pass', v: 6 }, { k: 'atk', v: 5 }] },
    { id: 'm47', name: '고강민',  age: 50, rarity: 'geum', formation: '5-2-2-1', alt: '5-3-2', tacticStyle: 'counter',
      tacticLine: '다섯 수비로 잠그고 두 명의 10번으로 역습',
      style: '철벽 역습', story: '실점을 극도로 싫어한다. 한 시즌 최소 실점 기록을 노리고 있고, 무실점 경기 뒤에도 수비 영상을 다시 본다.',
      traits: [{ k: 'def', v: 6 }, { k: 'speed', v: 5 }] },
    { id: 'm48', name: '유시온',  age: 43, rarity: 'geum', formation: '4-2-4', alt: '3-3-1-3', tacticStyle: 'direct',
      tacticLine: '윙 2 + 투톱 — 골문을 향해 곧장 밀어붙인다',
      style: '화력 집중', story: '공격 숫자를 최대로 올려 상대를 누른다. 수비 불안은 득점으로 메운다는 계산이고, 지금까지 계산이 틀린 적은 없다.',
      traits: [{ k: 'shoot', v: 6 }, { k: 'atk', v: 5 }] },
    { id: 'm49', name: '명재현',  age: 58, rarity: 'legend', formation: '4-3-3', alt: '3-2-4-1', tacticStyle: 'tikitaka',
      tacticLine: '20년 동안 같은 축구 — 점유와 위치로 질식시킨다',
      style: '점유의 거장', story: '한 시대를 지배한 점유 축구의 거장. 그의 팀은 공을 잃는 순간이 가장 위험하고, 그 순간을 만드는 것도 그의 팀이다.',
      traits: [{ k: 'pass', v: 8 }, { k: 'org', v: 7 }] },
    { id: 'm50', name: '백서진',  age: 62, rarity: 'legend', formation: '3-4-2-1', alt: '4-2-3-1', tacticStyle: 'gegenpress',
      tacticLine: '잃으면 6초 안에 되찾는다 — 압박의 교과서',
      style: '압박의 교과서', story: '압박 축구를 리그의 표준으로 만들었다. 그의 팀을 상대로는 빌드업이 곧 모험이고, 그 모험은 대개 실패로 끝난다.',
      traits: [{ k: 'press', v: 8 }, { k: 'speed', v: 7 }] }
  ];

  /* ─────────────────────────  v23 — 감독별 육성(growth) 특성  ─────────────────────────
     감독은 경기 중 전술 보정만 주던 v22까지와 달리, 이제 선수를 "어떻게 키우는지"도 갖는다.
       youthMult — 유소년(아카데미·유소년 출신) EXP 추가 배율 (1.30 = +30%)
       expMult   — 전 선수 경기 EXP 배율 (1.16 = +16%)
       bias      — 레벨업 시 능력치가 오를 확률 가중 (s=스피드 · t=테크닉 · p=파워)
     감독의 특기·철학·등급에 맞춰 50명 전원에게 부여한다. */
  var GROWTH_KIND = {
    youth:     { key: 'youth',     name: '유소년 육성', line: '유소년을 집중 육성',       icon: '🌱' },
    attack:    { key: 'attack',    name: '공격 육성',   line: '스피드·테크닉 성장 가중', icon: '⚡' },
    defense:   { key: 'defense',   name: '수비 육성',   line: '파워·몸싸움 성장 가중',   icon: '🛡️' },
    technique: { key: 'technique', name: '기술 육성',   line: '테크닉·패스 성장 가중',   icon: '🎯' },
    allround:  { key: 'allround',  name: '균형 육성',   line: '전 능력치 고른 성장',     icon: '🧭' }
  };
  var GROWTH_BIAS = {
    youth:     { s: 1.05, t: 1.20, p: 1.00 },
    attack:    { s: 1.50, t: 1.30, p: 0.70 },
    defense:   { s: 0.80, t: 0.75, p: 1.50 },
    technique: { s: 0.75, t: 1.50, p: 1.00 },
    allround:  { s: 1.10, t: 1.10, p: 1.10 }
  };
  DS.GROWTH_KIND = GROWTH_KIND;
  DS.GROWTH_BIAS = GROWTH_BIAS;

  /* ═════════════ v124 — 감독 등급별 차등 육성(유소년 EXP · 선수 EXP) ═════════════
     v123까지는 감독마다 growth.expMult/youthMult 가 제각각(1.05~1.30)이라 등급과 값이 어긋났다.
     이제 **등급이 곧 값**이다 — 동 +10%/+5% · 은 +16%/+10% · 금 +23%/+15% · 레전드 +30%/+20%.
     (육성 성향(kind)·능력치 분배(bias)는 감독 개성으로 그대로 남긴다) */
  /* v131 — 동급 너프: 동 감독의 EXP 보너스를 **유소년 +5% · 선수 +0%** 로 내렸다.
     (은·금·레전드는 v124 값 그대로 — 등급 차이를 더 벌린다) */
  var MGR_TIER_EXP = {
    dong:   { youth: 0.05, player: 0.00 },
    eun:    { youth: 0.16, player: 0.10 },
    geum:   { youth: 0.23, player: 0.15 },
    legend: { youth: 0.30, player: 0.20 }
  };
  DS.MGR_TIER_EXP = MGR_TIER_EXP;
  /* 등급(tier) + 기존 growth(성향·분배) → 그 등급의 EXP 배율을 입힌 growth */
  DS.mgrGrowthFor = function (tier, growth) {
    var e = MGR_TIER_EXP[tier] || MGR_TIER_EXP.dong, g = growth || {};
    return {
      kind: g.kind || 'allround',
      expMult: 1 + e.player,
      youthMult: 1 + e.youth,
      bias: g.bias || GROWTH_BIAS.allround
    };
  };

  /* [성장 유형, EXP 배율, 유소년 배율(없으면 1)] */
  var MGR_GROWTH = {
    /* 동급 */
    m01: ['allround', 1.06], m02: ['defense', 1.06], m03: ['defense', 1.06], m04: ['technique', 1.06],
    m05: ['defense', 1.08], m06: ['attack', 1.08], m07: ['youth', 1.08, 1.30], m08: ['attack', 1.08],
    /* 은급 */
    m09: ['allround', 1.10], m10: ['attack', 1.12], m11: ['youth', 1.10, 1.32], m12: ['defense', 1.12],
    m13: ['attack', 1.10], m14: ['defense', 1.12], m15: ['allround', 1.10], m16: ['youth', 1.12, 1.35],
    m17: ['defense', 1.10], m18: ['technique', 1.10],
    /* 금급 */
    m19: ['allround', 1.18], m20: ['attack', 1.20], m21: ['youth', 1.16, 1.36], m22: ['defense', 1.20],
    m23: ['attack', 1.18], m24: ['defense', 1.16], m25: ['allround', 1.20], m26: ['attack', 1.20],
    m27: ['defense', 1.18],
    /* 레전드 */
    m28: ['technique', 1.30], m29: ['defense', 1.30], m30: ['attack', 1.30], m31: ['attack', 1.28],
    m32: ['allround', 1.30],
    /* v21 확장 18명 */
    m33: ['allround', 1.05], m34: ['defense', 1.06], m35: ['youth', 1.06, 1.30], m36: ['technique', 1.06],
    m37: ['defense', 1.08], m38: ['technique', 1.10], m39: ['attack', 1.12], m40: ['youth', 1.12, 1.34],
    m41: ['attack', 1.10], m42: ['defense', 1.10], m43: ['allround', 1.10], m44: ['attack', 1.18],
    m45: ['allround', 1.18], m46: ['youth', 1.18, 1.32], m47: ['defense', 1.18], m48: ['attack', 1.20],
    m49: ['technique', 1.28], m50: ['defense', 1.26]
  };
  (function () {
    var i, row, kind;
    for (i = 0; i < MANAGERS.length; i++) {
      row = MGR_GROWTH[MANAGERS[i].id] || ['allround', 1];
      kind = GROWTH_KIND[row[0]] ? row[0] : 'allround';
      /* v124 — EXP 배율은 감독 개성이 아니라 **등급**이 정한다(MGR_TIER_EXP).
         이 블록은 아래 DS.mgrGrowthFor 보다 먼저 돌기 때문에 값을 직접 계산한다. */
      var te = MGR_TIER_EXP[MANAGERS[i].rarity] || MGR_TIER_EXP.dong;
      MANAGERS[i].growth = {
        kind: kind,
        expMult: 1 + te.player,
        youthMult: 1 + te.youth,
        bias: { s: GROWTH_BIAS[kind].s, t: GROWTH_BIAS[kind].t, p: GROWTH_BIAS[kind].p }
      };
    }
  })();

  /* 감독의 육성 특성 — 기본값(구버전 감독 데이터)도 안전하게 돌려준다 */
  DS.growthOf = function (m) {
    if (m && m.growth && m.growth.bias) { return m.growth; }
    return { kind: 'allround', expMult: 1, youthMult: 1, bias: GROWTH_BIAS.allround };
  };
  /* 화면 표기용 — 예: ['유소년 EXP +35%', '유소년을 집중 육성'] */
  DS.growthChips = function (m) {
    var g = DS.growthOf(m), k = GROWTH_KIND[g.kind] || GROWTH_KIND.allround, out = [];
    if (g.youthMult > 1) { out.push('유소년 EXP +' + Math.round((g.youthMult - 1) * 100) + '%'); }
    if (g.expMult > 1) { out.push('선수 EXP +' + Math.round((g.expMult - 1) * 100) + '%'); }
    out.push(k.line);
    return out;
  };
  DS.growthLine = function (m) { return DS.growthChips(m).join(' · '); };
  DS.growthKind = function (m) { var g = DS.growthOf(m); return GROWTH_KIND[g.kind] || GROWTH_KIND.allround; };

  /* ═════════════ v124 — 레전드 감독 전용 오라(고유 패시브) 7종 ═════════════
     내장 레전드 감독 7명(m28~m32 · m49 · m50)에게 한 명씩 붙는 고유 패시브.
     각 fx 는 경기 엔진이 그대로 읽는 값이다(game.js v42MatchPayload → match.js v42cfg):
       passErrCut  패스 오차 감소(0.10 = -10%) · mgrAcc 슛 정확도(+0.02 = +2%p)
       mgrShotProb 슛 시도 확률 · mgrBoxXg 박스 안 xG · mgrDef 수비 · mgrPress 압박
       mgrSetpiece 세트피스 xG · oppXgCut 상대 xG 감소 · oppAccCut 상대 슛 정확도 감소
       momStart 시작 모멘텀 · cardCost 카드 비용 감소
     금급 감독이 국가대표 월드컵 우승으로 레전드가 되면 이 7개 중 하나를 무작위로 받는다. */
  var LEGEND_AURAS = [
    { key: 'pass_web', name: '패스의 그물', icon: '🕸', mgr: 'm28',
      line: '패스 오차 -10% · 슛 정확도 +2%p — 공이 발에 붙어 돈다',
      fx: { passErrCut: 0.10, mgrAcc: 0.020 } },
    { key: 'iron_wall', name: '철벽 요새', icon: '🧱', mgr: 'm29',
      line: '상대 xG -0.045 · 수비 +3 — 골문 앞 30미터를 내주지 않는다',
      fx: { oppXgCut: 0.045, mgrDef: 3 } },
    { key: 'cold_finish', name: '냉정한 결정력', icon: '❄️', mgr: 'm30',
      line: '슛 정확도 +3.5%p · 박스 xG +0.018 — 온 찬스를 놓치지 않는다',
      fx: { mgrAcc: 0.035, mgrBoxXg: 0.018 } },
    { key: 'storm_wing', name: '폭풍 윙백', icon: '🌪', mgr: 'm31',
      line: '압박 +2.5 · 시작 모멘텀 +6 — 라인이 30미터 밀어 올라간다',
      fx: { mgrPress: 2.5, momStart: 6 } },
    { key: 'unbeaten', name: '무패의 균형', icon: '⚖️', mgr: 'm32',
      line: '상대 슛 정확도 -3%p · 세트피스 xG +0.010 · 카드 비용 -1 — 화려함 없이 이긴다',
      fx: { oppAccCut: 0.030, mgrSetpiece: 0.010, cardCost: 1 } },
    { key: 'halfspace', name: '하프스페이스 창의', icon: '🎩', mgr: 'm49',
      line: '패스 오차 -6% · 슛 정확도 +2.5%p · 모멘텀 +4 — 라인 사이에서 그림을 그린다',
      fx: { passErrCut: 0.06, mgrAcc: 0.025, momStart: 4 } },
    { key: 'six_second', name: '6초 압박', icon: '⏱', mgr: 'm50',
      line: '압박 +3 · 상대 xG -0.02 · 수비 +1.5 — 잃으면 6초 안에 되찾는다',
      fx: { mgrPress: 3, oppXgCut: 0.020, mgrDef: 1.5 } }
  ];
  DS.LEGEND_AURAS = LEGEND_AURAS;
  DS.legendAuraOf = function (key) {
    var i;
    for (i = 0; i < LEGEND_AURAS.length; i++) { if (LEGEND_AURAS[i].key === key) { return LEGEND_AURAS[i]; } }
    return null;
  };
  DS.legendAuraKeys = function () { return LEGEND_AURAS.map(function (a) { return a.key; }); };
  /* 내장 레전드 감독의 기본 오라(승급 감독은 세이브에서 고른 오라를 쓴다) */
  DS.legendAuraOfManager = function (m) {
    if (!m) { return null; }
    if (m.aura) { return DS.legendAuraOf(m.aura); }
    var i;
    for (i = 0; i < LEGEND_AURAS.length; i++) { if (LEGEND_AURAS[i].mgr === m.id) { return LEGEND_AURAS[i]; } }
    return null;
  };
  (function () {
    var i, a;
    for (i = 0; i < LEGEND_AURAS.length; i++) {
      a = LEGEND_AURAS[i];
      var m = null, j;
      for (j = 0; j < MANAGERS.length; j++) { if (MANAGERS[j].id === a.mgr) { m = MANAGERS[j]; break; } }
      if (m) { m.aura = a.key; }
    }
  })();

  /* 감독이 보유한 변칙 포메이션 — 마이팀에서 선택 가능 */
  DS.managerAnomalies = function (m) {
    var out = [], i, k, keys = DS.managerFormations(m);
    for (i = 0; i < keys.length; i++) {
      k = keys[i];
      if (k && DS.isAnomaly(k) && out.indexOf(k) < 0) { out.push(k); }
    }
    return out;
  };
  DS.managerFormations = function (m) {
    var out = [], i, keys;
    if (!m) { return out; }
    keys = (m.formations && m.formations.length) ? m.formations.slice() : [m.formation, m.alt];
    for (i = 0; i < keys.length; i++) { if (keys[i] && DS.FORMATIONS[keys[i]] && out.indexOf(keys[i]) < 0) { out.push(keys[i]); } }
    return out;
  };
  DS.managerStyle = function (m) { return DS.tacticStyle(m && m.tacticStyle); };

  DS.MANAGERS = MANAGERS;
  DS.managerOf = function (id) {
    var i;
    for (i = 0; i < MANAGERS.length; i++) { if (MANAGERS[i].id === id) { return MANAGERS[i]; } }
    return MANAGERS[0];
  };
  DS.managerIndex = function (id) {
    var i;
    for (i = 0; i < MANAGERS.length; i++) { if (MANAGERS[i].id === id) { return i; } }
    return -1;
  };
  /* 영입 가격 (동/은/금/레전드)
     v124 — 등급별 값을 전면 상향(동 1,200→3,000 · 은 3,200→6,500 · 금 6,800→14,000 · 레전드 14,000→30,000).
     등급이 오를수록 '한 단계 더' 벌어지게(2.2배 → 2.1배) 잡아 상위 감독의 값을 만들었다. */
  var MANAGER_PRICE = { dong: 5000, eun: 15000, geum: 30000, legend: 65000 };
  DS.MANAGER_PRICE = MANAGER_PRICE;
  DS.managerPrice = function (mgr) { return mgr ? (MANAGER_PRICE[mgr.rarity] || 15000) : 0; };

  /* ═════════════ v174 ① — 감독 승급 계약 비용 ═════════════
     호진 님 지시(2026-12-14): "2부 승격·1부 우승·월드컵 우승에 자동으로 공짜 승급되던 걸, 조건 달성하면
     승급 **자격**만 열고 감독실에서 돈을 내고 계약한다". 비용은 지시서 확정값 —
     은 8,000 · 금 20,000 · 레전드 50,000 (기존 세이브에서 이미 승급된 등급은 그대로 유지).
     · 등급이 오를수록 EXP·영입가·라인 버프·카드 횟수가 함께 오르므로(normal) 값도 사다리로 벌린다. */
  var MGR_PROMO_COST = { dong: 0, eun: 8000, geum: 20000, legend: 50000 };
  DS.MGR_PROMO_COST = MGR_PROMO_COST;
  DS.mgrPromoCost = function (tier) { return MGR_PROMO_COST[tier] || 0; };

  /* ═════════════ v174 ② — 코치진 3슬롯 (감독실 · 1부 승격 시 영구 해금) ═════════════
     호진 님 지시(2026-12-14): "감독실에 수석코치/분석관/피지컬코치 3슬롯 · 1부 승격 시 해금 ·
     기존 감독 데이터를 그대로 재활용 · 역할에 맞는 소폭 보너스".
     · 클럽 > 구단의 은퇴 선수 스태프(STAFF_SLOTS: 코치·스카우터·아카데미)와는 **완전히 별개**다.
     · 배치 대상은 **보유 감독(S.managers)** 중 주 감독이 아닌 사람 — 50명 이름·초상·등급을 그대로 쓴다.
     · 보너스는 경기 엔진이 이미 읽는 칸(passErrCut·mgrAcc·oppXgCut)과 적은 배율(체력 소모·휴식 회복·
       후보 교체비)에만 걸어 기존 밸런스를 뒤집지 않는다. 등급이 높을수록 조금 더 준다. */
  var COACH_SLOTS = [
    { key: 'head', name: '수석코치', icon: '📋', tag: '전술·경기 보정',
      desc: '경기 중 패스·마무리 판정을 조금 끌어올립니다',
      line: '패스 오차 ↓ · 슛 정확도 ↑' },
    { key: 'analyst', name: '분석관', icon: '🔬', tag: '상대 분석·스카우트',
      desc: '상대의 결정적 장면을 줄이고, 영입 후보 교체비를 아낍니다',
      line: '상대 xG ↓ · 후보 교체비 ↓' },
    { key: 'phys', name: '피지컬코치', icon: '💪', tag: '컨디션·체력',
      desc: '경기 중 체력 소모를 줄이고 팀 휴식 회복량을 올립니다',
      line: '경기 체력 소모 ↓ · 휴식 회복 ↑' }
  ];
  DS.COACH_SLOTS = COACH_SLOTS;
  DS.coachSlot = function (key) {
    for (var i = 0; i < COACH_SLOTS.length; i++) { if (COACH_SLOTS[i].key === key) { return COACH_SLOTS[i]; } }
    return null;
  };
  var COACH_TIER = { dong: 0, eun: 1, geum: 2, legend: 3 };
  DS.coachTierIndex = function (tier) {
    var v = COACH_TIER[tier];
    return (typeof v === 'number') ? v : 0;
  };
  /* 등급별 효과 — 표와 엔진이 같은 값을 쓴다(동 · 은 · 금 · 레전드) */
  var COACH_FX = {
    head: [
      { passErrCut: 0.010, mgrAcc: 0.003 },
      { passErrCut: 0.015, mgrAcc: 0.005 },
      { passErrCut: 0.020, mgrAcc: 0.007 },
      { passErrCut: 0.025, mgrAcc: 0.010 }
    ],
    analyst: [
      { oppXgCut: 0.008, scout: 0.03 },
      { oppXgCut: 0.012, scout: 0.04 },
      { oppXgCut: 0.016, scout: 0.05 },
      { oppXgCut: 0.020, scout: 0.06 }
    ],
    phys: [
      { drainCut: 0.010, rest: 1 },
      { drainCut: 0.015, rest: 1 },
      { drainCut: 0.020, rest: 2 },
      { drainCut: 0.025, rest: 3 }
    ]
  };
  DS.coachFx = function (slotKey, tier) {
    var row = COACH_FX[slotKey];
    if (!row) { return {}; }
    var fx = row[DS.coachTierIndex(tier)] || row[0], out = {}, k;
    for (k in fx) { if (Object.prototype.hasOwnProperty.call(fx, k)) { out[k] = fx[k]; } }
    return out;
  };
  /* 화면 표기 — 예: '패스 오차 -2.0% · 슛 정확도 +0.7%p' */
  DS.coachFxLine = function (slotKey, tier) {
    var fx = DS.coachFx(slotKey, tier), out = [];
    if (fx.passErrCut) { out.push('패스 오차 -' + (fx.passErrCut * 100).toFixed(1) + '%'); }
    if (fx.mgrAcc) { out.push('슛 정확도 +' + (fx.mgrAcc * 100).toFixed(1) + '%p'); }
    if (fx.oppXgCut) { out.push('상대 xG -' + (fx.oppXgCut * 100).toFixed(1) + '%'); }
    if (fx.scout) { out.push('후보 교체비 -' + Math.round(fx.scout * 100) + '%'); }
    if (fx.drainCut) { out.push('경기 체력 소모 -' + (fx.drainCut * 100).toFixed(1) + '%'); }
    if (fx.rest) { out.push('팀 휴식 회복 +' + fx.rest); }
    return out.join(' · ');
  };

  /* ═════════════ v131 — 감독 등급 + 성향별 팀 버프 · 전술 카드 등급 한도 ═════════════
     호진님 지시: "영입가 상향 · 동 감독 너프 · 은/금/레전드 성향별 팀 버프".
     · 동       — 추가 스탯 버프 없음
     · 은/금/레전드 — 감독 성향의 **핵심 라인**에 +1 / +2 / +2
       수비·헌신·냉정(counter)      → DF · GK +N
       공격·투지·패기(press/direct/wingplay) → FW +N
       점유·창의·기교(tikitaka/hybrid)       → MF +N
       균형·화합(balanced)          → 전 포지션 +N (조직력)
     · 레전드 7명의 개별 전용 오라(LEGEND_AURAS)는 그대로 유지하고 이 라인 버프가 **더해진다**.
     엔진(match.js abV)이 이 값을 그대로 읽어 패스·수비·슛·GK 판정에 더한다. */
  var MGR_LINE = {
    df:  { key: 'df',  line: 'DF/GK', label: '수비·헌신', icon: '🛡', color: '#3f7fb8',
      desc: '수비수·골키퍼의 판정 능력치가 오릅니다', pos: ['GK', 'CB', 'LB', 'RB', 'LWB', 'RWB'] },
    mf:  { key: 'mf',  line: 'MF', label: '점유·창의', icon: '🎼', color: '#38a86b',
      desc: '미드필더의 패스·판정 능력치가 오릅니다', pos: ['DM', 'CM', 'AM', 'LM', 'RM'] },
    fw:  { key: 'fw',  line: 'FW', label: '공격·투지', icon: '⚡', color: '#e2553f',
      desc: '공격수의 슛·움직임 판정 능력치가 오릅니다', pos: ['LWF', 'RWF', 'ST', 'CF'] },
    org: { key: 'org', line: '전 포지션', label: '균형·화합', icon: '🧭', color: '#b07d1f',
      desc: '전 포지션(조직력)의 판정 능력치가 오릅니다', pos: null }
  };
  DS.MGR_LINE = MGR_LINE;
  /* 감독 성향(tacticStyle) → 핵심 라인 */
  var MGR_LINE_BY_STYLE = {
    counter: 'df', gegenpress: 'fw', direct: 'fw', wingplay: 'fw',
    tikitaka: 'mf', hybrid3241: 'mf', balanced: 'org'
  };
  var MGR_LINE_AMT = { dong: 0, eun: 1, geum: 2, legend: 2 };
  DS.MGR_LINE_AMT = MGR_LINE_AMT;
  /* 이 감독이 경기에서 받는 라인 버프 — { key, line, label, icon, color, amount, text } */
  DS.mgrLineBuff = function (m) {
    if (!m) { return null; }
    var k = MGR_LINE_BY_STYLE[m.tacticStyle] || 'org';
    var amt = MGR_LINE_AMT[m.rarity];
    if (typeof amt !== 'number') { amt = 0; }
    var d = MGR_LINE[k];
    return { key: k, line: d.line, label: d.label, icon: d.icon, color: d.color,
      amount: amt, pos: d.pos, desc: d.desc,
      text: amt > 0 ? (d.line + ' +' + amt) : '추가 스탯 버프 없음' };
  };
  /* 전술 카드 경기당 사용 한도 · [자동] 간격(분) — 등급이 정한다 */
  var CARD_QUOTA = {
    dong:   { uses: 3, gap: 28 },
    eun:    { uses: 4, gap: 21 },
    geum:   { uses: 5, gap: 17 },
    legend: { uses: 6, gap: 14 }
  };
  DS.CARD_QUOTA = CARD_QUOTA;
  DS.cardQuotaOf = function (m) {
    var q = (m && CARD_QUOTA[m.rarity]) ? CARD_QUOTA[m.rarity] : CARD_QUOTA.dong;
    return { uses: q.uses, gap: q.gap, rarity: (m && m.rarity) || 'dong' };
  };


  /* ═════════════ v89 — 구단 비서 (SECRETARIES) ═════════════
     감독(유저) 곁에서 브리핑·보고를 맡는 구단 비서. 처음 시작하면 기본 비서 1명(강준호)이 무료로
     활성화되고(v122 — 기본은 강준호), 스페셜 비서 13명(한하늘 포함 · v141 신규 2명)은 상점에서 하나씩 여는 자리다.
     v175 — 가격은 인당 2,200원으로 13명 통일(호진 님 확정 2026-12-14 · 이전 1,900원/v141 신규 2명 2,500원).
     v141 신규 2명(sp_11·sp_12)만 공통 경기 수익 +8%(나머지 +5%)이고, 13명 전원 번들은 상점에서 19,900원이다.
     지금은 잠금 표시만 하고, S.secretary.unlocked 에 id 가 들어오면 바로 갈아끼울 수 있게
     데이터·상태 구조만 깔끔하게 잡아 둔다(과금 상품을 붙일 때 이 배열만 늘리면 된다).
       tier : 'basic'(기본 무료) · 'special'(스페셜 · 잠금)
       price: 스페셜 단품 가격(원) — iap.js 상품표가 이 값을 그대로 쓴다(v175 · 13명 모두 2,200원)
       art  : 512² WebP — 비서실 카드·보고 카드·상단 칩 아바타에 같은 파일을 쓴다
       fullArt : v90 — 전신 컷(투명 PNG/WebP). 브리핑·보고 오버레이(#m-sec)의 무대에 세운다.
              전신 컷이 없는 스페셜 비서는 비워 두면 art(초상화)로 대체된다.
       fullArts: v140c — 전신 포즈(브리핑·보고·격려 + v140c 승리·분석 + v152 신규 동작 2종 = 7포즈). 보고가 열릴 때마다 다음 포즈로 넘어가
              같은 비서가 늘 같은 자세로 서 있지 않게 한다(fullArt = fullArts[0], 하위 호환).
       line : 비서가 감독님께 말을 거는 전용 한 줄(보고 카드 하단)
       fx   : 선택 시 적용되는 소소한 보너스(없으면 {}). 지금은 rest(무료 휴식 +N)만 지원. */
  var SECRETARIES = [
    { id: 'sec_junho', name: '강준호', role: '구단 비서', tier: 'basic', premium: false, price: 0,
      art: 'assets/secretaries/sec_junho.webp',
      fullArt: 'assets/secretaries/sec_junho_full_1.webp',
      fullArts: ['assets/secretaries/sec_junho_full_1.webp', 'assets/secretaries/sec_junho_full_2.webp',
                 'assets/secretaries/sec_junho_full_3.webp', 'assets/secretaries/sec_junho_full_4.webp',
                 'assets/secretaries/sec_junho_full_5.webp',
                 'assets/secretaries/sec_junho_full_6.webp', 'assets/secretaries/sec_junho_full_7.webp'],
      tag: '밝고 똑부러지는 신입 비서 — 처음 감독님을 모시는 사람',
      hello: '감독님, 처음 뵙겠습니다. 이번 시즌부터 구단 비서를 맡은 강준호입니다.',
      line: '감독님, 오늘 확인하실 것부터 순서대로 정리해 두었습니다.',
      fx: {} },
    { id: 'sec_haneul', name: '한하늘', role: '비서실 매니저', tier: 'special', premium: true, price: 2200,
      art: 'assets/secretaries/sec_haneul.webp',
      fullArt: 'assets/secretaries/sec_haneul_full.webp',
      fullArts: ['assets/secretaries/sec_haneul_full.webp', 'assets/secretaries/sec_haneul_full_2.webp',
                 'assets/secretaries/sec_haneul_full_3.webp', 'assets/secretaries/sec_haneul_full_4.webp',
                 'assets/secretaries/sec_haneul_full_5.webp',
                 'assets/secretaries/sec_haneul_full_6.webp', 'assets/secretaries/sec_haneul_full_7.webp'],
      tag: '단정하고 세련된 비서실 매니저 — 안경 너머로 판을 읽는 사람',
      hello: '감독님, 처음 뵙겠습니다. 이번 시즌부터 구단 비서를 맡은 한하늘입니다.',
      line: '감독님, 오늘 확인하실 것부터 순서대로 정리해 두었습니다.',
      fx: {} },
    { id: 'sec_yerin', name: '서예린', role: '수석 비서', tier: 'special', premium: true, price: 2200,
      art: 'assets/secretaries/sp_01.webp',
      fullArt: 'assets/secretaries/sp_01_full_1.webp',
      fullArts: ['assets/secretaries/sp_01_full_1.webp', 'assets/secretaries/sp_01_full_2.webp',
                 'assets/secretaries/sp_01_full_3.webp', 'assets/secretaries/sp_01_full_4.webp',
                 'assets/secretaries/sp_01_full_5.webp',
                 'assets/secretaries/sp_01_full_6.webp', 'assets/secretaries/sp_01_full_7.webp'],
      tag: '구단의 모든 보고를 한 장으로 정리하는 수석 비서',
      hello: '감독님, 수석 비서 서예린입니다. 오늘 보고는 제가 한 장으로 올리겠습니다.',
      line: '보고는 짧게, 결정은 빠르게 — 정리해 두었습니다, 감독님.',
      fx: {} },
    { id: 'sec_yunseul', name: '나윤슬', role: '응원단장', tier: 'special', premium: true, price: 2200,
      art: 'assets/secretaries/sp_02.webp',
      fullArt: 'assets/secretaries/sp_02_full_1.webp',
      fullArts: ['assets/secretaries/sp_02_full_1.webp', 'assets/secretaries/sp_02_full_2.webp',
                 'assets/secretaries/sp_02_full_3.webp', 'assets/secretaries/sp_02_full_4.webp',
                 'assets/secretaries/sp_02_full_5.webp',
                 'assets/secretaries/sp_02_full_6.webp', 'assets/secretaries/sp_02_full_7.webp'],
      tag: '관중석 목소리를 두 배로 만드는 응원단장',
      hello: '감독님! 오늘 관중석은 제가 책임집니다. 목청껏 응원할게요!',
      line: '감독님, 관중석 준비 끝났어요! 오늘 목소리 크게 갑니다!',
      fx: {} },
    { id: 'sec_sera', name: '윤세라', role: '데이터 분석관', tier: 'special', premium: true, price: 2200,
      art: 'assets/secretaries/sp_03.webp',
      fullArt: 'assets/secretaries/sp_03_full_1.webp',
      fullArts: ['assets/secretaries/sp_03_full_1.webp', 'assets/secretaries/sp_03_full_2.webp',
                 'assets/secretaries/sp_03_full_3.webp', 'assets/secretaries/sp_03_full_4.webp',
                 'assets/secretaries/sp_03_full_5.webp',
                 'assets/secretaries/sp_03_full_6.webp', 'assets/secretaries/sp_03_full_7.webp'],
      tag: '상대의 버릇을 숫자로 읽는 분석관',
      hello: '감독님, 상대 최근 3경기 지표부터 뽑아 두었습니다. 한 줄로 말씀드릴게요.',
      line: '감독님, 상대 압박 지표가 평소보다 낮습니다. 후방 빌드업이 열려 있습니다.',
      fx: {} },
    { id: 'sec_ideon', name: '강이든', role: '트레이닝 코치', tier: 'special', premium: true, price: 2200,
      art: 'assets/secretaries/sp_04.webp',
      fullArt: 'assets/secretaries/sp_04_full_1.webp',
      fullArts: ['assets/secretaries/sp_04_full_1.webp', 'assets/secretaries/sp_04_full_2.webp',
                 'assets/secretaries/sp_04_full_3.webp', 'assets/secretaries/sp_04_full_4.webp',
                 'assets/secretaries/sp_04_full_5.webp',
                 'assets/secretaries/sp_04_full_6.webp', 'assets/secretaries/sp_04_full_7.webp'],
      tag: '몸만들기는 맡겨 달라는 트레이닝 코치',
      hello: '감독님, 몸만들기는 제게 맡기세요. 이번 주 훈련표 뽑아 왔습니다.',
      line: '감독님, 오늘 훈련 강도는 제가 조절하겠습니다. 무리 없이 갑니다.',
      fx: {} },
    { id: 'sec_jua', name: '백주아', role: '미디어 담당', tier: 'special', premium: true, price: 2200,
      art: 'assets/secretaries/sp_05.webp',
      fullArt: 'assets/secretaries/sp_05_full_1.webp',
      fullArts: ['assets/secretaries/sp_05_full_1.webp', 'assets/secretaries/sp_05_full_2.webp',
                 'assets/secretaries/sp_05_full_3.webp', 'assets/secretaries/sp_05_full_4.webp',
                 'assets/secretaries/sp_05_full_5.webp',
                 'assets/secretaries/sp_05_full_6.webp', 'assets/secretaries/sp_05_full_7.webp'],
      tag: '인터뷰·기자회견을 정리하는 미디어 담당',
      hello: '감독님, 오늘 인터뷰는 한 줄만 준비하시면 나머지는 제가 받겠습니다.',
      line: '감독님, 기자들 질문 세 개로 추렸습니다. 답만 주시면 됩니다.',
      fx: {} },
    { id: 'sec_hayun', name: '도하윤', role: '스카우트', tier: 'special', premium: true, price: 2200,
      art: 'assets/secretaries/sp_06.webp',
      fullArt: 'assets/secretaries/sp_06_full_1.webp',
      fullArts: ['assets/secretaries/sp_06_full_1.webp', 'assets/secretaries/sp_06_full_2.webp',
                 'assets/secretaries/sp_06_full_3.webp', 'assets/secretaries/sp_06_full_4.webp',
                 'assets/secretaries/sp_06_full_5.webp',
                 'assets/secretaries/sp_06_full_6.webp', 'assets/secretaries/sp_06_full_7.webp'],
      tag: '밤의 관중석에서 선수를 찾는 스카우트',
      hello: '감독님, 이번 창에 챙겨야 할 선수 명단입니다. 조용히 다녀왔습니다.',
      line: '감독님, 이 선수는 아직 남들 눈에 안 띕니다. 지금이 타이밍입니다.',
      fx: {} },
    { id: 'sec_somi', name: '임소미', role: '전술 보조', tier: 'special', premium: true, price: 2200,
      art: 'assets/secretaries/sp_07.webp',
      fullArt: 'assets/secretaries/sp_07_full_1.webp',
      fullArts: ['assets/secretaries/sp_07_full_1.webp', 'assets/secretaries/sp_07_full_2.webp',
                 'assets/secretaries/sp_07_full_3.webp', 'assets/secretaries/sp_07_full_4.webp',
                 'assets/secretaries/sp_07_full_5.webp',
                 'assets/secretaries/sp_07_full_6.webp', 'assets/secretaries/sp_07_full_7.webp'],
      tag: '전술판을 늘 들고 다니는 전술 보조',
      hello: '감독님! 전술판 정리 끝났어요. 오늘은 어느 쪽으로 갈까요?',
      line: '감독님, 상대 왼쪽이 비어 있습니다. 전술판에 표시해 뒀어요!',
      fx: {} },
    { id: 'sec_harin', name: '유하린', role: '의전 비서', tier: 'special', premium: true, price: 2200,
      art: 'assets/secretaries/sp_08.webp',
      fullArt: 'assets/secretaries/sp_08_full_1.webp',
      fullArts: ['assets/secretaries/sp_08_full_1.webp', 'assets/secretaries/sp_08_full_2.webp',
                 'assets/secretaries/sp_08_full_3.webp', 'assets/secretaries/sp_08_full_4.webp',
                 'assets/secretaries/sp_08_full_5.webp',
                 'assets/secretaries/sp_08_full_6.webp', 'assets/secretaries/sp_08_full_7.webp'],
      tag: '회장실과 구단주 일정을 조율하는 의전 비서',
      hello: '감독님, 회장실 일정은 제가 조율해 두었습니다. 편하게 집중하세요.',
      line: '감독님, 구단주님 보고는 제가 다듬어 올리겠습니다.',
      fx: {} },
    { id: 'sec_segyeong', name: '문세경', role: '메디컬 트레이너', tier: 'special', premium: true, price: 2200,
      art: 'assets/secretaries/sp_09.webp',
      fullArt: 'assets/secretaries/sp_09_full_1.webp',
      fullArts: ['assets/secretaries/sp_09_full_1.webp', 'assets/secretaries/sp_09_full_2.webp',
                 'assets/secretaries/sp_09_full_3.webp', 'assets/secretaries/sp_09_full_4.webp',
                 'assets/secretaries/sp_09_full_5.webp',
                 'assets/secretaries/sp_09_full_6.webp', 'assets/secretaries/sp_09_full_7.webp'],
      tag: '휴식과 회복을 끝까지 챙기는 메디컬 트레이너',
      hello: '감독님, 선수들 몸 상태부터 봤습니다. 휴식은 제가 챙길게요.',
      line: '감독님, 오늘은 쉬어야 합니다. 회복이 다음 경기를 만듭니다.',
      fx: { rest: 1 } },
    { id: 'sec_chaerin', name: '채린', role: '명예·시상 담당', tier: 'special', premium: true, price: 2200,
      art: 'assets/secretaries/sp_10.webp',
      fullArt: 'assets/secretaries/sp_10_full_1.webp',
      fullArts: ['assets/secretaries/sp_10_full_1.webp', 'assets/secretaries/sp_10_full_2.webp',
                 'assets/secretaries/sp_10_full_3.webp', 'assets/secretaries/sp_10_full_4.webp',
                 'assets/secretaries/sp_10_full_5.webp',
                 'assets/secretaries/sp_10_full_6.webp', 'assets/secretaries/sp_10_full_7.webp'],
      tag: '트로피와 기록을 관리하는 명예 담당',
      hello: '감독님, 트로피는 제가 닦아 두겠습니다. 올해도 하나 더 놓으시죠.',
      line: '감독님, 이번 시즌 기록이 명예의 전당 기준에 닿았습니다.',
      fx: {} },
    /* ═════════════ v141 — 신규 스페셜 비서 2종 (호진 님 확정 시안 · v175 2,200원 통일 · 각 전신 5컷) ═════════════
       v207 — 호진 님 지시 "김다정 차유나 가격내렸으니 능력조정": 다른 2,200원 비서와 같은
       '공통 경기 수익 +5% + 고유 특기 1줄'로 내렸다(v107.js SEC 주석 참고).
       일러스트는 시안 그대로 — 푸근한 체형(sp_11) · 센 언니(sp_12). 누끼는 마젠타 크로마키(v141_key.py). */
    { id: 'sp_11', name: '김다정', role: '후생·멘탈 매니저', tier: 'special', premium: true, price: 2200,
      art: 'assets/secretaries/sp_11.webp',
      fullArt: 'assets/secretaries/sp_11_full_1.webp',
      fullArts: ['assets/secretaries/sp_11_full_1.webp', 'assets/secretaries/sp_11_full_2.webp',
                 'assets/secretaries/sp_11_full_3.webp', 'assets/secretaries/sp_11_full_4.webp',
                 'assets/secretaries/sp_11_full_5.webp',
                 'assets/secretaries/sp_11_full_6.webp', 'assets/secretaries/sp_11_full_7.webp'],
      tag: '푸근한 웃음으로 선수단 기를 살리는 후생·멘탈 매니저 — 훈련 성장 +8%',
      hello: '감독님, 오늘 선수들 표정부터 봤어요. 다들 괜찮아 보여요!',
      line: '감독님, 힘들 때는 제가 다독일게요. 오늘 한 번 쉬어 가시죠.',
      fx: {} },
    { id: 'sp_12', name: '차유나', role: '수석 협상 실장', tier: 'special', premium: true, price: 2200,
      art: 'assets/secretaries/sp_12.webp',
      fullArt: 'assets/secretaries/sp_12_full_1.webp',
      fullArts: ['assets/secretaries/sp_12_full_1.webp', 'assets/secretaries/sp_12_full_2.webp',
                 'assets/secretaries/sp_12_full_3.webp', 'assets/secretaries/sp_12_full_4.webp',
                 'assets/secretaries/sp_12_full_5.webp',
                 'assets/secretaries/sp_12_full_6.webp', 'assets/secretaries/sp_12_full_7.webp'],
      tag: '협상 테이블에서 한 발도 안 물러서는 수석 협상 실장 — 팬 획득 +12%',
      hello: '감독님, 협상은 제가 나갑니다. 값은 제가 깎아 올게요.',
      line: '감독님, 상대가 먼저 지쳤습니다. 지금 밀면 값이 내려갑니다.',
      fx: {} }
  ];
  DS.SECRETARIES = SECRETARIES;
  DS.SECRETARY_DEFAULT = 'sec_junho';
  /* v122 — 전신 포즈 목록(없으면 fullArt 한 장으로 대체) · v140c 5포즈 */
  DS.secretaryPoses = function (sec) {
    if (sec && sec.fullArts && sec.fullArts.length) { return sec.fullArts; }
    if (sec && sec.fullArt) { return [sec.fullArt]; }
    return [];
  };
  DS.secretaryOf = function (id) {
    var i;
    for (i = 0; i < SECRETARIES.length; i++) { if (SECRETARIES[i].id === id) { return SECRETARIES[i]; } }
    return SECRETARIES[0];
  };
  DS.secretaryIndex = function (id) {
    var i;
    for (i = 0; i < SECRETARIES.length; i++) { if (SECRETARIES[i].id === id) { return i; } }
    return 0;
  };
  /* 선택한 비서의 보너스(없으면 0). 무료 기본 비서는 늘 0이라 밸런스에 영향이 없다. */
  DS.secretaryFx = function (sec) {
    var fx = (sec && sec.fx) || {};
    return { rest: fx.rest || 0 };
  };
  /* 특기 → 경기·전력 수치 (없는 특기는 undefined → 0) */
  DS.managerFx = function (mgr) {
    var fx = {}, i, t;
    if (!mgr || !mgr.traits) { return fx; }
    for (i = 0; i < mgr.traits.length; i++) {
      t = mgr.traits[i];
      fx[t.k] = (fx[t.k] || 0) + t.v;
    }
    return fx;
  };
  /* 감독 고유 전술 → 포메이션 지표 보정 (압박/라인/폭/템포) */
  DS.managerTune = function (fx) {
    fx = fx || {};
    return {
      press: (fx.press || 0) * 1.2 - (fx.speed || 0) * 0.2,
      line: (fx.atk || 0) * 0.6 - (fx.def || 0) * 0.8 + (fx.press || 0) * 0.35,
      width: (fx.speed || 0) * 0.5 + (fx.jump || 0) * 0.25,
      tempo: (fx.speed || 0) * 0.9 + (fx.atk || 0) * 0.4
    };
  };
  DS.managerTraitText = function (mgr) {
    var out = [], i, t, d;
    if (!mgr || !mgr.traits) { return ''; }
    for (i = 0; i < mgr.traits.length; i++) {
      t = mgr.traits[i]; d = MANAGER_TRAITS[t.k];
      if (d) { out.push(d.name + ' +' + t.v); }
    }
    return out.join(' · ');
  };

  /* ─────────────────────────  이름 · 얼굴  ───────────────────────── */
  var SURNAME = ['김', '이', '박', '최', '정', '강', '조', '윤', '장', '임', '한', '오', '서', '신', '권', '황', '안', '송', '전', '홍', '유', '고', '문', '양', '손', '배', '백', '허', '남', '심', '노', '하', '곽', '성', '차', '주', '우', '구', '민', '류'];
  var GIVEN = ['도훈', '민재', '서준', '지훈', '태양', '하늘', '승우', '재민', '우빈', '건우', '현우', '정우', '시우', '태윤', '예준', '준서', '민준', '지후', '로운', '이안', '하준', '은우', '도윤', '주원', '수호', '강민', '찬영', '동현', '성민', '규현', '태민', '영호', '상현', '기범', '재혁', '승민', '다온', '한결', '우진', '시현', '진호', '범석', '경수', '동욱', '석현', '태오', '건율', '무영', '재이', '하람'];

  var HAIR_STYLE = ['short', 'buzz', 'long', 'afro', 'slick', 'twoblock', 'curly', 'ponytail', 'mohawk', 'bald'];
  var HAIR_COLOR = ['#1b1b1b', '#2b1d14', '#3d2a19', '#523218', '#6b4423', '#8a6034', '#b8874a', '#d3b98a', '#3b3f47', '#7d3b2a'];
  var SKIN_COLOR = ['#f7d3ae', '#f0c49a', '#e6b285', '#d59a6a', '#bd7f50', '#9c6238'];
  var BROW = ['thick', 'thin', 'angry', 'raised', 'flat'];
  var EYE = ['round', 'sharp', 'sleepy', 'wide', 'happy'];
  var NOSE = ['small', 'wide', 'point', 'flat'];
  var MOUTH = ['smile', 'flat', 'smirk', 'open', 'grit'];
  var BEARD = ['none', 'none', 'none', 'stubble', 'goatee', 'mustache', 'full'];
  var COLLAR = ['v', 'round', 'polo', 'v'];

  DS.NAMES = { surname: SURNAME, given: GIVEN };
  DS.FACE_OPTS = {
    hair: HAIR_STYLE, hairColor: HAIR_COLOR, skin: SKIN_COLOR,
    brow: BROW, eye: EYE, nose: NOSE, mouth: MOUTH, beard: BEARD, collar: COLLAR
  };

  /* ─────────────────────────  개성  ─────────────────────────
     v125 — 개성 8종(승부사·질풍·예술가·투혼·지휘관·냉철·괴짜·성실)에 **실제 경기 효과**를 붙였다.
       fx     : 경기 엔진(js/match.js)·훈련(js/game.js)이 그대로 읽는 계수. 밸런스를 뒤집지 않는 ±3~10%.
                lateAcc/lateXg 80분 이후 슛 정확도·xG · spd 이동 속도 · passErr 패스 오차(음수=감소)
                tackle 태클·경합 · teamPress 팀 압박 · cardCut 경고/퇴장 확률(양수=감소)
                dribble 돌파 · shotAcc 슛 정확도 · train 훈련 성장
       fxText : 선수 상세보기 '특기' 행에 이름 옆으로 붙는 +효과 한 줄(화면 표기 = 실제 값).
     기복·폭군은 지금처럼 손해 쪽 개성으로 남긴다(성장 −6% · 경고 +30%). */
  var TRAITS = [
    { key: 'clutch',   name: '승부사', val: 8, mod: {},        desc: '후반 막판에 눈빛이 달라진다.',
      fx: { lateAcc: 0.05, lateXg: 0.05 }, fxText: '80분 이후 슛 정확도·xG +5%' },
    { key: 'gale',     name: '질풍',   val: 9, mod: { s: 1 },  desc: '발이 유난히 빠르다.',
      fx: { spd: 0.03 }, fxText: '이동 속도 +3%' },
    { key: 'artist',   name: '예술가', val: 8, mod: { t: 1 },  desc: '볼 터치가 섬세하다.',
      fx: { passErr: -0.06 }, fxText: '패스 오차 −6% · 볼 터치 안정' },
    { key: 'spirit',   name: '투혼',   val: 7, mod: { p: 1 },  desc: '몸을 아끼지 않는다.',
      fx: { tackle: 0.04, train: 0.04 }, fxText: '태클·경합 +4% · 훈련 +4%' },
    { key: 'leader',   name: '지휘관', val: 9, mod: { cap: 2 }, desc: '동료를 이끄는 목소리.',
      fx: { teamPress: 0.02 }, fxText: '팀 압박 +2% · 캡틴 +2' },
    { key: 'cool',     name: '냉철',   val: 6, mod: {},        desc: '경고를 거의 받지 않는다.',
      fx: { cardCut: 0.25 }, fxText: '경고·퇴장 확률 −25%' },
    { key: 'odd',      name: '괴짜',   val: 7, mod: { t: 1 },  desc: '예측할 수 없는 플레이.',
      fx: { dribble: 0.04, shotAcc: 0.04 }, fxText: '드리블 돌파·변칙 슛 +4%' },
    { key: 'diligent', name: '성실',   val: 5, mod: {},        desc: '훈련 효과가 크다.',
      fx: { train: 0.10 }, fxText: '훈련 성장 +10%' },
    { key: 'streaky',  name: '기복',   val: 4, mod: {},        desc: '체력에 따라 기복이 있다.',
      fx: { train: -0.06 }, fxText: '훈련 성장 −6% · 체력 기복' },
    { key: 'brute',    name: '폭군',   val: 6, mod: { p: 1 },  desc: '힘은 세지만 경고가 잦다.',
      fx: { cardCut: -0.30 }, fxText: '힘 +1 · 경고·퇴장 +30%' }
  ];
  DS.TRAITS = TRAITS;
  function traitOf(key) {
    var i;
    for (i = 0; i < TRAITS.length; i++) { if (TRAITS[i].key === key) { return TRAITS[i]; } }
    return TRAITS[0];
  }
  DS.traitOf = traitOf;
  /* v125 — 개성 효과 조회: 경기 엔진이 선수마다 한 번씩 읽는다(없으면 {}) */
  DS.traitFxOf = function (p) {
    var tr = (p && p.trait) ? traitOf(p.trait) : null;
    return (tr && tr.fx) ? tr.fx : {};
  };
  /* v125 — 상세보기 '특기' 행에 붙는 +효과 한 줄 */
  DS.traitFxText = function (key) {
    var tr = traitOf(key);
    return (tr && tr.fxText) ? tr.fxText : '';
  };

  /* ─────────────────────────  리그 팀  ───────────────────────── */
  /* ── v22 — 1부 / 2부 리그 (각 20팀 · 총 40팀 체제) ──
     1부: 전력 72~92 / 2부: 전력 56~72. 우리 구단(기본값 꼬마일레븐 FC)은 2부에서 출발한다.
     division 필드로 소속을 들고 다니고, 시즌 종료 승격·강등은 game.js가 이 값을 옮긴다. */
  var TEAMS = [
    /* ── 1부 리그 (20팀) ── */
    { id: 'byeoksan', name: '벽산 유나이티드', short: '벽산', division: 1, kit: { shirt: '#2f5fa8', shorts: '#f0e6cc', trim: '#a8c4f0' }, emblem: 'bolt', strength: 69 },
    { id: 'dokdo',    name: '독도 웨일즈',    short: '독도', division: 1, kit: { shirt: '#41368a', shorts: '#221e3d', trim: '#cfd0f5' }, emblem: 'wave', strength: 76 },
    { id: 'cheolma',  name: '철마 SC',        short: '철마', division: 1, kit: { shirt: '#a82020', shorts: '#f2e8d2', trim: '#f0a8a8' }, emblem: 'claw', strength: 74 },
    { id: 'jeonju',   name: '전주 청솔',      short: '전주', division: 1, kit: { shirt: '#2f7a55', shorts: '#1b2a20', trim: '#c9f0cf' }, emblem: 'moon', strength: 70 },
    { id: 'ulsan',    name: '울산 강철',      short: '울산', division: 1, kit: { shirt: '#34427e', shorts: '#1a1f30', trim: '#c8d0ff' }, emblem: 'bolt', strength: 77 },
    { id: 'suwon',    name: '수원 성곽',      short: '수원', division: 1, kit: { shirt: '#8a2f3f', shorts: '#f2e8d2', trim: '#ffc8cf' }, emblem: 'crown', strength: 75 },
    { id: 'incheon',  name: '인천 항로',      short: '인천', division: 1, kit: { shirt: '#1f6f9e', shorts: '#0e1e28', trim: '#a8e2ff' }, emblem: 'wave', strength: 69 },
    { id: 'jeju',     name: '제주 바람',      short: '제주', division: 1, kit: { shirt: '#3b8a3f', shorts: '#f2e8d2', trim: '#cff5c0' }, emblem: 'star', strength: 78 },
    { id: 'busan',    name: '부산 갈매기',    short: '부산', division: 1, kit: { shirt: '#2a5f9e', shorts: '#f2e8d2', trim: '#ffe9a8' }, emblem: 'wave', strength: 79 },
    { id: 'hanseong', name: '한성 레전드',    short: '한성', division: 1, kit: { shirt: '#1f2430', shorts: '#c8a83a', trim: '#ffd34d' }, emblem: 'crown', strength: 92 },
    { id: 'hwangto',  name: '황토 유나이티드', short: '황토', division: 1, kit: { shirt: '#7a4b2a', shorts: '#f2e8d2', trim: '#e8c9a0' }, emblem: 'claw', strength: 80 },
    { id: 'sejong',   name: '세종 하모니',    short: '세종', division: 1, kit: { shirt: '#2a4f8a', shorts: '#f0e6cc', trim: '#b8d0ff' }, emblem: 'crown', strength: 74 },
    { id: 'gwangju',  name: '광주 빛고을',    short: '광주', division: 1, kit: { shirt: '#d08a1e', shorts: '#1b2a20', trim: '#ffe3a8' }, emblem: 'flame', strength: 70 },
    { id: 'namhae',   name: '남해 청람',      short: '남해', division: 1, kit: { shirt: '#1f7a7a', shorts: '#f2e8d2', trim: '#a8f0e8' }, emblem: 'wave', strength: 76 },
    { id: 'yangyang', name: '양양 서핑',      short: '양양', division: 1, kit: { shirt: '#0f6f9e', shorts: '#12222c', trim: '#b0e8ff' }, emblem: 'wave', strength: 75 },
    { id: 'chungju',  name: '충주 호수',      short: '충주', division: 1, kit: { shirt: '#3a5fbf', shorts: '#f2e8d2', trim: '#c8d8ff' }, emblem: 'moon', strength: 77 },
    { id: 'andong',   name: '안동 하회',      short: '안동', division: 1, kit: { shirt: '#8a2f2f', shorts: '#241414', trim: '#ffc0b0' }, emblem: 'moon', strength: 81 },
    { id: 'pohang',   name: '포항 제철',      short: '포항', division: 1, kit: { shirt: '#b8461e', shorts: '#1a1512', trim: '#ffd0a0' }, emblem: 'bolt', strength: 83 },
    { id: 'changwon', name: '창원 기계',      short: '창원', division: 1, kit: { shirt: '#4a4f7a', shorts: '#1a1c2c', trim: '#c8ccf0' }, emblem: 'ball', strength: 78 },
    { id: 'ilsan',    name: '일산 호수',      short: '일산', division: 1, kit: { shirt: '#2f8f62', shorts: '#12241c', trim: '#b6f0cf' }, emblem: 'star', strength: 84 },
    /* ── 2부 리그 (19팀 · 우리 구단 'me'를 더해 20팀 = 38라운드) ── */
    { id: 'hangang',  name: '한강 FC',        short: '한강', division: 2, kit: { shirt: '#2a7a45', shorts: '#20301f', trim: '#c8ecc0' }, emblem: 'wave', strength: 65 },
    { id: 'cheongchun', name: '청춘 FC',      short: '청춘', division: 2, kit: { shirt: '#c85a1e', shorts: '#2b2622', trim: '#ffd8a8' }, emblem: 'flame', strength: 65 },
    { id: 'byeolbit', name: '별빛 레인저스',  short: '별빛', division: 2, kit: { shirt: '#6a34c0', shorts: '#241634', trim: '#dcc8f8' }, emblem: 'star', strength: 66 },
    { id: 'baekho',   name: '백호 유나이티드', short: '백호', division: 2, kit: { shirt: '#1b7f88', shorts: '#f2e8d2', trim: '#b0eef2' }, emblem: 'moon', strength: 65 },
    { id: 'seorak',   name: '설악 FC',        short: '설악', division: 2, kit: { shirt: '#2c6fa8', shorts: '#14202c', trim: '#bfe0ff' }, emblem: 'claw', strength: 66 },
    { id: 'haeundae', name: '해운대 웨이브',  short: '해운대', division: 2, kit: { shirt: '#197f8c', shorts: '#f2e8d2', trim: '#b6f0f4' }, emblem: 'wave', strength: 64 },
    { id: 'mudeung',  name: '무등 산악',      short: '무등', division: 2, kit: { shirt: '#b8461e', shorts: '#241a14', trim: '#ffcf9e' }, emblem: 'flame', strength: 65 },
    { id: 'daegu',    name: '대구 열매',      short: '대구', division: 2, kit: { shirt: '#c07a12', shorts: '#241a10', trim: '#ffe0a8' }, emblem: 'ball', strength: 66 },
    { id: 'taebaek',  name: '태백 정상',      short: '태백', division: 2, kit: { shirt: '#5c6b3a', shorts: '#1d2418', trim: '#e6f0bc' }, emblem: 'claw', strength: 66 },
    { id: 'gimpo',    name: '김포 바람개비',  short: '김포', division: 2, kit: { shirt: '#c8a83a', shorts: '#1d2418', trim: '#fff0b8' }, emblem: 'star', strength: 63 },
    { id: 'paju',     name: '파주 헤이리',    short: '파주', division: 2, kit: { shirt: '#7a5cc0', shorts: '#1e1830', trim: '#d8c8ff' }, emblem: 'ball', strength: 61 },
    { id: 'wonju',    name: '원주 치악',      short: '원주', division: 2, kit: { shirt: '#2f6f4a', shorts: '#f2e8d2', trim: '#b8e8c8' }, emblem: 'claw', strength: 64 },
    { id: 'gunsan',   name: '군산 항구',      short: '군산', division: 2, kit: { shirt: '#1f5f8a', shorts: '#0e1e28', trim: '#a8d8f0' }, emblem: 'wave', strength: 60 },
    { id: 'mokpo',    name: '목포 갯바람',    short: '목포', division: 2, kit: { shirt: '#3f8a7a', shorts: '#12241f', trim: '#aef0e0' }, emblem: 'wave', strength: 58 },
    { id: 'jecheon',  name: '제천 한방',      short: '제천', division: 2, kit: { shirt: '#8a6a2f', shorts: '#241c10', trim: '#f0dca8' }, emblem: 'moon', strength: 62 },
    { id: 'sokcho',   name: '속초 설악',      short: '속초', division: 2, kit: { shirt: '#2c5f8a', shorts: '#f2e8d2', trim: '#c0e0ff' }, emblem: 'claw', strength: 66 },
    { id: 'boryeong', name: '보령 머드',      short: '보령', division: 2, kit: { shirt: '#5c4a3a', shorts: '#1d1814', trim: '#d8c0a0' }, emblem: 'ball', strength: 59 },
    { id: 'tongyeong', name: '통영 한산',     short: '통영', division: 2, kit: { shirt: '#2f7a8a', shorts: '#10202a', trim: '#b0e8f0' }, emblem: 'crown', strength: 65 },
    { id: 'sancheon', name: '산청 지리산',    short: '산청', division: 2, kit: { shirt: '#4a7a2f', shorts: '#f2e8d2', trim: '#d0f0a0' }, emblem: 'moon', strength: 57 }
  ];
  DS.TEAMS = TEAMS;
  /* 소속 리그별 팀 목록 (우리 구단 'me'는 game.js 상태가 들고 있다) */
  DS.teamsOf = function (division) {
    var out = [], i;
    for (i = 0; i < TEAMS.length; i++) { if ((TEAMS[i].division || 1) === division) { out.push(TEAMS[i]); } }
    return out;
  };

  var EMBLEMS = [
    { id: 'flame', name: '불꽃' }, { id: 'star', name: '별' },
    { id: 'bolt', name: '번개' }, { id: 'crown', name: '왕관' },
    { id: 'ball', name: '축구공' }, { id: 'wave', name: '파도' },
    { id: 'claw', name: '발톱' }, { id: 'moon', name: '달' }
  ];
  DS.EMBLEMS = EMBLEMS;

  var KIT_COLORS = ['#c8432f', '#2f5fa8', '#2a7a45', '#d08a1e', '#6a34c0', '#1b7f88', '#c03a76', '#2b2b2b', '#f0e6cc', '#7aa832'];
  DS.KIT_COLORS = KIT_COLORS;
  /* v94 — 구단주 응원 팩(상점 1회 상품) 전용 색·엠블럼.
     사면 창단식·클럽>구단 꾸미기에 함께 열린다(없으면 기본 목록 그대로 — 기존 화면 영향 0). */
  var KIT_COLORS_OWNER = ['#d4af37', '#0e5a49'];
  DS.KIT_COLORS_OWNER = KIT_COLORS_OWNER;
  DS.kitColorsFor = function (owner) { return owner ? KIT_COLORS.concat(KIT_COLORS_OWNER) : KIT_COLORS.slice(); };
  var EMBLEMS_OWNER = [{ id: 'laurel', name: '월계관' }];
  DS.EMBLEMS_OWNER = EMBLEMS_OWNER;
  DS.emblemsFor = function (owner) { return owner ? EMBLEMS.concat(EMBLEMS_OWNER) : EMBLEMS.slice(); };

  /* ─────────────────────────  선수 생성  ───────────────────────── */
  var USED = {};

  function randName() {
    var n = '', guard = 0;
    /* v108 — 시작 국가(DS.Country.use)가 바꿔 둔 이름 풀을 매번 읽는다(한국은 기존과 동일) */
    var SR = (DS.NAMES && DS.NAMES.surname && DS.NAMES.surname.length) ? DS.NAMES.surname : SURNAME;
    var GV = (DS.NAMES && DS.NAMES.given && DS.NAMES.given.length) ? DS.NAMES.given : GIVEN;
    /* v116 — 한국 판정은 '배열 참조가 같다'(SR === SURNAME) 였는데, v108 의 국가 복귀
       (DS.Country.use('KR'))가 DS.NAMES 를 **복사본**으로 갈아 끼우는 바람에 한국인데도
       참조가 달라져 '이름 + 공백 + 성'('태양 윤')으로 만들어졌다. 그 4글자는 shortName 이
       첫 글자를 잘라 '양 윤'처럼 보였다(호진님 스크린샷의 '석 임·빈 윤·현 차').
       → 참조가 아니라 '내용'으로 한국 풀인지 본다(성 40자 풀이 그대로면 한국). */
    var kr = (SR === SURNAME) || (SR.length === SURNAME.length && SR[0] === SURNAME[0] && SR[SR.length - 1] === SURNAME[SURNAME.length - 1]);
    do {
      var sn = pick(SR), gn = pick(GV), g2 = 0;
      /* v140b — 성과 이름 첫 글자가 겸치면('하하늘'·'이이안'·'정정우'·'서서준') 더듬는 이름이 된다.
         같은 글자로 시작하는 이름은 다시 뽑는다(한국 풀에서만 — 외국 이름은 '이름 성' 순서라 해당 없음). */
      while (kr && gn.charAt(0) === sn && g2++ < 40) { gn = pick(GV); }
      n = kr ? (sn + gn) : (gn + ' ' + sn);
      guard++;
    } while (USED[n] && guard < 80);
    USED[n] = true;
    return n;
  }

  var ID_SEQ = 1;
  function newId() { return 'p' + (Date.now() % 1000000) + '_' + (ID_SEQ++); }

  /* v15 — 스카우트 확률 피라미드 (수석QA 개편안): 위 등급일수록 급격히 좁아지는 상용 모델 */
  var SCOUT_RATES = {
    normal: { dong: 0.75, eun: 0.22, geum: 0.03, legend: 0.00 },
    special: { eun: 0.79, geum: 0.20, legend: 0.01 }
  };
  DS.SCOUT_RATES = SCOUT_RATES;
  function scoutRateText(kind) {
    var t = SCOUT_RATES[kind] || SCOUT_RATES.normal;
    var keys = kind === 'normal' ? ['dong', 'eun', 'geum', 'legend'] : ['eun', 'geum', 'legend'];
    var icon = { dong: '🥉', eun: '🥈', geum: '🥇', legend: '👑' };
    var out = [], i;
    for (i = 0; i < keys.length; i++) {
      out.push(icon[keys[i]] + ' ' + RARITY[keys[i]].name + ' ' + (Math.round((t[keys[i]] || 0) * 1000) / 10) + '%');
    }
    return out.join(' · ');
  }
  DS.scoutRateText = scoutRateText;

  function pickRarity(kind) {
    if (kind === 'normal' || kind === 'special') {
      var t = SCOUT_RATES[kind];
      var keys = kind === 'normal' ? ['dong', 'eun', 'geum', 'legend'] : ['eun', 'geum', 'legend'];
      var r = Math.random(), acc = 0, i;
      for (i = 0; i < keys.length; i++) {
        acc += (t[keys[i]] || 0);
        if (r < acc) { return keys[i]; }
      }
      return kind === 'normal' ? 'dong' : 'eun';
    }
    var total = 0, k;
    for (k = 0; k < RARITY_ORDER.length; k++) { total += (5 - k) * 10; }
    var x = Math.random() * total;
    for (k = 0; k < RARITY_ORDER.length; k++) {
      x -= (5 - k) * 10;
      if (x <= 0) { return RARITY_ORDER[k]; }
    }
    return 'dong';
  }

  /* v53 — 적성도 세분화. 주 포지션(9)과 옆자리 사이를 확실히 벌린다.
       주 포지션 8~9 · 인접(APT_NEAR: ST↔CF, CB↔LB/RB·DM, CM↔DM/AM …) 6~8
       같은 줄 다른 자리(예: LWF↔RWF, CB↔LWB) 4~6 · 먼 자리 1~3 · GK↔필드 1~2.
     경기 엔진(js/match.js)은 이 값을 그대로 4단계 페널티로 읽는다(DS.aptPenalty). */
  function makeAptitude(pos, foot) {
    var apt = {};
    var i, code, base, gp = posGroup(pos);
    for (i = 0; i < APT_LIST.length; i++) {
      code = APT_LIST[i];
      if (code === pos) { apt[code] = clamp(Math.max(7, irange(8, 9) + footAdjust(foot, code)), 1, 9); continue; }
      if (gp === 'GK' && code !== 'GK') { base = irange(1, 2); }
      else if (code === 'GK' && gp !== 'GK') { base = irange(1, 2); }
      else if (APT_NEAR[pos] && APT_NEAR[pos].indexOf(code) >= 0) { base = irange(6, 8); }
      else if (posGroup(code) === gp) { base = irange(4, 6); }
      else { base = irange(1, 3); }
      apt[code] = clamp(Math.min(8, base + footAdjust(foot, code)), 1, 8);
    }
    enforceFootOrder(apt, foot, null, pos);
    return apt;
  }
  /* ═════════════ v84 — 올라운더(멀티 포지션) 선수 ═════════════
     호진님 지시: "5개 포지션에서 적성 8~9인 올라운더를 만들자."
     적성 8 이상은 DS.aptPenalty 기준 tier 1 = **페널티 0** 이므로, 5개 자리에서
     마이너스 없이 뛴다. 좌우 측면을 함께 8~9로 주려면 주발 규칙(enforceFootOrder)이
     반대쪽을 2점 깎으므로, 올라운더는 **양발**로 만들어 5개 적성을 그대로 지킨다. */
  DS.ALLROUND_SETS = [
    { key: 'def', name: '수비 올라운더', main: 'CB', set: ['CB', 'LB', 'RB', 'DM', 'LWB'] },
    { key: 'defR', name: '수비 올라운더', main: 'CB', set: ['CB', 'LB', 'RB', 'DM', 'RWB'] },
    { key: 'mid', name: '중원 올라운더', main: 'CM', set: ['CM', 'DM', 'AM', 'LWB', 'RWB'] },
    { key: 'mid2', name: '중원 올라운더', main: 'CM', set: ['CM', 'DM', 'AM', 'LB', 'RB'] },
    { key: 'atk', name: '공격 올라운더', main: 'ST', set: ['ST', 'CF', 'LWF', 'RWF', 'AM'] }
  ];
  DS.allRounderSet = function (pos) {
    var i, g = posGroup(pos || 'CM');
    for (i = 0; i < DS.ALLROUND_SETS.length; i++) {
      if (DS.ALLROUND_SETS[i].main === pos) { return DS.ALLROUND_SETS[i]; }
    }
    for (i = 0; i < DS.ALLROUND_SETS.length; i++) {
      if (DS.ALLROUND_SETS[i].set.indexOf(pos) >= 0) { return DS.ALLROUND_SETS[i]; }
    }
    if (g === 'GK') { return DS.ALLROUND_SETS[0]; }
    if (g === 'DF') { return Math.random() < 0.5 ? DS.ALLROUND_SETS[0] : DS.ALLROUND_SETS[1]; }
    if (g === 'FW') { return DS.ALLROUND_SETS[4]; }
    return Math.random() < 0.5 ? DS.ALLROUND_SETS[2] : DS.ALLROUND_SETS[3];
  };
  /* 이미 만들어진 선수를 올라운더로 — 주 포지션 9 + 세트 4곳 8~9 (양발) */
  DS.applyAllRounder = function (p, setKey) {
    if (!p) { return p; }
    var set = null, i;
    if (setKey) {
      for (i = 0; i < DS.ALLROUND_SETS.length; i++) { if (DS.ALLROUND_SETS[i].key === setKey) { set = DS.ALLROUND_SETS[i]; } }
    }
    if (!set) { set = DS.allRounderSet(p.pos); }
    if (!p.apt) { p.apt = makeAptitude(p.pos, p.foot); }
    p.allRounder = true;
    p.utility = true;
    p.aptSet = set.key;
    p.foot = '양발';                       /* 좌우 8~9를 함께 지키려면 양발 */
    var own = (set.set.indexOf(p.pos) >= 0) ? p.pos : set.main;
    p.pos = own;
    for (i = 0; i < APT_LIST.length; i++) {
      var code = APT_LIST[i];
      if (code === own) { p.apt[code] = 9; }
      else if (set.set.indexOf(code) >= 0) { p.apt[code] = 8 + (Math.random() < 0.45 ? 1 : 0); }
      else if (p.apt[code] == null) { p.apt[code] = 3; }
    }
    for (i = 0; i < APT_LIST.length; i++) {
      var c2 = APT_LIST[i];
      if (p.apt[c2] == null) { p.apt[c2] = 3; }
      p.apt[c2] = clamp(p.apt[c2], 1, 9);
    }
    p.playType = playTypeFor(p);
    p.stats = statSheet(p);
    p.aptV = 54;                          /* ensureAptitude 가 적성표를 다시 만들지 않게 */
    return p;
  };
  /* 올라운더 선수 생성 — pos 그룹에 맞는 세트 */
  DS.makeAllRounder = function (opts) {
    opts = opts || {};
    var set = opts.setKey ? null : DS.allRounderSet(opts.pos || pick(['CB', 'CM', 'ST']));
    var key = opts.setKey || set.key;
    var main = opts.pos;
    if (opts.setKey) {
      for (var i = 0; i < DS.ALLROUND_SETS.length; i++) {
        if (DS.ALLROUND_SETS[i].key === key) {
          main = opts.pos && DS.ALLROUND_SETS[i].set.indexOf(opts.pos) >= 0 ? opts.pos : DS.ALLROUND_SETS[i].main;
        }
      }
    }
    var o = {}, k;
    for (k in opts) { if (opts.hasOwnProperty(k)) { o[k] = opts[k]; } }
    o.pos = main || 'CM'; o.foot = '양발'; o.allRounder = false;
    var p = makePlayer(o);
    return DS.applyAllRounder(p, key);
  };
  /* 옛 세이브의 적성표를 v54 기준으로 다시 잡는다(한 번만). 포지션 변경으로 바꾼 포지션은 9 유지. */
  DS.ensureAptitude = function (p) {
    if (!p || p.aptV === 54) { return p; }
    var foot = DS.ensureFoot(p);
    var log = Array.isArray(p.posLog) ? p.posLog : [];
    p.apt = makeAptitude(p.pos, foot);
    if (log.length) {
      p.apt[p.pos] = 9;
      var i, from;
      for (i = 0; i < log.length; i++) {
        from = log[i] && log[i].from;
        if (from && from !== p.pos) { p.apt[from] = Math.max(p.apt[from] || 1, 7); }
      }
      DS.enforceFootOrder(p.apt, foot, p.pos);
    }
    p.aptV = 54;
    /* v84 — 올라운더는 적성표를 새로 만들면 5자리 8~9가 사라진다. 다시 얹는다. */
    if (p.allRounder) { DS.applyAllRounder(p, p.aptSet || null); }
    p.playType = playTypeFor(p);
    return p;
  };

  /* ─────────────────────────  v53 — 자리 적성 페널티 (4단계)  ─────────────────────────
     주 포지션(같은 자리)은 페널티 0, 옆자리·먼 자리로 갈수록 실수가 커진다.
       tier 0 주 포지션(9~10)  : 기준
       tier 1 적성 우수(8)     : 패널티 없음(v79 — 가이드와 일치)
       tier 2 인접 자리(7)     : 패스 오차 ×1.28 · 슈팅 정확 -4%p · 볼 흘림 소폭
       tier 3 비적성(4~6)      : 패스 오차 ×1.70~2.05 · 슈팅 정확 -12~18%p · 턴오버 크게
       tier 4 완전 딴 자리(1~3)·GK↔필드 : 패스 오차 ×2.40~2.80 · 슈팅 정확 -20~26%p · 치명적
     값은 적성 1점 단위로 선형 보간한다(적성 4~6은 1점마다 다르게 느껴지도록). */
  function lerp(a, b, t) { return a + (b - a) * clamp(t, 0, 1); }
  DS.APT_TIER_NAME = ['주 포지션', '적성 우수', '인접 자리', '비적성 자리', '완전 다른 자리'];
  DS.aptPenalty = function (p, slotPos) {
    var apt = (p && p.apt && typeof p.apt[slotPos] === 'number') ? p.apt[slotPos] : 5;
    var own = (p && p.pos) || slotPos;
    var same = own === slotPos;
    var gkMix = (slotPos === 'GK') !== (own === 'GK');
    var out = { apt: apt, own: own, slot: slotPos, same: same, gkMix: gkMix, tier: 0,
      label: '주 포지션', err: 1, acc: 0, spill: 0, def: 1, xg: 1, saveMiss: 0 };
    if (same && !gkMix) { return out; }
    if (gkMix) {
      out.tier = 4; out.label = '골키퍼↔필드';
      out.err = 2.80; out.acc = -0.26; out.spill = 0.24; out.def = 0.72; out.xg = 0.80; out.saveMiss = 0.58;
      return out;
    }
    if (apt >= 8) {
      /* v79 — 호진님 지적: 가이드는 '적성 8~9 → 페널티 0'인데 코드는 9만 우수였다.
         apt 8(LB→LWB · RB→RWB 같은 바로 옆 자리)은 페널티 0 으로 맞춘다. */
      out.tier = 1; out.label = '적성 우수';
      out.err = 1; out.acc = 0; out.spill = 0; out.def = 1; out.xg = 1; out.saveMiss = 0;
      return out;
    }
    if (apt === 7) {
      out.tier = 2; out.label = '인접 자리';
      out.err = 1.28;
      out.acc = -0.04;
      out.spill = 0.020;
      out.def = 0.96;
      out.xg = 0.980;
      out.saveMiss = 0.05;
      return out;
    }
    if (apt >= 4) {
      var t3 = (apt - 4) / 2;                    /* 0 = 적성 4, 1 = 적성 6 */
      out.tier = 3; out.label = '비적성 자리';
      out.err = lerp(2.05, 1.70, t3);
      out.acc = lerp(-0.18, -0.12, t3);
      out.spill = lerp(0.115, 0.060, t3);
      out.def = lerp(0.84, 0.91, t3);
      out.xg = lerp(0.885, 0.935, t3);
      out.saveMiss = lerp(0.34, 0.24, t3);
      return out;
    }
    var t4 = clamp((apt - 1) / 2, 0, 1);         /* 0 = 적성 1, 1 = 적성 3 */
    out.tier = 4; out.label = '완전 다른 자리';
    out.err = lerp(2.80, 2.40, t4);
    out.acc = lerp(-0.26, -0.20, t4);
    out.spill = lerp(0.220, 0.150, t4);
    out.def = lerp(0.72, 0.80, t4);
    out.xg = lerp(0.800, 0.870, t4);
    out.saveMiss = lerp(0.58, 0.45, t4);
    return out;
  };

  /* 일러스트(1~32)별 헤어 · 피부 · 유니폼 특징 — SD 스프라이트와 매칭 */
  var PIC_META = [
    null,
    { hair: 'spiky',    color: '#6b4423', skin: '#f3cba4' },
    { hair: 'spiky',    color: '#23262e', skin: '#f2c9a2' },
    { hair: 'undercut', color: '#e6cf8a', skin: '#f6d5ae' },
    { hair: 'ponytail', color: '#c4435c', skin: '#f6d2ad' },
    { hair: 'wavy',     color: '#7a4a24', skin: '#f0c49a' },
    { hair: 'mohawk',   color: '#1e2027', skin: '#eec49c' },
    { hair: 'swoop',    color: '#e3c169', skin: '#f7d7b2' },
    { hair: 'spiky',    color: '#24301f', skin: '#c9905f' },
    { hair: 'spiky',    color: '#9ec9e0', skin: '#f7d5b0' },
    { hair: 'spiky',    color: '#4a2a18', skin: '#eabf94' },
    { hair: 'silver',   color: '#cfd3d6', skin: '#f4d3ae' },
    { hair: 'ponytail', color: '#d9b06a', skin: '#f3cba2' },
    { hair: 'ponytail', color: '#5a3620', skin: '#f0c49a' },
    { hair: 'spiky',    color: '#e6e0e6', skin: '#f6d4ae' },
    { hair: 'buzz',     color: '#6a4526', skin: '#eec49c' },
    { hair: 'spiky',    color: '#2b3a63', skin: '#f1c8a0' },
    { hair: 'silver',   color: '#d5d8dc', skin: '#f5d4ae' },
    { hair: 'spiky',    color: '#2aa2a0', skin: '#f2c9a2' },
    { hair: 'spiky',    color: '#e8722a', skin: '#f0c096' },
    { hair: 'buzz',     color: '#22252b', skin: '#e8bd93' },
    { hair: 'swoop',    color: '#e2c375', skin: '#f7d7b2' },
    { hair: 'afro',     color: '#241f1c', skin: '#9c6238' },
    { hair: 'undercut', color: '#1d1f26', skin: '#eec49c' },
    { hair: 'braids',   color: '#d9b471', skin: '#f5d3ac' },
    { hair: 'spiky',    color: '#26334e', skin: '#f1c8a0' },
    { hair: 'spiky',    color: '#c2477a', skin: '#f6d2ad' },
    { hair: 'spiky',    color: '#6a4f9e', skin: '#f4d0aa' },
    { hair: 'spiky',    color: '#23262b', skin: '#eec49c' },
    { hair: 'wavy',     color: '#ded3b4', skin: '#f7d7b2' },
    { hair: 'spiky',    color: '#2f6bad', skin: '#f2c9a2' },
    { hair: 'spiky',    color: '#e0c377', skin: '#f5d3ac' },
    { hair: 'ponytail', color: '#cfd2d6', skin: '#f6d4ae' },
    { hair: 'spiky',    color: '#6b4423', skin: '#f3cba4' },
    { hair: 'buzz',     color: '#1e2028', skin: '#f2c9a2' },
    { hair: 'spiky',    color: '#e3c169', skin: '#f7d7b2' },
    { hair: 'ponytail', color: '#d5d8dc', skin: '#f6d4ae' }
  ];
  /* v100b — p501~p700 신규 200종. p681~p700 = GK 20종(골키퍼 장갑·패딩 유니폼) · p501~p680 = 필드 180종.
     v21 합계와 더해 count 700 · gk = 6·15·20 · 294~330 · 331~350 · 681~700 = 80종 / field = 620종
     (assets/portraits/pools.json 과 같다) */
  var PIC_MAX = 700;
  DS.PIC_COUNT = PIC_MAX;
  DS.PIC_LEGACY = 330;
  /* p37~p330: 일러스트 시트에서 슬라이스된 나머지 선수 — 번호 기반으로 헤어·피부를 고정 배정 */
  (function () {
    var HAIRS = [
      { hair: 'spiky',    color: '#23262e' }, { hair: 'undercut', color: '#6b4423' },
      { hair: 'swoop',    color: '#e3c169' }, { hair: 'buzz',     color: '#1e2028' },
      { hair: 'wavy',     color: '#5a3620' }, { hair: 'ponytail', color: '#d9b06a' },
      { hair: 'afro',     color: '#241f1c' }, { hair: 'silver',   color: '#cfd3d6' },
      { hair: 'mohawk',   color: '#2b3a63' }, { hair: 'braids',   color: '#8a6034' }
    ];
    var SKINS = ['#f7d3ae', '#f2c9a2', '#eec49c', '#e8bd93', '#d59a6a', '#9c6238'];
    var n, a, b, c;
    for (n = 37; n <= DS.PIC_COUNT; n++) {
      a = HAIRS[(n * 7 + 3) % HAIRS.length];
      b = SKINS[(n * 11 + 5) % SKINS.length];
      c = HAIRS[(n * 5 + 9) % HAIRS.length];
      PIC_META[n] = { hair: a.hair, color: (n % 4 === 0 ? c.color : a.color), skin: b };
    }
  })();
  DS.PIC_META = PIC_META;
  /* 골키퍼 장갑을 낀 일러스트는 GK 전용 — 필드 선수와 절대 섞이지 않는다.
     assets/portraits/pools.json (count 700 · gk 80종) 과 100% 일치해야 한다. */
  var GK_PORTRAITS = [6, 15, 20];
  var FIELD_PORTRAITS = [];
  (function () {
    var n;
    for (n = 294; n <= DS.PIC_LEGACY; n++) { GK_PORTRAITS.push(n); }
    for (n = 331; n <= 350; n++) { GK_PORTRAITS.push(n); }
    for (n = 681; n <= 700; n++) { GK_PORTRAITS.push(n); }   /* v100b — p681~p700 GK 20종 */
    for (n = 1; n <= DS.PIC_COUNT; n++) {
      if (GK_PORTRAITS.indexOf(n) < 0) { FIELD_PORTRAITS.push(n); }
    }
  })();
  DS.GK_PORTRAITS = GK_PORTRAITS;
  DS.FIELD_PORTRAITS = FIELD_PORTRAITS;
  DS.picPoolFor = function (pos) { return pos === 'GK' ? GK_PORTRAITS : FIELD_PORTRAITS; };
  DS.picAllowed = function (pos, pic) { return DS.picPoolFor(pos).indexOf(pic) >= 0; };
  function pickPicFor(pos) {
    return pick(DS.picPoolFor(pos));
  }
  function pickPic() {
    var t = irange(1, DS.PIC_COUNT);
    return t;
  }
  /* 16명 스쿼드 · 영입 후보가 같은 얼굴을 쓰지 않도록 pic을 고유 배정 (GK/필드 풀 분리) */
  DS.assignUniquePics = function (list) {
    if (!list) { return list; }
    var used = {}, i, n, fi = 0, p, pic, pool, free;
    for (i = 0; i < list.length; i++) {
      p = list[i];
      if (!p) { continue; }
      pic = p.pic;
      if (typeof pic === 'number' && DS.picAllowed(p.pos, pic) && !used[pic]) { used[pic] = 1; }
      else { p.pic = 0; }
    }
    for (i = 0; i < list.length; i++) {
      p = list[i];
      if (!p || p.pic) { continue; }
      pool = DS.picPoolFor(p.pos);
      free = [];
      for (n = 0; n < pool.length; n++) { if (!used[pool[n]]) { free.push(pool[n]); } }
      if (!free.length) { free = pool.slice(); }
      free = shuffle(free);
      p.pic = free[0];
      used[p.pic] = 1;
      fi++;
    }
    void fi;
    return list;
  };
  /* v100b — 리그 전체(우리 1·2군 + 유소년 + 이적시장 + 상대 구단) 얼굴 중복 방지.
     used 는 { pic: 1 } 형태의 '이미 쓰는 얼굴' 집합이다. 호출자(game.js)가 상태 전체에서 모아 넘긴다.
     기존 assignUniquePics 는 넘긴 목록 안에서만 봤기 때문에, 우리 선수와 상대 구단 선수,
     이적시장 매물끼리 같은 얼굴이 뜨는 일이 있었다. 이 함수는 목록 안 + used 양쪽을 모두 피한다.
     opts.force = true 면 기존 pic 도 새로 뽑는다(중복 정리용). */
  DS.assignGlobalUniquePics = function (list, used, opts) {
    if (!list) { return list; }
    used = used || {};
    var i, p, n, pool, free, pic, force = !!(opts && opts.force);
    for (i = 0; i < list.length; i++) {
      p = list[i];
      if (!p) { continue; }
      pic = p.pic;
      if (!force && typeof pic === 'number' && DS.picAllowed(p.pos, pic) && !used[pic]) { used[pic] = 1; }
      else { p.pic = 0; }
    }
    for (i = 0; i < list.length; i++) {
      p = list[i];
      if (!p || p.pic) { continue; }
      pool = DS.picPoolFor(p.pos);
      free = [];
      for (n = 0; n < pool.length; n++) { if (!used[pool[n]]) { free.push(pool[n]); } }
      if (!free.length) { free = pool.slice(); }   /* 700종 풀에서 고갈은 없지만, 방어적으로 남긴다 */
      p.pic = free[Math.floor(Math.random() * free.length)];
      used[p.pic] = 1;
    }
    return list;
  };
  /* used 에 없는 pic 을 pos 풀에서 count 개 골라 돌려주고, 고른 pic 을 used 에 등록한다.
     (상대 구단 얼굴 장부를 만들 때 선수 객체 없이 번호만 예약하는 용도) */
  DS.freeFacePicks = function (pos, used, count) {
    used = used || {};
    var pool = DS.picPoolFor(pos), free = [], out = [], n;
    for (n = 0; n < pool.length; n++) { if (!used[pool[n]]) { free.push(pool[n]); } }
    free = shuffle(free);
    for (n = 0; n < free.length && out.length < (count || 0); n++) {
      out.push(free[n]); used[free[n]] = 1;
    }
    return out;
  };
  DS.nextFreePic = function (list, pos) {
    var pool = DS.picPoolFor(pos), used = {}, free = [], i, n;
    for (i = 0; i < (list || []).length; i++) {
      if (list[i] && list[i].pic) { used[list[i].pic] = 1; }
    }
    for (n = 0; n < pool.length; n++) { if (!used[pool[n]]) { free.push(pool[n]); } }
    return free.length ? pick(free) : pick(pool);
  };
  DS.picMeta = function (p) {
    var i = p && p.pic ? p.pic : 1;
    return PIC_META[i] || PIC_META[1];
  };

  function makeTend() {
    return {
      int: irange(3, 9), org: irange(3, 9), emo: irange(3, 9), ind: irange(3, 9)
    };
  }

  var NICK_A = ['주장의', '강철', '번개', '황소', '예술', '초록', '붉은', '조용한', '거침없는', '새벽', '마지막', '투명한'];
  var NICK_B = ['품격', '심장', '발끝', '돌파', '마술사', '사냥꾼', '수호자', '엔진', '승부사', '연금술사', '지휘자', '방패'];

  var STORY = [
    '{club}의 {posname} {name}. 어린 시절 마을 잔디밭에서 혼자 공을 차던 시절의 버릇이 아직 남아 있다. {traitdesc} 경기장에 들어서면 표정이 먼저 바뀌고, 동료들은 그 눈빛을 보고 공을 맡긴다.',
    '지방 리그에서 이름을 알린 {name}. 스카우터의 수첩에 "느리지만 절대 틀리지 않는 선수"라고 적혀 있던 것이 인연이 되어 {club}에 입단했다. {traitdesc} 최근에는 후배들에게 먼저 다가가 말을 거는 모습이 자주 보인다.',
    '{nameJosa} {club}의 자랑인 {nickname}. 훈련이 끝난 뒤에도 골대 앞에 남아 공을 정리하는 성실함으로 유명하다. {traitdesc} 팬들은 그의 등번호가 적힌 유니폼을 입고 관중석 한쪽을 채운다.',
    '한때 방출 통보를 받고 짐을 싸던 {name}. 마지막 연습 경기에서 보여 준 집념이 감독의 마음을 바꿨고, 그날 이후로 그는 매 경기 출전 명단에 이름을 올린다. {traitdesc}',
    '{club} 유스 출신의 {name}. 구단 시설이 낡아 바닥이 젖은 날에도 혼자 남아 슛을 쏘던 소년은 이제 경기장을 지휘하는 선수가 되었다. {traitdesc}',
    '조용한 성격의 {name}. 인터뷰에서는 말수가 적지만, 라커룸에서 가장 먼저 웃음을 만드는 사람도 그다. {traitdesc} 감독은 그를 두고 "팀의 온도"라고 부른다.',
    '이적 시장 마지막 날, 팬들이 지켜보는 가운데 {club} 유니폼을 입은 {name}. 첫 경기에서 보여 준 플레이 하나로 관중석이 그의 이름을 연호했다. {traitdesc}',
    '{name}의 플레이는 계산적이다. 상대의 버릇을 세 번의 공격으로 읽어내고, 네 번째에 결정적인 한 방을 만든다. {traitdesc} 벤치에서도 그의 목소리는 가장 또렷하다.'
  ];

  function storyFor(p, clubName) {
    if (typeof p.storyTpl !== 'number') { p.storyTpl = rnd(STORY.length); }
    var t = STORY[p.storyTpl % STORY.length];
    var tr = traitOf(p.trait);
    var nick = p.nickname || '조용한 주인공';
    return t
      .replace(/\{club\}/g, clubName || '꼬마일레븐 FC')
      .replace(/\{name\}/g, p.name)
      .replace(/\{nameJosa\}/g, josa(p.name, '은/는'))
      .replace(/\{posname\}/g, POS[p.pos].name)
      .replace(/\{nickname\}/g, nick)
      .replace(/\{traitdesc\}/g, '성향은 ' + tr.name + '. ' + tr.desc);
  }

  /* v39 — 유효 능력치: 정수 기본기 + 소수 성장잔량(fs/ft/fp).
     능력치 1점이 OVR 2.5~7.2를 옮기기 때문에, 정수 단위만으로는 성장이 '한 단계씩' 톱니다.
     그래서 훈련·레벨이 주는 성장을 소수로 모아 두고, 1점이 차면 그때 기본기가 오른다. */
  function effStat(p, key) {
    if (!p) { return 1; }
    var f = p['f' + key];
    return clamp((p[key] || 1) + (typeof f === 'number' && isFinite(f) ? f : 0), 1, 10);
  }
  DS.effStat = effStat;
  function statSheet(p) {
    var w = POS[p.pos].w;
    var s0 = effStat(p, 's'), t0 = effStat(p, 't'), p0 = effStat(p, 'p');
    var spd = clamp(Math.round(26 + s0 * 6.4 + t0 * 0.8), 20, 99);
    var atk = clamp(Math.round(24 + t0 * (5.4 + w.t * 2) + p0 * 1.8), 20, 99);
    var def = clamp(Math.round(24 + p0 * (5.2 + w.p * 2) + s0 * 1.4), 20, 99);
    if (p.pos === 'GK') {
      def = clamp(Math.round(30 + p0 * 4.4 + t0 * 2.6), 20, 99);
      atk = clamp(Math.round(16 + t0 * 2.0), 20, 60);
      spd = clamp(Math.round(24 + s0 * 4.0), 20, 80);
    }
    /* v57 — 롤 진화 상승치(atk·def)를 여기서 더한다. p.stats 를 다시 계산해도 유지되고,
       진화할 때마다 새 롤 값으로 **교체**되므로 반복 진화로 누적되지 않는다. */
    var rb = p.roleBonus;
    if (rb) {
      if (rb.atk) { atk = clamp(atk + rb.atk, 20, 99); }
      if (rb.def) { def = clamp(def + rb.def, 20, 99); }
    }
    return { spd: spd, atk: atk, def: def };
  }

  /* v33 — 잠재력 상한. ratingOf는 '표시·전력 산정용 OVR'이라 언제나 pot을 넘지 않고,
     실제 능력치 합산값은 rawRating()으로 따로 본다(성장 캡 판정용). */
  function potOf(p) {
    var v = p && typeof p.pot === 'number' ? p.pot : 100;
    /* v125 — 한계 돌파(각성) 보상 강화: 각성 1단계마다 잠재 상한 +2 (최대 5단계 = +10, 상한 99).
       v124까지는 +1(최대 +5)이라 "각성해도 크게 달라지지 않는다"는 지적을 받았다.
       v140 — 잠재 상한을 99 → 100 으로 열었다(레전드 고정 잠재 100). */
    if (p && typeof p.awaken === 'number' && p.awaken > 0) { v += clamp(p.awaken, 0, 5) * 2; }
    return clamp(v, 20, 100);
  }
  /* v140 — 등급별 잠재력(POT)을 고정값으로 통일한다. 랜덤 구간을 없애 같은 등급이면
     누구나 그 수치까지 자란다(동 69 · 은 79 · 금 89 · 레전드 100).
     생성·스카우트·이적시장·유소년·오픈 레전드가 모두 POT_RANGE 하나를 지나므로
     화면 표시·백과사전·경기 엔진이 자동으로 같은 값을 본다.
     (v39까지는 동 68~78 · 은 75~84 · 금 82~88 · 레전드 88~94 구간 추첨이었다) */
  var POT_FIXED = { dong: 69, eun: 79, geum: 89, legend: 100 };
  DS.POT_FIXED = POT_FIXED;
  var POT_RANGE = { dong: [69, 69], eun: [79, 79], geum: [89, 89], legend: [100, 100] };
  DS.POT_RANGE = POT_RANGE;
  /* v40 — 최고 등급 표기 통일: 화면·문서 어디서든 '레전드' 한 가지로 읽히게 이름 조회를 한 곳으로 모은다.
     (v26c까지 '전설'과 '레전드'가 섞여 있었다 — 등급 라벨은 이제 전부 레전드다) */
  DS.rarityName = function (key) {
    return (RARITY[key] && RARITY[key].name) || RARITY.dong.name;
  };
  function potRangeOf(p) { return (p && POT_RANGE[p.rarity]) || POT_RANGE.dong; }
  function potFloorFor(p) { return potRangeOf(p)[0]; }
  DS.potRangeOf = potRangeOf;
  DS.potFloorFor = potFloorFor;
  /* 새로 잠재를 잡을 때: 등급 구간 안에서, 지금 OVR보다는 낮지 않게
     (상한이 현재 OVR 밑에 걸려 'OVR 75인데 68에서 멈춤' 같은 모순이 생기지 않게) */
  DS.fitPot = function (p, want) {
    if (!p) { return POT_RANGE.dong[0]; }
    var r = potRangeOf(p);
    var base = typeof want === 'number' ? want : (typeof p.pot === 'number' ? p.pot : r[0]);
    var lo = Math.max(r[0], rawRating(p));
    p.pot = clamp(Math.max(lo, Math.min(base, r[1])), 20, 100);
    return p.pot;
  };
  /* 옛 세이브 정리 — 잠재를 등급 고정값으로 맞춘다(v140).
     현 OVR이 고정값보다 높은 선수만 그 OVR을 잠재로 둔다(OVR > POT 모순 방지). */
  DS.normalizePot = function (p) {
    if (!p) { return false; }
    var fix = potFloorFor(p), cur = typeof p.pot === 'number' ? p.pot : null;
    var want = Math.max(fix, rawRating(p));
    if (cur === null) { p.pot = want; return true; }
    if (Math.abs(cur - want) > 0.001) { p.pot = want; return true; }
    return false;
  };
  function rawRating(p) {
    var w = POS[p.pos].w;
    var v = effStat(p, 's') * w.s + effStat(p, 't') * w.t + effStat(p, 'p') * w.p;
    var lv = p.level || 0;
    var raw = 22 + v * 7.2 + lv * 1.1 + (RARITY[p.rarity].stars - 2) * 1.2;
    return clamp(Math.round(raw), 20, 99);
  }
  function ratingOf(p) {
    return Math.min(rawRating(p), potOf(p));
  }

  function starsOf(p) {
    var r = ratingOf(p);
    if (r >= 88) { return 5; }
    if (r >= 78) { return 4; }
    if (r >= 66) { return 3; }
    if (r >= 54) { return 2; }
    return 1;
  }

  function makePlayer(opts) {
    opts = opts || {};
    var pos = opts.pos || pick(['CB', 'CB', 'LB', 'RB', 'LWB', 'RWB', 'DM', 'CM', 'CM', 'AM', 'AM', 'LWF', 'RWF', 'CF', 'ST', 'GK']);
    var rarity = opts.rarity || pickRarity('normal');
    var base = RARITY[rarity].base;
    var tr = opts.trait ? traitOf(opts.trait) : pick(TRAITS);
    var s = typeof opts.s === 'number' ? opts.s : irange(base[0], base[1]);
    var t = typeof opts.t === 'number' ? opts.t : irange(base[0], base[1]);
    var pw = typeof opts.p === 'number' ? opts.p : irange(base[0], base[1]);
    /* 포지션 보정 */
    var w = POS[pos].w;
    if (w.s >= 0.3) { s = clamp(s + 1, 1, 10); }
    if (w.t >= 0.44) { t = clamp(t + 1, 1, 10); }
    if (w.p >= 0.42) { pw = clamp(pw + 1, 1, 10); }
    if (pos === 'GK') { pw = clamp(pw + 2, 1, 10); t = clamp(t - 1, 1, 10); }
    /* 개성 보정 */
    s = clamp(s + (tr.mod.s || 0), 1, 10);
    t = clamp(t + (tr.mod.t || 0), 1, 10);
    pw = clamp(pw + (tr.mod.p || 0), 1, 10);

    var name = opts.name || randName();
    var pic = (typeof opts.pic === 'number' && DS.picAllowed(pos, opts.pic)) ? opts.pic : pickPicFor(pos);
    var foot = (opts.foot && FOOT_LIST.indexOf(opts.foot) >= 0) ? opts.foot : pickFoot(pos);
    var p = {
      id: opts.id || newId(),
      name: name,
      foot: foot,
      number: opts.number || irange(1, 45),
      pos: pos,
      rarity: rarity,
      s: s, t: t, p: pw,
      level: opts.level || 0,
      pic: pic,
      /* v109 — 7종 성향을 주머니(가방) 방식으로 뽑아 생성·이적·유소년이 ~14%씩 균등해진다 */
      lock: opts.lock || (DS.pickLock ? DS.pickLock() : pick(LOCKER).key),
      role: opts.role || null,
      trait: tr.key,
      tenure: opts.tenure || irange(1, 6),
      age: opts.age || irange(19, 34),
      height: opts.height || irange(164, 192),
      weight: 0,
      nickname: opts.nickname || (pick(NICK_A) + ' ' + pick(NICK_B)),
      playType: '',
      face: {
        hair: pick(HAIR_STYLE),
        hairColor: pick(HAIR_COLOR),
        skin: pick(SKIN_COLOR),
        brow: pick(BROW),
        eye: pick(EYE),
        nose: pick(NOSE),
        mouth: pick(MOUTH),
        beard: pick(BEARD),
        collar: pick(COLLAR)
      },
      apt: makeAptitude(pos, foot),
      tend: makeTend(),
      set: {
        pk: clamp(Math.round(t * 0.6 + pw * 0.3 + irange(-1, 1)), 1, 10),
        fk: clamp(Math.round(t * 0.8 + irange(-1, 1)), 1, 10),
        ck: clamp(Math.round((t + s) / 2), 1, 10),
        cap: clamp(Math.round((t + pw) / 2 * 0.7 + (tr.mod.cap || 0) + irange(0, 2)), 1, 10)
      },
      tough: irange(3, 10),
      stamina: irange(4, 10),
      fame: irange(2, 10),
      goals: 0, apps: 0, assists: 0,
      skill: null,
      trained: []
    };
    p.weight = Math.round((p.height - 100) * 0.92 + irange(-4, 4));
    p.playType = playTypeFor(p);
    p.stats = statSheet(p);
    /* v84 — 올라운더로 만들어 달라고 했으면 적성을 5자리 8~9로 다시 잡는다 */
    if (opts.allRounder) { DS.applyAllRounder(p, opts.aptSet || null); }
    return p;
  }

  function playTypeFor(p) {
    var a = p.apt;
    var best = 'CM';
    var keys = APT_LIST.slice();
    var i, top = -1;
    for (i = 0; i < keys.length; i++) {
      if (a[keys[i]] > top) { top = a[keys[i]]; best = keys[i]; }
    }
    var style = p.t >= 8 ? '테크니션' : (p.s >= 8 ? '스피더' : (p.p >= 8 ? '피지컬' : '밸런스'));
    return style + '형 ' + best;
  }

  /* ── v22 — 새 게임 초기 1군 18명 (선발 11 + 벤치 7)을 동(브론즈) 등급으로 ──
     2부 리그 출발에 맞춰 OVR 52~64 · 팀 전력 58~62 수준으로 맞춘다.
     [스피드, 테크닉, 파워]를 직접 지정해 등급 기본값(3~5)의 운빨을 없앤다. */
  var INITIAL_ROLES = ['GK', 'CB', 'CB', 'LB', 'RB', 'DM', 'CM', 'AM', 'LWF', 'ST', 'RWF',
                       'GK', 'CB', 'LB', 'DM', 'CM', 'AM', 'ST'];
  var INITIAL_STATS = [
    [5, 5, 6], [5, 5, 5], [5, 4, 5], [5, 5, 4], [5, 5, 4], [4, 5, 5], [5, 5, 5],
    [5, 6, 4], [6, 5, 4], [6, 6, 5], [6, 4, 4],
    [4, 4, 5], [4, 4, 5], [5, 4, 4], [4, 5, 4], [4, 5, 4], [5, 5, 4], [5, 4, 5]
  ];
  /* v40 — 새 세이브 초기 스쿼드 보강
     2부 상위 팀 strength 상한을 66 수준으로 완만하게 낮추고(아래 TEAMS), 선발 핵심 3명
     (CB·AM·ST)을 은 등급 OVR 62~64 로 올렸다. 유저 선발 평균 58~61 vs 상대 65~71 이던
     초반 격차가 62 vs 66 수준으로 좁아져 첫 시즌 이탈이 줄어든다.
     ▸ 기존 세이브는 makeInitialSquad 를 타지 않으므로 진행 중인 구단에는 영향이 없다. */
  var INITIAL_EUN = { 1: [5, 5, 6], 7: [5, 6, 5], 9: [6, 6, 5] };
  /* v54 — 초기 1군 베테랑은 이미 현대 롤을 갖고 있다. 11종 롤이 첫 경기부터 실제 움직임으로
     보이도록 포지션별로 하나씩 나쉬 준다(롤은 OVR·잠재력을 바꾸지 않는다 — 움직임 + v57부터
     롤 상승치(공격·수비·세부 능력치)만).
     벤치·유소년은 롤이 없고, Lv.3에 자동 각성(v54 레벨업 보상)으로 열린다. */
  var INITIAL_ROLE_MAP = ['sweeper', 'bpd', null, 'wingback', 'ifb', 'regista', 'b2b', 'false9',
    'inverted', 'poacher', 'inverted', null, null, null, null, 'mezzala', null, 'target'];
  function makeInitialSquad() {
    var squad = [], i, st, p;
    for (i = 0; i < INITIAL_ROLES.length; i++) {
      p = makePlayer({ pos: INITIAL_ROLES[i], rarity: 'dong' });
      p.rarity = 'dong';
      st = INITIAL_STATS[i] || [5, 5, 5];
      p.s = st[0]; p.t = st[1]; p.p = st[2];
      /* v40 — 핵심 3명은 은 등급(62~64선)으로 보강. 세트피스 능력치도 기본기에서 다시 잡는다. */
      var eunSt = INITIAL_EUN[i];
      if (eunSt) {
        p.rarity = 'eun';
        p.s = eunSt[0]; p.t = eunSt[1]; p.p = eunSt[2];
        p.set = {
          pk: clamp(Math.round(p.t * 0.6 + p.p * 0.3), 1, 10),
          fk: clamp(Math.round(p.t * 0.8), 1, 10),
          ck: clamp(Math.round((p.t + p.s) / 2), 1, 10),
          cap: clamp(Math.round((p.t + p.p) / 2 * 0.7), 1, 10)
        };
      }
      /* v39 — 잠재 하한 보장 (초기 동 등급이 OVR 62~68에서 금방 막히지 않게)
         v40 — 보강한 3명은 은 등급 구간(75~84) 안에서 75~79 로 잡아 성장 여지를 남긴다. */
      DS.fitPot(p, eunSt ? 79 : Math.min(78, ratingOf(p) + 10));
      /* v108 — 시작 국가가 한국이 아니면 초기 1군의 고정 이름도 그 나라 이름 풀에서 뽑는다 */
      var _kr = !(DS.Country && DS.Country.code && DS.Country.code !== 'KR');
      if (i === 9) {
        p.name = _kr ? '차도훈' : randName(); p.trait = 'clutch'; p.nickname = _kr ? '마지막 한 방' : '';
      }
      if (i === 0) {
        p.name = _kr ? '한지호' : randName(); p.nickname = _kr ? '우리 골문의 마지막 벽' : '';
      }
      p.apt = makeAptitude(p.pos, p.foot);
      /* v53 — 동 등급 신인은 자기 자리 적성만 한 단계 낮다(7~8). 나머지는 정규 분포.
         (v52까지는 적성표 전체를 45%(2~6)로 깎아, v53의 자리 페널티 기준과 어긋났다) */
      var ak;
      for (ak in p.apt) {
        if (p.apt.hasOwnProperty(ak) && ak === p.pos) { p.apt[ak] = clamp(p.apt[ak] - 1, 7, 9); }
      }
      /* v54 — 주발 쪽/반대쪽 차이(2점 이상)를 마지막에 다시 맞춘다 */
      DS.enforceFootOrder(p.apt, p.foot, null, p.pos);
      /* v84 — 초기 18명에 올라운더 2명: ① 수비형(DM 자리) ② 공격형(RWF 자리)
         v124 — 새 게임에는 **25세 올라운더 2명을 반드시** 넣는다(호진님 #2827).
           ① 선발 RWF 자리 = 공격+미들 올라운더(atk 세트 · ST/CF/LWF/RWF/AM)
           ② 벤치 DM 자리 = 미들+수비 올라운더(def 세트 · CB/LB/RB/DM/LWB)
         둘 다 25세 — 어린 유망주도 노장도 아닌 바로 쓸 수 있는 나이. */
      if (i === 13) { DS.applyAllRounder(p, 'def'); p.age = 25; }    /* 미들+수비 올라운더(벤치 DM) */
      else if (i === 10) { DS.applyAllRounder(p, 'atk'); p.age = 25; }    /* 공격+미들 올라운더(선발 RWF) */
      p.stats = statSheet(p);
      p.role = INITIAL_ROLE_MAP[i] || null;
      if (!p.role) { p.role = null; }
      squad.push(p);
    }
    DS.assignUniquePics(squad);
    return squad;
  }

  DS.makePlayer = makePlayer;
  DS.makeInitialSquad = makeInitialSquad;
  DS.ratingOf = ratingOf;
  DS.rawRating = rawRating;
  DS.potOf = potOf;
  /* v33 — 잠재력 상한을 지키는 능력치 성장. 실제로 오른 양을 돌려준다. */
  DS.growAttr = function (p, key, n) {
    if (!p || !key) { return 0; }
    n = n || 1;
    var pot = potOf(p), applied = 0, before;
    while (applied < n) {
      if (effStat(p, key) >= 9.999 || rawRating(p) >= pot) { break; }
      before = p[key] || 1;
      p[key] = clamp(before + 1, 1, 10);
      if (rawRating(p) > pot) { p[key] = before; break; }
      applied++;
    }
    /* v38 — 누적 성장 이력(상세창 표시용). 옛 세이브는 0에서 시작한다. */
    if (applied) { p.dev = Math.round(((p.dev || 0) + applied) * 10) / 10; }
    p.stats = statSheet(p);
    return applied;
  };
  /* v39 — 소수 성장. 능력치 1점이 OVR 2.5~7.2를 옮기므로, 레벨·특훈의 성장을
     잔량(fs/ft/fp)으로 모았다가 1점이 차면 기본기를 올린다. 상한(pot)에 닿으면 잔량도 멈춘다.
     v39b — 유저 확정: "유소년이 16세로 시작하는데 6~7시즌 걸려야 풀잠재력". 레벨이 오르는
        간격은 크게 늘리고(경기 EXP 요구치 ×4.6) 레벨 1회가 주는 잔량은 키워서(0.08 → 0.38),
        한 시즌에 OVR +3~5씩 6~7시즌에 걸쳐 완성되는 곡선으로 바꿨다(scripts/v39b_pace.py). */
  DS.LEVEL_GAIN = 0.38;        /* v39b 1군 레벨당 성장 잔량 — v53부터는 DS.devTick(완숙 곡선)이 중심 */
  DS.RESERVE_LEVEL_GAIN = 0.46;/* v39b 2군·유소년 레벨당 — v53은 쓰지 않음(호환용으로 남김) */
  DS.TRAIN_GAIN_K = 0.02;      /* v39b — 특훈 메뉴 1점당 잔량 (메뉴 2개 = 0.04) */
  DS.growSoft = function (p, key, amt) {
    if (!p || !key || !(amt > 0)) { return 0; }
    var pot = potOf(p);
    if (rawRating(p) >= pot) { return 0; }
    var fk = 'f' + key;
    var f0 = (typeof p[fk] === 'number' && isFinite(p[fk])) ? p[fk] : 0;
    var i0 = p[key] || 1, applied = 0;
    p[fk] = f0 + amt;
    while (p[fk] >= 1 && p[key] < 10) { p[key] = p[key] + 1; p[fk] -= 1; applied++; }
    if (p[key] >= 10) { p[fk] = Math.min(p[fk], 0.999); }
    if (rawRating(p) > pot) { p[fk] = f0; p[key] = i0; return 0; }
    p.dev = Math.round(((p.dev || 0) + amt) * 100) / 100;
    p.stats = statSheet(p);
    return applied;
  };
  /* v125 — 각성(한계 돌파)이 **즉시 OVR +1** 을 같이 준다.
     잠재 상한만 열리면 그 자리에서는 달라지는 게 없어 보이므로, 주 가중치 기본기(s·t·p)에
     소수 성장(0.04씩)을 넣어 rawRating 이 정확히 +1 오를 때까지 올린다(잠재 상한 안에서만).
     능력치가 이미 10(최대)이거나 raw 가 99면 더 올릴 자리가 없으므로 0을 돌려준다. */
  DS.awakenOvrUp = function (p) {
    if (!p) { return 0; }
    var before = rawRating(p), pot = potOf(p), w = POS[p.pos].w, guard = 0;
    var order = ['s', 't', 'p'].sort(function (a, b) { return (w[b] || 0) - (w[a] || 0); });
    while (rawRating(p) <= before && guard < 400) {
      guard += 1;
      var moved = false, i;
      for (i = 0; i < order.length; i++) {
        if (rawRating(p) >= pot) { break; }
        if (effStat(p, order[i]) >= 9.99) { continue; }
        DS.growSoft(p, order[i], 0.04);
        moved = true;
        if (rawRating(p) > before) { break; }
      }
      if (!moved) { break; }
    }
    p.stats = statSheet(p);
    return rawRating(p) - before;
  };
  /* v33 — 이미 상한을 넘은 세이브(ovr > pot)를 표시·성장 기준에서 정리한다. */
  DS.atPotCap = function (p) { return !!p && rawRating(p) >= potOf(p); };
  /* v38 — 상세창 잠재력 게이지: 지금 OVR이 잠재 상한의 몇 %인지
     v39 — applied(=실제 경기 적용 OVR = ratingOf)와 over(기초 성장치가 상한을 넘은 옛 세이브)를 함께 돌려준다. */
  DS.potPct = function (p) {
    var raw = rawRating(p), pot = potOf(p), applied = Math.min(raw, pot);
    return {
      raw: raw, pot: pot, applied: applied, over: Math.max(0, raw - pot),
      gap: Math.max(0, pot - raw), pct: pot <= 0 ? 100 : clamp(Math.round(applied / pot * 100), 0, 100)
    };
  };
  DS.starsOf = starsOf;
  DS.statSheet = statSheet;

  /* ═════════════ v54 — 8대 세부 스탯 ═════════════ (v58 — 필드 7종 / GK 6종 분리)
     기존 기본기 3종(s·t·p)과 3종 요약(스피드·공격·수비) 사이를 채우는 세부 능력치.
     · **저장하지 않고 계산한다** — s·t·p·포지션·tough·stamina·set.ck 에서 결정적으로 나오므로
       옛 세이브도 그대로 같은 값이 나오고(마이그레이션 불필요), 성장·훈련·포지션 변경이
       자동으로 반영된다. 화면·경기 엔진이 같은 함수를 읽는다.
     · 값은 20~99. 경기 엔진은 DS.subK()(0.86~1.14)로만 곱해서, 스탯 하나가 밸런스를
       뒤집지 않게 한다.
     · v58 — 호진님 확정: **일반 필드 선수에게 GK 능력은 주지 않는다**(필드 7종),
       **골키퍼는 GK 전용 6종**(GK_SUBSTATS)으로 따로 계산한다. */
  var SUBSTATS = [
    { key: 'spd', name: '스피드',     short: '속', color: '#4aa8e0', desc: '달리는 속도·뒷공간 침투' },
    { key: 'phy', name: '체력·몸싸움', short: '체', color: '#d08a1e', desc: '공중볼·등지기·후반 체력' },
    { key: 'fin', name: '결정력',     short: '결', color: '#e2553f', desc: '슛 정확도·골문 앞 마무리' },
    { key: 'pas', name: '패스·시야',  short: '패', color: '#3f7fb8', desc: '패스 정확도·스루패스 시야' },
    { key: 'drb', name: '드리블',     short: '드', color: '#8a5cd6', desc: '1:1 탈압박·개인기 돌파' },
    { key: 'cro', name: '크로스',     short: '크', color: '#2f8f62', desc: '측면 크로스·컷백 정확도' },
    { key: 'def', name: '수비·태클',  short: '수', color: '#5b7a3a', desc: '태클·걷어내기·자리 선정' }
  ];
  DS.SUBSTATS = SUBSTATS;
  /* v58 — 골키퍼(GK) 전용 6대 세부 능력치.
     필드 능력치(결정력·드리블·크로스…) 대신 골키퍼가 실제로 하는 일 6가지로 나눈다.
     경기 엔진(js/match.js)이 이 6종을 그대로 읽어 선방·리바운드·공중볼·배급·1:1 판정에 쓴다. */
  var GK_SUBSTATS = [
    { key: 'ref', name: '반사신경', short: '반', color: '#4aa8e0', desc: '근거리·강슛 순간 선방' },
    { key: 'han', name: '핸들링',   short: '핸', color: '#d08a1e', desc: '튕기지 않고 한 번에 잡기' },
    { key: 'aer', name: '공중볼',   short: '공', color: '#2f8f62', desc: '코너·크로스 캐칭·펀칭' },
    { key: 'pos', name: '위치선정', short: '위', color: '#3f7fb8', desc: '각도 좁히기·중거리 방어' },
    { key: 'kck', name: '킥·배급',  short: '킥', color: '#8a5cd6', desc: '골킥·롱패스 정확도' },
    { key: 'one', name: '1:1 저지', short: '일', color: '#e2553f', desc: '뒷공간 돌파·1:1 방어' }
  ];
  DS.GK_SUBSTATS = GK_SUBSTATS;
  DS.isGK = function (p) { return !!(p && p.pos === 'GK'); };
  /* 선수에게 맞는 세부 능력치 목록 — GK 6종 / 필드 7종 */
  DS.subStatList = function (p) { return DS.isGK(p) ? GK_SUBSTATS : SUBSTATS; };
  /* 옛 세이브의 p.subB·p.roleBonus 키(gk·pas·def…)를 GK 6종으로 옮기는 표 */
  var GK_SUBB_MAP = { gk: 'ref', fin: 'ref', pas: 'kck', def: 'pos', phy: 'aer', cro: 'aer', drb: 'one', spd: 'one' };
  DS.GK_SUBB_MAP = GK_SUBB_MAP;
  DS.subStatOf = function (key) {
    var i;
    for (i = 0; i < SUBSTATS.length; i++) { if (SUBSTATS[i].key === key) { return SUBSTATS[i]; } }
    for (i = 0; i < GK_SUBSTATS.length; i++) { if (GK_SUBSTATS[i].key === key) { return GK_SUBSTATS[i]; } }
    if (GK_SUBB_MAP[key]) { return DS.subStatOf(GK_SUBB_MAP[key]); }   /* 옛 GK 보너스 키(gk) 표시용 */
    return SUBSTATS[0];
  };
  function subStats(p) {
    if (!p) { return null; }
    var s = effStat(p, 's'), t = effStat(p, 't'), pw = effStat(p, 'p');
    var pos = POS[p.pos] ? p.pos : 'CM';
    var w = POS[pos].w;
    var tg = typeof p.tough === 'number' ? p.tough : 5;
    var st = typeof p.stamina === 'number' ? p.stamina : 5;
    var ck = (p.set && typeof p.set.ck === 'number') ? p.set.ck : 5;
    var base = p.stats || statSheet(p);
    var hgt = typeof p.height === 'number' ? p.height : 180;
    var key = [s, t, pw, pos, tg, st, ck, hgt, JSON.stringify(p.subB || 0), JSON.stringify(p.roleBonus || 0), JSON.stringify(p.vet || 0)].join('|');
    if (p._subKey === key && p._sub) { return p._sub; }
    var o, bk, sk;
    if (pos === 'GK') {
      /* v58 — GK 전용 6종. 필드 스탯(결정력·드리블·크로스…)은 만들지 않는다. */
      o = {
        ref: clamp(Math.round(26 + t * 5.4 + s * 2.0 + (tg - 5) * 0.8), 20, 99),
        han: clamp(Math.round(28 + pw * 4.6 + t * 2.2 + (st - 5) * 0.6), 20, 99),
        aer: clamp(Math.round(24 + pw * 3.4 + tg * 2.0 + (hgt - 180) * 0.35), 20, 99),
        pos: clamp(Math.round(24 + t * 4.4 + pw * 2.2 + (tg - 5) * 1.0), 20, 99),
        kck: clamp(Math.round(22 + pw * 5.0 + t * 1.6 + (ck - 5) * 1.4), 20, 99),
        one: clamp(Math.round(22 + s * 5.2 + tg * 1.8 + (st - 5) * 0.8), 20, 99)
      };
      /* 레벨업·마일스톤 보너스(p.subB)와 롤 진화 상승치(p.roleBonus)를 GK 키로 매핑해 더한다.
         옛 세이브의 subB.gk(선방)는 반사신경으로, 롤 sweeper 의 pas·def·gk 는
         킥·배급(kck)·위치선정(pos)·반사신경(ref)으로 옮긴다. */
      if (p.subB) {
        for (bk in p.subB) {
          if (!p.subB.hasOwnProperty(bk) || !p.subB[bk]) { continue; }
          var mk = GK_SUBB_MAP[bk] || (o[bk] != null ? bk : null);
          if (mk && typeof o[mk] === 'number') { o[mk] = clamp(o[mk] + p.subB[bk], 1, 99); }
        }
      }
      if (p.roleBonus) {
        for (sk in p.roleBonus) {
          if (!p.roleBonus.hasOwnProperty(sk) || !p.roleBonus[sk]) { continue; }
          var rk = GK_SUBB_MAP[sk] || (o[sk] != null ? sk : null);
          if (rk && typeof o[rk] === 'number') { o[rk] = clamp(o[rk] + p.roleBonus[sk], 1, 99); }
        }
      }
      p._subKey = key;
      p._sub = o;
      return o;
    }
    o = {
      spd: clamp(Math.round(30 + s * 6.4 + t * 0.8), 20, 99),
      phy: clamp(Math.round(30 + pw * 4.6 + s * 1.1 + (tg - 5) * 1.4 + (st - 5) * 1.2), 20, 99),
      fin: clamp(Math.round(26 + t * 5.2 + (w.t || 0) * 12 + (w.s || 0) * 4), 20, 99),
      pas: clamp(Math.round(28 + t * 2.6 + pw * 4.4 + (w.t || 0) * 6), 20, 99),
      drb: clamp(Math.round(30 + t * 5.0 + s * 1.9), 20, 99),
      cro: clamp(Math.round(26 + t * 3.0 + s * 2.6 + ck * 1.0), 20, 99),
      def: clamp(Math.round((base.def || 40) * 0.72 + pw * 2.2 + s * 0.6), 20, 99),
      /* v241 — 시야(vis): 경기 엔진이 스루·판단 온도에서 읽는데 스탯 자체가 없어
         전원 상수(하한)로 죽어 있었다. 기술·코너킥 감각 기반 + 개인 편차로 신설. */
      vis: clamp(Math.round(27 + t * 4.6 + pw * 1.4 + (ck - 5) * 1.2), 20, 99)
    };
    /* v241 — 개인 편차: 세부 스탯이 s/t/p 3축의 선형 파생뿐이라 같은 OVR 선수의
       개성이 약했다. 선수 고정 해시로 스탯마다 ±5 편차를 줘 '결정력만 높은 선수',
       '패스만 좋은 선수'가 실제로 갈리게 한다(평균 0이라 팀 전력은 그대로). */
    (function () {
      var seedStr = String(p.id || p.name || '') + '|' + pos;
      var h = 2166136261, i2;
      for (i2 = 0; i2 < seedStr.length; i2++) { h ^= seedStr.charCodeAt(i2); h = Math.imul(h, 16777619); }
      var keys = ['spd', 'phy', 'fin', 'pas', 'drb', 'cro', 'def', 'vis'];
      for (i2 = 0; i2 < keys.length; i2++) {
        h = Math.imul(h ^ (h >>> 13), 16777619);
        var off = ((h >>> 0) % 11) - 5;
        o[keys[i2]] = clamp(o[keys[i2]] + off, 20, 99);
      }
    })();
    /* v54 — 레벨업·마일스톤으로 쌓인 특화 보너스(p.subB)를 더한다.
       v58 — 필드 선수는 GK 키(gk)를 만들지 않는다(옛 세이브에 남은 gk 보너스는 무시). */
    if (p.subB) {
      for (bk in p.subB) {
        if (p.subB.hasOwnProperty(bk) && typeof o[bk] === 'number') {
          o[bk] = clamp(o[bk] + p.subB[bk], 1, 99);
        }
      }
    }
    /* v57 — 롤 진화 상승치 중 세부 스탯(결정력·패스·드리블·크로스·몸싸움)을 더한다.
       atk·def 는 statSheet 가 이미 반영했으므로 여기서 또 더하지 않는다(이중 가산 방지). */
    if (p.roleBonus) {
      var rg = p.roleBonus;
      for (sk in rg) {
        if (rg.hasOwnProperty(sk) && sk !== 'atk' && sk !== 'def' && typeof o[sk] === 'number' && rg[sk]) {
          o[sk] = clamp(o[sk] + rg[sk], 1, 99);
        }
      }
    }
    /* v80 — 노련미 각성: 베테랑이 시즌마다 쌓은 경기 지능(패스·시야 / 자리선정).
       피지컬이 빠진 만큼 이 값이 남아 후반 조커·플레잉 코치로 값어치를 만든다. */
    var vnb = DS.veteranNousBonus ? DS.veteranNousBonus(p) : null;
    if (vnb) {
      for (var vk in vnb) {
        if (vnb.hasOwnProperty(vk) && typeof o[vk] === 'number') { o[vk] = clamp(o[vk] + vnb[vk], 1, 99); }
      }
    }
    p._subKey = key;
    p._sub = o;
    return o;
  }
  DS.subStats = subStats;
  DS.subVal = function (p, key) { var o = subStats(p); return o ? (o[key] || 0) : 0; };
  /* 세부 스탯 → 경기 계수 (0.86~1.14). 50이 기준선. */
  DS.subK = function (p, key, span) {
    var v = DS.subVal(p, key);
    var k = (typeof span === 'number' ? span : 0.28);
    return clamp(1 + (v - 55) / 100 * k, 1 - k * 0.5, 1 + k * 0.5);
  };

  /* ═════════════ v54 — 레전드 전용 필살기 4종 ═════════════
     rarity === 'legend' 선수만 쓴다. 포지션별로 하나씩, 경기당 팀 1~2회 핵심 순간에 발동.
     경기 엔진(js/match.js)이 이 표를 읽어 컷인 배너·피치 이펙트·해설을 함께 낸다. */
  var LEGEND_SKILLS = {
    FW: { key: 'cannon', group: 'FW', pos: ['ST', 'CF', 'LWF', 'RWF'], name: '황금 감아차기', icon: '⚡', color: '#ffc93c',
      desc: '황금 궤적 — 결정력이 폭발한다', fx: '결정력 +14%p · xG ×1.35' },
    MF: { key: 'maestro', group: 'MF', pos: ['AM', 'CM', 'DM'], name: '마에스트로 스루패스', icon: '🎯', color: '#9ff0c4',
      desc: '수비 라인을 가르는 원샷 스루패스', fx: '스루패스 성공 + 1:1 찬스 창출' },
    DF: { key: 'wall', group: 'DF', pos: ['CB', 'LB', 'RB', 'LWB', 'RWB'], name: '철벽 태클', icon: '🛡️', color: '#8fd0ff',
      desc: '위기 1:1에서 확실한 볼 탈취', fx: '위기 태클 성공 확정' },
    GK: { key: 'god', group: 'GK', pos: ['GK'], name: '신의 선방', icon: '🧤', color: '#ffd98a',
      desc: '결정적 유효슈팅을 쳐낸다', fx: '실점 위기 1회 슈퍼 세이브' }
  };
  DS.LEGEND_SKILLS = LEGEND_SKILLS;
  DS.legendSkillOf = function (p, pos) {
    if (!p || p.rarity !== 'legend') { return null; }
    var q = pos || p.pos;
    if (q === 'GK') { return LEGEND_SKILLS.GK; }
    if (q === 'ST' || q === 'CF' || q === 'LWF' || q === 'RWF') { return LEGEND_SKILLS.FW; }
    if (q === 'AM' || q === 'CM' || q === 'DM') { return LEGEND_SKILLS.MF; }
    return LEGEND_SKILLS.DF;
  };
  DS.storyFor = storyFor;
  DS.pickRarity = pickRarity;
  DS.randName = randName;
  DS.playTypeFor = playTypeFor;
  DS.resetNames = function () { USED = {}; };

  /* ─────────────────────────  v21 — 경기 EXP · 이적시장 · 유소년 아카데미  ───────────────────────── */
  /* 레벨업에 필요한 EXP. 레벨이 오를수록 선형으로 늘어나 성장이 느려진다.
     v39 — 520+420L → 1020+780L (약 2배).
     v39b — 1020+780L → 4700+2150L. 기울기(B)를 상대적으로 낮춰(A의 0.46배) 레벨 간격이
        한꺼번에 벌어지지 않게 하고, 16세 유소년이 잠재 85~90까지 6~7시즌(228~266R)에
        도달하도록 맞췄다. 1군 주전 1시즌(38R) = OVR +2~3, 유소년 = +4~5. */
  DS.expToNext = function (level) { return 4700 + (level || 0) * 2150; };

  /* ─────────────────────────  v23 — 나이 곡선 · 유소년/감독 성장 가중  ─────────────────────────
     FM처럼 나이 구간에 따라 성장 속도가 달라지고, 32세부터는 시즌마다 피지컬이 빠진다. */
  var AGE_STAGES = [
    { key: 'bloom',   name: '급성장', max: 21, expMult: 1.35, color: '#2f8f62', age: '16~21세', desc: '경기 EXP ×1.35' },
    { key: 'mature',  name: '성숙기', max: 27, expMult: 1.00, color: '#3f7fb8', age: '22~27세', desc: '표준 성장 ×1.0' },
    { key: 'plateau', name: '정체기', max: 31, expMult: 0.45, color: '#b07d1f', age: '28~31세', desc: '성장 둔화 ×0.45' },
    { key: 'decline', name: '하락기', max: 99, expMult: 0.20, color: '#c0432f', age: '32세+', desc: '성장 ×0.2 · 피지컬 하락' }
  ];
  DS.AGE_STAGES = AGE_STAGES;
  DS.ageStage = function (age) {
    var a = (typeof age === 'number' && age > 0) ? age : 24, i;
    for (i = 0; i < AGE_STAGES.length; i++) { if (a <= AGE_STAGES[i].max) { return AGE_STAGES[i]; } }
    return AGE_STAGES[AGE_STAGES.length - 1];
  };
  DS.ageStageText = function (p) {
    var st = DS.ageStage(p && p.age);
    return st.name + ' · ' + st.desc;
  };

  /* ─────────────────────────  v53 — 등급별 완숙 곡선  ─────────────────────────
     같은 16세 유소년이라도 등급이 높으면 더 빠르고 이르게 완성된다.
       동 26~27세 (×1.00) · 은 25~26세 (×1.18) · 금 24~25세 (×1.38) · 레전드 22~23세 (×1.75)
     '×배'는 같은 나이에서의 성장 속도 표기다(18세 기준 완숙까지 걸리는 기간이 그만큼 짧다).
     실제 곡선은 DS.devTick 이 '완숙 목표 나이'에 맞춰 그린다 — 잠재가 큰 레전드도 잠재가 작은
     동보다 늦어지지 않는다. 나이 단계(급성장/성숙기/정체기/하락기)와 유소년 ×1.38(21세까지)은 그대로다.
     하락기는 모든 등급 32세부터 — 레전드는 22~31세 전성기를 동보다 4년 더 누린다. */
  var MATURE = {
    dong:   { from: 26, to: 27, mult: 1.00, tag: '표준',   desc: '무난하게 늦게 완성되는 기본 성장' },
    eun:    { from: 25, to: 26, mult: 1.18, tag: '준조숙', desc: '동보다 1년 빠른 성장' },
    geum:   { from: 24, to: 25, mult: 1.38, tag: '조숙',   desc: '은보다 1년 더 빠른 성장' },
    legend: { from: 22, to: 23, mult: 1.75, tag: '초조숙', desc: '20대 초반에 완성되는 천재형 성장' }
  };
  DS.MATURE = MATURE;
  DS.matureOf = function (p) {
    var k = (p && p.rarity) || 'dong';
    return MATURE[k] || MATURE.dong;
  };
  DS.matureLabel = function (p) { var m = DS.matureOf(p); return m.from + '~' + m.to + '세'; };
  DS.matureText = function (p) {
    var m = DS.matureOf(p);
    return '완숙 ' + m.from + '~' + m.to + '세 (' + m.tag + ')';
  };
  /* ─── v53 — 완숙 곡선의 실제 성장(경기 1회마다) ───
     한 선수의 성장 계획(p.devPlan)을 잡고, '완숙 목표 나이까지 남은 경기 수'에 맞춰
     잠재력으로 가는 직선을 그어 둔 뒤 매 경기 그 직선에 맞춰 모자란 만큼만 올린다.
       · 18세 동(잠재 73, 58 시작) : 만 27세까지 342경기 → 시즌 +1.7 (레벨업이 채운 만큼은 건너뛴다)
       · 18세 레전드(잠재 91, 62 시작) : 만 23세까지 190경기 → 시즌 +5.6
     레벨업·특훈으로 이미 직선보다 앞서 있으면 성장을 쉬어 간다 — 그래서 '완숙 목표 나이'가
     지켜지고, 등급이 높아 잠재가 커도 늦어지지 않는다. 한 경기 상승 상한 0.4 OVR(튀지 않게).
     p.devPlan 은 저장 데이터에 남는다(옛 세이브는 첫 경기에서 그 시점 기준으로 새로 잡힌다). */
  DS.MATURE_FILL = 0.97;        /* 완숙 목표 나이에 잠재의 97%까지 */
  DS.DEV_STEP_MAX = 0.34; /* v229 — 0.40→0.34: 무영입 3시즌 우승 속도 완화 */       /* 경기 1회 OVR 상승 상한 */
  DS.devTick = function (p, opts) {
    if (!p) { return 0; }
    var pot = potOf(p), cur = rawRating(p), gap = pot - cur;
    if (gap <= 0) { return 0; }
    var m = DS.matureOf(p), age = (typeof p.age === 'number' && p.age > 0) ? p.age : 20;
    var plan = p.devPlan;
    if (!plan || typeof plan.left !== 'number' || plan.pot !== pot) {
      var years = m.to - age;
      var st0 = DS.ageStage(age);
      if (years > 0) {
        plan = { ovr0: cur, pot: pot, rounds: Math.round(years * 38), left: Math.round(years * 38) };
      } else {
        /* 이미 완숙 나이를 지난 선수는 남은 성장을 두 시즌 분량으로 늘어지게 */
        var k = st0.key === 'decline' ? 0.20 : 0.45;
        plan = { ovr0: cur, pot: pot, rounds: 76, left: 76, slow: k };
      }
      p.devPlan = plan;
    }
    plan.left = Math.max(0, plan.left - 1);
    var span = Math.max(1, plan.rounds);
    var prog = 1 - plan.left / span;
    var target = plan.ovr0 + (pot - plan.ovr0) * DS.MATURE_FILL * prog;
    var diff = target - cur;
    if (!(diff > 0.015)) { return 0; }
    if (plan.slow) { diff = Math.min(diff, diff * plan.slow + 0.02); }
    var up = Math.min(diff, DS.DEV_STEP_MAX);
    var w = (POS[p.pos] && POS[p.pos].w) || { s: 0.3, t: 0.3, p: 0.4 };
    /* 상한에 가까우면 '능력치 1점이 옮기는 OVR'이 남은 잠재보다 커서 성장이 막힌다.
       그래서 남은 잠재에 맞는(=넘지 않는) 능력치 칸을 골라 마무리한다. */
    var order = ['s', 't', 'p'], cand = [], kk, k2, w2;
    for (kk = 0; kk < order.length; kk++) {
      k2 = order[kk]; w2 = w[k2] || 0.3;
      if ((p[k2] || 1) >= 9.999) { continue; }                /* 이미 10인 능력치는 제외 */
      /* v235 — 훈련장 갈래(opts.bias)가 성장 칸 선택 가중을 바꾼다. 없으면 기존과 동일. */
      cand.push({ k: k2, step: Math.max(0.6, w2 * 7.2), room: 10 - (p[k2] || 1), weight: w2 * ((opts && opts.bias && opts.bias[k2]) || 1) });
    }
    if (!cand.length) { return 0; }
    /* 성장은 여러 능력치에 고르게 — 남은 여유(room)가 큰 칸을 우선 고른다(한 칸이 10에 막혀 멈추지 않게) */
    cand.sort(function (a, b) { return (b.weight * b.room) - (a.weight * a.room); });
    var best = cand[0].k;
    for (kk = 0; kk < cand.length; kk++) {                    /* 남은 잠재를 넘지 않는 칸으로 마무리 */
      if (cand[kk].step <= gap + 0.02) { best = cand[kk].k; break; }
    }
    var perStat = Math.max(0.6, (w[best] || 0.3) * 7.2);       /* 그 능력치 1점이 옮기는 OVR */
    var amt = up / perStat;
    var moved = DS.growSoft(p, best, amt);
    if (moved || amt) { p.dev = Math.round(((p.dev || 0) + amt) * 100) / 100; }
    return up;
  };

  /* ── v106 — 33세+ 노쇠(경기마다 조금씩) ──
     "33세 이상 노장은 주전으로 뛰어도 성장 대신 서서히 노쇠가 체감되게" —
     경기 1회마다 확률로 스피드/파워/테크닉 중 한 칸을 소폭(0.032) 깎는다.
     시즌당 기대 −1.1~1.9 OVR 이라 한 시즌에 확 꺾이지 않으면서도 '키우는 맛'이 사라진 것이 보인다.
     시즌 전환의 DS.veteranSeasonAging(30세+)과 겹쳐도 합이 과하지 않게 확률을 낮게 잡았다. */
  DS.AGING_START = 33;
  DS.declineSoft = function (p, key, amt) {
    if (!p || !key || !(amt > 0)) { return 0; }
    var v0 = p[key] || 1;
    if (v0 <= 2) { return 0; }
    /* 성장 소수 잔량(f*)을 그대로 쓴다 — effStat 이 (정수 + f)를 읽으므로
       OVR 이 매 경기 조금씩 내려가 '서서히 노쇠'가 눈에 보인다.
       f 가 -1 이하로 내려가면 정수 능력치를 하나 깎고 f 를 +1 로 올린다. */
    var fk = 'f' + key;
    var f0 = (typeof p[fk] === 'number' && isFinite(p[fk])) ? p[fk] : 0;
    p[fk] = Math.round((f0 - amt) * 1000) / 1000;
    while (p[fk] <= -1 && p[key] > 2) { p[key] = p[key] - 1; p[fk] = Math.round((p[fk] + 1) * 1000) / 1000; }
    if (p[key] <= 2) { p[fk] = Math.max(p[fk], -0.999); }
    p.stats = statSheet(p);
    return v0 - p[key];
  };
  DS.agingTick = function (p) {
    if (!p || (p.age || 0) < DS.AGING_START) { return null; }
    var age = p.age || 0;
    var rate = age >= 37 ? 0.60 : (age >= 35 ? 0.50 : 0.40);
    if (Math.random() > rate) { p.ageTick = (p.ageTick || 0) + 1; return null; }
    /* 피지컬(스피드·파워) 위주로 빠지게 한다 — 한 경기 소폭이지만 눈에 띄게 */
    var k = Math.random() < 0.72 ? (Math.random() < 0.5 ? 's' : 'p') : 't';
    var amt = age >= 37 ? 0.075 : (age >= 35 ? 0.060 : 0.050);
    var lost = DS.declineSoft(p, k, amt);
    p.ageTick = (p.ageTick || 0) + 1;
    if (lost !== 0) { p.declineN = (p.declineN || 0) + 1; }
    return { k: k, lost: lost };
  };

  /* 완숙 목표 대비 지금 위치 — 화면 표시용(16세 시작 → 완숙 상한을 100%) */
  DS.matureState = function (p) {
    var m = DS.matureOf(p), age = (p && typeof p.age === 'number') ? p.age : 0;
    var pct = clamp(Math.round((age - 16) / Math.max(1, m.to - 16) * 100), 0, 100);
    if (!age) { return { key: 'unknown', name: '나이 미상', pct: 0, mature: m }; }
    if (age < m.from) {
      return { key: 'grow', name: age <= 21 ? '유소년 성장기' : '성장 중', pct: pct, mature: m,
        desc: m.from - age + '년 뒤 완숙' };
    }
    if (age <= m.to) { return { key: 'peak', name: '완숙 구간', pct: pct, mature: m, desc: '지금이 완성 구간' }; }
    if (age <= 32) { return { key: 'prime', name: '전성기 유지', pct: 100, mature: m, desc: '완숙 후 전성기' }; }
    return { key: 'decline', name: '노쇠기', pct: 100, mature: m, desc: '33세+ — 성장 대신 서서히 노쇠' };
  };

  /* 유소년(아카데미·승격 후에도 유지) EXP 가중
     v100 ④ — ×2.2 → ×1.38. v99까지는 16세 유망주가 21세까지 2.2배 EXP를 받아
       한 시즌(38R)에 Lv.9까지 치솟았다(레벨 폭주). 1.38이면 같은 시즌 Lv.3~4 수준으로
       자라 '한 시즌에 한 단계씩' 자연스러운 성장이 된다(레벨 요구치 4700+2150L 은 그대로).
     감독 youthMult(최대 +30%)는 그대로 곱해진다. */
  DS.YOUTH_EXP_MULT = 1.38;
  DS.YOUTH_AGE_MAX = 21;
  DS.isYouthOrigin = function (p) { return !!(p && (p.originYouth || p.youth)); };
  DS.youthBonusOn = function (p) {
    return DS.isYouthOrigin(p) && (typeof p.age !== 'number' || p.age <= DS.YOUTH_AGE_MAX);
  };
  DS.youthBonusText = function (p) {
    if (!DS.isYouthOrigin(p)) { return ''; }
    return DS.youthBonusOn(p) ? '유소년 ×' + DS.YOUTH_EXP_MULT + ' (21세까지)'
      : '유소년 배율 종료 (22세~)';
  };

  function weightedKey(keys, adj) {
    var tot = 0, i, r;
    for (i = 0; i < keys.length; i++) { tot += Math.max(0, adj[keys[i]] || 0); }
    if (tot <= 0) { return keys[rnd(keys.length)]; }
    r = Math.random() * tot;
    for (i = 0; i < keys.length; i++) {
      r -= Math.max(0, adj[keys[i]] || 0);
      if (r <= 0) { return keys[i]; }
    }
    return keys[keys.length - 1];
  }

  /* ═════════════ v54 — 레벨업 보상 (유저 선택 1번) ═════════════
     v53에서 성장의 중심이 경기당 완숙 곡선(devTick)으로 옮겨 가면서 레벨업(growOnLevel)이
     0.02~0.03 잔량 수준으로 약해졌다. "그래도 레벨업에 확실한 보상이 있어야 한다"는 지시에 맞춰
     레벨업을 **특화 세부 스탯 +1~2 · 마일스톤(Lv.3/5/8) 해금**으로 되돌린다.
     · OVR·잠재 상한(potOf)은 건드리지 않는다 — 잠재는 완숙 곡선이 담당하고, 레벨업은
       8대 세부 스탯(서브스탯)과 부가 효과로만 보상한다(밸런스 안전).
     · p.subB 에 세부 스탯 보너스를 누적한다. 옛 세이브는 ensureLevelBonus 로 한 번에 맞춘다. */
  var KEYSUB_BY_ROLE = {
    poacher: 'fin', target: 'phy', false9: 'pas', inverted: 'fin', b2b: 'phy',
    regista: 'pas', mezzala: 'drb', bpd: 'pas', ifb: 'def', wingback: 'cro', sweeper: 'ref'
  };
  var KEYSUB_BY_POS = {
    GK: 'ref', CB: 'def', LB: 'def', RB: 'def', LWB: 'cro', RWB: 'cro',
    DM: 'def', CM: 'pas', AM: 'pas', LWF: 'drb', RWF: 'drb', CF: 'fin', ST: 'fin'
  };
  DS.keySubOf = function (p) {
    if (!p) { return 'pas'; }
    if (p.role && KEYSUB_BY_ROLE[p.role]) { return KEYSUB_BY_ROLE[p.role]; }
    return KEYSUB_BY_POS[p.pos] || 'pas';
  };
  DS.LEVEL_MILE = [3, 5, 8];
  DS.levelRewardText = function (p, short) {
    var k = DS.subStatOf(DS.keySubOf(p)).name;
    if (short) { return '레벨업 시 ' + k + ' +1~2 · Lv.3 롤 각성 · Lv.5 특화 +2 · Lv.8 마스터'; }
    return '레벨업마다 주 스탯(' + k + ') +1~2 · Lv.3 롤 각성(롤 보유 시 집중력·체력) · Lv.5 특화 +2 · Lv.8 마스터 +1';
  };
  DS.levelBonusApply = function (p, lv) {
    if (!p) { return null; }
    p.subB = p.subB || {};
    if (!Array.isArray(p.mile)) { p.mile = []; }
    var key = DS.keySubOf(p), got = [];
    var n = 1 + (Math.random() < 0.28 ? 1 : 0);
    p.subB[key] = clamp((p.subB[key] || 0) + n, 0, 14);
    got.push(DS.subStatOf(key).name + ' +' + n);
    if (lv >= 3 && p.mile.indexOf(3) < 0) {
      p.mile.push(3);
      if (!p.role) {
        var rk = DS.pickRoleFor(p);
        if (rk) {
          p.role = rk;
          p.playType = playTypeFor(p);
          if (DS.ensureRoleBonus) { DS.ensureRoleBonus(p); }   /* v57 — 롤을 얻은 순간 상승치도 붙인다 */
          got.push('롤 각성 · ' + DS.roleOf(rk).name +
            (DS.roleGainList(DS.roleOf(rk)).length ? ' (' + DS.roleGainList(DS.roleOf(rk)).map(function (c) { return '+' + c.label + ' ' + c.v; }).join(' · ') + ')' : ''));
        }
      } else {
        p.role3 = true;
        got.push('집중력·체력 보너스');
      }
    }
    if (lv >= 5 && p.mile.indexOf(5) < 0) {
      p.mile.push(5);
      p.subB[key] = clamp((p.subB[key] || 0) + 2, 0, 14);
      p.lv5 = true;
      got.push('특화 +2');
    }
    if (lv >= 8 && p.mile.indexOf(8) < 0) {
      p.mile.push(8);
      p.subB[key] = clamp((p.subB[key] || 0) + 1, 0, 14);
      p.lv8 = true;
      got.push('마스터 +1');
    }
    p.stats = statSheet(p);
    p._sub = null; p._subKey = null;
    p.lastReward = got;
    return got;
  };
  /* 옛 세이브 보정 — 지금 레벨만큼의 보상(레벨당 +1 상한 8 · 마일스톤)을 한 번만 돌려준다. */
  DS.ensureLevelBonus = function (p) {
    if (!p || p.mileV === 54) { return false; }
    p.mileV = 54;
    p.subB = p.subB || {};
    if (!Array.isArray(p.mile)) { p.mile = []; }
    var lv = p.level || 0, key = DS.keySubOf(p);
    var gain = Math.min(lv, 8) + (lv >= 5 ? 2 : 0) + (lv >= 8 ? 1 : 0);
    p.subB[key] = clamp((p.subB[key] || 0) + gain, 0, 14);
    if (lv >= 3 && p.mile.indexOf(3) < 0) { p.mile.push(3); if (p.role) { p.role3 = true; } }
    if (lv >= 5 && p.mile.indexOf(5) < 0) { p.mile.push(5); p.lv5 = true; }
    if (lv >= 8 && p.mile.indexOf(8) < 0) { p.mile.push(8); p.lv8 = true; }
    p._sub = null; p._subKey = null;
    return gain > 0;
  };
  DS.subBonusOf = function (p, key) {
    return (p && p.subB && typeof p.subB[key] === 'number') ? p.subB[key] : 0;
  };
  /* 다음 레벨에 받을 보상 1줄 */
  DS.nextLevelReward = function (p) {
    var lv = (p && p.level || 0) + 1, key = DS.keySubOf(p), kname = DS.subStatOf(key).name;
    if (lv === 3) { return p && p.role ? ('Lv.3 — 집중력·체력 보너스 (이미 롤 보유)') : 'Lv.3 — 롤 각성 해금 + ' + kname + ' +1'; }
    if (lv === 5) { return 'Lv.5 — 특화 ' + kname + ' +2 + 전용 배지'; }
    if (lv === 8) { return 'Lv.8 — 마스터 ' + kname + ' +1'; }
    return 'Lv.' + lv + ' — ' + kname + ' +1~2';
  };

  /* 레벨업 1회의 능력치 성장 — 감독 growth.bias 가 실제로 분배 확률을 바꾼다.
     mode: 'first'(1군) · 'reserve'(2군/유소년)
     v53 — 성장의 중심은 경기마다 붙는 DS.devTick(완숙 곡선)이고, 레벨업은 보조 성장이다. */
  DS.growOnLevel = function (p, mgr, mode, facBias) {
    if (!p) { return; }
    var w = (POS[p.pos] && POS[p.pos].w) || { s: 0.3, t: 0.3, p: 0.4 };
    var g = DS.growthOf(mgr), bias = g.bias || {}, keys = ['s', 't', 'p'], adj = {}, i;
    /* v235 — 훈련장 갈래 분배 가중(facBias). 없으면 기존 감독 bias만으로 동작한다. */
    for (i = 0; i < keys.length; i++) { adj[keys[i]] = (w[keys[i]] || 0) * (bias[keys[i]] || 1) * ((facBias && facBias[keys[i]]) || 1); }
    var best = keys[0];
    for (i = 1; i < keys.length; i++) { if (adj[keys[i]] > adj[best]) { best = keys[i]; } }
    var pot = potOf(p), cur = ratingOf(p), v;
    /* v54 — 레벨업 보상: 8대 세부 스탯 특화 +1~2 · Lv.3/5/8 마일스톤 (OVR·잠재는 그대로) */
    DS.levelBonusApply(p, p.level || 0);
    /* v53 — 성장의 중심은 경기마다 붙는 DS.devTick(완숙 곡선)으로 옮겼다.
       레벨업은 '보조'로 남겨, 감독 성장 성향(bias)이 어느 능력치를 밀어 주는지는 그대로 둔다. */
    if (pot - cur > 0) {
      DS.growSoft(p, best, (mode === 'reserve' ? 0.03 : 0.02));
      if (chance(mode === 'reserve' ? 0.30 : 0.20)) {
        DS.growSoft(p, weightedKey(keys, adj), 0.012);
      }
    }
    if (chance((mode === 'reserve' ? 0.20 : 0.22) + ((facBias && facBias.cap) || 0))) {
      v = p.set && p.set.cap;
      if (typeof v === 'number') { p.set.cap = clamp(v + 1, 1, 10); }
    }
    p.stats = statSheet(p);
  };

  /* 경기 EXP 계산 — 기본 EXP × 종류 배율 × 나이 배율 × 감독 EXP × (유소년 ×1.38 · 감독 유소년 배율)
     v103 — 호진님 지시 "1군 선수 육성 속도 1.5배 & 포지션별 성장 균형":
       · 기본 70 → 105 (1.5배) · 평점 보너스 55 → 60
       · 골 80 → 35 · 도움 45 → 25 — ST/공격수만 두 배씩 폭풍 성장하던 편중을 끊는다
       · 무실점(클린시트)이면 수비수(DF)·골키퍼(GK)에게 +40 (awardMatchExp/reserveMatch 가 알려 준다) */
  DS.EXP_BASE = 92; /* v229 — 105→92 */
  DS.EXP_RATING_K = 60;
  DS.EXP_GOAL = 35;
  DS.EXP_ASSIST = 25;
  DS.EXP_CLEANSHEET = 40;
  DS.matchExpGain = function (p, o) {
    o = o || {};
    var g = DS.growthOf(o.mgr), stage = DS.ageStage(p && p.age);
    /* v39 — 21세까지만 유소년 배율. 22세부터 youthMult = 1 (경기 EXP는 일반 선수와 동일) */
    var youth = DS.isYouthOrigin(p) && (typeof p.age !== 'number' || p.age <= (typeof o.youthAgeMax === 'number' ? o.youthAgeMax : DS.YOUTH_AGE_MAX));
    var base = typeof o.base === 'number' ? o.base : DS.EXP_BASE;
    var rating = typeof o.rating === 'number' ? o.rating : 6;
    var goals = o.goals || 0, assists = o.assists || 0;
    var grp = (POS[p.pos] && POS[p.pos].group) || 'MF';
    var cs = (o.cleanSheet && (grp === 'DF' || grp === 'GK')) ? DS.EXP_CLEANSHEET : 0;
    var raw = base + Math.max(0, rating - 5.5) * DS.EXP_RATING_K + goals * DS.EXP_GOAL + assists * DS.EXP_ASSIST + cs;
    var youthMult = youth ? (DS.YOUTH_EXP_MULT * (g.youthMult || 1)) : 1;
    /* v53 — 등급별 완숙 속도: 동 ×1.00 · 은 ×1.18 · 금 ×1.38 · 레전드 ×1.75 (경기 EXP 배율) */
    var rareMult = DS.matureOf(p).mult || 1;
    var mult = (o.kindMult || 1) * stage.expMult * (g.expMult || 1) * youthMult * rareMult;
    return {
      exp: Math.max(1, Math.round(raw * mult)),
      base: Math.round(raw),
      mult: Math.round(mult * 100) / 100,
      stage: stage.key, stageName: stage.name, stageMult: stage.expMult,
      youth: youth, youthMult: Math.round(youthMult * 100) / 100, rareMult: rareMult, cleanSheet: cs,
      mgrExp: g.expMult || 1, mgrYouth: youth ? (g.youthMult || 1) : 1,
      headroom: DS.headroom(p)
    };
  };

  /* EXP 적립 + 자동 레벨업(레벨업마다 growOnLevel). 오른 레벨 수 반환 */
  DS.addExp = function (p, exp, mgr, mode, facBias) {
    if (!p || !(exp > 0)) { return 0; }
    var ups = 0, guard = 0;
    p.exp = (p.exp || 0) + Math.round(exp);
    p.expTotal = (p.expTotal || 0) + Math.round(exp);
    if (typeof p.pot !== 'number') { DS.fitPot(p, Math.min(95, Math.max(60, ratingOf(p) + 8))); }
    var pot = potOf(p), need;
    while (p.exp >= (need = DS.expToNext(p.level || 0)) && guard < 8) {
      /* v33 — 잠재력 상한. 레벨도 OVR에 반영되므로 상한에 닿으면 레벨업을 멈춘다
         (EXP는 임계값 바로 아래에서 더 쌓이지 않는다). */
      if (rawRating(p) >= pot) {
        p.exp = Math.min(p.exp, Math.max(0, need - 1));
        break;
      }
      p.exp -= need;
      p.level = (p.level || 0) + 1;
      DS.growOnLevel(p, mgr, mode, facBias);
      ups++; guard++;
    }
    return ups;
  };

  /* v39 — 정수 능력치를 소수로 부분 적용 (콤보·시설 보너스용). */
  DS.applyGain = function (p, key, n) {
    return DS.growSoft(p, key, n);
  };
  /* v39 — 특훈은 '레벨 +1' 대신 훈련 EXP를 준다.
     예전에는 doTrain() 한 번에 레벨이 하나씩 올라, 경기 EXP와 상관없이 돈만 있으면
     한 시즌 안에 잠재 상한을 찍었다. 지금은 다음 레벨 요구치의 일부를 훈련 EXP로 준다.
     v39b — 0.35 → 0.04. 돈으로 레벨을 사는 비중을 크게 줄여, 특훈은 '보조'이고
        성장의 중심은 출전(경기 EXP)이 되게 했다. 10회/시즌 특훈이 개발 기간을 약 1.6배 앞당긴다. */
  DS.TRAIN_EXP_SHARE = 0.04;
  DS.trainExpGain = function (p) {
    var lv = (p && p.level) || 0;
    return Math.max(80, Math.round(DS.expToNext(lv) * DS.TRAIN_EXP_SHARE));
  };

  /* ── v23 — 2군 경기 시뮬레이션 (리그 라운드마다 1회) ──
     아카데미 유망주들이 상대 구단 2군과 한 경기를 치르고 평점·골·도움·EXP를 받는다. */
  /* v103 — 1군 기본 EXP 가 105 로 오르며 2군도 같은 기본값을 쓴다(2군 ×1.20 관계 유지). */
  var RESERVE_EXP_BASE = 92; /* v229 */
  DS.RESERVE_EXP_BASE = RESERVE_EXP_BASE;
  /* 2군은 1군 리그와 같은 공식이되 경기 수준이 낮다
     v102 — 0.50 → 1.20. 호진님 제보: "유소년 성장치. 1군에 올리는것보다 2군에서 크는게 더 빠르지?"
        → 2군(U-18)에서 뛰는 유망주가 1군 주전보다 경험치를 20% 더 받는다(1군 1.0 대비 1.2배).
        유소년 배율(DS.YOUTH_EXP_MULT ×1.38, 21세까지)까지 붙으면 10대 유망주는 2군에서 가장 빨리 큰다. */
  DS.RESERVE_KIND_MULT = 1.20;
  /* v133 — U-18 2군 득점 폭주 완화(단단 제보: 38경기 득점왕 75골).
     팀 득점 기대를 1.2~1.5골/경기로 내리고(1.35 → 1.05 · 지수 1.9 → 1.55 · 상한 4.2 → 3.0),
     한 경기 4골을 넘기지 않는다. 38경기 득점왕이 15~28골대에 들어온다. */
  function reserveGoals(atk, def) {
    var e = clamp(1.05 * Math.pow(atk / Math.max(35, def), 1.55), 0.20, 3.0), g = 0, i;
    for (i = 0; i < 7; i++) { if (Math.random() < e / 7) { g++; } }
    return Math.min(4, g);
  }
  function posWeightForGoal(pos) {
    var grp = (POS[pos] && POS[pos].group) || 'MF';
    if (pos === 'GK') { return 0.02; }
    if (grp === 'FW') { return 3.2; }
    if (grp === 'MF') { return 1.4; }
    return 0.5;
  }
  DS.reservePower = function (list) {
    var i, sum = 0;
    if (!list || !list.length) { return 45; }
    for (i = 0; i < list.length; i++) { sum += ratingOf(list[i]); }
    /* 참가 인원이 적으면 아카데미 잔여 인원이 메우는 셈으로 본다 */
    var avg = sum / list.length;
    return clamp(Math.round(avg + 4 - Math.max(0, 3 - list.length) * 2), 35, 95);
  };
  DS.reserveMatch = function (list, opp, mgr, opts) {
    opts = opts || {};
    var out = { rows: [], gf: 0, ga: 0, opp: opp, power: 0 };
    if (!list || !list.length) { return out; }
    var power = DS.reservePower(list);
    out.power = power;
    var oppPower = opp && typeof opp.strength === 'number' ? opp.strength : 55;
    var gf = reserveGoals(power, oppPower), ga = reserveGoals(oppPower, power), i, j;
    out.gf = gf; out.ga = ga;
    var goals = {}, assists = {}, w = [], tot = 0, picker;
    for (i = 0; i < list.length; i++) { w.push(posWeightForGoal(list[i].pos)); tot += w[i]; goals[list[i].id] = 0; assists[list[i].id] = 0; }
    /* v133 — 득점 배분: 2군에 등록된 유망주가 팀 득점을 전부 가져가지 않는다.
       등록 인원이 적을수록 '아카데미 잔여 인원'이 득점하는 몫이 커진다(1명 35% · 3명 61% · 6명 이상 72%).
       이것이 38경기 75골 폭주를 막는 핵심 — 한 명이 팀 득점을 독식하지 않는다. */
    var mine = clamp(0.22 + 0.13 * list.length, 0.22, 0.72);
    for (j = 0; j < gf; j++) {
      if (Math.random() > mine) { continue; }
      var r = Math.random() * tot, sc = 0;
      for (i = 0; i < list.length; i++) { r -= w[i]; if (r <= 0) { sc = i; break; } }
      picker = list[sc] || list[0];
      goals[picker.id] = (goals[picker.id] || 0) + 1;
      if (list.length > 1 && Math.random() < 0.72) {
        var a = list[Math.floor(Math.random() * list.length)];
        if (a.id !== picker.id) { assists[a.id] = (assists[a.id] || 0) + 1; }
      }
    }
    for (i = 0; i < list.length; i++) {
      var p = list[i];
      var gl = goals[p.id] || 0, as = assists[p.id] || 0;
      var ovrFrom = ratingOf(p);
      var rating = clamp(6.05 + (ovrFrom - oppPower) / 22 + (Math.random() - 0.5) * 1.7 +
        gl * 0.35 + as * 0.22 + (gf > ga ? 0.25 : (gf < ga ? -0.2 : 0)), 4.2, 9.8);
      rating = Math.round(rating * 10) / 10;
      var calc = DS.matchExpGain(p, {
        rating: rating, goals: gl, assists: as, base: RESERVE_EXP_BASE, kindMult: DS.RESERVE_KIND_MULT, mgr: mgr,
        cleanSheet: ga === 0, youthAgeMax: opts.youthAgeMax
      });
      /* v103 — 골 가중치가 80→35 로 줄고 클린시트 보너스가 들어와, 수비수·골키퍼를 1.45~1.5배로
         뻥튀기하던 보정은 1.06~1.10 으로 낮춘다(1군과 같은 포지션 균형). */
      var grp = (POS[p.pos] && POS[p.pos].group) || 'MF';
      var posK = p.pos === 'GK' ? 1.10 : (grp === 'DF' ? 1.08 : (grp === 'MF' ? 1.02 : 1));
      var expGain = Math.max(1, Math.round(calc.exp * posK * (typeof opts.expK === 'number' ? opts.expK : 1)));
      var ups = DS.addExp(p, expGain, mgr, 'reserve');
      /* v53 — 2군 경기에도 완숙 곡선 성장이 붙는다(아카데미 2~3시즌도 의미 있는 시간) */
      DS.devTick(p, { play: 0.92 });
      p.apps = (p.apps || 0) + 1;
      p.goals = (p.goals || 0) + gl;
      p.assists = (p.assists || 0) + as;
      out.rows.push({
        id: p.id, name: p.name, pos: p.pos, rating: rating, goals: gl, assists: as,
        exp: expGain, mult: calc.mult, levels: ups, level: p.level || 0,
        expLeft: Math.round(p.exp || 0), need: DS.expToNext(p.level || 0),
        ovrFrom: ovrFrom, ovrTo: ratingOf(p), youth: calc.youth
      });
    }
    out.rows.sort(function (a, b) { return (b.levels - a.levels) || (b.rating - a.rating); });
    return out;
  };

  /* ═══════════════════════════════════════════════════════════════════════
     v80 — 베테랑(30세 이상) 3대 활용 시스템 · 데이터 층
       호진님 선택: "4. 1~3번 전부 조합해서 넣기"
         ① 플레잉 코치(1군 등록이면 자동 발동) — 슬럼프 방어 · 유망주 EXP
         ② 노련미 각성 — **주력·체력·피지컬은 확실히 감소**, 패스·시야·자리선정은 유지·상승
         ③ 은퇴 전직 3종(전담 코치 · 수석 스카우터 · 아카데미 감독) + 고별전
       호진님 추가 지시: "체력도 줄여 피지컬도" — 30세부터 스피드·파워·지구력·몸싸움이 빠지고,
       그 대신 노련미(패스·시야 pas / 자리선정 def)가 시즌마다 조금씩 쌓인다.
       그래서 풀타임 주전보다 후반 조커 · 플레잉 코치 · 전직 루트가 빛난다.
     ═══════════════════════════════════════════════════════════════════════ */
  var VET = {
    age: 30,            /* 베테랑 기준 나이 */
    young: 23,          /* 베테랑에게 배우는 유망주 기준(이하) */
    formGuard1: 3,      /* 플레잉 코치 1명 — 슬럼프 방어 +3 */
    formGuard2: 4,      /* 2명 이상 — +4 */
    expYoung1: 0.15,    /* 함께 뛴 유망주 경기 EXP +15% */
    expYoung2: 0.20,
    expYoung3: 0.25,    /* 같은 포지션군 · 3명 이상이면 최대 +25% */
    nousStep: 2,        /* 노련미 각성 1회 = 세부 스탯 +2 (최대 5회 = +10) */
    nousMax: 5,
    jokerMinute: 60,    /* 후반 조커 기준 */
    jokerStam: 82       /* 노련한 경기 조율 — 투입 시 체력을 여기까지 메운다 */
  };
  DS.VET = VET;
  DS.isVeteran = function (p, age) {
    return !!(p && (p.age || 0) >= (age || VET.age));
  };
  DS.isYoungster = function (p, age) {
    return !!(p && (p.age || 0) > 0 && (p.age || 0) <= (age || VET.young));
  };
  /* 노련미 각성 — 저장된 p.vet.aw(각성 횟수)로 세부 스탯 보너스를 돌려준다.
     필드: 패스·시야(pas) + 자리선정(def) · GK: 위치선정(pos) + 킥·배급(kck) */
  DS.veteranNousBonus = function (p) {
    if (!p) { return null; }
    var b = p.vet && p.vet.b;
    if (b && typeof b === 'object') {
      var out = {}, has = false, k;
      for (k in b) {
        if (b.hasOwnProperty(k) && b[k]) { out[k] = Math.round(b[k] * 10) / 10; has = true; }
      }
      if (has) { return out; }
    }
    var aw = (p.vet && typeof p.vet.aw === 'number') ? Math.min(VET.nousMax, p.vet.aw) : 0;
    if (aw <= 0) { return null; }
    var n = aw * VET.nousStep;
    if (p.pos === 'GK') { return { pos: n, kck: Math.round(n * 0.7) }; }
    return { pas: n, def: Math.round(n * 0.8) };
  };
  /* 플레잉 코치 요약 — 1군(선발+벤치) 명단을 넘기면 자동 효과를 계산한다 */
  DS.playingCoachOf = function (list) {
    var vets = [], groups = {}, i, p, sig = [];
    list = list || [];
    for (i = 0; i < list.length; i++) {
      p = list[i];
      if (!p || !DS.isVeteran(p)) { continue; }
      vets.push(p);
      if (DS.coachPosGroup) { groups[DS.coachPosGroup(p.pos)] = 1; }
    }
    var n = vets.length;
    for (i = 0; i < vets.length; i++) { sig.push(vets[i].id + ':' + vets[i].age); }
    return {
      n: n, vets: vets, groups: groups,
      formGuard: n === 0 ? 0 : (n >= 2 ? VET.formGuard2 : VET.formGuard1),
      expBonus: n === 0 ? 0 : (n >= 3 ? VET.expYoung3 : (n >= 2 ? VET.expYoung2 : VET.expYoung1)),
      morale: n === 0 ? 0 : Math.min(2, n),
      key: sig.join('|')
    };
  };
  /* 유망주 EXP 배율 — 같은 포지션군 베테랑이 있으면 최대치, 함께 뛰기만 해도 기본치 */
  DS.veteranExpMult = function (p, coach) {
    if (!p || !coach || !coach.n || !DS.isYoungster(p)) { return 1; }
    var same = DS.coachPosGroup && coach.groups[DS.coachPosGroup(p.pos)];
    var b = same ? Math.min(VET.expYoung3, coach.expBonus + 0.05) : coach.expBonus;
    return Math.round((1 + b) * 100) / 100;
  };
  /* 노련미 각성 태그 — 화면 표시용 */
  DS.veteranTag = function (p) {
    if (!p || !DS.isVeteran(p)) { return null; }
    var aw = (p.vet && p.vet.aw) || 0;
    if (!aw) {
      /* v140 — 플레잉 코치를 감췄을 때는 베테랑 소개만 남긴다 */
      var coachOn = !(DS.FEATURES && DS.FEATURES.morale === false);
      return { name: '베테랑', icon: '🎖', line: coachOn ? '30세 이상 — 플레잉 코치 효과가 발동합니다' : '30세 이상 — 경기 지능으로 후반을 버팁니다' };
    }
    var vb = DS.veteranNousBonus(p) || {};
    return {
      name: '노련미 각성 ' + aw + '단계', icon: '🧠',
      line: '패스·시야 +' + (vb.pas || vb.pos || 0) + ' · 자리선정 +' + (vb.def || vb.kck || 0) +
        ' — 주력·체력은 나이만큼 빠졌지만 경기 지능은 살아 있습니다'
    };
  };
  /* 시즌 전환 — 30세 이상 베테랑의 노화. 32세 이상 기존 하락보다 한 단계 넓고,
     피지컬(스피드·파워·지구력·몸싸움)은 확실히 빠지고 노련미는 오른다. */
  DS.veteranSeasonAging = function (p) {
    if (!p || (p.age || 0) < VET.age) { return null; }
    var age = p.age || 0;
    var before = ratingOf(p);
    var st0 = (typeof p.stamina === 'number') ? p.stamina : 6;
    var tg0 = (typeof p.tough === 'number') ? p.tough : 5;
    var lost = [], gained = [];
    var beforeSub = subStats(p);          /* 노화 전 세부 스탯 — 노련미가 이 수준을 지킨다 */
    /* v88 — ① 피지컬: 30~34는 스피드·파워 **각 -1 고정**, 35+만 각 -2.
       v87까지는 32~34에서 스피드가 랜덤 -1~2에 파워까지 확률로 빠져 30대 주전이 두 시즌 만에
       OVR -10까지 추락했다(문태오 67→57 · 서정우 54→44 · 권하준 68→62). 하락 폭을 고정·축소한다.
       v132 — 그 고정값도 OVR 로는 -3(30~34) ~ -9(35+) 였다(rawRating ×7.2).
       33세 주전이 한 시즌에 OVR -10~-12(경기당 노쇠 틱 + 시즌 전환)로 사라져
       문서·v88 의도(시즌 -1~2)와 5~6배 어긋났다. → 소수 누적(declineSoft)으로
       시즌 전환 피지컬 손실을 -0.8(33~34) / -1.4(35+) OVR 로 맞춘다. */
    var ds = age >= 35 ? 0.30 : 0.18;
    DS.declineSoft(p, 's', ds);
    DS.declineSoft(p, 'p', ds);
    var dsTxt = (Math.round(ds * 100) / 100).toFixed(2).replace(/0$/, '');
    lost.push('스피드 -' + dsTxt + ' · 파워 -' + dsTxt);
    /* ② 체력·몸싸움 — "체력도 줄여 피지컬도" (30~34는 확률을 낮춰 OVR 급락을 막는다) */
    if (chance(age >= 35 ? 0.85 : 0.35)) {
      p.stamina = clamp(st0 - 1, 1, 10);
      if (p.stamina < st0) { lost.push('지구력 -' + (st0 - p.stamina)); }
    }
    if (chance(age >= 34 ? 0.5 : 0.15)) {
      p.tough = clamp(tg0 - 1, 1, 10);
      if (p.tough < tg0) { lost.push('몸싸움 -' + (tg0 - p.tough)); }
    }
    /* ③ 노련미 각성 — 30·32·34·36… 짝수 나이마다 한 단계 (최대 5단계) */
    if (!p.vet || typeof p.vet !== 'object') { p.vet = { aw: 0, since: 0, log: [] }; }
    if (typeof p.vet.aw !== 'number' || isNaN(p.vet.aw)) { p.vet.aw = 0; }
    if (typeof p.vet.since !== 'number') { p.vet.since = 0; }
    if (!Array.isArray(p.vet.log)) { p.vet.log = []; }
    if (!p.vet.b || typeof p.vet.b !== 'object') { p.vet.b = {}; }
    /* ③ 노련미 각성 — 피지컬이 빠진 만큼 경기 지능을 메워 **패스·시야·자리선정은 유지, 짝수 나이엔 +1** */
    var isGKv = (p.pos === 'GK');
    var kA = isGKv ? 'pos' : 'pas', kB = isGKv ? 'kck' : 'def';
    /* 위에서 s·p·stamina·tough 를 바꿨다 — 요약 스탯(p.stats)까지 새로 계산한 뒤 다시 잰다
       (p.stats 가 옛 값이면 세부 스탯이 실제보다 높게 나와 보정이 모자란다) */
    p.stats = statSheet(p);
    var afterSub = subStats(p);
    var top = {};
    top[kA] = Math.max(0, (beforeSub[kA] || 0) - (afterSub[kA] || 0));
    top[kB] = Math.max(0, (beforeSub[kB] || 0) - (afterSub[kB] || 0));
    if (age % 2 === 0 && p.vet.aw < VET.nousMax) {
      p.vet.aw += 1;
      if (!p.vet.since) { p.vet.since = age; }
      p.vet.log.push({ age: age, aw: p.vet.aw });
      top[kA] += VET.nousStep;
      top[kB] += VET.nousStep;
    }
    var bk, any = false, addA = 0, addB = 0;
    for (bk in top) {
      if (!top.hasOwnProperty(bk)) { continue; }
      var add = Math.round(top[bk] * 10) / 10;
      if (add > 0) {
        p.vet.b[bk] = Math.min(30, Math.round(((p.vet.b[bk] || 0) + add) * 10) / 10);
        any = true;
        if (bk === kA) { addA = add; }
        if (bk === kB) { addB = add; }
      }
    }
    /* v132 — '이번 시즌 늘어난 값'을 보여 준다. 예전에는 누적치(vet.b)를 그대로 적어
       "자리선정 +16"처럼 한 시즌에 오른 것처럼 보이는 과장 표기가 됐다. */
    if (any) {
      if (addA) { gained.push((isGKv ? '위치선정' : '패스·시야') + ' +' + addA); }
      if (addB) { gained.push((isGKv ? '킥·배급' : '자리선정') + ' +' + addB); }
    }
    p.stats = statSheet(p);
    if (!lost.length && !gained.length) { return null; }
    return {
      id: p.id, name: p.name, age: age, ovrFrom: before, ovrTo: ratingOf(p),
      lost: lost.join(' · '), gained: gained.join(' · '),
      text: lost.join(' · ') + (gained.length ? ' / ' + gained.join(' · ') : ''),
      vet: true
    };
  };

  /* 32세 이상 — 시즌 전환마다 피지컬(스피드·파워)이 -1~-2 하락. 파생 스피드가 40 아래로 내려가지 않게 하한을 둔다. */
  DS.declinePhysical = function (p) {
    if (!p || (p.age || 0) < 32) { return null; }
    var before = ratingOf(p), s0 = p.s || 1, p0 = p.p || 1, lost = [];
    var ds = 1 + (chance(0.5) ? 1 : 0);
    p.s = clamp(s0 - ds, 2, 10);
    if (chance(0.65)) { p.p = clamp(p0 - 1, 2, 10); }
    if (p.s < s0) { lost.push('스피드 -' + (s0 - p.s)); }
    if (p.p < p0) { lost.push('파워 -' + (p0 - p.p)); }
    p.stats = statSheet(p);
    if (!lost.length) { return null; }
    return { id: p.id, name: p.name, ovrFrom: before, ovrTo: ratingOf(p), lost: lost.join(' · ') };
  };

  /* 이적료 — OVR·등급·나이·레벨. 20대 중반이 정점, 33세 이상은 급락.
     v27 — 2부→1부로 올라가는 성장 구간(OVR 57~87)의 몸값을 최대 10%까지 부드럽게 낮춘다.
       2부 시즌 수입(약 1.9만)으로 OVR 70~74 매물 1~2명을 영입할 수 있게 맞추고,
       최상위(레전드 88+) 가격은 그대로 둬 1부 경제를 흔들지 않는다. */
  /* v84 — 나이 곡선: "어릴수록 오래 쓰니까 더 비싸다"가 한눈에 보이게 연차별로 촘촘히.
     18세 1.82 → 20세 1.62 → 23세 1.36 → 26세 1.10 → 29세 0.86 → 32세 0.56 → 34세+ 0.34.
     (v83까지는 1.4/1.28/1.14/1.0/0.74/0.46 — 20대 초중반 차이가 2~4%뿐이라 체감이 안 됐다) */
  var AGE_VALUE_K = [1.55, 1.50, 1.44, 1.38, 1.32, 1.26, 1.20, 1.15, 1.10, 1.02, 0.94, 0.86, 0.78, 0.70, 0.56, 0.46];   /* v230 — 젊은 쪽 배수 완화(18세 1.82→1.55): 저OVR 유망주가 고OVR 전성기보다 비싸 보이는 역전 축소 */
  DS.ageValueK = function (age) {
    age = age || 26;
    if (age <= 18) { return AGE_VALUE_K[0]; }
    if (age >= 34) { return 0.34; }
    return AGE_VALUE_K[age - 18];
  };
  DS.marketValue = function (p) {
    if (!p) { return 0; }
    var ovr = Math.max(20, ratingOf(p));
    var base = Math.pow(ovr / 55, 3.1) * 4200;
    var age = p.age || 26;
    var ageK = DS.ageValueK(age);
    var rarK = { dong: 0.85, eun: 1, geum: 1.22, legend: 1.55 }[p.rarity] || 1;
    var band = 1;
    if (ovr > 56 && ovr < 88) { band = 1 - 0.10 * Math.sin(Math.PI * (ovr - 56) / 32); }
    /* v124 — 올라운더는 동급 선수보다 20% 비싸다(이적시장 영입가·내놓기·즉시 방출가에 모두 같은 잣대) */
    var arK = p.allRounder ? DS.ALLROUND_VALUE_K : 1;
    var fee = base * ageK * rarK * band * (1 + (p.level || 0) * 0.035) * arK;
    return Math.max(260, Math.round(fee / 50) * 50);
  };
  /* v124 — 올라운더 몸값 가산 */
  DS.ALLROUND_VALUE_K = 1.20;
  /* 주급 — v64: 등급(동·은·금·레전드)도 나이도 보지 않고 **순수 오버롤(OVR)** 로만 계산한다.
     v63까지는 이적료의 3.5%라 등급 배율(rarK 0.85~1.55)·나이 보정이 그대로 주급에 묻어,
     같은 능력이라도 레전드가 1.8배를 받았다. 이제 '능력치가 곧 주급'이다.
     · 곡선: (OVR/55)^3.1 — 초반은 완만하고, 80을 넘으면 가파르게 치솟는다.
     · balance(pre) 0.34: 실측 2부 리그 수입이 라운드당 1,827원이라, 이 값에서
       초반(OVR 53~65 · 18명) 1시즌 주급 ≈ 4.3만 · 수입 ≈ 6.9만 → **+2.6만 흑자**(지시 범위 +1.5~4.5만).
       OVR 85+ 18명이면 3,400원/R 로 치솟아 1부 수입(≈2,350/R)으로는 1시즌 -4만 적자 — 스쿼드 관리가 필요해진다. */
  /* v114 — 장기 밸런스: 주급 지수 3.1 → 2.2 · OVR 70 가중 1.5 → 1.10 · OVR 80+ 1.22.
     v112까지 OVR 69→70 한 점에서 주급이 1.6배(100→160)로 뛰어 **성장이 곧 파산**이었다
     (15시즌 실측: 1군 평균 OVR 65가 손익분기, 70이면 시즌 −5만). OVR 80+ 구간은 남겨
     '최상위권 유지비'라는 긴장감은 유지하되, 1부 우승급(XI 85)이 연 10만원대로 내려온다. */
  DS.WAGE_CFG = { base: 4200, exp: 2.2, fee: 0.035, pre: 0.39, min: 30 }; /* v229 — pre 0.34→0.39: 성장한 스쿼드 유지비가 자금 대비 의미를 갖게 */
  /* v88 — 주급 상위 구간 가중(1.5). v114 — 70 이상 1.10 · 80 이상 1.22 로 완만하게. */
  DS.WAGE_TOP_OVR = 70;
  DS.WAGE_TOP_MULT = 1.10;
  DS.WAGE_ELITE_OVR = 80;
  DS.WAGE_ELITE_MULT = 1.22;
  DS.WAGE_RARITY_MULT = { dong: 1, eun: 1.08, geum: 1.25, legend: 1.70 };
  DS.wageOf = function (p) {
    if (!p) { return 0; }
    var c = DS.WAGE_CFG;
    var ovr = Math.max(20, ratingOf(p));
    var raw = Math.pow(ovr / 55, c.exp) * c.base * c.fee * c.pre;
    if (ovr >= DS.WAGE_ELITE_OVR) { raw *= DS.WAGE_ELITE_MULT; }
    else if (ovr >= DS.WAGE_TOP_OVR) { raw *= DS.WAGE_TOP_MULT; }
    /* v246 — 등급 프리미엄(사용자 제안 2026-12-23): 은 ×1.08 · 금 ×1.25 · 레전드 ×1.70.
       S3까지 금카드 4~5장이 정상 흐름이라 금 프리미엄은 장당 시즌 약 800~1,100
       (OVR65~70 기준) 수준으로 초반을 깨지 않고, 후반 금·레전드 다수 보유 시
       선수단 주급 자체가 후반 싱크가 된다. 오픈 특별 카드는 프리미엄 면제. */
    if (!p.openLegend) { raw *= DS.WAGE_RARITY_MULT[p.rarity] || 1; }
    return Math.max(c.min, Math.round(raw / 10) * 10);
  };
  /* 1군 선수단(선발 11 + 벤치 7) 라운드당 주급 합계.
     리스트를 주지 않으면 '지금 이 세이브의 1군'을 game 이 넘겨 준다(아래 totalWageOf). */
  DS.totalWage = function (list) {
    if (!list || !list.length) { return 0; }
    var i, sum = 0;
    for (i = 0; i < list.length; i++) { if (list[i]) { sum += DS.wageOf(list[i]); } }
    return sum;
  };
  /* 라운드마다 같은 목록이 보이도록 고정 시드 난수 */
  function seedRnd(seed) {
    var s = (seed | 0) % 2147483647;
    if (s <= 0) { s += 2147483646; }
    return function () { s = (s * 16807) % 2147483647; return (s - 1) / 2147483646; };
  }
  DS.seedRnd = seedRnd;

  /* ═════════════ v168 ① — 1부 승격 뒤 '요요'(승격 → 즉시 강등) 완화 ═════════════
     호진님 지시: "1부 승격 시 이적시장 매물 OVR 상한을 82~86까지 완화".
     · 2부 창은 종전 그대로(등급 추첨 그대로 · 흔한 매물은 OVR 60~79).
     · 1부 창에서는 매물 8명 중 마지막 2명을 **OVR 82~86 즉시전력**으로 만든다.
       (기본기 s·t·p 를 8~9로 직접 잡아 만들기 때문에 표시 OVR과 경기 판정 능력이 같이 오른다
        — 레벨만 올려 OVR을 채우는 방식은 화면 숫자만 커지고 경기력은 그대로다.)
     · 등급·나이·잠재·주급·몸값·롤은 다른 매물과 같은 규칙을 그대로 지난다(경제 구조 불변). */
  DS.V168 = { mktEliteN: 2, mktEliteMin: 82, mktEliteMax: 86, condK: 12 };
  /* v168 ② — 팀 컨디션 → 실전 전력 보정.
     v167까지 화면의 '전력'은 컨디션을 보지 않아, 체력이 바닥인 팀도 새 팀과 같은 숫자를 보여 줬다
     (경기 엔진은 shot 정확도에 formOf 를 곱해 실제로는 더 약하게 뛰었다).
     이제 **화면에 보이는 '실전 전력'과 경기 powerGap 이 같은 함수**를 읽는다:
       실전 전력 = 전력 + round((formOf(컨디션) − 1) × 12)
       컨디션 80 = 0 · 100 = +0.3 · 60 = −0.8 · 30 = −1.9 (최대 ±3)
     formOf 곡선은 v88 이후 쓰던 것 그대로다(70 이상 완만·아래로 가파르게, 하한 0.78). */
  /* v227 ④ — 컨디션 경제 완화: 저컨디션 페널티 기울기 0.004→0.0028, 하한 0.78→0.84.
     선발 55~63에서 상시 지친 축구가 되던 곡선을 풀되, 80+ 우위는 그대로 둔다.
     DS.V227.cond227=0 이면 v226 곡선으로 되돌린다(A/B). */
  DS.V227 = { cond227: 1 };
  DS.formOf = function (cond, morale) {
    var c = (typeof cond === 'number' && isFinite(cond)) ? Math.max(0, Math.min(100, cond)) : 80;
    var m = (typeof morale === 'number' && isFinite(morale)) ? Math.max(0, Math.min(100, morale)) : 66;
    var on227 = !(DS.V227 && DS.V227.cond227 === 0);
    var f = 1;
    if (c >= 70) { f += (Math.min(c, 100) - 80) * 0.0008; }
    else { f -= (70 - c) * (on227 ? 0.0028 : 0.004); }
    f += (m - 66) * 0.0012;
    return Math.max(on227 ? 0.84 : 0.78, Math.min(1.08, f));
  };
  DS.condAdjPower = function (cond) {
    var k = (DS.V168 && DS.V168.condK) || 12;
    var a = (DS.formOf(cond, 66) - 1) * k;
    a = Math.max(-3, Math.min(3, a));
    return Math.round(a * 10) / 10;
  };
  function mkEliteListing(R) {
    var keys = ['s', 't', 'p'], k, n = 0, p, ovr;
    p = makePlayer({ rarity: 'geum', s: 8, t: 8, p: 8, age: 21 + Math.floor(R() * 8) });
    /* 만든 그대로가 82~86 이 되도록 기준기(8/8/8)에서 한 칸씩만 민다 */
    p.stats = statSheet(p);
    ovr = ratingOf(p);
    while (ovr < DS.V168.mktEliteMin && n++ < 30) {
      k = keys[Math.floor(R() * 3)];
      if (p[k] < 10) { p[k] = p[k] + 1; } else if (p.s >= 10 && p.t >= 10 && p.p >= 10) { break; }
      p.stats = statSheet(p); ovr = ratingOf(p);
    }
    n = 0;
    var k0 = 0, hit2, q2;
    while (ovr > DS.V168.mktEliteMax && n++ < 30) {
      /* v169 ④ — 6 을 만나면 **break 로 끝내지 않고** 다른 스탯을 고른다.
         v168 까지는 뽑힌 스탯이 6 이면 루프가 끝나 OVR 하향이 중단돼
         1부 elite 매물이 87~90 까지 솟았다(실측 2,000건 중 21건 · 1.05% —
         지시서의 '1.2% · 87~88' 관측과 같은 자리). 깎을 수 있는 스탯을 반드시 찾도록
         시작 칸을 돌려 가며 세 번 확인한다(세 스탯이 모두 6 이면 자연 종료). */
      hit2 = -1;
      for (q2 = 0; q2 < 3; q2++) {
        k = keys[(k0 + q2) % 3];
        if (p[k] > 6) { hit2 = q2; break; }
      }
      if (hit2 < 0) { break; }
      k = keys[(k0 + hit2) % 3];
      p[k] = p[k] - 1;
      k0 = (k0 + hit2 + 1) % 3;
      p.stats = statSheet(p); ovr = ratingOf(p);
    }
    /* 잠재는 금 등급 고정값(89) 위로 — 지금 OVR보다 낮게 잡히지 않는다 */
    DS.fitPot(p, Math.max(ratingOf(p) + 3, 84));
    return p;
  }
  /* 이적시장 매물 — 라운드·시즌 시드로 고정. 라운드가 바뀌면 새 매물이 올라온다. */
  DS.makeMarketListings = function (count, seed, opts) {
    opts = opts || {};
    var R = seedRnd((seed || 1) * 7919 + 13);
    var out = [], i, p, rarity, roll, age, fee, from;
    var teams = DS.TEAMS.length ? DS.TEAMS : [{ name: '자유계약', short: 'FA' }];
    var div1 = (opts.div === 1);
    /* v235 — 스카우트실 갈래: opts.eliteN(특급 매물 수)·opts.legendK(레전드 등장 배율). 없으면 기존값. */
    var eN = div1 ? Math.min(count, (typeof opts.eliteN === 'number' ? opts.eliteN : DS.V168.mktEliteN)) : 0;
    var legendK = (typeof opts.legendK === 'number' && opts.legendK > 0) ? opts.legendK : 1;
    for (i = 0; i < count; i++) {
      roll = R();
      rarity = roll < 0.30 ? 'dong' : (roll < 0.72 ? 'eun' : (roll < 1 - 0.04 * legendK ? 'geum' : 'legend'));
      var elite = (i >= count - eN);
      p = elite ? mkEliteListing(R) : makePlayer({ rarity: rarity });
      age = elite ? p.age : (18 + Math.floor(R() * 17));
      p.age = age;
      /* v84 — 매물 11%는 올라운더(5개 포지션 적성 8~9). 세이브 시드 난수로 고정 */
      if (!elite && age >= 19 && R() < 0.11) {
        DS.applyAllRounder(p, DS.allRounderSet(p.pos).key);
        p.age = age;
      }
      /* 어린 선수는 현재 능력치를 낮춰 잠재 성장 여지를 만든다 (v168 — 1부 즉시전력은 그대로 둔다) */
      if (!elite && age <= 21) {
        p.s = clamp(p.s - 1, 1, 10); p.t = clamp(p.t - 1, 1, 10); p.p = clamp(p.p - 1, 1, 10);
        p.stats = statSheet(p);
      }
      /* v84 — 랜덤 편차 ±34% → ±6%. 나이 차이(연차 4~8%)가 편차에 묻혀
         29세가 20세보다 비싸게 뜨던 역전을 없앤다. */
      fee = Math.round(DS.marketValue(p) * (0.94 + R() * 0.12) / 50) * 50;
      /* v39 — 매물도 잠재를 달고 나온다 (나이 어릴수록 여유가 크다 · 등급별 하한 적용)
         v168 — 1부 즉시전력은 mkEliteListing 에서 이미 잠재를 맞춰 두었다(덮지 않는다) */
      if (!elite) { DS.fitPot(p, DS.ratingOf(p) + (age <= 21 ? 12 : (age <= 24 ? 9 : (age <= 28 ? 6 : 3)))); }
      from = teams[Math.floor(R() * teams.length)];
      /* v23 — 매물도 포지션·등급에 맞는 롤을 달고 나온다 */
      if (!p.role) { p.role = DS.pickRoleFor(p); }
      if (p.role && DS.ensureRoleBonus) { DS.ensureRoleBonus(p); }   /* v57 — 롤 상승치(공격·수비·세부)도 함께 */
      out.push({
        id: p.id, player: p, fee: Math.max(300, fee),
        wage: DS.wageOf(p), fromId: from.id || 'fa', fromName: from.short || from.name,
        round: opts.round || 0, sold: false,
        elite: !!elite        /* v168 ① — 1부 창의 '82~86 즉시전력' 매물 표식(검수·표시용) */
      });
      DS.assignUniquePics([p]);
    }
    return out;
  };

  /* 유소년 후보 — 15~18세. v23부터는 2군 로테이션급(OVR 55~62)에서 출발해
     2군 출전으로 2시즌에 걸쳐 1군 전력(OVR 74~78+)까지 자란다.
     v140 — 잠재는 등급 고정값으로 통일했다(동 69 · 은 79 · 금 89 · 레전드 100).
       추첨은 '등급'만 정하고, 잠재는 그 등급의 고정값이 된다.
       준수한 68% · 특급 27% · 원더키드 5% (일반 유망주는 확률 0 — 옛 세이브 표시용) */
  DS.YOUTH_POT_MIN = 79;
  DS.YOUTH_POT_MAX = 100;
  /* v54 — 유소년은 **최소 은 등급 이상**만 들어온다. 유저 지시: "그래도 유소년에는 동으로 들어오는 건
     좀 그런 것 같아" + "유소년이 1년에 3명씩 뽑히면 10년이면 30명이라는 얘긴데, 그러면 이적 시장이
     필요 없어지지 않나?". 동(69) 구간은 확률 0으로 닫고(옛 세이브 표시용으로만 남김),
     은 68% · 금 27% · 레전드 5%로 뽑는다 → 유소년은 '원석·자금줄', 이적시장은 '즉시전력·땜빵'. */
  DS.YOUTH_POT_TIERS = [
    { key: 'normal',    name: '일반 유망주',   min: 69, max: 69, pct: 0,  color: '#7d8b99', stars: 2, legacy: true },
    { key: 'good',      name: '준수한 유망주', min: 79, max: 79, pct: 68, color: '#2f8f62', stars: 3 },
    { key: 'elite',     name: '특급 유망주',   min: 89, max: 89, pct: 27, color: '#c1911b', stars: 4 },
    { key: 'wonderkid', name: '초특급 원더키드', min: 100, max: 100, pct: 5, color: '#8248bf', stars: 5 }
  ];
  /* 구간 확률 추첨 → 고정 잠재. rnd 를 넘기면 QA·재현용으로 쓸 수 있다. */
  DS.rollYouthPot = function (rnd) {
    var r = typeof rnd === 'number' ? rnd : Math.random();
    var list = DS.YOUTH_POT_TIERS, acc = 0, i, t;
    if (!(r >= 0 && r < 1)) { r = Math.random(); }
    for (i = 0; i < list.length; i++) {
      t = list[i];
      acc += t.pct / 100;
      if (r < acc || i === list.length - 1) {
        return t.min;
      }
    }
    return DS.YOUTH_POT_MIN;
  };
  /* 잠재력 → 구간 정보(별·이름·색). v140 — 고정값이라 임계값으로 고른다
     (옛 세이브의 70~92 잠재도 가장 가까운 등급으로 정합). */
  DS.youthPotTier = function (pot) {
    var list = DS.YOUTH_POT_TIERS;
    pot = typeof pot === 'number' ? pot : DS.YOUTH_POT_MIN;
    if (pot >= 100) { return list[3]; }
    if (pot >= 89) { return list[2]; }
    if (pot >= 79) { return list[1]; }
    return list[0];
  };
  /* v26c — 잠재 구간과 등급을 1:1로 묶는다.
       70~78 일반 유망주 → 동 · 79~84 준수한 유망주 → 은
       85~88 특급 유망주 → 금 · 89~92 초특급 원더키드 → 레전드
     예전에는 등급(동/은)과 잠재(70~92)를 따로 굴려 '동인데 잠재 84' 같은
     불일치가 나왔다. 이제 잠재를 먼저 뽑고 그 구간에서 등급을 정한다. */
  DS.YOUTH_RARITY = { normal: 'dong', good: 'eun', elite: 'geum', wonderkid: 'legend' };
  DS.YOUTH_MIN_RARITY = 'eun';
  DS.youthRarityForPot = function (pot) {
    var t = DS.youthPotTier(pot);
    return DS.YOUTH_RARITY[t.key] || 'dong';
  };
  DS.makeYouthProspect = function (opts) {
    opts = opts || {};
    var pot = opts.pot || DS.rollYouthPot();
    var tier = DS.youthPotTier(pot);
    var rarity = opts.rarity || DS.youthRarityForPot(pot);
    var p = makePlayer({ rarity: rarity });
    p.age = opts.age || (15 + Math.floor(Math.random() * 4));
    var keys = ['s', 't', 'p'], i;
    for (i = 0; i < 3; i++) { p[keys[i]] = clamp(4 + Math.floor(Math.random() * 3), 3, 7); }
    /* 초기 OVR을 55~62로 고정 — 포지션 가중치에 따라 조금씩 다르다 (v88: 공용 함수로 분리) */
    DS.capYouthStartOvr(p);
    p.level = 0;
    p.exp = 0;
    /* v140 — 잠재는 등급 고정값(동 69 · 은 79 · 금 89 · 레전드 100).
       옛 구간값이 넘어와도 고정값으로 맞추고, 현 OVR보다 낮게 잡히지는 않는다. */
    p.pot = Math.max(POT_FIXED[rarity] || pot, rawRating(p));
    p.potTier = DS.youthPotTier(p.pot).key;
    p.youth = true;
    p.originYouth = true;
    /* v84 — 유소년 10%는 올라운더(주 포지션 9 + 4곳 8~9, 양발) */
    if (!opts.noAllRounder && Math.random() < 0.10) { DS.applyAllRounder(p, DS.allRounderSet(p.pos).key); }
    p.stats = statSheet(p);
    DS.assignUniquePics([p]);
    return p;
  };
  /* v88 — 유소년 '시작 OVR' 구간. 인테이크와 (미육성) 1군 승격에서 이 범위로 맞춘다.
     잠재(79~92 · 은68/금27/레전드5%)는 그대로 — 즉시전력은 이적시장, 유소년은 키워 쓰는 맛.
     호진님 지시: "유소년 인테이크/승격 시 시작 OVR이 70 가까이 너무 높게 뜨는 경우만 눌러서 55~62 수준에서 출발". */
  DS.YOUTH_START_OVR = { min: 55, max: 62 };
  DS.capYouthStartOvr = function (p) {
    if (!p) { return p; }
    var lo = DS.YOUTH_START_OVR.min, hi = DS.YOUTH_START_OVR.max;
    var keys = ['s', 't', 'p'], k, ovr, guard = 0;
    for (guard = 0; guard < 40; guard++) {
      ovr = ratingOf(p);
      if (ovr <= hi && ovr >= lo) { break; }
      k = keys[Math.floor(Math.random() * 3)];
      p[k] = clamp((p[k] || 1) + (ovr > hi ? -1 : 1), 2, 10);
    }
    p.stats = statSheet(p);
    return p;
  };
  /* 잠재력 대비 성장 여유 (0~1) */
  DS.headroom = function (p) {
    if (!p || !p.pot) { return 0; }
    var cur = ratingOf(p);
    return clamp((p.pot - cur) / 40, 0, 1);
  };

  /* ─────────────────────────  구단 시설  ───────────────────────── */
  var FACILITIES = [
    {
      key: 'training', name: '미니 연습장', icon: 'training',
      desc: '훈련 효과 +{v}%', target: '훈련 효과',
      base: 1400, grow: 1.55,
      effect: function (lv) { return lv * 8; },
      unit: '%'
    },
    {
      key: 'medical', name: '메디컬룸', icon: 'medical',
      desc: '경기 후 컨디션 회복 +{v} (경기 소모 -5~16 · 승/무/패 차등)', target: '컨디션 회복',
      base: 1200, grow: 1.5,
      effect: function (lv) { return lv * 2; },
      unit: ''
    },
    {
      key: 'shop', name: '굿즈샵', icon: 'shop',
      desc: '경기 부수입 +{v}', target: '경기 부수입',
      base: 1600, grow: 1.52,
      effect: function (lv) { return lv * 70; },
      unit: ''
    },
    {
      key: 'fanclub', name: '팬클럽', icon: 'fanclub',
      desc: '승리 시 팬 +{v}%', target: '팬 증가',
      base: 1500, grow: 1.5,
      effect: function (lv) { return lv * 12; },
      unit: '%'
    },
    {
      key: 'cafe', name: '카페테리아', icon: 'cafe',
      desc: '팀 폼 +{v}', target: '팀 폼',
      base: 1100, grow: 1.48,
      effect: function (lv) { return lv * 3; },
      unit: ''
    },
    /* v42 — 유소년 아카데미(구단 시설로 승격). 레전드 코치 배치 슬롯과 유망주 잠재 보정을 맡는다. */
    {
      key: 'academy', name: '유소년 아카데미', icon: 'academy',
      desc: '유소년 성장 +{v}% · 코치 슬롯', target: '유소년 성장',
      base: 1800, grow: 1.58,
      effect: function (lv) { return lv * 4; },
      unit: '%'
    }
  ];
  DS.FACILITIES = FACILITIES;
  /* v42 — 클럽하우스 시설 레벨 상한 Lv.5 → Lv.10.
     Lv.1~5는 금화만으로, Lv.6~10(마스터 구간)은 구단 명성 티어가 함께 열려야 한다.
     (한 번의 금화 올인으로 시설이 끝나지 않고, 명성이라는 장기 목표와 묶인다) */
  DS.FAC_LV_MAX = 10;
  DS.FAC_MASTER_TIER = { 6: 2, 7: 2, 8: 3, 9: 3, 10: 4 };   /* 목표 레벨 → 필요한 명성 티어 Lv */
  DS.facilityOf = function (key) {
    var i;
    for (i = 0; i < FACILITIES.length; i++) { if (FACILITIES[i].key === key) { return FACILITIES[i]; } }
    return null;
  };
  DS.facilityCost = function (fac, lv) {
    /* v42 — 5레벨까지는 기존 곡선, 마스터 구간(6~10)은 지수 대신 완만한 선형 증가.
       (1.55^9 배는 도달 불가능한 숫자라 마스터 구간을 별도 곡선으로 이어 붙였다) */
    var raw;
    if (lv >= 5) { raw = fac.base * Math.pow(fac.grow, 5) * (1 + (lv - 4) * 0.55); }
    else { raw = fac.base * Math.pow(fac.grow, lv); }
    return Math.round(raw / 10) * 10;
  };

  /* ─────────────────────────  스폰서  ─────────────────────────
     v106 — 기본 스폰서(한입 김밥 ~ 불꽃 에너지)를 없앴다.
       팬 수만 늘면 매 경기 공짜 금화가 따라오던 구조라 후반 인플레이션의 주원인이었다.
       경기 수입은 이제 중계권 · 홈구장 매치데이 · 명성/시설 배율 · 시즌 스폰서 계약(승리 수당형 /
       관중 수익형 / 유망주 지원형)으로만 만들어지고, 모든 수입은 cash() ×0.65 를 거친다.
       옛 세이브에 남아 있는 S.sponsor('kimbap' 등)는 읽지 않고 부팅 때 null 로 정리한다(오류 0). */
  var SPONSORS = [];
  DS.SPONSORS = SPONSORS;
  DS.SPONSORS_LEGACY = ['kimbap', 'stationery', 'electronics', 'laundry', 'hotel', 'energy'];   /* 옛 세이브 호환용 이름표 */
  DS.sponsorOf = function (id) {
    var i;
    for (i = 0; i < SPONSORS.length; i++) { if (SPONSORS[i].id === id) { return SPONSORS[i]; } }
    return null;
  };

  /* ─────────────────────────  v106 시스템 상수  ─────────────────────────
     · staminaMax 100 · benchRecover 16 (벤치에서 쉰 선수는 경기 뒤 +16)
     · gate 30 (킥오프 게이트 — starters 평균 체력) · drink 600원 (+10, 지친 선수 +3 더)
     · v126 — 개인 체력 회복 60원 (+10, 선수 1명)
     · div2Boost 5 (v139 — 2부 AI 전력 상향. 오픈 금카드(OVR 69)를 받은 무과금 스킵 구단이
       1시즌 만에 독주 우승하지 않도록 1시즌 스킵 실측 3회로 맞춘 값 — v106~v138 은 2)
     · bench: 33세+ 노쇠 시작 나이(DS.AGING_START) */
  DS.V106 = {
    staminaMax: 100,
    /* v210 — 벤치 회복 16 → 18: 컨디션 45 하한 고착·저컨디션 게이트 과다 완화(호진님 v208 3시즌 QA P0). */
    benchRecover: 20, /* v229 */
    gate: 30,
    drinkPrice: 600,
    drinkGain: 10,
    drinkTiredBonus: 3,
    healPrice: 60,
    healGain: 10,
    tiredAt: 45,
    div2Boost: 5,
    /* v201 ② — 보상형 광고(컨디션) 회복량. 무료 휴식(+5)보다 크고 드링크(+10)·비서(회복 +1~3)보다 작게 둔다.
       하루 횟수는 js/iap.js REWARD_DEFS.cond.perDay(2)가 정한다. */
    adCondGain: 7,
    agingStart: 33
  };

  /* ─────────────────────────  v106 — 특훈 특화 코스  ─────────────────────────
     "6개 버튼 중 2개를 조합"하던 모호한 콤보 UI 를 목적이 한눈에 보이는 코스로 바꿨다.
     각 코스는 무엇이 오르는지(능력치·특성)를 이름과 desc 에 그대로 적고, 코스마다 잘 맞는
     포지션(fit)을 표시한다. 수문장 코스만 GK 전용이다.
     실제 적용 배율은 예전과 같은 DS.TRAIN_GAIN_K(0.45) — 한 번에 OVR 이 튀지 않게. */
  var TRAIN_COURSES = [
    { key: 'striker', name: '스트라이커 킬러 코스', icon: '⚡', color: '#c8432f',
      gain: { t: 2, s: 1 }, skill: '결정력', skillDesc: '골문 앞에서 흔들리지 않는다',
      fit: ['ST', 'CF', 'LWF', 'RWF', 'AM'],
      desc: '테크닉 +2 · 스피드 +1 · 특성 [결정력]' },
    { key: 'maker', name: '플레이메이커 코스', icon: '🎯', color: '#3d8f5c',
      gain: { t: 2, cap: 1 }, skill: '경기 읽기', skillDesc: '상대의 빈 공간을 먼저 본다',
      fit: ['CM', 'AM', 'DM', 'LWF', 'RWF'],
      desc: '테크닉 +2 · 통솔 +1 · 특성 [경기 읽기]' },
    { key: 'wall', name: '철벽 수비 코스', icon: '🧱', color: '#2a6b97',
      gain: { p: 2, t: 1, cap: 1 }, skill: '강철 수비', skillDesc: '몸을 던져 슛을 막아낸다',
      fit: ['CB', 'LB', 'RB', 'LWB', 'RWB', 'DM'],
      desc: '파워 +2 · 테크닉 +1 · 통솔 +1 · 특성 [강철 수비]' },
    { key: 'keeper', name: '수문장 집중 코스', icon: '🧤', color: '#a87513',
      gain: { t: 1, p: 1, cap: 1 }, skill: '선방 본능', skillDesc: '각도가 맞으면 반드시 쳐낸다',
      fit: ['GK'], gkOnly: true,
      desc: 'GK 전용 · 테크닉 +1 · 파워 +1 · 통솔 +1 · 특성 [선방 본능]' },
    { key: 'setpiece', name: '세트피스 장인 코스', icon: '🎯', color: '#7a4fbf',
      gain: { t: 1, fk: 2, ck: 1 }, skill: '감아차기', skillDesc: '벽을 넘겨 골망을 흔든다',
      fit: ['AM', 'CM', 'LWF', 'RWF', 'ST'],
      desc: '테크닉 +1 · FK +2 · CK +1 · 특성 [감아차기]' }
  ];
  DS.TRAIN_COURSES = TRAIN_COURSES;
  DS.trainCourseOf = function (key) {
    var i;
    for (i = 0; i < TRAIN_COURSES.length; i++) { if (TRAIN_COURSES[i].key === key) { return TRAIN_COURSES[i]; } }
    return null;
  };

  /* ─────────────────────────  특훈 메뉴 & 콤보 (v105 이전 UI · 호환용)  ───────────────────────── */
  var TRAIN_MENUS = [
    { key: 'shoot',  name: '슈팅 연습', icon: '🎯', gain: { t: 1 },        desc: '테크닉 +' },
    { key: 'pass',   name: '패스 훈련', icon: '🔁', gain: { t: 1 },        desc: '테크닉 +' },
    { key: 'sprint', name: '스프린트',  icon: '💨', gain: { s: 1 },        desc: '스피드 +' },
    { key: 'weight', name: '웨이트',    icon: '💪', gain: { p: 1 },        desc: '파워 +' },
    { key: 'tactic', name: '전술 회의', icon: '📋', gain: { cap: 1 },      desc: '통솔 +' },
    { key: 'setpiece', name: '세트피스', icon: '⚑', gain: { fk: 1 },      desc: 'FK +' }
  ];
  DS.TRAIN_MENUS = TRAIN_MENUS;
  DS.trainMenuOf = function (key) {
    var i;
    for (i = 0; i < TRAIN_MENUS.length; i++) { if (TRAIN_MENUS[i].key === key) { return TRAIN_MENUS[i]; } }
    return null;
  };

  var COMBOS = [
    { pair: ['shoot', 'pass'],     name: '원터치 캐논', desc: 'S +1 · T +1', gain: { s: 1, t: 1 }, skill: '결정력',  skillDesc: '골문 앞에서 흔들리지 않는다' },
    { pair: ['sprint', 'shoot'],   name: '번개 슛',     desc: 'S +2',        gain: { s: 2 },        skill: '폭발적 스피드', skillDesc: '수비 라인을 한 번에 벗어난다' },
    { pair: ['weight', 'shoot'],   name: '중거리 포격', desc: 'P +1 · T +1', gain: { p: 1, t: 1 }, skill: '중거리 슛',   skillDesc: '박스 밖에서도 골문을 노린다' },
    { pair: ['pass', 'tactic'],    name: '시야 확보',   desc: 'T +1 · 통솔 +1', gain: { t: 1, cap: 1 }, skill: '경기 읽기', skillDesc: '상대의 빈 공간을 먼저 본다' },
    { pair: ['sprint', 'weight'],  name: '강철 폐활량', desc: 'S +1 · P +1', gain: { s: 1, p: 1 }, skill: '지구력',      skillDesc: '후반에도 발이 가볍다' },
    { pair: ['setpiece', 'shoot'], name: '프리킥 장인', desc: 'FK +2',       gain: { fk: 2 },       skill: '감아차기',    skillDesc: '벽을 넘겨 골망을 흔든다' },
    { pair: ['setpiece', 'tactic'], name: '코너 전술',  desc: 'CK +2',       gain: { ck: 2 },       skill: '코너 설계',   skillDesc: '코너킥 한 번으로 경기를 바꾼다' },
    { pair: ['weight', 'tactic'],  name: '주장의 품격', desc: '통솔 +2',     gain: { cap: 2 },      skill: '카리스마',    skillDesc: '동료들이 그를 따라 움직인다' },
    { pair: ['sprint', 'setpiece'], name: '돌파 세트피스', desc: 'S +1 · FK +1', gain: { s: 1, fk: 1 }, skill: '순간 돌파', skillDesc: '세트피스 상황에서 빠져나간다' },
    { pair: ['weight', 'pass'],    name: '피벗 플레이', desc: 'P +1 · T +1', gain: { p: 1, t: 1 }, skill: '볼 지키기',   skillDesc: '압박 속에서도 공을 지킨다' },
    { pair: ['tactic', 'shoot'],   name: '결정적 한 방', desc: 'T +1 · 통솔 +1', gain: { t: 1, cap: 1 }, skill: '승부수',  skillDesc: '필요한 순간에 득점한다' }
  ];
  DS.COMBOS = COMBOS;
  DS.findCombo = function (a, b) {
    var i, pr;
    for (i = 0; i < COMBOS.length; i++) {
      pr = COMBOS[i].pair;
      if ((pr[0] === a && pr[1] === b) || (pr[1] === a && pr[0] === b)) { return COMBOS[i]; }
    }
    return null;
  };

  /* ═════════════════════════  픽셀 아트  ═════════════════════════ */
  var Art = {};

  function hex2rgb(hex) {
    var h = hex.replace('#', '');
    if (h.length === 3) { h = h[0] + h[0] + h[1] + h[1] + h[2] + h[2]; }
    return [parseInt(h.slice(0, 2), 16), parseInt(h.slice(2, 4), 16), parseInt(h.slice(4, 6), 16)];
  }
  function shade(hex, amount) {
    var c = hex2rgb(hex);
    return 'rgb(' + clamp(c[0] + amount, 0, 255) + ',' + clamp(c[1] + amount, 0, 255) + ',' + clamp(c[2] + amount, 0, 255) + ')';
  }
  function hexAlpha(hex, a) {
    var c = hex2rgb(hex);
    return 'rgba(' + c[0] + ',' + c[1] + ',' + c[2] + ',' + a + ')';
  }
  Art.shade = shade;
  Art.hexAlpha = hexAlpha;

  function makeCanvas(w, h) {
    var c = document.createElement('canvas');
    c.width = w; c.height = h;
    return c;
  }
  function fill(g, x, y, w, h, c) {
    if (!c) { return; }
    g.fillStyle = c;
    g.fillRect(Math.round(x), Math.round(y), Math.round(w), Math.round(h));
  }

  /* ── 초상화 (v20 — 도트 폴백 제거: 고해상도 SD 스프라이트를 그대로 쓴다) ──
     예전 20×26 픽셀 도트는 쓰이지 않게 되어 없앴다. 폴백 초상화가 필요하면
     Art.chibi()의 SD 스프라이트(외곽선·명암이 살아 있는 벡터풍)를 돌려준다. */
  Art.portrait = function (p, kit, opt) {
    opt = opt || {};
    var fig = Art.chibi(p || { id: 'x', pos: 'CM', pic: 1 }, kit || { shirt: '#c8432f', shorts: '#1c2a25', trim: '#f1e7cf' }, opt.frame || 0, 1);
    return fig;
  };

  /* 캔버스에 선수 전신 그리기 (고해상도 · 부드러운 축소) */
  Art.paint = function (canvas, p, kit, opt) {
    if (!canvas) { return; }
    opt = opt || {};
    var fig = Art.portrait(p, kit, opt);
    var k = opt.k || 1;
    var cw = Math.round(fig.width * k), ch = Math.round(fig.height * k);
    if (canvas.width !== cw || canvas.height !== ch) {
      canvas.width = cw; canvas.height = ch;
    }
    var g = canvas.getContext('2d');
    g.clearRect(0, 0, cw, ch);
    g.imageSmoothingEnabled = true;
    g.drawImage(fig, 0, 0, cw, ch);
  };

  /* ── 공 ── */
  Art.drawBall = function (g, x, y, r) {
    r = r || 4;
    g.fillStyle = 'rgba(30,20,8,0.20)';
    g.beginPath();
    g.ellipse(x, y + r * 0.95, r * 0.85, r * 0.4, 0, 0, Math.PI * 2);
    g.fill();
    g.fillStyle = '#fffdf2';
    g.beginPath(); g.arc(x, y, r, 0, Math.PI * 2); g.fill();
    g.strokeStyle = 'rgba(60,44,24,0.45)';
    g.lineWidth = 0.7;
    g.beginPath(); g.arc(x, y, r, 0, Math.PI * 2); g.stroke();
    g.fillStyle = '#2b2118';
    g.fillRect(x - r * 0.2, y - r * 0.5, Math.ceil(r * 0.4), Math.ceil(r * 0.4));
    g.fillRect(x - r * 0.82, y + r * 0.1, Math.ceil(r * 0.32), Math.ceil(r * 0.32));
    g.fillRect(x + r * 0.42, y + r * 0.18, Math.ceil(r * 0.3), Math.ceil(r * 0.3));
  };

  /* 가로 피치 원근 투영 상수 (match.js · 마이팀 전술판이 함께 쓴다) */
  Art.PROJ = {
    farL: 0.070, farR: 0.930,
    nearL: 0.028, nearR: 0.972,
    farY: 0.318, nearY: 0.910,
    s0: 0.85, s1: 1.12
  };

  Art.pitchMargin = function (W, H) {
    return Math.max(9, Math.round(Math.min(W, H) * 0.032));
  };

  /* ── 현대 잔디 경기장 ── */
  Art.drawPitch = function (g, W, H, opt) {
    opt = opt || {};
    if (opt.landscape) { Art.drawPitchLandscape(g, W, H, opt); return; }
    var deep = '#0e3b32', mid = '#12493c', light = '#16564276';
    var i, cols = 9;
    var bg = g.createLinearGradient(0, 0, 0, H);
    bg.addColorStop(0, '#0b332c');
    bg.addColorStop(0.5, '#11503f');
    bg.addColorStop(1, '#0a2d27');
    g.fillStyle = bg;
    g.fillRect(0, 0, W, H);
    /* 잔디 줄무늬 */
    var cw = W / cols;
    for (i = 0; i < cols; i++) {
      if (i % 2 === 0) {
        g.fillStyle = 'rgba(255,255,255,0.035)';
        g.fillRect(i * cw, 0, cw, H);
      }
    }
    /* 잔디 결 */
    g.fillStyle = 'rgba(255,255,255,0.02)';
    for (i = 0; i < 26; i++) { g.fillRect((i * 53) % W, 0, 1.5, H); }
    /* 비네트 */
    var vg = g.createRadialGradient(W / 2, H * 0.45, Math.min(W, H) * 0.15, W / 2, H * 0.5, Math.max(W, H) * 0.8);
    vg.addColorStop(0, 'rgba(255,255,255,0.05)');
    vg.addColorStop(0.55, 'rgba(0,0,0,0)');
    vg.addColorStop(1, 'rgba(2,16,13,0.55)');
    g.fillStyle = vg;
    g.fillRect(0, 0, W, H);

    var m = opt.margin || Art.pitchMargin(W, H);
    var r = opt.rect || { x: m, y: m, w: W - m * 2, h: H - m * 2 };
    var fx = r.x, fy = r.y, fw = r.w, fh = r.h;
    var lw = Math.max(1, Math.round(W / 240));
    g.strokeStyle = 'rgba(228,255,240,0.55)';
    g.lineWidth = lw;
    g.strokeRect(fx, fy, fw, fh);
    /* 하프라인 · 센터서클 */
    g.beginPath();
    g.moveTo(fx, fy + fh / 2); g.lineTo(fx + fw, fy + fh / 2); g.stroke();
    g.beginPath(); g.arc(W / 2, fy + fh / 2, Math.min(fw, fh) * 0.13, 0, Math.PI * 2); g.stroke();
    g.fillStyle = 'rgba(228,255,240,0.7)';
    g.beginPath(); g.arc(W / 2, fy + fh / 2, Math.max(1.4, lw), 0, Math.PI * 2); g.fill();

    var boxW = fw * 0.58, boxH = fh * 0.155;
    g.strokeRect(W / 2 - boxW / 2, fy, boxW, boxH);
    g.strokeRect(W / 2 - boxW / 2, fy + fh - boxH, boxW, boxH);
    var sw = fw * 0.3, sh = fh * 0.062;
    g.strokeRect(W / 2 - sw / 2, fy, sw, sh);
    g.strokeRect(W / 2 - sw / 2, fy + fh - sh, sw, sh);
    g.beginPath(); g.arc(W / 2, fy + fh * 0.105, Math.max(1.4, lw), 0, Math.PI * 2); g.fill();
    g.beginPath(); g.arc(W / 2, fy + fh - fh * 0.105, Math.max(1.4, lw), 0, Math.PI * 2); g.fill();
    /* 코너 아크 */
    [[fx, fy, 0], [fx + fw, fy, Math.PI / 2], [fx, fy + fh, -Math.PI / 2], [fx + fw, fy + fh, Math.PI]].forEach(function (c) {
      g.beginPath();
      g.arc(c[0], c[1], Math.min(fw, fh) * 0.035, c[2], c[2] + Math.PI / 2);
      g.stroke();
    });

    /* 골대 */
    var goalW = fw * 0.26, goalD = Math.max(7, Math.min(15, fh * 0.042));
    var gx = W / 2 - goalW / 2;
    g.lineWidth = 2;
    g.strokeStyle = 'rgba(232,255,246,0.85)';
    g.beginPath();
    g.moveTo(gx, fy + goalD); g.lineTo(gx + goalW, fy + goalD);
    g.moveTo(gx, fy + goalD); g.lineTo(gx, fy);
    g.moveTo(gx + goalW, fy + goalD); g.lineTo(gx + goalW, fy);
    g.moveTo(gx, fy + fh - goalD); g.lineTo(gx + goalW, fy + fh - goalD);
    g.moveTo(gx, fy + fh - goalD); g.lineTo(gx, fy + fh);
    g.moveTo(gx + goalW, fy + fh - goalD); g.lineTo(gx + goalW, fy + fh);
    g.stroke();
    g.strokeStyle = 'rgba(232,255,246,0.28)';
    g.lineWidth = 1;
    for (i = 0; i <= 8; i++) {
      g.beginPath(); g.moveTo(gx + (goalW / 8) * i, fy); g.lineTo(gx + (goalW / 8) * i, fy + goalD); g.stroke();
      g.beginPath(); g.moveTo(gx + (goalW / 8) * i, fy + fh - goalD); g.lineTo(gx + (goalW / 8) * i, fy + fh); g.stroke();
    }

    /* 관중석 (위/아래 띠) */
    if (opt.crowd) {
      var ch = Math.max(6, Math.round(H * 0.022));
      var top = g.createLinearGradient(0, 0, 0, ch * 2.6);
      top.addColorStop(0, 'rgba(4,18,16,0.95)');
      top.addColorStop(1, 'rgba(6,26,22,0)');
      g.fillStyle = top; g.fillRect(0, 0, W, ch * 2.6);
      var bot = g.createLinearGradient(0, H, 0, H - ch * 2.6);
      bot.addColorStop(0, 'rgba(4,18,16,0.95)');
      bot.addColorStop(1, 'rgba(6,26,22,0)');
      g.fillStyle = bot; g.fillRect(0, H - ch * 2.6, W, ch * 2.6);
      var colors = ['#7fe3b0', '#f2d06b', '#5fa8e8', '#ef7f6b', '#c9a6f0'];
      for (i = 0; i < 90; i++) {
        var cx2 = (i * 37 + 11) % W;
        g.fillStyle = colors[i % colors.length];
        g.globalAlpha = 0.18 + ((i * 13) % 7) / 26;
        g.fillRect(cx2, ch * 0.5 + ((i * 7) % 3) * 2.2, 1.7, 1.7);
        g.fillRect(cx2 + 3, H - ch * 1.4 - ((i * 5) % 3) * 2.2, 1.7, 1.7);
      }
      g.globalAlpha = 1;
    }
  };

  /* ── 가로(16:9) 잔디 경기장 — 골대가 좌우, 홈은 왼쪽→오른쪽 공격 (이미지 로드 전 폴백) ── */
  Art.drawPitchLandscape = function (g, W, H, opt) {
    opt = opt || {};
    var P = opt.proj || Art.PROJ;
    var i, a, b;
    function pt(u, v) {
      if (opt.pt) { return opt.pt(u, v); }        /* v141e — match.js 가 넘기는 사진 실측 투영 */
      var l = W * (P.farL + (P.nearL - P.farL) * v);
      var r = W * (P.farR + (P.nearR - P.farR) * v);
      var y = H * (P.farY + (P.nearY - P.farY) * (0.52 * v + 0.48 * v * v));
      return { x: l + u * (r - l), y: y };
    }
    var bg = g.createLinearGradient(0, 0, 0, H);
    bg.addColorStop(0, '#0a2b25');
    bg.addColorStop(0.45, '#12523f');
    bg.addColorStop(1, '#0d3b2f');
    g.fillStyle = bg;
    g.fillRect(0, 0, W, H);
    /* 잔디 줄무늬 (길이 방향) */
    for (i = 0; i < 12; i++) {
      if (i % 2 === 0) {
        a = pt(i / 12, 0); b = pt(i / 12, 1);
        g.fillStyle = 'rgba(255,255,255,0.035)';
        g.beginPath();
        g.moveTo(a.x, a.y); g.lineTo(b.x, b.y);
        var c2 = pt((i + 1) / 12, 1), d2 = pt((i + 1) / 12, 0);
        g.lineTo(c2.x, c2.y); g.lineTo(d2.x, d2.y); g.closePath(); g.fill();
      }
    }
    /* 관중석 띠 */
    if (opt.crowd !== false) {
      var ch = Math.max(10, Math.round(H * 0.1));
      var top = g.createLinearGradient(0, 0, 0, ch * 1.7);
      top.addColorStop(0, 'rgba(4,16,14,0.96)');
      top.addColorStop(1, 'rgba(8,34,28,0)');
      g.fillStyle = top; g.fillRect(0, 0, W, ch * 1.7);
      var bot = g.createLinearGradient(0, H, 0, H - ch * 1.5);
      bot.addColorStop(0, 'rgba(4,16,14,0.96)');
      bot.addColorStop(1, 'rgba(8,34,28,0)');
      g.fillStyle = bot; g.fillRect(0, H - ch * 1.5, W, ch * 1.5);
      var colors = ['#7fe3b0', '#f2d06b', '#5fa8e8', '#ef7f6b', '#c9a6f0'];
      for (i = 0; i < 110; i++) {
        var cx = (i * 41 + 13) % W;
        g.fillStyle = colors[i % colors.length];
        g.globalAlpha = 0.16 + ((i * 11) % 7) / 28;
        g.fillRect(cx, ch * 0.35 + ((i * 7) % 3) * 2.4, 1.8, 1.8);
        g.fillRect(cx + 4, H - ch * 1.1 - ((i * 5) % 3) * 2.4, 1.8, 1.8);
      }
      g.globalAlpha = 1;
    }
    var lw = Math.max(1, Math.round(W / 260));
    g.strokeStyle = 'rgba(228,255,240,0.48)';
    g.lineWidth = lw;
    function line(u1, v1, u2, v2) {
      var p1 = pt(u1, v1), p2 = pt(u2, v2);
      g.beginPath(); g.moveTo(p1.x, p1.y); g.lineTo(p2.x, p2.y); g.stroke();
    }
    line(0, 0, 1, 0); line(1, 0, 1, 1); line(1, 1, 0, 1); line(0, 1, 0, 0);
    line(0.5, 0, 0.5, 1);
    /* 센터서클 (원근 타원) */
    g.beginPath();
    for (i = 0; i <= 40; i++) {
      var th = i / 40 * Math.PI * 2;
      a = pt(0.5 + 0.088 * Math.cos(th), 0.5 + 0.135 * Math.sin(th));
      if (i === 0) { g.moveTo(a.x, a.y); } else { g.lineTo(a.x, a.y); }
    }
    g.closePath(); g.stroke();
    a = pt(0.5, 0.5);
    g.fillStyle = 'rgba(228,255,240,0.75)';
    g.beginPath(); g.arc(a.x, a.y, Math.max(1.4, lw), 0, Math.PI * 2); g.fill();
    /* 페널티 박스 · 골 에어리어 · 페널티 스팟
       v141b — 물리 좌표(ISO_PITCH · V84.halfW)와 정확히 일치시켰다.
         골대 v 0.424~0.576(폭 15.2) · 박스 깊이 24.25/154=0.1575 · 박스 폭 0.2035~0.7965 ·
         6야드 깊이 8.08/154=0.0525 · 폭 0.3653~0.6347 · 스팟 16.1/154=0.1046
       (예전엤 골대를 12.6유닛으로 좁게 그려, 평면 뷰에서 골대 바깥 잔디로 들어간 공이 골처럼 보였다) */
    [[0, 1], [1, -1]].forEach(function (e) {
      var u0 = e[0];
      line(u0, 0.2035, u0 + e[1] * 0.1575, 0.2035);
      line(u0 + e[1] * 0.1575, 0.2035, u0 + e[1] * 0.1575, 0.7965);
      line(u0 + e[1] * 0.1575, 0.7965, u0, 0.7965);
      line(u0, 0.3653, u0 + e[1] * 0.0525, 0.3653);
      line(u0 + e[1] * 0.0525, 0.3653, u0 + e[1] * 0.0525, 0.6347);
      line(u0 + e[1] * 0.0525, 0.6347, u0, 0.6347);
      a = pt(u0 + e[1] * 0.1046, 0.5);
      g.beginPath(); g.arc(a.x, a.y, Math.max(1.3, lw), 0, Math.PI * 2); g.fill();
      /* 골대 + 그물망 */
      g.save();
      g.strokeStyle = 'rgba(240,255,250,0.92)';
      g.lineWidth = 1.8;
      var gd = (e[1] < 0 ? -1 : 1) * 0.045;
      line(u0 + gd * 0.06, 0.424, u0 + gd, 0.427);
      line(u0 + gd, 0.427, u0 + gd, 0.573);
      line(u0 + gd, 0.573, u0 + gd * 0.06, 0.576);
      g.strokeStyle = 'rgba(235,255,248,0.22)';
      g.lineWidth = 1;
      var gi, gu;
      for (gi = 0; gi <= 6; gi++) {
        gu = u0 + gd * (0.06 + (0.94 * gi / 6));
        line(gu, 0.427 + (0.0035 * gi), gu, 0.573 - (0.0035 * gi) * -1);
      }
      for (gi = 0; gi <= 3; gi++) {
        line(u0 + gd * 0.06, 0.427 + (0.146 * gi / 3), u0 + gd, 0.429 + (0.144 * gi / 3));
      }
      g.restore();
    });
  };

  /* ── 엠블럼 ── */
  function shieldPath(g, x, y, w, h) {
    g.beginPath();
    g.moveTo(x, y + h * 0.04);
    g.lineTo(x + w, y + h * 0.04);
    g.lineTo(x + w, y + h * 0.54);
    g.quadraticCurveTo(x + w, y + h, x + w / 2, y + h);
    g.quadraticCurveTo(x, y + h, x, y + h * 0.54);
    g.closePath();
  }
  function starPath(g, cx, cy, spikes, outer, inner) {
    var rot = -Math.PI / 2;
    var step = Math.PI / spikes, i;
    g.beginPath();
    g.moveTo(cx, cy - outer);
    for (i = 0; i < spikes; i++) {
      rot += step;
      g.lineTo(cx + Math.cos(rot) * inner, cy + Math.sin(rot) * inner);
      g.lineTo(cx + Math.cos(rot + step / 2) * outer, cy + Math.sin(rot + step / 2) * outer);
    }
    g.closePath();
  }

  /* ═════════════ v100 — 2.5D 구단 엠블럼 이미지 ═════════════
     assets/emblems/em-<id>.webp (128×128 · 9종) 을 한 번만 불러 캐시한다.
     · 이미지가 준비되면 둥근 타일로 잘라 그리고, 구단 색(kit.shirt / trim)으로 외곽 테두리·글로우를 살린다.
     · 아직 로드 전이면 기존 벡터 방패를 그대로 그린 뒤, 로드가 끝나면 화면의 모든 data-emblem 캔버스를 다시 칠한다
       (폴백 호환 — 오프라인·구형 브라우저에서도 엠블럼이 빈다거나 깨지지 않는다). */
  var EMB_IDS = ['flame', 'star', 'bolt', 'crown', 'ball', 'wave', 'claw', 'moon', 'laurel'];
  var EMB_IMG = {}, EMB_READY = false;
  function embImage(id) {
    if (EMB_IDS.indexOf(id) < 0) { return null; }
    return EMB_IMG[id] || null;
  }
  function embRepaint() {
    if (!global.document || !global.document.querySelectorAll) { return; }
    var list = global.document.querySelectorAll('canvas[data-emblem]'), i, c, parts, kit;
    for (i = 0; i < list.length; i++) {
      c = list[i];
      parts = String(c.getAttribute('data-kit') || '').split('|');
      kit = { shirt: parts[0], trim: parts[1] };
      try { Art.drawEmblem(c, c.getAttribute('data-emblem'), kit); } catch (eR) { /* 무시 */ }
    }
  }
  function embLoad() {
    var i, n = 0, done = function () { n++; if (n >= EMB_IDS.length && !EMB_READY) { EMB_READY = true; embRepaint(); } };
    for (i = 0; i < EMB_IDS.length; i++) {
      (function (id) {
        var im = new global.Image();
        im.onload = function () { EMB_IMG[id] = im; done(); };
        im.onerror = done;
        im.src = 'assets/emblems/em-' + id + '.webp';
      })(EMB_IDS[i]);
    }
  }
  if (global.document && global.document.readyState === 'loading') {
    global.document.addEventListener('DOMContentLoaded', embLoad);
  } else {
    embLoad();
  }
  /* 둥근 사각형 경로 — 이미지 타일·테두리 공용 */
  function roundRect(g, x, y, w, h, r) {
    r = Math.min(r, w / 2, h / 2);
    g.beginPath();
    g.moveTo(x + r, y);
    g.lineTo(x + w - r, y); g.quadraticCurveTo(x + w, y, x + w, y + r);
    g.lineTo(x + w, y + h - r); g.quadraticCurveTo(x + w, y + h, x + w - r, y + h);
    g.lineTo(x + r, y + h); g.quadraticCurveTo(x, y + h, x, y + h - r);
    g.lineTo(x, y + r); g.quadraticCurveTo(x, y, x + r, y);
    g.closePath();
  }

  /* v107 — 엠블럼 스킨 스타일(테두리·광채). classic 은 스킨 없음(기존 그대로). */
  var EMB_SKIN_STYLE = {
    gold:    { ring: '#f4c64b', ring2: '#8a5c12', glowK: 0.26, thick: 1.20 },
    neon:    { ring: '#66f7ff', ring2: '#0a3d44', glowK: 0.30, thick: 1.10 },
    emerald: { ring: '#4fd6a0', ring2: '#12452f', glowK: 0.22, thick: 1.15 },
    holo:    { ring: '#b9a8ff', ring2: '#3c2f6a', glowK: 0.28, thick: 1.25 }
  };
  DS.EMB_SKIN_STYLE = EMB_SKIN_STYLE;
  Art.emblemSkin = 'classic';

  Art.drawEmblem = function (canvas, id, kit) {
    if (!canvas) { return; }
    var g = canvas.getContext('2d');
    var W = canvas.width, H = canvas.height;
    g.clearRect(0, 0, W, H);
    var shirt = (kit && kit.shirt) || '#c8432f';
    var trim = (kit && kit.trim) || '#f2e6c4';
    /* v107 — 엠블럼 스킨(상점 구매·장착). classic 이면 예전 그대로이고,
       gold·neon·emerald·holo 만 테두리 색·광채를 바꾼다(모양은 동일). */
    var sks = EMB_SKIN_STYLE[Art.emblemSkin] || null;
    var ringCol = sks ? sks.ring : trim;
    var ringCol2 = sks ? sks.ring2 : shade(shirt, -30);
    /* v100 — 2.5D 이미지 엠블럼(준비됨) 이면 이것만 그리고 끝낸다 */
    var img = embImage(id);
    if (img && img.width) {
      var iw = img.width, ih = img.height;
      /* 정사각 아트를 캔버스 비율에 맞춰 cover 로 채운다 */
      var sc = Math.max(W / iw, H / ih), dw = iw * sc, dh = ih * sc;
      var dx = (W - dw) / 2, dy = (H - dh) / 2;
      g.save();
      roundRect(g, 0.5, 0.5, W - 1, H - 1, Math.min(W, H) * 0.24);
      g.clip();
      g.drawImage(img, dx, dy, dw, dh);
      g.restore();
      /* 구단 색 테두리 + 글로우 — 선택한 유니폼 색이 엠블럼 테두리에 그대로 보인다 (v107: 스킨이 있으면 스킨 색) */
      g.save();
      g.lineJoin = 'round';
      g.shadowColor = ringCol; g.shadowBlur = Math.max(3, W * (sks ? sks.glowK : 0.16));
      g.lineWidth = Math.max(1.4, W * 0.055 * (sks ? sks.thick : 1));
      g.strokeStyle = ringCol;
      roundRect(g, 1, 1, W - 2, H - 2, Math.min(W, H) * 0.24);
      g.stroke();
      g.restore();
      g.save();
      g.lineWidth = Math.max(0.8, W * 0.022);
      g.strokeStyle = ringCol2;
      roundRect(g, 1, 1, W - 2, H - 2, Math.min(W, H) * 0.24);
      g.stroke();
      g.restore();
      return;
    }
    var pad = Math.round(W * 0.07);
    var w = W - pad * 2, h = H - pad * 2;
    shieldPath(g, pad, pad, w, h);
    var grd = g.createLinearGradient(0, pad, 0, pad + h);
    grd.addColorStop(0, shade(shirt, 34));
    grd.addColorStop(0.55, shirt);
    grd.addColorStop(1, shade(shirt, -44));
    g.fillStyle = grd;
    g.fill();
    g.lineWidth = Math.max(1.6, W * 0.045 * (sks ? sks.thick : 1));
    g.strokeStyle = ringCol;
    g.stroke();
    g.lineWidth = Math.max(1, W * 0.02);
    g.strokeStyle = ringCol2;
    g.stroke();

    g.save();
    shieldPath(g, pad, pad, w, h);
    g.clip();
    var cx = W / 2, cy = pad + h * 0.45, u = W / 15;
    g.fillStyle = trim;
    if (id === 'star') {
      starPath(g, cx, cy, 5, u * 4.4, u * 1.9); g.fill();
    } else if (id === 'flame') {
      g.beginPath();
      g.moveTo(cx, cy + u * 4);
      g.quadraticCurveTo(cx - u * 3.2, cy + u * 0.8, cx - u * 0.3, cy - u * 4);
      g.quadraticCurveTo(cx - u * 0.1, cy - u * 1.2, cx + u * 1.7, cy - u * 1);
      g.quadraticCurveTo(cx + u * 3.2, cy + u * 0.6, cx + u * 2, cy + u * 2.6);
      g.quadraticCurveTo(cx + u * 1.2, cy + u * 3.8, cx, cy + u * 4);
      g.fill();
    } else if (id === 'bolt') {
      g.beginPath();
      g.moveTo(cx + u * 1.4, cy - u * 4.2);
      g.lineTo(cx - u * 2.4, cy + u * 0.4);
      g.lineTo(cx - u * 0.2, cy + u * 0.4);
      g.lineTo(cx - u * 1.1, cy + u * 4.2);
      g.lineTo(cx + u * 2.6, cy - u * 0.6);
      g.lineTo(cx + u * 0.2, cy - u * 0.6);
      g.closePath(); g.fill();
    } else if (id === 'crown') {
      g.beginPath();
      g.moveTo(cx - u * 3.4, cy + u * 2.4);
      g.lineTo(cx - u * 3.4, cy - u * 2.2);
      g.lineTo(cx - u * 1.3, cy - u * 0.1);
      g.lineTo(cx, cy - u * 3.2);
      g.lineTo(cx + u * 1.3, cy - u * 0.1);
      g.lineTo(cx + u * 3.4, cy - u * 2.2);
      g.lineTo(cx + u * 3.4, cy + u * 2.4);
      g.closePath(); g.fill();
    } else if (id === 'ball') {
      g.beginPath(); g.arc(cx, cy, u * 3.4, 0, Math.PI * 2); g.fill();
      g.fillStyle = shade(shirt, -55);
      g.beginPath(); g.arc(cx, cy, u * 1.2, 0, Math.PI * 2); g.fill();
      g.fillRect(cx - u * 0.4, cy - u * 3.4, u * 0.8, u * 1.2);
    } else if (id === 'wave') {
      g.beginPath();
      g.moveTo(cx - u * 4, cy + u * 0.4);
      g.quadraticCurveTo(cx - u * 2, cy - u * 2.6, cx, cy + u * 0.3);
      g.quadraticCurveTo(cx + u * 2, cy + u * 2.8, cx + u * 4, cy + u * 0.1);
      g.lineTo(cx + u * 4, cy + u * 3);
      g.lineTo(cx - u * 4, cy + u * 3);
      g.closePath(); g.fill();
    } else if (id === 'claw') {
      var k;
      for (k = -1; k <= 1; k++) {
        g.beginPath();
        g.moveTo(cx + k * u * 2.3 - u * 0.5, cy - u * 3.4);
        g.quadraticCurveTo(cx + k * u * 2.3 + u * 1.1, cy, cx + k * u * 2.3 - u * 0.6, cy + u * 3.4);
        g.quadraticCurveTo(cx + k * u * 2.3 - u * 1.0, cy, cx + k * u * 2.3 - u * 0.5, cy - u * 3.4);
        g.fill();
      }
    } else if (id === 'laurel') {
      /* v94 — 구단주 전용 월계관: 양쪽 잎 갈래 + 가운데 별 */
      var sd2;
      for (sd2 = -1; sd2 <= 1; sd2 += 2) {
        g.beginPath();
        g.moveTo(cx + sd2 * u * 2.9, cy + u * 3.3);
        g.quadraticCurveTo(cx + sd2 * u * 4.3, cy - u * 1.2, cx + sd2 * u * 1.5, cy - u * 3.5);
        g.quadraticCurveTo(cx + sd2 * u * 2.6, cy - u * 0.8, cx + sd2 * u * 2.1, cy + u * 3.2);
        g.closePath(); g.fill();
      }
      starPath(g, cx, cy + u * 0.1, 5, u * 1.35, u * 0.58); g.fill();
    } else if (id === 'moon') {
      g.beginPath(); g.arc(cx, cy, u * 3.4, 0, Math.PI * 2); g.fill();
      g.fillStyle = shade(shirt, -22);
      g.beginPath(); g.arc(cx + u * 1.7, cy - u * 0.6, u * 2.9, 0, Math.PI * 2); g.fill();
    }
    g.restore();
  };

  Art.emblemReady = function () { return EMB_READY; };
  Art.emblemRepaint = embRepaint;

  /* ── 유니폼 (티셔츠) 미리보기 ── */
  Art.drawKit = function (canvas, kit, p) {
    var g = canvas.getContext('2d');
    var W = canvas.width, H = canvas.height;
    g.clearRect(0, 0, W, H);
    var u = W / 16;
    var shirt = kit.shirt, trim = kit.trim || '#f2e6c4';
    /* 몸통 */
    fill(g, 4 * u, 4 * u, 8 * u, 10 * u, shirt);
    fill(g, 4 * u, 4 * u, 2 * u, 10 * u, shade(shirt, 24));
    fill(g, 11 * u, 4 * u, 1 * u, 10 * u, shade(shirt, -34));
    /* 소매 */
    fill(g, 2 * u, 4 * u, 2 * u, 4 * u, shirt);
    fill(g, 12 * u, 4 * u, 2 * u, 4 * u, shirt);
    fill(g, 2 * u, 7 * u, 2 * u, 1 * u, trim);
    fill(g, 12 * u, 7 * u, 2 * u, 1 * u, trim);
    /* 칼라 */
    fill(g, 6 * u, 3 * u, 4 * u, 1 * u, trim);
    fill(g, 7 * u, 4 * u, 1 * u, 2 * u, trim);
    fill(g, 9 * u, 4 * u, 1 * u, 2 * u, trim);
    fill(g, 8 * u, 4 * u, 1 * u, 1 * u, shade(shirt, -50));
    /* 등번호 */
    if (p) {
      g.fillStyle = 'rgba(255,253,244,0.95)';
      g.font = 'bold ' + Math.round(4 * u) + 'px "DungGeunMo", monospace';
      g.textAlign = 'center';
      g.textBaseline = 'middle';
      g.fillText(String(p.number || 9), 8 * u, 9 * u);
    }
  };

  /* ═════════════════════════  v20 — SD 일러스트 (깔끔한 외곽선 · 곡선 · 그라데이션) ═════════════════════════
     도트(픽셀) 흔적을 걷어낸 고해상도 벡터풍 캔버스 아트. 시설 · 스태프 · 초상화 폴백이 모두
     같은 규칙을 쓴다: 위에서 내려오는 빛, 왼쪽의 밝은 면, 오른쪽의 어두운 면, 짙은 잉크 외곽선. */
  var SD_INK = '#1c2a23';
  function sdRR(g, x, y, w, h, r) {
    var rr = Math.min(r == null ? 6 : r, Math.min(w, h) / 2);
    g.beginPath();
    g.moveTo(x + rr, y);
    g.lineTo(x + w - rr, y);
    g.quadraticCurveTo(x + w, y, x + w, y + rr);
    g.lineTo(x + w, y + h - rr);
    g.quadraticCurveTo(x + w, y + h, x + w - rr, y + h);
    g.lineTo(x + rr, y + h);
    g.quadraticCurveTo(x, y + h, x, y + h - rr);
    g.lineTo(x, y + rr);
    g.quadraticCurveTo(x, y, x + rr, y);
    g.closePath();
  }
  function sdBox(g, x, y, w, h, r, col, stroke, lw) {
    sdRR(g, x, y, w, h, r);
    if (col) { g.fillStyle = col; g.fill(); }
    if (stroke !== false) {
      g.lineWidth = lw || 1.7;
      g.strokeStyle = stroke || SD_INK;
      g.stroke();
    }
  }
  function sdGrad(g, x0, y0, x1, y1, c0, c1) {
    var gr = g.createLinearGradient(x0, y0, x1, y1);
    gr.addColorStop(0, c0);
    gr.addColorStop(1, c1);
    return gr;
  }
  function sdShine(g, x, y, w, h, r, a) {
    sdRR(g, x, y, w, h, r);
    var gr = g.createLinearGradient(x, y, x, y + h);
    gr.addColorStop(0, 'rgba(255,255,255,' + (a || 0.42) + ')');
    gr.addColorStop(1, 'rgba(255,255,255,0)');
    g.fillStyle = gr;
    g.fill();
  }
  function sdScallops(g, x0, x1, y, h, colA, colB, n) {
    var w = (x1 - x0) / n, i;
    for (i = 0; i < n; i++) {
      g.fillStyle = i % 2 ? colB : colA;
      g.beginPath();
      g.moveTo(x0 + i * w, y);
      g.lineTo(x0 + (i + 1) * w, y);
      g.lineTo(x0 + (i + 1) * w, y + h * 0.45);
      g.quadraticCurveTo(x0 + i * w + w / 2, y + h * 1.15, x0 + i * w, y + h * 0.45);
      g.closePath();
      g.fill();
    }
  }
  function sdCone(g, x, y, s) {
    g.save();
    g.translate(x, y);
    g.scale(s, s);
    g.fillStyle = 'rgba(16,28,20,0.18)';
    g.beginPath(); g.ellipse(0, 4, 7, 2.2, 0, 0, Math.PI * 2); g.fill();
    var gr = g.createLinearGradient(-6, 0, 6, 0);
    gr.addColorStop(0, '#ffb066');
    gr.addColorStop(0.55, '#f2761f');
    gr.addColorStop(1, '#c1510d');
    g.fillStyle = gr;
    g.beginPath();
    g.moveTo(0, -13);
    g.quadraticCurveTo(3.6, -4, 6, 3.2);
    g.lineTo(-6, 3.2);
    g.quadraticCurveTo(-3.6, -4, 0, -13);
    g.closePath();
    g.fill();
    g.lineWidth = 1.1; g.strokeStyle = SD_INK; g.stroke();
    g.fillStyle = 'rgba(255,255,255,0.75)';
    g.fillRect(-2.6, -6.6, 5.2, 1.6);
    g.restore();
  }
  function sdFlag(g, x, y, h, col, flutter) {
    g.strokeStyle = '#6b5334'; g.lineWidth = 1.6;
    g.beginPath(); g.moveTo(x, y); g.lineTo(x, y - h); g.stroke();
    g.fillStyle = col;
    g.beginPath();
    g.moveTo(x, y - h);
    g.quadraticCurveTo(x + 7, y - h + 1, x + 13 + (flutter || 0), y - h + 4);
    g.quadraticCurveTo(x + 7, y - h + 7, x, y - h + 8);
    g.closePath();
    g.fill();
    g.lineWidth = 1; g.strokeStyle = SD_INK; g.stroke();
  }

  /* ── 시설 SD 일러스트 (124 × 100 고해상도) ── */
  Art.facilityFig = function (kind, level) {
    var W = 124, H = 100;
    var c = makeCanvas(W, H);
    var g = c.getContext('2d');
    g.lineJoin = 'round';
    g.lineCap = 'round';
    g.clearRect(0, 0, W, H);
    var i, j;

    /* 바닥 그림자 */
    g.fillStyle = 'rgba(18,30,22,0.15)';
    g.beginPath(); g.ellipse(62, 91, 46, 6, 0, 0, Math.PI * 2); g.fill();

    if (kind === 'training') {
      /* 잔디 판 */
      sdBox(g, 14, 52, 96, 37, 9, sdGrad(g, 0, 52, 0, 89, '#8ecb62', '#45873a'));
      g.save();
      sdRR(g, 14, 52, 96, 37, 9);
      g.clip();
      g.fillStyle = 'rgba(255,255,255,0.12)';
      for (i = 0; i < 4; i++) { g.fillRect(14 + i * 25, 52, 12, 37); }
      g.restore();
      /* 하프라인 · 센터서클 */
      g.strokeStyle = 'rgba(255,255,255,0.5)';
      g.lineWidth = 1.2;
      g.beginPath(); g.moveTo(62, 60); g.lineTo(62, 86); g.stroke();
      g.beginPath(); g.arc(62, 73, 9, 0, Math.PI * 2); g.stroke();
      /* 골대 */
      g.strokeStyle = '#f7f4e8';
      g.lineWidth = 3;
      g.beginPath(); g.moveTo(38, 74); g.lineTo(38, 36); g.lineTo(86, 36); g.lineTo(86, 74); g.stroke();
      g.strokeStyle = 'rgba(247,244,232,0.40)';
      g.lineWidth = 0.9;
      for (i = 1; i < 9; i++) { g.beginPath(); g.moveTo(38 + i * 6, 36); g.lineTo(38 + i * 6, 74); g.stroke(); }
      for (i = 1; i < 7; i++) { g.beginPath(); g.moveTo(38, 36 + i * 5.4); g.lineTo(86, 36 + i * 5.4); g.stroke(); }
      /* 골 라인 */
      g.strokeStyle = '#fbf9ee';
      g.lineWidth = 2.2;
      g.beginPath(); g.moveTo(34, 74.5); g.lineTo(90, 74.5); g.stroke();
      /* 콘 */
      sdCone(g, 28, 76, 1.15);
      sdCone(g, 96, 68, 0.95);
      /* 공 */
      Art.drawBall(g, 62, 82, 4.6);
    } else if (kind === 'medical') {
      /* 본관 */
      sdBox(g, 26, 36, 72, 49, 8, sdGrad(g, 0, 36, 0, 85, '#fdfbf1', '#e4dcc6'));
      sdShine(g, 30, 39, 26, 30, 6, 0.55);
      /* 지붕 띠 */
      sdBox(g, 21, 28, 82, 13, 6, sdGrad(g, 0, 28, 0, 41, '#e7dfc8', '#cabd9f'));
      /* 적십자 간판 */
      sdBox(g, 52, 8, 22, 22, 7, '#ffffff', '#ded6c0', 1.5);
      sdBox(g, 61.4, 12.5, 3.2, 13, 1.4, '#d8432c', false);
      sdBox(g, 56.6, 17.3, 13, 3.2, 1.4, '#d8432c', false);
      /* 문 */
      sdBox(g, 53, 60, 18, 25, 3.5, sdGrad(g, 0, 60, 0, 85, '#cfe2ea', '#9dc0cf'));
      g.strokeStyle = 'rgba(255,255,255,0.7)'; g.lineWidth = 1.1;
      g.beginPath(); g.moveTo(62, 60); g.lineTo(62, 85); g.stroke();
      /* 창문 */
      sdBox(g, 33, 50, 13, 11, 3, '#c7e6f2', '#b6cfd9', 1.2);
      sdBox(g, 78, 50, 13, 11, 3, '#c7e6f2', '#b6cfd9', 1.2);
      g.strokeStyle = 'rgba(255,255,255,0.8)'; g.lineWidth = 1;
      g.beginPath(); g.moveTo(33, 55.5); g.lineTo(46, 55.5); g.stroke();
      g.beginPath(); g.moveTo(78, 55.5); g.lineTo(91, 55.5); g.stroke();
      /* 구급 가방 */
      sdBox(g, 93, 68, 24, 17, 5, sdGrad(g, 0, 68, 0, 85, '#f7f4e7', '#ddd5be'));
      sdBox(g, 100.5, 64, 9, 4.5, 2, '#c9bfa4', SD_INK, 1.1);
      sdBox(g, 104.6, 72, 2.6, 8, 1.1, '#c8432f', false);
      sdBox(g, 101.8, 74.7, 8.2, 2.6, 1.1, '#c8432f', false);
    } else if (kind === 'shop') {
      /* 건물 */
      sdBox(g, 18, 44, 88, 44, 7, sdGrad(g, 0, 44, 0, 88, '#fbf4e0', '#e3d5b6'));
      /* 처마 */
      sdBox(g, 14, 31, 96, 12, 5, sdGrad(g, 0, 31, 0, 43, '#3f7050', '#2a4f38'));
      /* 차양 */
      sdScallops(g, 15, 109, 42, 11, '#e8563f', '#f6ecd6', 6);
      g.strokeStyle = SD_INK; g.lineWidth = 1.2;
      g.beginPath(); g.moveTo(15, 42); g.lineTo(109, 42); g.stroke();
      /* 쇼윈도 */
      sdBox(g, 26, 58, 40, 25, 4, sdGrad(g, 0, 58, 0, 83, '#d6eef6', '#a7cfdd'));
      sdShine(g, 28, 60, 36, 12, 3, 0.5);
      /* 진열: 유니폼 + 공 */
      g.fillStyle = '#c8432f';
      g.beginPath();
      g.moveTo(36, 66); g.lineTo(42, 63); g.lineTo(47, 66); g.lineTo(47, 78); g.lineTo(36, 78);
      g.closePath(); g.fill();
      g.strokeStyle = '#f2e6c4'; g.lineWidth = 1.4;
      g.beginPath(); g.moveTo(36, 66); g.lineTo(47, 66); g.stroke();
      Art.drawBall(g, 58, 74, 3.4);
      /* 문 */
      sdBox(g, 76, 56, 22, 32, 4, sdGrad(g, 0, 56, 0, 88, '#d8b483', '#b88f5c'));
      sdBox(g, 84, 56, 1.8, 32, 0.8, 'rgba(70,45,20,0.5)', false);
      /* 간판 공 */
      sdBox(g, 55, 12, 14, 14, 7, '#f7f4e8', '#d9d1bb', 1.3);
      Art.drawBall(g, 62, 19, 4.2);
      /* 화분 */
      sdBox(g, 22, 78, 9, 10, 2.4, '#b9754a');
      g.fillStyle = '#4f9a4a';
      g.beginPath(); g.ellipse(26.5, 74, 6, 4.5, 0, 0, Math.PI * 2); g.fill();
    } else if (kind === 'fanclub') {
      /* 스탠드 */
      sdBox(g, 16, 50, 92, 36, 8, sdGrad(g, 0, 50, 0, 86, '#e7dcc0', '#c9b998'));
      for (i = 0; i < 3; i++) {
        sdBox(g, 20 + i * 3, 55 + i * 8, 84 - i * 6, 7, 3, i % 2 ? '#d5c8a6' : '#ded2b3', 'rgba(60,70,50,0.35)', 1);
      }
      /* 관중 */
      var crowdCols = ['#e2553f', '#2f6fbf', '#f0b429', '#3d8f5c', '#8a5cd6', '#e0e6d8'];
      for (i = 0; i < 9; i++) {
        var cx = 26 + i * 9.4, cy = 56 + (i % 3) * 8;
        var cc = crowdCols[i % crowdCols.length];
        g.fillStyle = cc;
        g.beginPath(); g.arc(cx, cy, 2.6, 0, Math.PI * 2); g.fill();
        g.beginPath(); g.ellipse(cx, cy + 5, 3.4, 3.2, 0, 0, Math.PI * 2); g.fill();
        g.strokeStyle = 'rgba(28,42,35,0.55)'; g.lineWidth = 0.7;
        g.beginPath(); g.arc(cx, cy, 2.6, 0, Math.PI * 2); g.stroke();
      }
      /* 깃발 */
      sdFlag(g, 34, 50, 34, '#e2553f', 1.5);
      sdFlag(g, 62, 50, 40, '#2f6fbf', -1);
      sdFlag(g, 90, 50, 32, '#f0b429', 2);
      /* 배너 */
      sdBox(g, 44, 26, 36, 11, 4, '#f7f2e0', '#cfc5a8', 1.2);
      g.fillStyle = '#c8432f';
      g.beginPath(); g.arc(52, 31.5, 3.2, 0, Math.PI * 2); g.fill();
      g.fillStyle = '#3d6b48';
      for (i = 0; i < 3; i++) { sdBox(g, 59 + i * 6, 29.5, 4.4, 2, 1, '#3d6b48', false); }
      g.fillStyle = '#3d6b48';
      for (i = 0; i < 3; i++) { sdBox(g, 59 + i * 6, 32.5, 4.4, 1.6, 0.8, 'rgba(60,110,70,0.5)', false); }
    } else if (kind === 'academy') {
      /* v42 — 유소년 아카데미: 본관 + 미니 그라운드 + 깃발 */
      sdBox(g, 14, 54, 96, 34, 8, sdGrad(g, 0, 54, 0, 88, '#93d06a', '#4b8c3f'));
      sdBox(g, 22, 30, 54, 32, 6, sdGrad(g, 0, 30, 0, 62, '#fdfbf1', '#e3dcc6'));
      sdBox(g, 26, 34, 46, 6, 2, '#d8d0b6', false);
      for (i = 0; i < 4; i++) {
        sdBox(g, 27 + i * 11, 44, 7, 8, 2, sdGrad(g, 0, 44, 0, 52, '#bfe2ef', '#8dbccd'));
      }
      sdBox(g, 20, 24, 58, 8, 4, sdGrad(g, 0, 24, 0, 32, '#3f7050', '#2a4f38'));
      /* 미니 골대 */
      g.strokeStyle = '#f7f4e8'; g.lineWidth = 2;
      g.beginPath(); g.moveTo(80, 78); g.lineTo(80, 62); g.lineTo(104, 62); g.lineTo(104, 78); g.stroke();
      g.strokeStyle = 'rgba(255,255,255,0.45)'; g.lineWidth = 0.7;
      for (i = 1; i < 5; i++) { g.beginPath(); g.moveTo(80 + i * 4.8, 62); g.lineTo(80 + i * 4.8, 78); g.stroke(); }
      /* 공 */
      Art.drawBall(g, 68, 82, 4.2);
      /* 현수막 */
      sdBox(g, 84, 20, 30, 9, 3, '#f7f2e0', '#cfc5a8', 1.1);
      g.fillStyle = '#c8432f';
      for (i = 0; i < 3; i++) { sdBox(g, 88 + i * 7, 23, 5, 2.4, 1, '#c8432f', false); }
    } else {
      /* 카페 */
      sdBox(g, 20, 44, 84, 44, 8, sdGrad(g, 0, 44, 0, 88, '#fbf1dd', '#e5d3b2'));
      /* 차양 */
      sdBox(g, 16, 33, 92, 11, 5, sdGrad(g, 0, 33, 0, 44, '#3f7050', '#2a4f38'));
      sdScallops(g, 17, 107, 43, 10, '#f6ecd6', '#3f7050', 6);
      /* 창 */
      sdBox(g, 27, 56, 42, 26, 5, sdGrad(g, 0, 56, 0, 82, '#e8f4ea', '#bcd9cd'));
      sdShine(g, 29, 58, 38, 12, 4, 0.55);
      /* 컵 */
      sdBox(g, 37, 66, 14, 11, 3, '#fdfcf6', '#cfc7b2', 1.3);
      sdBox(g, 50, 68, 4, 6, 2, 'rgba(253,252,246,0.9)', '#cfc7b2', 1.1);
      g.fillStyle = '#8a5a34';
      g.beginPath(); g.ellipse(44, 67.2, 6, 1.8, 0, 0, Math.PI * 2); g.fill();
      /* 김 */
      g.strokeStyle = 'rgba(255,255,255,0.75)';
      g.lineWidth = 1.5;
      for (i = 0; i < 2; i++) {
        g.beginPath();
        g.moveTo(41 + i * 6, 63);
        g.quadraticCurveTo(38 + i * 6, 58, 42 + i * 6, 54);
        g.stroke();
      }
      /* 문 */
      sdBox(g, 78, 56, 20, 32, 4, sdGrad(g, 0, 56, 0, 88, '#c9a97a', '#a8845a'));
      sdBox(g, 86, 56, 1.6, 32, 0.8, 'rgba(80,52,24,0.45)', false);
      /* 테이블 · 의자 */
      sdBox(g, 96, 72, 20, 3.4, 1.6, '#8a5a3a');
      sdBox(g, 98, 75, 2.6, 9, 1.2, '#6b4529', false);
      sdBox(g, 112, 75, 2.6, 9, 1.2, '#6b4529', false);
    }

    /* 레벨 핍 (v42 — Lv.10까지 10칸) */
    var lv = level || 0;
    for (i = 0; i < 10; i++) {
      sdRR(g, 78 + i * 4.4, 91.5, 3.2, 4.2, 1.6);
      g.fillStyle = i < lv ? (i >= 5 ? '#57a9e0' : '#f0b429') : 'rgba(28,42,35,0.18)';
      g.fill();
      if (i < lv) { g.strokeStyle = i >= 5 ? '#2a6b97' : '#a87513'; g.lineWidth = 0.7; g.stroke(); }
    }
    return c;
  };

  Art.paintFacility = function (canvas, kind, level) {
    var fig = Art.facilityFig(kind, level);
    /* 표시 크기(40×33)보다 넉넉한 내부 해상도로 그려 어떤 화면에서도 또렷하게 */
    var dpr = Math.max(2.4, Math.min(3, (typeof global !== 'undefined' && global.devicePixelRatio) || 2));
    var w = 124, h = 100;
    canvas.width = Math.round(w * dpr);
    canvas.height = Math.round(h * dpr);
    var g = canvas.getContext('2d');
    g.clearRect(0, 0, canvas.width, canvas.height);
    g.imageSmoothingEnabled = true;
    g.drawImage(fig, 0, 0, canvas.width, canvas.height);
  };

  /* ── 스태프 SD 초상 (스카우터 안내원 · 코치 · 메디컬) ── */
  var STAFF_DEF = {
    scout: { skin: '#f0c8a0', hair: '#3a2a1a', uniform: '#2f8fc4', accent: '#f2e6c4', cap: 'scout', prop: 'clip' },
    coach: { skin: '#e8bd92', hair: '#4a3423', uniform: '#2b3a4a', accent: '#c8f169', cap: 'coach', prop: 'board' },
    medic: { skin: '#f7d3ae', hair: '#5a4632', uniform: '#f6f4ea', accent: '#d8432c', cap: 'medic', prop: 'cross' }
  };
  Art.staffFig = function (kind) {
    var d = STAFF_DEF[kind] || STAFF_DEF.scout;
    var W = 96, H = 112;
    var c = makeCanvas(W, H);
    var g = c.getContext('2d');
    g.lineJoin = 'round';
    g.lineCap = 'round';
    g.clearRect(0, 0, W, H);
    var skin = d.skin || '#f0c8a0';
    var skinD = shade(skin, -26);
    var skinL = shade(skin, 14);
    var hair = d.hair || '#3a2a1a';
    var hairD = shade(hair, -26);
    var uni = d.uniform || '#2f8fc4';
    var uniD = shade(uni, -34);

    /* 어깨 · 몸통 */
    g.beginPath();
    g.moveTo(10, 112);
    g.quadraticCurveTo(12, 82, 48, 78);
    g.quadraticCurveTo(84, 82, 86, 112);
    g.closePath();
    g.fillStyle = sdGrad(g, 0, 78, 0, 112, shade(uni, 16), uniD);
    g.fill();
    g.lineWidth = 1.9; g.strokeStyle = SD_INK; g.stroke();
    /* 셔츠 깃 */
    g.fillStyle = d.accent || '#f2e6c4';
    g.beginPath();
    g.moveTo(38, 79); g.lineTo(48, 92); g.lineTo(58, 79);
    g.lineTo(52, 77); g.lineTo(48, 84); g.lineTo(44, 77);
    g.closePath();
    g.fill();
    g.lineWidth = 1.1; g.strokeStyle = 'rgba(28,42,35,0.55)'; g.stroke();
    /* 목 */
    sdBox(g, 40, 66, 16, 16, 7, skin, SD_INK, 1.7);
    g.fillStyle = skinD;
    g.beginPath(); g.ellipse(48, 79, 8, 3.4, 0, 0, Math.PI * 2); g.fill();
    /* 귀 */
    g.fillStyle = skin;
    g.beginPath(); g.ellipse(24, 44, 4.2, 6, 0, 0, Math.PI * 2); g.fill();
    g.beginPath(); g.ellipse(72, 44, 4.2, 6, 0, 0, Math.PI * 2); g.fill();
    g.lineWidth = 1.6; g.strokeStyle = SD_INK;
    g.beginPath(); g.ellipse(24, 44, 4.2, 6, 0, 0, Math.PI * 2); g.stroke();
    g.beginPath(); g.ellipse(72, 44, 4.2, 6, 0, 0, Math.PI * 2); g.stroke();
    /* 얼굴 */
    sdBox(g, 27, 22, 42, 46, 19, sdGrad(g, 27, 22, 69, 68, skinL, skin));
    g.save();
    sdRR(g, 27, 22, 42, 46, 19);
    g.clip();
    g.fillStyle = 'rgba(255,255,255,0.20)';
    g.beginPath(); g.ellipse(38, 34, 8, 11, -0.35, 0, Math.PI * 2); g.fill();
    g.fillStyle = skinD;
    g.beginPath(); g.ellipse(66, 46, 9, 14, 0.2, 0, Math.PI * 2); g.fill();
    g.restore();
    /* 눈썹 · 눈 */
    g.strokeStyle = hairD;
    g.lineWidth = 2.2;
    g.beginPath(); g.moveTo(35, 40); g.quadraticCurveTo(39, 37.6, 43, 39.4); g.stroke();
    g.beginPath(); g.moveTo(53, 39.4); g.quadraticCurveTo(57, 37.6, 61, 40); g.stroke();
    var eyes = [[39, 47], [57, 47]];
    for (var e = 0; e < 2; e++) {
      g.fillStyle = '#ffffff';
      g.beginPath(); g.ellipse(eyes[e][0], eyes[e][1], 4.4, 4.9, 0, 0, Math.PI * 2); g.fill();
      g.fillStyle = '#243029';
      g.beginPath(); g.arc(eyes[e][0] + 0.4, eyes[e][1] + 0.5, 2.5, 0, Math.PI * 2); g.fill();
      g.fillStyle = 'rgba(255,255,255,0.95)';
      g.beginPath(); g.arc(eyes[e][0] + 1.5, eyes[e][1] - 1.3, 0.85, 0, Math.PI * 2); g.fill();
      g.strokeStyle = SD_INK; g.lineWidth = 0.9;
      g.beginPath(); g.ellipse(eyes[e][0], eyes[e][1], 4.4, 4.9, 0, 0, Math.PI * 2); g.stroke();
    }
    /* 코 · 입 */
    g.strokeStyle = shade(skin, -52);
    g.lineWidth = 1.3;
    g.beginPath(); g.moveTo(48, 52); g.quadraticCurveTo(49.4, 56, 47.4, 57.2); g.stroke();
    g.strokeStyle = '#a8442e';
    g.lineWidth = 1.7;
    g.beginPath(); g.moveTo(44, 61); g.quadraticCurveTo(48, 63.4, 52, 61); g.stroke();
    /* 볼터치 */
    g.fillStyle = 'rgba(226,120,96,0.20)';
    g.beginPath(); g.ellipse(35, 55, 4.6, 2.8, 0, 0, Math.PI * 2); g.fill();
    g.beginPath(); g.ellipse(61, 55, 4.6, 2.8, 0, 0, Math.PI * 2); g.fill();
    /* 헤어 */
    g.fillStyle = hair;
    g.beginPath();
    g.moveTo(26, 40);
    g.quadraticCurveTo(24, 16, 48, 15);
    g.quadraticCurveTo(72, 16, 70, 40);
    g.quadraticCurveTo(66, 30, 56, 28);
    g.quadraticCurveTo(44, 26, 34, 31);
    g.quadraticCurveTo(28, 33, 26, 40);
    g.closePath();
    g.fill();
    g.lineWidth = 1.7; g.strokeStyle = SD_INK; g.stroke();
    g.fillStyle = 'rgba(255,255,255,0.16)';
    g.beginPath(); g.ellipse(38, 24, 8, 4, -0.5, 0, Math.PI * 2); g.fill();
    /* 모자 */
    if (d.cap === 'scout') {
      g.fillStyle = '#23445c';
      g.beginPath();
      g.moveTo(26, 30); g.quadraticCurveTo(28, 12, 48, 11); g.quadraticCurveTo(68, 12, 70, 30);
      g.closePath(); g.fill();
      g.lineWidth = 1.7; g.strokeStyle = SD_INK; g.stroke();
      sdBox(g, 22, 28, 52, 6, 3, '#2f5d7d', SD_INK, 1.6);
      g.fillStyle = d.accent; g.beginPath(); g.arc(48, 19, 3.4, 0, Math.PI * 2); g.fill();
    } else if (d.cap === 'coach') {
      g.fillStyle = '#2b3a4a';
      g.beginPath();
      g.moveTo(27, 28); g.quadraticCurveTo(30, 14, 48, 13); g.quadraticCurveTo(66, 14, 69, 28);
      g.closePath(); g.fill();
      g.lineWidth = 1.7; g.strokeStyle = SD_INK; g.stroke();
      sdBox(g, 20, 26, 56, 5.5, 2.6, '#3d5266', SD_INK, 1.5);
      g.fillStyle = d.accent; g.fillRect(46, 15, 5, 2.4);
    } else {
      g.fillStyle = '#fbfaf4';
      sdBox(g, 30, 12, 36, 13, 5, '#fbfaf4', SD_INK, 1.5);
      sdBox(g, 45.4, 14.6, 5.2, 8, 1.6, '#d8432c', false);
      sdBox(g, 41.4, 18.2, 13.2, 2.8, 1.2, '#d8432c', false);
    }
    /* 가슴 소품 */
    if (d.prop === 'clip') {
      sdBox(g, 52, 88, 26, 22, 3, '#f7f4e8', SD_INK, 1.5);
      g.fillStyle = '#b9c4c9';
      for (var r = 0; r < 4; r++) { sdBox(g, 56, 92 + r * 4, 18, 1.6, 0.8, r === 0 ? '#c8432f' : 'rgba(90,105,100,0.55)', false); }
      sdBox(g, 56, 84, 12, 6, 2, '#c9d2d6', SD_INK, 1.2);
    } else if (d.prop === 'board') {
      sdBox(g, 54, 88, 28, 20, 3, '#2f6b4a', SD_INK, 1.5);
      g.strokeStyle = 'rgba(255,255,255,0.78)'; g.lineWidth = 1.1;
      g.beginPath(); g.moveTo(58, 104); g.lineTo(78, 104); g.stroke();
      g.beginPath(); g.arc(68, 96, 4.4, 0, Math.PI * 2); g.stroke();
      g.beginPath(); g.moveTo(68, 90); g.lineTo(68, 102); g.stroke();
      g.fillStyle = '#ffe28a';
      for (var q = 0; q < 3; q++) { g.beginPath(); g.arc(60 + q * 6, 93 + (q % 2) * 5, 1.5, 0, Math.PI * 2); g.fill(); }
    } else {
      sdBox(g, 53, 86, 24, 24, 4, '#fbfaf4', SD_INK, 1.5);
      sdBox(g, 63.4, 90, 3.2, 15, 1.3, '#d8432c', false);
      sdBox(g, 57.6, 95.9, 15, 3.2, 1.3, '#d8432c', false);
      /* 청진기 */
      g.strokeStyle = '#3d4a55'; g.lineWidth = 2;
      g.beginPath(); g.moveTo(40, 84); g.quadraticCurveTo(34, 96, 44, 100); g.stroke();
      g.fillStyle = '#9fb4c0';
      g.beginPath(); g.arc(44, 100, 2.6, 0, Math.PI * 2); g.fill();
    }
    return c;
  };

  Art.paintStaff = function (canvas, kind) {
    var fig = Art.staffFig(kind);
    var dpr = Math.max(2, Math.min(3, (typeof global !== 'undefined' && global.devicePixelRatio) || 2));
    canvas.width = Math.round(96 * dpr);
    canvas.height = Math.round(112 * dpr);
    var g = canvas.getContext('2d');
    g.clearRect(0, 0, canvas.width, canvas.height);
    g.imageSmoothingEnabled = true;
    g.drawImage(fig, 0, 0, canvas.width, canvas.height);
  };

  /* ── 선수 목록형 카드용 S/T/P 게이지 ── */
  Art.gaugeHTML = function (v, cls) {
    var pct = clamp(v, 0, 10) * 10;
    return '<span class="gauge ' + (cls || '') + '"><i style="width:' + pct + '%"></i></span>';
  };

  /* ───────── 일러스트 · SD 스프라이트 ───────── */
  function pad2(n) { return (n < 10 ? '0' : '') + n; }
  /* 파일명: p01~p99 (2자리) / p100~p330 (3자리) */
  function pad3(n) { return n < 10 ? '0' + n : String(n); }

  Art.assetPrefix = '';
  Art.portraitSrc = function (p) {
    var n = (p && p.pic) ? p.pic : 1;
    return Art.assetPrefix + 'assets/portraits/p' + pad3(n) + '.png';
  };
  /* m33~m50 신규 감독 일러스트(m33~m50.png)가 함께 배포되므로 폴백을 쓰지 않는다. */
  var MGR_ART_MAX = 50;
  function mgrArtNo(mgr) {
    var n = parseInt((mgr && mgr.id) ? String(mgr.id).replace(/[^0-9]/g, '') : '1', 10) || 1;
    if (n > MGR_ART_MAX) { n = ((n - MGR_ART_MAX - 1) % MGR_ART_MAX) + 1; }
    return (n < 10 ? '0' : '') + n;
  }
  Art.managerPortrait = function (mgr) {
    return 'assets/managers/m' + mgrArtNo(mgr) + '.png';
  };
  Art.managerHead = function (mgr) {
    return 'assets/managers/head/m' + mgrArtNo(mgr) + '.png';
  };
  /* v167 — 감독 8등신 전신(비서 전신과 같은 규격: 높이 1071 · 투명 webp). 50명 전원 보유.
     그림이 없는 감독은 hasManagerTall 이 false 라서 상세창이 SD 전신만 보여 준다. */
  var MGR_TALL = {}, mtNo;
  for (mtNo = 1; mtNo <= MGR_ART_MAX; mtNo++) { MGR_TALL[(mtNo < 10 ? '0' : '') + mtNo] = 1; }
  Art.managerTall = function (mgr) {
    return 'assets/managers/tall/m' + mgrArtNo(mgr) + '.webp';
  };
  Art.hasManagerTall = function (mgr) {
    return !!MGR_TALL[mgrArtNo(mgr)];
  };
  Art.headSrc = function (p) {
    var n = (p && p.pic) ? p.pic : 1;
    return Art.assetPrefix + 'assets/portraits/head/p' + pad3(n) + '.png';
  };
  /* 카드 · 전술판용 일러스트 태그 */
  Art.portraitTag = function (p, cls, kind) {
    var src = kind === 'head' ? Art.headSrc(p) : Art.portraitSrc(p);
    return '<img class="' + (cls || '') + '" src="' + src + '" alt="" draggable="false" loading="lazy">';
  };

  var CHIBI_W = 44, CHIBI_H = 62, CHIBI_S = 3;
  var chibiCache = {};

  /* 2.5등신 SD 스프라이트 (일러스트의 헤어·피부·유니폼 색 매칭) */
  Art.chibi = function (p, kit, frame, face) {
    frame = ((frame || 0) % 4 + 4) % 4;
    face = face >= 0 ? 1 : -1;
    var key = p.id + '|' + (kit.shirt) + '|' + (kit.shorts) + '|' + frame + '|' + face + '|' + (p.pic || 0) + '|' + (p.number || 0);
    if (chibiCache[key]) { return chibiCache[key]; }
    var meta = DS.picMeta(p);
    var cv = makeCanvas(CHIBI_W * CHIBI_S, CHIBI_H * CHIBI_S);
    var g = cv.getContext('2d');
    g.setTransform(CHIBI_S, 0, 0, CHIBI_S, 0, 0);
    g.lineJoin = 'round'; g.lineCap = 'round';

    var shirt = kit.shirt || '#c8432f';
    var shorts = kit.shorts || '#1c2a25';
    var trim = kit.trim || '#f1e7cf';
    var skin = meta.skin || '#f2c9a2';
    var skinD = shade(skin, -26);
    var hair = meta.color || '#3a2a1a';
    var hairD = shade(hair, -34);
    var ink = '#141d1a';
    var out = function (w) { g.lineWidth = w || 1.05; g.strokeStyle = ink; };

    var swing = [1, 0, -1, 0][frame];
    var lift = frame === 1 ? 1 : (frame === 3 ? 0.4 : 0);
    var bob = frame % 2 === 0 ? 0 : 0.5;
    g.translate(0, bob);

    function boot(x, y, dir) {
      g.save();
      g.translate(x, y);
      if (dir < 0) { g.scale(-1, 1); }
      g.fillStyle = '#20262a';
      g.beginPath();
      g.moveTo(-3.2, 0);
      g.lineTo(2.2, 0);
      g.quadraticCurveTo(4.6, 0.4, 4.4, 2.1);
      g.lineTo(-3.4, 2.1);
      g.closePath(); g.fill();
      out(0.9); g.stroke();
      g.fillStyle = trim;
      g.fillRect(-3.2, 0.5, 6.6, 0.9);
      g.restore();
    }
    function leg(hipX, dir, phase) {
      var footX = hipX + dir * (2.4 + phase * 2.6);
      var footY = 57.2 - (phase > 0 ? 3.2 : 0);
      var kneeX = hipX + dir * (1.2 + phase * 1.4);
      var kneeY = (48 + footY) / 2 - 0.6;
      g.strokeStyle = skin; g.lineWidth = 3.5;
      g.beginPath(); g.moveTo(hipX, 45.4); g.lineTo(kneeX, kneeY); g.lineTo(footX, footY - 1.5); g.stroke();
      /* 스타킹 */
      g.strokeStyle = trim; g.lineWidth = 3.6;
      g.beginPath(); g.moveTo(kneeX, kneeY); g.lineTo(footX, footY - 1.6); g.stroke();
      g.strokeStyle = shirt;
      g.beginPath(); g.moveTo(kneeX, kneeY + 0.4); g.lineTo(footX - (footX - kneeX) * 0.35, footY - 1.9); g.stroke();
      boot(footX, footY - 1.6, dir);
      return { x: footX, y: footY };
    }
    function arm(shX, shY, dir, phase, back) {
      var handX = shX + dir * (2.2 + phase * 2.2);
      var handY = shY + 8.4 - phase * 2.4;
      g.strokeStyle = back ? shade(skin, -18) : skin;
      g.lineWidth = 3.2;
      g.beginPath(); g.moveTo(shX, shY); g.lineTo(shX + dir * 1.6, shY + 4.4); g.lineTo(handX, handY); g.stroke();
      /* 소매 */
      g.strokeStyle = shirt; g.lineWidth = 3.6;
      g.beginPath(); g.moveTo(shX, shY); g.lineTo(shX + dir * 1.7, shY + 3.6); g.stroke();
      g.fillStyle = back ? shade(skin, -18) : skin;
      g.beginPath(); g.arc(handX, handY, 1.7, 0, Math.PI * 2); g.fill();
    }

    /* 뒤쪽 팔 · 다리 */
    arm(12.6, 31.4, -1, -swing, true);
    leg(19.2, -1, -swing * 0.9 + (frame === 1 ? 0.6 : 0));

    /* 몸통 (유니폼) */
    var bodyG = g.createLinearGradient(13, 27, 31, 43);
    bodyG.addColorStop(0, shade(shirt, 16));
    bodyG.addColorStop(0.55, shirt);
    bodyG.addColorStop(1, shade(shirt, -26));
    g.fillStyle = bodyG;
    g.beginPath();
    g.moveTo(14.6, 27.6);
    g.quadraticCurveTo(22, 25.4, 29.4, 27.6);
    g.quadraticCurveTo(32.4, 33, 31.4, 42.6);
    g.quadraticCurveTo(22, 44.8, 12.6, 42.6);
    g.quadraticCurveTo(11.6, 33, 14.6, 27.6);
    g.closePath(); g.fill();
    out(1.1); g.stroke();
    /* 어깨 트림 · 칼라 */
    g.fillStyle = trim;
    g.beginPath();
    g.moveTo(14.8, 27.4); g.quadraticCurveTo(12.4, 29.6, 12.8, 32.2);
    g.lineTo(16.4, 31.6); g.quadraticCurveTo(16.6, 29.2, 17.8, 27.4);
    g.closePath(); g.fill();
    g.beginPath();
    g.moveTo(29.2, 27.4); g.quadraticCurveTo(31.6, 29.6, 31.2, 32.2);
    g.lineTo(27.6, 31.6); g.quadraticCurveTo(27.4, 29.2, 26.2, 27.4);
    g.closePath(); g.fill();
    g.strokeStyle = trim; g.lineWidth = 1.1;
    g.beginPath(); g.moveTo(19.4, 26.6); g.quadraticCurveTo(22, 29.2, 24.6, 26.6); g.stroke();
    /* 등번호 */
    if (p.number) {
      g.fillStyle = 'rgba(255,255,255,0.9)';
      g.font = 'bold 6px system-ui, sans-serif';
      g.textAlign = 'center'; g.textBaseline = 'middle';
      g.fillText(String(p.number), 22, 36.4);
    }
    /* 반바지 */
    g.fillStyle = shorts;
    g.beginPath();
    g.moveTo(13.4, 42.2); g.quadraticCurveTo(22, 44.4, 30.6, 42.2);
    g.lineTo(30, 47.6); g.quadraticCurveTo(26, 48.8, 22.6, 47.4);
    g.quadraticCurveTo(18, 48.8, 14, 47.6);
    g.closePath(); g.fill();
    out(1); g.stroke();
    g.strokeStyle = trim; g.lineWidth = 0.8;
    g.beginPath(); g.moveTo(14, 44.4); g.lineTo(30, 44.4); g.stroke();

    /* 앞쪽 다리 · 팔 */
    leg(24.8, 1, swing);
    arm(31.4, 31.4, 1, swing, false);

    /* 목 */
    g.fillStyle = skinD;
    g.fillRect(20, 24.6, 4, 3.6);

    /* 머리 */
    g.save();
    var hx = 22, hy = 14.6;
    /* 헤어 뒷면 */
    g.fillStyle = hairD;
    if (meta.hair === 'afro') {
      g.beginPath(); g.arc(hx, hy - 1.5, 13.4, 0, Math.PI * 2); g.fill();
    } else if (meta.hair === 'ponytail' || meta.hair === 'braids') {
      g.beginPath();
      g.ellipse(hx + 9.6, hy + 2.2, 4.6, 8.2, -0.35, 0, Math.PI * 2);
      g.fill();
      out(1); g.stroke();
    }
    g.fillStyle = skin;
    g.beginPath();
    g.ellipse(hx, hy, 10.4, 10.9, 0, 0, Math.PI * 2);
    g.fill();
    out(1); g.stroke();

    /* 헤어 앞면 */
    g.fillStyle = hair;
    var style = meta.hair || 'spiky';
    g.beginPath();
    if (style === 'spiky') {
      g.moveTo(hx - 10.4, hy + 1.6);
      g.quadraticCurveTo(hx - 12.4, hy - 8, hx - 6.2, hy - 10.4);
      g.lineTo(hx - 7.4, hy - 14.2);
      g.lineTo(hx - 2.2, hy - 11.2);
      g.lineTo(hx - 0.4, hy - 15.6);
      g.lineTo(hx + 3.4, hy - 11.4);
      g.lineTo(hx + 6.6, hy - 14.6);
      g.lineTo(hx + 7.2, hy - 9.8);
      g.quadraticCurveTo(hx + 12.6, hy - 7, hx + 10.4, hy + 1.4);
      g.quadraticCurveTo(hx + 8.2, hy - 5.4, hx + 4.2, hy - 6.4);
      g.quadraticCurveTo(hx - 2.4, hy - 3.4, hx - 5.2, hy - 5.2);
      g.quadraticCurveTo(hx - 8.2, hy - 4.4, hx - 10.4, hy + 1.6);
    } else if (style === 'undercut' || style === 'swoop' || style === 'silver') {
      g.moveTo(hx - 10.6, hy + 1.2);
      g.quadraticCurveTo(hx - 12.6, hy - 8.6, hx - 5.4, hy - 10.8);
      g.quadraticCurveTo(hx + 2.6, hy - 13.4, hx + 8.6, hy - 9.4);
      g.lineTo(hx + 11.4, hy - 6.2);
      g.quadraticCurveTo(hx + 4.4, hy - 8.2, hx + 1.4, hy - 5.6);
      g.quadraticCurveTo(hx - 3.4, hy - 3.2, hx - 10.6, hy + 1.2);
    } else if (style === 'mohawk') {
      g.moveTo(hx - 10.2, hy + 0.8);
      g.quadraticCurveTo(hx - 8.6, hy - 7.6, hx - 3.2, hy - 9.6);
      g.lineTo(hx - 1.6, hy - 14.6);
      g.lineTo(hx + 2.4, hy - 10.2);
      g.lineTo(hx + 5.4, hy - 14.2);
      g.lineTo(hx + 6.2, hy - 9.2);
      g.quadraticCurveTo(hx + 10.4, hy - 6.4, hx + 10.2, hy + 0.8);
      g.quadraticCurveTo(hx + 5.4, hy - 4.6, hx, hy - 5.4);
      g.quadraticCurveTo(hx - 5.6, hy - 4.4, hx - 10.2, hy + 0.8);
    } else if (style === 'buzz') {
      g.moveTo(hx - 10.2, hy - 1.4);
      g.quadraticCurveTo(hx - 8.4, hy - 10.4, hx, hy - 11.2);
      g.quadraticCurveTo(hx + 8.4, hy - 10.4, hx + 10.2, hy - 1.4);
      g.quadraticCurveTo(hx + 4, hy - 6.6, hx, hy - 6.6);
      g.quadraticCurveTo(hx - 4, hy - 6.6, hx - 10.2, hy - 1.4);
    } else if (style === 'afro') {
      g.moveTo(hx - 11.4, hy - 0.6);
      g.arc(hx, hy - 1.8, 12.6, Math.PI * 0.95, Math.PI * 2.1);
      g.quadraticCurveTo(hx + 4.6, hy - 8.4, hx, hy - 6.4);
      g.quadraticCurveTo(hx - 5.2, hy - 8.2, hx - 11.4, hy - 0.6);
    } else if (style === 'braids') {
      g.moveTo(hx - 10.4, hy - 0.4);
      g.quadraticCurveTo(hx - 9.6, hy - 10.6, hx, hy - 11.4);
      g.quadraticCurveTo(hx + 9.6, hy - 10.6, hx + 10.4, hy - 0.4);
      g.quadraticCurveTo(hx + 4.8, hy - 6.6, hx, hy - 6.6);
      g.quadraticCurveTo(hx - 4.8, hy - 6.6, hx - 10.4, hy - 0.4);
    } else {
      g.moveTo(hx - 10.4, hy + 0.6);
      g.quadraticCurveTo(hx - 10.6, hy - 9.6, hx, hy - 10.6);
      g.quadraticCurveTo(hx + 10.6, hy - 9.6, hx + 10.4, hy + 0.6);
      g.quadraticCurveTo(hx + 5, hy - 5.6, hx, hy - 5.6);
      g.quadraticCurveTo(hx - 5, hy - 5.6, hx - 10.4, hy + 0.6);
    }
    g.closePath(); g.fill();
    out(0.9); g.stroke();

    /* 눈 · 눈썹 · 입 */
    g.fillStyle = '#20262c';
    g.beginPath(); g.ellipse(hx - 4.2, hy + 2.2, 1.85, 2.7, 0, 0, Math.PI * 2); g.fill();
    g.beginPath(); g.ellipse(hx + 4.2, hy + 2.2, 1.85, 2.7, 0, 0, Math.PI * 2); g.fill();
    g.fillStyle = '#ffffff';
    g.beginPath(); g.arc(hx - 4.9, hy + 1.1, 0.75, 0, Math.PI * 2); g.fill();
    g.beginPath(); g.arc(hx + 3.5, hy + 1.1, 0.75, 0, Math.PI * 2); g.fill();
    g.strokeStyle = hairD; g.lineWidth = 1;
    g.beginPath(); g.moveTo(hx - 6.4, hy - 1.4); g.lineTo(hx - 2.6, hy - 2.2); g.stroke();
    g.beginPath(); g.moveTo(hx + 6.4, hy - 1.4); g.lineTo(hx + 2.6, hy - 2.2); g.stroke();
    g.strokeStyle = '#8a4a3c'; g.lineWidth = 0.8;
    g.beginPath(); g.arc(hx, hy + 5.2, 1.6, 0.25, Math.PI - 0.25); g.stroke();
    g.restore();

    chibiCache[key] = cv;
    return cv;
  };

  /* ───────── 피치용 2.5등신 SD v6 — 일러스트 얼굴 + 유니폼 디테일 + 포즈 애니메이션 ───────── */
  var SD_W = 60, SD_H = 84, SD_S = 2.0;
  var sdCache = {};
  var headImgCache = {};

  /* 얼굴 크롭 실측 사각형(p01~p330) — 일러스트마다 여백·구도가 달라 얼굴만 잘라 쓴다 */
  var HEAD_BOX_RAW = '-21,-6,283;-21,-6,283;-21,-6,283;-21,-6,283;-21,-6,283;-21,-6,283;-21,-6,283;-21,-6,283;-21,-6,283;-21,-6,283;-21,-6,283;-21,-6,283;-21,-6,283;-21,-6,283;-21,-6,283;-21,-6,283;-21,-6,283;-21,-6,283;-21,-6,283;-21,-6,283;-21,-6,283;-21,-6,283;-20,-5,269;-21,-6,283;-21,-6,279;-7,-5,253;-20,-5,273;-21,-6,283;-21,-6,283;-21,-6,283;-21,-6,283;-21,-6,283;42,-2,121;53,-3,133;31,-4,160;30,-3,138;31,-4,164;53,-3,112;65,-2,103;74,-2,109;36,-3,147;36,-3,148;37,-3,142;76,-2,97;29,-4,193;22,-4,177;45,-3,148;33,-4,178;53,-3,146;39,-3,161;28,-4,205;8,-5,224;34,-3,145;23,-3,165;52,-3,141;26,-3,149;22,-3,159;15,-4,195;17,-3,171;10,-4,197;52,-3,142;11,-4,192;16,-4,186;12,-5,210;22,-4,168;15,-4,184;12,-5,208;5,-4,192;27,-4,182;9,-4,182;-13,-5,269;58,-4,179;13,-3,171;13,-4,213;6,-5,227;-1,-4,217;-2,-5,240;6,-4,178;34,-4,182;4,-5,230;55,-3,132;63,-3,134;60,-3,118;33,-3,130;35,-3,133;38,-3,135;64,-3,141;90,-3,127;60,-3,108;19,-4,174;63,-3,151;53,-2,121;-12,-5,243;24,-4,162;26,-4,197;-16,-5,273;49,-4,188;40,-3,138;63,-3,136;33,-2,121;20,-4,211;45,-3,138;-21,-6,276;44,-3,130;63,-3,149;30,-4,160;21,-3,127;26,-3,161;28,-4,182;59,-4,185;48,-2,109;23,-4,201;34,-3,165;24,-4,181;21,-4,188;59,-4,152;36,-4,166;16,-4,198;47,-3,140;25,-4,156;12,-4,184;31,-4,172;42,-3,149;2,-4,191;32,-3,175;58,-4,152;39,-3,155;88,-3,139;71,-2,121;40,-4,191;59,-3,134;-3,-5,244;13,-5,206;34,-3,134;40,-4,182;47,-3,151;36,-3,133;6,-4,225;30,-3,155;63,-3,126;17,-4,172;48,-3,145;16,-4,160;18,-5,218;51,-3,145;25,-4,179;25,-3,147;8,-4,192;38,-4,187;-7,-3,138;-3,-5,241;32,-3,146;15,-4,184;36,-4,179;-19,-5,273;25,-4,189;39,-4,162;41,-3,171;40,-3,159;7,-5,231;47,-3,167;35,-3,146;49,-4,168;31,-3,173;27,-4,166;49,-4,152;50,-3,142;28,-4,152;63,-3,149;32,-4,181;36,-4,166;30,-4,186;57,-4,158;30,-4,166;55,-4,156;23,-4,178;46,-3,139;17,-4,185;28,-4,186;63,-3,132;19,-4,186;25,-4,166;27,-3,165;11,-4,200;53,-3,149;35,-3,173;36,-4,156;43,-3,175;61,-3,132;65,-3,138;51,-3,132;25,-3,151;32,-4,168;37,-3,143;65,-3,116;39,-3,143;48,-3,169;47,-3,143;29,-4,194;49,-3,130;75,-3,102;32,-4,198;34,-3,133;66,-3,126;6,-4,225;23,-4,215;26,-3,149;56,-3,136;65,-3,143;78,-3,106;44,-3,136;24,-3,167;59,-3,145;85,-2,100;-5,-5,244;11,-5,206;28,-4,195;44,-3,142;28,-4,181;29,-3,173;21,-5,208;25,-3,165;43,-3,159;26,-4,174;12,-4,217;84,-3,128;36,-3,153;33,-3,134;41,-4,162;20,-4,160;46,-3,149;48,-3,139;16,-4,188;30,-3,143;1,-5,233;54,-4,158;43,-4,178;56,-3,134;14,-5,233;59,-4,162;36,-3,159;50,-4,164;8,-3,173;33,-3,169;7,-4,215;48,-3,130;8,-3,167;19,-4,194;10,-4,205;20,-4,189;42,-3,142;80,-3,135;-13,-5,273;-3,-5,237;34,-3,138;44,-3,141;70,-3,149;13,-5,232;42,-3,134;-14,-4,188;50,-4,166;37,-4,172;-2,-5,218;31,-4,166;80,-3,155;28,-3,171;75,-3,130;6,-5,241;18,-3,145;7,-4,217;32,-4,189;-1,-5,227;59,-4,180;7,-5,226;24,-3,167;12,-4,185;17,-4,197;9,-4,192;17,-4,168;14,-3,145;19,-3,149;10,-3,161;31,-5,210;33,-3,165;72,-4,160;7,-4,187;41,-3,169;-17,-5,259;9,-4,160;59,-4,152;-10,-4,197;19,-3,173;51,-3,146;44,-3,147;33,-3,146;7,-5,250;9,-5,244;35,-4,207;-11,-5,210;46,-3,133;39,-4,186;-10,-6,270;53,-3,140;-12,-3,161;47,-5,206;28,-3,143;3,-4,186;14,-3,146;-15,-5,265;40,-4,217;-8,-5,265;23,-4,195;62,-3,141;13,-4,162;37,-4,179;0,-4,194;-11,-4,205;-1,-5,261;53,-4,160;-10,-3,173;32,-4,164;29,-3,161;2,-4,193;54,-4,164;-16,-4,217;28,-4,172;58,-3,133;24,-3,169;71,-3,127;31,-4,152';
  var HEAD_BOX = null;
  function headBox(n) {
    if (!HEAD_BOX) {
      HEAD_BOX = {};
      var arr = HEAD_BOX_RAW.split(';'), i, q;
      for (i = 0; i < arr.length; i++) {
        q = arr[i].split(',');
        HEAD_BOX[i + 1] = { x: +q[0], y: +q[1], s: +q[2] };
      }
    }
    return HEAD_BOX[n] || { x: -21, y: -6, s: 283 };
  }
  Art.headBox = headBox;

  /* 일러스트 얼굴(head/*.png) 이미지 로더 — 한 번만 생성 */
  Art.headImage = function (p) {
    var n = (p && p.pic) ? p.pic : 1;
    if (headImgCache[n]) { return headImgCache[n]; }
    if (typeof Image === 'undefined') { return null; }
    var img = new Image();
    img.src = Art.assetPrefix + 'assets/portraits/head/p' + pad3(n) + '.png';
    headImgCache[n] = img;
    return img;
  };
  /* 이미지가 디코드되면 complete 플래그가 늦게 서는 브라우저가 있어 naturalWidth 로 판정 */
  Art.headReady = function (p) {
    var img = Art.headImage(p);
    return !!(img && (img.naturalWidth || img.width) > 0);
  };
  /* 경기 전 얼굴 이미지 프리로드 — 첫 프레임부터 얼굴이 뜨도록 */
  Art.preloadHeads = function (list) {
    var i;
    for (i = 0; i < (list || []).length; i++) { Art.headImage(list[i] && list[i].player ? list[i].player : list[i]); }
  };

  /* 유니폼 패턴 — 같은 유니폼은 항상 같은 디자인 (0 단색 · 1 세로줄 · 2 가로밴드 · 3 새시 · 4 어깨배색) */
  var KIT_STYLE = {};
  function kitStyleOf(kit) {
    var k = (kit && kit.shirt ? kit.shirt : '#888888') + '|' + (kit && kit.trim ? kit.trim : '#ffffff') + '|' + (kit && kit.shorts ? kit.shorts : '#222222');
    if (KIT_STYLE[k] != null) { return KIT_STYLE[k]; }
    var h = 7, i;
    for (i = 0; i < k.length; i++) { h = (h * 37 + k.charCodeAt(i)) % 99991; }
    KIT_STYLE[k] = h % 5;
    return KIT_STYLE[k];
  }

  /* 헤어 실루엣 — 일러스트 얼굴 뒤로 삐져나오는 머리카락 (스타일별로 모양이 다르다) */
  function hairBackPath(g, st, cx, cy, hair) {
    g.save();
    g.beginPath();
    g.rect(cx - 17, cy - 24, 34, 24.6);   /* 머리 위쪽(정수리)만 노출 */
    g.clip();
    g.fillStyle = hair;
    if (st === 'afro') {
      g.beginPath(); g.ellipse(cx, cy - 2.0, 14.8, 14.6, 0, 0, Math.PI * 2); g.fill();
    } else if (st === 'mohawk') {
      g.beginPath();
      g.moveTo(cx - 12, cy - 3);
      g.quadraticCurveTo(cx - 4, cy - 20, cx + 1, cy - 19);
      g.quadraticCurveTo(cx + 8, cy - 18, cx + 12, cy - 3);
      g.closePath(); g.fill();
    } else if (st === 'spiky') {
      g.beginPath();
      g.moveTo(cx - 13.6, cy - 1);
      g.lineTo(cx - 16.5, cy - 12);
      g.lineTo(cx - 9.5, cy - 11.5);
      g.lineTo(cx - 9.5, cy - 20.5);
      g.lineTo(cx - 2.5, cy - 14.5);
      g.lineTo(cx + 1.5, cy - 22);
      g.lineTo(cx + 6.5, cy - 14);
      g.lineTo(cx + 12.5, cy - 18.5);
      g.lineTo(cx + 12.5, cy - 9.5);
      g.lineTo(cx + 16.6, cy - 11);
      g.lineTo(cx + 13.8, cy - 1);
      g.closePath(); g.fill();
    } else if (st === 'ponytail' || st === 'braids') {
      g.beginPath(); g.ellipse(cx, cy - 2.4, 14.0, 14.8, 0, 0, Math.PI * 2); g.fill();
      g.beginPath();
      g.moveTo(cx - 12.6, cy + 1);
      g.quadraticCurveTo(cx - 20, cy + 6, cx - 17.4, cy + 15);
      g.quadraticCurveTo(cx - 13.4, cy + 8, cx - 10.6, cy + 4);
      g.closePath(); g.fill();
      if (st === 'braids') {
        g.beginPath();
        g.moveTo(cx + 12.4, cy + 2);
        g.quadraticCurveTo(cx + 18.6, cy + 9, cx + 15.6, cy + 17);
        g.quadraticCurveTo(cx + 12.4, cy + 9, cx + 10.4, cy + 5);
        g.closePath(); g.fill();
      }
    } else if (st === 'wavy' || st === 'long') {
      g.beginPath(); g.ellipse(cx, cy - 1.0, 14.4, 15.2, 0, 0, Math.PI * 2); g.fill();
      g.beginPath();
      g.moveTo(cx - 14.4, cy + 1);
      g.quadraticCurveTo(cx - 17.6, cy + 9, cx - 12.6, cy + 14);
      g.quadraticCurveTo(cx - 11.6, cy + 7, cx - 11, cy + 3);
      g.closePath(); g.fill();
    } else if (st === 'buzz' || st === 'bald') {
      g.beginPath(); g.ellipse(cx, cy - 7.4, 11.2, 8.4, 0, 0, Math.PI * 2); g.fill();
    } else {
      /* short · slick · undercut · swoop */
      g.beginPath(); g.ellipse(cx, cy - 5.6, 11.6, 10.6, 0, 0, Math.PI * 2); g.fill();
    }
    g.restore()
  }

  function hairFrontPath(g, st, cx, cy, hair, hairD) {
    g.save();
    g.beginPath(); g.ellipse(cx, cy + 0.2, 12.4, 14.2, 0, 0, Math.PI * 2); g.clip();
    g.fillStyle = hexAlpha(hair, 0.94);
    g.fillRect(cx - 14, cy - 16.4, 28, 8.0);
    if (st === 'spiky' || st === 'mohawk' || st === 'swoop' || st === 'undercut') {
      g.beginPath();
      g.moveTo(cx - 12.4, cy - 8.2);
      g.lineTo(cx - 7.6, cy - 4.4);
      g.lineTo(cx - 3.4, cy - 8.4);
      g.lineTo(cx + 1.4, cy - 4.0);
      g.lineTo(cx + 5.6, cy - 8.2);
      g.lineTo(cx + 9.8, cy - 4.6);
      g.lineTo(cx + 12.4, cy - 8.4);
      g.lineTo(cx + 12.4, cy - 13.0);
      g.lineTo(cx - 12.4, cy - 13.0);
      g.closePath(); g.fill();
    } else if (st === 'wavy' || st === 'long' || st === 'ponytail' || st === 'braids') {
      g.beginPath();
      g.moveTo(cx - 12.6, cy - 8.0);
      g.quadraticCurveTo(cx - 10.0, cy - 5.6, cx - 7.2, cy - 7.8);
      g.quadraticCurveTo(cx - 3.2, cy - 10.4, cx + 0.6, cy - 8.2);
      g.quadraticCurveTo(cx + 5.0, cy - 5.8, cx + 8.4, cy - 8.4);
      g.quadraticCurveTo(cx + 10.8, cy - 10.2, cx + 12.6, cy - 8.4);
      g.lineTo(cx + 12.6, cy - 13.2);
      g.lineTo(cx - 12.6, cy - 13.2);
      g.closePath(); g.fill();
    }
    g.restore();
    /* 머리카락 하이라이트 */
    g.strokeStyle = hexAlpha('#ffffff', 0.24);
    g.lineWidth = 1.0;
    g.beginPath();
    g.ellipse(cx, cy - 8.6, 9.6, 4.4, 0, Math.PI * 1.08, Math.PI * 1.94);
    g.stroke();
  }

  /* 포즈별 관절 각도 (라디안, 0 = 아래로 수직) */
  function poseRig(pose, frame, tSec) {
    var f = ((frame || 0) % 4 + 4) % 4;
    var r = {
      lean: 0.06, bob: 0, hop: 0,
      legA: { a: 0.16, k: 0.10 }, legB: { a: -0.16, k: 0.10 },
      armA: { a: -0.30, e: 0.42 }, armB: { a: 0.30, e: 0.42 },
      headTilt: 0, headDy: 0
    };
    var t = tSec || 0;
    if (pose === 'run' || pose === 'dribble') {
      var thr = [[0.78, -0.66], [0.24, -0.16], [-0.66, 0.78], [-0.16, 0.24]][f];
      var kne = [[0.28, 0.98], [0.92, 0.22], [0.98, 0.28], [0.20, 0.94]][f];
      r.legA = { a: thr[0], k: kne[0] };
      r.legB = { a: thr[1], k: kne[1] };
      r.armA = { a: -thr[0] * 0.78, e: 0.55 + (f % 2 ? 0.2 : -0.1) };
      r.armB = { a: -thr[1] * 0.78, e: 0.55 + (f % 2 ? -0.1 : 0.2) };
      r.lean = pose === 'dribble' ? 0.22 : 0.15;
      r.bob = f % 2 ? 0.9 : 0;
      r.headDy = f % 2 ? 0.4 : 0;
      r.headTilt = 0.04;
    } else if (pose === 'kick') {
      r.legA = { a: 1.22, k: -0.42 };        /* 슈팅 다리 — 앞으로 뻗는다 */
      r.legB = { a: 0.02, k: 0.06 };         /* 디딤발 */
      r.armA = { a: -1.05, e: 0.30 };
      r.armB = { a: 0.95, e: 0.45 };
      r.lean = -0.10;
      r.headTilt = -0.06;
    } else if (pose === 'pass') {
      r.legA = { a: 0.86, k: -0.20 };
      r.legB = { a: -0.06, k: 0.10 };
      r.armA = { a: -0.62, e: 0.48 };
      r.armB = { a: 0.66, e: 0.50 };
      r.lean = 0.04;
    } else if (pose === 'tackle') {
      r.legA = { a: 1.32, k: 0.10 };
      r.legB = { a: 0.42, k: 0.85 };
      r.armA = { a: -1.55, e: 0.24 };
      r.armB = { a: 1.30, e: 0.30 };
      r.lean = -0.30;
      r.headTilt = -0.10;
    } else if (pose === 'dive') {
      r.legA = { a: 0.30, k: 0.55 };
      r.legB = { a: -0.34, k: 0.35 };
      r.armA = { a: -2.30, e: -0.16 };
      r.armB = { a: -2.05, e: -0.10 };
      r.lean = 0.10;
      r.headTilt = 0.10;
    } else if (pose === 'celebrate') {
      r.legA = { a: 0.26, k: 0.34 };
      r.legB = { a: -0.30, k: 0.30 };
      r.armA = { a: -2.60, e: 0.22 };
      r.armB = { a: 2.60, e: -0.22 };
      r.lean = -0.06;
      r.hop = Math.abs(Math.sin(t * 7)) * 2.2;
    } else {
      /* idle — 가슴이 오르내리는 호흡 */
      r.legA = { a: 0.13, k: 0.06 };
      r.legB = { a: -0.13, k: 0.06 };
      r.armA = { a: -0.24, e: 0.34 };
      r.armB = { a: 0.24, e: 0.34 };
      r.lean = 0.05;
      r.bob = Math.sin(t * 2.6) * 0.4;
    }
    return r;
  }

  Art.sdSprite = function (p, kit, optOrFrame, facingArg) {
    var opt = (optOrFrame && typeof optOrFrame === 'object') ? optOrFrame : { frame: optOrFrame, facing: facingArg };
    var pose = opt.pose || 'idle';
    var frame = ((opt.frame || 0) % 4 + 4) % 4;
    var gk = opt.gk != null ? !!opt.gk : (p.pos === 'GK');
    var ready = Art.headReady(p) ? 1 : 0;
    var key = p.id + '|' + kit.shirt + '|' + kit.shorts + '|' + kit.trim + '|' + pose + '|' +
      (pose === 'idle' || pose === 'celebrate' ? '' : frame) + '|' + (gk ? 'g' : 'f') + '|' + (p.pic || 0) + '|' + (p.number || 0) + '|' + ready;
    if (sdCache[key]) { return sdCache[key]; }
    var meta = DS.picMeta(p);
    var cv = makeCanvas(SD_W * SD_S, SD_H * SD_S);
    var g = cv.getContext('2d');
    g.setTransform(SD_S, 0, 0, SD_S, 0, 0);
    g.lineJoin = 'round'; g.lineCap = 'round';

    var shirt = kit.shirt || '#c8432f';
    var shorts = kit.shorts || '#16241f';
    var trim = kit.trim || '#f1e7cf';
    var skin = meta.skin || '#f2c9a2';
    var skinD = shade(skin, -26);
    var skinD2 = shade(skin, -44);
    var hair = meta.color || '#3a2a1a';
    var hairD = shade(hair, -36);
    var ink = '#101a16';
    var sock = opt.sock || trim;
    var glove = gk ? '#f4fbff' : skin;
    var gkKit = gk ? shade(shirt, -8) : shirt;
    var style = opt.style != null ? opt.style : kitStyleOf(kit);

    var rig = poseRig(pose, frame, opt.t || 0);
    var hipX = 30, hipY = 60.4;
    var hairSt = meta.hair || 'short';
    var OL = function (w) { g.lineWidth = w || 1.0; g.strokeStyle = ink; };

    /* ── 다리 ── */
    function boot(x, y, ang, front) {
      g.save();
      g.translate(x, y);
      g.rotate(-ang * 0.55);
      g.fillStyle = front ? '#1a2226' : '#12181c';
      g.beginPath();
      g.moveTo(-3.0, 0.2);
      g.lineTo(2.4, -0.5);
      g.quadraticCurveTo(5.6, 0.1, 5.0, 2.4);
      g.lineTo(-3.2, 2.4);
      g.closePath(); g.fill();
      OL(0.8); g.stroke();
      g.fillStyle = trim;
      g.fillRect(-3.0, 0.85, 7.6, 0.8);
      g.fillStyle = 'rgba(240,248,255,0.8)';
      g.fillRect(-3.0, 2.1, 7.8, 0.6);
      g.restore();
    }

    function leg(hx, hy, a, k, front) {
      var kx = hx + Math.sin(a) * 10.4, ky = hy + Math.cos(a) * 10.4;
      var ax = kx + Math.sin(a + k) * 9.2, ay = ky + Math.cos(a + k) * 9.2;
      g.strokeStyle = front ? skin : skinD;
      g.lineWidth = 5.7;
      g.beginPath(); g.moveTo(hx, hy); g.lineTo(kx, ky); g.stroke();
      /* 스타킹 */
      g.strokeStyle = front ? sock : shade(sock, -18);
      g.lineWidth = 5.1;
      g.beginPath(); g.moveTo(kx, ky); g.lineTo(ax, ay); g.stroke();
      /* 스타킹 밴드 */
      g.strokeStyle = front ? shirt : shade(shirt, -24);
      g.lineWidth = 5.2;
      g.beginPath();
      g.moveTo(kx + (ax - kx) * 0.10, ky + (ay - ky) * 0.10);
      g.lineTo(kx + (ax - kx) * 0.20, ky + (ay - ky) * 0.20);
      g.stroke();
      boot(ax, ay, a + k, front);
    }

    /* ── 팔 ── */
    function arm(sx, sy, a, e, front) {
      var ex = sx + Math.sin(a) * 7.6, ey = sy + Math.cos(a) * 7.6;
      var hx = ex + Math.sin(a + e) * 6.8, hy = ey + Math.cos(a + e) * 6.8;
      g.strokeStyle = front ? gkKit : shade(gkKit, -22);
      g.lineWidth = 5.6;
      g.beginPath(); g.moveTo(sx, sy); g.lineTo(ex, ey); g.stroke();
      /* 소매 트림 */
      g.strokeStyle = front ? trim : shade(trim, -22);
      g.lineWidth = 5.7;
      g.beginPath();
      g.moveTo(ex - (ex - sx) * 0.18, ey - (ey - sy) * 0.18);
      g.lineTo(ex, ey);
      g.stroke();
      g.strokeStyle = front ? (gk ? gkKit : skin) : shade(gk ? gkKit : skin, -20);
      g.lineWidth = 4.3;
      g.beginPath(); g.moveTo(ex, ey); g.lineTo(hx, hy); g.stroke();
      g.fillStyle = front ? glove : shade(glove, -14);
      g.beginPath(); g.arc(hx, hy, gk ? 2.5 : 1.8, 0, Math.PI * 2); g.fill();
      OL(0.8); g.stroke();
    }

    /* ── 몸통 · 유니폼 ── */
    function torsoPath() {
      g.beginPath();
      g.moveTo(21.6, 39.8);
      g.quadraticCurveTo(18.0, 43.4, 18.6, 50.0);
      g.quadraticCurveTo(19.1, 56.6, 21.0, 60.2);
      g.lineTo(39.0, 60.2);
      g.quadraticCurveTo(40.9, 56.6, 41.4, 50.0);
      g.quadraticCurveTo(42.0, 43.4, 38.4, 39.8);
      g.quadraticCurveTo(30.0, 36.8, 21.6, 39.8);
      g.closePath();
    }

    function drawTorso() {
      var bodyG = g.createLinearGradient(18, 40, 42, 62);
      bodyG.addColorStop(0, shade(shirt, 16));
      bodyG.addColorStop(0.55, shirt);
      bodyG.addColorStop(1, shade(shirt, -26));
      g.fillStyle = bodyG;
      torsoPath(); g.fill(); OL(1.05); g.stroke();

      g.save();
      torsoPath(); g.clip();
      var i;
      if (style === 1) {                      /* 세로 줄무늬 */
        g.fillStyle = hexAlpha(trim, 0.85);
        for (i = 0; i < 7; i++) { g.fillRect(19 + i * 3.4, 36, 1.7, 25); }
      } else if (style === 2) {               /* 가로 밴드 */
        g.fillStyle = hexAlpha(trim, 0.8);
        g.fillRect(16, 45.6, 28, 3.2);
        g.fillRect(16, 54.0, 28, 2.2);
      } else if (style === 3) {               /* 사선 새시 */
        g.strokeStyle = hexAlpha(trim, 0.75);
        g.lineWidth = 4.2;
        g.beginPath(); g.moveTo(17, 43.4); g.lineTo(43, 57.4); g.stroke();
      } else if (style === 4) {               /* 어깨 배색 */
        g.fillStyle = hexAlpha(trim, 0.72);
        g.beginPath();
        g.moveTo(16, 36.4); g.lineTo(44, 36.4); g.lineTo(44, 43.8);
        g.quadraticCurveTo(30, 48.0, 16, 43.8);
        g.closePath(); g.fill();
      }
      /* 유니폼 결 */
      g.strokeStyle = hexAlpha('#ffffff', 0.10);
      g.lineWidth = 0.7;
      for (i = 0; i < 3; i++) { g.beginPath(); g.moveTo(20 + i * 7, 38); g.lineTo(20 + i * 7, 61); g.stroke(); }
      g.restore();

      /* 칼라 */
      g.fillStyle = trim;
      g.beginPath();
      g.moveTo(25.4, 38.8);
      g.quadraticCurveTo(30, 43.4, 34.6, 38.8);
      g.quadraticCurveTo(30, 41.6, 25.4, 38.8);
      g.closePath(); g.fill();
      g.strokeStyle = shade(trim, -30); g.lineWidth = 0.7; g.stroke();
      /* 어깨 라인 */
      g.strokeStyle = hexAlpha('#000000', 0.18); g.lineWidth = 0.9;
      g.beginPath(); g.moveTo(21.4, 40.0); g.quadraticCurveTo(30, 37.0, 38.6, 40.0); g.stroke();

      /* 등번호 */
      if (p.number) {
        g.fillStyle = hexAlpha('#ffffff', 0.94);
        g.font = '800 5.6px system-ui, -apple-system, sans-serif';
        g.textAlign = 'center'; g.textBaseline = 'middle';
        g.fillText(String(p.number), 30, 49.4);
        g.strokeStyle = hexAlpha('#000000', 0.20); g.lineWidth = 0.6;
        g.strokeText(String(p.number), 30, 50.2);
      }
    }

    function drawShorts() {
      g.fillStyle = shorts;
      g.beginPath();
      g.moveTo(20.2, 58.6);
      g.lineTo(39.8, 58.6);
      g.lineTo(40.8, 67.4);
      g.quadraticCurveTo(35.4, 68.6, 33.4, 66.2);
      g.quadraticCurveTo(30, 68.6, 26.6, 66.2);
      g.quadraticCurveTo(24.6, 68.6, 19.2, 67.4);
      g.closePath(); g.fill();
      OL(0.95); g.stroke();
      g.strokeStyle = trim; g.lineWidth = 0.9;
      g.beginPath(); g.moveTo(20.6, 60.8); g.lineTo(39.4, 60.8); g.stroke();
    }

    /* ── 머리 ── */
    function drawHead(cx, cy) {
      /* 목 */
      g.fillStyle = skinD;
      g.beginPath();
      g.moveTo(cx - 3.5, cy + 8.4);
      g.lineTo(cx + 3.5, cy + 8.4);
      g.lineTo(cx + 3.3, cy + 20.0);
      g.lineTo(cx - 3.3, cy + 20.0);
      g.closePath(); g.fill();

      hairBackPath(g, hairSt, cx, cy, hair);

      /* 귀 */
      g.fillStyle = skin;
      g.beginPath(); g.ellipse(cx - 11.8, cy + 1.4, 2.1, 2.9, 0, 0, Math.PI * 2); g.fill();
      g.beginPath(); g.ellipse(cx + 11.8, cy + 1.4, 2.1, 2.9, 0, 0, Math.PI * 2); g.fill();

      /* 얼굴 — 일러스트 크롭 (투명 여백은 피부색으로 채운다) */
      var img = Art.headImage(p);
      g.fillStyle = skin;
      g.beginPath(); g.ellipse(cx, cy + 0.2, 12.4, 14.2, 0, 0, Math.PI * 2); g.fill();
      g.save();
      g.beginPath(); g.ellipse(cx, cy + 0.2, 12.4, 14.2, 0, 0, Math.PI * 2); g.clip();
      if (img && (img.naturalWidth || img.width) > 0) {
        var iw = img.naturalWidth || img.width, ih = img.naturalHeight || img.height;
        var fb = headBox(p.pic || 1);
        var kx = iw / 240, ky = ih / 240;
        g.drawImage(img, fb.x * kx, fb.y * ky, fb.s * kx, fb.s * ky, cx - 13.9, cy - 17.8, 27.8, 28.8);
      } else {
        g.fillStyle = skin;
        g.fillRect(cx - 15, cy - 16, 30, 32);
        g.fillStyle = hair;
        g.beginPath(); g.ellipse(cx, cy - 5, 12.6, 10.6, 0, Math.PI, Math.PI * 2); g.fill();
        g.fillStyle = '#20262c';
        g.beginPath(); g.ellipse(cx - 4.4, cy + 1.4, 1.7, 2.5, 0, 0, Math.PI * 2); g.fill();
        g.beginPath(); g.ellipse(cx + 4.4, cy + 1.4, 1.7, 2.5, 0, 0, Math.PI * 2); g.fill();
        g.strokeStyle = '#8a4a3c'; g.lineWidth = 0.9;
        g.beginPath(); g.arc(cx, cy + 5.4, 2.2, 0.3, Math.PI - 0.3); g.stroke();
      }
      /* 얼굴 아래쪽 음영 (턱 브이) */
      var sh = g.createLinearGradient(0, cy + 6, 0, cy + 15);
      sh.addColorStop(0, 'rgba(0,0,0,0)');
      sh.addColorStop(1, 'rgba(0,0,0,0.16)');
      g.fillStyle = sh;
      g.fillRect(cx - 14, cy + 6, 28, 10);
      g.restore();

      hairFrontPath(g, hairSt, cx, cy, hair, hairD);

      /* 얼굴 테두리 */
      g.strokeStyle = hexAlpha(ink, 0.62);
      g.lineWidth = 0.95;
      g.beginPath(); g.ellipse(cx, cy + 0.2, 12.4, 14.2, 0, 0, Math.PI * 2); g.stroke();
      /* 뺨 · 턱 */
      g.strokeStyle = hexAlpha(skinD2, 0.45);
      g.lineWidth = 0.8;
      g.beginPath(); g.ellipse(cx, cy + 4.0, 9.8, 8.8, 0, 0.55, Math.PI - 0.55); g.stroke();
    }

    /* ── 조립 ── */
    g.save();
    g.translate(0, -(rig.hop || 0) - (rig.bob || 0));

    /* 뒤쪽 다리 · 팔 */
    leg(hipX - 3.4, hipY + 1.2, rig.legB.a, rig.legB.k, false);
    g.save();
    g.translate(hipX, hipY);
    g.rotate(rig.lean * 0.5);
    g.translate(-hipX, -hipY);
    arm(22.0, 41.8, rig.armB.a, rig.armB.e, false);
    g.restore();

    /* 몸통 + 머리 (허리를 축으로 상체 기울기) */
    g.save();
    g.translate(hipX, hipY);
    g.rotate(rig.lean);
    g.translate(-hipX, -hipY);
    drawTorso();
    g.save();
    g.translate(30, 32);
    g.rotate(rig.headTilt || 0);
    g.translate(-30, -32);
    drawHead(30, 18.4 + (rig.headDy || 0));
    g.restore();
    g.restore();

    drawShorts();

    /* 앞쪽 다리 · 팔 */
    leg(hipX + 3.4, hipY + 1.2, rig.legA.a, rig.legA.k, true);
    g.save();
    g.translate(hipX, hipY);
    g.rotate(rig.lean);
    g.translate(-hipX, -hipY);
    arm(38.0, 41.8, rig.armA.a, rig.armA.e, true);
    g.restore();

    g.restore();

    if (Object.keys(sdCache).length > 240) { sdCache = {}; }
    sdCache[key] = cv;
    return cv;
  };
  Art.SD_SIZE = { w: SD_W, h: SD_H };
  Art.clearSdCache = function () { sdCache = {}; };

  /* ═══════════════════════════════════════════════════════════════════════
     v42 — RPG 장기 성장 · 클럽하우스 확장 데이터 한곳
     ① 대륙 챔피언스 · 구단 명성   ② 한계 돌파(각성) · 전용 패시브
     ③ 감독 스킬트리 · 포메이션 숙련도   ④ 세대교체(레전드 코치)
     ⑤ S매치 챌린지 타워 · 클럽하우스 콘텐츠(전술 연구소·스폰서·멘토링·오디션)
     모든 이름·구단은 100% 오리지널(실존 인물·구단명 없음).
     ═══════════════════════════════════════════════════════════════════════ */

  /* ─────────── ② 전용 패시브 스킬 ─────────── */
  var PASSIVES = [
    {
      k: 'clutch', name: '후반 승부사', icon: '⏱', tag: '결정력', color: '#e0633f',
      desc: '70분 이후 슛 정확도·결정력이 오른다', grp: ['fw', 'mf'], want: ['ST', 'CF', 'AM', 'LWF', 'RWF'],
      fx: { lateAcc: [0.03, 0.05, 0.08], lateXg: [0.02, 0.035, 0.055] }
    },
    {
      k: 'longshot', name: '중거리 장인', icon: '🎯', tag: '슈팅', color: '#c1911b',
      desc: '19m 밖 슛 확률·정확도·xG 상승', grp: ['mf', 'fw'],
      fx: { longProb: [0.05, 0.09, 0.14], longAcc: [0.03, 0.05, 0.075], longXg: [0.02, 0.035, 0.05] }
    },
    {
      k: 'wall', name: '철벽 수비', icon: '🛡', tag: '수비', color: '#2a6b97', grp: ['df', 'mf'],
      desc: '태클 성공률 상승 · 상대 개인기 돌파 억제', want: ['CB', 'LB', 'RB', 'LWB', 'RWB', 'DM', 'CM'],
      fx: { def: [4, 7, 11], dribStop: [0.04, 0.07, 0.11] }
    },
    {
      k: 'engine', name: '무한 체력', icon: '🫁', tag: '체력', color: '#3d8f5c',
      desc: '경기 중 체력 소모 감소', grp: ['all'],
      fx: { stam: [0.07, 0.12, 0.18] }
    },
    {
      k: 'freekick', name: '프리킥 스페셜리스트', icon: '🌀', tag: '세트피스', color: '#7a4fbf',
      desc: '직접 프리킥·코너 키커 능력 상승', grp: ['all'],
      fx: { fk: [0.03, 0.055, 0.085], ck: [0.04, 0.07, 0.10] }
    },
    {
      k: 'maestro', name: '패스 마에스트로', icon: '🧠', tag: '패스', color: '#2f8f62',
      desc: '패스 오차 감소 · 스루패스 증가', grp: ['mf', 'df'], want: ['CM', 'DM', 'AM', 'LB', 'RB', 'LWB', 'RWB'],
      fx: { err: [0.06, 0.10, 0.15], through: [0.03, 0.05, 0.08] }
    },
    {
      k: 'poacher', name: '골문 앞 여우', icon: '🦊', tag: '결정력', color: '#d9791f',
      desc: '박스 안 슛 정확도·xG 상승', grp: ['fw'], want: ['ST', 'CF', 'AM', 'LWF', 'RWF'],
      fx: { boxAcc: [0.04, 0.07, 0.11], boxXg: [0.03, 0.05, 0.08] }
    },
    {
      k: 'captain', name: '주장의 품격', icon: '👑', tag: '팀', color: '#a87513',
      desc: '팀 전체 압박·패스 안정 소폭 상승', grp: ['all'],
      fx: { teamPress: [3, 5, 8], teamErr: [0.02, 0.035, 0.05] }
    },
    /* ─── v61 — 필드 신규 10종 (총 18종) ─── */
    {
      k: 'winger', name: '측면 돌파', icon: '💨', tag: '측면', color: '#2f8f62', grp: ['fw', 'df'],
      desc: '측면 1대1 돌파·크로스/컷백 정확도 상승', want: ['LWF', 'RWF', 'LM', 'RM', 'LWB', 'RWB'],
      fx: { wing: [0.05, 0.08, 0.12], crossK: [0.04, 0.07, 0.10] }
    },
    {
      k: 'aerial', name: '공중전 지배자', icon: '🦅', tag: '공중', color: '#c1911b', grp: ['fw', 'df'],
      desc: '코너·크로스 공중볼 경합과 헤더 슛 정확도·xG 상승', want: ['CB', 'ST', 'CF'],
      fx: { airWin: [0.06, 0.10, 0.15], headAcc: [0.03, 0.05, 0.08], headXg: [0.02, 0.04, 0.06] }
    },
    {
      k: 'gegenpress', name: '게겐프레싱', icon: '🔥', tag: '압박', color: '#e0633f', grp: ['mf', 'fw'],
      desc: '상대 진영 압박·볼 탈취 확률 상승', want: ['DM', 'CM', 'AM', 'ST', 'CF'],
      fx: { pressWin: [0.06, 0.10, 0.15], pressInt: [0.05, 0.08, 0.12] }
    },
    {
      k: 'killpass', name: '킬패스 장인', icon: '🗡', tag: '창조', color: '#7a4fbf', grp: ['mf', 'fw'],
      desc: '박스 침투 스루패스 정확도·찬스 메이킹 상승', want: ['AM', 'CM', 'LWF', 'RWF'],
      fx: { killPass: [0.06, 0.10, 0.15] }
    },
    {
      k: 'intercept', name: '인터셉트 달인', icon: '🛡', tag: '수비', color: '#2a6b97', grp: ['df', 'mf'],
      desc: '상대 패스 경로 차단·가로채기 확률 상승', want: ['CB', 'DM', 'LB', 'RB'],
      fx: { intc: [0.06, 0.10, 0.15] }
    },
    {
      k: 'phantom', name: '팬텀 드리블', icon: '👻', tag: '돌파', color: '#8d6fd1', grp: ['fw', 'mf'],
      desc: '좁은 공간 돌파·파울/PK 유도율 상승', want: ['LWF', 'RWF', 'AM', 'CF'],
      fx: { phantom: [0.05, 0.08, 0.12], foulDraw: [0.03, 0.05, 0.08] }
    },
    {
      k: 'marking', name: '대인 마크', icon: '📌', tag: '수비', color: '#40566f', grp: ['df', 'mf'],
      desc: '맡은 공격수의 슈팅·돌파 억제', want: ['CB', 'DM', 'LB', 'RB'],
      fx: { markDef: [3, 5, 8], markStop: [0.04, 0.07, 0.11] }
    },
    {
      k: 'transition', name: '트랜지션', icon: '⚡', tag: '전환', color: '#d9791f', grp: ['mf', 'fw'],
      desc: '볼 탈취 직후 역습 가속·전진 패스 정확도 상승', want: ['CM', 'AM', 'LM', 'RM', 'LWF', 'RWF'],
      fx: { transPass: [0.06, 0.10, 0.15], transXg: [0.03, 0.05, 0.08] }
    },
    {
      k: 'versatile', name: '멀티 롤', icon: '🧩', tag: '공용', color: '#6b7f8f', grp: ['all'],
      desc: '주 포지션 밖에 서도 자리 적성 페널티를 덜 받는다',
      fx: { vers: [0.30, 0.50, 0.70] }
    },
    {
      k: 'supersub', name: '슈퍼 서브', icon: '🔋', tag: '후반', color: '#3d8f5c', grp: ['fw', 'mf'],
      desc: '후반 교체 투입 시 스피드·결정력이 크게 오른다', want: ['ST', 'CF', 'AM', 'LWF', 'RWF'],
      fx: { subSpd: [0.07, 0.11, 0.16], subFin: [0.04, 0.07, 0.10] }
    },
    /* ─── v61 — 골키퍼 전용 6종 (GK만 장착 가능) ─── */
    {
      k: 'gk_spider', name: '거미손', icon: '🕸', tag: 'GK', color: '#1c7a8c', grp: ['gk'], gk: true,
      desc: '1대1·근거리 선방률 상승 · 펀칭(볼 흘림) 감소', want: ['GK'],
      fx: { gkSave: [0.06, 0.10, 0.14], gkSpill: [0.20, 0.30, 0.42] }
    },
    {
      k: 'gk_sweeper', name: '스위퍼 키퍼', icon: '🧤', tag: 'GK', color: '#2f6fbf', grp: ['gk'], gk: true,
      desc: '뒷공간 쇄도 차단(전진 컷) · 롱패스 정확도 상승', want: ['GK'],
      fx: { gkSweep: [0.30, 0.50, 0.75], gkKick: [0.04, 0.07, 0.10] }
    },
    {
      k: 'gk_pk', name: 'PK 수호신', icon: '🥅', tag: 'GK', color: '#c8432f', grp: ['gk'], gk: true,
      desc: '페널티킥·직접 프리킥 선방률 대폭 상승', want: ['GK'],
      fx: { gkPk: [0.15, 0.24, 0.34] }
    },
    {
      k: 'gk_aerial', name: '공중 장악', icon: '☁️', tag: 'GK', color: '#4aa8e0', grp: ['gk'], gk: true,
      desc: '코너·크로스 공중볼 캐칭 상승 · 상대 헤더 슛 억제', want: ['GK'],
      fx: { gkClaim: [0.30, 0.50, 0.70], gkHeadStop: [0.05, 0.08, 0.12] }
    },
    {
      k: 'gk_counter', name: '역습 시발점', icon: '🚀', tag: 'GK', color: '#d9791f', grp: ['gk'], gk: true,
      desc: '선방 직후 빠른 전진 배급 · 역습 전환', want: ['GK'],
      fx: { gkDist: [0.07, 0.11, 0.16], gkCounter: [0.5, 0.8, 1.2] }
    },
    {
      k: 'gk_commander', name: '최후방 조율', icon: '📣', tag: 'GK', color: '#a87513', grp: ['gk'], gk: true,
      desc: '아군 수비진·수비형 미드필더의 태클·압박 안정 상승', want: ['GK'],
      fx: { gkCmd: [2.5, 4, 6], gkCmdXg: [0.02, 0.035, 0.05] }
    }
  ];
  DS.PASS_GROUPS = [
    { k: 'all', name: '전체', label: '전체' },
    { k: 'gk', name: 'GK', label: 'GK 전용' },
    { k: 'fw', name: '공격', label: '공격' },
    { k: 'mf', name: '미드', label: '미드' },
    { k: 'df', name: '수비', label: '수비' }
  ];
  /* 이 패시브가 해당 그룹에 속하는가 — 공용(all)은 세 포지션 그룹 어디에나 뜬다.
     v61 — 'GK' 필터는 골키퍼 전용 6종만(공용 패시브는 끼우지 않는다) */
  DS.passInGroup = function (ps, grp) {
    if (!ps) { return false; }
    if (!grp || grp === 'all') { return true; }
    if (grp === 'gk') { return !!ps.gk; }
    if (ps.gk) { return false; }
    var g = ps.grp || ['all'];
    if (g.indexOf('all') >= 0) { return true; }
    return g.indexOf(grp) >= 0;
  };
  DS.PASSIVES = PASSIVES;
  DS.passiveOf = function (k) {
    var i;
    for (i = 0; i < PASSIVES.length; i++) { if (PASSIVES[i].k === k) { return PASSIVES[i]; } }
    return null;
  };
  /* 슬롯 2칸은 처음부터 열려 있고, 각성 단계가 패시브 '강화 상한'을 연다 (1 → 2 → 3) */
  DS.PASS_LV_CAP = function (awaken) {
    var a = awaken || 0;
    return 1 + (a >= 2 ? 1 : 0) + (a >= 4 ? 1 : 0);
  };
  DS.PASSIVE_COST = function (lv) {
    return { book: 2 + lv * 2, money: 600 + lv * 900 };
  };
  /* 게임 시작부터 연구된 기본 패시브 — 나머지는 전술 연구소에서 해금한다.
     v61 — 골키퍼가 처음부터 자기 전용 패시브 2개(거미손·스위퍼 키퍼)를 고를 수 있게 스타터에 넣었다. */
  DS.PASS_STARTER = ['clutch', 'engine', 'wall', 'gk_spider', 'gk_sweeper'];

  /* ─────────── ① 구단 명성 · 티어 ─────────── */
  var REP_TIERS = [
    { lv: 1, key: 'village', name: '동네 구단', need: 0, color: '#7f8f7a', desc: '동네 리그에서 이름을 알리는 중' },
    { lv: 2, key: 'region', name: '지역 강호', need: 60, color: '#2f8f62', desc: '지역 대회를 휩쓰는 강호' },
    { lv: 3, key: 'national', name: '전국구', need: 160, color: '#2a6b97', desc: '전국 방송에 나오는 구단' },
    { lv: 4, key: 'asia', name: '아시아 명문', need: 320, color: '#7a4fbf', desc: '대륙 무대에서도 통하는 명문' },
    { lv: 5, key: 'world', name: '세계 챔피언', need: 560, color: '#c1911b', desc: '세계가 인정한 최정상 구단' }
  ];
  DS.REP_TIERS = REP_TIERS;
  DS.repTierOf = function (pts) {
    var p = typeof pts === 'number' ? pts : 0, i, out = REP_TIERS[0];
    for (i = 0; i < REP_TIERS.length; i++) { if (p >= REP_TIERS[i].need) { out = REP_TIERS[i]; } }
    return out;
  };
  DS.repNext = function (pts) {
    var t = DS.repTierOf(pts), i;
    for (i = 0; i < REP_TIERS.length; i++) {
      if (REP_TIERS[i].lv === t.lv + 1) { return REP_TIERS[i]; }
    }
    return null;
  };

  /* ─────────── ① 대륙 챔피언스 토너먼트 — 오리지널 대륙 구단 ─────────── */
  var CONT_CLUBS = [
    { id: 'ct_silk', name: '실크로드 유나이티드', short: '실크로드', country: 'TW', strength: 74, formation: '4-2-3-1', emblem: 'bolt', kit: { shirt: '#b8452f', shorts: '#20262a', trim: '#f3e2bd' } },
    { id: 'ct_aurora', name: '오로라 SC', short: '오로라', country: 'NL', strength: 76, formation: '4-3-3', emblem: 'star', kit: { shirt: '#2f6fbf', shorts: '#12203a', trim: '#dff0d8' } },
    { id: 'ct_tiger', name: '화이트 타이거즈', short: '타이거즈', country: 'KR', strength: 78, formation: '5-3-2', emblem: 'shield', kit: { shirt: '#f4f1e4', shorts: '#2a3350', trim: '#c8432f' } },
    { id: 'ct_sahar', name: '사하라 스콜', short: '스콜', country: 'EG', strength: 80, formation: '4-4-2', emblem: 'sun', kit: { shirt: '#e0a020', shorts: '#4a3316', trim: '#fdf3d8' } },
    { id: 'ct_north', name: '북방 철인단', short: '철인단', country: 'DE', strength: 82, formation: '3-4-1-2', emblem: 'iron', kit: { shirt: '#40546a', shorts: '#1b2430', trim: '#cfe4f2' } },
    { id: 'ct_cross', name: '남십자 유나이티드', short: '남십자', country: 'AR', strength: 84, formation: '4-2-3-1', emblem: 'cross', kit: { shirt: '#2f8f62', shorts: '#152a20', trim: '#e9f6d5' } },
    { id: 'ct_alpha', name: '알파 웨이브', short: '알파', country: 'PT', strength: 86, formation: '4-3-3', emblem: 'wave', kit: { shirt: '#1c7a8c', shorts: '#0e2f38', trim: '#d8f6ff' } },
    { id: 'ct_crown', name: '크라운 레전즈', short: '크라운', country: 'EN', strength: 90, formation: '4-2-3-1', emblem: 'crown', kit: { shirt: '#6b2f8c', shorts: '#22102c', trim: '#f0d8ff' } }
  ];
  DS.CONT_CLUBS = CONT_CLUBS;
  DS.contClubOf = function (id) {
    var i;
    for (i = 0; i < CONT_CLUBS.length; i++) { if (CONT_CLUBS[i].id === id) { return CONT_CLUBS[i]; } }
    return null;
  };
  DS.CONT_ROUNDS = ['16강', '8강', '4강', '결승'];
  DS.CONT_GATES = [7, 14, 21, 28];
  DS.CONT_PRIZE = [2200, 3800, 6500, 12000];
  DS.CONT_FANS = [90, 140, 220, 400];
  /* v169b — 호진 님 '1안': 우승 덩어리 상금 30% 삭감(라운드 통과 상금은 그대로). 대륙 챔피언스 우승 20,000→14,000 */
  DS.CONT_CHAMP = 14000;
  DS.CONT_REP = [10, 16, 24, 40];
  DS.CONT_CHAMP_REP = 70;

  /* ─────────── ③ 감독 스킬트리 ─────────── */
  var MGR_SKILLS = [
    { key: 'atk', name: '공격', icon: '⚔️', color: '#c8432f', nodes: [
      { k: 'a1', name: '사격 코치', cost: 4, desc: '우리 팀 슛 정확도 +2.5%p', fx: { acc: 0.025 } },
      { k: 'a2', name: '공격 전개', cost: 7, desc: '슛 시도 빈도 +6%', fx: { shotProb: 0.06 }, req: 'a1' },
      { k: 'a3', name: '세트피스 설계', cost: 11, desc: 'FK·코너 xG 상승', fx: { setpiece: 0.05 }, req: 'a2' },
      { k: 'a4', name: '결정력 훈련', cost: 16, desc: '박스 안 xG +0.05', fx: { boxXg: 0.05 }, req: 'a3' }
    ] },
    { key: 'def', name: '수비', icon: '🛡️', color: '#2a6b97', nodes: [
      { k: 'd1', name: '수비 조직', cost: 4, desc: '태클 능력 +5', fx: { def: 5 } },
      { k: 'd2', name: '선제 압박', cost: 7, desc: '압박 수치 +8', fx: { press: 8 }, req: 'd1' },
      { k: 'd3', name: '라인 컨트롤', cost: 11, desc: '상대 결정력 −4%', fx: { oppXg: 0.04 }, req: 'd2' },
      { k: 'd4', name: '골문 잠금', cost: 16, desc: '상대 슛 정확도 −2.5%p', fx: { oppAcc: 0.025 }, req: 'd3' }
    ] },
    { key: 'youth', name: '유망주 육성', icon: '🌱', color: '#3d8f5c', nodes: [
      { k: 'y1', name: '아카데미 커리큘럼', cost: 4, desc: '유소년 경기 EXP +12%', fx: { youthExp: 0.12 } },
      { k: 'y2', name: '스카우트 네트워크', cost: 7, desc: '유소년 잠재 하한 +2', fx: { youthPot: 2 }, req: 'y1' },
      { k: 'y3', name: '트레이너 팀', cost: 11, desc: '특훈 비용 −20%', fx: { trainCost: 0.20 }, req: 'y2' },
      { k: 'y4', name: '조기 데뷔', cost: 16, desc: '유소년 배율 적용 나이 +2세', fx: { youthAge: 2 }, req: 'y3' }
    ] },
    { key: 'momentum', name: '모멘텀', icon: '⚡', color: '#a87513', nodes: [
      { k: 'p1', name: '라커룸 스피커', cost: 4, desc: '경기 시작 전원 컨디션 +4', fx: { startCond: 4 } },
      { k: 'p2', name: '카드 연구', cost: 7, desc: '전술 카드 코스트 −2', fx: { cardCost: 2 }, req: 'p1' },
      { k: 'p3', name: '회복 프로토콜', cost: 11, desc: '라운드 휴식 회복 +6', fx: { recover: 6 }, req: 'p2' },
      { k: 'p4', name: '빅매치 준비', cost: 16, desc: '경기 시작 모멘텀 +12', fx: { momStart: 12 }, req: 'p3' }
    ] }
  ];
  DS.MGR_SKILLS = MGR_SKILLS;
  DS.mgrNodeOf = function (k) {
    var i, j, n;
    for (i = 0; i < MGR_SKILLS.length; i++) {
      for (j = 0; j < MGR_SKILLS[i].nodes.length; j++) {
        n = MGR_SKILLS[i].nodes[j];
        if (n.k === k) { return { branch: MGR_SKILLS[i].key, node: n }; }
      }
    }
    return null;
  };
  /* 숙련도 Lv.1~5 — 그 포메이션으로 리그 경기를 치를수록 쌓인다 */
  DS.FORM_LV_XP = [0, 8, 20, 40, 68];
  DS.formLvOf = function (xp) {
    var x = xp || 0, lv = 1, i;
    for (i = 0; i < DS.FORM_LV_XP.length; i++) { if (x >= DS.FORM_LV_XP[i]) { lv = i + 1; } }
    return lv;
  };
  DS.formXpNeed = function (lv) {
    return DS.FORM_LV_XP[Math.min(DS.FORM_LV_XP.length - 1, Math.max(0, lv))] || 0;
  };

  /* ─────────── ⑤ S매치 챌린지 타워 ─────────── */
  /* rule: handicap(우리 팀 0:N 시작) · drain(체력 소모 배율) · awayPress(상대 압박 +) ·
     passErr(패스 오차 배율) · xg(우리 xG 배율) · oppXg(상대 xG 배율) */
  var TOWER = [
    { n: 1, name: '잔디 입문', team: 's1', strength: 58, formation: '4-4-2', concept: '동네 구단의 첫 계단', rule: {}, ruleText: '특별 룰 없음', reward: { money: 1200, mp: 2, book: 2, shard: 1, core: 0 } },
    { n: 2, name: '한 골 핸디캡', team: 's2', strength: 62, formation: '4-4-2', concept: '0:1에서 시작하는 승부', rule: { handicap: 1 }, ruleText: '전반 시작 0:1 핸디캡', reward: { money: 1500, mp: 2, book: 2, shard: 2, core: 0 } },
    { n: 3, name: '지옥의 체력전', team: 's3', strength: 66, formation: '4-3-3', concept: '체력이 먼저 무너지는 경기', rule: { drain: 1.30 }, ruleText: '체력 소모 +30%', reward: { money: 1800, mp: 3, book: 3, shard: 2, core: 1 } },
    { n: 4, name: '압박의 벽', team: 's2', strength: 70, formation: '3-4-1-2', concept: '사방에서 달려드는 압박', rule: { awayPress: 16 }, ruleText: '상대 압박 극대화 (+16)', reward: { money: 2100, mp: 3, book: 3, shard: 3, core: 1 } },
    { n: 5, name: '중간 보스', team: 's3', strength: 74, formation: '4-2-3-1', concept: '핸디캡 + 체력 소모', rule: { handicap: 1, drain: 1.18 }, ruleText: '0:1 핸디캡 · 체력 소모 +18%', reward: { money: 2600, mp: 4, book: 4, shard: 4, core: 2 } },
    { n: 6, name: '젖은 잔디', team: 's2', strength: 77, formation: '4-4-2', concept: '패스가 미끄러지는 잔디', rule: { passErr: 1.28 }, ruleText: '패스 오차 +28%', reward: { money: 3000, mp: 4, book: 4, shard: 4, core: 2 } },
    { n: 7, name: '철벽 골키퍼', team: 's3', strength: 80, formation: '5-3-2', concept: '골문이 닫혀 있다', rule: { xg: 0.86 }, ruleText: '우리 결정력 ×0.86', reward: { money: 3400, mp: 5, book: 5, shard: 5, core: 2 } },
    { n: 8, name: '폭풍 압박', team: 's2', strength: 83, formation: '4-3-3', concept: '압박 + 체력 동시 공격', rule: { awayPress: 20, drain: 1.20 }, ruleText: '상대 압박 +20 · 체력 소모 +20%', reward: { money: 3800, mp: 5, book: 5, shard: 6, core: 3 } },
    { n: 9, name: '준결승의 문', team: 's3', strength: 86, formation: '3-4-1-2', concept: '핸디캡 + 잔디 악조건', rule: { handicap: 1, passErr: 1.22 }, ruleText: '0:1 핸디캡 · 패스 오차 +22%', reward: { money: 4300, mp: 6, book: 6, shard: 6, core: 3 } },
    { n: 10, name: '타워의 정점', team: 's3', strength: 90, formation: '4-2-3-1', concept: '모든 룰이 겹치는 최종전', rule: { handicap: 1, drain: 1.28, awayPress: 22, xg: 0.92 }, ruleText: '0:1 핸디캡 · 체력 +28% · 압박 +22 · 결정력 ×0.92', reward: { money: 6000, mp: 8, book: 8, shard: 8, core: 5 } }
  ];
  DS.TOWER = TOWER;
  DS.towerOf = function (n) {
    var i;
    for (i = 0; i < TOWER.length; i++) { if (TOWER[i].n === n) { return TOWER[i]; } }
    return null;
  };

  /* ─────────── 클럽하우스 콘텐츠 ① 전술 연구소 ─────────── */
  var RESEARCH = [
    { k: 'pass_longshot', kind: 'passive', name: '중거리 장인 해금', icon: '🎯', cost: { shard: 3, book: 1 }, desc: '선수 패시브 [중거리 장인]을 장착할 수 있게 됩니다' },
    { k: 'pass_freekick', kind: 'passive', name: '프리킥 스페셜리스트 해금', icon: '🌀', cost: { shard: 4, book: 2 }, desc: '선수 패시브 [프리킥 스페셜리스트] 장착 해금' },
    { k: 'pass_maestro', kind: 'passive', name: '패스 마에스트로 해금', icon: '🧠', cost: { shard: 4, book: 2 }, desc: '선수 패시브 [패스 마에스트로] 장착 해금' },
    { k: 'pass_poacher', kind: 'passive', name: '골문 앞 여우 해금', icon: '🦊', cost: { shard: 4, book: 3 }, desc: '선수 패시브 [골문 앞 여우] 장착 해금' },
    { k: 'pass_captain', kind: 'passive', name: '주장의 품격 해금', icon: '👑', cost: { shard: 5, book: 3 }, desc: '선수 패시브 [주장의 품격] 장착 해금' },
    /* v61 — 신규 14종 해금 (24종 중 5종은 스타터, 나머지는 연구소).
       v61 — 24종으로 늘어나도 막히지 않게 신규 항목은 낮은 등급(🧩3~6 · 📘2~4)으로 책정 */
    { k: 'pass_winger', kind: 'passive', name: '측면 돌파 해금', icon: '💨', cost: { shard: 2, book: 1 }, desc: '선수 패시브 [측면 돌파] 장착 해금' },
    { k: 'pass_intercept', kind: 'passive', name: '인터셉트 달인 해금', icon: '🛡', cost: { shard: 3, book: 1 }, desc: '선수 패시브 [인터셉트 달인] 장착 해금' },
    { k: 'pass_transition', kind: 'passive', name: '트랜지션 해금', icon: '⚡', cost: { shard: 3, book: 2 }, desc: '선수 패시브 [트랜지션] 장착 해금' },
    { k: 'pass_versatile', kind: 'passive', name: '멀티 롤 해금', icon: '🧩', cost: { shard: 3, book: 2 }, desc: '선수 패시브 [멀티 롤] 장착 해금' },
    { k: 'pass_aerial', kind: 'passive', name: '공중전 지배자 해금', icon: '🦅', cost: { shard: 4, book: 2 }, desc: '선수 패시브 [공중전 지배자] 장착 해금' },
    { k: 'pass_gegenpress', kind: 'passive', name: '게겐프레싱 해금', icon: '🔥', cost: { shard: 4, book: 2 }, desc: '선수 패시브 [게겐프레싱] 장착 해금' },
    { k: 'pass_killpass', kind: 'passive', name: '킬패스 장인 해금', icon: '🗡', cost: { shard: 4, book: 2 }, desc: '선수 패시브 [킬패스 장인] 장착 해금' },
    { k: 'pass_marking', kind: 'passive', name: '대인 마크 해금', icon: '📌', cost: { shard: 4, book: 2 }, desc: '선수 패시브 [대인 마크] 장착 해금' },
    { k: 'pass_phantom', kind: 'passive', name: '팬텀 드리블 해금', icon: '👻', cost: { shard: 4, book: 2 }, desc: '선수 패시브 [팬텀 드리블] 장착 해금' },
    { k: 'pass_supersub', kind: 'passive', name: '슈퍼 서브 해금', icon: '🔋', cost: { shard: 4, book: 2 }, desc: '선수 패시브 [슈퍼 서브] 장착 해금' },
    { k: 'pass_gk_pk', kind: 'passive', name: 'PK 수호신 해금', icon: '🥅', cost: { shard: 4, book: 2 }, desc: '골키퍼 전용 패시브 [PK 수호신] 장착 해금' },
    { k: 'pass_gk_aerial', kind: 'passive', name: '공중 장악 해금', icon: '☁️', cost: { shard: 4, book: 2 }, desc: '골키퍼 전용 패시브 [공중 장악] 장착 해금' },
    { k: 'pass_gk_counter', kind: 'passive', name: '역습 시발점 해금', icon: '🚀', cost: { shard: 4, book: 2 }, desc: '골키퍼 전용 패시브 [역습 시발점] 장착 해금' },
    { k: 'pass_gk_commander', kind: 'passive', name: '최후방 조율 해금', icon: '📣', cost: { shard: 4, book: 2 }, desc: '골키퍼 전용 패시브 [최후방 조율] 장착 해금' },
    /* v106 — 가격을 25~35% 낮췄다(진입 장벽↓). 대신 해금은 팀 공용이 아니라
       한 선수에게 전수하는 소모성(개인 적용)으로 바뀌었다 — 유망주·세대교체마다 새로 달아 준다. */
    { k: 'cardboost', kind: 'tactic', name: '전술 카드 정밀화', icon: '🃏', cost: { shard: 6, book: 3 }, desc: '전술 카드 효과 +12% (경기 엔진 반영)' },
    { k: 'formxp', kind: 'tactic', name: '숙련도 훈련법', icon: '🧭', cost: { shard: 4, book: 4 }, desc: '포메이션 숙련도 획득 +50%' },
    { k: 'awaken', kind: 'tactic', name: '각성 프로토콜', icon: '💠', cost: { shard: 7, book: 4 }, desc: '한계 돌파 비용 −1 각성 코어 (최소 1)' }
  ];
  DS.RESEARCH = RESEARCH;
  /* v106 — 연구소 항목이 '팀 공용'인지 '선수 1명 전수(소모)'인지 */
  DS.researchIsPersonal = function (k) {
    var i;
    for (i = 0; i < RESEARCH.length; i++) {
      if (RESEARCH[i].k === k) { return RESEARCH[i].kind === 'passive'; }
    }
    return false;
  };
  DS.researchOf = function (k) {
    var i;
    for (i = 0; i < RESEARCH.length; i++) { if (RESEARCH[i].k === k) { return RESEARCH[i]; } }
    return null;
  };

  /* ─────────── 클럽하우스 콘텐츠 ② 스폰서 계약 3종 ─────────── */
  var SPONSOR_DEALS = [
    {
      k: 'win', name: '승리 수당형', icon: '🏆', color: '#c8432f',
      desc: '이기는 경기마다 후원금이 들어옵니다',
      fx: '승리 시 후원금 (기본 900 + 명성·시설 보정)'
    },
    {
      k: 'gate', name: '관중 수익형', icon: '🎟️', color: '#2a6b97',
      desc: '홈 경기 매치데이 관중 수익이 커집니다',
      fx: '홈 경기마다 관중 수익 (기본 1,400 + 시설·명성 보정)'
    },
    {
      k: 'youth', name: '유망주 지원형', icon: '🌱', color: '#3d8f5c',
      desc: '유소년 성장과 잠재력에 투자합니다',
      fx: '유소년 성장 +15% · 유소년 지도 보너스'
    }
  ];
  DS.SPONSOR_DEALS = SPONSOR_DEALS;
  DS.sponsorDealOf = function (k) {
    var i;
    for (i = 0; i < SPONSOR_DEALS.length; i++) { if (SPONSOR_DEALS[i].k === k) { return SPONSOR_DEALS[i]; } }
    return null;
  };

  /* ─────────── ④ 세대교체 — 레전드 코치 전직 ─────────── */
  /* 유소년 잠재 +N · 포지션 훈련 배율 · 코치 슬롯은 아카데미 Lv.6/Lv.8에서 늘어난다 */
  DS.coachSlots = function (academyLv) {
    var lv = academyLv || 0;
    if (lv >= 8) { return 3; }
    if (lv >= 6) { return 2; }
    return 1;
  };
  DS.COACH_POS_FX = {
    GK: 'GK 훈련 ×1.20', CB: '수비 훈련 ×1.20', LB: '측면 수비 훈련 ×1.20', RB: '측면 수비 훈련 ×1.20',
    LWB: '측면 수비 훈련 ×1.20', RWB: '측면 수비 훈련 ×1.20', DM: '중원 훈련 ×1.18', CM: '중원 훈련 ×1.18',
    AM: '공격형 중원 훈련 ×1.18', LWF: '측면 공격 훈련 ×1.18', RWF: '측면 공격 훈련 ×1.18',
    ST: '공격수 훈련 ×1.20', CF: '공격수 훈련 ×1.20'
  };
  DS.coachPosGroup = function (pos) {
    if (pos === 'GK') { return 'GK'; }
    if (pos === 'CB' || pos === 'LB' || pos === 'RB' || pos === 'LWB' || pos === 'RWB') { return 'DF'; }
    if (pos === 'DM' || pos === 'CM' || pos === 'AM') { return 'MF'; }
    return 'FW';
  };


  /* ═══════════════════════════════════════════════════════════════════════════
     v60 ① — 감독 전술 개성화: 능력치 동등화 + 전술 3축
     호진님 지시(2026-12-01): "이 게임은 내가 감독이 되는거니까.. 감독의 능력치를 다
     동등하게 하고 포메이션만 세분화 해서 442 전술을 쓰는 감독들중 압박을 하느냐 아니면
     역습을 쓰느냐 주 공격루트 이런걸로 차이점을 두고 거기에 좋은 선수들 전략카드 조합으로
     게임을 해가면 어떨까?"
     → 등급(동·은·금·레전드)은 이제 '경력 표시'일 뿐이다. 경기 능력치는 50명 전원 동등.
       차이는 오직 ① 주 포메이션 + 변형 대형(shape) ② 수비/압박 스타일 ③ 주 공격 루트.
     ═══════════════════════════════════════════════════════════════════════════ */

  /* ── ①-a 능력치 동등화 ──
     기존 특기 값은 등급이 높을수록 컸다(동 3 · 은 4 · 금 6 · 레전드 8).
     v60부터 모든 감독은 **특기 2종 × 3 = 총 6점**으로 똑같다.
     등급은 특기를 '더 세게' 만들지 않고, 어떤 특기를 갖는지(성향)만 남긴다.
     특기가 1개뿐이던 감독은 철학에 맞는 두 번째 특기를 붙여 2종을 맞춘다. */
  var MGR_TRAIT_PT = 3, MGR_TRAIT_N = 2;
  var MGR_PARTNER = {
    org: 'pass', pass: 'org', def: 'jump', jump: 'def', press: 'speed', speed: 'press',
    atk: 'shoot', shoot: 'atk'
  };
  (function () {
    var i, j, m, keys, t;
    for (i = 0; i < MANAGERS.length; i++) {
      m = MANAGERS[i];
      keys = [];
      for (j = 0; j < (m.traits || []).length && keys.length < MGR_TRAIT_N; j++) {
        t = m.traits[j] && m.traits[j].k;
        if (t && keys.indexOf(t) < 0) { keys.push(t); }
      }
      if (keys.length < MGR_TRAIT_N) {
        for (j = 0; j < keys.length; j++) {
          t = MGR_PARTNER[keys[j]];
          if (t && keys.indexOf(t) < 0) { keys.push(t); break; }
        }
      }
      while (keys.length < MGR_TRAIT_N) { keys.push(keys.length ? 'org' : 'pass'); }
      m.rawTraits = m.traits;
      m.traits = [];
      for (j = 0; j < keys.length; j++) { m.traits.push({ k: keys[j], v: MGR_TRAIT_PT }); }
    }
  })();
  DS.MGR_TRAIT_PT = MGR_TRAIT_PT;
  DS.MGR_TRAIT_N = MGR_TRAIT_N;
  /* 육성 배율 — v124: **등급이 값을 정한다**
       동 유소년 +10% / 선수 +5% · 은 +16% / +10% · 금 +23% / +15% · 레전드 +30% / +20%
     v123까지는 모든 감독이 +28% / +12% 로 같았다(MGR_EXP_MULT · MGR_YOUTH_MULT 한 값).
     승급한 감독은 game.js effectiveManager 가 승급 등급으로 이 값을 다시 입힌다. */
  DS.MGR_EXP_MULT = 1 + MGR_TIER_EXP.legend.player;    /* 호환용 — 이제 '전 감독 공통값'이 아니다 */
  DS.MGR_YOUTH_MULT = 1 + MGR_TIER_EXP.legend.youth;
  (function () {
    var i, g, te;
    for (i = 0; i < MANAGERS.length; i++) {
      g = MANAGERS[i].growth;
      if (!g) { continue; }
      te = MGR_TIER_EXP[MANAGERS[i].rarity] || MGR_TIER_EXP.dong;
      g.expMult = 1 + te.player;
      g.youthMult = 1 + te.youth;
    }
  })();

  /* ── ①-b 3축 — ② 수비/압박 스타일 (press · counter · possession · direct) ──
     수치는 js/match.js 가 그대로 읽어 라인 높이·압박 인원/반경·블록 간격·패스 취향을 바꾼다.
       press  : 압박 지표 가산 (그 팀 press = 포메이션 + 전술철학 + 이 값)
       line   : 수비 라인 높이 가산 (depth = 12 + line×0.44 + 이 값)
       block  : 두 줄 블록 간격 가산 (blockBank)
       through/long/short/maxPass/tempo/width : 패스 성향 가산
       tackle : 태클 판정 가산 (수비수·미드필더)
       drain  : 체력 소모 배율 */
  var PRESS_STYLES = {
    press: {
      key: 'press', name: '전방 압박', short: 'PRESS', icon: '🔥', color: '#e2553f',
      line: '상대 진영부터 물고 늘어진다 — 라인이 높고 압박 인원이 많다',
      press: 11, line: 5, block: 1.0, width: 1, tempo: 4,
      through: -0.06, long: -0.12, short: 0.08, maxPass: -2,
      tackle: 2.4, drain: 1.05, fwStay: 2
    },
    counter: {
      key: 'counter', name: '선수비 후역습', short: 'COUNTER', icon: '🧱', color: '#3f7fb8',
      line: '두 줄로 내려앉아 버티다가, 한 번에 세로로 찌른다',
      press: -10, line: -7, block: -2.0, width: -3, tempo: -2,
      through: 0.22, long: 0.22, short: -0.12, maxPass: 3,
      tackle: 0.6, drain: 0.96, fwStay: 8
    },
    possession: {
      key: 'possession', name: '점유 조르기', short: 'POSSESSION', icon: '🎼', color: '#38a86b',
      line: '공을 오래 잡고 짧게 돌리며 상대를 지치게 한다',
      press: 2, line: 3, block: 0.6, width: -2, tempo: -4,
      through: -0.04, long: -0.35, short: 0.28, maxPass: -4,
      tackle: 0.8, drain: 0.98, fwStay: 0
    },
    direct: {
      key: 'direct', name: '직선 롱볼', short: 'DIRECT', icon: '➡️', color: '#4aa8e0',
      line: '중원을 건너뛰고 최전방·측면으로 곧장 보낸다',
      press: -2, line: -1, block: 0.2, width: 3, tempo: 6,
      through: 0.08, long: 0.55, short: -0.28, maxPass: 4,
      tackle: 0.4, drain: 1.02, fwStay: 5
    }
  };
  DS.PRESS_STYLES = PRESS_STYLES;
  DS.PRESS_STYLE_KEYS = ['press', 'counter', 'possession', 'direct'];
  DS.pressStyleOf = function (k) { return PRESS_STYLES[k] || PRESS_STYLES.possession; };

  /* ── ①-c 3축 — ③ 주 공격 루트 (center · wing · half · target) ── */
  var ATTACK_ROUTES = {
    center: {
      key: 'center', name: '중앙 2:1 침투', short: 'CENTER', icon: '🎯', color: '#8a5cd6',
      line: '중앙에서 2:1 벽패스·스루패스로 수비 라인 사이를 찢는다',
      through: 0.32, cross: -0.14, long: -0.14, short: 0.16, width: -2, shoot: 0.02, fwStay: 1
    },
    wing: {
      key: 'wing', name: '좌·우 측면 크로스', short: 'WING', icon: '📐', color: '#c8a83a',
      line: '터치라인까지 벌린 뒤 크로스로 골문 앞을 노린다',
      through: -0.12, cross: 0.60, long: 0.15, short: -0.08, width: 4, shoot: 0, fwStay: 3
    },
    half: {
      key: 'half', name: '하프스페이스·컷백', short: 'HALF-SPACE', icon: '↩️', color: '#2f8f62',
      line: '중앙과 측면 사이로 접어 들어가 컷백·감아차기를 만든다',
      through: 0.15, cross: 0.30, long: -0.10, short: 0.08, width: 2, shoot: 0.03, fwStay: 2
    },
    target: {
      key: 'target', name: '타겟맨 롱볼', short: 'TARGET', icon: '💪', color: '#a8762f',
      line: '최전방에 긴 공을 얹어 두 번째 공과 헤더로 끝낸다',
      through: -0.18, cross: 0.32, long: 0.55, short: -0.12, width: 2, shoot: -0.01, fwStay: 4
    }
  };
  DS.ATTACK_ROUTES = ATTACK_ROUTES;
  DS.ATTACK_ROUTE_KEYS = ['center', 'wing', 'half', 'target'];
  DS.attackRouteOf = function (k) { return ATTACK_ROUTES[k] || ATTACK_ROUTES.center; };

  /* ── ①-d 변형 대형(shape) — 같은 4-4-2라도 좁은 다이아 / 측면 플랫처럼 세부 성향이 다르다 ── */
  var MGR_SHAPES = {
    flat:    { key: 'flat',    name: '측면 플랫',   width: 6,  bank: 0,    line: 0,  desc: '4선을 넓게 펴고 터치라인에서 공을 받는다' },
    diamond: { key: 'diamond', name: '좁은 다이아', width: -7, bank: 1.2,  line: 1,  desc: '중원을 다이아로 좁혀 중앙 숫자로 누른다' },
    narrow:  { key: 'narrow',  name: '좁은 블록',   width: -5, bank: -1.4, line: -2, desc: '간격을 좁혀 두 줄 블록을 단단하게 세운다' },
    wide:    { key: 'wide',    name: '넓은 대형',   width: 9,  bank: 0.6,  line: 1,  desc: '좌우로 최대한 벌려 측면 공간을 크게 쓴다' },
    high:    { key: 'high',    name: '하이 라인',   width: 2,  bank: 2.0,  line: 4,  desc: '수비 라인을 높여 상대를 자기 진영에 가둔다' },
    low:     { key: 'low',     name: '로우 블록',   width: -2, bank: -2.0, line: -6, desc: '라인을 내려 박스 앞을 두껍게 막는다' },
    two:     { key: 'two',     name: '두 줄 간격',  width: 1,  bank: 1.6,  line: 0,  desc: '두 줄 간격을 벌려 두 번째 공을 잡는다' },
    box:     { key: 'box',     name: '박스 미드필더', width: -2, bank: 0.8, line: 2, desc: '미드필더가 박스 안까지 들어가 숫자를 만든다' }
  };
  DS.MGR_SHAPES = MGR_SHAPES;
  DS.shapeOf = function (k) { return MGR_SHAPES[k] || MGR_SHAPES.flat; };

  /* ── ①-e 50명 감독별 3축 ──
     [ 압박 스타일, 주 공격 루트, 변형 대형 ] — 주 포메이션/변형 포메이션은 기존 formation·alt 그대로.
     같은 4-4-2 감독도(m01 · m08 · m18 · m32 · m33 · m39) 압박/역습/점유, 중앙/측면/하프스페이스로
     서로 다른 축을 갖는다. */
  var MGR_AXES = {
    m01: ['possession', 'center', 'flat'],
    m02: ['counter', 'half', 'low'],
    m03: ['press', 'wing', 'high'],
    m04: ['possession', 'half', 'diamond'],
    m05: ['direct', 'target', 'low'],
    m06: ['direct', 'center', 'two'],
    m07: ['press', 'wing', 'high'],
    m08: ['direct', 'wing', 'wide'],
    m09: ['press', 'half', 'high'],
    m10: ['counter', 'center', 'diamond'],
    m11: ['possession', 'center', 'diamond'],
    m12: ['counter', 'target', 'low'],
    m13: ['direct', 'wing', 'wide'],
    m14: ['direct', 'wing', 'wide'],
    m15: ['possession', 'half', 'narrow'],
    m16: ['possession', 'center', 'box'],
    m17: ['press', 'wing', 'high'],
    m18: ['press', 'half', 'flat'],
    m19: ['press', 'center', 'high'],
    m20: ['direct', 'wing', 'wide'],
    m21: ['possession', 'half', 'box'],
    m22: ['counter', 'target', 'low'],
    m23: ['direct', 'wing', 'wide'],
    m24: ['direct', 'target', 'wide'],
    m25: ['possession', 'center', 'narrow'],
    m26: ['possession', 'half', 'two'],
    m27: ['press', 'wing', 'high'],
    m28: ['possession', 'half', 'diamond'],
    m29: ['counter', 'target', 'low'],
    m30: ['direct', 'center', 'wide'],
    m31: ['press', 'wing', 'high'],
    m32: ['possession', 'half', 'flat'],
    m33: ['counter', 'center', 'narrow'],
    m34: ['counter', 'half', 'low'],
    m35: ['press', 'center', 'high'],
    m36: ['possession', 'center', 'diamond'],
    m37: ['direct', 'target', 'low'],
    m38: ['possession', 'half', 'box'],
    m39: ['direct', 'wing', 'flat'],
    m40: ['possession', 'center', 'narrow'],
    m41: ['direct', 'target', 'two'],
    m42: ['counter', 'wing', 'low'],
    m43: ['press', 'half', 'two'],
    m44: ['direct', 'wing', 'wide'],
    m45: ['possession', 'center', 'box'],
    m46: ['possession', 'half', 'diamond'],
    m47: ['counter', 'center', 'low'],
    m48: ['direct', 'center', 'wide'],
    m49: ['possession', 'half', 'diamond'],
    m50: ['press', 'wing', 'high']
  };
  /* 추천 롤·카드 — 축에서 자동으로 뽑는다(감독별로 손으로 적지 않아 50명이 서로 어긋나지 않는다) */
  var ROUTE_ROLES = {
    center: ['false9', 'mezzala'], wing: ['wingback', 'inverted'],
    half: ['mezzala', 'regista'], target: ['target', 'poacher']
  };
  var PRESS_ROLES = { press: ['b2b'], counter: ['bpd', 'poacher'], possession: ['regista'], direct: ['target'] };
  var ROUTE_CARDS = {
    center: ['false9', 'linebreak'], wing: ['target', 'halfspace'],
    half: ['halfspace', 'linebreak'], target: ['target', 'longshot']
  };
  var PRESS_CARDS = {
    press: ['gegen', 'trigger'], counter: ['counter', 'parkbus'],
    possession: ['tikitaka', 'build'], direct: ['longshot', 'joker']
  };
  /* 감독의 3축을 한 객체로 — 없거나 옛 데이터면 철학(tacticStyle)에서 유추한다 */
  DS.mgrAxes = function (m) {
    if (!m) { return DS.mgrAxes(DS.MANAGERS[0]); }
    if (m.axes && m.axes.press && m.axes.route) { return m.axes; }
    var row = MGR_AXES[m.id];
    if (!row) {
      var st = m.tacticStyle || 'balanced';
      row = [
        st === 'gegenpress' ? 'press' : (st === 'counter' ? 'counter' : (st === 'direct' || st === 'wingplay' ? 'direct' : 'possession')),
        st === 'wingplay' ? 'wing' : (st === 'direct' ? 'target' : (st === 'tikitaka' ? 'half' : 'center')),
        'flat'
      ];
    }
    var roles = [], cards = [], i;
    var pr = ROUTE_ROLES[row[1]] || [], pp = PRESS_ROLES[row[0]] || [];
    for (i = 0; i < pp.length; i++) { if (roles.indexOf(pp[i]) < 0) { roles.push(pp[i]); } }
    for (i = 0; i < pr.length; i++) { if (roles.indexOf(pr[i]) < 0) { roles.push(pr[i]); } }
    var cr = ROUTE_CARDS[row[1]] || [], cp = PRESS_CARDS[row[0]] || [];
    for (i = 0; i < cr.length && cards.length < 2; i++) { if (cards.indexOf(cr[i]) < 0) { cards.push(cr[i]); } }
    for (i = 0; i < cp.length && cards.length < 3; i++) { if (cards.indexOf(cp[i]) < 0) { cards.push(cp[i]); } }
    m.axes = {
      press: row[0], route: row[1], shape: row[2],
      roles: roles.slice(0, 3), cards: cards.slice(0, 3)
    };
    return m.axes;
  };
  /* 3축 칩 — UI가 그대로 그린다 (포메이션 · 압박/역습 · 주 공격 루트 · 변형 대형) */
  DS.mgrAxisChips = function (m) {
    var ax = DS.mgrAxes(m), p = DS.pressStyleOf(ax.press), r = DS.attackRouteOf(ax.route), sh = DS.shapeOf(ax.shape), out = [];
    out.push({ k: 'press', label: p.name, icon: p.icon, color: p.color, t: p.line });
    out.push({ k: 'route', label: r.name, icon: r.icon, color: r.color, t: r.line });
    out.push({ k: 'shape', label: sh.name, icon: '🧩', color: '#6b7f8a', t: sh.desc });
    return out;
  };
  /* 3축을 기존 전술 철학(TACTIC_STYLES) 위에 얹는다.
     js/match.js 의 styleOf(side) 한 곳만 거치면 라인·압박·블록·패스 취향·크로스가 전부 따라온다. */
  DS.applyAxes = function (base, ax) {
    if (!ax || !base) { return base; }
    if (base.__ax && base.__ax === ax) { return base; }
    var p = DS.pressStyleOf(ax.press), r = DS.attackRouteOf(ax.route), sh = DS.shapeOf(ax.shape), out = {}, k;
    for (k in base) { if (base.hasOwnProperty(k)) { out[k] = base[k]; } }
    out.press = base.press + p.press + (sh.press || 0);
    out.line = base.line + p.line + (sh.line || 0);
    out.width = base.width + p.width + sh.width + (r.width || 0);
    out.tempo = base.tempo + p.tempo;
    out.blockBank = clamp(base.blockBank + p.block + sh.bank, 7.0, 16.0);
    out.fwStay = (base.fwStay || 0) + p.fwStay + r.fwStay;
    out.throughBias = clamp(base.throughBias + p.through + r.through, 0.35, 3.2);
    out.crossBias = clamp(base.crossBias + r.cross + (p.key === 'direct' ? 0.15 : 0), 0.25, 3.4);
    out.longBias = clamp(base.longBias + p.long + r.long, -1.6, 3.0);
    out.shortBias = clamp(base.shortBias + p.short + r.short, -1.4, 2.4);
    out.maxPass = clamp(base.maxPass + p.maxPass, 36, 74);
    out.shootBias = clamp(base.shootBias + (r.shoot || 0) + (p.key === 'press' ? 0.04 : 0), 0.8, 1.3);
    out.key = base.key;
    out.name = base.name;
    out.__ax = ax;
    out.axPress = p;
    out.axRoute = r;
    out.axShape = sh;
    return out;
  };
  DS.mgrAxisLine = function (m) {
    var ax = DS.mgrAxes(m), p = DS.pressStyleOf(ax.press), r = DS.attackRouteOf(ax.route), sh = DS.shapeOf(ax.shape);
    return p.name + ' · ' + r.name + ' · ' + sh.name;
  };
  /* ── ④-b 50명 감독을 세분화 포메이션 변형에 배치 ──
     감독의 3축이 공격형(압박·직선)이면 윙백·공미(-W) 변형, 수비형(역습·점유)이면 더블 볼란치·풀백(-D) 변형을
     주 포메이션으로 갖는다. 두 번째 포메이션(alt)은 원래 가족을 유지하되 반대 성향 변형을 쓴다.
     → 같은 4-4-2 감독도 '4-4-2D(더블DM)' / '4-4-2W(윙백·AM)' 로 갈리고, 압박/루트까지 겹치지 않는다. */
  (function () {
    var i, j, m, fam, fam2, ax, want, prim, alt, vs;
    for (i = 0; i < MANAGERS.length; i++) {
      m = MANAGERS[i];
      fam = DS.familyOf(m.formation);
      fam2 = DS.familyOf(m.alt || m.formation);
      ax = DS.mgrAxes(m);
      want = (ax.press === 'press' || ax.press === 'direct') ? 'W' : 'D';
      prim = FORMATIONS[fam + want] ? (fam + want) : fam;
      alt = FORMATIONS[fam2 + (want === 'W' ? 'D' : 'W')] ? (fam2 + (want === 'W' ? 'D' : 'W')) : fam2;
      m.formationBase = m.formation;
      m.altBase = m.alt;
      m.formation = prim;
      m.alt = alt;
    }
  })();
  /* 감독이 대표하는 변형 — 화면에서 '감독 고유 포메이션'으로 보인다 */
  DS.mgrFormationText = function (m) {
    var f = m ? FORMATIONS[m.formation] : null;
    if (!f) { return ''; }
    return (f.name || m.formation) + ' · ' + DS.formationLineup(m.formation);
  };

  /* ══════════════════════════════════════════════════════════════════════════
     v117 — 감독별 고유 포메이션 3개 (호진님 승인: "감독마다 고유 포메이션 3개씩만")

     감독 한 명이 쓰는 대형을 셋으로 좁힌다: [주력(formation) · 보편(alt) · 특화(3번째)].
     셋 다 FORMATIONS 에 있는 실제 대형이고, 셋 중 **최소 하나는 4백 기본 대형**
     (4-4-2 · 4-2-3-1 · 4-3-3 · 4-1-4-1)이라 창단 드래프트 직후의 얇은 스쿼드로도
     무리 없이 소화된다. 세 번째는 그 감독의 전술 성향과 어울리는 대형을 골라,
     감독을 바꾸면 플레이 방식이 실제로 달라지게 했다(감독 영입·교체의 재미).
     ══════════════════════════════════════════════════════════════════════════ */
  var MGR_THIRD = {
    /* 동급 8명 */
    m01: '4-1-4-1', m02: '4-4-2',   m03: '4-2-3-1', m04: '4-1-4-1',
    m05: '4-4-2',   m06: '4-4-2',   m07: '4-3-3',   m08: '4-3-3',
    /* 은급 10명 */
    m09: '4-3-3',   m10: '5-3-2',   m11: '4-2-3-1', m12: '4-1-4-1',
    m13: '4-3-3',   m14: '4-4-2',   m15: '4-2-3-1', m16: '4-2-3-1',
    m17: '4-4-2',   m18: '4-3-3',
    /* 금급 9명 */
    m19: '4-3-3',   m20: '3-5-2',   m21: '3-4-2-1', m22: '4-1-4-1',
    m23: '4-3-3',   m24: '4-4-2',   m25: '4-4-2',   m26: '4-2-3-1',
    m27: '4-2-3-1',
    /* 레전드 5명 */
    m28: '4-1-4-1', m29: '4-1-4-1', m30: '4-4-2',   m31: '4-3-3',
    m32: '4-2-3-1',
    /* 추가 동급 5명 */
    m33: '4-1-3-2', m34: '5-3-2',   m35: '4-2-3-1', m36: '4-1-4-1',
    m37: '4-4-2',
    /* 추가 은급 6명 */
    m38: '3-4-2-1', m39: '4-3-3',   m40: '4-2-3-1', m41: '4-4-2',
    m42: '5-3-2',   m43: '3-4-2-1',
    /* 추가 금급 5명 */
    m44: '3-4-2-1', m45: '4-3-3',   m46: '4-1-4-1', m47: '4-4-2',
    m48: '4-4-2',
    /* 추가 레전드 2명 */
    m49: '4-2-3-1', m50: '3-5-2'
  };
  DS.MGR_THIRD = MGR_THIRD;
  (function () {
    var i, j, m, out, fill = ['4-4-2', '4-2-3-1', '4-3-3', '4-1-4-1', '3-5-2', '5-3-2'];
    for (i = 0; i < MANAGERS.length; i++) {
      m = MANAGERS[i];
      out = [];
      if (m.formation && FORMATIONS[m.formation]) { out.push(m.formation); }
      if (m.alt && FORMATIONS[m.alt] && out.indexOf(m.alt) < 0) { out.push(m.alt); }
      if (MGR_THIRD[m.id] && FORMATIONS[MGR_THIRD[m.id]] && out.indexOf(MGR_THIRD[m.id]) < 0) { out.push(MGR_THIRD[m.id]); }
      /* 데이터가 모자라도 늘 3개가 되게 기본 대형으로 채운다 */
      for (j = 0; j < fill.length && out.length < 3; j++) { if (out.indexOf(fill[j]) < 0) { out.push(fill[j]); } }
      m.formations = out.slice(0, 3);
    }
  })();
  /* 감독의 3개 대형 — 화면·세이브 보정이 모두 이 함수 하나를 읽는다 */
  DS.mgrFormations = function (m) { return DS.managerFormations(m); };
  /* 이 감독이 쓸 수 있는 대형인가 */
  DS.mgrOwnsFormation = function (m, f) {
    return !!(f && DS.managerFormations(m).indexOf(f) >= 0);
  };
  /* 세이브에 남은 대형 → 이 감독의 대형으로 맞춘다 (숙련도 formExp 는 건드리지 않는다)
     · 그대로 쓸 수 있으면 그대로
     · 변형(-D·-W·-S)이면 같은 가족이 감독 대형에 있을 때 그 가족으로
     · 아니면 주력(첫 번째) */
  DS.mgrFormationOf = function (m, f) {
    var list = DS.managerFormations(m);
    if (!list.length) { return DS.FORMATIONS[f] ? f : '4-4-2'; }
    if (f && list.indexOf(f) >= 0) { return f; }
    if (f && FORMATIONS[f]) {
      var fam = FORMATIONS[f].variantOf || f, i;
      if (list.indexOf(fam) >= 0) { return fam; }
      /* 같은 가족의 다른 키(원형 ↔ 변형)가 감독 대형에 있으면 그것으로 — 의도를 살린다 */
      for (i = 0; i < list.length; i++) {
        if ((FORMATIONS[list[i]].variantOf || list[i]) === fam) { return list[i]; }
      }
    }
    return list[0];
  };

  /* ═══════════════════════════════════════════════════════════════════════════
     v60 ② — 100시즌 장기 순환: 세계 클럽 월드컵 · 특수 룰 시즌
     ═══════════════════════════════════════════════════════════════════════════ */

  /* ── ②-a 세계 클럽 월드컵 — 대륙 챔피언스 우승/결승 진출 시 다음 시즌 해금 (v242: country 부여 — 선수·감독 이름/국기) ──
     유럽·남미·아프리카·북중미 최강 구단 8팀 + 우리 구단(대륙 대표) 8강 단판 토너먼트.
     v124 — 대회 위계 정리: 클럽 월드컵은 **국가대표 월드컵 아래**다.
       클럽 월드컵 base 82~88 (실효 strength+8 = 90~96) < 국가대표 월드컵 base 86~93 (실효 94~101) */
  var CWC_CLUBS = [
    { id: 'cwc_eu1', name: '레알 아스텔', short: '아스텔', region: '유럽', country: 'ES', strength: 88, formation: '4-3-3', emblem: 'crown', kit: { shirt: '#f4f1e4', shorts: '#1b2430', trim: '#c8a83a' } },
    { id: 'cwc_eu2', name: '노르드 하이드', short: '하이드', region: '유럽', country: 'NL', strength: 87, formation: '4-2-3-1', emblem: 'shield', kit: { shirt: '#2f5fa8', shorts: '#101a2c', trim: '#d8e8ff' } },
    { id: 'cwc_sa1', name: '리베르타드 델 수르', short: '리베르타드', region: '남미', country: 'AR', strength: 86, formation: '4-2-2-2', emblem: 'star', kit: { shirt: '#e0c020', shorts: '#1d2418', trim: '#2f6f4a' } },
    { id: 'cwc_sa2', name: '상파울루 아우루', short: '아우루', region: '남미', country: 'BR', strength: 84, formation: '3-4-1-2', emblem: 'flame', kit: { shirt: '#c8432f', shorts: '#1d1d1d', trim: '#f6e6c8' } },
    { id: 'cwc_af1', name: '카이로 피라미드', short: '피라미드', region: '아프리카', country: 'EG', strength: 83, formation: '4-4-2', emblem: 'sun', kit: { shirt: '#d08a1e', shorts: '#241a10', trim: '#fff0c0' } },
    { id: 'cwc_af2', name: '라고스 라이언스', short: '라이언스', region: '아프리카', country: 'NG', strength: 82, formation: '5-3-2', emblem: 'claw', kit: { shirt: '#2a7a45', shorts: '#12241c', trim: '#e6f6c0' } },
    { id: 'cwc_na1', name: '몬테레이 아길라', short: '아길라', region: '북중미', country: 'MX', strength: 84, formation: '4-2-3-1', emblem: 'bolt', kit: { shirt: '#2f7a8a', shorts: '#10202a', trim: '#c8f0f6' } },
    { id: 'cwc_na2', name: 'LA 선셋', short: '선셋', region: '북중미', country: 'US', strength: 82, formation: '4-3-3', emblem: 'wave', kit: { shirt: '#b8461e', shorts: '#1a1512', trim: '#ffd0a0' } }
  ];
  DS.CWC_TIER = { label: '클럽 월드컵', rank: 2, base: [82, 88], eff: [90, 96] };
  DS.CWC_CLUBS = CWC_CLUBS;
  DS.cwcClubOf = function (id) {
    var i;
    for (i = 0; i < CWC_CLUBS.length; i++) { if (CWC_CLUBS[i].id === id) { return CWC_CLUBS[i]; } }
    return null;
  };
  DS.CWC_ROUNDS = ['8강', '4강', '결승'];
  DS.CWC_GATES = [12, 20, 30];
  DS.CWC_PRIZE = [9000, 16000, 32000];
  DS.CWC_FANS = [260, 380, 700];
  DS.CWC_REP = [24, 36, 70];
  /* v169b — 클럽 월드컵 우승 덩어리 30% 삭감: 48,000→33,600 (라운드 상금은 그대로) */
  DS.CWC_CHAMP = 33600;
  DS.CWC_CHAMP_REP = 110;

  /* ── ②-b 특수 룰 시즌 (5시즌 마일스톤 · 10시즌마다 큰 보상) ──
     시즌 테마 룰 2개 중 하나를 골라 그 시즌을 치른다. 룰은 경기 엔진에도 걸린다(위반 시 xG·패스 손해).
     목표를 지키면 시즌 결산에서 특별 보상. */
  var SEASON_RULES = [
    {
      key: 'u21', name: 'U-21 3명 선발 의무', icon: '🌱', color: '#3d8f5c',
      line: '21세 이하 선수를 선발 3명 이상 내보내야 합니다',
      desc: '어린 선수를 키우는 시즌. 21세 이하 선발 3명을 지키면 전 경기에 유소년 성장 보너스, 시즌 결산에 특별 보상.',
      reward: { money: 18000, rep: 30, shard: 3, core: 1 },
      check: function (st, S) {
        var i, n = 0, p;
        for (i = 0; i < st.length; i++) { p = st[i]; if (p && p.age <= 21) { n++; } }
        return n >= 3 ? n : 0;
      },
      need: 3, human: '21세 이하'
    },
    {
      key: 'veteran', name: '베테랑 2명 선발', icon: '🎖️', color: '#a87513',
      line: '30세 이상 선수를 선발 2명 이상 내보내야 합니다',
      desc: '경험의 시즌. 30세 이상 베테랑 2명을 세우면 후반 집중력 보너스, 시즌 결산에 특별 보상.',
      reward: { money: 16000, rep: 26, shard: 3, core: 1 },
      check: function (st, S) {
        var i, n = 0, p;
        for (i = 0; i < st.length; i++) { p = st[i]; if (p && p.age >= 30) { n++; } }
        return n >= 2 ? n : 0;
      },
      need: 2, human: '30세 이상'
    },
    {
      key: 'academy', name: '유소년 출신 2명 선발', icon: '🏫', color: '#2f6f9e',
      line: '우리 아카데미 출신을 선발 2명 이상 내보내야 합니다',
      desc: '클럽 철학의 시즌. 아카데미에서 키운 선수 2명을 선발에 올리면 홈 팬 보너스, 시즌 결산에 특별 보상.',
      reward: { money: 17000, rep: 28, shard: 3, core: 1 },
      check: function (st, S) {
        var i, n = 0, p;
        for (i = 0; i < st.length; i++) {
          p = st[i];
          if (p && (DS.isYouthOrigin(p) || p.academy || p.fromYouth)) { n++; }
        }
        return n >= 2 ? n : 0;
      },
      need: 2, human: '아카데미 출신'
    }
  ];
  DS.SEASON_RULES = SEASON_RULES;
  DS.seasonRuleOf = function (k) {
    var i;
    for (i = 0; i < SEASON_RULES.length; i++) { if (SEASON_RULES[i].key === k) { return SEASON_RULES[i]; } }
    return null;
  };
  /* 마일스톤: 5시즌마다 룰 시즌, 10시즌마다 큰 보상(보상 ×1.6) */
  DS.isRuleSeason = function (season) { return season >= 5 && season % 5 === 0; };
  DS.isGrandSeason = function (season) { return season >= 10 && season % 10 === 0; };
  /* 룰 위반 시 경기 엔진 손해 — 타워 룰과 같은 형식(v42cfg.rule)을 그대로 쓴다 */
  DS.rulePenalty = function (ok) {
    if (ok) { return null; }
    return { xg: 0.92, passErr: 1.05, tag: '룰 위반' };
  };

  /* ═══════════════════════════════════════════════════════════════
     v78 — 프로 서사 3대 시스템의 데이터 층
       ① 선수 기복(폼) 상태표 · 폼 계수        — DS.FORM_STATES / DS.ensureForm / DS.formK
       ② 가상 빅클럽 · 가상 국가대표 이름표    — DS.STORY_CLUBS / DS.NAT_TEAM
       ③ 명예의 전당 올스타 11 보충 레전드     — DS.HOF_LEGENDS
     라이선스 클린 원칙: 아래 구단·인물 이름은 전부 이 게임을 위해 지어낸 가상 이름이다.
     실존 구단·선수를 연상시키는 이름은 넣지 않는다.
     ═══════════════════════════════════════════════════════════════ */

  /* ── ① 폼 상태표 ────────────────────────────────────────────────
     v(0~100) 하나로 상태를 정하고, 상태가 경기 판정에 곱해지는 계수를 정한다.
     계수는 '과하지 않게' — 최고(절정+부활) 1.08 · 최저(깊은 슬럼프) 0.93.
     · 패스 오차 ÷k (1.08 → 오차 -7.4%)
     · 슛 정확도 +0.30×(k-1) (1.06 → +1.8%p) · xG ×k
     · 태클·압박 ×k
     기준선(v=60, 안정)은 정확히 1.0 이라 폼 데이터가 없는 옛 세이브·상대 AI 는 지금과 똑같이 뛴다. */
  var FORM_STATES = [
    { k: 'revive', name: '부활 각성', icon: '⚡', color: '#b8860b', bg: '#fff3cf',
      ko: '슬럼프를 이겨내고 살아났다', fx: '+8% 슛·패스·압박', d: 0.076 },
    { k: 'hot', name: '절정', icon: '🔥', color: '#c8432f', bg: '#ffe4dc',
      ko: '무엇을 해도 통한다', fx: '+6% 슛·패스·압박', d: 0.055 },
    { k: 'up', name: '상승', icon: '↗', color: '#3f8f3a', bg: '#e7f7e2',
      ko: '감각이 올라오고 있다', fx: '+3% 슛·패스·압박', d: 0.028 },
    { k: 'stable', name: '안정', icon: '•', color: '#7d8a72', bg: '#f1f3ec',
      ko: '제 몫을 한다', fx: '표준', d: 0 },
    { k: 'slump', name: '슬럼프', icon: '↘', color: '#2f6f9e', bg: '#e4eef8',
      ko: '몸이 무겁다', fx: '-4% 슛·패스·압박', d: -0.042 },
    { k: 'deep', name: '깊은 슬럼프', icon: '🧊', color: '#4a5a8f', bg: '#e6e9f4',
      ko: '자신감을 잃었다', fx: '-7% 슛·패스·압박', d: -0.070 }
  ];
  DS.FORM_STATES = FORM_STATES;
  DS.FORM_BASE = 60;          /* 안정 기준선 */
  DS.FORM_HOT = 78;           /* 절정 진입 */
  DS.FORM_UP = 66;
  DS.FORM_SLUMP = 46;
  DS.FORM_DEEP = 26;
  DS.formState = function (k) {
    for (var i = 0; i < FORM_STATES.length; i++) { if (FORM_STATES[i].k === k) { return FORM_STATES[i]; } }
    return FORM_STATES[3];
  };
  /* 폼 값 → 상태 키. 부활 각성(rev>0)이 남아 있으면 그 표시가 우선한다. */
  DS.formStateKey = function (f) {
    if (!f) { return 'stable'; }
    if (f.rev > 0) { return 'revive'; }
    var v = (typeof f.v === 'number' && isFinite(f.v)) ? f.v : DS.FORM_BASE;
    if (v >= DS.FORM_HOT) { return 'hot'; }
    if (v >= DS.FORM_UP) { return 'up'; }
    if (v >= DS.FORM_SLUMP) { return 'stable'; }
    if (v >= DS.FORM_DEEP) { return 'slump'; }
    return 'deep';
  };
  /* 폼 계수(경기 판정에 곱한다). v192 — 폼 컨텐츠 제거로 항상 1.0(중립).
     옛 세이브의 p.form 필드는 읽을 수만 있고 경기 판정에는 반영하지 않는다. */
  DS.formK = function (p) {
    if (DS.FEATURES && DS.FEATURES.form === false) { return 1; }
    var f = (p && p.form) ? p.form : null;
    if (!f || typeof f.v !== 'number' || !isFinite(f.v)) { return 1; }
    return Math.max(0.92, Math.min(1.09, 1 + DS.formState(DS.formStateKey(f)).d));
  };
  /* 폼 상태 정리 — 옛 세이브·새 선수 모두 여기로 한 번 보정한다. */
  DS.ensureForm = function (p, seed) {
    if (!p) { return null; }
    var f = p.form;
    if (!f || typeof f !== 'object') { f = p.form = {}; }
    if (typeof f.v !== 'number' || !isFinite(f.v)) {
      /* 처음 폼을 받는 선수는 능력치·나이로 살짝 다르게 시작한다(전원 60 고정은 기계 같다) */
      var v = DS.FORM_BASE + ((p.s || 5) - 5) * 2 + ((p.age || 24) < 23 ? 4 : 0);
      f.v = Math.max(45, Math.min(72, v));
    }
    f.v = Math.max(0, Math.min(100, f.v));
    if (!Array.isArray(f.hist)) { f.hist = []; }
    if (typeof f.rev !== 'number' || !isFinite(f.rev)) { f.rev = 0; }
    if (typeof f.sg !== 'number') { f.sg = 0; }      /* 연속 좋은 경기 */
    if (typeof f.sb !== 'number') { f.sb = 0; }      /* 연속 나쁜 경기 */
    if (typeof f.last !== 'number') { f.last = 0; }
    if (typeof f.season !== 'number') { f.season = 0; }
    if (!f.note) { f.note = ''; }
    f.st = DS.formStateKey(f);
    return f;
  };
  /* 폼 변화(+/-)는 반드시 이 함수로만 — 상태 키·부활 판정을 한 곳에서 맞춘다. */
  DS.formShift = function (p, d, why) {
    if (!p || !d) { return DS.ensureForm(p); }
    var f = DS.ensureForm(p);
    if (DS.FEATURES && DS.FEATURES.form === false) { return { p: p, from: f.v, to: f.v, fromSt: f.st, st: f.st, rev: f.rev || 0 }; }
    var was = f.v, wasSt = f.st, wasSlump = (was <= DS.FORM_SLUMP);
    f.v = Math.max(0, Math.min(100, Math.round(was + d)));
    if (wasSlump && f.v >= 55 && d >= 8) { f.rev = 2; }   /* 슬럼프 탈출 → 두 경기 부활 각성 */
    f.st = DS.formStateKey(f);
    if (why) { f.note = why; }
    return { p: p, from: was, to: f.v, fromSt: wasSt, st: f.st, rev: f.rev };
  };
  DS.formLabel = function (p) { var f = DS.ensureForm(p); return DS.formState(f.st).name; };
  /* 폼이 오르내린 폭을 한 줄 서사로 — 결과서·라커룸 카드에 쓴다. */
  DS.formLine = function (r) {
    if (!r) { return ''; }
    var st = DS.formState(r.st), up = r.to - r.from;
    if (r.st === 'revive') { return '슬럼프를 이겨내고 부활 각성 — ' + st.icon + ' ' + st.name; }
    if (up >= 12) { return (r.st === 'slump' || r.st === 'deep' ? '슬럼프에서 살아나는 중' : '폼 급상승') + ' — ' + st.icon + ' ' + st.name + ' (' + r.from + '→' + r.to + ')'; }
    if (up <= -12) { return (r.st === 'hot' || r.st === 'up' ? '감각이 식는 중' : '폼 하락') + ' — ' + st.icon + ' ' + st.name + ' (' + r.from + '→' + r.to + ')'; }
    return st.icon + ' ' + st.name + ' (' + r.from + '→' + r.to + ')';
  };

  /* ── ② 가상 빅클럽 · 가상 국가대표 (100% 창작) ─────────────────── */
  var STORY_CLUBS = [
    { id: 'atlas', name: '아틀라스 유나이티드', short: '아틀라스', region: '유럽 명문', color: '#1f3f8a', accent: '#e8c96a',
      line: '유럽 챔피언스 단골 — 거대한 구단과 압도적인 연봉' },
    { id: 'nordic', name: '노르딕 블루윙스', short: '블루윙스', region: '북유럽 명문', color: '#1f6f9e', accent: '#d6ecff',
      line: '북유럽의 기술 축구 — 젊은 선수를 키우는 명가' },
    { id: 'berl', name: '베를렌제 SC', short: '베를렌제', region: '중부 유럽 명문', color: '#7a1f2a', accent: '#ffd9a8',
      line: '두 줄 블록과 역습의 본고장 — 강인한 조직력' },
    { id: 'monte', name: '몬테루나 FC', short: '몬테루나', region: '남미 명문', color: '#1f7a4a', accent: '#f2f0b8',
      line: '남미 최고의 아카데미 — 개인기와 창의성의 팀' },
    { id: 'sahara', name: '사하라 스타즈', short: '사하라', region: '아프리카 명문', color: '#b8761e', accent: '#fff0c0',
      line: '엄청난 체력과 스피드 — 90분을 달리는 팀' },
    { id: 'orient', name: '오리엔트 시티', short: '오리엔트', region: '아시아 명문', color: '#2b3f6e', accent: '#f0d68a',
      line: '아시아 최강 클럽 — 조직적인 점유 축구' }
  ];
  DS.STORY_CLUBS = STORY_CLUBS;
  DS.storyClubOf = function (id) {
    for (var i = 0; i < STORY_CLUBS.length; i++) { if (STORY_CLUBS[i].id === id) { return STORY_CLUBS[i]; } }
    return STORY_CLUBS[0];
  };
  DS.NAT_TEAM = { name: '청룡 대표팀', short: '청룡', line: '가상 국가대표팀 — 세계 무대 A매치 소집', color: '#1f3f8a', accent: '#e8c96a' };
  DS.storyClubByIdx = function (i) { return STORY_CLUBS[Math.abs(i) % STORY_CLUBS.length]; };

  /* ── ③ 명예의 전당 올스타 11 — 빈 포지션을 채우는 가상 역대 레전드 ──
     유저 구단의 은퇴 레전드가 11명이 안 될 때만 등장한다. 전부 지어낸 이름. */
  var HOF_LEGENDS = [
    { name: '발터 크로네', pos: 'GK', ovr: 87, tag: '역대 최고의 골키퍼' },
    { name: '테오 반 데르멜', pos: 'CB', ovr: 86, tag: '철벽 수비의 상징' },
    { name: '니코 아르벨', pos: 'CB', ovr: 85, tag: '한 번도 지지 않는 수비수' },
    { name: '루카 펠트리', pos: 'LB', ovr: 84, tag: '왼쪽을 지배한 풀백' },
    { name: '에밀 사보', pos: 'RB', ovr: 84, tag: '폭발적인 오버래핑' },
    { name: '마르코 코르넬', pos: 'DM', ovr: 87, tag: '경기장의 지휘자' },
    { name: '사샤 리바스', pos: 'CM', ovr: 88, tag: '역대 최다 도움' },
    { name: '토비아스 헨케', pos: 'AM', ovr: 88, tag: '마법 같은 왼발' },
    { name: '조르디 팔마', pos: 'CM', ovr: 85, tag: '끝까지 뛰는 엔진' },
    { name: '디에고 살바', pos: 'ST', ovr: 90, tag: '역대 최다 득점' },
    { name: '유리 오르만', pos: 'ST', ovr: 89, tag: '헤더의 제왕' },
    { name: '카이 루벨', pos: 'LWF', ovr: 87, tag: '상대를 베어내는 윙어' },
    { name: '핀 할렌', pos: 'RWF', ovr: 86, tag: '한 번의 스피드로 끝낸다' },
    { name: '안드레 모렐', pos: 'CF', ovr: 86, tag: '골문 앞의 사냥꾼' }
  ];
  DS.HOF_LEGENDS = HOF_LEGENDS;

  /* 포지션 그룹 — 올스타 11 빈자리 보충에서 '비슷한 자리'를 찾을 때 쓴다 */
  DS.slotFit = function (want, have) {
    if (want === have) { return 3; }
    var gw = POS[want] ? POS[want].group : 'MF';
    var gh = POS[have] ? POS[have].group : 'MF';
    if (want === 'GK' || have === 'GK') { return 0; }
    var side = { LB: 'L', LWB: 'L', LWF: 'L', RB: 'R', RWB: 'R', RWF: 'R' };
    if (gw !== gh) { return 1; }
    if (side[want] && side[want] === side[have]) { return 2; }
    return 2;
  };

  DS.Art = Art;

})(window);
