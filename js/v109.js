/*! 꼬마일레븐 FC v109 — 7종 성향 통일(투지·창의·헌신·냉정·기교·화합·패기) · 팀컬러 시너지(2·4·6·8·10 / 감독 일치 ×1.5) ·
    7각 순환 상성 · 국가대표팀 개편(1부 우승 해금 · 1·2부 전 구단 직접 선발 · 국민 여론 · 한하늘 특파원 · 5경기 + PK).

    이 파일은 '데이터 + 순수 계산'만 담는다. 화면은 game.js, 경기 적용은 match.js 가 cfg.v109 를 읽는다.
    로드 순서: data.js → i18n.js → … → v108.js → v107.js → v109.js → match.js → game.js
    (v107.js 가 성향 3종을 DS.LOCKER 에 추가한 뒤에 이름·시너지를 통일한다) */
(function (global) {
  'use strict';

  var DS = global.DS || (global.DS = {});
  var V = DS.V109 = {};
  V.version = 'v109';

  function num(v, d) { return (typeof v === 'number' && isFinite(v)) ? v : d; }
  function clamp(v, a, b) { return Math.max(a, Math.min(b, v)); }
  function h32(s) {
    var h = 2166136261 >>> 0, i;
    s = String(s);
    for (i = 0; i < s.length; i++) { h ^= s.charCodeAt(i); h = Math.imul(h, 16777619) >>> 0; }
    return h >>> 0;
  }

  /* ═══════════════════════════════════════════════════════════════
     ① 7종 성향 — 이름 통일 · 7각 순환 상성 · 팀컬러 시너지
     ═══════════════════════════════════════════════════════════════ */
  var ORDER = ['fight', 'crea', 'dev', 'calm', 'tech', 'tune', 'bold'];
  /* 투지 → 냉정 → 패기 → 기교 → 헌신 → 화합 → 창의 → 투지 (앞이 뒤를 이긴다) */
  var CYCLE = ['fight', 'calm', 'bold', 'tech', 'dev', 'tune', 'crea'];
  var NAMES = { fight: '투지', crea: '창의', dev: '헌신', calm: '냉정', tech: '기교', tune: '화합', bold: '패기' };
  var ICONS = { fight: '🔥', crea: '✨', dev: '🛡', calm: '🧊', tech: '🎩', tune: '🤝', bold: '⚡' };
  var DESC = {
    fight: '지는 순간을 견디지 못한다. 추격·결승 골 확률과 압박이 오른다.',
    crea: '예측 불가한 발상. 스루패스·전환·크로스가 살아난다.',
    dev: '몸을 아끼지 않는다. 압박·태클·체력 유지가 오른다.',
    calm: '흔들리지 않는다. 패스 오차가 줄고 실점이 억제된다.',
    tech: '발밑이 좋다. 돌파·스루패스·감아차기가 오른다.',
    tune: '동료를 살린다. 스루패스와 패스 정확도가 오른다.',
    bold: '물러서지 않는다. 슛 시도·압박이 오르고 체력 소모가 는다.'
  };
  V.ORDER = ORDER; V.CYCLE = CYCLE; V.NAMES = NAMES; V.ICONS = ICONS; V.DESC = DESC;
  /* 같은 성향 인원 → 조직력 보너스 (3·5·7·9·11) · 감독 일치 ×1.5 (3·6·9·12·15) */
  V.STEP = { 0: 0, 3: 2, 5: 4, 7: 6, 9: 8, 11: 10 };
  V.stepOf = function (n) {
    n = Math.max(0, Math.round(num(n, 0)));
    if (n >= 11) { return 10; }
    if (n >= 9) { return 8; }
    if (n >= 7) { return 6; }
    if (n >= 5) { return 4; }
    if (n >= 3) { return 2; }
    return 0;
  };
  /* 다음 단계 — {need, value} (이미 11명이면 null) */
  V.nextStep = function (n) {
    n = Math.max(0, Math.round(num(n, 0)));
    var milestones = [3, 5, 7, 9, 11], i;
    for (i = 0; i < milestones.length; i++) {
      if (n < milestones[i]) { return { need: milestones[i], value: V.stepOf(milestones[i]), add: n - (i === 0 ? 0 : milestones[i - 1]) }; }
    }
    return null;
  };
  /* 감독 성향 일치 시 ×1.5 — 2→3 · 4→6 · 6→9 · 8→12 · 10→15 */
  V.valueOf = function (n, mgrMatch) {
    var b = V.stepOf(n);
    return mgrMatch ? Math.round(b * 1.5) : b;
  };
  V.nameOf = function (k) { return NAMES[k] || k || ''; };
  V.lockOf = function (k) {
    var L = (DS.LOCKER || []), i;
    for (i = 0; i < L.length; i++) { if (L[i].key === k) { return L[i]; } }
    return { key: k || 'fight', name: NAMES[k] || k || '', color: '#8a8f7a', desc: '' };
  };
  V.colorOfKey = function (k) { return V.lockOf(k).color; };
  V.iconOf = function (k) { return ICONS[k] || '•'; };

  /* DS.LOCKER 이름·설명 통일(키는 세이브 호환을 위해 그대로) */
  (function patchLocker() {
    var L = DS.LOCKER || [], i, k;
    for (i = 0; i < L.length; i++) {
      k = L[i].key;
      if (NAMES[k]) { L[i].name = NAMES[k]; L[i].desc = DESC[k] || L[i].desc; }
    }
  })();

  /* 생성 시 성향 뽑기 — 7개를 섞은 주머니에서 하나씩 꺼낸다(7명마다 정확히 1:1:1…).
     이적시장·유소년·창단 드래프트·AI 스쿼드가 모두 이 함수를 거쳐 ~14%씩 균등해진다. */
  var BAG = [];
  DS.pickLock = function () {
    if (!BAG.length) {
      var i, a = ORDER.slice();
      for (i = a.length - 1; i > 0; i--) {
        var j = Math.floor(Math.random() * (i + 1)), t = a[i]; a[i] = a[j]; a[j] = t;
      }
      BAG = a;
    }
    return BAG.pop();
  };
  V.pickLock = DS.pickLock;

  /* ═══════════════════════════════════════════════════════════════
     ①-a 감독 성향 — 7종 중 하나를 균등 배분(생성 시 고정)
     ═══════════════════════════════════════════════════════════════ */
  V.assignMgrLocks = function () {
    var list = DS.MANAGERS || [], cnt = {}, i, m, k, best, bestC, order = [];
    for (i = 0; i < ORDER.length; i++) { cnt[ORDER[i]] = 0; }
    for (i = 0; i < list.length; i++) { if (list[i] && list[i].lock && NAMES[list[i].lock]) { cnt[list[i].lock] += 1; } }
    for (i = 0; i < list.length; i++) {
      if (list[i] && !NAMES[list[i].lock]) { order.push(list[i]); }
    }
    /* id 해시 순서로 돌며 '가장 적게 쓴 성향'을 배정 → 7종이 ±1 로 균등 */
    order.sort(function (a, b) { return h32('v109mgr' + a.id) - h32('v109mgr' + b.id); });
    for (i = 0; i < order.length; i++) {
      m = order[i];
      best = ORDER[h32('v109t' + m.id) % 7]; bestC = cnt[best] + 100;
      for (k = 0; k < ORDER.length; k++) {
        if (cnt[ORDER[k]] < bestC) { best = ORDER[k]; bestC = cnt[ORDER[k]]; }
      }
      m.lock = best; cnt[best] += 1;
    }
  };
  V.assignMgrLocks();
  V.mgrLock = function (m) { return (m && NAMES[m.lock]) ? m.lock : ORDER[0]; };
  V.mgrLockName = function (m) { return V.nameOf(V.mgrLock(m)); };
  /* 감독 성향 분포 — 검수용 */
  V.mgrDist = function () {
    var list = DS.MANAGERS || [], c = {}, i;
    for (i = 0; i < ORDER.length; i++) { c[ORDER[i]] = 0; }
    for (i = 0; i < list.length; i++) { if (NAMES[list[i].lock]) { c[list[i].lock] += 1; } }
    return c;
  };

  /* ═══════════════════════════════════════════════════════════════
     ①-b 팀컬러 — 선발 11명의 주력 성향 · 보너스 · 다음 단계
     ═══════════════════════════════════════════════════════════════ */
  V.counts = function (players) {
    var c = {}, i, k;
    for (i = 0; i < ORDER.length; i++) { c[ORDER[i]] = 0; }
    for (i = 0; i < (players || []).length; i++) {
      k = players[i] && players[i].lock;
      if (NAMES[k]) { c[k] += 1; }
    }
    return c;
  };
  /* {key,name,color,count,bonus,value,mgrMatch,dist,next,total} — 주력 성향(최다, 동률은 순환 순서 우선) */
  V.teamColor = function (players, mgrLock) {
    var c = V.counts(players), i, k, best = '', bestN = 0, total = 0;
    for (i = 0; i < CYCLE.length; i++) {
      k = CYCLE[i];
      if ((c[k] || 0) > bestN) { best = k; bestN = c[k]; }
      total += c[k] || 0;
    }
    if (!best) { best = ''; }
    var match = !!(mgrLock && best && mgrLock === best);
    return {
      key: best, name: V.nameOf(best), color: best ? V.colorOfKey(best) : '#8a8f7a', icon: best ? V.iconOf(best) : '',
      count: bestN, total: total, dist: c, mgrMatch: match,
      bonus: V.stepOf(bestN), value: V.valueOf(bestN, match),
      next: V.nextStep(bestN)
    };
  };
  /* 팀컬러 한 줄 — 예: '투지 4/5 · 다음 단계(+6)까지 1명' */
  V.colorLine = function (tc) {
    if (!tc || !tc.key) { return '성향 3명부터 팀컬러 시너지가 붙습니다'; }
    var s = V.nameOf(tc.key) + ' ' + tc.count;
    if (tc.next) { s += '/' + tc.next.need; }
    if (tc.value) { s += ' · +' + tc.value + (tc.mgrMatch ? ' (감독 ×1.5)' : ''); }
    if (tc.next) { s += ' · 다음 +' + tc.next.value + '까지 ' + (tc.next.need - tc.count) + '명'; }
    return s;
  };
  /* 7각 순환 상성 — a 가 b 를 이기면 1, 반대면 -1, 무관 0 */
  V.beats = function (a, b) {
    var i = CYCLE.indexOf(a), j = CYCLE.indexOf(b);
    if (i < 0 || j < 0 || i === j) { return 0; }
    if ((i + 1) % 7 === j) { return 1; }
    if ((j + 1) % 7 === i) { return -1; }
    return 0;
  };
  /* 상성 문구 — {edge:1|-1|0, text} */
  V.matchupText = function (mine, theirs) {
    var e = V.beats(mine, theirs), a = V.nameOf(mine), b = V.nameOf(theirs);
    if (!mine || !theirs) { return { edge: 0, text: '성향 정보 없음' }; }
    if (e > 0) { return { edge: 1, text: a + ' ▶ ' + b + ' 상성 우위' }; }
    if (e < 0) { return { edge: -1, text: '상대 ' + b + ' 에게 상성 불리' }; }
    return { edge: 0, text: a + ' ↔ ' + b + ' 상성 무관' };
  };
  /* 경기 보정 — 상성 우위 쪽에 가상 OVR +K (약 +3~4% 조직력·결정력) */
  V.EDGE_OVR = 2.4;
  V.matchEdge = function (homeKey, awayKey) {
    var e = V.beats(homeKey, awayKey);
    return e;
  };

  /* DS.lockSynergy 대체 — 기존 UI(조직력·cfg.lockerSyn)가 그대로 새 수치를 읽는다.
     주력 성향 한 갈래만 센다(여러 성향 동시 발동으로 조직력이 부풀지 않게). */
  DS.lockSynergy = function (list, mgrLock) {
    var tc = V.teamColor(list || [], mgrLock || null);
    if (!tc.key || !tc.bonus) { return []; }
    return [{
      key: tc.key, name: tc.name, count: tc.count,
      tier: tc.count >= 7 ? 3 : (tc.count >= 5 ? 2 : 1),
      value: tc.bonus, valueMgr: tc.mgrMatch ? tc.value : 0, mgrMatch: tc.mgrMatch
    }];
  };

  /* ═══════════════════════════════════════════════════════════════
     ①-c 세이브 보정 — 옛 4종에 몰린 성향을 7종으로 재배분(1회)
     ═══════════════════════════════════════════════════════════════ */
  V.ensureState = function (st) {
    if (!st) { return null; }
    var s = st.v109;
    if (!s || typeof s !== 'object') { s = st.v109 = {}; }
    if (!s.nat || typeof s.nat !== 'object') { s.nat = {}; }
    var n = s.nat;
    if (typeof n.titles !== 'number') { n.titles = 0; }
    if (typeof n.firstSeason !== 'number') { n.firstSeason = 0; }
    if (typeof n.nextAt !== 'number') { n.nextAt = 0; }
    if (typeof n.offeredSeason !== 'number') { n.offeredSeason = 0; }
    if (typeof n.offerAt !== 'number') { n.offerAt = 0; }   /* 지금 열려 있는 오퍼의 시즌(수락 전) */
    if (typeof n.legacy !== 'number') { n.legacy = 0; }
    if (!n.scout || typeof n.scout !== 'object') { n.scout = {}; }
    if (typeof n.lockFix !== 'number') { n.lockFix = 0; }
    /* v107 세이브에서 이미 월드컵을 치렀다면 해금은 유지한다(이미 대표팀을 맡은 감독) */
    if (!n.legacy && n.titles === 0 && st.v107 && st.v107.wc && (st.v107.wc.runs || 0) > 0) {
      n.legacy = 1;
      n.nextAt = Math.max(num(st.v107.wc.offeredSeason, 0) + 4, num(st.season, 1) + 1);
    }
    return s;
  };
  /* 성향 재배분 — 7종 중 5종 이상 섞여 있으면 그대로 둔다(유저가 고른 조합일 수 있다).
     4종 이하에 몰려 있으면(옛 세이브) 큰 무리에서 덜어 빠진 성향을 채운다. */
  V.normalizeLocks = function (st) {
    var s = V.ensureState(st), n = s && s.nat;
    if (!n || n.lockFix) { return 0; }
    var all = [], i, k, cnt = {}, distinct = 0, pool, target, moved = 0, miss = [];
    for (i = 0; i < (st.squad || []).length; i++) { if (st.squad[i]) { all.push(st.squad[i]); } }
    if (st.youth && st.youth.intake) { for (i = 0; i < st.youth.intake.length; i++) { if (st.youth.intake[i]) { all.push(st.youth.intake[i]); } } }
    if (!all.length) { return 0; }
    for (i = 0; i < all.length; i++) {
      k = all[i].lock;
      if (NAMES[k]) { cnt[k] = (cnt[k] || 0) + 1; }
    }
    for (i = 0; i < ORDER.length; i++) { if (cnt[ORDER[i]]) { distinct += 1; } }
    if (distinct >= 5) { n.lockFix = 1; return 0; }
    n.lockFix = 1;
    target = Math.max(1, Math.round(all.length / 7));
    for (i = 0; i < ORDER.length; i++) { if (!cnt[ORDER[i]]) { miss.push(ORDER[i]); } }
    pool = all.slice().sort(function (a, b) {
      return (cnt[b.lock] || 0) - (cnt[a.lock] || 0) || (h32('v109l' + a.id) - h32('v109l' + b.id));
    });
    var pi = 0;
    for (i = 0; i < miss.length; i++) {
      while ((cnt[miss[i]] || 0) < target && pi < pool.length) {
        var p = pool[pi++];
        if (!NAMES[p.lock]) { continue; }
        if ((cnt[p.lock] || 0) <= target + 1) { continue; }
        cnt[p.lock] -= 1; p.lock = miss[i]; cnt[miss[i]] = (cnt[miss[i]] || 0) + 1; moved += 1;
      }
    }
    /* 확률적 잔여 균형 — 목표에 못 미친 성향은 가장 큰 무리에서 한 명씩 */
    for (i = 0; i < ORDER.length; i++) {
      k = ORDER[i];
      while ((cnt[k] || 0) < target) {
        var big = ORDER[0], j;
        for (j = 1; j < ORDER.length; j++) { if ((cnt[ORDER[j]] || 0) > (cnt[big] || 0)) { big = ORDER[j]; } }
        if ((cnt[big] || 0) <= target) { break; }
        var q = null;
        for (j = 0; j < all.length; j++) { if (all[j].lock === big) { q = all[j]; break; } }
        if (!q) { break; }
        cnt[big] -= 1; q.lock = k; cnt[k] = (cnt[k] || 0) + 1; moved += 1;
      }
    }
    if (moved) {
      if (!st.log) { st.log = []; }
      st.log.push('S' + num(st.season, 1) + ' 성향 7종 재배분 — ' + moved + '명 (투지·창의·헌신·냉정·기교·화합·패기)');
    }
    return moved;
  };

  /* ═══════════════════════════════════════════════════════════════
     ② 국가대표팀 — 1부 우승 해금 · 5경기(조별 3 + 4강 + 결승)
     ═══════════════════════════════════════════════════════════════ */
  V.WC = {
    stages: ['조별 1차', '조별 2차', '조별 3차', '4강', '결승'],
    groupGames: 3,
    needWins: 2,
    every: 4,
    reward: [
      { money: 5000, rep: 6, mp: 2, fans: 200, label: '조별리그 승리' },
      { money: 5000, rep: 6, mp: 2, fans: 200, label: '조별리그 승리' },
      { money: 6000, rep: 8, mp: 2, fans: 250, label: '조별리그 승리' },
      { money: 14000, rep: 18, mp: 4, fans: 700, label: '4강 승리' },
      { money: 32000, rep: 40, mp: 8, fans: 2000, label: '월드컵 우승' }
    ]
  };
  /* v107 코드가 rounds.length 를 읽는다 → 같은 5단계로 맞춘다 */
  if (DS.V107 && DS.V107.WC) { DS.V107.WC.rounds = V.WC.stages.slice(); DS.V107.WC.reward = V.WC.reward.slice(); }

  V.unlocked = function (st) {
    var n = V.ensureState(st) && V.ensureState(st).nat;
    if (!n) { return false; }
    return (n.titles > 0) || !!n.legacy;
  };
  /* 1부 우승 기록 — 시즌 결산 때 game.js 가 부른다. 첫 우승 시즌 '말'에 바로 첫 오퍼 */
  V.titleWon = function (st, season) {
    var s = V.ensureState(st), n = s && s.nat;
    if (!n) { return false; }
    n.titles = (n.titles || 0) + 1;
    if (!n.firstSeason) { n.firstSeason = season; }
    if (!n.nextAt || season < n.nextAt) { n.nextAt = season; }
    if (!st.log) { st.log = []; }
    st.log.push('S' + season + ' 1부 리그 우승 — 국가대표팀 감독 자격 획득(통산 ' + n.titles + '회)');
    return true;
  };
  /* 오퍼 창구 — dueSeason === nextAt 이면 오퍼 1회, 수락 여부와 무관하게 다음 창은 +4시즌 */
  V.offer = function (st, season) {
    var s = V.ensureState(st), n = s && s.nat;
    if (!n || !V.unlocked(st)) { return null; }
    /* 지난 시즌 오퍼를 수락하지 않았으면 이번 시즌에 닫는다(창구는 한 시즌) */
    if (n.offerAt && n.offerAt < season) { n.offerAt = 0; }
    if (!n.nextAt || season !== n.nextAt) { return null; }
    if (n.offeredSeason >= season) { return null; }
    n.offeredSeason = season;
    n.offerAt = season;
    n.nextAt = season + V.WC.every;
    if (!st.log) { st.log = []; }
    st.log.push('S' + season + ' 국가대표팀 감독 제안 도착 — S매치에서 수락');
    return { season: season };
  };
  V.nextWindow = function (st) {
    var s = V.ensureState(st), n = s && s.nat;
    if (!n) { return 0; }
    return n.nextAt || 0;
  };
  V.wcDue = function (st, season) {
    var s = V.ensureState(st), n = s && s.nat;
    if (!n || !V.unlocked(st)) { return false; }
    return !!n.offerAt && n.offerAt === season;
  };

  /* 조별 3경기 + 4강 + 결승 상대 — 시즌 시드로 고정 */
  V.wcOpponents = function (season) {
    var pool = [], i, t = (DS.V107 && DS.V107.WC) ? DS.V107.WC.teams : [];
    for (i = 0; i < t.length; i++) { pool.push(i); }
    /* 결정적 셔플 */
    var seed = h32('v109wc' + season);
    for (i = pool.length - 1; i > 0; i--) {
      seed = (Math.imul(seed, 1664525) + 1013904223) >>> 0;
      var j = seed % (i + 1), tmp = pool[i]; pool[i] = pool[j]; pool[j] = tmp;
    }
    return pool.slice(0, 5);
  };
  V.wcNew = function (st, season) {
    var s = V.ensureState(st), n = s && s.nat;
    if (!n || !st.v107 || !st.v107.wc) { return null; }
    var w = {
      season: season, round: 0, alive: true, started: true, results: [],
      wins: 0, opp: V.wcOpponents(season), opinion: null, event: null,
      squad: null, formation: st.formation || '4-4-2', selDone: false
    };
    st.v107.wc.offeredSeason = season;
    n.offerAt = 0;                     /* 오퍼는 수락으로 소비된다 */
    st.v107.wc.state = w;
    st.v107.wc.runs = (st.v107.wc.runs || 0) + 1;
    n.offeredSeason = season;
    return w;
  };
  V.wcTeamAt = function (w, round) {
    var t = (DS.V107 && DS.V107.WC) ? DS.V107.WC.teams : [];
    if (!w || !w.opp || !t.length) { return t[0] || null; }
    var i = w.opp[clamp(round, 0, w.opp.length - 1)];
    return t[i % t.length] || t[0];
  };
  V.wcNext = function (st) {
    var s = V.ensureState(st), w = s && st.v107 && st.v107.wc && st.v107.wc.state;
    if (!w || !w.started || !w.alive || w.round >= V.WC.stages.length) { return null; }
    return { round: w.round, stage: V.WC.stages[w.round], team: V.wcTeamAt(w, w.round), open: true };
  };

  /* 국민 여론 — 0~100 · 시작값은 명단 구성이 만든다 */
  V.opinionLabel = function (v) {
    v = num(v, 50);
    if (v >= 80) { return { name: '열광', color: '#c8f169' }; }
    if (v >= 65) { return { name: '기대', color: '#7fd7c4' }; }
    if (v >= 50) { return { name: '무난', color: '#d9c27a' }; }
    if (v >= 35) { return { name: '회의', color: '#e29a5c' }; }
    return { name: '분노', color: '#e2553f' };
  };
  /* 명단 → 시작 여론 · 헤드라인 (2부 유망주 · 단일 성향 몰빵 · 평균 OVR) */
  V.opinionStart = function (squad, mgrLock, st) {
    var xi = (squad || []).slice(0, 11), i, ovrSum = 0, n = 0, div2 = 0, mine = 0;
    for (i = 0; i < xi.length; i++) {
      if (!xi[i]) { continue; }
      ovrSum += DS.ratingOf(xi[i]); n += 1;
      if (xi[i].homeDiv === 2) { div2 += 1; }
      if (xi[i].homeTeam === 'me') { mine += 1; }
    }
    var avg = n ? ovrSum / n : 0;
    var tc = V.teamColor(xi, mgrLock);
    var score = 56, tags = [];
    if (div2 >= 5) { score -= 12; tags.push('2부 유망주 ' + div2 + '명'); }
    if (tc.count >= 8) { score -= 12; tags.push(V.nameOf(tc.key) + ' ' + tc.count + '명 몰빵'); }
    if (avg >= 78) { score += 8; }
    else if (avg < 70) { score -= 6; }
    if (mine >= 4) { score -= 4; tags.push('내 선수 ' + mine + '명'); }   /* 인맥 논란 */
    score = clamp(score, 12, 88);
    var head;
    if (tc.count >= 8) { head = '“전원 ' + V.nameOf(tc.key) + '? 극단적 몰빵이네”'; }
    else if (div2 >= 5) { head = '“2부 유망주 ' + div2 + '명? 인맥 축구냐?”'; }
    else if (avg < 70) { head = '“이 멤버로 되겠어?” — 여론 회의적'; }
    else if (avg >= 78) { head = '“이 정도면 우승 노린다” — 기대감'; }
    else { head = '“무난한 명단” — 일단 지켜보는 분위기'; }
    return { score: score, head: head, tags: tags, log: [], avg: Math.round(avg * 10) / 10, div2: div2, mine: mine, tcCount: tc.count, tcKey: tc.key };
  };
  V.opinionAdd = function (w, delta, why) {
    if (!w) { return null; }
    if (!w.opinion || typeof w.opinion.score !== 'number') { w.opinion = { score: 50, head: '', log: [] }; }
    w.opinion.score = clamp(Math.round(w.opinion.score + delta), 0, 100);
    if (!w.opinion.log) { w.opinion.log = []; }
    w.opinion.log.unshift('S' + (w.season || 0) + ' ' + (why || '') + ' (' + (delta > 0 ? '+' : '') + delta + ')');
    if (w.opinion.log.length > 12) { w.opinion.log.pop(); }
    return w.opinion;
  };
  /* 경기 뒤 여론·특파원 속보 — {delta, toast, head} */
  V.opinionAfter = function (w, res, tc) {
    var before = (w.opinion && w.opinion.score) || 50;
    var d = 0, head = '', toast = '';
    if (res.champion) { d = 26; head = '🏆 “감독님, 이건 역사입니다!” — 국민 여론 폭발'; }
    else if (res.eliminated) { d = -14; head = '“결국 이 정도인가…” — 여론 냉각'; }
    else if (res.win) {
      d = 11 + Math.min(4, (res.gf || 0));
      if (before < 50 && tc && tc.count >= 7) { head = '“팀컬러 미쳤다” — 비판이 찬사로 뒤집혔다'; }
      else if (before < 50) { head = '“감독님 안목 미쳤다” — 여론 반전'; }
      else if (tc && tc.count >= 7) { head = '“팀컬러 미쳤다” — 국민 여론 상승'; }
      else { head = '“좋아, 이 흐름이야” — 여론 상승'; }
    } else { d = -9; head = '“이게 뭐야…” — 여론 하락'; }
    V.opinionAdd(w, d, res.stage + ' ' + (res.win ? '승' : '패'));
    if (head) { w.opinion.head = head; }
    toast = '📰 [한하늘 특파원] ' + head;
    return { delta: d, toast: toast, head: head };
  };

  /* 대회 직전 돌발 변수 — 2~3택 1회 */
  V.EVENTS = [
    { k: 'injury', name: '에이스 부상', desc: '소집 첫날 주포가 발목을 접질렸습니다. 한하늘 특파원이 이미 속보를 냈습니다.',
      opts: [
        { k: 'replace', name: '신예로 교체 발탁', desc: '여론 +3 · 팀컬러 +1단계(새 조합)', opinion: 3, value: 2 },
        { k: 'force', name: '무리해서 강행', desc: '여론 −6 · 조직력 +2', opinion: -6, value: 2, fatigue: 6 },
        { k: 'utility', name: '성향 맞는 자원 투입', desc: '여론 +1 · 조직력 +1', opinion: 1, value: 1 }
      ] },
    { k: 'media', name: '특파원 논란', desc: '“감독이 2부 출신만 불렀다”는 기사가 나갔습니다. 어떻게 받아칠까요?',
      opts: [
        { k: 'open', name: '명단 공개로 정면 돌파', desc: '여론 +2 · 조직력 +1', opinion: 2, value: 1 },
        { k: 'ignore', name: '무대응', desc: '여론 −3 · 조직력 +2', opinion: -3, value: 2 }
      ] },
    { k: 'heat', name: '폭염 특보', desc: '대회 첫 경기 체감 35도. 컨디션 관리가 승부를 가릅니다.',
      opts: [
        { k: 'rotate', name: '로테이션 강행', desc: '여론 +1 · 조직력 +1 (컨디션 회복)', opinion: 1, value: 1, stamina: 6 },
        { k: 'push', name: '주전으로 밀어붙이기', desc: '여론 −2 · 조직력 +2', opinion: -2, value: 2 }
      ] }
  ];
  V.eventFor = function (season) { return V.EVENTS[h32('v109ev' + season) % V.EVENTS.length]; };
  V.applyEvent = function (w, opt) {
    if (!w || !opt) { return null; }
    w.event = { key: (w._evKey || ''), opt: opt.k, name: opt.name, desc: opt.desc };
    if (w.opinion && typeof w.opinion.score === 'number') { V.opinionAdd(w, opt.opinion || 0, '대회 전 변수 · ' + opt.name); }
    w.mod = w.mod || { value: 0, stamina: 0 };
    w.mod.value += opt.value || 0;
    w.mod.stamina += opt.stamina || 0;
    return w.event;
  };

  /* 5경기 정산 — gf/ga · PK(무승부) → {stage,win,champion,eliminated,reward,advance,opinion} */
  V.wcApply = function (st, gf, ga, pkSo) {
    var s = V.ensureState(st), w = s && st.v107 && st.v107.wc && st.v107.wc.state;
    if (!w || !w.alive || w.started !== true) { return null; }
    var drew = gf === ga, win = gf > ga, pk = null;
    if (drew) { pk = pkSo ? [pkSo.ours, pkSo.theirs] : null; win = pk ? pk[0] > pk[1] : false; }
    var round = clamp(w.round, 0, V.WC.stages.length - 1), stage = V.WC.stages[round];
    var res = { round: round, stage: stage, win: !!win, gf: gf, ga: ga, pk: drew ? pk : null,
      champion: false, eliminated: false, reward: null, advance: false, opinion: null, toast: '' };
    w.results.push({ stage: stage, gf: gf, ga: ga, win: !!win, pk: drew ? pk : null });
    var tc = (w.squad && w.squad.length) ? V.teamColor(w.squad.slice(0, 11), (DS.managerOf ? V.mgrLock(DS.managerOf(st.manager)) : null)) : null;
    if (round < V.WC.groupGames) {
      if (win) { w.wins += 1; res.reward = V.WC.reward[round]; }
      w.round = round + 1;
      if (w.round >= V.WC.groupGames) {
        if (w.wins >= V.WC.needWins) { res.advance = true; }
        else { w.alive = false; res.eliminated = true; }
      }
    } else if (!win) {
      w.alive = false; res.eliminated = true;
    } else {
      res.reward = V.WC.reward[round] || null;
      w.round = round + 1;
      if (w.round >= V.WC.stages.length) {
        w.alive = false; res.champion = true; w.champion = true;
        if (st.v107.wc) { st.v107.wc.trophies = (st.v107.wc.trophies || 0) + 1; }
      } else { res.advance = true; }
    }
    res.opinion = V.opinionAfter(w, res, tc);
    res.toast = res.opinion.toast;
    if (res.champion) { res.toast = '🏆 국가대표팀 월드컵 우승! ' + res.toast; }
    else if (res.eliminated) { res.toast = '🌍 월드컵 ' + stage + ' 탈락 — ' + res.toast; }
    else if (res.win) { res.toast = '🌍 ' + stage + ' 승리 — ' + res.toast; }
    if (res.eliminated || res.champion) { V.natAfter(st); }
    return res;
  };

  /* 대회 종료 — 내 선수 성장·칭호, 라이벌 에이스 스카우트 할인권 */
  V.natAfter = function (st) {
    var s = V.ensureState(st), w = s && st.v107 && st.v107.wc && st.v107.wc.state;
    if (!w || w.settled) { return null; }
    var out = { mine: [], rival: [], season: w.season };
    var i, p, q, inSquad = w.squad || [];
    for (i = 0; i < inSquad.length; i++) {
      q = inSquad[i];
      if (!q) { continue; }
      /* 내 구단 선수 — 몸값·OVR 소폭 상승 + 국가대표 칭호 + 피로 */
      if (q.homeTeam === 'me') {
        p = null;
        for (var j = 0; j < st.squad.length; j++) { if (st.squad[j].id === q.id) { p = st.squad[j]; break; } }
        if (p) {
          p.natCap = (p.natCap || 0) + 1;
          p.natTitle = '국가대표';
          p.exp = (p.exp || 0) + 900;
          var g = 0;
          while (p.exp >= DS.expToNext(p.level || 0) && !DS.atPotCap(p) && g++ < 3) {
            p.exp -= DS.expToNext(p.level || 0);
            p.level = (p.level || 0) + 1;
            if (DS.levelBonusApply) { DS.levelBonusApply(p, p.level); }
          }
          if (DS.statSheet) { p.stats = DS.statSheet(p); }
          DS.fitPot(p, Math.min(99, DS.potOf(p) + 1));
          p.cond = clamp((p.cond || 100) - 9, 12, 100);
          out.mine.push(p.name);
        }
      } else if (q.homeTeam && q.homeTeam !== 'me') {
        s.nat.scout[q.homeTeam] = num(w.season, 1) + 2;
        out.rival.push({ tid: q.homeTeam, name: q.name });
      }
    }
    /* 변수 '로테이션' 선택은 내 선수 컨디션 회복 */
    if (w.event && w.mod && w.mod.stamina) {
      for (i = 0; i < st.squad.length; i++) {
        if (inSquad.some(function (x) { return x && x.homeTeam === 'me' && x.id === st.squad[i].id; })) {
          st.squad[i].cond = clamp((st.squad[i].cond || 100) + w.mod.stamina, 12, 100);
        }
      }
    }
    w.settled = true;
    if (!st.log) { st.log = []; }
    st.log.push('S' + w.season + ' 국가대표팀 대회 종료 — 내 선수 ' + out.mine.length + '명 성장·칭호, 라이벌 ' + out.rival.length + '명 인연');
    return out;
  };
  /* 스카우트 할인 — 그 구단 에이스와 국대에서 뛰었다면 이적료 −20% */
  V.scoutK = function (st, fromNameOrId) {
    var s = V.ensureState(st), n = s && s.nat;
    if (!n || !fromNameOrId) { return 0; }
    var until = n.scout[fromNameOrId];
    if (!until || num(st.season, 1) > until) { return 0; }
    return 0.20;
  };

  /* ═══════════════════════════════════════════════════════════════
     ③ 1·2부 전 구단 선발 풀 — 추천 명단 자동 채우기
     ═══════════════════════════════════════════════════════════════ */
  var POOL = { key: '', list: [] };
  function pickPositions(seed) {
    /* 구단마다 GK 1 · 수비 1 · 중원 2 · 공격 1 (5명) */
    return ['GK', 'CB', 'CM', 'AM', 'ST'];
  }
  V.mkNatPlayer = function (pos, str, tid, div) {
    var p = DS.makePlayer({ pos: pos, rarity: 'eun' });
    var want = clamp(num(str, 66) + 2, 48, 92);
    var base = Math.max(30, DS.ratingOf(p));
    var k = want / base;
    p.s = clamp(Math.round(p.s * k), 1, 10);
    p.t = clamp(Math.round(p.t * k), 1, 10);
    p.p = clamp(Math.round(p.p * k), 1, 10);
    p.level = 0;
    DS.fitPot(p, Math.max(DS.ratingOf(p), Math.round(want) + 3));
    p.stats = DS.statSheet(p);
    p.role = DS.pickRoleFor(p) || p.role;
    p.homeTeam = tid; p.homeDiv = div;
    p.age = 19 + (h32('a' + p.id) % 12);
    p.natPin = tid + '|' + pos;
    return p;
  };
  /* 내 구단 + 1·2부 39개 구단 대표 5명씩 */
  V.natPool = function (st) {
    var key = (st.country || 'KR') + '|' + num(st.season, 1) + '|' + (DS.TEAMS ? DS.TEAMS.length : 0);
    if (POOL.key === key) { return POOL.list; }
    var list = [], i, j, t, ps, p;
    for (i = 0; i < (st.squad || []).length; i++) {
      p = st.squad[i];
      if (!p) { continue; }
      var mine = {}; for (var k in p) { if (p.hasOwnProperty(k)) { mine[k] = p[k]; } }
      mine.homeTeam = 'me'; mine.homeDiv = st.division || 1; mine.mine = true;
      list.push(mine);
    }
    if (DS.TEAMS) {
      for (i = 0; i < DS.TEAMS.length; i++) {
        t = DS.TEAMS[i];
        ps = pickPositions(i);
        for (j = 0; j < ps.length; j++) {
          p = V.mkNatPlayer(ps[j], (t.strength || 65) + (j === 4 ? 2 : 0), t.id, t.division || 1);
          p.homeName = t.short || t.name;
          list.push(p);
        }
      }
    }
    POOL.key = key; POOL.list = list;
    return list;
  };
  V.clearPool = function () { POOL.key = ''; POOL.list = []; };
  V.poolTeamName = function (st, tid) {
    if (tid === 'me') { return (st.club && st.club.name) || '내 구단'; }
    var i;
    for (i = 0; i < (DS.TEAMS || []).length; i++) { if (DS.TEAMS[i].id === tid) { return DS.TEAMS[i].short || DS.TEAMS[i].name; } }
    return '';
  };
  /* 추천 명단 — 포메이션 슬롯별 최고 OVR, 그 뒤 7명(백업 GK 포함) */
  V.autoNat = function (st, pool, formation) {
    var f = DS.FORMATIONS[formation] || DS.FORMATIONS['4-4-2'], slots = f.slots || [], out = [], used = {}, i, j, best, bestO;
    function take(pred) {
      var b = null, bo = -1;
      for (var q = 0; q < pool.length; q++) {
        var c = pool[q];
        if (!c || used[c.id]) { continue; }
        if (pred && !pred(c)) { continue; }
        var o = DS.ratingOf(c) + (c.mine ? 2 : 0);
        if (o > bo) { bo = o; b = c; }
      }
      return b;
    }
    for (i = 0; i < slots.length; i++) {
      var pos = slots[i].pos;
      best = take(function (c) { return c.pos === pos; });
      if (!best) { best = take(function (c) { return DS.posGroup && DS.posGroup(c.pos) === DS.posGroup(pos); }); }
      if (!best) { best = take(function (c) { return c.pos !== 'GK'; }); }
      if (!best) { best = take(null); }
      if (best) { used[best.id] = 1; out.push(best); }
    }
    /* 벤치 7명 — GK 백업 1 우선 */
    var gkTaken = false, ii;
    for (ii = 0; ii < out.length; ii++) { if (out[ii].pos === 'GK') { gkTaken = true; } }
    if (!gkTaken) { best = take(function (c) { return c.pos === 'GK'; }); if (best) { used[best.id] = 1; out.unshift(best); } }
    for (i = 0; i < 7; i++) {
      best = take(function (c) { return c.pos !== 'GK'; });
      if (!best) { best = take(null); }
      if (!best) { break; }
      used[best.id] = 1; out.push(best);
    }
    return out;
  };
  /* 명단 검증 — {ok, need, warn} */
  V.checkNat = function (squad) {
    var xi = (squad || []).slice(0, 11), i, gk = 0, out = [];
    for (i = 0; i < squad.length; i++) {
      var p = squad[i];
      if (!p) { out.push({ k: 'empty', text: '빈 자리 ' + (18 - squad.length) + '개 — 11명만 채워도 출전할 수 있습니다' }); break; }
    }
    for (i = 0; i < xi.length; i++) { if (xi[i] && xi[i].pos === 'GK') { gk += 1; } }
    if (squad.length < 11) { out.push({ k: 'need', text: '선발 11명이 필요합니다 (지금 ' + squad.length + '명)' }); }
    if (!gk) { out.push({ k: 'gk', text: '골키퍼가 없습니다 — GK 1명을 넣어 주세요' }); }
    return { ok: squad.length >= 11 && gk > 0, gk: gk, n: squad.length, warn: out };
  };

  /* 국가대표팀 홈 전력 — 선발 11 + 팀컬러 + 감독 일치 */
  V.natPower = function (squad, formation, mgrLock) {
    var f = DS.FORMATIONS[formation] || DS.FORMATIONS['4-4-2'], xi = (squad || []).slice(0, 11), i, p, sl, sum = 0, n = 0;
    for (i = 0; i < f.slots.length; i++) {
      p = xi[i]; if (!p) { continue; }
      sl = f.slots[i];
      var ov = DS.ratingOf(p);
      var apt = (p.apt && p.apt[sl.pos]) || 1;
      ov += (apt - 5) * 1.3;
      if (p.pos === sl.pos) { ov += 2; if (sl.k) { ov += 2; } }
      sum += ov; n += 1;
    }
    var base = n ? sum / n : 55;
    var tc = V.teamColor(xi, mgrLock);
    return Math.round(base + (tc.value || 0) / 6);
  };
  V.natLineup = function (w) {
    var f = DS.FORMATIONS[(w && w.formation) || '4-4-2'] || DS.FORMATIONS['4-4-2'], out = [], i, p, sl;
    for (i = 0; i < f.slots.length; i++) {
      p = w.squad && w.squad[i];
      if (!p) { continue; }
      sl = f.slots[i];
      out.push({ player: p, role: sl.role, pos: sl.pos, x: sl.x, y: sl.y });
    }
    return out;
  };
  V.natBench = function (w) {
    var out = [], i, p;
    for (i = 11; i < (w.squad || []).length && i < 18; i++) {
      p = w.squad[i];
      if (p) { out.push({ player: p, pos: p.pos, rating: DS.ratingOf(p) }); }
    }
    return out;
  };

  /* ═══════════════════════════════════════════════════════════════
     ④ 검수 훅 (하네스 전용)
     ═══════════════════════════════════════════════════════════════ */
  V.qa = {
    names: function () { return NAMES; },
    order: function () { return ORDER.slice(); },
    cycle: function () { return CYCLE.slice(); },
    steps: function () { return { s3: V.valueOf(3, false), s5: V.valueOf(5, false), s7: V.valueOf(7, false), s9: V.valueOf(9, false), s11: V.valueOf(11, false),
      m3: V.valueOf(3, true), m5: V.valueOf(5, true), m7: V.valueOf(7, true), m9: V.valueOf(9, true), m11: V.valueOf(11, true) }; },
    color: function (players, mgrLock) { return V.teamColor(players, mgrLock); },
    mgrDist: V.mgrDist,
    poolSize: function (st) { return V.natPool(st).length; },
    natState: function (st) { var s = V.ensureState(st); return JSON.parse(JSON.stringify(s.nat)); },
    dist7: function (st) {
      var c = V.counts(st.squad || []), out = {}, n = (st.squad || []).length, i;
      for (i = 0; i < ORDER.length; i++) { out[ORDER[i]] = Math.round((c[ORDER[i]] / Math.max(1, n)) * 1000) / 10; }
      return out;
    }
  };
})(typeof window !== 'undefined' ? window : this);
