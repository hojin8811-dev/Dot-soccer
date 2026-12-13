/*! 꼬마일레븐 FC v113 — 하프타임 팀 토크 · 주간 디비전(로컬 전용).
     호진님 지시(2026-12-08): 경쟁작 《언더독일레븐》의 하프타임 팀 토크·주간 리그 사다리를 우리 강점(경기 중 개입)에 붙인다.
       A. 하프타임 팀 토크 — 전반 종료에 시트 1회 · 선택지 3 · 경기당 1회 · 스킵 가능
       B. 주간 디비전 — 매주 월요일 00:00(기기 로컬) 리셋 · 리그 경기만 승점 · 티어 4단 · 주간 미션 3종 · 주간 정산 1회
     ⚠ 서버 없음. 모든 상태는 세이브의 S.wkdiv 하나에만 담는다(S.division 은 1·2부 리그 번호라 쓰지 않는다).
     ⚠ 리그·국대·이적·상점 로직은 건드리지 않는다. 이 파일은 '표 + 계산'만 담고, 화면은 game.js, 경기 적용은 match.js.
     로드 순서: data.js → i18n.js → … → v112.js → v113.js → match.js → game.js */
(function (global) {
  'use strict';

  var DS = global.DS || (global.DS = {});
  var V = DS.V113 = {};
  V.version = 'v113';

  function num(v, d) { return (typeof v === 'number' && isFinite(v)) ? v : d; }
  function pad2(n) { return (n < 10 ? '0' : '') + n; }

  /* ═══════════════════════════════════════════════════════════════
     A. 하프타임 팀 토크 — 선택지 6개 + 효과(후반 시작에 적용)
     v172 ④ — 호진 님: "전반 끝나고 토크 3가지뿐 없는데 더 다양하게 6가지정도".
     효과는 모두 '기존 보정치에 곱·합으로 얹는' 방식이라 MOMENTUM 카드·터치라인 지시·
     성향 시너지와 충돌하지 않는다(엔진의 talk 훅 한 곳에서만 더해진다).
       fire   : 사기·슈팅 의지 ↑, 후반 초반 체력 소모 소폭↑  → 슛 ×1.06 · 압박 +4 · 소모 ×1.03 · 45~60′
       lock   : 수비 조직·길목 차단 ↑, 템포 차분            → 차단 ×1.22 · 압박 −5 · 슛 ×0.94 · 45~75′
       pace   : 우리 페이스 유지 — 실수 감소·사기 +2         → 패스 오차 ×0.95 · 45~60′
       wing   : 측면·역습 — 크로스·침투 패스 빈도 ↑         → 크로스 시도 ×1.50 · 슛 ×1.02 · 45~90′
       save   : 체력 아끼며 — 후반 소모 감소·실수 억제       → 소모 ×0.88 · 압박 −3 · 45~90′
       clutch : 집중력 끝까지 — 골 결정력·세컨볼 경합 ↑     → 마무리 +3%p · 슛 ×1.03 · 45~90′
     수치는 호진님 지시 범위 안에서만 잡았다(기존 calm 0.80 같은 큰 값은 쓰지 않는다). */
  V.TALK = [
    { k: 'fire', icon: '🔥', name: '정신 차려! 아직 안 끝났어',
      fx: '팀 사기 +6 · 슛 의지 ↑ · 후반 15분 · 체력 소모 +3%',
      eng: { from: 45, to: 60, errK: 0.98, shotK: 1.06, press: 4, drainK: 1.03 } },
    { k: 'lock', icon: '🛡️', name: '차분히 잠그자',
      fx: '길목 차단 +22% · 압박 −5 · 슛 자제 · 후반 30분',
      eng: { from: 45, to: 75, errK: 0.97, shotK: 0.94, press: -5, drainK: 0.98, defK: 1.22 } },
    { k: 'pace', icon: '⚖️', name: '우리 페이스 그대로 가자',
      fx: '패스 정확도 ↑ · 균형 유지 · 후반 15분',
      eng: { from: 45, to: 60, errK: 0.95, shotK: 1.01, press: 0, drainK: 1.00 } },
    { k: 'wing', icon: '⚡', name: '측면으로 벌려 역습!',
      fx: '크로스 시도 +50% · 슛 시도 ↑ · 후반 전체',
      eng: { from: 45, to: 90, errK: 1.00, shotK: 1.02, press: 2, drainK: 1.00, wingK: 1.50 } },
    { k: 'save', icon: '🌿', name: '체력 아껴가며 가자',
      fx: '체력 소모 −12% · 실수 억제 · 후반 전체',
      eng: { from: 45, to: 90, errK: 0.99, shotK: 0.98, press: -3, drainK: 0.88 } },
    { k: 'clutch', icon: '🎯', name: '집중력 끝까지',
      fx: '마무리 정확도 +3%p · 슛 +3% · 후반 전체',
      eng: { from: 45, to: 90, errK: 1.00, shotK: 1.03, press: 0, drainK: 1.00, finAdd: 0.03 } }
  ];
  /* v172 ④ — 3종(fire·pace·push) → 6종. 옛 키 판정은 표가 대신한다. */
  V.TALK_KEYS = { fire: 1, lock: 1, pace: 1, wing: 1, save: 1, clutch: 1 };
  V.talkOf = function (k) {
    for (var i = 0; i < V.TALK.length; i++) { if (V.TALK[i].k === k) { return V.TALK[i]; } }
    return null;
  };
  V.talkFx = function (k) { var t = V.talkOf(k); return t ? t.fx : ''; };
  V.talkName = function (k) { var t = V.talkOf(k); return t ? t.name : ''; };

  /* ═══════════════════════════════════════════════════════════════
     B. 주간 디비전 — 주 경계(월요일 00:00 기기 로컬) · 승점 · 티어 · 미션 · 정산
     ═══════════════════════════════════════════════════════════════ */
  var DAY = 86400000;
  V.DAY = DAY;
  V.WIN_PTS = 3;
  V.DRAW_PTS = 1;

  /* 티어 — 주간 승점 기준. 정산 보상은 '지난주 최종 티어'로만 준다(브론즈 0). */
  V.TIERS = [
    { k: 'bronze', name: '브론즈', min: 0, max: 14, settle: 0, icon: '🥉' },
    { k: 'silver', name: '실버', min: 15, max: 34, settle: 200, icon: '🥈' },
    { k: 'gold', name: '골드', min: 35, max: 59, settle: 500, icon: '🥇' },
    { k: 'champ', name: '챔피언스', min: 60, max: null, settle: 1000, icon: '🏆' }
  ];
  V.tierOf = function (pts) {
    var p = Math.max(0, Math.round(num(pts, 0))), i;
    for (i = V.TIERS.length - 1; i >= 0; i--) { if (p >= V.TIERS[i].min) { return V.TIERS[i]; } }
    return V.TIERS[0];
  };
  V.tierByKey = function (k) {
    for (var i = 0; i < V.TIERS.length; i++) { if (V.TIERS[i].k === k) { return V.TIERS[i]; } }
    return V.TIERS[0];
  };
  V.nextTier = function (pts) {
    var t = V.tierOf(pts), i;
    for (i = 0; i < V.TIERS.length; i++) { if (V.TIERS[i].k === t.k) { return V.TIERS[i + 1] || null; } }
    return null;
  };

  /* 주간 미션 3종 — 각 1회 수령, 주간 리셋. 보상은 기존 재화(금화)·기존 재료(훈련 교본)만 쓴다.
     상점 가격표(컨디션 드링크 600 · 구단주 팩 3,000 등)와 비교해 과하지 않은 소량. */
  V.MISSIONS = [
    { k: 'w3', name: '리그 3승', goal: 3, stat: 'w', money: 500, icon: '🏅', desc: '리그에서 3승' },
    { k: 'g5', name: '리그 5골', goal: 5, stat: 'gf', money: 300, icon: '⚽', desc: '리그에서 5골' },
    { k: 'cs1', name: '리그 무실점 1경기', goal: 1, stat: 'cs', money: 0, book: 1, icon: '🧱', desc: '리그에서 무실점 1경기' }
  ];
  V.missionOf = function (k) {
    for (var i = 0; i < V.MISSIONS.length; i++) { if (V.MISSIONS[i].k === k) { return V.MISSIONS[i]; } }
    return null;
  };
  /* 보상 표기 — 기존 코드의 이름(금화·훈련 교본)을 그대로 쓴다 */
  V.rewardText = function (m) {
    if (!m) { return ''; }
    var out = [];
    var labOn = !(DS.FEATURES && DS.FEATURES.tacticsLab === false);   /* v140 — 감춘 재료는 표기·지급 모두 뺀다 */
    if (m.money) { out.push('금화 ' + m.money); }
    if (m.book && labOn) { out.push('훈련 교본 ' + m.book); }
    return out.join(' · ');
  };

  /* 이번 주 월요일 00:00(기기 로컬 시간) 타임스탬프 */
  V.weekStart = function (now) {
    var d = new Date(num(now, Date.now()));
    d.setHours(0, 0, 0, 0);
    var dow = d.getDay();                 /* 0=일 … 6=토 */
    var back = (dow + 6) % 7;             /* 월요일부터 며칠 지났는지 */
    d.setDate(d.getDate() - back);
    return d.getTime();
  };
  V.nextStart = function (start) { return num(start, V.weekStart(Date.now())) + 7 * DAY; };
  V.remainMs = function (now, start) {
    var n = num(now, Date.now());
    return Math.max(0, V.nextStart(num(start, V.weekStart(n))) - n);
  };
  /* 남은 시간 — {d, h, m, text} (하루 미만이면 'n시간', 1분 미만이면 '곧') */
  V.remainOf = function (ms) {
    var t = Math.max(0, num(ms, 0));
    var d = Math.floor(t / DAY), h = Math.floor((t % DAY) / 3600000), m = Math.floor((t % 3600000) / 60000);
    return { d: d, h: h, m: m, text: V.remainText(d, h, m) };
  };
  V.remainText = function (d, h, m) {
    if (d > 0) { return d + '일 ' + h + '시간'; }
    if (h > 0) { return h + '시간 ' + m + '분'; }
    return m + '분';
  };

  V.default = function (now) {
    return {
      start: V.weekStart(now),   /* 이번 주 월요일 00:00 */
      pts: 0, w: 0, d: 0, l: 0, gf: 0, ga: 0, cs: 0,
      claim: {},                 /* { w3:true, g5:true, cs1:true } */
      hist: [],                  /* 지난주 요약(최근 4주) */
      settle: null,              /* 아직 안 본 정산 시트 1건 */
      weeks: 1
    };
  };

  /* 세이브 보정 — 기존 세이브에 없으면 기본값. saveFormat 은 건드리지 않는다. */
  V.ensure = function (S, now) {
    if (!S) { return null; }
    var n = num(now, Date.now());
    if (!S.wkdiv || typeof S.wkdiv !== 'object') { S.wkdiv = V.default(n); }
    var x = S.wkdiv;
    if (typeof x.start !== 'number' || !isFinite(x.start) || x.start <= 0) { x.start = V.weekStart(n); }
    /* 옛 값이 월요일 00:00 이 아니면(수동 조작·시계 변경) 이번 주 월요일로 맞춘다 */
    if (V.weekStart(x.start) !== x.start) { x.start = V.weekStart(n); }
    ['pts', 'w', 'd', 'l', 'gf', 'ga', 'cs', 'weeks'].forEach(function (k) {
      if (typeof x[k] !== 'number' || !isFinite(x[k]) || x[k] < 0) { x[k] = 0; }
    });
    if (!x.claim || typeof x.claim !== 'object') { x.claim = {}; }
    if (!Array.isArray(x.hist)) { x.hist = []; }
    if (x.settle && typeof x.settle !== 'object') { x.settle = null; }
    V.rollover(S, n);
    return x;
  };

  /* 주가 넘어갔으면 정산 → 새 주. (한 번에 여러 주가 지나도 요약은 1장) */
  V.rollover = function (S, now) {
    if (!S || !S.wkdiv) { return null; }
    var n = num(now, Date.now()), out = null, guard = 0;
    var x = S.wkdiv;
    while (n >= V.nextStart(x.start) && guard < 60) {
      guard += 1;
      out = V.settleWeek(S, n);
    }
    return out;
  };

  /* 지난주 정산 — 요약을 만들고 티어 보상을 실제로 지급한다 */
  V.settleWeek = function (S, now) {
    var x = S.wkdiv;
    if (!x) { return null; }
    var tier = V.tierOf(x.pts);
    var claimed = 0, gold = 0, books = 0, i, m;
    for (i = 0; i < V.MISSIONS.length; i++) {
      m = V.MISSIONS[i];
      if (x.claim && x.claim[m.k]) {
        claimed += 1;
        gold += num(m.money, 0);
        books += num(m.book, 0);
      }
    }
    var sum = {
      start: x.start, end: V.nextStart(x.start),
      pts: x.pts, w: x.w, d: x.d, l: x.l, gf: x.gf, ga: x.ga, cs: x.cs,
      tier: tier.k, tierName: tier.name, tierGold: num(tier.settle, 0),
      claims: claimed, claimGold: gold, claimBook: books,
      totalGold: gold + num(tier.settle, 0),
      seen: false,
      weeksSkipped: Math.max(1, Math.round((V.weekStart(now) - x.start) / (7 * DAY)))
    };
    /* 지난주 티어 정산금은 바로 지급(총액은 결과서·시트에 그대로 적는다) */
    if (tier.settle > 0) { DS.V113.addMoney(S, tier.settle); }
    if (!Array.isArray(x.hist)) { x.hist = []; }
    x.hist.push(sum);
    if (x.hist.length > 4) { x.hist.shift(); }
    x.settle = sum;
    x.start = V.weekStart(now);
    x.pts = 0; x.w = 0; x.d = 0; x.l = 0; x.gf = 0; x.ga = 0; x.cs = 0;
    x.claim = {};
    x.weeks = num(x.weeks, 1) + 1;
    return sum;
  };

  /* 금화 지급 — game.js 의 moneyAdd 와 같은 규칙(NaN·음수 방어)만 이 파일에서도 지킨다 */
  V.addMoney = function (S, v) {
    if (!S) { return 0; }
    var before = (typeof S.money === 'number' && isFinite(S.money)) ? S.money : 0;
    var add = num(v, 0);
    S.money = Math.max(0, Math.round(before + add));
    if (!isFinite(S.money)) { S.money = 0; }
    return S.money;
  };

  /* 리그 경기 1건 집계 — 승리 +3 · 무승부 +1 · 패배 0 (컵·국대·S매치·PvP 는 부르지 않는다) */
  V.onLeague = function (S, gf, ga, win, now) {
    var x = V.ensure(S, now);
    if (!x) { return null; }
    var g = Math.max(0, Math.round(num(gf, 0))), a = Math.max(0, Math.round(num(ga, 0)));
    var beforeTier = V.tierOf(x.pts);
    x.gf += g; x.ga += a;
    if (win) { x.w += 1; x.pts += V.WIN_PTS; }
    else if (g === a) { x.d += 1; x.pts += V.DRAW_PTS; }
    else { x.l += 1; }
    if (a === 0) { x.cs += 1; }
    var afterTier = V.tierOf(x.pts);
    return {
      pts: x.pts, tier: afterTier.k, tierName: afterTier.name,
      tierUp: afterTier.k !== beforeTier.k ? afterTier : null,
      progress: V.progress(S, now)
    };
  };

  /* 미션 진행도 — 화면·검증이 같은 값을 본다 */
  V.progress = function (S, now) {
    var x = V.ensure(S, now);
    if (!x) { return []; }
    return V.MISSIONS.map(function (m) {
      var cur = num(x[m.stat], 0);
      var done = cur >= m.goal;
      return {
        k: m.k, name: m.name, icon: m.icon, goal: m.goal,
        cur: Math.min(cur, m.goal), raw: cur, done: done,
        claimed: !!(x.claim && x.claim[m.k]),
        canClaim: done && !(x.claim && x.claim[m.k]),
        reward: V.rewardText(m), money: num(m.money, 0), book: num(m.book, 0)
      };
    });
  };

  /* 미션 수령 — 이미 받았거나 미달이면 null. 성공하면 {k, money, book} */
  V.claim = function (S, k, now) {
    var x = V.ensure(S, now);
    var m = V.missionOf(k);
    if (!x || !m) { return null; }
    if (x.claim && x.claim[m.k]) { return null; }
    if (num(x[m.stat], 0) < m.goal) { return null; }
    x.claim[m.k] = true;
    if (m.money) { V.addMoney(S, m.money); }
    return { k: m.k, name: m.name, money: num(m.money, 0), book: num(m.book, 0) };
  };

  /* 화면 한 줄 — 이번 주 승점·티어·남은 시간 */
  V.state = function (S, now) {
    var n = num(now, Date.now());
    var x = V.ensure(S, n);
    if (!x) { return null; }
    var tier = V.tierOf(x.pts), next = V.nextTier(x.pts);
    var rem = V.remainOf(V.remainMs(n, x.start));
    return {
      start: x.start, pts: x.pts, w: x.w, d: x.d, l: x.l, gf: x.gf, ga: x.ga, cs: x.cs,
      tier: tier.k, tierName: tier.name, tierIcon: tier.icon,
      tierMin: tier.min, tierMax: tier.max, nextTier: next ? next.name : '', nextAt: next ? next.min : null,
      settle: tier.settle,
      left: rem, leftText: rem.text,
      mission: V.progress(S, n),
      claimCount: (function () { var c = 0, i; for (i = 0; i < V.MISSIONS.length; i++) { if (x.claim && x.claim[V.MISSIONS[i].k]) { c += 1; } } return c; })(),
      settlePending: x.settle || null,
      hist: (x.hist || []).slice(-2)
    };
  };

  /* 정산 시트를 한 번 보여 준 뒤 표시 */
  V.takeSettle = function (S) {
    var x = S && S.wkdiv;
    if (!x || !x.settle || x.settle.seen) { return null; }
    x.settle.seen = true;
    return x.settle;
  };

  /* ═══════════════════════════════════════════════════════════════
     검수 훅 (하네스 전용 — 읽기만)
     ═══════════════════════════════════════════════════════════════ */
  V.qa = {
    talk: function () { return V.TALK.map(function (t) { return { k: t.k, name: t.name, fx: t.fx, eng: t.eng }; }); },
    tiers: function () { return V.TIERS.map(function (t) { return { k: t.k, name: t.name, min: t.min, max: t.max, settle: t.settle }; }); },
    missions: function () { return V.MISSIONS.map(function (m) { return { k: m.k, name: m.name, goal: m.goal, stat: m.stat, money: m.money, book: m.book }; }); },
    weekStart: function (ms) { return V.weekStart(ms); },
    remain: function (ms) { return V.remainOf(ms); },
    remaining: function (now, start) { return V.remainMs(now, start); },
    tierOf: function (p) { return V.tierOf(p).k; },
    state: function (S, now) { return V.state(S, now); },
    progress: function (S, now) { return V.progress(S, now); },
    onLeague: function (S, gf, ga, win, now) { return V.onLeague(S, gf, ga, win, now); },
    claim: function (S, k, now) { return V.claim(S, k, now); },
    rollover: function (S, now) { return V.rollover(S, now); },
    settleWeek: function (S, now) { return V.settleWeek(S, now); },
    ensure: function (S, now) { V.ensure(S, now); return JSON.parse(JSON.stringify(S.wkdiv)); },
    default: function (now) { return V.default(now); },
    /* 주 경계 시뮬레이션 — 2026-12-07(월) 00:00 ~ 2026-12-20(일) 23:59 사이 6개 시각 */
    weekCases: function () {
      var d = function (s) { return new Date(s).getTime(); };
      return [
        { at: '2026-12-07T00:00:00+09:00', start: '2026-12-07T00:00:00+09:00' },
        { at: '2026-12-07T00:00:01+09:00', start: '2026-12-07T00:00:00+09:00' },
        { at: '2026-12-10T13:40:00+09:00', start: '2026-12-07T00:00:00+09:00' },
        { at: '2026-12-13T23:59:59+09:00', start: '2026-12-07T00:00:00+09:00' },
        { at: '2026-12-14T00:00:00+09:00', start: '2026-12-14T00:00:00+09:00' },
        { at: '2026-12-20T23:59:59+09:00', start: '2026-12-14T00:00:00+09:00' }
      ].map(function (c) { return { at: d(c.at), start: d(c.start) }; });
    }
  };
})(typeof window !== 'undefined' ? window : this);
