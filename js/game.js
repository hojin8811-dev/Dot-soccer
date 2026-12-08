/*! 꼬마일레븐 FC v77 — 우리만의 현대 전술 축구 RPG · 게임 상태 · UI (game.js · v77 타이틀 검은망고 배지 · v76 코믹 타이틀 접속 화면 · v68 에메랄드 나이트 로비) */
(function (global) {
  'use strict';

  var DS = global.DS;
  var U = DS.util;
  var fmt = U.fmt;
  var clamp = U.clamp;
  var chance = U.chance;
  var pick = U.pick;

  var SAVE_KEY = 'dot-soccer-v3-save';
  /* v94 — 지금 플레이 중인 세이브 슬롯(1~5). 1번은 예전 그대로 SAVE_KEY, 2~5번은 별도 키.
     세이브·로드는 '활성 슬롯' 키로만 오간다 — 슬롯을 갈아타도 각 슬롯의 진행이 서로 덮이지 않는다. */
  var ACTIVE_SLOT = 1;
  var SLOT_PTR_KEY = 'dot-soccer-active-slot';
  /* v104 — 세이브 형식 번호. 이 필드가 없는 세이브만 '구세대'로 보고 한 번 검사한다 */
  var SAVE_FORMAT = 2;
  var MAX_SQUAD = 18;             /* v33 — 1군 정원 = 선발 11 + 벤치 7. (v32까지 22로 벤치에 앉을 수 없는 4명이 초과 승격됐다) */
  var SQUAD_FULL_MSG = '1군(선발+벤치 18명)이 가득 찼습니다. 선수를 방출/매각한 뒤 승격하세요.';
  var BENCH_SIZE = 7;
  var DIV_SIZE = 20;              /* 1부 · 2부 각 20팀 */
  var DIV_TV = { 1: 500, 2: 240 }; /* 리그별 경기당 중계권 수입
     v27 — 2부 90→120. v103 — 2부 120→180 · 1부 260→320.
     v114 — 장기 밸런스: 1부 320→500 · 2부 180→240. 15시즌 실측에서 중계권이 리그·순위와
     무관하게 평평해 '성장할수록 적자'가 고정됐다. cash() ×0.70 를 거쳐 실효 +126/경기(1부). */
  /* ═════════ v98 ⑨ — 경제 긴축 ═════════
     호진님: "돈 버는건 좀더 쪼였으면해 너무 잘벌려" (시즌 2 시작에 5만+)
     경기 수입·시즌/컵 상금 등 주요 현금 유입을 35% 줄인다(×0.65).
     v114 — 장기 밸런스: 0.65 → 0.75 (15시즌 실측에서 주급이 수입을 앞질러 자금이 0에 고착).
     주급 곡선 완화(exp 3.1→2.2)와 함께 '성장하면 유지비가 아프지만 파산하지는 않는' 폭을 만든다. */
  var INCOME_K = 0.75;
  function cash(v) {
    var x = (typeof v === 'number' && isFinite(v)) ? v : 0;
    return Math.max(0, Math.round(x * INCOME_K));
  }
  var CAND_COST = 2200;
  var REROLL_COST = 300;
  var EVO_COST = 900;
  /* v41 — FA컵 라운드 · 개최 게이트(리그 라운드 완료 수) · 통과 상금 */
  var CUP_ROUNDS = ['32강', '16강', '8강', '4강', '결승'];
  var CUP_GATES = [6, 12, 18, 24, 30];
  var CUP_PRIZE = [900, 1500, 2400, 3600, 6000];
  var CUP_FANS = [40, 60, 90, 130, 220];
  var CUP_CHAMP = 12000;
  var CUP_TIERS = ['32강', '16강', '8강', '4강', '결승 진출', '우승'];

  var S = null;
  var EXTRA = {};
  var currentTab = 'home';
  /* v94c — 로비 '구단 정보' 시트 접힘/펼침(기본 접힘 = 로비 첫 화면 한 장) */
  var lobbyMoreOpen = false;
  var selId = null;
  var rolePick = null;
  /* v51 — 1군 포지션 변경: 모달에서 아직 확정하지 않은 칩 선택 {id, pos} */
  var posPick = null;
  var ioState = { candId: null, outId: null };
  var subState = { inId: null, outId: null };
  var trainSel = { playerId: null, course: null };
  var deckDraft = null;
  var TOAST_T = null;
  var hudStamp = 0;
  var subHalf = false;

  /* ═════════════════  공통 유틸  ═════════════════ */
  function esc(s) {
    return String(s === undefined || s === null ? '' : s)
      .replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;').replace(/"/g, '&quot;');
  }
  function toast(msg) {
    var box = document.getElementById('toast');
    if (!box) { return; }
    box.textContent = msg;
    box.classList.add('on');
    clearTimeout(TOAST_T);
    TOAST_T = setTimeout(function () { box.classList.remove('on'); }, 1900);
  }
  /* v116 — 좁은 자리용 이름. 한국 이름(3글자)은 그대로, 4글자(남궁민수 등)는 첫 글자를 덜어 3글자로.
     '이름 성' 처럼 공백이 든 라틴권 이름은 자르지 않는다(예전 rule 은 'Haruto' → 'aruto' 로 잘랐다).
     v108 이름 버그로 저장된 '태양 윤' 도 이 함수 덕에 '양 윤' 으로 잘려 보였으니, 저장 이름은 v116 에서
     '윤태양' 으로 되돌린다(load() 의 fixKrNames). */
  function shortName(n) {
    if (!n) { return ''; }
    n = String(n);
    if (n.indexOf(' ') > 0) { return n; }
    return n.length > 3 ? n.slice(1) : n;
  }
  function groupClass(code) { return DS.posGroup(code).toLowerCase(); }
  function posBadge(code, extra) {
    return '<span class="pb ' + groupClass(code) + '">' + (extra || code) + '</span>';
  }
  /* 주발 배지 — 왼쪽 파랑 · 오른쪽 빨강 · 양발 초록 */
  function footChip(p) {
    var f = (p && p.foot) ? p.foot : (DS.ensureFoot ? DS.ensureFoot(p) : '오른발');
    /* v94c — 어두운 화면에서도 읽히게 색은 CSS 가 정한다(밝은 카드/어두운 카드 스코프별) */
    var k = f === '왼발' ? 'l' : (f === '양발' ? 'b' : 'r');
    return '<span class="chip foot f-' + k + '">' + f + '</span>';
  }
  function stars(v) {
    var s = '', i;
    for (i = 1; i <= 5; i++) { s += i <= v ? '★' : '<i>★</i>'; }
    return '<span class="stars">' + s + '</span>';
  }
  function rareStars(n) {
    var s = '', i;
    for (i = 0; i < 5; i++) { s += i < n ? '★' : '☆'; }
    return s;
  }
  function rarityColor(p) { return DS.RARITY[p.rarity].color; }
  /* v23 — 금·은·동·레전드 원형 등급 배지 (최고 등급 표기는 v40에서 레전드로 통일) */
  function tierDot(p) {
    var key = (p && p.rarity && DS.RARITY[p.rarity]) ? p.rarity : 'dong';
    var r = DS.RARITY[key];
    return '<span class="tier t-' + r.key + '" title="' + r.name + ' 등급">' + r.name.charAt(0) + '</span>';
  }

  /* ═════════════════  상태  ═════════════════ */
  /* v22 — 리그 표. 1부·2부 각 20팀이고, 우리 구단은 소속 리그 표에만 들어간다. */
  /* v39 — seed: 0라운드(0경기) 순위표의 기준값. 직전 시즌 최종 순위를 넣어 두면
     '14위로 끝난 팀이 새 시즌 1위로 보이는' 일이 없다(같은 리그 잔류 = 1~20,
     다른 리그에서 올라온 승격·강등 팀 = 100+직전 순위로 맨 아래). */
  function makeTable(division, withMe, seeds) {
    var rows = [], list = divTeams(division), i;
    seeds = seeds || {};
    if (withMe) {
      rows.push({ id: 'me', name: '꼬마일레븐 FC', short: '꼬마', p: 0, w: 0, d: 0, l: 0, gf: 0, ga: 0, pts: 0, seed: seeds.me || 0 });
    }
    for (i = 0; i < list.length; i++) {
      rows.push({ id: list[i].id, name: list[i].name, short: list[i].short, p: 0, w: 0, d: 0, l: 0, gf: 0, ga: 0, pts: 0, seed: seeds[list[i].id] || 0 });
    }
    return rows;
  }
  /* v39 — 0라운드 정렬: 직전 시즌 순위(seed) → 모르면 팀 전력 → 이름 */
  function seedOrder(a, b) {
    var sa = a.seed || 0, sb = b.seed || 0;
    if (sa > 0 && sb > 0 && sa !== sb) { return sa - sb; }
    if ((sa > 0) !== (sb > 0)) { return sa > 0 ? -1 : 1; }
    var pa = rowStrengthNever(a), pb = rowStrengthNever(b);
    if (pb !== pa) { return pb - pa; }
    return a.name < b.name ? -1 : 1;
  }

  /* ═════════════════  리그 대진표 (v22: 20팀 · 38라운드 더블 라운드 로빈) ═════════════════
     19팀 + 우리 구단 = 20팀. 전반 19라운드(홈/원정 1회씩)를 표준 라운드 로빈으로 짜고,
     후반 19라운드는 같은 대진을 홈/원정만 뒤집어 순서를 반대로 붙인다 → 총 38라운드.
     (Circle Method — 매 라운드 모든 팀이 정확히 1경기.) */
  function makeFixtures(division, withMe) {
    var ids = withMe ? ['me'] : [], i, list = divTeams(division);
    for (i = 0; i < list.length; i++) { ids.push(list[i].id); }
    var n = ids.length;
    if (n % 2 !== 0) { ids.push('__bye'); n++; }
    var arr = ids.slice(), first = [], r, j, homeCount = {};
    for (i = 0; i < ids.length; i++) { homeCount[ids[i]] = 0; }
    for (r = 0; r < n - 1; r++) {
      var pairs = [];
      for (j = 0; j < n / 2; j++) {
        var a = arr[j], b = arr[n - 1 - j];
        if (a === '__bye' || b === '__bye') { continue; }
        /* 홈/원정: 지금까지 홈을 덜 치른 팀에 홈을 준다 */
        var ha = homeCount[a], hb = homeCount[b], aHome;
        if (ha < hb) { aHome = true; }
        else if (ha > hb) { aHome = false; }
        else { aHome = ((r + j) % 2 === 0); }
        homeCount[aHome ? a : b] += 1;
        pairs.push(aHome ? [a, b] : [b, a]);
      }
      first.push(pairs);
      arr.splice(1, 0, arr.pop());               /* 첫 팀 고정 · 나머지는 한 칸씩 회전 */
    }
    /* 후반: 홈/원정을 뒤집고 순서를 반대로 — 1라운드와 20라운드가 같은 상대가 되지 않게 */
    var second = [], k, p2;
    for (i = first.length - 1; i >= 0; i--) {
      p2 = [];
      for (j = 0; j < first[i].length; j++) { p2.push([first[i][j][1], first[i][j][0]]); }
      second.push(p2);
    }
    for (k = 0; k < second.length; k++) { first.push(second[k]); }
    return first;
  }

  /* 대진표 검사 — 20팀 38라운드 더블 라운드 로빈인지. 예전(8팀 7라운드) 세이브는 걸러낸다. */
  function fixturesValid(fx, division, withMe) {
    var list = divTeams(division);
    var teamCount = list.length + (withMe ? 1 : 0);
    var want = (teamCount - 1) * 2;
    if (!fx || !fx.length || fx.length !== want) { return false; }
    var pairHome = {}, r, i;
    for (r = 0; r < fx.length; r++) {
      var round = fx[r], used = {}, cnt = 0;
      if (!round || !round.length) { return false; }
      for (i = 0; i < round.length; i++) {
        var a = round[i][0], b = round[i][1];
        if (!a || !b || a === b) { return false; }
        if (used[a] || used[b]) { return false; }
        used[a] = 1; used[b] = 1;
        cnt++;
        pairHome[a + '>' + b] = (pairHome[a + '>' + b] || 0) + 1;
      }
      if (cnt !== teamCount / 2) { return false; }
      if (Object.keys(used).length !== teamCount) { return false; }
      if (withMe && !used.me) { return false; }
    }
    /* 각 팀이 홈·원정 한 번씩 서로 만나야 한다 */
    for (r = 0; r < list.length; r++) {
      var t = list[r].id;
      if (pairHome[t + '>' + t]) { return false; }
      if (withMe && (pairHome['me>' + t] !== 1 || pairHome[t + '>me'] !== 1)) { return false; }
    }
    return true;
  }

  /* v22 — 리그 헬퍼: 표 구성원 검사 · 정렬 · 득점 반영 */
  function tableFits(table, division) {
    var list = divTeams(division), i, have = {};
    if (!table || table.length !== list.length + 1) { return false; }
    for (i = 0; i < table.length; i++) { have[table[i].id] = 1; }
    if (!have.me) { return false; }
    for (i = 0; i < list.length; i++) { if (!have[list[i].id]) { return false; } }
    return true;
  }
  function cmpRows(a, b, pre) {
    if (!pre) {
      if (b.pts !== a.pts) { return b.pts - a.pts; }
      var da = a.gf - a.ga, db = b.gf - b.ga;
      if (db !== da) { return db - da; }
      if (b.gf !== a.gf) { return b.gf - a.gf; }
    } else {
      /* v39 — 0경기(시즌 시작)에는 직전 시즌 순위(seed)를 먼저 본다 */
      return seedOrder(a, b);
    }
    return a.name < b.name ? -1 : 1;
  }
  function rowStrengthNever(r) {
    try { return rowStrength(r); } catch (e) { return 0; }
  }
  function sortRows(rows) {
    var pre = true, i;
    for (i = 0; i < rows.length; i++) { if (rows[i].p > 0) { pre = false; } }
    rows.sort(function (a, b) { return cmpRows(a, b, pre); });
    return rows;
  }
  function tableRowIn(table, id) {
    var i;
    if (!table) { return null; }
    for (i = 0; i < table.length; i++) { if (table[i].id === id) { return table[i]; } }
    return null;
  }
  function applyScoreTo(table, id, gf, ga) {
    var row = tableRowIn(table, id);
    if (!row) { return; }
    row.p++; row.gf += gf; row.ga += ga;
    if (gf > ga) { row.w++; row.pts += 3; }
    else if (gf === ga) { row.d++; row.pts += 1; }
    else { row.l++; }
  }
  /* 소속 리그 — 시즌 종료 승격·강등 결과(divs)가 기본값보다 우선한다.
     세이브를 읽는 동안에는 아직 S가 없으므로 DIV_OVERRIDE로 같은 값을 쓴다. */
  var DIV_OVERRIDE = null;
  function divTeams(division) {
    var out = [], i;
    for (i = 0; i < DS.TEAMS.length; i++) { if (teamDiv(DS.TEAMS[i].id) === division) { out.push(DS.TEAMS[i]); } }
    return out;
  }
  /* v23 — 리그 정원 20팀 유지: 우리 리그는 AI 19팀 + 'me' = 20팀, 반대 리그는 20팀(각 38라운드).
     v22 세이브 중 2부에 AI 20팀이 들어가 21팀·42라운드가 되고 1라운드가 부전승이던 것을 바로잡는다. */
  function normalizeDivs(d) {
    if (!d || (d.division !== 1 && d.division !== 2) || !d.divs) { return 0; }
    var mine = d.division, other = 3 - mine, moved = 0, guard = 0, list, t, cand, i;
    function pick(division, wantDefault, strongest) {
      var src = divTeams(division), cs = [], all = src.slice();
      for (var k = 0; k < src.length; k++) {
        if ((src[k].division || 1) === wantDefault) { cs.push(src[k]); }
      }
      list = (cs.length ? cs : all).sort(function (a, b) {
        return strongest ? (b.strength - a.strength) : (a.strength - b.strength);
      });
      return list[0] || null;
    }
    while (divTeams(mine).length > DIV_SIZE - 1 && guard < 6) {
      /* 우리 리그가 21팀이 되었다면 — 원래 반대 리그 소속이던 팀을 먼저 돌려보낸다 */
      t = pick(mine, other, false);
      if (!t) { break; }
      d.divs[t.id] = other;
      guard++;
      if (d.log) { d.log.push('리그 정원 정리 — ' + t.name + ' ' + divName(mine) + ' → ' + divName(other)); }
      moved++;
    }
    while (divTeams(other).length > DIV_SIZE && guard < 12) {
      t = pick(other, mine, true);
      if (!t) { break; }
      d.divs[t.id] = mine;
      guard++;
      if (d.log) { d.log.push('리그 정원 정리 — ' + t.name + ' ' + divName(other) + ' → ' + divName(mine)); }
      moved++;
    }
    if (moved) { d.divFixed = (d.divFixed || 0) + moved; }
    return moved;
  }

  function teamDiv(id) {
    var map = (S && S.divs) ? S.divs : DIV_OVERRIDE;
    if (map && map[id]) { return map[id]; }
    var i;
    for (i = 0; i < DS.TEAMS.length; i++) { if (DS.TEAMS[i].id === id) { return DS.TEAMS[i].division || 1; } }
    return 1;
  }

  /* v33 — 1군 정원(선발 11 + 벤치 7 = 18)이 실제로 찼는지. 기존 세이브가 18명을 넘어도 여기서 막힌다. */
  function squadFull() { return S.squad.length >= MAX_SQUAD; }

  function autoLineup(squad, formation) {
    var slots = DS.FORMATIONS[formation].slots;
    var used = {}, lineup = [], i, k, best, bestScore, p, sc;
    for (i = 0; i < slots.length; i++) {
      best = null; bestScore = -9999;
      for (k = 0; k < squad.length; k++) {
        p = squad[k];
        if (used[p.id]) { continue; }
        sc = DS.ratingOf(p);
        if (p.pos === slots[i].pos) { sc += 30; }
        else if (DS.posGroup(p.pos) === DS.posGroup(slots[i].pos)) { sc += 4; }
        else { sc -= 12; }
        sc += (p.apt[slots[i].pos] || 1) * 2.2;
        if (slots[i].k) { sc += 1; }
        if (sc > bestScore) { bestScore = sc; best = p; }
      }
      if (best) { lineup.push(best.id); used[best.id] = true; } else { lineup.push(null); }
    }
    /* v90 [B-09] — 스쿼드가 11명보다 적거나 선수 데이터가 비어 null 슬롯이 남으면
       가장 센 선수(없으면 최근 선수)로 빈자리를 채워 11명을 보장한다. 경기 엔진에 null 이 가지 않게. */
    if (lineup.indexOf(null) >= 0) {
      var ranked = squad.slice(0), top;
      ranked.sort(function (a, b) { return DS.ratingOf(b) - DS.ratingOf(a); });
      top = ranked[0] || null;
      for (i = 0; i < lineup.length; i++) {
        if (lineup[i] === null) { lineup[i] = top ? top.id : null; }
      }
    }
    return lineup;
  }

  /* ═════════ v98 ⑤ — 짜 둔 선발 라인업 보존 ═════════
     호진님: 사용자가 직접 짠 선발(S.lineup)이 은퇴·방출이나 포메이션 변경에서 통째로
     autoLineup 으로 갈아엎이면 자리가 다 뒤바뀐다. 이제는
       · 방출·은퇴: 빈 슬롯 한 자리만 가장 맞는 벤치/미출전 선수로 채우고 나머지는 그대로,
       · 포메이션 변경: 지금 선발 11명을 그대로 두고 새 포메이션 슬롯에 적성 기준으로만 앉힌다.
     [자동 배치] 버튼(act=autolineup)은 종전처럼 autoLineup 으로 전체를 새로 짠다. */
  function slotFitScore(p, slot) {
    var sc = DS.ratingOf(p);
    if (p.pos === slot.pos) { sc += 30; }
    else if (DS.posGroup(p.pos) === DS.posGroup(slot.pos)) { sc += 4; }
    else { sc -= 12; }
    sc += ((p.apt && p.apt[slot.pos]) || 1) * 2.2;
    return sc;
  }
  /* 빈 슬롯만 채운다 — 이미 서 있는 선발은 건드리지 않는다 */
  function fillHoleLineup(lineup, squad, formation) {
    var slots = (DS.FORMATIONS[formation] || DS.FORMATIONS['4-4-2']).slots;
    var out = lineup.slice(), used = {}, i, k, p, best, bs;
    for (i = 0; i < out.length; i++) { if (out[i]) { used[out[i]] = 1; } }
    for (i = 0; i < out.length && i < slots.length; i++) {
      if (out[i]) { continue; }
      best = null; bs = -1e9;
      for (k = 0; k < squad.length; k++) {
        p = squad[k];
        if (used[p.id]) { continue; }
        var sc = slotFitScore(p, slots[i]);
        if (sc > bs) { bs = sc; best = p; }
      }
      if (best) { out[i] = best.id; used[best.id] = 1; }
    }
    return out;
  }
  /* 포메이션 변경 — 지금 선발 11명을 유지한 채 새 슬롯에 적성 순서로 배치 */
  function reflowLineup(lineup, squad, formation) {
    var slots = (DS.FORMATIONS[formation] || DS.FORMATIONS['4-4-2']).slots;
    var byId = {}, ids = [], placed = {}, out = [], i, k, p, bestI, bs, pass;
    for (i = 0; i < squad.length; i++) { byId[squad[i].id] = squad[i]; }
    for (i = 0; i < lineup.length; i++) {
      if (lineup[i] && byId[lineup[i]] && !placed[lineup[i]]) { ids.push(lineup[i]); placed[lineup[i]] = 1; }
    }
    placed = {};
    for (i = 0; i < slots.length; i++) { out.push(null); }
    /* 1) 주 포지션 일치 → 2) 같은 포지션군 → 3) 남은 자리 */
    for (pass = 0; pass < 3; pass++) {
      for (i = 0; i < slots.length; i++) {
        if (out[i]) { continue; }
        bestI = null; bs = -1e9;
        for (k = 0; k < ids.length; k++) {
          if (placed[ids[k]]) { continue; }
          p = byId[ids[k]];
          var same = (p.pos === slots[i].pos);
          var grp = (DS.posGroup(p.pos) === DS.posGroup(slots[i].pos));
          if (pass === 0 && !same) { continue; }
          if (pass === 1 && !grp) { continue; }
          var sc = slotFitScore(p, slots[i]);
          if (sc > bs) { bs = sc; bestI = ids[k]; }
        }
        if (bestI) { out[i] = bestI; placed[bestI] = 1; }
      }
    }
    /* 선발이 11명보다 적었으면 남은 자리를 벤치/미출전 선수로 채운다 */
    return fillHoleLineup(out, squad, formation);
  }

  function autoBench(squad, lineup) {    var inLine = {}, i;
    for (i = 0; i < lineup.length; i++) { if (lineup[i]) { inLine[lineup[i]] = true; } }
    var rest = squad.filter(function (p) { return !inLine[p.id]; });
    rest.sort(function (a, b) { return DS.ratingOf(b) - DS.ratingOf(a); });
    var bench = [], need = ['GK', 'DF', 'MF', 'FW'], j, p, g;
    for (j = 0; j < need.length && bench.length < BENCH_SIZE; j++) {
      for (i = 0; i < rest.length; i++) {
        p = rest[i];
        g = DS.posGroup(p.pos);
        if ((need[j] === 'GK' && g === 'GK') || (need[j] !== 'GK' && g === need[j])) {
          if (bench.indexOf(p.id) < 0) { bench.push(p.id); break; }
        }
      }
    }
    for (i = 0; i < rest.length && bench.length < BENCH_SIZE; i++) {
      if (bench.indexOf(rest[i].id) < 0) { bench.push(rest[i].id); }
    }
    return bench;
  }

  function autoRoles() {
    var st = starters();
    if (!st.length) { return; }
    function best(fn) {
      var b = st[0], bv = -999, i, v;
      for (i = 0; i < st.length; i++) { v = fn(st[i]); if (v > bv) { bv = v; b = st[i]; } }
      return b.id;
    }
    S.roles = {
      cap: best(function (p) { return p.set.cap + p.tenure * 0.3; }),
      fk: best(function (p) { return p.set.fk + p.t * 0.4; }),
      ck: best(function (p) { return p.set.ck + p.t * 0.3; }),
      pk: best(function (p) { return p.set.pk + p.t * 0.4; })
    };
  }

  /* ═════════ v117 — 감독 고유 포메이션 3개 안전장치 ═════════
     이제 쓰는 대형은 감독이 들고 있는 셋뿐이다(호진님 승인).
     구세이브·감독 교체·다른 화면에서 들어온 값이 그 셋 밖이면
       · 변형(-D·-W·-S)이면 같은 가족이 감독 대형에 있을 때 그 가족으로
       · 아니면 그 감독의 주력(첫 번째)으로
     맞춘다. 선발 11명은 지금 사람을 그대로 두고 새 슬롯에 적성 순서로 앉히며,
     숙련도(S.v42.formExp)는 **건드리지 않는다**(예전에 닦은 대형의 숙련도도 남는다).
     돌려주는 값: 실제로 바뀌었으면 true */
  function ensureMgrFormation(silent) {
    var m = mgr(), nf = DS.mgrFormationOf(m, S.formation);
    if (!nf || nf === S.formation) { return false; }
    S.formation = nf;
    S.lineup = reflowLineup(S.lineup || [], S.squad || [], nf);
    S.bench = autoBench(S.squad || [], S.lineup);
    autoRoles();
    if (!silent) { toast(m.name + ' 감독의 ' + (DS.FORMATIONS[nf].name || nf) + ' 으로 맞췄습니다 · 선발 유지'); }
    save();
    return true;
  }

  /* ═════════════ v89 — 구단 비서 상태 ═════════════
     S.secretary 하나에 비서 시스템 상태를 모두 모은다(세이브 용량을 늘리지 않게).
       id       : 지금 모시는 비서(DS.SECRETARIES 의 id)
       unlocked : 해금한 비서 id 목록 — 기본 비서는 항상 포함
       tut      : 첫 시작 브리핑(감독님께 설명) 진행 { done, step, runs }
       brief    : 마지막으로 띄운 경기 보고의 라운드(같은 경기로 두 번 띄우지 않는다)
       hide     : 홈 한 줄 배너 닫기(라운드 단위) */
  /* v122 — 기본(tier basic) 비서 id 목록 — 강준호·한하늘. 모두 무료 해금, 새 게임 기본은 강준호 */
  function secBasicIds() {
    var out = [], i, arr = DS.SECRETARIES || [];
    for (i = 0; i < arr.length; i++) { if (arr[i] && arr[i].tier === 'basic') { out.push(arr[i].id); } }
    if (!out.length) { out = [DS.SECRETARY_DEFAULT || 'sec_junho']; }
    return out;
  }
  function defaultSecretary() {
    return {
      id: DS.SECRETARY_DEFAULT || 'sec_junho',
      unlocked: secBasicIds(),
      tut: { done: false, step: 0, runs: 0 },
      /* v91 — 창단식(구단명·유니폼·엠블럼)을 마쳤는지. 새 게임만 false */
      found: false,
      /* v102 — 창단식 2·3단계: C급 감독 택1 · 창단 드래프트를 마쳤는지 */
      mgrPick: false,
      draft: false,
      /* v108 — 창단식 0단계: 시작 국가를 골랐는지 */
      country: false,
      brief: -1,
      hide: -1
    };
  }
  function secState() {
    if (!S.secretary || typeof S.secretary !== 'object') { S.secretary = defaultSecretary(); }
    var x = S.secretary, i, bi = secBasicIds();
    if (!Array.isArray(x.unlocked)) { x.unlocked = secBasicIds(); }
    /* v122 — 기본 비서는 모두 무료 해금(강준호·한하늘). 기본이 바뀌어도 예전 기본 비서 선택은 유지된다 */
    for (i = 0; i < bi.length; i++) {
      if (x.unlocked.indexOf(bi[i]) < 0) { x.unlocked.unshift(bi[i]); }
    }
    if (x.unlocked.indexOf(DS.SECRETARY_DEFAULT || 'sec_junho') < 0) { x.unlocked.unshift(DS.SECRETARY_DEFAULT || 'sec_junho'); }
    /* v94 — 상점에서 산 스페셜 비서는 세이브의 unlocked 에 들어오기 전(부팅 직후)에도 선택을 유지한다 */
    /* v122 — 한하늘이 스페셜로 승격했다. 예전에 기본 비서로 그녀를 모시던 세이브는 그대로 유지한다(자동 해금) */
    if (x.id === 'sec_haneul' && x.unlocked.indexOf('sec_haneul') < 0) { x.unlocked.unshift('sec_haneul'); }
    if (!x.id || (x.unlocked.indexOf(x.id) < 0 && !iapOwns(x.id))) { x.id = DS.SECRETARY_DEFAULT || 'sec_junho'; }
    if (!x.tut || typeof x.tut !== 'object') { x.tut = { done: false, step: 0, runs: 0 }; }
    if (typeof x.tut.done !== 'boolean') { x.tut.done = !!(S.totals && S.totals.matches > 0); }
    if (typeof x.tut.step !== 'number') { x.tut.step = 0; }
    /* v91 — 창단식 완료 여부. 옛 세이브는 '이미 내 구단이 있는' 것으로 본다 */
    if (x.found !== true && clubFounded()) { x.found = true; }
    if (typeof x.found !== 'boolean') { x.found = false; }
    /* v102 — 감독 택1 · 드래프트 완료 여부. 경기를 치른 세이브나 이미 감독을 바꾼 세이브는 끝난 것으로 본다 */
    var played = !!(S.totals && S.totals.matches > 0);
    if (typeof x.mgrPick !== 'boolean') { x.mgrPick = played || (S.manager && S.manager !== 'm01') || ((S.managers || []).length > 1); }
    if (typeof x.draft !== 'boolean') { x.draft = played; }
    if (typeof x.brief !== 'number') { x.brief = -1; }
    if (typeof x.hide !== 'number') { x.hide = -1; }
    /* v102b — 창단식 광고 리롤 사용 횟수(감독·선수)와 이미 보여 준 감독 후보 */
    /* v108 — 시작 국가 단계. 이미 구단이 있는 세이브는 지나온 것으로 본다 */
    if (typeof x.country !== 'boolean') { x.country = !!clubFounded(); }
    if (typeof x.mgrAd !== 'number' || isNaN(x.mgrAd)) { x.mgrAd = 0; }
    if (typeof x.draftAd !== 'number' || isNaN(x.draftAd)) { x.draftAd = 0; }
    if (!Array.isArray(x.mgrSeen)) { x.mgrSeen = []; }
    return x;
  }
  function secCur() { return DS.secretaryOf(secState().id); }
  function secUnlocked(id) { return secState().unlocked.indexOf(id) >= 0; }

  function defaultState() {
    /* v108 — 시작 국가(창단식 0단계). 이 나라의 리그 39팀과 선수 이름 풀로 갈아 끼운다.
       한국(KR)이면 data.js 의 기존 리그·이름 그대로다(기존 세이브·구단 유지). */
    var _ctry = 'KR';
    try { _ctry = DS.Country ? DS.Country.use(DS.Country.pending || 'KR') : 'KR'; } catch (eCtry) { _ctry = 'KR'; }
    DS.resetNames();
    var squad = DS.makeInitialSquad();
    var st = {
      v: 6,
      /* v108 — 시작 국가 코드. 세이브에 남고, 없으면 KR 로 읽는다 */
      country: _ctry,
      club: { name: fdDefaultName(), emblem: 'bolt', kit: { shirt: '#c8432f', shorts: '#16241f', trim: '#f0e6cc' } },
      money: 7200,
      fans: 1280,
      /* v106 — 팀 사기 필드는 지운다. 옛 세이브 호환용으로 66 만 둔다(읽지 않는다) */
      morale: 66,
      /* v102 — 새 구단은 경기를 치르기 전이므로 체력 100으로 시작한다(무료 회복도 쓰지 않은 상태) */
      condition: 100,
      season: 1,
      round: 0,
      seasonOver: false,
      /* v22 — 1부/2부 리그. 새 게임은 2부에서 출발한다. */
      division: 2,
      divs: {},
      divView: 2,
      seasonReview: null,
      formation: '4-2-3-1',
      tactics: 'balanced',
      uiMode: 'basic',
      deck: DS.DEFAULT_DECK.slice(),
      squad: squad,
      lineup: [],
      bench: [],
      roles: {},
      facilities: { training: 0, medical: 0, shop: 0, fanclub: 0, cafe: 0 },
      /* v106 — 기본 스폰서 삭제: 이제 시즌 스폰서 계약(v42.deal)만 수입을 만든다 */
      sponsor: null,
      combos: [],
      table: makeTable(2, true),
      fixtures: makeFixtures(2, true),
      otherTable: makeTable(1, false),
      otherFixtures: makeFixtures(1, false),
      career: [],
      challengeLeft: 1,
      smatchTickets: 3,
      smatchStreak: 0,
      totals: { matches: 0, wins: 0, draws: 0, losses: 0, goals: 0, conceded: 0 },
      lastResult: null,
      lastReport: null,
      scoutCandidates: [],
      scoutPity: 0,
      managers: ['m01'],
      manager: 'm01',
      mgrCand: [],
      /* v21 — 이적시장 · 유소년 아카데미 */
      transfer: { round: -1, listings: [], myListings: [], sold: 0, bought: 0 },
      youth: { intake: [], intakeRound: -1, coachTarget: null, coachPos: null, promoted: 0, promoN: 0, promoSeason: 0, gradLog: [] },
      /* v23 — 2군 리그(아카데미 출전) · 시즌 전환 노화 알림 */
      reserve: { ids: [], log: [], last: null, played: 0 },
      /* v24 — 비동기 PvP(유저 대전) 전적 · 최근 대결 기록 */
      pvp: defaultPvp(),
      /* v25 — 무료 팀 휴식(라운드당 1회) 사용 라운드 */
      restRound: -1,
      ageNotices: [],
      expLog: [],
      dex: { players: {}, emblems: {}, kits: {} },
      /* v21b ⑥ — 초보자 3단계 가이드 진행 상태 (localStorage 세이브에 함께 저장) */
      guide: { done: {}, open: true, hidden: false },
      /* v38 — 커스텀 전술 지시(0~100, 50=표준) · 첫 공식전 코치마크 · 최근 5경기 흐름 */
      ctac: { line: 50, press: 50, wide: 50 },
      ctacSave: null,
      tut: { done: false, step: 0, runs: 0 },
      /* v89 — 구단 비서(해금 · 선택 · 첫 브리핑) */
      secretary: defaultSecretary(),
      form: [],
      /* v41 — FA컵 · 시즌 기록 · 명예의 전당 · 보드진 목표 · S매치 챌린지 · 라커룸 이벤트 */
      cup: defaultCup(),
      stats: { season: 1, by: {} },
      hof: [],
      boardGoals: [],
      boardSeason: 0,
      sMatch: defaultSMatch(),
      events: { lastRound: -1, pending: null, log: [], auto: -1 },
      /* v113 — 주간 디비전(로컬). S.division 은 1·2부 리그 번호라 절대 쓰지 않는다 */
      wkdiv: (DS.V113 ? DS.V113.default(Date.now()) : null),
      /* v42 — RPG 장기 성장(명성·각성·감독 스킬·숙련도·코치·타워) + 클럽하우스 확장 */
      v42: defaultV42(),
      /* v60 — 100시즌 장기 순환(계약·연대기·결번·클럽 월드컵·특수 룰) */
      long: null,
      log: []
    };
    S = st;
    st.long = defaultLong();
    st.long.contract = { start: 1, end: 3, years: 3, renew: 0, chapter: 1, club: st.club.name, ask: false };
    /* v24 — 새 게임 상태를 만들 때는 이전 플레이의 리그 소속 매핑(divs)이 남지 않게 한다.
       (S 를 새 상태로 바꾼 뒤에 표·대진표를 다시 만들어 21팀·42라운드가 생기지 않게) */
    DIV_OVERRIDE = st.divs;
    st.table = makeTable(st.division, true);
    st.fixtures = makeFixtures(st.division, true);
    st.otherTable = makeTable(3 - st.division, false);
    st.otherFixtures = makeFixtures(3 - st.division, false);
    st.lineup = autoLineup(squad, st.formation);
    st.bench = autoBench(squad, st.lineup);
    /* v106 — 새 구단은 전원 체력 100에서 출발한다 */
    (function () { var q; for (q = 0; q < squad.length; q++) { squad[q].cond = 100; } st.condition = 100; })();
    autoRoles();
    dexTouchAll();
    return st;
  }

  function dexTouchAll() {
    var i;
    for (i = 0; i < S.squad.length; i++) { S.dex.players[S.squad[i].name] = 1; }
    S.dex.emblems[S.club.emblem] = 1;
    S.dex.kits[S.club.kit.shirt] = 1;
  }

  /* v90 [B-11] — 저장 실패를 조용히 삼키지 않는다.
     공간 부족·사생활 보호 모드에서 저장이 막히면 진행이 남지 않으므로, 오류를 남기고
     안내는 20초에 한 번만 띄운다(매 save 마다 토스트가 깜박이는 스팸 방지). */
  var SAVE_FAILED = 0, SAVE_ERR_MSG = '', SAVE_ERR_AT = 0;
  /* v94 — 세이브 슬롯을 불러오는 중에는 저장을 잠근다.
     페이지를 떠날 때(beforeunload·visibilitychange) 부르는 save() 가 방금 갈아끼운 세이브를
     되돌려 쓰면 슬롯 전환이 취소되기 때문이다. */
  var SAVE_LOCK = 0;
  function save() {
    if (SAVE_LOCK) { return false; }
    try {
      /* v104 — 새 세이브는 saveFormat 을 가지고 태어난다 — 다음에 켤 때 정리 대상으로 다시 잡히지 않게 */
      if (S && typeof S.saveFormat !== 'number') { S.saveFormat = SAVE_FORMAT; }
      global.localStorage.setItem(slotKeyOf(ACTIVE_SLOT), JSON.stringify(S));
      SAVE_FAILED = 0;
      SAVE_ERR_MSG = '';
      return true;
    } catch (e) {
      var msg = String((e && e.message) || e).slice(0, 160);
      SAVE_FAILED += 1;
      SAVE_ERR_MSG = msg;
      global.__DS_SAVE_ERR = msg;
      try {
        if (!S.errLog) { S.errLog = []; }
        S.errLog.push({ t: Date.now(), k: 'save', m: msg });
        if (S.errLog.length > 20) { S.errLog.shift(); }
      } catch (e2) { /* 기록조차 못 하면 넘긴다 */ }
      var now = Date.now();
      if (now - SAVE_ERR_AT > 20000) {
        SAVE_ERR_AT = now;
        try { toast('저장 실패 — 저장 공간을 확인해 주십시오 (최근 진행이 남지 않을 수 있습니다)'); } catch (e3) { /* 토스트 전이면 넘긴다 */ }
      }
      return false;
    }
  }
  /* v90 [B-10] — 금화 정산 방어: NaN/Infinity 가 S.money 로 들어오면 화면·구매가 전부 잠긴다. */
  function moneySafe(v) { return (typeof v === 'number' && isFinite(v)) ? v : 0; }
  function moneyAdd(v) {
    var before = moneySafe(S.money), add = moneySafe(v);
    S.money = Math.max(0, Math.round(before + add));
    if (!isFinite(S.money)) { S.money = 0; }
    return S.money;
  }
  /* v27 — 구버전 세이브(16명 = 선발 11 + 벤치 5)를 18명 규격(선발 11 + 벤치 7)으로 보충한다.
     PvP 구단 코드가 16명으로 나가 안내 문구(18명)와 어긋나던 문제의 근본 수정.
     새로 넣는 선수는 OVR 52~55 동 등급 아카데미생이라 기존 전력·선발은 그대로다. */
  function padSquadTo18(d) {
    if (!d || !d.squad || d.squad.length >= 18 || d.squad.length < 11) { return 0; }
    var needPos = ['GK', 'CB', 'CM', 'ST', 'LB', 'RB', 'CM'], add = 18 - d.squad.length, i, np, ak;
    /* 세이브 로드 경로에서 불리므로, 어떤 이유로 실패하더라도 원본 선수단은 그대로 두고 넘긴다 */
    try {
      for (i = 0; i < add; i++) {
        np = DS.makePlayer({ pos: needPos[i % needPos.length], rarity: 'dong' });
        np.age = 19;
        np.s = 5; np.t = 5; np.p = 5;
        np.role = null;
        np.tenure = 1;
        np.academy = true;
        np.pot = DS.fitPot(np, Math.min(78, DS.ratingOf(np) + 10));
        for (ak in np.apt) {
          if (np.apt.hasOwnProperty(ak)) { np.apt[ak] = clamp(Math.round(np.apt[ak] * 0.6), 2, 7); }
        }
        np.stats = DS.statSheet(np);
        d.squad.push(np);
        if (d.dex && d.dex.players) { d.dex.players[np.name] = 1; }
      }
      if (DS.assignUniquePics) { DS.assignUniquePics(d.squad); }
      if (!d.log) { d.log = []; }
      d.log.push('선수단 18명 규격 보충 — 아카데미 ' + add + '명 입단');
      d.squadPadded27 = add;
      return add;
    } catch (e) {
      if (global.__DS_PAD_ERR === undefined) { global.__DS_PAD_ERR = String(e); }
      return 0;
    }
  }

  /* ═════════════════ v104 — 테스트 기간 세이브 정리 (이번 한 번만 도는 게이트) ═════════════════
     호진님 지시(2026-12-07): "지금 깃헙 들어가서 1시즌 이상은 내비두고 나머지 세이브파일 날려".
     로그인·서버가 없는 정적 웹게임이라 세이브는 유저 폰의 localStorage 에만 있다
     ('dot-soccer-v3-save' · 'dot-soccer-v3-slot-N'). 그래서 '지우기'는 게임이 켜질 때
     세이브를 읽어 판정하고, 기준 미달이면 그 자리에서 지우고 새 게임(창단식)으로 시작하는 코드로 한다.
       · saveFormat 이 없는 세이브 = 이번 개편 전(구세대) → 이번에 한 번만 검사한다
       · 1시즌 이상 진행한 세이브만 살린다: season>1 · seasonOver · round>=38 중 하나
       · 살린 세이브에는 saveFormat = 2 를 찍어 다시는 검사되지 않는다(다음 패치부터는 아무도 안 지움)
       · 시즌1 진행 중(38라운드 미만 · 시즌 종료 전)은 삭제하고 새 게임 경로(null)로 보낸다 */
  function wipeKeep(d) {
    if (!d) { return false; }
    return (Number(d.season) > 1) || !!d.seasonOver || (Number(d.round) >= 38);
  }
  function wipeCheck(d) {
    if (!d || typeof d.saveFormat === 'number') { return 'kept-format'; }
    if (wipeKeep(d)) { d.saveFormat = SAVE_FORMAT; return 'kept'; }
    return 'wiped';
  }

  /* ═════════════════ v116 — 선수 이름 복구 (한국 세이브 · 1회) ═════════════════
     호진님 제보: "선수 이름이 갑자기 2글자(외자+성)로 이상하게 바뀐다" — 명부에 '양 안'·'빈 윤'·'현 차'.
     원인은 data.js randName 의 한국 판정(SR === SURNAME)이 v108 국가 복귀 때 복사본을 받아 깨진 것.
     이미 저장된 '이름 성'(예: '태양 윤')을 '성+이름'('윤태양')으로 되돌린다 — 명부·벤치·유소년·
     2군·이적 매물·스탯·기록·명전·폼 드라마처럼 이름이 복사돼 들어간 곳까지 한 번에 훑는다.
     대화·설명 문장은 '두글자 공백 한글자' 전체가 일치할 때만 바꾸므로 문장은 건드리지 않고,
     유저가 직접 지은 구단명(d.club)·로그(d.log)는 아예 제외한다. */
  var NAME_FIX_HITS = 0;
  function fixKrNames(d) {
    if (!d || typeof d !== 'object') { return 0; }
    if (String(d.country || 'KR').toUpperCase() !== 'KR') { return 0; }
    if (Number(d.nameFix) >= 116) { return 0; }
    var hits = 0, REP = /^([가-힣]{2}) ([가-힣])$/;
    function rep(s) {
      var m = REP.exec(String(s));
      if (!m) { return s; }
      hits++;
      return m[2] + m[1];
    }
    (function walk(o, depth) {
      if (!o || typeof o !== 'object' || depth > 14) { return; }
      for (var k in o) {
        if (!Object.prototype.hasOwnProperty.call(o, k)) { continue; }
        var v = o[k];
        if (typeof v === 'string') { o[k] = rep(v); }
        else if (v && typeof v === 'object' && !(depth === 0 && (k === 'club' || k === 'log'))) { walk(v, depth + 1); }
      }
    })(d, 0);
    d.nameFix = 116;
    NAME_FIX_HITS = hits;
    return hits;
  }

  function load() {
    try {
      var raw = localStorage.getItem(slotKeyOf(ACTIVE_SLOT));
      if (!raw) { return null; }
      var d = JSON.parse(raw);
      /* v90 [B-03] — 구세이브 검사(d.v !== 3..7)는 상위 버전 세이브를 통째로 버렸다.
         이제 v3 이상 숫자면 읽고, 알 수 없는 필드는 각 보정 함수가 채운다(미래 버전 세이브 소실 방지). */
      if (!d || typeof d.v !== 'number' || d.v < 3 || !d.squad || !d.lineup || !d.club) { return null; }
      /* v108 — 세이브의 시작 국가로 리그·이름 풀을 먼저 맞춘다(아래 표·대진표 검사가 이 팀 목록을 읽는다).
         country 필드가 없는 v107 이하 세이브는 KR 로 읽혀 기존 한국 리그가 그대로 유지된다. */
      if (DS.Country) { DS.Country.use(DS.Country.ensure(d), { silent: true }); }
      /* v116 — 이름 복구(한국 세이브 한정, 1회). v108 이후 새로 만들어진 선수가
         '태양 윤' 처럼 '이름 성' 으로 저장돼(아래 randName 주석 참고) 명부·기록·전당·스탯까지
         '양 윤' 으로 잘려 보이던 것을 '윤태양' 으로 돌린다. country 가 KR 이 아니면 건드리지 않는다. */
      fixKrNames(d);
      /* v104 — 구세대 세이브 정리(한 번만). 삭제되면 키를 지우고 새 게임 경로로 보낸다 */
      var wv = wipeCheck(d);
      if (wv === 'wiped') {
        try { localStorage.removeItem(slotKeyOf(ACTIVE_SLOT)); } catch (eWipe) { /* 사생활 보호 모드 등 — 무시 */ }
        global.__DS_WIPED = 1;
        return null;
      }
      /* v90 [B-10] — 금화가 NaN/음수로 굳은 세이브는 기본값으로 되살린다 */
      if (typeof d.money !== 'number' || !isFinite(d.money)) { d.money = 7200; }
      d.money = Math.max(0, Math.round(d.money));
      /* v26 — 게임 이름 변경(도트싸커 → 꼬마일레븐 FC). 구단명을 직접 바꾼 세이브는 그대로 두고,
         손대지 않은 옛 기본값 '도트 유나이티드'만 새 기본값으로 옮긴다(세이브 키·진행은 그대로). */
      if (d.club.name === '도트 유나이티드') { d.club.name = '꼬마일레븐 FC'; }
      /* 같은 이유로 옛 기본값으로 저장된 최근 경기·결과서의 홈팀 표기도 함께 옮긴다 */
      if (d.lastResult) {
        if (d.lastResult.homeName === '도트 유나이티드') { d.lastResult.homeName = '꼬마일레븐 FC'; }
        if (d.lastResult.homeShort === '도트') { d.lastResult.homeShort = '꼬마일레븐'; }
      }
      if (d.lastReport) {
        if (d.lastReport.homeName === '도트 유나이티드') { d.lastReport.homeName = '꼬마일레븐 FC'; }
        if (d.lastReport.homeShort === '도트') { d.lastReport.homeShort = '꼬마일레븐'; }
        if (d.lastReport.stadium === '도트 파크') { d.lastReport.stadium = '꼬마일레븐 파크'; }
      }
      /* v22 — 1부/2부 리그: division 필드가 없는 구버전 세이브는 1부 유지로 안전 처리 */
      if (!d.divs || typeof d.divs !== 'object') { d.divs = {}; }
      DIV_OVERRIDE = d.divs;
      if (!d.log) { d.log = []; }
      /* v24 — 기존 세이브에는 PvP 전적이 없다: 기본값으로 채운다(리그·세이브 호환 유지) */
      ensurePvp(d);
      /* v107 — 감독 트리/시즌 MP·스킨·프레스티지·월드컵·광장 상태 */
      if (DS.V107) { DS.V107.ensure(d); }
      if (d.division !== 1 && d.division !== 2) {
        d.division = 1;
        d.migrated22 = 1;
        /* 1부는 20팀 정원 — 우리 구단이 들어가므로 가장 약한 1부 구단 하나를 2부로 내린다 */
        var weakD1 = DS.teamsOf(1).slice().sort(function (a, b) { return a.strength - b.strength; })[0];
        if (weakD1) { d.divs[weakD1.id] = 2; }
        d.log.push('S' + (d.season || 1) + ' 1·2부 리그 도입 — 기존 구단은 1부로 이어받고 ' + (weakD1 ? weakD1.name + '은(는) 2부로' : ''));
      }
      /* v23 — 리그 정원 정리: 우리 디비전은 AI 19팀 + me = 20팀, 반대 리그는 20팀 (각 38라운드).
         v22에서 2부에 AI 20팀이 있어 21팀·42라운드가 되고 1라운드가 부전승이던 세이브를 여기서 바로잡는다. */
      normalizeDivs(d);
      if (!tableFits(d.table, d.division)) {
        d.table = makeTable(d.division, true);
        d.round = 0;
        d.seasonOver = false;
        d.seasonReview = null;
        d.log.push('S' + (d.season || 1) + ' ' + d.division + '부 리그 20팀 38라운드로 리그 재편');
      }
      /* v15 — 깨진 대진표(팀 중복/누락·라운드 수 오류)는 표준 라운드 로빈으로 재생성 */
      if (!d.fixtures || !d.fixtures.length) {
        d.fixtures = makeFixtures(d.division, true);
        d.round = 0; d.seasonOver = false;
      } else if (d.fixtures.length !== 38 || !fixturesValid(d.fixtures, d.division, true)) {
        var badR = d.fixtures.length;
        d.fixtures = makeFixtures(d.division, true);
        d.round = 0;
        d.seasonOver = false;
        d.seasonReview = null;
        d.fixtureFixed = 1;
        d.log.push('S' + (d.season || 1) + ' ' + d.division + '부 ' + badR + '라운드 대진표 → 38라운드로 자동 복구');
      }
      /* 반대 리그(1부↔2부) 표·대진표 — 관전·순위표 탭용. 없으면 새로 만든다 */
      if (!d.otherTable || d.otherTable.length !== divTeams(3 - d.division).length) {
        d.otherTable = makeTable(3 - d.division, false);
      }
      if (!d.otherFixtures || !fixturesValid(d.otherFixtures, 3 - d.division, false)) {
        d.otherFixtures = makeFixtures(3 - d.division, false);
      }
      if (d.divView !== 1 && d.divView !== 2) { d.divView = d.division; }
      if (!('seasonReview' in d)) { d.seasonReview = null; }
      if (!DS.FORMATIONS[d.formation]) { d.formation = '4-2-3-1'; }
      if (padSquadTo18(d)) { d.bench = autoBench(d.squad, d.lineup); }
      if (!d.bench || d.bench.length < BENCH_SIZE) { d.bench = autoBench(d.squad, d.lineup); }
      if (!d.roles) { d.roles = {}; }
      if (!d.facilities) { d.facilities = { training: 0, medical: 0, shop: 0, fanclub: 0, cafe: 0 }; }
      if (!d.dex) { d.dex = { players: {}, emblems: {}, kits: {} }; }
      if (!d.totals) { d.totals = { matches: 0, wins: 0, draws: 0, losses: 0, goals: 0, conceded: 0 }; }
      if (!d.career) { d.career = []; }
      if (!d.combos) { d.combos = []; }
      if (!d.deck || !d.deck.length) { d.deck = DS.DEFAULT_DECK.slice(); }
      if (!d.uiMode) { d.uiMode = 'basic'; }
      if (typeof d.smatchTickets !== 'number') { d.smatchTickets = 3; }
      if (!d.transfer || !d.transfer.listings) { d.transfer = { round: -1, listings: [], myListings: [], sold: 0, bought: 0 }; }
      if (!d.transfer.myListings) { d.transfer.myListings = []; }
      /* v23 — 기존 세이브의 매물도 롤이 비어 있으면 포지션·등급에 맞춰 보정 */
      var mk0;
      for (i2 = 0; i2 < d.transfer.listings.length; i2++) {
        mk0 = d.transfer.listings[i2];
        if (mk0 && mk0.player && !mk0.player.role) { mk0.player.role = DS.pickRoleFor(mk0.player); }
      }
      if (!d.youth || !d.youth.intake) { d.youth = { intake: [], intakeRound: -1, coachTarget: null, coachPos: null, promoted: 0, promoN: 0, promoSeason: 0, gradLog: [] }; }
      /* v54 — 유소년 승격 제한·졸업 매각 필드 보장 */
      if (d.youth && typeof d.youth.promoN !== 'number') { d.youth.promoN = 0; }
      if (d.youth && typeof d.youth.promoSeason !== 'number') { d.youth.promoSeason = 0; }
      if (d.youth && !Array.isArray(d.youth.gradLog)) { d.youth.gradLog = []; }
      /* v56 — 졸업 결정 대기 목록(자동 매각 대신 유저가 고른다) */
      if (d.youth && !Array.isArray(d.youth.gradAsk)) { d.youth.gradAsk = []; }
      /* v23 — 2군 · 나이 · 유소년 출신 표식 마이그레이션 */
      if (!d.reserve || !d.reserve.ids) { d.reserve = { ids: [], log: [], last: null, played: 0 }; }
      if (!d.reserve.log) { d.reserve.log = []; }
      if (!d.ageNotices) { d.ageNotices = []; }
      var yk;
      for (i2 = 0; i2 < d.youth.intake.length; i2++) {
        yk = d.youth.intake[i2];
        if (!yk) { continue; }
        yk.originYouth = true;
        if (typeof yk.age !== 'number') { yk.age = 16; }
        /* v26c — 예전 세이브의 아카데미/후보는 등급과 잠재가 따로 굴러 있었다.
           미승격 후보만 잠재 구간에 맞춰 등급을 정합한다(1군 승격·성장한 선수는 그대로). */
        if (typeof yk.pot === 'number' && DS.youthRarityForPot) {
          yk.rarity = DS.youthRarityForPot(yk.pot);
          yk.potTier = DS.youthPotTier(yk.pot).key;
        }
      }
      if (!d.expLog) { d.expLog = []; }
      /* v21b ⑥ — 기존 세이브: 이미 경기를 치른 구단에는 가이드를 접어 둔다 */
      if (!d.guide) { d.guide = { done: {}, open: true, hidden: !!(d.totals && d.totals.matches > 0) }; }
      if (!d.guide.done) { d.guide.done = {}; }
      /* v38 — 커스텀 전술 · 코치마크 · 최근 경기 흐름. 옛 세이브는 필드가 없으니 기본값으로 보정한다.
         이미 경기를 치른 구단(또는 가이드를 본 구단)은 튜토리얼을 다시 띄우지 않는다. */
      if (!d.ctac || typeof d.ctac !== 'object') { d.ctac = { line: 50, press: 50, wide: 50 }; }
      var ck2;
      for (ck2 in { line: 1, press: 1, wide: 1 }) {
        if (typeof d.ctac[ck2] !== 'number' || isNaN(d.ctac[ck2])) { d.ctac[ck2] = 50; }
        d.ctac[ck2] = Math.max(0, Math.min(100, Math.round(d.ctac[ck2])));
      }
      if (!d.ctacSave || typeof d.ctacSave !== 'object') { d.ctacSave = null; }
      else {
        d.ctacSave = {
          line: Math.max(0, Math.min(100, Math.round(d.ctacSave.line || 0))),
          press: Math.max(0, Math.min(100, Math.round(d.ctacSave.press || 0))),
          wide: Math.max(0, Math.min(100, Math.round(d.ctacSave.wide || 0)))
        };
      }
      /* v94 — 전술 프리셋 3칸(감독 편의 패스). 옛 세이브는 1번 칸만 채운 3칸 배열로 보정한다 */
      if (!Array.isArray(d.ctacSaves) || d.ctacSaves.length !== 3) { d.ctacSaves = [d.ctacSave || null, null, null]; }
      if (!d.ctacSaves[0] && d.ctacSave) { d.ctacSaves[0] = d.ctacSave; }
      if (!d.tut || typeof d.tut !== 'object') { d.tut = { done: !!(d.totals && d.totals.matches > 0), step: 0, runs: 0 }; }
      if (typeof d.tut.done !== 'boolean') { d.tut.done = !!(d.totals && d.totals.matches > 0); }
      /* v89 — 구단 비서 상태 보정. 옛 세이브(이미 경기를 치른 구단)는 첫 브리핑을 접어 둔다. */
      if (!d.secretary || typeof d.secretary !== 'object') { d.secretary = defaultSecretary(); }
      if (!Array.isArray(d.secretary.unlocked)) { d.secretary.unlocked = secBasicIds(); }
      /* v122 — 기본 비서는 모두 무료 해금. 예전 기본 비서(한하늘) 선택은 그대로 둔다 */
      var _bi = secBasicIds(), _bj;
      for (_bj = 0; _bj < _bi.length; _bj++) {
        if (d.secretary.unlocked.indexOf(_bi[_bj]) < 0) { d.secretary.unlocked.unshift(_bi[_bj]); }
      }
      if (d.secretary.unlocked.indexOf(DS.SECRETARY_DEFAULT || 'sec_junho') < 0) { d.secretary.unlocked.unshift(DS.SECRETARY_DEFAULT || 'sec_junho'); }
      /* v122 — 한하늘 스페셜 승격: 예전 기본 비서로 그녀를 모시던 세이브는 자동 해금해 선택을 잃지 않게 */
      if (d.secretary.id === 'sec_haneul' && d.secretary.unlocked.indexOf('sec_haneul') < 0) { d.secretary.unlocked.unshift('sec_haneul'); }
      if (!d.secretary.id || d.secretary.unlocked.indexOf(d.secretary.id) < 0) { d.secretary.id = DS.SECRETARY_DEFAULT || 'sec_junho'; }
      if (!d.secretary.tut || typeof d.secretary.tut !== 'object') {
        d.secretary.tut = { done: !!(d.totals && d.totals.matches > 0), step: 0, runs: 0 };
      }
      if (typeof d.secretary.tut.done !== 'boolean') { d.secretary.tut.done = !!(d.totals && d.totals.matches > 0); }
      /* v91 — 창단식: 경기를 치렀거나 구단명·유니폼·엠블럼을 이미 바꾼 세이브는 건너뛴다
         (secretary 필드가 통째로 없는 옛 세이브도 위에서 기본값이 되므로 found!==true 로 판정) */
      if (d.secretary.found !== true) {
        d.secretary.found = !!(d.totals && d.totals.matches > 0) ||
          !!(d.club && ((d.club.name && d.club.name !== '꼬마일레븐 FC') ||
            (d.club.emblem && d.club.emblem !== 'bolt') ||
            (d.club.kit && d.club.kit.shirt && d.club.kit.shirt !== '#c8432f')));
      }
      if (typeof d.secretary.brief !== 'number') { d.secretary.brief = -1; }
      if (typeof d.secretary.hide !== 'number') { d.secretary.hide = -1; }
      if (!d.form || !d.form.length) { d.form = []; }
      /* v41 — FA컵 · 시즌 기록 · 명예의 전당 · 보드진 목표 · S매치 · 라커룸 이벤트 기본값 보정 */
      ensureCupFields(d);
      if (!d.stats || typeof d.stats !== 'object' || !d.stats.by || d.stats.season !== d.season) {
        d.stats = { season: d.season, by: {} };
      }
      if (!Array.isArray(d.hof)) { d.hof = []; }
      if (!Array.isArray(d.boardGoals)) { d.boardGoals = []; }
      if (typeof d.boardSeason !== 'number') { d.boardSeason = 0; }
      if (!d.sMatch || typeof d.sMatch !== 'object') { d.sMatch = defaultSMatch(); }
      if (!d.events || typeof d.events !== 'object') { d.events = { lastRound: -1, pending: null, log: [] }; }
      if (!Array.isArray(d.events.log)) { d.events.log = []; }
      if (typeof d.events.lastRound !== 'number') { d.events.lastRound = -1; }
      if (d.events.pending && !eventDef(d.events.pending)) { d.events.pending = null; }
      /* v42 — 명성·각성·패시브·감독 스킬·숙련도·코치·타워·연구소·스폰서·멘토링·오디션 기본값 보정 */
      ensureV42(d);
      /* v44 — 숙적·U-18 리그·미션·레이스 기본값 (없으면 채우기만, 진행은 그대로) */
      ensureV44(d);
      /* v113 — 주간 디비전 필드 보장(없으면 기본값) · 이미 지난 주는 여기서 정산 표시만 예약한다 */
      if (DS.V113) { DS.V113.ensure(d); }
      /* v46 — 옛 세이브 호환: U-18 리그를 아직 한 경기도 치르지 않았고 등록도 비어 있으면
         아카데미 유망주를 자동 등록한다. 이미 진행 중이던 세이브(등록 있음·경기 있음)는 건드리지 않고,
         autoReg 표식으로 두 번 보정하지 않는다(유저가 전원 대기로 돌린 선택도 보존). */
      if (d.reserve && typeof d.reserve.autoReg !== 'number') { d.reserve.autoReg = 0; }
      if (d.reserve && !d.reserve.autoReg) {
        d.reserve.autoReg = 1;
        if (d.youth && d.youth.intake && d.youth.intake.length && !(d.reserve.played > 0) && !(d.reserve.ids || []).length) {
          var autoIds = [], ai2;
          for (ai2 = 0; ai2 < d.youth.intake.length; ai2++) {
            if (d.youth.intake[ai2] && d.youth.intake[ai2].id) { autoIds.push(d.youth.intake[ai2].id); }
          }
          d.reserve.ids = autoIds;
          if (!d.log) { d.log = []; }
          if (autoIds.length) { d.log.push('v46 유소년 ' + autoIds.length + '명 U-18 자동 출전 등록 (옛 세이브 보정)'); }
        }
      }
      if (!d.form.length && d.totals && d.totals.matches > 0 && d.tut.done === false) { d.tut.done = true; }
      var i2;
      var potFixed = 0;
      for (i2 = 0; i2 < d.squad.length; i2++) {
        var sq0 = d.squad[i2];
        if (typeof sq0.exp !== 'number') { sq0.exp = 0; }
        if (typeof sq0.expTotal !== 'number') { sq0.expTotal = sq0.exp || 0; }
        if (typeof sq0.dev !== 'number') { sq0.dev = 0; }
        /* v39 — 소수 성장 잔량 필드 (옛 세이브 0 보상) */
        if (typeof sq0.fs !== 'number' || !isFinite(sq0.fs)) { sq0.fs = 0; }
        if (typeof sq0.ft !== 'number' || !isFinite(sq0.ft)) { sq0.ft = 0; }
        if (typeof sq0.fp !== 'number' || !isFinite(sq0.fp)) { sq0.fp = 0; }
        if (typeof sq0.level !== 'number') { sq0.level = 0; }
        /* v41 — 재임 시즌 수 · 최고 OVR · 입단 시즌 · 수상 이력 */
        if (typeof sq0.years !== 'number') { sq0.years = 0; }
        if (typeof sq0.ovrMax !== 'number') { sq0.ovrMax = 0; }
        if (typeof sq0.fromSeason !== 'number') { sq0.fromSeason = d.season || 1; }
        if (!Array.isArray(sq0.awardList)) { sq0.awardList = []; }
        if (typeof sq0.pot !== 'number') { DS.fitPot(sq0, Math.min(95, Math.max(60, DS.ratingOf(sq0) + 8))); }
        else if (DS.normalizePot(sq0)) { potFixed = (potFixed || 0) + 1; }
        if (!sq0.lock || !DS.LOCK_FX[sq0.lock]) { sq0.lock = DS.LOCKER[i2 % (DS.LOCKER.length || 7)].key; }
      }
      /* v109 — 국가대표 상태·성향 7종 재배분(옛 4종에 몰린 세이브만, 1회) */
      if (DS.V109) { DS.V109.ensureState(d); DS.V109.normalizeLocks(d); }
      /* v39 — 잠재 하한(등급별 70/74/80/86)보다 낮던 옛 세이브 선수를 정리한다 */
      if (potFixed) {
        d.potFixed39 = potFixed;
        if (!d.log) { d.log = []; }
        d.log.push('v39 잠재 하한 보정 — ' + potFixed + '명');
      }
      if (d.youth && d.youth.intake) {
        for (i2 = 0; i2 < d.youth.intake.length; i2++) {
          if (d.youth.intake[i2] && typeof d.youth.intake[i2].dev !== 'number') { d.youth.intake[i2].dev = 0; }
          if (d.youth.intake[i2] && !d.youth.intake[i2].lock) { d.youth.intake[i2].lock = DS.LOCKER[i2 % (DS.LOCKER.length || 7)].key; }
        }
      }
      if (typeof d.smatchStreak !== 'number') { d.smatchStreak = 0; }
      if (typeof d.restRound !== 'number') { d.restRound = -1; }
      if (typeof d.condition !== 'number') { d.condition = 100; }
      if (typeof d.morale !== 'number') { d.morale = 66; }
      /* v106 — 기본 스폰서 삭제: 옛 세이브에 남은 id('kimbap' 등)는 읽지 않고 비운다 */
      if (d.sponsor && !DS.sponsorOf(d.sponsor)) { d.sponsor = null; }
      if (!d.sponsor) { d.sponsor = null; }
      /* v106 — 개인 체력: 옛 세이브는 그 세이브의 팀 체력을 각 선수의 체력으로 나눠 준다 */
      (function (d0) {
        var q;
        for (q = 0; q < d0.squad.length; q++) {
          var sp = d0.squad[q];
          if (!sp) { continue; }
          if (typeof sp.cond !== 'number' || !isFinite(sp.cond)) {
            sp.cond = clamp(typeof d0.condition === 'number' ? d0.condition : 100, 12, 100);
          }
          sp.cond = clamp(Math.round(sp.cond), 8, 100);
        }
      })(d);
      if (!d.scoutCandidates) { d.scoutCandidates = []; }
      if (typeof d.scoutPity !== 'number') { d.scoutPity = 0; }
      /* v5: 감독(매니저) — 기본 감독 1명 지급 */
      if (!d.managers || !d.managers.length) { d.managers = ['m01']; }
      if (!d.manager || d.managers.indexOf(d.manager) < 0) { d.manager = d.managers[0]; }
      /* v117 — 감독 고유 포메이션 3개 밖의 대형(구세이브·감독 교체 전 값)이면 감독 대형으로 맞춘다.
         변형(-D·-W·-S)이면 같은 가족이 감독 대형에 있을 때 그 가족으로, 아니면 그 감독의 주력으로.
         선발 11명은 재배치하고, 숙련도(formExp)는 한 줄도 건드리지 않는다. */
      if (DS.mgrFormationOf && d.squad && d.lineup) {
        var fLoad = DS.mgrFormationOf(DS.managerOf(d.manager), d.formation);
        if (fLoad && fLoad !== d.formation) {
          var fOld = d.formation;
          d.formation = fLoad;
          /* 강제로 대형이 바뀐 1회성 이전이라, 새 슬롯에 **가장 잘 맞는 11명**으로 다시 짠다
             (적성 경고를 안고 첫 경기를 치르지 않게). 이후 플레이어가 짠 선발은 늘 그대로 둔다. */
          d.lineup = autoLineup(d.squad, fLoad);
          d.bench = autoBench(d.squad, d.lineup);
          d.formationFix = 117;
          if (d.log && d.log.length < 400) {
            d.log.push('S' + (d.season || 1) + ' 감독 고유 포메이션 3개 적용 — ' + fOld + ' → ' +
              (DS.FORMATIONS[fLoad] ? (DS.FORMATIONS[fLoad].name || fLoad) : fLoad) + ' (선발 재배치)');
          }
        }
      }
      if (!d.mgrCand) { d.mgrCand = []; }
      /* v2 → v3 포지션 마이그레이션 */
      var i;
      for (i = 0; i < d.squad.length; i++) {
        var p = d.squad[i];
        if (p.pos === 'DF') { p.pos = 'CB'; }
        else if (p.pos === 'MF') { p.pos = 'CM'; }
        else if (p.pos === 'FW') { p.pos = 'ST'; }
        if (!p.pic) { p.pic = 0; }
        if (!p.lock) { p.lock = DS.LOCKER[i % (DS.LOCKER.length || 7)].key; }
        /* v13: 주발 — 기존 선수는 id/이름 시드로 결정적 배정 + 좌우 적성 재보정 */
        DS.ensureFoot(p);
        /* 이전 세이브의 좌우 적성 순서도 주발에 맞게 정돈 (반대쪽만 내림, 되돌려도 같은 값) */
        /* v51 — 방금 바꾼 포지션(keep)의 적성은 주발 규칙으로 되돌리지 않는다 */
        if (p.apt) { DS.enforceFootOrder(p.apt, p.foot, p.pos); }
      }
      if (d.scoutCandidates && d.scoutCandidates.length) {
        for (i = 0; i < d.scoutCandidates.length; i++) { DS.ensureFoot(d.scoutCandidates[i]); }
      }
      /* v84 — 터치라인 지시(성향·압박·라인·공격 루트) 기본값 보정.
         유저가 마지막으로 고른 지시를 세이브에 남겨 다음 경기 킥오프에도 그대로 쓴다. */
      if (!d.touch || typeof d.touch !== 'object') {
        d.touch = { mentality: 'balanced', pressing: 'normal', line: 'standard', focus: 'balance' };
      } else {
        if (!d.touch.mentality) { d.touch.mentality = 'balanced'; }
        if (!d.touch.pressing) { d.touch.pressing = 'normal'; }
        if (!d.touch.line) { d.touch.line = 'standard'; }
        if (!d.touch.focus) { d.touch.focus = 'balance'; }
      }
      /* ═════ v84 — 올라운더 1회 보정 ═════
         옛 세이브에도 올라운더를 한 명은 써볼 수 있게, 스쿼드에 올라운더가 하나도 없고
         아직 보정한 적이 없으면 벤치/로테이션에서 2명(수비형·공격형)을 올라운더로 바꾼다.
         (이미 올라운더가 있거나 플래그가 켜져 있으면 다시 손대지 않는다) */
      if (!d.allRoundMig) {
        var hasAR = false, ai;
        for (ai = 0; ai < d.squad.length; ai++) { if (d.squad[ai] && d.squad[ai].allRounder) { hasAR = true; break; } }
        if (!hasAR) {
          var pickAR = function (group) {
            var j, q, best = null;
            for (j = 0; j < d.squad.length; j++) {
              q = d.squad[j];
              if (!q || q.allRounder || DS.isGK(q)) { continue; }
              if ((d.lineup || []).indexOf(q.id) >= 0) { continue; }   /* 선발은 건드리지 않는다 */
              if (q.age > 30) { continue; }
              var g = DS.posGroup(q.pos);
              if (group === 'def' && g !== 'DF' && g !== 'MF') { continue; }
              if (group === 'atk' && g !== 'FW' && g !== 'MF') { continue; }
              if (!best || q.age < best.age) { best = q; }
            }
            return best;
          };
          var ar1 = pickAR('def'), ar2 = pickAR('atk');
          if (ar1) { DS.applyAllRounder(ar1, 'def'); }
          if (ar2 && ar2 !== ar1) { DS.applyAllRounder(ar2, 'atk'); }
        }
        d.allRoundMig = 1;
      }
      /* v4: 선발 11 + 벤치 5 = 16명의 일러스트(p01~p32) 중복 제거 */
      DS.assignUniquePics(d.squad);
      if (d.scoutCandidates && d.scoutCandidates.length) { DS.assignUniquePics(d.scoutCandidates); }
      if (!d.homeFormation) { d.homeFormation = d.formation; }
      /* v60 — 100시즌 장기 순환 상태(계약·연대기·결번·클럽 월드컵)를 옛 세이브에도 보정.
         계약은 '지금 시즌부터 3년' 으로 잡아 진행 중인 판을 끊지 않는다. */
      ensureLong(d);
      d.v = 6;
      return d;
    } catch (e) { global.__DS_LOAD_ERR = String((e && e.stack) || e); return null; }
  }

  /* ═════════════════  조회 ═════════════════ */
  /* ═════════════════ v100b — 리그 전체 얼굴 장부(faceBook) ═════════════════
     v100까지는 DS.assignUniquePics 가 넘긴 목록(우리 18명 등) 안에서만 중복을 봤기 때문에,
     우리 1·2군과 유소년·이적시장·상대 구단 선수끼리 같은 얼굴이 뜨는 일이 있었다.
     v100b는 **우리 구단 + 리그 39개 구단의 얼굴을 한 장부에 예약**해 두고,
     모든 생성 경로가 이미 쓰인 pic 을 피해서 배정한다(700종 = 필드 620 · GK 80 — 여유 충분).
     · S.faceBook = { v:1, season:N, teams:{ [clubId]: { gk:pic, field:[10 pics] } } }
     · 시즌이 바뀌면 장부를 다시 훑어, 겹치지 않는 기존 배정은 그대로 두고(구단 연속성)
       새로 들어온 구단만 예약한다. */
  function marketPlayersOf(t) {
    var out = [], i, L;
    t = t || (S && S.transfer);
    if (!t || !t.listings) { return out; }
    for (i = 0; i < t.listings.length; i++) {
      L = t.listings[i];
      if (L && L.player) { out.push(L.player); }
    }
    return out;
  }
  function faceBookRoot() {
    if (!S) { return { v: 1, season: 0, teams: {} }; }
    if (!S.faceBook || typeof S.faceBook !== 'object') { S.faceBook = { v: 1, season: 0, teams: {} }; }
    if (!S.faceBook.teams || typeof S.faceBook.teams !== 'object') { S.faceBook.teams = {}; }
    S.faceBook.v = 1;
    return S.faceBook;
  }
  function faceBookAdd(book, used) {
    if (!book) { return; }
    if (typeof book.gk === 'number') { used[book.gk] = 1; }
    var i, f = book.field || [];
    for (i = 0; i < f.length; i++) { if (typeof f[i] === 'number') { used[f[i]] = 1; } }
  }
  /* 상태 전체(우리 1·2군 · 유소년 · 이적시장 · 스카우트 · 리그 구단 장부)의 사용 중 pic 집합 */
  function faceUsedPics(opts) {
    opts = opts || {};
    var used = {}, j, id, root;
    function eat(arr) {
      if (!arr) { return; }
      for (j = 0; j < arr.length; j++) {
        var q = arr[j];
        if (!q || typeof q.pic !== 'number' || !q.pic) { continue; }
        if (opts.skipList && opts.skipList.indexOf(q) >= 0) { continue; }
        used[q.pic] = 1;
      }
    }
    if (S) {
      eat(S.squad);
      if (S.youth) { eat(S.youth.intake); eat(S.youth.gradAsk); }
      eat(S.scoutCandidates);
      eat(marketPlayersOf());
      if (!opts.skipBook) {
        root = faceBookRoot();
        for (id in root.teams) {
          if (!root.teams.hasOwnProperty(id)) { continue; }
          if (opts.exceptTeam && id === opts.exceptTeam) { continue; }
          faceBookAdd(root.teams[id], used);
        }
      }
    }
    return used;
  }
  /* 리그 39개 구단의 시즌 얼굴 장부 — 없거나 시즌이 바뀌었으면 새로 예약한다 */
  function faceBookHousekeeping() {
    var root = faceBookRoot();
    var clubs = DS.TEAMS || [], season = (S && S.season) || 1, i, k, need = (root.season !== season);
    if (!need) {
      for (i = 0; i < clubs.length; i++) { if (!root.teams[clubs[i].id]) { need = true; break; } }
    }
    if (!need) { return root; }
    var old = root.teams, teams = {};
    var used = faceUsedPics({ skipBook: true });   /* 우리 팀·유소년·이적시장·스카우트 얼굴은 건드리지 않는다 */
    for (i = 0; i < clubs.length; i++) {
      var c = clubs[i], keep = old[c.id], ok = false;
      if (keep && typeof keep.gk === 'number' && keep.field && keep.field.length >= 10) {
        ok = !used[keep.gk];
        for (k = 0; k < keep.field.length && ok; k++) { if (used[keep.field[k]]) { ok = false; } }
      }
      if (ok) { teams[c.id] = keep; faceBookAdd(keep, used); continue; }
      var gk = DS.freeFacePicks('GK', used, 1), fld = DS.freeFacePicks('CM', used, 10);
      if (gk.length === 1 && fld.length === 10) { teams[c.id] = { gk: gk[0], field: fld }; }
    }
    root.season = season;
    root.teams = teams;
    return root;
  }
  /* 상대 스쿼드 얼굴 — 리그 구단은 시즌 장부의 번호를 그대로 쓰고(같은 구단 = 같은 얼굴),
     리그 밖 게스트(FA컵 첫 상대·대륙·CWC·타워·PvP)는 이번 스쿼드 안에서도 겹치지 않게 새로 뽑는다. */
  function applyAwayFaces(list, team) {
    if (!list || !list.length) { return list; }
    faceBookHousekeeping();
    var root = faceBookRoot(), id = (team && team.id) || '', book = id ? root.teams[id] : null;
    var i, p, fi = 0;
    if (book && typeof book.gk === 'number' && book.field && book.field.length >= 10) {
      for (i = 0; i < list.length; i++) {
        p = list[i];
        if (!p) { continue; }
        if (p.pos === 'GK') { p.pic = book.gk; }
        else { p.pic = book.field[fi % book.field.length]; fi++; }
      }
      return list;
    }
    DS.assignGlobalUniquePics(list, faceUsedPics());
    return list;
  }
  /* 이적시장 매물 — 시드로 뽑은 선수를 그대로 두고 얼굴만 전역 고유로 다시 배정한다 */
  function freshMarketListings(count, seed, opts) {
    var list = DS.makeMarketListings(count, seed, opts), players = [], i;
    for (i = 0; i < list.length; i++) { if (list[i] && list[i].player) { players.push(list[i].player); } }
    DS.assignGlobalUniquePics(players, faceUsedPics({ skipList: players }));
    return list;
  }
  /* 세이브 로드·부팅 시 한 번 — 장부를 깔고 기존 중복만 정리한다(겹치지 않는 얼굴은 그대로) */
  function normalizeFaces() {
    if (!S) { return; }
    faceBookHousekeeping();
    var root = faceBookRoot(), used = {}, id, i, k;
    for (id in root.teams) { if (root.teams.hasOwnProperty(id)) { faceBookAdd(root.teams[id], used); } }
    DS.assignGlobalUniquePics(S.squad, used);
    var lists = [];
    if (S.youth) { lists.push(S.youth.intake, S.youth.gradAsk); }
    lists.push(marketPlayersOf(), S.scoutCandidates);
    for (i = 0; i < lists.length; i++) {
      if (!Array.isArray(lists[i])) { continue; }
      var players = [];
      for (k = 0; k < lists[i].length; k++) { if (lists[i][k] && typeof lists[i][k].pic === 'number') { players.push(lists[i][k]); } }
      DS.assignGlobalUniquePics(players, used);
    }
  }

  /* 영입·후보가 리그 전체에서 같은 얼굴을 쓰지 않도록 */
  function ensureUniquePic(p) {
    if (!p) { return; }
    var used = faceUsedPics({ skipList: [p] });
    if (!p.pic || !DS.picAllowed(p.pos, p.pic) || used[p.pic]) {
      var free = DS.freeFacePicks(p.pos, used, 1);
      p.pic = free.length ? free[0] : DS.nextFreePic(S.squad, p.pos);
    }
  }

  function byId(id) {
    var i;
    if (!id) { return null; }
    for (i = 0; i < S.squad.length; i++) { if (S.squad[i].id === id) { return S.squad[i]; } }
    return EXTRA[id] || null;
  }
  function starters() {
    var out = [], i, p;
    for (i = 0; i < S.lineup.length; i++) { p = byId(S.lineup[i]); if (p) { out.push(p); } }
    return out;
  }
  function benchPlayers() {
    var out = [], i, p;
    for (i = 0; i < S.bench.length; i++) {
      p = byId(S.bench[i]);
      if (p && S.lineup.indexOf(p.id) < 0) { out.push(p); }
    }
    return out;
  }
  function backups() {
    var used = {}, i;
    for (i = 0; i < S.lineup.length; i++) { used[S.lineup[i]] = 1; }
    for (i = 0; i < S.bench.length; i++) { used[S.bench[i]] = 1; }
    return S.squad.filter(function (p) { return !used[p.id]; });
  }

  /* ═════════════════  v64 — 1군 주급(라운드당) ═════════════════
     주급은 등급이 아니라 순수 OVR 로 계산한다(DS.wageOf). 여기서는 '지금 1군'이 누구인지만
     정해서 합계를 낸다 — 선발 11 + 벤치 7 = 18명. 2군·유소년은 주급을 받지 않는다. */
  function wageSquad() {
    var out = starters(), bp = benchPlayers(), i;
    for (i = 0; i < bp.length && out.length < 18; i++) { out.push(bp[i]); }
    return out;
  }
  function wageBill() {
    return DS.totalWage(wageSquad());
  }

  /* ═════════════════  지표 ═════════════════ */
  function teamPower() {
    var f = DS.FORMATIONS[S.formation], sum = 0, n = 0, i, p, ov, apt;
    for (i = 0; i < f.slots.length; i++) {
      p = byId(S.lineup[i]);
      if (!p) { continue; }
      ov = DS.ratingOf(p);
      apt = p.apt[f.slots[i].pos] || 1;
      ov += (apt - 5) * 1.3;
      if (p.pos === f.slots[i].pos) { ov += 2; }
      if (f.slots[i].k && p.pos === f.slots[i].pos) { ov += 2; }
      if (p.role) { ov += 1; }
      sum += ov; n++;
    }
    var base = n ? sum / n : 40;
    var fx = mgrFx();
    return Math.round(base + (chemistry() - 55) / 12 + (fx.org || 0) * 0.35 + (mgrSync() ? 3 : 0));
  }

  /* v39c — 원정 스쿼드의 실제 평균 OVR(표시 strength와 맞춰야 하는 값) */
  function squadRawAvg(list) {
    var sum = 0, n = 0, i;
    for (i = 0; i < list.length; i++) { sum += DS.ratingOf(list[i]); n++; }
    return n ? sum / n : 0;
  }
  /* v39c — '실전 전력'(teamPower와 같은 기준: 적성·정포지션·키포지션·롤).
     원정 스쿼드를 표시 전력(team.strength)과 같은 잣대로 재기 위한 함수. */
  function squadPower(list, formationKey) {
    var f = DS.FORMATIONS[formationKey] || DS.FORMATIONS['4-4-2'], sum = 0, n = 0, i, p, sl, ov, apt;
    for (i = 0; i < list.length; i++) {
      sl = f.slots[i]; if (!sl) { continue; }
      p = list[i];
      ov = DS.ratingOf(p);
      apt = (p.apt && p.apt[sl.pos]) || 1;
      ov += (apt - 5) * 1.3;
      if (p.pos === sl.pos) { ov += 2; if (sl.k) { ov += 2; } }
      if (p.role) { ov += 1; }
      sum += ov; n++;
    }
    return n ? sum / n : 0;
  }

  function chemistry() {
    var f = DS.FORMATIONS[S.formation], st = starters(), i, p, apt, sum = 0, n = 0;
    for (i = 0; i < st.length; i++) {
      p = st[i];
      apt = p.apt[f.slots[i] ? f.slots[i].pos : p.pos] || 1;
      sum += apt * 10; n++;
    }
    var base = n ? sum / n : 40;
    /* v109 — 감독 성향까지 넣어 팀컬러 시너지(일치 ×1.5)를 조직력에 반영 */
    var syn = DS.lockSynergy(st, DS.V109 ? DS.V109.mgrLock(mgr()) : null), bonus = 0;
    for (i = 0; i < syn.length; i++) { bonus += syn[i].value; }
    var fx = mgrFx();
    return Math.round(clamp(base * 0.8 + 22 + bonus + (fx.org || 0) * 1.2 + (mgrSync() ? 2 : 0), 5, 99));
  }

  /* ═════════════════  감독 (Manager) ═════════════════ */
  function mgr() { return DS.managerOf(S.manager); }
  function mgrFx() { return DS.managerFx(mgr()); }
  function mgrSync() { return !!(S.formation && DS.mgrOwnsFormation(mgr(), S.formation)); }
  /* 주력(감독의 첫 번째 대형)에 서 있는가 — 감독실 [고유 포메이션 적용] 버튼용 */
  function mgrOnPrimary() { return !!(S.formation && S.formation === mgr().formation); }
  /* v60 — 감독 3축 칩(압박 스타일 · 주 공격 루트 · 변형 대형). 감독실·마이팀·클럽이 같은 함수를 쓴다. */
  function axisChipsHTML(m, cls) {
    var ax = DS.mgrAxes(m), i, a, chips = [];
    a = DS.pressStyleOf(ax.press);
    chips.push({ c: a.color, t: a.icon + ' ' + a.name, k: 'press' });
    a = DS.attackRouteOf(ax.route);
    chips.push({ c: a.color, t: a.icon + ' ' + a.name, k: 'route' });
    a = DS.shapeOf(ax.shape);
    chips.push({ c: '#6b7f8a', t: '🧩 ' + a.name, k: 'shape' });
    var h = '';
    for (i = 0; i < chips.length; i++) {
      h += '<span class="axchip ' + (cls || '') + ' k-' + chips[i].k + '" style="--ax:' + chips[i].c + '">' + esc(chips[i].t) + '</span>';
    }
    return '<span class="axchips">' + h + '</span>';
  }
  /* 추천 롤 · 추천 카드 한 줄 */
  function axisPickText(m) {
    var ax = DS.mgrAxes(m), i, rl = [], cd = [];
    for (i = 0; i < (ax.roles || []).length; i++) {
      var r = DS.roleOf(ax.roles[i]);
      if (r) { rl.push(r.name); }
    }
    for (i = 0; i < (ax.cards || []).length; i++) {
      var c = DS.cardOf(ax.cards[i]);
      if (c) { cd.push(c.name); }
    }
    return { roles: rl, cards: cd };
  }
  function managerHTML(cls) {
    var m = mgr(), i, t, tags = '';
    var picks = axisPickText(m);
    /* v117 — 감독은 대형 3개를 들고 있다. 좁은 strip 에서는 '주력 외 2' 로 짧게 */
    var trio = DS.managerFormations(m);
    var formTx = (cls === 'strip' && trio.length > 1) ? (trio[0] + ' 외 ' + (trio.length - 1)) : trio.join(' · ');
    for (i = 0; i < m.traits.length; i++) {
      t = DS.managerTrait(m.traits[i].k);
      tags += '<span class="mtag" style="background:' + t.color + '22;color:' + t.color + '">' + t.icon + ' ' + t.name + ' +' + m.traits[i].v + '</span>';
    }
    return '<div class="mgr ' + (cls || '') + '">' +
      '<span class="mgr-art"><img src="' + DS.Art.managerHead(m) + '" alt=""></span>' +
      '<span class="mgr-main"><span class="mgr-top"><b>' + esc(m.name) + ' 감독</b>' +
      '<span class="chip" style="background:' + DS.RARITY[m.rarity].color + '22;color:' + DS.RARITY[m.rarity].color + '">' + DS.RARITY[m.rarity].name + '</span></span>' +
      '<span class="mgr-sub">' + esc(DS.tacticStyle(m.tacticStyle).name) + ' · ' + esc(formTx) + ' · ' + esc(DS.shapeOf(DS.mgrAxes(m).shape).name) + (mgrSync() ? ' <em class="sync">시너지 ON</em>' : '') + '</span>' +
      axisChipsHTML(m, 'strip') +
      ((cls === 'club') ? '<span class="mgr-tags">' + tags + '</span>' : '') +
      ((cls === 'club') ? '<span class="mgr-grow">🎯 추천 롤 ' + esc(picks.roles.join('·')) + ' · 카드 ' + esc(picks.cards.join('·')) + '</span>' : '') +
      (cls === 'club' ? '<span class="mgr-grow">🌱 육성: ' + esc(DS.growthLine(m)) + '</span>' : '') +
      '</span>' +
      '</div>';
  }
  function pickMgrCandidates() {
    var pool = [], i, pick3;
    for (i = 0; i < DS.MANAGERS.length; i++) {
      if (S.managers.indexOf(DS.MANAGERS[i].id) < 0) { pool.push(DS.MANAGERS[i].id); }
    }
    pool = U.shuffle(pool);
    pick3 = pool.slice(0, 4);
    S.mgrCand = pick3;
  }

  function opponentTeam(id) {
    var i;
    for (i = 0; i < DS.TEAMS.length; i++) { if (DS.TEAMS[i].id === id) { return DS.TEAMS[i]; } }
    return DS.TEAMS[0];
  }
  /* ═════════════════  v88 — 전력의 '자'를 하나로 ═════════════════
     v87까지 엔진에는 우리 팀만 teamPower()(적성·정포지션·키포지션·롤·케미·감독 보정 포함)로,
     AI는 squadRawAvg()(보정 없음)로 들어가 매 경기 +12~13의 무상 이점이 생겼다.
     v88부터 경기 엔진의 원정 전력도 squadPower()(우리와 같은 잣대)로 계산한다.
     buildAwaySquad가 원정 스쿼드의 '평균 OVR'을 team.strength에 맞추므로,
     그 스쿼드의 실전 전력(squadPower)은 실측 39팀에서 strength + 7.7~8.6(평균 8.13)이 된다.
     화면에 보이는 상대 전력도 같은 자로 읽도록 AI_EFF_BONUS를 더해 표기한다. */
  var AI_EFF_BONUS = 8;
  /* v106 — 2부 AI 소폭 상향(초반 독주 완화). 표시 전력과 경기 엔진 스쿼드가 같은 값을 본다 */
  function div2K(team) {
    return (team && team.id && teamDiv(team.id) === 2) ? DS.V106.div2Boost : 0;
  }
  /* v107 — AI 동반 성장: 리그 구단만 시즌마다 보정된다(타워·대륙·PvP 는 자체 난이도 유지) */
  function aiScaleK(team) {
    if (!team || !team.id || !DS.V107) { return 0; }
    var i, hit = false;
    for (i = 0; i < DS.TEAMS.length; i++) { if (DS.TEAMS[i].id === team.id) { hit = true; break; } }
    if (!hit) { return 0; }
    return DS.V107.aiBonus(S);
  }
  function effPowOf(team) { return Math.round(((team && team.strength) || 60) + AI_EFF_BONUS + div2K(team) + aiScaleK(team)); }
  function strengthOf(id) {
    if (id === 'me') { return teamPower(); }
    return effPowOf(opponentTeam(id));
  }

  function currentOpponent() {
    if (S.round >= S.fixtures.length) { return null; }
    var pairs = S.fixtures[S.round], i;
    for (i = 0; i < pairs.length; i++) {
      if (pairs[i][0] === 'me') { return { id: pairs[i][1], home: true }; }
      if (pairs[i][1] === 'me') { return { id: pairs[i][0], home: false }; }
    }
    return null;
  }
  function nextOppStrength() {
    var o = currentOpponent();
    if (!o) { return 70 + AI_EFF_BONUS; }
    return effPowOf(opponentTeam(o.id));
  }

  /* 기대 득점(xG) */
  function xgEstimate(oppStr) {
    var f = DS.FORMATIONS[S.formation];
    var power = teamPower();
    var base = 1.45 + (power - (oppStr || nextOppStrength())) / 16;
    base += (f.metrics.tempo - 70) / 95 + (f.metrics.press - 70) / 190;
    base += (S.condition - 80) / 150;
    var syn = DS.lockSynergy(starters()), i;
    for (i = 0; i < syn.length; i++) {
      if (syn[i].key === 'fight' || syn[i].key === 'crea') { base += syn[i].value / 26; }
    }
    var fx = mgrFx();
    base += (fx.atk || 0) * 0.03 + (fx.shoot || 0) * 0.025 + (fx.org || 0) * 0.012 + (fx.jump || 0) * 0.008;
    if (mgrSync()) { base += 0.08; }
    return Math.round(clamp(base, 0.3, 3.8) * 10) / 10;
  }
  function xgAgainst(oppStr) {
    var f = DS.FORMATIONS[oppStr.formation || '4-4-2'];
    var o = (oppStr.strength || 60) + AI_EFF_BONUS + div2K(oppStr);   /* v88 — 상대도 squadPower 잣대 */
    var power = teamPower();
    var base = 1.5 + (o - power) / 18 - (f.metrics.press ? 0 : 0);
    var mine = DS.FORMATIONS[S.formation];
    base -= (mine.metrics.press - 70) / 260;
    var fx = mgrFx();
    base -= (fx.def || 0) * 0.03 + (fx.jump || 0) * 0.01;
    if (mgrSync()) { base -= 0.06; }
    return Math.round(clamp(base, 0.2, 3.6) * 10) / 10;
  }
  function pressLevel() {
    var f = DS.FORMATIONS[S.formation];
    var syn = DS.lockSynergy(starters()), i, dev = 0;
    for (i = 0; i < syn.length; i++) { if (syn[i].key === 'dev') { dev = syn[i].value; } }
    var fx = mgrFx();
    return Math.round(clamp(f.metrics.press + dev * 1.6 + (S.condition - 80) / 3 +
      (fx.press || 0) * 1.2 + (fx.speed || 0) * 0.4, 20, 99));
  }
  function staminaCost() {
    var f = DS.FORMATIONS[S.formation];
    return Math.round(clamp(f.metrics.press * 0.10 + f.metrics.tempo * 0.075 + 2, 5, 26));
  }

  /* ═════════════════  헤더 ═════════════════ */
  function paintEmblems(root) {
    var list = (root || document).querySelectorAll('canvas[data-emblem]'), i, c, parts;
    var mySkin = (S.v107 && S.v107.emb && DS.EMB_SKIN_STYLE && DS.EMB_SKIN_STYLE[S.v107.emb.on]) ? S.v107.emb.on : 'classic';
    for (i = 0; i < list.length; i++) {
      c = list[i];
      parts = (c.getAttribute('data-kit') || '#c8432f|#f0e6cc').split('|');
      /* v107 — 장착한 엠블럼 스킨은 '우리 구단 엠블럼'에만 적용한다(상대 엠블럼은 기본) */
      var emId = c.getAttribute('data-emblem') || '';
      DS.Art.emblemSkin = (mySkin !== 'classic' && emId === S.club.emblem) ? mySkin : 'classic';
      DS.Art.drawEmblem(c, emId, { shirt: parts[0], trim: parts[1] });
    }
    DS.Art.emblemSkin = 'classic';
  }

  /* v26 — 사운드 음소거 상태(버튼 표기용) */
  function sndMuted() {
    try { return !!(DS.Match && DS.Match.isMuted && DS.Match.isMuted()); } catch (e) { return false; }
  }
  function paintSndChip(root) {
    var list = (root || document).querySelectorAll('.tb-snd'), i, off = sndMuted();
    for (i = 0; i < list.length; i++) {
      list[i].innerHTML = off ? '🔇' : '🔊';
      list[i].classList.toggle('off', off);
      list[i].setAttribute('aria-label', off ? '소리 켜기' : '소리 끄기');
      list[i].setAttribute('title', off ? '소리 켜기' : '소리 끄기');
    }
  }

  /* ═════════════════  v79 — 관리자 모드 (구단 로고 5번 연속 터치로 ON/OFF)  ═════════════════
     호진님: "관리자 모드 만들어주고 거기에 스킵 만들어, 경기."
     · 기본 OFF. 세이브(S.admin)에 남아 새로고침해도 유지되고, 5번 더 터치하면 바로 꺼진다.
     · ON 이면 헤더에 '🔧 관리자' 배지, 경기 화면 상단 바와 홈 '다음 경기' 카드에 '⏭ 스킵' 버튼이 뜬다.
     · 스킵은 가짜 점수가 아니라 실제 엔진(js/match.js)을 90분 끝까지 돌린다 — 골·평점·폼·
       결과서·승점·FA컵 진출이 정상 경기와 꼭같이 처리된다. */
  var ADMIN_TAP_NEED = 5, ADMIN_TAP_WINDOW = 2600;
  function ensureAdmin() {
    if (!S.admin || typeof S.admin !== 'object') { S.admin = { on: false, taps: 0, at: 0 }; }
    if (typeof S.admin.on !== 'boolean') { S.admin.on = false; }
    if (typeof S.admin.taps !== 'number') { S.admin.taps = 0; }
    return S.admin;
  }
  function adminOn() { return !!ensureAdmin().on; }
  function applyAdminClass() {
    if (!document.body) { return; }
    document.body.classList.toggle('admin-on', adminOn());
  }
  function adminTap() {
    var a = ensureAdmin(), now = Date.now();
    if (!a.at || now - a.at > ADMIN_TAP_WINDOW) { a.taps = 0; }
    a.at = now;
    a.taps += 1;
    if (a.taps >= ADMIN_TAP_NEED) {
      a.taps = 0;
      a.on = !a.on;
      save();
      applyAdminClass();
      renderHeader();
      if (currentTab === 'home') { renderHome(); }
      /* v94 — 관리자 모드를 끄면 (관리자 전용) 상점도 같이 닫는다 */
      if (!a.on && DS.IAP && DS.IAP.close) { DS.IAP.close(); }
      toast(a.on ? '🔧 관리자 모드 ON — 경기 스킵이 열렸습니다' : '관리자 모드 OFF');
      return a.on;
    }
    if (a.taps >= 3) { toast('관리자 모드까지 ' + (ADMIN_TAP_NEED - a.taps) + '번'); }
    return a.on;
  }
  /* 관리자 모드 경기 스킵 — 엔진이 뜨는 순간을 기다렸다가 90분을 즉시 시뮬레이션한다 */
  function closeMatchOverlays() {
    var ov = document.getElementById('m-overlay');
    if (!ov) { return; }
    if (ov.classList.contains('on') && (ov.querySelector('.adv-panel') || ov.querySelector('.tut') ||
        ov.querySelector('.sub-panel') || ov.querySelector('.cond-panel'))) {
      ov.classList.remove('on');
      ov.innerHTML = '';
    }
  }
  function adminSkipWhenReady(n) {
    global.setTimeout(function () {
      if (!DS.Match) { return; }
      if (DS.Match.running && DS.Match.skipToEnd) {
        DS.Match.skipToEnd();
        closeMatchOverlays();
        return;
      }
      if (n < 30) { adminSkipWhenReady(n + 1); }
    }, n === 0 ? 120 : 70);
  }
  function adminSkipNext() {
    if (DS.Match && DS.Match.running && DS.Match.skipToEnd) {
      DS.Match.skipToEnd();
      closeMatchOverlays();
      return true;
    }
    var k = nextMatchKind();
    if (k === 'none') { toast('지금은 치를 경기가 없습니다.'); return false; }
    startMatch(k === 'cup' ? 'cup' : 'league', { adminSkip: true });
    return true;
  }

  /* ═════════════════  v94 — 테스트용 구단 상점(인앱결제) 연결  ═════════════════
     상품표·권한 저장·결제 브리지·상점 UI 는 js/iap.js 가 맡고, 게임 상태에 닿는 효과만 여기서 처리한다.
       · 스페셜 비서 해금        → S.secretary.unlocked
       · 구단주 응원 팩(1회)     → 지원금 3,000 (세이브당 1번) + 헤더 👑 뱃지
       · 세이브 슬롯 2~5         → localStorage 'dot-soccer-v3-slot-N' (1번은 기존 세이브 키 그대로)
       · 감독 편의 패스          → 하위·친선 경기 [⏭ 빠른 진행] + 전술 프리셋 3칸
     상점은 테스트 기간이라 관리자 모드(로고 5연타 · ?admin=1)에서만 보인다(iap.js 의 IAP_PUBLIC). */
  var LIVE_KIND = 'league';
  var IAP_SLOT_KEYS = ['dot-soccer-v3-save', 'dot-soccer-v3-slot-2', 'dot-soccer-v3-slot-3', 'dot-soccer-v3-slot-4', 'dot-soccer-v3-slot-5'];
  function iapShopOn() { return !!(DS.IAP && DS.IAP.visible && DS.IAP.visible()); }
  function iapOwns(id) { return !!(DS.IAP && DS.IAP.owns && DS.IAP.owns(id)); }
  function iapWon(n) { return String(Math.round(n || 0)).replace(/\B(?=(\d{3})+(?!\d))/g, ',') + '원'; }
  /* 하위·친선 경기인가 — 친선·S매치·챌린지·타워는 늘, 리그는 '우리보다 6 이상 약한 상대'만 */
  function quickSimEligible(kind) {
    if (!iapOwns('pass_coach')) { return false; }
    if (DS.IAP.quickOK && DS.IAP.quickOK(kind)) { return true; }
    if (kind === 'league') {
      var o = currentOpponent();
      if (!o) { return false; }
      return (teamPower() - strengthOf(o.id)) >= 6;
    }
    return false;
  }
  /* 산 상품을 세이브에 반영 — iap.js 가 부팅·구매 때마다 부른다(여러 번 불러도 안전) */
  function iapApply(id) {
    var i, s, changed = false, x = secState();
    for (i = 0; i < DS.SECRETARIES.length; i++) {
      s = DS.SECRETARIES[i];
      if (s.premium === true && iapOwns(s.id) && x.unlocked.indexOf(s.id) < 0) {
        x.unlocked.push(s.id); changed = true;
      }
    }
    if (iapOwns('owner_pack')) {
      if (!S.iapOwner || typeof S.iapOwner !== 'object') { S.iapOwner = { grant: 0 }; }
      if (!S.iapOwner.grant) {
        S.iapOwner.grant = 1; S.iapOwner.at = Date.now();
        moneyAdd(3000);
        if (!S.log) { S.log = []; }
        S.log.push('👑 구단주 응원 팩 — 지원금 3,000원 · 구단주 뱃지 · 전용 엠블럼·유니폼 색 해금');
        changed = true;
        try { toast('👑 구단주 응원 팩 — 지원금 3,000원이 들어왔습니다'); } catch (e0) { /* 무시 */ }
      }
    }
    if (changed) { save(); }
    try { renderHeader(); } catch (e1) { /* 무시 */ }
    if (currentTab === 'home') { renderHome(); }
    if (currentTab === 'club') { renderClub(); }
    return true;
  }
  function iapPickSecretary(id) {
    var s = DS.secretaryOf(id), x = secState();
    if (!iapOwns(id)) { toast('아직 보유하지 않은 비서입니다'); return false; }
    if (x.unlocked.indexOf(id) < 0) { x.unlocked.push(id); }
    x.id = s.id; save(); renderHeader();
    if (currentTab === 'home') { renderHome(); }
    if (DS.IAP && DS.IAP.close) { DS.IAP.close(); }
    toast(s.name + ' ' + s.role + ' — 이제 이 비서가 보고합니다');
    return true;
  }
  /* 세이브 슬롯 — 1번은 기존 세이브 키, 2~5번은 별도 키. 1번은 늘 무료, 2~5번은 상점 개방. */
  function slotKeyOf(n) { var i = clamp(n | 0, 1, 5); return IAP_SLOT_KEYS[i - 1]; }
  function iapSlotMeta(n) {
    var locked = !(DS.IAP && DS.IAP.ownsSlot && DS.IAP.ownsSlot(n));
    var raw = null, d = null;
    if (n === ACTIVE_SLOT) { d = S; }
    else {
      try { raw = localStorage.getItem(slotKeyOf(n)); } catch (e) { raw = null; }
      if (raw) { try { d = JSON.parse(raw); } catch (e2) { d = null; } }
    }
    return {
      n: n, locked: locked, empty: !d, cur: n === ACTIVE_SLOT,
      club: (d && d.club && d.club.name) || '', season: (d && d.season) || 0,
      money: (d && typeof d.money === 'number') ? d.money : 0,
      round: (d && typeof d.round === 'number') ? (d.round + 1) : 0,
      label: n === ACTIVE_SLOT ? '지금 플레이 중' : ''
    };
  }
  function iapSlotSave(n) {
    if (!(DS.IAP && DS.IAP.ownsSlot && DS.IAP.ownsSlot(n))) { return { ok: false, error: '잠긴 슬롯입니다' }; }
    try {
      if (n === ACTIVE_SLOT) { return save() ? { ok: true, n: n } : { ok: false, error: '저장 실패' }; }
      var js = JSON.stringify(S);
      localStorage.setItem(slotKeyOf(n), js);
      return { ok: true, n: n, bytes: js.length };
    } catch (e) { return { ok: false, error: String((e && e.message) || e) }; }
  }
  function iapSlotLoad(n) {
    if (!(DS.IAP && DS.IAP.ownsSlot && DS.IAP.ownsSlot(n))) { return { ok: false, error: '잠긴 슬롯입니다' }; }
    if (n === ACTIVE_SLOT) { return { ok: false, error: '이미 ' + n + '번 슬롯에서 플레이 중입니다' }; }
    var raw = null;
    try { raw = localStorage.getItem(slotKeyOf(n)); } catch (e) { raw = null; }
    if (!raw) { return { ok: false, error: '빈 슬롯입니다' }; }
    var d = null; try { d = JSON.parse(raw); } catch (e2) { d = null; }
    if (!d || !d.squad || !d.club) { return { ok: false, error: '세이브가 손상되었습니다' }; }
    /* 지금 진행은 지금 슬롯에 그대로 남기고, 활성 슬롯만 바꿔 그 슬롯으로 갈아탄다.
       갈아끼운 뒤에는 저장을 잠가, 페이지를 떠날 때의 자동 저장이 엉뚱한 슬롯을 덮지 않게 한다. */
    save();
    try { localStorage.setItem(SLOT_PTR_KEY, String(n)); } catch (e3) { return { ok: false, error: '저장 공간이 부족합니다' }; }
    ACTIVE_SLOT = n;
    SAVE_LOCK = 1;
    global.setTimeout(function () { global.location.reload(); }, 60);
    return { ok: true, n: n };
  }

  /* ═════════════════  v79 — 화면 그리드 빈 공간 자동 정리  ═════════════════
     호진님: "이런 빈공간 없게 만들어."
     화면(.screen.on)은 auto-fill 그리드라, 한 카드만 길면 같은 줄의 짧은 카드 옆이 텅 빈다.
     렌더 뒤 한 번 재어 보고 **그 줄에서 혼자 너무 긴 카드**를 전체 폭(span2)으로 넓힌다.
     내용·기능은 그대로고 배치만 바뀐다(로비·경기 화면은 자체 그리드라 건너뛴다). */
  var gridBalT = null, gridBalBusy = 0;
  function balanceGridPass() {
    var box = document.querySelector('.screen.on');
    if (!box || box.id === 'screen-home' || box.id === 'screen-match') { return false; }
    var kids = [], i, k, r, el;
    for (i = 0; i < box.children.length; i++) {
      el = box.children[i];
      r = el.getBoundingClientRect();
      if (r.height < 5) { continue; }
      kids.push({ el: el, top: Math.round(r.top), h: Math.round(r.height), w: Math.round(r.width) });
    }
    if (kids.length < 2) { return false; }
    var bands = [], b;
    for (i = 0; i < kids.length; i++) {
      b = null;
      for (k = 0; k < bands.length; k++) { if (Math.abs(bands[k].top - kids[i].top) <= 6) { b = bands[k]; break; } }
      if (!b) { b = { top: kids[i].top, items: [] }; bands.push(b); }
      b.items.push(kids[i]);
    }
    var spanW = box.clientWidth * 0.86;
    for (i = 0; i < bands.length; i++) {
      var it = bands[i].items;
      if (it.length < 2) { continue; }
      var max = null, sec = 0;
      for (k = 0; k < it.length; k++) { if (!max || it[k].h > max.h) { max = it[k]; } }
      for (k = 0; k < it.length; k++) { if (it[k] !== max && it[k].h > sec) { sec = it[k].h; } }
      if (max && max.w < spanW && max.h >= sec * 1.30 && max.h - sec >= 60 &&
          !max.el.classList.contains('span2') && !max.el.classList.contains('hero')) {
        max.el.classList.add('span2');
        return true;
      }
    }
    return false;
  }
  function balanceGrid() {
    if (gridBalBusy > 12) { gridBalBusy = 0; return; }
    gridBalBusy += 1;
    var again = balanceGridPass();
    if (again) { global.requestAnimationFrame(function () { global.setTimeout(balanceGrid, 16); }); }
    else { gridBalBusy = 0; }
  }
  function scheduleBalance() {
    if (gridBalT) { global.clearTimeout(gridBalT); }
    gridBalBusy = 0;
    gridBalT = global.setTimeout(function () {
      gridBalT = null;
      balanceGrid();
      /* 레이아웃이 늦게 자리 잡는 화면(폰트·이미지)을 한 번 더 잰다 */
      global.setTimeout(function () { gridBalBusy = 0; balanceGrid(); }, 420);
      global.setTimeout(function () { gridBalBusy = 0; balanceGrid(); }, 1100);
    }, 60);
  }

  function renderHeader() {
    var h = document.getElementById('topbar');
    if (!h) { return; }
    h.innerHTML =
      '<div class="tb-club" data-act="admintap" role="button" title="구단 로고·이름을 5번 연속 터치하면 관리자 모드">' +
      '<canvas class="tb-emblem" data-emblem="' + S.club.emblem + '" data-kit="' + S.club.kit.shirt + '|' + S.club.kit.trim + '" width="30" height="34"></canvas>' +
      '<div class="tb-txt"><div class="tb-name">' + esc(S.club.name) + '</div>' +
      '<div class="tb-sub">' + (DS.Country ? DS.Country.flag(S.country) + ' ' : '') + '시즌 ' + S.season + ' · ' + divName(S.division) + ' · ' + roundLabel() + ' · ' + ourRank() + '위 · ' + S.formation + '</div></div>' +
      '</div>' +
      '<div class="tb-chips">' +
      (adminOn() ? '<span class="tb-chip admin" data-act="admintap" title="관리자 모드 켜짐 · 5번 연속 터치로 끕니다">🔧 관리자</span>' : '') +
      /* v94 — 구단주 응원 팩(1회) 보유 뱃지 · 관리자 모드에서만 보이는 테스트 상점 진입 */
      (iapOwns('owner_pack') ? '<span class="tb-chip owner" title="구단주 응원 팩 보유 — 전용 엠블럼·유니폼 색 사용 가능">👑<em>구단주</em></span>' : '') +
      (iapShopOn() ? '<button class="tb-chip tb-shop" data-act="iap" data-tab="sec" aria-label="구단 상점 열기" title="구단 상점 (테스트 기간 · 관리자 전용)">🛒<em>상점</em></button>' : '') +
      '<button class="tb-chip gold" data-act="adsheet" title="보유 금화 · 광고 보고 지원금 (하루 3회)" aria-label="금화 — 광고 보고 지원금"><svg viewBox="0 0 24 24"><circle cx="12" cy="12" r="8"/><path d="M12 8v8M9.5 10h5M9.5 14h5"/></svg><em>금화</em>' + fmt(S.money) +
      '<i class="tb-ad' + (adRewardLeft('gold') > 0 ? '' : ' hide') + '">📺</i></button>' +
      '<span class="tb-chip" title="팬 수"><svg viewBox="0 0 24 24"><circle cx="9" cy="9" r="3"/><path d="M3 20c0-3.3 2.7-6 6-6s6 2.7 6 6"/><path d="M16 7a3 3 0 0 1 0 6M18 20c0-2.4-1-4.5-2.6-5.6"/></svg><em>팬</em>' + fmt(S.fans) + '</span>' +
      /* v47 — 어느 탭에서든 한 번에 여는 초보 감독 도감 */
      /* v68 — 4단계 진행 배지(n/4)를 버튼 안에 접어 두고, 누르면 4단계 가이드 모달이 열린다 */
      '<button class="tb-chip tb-guide" data-act="guidesheet" aria-label="초보자 가이드 4단계 열기" title="처음 오셨나요? 4단계 가이드"><b>?</b><em>가이드</em>' +
      '<i class="tb-gb' + (guideProgress().done >= 4 ? ' all' : '') + '">' + guideProgress().done + '/' + guideProgress().total + '</i></button>' +
      /* v89 — 구단 비서: 어느 탭에서든 보고·비서실. 챙길 일이 있으면 빨간 배지 */
      '<button class="tb-chip tb-sec" data-act="secretary" aria-label="구단 비서 보고 열기" title="비서 보고 · 비서실">' +
      '<span class="tb-face" style="' + secFaceBg(secCur()) + '"></span><em>비서</em>' +
      '<i class="tb-gb' + (secNoticeCount() ? '' : ' hide') + '">' + secNoticeCount() + '</i></button>' +
      /* v26 — 로비에서도 BGM·소리를 바로 끄고 켜는 토글 */
      '<button class="tb-chip tb-snd" data-act="snd" aria-label="소리 끄기" title="소리 끄기"></button>' +
      /* v108 — 언어 바꾸기(7개국). 어느 화면에서든 상단바에서 연다 */
      '<button class="tb-chip tb-lang" data-iabtn="1" aria-label="' + DS.I18N.t('언어 바꾸기') + '" title="' + DS.I18N.t('언어 바꾸기') + '">🌐<em>' + DS.I18N.lang + '</em></button>' +
      '</div>';
    paintSndChip(h);
    paintEmblems(h);
    if (DS.I18N && DS.I18N.bindButton) { DS.I18N.bindButton(h); }
  }

  /* ═════════════════  홈 (공식전) ═════════════════ */
  /* v21b ④ — 개막 전(전 팀 0경기)에는 승점이 모두 0이라 가나다순으로 늘어서
     전력 1위 구단이 19위로 보였다. 경기가 하나도 없을 때는 전력(OVR) 내림차순,
     동률이면 가나다순으로 초기 순위를 잡고, 1경기부터는 승점/득실/다득점 정렬을 쓴다. */
  function rowStrength(r) {
    if (!r) { return 0; }
    if (r.id === 'me') { return teamPower(); }
    var i;
    for (i = 0; i < DS.TEAMS.length; i++) { if (DS.TEAMS[i].id === r.id) { return DS.TEAMS[i].strength; } }
    return 0;
  }
  /* v21b ⑥ — 첫 방문자를 위한 초보자 가이드. 진행은 S.guide 에 저장되고
     완료/접기/다시 보지 않기가 모두 기억된다.
     v47 — 3단계 → 4단계: ① 마이팀 적성 ② 전술·감독실(도감 열람 포함) ③ 첫 킥오프 ④ 클럽·U-18. */
  var GUIDE_STEPS = [
    { k: 'team', n: '①', t: '마이팀 포메이션·적성 확인', d: '선발 11인의 자리와 적성을 본다', tab: 'squad' },
    { k: 'tactic', n: '②', t: '전술·감독실 확인', d: '커스텀 지시와 감독 스킬을 본다', tab: 'squad', book: true },
    { k: 'kickoff', n: '③', t: '공식전 첫 경기 킥오프', d: '첫 경기를 치러 승점을 쌓는다', kick: true },
    { k: 'club', n: '④', t: '클럽 구단·U-18 아카데미 둘러보기', d: '전술 연구소·스폰서와 아카데미를 확인한다', tab: 'club' }
  ];
  function guideState() {
    if (!S.guide) { S.guide = { done: {}, open: true, hidden: false }; }
    if (!S.guide.done) { S.guide.done = {}; }
    if (typeof S.guide.open !== 'boolean') { S.guide.open = true; }
    /* v47 — 경기 중 전술 팁(기본 켜짐) · 1줄 힌트 닫기 기억 */
    if (typeof S.guide.tips !== 'boolean') { S.guide.tips = true; }
    if (!S.guide.hide || typeof S.guide.hide !== 'object') { S.guide.hide = {}; }
    return S.guide;
  }
  /* v47 — 초보 감독용 1줄 힌트(마이팀 전술 영역 · 클럽 탭 상단). ✕로 닫으면 기억한다. */
  function hintHidden(k) {
    var g = guideState();
    return !!(g.hide && g.hide[k]);
  }
  function hintBarHTML(k, icon, text, compact) {
    if (hintHidden(k)) { return ''; }
    return '<div class="co-hint ' + k + (compact ? ' compact' : '') + '"><b>' + icon + '</b><span>' + text + '</span>' +
      (compact ? '' : '<button class="co-more" data-act="guidebook">? 도감</button>') +
      '<button class="co-x" data-act="hintclose" data-k="' + k + '" aria-label="힌트 닫기">✕</button></div>';
  }
  function guideDone(key) {
    var g = guideState();
    if (g.done[key]) { return true; }
    return key === 'kickoff' && S.totals && S.totals.matches > 0;
  }
  function guideMark(key) {
    var g = guideState(), was = guideDone(key);
    g.done[key] = 1;
    save();
    if (!was) { renderHeader(); }
    if (!was && currentTab === 'home') { renderHome(); }
  }
  function guideStepBtns(s, on) {
    if (on) { return '<span class="gd-ok">완료</span>'; }
    if (s.kick) { return '<button class="btn primary sm" data-act="kickoff">킥오프</button>'; }
    var h = '<button class="btn sm" data-act="guidego" data-tab="' + s.tab + '" data-k="' + s.k + '">열기</button>';
    if (s.book) { h += '<button class="btn ghost sm" data-act="guidebook">? 도감</button>'; }
    return h;
  }
  /* v68 — 가이드는 로비를 덮지 않는다. 상단 [? 가이드] 버튼의 진행 배지(n/4)를 누르면 모달로 열린다. */
  function guideProgress() {
    var i, done = 0;
    for (i = 0; i < GUIDE_STEPS.length; i++) { if (guideDone(GUIDE_STEPS[i].k)) { done++; } }
    return { done: done, total: GUIDE_STEPS.length };
  }
  function guideSheet() {
    var g = guideState(), i, s, on, rows = '', pg = guideProgress();
    g.open = true;
    save();
    for (i = 0; i < GUIDE_STEPS.length; i++) {
      s = GUIDE_STEPS[i]; on = guideDone(s.k);
      rows += '<div class="gd-step' + (on ? ' done' : '') + '">' +
        '<span class="gd-no">' + (on ? '✓' : s.n) + '</span>' +
        '<span class="gd-tx"><b>' + s.t + '</b><em>' + s.d + '</em></span>' +
        guideStepBtns(s, on) +
        '</div>';
    }
    setSheet('초보자 가이드 · ' + pg.done + '/' + pg.total,
      '<div class="gd-lead">처음 오셨나요? <b>4단계면 끝</b> — 순서대로 하면 첫 시즌이 편해집니다.</div>' +
      '<div class="gd-steps">' + rows + '</div>' +
      '<div class="gd-foot2"><button class="btn sm gd-book" data-act="guidebook">? 초보 감독 도감 열기</button>' +
      '<button class="btn sm gd-book" data-act="sectreplay">👩 비서 브리핑 다시 보기</button>' +
      '<button class="btn sm gd-book" data-act="opening">▶ 오프닝 다시 보기</button>' +
      '<span>' + (pg.done >= pg.total ? '모두 끝냈습니다. 이제 원하는 대로 즐기세요' : '막히면 이 가이드 · 비서 브리핑 — 전술·체력·육성 공략이 한곳에') + '</span></div>',
      'gd-sheet');
  }

  function guideHTML() {
    var g = guideState(), i, done = 0, s, on, rows = '', total = GUIDE_STEPS.length;
    if (g.hidden) { return ''; }
    for (i = 0; i < GUIDE_STEPS.length; i++) { if (guideDone(GUIDE_STEPS[i].k)) { done++; } }
    if (!g.open) {
      return '<div class="gd-bar"><b>초보자 가이드</b><span>' + done + '/' + total + '</span>' +
        '<button data-act="guideopen">이어서 보기 ›</button>' +
        '<button class="gd-x" data-act="guidehide" aria-label="가이드 숨기기">✕</button></div>';
    }
    for (i = 0; i < GUIDE_STEPS.length; i++) {
      s = GUIDE_STEPS[i]; on = guideDone(s.k);
      rows += '<div class="gd-step' + (on ? ' done' : '') + '">' +
        '<span class="gd-no">' + (on ? '✓' : s.n) + '</span>' +
        '<span class="gd-tx"><b>' + s.t + '</b><em>' + s.d + '</em></span>' +
        guideStepBtns(s, on) +
        '</div>';
    }
    return '<div class="card gd-card' + (done >= total ? ' all' : '') + '">' +
      '<div class="card-head"><span class="dot"></span><b>처음 오셨나요? 4단계면 끝</b><span class="meta">' + done + '/' + total + ' 완료</span>' +
      '<button class="gd-x" data-act="guidefold" aria-label="가이드 접기">⌃</button></div>' +
      rows +
      '<div class="gd-foot"><button class="btn sm gd-book" data-act="guidebook">? 초보 도감 열기</button>' +
      '<span>' + (done >= total ? '모두 끝냈습니다. 이제 원하는 대로 즐기세요' : '막히면 [? 가이드] — 전술·체력·육성 공략이 한곳에') + '</span>' +
      '<button class="gd-hide" data-act="guidehide">다시 보지 않기</button></div></div>';
  }

  /* ═════════ v47 — 초보 감독 도감 (? 가이드) ═════════
     상단바의 [? 가이드] 한 번으로 어느 탭에서든 열린다. 3개 탭:
       전술·카드 공략 / 스쿼드·체력 관리 / 구단 육성 순서.
     수치는 모두 지금 빌드의 실제 값에서 가져온다 — 카드 지속 8~26초(주로 16~24초),
     하프타임 추천 기준 체력 62%·후반 예상 55%, 교체 최대 5명, 감독 스킬 4계열. */
  var guideBookTab = 'tac';
  var GUIDE_BOOK = [
    { k: 'tac', n: '전술·카드 공략' },
    { k: 'squad', n: '스쿼드·체력 관리' },
    { k: 'grow', n: '구단 육성 순서' }
  ];
  function guideTipsOn() {
    return guideState().tips !== false;
  }
  function gbRow(no, t, v) {
    return '<div class="gb-row"><span class="gb-no">' + no + '</span>' +
      '<div class="gb-tx"><b>' + t + '</b><span>' + v + '</span></div></div>';
  }
  function guideBookBody(k) {
    if (k === 'squad') {
      return '<div class="gb-lead">같은 선수라도 <b>제 자리에 세우느냐</b>가 경기력을 바꿉니다.</div>' +
        gbRow('적성', '주 포지션과 자리 적성을 맞춘다', '제 포지션·적성 8~9에 세우면 페널티 0. 옆자리(적성 7)는 패스 오차 ×1.28·슈팅 정확도 -4%p, 비적성(4~6)은 ×1.70~2.05·-12~18%p, 완전 딴 자리·GK↔필드(1~3)은 ×2.40~2.80에 <b>볼 흘림</b>까지 크게 늘어납니다. 포메이션을 바꿔도 [자동 배치] 한 번이면 맞춰집니다.') +
        gbRow('포지션', '포지션 변경 비용은 등급별', '1군 선수 상세창의 <b>🔄 포지션 변경</b>에서 바꿉니다. 등급이 높을수록 비싸고(동 2,500 · 은 4,000 · 금 6,000 · 레전드 9,000원), 바꾸면 <b>새 포지션 적성 9</b>·기존 적성은 7 이상 유지되며 롤·세부 능력치가 다시 맞춰집니다. 골키퍼는 필드로 나갈 수 없습니다.') +
        gbRow('체력', '60% 아래면 교체 후보', '선발 체력이 <b>60% 아래</b>로 떨어지면 교체를 준비하세요. 하프타임 추천서는 <b>체력 62% · 후반 예상 55%</b> 기준으로 같은 포지션 벤치를 1:1로 붙여 제안합니다. 교체는 경기당 최대 <b>5명</b>.') +
        gbRow('성장', '잠재력·각성·전용 패시브', 'OVR은 <b>잠재력</b>에서 멈춥니다. 잠재 상한을 넘기려면 <b>각성</b>(최대 +5), 21세까지는 유소년 EXP ×2.2. 전용 패시브는 2칸 — 포지션에 맞는 것(예: ST는 골문 앞 여우, CB는 철벽 수비)을 끼우세요.') +
        '<div class="gb-note">경기 중 체력은 사이드 [선발 11인] 바에서, 경기 뒤엔 클럽 &gt; 구단 &gt; [팀 체력 · 회복]에서 보입니다.</div>';
    }
    if (k === 'grow') {
      return '<div class="gb-lead">초반에는 <b>감독 스킬 → 전술 연구소 → 스폰서·수입</b> 순서가 가장 효율적입니다.</div>' +
        gbRow('①', '감독 스킬트리 — 공격·수비 먼저, 유소년 다음', '<b>a1 사격 코치(MP 4) → d1 수비 조직(4) → d2 선제 압박(7) → y1 아카데미 커리큘럼(4) → y2 스카우트 네트워크(7)</b>. 슛 정확도·압박이 먼저 붙으면 2부에서 승점이 빨리 쌓입니다.') +
        gbRow('②', '전술 연구소 — 훈련 교본·전술 조각', '경기에서 모은 <b>훈련 교본 📘 · 전술 조각 🧩</b>으로 <b>선수 1명에게 패시브를 전수</b>하거나 <b>전술 카드 정밀화(+12%)</b>를 엽니다. 전수는 소모성이라 유망주·세대교체마다 새로 달아 줍니다. 위치는 클럽 &gt; 구단 (감독실 아래).') +
        gbRow('③', '스폰서 계약', '시즌마다 스폰서 1곳과 계약합니다 — 승리 수당형 / 관중 수익형(명성 [지역 강호]부터) / 유망주 지원형. 경기 수입은 중계권·매치데이·이 계약이 전부입니다(공짜 기본 스폰서는 없습니다).') +
        '<div class="gb-note">전담 코치(레전드 코치) 슬롯은 구단 명성 [전국구] 2명 · [아시아 명문] 3명. U-18 유망주는 자동으로 2군 리그에 출전합니다 — 클럽 &gt; 유소년에서 확인하세요.</div>';
    }
    return '<div class="gb-lead">상황 → 지시 → 카드, 이 순서만 기억하세요. 카드는 <b>8~26초(주로 16~24초)</b>만 폭발하는 승부처용이라 <b>언제 켜느냐</b>가 전부입니다.</div>' +
      gbRow('①', '리드 지킬 때', '지시 <b>[수비]</b> + 카드 <b>파이브백 수비(26초)</b>·<b>오프사이드 트랩(16초)</b>. 라인을 내리고 시간을 흘립니다.') +
      gbRow('②', '비기거나 뒤질 때', '지시 <b>[총공세]</b> + <b>게겐프레싱(22초)</b>·<b>하프스페이스 침투(20초)</b>. 공을 빨리 되찾아 박스로 밀어 넣습니다.') +
      gbRow('③', '후반 60분+ 승부처', '<b>슈퍼 조커(20초)</b>·<b>조커 타임(18초)</b> + 템포 카드. 동점·한점차일 때 켜면 한 방이 커집니다.') +
      gbRow('④', '강팀 상대', '지시 <b>[수비]</b>로 압박을 낮추고 <b>압박 후 역습(18초)</b>. 점유를 내주고 전환 한 번으로 끝냅니다.') +
      '<div class="gb-note">모멘텀은 경기당 개입 6회 · 손패는 덱에서 뽑습니다. 카드를 겹치면 효과도 크지만 체력 소모가 빨라집니다.</div>';
  }
  function guideBookModal(tab) {
    if (tab) { guideBookTab = tab; }
    var i, tabs = '', body;
    for (i = 0; i < GUIDE_BOOK.length; i++) {
      tabs += '<button class="gb-tab' + (GUIDE_BOOK[i].k === guideBookTab ? ' on' : '') + '" data-act="gbtab" data-t="' + GUIDE_BOOK[i].k + '">' +
        GUIDE_BOOK[i].n + '</button>';
    }
    body = guideBookBody(guideBookTab);
    var on = guideTipsOn();
    setSheet('? 초보 감독 도감',
      '<div class="gb-tabs">' + tabs + '</div>' + body +
      '<div class="gb-opt"><div><b>경기 중 승부처 전술 팁</b><span>하프타임·후반에 한 줄 힌트를 띄웁니다 (경기당 최대 2회)</span></div>' +
      '<button class="btn sm ' + (on ? 'primary' : 'ghost') + '" data-act="tiptoggle">' + (on ? '켜짐' : '꺼짐') + '</button></div>',
      'gb-sheet');
    /* ② 전술·감독실 확인 단계는 도감을 열어 본 것도 완료로 본다 */
    guideMark('tactic');
  }

  /* ═════════════ v89 — 구단 비서: 첫 브리핑 · 경기 후 보고 · 보고할 일 ═════════════
     호진님 요청 그대로:
       ① 처음 시작하면 기본 비서가 '감독님'이라고 부르며 핵심 흐름을 단계별로 설명한다
          (딱딱한 ? 가이드 대신 말풍선 브리핑 카드 · 건너뛰기/다음 · 비서실에서 다시 보기)
       ② 경기를 마치고 공식전 홈으로 돌아오면 직전 결과 + 지금 챙길 것을 보고한다
          (체력 경고 · 이적시장 개장/마감 · 은퇴 대상 · 다음 상대)
       ③ 특별 이벤트(라커룸 · 편지 · 유소년 졸업 · 보드 목표)가 생기면 '보고드릴 일이 있습니다'로 알린다
       ④ 스페셜 비서 10명은 잠금 상태로 두고, 나중에 과금 상품으로 열 수 있게 구조만 잡아 둔다
     화면: #m-sec 오버레이(카드 최대 94vh · 내부 스크롤) + 홈 한 줄 배너 + 상단 [👩 비서] 칩.
     ══════════════════════════════════════════════════════════════════════════════ */
  var SEC_TUT_CACHE = null;
  /* v94b — 첫 브리핑을 단계별로 확장(호진님: "초반에 튜토리얼도 더 자세히 많은걸 가르쳐 줄 수 있게")
     v102 — 8단계 매뉴얼 톤 → 6단계 취임 축하 톤(① 스쿼드·전술 ② 체력·킥오프 ③ 이적시장·유소년 ④ S매치·FA컵 ⑤ 첫 경기로).
     v123 — 호진님: "여기 누르라고 한뒤 들어가면 그걸로 끝임ㅋㅋ · 그냥 쭈욱 설명만 하게해"
            → 중간 이동 링크(secjump)를 걷어내고, 다음 › 로만 1/N → N/N → 시작(secTutFinish)까지
              설명만 이어지게 한다. 브리핑 안을 눌러도 화면이 튕겨 나가지 않는다.
     이미 브리핑을 마친 세이브(x.tut.done)에는 다시 뜨지 않고, 상단 [? 가이드] · 비서실에서 다시 본다. */
  function secTutDef() {
    if (SEC_TUT_CACHE) { return SEC_TUT_CACHE; }
    SEC_TUT_CACHE = [
    { k: 'hello', t: '감독님, 취임을 진심으로 축하드려요!',
      say: '감독님! 구단 비서 {name}입니다. 만나서 정말 반가워요!',
      b: '감독님, 취임 첫 브리핑이에요! 꼭 챙기셔야 할 것 <b>다섯 가지만</b> 제가 차례대로 짚어 드릴게요. ' +
        '아래 <b>다음 ›</b>을 누르면 한 단계씩 넘어가요 — 끝까지 쭉 들어보세요!' },
    { k: 'squad', t: '① 선수는 제자리에 — 적성 8 이상',
      say: '감독님, 좋은 선수도 자리를 잘못 잡으면 반값이에요.',
      b: '<b>[마이팀]</b>에서 포메이션과 선발 11명을 볼 수 있어요. 주 포지션 <b>적성 8~9</b>면 능력이 그대로 나오고, 옆자리(적성 7)부터는 패스·슛이 살짝 흔들려요. 헷갈리면 <b>[자동 배치]</b> 한 번이면 끝! 포지션 변경은 선수 상세창의 <b>🔄 포지션 변경</b>, 경기 중에는 <b>교체 5명</b>까지 쓸 수 있어요.' },
    { k: 'cond', t: '② 체력은 돈보다 시간, 첫 경기는 [킥오프]',
      say: '감독님, 체력이 ' + COND_GATE + ' 아래면 킥오프가 잠겨요.',
      /* 수치(REST_GAIN · DRINK_PRICE)는 아래쪽에서 정의되므로 카드를 그릴 때 읽는다 */
      b: function () {
        return '경기마다 체력이 빠져요(' + condCostText() + '). 공식전 첫 화면의 <b>💚 체력 회복</b>을 누르면 이번 라운드 <b>무료 회복(+' + REST_GAIN +
          ')</b>, 이미 썼다면 <b>드링크 ' + fmt(DRINK_PRICE) + '</b>(+20)가 열려요. <b>[킥오프]</b>를 누르면 90분이 시작되고, 화면 위 <b>×1 · ×2 · ×3</b>으로 빨리 감을 수 있어요.';
      } },
    { k: 'market', t: '③ 이적시장은 창이 열릴 때만, 유소년은 미래의 주전',
      say: '감독님, 급하게 사지 않아도 돼요. 때가 있어요.',
      b: function () {
        var a = MKT_WINDOWS[0], c = MKT_WINDOWS[1];
        return '이적시장은 <b>' + a.short + ' ' + a.from + '~' + a.to + '라운드</b>와 <b>' + c.short + ' ' + c.from + '~' + c.to +
          '라운드</b>에만 열려요. 그 밖에는 마감이라 영입·협상이 잠깁니다. 대신 <b>클럽 &gt; 유소년</b>에서 유망주를 키워 보세요 — <b>U-18 2군 리그</b>에서 1군보다 20% 더 빠르게 자라고, 크면 <b>1군 승격</b>으로 바로 쓸 수 있어요.';
      } },
    { k: 'smatch', t: '④ 리그 밖에도 성장 루트가 있어요',
      say: '감독님, 리그만 뛰면 성장이 조금 아쉬워요.',
      b: '<b>[S매치]</b>에서 <b>친선 경기 · 챌린지 매치(보상 2배) · 유저 대전</b>을 돌려 보상과 경험을 챙기세요. 시즌 중 <b>FA컵</b>은 단판 승부(무승부는 승부차기)라 보상이 큽니다. 리그 일정과 별개라 부담 없이 도전하셔도 돼요.' },
    { k: 'ready', t: '⑤ 이제 첫 경기만 남았어요',
      say: '감독님, 준비는 끝났어요. 저는 벤치에서 응원할게요!',
      b: '막히면 상단 <b>[? 가이드]</b>의 초보 감독 도감과 <b>비서실</b>의 <b>첫 브리핑 다시 보기</b>를 열어 보세요. ' +
        '이제 <b>[공식전]</b>에서 <b>킥오프</b>를 누르면 첫 경기가 시작돼요 — 저는 벤치에서 응원하고 있을게요, 감독님!' }
  ];
    return SEC_TUT_CACHE;
  }

  function secArt(sec) { return (sec && sec.art) || 'assets/secretaries/sec_haneul.webp'; }
  function secFaceBg(sec) { return "background-image:url('" + secArt(sec) + "')"; }
  /* v90 — 전신 아트(무대에 세우는 컷). 전신 컷이 없는 스페셜 비서는 초상화로 대체한다. */
  function secHasFull(sec) { return !!(sec && (sec.fullArt || (sec.fullArts && sec.fullArts.length))); }
  /* v122 — 전신 3포즈를 보고가 열릴 때마다 돌려 쓴다(첫 등장은 1포즈).
     자리마다(무대·결과서/이벤트 모달·경기 중 제보) 자기 순번을 가진다 — 그래야 결과서를 열 때마다
     늘 다음 포즈가 나오고, 중간에 뜬 다른 보고가 순번을 먹어 버리지 않는다.
     SEC_POSE['id|자리'] = 지금 서 있는 포즈 번호. 무대 안에서 단계만 넘길 때는 유지된다. */
  var SEC_POSE = {};
  function secPoses(sec) {
    if (!sec) { return []; }
    if (sec.fullArts && sec.fullArts.length) { return sec.fullArts; }
    return sec.fullArt ? [sec.fullArt] : [];
  }
  function secPoseKey(sec, ctx) { return (sec ? sec.id : '') + '|' + (ctx || ''); }
  function secPoseIdx(sec, ctx) {
    var i = sec ? SEC_POSE[secPoseKey(sec, ctx)] : 0;
    return (typeof i === 'number' && i >= 0) ? i : 0;
  }
  function secFullArt(sec, ctx) {
    var p = secPoses(sec);
    return p.length ? p[secPoseIdx(sec, ctx) % p.length] : secArt(sec);
  }
  /* 다음 포즈로 넘기고 그 경로를 돌려준다(보고·이벤트가 새로 열릴 때마다 호출) */
  function secPoseAdvance(sec, ctx) {
    var p = secPoses(sec), i;
    if (!p.length) { return ''; }
    i = SEC_POSE[secPoseKey(sec, ctx)];
    i = (typeof i === 'number' && i >= 0) ? (i + 1) % p.length : 0;
    SEC_POSE[secPoseKey(sec, ctx)] = i;
    return p[i];
  }
  /* v122 — 모달(경기 결과서·락커룸 이벤트·시즌 결산·보고 시트) 옆에 전신을 세운다.
     #modal 은 flex 이고 .sec-cast-on 이 오른쪽에 전신 자리(gutter)를 비워 둔다 → 글자·점수·버튼을
     가리지 않는다. 닫기는 closeModal 이 className 을 비우면서 함께 정리된다. */
  function secCastClear() {
    var m = document.getElementById('modal'), f;
    if (!m) { return; }
    m.classList.remove('sec-cast-on');
    f = m.querySelector ? m.querySelector('.sec-modalfig') : null;
    if (f && f.parentNode) { f.parentNode.removeChild(f); }
  }
  var SEC_CAST_KEY = null;      /* v122 — 같은 보고를 두 번 그릴 때 포즈를 또 넘기지 않게 하는 열쇠 */
  function secCastModal(key) {
    var m = document.getElementById('modal'), sec, src, fig, adv;
    if (!m) { return; }
    sec = secCur();
    /* key 를 주면 그 보고가 바뀔 때만 포즈를 넘긴다(다시 그리기·다시 열기에서는 그대로) */
    adv = (key == null) || (key !== SEC_CAST_KEY);
    if (key != null) { SEC_CAST_KEY = key; }
    src = adv ? (secPoseAdvance(sec, 'modal') || secFullArt(sec, 'modal')) : secFullArt(sec, 'modal');
    secCastClear();
    if (!src) { return; }
    m.classList.add('sec-cast-on');
    fig = document.createElement('div');
    fig.className = 'sec-modalfig';
    fig.setAttribute('data-sec', sec.id);
    fig.setAttribute('data-pose', src);
    fig.setAttribute('aria-hidden', 'true');
    fig.innerHTML = '<div class="smf-glow"></div><img class="smf-img" src="' + src + '" alt="" draggable="false">';
    m.appendChild(fig);
  }
  function secTutSteps() { return secTutDef().length; }

  /* ═════════ v90 — 전신 기상캐스터 무대 ═════════
     시안 A(첫 브리핑) · 시안 B(경기 후·특별 이벤트 보고)를 같은 무대로 그린다.
       왼쪽: 반투명 다크 브리핑 패널(512~520px, 844×390 안에 들어오게)
       오른쪽: 전신 비서 <img> — 발밑 그림자·후광과 함께 오른쪽에서 0.45s 슬라이드 인,
               닫기는 0.35s 스르륵 퇴장(오버레이 해제는 퇴장 뒤).
       스크림: 좌 0.94 → 우 0.10 그라데이션으로 오른쪽 게임 화면이 비친다. */
  var SEC_OUT_MS = 360;          /* 퇴장 애니메이션 길이(0.35s) + 여유 — 이 뒤에 오버레이를 해제한다 */
  var SEC_CLOSING = false;
  var SEC_CLOSE_T = null;        /* 퇴장 대기 타이머 — 그 사이 무대를 다시 열면 취소한다 */
  function secCastHTML(sec) {
    return '<div class="sec-cast-zone" data-sec="' + esc(sec.id) + '" data-pose="' + secPoseIdx(sec, 'stage') + '">' +
      '<div class="sec-halo"></div><div class="sec-floor"></div>' +
      '<img class="sec-cast' + (secHasFull(sec) ? '' : ' is-portrait') + '" src="' + secFullArt(sec, 'stage') + '"' +
      ' alt="' + esc(sec.name) + ' ' + esc(sec.role) + ' 전신" draggable="false">' +
      /* v121 — 인물 가장자리를 무대(어두운 스크림)에 스며들게 하는 비네트. 액자처럼 보이던 네모 테두리를 지운다 */
      '<div class="sec-vig" aria-hidden="true"></div>' +
      '<div class="sec-link" aria-hidden="true"><i></i></div></div>';
  }
  /* v91 — 무드별 패널 클래스: a=첫 브리핑 · f=창단식(넓은 카드) · b=경기 후/이벤트 보고 */
  function secPanelCls(mood) {
    if (mood === 'a') { return 'sec-tut'; }
    if (mood === 'f') { return 'sec-tut sec-found'; }
    return 'sec-card';
  }
  function secPanelLabel(mood) {
    if (mood === 'a') { return '구단 비서 첫 브리핑'; }
    if (mood === 'f') { return '구단 창단식'; }
    return '구단 비서 경기 보고';
  }
  function secStageHTML(mood, panelHTML, closeable) {
    /* v121 — 전신 컷이 있는 비서('full')와 초상화로 서는 비서('portrait')를 무대에 표시해
       대사창이 인물을 가리지 않게 폭을 비켜 잡는다 */
    return '<div class="sec-stage sec--' + mood + '" data-cast="' + (secHasFull(secCur()) ? 'full' : 'portrait') + '">' +
      '<div class="sec-scrim"' + (closeable ? ' data-act="secclose"' : '') + '></div>' +
      '<div class="sec-glow"></div>' +
      secCastHTML(secCur()) +
      '<div class="sec-panel ' + secPanelCls(mood) + '" role="dialog" aria-label="' +
      secPanelLabel(mood) + '">' + panelHTML + '</div></div>';
  }
  function secStageOpen(mood, panelHTML, closeable) {
    var ov = document.getElementById('m-sec');
    if (!ov) { return null; }
    if (SEC_CLOSE_T) { global.clearTimeout(SEC_CLOSE_T); SEC_CLOSE_T = null; }
    SEC_CLOSING = false;
    /* v122 — 무대가 새로 열릴 때마다 다음 전신 포즈로 넘어간다(같은 보고 안의 단계 이동은 그대로) */
    secPoseAdvance(secCur(), 'stage');
    ov.innerHTML = secStageHTML(mood, panelHTML, closeable);
    ov.classList.add('on');
    ov.classList.remove('out');
    /* 무대가 떠 있는 동안 홈 배너가 반투명 스크림 너머로 비치지 않게 */
    if (document.body) { document.body.classList.add('sec-open'); }
    return ov;
  }
  /* 단계 이동 — 이미 무대가 떠 있으면 비서는 그대로 두고 패널만 갈아 끼운다(퇴장·재등장 없음) */
  function secStagePaint(mood, panelHTML) {
    var ov = document.getElementById('m-sec'), st;
    if (!ov || !ov.classList.contains('on')) { return secStageOpen(mood, panelHTML, mood !== 'a'); }
    st = ov.querySelector('.sec-stage');
    if (!st) { return secStageOpen(mood, panelHTML, mood !== 'a'); }
    /* 퇴장 중에 다른 패널을 그리면 퇴장을 취소하고 그 자리에서 바꾼다 */
    if (SEC_CLOSE_T) { global.clearTimeout(SEC_CLOSE_T); SEC_CLOSE_T = null; }
    SEC_CLOSING = false;
    ov.classList.remove('out');
    if (document.body) { document.body.classList.add('sec-open'); }
    st.className = 'sec-stage sec--' + mood;
    var p = st.querySelector('.sec-panel');
    if (p) {
      p.className = 'sec-panel ' + secPanelCls(mood);
      p.innerHTML = panelHTML;
      p.classList.remove('swap');
      /* 리플로우를 한 번 강제해 단계 교체 페이드가 매번 다시 돌게 */
      if (p.offsetWidth >= 0) { p.classList.add('swap'); }
    }
    return ov;
  }
  /* 닫기 — 0.35s 퇴장 뒤 오버레이를 해제하고, 그다음 할 일(홈 갱신·이벤트 연결)을 실행한다 */
  function secAnimatedClose(done) {
    var ov = document.getElementById('m-sec');
    if (!ov || !ov.classList.contains('on')) { if (done) { done(); } return; }
    if (SEC_CLOSING) { return; }
    SEC_CLOSING = true;
    ov.classList.add('out');
    if (SEC_CLOSE_T) { global.clearTimeout(SEC_CLOSE_T); }
    SEC_CLOSE_T = global.setTimeout(function () {
      SEC_CLOSE_T = null;
      SEC_CLOSING = false;
      ov.classList.remove('out');
      ov.classList.remove('on');
      ov.innerHTML = '';
      if (document.body) { document.body.classList.remove('sec-open'); }
      if (done) { done(); }
    }, SEC_OUT_MS);
  }
  function secClose() {
    var ov = document.getElementById('m-sec');
    if (SEC_CLOSE_T) { global.clearTimeout(SEC_CLOSE_T); SEC_CLOSE_T = null; }
    SEC_CLOSING = false;
    if (document.body) { document.body.classList.remove('sec-open'); }
    if (ov) { ov.classList.remove('out'); ov.classList.remove('on'); ov.innerHTML = ''; }
  }
  /* v123 — 첫 브리핑 안의 이동 링크(secjump 행·go/go2 버튼)는 걷어냈다.
     비서실 보고서의 행(.sc-row)은 그대로 secjump 액션을 쓴다. */
  function secTutPanelHTML(step) {
    var n = secTutDef().length, s = secTutDef()[step], sec = secCur(), i, dots = '', b;
    for (i = 0; i < n; i++) { dots += '<i class="' + (i === step ? 'on' : '') + '"></i>'; }
    b = (typeof s.b === 'function') ? s.b() : s.b;
    return '<div class="st-head">' +
        '<div class="st-who"><span class="st-face" style="' + secFaceBg(sec) + '"></span><b class="st-nm">' + esc(sec.name) + '</b>' +
        '<span class="st-role">' + esc(sec.role) + '</span></div>' +
        '<div class="st-step">' + dots + '<em>' + (step + 1) + ' / ' + n + '</em></div></div>' +
      '<h1 class="st-title">' + s.t + '</h1>' +
      '<div class="st-say">“' + esc(s.say.replace('{name}', sec.name)) + '”</div>' +
      '<div class="st-txt">' + b + '</div>' +
      '<div class="st-foot"><span class="st-hint">건너뛰어도 비서실에서 다시 볼 수 있어요</span>' +
        '<div class="st-btns"><button class="st-btn" data-act="sectskip">건너뛰기</button>' +
        (step > 0 ? '<button class="st-btn" data-act="sectprev">이전</button>' : '') +
        '<button class="st-btn go" data-act="sectnext">' + (step === n - 1 ? '시작' : '다음 ›') + '</button></div></div>';
  }
  function secTutOpen(step) {
    var x = secState();
    if (!document.getElementById('m-sec')) { return; }
    step = clamp(step || 0, 0, secTutDef().length - 1);
    x.tut.step = step;
    secStagePaint('a', secTutPanelHTML(step));
  }
  function secTutFinish() {
    var x = secState();
    x.tut.done = true; x.tut.step = 0; x.tut.runs = (x.tut.runs || 0) + 1;
    save();
    secAnimatedClose(function () {
      renderHeader();
      if (currentTab === 'home') { renderHome(); }
      toast('비서 브리핑 완료 · 언제든 [👩 비서]에서 다시 볼 수 있습니다');
    });
  }
  /* v104 — 세이브 정리로 새로 시작한 구단에 한 번만 보이는 안내(확인 버튼 1개).
     390×844(세로 회전 안내 뒤)·844×390 어느 쪽에서도 잘리지 않게 짧은 카드 한 장으로 둔다. */
  function wipNoticeOpen() {
    var ov = document.getElementById('modal');
    if (!ov || !global.__DS_WIPED) { return false; }
    if (String(ov.className).indexOf('on') >= 0) { return false; }
    ov.className = 'on';
    ov.innerHTML = '<div class="sheet wip-sheet"><div class="wip-wrap">' +
      '<span class="wip-tag">테스트 기간 개편</span>' +
      '<h3 class="wip-h">세이브 정리 안내</h3>' +
      '<p class="wip-msg">테스트 기간 개편으로 처음부터 시작합니다 — 새로워진 창단식으로 구단을 다시 만들어 보세요!</p>' +
      '<p class="wip-sub">1시즌 이상 진행한 구단의 세이브는 그대로 이어집니다.</p>' +
      '<button class="btn primary wide" data-act="wipok">확인</button>' +
      '</div></div>';
    ov.scrollTop = 0;
    return true;
  }

  /* 첫 시작에만  번 — 이미 경기를 치른 세이브는 부르지 않는다 */
  function secTutMaybeStart() {
    var x = secState();
    if (x.tut.done && fdFlowStep() === 'tut') { return false; }
    if (S.totals && S.totals.matches > 0) { x.tut.done = true; save(); return false; }
    global.setTimeout(function () {
      if (!S || !S.totals || S.totals.matches > 0) { return; }
      /* v104 — 구세대 세이브를 지우고 새로 시작한 구단: 창단식 앞에 1회만 안내한다.
         확인을 누르면 창단식 3단계(구단명 → 감독 → 드래프트)가 그대로 이어진다. */
      if (global.__DS_WIPED && wipNoticeOpen()) { return; }
      if (document.getElementById('modal') && document.getElementById('modal').className === 'on') { return; }
      var app = document.getElementById('app');
      if (app && app.classList.contains('in-match')) { return; }
      /* v102 — 새 구단은 브리핑보다 먼저 창단식 3단계를 차례로 거친다
         (구단명·유니폼 → C급 감독 택1 → 창단 드래프트 → 첫 브리핑). 무대를 못 열면 브리핑으로 넘어간다 */
      var st = fdFlowStep();
      if (st === 'country' && fdCountryOpen()) { return; }
      if (st === 'club' && secFoundOpen()) { return; }
      if (st === 'mgr' && fdMgrOpen()) { return; }
      if (st === 'draft' && fdDraftOpen()) { return; }
      secTutOpen(x.tut.step || 0);
    }, 620);
    return true;
  }

  /* ═════════════ v91 — 창단식(새 게임 첫 위자드) ═════════════
     호진님 요청: "창단, 연출강화 쭉쭉 이어나가" — 키링 리뷰의 창단 위자드.
       · 새 게임을 시작하면 비서 한하늘이 첫 브리핑 **전에** 한 번 물어본다:
         “감독님, 먼저 우리 구단 이름과 유니폼부터 정하고 시작할까요?”
       · 구단명 직접 입력 + 추천 이름 원탭 칩 4개 — 844×390 모바일 키보드 부담을 줄인다
       · 유니폼(셔츠·반바지) 색과 엠블럼을 고르면 오른쪽 구단 카드가 **실시간**으로 바뀐다
       · [창단 완료] → S.club 에 즉시 반영·저장하고 같은 무대에서 비서 첫 브리핑 1단계로 이어진다
       · 이미 경기를 치렀거나 이름/유니폼/엠블럼을 바꾼 세이브는 대상이 아니다(clubFounded).
     재료는 기존 '클럽 → 구단 꾸미기'와 같은 DS.KIT_COLORS · DS.EMBLEMS · DS.Art.drawEmblem. */
  var FD_SUGGEST = ['꼬마일레븐 FC', '번개 유나이티드', '에메랄드 FC', '하늘바람 FC'];
  var FD_DEFAULT = { name: '꼬마일레븐 FC', shirt: '#c8432f', shorts: '#16241f', emblem: 'bolt' };
  /* v108 — 시작 국가에 따라 기본 구단명·추천 이름이 달라진다(한국은 기존 그대로) */
  function fdDefaultName() {
    return (DS.Country && DS.Country.code && DS.Country.code !== 'KR') ? 'Little Eleven FC' : '꼬마일레븐 FC';
  }
  /* 구단명 최대 글자 — 한국어 12자, 라틴 문자는 24자(영어 이름이 12자에서 잘리지 않게) */
  function fdNameMax() {
    return (DS.Country && DS.Country.code && DS.Country.code !== 'KR') ? 24 : 12;
  }
  function fdSuggest() {
    if (DS.Country && DS.Country.suggest) { return DS.Country.suggest(DS.Country.code); }
    return FD_SUGGEST;
  }
  var foundDraft = null;

  /* 창단식 대상인가 — 경기를 치렀거나 이미 자기 구단을 꾸민 세이브는 '창단 완료'로 본다 */
  function clubFounded() {
    if (S.totals && S.totals.matches > 0) { return true; }
    if (!S.club) { return false; }
    if (S.club.name && S.club.name !== fdDefaultName() && S.club.name !== '꼬마일레븐 FC') { return true; }
    if (S.club.emblem && S.club.emblem !== FD_DEFAULT.emblem) { return true; }
    if (S.club.kit && S.club.kit.shirt && S.club.kit.shirt !== FD_DEFAULT.shirt) { return true; }
    return false;
  }

  function fdDraft() {
    if (!foundDraft) {
      var c = S.club || {}, k = c.kit || {};
      foundDraft = {
        name: c.name || fdDefaultName(),
        shirt: k.shirt || FD_DEFAULT.shirt,
        shorts: k.shorts || FD_DEFAULT.shorts,
        emblem: c.emblem || FD_DEFAULT.emblem
      };
    }
    return foundDraft;
  }

  /* ═════════════ v108 — 창단식 0단계: 시작 국가 ═════════════
     16개국 중 하나를 고르면 그 나라 1·2부 리그(39팀)와 현지 이름 풀이 만들어진다.
     경기를 치르기 전 단계라 상태를 새로 만들어도 잃는 진행이 없다(입력 전). */
  function fdCountryHTML() {
    var L = (DS.Country && DS.Country.LIST) || [], i, c, cards = '';
    var lang = (DS.I18N && DS.I18N.lang) || 'ko';
    for (i = 0; i < L.length; i++) {
      c = L[i];
      var nm = (c.name && (c.name[lang] || c.name.en)) || c.code;
      cards += '<button class="fdc-card' + (DS.Country && DS.Country.code === c.code ? ' on' : '') + '" data-act="fdcountry" data-c="' + c.code + '">' +
        '<span class="fdc-f">' + c.flag + '</span>' +
        '<b class="fdc-n">' + esc(nm) + '</b>' +
        '<em class="fdc-k">' + c.code + '</em>' +
        '<span class="fdc-l">' + DS.I18N.t('1·2부 리그 39팀') + '</span></button>';
    }
    return '<div class="fdw-wrap fdc-wrap">' +
      '<div class="st-head"><div class="st-who"><span class="st-face" style="' + secFaceBg(secCur()) + '"></span>' +
        '<b class="st-nm">' + esc(secCur().name) + '</b><span class="st-role">' + esc(secCur().role) + '</span></div>' +
        '<div class="st-step"><i class="on"></i><em>' + DS.I18N.t('창단식') + '</em></div></div>' +
      '<h1 class="st-title">' + DS.I18N.t('감독님, 어느 나라에서 첫 휘슬을 불까요?') + '</h1>' +
      '<div class="st-say">“' + DS.I18N.t('국기 하나만 골라 주세요. 그 나라 1·2부 리그와 선수 이름이 알아서 만들어집니다. 나중에 새 게임에서 다시 고를 수 있는데, 여기서 바꾸시는 분은 아직 못 봤습니다.') + '”</div>' +
      '<div class="fdc-grid">' + cards + '</div>' +
      '<div class="st-foot"><span class="st-hint">' + DS.I18N.t('구단·선수 이름은 모두 창작이라 실존 팀·선수와 관계없습니다') + '</span>' +
        '<div class="st-btns"><button class="st-btn" data-act="fdcountry" data-c="KR">' + DS.I18N.t('한국으로 시작') + '</button></div></div></div>';
  }
  function fdCountryOpen() {
    if (!document.getElementById('m-sec')) { return false; }
    secStagePaint('f', fdCountryHTML(), false);
    return true;
  }
  /* 나라 선택 → 그 나라 리그로 새 게임 상태를 만든다(경기 전이라 안전) */
  function fdCountryPick(code) {
    code = String(code || 'KR').toUpperCase();
    if (DS.Country) { DS.Country.setPending(code); }
    defaultState();
    S.country = code;
    EXTRA = {};
    var x = secState();
    x.country = true;
    foundDraft = null;
    save();
    renderHeader();
    secFoundOpen();
    return code;
  }

  function secFoundHTML() {
    var d = fdDraft(), i, chips = '', swA = '', swB = '', embs = '', e;
    var fds = fdSuggest();
    for (i = 0; i < fds.length; i++) {
      chips += '<button class="fdw-chip' + (d.name === fds[i] ? ' on' : '') + '" data-act="fdchip" data-n="' +
        esc(fds[i]) + '">' + esc(fds[i]) + '</button>';
    }
    /* v94 — 구단주 응원 팩 보유 시 전용 색 2종·엠블럼(월계관)까지 함께 보인다 */
    var fdKit = DS.kitColorsFor(iapOwns('owner_pack'));
    var fdEmb = DS.emblemsFor(iapOwns('owner_pack'));
    for (i = 0; i < fdKit.length; i++) {
      swA += '<button class="fdw-sw' + (d.shirt === fdKit[i] ? ' on' : '') + (DS.KIT_COLORS_OWNER.indexOf(fdKit[i]) >= 0 ? ' own' : '') + '" style="background:' + fdKit[i] +
        '" data-act="fdshirt" data-c="' + fdKit[i] + '" aria-label="유니폼 색 ' + fdKit[i] + '"></button>';
      swB += '<button class="fdw-sw sm' + (d.shorts === fdKit[i] ? ' on' : '') + (DS.KIT_COLORS_OWNER.indexOf(fdKit[i]) >= 0 ? ' own' : '') + '" style="background:' + fdKit[i] +
        '" data-act="fdshorts" data-c="' + fdKit[i] + '" aria-label="반바지 색 ' + fdKit[i] + '"></button>';
    }
    for (i = 0; i < fdEmb.length; i++) {
      e = fdEmb[i];
      embs += '<button class="fdw-emb' + (d.emblem === e.id ? ' on' : '') + '" data-act="fdemb" data-e="' + e.id +
        '" title="' + esc(e.name) + '" aria-label="엠블럼 ' + esc(e.name) + '">' +
        '<canvas width="24" height="27" data-emblem="' + e.id + '" data-kit="' + d.shirt + '|' + DS.Art.shade(d.shirt, 80) + '"></canvas></button>';
    }
    return '<div class="fdw-wrap">' +
      '<div class="st-head"><div class="st-who"><span class="st-face" style="' + secFaceBg(secCur()) + '"></span>' +
        '<b class="st-nm">' + esc(secCur().name) + '</b><span class="st-role">' + esc(secCur().role) + '</span></div>' +
        '<div class="st-step"><i class="on"></i><em>창단식</em></div></div>' +
      '<h1 class="st-title">감독님, 우리 <b>구단</b>을 창단합니다</h1>' +
      '<div class="st-say">“감독님, 지갑은 얇아도 이름은 길게 짓는 게 좋습니다. 우리 구단 이름과 유니폼부터 정하고 시작하실까요?”</div>' +
      '<div class="fdw-body"><div class="fdw-left">' +
        '<div class="fdw-field"><label for="fdw-name">구단명</label>' +
          '<span class="fdw-count" id="fdw-count">' + (d.name || '').length + ' / ' + fdNameMax() + '</span>' +
          '<input id="fdw-name" maxlength="' + fdNameMax() + '" value="' + esc(d.name) + '" placeholder="예) 꼬마일레븐 FC" autocomplete="off" spellcheck="false"></div>' +
        '<div class="fdw-chips">' + chips + '</div>' +
        '<div class="fdw-row"><span class="fdw-lab">유니폼</span><div class="fdw-sws" id="fdw-shirt">' + swA + '</div></div>' +
        '<div class="fdw-row"><span class="fdw-lab">반바지</span><div class="fdw-sws" id="fdw-shorts">' + swB + '</div></div>' +
        '<div class="fdw-row"><span class="fdw-lab">엠블럼</span><div class="fdw-embs" id="fdw-emb">' + embs + '</div></div>' +
      '</div><div class="fdw-right"><div class="fdw-card">' +
        '<span class="fdw-tag">MY CLUB</span>' +
        '<canvas id="fdw-emblem" width="92" height="104" aria-label="구단 엠블럼 미리보기"></canvas>' +
        '<b id="fdw-name-pv">' + esc(d.name || '이름 없음') + '</b>' +
        '<div class="fdw-kit"><i id="fdw-shirt-pv" style="background:' + d.shirt + '"></i>' +
          '<i id="fdw-shorts-pv" style="background:' + d.shorts + '"></i><em>홈 유니폼</em></div>' +
        '<span class="fdw-set">구단명 · 유니폼 · 엠블럼이 그대로 저장됩니다</span>' +
      '</div></div></div>' +
      '<div class="st-foot"><span class="st-hint">이름은 [클럽 → 구단 꾸미기]에서 언제든 바꿀 수 있어요. 유니폼 색은 세탁해도 안 바뀝니다</span>' +
        '<div class="st-btns"><button class="st-btn" data-act="fdskip">나중에</button>' +
        '<button class="st-btn go" data-act="fddone">창단 완료</button></div></div></div>';
  }

  /* 미리보기만 다시 칠한다 — 입력 중인 <input>의 포커스·커서를 건드리지 않는다 */
  function fdPaint() {
    var d = fdDraft(), i, els, cv = document.getElementById('fdw-emblem');
    var nm = document.getElementById('fdw-name-pv'), cnt = document.getElementById('fdw-count');
    var sh = document.getElementById('fdw-shirt-pv'), so = document.getElementById('fdw-shorts-pv');
    if (cv && DS.Art && DS.Art.drawEmblem) {
      DS.Art.drawEmblem(cv, d.emblem, { shirt: d.shirt, trim: DS.Art.shade(d.shirt, 80) });
    }
    if (nm) { nm.textContent = d.name || '이름 없음'; }
    if (cnt) { cnt.textContent = (d.name || '').length + ' / ' + fdNameMax(); }
    if (sh) { sh.style.background = d.shirt; }
    if (so) { so.style.background = d.shorts; }
    els = document.querySelectorAll('#m-sec .fdw-chips .fdw-chip');
    for (i = 0; i < els.length; i++) { els[i].classList.toggle('on', els[i].getAttribute('data-n') === d.name); }
    els = document.querySelectorAll('#m-sec #fdw-shirt .fdw-sw');
    for (i = 0; i < els.length; i++) { els[i].classList.toggle('on', els[i].getAttribute('data-c') === d.shirt); }
    els = document.querySelectorAll('#m-sec #fdw-shorts .fdw-sw');
    for (i = 0; i < els.length; i++) { els[i].classList.toggle('on', els[i].getAttribute('data-c') === d.shorts); }
    els = document.querySelectorAll('#m-sec #fdw-emb .fdw-emb');
    for (i = 0; i < els.length; i++) { els[i].classList.toggle('on', els[i].getAttribute('data-e') === d.emblem); }
    /* 엠블럼 미리보기 캔버스(작은 칩들)는 키트 색이 바뀌면 함께 다시 그린다 */
    els = document.querySelectorAll('#m-sec #fdw-emb canvas[data-emblem]');
    for (i = 0; i < els.length; i++) { els[i].setAttribute('data-kit', d.shirt + '|' + DS.Art.shade(d.shirt, 80)); }
    if (typeof paintEmblems === 'function') {
      var box = document.getElementById('m-sec');
      if (box) { paintEmblems(box); }
    }
  }

  function fdBind() {
    var inp = document.getElementById('fdw-name');
    if (!inp || inp.__fd) { return; }
    inp.__fd = true;
    inp.addEventListener('input', function () {
      var d = fdDraft();
      d.name = (inp.value || '').slice(0, fdNameMax());
      fdPaint();
    });
    inp.addEventListener('keydown', function (e) {
      if (!e || e.key !== 'Enter' || e.isComposing || e.keyCode === 229) { return; }
      if (e.preventDefault) { e.preventDefault(); }
      fdDone();
    });
  }

  function secFoundOpen() {
    if (!document.getElementById('m-sec')) { return false; }
    foundDraft = null;
    secStagePaint('f', secFoundHTML(), false);
    fdBind();
    fdPaint();
    return true;
  }

  function fdDone() {
    var d = fdDraft(), inp = document.getElementById('fdw-name');
    var name = ((inp && inp.value) || d.name || '').trim().slice(0, fdNameMax());
    if (name.length < 2) {
      toast('구단명은 2자 이상이어야 합니다.');
      if (inp) { try { inp.focus(); } catch (e) { /* 무시 */ } }
      return null;
    }
    if (!S.club) { S.club = { name: fdDefaultName(), emblem: FD_DEFAULT.emblem,
      kit: { shirt: FD_DEFAULT.shirt, shorts: FD_DEFAULT.shorts, trim: '#f0e6cc' } }; }
    if (!S.club.kit) { S.club.kit = { shirt: FD_DEFAULT.shirt, shorts: FD_DEFAULT.shorts, trim: '#f0e6cc' }; }
    S.club.name = name;
    S.club.emblem = d.emblem;
    S.club.kit.shirt = d.shirt;
    S.club.kit.shorts = d.shorts;
    S.club.kit.trim = DS.Art.shade(d.shirt, 80);
    if (!S.dex) { S.dex = { players: {}, emblems: {}, kits: {} }; }
    if (!S.dex.emblems) { S.dex.emblems = {}; }
    if (!S.dex.kits) { S.dex.kits = {}; }
    S.dex.emblems[d.emblem] = 1;
    S.dex.kits[d.shirt] = 1;
    secState().found = true;
    foundDraft = null;
    save();
    renderHeader();
    /* v102 — 같은 무대에서 이어서 C급 감독 택1(2단계)로 넘어간다 */
    global.setTimeout(function () {
      var ov = document.getElementById('m-sec');
      if (!ov || !ov.classList.contains('on')) { return; }
      if (!secState().mgrPick) { fdMgrOpen(); } else { fdDraftOpen(); }
    }, 240);
    return { name: name, emblem: d.emblem, shirt: d.shirt, shorts: d.shorts };
  }

  /* [나중에] — 기본 구단으로 시작하고 창단식은 다시 띄우지 않는다(꾸미기는 클럽에서) */
  function fdSkip() {
    var x = secState();
    x.found = true;
    x.mgrPick = true;
    x.draft = true;
    foundDraft = null;
    save();
    secStagePaint('a', secTutPanelHTML(0));
    toast('기본 구단으로 시작합니다 · [클럽 → 구단 꾸미기]에서 언제든 바꿀 수 있어요');
    /* v102c — 창단식을 건너뛰어도 구단은 출발했다. 오프닝 4컷은 이 자리에서 */
    opAfterFounding(900, true);
    return true;
  }

  /* ═════════════ v102 — 창단식 2단계: C급 감독 택1 · 3단계: 창단 드래프트 ═════════════
     호진님 지시: "창단식때 c급 감독들중 택1" · "핵심 선수 3~5명을 카드로 직접 뒤집어 뽑는 창단식 드래프트".
       · 구단명·유니폼(1단계)을 마치면 → C급(동) 감독 3명 중 1명 취임(2단계) → 선수 5명 드래프트(3단계) → 첫 브리핑.
       · 감독 후보는 전술 성향·고유 포메이션이 서로 다른 3명(세이브에 고정 — 다시 열어도 같은 후보).
       · 취임하면 그 감독의 포메이션으로 선발을 새로 짠다(첫 경기 전이라 사용자가 짠 선발이 없다).
       · 드래프트는 ST·CF·CM·CB·GK 5장. 카드를 뒤집어 공개하고, 마음에 안 들면 무료 재추첨 1회.
       · 뽑힌 선수는 같은 포지션 그룹의 가장 약한 선수(벤치 우선)를 대신해 18명을 지킨다. */
  var fdMgrCand = null;
  var fdDraftCards = null;
  var fdDraftFlips = [];
  var fdDraftReroll = 1;
  var fdDraftAdded = [];
  var fdDraftHasCF = false;
  /* v102b — 광고 리롤 상한. 두 화면 모두 3회(광고는 하루 제한 없이 5초 시청 확인만) */
  var FD_MGR_AD_MAX = 3;
  var FD_DRAFT_AD_MAX = 3;
  function fdAdLeft(kind) {
    var x = secState();
    if (kind === 'mgr') { return Math.max(0, FD_MGR_AD_MAX - (x.mgrAd | 0)); }
    return Math.max(0, FD_DRAFT_AD_MAX - (x.draftAd | 0));
  }
  function fdMgrSeenAdd(ids) {
    var x = secState(), i;
    if (!Array.isArray(x.mgrSeen)) { x.mgrSeen = []; }
    for (i = 0; i < ids.length; i++) { if (x.mgrSeen.indexOf(ids[i]) < 0) { x.mgrSeen.push(ids[i]); } }
  }

  function fdFlowStep() {
    var x = secState();
    if (!x.found) { return x.country ? 'club' : 'country'; }
    if (!x.mgrPick) { return 'mgr'; }
    if (!x.draft) { return 'draft'; }
    return 'tut';
  }

  /* ── 감독 후보 3명 — 동급 중 전술 성향이 서로 다른 3명 ── */
  function fdMgrPool() {
    var x = secState(), i, id, m, seen = {}, pool = [], out = [];
    if (fdMgrCand && fdMgrCand.length === 3) { return fdMgrCand; }
    if (Array.isArray(x.mgrCand) && x.mgrCand.length === 3) { fdMgrCand = x.mgrCand.slice(); fdMgrSeenAdd(fdMgrCand); return fdMgrCand; }
    for (i = 0; i < DS.MANAGERS.length; i++) {
      if (DS.MANAGERS[i].rarity === 'dong') { pool.push(DS.MANAGERS[i].id); }
    }
    pool = U.shuffle(pool);
    for (i = 0; i < pool.length && out.length < 3; i++) {
      m = DS.managerOf(pool[i]);
      if (seen[m.tacticStyle]) { continue; }
      seen[m.tacticStyle] = 1; out.push(m.id);
    }
    for (i = 0; i < pool.length && out.length < 3; i++) {
      if (out.indexOf(pool[i]) < 0) { out.push(pool[i]); }
    }
    x.mgrCand = out.slice();
    fdMgrCand = x.mgrCand;
    fdMgrSeenAdd(out);
    return fdMgrCand;
  }

  /* ── v102b — 광고를 본 뒤 다른 C급 감독 3명으로 교체(이미 본 후보는 피한다) ── */
  function fdMgrReroll() {
    var x = secState(), seen = x.mgrSeen || [], cur = (x.mgrCand || []).slice();
    var i, pool = [], out = [], m, styles = {}, all;
    for (i = 0; i < DS.MANAGERS.length; i++) {
      if (DS.MANAGERS[i].rarity === 'dong' && seen.indexOf(DS.MANAGERS[i].id) < 0) { pool.push(DS.MANAGERS[i].id); }
    }
    pool = U.shuffle(pool);
    for (i = 0; i < pool.length && out.length < 3; i++) {
      m = DS.managerOf(pool[i]);
      if (styles[m.tacticStyle]) { continue; }
      styles[m.tacticStyle] = 1; out.push(m.id);
    }
    for (i = 0; i < pool.length && out.length < 3; i++) { if (out.indexOf(pool[i]) < 0) { out.push(pool[i]); } }
    if (out.length < 3) {
      /* 동급 후보가 바닥났다 — 지금 화면에 없는 동급 감독으로 채워 3명은 늘 유지한다 */
      all = [];
      for (i = 0; i < DS.MANAGERS.length; i++) { if (DS.MANAGERS[i].rarity === 'dong') { all.push(DS.MANAGERS[i].id); } }
      all = U.shuffle(all);
      for (i = 0; i < all.length && out.length < 3; i++) {
        if (out.indexOf(all[i]) < 0 && cur.indexOf(all[i]) < 0) { out.push(all[i]); }
      }
      for (i = 0; i < all.length && out.length < 3; i++) { if (out.indexOf(all[i]) < 0) { out.push(all[i]); } }
    }
    x.mgrCand = out.slice();
    fdMgrCand = x.mgrCand;
    fdMgrSeenAdd(out);
    save();
    return out;
  }
  function fdMgrAdReroll() {
    var left = fdAdLeft('mgr');
    if (left <= 0) { toast('광고 리롤은 ' + FD_MGR_AD_MAX + '회까지예요 — 이 후보들 중에서 골라 주세요.'); return false; }
    if (!DS.IAP || !DS.IAP.adWatch) { toast('광고를 불러올 수 없습니다.'); return false; }
    var r = DS.IAP.adWatch('C급 감독 후보 다시 뽑기', '새 후보 세 분을 모아 드립니다 — 방금 본 분들은 빼고요', '📺', function (res) {
      if (!res || !res.ok) { return; }
      var x = secState();
      x.mgrAd = (x.mgrAd | 0) + 1;
      fdMgrReroll();
      if (document.getElementById('m-sec')) { secStagePaint('f', fdMgrHTML(), false); }
      toast('📺 새 감독 후보 세 분을 모셨습니다 · 광고 리롤 ' + x.mgrAd + '/' + FD_MGR_AD_MAX);
    });
    if (r && r.error === 'busy') { toast('광고 화면이 이미 열려 있어요.'); return false; }
    return !!(r && r.ok);
  }

  var FD_TS_ICON = { gegenpress: '🔥', tikitaka: '🔁', counter: '🛡', wingplay: '🚀', hybrid3241: '🧩', direct: '🎯', balanced: '⚖' };

  /* v117 — 감독의 고유 포메이션 3개 배지(창단식 · 감독실 · 영입 카드 공통) */
  function form3BadgesHTML(m, cls) {
    var list = DS.managerFormations(m), i, h = '', f;
    for (i = 0; i < list.length; i++) {
      f = DS.FORMATIONS[list[i]];
      h += '<span class="f3b' + (i === 0 ? ' p' : '') + '" title="' + esc(list[i] + (f && f.tag ? ' · ' + f.tag : '')) + '">' + esc(list[i]) + '</span>';
    }
    return '<span class="f3s ' + (cls || '') + '">' + h + '</span>';
  }

  function fdMgrCardHTML(m) {
    var R = DS.RARITY[m.rarity] || DS.RARITY.dong;
    var ts = DS.tacticStyle(m.tacticStyle), i, tags = '';
    for (i = 0; i < (m.traits || []).length && i < 2; i++) {
      var tr = DS.managerTrait(m.traits[i].k);
      tags += '<span class="fdm-tag" style="color:' + tr.color + '">' + tr.icon + ' ' + tr.name + ' +' + m.traits[i].v + '</span>';
    }
    return '<button class="fdm-card" data-act="fdmpick" data-id="' + m.id + '">' +
      '<span class="fdm-art"><img src="' + DS.Art.assetPrefix + 'assets/managers/' + m.id + '.png" alt="" draggable="false"></span>' +
      '<span class="fdm-body">' +
        '<span class="fdm-top"><b>' + esc(m.name) + '</b><em>' + m.age + '세</em>' +
          '<i class="fdm-rar" style="color:' + R.color + ';background:' + R.color + '22">' + R.name + '급</i></span>' +
        '<span class="fdm-style">' + (FD_TS_ICON[m.tacticStyle] || '⚽') + ' ' + esc(ts.name) + mgrLockChip(m) + '</span>' +
        form3BadgesHTML(m, 'fdm-f3') +
        '<span class="fdm-line">“' + esc(m.tacticLine) + '”</span>' +
        '<span class="fdm-tags">' + tags + '</span>' +
        '<span class="fdm-go">이 감독님과 시작</span>' +
      '</span></button>';
  }
  function fdMgrHTML() {
    var ids = fdMgrPool(), i, cards = '';
    for (i = 0; i < ids.length; i++) { cards += fdMgrCardHTML(DS.managerOf(ids[i])); }
    return '<div class="fdw-wrap"><div class="st-head"><div class="st-who"><span class="st-face" style="' + secFaceBg(secCur()) + '"></span>' +
        '<b class="st-nm">' + esc(secCur().name) + '</b><span class="st-role">' + esc(secCur().role) + '</span></div>' +
        '<div class="st-step"><i class="on"></i><i></i><i></i><em>2 / 3</em></div></div>' +
      '<h1 class="st-title">감독님을 모실 <b>수석급 감독</b>을 골라 주세요</h1>' +
      '<div class="st-say">“세 분 모두 동급이라 몸값은 같습니다. 전술 색만 다르니, 마음에 드는 색으로 고르세요.”</div>' +
      '<div class="st-say tc-tut">“감독님과 같은 성향 선수를 3·5·7·9·11명 모으면 팀컬러 시너지(×1.5)가 붙습니다! 성향끼리 물고 물리는 상성도 있으니, 상대 색깔은 경기 전에 확인하세요 — 이기고 나서 확인하면 늦습니다.”</div>' +
      '<div class="fdm-grid">' + cards + '</div>' +
      '<div class="st-foot"><span class="st-hint">취임하시면 그 감독의 포메이션으로 첫 선발을 짜 드립니다. 감독 교체는 다음 이적시장에서요</span>' +
        '<div class="st-btns"><button class="st-btn" data-act="fdmgrad"' + (fdAdLeft('mgr') > 0 ? '' : ' disabled') + '>📺 광고 보고 감독 리롤 <b class="fd-adn">' + fdAdLeft('mgr') + '/' + FD_MGR_AD_MAX + '</b></button>' +
        '<button class="st-btn" data-act="fdmgrlater">기본 감독으로</button></div></div></div>';
  }
  function fdMgrOpen() {
    if (!document.getElementById('m-sec')) { return false; }
    secStagePaint('f', fdMgrHTML(), false);
    return true;
  }
  function fdMgrPick(id) {
    var m = DS.managerOf(id);
    if (!m) { return; }
    S.manager = m.id;
    S.managers = [m.id];
    S.mgrCand = [];
    if (DS.FORMATIONS[m.formation]) {
      S.formation = m.formation;
      S.lineup = autoLineup(S.squad, S.formation);
      S.bench = autoBench(S.squad, S.lineup);
      autoRoles();
    }
    var x = secState();
    x.mgrPick = true;
    x.mgrCand = [];
    fdMgrCand = null;
    save();
    fdDraftReset();
    fdDraftOpen();
  }
  function fdMgrLater() {
    var m = DS.managerOf('m01');
    S.manager = m.id;
    S.managers = [m.id];
    S.mgrCand = [];
    /* v117 — 기본 감독(m01)의 주력 대형으로 맞춘다(예전엔 4-2-3-1 이 남아 감독 3개 밖이 됐다) */
    if (DS.FORMATIONS[m.formation]) {
      S.formation = m.formation;
      S.lineup = autoLineup(S.squad, S.formation);
      S.bench = autoBench(S.squad, S.lineup);
      autoRoles();
    }
    secState().mgrPick = true;
    save();
    fdDraftReset();
    fdDraftOpen();
  }

  /* ── 창단 드래프트 — 카드 5장(ST·CF·CM·CB·GK)을 뒤집어 공개 ── */
  function fdDraftReset() {
    fdDraftCards = null;
    fdDraftFlips = [];
    fdDraftReroll = 1;
    fdDraftAdded = [];
  }
  function fdDraftPlayer(pos, minEun) {
    var r = Math.random(), rarity = r < 0.06 ? 'geum' : (r < 0.50 ? 'eun' : 'dong');
    if (minEun && rarity === 'dong') { rarity = 'eun'; }
    var roleMap = { GK: 'sweeper', CB: 'bpd', LB: 'wingback', RB: 'wingback', DM: 'regista', CM: 'b2b', AM: 'false9', LWF: 'inverted', RWF: 'inverted', CF: 'false9', ST: 'poacher' };
    var p = DS.makePlayer({ pos: pos, rarity: rarity, age: 18 + Math.floor(Math.random() * 4), tenure: 1, role: roleMap[pos] || null });
    /* 창단 드래프트는 '키울 재미'가 있어야 한다 — 등급별 OVR 밴드를 지킨다(금 69~76 · 은 63~70 · 동 58~64) */
    var band = rarity === 'geum' ? [69, 76] : (rarity === 'eun' ? [63, 70] : [58, 64]);
    var guard = 0, keys = ['s', 't', 'p'], k, j, big;
    while (DS.rawRating(p) > band[1] && guard++ < 120) {
      /* v102b — 가장 큰 스탯부터 1씩 깎는다. 예전엔 셋 중 하나가 3이면 멈춰 밴드 위(은 71 등)가 나왔다 */
      big = keys[0];
      for (j = 1; j < keys.length; j++) { if (p[keys[j]] > p[big]) { big = keys[j]; } }
      if (p[big] <= 3) { break; }
      p[big] = p[big] - 1;
    }
    while (DS.rawRating(p) < band[0] && guard++ < 120) {
      k = keys[Math.floor(Math.random() * 3)];
      if (p[k] < 10) { p[k] = p[k] + 1; } else if (p.s >= 10 && p.t >= 10 && p.p >= 10) { break; }
    }
    p.stats = DS.statSheet(p);
    var rng = DS.potRangeOf(p);
    DS.fitPot(p, Math.round(rng[0] + (rng[1] - rng[0]) * 0.7));
    return p;
  }
  function fdDraftPositions() {
    /* 항상 ST·CF·CM·CB·GK 다섯 장 — 새 구단이 CF 포메이션도 바로 써 볼 수 있게 CF를 꼭 넣는다 */
    return ['ST', 'CF', 'CM', 'CB', 'GK'];
  }
  function fdNameTaken(name) {
    var i, list = [S.squad, (S.youth && S.youth.intake) || [], (S.youth && S.youth.gradAsk) || []];
    for (var j = 0; j < list.length; j++) {
      for (i = 0; i < list[j].length; i++) { if (list[j][i] && list[j][i].name === name) { return true; } }
    }
    if (fdDraftCards) { for (i = 0; i < fdDraftCards.length; i++) { if (fdDraftCards[i].p && fdDraftCards[i].p.name === name) { return true; } } }
    return false;
  }
  function fdDraftRoll() {
    var i, list = [], anyEun = false, pos = fdDraftPositions(), used, free, guard;
    for (i = 0; i < pos.length; i++) {
      list.push({ pos: pos[i], p: fdDraftPlayer(pos[i], false) });
      if (list[i].p.rarity !== 'dong') { anyEun = true; }
    }
    /* 최소 1명은 은급 이상 — 창단 선물이 전부 동급이면 쓸쓸하다 */
    if (!anyEun) { list[list.length - 1].p = fdDraftPlayer('GK', true); }
    /* 새로고침 뒤에는 이름 생성기의 USED 가 비어 있어 기존 선수와 이름이 겹칠 수 있다 — 피해 간다(같은 카드끼리도) */
    for (i = 0; i < list.length; i++) {
      guard = 0;
      while ((fdNameTaken(list[i].p.name) || list.some(function (c, j) { return j < i && c.p.name === list[i].p.name; })) && guard++ < 20) {
        list[i].p.name = DS.randName();
      }
    }
    /* 카드에 보이는 얼굴이 입단 뒤에 바뀌지 않도록 여기서 전역 고유 얼굴을 잡아 둔다 */
    used = faceUsedPics({});
    for (i = 0; i < list.length; i++) {
      var p = list[i].p;
      if (!p.pic || used[p.pic] || !DS.picAllowed(p.pos, p.pic)) {
        free = DS.freeFacePicks(p.pos, used, 1);
        if (free.length) { p.pic = free[0]; }
      }
      used[p.pic] = 1;
    }
    fdDraftCards = list;
    fdDraftFlips = [false, false, false, false, false];
  }
  function fdDraftFlipCount() {
    var i, n = 0;
    for (i = 0; i < fdDraftFlips.length; i++) { if (fdDraftFlips[i]) { n++; } }
    return n;
  }
  function fdDraftCardHTML(c, i) {
    var p = c.p, R = DS.RARITY[p.rarity], ovr = DS.ratingOf(p);
    return '<button class="fdd-card' + (p.rarity === 'geum' ? ' geum' : (p.rarity === 'eun' ? ' eun' : '')) + (fdDraftFlips[i] ? ' on' : '') + '" data-act="fddflip" data-i="' + i + '">' +
      '<span class="fdd-in">' +
        '<span class="fdd-face fdd-back"><b class="fdd-q">?</b><em>' + c.pos + '</em><i>탭해서 공개</i></span>' +
        '<span class="fdd-face fdd-front">' +
          '<span class="fdd-art" style="background-image:url(\'' + DS.Art.portraitSrc(p) + '\')"></span>' +
          '<span class="fdd-rar" style="color:' + R.color + '">' + R.name + '</span>' +
          '<b class="fdd-nm">' + esc(p.name) + '</b>' +
          '<span class="fdd-meta"><i class="fdd-pos">' + p.pos + '</i><b class="fdd-ov">' + ovr + '</b>' +
            '<em class="fdd-age">' + (p.age || 0) + '세</em></span>' +
          '<span class="fdd-pot">잠재 ' + DS.potOf(p) + '</span>' +
        '</span></span></button>';
  }
  function fdDraftHTML() {
    if (!fdDraftCards) { fdDraftRoll(); }
    var i, cards = '', n = fdDraftFlipCount(), m = mgr(), hasCF = false, adLeft = fdAdLeft('draft');
    /* 광고 리롤은 무료 재추첨을 쓸 수 없을 때(이미 썼거나 카드를 뒤집었을 때) 열린다 */
    var adShow = (fdDraftReroll <= 0 || n > 0);
    for (i = 0; i < (DS.FORMATIONS[S.formation] || { slots: [] }).slots.length; i++) {
      if (DS.FORMATIONS[S.formation].slots[i].pos === 'CF') { hasCF = true; }
    }
    fdDraftHasCF = hasCF;
    for (i = 0; i < fdDraftCards.length; i++) { cards += fdDraftCardHTML(fdDraftCards[i], i); }
    return '<div class="fdw-wrap"><div class="st-head"><div class="st-who"><span class="st-face" style="' + secFaceBg(secCur()) + '"></span>' +
        '<b class="st-nm">' + esc(secCur().name) + '</b><span class="st-role">' + esc(secCur().role) + '</span></div>' +
        '<div class="st-step"><i class="on"></i><i class="on"></i><i></i><em>3 / 3</em></div></div>' +
      '<h1 class="st-title">창단 드래프트 — 카드 다섯 장을 뒤집으세요</h1>' +
      '<div class="st-say">“' + DS.I18N.t('{n} 감독님과 함께할 다섯 명을 모셨습니다. 뽑기는 운이지만, 키우는 건 실력입니다. 직접 뒤집어 주세요!', { n: esc(m.name) }) + '”</div>' +
      '<div class="fdd-grid">' + cards + '</div>' +
      '<div class="st-foot"><span class="st-hint">' + (n < 5 ? (5 - n) + '장 남았어요 · 뽑힌 선수는 입단 즉시 1군 명단에 이름을 올려요' : (hasCF ? 'CF는 ' + S.formation + '의 ST 아래 섀도우 자리에 설 수 있어요' : '다섯 명 모두 공개! [드래프트 완료]를 눌러 주세요')) + '</span>' +
        '<div class="st-btns">' +
        (fdDraftReroll > 0 && n === 0 ? '<button class="st-btn" data-act="fddreroll">🔄 무료 재추첨 ' + fdDraftReroll + '/1</button>' : '') +
        (adShow ? '<button class="st-btn ad" data-act="fddad"' + (adLeft > 0 ? '' : ' disabled') + '>📺 광고 보고 선수 리롤 <b class="fd-adn">' + adLeft + '/' + FD_DRAFT_AD_MAX + '</b></button>' : '') +
        '<button class="st-btn go" id="fdd-done" data-act="fddraftdone"' + (n >= 5 ? '' : ' disabled') + '>드래프트 완료</button></div></div></div>';
  }
  function fdDraftOpen() {
    if (!document.getElementById('m-sec')) { return false; }
    secStagePaint('f', fdDraftHTML(), false);
    return true;
  }
  function fdDraftFlip(i, el) {
    var n;
    i = parseInt(i, 10);
    if (!fdDraftCards || i < 0 || i >= fdDraftCards.length || fdDraftFlips[i]) { return; }
    fdDraftFlips[i] = true;
    if (el) { el.classList.add('on'); }
    n = fdDraftFlipCount();
    var btn = document.getElementById('fdd-done');
    if (btn) { if (n >= 5) { btn.removeAttribute('disabled'); } else { btn.setAttribute('disabled', 'disabled'); } }
    var hint = document.querySelector('#m-sec .st-hint');
    if (hint) { hint.textContent = n < 5 ? (5 - n) + '장 남았어요 · 뽑힌 선수는 입단 즉시 1군 명단에 이름을 올려요' : (fdDraftHasCF ? 'CF는 ' + S.formation + '의 ST 아래 섀도우 자리에 설 수 있어요' : '다섯 명 모두 공개! [드래프트 완료]를 눌러 주세요'); }
    /* v102b — 첫 장을 뒤집으면 무료 재추첨 대신 광고 리롤이 자리를 잡는다(뒤집은 채로 막히지 않게)
       — 화면을 다시 그리지 않고 버튼만 끼워 넣어 뒤집기 애니메이션을 끊지 않는다 */
    if (n === 1 && fdDraftReroll > 0) {
      var foot = document.querySelector('#m-sec .st-btns');
      var frb = foot ? foot.querySelector('[data-act="fddreroll"]') : null;
      if (frb) { frb.setAttribute('disabled', 'disabled'); }
      if (foot && !foot.querySelector('[data-act="fddad"]') && document.createElement) {
        var adb = document.createElement('button');
        adb.className = 'st-btn ad';
        adb.setAttribute('data-act', 'fddad');
        adb.innerHTML = '📺 광고 보고 선수 리롤 <b class="fd-adn">' + fdAdLeft('draft') + '/' + FD_DRAFT_AD_MAX + '</b>';
        var done = foot.querySelector('#fdd-done');
        if (done) { foot.insertBefore(adb, done); } else { foot.appendChild(adb); }
        /* 뒤집은 뒤에는 무료 재추첨이 쓸 수 없다 — 옆에 남아 있으면 잠근다 */
      }
    }
  }
  /* ── v102b — 광고를 보면 카드 다섯 장을 새로 뽑는다(뒤집힌 상태는 처음으로) ── */
  function fdDraftAdReroll() {
    var left = fdAdLeft('draft');
    if (left <= 0) { toast('광고 리롤은 ' + FD_DRAFT_AD_MAX + '회까지예요.'); return false; }
    if (!fdDraftCards) { fdDraftRoll(); }
    if (!DS.IAP || !DS.IAP.adWatch) { toast('광고를 불러올 수 없습니다.'); return false; }
    var r = DS.IAP.adWatch('창단 드래프트 카드 다시 뽑기', '새 카드 다섯 장으로 바꿔 드립니다 · 뒤집힌 카드는 처음 상태로 돌아갑니다', '📺', function (res) {
      if (!res || !res.ok) { return; }
      var x = secState();
      x.draftAd = (x.draftAd | 0) + 1;
      fdDraftRoll();
      save();
      if (document.getElementById('m-sec')) { secStagePaint('f', fdDraftHTML(), false); }
      toast('📺 카드 다섯 장을 새로 뽑았습니다 · 광고 리롤 ' + x.draftAd + '/' + FD_DRAFT_AD_MAX);
    });
    if (r && r.error === 'busy') { toast('광고 화면이 이미 열려 있어요.'); return false; }
    return !!(r && r.ok);
  }
  function fdDraftRerollNow() {
    if (fdDraftReroll <= 0 || fdDraftFlipCount() > 0) { toast('카드를 뒤집기 전에만 다시 뽑을 수 있어요.'); return; }
    fdDraftReroll--;
    fdDraftRoll();
    secStagePaint('f', fdDraftHTML(), false);
    toast('🔄 카드 다섯 장을 다시 뽑았습니다 (무료 1회)');
  }
  /* 뽑힌 선수 한 명 입단 — 같은 그룹에서 가장 약한 선수(벤치 우선)를 대신한다 */
  function fdSignPlayer(p) {
    var grp = DS.posGroup(p.pos), i, q, cand = null, cs = 0, score, slot = -1, gone = false, k;
    for (i = 0; i < S.squad.length; i++) {
      q = S.squad[i];
      if (DS.posGroup(q.pos) !== grp) { continue; }
      score = (S.lineup.indexOf(q.id) >= 0 ? 1000 : 0) + DS.ratingOf(q);
      if (!cand || score < cs) { cand = q; cs = score; }
    }
    if (!cand) {
      for (i = 0; i < S.squad.length; i++) {
        q = S.squad[i]; score = (S.lineup.indexOf(q.id) >= 0 ? 1000 : 0) + DS.ratingOf(q);
        if (!cand || score < cs) { cand = q; cs = score; }
      }
    }
    if (cand) {
      slot = S.lineup.indexOf(cand.id);
      gone = true;
    }
    if (!S.dex) { S.dex = { players: {}, emblems: {}, kits: {} }; }
    if (!S.dex.players) { S.dex.players = {}; }
    S.dex.players[p.name] = 1;
    ensureUniquePic(p);
    S.squad.push(p);
    if (gone) {
      S.squad.splice(S.squad.indexOf(cand), 1);
      S.bench = S.bench.filter(function (id) { return id !== cand.id; });
      if (S.roles) { for (k in S.roles) { if (S.roles[k] === cand.id) { S.roles[k] = p.id; } } }
      if (slot >= 0) { S.lineup[slot] = p.id; }
      p.replaced = cand.name;
    }
    return p;
  }
  function fdDraftDone() {
    if (!fdDraftCards || fdDraftFlipCount() < fdDraftCards.length) { toast('카드 다섯 장을 모두 뒤집어 주세요.'); return; }
    var i, p;
    fdDraftAdded = [];
    for (i = 0; i < fdDraftCards.length; i++) {
      p = fdDraftCards[i].p;
      fdSignPlayer(p);
      fdDraftAdded.push(p);
    }
    /* 새 감독 포메이션에 맞춰 선발을 한 번 더 짠다 — 뽑힌 CF가 제자리에 서게 */
    S.lineup = autoLineup(S.squad, S.formation);
    S.bench = autoBench(S.squad, S.lineup);
    autoRoles();
    secState().draft = true;
    save();
    renderHeader();
    secStagePaint('f', fdDraftDoneHTML(), false);
    /* v102c — 구단 창단 완료(구단명·유니폼 → 감독 → 드래프트) 직후에 오프닝 4컷
       v111 — 새 구단을 마친 자리이므로 force(예전에 오프닝을 본 브라우저라도 한 번은 보게) */
    opAfterFounding(900, true);
  }
  function fdDraftDoneHTML() {
    var i, cards = '', p, R;
    for (i = 0; i < fdDraftAdded.length; i++) {
      p = fdDraftAdded[i]; R = DS.RARITY[p.rarity];
      cards += '<span class="fdd-mini ' + p.rarity + '"><span class="fdd-art" style="background-image:url(\'' + DS.Art.portraitSrc(p) + '\')"></span>' +
        '<b>' + esc(p.name) + '</b><span><i>' + p.pos + '</i><em style="color:' + R.color + '">' + R.name + '</em><u>OVR ' + DS.ratingOf(p) + '</u><em class="fdd-age">' + (p.age || 0) + '세</em></span></span>';
    }
    return '<div class="fdw-wrap"><div class="st-head"><div class="st-who"><span class="st-face" style="' + secFaceBg(secCur()) + '"></span>' +
        '<b class="st-nm">' + esc(secCur().name) + '</b><span class="st-role">' + esc(secCur().role) + '</span></div>' +
        '<div class="st-step"><i class="on"></i><i class="on"></i><i class="on"></i><em>완료</em></div></div>' +
      '<h1 class="st-title">환영합니다, <b>' + esc(S.club.name) + '</b>!</h1>' +
      '<div class="st-say">“감독님, 다섯 명 모두 도장을 찍었습니다. 이제 남은 건 훈련과 커피값입니다. 진짜 시작이에요!”</div>' +
      '<div class="fdd-done-grid">' + cards + '</div>' +
      '<div class="st-foot"><span class="st-hint">구단명·유니폼·감독·선수까지 — 서류상으로는 완벽한 구단입니다. 이제 경기만 남았습니다</span>' +
        '<div class="st-btns"><button class="st-btn go" data-act="fdbrief">비서 브리핑 듣기 ›</button></div></div></div>';
  }

  /* ── 보고할 일 모으기 ─────────────────────────────────────────
     우선순위: 이벤트 · 편지 → 체력 → 이적시장 → 은퇴 → 유소년 → 보드 목표.
     각 항목은 그 자리로 바로 가는 act/tab/sub 를 들고 있다(비서실·보고 카드·배너가 같은 재료를 쓴다). */
  function secMarketLeft() {
    var w = mktWindow();
    if (!w) { return null; }
    return Math.max(0, w.to - mktCurRound() + 1);
  }
  function secNotices() {
    var out = [], ev = ensureEvents(), v78 = ensureV78(), i, rc, ga, bd, left, nx;
    if (ev.pending) {
      var ed = eventDef(ev.pending);
      out.push({ k: 'event', ic: '🎉', t: '라커룸 이벤트 — ' + (ed ? ed.name : '선수단 이벤트'),
        d: '선택 하나로 바로 적용됩니다', act: 'eventopen' });
    }
    if (v78.story && v78.story.pending) {
      out.push({ k: 'story', ic: '📨', t: '편지가 도착했습니다', d: '구단 스토리 편지 · 읽어 보십시오', act: 'storyopen' });
    }
    if (S.condition < COND_WARN) {
      out.push({ k: 'cond', ic: '🫀', t: '체력 ' + S.condition + ' — 회복이 필요합니다',
        d: '킥오프 게이트 ' + COND_GATE + ' · 무료 휴식 +' + restGainNow() + (restAvailable() ? '' : ' (이번 라운드 사용함)'),
        act: 'lobbygo', tab: 'club', sub: 'team' });
    }
    left = secMarketLeft();
    if (left !== null) {
      if (left <= 2) {
        out.push({ k: 'mkt', ic: '⏳', t: mktWindow().short + ' 이적시장 마감 D-' + left,
          d: '영입·협상은 이번 창이 마지막입니다', act: 'lobbygo', tab: 'shop' });
      }
    } else {
      nx = mktNextInfo();
      out.push({ k: 'mkt', ic: '🔒', t: '이적시장 마감 — ' + (nx.nextSeason ? '다음 시즌 여름 1R 개장' : nx.w.short + ' ' + nx.round + 'R 개장'),
        d: '창이 열리면 영입·협상이 살아납니다', act: 'lobbygo', tab: 'shop' });
    }
    rc = retireCandidates();
    if (rc.length) {
      var names = [];
      for (i = 0; i < rc.length && i < 3; i++) { names.push(rc[i].name + '(' + (rc[i].age || 0) + '세)'); }
      out.push({ k: 'retire', ic: '🎖', t: '은퇴 제안 대상 ' + rc.length + '명',
        d: names.join(', ') + (rc.length > 3 ? ' 외' : ''), act: 'retirelist' });
    }
    ga = (S.youth && S.youth.gradAsk) ? S.youth.gradAsk.length : 0;
    if (ga) {
      out.push({ k: 'youth', ic: '🎓', t: '유소년 졸업 결정 ' + ga + '명 대기',
        d: '승격·잔류·매각 중 골라 주십시오', act: 'lobbygo', tab: 'club', sub: 'youth' });
    }
    bd = 0;
    if (S.boardGoals) { for (i = 0; i < S.boardGoals.length; i++) { if (boardDone(S.boardGoals[i])) { bd++; } } }
    if (bd) {
      out.push({ k: 'board', ic: '🏛', t: '보드진 목표 ' + bd + '/' + (S.boardGoals || []).length + ' 달성',
        d: '시즌 말 새 시즌 시작 때 지급됩니다', act: 'lobbygo', tab: 'club', sub: 'record' });
    }
    return out;
  }
  /* 상단 칩 배지 — '지금 바로 챙겨야 하는' 항목만 센다 */
  function secNoticeCount() {
    var n = secNotices(), i, c = 0;
    for (i = 0; i < n.length; i++) { if (n[i].k === 'event' || n[i].k === 'story' || n[i].k === 'cond' || n[i].k === 'youth') { c++; } }
    return c;
  }

  /* ── 경기 후 보고 카드 ─────────────────────────────────────── */
  function secResultWord(gf, ga) { return gf > ga ? '승리' : (gf === ga ? '무승부' : '패배'); }
  function secResultSay(gf, ga) {
    if (gf > ga) { return '감독님, <b>' + gf + ' : ' + ga + ' 승리</b> 보고드립니다. 오늘 선수들 잘 버텼습니다.'; }
    if (gf === ga) { return '감독님, <b>' + gf + ' : ' + ga + ' 무승부</b> 보고드립니다. 한 끗이 아쉬웠습니다.'; }
    return '감독님, <b>' + gf + ' : ' + ga + ' 패배</b> 보고드립니다. 다음 경기에서 만회하겠습니다.';
  }
  /* ── 시안 B — 보고 행(라벨 · 설명 · 상태) ────────────────── */
  var SEC_ROW_META = {
    event: { dot: '!', st: '열기', cls: 'r' },
    story: { dot: '✉', st: '읽기', cls: 'b' },
    cond: { dot: '!', st: '회복', cls: 'r' },
    mkt: { dot: '₩', st: '열림', cls: 'g' },
    retire: { dot: '🎖', st: '확인', cls: 'b' },
    youth: { dot: '🎓', st: '선택', cls: 'b' },
    board: { dot: '🏛', st: '달성', cls: 'g' }
  };
  var SEC_ROW_LB = { event: '라커룸 이벤트', story: '편지', cond: '체력', mkt: '이적시장',
    retire: '은퇴 제안', youth: '유소년', board: '보드 목표' };
  /* 보고 문장을 라벨·설명으로 나눠 시안 B 의 한 줄(라벨 · 설명 · 상태)로 만든다 */
  function secRowParts(n) {
    var lb = SEC_ROW_LB[n.k] || '', ds = n.t || '';
    if (lb && ds.indexOf(lb) >= 0) { ds = ds.replace(lb, '').replace(/^\s*[—\-:·]\s*/, ''); }
    if (n.d) { ds = ds ? (ds + ' · ' + n.d) : n.d; }
    return { lb: lb || (n.t || ''), ds: ds };
  }
  function secRowHTML(n) {
    var m = SEC_ROW_META[n.k] || { dot: '·', st: '보기', cls: 'b' }, pr = secRowParts(n);
    if (n.k === 'mkt') { var ww = mktWindow(); m = { dot: '₩', st: ww ? '열림' : '마감', cls: ww ? 'g' : 'b' }; }
    return '<button class="sc-row' + (n.k === 'cond' || n.k === 'event' ? ' warn' : '') + '" data-act="secjump" data-a="' + n.act + '"' +
      (n.tab ? ' data-tab="' + n.tab + '"' : '') + (n.sub ? ' data-sub="' + n.sub + '"' : '') + '>' +
      '<span class="dot">' + m.dot + '</span><span class="lb">' + esc(pr.lb) + '</span>' +
      '<span class="ds">' + esc(pr.ds) + '</span>' +
      '<span class="st ' + m.cls + '">' + m.st + '</span></button>';
  }
  /* 늘 두 줄은 붙는다 — 이적시장 · 체력(보고 목록에 이미 있으면 건너뛴다) */
  function secStandRowsHTML(have) {
    var out = '', w = mktWindow(), mleft = secMarketLeft(), nxi = mktNextInfo();
    if (!have.mkt) {
      out += '<button class="sc-row" data-act="secjump" data-a="lobbygo" data-tab="shop"><span class="dot">₩</span><span class="lb">이적시장</span>' +
        '<span class="ds">' + (w ? w.short + ' 개장 · 마감까지 ' + mleft + '라운드' : '마감 · ' + (nxi.nextSeason ? '다음 시즌 여름 1R' : nxi.w.short + ' ' + nxi.round + 'R') + ' 개장') +
        '</span><span class="st ' + (w ? 'g' : 'b') + '">' + (w ? '열림' : '마감') + '</span></button>';
    }
    if (!have.cond) {
      out += '<button class="sc-row' + (S.condition < COND_WARN ? ' warn' : '') + '" data-act="secjump" data-a="lobbygo" data-tab="club" data-sub="team">' +
        '<span class="dot">' + (S.condition < COND_WARN ? '!' : '✓') + '</span><span class="lb">체력</span>' +
        '<span class="ds">' + S.condition + ' · ' + (S.condition < COND_WARN ? '오늘 휴식이 필요합니다' : '킥오프 게이트 ' + COND_GATE + ' 이상') + '</span>' +
        '<span class="st ' + (S.condition < COND_WARN ? 'r' : 'g') + '">' + (S.condition < COND_WARN ? '회복' : '정상') + '</span></button>';
    }
    return out;
  }
  function secTopEvent() {
    var n = secNotices(), i;
    for (i = 0; i < n.length; i++) { if (n[i].k === 'event' || n[i].k === 'story') { return n[i]; } }
    return null;
  }
  /* 승부 한 줄 — 점수만 크게(시안 B 의 <u>2 : 1</u>) */
  function secResultHead(gf, ga) {
    return '<b>감독님, <u>' + gf + ' : ' + ga + '</u> ' + secResultWord(gf, ga) + '</b> 보고드립니다.';
  }
  /* v105 (B1) — 경기 엔진의 goal.min·caution.min 은 **경기 전체 기준 분**(1~90)이다.
     결과서가 전·후반으로 나눠 보여 주므로 후반은 45를 빼서 쓴다.
     (v104까지는 `후반 50분`처럼 후반 라벨에 전체 분을 붙여 45분이 더해져 보였다 → `후반 5분`.) */
  function halfMinOf(x) {
    var mn = Number(x && x.min);
    if (!isFinite(mn)) { return 0; }
    return (x && x.half === 1) ? Math.max(1, mn - 45) : mn;
  }
  function halfLabelOf(x) { return (x && x.half === 1) ? '후반 ' : '전반 '; }
  function secGoalLine(lr) {
    var g = lr && lr.goals ? lr.goals : [], i, last = null;
    for (i = 0; i < g.length; i++) { if (g[i] && g[i].side === 'home') { last = g[i]; } }
    if (!last) { return '무득점 — 오늘은 골대가 제일 바빴습니다. 다음 경기에서 만회하겠습니다'; }
    return halfLabelOf(last) + halfMinOf(last) + '분 ' + last.name + ' 골' + (last.assist ? ' · 도움 ' + last.assist : '');
  }
  function secCardHead(sec, pill, sub) {
    return '<div class="sc-top"><div class="sc-face" style="' + secFaceBg(sec) + '"></div>' +
      '<div class="sc-who"><b>' + esc(sec.name) + '<em>' + esc(sec.role) + '</em></b>' +
      '<span>' + esc(sub || '') + '</span></div>' +
      '<div class="sc-meta"><span class="sc-pill">' + esc(pill) + '</span>' +
      '<button class="sc-x" data-act="secclose" aria-label="보고 닫기">✕</button></div></div>';
  }
  function secBriefHTML() {
    var sec = secCur(), lr = S.lastReport, n = secNotices(), i, rows = '', cnt = 0, have = {}, nx = currentOpponent();
    var gf = lr ? lr.homeScore : 0, ga = lr ? lr.awayScore : 0;
    if (!lr) { return ''; }
    for (i = 0; i < n.length && cnt < 3; i++) {
      have[n[i].k] = 1;
      rows += secRowHTML(n[i]);
      cnt++;
    }
    rows += secStandRowsHTML(have);
    if (nx) {
      rows += '<div class="sc-row nxt"><span class="dot">⚽</span><span class="lb">다음 상대</span>' +
        '<span class="ds">' + esc(opponentTeam(nx.id).short) + ' · ' + esc(nextLabel()) + ' (' + (nx.home ? '홈' : '원정') + ')</span>' +
        '<span class="st b">준비</span></div>';
    }
    return secCardHead(sec, (lr.roundLabel || '경기') + ' · 종료', (lr.awayName || '') + ' · ' + secResultWord(gf, ga)) +
      '<div class="sc-say">' + secResultHead(gf, ga) +
      '<span class="sm">' + esc(secGoalLine(lr)) +
      (S.condition < COND_WARN ? ' — 지금 체력 ' + S.condition + ', 회복부터 챙기셔야 합니다' : '') + '</span></div>' +
      '<div class="sc-list">' + rows + '</div>' +
      '<div class="sc-foot"><span class="note">확인을 누르면 비서가 내려갑니다</span>' +
      '<div class="sc-btns"><button class="sc-btn" data-act="secroom">비서실</button>' +
      '<button class="sc-btn pri" data-act="secclose">확인</button></div></div>';
  }
  function secShowBrief() {
    if (!S.lastReport) { return false; }
    var h = secBriefHTML();
    if (!h) { return false; }
    return !!secStageOpen('b', h, true);
  }
  /* ── 특별 이벤트 보고(시안 B · 같은 전신 연출) ───────────────
     대기 중인 라커룸 이벤트·편지를 "감독님, 보고드릴 일이 있습니다"로 세워 두고,
     [확인]을 누르면 비서가 내려간 뒤 그 선택지가 열린다. */
  function secEventBriefHTML() {
    var sec = secCur(), top = secTopEvent(), n = secNotices(), i, rows = '';
    if (!top) { return ''; }
    for (i = 0; i < n.length && i < 3; i++) { rows += secRowHTML(n[i]); }
    return secCardHead(sec, (top.k === 'story' ? '편지 · 도착' : '특별 이벤트 · 대기'), '감독님, 보고드릴 일이 있습니다') +
      '<div class="sc-say"><b>감독님, <u>' + esc(top.t) + '</u></b>' +
      '<span class="sm">' + esc(top.d || '선택 하나로 바로 적용됩니다') + ' · 결정은 감독님이 하십니다</span></div>' +
      '<div class="sc-list">' + rows + '</div>' +
      '<div class="sc-foot"><span class="note">확인을 누르면 비서가 내려갑니다</span>' +
      '<div class="sc-btns"><button class="sc-btn" data-act="seclater">나중에</button>' +
      '<button class="sc-btn pri" data-act="seceventgo" data-k="' + top.k + '">확인</button></div></div>';
  }
  function secShowEventBrief() {
    var h = secEventBriefHTML();
    if (!h) { return false; }
    return !!secStageOpen('b', h, true);
  }
  var secEventAfterBrief = false;     /* 비서 보고를 닫은 뒤 이어서 열 라커룸 이벤트가 있는가 */
  /* 결과서를 닫은 직후 비서 보고가 뜰 상황인가 — 이때는 이벤트를 비서 보고 뒤로 미룬다 */
  function secBriefPending() {
    if (S.seasonOver || !S.lastReport) { return false; }
    if (!secState().tut.done) { return false; }
    return secState().brief !== S.round;
  }
  function secBriefMark() {
    var x = secState();
    if (S.lastReport) { x.brief = (typeof S.lastReport.round === 'number') ? S.lastReport.round : S.round; }
    x.brief = Math.max(x.brief, S.round);
    save();
  }
  function secBriefClose(toEvent) {
    secBriefMark();
    secAnimatedClose(function () {
      renderHeader();
      if (currentTab === 'home') { renderHome(); }
      /* v89 — 비서 보고 다음에 대기 중인 라커룸 이벤트를 이어서(보고 → 선택 흐름) */
      if (toEvent !== false && secEventAfterBrief) {
        secEventAfterBrief = false;
        if (S.events && S.events.pending) {
          S.events.auto = S.round;
          save();
          global.setTimeout(openLockerEvent, 240);
        }
      }
    });
  }
  /* 결과서를 닫아 홈으로 돌아온 직후 — 한 번만 보고한다 */
  function secAfterMatch() {
    var x = secState();
    if (!S.lastReport || S.seasonOver) { return; }
    if (x.brief === S.round) { return; }
    x.brief = S.round;
    save();
    if (currentTab === 'home') { renderHome(); }
    global.setTimeout(function () {
      if (!secShowBrief()) { return; }
    }, 320);
  }

  /* ── 홈 한 줄 배너 ─────────────────────────────────────────── */
  function secBannerHTML() {
    var x = secState(), n = secNotices(), top = null, i, lr = S.lastResult, tx;
    /* 새 시즌이 시작되면 지난 시즌 결과는 배너에서 내린다 */
    if (lr && S.lastReport && S.lastReport.season && S.lastReport.season !== S.season) { lr = null; }
    if (!x.tut.done && !(S.totals && S.totals.matches > 0)) { return ''; }
    if (S.seasonOver) { return ''; }
    if (x.hide === S.round) { return ''; }
    for (i = 0; i < n.length; i++) {
      if (n[i].k === 'event' || n[i].k === 'story' || n[i].k === 'cond' || n[i].k === 'youth') { top = n[i]; break; }
    }
    if (lr) {
      /* 경기 직후에는 결과가 먼저 — 보고할 일은 건수로 붙인다 */
      tx = '<b>' + esc(secCur().name) + '</b> 직전 ' + lr.gf + ':' + lr.ga + ' ' + secResultWord(lr.gf, lr.ga) +
        ' · 체력 ' + S.condition + ' · ' + (top ? (top.ic + ' 보고할 일 ' + n.length + '건') : esc(mktShortLabel()));
    } else if (top) {
      tx = '<b>' + esc(secCur().name) + '</b> 감독님, 보고드릴 일이 있습니다 — ' + esc(top.t);
    } else if (n.length && S.totals && S.totals.matches > 0) {
      /* 경기를 아직 안 치른 새 구단에는 배너를 띄우지 않는다(첫 브리핑 직후 소음 방지) */
      tx = '<b>' + esc(secCur().name) + '</b> 감독님 — ' + esc(n[0].t);
    } else {
      return '';
    }
    return '<div class="sec-banner" data-act="secbanner" role="button" aria-label="비서 보고 열기">' +
      '<span class="sb-face" style="' + secFaceBg(secCur()) + '"></span>' +
      '<span class="sb-tx">' + tx + '</span>' +
      '<span class="sb-go">보고 보기</span>' +
      '<button class="sb-x" data-act="sechide" aria-label="배너 닫기">✕</button></div>';
  }

  function secLobbyCardHTML() {
    var sec = secCur(), n = secNotices(), i, rows = '';
    for (i = 0; i < n.length && i < 2; i++) {
      rows += '<div class="sl-row" data-act="' + n[i].act + '"' + (n[i].tab ? ' data-tab="' + n[i].tab + '"' : '') + (n[i].sub ? ' data-sub="' + n[i].sub + '"' : '') + '>' +
        '<span class="ic">' + n[i].ic + '</span><span class="tx">' + esc(n[i].t) + '</span></div>';
    }
    return '<div class="card sl-card"><div class="card-head"><span class="dot"></span><b>👩 ' + esc(sec.name) + ' · ' + esc(sec.role) + '</b>' +
      '<span class="meta">' + (n.length ? n.length + '건 보고' : '보고 없음') + '</span>' +
      '<button class="btn ghost sm" data-act="secretary" style="margin-left:auto">비서실</button></div>' +
      '<div class="sl-say">“' + secGreeting() + '”</div>' +
      (rows || '<div class="tiny muted">감독님, 지금 보고드릴 급한 일은 없습니다.</div>') + '</div>';
  }

  /* ── 비서실 시트 ───────────────────────────────────────────── */
  function secGreeting() {
    var x = secState(), sec = secCur(), lr = S.lastReport;
    if (!x.tut.done) { return '감독님, 처음 뵙겠습니다. 오늘부터 구단 일을 제가 정리해 드리겠습니다.'; }
    if (lr && x.brief === S.round) { return secResultSay(lr.homeScore, lr.awayScore); }
    if (S.condition < COND_WARN) { return '감독님, 지금 체력 <b>' + S.condition + '</b>입니다. 회복부터 챙기시죠.'; }
    return esc(sec.line);
  }
  /* v107 — 스페셜 비서의 '정체성 2줄' : ⓪ 메인(포메이션 지정 포지션 버프) ① 서브(구단 운영 보너스)
     비서 시트·로스터·경기 결과서가 같은 문구를 읽어 화면과 실제 효과가 어긋나지 않게 한다. */
  function secLinesOf(id) {
    var d = DS.V107 ? DS.V107.sec(id) : null;
    if (!d) { return null; }
    return {
      main: { text: d.main.label, on: DS.V107.formFam(d.main.form) === DS.V107.formFam(S.formation) },
      sub: { text: d.sub.label }
    };
  }
  function secLinesHTML(id, compact) {
    var ln = secLinesOf(id);
    if (!ln) { return ''; }
    return '<div class="sec-lines' + (compact ? ' cp' : '') + '">' +
      '<div class="sl-main"><b>메인</b><span>' + esc(ln.main.text) + '</span>' +
      (ln.main.on ? '<em class="on">적용 중</em>' : '<em>포메이션 ' + esc((DS.V107.sec(id) || {}).main.form) + ' 일 때</em>') + '</div>' +
      '<div class="sl-sub"><b>서브</b><span>' + esc(ln.sub.text) + '</span></div></div>';
  }
  function secRosterHTML() {
    var x = secState(), i, s, on, un, h = '';
    for (i = 0; i < DS.SECRETARIES.length; i++) {
      s = DS.SECRETARIES[i]; un = secUnlocked(s.id); on = x.id === s.id;
      h += '<button class="sec-item' + (on ? ' on' : '') + (un ? '' : ' lock') + '" data-act="secpick" data-id="' + s.id + '" aria-label="' + esc(s.name) + ' ' + (on ? '선택됨' : (un ? '선택' : '잠김')) + '">' +
        '<span class="si-face" style="' + secFaceBg(s) + '"></span>' +
        '<span class="si-tx"><b>' + esc(s.name) + '</b><span>' + esc(s.role) +
        (un ? '' : ' · <i class="si-lock" title="' + esc(s.price || '프리미엄') + ' 비서">' +
          (iapShopOn() ? iapWon(DS.IAP.priceOf(s.id)) : '잠김') + '</i>') + '</span></span>' +
        (on ? '<span class="si-on">선택</span>' : '') +
        '</button>';
    }
    return h;
  }
  function secretarySheet() {
    var sec = secCur(), x = secState(), n = secNotices(), i, rows = '', acts = '';
    for (i = 0; i < n.length; i++) {
      rows += '<button class="sr-notice" data-act="' + n[i].act + '"' + (n[i].tab ? ' data-tab="' + n[i].tab + '"' : '') + (n[i].sub ? ' data-sub="' + n[i].sub + '"' : '') + '>' +
        '<span class="ic">' + n[i].ic + '</span><span class="tx">' + esc(n[i].t) + '</span><span class="go">›</span></button>';
    }
    if (!rows) { rows = '<div class="sr-none">감독님, 지금 보고드릴 급한 일은 없습니다.</div>'; }
    acts = '<button class="pri" data-act="sectreplay">첫 브리핑 다시 보기</button>' +
      '<button data-act="guidebook">? 초보 감독 도감</button>' +
      '<button data-act="guidesheet">4단계 가이드</button>' +
      (iapShopOn() ? '<button data-act="iap" data-tab="sec">🛒 상점에서 해금</button>' : '') +
      (adminOn() ? '<button data-act="secunlock">🔧 전체 해금</button>' : '');
    setSheet('👩 ' + sec.name + ' · 구단 비서',
      '<div class="sec-room">' +
      '<div class="sr-left"><div class="sr-face" style="' + secFaceBg(sec) + '"></div>' +
      '<div class="sr-name">' + esc(sec.name) + '</div><div class="sr-role">' + esc(sec.role) + ' · ' + (sec.tier === 'basic' ? '기본' : '스페셜') + '</div>' +
      '<div class="sr-tag">' + esc(sec.tag) + '</div></div>' +
      '<div><div class="sr-say">“' + secGreeting() + '”</div>' +
      secLinesHTML(sec.id) +
      '<div class="sr-acts">' + acts + '</div>' +
      '<div class="sec-h4"><b>보고할 일</b><span>' + (n.length ? n.length + '건' : '없음') + '</span></div>' + rows +
      '</div></div>' +
      '<div class="sec-h4"><b>비서 교체</b><span>기본 ' + secBasicIds().length + '명 무료 · 스페셜 ' + (DS.SECRETARIES.length - secBasicIds().length) + '명' + (iapShopOn() ? '은 상점에서 해금' : '은 준비 중') + '</span></div>' +
      '<div class="sec-roster">' + secRosterHTML() + '</div>' +
      '<div class="tiny muted" style="margin-top:6px">스페셜 비서는 저마다 <b>[메인] 지정 포메이션의 핵심 포지션 버프</b> 하나와 <b>[서브] 구단 운영 보너스</b> 하나를 가집니다. 기본 비서(강준호)는 무료이고, 한하늘은 스페셜로 상점에서 엽니다.' +
      (iapShopOn() ? ' 스페셜 비서는 상점에서 한 명씩(1,900원) 해금합니다.' : '') + '</div>',
      'sec-sheet');
  }
  function secPick(id) {
    var x = secState(), s = DS.secretaryOf(id);
    if (!secUnlocked(id)) {
      /* v94 — 잠긴 비서를 누르면 (테스트 기간 · 관리자 모드에서만) 상점의 그 비서 자리로 데려간다 */
      if (iapShopOn()) {
        closeModal();
        DS.IAP.open('sec', id);
        toast(s.name + ' 비서 — 상점에서 ' + iapWon(DS.IAP.priceOf(id)) + '에 해금할 수 있습니다');
        return;
      }
      toast(s.name + ' 비서는 아직 잠겨 있습니다 · 스페셜 비서(' + (s.price || '프리미엄') + ')');
      return;
    }
    x.id = s.id;
    save();
    renderHeader();
    if (currentTab === 'home') { renderHome(); }
    secretarySheet();
    toast(s.name + ' ' + s.role + ' — 이제 이 비서가 보고합니다');
  }

  /* ═════════ v38 — 첫 공식전 3분 코치마크 (4단계) ═════════
     새 게임의 첫 리그 경기에서 한 번만 뜨고, 완료·건너뛰기 모두 S.tut.done 으로 기억된다.
     #m-overlay 를 재사용하며, 띄우는 동안에는 경기를 일시정지한다.
     v47 — 위치 설명 → 바로 써먹는 실전 팁으로 전면 교체(카드 타이밍·체력 60% 교체 기준). */
  var TUT_STEPS = [
    { k: 'flow', sel: '#m-pitch', title: '① 경기 흐름과 지시',
      body: '파랑 토큰이 우리 팀입니다. 점수 차에 따라 지시를 바꾸세요 — <b>리드하면 [수비]</b>, <b>비기거나 뒤지면 [총공세]</b>. 오른쪽 [지시 ›]에서 성향·압박·라인·공격 루트를 언제든 바꿀 수 있습니다.' },
    { k: 'card', sel: '#m-hand', title: '② 카드는 15~24초 승부처용',
      body: '카드는 켜진 <b>8~26초(주로 16~24초)</b>만 폭발합니다. 그래서 <b>60분 이후 동점·열세</b>처럼 한 방이 필요한 순간에 아끼는 게 이득입니다. 리드 중이면 [파이브백 수비]로 시간을 끄세요.' },
    { k: 'sub', sel: '.m-acts button[data-act="subs"]', title: '③ 체력 60% 아래면 교체',
      body: '주전 체력이 <b>60% 아래</b>로 떨어지면 교체 후보입니다. 하프타임에는 수석코치 추천서가 체력 62%·후반 예상 55%를 기준으로 1:1 교체를 제안합니다 (최대 5명).' },
    { k: 'speed', sel: '#m-speeds', title: '④ 배속과 화면',
      body: '×2·×3로 빠르게 돌리다가 <b>승부처에서 ×1로 내려</b> 지시·카드를 쓰세요. Ⅱ로 멈추고, [📺 중계]를 누르면 전술 전체가 보이는 전체뷰로 바뀝니다.' }
  ];
  function tutState() {
    if (!S.tut) { S.tut = { done: false, step: 0, runs: 0 }; }
    if (typeof S.tut.done !== 'boolean') { S.tut.done = false; }
    return S.tut;
  }
  function tutDoneNow() { return !!tutState().done; }
  function tutClose() {
    var ov = document.getElementById('m-overlay');
    if (ov) { ov.classList.remove('on'); ov.innerHTML = ''; }
    if (S && S.tut) { S.tut.step = 0; }
  }
  function tutFinish(resume) {
    var t = tutState();
    t.done = true; t.step = 0; t.runs = (t.runs || 0) + 1;
    save();
    tutClose();
    if (resume && DS.Match && DS.Match.running && DS.Match.paused) { DS.Match.resume(true); }
  }
  function tutOpen(step) {
    var ov = document.getElementById('m-overlay');
    var app = document.getElementById('app');
    if (!ov || !app) { return; }
    var t = tutState(), n = TUT_STEPS.length, i;
    step = clamp(step, 0, n - 1);
    t.step = step;
    var s = TUT_STEPS[step], el = document.querySelector(s.sel);
    var ar = app.getBoundingClientRect(), r, pad = 7;
    var hl = { x: ar.width * 0.12, y: ar.height * 0.28, w: ar.width * 0.76, h: ar.height * 0.44 };
    if (el) {
      r = el.getBoundingClientRect();
      hl = { x: Math.max(3, r.left - ar.left - pad), y: Math.max(3, r.top - ar.top - pad),
        w: Math.min(ar.width - 6, r.width + pad * 2), h: Math.min(ar.height - 6, r.height + pad * 2) };
    }
    var CW = 300, CH = 168;
    var bx = clamp(hl.x + hl.w / 2 - CW / 2, 10, Math.max(10, ar.width - CW - 10));
    var by = (hl.y + hl.h + CH + 14 < ar.height) ? (hl.y + hl.h + 8) : Math.max(8, hl.y - CH - 8);
    /* 큰 대상(피치 전체)일 땐 카드를 대상 안쪽 아래로 넣어 상단 HUD를 가리지 않는다 */
    if (hl.h > ar.height * 0.62) { bx = clamp(hl.x + 10, 10, Math.max(10, ar.width - CW - 10)); by = Math.max(8, hl.y + hl.h - CH - 10); }
    var dots = '';
    for (i = 0; i < n; i++) { dots += '<i class="' + (i === step ? 'on' : '') + '"></i>'; }
    ov.innerHTML = '<div class="tut" data-tut="' + step + '">' +
      '<div class="tut-hole" style="left:' + hl.x.toFixed(1) + 'px;top:' + hl.y.toFixed(1) + 'px;width:' + hl.w.toFixed(1) + 'px;height:' + hl.h.toFixed(1) + 'px"></div>' +
      '<div class="tut-card" style="left:' + bx.toFixed(1) + 'px;top:' + by.toFixed(1) + 'px;width:' + CW + 'px">' +
      '<div class="tut-kicker"><span>' + esc(T('첫 공식전 가이드')) + '</span><b>' + (step + 1) + ' / ' + n + '</b></div>' +
      '<div class="tut-title">' + esc(T(s.title)) + '</div>' +
      '<div class="tut-body">' + T(s.body) + '</div>' +
      '<div class="tut-foot"><span class="tut-dots">' + dots + '</span>' +
      '<button class="btn ghost sm" data-act="tutskip">' + esc(T('건너뛰기')) + '</button>' +
      (step > 0 ? '<button class="btn ghost sm" data-act="tutprev">' + esc(T('이전')) + '</button>' : '') +
      '<button class="btn primary sm" data-act="tutnext">' + esc(T(step === n - 1 ? '시작' : '다음')) + '</button>' +
      '</div></div></div>';
    ov.classList.add('on');
  }
  function tutMaybeStart(kind) {
    if (kind !== 'league' || tutDoneNow()) { return false; }
    global.setTimeout(function () {
      if (!DS.Match || !DS.Match.running || DS.Match.halftime) { return; }
      if (!document.body.classList.contains('in-match')) { return; }
      if (DS.Match.pause) { DS.Match.pause(); }
      tutOpen(0);
    }, 1300);
    return true;
  }

  function sortTable() {
    sortRows(S.table);
  }
  function tableRow(id) {
    return tableRowIn(S.table, id);
  }
  function ourRank() {
    sortTable();
    var i;
    for (i = 0; i < S.table.length; i++) { if (S.table[i].id === 'me') { return i + 1; } }
    return 8;
  }
  /* v21 — 현재 / 총 라운드 (예: 3 / 38 라운드) */
  function roundInfo() {
    var total = S.fixtures ? S.fixtures.length : 38;
    var cur = Math.min(total, (S.round || 0) + (S.seasonOver ? 0 : 1));
    return { cur: S.seasonOver ? total : cur, total: total, n: S.round || 0 };
  }
  function roundLabel() {
    var r = roundInfo();
    return r.cur + '/' + r.total + 'R';
  }
  /* 리그 존 — 1부: 1~4 UCL · 5~6 UEL · 18~20 강등 / 2부: 1~2 자동 승격 · 3~6 승격 PO */
  function zoneOf(rank, total, division) {
    if (division === 2) {
      if (rank <= 2) { return { key: 'pro', name: '승격' }; }
      if (rank <= 6) { return { key: 'po', name: 'PO' }; }
      return null;
    }
    if (rank <= 4) { return { key: 'ucl', name: 'UCL' }; }
    if (rank <= 6) { return { key: 'uel', name: 'UEL' }; }
    if (rank > total - 3) { return { key: 'rel', name: '강등' }; }
    return null;
  }
  function divName(div) { return div === 1 ? '1부' : '2부'; }
  /* 우리 구단이 보는 리그 순위표 (1부/2부 탭) */
  function viewRows() {
    var v = S.divView === 1 || S.divView === 2 ? S.divView : S.division;
    return v === S.division ? S.table : S.otherTable;
  }
  function viewDivision() {
    return S.divView === 1 || S.divView === 2 ? S.divView : S.division;
  }

  function deckCards() {
    var out = [], i, d;
    for (i = 0; i < S.deck.length; i++) {
      d = DS.cardOf(S.deck[i]);
      if (d) { out.push(d); }
    }
    return out;
  }

  /* ═════════════════  v41 — 시즌 콘텐츠 4종  ═════════════════
     ① FA컵(1·2부 32강 단판) ② 결산 시상식·명예의 전당
     ③ 보드진 시즌 목표·라커룸 돌발 이벤트 ④ S매치 테마 챌린지·전적 배지
     리그 38라운드 진행·결산과는 완전히 분리되어 있다(컵 경기는 라운드를 소모하지 않는다). */

  /* ── ① FA컵 ───────────────────────────────────────────── */
  function defaultCup() {
    return {
      season: 0, init: false, rounds: [], r: 0, out: false, best: 0, champion: null,
      trophies: 0, history: [], last: null, auto: 0
    };
  }
  function ensureCupFields(d) {
    if (!d.cup || typeof d.cup !== 'object') { d.cup = defaultCup(); }
    var c = d.cup;
    if (!Array.isArray(c.rounds)) { c.rounds = []; }
    if (!Array.isArray(c.history)) { c.history = []; }
    var nums = ['r', 'best', 'trophies', 'auto'], i;
    for (i = 0; i < nums.length; i++) { if (typeof c[nums[i]] !== 'number') { c[nums[i]] = 0; } }
    if (typeof c.out !== 'boolean') { c.out = false; }
    if (typeof c.init !== 'boolean') { c.init = false; }
    return c;
  }
  function cupStrength(id) { return id === 'me' ? teamPower() : strengthOf(id); }
  function cupName(id) { return id === 'me' ? S.club.name : opponentTeam(id).name; }
  function cupShort(id) { return id === 'me' ? S.club.name.split(' ')[0] : opponentTeam(id).short; }
  function cupMyShort() { return S.club.name.split(' ')[0]; }

  /* 32강 편성 — 1부 상위 16 + 2부 상위 16. 우리 구단은 소속 리그 자리에서
     가장 약한 한 팀을 대신해 반드시 출전한다(초반 2부 구단도 컵을 즐길 수 있게). */
  function cupInit() {
    var c = S.cup = defaultCup();
    c.season = S.season;
    c.init = true;
    function top16(div) {
      return DS.teamsOf(div).slice().sort(function (a, b) { return b.strength - a.strength; }).slice(0, 16);
    }
    var d1 = top16(1), d2 = top16(2), mine = (S.division === 1 ? d1 : d2);
    mine[mine.length - 1] = { id: 'me', strength: teamPower() };
    var all = d1.concat(d2), pool = [], i;
    for (i = 0; i < all.length; i++) {
      pool.push({ id: all[i].id, pow: all[i].id === 'me' ? teamPower() : all[i].strength });
    }
    pool.sort(function (a, b) { return b.pow - a.pow; });
    /* 우리 구단은 대진표 중간(16번 시드)에 놓는다 — 32강부터 최강팀과 붙지 않게 */
    var meAt = -1, mid = Math.min(pool.length - 1, Math.floor(pool.length / 2) - 1);
    for (i = 0; i < pool.length; i++) { if (pool[i].id === 'me') { meAt = i; } }
    if (meAt >= 0 && mid >= 0 && meAt !== mid) {
      var tmp = pool[mid];
      pool[mid] = pool[meAt];
      pool[meAt] = tmp;
    }
    var ties = [];
    for (i = 0; i < pool.length / 2; i++) {
      ties.push({ h: pool[i].id, a: pool[pool.length - 1 - i].id, hs: null, as: null, pk: null, win: null });
    }
    c.rounds = [ties];
    /* 옛 세이브를 시즌 중에 이어받으면 이미 지난 게이트의 라운드는 자동 결산한다 */
    if (S.round > 0) { cupAutoPlay(); }
    return c;
  }
  function cupAutoPlay() {
    var c = S.cup, guard = 0, before = c ? c.auto : 0;
    while (c && c.r < CUP_ROUNDS.length && S.round >= CUP_GATES[c.r] && guard++ < 6) {
      var tie = cupUserTie(c.r);
      cupResolveRound(c.r);
      cupAdvance(c.r);
      cupSyncUser(c.r, tie);
      c.r++;
      c.auto++;
    }
    if (c && c.auto > before) {
      S.log.push('FA컵 — 이미 지난 ' + (c.auto - before) + '라운드를 자동 결산했습니다');
    }
  }
  /* 자동 결산(옛 세이브 이전·시즌 말)에서 우리 구단의 탈락·진출을 반영한다 */
  function cupSyncUser(idx, tie) {
    var c = S.cup;
    if (!c || !tie || !tie.win) { return; }
    if (tie.win === 'me') {
      c.best = Math.max(c.best || 0, idx + 1);
      if (idx === CUP_ROUNDS.length - 1) {
        c.champion = 'me';
        c.trophies = (c.trophies || 0) + 1;
      }
    } else {
      c.out = true;
    }
  }
  function cupUserTie(idx) {
    var c = S.cup, ties = (c && c.rounds[idx]) ? c.rounds[idx] : [], i;
    for (i = 0; i < ties.length; i++) { if (ties[i].h === 'me' || ties[i].a === 'me') { return ties[i]; } }
    return null;
  }
  function pkPair(pa, pb) {
    var a = 0, b = 0, k, guard = 0;
    for (k = 0; k < 5; k++) { if (chance(pa)) { a++; } if (chance(pb)) { b++; } }
    while (a === b && guard++ < 12) { if (chance(pa)) { a++; } if (chance(pb)) { b++; } }
    if (a === b) { a++; }
    return [a, b];
  }
  function cupSimTie(t) {
    var sa = cupStrength(t.h) + 2, sb = cupStrength(t.a);
    var ga = simGoals(sa, sb), gb = simGoals(sb, sa);
    t.hs = ga; t.as = gb; t.pk = null;
    if (ga === gb) {
      var p = pkPair(0.72, 0.72);
      t.pk = [p[0], p[1]];
      t.win = p[0] > p[1] ? t.h : t.a;
    } else {
      t.win = ga > gb ? t.h : t.a;
    }
    return t;
  }
  function cupResolveRound(idx) {
    var c = S.cup, ties = (c && c.rounds[idx]) ? c.rounds[idx] : [], i;
    for (i = 0; i < ties.length; i++) { if (!ties[i].win) { cupSimTie(ties[i]); } }
  }
  function cupAdvance(idx) {
    var c = S.cup, ties = (c && c.rounds[idx]) ? c.rounds[idx] : [], next = [], i;
    if (!ties.length) { return; }
    for (i = 0; i + 1 < ties.length; i += 2) {
      next.push({ h: ties[i].win, a: ties[i + 1].win, hs: null, as: null, pk: null, win: null });
    }
    if (idx + 1 < CUP_ROUNDS.length && next.length) {
      c.rounds[idx + 1] = next;
    } else {
      c.champion = ties[0].win;
    }
  }
  /* 유저의 컵 경기 종료 — 90분 무승부면 승부차기로 승자를 가른다 */
  function pkSkillOf(p) {
    var v = (p && p.set && typeof p.set.pk === 'number') ? p.set.pk : 5;
    return clamp(0.60 + v * 0.022, 0.55, 0.86);
  }
  function pkShootout() {
    var st = starters(), sum = 0, i;
    for (i = 0; i < st.length; i++) { sum += pkSkillOf(st[i]); }
    var mine = st.length ? sum / st.length : 0.70;
    return pkPair(mine, 0.72);
  }
  function cupApply(gf, ga, pkSo) {
    var c = S.cup;
    if (!c || !c.init || c.r >= CUP_ROUNDS.length) { return null; }
    var idx = c.r, tie = cupUserTie(idx);
    if (!tie) { return null; }
    var opp = tie.h === 'me' ? tie.a : tie.h, home = tie.h === 'me';
    var drew = gf === ga, myPk = null, oppPk = null, won = gf > ga;
    if (drew) {
      /* v92 — 직접 찬 승부차기 결과가 있으면 그대로 쓴다(스코어·진출 판정이 화면과 일치) */
      var p = pkSo ? [pkSo.ours, pkSo.theirs] : pkShootout();
      myPk = p[0]; oppPk = p[1];
      won = myPk > oppPk;
      tie.pk = home ? [myPk, oppPk] : [oppPk, myPk];
    }
    tie.hs = home ? gf : ga;
    tie.as = home ? ga : gf;
    tie.win = won ? 'me' : opp;
    var out = {
      idx: idx, round: CUP_ROUNDS[idx], opp: cupShort(opp), oppName: cupName(opp), home: home,
      won: won, gf: gf, ga: ga, pk: drew ? [myPk, oppPk] : null,
      prize: 0, fans: 0, champion: false, eliminated: false
    };
    if (won) {
      c.best = Math.max(c.best || 0, idx + 1);
      out.prize = cash(CUP_PRIZE[idx]);
      out.fans = CUP_FANS[idx];
      S.money += out.prize;
      S.fans += out.fans;
    } else {
      c.out = true;
      out.eliminated = true;
    }
    cupResolveRound(idx);
    cupAdvance(idx);
    c.r = idx + 1;
    if (idx === CUP_ROUNDS.length - 1 && won) {
      out.champion = true;
      out.prize += cash(CUP_CHAMP);
      out.fans += 300;
      S.money += CUP_CHAMP;
      S.fans += 300;
      c.trophies = (c.trophies || 0) + 1;
    }
    if (!won) {
      var guard = 0;
      while (c.r < CUP_ROUNDS.length && guard++ < 6) { cupResolveRound(c.r); cupAdvance(c.r); c.r++; }
    }
    c.last = out;
    var result = out.champion ? '우승' : (won ? CUP_ROUNDS[idx] + ' 승리' : CUP_ROUNDS[idx] + ' 탈락');
    var hi = -1, i2;
    for (i2 = 0; i2 < c.history.length; i2++) { if (c.history[i2].season === S.season) { hi = i2; } }
    if (hi >= 0) {
      c.history[hi].result = result;
      c.history[hi].reached = c.best || 0;
      c.history[hi].champion = c.champion ? cupName(c.champion) : null;
      c.history[hi].mine = c.champion === 'me';
    } else {
      c.history.push({
        season: S.season, champion: c.champion ? cupName(c.champion) : null, mine: c.champion === 'me',
        reached: c.best || 0, result: result
      });
    }
    if (c.history.length > 12) { c.history.shift(); }
    S.log.push('FA컵 ' + CUP_ROUNDS[idx] + ' ' + out.opp + ' ' + gf + ':' + ga +
      (out.pk ? ' (PK ' + out.pk[0] + '-' + out.pk[1] + ')' : '') + (won ? ' 승' : ' 패'));
    return out;
  }
  function cupFinishSeason() {
    var c = S.cup;
    if (!c || !c.init) { return; }
    var guard = 0, i, won = 0;
    while (c.r < CUP_ROUNDS.length && guard++ < 6) { cupResolveRound(c.r); cupAdvance(c.r); c.r++; }
    for (i = 0; i < c.rounds.length; i++) {
      var t = cupUserTie(i);
      if (t && t.win === 'me') { won++; }
    }
    c.best = Math.max(c.best || 0, won);
    if (!c.champion && c.rounds[4] && c.rounds[4][0]) { c.champion = c.rounds[4][0].win; }
    var lastH = c.history.length ? c.history[c.history.length - 1] : null;
    if (!lastH || lastH.season !== S.season) {
      c.history.push({
        season: S.season, champion: c.champion ? cupName(c.champion) : null, mine: c.champion === 'me',
        reached: c.best || 0, result: c.champion === 'me' ? '우승' : (c.out ? '탈락' : '자동 결산')
      });
    }
  }
  function cupNext() {
    var c = S.cup;
    if (!c || !c.init || c.out || c.r >= CUP_ROUNDS.length) { return null; }
    var tie = cupUserTie(c.r);
    if (!tie) { return null; }
    var opp = tie.h === 'me' ? tie.a : tie.h;
    return {
      r: c.r, round: CUP_ROUNDS[c.r], gate: CUP_GATES[c.r],
      open: S.round >= CUP_GATES[c.r] && !S.seasonOver,
      opp: opp, oppName: cupName(opp), oppShort: cupShort(opp), home: tie.h === 'me'
    };
  }
  /* ═════════════════  v79 — 시즌 통합 일정 (리그 + FA컵)  ═════════════════
     호진님: "FA컵도 일정으로 해가지고 돌릴 수 있게."
     ① FA컵 게이트(6·12·18·24·30R)가 열리면 홈 '다음 경기' 히어로와 기본 킥오프가
        자동으로 FA컵 경기가 된다(카드를 찾아 들어가지 않아도 된다).
     ② 공식전 탭에 리그 라운드 사이로 FA컵 라운드가 섞인 통합 일정표를 둔다.
     ③ 컵 경기는 리그 라운드를 소모하지 않는다(기존 규칙) — 끝나면 다음 리그 라운드로 복귀. */
  function cupOpenNow() {
    var cn = cupNext();
    if (!cn || !cn.open || S.seasonOver) { return null; }
    return cn;
  }
  function nextMatchKind() {
    if (cupOpenNow()) { return 'cup'; }
    if (S.seasonOver) { return 'none'; }
    return currentOpponent() ? 'league' : 'none';
  }
  function schedLeagueOpp(idx) {
    var pairs = (S.fixtures && S.fixtures[idx]) || [], i;
    for (i = 0; i < pairs.length; i++) {
      if (pairs[i][0] === 'me') { return { id: pairs[i][1], home: true }; }
      if (pairs[i][1] === 'me') { return { id: pairs[i][0], home: false }; }
    }
    return null;
  }
  /* 통합 일정 한 줄들 — 리그 라운드와 FA컵 라운드를 게이트 순서로 섞는다.
     컵 라운드의 자리는 '리그 gateR 을 치른 직후'이므로 key = gate - 0.5. */
  function scheduleRows(max) {
    max = max || 7;
    var rows = [], i, c = S.cup, cur = S.round, total = (S.fixtures ? S.fixtures.length : 38), nx = cupNext();
    for (i = Math.max(0, cur - 1); i < total && i <= cur + 18; i++) {
      var o = schedLeagueOpp(i);
      if (!o) { continue; }
      var t = opponentTeam(o.id);
      rows.push({
        key: i, kind: 'league', when: (i + 1) + 'R', ico: '⚽',
        title: '리그 ' + (i + 1) + 'R', sub: 'vs ' + t.short + ' · ' + (o.home ? '홈' : '원정'),
        st: i < cur ? '종료' : (i === cur ? '다음' : '예정'),
        cls: i < cur ? 'past' : (i === cur ? (nx && nx.open ? 'queued' : 'next') : 'soon')
      });
    }
    if (c && c.init) {
      for (i = 0; i < CUP_ROUNDS.length; i++) {
        var tie = cupUserTie(i), sub = '', st = '', cls = '';
        if (tie && tie.win) {
          var won = tie.win === 'me', mine = tie.h === 'me';
          var gf = mine ? tie.hs : tie.as, ga = mine ? tie.as : tie.hs;
          sub = 'vs ' + cupShort(mine ? tie.a : tie.h) + ' · ' + gf + ':' + ga +
            (tie.pk ? ' (PK ' + (mine ? tie.pk[0] + '-' + tie.pk[1] : tie.pk[1] + '-' + tie.pk[0]) + ')' : '');
          st = won ? '승' : '패';
          cls = won ? 'past win' : 'past lose';
        } else if (nx && nx.r === i) {
          sub = 'vs ' + nx.oppShort + ' · ' + (nx.home ? '홈' : '원정');
          if (nx.open) { st = '지금'; cls = 'open'; }
          else { st = '리그 ' + nx.gate + 'R 후'; cls = 'soon'; }
        } else if (c.out) {
          sub = '이번 시즌 탈락'; st = '—'; cls = 'past lose';
        } else {
          sub = '리그 ' + CUP_GATES[i] + 'R 후'; st = 'D-' + Math.max(0, CUP_GATES[i] - cur); cls = 'far';
        }
        rows.push({ key: CUP_GATES[i] - 0.5, kind: 'cup', when: CUP_ROUNDS[i], ico: '🏆',
          title: 'FA컵 ' + CUP_ROUNDS[i], sub: sub, st: st, cls: cls });
      }
    }
    rows.sort(function (a, b) { return a.key - b.key; });
    var first = rows.length, j;
    for (j = 0; j < rows.length; j++) {
      if (rows[j].cls !== 'past' && rows[j].cls !== 'past win' && rows[j].cls !== 'past lose') { first = j; break; }
    }
    return rows.slice(Math.max(0, first - 1), Math.max(0, first - 1) + max);
  }
  function scheduleHTML() {
    var rows = scheduleRows(7), html = '', i, r;
    for (i = 0; i < rows.length; i++) {
      r = rows[i];
      html += '<div class="sched-row ' + r.kind + ' ' + r.cls + '" data-k="' + r.kind + '">' +
        '<span class="sch-when">' + esc(r.when) + '</span>' +
        '<span class="sch-ico">' + r.ico + '</span>' +
        '<b class="sch-title">' + esc(r.title) + '</b>' +
        '<span class="sch-sub">' + esc(r.sub) + '</span>' +
        '<em class="sch-st">' + esc(r.st) + '</em></div>';
    }
    var nx = cupNext(), note = '';
    if (nx && nx.open) {
      note = '<div class="sched-note cup">🏆 FA컵 ' + nx.round + '이 열렸습니다 — 홈의 기본 킥오프가 FA컵으로 바뀝니다.</div>';
    } else if (nx && !S.seasonOver) {
      note = '<div class="sched-note">다음 FA컵은 ' + nx.round + ' · 리그 ' + nx.gate + 'R 경기 후 (' + Math.max(0, nx.gate - S.round) + '경기 남음)</div>';
    } else if (S.cup && S.cup.champion === 'me') {
      note = '<div class="sched-note cup">🏆 이번 시즌 FA컵 우승 — 다음 시즌 32강부터 다시 시작합니다.</div>';
    }
    return '<div class="card lm-item" id="home-schedule"><div class="card-head"><b>시즌 통합 일정</b>' +
      '<span class="meta">리그 ' + roundLabel() + ' · FA컵 32강~결승</span></div>' +
      cupPathHTML() + '<div class="sched-list">' + html + '</div>' + note + '</div>';
  }
  /* 히어로 아래 '다음 일정' 한 줄 — 지금 뜬 경기 다음에 무엇이 오는지 */
  function nextUpHTML() {
    var rows = scheduleRows(9), out = [], i, seen = 0;
    for (i = 0; i < rows.length; i++) {
      var r = rows[i];
      if (r.cls === 'past' || r.cls === 'past win' || r.cls === 'past lose') { continue; }
      seen++;
      if (seen === 1) { continue; }            /* 히어로에 이미 뜬 이번 경기 */
      out.push(r);
      if (out.length >= 2) { break; }
    }
    if (!out.length) { return ''; }
    var tx = out.map(function (x) { return x.ico + ' ' + x.title + ' <em>' + esc(x.sub) + '</em>'; }).join('<i>·</i>');
    return '<div class="lb-nextup"><span>다음</span>' + tx + '</div>';
  }

  function cupStatusText() {
    var c = S.cup;
    if (!c || !c.init) { return '—'; }
    if (c.champion === 'me') { return '우승'; }
    if (c.champion) { return '탈락 · 우승 ' + cupShort(c.champion); }
    if (c.out) { return '탈락'; }
    return CUP_TIERS[Math.min(5, c.best || 0)] + ' 진출';
  }
  function cupPathHTML() {
    var c = S.cup, nx = cupNext(), i, html = '';
    if (!c || !c.init) { return ''; }
    for (i = 0; i < CUP_ROUNDS.length; i++) {
      var tie = cupUserTie(i), cls = 'cup-ch', txt = CUP_ROUNDS[i];
      if (tie && tie.win) {
        var won = tie.win === 'me';
        cls += won ? ' w' : ' l';
        txt = CUP_ROUNDS[i] + ' ' + (tie.pk ? 'PK ' + tie.pk[0] + '-' + tie.pk[1] : tie.hs + ':' + tie.as) + (won ? ' 승' : ' 패');
      } else if (nx && nx.r === i) {
        cls += ' now';
        txt = CUP_ROUNDS[i] + ' vs ' + nx.oppShort;
      } else {
        cls += ' idle';
      }
      html += '<span class="' + cls + '">' + esc(txt) + '</span>';
    }
    return '<div class="cup-path">' + html + '</div>';
  }
  function cupHTML() {
    var c = S.cup;
    if (!c || !c.init) { return ''; }
    var nx = cupNext(), body;
    if (nx) {
      body = '<div class="cup-next">' +
        '<div class="b" style="font-size:11px">' + nx.round + ' vs ' + esc(nx.oppShort) +
        ' <span class="tiny muted">' + (nx.home ? '홈' : '원정') + ' · 전력 ' + effPowOf(opponentTeam(nx.opp)) + '</span></div>' +
        '<div class="tiny muted">' + (nx.open ? '지금 치를 수 있습니다 · 무승부는 승부차기' : '리그 ' + nx.gate + 'R 경기 후 열립니다 · 남음 ' + Math.max(0, nx.gate - S.round) + '경기') + '</div>' +
        (nx.open ? '<button class="btn primary sm wide" style="margin-top:4px" data-act="cupstart">FA컵 킥오프</button>' :
          '<div style="margin-top:4px"><span class="chip sky">D-' + Math.max(0, nx.gate - S.round) + '</span></div>') + '</div>';
    } else if (c.champion === 'me') {
      body = '<div class="cup-done win">🏆 FA컵 우승 — ' + esc(cupMyShort()) + ' · 상금 ' + fmt(CUP_CHAMP) + ' 지급</div>';
    } else if (c.out) {
      body = '<div class="cup-done">' + (CUP_TIERS[Math.min(5, c.best || 0)]) + '에서 탈락 · 우승 ' + esc(c.champion ? cupName(c.champion) : '—') + '</div>';
    } else {
      body = '<div class="cup-done">시즌 종료 — 다음 시즌 32강부터 다시 시작합니다.</div>';
    }
    return '<div class="card cup-card"><div class="card-head"><span class="dot"></span><b>FA컵</b>' +
      '<span class="meta">1·2부 32강 · 단판 · ' + esc(cupStatusText()) + '</span></div>' +
      cupPathHTML() + body +
      '<button class="btn ghost sm wide" style="margin-top:5px" data-act="cupbracket">대진표 보기 · 우승 ' + (c.trophies || 0) + '회</button></div>';
  }
  function trophyHTML() {
    var c = S.cup, i, hist = '';
    if (!c || !c.init) { return ''; }
    for (i = c.history.length - 1; i >= 0 && i >= c.history.length - 4; i--) {
      var h = c.history[i];
      hist += '<div class="tr-row"><b>S' + h.season + '</b><span>' + esc(h.result || '') + '</span><em>' + esc(h.champion || '—') + '</em></div>';
    }
    return '<div class="card trophy-card"><div class="card-head"><span class="dot"></span><b>트로피 캐비닛</b>' +
      '<span class="meta">FA컵 우승 ' + (c.trophies || 0) + '회</span></div>' +
      '<div class="tr-hero"><span class="tr-cup">🏆</span><div><b>FA컵 ' + (c.trophies || 0) + '회 우승</b>' +
      '<em>이번 시즌 ' + esc(cupStatusText()) + ' · 우승 상금 ' + fmt(CUP_CHAMP) + '</em></div></div>' +
      (hist ? '<div class="tr-list">' + hist + '</div>' :
        '<div class="tiny muted">아직 우승 기록이 없습니다. FA컵은 32강부터 결승까지 5경기입니다.</div>') +
      '</div>';
  }
  function cupBracketHTML() {
    var c = S.cup, i, j, html = '', cols = '';
    if (!c || !c.init) { return '<div class="tiny muted">아직 편성되지 않았습니다.</div>'; }
    for (i = 0; i < CUP_ROUNDS.length; i++) {
      var ties = c.rounds[i] || [];
      cols = '<div class="bk-col"><div class="bk-h">' + CUP_ROUNDS[i] + '<em>' + (ties.length ? ties.length + '경기' : '대기') + '</em></div>';
      for (j = 0; j < ties.length; j++) {
        var t = ties[j], mine = t.h === 'me' || t.a === 'me';
        cols += '<div class="bk-tie' + (mine ? ' me' : '') + '">' +
          '<span class="bk-t' + (t.win && t.win === t.h ? ' w' : '') + '">' + esc(cupShort(t.h)) + '</span>' +
          '<b class="bk-s">' + (t.hs === null ? '-' : t.hs) + (t.pk ? '<em>PK' + t.pk[0] + '</em>' : '') + '</b></div>' +
          '<div class="bk-tie' + (mine ? ' me' : '') + '">' +
          '<span class="bk-t' + (t.win && t.win === t.a ? ' w' : '') + '">' + esc(cupShort(t.a)) + '</span>' +
          '<b class="bk-s">' + (t.as === null ? '-' : t.as) + (t.pk ? '<em>PK' + t.pk[1] + '</em>' : '') + '</b></div>';
      }
      cols += '</div>';
      html += cols;
    }
    return '<div class="bk-path">' + cupMyPathRows() + '</div><div class="bk-wrap">' + html + '</div>' +
      '<div class="tiny muted" style="margin-top:5px">· 32강은 1부 상위 16 + 2부 상위 16(우리 구단 포함)입니다.<br>' +
      '· 무승부는 승부차기로 승자를 가립니다. 라운드 통과마다 상금·팬이 지급됩니다.<br>' +
      '· 컵 경기는 리그 라운드를 소모하지 않습니다.</div>';
  }
  function cupMyPathRows() {
    var c = S.cup, i, rows = '';
    for (i = 0; i < CUP_ROUNDS.length; i++) {
      var tie = cupUserTie(i);
      if (!tie) { continue; }
      var opp = tie.h === 'me' ? tie.a : tie.h;
      var res = tie.win ? (tie.win === 'me' ? '승' : '패') : '예정';
      var cls = tie.win ? (tie.win === 'me' ? 'w' : 'l') : 'now';
      rows += '<div class="bk-prow ' + cls + '"><b>' + CUP_ROUNDS[i] + '</b><span>' + esc(cupShort(opp)) + '</span>' +
        '<em>' + (tie.hs === null ? '—' : tie.hs + ':' + tie.as) + (tie.pk ? ' PK ' + tie.pk[0] + '-' + tie.pk[1] : '') + '</em>' +
        '<i>' + res + '</i></div>';
    }
    return rows || '<div class="tiny muted">아직 대진표가 만들어지지 않았습니다.</div>';
  }

  /* ── ② 시즌 시상식 · 명예의 전당 ───────────────────────── */
  var AI_SUR = ['강', '김', '박', '이', '최', '정', '한', '윤', '장', '임', '오', '서', '신', '권', '황', '안', '송', '류', '전', '홍'];
  var AI_GIVEN = ['도현', '민재', '준서', '우진', '태호', '성민', '지훈', '현우', '재윤', '동하', '시우', '건우', '유찬', '하람', '정우', '승민', '규민', '의준', '찬영', '세훈'];
  function h32(str) {
    var h = 2166136261, i;
    str = String(str || '');
    for (i = 0; i < str.length; i++) { h ^= str.charCodeAt(i); h = (h * 16777619) >>> 0; }
    return h >>> 0;
  }
  function lcg(seed) {
    var s = seed >>> 0;
    return function () { s = (s * 1664525 + 1013904223) >>> 0; return s / 4294967296; };
  }
  function aiPosName(seed) {
    return AI_SUR[seed % AI_SUR.length] + AI_GIVEN[Math.floor(seed / 32) % AI_GIVEN.length];
  }
  function ensureStats() {
    if (!S.stats || typeof S.stats !== 'object' || S.stats.season !== S.season || !S.stats.by) {
      S.stats = { season: S.season, by: {} };
    }
    return S.stats;
  }
  function statOf(p) {
    var stx = ensureStats();
    return stx.by[p.id] || null;
  }
  function aiSeasonCandidates(rankMap) {
    var out = [], both = DS.teamsOf(1).concat(DS.teamsOf(2)), i, j;
    var POSG = ['GK', 'CB', 'CM', 'ST'];
    for (i = 0; i < both.length; i++) {
      var t = both[i], k = t.strength / 64, boost = t.division === 1 ? 1.18 : 1;
      var seed = h32(t.id + '|' + S.season), rng = lcg(seed);
      for (j = 0; j < POSG.length; j++) {
        var pos = POSG[j], r = rng(), g, a;
        if (pos === 'ST') {
          g = Math.round(clamp(38 * 0.30 * k * boost * (0.72 + r * 0.70), 2, 30));
          a = Math.round(clamp(38 * 0.06 * k * (0.5 + r), 0, 8));
        } else if (pos === 'CM') {
          g = Math.round(clamp(38 * 0.10 * k * (0.5 + r), 1, 12));
          a = Math.round(clamp(38 * 0.18 * k * boost * (0.70 + r * 0.70), 2, 20));
        } else {
          g = Math.round(clamp(38 * 0.03 * k * r, 0, 4));
          a = Math.round(clamp(38 * 0.04 * k * r, 0, 6));
        }
        out.push({
          name: aiPosName(seed + j * 7919), team: t.name, teamShort: t.short, teamId: t.id,
          pos: pos, g: g, a: a, rt: Math.round(clamp(6.15 + (k - 1) * 1.1 + r * 0.5, 5.8, 8.4) * 10) / 10,
          ovr: Math.round(clamp(t.strength + (pos === 'ST' ? 2 : 0) + r * 3, 45, 94)),
          mine: false, rank: rankMap[t.id] || 12
        });
      }
    }
    return out;
  }
  function seasonAwards() {
    var stx = ensureStats(), i, mine = [], rankMap = {};
    var tb = S.table.slice(), ob = S.otherTable.slice();
    sortRows(tb); sortRows(ob);
    for (i = 0; i < tb.length; i++) { rankMap[tb[i].id] = i + 1; }
    for (i = 0; i < ob.length; i++) { rankMap[ob[i].id] = i + 1; }
    for (i = 0; i < S.squad.length; i++) {
      var p = S.squad[i], rec = stx.by[p.id];
      if (!rec || !rec.n) { continue; }
      mine.push({
        name: p.name, pos: p.pos, team: S.club.name, teamShort: cupMyShort(), teamId: 'me', id: p.id,
        g: rec.g || 0, a: rec.a || 0, rt: Math.round((rec.rt / rec.n) * 10) / 10, ovr: DS.ratingOf(p),
        mine: true, rank: ourRank(), apps: rec.apps || 0
      });
    }
    var all = mine.concat(aiSeasonCandidates(rankMap));
    function bestBy(key, tieKey) {
      var b = null;
      for (var q = 0; q < all.length; q++) {
        var c = all[q];
        if (!b || c[key] > b[key] || (c[key] === b[key] && c[tieKey] > b[tieKey])) { b = c; }
      }
      return b;
    }
    function mvScore(c) {
      var rankBonus = c.rank === 1 ? 6 : (c.rank <= 4 ? 3 : (c.rank <= 10 ? 1 : 0));
      return c.g * 2.4 + c.a * 1.8 + (c.rt - 6) * 10 + (c.ovr - 60) * 0.25 + rankBonus;
    }
    var scorer = bestBy('g', 'rt'), assist = bestBy('a', 'rt'), mvp = null, q2;
    for (q2 = 0; q2 < all.length; q2++) { if (!mvp || mvScore(all[q2]) > mvScore(mvp)) { mvp = all[q2]; } }
    /* 베스트 11 — GK 1 · DF 4 · MF 3 · FW 3 */
    var groups = { GK: 1, DF: 4, MF: 3, FW: 3 }, xi = [], used = {};
    var order = ['GK', 'DF', 'MF', 'FW'];
    for (i = 0; i < order.length; i++) {
      var grp = order[i], cand = [], j;
      for (j = 0; j < all.length; j++) {
        var c2 = all[j];
        if (used[c2.name + c2.team]) { continue; }
        if (DS.posGroup(c2.pos) !== grp) { continue; }
        cand.push(c2);
      }
      cand.sort(function (a, b) { return mvScore(b) - mvScore(a); });
      for (j = 0; j < cand.length && j < groups[grp]; j++) {
        used[cand[j].name + cand[j].team] = 1;
        xi.push({ pos: cand[j].pos, name: cand[j].name, team: cand[j].teamShort, g: cand[j].g, a: cand[j].a, ovr: cand[j].ovr, mine: cand[j].mine, id: cand[j].id });
      }
    }
    var ourWins = [], bonus = { money: 0, fans: 0 };
    function mark(c, label) {
      if (!c) { return; }
      if (c.mine) { ourWins.push({ name: c.name, label: label, id: c.id }); }
    }
    mark(scorer, '득점왕');
    mark(assist, '도움왕');
    mark(mvp, '시즌 MVP');
    /* v88 — 시상식 일시금 축소(전관왕 14,900 → 6,050). 팬 보상은 그대로. */
    if (scorer && scorer.mine) { bonus.money += 1000; bonus.fans += 150; }
    if (assist && assist.mine) { bonus.money += 700; bonus.fans += 100; }
    if (mvp && mvp.mine) { bonus.money += 1600; bonus.fans += 250; }
    for (i = 0; i < xi.length; i++) {
      if (xi[i].mine) { ourWins.push({ name: xi[i].name, label: '베스트 11', id: xi[i].id }); bonus.money += 250; bonus.fans += 30; }
    }
    return {
      scorer: scorer, assist: assist, mvp: mvp, best11: xi, ourWins: ourWins, bonus: bonus,
      pool: all.length, mineCount: mine.length
    };
  }
  function awardsOneHTML(label, c, icon) {
    if (!c) { return ''; }
    return '<div class="aw-row' + (c.mine ? ' me' : '') + '"><span class="aw-ic">' + icon + '</span>' +
      '<div style="min-width:0;flex:1 1 auto"><div class="aw-lb">' + label + '</div>' +
      '<div class="aw-nm">' + esc(c.name) + (c.mine ? ' <span class="chip lime">우리 구단</span>' : ' <span class="tiny muted">' + esc(c.teamShort || c.team) + '</span>') + '</div></div>' +
      '<div class="aw-v">' + (label === '도움왕' ? c.a + '도움' : (label === '시즌 MVP' ? 'OVR ' + c.ovr : c.g + '골')) + '</div></div>';
  }
  function awardsHTML(aw) {
    if (!aw) { return ''; }
    var i, xi = '';
    for (i = 0; i < aw.best11.length; i++) {
      var c = aw.best11[i];
      xi += '<span class="aw-pill' + (c.mine ? ' me' : '') + '"><b>' + c.pos + '</b>' + esc(shortName(c.name)) +
        '<em>' + esc(c.team) + '</em></span>';
    }
    return awardsOneHTML('시즌 MVP', aw.mvp, '🏆') +
      awardsOneHTML('득점왕', aw.scorer, '⚽') +
      awardsOneHTML('도움왕', aw.assist, '🅰') +
      '<div class="aw-xi-h">베스트 11</div><div class="aw-xi">' + xi + '</div>' +
      '<div class="tiny muted" style="margin-top:3px">우리 구단 수상 보너스 ' + fmt(aw.bonus.money) + ' + 팬 ' + aw.bonus.fans + (aw.ourWins.length ? ' · ' + aw.ourWins.length + '관왕' : '') + '</div>';
  }

  function ensureHof() { if (!Array.isArray(S.hof)) { S.hof = []; } return S.hof; }
  function hofAdd(p, reason, kind) {
    if (!p) { return null; }
    ensureHof();
    kind = kind || 'award';
    var apps = p.apps || 0, ovr = Math.max(p.ovrMax || 0, DS.ratingOf(p));
    /* v42 — 은퇴식은 기록과 무관하게 반드시 헌액한다(구단이 세운 공을 남기는 자리) */
    if (kind.indexOf('award') !== 0 && kind !== 'retire' && kind !== 'bigmove' && apps < 10 && ovr < 70) { return null; }
    var i;
    for (i = 0; i < S.hof.length; i++) {
      if (S.hof[i].id === p.id && S.hof[i].kind === kind && S.hof[i].reason === reason) { return null; }
    }
    var e = {
      id: p.id, name: p.name, pos: p.pos, rarity: p.rarity, pic: p.pic, ovr: ovr,
      /* v60 — 영구 결번에 쓸 등번호 */
      no: p.number || null,
      apps: apps, goals: p.goals || 0, assists: p.assists || 0,
      from: p.fromSeason || S.season, to: S.season, reason: reason, kind: kind,
      awards: (p.awardList || []).slice(0, 6), at: Date.now()
    };
    S.hof.unshift(e);
    if (S.hof.length > 40) { S.hof.pop(); }
    S.log.push('명예의 전당 헌액 — ' + p.name + ' (' + reason + ')');
    return e;
  }
  function hofFromAwards(aw) {
    if (!aw || !aw.ourWins || !aw.ourWins.length) { return; }
    var map = {}, ids = [], i;
    for (i = 0; i < aw.ourWins.length; i++) {
      var w = aw.ourWins[i];
      if (!map[w.id]) { map[w.id] = []; ids.push(w.id); }
      if (map[w.id].indexOf(w.label) < 0) { map[w.id].push(w.label); }
    }
    for (i = 0; i < ids.length; i++) {
      var p = byId(ids[i]);
      if (!p) { continue; }
      if (!p.awardList) { p.awardList = []; }
      var tag = 'S' + S.season + ' ' + map[ids[i]].join(' · ');
      if (p.awardList.indexOf(tag) < 0) { p.awardList.push(tag); }
      hofAdd(p, tag, 'award:S' + S.season);
    }
  }
  function hofHTML(limit, noEntry, wide) {
    ensureHof();
    var i, rows = '', lim = (typeof limit === 'number' ? limit : 6);
    var list = S.hof.slice(0, lim || S.hof.length);
    if (!list.length) {
      return '<div class="card' + (wide ? ' span2' : '') + '"><div class="card-head"><span class="dot"></span><b>명예의 전당</b><span class="meta">명예의 전당</span></div>' +
        '<div class="tiny muted">아직 헌액된 선수가 없습니다. 시즌 MVP·득점왕·도움왕 수상, 5시즌 이상 활약, 방출 시 헌액됩니다.</div></div>';
    }
    for (i = 0; i < list.length; i++) {
      var e = list[i];
      rows += '<div class="hof-row"><span class="hof-nm">' + (e.pic ? '<img src="' + DS.Art.headSrc(e) + '" alt="">' : '') +
        '<b>' + esc(e.name) + '</b><em>' + e.pos + ' · ' + esc(DS.rarityName ? DS.rarityName(e.rarity) : '') + '</em></span>' +
        '<span class="hof-st"><b>' + (e.ovr || 0) + '</b>OVR · ' + (e.apps || 0) + '경기 ' + (e.goals || 0) + '골 ' + (e.assists || 0) + '도움</span>' +
        '<span class="hof-rs">' + esc(e.reason) + '<em>S' + (e.from || 1) + '~S' + (e.to || 1) + '</em></span></div>';
    }
    return '<div class="card' + (wide ? ' span2' : '') + '"><div class="card-head"><span class="dot"></span><b>명예의 전당</b><span class="meta">' + S.hof.length + '명 · 헌액</span></div>' +
      rows + (list.length < S.hof.length ? '<button class="btn ghost sm wide" style="margin-top:5px" data-act="hofopen">전체 보기</button>' : '') +
      /* v78 — 명예의 전당 '올스타 11' 스페셜 대전 진입 */
      (noEntry ? '' : '<div class="hof11-entry"><div><b>⭐ 명예의 전당 올스타 11</b>' +
        '<span>' + hofAsPlan().mine + '명의 우리 레전드가 뛰는 스페셜 대전 · 전력 ' + effPowOf({strength: hofAsPlan().strength}) + '</span></div>' +
        '<button class="btn sm primary" data-act="hofopen">도전</button></div>') +
      '</div>';
  }
  function hofAllHTML() {
    /* v78 — 전체 보기 모달 맨 위에 올스타 11 라인업 */
    return '<div class="hofall">' + hofAsHTML() + (S.hof.length ? hofHTML(0, true) : '') + '</div>';
  }

  /* ═══════════════════════════════════════════════════════════════════
     v78 — 프로 서사 3대 시스템
       ① 선수 기복(폼) 드라마 — 최근 평점·연승/연패·출전 기회로 폼이 오르내리고
          경기 판정(슛 감각·패스 정확도·압박 집중력)에 ±4~8%로 체감된다.
       ② 유소년 계약/방출 · 가상 국가대표 차출 · 가상 빅클럽 오퍼 일러스트 모달
       ③ 명예의 전당 '올스타 11' 스페셜 대전
     호진님 확정 사항: 부상 결장 없음 · 100% 라이선스 클린(가상 구단·인물) · 100% 한국어 · 세이브 호환.
     ═══════════════════════════════════════════════════════════════════ */

  function ensureV78() {
    if (!S.v78 || typeof S.v78 !== 'object') { S.v78 = {}; }
    var v = S.v78;
    if (!v.hof || typeof v.hof !== 'object') { v.hof = {}; }
    if (typeof v.hof.plays !== 'number') { v.hof.plays = 0; }
    if (typeof v.hof.wins !== 'number') { v.hof.wins = 0; }
    if (typeof v.hof.badge !== 'number') { v.hof.badge = 0; }
    if (typeof v.hof.lastSeason !== 'number') { v.hof.lastSeason = 0; }
    if (!v.hof.last || typeof v.hof.last !== 'object') { v.hof.last = null; }
    if (!v.story || typeof v.story !== 'object') { v.story = {}; }
    if (!('pending' in v.story)) { v.story.pending = null; }
    if (!Array.isArray(v.story.log)) { v.story.log = []; }
    if (typeof v.story.count !== 'number') { v.story.count = 0; }
    if (typeof v.story.lastRound !== 'number') { v.story.lastRound = -1; }
    if (!Array.isArray(v.drama)) { v.drama = []; }
    v.version = 78;
    return v;
  }
  /* 옛 세이브 · 새 선수 — 1군과 아카데미 전원의 폼을 한 번 정리한다(로드·시즌 전환에서 부른다) */
  function ensureFormsAll() {
    var i, y;
    if (!S || !S.squad) { return 0; }
    for (i = 0; i < S.squad.length; i++) { DS.ensureForm(S.squad[i]); }
    y = (S.youth && Array.isArray(S.youth.intake)) ? S.youth.intake : [];
    for (i = 0; i < y.length; i++) { DS.ensureForm(y[i]); }
    return S.squad.length + y.length;
  }

  /* v78 액션 라우터 — onAction 이 v60Action 다음에 부른다 */
  function v78Action(act, t) {
    if (act === 'storyopen') {
      var pend = ensureV78().story.pending;
      if (!pend) { toast('지금은 구단 앞으로 온 편지가 없습니다.'); return true; }
      storyModal(pend.type, pend.pid);
      return true;
    }
    if (act === 'storygo') {
      storyResolve(t.getAttribute('data-c') === 'yes' ? 'yes' : 'no',
        t.getAttribute('data-type'), t.getAttribute('data-id'), t.getAttribute('data-club'));
      return true;
    }
    /* 유소년 계약/방출은 일러스트 모달을 거친 뒤에 실행한다 */
    if (act === 'youthpromote') {
      var yp = youthById(youthSel.id);
      if (!yp || youthPromoLeft() <= 0) { doYouthPromote(youthSel.id); return true; }
      if (squadFull()) { doYouthPromote(youthSel.id); return true; }
      storyModal('youthcallup', yp.id);
      return true;
    }
    if (act === 'youthsell') {
      var ys = youthById(youthSel.id);
      if (!ys) { return true; }
      storyModal('youthrelease', ys.id);
      return true;
    }
    if (act === 'hofmatch') { closeModal(); startMatch('hof', {}); return true; }
    if (act === 'hofaslineup') { setSheet('명예의 전당 올스타 11', hofAsHTML(), 'hof-sheet'); return true; }
    return false;
  }

  /* ── ① 폼 UI 조각 ─────────────────────────────────────────────── */
  function formChipHTML(p, extraCls) {
    var f = DS.ensureForm(p), st = DS.formState(f.st);
    return '<span class="fm-chip ' + st.k + (extraCls ? ' ' + extraCls : '') + '" title="' + esc(st.ko) + ' · ' + st.fx + '">' +
      st.icon + ' ' + st.name + '</span>';
  }
  /* 최근 5경기 평점 막대 — 6.0이 가운데, 10이 꽉 참 */
  function formBarsHTML(p) {
    var f = DS.ensureForm(p), i, h, out = '';
    for (i = 0; i < 5; i++) {
      h = f.hist[f.hist.length - 5 + i];
      if (typeof h !== 'number') { out += '<i class="fm-bar empty"></i>'; continue; }
      var pct = Math.max(6, Math.min(100, Math.round((h - 3.5) / 6.5 * 100)));
      out += '<i class="fm-bar' + (h >= 7.2 ? ' hot' : (h <= 5.6 ? ' cold' : '')) + '" style="height:' + pct + '%" title="' + h.toFixed(1) + '"></i>';
    }
    return '<span class="fm-bars">' + out + '</span>';
  }
  function formBandHTML(p) {
    var f = DS.ensureForm(p), st = DS.formState(f.st), hist = f.hist.slice(-5);
    var nums = hist.length ? hist.map(function (x) { return x.toFixed(1); }).join(' · ') : '아직 경기 기록이 없습니다';
    return '<div class="band">선수 기복<span>최근 5경기 평점 · 폼 상태</span></div>' +
      '<div class="fm-box ' + st.k + '">' +
      '<div class="fm-top"><b class="fm-ic">' + st.icon + '</b><div><div class="fm-nm">' + st.name + '</div>' +
      '<div class="fm-ko">' + esc(st.ko) + ' · ' + esc(st.fx) + '</div></div>' + formBarsHTML(p) + '</div>' +
      '<div class="fm-gauge"><i style="width:' + Math.round(f.v) + '%"></i><em>' + Math.round(f.v) + '/100</em></div>' +
      '<div class="fm-hist">최근 평점 ' + nums + (f.rev > 0 ? ' · <b class="fm-rev">부활 각성 ' + f.rev + '경기 남음</b>' : '') + '</div>' +
      (f.note ? '<div class="fm-note">' + esc(f.note) + '</div>' : '') +
      '<div class="fm-help">폼은 최근 경기 평점·연승/연패·출전 기회로 오르내리고, 경기 중 슛·패스·압박에 그대로 걸립니다. 슬럼프는 라커룸 이벤트·특훈으로 되살릴 수 있습니다.</div></div>';
  }

  /* 경기 후 폼 갱신 — 평점 하나가 선수의 사연이 된다.
     · 평점 6.0 기준 ±(10점/1.0) · 팀 승/무/패 ±3 · 득점 +3/골
     · 3경기 연속 7.2 이상이면 '절정' 문턱 보너스, 3경기 연속 5.6 이하면 추가 하락
     · 슬럼프(v≤46)에서 55 이상 + 평점 7.2 이상으로 뛰면 '부활 각성'(2경기)
     · 출전하지 않은 선수는 55 쪽으로 천천히 식는다(출전 기회의 드라마) */
  function formAfterMatch(res, kind) {
    var i, p, f, seen = {}, out = [], rs = (res && res.ratings) || [];
    var win = res && res.homeScore > res.awayScore, draw = res && res.homeScore === res.awayScore;
    var team = win ? 3 : (draw ? 0 : -3);
    /* v80 — 플레잉 코치(1군 베테랑)의 슬럼프 방어: 하락 폭을 +3~4 만큼 줄인다 */
    var vpc = playingCoach();
    var guard = vpc.formGuard || 0;
    for (i = 0; i < rs.length; i++) {
      var rr = rs[i];
      p = byId(rr.id);
      if (!p) { continue; }
      f = DS.ensureForm(p);
      seen[p.id] = 1;
      var was = f.v, wasSt = f.st, wasSlump = (was <= DS.FORM_SLUMP);
      var d = (rr.rating - 6.0) * 10 + team + (rr.goals || 0) * 3;
      f.sg = (rr.rating >= 7.2) ? (f.sg || 0) + 1 : 0;
      f.sb = (rr.rating <= 5.6) ? (f.sb || 0) + 1 : 0;
      if (f.sg >= 3) { d += 4; }
      if (f.sb >= 3) { d -= 4; }
      if (d < 0 && guard) { d = Math.min(0, d + guard); }        /* v80 — 베테랑 코치가 폼 하락을 막는다 */
      f.v = Math.max(0, Math.min(100, Math.round(was + d)));
      f.hist.push(Math.round(rr.rating * 10) / 10);
      if (f.hist.length > 5) { f.hist.shift(); }
      f.last = Math.round(rr.rating * 10) / 10;
      f.season = S.season;
      if (wasSlump && f.v >= 55 && rr.rating >= 7.2) {
        f.rev = 2;
        f.note = 'S' + S.season + ' ' + (S.round ? S.round + 'R' : '경기') + ' · ' + rr.rating.toFixed(1) + ' 평점으로 슬럼프 탈출';
      } else if (f.rev > 0) {
        f.rev = Math.max(0, f.rev - 1);
      }
      f.st = DS.formStateKey(f);
      var up = f.v - was;
      if (Math.abs(up) >= 8 || f.st !== wasSt) {
        out.push({ id: p.id, name: p.name, pos: p.pos, from: was, to: f.v, fromSt: wasSt, st: f.st, rev: f.rev, rating: f.last });
      }
    }
    /* 출전 기회를 못 받은 1군 — 폼이 55 쪽으로 식는다(벤치에서 감각이 떨어지는 서사) */
    for (i = 0; i < S.squad.length; i++) {
      p = S.squad[i];
      if (seen[p.id]) { continue; }
      f = DS.ensureForm(p);
      if (f.v === 55) { continue; }
      var was2 = f.v;
      f.v = Math.max(0, Math.min(100, f.v + (f.v > 55 ? -2 : 1)));
      f.st = DS.formStateKey(f);
      if (was2 >= DS.FORM_HOT && f.v < DS.FORM_HOT) {
        f.note = '출전 기회를 못 받아 감각이 식는 중';
        out.push({ id: p.id, name: p.name, pos: p.pos, from: was2, to: f.v, fromSt: 'hot', st: f.st, rev: 0, rating: f.last, bench: true });
      }
    }
    out.sort(function (a, b) { return Math.abs(b.to - b.from) - Math.abs(a.to - a.from); });
    var v = ensureV78();
    v.drama.unshift({ season: S.season, round: S.round, kind: kind, at: Date.now(), rows: out.slice(0, 8) });
    if (v.drama.length > 12) { v.drama.pop(); }
    return out;
  }
  /* 결과서의 '폼 드라마' — 누가 왜 올랐고 누가 식었는지 한 줄씩 */
  function formReportHTML(rows) {
    var i, out = '';
    for (i = 0; i < rows.length && i < 6; i++) {
      var r = rows[i], st = DS.formState(r.st);
      out += '<div class="fr-row ' + st.k + '"><span class="fm-chip ' + st.k + '">' + st.icon + ' ' + st.name + '</span>' +
        '<b>' + esc(shortName(r.name)) + '</b><em>' + r.pos + (r.bench ? ' · 벤치' : '') + '</em>' +
        '<span class="fr-line">' + esc(r.fromSt === r.st ? (r.from + '→' + r.to) : DS.formLine(r)) + '</span></div>';
    }
    return '<div class="band">폼 드라마<span>선수 기복 · 이번 경기</span></div>' +
      '<div class="card tight fr-card" style="margin:0 0 8px">' + out + '</div>';
  }

  /* ── ② 감정 이입 일러스트 모달 — 유소년 계약/방출 · 국대 차출 · 빅클럽 오퍼 ── */
  var STORY_ART = {
    youthcallup: 'assets/story/story-callup.webp',
    youthrelease: 'assets/story/story-release.webp',
    national: 'assets/story/story-national.webp',
    offer: 'assets/story/story-offer.webp'
  };
  var STORY_KIND = {
    youthcallup: { tag: '1군 콜업', ic: '🤝', title: '1군 프로 계약 — 악수의 순간' },
    youthrelease: { tag: '방출', ic: '🎒', title: '라커룸 뒷모습 — 작별' },
    national: { tag: '국가대표', ic: '🎖', title: '국가대표 소집 통지서' },
    offer: { tag: '빅클럽', ic: '🌍', title: '해외 빅클럽 오퍼' }
  };
  function storyAce() {
    var i, p, best = null, bv = -1;
    for (i = 0; i < S.squad.length; i++) {
      p = S.squad[i];
      var v = Math.max(DS.ratingOf(p), p.ovrMax || 0) * 10 + DS.ensureForm(p).v * 0.2;
      if (v > bv && p.pos !== 'GK') { bv = v; best = p; }
    }
    return best;
  }
  /* ═════════════════ v100 ⑤ — 대표팀 차출 순환 ═════════════════
     문제: v78~v99 는 매 4라운드마다 `storyAce()`(팀 최고 OVR)를 그대로 불러,
       같은 에이스가 매년·매번 차출돼 혼자 괴물이 됐다.
     해결: ① 시즌당 1인 1회(차출 명단에 오른 선수는 그 시즌 다시 부르지 않는다)
           ② 포지션 그룹 순환(FW → MF → DF → GK) ③ 같은 그룹 안에서는 그 시즌 폼·OVR 이 좋은 선수.
     명단에 오른 시점을 기록하므로, 사양(거절)해도 그 시즌에 또 편지가 오지 않는다(스팸 0). */
  function natCoarse(pos) {
    if (pos === 'GK') { return 'gk'; }
    if (pos === 'ST' || pos === 'CF' || pos === 'LWF' || pos === 'RWF') { return 'fw'; }
    if (pos === 'AM' || pos === 'CM' || pos === 'DM' || pos === 'LM' || pos === 'RM') { return 'mf'; }
    return 'df';
  }
  var NAT_ROT = ['fw', 'mf', 'df', 'gk'];
  function natState() {
    var v = ensureV78(), st = v.story;
    if (!st.nat || st.nat.season !== S.season) { st.nat = { season: S.season, ids: [], rot: 0 }; }
    if (!st.nat.ids) { st.nat.ids = []; }
    return st.nat;
  }
  function natCalledUp(p) {
    var n = natState();
    return !!(p && n.ids.indexOf(p.id) >= 0);
  }
  function natMark(p) {
    var n = natState();
    if (p && n.ids.indexOf(p.id) < 0) { n.ids.push(p.id); n.rot = (n.rot + 1) % NAT_ROT.length; }
  }
  /* 이번 시즌 대표팀에 부를 선수 — 이미 부른 선수는 제외하고 포지션 그룹을 돌린다 */
  function natAce() {
    var n = natState(), i, g, p, best, bv, f;
    function pick(grp) {
      best = null; bv = -1e9;
      for (i = 0; i < S.squad.length; i++) {
        p = S.squad[i];
        if (p.pos === 'GK' && grp !== 'gk') { continue; }
        if (grp === 'gk' && p.pos !== 'GK') { continue; }
        if (natCoarse(p.pos) !== grp || natCalledUp(p)) { continue; }
        f = DS.ensureForm(p);
        var v = Math.max(DS.ratingOf(p), p.ovrMax || 0) * 10 + (f && typeof f.v === 'number' ? f.v : 0);
        if (v > bv) { bv = v; best = p; }
      }
      return best;
    }
    /* 이번 순번의 포지션 그룹 → 없으면 나머지 그룹을 순서대로 */
    var start = n.rot % NAT_ROT.length;
    for (i = 0; i < NAT_ROT.length; i++) {
      g = NAT_ROT[(start + i) % NAT_ROT.length];
      if (pick(g)) { return best; }
    }
    return null;
  }
  /* 4라운드마다 한 번, 확률적으로 한 통의 편지가 온다 — 국대 소집 → 빅클럽 오퍼 순으로 번갈아 */
  function v78MaybeStory() {
    var v = ensureV78(), st = v.story;
    if (st.pending) { return false; }
    if (S.seasonOver || S.round <= 0 || S.round % 4 !== 0) { return false; }
    if (st.lastRound === S.round) { return false; }
    var ace = storyAce();
    if (!ace) { return false; }
    if (!chance(0.62)) { st.lastRound = S.round; return false; }
    st.lastRound = S.round;
    var ovr = Math.max(DS.ratingOf(ace), ace.ovrMax || 0);
    /* v100 ⑤ — 대표팀은 순환 선발(시즌 1인 1회). 빅클럽 오퍼는 팀 최고 선수를 그대로 노린다. */
    var nat = natAce();
    if (st.count % 2 === 0 || ovr < 68) {
      if (!nat) { st.count += 1; return false; }
      natMark(nat);
      st.pending = { type: 'national', pid: nat.id, name: nat.name, at: Date.now() };
      ace = nat;
    } else {
      var club = DS.storyClubByIdx(st.count * 3 + S.season);
      st.pending = { type: 'offer', pid: ace.id, name: ace.name, club: club.id, fee: offerFeeOf(ace), at: Date.now() };
    }
    st.count += 1;
    S.log.push('구단 앞으로 편지 — ' + (st.pending.type === 'national' ? '국가대표 소집 통지서' : '해외 구단 오퍼') + ' (' + ace.name + ')');
    return true;
  }
  function storyCardHTML() {
    var v = ensureV78(), pend = v.story.pending;
    if (!pend) { return ''; }
    var isNat = pend.type === 'national';
    var kind = isNat ? STORY_KIND.national : STORY_KIND.offer;
    var club = isNat ? DS.NAT_TEAM : DS.storyClubOf(pend.club);
    return '<div class="card story-card ' + (isNat ? 'nat' : 'offer') + '">' +
      '<div class="card-head"><span class="dot"></span><b>' + kind.ic + ' 구단 앞으로 온 편지</b><span class="meta">' + kind.tag + '</span></div>' +
      '<div class="sc-row"><span class="sc-art"><img src="' + STORY_ART[pend.type] + '" alt=""></span>' +
      '<div class="sc-tx"><b>' + (isNat ? '국가대표 소집 — ' + esc(club.name) : esc(club.name) + ' 이적 오퍼') + '</b>' +
      '<span>' + esc(pend.name) + ' · ' + (isNat ? 'A매치 명단 발표' : '이적료 ' + fmt(pend.fee)) + '</span></div>' +
      '<button class="btn primary sm" data-act="storyopen">편지 열기</button></div></div>';
  }
  function storyModal(type, pid, extra) {
    extra = extra || {};
    var p = pid ? byId(pid) : null, kind = STORY_KIND[type];
    if (!kind) { return; }
    var v = ensureV78(), i, rows = '', acts = '', desc = '', title = kind.title;
    function infoRow(k, val) { return '<div class="rline"><span>' + k + '</span><b style="margin-left:auto">' + val + '</b></div>'; }
    if (type === 'youthcallup' || type === 'youthrelease') {
      p = p || youthById(youthSel.id);
      if (!p) { toast('유소년 선수를 찾지 못했습니다.'); return; }
      rows = infoRow('이름', esc(p.name)) + infoRow('포지션 · 나이', p.pos + ' · ' + p.age + '세') +
        infoRow('OVR · 잠재', DS.ratingOf(p) + ' · ' + (p.pot || '—')) + infoRow('폼', formChipHTML(p));
      if (type === 'youthcallup') {
        desc = '아카데미 감독이 ' + esc(shortName(p.name)) + '의 손을 잡고 감독실로 들어왔습니다. 유소년 계약서에 사인하면 1군 라커룸 문이 열립니다 — 프로 계약은 구단이 건네는 첫 번째 신뢰입니다.';
        acts = '<button class="btn primary wide" data-act="storygo" data-c="yes" data-type="youthcallup" data-id="' + p.id + '">1군 계약서에 사인한다</button>' +
          '<button class="btn ghost wide" style="margin-top:6px" data-act="storygo" data-c="no">조금 더 키운 뒤에</button>';
      } else {
        desc = '라커룸 불이 반쯤 꺼져 있습니다. ' + esc(shortName(p.name)) + '이 가방을 메고 나옵니다. 이번 시즌 자리를 잡지 못했습니다 — 아카데미에서 방출하면 이적료 없이 자리를 비우고, 그 자리에는 새 유망주가 들어옵니다.';
        rows += infoRow('이적료', '없음 (0원)');
        acts = '<button class="btn red wide" data-act="storygo" data-c="yes" data-type="youthrelease" data-id="' + p.id + '">아카데미에서 방출한다 (이적료 없음)</button>' +
          '<button class="btn ghost wide" style="margin-top:6px" data-act="storygo" data-c="no">한 시즌 더 키운다</button>';
      }
    } else if (type === 'national') {
      var pend = v.story.pending;
      p = p || (pend ? byId(pend.pid) : null) || natAce() || storyAce();
      if (!p) { toast('선수를 찾지 못했습니다.'); return; }
      title = DS.NAT_TEAM.name + ' 소집 — 가상 국가대표';
      desc = '대표팀 감독의 서명이 찍힌 소집 통지서가 왔습니다. ' + esc(shortName(p.name)) +
        '을 A매치 명단에 올렸습니다. 차출되면 구단 명성과 팬이 오르고, 선수는 큰 무대에서 활약한 기록을 들고 돌아옵니다 — 그 활약만큼 세부 능력치가 조금씩 자랍니다(부상·결장 없음).';
      rows = infoRow('선수', esc(p.name) + ' · ' + p.pos + ' · OVR ' + DS.ratingOf(p)) +
        infoRow('차출 효과', '명성 +26 · 팬 +320 · 선수 EXP +1,200') +
        infoRow('선수 폼', '상승 (v +14)') +
        infoRow('돌아오면', (NAT_SUBS[natGroupOf(p.pos)] || []).map(function (x) { return x[1] + ' +1~2'; }).join(' · ') +
          ' · 기본기 성장 잔량');
      acts = '<button class="btn primary wide" data-act="storygo" data-c="yes" data-type="national">대표팀 차출을 승인한다</button>' +
        '<button class="btn ghost wide" style="margin-top:6px" data-act="storygo" data-c="no" data-type="national">구단 일정을 위해 사양한다</button>';
    } else if (type === 'offer') {
      var pend2 = v.story.pending;
      p = p || (pend2 ? byId(pend2.pid) : null) || storyAce();
      if (!p) { toast('선수를 찾지 못했습니다.'); return; }
      var club2 = DS.storyClubOf((pend2 && pend2.club) || extra.club || 'atlas');
      var fee2 = (pend2 && pend2.fee) || offerFeeOf(p);
      title = club2.name + ' 이적 오퍼';
      desc = club2.name + '에서 계약서를 보내왔습니다. ' + esc(shortName(p.name)) + '의 이름이 이미 찍혀 있습니다. 이적료 ' + fmt(fee2) + ' — 구단 역사에 남을 큰 결정입니다. 수락하면 선수는 떠나고, 거절하면 잔류를 선언하며 팬의 신뢰를 얻습니다.';
      rows = infoRow('구단', esc(club2.name) + ' · ' + esc(club2.region)) + infoRow('이적료', fmt(fee2)) +
        infoRow('선수', esc(p.name) + ' · ' + p.pos + ' · OVR ' + DS.ratingOf(p)) +
        infoRow('수락하면', '명성 +20 · 팬 +420 · 명예의 전당 헌액');
      acts = '<button class="btn primary wide" data-act="storygo" data-c="yes" data-type="offer" data-club="' + club2.id + '">이적을 수락한다 · ' + fmt(fee2) + '</button>' +
        '<button class="btn ghost wide" style="margin-top:6px" data-act="storygo" data-c="no" data-type="offer">잔류를 선언한다</button>';
    } else { return; }
    setSheet(kind.ic + ' ' + title,
      '<div class="story-wrap">' +
      '<div class="story-hero ' + type + '"><img src="' + STORY_ART[type] + '" alt="">' +
      '<div class="story-fade"></div><span class="story-tag">' + kind.tag + ' · 100% 가상 구단·인물</span></div>' +
      '<div class="story-copy"><div class="story-desc">' + desc + '</div>' +
      '<div class="card tight story-info">' + rows + '</div></div></div>' +
      '<div class="story-acts">' + acts + '</div>', 'story-sheet');
  }
  function storyResolve(choice, type, id, clubId) {
    var v = ensureV78(), st = v.story, out = null, natPending = null;
    if (type === 'youthcallup') {
      if (choice === 'yes') { closeModal(); doYouthPromote(id); toast('🤝 1군 계약 체결 — ' + (byId(id) ? byId(id).name : '')); }
      else { closeModal(); toast('아카데미에 한 시즌 더 남깁니다.'); }
      return;
    }
    if (type === 'youthrelease') {
      if (choice === 'yes') { closeModal(); doYouthSell(id); }
      else { closeModal(); toast('선수를 아카데미에 남겼습니다.'); }
      return;
    }
    var pend = st.pending;
    var p = byId((pend && pend.pid) || id);
    if (!p) { toast('선수를 찾지 못했습니다.'); st.pending = null; save(); closeModal(); renderAll(); return; }
    if (type === 'national') {
      if (choice === 'yes') {
        /* v79 — 대표팀에 다녀온 활약 리포트 + 실제 능력치 성장 */
        var natRep = natCallup(p);
        repAdd(26, '국대 차출');
        S.fans += 320;
        out = { rep: 26, fans: 320, exp: 1200, nat: natRep };
        S.log.push('S' + S.season + ' 국가대표 차출 — ' + p.name + ' · ' + natRep.lines[0] +
          ' · 명성 +26 · 팬 +320');
        toast('🎖 ' + p.name + ' 대표팀 복귀 — ' +
          (natRep.gains.length ? natRep.gains.map(function (x) { return x.name + ' +' + x.delta; }).join(' · ') : '폼 +14'));
        natPending = { p: p, rep: natRep };
      } else {
        DS.formShift(p, -6, '대표팀 차출을 사양했다');
        S.log.push('S' + S.season + ' 국가대표 차출 사양 — ' + p.name);
        toast(p.name + ' 차출 사양 · 선수가 아쉬움을 감추지 못합니다.');
      }
    } else if (type === 'offer') {
      var club = DS.storyClubOf(clubId || (pend && pend.club) || 'atlas');
      var fee = (pend && pend.fee) || offerFeeOf(p);
      if (choice === 'yes') {
        if (S.squad.length <= 12) { toast('선수단이 12명 이하일 때는 이적을 수락할 수 없습니다.'); return; }
        hofAdd(p, 'S' + S.season + ' ' + club.short + ' 이적', 'bigmove');
        S.money += fee;
        repAdd(20, '빅클럽 이적');
        S.fans += 420;
        removeFromSquad(p);
        S.log.push('S' + S.season + ' ' + p.name + ' → ' + club.name + ' 이적 · ' + fmt(fee));
        toast('🌍 ' + p.name + ' ' + club.short + ' 이적 · +' + fmt(fee));
        out = { fee: fee, club: club.name };
      } else {
        var f2 = DS.ensureForm(p);
        DS.formShift(p, 8, '잔류를 선언했다 — 팬들이 이름을 연호한다');
        f2.st = DS.formStateKey(f2);
        S.fans += 90;
        p.loyal = S.season;
        S.log.push('S' + S.season + ' ' + p.name + ' 잔류 선언 — 팬 +90');
        toast('💚 ' + p.name + ' 잔류 선언 · 팬 +90');
      }
    }
    st.log.unshift({ season: S.season, round: S.round, type: type, name: p.name, choice: choice, at: Date.now(), club: clubId || (pend && pend.club) || null });
    if (st.log.length > 10) { st.log.pop(); }
    st.pending = null;
    save();
    closeModal();
    renderAll();
    /* v79 — 수락하면 곧바로 '대표팀 복귀 리포트'(활약 + 능력치 획득)를 보여준다 */
    if (natPending) {
      var npk = natPending;
      global.setTimeout(function () { natReportSheet(npk.p, npk.rep); }, 240);
    }
    return out;
  }

  /* ═════════════ v79 — 대표팀 차출 활약 리포트 · 능력치 성장 복귀 ═════════════
     호진님: "프로 선수들이 중간중간에 대표팀 가는 거 있잖아. 만약에 그런 데 뽑히면
     가서 무슨 활약을 했고, 능력치 조금씩 얻어오는 걸로."
     · 수락하면 청룡 대표팀 A매치 평가전 2~3경기의 **포지션별 활약 스토리**(골·도움·킬패스·
       태클·선방·평점)를 만든다.
     · 세부 스탯은 p.subB(레벨업 보너스와 같은 저장 방식)에 +1~2씩 실제로 넣어 경기 엔진
       판정(DS.subK)이 바로 받고, 기본기(s·t·p)는 DS.growSoft 잔량으로 조금씩 자라
       OVR이 천천히 오른다(잠재 상한은 존중). */
  var NAT_FOES = ['노르드 대표팀', '몬테루나 대표팀', '사하라 대표팀', '오리엔트 대표팀'];
  var NAT_SUBS = {
    fw: [['fin', '결정력'], ['drb', '드리블']],
    wf: [['drb', '드리블'], ['cro', '크로스']],
    am: [['pas', '패스·시야'], ['fin', '결정력']],
    cm: [['pas', '패스·시야'], ['drb', '드리블']],
    dm: [['def', '수비·태클'], ['pas', '패스·시야']],
    df: [['def', '수비·태클'], ['phy', '체력·몸싸움']],
    wb: [['cro', '크로스'], ['def', '수비·태클']],
    gk: [['ref', '반사신경'], ['one', '1:1 저지']]
  };
  var NAT_CORE = { spd: 's', cro: 's', fin: 't', drb: 't', pas: 't', phy: 't', def: 'p',
    ref: 't', han: 'p', aer: 'p', pos: 'p', kck: 'p', one: 's' };
  function natGroupOf(pos) {
    if (pos === 'GK') { return 'gk'; }
    if (pos === 'ST' || pos === 'CF') { return 'fw'; }
    if (pos === 'LWF' || pos === 'RWF' || pos === 'LM' || pos === 'RM') { return 'wf'; }
    if (pos === 'AM') { return 'am'; }
    if (pos === 'CM') { return 'cm'; }
    if (pos === 'DM') { return 'dm'; }
    if (pos === 'LWB' || pos === 'RWB') { return 'wb'; }
    return 'df';
  }
  function natCallup(p) {
    var g = natGroupOf(p.pos), foe = U.pick(NAT_FOES), r = U.irange;
    var m = chance(0.3) ? 3 : 2;
    var goals = 0, assists = 0, clean = false, lines = [], i;
    var detail = '';
    if (g === 'fw') {
      goals = r(0, 2); assists = r(0, 1);
      if (goals) { lines.push(m + '경기 ' + goals + '골' + (assists ? ' ' + assists + '도움' : '')); }
      else { lines.push(m + '경기 ' + (assists ? assists + '도움' : '공격 포인트 없음') + ' · 상대 수비 견제를 끌어냈다'); }
      detail = '결정적 슈팅 ' + r(3, 6) + '회 · 공중볼 경합 승리 ' + r(2, 5) + '회';
    } else if (g === 'wf') {
      goals = r(0, 1); assists = r(0, 2);
      lines.push(m + '경기 ' + (goals ? goals + '골 ' : '') + (assists ? assists + '도움' : (goals ? '' : '공격 포인트 없음')));
      detail = '드리블 돌파 ' + r(4, 8) + '회 · 크로스 성공 ' + r(2, 5) + '회';
    } else if (g === 'am') {
      goals = r(0, 1); assists = r(0, 2);
      lines.push(m + '경기 ' + (goals ? goals + '골 ' : '') + (assists ? assists + '도움' : '찬스 메이킹'));
      detail = '킬패스 ' + r(3, 6) + '회 · 슈팅 기회 창출 ' + r(2, 5) + '회';
    } else if (g === 'cm') {
      assists = r(0, 1);
      lines.push(m + '경기 중원 장악' + (assists ? ' · 어시스트 ' + assists + '개' : ''));
      detail = '패스 성공률 ' + r(84, 93) + '% · 중원 탈취 ' + r(3, 7) + '회';
    } else if (g === 'dm') {
      clean = chance(0.45);
      lines.push(m + '경기 수비형 미드필더' + (clean ? ' · 클린시트 ' + r(1, m) + '경기' : ''));
      detail = '태클 성공 ' + r(4, 8) + '회 · 인터셉트 ' + r(3, 7) + '회';
    } else if (g === 'wb') {
      assists = r(0, 1); clean = chance(0.35);
      lines.push(m + '경기 윙백' + (assists ? ' · 어시스트 ' + assists + '개' : '') + (clean ? ' · 클린시트' : ''));
      detail = '오버래핑 ' + r(5, 9) + '회 · 크로스 성공 ' + r(2, 5) + '회';
    } else if (g === 'gk') {
      clean = chance(0.4);
      lines.push(m + '경기 ' + (clean ? '클린시트 ' + r(1, m) + '경기 · ' : '') + '선방 총 ' + r(6, 14) + '회');
      detail = '펀칭 ' + r(1, 4) + '회 · 공중볼 캐칭 ' + r(2, 6) + '회';
    } else {
      clean = chance(0.45);
      lines.push(m + '경기 ' + (clean ? '무실점 클린시트 ' + r(1, m) + '경기' : '수비 라인 지휘'));
      detail = '태클 성공 ' + r(4, 9) + '회 · 공중볼 경합 승리 ' + r(3, 8) + '회';
    }
    /* 평점 — 공격 포인트·클린시트·포지션 기여로 6.8~9.2 */
    var rating = 7.15 + goals * 0.34 + assists * 0.18 + (clean ? 0.22 : 0) + (r(0, 12) / 100);
    rating = Math.round(clamp(rating, 6.8, 9.2) * 10) / 10;
    lines.push('평점 ' + rating.toFixed(1) + ' · ' + foe + ' 전');
    if (detail) { lines.push(detail); }
    /* ── 실제 성장 ── */
    var ovrFrom = DS.ratingOf(p), subFrom = DS.subStats(p) || {};
    var formFrom = DS.ensureForm(p).v;
    var picks = NAT_SUBS[g] || NAT_SUBS.cm, gains = [], keys = [], j;
    p.subB = p.subB || {};
    for (i = 0; i < picks.length; i++) {
      var key = picks[i][0], nm = picks[i][1];
      var n = 1 + (i === 0 && chance(0.42) ? 1 : 0);
      var before = (typeof subFrom[key] === 'number') ? subFrom[key] : 0;
      p.subB[key] = clamp((p.subB[key] || 0) + n, 0, 14);
      keys.push(key);
      gains.push({ key: key, name: nm, delta: n, from: before });
    }
    p._sub = null; p._subKey = null;
    p.stats = DS.statSheet(p);
    /* 기본기 — 성장 잔량(0.22~0.34)으로 천천히. 잠재 상한에 닿으면 0 */
    var grew = 0;
    for (j = 0; j < keys.length; j++) {
      var core = NAT_CORE[keys[j]] || 't';
      grew += DS.growSoft(p, core, 0.12 + (r(0, 8) / 100));
    }
    var subTo = DS.subStats(p) || {};
    for (i = 0; i < gains.length; i++) {
      var real = (typeof subTo[gains[i].key] === 'number' ? subTo[gains[i].key] : 0) - gains[i].from;
      gains[i].delta = Math.max(0, real);
    }
    gains = gains.filter(function (x) { return x.delta > 0; });
    var ovrTo = DS.ratingOf(p);
    var f = DS.ensureForm(p);
    DS.formShift(p, 14, '국가대표 차출 — 큰 무대를 다녀왔다');
    f.rev = Math.max(f.rev || 0, 1);
    f.st = DS.formStateKey(f);
    p.nat = S.season;
    DS.addExp(p, 1200, mgr(), 'first');
    var rep = {
      season: S.season, round: S.round, m: m, goals: goals, assists: assists, rating: rating,
      foe: foe, lines: lines, gains: gains, ovrFrom: ovrFrom, ovrTo: ovrTo, grew: grew,
      formFrom: formFrom, formTo: f.v, exp: 1200, repPt: 26, fans: 320, pos: p.pos, name: p.name
    };
    p.natRep = rep;
    return rep;
  }
  function natReportHTML(p, rep) {
    var i, chips = '';
    for (i = 0; i < rep.gains.length; i++) {
      chips += '<span class="nat-chip">' + esc(rep.gains[i].name) + ' <b>+' + rep.gains[i].delta + '</b></span>';
    }
    if (!chips) { chips = '<span class="nat-chip dim">잠재 상한 근처 — 다음 차출에서 이어집니다</span>'; }
    var lines = '';
    for (i = 0; i < rep.lines.length; i++) {
      lines += '<div class="nat-line' + (i === 0 ? ' big' : '') + '">· ' + esc(rep.lines[i]) + '</div>';
    }
    var ovrTx = rep.ovrFrom === rep.ovrTo
      ? 'OVR ' + rep.ovrFrom + ' <em>(성장 잔량 +' + (Math.round(rep.grew * 100) / 100 || 0.2) + ')</em>'
      : 'OVR ' + rep.ovrFrom + ' → <b>' + rep.ovrTo + '</b>';
    return '<div class="nat-wrap">' +
      '<div class="nat-hero"><img src="' + STORY_ART.national + '" alt="">' +
      '<div class="story-fade"></div><span class="story-tag">🎖 ' + esc(DS.NAT_TEAM.name) + ' · A매치 평가전</span></div>' +
      '<div class="nat-id"><b>' + esc(p.name) + '</b><span>' + p.pos + ' · ' + ovrTx + '</span></div>' +
      '<div class="card tight nat-act">' + lines + '</div>' +
      '<div class="nat-gain-h">능력치 획득</div>' +
      '<div class="nat-gains">' + chips + '</div>' +
      '<div class="card tight" style="margin-top:6px">' +
      '<div class="rline"><span>선수 폼</span><b style="margin-left:auto">' + rep.formFrom + ' → ' + rep.formTo + ' (+14)</b></div>' +
      '<div class="rline"><span>경험치</span><b style="margin-left:auto">+1,200 EXP</b></div>' +
      '<div class="rline"><span>구단</span><b style="margin-left:auto">명성 +26 · 팬 +320</b></div></div>' +
      '<div class="tiny muted" style="margin:6px 0 0">대표팀에서 돌아온 선수는 세부 능력치가 영구히 오르고(경기 판정 반영), 기본기는 성장 잔량으로 조금씩 자라 OVR이 천천히 오릅니다.</div>' +
      '<button class="btn primary wide" style="margin-top:8px" data-act="closemodal">로비로 돌아가기</button></div>';
  }
  function natReportSheet(p, rep) {
    setSheet('🎖 대표팀 복귀 리포트 — ' + esc(shortName(p.name)), natReportHTML(p, rep), 'nat-sheet');
  }

  /* ── ③ 명예의 전당 '올스타 11' 스페셜 대전 ──────────────────────
     우리 구단 은퇴 레전드(HOF 헌액자)를 주축으로 11명을 세운다. 11명이 안 되면
     가상 역대 올스타 레전드(DS.HOF_LEGENDS)로 빈 포지션을 채운다 — 전부 창작 인물. */
  var HOF_AS_FORM = '4-3-3';
  var hofAsCache = null;
  function hofPool() {
    ensureHof();
    var out = [], seen = {}, i, e;
    for (i = 0; i < S.hof.length; i++) {
      e = S.hof[i];
      if (!e || seen[e.id]) { continue; }
      seen[e.id] = 1;
      out.push(e);
    }
    out.sort(function (a, b) { return (b.ovr || 0) - (a.ovr || 0); });
    return out;
  }
  function hofAsPlan() {
    var f = DS.FORMATIONS[HOF_AS_FORM] || DS.FORMATIONS['4-3-3'], slots = f.slots;
    var pool = hofPool(), used = {}, picks = [], i, j, best, bestFit, fit, legendUse = 0;
    var leg = DS.HOF_LEGENDS.slice();
    var key = S.season + '|' + S.hof.length + '|' + pool.map(function (e) { return e.id + (e.ovr || 0); }).join(',');
    if (hofAsCache && hofAsCache.key === key) { return hofAsCache.plan; }
    for (i = 0; i < slots.length; i++) {
      var want = slots[i].pos, pick = null;
      bestFit = 0; best = -1;
      /* ① 우리 구단 은퇴 레전드 — 자리가 맞는 선수부터 */
      for (j = 0; j < pool.length; j++) {
        if (used['h' + j]) { continue; }
        fit = DS.slotFit(want, pool[j].pos);
        if (fit <= 0) { continue; }
        var score = fit * 10 + (pool[j].ovr || 0) * 0.1;
        if (score > best) { best = score; bestFit = fit; pick = { kind: 'hof', e: pool[j], j: j }; }
      }
      if (!pick) {
        /* ② 빈 포지션은 가상 역대 올스타 레전드로 */
        best = -1;
        for (j = 0; j < leg.length; j++) {
          if (used['l' + j]) { continue; }
          fit = DS.slotFit(want, leg[j].pos);
          if (fit <= 0) { continue; }
          var sc = fit * 10 + leg[j].ovr * 0.1;
          if (sc > best) { best = sc; pick = { kind: 'leg', l: leg[j], j: j }; }
        }
      }
      if (pick) {
        used[(pick.kind === 'hof' ? 'h' : 'l') + pick.j] = 1;
        if (pick.kind === 'leg') { legendUse++; }
        picks.push({ slot: want, x: slots[i].x, y: slots[i].y, role: slots[i].role, pick: pick });
      } else {
        picks.push({ slot: want, x: slots[i].x, y: slots[i].y, role: slots[i].role, pick: null });
      }
    }
    /* 선수 객체로 굽는다 — OVR 은 HOF 기록/가상 레전드 값에 맞춘다 */
    var squad = [], mine = 0;
    for (i = 0; i < picks.length; i++) {
      var q = picks[i], want2 = q.slot, nm, picN, target;
      if (q.pick && q.pick.kind === 'hof') {
        nm = q.pick.e.name; picN = q.pick.e.pic || null; target = Math.max(78, q.pick.e.ovr || 80); mine++;
        q.src = 'hof';
      } else if (q.pick) {
        nm = q.pick.l.name; picN = null; target = q.pick.l.ovr || 85; q.src = 'legend';
        q.desc = q.pick.l.tag;
      } else {
        nm = '올스타 ' + (i + 1); picN = null; target = 82; q.src = 'legend';
      }
      var pl = DS.makePlayer({ pos: want2, rarity: 'legend', name: nm, age: 29 });
      var base = Math.max(30, DS.ratingOf(pl));
      var k = target / base;
      pl.s = clamp(Math.round(pl.s * k), 1, 10);
      pl.t = clamp(Math.round(pl.t * k), 1, 10);
      pl.p = clamp(Math.round(pl.p * k), 1, 10);
      if (picN) { try { if (DS.picAllowed(want2, picN)) { pl.pic = picN; } } catch (e2) { /* 무시 */ } }
      pl.name = nm;
      pl.legacy = (q.src === 'hof');
      pl.role = DS.pickRoleFor ? DS.pickRoleFor(pl) : pl.role;
      pl.stats = DS.statSheet(pl);
      squad.push(pl);
      q.player = pl;
    }
    DS.assignUniquePics(squad);
    /* HOF 출신 얼굴은 헌액 당시 사진을 유지한다 */
    for (i = 0; i < picks.length; i++) {
      if (picks[i].src === 'hof' && picks[i].pick && picks[i].pick.e.pic) { squad[i].pic = picks[i].pick.e.pic; }
    }
    var avg = 0;
    for (i = 0; i < squad.length; i++) { avg += DS.ratingOf(squad[i]); }
    avg = Math.round(avg / Math.max(1, squad.length) * 10) / 10;
    var plan = { picks: picks, squad: squad, strength: Math.round(avg), mine: mine, legendUse: legendUse, formation: HOF_AS_FORM };
    hofAsCache = { key: key, plan: plan };
    return plan;
  }
  function hofAsTeam() {
    var plan = hofAsPlan();
    return {
      id: 'hof11', name: '명예의 전당 올스타 11', short: '올스타 11', strength: plan.strength,
      formation: HOF_AS_FORM, emblem: 'crown', kit: { shirt: '#1f2430', shorts: '#c8a83a', trim: '#ffe08a' }
    };
  }
  function hofAsDoneThisSeason() { var v = ensureV78(); return v.hof.lastSeason === S.season; }
  function hofAsHTML() {
    var plan = hofAsPlan(), v = ensureV78(), i, rows = '';
    for (i = 0; i < plan.picks.length; i++) {
      var q = plan.picks[i], pl = q.player;
      rows += '<div class="ha-row' + (pl.legacy ? ' mine' : '') + '">' +
        '<span class="ha-pos">' + q.slot + '</span>' +
        '<span class="ha-ph"><img src="' + DS.Art.headSrc(pl) + '" alt=""></span>' +
        '<span class="ha-nm">' + esc(pl.name) + (pl.legacy ? '<em class="ha-tag">우리 구단 레전드</em>' : '<em class="ha-tag legend">역대 올스타</em>') + '</span>' +
        '<span class="ha-ov">' + DS.ratingOf(pl) + '</span></div>';
    }
    return '<div class="card tight ha-card">' +
      '<div class="ha-head"><b>⭐ 명예의 전당 올스타 11</b><span>' + plan.mine + '명 우리 레전드 + ' + (11 - plan.mine) + '명 역대 올스타 · 전력 ' + effPowOf({strength: plan.strength}) + '</span></div>' +
      '<div class="ha-rows">' + rows + '</div>' +
      '<div class="tiny muted" style="margin-top:5px">' + (hofAsDoneThisSeason() ? '이번 시즌 도전 완료 — 다시 치를 수 있지만 보상은 30%만 지급됩니다.' : '이번 시즌 첫 도전 — 승리하면 명성·기념 배지·보너스 자금이 지급됩니다.') + '</div>' +
      '<button class="btn primary wide" style="margin-top:6px" data-act="hofmatch">올스타 11과 친선 경기' + (hofAsDoneThisSeason() ? ' (재도전)' : '') + '</button>' +
      (v.hof && v.hof.plays ? '<div class="tiny muted" style="margin-top:3px">통산 ' + v.hof.plays + '경기 · ' + v.hof.wins + '승 · 기념 배지 ' + (v.hof.badge || 0) + '개</div>' : '') +
      '</div>';
  }
  /* 올스타전 정산 — 첫 도전은 명성·배지·큰 자금, 재도전은 30% */
  function v78HofFinish(gf, ga, win, draw) {
    var v = ensureV78(), h = v.hof;
    var first = (h.lastSeason !== S.season);
    var plan = hofAsPlan();
    var money = win ? 12000 : (draw ? 6000 : 3000);
    var rep = win ? 40 : (draw ? 16 : 6), fans = win ? 520 : (draw ? 200 : 80);
    var badge = 0;
    if (!first) { money = Math.round(money * 0.3); rep = 0; fans = Math.round(fans * 0.4); }
    if (first && win) { badge = 1; h.badge = (h.badge || 0) + 1; }
    if (first) { h.lastSeason = S.season; }
    h.plays = (h.plays || 0) + 1;
    if (win) { h.wins = (h.wins || 0) + 1; }
    S.fans += fans;
    if (rep) { repAdd(rep, '명예의 전당 올스타전'); }
    h.last = { season: S.season, round: S.round, gf: gf, ga: ga, won: win, draw: draw, badge: badge, mine: plan.mine, at: Date.now() };
    S.log.push('S' + S.season + ' 명예의 전당 올스타전 — ' + (win ? '승리' : (draw ? '무승부' : '패배')) + ' ' + gf + ':' + ga + (badge ? ' · 기념 배지 획득' : ''));
    if (badge) { toast('⭐ 명예의 전당 올스타 11 격파 — 기념 배지 획득!'); }
    return { win: win, draw: draw, gf: gf, ga: ga, first: first, money: money, rep: rep, fans: fans, badge: badge, mine: plan.mine, oppPower: plan.strength };
  }
  function hofMatchReport(out) {
    var v = ensureV78();
    return '<div class="band">⭐ 명예의 전당 올스타전 <span>올스타 11 · 전력 ' + (out.oppPower || '—') + '</span></div>' +
      '<div class="card tight" style="margin:0 0 8px">' +
      '<div class="rline"><span>결과</span><b style="margin-left:auto">' + (out.win ? '승리' : (out.draw ? '무승부' : '패배')) + ' · ' + out.gf + ' : ' + out.ga + '</b></div>' +
      '<div class="rline"><span>우리 레전드 출전</span><b style="margin-left:auto">' + out.mine + '명</b></div>' +
      (out.first ? '<div class="rline"><span>기념 보상</span><b style="margin-left:auto">' + fmt(out.money) + ' · 명성 +' + out.rep + ' · 팬 +' + out.fans + '</b></div>' :
        '<div class="rline"><span>보상</span><b style="margin-left:auto">' + fmt(out.money) + ' (재도전 30%)</b></div>') +
      (out.badge ? '<div class="rline"><span>기념 배지</span><b style="margin-left:auto">⭐ 명예의 전당 격파 · 배지 ' + v.hof.badge + '개</b></div>' : '') +
      '</div>';
  }

  /* 클럽 > 팀 탭 카드 — 지금 뜨거운 선수와 식은 선수를 한눈에 */
  function formDramaHTML() {
    var list = S.squad.slice(), i, hot = [], cold = [], p, f;
    for (i = 0; i < list.length; i++) {
      p = list[i]; f = DS.ensureForm(p);
      if (f.st === 'hot' || f.st === 'revive' || f.st === 'up') { hot.push(p); }
      else if (f.st === 'slump' || f.st === 'deep') { cold.push(p); }
    }
    hot.sort(function (a, b) { return DS.ensureForm(b).v - DS.ensureForm(a).v; });
    cold.sort(function (a, b) { return DS.ensureForm(a).v - DS.ensureForm(b).v; });
    function row(p2) {
      var f2 = DS.ensureForm(p2), st = DS.formState(f2.st);
      return '<div class="fdw-row"><span class="fm-chip ' + st.k + '">' + st.icon + ' ' + st.name + '</span>' +
        '<b>' + esc(shortName(p2.name)) + '</b><em>' + p2.pos + '</em>' + formBarsHTML(p2) +
        '<span class="fd-v">' + Math.round(f2.v) + '</span></div>';
    }
    var h = '', c = '';
    for (i = 0; i < hot.length && i < 3; i++) { h += row(hot[i]); }
    for (i = 0; i < cold.length && i < 3; i++) { c += row(cold[i]); }
    if (!h) { h = '<div class="tiny muted">아직 절정·상승 선수가 없습니다. 경기를 치르면 폼이 살아납니다.</div>'; }
    if (!c) { c = '<div class="tiny muted">슬럼프 선수가 없습니다 — 라커룸이 차분합니다.</div>'; }
    return '<div class="card fdw-card"><div class="card-head"><span class="dot"></span><b>선수 기복 · 폼 드라마</b>' +
      '<span class="meta">최근 5경기</span></div>' +
      '<div class="fd-grid"><div class="fd-col hot"><div class="fd-h">🔥 뜨거운 선수</div>' + h + '</div>' +
      '<div class="fd-col cold"><div class="fd-h">🧊 식은 선수</div>' + c + '</div></div>' +
      '<div class="tiny muted" style="margin-top:4px">폼은 슛 감각·패스 정확도·압박 집중력에 ±4~8%로 걸립니다. 슬럼프는 4라운드마다 찾아오는 라커룸 이벤트에서 감독 격려·특훈으로 되살릴 수 있습니다.</div></div>';
  }

  /* ── ③ 보드진 시즌 목표 ──────────────────────────────── */
  /* v89 — 경제 미세 조정: 시즌 순흑자 36,068 → 2.5만 원대.
     보드 목표 보상 합계 7,000 → 4,800(-2,200), U-18 순위 보상 4,000 → 2,200(-1,800),
     시즌 상금(1부 4위 기준 13,900 → 7,900)으로 합계 -1만 원 안쪽만 덜어 낸다.
     목표·달성 구조·팬 보상은 그대로 — 금액만 내려 '한 시즌에 3만 원이 쌓이는' 체감을 없앤다. */
  function boardPool(div, power) {
    var rankT = div === 1 ? (power >= 80 ? 4 : (power >= 72 ? 8 : 14)) : (power >= 70 ? 1 : (power >= 64 ? 3 : 8));
    var out = [{ k: 'rank', target: rankT, label: divName(div) + ' ' + rankT + '위 이내', reward: { money: 2600, fans: 120 } }];
    if (div === 2) {
      out.push(power >= 66
        ? { k: 'cup', target: 3, label: 'FA컵 8강 진출', reward: { money: 1700, fans: 90 } }
        : { k: 'goals', target: 48, label: '리그 48골 이상', reward: { money: 1500, fans: 70 } });
    } else {
      out.push(power >= 78
        ? { k: 'cup', target: 3, label: 'FA컵 8강 진출', reward: { money: 2200, fans: 100 } }
        : { k: 'goals', target: 62, label: '리그 62골 이상', reward: { money: 2200, fans: 100 } });
    }
    return out;
  }
  function boardValue(g) {
    if (g.k === 'rank') { return ourRank(); }
    if (g.k === 'pts') { return tableRow('me') ? tableRow('me').pts : 0; }
    if (g.k === 'goals') { return tableRow('me') ? tableRow('me').gf : 0; }
    if (g.k === 'fans') { return S.fans; }
    if (g.k === 'cup') { return (S.cup && S.cup.best) || 0; }
    return 0;
  }
  function boardPct(g) {
    var v = boardValue(g);
    if (g.k === 'rank') {
      /* v44 (B6) — 0라운드에는 순위가 아직 없다. 54%처럼 확정된 것처럼 보이지 않게 0%로 둔다 */
      if (!leagueStarted()) { return 0; }
      return clamp((21 - v) / Math.max(1, 21 - g.target), 0, 1);
    }
    return clamp(v / Math.max(1, g.target), 0, 1);
  }
  function boardDone(g) {
    var v = boardValue(g);
    if (g.k === 'rank') { return leagueStarted() && v <= g.target; }
    return v >= g.target;
  }
  function boardValueLabel(g) {
    var v = boardValue(g);
    if (g.k === 'rank') { return leagueStarted() ? v + '위' : '—'; }
    if (g.k === 'goals') { return v + '골'; }
    if (g.k === 'cup') { return CUP_TIERS[Math.min(5, v)]; }
    if (g.k === 'fans') { return fmt(v) + '명'; }
    return String(v);
  }
  /* v44 — 이번 시즌 리그 경기를 한 번이라도 치렀는가 */
  function leagueStarted() {
    var me = tableRow('me');
    return !!(me && me.p > 0);
  }
  function boardTargetLabel(g) {
    if (g.k === 'rank') { return g.target + '위 이내'; }
    if (g.k === 'goals') { return g.target + '골'; }
    if (g.k === 'cup') { return CUP_TIERS[Math.min(5, g.target)]; }
    if (g.k === 'fans') { return fmt(g.target) + '명'; }
    return String(g.target);
  }
  function boardHTML() {
    var list = S.boardGoals || [], i, rows = '';
    for (i = 0; i < list.length; i++) {
      var g = list[i], done = boardDone(g), pct = Math.round(boardPct(g) * 100);
      rows += '<div class="bg-row' + (done ? ' done' : '') + '">' +
        '<div class="bg-top"><b>' + esc(g.label) + '</b>' +
        (done ? '<span class="chip lime">달성</span>' : (g.k === 'rank' && !leagueStarted() ? '<span class="tiny muted">시즌 시작 전</span>' : '<span class="tiny muted">' + pct + '%</span>')) + '</div>' +
        '<div class="bar"><i style="width:' + pct + '%"></i></div>' +
        '<div class="tiny muted">현재 ' + esc(boardValueLabel(g)) + ' · 보상 ' + fmt(g.reward.money) + ' + 팬 ' + g.reward.fans + '</div></div>';
    }
    return '<div class="card"><div class="card-head"><span class="dot"></span><b>보드진 시즌 목표</b>' +
      '<span class="meta">S' + S.season + ' · ' + list.length + '개</span></div>' + rows +
      '<div class="tiny muted" style="margin-top:3px">시즌 말 달성하면 새 시즌 시작 때 자금·팬이 지급됩니다.</div></div>';
  }

  /* ── ③ 라커룸 돌발 이벤트 ───────────────────────────────
     v112 — 상황 설명·선택지 이름만 코믹 톤으로(효과 수치 note 는 그대로). */
  var EVENT_POOL = [
    { k: 'fanmeet', ic: '📣', name: '팬 사인회 요청', desc: '주말 팬 사인회 요청이 들어왔습니다. 펜을 들면 팬이 늘고, 다리는 무거워집니다. 둘 다는 안 됩니다.',
      opts: [{ name: '선수 3명 파견(웃는 얼굴 필수)', fx: { fans: 220, cond: -6 }, note: '팬 +220 · 체력 -6' },
        { name: '훈련에 집중(사인은 다음에)', fx: { morale: 2, exp: 260 }, note: '전원 폼 +2 · 훈련 EXP' }] },
    { k: 'clash', ic: '🔥', name: '라커룸 언쟁', desc: '주전과 신인 사이에 말다툼이 붙었습니다. 중재는 감독 몫이지만, 이겨도 상금은 없습니다.',
      opts: [{ name: '감독이 직접 중재(회의실 30분)', fx: { morale: 5, cond: -3 }, note: '전원 폼 +5 · 체력 -3' },
        { name: '알아서 풀게 두기(시간이 약)', fx: { morale: -5, exp: 180 }, note: '전원 폼 -5 · 훈련 EXP' }] },
    { k: 'sponsor', ic: '🤝', name: '지역 업체 제안', desc: '동네 식당이 후원을 제안했습니다. 광고판을 내주면 후원금이 들어옵니다. 광고판에는 “치킨 반값”이라고 적혀 있습니다.',
      opts: [{ name: '후원 수락(광고판은 치킨)', fx: { money: 2400, fans: 40 }, note: '+2,400 · 팬 +40' },
        { name: '정중히 거절(팬 감성 지킴)', fx: { morale: 3 }, note: '전원 폼 +3 (팬 감성)' }] },
    { k: 'clinic', ic: '🧒', name: '유소년 클리닉', desc: '지역 초등학교가 방문 클리닉을 요청했습니다. 아이들 서른 명의 첫 터치를 책임지는 날입니다.',
      opts: [{ name: '클리닉 진행(첫 터치 책임)', fx: { fans: 150, exp: 300 }, note: '팬 +150 · 훈련 EXP' },
        { name: '훈련 우선(아이들은 다음에)', fx: { cond: 4, morale: -2 }, note: '체력 +4 · 전원 폼 -2' }] },
    { k: 'recovery', ic: '🛌', name: '회복 세션 특별 허가', desc: '의무팀이 하루 회복 세션을 추가로 잡을 수 있다고 합니다. 대신 그 하루에 전술 훈련은 사라집니다.',
      opts: [{ name: '회복 세션 승인(다리부터)', fx: { cond: 10 }, note: '체력 +10' },
        { name: '전술 훈련으로 전환(머리부터)', fx: { exp: 320, cond: -4 }, note: '전원 훈련 EXP · 체력 -4' }] },
    { k: 'media', ic: '📺', name: '방송 인터뷰', desc: '지역 방송이 다큐멘터리를 찍겠다고 합니다. 카메라가 훈련 시간을 먹고, 선수들은 그 사이 웃는 연습을 합니다.',
      opts: [{ name: '촬영 수락(카메라 앞 미소)', fx: { fans: 280, morale: -3 }, note: '팬 +280 · 전원 폼 -3' },
        { name: '거절하고 훈련(카메라 없음)', fx: { morale: 4, exp: 160 }, note: '전원 폼 +4 · 훈련 EXP' }] },
    { k: 'fine', ic: '💸', name: '규율 위반 벌금', desc: '선수 한 명이 통금을 어겼습니다. 벌금을 받으면 라커룸이 조용해지고, 팀 벌칙을 주면 다 같이 힘들어집니다.',
      opts: [{ name: '벌금 부과(조용한 라커룸)', fx: { money: 1200, morale: -4 }, note: '+1,200 · 전원 폼 -4' },
        { name: '팀 훈련 벌칙(다 같이 고생)', fx: { morale: 2, cond: -8, exp: 220 }, note: '전원 폼 +2 · 체력 -8 · 훈련 EXP' }] },
    { k: 'camp', ic: '⛺', name: '1박 합숙 훈련', desc: '주말 1박 합숙으로 조직력을 끌어올립니다. 불편한 침대, 부족한 잠, 그리고 확실히 늘어나는 조직력.',
      opts: [{ name: '합숙 강행(침대는 불편)', fx: { exp: 420, cond: -10, morale: 3 }, note: '훈련 EXP · 체력 -10 · 전원 폼 +3' },
        { name: '휴식 우선(조직력은 다음에)', fx: { cond: 8, morale: 1 }, note: '체력 +8 · 전원 폼 +1' }] },
    { k: 'refund', ic: '🏟️', name: '관중석 보수 공사', desc: '시의회가 관중석 보수 비용을 일부 대겠다고 합니다. 나머지는 구단 부담입니다 — 정치와 축구가 늘 그렇습니다.',
      opts: [{ name: '공사 착수(팬이 앉을 자리)', fx: { money: -1500, fans: 320 }, note: '-1,500 · 팬 +320' },
        { name: '다음 시즌으로(자재 재판매)', fx: { money: 600 }, note: '+600 (자재 재판매)' }] },
    /* v78 ① — 슬럼프 극복 드라마: 감독 격려·특훈으로 선수를 되살린다 */
    { k: 'slump', ic: '💬', name: '슬럼프 선수와의 대화', desc: '폼이 떨어진 선수가 훈련장에 혼자 남아 공을 굴리고 있습니다. 다가가는 방식에 따라 다음 주가 달라집니다.',
      opts: [{ name: '감독이 직접 격려(어깨 한 번)', fx: { form: 16, morale: 2 }, note: '가장 폼이 낮은 선수 +16 · 전원 폼 +2' },
        { name: '특훈으로 감각 찾기(땀으로)', fx: { form: 9, cond: -4, exp: 180 }, note: '폼 +9 · 체력 -4 · 훈련 EXP' },
        { name: '스스로 이겨내게 둔다(기다림)', fx: { form: -4, morale: -1 }, note: '폼 -4 · 전원 폼 -1' }] },
    { k: 'revival', ic: '⚡', name: '부활한 선수의 한마디', desc: '슬럼프를 이겨낸 선수가 라커룸 앞에 섰습니다. 3분짜리 말이지만, 오래 남을 3분입니다.',
      opts: [{ name: '인터뷰로 팬에게 알린다(카메라 앞에서)', fx: { fans: 260, form: 6 }, note: '팬 +260 · 폼 +6' },
        { name: '말없이 훈련장으로 돌아간다(말보다 땀)', fx: { exp: 240, form: 3 }, note: '본격 훈련 EXP · 폼 +3' }] }
  ];
  function eventDef(k) {
    for (var i = 0; i < EVENT_POOL.length; i++) { if (EVENT_POOL[i].k === k) { return EVENT_POOL[i]; } }
    return null;
  }
  function ensureEvents() {
    if (!S.events || typeof S.events !== 'object') { S.events = { lastRound: -1, pending: null, log: [], auto: -1 }; }
    if (!Array.isArray(S.events.log)) { S.events.log = []; }
    if (typeof S.events.lastRound !== 'number') { S.events.lastRound = -1; }
    if (typeof S.events.auto !== 'number') { S.events.auto = -1; }
    return S.events;
  }
  function maybeLockerEvent() {
    var ev = ensureEvents();
    if (S.seasonOver || ev.pending) { return false; }
    if (S.round % 4 !== 0 || S.round <= 0) { return false; }
    if (ev.lastRound === S.round) { return false; }
    if (!chance(0.85)) { return false; }
    var def = EVENT_POOL[Math.floor(Math.random() * EVENT_POOL.length)];
    /* v78 — 슬럼프·부활 선수가 있으면 그 사연이 먼저 찾아온다 */
    var i, f, hasSlump = false, hasRev = false;
    for (i = 0; i < S.squad.length; i++) {
      f = DS.ensureForm(S.squad[i]);
      if (f.st === 'slump' || f.st === 'deep') { hasSlump = true; }
      if (f.st === 'revive') { hasRev = true; }
    }
    if (hasSlump && chance(0.55)) { def = eventDef('slump'); }
    else if (hasRev && chance(0.45)) { def = eventDef('revival'); }
    ev.lastRound = S.round;
    ev.pending = def.k;
    S.log.push('라커룸 이벤트 — ' + def.name);
    return true;
  }
  /* v78 — 폼 이벤트의 대상은 '지금 가장 폼이 낮은 1군' 한 명이다 */
  function lowestFormPlayer() {
    var i, p = null, f, v = 101;
    for (i = 0; i < S.squad.length; i++) {
      f = DS.ensureForm(S.squad[i]);
      if (f.v < v) { v = f.v; p = S.squad[i]; }
    }
    return p;
  }
  function applyEventFx(fx) {
    var i;
    if (fx.form) {
      var tgt = lowestFormPlayer();
      if (tgt) {
        var f0 = DS.ensureForm(tgt);
        DS.formShift(tgt, fx.form, fx.form > 0 ? '감독의 격려로 감각을 되찾았다' : '스스로 이겨내지 못했다');
        f0.st = DS.formStateKey(f0);
        toast(tgt.name + ' 폼 ' + (fx.form > 0 ? '+' : '') + fx.form + ' (' + f0.v + ')');
      }
    }
    if (fx.money) { S.money = Math.max(0, S.money + fx.money); }
    if (fx.fans) { S.fans = Math.max(120, S.fans + fx.fans); }
    /* v106 — 팀 사기 삭제: 사기 ±N 은 1군 전원의 '폼'(단기 집중력·감각) ±N 으로 전환한다 */
    if (fx.morale) { teamForm(fx.morale, fx.morale > 0 ? '라커룸 분위기 상승' : '라커룸 분위기 가라앉음'); }
    if (fx.cond) { teamCond(fx.cond); }
    if (fx.exp) {
      for (i = 0; i < S.squad.length; i++) { DS.addExp(S.squad[i], fx.exp, mgr(), 'first'); }
    }
  }
  function eventHTML() {
    var ev = ensureEvents(), def = ev.pending ? eventDef(ev.pending) : null;
    if (!def) { return ''; }
    return '<div class="card event-card"><div class="card-head"><span class="dot"></span><b>' + def.ic + ' ' + esc(def.name) + '</b>' +
      '<span class="meta">LOCKER ROOM</span></div>' +
      '<div class="tiny muted">' + esc(def.desc) + '</div>' +
      '<button class="btn primary wide" style="margin-top:6px" data-act="eventopen">이벤트 확인 · 선택</button></div>';
  }
  function openLockerEvent() {
    var ev = ensureEvents(), def = ev.pending ? eventDef(ev.pending) : null, i, opts = '';
    if (!def) { return; }
    for (i = 0; i < def.opts.length; i++) {
      opts += '<button class="ev-opt" data-act="eventpick" data-i="' + i + '"><b>' + esc(def.opts[i].name) + '</b><em>' + esc(def.opts[i].note) + '</em></button>';
    }
    setSheet(def.ic + ' ' + def.name,
      '<div class="ev-desc">' + esc(def.desc) + '</div><div class="ev-opts">' + opts + '</div>' +
      '<div class="tiny muted">선택 하나가 바로 적용됩니다 · 4라운드마다 한 번씩 찾아옵니다</div>', 'ev-sheet', 1);
  }
  function pickEventOption(i) {
    var ev = ensureEvents(), def = ev.pending ? eventDef(ev.pending) : null;
    if (!def || !def.opts[i]) { return; }
    var opt = def.opts[i];
    applyEventFx(opt.fx);
    ev.log.unshift({ round: S.round, key: def.k, name: def.name, pick: opt.name, note: opt.note });
    if (ev.log.length > 10) { ev.log.pop(); }
    ev.pending = null;
    S.log.push('이벤트 선택 — ' + def.name + ' · ' + opt.name);
    save();
    closeModal();
    renderAll();
    toast(def.name + ' · ' + opt.name + ' → ' + opt.note);
  }

  /* ── ④ S매치 테마 챌린지 · 전적 배지 ──────────────────── */
  var SM_THEMES = [
    { id: 'sm_rookie', name: '루키 올스타', short: '루키', strength: 60, formation: '4-4-2', emblem: 'star',
      kit: { shirt: '#7aa832', shorts: '#1b2a20', trim: '#e6ffb8' }, tag: '쉬움', diff: '쉬움',
      desc: '2부 신인 선발 — 몸싸움은 약하지만 발이 빠릅니다', /* */ },
    { id: 'sm_iron', name: '강철 수비단', short: '강철', strength: 69, formation: '5-3-2', emblem: 'claw',
      kit: { shirt: '#34427e', shorts: '#1a1f30', trim: '#c8d0ff' }, tag: '보통', diff: '보통',
      desc: '5백 로우블록 — 한 골이 곧 승리입니다' },
    { id: 'sm_flame', name: '화염 공격진', short: '화염', strength: 77, formation: '4-3-3', emblem: 'flame',
      kit: { shirt: '#c8432f', shorts: '#241414', trim: '#ffcf9e' }, tag: '어려움', diff: '어려움',
      desc: '1부 중위권 공격진 — 슛이 쏟아집니다' },
    { id: 'sm_legend', name: '레전드 드림팀', short: '레전드', strength: 88, formation: '4-2-3-1', emblem: 'crown',
      kit: { shirt: '#1f2430', shorts: '#c8a83a', trim: '#ffe08a' }, tag: '최상', diff: '최상',
      desc: '1부 최강급 — 전력 차를 실력으로 메워야 합니다' }
  ];
  var SM_BADGES = [
    { k: 'first', name: '첫 승', desc: 'S매치 첫 승리', icon: '⭐' },
    { k: 'streak3', name: '3연승', desc: 'S매치 3연승', icon: '🔥' },
    { k: 'streak5', name: '5연승', desc: 'S매치 5연승', icon: '⚡' },
    { k: 'win10', name: '통산 10승', desc: 'S매치 통산 10승', icon: '🏅' },
    { k: 'clean', name: '무실점 승', desc: 'S매치 무실점 승리', icon: '🛡' },
    { k: 'theme', name: '테마 정복', desc: '테마 챌린지 4팀 모두 격파', icon: '🗺' },
    { k: 'weekly', name: '주간 챌린지', desc: '주간 챌린지 클리어', icon: '📅' }
  ];
  function defaultSMatch() {
    return { w: 0, d: 0, l: 0, games: 0, streak: 0, best: 0, badges: {}, week: '', weekCleared: false, themeWins: {}, history: [] };
  }
  function smWeekKey() { return Math.floor((Date.now() + 9 * 3600 * 1000) / (7 * 86400 * 1000)); }
  function ensureSMatch() {
    if (!S.sMatch || typeof S.sMatch !== 'object') { S.sMatch = defaultSMatch(); }
    var m = S.sMatch, nums = ['w', 'd', 'l', 'games', 'streak', 'best'], i;
    for (i = 0; i < nums.length; i++) { if (typeof m[nums[i]] !== 'number') { m[nums[i]] = 0; } }
    if (!m.badges || typeof m.badges !== 'object') { m.badges = {}; }
    if (!m.themeWins || typeof m.themeWins !== 'object') { m.themeWins = {}; }
    if (!Array.isArray(m.history)) { m.history = []; }
    var wk = String(smWeekKey());
    if (m.week !== wk) { m.week = wk; m.weekCleared = false; }
    return m;
  }
  function smWeeklyTheme() { return SM_THEMES[smWeekKey() % SM_THEMES.length]; }
  function smatchRecord(win, draw, gf, ga, meta) {
    var m = ensureSMatch(), out = { record: '', streak: 0, badges: [], weekly: false, bonus: 0 };
    m.games++;
    if (win) { m.w++; } else if (draw) { m.d++; } else { m.l++; }
    m.streak = win ? m.streak + 1 : 0;
    if (m.streak > m.best) { m.best = m.streak; }
    if (meta && meta.themeId && win) { m.themeWins[meta.themeId] = 1; }
    if (meta && meta.weekly && win && !m.weekCleared) {
      m.weekCleared = true;
      out.weekly = true;
      S.fans += 80;
    }
    function give(k) {
      if (m.badges[k]) { return; }
      m.badges[k] = 1;
      for (var q = 0; q < SM_BADGES.length; q++) { if (SM_BADGES[q].k === k) { out.badges.push(SM_BADGES[q].name); } }
    }
    if (win) { give('first'); }
    if (m.streak >= 3) { give('streak3'); }
    if (m.streak >= 5) { give('streak5'); }
    if (m.w >= 10) { give('win10'); }
    if (win && ga === 0) { give('clean'); }
    var allTheme = true, i;
    for (i = 0; i < SM_THEMES.length; i++) { if (!m.themeWins[SM_THEMES[i].id]) { allTheme = false; } }
    if (allTheme) { give('theme'); }
    if (m.weekCleared) { give('weekly'); }
    m.history.unshift({
      season: S.season, round: S.round, opp: meta && meta.oppShort ? meta.oppShort : 'S매치',
      res: win ? 'W' : (draw ? 'D' : 'L'), gf: gf, ga: ga, weekly: !!(meta && meta.weekly)
    });
    if (m.history.length > 10) { m.history.pop(); }
    out.record = m.w + '승 ' + m.d + '무 ' + m.l + '패';
    out.streak = m.streak;
    out.best = m.best;
    return out;
  }
  function smatchGroupHead(key, title, en, sub) {
    return '<div class="sm-group ' + key + '"><span class="smg-line"></span>' +
      '<b>' + esc(title) + '</b><em>' + esc(en) + '</em><span class="smg-sub">' + esc(sub) + '</span></div>';
  }
  function smatchStatsHTML() {
    return smatchStatsCardHTML() +
      smatchGroupHead('theme', '테마 챌린지', '테마별 4팀', '4팀 · 이번 주 챌린지 포함') +
      themeCardsHTML();
  }
  /* v80 — 통산 전적 카드만 따로 (S매치 탭 2열 배치용) */
  function smatchStatsCardHTML() {
    var m = ensureSMatch(), i, got = 0, badges = '', wk = smWeeklyTheme();
    for (i = 0; i < SM_BADGES.length; i++) {
      var b = SM_BADGES[i], on = !!m.badges[b.k];
      if (on) { got++; }
      badges += '<span class="bdg' + (on ? ' on' : '') + '" title="' + esc(b.desc) + '">' + b.icon + ' ' + b.name + '</span>';
    }
    return '<div class="card smv"><div class="card-head"><span class="dot"></span><b>S매치 통산 전적</b>' +
      '<span class="meta">' + m.games + '경기 · 배지 ' + got + '/' + SM_BADGES.length + '</span></div>' +
      '<div class="kpis" style="margin-bottom:6px">' +
      '<div class="kpi"><b class="lime">' + m.w + '</b><span>승</span></div>' +
      '<div class="kpi"><b>' + m.d + '</b><span>무</span></div>' +
      '<div class="kpi"><b class="coral">' + m.l + '</b><span>패</span></div>' +
      '<div class="kpi"><b>' + m.streak + '</b><span>연승</span></div>' +
      '<div class="kpi"><b>' + m.best + '</b><span>최고 연승</span></div>' +
      '<div class="kpi"><b>' + got + '</b><span>배지</span></div>' +
      '</div>' +
      '<div class="bdg-wrap">' + badges + '</div>' +
      '<div class="tiny muted" style="margin-top:4px">이번 주 챌린지 · <b>' + esc(wk.name) + '</b> (전력 ' + effPowOf(wk) + ')' +
      (m.weekCleared ? ' <span class="chip lime">클리어</span>' : ' <span class="chip sky">도전 가능</span>') + '</div></div>';
  }
  function themeCardsHTML() {
    var i, out = '', wk = smWeeklyTheme();
    var m = ensureSMatch();
    for (i = 0; i < SM_THEMES.length; i++) {
      var th = SM_THEMES[i], weekly = th.id === wk.id, cleared = !!m.themeWins[th.id];
      out += '<div class="card theme-card' + (weekly ? ' weekly' : '') + '">' +
        '<div class="card-head"><b>' + esc(th.name) + '</b><span class="meta">' + esc(th.diff) + '</span></div>' +
        '<div class="vs">' +
        '<div class="vs-team"><canvas data-emblem="' + S.club.emblem + '" data-kit="' + S.club.kit.shirt + '|' + S.club.kit.trim + '" width="30" height="36"></canvas><span class="nm">' + esc(cupMyShort()) + '</span></div>' +
        '<div class="vs-mid"><b>VS</b><span>전력 ' + effPowOf(th) + '</span></div>' +
        '<div class="vs-team"><canvas data-emblem="' + th.emblem + '" data-kit="' + th.kit.shirt + '|' + th.kit.trim + '" width="30" height="36"></canvas><span class="nm">' + esc(th.short) + '</span></div>' +
        '</div>' +
        '<div class="tiny muted" style="margin-bottom:5px">' + esc(th.desc) + '</div>' +
        (weekly ? '<div class="th-week">📅 이번 주 챌린지 · 첫 클리어 +1,500 + 팬 80</div>' : '') +
        (cleared ? '<div class="th-clr">✔ 격파 완료</div>' : '') +
        '<button class="btn ' + (weekly ? 'primary' : '') + ' wide" data-act="smatchchal" data-k="' + th.id + '" ' +
        (S.smatchTickets <= 0 ? 'disabled' : '') + '>도전 · 이용권 1장 (보유 ' + S.smatchTickets + ')</button></div>';
    }
    return out;
  }

  /* 시즌 부가 상태 일괄 보정(FA컵·시즌 기록·명예의 전당·보드진 목표·S매치·이벤트) */
  function ensureSeasonExtras() {
    if (!S) { return; }
    var c = ensureCupFields(S);
    if (!c.init || c.season !== S.season) { cupInit(); }
    ensureStats();
    ensureHof();
    if (!Array.isArray(S.boardGoals) || S.boardSeason !== S.season || !S.boardGoals.length) {
      S.boardGoals = boardPool(S.division, teamPower());
      S.boardSeason = S.season;
    }
    ensureSMatch();
    ensureEvents();
    /* v42 — 클럽 서브탭으로 유소년 카드가 접혀도 아카데미 3명은 항상 채워져 있게 한다 */
    ensureYouth();
    /* v42 — 시즌이 바뀌면 대륙 챔피언스 편성을 맞추고 v42 필드를 한 번 더 정리한다 */
    ensureV42(S);
    /* v78 — 폼·서사·올스타 상태(옛 세이브·새 시즌 모두) */
    ensureV78();
    ensureV80();          /* v80 — 스태프·고별전 상태 */
    ensureFormsAll();
    var vc = S.v42.cont;
    if (!vc.init || vc.season !== S.season) {
      if (vc.season !== S.season) { contInit(); }
    }
  }

  /* ═════════ v74 — 로비 '전술 상성' 한 줄: 배지 + 어디에 강하고 어떻게 쓸지 ═════════
     호진님: "포메이션마다 다른 포메이션 어디에 강하고 그 포메를 어떻게 쓰느냐에 따라서
     경기가 달라지는 걸 보고 싶어" — 경기 전에 한눈에 보이게. */
  function muHeroHTML(prepH) {
    if (!prepH || !prepH.formation || !DS.matchupOf) { return ''; }
    var mu = DS.matchupOf(S.formation, prepH.formation);
    var tp = DS.matchupTips(S.formation, prepH.formation);
    var lb = mu.label;
    return '<div class="lb-mu ' + lb.cls + '" data-act="mudex" role="button">' +
      '<b>' + lb.icon + '</b><span>' + esc(tp.short) + '</span></div>';
  }
  /* 상성 도감 — 내 포메이션이 14개 포메이션 가족을 상대로 어디에 강한지 */
  function muDexSheet() {
    var keys = DS.ALL_FORMATION_KEYS, html = '', i, k, f, mu, tp;
    html += '<div class="mu-dex-top"><b>' + esc(S.formation) + '</b><span>' +
      esc((DS.FORMATIONS[S.formation] || {}).tag || '') + ' · ' + esc(DS.formationLineup(S.formation)) + '</span></div>' +
      '<div class="mu-dex-lead">상대 포메이션별 유불리입니다. <b>⚡ 우위</b>면 그 포메이션으로 나가고, ' +
      '<b>⚠ 열세</b>면 지시(라인·압박·루트)를 바꿔 상대 약점을 찌르세요.</div>';
    for (i = 0; i < keys.length; i++) {
      k = keys[i];
      if (k === DS.familyOf(S.formation)) { continue; }
      f = DS.FORMATIONS[k] || {};
      mu = DS.matchupOf(S.formation, k);
      tp = DS.matchupTips(S.formation, k);
      html += '<div class="mu-dex-row ' + mu.label.cls + '">' +
        '<div class="mu-dex-f"><b>' + esc(k) + '</b><span>' + esc(f.tag || '') + '</span></div>' +
        '<div class="mu-dex-b">' + mu.label.icon + '</div>' +
        '<div class="mu-dex-t">' + esc(tp.short) + '<em>' + esc(tp.short2) + '</em></div>' +
        '</div>';
    }
    html += '<div class="mu-dex-note">상성 1점 ≈ OVR 5점. 단, 지시가 포메이션 문법과 맞아야 보정이 온전히 붙습니다 ' +
      '(궁합 100% = 상성 100%, 25% 미만이면 상성 보너스 0).</div>';
    setSheet('포메이션 상성 도감', html, 'mu-sheet');
  }

  /* v85 — 전술 카드 덱 카드. 공식전 홈에 섞여 있던 것을 '마이팀(전술·라인업 총괄)' 탭으로 옮겼다. */
  function deckCardHTML() {
    var dcs = deckCards();
    /* v25c (L8) — 덱을 1~2장만 편성하면 실제 손패도 그만큼만 뽑힌다. 안내문을 실제와 맞춘다. */
    var handNow = Math.min(3, dcs.length);
    return '<div class="sq-card sq-deck"><div class="card-head"><b>전술 카드 덱</b><span class="meta">' + dcs.length + '장 편성 · 경기 중 손패 ' + handNow + '장</span></div>' +
      '<div class="deckgrid">' + dcs.map(function (d) {
        return '<div class="deckcard" style="--cc:' + d.color + '">' +
          DS.tacticArtHTML(d.key, 'dc-art') +
          '<div class="tg">' + d.tag + '</div>' +
          '<div class="nm">' + d.name + '</div>' +
          '<div class="mt">코스트 <em>' + d.cost + '</em></div></div>';
      }).join('') + '</div>' +
      '<button class="btn ghost sm wide" style="margin-top:5px" data-act="deck">덱 편성 · 6장 선택</button></div>';
  }

  /* v85 — 챌린지 매치 카드. 공식전 홈에 있던 것을 'S매치(스페셜·대전 중심)' 탭으로 옮겼다. */
  function challengeCardHTML() {
    var left = S.challengeLeft;
    return '<div class="card tight span2 ch-card"><div class="row between" style="gap:8px">' +
      '<div style="min-width:0"><div class="b" style="font-size:11.5px">⚡ 챌린지 매치</div>' +
      '<div class="tiny muted">최강 구단과 붙어 보상 <b>2배</b> · 이번 시즌 ' + left + '회 남음 · 리그 일정에는 영향 없음</div></div>' +
      '<button class="btn sm primary" data-act="challenge" ' + (left <= 0 ? 'disabled' : '') + '>도전</button></div></div>';
  }

  /* v94b — 로비 첫 화면의 체력 회복 한 줄
     호진님: "체력 회복 메인에 띄어 달라했는데" — v96c부터 킥오프 버튼 **옆 반**에서
     현재 체력 · 무료 회복 횟수 · 드링크 값을 한눈에 보여 주고, 누르면 바로 회복한다.
     동작은 클럽 > 구단의 [팀 휴식]·[체력 드링크]와 같은 restTeam()/conddrink 를 쓴다. */
  /* ═════════ v98 ⑩ · ⑪ — 보상형 광고(하루 3회) ═════════
     호진님: "하루３번 광고보고 돈 수급하게" · "체력도 보상형 광고"
     · 금화 지원금 1,500 · 팀 체력 +20, 각각 하루 3회(iap.js 가 로컬 날짜로 센다).
     · 유저가 직접 누를 때만 열린다 — 자동 전면 광고(AD_ON)와는 별개다. */
  function adRewardLeft(kind) {
    try { return (DS.IAP && DS.IAP.rewardLeft) ? DS.IAP.rewardLeft(kind) : 0; } catch (e) { return 0; }
  }
  function adRewardMax(kind) {
    try { return (DS.IAP && DS.IAP.rewardDefs) ? DS.IAP.rewardDefs()[kind].perDay : 3; } catch (e) { return 3; }
  }
  function applyAdReward(kind, amount) {
    var out = { ok: true, kind: kind };
    if (kind === 'gold') {
      S.money = moneyAdd(amount);
      out.money = S.money;
    } else if (kind === 'cond') {
      /* v106 — 팀 평균이 아니라 1군 전원의 개인 체력이 오른다(지친 선수는 +5 더) */
      var before = S.condition;
      var gain = teamCond(amount, { tiredBonus: DS.V106.drinkTiredBonus, tiredBelow: 40 });
      out.condition = gain; out.gain = gain - before;
    }
    save();
    try { renderAll(); } catch (e2) { /* 경기 중이면 화면이 없다 */ }
    return out;
  }
  function startAdReward(kind) {
    if (!DS.IAP || !DS.IAP.rewardShow) { toast('광고를 불러올 수 없습니다.'); return false; }
    var r = DS.IAP.rewardShow(kind, function (res) {
      if (res && res.ok) { renderAll(); }
    });
    if (r && r.error === 'limit') { return false; }
    return true;
  }
  function adSheet() {
    var g = adRewardLeft('gold'), c = adRewardLeft('cond');
    setSheet('광고 보고 지원금 · 하루 3회',
      '<div class="tiny muted" style="margin-bottom:8px">원할 때 직접 누르는 보상형 광고입니다. 하루 3회까지, 자정(0시)에 다시 충전됩니다. 테스트 기간에는 5초 테스트 광고가 뜨고, 5초를 다 보면 보상이 들어옵니다.</div>' +
      '<div class="card tight" style="margin:0 0 8px">' +
      '<div class="rline"><span>💰 금화 지원금</span><b style="margin-left:auto">1,500</b><em class="tiny muted" style="margin-left:6px">오늘 ' + (3 - g) + '/3 사용</em></div>' +
      '<div class="rline"><span>💚 팀 체력 회복</span><b style="margin-left:auto">+' + DS.V106.drinkGain + '</b><em class="tiny muted" style="margin-left:6px">오늘 ' + (3 - c) + '/3 사용</em></div></div>' +
      '<button class="btn primary wide" data-act="adgold"' + (g > 0 ? '' : ' disabled') + '>📺 광고 보고 지원금 · 1,500 (' + g + '/3)</button>' +
      '<button class="btn dark wide" style="margin-top:5px" data-act="adcond"' + (c > 0 ? '' : ' disabled') + '>📺 광고 보고 체력 +' + DS.V106.drinkGain + ' (' + c + '/3)</button>' +
      (g > 0 || c > 0 ? '' : '<div class="tiny muted" style="margin-top:6px">오늘 보상은 모두 받았습니다 — 내일 0시에 다시 3/3 으로 찼니다.</div>') +
      '<button class="btn ghost wide" style="margin-top:6px" data-act="closemodal">닫기</button>');
  }

  function condBarHTML() {
    var avail = restAvailable(), full = S.condition >= 100 && tiredCount() === 0, low = S.condition < COND_WARN, gate = S.condition < COND_GATE;
    var poor = S.money < DRINK_PRICE;
    var cls = 'lb-cond' + (gate ? ' gate' : (low ? ' warn' : '')) + (full ? ' full' : '');
    var main, sub, attrs;
    if (full) {
      cls += ' off';
      main = '체력 ' + S.condition + ' · 최상';
      sub = '가득 참 · 회복할 필요 없음';
      attrs = ' type="button" disabled aria-disabled="true"';
    } else if (avail) {
      main = '회복 +' + restGainNow();
      sub = '평균 체력 ' + S.condition + ' · 무료 회복 1/1';
      attrs = ' type="button" data-act="condrest"';
    } else {
      main = '드링크 +' + DS.V106.drinkGain + ' · ' + fmt(DRINK_PRICE);
      sub = '평균 체력 ' + S.condition + ' · 무료 회복 사용함';
      attrs = ' type="button" data-act="conddrink"' + (poor ? ' disabled aria-disabled="true"' : '');
      if (poor) { cls += ' off'; }
    }
    return '<button class="' + cls + '"' + attrs +
      ' title="경기 후 체력 — ' + condCostText() + ' · ' + COND_GATE + ' 아래면 킥오프가 잠깁니다">' +
      '<span class="lc-main">💚 ' + main + '</span>' +
      '<span class="lc-sub">' + sub + '</span></button>';
  }

  /* ═════════════════ v113 — 주간 디비전 (서버 없는 기기 로컬) ═════════════════
     · 매주 월요일 00:00(기기 로컬)에 리셋 · 리그 경기만 승점(승 +3 · 무 +1 · 패 0)
     · 티어: 브론즈(0~14) → 실버(15~34) → 골드(35~59) → 챔피언스(60+)
     · 주간 미션 3종(각 1회) · 주가 바뀌면 지난주 정산 시트 1회
     · 상태는 S.wkdiv 하나에만 담고, 옛 세이브는 기본값으로 보정한다(saveFormat 그대로). */
  function T(s, vars) {
    try { return (DS.I18N && DS.I18N.t) ? DS.I18N.t(s, vars) : s; } catch (e) { return s; }
  }
  function wkNow() { return DS.V113 ? DS.V113.state(S) : null; }
  function wkBadgeHTML() {
    if (!DS.V113) { return ''; }
    var st = wkNow();
    if (!st) { return ''; }
    return '<button type="button" class="wk-badge" data-act="wkopen" aria-label="' + esc(T('디비전')) + '">' +
      '<i class="wk-b-ic">🏅</i>' +
      '<b class="wk-b-tier">' + esc(T(st.tierName)) + '</b>' +
      '<span class="wk-b-k">' + esc(T('이번 주 승점')) + '</span><b class="wk-b-n">' + st.pts + '</b>' +
      '<span class="wk-b-k">' + esc(T('남은 시간')) + '</span><b class="wk-b-n">' + esc(wkLeftText(st)) + '</b>' +
      wageBadgeTag() +
      '<em class="wk-b-go">›</em></button>';
  }
  function wkLeftText(st) {
    var L = (st && st.left) ? st.left : { d: 0, h: 0, m: 0 };
    if (L.d > 0) { return T('{d}일 {h}시간', { d: L.d, h: L.h }); }
    if (L.h > 0) { return T('{h}시간 {m}분', { h: L.h, m: L.m }); }
    return T('{m}분', { m: L.m });
  }
  /* 배지의 숫자·남은 시간만 제자리에서 고친다(로비 전체를 다시 그리지 않는다) */
  function wkBadgePaint() {
    var el = document.querySelector('#screen-home .wk-badge');
    if (!el) { return false; }
    var st = wkNow();
    if (!st) { return false; }
    var ns = el.querySelectorAll('.wk-b-n');
    if (ns[0]) { ns[0].textContent = String(st.pts); }
    if (ns[1]) { ns[1].textContent = wkLeftText(st); }
    var ti = el.querySelector('.wk-b-tier');
    if (ti) { ti.textContent = T(st.tierName); }
    return true;
  }
  /* 1분마다: 주 경계를 넘었으면 정산·리셋 후 로비를 다시 그린다. 아니면 배지만 갱신 */
  function wkTick() {
    if (!DS.V113 || !S) { return; }
    var before = S.wkdiv ? S.wkdiv.start : null;
    try { DS.V113.ensure(S); } catch (e) { return; }
    var changed = !!(S.wkdiv && before != null && S.wkdiv.start !== before);
    if (changed) {
      save();
      if (currentTab === 'home') { renderHome(); }
      return;
    }
    if (currentTab === 'home') { wkBadgePaint(); }
  }
  function wkMoneyText(n) { return T('금화 {n}', { n: fmt(n) }); }
  function wkBookText(n) { return T('훈련 교본 {n}', { n: n }); }
  function wkRewardText(m) {
    if (!m) { return ''; }
    var out = [];
    if (m.money) { out.push(wkMoneyText(m.money)); }
    if (m.book) { out.push(wkBookText(m.book)); }
    return out.join(' · ');
  }

  /* 상세 시트 — 티어 사다리 · 이번 주 전적 · 미션 3종 */
  function wkSheetHTML() {
    var st = wkNow();
    if (!st) { return ''; }
    var next = st.nextAt == null ? '' : T('다음 {t}까지 {n}점', { t: T(st.nextTier), n: Math.max(0, st.nextAt - st.pts) });
    var ladder = (DS.V113.TIERS || []).map(function (t) {
      return '<span class="wk-step' + (t.k === st.tier ? ' on' : '') + '">' + t.icon + ' <b>' + esc(T(t.name)) + '</b>' +
        '<em>' + (t.max == null ? t.min + '+' : t.min + '~' + t.max) + '</em></span>';
    }).join('');
    var miss = (st.mission || []).map(function (m) {
      var pct = Math.min(100, Math.round(m.raw / m.goal * 100));
      var btn = m.claimed
        ? '<button class="btn sm wk-claim done" disabled>' + esc(T('수령 완료')) + '</button>'
        : '<button class="btn sm wk-claim' + (m.canClaim ? ' go' : '') + '" data-act="wkclaim" data-k="' + m.k + '"' + (m.canClaim ? '' : ' disabled') + '>' + esc(T('수령')) + '</button>';
      return '<div class="wk-m' + (m.claimed ? ' done' : '') + (m.canClaim ? ' ready' : '') + '">' +
        '<span class="wk-m-ic">' + m.icon + '</span>' +
        '<span class="wk-m-tx"><b>' + esc(T(m.name)) + '</b><em>' + esc(T('보상 {r}', { r: m.reward })) + ' · ' + Math.min(m.raw, m.goal) + '/' + m.goal + '</em>' +
        '<span class="wk-m-bar"><i style="width:' + pct + '%"></i></span></span>' + btn + '</div>';
    }).join('');
    return '<div class="wk-hero">' +
      '<div class="wk-hero-l"><b>' + esc(T(st.tierName)) + '</b>' +
      '<span>' + esc(T('이번 주 승점 {p}', { p: st.pts })) + (next ? ' · ' + esc(next) : ' · ' + esc(T('최고 티어'))) + '</span></div>' +
      '<div class="wk-hero-r"><em>' + esc(T('남은 시간')) + '</em><b>' + esc(wkLeftText(st)) + '</b></div></div>' +
      '<div class="wk-ladder">' + ladder + '</div>' +
      '<div class="wk-record"><b>' + esc(T('이번 주 전적')) + '</b><span>' +
        esc(T('{p}경기 {w}승 {d}무 {l}패 · {gf}득 {ga}실 · 무실점 {cs}', { p: st.w + st.d + st.l, w: st.w, d: st.d, l: st.l, gf: st.gf, ga: st.ga, cs: st.cs })) +
      '</span></div>' +
      '<div class="wk-mlist">' + miss + '</div>' +
      '<div class="wk-note">' + esc(T('리그 경기만 집계합니다 · 매주 월요일 00:00에 새 주가 시작됩니다')) + '</div>';
  }
  function openWkSheet() {
    if (!DS.V113) { return false; }
    DS.V113.ensure(S);
    setSheet('🏅 ' + T('주간 디비전'), wkSheetHTML(), 'wk-sheet');
    return true;
  }
  function wkClaimAct(k) {
    var r = DS.V113 ? DS.V113.claim(S, k) : null;
    if (!r) { return false; }
    if (r.money) { toast(T('미션 완료 — {n} · {r}', { n: T(r.name), r: wkMoneyText(r.money) })); }
    if (r.book) { addItems({ book: r.book }, '주간 디비전 미션 — ' + r.name); toast(T('미션 완료 — {n} · {r}', { n: T(r.name), r: wkBookText(r.book) })); }
    save();
    if (document.getElementById('modal') && document.getElementById('modal').classList.contains('on')) {
      setSheet('🏅 ' + T('주간 디비전'), wkSheetHTML(), 'wk-sheet');
    }
    renderHeader();
    return true;
  }
  /* 주간 정산 시트 — 주가 바뀐 뒤 처음 한 번만 */
  function wkSettleHTML(sum) {
    var tier = DS.V113 ? DS.V113.tierByKey(sum.tier) : { name: '' };
    return '<div class="wk-s-hero"><b>' + esc(T('지난주 디비전 결과')) + '</b>' +
      '<span>' + esc(T('{a} ~ {b}', { a: wkDate(sum.start), b: wkDate(sum.end - 86400000) })) + '</span></div>' +
      '<div class="wk-s-row"><span>' + esc(T('지난주 티어')) + '</span><b>' + esc(T(tier.name)) + ' · ' + esc(T('{p}점', { p: sum.pts })) + '</b></div>' +
      '<div class="wk-s-row"><span>' + esc(T('전적')) + '</span><b>' + esc(T('{p}경기 {w}승 {d}무 {l}패', { p: sum.w + sum.d + sum.l, w: sum.w, d: sum.d, l: sum.l })) + '</b></div>' +
      '<div class="wk-s-row"><span>' + esc(T('미션 달성')) + '</span><b>' + sum.claims + '/3 · ' + esc(wkMoneyText(sum.claimGold)) + (sum.claimBook ? ' · ' + esc(wkBookText(sum.claimBook)) : '') + '</b></div>' +
      '<div class="wk-s-row"><span>' + esc(T('티어 정산')) + '</span><b>' + esc(wkMoneyText(sum.tierGold)) + '</b></div>' +
      '<div class="wk-s-row total"><span>' + esc(T('합계')) + '</span><b>' + esc(wkMoneyText(sum.totalGold)) + '</b></div>' +
      (sum.weeksSkipped > 1 ? '<div class="wk-note">' + esc(T('{n}주 만에 접속했습니다 · 정산은 지난 한 주 기준입니다', { n: sum.weeksSkipped })) + '</div>' : '') +
      '<button class="btn primary wide wk-s-ok" data-act="wksettleok">' + esc(T('새 주 시작')) + '</button>';
  }
  function wkDate(ms) {
    var d = new Date(ms);
    return T('{m}월 {d}일', { m: d.getMonth() + 1, d: d.getDate() });
  }
  function wkSettleMaybe() {
    if (!DS.V113 || !S || !S.wkdiv) { return false; }
    DS.V113.ensure(S);
    var sum = DS.V113.takeSettle(S);
    if (!sum) { return false; }
    save();
    setSheet('🏅 ' + T('주간 정산'), wkSettleHTML(sum), 'wk-sheet', 1);
    return true;
  }

  function renderHome() {
    var box = document.getElementById('screen-home');
    if (!box) { return; }
    if (S.seasonOver && !S.seasonReview) { ensureSeasonReview(); }
    var secBar = secBannerHTML();
    box.classList.toggle('has-brief', !!secBar);
    var power = teamPower(), chem = chemistry(), rank = ourRank();
    var next = currentOpponent();
    sortRows(S.table); sortRows(S.otherTable);
    var view = viewDivision();
    var vrows = viewRows();
    var rows = '', i, r, isMe, zone;
    var totalTeams = vrows.length;
    for (i = 0; i < vrows.length; i++) {
      r = vrows[i];
      isMe = r.id === 'me';
      zone = zoneOf(i + 1, totalTeams, view);
      rows += '<tr class="' + (isMe ? 'me' : '') + (zone ? ' z-' + zone.key : '') + '"><td class="rk">' +
        (zone ? '<i class="zbar"></i>' : '') + (i + 1) + '</td>' +
        '<td class="tm">' + esc(isMe ? S.club.name : r.name) + '</td>' +
        '<td>' + r.p + '</td><td>' + (r.gf - r.ga > 0 ? '+' : '') + (r.gf - r.ga) + '</td>' +
        '<td class="pts">' + r.pts + '</td></tr>';
    }
    var legendInner = view === 2
      ? '<span class="z-pro"><i></i>승격 1~2</span><span class="z-po"><i></i>PO 3~6</span>'
      : '<span class="z-ucl"><i></i>UCL 1~4</span><span class="z-uel"><i></i>UEL 5~6</span><span class="z-rel"><i></i>강등 18~20</span>';
    var divTabs = '<div class="seg mini divs">' +
      '<button data-act="divview" data-v="1" class="' + (view === 1 ? 'on' : '') + '">1부' + (S.division === 1 ? ' ·우리' : '') + '</button>' +
      '<button data-act="divview" data-v="2" class="' + (view === 2 ? 'on' : '') + '">2부' + (S.division === 2 ? ' ·우리' : '') + '</button></div>';

    /* ═════════ v68 — 에메랄드 나이트 스타디움 로비 ═════════
       844×390 한 화면에 들어가는 벤토 대시보드. 왼쪽 큰 '다음 경기' 히어로 + 오른쪽 2×2 카드 4장.
       나머지 정보 카드(순위표·스카우팅·덱·컵·기록…)는 아래 '구단 정보' 시트로 내려 기능은 하나도 잃지 않는다.
       초보 4단계 가이드는 상단 [? 가이드] 배지(n/4) → 모달로 옮겼다(guideSheet). */
    var rinfo = roundInfo();
    /* v79 — FA컵 게이트가 열려 있으면 '다음 경기'는 FA컵이 된다 */
    var cupNx = cupOpenNow();
    var prepH = cupNx ? prepareOpp('cup') : (next ? prepareOpp('league') : null);
    var heroHTML, tileHTML;
    if (S.seasonOver) {
      var w = S.table[0];
      var rv = S.seasonReview;
      var outcome = rv ? rv.outcome : (S.division === 2 ? '잔류' : '잔류');
      var outCls = outcome === '승격' ? 'lime' : (outcome === '강등' ? 'coral' : '');
      heroHTML = '<div class="lb-hero season">' +
        '<div class="lb-hero-art"></div><div class="lb-hero-fig"></div>' +
        '<div class="lb-hero-in"><div class="lb-hero-copy">' +
        '<div class="lb-top"><span class="lb-kick">시즌 ' + S.season + ' 종료</span>' +
        '<b class="lb-rnd">FINAL<em> · ' + divName(S.division) + '</em></b></div>' +
        '<div class="lb-fin"><b>' + rank + '<em>위</em></b><span>우승 <b>' + esc(w.id === 'me' ? S.club.name : w.name) + '</b> · <b class="' + outCls + '">' + outcome + '</b><br>' +
        '승점 ' + tableRow('me').pts + (rv && rv.playoffText ? ' · ' + rv.playoffText : '') + ' · 시즌 ' + S.season + '</span></div>' +
        '</div><div class="lb-cta"><button class="lb-kickbtn" data-act="newseason">새 시즌 시작 <i>›</i></button>' +
        '<div class="lb-mini"><button data-act="seasonreview">결산 보기</button>' +
        (youthCeremonyReady() ? '<button data-act="youthceremony">유소년 MVP 승격식</button>' : '') +
        '<button data-act="scrollto" data-to="home-table">리그 순위표</button></div></div>' +
        '</div></div>';
    } else if (cupNx || next) {
      /* v79 — 리그·FA컵을 하나의 '다음 경기' 카드로. FA컵이 열린 순간 자동으로 주인공이 바뀐다. */
      var isCup = !!cupNx;
      var opp = isCup ? opponentTeam(cupNx.opp) : opponentTeam(next.id);
      var homeV = isCup ? !!cupNx.home : !!next.home;
      var scH = (prepH && prepH.scout) ? prepH.scout : null;
      var topHTML = isCup
        ? '<div class="lb-top"><span class="lb-kick cup">🏆 FA컵 ' + cupNx.round + '</span>' +
          '<b class="lb-rnd">' + (cupNx.r + 1) + '<em>/5</em></b>' +
          '<span class="lb-venue">' + (homeV ? '홈' : '원정') + ' · 리그 ' + rinfo.cur + '/' + rinfo.total + 'R</span></div>'
        : '<div class="lb-top"><span class="lb-kick">다음 경기</span>' +
          '<b class="lb-rnd">' + rinfo.cur + '<em>/' + rinfo.total + 'R</em></b>' +
          '<span class="lb-venue">' + (homeV ? '홈' : '원정') + ' · ' + nextLabel() + '</span></div>';
      heroHTML = '<div class="lb-hero' + (isCup ? ' cup' : '') + '">' +
        '<div class="lb-hero-art"></div><div class="lb-hero-fig"></div>' +
        (adminOn() ? '<button class="lb-adm" data-act="adminskip" title="관리자 모드 · 90분 경기를 즉시 시뮬레이션">⏭ 스킵</button>' : '') +
        (!adminOn() && quickSimEligible(isCup ? 'cup' : 'league') ? '<button class="lb-adm lb-qs" data-act="quicksim" title="감독 편의 패스 · 90분을 실제 엔진으로 즉시 진행">⏭ 빠른 진행</button>' : '') +
        '<div class="lb-hero-in"><div class="lb-hero-copy">' +
        topHTML +
        '<div class="lb-teams">' +
        '<div class="lb-team"><canvas class="lb-em" data-emblem="' + S.club.emblem + '" data-kit="' + S.club.kit.shirt + '|' + S.club.kit.trim + '" width="34" height="40"></canvas>' +
        '<b>' + esc(S.club.name) + '</b><span>전력 ' + power + '</span></div>' +
        '<div class="lb-vs"><b>VS</b><span>' + (scH ? esc(scH.styleName) : '') + '</span></div>' +
        '<div class="lb-team r"><canvas class="lb-em" data-emblem="' + opp.emblem + '" data-kit="' + opp.kit.shirt + '|' + opp.kit.trim + '" width="34" height="40"></canvas>' +
        '<b>' + esc(opp.short) + '</b><span>전력 ' + effPowOf(opp) + '</span></div>' +
        '</div>' +
        '<div class="lb-badges">' +
        '<span class="b-gold">전력 <b>' + power + '</b></span>' +
        '<span class="b-lime">조직력 <b>' + chem + '</b></span>' +
        '<span>' + S.formation + '</span>' +
        '<span class="' + (S.condition < COND_WARN ? 'b-coral' : '') + '">체력 <b>' + S.condition + '</b></span>' +
        '</div>' +
        '<div class="lb-scout">' + (isCup ? 'FA컵 단판 · ' : '상대 ') +
        esc(oppFormation(opp)) + (scH ? ' · ' + esc(scH.styleName) + ' · 압박 ' + scH.press + ' · 주 루트 ' + esc(scH.mainLaneKo) : ' · 전력 ' + effPowOf(opp)) +
        (isCup ? ' · 무승부는 승부차기' : '') + '</div>' +
        muHeroHTML(prepH) +
        tcMatchHTML(prepH) +
        nextUpHTML() +
        '</div><div class="lb-cta"><div class="lb-cta-row"><button class="lb-kickbtn' + (isCup ? ' cup' : '') + '" data-act="kickoff">' +
        (isCup ? '🏆 ' : '⚽ ') +
        (S.condition < COND_GATE ? '체력 회복 후 킥오프 · ' + S.condition : (isCup ? 'FA컵 ' + cupNx.round + ' 킥오프' : '킥오프')) + ' <i>›</i></button>' +
        condBarHTML() +
        '</div>' +
        '<div class="lb-mini">' +
        '<button data-act="scrollto" data-to="home-schedule">통합 일정</button>' +
        '<button data-act="scrollto" data-to="home-table">순위표</button>' +
        '<button data-act="scrollto" data-to="home-scout">스카우팅</button>' +
        '<button data-act="deck">전술 덱</button>' +
        (S.events && S.events.pending ? '<button class="ev" data-act="eventopen">🎉 라커룸</button>' : '') +
        (retireAskOf().length ? '<button class="ev" data-act="retireask">👋 은퇴 제안 ' + retireAskOf().length + '</button>' : '') +
        (ensureV78().story.pending ? '<button class="ev story" data-act="storyopen">📨 편지</button>' : '') +
        (S.condition < COND_WARN && restAvailable() ? '<button class="ev" data-act="rest">💚 휴식 +' + restGainNow() + '</button>' : '') +
        (adRewardLeft('cond') > 0 ? '<button class="ev ad" data-act="adcond">📺 회복 +20 (' + adRewardLeft('cond') + '/3)</button>' : '') +
        '</div></div></div></div>';
    } else {
      heroHTML = '<div class="lb-hero"><div class="lb-hero-art"></div><div class="lb-hero-in">' +
        '<div class="lb-top"><span class="lb-kick">다음 경기</span></div>' +
        '<div class="lb-empty">대진표를 준비하고 있습니다</div></div></div>';
    }

    /* 오른쪽 2×2 — 각 카드는 제목 · 한 줄 요약 · › 만 */
    var yNow = (S.youth && S.youth.intake) ? S.youth.intake.length : 0;
    var yPot = 0, yi;
    if (yNow) { for (yi = 0; yi < S.youth.intake.length; yi++) { yPot = Math.max(yPot, DS.potOf(S.youth.intake[yi])); } }
    var gradAskN = (S.youth && S.youth.gradAsk) ? S.youth.gradAsk.length : 0;
    tileHTML =
      '<button class="lb-tile t-squad" data-act="lobbygo" data-tab="squad">' +
      '<i class="lb-art" style="background-image:url(assets/lobby/locker-tactics.webp)"></i>' +
      '<span class="lb-shade"></span>' +
      '<b class="lb-ttl">나의 팀 · 전술</b>' +
      '<span class="lb-sub">' + S.formation + ' · 조직 ' + chem + '</span>' +
      '<em class="lb-go">›</em></button>' +
      '<button class="lb-tile t-youth" data-act="lobbygo" data-tab="club" data-sub="youth">' +
      '<i class="lb-art" style="background-image:url(assets/lobby/youth-night.webp)"></i>' +
      '<span class="lb-shade"></span>' +
      '<b class="lb-ttl">유소년 아카데미</b>' +
      '<span class="lb-sub">' + (gradAskN ? '졸업 대기 ' + gradAskN + '명' : '유망주 ' + yNow + '명' + (yPot ? ' · 잠재 ' + yPot : '')) + '</span>' +
      '<em class="lb-go">›</em></button>' +
      '<button class="lb-tile t-record" data-act="lobbygo" data-tab="club" data-sub="record">' +
      '<i class="lb-art" style="background-image:url(assets/lobby/trophy-room.webp)"></i>' +
      '<span class="lb-shade"></span>' +
      '<b class="lb-ttl">명예의 전당 · 기록</b>' +
      '<span class="lb-sub">' + divName(S.division) + ' ' + rank + '위 · 통산 ' + S.totals.matches + '경기</span>' +
      '<em class="lb-go">›</em></button>' +
      '<button class="lb-tile t-market" data-act="lobbygo" data-tab="shop">' +
      '<i class="lb-art" style="background-image:url(assets/lobby/transfer-stage.webp)"></i>' +
      '<span class="lb-shade"></span>' +
      '<b class="lb-ttl">이적시장 · 스카우트</b>' +
      '<span class="lb-sub">' + mktTileLabel() + '</span>' +
      '<em class="lb-go">›</em></button>';

    var lastHTML = '';
    if (S.lastResult && S.lastReport) {
      var lr = S.lastResult;
      lastHTML = '<div class="card tight">' +
        '<div class="card-head"><b>최근 경기</b><span class="meta">' + esc(lr.awayName) + '</span></div>' +
        '<div class="row between"><div class="b" style="font-size:13px">' + esc(lr.homeName) + '</div>' +
        '<div style="font-size:20px;font-weight:900;letter-spacing:-1px">' + lr.gf + ' : ' + lr.ga + '</div></div>' +
        '<div class="tiny muted" style="margin-top:2px">MVP ' + esc(lr.mvp) + ' · 평점 ' + lr.mvpRating.toFixed(1) + ' · 보상 ' + fmt(lr.reward) + '</div>' +
        '<button class="btn ghost sm wide" style="margin-top:6px" data-act="report">상세 결과서</button></div>';
    }

    /* v123 — 호진님: "맞아 상단 그게 뜨면 다음경기 부분이 접히잖아".
       비서 배너(30px)와 주간 디비전 배지(40px)가 세로로 두 줄로 쌓이면 83px 를 먹어
       '다음 경기' 히어로가 짜부라지고, 팀 이름 줄이 킥오프 버튼 뒤로 말려 들어갔다.
       → 둘 다 한 줄(.lb-toprow)에 나란히 앉혀 세로 35px 로 묶는다(히어로가 제 높이를 지킨다). */
    box.innerHTML =
      '<div class="lb-toprow">' + secBar + wkBadgeHTML() + '</div>' +
      '<div class="lobby">' + heroHTML + '<div class="lb-tiles">' + tileHTML + '</div></div>' +
      /* v94c — 로비는 첫 화면 한 장. 나머지 정보는 접이식 '구단 정보'로 내린다(칩을 누르면 자동으로 펼쳐진다). */
      '<div class="lobby-more' + (lobbyMoreOpen ? ' open' : '') + '">' +
      '<button type="button" class="lm-toggle" data-act="lobbyhome" aria-expanded="' + (lobbyMoreOpen ? 'true' : 'false') + '">' +
      '<b>구단 정보</b><span>순위표 · 컵대회 · 일정 · 시즌 기록</span><i>⌄</i></button>' +
      '<div class="lm-body">' +
      '<div class="lm-item" id="home-secretary">' + secLobbyCardHTML() + '</div>' +
      (prepH ? '<div class="lm-item" id="home-scout">' + scoutHTML(prepH) + '</div>' : '') +
      scheduleHTML() +
      eventHTML() + storyCardHTML() +
      '<div class="card lm-item" id="home-table">' +
      '<div class="card-head"><b>' + divName(view) + ' 리그 순위</b>' + divTabs + '</div>' +
      ((function () { for (var q = 0; q < vrows.length; q++) { if (vrows[q].p > 0) { return ''; } } return '<div class="tiny muted tbl-note">0R — 직전 시즌 최종 순위 기준 (승격·강등 팀은 맨 아래)</div>'; })()) +
      '<table class="tbl"><thead><tr><th>#</th><th style="text-align:left">구단</th><th>경기</th><th>득실</th><th>승점</th></tr></thead><tbody>' + rows + '</tbody></table>' +
      '<div class="zlegend">' + legendInner + '</div>' +
      '<div class="tiny muted" style="margin-top:3px">' + (view === S.division ? '우리 리그' : '관전용 · ' + divName(view) + ' 다른 리그') + ' · ' + totalTeams + '팀 · ' + roundInfo().total + '라운드 · ' + roundLabel() + '</div>' +
      '</div>' +
      '<div class="card lm-item">' +
      '<div class="card-head"><b>시즌 기록</b><span class="meta">시즌 ' + S.season + ' · ' + divName(S.division) + ' 리그</span></div>' +
      (raceBadgeHTML() ? '<div class="row" style="gap:4px;margin-bottom:5px">' + raceBadgeHTML() + '</div>' : '') +
      '<div class="kpis">' +
      '<div class="kpi"><b>' + tableRow('me').p + '</b><span>경기</span></div>' +
      '<div class="kpi"><b class="lime">' + tableRow('me').w + '</b><span>승</span></div>' +
      '<div class="kpi"><b>' + tableRow('me').d + '</b><span>무</span></div>' +
      '<div class="kpi"><b class="coral">' + tableRow('me').l + '</b><span>패</span></div>' +
      '<div class="kpi"><b>' + tableRow('me').gf + '</b><span>득점</span></div>' +
      '<div class="kpi"><b>' + tableRow('me').ga + '</b><span>실점</span></div>' +
      '</div>' +
      '<div class="tiny muted" style="margin-top:5px">통산 전적 · ' + S.totals.matches + '경기 ' +
      S.totals.wins + '승 ' + S.totals.draws + '무 ' + S.totals.losses + '패 · ' +
      S.totals.goals + '득 ' + S.totals.conceded + '실</div></div>' +
      lastHTML + cupHTML() + contHTML() + raceCardHTML() +
      (next && !cupNx ? rivalCardHTML(opp) : '') +
      '</div></div>';

    paintEmblems(box);
    /* v113 — 주가 바뀌었으면 지난주 정산 시트를 한 번(다른 모달이 열려 있으면 다음 기회에) */
    if (!document.querySelector('#modal.on')) { try { wkSettleMaybe(); } catch (eWK) { /* 정산 실패는 게임 진행을 막지 않는다 */ } }
  }

  function momentumHint() {
    return '경기 중 ' + Math.min(3, deckCards().length) + '장 손패';
  }
  function powerStars(v) {
    if (v >= 86) { return 5; }
    if (v >= 76) { return 4; }
    if (v >= 64) { return 3; }
    if (v >= 52) { return 2; }
    return 1;
  }
  function nextLabel() {
    return ['19:30', '20:00', '21:00'][S.round % 3];
  }
  function oppFormation(team) {
    /* v41 — 테마 챌린지 팀은 고유 포메이션을 직접 들고 있다 */
    if (team && team.formation && DS.FORMATIONS[team.formation]) { return team.formation; }
    return oppManager(team).formation;
  }
  /* v14 — 상대 팀에도 감독이 있다: 팀마다 전술 철학이 다른 감독이 벤치에 선다 */
  var OPP_MANAGER = {
    byeoksan: 'm19', hangang: 'm21', dokdo: 'm27', cheongchun: 'm12',
    cheolma: 'm29', byeolbit: 'm31', baekho: 'm09'
  };
  function oppManager(team) {
    var id = team && OPP_MANAGER[team.id];
    if (id) { return DS.managerOf(id); }
    var h = 0, i, tid = (team && team.id) || '';
    for (i = 0; i < tid.length; i++) { h = (h * 31 + tid.charCodeAt(i)) % 97; }
    return DS.managerOf(DS.MANAGERS[h % DS.MANAGERS.length].id);
  }

  /* ═════════════════  S매치 ═════════════════ */
  /* v25c (L3) — 목록에 적는 보상은 실제 지급 공식(finishMatch)의 '승리 기본'과 같아야 한다.
     공식: 승리 시 (420 + 득점×60 + 득실차×40) × S매치 1.35배 → 1-0 승리 = 702.
     스폰서·시설 보너스는 구단 상태에 따라 붙으므로 문구에서 따로 안내한다. */
  function smatchWinBase() { return Math.round((420 + 60 + 40) * 1.35); }

  /* ═════════════ v80 — 베테랑 플레잉 코치 (1군 등록만으로 자동 발동) ═════════════
     호진님 선택: "4. 1~3번 전부 조합" · "체력도 줄여 피지컬도"
     선발·벤치에 30세 이상이 있으면 경기 후 폼 하락을 막고(슬럼프 방어 +3~4),
     슬럼프를 막고(폼 방어), 유망주(23세 이하)의 경기 EXP를 +15~25% 올린다. */
  function playingCoach() {
    return DS.playingCoachOf(starters().concat(benchPlayers()));
  }
  function vetBadgeHTML(p) {
    if (!DS.isVeteran(p)) { return ''; }
    var pc = playingCoach();
    var on = pc.n > 0;
    return '<span class="vet-badge' + (on ? ' on' : '') + '" title="플레잉 코치 — 1군에 등록되어 있으면 자동 발동">🎖️ 플레잉 코치</span>';
  }
  /* S매치 탭 · 클럽 탭에 놓이는 베테랑 요약 카드 */
  function veteranCoachHTML() {
    var pc = playingCoach(), i, rows = '';
    for (i = 0; i < pc.vets.length && i < 4; i++) {
      var v = pc.vets[i], vb = DS.veteranNousBonus(v) || {};
      rows += '<div class="vc-row"><span class="minihead" style="width:26px;height:26px"><img src="' + DS.Art.headSrc(v) + '"></span>' +
        '<b>' + esc(shortName(v.name)) + '</b><em>' + v.pos + ' · ' + v.age + '세</em>' +
        '<span class="vc-nous">' + ((v.vet && v.vet.aw) ? '🧠 +' + (vb.pas || vb.pos || 0) : '🎖') + '</span></div>';
    }
    if (!pc.n) {
      rows = '<div class="tiny muted">1군(선발·벤치)에 <b>30세 이상 베테랑</b>을 등록하면 자동으로 발동합니다.</div>';
    }
    return '<div class="card vc-card span2"><div class="card-head"><span class="dot"></span><b>베테랑 플레잉 코치</b>' +
      '<span class="meta">' + (pc.n ? pc.n + '명 발동' : '대기') + '</span></div>' +
      (pc.n ? '<div class="kpis" style="margin-bottom:6px">' +
        '<div class="kpi"><b class="lime">+' + pc.formGuard + '</b><span>슬럼프 방어</span></div>' +
        '<div class="kpi"><b>+' + Math.round(pc.expBonus * 100) + '%</b><span>유망주 EXP</span></div>' +
        '<div class="kpi"><b>' + DS.VET.jokerStam + '</b><span>후반 조커 체력</span></div>' +
        '</div>' : '') +
      rows +
      '<div class="tiny muted" style="margin-top:4px">30세 이상은 은퇴식 전까지 1군에 두면 이 효과가 계속 납니다. ' +
      '후반 60분 이후 교체 투입에는 <b>노련한 경기 조율</b>이 붙습니다.</div></div>';
  }
  /* v80 — S4 전술 시험전 상대. 내 포메이션을 카운터하는 대형으로 나온다(호진님: "경기 더 만들어서 채워").
     100% 창작 구단 '카운터 FC' — 전력은 내 팀 +6(최소 86 · 최대 93), 별 5개 난이도. */
  function counterFormationOf(key) {
    var keys = DS.FORMATION_KEYS || [], best = null, bs = -99, i, mu;
    for (i = 0; i < keys.length; i++) {
      if (!DS.FORMATIONS[keys[i]]) { continue; }
      if (DS.familyOf(keys[i]) === DS.familyOf(key)) { continue; }
      mu = DS.matchupOf ? DS.matchupOf(keys[i], key) : null;
      if (mu && mu.score > bs) { bs = mu.score; best = keys[i]; }
    }
    return best || '5-3-2';
  }
  function smatchS4Team() {
    var f = counterFormationOf(S.formation);
    return {
      id: 's4', name: '카운터 FC', short: '카운터', emblem: 'bolt',
      kit: { shirt: '#2b2640', shorts: '#120f1c', trim: '#c9b6ff' },
      strength: clamp(Math.round(teamPower()) + 6, 86, 93),
      formation: f, desc: '내 대형의 약점만 골라 찌르는 전술 실험 구단'
    };
  }
  function smatchList() {
    var pool = DS.TEAMS.slice().sort(function (a, b) { return a.strength - b.strength; });
    var rw = smatchWinBase();
    return [
      { key: 's1', name: 'S1 · 연습 경기', team: pool[0], reward: rw, desc: '가볍게 몸을 푸는 매치', starsN: 1 },
      { key: 's2', name: 'S2 · 친선 경기', team: pool[Math.floor(pool.length / 2)], reward: rw, desc: '중위권과의 진검승부', starsN: 2 },
      { key: 's3', name: 'S3 · 숙적전', team: pool[pool.length - 1], reward: rw, desc: '최강 구단과의 자존심 대결', starsN: 3 },
      { key: 's4', name: 'S4 · 전술 시험전', team: smatchS4Team(), reward: Math.round(rw * 1.6), s4: true, starsN: 5,
        desc: '내 포메이션을 카운터하는 상대 — 승리하면 이용권 1장 환급 + 명성 +2' }
    ];
  }

  function renderSmatch(hubSec) {
    var box = document.getElementById('screen-smatch');
    if (!box) { return; }
    var list = smatchList(), i, it, opp, cards = '';
    for (i = 0; i < list.length; i++) {
      it = list[i]; opp = it.team;
      var isS4 = !!it.s4;
      cards += '<div class="card match-card' + (isS4 ? ' s4' : '') + '">' +
        '<div class="card-head"><b>' + it.name + '</b><span class="meta">' + stars(it.starsN) + '</span></div>' +
        '<div class="vs">' +
        '<div class="vs-team"><canvas data-emblem="' + S.club.emblem + '" data-kit="' + S.club.kit.shirt + '|' + S.club.kit.trim + '" width="34" height="40"></canvas><span class="nm">' + esc(S.club.name) + '</span></div>' +
        '<div class="vs-mid"><b>VS</b><span>전력 ' + effPowOf(opp) + '</span></div>' +
        '<div class="vs-team"><canvas data-emblem="' + opp.emblem + '" data-kit="' + opp.kit.shirt + '|' + opp.kit.trim + '" width="34" height="40"></canvas><span class="nm">' + esc(opp.short) + '</span></div>' +
        '</div>' +
        (isS4 ? '<div class="s4-line">🧠 상대 대형 <b>' + esc(opp.formation || '') + '</b>' +
          ' · 내 <b>' + esc(S.formation) + '</b> 를 카운터' +
          (DS.matchupOf ? ' <span class="mu-wave2">' + esc(DS.matchupLabel(DS.matchupOf(opp.formation, S.formation).score).short) + '</span>' : '') + '</div>' : '') +
        '<div class="tiny muted" style="margin-bottom:6px">' + it.desc + ' · 승리 시 기본 ' + fmt(it.reward) +
        ' <span style="opacity:.8">(득점·스폰서 보너스 별도' + (S.smatchStreak >= 3 ? ' · 연승 3연속 +25% 적용' : '') + ')</span></div>' +
        /* v21b ① — 1판 소모량(1장)과 보유량을 분리해 표기 (3장 보유 = 3판 아님) */
        '<button class="btn ' + (isS4 ? 'gold' : (i === 2 ? 'red' : '')) + ' wide" data-act="smatch" data-k="' + it.key + '" ' + (S.smatchTickets <= 0 ? 'disabled' : '') + ' title="이용권 1장을 쓰고 1판을 치릅니다">' +
        'S매치 시작 · 1장 (보유 ' + S.smatchTickets + ')</button>' +
        '</div>';
    }

    /* v114 — 건물 세 본문으로 나눠 담는다:
       🏟 스페셜 매치 경기장(이용권·충전·S1~S4·월드컵) · 🔥 주간 챌린지 아레나(테마·타워·유저 대전) · 🎖 전적·배지관(통산·배지·PvP 전적)
       베테랑 플레잉 코치는 호진님 지시대로 클럽 > 훈련장·2군실로 옮겼다. */
    var secStadium =
      /* 스페셜 매치 — 이용권 · 연승 · 충전 */
      '<div class="card dark">' +
      '<div class="card-head"><span class="dot"></span><b style="color:#eaf6dd">S매치 스페셜</b><span class="meta">특별 경기</span></div>' +
      '<div class="kpis" style="margin-bottom:8px">' +
      '<div class="kpi"><b class="lime">' + S.smatchTickets + '</b><span>이용권</span></div>' +
      '<div class="kpi"><b>' + S.smatchStreak + '</b><span>연승</span></div>' +
      '<div class="kpi"><b>' + (S.smatchStreak >= 3 ? '+25%' : '—') + '</b><span>보너스</span></div>' +
      '</div>' +
      '<div class="tiny" style="color:rgba(233,244,221,.6)">리그와 별개로 치르는 특별 경기. 실시간 모멘텀 카드가 그대로 적용됩니다.</div>' +
      '<button class="btn dark wide" style="margin-top:7px" data-act="smatchticket" ' + (S.money < 800 ? 'disabled' : '') + '>이용권 충전 · ' + fmt(800) + '</button>' +
      '</div>' +
      smatchGroupHead('practice', 'S1~S4 연습 경기', '전력대별', '전력대별 4단계 · 승리 시 기본 ' + fmt(smatchWinBase())) +
      cards +
      v109WcHTML();

    var secArena =
      smatchGroupHead('theme', '테마 챌린지', '테마별 4팀', '4팀 · 이번 주 챌린지 포함') +
      themeCardsHTML() +
      smatchGroupHead('tower', '챌린지 타워', '10층', '10층 · 층마다 다른 룰') + towerHTML() +
      smatchGroupHead('pvp', '챌린지 · 유저 대전', '비동기 대전', '최강 구단 보상 2배 · 구단 코드로 1:1') +
      challengeCardHTML() +
      pvpMainHTML() + pvpRivalsHTML() +
      v107PlazaHTML();

    var secHall =
      smatchStatsCardHTML() +
      /* 내 전적 + 안내 */
      pvpHistoryHTML() +
      '<div class="card tight"><div class="card-head"><b>S매치 안내</b></div>' +
      '<div class="tiny muted">· 이용권은 시즌마다 3장 지급됩니다.<br>· 하프타임에 선수 교체가 가능합니다.<br>· 3연승부터 보상이 25% 늘어납니다.<br>· S4 승리 시 이용권 1장·명성 +2 환급.</div></div>';

    if (hubSec === 'stadium') { return secStadium; }
    if (hubSec === 'arena') { return secArena; }
    if (hubSec === 'hall') { return secHall; }
    /* v114 — S매치 탭은 '스페셜 스타디움'(건물 진입형) 한 화면 */
    if (DS.Hub && DS.Hub.on('smatch')) {
      box.innerHTML = DS.Hub.smatchScreen();
      paintEmblems(box);
      DS.Hub.afterScreen('smatch');
      return;
    }

    box.innerHTML = secStadium + secArena + secHall;
    paintEmblems(box);
  }

  /* ═════════════════  마이팀 ═════════════════ */
  var pitchBox = { x: 0, y: 0, w: 350, h: 420 };
  /* v114b — 마이팀 우측 패널의 세 칸(포메이션 / 전술·지시 / 카드·성향). 화면 상태라 저장하지 않는다. */
  var sqPane = 'form';

  function renderSquad() {
    var box = document.getElementById('screen-squad');
    if (!box) { return; }
    /* v117 — 세이브에 감독 3개 밖의 대형이 남아 있어도 여기서 절대 깨지지 않게 한 번 더 맞춘다 */
    ensureMgrFormation();
    var f = DS.FORMATIONS[S.formation];
    var master = S.uiMode === 'master';
    var i, slot, p, toks = '';

    /* v117 — 포메이션은 "지금 감독의 고유 3개"만 고른다(호진님 승인).
       감독마다 [주력 · 보편 · 특화] 세 대형을 들고 있고, 다른 대형은 잠근다.
       감독을 바꾸면 그 감독의 3개로 갈아탄다 — 감독실·영입 카드에 3개를 미리 보여 준다. */
    var mgrNow = mgr(), myForms = DS.mgrFormations(mgrNow), fcards = '';
    var FC_ROLE = ['주력', '보편', '특화'];
    for (i = 0; i < myForms.length; i++) {
      var fk = myForms[i], fd = DS.FORMATIONS[fk];
      if (!fd) { continue; }
      var onF = S.formation === fk;
      fcards += '<button class="fcard' + (onF ? ' on' : '') + (fd.anom ? ' anom' : '') +
        '" data-act="formation" data-f="' + fk + '" aria-pressed="' + (onF ? 'true' : 'false') +
        '" title="' + esc(fk + ' · ' + (fd.tag || '') + ' · ' + DS.formationLineup(fk) + (fd.desc ? ' — ' + fd.desc : '')) + '">' +
        '<i class="fc-role">' + FC_ROLE[i] + '</i>' +
        '<b>' + esc(fd.name || fk) + '</b>' +
        '<span class="fc-sub"><em>' + esc(fd.tag || '') + '</em><i class="fc-lv">' +
          (fd.tag ? ' · ' : '') + 'Lv.' + formLvOf(fk) + '</i></span>' +
        '</button>';
    }
    var curLine = DS.formationLineup(S.formation), curDef = DS.FORMATIONS[S.formation];

    for (i = 0; i < f.slots.length; i++) {
      slot = f.slots[i];
      p = byId(S.lineup[i]);
      var tokBadge = master ? slot.pos : DS.posGroup(slot.pos);
      /* v53 — 주 포지션이 아닌 자리에 서면 토큰에 적성 경고 배지를 단다 */
      var apTok = p ? DS.aptPenalty(p, slot.pos) : null;
      var apBad = !!(apTok && apTok.tier >= 2);
      /* 가로 전술판: 길이(y) → 화면 x(왼→오른), 폭(x) → 화면 y(먼→가까운)
         v21 — 정규화 좌표를 data-u/data-v 로 들고 다닌다. 리사이즈 때 px로 바뀐
         left/top 을 다시 %로 읽어 토큰이 피치 밖으로 날아가던 버그의 원인 제거. */
      toks += '<button class="tok ' + (p ? 'r-' + p.rarity : 'empty') + (selId === (p && p.id) ? ' sel' : '') +
        (apBad ? (apTok.tier >= 3 ? ' apt-bad' : ' apt-near') : '') + '" ' +
        (apBad ? 'title="' + slot.pos + ' 적성 ' + apTok.apt + '/10 · ' + apTok.label + ' (패스 오차 ×' + apTok.err.toFixed(2) + ')" ' : '') +
        'style="left:' + (100 - slot.y).toFixed(1) + '%;top:' + slot.x.toFixed(1) + '%" ' +
        'data-u="' + ((100 - slot.y) / 100).toFixed(4) + '" data-v="' + (slot.x / 100).toFixed(4) + '" ' +
        'data-act="starter" data-slot="' + i + '" data-id="' + (p ? p.id : '') + '">' +
        (slot.k ? '<span class="key">☆</span>' : '') +
        '<span class="rl' + (master ? ' role' : '') + '">' + tokBadge + (apBad ? '<i class="apt-w">' + (apTok.tier >= 3 ? '!' : '△') + '</i>' : '') + '</span>' +
        (p && DS.isVeteran(p) ? '<i class="tok-vet" title="플레이잉 코치">★</i>' : '') +
        '<span class="ring">' + (p ? '<img src="' + DS.Art.headSrc(p) + '" alt="">' : '') + '</span>' +
        (p ? '<span class="stambar ' + condClass(condOf(p)) + '" title="체력 ' + condOf(p) + '"><i style="width:' + condOf(p) + '%"></i></span>' : '') +
        '<span class="nm">' + (p ? esc(shortName(p.name)) : slot.pos) + '</span>' +
        '</button>';
    }

    var bench = benchPlayers(), benchHTML = '';
    for (i = 0; i < BENCH_SIZE; i++) {
      var b = bench[i];
      if (b) {
        benchHTML += '<div class="pcard-wrap"><button class="pcard ' + (selId === b.id ? 'sel' : '') + (DS.isYouthOrigin(b) ? ' yth' : '') + '" data-act="bench" data-id="' + b.id + '">' +
          '<span class="ph"><img src="' + DS.Art.headSrc(b) + '" alt=""></span>' +
          '<span class="pn">' + esc(shortName(b.name)) + '</span>' +
          '<span class="stambar pc-stam ' + condClass(condOf(b)) + '" title="체력 ' + condOf(b) + '"><i style="width:' + condOf(b) + '%"></i></span>' +
          '<span class="pm">' + posBadge(b.pos, master ? b.pos : DS.posGroup(b.pos)) + '<span class="ov">' + DS.ratingOf(b) + '</span></span>' +
          (DS.isYouthOrigin(b) ? '<em class="pc-yt">유망주 ×' + DS.YOUTH_EXP_MULT.toFixed(1) + '</em>' : '') +
          (DS.isVeteran(b) ? '<em class="pc-vet">🎖 코치</em>' : '') +
          '</button>' +
          '<button class="pinfo" data-act="player" data-id="' + b.id + '" aria-label="' + esc(b.name) + ' 상세">ⓘ</button></div>';
      } else {
        benchHTML += '<div class="pcard-wrap"><div class="pcard" style="opacity:.5"><span class="ph"></span><span class="pn">공석</span><span class="pm tiny">BENCH</span></div></div>';
      }
    }

    /* v53 — 자리 적성 경고 수(주 포지션이 아닌 선발).
       v117 — v114b 의 네 칸 설계(포메이션 칸은 한 화면에)를 지키려고 목록은 심한 순서로
       최대 2건만 적고 총계·'외 N명'은 머리말에 남긴다(어느 선수인지는 피치 토큰의 ! · △ 배지로도 보인다). */
    var aptNear = 0, aptBadN = 0, aptList = [];
    for (i = 0; i < f.slots.length; i++) {
      var pp = byId(S.lineup[i]);
      if (!pp) { continue; }
      var apS = DS.aptPenalty(pp, f.slots[i].pos);
      if (apS.tier >= 3) { aptBadN++; }
      else if (apS.tier === 2) { aptNear++; }
      else { continue; }
      aptList.push({ t: apS.tier, h: '<div class="apt-line' + (apS.tier >= 3 ? ' bad' : '') + '">' +
        esc(shortName(pp.name)) + ' · ' + f.slots[i].pos + ' 적성 ' + apS.apt + ' — ' + apS.label +
        ' (패스 오차 ×' + apS.err.toFixed(2) + ')</div>' });
    }
    aptList.sort(function (a, b) { return b.t - a.t; });
    var aptRows = '', aptShown = Math.min(2, aptList.length), aptMore = aptList.length - aptShown;
    for (i = 0; i < aptShown; i++) { aptRows += aptList[i].h; }
    var aptHTML = (aptNear || aptBadN)
      ? '<div class="sq-card sq-apt"><div class="card-head"><b>자리 적성 경고</b><span class="meta">' + (aptBadN ? '비적성 ' + aptBadN + '명' : '') +
        (aptBadN && aptNear ? ' · ' : '') + (aptNear ? '인접 ' + aptNear + '명' : '') +
        (aptMore > 0 ? ' · 외 ' + aptMore + '명' : '') + '</span></div>' + aptRows +
        '<div class="tiny muted">주 포지션이 아니면 패스 오차·슈팅 정확도·볼 흘림이 커집니다. [자동 배치]로 맞추거나 클럽 &gt; 구단에서 포지션을 바꿀 수 있습니다.</div></div>'
      : '';
    /* v109 — 7종 성향: 주력 성향(팀컬러) 한 갈래만 보너스가 붙는다 */
    var st = starters(), synHTML = '', tcNow = teamColorNow();
    var dist7 = (tcNow && tcNow.dist) || {};
    for (i = 0; i < DS.LOCKER.length; i++) {
      var L = DS.LOCKER[i], cnt7 = dist7[L.key] || 0, onKey = !!(tcNow && tcNow.key === L.key);
      synHTML += '<span class="lchip' + (onKey ? ' on' : '') + '" style="--lc:' + L.color + '">' + L.name + ' <b>' + cnt7 + '</b></span>';
    }
    synHTML += '<div class="tc-fx">' + (tcNow && tcNow.key
      ? ('<b style="color:' + tcNow.color + '">' + tcNow.name + ' 팀컬러 ' + tcNow.count + '/11</b> · 조직력 +' + tcNow.value +
         (tcNow.mgrMatch ? ' <em>감독 일치 ×1.5</em>' : '') +
         (tcNow.next ? ' · 다음 +' + tcNow.next.value + '까지 ' + (tcNow.next.need - tcNow.count) + '명' : ' · 최고 단계'))
      : '같은 성향 3명부터 팀컬러 시너지가 붙습니다') + '</div>';

    var kpiHTML =
      '<div class="kpis">' +
      '<div class="kpi"><b class="lime">' + xgEstimate().toFixed(1) + '</b><span>기대득점 xG</span></div>' +
      '<div class="kpi"><b>' + pressLevel() + '</b><span>압박</span></div>' +
      '<div class="kpi"><b class="coral">-' + staminaCost() + '%</b><span>체력</span></div></div>';
    /* v64 — 라운드당 1군 주급(선발 11 + 벤치 7). 매 리그 라운드에 실제로 차감된다. */
    var wb = wageBill();
    /* v114b — 우측 패널을 세 칸(포메이션 · 전술·지시 · 카드·성향)으로 나눈다.
       전에는 283×333 칸에 1,360px 를 세로로 쌓아 두어 변형 포메이션 카드가
       화면 맨 아래에서 반쯤 잘리고, 그 아래 전술·지시는 스크롤로만 닿았다.
       칸을 나눠 각 칸이 한 화면에 끝나게 하고, 기능은 하나도 빼지 않는다. */
    var paneKey = (sqPane === 'tac' || sqPane === 'deck' || sqPane === 'team') ? sqPane : 'form';
    var paneTabs =
      '<div class="sq-panes" role="tablist" aria-label="마이팀 패널">' +
      '<button role="tab" class="sq-pane-b' + (paneKey === 'form' ? ' on' : '') + '" data-act="sqpane" data-k="form" aria-selected="' + (paneKey === 'form' ? 'true' : 'false') + '">포메이션</button>' +
      '<button role="tab" class="sq-pane-b' + (paneKey === 'tac' ? ' on' : '') + '" data-act="sqpane" data-k="tac" aria-selected="' + (paneKey === 'tac' ? 'true' : 'false') + '">전술·지시</button>' +
      '<button role="tab" class="sq-pane-b' + (paneKey === 'deck' ? ' on' : '') + '" data-act="sqpane" data-k="deck" aria-selected="' + (paneKey === 'deck' ? 'true' : 'false') + '">카드</button>' +
      '<button role="tab" class="sq-pane-b' + (paneKey === 'team' ? ' on' : '') + '" data-act="sqpane" data-k="team" aria-selected="' + (paneKey === 'team' ? 'true' : 'false') + '">성향·체력</button>' +
      '</div>';
    var paneForm =
      '<div class="sq-card sq-form"><div class="card-head"><b>포메이션</b>' +
      '<span class="meta">고유 3 · 감독을 바꾸면 새 3개</span>' +
      '<button class="fc-mgr2" data-act="mgrmodal" title="감독실에서 감독을 선임·교체하면 그 감독의 포메이션 3개로 바뀝니다">감독실 ›</button></div>' +
      '<div class="fcwrap">' + fcards + '</div>' +
      '<div class="fln"><b>' + esc(curDef.name || S.formation) + '</b><span>' + esc(curLine) + '</span></div>' +
      '<div class="tiny muted sq-fdesc">' + esc(curDef.desc || '') +
      (curDef.variant ? ' · <b>' + (curDef.kind === 'D' ? '수비형' : '공격형') + ' 특화</b>' : '') + '</div></div>' +
      aptHTML +
      '<div class="sq-actions">' +
      '<button class="btn dark sm" data-act="autolineup">자동 배치</button>' +
      '<button class="btn sm" data-act="rolesheet">역할 지정</button>' +
      '<button class="btn primary sm" data-act="evolvelist">롤 진화</button>' +
      '<button class="btn ghost sm rel" data-act="releaselist" title="1군 선수를 방출합니다(확인 모달)">선수 방출</button>' +
      '<button class="btn ghost sm" data-act="tutreplay" title="첫 공식전 코치마크를 다시 봅니다">조작 가이드</button>' +
      '</div>' +
      hintBarHTML('squad', '💡', '리드하면 [수비]+버스 / 뒤지면 [총공세]+게겐프레싱 · 카드는 16~24초', true);
    var paneTac =
      '<div class="sq-card sq-kpi">' + kpiHTML + '</div>' +
      '<div class="sq-card sq-ctac"><div class="card-head"><b>커스텀 전술 지시</b><span class="meta">경기 엔진 연동</span></div>' + ctacHTML() + '</div>';
    var paneDeck = deckCardHTML();
    var paneTeam =
      '<div class="sq-card sq-syn"><div class="card-head"><b>라커룸 성향 · 팀컬러</b><span class="meta">7종 · 3명↑</span></div>' + synHTML +
      '<div class="syn-fx tiny muted">투지=슛·압박 · 창의=스루패스·전환 · 헌신=압박·태클 · 냉정=패스 오차↓ · 기교=돌파 · 화합=패스 정확 · 패기=슛 시도</div>' +
      '<button class="btn ghost sm wide" style="margin-top:4px" data-act="tc7">7각 상성표 보기 ?</button></div>' +
      '<div class="sq-card sq-mood"><div class="card-head"><b>팀 체력</b><span class="meta">선발 평균 · 로테이션</span></div>' + moodHTML() + '</div>';
    var paneBody = paneKey === 'tac' ? paneTac : (paneKey === 'deck' ? paneDeck : (paneKey === 'team' ? paneTeam : paneForm));
    box.innerHTML =
      '<div class="sq">' +
      '<div class="sq-left">' +
      '<div class="sq-mode">' +
      '<div class="seg mode" id="ui-mode">' +
      '<button data-act="uimode" data-v="basic" class="' + (master ? '' : 'on') + '">기본</button>' +
      '<button data-act="uimode" data-v="master" class="' + (master ? 'on' : '') + '">마스터</button></div>' +
      '<span class="modehint">' + (master ? '세부 포지션 · 롤 · xG' : '직관 포지션 · 핵심 전력') + '</span>' +
      '<span class="sq-org">' + S.formation + ' · 조직력 <em>' + chemistry() + '</em> · 전력 <em>' + teamPower() + '</em></span>' +
      '</div>' +
      /* v123 — 주급 칩은 첫 줄에서 내려 둘째 줄(팀컬러 바 오른쪽)에 앉힌다.
         호진님 제보: "주급을 한칸내려 전력이 안보여" — 첫 줄은 포메이션·조직력·전력만 쓰고,
         주급이 자리를 다투지 않게 해 '전력 XX' 가 … 로 잘리지 않는다. */
      '<div class="sq-tcrow">' + tcBarHTML() +
      '<span class="sq-wage" data-wage="' + wb + '" title="리그 라운드가 돌 때마다 1군 ' + wageSquad().length + '명의 주급이 빠져나갑니다">주급 <em>-' + fmt(wb) + '</em></span>' +
      '</div>' +
      '<div class="pitch sq-pitch" id="pitch-squad">' +
      '<canvas id="pitch-bg"></canvas>' + toks + '</div>' +
      '<div class="sq-bench"><span class="sqb-lbl">벤치 ' + bench.length + '/' + BENCH_SIZE + '</span>' + benchHTML + '</div>' +
      '</div>' +

      '<aside class="sq-right">' +
      '<div class="mgr-wrap" data-act="mgrmodal">' + managerHTML('strip') + '<span class="mgr-strip-btn" data-act="mgrmodal">감독실 · 상세 ›</span></div>' +
      paneTabs +
      '<div class="sq-pane-body" data-pane="' + paneKey + '">' + paneBody + '</div>' +
      '</aside></div>';

    drawPitchBG();
    placePitchPlayers();
    /* v121 — 글꼴·번역(i18n)이 한 박자 늦게 바뀌면 이름 폭이 달라져 다시 겹칠 수 있다.
       제자리(data-u·v)는 그대로 두고 한 박자·200ms 뒤에 한 번씩 더 앉힌다(멱등). */
    global.requestAnimationFrame(function () { placePitchPlayers(); });
    global.setTimeout(function () { placePitchPlayers(); }, 200);
    paintEmblems(box);
    /* v114b — 긴 번역(영어 등)에서 칸 내용이 넘칠 때만 아래쪽을 부드럽게 페이드해
       '반쯤 잘린 카드'처럼 보이지 않게 한다 (한국어는 스크롤 0이라 페이드 없음) */
    var paneBox = box.querySelector('.sq-pane-body');
    if (paneBox) {
      global.requestAnimationFrame(function () {
        if (paneBox.isConnected) { paneBox.classList.toggle('can-scroll', paneBox.scrollHeight > paneBox.clientHeight + 1); }
      });
    }
  }

  function drawPitchBG() {
    var cv = document.getElementById('pitch-bg');
    if (!cv) { return; }
    var wrap = cv.parentNode;
    var w = wrap.clientWidth || 360;
    var h = wrap.clientHeight || 240;
    /* 레이아웃 전(탭 숨김·회전 직후)에는 높이가 0으로 잡힌다 — 그대로 그리면
       투영이 찌그러지므로 다음 프레임에 다시 그린다 */
    if (wrap.clientHeight < 24 && !cv.getAttribute('data-wait')) {
      cv.setAttribute('data-wait', '1');
      global.requestAnimationFrame(function () { if (document.getElementById('pitch-bg') === cv) { drawPitchBG(); placePitchPlayers(); } });
      return;
    }
    cv.removeAttribute('data-wait');
    var dpr = Math.min(2, global.devicePixelRatio || 1);
    cv.width = Math.round(w * dpr);
    cv.height = Math.round(h * dpr);
    var g = cv.getContext('2d');
    if (!g) { return; }
    g.setTransform(dpr, 0, 0, dpr, 0, 0);
    pitchBox = { x: 0, y: 0, w: w, h: h };
    DS.Art.drawPitch(g, w, h, { landscape: true, crowd: false, proj: DS.Art.PROJ });
  }

  /* 전술판 가로 투영 — 경기 피치와 같은 원근을 쓴다 */
  function sqPt(u, v) {
    var P = DS.Art.PROJ;
    var l = pitchBox.x + pitchBox.w * (P.farL + (P.nearL - P.farL) * v);
    var r = pitchBox.x + pitchBox.w * (P.farR + (P.nearR - P.farR) * v);
    var y = pitchBox.y + pitchBox.h * (P.farY + (P.nearY - P.farY) * (0.52 * v + 0.48 * v * v));
    return { x: l + u * (r - l), y: y, s: P.s0 + (P.s1 - P.s0) * v };
  }

  /* ═════════ v121 — 전술판 토큰 겹침 해소 (호진님 제보) ═════════
     제보: 마이팀 5-3-2W 에서 MF 3~4명이 한 줄에 몰려 **옆 선수 얼굴과 MF 배지가 가려진다**.
     원인: 토큰은 화면 px 크기(얼굴 32px + 이름 + 배지 ≈ 47×43)가 고정인데,
     투영 좌표(sqPt)는 피치가 낮은 가로 화면(457×193)에서 안쪽·중앙 선수를
     20~30px 안쪽에 몰아 놓는다 — 두 선수가 반 칸씩만 벌어져도 얼굴이 겹친다.
     해결: 좌표(포메이션 모양)는 그대로 두고 **화면에 놓인 뒤** 겹친 쌍만 서로 밀어낸다.
       ① 겹친 두 토큰을 '겹침이 작은 축'으로 반씩 민다(완화 90회)
       ② 매 반복마다 제자리(anchor)로 2% 당겨 모양이 흐트러지지 않게 한다
       ③ 피치 밖으로 나가지 않게 클램프
       ④ 그래도 남으면 토큰 배율만 0.94 → 0.88 로 줄여 한 번 더(얼굴·배지는 그대로 읽힌다)
     결과는 left/top px + scale 로 굳는다(리사이즈마다 다시 계산). */
  var SQ_TOK_W = 47, SQ_TOK_H = 43;      /* scale 1 기준 토큰의 '보이는 상자' 기본값(측정 실패 시) */
  function sqTokenBoxes(list, w, h, q) {
    var i, j, it, a, b, dx, dy, ox, oy, gap = 2.5, moved = 0;
    var pos = [], n = list.length, hw, hh;
    for (i = 0; i < n; i++) {
      /* ax·ay = 제자리(anchor) · sw·sh = 이 토큰의 실제 보이는 상자 크기
         ox·oy = 그 상자의 중심이 토큰 중심에서 벗어난 정도(배지가 오른쪽 위로 튀어나온다) */
      pos.push({ x: list[i].x, y: list[i].y, ax: list[i].x, ay: list[i].y,
        s: list[i].s * q, sw: list[i].w * q, sh: list[i].h * q,
        ox: list[i].ox * q, oy: list[i].oy * q });
    }
    /* 토큰 중심을 잔디(원근 사다리꼴) 안으로 되돌린다.
       그냥 상자 안으로만 클램프하면 비켜 선 토큰이 잔디 밖 어두운 테두리로 나가 붕 뜬다.
       sqPt 의 역변환(v 는 y 의 2차식, u 는 그 높이의 좌우 폭 비율)으로 (u,v) 를 구해 0~1 로 자른다. */
    function clampTo(p) {
      var P = DS.Art.PROJ, A = (P.nearY - P.farY) * 0.48, B = (P.nearY - P.farY) * 0.52, C, disc, v, l, r, u;
      p.x = clamp(p.x, 2, Math.max(2, w - 2));
      p.y = clamp(p.y, 2, Math.max(2, h - 2));
      C = P.farY - p.y / h;
      disc = B * B - 4 * A * C;
      v = disc >= 0 ? ((-B + Math.sqrt(disc)) / (2 * A)) : 0;
      v = clamp(v, 0, 1);
      l = w * (P.farL + (P.nearL - P.farL) * v);
      r = w * (P.farR + (P.nearR - P.farR) * v);
      u = r > l ? clamp((p.x - l) / (r - l), 0, 1) : 0.5;
      p.x = l + u * (r - l);
      p.y = h * (P.farY + (P.nearY - P.farY) * (0.52 * v + 0.48 * v * v));
    }
    for (it = 0; it < 160; it++) {
      moved = 0;
      for (i = 0; i < n; i++) {
        for (j = i + 1; j < n; j++) {
          a = pos[i]; b = pos[j];
          hw = (a.sw + b.sw) / 2 + gap;
          hh = (a.sh + b.sh) / 2 + gap;
          dx = (b.x + b.ox) - (a.x + a.ox); dy = (b.y + b.oy) - (a.y + a.oy);
          ox = hw - Math.abs(dx); oy = hh - Math.abs(dy);
          if (ox <= 0 || oy <= 0) { continue; }
          if (ox < oy) {
            if (dx === 0) { dx = (i % 2 ? 1 : -1) * 0.5; }     /* 정확히 겹쳤을 때만 임의 방향 */
            var sx = (dx >= 0 ? 1 : -1) * ox * 0.26;
            a.x -= sx; b.x += sx;
          } else {
            if (dy === 0) { dy = (i % 2 ? 1 : -1) * 0.5; }
            var sy = (dy >= 0 ? 1 : -1) * oy * 0.26;
            a.y -= sy; b.y += sy;
          }
          moved++;
        }
      }
      for (i = 0; i < n; i++) {
        a = pos[i];
        a.x += (a.ax - a.x) * 0.012;
        a.y += (a.ay - a.y) * 0.012;
        clampTo(a);
      }
      if (!moved) { break; }
    }
    /* ② 남은 겹침은 '전체 겹침 면적 줄이기'로 마무리 — 한 명씩 제자리 근처를 훑으며
       전체 겹침 면적이 가장 작아지는 자리로 옮긴다. 면적은 단조 감소하므로 반드시 끝난다.
       (완화만으로는 피치 가장자리·중앙에 몰린 3~4명이 몇 px 씩 붙어 남는다) */
    var ang, rad, k, ox2, oy2, area, bestArea, bx2, by2, round, movedR;
    function pairArea(a, b) {
      var px = (a.sw + b.sw) / 2 + gap - Math.abs((b.x + b.ox) - (a.x + a.ox));
      var py = (a.sh + b.sh) / 2 + gap - Math.abs((b.y + b.oy) - (a.y + a.oy));
      return (px > 0 && py > 0) ? px * py : 0;
    }
    function totalArea() {
      var t = 0, m, o;
      for (m = 0; m < n; m++) { for (o = m + 1; o < n; o++) { t += pairArea(pos[m], pos[o]); } }
      return t;
    }
    for (round = 0; round < 8; round++) {
      movedR = 0;
      for (i = 0; i < n; i++) {
        bestArea = totalArea();
        if (!bestArea) { break; }
        bx2 = pos[i].x; by2 = pos[i].y;
        for (rad = 2.5; rad <= 30; rad += 2.5) {
          for (ang = 0; ang < 16; ang++) {
            pos[i].x = pos[i].ax + Math.cos(ang * Math.PI / 8) * rad;
            pos[i].y = pos[i].ay + Math.sin(ang * Math.PI / 8) * rad;
            clampTo(pos[i]);
            area = totalArea();
            if (area < bestArea - 0.5) { bestArea = area; bx2 = pos[i].x; by2 = pos[i].y; }
          }
        }
        pos[i].x = bx2; pos[i].y = by2;
        if (bx2 !== pos[i].ax) { movedR++; }
      }
      if (!movedR) { break; }
    }
    /* 남은 겹침 수 */
    var left = 0;
    for (i = 0; i < n; i++) {
      for (j = i + 1; j < n; j++) {
        a = pos[i]; b = pos[j];
        if (Math.abs((b.x + b.ox) - (a.x + a.ox)) < (a.sw + b.sw) / 2 + gap - 1 &&
            Math.abs((b.y + b.oy) - (a.y + a.oy)) < (a.sh + b.sh) / 2 + gap - 1) { left++; }
      }
    }
    return { pos: pos, left: left };
  }
  /* 토큰의 '보이는 상자' — 얼굴 원 · 이름표 · 포지션 배지를 모두 감싼 합집합.
     중심은 토큰 중심에서의 오프셋(cx·cy)으로 돌려준다(배지가 오른쪽 위로 튀어나온다). */
  function sqVisibleBox(el, pr) {
    var kids = el.querySelectorAll('.ring, .nm, .rl'), i, r, x0 = 1e9, y0 = 1e9, x1 = -1e9, y1 = -1e9, tr;
    for (i = 0; i < kids.length; i++) {
      r = kids[i].getBoundingClientRect();
      if (!r.width || !r.height) { continue; }
      x0 = Math.min(x0, r.left); y0 = Math.min(y0, r.top);
      x1 = Math.max(x1, r.right); y1 = Math.max(y1, r.bottom);
    }
    if (x0 > x1) { return null; }
    tr = el.getBoundingClientRect();
    return { w: x1 - x0, h: y1 - y0,
      cx: (x0 + x1) / 2 - (tr.left + tr.width / 2), cy: (y0 + y1) / 2 - (tr.top + tr.height / 2) };
  }
  function placePitchPlayers() {
    var dots = document.querySelectorAll('#pitch-squad .tok');
    var pitch = document.getElementById('pitch-squad');
    var i, u, v, pt, du, dv, list = [], res, qs = [1, 0.95, 0.9, 0.86, 0.82], qi, rr, pr;
    if (!pitch) { return; }
    pr = pitch.getBoundingClientRect();
    for (i = 0; i < dots.length; i++) {
      du = dots[i].getAttribute('data-u');
      dv = dots[i].getAttribute('data-v');
      if (du === null || dv === null) {
        /* v21 이전 마크업 폴백 — 이때만 %로 읽고 곧바로 정규화 값으로 고정한다 */
        u = parseFloat(dots[i].style.left) / 100;
        v = parseFloat(dots[i].style.top) / 100;
        if (isNaN(u) || isNaN(v)) { continue; }
        dots[i].setAttribute('data-u', u);
        dots[i].setAttribute('data-v', v);
      } else {
        u = parseFloat(du);
        v = parseFloat(dv);
      }
      if (isNaN(u) || isNaN(v)) { continue; }
      pt = sqPt(u, v);
      dots[i].style.left = pt.x.toFixed(1) + 'px';
      dots[i].style.top = pt.y.toFixed(1) + 'px';
      dots[i].style.transform = 'translate(-50%,-50%) scale(' + (0.82 + (pt.s - 0.85) * 0.85).toFixed(2) + ')';
      list.push({ el: dots[i], x: pt.x, y: pt.y, s: 0.82 + (pt.s - 0.85) * 0.85,
        w: SQ_TOK_W, h: SQ_TOK_H, ox: 0, oy: 0 });
    }
    if (!list.length) { return; }
    /* ① 제자리에 놓고 ② 실제 보이는 상자(얼굴+이름+배지)를 재서 ③ 겹친 것만 민다 */
    if (pr.width >= 40) {
      for (i = 0; i < list.length; i++) {
        rr = sqVisibleBox(list[i].el, pr);
        if (rr) {
          /* 토큰에는 transform scale 이 걸려 있으므로 배율을 되돌려 scale 1 기준으로 잰다 */
          list[i].w = Math.max(SQ_TOK_W * 0.7, rr.w / list[i].s);
          list[i].h = Math.max(SQ_TOK_H * 0.7, rr.h / list[i].s);
          list[i].ox = rr.cx / list[i].s;
          list[i].oy = rr.cy / list[i].s;
        }
      }
    }
    res = null;
    for (qi = 0; qi < qs.length; qi++) {
      res = sqTokenBoxes(list, pitchBox.w || 360, pitchBox.h || 240, qs[qi]);
      if (!res.left) { break; }
    }
    for (i = 0; i < list.length; i++) {
      list[i].el.style.left = res.pos[i].x.toFixed(1) + 'px';
      list[i].el.style.top = res.pos[i].y.toFixed(1) + 'px';
      list[i].el.style.transform = 'translate(-50%,-50%) scale(' + res.pos[i].s.toFixed(2) + ')';
    }
  }

  /* ═════════════════  클럽 ═════════════════ */
  function facEffect(fac, lv) { return fac.effect(lv); }
  function facValue(key) {
    var fac = DS.facilityOf(key);
    return fac ? facEffect(fac, facLv(key)) : 0;
  }

  /* ═════════════════  v25 — 팀 체력 · 무료 휴식  ═════════════════
     경기마다 체력이 빠지고(v98 — 승 -5~8 · 무 -9~12 · 패 -13~16), 회복은 라운드당 1회 무료 휴식과 유료 드링크뿐이다.
     체력이 게이트 미만이면 킥오프가 막히고, 그때는 조용한 토스트 대신 회복 선택 모달을 연다.

     v88 — 체력이 실제 '관리'가 되게 조정(호진님 승인 · 진단 보고서 P1):
       · 드링크 600 → 1,200 (수입 대비 1.5%라 매 라운드 눌러도 부담이 없었다)
       · 무료 휴식 +7 → +4 (한 번 눌러 게이트를 넘겨 주지 않게)
       · 게이트 25 → 40 (체력을 방치하면 실제로 경기가 막히게)
       · 폼 계수 하한 0.84 → 0.78 (match.js formOf) — 저체력 페널티가 더 아프게

     v103 — 호진님 지시 "체력 게이트 완화(비싼 드링크를 안 사고 무료 휴식·광고로 버티는 선택지)":
       게이트 40 → 30. 드링크 가격(1,200)과 효과(+20)는 **그대로** 둔다.
       게이트가 30이면 체력 26~29 에서도 무료 휴식(+4)만으로 문턱을 넘을 수 있어,
       드링크를 사지 않고 로테이션·광고 회복으로 한두 라운드 더 버티는 선택이 생긴다. */
  var COND_GATE = 30;
  var REST_GAIN = 4;
  var DRINK_PRICE = 1200;       /* 체력 드링크 1회 가격(체력 +20) */
  var COND_WARN = 55;
  var pendingStart = null;

  /* ═════════════════  v106 — 선수 개인 체력(S.condition 대체)  ═════════════════
     팀 공용 숫자 하나(S.condition)를 각 선수의 p.cond(0~100)로 나누었다.
       · 경기에 뛴 선발·교체만 체력이 줄고, 벤치에서 쉬운 선수는 경기 뒤 자동 회복(+16)
       · S.condition 은 '선발 11명 평균' — 킥오프 게이트(30)·xG·폼 곡선이 읽는 값은 그대로다
       · 드링크(1,200원 · +20)와 무료 휴식(+4)은 전원에게 적용되고, 드링크는 지친 선수(40 미만)에게 +5 더
       · 옛 세이브: p.cond 가 없으면 그 세이브의 S.condition 을 그대로 나눠 준다(진행 보존) */
  function condOf(p) {
    if (!p) { return 80; }
    if (typeof p.cond !== 'number' || !isFinite(p.cond)) {
      p.cond = clamp(typeof S.condition === 'number' ? S.condition : 100, 12, 100);
    }
    p.cond = clamp(Math.round(p.cond), 8, 100);
    return p.cond;
  }
  function setCond(p, v) {
    if (!p) { return; }
    p.cond = clamp(Math.round(v), 8, 100);
  }
  /* 전원(1군 18명)에게 같은 증감 — 무료 휴식·드링크·라운드 회복 이벤트가 쓴다 */
  function teamCond(delta, opt) {
    var i, p, d = Math.round(delta || 0);
    for (i = 0; i < S.squad.length; i++) {
      p = S.squad[i];
      var add = d;
      if (opt && opt.tiredBonus && condOf(p) < (opt.tiredBelow || 40) && d > 0) { add += opt.tiredBonus; }
      setCond(p, condOf(p) + add);
    }
    syncTeamCond();
    return S.condition;
  }
  /* S.condition = 선발 11명 평균 — 킥오프 게이트와 엔진 폼 곡선이 읽는 값 */
  function syncTeamCond() {
    var st = starters(), i, sum = 0, n = 0;
    for (i = 0; i < st.length; i++) { if (st[i]) { sum += condOf(st[i]); n += 1; } }
    if (!n) { return S.condition; }
    S.condition = clamp(Math.round(sum / n), 12, 100);
    return S.condition;
  }
  function condClass(v) { return v >= 60 ? 'hi' : (v >= 30 ? 'mid' : 'lo'); }
  function condBarInner(v) {
    return '<i class="' + condClass(v) + '" style="width:' + clamp(Math.round(v), 0, 100) + '%"></i>';
  }
  /* 선수 카드·토큰·명부 공용 — 초록(60+)/노랑(30~59)/빨강(30 미만) */
  function condPipHTML(p, cls) {
    if (!p) { return ''; }
    var v = condOf(p);
    return '<span class="stam ' + (cls || 'cond-stam') + ' ' + condClass(v) + '" title="체력 ' + v + ' / 100">' +
      condBarInner(v) + '</span>';
  }
  function tiredPlayers(limit) {
    var list = S.squad.slice().sort(function (a, b) { return condOf(a) - condOf(b); });
    return limit ? list.slice(0, limit) : list;
  }
  function tiredCount() {
    var i, n = 0;
    for (i = 0; i < S.squad.length; i++) { if (condOf(S.squad[i]) < DS.V106.tiredAt) { n += 1; } }
    return n;
  }
  /* v113 — 경기 중 실시간 선발 11명 평균 체력/지친 선수.
     예전에는 교체창이 라커룸 값(S.condition = 경기 전 컨디션)을 보여 줘서 "68분에 100"처럼 어긋났다.
     수석코치 추천서(adviceState.onPitch[].stam)와 같은 엔진 값을 쓰므로 두 화면의 숫자가 맞는다. */
  function livePitch() {
    try {
      if (DS.Match && DS.Match.running && DS.Match.adviceState) {
        var a = DS.Match.adviceState();
        if (a && a.onPitch && a.onPitch.length) { return a.onPitch; }
      }
    } catch (eLP) { /* 경기 밖이면 라커룸 값으로 */ }
    return null;
  }
  function liveSquadAvg() {
    var list = livePitch(), s = 0, n = 0, i;
    if (!list) { return S.condition; }
    for (i = 0; i < list.length; i++) { if (list[i]) { s += list[i].stam; n += 1; } }
    return n ? Math.round(s / n) : S.condition;
  }
  function liveTiredCount() {
    var list = livePitch(), n = 0, i;
    if (!list) { return tiredCount(); }
    for (i = 0; i < list.length; i++) { if (list[i] && list[i].stam < DS.V106.tiredAt) { n += 1; } }
    return n;
  }
  /* v106 — 사기 대신: 1군 전원의 폼(단기 집중력·감각)을 ±N */
  function teamForm(delta, why) {
    var i, n = 0;
    for (i = 0; i < S.squad.length; i++) {
      if (!S.squad[i]) { continue; }
      DS.formShift(S.squad[i], delta, why);
      n += 1;
    }
    return n;
  }

  /* v88 — 무료 휴식은 +4. 다만 체력이 게이트 미만이고 **드링크를 살 돈도 없을 때**만
     게이트를 넘길 만큼 더 회복시킨다(자금 0 + 게이트 미달 = 라운드 진행 불가 소프트락 방지).
     돈이 있으면 휴식(+4)만으로는 게이트를 못 넘으므로 드링크를 사야 한다 — 그게 관리 압박. */
  function restGainNow() {
    var secb = DS.secretaryFx(secCur()).rest || 0;
    var base = REST_GAIN + secb;
    if (S.condition >= COND_GATE) { return base; }
    if (S.money >= DRINK_PRICE) { return base; }
    return Math.max(base, COND_GATE - S.condition + 2);
  }

  function restAvailable() { return S.restRound !== S.round; }
  function restTeam() {
    if (!restAvailable()) {
      toast('이번 라운드 휴식은 이미 사용했습니다. 다음 라운드에 다시 쓸 수 있습니다.');
      return false;
    }
    if (S.condition >= 100 && tiredCount() === 0) { toast('전원 체력이 이미 최상입니다.'); return false; }
    var before = S.condition, gain = restGainNow();
    teamCond(gain);                       /* v106 — 1군 전원이 각자 +N */
    S.restRound = S.round;
    save();
    renderAll();
    toast('팀 휴식 · 전원 체력 +' + gain + ' (선발 평균 ' + before + ' → ' + S.condition + ' · 라운드당 1회)');
    return true;
  }

  /* v106 — 체력 모달: 팀 평균 + 지친 선수 명단(개인 체력바) */
  function condTiredRowsHTML(limit) {
    var list = tiredPlayers(limit || 4), i, p, rows = '';
    for (i = 0; i < list.length; i++) {
      p = list[i];
      var v = condOf(p);
      rows += '<div class="ct-row"><span class="ct-nm">' +
        (S.lineup.indexOf(p.id) >= 0 ? '<b class="ct-xi">선발</b> ' : '') + esc(shortName(p.name)) +
        ' <em>' + p.pos + '</em></span>' + condPipHTML(p, 'cond-tired') +
        '<b class="ct-v ' + condClass(v) + '">' + v + '</b></div>';
    }
    return rows;
  }
  function conditionModalHTML(inClub) {
    var canStart = !!pendingStart && S.condition >= COND_GATE;
    return '<div class="condbox">' +
      '<div class="cond-row"><span>선발 평균 체력</span><b class="' + (S.condition < COND_WARN ? 'coral' : 'lime') + '">' + S.condition + '</b>' +
      '<span class="tiny muted" style="margin-left:auto">지친 선수 ' + tiredCount() + '명</span></div>' +
      '<div class="cond-bar"><i class="' + (S.condition < COND_WARN ? 'low' : '') + '" style="width:' + clamp(S.condition, 0, 100) + '%"></i></div>' +
      '<div class="ct-list">' + condTiredRowsHTML(4) + '</div>' +
      '<div class="tiny muted" style="margin:6px 0 8px">경기에 뛴 선수만 체력이 줄고, <b>벤치에서 쉰 선수는 다음 경기 전에 +' + DS.V106.benchRecover + '</b> 회복합니다. 경기 후 ' + condCostText() + ' · 메디컬룸 +' + facValue('medical') +
      ' · 무료 휴식 ' + (restAvailable() ? '가능' : '사용함') + ' · 킥오프 게이트 ' + COND_GATE + '</div>' +
      '<button class="btn primary wide" data-act="condrest" ' + (restAvailable() ? '' : 'disabled') + '>팀 휴식 · 무료 (전원 체력 +' + restGainNow() + ')</button>' +
      '<button class="btn dark wide" style="margin-top:5px" data-act="conddrink" ' + (S.money < DRINK_PRICE ? 'disabled' : '') + '>체력 드링크 · ' + fmt(DRINK_PRICE) + ' (전원 +' + DS.V106.drinkGain + ', 지친 선수 +' + (DS.V106.drinkGain + DS.V106.drinkTiredBonus) + ')</button>' +
      (adRewardLeft('cond') > 0 ? '<button class="btn dark wide" style="margin-top:5px" data-act="adcond">📺 광고 보고 회복 +' + DS.V106.drinkGain + ' (' + adRewardLeft('cond') + '/3)</button>' : '') +
      (pendingStart ? '<button class="btn ' + (canStart ? 'primary' : 'ghost') + ' wide" style="margin-top:5px" data-act="condgo" ' + (canStart ? '' : 'disabled') + '>' +
        (canStart ? '이 체력으로 킥오프' : '선발 평균 ' + COND_GATE + ' 이상이어야 킥오프할 수 있습니다') + '</button>' : '') +
      '</div>';
  }

  function openConditionModal(kind, opt) {
    pendingStart = { kind: kind, opt: opt || {} };
    setSheet('선발 평균 체력 ' + S.condition + ' — 회복하고 킥오프', conditionModalHTML(), 'narrow');
  }

  /* ═════════════════  유소년 아카데미 (v21) ═════════════════
     U-18 후보를 발굴해 포지션·롤을 지정해 키우고, 1군 승격이나 이적시장 매각으로 연결한다. */
  var YOUTH_SIZE = 3;
  var YOUTH_REROLL = 700;
  /* v54 — 한 시즌 유소년 1군 승격은 **최대 1명**(MVP 승격식 + 수동 승격 합산).
     유저 지시: "유소년이 1년에 3명씩 뽑히면 10년이면 30명이라는 얘긴데, 그러면 이적 시장이
     필요 없어지지 않나?". 유소년은 원석·자금줄, 이적시장은 즉시전력·자리 땜뻵으로 역할을 나눈다.
     v114 — 장기 밸런스: 1명 → 2명. 36세 은퇴 제안·38세 강제 은퇴로 자리가 비는 만큼
     세대교체가 한 시즌에 끝나지 않게 하려면 승격 통로를 하나 더 열어야 했다(15시즌 실측: 정원 18 고착). */
  var YOUTH_PROMO_MAX = 2;
  var YOUTH_GRAD_AGE = 21;          /* 이 나이를 넘긴 유소년은 시즌 시작에 자동 매각(졸업) */
  var youthSel = { id: null, pos: null };

  function ensureYouth() {
    if (!S.youth) { S.youth = { intake: [], intakeRound: -1, coachTarget: null, coachPos: null, promoted: 0, promoN: 0, promoSeason: 0, gradLog: [] }; }
    var y = S.youth;
    if (!y.intake) { y.intake = []; }
    if (typeof y.promoN !== 'number') { y.promoN = 0; }
    if (typeof y.promoSeason !== 'number') { y.promoSeason = 0; }
    if (!Array.isArray(y.gradLog)) { y.gradLog = []; }
    if (!Array.isArray(y.gradAsk)) { y.gradAsk = []; }   /* v56 — 졸업 결정 대기 */
    /* v28 — 유망주는 '한 시즌 3명 고정'.
       시즌이 바뀔 때(또는 첫 초기화)만 졸업 처리 뒤 3명까지 채우고,
       같은 시즌 안에서는 매각·승격으로 빈자리가 생겨도 절대 다시 채우지 않는다(무한 매각 파밍 방지).
       v54 — 예전에는 20세 초과 유망주를 **보상 없이 삭제**했다. 이제는 OVR에 비례한
       이적료를 받고 자동 매각(졸업)해 구단 자금이 된다 — 유소년이 자금줄이 되는 고리. */
    if (typeof y.season !== 'number' || y.season !== S.season) {
      var keep = [], grads = [], k;
      for (k = 0; k < y.intake.length; k++) {
        if ((y.intake[k].age || 16) < YOUTH_GRAD_AGE) { keep.push(y.intake[k]); } else { grads.push(y.intake[k]); }
      }
      y.intake = keep;
      y.season = S.season;
      y.promoN = 0;
      y.promoSeason = S.season;
      if (S.reserve && S.reserve.ids) {
        S.reserve.ids = S.reserve.ids.filter(function (id) { return keep.some(function (q) { return q.id === id; }); });
      }
      if (grads.length) { youthGraduateAsk(y, grads); }   /* v56 — 자동 매각 대신 유저가 결정 */
      /* v46 — 새로 채워지는 유망주는 곧바로 U-18 2군 출전 등록(다음 라운드부터 출전).
         남아 있던 유망주(keep)는 손대지 않으므로 유저가 '대기'로 돌린 선택은 유지된다.
         v56 — 졸업 결정 대기 중이면 3명 보충을 미룬다(잔류/매각을 정한 뒤 그 자리를 채운다). */
      var freshY = [];
      if (!y.gradAsk.length) {
        while (y.intake.length < YOUTH_SIZE) {
          var newcomer = applyYouthBonus(DS.makeYouthProspect({}));
          y.intake.push(newcomer);
          freshY.push(newcomer);
        }
        /* v100b — 새 유망주 얼굴도 리그 전체와 겹치지 않게 */
        if (freshY.length) {
          DS.assignGlobalUniquePics(freshY, faceUsedPics({ skipList: freshY }));
        }
        autoReserveProspects(freshY, '아카데미 입단');
      }
    }
    if (!youthSel.id || !y.intake.some(function (q) { return q.id === youthSel.id; })) {
      youthSel.id = y.intake.length ? y.intake[0].id : null;
      youthSel.pos = y.intake.length ? y.intake[0].pos : null;
    }
    return y;
  }
  /* v42 — 새 유소년에게 코치·아카데미·스폰서·감독 스킬의 잠재 보정을 얹는다
     v99 ⑤ — 보너스는 **기본 추첨 등급의 잠재 구간 안에서만** 오른다.
     호진님: "한 시즌 돌면 레전드 다 챙김" — 전에는 +4~8만 받아도 금 85~88이 89를 넘어
     등급이 레전드로 승격됐다. 이제 은 ≤84 · 금 ≤88 · 원더키드 ≤92 로 막혀서
     레전드는 기본 추첨 5%(잠재 89~92)에서만 나온다. 등급·잠재·별 표기 불일치도 생기지 않는다. */
  function applyYouthBonus(p, forceBonus) {
    if (!p) { return p; }
    var bonus = (typeof forceBonus === 'number') ? forceBonus : youthPotBonus();
    var base = (typeof p.pot === 'number') ? p.pot : 70;
    var tier = DS.youthPotTier(base);          /* 보너스 전(추첨 원본) 구간 */
    if (bonus > 0) {
      var cap = (tier && typeof tier.max === 'number') ? tier.max : 94;
      p.pot = clamp(base + bonus, 20, Math.min(94, cap));
      p.rarity = DS.youthRarityForPot(p.pot);
      p.potTier = DS.youthPotTier(p.pot).key;
    }
    ensureV42Player(p);
    return p;
  }
  function youthById(id) {
    var y = S.youth;
    if (!y || !y.intake) { return null; }
    for (var i = 0; i < y.intake.length; i++) { if (y.intake[i].id === id) { return y.intake[i]; } }
    return null;
  }
  /* v88 — 유소년 코칭 420 → 900 (경제 긴축 · 유소년 육성에도 값이 붙게).
     잠재 범위(79~92 · 레전드 5%)는 호진님 지시대로 그대로 둔다. */
  function youthCost(p) { return 900 + (p ? (p.level || 0) * 90 : 0); }

  /* ── v54 — 유소년 승격 제한(시즌 1명) · 졸업 자동 매각 ── */
  function youthPromoUsed() {
    var y = ensureYouth();
    if (y.promoSeason !== S.season) { return 0; }
    return y.promoN || 0;
  }
  function youthPromoLeft() { return Math.max(0, YOUTH_PROMO_MAX - youthPromoUsed()); }
  function youthPromoMark() {
    var y = ensureYouth();
    if (y.promoSeason !== S.season) { y.promoSeason = S.season; y.promoN = 0; }
    y.promoN = (y.promoN || 0) + 1;
  }
  /* 졸업 이적료 — v84: 0원. 아카데미 유망주는 매각해도 돈이 되지 않는다(방출만).
     (함수는 옛 호출부·세이브 표기 호환용으로 남긴다) */
  function youthGraduateFee(p) {
    return 0;
  }
  function youthGraduate(list, silent) {
    var y = ensureYouth(), i, p, fee, total = 0, names = [];
    if (!S.log) { S.log = []; }
    for (i = 0; i < list.length; i++) {
      p = list[i];
      if (!p) { continue; }
      fee = youthGraduateFee(p);        /* v84 — 항상 0 */
      total += fee;
      names.push(p.name + '(' + DS.ratingOf(p) + ')');
      y.gradLog.unshift({ s: S.season, name: p.name, pos: p.pos, ovr: DS.ratingOf(p), pot: p.pot || 0, fee: fee });
    }
    if (y.gradLog.length > 12) { y.gradLog.length = 12; }
    /* v84 — 졸업(방출)은 자금을 만들지 않는다. 기록·명단 정리만 한다. */
    S.money += total;
    if (S.transfer) { S.transfer.sold = (S.transfer.sold || 0) + list.length; }
    y.gradSeason = S.season;
    S.log.push('S' + S.season + ' 유소년 졸업 방출 ' + list.length + '명 (이적료 없음) — ' + names.join(', '));
    /* 시즌 시작 팝업은 다음 렌더에서 한 번만 — 토스트만으로 놓치기 쉬워서 */
    S.gradNotice = { season: S.season, n: list.length, fee: total, names: names.slice(0, 3) };
    if (!silent) { toast('🎓 유소년 ' + list.length + '명 졸업 — 아카데미 방출 (이적료 없음)'); }
    return total;
  }

  /* ═════════════════  v56 — 유소년 졸업 결정 (자동 매각 → 시즌 끝 선택)  ═════════════════
     호진님 지시: "무조건 매각할건지. 매각하고 새로 유소년을 받을건지 시즌 끝나고 결정" /
                  "유소년에서 계속 키워야 하니까"
     · 2군 잔류 : 아카데미에 그대로 남아 다음 시즌에도 U-18·2군에서 계속 육성(이후 1군 승격 가능)
     · 매각 & 새 유소년 : 졸업 이적료를 받고 자리를 비워 새 유소년(은 등급 이상)을 충원 */
  function youthGradList() {
    var y = ensureYouth();
    if (!Array.isArray(y.gradAsk)) { y.gradAsk = []; }
    return y.gradAsk;
  }
  function youthGradPending() { return youthGradList().length; }
  function youthGraduateAsk(y, list) {
    var i, p;
    if (!Array.isArray(y.gradAsk)) { y.gradAsk = []; }
    for (i = 0; i < list.length; i++) {
      p = list[i];
      if (!p || !p.id) { continue; }
      if (y.gradAsk.some(function (q) { return q.id === p.id; })) { continue; }
      p.gradAskSeason = S.season;
      y.gradAsk.push(p);
    }
    if (!S.log) { S.log = []; }
    if (list.length) {
      S.log.push('S' + S.season + ' 유소년 졸업 대상 ' + list.length + '명 — 2군 잔류 / 매각 결정 대기');
      toast('🎓 유소년 ' + list.length + '명이 21세가 되었습니다 · 클럽 > 유소년에서 잔류/매각을 정하세요');
    }
  }
  function youthGradFind(id) {
    var l = youthGradList(), i;
    for (i = 0; i < l.length; i++) { if (l[i].id === id) { return { p: l[i], i: i }; } }
    return null;
  }
  /* 아카데미 정원(3명) 보충 — 결정 대기가 남아 있으면 미룬다 */
  function fillYouthSlots() {
    var y = ensureYouth(), fresh = [];
    if (y.gradAsk && y.gradAsk.length) { return fresh; }
    while (y.intake.length < YOUTH_SIZE) {
      var np = applyYouthBonus(DS.makeYouthProspect({}));
      y.intake.push(np);
      fresh.push(np);
    }
    if (fresh.length) { autoReserveProspects(fresh, '아카데미 입단'); }
    return fresh;
  }
  function youthGradFee(p) { return youthGraduateFee(p); }
  function doYouthGradKeep(id) {
    var y = ensureYouth(), hit = youthGradFind(id), p = hit ? hit.p : null;
    if (!p) { toast('졸업 대상 선수를 찾을 수 없습니다.'); return; }
    y.gradAsk.splice(hit.i, 1);
    p.gradKeep = (p.gradKeep || 0) + 1;
    p.gradSeason = S.season;
    y.intake.push(p);
    autoReserveProspects([p], '졸업 2군 잔류');
    if (!S.log) { S.log = []; }
    S.log.push('S' + S.season + ' 유소년 ' + p.name + ' (' + DS.ratingOf(p) + ') 2군 잔류 — 계속 육성');
    fillYouthSlots();
    save();
    renderClub();
    toast('🎓 ' + p.name + ' 2군 잔류 — ' + (p.age || YOUTH_GRAD_AGE) + '세, 아카데미에서 계속 키웁니다');
    openYouthGrad();
  }
  function doYouthGradSell(id) {
    var y = ensureYouth(), hit = youthGradFind(id), p = hit ? hit.p : null;
    if (!p) { toast('졸업 대상 선수를 찾을 수 없습니다.'); return; }
    y.gradAsk.splice(hit.i, 1);
    var fee = youthGraduate([p], true);
    if (!S.log) { S.log = []; }
    S.log.push('S' + S.season + ' 유소년 ' + p.name + ' 졸업 방출 (이적료 없음)');
    var fresh = fillYouthSlots();
    save();
    renderClub();
    toast('🎓 ' + p.name + ' 아카데미 방출 (이적료 없음)' + (fresh.length ? ' · 새 유소년 ' + fresh[0].name + ' 입단' : ''));
    openYouthGrad();
  }
  /* 졸업 결정 모달 — 선수별 2군 잔류 / 매각 & 새 유소년 */
  function youthGradHTML() {
    var list = youthGradList(), i, p, rows = '';
    for (i = 0; i < list.length; i++) {
      p = list[i];
      rows += '<div class="yg-row">' +
        '<div class="yg-who"><b>' + esc(p.name) + '</b>' +
        '<span>' + (p.pos || '') + ' · ' + (p.age || YOUTH_GRAD_AGE) + '세 · OVR ' + DS.ratingOf(p) + ' · 잠재 ' + (p.pot || 0) + '</span></div>' +
        '<div class="yg-fee"><span class="tiny muted">방출</span><b>이적료 없음</b></div>' +
        '<div class="yg-btns">' +
        '<button class="btn sm" data-act="ygrad" data-k="keep" data-id="' + esc(p.id) + '">2군 잔류 · 계속 키우기</button>' +
        '<button class="btn primary sm" data-act="ygrad" data-k="sell" data-id="' + esc(p.id) + '">방출 &amp; 새 유소년</button>' +
        '</div></div>';
    }
    return rows;
  }
  function openYouthGrad() {
    var list = youthGradList();
    if (!list.length) { closeModal(); return false; }
    var y = ensureYouth();
    setSheet('🎓 유소년 졸업 결정 <span>' + list.length + '명 · S' + S.season + '</span>',
      '<div class="yg-lead">21세가 된 유망주입니다. <b>2군 잔류</b>는 아카데미에 남겨 다음 시즌에도 계속 육성하고(이후 1군 승격 가능), ' +
      '<b>방출 &amp; 새 유소년</b>은 이적료 없이 자리를 비우고 새 유소년(은 등급 이상)을 받습니다 (유망주는 매각해도 돈이 되지 않습니다).</div>' +
      '<div class="yg-list">' + youthGradHTML() + '</div>' +
      '<div class="yg-foot tiny muted">시즌 ' + YOUTH_PROMO_MAX + '명 1군 승격 제한 · 이번 시즌 승격 ' + youthPromoUsed() + '/' + YOUTH_PROMO_MAX +
      ' · 아카데미 ' + y.intake.length + '/' + YOUTH_SIZE + '명 · 결정하지 않으면 다음 시즌에 다시 물어봅니다.</div>', 'ygrad');
    return true;
  }

  function doYouthReroll() {
    /* v28 — 시즌당 3명 고정을 지키기 위해 '남아 있는 유망주 수'만큼만 새로 뽑는다.
       이미 매각·승격으로 빠진 자리는 다시 생기지 않는다. */
    var y = ensureYouth(), n = y.intake.length;
    if (!n) { toast('이번 시즌 유망주를 모두 승격·매각했습니다. 다음 시즌에 새 유망주가 입단합니다.'); return; }
    if (S.money < YOUTH_REROLL) { toast('자금이 부족합니다.'); return; }
    S.money -= YOUTH_REROLL;
    y.intake = [];
    for (var i = 0; i < n; i++) { y.intake.push(DS.makeYouthProspect({})); }
    if (S.reserve && S.reserve.ids) {
      S.reserve.ids = S.reserve.ids.filter(function (id) { return y.intake.some(function (q) { return q.id === id; }); });
    }
    /* v46 — 새로 뽑은 후보 전원을 2군 출전 등록(리롤은 유망주를 통째로 바꾸는 동작) */
    autoReserveProspects(y.intake, '유망주 리롤');
    youthSel.id = y.intake[0].id;
    youthSel.pos = y.intake[0].pos;
    save();
    renderClub();
    toast('새 유소년 후보 ' + n + '명을 불러왔습니다.');
  }

  function doYouthCoach() {
    var y = ensureYouth(), p = youthById(youthSel.id);
    if (!p) { toast('선수를 고르세요.'); return; }
    var pos = youthSel.pos || p.pos;
    var cost = youthCost(p);
    if (S.money < cost) { toast('자금이 부족합니다.'); return; }
    S.money -= cost;
    /* 포지션 목표 코칭 — 해당 포지션 적성을 끌어올리고, 적성이 충분하면 포지션을 전환 */
    p.apt = p.apt || {};
    p.apt[pos] = clamp((p.apt[pos] || 1) + 2 + Math.floor(Math.random() * 2), 1, 9);
    var w = DS.POS[pos].w;
    var keys = ['s', 't', 'p'], best = 's', i;
    for (i = 1; i < keys.length; i++) { if ((w[keys[i]] || 0) > (w[best] || 0)) { best = keys[i]; } }
    if (chance(0.7)) { DS.growSoft(p, best, 0.34); }
    if (chance(0.35)) { p.set.cap = clamp((p.set.cap || 1) + 1, 1, 10); }
    var yMult = (1 + skillFx().youthExp) * ((S.v42.deal && S.v42.deal.key === 'youth') ? 1.15 : 1) * coachTrainMult(p);
    /* v107 — 비서 서브(유소년 성장) */
    if (DS.V107) { yMult *= (1 + secSubV('youth')); }
    p.exp = (p.exp || 0) + Math.round(120 * DS.trainMultOf(p) * yMult);
    if (p.exp >= DS.expToNext(p.level || 0) && !DS.atPotCap(p)) {
      p.exp -= DS.expToNext(p.level || 0);
      p.level = (p.level || 0) + 1;
      /* v54 — 레벨업 보상(특화 세부 스탯 · 마일스톤) */
      if (DS.levelBonusApply) { DS.levelBonusApply(p, p.level); }
    }
    if (p.pos !== pos && (p.apt[pos] || 0) >= 7 && chance(0.6)) {
      p.pos = pos;
      p.playType = DS.playTypeFor(p);
    }
    p.stats = DS.statSheet(p);
    save();
    renderClub();
    toast(p.name + ' 코칭 완료 · 목표 ' + pos + (p.pos === pos ? ' (포지션 전환)' : ''));
  }

  function doYouthPromote(id) {
    var y = ensureYouth(), p = youthById(id || youthSel.id);
    if (!p) { return; }
    /* v54 — 한 시즌 1명 제한 (MVP 승격식 포함) */
    if (youthPromoLeft() <= 0) {
      toast('이번 시즌 유소년 1군 승격 ' + YOUTH_PROMO_MAX + '명을 이미 썼습니다. 다음 시즌에 다시 승격할 수 있어요. (남은 승격 0/' + YOUTH_PROMO_MAX + ')');
      return;
    }
    /* v44 — 정원 18/18 이면 바로 방출 대상을 고르는 화면으로 (승격까지 한 번에) */
    if (squadFull()) { openSquadFullSheet({ kind: 'youth', id: p.id }); return; }
    p.youth = false;
    /* v23 — 유소년 출신 표식을 남긴다. 1군에서도 경기 EXP ×2.2를 계속 받는다. */
    p.originYouth = true;
    /* v84 — 승격 시즌 표식: 유망주를 무료로 1군에 올린 뒤 곧바로 현금화하는 우회를 막는다 */
    p.promoSeason = S.season;
    /* v88 — 한 번도 육성하지 않은 유망주(레벨·경험·출전 0)는 승격 시에도 시작 OVR 55~62로 맞춘다.
       (코칭으로 키운 유망주는 그 성장을 그대로 인정 — '키워 쓰는 맛'은 유지) */
    if (!(p.level || 0) && !(p.exp || 0) && !(p.apps || 0)) { DS.capYouthStartOvr(p); }
    p.pot = DS.fitPot(p, p.pot || Math.min(95, Math.max(60, DS.ratingOf(p) + 10)));
    S.squad.push(p);
    EXTRA[p.id] = p;
    S.dex.players[p.name] = 1;
    y.intake = y.intake.filter(function (q) { return q.id !== p.id; });
    if (S.reserve && S.reserve.ids) {
      S.reserve.ids = S.reserve.ids.filter(function (q) { return q !== p.id; });
    }
    y.promoted = (y.promoted || 0) + 1;
    youthPromoMark();
    S.bench = autoBench(S.squad, S.lineup);
    save();
    renderAll();
    toast(p.name + ' 1군 승격! (Lv.' + (p.level || 0) + ' · OVR ' + DS.ratingOf(p) + ') · 이번 시즌 승격 ' + youthPromoUsed() + '/' + YOUTH_PROMO_MAX);
  }

  /* v84 — 아카데미 유망주는 **돈이 되지 않는다**.
     호진님 지시: "유망주를 돈벌이로 못 쓰게 해줘." 슬롯을 비우거나 새 유망주를 받기 위한
     '방출(이적료 없음)'만 남긴다. (v83까지는 marketValue×0.8을 즉시 현금화할 수 있었다) */
  function youthSellBlocked(p) {
    return !!(p && p.originYouth && p.promoSeason === S.season);
  }
  function doYouthSell(id) {
    var y = ensureYouth(), p = youthById(id || youthSel.id);
    if (!p) { return; }
    var fee = 0;
    y.intake = y.intake.filter(function (q) { return q.id !== p.id; });
    /* v28 — 팔린 유망주의 2군 등록도 함께 정리하고, 빈자리는 다시 채우지 않는다(시즌당 3명 고정). */
    if (S.reserve && S.reserve.ids) {
      S.reserve.ids = S.reserve.ids.filter(function (q) { return q !== p.id; });
    }
    if (youthSel.id === p.id) {
      youthSel.id = y.intake.length ? y.intake[0].id : null;
      youthSel.pos = y.intake.length ? y.intake[0].pos : null;
    }
    S.log.push('S' + S.season + ' 아카데미 ' + p.name + ' 방출 (이적료 없음)');
    save();
    renderAll();
    toast('🎒 ' + p.name + ' 아카데미 방출 — 이적료 없음' + (y.intake.length ? '' : ' · 이번 시즌 유망주 소진'));
  }

  /* ═════════════════  v23 — 2군 리그 (아카데미 유망주 출전) ═════════════════
     리그 라운드를 한 경기 치를 때마다 2군도 같은 라운드를 한 번 치른다.
     출전 등록한 아카데미 유망주는 상대 구단 2군과 경기해 평점·골·도움·EXP를 받는다. */
  function ensureReserve() {
    if (!S.reserve || !S.reserve.ids) { S.reserve = { ids: [], log: [], last: null, played: 0 }; }
    if (!S.reserve.log) { S.reserve.log = []; }
    if (typeof S.reserve.played !== 'number') { S.reserve.played = 0; }
    if (typeof S.reserve.autoReg !== 'number') { S.reserve.autoReg = 0; }
    return S.reserve;
  }
  function reserveList() {
    var y = ensureYouth(), r = ensureReserve(), out = [], i;
    for (i = 0; i < y.intake.length; i++) {
      if (r.ids.indexOf(y.intake[i].id) >= 0) { out.push(y.intake[i]); }
    }
    return out;
  }
  function isReserve(id) { return ensureReserve().ids.indexOf(id) >= 0; }

  /* ── v46 — 유망주 자동 2군 출전 등록 ─────────────────────
     아카데미에 새로 들어온 유망주가 유저의 버튼 없이 시즌 내내 0경기로 노는 문제를 없앤다.
     · 여기로 넘어오는 것은 '방금 생성·영입된 선수' 목록뿐이다 — 유저가 직접 '대기'로
       돌린(youthreserve OFF) 선수는 이 목록에 없으므로 다시 켜지지 않는다.
     · reserve.autoReg 를 1로 남겨, 옛 세이브 1회성 보정(load)을 두 번 하지 않는다. */
  function autoReserveProspects(list, why) {
    var r = ensureReserve(), added = 0, i, id;
    r.autoReg = 1;
    if (!list || !list.length) { return 0; }
    for (i = 0; i < list.length; i++) {
      id = list[i] && list[i].id;
      if (!id || r.ids.indexOf(id) >= 0) { continue; }
      r.ids.push(id); added++;
    }
    if (added) {
      if (!S.log) { S.log = []; }
      S.log.push('S' + S.season + ' 유소년 ' + added + '명 U-18 자동 출전 등록 (' + (why || '입단') + ')');
    }
    return added;
  }

  function doYouthReserve(id) {
    var y = ensureYouth(), r = ensureReserve();
    var p = youthById(id || youthSel.id);
    if (!p) { toast('선수를 고르세요.'); return; }
    var at = r.ids.indexOf(p.id), on;
    if (at >= 0) { r.ids.splice(at, 1); on = false; } else { r.ids.push(p.id); on = true; }
    save();
    renderClub();
    toast(p.name + (on ? ' 2군 출전 등록 — 리그 라운드마다 함께 뛰어요.' : ' 2군 대기로 돌렸습니다.'));
  }

  /* 상대 2군 — v44부터는 U-18 아카데미 리그의 다음 상대와 붙는다(순위표·득점 순위가 한 리그로 묶임) */
  function reserveOpponent() {
    var L = reserveLeague(), r = ensureReserve(), others = [], i;
    for (i = 0; i < L.teams.length; i++) { if (!L.teams[i].me) { others.push(L.teams[i]); } }
    if (!others.length) {
      var pool = divTeams(S.division), t0 = pool[0];
      return { id: t0 ? t0.id : 'ac', name: t0 ? t0.name : '아카데미', short: t0 ? t0.short : 'AC', strength: 50 };
    }
    var t = others[(S.round + r.played) % others.length];
    return { id: t.id, name: t.name, short: t.short, strength: t.strength };
  }

  function playReserveRound() {
    var list = reserveList(), r = ensureReserve();
    if (!list.length) { return null; }
    var opp = reserveOpponent();
    var res = DS.reserveMatch(list, opp, mgr(), {});
    r.played++;
    var entry = {
      season: S.season, round: S.round, oppId: opp.id, oppName: opp.short || opp.name,
      oppStrength: opp.strength, gf: res.gf, ga: res.ga, power: res.power,
      rows: res.rows.map(function (x) {
        return {
          id: x.id, name: x.name, pos: x.pos, rating: x.rating, goals: x.goals, assists: x.assists,
          exp: x.exp, levels: x.levels, level: x.level, ovrFrom: x.ovrFrom, ovrTo: x.ovrTo
        };
      })
    };
    r.last = entry;
    r.log.unshift(entry);
    if (r.log.length > 8) { r.log.pop(); }
    /* v44 — U-18 순위표·득점 순위 반영 */
    var L = reserveLeague(), meRow = reserveRowOf(L, 'me'), i;
    if (meRow) {
      meRow.p++; meRow.gf += entry.gf; meRow.ga += entry.ga;
      if (entry.gf > entry.ga) { meRow.w++; meRow.pts += 3; }
      else if (entry.gf < entry.ga) { meRow.l++; }
      else { meRow.d++; meRow.pts++; }
    }
    for (i = 0; i < entry.rows.length; i++) { addReserveScorer(L, entry.rows[i]); }
    simAcademyRound(L);
    entry.spot = reserveSpotText();
    return entry;
  }

  function reserveHTML() {
    var r = ensureReserve(), y = ensureYouth(), i, p, on, chips = '', rows = '', log = '', last = r.last;
    for (i = 0; i < y.intake.length; i++) {
      p = y.intake[i];
      on = r.ids.indexOf(p.id) >= 0;
      chips += '<button class="rvp' + (on ? ' on' : '') + '" data-act="youthreserve" data-id="' + p.id + '">' +
        '<span class="rvp-n">' + (on ? '▶ ' : '') + esc(shortName(p.name)) + '</span>' +
        '<span class="rvp-o">' + DS.ratingOf(p) + '</span></button>';
    }
    if (!chips) { chips = '<span class="tiny muted">아카데미 유망주가 없습니다.</span>'; }
    if (last) {
      for (i = 0; i < last.rows.length; i++) {
        var x = last.rows[i];
        if (!x || !x.name) { continue; }
        rows += '<div class="rl-row' + (x.levels ? ' up' : '') + '">' +
          '<span class="rl-nm">' + tierDot(x) + ' ' + esc(shortName(x.name)) + '<em>' + x.pos + '</em></span>' +
          '<span class="rl-rt">' + x.rating.toFixed(1) + '</span>' +
          '<span class="rl-g">' + (x.goals ? x.goals + '골' : '') + (x.assists ? ' ' + x.assists + '도움' : '') + (x.goals || x.assists ? '' : '—') + '</span>' +
          '<span class="rl-ex">+' + x.exp + '</span>' +
          '<span class="rl-ov">' + x.ovrFrom + '→' + x.ovrTo + '</span>' +
          (x.levels ? '<span class="rl-up">LV.' + x.level + ' ▲' + x.levels + '</span>' : '<span class="rl-lv">Lv.' + x.level + '</span>') +
          '</div>';
      }
    } else {
      rows = '<div class="tiny muted">' + (r.ids.length
        ? '다음 리그 라운드에서 2군 경기가 자동으로 치러집니다.'
        : '유망주를 2군 출전으로 올리면 리그 라운드마다 2군 경기를 치릅니다.') + '</div>';
    }
    /* v25 — 같은 라운드 로그가 두 번 쌓이거나 상대명이 빈 줄은 걸러낸다 */
    var seenLog = {}, shown = 0;
    for (i = 0; i < r.log.length && shown < 4; i++) {
      var L = r.log[i];
      if (!L || !L.oppName) { continue; }
      var lgKey = L.season + '|' + L.round + '|' + L.oppName;
      if (seenLog[lgKey]) { continue; }
      seenLog[lgKey] = 1;
      shown++;
      log += '<span class="rlg">S' + L.season + ' ' + L.round + 'R · ' + esc(L.oppName) + ' <b>' + L.gf + ':' + L.ga + '</b></span>';
    }
    /* v44 — 지난 U-18 경기의 유망주 활약 하이라이트(최고 평점) */
    var hl = '';
    if (last && last.rows && last.rows.length) {
      var top = null;
      for (i = 0; i < last.rows.length; i++) {
        var rr = last.rows[i];
        if (!rr || !rr.name) { continue; }
        if (!top || (rr.rating || 0) > (top.rating || 0)) { top = rr; }
      }
      if (top) {
        hl = '<div class="rl-hl">⭐ ' + esc(shortName(top.name)) + ' 평점 ' + (top.rating || 0).toFixed(1) +
          (top.goals ? ' · ' + top.goals + '골' : '') + (top.assists ? ' · ' + top.assists + '도움' : '') +
          (top.levels ? ' · Lv.+' + top.levels : '') + ' — 이번 라운드 최고 활약</div>';
      }
    }
    return '<div class="card">' +
      '<div class="card-head"><b>U-18 2군 리그</b><span class="meta">리그 라운드마다 1경기 · 출전 ' + r.ids.length + '명</span></div>' +
      '<div class="rvp-wrap">' + chips + '</div>' +
      (last ? '<div class="rl-head"><span>최근 U-18 경기</span><b>vs ' + esc(last.oppName) + '</b>' +
        '<span class="rl-sc">' + last.gf + ' : ' + last.ga + '</span>' +
        '<em>' + last.round + 'R</em></div>' : '') +
      hl +
      '<div class="rl-rows">' + rows + '</div>' +
      (log ? '<div class="rl-log">' + log + '</div>' : '') +
      '</div>';
  }

  function youthStars(p) {
    /* v24 — 잠재 구간 70~92를 티어와 1:1로: 70~78 ★2 · 79~84 ★3 · 85~88 ★4 · 89~92 ★5
       v26c — 잠재 구간과 등급(동/은/금/레전드)을 나란히 보여 준다. 예전엔 등급과 잠재가
       따로 굴러 '동인데 잠재 84'가 나왔고, 이제 잠재를 먼저 뽑아 그 구간의 등급을 단다. */
    var pot = (p && typeof p.pot === 'number') ? p.pot : 70;
    var n = pot >= 89 ? 5 : (pot >= 85 ? 4 : (pot >= 79 ? 3 : 2));
    var rk = (p && p.rarity && DS.RARITY[p.rarity]) ? p.rarity : 'dong';
    var r = DS.RARITY[rk];
    return stars(n) + '<span class="tiny muted"> 잠재 ' + pot + '</span>' +
      '<span class="pot-tag" style="color:' + r.color + ';border-color:' + r.color + '55">' + r.name + '</span>';
  }

  function youthHTML() {
    var y = ensureYouth(), i, p, cards = '', sel = youthById(youthSel.id);
    var rv = ensureReserve();
    for (i = 0; i < y.intake.length; i++) {
      p = y.intake[i];
      var inRv = rv.ids.indexOf(p.id) >= 0;
      cards += '<div class="yth-wrap"><button class="yth' + (youthSel.id === p.id ? ' on' : '') + '" data-act="youthpick" data-id="' + p.id + '">' +
        '<span class="ph"><img src="' + DS.Art.headSrc(p) + '" alt=""></span>' +
        '<span class="nm">' + tierDot(p) + ' ' + esc(shortName(p.name)) + (inRv ? '<em class="yth-rv">2군</em>' : '') + '</span>' +
        '<span class="mt">' + posBadge(p.pos) + '<span class="chip">' + p.age + '세</span>' + lockChip(p) + '</span>' +
        '<span class="mt">' + footChip(p) + '<span class="ov">' + DS.ratingOf(p) + '</span></span>' +
        '<span class="pot">' + youthStars(p) + '</span>' +
        '<span class="yth-mat">' + DS.matureText(p) + '</span></button>' +
        '<button class="pinfo" data-act="player" data-id="' + p.id + '" aria-label="' + esc(p.name) + ' 상세">ⓘ</button></div>';
    }
    if (!cards) { cards = '<div class="tiny muted yth-none">이번 시즌 유망주 모두 승격/매각 완료 — 다음 시즌에 새 유망주가 입단합니다.</div>'; }

    var posChips = '', keys = DS.POS_LIST, j;
    for (j = 0; j < keys.length; j++) {
      posChips += '<button class="pc' + ((youthSel.pos || (sel && sel.pos)) === keys[j] ? ' on' : '') + '" data-act="youthpos" data-k="' + keys[j] + '">' + keys[j] + '</button>';
    }
    var aptLine = '';
    if (sel) {
      var bestApt = '', bv = -1, k;
      for (k in sel.apt) { if (sel.apt.hasOwnProperty(k) && sel.apt[k] > bv) { bv = sel.apt[k]; bestApt = k; } }
      var stage = DS.ageStage(sel.age);
      aptLine = '<div class="tiny muted" style="margin-top:3px">주 적성 ' + bestApt + ' ' + bv + '/9 · 롤 적성 ' +
        ((DS.rolesFor(sel.pos).length) ? DS.rolesFor(sel.pos)[0].name : '—') + ' · OVR ' + DS.ratingOf(sel) + ' / 잠재 ' + (sel.pot || 0) +
        (DS.youthPotTier ? ' (' + DS.youthPotTier(sel.pot || 70).name + ')' : '') + '</div>' +
        '<div class="tiny" style="margin-top:2px"><span class="age-badge" style="color:' + stage.color + ';border-color:' + stage.color + '55">' + stage.name + '</span>' +
        '<span class="age-badge youth">유망주 ×' + DS.YOUTH_EXP_MULT.toFixed(1) + '</span>' +
        '<span class="age-badge mat" style="color:#2a6b97;border-color:#2a6b9755">' + DS.matureText(sel) + '</span>' +
        '<span class="tiny muted">2군 1경기 +' + Math.round((DS.RESERVE_EXP_BASE + 30) * 1.15 * DS.RESERVE_KIND_MULT * DS.YOUTH_EXP_MULT * stage.expMult * (DS.growthOf(mgr()).youthMult || 1)) + ' 내외 · 유소년 배율은 21세까지</span></div>';
    }
    var cost = sel ? youthCost(sel) : 0;
    var inRes = sel ? (ensureReserve().ids.indexOf(sel.id) >= 0) : false;
    var pLeft = youthPromoLeft(), pUsed = youthPromoUsed();
    var gradRows = '', gl = y.gradLog || [], gi;
    for (gi = 0; gi < gl.length && gi < 3; gi++) {
      gradRows += '<div class="yth-grad-row"><b>' + esc(gl[gi].name) + '</b>' +
        '<span>' + gl[gi].pos + ' · OVR ' + gl[gi].ovr + ' · 잠재 ' + gl[gi].pot + '</span>' +
        '<em>' + fmt(gl[gi].fee) + '</em></div>';
    }
    var gradBox = '<div class="yth-grad"><div class="yth-grad-h">🎓 졸업 결정 기록 <span>' +
      '21세 유망주는 시즌 시작에 2군 잔류 / 매각을 직접 고릅니다 — 매각하면 OVR·잠재에 비례한 이적료, 잔류하면 계속 육성</span></div>' +
      (gradRows || '<div class="tiny muted">아직 졸업 기록이 없습니다.</div>') + '</div>';
    /* v56 — 졸업 결정 대기 카드(자동 매각 대신 선택) */
    var pend = youthGradList(), pendBox = '';
    if (pend.length) {
      var pendNames = [];
      for (var pj = 0; pj < pend.length; pj++) { pendNames.push(pend[pj].name + '(' + DS.ratingOf(pend[pj]) + ')'); }
      pendBox = '<div class="yth-grad ask"><div class="yth-grad-h">🎓 졸업 결정 대기 <b>' + pend.length + '명</b>' +
        '<span>' + esc(pendNames.slice(0, 3).join(', ')) + (pend.length > 3 ? ' 외' : '') +
        ' — 21세, 2군에 남겨 계속 키우거나 매각하고 새 유소년을 받을 수 있습니다</span></div>' +
        '<button class="btn primary sm" data-act="ygradopen">졸업 결정하기 · ' + pend.length + '명</button></div>';
    }

    return '<div class="card span2">' +
      '<div class="card-head"><b>유소년 아카데미</b><span class="meta">U-18 · ' + y.intake.length + '명 · 시즌 ' + S.season + ' · 승격 ' + pUsed + '/' + YOUTH_PROMO_MAX + '</span></div>' +
      '<div class="youth-grid">' + cards + '</div>' +
      '<div class="tiny muted" style="margin-top:3px">한 시즌 3명 고정 · <b>은 등급 이상</b>만 입단 · 매각·승격한 자리는 다음 시즌 시작에 ' + YOUTH_SIZE + '명까지 보충됩니다.' +
      (y.intake.length < YOUTH_SIZE ? ' (지금 ' + y.intake.length + '명 — 다음 시즌에 ' + (YOUTH_SIZE - y.intake.length) + '명 충원 예정)' : '') + '</div>' +
      '<div class="youth-coach"><span class="tiny muted" style="flex:0 0 auto">포지션 목표</span><div class="pcwrap">' + posChips + '</div></div>' +
      aptLine +
      '<div class="row" style="gap:4px;margin-top:5px;flex-wrap:wrap">' +
      '<button class="btn primary sm" data-act="youthcoach" ' + (!sel || S.money < cost ? 'disabled' : '') + '>코칭 · ' + fmt(cost) + '</button>' +
      '<button class="btn ' + (inRes ? 'primary' : 'dark') + ' sm" data-act="youthreserve" data-id="' + (sel ? sel.id : '') + '" ' + (!sel ? 'disabled' : '') + '>' +
      (inRes ? '2군 출전중' : '2군 출전') + '</button>' +
      '<button class="btn dark sm" data-act="youthpromote" ' + (!sel || pLeft <= 0 ? 'disabled' : '') + '>' +
      (pLeft > 0 ? '1군 승격 (' + pLeft + '명 남음)' : '승격 마감 ' + pUsed + '/' + YOUTH_PROMO_MAX) + '</button>' +
      '<button class="btn ghost sm" data-act="youthsell" ' + (!sel ? 'disabled' : '') + '>아카데미 방출 (이적료 없음)</button>' +
      '<button class="btn ghost sm" data-act="youthreroll" ' + (S.money < YOUTH_REROLL || !y.intake.length ? 'disabled' : '') + '>새 후보 · ' + fmt(YOUTH_REROLL) + '</button>' +
      '</div>' + pendBox + gradBox + '</div>';
  }

  /* 시즌 전환 때 나이를 먹으며 피지컬이 빠진 선수 — 클럽 화면에 간단히 알린다 */
  /* v80 — 노화·노련미 리포트 본문(카드 없이). 기록 탭 '세대교체' 카드에 합쳐 쓴다. */
  function ageNoticeBody() {
    var list = S.ageNotices || [], i, rows = '';
    for (i = 0; i < list.length; i++) {
      rows += '<div class="rl-row"><span class="rl-nm">' + esc(list[i].name) + '</span>' +
        '<span class="rl-rt">' + list[i].ovrFrom + '→' + list[i].ovrTo + '</span>' +
        '<span class="rl-g">' + esc(list[i].text || list[i].lost) + '</span></div>';
    }
    if (!rows) {
      return '<div class="tiny muted" style="padding:3px 0">이번 시즌 노화 대상이 없습니다. 30세가 되면 스피드·파워·지구력이 빠지고 짝수 나이마다 노련미 각성(패스·시야·자리선정)이 쌓입니다.</div>';
    }
    return '<div class="rl-rows">' + rows + '</div>' +
      '<div class="tiny muted" style="margin-top:3px">주력·체력·피지컬은 나이만큼 빠지고, 패스·시야·자리선정은 남습니다. 후반 60분 조커로 쓰면 체력 부족을 메웁니다.</div>';
  }
  function ageNoticeHTML() {
    return '<div class="card"><div class="card-head"><b>노화 · 노련미 리포트</b><span class="meta">S' + S.season + ' · 30세 이상</span></div>' +
      ageNoticeBody() + '</div>';
  }

  var clubRoleOpen = false;
  function paintStaffs(root) {
    var list = (root || document).querySelectorAll('canvas[data-staff]'), i;
    for (i = 0; i < list.length; i++) {
      DS.Art.paintStaff(list[i], list[i].getAttribute('data-staff'));
    }
  }

  function playerOptions(sel) {
    var list = S.squad.slice().sort(function (a, b) { return DS.ratingOf(b) - DS.ratingOf(a); });
    var s = '', i;
    for (i = 0; i < list.length; i++) {
      s += '<option value="' + list[i].id + '"' + (list[i].id === sel ? ' selected' : '') + '>' +
        '[' + (DS.RARITY[list[i].rarity] ? DS.RARITY[list[i].rarity].name : '동') + '] ' +
        esc(list[i].name) + ' · ' + list[i].pos + ' ' + DS.ratingOf(list[i]) + '</option>';
    }
    return s;
  }

  /* ═════════════════  상점 ═════════════════ */
  function rollScout() {
    S.scoutCandidates = [];
    var i;
    var taken = S.squad.slice();
    /* v15 — 30회 천장: 마일리지가 30에 도달하면 다음 스페셜 후보 1장은 레전드 100% 확정 */
    var pity = S.scoutPity || 0;
    var guaranteed = pity >= 30;
    /* v107 — 스카우트 비서(서브): 후보 1명 추가 */
    var extra = DS.V107 ? Math.max(0, Math.round(secSubV('scout'))) : 0;
    for (i = 0; i < 4 + extra; i++) {
      var rarity = DS.pickRarity('special');
      if (i === 0 && guaranteed) { rarity = 'legend'; }
      var p = DS.makePlayer({ rarity: rarity });
      if (i === 0 && guaranteed) { p.guaranteed = true; }
      /* v80 — 수석 스카우터: 유망주 발견 보너스(후보 잠재 +1씩) */
      DS.fitPot(p, Math.min(95, DS.ratingOf(p) + 10 + staffOf('scout').length));
      taken.push(p);
      S.scoutCandidates.push(p);
      EXTRA[p.id] = p;
    }
    /* v100b — 4명의 얼굴을 리그 전체(우리 선수·유소년·이적시장·상대 구단)와 겹치지 않게 배정 */
    DS.assignGlobalUniquePics(S.scoutCandidates, faceUsedPics({ skipList: S.scoutCandidates }));
  }

  /* ═════════════════  이적시장 (v21) ═════════════════
     상점의 선수 뽑기(스카우트)를 이적시장으로 갈아 끼웠다. 매물은 라운드마다 새로 올라오고,
     이적료·주급·나이·등급·포지션·롤·주발을 보고 영입한다. 내 선수도 내놓아 되팔 수 있다. */
  var MKT_SIZE = 8;
  var MKT_REROLL = 400;

  /* v87 — 이적시장 개장 기간(실제 축구 방식). 호진님: "이적시장도 매경기후 열리는게 아니라 진짜처럼?"
     → "응 1ㅡ4라운드 동안 한번열리게".
       · 여름(개막) 1~4R · 겨울(중반) 19~22R 만 개장, 그 밖(5~18R · 23~38R)은 마감.
       · 매물은 '창' 단위(시즌_여름 / 시즌_겨울)로 한 번만 올라와 그 4라운드 동안 유지된다.
       · 라운드 번호는 화면에 보이는 '지금 치르는 라운드'(S.round + 1) 기준 — 개막 R1부터 창이 열려 있다. */
  var MKT_WINDOWS = [
    { key: 'summer', name: '여름 이적시장', short: '여름', from: 1, to: 4 },
    { key: 'winter', name: '겨울 이적시장', short: '겨울', from: 19, to: 22 }
  ];
  function mktCurRound() {
    var total = (S.fixtures && S.fixtures.length) ? S.fixtures.length : 38;
    if (S.seasonOver) { return total + 1; }
    return Math.min(total, (S.round || 0) + 1);
  }
  function mktWindowAt(r) {
    var i;
    for (i = 0; i < MKT_WINDOWS.length; i++) {
      if (r >= MKT_WINDOWS[i].from && r <= MKT_WINDOWS[i].to) { return MKT_WINDOWS[i]; }
    }
    return null;
  }
  function mktWindow() { return mktWindowAt(mktCurRound()); }
  function mktOpen() { return !!mktWindow(); }
  function mktWindowKey() { var w = mktWindow(); return w ? ((S.season || 1) + '_' + w.key) : ''; }
  function mktNextInfo() {
    var cur = mktCurRound(), i, w;
    for (i = 0; i < MKT_WINDOWS.length; i++) {
      w = MKT_WINDOWS[i];
      if (cur < w.from) { return { w: w, round: w.from, d: w.from - cur, nextSeason: false }; }
    }
    return { w: MKT_WINDOWS[0], round: MKT_WINDOWS[0].from, d: 0, nextSeason: true };
  }
  function mktNextLabel() {
    var n = mktNextInfo();
    if (n.nextSeason || S.seasonOver) { return '다음 시즌 ' + n.w.name + ' ' + n.w.from + 'R 개장'; }
    return n.w.name + ' ' + n.round + 'R 개장 · D-' + Math.max(0, n.d) + '라운드';
  }
  function mktShortLabel() {
    var w = mktWindow(), n;
    if (w) { return '🟢 ' + w.short + ' 이적시장 ' + w.from + '~' + w.to + 'R 개장'; }
    n = mktNextInfo();
    return '🔒 마감 · ' + (n.nextSeason ? '다음 시즌 여름 1R' : n.w.short + ' 이적시장 ' + n.round + 'R') + ' 개장';
  }
  /* v105 (B5) — 로비 타일 한 줄(740×360 에서 126px)에 들어가는 짧은 표기.
      사탕 리포트: "740×360 이적시장 타일 '마감 · 다음 시즌 예정 …' 잘림".
      타일에서는 '마감 · 다음 시즌 1R' 만 쓰고, 자세한 창 정보는 [이적시장] 안내 줄이 말한다. */
  function mktTileLabel() {
    var w = mktWindow(), n;
    if (w) { return '🟢 ' + w.short + ' ' + w.from + '~' + w.to + 'R 개장'; }
    n = mktNextInfo();
    return '🔒 마감 · ' + (n.nextSeason ? '다음 시즌 ' + n.w.from + 'R' : n.w.short + ' ' + n.round + 'R') + ' 개장';
  }

  /* v42 — 구단 명성 [전국구] 이상이면 이적시장에 '특급 매물' 1명이 붙는다.
     잠재 82+ · 상위 패시브 1개 장착 · 이적료 15% 할인. 명성 티어가 오를수록 할인이 커진다. */
  function applySpecialListing(t) {
    var tier = repTier();
    if (tier.lv < 3) { return; }
    var i;
    for (i = 0; i < t.listings.length; i++) { if (t.listings[i] && t.listings[i].special) { return; } }
    var pool = ['clutch', 'longshot', 'poacher', 'maestro', 'wall', 'freekick'];
    var seed = (S.season || 1) * 31 + (S.round || 0) * 7;
    var p = DS.makePlayer({ rarity: 'geum' });
    DS.fitPot(p, Math.max(DS.ratingOf(p) + 6, 82));
    ensureV42Player(p);
    p.pass[0] = { k: pool[seed % pool.length], lv: 1 };
    p.age = 20 + (seed % 6);
    var discount = 0.15 + (tier.lv - 3) * 0.05;      /* 전국구 15% · 아시아 명문 20% · 세계 챔피언 25% */
    var baseFee = DS.marketValue(p);
    var fee = Math.round(baseFee * (1 - discount) / 50) * 50;
    t.listings.unshift({
      id: 'sp' + (S.season || 1) + '_' + (S.round || 0), player: p, fee: fee, wage: Math.round(DS.wageOf ? DS.wageOf(p) : 1200),
      fromName: '명성 특급 · 아시아 스카우트', special: true, discount: discount, baseFee: baseFee, negoTries: 0
    });
    S.log.push('S' + S.season + ' 이적시장 특급 매물 — ' + p.name + ' (명성 ' + tier.name + ' · ' + Math.round(discount * 100) + '% 할인)');
  }
  function ensureMarket() {
    if (!S.transfer) { S.transfer = { season: -1, round: -1, listings: [], myListings: [], sold: 0, bought: 0 }; }
    if (!S.transfer.myListings) { S.transfer.myListings = []; }
    /* v113 — 직전 협상 결과 한 줄(토스트로 사라지지 않게 매물 카드에 남긴다) */
    if (S.transfer.negLog == null) { S.transfer.negLog = null; }
    var t = S.transfer;
    /* v87 — 매물은 라운드가 아니라 '창'(시즌_여름 / 시즌_겨울)마다 한 번만 생성한다.
       마감 기간(key='')에는 새로 만들지 않고, 남아 있는 창의 매물을 그대로 둔다(잠금 표시). */
    var key = mktWindowKey();
    if (key && t.window !== key) {
      var win = mktWindow() || MKT_WINDOWS[0];
      t.listings = freshMarketListings(MKT_SIZE, (S.season || 1) * 1000 + win.from * 13 + 7, { round: win.from });
      t.window = key;
      t.season = S.season;
      t.round = S.round;
      applySpecialListing(t);
    }
    return t;
  }

  /* v87 — 리그 라운드가 끝날 때마다: 창이 열려 있을 때만 내 매물 매각 판정(55%).
     마감 기간에는 다른 구단이 데려가지 않는다. */
  function marketRoundTick() {
    if (!mktOpen()) { return; }
    ensureMarket();
    marketSellTick();
  }

  /* 내가 내놓은 선수 — 라운드가 바뀔 때 다른 구단이 데려갈 수 있다
     v25c (L6) — 매각되면 removeFromSquad가 myListings를 새 배열로 갈아 끼우므로,
     그 배열을 그대로 순회하면 인덱스가 밀려 같은 라운드 매물을 한 칸씩 건너뗄다.
     순회는 복사본으로 돌고, 살아남은 매물만 마지막에 추려 넣는다. */
  function marketSellTick() {
    var t = S.transfer, i;
    var src = (t.myListings || []).slice();
    for (i = 0; i < src.length; i++) {
      var L = src[i], p = byId(L.id);
      if (!p) { continue; }
      if (youthSellBlocked(p)) { continue; }          /* v84 — 승격 시즌 유망주 출신은 팔리지 않는다 */
      if (chance(0.55)) {
        var fee = L.fee;
        S.money += fee;
        t.sold += 1;
        removeFromSquad(p);
        S.log.push('이적시장 ' + p.name + ' 매각 ' + fmt(fee));
      }
    }
    t.myListings = (t.myListings || []).filter(function (x) { return !!byId(x.id); });
  }

  function removeFromSquad(p) {
    if (!p) { return; }
    var li = S.lineup.indexOf(p.id), bi = S.bench.indexOf(p.id), i;
    S.squad = S.squad.filter(function (x) { return x.id !== p.id; });
    if (li >= 0) { S.lineup[li] = null; }
    if (bi >= 0) { S.bench.splice(bi, 1); }
    delete EXTRA[p.id];
    var roleKeys = ['cap', 'fk', 'ck', 'pk'], lostRole = false;
    for (i = 0; i < roleKeys.length; i++) { if (S.roles[roleKeys[i]] === p.id) { S.roles[roleKeys[i]] = null; lostRole = true; } }
    if (lostRole) { autoRoles(); }
    if (S.transfer) {
      S.transfer.myListings = (S.transfer.myListings || []).filter(function (x) { return x.id !== p.id; });
    }
    /* 선발에 구멍이 생겼으면 **그 자리만** 메운다 (v98 ⑤ — 짜 둔 라인업 보존) */
    var hole = false, hi2;
    for (hi2 = 0; hi2 < S.lineup.length; hi2++) { if (!S.lineup[hi2]) { hole = true; } }
    if (hole) { S.lineup = fillHoleLineup(S.lineup, S.squad, S.formation); }
    S.bench = autoBench(S.squad, S.lineup);
  }

  function listingPlayer(L) { return L && L.player ? L.player : byId(L && L.id); }

  function doSignListing(id) {
    if (!mktOpen()) { toast('이적시장이 마감됐습니다 · ' + mktNextLabel()); return; }
    var t = ensureMarket(), i, L = null;
    for (i = 0; i < t.listings.length; i++) { if (t.listings[i].id === id) { L = t.listings[i]; } }
    if (!L) { toast('이미 마감된 매물입니다.'); return; }
    /* v44 — 거절 토스트만 띄우지 않고, 바로 방출할 선수를 고르는 화면을 열어 영입까지 잇는다 */
    if (squadFull()) { openSquadFullSheet({ kind: 'sign', id: id }); return; }
    var mktFee = marketFee(L.fee, L.fromId);
    if (S.money < mktFee) { toast('이적료가 부족합니다 (' + fmt(mktFee) + ')'); return; }
    var p = listingPlayer(L);
    S.money -= mktFee;
    t.bought += 1;
    t.listings = t.listings.filter(function (x) { return x.id !== id; });
    if (!p) { return; }
    p.exp = p.exp || 0;
    p.pot = DS.fitPot(p, p.pot || Math.min(95, Math.max(60, DS.ratingOf(p) + 6)));
    S.squad.push(p);
    EXTRA[p.id] = p;
    S.dex.players[p.name] = 1;
    S.bench = autoBench(S.squad, S.lineup);
    save();
    renderAll();
    toast(p.name + ' 영입 완료 · ' + fmt(mktFee) + ' · 주급 ' + fmt(L.wage));
  }

  /* ═══════════════════════  v99 ③ — 영입 협상(밀당)  ═══════════════════════
     호진님: "영입이 한 번에 바로 안 되고, 등급·OVR에 따라 1~2번 튕기면서
     조건을 올려 오고, 다시 협상하고 마지막에 도장 찍는 느낌으로."
     · 선수·감독 모두 같은 흐름: 제안 → 역제안(+10~20%) → (재역제안) → 도장.
     · 등급(금·레전드)이나 OVR 82+는 2회, 그 밖은 1회 튕긴다.
     · 연타로 이중 영입·이중 차감이 생기지 않게: 단계 확인 + 이적시장 매물 재확인 +
       이미 영입/선임된 대상인지 확인으로 막는다(확인은 실행 직전에 한 번 더).
     · 자금이 모자라면 버튼을 잠그고 '얼마가 모자란지'를 그 자리에서 보여 준다. */
  var negoSess = null;
  var negoBusy = false;
  var NEGO_WHY = {
    player: [
      '구단이 "이 금액으론 안 됩니다" — 이적료를 조금 더 부르고 있습니다.',
      '선수가 "이 구단 비전이 맞나" 고민하며 조건을 올려 왔습니다.',
      '다른 구단이 더 높은 금액을 제시했다며 역제안이 왔습니다.',
      '에이전트가 "주급·이적료를 조금만 더" 하며 버티고 있습니다.'
    ],
    manager: [
      '감독이 "계약 기간·대우를 더 주셔야" 하며 조건을 올려 왔습니다.',
      '감독이 구단 비전과 전력 보강 계획을 물으며 계약금을 더 요구합니다.',
      '다른 구단에서도 감독에게 손을 내밀었다며 재협상을 요청합니다.'
    ]
  };

  function negoBouncesOf(rarity, ovr) {
    if (rarity === 'legend' || rarity === 'geum' || (typeof ovr === 'number' && ovr >= 82)) { return 2; }
    return 1;
  }
  function negoRaise(fee) {
    var k = 1.10 + Math.random() * 0.10;             /* +10~20% */
    return Math.max(50, Math.round(fee * k / 50) * 50);
  }
  function negoWhy(kind, i) {
    var list = NEGO_WHY[kind] || NEGO_WHY.player;
    return list[(i || 0) % list.length];
  }
  function negoFeeOf(s) {
    if (!s) { return 0; }
    return s.kind === 'player' ? marketFee(s.fee, s.fromId) : Math.round(s.fee);
  }

  function negoStart(kind, id) {
    if (kind === 'player') {
      if (!mktOpen()) { toast('이적시장이 마감됐습니다 · ' + mktNextLabel()); return; }
      var t = ensureMarket(), i, L = null;
      for (i = 0; i < t.listings.length; i++) { if (t.listings[i].id === id) { L = t.listings[i]; } }
      if (!L) { toast('이미 마감된 매물입니다.'); return; }
      if (squadFull()) { openSquadFullSheet({ kind: 'sign', id: id }); return; }
      var p = listingPlayer(L);
      if (!p) { toast('매물 정보를 찾을 수 없습니다.'); return; }
      negoSess = { kind: 'player', id: id, stage: 'offer', base: L.fee, fee: L.fee, bump: 0,
        bounces: negoBouncesOf(p.rarity, DS.ratingOf(p)), wage: L.wage || 0,
        name: p.name, pos: p.pos, age: p.age, ovr: DS.ratingOf(p), rarity: p.rarity, why: '',
        pic: DS.Art.portraitSrc(p) };
    } else {
      var sm = DS.managerOf(id);
      if (!sm) { return; }
      if (S.managers.indexOf(sm.id) >= 0) { toast('이미 보유한 감독입니다.'); return; }
      var price = Math.round(DS.managerPrice(sm));
      negoSess = { kind: 'manager', id: id, stage: 'offer', base: price, fee: price, bump: 0,
        bounces: negoBouncesOf(sm.rarity, null), wage: 0,
        name: sm.name, pos: sm.formation, age: sm.age, ovr: null, rarity: sm.rarity, why: '',
        pic: DS.Art.managerHead(sm) };
    }
    negoRender();
  }

  function negoRender() {
    var s = negoSess;
    if (!s) { return; }
    var feeNow = negoFeeOf(s), short = S.money < feeNow, lack = feeNow - S.money;
    var rc = (DS.RARITY[s.rarity] || { name: '은', color: '#2f6f9e' });
    var head = '<div class="nego-hero">' +
      '<div class="nego-face">' + (s.pic ? '<img src="' + s.pic + '" alt="">' : '') + '</div>' +
      '<div class="nego-id"><b>' + esc(s.name) + '</b>' +
      '<span class="nego-sub">' + esc(String(s.pos || '')) + (s.age ? ' · ' + s.age + '세' : '') +
      (s.ovr != null ? ' · OVR ' + s.ovr : '') + '</span>' +
      '<span class="chip" style="background:' + rc.color + '22;color:' + rc.color + '">' + rc.name + '</span></div></div>';
    var kv = '<div class="nego-kv"><span>' + (s.kind === 'player' ? '이적료' : '계약금') + '</span><b>' + fmt(feeNow) + '</b></div>' +
      (s.kind === 'player' && s.wage ? '<div class="nego-kv"><span>주급</span><b>' + fmt(s.wage) + '</b></div>' : '') +
      '<div class="nego-kv"><span>보유 자금</span><b class="' + (short ? 'red' : '') + '">' + fmt(S.money) + '</b></div>';
    var body, cls = '';
    if (s.stage === 'offer') {
      body = head + kv +
        '<div class="nego-note">상대와 접촉합니다. 등급·OVR에 따라 <b>' + s.bounces + '번</b>의 역제안이 올 수 있습니다 ' +
        '(이적료·계약금이 10~20% 오른 조건). 재협상해서 마지막에 도장을 찍으면 영입이 확정됩니다.</div>' +
        (short ? '<div class="nego-lack">자금이 ' + fmt(lack) + ' 모자랍니다 — 먼저 선수를 내놓거나 자금을 마련하세요.</div>' : '') +
        '<div class="nego-btns"><button class="btn primary grow" data-act="negooffer"' + (short ? ' disabled' : '') + '>영입 제안</button>' +
        '<button class="btn ghost" data-act="negocancel">취소</button></div>';
    } else if (s.stage === 'counter') {
      body = head + kv +
        '<div class="nego-why">' + esc(s.why) + '</div>' +
        '<div class="nego-diff">' + (s.kind === 'player' ? '이적료' : '계약금') + ' ' + fmt(s.prev) +
        ' → <b>' + fmt(feeNow) + '</b> <em>+' + Math.round((s.fee / s.base - 1) * 100) + '%</em></div>' +
        (short ? '<div class="nego-lack">자금이 ' + fmt(lack) + ' 모자랍니다 — 이 조건은 지금 받아들일 수 없습니다.</div>' : '') +
        '<div class="nego-btns"><button class="btn primary grow" data-act="negocounter"' + (short ? ' disabled' : '') + '>재제안 · ' + fmt(feeNow) + '</button>' +
        '<button class="btn ghost" data-act="negocancel">취소</button></div>';
    } else {
      cls = 'nego-stamp-on';
      body = head + kv +
        '<div class="nego-stamp">✓ 조건 합의 — 이제 도장만 남았습니다</div>' +
        '<div class="nego-note">최종 ' + (s.kind === 'player' ? '이적료 ' : '계약금 ') + '<b>' + fmt(feeNow) + '</b>' +
        (s.kind === 'player' ? ' · 주급 ' + fmt(s.wage) : '') + '</div>' +
        (short ? '<div class="nego-lack">자금이 ' + fmt(lack) + ' 모자랍니다 — 도장을 찍을 수 없습니다.</div>' : '') +
        '<div class="nego-btns"><button class="btn primary grow" data-act="negostamp"' + (short ? ' disabled' : '') + '>도장 찍고 ' +
        (s.kind === 'player' ? '영입 확정' : '선임 확정') + '</button>' +
        '<button class="btn ghost" data-act="negocancel">취소</button></div>';
    }
    setSheet(s.kind === 'player' ? '영입 협상 · 선수' : '영입 협상 · 감독',
      '<div class="nego" data-stage="' + s.stage + '">' + body + '</div>', 'nego-sheet');
  }

  /* 렌더용 — 지금 세션의 매물 열람 객체를 찾는다(없으면 null) */
  function ensureMarketListing(id) {
    var t = S.transfer, i;
    if (!t || !t.listings) { return null; }
    for (i = 0; i < t.listings.length; i++) { if (t.listings[i].id === id) { return t.listings[i]; } }
    return null;
  }

  function negoOffer() {
    var s = negoSess;
    if (!s || s.stage !== 'offer') { return; }
    s.prev = s.fee;
    s.why = negoWhy(s.kind, 0);
    s.bump = 1;
    s.fee = negoRaise(s.base);
    s.stage = 'counter';
    negoRender();
  }

  function negoCounter() {
    var s = negoSess;
    if (!s || s.stage !== 'counter') { return; }
    if (s.bump < s.bounces) {
      s.prev = s.fee;
      s.bump += 1;
      s.why = negoWhy(s.kind, s.bump - 1);
      s.fee = negoRaise(s.fee);
      negoRender();
      return;
    }
    s.stage = 'stamp';
    negoRender();
  }

  function negoCancel() {
    var kind = negoSess ? negoSess.kind : null;
    negoSess = null; negoBusy = false;
    closeModal();
    if (kind === 'manager') { managerRoom(); }
    else { renderShop(); }
  }

  /* 마지막 도장 — 여기서만 실제로 차감한다(연타·중복 방지) */
  function negoStamp() {
    var s = negoSess;
    if (!s || s.stage !== 'stamp' || negoBusy) { return; }
    negoBusy = true;
    try {
      var fee = negoFeeOf(s);
      if (s.kind === 'player') {
        var t = ensureMarket(), i, L = null;
        for (i = 0; i < t.listings.length; i++) { if (t.listings[i].id === s.id) { L = t.listings[i]; } }
        if (!L) { toast('이미 마감된 매물입니다.'); negoSess = null; negoBusy = false; closeModal(); renderShop(); return; }
        if (squadFull()) { toast('선수단 정원이 가득했습니다 — 선수를 방출한 뒤 다시 시도하세요.'); negoBusy = false; return; }
        if (S.money < fee) { toast('이적료가 부족합니다 (' + fmt(fee) + ')'); negoBusy = false; negoRender(); return; }
        /* 확정 이적료를 매물에 반영해 두고 기존 영입 경로로 넘긴다(저장 데이터 호환) */
        L.fee = s.fee; L.negotiated = 1;
        negoSess = null;
        closeModal();
        doSignListing(s.id);
        negoBusy = false;
        return;
      }
      var sm = DS.managerOf(s.id);
      if (!sm) { negoSess = null; negoBusy = false; closeModal(); return; }
      if (S.managers.indexOf(sm.id) >= 0) { toast('이미 보유한 감독입니다.'); negoSess = null; negoBusy = false; closeModal(); managerRoom(); return; }
      if (S.money < fee) { toast('금화가 부족합니다 (' + fmt(fee) + ')'); negoBusy = false; negoRender(); return; }
      S.money -= fee;
      S.managers.push(sm.id);
      S.manager = sm.id;
      S.mgrCand = (S.mgrCand || []).filter(function (x) { return x !== sm.id; });
      /* v117 — 새 감독의 고유 3개 밖의 대형이었다면 그 감독의 대형으로 맞춘다(숙련도는 보존) */
      var mgrMoveF = ensureMgrFormation(true);
      S.log.push('S' + S.season + ' 감독 영입 — ' + sm.name + ' · 계약금 ' + fmt(fee) + ' (협상 ' + s.bump + '회)');
      save();
      negoSess = null; negoBusy = false;
      closeModal();
      renderAll();
      managerRoom();
      toast(sm.name + ' 감독 영입 · 선임 완료 · ' + fmt(fee) + (mgrMoveF ? ' · ' + S.formation + ' 로 자동 조정' : ''));
    } catch (eN) {
      negoBusy = false;
      toast('영입 처리 중 문제가 생겼습니다 — 다시 시도해 주세요.');
    }
  }

  /* v113 — 직전 협상 결과 한 줄(매물 카드에 남는다) */
  function negoLastText(g) {
    if (!g) { return ''; }
    if (g.ok) { return T('협상 성공 · 상대 요구 {a} → {b}', { a: fmt(g.need), b: fmt(g.got) }); }
    return T('협상 거절 · 상대 요구 {a} · 남은 협상 {n}회', { a: fmt(g.need), n: Math.max(0, g.left) });
  }

  function doNegotiate(id) {
    if (!mktOpen()) { toast('이적시장이 마감됐습니다 · ' + mktNextLabel()); return; }
    var t = ensureMarket(), i, L = null;
    for (i = 0; i < t.listings.length; i++) { if (t.listings[i].id === id) { L = t.listings[i]; } }
    if (!L) { return; }
    /* v25 — 실패해도 이적료를 올리지 않는다(손해만 보는 구조 제거). 대신 재시도할수록
       성공 확률이 떨어지고, 최대 3회까지 협상할 수 있다. */
    var tries = L.negoTries || 0;
    if (tries >= 3) { toast('이 매물은 협상 3회를 모두 썼습니다.'); return; }
    L.negoTries = tries + 1;
    var p = 0.68 - tries * 0.16;
    var need0 = L.fee;
    if (chance(p)) {
      var cut = 0.80 + Math.random() * 0.10;
      L.fee = Math.max(280, Math.round(L.fee * cut / 50) * 50);
      L.negotiated = 1;
      t.negLog = { id: L.id, ok: true, need: need0, got: L.fee, left: 3 - L.negoTries, round: S.round };
      toast('협상 성공! 이적료가 ' + fmt(L.fee) + ' 로 내려갔습니다.');
    } else {
      t.negLog = { id: L.id, ok: false, need: need0, got: need0, left: 3 - L.negoTries, round: S.round };
      toast('상대 구단이 거절했습니다. 이적료는 그대로입니다 · 남은 협상 ' + (3 - L.negoTries) + '회');
    }
    save();
    renderShop();
  }

  function doListPlayer(id) {
    var p = byId(id);
    if (!p) { return; }
    if (!mktOpen()) { toast('이적시장이 마감됐습니다 · ' + mktNextLabel()); return; }
    if (youthSellBlocked(p)) { toast('유망주 출신은 승격 시즌에 이적시장에 내놓을 수 없습니다 · 다음 시즌부터 가능'); return; }
    if (S.squad.length <= 12) { toast('선수단이 너무 적습니다 (최소 12명 유지).'); return; }
    var t = ensureMarket(), i;
    for (i = 0; i < t.myListings.length; i++) { if (t.myListings[i].id === id) { toast('이미 내놓은 선수입니다.'); return; } }
    t.myListings.push({ id: p.id, name: p.name, pos: p.pos, fee: DS.marketValue(p), round: S.round });
    save();
    renderShop();
    toast(p.name + '을(를) 이적시장에 내놓았습니다 · ' + fmt(DS.marketValue(p)));
  }

  function doUnlistPlayer(id) {
    var t = ensureMarket();
    t.myListings = t.myListings.filter(function (x) { return x.id !== id; });
    save();
    renderShop();
    toast('매물을 거둬들였습니다.');
  }

  function doSellNow(id) {
    var p = byId(id);
    if (!p) { return; }
    /* v84 — 유망주 출신은 승격 시즌에 팔 수 없다(무료 유망주 → 즉시 현금화 차단) */
    if (youthSellBlocked(p)) { toast('유망주 출신은 승격 시즌에 이적할 수 없습니다 · 다음 시즌부터 가능'); return; }
    if (S.squad.length <= 12) { toast('선수단이 너무 적습니다 (최소 12명 유지).'); return; }
    var fee = Math.round(DS.marketValue(p) * 0.92 / 50) * 50;
    S.money += fee;
    if (S.transfer) { S.transfer.sold += 1; }
    removeFromSquad(p);
    /* v41 — 방출도 명예의 전당 기록 대상 */
    hofAdd(p, 'S' + S.season + ' 방출', 'transfer');
    S.log.push('방출 ' + p.name + ' ' + fmt(fee));
    save();
    renderAll();
    toast(p.name + ' 즉시 방출 · ' + fmt(fee) + ' 회수');
  }

  /* v55 — 이적시장 '선수 방출 · 내놓기' 목록에 1군 선발 · 벤치 · 후보를 한눈에 표기.
     선발 11명은 초록 [선발] 뱃지 + 왼쪽 초록 띠로 강조해 실수로 방출하는 일을 줄인다.
     (판정은 세이브의 S.lineup / S.bench 그대로 — 옛 세이브도 로드 때 autoBench 로 채워진다) */
  function squadRoleOf(p) {
    if (!p) { return 'res'; }
    if (S.lineup && S.lineup.indexOf(p.id) >= 0) { return 'st'; }
    if (S.bench && S.bench.indexOf(p.id) >= 0) { return 'bn'; }
    return 'res';
  }
  var ROLE_LABEL = { st: '선발', bn: '벤치', res: '후보' };
  var ROLE_FULL = { st: '1군 선발', bn: '벤치', res: '후보 (스쿼드 외)' };
  function roleBadge(p) {
    var k = squadRoleOf(p);
    return '<span class="sl-role ' + k + '" title="' + ROLE_FULL[k] + '">' + ROLE_LABEL[k] + '</span>';
  }
  function squadRoleCounts() {
    var i, p, c = { st: 0, bn: 0, res: 0 };
    for (i = 0; i < S.squad.length; i++) { c[squadRoleOf(S.squad[i])] += 1; }
    return c;
  }

  /* v27 — 매물 갱신 주기를 화면에 명시한다. v87 — 라운드가 아니라 개장 창(1~4R · 19~22R) 단위. */
  function mktTimerHTML(t) {
    var w = mktWindow(), left = Math.max(0, t.listings ? t.listings.length : 0);
    if (w) {
      var until = Math.max(1, w.to - mktCurRound() + 1);
      return '<div class="mkt-timer open">' +
        '<span class="mt-l">⏱ 이적시장 개장</span>' +
        '<b>' + w.name + ' ' + w.from + '~' + w.to + 'R</b>' +
        '<em>이번 창 매물 ' + left + '/' + MKT_SIZE + '명 · 마감까지 ' + until + '라운드</em>' +
        '</div>';
    }
    return '<div class="mkt-timer closed">' +
      '<span class="mt-l">🔒 이적시장 마감</span>' +
      '<b>' + mktNextLabel() + '</b>' +
      '<em>영입 · 내놓기 잠금 · 스쿼드 관리·유소년 훈련은 그대로</em>' +
      '</div>';
  }

  function renderShop(hubSec) {
    var box = document.getElementById('screen-shop');
    if (!box) { return; }
    var t = ensureMarket(), i, L, p, cards = '', open = mktOpen();
    for (i = 0; i < t.listings.length; i++) {
      L = t.listings[i]; p = listingPlayer(L);
      if (!p) { continue; }
      EXTRA[p.id] = p;
      var ovr = DS.ratingOf(p), rc = rarityColor(p);
      cards += '<div class="mkt' + (L.special ? ' special' : '') + ' pclick" data-act="player" data-id="' + p.id + '" data-cmp="1" role="button" tabindex="0">' +
        '<span class="art"><img src="' + DS.Art.portraitSrc(p) + '" alt="" draggable="false"></span>' +
        '<div class="mm">' +
        '<div class="nm">' + tierDot(p) + ' ' + esc(p.name) + '<span class="pv">' + ovr + '</span></div>' +
        '<div class="mt">' + posBadge(p.pos) +
        '<span class="chip" style="background:' + rc + '22;color:' + rc + '">' + p.age + '세</span>' + footChip(p) + lockChip(p) + '</div>' +
        '<div class="mt"><span class="chip">' + (DS.roleOf(p.role) ? DS.roleOf(p.role).name : '롤 없음') + '</span>' +
        (p.pass && p.pass[0] ? '<span class="chip lime">' + DS.passiveOf(p.pass[0].k).name + '</span>' : '') +
        '<span class="from">' + esc(L.fromName) + '</span></div>' +
        (L.special ? '<div class="sp-badge">★ 명성 특급 · ' + Math.round((L.discount || 0) * 100) + '% 할인 <s>' + fmt(L.baseFee || L.fee) + '</s></div>' : '') +
        subStatLine(p) +
        '<div class="fee"><b>' + fmt(marketFee(L.fee, L.fromId)) + '</b><span>주급 ' + fmt(L.wage) + (scoutDiscount() ? ' · 스카우터 -' + Math.round(scoutDiscount() * 100) + '%' : '') +
        (DS.V109 && DS.V109.scoutK(S, L.fromId) ? ' · <b style="color:#7fd7c4">국대 인연 -20%</b>' : '') + '</span></div>' +
        '<div class="row mkt-btns">' +
        '<button class="btn primary sm" data-act="sign" data-id="' + L.id + '" ' + ((!open) ? 'disabled' : '') + '>영입</button>' +
        '<button class="btn ghost sm" data-act="nego" data-id="' + L.id + '" ' + ((!open || L.negotiated || (L.negoTries || 0) >= 3) ? 'disabled' : '') + '>' + (L.negotiated ? '협상 완료' : ((L.negoTries || 0) >= 3 ? '협상 소진' : '협상 ' + (3 - (L.negoTries || 0)) + '회')) + '</button>' +
        '</div>' +
        /* v113 — 직전 협상 결과를 카드 안에 남긴다(호진님: "거절이 토스트 한 줄로 사라진다") */
        ((t.negLog && t.negLog.id === L.id) ? '<div class="nego-last' + (t.negLog.ok ? ' ok' : '') + '">' + esc(negoLastText(t.negLog)) + '</div>' : '') +
        '</div></div>';
    }
    if (!cards) {
      cards = '<div class="mkt-empty">' + (open
        ? '이번 창 매물이 모두 마감됐습니다. 이번 이적시장 창(마감까지 ' + Math.max(1, mktWindow().to - mktCurRound() + 1) + '라운드) 안에는 새 매물이 올라오지 않습니다.'
        : '이적시장이 마감됐습니다. ' + mktNextLabel() + ' 때 새 매물이 올라옵니다.') + '</div>';
    }

    var mine = '', j, myList = t.myListings;
    for (j = 0; j < myList.length; j++) {
      var ml = myList[j], mlp = byId(ml.id);
      mine += '<div class="ml-row"><b>' + esc(ml.name) + '</b>' + (mlp ? roleBadge(mlp) : '') +
        '<span class="tiny muted">' + ml.pos + ' · ' + fmt(ml.fee) + '</span>' +
        '<button class="btn ghost sm" data-act="unlist" data-id="' + ml.id + '">철회</button></div>';
    }
    if (!mine) { mine = '<div class="tiny muted">내놓은 선수가 없습니다. 개장 기간에 선수를 골라 내놓으면 라운드가 끝날 때마다 55% 확률로 다른 구단이 데려갑니다.</div>'; }

    var sq = S.squad.slice().sort(function (a, b) { return DS.marketValue(b) - DS.marketValue(a); });
    var sellRows = '', roles = squadRoleCounts();
    for (j = 0; j < sq.length; j++) {
      var sp = sq[j], listed = false, k, role = squadRoleOf(sp);
      for (k = 0; k < myList.length; k++) { if (myList[k].id === sp.id) { listed = true; } }
      sellRows += '<div class="sl-row r-' + role + (listed ? ' listed' : '') + '">' +
        '<span class="ph"><img src="' + DS.Art.headSrc(sp) + '" alt=""></span>' +
        '<span class="nm">' + tierDot(sp) + ' ' + esc(shortName(sp.name)) + '<em>' + sp.pos + ' · ' + DS.ratingOf(sp) + '</em></span>' +
        roleBadge(sp) +
        '<span class="val">' + fmt(DS.marketValue(sp)) + '</span>' +
        (listed ? '<span class="tag">매물</span>' :
          (youthSellBlocked(sp) ? '<span class="tag lock" title="유망주 출신은 승격 시즌에 이적할 수 없습니다">이번 시즌 이적 불가</span>' :
            '<button class="btn ghost sm" data-act="list" data-id="' + sp.id + '" ' + (open ? '' : 'disabled title="이적시장 마감 — ' + mktNextLabel() + '"') + '>내놓기</button>' +
            '<button class="btn sm" data-act="sellnow" data-id="' + sp.id + '">즉시 ' + fmt(Math.round(DS.marketValue(sp) * 0.92 / 50) * 50) + '</button>')) +
        '</div>';
    }

    /* v114 — 건물 세 본문으로 나눈다:
       🤝 이적 협상실(시장 현황·영입 매물·밀당 협상) · 🔭 스카우트 사무소(파견·재탐색·특급 보고) · 🚪 방출·계약 창구(내 매물·선수 방출)
       아이템(드링크·회복 파티)은 메디컬 센터로 옮겼다. */
    var secNego =
      '<div class="card dark mkt-head">' +
      '<div class="card-head"><span class="dot"></span><b style="color:#eaf6dd">이적시장</b>' +
      '<span class="mkt-state ' + (open ? 'on' : 'off') + '">' + (open ? '개장' : '마감') + '</span>' +
      '<span class="meta">이적시장 · ' + roundLabel() + '</span></div>' +
      '<div class="kpis" style="margin-bottom:6px">' +
      '<div class="kpi"><b class="lime">' + fmt(S.money) + '</b><span>자금</span></div>' +
      '<div class="kpi"><b>' + t.listings.length + '</b><span>매물</span></div>' +
      '<div class="kpi"><b>' + t.myListings.length + '</b><span>내 매물</span></div>' +
      '</div>' +
      mktTimerHTML(t) +
      '<div class="tiny" style="color:rgba(233,244,221,.62)">' + (open
        ? '매물은 <b>이적시장이 열릴 때 ' + MKT_SIZE + '명이 한 번</b> 올라와 <b>' + mktWindow().from + '~' + mktWindow().to + 'R</b> 동안 유지됩니다. 협상으로 이적료를 깎거나, 내 선수를 내놓아 자금을 만들 수 있습니다.'
        : '이적시장이 <b>마감</b>되어 영입·내놓기가 잠깁니다. 선수 즉시 방출과 스쿼드 관리·유소년 훈련은 그대로 할 수 있습니다.') +
      '</div>' +
      '<div class="row between" style="margin-top:6px"><span class="tiny" style="color:rgba(233,244,221,.55)">선수단 ' + S.squad.length + '/' + MAX_SQUAD + '</span>' +
      '<button class="btn ghost sm" data-act="mktrefresh" ' + ((!open || S.money < scoutCost(MKT_REROLL)) ? 'disabled' : '') + '>지금 갱신 · ' + fmt(scoutCost(MKT_REROLL)) + '</button></div>' +
      '</div>' +
      '<div class="card mkt-card"><div class="card-head"><b>' + (open ? '영입 가능 매물' : '매물 · 영입 마감') + '</b><span class="meta">' + (open ? '이번 창 ' + t.listings.length + '/' + MKT_SIZE + '명' : '마감 — 영입 잠금') + '</span></div>' +
      '<div class="mkt-grid">' + cards + '</div></div>';

    /* 🔭 스카우트 사무소 — 재탐색(지금 갱신)과 파견 보고 */
    var spList = [], spRows = '', rar = { geum: 0, eun: 0, dong: 0 }, ri, rk;
    for (ri = 0; ri < t.listings.length; ri++) {
      var lp = listingPlayer(t.listings[ri]);
      if (t.listings[ri].special) { spList.push(t.listings[ri]); }
      if (lp) { rk = lp.rarity || 'dong'; if (rar[rk] === undefined) { rar[rk] = 0; } rar[rk] += 1; }
    }
    for (ri = 0; ri < spList.length; ri++) {
      var spp = listingPlayer(spList[ri]);
      if (!spp) { continue; }
      spRows += '<div class="ml-row"><b>★ ' + esc(spp.name) + '</b><span class="tiny muted">' + spp.pos + ' · OVR ' + DS.ratingOf(spp) + ' · ' + fmt(marketFee(spList[ri].fee, spList[ri].fromId)) + '</span>' +
        '<button class="btn sm" data-act="player" data-id="' + spp.id + '" data-cmp="1">보기</button></div>';
    }
    var secScout =
      '<div class="card dark"><div class="card-head"><span class="dot"></span><b style="color:#eaf6dd">스카우트 파견</b>' +
      '<span class="meta">' + (open ? '개장 중' : '마감') + ' · ' + roundLabel() + '</span></div>' +
      '<div class="kpis" style="margin-bottom:6px">' +
      '<div class="kpi"><b class="lime">' + t.listings.length + '</b><span>현재 매물</span></div>' +
      '<div class="kpi"><b>' + (open ? Math.max(1, mktWindow().to - mktCurRound() + 1) : 0) + '</b><span>남은 라운드</span></div>' +
      '<div class="kpi"><b>' + Math.round(scoutDiscount() * 100) + '%</b><span>스카우터 할인</span></div>' +
      '</div>' +
      '<div class="tiny" style="color:rgba(233,244,221,.62)">매물은 창이 열릴 때 ' + MKT_SIZE + '명이 한 번 올라옵니다. [지금 갱신]은 파견 비용 ' + fmt(scoutCost(MKT_REROLL)) + '을 들여 매물을 새로 뽑습니다.</div>' +
      '<button class="btn primary wide" style="margin-top:7px" data-act="mktrefresh" ' + ((!open || S.money < scoutCost(MKT_REROLL)) ? 'disabled' : '') + '>지금 갱신 · ' + fmt(scoutCost(MKT_REROLL)) + '</button>' +
      (open ? '' : '<div class="tiny" style="margin-top:6px;color:rgba(233,244,221,.62)">마감 중 — ' + mktNextLabel() + ' 때 새 매물이 올라옵니다.</div>') +
      '</div>' +
      '<div class="card"><div class="card-head"><b>파견 보고</b><span class="meta">특급 ' + spList.length + '명</span></div>' +
      (spRows || '<div class="tiny muted">지금 잡힌 특급(★ 할인) 매물이 없습니다.</div>') +
      '<div class="tiny muted" style="margin-top:5px">매물 등급 — 금 ' + (rar.geum || 0) + ' · 은 ' + (rar.eun || 0) + ' · 동 ' + (rar.dong || 0) +
      (DS.V109 ? ' · 국가대표 인연 구단 선수는 이적료 −20%' : '') + '</div></div>';

    var secOut =
      '<div class="card mkt-mine"><div class="card-head"><b>내 매물</b><span class="meta">' + (open ? '개장 중 라운드 종료마다 55% 확률 매각' : '마감 — 다음 개장까지 매각 없음') + '</span></div>' + mine + '</div>' +
      '<div class="card mkt-sell"><div class="card-head"><b>선수 방출 · 내놓기</b><span class="meta">이적료 = OVR·나이·등급</span></div>' +
      '<div class="sl-legend"><span class="sl-role st">선발</span><span class="sl-count">' + roles.st + '명</span>' +
      '<span class="sl-role bn">벤치</span><span class="sl-count">' + roles.bn + '명</span>' +
      (roles.res > 0 ? '<span class="sl-role res">후보</span><span class="sl-count">' + roles.res + '명</span>' : '') +
      '<span class="sl-warn">선발을 내보내면 전력이 빠집니다</span></div>' +
      '<div class="sl-list">' + sellRows + '</div></div>';

    if (hubSec === 'nego') { return secNego; }
    if (hubSec === 'scout') { return secScout; }
    if (hubSec === 'out') { return secOut; }
    /* v114 — 이적시장 탭은 '이적 센터'(건물 진입형) 한 화면 */
    if (DS.Hub && DS.Hub.on('shop')) {
      box.innerHTML = DS.Hub.shopScreen();
      paintEmblems(box);
      DS.Hub.afterScreen('shop');
      return;
    }

    box.innerHTML = secNego + secScout + secOut;

    paintEmblems(box);
  }

  /* ═════════════════  모달 ═════════════════ */
  function closeModal() {
    var m = document.getElementById('modal');
    if (!m) { return; }
    var wasReport = m.getAttribute('data-report') === '1';
    m.className = '';
    m.innerHTML = '';
    m.removeAttribute('data-report');
    if (document.body) { document.body.classList.remove('tt-above'); }
    rolePick = null;
    posPick = null;
    ioState = { candId: null, outId: null };
    deckDraft = null;
    /* v25c (L7) — 체력 모달을 닫으면 '곧 시작할 경기' 예약도 함께 지운다.
       남겨 두면 클럽 탭 회복 카드에 '킥오프' 버튼이 살아나 경기가 엉뚱하게 시작됐다. */
    pendingStart = null;
    if (wasReport && currentTab === 'match') { setTab('home'); global.setTimeout(secAfterMatch, 240); }
  }
  function setSheet(title, body, cls, cast) {
    var m = document.getElementById('modal');
    if (!m) { return; }
    m.className = 'on';
    m.innerHTML = '<div class="sheet ' + (cls || '') + '"><div class="sheet-head"><b>' + title + '</b>' +
      '<button class="x" data-act="closemodal">닫기 ✕</button></div>' +
      '<div class="sheet-body">' + body + '</div></div>';
    m.scrollTop = 0;
    /* v122 — 비서가 보고하는 시트는 그 오른쪽에 전신을 세운다(포즈는 열릴 때마다 한 장씩 넘어간다) */
    if (cast) { secCastModal(); }
  }

  function statRow(label, v, cls, max) {
    max = max || 10;
    return '<div class="st-row"><span class="lb">' + label + '</span>' +
      '<span class="gauge ' + cls + '"><i style="width:' + clamp(v / max * 100, 0, 100) + '%"></i></span>' +
      '<span class="num">' + v + '</span></div>';
  }

  /* v53 — 지금 선발 자리(슬롯)에서의 적성과 페널티를 한 줄로 */
  function aptSlotNote(p) {
    if (!p) { return ''; }
    var i, slotPos = null;
    for (i = 0; i < S.lineup.length; i++) {
      if (S.lineup[i] === p.id) { slotPos = (DS.FORMATIONS[S.formation] || DS.FORMATIONS['4-4-2']).slots[i]; slotPos = slotPos ? slotPos.pos : null; break; }
    }
    if (!slotPos) { return '<div class="tiny muted" style="margin-top:-4px">현재 선발 자리 없음 — 벤치.</div>'; }
    var ap = DS.aptPenalty(p, slotPos);
    if (ap.tier === 0) {
      return '<div class="apt-note main">선발 ' + slotPos + ' — 주 포지션 · 페널티 없음 (적성 ' + ap.apt + ')</div>';
    }
    return '<div class="apt-note t' + ap.tier + '">선발 ' + slotPos + ' — ' + ap.label + ' · 적성 ' + ap.apt +
      ' · 패스 오차 ×' + ap.err.toFixed(2) + ' · 슈팅 정확 ' + Math.round(ap.acc * 100) + '%p</div>';
  }

  /* ═════════════ v58 — 골키퍼 전담 배지 (적성도 미니맵 대신) ═════════════
     호진님 확정: 골키퍼는 "따로 빼서" 관리한다. 필드 포지션 적성도는 의미가 없으므로
     GK 상세창에서는 미니맵 대신 ‘골키퍼 전담 · 필드 포지션 변경 불가’ 배지와
     6대 능력치 설명을 보여 준다. */
  function gkPosHTML(p) {
    var g = DS.GK_SUBSTATS || [], chips = '', i;
    for (i = 0; i < g.length; i++) {
      chips += '<span class="gk-chip" title="' + g[i].desc + '" style="--gc:' + g[i].color + '">' +
        '<b>' + g[i].short + '</b>' + g[i].name + '</span>';
    }
    return '<div class="gk-role">' +
      '<span class="gk-ico">🧤</span>' +
      '<span class="gk-tx"><b>골키퍼 전담 · 필드 포지션 변경 불가</b>' +
      '<em>골문 앞에서만 뛰는 전담 자리입니다 — GK 전용 6대 능력치로 선방·공중볼·배급·1:1을 계산합니다.</em>' +
      '<span class="gk-chips">' + chips + '</span></span>' +
      '<span class="gk-badge">GK ONLY</span></div>';
  }

  function aptMap(p) {
    var html = '', slots = DS.APT_MAP_SLOTS || DS.APT_LIST, slot, code, v, lay, hi, x, y;
    for (var i = 0; i < slots.length; i++) {
      slot = slots[i];
      code = slot.code || slot;
      /* v58 — 일반 필드 선수의 적성도에는 GK 칸을 그리지 않는다(필드 선수에게 GK 능력이 없다).
         GK 선수는 이 미니맵 대신 GK 전담 배지(gkPosHTML)를 본다. */
      if (code === 'GK' && !(DS.isGK && DS.isGK(p))) { continue; }
      v = p.apt[code] || 1;
      lay = DS.APT_LAYOUT[code];
      if (!lay) { continue; }
      x = slot.side === 'R' ? 100 - lay.x : lay.x;
      y = lay.y;
      hi = code === p.pos ? ' hi' : (v >= 7 ? ' mid' : '');
      /* LWB·RWB는 하프라인 위 — 라벨 높이만큼 원 중심을 내려 선 위에 정확히 앉힌다 */
      if (code === 'LWB' || code === 'RWB') { hi += ' halfline'; }
      html += '<div class="aptcell' + hi + '" style="left:' + x + '%;top:' + y + '%">' +
        '<span class="v">' + v + '</span><span class="c">' + code + '</span></div>';
    }
    return '<div class="aptmap">' + html + '</div>';
  }

  /* ═════════════════  v51 — 1군 포지션 변경 (v59부터 등급별 차등) ═════════════════
     1군 선수 상세 모달에서만 보인다(이적시장 비교·유소년 제외).
     · 비용은 선수 등급에 따라 다르다 — 동 2,500 · 은 4,000 · 금 6,000 · 레전드 9,000원 1회 차감
     · **v58부터 GK는 제외 — 필드 포지션끼리만 변경**(호진님 확정)
     · 새 포지션 적성 9 / 기존 포지션 적성은 7 이상 유지
     · 새 포지션에 맞춰 롤 · 플레이 타입 · 세부 능력치 재계산 */
  function posChangeCost(p) {
    return (DS.posChangeCostFor ? DS.posChangeCostFor(p) : (DS.POS_CHANGE_COST || 5000));
  }
  /* v59 — 등급 이름(동/은/금/레전드) */
  function rarNameOf(p) {
    var r = DS.RARITY && DS.RARITY[p && p.rarity];
    return r ? r.name : '동';
  }
  /* v59 — 등급별 비용표 한 줄. 지금 선수 등급을 강조해 왜 이 값인지 보이게 한다 */
  function posCostTableHTML(p) {
    var keys = DS.RARITY_ORDER || ['dong', 'eun', 'geum', 'legend'], i, k, nm, out = '';
    for (i = 0; i < keys.length; i++) {
      k = keys[i];
      nm = (DS.RARITY && DS.RARITY[k]) ? DS.RARITY[k].name : k;
      out += '<span class="pc-cost' + (p && p.rarity === k ? ' on' : '') + '">' +
        '<em>' + nm + '</em> ' + fmt(posChangeCost({ rarity: k })) + '</span>';
    }
    return '<div class="pc-costs">' + out + '</div>';
  }
  /* v58 — 골키퍼 전용 자리: 필드 선수에게는 이 자리를 보여 주지 않는다 */
  var POS_CHANGE_LOCK = '골키퍼는 포지션을 변경할 수 없습니다';
  function fieldPosList() {
    var out = [], i;
    for (i = 0; i < DS.POS_ORDER.length; i++) {
      if (DS.POS_ORDER[i] !== 'GK') { out.push(DS.POS_ORDER[i]); }
    }
    return out;
  }
  /* 바꾼 뒤 OVR 미리보기 — rawRating 은 POS 가중치만 쓰므로 얕은 복사로 계산한다 */
  function posPreviewOvr(p, newPos) {
    var q = {}, k;
    for (k in p) { if (p.hasOwnProperty(k)) { q[k] = p[k]; } }
    q.pos = newPos;
    return DS.ratingOf(q);
  }
  function posState(p, sel) {
    var cost = posChangeCost(p);
    var lock = (DS.isGK && DS.isGK(p)) || sel === 'GK';
    return { cost: cost, same: sel === p.pos, poor: S.money < cost, lock: lock,
             can: !lock && sel !== p.pos && S.money >= cost };
  }
  function posBtnLabel(p, sel) {
    var st = posState(p, sel);
    if (st.lock) { return POS_CHANGE_LOCK; }
    if (st.same) { return '지금 포지션 · ' + p.pos; }
    if (st.poor) { return '금화 부족 · ' + fmt(st.cost) + '원 필요'; }
    return fmt(st.cost) + '원으로 ' + sel + ' 변경';
  }
  function posNoteHTML(p, sel) {
    var st = posState(p, sel), oldName = DS.POS[p.pos] ? DS.POS[p.pos].name : p.pos;
    if (st.lock) {
      return '<b>' + POS_CHANGE_LOCK + '</b> — 골키퍼는 골문 앞에서만 뜨는 전담 자리입니다. 필드 포지션끼리만 변경할 수 있습니다.';
    }
    if (st.same) {
      return '<b>' + p.pos + ' ' + oldName + '</b> 지금 포지션입니다. 바꿀 포지션을 고르면 예상 OVR과 함께 확인 버튼이 열립니다.';
    }
    var keep = Math.max(p.apt[p.pos] || 7, 7);
    var nm = DS.POS[sel] ? DS.POS[sel].name : sel;
    if (st.poor) {
      return '<b>' + p.pos + ' → ' + sel + ' ' + nm + '</b> 금화가 부족합니다 — 이 변경은 ' + fmt(st.cost) + '원(' + rarNameOf(p) +
        ' 등급), 보유 ' + fmt(S.money) + '. 금화를 모은 뒤 다시 시도하세요.';
    }
    var cur = DS.ratingOf(p), nxt = posPreviewOvr(p, sel), d = nxt - cur;
    return '<b>' + p.pos + ' ' + oldName + ' → ' + sel + ' ' + nm + '</b> · 새 포지션 적성 <b>9</b>, 기존 ' + p.pos +
      ' 적성 <b>' + keep + '</b> 유지 · 예상 OVR <b>' + cur + ' → ' + nxt + '</b> (' + (d >= 0 ? '+' : '') + d + ')' +
      ' · 포지션 가중치 차이로 OVR·세부 능력치가 소폭 바뀔 수 있습니다.';
  }
  function posChangeHTML(p) {
    /* v58 — GK는 포지션 변경 불가: 칩 대신 잠금 안내(필드끼리만 변경) */
    if (DS.isGK && DS.isGK(p)) {
      return '<div class="band">포지션<span>🔄 포지션 변경 · 골키퍼 전담</span></div>' +
        '<div class="pc-box locked"><div class="pc-lock">🧤 <b>' + POS_CHANGE_LOCK + '</b>' +
        '<span>필드 포지션끼리만 바꿀 수 있습니다 — GK는 골키퍼 전용 6대 능력치(반사신경·핸들링·공중볼·위치선정·킥·배급·1:1 저지)로만 뜁니다.</span></div></div>';
    }
    var sel = (posPick && posPick.id === p.id) ? posPick.pos : p.pos;
    if (sel === 'GK') { sel = p.pos; }
    var st = posState(p, sel), chips = '', i, code, list = fieldPosList();
    for (i = 0; i < list.length; i++) {
      code = list[i];
      chips += '<button class="pc-chip' + (code === sel ? ' on' : '') + (code === p.pos ? ' cur' : '') + '"' +
        ' data-act="pospick" data-id="' + p.id + '" data-pos="' + code + '"' +
        ' aria-pressed="' + (code === sel ? 'true' : 'false') + '" title="' + DS.POS[code].name + '">' +
        '<b>' + code + '</b><span>' + DS.POS[code].name + '</span>' +
        (code === p.pos ? '<em>현재</em>' : '') + '</button>';
    }
    return '<div class="band">포지션<span>🔄 포지션 변경 · ' + fmt(posChangeCost(p)) + '원 (' + rarNameOf(p) + ' 등급)</span></div>' +
      '<div class="pc-box">' +
      posCostTableHTML(p) +
      '<div class="pc-chips">' + chips + '</div>' +
      '<div class="pc-note" id="pc-note">' + posNoteHTML(p, sel) + '</div>' +
      '<button class="btn primary wide pc-go" id="pc-go" data-act="poschange" data-id="' + p.id + '" data-pos="' + sel + '"' +
      (st.can ? '' : ' disabled aria-disabled="true"') + '>' + posBtnLabel(p, sel) + '</button>' +
      '</div>';
  }
  /* 칩을 누를 때는 모달 전체를 다시 그리지 않고 이 섹션만 갱신한다(스크롤 위치 유지) */
  function paintPosPick(p, sel) {
    var m = document.getElementById('modal');
    if (!m) { return; }
    var chips = m.querySelectorAll('.pc-chip'), i, c;
    for (i = 0; i < chips.length; i++) {
      c = chips[i].getAttribute('data-pos');
      if (chips[i].classList) {
        chips[i].classList.toggle('on', c === sel);
        chips[i].classList.toggle('cur', c === p.pos);
      }
      chips[i].setAttribute('aria-pressed', c === sel ? 'true' : 'false');
    }
    var note = document.getElementById('pc-note');
    if (note) { note.innerHTML = posNoteHTML(p, sel); }
    var btn = document.getElementById('pc-go');
    if (btn) {
      btn.setAttribute('data-pos', sel);
      btn.innerHTML = posBtnLabel(p, sel);
      if (posState(p, sel).can) {
        btn.removeAttribute('disabled'); btn.removeAttribute('aria-disabled');
      } else {
        btn.setAttribute('disabled', 'disabled'); btn.setAttribute('aria-disabled', 'true');
      }
    }
  }
  function doPosChange(p, newPos) {
    if (!p || !DS.POS[newPos]) { return; }
    if (S.squad.indexOf(p) < 0) { toast('1군 선수만 포지션을 바꿀 수 있습니다.'); return; }
    /* v58 — GK는 포지션 변경 불가. 골키퍼를 필드로, 필드를 GK로 옮길 수 없다(필드끼리만). */
    if ((DS.isGK && DS.isGK(p)) || newPos === 'GK') { toast(POS_CHANGE_LOCK + ' — 필드 포지션끼리만 변경됩니다.'); return; }
    if (newPos === p.pos) { toast('이미 ' + newPos + ' 포지션입니다. 다른 포지션을 고르세요.'); return; }
    var cost = posChangeCost(p);
    if (S.money < cost) {
      toast('금화가 부족합니다. 포지션 변경 ' + fmt(cost) + '원(' + rarNameOf(p) + ' 등급) · 보유 ' + fmt(S.money));
      return;
    }
    var oldPos = p.pos;
    S.money -= cost;
    p.apt = p.apt || {};
    /* 기존 포지션은 7 이상으로 남겨 두고, 새 포지션은 최고 적성 9 */
    p.apt[oldPos] = clamp(Math.max(p.apt[oldPos] || 7, 7), 1, 9);
    p.pos = newPos;
    p.apt[newPos] = 9;
    p.role = DS.roleForPos(p, newPos);
    p.playType = DS.playTypeFor(p);
    /* v57 — 롤이 바뀌면 진화 상승치도 새 롤 것으로 교체한다(예전 롤 상승치가 남지 않게) */
    if (p.role && DS.roleBonusOf(p)) { DS.applyRole(p, p.role); }
    else if (!p.role) { p.roleBonus = null; p._sub = null; p._subKey = null; }
    p.stats = DS.statSheet(p);
    /* 성장 이력에 남긴다 — 최근 3건만 */
    p.posLog = (p.posLog || []).slice(0, 2);
    p.posLog.unshift({ s: S.season || 1, r: (S.round || 0) + 1, from: oldPos, to: newPos });
    save();
    posPick = null;
    var body = document.querySelector('#modal .sheet-body');
    var keepTop = body ? body.scrollTop : 0;
    playerModal(p);
    body = document.querySelector('#modal .sheet-body');
    if (body) { body.scrollTop = keepTop; }
    renderAll();
    toast(p.name + ' 포지션 변경: ' + oldPos + ' → ' + newPos + ' (-' + fmt(cost) + '원)');
  }

  /* ═════════════════  감독실 (영입 · 선임 · 고유 포메이션) ═════════════════ */
  function traitFxText(k, v) {
    if (k === 'org') { return '조직력 +' + Math.round(v * 1.2) + ' · 패스 연계·위치 선정 ↑'; }
    if (k === 'atk') { return '기대 득점 xG +' + (v * 0.03).toFixed(2) + ' · 슈팅 기회 ↑'; }
    if (k === 'def') { return '상대 xG -' + (v * 0.03).toFixed(2) + ' · 수비 라인 밀착 ↑'; }
    if (k === 'pass') { return '패스 오차 -' + Math.round(Math.min(0.5, v * 0.05) * 100) + '% · 패스 성공률 ↑'; }
    if (k === 'shoot') { return '슛 정확도 +' + Math.round(v * 0.8) + '%p · 결정력 ↑'; }
    if (k === 'jump') { return '공중볼 경합 +' + Math.round(v * 6) + '% · 코너 헤딩 ↑'; }
    if (k === 'press') { return '압박 강도 +' + Math.round(v * 1.2) + ' · 태클 성공률 +' + Math.round(v * 10) + '%'; }
    if (k === 'speed') { return '전원 스피드 +' + Math.round(v * 0.6) + '% · 역습·복귀 ↑'; }
    return '';
  }

  function managerRoom() {
    if (!S.mgrCand || !S.mgrCand.length) { pickMgrCandidates(); save(); }
    var m = mgr(), i, t, ownHTML = '', candHTML = '', fxHTML = '';
    for (i = 0; i < m.traits.length; i++) {
      t = DS.managerTrait(m.traits[i].k);
      fxHTML += '<div class="mfx"><span class="mfx-ico" style="background:' + t.color + '22;color:' + t.color + '">' + t.icon + '</span>' +
        '<div class="mfx-tx"><b>' + t.name + ' +' + m.traits[i].v + '</b><em>' + traitFxText(m.traits[i].k, m.traits[i].v) + '</em></div></div>';
    }
    /* v23 — 육성 특성: 경기 EXP·유소년 · 레벨업 능력치 분배에 실제 적용되는 값 */
    var gk = DS.growthKind(m), gg = DS.growthOf(m);
    fxHTML += '<div class="mfx"><span class="mfx-ico" style="background:rgba(200,241,105,.22);color:#3d6b12">' + gk.icon + '</span>' +
      '<div class="mfx-tx"><b>육성 · ' + gk.name + '</b><em>' + esc(DS.growthLine(m)) + '</em></div></div>';
    fxHTML += '<div class="mfx"><span class="mfx-ico" style="background:rgba(63,127,184,.18);color:#26648f">📈</span>' +
      '<div class="mfx-tx"><b>레벨업 능력치 분배</b><em>스피드 ×' + gg.bias.s.toFixed(2) + ' · 테크닉 ×' + gg.bias.t.toFixed(2) + ' · 파워 ×' + gg.bias.p.toFixed(2) + '</em></div></div>';

    for (i = 0; i < S.managers.length; i++) {
      var om = DS.managerOf(S.managers[i]);
      if (!om) { continue; }
      var on = om.id === m.id;
      ownHTML += '<button class="mrow' + (on ? ' on' : '') + '" data-act="mgrset" data-id="' + om.id + '">' +
        '<span class="mrow-art"><img src="' + DS.Art.managerHead(om) + '" alt=""></span>' +
        '<span class="mrow-main"><b>' + esc(om.name) + mgrLockChip(om) + '</b>' +
        '<span class="mrow-sub">' + esc(DS.tacticStyle(om.tacticStyle).name) + ' · ' + esc(DS.managerFormations(om).join(' / ')) + '</span>' +
        axisChipsHTML(om, 'row') +
        '<span class="mrow-gr">🌱 ' + esc(DS.growthLine(om)) + '</span></span>' +
        '<span class="mrow-side" style="color:' + DS.RARITY[om.rarity].color + '">' + DS.RARITY[om.rarity].name +
        (on ? '<em class="on">선임중</em>' : '<em>선임</em>') + '</span></button>';
    }

    var cands = 0;
    for (i = 0; i < S.mgrCand.length; i++) {
      var cm = DS.managerOf(S.mgrCand[i]);
      if (!cm || S.managers.indexOf(cm.id) >= 0) { continue; }
      cands++;
      var price = DS.managerPrice(cm);
      candHTML += '<div class="mcard">' +
        '<span class="mcard-art"><img src="' + DS.Art.managerHead(cm) + '" alt=""></span>' +
        '<span class="mcard-main"><span class="mcard-top"><b>' + esc(cm.name) + '</b>' + mgrLockChip(cm) +
        '<span class="chip" style="background:' + DS.RARITY[cm.rarity].color + '22;color:' + DS.RARITY[cm.rarity].color + '">' + DS.RARITY[cm.rarity].name + '</span>' +
        '<span class="tiny muted">' + cm.age + '세</span></span>' +
        '<span class="mcard-sub">' + esc(DS.tacticStyle(cm.tacticStyle).name) + ' · 고유 변형 ' + esc(DS.shapeOf(DS.mgrAxes(cm).shape).name) + '</span>' +
        form3BadgesHTML(cm, 'mcard-f3') +
        axisChipsHTML(cm, 'card') +
        '<span class="mcard-gr">🌱 ' + esc(DS.growthLine(cm)) + '</span></span>' +
        '<button class="btn sm primary" data-act="mgrsign" data-id="' + cm.id + '" ' + (S.money < price ? 'disabled' : '') + '>' + fmt(price) + '</button></div>';
    }
    if (!cands) { candHTML = '<div class="tiny muted" style="padding:8px 2px">영입 가능한 후보가 없습니다. 후보를 다시 뽑아보세요.</div>'; }

    var body =
      '<div class="mhero">' +
      '<img class="mhero-art" src="' + DS.Art.managerHead(m) + '" alt="">' +
      '<div class="mhero-in">' +
      '<div class="mhero-kicker">' + DS.RARITY[m.rarity].name + ' · ' + m.age + '세' + mgrLockChip(m) + '</div>' +
      '<div class="mhero-name">' + esc(m.name) + ' <small>감독</small></div>' +
      '<div class="mhero-style">' + esc(m.style) + '</div>' +
      '<div class="mhero-tac">🧠 <b>' + esc(DS.tacticStyle(m.tacticStyle).name) + '</b> — ' + esc(m.tacticLine || '') + '</div>' +

      '<div class="mhero-form">고유 포메이션 <b>3개</b> — 감독을 바꾸면 이 3개가 통째로 바뀝니다</div>' +
      '<div class="mhero-trio">' + form3BadgesHTML(m, 'mhero-f3') + '</div>' +
      '<div class="mhero-form">지금 대형 <b>' + esc(DS.FORMATIONS[S.formation] ? (DS.FORMATIONS[S.formation].name || S.formation) : S.formation) + '</b> · ' + esc(DS.formationLineup(S.formation)) +
      (mgrSync() ? ' <em class="sync">시너지 ON</em>' : '') + '</div>' +
      (function () {
        var an = DS.managerAnomalies(m), i, tags = [];
        if (!an.length) { return ''; }
        for (i = 0; i < an.length; i++) { tags.push(DS.FORMATIONS[an[i]].tag); }
        return '<div class="mhero-form">감독 전용 변칙 <b>' + an.join(' · ') + '</b> — ' + tags.join(' / ') + '</div>';
      })() +
      '</div></div>' +
      (function () {
        var ax = DS.mgrAxes(m), ps = DS.pressStyleOf(ax.press), rt = DS.attackRouteOf(ax.route), sh = DS.shapeOf(ax.shape), pick = axisPickText(m);
        return '<div class="axbox">' +
          '<div class="axcard" style="--ax:' + ps.color + '"><span class="axk">② 수비·압박</span><b>' + ps.icon + ' ' + ps.name + '</b><em>' + ps.line + '</em></div>' +
          '<div class="axcard" style="--ax:' + rt.color + '"><span class="axk">③ 주 공격 루트</span><b>' + rt.icon + ' ' + rt.name + '</b><em>' + rt.line + '</em></div>' +
          '<div class="axcard" style="--ax:#6b7f8a"><span class="axk">① 변형 대형 · ' + esc(m.formation) + '</span><b>🧩 ' + sh.name + '</b><em>' + esc(sh.desc) + '</em></div>' +
          '</div>' +
          '<div class="axpick">🎯 추천 롤 <b>' + esc(pick.roles.join(' · ')) + '</b> · 추천 카드 <b>' + esc(pick.cards.join(' · ')) + '</b></div>' +
          '<div class="axeq">모든 감독의 <b>능력치는 동등</b>합니다 — 등급(동·은·금·레전드)은 경력 표시이고, 차이는 이 3축뿐입니다.</div>';
      })() +
      '<div class="mstory">' + esc(m.story) + '</div>' +
      fxHTML +
      '<button class="btn wide ' + (mgrOnPrimary() ? 'ghost' : 'primary') + '" style="margin:8px 0 4px" data-act="mgrform" ' + (mgrOnPrimary() ? 'disabled' : '') + '>' +
      (mgrOnPrimary() ? (DS.FORMATIONS[m.formation].name || m.formation) + ' · 주력 포메이션 적용중'
        : (DS.FORMATIONS[m.formation].name || m.formation) + ' · ' + DS.formationLineup(m.formation) + ' 주력으로 적용') + '</button>' +
      '<div class="band">보유 감독 <span>' + S.managers.length + '명 / ' + DS.MANAGERS.length + '명</span></div>' +
      '<div class="mlist">' + ownHTML + '</div>' +
      '<div class="band">영입 후보 <span>금화로 영입 · 즉시 선임</span></div>' +
      '<div class="mlist">' + candHTML + '</div>' +
      '<div class="row between" style="margin-top:8px">' +
      '<span class="tiny muted">후보 교체 · ' + fmt(scoutCost(REROLL_COST)) + ' 금화' + (scoutDiscount() ? ' (스카우터 -' + Math.round(scoutDiscount() * 100) + '%)' : '') + '</span>' +
      '<button class="btn ghost sm" data-act="mgrreroll">후보 교체</button></div>';

    var mm = document.getElementById('modal');
    mm.className = 'on';
    mm.innerHTML = '<div class="sheet"><div class="sheet-head"><b>감독실</b>' +
      '<span class="tiny muted">선임 · 영입 · 고유 포메이션</span>' +
      '<button class="x" data-act="closemodal">닫기 ✕</button></div>' +
      '<div class="sheet-body">' + body + '</div></div>';
  }

  /* ═════════ v38 — 선수 상세창 (클럽 · 마이팀 · 이적시장 · 유소년 공용) ═════════
     클럽·마이팀·이적시장·유소년 어디서든 선수를 누르면 이 모달이 뜬다.
     700장 고화질 초상화 + 세부 능력치 3종(스피드/공격/수비) + 세트 특기 +
     OVR↔잠재력 게이지(atPotCap 배지) + 성장 이력, 이적시장에서는 동포지션 비교 카드까지. */
  function bestAtPosition(pos) {
    var i, best = null, bv = -1, v, q, pool = starters();
    for (i = 0; i < pool.length; i++) {
      q = pool[i];
      if (q.pos !== pos) { continue; }
      v = DS.ratingOf(q) + 6;
      if (v > bv) { bv = v; best = q; }
    }
    if (!best) {
      var g = DS.posGroup(pos);
      for (i = 0; i < pool.length; i++) {
        q = pool[i];
        if (DS.posGroup(q.pos) !== g) { continue; }
        v = DS.ratingOf(q);
        if (v > bv) { bv = v; best = q; }
      }
    }
    if (!best) {
      for (i = 0; i < S.squad.length; i++) {
        q = S.squad[i];
        if (q.pos !== pos) { continue; }
        v = DS.ratingOf(q);
        if (v > bv) { bv = v; best = q; }
      }
    }
    return best;
  }
  function deltaChip(mine, theirs, lowBetter) {
    var d = mine - theirs, txt = (d > 0 ? '+' : '') + d, cls = 'up';
    if (d === 0) { txt = '±0'; cls = 'eq'; }
    else if ((d > 0 && lowBetter) || (d < 0 && !lowBetter)) { cls = 'down'; }
    return '<em class="cmp-d ' + cls + '">' + txt + '</em>';
  }
  function compareCardHTML(p) {
    var cmp = bestAtPosition(p.pos);
    if (!cmp || cmp.id === p.id) { return ''; }
    var a = DS.potPct(p), b = DS.potPct(cmp);
    var rows = '';
    rows += '<div class="cmp-row"><span>현재 OVR</span><b>' + a.applied + '</b><b>' + b.applied + '</b>' + deltaChip(a.applied, b.applied) + '</div>';
    rows += '<div class="cmp-row"><span>잠재 상한</span><b>' + a.pot + '</b><b>' + b.pot + '</b>' + deltaChip(a.pot, b.pot) + '</div>';
    rows += '<div class="cmp-row"><span>스피드</span><b>' + p.stats.spd + '</b><b>' + cmp.stats.spd + '</b>' + deltaChip(p.stats.spd, cmp.stats.spd) + '</div>';
    rows += '<div class="cmp-row"><span>공격</span><b>' + p.stats.atk + '</b><b>' + cmp.stats.atk + '</b>' + deltaChip(p.stats.atk, cmp.stats.atk) + '</div>';
    rows += '<div class="cmp-row"><span>수비</span><b>' + p.stats.def + '</b><b>' + cmp.stats.def + '</b>' + deltaChip(p.stats.def, cmp.stats.def) + '</div>';
    rows += '<div class="cmp-row"><span>나이</span><b>' + p.age + '</b><b>' + cmp.age + '</b>' + deltaChip(p.age, cmp.age, true) + '</div>';
    var inLine = S.lineup.indexOf(cmp.id) >= 0;
    return '<div class="band">비교<span>내 스쿼드 동포지션 최고</span></div>' +
      '<div class="cmp-card">' +
      '<div class="cmp-head"><span class="cmp-self"><img src="' + DS.Art.headSrc(p) + '" alt=""><em>이 선수</em></span>' +
      '<span class="cmp-vs">VS</span>' +
      '<span class="cmp-other"><img src="' + DS.Art.headSrc(cmp) + '" alt=""><em>' + esc(shortName(cmp.name)) + (inLine ? ' · 주전' : ' · 백업') + '</em></span></div>' +
      '<div class="cmp-rows">' + rows + '</div>' +
      '<div class="tiny muted">초록 = 이 선수가 우세 · 빨강 = 내 기존 선수가 우세 (나이는 어린 쪽이 우세)</div></div>';
  }
  function potGaugeHTML(p) {
    var g = DS.potPct(p), capped = DS.atPotCap(p);
    /* v39 — 게이지의 '현재 OVR'은 실제 경기 적용 OVR(DS.ratingOf)로 통일한다.
       옛 세이브 중 기초 성장치(rawRating)가 잠재보다 큰 선수는 그 차이를 보조 문구로 설명한다. */
    var over = g.over > 0;
    return '<div class="potg' + (capped ? ' capped' : '') + (over ? ' over' : '') + '">' +
      '<div class="pg-top"><span>현재 OVR <b>' + g.applied + '</b></span><span>잠재 상한 <b>' + g.pot + '</b></span>' +
      (capped ? '<em class="pot-badge">잠재력 한계 도달</em>' : '<em class="pot-gap">+' + g.gap + ' 여유</em>') + '</div>' +
      '<div class="pg-bar"><i style="width:' + g.pct + '%"></i></div>' +
      (over ? '<div class="pg-over">잠재 상한(' + g.pot + ') 적용 중 · 기초 성장치 ' + g.raw +
        ' — 경기 OVR은 상한 ' + g.pot + '으로 계산되어 ' + g.applied + '입니다</div>' : '') +
      '<div class="pg-foot">' + (capped
        ? '상한에 닿았습니다 — 경기 EXP로는 능력치가 더 오르지 않고, 롤 진화·특훈 코스 특기만 남습니다'
        : '잠재력까지 ' + g.gap + ' 남았습니다 — 출전·특훈으로 채우세요') + '</div></div>';
  }
  /* v54 — 세부 세부 스탯 (2열) — 844×390 에서 스크롤 없이 읽히도록 압축
     v58 — 필드 7종 / GK 6종으로 목록이 갈린다(DS.subStatList). */
  /* v54 — 이적시장 매물 카드용 세부 스탯 한 줄(2줄 감김) */
  function subStatLine(p) {
    var s = DS.subStats(p), i, list = (DS.subStatList ? DS.subStatList(p) : (DS.SUBSTATS || [])), out = '';
    for (i = 0; i < list.length; i++) {
      out += '<span title="' + list[i].name + '">' + list[i].short + '<b>' + ((s && s[list[i].key]) || 0) + '</b></span>';
    }
    return '<div class="msub' + (DS.isGK && DS.isGK(p) ? ' gk' : '') + '">' + out + '</div>';
  }
  /* 옛 세이브의 p.subB 키(gk 등)도 제 이름으로 보여 준다 */
  function subStatName(key) {
    var st = DS.subStatOf ? DS.subStatOf(key) : null;
    return st ? st.name : key;
  }
  function subStatHTML(p) {
    var s = DS.subStats(p), i, key, row, cols = [[], []];
    var list = (DS.subStatList ? DS.subStatList(p) : (DS.SUBSTATS || []));
    var half = Math.ceil(list.length / 2), legend = [], lb = '';
    for (i = 0; i < list.length; i++) {
      key = list[i].key;
      var v = s ? (s[key] || 0) : 0;
      legend.push(list[i].short + ' ' + list[i].name);
      row = '<div class="sub8-row"><span class="sub8-lb" title="' + list[i].name + '">' + list[i].short + '</span>' +
        '<span class="sub8-bar"><i style="width:' + clamp(v, 0, 99) + '%;background:' + list[i].color + '"></i></span>' +
        '<span class="sub8-num">' + v + '</span></div>';
      cols[i < half ? 0 : 1].push(row);
    }
    /* 세부 이름 풀이 — 필드 7종 · GK 6종 모두 한 줄에 넣는다(844×390 에서 넘치지 않게 폰트 8px) */
    lb = legend.join(' · ');
    return '<div class="sub8' + (DS.isGK && DS.isGK(p) ? ' gk' : '') + '"><div class="sub8-col">' + cols[0].join('') + '</div>' +
      '<div class="sub8-col">' + cols[1].join('') + '</div></div>' +
      '<div class="tiny muted" style="margin-top:2px">' + lb +
      (function () {
        var b = p.subB || {}, tot = 0, best = null;
        for (var bk in b) { if (b.hasOwnProperty(bk)) { tot += b[bk]; if (!best || b[bk] > b[best]) { best = bk; } } }
        return tot ? ' · <b>레벨 보너스 +' + tot + '</b> (' + subStatName(best) + ' +' + b[best] + ')' : '';
      })() + '</div>';
  }
  /* v54 — 레전드 전용 필살기 배지 (선수 상세) */
  function legendSkillHTML(p) {
    var sk = DS.legendSkillOf(p);
    if (!sk) { return ''; }
    return '<div class="lg-skill" style="--lc:' + sk.color + '">' +
      '<span class="lgs-icon">' + sk.icon + '</span>' +
      '<span class="lgs-tx"><b>' + sk.name + '</b><em>' + sk.desc + ' · ' + sk.fx + '</em></span>' +
      '<span class="lgs-badge">LEGEND</span></div>';
  }
  function stat3HTML(p) {
    var s = p.stats || DS.statSheet(p);
    function row(lb, v, c) {
      return '<div class="st3-row"><span class="lb">' + lb + '</span>' +
        '<span class="gauge" style="--gc:' + c + '"><i style="width:' + clamp(v / 99 * 100, 0, 100) + '%;background:' + c + '"></i></span>' +
        '<span class="num">' + v + '</span></div>';
    }
    return '<div class="st3">' + row('스피드', s.spd, '#4aa8e0') + row('공격', s.atk, '#e2553f') + row('수비', s.def, '#2f8f62') + '</div>' +
      '<div class="tiny muted">기본기 — 스피드 ' + fmtStat(p, 's') + '/10 · 테크닉 ' + fmtStat(p, 't') + '/10 · 파워 ' + fmtStat(p, 'p') + '/10 · 포지션 가중치가 위 3종에 반영됩니다</div>';
  }
  /* v39 — 기본기는 정수 + 소수 성장잔량을 함께 보여 준다 (7.4/10 처럼) */
  function fmtStat(p, key) {
    var v = DS.effStat ? DS.effStat(p, key) : (p[key] || 1);
    return Math.abs(v - Math.round(v)) < 0.05 ? String(Math.round(v)) : v.toFixed(1);
  }
  function growthHTML(p) {
    var need = DS.expToNext(p.level || 0), exp = Math.max(0, Math.min(p.exp || 0, need));
    var pct = need ? clamp(exp / need * 100, 0, 100) : 0;
    var st = DS.ageStage(p.age), tm = DS.trainMultOf(p);
    /* v53 — 등급별 완숙 목표(동 26~27 · 은 25~26 · 금 24~25 · 레전드 22~23)와 지금 단계 */
    var ms = DS.matureState(p), mt = DS.matureOf(p);
    return '<div class="growth">' +
      '<div class="gr-row"><span>레벨</span><b>Lv.' + (p.level || 0) + '</b><em>' + st.name + ' ×' + st.expMult +
      ((p.mile && p.mile.length) ? ' · 마일스톤 ' + p.mile.join('/') : '') + '</em></div>' +
      '<div class="gr-row lv-reward"><span>다음 레벨</span><b>' + DS.nextLevelReward(p) + '</b>' +
      '<em>Lv.3 ' + (((p.mile || []).indexOf(3) >= 0) ? '✓' : '·') + ' Lv.5 ' +
      (((p.mile || []).indexOf(5) >= 0) ? '✓' : '·') + ' Lv.8 ' + (((p.mile || []).indexOf(8) >= 0) ? '✓' : '·') + '</em></div>' +
      '<div class="gr-bar"><i style="width:' + pct + '%"></i></div>'
      '<div class="gr-row"><span>완숙 목표</span><b>' + DS.matureText(p) + '</b><em>' + ms.name + (ms.desc ? ' · ' + ms.desc : '') + '</em></div>' +
      '<div class="gr-bar mar"><i style="width:' + clamp(ms.pct, 0, 100) + '%"></i></div>' +
      '<div class="gr-row"><span>경기 EXP</span><b>' + exp + ' / ' + need + '</b><em>누적 ' + (p.expTotal || 0) + '</em></div>' +
      '<div class="gr-bar"><i style="width:' + pct + '%"></i></div>' +
      '<div class="gr-row"><span>누적 성장</span><b>+' + (Math.round((p.dev || 0) * 10) / 10) + ' 포인트</b><em>훈련 성장 ×' + tm.toFixed(2) + '</em></div>' +
      (DS.youthBonusText && DS.youthBonusText(p) ? '<div class="gr-row"><span>유소년 배율</span><b>' + DS.youthBonusText(p) + '</b><em>' + (DS.youthBonusOn(p) ? '경기 EXP ×' + DS.YOUTH_EXP_MULT : '일반 선수와 동일') + '</em></div>' : '') +
      '<div class="gr-row"><span>통산 기록</span><b>' + (p.apps || 0) + '경기 · ' + (p.goals || 0) + '골 · ' + (p.assists || 0) + '도움</b></div>' +
      (p.posLog && p.posLog.length ? '<div class="gr-row"><span>포지션 변경</span><b>' + posLogText(p) + '</b>' +
        (p.posLog.length > 1 ? '<em>최근 ' + p.posLog.length + '건</em>' : '') + '</div>' : '') +
      '</div>';
  }
  /* v51 — 포지션 변경 이력 한 줄 (최신 1건 + 추가 건수) */
  function posLogText(p) {
    var log = p.posLog || [], e = log[0];
    if (!e) { return '—'; }
    return 'S' + e.s + ' ' + e.r + 'R ' + e.from + ' → ' + e.to;
  }
  function setSkillHTML(p) {
    var tr = DS.traitOf(p.trait), L = DS.lockOf(p.lock), fx = DS.lockFxOf(p.lock), i;
    var st = p.set || { pk: 1, fk: 1, ck: 1, cap: 1 };
    var chips = '';
    if (p.skill) { chips += '<span class="sk">' + esc(p.skill) + '</span>'; }
    if (p.trained && p.trained.length) {
      for (i = 0; i < p.trained.length && i < 3; i++) { chips += '<span class="sk">' + esc(p.trained[i]) + '</span>'; }
    }
    if (!chips) { chips = '<span class="tiny muted">특훈 코스로 익히는 특기가 아직 없습니다.</span>'; }
    return '<div class="set-g">' +
      '<div class="set-row"><span>특기</span><b>' + tr.name + '</b><em>' + tr.desc + '</em></div>' +
      '<div class="set-row"><span>성향</span><b style="color:' + L.color + '">' + L.name + '</b><em>' + fx.label + ' · ' + fx.trainLabel + '</em></div>' +
      '<div class="set-bars">' +
      statRowV('PK', st.pk, '#b662c9') + statRowV('FK', st.fk, '#4aa8e0') +
      statRowV('코너킥', st.ck, '#2f8f62') + statRowV('캡틴', st.cap, '#e8a33a') +
      '</div><div class="set-sk">' + chips + '</div></div>';
  }
  function statRowV(lb, v, c) {
    return '<div class="st3-row"><span class="lb">' + lb + '</span>' +
      '<span class="gauge"><i style="width:' + clamp(v / 10 * 100, 0, 100) + '%;background:' + c + '"></i></span>' +
      '<span class="num">' + v + '</span></div>';
  }

  /* ═════════ v38 — 커스텀 전술 지시 · 라커룸 분위기 UI ═════════ */
  var CTAC_ROWS = [
    { k: 'line', name: '수비 라인 높이', short: '라인',
      opts: ['아주 낮게', '낮게', '표준', '높게', '아주 높게'],
      note: '내리면 두 줄 블록이 골문을 지키고, 올리면 하프라인을 넘어 압박합니다 (v20 라인 지시와 합산)' },
    { k: 'press', name: '압박 강도', short: '압박',
      opts: ['소극', '낮음', '표준', '강함', '전방압박'],
      note: '볼 소유자에게 붙는 인원과 트리거 반경이 달라집니다' },
    { k: 'wide', name: '측면 전개 비중', short: '측면',
      opts: ['중앙 집중', '중앙', '표준', '측면', '폭 최대'],
      note: 'v35 양 사이드 AI 흐름을 유지한 채 측면/중앙 패스 가중치만 밀어 줍니다' }
  ];
  /* v123 — 공격 성향 한글 라벨(마이팀 전술·지시 칩 · 저장칸 요약) */
  var MEN_KO = { defensive: '수비적', balanced: '균형', attacking: '공격적', allout: '총공세' };
  function ctacVal(k) {
    if (!S.ctac) { S.ctac = { line: 50, press: 50, wide: 50 }; }
    var v = S.ctac[k];
    return typeof v === 'number' ? clamp(v, 0, 100) : 50;
  }
  function ctacIdx(k) { return Math.round(ctacVal(k) / 25); }
  /* v40 — 원터치 프리셋 4종 (3축을 한 번에). 값은 5단계(0/25/50/75/100)에 맞춘다. */
  var CTAC_PRESETS = [
    { k: 'std', name: '표준', m: 'balanced', v: { line: 50, press: 50, wide: 50 } },
    { k: 'high', name: '하이프레스', m: 'attacking', v: { line: 75, press: 100, wide: 50 } },
    { k: 'counter', name: '선수비 역습', m: 'defensive', v: { line: 25, press: 25, wide: 50 } },
    { k: 'wing', name: '측면 공세', m: 'attacking', v: { line: 50, press: 50, wide: 100 } }
  ];
  /* v123 — 마이팀 커스텀 전술(3축) ↔ 경기 중 터치라인 지시(S.touch) 동기화.
     호진님 제보: "커스텀 전술지시를 저장을 했는데 여긴 그대로야"
     마이팀에서 바꾼 건 S.ctac(line·press·wide)뿐이고 S.touch 는 그대로여서,
     경기 중 [터치라인 지시] 드로어는 예전 성향·압박·라인을 계속 보여 줬다.
       · 라인  ≤25 내리기 / ≤60 표준 / >60 올리기
       · 압박  ≤25 낮음   / ≤60 보통 / >60 전방 압박
     저장칸(ctacSaves)에는 touch 도 함께 담고, 옛 저장칸(touch 없음)은 이 매핑으로 되살린다. */
  function ctacTouchMap(line, press) {
    var ln = (typeof line === 'number') ? line : 50, pr = (typeof press === 'number') ? press : 50;
    return {
      line: ln <= 25 ? 'deep' : (ln <= 60 ? 'standard' : 'high'),
      pressing: pr <= 25 ? 'low' : (pr <= 60 ? 'normal' : 'high')
    };
  }
  function ctacTouchSync(slot) {
    if (!S.ctac) { S.ctac = { line: 50, press: 50, wide: 50 }; }
    if (!S.touch || typeof S.touch !== 'object') { S.touch = touchInit(); }
    var m = ctacTouchMap(ctacVal('line'), ctacVal('press')), st = (slot && slot.touch) ? slot.touch : null;
    S.touch.line = st ? touchValid('line', st.line, m.line) : m.line;
    S.touch.pressing = st ? touchValid('pressing', st.pressing, m.pressing) : m.pressing;
    var mf = (slot && slot.m) ? slot.m : (st ? st.mentality : null);
    if (mf) { S.touch.mentality = touchValid('mentality', mf, S.touch.mentality); }
    if (DS.Match && DS.Match.running) {
      if (DS.Match.setTouch) {
        DS.Match.setTouch('line', S.touch.line);
        DS.Match.setTouch('pressing', S.touch.pressing);
      }
      if (DS.Match.setCustomTactics) { DS.Match.setCustomTactics(S.ctac); }
    }
    return S.touch;
  }
  function ctacApply(vals, msg) {
    if (!vals) { return; }
    if (!S.ctac) { S.ctac = { line: 50, press: 50, wide: 50 }; }
    S.ctac.line = clamp(Math.round(vals.line), 0, 100);
    S.ctac.press = clamp(Math.round(vals.press), 0, 100);
    S.ctac.wide = clamp(Math.round(vals.wide), 0, 100);
    ctacTouchSync(vals);
    save();
    renderSquad();
    if (msg) { toast(msg); }
  }
  /* v94 — 감독 편의 패스: 내 전술 저장칸 1 → 3 (슬롯 2·3은 패스 보유 시에만 보인다) */
  function ctacSlotGet(n) {
    if (n === 1) { return S.ctacSave || ((S.ctacSaves && S.ctacSaves[0]) || null); }
    return (S.ctacSaves && S.ctacSaves[n - 1]) || null;
  }
  function ctacSlotSet(n, v) {
    if (!Array.isArray(S.ctacSaves)) { S.ctacSaves = [null, null, null]; }
    S.ctacSaves[n - 1] = v;
    if (n === 1) { S.ctacSave = v; }
  }
  function ctacSlotsHTML() {
    var nSlot = (DS.IAP && DS.IAP.presetSlots) ? DS.IAP.presetSlots() : 1;
    var i, v, h = '';
    for (i = 1; i <= nSlot; i++) {
      v = ctacSlotGet(i);
      h += '<div class="ctac-slot' + (v ? ' has' : '') + '"><b>' + i + '</b>' +
        '<button class="ctac-sv-btn" data-act="ctacsave" data-n="' + i + '" title="슬롯 ' + i + '에 지금 전술 저장">💾</button>' +
        '<button class="ctac-sv-btn' + (v ? '' : ' off') + '" data-act="ctacload" data-n="' + i + '"' + (v ? '' : ' disabled') + ' title="슬롯 ' + i + ' 불러오기">↩</button>' +
        '<em>' + (v ? (v.touch && v.touch.mentality ? MEN_KO[v.touch.mentality] + ' · ' : '') +
          '라인 ' + v.line + ' · 압박 ' + v.press + ' · 측면 ' + v.wide : '빈 칸') + '</em></div>';
    }
    if (nSlot < 3) {
      h += '<div class="ctac-slot lock" title="감독 편의 패스로 3칸까지 늘립니다"><b>2·3</b><span>감독 편의 패스로 3칸</span>' +
        (iapShopOn() ? '<button class="ctac-sv-btn up" data-act="iap" data-tab="pass">🛒</button>' : '') + '</div>';
    }
    return h;
  }
  function ctacHTML() {
    var html = '', i, j, r, cur, pre = '';
    /* v123 — 호진님: "커스텀에도 공격적 수비적 부분도 넣고".
       공격 성향(수비적·균형·공격적·총공세)을 여기서도 고른다 — 값은 경기 중 터치라인 지시와 같은 S.touch.mentality.
       저장칸(💾)에도 함께 담기고, 프리셋에도 성향이 붙는다. */
    var men = (S.touch && S.touch.mentality) || touchInit().mentality, menBtns = '', menLb = '';
    var mg = null;
    for (i = 0; i < TOUCH_GROUPS.length; i++) { if (TOUCH_GROUPS[i].k === 'mentality') { mg = TOUCH_GROUPS[i]; } }
    if (mg) {
      for (j = 0; j < mg.opts.length; j++) {
        if (mg.opts[j][0] === men) { menLb = mg.opts[j][1]; }
        menBtns += '<button class="' + (mg.opts[j][0] === men ? 'on' : '') + '" data-act="ctactouch" data-k="mentality" data-v="' +
          mg.opts[j][0] + '" aria-label="공격 성향 ' + mg.opts[j][1] + '">' + mg.opts[j][1] + '</button>';
      }
      html += '<div class="ctac-row ctac-men"><div class="ctac-lb"><span>공격 성향</span><b>' + (menLb || '균형') + '</b></div>' +
        '<div class="ctac-men-seg">' + menBtns + '</div></div>';
    }
    for (i = 0; i < CTAC_ROWS.length; i++) {
      r = CTAC_ROWS[i]; cur = ctacIdx(r.k);
      html += '<div class="ctac-row"><div class="ctac-lb"><span>' + r.name + '</span><b>' + r.opts[cur] + '</b></div>' +
        '<div class="ctac-seg" data-ctac="' + r.k + '">';
      for (j = 0; j < 5; j++) {
        html += '<button class="' + (j === cur ? 'on' : '') + '" data-act="ctac" data-k="' + r.k + '" data-v="' + (j * 25) + '" aria-label="' + r.name + ' ' + r.opts[j] + '">' +
          '<i></i></button>';
      }
      html += '</div></div>';
    }
    for (i = 0; i < CTAC_PRESETS.length; i++) {
      r = CTAC_PRESETS[i];
      var isOn = (ctacVal('line') === r.v.line && ctacVal('press') === r.v.press && ctacVal('wide') === r.v.wide &&
        ((S.touch && S.touch.mentality) || 'balanced') === r.m);
      pre += '<button class="ctac-pre-btn' + (isOn ? ' on' : '') + '" data-act="ctacpreset" data-k="' + r.k + '">' + r.name + '</button>';
    }
    return html +
      '<div class="ctac-pre"><span class="ctac-pre-lb">원터치 프리셋</span><div class="ctac-pre-row">' + pre + '</div></div>' +
      '<div class="ctac-sv">' + ctacSlotsHTML() + '</div>' +
      '<div class="tiny muted" style="margin-top:3px">경기 중에 바꿔도 즉시 반영됩니다 · 세이브에 저장됩니다</div>';
  }
  /* v106 — '팀 분위기(사기)' 카드를 '팀 체력' 카드로 바꿨다. 사기 수치·결정력 배지는 없앴다. */
  function moodHTML(compact) {
    var st = starters(), i, sum = 0, n = 0, f = S.form || [], dots = '', low = 0;
    for (i = 0; i < st.length; i++) { if (st[i]) { sum += condOf(st[i]); n += 1; } }
    low = tiredCount();
    var avg = n ? Math.round(sum / n) : 0;
    for (i = 0; i < f.length; i++) {
      dots += '<i class="md-dot ' + (f[i] === 'W' ? 'w' : (f[i] === 'D' ? 'd' : 'l')) + '">' + (f[i] === 'W' ? '승' : (f[i] === 'D' ? '무' : '패')) + '</i>';
    }
    if (!f.length) { dots = '<span class="tiny muted">아직 경기 기록이 없습니다</span>'; }
    var cls = condClass(avg), label = avg >= 85 ? '매우 좋음' : (avg >= 60 ? '양호' : (avg >= 30 ? '피로' : '위험'));
    return '<div class="mood">' +
      '<div class="md-top"><span class="md-label st-' + cls + '">선발 평균 체력</span>' +
      '<b class="md-score st-' + cls + '">' + avg + '</b><em>/100</em>' +
      '<span class="md-raw">지친 선수 <b>' + low + '</b>명</span></div>' +
      '<div class="cond-bar" style="margin-top:4px"><i class="' + (cls === 'lo' ? 'low' : '') + '" style="width:' + clamp(avg, 0, 100) + '%"></i></div>' +
      '<div class="md-form" style="margin-top:4px">' + dots + '</div>' +
      (compact ? '' : '<div class="md-note">' + label + ' — 경기에 뛴 선수만 체력이 줄고, 벤치에서 쉰 선수는 +' + DS.V106.benchRecover + ' 회복합니다</div>') +
      '<div class="md-mult">전술 시너지 <b>' + (lockSynText() || '없음') + '</b> · 무료 휴식 ' + (restAvailable() ? '가능' : '사용함') + '</div></div>';
  }
  function lockSynText() {
    var syn = DS.lockSynergy(starters()), out = [], i;
    for (i = 0; i < syn.length; i++) { out.push(syn[i].name + ' ' + syn[i].count + '인'); }
    return out.join(' · ');
  }
  /* v38 — 클럽 탭 1군 선수단 명부: 어느 화면에서든 선수를 눌러 상세로 들어갈 수 있게 */
  function rosterHTML() {
    var list = S.squad.slice().sort(function (a, b) { return DS.ratingOf(b) - DS.ratingOf(a); });
    var html = '', i, p, L;
    for (i = 0; i < list.length; i++) {
      p = list[i]; L = DS.lockOf(p.lock);
      html += '<div class="rs-row pclick" data-act="player" data-id="' + p.id + '" role="button" tabindex="0">' +
        '<span class="rs-ph"><img src="' + DS.Art.headSrc(p) + '" alt=""></span>' +
        /* v44 (B3) — 1열·2행: 이름이 말제임으로 사라지지 않게 이름은 첫 행, 잠재·성향은 둘째 행 */
        '<span class="rs-body">' +
        '<span class="rs-nm">' + tierDot(p) + ' ' + esc(shortName(p.name)) + '<em>' + p.pos + ' · Lv.' + (p.level || 0) + '</em></span>' +
        '<span class="rs-sub"><span class="rs-pot">잠재 ' + DS.potOf(p) + (DS.atPotCap(p) ? ' <b class="rs-cap">MAX</b>' : '') + '</span>' +
        '<span class="rs-lk" style="color:' + L.color + '">' + L.name + '</span>' + formChipHTML(p, 'rs-fm') +
        (DS.isVeteran(p) ? '<span class="rs-vet">🎖 코치</span>' : '') + '</span>' +
        '<span class="rs-cond">' + condPipHTML(p, 'cond-rs') + '<em class="' + condClass(condOf(p)) + '">' + condOf(p) + '</em></span>' +
        '</span>' +
        '<span class="rs-ov">' + DS.ratingOf(p) + '</span></div>';
    }
    return '<div class="card span2"><div class="card-head"><b>1군 선수단 ' + list.length + '명</b><span class="meta">눌러서 상세 · 잠재 · 성향</span></div>' +
      '<div class="rs-grid rs-2col">' + html + '</div></div>';
  }

  /* v80 — 선수 상세의 베테랑 블록 */
  function veteranInfoHTML(p) {
    if (!DS.isVeteran(p)) { return ''; }
    var pc = playingCoach(), vt = DS.veteranTag(p), vb = DS.veteranNousBonus(p) || {};
    var inFirst = S.lineup.indexOf(p.id) >= 0 || S.bench.indexOf(p.id) >= 0;
    var same = DS.coachPosGroup && pc.groups[DS.coachPosGroup(p.pos)];
    return '<div class="band">베테랑<span>베테랑 · 플레잉 코치</span></div>' +
      '<div class="card tight vet-box" style="margin:0 0 8px">' +
      '<div class="row between" style="margin-bottom:4px">' + vetBadgeHTML(p) +
      '<span class="chip ' + (inFirst ? 'lime' : '') + '">' + (inFirst ? '1군 등록 · 효과 발동' : '1군 미등록') + '</span></div>' +
      '<div class="tiny">' + vt.icon + ' <b>' + vt.name + '</b> — ' + esc(vt.line) + '</div>' +
      '<div class="vet-fx">' +
      '<div class="rline"><span>팀 슬럼프 방어</span><b style="margin-left:auto">+' + pc.formGuard + '</b></div>' +
      '<div class="rline"><span>유망주 경기 EXP</span><b style="margin-left:auto">+' + Math.round(DS.veteranExpMult({ age: 20, pos: p.pos, rarity: 'dong' }, pc) * 100 - 100) + '%' + (same ? ' (같은 포지션군 최대)' : '') + '</b></div>' +
      '<div class="rline"><span>노련미 보정</span><b style="margin-left:auto">패스 +' + (vb.pas || vb.pos || 0) + ' · 자리선정 +' + (vb.def || vb.kck || 0) + '</b></div>' +
      '<div class="rline"><span>후반 60분 조커</span><b style="margin-left:auto">노련한 경기 조율 · 체력 ' + DS.VET.jokerStam + ' 회복</b></div>' +
      '</div>' +
      '<div class="tiny muted">주력·체력·피지컬은 나이만큼 빠지고, 대신 패스·시야·자리선정이 남습니다. 풀타임보다 후반 조커·플레잉 코치로 값어치가 큽니다.</div>' +
      '</div>';
  }

  function playerModal(p, opts) {
    if (!p) { return; }
    opts = opts || {};
    var inSquad = S.squad.indexOf(p) >= 0;
    var rt = DS.ratingOf(p), L = DS.lockOf(p.lock), role = DS.roleOf(p.role);
    var inYouth = !inSquad && (function () { try { return !!youthById(p.id); } catch (e) { return false; } })();
    var body =
      '<div class="pd-hero v38">' +
      '<div class="pd-art v38"><img src="' + DS.Art.portraitSrc(p) + '" alt="" draggable="false"></div>' +
      '<div class="pd-info">' +
      '<div class="pd-nick">\'' + esc(p.nickname) + '\'</div>' +
      '<div class="pd-name">' + tierDot(p) + ' ' + esc(p.name) + ' <small>' + p.age + '세</small></div>' +
      '<div class="pd-line">' + posBadge(p.pos, p.pos + ' · ' + DS.POS[p.pos].name) +
      footChip(p) +
      '<span class="chip" style="background:' + L.color + '26;color:' + L.color + '">성향 ' + L.name + '</span>' +
      (role ? '<span class="chip lime">' + role.name + '</span>' : '') +
      (p.allRounder ? '<span class="chip utility" title="올라운더 — 5개 포지션 적성 8~9 (페널티 0)">🔄 올라운더</span>' : '') +
      (p.natTitle ? '<span class="chip nat9" title="국가대표 차출 — 대회 활약으로 몸값·OVR이 올랐습니다">🎖 ' + esc(p.natTitle) + (p.natCap > 1 ? ' ' + p.natCap : '') + '</span>' : '') +
      (function () { var ls = DS.legendSkillOf(p); return ls ? '<span class="chip legend">' + ls.icon + ' ' + ls.name + '</span>' : ''; })() +
      (p.lv5 ? '<span class="chip mile">Lv.5 특화</span>' : '') +
      (p.lv8 ? '<span class="chip mile">Lv.8 마스터</span>' : '') +
      (function () {
        var st = DS.ageStage(p.age);
        return '<span class="age-badge" style="color:' + st.color + ';border-color:' + st.color + '66">' + st.name + ' ×' + st.expMult + '</span>' +
          (DS.isYouthOrigin(p) ? '<span class="age-badge youth">유망주 ×' + DS.YOUTH_EXP_MULT.toFixed(1) + '</span>' : '') +
          '<span class="age-badge mat" style="color:#2a6b97;border-color:#2a6b9755">' + DS.matureText(p) + '</span>';
      })() + '</div>' +
      '<div class="row" style="align-items:flex-end;gap:8px"><div class="pd-ov">' + rt + '<small>OVR</small></div>' +
      '<div class="tiny" style="color:rgba(233,244,221,.6);padding-bottom:2px">' + DS.RARITY[p.rarity].name + ' · ' + p.tenure + '기수 · Lv.' + (p.level || 0) + '</div></div>' +
      '<div class="pd-rows"><div><span>타입</span>' + esc(p.playType) + '</div><div><span>신장</span>' + p.height + 'cm</div></div>' +
      '<div class="pd-rows"><div><span>성장 곡선</span>' + DS.ageStage(p.age).age + '</div>' +
      '<div><span>잠재</span>' + (p.pot || '—') + '</div><div><span>등번호</span>' + (p.number || '—') + '</div></div>' +
      '</div></div>' +

      potGaugeHTML(p) +

      /* v106 — 개인 체력(초록/노랑/빨강) */
      (inSquad ? '<div class="pd-cond"><span class="pd-cond-l">체력</span>' +
        '<span class="cond-bar pd-cond-bar"><i class="' + (condClass(condOf(p)) === 'lo' ? 'low' : '') + '" style="width:' + condOf(p) + '%"></i></span>' +
        '<b class="' + condClass(condOf(p)) + '">' + condOf(p) + '</b><span class="tiny muted">/100</span></div>' : '') +

      /* v80 — 베테랑: 플레잉 코치 배지 · 노련미 각성(후반 조커) */
      veteranInfoHTML(p) +

      /* v78 — 선수 기복(폼): 상태·게이지·최근 5경기 평점 */
      formBandHTML(p) +

      (opts.cmp || opts.market ? compareCardHTML(p) : '') +

      '<div class="band">능력치<span>' + (DS.isGK && DS.isGK(p) ? '골키퍼 전용 6대 능력치' : '세부 능력치 7종') + '</span></div>' +
      stat3HTML(p) +
      subStatHTML(p) +
      legendSkillHTML(p) +
      (DS.isGK && DS.isGK(p) ? gkPosHTML(p) : aptMap(p)) +
      aptSlotNote(p) +
      (inSquad ? posChangeHTML(p) : '') +

      '<div class="band">특기<span>세트 특기 · 세트피스</span></div>' +
      setSkillHTML(p) +

      '<div class="band">성장<span>성장 이력</span></div>' +
      growthHTML(p) +
      ((p.age || 0) >= DS.AGING_START ? '<div class="pd-decline">🕰 <b>' + p.age + '세 노쇠 구간</b> — 주전으로 뛰어도 성장 대신 경기마다 서서히 능력치가 내려갑니다(현재 노쇠 ' + (p.declineTickN || p.ageTick || 0) + '회). 유소년 승격으로 세대교체를 준비하세요.</div>' : '') +

      passiveHTML(p) +

      '<div class="band">역할<span>현대 롤 · 라커룸 성향</span></div>' +
      '<div class="tiny muted" style="line-height:1.55">' + (role ? '<b>' + role.name + '</b> — ' + role.desc : '아직 롤이 없습니다. Lv.3이 되면 롤을 선택해 진화할 수 있습니다.') +
      (role && DS.roleBonusOf(p) ? evoGainHTML(role, true, p) +
        '<span style="font-size:8px;color:#3c6414">롤 진화 상승치 — 레벨업·시즌 전환에도 유지됩니다</span>' : '') +
      '<br><b style="color:' + L.color + '">' + L.name + '</b> — ' + L.desc + ' <span style="color:#3c6414">(' + DS.lockFxOf(p.lock).label + ')</span></div>' +

      '<div class="band">선수 이야기<span>' + esc(p.nickname) + '</span></div>' +
      '<div class="pd-story">' + (p.skill ? '<span class="sk">' + esc(p.skill) + '</span>' : '') + DS.storyFor(p, S.club.name) + '</div>' +

      (inSquad ?
        '<div class="pd-edit">' +
        '<label>이름<input id="pd-name" maxlength="8" value="' + esc(p.name) + '"></label>' +
        '<label style="flex:0 0 76px">등번호<input id="pd-num" type="number" min="1" max="99" value="' + p.number + '"></label>' +
        '<button class="btn primary" data-act="saveplayer" data-id="' + p.id + '">저장</button></div>' +
        '<button class="btn dark wide" style="margin-top:8px" data-act="evolve" data-id="' + p.id + '"' + (canEvolve(p) ? '' : ' disabled aria-disabled="true"') + '>' +
        (canEvolve(p) ? '롤 진화 · ' + fmt(EVO_COST) : '롤 진화 · Lv.' + evoNeed(p) + '부터') + '</button>' +
        /* v105 (B6) — 사탕 리포트: "스쿼드 화면에 성인 방출 버튼 없음".
           선수 상세창에서 바로 방출할 수 있게 확인 모달로 잇는 빨간 버튼을 둔다. */
        '<button class="btn rel wide" style="margin-top:6px" data-act="releaseask" data-id="' + p.id + '">' +
        '선수 방출 · ' + fmt(Math.round(DS.marketValue(p) * 0.92 / 50) * 50) + ' 회수</button>'
        : (inYouth ? '<div class="empty-note">유소년 아카데미 선수입니다. 코칭으로 키워 1군에 승격할 수 있어요.</div>'
          : '<div class="empty-note">영입 전 후보 선수입니다. 이적시장에서 영입하면 이름과 등번호를 바꿀 수 있어요.</div>'));

    setSheet('선수 상세 · ' + esc(p.pos), body, 'v38');
    paintEmblems(document.getElementById('modal'));
  }

  /* v26c ① — 덱 편성 모달은 '덱 편성'으로 처음 열 때만 S.deck에서 초기화한다.
     예전에는 매 렌더마다 deckDraft = S.deck.slice()를 다시 해서, 카드를 눌러
     deckpick → deckModal() 재렌더로 들어오는 순간 방금 고른 변경이 사라졌다. */
  function deckModal() {
    if (!deckDraft) { deckDraft = S.deck.slice(); }
    var cards = '', i, d, on;
    for (i = 0; i < DS.CARDS.length; i++) {
      d = DS.CARDS[i];
      on = deckDraft.indexOf(d.key) >= 0;
      cards += '<button class="deckrow' + (on ? ' on' : '') + '" data-act="deckpick" data-k="' + d.key + '">' +
        '<span class="dr-art" style="--cc:' + d.color + '">' + DS.tacticArtHTML(d.key) +
        '<em style="color:' + d.color + '">' + d.tag + '</em></span>' +
        '<span class="dtxt"><b>' + d.name + ' <em>M ' + d.cost + '</em>' +
        (DS.NEW_CARDS && DS.NEW_CARDS.indexOf(d.key) >= 0 ? ' <i class="newtag">NEW</i>' : '') + '</b><span>' + d.desc + '</span></span>' +
        '<span class="dstate' + (on ? ' on' : '') + '">' + (on ? '편성' : '추가') + '</span></button>';
    }
    setSheet('전술 카드 덱 · ' + deckDraft.length + '/6',
      '<div class="tiny muted" style="margin-bottom:6px">경기 중 손패는 덱에서 ' + Math.min(3, deckDraft.length) + '장' +
      (deckDraft.length < 3 ? '만(덱이 ' + deckDraft.length + '장) 뽑힙니다' : '이 뽑힙니다') +
      '. 모멘텀을 모아 원하는 타이밍에 발동하세요.</div>' +
      cards +
      '<button class="btn primary wide" style="margin-top:8px" data-act="decksave">덱 저장</button>');
  }

  /* v21b ② — 지금 레벨에서 열 수 있는(현재 롤과 다른) 롤이 하나라도 있어야 진화 가능 */
  function canEvolve(p) {
    if (!p) { return false; }
    var list = DS.rolesFor(p.pos), lv = p.level || 0, i;
    for (i = 0; i < list.length; i++) {
      if (list[i].key === p.role) { continue; }
      if (lv >= list[i].need) { return true; }
    }
    return false;
  }
  function evoNeed(p) {
    var list = p ? DS.rolesFor(p.pos) : [], need = 3, i;
    for (i = 0; i < list.length; i++) {
      if (list[i].key === p.role) { continue; }
      need = Math.min(need, list[i].need);
    }
    return need;
  }

  /* v57 — 롤 진화 모달.
     유저 요청 두 가지를 같이 해결했다:
       ① "롤 진화시 뭐가 플러스 되는지 알고싶어" — 모든 롤 행에 **영구 상승치 칩**과 **진화 비용**을 붙였다.
       ② "움직임 설명도 모르는 사람이 많으니" — 어려운 용어 대신 "경기 중 이 선수가 어디로 뛰고
          무엇을 하는지"를 쉽게 적은 설명(DS.ROLES desc · run)을 붙였다. */
  /* v58 — 롤 상승치 이름은 선수에 따라 달라진다: GK 는 def→위치선정 · pas→킥·배급 · gk→반사신경 */
  function gainLabelFor(p, key, defLabel) {
    if (DS.isGK && DS.isGK(p)) {
      if (key === 'def') { return '위치선정'; }
      if (key === 'pas') { return '킥·배급'; }
      if (key === 'gk') { return '반사신경'; }
    }
    return defLabel;
  }
  function evoGainHTML(r, on, p) {
    var list = DS.roleGainList(r), out = '', i, g;
    for (i = 0; i < list.length; i++) {
      g = list[i];
      out += '<span class="evo-chip' + (on ? ' on' : '') + '">+' + gainLabelFor(p, g.k, g.label) + ' ' + g.v + '</span>';
    }
    return out ? '<div class="evo-gain">' + out + '</div>' : '';
  }

  function evolveModal(p) {
    var list = DS.rolesFor(p.pos), html = '', i, r, owned, can, reason, now = DS.roleBonusOf(p);
    var cur = DS.roleOf(p.role);
    for (i = 0; i < list.length; i++) {
      r = list[i];
      owned = p.role === r.key;
      can = (p.level || 0) >= r.need && S.money >= EVO_COST && !owned;
      reason = owned ? '적용 중' : ((p.level || 0) < r.need ? 'Lv.' + r.need + ' 필요' : (S.money < EVO_COST ? '금화 부족' : '진화하기'));
      html += '<div class="evo-row' + (owned ? ' on' : '') + '">' +
        '<div class="evo-main">' +
        '<div class="evo-nm">' + r.name + ' <span class="tiny muted">' + r.en + '</span>' +
        (owned ? ' <span class="evo-tag">지금 롤</span>' : '') + '</div>' +
        '<div class="evo-desc">' + r.desc + '</div>' +
        '<div class="evo-run">🏃 경기 중 — ' + r.run + '</div>' +
        evoGainHTML(r, owned, p) +
        '</div>' +
        '<div class="evo-side">' +
        '<button class="btn sm ' + (owned ? 'ghost' : (can ? 'primary' : 'ghost')) + '" data-act="evolvepick" data-p="' + p.id + '" data-k="' + r.key + '" ' + (can ? '' : 'disabled') + '>' + reason + '</button>' +
        '<span class="evo-cost">💰 ' + fmt(EVO_COST) + '</span>' +
        '</div></div>';
    }
    var nowTxt = '';
    if (cur && now) {
      nowTxt = '<div class="evo-now"><b>지금 적용 중 · ' + cur.name + '</b>' + evoGainHTML(cur, true, p) +
        '<span class="tiny muted">레벨업·시즌이 바뀌어도 이 상승치는 그대로 남습니다.</span></div>';
    } else if (cur) {
      nowTxt = '<div class="evo-now"><b>지금 롤 · ' + cur.name + '</b><span class="tiny muted">아직 상승치가 없습니다. 진화하면 아래 상승치가 붙습니다.</span></div>';
    }
    setSheet('롤 진화 · ' + esc(p.name),
      '<div class="row" style="margin-bottom:8px;gap:8px"><span style="width:54px;height:54px;border-radius:50%;overflow:hidden;background:#e6e1d1;flex:0 0 auto"><img src="' + DS.Art.headSrc(p) + '" style="width:100%;height:100%;object-fit:cover"></span>' +
      '<div><div class="b" style="font-size:13px">' + esc(p.name) + ' · ' + p.pos + '</div>' +
      '<div class="tiny muted">Lv.' + (p.level || 0) + ' · 보유 ' + fmt(S.money) + ' · 진화 1회 ' + fmt(EVO_COST) + '</div></div></div>' +
      nowTxt +
      html +
      '<div class="evo-note">' +
      '<div>· 진화하면 <b>스피드·공격·수비</b>와 <b>세부 능력치</b>' +
      (DS.isGK && DS.isGK(p) ? '(반사신경·킥·배급·위치선정)' : '(결정력·패스·드리블·크로스·몸싸움)') +
      '가 올라가고, <b>레벨업·시즌이 바뀌어도 계속 유지</b>됩니다.</div>' +
      '<div>· 다른 롤로 다시 진화하면 상승치는 <b>새 롤의 것으로 바뀝니다</b>(여러 번 진화해도 겹쳐 쌓이지 않습니다).</div>' +
      '<div>· 종합 능력치(OVR)·잠재력은 그대로입니다 — 상승치는 경기력(슛 정확도·태클·패스 등)에 직접 반영됩니다.</div>' +
      '<div>· 금화 ' + fmt(EVO_COST) + '원이 <b>진화할 때마다</b> 차감됩니다. 특훈으로 레벨을 올리면 더 많은 롤이 열립니다(Lv.3 · Lv.4).</div>' +
      '</div>');
  }

  function roleModal() {
    var st = starters(), rows = '', i;
    var defs = [
      { k: 'cap', tag: 'CAP', name: '주장', desc: '경기 집중력 · 통솔' },
      { k: 'fk', tag: 'FK', name: '프리킥', desc: '직접 프리킥 담당' },
      { k: 'ck', tag: 'CK', name: '코너킥', desc: '코너킥 담당' },
      { k: 'pk', tag: 'PK', name: '페널티킥', desc: 'PK 키커' }
    ];
    for (i = 0; i < defs.length; i++) {
      var d = defs[i], cur = byId(S.roles[d.k]);
      rows += '<div class="role-row"><span class="chip lime">' + d.tag + '</span>' +
        '<div style="flex:1 1 auto;min-width:0"><div class="nm">' + (cur ? esc(cur.name) : '미지정') + '</div><div class="ds">' + d.name + ' · ' + d.desc + '</div></div>' +
        '<button class="btn ghost sm" data-act="roleopen" data-k="' + d.k + '">변경</button></div>';
      if (rolePick === d.k) {
        var picks = '';
        for (var j = 0; j < st.length; j++) {
          picks += '<button class="' + (S.roles[d.k] === st[j].id ? 'on' : '') + '" style="margin:2px" data-act="roleset" data-k="' + d.k + '" data-id="' + st[j].id + '">' +
            st[j].pos + ' ' + esc(shortName(st[j].name)) + '</button>';
        }
        rows += '<div class="role-pick" style="display:flex;flex-wrap:wrap;gap:3px;padding:4px 0">' + picks + '</div>';
      }
    }
    setSheet('역할 선택 · CAP / FK / CK / PK',
      '<div class="tiny muted" style="margin-bottom:6px">선발 11명 중에서 지정합니다. 주장은 통솔, 키커는 세트피스 능력이 반영됩니다.</div>' +
      rows + '<button class="btn dark wide" style="margin-top:8px" data-act="autorole">능력치 기준 자동 지정</button>');
  }

  function evolveListModal() {
    var st = starters(), rows = '', i;
    for (i = 0; i < st.length; i++) {
      var r = DS.roleOf(st[i].role);
      var canEvo2 = canEvolve(st[i]), needLv2 = evoNeed(st[i]);
      rows += '<div class="role-row">' +
        '<span class="minihead" style="width:30px;height:30px"><img src="' + DS.Art.headSrc(st[i]) + '"></span>' +
        '<div style="flex:1 1 auto;min-width:0"><div class="nm">' + tierDot(st[i]) + ' ' + esc(st[i].name) + ' <span class="tiny muted">' + st[i].pos + ' · Lv.' + (st[i].level || 0) + '</span></div>' +
        '<div class="ds">' + (r ? r.name : (canEvo2 ? '롤 없음 · 진화 가능' : '롤 없음 · Lv.' + needLv2 + ' 필요')) + '</div></div>' +
        '<button class="btn sm ' + (canEvo2 ? (r ? 'ghost' : 'primary') : 'ghost locked') + '" data-act="evolve" data-id="' + st[i].id + '"' + (canEvo2 ? '' : ' disabled aria-disabled="true"') + '>' +
        (canEvo2 ? (r ? '변경' : '진화') : 'Lv.' + needLv2) + '</button></div>';
    }
    setSheet('롤 진화 · 선발 11명',
      '<div class="tiny muted" style="margin-bottom:6px">선수를 선택해 현대 롤로 진화시키세요. Lv.3 / Lv.4부터 열립니다.</div>' + rows);
  }

  function scoutModal(cand) {
    ioState.candId = cand.id;
    var outList = '', i, p;
    var list = S.squad.slice().sort(function (a, b) { return DS.ratingOf(a) - DS.ratingOf(b); });
    for (i = 0; i < list.length; i++) {
      p = list[i];
      outList += '<button class="out-item' + (ioState.outId === p.id ? ' on' : '') + '" style="display:flex;width:100%;align-items:center;gap:5px;padding:6px;border-radius:8px;border:1px solid ' + (ioState.outId === p.id ? 'var(--lime2)' : 'var(--line)') + ';background:' + (ioState.outId === p.id ? 'rgba(200,241,105,.25)' : 'var(--card2)') + ';margin-bottom:3px;text-align:left" data-act="outpick" data-id="' + p.id + '">' +
        '<span class="minihead" style="width:26px;height:26px"><img src="' + DS.Art.headSrc(p) + '"></span>' +
        '<span style="flex:1 1 auto;font-size:10px;font-weight:700;min-width:0;white-space:nowrap;overflow:hidden;text-overflow:ellipsis">' + esc(p.name) + '</span>' +
        posBadge(p.pos) + '<span style="font-size:9.5px;font-weight:900;color:#4f7d13">' + DS.ratingOf(p) + '</span></button>';
    }
    var outP = ioState.outId ? byId(ioState.outId) : null;
    var body =
      '<div class="row" style="gap:8px;padding:8px;border-radius:11px;background:#f1ecdd;margin-bottom:8px">' +
      '<span style="width:62px;height:70px;flex:0 0 auto;display:flex;align-items:flex-end;justify-content:center;border-radius:9px;background:linear-gradient(160deg,#e9f3d5,#d8e6bd);overflow:hidden"><img src="' + DS.Art.portraitSrc(cand) + '" style="max-width:100%;max-height:100%"></span>' +
      '<div style="flex:1 1 auto;min-width:0"><div class="b" style="font-size:13px">' + esc(cand.name) + '</div>' +
      '<div class="tiny muted">' + cand.pos + ' · OVR ' + DS.ratingOf(cand) + ' · ' + DS.RARITY[cand.rarity].name + ' · ' + DS.lockOf(cand.lock).name + '</div>' +
      '<div class="tiny muted">' + cand.playType + '</div></div>' +
      '<div style="text-align:right"><div class="tiny muted">비용' + (scoutDiscount() ? ' · 스카우터 -' + Math.round(scoutDiscount() * 100) + '%' : '') + '</div><div class="b">' + fmt(scoutCost(CAND_COST)) + '</div></div></div>' +
      '<div class="tiny muted" style="margin-bottom:5px">방출할 선수를 선택하세요 (선수단 ' + S.squad.length + '/' + MAX_SQUAD + ')</div>' +
      outList +
      '<div class="row between" style="margin-top:9px">' +
      '<button class="btn ghost" data-act="closemodal">돌아가기</button>' +
      '<button class="btn red" data-act="scoutconfirm" ' + (!outP || S.money < scoutCost(CAND_COST) ? 'disabled' : '') + '>IN / OUT 교환 · ' + fmt(scoutCost(CAND_COST)) + '</button></div>';
    setSheet('스페셜 스카우트 · IN / OUT', body);
  }

  /* ═════════════════  결과서 ═════════════════ */
  /* ── v19 ④ — 2D 미니피치 (슈팅 xG맵 · 평균 포지션/패스 연결망) ──
     가로 피치·공격축을 화면 x로 투영한다 (월드 y=0 이 화면 왼쪽).
     홈은 왼쪽 골문을, 원정은 오른쪽 골문을 공격하는 실제 경기 화면과 같다. */
  function roundLabelOf(kind) {
    if (kind === 'cup') { return 'FA컵'; }
    if (kind === 'hof') { return '올스타전'; }
    return kind === 'smatch' ? 'S매치' : (kind === 'pvp' ? '유저 대전' : '챌린지');
  }

  function paintShotMaps(root) {
    var r = shownReport;
    if (!root || !r || !r.tele) { return; }
    var cv = root.querySelector('canvas[data-mapcv]');
    if (!cv) { return; }
    var card = cv.parentNode;
    while (card && (!card.getAttribute || card.getAttribute('data-rmap') !== '1')) { card = card.parentNode; }
    var mode = (card && card.getAttribute('data-mapmode')) || 'xg';
    var side = (card && card.getAttribute('data-mapside')) || 'home';
    var rect = cv.getBoundingClientRect ? cv.getBoundingClientRect() : null;
    var w = Math.max(220, Math.round((rect && rect.width) || 320));
    var h = Math.round(w * 0.66);
    var dpr = Math.min(2, (global.devicePixelRatio || 1));
    cv.style.width = '100%';
    cv.style.height = h + 'px';
    cv.width = Math.round(w * dpr);
    cv.height = Math.round(h * dpr);
    var c = cv.getContext('2d');
    if (!c) { return; }
    if (c.setTransform) { c.setTransform(dpr, 0, 0, dpr, 0, 0); }
    drawMiniPitch(c, w, h, r, mode, side);
  }

  function drawMiniPitch(c, w, h, r, mode, side) {
    var pad = 7, legH = 18;   /* v25 — 하단 범례가 잘리지 않게 여유를 준다 */
    var pw = w - pad * 2, ph = h - pad * 2 - legH;
    /* v25 — 경기 화면과 같은 방향: 월드 y=0(홈의 공격 골문)이 오른쪽. 이전에는 좌우가 뒤집혀
       우리 슈팅이 상대 골문 반대편에 찍혔다.
       v99 ⑥ — v97에서 피치가 120 → 154로 길어졌는데 미니맵만 120 기준이라
       (a) 중앙선·박스·골문이 실제 좌표와 어긋나고 (b) **y가 120을 넘는 슛(상대 골문 쪽)이
       120으로 잘려 왼쪽 골라인 한 줄에 세로로 겹쳐** 찍혔다. 호진님 제보의 빨강 세로줄이다.
       이제 경기 엔진의 실제 좌표(M.geom)를 그대로 쓴다. */
    var G = (DS.Match && DS.Match.geom) ? DS.Match.geom() : null;
    var WH = (G && G.worldH) ? G.worldH : 154;
    var WW = (G && G.worldW) ? G.worldW : 100;
    var boxD = (G && G.boxD) ? G.boxD : 24.25;
    var boxX0 = (G && G.boxX0) ? G.boxX0 : 20.35, boxX1 = (G && G.boxX1) ? G.boxX1 : 79.65;
    var sixD = (G && G.sixD) ? G.sixD : 8.08;
    var sixX0 = (G && G.sixX0) ? G.sixX0 : 36.53, sixX1 = (G && G.sixX1) ? G.sixX1 : 63.47;
    var circR = (G && G.circ) ? G.circ : 13.46;
    var goalHW = (G && G.goalHalfW) ? G.goalHalfW : 7.6;
    var midY = (G && G.midY) ? G.midY : WH / 2;
    var X = function (wy) { return pad + (1 - clamp(wy, 0, WH) / WH) * pw; };
    var Y = function (wx) { return pad + (clamp(wx, 0, WW) / WW) * ph; };
    var i, sh, xg, rad, col;
    c.clearRect(0, 0, w, h);
    /* 잔디 */
    c.fillStyle = '#0c3229';
    c.fillRect(pad, pad, pw, ph);
    for (i = 0; i < 6; i++) {
      if (i % 2 === 0) { continue; }
      c.fillStyle = 'rgba(255,255,255,.035)';
      c.fillRect(pad + pw * (i / 6), pad, pw / 6, ph);
    }
    /* 라인 */
    c.strokeStyle = 'rgba(210,240,220,.42)';
    c.lineWidth = 1;
    c.strokeRect(pad + 0.5, pad + 0.5, pw - 1, ph - 1);
    c.beginPath(); c.moveTo(X(midY), pad); c.lineTo(X(midY), pad + ph); c.stroke();
    c.beginPath();
    c.ellipse(X(midY), Y(WW / 2), circR / WH * pw, circR / WW * ph, 0, 0, Math.PI * 2);
    c.stroke();
    /* 페널티 박스 · 골 에어리어 (양쪽) */
    var boxW = boxD / WH * pw, sixW = sixD / WH * pw;
    c.strokeRect(Math.min(X(0), X(boxD)), Y(boxX0), boxW, Y(boxX1) - Y(boxX0));
    c.strokeRect(Math.min(X(WH), X(WH - boxD)), Y(boxX0), boxW, Y(boxX1) - Y(boxX0));
    c.strokeRect(Math.min(X(0), X(sixD)), Y(sixX0), sixW, Y(sixX1) - Y(sixX0));
    c.strokeRect(Math.min(X(WH), X(WH - sixD)), Y(sixX0), sixW, Y(sixX1) - Y(sixX0));
    /* 골문 */
    c.strokeStyle = 'rgba(200,241,105,.65)';
    c.lineWidth = 2;
    c.beginPath();
    c.moveTo(pad, Y(WW / 2 - goalHW)); c.lineTo(pad, Y(WW / 2 + goalHW));
    c.moveTo(pad + pw, Y(WW / 2 - goalHW)); c.lineTo(pad + pw, Y(WW / 2 + goalHW));
    c.stroke();
    /* v25b — 유니폼 색이 아니라 경기 화면과 같은 고정 팔레트(파랑 vs 빨강).
       초록·검정 유니폼 구단을 만나도 xG맵 점이 잔디와 겹치지 않는다. */
    var TC = (DS.Match && DS.Match.teamColors) || { home: '#2f8dff', away: '#ff4b4b' };
    var TEAM = { home: TC.home, away: TC.away };

    if (mode === 'xg') {
      var shots = (r.tele.shots || []);
      var maxXg = 0.35;
      for (i = 0; i < shots.length; i++) {
        xg = shots[i].xg || 0;
        if (xg > maxXg) { maxXg = xg; }
      }
      for (i = 0; i < shots.length; i++) {
        sh = shots[i];
        var cx = X(sh.y), cy = Y(sh.x);
        xg = sh.xg || 0;
        rad = 2.2 + Math.sqrt(xg / maxXg) * 9.5;
        col = TEAM[sh.side] || '#ddd';
        c.beginPath();
        c.arc(cx, cy, rad, 0, Math.PI * 2);
        if (sh.isGoal) {
          c.fillStyle = col; c.globalAlpha = 0.95; c.fill(); c.globalAlpha = 1;
          c.strokeStyle = '#ffe98a'; c.lineWidth = 2; c.stroke();
        } else if (sh.onTarget) {
          c.fillStyle = col; c.globalAlpha = 0.34; c.fill(); c.globalAlpha = 1;
          c.strokeStyle = col; c.lineWidth = 1.2; c.stroke();
        } else {
          c.globalAlpha = 0.55; c.strokeStyle = col; c.lineWidth = 1; c.stroke(); c.globalAlpha = 1;
        }
        if (sh.set) {
          c.beginPath(); c.arc(cx, cy, 1.4, 0, Math.PI * 2); c.fillStyle = '#ffe98a'; c.fill();
        }
      }
      /* v25b — 범례도 팀 색과 같은 파랑·빨강으로 (스코어보드·점유율 바와 통일) */
      var nH = (r.tele.shots || []).filter(function (s) { return s.side === 'home'; }).length;
      var nA = (r.tele.shots || []).filter(function (s) { return s.side === 'away'; }).length;
      c.font = '700 7px system-ui, sans-serif';
      c.textAlign = 'left';
      var tx = pad + 1, ty = h - 3;
      function seg(label, color) {
        c.fillStyle = color;
        c.fillText(label, tx, ty);
        tx += c.measureText(label).width + 1;
      }
      seg((r.homeShort || 'HOME') + ' ' + nH, TEAM.home);
      seg(' · ', 'rgba(233,244,221,.45)');
      seg((r.awayShort || 'AWAY') + ' ' + nA, TEAM.away);
      seg('슛 (원 = xG)', 'rgba(233,244,221,.55)');
      return;
    }

    /* 평균 포지션 · 패스 연결망 */
    var avg = (r.tele.avg && r.tele.avg[side]) || [];
    var net = (r.tele.net && r.tele.net[side]) || [];
    var col2 = TEAM[side] || '#ddd';
    var byName = {};
    for (i = 0; i < avg.length; i++) { byName[avg[i].sn] = avg[i]; }
    var maxN = 1;
    for (i = 0; i < net.length; i++) { if (net[i].n > maxN) { maxN = net[i].n; } }
    for (i = 0; i < net.length; i++) {
      var l = net[i];
      var a1 = byName[l.from], a2 = byName[l.to];
      if (!a1 || !a2) { continue; }
      c.beginPath();
      c.moveTo(X(a1.y), Y(a1.x));
      c.lineTo(X(a2.y), Y(a2.x));
      c.strokeStyle = col2;
      c.globalAlpha = 0.14 + (l.n / maxN) * 0.5;
      c.lineWidth = 0.6 + (l.n / maxN) * 2.4;
      c.stroke();
      c.globalAlpha = 1;
    }
    for (i = 0; i < avg.length; i++) {
      var q = avg[i];
      var px = X(q.y), py = Y(q.x);
      c.beginPath(); c.arc(px, py, 7.2, 0, Math.PI * 2);
      c.fillStyle = 'rgba(9,33,27,.9)'; c.fill();
      c.strokeStyle = col2; c.lineWidth = 1.4; c.stroke();
      c.fillStyle = '#eaf6dd';
      c.font = '800 7px system-ui, sans-serif';
      c.textAlign = 'center';
      c.fillText(q.sn || '', px, py + 2.4);
      c.fillStyle = 'rgba(233,244,221,.6)';
      c.font = '700 5.8px system-ui, sans-serif';
      c.fillText(q.pos || '', px, py - 9.4);
    }
    var label = (r[side === 'home' ? 'homeShort' : 'awayShort'] || side.toUpperCase()) +
      ' 평균 포지션 · 패스 ' + net.length + '쌍';
    c.fillStyle = 'rgba(233,244,221,.62)';
    c.font = '600 7px system-ui, sans-serif';
    c.textAlign = 'left';
    c.fillText(label, pad + 1, h - 6);
  }

  function mapCardHTML(r) {
    var t = r.tele;
    if (!t) { return ''; }
    var nShots = (t.shots || []).length;
    var nAvg = ((t.avg && t.avg.home) ? t.avg.home.length : 0) + ((t.avg && t.avg.away) ? t.avg.away.length : 0);
    if (!nShots && !nAvg) { return ''; }
    return '<div class="band">전술 맵 <span>슈팅 xG · 평균 포지션</span></div>' +
      '<div class="card tight rmap" data-rmap="1" data-mapmode="xg" data-mapside="home">' +
      '<div class="rmap-tabs">' +
      '<button class="rmap-tab on" data-act="maptab" data-map="xg">슈팅 xG맵</button>' +
      '<button class="rmap-tab" data-act="maptab" data-map="pos">평균 포지션 · 패스</button>' +
      '</div>' +
      '<canvas class="rmap-cv" data-mapcv="1" width="320" height="198"></canvas>' +
      '<div class="rmap-foot">' +
      '<span class="rmap-sides">' +
      '<button class="rmap-side on" data-act="mapside" data-side="home">' + esc(r.homeShort || 'HOME') + '</button>' +
      '<button class="rmap-side" data-act="mapside" data-side="away">' + esc(r.awayShort || 'AWAY') + '</button>' +
      '</span>' +
      '<span class="rmap-note">' + (r.v19 && r.v19.aiShifts && r.v19.aiShifts.length
        ? '상대 감독 전술 변경 ' + r.v19.aiShifts.length + '회' : '') + '</span>' +
      '</div></div>';
  }

  function expHTML(r) {
    var list = r.expGain || [], i, rows = '';
    if (!list.length) { return ''; }
    for (i = 0; i < list.length; i++) {
      var e = list[i], pct = Math.max(2, Math.min(100, Math.round(e.expLeft / Math.max(1, e.need) * 100)));
      rows += '<div class="ex-row' + (e.levels ? ' up' : '') + '">' +
        '<span class="ex-nm">' + esc(e.name) + '<em>' + e.pos + '</em>' +
        (e.youth ? '<span class="ex-tag yth">유소년 ×' + (e.youthMult || DS.YOUTH_EXP_MULT) + ' · 21세까지</span>' : '') +
        (e.stage && e.stage !== 'mature' ? '<span class="ex-tag ' + e.stage + '">' + e.stageName + '</span>' : '') +
        '</span>' +
        '<span class="ex-bar"><i style="width:' + pct + '%"></i></span>' +
        '<span class="ex-v">+' + e.exp + '</span>' +
        (e.levels ? '<span class="ex-up">LV.' + e.level + ' ▲' + e.levels + '</span>' : '<span class="ex-lv">Lv.' + e.level + '</span>') +
        '</div>' +
        (e.reward ? '<div class="ex-rew">🎁 ' + esc(e.reward) + '</div>' : '');
    }
    return '<div class="band">경험치 · 레벨업</div><div class="card tight" style="margin:0 0 8px">' + rows +
      '<div class="tiny muted" style="margin-top:4px">출전·평점·득점·도움으로 EXP가 쌓이고, 가득 차면 자동으로 레벨업합니다.</div></div>';
  }

  /* ═════════════════  v29 — 수석코치 경기 총평 ═════════════════
     랜덤 문구 금지: 결과·xG·슈팅·점유율·평점·체력·터치라인 지시·전술 카드·
     세트피스·상성 적중 같은 이번 경기의 실측값만으로 진단과 처방을 만든다. */
  var OPP_PLAN_KO = {
    gegenpress: '전방 압박 · 탈취 후 6초 안에 마무리',
    tikitaka: '짧은 패스 점유 · 중앙 삼각',
    counter: '낮은 두 줄 블록 · 탈취 후 한 번에 찌르기',
    wingplay: '풀백·윙백 오버래핑 · 측면 크로스',
    hybrid3241: '가변 3-2-4-1 빌드업 · 중앙 4각',
    direct: '직선 롱볼 · 최전방·측면 직송',
    balanced: '균형 · 간격 유지' 
  };
  function avgRating(list) {
    if (!list.length) { return null; }
    var s = 0, i;
    for (i = 0; i < list.length; i++) { s += list[i].rating; }
    return Math.round(s / list.length * 10) / 10;
  }
  function coachReview(r) {
    var gf = r.homeScore, ga = r.awayScore;
    var won = gf > ga, drew = gf === ga;
    var resTxt = won ? '승리' : (drew ? '무승부' : '패배');
    var xg = r.xg || [0, 0];
    var shots = r.shots || { home: 0, away: 0 };
    var poss = (r.possession && r.possession[0]) || 50;
    var v = r.v29 || null;
    var touch = r.touch || null;
    var opp = r.opponent || null;
    var ours = r.ours || null;
    var stam = r.stamina || [];
    var rs = (r.ratings || []).slice();
    var i, s;
    var defList = [], midList = [], fwdList = [];
    var DEFP = { CB: 1, LB: 1, RB: 1, LWB: 1, RWB: 1, DM: 1 };
    var MIDP = { CM: 1, AM: 1, DM: 1, LWF: 0, RWF: 0 };
    for (i = 0; i < rs.length; i++) {
      if (DEFP[rs[i].pos]) { defList.push(rs[i]); }
      else if (MIDP[rs[i].pos]) { midList.push(rs[i]); }
      else { fwdList.push(rs[i]); }
    }
    var defAvg = avgRating(defList), midAvg = avgRating(midList), fwdAvg = avgRating(fwdList);
    var byRate = rs.slice().sort(function (a, b) { return a.rating - b.rating; });
    var worst = byRate[0] || null, best = byRate[byRate.length - 1] || null;
    var tired = [], j;
    for (j = 0; j < stam.length; j++) { if (stam[j].stam <= 55) { tired.push(stam[j]); } }
    tired.sort(function (a, b) { return a.stam - b.stam; });
    var sw = (v && v.switch) || { tries: 0, done: 0, fail: 0 };
    var spg = (v && v.setpiece) || null;
    var hd = (v && v.header) || { contest: 0, onTarget: 0 };
    var hits = (r.matchup && r.matchup.hits) || (v && v.matchup && v.matchup.hits) || [];
    var touchCh = touch && typeof touch.changes === 'number' ? touch.changes : 0;
    var oppKey = (opp && opp.style) || 'balanced';
    var oppName = (opp && opp.styleName) || '균형';
    var oppForm = (opp && opp.formation) || '-';
    var oppPlan = OPP_PLAN_KO[oppKey] || OPP_PLAN_KO.balanced;
    var cards = r.cards || 0;
    var lines = [], fixes = [], headline = '';
    /* 지시 라벨은 화면용 축약값('전방' · '유지' · '양쪽') 대신 읽히는 말로 */
    var TLBL = {
      defensive: '수비적', balanced: '균형', attacking: '공격적', allout: '총공세',
      low: '낮은 압박', normal: '보통 압박', high: '전방 압박',
      deep: '라인 내리기', standard: '라인 유지', high2: '라인 올리기',
      balance: '양쪽 루트', left: '좌측 루트', center: '중앙 루트', right: '우측 루트'
    };
    function TL(v2) { return TLBL[v2] || v2 || ''; }

    /* ── 상대 계획 ── */
    var oppLabel = esc(oppName) + (oppForm && oppName.indexOf(oppForm) < 0 ? ' ' + esc(oppForm) : '');
    lines.push('<b>' + oppLabel + '</b> — ' + esc(oppPlan) +
      (opp && opp.posture && opp.posture !== 'balanced' ? ' · 경기 중 ' +
        (opp.posture === 'attack' ? '공격 전환' : (opp.posture === 'defense' ? '수비 전환' : '균형 복귀')) : ''));

    /* ── 우리 계획 ── */
    var tl = touch && touch.labels ? touch.labels : null;
    var ourLine = '<b>' + esc((ours && ours.formation) || S.formation) + '</b>';
    if (tl) {
      ourLine += ' · 지시 ' + esc(TL(touch.mentality) + ' · ' + TL(touch.pressing) + ' · ' +
        TL(touch.line) + ' · ' + TL(touch.focus));
    }
    ourLine += ' · 지시 변경 ' + touchCh + '회 · 전술 카드 ' + cards + '회';
    lines.push(ourLine);

    /* ── 진단 ──
       v83 — 판정 분기가 'xG 우세 + 결과 미승리'를 먼저 봐서, 4:0 승리(xG 3.1 : 0.2, 슈팅 10 : 3)처럼
       일방적으로 앞선 경기까지 마지막 else('팽팽')로 떨어졌다. 이제 수치로 우세/열세를 먼저 가리고
       (xG 격차 0.4 이상, 또는 xG가 비기면서 슈팅 격차 4개 이상), 그 다음 결과와 조합한다. */
    var diag = [];
    var xgDiff = Math.round((xg[0] - xg[1]) * 10) / 10;
    var shotDiff = (shots.home || 0) - (shots.away || 0);
    var domK = 0;                       /* +1 = 우리 우세 · 0 = 팽팽 · -1 = 상대 우세 */
    if (xgDiff >= 0.4) { domK = 1; }
    else if (xgDiff <= -0.4) { domK = -1; }
    else if (shotDiff >= 4) { domK = 1; }
    else if (shotDiff <= -4) { domK = -1; }
    if (domK > 0 && gf <= ga) {
      diag.push('xG <b>' + xg[0].toFixed(1) + ' : ' + xg[1].toFixed(1) + '</b>로 앞섰는데 슈팅 ' +
        shots.home + '개를 ' + gf + '골로 마무리 — <span class="cr-bad">결정력 부족</span>');
    } else if (domK > 0) {
      diag.push('기회의 질에서 앞섰습니다 (xG <b>' + xg[0].toFixed(1) + ' : ' + xg[1].toFixed(1) +
        '</b>, 슈팅 ' + shots.home + ' : ' + shots.away + ') — ' + gf + '골로 그대로 결과');
    } else if (domK < 0) {
      diag.push('상대에 더 좋은 기회를 내줬습니다 (xG <b>' + xg[0].toFixed(1) + ' : ' + xg[1].toFixed(1) + '</b>, 슈팅 ' +
        shots.home + ' : ' + shots.away + ')' + (won ? ' — <span class="cr-bad">결과는 챙겼지만 내용은 밀렸습니다</span>' : ''));
    } else {
      diag.push('기회의 질은 팽팽했습니다 (xG <b>' + xg[0].toFixed(1) + ' : ' + xg[1].toFixed(1) + '</b>, 슈팅 ' +
        shots.home + ' : ' + shots.away + ')');
    }
    if (!won) {
      if (poss < 45) { diag.push('점유율 <b>' + poss + '%</b> — 중원 주도권을 내줘 두 번째 공을 계속 상대가 잡았습니다'); }
      if (defAvg !== null && defAvg < 6.2) {
        diag.push('수비진 평균 평점 <b>' + defAvg.toFixed(1) + '</b>' +
          (worst ? ' (최저 ' + esc(worst.name) + ' ' + worst.rating.toFixed(1) + ')' : '') +
          ' — <span class="cr-bad">라인 간격이 벌어졌습니다</span>');
      }
      if (tired.length >= 2) {
        diag.push('체력 55% 이하 <b>' + tired.length + '명</b>' +
          (tired[0] ? ' (' + esc(tired[0].name) + ' ' + tired[0].stam + '%)' : '') + ' — 막판 집중력 저하 위험');
      }
      if (sw.tries >= 3 && sw.done * 3 <= sw.tries) {
        diag.push('측면 전환 <b>' + sw.done + '/' + sw.tries + '회 성공</b> — 압박 속 전환 패스가 계속 끊겼습니다');
      }
      if (spg && (spg.corner || 0) >= 3 && hd.onTarget === 0) {
        diag.push('세트피스 코너 <b>' + spg.corner + '회</b>에 유효 헤더 0 — 박스 안 경합 열세');
      }
      if (touchCh <= 1) {
        diag.push('터치라인 지시 변경 <b>' + touchCh + '회</b> — 흐름이 기울었는데 감독 개입이 없었습니다');
      }
      if (hits.length) {
        s = hits[hits.length - 1];
        diag.push('단, ' + esc(s.tag || '') + ' ' + esc(s.text || '') + ' (' + s.min + '분)');
      }
    }
    lines.push(diag.join('<br>'));

    /* ── 무승/패 → 구체 처방 ── */
    var COUNTER_FIX = {
      gegenpress: { need: 'pressing', ok: 'low', fix: '압박 강도 <b>낮게</b> — 상대 전방 압박에 말려들지 않고 롱볼로 1선을 건너뛰기' },
      tikitaka: { need: 'pressing', ok: 'high', fix: '압박 강도 <b>전방 압박</b> — 짧은 빌드업의 첫 패스를 끊기' },
      counter: { need: 'line', ok: 'high', fix: '수비 라인 <b>올리기</b> — 두 줄 블록 위로 압박하고 후방 2명은 남기기' },
      wingplay: { need: 'focus', ok: 'center', fix: '공격 루트 <b>중앙</b> — 측면을 비운 상대의 하프스페이스 공략' },
      hybrid3241: { need: 'pressing', ok: 'high', fix: '압박 강도 <b>전방 압박</b> — 가변 빌드업 첫 줄을 끊기' },
      direct: { need: 'line', ok: 'deep', fix: '수비 라인 <b>내리기</b> — 롱볼 뒷공간을 지우고 세컨볼 선점' },
      balanced: null
    };
    if (!won) {
      var cf = COUNTER_FIX[oppKey];
      if (cf && touch && touch[cf.need] !== cf.ok) { fixes.push(cf.fix); }
      if (typeof defAvg === 'number' && defAvg < 6.2) { fixes.push('수비 자원 정리 — 풀백&middot;CB 중 평점 낮은 1명을 DM 보강으로 바꾸거나 수비 라인을 내리기'); }
      if (tired.length >= 2) { fixes.push('하프타임 <b>원클릭 교체</b> 2명 — 체력 55% 이하 ' + tired.length + '명을 먼저 빼기'); }
      if (xg[0] >= xg[1] + 0.4 && gf <= ga) { fixes.push('박스 안 마무리 — 슈팅 대신 <b>컷백·스루패스</b> 카드로 결정적 기회 만들기'); }
      if (spg && (spg.corner || 0) >= 3 && hd.onTarget === 0) { fixes.push('세트피스 카드 + <b>장신 CB 니어포스트</b> 고정 — 첫 공 경합에서 이기기'); }
      if (sw.tries >= 3 && sw.done * 3 <= sw.tries) { fixes.push('전환 패스가 끊기면 측면 돌파 대신 <b>짧은 지원</b>으로 한 번 풀어내기'); }
      if (!fixes.length) { fixes.push('전반 15분 안에 터치라인 지시를 1회는 바꿔 흐름을 끌어오기 — ' + esc(oppName) + ' 상성 카운터를 미리 걸기'); }
      if (fixes.length > 3) { fixes = fixes.slice(0, 3); }
      headline = drew ? '비긴 경기에서 드러난 약점 ' + fixes.length + '가지' : '패인은 지표에 그대로 나와 있습니다';
    } else {
      /* ── 승리 → 통한 것 칭찬 + 보완 1줄 ── */
      if (hits.length) {
        var keys = hits.map(function (h2) { return h2.tag + ' ' + h2.text; }).slice(-2);
        fixes.push('통한 것: ' + keys.map(function (t2) { return esc(t2); }).join(' / '));
      }
      if (sw.done > 0) { fixes.push('통한 것: 사이드 전환 <b>' + sw.done + '/' + sw.tries + '회 성공</b> — 약측 폭 유지가 압박을 벗겨냈습니다'); }
      if (hd.onTarget > 0) { fixes.push('통한 것: 세트피스 유효 헤더 <b>' + hd.onTarget + '</b>개 — 장신 CB 니어/파포스트 대형 적중'); }
      if (poss >= 55) { fixes.push('통한 것: 점유율 <b>' + poss + '%</b> — 중원에서 공을 소유하며 상대를 돌렸습니다'); }
      if (gf > xg[0]) { fixes.push('통한 것: 결정력 — xG ' + xg[0].toFixed(1) + '보다 ' + (gf - xg[0]).toFixed(1) + '골 더 넣었습니다'); }
      if (best && best.mvp) { fixes.push('통한 것: <b>' + esc(best.name) + '</b> ' + best.rating.toFixed(1) + ' MVP 활약'); }
      if (fixes.length > 3) { fixes = fixes.slice(0, 3); }
      var tip = '';
      var cfw = COUNTER_FIX[oppKey];
      if (cfw && touch && touch[cfw.need] !== cfw.ok) { tip = '다음 경기 보완: ' + esc(oppName) + ' 상대로는 ' + cfw.fix.replace('<b>', '').replace('</b>', '') + '.'; }
      else if (tired.length >= 2) { tip = '다음 경기 보완: 체력 55% 이하 ' + tired.length + '명 — 로테이션 1명은 돌리세요.'; }
      else if (xgDiff < 0) { tip = '다음 경기 보완: xG ' + xg[0].toFixed(1) + ' : ' + xg[1].toFixed(1) + '로 기회 질은 밀렸습니다 — 수비 라인·압박 밸런스를 한 단계 조정.'; }
      else { tip = '다음 경기 보완: 지시 변경 ' + touchCh + '회 — 상대 성향을 보고 전반에 한 번은 적극적으로 바꿔보세요.'; }
      fixes.push('<span class="cr-note">' + tip + '</span>');
      headline = best ? esc(best.name) + ' ' + best.rating.toFixed(1) + ' 활약 · ' + gf + ':' + ga + ' ' + resTxt : gf + ':' + ga + ' ' + resTxt;
    }

    /* ── 지표 요약 ── */
    var note = 'xG ' + xg[0].toFixed(1) + ':' + xg[1].toFixed(1) + ' · 슛 ' + shots.home + ':' + shots.away +
      ' · 점유 ' + poss + '% · 평점 수비 ' + (defAvg === null ? '-' : defAvg.toFixed(1)) +
      ' / 중원 ' + (midAvg === null ? '-' : midAvg.toFixed(1)) + ' / 공격 ' + (fwdAvg === null ? '-' : fwdAvg.toFixed(1));
    if (spg) { note += ' · 코너 ' + (spg.corner || 0) + ' · 세트피스 헤더 ' + hd.onTarget + '/' + hd.contest; }

    var fixesHTML = '';
    if (fixes.length) {
      fixesHTML = '<ul class="cr-fix">' + fixes.map(function (t3) {
        return t3.indexOf('<span') === 0 ? '<li style="list-style:none;margin-left:-12px">' + t3 + '</li>' : '<li>' + t3 + '</li>';
      }).join('') + '</ul>';
    }
    return '<div class="band">수석코치 총평 <span>실측 지표 기반</span></div>' +
      '<div class="card tight coach-rev" style="margin:0 0 8px">' +
      '<div class="cr-head">📋 ' + esc(resTxt) + ' — ' + headline + '<em>' + (won ? '승리' : (drew ? '무승부' : '패배')) + '</em></div>' +
      '<div class="cr-row"><span class="cr-k">상대</span><span class="cr-v">' + lines[0] + '</span></div>' +
      '<div class="cr-row"><span class="cr-k">우리</span><span class="cr-v">' + lines[1] + '</span></div>' +
      '<div class="cr-row"><span class="cr-k">진단</span><span class="cr-v">' + lines[2] + '</span></div>' +
      fixesHTML +
      '<div class="cr-note">' + esc(note) + '</div>' +
      '</div>';
  }

  /* ═════════════════  v40 — 수석코치 1줄 총평 ═════════════════
     결과서 맨 위에서 '왜 이렇게 끝났는지'를 한두 문장으로 짚는다. 랜덤 문구 없이
     이번 경기의 실측값(점유율·슈팅·xG·70분 이후 득실·좌우 레인 편중·체력·팀 토크)만으로 만든다. */
  function coachOneLine(r) {
    var gf = r.homeScore, ga = r.awayScore;
    var won = gf > ga, drew = gf === ga;
    var xg = r.xg || [0, 0];
    var sh = r.shots || { home: 0, away: 0 };
    var poss = (r.possession && r.possession[0]) || 50;
    var v40 = r.v40 || null;
    var i, g, lateGf = 0, lateGa = 0, goals = r.goals || [];
    for (i = 0; i < goals.length; i++) {
      g = goals[i];
      if (g.min < 70) { continue; }
      if (g.side === 'away') { lateGa += 1; } else { lateGf += 1; }
    }
    /* 좌우 레인 편중 — 공격 3분의 1에서 우리 공이 어느 쪽으로 몰렸는지 */
    var lane = (v40 && v40.lane && v40.lane.home) ? v40.lane.home : null;
    var laneTxt = '', lanePct = null;
    if (lane) {
      var tot = lane.l + lane.c + lane.r;
      if (tot >= 12) {
        var lp = Math.round(lane.l / tot * 100), rp = Math.round(lane.r / tot * 100);
        if (Math.abs(lp - rp) >= 8) {
          laneTxt = (lp > rp ? '좌 ' + lp + '% / 우 ' + rp + '%' : '우 ' + rp + '% / 좌 ' + lp + '%') + ' 편중';
          lanePct = Math.max(lp, rp);
        }
      }
    }
    /* 체력 — 50% 이하가 몇 명인지 */
    var stam = r.stamina || [], tired = 0, j;
    for (j = 0; j < stam.length; j++) { if (stam[j].stam <= 50) { tired += 1; } }

    var head, fix;
    if (xg[0] >= xg[1] + 0.4) {
      head = 'xG ' + xg[0].toFixed(1) + ':' + xg[1].toFixed(1) + ' · 슈팅 ' + sh.home + ':' + sh.away +
        (gf <= ga ? '로 앞섰지만 ' + gf + '골' : '로 앞서 ' + gf + '골');
      fix = gf <= ga ? '박스 안 마무리가 아쉬웠습니다' : '찬스 질 대로 결과를 냈습니다';
    } else if (xg[1] >= xg[0] + 0.4) {
      head = '상대에 더 좋은 기회를 내줬습니다(xG ' + xg[0].toFixed(1) + ':' + xg[1].toFixed(1) + ') — 슈팅 ' +
        sh.home + ':' + sh.away;
      fix = poss < 45 ? '점유 ' + poss + '%로 중원을 내준 게 뿌리입니다' : '수비 라인 간격을 좁혀야 합니다';
    } else {
      head = '기회의 질은 팽팽(xG ' + xg[0].toFixed(1) + ':' + xg[1].toFixed(1) + ' · 점유 ' + poss + '%)';
      fix = won ? '막판 집중력이 한 골 차를 지켰습니다'
        : (drew ? '무승부를 깨는 한 번이 모자랐습니다' : '한 번의 실점이 그대로 결과가 됐습니다');
    }
    /* 후반 70분 이후 득실은 문장 뒤에 붙여 '언제 갈렸는지'를 보여 준다 */
    if (lateGa > 0 && lateGf === 0) {
      fix = '실점 ' + lateGa + '개가 모두 70분 이후 — 막판 집중력이 아쉽습니다';
    } else if (lateGf > 0) {
      fix = '70분 이후 ' + lateGf + '골로 승부를 갈랐습니다';
    }
    if (laneTxt) { fix += ' · ' + laneTxt + '은 반대편 전환으로 풀어야 합니다'; }

    var chips = '<span class="cr1-ch">xG ' + xg[0].toFixed(1) + ':' + xg[1].toFixed(1) + '</span>' +
      '<span class="cr1-ch">슈팅 ' + sh.home + ':' + sh.away + '</span>' +
      '<span class="cr1-ch">점유 ' + poss + '%</span>' +
      '<span class="cr1-ch">70분 이후 ' + lateGf + ':' + lateGa + '</span>' +
      (lanePct ? '<span class="cr1-ch">' + laneTxt + '</span>' : '') +
      (tired ? '<span class="cr1-ch">체력↓ ' + tired + '명</span>' : '') +
      (v40 && v40.talk ? '<span class="cr1-ch on">토크 ' + esc(v40.talkLabel || '') + '</span>' : '');
    /* v112 — 같은 수치 진단에 코믹 한 줄을 붙인다(문장만 추가, 점수·지표 그대로) */
    var drip = (DS.V112 && DS.V112.dribble) ? DS.V112.dribble(gf, ga, goals) : '';
    return '<div class="card tight cr1">' +
      '<div class="cr1-top"><span class="cr1-ic">🎙</span><b>수석코치 한 줄</b><em>' +
      (won ? '승리' : (drew ? '무승부' : '패배')) + '</em></div>' +
      '<p class="cr1-tx">' + esc(head) + ' — ' + esc(fix) + '.</p>' +
      (drip ? '<p class="cr1-drip">' + esc(drip) + '</p>' : '') +
      '<div class="cr1-chips">' + chips + '</div></div>';
  }

  function reportHTML(r) {
    var i, goals = '', caut = '', pts = '', car = '';    if (!r.goals.length) { goals = '<div class="rline empty">득점 없음</div>'; }
    for (i = 0; i < r.goals.length; i++) {
      var g = r.goals[i];
      goals += '<div class="rline ' + (g.side === 'away' ? 'away' : '') + '">' +
        '<b>' + esc(g.name) + '</b><span class="min">' + halfLabelOf(g) + halfMinOf(g) + '분</span>' +
        (g.assist ? '<span class="min" style="margin-left:4px">도움 ' + esc(g.assist) + '</span>' : '') + '</div>';
    }
    if (!r.cautions.length) { caut = '<div class="rline empty">경고 없음</div>'; }
    for (i = 0; i < r.cautions.length; i++) {
      var c = r.cautions[i];
      caut += '<div class="rline ' + (c.side === 'away' ? 'away' : '') + '"><b>' + esc(c.name) + '</b>' +
        '<span class="min">' + halfLabelOf(c) + halfMinOf(c) + '분 · ' + (c.type === 'red' ? '퇴장' : '경고') +
        (c.reason ? ' · ' + esc(c.reason) : '') + '</span></div>';
    }
    var sorted = r.ratings.slice().sort(function (a, b) { return b.rating - a.rating; });
    for (i = 0; i < sorted.length; i++) {
      var rr = sorted[i];
      pts += '<div class="pts-row' + (rr.mvp ? ' mvp' : '') + '"><span class="pt">' + rr.rating.toFixed(1) + '</span>' +
        '<span class="nm">' + esc(rr.name) + (rr.goals ? ' · ' + rr.goals + '골' : '') + '</span>' +
        '<span class="rl">' + rr.role + '</span></div>';
    }
    var rows = S.career.slice();
    rows.push({ season: S.season, rank: ourRank(), p: tableRow('me').p, w: tableRow('me').w, d: tableRow('me').d, l: tableRow('me').l, gf: tableRow('me').gf, ga: tableRow('me').ga, pts: tableRow('me').pts, now: true });
    for (i = 0; i < rows.length; i++) {
      var cr = rows[i];
      car += '<tr class="' + (cr.now ? 'me' : '') + '"><td class="rk">' + cr.season + '</td><td>' + cr.rank + '위</td>' +
        '<td>' + cr.p + '</td><td>' + cr.w + '</td><td>' + cr.d + '</td><td>' + cr.l + '</td><td>' + cr.gf + ':' + cr.ga + '</td><td class="pts">' + cr.pts + '</td></tr>';
    }

    return '<div class="rs">' +
      '<div class="rs-team"><canvas data-emblem="' + r.homeEmblem + '" data-kit="' + r.homeKit.shirt + '|' + r.homeKit.trim + '" width="30" height="34"></canvas><b>' + esc(r.homeShort) + '</b><span>' + (r.venueHome === false ? '원정' : '홈') + '</span></div>' +
      '<div class="rs-score"><b>' + r.homeScore + '</b><i>:</i><b>' + r.awayScore + '</b></div>' +
      '<div class="rs-team"><canvas data-emblem="' + r.awayEmblem + '" data-kit="' + r.awayKit.shirt + '|' + r.awayKit.trim + '" width="30" height="34"></canvas><b>' + esc(r.awayShort) + '</b><span>' + (r.venueHome === false ? '홈' : '원정') + '</span></div>' +
      '</div>' +
      '<div class="kpis" style="margin-bottom:9px">' +
      '<div class="kpi"><b>' + r.xg[0].toFixed(1) + ' : ' + r.xg[1].toFixed(1) + '</b><span>xG</span></div>' +
      '<div class="kpi"><b>' + r.possession[0] + '%</b><span>점유율</span></div>' +
      '<div class="kpi"><b>' + r.cards + '</b><span>전술 카드</span></div>' +
      '</div>' +
      coachOneLine(r) +
      (r.wage ? '<div class="band">주급 정산 <span>1군 ' + r.wage.count + '명 · 라운드당 주급</span></div>' +
        '<div class="card tight wage-set" data-wage="' + r.wage.bill + '" style="margin:0 0 8px">' +
        '<div class="rline"><span>경기 수입</span><b class="w-in" style="margin-left:auto">+' + fmt(r.reward) + '</b></div>' +
        '<div class="rline"><span>선수단 주급</span><b class="w-out" style="margin-left:auto">-' + fmt(r.wage.bill) + '</b></div>' +
        '<div class="rline w-net"><span>순수익</span><b class="' + (r.wage.net >= 0 ? 'pos' : 'neg') + '" style="margin-left:auto">' +
        (r.wage.net >= 0 ? '+' : '-') + fmt(Math.abs(r.wage.net)) + '</b></div>' +
        (typeof r.wage.balance === 'number' ? '<div class="rline w-bal"><span>정산 후 잔액</span><b style="margin-left:auto">' + fmt(r.wage.balance) + '</b></div>' : '') +
        (r.wage.short > 0 ? '<div class="tiny w-short" style="color:#b8452f">자금 부족 — 주급 ' + fmt(r.wage.short) + '원 일부 미지급(잔액 0)</div>' : '') +
        '</div>' : '') +
      '<div class="band">스코어<span>' + esc(r.competition) + ' · ' + r.roundLabel + '</span></div>' +
      (r.pvp ? '<div class="band">유저 대전 <span>' + (r.pvp.res === 'W' ? '승리' : (r.pvp.res === 'D' ? '무승부' : '패배')) +
        ' · ' + r.pvp.record + (r.pvp.streak > 1 ? ' · ' + r.pvp.streak + '연승' : '') + '</span></div>' +
        '<div class="card tight" style="margin:0 0 8px"><div class="rline"><span>상대 구단</span><b style="margin-left:auto">' + esc(r.pvp.opp) + '</b></div>' +
        '<div class="rline"><span>내 PvP 전적</span><b style="margin-left:auto">승 ' + r.pvp.w + ' · 무 ' + r.pvp.d + ' · 패 ' + r.pvp.l + '</b></div></div>' : '') +
      (r.cup ? '<div class="band">FA컵 <span>' + r.cup.round + ' · ' + (r.cup.won ? '승리' : '패배') + '</span></div>' +
        '<div class="card tight" style="margin:0 0 8px">' +
        '<div class="rline"><span>대진</span><b style="margin-left:auto">' + esc(r.cup.oppName) + ' (' + (r.cup.home ? '홈' : '원정') + ')</b></div>' +
        '<div class="rline"><span>스코어</span><b style="margin-left:auto">' + r.cup.gf + ' : ' + r.cup.ga + (r.cup.pk ? ' · PK ' + r.cup.pk[0] + '-' + r.cup.pk[1] : '') + '</b></div>' +
        '<div class="rline"><span>' + (r.cup.won ? '통과 상금' : '결과') + '</span><b style="margin-left:auto">' +
        (r.cup.won ? fmt(r.cup.prize) + ' + 팬 ' + r.cup.fans : '탈락') + '</b></div>' +
        (r.cup.champion ? '<div class="rline"><span>🏆 우승</span><b style="margin-left:auto">FA컵 트로피 획득</b></div>' : '') +
        '</div>' : '') +
      (r.sm ? '<div class="band">S매치 <span>' + esc(r.sm.record) + (r.sm.streak > 1 ? ' · ' + r.sm.streak + '연승' : '') + '</span></div>' +
        '<div class="card tight" style="margin:0 0 8px">' +
        (r.sm.s4 ? (r.sm.s4.win
          ? '<div class="rline"><span>🧠 전술 시험전 승리</span><b style="margin-left:auto">이용권 +1 · 명성 +' + r.sm.s4.rep + ' · 팬 +' + r.sm.s4.fans + '</b></div>'
          : '<div class="rline"><span>🧠 전술 시험전</span><b style="margin-left:auto">상대 대형 ' + esc(r.sm.s4.formation || '') + ' — 다음에 복수전</b></div>' +
            (r.sm.s4.fans ? '<div class="rline"><span>위로 보상</span><b style="margin-left:auto">팬 +' + r.sm.s4.fans + '</b></div>' : '')) : '') +
        (r.sm.weekly ? '<div class="rline"><span>📅 주간 챌린지</span><b style="margin-left:auto">클리어 · 보상 2배</b></div>' : '') +
        (r.sm.badges && r.sm.badges.length ? '<div class="rline"><span>새 배지</span><b style="margin-left:auto">' + esc(r.sm.badges.join(' · ')) + '</b></div>' : '') +
        '<div class="rline"><span>S매치 통산</span><b style="margin-left:auto">' + esc(r.sm.record) + ' · 최고 연승 ' + (r.sm.best || 0) + '</b></div>' +
        '</div>' : '') +
      (r.cont ? '<div class="band">대륙 챔피언스 <span>' + r.cont.round + ' · ' + (r.cont.won ? '승리' : '패배') + '</span></div>' +
        '<div class="card tight" style="margin:0 0 8px">' +
        '<div class="rline"><span>대진</span><b style="margin-left:auto">' + esc(r.cont.oppName) + ' (' + (r.cont.home ? '홈' : '원정') + ')</b></div>' +
        '<div class="rline"><span>스코어</span><b style="margin-left:auto">' + r.cont.gf + ' : ' + r.cont.ga + (r.cont.pk ? ' · PK ' + r.cont.pk[0] + '-' + r.cont.pk[1] : '') + '</b></div>' +
        '<div class="rline"><span>' + (r.cont.won ? '통과 상금' : '결과') + '</span><b style="margin-left:auto">' +
        (r.cont.won ? fmt(r.cont.prize) + ' + 팬 ' + r.cont.fans + ' + 명성 ' + r.cont.rep : '탈락') + '</b></div>' +
        (r.cont.champion ? '<div class="rline"><span>🏆 우승</span><b style="margin-left:auto">대륙 챔피언스 트로피</b></div>' : '') +
        '</div>' : '') +
      (r.tower ? '<div class="band">챌린지 타워 <span>' + r.tower.floor + '층 · ' + (r.tower.cleared ? (r.tower.first ? '첫 클리어' : '재클리어') : '도전 실패') + '</span></div>' +
        (r.tower.first ? '<div class="card tight" style="margin:0 0 8px">' +
          '<div class="rline"><span>첫 클리어 보상</span><b style="margin-left:auto">' + fmt(r.tower.reward.money) + ' · MP ' + r.tower.reward.mp + '</b></div>' +
          '<div class="rline"><span>재료</span><b style="margin-left:auto">📘 ' + r.tower.reward.book + ' · 🧩 ' + r.tower.reward.shard + ' · 💠 ' + r.tower.reward.core + '</b></div>' +
          '<div class="rline"><span>다음 층</span><b style="margin-left:auto">' + Math.min(10, r.tower.floor + 1) + '층이 열렸습니다</b></div>' +
          '</div>' : '') : '') +
      (r.farewell ? '<div class="band">🎖️ 베테랑 고별전 <span>' + esc(r.farewell.name) + ' · 마지막 경기</span></div>' +
        '<div class="card tight" style="margin:0 0 8px">' +
        '<div class="rline"><span>고별전 결과</span><b style="margin-left:auto">' + r.homeScore + ' : ' + r.awayScore + '</b></div>' +
        '<div class="rline"><span>구단 헌정</span><b style="margin-left:auto">팬 +' + r.farewell.fans + ' · 명성 +' + r.farewell.rep + ' · ' + fmt(r.farewell.money) + '</b></div>' +
        (r.farewell.id ? '<button class="btn primary wide" style="margin-top:6px" data-act="retire" data-id="' + r.farewell.id + '">다음 — 은퇴식 · 전직 직책 고르기</button>' : '') +
        '</div>' : '') +
      (r.v42 ? '<div class="card tight" style="margin:0 0 8px">' +
        '<div class="rline"><span>구단 명성 · 감독 포인트</span><b style="margin-left:auto">' +
        (r.v42.rep ? '+' + r.v42.rep + ' 명성' : '명성 —') + ' · ' + (r.v42.mp ? '+' + r.v42.mp + ' MP' : 'MP —') + '</b></div>' +
        (r.v42.formXp ? '<div class="rline"><span>포메이션 숙련도</span><b style="margin-left:auto">' + S.formation + ' +' + r.v42.formXp + 'xp</b></div>' : '') +
        (r.v42.items && (r.v42.items.book || r.v42.items.shard) ? '<div class="rline"><span>연구 재료</span><b style="margin-left:auto">' +
          (r.v42.items.book ? '📘 +' + r.v42.items.book + ' ' : '') + (r.v42.items.shard ? '🧩 +' + r.v42.items.shard : '') + '</b></div>' : '') +
        (r.v42.income && (r.v42.income.mday || r.v42.income.sponsor) ?
          (r.v42.income.mday ? '<div class="rline"><span>매치데이 수익</span><b style="margin-left:auto">' + fmt(r.v42.income.mday) + '</b></div>' : '') +
          (r.v42.income.sponsor ? '<div class="rline"><span>스폰서 수당</span><b style="margin-left:auto">' + fmt(r.v42.income.sponsor) + '</b></div>' : '') : '') +
        (r.v42.mentor ? '<div class="rline"><span>멘토링 완료</span><b style="margin-left:auto">' + esc(r.v42.mentor.pupil) + ' · ' + esc(r.v42.mentor.msg) + '</b></div>' : '') +
        (r.v42.audition ? '<div class="rline"><span>유소년 오디션</span><b style="margin-left:auto">클럽 &gt; 유소년에서 1명 지명</b></div>' : '') +
        '</div>' : '') +
      '<div class="card tight" style="margin:0 0 8px"><div class="rline"><span>일시</span><b style="margin-left:auto">' + r.date + '</b></div>' +
      '<div class="rline"><span>장소</span><b style="margin-left:auto">' + esc(r.stadium) + '</b></div>' +
      '<div class="rline"><span>관중</span><b style="margin-left:auto">' + fmt(r.attendance) + '명</b></div>' +
      '<div class="rline"><span>슛</span><b style="margin-left:auto">' + r.shots.home + ' : ' + r.shots.away + '</b></div>' +
      '<div class="rline"><span>패스 · 태클 · 선방</span><b style="margin-left:auto">' + r.passes + ' · ' + r.tackles + ' · ' + r.saves + '</b></div>' +
      (r.cond ? '<div class="rline"><span>체력</span><b style="margin-left:auto">' + r.cond.before + ' → ' + r.cond.after +
        ' <span class="' + (r.cond.delta >= 0 ? 'pos' : 'neg') + '">(' + (r.cond.delta >= 0 ? '+' : '') + r.cond.delta + ')</span>' +
        ' <span class="tiny muted">' + (r.cond.result === 'W' ? '승리 — 소모 완화' : (r.cond.result === 'D' ? '무승부 — 보통' : '패배 — 기본 피로')) +
        (r.cond.played ? ' · 뛴 ' + r.cond.played + '명 −' + r.cond.cost + ' · 벤치 ' + r.cond.rested + '명 +' + r.cond.benchRecover : '') + '</span></b></div>' : '') +
      '<div class="rline"><span>MVP</span><b style="margin-left:auto">' + esc(r.mvp.name) + ' (' + r.mvpRating.toFixed(1) + ')</b></div></div>' +
      coachReview(r) +
      mapCardHTML(r) +
      '<div class="band">득점</div><div class="card tight" style="margin:0 0 8px">' + goals + '</div>' +
      (r.manager ? '<div class="band">감독</div><div class="card tight" style="margin:0 0 8px">' +
        '<div class="rline"><span>감독</span><b style="margin-left:auto">' + esc(r.manager.name) + ' · ' + esc(r.manager.style) + '</b></div>' +
        '<div class="rline"><span>고유 포메이션</span><b style="margin-left:auto">' + esc(r.manager.formation) + (r.manager.sync ? ' · 시너지 ON' : '') + '</b></div>' +
        '<div class="rline"><span>특기</span><b style="margin-left:auto">' + esc(r.manager.traits) + '</b></div></div>' : '') +
      '<div class="band">경고</div><div class="card tight" style="margin:0 0 8px">' + caut + '</div>' +
      '<div class="band">선수 평점</div><div class="card tight" style="margin:0 0 8px">' + pts + '</div>' +
      (r.formDrama && r.formDrama.length ? formReportHTML(r.formDrama) : '') +
      (r.hof ? hofMatchReport(r.hof) : '') +
      expHTML(r) +
      (r.v44 && r.v44.rival ? '<div class="band">🔥 숙적전 <span>' + esc(r.v44.rival.name) + ' · ' + (r.v44.rival.result === 'W' ? '승리' : (r.v44.rival.result === 'D' ? '무승부' : '패배')) + '</span></div>' +
        '<div class="card tight" style="margin:0 0 8px">' +
        '<div class="rline"><span>맞대결 전적</span><b style="margin-left:auto">' + esc(r.v44.rival.record) + '</b></div>' +
        (r.v44.rival.bonus ? '<div class="rline"><span>숙적전 승리 보상</span><b style="margin-left:auto">명성 +' + r.v44.rival.bonus.rep + ' · 팬 +' + r.v44.rival.bonus.fans + ' · 전원 폼 +' + (r.v44.rival.bonus.form || 0) + ' · 📘 +' + r.v44.rival.bonus.book + '</b></div>' : '') +
        '</div>' : '') +
      (r.v44 && r.v44.mission ? '<div class="card tight" style="margin:0 0 8px"><div class="rline"><span>🎯 경기 미션 · ' + esc(r.v44.mission.label) + '</span><b style="margin-left:auto">' +
        (r.v44.mission.done ? '달성 · 모멘텀 +25 · ' + (r.v44.mission.granted && r.v44.mission.granted.mp ? 'MP +' + r.v44.mission.granted.mp : (r.v44.mission.granted && r.v44.mission.granted.book ? '📘 +1' : '🧩 +1')) : '미달 ' + r.v44.mission.value + '/' + r.v44.mission.target) + '</b></div></div>' : '') +
      (r.reserve ? '<div class="band">2군 리그 <span>vs ' + esc(r.reserve.oppName) + ' ' + r.reserve.gf + ':' + r.reserve.ga + '</span></div>' +
        '<div class="card tight" style="margin:0 0 8px">' +
        (r.reserve.spot ? '<div class="rline"><span>U-18 순위</span><b style="margin-left:auto">' + esc(r.reserve.spot) + '</b></div>' : '') +
        r.reserve.rows.map(function (x) {
          return '<div class="rl-row' + (x.levels ? ' up' : '') + '"><span class="rl-nm">' + esc(shortName(x.name)) + '<em>' + x.pos + '</em></span>' +
            '<span class="rl-rt">' + x.rating.toFixed(1) + '</span>' +
            '<span class="rl-ex">+' + x.exp + '</span>' +
            '<span class="rl-ov">' + x.ovrFrom + '→' + x.ovrTo + '</span>' +
            (x.levels ? '<span class="rl-up">LV.' + x.level + ' ▲' + x.levels + '</span>' : '<span class="rl-lv">Lv.' + x.level + '</span>') +
            '</div>';
        }).join('') +
        '<div class="tiny muted" style="margin-top:3px">2군 경기는 리그 라운드마다 자동으로 치러집니다. 클럽 > 유소년에서 확인하세요.</div></div>' : '') +
      '<div class="band">경력</div><div class="card tight" style="margin:0 0 8px">' +
      '<table class="tbl"><thead><tr><th>시즌</th><th>순위</th><th>경기</th><th>승</th><th>무</th><th>패</th><th>득실</th><th>승점</th></tr></thead><tbody>' + car + '</tbody></table></div>' +
      '<div class="row between"><span class="tiny muted">' +
      (r.wage ? '순수익 ' + (r.wage.net >= 0 ? '+' : '-') + fmt(Math.abs(r.wage.net)) + (r.points ? ' · 승점 +' + r.points : '')
              : '보상 ' + fmt(r.reward) + (r.points ? ' · 승점 +' + r.points : '')) + '</span>' +
      '<button class="btn primary" data-act="closemodal">확인</button></div>';
  }

  var shownReport = null;
  function showReport(r) {
    var m = document.getElementById('modal');
    shownReport = r;
    m.className = 'on';
    m.setAttribute('data-report', '1');
    m.innerHTML = '<div class="sheet"><div class="sheet-head"><b>경기 결과</b>' +
      '<span class="tiny muted">' + r.season + ' 시즌 · ' + r.roundLabel + '</span>' +
      '<button class="x" data-act="closemodal">닫기 ✕</button></div>' +
      '<div class="sheet-body">' + reportHTML(r) + '</div></div>';
    paintEmblems(m);
    paintShotMaps(m);
    /* v122 — 결과서에도 비서가 전신으로 서서 결과를 브리핑한다.
       같은 결과서를 다시 열면(상세 결과서) 포즈는 그대로 둔다 */
    secCastModal('rep:' + (r && r.season) + ':' + S.round + ':' + (r && r.roundLabel) + ':' + (r && r.gf) + ':' + (r && r.ga));
  }

  /* ═════════════════  v24 — 비동기 PvP (유저 대전) ═════════════════
     내 구단을 코드(?vs=)로 내보내고, 받은 코드로 상대 구단과 1:1 챌린지 매치를 치른다.
     리그 라운드·승점·S매치 이용권과 완전히 분리된 별도 경기이며, 유저 간 거래는 없다. */
  var pvpPreview = null;          /* 도전 확인 창에 떠 있는 상대 {snap, code} */

  function defaultPvp() {
    return { w: 0, d: 0, l: 0, streak: 0, bestStreak: 0, plays: 0, history: [], codeAt: 0 };
  }
  function ensurePvp(st) {
    st = st || S;
    if (!st.pvp || typeof st.pvp !== 'object') { st.pvp = defaultPvp(); }
    var pv = st.pvp, k = ['w', 'd', 'l', 'streak', 'bestStreak', 'plays', 'codeAt'], i;
    for (i = 0; i < k.length; i++) { if (typeof pv[k[i]] !== 'number') { pv[k[i]] = 0; } }
    if (!pv.history || typeof pv.history.length !== 'number') { pv.history = []; }
    return pv;
  }

  /* 내 구단 스냅샷 재료 — 선발 11 + 벤치 7 */
  function myPvpContext() {
    var list = [], i, p, bp;
    for (i = 0; i < S.lineup.length; i++) {
      p = byId(S.lineup[i]);
      if (p) { list.push(p); }
    }
    bp = benchPlayers();
    for (i = 0; i < bp.length && list.length < 18; i++) { list.push(bp[i]); }
    return { club: S.club, formation: S.formation, style: mgr().tacticStyle, players: list };
  }
  function myPvpCode() {
    if (!DS.Pvp) { return { ok: false, error: 'PvP 모듈을 불러오지 못했습니다.' }; }
    return DS.Pvp.exportSquadCode(myPvpContext());
  }

  /* 클립보드 — 실패하면 폴백 모달의 입력창에서 직접 복사하게 안내한다 */
  function fallbackCopy(text) {
    try {
      var ta = document.createElement('textarea');
      ta.value = text;
      ta.setAttribute('readonly', 'readonly');
      ta.style.position = 'fixed'; ta.style.left = '-9999px'; ta.style.top = '0';
      document.body.appendChild(ta);
      ta.focus(); ta.select();
      if (ta.setSelectionRange) { ta.setSelectionRange(0, text.length); }
      var ok = document.execCommand ? document.execCommand('copy') : false;
      document.body.removeChild(ta);
      return !!ok;
    } catch (e) { return false; }
  }
  function copyText(text, done) {
    var nav = global.navigator;
    if (nav && nav.clipboard && nav.clipboard.writeText) {
      try {
        nav.clipboard.writeText(text).then(function () { done(true); }, function () { done(fallbackCopy(text)); });
        return;
      } catch (e) { /* 아래 폴백 */ }
    }
    done(fallbackCopy(text));
  }

  /* 상대 코드 → 챌린지 매치 준비물(스카우팅 포함) */
  function pvpPrep(snap) {
    var team = DS.Pvp.toTeam(snap);
    var squad = DS.Pvp.toAwaySquad(snap);
    var om = DS.Pvp.virtualManager(snap);
    var prep = {
      kind: 'pvp', team: team, id: 'pvp', venueHome: true,
      formation: snap.formation, mgr: om, squad: squad, snap: snap
    };
    prep.scout = DS.scoutReport({
      formation: snap.formation, style: snap.style, players: squad, managerName: om.name
    });
    /* v39c — PvP도 화면 표시 전력으로 비교한다 (스냅샷 power = 그 구단의 표시 전력) */
    prep.power = (typeof snap.power === 'number' && snap.power > 0) ? snap.power : Math.round(squadRawAvg(squad) * 10) / 10;
    return prep;
  }
  function startPvp(snap) {
    if (!snap) { toast('상대 구단 정보가 없습니다.'); return; }
    pvpPreview = null;
    startMatch('pvp', { prep: pvpPrep(snap) });
  }

  /* 경기 종료 → 내 PvP 전적·최근 대결·레지스트리 기록 */
  function recordPvp(oppTeam, gf, ga) {
    var pv = ensurePvp();
    var win = gf > ga, draw = gf === ga;
    pv.plays += 1;
    if (win) { pv.w++; pv.streak++; }
    else if (draw) { pv.d++; pv.streak = 0; }
    else { pv.l++; pv.streak = 0; }
    if (pv.streak > pv.bestStreak) { pv.bestStreak = pv.streak; }
    var row = {
      opp: oppTeam.name, oppShort: oppTeam.short, gf: gf, ga: ga,
      res: win ? 'W' : (draw ? 'D' : 'L'), power: oppTeam.strength || 0, ts: Date.now()
    };
    pv.history.unshift(row);
    if (pv.history.length > 12) { pv.history.length = 12; }
    if (DS.Pvp && DS.Pvp.registry && DS.Pvp.registry.reportResult) {
      try {
        DS.Pvp.registry.reportResult({ opp: row.opp, gf: gf, ga: ga, res: row.res, power: row.power });
      } catch (e) { /* 기록 실패가 경기 결과를 막지는 않는다 */ }
    }
    return {
      opp: row.opp, res: row.res, gf: gf, ga: ga,
      w: pv.w, d: pv.d, l: pv.l, streak: pv.streak, bestStreak: pv.bestStreak,
      record: pv.w + '-' + pv.d + '-' + pv.l
    };
  }

  /* ?vs= 링크로 들어온 도전장 */
  function pvpIncoming(code) {    var res = DS.Pvp.importSquadCode(code);
    if (!res.ok) { toast(res.error); return; }
    pvpPreview = { snap: res.snap, code: res.code };
    pvpChallengeModal(res.snap, '링크로 도착한 도전장입니다.');
  }

  function pvpOpponentCard(snap) {
    var d = DS.Pvp.describe(snap), i, rows = '';
    for (i = 0; i < d.top.length; i++) {
      rows += '<div class="pvp-pl"><span class="pb ' + DS.posGroup(d.top[i].pos).toLowerCase() + '">' + d.top[i].pos + '</span>' +
        '<b>' + esc(d.top[i].name) + '</b><span class="pvp-ovr">' + d.top[i].ovr + '</span></div>';
    }
    return '<div class="pvp-vs">' +
      '<div class="pvp-vs-team"><canvas data-emblem="' + snap.emblem + '" data-kit="' + snap.kit.shirt + '|' + snap.kit.trim + '" width="34" height="40"></canvas>' +
      '<span class="nm">' + esc(d.club) + '</span><span class="st">전력 ' + d.power + '</span></div>' +
      '<div class="vs-mid"><b>VS</b><span>' + esc(d.formation) + ' · ' + esc(d.styleName) + '</span></div>' +
      '<div class="pvp-vs-team"><canvas data-emblem="' + S.club.emblem + '" data-kit="' + S.club.kit.shirt + '|' + S.club.kit.trim + '" width="34" height="40"></canvas>' +
      '<span class="nm">' + esc(S.club.name) + '</span><span class="st">전력 ' + teamPower() + '</span></div>' +
      '</div>' +
      '<div class="pvp-top">' + rows + '</div>' +
      '<div class="tiny muted">선수 ' + d.count + '명 (선발 ' + d.starters + ' + 벤치 ' + d.bench + ') · 상대는 AI 감독이 지휘하고, 나는 실시간 전술 카드·교체로 개입합니다.</div>' +
      (d.padded ? '<div class="tiny muted" style="margin-top:3px">구버전 코드 — 부족한 벤치 ' + d.padded + '자리를 아카데미 선수로 채워 18명 규격으로 맞췄습니다.</div>' : '') +
      (d.clamped ? '<div class="tiny" style="color:#b8452f;margin-top:3px">비정상 수치 ' + d.clamped + '개를 상한(스탯 10 · 레벨 15 · 전력 91)으로 조정했습니다.</div>' : '');
  }

  function pvpChallengeModal(snap, note) {
    var d = DS.Pvp.describe(snap);
    setSheet('도전장 · ' + esc(d.club),
      '<div class="tiny muted" style="margin-bottom:7px">' + esc(note || '') + '</div>' +
      pvpOpponentCard(snap) +
      '<div class="row" style="gap:5px;margin-top:9px">' +
      '<button class="btn primary" data-act="pvpstart">킥오프 · 유저 대전</button>' +
      '<button class="btn ghost" data-act="closemodal">나중에</button></div>');
    paintEmblems(document.getElementById('modal'));
  }

  function pvpMyCodeModal() {
    var ex = myPvpCode();
    if (!ex || !ex.ok) { toast((ex && ex.error) || '구단 코드를 만들지 못했습니다.'); return; }
    var pv = ensurePvp();
    pv.codeAt = Date.now();
    save();
    setSheet('내 구단 코드',
      '<div class="tiny muted" style="margin-bottom:6px">아래 링크나 코드를 카톡·디스코드로 보내면 친구가 내 구단(선발 11 + 벤치 7 = 18명)과 바로 붙을 수 있습니다.</div>' +
      '<div class="pvp-share"><b>공유 링크</b>' +
      '<textarea class="pvp-input" id="pvp-link" readonly rows="5">' + esc(ex.url) + '</textarea></div>' +
      '<div class="pvp-share"><b>짧은 코드</b>' +
      '<textarea class="pvp-input" id="pvp-code" readonly rows="5">' + esc(ex.code) + '</textarea></div>' +
      '<div class="row" style="gap:5px;margin-top:4px">' +
      '<button class="btn primary" data-act="pvpcopy" data-which="url">링크 복사</button>' +
      '<button class="btn" data-act="pvpcopy" data-which="code">코드 복사</button>' +
      '<button class="btn ghost" data-act="closemodal">닫기</button></div>' +
      '<div class="tiny muted" style="margin-top:6px">전력 ' + ex.snap.power + ' · ' + esc(ex.snap.formation) +
      ' · ' + esc(DS.tacticStyle(ex.snap.style).name) + ' · 코드 ' + ex.length + '자</div>');
    /* 클릭(사용자 제스처) 안에서 바로 복사까지 시도한다 */
    var taCode = document.getElementById('pvp-code'), taLink = document.getElementById('pvp-link');
    if (taLink) { taLink.style.height = Math.min(200, (taLink.scrollHeight || 0) + 8) + 'px'; }
    if (taCode) { taCode.style.height = Math.min(200, (taCode.scrollHeight || 0) + 8) + 'px'; }
    copyText(ex.url, function (ok) {
      toast(ok ? '공유 링크를 복사했습니다. 카톡에 붙여넣으세요.' : '자동 복사가 막혔습니다 — 링크를 길게 눌러 복사하세요.');
    });
  }

  function pvpSectionHTML() {
    return pvpMainHTML() + pvpRivalsHTML() + pvpHistoryHTML();
  }
  /* v80 — PvP 메인 카드(코드 복사·도전) · 라이벌 카드 · 내 전적을 따로 그린다
     (2열 그리드에서 라이벌 4팀을 2×2로 꽉 채우고, 전적·안내를 나란히 두기 위해서) */
  function pvpMainHTML() {
    var pv = ensurePvp(), total = pv.w + pv.d + pv.l;
    return '<div class="card dark span2">' +
      '<div class="card-head"><span class="dot"></span><b style="color:#eaf6dd">유저 대전 · 비동기 PvP</b><span class="meta">비동기 대전 1단계</span></div>' +
      '<div class="kpis" style="margin-bottom:7px">' +
      '<div class="kpi"><b class="lime">' + pv.w + '-' + pv.d + '-' + pv.l + '</b><span>승-무-패</span></div>' +
      '<div class="kpi"><b>' + pv.streak + '</b><span>연승</span></div>' +
      '<div class="kpi"><b>' + Math.max(pv.bestStreak, pv.streak) + '</b><span>최고 연승</span></div>' +
      '</div>' +
      '<div class="tiny" style="color:rgba(233,244,221,.62)">내 구단 코드/링크(선발 11 + 벤치 7 = 18명)를 카톡 등으로 보내 친구와 대결하세요. 리그 승점·일정에는 영향이 없습니다.</div>' +
      '<div class="pvp-btns">' +
      '<button class="btn primary" data-act="pvpmycode">내 구단 코드 복사</button>' +
      '<button class="btn dark" data-act="pvpenter">상대 코드로 도전</button></div>' +
      '<div class="tiny" style="color:rgba(233,244,221,.45);margin-top:5px">전적 ' + total + '경기 · ' + (total ? '승률 ' + Math.round(pv.w / total * 100) + '%' : '첫 대전을 기다리는 중') + '</div>' +
      '</div>';
  }
  function pvpRivalsHTML() {
    var rivals = DS.Pvp.presets(), i, r, d, rc = '';
    for (i = 0; i < rivals.length; i++) {
      r = rivals[i];
      d = DS.Pvp.describe(r.snap);
      rc += '<div class="card pvp-rival">' +
        '<div class="card-head"><b>' + esc(d.club) + '</b><span class="meta">' + esc(r.tag) + '</span></div>' +
        '<div class="pvp-row">' +
        '<canvas data-emblem="' + r.snap.emblem + '" data-kit="' + r.snap.kit.shirt + '|' + r.snap.kit.trim + '" width="26" height="30"></canvas>' +
        '<div class="pvp-id"><b>' + esc(d.formation) + ' · ' + esc(d.styleName) + '</b>' +
        '<span>전력 ' + d.power + ' · 선수 ' + d.count + '명 (선발 ' + d.starters + ' + 벤치 ' + d.bench + ')</span></div>' +
        '<button class="btn sm" data-act="pvprival" data-k="' + esc(r.key) + '">도전</button></div>' +
        '<div class="tiny muted">' + esc(r.desc) + '</div></div>';
    }
    return rc;
  }
  function pvpHistoryHTML() {
    var pv = ensurePvp(), i, hc = '';
    for (i = 0; i < pv.history.length && i < 5; i++) {
      var h = pv.history[i];
      var cls = h.res === 'W' ? 'w' : (h.res === 'D' ? 'd' : 'l');
      var ko = h.res === 'W' ? '승' : (h.res === 'D' ? '무' : '패');
      hc += '<div class="pvp-rec"><span class="t-' + cls + '">' + ko + '</span><b>' + esc(h.opp) + '</b>' +
        '<em>' + h.gf + ' : ' + h.ga + '</em></div>';
    }
    if (!hc) { hc = '<div class="tiny muted">아직 유저 대전 기록이 없습니다. 내 코드를 보내거나 위 라이벌에게 먼저 도전해 보세요.</div>'; }
    return '<div class="card"><div class="card-head"><b>내 PvP 전적</b><span class="meta">최근 5경기</span></div>' + hc + '</div>';
  }
  /* ═════════════════  경기 ═════════════════ */
  function buildAwaySquad(team, formation) {
    /* v39c — 표시 전력(team.strength)과 실제 평균 OVR의 괴리 교정.
       v39b까지는 `sc*1.04` + 반올림 때문에 표기 60인 팀이 실제로는 65~69로 나왔다
       (유저 제보: "내 80 vs 상대 60인데 이게 맞나?"). 이제 3~4회 보정 루프로
       실제 평균 DS.ratingOf가 team.strength ±0.6 안에 들어오게 만든다. */
    var f = DS.FORMATIONS[formation] || DS.FORMATIONS['4-4-2'];
    var want = (team.strength || 60) + div2K(team) + aiScaleK(team);
    var best = null, bestErr = 999, sc = 1, pass, out, i, avg, err, p, base, k;
    for (pass = 0; pass < 6; pass++) {
      out = [];
      for (i = 0; i < f.slots.length; i++) {
        p = DS.makePlayer({ pos: f.slots[i].pos, rarity: 'eun' });
        base = Math.max(30, DS.ratingOf(p));
        k = sc * (want + U.irange(-2, 2)) / base;
        p.s = clamp(Math.round(p.s * k), 1, 10);
        p.t = clamp(Math.round(p.t * k), 1, 10);
        p.p = clamp(Math.round(p.p * k), 1, 10);
        p.stats = DS.statSheet(p);
        /* v54 — 상대 AI도 현대 롤을 갖고 나온다(포처·타겟맨·폴스나인 등 11종의 움직임이 경기에 보임)
           v57 — 단, AI 롤에는 진화 상승치(p.roleBonus)를 주지 않는다. 롤 상승치는 유저가 금화를 내고
           진화해 키우는 보상이므로 상대는 기본 능력치로 둔다(유저 구단만 상승치를 갖는다). */
        p.role = DS.pickRoleFor(p);
        out.push(p);
      }
      avg = squadRawAvg(out);
      err = Math.abs(avg - want);
      if (err < bestErr) { bestErr = err; best = out; }
      if (err <= 0.6) { break; }
      sc = clamp(sc * want / Math.max(1, avg), 0.25, 3.2);
    }
    /* v54 — 강팀(전력 78 이상: 대륙·타워 상위·S매치 최강)은 레전드 1명을 보유한다.
       그래야 후반 콘텐츠에서 상대의 레전드 필살기를 실제로 보게 된다. */
    if (best && want >= 78) {
      (function () {
        var i2, q2, idx = -1;
        for (i2 = 0; i2 < best.length; i2++) {
          q2 = best[i2];
          if (q2.pos === 'ST' || q2.pos === 'CF' || q2.pos === 'AM' || q2.pos === 'CB') { idx = i2; break; }
        }
        if (idx < 0) { idx = best.length - 1; }
        q2 = best[idx];
        q2.rarity = 'legend';
        DS.fitPot(q2, DS.ratingOf(q2) + 6);
        q2.role = DS.pickRoleFor(q2) || q2.role;
        q2.stats = DS.statSheet(q2);
      })();
    }
    /* v100b — 리그 구단은 시즌 장부의 고유 얼굴을 쓴다(다른 구단·우리 선수와 겹침 0) */
    applyAwayFaces(best, team);
    return best;
  }

  /* ── v20 ③ — 상대 준비 · 스카우팅 : 킥오프에 실제로 스폰되는 그 스쿼드/감독을 미리 만든다 ── */
  var pendingOpp = null;
  function oppFor(kind, opt) {
    opt = opt || {};
    var out = { kind: kind, team: null, id: null, venueHome: true };
    var i, best, o;
    if (kind === 'hof') {
      /* v78 — 명예의 전당 올스타 11 스페셜 대전: 합성 팀(우리 레전드 + 가상 역대 올스타) */
      out.team = hofAsTeam();
      out.id = 'hof11';
      out.formation = HOF_AS_FORM;
      out.mgr = DS.managerOf('m50');      /* 우리 감독과 겹치지 않는 상대 감독 */
      out.venueHome = true;
      return out;
    }
    if (kind === 'smatch') {
      if (opt && opt.team) {
        /* v41 — 테마 챌린지 팀(합성 팀 객체) */
        out.team = opt.team;
        out.id = opt.team.id;
        out.themeId = opt.s4 ? null : (opt.themeId || opt.team.id);
        out.weekly = !!opt.weekly;
        out.s4 = !!opt.s4;                     /* v80 — S4 전술 시험전 */
      } else {
        out.id = opt.teamId;
        out.team = opponentTeam(out.id);
      }
    } else if (kind === 'cup') {
      /* v41 — FA컵: 지금 열린 라운드의 우리 대진 */
      var cn = cupNext();
      if (!cn) { return null; }
      out.id = cn.opp;
      out.team = opponentTeam(cn.opp);
      out.venueHome = !!cn.home;
      out.cupRound = cn.r;
    } else if (kind === 'cont') {
      /* v42 — 대륙 챔피언스: 지금 열린 라운드의 우리 대진 */
      var cn2 = contNext();
      if (!cn2) { return null; }
      out.id = cn2.opp;
      out.team = contAnyTeam(cn2.opp);
      out.venueHome = !!cn2.home;
      out.contRound = cn2.r;
    } else if (kind === 'worldcup') {
      /* v107 — 국가대표팀 월드컵: 8강 → 4강 → 결승 3경기 */
      var wcN = DS.V107 ? DS.V107.wcNext(S) : null;
      if (!wcN) { return null; }
      out.team = wcTeamOf(wcN.round);
      out.id = out.team.id;
      out.formation = out.team.formation;
      out.venueHome = true;
      out.wcRound = wcN.round;
    } else if (kind === 'cwc') {
      /* v60 — 세계 클럽 월드컵: 지금 열린 라운드의 우리 대진 */
      var wn = lgCwcNext();
      if (!wn) { return null; }
      out.id = wn.opp;
      out.team = lgCwcTeam(wn.opp);
      out.venueHome = !!wn.home;
      out.cwcRound = wn.r;
    } else if (kind === 'tower') {
      /* v42 — 챌린지 타워: 층별 고유 강팀 + 특수 룰 */
      var tfl = DS.towerOf(opt && opt.floor ? opt.floor : 1);
      if (!tfl) { return null; }
      out.team = towerTeam(tfl.n);
      out.id = out.team.id;
      out.towerFloor = tfl.n;
      out.floor = tfl.n;
    } else if (kind === 'challenge') {
      best = DS.TEAMS[0];
      for (i = 0; i < DS.TEAMS.length; i++) { if (DS.TEAMS[i].strength > best.strength) { best = DS.TEAMS[i]; } }
      out.team = best;
      out.id = best.id;
    } else if (kind === 'farewell') {
      /* v80 — 베테랑 고별전: 상대는 숙적(없으면 최강 구단). 리그 라운드·이용권 소모 없음 */
      var ft = farewellOppTeam();
      out.team = ft;
      out.id = ft.id;
      out.venueHome = true;
      out.farewellId = (opt && opt.retireId) || '';
    } else {
      o = currentOpponent();
      /* v23 — 부전승(bye)·42라운드 세이브 등으로 상대가 비어 있으면 38라운드로 자동 복구 */
      if (!o && !S.seasonOver) {
        normalizeDivs(S);
        S.table = makeTable(S.division, true);
        S.fixtures = makeFixtures(S.division, true);
        S.otherTable = makeTable(3 - S.division, false);
        S.otherFixtures = makeFixtures(3 - S.division, false);
        S.round = 0;
        S.seasonOver = false;
        S.seasonReview = null;
        S.log.push('S' + S.season + ' ' + divName(S.division) + ' 대진표 복구 — 20팀 38라운드');
        save();
        if (currentTab === 'home') { renderHome(); }
        o = currentOpponent();
        if (o) { toast('리그 대진표를 20팀 38라운드로 복구했습니다.'); }
      }
      if (!o) { return null; }
      out.team = opponentTeam(o.id);
      out.id = o.id;
      out.venueHome = !!o.home;
    }
    out.formation = oppFormation(out.team);
    out.mgr = oppManager(out.team);
    return out;
  }
  function prepareOpp(kind, opt) {
    var key = [kind, (opt && (opt.teamId || (opt.team && opt.team.id) || opt.prep)) || '', S.round, S.season, S.formation,
      (kind === 'tower' && opt && opt.floor) ? ('f' + opt.floor) : '',
      (kind === 'worldcup' && DS.V107 && DS.V107.ensure(S).wc.state) ? ('w' + (DS.V107.ensure(S).wc.state.round || 0)) : ''].join('|');
    if (pendingOpp && pendingOpp.key === key) { return pendingOpp; }
    var o = oppFor(kind, opt);
    if (!o) { return null; }
    o.key = key;
    o.isRival = rivalIs(o.team) && kind === 'league';
    /* v78 — 올스타 11은 미리 만든 레전드 스쿼드를 그대로 쓴다 */
    o.squad = (kind === 'hof') ? hofAsPlan().squad : buildAwaySquad(o.team, o.formation);
    /* v39c — 경기 powerGap의 원정 기준값 = 실제 평균 OVR(≈ 표시 strength) */
    o.power = Math.round(squadRawAvg(o.squad) * 10) / 10;
    o.scout = DS.scoutReport({
      formation: o.formation, style: o.mgr.tacticStyle, players: o.squad, managerName: o.mgr.name
    });
    pendingOpp = o;
    return o;
  }
  /* v74 — 스카우팅 리포트 안의 '전술 상성' 블록 (내 포메이션 ↔ 상대 포메이션) */
  function muScoutHTML(prep) {
    if (!DS.matchupOf || !prep.formation) { return ''; }
    var mu = DS.matchupOf(S.formation, prep.formation);
    var tp = DS.matchupTips(S.formation, prep.formation);
    var lb = mu.label;
    return '<div class="mu-block ' + lb.cls + '">' +
      '<div class="mu-line"><b>' + lb.icon + '</b>' +
      '<span>' + esc(S.formation) + ' <i>vs</i> ' + esc(prep.formation) + '</span>' +
      '<em>' + (mu.score > 0 ? '+' : '') + mu.score.toFixed(1) + '</em></div>' +
      '<div class="mu-tip1">' + esc(tp.line1) + '</div>' +
      '<div class="mu-tip2">' + esc(tp.line2) + '</div>' +
      '</div>';
  }

  /* 스카우팅 리포트 카드 — 포메이션 · 감독 철학 · 위험 선수 · 카운터 팁 */
  function scoutHTML(prep, cls) {
    if (!prep || !prep.scout) { return ''; }
    var sc = prep.scout, i, lanes = '', lg = [['left', '좌'], ['center', '중'], ['right', '우']];
    for (i = 0; i < lg.length; i++) {
      lanes += '<div class="sc-lane"><span>' + lg[i][1] + '</span>' +
        '<i style="width:' + Math.max(3, sc.lanes[lg[i][0]]) + '%"></i><b>' + sc.lanes[lg[i][0]] + '</b></div>';
    }
    var dg = '', d;
    for (i = 0; i < sc.danger.length; i++) {
      d = sc.danger[i];
      dg += '<div class="sc-danger-row"><span class="sc-rank">' + (i + 1) + '</span>' +
        '<b>' + esc(shortName(d.name)) + '</b><span class="sc-pos">' + d.pos + ' · ' + d.laneKo + '</span>' +
        (d.foot ? '<span class="sc-foot">' + d.foot + '</span>' : '') +
        '<em>' + d.ovr + '</em></div>';
    }
    var tips = '', t;
    for (i = 0; i < sc.tips.length; i++) {
      t = sc.tips[i];
      tips += '<li>' + esc(t) + '</li>';
    }
    return '<div class="card scout-card ' + (cls || '') + '">' +
      '<div class="card-head"><b>상대 스카우팅 리포트</b><span class="meta">스카우팅 · ' + esc(prep.team.short) + '</span></div>' +
      '<div class="sc-head">' +
      '<canvas class="sc-emblem" data-emblem="' + prep.team.emblem + '" data-kit="' + prep.team.kit.shirt + '|' + prep.team.kit.trim + '" width="26" height="30"></canvas>' +
      '<div class="sc-id"><b>' + esc(prep.team.name) + '</b><span>' + esc(prep.formation) + ' · ' + esc(sc.styleName) + ' · ' + esc(prep.mgr.name) + '</span></div>' +
      '<div class="sc-tag"><b>' + sc.press + '</b><span>압박</span></div>' +
      '<div class="sc-tag"><b>' + sc.depth + '</b><span>라인</span></div>' +
      '</div>' +
      muScoutHTML(prep) +
      '<div class="sc-lanes">' + lanes + '</div>' +
      '<div class="sc-danger">' + dg + '</div>' +
      '<ul class="sc-tips">' + tips + '</ul>' +
      '<div class="sc-note">주 루트 ' + sc.mainLaneKo + ' · ' + (sc.highLine ? '하이 라인' : (sc.lowBlock ? '로우 블록' : '표준 라인')) + ' · ' + esc(sc.styleLine) + '</div>' +
      '</div>';
  }

  /* v39c — 선발 11명의 슬롯 좌표(포메이션 슬롯 ↔ 선수) */
  function matchLineup() {
    var f = DS.FORMATIONS[S.formation], lineup = [], k, p;
    for (k = 0; k < S.lineup.length; k++) {
      p = byId(S.lineup[k]);
      if (!p) { continue; }
      lineup.push({ player: p, role: f.slots[k].role, pos: f.slots[k].pos, x: f.slots[k].x, y: f.slots[k].y });
    }
    return lineup;
  }
  /* v39c — 킥오프 설정(cfg)을 한 곳에서 만든다. startMatch 와 QA 훅(qaCfg)이 같은 경로를 쓴다.
     · homePower: 화면에 보이는 우리 팀 전력(teamPower — 적성·포지션·롤·케미·감독 반영)
     · awayPower: v88부터 원정도 **같은 잣대(squadPower — 적성·정포지션·키포지션·롤)**로 계산한다.
       v87까지는 squadRawAvg(보정 없는 평균 OVR)라 같은 전력에서도 매 경기 +12~13 이득이 났다.
       PvP만 예외 — 상대 스냅샷의 power는 그 구단의 teamPower(케미·감독 포함)라 그대로 쓴다(양쪽 대칭). */
  /* ═════════════════ v100 — 빅매치 BGM 판정 ═════════════════
     FA컵 결승 · 대륙 챔피언스 결승 · 클럽 월드컵 결승 · 리그 최종전(승격·강등 결정) · 숙적 더비 · 올스타전
     은 'bigmatch'(D단조 136BPM 오케스트라 앤섬), 나머지는 'match'(A단조 132BPM 스타디움 앤섬).
     판정 근거(why)를 cfg 로 넘겨 검증·HANDOFF 에서 그대로 확인할 수 있게 한다. */
  function bigMatchInfo(kind, prep) {
    if (kind === 'cup' && prep && prep.cupRound === CUP_ROUNDS.length - 1) { return { big: true, why: 'FA컵 결승' }; }
    if (kind === 'cont' && prep && prep.contRound === DS.CONT_ROUNDS.length - 1) { return { big: true, why: '대륙 챔피언스 결승' }; }
    if (kind === 'cwc' && prep && prep.cwcRound === DS.CWC_ROUNDS.length - 1) { return { big: true, why: '클럽 월드컵 결승' }; }
    if (kind === 'hof') { return { big: true, why: '명예의 전당 올스타전' }; }
    if (kind === 'farewell') { return { big: true, why: '베테랑 고별전' }; }
    if (kind === 'league' && prep && prep.isRival) { return { big: true, why: '숙적 더비' }; }
    if (kind === 'league' && S.fixtures && S.round >= S.fixtures.length - 1) { return { big: true, why: '리그 최종전' }; }
    return { big: false, why: '' };
  }
  /* ═════════════════ v100 ⑦ — 타구단 오퍼 이적료 현실화 ═════════════════
     v78~v99 는 시장가 ×2.2 라 "빅클럽이 시장가의 2배를 준다"는 비현실적인 값이었다.
     v100 은 ×1.05~1.15(약 +10%) — 선수·시즌에 고정된 난수라 새로고침해도 값이 바뀌지 않는다. */
  function offerFeeOf(p) {
    var base = DS.marketValue(p), s = String((p && p.id) || '') + ':' + S.season, seed = 0, i;
    for (i = 0; i < s.length; i++) { seed = (seed * 31 + s.charCodeAt(i)) % 100003; }
    var k = 1.05 + (seed % 10) / 100;            /* 1.05 · 1.06 … 1.14 */
    var fee = Math.round(base * k / 100) * 100;   /* 백원 단위 */
    /* 백원 반올림이 시장가 +15%를 넘기거나 +5% 밑으로 내려가지 않게 걷어 낸다 */
    var cap = Math.floor(base * 1.15 / 100) * 100;
    var floorFee = Math.ceil(base * 1.05 / 100) * 100;
    fee = Math.min(fee, cap);
    fee = Math.max(fee, Math.min(floorFee, cap));
    return fee;
  }
  function buildMatchCfg(prep, kind, lineup) {
    /* v109 — 국가대표팀 월드컵은 내 구단 11명이 아니라 '소집한 대표팀 11명'이 뛴다 */
    var natW = (kind === 'worldcup' && DS.V109 && v107()) ? v107().wc.state : null;
    var natOn = !!(natW && natW.selDone && natW.squad && natW.squad.length >= 11);
    var benchList = natOn ? DS.V109.natBench(natW) : benchPlayers().map(function (b) {
      return { player: b, pos: b.pos, rating: DS.ratingOf(b) };
    });
    var oppTeam = prep.team;
    var awayFormation = prep.formation;
    var oppMgr = prep.mgr;
    /* v88 — 원정 전력을 우리와 같은 자(squadPower)로 잰다. PvP는 상대 스냅샷 power(= 그 구단 teamPower) 그대로. */
    var awayPow = squadPower(prep.squad, awayFormation);
    if (!(awayPow > 0)) {
      awayPow = (typeof prep.power === 'number' && isFinite(prep.power)) ? prep.power : Math.round(squadRawAvg(prep.squad) * 10) / 10;
    } else if (kind === 'pvp' && typeof prep.power === 'number' && isFinite(prep.power) && prep.power > 0) {
      awayPow = prep.power;
    } else {
      awayPow = Math.round(awayPow * 10) / 10;
    }
    /* v109 — 상대도 자기 팀컬러만큼 조직력이 붙는다(우리 teamPower 의 chemistry 와 같은 잣대 /12) */
    if (DS.V109) {
      var atc9 = awayColorOf(prep);
      if (atc9 && atc9.value) { awayPow = Math.round((awayPow + atc9.value / 12) * 10) / 10; }
    }
    /* v44 — 숙적전 여부는 경기 cfg 를 만드는 이 시점에 확정한다(상대 캐시 재사용 시에도 정확) */
    prep.isRival = rivalIs(oppTeam) && kind === 'league';
    /* v98 ⑥ — 커스텀 전술 지시(터치라인 4항목 · 슬라이더 3개)가 비어 있거나 옛 세이브여도
       기본값으로 채워 **항상 엔진에 전달**한다(경기 시작에서 조용히 초기화되지 않게). */
    if (!S.touch || typeof S.touch !== 'object') { S.touch = touchInit(); }
    if (!S.ctac || typeof S.ctac !== 'object') { S.ctac = { line: 50, press: 50, wide: 50 }; }
    /* v113 — 새 경기마다 하프타임 팀 토크 시트를 다시 한 번 연다 */
    if (typeof v113TalkReset === 'function') { v113TalkReset(); }

    return {
      homeName: natOn ? natTeamName() : S.club.name,
      awayName: oppTeam.name,
      homeShort: natOn ? (DS.Country ? DS.Country.name(S.country) : 'NAT') : S.club.name.split(' ')[0],
      awayShort: oppTeam.short,
      homeKit: S.club.kit,
      awayKit: oppTeam.kit,
      homeEmblem: S.club.emblem,
      awayEmblem: oppTeam.emblem,
      lineup: lineup,
      bench: benchList,
      homeFormation: natOn ? (natW.formation || S.formation) : S.formation,
      awayPlayers: prep.squad,
      awayFormation: awayFormation,
      homeTacticStyle: mgr().tacticStyle,
      awayTacticStyle: oppMgr.tacticStyle,
      /* v60 — 감독 전술 3축(수비/압박 스타일 · 주 공격 루트 · 변형 대형).
         match.js 의 styleOf(side) 가 이 값을 전술 철학 위에 얹어 라인·압박·블록·패스 취향을 바꾼다. */
      homeAxes: DS.mgrAxes(mgr()),
      awayAxes: DS.mgrAxes(oppMgr),
      awayManagerName: oppMgr.name,
      awayManagerStyle: DS.tacticStyle(oppMgr.tacticStyle).name,
      tactics: S.tactics,
      condition: natOn ? 92 : S.condition,
      roles: S.roles,
      deck: S.deck.slice(),
      managerFx: DS.managerFx(mgr()),
      managerTune: DS.managerTune(DS.managerFx(mgr())),
      managerName: mgr().name,
      managerFormation: mgr().formation,
      managerSync: mgrSync(),
      managerTraits: DS.managerTraitText(mgr()),
      kind: kind,
      /* v100 — 빅매치 BGM(오케스트라 앤섬) 판정 + 근거 라벨 */
      v100: bigMatchInfo(kind, prep),
      /* v47 — 경기 중 승부처 전술 팁(도감에서 끌 수 있다) */
      tips: guideTipsOn(),
      /* v38 — 커스텀 전술 지시 · 라커룸 성향 시너지 · 팀 분위기 */
      ctac: { line: ctacVal('line'), press: ctacVal('press'), wide: ctacVal('wide') },
      lockerSyn: DS.lockSynergy(starters(), DS.V109 ? DS.V109.mgrLock(mgr()) : null),
      lockCounts: DS.lockCounts(starters()),
      morale: 66,   /* v106 — 팀 사기 삭제. 엔진 폼 곡선(formOf)의 기준선 66 을 그대로 넘겨 사기 효과가 0 이 되게 한다 */
      formMult: 1,
      /* v39c — 화면 표시 전력과 경기 powerGap의 기준 일치 */
      homePower: natOn ? DS.V109.natPower(natW.squad, natW.formation || S.formation, mgrLockNow()) : teamPower(),
      awayPower: awayPow,
      /* v42 — 각성·패시브(선수별) · 감독 스킬 · 포메이션 숙련도 · 챌린지 타워 룰 · 클럽하우스 보정 */
      v42: v42MatchPayload(kind, prep),
      /* v44 — 경기 미션 · 숙적전 · 초반 모멘텀 */
      v44: {
        baseMomentum: v44BaseMomentum(),
        mission: kind !== 'pvp' && !(global.__V44_NOMISSION),
        rival: !!(prep && prep.isRival),
        rivalName: (prep && prep.isRival) ? prep.team.name : ''
      },
      /* v106 — 경기 중 비서 돌발 제보에 쓰는 이름·얼굴 (v122 — 전신 포즈도 함께) */
      secretary: { name: secCur().name, art: secArt(secCur()),
        full: secPoseAdvance(secCur(), 'match') || secArt(secCur()) },
      /* v107 — 폭죽 스킨 · 비서 메인 버프 · 감독×전술×성향 시너지 · AI 스케일 */
      v107: (function () {
        var vv = v107();
        var sm = secMainNow();
        return {
          fireSkin: (vv && vv.fire && vv.fire.on) || 'gold',
          secMain: sm ? { form: sm.form, pos: sm.pos.slice(), stat: sm.stat, lvl: sm.lvl } : null,
          syn: synNow(),
          aiBonus: DS.V107.aiBonus(S)
        };
      })(),
      /* v109 — 팀컬러 시너지 · 7각 주력 성향 상성 */
      v109: (function () {
        if (!DS.V109) { return null; }
        var mine9 = natOn ? DS.V109.teamColor(natW.squad.slice(0, 11), mgrLockNow()) : teamColorNow();
        var theirs9 = awayColorOf(prep);
        var edge9 = (mine9 && theirs9 && mine9.key && theirs9.key) ? DS.V109.beats(mine9.key, theirs9.key) : 0;
        return {
          home: mine9 ? { key: mine9.key, name: mine9.name, count: mine9.count, value: mine9.value, mgrMatch: mine9.mgrMatch } : null,
          away: theirs9 ? { key: theirs9.key, name: theirs9.name, count: theirs9.count, value: theirs9.value, mgrMatch: theirs9.mgrMatch } : null,
          edge: edge9, edgeSide: edge9 > 0 ? 'home' : (edge9 < 0 ? 'away' : ''), edgeOvr: DS.V109.EDGE_OVR
        };
      })(),
      onHalftime: function () {
        /* v113 — 먼저 하프타임 팀 토크 시트(경기당 1회) → 고르거나 건너뛰면 기존 추천서·교체창으로 */
        if (v113TalkOpen()) { return; }
        v113HalftimeAfter();
      },
      onHud: function (st) { updateHud(st); },
      /* v84 — 지시를 바꿀 때마다 세이브에 남긴다(다음 경기 킥오프에 그대로 적용) */
      onTouch: function (st) {
        if (!S.touch) { S.touch = {}; }
        S.touch.mentality = st.mentality; S.touch.pressing = st.pressing;
        S.touch.line = st.line; S.touch.focus = st.focus;
        save();
        try { updateTouchHud(st); } catch (eTH) { /* HUD 없음 — 저장이 우선 */ }
      },
      touch: { mentality: (S.touch && S.touch.mentality) || 'balanced', pressing: (S.touch && S.touch.pressing) || 'normal',
               line: (S.touch && S.touch.line) || 'standard', focus: (S.touch && S.touch.focus) || 'balance' },
      onEnd: function (res) { finishMatch(res, prep.team, prep.id, kind, prep.venueHome, prep); }
    };
  }

  function startMatch(kind, opt) {
    opt = opt || {};
    /* v17 — 경기 시작 클릭(사용자 제스처)에서 오디오 컨텍스트를 연다 */
    if (DS.Match && DS.Match.audioUnlock) { DS.Match.audioUnlock(); }
    if (kind === 'smatch' && S.smatchTickets <= 0) { toast('S매치 이용권이 없습니다.'); return; }
    if (kind === 'challenge' && S.challengeLeft <= 0) { toast('이번 시즌 챌린지를 모두 소진했습니다.'); return; }
    /* v42 — 챌린지 타워는 S매치 이용권 1장을 쓴다 */
    if (kind === 'tower' && S.smatchTickets <= 0) { toast('챌린지 타워에는 S매치 이용권 1장이 필요합니다.'); return; }
    /* v42 — 대륙 챔피언스는 정해진 게이트에서만 킥오프 */
    if (kind === 'cont') {
      var cg2 = contNext();
      if (!cg2) { toast('지금은 치를 대륙 챔피언스 경기가 없습니다.'); return; }
      if (!cg2.open) { toast('대륙 챔피언스 ' + cg2.round + '은(는) 리그 ' + cg2.gate + 'R 경기 후에 열립니다.'); return; }
    }
    /* v41 — FA컵은 정해진 라운드·게이트에서만 킥오프할 수 있다 */
    if (kind === 'cup') {
      var cg = cupNext();
      if (!cg) { toast('지금은 치를 FA컵 경기가 없습니다.'); return; }
      if (!cg.open) { toast('FA컵 ' + cg.round + '은(는) 리그 ' + cg.gate + 'R 경기 후에 열립니다.'); return; }
    }
    /* v24 — 유저 대전(PvP)은 리그·S매치와 분리된 별도 경기: 준비된 상대 프렙을 그대로 쓴다 */
    var prep;
    if (kind === 'pvp') {
      if (!opt.prep) { toast('상대 구단 정보가 없습니다.'); return; }
      prep = opt.prep;
      /* v107 — 광장 도전은 일일 한도(5회)를 여기서 차감한다(킥오프까지 간 경기만) */
      if ((opt.plazaId || prep.plazaId) && DS.V107) {
        if (!DS.V107.plaza.useDaily(S)) { toast('오늘 광장 도전을 모두 했습니다 (5/5).'); return; }
        prep.plazaId = opt.plazaId || prep.plazaId;
        prep.plazaName = opt.plazaName || prep.plazaName || '';
      }
    } else {
      /* v20 ③ — 미리 만든 상대(스카우팅 리포트의 그 스쿼드)를 그대로 쓴다 */
      prep = prepareOpp(kind, opt);
      if (!prep) { toast('이번 시즌 일정이 끝났습니다.'); return; }
    }
    var oppTeam = prep.team, oppId = prep.id, venueHome = prep.venueHome;
    var lineup = matchLineup();
    /* v109 — 국가대표팀 월드컵: 소집 명단 11명으로 출전 */
    if (kind === 'worldcup' && DS.V109) {
      var natW0 = v107() ? v107().wc.state : null;
      if (natW0 && natW0.selDone && natW0.squad && natW0.squad.length >= 11) {
        var natL = DS.V109.natLineup(natW0);
        if (natL.length >= 8) { lineup = natL; }
      }
    }
    /* v80 — 고별전: 은퇴할 베테랑을 반드시 선발에 세운다(같은 포지션 자리를 우선 교체) */
    if (opt.retireId) {
      var heroP = byId(opt.retireId), hasHero = false, hi, slotI = -1, si;
      for (hi = 0; hi < lineup.length; hi++) { if (lineup[hi].player.id === heroP.id) { hasHero = true; } }
      if (heroP && !hasHero) {
        for (si = 0; si < lineup.length; si++) { if (lineup[si].pos === heroP.pos) { slotI = si; break; } }
        if (slotI < 0) { for (si = 0; si < lineup.length; si++) { if (lineup[si].pos !== 'GK') { slotI = si; break; } } }
        if (slotI >= 0) { lineup[slotI].player = heroP; }
      }
    }
    if (lineup.length < 8) { toast('선발 선수가 부족합니다.'); return; }
    if (S.condition < COND_GATE && kind !== 'farewell' && kind !== 'worldcup') {
      /* v25 — 조용히 막지 않고, 바로 회복하고 이어갈 수 있게 모달을 연다 */
      toast('선발 평균 체력 ' + S.condition + ' — 회복이 필요합니다. 휴식이나 드링크를 고르세요.');
      openConditionModal(kind, opt);
      return;
    }

    /* v25c (C1) — 이용권은 '실제로 킥오프까지 간' 경기에서만 1장 차감한다.
       예전에는 체력 모달·라인업 부족으로 되돌아가는 경로에서도 먼저 빠져,
       '이 체력으로 킥오프'를 누르면 한 경기에 2장이 사라졌다. */
    if (kind === 'smatch' || kind === 'tower') { S.smatchTickets--; }
    if (kind === 'tower') { S.v42.tower.tries = (S.v42.tower.tries || 0); }

    /* v94 — 리그 3경기마다 전면 광고(5초 뒤 건너뛰기) · 광고 제거 패스 보유 시 0회.
       광고를 닫은 뒤 같은 경기를 그대로 이어서 시작한다(티켓·체력 판정은 이미 끝난 상태). */
    if (kind === 'league' && !opt.__adPassed && DS.IAP && DS.IAP.adDue('league')) {
      opt.__adPassed = 1;
      save();
      DS.IAP.adShow(function () { startMatch(kind, opt); });
      return;
    }
    /* v21b ⑥ — 실제로 킥오프까지 간 경기만 가이드 2단계로 기록 */
    if (kind === 'league') { guideMark('kickoff'); }
    save();
    LIVE_KIND = kind;
    setTab('match');
    renderMatchLive(oppTeam, kind);

    pendingOpp = null;                       /* 이 상대는 소모됐다 — 다음 경기는 새로 뽑는다 */
    var cfg = buildMatchCfg(prep, kind, lineup);
    global.setTimeout(function () {
      if (DS.Match) { DS.Match.start(cfg); }
      /* v79 — 관리자 모드 스킵: 엔진이 뜨면 바로 90분을 돌린다 */
      if (opt.adminSkip) { adminSkipWhenReady(0); }
      /* v94 — 감독 편의 패스 빠른 진행(하위·친선) */
      if (opt.quickSim) { adminSkipWhenReady(0); }
    }, 60);
    /* v38 — 첫 공식전이면 엔진이 뜬 뒤 코치마크를 연다 (경기는 잠시 멈춘다) */
    if (!opt.adminSkip && !opt.quickSim) { tutMaybeStart(kind); }
  }

  /* v92 — 승부차기 안내: 녹아웃(FA컵·대륙·클럽 월드컵) 무승부면 우리 키커가 직접 찬다.
     자동(관전) 모드이거나 무대가 없으면 종전처럼 확률 시뮬레이션으로 결산한다. */
  function pkSoKind(kind) { return kind === 'cup' || kind === 'cont' || kind === 'cwc' || kind === 'worldcup'; }
  function pkSoKickers() {
    var st = starters().slice(), i;
    st.sort(function (a, b) {
      return ((b.set && b.set.pk) || 5) - ((a.set && a.set.pk) || 5);
    });
    var out = [];
    for (i = 0; i < st.length && out.length < 5; i++) {
      if (st[i].pos === 'GK') { continue; }
      out.push({ id: st[i].id, name: st[i].name, pos: st[i].pos, pk: (st[i].set && st[i].set.pk) || 5 });
    }
    for (i = 0; i < st.length && out.length < 5; i++) {
      out.push({ id: st[i].id, name: st[i].name, pos: st[i].pos, pk: (st[i].set && st[i].set.pk) || 5 });
    }
    return out;
  }
  function pkSoOpen(res, oppTeam, oppId, kind, venueHome, meta) {
    if (res.__pkSoDone || res.pkSo) { return false; }
    if (!pkSoKind(kind)) { return false; }
    if (res.homeScore !== res.awayScore) { return false; }
    var mk = DS.Match;
    if (!mk || !mk.pkShootout) { return false; }
    if (mk.isAuto && mk.isAuto()) { return false; }          /* 자동 관전 — 종전 시뮬레이션 */
    if (res.__pkSoRun) { return true; }
    res.__pkSoRun = true;
    mk.pkShootout({
      ourShort: S.club.name.split(' ')[0],
      oppShort: oppTeam.short,
      kickers: pkSoKickers(),
      oppRate: 0.72,
      onDone: function (out) {
        res.pkSo = out;
        res.__pkSoRun = false;
        finishMatch(res, oppTeam, oppId, kind, venueHome, meta);
      }
    });
    return true;
  }
  /* v98 ④ — 승/무/패 체력 소모. 이긴 경기는 절반 수준(5~8), 무승부는 보통(9~12),
     패배는 기본 피로(13~16). 메디컬룸 회복은 finishMatch 에서 따로 더한다.
     v105 (B2) — 화면에 쓰는 안내 숫자는 전부 이 표와 condCostText()만 읽는다.
       사탕 리포트(P: "가이드는 -8~-12, 실제 소모는 -12~-16")처럼 가이드와 엔진이
       서로 다른 숫자를 보여 주던 자리를 한 곳으로 모안다. */
  var COND_COST = { W: [5, 8], D: [9, 12], L: [13, 16] };
  function condCostOf(result) {
    var r = COND_COST[result === 'W' ? 'W' : (result === 'D' ? 'D' : 'L')];
    return U.irange(r[0], r[1]);
  }
  /* 화면·가이드 공용 문구 — '승 -5~8 · 무 -9~12 · 패 -13~16' */
  function condCostText() {
    return '승 -' + COND_COST.W[0] + '~' + COND_COST.W[1] +
      ' · 무 -' + COND_COST.D[0] + '~' + COND_COST.D[1] +
      ' · 패 -' + COND_COST.L[0] + '~' + COND_COST.L[1];
  }

  function finishMatch(res, oppTeam, oppId, kind, venueHome, meta) {
    meta = meta || {};
    if (pkSoOpen(res, oppTeam, oppId, kind, venueHome, meta)) { return; }
    var gf = res.homeScore, ga = res.awayScore;
    var win = gf > ga, draw = gf === ga;
    var base = win ? (580 + gf * 60 + (gf - ga) * 40) : (draw ? 210 : 110 + gf * 30);
    if (kind === 'challenge') { base = Math.round(base * 2); }
    if (kind === 'smatch') { base = Math.round(base * 1.35); if (meta.s4) { base = Math.round(base * 1.6); } }
    /* v78 — 명예의 전당 올스타전: 이번 시즌 첫 도전은 큰 보상, 재도전은 30% */
    if (kind === 'hof') {      base = win ? 12000 : (draw ? 6000 : 3000);
      if (ensureV78().hof.lastSeason === S.season) { base = Math.round(base * 0.3); }
    }
    /* v41 — 주간 챌린지(이번 주 테마)는 보상 2배 */
    if (kind === 'smatch' && meta.weekly) { base = Math.round(base * 2); }
    /* v24 — 유저 대전은 티켓 없이 몇 번이든 치를 수 있으므로, 리그 경기보다 적게 준다(0.9배).
       무한 파밍으로 경제가 틀어지지 않게 하는 장치. */
    if (kind === 'pvp') { base = Math.round(base * 0.9); }
    /* v80 — 베테랑 고별전: 입장 수익 + 구단 헌정 (승리 15,000 · 무 11,000 · 패 9,000) */
    if (kind === 'farewell') { base = 0; }   /* v98 ⑨ — 은퇴·고별전으로 금화를 주지 않는다(팬·명성만) */
    var farewellOut = null;
    if (kind === 'farewell') {
      var fwP = meta && meta.farewellId ? byId(meta.farewellId) : null;
      var fwFans = 300 + (fwP ? Math.min(120, Math.round((fwP.apps || 0) * 2)) : 0);
      S.fans += fwFans;
      repAdd(20, '베테랑 고별전');
      var v80f = ensureV80();
      v80f.farewell = {
        id: fwP ? fwP.id : '', name: fwP ? fwP.name : '베테랑', done: true, season: S.season,
        fans: fwFans, rep: 20, gf: gf, ga: ga, win: !!win
      };
      farewellOut = { id: fwP ? fwP.id : '', name: fwP ? fwP.name : '베테랑', fans: fwFans, rep: 20, money: base };
      S.log.push('S' + S.season + ' ' + (fwP ? fwP.name : '베테랑') + ' 고별전 ' + gf + ':' + ga + ' — 팬 +' + fwFans + ' · 명성 +20');
    }
    /* v106 — 기본 스폰서(공짜 금화) 폐지. 경기 수입은 중계권 · 매치데이 · 시즌 스폰서 계약으로만 */
    var tv = 0;
    if (kind === 'league') {
      tv = DIV_TV[S.division] || 0;
      /* v114 — 승격 첫 시즌 중계권 1.5배(그 시즌 한정) */
      if (S.division === 1 && S.promoFirst === S.season) { tv = Math.round(tv * 1.5); }
    }
    /* v42 — 스폰서 계약(승리 수당·관중 수익) + 홈구장 매치데이 수익 */
    var v42in = v42Income(kind, meta, win);
    var reward = cash(base + tv + facValue('shop') + v42in.money);
    if (kind === 'smatch' && S.smatchStreak >= 3) { reward = Math.round(reward * 1.25); }
    /* v90 [B-10] — 수입 항이 NaN/Infinity 가 되어도 금화가 함께 오염되지 않게(결과서 금액도 함께 정규화) */
    if (typeof reward !== 'number' || !isFinite(reward)) { reward = moneySafe(base); }

    var fanGain = win ? U.irange(40, 90) : (draw ? U.irange(10, 30) : -U.irange(10, 30));
    if (win) { fanGain = Math.round(fanGain * (1 + facValue('fanclub') / 100)); }
    /* v107 — 비서 서브(팬) + 구장 프레스티지(팬) — 승리·무승부 때만 더해진다 */
    if (fanGain > 0 && DS.V107) {
      fanGain = Math.round(fanGain * (1 + secSubV('fans') + (prestigeNow().fans || 0)));
    }
    S.fans = Math.max(120, S.fans + fanGain);
    /* v106 — 팀 사기 삭제. 경기 결과는 이제 '개인 체력'으로만 남는다.
       (플레이잉 코치의 슬럼프 방어는 이미 폼 상태(DS.formShift)에서 따로 작동한다) */
    /* v38 — 최근 5경기 흐름(연승·연패)을 남긴다. 라커룸 연승/연패 표시에 쓰인다. */
    if (kind !== 'pvp') {
      if (!S.form) { S.form = []; }
      S.form.push(win ? 'W' : (draw ? 'D' : 'L'));
      if (S.form.length > 5) { S.form.shift(); }
    }
    /* ═════════ v106 — 개인 체력 정산 ═════════
       · 뛴 선수(선발 + 교체 투입): 승/무/패 차등 소모(v98 표) − 메디컬룸 회복
       · 쉰 선수(벤치·명단 밖 1군): 경기 뒤 +16 회복 — 로테이션을 짜면 그대로 보인다 */
    var condBefore = S.condition;
    var condCost = condCostOf(win ? 'W' : (draw ? 'D' : 'L'));
    var playedIds = {}, ri, rp;
    var rsList = (res && res.ratings) || [];
    for (ri = 0; ri < rsList.length; ri++) { if (rsList[ri] && rsList[ri].id) { playedIds[rsList[ri].id] = 1; } }
    var medK = facValue('medical') + (DS.V107 ? secSubV('recover') : 0), played = 0, rested = 0, dropped = [];
    for (ri = 0; ri < S.squad.length; ri++) {
      rp = S.squad[ri];
      if (!rp) { continue; }
      if (playedIds[rp.id]) {
        var was = condOf(rp), now0 = was - condCost + medK;
        setCond(rp, now0);
        played += 1;
        if (now0 < DS.V106.tiredAt) { dropped.push({ id: rp.id, name: rp.name, from: was, to: condOf(rp) }); }
      } else {
        setCond(rp, condOf(rp) + DS.V106.benchRecover);
        rested += 1;
      }
    }
    syncTeamCond();
    var condOut = { before: condBefore, after: S.condition, delta: S.condition - condBefore,
      cost: condCost, medical: medK, result: win ? 'W' : (draw ? 'D' : 'L'),
      played: played, rested: rested, benchRecover: DS.V106.benchRecover, tired: dropped.slice(0, 4) };
    S.money = moneyAdd(reward);
    /* v64 — 공식전 리그 라운드마다 1군 주급을 실제로 정산한다.
       경기 수입을 먼저 넣고, 그 돈에서 1군(선발 11 + 벤치 7) 주급을 뺀다.
       잔액이 모자라면 0원까지만 나가고 '일부 미지급'을 알린다(파산 락 없음).
       PvP·S매치·FA컵·타워는 리그 라운드를 쓰지 않으므로 주급도 받지 않는다. */
    var wageOut = null;
    if (kind === 'league') {
      var bill = moneySafe(wageBill());
      var pay = Math.min(bill, Math.max(0, moneySafe(S.money)));
      S.money = Math.max(0, moneySafe(S.money) - bill);
      wageOut = { bill: bill, paid: pay, short: bill - pay, net: reward - bill, count: wageSquad().length, balance: moneySafe(S.money) };
      if (wageOut.short > 0) { toast('자금 부족 · 주급 일부 미지급 (-' + fmt(wageOut.short) + '원)'); }
    }
    /* v24 — 유저 대전(PvP)은 시즌 기록(전적·득실)에 넣지 않고 별도 PvP 전적에만 남긴다 */
    if (kind !== 'pvp' && kind !== 'farewell') {
      S.totals.matches++;
      S.totals.goals += gf;
      S.totals.conceded += ga;
      if (win) { S.totals.wins++; } else if (draw) { S.totals.draws++; } else { S.totals.losses++; }
    }

    var points = null, reserveOut = null, pvpOut = null, cupOut = null, smOut = null, contOut = null, cwcOut = null, sm4Out = null, wcOut = null, wkOut = null;
    if (kind === 'league') {
      playMatchRows(gf, ga, oppId);
      S.round++;
      /* v87 — 이적시장: 창이 열려 있으면 내 매물 매각 판정(마감 기간엔 없다) */
      marketRoundTick();
      /* v60 — 특수 룰 시즌: 이 리그 경기가 테마 룰을 지켰는지 센다 */
      var lgRuleOk = lgRuleMatch();
      if (lgRuleOk === false) { toast('테마 룰 위반 — ' + (lgRuleCurrent() ? lgRuleCurrent().def.name : '') + ' (xG -8% · 패스 오차 +5%)'); }
      /* v23 — 리그 라운드가 돌면 2군도 같은 라운드를 치른다 */
      reserveOut = playReserveRound();
      points = win ? 3 : (draw ? 1 : 0);
      /* v113 — 주간 디비전: 리그 경기만 승점·미션에 쌓는다(컵·국대·S매치·PvP 는 호출하지 않는다) */
      wkOut = null;
      if (DS.V113) {
        wkOut = DS.V113.onLeague(S, gf, ga, win);
        if (wkOut && wkOut.tierUp) { toast(T('디비전 승격 — {t}', { t: T(wkOut.tierUp.name) })); }
      }
      if (S.round >= S.fixtures.length) { S.seasonOver = true; ensureSeasonReview(); }
      else { maybeLockerEvent(); }
    } else if (kind === 'challenge') {
      S.challengeLeft = Math.max(0, S.challengeLeft - 1);
    } else if (kind === 'smatch') {
      S.smatchStreak = win ? S.smatchStreak + 1 : 0;
      /* v80 — S4 전술 시험전 특수 보상: 승리 시 이용권 1장 환급 + 명성 +2 + 팬 60 */
      if (meta && meta.s4) {
        sm4Out = { win: !!win, draw: !!draw, ticket: 0, rep: 0, fans: 0, formation: oppTeam.formation || '' };
        if (win) {
          S.smatchTickets += 1;
          sm4Out.ticket = 1;
          sm4Out.rep = 2; repAdd(2, 'S4 전술 시험전 승리');
          S.fans += 60; sm4Out.fans = 60;
          teamForm(2, 'S4 전술 시험전 승리');
        } else if (draw) {
          S.fans += 20; sm4Out.fans = 20;
        }
      }
      /* v41 — S매치 전적·배지 기록 */
      smOut = smatchRecord(win, draw, gf, ga, { weekly: !!meta.weekly, themeId: meta.themeId, oppShort: oppTeam.short });
      if (sm4Out) { smOut.s4 = sm4Out; }
    } else if (kind === 'cup') {
      /* v41 — FA컵: 무승부는 승부차기, 라운드 통과 상금·다음 라운드 대진 */
      cupOut = cupApply(gf, ga, res.pkSo);
      if (cupOut && cupOut.champion) { teamForm(4, 'FA컵 우승'); }
    } else if (kind === 'cont') {
      /* v42 — 대륙 챔피언스: 16강 단판, 무승부는 승부차기 */
      contOut = contApply(gf, ga, res.pkSo);
      if (contOut && contOut.champion) { teamForm(4, '대륙 챔피언스 우승'); }
    } else if (kind === 'cwc') {
      /* v60 — 세계 클럽 월드컵: 8강 단판, 무승부는 승부차기 */
      cwcOut = lgCwcApply(gf, ga, res.pkSo);
      if (cwcOut && cwcOut.champion) { teamForm(5, '클럽 월드컵 우승'); }
    } else if (kind === 'tower') {
      /* v42 — 챌린지 타워: 리그 라운드를 소모하지 않는다 */
    } else if (kind === 'pvp') {
      pvpOut = recordPvp(oppTeam, gf, ga);
      /* v107 — 광장 서버에 결과 보고(랭킹 포인트) — 실패해도 경기 결과는 그대로 */
      if (meta && meta.plazaId && DS.V107) {
        pvpOut.plaza = { oppId: meta.plazaId, oppName: meta.plazaName || oppTeam.name, pending: true };
        DS.V107.plaza.report(S, { oppId: meta.plazaId, oppName: meta.plazaName || oppTeam.name, gf: gf, ga: ga }).then(function (r) {
          save();
          if (r && r.ok) { toast('🏟 광장 결과 반영 — ' + (r.result === 'W' ? '승리' : (r.result === 'D' ? '무승부' : '패배')) + (r.points ? ' (' + (r.points > 0 ? '+' : '') + r.points + 'p)' : '')); }
        }, function () { /* 서버 없음 — 로컬 전적만 */ });
      }
    } else if (kind === 'worldcup') {
      /* v107 — 국가대표팀 월드컵: 승리해야 다음 라운드, 지면 탈락. 무승부는 승부차기 결과를 따른다. */
      wcOut = v107WcFinish(gf, ga, res.pkSo);
    }

    /* v42 — 명성·감독 포인트·재료·숙련도·타워·멘토링·오디션·대륙 보상 */
    var v42Out = v42After(kind, gf, ga, win, draw, meta);
    if (v42Out) { v42Out.income = v42in; }
    /* v44 — 미션 보상 · 숙적전 전적/보상 */
    var v44Out = v44After(kind, gf, ga, win, draw, meta, res);
    var stadiums = ['도트 파크', '에메랄드 아레나', '한강 경기장', '벽산 스타디움'];
    /* v21 — 경기 EXP: 출전(선발·교체)한 모든 선수에게 평점·득점·도움으로 EXP를 주고
       임계치를 넘으면 자동 레벨업 + 능력치 성장. 결과서에 그대로 보인다. */
    var expGain = awardMatchExp(res, kind);
    /* v78 — ① 경기 평점으로 선수 폼 갱신(폼 드라마) ③ 올스타전 결과 정산 */
    var formOut = formAfterMatch(res, kind);
    var hofOut = (kind === 'hof') ? v78HofFinish(gf, ga, win, draw) : null;
    if (formOut.length) {
      var topD = formOut[0];
      if (topD.st === 'revive') { toast('⚡ ' + topD.name + ' 부활 각성 — 슬럼프를 이겨냈습니다!'); }
      else if (topD.to - topD.from >= 14) { toast('🔥 ' + topD.name + ' 폼 급상승 (' + topD.from + '→' + topD.to + ')'); }
    }
    /* v78 — 리그를 치른 뒤에는 4라운드마다 한 통의 편지(국대 소집 · 빅클럽 오퍼)가 올 수 있다 */
    if (kind === 'league') { v78MaybeStory(); }
    var report = {
      season: S.season,
      roundLabel: kind === 'hof' ? '올스타전'
        : kind === 'farewell' ? '고별전'
        : kind === 'worldcup' ? ('월드컵 ' + (wcOut ? wcOut.stage : ''))
        : kind === 'league' ? (S.round + '라운드')
        : kind === 'cup' ? ('FA컵 ' + (cupOut ? cupOut.round : ''))
        : kind === 'cont' ? ('대륙 챔피언스 ' + (contOut ? contOut.round : (meta.contRound >= 0 ? DS.CONT_ROUNDS[meta.contRound] : '')))
        : kind === 'cwc' ? ('클럽 월드컵 ' + (cwcOut ? cwcOut.round : (typeof meta.cwcRound === 'number' ? DS.CWC_ROUNDS[meta.cwcRound] : '')))
        : kind === 'tower' ? ('타워 ' + (meta.floor || '') + '층')
        : kind === 'smatch' ? 'S매치'
        : kind === 'pvp' ? '유저 대전' : '챌린지',
      /* v25c (L2) — 라운드 라벨과 겹쳐 '유저 대전 · 유저 대전'으로 두 번 찍히지 않게 */
      competition: kind === 'hof' ? '명예의 전당 올스타전'
        : kind === 'farewell' ? '베테랑 고별전'
        : kind === 'worldcup' ? '국가대표팀 월드컵'
        : kind === 'league' ? (divName(S.division) + ' 리그')
        : kind === 'cup' ? 'FA컵'
        : kind === 'cont' ? '대륙 챔피언스'
        : kind === 'cwc' ? '세계 클럽 월드컵'
        : kind === 'tower' ? '챌린지 타워'
        : kind === 'smatch' ? 'S매치 스페셜'
        : kind === 'pvp' ? '비동기 PvP' : '챌린지 매치',
      /* v25 — 고정된 2045년 날짜 대신 지금 시즌·라운드로 표기하고, 원정 경기는 상대 구장을 쓴다 */
      date: '시즌 ' + S.season + ' · ' + (kind === 'league' ? (S.round + '라운드') :
        (kind === 'cup' ? ('FA컵 ' + (cupOut ? cupOut.round : '')) : roundLabelOf(kind))) +
        ' · ' + ['19:30', '20:00', '21:00'][S.round % 3],
      stadium: (venueHome === false ? (oppTeam.short + ' 경기장') : (S.club.name.split(' ')[0] + ' 파크')),
      attendance: 380 + Math.floor(S.fans / 12),
      homeName: homeSideName(kind),
      awayName: oppTeam.name,
      homeShort: homeSideName(kind).split(' ')[0],
      awayShort: oppTeam.short,
      homeEmblem: S.club.emblem,
      awayEmblem: oppTeam.emblem,
      homeKit: S.club.kit,
      awayKit: oppTeam.kit,
      homeScore: gf, awayScore: ga,
      half: res.half,
      goals: res.goals,
      cautions: res.cautions,
      ratings: res.ratings,
      mvp: res.mvp || { name: '-' },
      mvpRating: res.mvpRating || 6,
      shots: res.shots,
      passes: res.passes,
      tackles: res.tackles,
      saves: res.saves,
      possession: res.possession,
      xg: res.xg || [0, 0],
      cards: res.cards || 0,
      tele: res.tele || null,
      v19: res.v19 || null,
      /* v29 — 수석코치 총평 재료 */
      touch: res.touch || null,
      v29: res.v29 || null,
      /* v40 — 팀 토크 · 빠른 역습 · 세트피스 키커 계측 (수석코치 한 줄 총평 재료) */
      v40: res.v40 || null,
      matchup: res.matchup || null,
      opponent: res.opponent || null,
      ours: res.ours || null,
      stamina: res.stamina || null,
      manager: {
        name: mgr().name, style: mgr().style, formation: mgr().formation,
        traits: DS.managerTraitText(mgr()), sync: mgrSync()
      },
      reward: reward,
      wage: wageOut,
      cond: condOut,
      points: points,
      expGain: expGain,
      reserve: reserveOut,
      pvp: pvpOut,
      /* v41 — FA컵·S매치 결과 */
      cup: cupOut || null,
      cont: contOut || null,
      cwc: cwcOut || null,
      pkSo: res.pkSo || null,
      tower: (v42Out && v42Out.tower) || null,
      v42: v42Out || null,
      v44: v44Out || null,
      sm: smOut || null,
      /* v78 — 선수 기복(폼) 드라마 · 명예의 전당 올스타전 */
      formDrama: formOut || [],
      hof: hofOut || null,
      /* v80 — 고별전 · S4 전술 시험전 */
      farewell: farewellOut || null,
      worldcup: wcOut || null,
      kind: kind,
      venueHome: venueHome !== false
    };

    /* v90 [B-02] — 엔진이 어떤 경로로 NaN/Infinity 를 넘겨도 결과서·세이브에 남기지 않는다
       (점유율은 0:0 이면 50:50, xG 는 0 으로) */
    var pp = report.possession || [], xgv = report.xg || [];
    var hPoss = (typeof pp[0] === 'number' && isFinite(pp[0])) ? clamp(Math.round(pp[0]), 0, 100) : 50;
    report.possession = [hPoss, 100 - hPoss];
    report.xg = [
      (typeof xgv[0] === 'number' && isFinite(xgv[0])) ? Math.round(clamp(xgv[0], 0, 99) * 10) / 10 : 0,
      (typeof xgv[1] === 'number' && isFinite(xgv[1])) ? Math.round(clamp(xgv[1], 0, 99) * 10) / 10 : 0
    ];
    S.lastReport = report;
    S.lastResult = {
      homeName: homeSideName(kind), awayName: oppTeam.name, gf: gf, ga: ga,
      mvp: report.mvp.name, mvpRating: report.mvpRating, reward: reward
    };
    if (S.log.length > 20) { S.log.shift(); }
    S.log.push('S' + S.season + ' ' + report.roundLabel + ' ' + oppTeam.short + ' ' + gf + ':' + ga);

    save();
    renderHeader();
    global.setTimeout(function () { showReport(report); }, 420);
  }

  /* ─────────────────────────  v21 — 경기 EXP · 자동 레벨업 (v23에서 data.js로 이동)  ───────────────────────── */
  function awardMatchExp(res, kind) {
    var mult = kind === 'league' ? 1 : (kind === 'challenge' ? 1.3 : (kind === 'cup' ? 1.2 : (kind === 'pvp' ? 0.8 : 0.9)));
    /* v107 — 비서 서브(경기 EXP) + 구장 프레스티지(훈련·EXP) */
    if (DS.V107) { mult *= (1 + secSubV('exp') + (prestigeNow().train || 0)); }
    var goalsBy = {}, assistsBy = {}, i, out = [], lvRewards = [];
    /* v80 — 플레잉 코치: 1군 베테랑에게 배우는 유망주(23세 이하) EXP 보너스 */
    var vpc = playingCoach();
    var gs = (res && res.goals) || [];
    for (i = 0; i < gs.length; i++) {
      var g = gs[i];
      if (g.side && g.side !== 'home') { continue; }
      goalsBy[g.name] = (goalsBy[g.name] || 0) + 1;
      if (g.assist) { assistsBy[g.assist] = (assistsBy[g.assist] || 0) + 1; }
    }
    var rs = (res && res.ratings) || [];
    for (i = 0; i < rs.length; i++) {
      var rr = rs[i], p = byId(rr.id);
      if (!p) { continue; }
      var gl = goalsBy[rr.name] || 0, as = assistsBy[rr.name] || 0;
      /* v23 — 나이 곡선 · 감독 growth · 유소년 배율(DS.YOUTH_EXP_MULT)을 한곳(DS.matchExpGain)에서 계산한다 */
      var calc = DS.matchExpGain(p, {
        rating: rr.rating, goals: gl, assists: as, kindMult: mult, base: DS.EXP_BASE, mgr: mgr(),
        /* v103 — 무실점이면 DF·GK 에게 클린시트 보너스(+40) */
        cleanSheet: (res && res.awayScore === 0)
      });
      /* v80 — 베테랑 플레잉 코치: 같은 포지션군이면 최대 +25%, 함께 뛰기만 해도 +15% */
      var vmul = DS.veteranExpMult(p, vpc);
      if (vmul > 1) { calc.exp = Math.round(calc.exp * vmul); calc.vetMult = vmul; }
      /* v80 — 아카데미 감독: 유소년 선수 성장 EXP +5%씩 */
      var amul = DS.youthBonusOn(p) ? academyGrowthMult() : 1;
      if (amul > 1) { calc.exp = Math.round(calc.exp * amul); calc.acadMult = amul; }
      var exp = calc.exp;
      var ups = DS.addExp(p, exp, mgr(), 'first');
      /* v54 — 레벨업 보상 결과를 결과서에 한 줄로 남긴다 */
      if (ups && p.lastReward && p.lastReward.length) {
        lvRewards.push(p.name + ' Lv.' + (p.level || 0) + ' — ' + p.lastReward.join(' · '));
      }
      /* v53 — 완숙 곡선: 경기마다 잠재력에 다가간다(등급별 완숙 목표 나이)
         v106 — 33세 이상은 성장 대신 노쇠: 주전으로 뛰어도 조금씩 내려간다(유소년 세대교체 동기) */
      if ((p.age || 0) >= DS.AGING_START) { DS.agingTick(p); }
      else { DS.devTick(p, { play: 1 }); }
      p.apps = (p.apps || 0) + 1;
      p.goals = (p.goals || 0) + gl;
      p.assists = (p.assists || 0) + as;
      /* v41 — 시즌 시상식·명예의 전당용 시즌 단위 기록 */
      var stx = ensureStats();
      var rec = stx.by[p.id] || (stx.by[p.id] = { name: p.name, pos: p.pos, g: 0, a: 0, apps: 0, rt: 0, n: 0 });
      rec.g = (rec.g || 0) + gl;
      rec.a = (rec.a || 0) + as;
      rec.apps = (rec.apps || 0) + 1;
      rec.rt = (rec.rt || 0) + rr.rating;
      rec.n = (rec.n || 0) + 1;
      p.ovrMax = Math.max(p.ovrMax || 0, DS.ratingOf(p));
      out.push({
        id: p.id, name: p.name, pos: p.pos,
        exp: exp, levels: ups, level: p.level || 0,
        expLeft: Math.round(p.exp), need: DS.expToNext(p.level || 0),
        rating: rr.rating,
        youth: calc.youth, youthMult: calc.youthMult,
        stage: calc.stage, stageName: calc.stageName, stageMult: calc.stageMult,
        mult: calc.mult, vetMult: calc.vetMult || 1, cs: calc.cleanSheet || 0,
        reward: (ups && p.lastReward && p.lastReward.length) ? p.lastReward.join(' · ') : ''
      });
    }
    out.sort(function (a, b) { return (b.levels - a.levels) || (b.exp - a.exp); });
    if (lvRewards.length) {
      toast('🎁 레벨업 보상 — ' + lvRewards.slice(0, 2).join(' / ') +
        (lvRewards.length > 2 ? ' 외 ' + (lvRewards.length - 2) + '명' : ''));
    }
    if (S.expLog) {
      S.expLog.unshift({ season: S.season, round: S.round, rows: out.slice(0, 16).map(function (x) { return { name: x.name, exp: x.exp, levels: x.levels }; }) });
      if (S.expLog.length > 12) { S.expLog.pop(); }
    }
    return out;
  }

  function playMatchRows(gf, ga, oppId) {
    var pairs = S.fixtures[S.round], i, a, b, sa, sb, g1, g2;
    for (i = 0; i < pairs.length; i++) {
      a = pairs[i][0]; b = pairs[i][1];
      if (a === 'me' || b === 'me') { continue; }
      sa = strengthOf(a); sb = strengthOf(b);
      g1 = simGoals(sa, sb); g2 = simGoals(sb, sa);
      applyScoreTo(S.table, a, g1, g2);
      applyScoreTo(S.table, b, g2, g1);
    }
    applyScoreTo(S.table, 'me', gf, ga);
    applyScoreTo(S.table, oppId, ga, gf);
    sortRows(S.table);
    /* v22 — 반대 리그도 같은 라운드를 함께 진행한다 (승격·강등 판정용) */
    var oPairs = S.otherFixtures && S.otherFixtures[S.round] ? S.otherFixtures[S.round] : [];
    for (i = 0; i < oPairs.length; i++) {
      a = oPairs[i][0]; b = oPairs[i][1];
      sa = strengthOf(a); sb = strengthOf(b);
      g1 = simGoals(sa, sb); g2 = simGoals(sb, sa);
      applyScoreTo(S.otherTable, a, g1, g2);
      applyScoreTo(S.otherTable, b, g2, g1);
    }
    if (S.otherTable) { sortRows(S.otherTable); }
  }
  function simGoals(atk, def) {
    var exp = 1.35 * Math.pow(atk / Math.max(35, def), 1.9);
    exp = clamp(exp, 0.25, 4.2);
    var g = 0, i;
    for (i = 0; i < 7; i++) { if (Math.random() < exp / 7) { g++; } }
    return g;
  }
  function applyScore(id, gf, ga) {
    applyScoreTo(S.table, id, gf, ga);
  }

  /* ═════════════════  v22 — 시즌 결산 · 승격 / 강등 / 승격 플레이오프  ═════════════════
     2부 1~2위 자동 승격 + 3~6위 승격 플레이오프(4강 → 결승) 우승 1팀 = 3팀 승격,
     1부 18~20위 = 3팀 강등. 플레이오프는 전력·홈 이점으로 결산 처리한다. */
  function simStrength(id) { return id === 'me' ? teamPower() : strengthOf(id); }
  function rowName(r) { return r.id === 'me' ? S.club.name : r.name; }
  function simH2H(aRow, bRow) {
    var sa = simStrength(aRow.id) + 2, sb = simStrength(bRow.id);
    var ga = simGoals(sa, sb), gb = simGoals(sb, sa), winner, pk = false;
    if (ga > gb) { winner = aRow; }
    else if (gb > ga) { winner = bRow; }
    else {
      pk = true;
      winner = Math.random() < (0.5 + (sa - sb) * 0.02) ? aRow : bRow;
    }
    return { a: aRow, b: bRow, ga: ga, gb: gb, pk: pk, winner: winner };
  }
  function playoffOf(rows) {
    if (!rows || rows.length < 6) { return null; }
    var s = rows.slice(2, 6);
    var sf1 = simH2H(s[0], s[3]);
    var sf2 = simH2H(s[1], s[2]);
    var fin = simH2H(sf1.winner, sf2.winner);
    return { sf: [sf1, sf2], final: fin, winner: fin.winner };
  }
  function rankedTable(div) {
    var rows = (div === S.division ? S.table : S.otherTable).slice();
    rows.sort(function (a, b) { return cmpRows(a, b, false); });
    return rows;
  }
  function ensureSeasonReview() {
    if (!S.seasonOver) { return null; }
    if (S.seasonReview) { return S.seasonReview; }
    var r1 = rankedTable(1), r2 = rankedTable(2);
    if (!r1.length || !r2.length) { return null; }
    var po = playoffOf(r2);
    var promoted = [r2[0], r2[1], po.winner];
    var relegated = [r1[r1.length - 3], r1[r1.length - 2], r1[r1.length - 1]];
    var myRank = 0, i, outcome = '잔류', mine = S.division === 1 ? r1 : r2;
    for (i = 0; i < mine.length; i++) { if (mine[i].id === 'me') { myRank = i + 1; } }
    if (S.division === 1) {
      outcome = myRank >= 18 ? '강등' : '잔류';
    } else if (myRank <= 2) {
      outcome = '승격';
    } else if (myRank >= 3 && myRank <= 6) {
      outcome = po.winner.id === 'me' ? '승격' : '잔류';
    }
    var poText = '';
    if (S.division === 2 && myRank >= 3 && myRank <= 6) {
      poText = po.winner.id === 'me' ? '승격 PO 승리' : '승격 PO 탈락';
    }
    var lines = [], sf = po.sf, fin = po.final;
    lines.push({ stage: 'PO 4강', home: rowName(sf[0].a), away: rowName(sf[0].b), hs: sf[0].ga, as: sf[0].gb, pk: sf[0].pk, win: rowName(sf[0].winner) });
    lines.push({ stage: 'PO 4강', home: rowName(sf[1].a), away: rowName(sf[1].b), hs: sf[1].ga, as: sf[1].gb, pk: sf[1].pk, win: rowName(sf[1].winner) });
    lines.push({ stage: 'PO 결승', home: rowName(fin.a), away: rowName(fin.b), hs: fin.ga, as: fin.gb, pk: fin.pk, win: rowName(fin.winner) });
    var nextDiv = outcome === '승격' ? 1 : (outcome === '강등' ? 2 : S.division);
    S.seasonReview = {
      season: S.season,
      division: S.division,
      nextDivision: nextDiv,
      rank: myRank,
      pts: tableRow('me') ? tableRow('me').pts : 0,
      outcome: outcome,
      playoffText: poText,
      promoted: promoted.map(function (r) { return { id: r.id, name: rowName(r) }; }),
      relegated: relegated.map(function (r) { return { id: r.id, name: rowName(r) }; }),
      playoff: lines,
      playoffWinner: rowName(po.winner),
      champion1: rowName(r1[0]),
      champion2: rowName(r2[0]),
      prize: seasonPrize(S.division, myRank),
      /* v103 — BUG-1: 결산 모달의 '최종 자금'과 마지막 경기 순수익이 서로 다른 시점 값이라
         헷갈리던 문제. 시즌이 끝난 그 순간의 잔액을 박아 두고 결산 화면에서 따로 보여 준다. */
      moneyEnd: moneySafe(S.money),
      tvFrom: DIV_TV[S.division] || 0,
      tvTo: DIV_TV[nextDiv] || 0
    };
    /* v109 — **1부 리그 우승**을 달성하면 국가대표팀 감독 자격이 열리고,
       그 시즌 말에 바로 첫 오퍼가 온다(그 뒤 4시즌마다). */
    if (DS.V109 && S.division === 1 && myRank === 1) {
      DS.V109.titleWon(S, S.season);
      S.seasonReview.titleWon = true;
      var natOf = DS.V109.offer(S, S.season);
      if (natOf) { global.setTimeout(function () { toast('🌍 1부 우승 — 국가대표팀 감독 제안이 도착했습니다 (S매치)'); }, 1500); }
    }
    /* v41 — FA컵 결산 · 결산 시상식 · 보드진 목표 결과 */
    cupFinishSeason();
    S.seasonReview.cup = {
      champion: S.cup.champion ? cupName(S.cup.champion) : null,
      mine: S.cup.champion === 'me',
      reached: S.cup.best || 0, trophies: S.cup.trophies || 0
    };
    S.seasonReview.awards = seasonAwards();
    S.seasonReview.board = (S.boardGoals || []).map(function (g) {
      return { k: g.k, label: g.label, target: g.target, value: boardValue(g), done: boardDone(g), reward: g.reward };
    });
    /* v46 — U-18 아카데미 리그 최종 순위·보상 (결산 화면 표시 + 새 시즌 시작 때 지급) */
    S.seasonReview.academy = academySeasonResult();
    /* v44 — 시즌 말 U-18 MVP 를 뽑아 두면 승격식 버튼이 열린다 */
    youthCeremonyReady();
    return S.seasonReview;
  }

  /* v23 — 시즌 전환: 1군·아카데미 전원 나이 +1
     v80 — 30세 이상은 베테랑 노화(피지컬은 확실히 하락, 노련미는 상승) */
  function ageSeason() {
    var i, p, d, out = { count: 0, rows: [] };
    for (i = 0; i < S.squad.length; i++) {
      p = S.squad[i];
      p.age = (p.age || 20) + 1;
      d = (p.age >= DS.VET.age) ? DS.veteranSeasonAging(p) : null;
      if (d) { out.rows.push(d); }
    }
    var y = S.youth;
    if (y && y.intake) {
      for (i = 0; i < y.intake.length; i++) {
        p = y.intake[i];
        p.age = (p.age || 16) + 1;
        d = (p.age >= DS.VET.age) ? DS.veteranSeasonAging(p) : null;
        if (d) { out.rows.push(d); }
      }
    }
    out.count = out.rows.length;
    S.ageNotices = out.rows;
    if (out.count) {
      S.log.push('S' + S.season + ' 노화 — ' + out.count + '명 피지컬 하락 (' + out.rows.slice(0, 3).map(function (r) { return r.name; }).join(', ') + (out.count > 3 ? ' 외' : '') + ')');
    }
    return out;
  }

  /* v27 — 시즌 상금 표를 한 곳에 모은다(결산 화면과 지급이 같은 값을 쓰게)
     v39 — 유저 제보: "시즌 보상이 너무 낮음". 경기당 수입(2부 700~1,400 · 38라운드 누적 3만~5만)에
     비해 시즌 상금 1,000~5,200은 체감이 없었다. 순위별로 완만하게 내려가는 표로 크게 올린다.
       1부 1위 35,000(우승 보너스 +9,000 포함) ~ 20위 3,800
       2부 1위 14,000 ~ 20위 2,000 */
  /* v88 — 시즌 상금을 대폭 축소(1부 1위 35,000 → 22,000). 경기 수입 · 주급 상향과 함께
     시즌 순흑자를 +5.5만 → +1~1.5만 수준으로 되돌려 '돈이 쌓이기만 하는' 상태를 끊는다.
       1부 1위 22,000(우승 보너스 +6,000 포함) ~ 20위 2,400 · 2부 1위 8,800 ~ 20위 1,300 */
  /* v89 — 시즌 상금을 한 단계 더 내린다(1부 1위 22,000 → 12,400). v88에 남아 있던 시즌 순흑자
     +36,068을 2.5만 원대로 맞추기 위한 조정 — 경기 수입·주급·시상식·유소년 비용은 그대로 두고
     시즌 말에 한 번에 들어오는 상금만 줄여, 라운드마다의 체감은 건드리지 않는다.
       1부 1위 12,400(우승 보너스 +3,400 포함) ~ 20위 1,800 · 2부 1위 4,700 ~ 20위 900 */
  function seasonPrize(div, rank) {
    var r = Math.min(20, Math.max(1, rank || 20));
    /* v114 — 1부 1위 9,000→18,000 · 2부 1위 4,700→8,000 (15시즌 실측: 우승 상금 실효 8,060원) */
    var top = div === 1 ? 18000 : 8000, low = div === 1 ? 1800 : 900;
    var v = top + (low - top) * ((r - 1) / 19);
    if (div === 1 && r === 1) { v += 3400; }
    /* v107 — 비서 서브(시즌 상금) */
    if (DS.V107 && typeof S !== 'undefined' && S) { v *= (1 + secSubV('prize')); }
    /* v98 ⑨ — 시즌 상금도 ×INCOME_K 로 쪼인다 (v114 — 0.75) */
    return Math.round(v * INCOME_K / 100) * 100;
  }

  /* v96b — 시즌은 '시즌 종료' 상태에서만 넘어간다.
     버튼 연타·자동화·다른 창이 newSeason 을 두 번 부르면 상금·승격 보너스가 두 번 들어가고
     시즌이 한 번에 두 칸 뛰었다(재현: 시즌 2 → 3 · 금화 28,700 → 30,500). 종료 상태가 아니면 아무것도 하지 않는다. */
  var NEWSEASON_AT = 0;
  function newSeason() {
    if (!S.seasonOver) { return false; }
    if (Date.now() - NEWSEASON_AT < 1500) { return false; }
    var rv = ensureSeasonReview();
    if (!rv) { return false; }
    NEWSEASON_AT = Date.now();
    /* v60 — 이전 시즌 마감 스냅샷(대륙·컵 결과). 아래에서 오브젝트가 초기화되기 전에 뜬다. */
    var lgSnap = lgCloseSeason(rv);
    /* v60 — 특수 룰 시즌 결산(준수율 60% 이상이면 특별 보상) */
    var lgRuleOut = lgRuleSettle();
    if (rv && lgRuleOut) { rv.lgRule = lgRuleOut; }
    var rank = ourRank();
    var prevDiv = S.division;          /* v42 — 직전 시즌 소속 리그(대륙 출전권 판정) */
    var prize = seasonPrize(S.division, rank);
    var promoBonus = rv && rv.outcome === '승격' ? cash(50000) : 0;   /* v114 — 12,000 → 50,000 (승격 요요 완화) */
    var me = tableRow('me');
    S.career.push({
      season: S.season, division: S.division, rank: rank, outcome: rv ? rv.outcome : '',
      p: me.p, w: me.w, d: me.d, l: me.l, gf: me.gf, ga: me.ga, pts: me.pts
    });
    S.money += prize + promoBonus;
    /* v114 — 승격 첫 시즌 중계권 1.5배 보너스(그 시즌만). 승격 → 강등 요요를 끊는 장치. */
    if (rv && rv.outcome === '승격') { S.promoFirst = S.season + 1; }
    else if (S.promoFirst && S.promoFirst <= S.season) { S.promoFirst = 0; }
    /* v41 — 보드진 목표 달성 보상 · 시상식 보너스 · 명예의 전당 헌액 */
    var bList = (rv && rv.board) ? rv.board : [], bMoney = 0, bFans = 0, bHit = 0, bi;
    for (bi = 0; bi < bList.length; bi++) {
      if (bList[bi].done) { bMoney += bList[bi].reward.money; bFans += bList[bi].reward.fans; bHit++; }
    }
    if (bHit) {
      S.money += bMoney;
      S.fans += bFans;
      S.log.push('S' + S.season + ' 보드진 목표 ' + bHit + '/' + bList.length + '개 달성 — ' + fmt(bMoney) + ' + 팬 ' + bFans);
    }
    if (rv && rv.awards) {
      S.money += rv.awards.bonus.money;
      S.fans += rv.awards.bonus.fans;
      hofFromAwards(rv.awards);
    }
    /* v46 — U-18 아카데미 리그 순위 보상(1위·2~3위) + 득점왕 보너스. 한 번만 지급된다. */
    if (rv) {
      if (!rv.academy) { rv.academy = academySeasonResult(); }
      if (rv.academy) { applyAcademySeasonReward(rv.academy); }
    }
    for (i = 0; i < S.squad.length; i++) {
      var hp = S.squad[i];
      hp.years = (hp.years || 0) + 1;
      if (!hp.fromSeason) { hp.fromSeason = S.season; }
      if (hp.years >= 5) { hofAdd(hp, '장기 활약 5시즌+', 'long'); }
    }
    /* 이적: 2부 승격 3팀 ↔ 1부 강등 3팀 */
    var i;
    if (rv) {
      for (i = 0; i < rv.promoted.length; i++) {
        if (rv.promoted[i].id !== 'me') { S.divs[rv.promoted[i].id] = 1; }
      }
      for (i = 0; i < rv.relegated.length; i++) {
        if (rv.relegated[i].id !== 'me') { S.divs[rv.relegated[i].id] = 2; }
      }
      if (rv.nextDivision && rv.nextDivision !== S.division) { S.division = rv.nextDivision; }
    }
    /* v39 — 새 시즌 0R 순위표의 기준값: 직전 시즌 최종 순위.
       (유저 제보: 14위로 마무리했는데 다음 시즌 0R에 1위로 보였다 — 0경기 동률에서
        정렬 기준이 없어 'me'가 표 맨 앞에 남아 있었다) */
    sortRows(S.table); sortRows(S.otherTable);
    var rankOldOur = {}, rankOldOther = {}, i3;
    for (i3 = 0; i3 < S.table.length; i3++) { rankOldOur[S.table[i3].id] = i3 + 1; }
    for (i3 = 0; i3 < S.otherTable.length; i3++) { rankOldOther[S.otherTable[i3].id] = i3 + 1; }
    var oldDiv = rv ? rv.division : S.division;
    function seedsFor(nd) {
      var inc = (nd === oldDiv) ? rankOldOur : rankOldOther;
      var nw = (nd === oldDiv) ? rankOldOther : rankOldOur;
      var out = {}, k;
      for (k in inc) { if (inc.hasOwnProperty(k)) { out[k] = inc[k]; } }
      for (k in nw) { if (nw.hasOwnProperty(k) && !out.hasOwnProperty(k)) { out[k] = 100 + nw[k]; } }
      return out;
    }
    var seedsOur = seedsFor(S.division), seedsOther = seedsFor(3 - S.division);
    /* v23 — 승격·강등 뒤에도 우리 리그 19 AI + me · 반대 리그 20 AI 정원을 맞춘다 */
    normalizeDivs(S);
    S.season++;
    S.seasonOver = false;
    S.round = 0;
    S.seasonReview = null;
    S.divView = S.division;
    S.table = makeTable(S.division, true, seedsOur);
    S.fixtures = makeFixtures(S.division, true);
    S.otherTable = makeTable(3 - S.division, false, seedsOther);
    S.otherFixtures = makeFixtures(3 - S.division, false);
    /* v87 — 새 시즌 개막과 동시에 여름 이적시장(1~4R)이 열린다: 지난 시즌 창을 비우고 새 창 매물을 만든다 */
    if (S.transfer) { S.transfer.window = ''; }
    ensureMarket();
    S.challengeLeft = 1;
    S.smatchTickets = 3;
    S.smatchStreak = 0;
    /* v41 — 새 시즌 콘텐츠 초기화: FA컵 32강 재편성 · 시즌 기록 · 보드진 목표 */
    cupInit();
    /* v42 — 대륙 챔피언스: 직전 시즌 1부 1~4위면 다음 시즌 16강 자동 진출 */
    var v42s = ensureV42();
    v42s.contQ = (prevDiv === 1 && rank <= 4);
    contInit();
    /* v42 — 시즌 정산: 명성·감독 포인트 · 스폰서 계약 갱신 · 오디션/멘토링 초기화 */
    var repS = 5;
    if (prevDiv === 1) { repS += (rank <= 4 ? 25 : (rank <= 10 ? 12 : 4)); }
    if (rv && rv.outcome === '승격') { repS += 20; }
    if (rv && rv.awards) { repS += 15; }
    repAdd(repS, '시즌 결산');
    /* v43 — 시즌 결산 재료: 전술 조각은 FA컵·대륙·타위 승리에서만 나와 연구 8항목(조각 51)에 비해 너무 적었다 */
    addItems({ shard: 2 }, '시즌 결산');
    addMp(6 + (rank <= 4 ? 4 : (rank <= 10 ? 2 : 0)), '시즌 결산');
    if (v42s.deal && v42s.deal.key) { S.log.push('S' + S.season + ' 스폰서 계약 만료 — 새 계약을 선택하세요'); }
    v42s.deal = { season: 0, key: null };
    v42s.audition = { round: -1, cands: [], picked: null };
    v42s.mentor = null;
    S.stats = { season: S.season, by: {} };
    S.boardGoals = boardPool(S.division, teamPower());
    S.boardSeason = S.season;
    /* v44 — 새 시즌 숙적 재지정 · U-18 리그 개막 · 승격식 초기화 */
    var v44s = ensureV44();
    v44s.rival = pickRival();
    v44s.reserve = initReserveLeague();
    v44s.ceremony = null;
    v44s.race = { top: null };
    if (S.events) { S.events.pending = null; S.events.lastRound = -1; }
    /* v39 — 새 시즌 유소년 아카데미 3명 보충을 명시적으로 보장한다.
       (유저 제보: 유망주를 1군에 올린 뒤 다음 시즌에도 3명이 안 보임)
       클럽 탭을 열지 않아도 시즌 전환 시점에 채워지고, 교체 내역을 로그에 남긴다. */
    var yBefore = (S.youth && S.youth.intake) ? S.youth.intake.length : 0;
    ensureYouth();
    var yAfter = (S.youth && S.youth.intake) ? S.youth.intake.length : 0;
    if (yAfter > yBefore) {
      S.log.push('S' + S.season + ' 유소년 아카데미 보충 — ' + (yAfter - yBefore) + '명 (총 ' + yAfter + '/' + YOUTH_SIZE + '명)');
    }
    /* v56 — 21세 졸업 대상이 있으면 새 시즌 시작에 결정 모달을 띄운다(자동 매각 아님) */
    var gradAskN = youthGradPending();
    /* v23 — 시즌이 바뀌면 전원이 한 살을 먹는다 (32세 이상은 피지컬 하락) */
    var aged = ageSeason();
    /* v114 — 세대교체: 38세 강제 은퇴(코치 전직 무료) · 36~37세 은퇴 제안 */
    var retOut = retireAutoTick();
    S.fans += 120;
    /* v60 — 영구 결번·레전드 동상 버프: 시즌 시작 전원 체력 회복 +N% */
    teamCond(Math.round(4 * lgBuffMult('morale')) + 16);
    /* v60 — AI 동반 성장은 lgOpenSeason(아래)에서: 기본 +1 + 상향 평준화 + 신흥 강호/세대교체 */
    lgOpenSeason(lgSnap, rank, prevDiv);
    /* ═════════ v107 — 새 시즌 장기 루프 ═════════
       ① AI 동반 성장(우리 전력에 따라 다음 시즌 AI 표시 전력이 오른다)
       ② 전지훈련 카운터 초기화
       ③ 4시즌마다 국가대표팀 임시 감독 제안 */
    (function () {
      var v7 = v107();
      if (!v7 || !DS.V107) { return; }
      var aiBonus = DS.V107.aiNext(S, teamPower(), rank, S.division);
      v7.camp = { season: S.season, count: 0 };
      if (v7.ai.hist.length) {
        var lastAi = v7.ai.hist[v7.ai.hist.length - 1];
        if (aiBonus > 0) { S.log.push('S' + S.season + ' AI 동반 성장 — 리그 구단 표시 전력 +' + aiBonus + ' (우리 ' + lastAi.our + ')'); }
      }
      /* v109 — 오퍼 창구는 '1부 우승 → 그 시즌 말 + 4시즌마다'. V109.offer 가 회차를 관리한다. */
      var natOffer = DS.V109 ? DS.V109.offer(S, S.season) : null;
      if (natOffer) {
        global.setTimeout(function () { toast('🌍 4시즌 주기 — 국가대표팀 감독 제안이 도착했습니다 (S매치)'); }, 1600);
      } else if (!DS.V109 && DS.V107.wcDue(S.season) && v7.wc.offeredSeason < S.season) {
        v7.wc.offeredSeason = S.season;
        S.log.push('S' + S.season + ' 국가대표팀 임시 감독 제안 도착 — S매치에서 수락');
        global.setTimeout(function () { toast('🌍 4시즌 주기 — 국가대표팀 임시 감독 제안이 도착했습니다 (S매치)'); }, 1600);
      }
    })();
    save();
    var msg = '시즌 ' + S.season + ' 시작 · ' + divName(S.division) + ' 리그';
    if (rv && rv.outcome === '승격') { msg = '시즌 ' + S.season + ' · 1부 리그 승격! 중계권과 스폰서 수입이 올랐습니다'; }
    if (rv && rv.outcome === '강등') { msg = '시즌 ' + S.season + ' · 2부 리그로 강등 · 다시 올라가야 합니다'; }
    if (aged && aged.count) { msg += ' · 노화 ' + aged.count + '명 피지컬 하락'; }
    if (retOut && retOut.forced.length) { msg += ' · 은퇴 ' + retOut.forced.length + '명(38세 자동)'; }
    toast(msg);
    renderAll();
    /* v56 — 졸업 대상이 있으면 시즌 시작 직후 결정 화면 */
    if (gradAskN > 0) { global.setTimeout(function () { openYouthGrad(); }, 380); }
    /* v114 — 36~37세 은퇴 제안은 졸업 결정이 끝난 뒤에 한 장 */
    else if (retOut && retOut.ask.length) { global.setTimeout(function () { retireAskSheet(); }, 900); }
  }

  /* 시즌 결산 모달 — 승격/잔류/강등 결과 · 플레이오프 · 1부 진출 보상 상향 */
  function openSeasonReview() {
    var rv = ensureSeasonReview();
    if (!rv) { return; }
    var i, poHTML = '', proHTML = '', relHTML = '';
    for (i = 0; i < rv.playoff.length; i++) {
      var L = rv.playoff[i];
      poHTML += '<div class="rv-po"><span class="st">' + L.stage + '</span>' +
        '<span class="tm">' + esc(L.home) + '</span>' +
        '<b class="sc">' + L.hs + ' : ' + L.as + '</b>' +
        '<span class="tm away">' + esc(L.away) + '</span>' +
        (L.pk ? '<em>PK</em>' : '') + '</div>';
    }
    for (i = 0; i < rv.promoted.length; i++) { proHTML += '<span class="chip lime">' + esc(rv.promoted[i].name) + '</span>'; }
    for (i = 0; i < rv.relegated.length; i++) { relHTML += '<span class="chip coral">' + esc(rv.relegated[i].name) + '</span>'; }
    var outCls = rv.outcome === '승격' ? 'lime' : (rv.outcome === '강등' ? 'coral' : '');
    var bHTML = '', bArr = rv.board || [], bi;
    for (bi = 0; bi < bArr.length; bi++) {
      var bg = bArr[bi];
      bHTML += '<div class="rv-row"><span>' + esc(bg.label) + '</span><b class="' + (bg.done ? 'lime' : '') + '">' +
        (bg.done ? '달성' : '미달') + '</b><em>' + (bg.done ? '+' + fmt(bg.reward.money) : '—') + '</em></div>';
    }
    var cupBody = rv.cup ? (rv.cup.mine ? '우승 🏆' : (CUP_TIERS[Math.min(5, rv.cup.reached)] + ' 진출')) : '—';
    var cupChamp = rv.cup && rv.cup.champion ? '우승 ' + rv.cup.champion : '';
    /* v103 — 재정 결산: 시즌 종료 잔액 · 마지막 라운드 순수익 · 다음 시즌 지급 예정을
       한 자리에 같은 이름으로 묶어, '이전 경기 순수익'과 '지금 잔액'이 섞여 보이지 않게 한다. */
    var lastRep = S.lastReport;
    var lastNet = (lastRep && lastRep.wage && typeof lastRep.wage.net === 'number') ? lastRep.wage.net : null;
    var moneyEnd = (typeof rv.moneyEnd === 'number' && isFinite(rv.moneyEnd)) ? rv.moneyEnd : moneySafe(S.money);
    var moneyNow = moneySafe(S.money);
    var nextIn = rv.prize || 0, fi;
    for (fi = 0; fi < bArr.length; fi++) {
      if (bArr[fi].done && bArr[fi].reward) { nextIn += bArr[fi].reward.money || 0; }
    }
    if (rv.academy && rv.academy.reward) { nextIn += rv.academy.reward.money || 0; }
    var finHTML = '<div class="rv-sec"><div class="rv-h">재정 결산 <span>결산 화면 · 같은 시점 기준</span></div><div class="rv-rows">' +
      '<div class="rv-row"><span>시즌 종료 잔액</span><b>' + fmt(moneyEnd) + '</b><em>마지막 라운드 주급 차감 뒤</em></div>' +
      '<div class="rv-row"><span>마지막 라운드 순수익</span><b class="' + (lastNet != null && lastNet < 0 ? 'coral' : 'lime') + '">' +
        (lastNet == null ? '—' : ((lastNet >= 0 ? '+' : '-') + fmt(Math.abs(lastNet)))) + '</b><em>경기 수입 − 주급</em></div>' +
      (moneyNow !== moneyEnd ? '<div class="rv-row"><span>현재 잔액</span><b>' + fmt(moneyNow) + '</b><em>이벤트·후원 반영</em></div>' : '') +
      '<div class="rv-row"><span>새 시즌 지급 예정</span><b class="lime">+' + fmt(nextIn) + '</b><em>리그 상금 · 보드진 · U-18</em></div>' +
      '</div></div>';
    var body =
      '<div class="rv-hero"><span class="rv-out ' + outCls + '">' + rv.outcome + '</span>' +
      '<div><b>' + divName(rv.division) + ' 최종 ' + rv.rank + '위 · 승점 ' + rv.pts + '</b>' +
      '<em>' + (rv.division === 2 ? '2부 우승 ' + esc(rv.champion2) : '1부 우승 ' + esc(rv.champion1)) + (rv.playoffText ? ' · ' + rv.playoffText : '') + '</em></div></div>' +
      '<div class="rv-sec"><div class="rv-h">승격 플레이오프 <span>3~6위 · 4강 → 결승</span></div>' + poHTML +
      '<div class="tiny muted" style="margin-top:3px">승격 PO 우승 · ' + esc(rv.playoffWinner) + '</div></div>' +
      '<div class="rv-sec"><div class="rv-h">1부 승격 3팀</div><div class="rv-chips">' + proHTML + '</div></div>' +
      '<div class="rv-sec"><div class="rv-h">2부 강등 3팀</div><div class="rv-chips">' + relHTML + '</div></div>' +
      '<div class="rv-sec aw-sec"><div class="rv-h">시즌 시상식 <span>MVP · 득점왕 · 도움왕 · 베스트 11</span></div>' + awardsHTML(rv.awards) + '</div>' +
      '<div class="rv-sec"><div class="rv-h">FA컵 <span>1·2부 32강 · 단판</span></div>' +
      '<div class="rv-rows"><div class="rv-row"><span>우리 구단</span><b class="' + (rv.cup && rv.cup.mine ? 'lime' : '') + '">' + esc(cupBody) + '</b><em>' + esc(cupChamp) + '</em></div></div></div>' +
      '<div class="rv-sec"><div class="rv-h">U-18 아카데미 리그 <span>2군 · 시즌 순위 보상</span></div>' + academyReviewHTML(rv.academy) + '</div>' +
      '<div class="rv-sec"><div class="rv-h">보드진 목표 <span>달성 시 새 시즌에 지급</span></div><div class="rv-rows">' + bHTML + '</div></div>' +
      '<div class="rv-sec"><div class="rv-h">시즌 보상 <span>새 시즌 시작 때 지급</span></div>' +
      '<div class="rv-rows">' +
      '<div class="rv-row"><span>리그 상금</span><b>' + fmt(rv.prize || 0) + '</b><em>' + rv.rank + '위</em></div>' +
      '<div class="rv-row"><span>중계권</span><b>' + fmt(rv.tvFrom) + ' → ' + fmt(rv.tvTo) + '</b><em>경기당</em></div>' +
      '<div class="rv-row"><span>리그</span><b>' + divName(rv.division) + ' → ' + divName(rv.nextDivision) + '</b><em>20팀 · 38라운드</em></div>' +
      '</div></div>' + finHTML +
      '<button class="btn primary wide" style="margin-top:8px" data-act="newseason">새 시즌 시작</button>';
    setSheet('시즌 ' + rv.season + ' 결산 · ' + divName(rv.division), body, 'rv-sheet', 1);
  }

  function renderMatchIdle() {
    var box = document.getElementById('screen-match');
    if (!box) { return; }
    if (DS.Match && DS.Match.running) { return; }
    box.classList.add('idle');
    var next = currentOpponent(), html = '';
    html += '<div class="hero" style="margin-bottom:10px">' +
      '<img class="hero-img" style="height:132px;object-position:70% 45%" src="assets/hero-banner.jpg" alt="">' +
      '<div class="hero-in"><div class="hero-kicker">MATCH CENTER</div>' +
      '<div class="hero-title" style="font-size:17px">90분의 전술, 한 장의 카드</div>' +
      '<div class="hero-sub">모멘텀을 모아 경기를 뒤집으세요</div></div></div>' +
      '<div class="mgr-wrap" data-act="mgrmodal">' + managerHTML('strip') +
      '<span class="mgr-go">감독실 ›</span></div>';
    if (S.seasonOver) {
      html += '<div class="card"><div class="card-head"><b>시즌 종료</b></div><div class="tiny muted">공식전 탭에서 새 시즌을 시작하세요.</div></div>';
    } else if (next) {
      var opp = opponentTeam(next.id);
      var prep = prepareOpp('league');
      html += '<div class="card"><div class="card-head"><b>킥오프 준비</b><span class="meta">' + (S.round + 1) + '라운드</span></div>' +
        '<div class="vs"><div class="vs-team"><canvas data-emblem="' + S.club.emblem + '" data-kit="' + S.club.kit.shirt + '|' + S.club.kit.trim + '" width="38" height="44"></canvas><span class="nm">' + esc(S.club.name) + '</span></div>' +
        '<div class="vs-mid"><b>VS</b><span>' + oppFormation(opp) + ' · ' + DS.tacticStyle(oppManager(opp).tacticStyle).name + '</span></div>' +
        '<div class="vs-team"><canvas data-emblem="' + opp.emblem + '" data-kit="' + opp.kit.shirt + '|' + opp.kit.trim + '" width="38" height="44"></canvas><span class="nm">' + esc(opp.short) + '</span></div></div>' +
        '<div class="kpis" style="margin-bottom:8px"><div class="kpi"><b class="lime">' + xgEstimate(opp.strength).toFixed(1) + '</b><span>xG</span></div>' +
        '<div class="kpi"><b>' + pressLevel() + '</b><span>압박</span></div><div class="kpi"><b class="coral">-' + staminaCost() + '%</b><span>체력</span></div></div>' +
        '<button class="btn primary wide" data-act="kickoff">킥오프</button></div>';
      html += scoutHTML(prep);
    }
    html += '<div class="card"><div class="card-head"><b>조작 안내</b></div>' +
      '<div class="tiny muted" style="line-height:1.75">· <b>모멘텀</b> — 패스·태클·슈팅으로 게이지를 채웁니다.<br>' +
      '· <b>전술 카드</b> — 하단 손패 3장 중 하나를 발동해 피치 AI와 득점 확률을 바꿉니다.<br>' +
      '· <b>배속 · 전술 · 교체</b> — 경기 중 언제든 조작할 수 있습니다.</div></div>';
    box.innerHTML = html;
    paintEmblems(box);
  }

  /* ── v20 ① — 라이브 터치라인 지시 UI (컴팩트 바 + 드로어) ── */
  var TOUCH_GROUPS = [
    { k: 'mentality', label: '공격 성향', opts: [['defensive', '수비적'], ['balanced', '균형'], ['attacking', '공격적'], ['allout', '총공세']] },
    { k: 'pressing', label: '압박 강도', opts: [['low', '낮음'], ['normal', '보통'], ['high', '전방 압박']] },
    { k: 'line', label: '수비 라인', opts: [['deep', '내리기'], ['standard', '표준'], ['high', '올리기']] },
    { k: 'focus', label: '공격 루트', opts: [['balance', '밸런스'], ['left', '좌측'], ['center', '중앙'], ['right', '우측']] }
  ];
  /* v98 ⑥ — 이 화면(드로어·요약 줄)은 지금 엔진에 걸리는 **세이브된 지시**를 보여 줘야 한다.
     v97c까지는 매번 touchInit() 기본값(S.tactics 기반)을 그려서, 지난 경기에서 고른
     성향·압박·라인·공격 루트가 화면에서는 기본값으로 보이고 버튼 하이라이트도 어긋났다. */
  function touchValid(k, v, fallback) {
    var g = null, i;
    for (i = 0; i < TOUCH_GROUPS.length; i++) { if (TOUCH_GROUPS[i].k === k) { g = TOUCH_GROUPS[i]; } }
    if (!g) { return fallback; }
    for (i = 0; i < g.opts.length; i++) { if (g.opts[i][0] === v) { return v; } }
    return fallback;
  }
  function touchInit() {
    var men = S.tactics === 'defense' ? 'defensive' : (S.tactics === 'attack' ? 'attacking' : (S.tactics === 'allout' ? 'allout' : 'balanced'));
    var t = (S && S.touch) ? S.touch : null;
    return {
      mentality: touchValid('mentality', t && t.mentality, men),
      pressing: touchValid('pressing', t && t.pressing, 'normal'),
      line: touchValid('line', t && t.line, 'standard'),
      focus: touchValid('focus', t && t.focus, 'balance')
    };
  }
  function touchLabelOf(k, v) {
    var i, j, g;
    for (i = 0; i < TOUCH_GROUPS.length; i++) {
      g = TOUCH_GROUPS[i];
      if (g.k !== k) { continue; }
      for (j = 0; j < g.opts.length; j++) { if (g.opts[j][0] === v) { return g.opts[j][1]; } }
    }
    return v;
  }
  function touchSummaryParts(cur) {
    cur = cur || touchInit();
    /* v45 — 지시가 숫자로 무엇을 바꿨는지 앞에 붙인다(슈팅 시도 · 수비 접근 속도).
       스트립 폭이 좁아 라벨은 짧게, 배율은 한 번만 보여 준다. */
    var shotK = { defensive: 0.84, balanced: 1, attacking: 1.15, allout: 1.30 }[cur.mentality];
    if (typeof shotK !== 'number') { shotK = 1; }
    var head = shotK === 1 ? '슛 100%' : ('슛×' + shotK.toFixed(2).replace(/0$/, ''));
    var ch = { low: -8, normal: 0, high: 9 }[cur.pressing] || 0;
    if (ch) { head += ' 접근' + (ch > 0 ? '+' : '') + ch + '%'; }
    var short = { '전방 압박': '전방', '밸런스': '양쪽', '표준': '기본' };
    var lab = function (k, v) { var s = touchLabelOf(k, v); return short[s] || s; };
    /* v97b ③ — 4항목은 구분자 좁게(가운데점 공백 없이) 붙여 한 줄에 들어가게 한다 */
    var vals = lab('mentality', cur.mentality) + '·' + lab('pressing', cur.pressing) + '·' +
      lab('line', cur.line) + '·' + lab('focus', cur.focus);
    return { head: head, vals: vals };
  }
  function touchSummary(cur) {
    var p = touchSummaryParts(cur);
    return p.head + ' · ' + p.vals;
  }
  /* v97b ③ — 스트립은 두 줄: 위(작게) 효과 숫자 · 아래(굵게) 지시 4항목 */
  function touchSummaryHTML(cur) {
    var p = touchSummaryParts(cur);
    return '<b class="tl-num">' + p.head + '</b><i class="tl-vals">' + p.vals + '</i>';
  }
  function touchDrawerHTML() {
    var cur = touchInit(), html = '', i, j, g;
    html += '<div class="mt-head"><b>터치라인 지시</b><button class="mt-x" data-act="touchdrawer" aria-label="닫기">✕</button></div>';
    html += '<div class="mt-groups">';
    for (i = 0; i < TOUCH_GROUPS.length; i++) {
      g = TOUCH_GROUPS[i];
      html += '<div class="mt-g"><span class="mt-lbl">' + g.label + '</span><div class="mt-opts">';
      for (j = 0; j < g.opts.length; j++) {
        html += '<button data-act="touch" data-k="' + g.k + '" data-v="' + g.opts[j][0] + '" class="' + (cur[g.k] === g.opts[j][0] ? 'on' : '') + '">' + g.opts[j][1] + '</button>';
      }
      html += '</div></div>';
    }
    html += '</div><div class="mt-foot">바꾸면 침투 인원 · 슈팅 시도 · 압박 속도 · 박스 밀집도가 즉시 달라집니다</div>';
    return html;
  }
  function updateTouchHud(st) {
    if (!st) { return; }
    var chips = document.getElementById('m-tl-chips');
    if (chips) { chips.innerHTML = touchSummaryHTML(st); }
    /* v29 ③ — 하단 감독 줄: 감독 성향이 아니라 지금 내가 내린 지시(성향)를 실시간으로 보여 준다 */
    var cs = document.getElementById('m-tk-style');
    if (cs && st.mentality) {
      var lab = touchLabelOf('mentality', st.mentality);
      if (cs.textContent !== lab) {
        cs.textContent = lab;
        cs.className = 'tk-style flash tone-' + st.mentality;
        global.setTimeout(function () { if (cs) { cs.className = 'tk-style tone-' + st.mentality; } }, 620);
      }
    }
    var box = document.getElementById('m-touch');
    if (!box) { return; }
    var btns = box.querySelectorAll('button[data-act="touch"]'), i, k, v;
    for (i = 0; i < btns.length; i++) {
      k = btns[i].getAttribute('data-k');
      v = btns[i].getAttribute('data-v');
      btns[i].classList.toggle('on', st[k] === v);
    }
  }

  function renderMatchLive(oppTeam, kind) {
    document.body.classList.add('in-match');
    applyAdminClass();
    /* v79 — 어느 대회 경기인지 상단 바에 표시 (FA컵이 일정에서 자동으로 들어온다) */
    var compTag = '';
    if (kind === 'cup') {
      var cnH = cupNext();
      compTag = '🏆 FA컵 ' + (cnH ? cnH.round : '');
    } else if (kind === 'league') { compTag = divName(S.division) + ' 리그'; }
    else if (kind === 'hof') { compTag = '올스타전'; }
    else if (kind === 'cont') { compTag = '대륙 챔피언스'; }
    else if (kind === 'cwc') { compTag = '클럽 월드컵'; }
    else if (kind === 'worldcup') { var wcH = DS.V109 ? DS.V109.wcNext(S) : null; compTag = '🌍 월드컵 ' + (wcH ? wcH.stage : ''); }
    var box = document.getElementById('screen-match');
    if (box) { box.classList.remove('idle'); }
    box.innerHTML =
      '<div class="m-top">' +
      '<div class="mt-team home"><canvas data-emblem="' + S.club.emblem + '" data-kit="' + S.club.kit.shirt + '|' + S.club.kit.trim + '" width="20" height="24"></canvas>' +
      '<span class="mt-name">' + esc(homeSideName(kind)) + '</span></div>' +
      '<div class="mt-mid"><div class="mt-score"><b id="m-gf">0</b><i>:</i><b id="m-ga">0</b></div>' +
      '<span class="mt-clock" id="m-clock">00\'</span>' +
      (compTag ? '<span class="mt-comp">' + esc(compTag) + '</span>' : '') + '</div>' +
      '<div class="mt-team away"><canvas data-emblem="' + oppTeam.emblem + '" data-kit="' + oppTeam.kit.shirt + '|' + oppTeam.kit.trim + '" width="20" height="24"></canvas>' +
      '<span class="mt-name">' + esc(oppTeam.short) + '</span></div>' +
      '<div class="mt-tools">' +
      /* v30 — 중계뷰 / 전체뷰 토글 */
      '<button class="tbtn view' + ((DS.Match && DS.Match.viewState && DS.Match.viewState().mode === 'full') ? ' on' : '') + '" data-act="viewmode" id="m-view" title="중계뷰 / 전체뷰">' +
      ((DS.Match && DS.Match.viewState && DS.Match.viewState().mode === 'full') ? '🗺 전체' : '📺 중계') + '</button>' +
      /* v63 — 시점 전환: 사선(아이소메트릭) ↔ 기본(정면 중계). v70 — 두 뷰 모두 초대형 피치 */
      '<button class="tbtn view iso' + ((!DS.Match || !DS.Match.isoState || DS.Match.isoState().on) ? ' on' : '') + '" data-act="isotoggle" id="m-iso" title="시점: 사선 뷰 / 기본 뷰">' +
      ((!DS.Match || !DS.Match.isoState || DS.Match.isoState().on) ? '📐 사선' : '▭ 기본') +
      '</button>' +
      '<button class="tbtn ico" data-act="mute" id="m-mute" title="음소거">' +
      ((DS.Match && DS.Match.isMuted && DS.Match.isMuted()) ? '🔇' : '🔊') + '</button>' +
      /* v62 — 스포츠 웹툰 컷인 ON/OFF (기본 ON, 터치 스킵은 카드 위에서) */
      '<button class="tbtn' + ((DS.Match && DS.Match.cutinState && DS.Match.cutinState()) ? ' on' : '') + '" data-act="cutintoggle" id="m-cutin-on" title="웹툰 컷인 켜기/끄기">' +
      '컷인 ' + ((DS.Match && DS.Match.cutinState && DS.Match.cutinState()) ? '켬' : '끔') + '</button>' +
      '<button class="tbtn" data-act="auto" id="m-auto" title="자동 개입">자동</button>' +
      '<div class="seg mini" id="m-speeds">' +
      '<button data-act="speed" data-v="1" class="on">×1</button>' +
      '<button data-act="speed" data-v="2">×2</button>' +
      '<button data-act="speed" data-v="3">×3</button></div>' +
      '<button class="tbtn ico" data-act="pause" id="m-pause">Ⅱ</button>' +
      '<button class="tbtn danger m-skip" data-act="adminskip" id="m-skip" title="관리자 모드 — 90분을 실제 엔진으로 즉시 시뮬레이션하고 결과서로 갑니다">⏭ 스킵</button>' +
      /* v94 — 감독 편의 패스: 이 경기가 빠른 진행 대상이면 언제든 90분 시뮬 */
      (quickSimEligible(kind) ? '<button class="tbtn danger m-qs" data-act="quicksim" id="m-qs" title="감독 편의 패스 — 90분을 실제 엔진으로 즉시 진행하고 결과서로 갑니다">⏭ 빠른 진행</button>' : '') +
      '<button class="tbtn danger" data-act="exitmatch">나가기</button>' +
      '</div></div>' +

      '<div class="m-body">' +
      '<div class="m-pitch-col"><div class="pitch-wrap">' +
      '<canvas id="m-pitch"></canvas>' +
      '<div class="sit" id="m-sit"><i></i><b>킥오프</b><span>경기 시작</span></div>' +
      '<div id="m-banner" class="goal-banner"></div>' +
      /* v29 ③ — 전술 상성 적중 피드백 칩 */
      '<div class="m-matchup" id="m-matchup"></div>' +
      /* v47 — 초보 감독 승부처 전술 팁(하프타임·후반 1회, 경기당 최대 2회) */
      '<div class="m-tip47" id="m-tip47"></div>' +
      /* v106 — 비서(한하늘) 경기 중 돌발 제보 + [전술 적용] */
      '<div class="m-secrep" id="m-secrep"></div>' +
      /* v25 — 피치 위 활성 전술카드 스트립 (남은 시간 게이지) */
      '<div class="tac-strip" id="m-tacstrip"></div>' +
      '</div>' +
      /* v21b ③ — 피치 아래 실시간 선발 11인 체력·평점 바 (높은 화면에서만 펼침) */
      '<div class="m-squad off" id="m-squad"><div class="ms-head"><b>선발 11인</b><span>체력 · 평점</span></div>' +
      '<div class="ms-grid" id="m-squad-grid"></div></div>' +
      '</div>' +

      '<aside class="m-side">' +
      '<div class="mom">' +
      '<div class="mom-top"><b>모멘텀</b><span class="uses" id="m-uses">개입 6/6</span>' +
      '<span class="val"><span id="m-mom-val">0</span><small>/100</small></span></div>' +
      /* v21b ⑤ — 손패 카드 발동 기준 눈금 (게이지 위 숫자 · 바 위 틱) */
      '<div class="mom-scale" id="m-mom-scale"></div>' +
      '<div class="mom-bar"><i id="m-mom-fill"></i><span class="mom-ticks" id="m-mom-ticks"></span></div>' +
      '<div class="mom-hint" id="m-mom-hint">모멘텀을 모으면 카드가 열립니다</div>' +
      '<div class="mom-buffs" id="m-buffs"></div>' +
      '</div>' +
      '<div class="m-mission" id="m-mission" style="display:none"></div>' +
      '<div class="hand v7" id="m-hand"></div>' +
      '<div class="m-live" id="m-live">' +
      '<div class="lv-row"><span class="lv-lbl">점유</span><span class="lv-bar"><i id="m-poss"></i></span><b id="m-poss-v">50%</b></div>' +
      '<div class="lv-row"><span class="lv-lbl">슈팅</span><b class="lv-shots" id="m-shots">0 <em>:</em> 0</b><span class="lv-min" id="m-min">0\'</span></div>' +
      '<div class="lv-row"><span class="lv-lbl">유효</span><b class="lv-shots" id="m-ont">0 <em>:</em> 0</b><span class="lv-xg" id="m-xg">xG 0.0 : 0.0</span></div>' +
      '<div class="lv-rate" id="m-rate"></div>' +
      '<div class="lv-tired none" id="m-tired">체력 40% 이하 없음</div>' +
      '</div>' +
      /* v20 ① — 라이브 터치라인 지시 + v113 — [지시][선수 교체]를 한 줄로 묶어 둘 다 40px 터치 영역 */
      '<div class="m-actrow"><button class="tl-strip" id="m-tl-strip" data-act="touchdrawer">' +
      '<span class="tl-lbl">지시</span><span class="tl-chips" id="m-tl-chips">' + touchSummaryHTML() + '</span><span class="tl-go">조작 ›</span></button>' +
      '<button class="btn dark m-sub" data-act="subs">선수 교체</button></div>' +
      '<div class="m-touch" id="m-touch">' + touchDrawerHTML() + '</div>' +
      '</aside></div>' +

      '<div class="m-ticker">' +
      '<span class="tk-lbl on" id="m-tk-cast">🎙 캐스터</span>' +
      '<span class="tk-lbl exp" id="m-tk-exp">🎧 해설</span>' +
      '<div class="cmt-body" id="m-comm-body"></div>' +
      '<span class="tk-mgr">👔 ' + esc(mgr().name) + ' · <b class="tk-style" id="m-tk-style">' +
        esc(touchLabelOf('mentality', touchInit().mentality)) + '</b> · ' + esc(S.formation) + '</span>' +
      '</div>';
    paintEmblems(box);
    var hand = document.getElementById('m-hand');
    if (hand) { hand.innerHTML = '<div class="tiny" style="color:rgba(233,244,221,.4)">카드를 불러오는 중…</div>'; }
  }

  function updateHud(st) {
    var now = Date.now();
    if (now - hudStamp < 150) { return; }
    hudStamp = now;
    var val = document.getElementById('m-mom-val');
    var fill = document.getElementById('m-mom-fill');
    if (val) { val.textContent = st.momentum; }
    if (fill) { fill.style.width = st.momentum + '%'; }
    updateMomentumGuide(st);
    updateLiveSquad(st);
    var buffs = document.getElementById('m-buffs');
    if (buffs) {
      var html = '', i, b2;
      /* v99 ② — 낮은 가로(844×390 등)에서는 발동 칩을 **한 줄**로 줄인다.
         칩이 줄바꿈하면 모멘텀 카드가 세로로 자라 우측 [지시]·[선수 교체]가 밀려 잘렸다.
         피치 우상단 '⚡ 전술 발동' 스트립이 전체 목록을 그대로 보여주므로,
         사이드바는 첫 칩 + '+N' 만 남긴다. */
      var narrowB = ((global.innerHeight || 900) <= 470);
      var shownB = (narrowB && st.buffs.length > 1) ? 1 : st.buffs.length;
      for (i = 0; i < shownB; i++) {
        b2 = st.buffs[i];
        html += '<span class="buffchip v25" style="--bc:' + (b2.color || '#c8f169') + '">' +
          '<b>' + esc(b2.tag || '') + '</b>' + esc(b2.name || b2.key) + ' <em>' + b2.left + 's</em>' +
          '<span class="bc-bar"><i style="width:' + (b2.pct == null ? 100 : b2.pct) + '%"></i></span></span>';
      }
      if (shownB < st.buffs.length) {
        html += '<span class="buffchip v25 more" title="피치 우상단에 발동 중인 전술 전체가 보입니다">+' +
          (st.buffs.length - shownB) + '</span>';
      }
      buffs.innerHTML = html;
    }
    /* v25 — 피치 위 활성 전술 스트립: 카드가 살아 있는 동안 계속 보이고, 게이지가 줄어든다 */
    var strip = document.getElementById('m-tacstrip');
    if (strip) {
      if (!st.buffs || !st.buffs.length) {
        if (strip.className !== 'tac-strip') { strip.className = 'tac-strip'; strip.innerHTML = ''; strip.removeAttribute && strip.removeAttribute('data-sig'); }
      } else {
        var stripSig = st.buffs.map(function (x) { return x.key; }).join(',');
        if (strip.getAttribute('data-sig') !== stripSig) {
          var sh = '<div class="tac-cap v45">⚡ 전술 발동</div>', si;
          for (si = 0; si < st.buffs.length; si++) {
            b2 = st.buffs[si];
            sh += '<div class="tac-pill" style="--pc:' + (b2.color || '#c8f169') + '">' +
              '<i class="d"></i><b>' + esc(b2.name || b2.key) + '</b>' +
              (b2.ace ? '<span class="ace">' + esc(b2.ace) + '</span>' : '') +
              '<u>' + b2.left + 's</u>' +
              '<span class="pbar"><i style="width:' + (b2.pct == null ? 100 : b2.pct) + '%"></i></span></div>';
          }
          strip.innerHTML = sh;
          strip.setAttribute('data-sig', stripSig);
        } else {
          var bars = strip.querySelectorAll('.pbar > i'), tus = strip.querySelectorAll('u'), bi;
          for (bi = 0; bi < bars.length && bi < st.buffs.length; bi++) {
            bars[bi].style.width = (st.buffs[bi].pct == null ? 100 : st.buffs[bi].pct) + '%';
            if (tus[bi]) { tus[bi].textContent = st.buffs[bi].left + 's'; }
          }
        }
        strip.className = 'tac-strip on v45';
      }
    }
    /* v44 — 경기 미션 진행도 */
    var mbox = document.getElementById('m-mission');
    if (mbox) {
      if (st.mission) {
        var ms = st.mission;
        var pct2 = Math.min(100, Math.round(ms.value / Math.max(1, ms.target) * 100));
        var sig = ms.key + '|' + ms.value + '|' + (ms.done ? 1 : 0) + '|' + (ms.failed ? 1 : 0);
        if (mbox.getAttribute('data-sig') !== sig) {
          mbox.setAttribute('data-sig', sig);
          mbox.className = 'm-mission' + (ms.done ? ' done' : '');
          mbox.innerHTML = '<div class="mm-top"><b>🎯 ' + esc(ms.label) + '</b><span>' +
            (ms.done ? '달성 · 모멘텀 +25' : (ms.failed ? '실패' : ms.value + ' / ' + ms.target)) + '</span></div>' +
            '<div class="mm-bar"><i style="width:' + (ms.done ? 100 : pct2) + '%"></i></div>' +
            '<div class="mm-hint">' + (ms.done ? '경기 후 교본·전술 조각 지급' : esc(ms.hint)) + '</div>';
        }
        mbox.style.display = '';
      } else { mbox.style.display = 'none'; }
    }
    /* v29 ③ — 전술 상성 피드백 칩: 적중 순간 4초간 피치 위에 떠 있다 */
    var mchip = document.getElementById('m-matchup');
    if (mchip && DS.Match && DS.Match.matchupState) {
      var mu = DS.Match.matchupState();
      var mfx2 = mu && mu.fx;
      if (mfx2 && mfx2.t > 0 && mfx2.tag) {
        var msig = mfx2.key + '|' + mfx2.tag + '|' + (mfx2.text || '');
        if (mchip.getAttribute('data-sig') !== msig) {
          mchip.setAttribute('data-sig', msig);
          mchip.innerHTML = '<b>' + esc(mfx2.tag) + '</b><span>' + esc(mfx2.text || '') + '</span>';
        }
        mchip.className = 'm-matchup on';
      } else if (mchip.className !== 'm-matchup') {
        mchip.className = 'm-matchup';
        mchip.innerHTML = '';
        mchip.removeAttribute('data-sig');
      }
    }
    var usesEl = document.getElementById('m-uses');
    if (usesEl) {
      usesEl.textContent = '개입 ' + (st.usesLeft === undefined ? 6 : st.usesLeft) + '/' + (st.limit || 6);
      usesEl.classList.toggle('out', st.usesLeft === 0);
    }
    /* v9 — 실시간 미니 스탯 */
    if (st.poss) {
      var possEl = document.getElementById('m-poss');
      var possV = document.getElementById('m-poss-v');
      if (possEl) { possEl.style.width = st.poss[0] + '%'; }
      if (possV) { possV.textContent = st.poss[0] + '%'; }
      var shotsEl = document.getElementById('m-shots');
      if (shotsEl) { shotsEl.innerHTML = st.shots[0] + ' <em>:</em> ' + st.shots[1]; }
      var onEl = document.getElementById('m-ont');
      if (onEl && st.onTarget) { onEl.innerHTML = st.onTarget[0] + ' <em>:</em> ' + st.onTarget[1]; }
      var xgEl = document.getElementById('m-xg');
      if (xgEl && st.xg) { xgEl.textContent = 'xG ' + st.xg[0].toFixed(1) + ' : ' + st.xg[1].toFixed(1); }
      var rateEl = document.getElementById('m-rate');
      if (rateEl && st.ratings) {
        var rh = '', ri2, rx;
        for (ri2 = 0; ri2 < st.ratings.top.length; ri2++) {
          rx = st.ratings.top[ri2];
          rh += '<span class="rt high">' + esc(rx.name) + ' ' + rx.rating.toFixed(1) + '</span>';
        }
        for (ri2 = 0; ri2 < st.ratings.low.length; ri2++) {
          rx = st.ratings.low[ri2];
          if (rx.rating >= 6.3) { continue; }
          rh += '<span class="rt low">' + esc(rx.name) + ' ' + rx.rating.toFixed(1) + '</span>';
        }
        var rsig = rh;
        if (rateEl.getAttribute('data-sig') !== rsig) {
          rateEl.setAttribute('data-sig', rsig);
          rateEl.innerHTML = rh;
        }
      }
      var minEl = document.getElementById('m-min');
      if (minEl) { minEl.textContent = (st.minute || 0) + "'"; }
      var tiredEl = document.getElementById('m-tired');
      if (tiredEl) {
        var sig = (st.tired || []).map(function (x) { return x.name + x.stam; }).join(',');
        if (tiredEl.getAttribute('data-sig') !== sig) {
          tiredEl.setAttribute('data-sig', sig);
          if (!st.tired || !st.tired.length) {
            tiredEl.className = 'lv-tired none';
            tiredEl.innerHTML = '체력 40% 이하 없음';
          } else {
            var th = '<b>체력 경고 ' + st.tired.length + '명</b>';
            for (var ti = 0; ti < st.tired.length && ti < 3; ti++) {
              var tt = st.tired[ti];
              th += '<span class="lv-chip' + (tt.stam < 25 ? ' hot' : '') + '">' + esc(tt.name) + ' ' + tt.stam + '%</span>';
            }
            if (st.tired.length > 3) { th += '<span class="lv-more">+' + (st.tired.length - 3) + '</span>'; }
            tiredEl.className = 'lv-tired';
            tiredEl.innerHTML = th;
          }
        }
      }
    }
    var hand = document.getElementById('m-hand');
    if (hand) {
      var sig = st.hand.map(function (c) { return c.key; }).join(',') + '|' + (st.usesLeft === 0 ? 'x' : '');
      if (sig !== hand.getAttribute('data-sig')) {
        var h = '', i, c;
        for (i = 0; i < st.hand.length; i++) {
          c = st.hand[i];
          h += '<button class="tcard v7" style="--cc:' + c.color + '" data-act="playcard" data-k="' + c.key + '">' +
            '<span class="tc-face">' + DS.tacticArtHTML(c.key) + '</span>' +
            '<span class="tc-main"><span class="tag">' + c.tag + '</span><span class="nm">' + c.name + '</span>' +
            '<span class="tc-desc">' + c.desc + '</span><span class="cd"></span></span>' +
            '<span class="cost"><em>' + c.cost + '</em> M</span>' +
            '</button>';
        }
        hand.innerHTML = h;
        hand.setAttribute('data-sig', sig);
      }
      var btns = hand.querySelectorAll('.tcard'), j, b, cd;
      for (j = 0; j < st.hand.length && j < btns.length; j++) {
        b = btns[j]; c = st.hand[j];
        var noUse = st.usesLeft === 0;
        b.disabled = noUse || !c.ready;
        b.classList.toggle('ready', !noUse && !!c.ready);
        b.classList.toggle('locked', noUse || !c.ready);
        cd = b.querySelector('.cd');
        cd.textContent = noUse ? '이번 경기 개입 완료' : (c.cooldown > 0 ? ('재장전 ' + c.cooldown + 's') : '');
      }
    }
  }

  /* v22 ⑤ / v83 — 모멘텀 눈금 라벨(22M · 30M · 34M …)이 가까울 때 서로 겹치지 않게 배치한다.
     v22는 줄(r0·r1·r2)을 CSS top 으로만 나눠 ① 숨은 상태(display:none)에서는 글자 폭을
     못 재 22px로 가정했고 ② 컨테이너 높이와 줄 위치가 어긋나면 라벨이 아래 요소를 덮었다.
     v83은 글자 폭을 실제로 재고(숨김이면 캔버스 measureText), 줄마다 인라인 top 을 주며,
     컨테이너 높이도 쓴 줄 수에 맞춰 늘린다 — 어떤 폭·코스트 조합에서도 라벨끼리 겹치지 않는다. */
  var _momMeasure = null;
  function momLabelWidth(el, text) {
    var w = el.offsetWidth || 0;
    if (w > 0) { return w; }
    /* 숨은 상태 — 캔버스로 실제 글자 폭을 잰다(7px 900 본문 + 6px 'M') */
    try {
      if (!_momMeasure) { _momMeasure = document.createElement('canvas').getContext('2d'); }
      _momMeasure.font = '900 7px system-ui, -apple-system, sans-serif';
      var t = String(text || '').replace(/M\s*$/, '');
      return Math.max(13, _momMeasure.measureText(t).width + 5.5);
    } catch (e) { return 20; }
  }
  function layoutMomScale(scale) {
    var labels = scale.querySelectorAll('b'), i, j, r, rowH = 10, gap = 3;
    if (!labels.length) { scale.style.height = ''; return; }
    var w = scale.clientWidth || 0;
    if (w < 40) { w = parseFloat(scale.getAttribute('data-w')) || 200; }
    var rows = [], used = 0;
    for (i = 0; i < labels.length; i++) {
      var el = labels[i];
      var pct = parseFloat(el.getAttribute('data-c')) || 0;
      var lw = momLabelWidth(el, el.textContent);
      if (lw > w - 2) { lw = Math.max(12, w - 2); }
      var left = w * pct / 100 - lw / 2;
      if (left < 1) { left = 1; }
      if (left + lw > w - 1) { left = Math.max(1, w - 1 - lw); }
      var right = left + lw;
      var placed = -1;
      for (r = 0; r < rows.length && placed < 0; r++) {
        var ok = true;
        for (j = 0; j < rows[r].length; j++) {
          if (left < rows[r][j][1] + gap && right > rows[r][j][0] - gap) { ok = false; break; }
        }
        if (ok) { placed = r; }
      }
      if (placed < 0) {
        if (rows.length < 3) { placed = rows.length; rows.push([]); }
        else {
          /* 세 줄로도 자리가 없으면 마지막 줄에서 오른쪽으로 밀어 최소 간격을 지킨다 */
          var last = rows[2][rows[2].length - 1];
          var nl = last ? Math.min(w - 1 - lw, last[1] + gap) : left;
          if (nl < 1) { nl = 1; }
          left = nl; right = nl + lw; placed = 2;
        }
      }
      rows[placed].push([left, right]);
      if (placed + 1 > used) { used = placed + 1; }
      el.className = 'r' + placed;
      el.style.top = (placed * rowH) + 'px';
      el.style.left = ((left + right) / 2 / w * 100).toFixed(2) + '%';
    }
    scale.style.height = (used * rowH + 1) + 'px';
    scale.setAttribute('data-w', String(w));
  }

  /* v21b ⑤ — 손패 카드들의 발동 기준(코스트)을 게이지 위 눈금과 틱으로 보여주고,
     지금 모멘텀에서 가장 싼 카드까지 얼마나 남았는지 한 줄로 안내한다. */
  function updateMomentumGuide(st) {
    var scale = document.getElementById('m-mom-scale');
    var ticks = document.getElementById('m-mom-ticks');
    var hint = document.getElementById('m-mom-hint');
    if (!ticks && !scale && !hint) { return; }
    var costs = [], i, c;
    for (i = 0; i < st.hand.length; i++) {
      c = st.hand[i].cost;
      if (costs.indexOf(c) < 0) { costs.push(c); }
    }
    costs.sort(function (a, b) { return a - b; });
    var sig = costs.join(',');
    if (ticks && ticks.getAttribute('data-costs') !== sig) {
      var th = '', t;
      for (t = 0; t < costs.length; t++) {
        th += '<b data-c="' + costs[t] + '" style="left:' + costs[t] + '%"></b>';
      }
      ticks.innerHTML = th;
      ticks.setAttribute('data-costs', sig);
    }
    /* v83 — 폭이 0인 숨은 상태(낮은 가로)에서는 다시 배치하지 않는다(매 프레임 재계산 방지).
       화면이 다시 보이면 resize 경로(layoutMomScale 직접 호출)가 폭을 새로 잰다. */
    var mw = scale ? scale.clientWidth : 0;
    if (scale && (scale.getAttribute('data-costs') !== sig || (mw >= 40 && scale.getAttribute('data-w') !== String(mw)))) {
      var sh = '';
      for (t = 0; t < costs.length; t++) {
        sh += '<b data-c="' + costs[t] + '" style="left:' + costs[t] + '%">' + costs[t] + '<i>M</i></b>';
      }
      scale.innerHTML = sh;
      scale.setAttribute('data-costs', sig);
      layoutMomScale(scale);
    }
    /* 지금 바로 누를 수 있는 카드 중 가장 싼 코스트 */
    var next = null;
    for (i = 0; i < st.hand.length; i++) {
      if (st.hand[i].cooldown > 0) { continue; }
      if (next === null || st.hand[i].cost < next) { next = st.hand[i].cost; }
    }
    var nodes = ticks ? ticks.querySelectorAll('b') : [], n;
    for (n = 0; n < nodes.length; n++) {
      var cv = +nodes[n].getAttribute('data-c');
      nodes[n].className = (next !== null && cv === next && st.momentum < cv) ? 'next' : (st.momentum >= cv ? 'on' : '');
    }
    if (hint) {
      var ht, cls = 'mom-hint';
      if (st.usesLeft === 0) { ht = '이번 경기 개입 완료'; cls += ' done'; }
      else if (next === null) { ht = '카드 재장전 중…'; }
      else if (st.momentum >= next) { ht = '지금 발동 가능 · 최소 ' + next + 'M'; cls += ' ready'; }
      else { ht = '다음 카드까지 -' + (next - st.momentum) + 'M · ' + next + 'M'; cls += ' next'; }
      if (hint.getAttribute('data-t') !== ht) { hint.textContent = ht; hint.setAttribute('data-t', ht); }
      hint.className = cls;
    }
  }

  /* v21b ③ — 선발 11인 체력·평점 (넓은 화면에서 피치 아래를 채운다) */
  function updateLiveSquad(st) {
    var box = document.getElementById('m-squad-grid');
    if (!box || !st.pitch) { return; }
    var sig = st.pitch.map(function (p) { return p.name + p.stam + p.rating; }).join('|');
    if (box.getAttribute('data-sig') === sig) { return; }
    box.setAttribute('data-sig', sig);
    var html = '', i, p, tone;
    for (i = 0; i < st.pitch.length; i++) {
      p = st.pitch[i];
      tone = p.stam <= 30 ? ' hot' : (p.stam <= 50 ? ' warn' : '');
      html += '<div class="ms-card' + tone + '">' +
        '<span class="ms-face">' + (p.face ? '<img src="' + p.face + '" alt="">' : '') + '</span>' +
        '<span class="ms-tx"><b>' + esc(p.name) + '</b><em>' + p.pos + ' · ' + p.stam + '%</em></span>' +
        '<span class="ms-bar"><i style="width:' + Math.max(2, Math.min(100, p.stam)) + '%"></i></span>' +
        '<b class="ms-rt" title="평점">' + p.rating.toFixed(1) + '<em>평점</em></b></div>';
    }
    box.innerHTML = html;
  }

  /* ═════════════════  v113 — 하프타임 팀 토크 (시트 1장) ═════════════════
     전반 종료(HT) → 팀 토크 시트 1회 → 후반 킥오프.
       · 선택지 3개(효과 문구·수치를 그대로 노출) · 경기당 1회 · [그냥 후반 시작]으로 건너뛸 수 있다
       · [자동 개입] 중이거나 이미 고른 경기는 시트를 띄우지 않고 기본값(효과 없음)으로 통과
       · 고른 한마디는 기존 하프타임 교체창에 '선택 칩'으로만 남는다(중복 선택 방지) */
  var v113Talk = { shown: 0, key: null };
  function v113TalkReset() { v113Talk = { shown: 0, key: null }; }
  function talkStateNow() {
    try { return (DS.Match && DS.Match.talkState) ? DS.Match.talkState() : { key: null }; } catch (e) { return { key: null }; }
  }
  function talkOpts() {
    if (DS.V113 && DS.V113.TALK) {
      return DS.V113.TALK.map(function (o) { return { k: o.k, icon: o.icon, name: o.name, fx: o.fx }; });
    }
    return [];
  }
  /* 하프타임 교체창·추천서에 들어가는 한 줄 — 고른 한마디를 그대로 보여 준다(다시 고르는 버튼은 없다) */
  function talkHTML() {
    var st = talkStateNow();
    if (!st || !st.key) {
      /* v123 — 호진님 제보: "하프타임 팀 토크가 안열려".
         [자동 개입] 중이거나 이미 한 번 지나간 경기는 시트가 자동으로 뜨지 않는데,
         교체창·추천서 안의 이 상자는 그냥 죽은 <div> 라 고를 방법이 없었다.
         → 상자 자체를 버튼으로 바꿔 누르면 팀 토크 시트가 열린다(자동·이미 지난 경기도 강제로). */
      return '<button type="button" class="tt-box quiet tt-open" data-act="wktalkopen" aria-label="하프타임 팀 토크 고르기">' +
        '<span class="tt-head"><b>🎙 하프타임 팀 토크</b>' +
        '<span>아직 고르지 않았습니다 · 눌러서 한마디 고르기</span></span>' +
        '<i class="wk-go">›</i></button>';
    }
    return '<div class="tt-box on"><div class="tt-head"><b>🎙 하프타임 팀 토크</b>' +
      '<span>' + esc(st.fx || '') + '</span></div>' +
      '<div class="tt-pick"><b>' + esc(st.name || st.label) + '</b><em>후반 시작에 적용</em></div></div>';
  }
  /* 자동 진행(자동 개입) 중에는 시트를 띄우지 않는다 */
  function v113TalkAuto() {
    try { return !!(DS.Match && DS.Match.isAuto && DS.Match.isAuto()); } catch (e) { return false; }
  }
  function v113TalkOpen(force) {
    if (!DS.Match || !DS.Match.running) { return false; }
    /* force — 하프타임 교체창·추천서에서 [하프타임 팀 토크]를 직접 눌렀을 때.
       자동 개입이 켜져 있어도, 이미 한 번 지나갔어도 시트를 연다(경기당 1회 규칙은 고른 뒤 지킨다). */
    if (!force) {
      if (v113Talk.shown || v113Talk.key) { return false; }
      if (v113TalkAuto()) { return false; }
    }
    v113Talk.shown = 1;
    /* #modal(z 40) 은 #m-overlay(z 55, 하프타임 교체창)보다 아래다 —
       하프타임 창 위에서 열 때는 시트가 가려지지 않게 잠깐 올려 준다(closeModal 에서 해제). */
    var subOv = document.getElementById('m-overlay');
    if (subOv && subOv.classList.contains('on') && document.body) { document.body.classList.add('tt-above'); }
    var body = '<div class="wk-lead">후반 15분을 바꿀 한마디 — 경기당 1회, 고르지 않아도 됩니다</div>' +
      '<div class="wk-talk-list">' +
      talkOpts().map(function (o) {
        return '<button class="wk-talk" data-act="wktalk" data-k="' + o.k + '">' +
          '<span class="wk-ic">' + o.icon + '</span>' +
          '<span class="wk-tb"><b>' + esc(o.name) + '</b><em>' + esc(o.fx) + '</em></span>' +
          '<i class="wk-go">›</i></button>';
      }).join('') +
      '</div>' +
      '<div class="wk-foot"><span>고르지 않으면 효과 없이 후반이 시작됩니다</span>' +
      '<button class="btn ghost" data-act="wktalkskip">그냥 후반 시작</button></div>';
    setSheet('🎙 하프타임 팀 토크', body, 'wk-talk-sheet');
    return true;
  }
  /* 시트를 닫은 뒤 — 기존 v28 추천서 → 교체창 순서 그대로 */
  function v113HalftimeAfter() {
    var adv = DS.Match && DS.Match.adviceState ? DS.Match.adviceState() : null;
    if (adv && adv.subsLeft > 0 && openAdvice(true)) { return; }
    openSubs(true);
  }

  /* ═════════════════  교체 ═════════════════ */
  /* v25 — 교체창 포지션 적성: 지금 내보낼 선수의 자리(pos)에 벤치 선수가 얼마나 맞는지 */
  function posFitOf(playerPos, slotPos) {
    if (!playerPos || !slotPos) { return null; }
    if (playerPos === slotPos) { return { m: '◎', l: '완전', c: 'f1' }; }
    var gp = DS.posGroup(playerPos), gs = DS.posGroup(slotPos);
    var lp = playerPos.charAt(0), ls = slotPos.charAt(0);
    var sideOk = lp === ls || lp === 'C' || ls === 'C';
    if (gp === gs) { return sideOk ? { m: '○', l: '적합', c: 'f2' } : { m: '△', l: '반대발', c: 'f3' }; }
    if ((gp === 'DF' && gs === 'MF') || (gp === 'MF' && gs === 'DF') || (gp === 'MF' && gs === 'FW') || (gp === 'FW' && gs === 'MF')) {
      return { m: '△', l: '인접', c: 'f3' };
    }
    return { m: '×', l: '부적합', c: 'f4' };
  }

  function openSubs(halftime) {
    subHalf = !!halftime;
    if (!halftime && DS.Match && DS.Match.running && DS.Match.pause) { DS.Match.pause(); }
    var st = DS.Match && DS.Match.subState ? DS.Match.subState() : null;
    if (!st) { return; }
    var ov = document.getElementById('m-overlay');
    if (!ov) { return; }
    var outHTML = '', inHTML = '', i, it;
    for (i = 0; i < st.onPitch.length; i++) {
      it = st.onPitch[i];
      outHTML += '<button class="sub-item' + (subState.outId === it.id ? ' on' : '') + (it.off ? ' off' : '') + '" data-act="subpick" data-side="out" data-id="' + it.id + '" ' + (it.off ? 'disabled' : '') + '>' +
        '<span class="sp">' + it.role + '</span><span class="sn">' + esc(it.name) + '</span><span class="sr">' + it.rating + '</span></button>';
    }
    /* 선택된 OUT 선수의 자리에 대한 적성 표시 */
    var outPos = null, k2;
    for (k2 = 0; k2 < st.onPitch.length; k2++) { if (st.onPitch[k2].id === subState.outId) { outPos = st.onPitch[k2]; } }
    for (i = 0; i < st.bench.length; i++) {
      it = st.bench[i];
      var fit = outPos ? posFitOf(it.pos, outPos.pos) : null;
      /* v53 — 그 자리에 넣었을 때의 실제 적성과 패널티(엔진과 같은 표) */
      var inP = byId(it.id);
      var apIn = (outPos && inP) ? DS.aptPenalty(inP, outPos.pos) : null;
      inHTML += '<button class="sub-item' + (subState.inId === it.id ? ' on' : '') + (it.used ? ' off' : '') + '" data-act="subpick" data-side="in" data-id="' + it.id + '" ' + (it.used ? 'disabled' : '') + '>' +
        '<span class="sp">' + it.pos + '</span><span class="sn">' + esc(it.name) + '</span>' +
        (fit ? '<span class="sf ' + fit.c + '" title="' + fit.l + (apIn ? ' · 적성 ' + apIn.apt + ' (' + apIn.label + ')' : '') + '">' +
          fit.m + (apIn && apIn.tier > 0 ? apIn.apt : '') + '</span>' : '') +
        '<span class="sr">' + it.rating + '</span></button>';
    }
    ov.innerHTML = '<div class="sub-panel">' +
      '<div class="sub-head"><b>선수 교체</b><span>남은 교체 ' + st.subsLeft + '/' + (st.subsMax || 5) + '회 · 최대 5회 · 벤치 ' + st.bench.length + '명' + (halftime ? ' · 하프타임' : '') + '</span></div>' +
      '<div class="sub-min">현재 ' + st.minute + '분 · 스코어 ' + st.score + '</div>' +
      /* v39 — 지금까지의 교체 기록 (인/아웃이 패널에서도 보인다) */
      ((st.subs && st.subs.length) ? '<div class="sub-log">' + st.subs.map(function (s2) {
        return '<b>🔄 ' + s2.min + "' " + esc(s2.out) + ' → ' + esc(s2.inn) + (s2.pos ? ' · ' + s2.pos : '') + '</b>';
      }).join('') + '</div>' : '') +
      '<div class="sub-mood">라커룸 ' + (function () { var t = liveTiredCount(); var av = liveSquadAvg(); return '<b style="color:' + (t ? '#c9662c' : '#2f8f62') + '">' + esc(T('선발 평균 체력(경기 중) {c}', { c: av })) + '</b> · ' + esc(T('지친 선수 {n}명', { n: t })) + ' · ' + esc(T('시너지 {s}', { s: lockSynText() || T('해당 없음') })); })() + '</div>' +
      (halftime ? talkHTML() : '') +
      '<div class="sub-cols"><div><div class="sub-title">OUT · 선발</div><div class="sub-list">' + outHTML + '</div></div>' +
      '<div><div class="sub-title">IN · 벤치</div><div class="sub-list">' + inHTML + '</div></div></div>' +
      '<div class="sub-btns"><button class="btn ghost" data-act="subclose">' + (halftime ? '그대로 후반' : '닫기') + '</button>' +
      '<button class="btn primary" data-act="subconfirm" ' + (!subState.inId || !subState.outId ? 'disabled' : '') + '>투입</button></div>' +
      /* v44 — 하프타임 두 버튼을 한 줄로 묶어 390px 화면에서도 잘리지 않게 */
      (halftime ? '<div class="row sub-halfbtns" style="gap:5px;margin-top:5px">' +
        '<button class="btn ghost grow" data-act="advopen">📋 수석코치 추천서</button>' +
        '<button class="btn dark grow" data-act="halftime2">후반 시작</button></div>' : '') +
      '</div>';
    ov.classList.add('on');
  }
  function closeSubs() {
    var ov = document.getElementById('m-overlay');
    if (ov) { ov.classList.remove('on'); }
    subState.inId = null; subState.outId = null;
  }

  /* ═════════════════  v28 — 수석코치 하프타임 교체 추천서 ═════════════════
     전반 45분에 엔진이 넘긴 실측값(경기 평점·체력·경고·적성)으로 '왜 바꿔야 하는지'를 정하고,
     벤치 7명 중 같은/비슷한 포지션이면서 OVR이 가장 높은 미출전 선수를 1:1로 붙인다.
     [원클릭 교체]는 DS.Match.substitute()를 바로 호출해 후반 라인업에 즉시 반영된다. */
  var ADV = {
    formAbs: 5.95,      /* 이 아래면 전반 부진 (6.0이 기준 평점) */
    formSoft: 5.99,     /* 팀 하위 2명이면 이 안에서도 부진으로 본다 — 6.0(기준)은 부진이 아니다 */
    formRank: 2,        /* 팀 하위 2명 — 팀 평균보다 낮으면 부진으로 함께 본다 */
    aptGap: 2,          /* 슬롯 적성이 자기 최고 적성보다 2 이상 낮으면 전술 부적응 */
    stam: 62,           /* 체력 62% 이하 → 고갈 위험 (하프타임 +11 회복 뒤 값) */
    stamProj: 55,       /* v44 (B8) — 전반 소모 속도로 경기 종료 체력을 예상해 55% 이하면 위험군 */
    dropForm: 2,        /* 부진 교체는 OVR -2까지 (더 약한 선수로 바꿔 팀을 약화시키지 않는다) */
    dropUrgent: 5,      /* 체력·경고처럼 어쩔 수 없는 교체는 OVR -5까지 */
    maxRows: 3
  };
  var advDone = [];     /* 이번 하프타임에 원클릭으로 마친 교체 */

  function advFit(benchPos, slotPos) {
    var f = posFitOf(benchPos, slotPos);
    if (!f) { return { mark: '△', cls: 'f3', score: 0, label: '적합' }; }
    return { mark: f.m, cls: f.c, score: f.m === '◎' ? 40 : (f.m === '○' ? 30 : (f.m === '△' ? 15 : 0)), label: f.l };
  }

  /* v44 (B8) — 전반 실측 소모 속도로 경기 종료 시점 체력을 예상한다.
     하프타임 76~78%는 지금 당장은 멀쩡해 보여도, 같은 속도라면 후반에 55% 아래로 떨어진다. */
  function projStam(p, min) {
    var m = Math.max(1, Math.min(90, min || 45));
    if (typeof p.stam !== 'number') { return 100; }
    var rate = Math.max(0, (100 - p.stam) / m);
    return Math.max(0, Math.round(p.stam - rate * (90 - m)));
  }

  /* 추천 1건에 붙일 '왜' — 부진·체력·경고를 한 사람에 여러 개 붙일 수 있다 */
  function advTagsOf(p, lowCut, minute) {
    var tags = [], score = 0, flags = { form: false, slot: false, stam: false, card: false };
    var formLow = (p.rating <= ADV.formAbs) ||
      (p.rating <= lowCut + 0.001 && p.rating <= ADV.formSoft);
    var slotBad = ((p.aptBest || 0) - (p.aptSlot || 0)) >= ADV.aptGap;
    if (formLow && slotBad) { tags.push('📉 경기력 저하 · 전술 부적응'); }
    else if (formLow) { tags.push('📉 경기력 저하'); }
    else if (slotBad) { tags.push('📉 전술 부적응'); }
    if (formLow) { score += (6.4 - p.rating) * 12; }
    if (slotBad) { score += 3.5; }
    var proj = projStam(p, minute);
    p.proj = proj;
    if (p.stam <= ADV.stam) {
      tags.push('😮‍💨 체력 고갈 위험'); score += (ADV.stam + 4 - p.stam) * 0.55; flags.stam = true;
    } else if (proj <= ADV.stamProj) {
      /* v44 — 지금은 괜찮아 보여도 후반에 55% 아래로 떨어지는 구간(하프타임 76~78%) */
      tags.push('😮‍💨 후반 체력 위험 · 예상 ' + proj + '%');
      score += (ADV.stamProj + 6 - proj) * 0.45;
      flags.stam = true;
    }
    if (p.yellows >= 1) { tags.push('🟨 경고 누적 · 퇴장 주의'); score += 6.5; flags.card = true; }
    flags.form = formLow; flags.slot = slotBad;
    return { tags: tags, score: score, flags: flags, proj: proj };
  }

  /* 벤치 후보 1:1 매칭 — 미출전 · 같은/비슷한 자리 · OVR · 적성 순.
     maxDrop: 선발보다 이만큼 약한 후보까지만 추천한다(체력·경고로 어쩔 수 없을 땐 넓힌다).
     맞는 자리가 없으면 null — 골키퍼 자리에 필드플레이어를 넣지는 않는다. */
  function advBestBench(outP, st, taken, maxDrop) {
    var best = null, i, b, fit, val;
    for (i = 0; i < st.bench.length; i++) {
      b = st.bench[i];
      if (b.used || taken[b.id]) { continue; }
      if (outP.ovr - b.ovr > maxDrop) { continue; }   /* 너무 약한 후보로 바꿔 팀을 약화시키지 않는다 */
      fit = advFit(b.pos, outP.pos);
      if (!fit.score) { continue; }              /* 골키퍼↔필드플레이어처럼 자리가 안 맞으면 추천하지 않는다 */
      val = fit.score + b.ovr * 0.9 + ((b.apt && b.apt[outP.pos]) || 1) * 1.2;
      if (!best || val > best.val) { best = { b: b, fit: fit, val: val }; }
    }
    return best;
  }

  /* 현재 라인업에서 추천 행을 다시 계산한다(교체할 때마다 새로) */
  function advRows(st) {
    var on = st.onPitch.slice(), i, p, t, cands = [], rows = [], taken = {}, lowCut = 6, rts = [];
    for (i = 0; i < on.length; i++) { rts.push(on[i].rating); }
    if (rts.length) {
      rts.sort(function (a, b) { return a - b; });
      lowCut = rts[Math.min(ADV.formRank, rts.length) - 1];
    }
    for (i = 0; i < on.length; i++) {
      p = on[i];
      t = advTagsOf(p, lowCut, st.minute);
      if (!t.tags.length) { continue; }
      cands.push({ p: p, tags: t.tags, score: t.score, flags: t.flags });
    }
    cands.sort(function (a, b) {
      if (b.score !== a.score) { return b.score - a.score; }
      if (a.p.rating !== b.p.rating) { return a.p.rating - b.p.rating; }
      return a.p.stam - b.p.stam;
    });
    for (i = 0; i < cands.length && rows.length < ADV.maxRows; i++) {
      var drop = (cands[i].flags.stam || cands[i].flags.card) ? ADV.dropUrgent : ADV.dropForm;
      var pick = advBestBench(cands[i].p, st, taken, drop);
      if (!pick) { continue; }
      taken[pick.b.id] = 1;
      rows.push({ out: cands[i].p, bench: pick.b, fit: pick.fit, tags: cands[i].tags, score: cands[i].score });
    }
    return { rows: rows, blocked: cands.length > 0 && rows.length === 0 };
  }

  function advTagHTML(tags) {
    var out = '', i;
    for (i = 0; i < tags.length; i++) {
      out += '<span class="adv-tag t' + i + '">' + tags[i] + '</span>';
    }
    return out;
  }

  function advRowHTML(r, st) {
    var o = r.out, b = r.bench, diff = b.ovr - o.ovr;
    var canSub = st.subsLeft > 0;
    return '<div class="adv-row" data-out="' + o.id + '" data-in="' + b.id + '">' +
      '<div class="adv-who adv-out">' +
        '<div class="adv-l1">' + posBadge(o.pos) + '<span class="adv-name">' + esc(o.name) + '</span>' +
          '<span class="adv-lmeta"><span class="adv-st' + (o.stam <= 40 ? ' hot' : '') + '">체력 ' + o.stam + '%' +
          (o.proj != null && o.proj < o.stam ? ' → ' + o.proj + '%' : '') + '</span>' +
          '<span class="adv-rt">평점 ' + o.rating.toFixed(1) + '</span></span></div>' +
        '<div class="adv-l2">' + advTagHTML(r.tags) + '</div>' +
      '</div>' +
      '<div class="adv-ar">→</div>' +
      '<div class="adv-who adv-in">' +
        '<div class="adv-l1">' + posBadge(b.pos) + '<span class="adv-name">' + esc(b.name) + '</span>' +
          '<span class="adv-fit ' + r.fit.cls + '" title="' + (r.fit.label || '') + '">' + r.fit.mark + '</span></div>' +
        '<div class="adv-l2"><span class="adv-ovr">OVR ' + b.ovr + '</span>' +
          '<span class="adv-diff' + (diff >= 0 ? ' up' : ' down') + '">' + (diff >= 0 ? '+' : '') + diff + '</span>' +
          '<span class="adv-bench">미출전</span></div>' +
      '</div>' +
      '<button class="adv-go" data-act="advsub" data-out="' + o.id + '" data-in="' + b.id + '"' +
        (canSub ? '' : ' disabled') + '>' + (canSub ? '원클릭 교체' : '횟수 소진') + '</button>' +
      '</div>';
  }

  function advDoneHTML(d) {
    return '<div class="adv-row done">' +
      '<div class="adv-who adv-out"><div class="adv-l1">' + posBadge(d.outPos) +
        '<span class="adv-name">' + esc(d.outName) + '</span></div>' +
        '<div class="adv-l2"><span class="adv-tag t9">' + (d.reason || '교체') + '</span></div></div>' +
      '<div class="adv-ar">→</div>' +
      '<div class="adv-who adv-in"><div class="adv-l1">' + posBadge(d.inPos) +
        '<span class="adv-name">' + esc(d.inName) + '</span></div>' +
        '<div class="adv-l2"><span class="adv-ovr">투입 완료</span></div></div>' +
      '<span class="adv-ok">✅ 교체 완료</span></div>';
  }

  /* v47 — 하프타임 패널·경기 중 힌트 바에 쓰는 1줄 전술 팁 카드 */
  function tipCardHTML(t) {
    if (!t) { return ''; }
    return '<div class="adv-tip ' + (t.cls || '') + '"><b>💡 초보 전술 팁 · ' + t.tag + '</b>' +
      '<span>' + t.body + '</span></div>';
  }

  function openAdvice(fresh) {
    var st = DS.Match && DS.Match.adviceState ? DS.Match.adviceState() : null;
    if (!st) { return false; }
    if (fresh) { advDone = []; }
    subHalf = true;             /* 하프타임 오버레이 — 뒤로가기에서도 후반이 시작된다 */
    renderAdvice(st);
    return true;
  }

  function renderAdvice(st) {
    var ov = document.getElementById('m-overlay');
    if (!ov) { return; }
    var plan = advRows(st), rows = plan.rows, html = '', i, weakest = null, wSrc = st.onPitch.slice();
    wSrc.sort(function (a, b) { return (a.rating - b.rating) || (a.stam - b.stam); });
    weakest = wSrc.length ? wSrc[0] : null;
    html += '<div class="adv-panel" role="dialog" aria-label="수석코치 하프타임 교체 추천서">' +
      '<div class="adv-head"><b>📋 수석코치 하프타임 교체 추천서</b>' +
        '<span class="adv-meta">전반 ' + st.minute + "' · " + st.score[0] + ' : ' + st.score[1] +
        ' · 남은 교체 ' + st.subsLeft + '/' + (st.subsMax || 5) + '회</span></div>' +
      '<div class="adv-sub">전반 평점·체력·경고를 기준으로 최대 ' + ADV.maxRows + '명 · 같은 포지션 미출전 벤치를 1:1로 붙였습니다</div>';
    for (i = 0; i < advDone.length; i++) { html += advDoneHTML(advDone[i]); }
    if (rows.length) {
      html += '<div class="adv-rows">';
      for (i = 0; i < rows.length; i++) { html += advRowHTML(rows[i], st); }
      html += '</div>';
    } else if (plan.blocked) {
      html += '<div class="adv-none"><b>추천할 선발은 있지만 지금 벤치에 넣을 만한 후보가 없습니다</b>' +
        '<span>그대로 후반을 시작하거나, 직접 교체에서 다른 선수를 고르세요.</span></div>';
    } else if (!advDone.length) {
      html += '<div class="adv-none"><b>전반전 전원 양호 · 교체 추천 없음</b>' +
        (weakest ? '<span>참고 · ' + esc(weakest.name) + ' (평점 ' + weakest.rating.toFixed(1) + ' · 체력 ' + weakest.stam + '%)</span>' : '') +
        '</div>';
    } else {
      html += '<div class="adv-none"><b>추천 교체를 모두 마쳤습니다</b><span>필요하면 직접 교체로 더 바꿀 수 있습니다.</span></div>';
    }
    if (st.subsLeft <= 0) {
      html += '<div class="adv-warn">교체 횟수를 모두 사용했습니다.</div>';
    }
    /* v47 — 하프타임 1줄 전술 팁(경기당 최대 2회 중 1회) */
    var htip = (DS.Match && DS.Match.tipFor) ? DS.Match.tipFor('half') : null;
    if (htip) { html += tipCardHTML(htip); if (DS.Match.tipPanelMark) { DS.Match.tipPanelMark(); } }
    html += talkHTML();
    html += '<div class="adv-foot">' +
      '<button class="btn primary" data-act="advstart">그대로 후반 시작</button>' +
      '<button class="btn ghost" data-act="advsubs">직접 선수 교체 열기</button>' +
      '</div></div>';
    ov.innerHTML = html;
    ov.classList.add('on');
  }

  /* ═════════════════  탭 · 렌더 ═════════════════ */
  /* ═══════════════════════════════════════════════════════════════════════
     v42 — RPG 장기 성장 5대 시스템 + 클럽하우스 확장
       ① 대륙 챔피언스 토너먼트 · 구단 명성(티어)
       ② 한계 돌파(각성) · 전용 패시브 슬롯 2칸
       ③ 감독 스킬트리 · 포메이션 숙련도
       ④ 세대교체 — 베테랑 은퇴 → 레전드 코치 전직 (+1:1 멘토링)
       ⑤ S매치 챌린지 타워 + 클럽하우스 4대 콘텐츠(연구소·스폰서·멘토링·오디션)
     세이브 키·구단 코드·저장소 이름은 그대로. 새 필드는 로드 시 전부 기본값 보정한다.
     ═══════════════════════════════════════════════════════════════════════ */

  var V42_ITEM_NAME = { book: '훈련 교본', shard: '전술 조각', core: '각성 코어' };
  var V42_ITEM_ICON = { book: '📘', shard: '🧩', core: '💠' };
  var V42_KIND_NAME = { cont: '대륙 챔피언스', tower: '챌린지 타워' };
  var clubSub = 'team';

  function defaultV42() {
    return {
      rep: 0, mp: 0, skills: {}, formExp: {},
      items: { book: 0, shard: 0, core: 0 },
      research: {},
      cont: defaultCont(),
      tower: { floor: 1, best: 0, cleared: {}, tries: 0 },
      coaches: [], retired: [],
      mentor: null,
      audition: { round: -1, cands: [], picked: null },
      deal: { season: 0, key: null },
      mday: { matches: 0, revenue: 0 },
      sub: 'team',
      log: []
    };
  }

  /* 선수 1명의 v42 필드 보정 (각성 단계 · 패시브 슬롯 2칸) */
  function ensureV42Player(p) {
    if (!p) { return p; }
    /* v53 — 옛 세이브의 적성표를 새 기준(주 포지션 9 · 인접 6~8 · 그 외 1~6)으로 한 번 정리 */
    if (DS.ensureAptitude) { DS.ensureAptitude(p); }
    if (p.devPlan && (typeof p.devPlan.left !== 'number' || typeof p.devPlan.pot !== 'number')) { p.devPlan = null; }
    if (typeof p.awaken !== 'number' || isNaN(p.awaken)) { p.awaken = 0; }
    p.awaken = clamp(Math.round(p.awaken), 0, 5);
    if (!Array.isArray(p.pass)) { p.pass = []; }
    var i, s;
    for (i = 0; i < 2; i++) {
      s = p.pass[i];
      if (!s || !DS.passiveOf(s.k)) { p.pass[i] = null; continue; }
      if (typeof s.lv !== 'number' || isNaN(s.lv)) { s.lv = 1; }
      s.lv = clamp(Math.round(s.lv), 1, 3);
    }
    if (p.pass.length > 2) { p.pass = p.pass.slice(0, 2); }
    while (p.pass.length < 2) { p.pass.push(null); }
    /* v54 — 레벨업 보상(특화 세부 스탯·마일스톤)을 옛 세이브에 한 번만 돌려준다 */
    if (DS.ensureLevelBonus) { DS.ensureLevelBonus(p); }
    /* v57 — 롤이 있는데 진화 상승치(p.roleBonus)가 없는 세이브는 지금 롤 기준으로 한 번 채운다 */
    if (DS.ensureRoleBonus) { DS.ensureRoleBonus(p); }
    /* v80 — 30세 이상 베테랑의 노련미 각성 기록(옛 세이브 보정) */
    if (DS.isVeteran && DS.isVeteran(p)) {
      if (!p.vet || typeof p.vet !== 'object') { p.vet = { aw: 0, b: {}, since: 0, log: [] }; }
      if (!p.vet.b || typeof p.vet.b !== 'object') { p.vet.b = {}; }
    }
    return p;
  }

  function ensureV42(d) {
    d = d || S;
    if (!d) { return null; }
    if (!d.v42 || typeof d.v42 !== 'object') { d.v42 = defaultV42(); }
    var v = d.v42, i;
    if (typeof v.rep !== 'number' || !isFinite(v.rep)) { v.rep = 0; }
    if (typeof v.mp !== 'number' || !isFinite(v.mp)) { v.mp = 0; }
    if (!v.skills || typeof v.skills !== 'object') { v.skills = {}; }
    if (!v.formExp || typeof v.formExp !== 'object') { v.formExp = {}; }
    if (!v.items || typeof v.items !== 'object') { v.items = { book: 0, shard: 0, core: 0 }; }
    var ik = ['book', 'shard', 'core'];
    for (i = 0; i < ik.length; i++) {
      if (typeof v.items[ik[i]] !== 'number' || !isFinite(v.items[ik[i]])) { v.items[ik[i]] = 0; }
      v.items[ik[i]] = Math.max(0, Math.round(v.items[ik[i]]));
    }
    if (!v.research || typeof v.research !== 'object') { v.research = {}; }
    if (!v.tower || typeof v.tower !== 'object') { v.tower = { floor: 1, best: 0, cleared: {}, tries: 0 }; }
    if (typeof v.tower.floor !== 'number') { v.tower.floor = 1; }
    if (typeof v.tower.best !== 'number') { v.tower.best = 0; }
    if (!v.tower.cleared || typeof v.tower.cleared !== 'object') { v.tower.cleared = {}; }
    if (typeof v.tower.tries !== 'number') { v.tower.tries = 0; }
    if (!Array.isArray(v.coaches)) { v.coaches = []; }
    if (!Array.isArray(v.retired)) { v.retired = []; }
    if (!Array.isArray(v.log)) { v.log = []; }
    if (v.mentor && typeof v.mentor !== 'object') { v.mentor = null; }
    if (!v.audition || typeof v.audition !== 'object') { v.audition = { round: -1, cands: [], picked: null }; }
    if (!Array.isArray(v.audition.cands)) { v.audition.cands = []; }
    if (typeof v.audition.round !== 'number') { v.audition.round = -1; }
    if (!v.deal || typeof v.deal !== 'object') { v.deal = { season: 0, key: null }; }
    if (v.deal.key && !DS.sponsorDealOf(v.deal.key)) { v.deal.key = null; }
    if (typeof v.deal.season !== 'number') { v.deal.season = 0; }
    if (!v.mday || typeof v.mday !== 'object') { v.mday = { matches: 0, revenue: 0 }; }
    if (typeof v.mday.matches !== 'number') { v.mday.matches = 0; }
    if (typeof v.mday.revenue !== 'number') { v.mday.revenue = 0; }
    if (v.sub === 'house') { v.sub = 'team'; }            /* v53 — 클럽하우스 탭 제거: 옛 세이브는 구단 탭으로 */
    if (v.sub !== 'team' && v.sub !== 'youth' && v.sub !== 'record') { v.sub = 'team'; }
    /* 시설(academy) · 선수 v42 필드 */
    if (d.facilities && typeof d.facilities.academy !== 'number') { d.facilities.academy = 0; }
    if (Array.isArray(d.squad)) {
      for (i = 0; i < d.squad.length; i++) { ensureV42Player(d.squad[i]); }
    }
    if (d.youth && Array.isArray(d.youth.intake)) {
      for (i = 0; i < d.youth.intake.length; i++) { ensureV42Player(d.youth.intake[i]); }
    }
    if (d.scoutCandidates && d.scoutCandidates.length) {
      for (i = 0; i < d.scoutCandidates.length; i++) { ensureV42Player(d.scoutCandidates[i]); }
    }
    if (d.transfer && Array.isArray(d.transfer.listings)) {
      for (i = 0; i < d.transfer.listings.length; i++) {
        if (d.transfer.listings[i] && d.transfer.listings[i].player) { ensureV42Player(d.transfer.listings[i].player); }
      }
    }
    ensureContFields(d);
    if (clubSub !== v.sub) { clubSub = v.sub; }
    return v;
  }

  /* ══════════════════════════════════════════════════════════════
     v44 — 숙적 구단 · U-18 아카데미 리그 · 개인상 레이스 · 미션 보상
     모두 '옛 세이브에 필드가 없으면 기본값' 으로 보정한다(진행 보존).
     ══════════════════════════════════════════════════════════════ */
  function defaultV44() {
    return {
      season: 0,
      rival: null,                                   /* {id,name,short,strength,emblem,kit,season} */
      rivalHist: { w: 0, d: 0, l: 0, gf: 0, ga: 0 },  /* 역대 맞대결 */
      rivalLog: [],
      reserve: null,                                 /* U-18 리그 {season, teams, scorers, mvp, mo} */
      ceremony: null,                                /* 유소년 MVP 승격식 {season, mvpId, done} */
      mission: { done: 0, last: null },
      race: { top: null }
    };
  }
  function ensureV44(d) {
    d = d || S;
    if (!d) { return null; }
    if (!d.v44 || typeof d.v44 !== 'object') { d.v44 = defaultV44(); }
    var w = d.v44;
    if (typeof w.season !== 'number') { w.season = 0; }
    if (w.rival && typeof w.rival !== 'object') { w.rival = null; }
    if (!w.rivalHist || typeof w.rivalHist !== 'object') { w.rivalHist = { w: 0, d: 0, l: 0, gf: 0, ga: 0 }; }
    var hk = ['w', 'd', 'l', 'gf', 'ga'];
    for (var i = 0; i < hk.length; i++) {
      if (typeof w.rivalHist[hk[i]] !== 'number') { w.rivalHist[hk[i]] = 0; }
    }
    if (!Array.isArray(w.rivalLog)) { w.rivalLog = []; }
    if (w.reserve && typeof w.reserve !== 'object') { w.reserve = null; }
    if (w.reserve && !Array.isArray(w.reserve.teams)) { w.reserve = null; }
    if (w.ceremony && typeof w.ceremony !== 'object') { w.ceremony = null; }
    if (!w.mission || typeof w.mission !== 'object') { w.mission = { done: 0, last: null }; }
    if (typeof w.mission.done !== 'number') { w.mission.done = 0; }
    if (!w.race || typeof w.race !== 'object') { w.race = { top: null }; }
    return w;
  }

  /* ── 숙적(라이벌) — 같은 리그에서 전력이 비슷한 팀을 시즌마다 한 팀 지정 ── */
  function ensureV44Season() {
    if (!S) { return; }
    var w = ensureV44();
    if (!w.rival || !w.rival.id || w.rival.season !== S.season) { w.rival = pickRival(); }
    if (!w.reserve || w.reserve.season !== S.season) { w.reserve = initReserveLeague(); }
    if (w.ceremony && w.ceremony.season !== S.season) { w.ceremony = null; }
  }

  function pickRival() {
    var pool = divTeams(S.division), myPow = teamPower(), best = null, i, t, dd;
    for (i = 0; i < pool.length; i++) {
      t = pool[i];
      if (!t || t.id === 'me') { continue; }
      /* 전력 차가 작을수록, 그리고 시즌마다 다른 팀이 되도록 해시 지터를 섞는다 */
      dd = Math.abs((t.strength || 60) - myPow) + (h32('rv' + S.season + '|' + t.id) % 11) * 0.55;
      if (!best || dd < best.d) { best = { t: t, d: dd }; }
    }
    if (!best) { return null; }
    return {
      id: best.t.id, name: best.t.name, short: best.t.short,
      strength: best.t.strength, emblem: best.t.emblem, kit: best.t.kit, season: S.season
    };
  }
  function rivalNow() { return (S && S.v44) ? S.v44.rival : null; }
  function rivalIs(team) {
    var rv = rivalNow();
    return !!(rv && team && rv.id === team.id);
  }
  function rivalRecordText() {
    var h = ensureV44().rivalHist;
    if (!h.w && !h.d && !h.l) { return '첫 맞대결'; }
    return h.w + '승 ' + h.d + '무 ' + h.l + '패';
  }
  function rivalTaunt(rv) {
    var lines = [
      rv.short + ' 감독: "이번 시즌은 우리가 위입니다. 그 구단은 아직 준비가 덜 됐어요."',
      rv.short + ' 캡틴: "작년에 진 걸 아직도 기억합니다. 오늘 갚겠습니다."',
      rv.short + ' 서포터즈: "오늘은 반드시 이깁니다 — 우리가 진짜 라이벌이죠."',
      rv.short + ' 감독: "우리 2군도 그 구단 1군을 이길 겁니다."'
    ];
    return lines[h32('taunt' + S.season + rv.id) % lines.length];
  }
  /* ── 경기 후 v44 보상: 미션 재료 지급 · 숙적전 전적/보상 ── */
  function v44After(kind, gf, ga, win, draw, meta, res) {
    var out = { mission: null, rival: null };
    if (res && res.mission) {
      out.mission = res.mission;
      if (res.mission.done) {
        /* 브리프대로 달성 시 훈련 교본/전술 조각 1개 지급.
           (4시즌 시뮬: 152경기 중 약 50% 달성 → 4시즌 교본 +38 · 조각 +38. 연구 8항목(조각 51)을
            4시즌에 걸쳐 완성하는 속도가 되고, 교본은 패시브 강화로 소비된다) */
        var rw = res.mission.reward || {};
        addItems(rw, '경기 미션 달성 — ' + res.mission.label);
        S.v44.mission.done = (S.v44.mission.done || 0) + 1;
        S.v44.mission.last = { season: S.season, round: S.round, label: res.mission.label, min: res.mission.doneMin || 0 };
        out.mission.granted = rw;
      }
    }
    if (meta && meta.isRival && kind === 'league') {
      var w = ensureV44(), rv = rivalNow(), h = w.rivalHist;
      h.gf += gf; h.ga += ga;
      if (win) { h.w++; } else if (draw) { h.d++; } else { h.l++; }
      var bonus = null;
      if (win) {
        repAdd(3, '숙적전 승리');
        S.fans += 120;
        teamForm(3, '숙적전 승리');
        addItems({ book: 1 }, '숙적전 승리');
        bonus = { rep: 3, fans: 120, form: 3, book: 1 };
      }
      var entry = { season: S.season, round: S.round, opp: rv ? rv.name : (meta.team ? meta.team.name : ''), gf: gf, ga: ga, home: meta.venueHome !== false };
      w.rivalLog.unshift(entry);
      if (w.rivalLog.length > 6) { w.rivalLog.pop(); }
      S.log.push('S' + S.season + ' 숙적전 vs ' + (rv ? rv.short : '') + ' ' + gf + ':' + ga + (win ? ' 승리' : (draw ? ' 무승부' : ' 패배')));
      out.rival = {
        name: rv ? rv.name : '', short: rv ? rv.short : '', gf: gf, ga: ga,
        result: win ? 'W' : (draw ? 'D' : 'L'), record: h.w + '승 ' + h.d + '무 ' + h.l + '패', bonus: bonus, hist: { w: h.w, d: h.d, l: h.l }
      };
    }
    return out;
  }

  function rivalCardHTML(opp) {
    var rv = rivalNow();
    if (!rv) { return ''; }
    var hot = rivalIs(opp);
    return '<div class="card rival-card' + (hot ? ' hot' : '') + '">' +
      '<div class="card-head"><b>🔥 숙적 구단</b><span class="meta">숙적 · S' + rv.season + '부터</span></div>' +
      '<div class="rvl-head">' +
      '<canvas data-emblem="' + rv.emblem + '" data-kit="' + rv.kit.shirt + '|' + rv.kit.trim + '" width="26" height="30"></canvas>' +
      '<div class="rvl-id"><b>' + esc(rv.name) + '</b><span>전력 ' + Math.round((rv.strength || 60) + AI_EFF_BONUS) + ' · 역대 ' + rivalRecordText() + '</span></div>' +
      (hot ? '<span class="chip coral">다음 경기 숙적전</span>' : '') + '</div>' +
      '<div class="rvl-quote">' + esc(rivalTaunt(rv)) + '</div>' +
      '<div class="tiny muted">승리하면 명성 +3 · 팬 +120 · 전원 폼 +3 과 숙적전 보상을 받습니다.</div></div>';
  }

  /* ── U-18 아카데미 리그 ───────────────────────────
     8개 아카데미(우리 U-18 + 7)가 라운드마다 한 경기씩 치른다.
     우리 경기는 playReserveRound 의 실제 결과를 쓰고, 나머지는 시드 기반으로 모의한다. */
  function academySeedTeams() {
    var pool = divTeams(S.division), out = [], i, t;
    var sorted = pool.slice().sort(function (a, b) { return (a.strength || 60) - (b.strength || 60); });
    for (i = 0; i < sorted.length && out.length < 7; i++) {
      t = sorted[(i * 3 + h32('ac' + S.season) % 2) % sorted.length];
      if (!t || out.some(function (x) { return x.id === t.id; })) { continue; }
      out.push(t);
    }
    /* 부족하면 앞에서부터 채운다 */
    for (i = 0; i < sorted.length && out.length < 7; i++) {
      if (!out.some(function (x) { return x.id === sorted[i].id; })) { out.push(sorted[i]); }
    }
    var list = [{ id: 'me', name: S.club.name.split(' ')[0] + ' U-18', short: 'U-18', strength: teamPower() - 8, me: true }];
    for (i = 0; i < out.length; i++) {
      list.push({
        id: 'ac_' + out[i].id, name: out[i].short + ' U-18', short: out[i].short + 'U18',
        strength: Math.max(38, Math.round((out[i].strength || 60) - 12))
      });
    }
    return list;
  }
  function initReserveLeague() {
    var teams = academySeedTeams(), i, rows = [];
    for (i = 0; i < teams.length; i++) {
      rows.push({
        id: teams[i].id, name: teams[i].name, short: teams[i].short, strength: teams[i].strength,
        p: 0, w: 0, d: 0, l: 0, gf: 0, ga: 0, pts: 0, me: !!teams[i].me
      });
    }
    return { season: S.season, teams: rows, scorers: {}, mo: 0, mvp: null };
  }
  function reserveLeague() {
    var w = ensureV44();
    if (!w.reserve || w.reserve.season !== S.season) { w.reserve = initReserveLeague(); }
    return w.reserve;
  }
  function reserveRowOf(L, id) {
    for (var i = 0; i < L.teams.length; i++) { if (L.teams[i].id === id) { return L.teams[i]; } }
    return null;
  }
  function sortAcademy(L) {
    L.teams.sort(function (a, b) {
      if (b.pts !== a.pts) { return b.pts - a.pts; }
      if ((b.gf - b.ga) !== (a.gf - a.ga)) { return (b.gf - b.ga) - (a.gf - a.ga); }
      return b.gf - a.gf;
    });
  }
  function simAcademyRound(L) {
    /* 우리 경기는 실제 결과로 이미 반영됐다 — 나머지 6팀을 3경기로 묶는다 */
    var others = L.teams.filter(function (t) { return !t.me; }), i, a, b, rng, edge, ga, gb, q;
    for (i = 0; i + 1 < others.length; i += 2) {
      a = others[i]; b = others[i + 1];
      rng = lcg(h32('ac' + L.season + '|' + (L.mo || 0) + '|' + a.id + '|' + b.id));
      edge = (a.strength - b.strength) / 14;
      ga = Math.max(0, Math.round(rng() * 2.4 + edge * 0.5));
      gb = Math.max(0, Math.round(rng() * 2.4 - edge * 0.5));
      a.p++; b.p++; a.gf += ga; a.ga += gb; b.gf += gb; b.ga += ga;
      if (ga > gb) { a.w++; b.l++; a.pts += 3; }
      else if (ga < gb) { b.w++; a.l++; b.pts += 3; }
      else { a.d++; b.d++; a.pts++; b.pts++; }
      /* v46 — 다른 구단 U-18 득점자도 기록해 '득점왕'이 실제 경쟁이 되게 한다 */
      for (q = 0; q < ga; q++) { aiAcademyScorer(L, a, q); }
      for (q = 0; q < gb; q++) { aiAcademyScorer(L, b, q); }
    }
    L.mo = (L.mo || 0) + 1;
    sortAcademy(L);
  }
  /* v46 — 상대 구단 U-18 득점자(이름은 시즌·구단·순번 시드로 고정, 초상화는 쓰지 않는다) */
  function aiAcademyScorer(L, team, slot) {
    if (!team) { return null; }
    var key = 'ai|' + team.id + '|' + slot;
    var s = L.scorers[key];
    if (!s) {
      var h = h32('acs' + (L.season || 0) + '|' + team.id + '|' + slot);
      var nm = DS.NAMES;
      var si = Math.abs(h) % nm.surname.length, gi = Math.abs(Math.floor(h / 997)) % nm.given.length;
      s = L.scorers[key] = {
        id: key, ai: true,
        name: nm.surname[si] + nm.given[gi],
        pos: ['ST', 'CF', 'LW', 'AM'][slot % 4], g: 0, a: 0, n: 0, rt: 0
      };
    }
    s.g += 1; s.rt += 6.6;
    return s;
  }
  function addReserveScorer(L, row) {
    if (!row || !row.name) { return; }
    var key = row.id || row.name;
    var s = L.scorers[key] || (L.scorers[key] = { id: row.id || '', name: row.name, pos: row.pos || '', g: 0, a: 0, n: 0, rt: 0 });
    s.g += row.goals || 0;
    s.a += row.assists || 0;
    s.n += 1;
    s.rt += row.rating || 6;
  }
  function reserveTopScorers(n) {
    var L = reserveLeague(), list = [], k, s;
    for (k in L.scorers) {
      if (!L.scorers.hasOwnProperty(k)) { continue; }
      s = L.scorers[k];
      list.push({ id: s.id || '', name: s.name, pos: s.pos, g: s.g, a: s.a, n: s.n, ai: !!s.ai, avg: s.n ? Math.round(s.rt / s.n * 10) / 10 : 0 });
    }
    list.sort(function (a, b) { return (b.g - a.g) || (b.a - a.a) || (b.avg - a.avg); });
    return list.slice(0, n || 5);
  }
  function reserveMVPCand() {
    var L = reserveLeague(), best = null, k, s, score;
    for (k in L.scorers) {
      if (!L.scorers.hasOwnProperty(k)) { continue; }
      s = L.scorers[k];
      /* v46 — U-18 MVP 는 우리 유망주만 (다른 구단 득점자는 승격식 대상이 아니다) */
      if (s.ai) { continue; }
      score = s.g * 3 + s.a * 2 + (s.n ? (s.rt / s.n - 6) * 10 : 0);
      if (!best || score > best.score) { best = { id: s.id, name: s.name, pos: s.pos, g: s.g, a: s.a, n: s.n, avg: s.n ? Math.round(s.rt / s.n * 10) / 10 : 0, score: score }; }
    }
    if (!best || !best.n) { return null; }
    return best;
  }
  function reserveSpotText() {
    var L = reserveLeague(), row = reserveRowOf(L, 'me'), rank = 0, i;
    sortAcademy(L);
    for (i = 0; i < L.teams.length; i++) { if (L.teams[i].me) { rank = i + 1; } }
    if (!row || !row.p) { return 'U-18 리그 시작 전'; }
    return 'U-18 ' + rank + '위 · ' + row.p + '경기 ' + row.w + '승 ' + row.d + '무 ' + row.l + '패 (' + row.gf + ':' + row.ga + ', ' + row.pts + '점)';
  }
  /* ═════════════════  v46 — U-18 아카데미 리그 시즌 보상 ═════════════════
     시즌 결산 때(reserveLeague 의 최종 순위) 우리 U-18 이 1경기 이상 치렀으면(row.p > 0) 지급한다.
       1위 우승  : 자금 +4,400 · 명성 +12 · 각성 코어 +1 · 전술 조각 +2   (v89: 8,000 → 4,400)
       2~3위    : 자금 +2,200 · 명성 +6 · 전술 조각 +1                     (v89: 4,000 → 2,200)
       득점왕    : 자금 +1,200 · 해당 유망주 EXP +150                     (v89: 2,000 → 1,200)
     지급은 '새 시즌 시작'(newSeason)에서 한 번만 — aca.awarded 플래그로 중복 지급을 막는다. */
  /* v89 — U-18 아카데미 리그 시즌 보상: 우승 8,000 → 4,400 · 상위권 4,000 → 2,200 · 득점왕 2,000 → 1,200.
     지급 시점(새 시즌 시작)과 명성·아이템 보상은 그대로 둔다. */
  var ACADEMY_REWARDS = {
    /* v106 — U-18 자동 상금 축소: 2부 리그 대비 과했던 우승 4,400 → 2,000 · 상위권 2,200 → 1,000 */
    champ: { money: 2000, rep: 12, core: 1, shard: 2, label: '우승' },
    top3: { money: 1000, rep: 6, core: 0, shard: 1, label: '상위권' }
  };
  var ACADEMY_TOP_BONUS = { money: 600, exp: 150 };

  function academyRewardTable() {
    return {
      champ: { money: ACADEMY_REWARDS.champ.money, rep: ACADEMY_REWARDS.champ.rep, core: ACADEMY_REWARDS.champ.core, shard: ACADEMY_REWARDS.champ.shard },
      top3: { money: ACADEMY_REWARDS.top3.money, rep: ACADEMY_REWARDS.top3.rep, core: ACADEMY_REWARDS.top3.core, shard: ACADEMY_REWARDS.top3.shard },
      topBonus: { money: ACADEMY_TOP_BONUS.money, exp: ACADEMY_TOP_BONUS.exp }
    };
  }

  function academySeasonResult() {
    var L = reserveLeague(), row = reserveRowOf(L, 'me'), i, rank = 0, team = null;
    sortAcademy(L);
    for (i = 0; i < L.teams.length; i++) { if (L.teams[i].me) { rank = i + 1; team = L.teams[i]; } }
    if (!row || !team) { return { played: false, season: S.season, rank: 0, p: 0 }; }
    var out = {
      played: true, season: S.season, rank: rank,
      p: team.p, w: team.w, d: team.d, l: team.l, gf: team.gf, ga: team.ga, pts: team.pts,
      tier: null, reward: { money: 0, rep: 0, core: 0, shard: 0 }, topScorer: null, scorerBonus: null, awarded: false
    };
    /* 한 경기도 치르지 않았으면(개막 전) 순위 보상 없음 */
    if (!(row.p > 0)) { return out; }
    var key = rank === 1 ? 'champ' : (rank <= 3 ? 'top3' : null);
    var t = key ? ACADEMY_REWARDS[key] : null;
    out.tier = key;
    if (t) { out.reward = { money: t.money, rep: t.rep, core: t.core, shard: t.shard }; }
    var top = reserveTopScorers(1)[0] || null;
    out.topScorer = top;
    if (top && top.g > 0 && !top.ai) {
      out.scorerBonus = { id: top.id || '', name: top.name, g: top.g, money: ACADEMY_TOP_BONUS.money, exp: ACADEMY_TOP_BONUS.exp };
      out.reward.money += ACADEMY_TOP_BONUS.money;
    }
    return out;
  }

  function applyAcademySeasonReward(aca) {
    if (!aca || !aca.played || !(aca.p > 0) || aca.awarded) { return null; }
    var rw = aca.reward || { money: 0, rep: 0, core: 0, shard: 0 };
    aca.awarded = true;
    if (rw.money) { S.money += rw.money; }
    if (rw.rep) { repAdd(rw.rep, 'U-18 ' + aca.rank + '위'); }
    var items = {};
    if (rw.core) { items.core = rw.core; }
    if (rw.shard) { items.shard = rw.shard; }
    if (items.core || items.shard) { addItems(items, 'U-18 아카데미 리그 ' + aca.rank + '위'); }
    if (aca.scorerBonus && aca.scorerBonus.id) {
      var bp = youthById(aca.scorerBonus.id);
      if (bp) { DS.addExp(bp, aca.scorerBonus.exp, mgr(), 'reserve'); }
    }
    var bits = [];
    if (rw.money) { bits.push(fmt(rw.money)); }
    if (rw.rep) { bits.push('명성 +' + rw.rep); }
    if (items.core) { bits.push('각성 코어 +' + items.core); }
    if (items.shard) { bits.push('전술 조각 +' + items.shard); }
    if (aca.scorerBonus) { bits.push('득점왕 ' + aca.scorerBonus.name + ' EXP +' + aca.scorerBonus.exp); }
    if (!S.log) { S.log = []; }
    S.log.push('S' + (aca.season || S.season) + ' U-18 아카데미 리그 ' + aca.rank + '위' +
      (aca.tier === 'champ' ? ' 우승 🏆' : (aca.tier === 'top3' ? ' 상위권' : '')) +
      (bits.length ? ' — ' + bits.join(' · ') : ' — 보상 없음'));
    return aca;
  }

  /* 결산 화면용 — U-18 최종 순위와 획득 보상 */
  function academyReviewHTML(aca) {
    if (!aca) { return '<div class="tiny muted">U-18 리그 기록이 없습니다.</div>'; }
    if (!aca.played || !(aca.p > 0)) {
      return '<div class="rv-rows"><div class="rv-row"><span>우리 U-18</span><b>경기 없음</b><em>보상 없음</em></div></div>' +
        '<div class="tiny muted" style="margin-top:3px">유망주를 2군 출전으로 올리면 시즌 순위 보상을 받습니다.</div>';
    }
    var rw = aca.reward || {}, bits = [];
    if (rw.money) { bits.push(fmt(rw.money)); }
    if (rw.rep) { bits.push('명성 +' + rw.rep); }
    if (rw.core) { bits.push('각성 코어 +' + rw.core); }
    if (rw.shard) { bits.push('전술 조각 +' + rw.shard); }
    var rows = '<div class="rv-row"><span>최종 순위</span><b class="' + (aca.tier === 'champ' ? 'lime' : '') + '">' + aca.rank + '위' +
      (aca.tier === 'champ' ? ' 우승 🏆' : (aca.tier === 'top3' ? ' 상위권' : '')) + '</b>' +
      '<em>' + aca.p + '경기 ' + aca.w + '승 ' + aca.d + '무 ' + aca.l + '패</em></div>' +
      '<div class="rv-row"><span>득실 · 승점</span><b>' + aca.gf + ' : ' + aca.ga + '</b><em>' + aca.pts + '점</em></div>' +
      '<div class="rv-row"><span>순위 보상</span><b>' + (bits.length ? bits.join(' · ') : '없음 (4위 이하)') + '</b>' +
      '<em>' + (aca.awarded ? '지급 완료' : '새 시즌 시작 시 지급') + '</em></div>';
    if (aca.scorerBonus) {
      rows += '<div class="rv-row"><span>득점왕 보너스</span><b>' + esc(shortName(aca.scorerBonus.name)) + ' ' + aca.scorerBonus.g + '골</b>' +
        '<em>' + fmt(aca.scorerBonus.money) + ' · EXP +' + aca.scorerBonus.exp + '</em></div>';
    } else if (aca.topScorer) {
      rows += '<div class="rv-row"><span>U-18 득점왕</span><b>' + esc(shortName(aca.topScorer.name)) + ' ' + aca.topScorer.g + '골</b>' +
        '<em>' + (aca.topScorer.ai ? '다른 구단' : '') + '</em></div>';
    }
    return '<div class="rv-rows">' + rows + '</div>';
  }

  function academyTableHTML(limit) {
    var L = reserveLeague(), i, rows = '', row;
    sortAcademy(L);
    var n = Math.min(limit || L.teams.length, L.teams.length);
    for (i = 0; i < n; i++) {
      row = L.teams[i];
      rows += '<tr class="' + (row.me ? 'me' : '') + '"><td class="rk">' + (i + 1) + '</td>' +
        '<td class="tm">' + esc(row.short) + '</td><td>' + row.p + '</td>' +
        '<td>' + (row.gf - row.ga > 0 ? '+' : '') + (row.gf - row.ga) + '</td><td class="pts">' + row.pts + '</td></tr>';
    }
    return '<table class="tbl tiny-tbl"><thead><tr><th>#</th><th style="text-align:left">U-18</th><th>경기</th><th>득실</th><th>승점</th></tr></thead><tbody>' + rows + '</tbody></table>';
  }
  function academyPanelHTML() {
    var L = reserveLeague(), sc = reserveTopScorers(4), i, scR = '', row = reserveRowOf(L, 'me'), rank = 0;
    sortAcademy(L);
    for (i = 0; i < L.teams.length; i++) { if (L.teams[i].me) { rank = i + 1; } }
    for (i = 0; i < sc.length; i++) {
      scR += '<div class="acs-row"><span class="acs-r">' + (i + 1) + '</span><b>' + esc(shortName(sc[i].name)) + '</b>' +
        '<em>' + sc[i].pos + '</em><span class="acs-g">' + sc[i].g + '골 ' + sc[i].a + '도움</span></div>';
    }
    return '<div class="card"><div class="card-head"><b>U-18 아카데미 리그</b><span class="meta">아카데미 · ' + (row && row.p ? rank + '위' : '개막 전') + '</span></div>' +
      academyTableHTML(8) +
      (scR ? '<div class="acs-head">득점 순위</div>' + scR : '<div class="tiny muted" style="margin-top:4px">2군 출전 등록한 유망주가 리그 라운드마다 U-18 경기를 치릅니다.</div>') +
      '<div class="tiny muted" style="margin-top:4px">' + esc(reserveSpotText()) + '</div>' +
      '<div class="ac-rew">시즌 보상 — <b>1위</b> 8,000 · 명성 +12 · 각성 코어 1 · 전술 조각 2 / <b>2~3위</b> 4,000 · 명성 +6 · 조각 1 / <b>득점왕</b> +2,000 · EXP +150</div></div>';
  }

  /* ── 리그 득점왕 · 도움왕 · 베스트11 레이스 ──
     내 선수는 실제 시즌 기록(S.stats), AI 는 시즌 예상치(aiSeasonCandidates)를
     진행 라운드 비율로 환산해 '지금까지의 경쟁'으로 보여 준다. */
  function seasonRace() {
    var stx = ensureStats(), mine = [], i, p, prog = S.fixtures && S.fixtures.length ? Math.min(1, (S.round || 0) / S.fixtures.length) : 0;
    for (i = 0; i < S.squad.length; i++) {
      p = S.squad[i];
      var rec = stx.by[p.id];
      if (!rec || !rec.n) { continue; }
      mine.push({
        id: p.id, name: p.name, pos: p.pos, team: S.club.name, teamShort: S.club.name.split(' ')[0],
        g: rec.g || 0, a: rec.a || 0, rt: rec.n ? Math.round(rec.rt / rec.n * 10) / 10 : 6,
        apps: rec.apps || 0, mine: true
      });
    }
    var tb = S.table.slice(), ob = S.otherTable.slice(), rankMap = {}, j;
    sortRows(tb); sortRows(ob);
    for (j = 0; j < tb.length; j++) { rankMap[tb[j].id] = j + 1; }
    for (j = 0; j < ob.length; j++) { rankMap[ob[j].id] = j + 1; }
    var ai = aiSeasonCandidates(rankMap), all = mine.slice();
    for (j = 0; j < ai.length; j++) {
      var c = ai[j];
      /* 진행도에 맞춰 환산 — 0R 이면 0, 시즌 말이면 예상치 그대로 */
      var g2 = Math.round((c.g || 0) * prog), a2 = Math.round((c.a || 0) * prog);
      all.push({ name: c.name, pos: c.pos, team: c.team, teamShort: c.teamShort, g: g2, a: a2, rt: c.rt, mine: false, prog: prog });
    }
    function ranked(key, tie) {
      return all.slice().sort(function (x, y) {
        if (y[key] !== x[key]) { return y[key] - x[key]; }
        if (y[tie] !== x[tie]) { return y[tie] - x[tie]; }
        return (y.rt || 0) - (x.rt || 0);
      });
    }
    var sc = ranked('g', 'a'), as = ranked('a', 'g'), i2;
    var myScorerRank = 0, myAssistRank = 0;
    for (i2 = 0; i2 < sc.length; i2++) { if (sc[i2].mine) { myScorerRank = i2 + 1; break; } }
    for (i2 = 0; i2 < as.length; i2++) { if (as[i2].mine) { myAssistRank = i2 + 1; break; } }
    var xi = 0;
    for (i2 = 0; i2 < sc.length && i2 < 11; i2++) { if (sc[i2].mine) { xi++; } }
    return {
      progress: prog, scorers: sc.slice(0, 8), assists: as.slice(0, 6),
      myScorerRank: myScorerRank, myAssistRank: myAssistRank, best11Mine: xi,
      myScorer: mine.slice().sort(function (a, b) { return b.g - a.g; })[0] || null
    };
  }
  function raceBadgeHTML() {
    var r = seasonRace(), out = '';
    if (!r.progress) { return ''; }
    if (r.myScorerRank && r.myScorerRank <= 3) {
      out += '<span class="chip gold">⚽ 득점 ' + r.myScorerRank + '위 ' + esc(shortName(r.myScorer.name)) + '</span>';
    }
    if (r.myAssistRank && r.myAssistRank <= 3) { out += '<span class="chip sky">🅰 도움 ' + r.myAssistRank + '위</span>'; }
    return out;
  }
  function raceCardHTML() {
    var r = seasonRace(), i, scR = '', asR = '', c;
    if (!r.progress) {
      return '<div class="card"><div class="card-head"><b>득점왕 · 도움왕 레이스</b><span class="meta">시즌 레이스</span></div>' +
        '<div class="tiny muted">리그 1라운드부터 순위가 집계됩니다.</div></div>';
    }
    for (i = 0; i < r.scorers.length; i++) {
      c = r.scorers[i];
      scR += '<div class="race-row' + (c.mine ? ' me' : '') + '"><span class="rc-r">' + (i + 1) + '</span>' +
        '<b>' + esc(shortName(c.name)) + '</b><em>' + esc(c.teamShort) + '</em>' +
        '<span class="rc-v">' + c.g + '골</span></div>';
    }
    for (i = 0; i < Math.min(4, r.assists.length); i++) {
      c = r.assists[i];
      asR += '<div class="race-row' + (c.mine ? ' me' : '') + '"><span class="rc-r">' + (i + 1) + '</span>' +
        '<b>' + esc(shortName(c.name)) + '</b><em>' + esc(c.teamShort) + '</em>' +
        '<span class="rc-v">' + c.a + '도움</span></div>';
    }
    return '<div class="card"><div class="card-head"><b>득점왕 · 도움왕 레이스</b><span class="meta">시즌 레이스 · ' + Math.round(r.progress * 100) + '%</span></div>' +
      '<div class="race-cols"><div class="race-col"><div class="rc-h">⚽ 득점</div>' + scR + '</div>' +
      '<div class="race-col"><div class="rc-h">🅰 도움</div>' + asR + '</div></div>' +
      '<div class="tiny muted" style="margin-top:4px">내 선수 최고 순위 — 득점 ' + (r.myScorerRank || '—') + '위 · 도움 ' + (r.myAssistRank || '—') + '위 · 베스트11 경쟁 ' + r.best11Mine + '명. 시즌 시상식에서 수상하면 보너스와 패시브를 받습니다.</div></div>';
  }

  /* ── 정원 18/18 초과 동선 — 거절 토스트 대신 바로 방출/교체 화면 ──
     v105 (B3·B7) — 사탕 리포트:
       B3 "18/18 정원 초과 방출 시트에 영입할 선수 정보(이름·OVR·가격)가 안 나옴"
       B7 "844×390 에서 시트 하단 [나중에] 버튼이 잘림"
     → 시트 상단에 **영입/승격 대상 카드**(이름·포지션·OVR·가격·잔액 변화)를 두고,
       하단 바는 .sf-foot 로 분리해 sticky 로 바닥에 고정한다(목록만 스크롤). */
  function squadFullTarget(pending) {
    if (!pending || !pending.id) { return null; }
    if (pending.kind === 'youth') {
      var y = null;
      try { y = youthById(pending.id); } catch (e) { y = null; }
      if (!y) { return null; }
      return { kind: 'youth', name: y.name, pos: y.pos, ovr: DS.ratingOf(y), age: y.age,
        price: 0, feeNote: '유소년 승격 · 이적료 없음' };
    }
    var t = null;
    try { t = ensureMarket(); } catch (e) { t = null; }
    var L = null, i;
    if (t && t.listings) {
      for (i = 0; i < t.listings.length; i++) { if (t.listings[i].id === pending.id) { L = t.listings[i]; } }
    }
    var p = L ? listingPlayer(L) : byId(pending.id);
    if (!p) { return null; }
    var fee = L ? marketFee(L.fee) : Math.round(DS.marketValue(p));
    return { kind: 'sign', name: p.name, pos: p.pos, ovr: DS.ratingOf(p), age: p.age,
      price: fee, feeNote: L && L.special ? '특급 매물 · 이적료' : '이적료' };
  }
  function squadFullTargetHTML(pending) {
    var t = squadFullTarget(pending);
    if (!t) { return ''; }
    var money = Math.max(0, Math.round(S.money || 0));
    var after = money - (t.price || 0);
    var short = after < 0;
    return '<div class="sf-target">' +
      '<div class="sf-t-top"><span class="sf-t-tag">' + (t.kind === 'youth' ? '🎓 1군 승격 대상' : '🛒 영입 대상') + '</span>' +
      '<b class="sf-t-name">' + esc(t.name) + '</b><span class="sf-t-meta">' + t.pos + ' · OVR <b>' + t.ovr + '</b> · ' + t.age + '세</span></div>' +
      '<div class="sf-t-money"><span>' + t.feeNote + '</span><b>' + (t.price ? fmt(t.price) : '0원') + '</b>' +
      '<i>→</i><span>보유</span><b>' + fmt(money) + '</b><i>→</i><span>잔액</span>' +
      '<b class="' + (short ? 'bad' : 'ok') + '">' + fmt(after) + '</b></div>' +
      (short ? '<div class="sf-t-warn">잔액이 ' + fmt(-after) + ' 모자랍니다. 아래에서 방출하면 이어서 진행할 수 있습니다.</div>' : '') +
      '</div>';
  }
  function openSquadFullSheet(pending) {
    var list = S.squad.slice().sort(function (a, b) { return DS.ratingOf(a) - DS.ratingOf(b); }), i, rows = '', p;
    var pendStr = pending ? (pending.kind + ':' + pending.id) : '';
    for (i = 0; i < Math.min(6, list.length); i++) {
      p = list[i];
      rows += '<div class="sf-row r-' + squadRoleOf(p) + '"><span class="ph"><img src="' + DS.Art.headSrc(p) + '" alt=""></span>' +
        '<span class="nm">' + tierDot(p) + ' ' + esc(shortName(p.name)) + '<em>' + p.pos + ' · OVR ' + DS.ratingOf(p) + '</em></span>' +
        roleBadge(p) +
        '<span class="val">' + fmt(Math.round(DS.marketValue(p) * 0.92 / 50) * 50) + '</span>' +
        '<button class="btn sm red" data-act="releasefor" data-id="' + p.id + '" data-pending="' + esc(pendStr) + '">방출</button></div>';
    }
    setSheet('선수단 정원 18/18',
      squadFullTargetHTML(pending) +
      '<div class="tiny sf-note">1군 정원(선발 11 + 벤치 7 = 18명)이 가득 찼습니다. 아래에서 방출할 선수를 고르면 ' +
      (pending ? (pending.kind === 'sign' ? '영입' : '승격') + '까지 한 번에 처리합니다.' : '다시 영입/승격할 수 있습니다.') + '</div>' +
      '<div class="tiny muted sf-note2">가장 약한 선수부터 보여 줍니다 · 방출 시 이적료의 92% 회수</div>' +
      '<div class="sf-list">' + rows + '</div>' +
      '<div class="sf-foot"><span class="tiny muted">선수단 <b>' + S.squad.length + '/18</b></span>' +
      '<button class="btn primary sm" data-act="closemodal">나중에</button></div>', 'sf-sheet');
  }
  function releaseFor(id, pending) {
    var p = byId(id);
    if (!p) { return; }
    if (S.squad.length <= 12) { toast('선수단이 너무 적습니다 (최소 12명 유지).'); return; }
    var fee = Math.round(DS.marketValue(p) * 0.92 / 50) * 50;
    S.money += fee;
    if (S.transfer) { S.transfer.sold = (S.transfer.sold || 0) + 1; }
    removeFromSquad(p);
    hofAdd(p, 'S' + S.season + ' 방출', 'transfer');
    S.log.push('방출 ' + p.name + ' ' + fmt(fee));
    save();
    closeModal();
    toast(p.name + ' 방출 · ' + fmt(fee) + ' 회수');
    if (pending && pending.kind === 'sign') { negoStart('player', pending.id); }
    else if (pending && pending.kind === 'youth') { doYouthPromote(pending.id); }
    else { renderAll(); }
  }

  /* ── v105 (B6) — 마이팀에서 성인 선수 방출 ──
     사탕 리포트: "18명 중 벤치 7명이 45경기 0분 … 스쿼드 화면에 성인 방출 버튼 없음".
     마이팀 [선수 방출] → 스쿼드 목록 시트 → 선수별 [방출] → **확인 모달** 2단계로 둔다.
     실수로 명단이 비지 않게 확인 없이는 빠지지 않고, 금액·자리·유소년 여부를 보여 준다. */
  function releaseFeeOf(p) { return Math.round(DS.marketValue(p) * 0.92 / 50) * 50; }
  function openReleaseList() {
    var list = S.squad.slice().sort(function (a, b) { return DS.ratingOf(a) - DS.ratingOf(b); }), i, rows = '', p;
    for (i = 0; i < list.length; i++) {
      p = list[i];
      rows += '<div class="sf-row r-' + squadRoleOf(p) + '"><span class="ph"><img src="' + DS.Art.headSrc(p) + '" alt=""></span>' +
        '<span class="nm">' + tierDot(p) + ' ' + esc(shortName(p.name)) + '<em>' + p.pos + ' · OVR ' + DS.ratingOf(p) + ' · ' + p.age + '세</em></span>' +
        roleBadge(p) +
        '<span class="val">' + fmt(releaseFeeOf(p)) + '</span>' +
        '<button class="btn sm red" data-act="releaseask" data-id="' + p.id + '">방출</button></div>';
    }
    setSheet('선수 방출 · 1군 ' + S.squad.length + '/18',
      '<div class="tiny">방출할 선수를 고르면 <b>확인 모달</b>이 뜨고, 확인해야 명단에서 빠집니다.' +
      ' 방출하면 이적료의 92%를 돌려받고 명예의 전당에 기록됩니다 (최소 12명 유지).</div>' +
      '<div class="tiny muted" style="margin:3px 0">가장 약한 선수부터 보여 줍니다</div>' +
      '<div class="sf-list">' + rows + '</div>' +
      '<div class="sf-foot"><span class="tiny muted">선수단 <b>' + S.squad.length + '/18</b></span>' +
      '<button class="btn primary sm" data-act="closemodal">닫기</button></div>', 'sf-sheet');
  }
  function openReleaseAsk(id) {
    var p = byId(id);
    if (!p) { return; }
    if (S.squad.indexOf(p) < 0) { toast('1군 명단에 없는 선수입니다.'); return; }
    var fee = releaseFeeOf(p);
    var isYouth = DS.isYouthOrigin(p) || !!p.youth;
    var starter = S.lineup.indexOf(p.id) >= 0;
    setSheet('방출 확인 · ' + p.pos,
      '<div class="rel-ask">' +
      '<div class="rel-p"><span class="ph"><img src="' + DS.Art.headSrc(p) + '" alt=""></span>' +
      '<div><b>' + tierDot(p) + ' ' + esc(p.name) + '</b>' +
      '<em>' + p.pos + ' · OVR ' + DS.ratingOf(p) + ' · ' + p.age + '세 · ' + DS.RARITY[p.rarity].name +
      (isYouth ? ' · 유소년 출신' : '') + '</em>' +
      (starter ? '<span class="rel-sl">선발 11인</span>' : '') + '</div></div>' +
      '<div class="rel-money">회수 <b>' + fmt(fee) + '</b><span> → 잔액 <b>' + fmt(Math.max(0, Math.round(S.money || 0)) + fee) + '</b></span></div>' +
      '<div class="tiny rel-warn">' + (starter ? '지금 선발 명단에 있는 선수입니다. 방출하면 그 자리는 가장 알맞은 벤치 선수로 자동 교체됩니다.<br>' : '') +
      '방출은 되돌릴 수 없고, 명예의 전당에 기록됩니다. (선수단 최소 12명)</div>' +
      '<div class="row" style="gap:6px;margin-top:8px"><button class="btn ghost grow" data-act="releaselist">취소</button>' +
      '<button class="btn red grow" data-act="releaseok" data-id="' + p.id + '"' + (S.squad.length <= 12 ? ' disabled aria-disabled="true"' : '') + '>방출 확정 · ' + fmt(fee) + '</button></div>' +
      (S.squad.length <= 12 ? '<div class="tiny rel-warn">선수단이 12명 이하라 더 방출할 수 없습니다.</div>' : '') +
      '</div>');
  }

  /* ── 유소년 MVP → 1군 승격식 ── */
  function youthCeremonyReady() {
    var w = ensureV44();
    if (!w.ceremony || w.ceremony.season !== S.season) {
      var mvp = reserveMVPCand();
      w.ceremony = mvp ? { season: S.season, mvpId: mvp.id, name: mvp.name, g: mvp.g, a: mvp.a, avg: mvp.avg, done: false } : null;
    }
    return w.ceremony;
  }
  function openYouthCeremony() {
    var c = youthCeremonyReady();
    if (!c) { toast('이번 시즌 U-18 에서 활약한 유망주가 없습니다.'); return; }
    var p = youthById(c.mvpId);
    var body = '<div class="cer-hero">' +
      '<div class="cer-badge">U-18 MVP</div>' +
      (p ? '<div class="cer-art"><img src="' + DS.Art.portraitSrc(p) + '" alt=""></div>' : '') +
      '<div class="cer-nm">' + esc(c.name) + '</div>' +
      '<div class="cer-line">' + c.g + '골 ' + c.a + '도움 · 평균 평점 ' + c.avg + '</div></div>' +
      '<div class="tiny muted" style="margin:6px 0 2px">아카데미에서 가장 빛난 선수를 1군으로 올립니다. 승격하면 유소년 배율과 함께 1군 로테이션에 합류합니다.</div>' +
      (p ? '' : '<div class="tiny coral" style="margin-bottom:4px">이미 1군으로 올라갔거나 팀을 떠난 선수입니다.</div>') +
      '<div class="row between" style="margin-top:7px"><span class="tiny muted">선수단 ' + S.squad.length + '/18</span>' +
      '<div class="row" style="gap:4px">' +
      (p ? '<button class="btn sm ghost" data-act="cerclose" data-id="' + c.mvpId + '">다음 시즌에</button>' +
        '<button class="btn sm primary" data-act="cerpromote" data-id="' + c.mvpId + '" ' + (squadFull() ? '' : '') + '>1군 승격식</button>' : '') +
      '</div></div>';
    setSheet('유소년 MVP · 1군 승격식', body, 'cer-sheet');
  }
  function doCeremonyPromote(id) {
    var c = ensureV44().ceremony;
    var p = youthById(id);
    if (!p) { closeModal(); toast('이미 1군으로 올라갔거나 팀을 떠난 선수입니다.'); return; }
    if (squadFull()) { openSquadFullSheet({ kind: 'youth', id: p.id }); return; }
    doYouthPromote(p.id);
    c = ensureV44().ceremony;
    if (c) { c.done = true; }
    teamForm(2, '아카데미 MVP 승격');
    S.fans += 40;
    closeModal();
    toast('🏆 ' + p.name + ' 1군 승격식 — 아카데미 MVP가 1군 유니폼을 입습니다 (팬 +40 · 전원 폼 +2)');
    renderAll();
  }


  /* ── 명성 ─────────────────────────────────────── */
  function repNow() { return (S && S.v42) ? (S.v42.rep || 0) : 0; }
  function repTier() { return DS.repTierOf(repNow()); }
  function repAdd(n, why) {
    var v = ensureV42();
    if (!v || !n) { return; }
    var before = DS.repTierOf(v.rep);
    v.rep = Math.max(0, v.rep + n);
    var after = DS.repTierOf(v.rep);
    if (after.lv > before.lv) {
      S.log.push('S' + S.season + ' 구단 명성 ' + after.name + ' 달성 (명성 ' + v.rep + ')');
      toast('구단 명성 상승 — ' + after.name + '!');
    }
    void why;
  }

  function mpNow() { var v = ensureV42(); return v ? (v.mp || 0) : 0; }

  /* ═══════════════ v107 — 감독 트리·시너지·비서·스킨·프레스티지·월드컵·광장 ═══════════════ */
  function v107() { return DS.V107 ? DS.V107.ensure(S) : null; }
  function secSubV(k) {
    var v = v107();
    if (!v) { return 0; }
    var id = (S.secretary && S.secretary.id) || '';
    return DS.V107.secSub(id, k);
  }
  /* 지금 모시는 비서의 메인 버프가 '현재 포메이션'에서 살아 있는지 */
  function secMainNow() {
    var id = (S.secretary && S.secretary.id) || '';
    return DS.V107.secActive(id, S.formation);
  }
  function synNow() {
    if (!DS.V107) { return []; }
    return DS.V107.syn(mgr().tacticStyle, S.tactics, starters());
  }
  function prestigeNow() {
    var v = v107();
    return DS.V107.prestigeFx(v ? v.prestige : 0);
  }
  /* MP 적립은 시즌 상한을 거친다 — 스킬을 한 시즌에 몰아 찍지 못하게 하는 장치 */
  function addMp(n, why) {
    var v = ensureV42(), got = DS.V107 ? DS.V107.mpEarn(S, n, why) : n;
    if (v && got > 0) { v.mp += got; }
    if (got < n && why) { toast('이번 시즌 MP 상한(' + DS.V107.mpCap(S.season) + ')에 닿아 ' + got + '만 적립됩니다.'); }
    return got;
  }
  /* v43 — 감독 포인트(MP) 교환소.
     스킬트리 16노드를 다 찍으면 MP가 쌓이기만 했고(4시즌째 90~100 MP 잔류),
     정작 전술 조각·각성 코어는 0에 묶였다. 남는 MP를 재료로 바꾸는 창구를 만든다. */
  var MP_EX = [
    { k: 'book', name: '훈련 교본 3', cost: 10, fx: { book: 3 } },
    { k: 'shard', name: '전술 조각 1', cost: 12, fx: { shard: 1 } },
    { k: 'core', name: '각성 코어 1', cost: 20, fx: { core: 1 } },
    /* v114 — 호진님 지시: "스킬 19/19 완성 후 남는 MP를 골드 또는 특훈 포인트로 전환"
       15시즌 실측에서 스킬을 다 찍은 뒤 MP 204 가 쓰이지 않고 쌓이기만 했다.
       1 MP = 300 금화 (10 MP → 3,000). 스킬 19/19 전에도 보이지만, 교환 강조는 완성 뒤에 한다. */
    { k: 'gold', name: '금화 3,000', cost: 10, fx: {}, money: 3000 }
  ];
  function mpExchange(k) {
    var v = ensureV42(), row = null, i;
    for (i = 0; i < MP_EX.length; i++) { if (MP_EX[i].k === k) { row = MP_EX[i]; } }
    if (!row) { return; }
    if (v.mp < row.cost) { toast('MP가 부족합니다. (필요 ' + row.cost + ')'); return; }
    v.mp -= row.cost;
    if (row.money) {
      S.money = moneyAdd(row.money);
      S.log.push('S' + S.season + ' MP ' + row.cost + ' → 금화 ' + row.money);
    }
    if (row.fx && Object.keys(row.fx).length) { addItems(row.fx, 'MP 교환 · ' + row.name); }
    save();
    renderClub();
    renderHome();
    toast('MP ' + row.cost + ' → ' + row.name);
  }
  function mpExchangeHTML() {    var i, rows = '';
    for (i = 0; i < MP_EX.length; i++) {
      var r = MP_EX[i], can = mpNow() >= r.cost;
      rows += '<button class="btn sm wide' + (can ? ' primary' : ' ghost') + '" style="margin-top:4px" data-act="mpex" data-k="' + r.k + '"' +
        (can ? '' : ' disabled') + '>' + r.name + ' · MP ' + r.cost + '</button>';
    }
    return rows;
  }
  /* 스킬트리 시트용 — 19노드를 다 찍은 뒤 '남은 MP' 처분 창구를 한 칸 위로 올린다 */
  function mpSurplusHTML() {
    var owned = skillOwnedCount(), total = 19;
    if (owned < total) { return ''; }
    return '<div class="card" style="margin-top:8px"><div class="card-head"><b>남은 MP 전환</b>' +
      '<span class="meta">스킬 ' + owned + '/' + total + ' 완성</span></div>' +
      '<div class="tiny muted" style="margin-bottom:4px">모든 노드를 찍었습니다. 남는 MP는 재료나 금화로 바꾸세요 (1 MP ≈ 300 금화).</div>' +
      mpExchangeHTML() + '</div>';
  }
  function addItems(obj, why) {
    var v = ensureV42(), k;
    if (!v || !obj) { return; }
    for (k in obj) {
      if (obj.hasOwnProperty(k) && typeof v.items[k] === 'number') { v.items[k] += obj[k]; }
    }
    if (why && v.log) {
      v.log.unshift('S' + S.season + ' ' + why);
      if (v.log.length > 20) { v.log.pop(); }
    }
  }
  function itemLine() {
    var v = ensureV42();
    return '<span class="chip">' + V42_ITEM_ICON.book + ' ' + v.items.book + '</span>' +
      '<span class="chip">' + V42_ITEM_ICON.shard + ' ' + v.items.shard + '</span>' +
      '<span class="chip">' + V42_ITEM_ICON.core + ' ' + v.items.core + '</span>';
  }

  /* ── v53 — 클럽하우스 '시설 키우기' 제거 ───────────────────
     시설 건설·증축(Lv.1~10)·명성 해금 UI 와 지출 흐름을 모두 걷어냈다. 예전 시설이 주던 효과는
     구단에 '기본값'으로 깔아 두어, 시설을 올리던 감독과 새 감독이 같은 조건에서 경기한다.
     - training Lv.4 : 특훈 효과 +32% · 숙련도/각성 비용 완화(기존 Lv.4 수준)
     - medical  Lv.2 : 경기 후 체력 회복 +4 (v87 — 경기 소모 -12~16과 함께 순 -8~-12가 되게 낮췄다)
     - shop Lv.4 · fanclub Lv.4 : 경기 부수입 +280 · 승리 팬 +48%
     - academy  Lv.4 : 코치 슬롯은 이제 명성 티어가 연다(아래 coachSlotsNow)
     옛 세이브의 S.facilities 값은 지우지 않고 읽지도 않는다(되돌릴 수 있게 보존). */
  var FAC_BASE = { training: 4, medical: 2, shop: 4, fanclub: 4, cafe: 3, academy: 4 };
  function facLv(key) { return FAC_BASE[key] || 0; }

  /* ── 감독 스킬 집계 ─────────────────────────── */
  function skillOwned(k) { return !!(S.v42 && S.v42.skills && S.v42.skills[k]); }
  function skillOwnedCount() { return Object.keys((S.v42 && S.v42.skills) || {}).length; }  function skillFx() {
    var out = {
      acc: 0, shotProb: 0, setpiece: 0, boxXg: 0, def: 0, press: 0, oppXg: 0, oppAcc: 0,
      youthExp: 0, youthPot: 0, trainCost: 0, youthAge: 0, startCond: 0, cardCost: 0, recover: 0, momStart: 0
    };
    var b, i, n, f, k;
    /* v107 — 현재 감독 성향의 전용 계열까지 포함해 집계한다 */
    var tree = DS.V107 ? DS.V107.tree(mgr().tacticStyle) : DS.MGR_SKILLS;
    for (b = 0; b < tree.length; b++) {
      for (i = 0; i < tree[b].nodes.length; i++) {
        n = tree[b].nodes[i];
        if (!skillOwned(n.k)) { continue; }
        f = n.fx;
        for (k in f) {
          if (f.hasOwnProperty(k) && typeof out[k] === 'number') { out[k] += f[k]; }
        }
      }
    }
    return out;
  }
  function skillCanBuy(n) {
    if (!n || skillOwned(n.k)) { return false; }
    if (n.req && !skillOwned(n.req)) { return false; }
    /* v107 — 시즌 게이트: 계열 단수에 따라 열린다(한 시즌 몰아 찍기 방지) */
    if (DS.V107) {
      var r = DS.mgrNodeOf(n.k);
      var gate = DS.V107.nodeGate(n, S.season, !!(r && r.branch && r.branch.indexOf('sb_') === 0));
      if (!gate.ok) { return false; }
    }
    return mpNow() >= n.cost;
  }
  function buySkill(k) {
    var r = DS.mgrNodeOf(k);
    if (!r) {
      /* v107 — 성향 전용 계열 노드는 DS.MGR_SKILLS 에 없다 → 트리에서 찾는다 */
      var brs = DS.V107 ? DS.V107.tree(mgr().tacticStyle) : [], i, j;
      for (i = 0; i < brs.length && !r; i++) {
        for (j = 0; j < brs[i].nodes.length; j++) {
          if (brs[i].nodes[j].k === k) { r = { branch: brs[i].key, node: brs[i].nodes[j], style: !!brs[i].style }; break; }
        }
      }
      if (!r) { return; }
    }
    var n = r.node;
    if (skillOwned(k)) { toast('이미 습득한 스킬입니다.'); return; }
    if (n.req && !skillOwned(n.req)) { toast('선행 스킬을 먼저 찍어야 합니다.'); return; }
    if (DS.V107) {
      var gate = DS.V107.nodeGate(n, S.season, String(r.branch).indexOf('sb_') === 0);
      if (!gate.ok) { toast('이 스킬은 ' + gate.why + '에 열립니다.'); return; }
    }
    if (mpNow() < n.cost) { toast('감독 포인트가 부족합니다. (필요 ' + n.cost + ' MP)'); return; }
    S.v42.mp -= n.cost;
    S.v42.skills[k] = 1;
    save();
    skillTreeHTML();
    toast('[감독 스킬] ' + n.name + ' 습득 · ' + n.desc);
  }

  /* ── 포메이션 숙련도 ────────────────────────── */
  function formXpOf(f) { return (S.v42 && S.v42.formExp && S.v42.formExp[f]) || 0; }
  function formLvOf(f) { return DS.formLvOf(formXpOf(f)); }
  function formXpAdd(f, n) {
    var v = ensureV42();
    if (!v || !f || !n) { return; }
    v.formExp[f] = Math.max(0, (v.formExp[f] || 0) + n);
  }

  /* ═══════════════ 클럽 서브탭 ═══════════════ */
  /* v53 — 클럽하우스 탭 제거로 서브탭은 3개. 알짜 내용은 구단(전술 연구소·스폰서)·유소년(1:1 멘토링)으로 옮겼다. */
  function clubSubHTML() {
    var subs = [
      { k: 'team', n: '구단', ico: '🏟' },
      { k: 'youth', n: '유소년', ico: '🌱' },
      { k: 'record', n: '유산 · 기록', ico: '🏆' }
    ];
    var i, btns = '';
    for (i = 0; i < subs.length; i++) {
      btns += '<button class="' + (clubSub === subs[i].k ? 'on' : '') + '" data-act="clubsub" data-k="' + subs[i].k + '">' +
        subs[i].ico + ' ' + subs[i].n + '</button>';
    }
    var t = repTier();
    return '<div class="club-sub">' + btns + '</div>' +
      '<div class="club-sum">' +
      '<span class="chip" style="background:' + t.color + '26;color:' + t.color + '">명성 ' + t.name + ' · ' + repNow() + '</span>' +
      '<span class="chip gold">MP ' + mpNow() + '</span>' +
      '<span class="chip">' + V42_ITEM_ICON.book + ' ' + V42_ITEM_ICON.shard + ' ' + V42_ITEM_ICON.core + ' ' +
      (S.v42.items.book + S.v42.items.shard + S.v42.items.core) + '</span>' +
      '</div>';
  }

  /* 명성 카드 — 티어 진행 · 다음 티어까지 · 해금 안내 */
  function repHTML() {
    var t = repTier(), nx = DS.repNext(repNow()), i, tiers = '', pct;
    for (i = 0; i < DS.REP_TIERS.length; i++) {
      var tt = DS.REP_TIERS[i], on = t.lv >= tt.lv;
      tiers += '<span class="rep-tier' + (on ? ' on' : '') + '" style="--rc:' + tt.color + '">' + tt.name + '</span>';
    }
    if (nx) { pct = Math.round((repNow() - t.need) / Math.max(1, nx.need - t.need) * 100); }
    else { pct = 100; }
    var unlock = '';
    /* v53 — 시설 해금을 걷어냈으므로 명성이 실제로 여는 것만 적는다 */
    if (t.lv >= 2) { unlock += '<span class="chip lime">관중 수익형 스폰서</span>'; }
    if (t.lv >= 3) { unlock += '<span class="chip gold">이적시장 특급 매물</span><span class="chip lime">전담 코치 2명</span>'; }
    if (t.lv >= 4) { unlock += '<span class="chip lime">전담 코치 3명</span><span class="chip gold">매치데이 수익 최대</span>'; }
    if (!unlock) { unlock = '<span class="chip">아직 해금된 특권이 없습니다</span>'; }
    return '<div class="card dark">' +
      '<div class="card-head"><span class="dot"></span><b style="color:#eaf6dd">구단 명성</b><span class="meta">명성 · 등급</span></div>' +
      '<div class="row between" style="align-items:flex-end"><div><div class="rep-lv" style="color:' + t.color + '">' + t.name + '</div>' +
      '<div class="tiny" style="color:rgba(233,244,221,.62)">' + t.desc + '</div></div>' +
      '<div class="rep-pts"><b>' + repNow() + '</b><span>명성</span></div></div>' +
      '<div class="bar" style="margin:7px 0 4px"><i style="width:' + clamp(pct, 0, 100) + '%"></i></div>' +
      '<div class="tiny" style="color:rgba(233,244,221,.55)">' +
      (nx ? ('다음 ' + nx.name + '까지 ' + Math.max(0, nx.need - repNow()) + '점') : '최고 티어 — 세계 챔피언') + '</div>' +
      '<div class="rep-tiers">' + tiers + '</div>' +
      '<div class="row" style="flex-wrap:wrap;gap:4px;margin-top:6px">' + unlock + '</div></div>';
  }


  /* ═══════════════ ② 각성 · 패시브 ═══════════════ */
  function learnedPass(k) {
    if (DS.PASS_STARTER.indexOf(k) >= 0) { return true; }
    return !!(S.v42 && S.v42.research && S.v42.research['pass_' + k]);
  }
  /* v106 — 이 선수가 그 패시브를 쓸 수 있는가: 팀 공용 해금(기본·구버전) 또는 이 선수에게 전수된 것 */
  function passKnownBy(p, k) {
    if (learnedPass(k)) { return true; }
    if (!p) { return false; }
    if (passOwnedOf(p).indexOf(k) >= 0) { return true; }
    return !!(p.pass && ((p.pass[0] && p.pass[0].k === k) || (p.pass[1] && p.pass[1].k === k)));
  }
  function passSlotOf(p, slot) {
    ensureV42Player(p);
    return p.pass[slot] || null;
  }
  function passLvOf(p, k) {
    ensureV42Player(p);
    var i;
    for (i = 0; i < 2; i++) {
      if (p.pass[i] && p.pass[i].k === k) { return p.pass[i].lv; }
    }
    return 0;
  }
  function awakenInfo(p) {
    ensureV42Player(p);
    var a = p.awaken || 0;
    var raw = DS.rawRating(p), cap = DS.potOf(p);
    var atCap = raw >= cap;
    var needApps = 12 * (a + 1);
    var award = (p.awardList && p.awardList.length > 0) ? p.awardList[0] : null;
    var core = Math.max(1, 2 + a - (S.v42.research.awaken ? 1 : 0));
    var money = 1500 + a * 1500;
    /* v42 — 훈련 시설이 각성 요구치·비용을 완화한다(연구소 [각성 프로토콜]과 중첩) */
    var trLv = facLv('training');
    if (trLv >= 8) { core = Math.max(1, core - 1); }
    money = Math.round(money * (1 - Math.min(0.30, trLv * 0.02)));
    var why = [], ok = true;
    if (a >= 5) { ok = false; why.push('최대 5단계까지 돌파했습니다'); }
    if (!atCap && !award) { ok = false; why.push('잠재 상한(OVR ' + cap + ') 도달 필요'); }
    if (!award && (p.apps || 0) < needApps) { ok = false; why.push('누적 출전 ' + needApps + '경기 필요 (' + (p.apps || 0) + ')'); }
    if (S.v42.items.core < core) { ok = false; why.push('각성 코어 ' + core + '개 필요'); }
    if (S.money < money) { ok = false; why.push('금화 ' + fmt(money) + ' 필요'); }
    return {
      a: a, ok: ok, why: why.join(' · '), atCap: atCap, award: award,
      core: core, money: money, needApps: needApps,
      nextPot: Math.min(99, cap + 1)
    };
  }
  function doAwaken(id) {
    var p = byId(id) || youthById(id);
    if (!p) { return; }
    var info = awakenInfo(p);
    if (!info.ok) { toast('한계 돌파 불가 — ' + info.why); return; }
    S.money -= info.money;
    S.v42.items.core -= info.core;
    p.awaken = (p.awaken || 0) + 1;
    p.dev = Math.round(((p.dev || 0) + 0.01) * 100) / 100;
    S.log.push('S' + S.season + ' ' + p.name + ' 한계 돌파 +' + p.awaken + ' (잠재 ' + DS.potOf(p) + ')');
    save();
    playerModal(p);
    toast('한계 돌파 +' + p.awaken + ' · ' + p.name + ' 잠재 상한 ' + DS.potOf(p) + ' · 패시브 강화 상한 Lv.' + DS.PASS_LV_CAP(p.awaken));
  }

  /* v61 — 패시브 24종: 포지션 적합을 먼저 보여 주고, 전체/GK/공격/미드/수비 필터로 좁힌다 */
  var passFilter = 'all';
  function passFilterCount(grp, pos) {
    var i, ps, n = 0;
    for (i = 0; i < DS.PASSIVES.length; i++) {
      ps = DS.PASSIVES[i];
      if (ps.gk && pos !== 'GK') { continue; }        /* GK 전용은 GK 선수에게만 센다 */
      if (grp === 'gk') { if (ps.gk) { n += 1; } continue; }
      if (DS.passInGroup(ps, grp)) { n += 1; }
    }
    return n;
  }
  function passModalBody(p, slot) {
    var i, ps, rows = [], used = {}, isGKp = p.pos === 'GK';
    used[passSlotOf(p, 1 - slot) ? p.pass[1 - slot].k : ''] = 1;
    for (i = 0; i < DS.PASSIVES.length; i++) {
      ps = DS.PASSIVES[i];
      /* rank: 0 = 포지션 명시 적합 · 1 = 공용(누구나) · 2 = GK 전용(GK 아닌 선수) · 3 = 부적합 */
      var fit = !!ps.want && ps.want.indexOf(p.pos) >= 0;
      var gkOnly = !!ps.gk, gkBlocked = gkOnly && !isGKp;
      var rank = fit ? 0 : (!ps.want ? 1 : 3);
      if (gkBlocked) { rank = 2; }
      var learned = passKnownBy(p, ps.k), dup = !!used[ps.k];
      rows.push({
        ps: ps, fit: fit, gkOnly: gkOnly, gkBlocked: gkBlocked, learned: learned, dup: dup,
        key: rank * 1000 + (learned ? 0 : 100) + i
      });
    }
    rows.sort(function (a, b) { return a.key - b.key; });
    var list = '', shown = 0;
    for (i = 0; i < rows.length; i++) {
      var r = rows[i];
      ps = r.ps;
      if (!r.gkBlocked && !DS.passInGroup(ps, passFilter)) { continue; }
      if (r.gkBlocked && passFilter !== 'all' && passFilter !== 'gk') { continue; }
      shown += 1;
      var dis = !r.learned || r.dup || r.gkBlocked;
      list += '<button class="passrow' + (r.learned && !r.gkBlocked ? '' : ' locked') + '" data-act="passset" data-id="' + p.id + '" data-slot="' + slot + '" data-k="' + ps.k + '"' +
        (dis ? ' disabled aria-disabled="true"' : '') + '>' +
        '<span class="pr-ico" style="background:' + ps.color + '22;color:' + ps.color + '">' + ps.icon + '</span>' +
        '<span class="pr-txt"><b>' + ps.name +
        (r.fit ? ' <i class="pr-fit">적합</i>' : '') +
        (r.gkOnly ? ' <i class="pr-fit gk">GK 전용</i>' : '') + '</b><span>' + ps.desc + '</span></span>' +
        '<span class="pr-state">' + (r.gkBlocked ? 'GK 선수만' : (r.dup ? '다른 슬롯' : (r.learned ? '장착' : '🔒 미전수'))) + '</span></button>';
    }
    if (!shown) { list = '<div class="tiny muted" style="padding:8px 2px">이 필터에 맞는 패시브가 없습니다.</div>'; }
    var chips = '', grps = DS.PASS_GROUPS, g;
    for (i = 0; i < grps.length; i++) {
      g = grps[i];
      var n = passFilterCount(g.k, p.pos);
      if (g.k !== 'all' && g.k !== 'gk' && n === 0) { continue; }
      chips += '<button class="pfchip' + (passFilter === g.k ? ' on' : '') + '" data-act="passfilter" data-k="' + g.k + '" data-id="' + p.id + '" data-slot="' + slot + '">' +
        g.name + ' <b>' + n + '</b></button>';
    }
    return '<div class="pfl">' + chips + '</div>' +
      '<div class="tiny muted" style="margin-bottom:5px">전용 패시브 ' + DS.PASSIVES.length + '종 — 포지션 <b>적합</b>이 위로 정렬됩니다. 한 선수당 2칸, 같은 패시브 중복 장착은 안 됩니다. 경기 엔진(js/match.js)에 그대로 반영됩니다.' +
      (isGKp ? '' : ' <b>GK 전용 6종은 골키퍼만</b> 쓸 수 있습니다.') + '</div>' +
      list +
      '<button class="btn ghost wide" style="margin-top:6px" data-act="passclear" data-id="' + p.id + '" data-slot="' + slot + '">슬롯 비우기</button>';
  }
  function passPickModal(p, slot) {
    /* v61 — 모달을 열 때는 항상 '전체'에서 시작(GK 선수 → 필드 선수로 넘어가는 혼동 방지) */
    passFilter = 'all';
    setSheet('패시브 슬롯 ' + (slot + 1) + ' · ' + esc(p.name), passModalBody(p, slot));
  }

  function passiveHTML(p) {
    ensureV42Player(p);
    var i, slots = '', info = awakenInfo(p);
    for (i = 0; i < 2; i++) {
      var s = p.pass[i];
      var ps = s ? DS.passiveOf(s.k) : null;
      var capLv = DS.PASS_LV_CAP(p.awaken);
      var cost = s ? DS.PASSIVE_COST(s.lv) : null;
      slots += '<div class="pslot' + (ps ? ' on' : '') + '">' +
        '<button class="ps-main" data-act="passslot" data-id="' + p.id + '" data-slot="' + i + '">' +
        '<span class="ps-ico">' + (ps ? ps.icon : '＋') + '</span>' +
        '<span class="ps-txt"><b>' + (ps ? ps.name + ' <i>Lv.' + s.lv + '/' + capLv + '</i>' : '슬롯 ' + (i + 1) + ' — 비어 있음') + '</b>' +
        '<span>' + (ps ? ps.desc : '눌러서 전용 패시브를 장착하세요') + '</span></span></button>' +
        (ps ? '<button class="btn sm ' + (s.lv >= capLv ? 'ghost' : 'primary') + '" data-act="passup" data-id="' + p.id + '" data-slot="' + i + '"' +
          (s.lv >= capLv ? ' disabled' : '') + '>' + (s.lv >= capLv ? '최대' : '강화 ' + cost.book + '📘') + '</button>' : '') +
        '</div>';
    }
    return '<div class="band">AWAKEN<span>한계 돌파 · 전용 패시브 2칸</span></div>' +
      '<div class="aw-box">' +
      '<div class="aw-head"><b>각성 +' + (p.awaken || 0) + ' / 5</b>' +
      '<span class="chip">잠재 상한 ' + DS.potOf(p) + (p.awaken ? ' <i>기본 ' + p.pot + '</i>' : '') + '</span>' +
      '<span class="chip' + (info.ok ? ' lime' : '') + '">패시브 상한 Lv.' + DS.PASS_LV_CAP(p.awaken) + '</span></div>' +
      '<div class="aw-bar"><i style="width:' + ((p.awaken || 0) / 5 * 100) + '%"></i></div>' +
      '<button class="btn ' + (info.ok ? 'primary' : 'ghost') + ' wide" style="margin-top:5px" data-act="awaken" data-id="' + p.id + '"' +
      (info.ok ? '' : ' disabled aria-disabled="true"') + '>' +
      (info.ok ? ('한계 돌파 +1 · 💠' + info.core + ' · ' + fmt(info.money)) : ('조건 — ' + info.why)) + '</button>' +
      '</div>' + slots;
  }

  /* ═══════════════ 세대교체 — 코치 ═══════════════ */
  function coachesNow() { return (S.v42 && S.v42.coaches) ? S.v42.coaches : []; }
  function coachSlotsNow() {
    /* v53 — 시설(아카데미 Lv.6/8)이 코치 슬롯을 열던 구조를 명성 티어로 옮겼다.
       전국구(명성 Lv.3) 2명 · 아시아 명문(Lv.4) 3명. 이미 전직한 코치는 줄지 않게 보존. */
    var byRep = 1 + (repTier().lv >= 3 ? 1 : 0) + (repTier().lv >= 4 ? 1 : 0);
    return Math.max(byRep, coachesNow().length);
  }
  function youthPotBonus() {
    var cs = coachesNow(), i, out = 0;
    for (i = 0; i < cs.length; i++) { out += 2 + Math.min(3, Math.floor((cs[i].ovr || 60) / 12) - 5); }
    out += skillFx().youthPot;
    out += academyPotBonus();          /* v80 — 아카데미 감독 */
    var v = S.v42;
    if (v && v.deal && v.deal.key === 'youth') { out += 2; }
    return Math.max(0, out);
  }
  function coachTrainMult(p) {
    var cs = coachesNow(), i, m = 1, g = DS.coachPosGroup(p.pos);
    for (i = 0; i < cs.length; i++) {
      if (cs[i].group === g) { m *= 1.20; }
      else if (cs[i].pos === p.pos) { m *= 1.10; }
    }
    return m;
  }
  /* v87 — 은퇴 제시 기준: 33세 이상이면 영입·초기 배치 선수 포함 연차(years)와 무관하게 바로 은퇴식 가능.
     30~32세는 종전대로 우리 구단 5시즌 이상 뛴 프랜차이즈 베테랑만(호진님: "33세 넘으면 은퇴제시할수 있게해줘.
     그러면서 코치로 영입이나 처음 배치된 선수는 연차빼줘야지"). */
  function retireCandidates() {
    var out = [], i, p;
    for (i = 0; i < S.squad.length; i++) {
      p = S.squad[i];
      if ((p.age || 0) >= 33 || ((p.years || 0) >= 5 && (p.age || 0) >= 30)) { out.push(p); }
    }
    out.sort(function (a, b) { return (b.age || 0) - (a.age || 0); });
    return out;
  }

  /* ═══════════════════ v80 — 은퇴 전직 3종 · 고별전 ═══════════════════
     호진님 선택: \"4. 1~3번 전부 조합\" (플레잉 코치 · 노련미 각성 · 고별전/전직)
       · 고별전: 은퇴식 전에 스페셜 경기를 한 번 치를 수 있다(이용권·라운드 소모 없음)
         → 팬 +300 · 명성 +20 · 선수 마지막 경기 기록 (v98 ⑨ — 은퇴 금화 지급 삭제)
       · 고별전 없이 바로 은퇴식: 팬 +200 · 명성 +8 (v98 ⑨ — 금화 8,000 삭제)
       · 전직 3종: 🎓 전담 코치(코치 슬롯) · 🔭 수석 스카우터 · 🌱 아카데미 감독 */
  var STAFF_ROLES = {
    coach: {
      key: 'coach', name: '전담 코치', icon: '🎓', color: '#2f6f9e', cap: 0,
      desc: '포지션 훈련 +20% · 유소년 잠재 +2~5', fx: '포지션군 훈련 +20% · 같은 포지션 +10%'
    },
    scout: {
      key: 'scout', name: '수석 스카우터', icon: '🔭', color: '#8a5cd6', cap: 2,
      desc: '이적시장·스카우트 비용 -5% (최대 -20%) · 유망주 발견 잠재 +1', fx: '스카우트·이적 비용 -5% · 후보 잠재 +1'
    },
    academy: {
      key: 'academy', name: '아카데미 감독', icon: '🌱', color: '#3f8f3a', cap: 2,
      desc: '유소년 잠재 +2 · 유소년 성장 EXP +5%', fx: '유소년 잠재 +2 · 성장 EXP +5%'
    }
  };
  function ensureV80() {
    if (!S.v80 || typeof S.v80 !== 'object') { S.v80 = {}; }
    var v = S.v80;
    if (!Array.isArray(v.staff)) { v.staff = []; }
    if (!Array.isArray(v.vetLog)) { v.vetLog = []; }
    if (v.farewell && typeof v.farewell !== 'object') { v.farewell = null; }
    v.version = 80;
    return v;
  }
  function staffOf(role) {
    var v = ensureV80(), out = [], i;
    for (i = 0; i < v.staff.length; i++) { if (!role || v.staff[i].role === role) { out.push(v.staff[i]); } }
    return out;
  }
  function staffRoleOf(k) { return STAFF_ROLES[k] || STAFF_ROLES.coach; }
  function staffRoleFull(k) {
    if (k === 'coach') { return coachesNow().length >= coachSlotsNow(); }
    var r = staffRoleOf(k);
    return staffOf(k).length >= (r.cap || 2);
  }
  /* 효과 — 수석 스카우터 할인 · 아카데미 감독 유소년 보너스 */
  function scoutDiscount() { return Math.min(0.20, 0.05 * staffOf('scout').length); }
  function scoutCost(base) { return Math.max(50, Math.round(base * (1 - scoutDiscount()) / 10) * 10); }
  function marketFee(base, fromId) {
    /* v109 — 국가대표에서 함께 뛴 라이벌 구단 에이스는 '우선 협상권'으로 20% 깎는다 */
    var nat9 = (DS.V109 && fromId) ? DS.V109.scoutK(S, fromId) : 0;
    var k = 1 - scoutDiscount() - nat9;
    return Math.max(200, Math.round(base * Math.max(0.3, k) / 50) * 50);
  }
  function academyPotBonus() { return 2 * Math.min(3, staffOf('academy').length); }
  function academyGrowthMult() { return 1 + 0.05 * Math.min(4, staffOf('academy').length); }
  function farewellDoneOf(id) { var v = ensureV80(); return !!(v.farewell && v.farewell.id === id && v.farewell.done); }

  function retireRoleCards(p, pick) {
    var keys = ['coach', 'scout', 'academy'], i, out = '', k, r, n, full;
    for (i = 0; i < keys.length; i++) {
      k = keys[i]; r = STAFF_ROLES[k];
      n = (k === 'coach') ? coachesNow().length : staffOf(k).length;
      full = staffRoleFull(k);
      var cap = (k === 'coach') ? coachSlotsNow() : (r.cap || 2);
      out += '<button class="staff-pick' + (pick === k ? ' on' : '') + (full ? ' full' : '') + '" data-act="retirerole" data-id="' + p.id + '" data-k="' + k + '">' +
        '<span class="sp-ico" style="background:' + r.color + '22;color:' + r.color + '">' + r.icon + '</span>' +
        '<span class="sp-txt"><b>' + r.name + (full ? ' <i>가득 참</i>' : '') + '</b><span>' + r.desc + '</span></span>' +
        '<span class="sp-n">' + n + '/' + cap + '</span></button>';
    }
    return '<div class="staff-picks">' + out + '</div>';
  }
  function retireModal(p, pick) {
    if (!p) { return; }
    var ovr = DS.ratingOf(p), done = farewellDoneOf(p.id), i;
    var role = pick || 'coach';
    var full = staffRoleFull(role);
    var vt = DS.veteranTag(p), vb = DS.veteranNousBonus(p) || {};
    setSheet('은퇴식 · 전직 (베테랑 ' + p.age + '세)',
      '<div class="retire-hero"><img src="' + DS.Art.portraitSrc(p) + '" alt=""><div>' +
      '<div class="pd-nick">\'' + esc(p.nickname) + '\'</div>' +
      '<div class="pd-name">' + tierDot(p) + ' ' + esc(p.name) + ' <small>' + p.age + '세 · ' + p.pos + '</small></div>' +
      '<div class="tiny muted">통산 ' + (p.apps || 0) + '경기 · ' + (p.goals || 0) + '골 · ' + (p.assists || 0) + '도움 · 최고 OVR ' + Math.max(ovr, p.ovrMax || 0) + '</div>' +
      '<div class="tiny muted">' + (vt ? vt.icon + ' ' + vt.name + ' — ' + vt.line : '') + '</div>' +
      '</div></div>' +
      /* ① 고별전 */
      '<div class="band">고별전<span>' + (done ? '치렀습니다' : '은퇴식 전 마지막 경기') + '</span></div>' +
      '<div class="card tight" style="margin:0 0 8px">' +
      (done
        ? '<div class="rline"><span>고별전 보상</span><b style="margin-left:auto">팬 +' + (ensureV80().farewell.fans || 0) + ' · 명성 +' + (ensureV80().farewell.rep || 0) + '</b></div>' +
          '<div class="tiny muted">이제 전직 직책을 고르면 은퇴식이 열립니다.</div>'
        : '<div class="tiny muted">고별전을 치르면 팬 +300 · 명성 +20 을 받고, 치르지 않고 바로 은퇴하면 팬 +200 · 명성 +8 을 받습니다. 은퇴로 금화는 지급하지 않습니다.</div>' +
          '<button class="btn gold wide" style="margin-top:6px" data-act="farewellgo" data-id="' + p.id + '">🎖️ 고별전 치르기 (스페셜 · 라운드 소모 없음)</button>') +
      '</div>' +
      /* ② 전직 3종 */
      '<div class="band">전직<span>은퇴 후 구단 스태프로</span></div>' +
      retireRoleCards(p, role) +
      '<div class="tiny muted" style="margin:4px 0 2px">' + staffRoleOf(role).fx + '</div>' +
      '<button class="btn ' + (full ? 'ghost' : 'primary') + ' wide" style="margin-top:6px" data-act="retirego" data-id="' + p.id + '" data-k="' + role + '"' +
      (full ? ' disabled aria-disabled="true"' : '') + '>' +
      (full ? '이 직책은 정원이 찼습니다 — 다른 직책을 고르세요' : '은퇴식 열고 ' + staffRoleOf(role).name + '로 전직') + '</button>' +
      '<button class="btn ghost wide" style="margin-top:6px" data-act="closemodal">취소</button>');
  }
  /* ═════════ v98 ⑧ — 은퇴 제안 대상 모아보기 · 원클릭/일괄 은퇴 ═════════
     호진님: "은퇴자 찾아서 은퇴시키기 가 좀 빡쎄네ㅎ"
     비서실 [은퇴 제안 대상 N명]이나 클럽 > 구단 [세대교체]에서 한 화면에 모아 보고,
     한 명은 [은퇴] 한 번, 여러 명은 [대상자 일괄 은퇴]로 정리한다.
     · 전직 직책은 빈자리 순서(전담 코치 → 수석 스카우터 → 아카데미 감독)로 자동 배정한다.
     · 은퇴로 금화는 주지 않는다(⑨) — 명예의 전당 헌액 · 팬 · 명성만.
     · 선수가 11명으로 줄면 더 이상 은퇴시키지 않는다(최소 인원 가드, doRetire 공통). */
  function retireNextRole() {
    var keys = ['coach', 'scout', 'academy'], i;
    for (i = 0; i < keys.length; i++) { if (!staffRoleFull(keys[i])) { return keys[i]; } }
    return null;
  }
  function retireDoableN() {
    var rc = retireCandidates();
    return Math.max(0, Math.min(rc.length, S.squad.length - 11));
  }
  function retireListRowsHTML() {
    var cands = retireCandidates(), i, rows = '';
    if (!cands.length) {
      return '<div class="tiny muted">지금 은퇴 제안 대상이 없습니다 — 33세 이상, 또는 30세 이상으로 우리 구단 5시즌 이상을 뛰고 배터랑이 대상입니다.</div>';
    }
    for (i = 0; i < cands.length; i++) {
      var cp = cands[i], ovr = DS.ratingOf(cp), fdone = farewellDoneOf(cp.id);
      var inXI = S.lineup.indexOf(cp.id) >= 0;
      rows += '<div class="ret-row">' +
        '<span class="minihead" style="width:28px;height:28px"><img src="' + DS.Art.headSrc(cp) + '"></span>' +
        '<div style="flex:1 1 auto;min-width:0"><b>' + esc(cp.name) + (inXI ? ' <span class="chip">선발</span>' : '') + '</b>' +
        '<div class="tiny muted">' + cp.pos + ' · ' + (cp.age || 0) + '세 · ' + (cp.years || 0) + '시즌 · OVR ' + ovr +
        ' · ' + (cp.apps || 0) + '경기 ' + (cp.goals || 0) + '골' + (fdone ? ' · 🎖 고별전 완료' : '') + '</div></div>' +
        '<button class="btn sm primary" data-act="retirequick" data-id="' + cp.id + '">은퇴</button>' +
        '<button class="btn sm ghost" data-act="retire" data-id="' + cp.id + '">은퇴식</button></div>';
    }
    return rows;
  }
  function retireListModal() {
    var cands = retireCandidates(), canN = retireDoableN(), role = retireNextRole();
    setSheet('은퇴 제안 대상 · ' + cands.length + '명',
      '<div class="tiny muted" style="margin-bottom:6px">[은퇴] 한 번이면 바로 은퇴식이 열리고, 전직은 빈자리 순서(' +
      (role ? staffRoleOf(role).icon + ' ' + staffRoleOf(role).name : '자리 없음 — 스태프 정리 필요') +
      ')로 자동 배정됩니다. 고별전·직책을 직접 고르려면 [은퇴식]을 누르세요.</div>' +
      '<div class="row" style="gap:6px;margin-bottom:6px">' +
      '<button class="btn primary" style="flex:1 1 auto" data-act="retireall"' + (canN > 0 ? '' : ' disabled') + '>' +
      '대상자 일괄 은퇴' + (canN > 0 ? ' (' + canN + '명)' : '') + '</button></div>' +
      '<div class="card tight" style="margin:0 0 8px">' + retireListRowsHTML() + '</div>' +
      '<div class="tiny muted">은퇴하면 명예의 전당에 헌액되고 팬 +200 · 명성 +8(고별전 완료 선수는 생략). 금화는 지급하지 않습니다.<br>' +
      '1군은 11명 이상 유지되어야 하므로 지금은 최대 <b>' + canN + '명</b>까지 은퇴할 수 있습니다.</div>' +
      '<div class="row" style="gap:6px;margin-top:8px">' +
      '<button class="btn ghost" style="flex:1 1 auto" data-act="closemodal">닫기</button></div>');
  }
  function retireAllModal() {
    var cands = retireCandidates(), canN = retireDoableN(), i, names = [], fans = 0, rep = 0;
    for (i = 0; i < canN; i++) {
      names.push(cands[i].name + '(' + (cands[i].age || 0) + '세)');
      if (!farewellDoneOf(cands[i].id)) { fans += 200; rep += 8; }
    }
    setSheet('일괄 은퇴 — ' + canN + '명 확인',
      '<div class="card tight" style="margin:0 0 8px"><div class="tiny" style="line-height:1.7">' + esc(names.join(' · ')) + '</div></div>' +
      '<div class="card tight" style="margin:0 0 8px">' +
      '<div class="rline"><span>은퇴 인원</span><b style="margin-left:auto">' + canN + '명</b></div>' +
      '<div class="rline"><span>팬 · 명성</span><b style="margin-left:auto">+' + fans + ' · +' + rep + '</b></div>' +
      '<div class="rline"><span>금화</span><b style="margin-left:auto">지급 없음</b></div>' +
      '</div>' +
      '<div class="tiny muted">전직은 빈자리 순서(전담 코치 → 수석 스카우터 → 아카데미 감독)로 자동 배정되고, 빈자리가 없으면 거기서 멈춥니다. 남은 선발 자리는 ⑤번 규칙대로 빈 슬롯만 다시 메웁니다.</div>' +
      '<div class="row" style="gap:6px;margin-top:8px">' +
      '<button class="btn ghost" style="flex:1 1 auto" data-act="retirelist">돌아가기</button>' +
      '<button class="btn red" style="flex:1 1 auto" data-act="retireallok">일괄 은퇴 실행</button></div>');
  }
  /* 원클릭 — 빈 직책으로 바로 은퇴식 */
  function doRetireQuick(id) {
    var p = byId(id);
    if (!p) { return; }
    if (S.squad.length <= 11) { toast('선수가 11명 이하일 때는 은퇴시킬 수 없습니다.'); return; }
    var role = retireNextRole();
    if (!role) {
      toast('전직 자리가 모두 찼습니다 — 스태프를 정리하거나 [은퇴식]에서 직책을 고르세요.');
      retireModal(p);
      return;
    }
    doRetire(p.id, role);
    retireListModal();
  }
  function doRetireAll() {
    var before = S.squad.length, done = 0, guard = 0, p, role;
    while (guard++ < 24) {
      var rc = retireCandidates();
      if (!rc.length) { break; }
      if (S.squad.length <= 11) { break; }
      role = retireNextRole();
      if (!role) { break; }
      p = rc[0];
      doRetire(p.id, role);
      if (S.squad.length < before) { done += 1; before = S.squad.length; }
      else { break; }
    }
    if (done) {
      toast('🎖️ ' + done + '명 일괄 은퇴식 완료 — 명예의 전당 헌액 · 전직 자동 배정');
      retireListModal();
    } else {
      toast('은퇴시킬 수 있는 대상이나 빈 전직 자리가 없습니다.');
      retireListModal();
    }
  }

  /* 고별전 — 상대는 숙적(없으면 최강 구단). 이용권·리그 라운드를 쓰지 않는다. */
  function farewellOppTeam() {
    var rv = S.v44 && S.v44.rival;
    if (rv && rv.id) { return opponentTeam(rv.id); }
    var best = DS.TEAMS[0], i;
    for (i = 0; i < DS.TEAMS.length; i++) { if (DS.TEAMS[i].strength > best.strength) { best = DS.TEAMS[i]; } }
    return best;
  }
  function doRetire(id, roleKey) {
    var p = byId(id);
    if (!p) { return; }
    var role = roleKey || 'coach', def = staffRoleOf(role);
    if (staffRoleFull(role)) {
      toast(role === 'coach' ? '코치 슬롯이 가득 찼습니다 — 구단 명성 [전국구] 2명 · [아시아 명문] 3명.' : def.name + ' 정원(' + (def.cap || 2) + '명)이 가득 찼습니다.');
      return;
    }
    if (S.squad.length <= 11) { toast('선수가 11명 이하일 때는 은퇴시킬 수 없습니다.'); return; }
    var ovr = Math.max(DS.ratingOf(p), p.ovrMax || 0);
    var potGain = 2 + Math.min(3, Math.floor(ovr / 12) - 5);
    var done = farewellDoneOf(p.id);
    var gift = done ? null : { fans: 200, rep: 8, money: 0 };
    hofAdd(p, '은퇴식 · ' + def.name, 'retire');
    S.v42.retired.push({ id: p.id, name: p.name, pos: p.pos, ovr: ovr, age: p.age, season: S.season });
    if (S.v42.retired.length > 30) { S.v42.retired.shift(); }
    if (role === 'coach') {
      S.v42.coaches.push({
        id: 'coach_' + p.id, name: p.name, pos: p.pos, group: DS.coachPosGroup(p.pos),
        ovr: ovr, potGain: potGain, lock: p.lock,
        passive: (p.pass && p.pass[0]) ? p.pass[0].k : null,
        season: S.season, nickname: p.nickname
      });
    }
    var v = ensureV80();
    v.staff.push({
      id: 'staff_' + p.id, pid: p.id, name: p.name, pos: p.pos, role: role, ovr: ovr,
      age: p.age, season: S.season, nickname: p.nickname, apps: p.apps || 0, goals: p.goals || 0,
      farewell: done ? 1 : 0
    });
    v.vetLog.unshift({ season: S.season, name: p.name, role: role, age: p.age, farewell: done ? 1 : 0 });
    if (v.vetLog.length > 20) { v.vetLog.pop(); }
    if (gift) {
      S.fans += gift.fans;
      S.money += gift.money;
      repAdd(gift.rep, '은퇴식');
    }
    removeFromSquad(p);
    S.log.push('S' + S.season + ' ' + p.name + ' 은퇴식 — ' + def.name + ' 전직' +
      (gift ? ' (팬 +' + gift.fans + ' · 명성 +' + gift.rep + ' · ' + fmt(gift.money) + ')' : ' (고별전 완료)'));
    /* v60 — 통산 100경기·5시즌 이상 레전드는 등번호 영구 결번 + 동상 */
    lgLegacyScan();
    save();
    closeModal();
    renderAll();
    toast(p.name + ' 은퇴식 · ' + def.name + ' 전직 완료' + (gift ? ' · 팬 +' + gift.fans : ''));
  }

  /* ═══════════════════ v114 — 자동 은퇴 · 세대교체 ═══════════════════
     호진님 지시(장기 밸런스): 36세 이상은 시즌 시작에 자동 은퇴 오퍼, 거절 가능하되
     38세에는 강제 은퇴(코치 전직 무료 · 자리 확보).
     15시즌 실측: 은퇴가 전부 수동이라 손대지 않는 플레이는 47세 선수가 1군 주급을 받았고
     평균 40.6세 · XI OVR 51 까지 내려갔다(정원 18 고참으로 유소년 승격도 막혔다).
     강제 은퇴만은 UI 없이 코드에서 처리한다 — 오퍼를 안 열어도 40세 스쿼드는 안 생긴다. */
  var RETIRE_ASK_AGE = 36;
  var RETIRE_FORCE_AGE = 38;
  function retireAskOf() {
    var out = [], i, p, a = S.retireAsk;
    if (!a || !a.ids || a.season !== S.season) { return out; }
    for (i = 0; i < a.ids.length; i++) {
      p = byId(a.ids[i]);
      if (p && !p.retireDone && (p.age || 0) >= RETIRE_ASK_AGE) { out.push(p); }
    }
    return out;
  }
  /* 은퇴 뒤 받을 자리 — 코치 슬롯이 차 있으면 스카우터 → 아카데미 감독 순으로 빈 자리를 찾는다 */
  function retireFreeRole() {
    if (!staffRoleFull('coach')) { return 'coach'; }
    if (!staffRoleFull('scout')) { return 'scout'; }
    if (!staffRoleFull('academy')) { return 'academy'; }
    return null;
  }
  /* 한 명 은퇴 처리 — doRetire 와 같은 장부(은퇴 목록·코치·스탭·명전)에 남긴다.
     forced=true 면 정원 11명 가드와 슬롯 제한을 건너뛰고 자리를 비운다(무료 전직). */
  function retVeteran(p, forced) {
    if (!p) { return null; }
    if (!forced && S.squad.length <= 11) { return null; }
    var role = retireFreeRole(), def = role ? staffRoleOf(role) : null;
    var ovr = Math.max(DS.ratingOf(p), p.ovrMax || 0);
    var potGain = 2 + Math.min(3, Math.floor(ovr / 12) - 5);
    var done = farewellDoneOf(p.id);
    var gift = done ? null : { fans: 200, rep: 8 };
    hofAdd(p, '은퇴식 · ' + (def ? def.name : '명예 은퇴'), 'retire');
    S.v42.retired.push({ id: p.id, name: p.name, pos: p.pos, ovr: ovr, age: p.age, season: S.season });
    if (S.v42.retired.length > 30) { S.v42.retired.shift(); }
    if (role === 'coach') {
      S.v42.coaches.push({
        id: 'coach_' + p.id, name: p.name, pos: p.pos, group: DS.coachPosGroup(p.pos),
        ovr: ovr, potGain: potGain, lock: p.lock,
        passive: (p.pass && p.pass[0]) ? p.pass[0].k : null,
        season: S.season, nickname: p.nickname
      });
    }
    var v = ensureV80();
    if (role) {
      v.staff.push({
        id: 'staff_' + p.id, pid: p.id, name: p.name, pos: p.pos, role: role, ovr: ovr,
        age: p.age, season: S.season, nickname: p.nickname, apps: p.apps || 0, goals: p.goals || 0,
        farewell: done ? 1 : 0, auto: forced ? 1 : 0
      });
    }
    v.vetLog.unshift({ season: S.season, name: p.name, role: role || 'honor', age: p.age, farewell: done ? 1 : 0 });
    if (v.vetLog.length > 20) { v.vetLog.pop(); }
    if (gift) { S.fans += gift.fans; repAdd(gift.rep, '은퇴식'); }
    p.retireDone = 1;
    removeFromSquad(p);
    if (!S.retireLog) { S.retireLog = []; }
    S.retireLog.unshift({ season: S.season, name: p.name, age: p.age, role: role || 'honor', forced: forced ? 1 : 0 });
    if (S.retireLog.length > 20) { S.retireLog.pop(); }
    S.log.push('S' + S.season + ' ' + p.name + ' (' + p.age + '세) 은퇴 — ' + (def ? def.name + ' 전직' : '명예 은퇴') +
      (forced ? ' (38세 자동)' : '') + (gift ? ' · 팬 +' + gift.fans + ' · 명성 +' + gift.rep : ''));
    lgLegacyScan();
    return { id: p.id, name: p.name, age: p.age, role: role, forced: !!forced };
  }
  /* 시즌 시작 1회 — 38세 이상은 강제 은퇴, 36~37세는 오퍼 목록에 올린다 */
  function retireAutoTick() {
    var forced = [], ask = [], i, p, list = S.squad.slice();
    for (i = 0; i < list.length; i++) {
      p = list[i];
      if (!p || p.retireDone) { continue; }
      if ((p.age || 0) >= RETIRE_FORCE_AGE && S.squad.length > 11) { forced.push(p); }
      else if ((p.age || 0) >= RETIRE_ASK_AGE) { ask.push(p); }
    }
    var outF = [];
    for (i = 0; i < forced.length; i++) {
      if (S.squad.length <= 11) { break; }          /* 11명 이하면 은퇴를 멈춘다(경기 불가 방지) */
      var r = retVeteran(forced[i], true);
      if (r) { outF.push(r); }
    }
    var ids = ask.map(function (q) { return q.id; });
    S.retireAsk = ids.length ? { season: S.season, ids: ids } : null;
    return { forced: outF, ask: ask.map(function (q) { return { id: q.id, name: q.name, age: q.age }; }) };
  }
  function retireAskSheet() {
    var list = retireAskOf(), i, p, rows = '', role = retireFreeRole();
    if (!list.length) { toast('은퇴 제안 중인 선수가 없습니다.'); return; }
    for (i = 0; i < list.length; i++) {
      p = list[i];
      rows += '<div class="rs-row">' +
        '<span class="rs-ico">' + DS.posGroup(p.pos) + '</span>' +
        '<div class="rs-txt"><b>' + tierDot(p) + ' ' + esc(p.name) + ' <i class="rs-own">' + p.pos + ' · ' + p.age + '세 · OVR ' + DS.ratingOf(p) + '</i></b>' +
        '<span>' + (p.age >= RETIRE_FORCE_AGE ? '38세 — 다음 시즌 시작에 자동 은퇴합니다' : '36세 이상 — 지금 은퇴하면 ' + (role ? staffRoleOf(role).name + '로 전직' : '명예 은퇴')) + '</span></div>' +
        '<button class="btn sm primary" data-act="retireyes" data-id="' + p.id + '">은퇴 · ' + (role ? staffRoleOf(role).name : '명예') + '</button>' +
        '<button class="btn sm ghost" data-act="retireno" data-id="' + p.id + '">1년 더</button></div>';
    }
    setSheet('은퇴 제안 · ' + list.length + '명',
      '<div class="tiny muted" style="margin-bottom:6px">36세가 넘으면 시즌마다 은퇴를 물어봅니다. <b>1년 더</b>를 고르면 다음 시즌까지 뛰고 다시 물어봅니다 — ' +
      '<b>38세가 되면 그 시즌 시작에 자동 은퇴</b>하고 코치·스카우터·아카데미 감독 자리를 무료로 받습니다. 은퇴하면 1군 자리가 비어 유소년 승격이 열립니다.</div>' + rows);
  }
  function retireDecline(id) {
    var a = S.retireAsk;
    if (!a || !a.ids) { return; }
    a.ids = a.ids.filter(function (x) { return x !== id; });
    if (!a.ids.length) { S.retireAsk = null; }
    save();
    closeModal();
    renderAll();
    toast('1년 더 뛰기 — 다음 시즌에 다시 은퇴를 제안합니다.');
  }
  function doRetireYes(id) {
    var p = byId(id);
    if (!p) { return; }
    var r = retVeteran(p, false);
    if (!r) { toast('선수가 11명 이하일 때는 은퇴시킬 수 없습니다.'); return; }
    if (S.retireAsk && S.retireAsk.ids) {
      S.retireAsk.ids = S.retireAsk.ids.filter(function (x) { return x !== id; });
      if (!S.retireAsk.ids.length) { S.retireAsk = null; }
    }
    save();
    closeModal();
    renderAll();
    toast(p.name + ' 은퇴 · ' + (r.role ? staffRoleOf(r.role).name + ' 전직' : '명예 은퇴') + ' · 팬 +200');
  }

  /* ═══════════════════ v114 — 주급 경고 배지 ═══════════════════
     호진님 지시: "주급 총액이 리그 평균 라운드 수입의 70%를 넘으면 로비에 가벼운 경고 배지".
     리그 평균 라운드 수입은 실제 지급식(finishMatch)을 그대로 따라 추정한다:
       승 45% / 무 25% / 패 30%의 기본금 + 중계권(매 경기) + 홈 매치데이(절반 라운드) + 스폰서(승리 수) → ×INCOME_K.
     정확한 예측이 아니라 '내 주급이 수입의 몇 %인지'를 보이기 위한 축적이다. */
  var WAGE_WARN = 0.70;
  function leagueRoundIncomeEst(div) {
    var shop = facLv('shop'), tier = repTier(), fan = facLv('fanclub'), pf = prestigeNow();
    var win = 580 + 60 * 1.7 + 40 * 1.2, draw = 210 + 60, loss = 110 + 30;
    var base = win * 0.45 + draw * 0.25 + loss * 0.30;
    var mday = (1400 + shop * 130 + tier.lv * 260) * (1 + fan * 0.015) * (1 + (pf.mday || 0)) * 0.5;
    var spon = (900 + tier.lv * 300 + shop * 45) * (1 + fan * 0.02) * 0.45;
    var raw = base + (DIV_TV[div] || 0) + mday + spon;
    return Math.round(raw * INCOME_K);
  }
  function wageRatioNow() {
    var inc = leagueRoundIncomeEst(S.division);
    if (inc <= 0) { return 0; }
    return wageBill() / inc;
  }
  function wageBadgeTag() {
    var r = wageRatioNow(), pct = Math.round(r * 100);
    if (r < WAGE_WARN) { return ''; }
    return '<span class="wk-b-wage' + (r >= 1 ? ' over' : '') + '">💸 ' + T('주급') + ' ' + pct + '%</span>';
  }

  function coachListHTML() {
    var cs = coachesNow(), slots = coachSlotsNow(), i, rows = '';
    if (!cs.length) {
      rows = '<div class="tiny muted">아직 전직한 레전드 코치가 없습니다. 33세 이상 또는 5시즌 이상 뛴 베테랑을 은퇴식으로 보내면 코치가 됩니다.</div>';
    } else {
      for (i = 0; i < cs.length; i++) {
        rows += '<div class="coach-row"><span class="chip gold">' + cs[i].pos + '</span>' +
          '<div style="flex:1 1 auto;min-width:0"><b>' + esc(cs[i].name) + '</b>' +
          '<div class="tiny muted">' + DS.COACH_POS_FX[cs[i].pos] + ' · 유소년 잠재 +' + cs[i].potGain + ' · S' + cs[i].season + ' 전직</div></div>' +
          '<button class="btn sm ghost" data-act="coachfire" data-id="' + cs[i].id + '">해임</button></div>';
      }
    }
    return '<div class="card"><div class="card-head"><b>전담 코치</b><span class="meta">코치 슬롯 ' + cs.length + '/' + slots + '명</span></div>' +
      rows + '</div>';
  }
  function doCoacFire(id) {
    var cs = coachesNow(), i;
    for (i = 0; i < cs.length; i++) {
      if (cs[i].id === id) {
        toast(cs[i].name + ' 코치와 결별했습니다.');
        cs.splice(i, 1);
        if (S.v42.mentor && S.v42.mentor.mId === id) { S.v42.mentor = null; }
        save(); renderClub(); return;
      }
    }
  }

  /* ═════════════ v80 — 구단 스태프 (은퇴 전직 3종 · 누적 효과) ═════════════
     호진님: "전직한 구단 스태프 목록과 누적 효과가 클럽 > 기록·성장에 영구히 표시" */
  function staffListHTML() {
    var co = coachesNow(), sc = staffOf('scout'), ac = staffOf('academy'), i, rows = '';
    for (i = 0; i < co.length; i++) {
      var c = co[i];
      rows += '<div class="staff-row"><span class="sf-ico coach">🎓</span>' +
        '<div class="sf-id"><b>' + esc(c.name) + '</b><span>' + c.pos + ' · S' + c.season + ' 전직 · OVR ' + (c.ovr || 0) + '</span></div>' +
        '<span class="sf-fx">' + esc(DS.COACH_POS_FX[c.pos] || '포지션 훈련') + ' · 잠재 +' + c.potGain + '</span>' +
        '<button class="btn sm ghost" data-act="coachfire" data-id="' + c.id + '">해임</button></div>';
    }
    var rf = [['scout', sc], ['academy', ac]];
    for (i = 0; i < rf.length; i++) {
      var key = rf[i][0], arr = rf[i][1], r = STAFF_ROLES[key], j;
      for (j = 0; j < arr.length; j++) {
        var st2 = arr[j];
        rows += '<div class="staff-row"><span class="sf-ico ' + key + '">' + r.icon + '</span>' +
          '<div class="sf-id"><b>' + esc(st2.name) + '</b><span>' + st2.pos + ' · S' + st2.season + ' 전직 · ' + st2.age + '세 은퇴</span></div>' +
          '<span class="sf-fx">' + esc(r.fx) + (st2.farewell ? ' · 고별전' : '') + '</span>' +
          '<button class="btn sm ghost" data-act="stafffire" data-id="' + st2.id + '">해임</button></div>';
      }
    }
    if (!rows) {
      rows = '<div class="tiny muted">아직 전직한 스태프가 없습니다. 33세 이상 또는 5시즌 이상 뛴 베테랑을 <b>은퇴식</b>으로 보내면 전직 직책을 고를 수 있습니다.</div>';
    }
    var cum = '<div class="sf-cum">' +
      '<div class="rline"><span>🎓 전담 코치 ' + co.length + '명</span><b style="margin-left:auto">포지션 훈련 +' + (20 * co.length) + '% · 유소년 잠재 +' + (co.length ? youthPotBonus() : 0) + '</b></div>' +
      '<div class="rline"><span>🔭 수석 스카우터 ' + sc.length + '명</span><b style="margin-left:auto">이적·스카우트 -' + Math.round(scoutDiscount() * 100) + '% · 후보 잠재 +' + sc.length + '</b></div>' +
      '<div class="rline"><span>🌱 아카데미 감독 ' + ac.length + '명</span><b style="margin-left:auto">유소년 잠재 +' + academyPotBonus() + ' · 성장 EXP +' + Math.round((academyGrowthMult() - 1) * 100) + '%</b></div>' +
      '</div>';
    return '<div class="card span2 vc-card"><div class="card-head"><span class="dot"></span><b>구단 스태프 · 누적 효과</b>' +
      '<span class="meta">' + (co.length + sc.length + ac.length) + '명 · 영구</span></div>' +
      cum + rows +
      '<div class="tiny muted" style="margin-top:4px">전직은 되돌릴 수 없지만 해임해 다른 베테랑을 새로 받을 수 있습니다. 효과는 누적되며 시즌이 바뀌어도 유지됩니다.</div></div>';
  }
  function doStaffFire(id) {
    var v = ensureV80(), i;
    for (i = 0; i < v.staff.length; i++) {
      if (v.staff[i].id === id) {
        toast(v.staff[i].name + ' 스태프와 결별했습니다.');
        v.staff.splice(i, 1);
        save(); renderClub(); return;
      }
    }
  }

  /* ═══════════════ ① 대륙 챔피언스 ═══════════════ */
  function defaultCont() {
    return {
      season: 0, init: false, q: false, rounds: [], r: 0, out: false, best: 0,
      champion: null, trophies: 0, history: [], last: null
    };
  }
  function ensureContFields(d) {
    var v = d.v42;
    if (!v.cont || typeof v.cont !== 'object') { v.cont = defaultCont(); }
    var c = v.cont;
    if (!Array.isArray(c.rounds)) { c.rounds = []; }
    if (!Array.isArray(c.history)) { c.history = []; }
    var nums = ['r', 'best', 'trophies', 'season'], i;
    for (i = 0; i < nums.length; i++) { if (typeof c[nums[i]] !== 'number') { c[nums[i]] = 0; } }
    if (typeof c.out !== 'boolean') { c.out = false; }
    if (typeof c.init !== 'boolean') { c.init = false; }
    if (typeof c.q !== 'boolean') { c.q = false; }
    return c;
  }
  function contAnyTeam(id) {
    if (id === 'me') { return { id: 'me', name: S.club.name, short: S.club.name.split(' ')[0], strength: teamPower(), emblem: S.club.emblem, kit: S.club.kit }; }
    var cc = DS.contClubOf(id);
    if (cc) { return cc; }
    return opponentTeam(id);
  }
  function contStrength(id) { return id === 'me' ? teamPower() : (contAnyTeam(id).strength || 60); }
  function contName(id) { return contAnyTeam(id).name; }
  function contShort(id) { return contAnyTeam(id).short; }

  function contInit() {
    var v = ensureV42(), c = v.cont = defaultCont();
    c.season = S.season;
    c.init = true;
    c.q = !!(v.contQ);
    if (!c.q) { return c; }
    /* 16강: 1부 상위 7팀 + 대륙 구단 8팀 + 우리 구단 */
    var pool = [], i, d1 = DS.teamsOf(1).slice().sort(function (a, b) { return b.strength - a.strength; });
    for (i = 0; i < 7 && i < d1.length; i++) { pool.push({ id: d1[i].id, pow: d1[i].strength }); }
    for (i = 0; i < DS.CONT_CLUBS.length; i++) { pool.push({ id: DS.CONT_CLUBS[i].id, pow: DS.CONT_CLUBS[i].strength }); }
    pool.push({ id: 'me', pow: teamPower() });
    pool.sort(function (a, b) { return b.pow - a.pow; });
    /* 우리 구단은 중간 시드로 옮겨 16강부터 최강과 붙지 않게 */
    var meAt = -1, mid = Math.floor(pool.length / 2) - 1;
    for (i = 0; i < pool.length; i++) { if (pool[i].id === 'me') { meAt = i; } }
    if (meAt >= 0 && meAt !== mid) { var tmp = pool[mid]; pool[mid] = pool[meAt]; pool[meAt] = tmp; }
    var ties = [];
    for (i = 0; i < pool.length / 2; i++) {
      ties.push({ h: pool[i].id, a: pool[pool.length - 1 - i].id, hs: null, as: null, pk: null, win: null });
    }
    c.rounds = [ties];
    if (S.round > 0) { contAutoPlay(); }
    return c;
  }
  function contAutoPlay() {
    var c = S.v42.cont, guard = 0, before = c.r;
    while (c && c.r < DS.CONT_ROUNDS.length && S.round >= DS.CONT_GATES[c.r] && guard++ < 5) {
      var tie = contUserTie(c.r);
      contResolveRound(c.r);
      contAdvance(c.r);
      if (tie && tie.win) { if (tie.win === 'me') { c.best = Math.max(c.best || 0, c.r + 1); } else { c.out = true; } }
      c.r++;
    }
    if (c.r > before) { S.log.push('대륙 챔피언스 — 이미 지난 ' + (c.r - before) + '라운드를 자동 결산했습니다'); }
  }
  function contUserTie(idx) {
    var c = S.v42 && S.v42.cont, ties = (c && c.rounds[idx]) ? c.rounds[idx] : [], i;
    for (i = 0; i < ties.length; i++) { if (ties[i].h === 'me' || ties[i].a === 'me') { return ties[i]; } }
    return null;
  }
  function contSimTie(t) {
    var sa = contStrength(t.h) + 2, sb = contStrength(t.a);
    var ga = simGoals(sa, sb), gb = simGoals(sb, sa);
    t.hs = ga; t.as = gb; t.pk = null;
    if (ga === gb) {
      var p = pkPair(0.72, 0.72);
      t.pk = [p[0], p[1]];
      t.win = p[0] > p[1] ? t.h : t.a;
    } else {
      t.win = ga > gb ? t.h : t.a;
    }
    return t;
  }
  function contResolveRound(idx) {
    var c = S.v42.cont, ties = (c && c.rounds[idx]) ? c.rounds[idx] : [], i;
    for (i = 0; i < ties.length; i++) { if (!ties[i].win) { contSimTie(ties[i]); } }
  }
  function contAdvance(idx) {
    var c = S.v42.cont, ties = (c && c.rounds[idx]) ? c.rounds[idx] : [], next = [], i;
    if (!ties.length) { return; }
    for (i = 0; i + 1 < ties.length; i += 2) {
      next.push({ h: ties[i].win, a: ties[i + 1].win, hs: null, as: null, pk: null, win: null });
    }
    if (idx + 1 < DS.CONT_ROUNDS.length && next.length) { c.rounds[idx + 1] = next; }
    else { c.champion = ties[0].win; }
  }
  function contNext() {
    var c = S.v42 && S.v42.cont;
    if (!c || !c.init || !c.q || c.out || c.r >= DS.CONT_ROUNDS.length) { return null; }
    var tie = contUserTie(c.r);
    if (!tie) { return null; }
    var opp = tie.h === 'me' ? tie.a : tie.h;
    return {
      r: c.r, round: DS.CONT_ROUNDS[c.r], gate: DS.CONT_GATES[c.r],
      open: S.round >= DS.CONT_GATES[c.r] && !S.seasonOver,
      opp: opp, oppName: contName(opp), oppShort: contShort(opp), home: tie.h === 'me'
    };
  }
  function contApply(gf, ga, pkSo) {
    var c = S.v42.cont;
    if (!c || !c.init || !c.q || c.out || c.r >= DS.CONT_ROUNDS.length) { return null; }
    var idx = c.r, tie = contUserTie(idx);
    if (!tie) { return null; }
    var opp = tie.h === 'me' ? tie.a : tie.h, home = tie.h === 'me';
    var drew = gf === ga, myPk = null, oppPk = null, won = gf > ga;
    if (drew) {
      /* v92 — 직접 찬 승부차기 결과가 있으면 그대로 쓴다(스코어·진출 판정이 화면과 일치) */
      var p = pkSo ? [pkSo.ours, pkSo.theirs] : pkShootout();
      myPk = p[0]; oppPk = p[1];
      won = myPk > oppPk;
      tie.pk = home ? [myPk, oppPk] : [oppPk, myPk];
    }
    tie.hs = home ? gf : ga;
    tie.as = home ? ga : gf;
    tie.win = won ? 'me' : opp;
    var out = {
      idx: idx, round: DS.CONT_ROUNDS[idx], opp: contShort(opp), oppName: contName(opp), home: home,
      won: won, gf: gf, ga: ga, pk: drew ? [myPk, oppPk] : null,
      prize: 0, fans: 0, rep: 0, champion: false, eliminated: false
    };
    if (won) {
      c.best = Math.max(c.best || 0, idx + 1);
      out.prize = cash(DS.CONT_PRIZE[idx]);
      out.fans = DS.CONT_FANS[idx];
      out.rep = DS.CONT_REP[idx];
      S.money += out.prize;
      S.fans += out.fans;
      repAdd(out.rep, '대륙 챔피언스 ' + DS.CONT_ROUNDS[idx] + ' 승리');
    } else {
      c.out = true;
      out.eliminated = true;
    }
    contResolveRound(idx);
    contAdvance(idx);
    c.r = idx + 1;
    if (idx === DS.CONT_ROUNDS.length - 1 && won) {
      out.champion = true;
      out.prize += cash(DS.CONT_CHAMP);
      out.fans += 600;
      out.rep += DS.CONT_CHAMP_REP;
      S.money += DS.CONT_CHAMP;
      S.fans += 600;
      repAdd(DS.CONT_CHAMP_REP, '대륙 챔피언스 우승');
      c.trophies = (c.trophies || 0) + 1;
    }
    if (!won) {
      var guard = 0;
      while (c.r < DS.CONT_ROUNDS.length && guard++ < 5) { contResolveRound(c.r); contAdvance(c.r); c.r++; }
    }
    c.last = out;
    var result = out.champion ? '우승' : (won ? DS.CONT_ROUNDS[idx] + ' 승리' : DS.CONT_ROUNDS[idx] + ' 탈락');
    var hi = -1, i2;
    for (i2 = 0; i2 < c.history.length; i2++) { if (c.history[i2].season === S.season) { hi = i2; } }
    if (hi >= 0) {
      c.history[hi].result = result;
      c.history[hi].reached = c.best || 0;
      c.history[hi].champion = c.champion ? contName(c.champion) : null;
      c.history[hi].mine = c.champion === 'me';
    } else {
      c.history.push({
        season: S.season, champion: c.champion ? contName(c.champion) : null,
        mine: c.champion === 'me', reached: c.best || 0, result: result
      });
    }
    if (c.history.length > 12) { c.history.shift(); }
    S.log.push('대륙 챔피언스 ' + DS.CONT_ROUNDS[idx] + ' ' + out.opp + ' ' + gf + ':' + ga +
      (out.pk ? ' (PK ' + out.pk[0] + '-' + out.pk[1] + ')' : '') + (won ? ' 승' : ' 패'));
    return out;
  }
  function contHTML() {
    var c = S.v42 && S.v42.cont, nx, html = '';
    if (!c || !c.init) { return ''; }
    if (!c.q) {
      return '<div class="card"><div class="card-head"><b>대륙 챔피언스</b><span class="meta">대륙 챔피언스</span></div>' +
        '<div class="tiny muted">이번 시즌은 출전권이 없습니다. <b>1부 리그 1~4위</b>로 시즌을 마치면 다음 시즌 16강 토너먼트에 자동 진출합니다.</div></div>';
    }
    nx = contNext();
    html += '<div class="card dark"><div class="card-head"><span class="dot"></span><b style="color:#eaf6dd">대륙 챔피언스</b><span class="meta">대륙 챔피언스 · 16강</span></div>';
    var chips = '', i;
    for (i = 0; i < DS.CONT_ROUNDS.length; i++) {
      var tie = contUserTie(i), cls = 'cup-ch', txt = DS.CONT_ROUNDS[i];
      if (tie && tie.win) {
        var won = tie.win === 'me';
        cls += won ? ' w' : ' l';
        txt += won ? ' ✓' : ' ✗';
      } else if (i === c.r) { cls += ' now'; txt += ' · 다음'; }
      chips += '<span class="' + cls + '">' + txt + '</span>';
    }
    html += '<div class="cup-path">' + chips + '</div>';
    if (nx) {
      html += '<div class="row between" style="margin-top:6px"><div style="min-width:0">' +
        '<div class="tiny" style="color:rgba(233,244,221,.62)">' + nx.round + (nx.home ? ' · 홈' : ' · 원정') + '</div>' +
        '<div class="b" style="color:#eaf6dd;font-size:12px">vs ' + esc(nx.oppShort) + ' <span class="tiny">전력 ' + contStrength(nx.opp) + '</span></div></div>' +
        (nx.open ? '<button class="btn primary" data-act="cont">대륙 챔피언스 킥오프</button>' :
          '<span class="chip">리그 ' + nx.gate + 'R 후 개최</span>') + '</div>';
    } else if (c.champion === 'me') {
      html += '<div class="row between" style="margin-top:6px"><span class="chip gold">🏆 대륙 챔피언스 우승</span><span class="tiny" style="color:rgba(233,244,221,.6)">다음 시즌 1부 4위 이내면 다시 출전</span></div>';
    } else {
      html += '<div class="row between" style="margin-top:6px"><span class="chip">' + (c.champion ? '탈락 · 우승 ' + esc(contShort(c.champion)) : '다음 시즌을 기다립니다') + '</span>' +
        '<span class="tiny" style="color:rgba(233,244,221,.6)">우승 ' + (c.trophies || 0) + '회</span></div>';
    }
    html += '<div class="row" style="gap:4px;margin-top:6px"><button class="btn ghost sm" data-act="contbracket">대진표 보기</button>' +
      '<span class="tiny" style="color:rgba(233,244,221,.55)">라운드 경기는 리그 라운드를 소모하지 않습니다</span></div>';
    html += '</div>';
    return html;
  }
  function contBracketHTML() {
    var c = S.v42.cont, i, j, cols = '';
    for (i = 0; i < DS.CONT_ROUNDS.length; i++) {
      var ties = c.rounds[i] || [], col = '';
      for (j = 0; j < ties.length; j++) {
        var t = ties[j], mine = (t.h === 'me' || t.a === 'me');
        col += '<div class="bk-tie' + (mine ? ' me' : '') + '">' +
          '<span class="bk-t' + (t.win && t.win === t.h ? ' w' : '') + '">' + esc(contShort(t.h)) + '</span>' +
          '<b class="bk-s">' + (t.hs === null ? '-' : t.hs) + (t.pk ? '<em>PK' + t.pk[0] + '</em>' : '') + '</b></div>' +
          '<div class="bk-tie' + (mine ? ' me' : '') + '">' +
          '<span class="bk-t' + (t.win && t.win === t.a ? ' w' : '') + '">' + esc(contShort(t.a)) + '</span>' +
          '<b class="bk-s">' + (t.as === null ? '-' : t.as) + (t.pk ? '<em>PK' + t.pk[1] + '</em>' : '') + '</b></div>';
      }
      cols += '<div class="bk-col"><div class="bk-h">' + DS.CONT_ROUNDS[i] + '<em>' + (ties.length ? ties.length + '경기' : '대기') + '</em></div>' + col + '</div>';
    }
    var hist = '', h;
    for (i = 0; i < c.history.length; i++) {
      h = c.history[i];
      hist += '<div class="row between tiny" style="padding:2px 0"><span>S' + h.season + ' · ' + (h.result || '') + '</span>' +
        '<span class="muted">' + esc(h.champion || '—') + '</span></div>';
    }
    setSheet('대륙 챔피언스 대진표',
      '<div class="bk-wrap">' + cols + '</div>' +
      '<div class="band">HISTORY<span>시즌별 성적</span></div>' + (hist || '<div class="tiny muted">아직 기록이 없습니다.</div>'));
  }

  /* ═══════════════ ⑤ 챌린지 타워 ═══════════════ */
  function towerTeam(n) {
    var fl = DS.towerOf(n);
    if (!fl) { return null; }
    var pool = DS.TEAMS.slice().sort(function (a, b) { return a.strength - b.strength; });
    var base = pool[(n * 7) % pool.length];
    return {
      id: 'tw' + n, name: '타워 ' + n + '층 · ' + base.short + ' 강화판', short: base.short + ' 강화',
      handicap: (DS.towerOf(n) && DS.towerOf(n).rule && DS.towerOf(n).rule.handicap) || 0,
      strength: fl.strength, formation: fl.formation, emblem: base.emblem, kit: base.kit
    };
  }
  function towerStar(n) {
    var v = S.v42.tower, i;
    return v.cleared[n] ? '★' : (n <= (v.best || 0) ? '★' : '☆');
  }
  function towerHTML() {
    var v = S.v42.tower, i, rows = '', fl, cl, ruleChip;
    for (i = 0; i < DS.TOWER.length; i++) {
      fl = DS.TOWER[i];
      cl = v.cleared[fl.n] ? ' done' : (fl.n === Math.min(DS.TOWER.length, (v.best || 0) + 1) ? ' next' : (fl.n <= (v.best || 0) ? '' : ' lock'));
      rows += '<div class="tw-row ' + cl + '">' +
        '<span class="tw-n">' + fl.n + '</span>' +
        '<div class="tw-id"><b>' + esc(fl.name) + '</b><span>' + esc(fl.concept) + ' · 전력 ' + effPowOf(fl) + '</span>' +
        '<em>' + esc(fl.ruleText) + '</em></div>' +
        '<span class="tw-star">' + (v.cleared[fl.n] ? '★' : (fl.n <= (v.best || 0) ? '☆' : '')) + '</span>' +
        '<button class="btn sm ' + (fl.n <= Math.min(DS.TOWER.length, (v.best || 0) + 1) ? 'primary' : 'ghost') + '" data-act="tower" data-k="' + fl.n + '"' +
        (fl.n <= Math.min(DS.TOWER.length, (v.best || 0) + 1) && S.smatchTickets > 0 ? '' : ' disabled') + '>' +
        (v.cleared[fl.n] ? '재도전' : '도전') + '</button></div>';
    }
    ruleChip = '<span class="chip">최고 ' + (v.best || 0) + '층</span><span class="chip">클리어 ' + Object.keys(v.cleared).length + '/' + DS.TOWER.length + '</span>';
    return '<div class="card dark span2"><div class="card-head"><span class="dot"></span><b style="color:#eaf6dd">챌린지 타워</b><span class="meta">무한 · ' + Object.keys(v.cleared).length + '/10</span></div>' +
      '<div class="row" style="gap:4px;margin-bottom:6px">' + ruleChip +
      '<span class="tiny" style="color:rgba(233,244,221,.55)">층마다 고유 룰 · 첫 클리어 보상(금화·MP·재료)</span></div>' +
      '<div class="tw-wrap">' + rows + '</div>' +
      '<div class="tiny" style="color:rgba(233,244,221,.5);margin-top:5px">S매치 이용권 1장을 씁니다 · 현재 보유 ' + S.smatchTickets + '장</div></div>';
  }

  /* ═══════════════ 클럽하우스 ① 전술 연구소 ═══════════════
     v106 — 가격 25~35% 인하 + 패시브는 '팀 공용 해금'→'선수 1명 전수(소모)'.
       · 전술 효과 3종(전술 카드 정밀화·숙련도 훈련법·각성 프로토콜)은 팀 단위라 그대로 해금
       · 패시브 해금 19종은 누르면 '누구에게 전수할지'를 먼저 고르고, 고른 선수 1명의
         패시브 슬롯에 바로 장착된다 — 유망주·세대교체마다 새로 달아 주는 동기
       · 옛 세이브의 팀 공용 해금(v.research['pass_x'])은 그대로 인정한다(보존) */
  function passOwnedOf(p) {
    if (!p) { return []; }
    if (!Array.isArray(p.passOwned)) { p.passOwned = []; }
    return p.passOwned;
  }
  function passOwnedCount(k) {
    var pk = String(k).replace(/^pass_/, ''), i, n = 0;
    var list = S.squad.concat((S.youth && S.youth.intake) || []);
    for (i = 0; i < list.length; i++) { if (list[i] && passOwnedOf(list[i]).indexOf(pk) >= 0) { n += 1; } }
    return n;
  }
  function researchHTML() {
    var i, rows = '', r, done, can, lastKind = '';
    for (i = 0; i < DS.RESEARCH.length; i++) {
      r = DS.RESEARCH[i];
      /* v61 — 패시브 해금 19종 · 전술 효과 3종을 구역으로 나눠 24종 시대에도 찾기 쉽게 */
      if (r.kind !== lastKind) {
        lastKind = r.kind;
        var nAll = 0, nDone = 0, j;
        for (j = 0; j < DS.RESEARCH.length; j++) {
          if (DS.RESEARCH[j].kind !== r.kind) { continue; }
          nAll += 1;
          if (S.v42.research[DS.RESEARCH[j].k]) { nDone += 1; }
          else if (DS.RESEARCH[j].kind === 'passive' && passOwnedCount(DS.RESEARCH[j].k) > 0) { nDone += 1; }
        }
        rows += '<div class="rs-head">' + (r.kind === 'passive' ? '🎖 선수 전수 패시브' : '🃏 전술 효과') +
          '<span>' + nDone + '/' + nAll + (r.kind === 'passive' ? ' (한 명이라도 보유)' : '') + '</span></div>';
      }
      done = !!(S.v42.research[r.k]);
      can = !done && S.v42.items.shard >= r.cost.shard && S.v42.items.book >= r.cost.book;
      if (DS.researchIsPersonal(r.k)) {
        var owned = passOwnedCount(r.k);
        rows += '<div class="rs-row">' +
          '<span class="rs-ico">' + r.icon + '</span>' +
          '<div class="rs-txt"><b>' + r.name.replace(' 해금', '') + (owned ? ' <i class="rs-own">' + owned + '명 보유</i>' : '') + '</b><span>' + r.desc + '</span></div>' +
          (done ? '<span class="chip lime">구버전 공용</span>' :
            '<button class="btn sm ' + (can ? 'primary' : 'ghost') + '" data-act="research" data-k="' + r.k + '"' + (can ? '' : ' disabled') + '>' +
            '🧩' + r.cost.shard + ' 📘' + r.cost.book + ' 전수</button>') +
          '</div>';
      } else {
        rows += '<div class="rs-row' + (done ? ' done' : '') + '">' +
          '<span class="rs-ico">' + r.icon + '</span>' +
          '<div class="rs-txt"><b>' + r.name + '</b><span>' + r.desc + '</span></div>' +
          (done ? '<span class="chip lime">완료</span>' :
            '<button class="btn sm ' + (can ? 'primary' : 'ghost') + '" data-act="research" data-k="' + r.k + '"' + (can ? '' : ' disabled') + '>' +
            '🧩' + r.cost.shard + ' 📘' + r.cost.book + '</button>') +
          '</div>';
      }
    }
    var batchN = researchBatchPlan().length;
    return '<div class="card span2"><div class="card-head"><b>전술 연구소</b><span class="meta">연구소 · ' + V42_ITEM_ICON.shard + ' ' + S.v42.items.shard + ' · ' + V42_ITEM_ICON.book + ' ' + S.v42.items.book + '</span></div>' +
      '<div class="tiny muted" style="margin-bottom:4px">리그·FA컵·챌린지 타워에서 모은 <b>훈련 교본·전술 조각</b>으로 연구합니다. <b>패시브는 한 번 사면 끝이 아니라, 한 선수에게 전수하는 소모성</b>입니다 — 누구에게 먼저 달아 줄지가 세대교체의 설계도입니다.</div>' +
      (batchN ? '<button class="btn sm primary wide" style="margin-bottom:5px" data-act="researchbatch">⚡ 일괄 전수 ' + batchN + '건 — 포지션 적합 선수에게 자동 배분</button>' : '') +
      rows + '</div>';
  }
  /* ═══════════════ v114 — 전술 연구소 '일괄 전수' ═══════════════
     호진님 지시(장기 밸런스): "재료가 충분할 때 '일괄 전수' 버튼".
     15시즌 실측에서 재료는 🧩139·📘251·코어12 로 넘치게 쌓였는데, 19종 패시브를 한 명씩
     대상 시트에서 골라야 해서 실제로는 0건이 소모됐다(재료가 아니라 UI 절차 때문에 미소모).
     배분 규칙은 기존 '전수 대상 시트'와 같다 — 포지션군(grp)에 맞는 선수 중
     제자리(want)·빈 슬롯·높은 OVR 순으로, 재료가 바는 만큼만. */
  function researchBatchPlan() {
    var v = ensureV42(), i, j, r, ps, plan = [], used = {};
    var shard = v.items.shard, book = v.items.book;
    var players = S.squad.slice().sort(function (a, b) { return DS.ratingOf(b) - DS.ratingOf(a); });
    var yth = (S.youth && S.youth.intake) || [];
    for (i = 0; i < yth.length; i++) { if (yth[i]) { players.push(yth[i]); } }
    for (i = 0; i < DS.RESEARCH.length; i++) {
      r = DS.RESEARCH[i];
      if (r.kind !== 'passive') { continue; }
      if (v.research[r.k]) { continue; }                 /* 옛 세이브의 공용 해금은 그대로 */
      if (passOwnedCount(r.k) > 0) { continue; }          /* 이미 누군가 보유 → 일괄 대상에서 제외(눌리 두 번 방지) */
      ps = DS.passiveOf(String(r.k).replace(/^pass_/, ''));
      if (!ps) { continue; }
      if (shard < r.cost.shard || book < r.cost.book) { continue; }
      var best = null, bestScore = -1;
      for (j = 0; j < players.length; j++) {
        var p = players[j];
        ensureV42Player(p);
        if (passOwnedOf(p).indexOf(String(r.k).replace(/^pass_/, '')) >= 0) { continue; }
        var g = DS.posGroup(p.pos), grp = ps.grp || ['all'];
        if (grp.indexOf('all') < 0 && grp.indexOf(g) < 0) { continue; }
        var score = DS.ratingOf(p);
        if (ps.want && ps.want.indexOf(p.pos) >= 0) { score += 12; }
        if (!p.pass[0] || !p.pass[1]) { score += 6; }
        if (score > bestScore) { bestScore = score; best = p; }
      }
      if (!best) { continue; }
      shard -= r.cost.shard; book -= r.cost.book;
      plan.push({ k: r.k, id: best.id, name: best.name, pname: ps.name, shard: r.cost.shard, book: r.cost.book });
    }
    return plan;
  }
  function doResearchBatch() {
    var plan = researchBatchPlan(), v = ensureV42(), i, done = 0;
    if (!plan.length) { toast('일괄 전수할 패시브가 없습니다 (재료 부족 또는 이미 전수 완료).'); return 0; }
    for (i = 0; i < plan.length; i++) {
      var it = plan[i];
      if (v.items.shard < it.shard || v.items.book < it.book) { break; }
      var p = byId(it.id) || youthById(it.id);
      if (!p) { continue; }
      var pk = String(it.k).replace(/^pass_/, '');
      v.items.shard -= it.shard; v.items.book -= it.book;
      ensureV42Player(p);
      if (passOwnedOf(p).indexOf(pk) < 0) { p.passOwned.push(pk); }
      var slot = !p.pass[0] ? 0 : (!p.pass[1] ? 1 : 0);
      p.pass[slot] = { k: pk, lv: 1 };
      S.log.push('S' + S.season + ' 전술 연구소 일괄 전수 — ' + p.name + ' [' + it.pname + ']');
      done += 1;
    }
    save();
    closeModal();
    renderClub();
    toast('일괄 전수 ' + done + '건 완료');
    return done;
  }
  function doResearch(k) {
    var r = DS.researchOf(k), v = ensureV42();
    if (!r) { return; }
    if (v.research[r.k]) { toast('이미 연구를 마쳤습니다.'); return; }
    if (v.items.shard < r.cost.shard || v.items.book < r.cost.book) { toast('재료가 부족합니다.'); return; }
    if (DS.researchIsPersonal(r.k)) { researchTargetSheet(k); return; }
    v.items.shard -= r.cost.shard;
    v.items.book -= r.cost.book;
    v.research[r.k] = 1;
    S.log.push('S' + S.season + ' 전술 연구소 — ' + r.name);
    save();
    renderClub();
    toast('[연구 완료] ' + r.name);
  }
  /* ═══════════════ v106 — 전수 대상 선택 → 그 선수 1명에게 장착 ═══════════════ */
  function researchTargetSheet(k) {
    /* 연구 키는 'pass_' + 패시브 키 (예: pass_longshot → longshot) */
    var r = DS.researchOf(k), i, rows = '', p, allPr = DS.passiveOf(String(k).replace(/^pass_/, ''));
    if (!r) { return; }
    var list = S.squad.slice().sort(function (a, b) { return DS.ratingOf(b) - DS.ratingOf(a); });
    var yth = (S.youth && S.youth.intake) || [];
    function rowHTML(p0, isYouth) {
      ensureV42Player(p0);
      var s0 = p0.pass[0], s1 = p0.pass[1];
      var t0 = s0 ? (DS.passiveOf(s0.k) || { name: s0.k }).name : '—';
      var t1 = s1 ? (DS.passiveOf(s1.k) || { name: s1.k }).name : '—';
      var own = passOwnedOf(p0).indexOf(String(k).replace(/^pass_/, '')) >= 0;
      return '<div class="rs-row">' +
        '<span class="rs-ico">' + DS.posGroup(p0.pos) + '</span>' +
        '<div class="rs-txt"><b>' + tierDot(p0) + ' ' + esc(shortName(p0.name)) + ' <i class="rs-own">' + p0.pos + ' · OVR ' + DS.ratingOf(p0) + '</i>' + (isYouth ? ' <i class="rs-own">유소년</i>' : '') + '</b>' +
        '<span>슬롯 ' + t0 + ' / ' + t1 + (own ? ' · 이미 보유' : '') + '</span></div>' +
        '<button class="btn sm ' + (own ? 'ghost' : 'primary') + '" data-act="researchpass" data-k="' + k + '" data-id="' + p0.id + '"' + (own ? ' disabled' : '') + '>' + (own ? '보유' : '전수') + '</button></div>';
    }
    for (i = 0; i < list.length; i++) { rows += rowHTML(list[i], false); }
    for (i = 0; i < yth.length; i++) { if (yth[i]) { rows += rowHTML(yth[i], true); } }
    setSheet('전수 대상 선택 · ' + esc(allPr ? allPr.name : r.name),
      '<div class="tiny muted" style="margin-bottom:6px">🧩' + r.cost.shard + ' 📘' + r.cost.book + ' 을 쓰고 <b>한 선수만</b> 이 패시브를 갖습니다. 빈 슬롯이 있으면 거기로, 둘 다 찼으면 <b>슬롯 1</b>을 교체합니다(교체된 패시브는 그 선수의 보유 목록에 남아 다시 달 수 있습니다).</div>' + rows);
  }
  function doResearchPass(id, k) {
    var r = DS.researchOf(k), v = ensureV42();
    var p = byId(id) || youthById(id);
    var pk = String(k).replace(/^pass_/, '');
    var ps = DS.passiveOf(pk);
    if (!r || !p || !ps) { return; }
    if (passOwnedOf(p).indexOf(pk) >= 0) { toast('이미 이 패시브를 가진 선수입니다.'); return; }
    if (v.items.shard < r.cost.shard || v.items.book < r.cost.book) { toast('재료가 부족합니다.'); return; }
    v.items.shard -= r.cost.shard;
    v.items.book -= r.cost.book;
    ensureV42Player(p);
    if (passOwnedOf(p).indexOf(pk) < 0) { p.passOwned.push(pk); }
    var slot = !p.pass[0] ? 0 : (!p.pass[1] ? 1 : 0);
    var replaced = p.pass[slot] ? (DS.passiveOf(p.pass[slot].k) || { name: '' }).name : '';
    p.pass[slot] = { k: pk, lv: 1 };
    S.log.push('S' + S.season + ' 전술 연구소 전수 — ' + p.name + ' [' + ps.name + ']' + (replaced ? ' (교체: ' + replaced + ')' : ''));
    save();
    closeModal();
    renderClub();
    toast('[' + ps.name + '] → ' + p.name + ' 전수 완료' + (replaced ? ' · 슬롯 1 교체(' + replaced + ')' : ''));
  }

  /* ═══════════════ 클럽하우스 ② 스폰서 계약 · 매치데이 ═══════════════ */
  function dealHTML() {
    var v = ensureV42(), cur = v.deal && v.deal.key ? DS.sponsorDealOf(v.deal.key) : null;
    var i, rows = '', d, on, locked;
    for (i = 0; i < DS.SPONSOR_DEALS.length; i++) {
      d = DS.SPONSOR_DEALS[i];
      on = cur && cur.k === d.k;
      locked = (d.k === 'gate' && repTier().lv < 2);
      rows += '<button class="deal-card' + (on ? ' on' : '') + (locked ? ' locked' : '') + '" data-act="deal" data-k="' + d.k + '"' +
        (on || locked ? ' disabled' : '') + '>' +
        '<span class="dc-ico" style="color:' + d.color + '">' + d.icon + '</span>' +
        '<span class="dc-txt"><b>' + d.name + '</b><span>' + d.fx + '</span></span>' +
        '<span class="dc-state">' + (on ? '계약중' : (locked ? '🔒 지역 강호' : '계약')) + '</span></button>';
    }
    var tier = repTier();
    return '<div class="card"><div class="card-head"><b>스폰서 계약</b><span class="meta">계약 · 시즌 ' + S.season + '</span></div>' +
      '<div class="tiny muted" style="margin-bottom:4px">시즌마다 1곳과 계약합니다. 경기 수익은 <b>스폰서 + 홈구장·상업 시설 + 명성</b>이 함께 계산됩니다.</div>' +
      rows +
      '<div class="mday-row"><span>🏟 매치데이 누적 <b>' + fmt(v.mday.revenue) + '</b> (' + v.mday.matches + '회)</span>' +
      '<span class="chip">명성 ' + tier.name + '</span></div></div>';
  }
  function pickDeal(k) {
    var v = ensureV42(), d = DS.sponsorDealOf(k);
    if (!d) { return; }
    if (d.k === 'gate' && repTier().lv < 2) { toast('관중 수익형은 구단 명성 [지역 강호] 이상부터 계약할 수 있습니다.'); return; }
    v.deal.key = k;
    v.deal.season = S.season;
    save();
    renderClub();
    toast('[스폰서 계약] ' + d.name + ' — ' + d.fx);
  }

  /* ═══════════════ 클럽하우스 ③ 1:1 멘토링 ═══════════════ */
  function mentorPairsHTML() {
    var v = ensureV42(), m = v.mentor, html = '', i;
    var mentors = [], pupils = [];
    for (i = 0; i < coachesNow().length; i++) { mentors.push({ id: coachesNow()[i].id, name: coachesNow()[i].name, pos: coachesNow()[i].pos, kind: 'coach' }); }
    for (i = 0; i < S.squad.length; i++) {
      var p = S.squad[i];
      if ((p.age || 0) >= 30 && (p.years || 0) >= 2) { mentors.push({ id: p.id, name: p.name, pos: p.pos, kind: 'player' }); }
    }
    var y = S.youth ? S.youth.intake : [];
    for (i = 0; i < y.length; i++) { pupils.push({ id: y[i].id, name: y[i].name, pos: y[i].pos, age: y[i].age }); }
    for (i = 0; i < S.squad.length; i++) {
      if ((S.squad[i].age || 0) <= 21) { pupils.push({ id: S.squad[i].id, name: S.squad[i].name, pos: S.squad[i].pos, age: S.squad[i].age }); }
    }
    var mName = '', pName = '';
    if (m) {
      for (i = 0; i < mentors.length; i++) { if (mentors[i].id === m.mId) { mName = mentors[i].name; } }
      var pp = byId(m.pId) || youthById(m.pId);
      pName = pp ? pp.name : '—';
    }
    html += '<div class="card"><div class="card-head"><b>1:1 멘토링</b><span class="meta">멘토링</span></div>';
    if (m) {
      var done = Math.max(0, Math.min(m.rounds, S.round - m.start));
      html += '<div class="row between"><span class="chip lime">' + esc(mName || '멘토') + ' → ' + esc(pName) + '</span>' +
        '<span class="chip">' + done + '/' + m.rounds + '라운드</span></div>' +
        '<div class="bar" style="margin:5px 0"><i style="width:' + Math.round(done / m.rounds * 100) + '%"></i></div>' +
        '<div class="tiny muted">완료되면 멘토의 ' + (m.transferKind === 'lock' ? '라커룸 성향' : '패시브 스킬') + '을(를) 유망주에게 전수합니다.</div>' +
        '<button class="btn ghost sm wide" style="margin-top:6px" data-act="mentorclear">멘토링 해제</button>';
    } else {
      html += '<div class="tiny muted">레전드 코치 또는 30세 이상 베테랑을 <b>유망주·21세 이하 선수</b>와 1:1로 짝지으면, 4라운드 뒤 멘토의 패시브(없으면 라커룸 성향)를 전수합니다.</div>' +
        '<button class="btn primary sm wide" style="margin-top:6px" data-act="mentoropen" ' + (mentors.length && pupils.length ? '' : 'disabled') + '>멘토·유망주 짝짓기</button>';
    }
    html += '</div>';
    return html;
  }
  function mentorPickModal() {
    ensureYouth();
    var i, mentors = [], pupils = [], mh = '', ph = '';
    for (i = 0; i < coachesNow().length; i++) {
      mentors.push({ id: coachesNow()[i].id, name: coachesNow()[i].name, pos: coachesNow()[i].pos, tag: '코치' });
    }
    for (i = 0; i < S.squad.length; i++) {
      if ((S.squad[i].age || 0) >= 30) { mentors.push({ id: S.squad[i].id, name: S.squad[i].name, pos: S.squad[i].pos, tag: S.squad[i].age + '세' }); }
    }
    var y = S.youth ? S.youth.intake : [];
    for (i = 0; i < y.length; i++) { pupils.push({ id: y[i].id, name: y[i].name, pos: y[i].pos, tag: '유소년' }); }
    for (i = 0; i < S.squad.length; i++) {
      if ((S.squad[i].age || 0) <= 21) { pupils.push({ id: S.squad[i].id, name: S.squad[i].name, pos: S.squad[i].pos, tag: S.squad[i].age + '세' }); }
    }
    for (i = 0; i < mentors.length; i++) {
      mh += '<button class="pick-row" data-act="mentorset" data-side="m" data-id="' + mentors[i].id + '">' +
        '<span class="chip">' + mentors[i].pos + '</span><b>' + esc(mentors[i].name) + '</b><em>' + mentors[i].tag + '</em></button>';
    }
    for (i = 0; i < pupils.length; i++) {
      ph += '<button class="pick-row" data-act="mentorset" data-side="p" data-id="' + pupils[i].id + '">' +
        '<span class="chip">' + pupils[i].pos + '</span><b>' + esc(pupils[i].name) + '</b><em>' + pupils[i].tag + '</em></button>';
    }
    setSheet('1:1 멘토링 짝짓기',
      '<div class="band">멘토링<span>레전드 코치 · 베테랑</span></div>' + (mh || '<div class="tiny muted">멘토가 없습니다.</div>') +
      '<div class="band">PUPIL<span>유망주 · 21세 이하</span></div>' + (ph || '<div class="tiny muted">대상이 없습니다.</div>') +
      '<div class="tiny muted" style="margin-top:8px">멘토를 먼저 누르고, 이어서 대상 선수를 누르면 짝이 됩니다.</div>');
    mentorSel = { mId: null, pId: null };
  }
  var mentorSel = { mId: null, pId: null };
  function setMentor(side, id) {
    if (!mentorSel) { mentorSel = { mId: null, pId: null }; }
    if (side === 'm') { mentorSel.mId = id; } else { mentorSel.pId = id; }
    if (mentorSel.mId && mentorSel.pId) {
      var m = ensureV42(), coop = null, i;
      for (i = 0; i < coachesNow().length; i++) { if (coachesNow()[i].id === mentorSel.mId) { coop = coachesNow()[i]; } }
      var mentorP = coop ? null : byId(mentorSel.mId);
      var transferKind = 'lock';
      if (coop && coop.passive) { transferKind = 'pass'; }
      else if (mentorP && mentorP.pass && mentorP.pass[0]) { transferKind = 'pass'; }
      m.mentor = {
        mId: mentorSel.mId, pId: mentorSel.pId, mKind: coop ? 'coach' : 'player',
        passive: coop ? coop.passive : (mentorP && mentorP.pass[0] ? mentorP.pass[0].k : null),
        lock: coop ? coop.lock : (mentorP ? mentorP.lock : null),
        transferKind: transferKind, start: S.round, rounds: 4, season: S.season
      };
      save();
      closeModal();
      renderClub();
      toast('멘토링 시작 — 4라운드 뒤 ' + (transferKind === 'pass' ? '패시브' : '성향') + '을 전수합니다');
    } else {
      toast((side === 'm' ? '대상 선수를' : '멘토를') + ' 이어서 선택하세요');
    }
  }
  function mentorTick() {
    var v = ensureV42(), m = v.mentor;
    if (!m) { return null; }
    if (S.round - m.start < m.rounds) { return null; }
    var pupil = byId(m.pId) || youthById(m.pId);
    if (!pupil) { v.mentor = null; return null; }
    ensureV42Player(pupil);
    var msg = '';
    if (m.transferKind === 'pass' && m.passive) {
      /* 빈 슬롯이 있으면 장착, 없으면 2번 슬롯 교체 */
      var slot = pupil.pass[0] ? (pupil.pass[1] ? 1 : 1) : 0;
      /* v61 — 골키퍼 전용 패시브는 GK 유망주에게만 전수한다 */
      var mps = DS.passiveOf(m.passive);
      if (mps && mps.gk && pupil.pos !== 'GK') {
        msg = DS.lockOf(pupil.lock) ? DS.lockOf(pupil.lock).name + ' 성향 유지' : '전수 보류(GK 전용)';
      } else {
        pupil.pass[slot] = { k: m.passive, lv: Math.max(1, pupil.pass[slot] ? pupil.pass[slot].lv : 1) };
        msg = (mps ? mps.name : m.passive) + ' 전수';
      }
    } else {
      var mentorP = byId(m.mId);
      var lock = m.lock || (mentorP ? mentorP.lock : null);
      if (lock) { pupil.lock = lock; msg = DS.lockOf(lock).name + ' 성향 전수'; }
    }
    S.log.push('S' + S.season + ' 멘토링 완료 — ' + pupil.name + ' · ' + msg);
    toast('[멘토링 완료] ' + pupil.name + ' · ' + msg);
    v.mentor = null;
    return { pupil: pupil.name, msg: msg };
  }

  /* ═══════════════ 클럽하우스 ④ 유소년 스카우트 오디션 ═══════════════ */
  function auditionRoll(force) {
    var v = ensureV42(), a = v.audition;
    if (!force && a.round === S.round) { return a; }
    var i, cands = [], used = {}, base;
    for (i = 0; i < 3; i++) {
      var p = DS.makeYouthProspect({});
      /* 오디션은 조금 더 특별하다: 잠재 +2, 고유 성향·주발·숨은 힌트 */
      p.pot = clamp(p.pot + 2 + Math.floor(Math.random() * 2), 70, 94);
      p.rarity = DS.youthRarityForPot(p.pot);
      p.potTier = DS.youthPotTier(p.pot).key;
      var hintRoll = Math.random();
      p.hint = hintRoll > 0.78 ? 'hidden' : (hintRoll > 0.42 ? 'mid' : 'low');
      p.hintText = p.hint === 'hidden' ? '숨은 잠재력이 매우 큽니다' : (p.hint === 'mid' ? '잠재력이 준수합니다' : '성실한 유형입니다');
      p.pass = [null, null];
      p.awaken = 0;
      if (used[p.pic]) { p.pic = DS.nextFreePic(cands, p.pos); }
      used[p.pic] = 1;
      cands.push(p);
    }
    a.round = S.round;
    a.cands = cands;
    a.picked = null;
    return a;
  }
  function auditionHTML() {
    var v = ensureV42(), a = v.audition, i, cards = '', due = (S.round > 0 && S.round % 5 === 0);
    if (a.picked) {
      return '<div class="card"><div class="card-head"><b>유소년 스카우트 오디션</b><span class="meta">오디션</span></div>' +
        '<div class="tiny muted">이번 오디션은 <b>' + esc(a.picked.name || '선수') + '</b>를 아카데미로 데려왔습니다. 다음 오디션은 5라운드 뒤에 열립니다.</div></div>';
    }
    if (!a.cands || !a.cands.length) {
      return '<div class="card"><div class="card-head"><b>유소년 스카우트 오디션</b><span class="meta">오디션</span></div>' +
        '<div class="tiny muted">5라운드마다 특수 유망주 3명이 오디션을 봅니다. 지금 ' + (due ? '오디션을 열 수 있습니다' : '다음 오디션까지 ' + (5 - (S.round % 5)) + '라운드') + '.</div>' +
        '<button class="btn ' + (due ? 'primary' : 'ghost') + ' sm wide" style="margin-top:6px" data-act="auditionroll"' + (due ? '' : ' disabled') + '>오디션 열기</button></div>';
    }
    for (i = 0; i < a.cands.length; i++) {
      var p = a.cands[i];
      cards += '<div class="aud-row">' +
        '<span class="minihead" style="width:34px;height:34px"><img src="' + DS.Art.headSrc(p) + '"></span>' +
        '<div class="aud-id"><b>' + esc(p.name) + ' <i class="chip">' + DS.youthPotTier(p.pot).name + '</i></b>' +
        '<span>' + p.pos + ' · ' + p.age + '세 · ' + p.foot + '발 · 성향 <b style="color:' + DS.lockOf(p.lock).color + '">' + DS.lockOf(p.lock).name + '</b></span>' +
        '<em>' + p.hintText + '</em></div>' +
        '<button class="btn sm primary" data-act="auditionpick" data-id="' + p.id + '">지명</button></div>';
    }
    return '<div class="card"><div class="card-head"><b>유소년 스카우트 오디션</b><span class="meta">' + (a.cands.length) + '명 · 1명 지명</span></div>' +
      '<div class="tiny muted" style="margin-bottom:4px">숨은 잠재력 힌트 · 고유 성향 · 주발을 보고 1명을 고르세요.</div>' +
      cards + '</div>';
  }
  function pickAudition(id) {
    var v = ensureV42(), a = v.audition, i, sel = null, y;
    for (i = 0; i < a.cands.length; i++) { if (a.cands[i].id === id) { sel = a.cands[i]; } }
    if (!sel) { return; }
    y = ensureYouth();
    if (y.intake.length >= 5) { toast('아카데미 정원(5명)이 가득 찼습니다 — 1군 승격이나 매각으로 자리를 비워 주세요.'); return; }
    y.intake.push(sel);
    a.picked = { id: sel.id, name: sel.name, pos: sel.pos, pot: sel.pot };
    a.cands = [];
    /* v46 — 오디션으로 영입한 유망주도 바로 U-18 2군 출전 등록 */
    autoReserveProspects([sel], '오디션 영입');
    S.log.push('S' + S.season + ' 유소년 오디션 — ' + sel.name + ' 지명 (잠재 ' + DS.potOf(sel) + ')');
    save();
    renderClub();
    toast('오디션 지명 — ' + sel.name + ' 아카데미 입단');
  }

  /* ═══════════════ ③ 감독 스킬트리 UI · 포메이션 숙련도 ═══════════════ */
  function skillTreeHTML() {
    var b, i, n, cols = '';
    var branches = DS.V107 ? DS.V107.tree(mgr().tacticStyle) : DS.MGR_SKILLS;
    var ms = DS.V107 ? DS.V107.mpState(S) : { earned: 0, cap: 0 };
    for (b = 0; b < branches.length; b++) {
      var br = branches[b], rows = '', allOwn = true;
      for (i = 0; i < br.nodes.length; i++) {
        n = br.nodes[i];
        var own = skillOwned(n.k), can = skillCanBuy(n), lockReq = n.req && !skillOwned(n.req);
        if (!own) { allOwn = false; }
        var gate = DS.V107 ? DS.V107.nodeGate(n, S.season, !!br.style) : { ok: true, why: '' };
        var label = own ? '' : (!gate.ok ? '🔒 ' + gate.why : (lockReq ? '🔒 선행' : n.cost + ' MP'));
        rows += '<div class="sk-row' + (own ? ' own' : '') + '">' +
          '<div class="sk-txt"><b>' + n.name + '</b><span>' + n.desc + '</span></div>' +
          (own ? '<span class="chip lime">습득</span>' :
            '<button class="btn sm ' + (can ? 'primary' : 'ghost') + '" data-act="skillbuy" data-k="' + n.k + '"' + (can ? '' : ' disabled') + '>' +
            label + '</button>') +
          '</div>';
      }
      cols += '<div class="sk-branch' + (br.style ? ' style-br' : '') + '" style="--bc:' + br.color + '">' +
        '<div class="sk-h">' + br.icon + ' ' + br.name + (br.style ? '<em class="sk-tag">전용</em>' : '') + '</div>' + rows +
        (allOwn ? '<div class="tiny muted">계열 완성 ✓</div>' : '') + '</div>';
    }
    setSheet('감독 스킬트리 · MP ' + mpNow(),
      '<div class="tiny muted" style="margin-bottom:6px">경기·트로피·시즌 결산으로 <b>감독 포인트(MP)</b>를 얻습니다. ' +
      '이번 시즌 적립 <b>' + ms.earned + '/' + ms.cap + '</b> — 시즌이 깊어질수록 상한이 늘고, ' +
      '1~4단은 <b>시즌 ' + (DS.V107 ? DS.V107.NODE_SEASON.join('·') : '') + '</b>, 다섯 번째 계열은 <b>시즌 ' +
      (DS.V107 ? DS.V107.STYLE_SEASON.join('·') : '') + '</b>에 열립니다. 다섯 번째 계열은 지금 감독(' + esc(mgr().name) + ')의 전술 성향 전용입니다.</div>' +
      '<div class="sk-grid">' + cols + '</div>' + mpSurplusHTML());
  }
  function formationLvHTML() {
    var f = S.formation, lv = formLvOf(f), xp = formXpOf(f);
    var need = lv >= 5 ? 0 : DS.formXpNeed(lv);
    var pct = lv >= 5 ? 100 : Math.round((xp - DS.formXpNeed(lv - 1)) / Math.max(1, need - DS.formXpNeed(lv - 1)) * 100);
    return '<div class="form-lv">' +
      '<div class="row between"><span class="tiny muted">' + f + ' 숙련도</span><span class="chip lime">Lv.' + lv + ' / 5</span></div>' +
      '<div class="bar" style="margin:4px 0"><i style="width:' + clamp(pct, 0, 100) + '%"></i></div>' +
      '<div class="tiny muted">실제 경기에서 이 포메이션을 쓸수록 조직력·패스 보너스가 쌓입니다' + (lv >= 5 ? ' · 최고 숙련' : ' · 다음 레벨까지 ' + Math.max(0, Math.round(need - xp)) + 'xp') + '</div>' +
      '</div>';
  }

  /* ═══════════════ 매치 연동 페이로드 · 보상 ═══════════════ */
  /* v44 — 초반 모멘텀 기본값 (QA 하네스는 global.__V44_BASE_MOM 으로 비교 측정) */
  function v44BaseMomentum() {
    if (global.__V44_BASE_MOM != null && isFinite(global.__V44_BASE_MOM)) { return global.__V44_BASE_MOM; }
    /* v113 — 킥오프 시작 모멘텀 18 → 40 (호진님: "첫 카드까지 너무 오래 기다린다")
       카드 코스트는 그대로라 바뀌는 것은 '첫 카드까지 걸리는 시간' 하나다(전투력·밸런스 무변경). */
    return 40;
  }

  function v42MatchPayload(kind, prep) {
    var v = ensureV42(), sf = skillFx();
    var out = {
      formLv: formLvOf(S.formation),
      cardBoost: v.research.cardboost ? 0.12 : 0,
      cardCost: sf.cardCost || 0,
      momStart: sf.momStart || 0,
      startCond: sf.startCond || 0,
      mgrAcc: sf.acc || 0, mgrShotProb: sf.shotProb || 0, mgrSetpiece: sf.setpiece || 0, mgrBoxXg: sf.boxXg || 0,
      mgrDef: sf.def || 0, mgrPress: sf.press || 0, oppXgCut: sf.oppXg || 0, oppAccCut: sf.oppAcc || 0,
      medical: Math.min(0.08, facLv('medical') * 0.006),
      handicap: 0, rule: null, floor: 0, kind: kind
    };
    /* v107 — 감독×전술×선발 성향 시너지 · 비서 서브 · 구장 프레스티지를 계수에 더한다.
       (새 계산은 모두 '기존 페이로드에 더하기'만 한다 — v106 밸런스 값을 건드리지 않는다) */
    if (DS.V107) {
      var synFx = DS.V107.synFx(synNow());
      out.mgrAcc += synFx.acc; out.mgrShotProb += synFx.shotProb; out.mgrSetpiece += synFx.setpiece;
      out.mgrBoxXg += synFx.boxXg; out.mgrDef += synFx.def; out.mgrPress += synFx.press;
      out.oppXgCut += synFx.oppXg; out.oppAccCut += synFx.oppAcc;
      out.cardCost += synFx.cardCost; out.momStart += synFx.momStart;
      out.cardCost += secSubV('card');
      out.oppXgCut += secSubV('oppxg');
      var prf = prestigeNow();
      out.startCond += prf.startCond || 0;
      out.v107syn = synNow().map(function (x) { return x.k; });
    }
    if (kind === 'tower' && prep && prep.towerFloor) {
      var fl = DS.towerOf(prep.towerFloor);
      if (fl) {
        out.rule = fl.rule;
        out.floor = fl.n;
        out.handicap = fl.rule.handicap || 0;
      }
    }
    /* v60 — 특수 룰 시즌: 선발이 테마 룰을 못 지키면 그 경기는 xG -8% · 패스 오차 +5% */
    if (kind === 'league') {
      var lgCur = lgRuleCurrent();
      if (lgCur) {
        out.ruleKey = lgCur.key;
        if (!lgRuleLineupOk()) {
          var pen = DS.rulePenalty(false);
          out.rule = out.rule || pen;
          out.ruleTag = '특수 룰 위반 · ' + lgCur.def.name;
        }
      }
    }
    return out;
  }

  /* 경기 수익 — 스폰서 계약 + 홈 매치데이 (시설·명성 배율) */
  function v42Income(kind, meta, win) {
    var v = ensureV42(), out = { money: 0, mday: 0, sponsor: 0, items: {} };
    if (!v) { return out; }
    var tier = repTier(), shop = facLv('shop'), fan = facLv('fanclub');
    var deal = (v.deal && v.deal.key) ? DS.sponsorDealOf(v.deal.key) : null;
    var home = !(meta && meta.venueHome === false);
    var competitive = (kind === 'league' || kind === 'cup' || kind === 'cont' || kind === 'tower');
    if (deal && deal.k === 'win' && win) {
      out.sponsor = Math.round((900 + tier.lv * 300 + shop * 45) * (1 + fan * 0.02));
    }
    if (competitive && home) {
      var base = 1400 + shop * 130 + tier.lv * 260;
      if (deal && deal.k === 'gate') { base = Math.round(base * 1.55); }
      out.mday = Math.round(base * (1 + fan * 0.015));
      v.mday.matches += 1;
      v.mday.revenue += out.mday;
    }
    if (deal && deal.k === 'youth') { out.items.book = 1; }
    out.money = out.sponsor + out.mday;
    /* v107 — 비서 서브(경기 수입·스폰서) + 구장 프레스티지(매치데이·스폰서) */
    if (DS.V107) {
      var pf = prestigeNow();
      var addIn = secSubV('income'), addSp = secSubV('sponsor');
      if (out.mday) { out.mday = Math.round(out.mday * (1 + addIn + (pf.mday || 0))); }
      if (out.sponsor) { out.sponsor = Math.round(out.sponsor * (1 + addSp + (pf.sponsor || 0))); }
      out.money = out.sponsor + out.mday;
    }
    return out;
  }

  function towerClear(n, win) {
    var v = ensureV42(), out = { floor: n, cleared: false, first: false, reward: null, repeat: null };
    var fl = DS.towerOf(n);
    if (!fl) { return out; }
    v.tower.tries += 1;
    if (!win) { return out; }
    out.cleared = true;
    if (!v.tower.cleared[n]) {
      v.tower.cleared[n] = 1;
      out.first = true;
      out.reward = fl.reward;
      S.money += fl.reward.money;
      addMp(fl.reward.mp, '챌린지 타워 ' + fl.n + '층');
      addItems({ book: fl.reward.book, shard: fl.reward.shard, core: fl.reward.core });
      repAdd(4 + n * 2, '타워 ' + n + '층 클리어');
      v.tower.best = Math.max(v.tower.best || 0, n);
      v.tower.floor = Math.min(DS.TOWER.length, n + 1);
      S.log.push('S' + S.season + ' 챌린지 타워 ' + n + '층 첫 클리어 — ' + fmt(fl.reward.money) + ' · MP ' + fl.reward.mp);
    } else {
      /* v43 — 반복 클리어 보상. 첫 클리어 뒤에는 재료가 끊겨 각성 코어가 0에 묶였다.
         5층부터 각성 코어 1개, 그 아래는 전술 조각 1개 + 금화 300을 준다(이용권 1장 소모). */
      var rw = { money: 300, shard: 1, core: n >= 5 ? 1 : 0 };
      out.repeat = rw;
      S.money += rw.money;
      addItems({ shard: rw.shard, core: rw.core }, '');
      S.log.push('S' + S.season + ' 챌린지 타워 ' + n + '층 반복 클리어 — 조각 ' + rw.shard + (rw.core ? ' · 코어 ' + rw.core : ''));
    }
    return out;
  }

  function v42After(kind, gf, ga, win, draw, meta) {
    var v = ensureV42(), sf = skillFx();
    var out = { rep: 0, mp: 0, items: {}, formXp: 0, tower: null, mentor: null, audition: false, cont: null };
    if (kind === 'league') {
      out.rep = win ? 2 : (draw ? 1 : 0);
      out.mp = win ? 2 : (draw ? 1 : 0);
      if (win) { out.items.book = 1; }
      var mult = (v.research.formxp ? 1.5 : 1) * (1 + facLv('training') * 0.03);
      out.formXp = Math.round((10 + (win ? 10 : 0)) * mult) / 10;
      formXpAdd(S.formation, out.formXp);
      out.mentor = mentorTick();
      if (S.round > 0 && S.round % 5 === 0 && v.audition.round !== S.round) {
        auditionRoll(true);
        out.audition = true;
        S.log.push('S' + S.season + ' R' + S.round + ' 유소년 스카우트 오디션 개최 — 클럽 > 유소년');
      }
    } else if (kind === 'cup') {
      out.mp = win ? 3 : 1;
      if (win) { out.items.shard = 1; }
      /* v43 — FA컵 4강·결승 승리는 각성 코어 1 */
      if (win && S.cup && S.cup.last && S.cup.last.idx >= 3) { out.items.core = (out.items.core || 0) + 1; }
    } else if (kind === 'cont') {
      out.mp = win ? 4 : 2;
      if (win) { out.items.shard = 2; }
      /* v43 — 대륙 4강·결승 승리는 각성 코어 1 */
      if (win && S.v42.cont && S.v42.cont.last && S.v42.cont.last.idx >= 2) { out.items.core = (out.items.core || 0) + 1; }
    } else if (kind === 'tower') {
      out.tower = towerClear((meta && (meta.floor || meta.towerFloor)) || 0, win);
    } else if (kind === 'smatch') {
      if (win) { out.rep = 1; out.items.shard = 1; }
      out.mp = win ? 1 : 0;
    }
    if (out.rep) { repAdd(out.rep, V42_KIND_NAME[kind] || kind); }
    if (out.mp) { addMp(out.mp, '경기 보상'); }
    addItems(out.items, '');
    return out;
  }

  /* ═══════════════ 클럽 탭 (서브탭 4개) ═══════════════ */
  /* v106 — 기본 스폰서 카드는 없앴다. 경기 수입 안내는 시즌 스폰서 계약 카드(dealHTML)가 맡는다. */

  function renderClub(hubSub) {
    var box = document.getElementById('screen-club');
    if (!box) { return; }
    /* v42 — 서브탭으로 유소년 카드가 접혀 있어도 아카데미는 시즌마다 3명이 채워져야 한다 */
    ensureYouth();
    /* v114 — 클럽 탭은 '구단 캠퍼스'(건물 진입형 허브)로 그린다.
       hubSub 가 들어오면 화면 대신 그 건물 안 본문(HTML 문자열)을 돌려준다. */
    if (!hubSub && DS.Hub && DS.Hub.on('club')) {
      box.innerHTML = DS.Hub.clubScreen();
      paintEmblems(box);
      DS.Hub.afterScreen('club');
      return;
    }
    var i, tp = trainSel.playerId ? byId(trainSel.playerId) : starters()[0];
    if (!tp) { tp = starters()[0] || null; }
    if (tp) { trainSel.playerId = tp.id; }
    var menuHTML = '', m, on;
    /* v106 — 특훈 코스: 5개 코스 중 1개를 고르면 무엇이 오르는지 버튼 안에 그대로 적혀 있다 */
    for (i = 0; i < DS.TRAIN_COURSES.length; i++) {
      m = DS.TRAIN_COURSES[i];
      on = trainSel.course === m.key;
      var fitP = tp && m.fit && m.fit.indexOf(tp.pos) >= 0;
      var blocked = !!(m.gkOnly && tp && tp.pos !== 'GK');
      menuHTML += '<button class="tcourse' + (on ? ' on' : '') + (blocked ? ' lock' : '') + '" data-act="traincourse" data-k="' + m.key + '"' +
        (blocked ? ' disabled aria-disabled="true"' : '') + '>' +
        '<span class="tc-ic" style="color:' + m.color + '">' + m.icon + '</span>' +
        '<span class="tc-tx"><b>' + m.name + (fitP ? ' <i class="tc-fit">적합</i>' : '') + (blocked ? ' <i class="tc-fit no">GK 전용</i>' : '') + '</b>' +
        '<em>' + m.desc + '</em></span></button>';
    }
    var course = trainSel.course ? DS.trainCourseOf(trainSel.course) : null;
    var trainCost = tp ? Math.round((300 + tp.level * 120) * (1 - Math.min(0.4, skillFx().trainCost)) * ((course && course.costK) || 1)) : 0;

    var st = starters(), roleHTML = '', roleWait = 0, roleWaitHTML = '';
    for (i = 0; i < st.length; i++) {
      var r = DS.roleOf(st[i].role);
      var canEvo = canEvolve(st[i]), needLv = evoNeed(st[i]);
      if (!canEvo && !r) {
        roleWait++;
        roleWaitHTML += '<div class="rw-row pclick" data-act="player" data-id="' + st[i].id + '"><span class="rw-n">' + esc(shortName(st[i].name)) + '</span>' +
          '<span class="rw-p">' + st[i].pos + ' · Lv.' + (st[i].level || 0) + '</span>' +
          '<span class="rw-l">Lv.' + needLv + '부터</span></div>';
        continue;
      }
      roleHTML += '<div class="role-row pclick" data-act="player" data-id="' + st[i].id + '">' +
        '<span class="minihead" style="width:30px;height:30px"><img src="' + DS.Art.headSrc(st[i]) + '"></span>' +
        '<div style="flex:1 1 auto;min-width:0"><div class="nm">' + tierDot(st[i]) + ' ' + esc(st[i].name) + ' <span class="tiny muted">' + st[i].pos + ' · Lv.' + (st[i].level || 0) + '</span></div>' +
        '<div class="ds">' + (r ? r.name + ' — ' + r.desc : (canEvo ? '아직 롤 없음 · 진화 가능' : '아직 롤 없음 · Lv.' + needLv + '부터 진화 가능')) + '</div></div>' +
        '<button class="btn sm ' + (canEvo ? (r ? 'ghost' : 'primary') : 'ghost locked') + '" data-act="evolve" data-id="' + st[i].id + '"' + (canEvo ? '' : ' disabled aria-disabled="true"') + '>' +
        (canEvo ? (r ? '변경' : '진화') : 'Lv.' + needLv) + '</button>' +
        '</div>';
    }

    var spHTML = '';   /* v106 — 기본 스폰서 폐지(팬 수에 따른 공짜 금화) */

    var swatches = '', swatches2 = '', e, emb = '';
    /* v94 — 구단주 응원 팩: 전용 색 2종·월계관 엠블럼이 같은 줄에 더해진다 */
    var kitList = DS.kitColorsFor(iapOwns('owner_pack'));
    var embList = DS.emblemsFor(iapOwns('owner_pack'));
    for (i = 0; i < kitList.length; i++) {
      var owc = DS.KIT_COLORS_OWNER.indexOf(kitList[i]) >= 0 ? ' own' : '';
      swatches += '<button class="swatch' + (S.club.kit.shirt === kitList[i] ? ' on' : '') + owc + '" style="background:' + kitList[i] + '" data-act="kit" data-c="' + kitList[i] + '"></button>';
      swatches2 += '<button class="swatch' + (S.club.kit.shorts === kitList[i] ? ' on' : '') + owc + '" style="background:' + kitList[i] + '" data-act="shorts" data-c="' + kitList[i] + '"></button>';
    }
    for (i = 0; i < embList.length; i++) {
      e = embList[i];
      emb += '<button class="embpick' + (S.club.emblem === e.id ? ' on' : '') + '" data-act="emblem" data-e="' + e.id + '">' +
        '<canvas width="26" height="30" data-emblem="' + e.id + '" data-kit="' + S.club.kit.shirt + '|' + S.club.kit.trim + '"></canvas></button>';
    }

    var cs = hubSub || clubSub;      /* v114 — 건물 본문을 그릴 때는 그 건물 섹션 */
    var out = hubSub ? '' : clubSubHTML();
    /* v47 — 클럽 탭 상단 초보 감독 1줄 힌트(닫으면 기억) */
    if (!hubSub) {
      out += hintBarHTML('club', '🏟 초보 루트', '감독 스킬은 공격·수비 → 유망주 육성 순. 훈련 교본·전술 조각은 [전술 연구소]에서 선수 1명에게 전수합니다');
    }

    if (cs === 'team') {
      /* v80 — 호진님: "체력 위로 올려서 합치고" · "2열 짝이 딱 맞게"
         [라커룸 | 팀 체력] → 폼 드라마(전체) → 1군 선수단(전체) → 특훈(전체) → 롤 진화(전체)
         → [감독실 | 스폰서 계약] → 전술 연구소(전체) */
      out += '<div class="card"><div class="card-head"><b>라커룸 성향 · 팀 체력</b><span class="meta">성향 · 연승/연패</span></div>' +
        moodHTML() +
        '<div class="tiny muted" style="margin-top:4px">선발 11명 성향: ' + lockSynText() + ' — 같은 성향 3명 이상이면 경기 엔진에 시너지가 붙습니다</div></div>' +
        '<div class="card"><div class="card-head"><span class="dot"></span><b>팀 체력 · 회복</b><span class="meta">개인 체력 · 휴식</span></div>' +
        conditionModalHTML(true) + '</div>' +
        formDramaHTML() +
        veteranCoachHTML() +          /* v80 — 클럽 > 구단에서도 플레잉 코치 효과를 바로 본다 */
        rosterHTML() +
        '<div class="card span2">' +
        '<div class="card-head"><b>특훈 코스</b><span class="meta">목적별 특화 훈련</span></div>' +
        '<div class="row between" style="margin-bottom:6px"><span class="tiny muted">대상 선수 ' + (tp ? tierDot(tp) : '') + '</span>' +
        '<select id="train-player" class="pick tr-sel" aria-label="특훈 대상 선수">' + playerOptions(tp ? tp.id : '') + '</select></div>' +
        '<div class="tcwrap">' + menuHTML + '</div>' +
        (course ? '<div class="tc-prev"><span class="chip lime">' + course.icon + ' ' + course.name + '</span><span class="tiny muted">특성 [' + course.skill + '] — ' + course.skillDesc + '</span></div>' : '') +
        '<button class="btn primary wide" style="margin-top:7px" data-act="trainrun" ' + (!course || !tp || S.money < trainCost ? 'disabled' : '') + '>특훈 실행 · ' + fmt(trainCost) + '</button>' +
        '</div>' +
        '<div class="card span2">' +
        '<div class="card-head"><b>롤 진화</b><span class="meta">현대 롤 · Lv.3 / Lv.4</span></div>' +
        roleHTML +
        (roleWait ? '<button class="btn ghost sm wide" style="margin-top:5px" data-act="roletoggle">' +
          (clubRoleOpen ? '진화 대기 ' + roleWait + '명 접기 ▲' : '진화 대기 ' + roleWait + '명 펼치기 ▼') + '</button>' +
          (clubRoleOpen ? '<div class="rw-wrap">' + roleWaitHTML + '</div>' : '') : '') +
        '</div>' +
        '<div class="card"><div class="card-head"><b>감독실</b><span class="meta">스킬트리 · 포메이션 숙련도</span></div>' +
        managerHTML('club') +
        formationLvHTML() +
        '<div class="row between" style="margin-top:7px;gap:6px">' +
        '<span class="chip gold">MP ' + mpNow() + '</span>' +
        '<button class="btn sm" data-act="mgrmodal">감독 교체</button></div>' +
        '<div class="row" style="margin-top:5px;gap:5px">' +
        '<button class="btn sm primary grow" data-act="skilltree">감독 스킬트리</button>' +
        '<button class="btn sm grow ' + (mgrOnPrimary() ? 'ghost' : 'primary') + '" data-act="mgrform" ' + (mgrOnPrimary() ? 'disabled' : '') + '>' +
        (mgrOnPrimary() ? '주력 포메이션' : '고유 포메이션') + '</button></div>' +
        '<div class="tiny muted" style="margin-top:6px">감독 포인트 교환 — 스킬트리를 다 찍은 뒤 남는 MP를 재료로</div>' +
        mpExchangeHTML() + '</div>' +
        dealHTML() +
        researchHTML();
      /* v107 — 구장 프레스티지 · 전지훈련(후반 금화 소비처) */
      if (DS.V107) { out += v107ClubCardsHTML(); }
    } else if (cs === 'youth') {
      /* v80 — 호진님: "유소년 합치고" — 선수단(전체) → [멘토링 | U-18 2군] → 아카데미 리그(전체) → 오디션(전체) */
      out += youthHTML() +
        academyPanelHTML() + reserveHTML() +
        mentorPairsHTML() + auditionHTML();
    } else if (cs === 'record') {
      /* v80 — 호진님: "기록탭은 중구난방이네"
         구단 위상 → 영구 기록(통산·트로피·명예의 전당) → 스태프·세대교체 → 구단 꾸미기·초기화 */
      out += repHTML() + boardHTML() +
        lgRecordHTML('chronicle') + lgRecordHTML('legacy') +
        lgCycleHTML() +                       /* v85 — 공식전에서 옮김: 리그 생태계 + 구단 유산(별·계약) */
        lgRecordHTML('totals') + trophyHTML() +
        lgCwcHTML() +                         /* v85 — 공식전에서 옮김: 세계 클럽 월드컵 */
        lgRuleHTML() +                        /* v85 — 공식전에서 옮김: 특수 룰 시즌 (없으면 빈 문자열) */
        lgRecordHTML('chapter') + raceCardHTML() +
        hofHTML(5, null, true) +
        staffListHTML() +
        '<div class="card span2"><div class="card-head"><b>세대교체</b><span class="meta">은퇴식 · 전직 3종</span>' +
        (retireCandidates().length ? '<button class="btn sm primary" data-act="retirelist">은퇴 대상 모아보기 (' + retireCandidates().length + ')</button>' : '') + '</div>' +
        (function () {
          var cands = retireCandidates(), i2, rows = '';
          if (!cands.length) {
            return '<div class="tiny muted">지금 은퇴식 대상(33세 이상 · 5시즌 이상 베테랑)이 없습니다.</div>';
          }
          for (i2 = 0; i2 < cands.length; i2++) {
            var cp = cands[i2], cvb = DS.veteranNousBonus(cp) || {};
            rows += '<div class="ret-row"><span class="minihead" style="width:28px;height:28px"><img src="' + DS.Art.headSrc(cp) + '"></span>' +
              '<div style="flex:1 1 auto;min-width:0"><b>' + esc(cp.name) + '</b>' +
              '<div class="tiny muted">' + cp.pos + ' · ' + cp.age + '세 · ' + (cp.years || 0) + '시즌 · OVR ' + DS.ratingOf(cp) +
              (((cp.vet && cp.vet.aw) || 0) ? ' · 🧠 노련미 +' + (cvb.pas || cvb.pos || 0) : '') + '</div></div>' +
              '<button class="btn sm" data-act="retire" data-id="' + cp.id + '">은퇴식</button></div>';
          }
          return rows;
        })() +
        '<div class="band">노화 · 노련미 리포트<span>30세 이상</span></div>' + ageNoticeBody() +
        '<div class="tiny muted" style="margin-top:4px">은퇴식은 방출과 다릅니다 — 명예의 전당 헌액 + <b>고별전</b>(팬 300·명성 20) + <b>전직 3종</b>(🎓 전담 코치 · 🔭 수석 스카우터 · 🌱 아카데미 감독).</div></div>' +
        '<div class="card span2"><div class="card-head"><b>구단 꾸미기</b><span class="meta">이름 · 유니폼 · 엠블럼</span></div>' +
        '<div class="row" style="margin-bottom:6px"><input id="club-name-input" maxlength="12" value="' + esc(S.club.name) + '" style="flex:1 1 auto;height:32px;border-radius:9px;border:1px solid var(--line);padding:0 8px;font-size:11px;font-weight:700">' +
        '<button class="btn sm" data-act="rename">저장</button></div>' +
        '<div class="row" style="gap:4px;flex-wrap:wrap"><span class="tiny muted" style="width:38px">유니폼</span>' + swatches + '</div>' +
        '<div class="row" style="gap:4px;flex-wrap:wrap;margin-top:4px"><span class="tiny muted" style="width:38px">반바지</span>' + swatches2 + '</div>' +
        '<div class="row" style="gap:4px;flex-wrap:wrap;margin-top:6px">' + emb + '</div>' +
        '<div class="row between" style="margin-top:8px;padding-top:7px;border-top:1px dashed var(--line)">' +
        '<button class="btn ghost sm" data-act="reset">게임 초기화</button>' +
        '<span class="tiny muted">저장 데이터가 삭제됩니다</span></div></div>' +
        /* v107 — 골 폭죽 · 엠블럼 스킨 상점 */
        v107SkinHTML();
    } else if (cs === 'tactics') {
      /* v114 — 📐 전술 연구소: 감독실(스킬트리·포메이션 숙련도·MP 교환) + 연구(훈련 교본·전술 조각 전수) */
      out += '<div class="card span2"><div class="card-head"><b>감독실</b><span class="meta">스킬트리 · 포메이션 숙련도</span></div>' +
        managerHTML('club') +
        formationLvHTML() +
        '<div class="row between" style="margin-top:7px;gap:6px">' +
        '<span class="chip gold">MP ' + mpNow() + '</span>' +
        '<button class="btn sm" data-act="mgrmodal">감독 교체</button></div>' +
        '<div class="row" style="margin-top:5px;gap:5px">' +
        '<button class="btn sm primary grow" data-act="skilltree">감독 스킬트리</button>' +
        '<button class="btn sm grow ' + (mgrOnPrimary() ? 'ghost' : 'primary') + '" data-act="mgrform" ' + (mgrOnPrimary() ? 'disabled' : '') + '>' +
        (mgrOnPrimary() ? '주력 포메이션' : '고유 포메이션') + '</button></div>' +
        '<div class="tiny muted" style="margin-top:6px">감독 포인트 교환 — 스킬트리를 다 찍은 뒤 남는 MP를 재료로</div>' +
        mpExchangeHTML() + '</div>' +
        researchHTML();
    } else if (cs === 'medical') {
      /* v114 — 🏥 메디컬 센터: 라커룸 성향 + 팀/개인 체력 + 무료 휴식·광고 회복 + 처방 아이템 */
      out += '<div class="card span2"><div class="card-head"><b>라커룸 성향 · 팀 체력</b><span class="meta">성향 · 연승/연패</span></div>' +
        moodHTML() +
        '<div class="tiny muted" style="margin-top:4px">선발 11명 성향: ' + lockSynText() + ' — 같은 성향 3명 이상이면 경기 엔진에 시너지가 붙습니다</div></div>' +
        '<div class="card span2"><div class="card-head"><span class="dot"></span><b>팀 체력 · 회복</b><span class="meta">개인 체력 · 휴식</span></div>' +
        conditionModalHTML(true) + '</div>' +
        '<div class="card tight"><div class="card-head"><b>처방 아이템</b><span class="meta">드링크 · 회복 파티</span></div>' +
        '<div class="row between" style="margin-bottom:5px"><span class="tiny muted">체력 드링크 · 체력 +' + DS.V106.drinkGain + '</span>' +
        '<button class="btn sm" data-act="item" data-k="drink" ' + (S.money < DRINK_PRICE ? 'disabled' : '') + '>' + fmt(DRINK_PRICE) + '</button></div>' +
        '<div class="row between"><span class="tiny muted">회복 파티 · 전원 체력 +12</span>' +
        '<button class="btn sm" data-act="item" data-k="party" ' + (S.money < 900 ? 'disabled' : '') + '>900</button></div></div>' +
        formDramaHTML() + rosterHTML();
    } else if (cs === 'training') {
      /* v114 — 🏋️ 훈련장 · 2군실: 특훈 코스 + 롤 진화 + 2군 관리 + 베테랑 플레잉 코치 + 은퇴 관리 */
      out += '<div class="card span2">' +
        '<div class="card-head"><b>특훈 코스</b><span class="meta">목적별 특화 훈련</span></div>' +
        '<div class="row between" style="margin-bottom:6px"><span class="tiny muted">대상 선수 ' + (tp ? tierDot(tp) : '') + '</span>' +
        '<select id="train-player" class="pick tr-sel" aria-label="특훈 대상 선수">' + playerOptions(tp ? tp.id : '') + '</select></div>' +
        '<div class="tcwrap">' + menuHTML + '</div>' +
        (course ? '<div class="tc-prev"><span class="chip lime">' + course.icon + ' ' + course.name + '</span><span class="tiny muted">특성 [' + course.skill + '] — ' + course.skillDesc + '</span></div>' : '') +
        '<button class="btn primary wide" style="margin-top:7px" data-act="trainrun" ' + (!course || !tp || S.money < trainCost ? 'disabled' : '') + '>특훈 실행 · ' + fmt(trainCost) + '</button>' +
        '</div>' +
        '<div class="card span2">' +
        '<div class="card-head"><b>롤 진화</b><span class="meta">현대 롤 · Lv.3 / Lv.4</span></div>' +
        roleHTML +
        (roleWait ? '<button class="btn ghost sm wide" style="margin-top:5px" data-act="roletoggle">' +
          (clubRoleOpen ? '진화 대기 ' + roleWait + '명 접기 ▲' : '진화 대기 ' + roleWait + '명 펼치기 ▼') + '</button>' +
          (clubRoleOpen ? '<div class="rw-wrap">' + roleWaitHTML + '</div>' : '') : '') +
        '</div>' +
        veteranCoachHTML() +
        reserveHTML() +
        '<div class="card span2"><div class="card-head"><b>세대교체</b><span class="meta">은퇴식 · 전직 3종</span></div>' +
        (retireCandidates().length ? '<button class="btn sm primary" data-act="retirelist">은퇴 대상 모아보기 (' + retireCandidates().length + ')</button>' : '') +
        '</div>' +
        '<div class="band">노화 · 노련미 리포트<span>30세 이상</span></div>' + ageNoticeBody();
    } else if (cs === 'hof') {
      /* v114 — 🏆 명예의 전당: 우승 컵 · 통산 기록 · 시즌 유산 · 레전드 */
      out += lgRecordHTML('chronicle') + lgRecordHTML('legacy') +
        lgCycleHTML() +
        lgRecordHTML('totals') + trophyHTML() +
        lgCwcHTML() +
        lgRuleHTML() +
        lgRecordHTML('chapter') + raceCardHTML() +
        hofHTML(5, null, true);
    } else if (cs === 'office') {
      /* v114 — 🏛 구단 사무국: 구단 위상·보드진·스태프·스폰서·구장 프레스티지·스킨 상점·꾸미기·초기화 */
      out += repHTML() + boardHTML() +
        staffListHTML() +
        dealHTML() +
        ((DS.V107) ? v107ClubCardsHTML() : '') +
        '<div class="card span2"><div class="card-head"><b>구단 꾸미기</b><span class="meta">이름 · 유니폼 · 엠블럼</span></div>' +
        '<div class="row" style="margin-bottom:6px"><input id="club-name-input" maxlength="12" value="' + esc(S.club.name) + '" style="flex:1 1 auto;height:32px;border-radius:9px;border:1px solid var(--line);padding:0 8px;font-size:11px;font-weight:700">' +
        '<button class="btn sm" data-act="rename">저장</button></div>' +
        '<div class="row" style="gap:4px;flex-wrap:wrap"><span class="tiny muted" style="width:38px">유니폼</span>' + swatches + '</div>' +
        '<div class="row" style="gap:4px;flex-wrap:wrap;margin-top:4px"><span class="tiny muted" style="width:38px">반바지</span>' + swatches2 + '</div>' +
        '<div class="row" style="gap:4px;flex-wrap:wrap;margin-top:6px">' + emb + '</div>' +
        '<div class="row between" style="margin-top:8px;padding-top:7px;border-top:1px dashed var(--line)">' +
        '<button class="btn ghost sm" data-act="reset">게임 초기화</button>' +
        '<span class="tiny muted">저장 데이터가 삭제됩니다</span></div></div>' +
        v107SkinHTML();
    }

    if (hubSub) { return out; }   /* v114 — 건물 안 본문은 문자열로만 돌려준다 */

    box.innerHTML = out;
    paintEmblems(box);
  }

  /* ═══════════════════════════════════════════════════════════════════════
     v107 — 구장 프레스티지 · 전지훈련 · 스킨 상점 · 국가대표팀 월드컵 · 유저 대전 광장
     ═══════════════════════════════════════════════════════════════════════ */  function v107MoneyOk(cost) {
    if (S.money < cost) { toast('금화가 부족합니다. (필요 ' + fmt(cost) + ')'); return false; }
    return true;
  }
  /* 월드컵 상대 팀 객체 — AI 동반 성장 보정을 더한 표시 전력 */
  function wcTeamOf(round) {
    var t = DS.V107.wcTeam(round);
    var str = (t.strength || 80) + (DS.V107 ? DS.V107.aiBonus(S) : 0);
    return { id: t.id, name: t.name, short: t.short, strength: str, emblem: t.emblem, kit: t.kit, formation: t.formation };
  }
  /* 월드컵 경기 결과 정산 — 승리 보상 · 탈락 · 우승 */
  function v107WcFinish(gf, ga, pkSo) {
    var v = v107();
    if (!DS.V107) { return null; }
    /* v109 — 5경기(조별 3 + 4강 + 결승) · 국민 여론 · 대회 후 성장/스카우트 인연 */
    if (DS.V109) {
      var r9 = DS.V109.wcApply(S, gf, ga, pkSo);
      if (!r9) { return null; }
      if (r9.reward) {
        S.money += r9.reward.money || 0;
        S.fans += r9.reward.fans || 0;
        if (r9.reward.rep) { repAdd(r9.reward.rep, '월드컵 ' + r9.stage + ' 승리'); }
        if (r9.reward.mp) { addMp(r9.reward.mp, '월드컵 ' + r9.stage); }
      }
      if (r9.champion) { teamForm(5, '국가대표팀 월드컵 우승'); }
      DS.V107.log(v, '월드컵 ' + r9.stage + (r9.win ? ' 승리 ' : ' 탈락 ') + gf + ':' + ga +
        (r9.pk ? ' (PK ' + r9.pk[0] + '-' + r9.pk[1] + ')' : '') + (r9.reward ? ' — +' + r9.reward.money : ''));
      toast(r9.toast || ('월드컵 ' + r9.stage));
      save();
      return r9;
    }
    var drew = gf === ga, win = gf > ga, pk = null;
    if (drew) {
      pk = pkSo ? [pkSo.ours, pkSo.theirs] : pkShootout();
      win = pk[0] > pk[1];
    }
    var out = null;
    void out;
    /* 판정은 아래에서 직접 한다(승부차기 결과까지 반영) */
    var w = v.wc.state;
    if (!w) { return null; }
    var round = w.round, stage = DS.V107.WC.rounds[round] || '결승';
    var res = { stage: stage, win: win, gf: gf, ga: ga, pk: drew ? pk : null, round: round, champion: false, eliminated: false, reward: null };
    w.results.push({ stage: stage, gf: gf, ga: ga, win: win, pk: drew ? pk : null });
    if (!win) {
      w.alive = false;
      res.eliminated = true;
      DS.V107.log(v, '월드컵 ' + stage + ' 탈락 — ' + gf + ':' + ga + (drew ? ' (PK ' + pk[0] + '-' + pk[1] + ')' : ''));
      toast('🌍 월드컵 ' + stage + '에서 탈락 — 다음 4시즌을 노리세요');
    } else {
      res.reward = DS.V107.WC.reward[round] || null;
      w.round = round + 1;
      if (res.reward) {
        S.money += res.reward.money;
        S.fans += res.reward.fans;
        if (res.reward.rep) { repAdd(res.reward.rep, '월드컵 ' + stage + ' 승리'); }
        if (res.reward.mp) { addMp(res.reward.mp, '월드컵 ' + stage); }
      }
      if (w.round >= DS.V107.WC.rounds.length) {
        w.alive = false;
        w.champion = true;
        res.champion = true;
        v.wc.trophies = (v.wc.trophies || 0) + 1;
        teamForm(5, '국가대표팀 월드컵 우승');
        toast('🏆 국가대표팀 월드컵 우승! 통산 ' + v.wc.trophies + '회');
      } else {
        toast('🌍 월드컵 ' + stage + ' 승리 — 다음 ' + (DS.V107.WC.rounds[w.round] || '') + '!');
      }
      DS.V107.log(v, '월드컵 ' + stage + ' 승리 ' + gf + ':' + ga + (drew ? ' (PK ' + pk[0] + '-' + pk[1] + ')' : '') + (res.reward ? ' — +' + res.reward.money : ''));
    }
    return res;
  }
  /* 전 선수 EXP 지급 + 레벨업(전지훈련·캠프용) */
  function v107GiveExp(p, n) {
    if (!p) { return 0; }
    var gain = Math.round(n * (DS.trainMultOf ? DS.trainMultOf(p) : 1)), g = 0, before = p.level || 0;
    p.exp = (p.exp || 0) + gain;
    while (p.exp >= DS.expToNext(p.level || 0) && !(DS.atPotCap && DS.atPotCap(p)) && g++ < 4) {
      p.exp -= DS.expToNext(p.level || 0);
      p.level = (p.level || 0) + 1;
      if (DS.levelBonusApply) { DS.levelBonusApply(p, p.level); }
    }
    p.stats = DS.statSheet(p);
    return (p.level || 0) - before;
  }

  /* 클럽 > 구단 — 구장 프레스티지 · 전지훈련 */
  function v107ClubCardsHTML() {
    var v = v107(), i;
    if (!v || !DS.V107) { return ''; }
    var next = DS.V107.prestigeNext(v.prestige), pf = prestigeNow();
    var lvRow = '';
    for (i = 0; i < DS.V107.PRESTIGE.length; i++) {
      var pr = DS.V107.PRESTIGE[i];
      lvRow += '<span class="pf-dot' + (v.prestige >= pr.lv ? ' on' : '') + '" title="' + esc(pr.name) + '">' + pr.lv + '</span>';
    }
    var c = v.camp && v.camp.season === S.season ? v.camp.count : 0;
    var campLeft = Math.max(0, DS.V107.CAMP.perSeason - c);
    return '<div class="card"><div class="card-head"><b>🏟 구장 프레스티지</b><span class="meta">Lv.' + v.prestige + ' / ' + DS.V107.PRESTIGE.length + '</span></div>' +
      '<div class="pf-dots">' + lvRow + '</div>' +
      (next ?
        '<div class="tiny muted" style="margin:4px 0 6px">다음 — <b>' + esc(next.name) + '</b> · ' + esc(next.desc) + '</div>' +
        '<button class="btn sm wide ' + (S.money >= next.cost ? 'primary' : 'ghost') + '" data-act="v107prestige"' + (S.money >= next.cost ? '' : ' disabled') + '>' +
        '증축 · ' + fmt(next.cost) + '</button>'
        : '<div class="tiny lime" style="margin:4px 0">최고 등급 — 프레스티지 아레나 완성 🏆</div>') +
      '<div class="tiny muted" style="margin-top:5px">누적 효과 — 매치데이 +' + Math.round((pf.mday || 0) * 100) + '% · 승리 팬 +' + Math.round((pf.fans || 0) * 100) + '% · 시작 체력 +' + (pf.startCond || 0) + '</div>' +
      '</div>' +
      '<div class="card"><div class="card-head"><b>✈️ 특급 해외 전지훈련</b><span class="meta">시즌 ' + (DS.V107.CAMP.perSeason - campLeft) + '/' + DS.V107.CAMP.perSeason + '</span></div>' +
      '<div class="tiny muted" style="margin-bottom:6px">전 선수 EXP +' + fmt(DS.V107.CAMP.exp) + ' · 체력 +' + DS.V107.CAMP.cond + ' · 팬 +' + DS.V107.CAMP.fans + ' — 1회 ' + fmt(DS.V107.CAMP.cost) + '</div>' +
      '<button class="btn sm wide ' + (campLeft > 0 && S.money >= DS.V107.CAMP.cost ? 'primary' : 'ghost') + '" data-act="v107camp"' +
      (campLeft <= 0 || S.money < DS.V107.CAMP.cost ? ' disabled' : '') + '>' +
      (campLeft <= 0 ? '이번 시즌 전지훈련 완료' : '전지훈련 보내기 · ' + fmt(DS.V107.CAMP.cost)) + '</button></div>';
  }

  /* 골 폭죽 · 엠블럼 스킨 상점(금화) */
  function v107SkinHTML() {
    var v = v107(), i, k, f, e, fire = '', emb = '';
    if (!v || !DS.V107) { return ''; }
    var keys = ['gold', 'ember', 'lightning', 'aurora', 'galaxy'];
    for (i = 0; i < keys.length; i++) {
      k = keys[i]; f = DS.V107.FIRE[k];
      if (!f) { continue; }
      var own = v.fire.owned.indexOf(k) >= 0, on = v.fire.on === k;
      fire += '<button class="sk-skin' + (on ? ' on' : '') + (own ? '' : ' lock') + '" data-act="v107fire" data-k="' + k + '">' +
        '<span class="sk-chip fire-' + k + '"></span><b>' + esc(f.name) + '</b>' +
        '<em>' + (on ? '장착' : (own ? '장착하기' : fmt(f.price))) + '</em></button>';
    }
    var ek = ['classic', 'gold', 'neon', 'emerald', 'holo'];
    for (i = 0; i < ek.length; i++) {
      k = ek[i]; e = DS.V107.EMB[k];
      if (!e) { continue; }
      var eown = v.emb.owned.indexOf(k) >= 0, eon = v.emb.on === k;
      emb += '<button class="sk-skin' + (eon ? ' on' : '') + (eown ? '' : ' lock') + '" data-act="v107emb" data-k="' + k + '">' +
        '<span class="sk-chip emb-' + k + '"></span><b>' + esc(e.name) + '</b>' +
        '<em>' + (eon ? '장착' : (eown ? '장착하기' : fmt(e.price))) + '</em></button>';
    }
    return '<div class="card span2"><div class="card-head"><b>🎆 폭죽 · 엠블럼 스킨</b><span class="meta">골 연출 · 구단 문장</span></div>' +
      '<div class="tiny muted" style="margin-bottom:5px">골 폭죽 — 경기 중 득점 연출의 색·모양이 바뀝니다(장착 즉시 다음 경기부터).</div>' +
      '<div class="sk-grid2">' + fire + '</div>' +
      '<div class="tiny muted" style="margin:7px 0 5px">엠블럼 — 로비·경기 카드의 우리 구단 문장 테두리·광채가 바뀝니다.</div>' +
      '<div class="sk-grid2">' + emb + '</div></div>';
  }

  /* 국가대표팀 임시 감독(월드컵) 카드 — 4시즌마다 제안 */
  function v107WcHTML() {
    var v = v107(), w;
    if (!v || !DS.V107) { return ''; }
    w = v.wc.state;
    var due = DS.V107.wcDue(S.season), nx = DS.V107.wcNext(S);
    var active = !!(w && w.started && w.season === S.season && w.alive && w.round < DS.V107.WC.rounds.length);
    var head = '<div class="card wc-card span2"><div class="card-head"><span class="dot"></span><b>🌍 국가대표팀 임시 감독 · 월드컵</b>' +
      '<span class="meta">4시즌마다</span></div>';
    var lastLine = '';
    if (w && w.results && w.results.length) {
      lastLine = '<div class="tiny" style="color:rgba(238,242,255,.5);margin-top:3px">지난 대회(S' + w.season + ') — ' +
        (w.champion ? '🏆 우승' : (w.results[w.results.length - 1].stage + ' 탈락')) + ' · 통산 우승 ' + (v.wc.trophies || 0) + '회</div>';
    }
    if (!active) {
      if (!due) {
        return head + '<div class="tiny" style="color:rgba(238,242,255,.62)">다음 월드컵은 <b>시즌 ' +
          (Math.floor((S.season - 1) / 4 + 1) * 4) + '</b> — 4시즌마다 대표팀 감독 제안이 옵니다.</div>' + lastLine + '</div>';
      }
      return head + '<div class="tiny" style="color:rgba(238,242,255,.62);margin-bottom:7px">시즌 ' + S.season + ' — 대표팀 감독 제안이 도착했습니다. 리그와 별개로 <b>8강 → 4강 → 결승</b> 3경기를 지휘합니다. 지면 탈락, 우승하면 구단 명성과 큰 상금이 남습니다.</div>' +
        '<button class="btn gold wide" data-act="v107wcaccept">대표팀 감독 수락</button>' + lastLine + '</div>';
    }
    return head + '<div class="wc-row"><span class="wc-chip">' + (DS.V107.WC.rounds[w.round] || '') + '</span>' +
      '<b class="b" style="color:#eef2ff;font-size:12px">vs ' + esc(nx ? nx.team.short : '') + ' <span class="tiny">전력 ' + (nx ? nx.team.strength : '') + '</span></b>' +
      '<button class="btn gold sm" data-act="v107wc">월드컵 킥오프</button></div>' +
      '<div class="tiny" style="color:rgba(238,242,255,.55);margin-top:4px">지면 탈락 — 무승부는 승부차기입니다. 리그 라운드·S매치 이용권을 쓰지 않습니다.</div></div>';
  }

  /* 유저 대전 광장 — 등록·상대 목록·일일 도전·랭킹·방어 보상 */
  function v107PlazaHTML() {
    var v = v107(), i;
    if (!v || !DS.V107) { return ''; }
    var PL = DS.V107.plaza, mode = PL.mode(S), daily = PL.daily(S);
    var tier = PL.tierOf(v.plaza.rank ? v.plaza.rank.pts : 0);
    var rows = '', list = v.plaza.list || [];
    for (i = 0; i < list.length && i < 6; i++) {
      var c = list[i];
      rows += '<div class="pl-row"><span class="pl-rank">' + (c.rank || i + 1) + '</span>' +
        '<div class="pl-id"><b>' + esc(c.name) + '</b><span>전력 ' + (c.power || 0) + ' · ' + esc(c.formation || '') + ' · ' + esc(DS.tacticStyle(c.style || 'balanced').name) + '</span></div>' +
        '<span class="pl-pts">' + (c.pts || 0) + 'p</span>' +
        '<button class="btn sm" data-act="v107plazafight" data-id="' + esc(c.id) + '">도전</button></div>';
    }
    if (!rows) {
      rows = '<div class="tiny muted" style="padding:6px 0">' + (v.plaza.clubId ? '광장에서 상대를 불러오세요.' : '먼저 내 구단을 광장에 등록하세요.') + '</div>';
    }
    return '<div class="card dark span2"><div class="card-head"><span class="dot"></span><b style="color:#eaf6dd">🏟 유저 대전 광장</b>' +
      '<span class="meta">' + (mode === 'remote' ? '실시간 서버 연결' : '오프라인 목') + '</span></div>' +
      '<div class="kpis" style="margin-bottom:7px">' +
      '<div class="kpi"><b class="lime">' + (v.plaza.rank ? v.plaza.rank.rank + '위' : '—') + '</b><span>광장 순위</span></div>' +
      '<div class="kpi"><b>' + tier.name + '</b><span>티어</span></div>' +
      '<div class="kpi"><b>' + daily.left + '/' + daily.limit + '</b><span>오늘 도전</span></div>' +
      '</div>' +
      '<div class="tiny" style="color:rgba(233,244,221,.62);margin-bottom:6px">' +
      (mode === 'remote' ? 'Cloudflare Worker 서버에 연결되어 있습니다.' : '서버 주소를 넣기 전에는 오프라인 목으로 동작합니다(등록·랭킹·도전 모두 로컬).') +
      ' · 일일 도전 ' + daily.limit + '회 · 방어 성공 보상 하루 1회 ' + fmt(PL.DEFENSE_REWARD) + '</div>' +
      '<div class="pl-list">' + rows + '</div>' +
      '<div class="row" style="gap:5px;margin-top:7px;flex-wrap:wrap">' +
      '<button class="btn primary sm" data-act="v107plazareg">' + (v.plaza.clubId ? '내 구단 갱신 등록' : '내 구단 등록하기') + '</button>' +
      '<button class="btn dark sm" data-act="v107plazalist">광장 새로고침</button>' +
      '<button class="btn dark sm" data-act="v107defclaim">방어 보상</button>' +
      '<button class="btn ghost sm" data-act="v107pvpurl">서버 주소</button>' +
      '</div></div>';
  }

  /* 서버 주소 입력 시트 */
  function v107PlazaUrlSheet() {
    var v = v107(), PL = DS.V107.plaza;
    setSheet('유저 대전 광장 · 서버 설정',
      '<div class="tiny muted" style="margin-bottom:6px">Cloudflare에 <b>workers/pvp-plaza</b> 를 배포한 뒤 그 주소(https://…workers.dev)를 넣으면 실시간 광장으로 바뀝니다. 비우면 오프라인 목으로 동작합니다.</div>' +
      '<input id="v107-plaza-url" class="pvp-input" style="min-height:auto;height:34px" placeholder="https://dot-soccer-plaza.xxxx.workers.dev" value="' + esc(v.plaza.url || '') + '">' +
      '<div class="row" style="gap:5px;margin-top:6px">' +
      '<button class="btn primary" data-act="v107pvpsave">저장</button>' +
      '<button class="btn ghost" data-act="closemodal">닫기</button></div>' +
      '<div class="tiny muted" style="margin-top:6px">현재 모드 — <b>' + (PL.mode(S) === 'remote' ? '서버 연결' : '오프라인 목') + '</b></div>');
  }

  /* 광장 대전 — 등록된 상대 스냅샷이 없으면 프리셋으로 대체 */
  function v107PlazaFight(id) {
    var v = v107(), list = v.plaza.list || [], i, row = null;
    for (i = 0; i < list.length; i++) { if (list[i].id === id) { row = list[i]; } }
    if (!row) { toast('상대 정보를 찾지 못했습니다. 새로고침해 주세요.'); return; }
    var snap = null;
    if (row.code && DS.Pvp) {
      var r = DS.Pvp.importSquadCode(row.code);
      if (r.ok) { snap = r.snap; }
    }
    if (!snap) {
      /* 코드가 없는 목 상대 — 같은 이름·전력대로 가상 스냅샷을 만든다 */
      var pre = DS.Pvp.presets(), pick = pre.length ? pre[(row.rank || 1) % pre.length] : null;
      if (pick) { snap = pick.snap; snap.club = row.name; }
    }
    if (!snap) { toast('상대 구단 데이터를 읽지 못했습니다.'); return; }
    var d = DS.V107.plaza.daily(S);
    if (d.left <= 0) { toast('오늘 도전 한도(' + d.limit + '회)를 모두 썼습니다. 내일 다시 도전하세요.'); return; }
    closeModal();
    var prep0 = pvpPrep(snap);
    prep0.plazaId = row.id;
    prep0.plazaName = row.name;
    pvpPreview = { snap: snap, code: '', plazaId: row.id, plazaName: row.name };
    startMatch('pvp', { prep: prep0, plazaId: row.id, plazaName: row.name });
  }

  function v107Action(act, t) {
    var v = v107(), i;
    if (!v || !act || act.indexOf('v107') !== 0) { return false; }
    if (act === 'v107prestige') {
      var nx = DS.V107.prestigeNext(v.prestige);
      if (!nx) { toast('이미 최고 등급입니다.'); return true; }
      if (!v107MoneyOk(nx.cost)) { return true; }
      S.money -= nx.cost;
      v.prestige += 1;
      DS.V107.log(v, '구장 프레스티지 Lv.' + v.prestige + ' — ' + nx.name);
      save();
      renderClub();
      toast('🏟 ' + nx.name + ' 완성 — ' + nx.desc);
      return true;
    }
    if (act === 'v107camp') {
      if (v.camp.season !== S.season) { v.camp.season = S.season; v.camp.count = 0; }
      if (v.camp.count >= DS.V107.CAMP.perSeason) { toast('이번 시즌 전지훈련은 모두 마쳤습니다.'); return true; }
      if (!v107MoneyOk(DS.V107.CAMP.cost)) { return true; }
      S.money -= DS.V107.CAMP.cost;
      v.camp.count += 1;
      var lvUp = 0, j;
      for (j = 0; j < S.squad.length; j++) {
        lvUp += v107GiveExp(S.squad[j], DS.V107.CAMP.exp);
        S.squad[j].cond = Math.min(100, (S.squad[j].cond || 100) + DS.V107.CAMP.cond);
      }
      syncTeamCond();
      S.fans += DS.V107.CAMP.fans;
      DS.V107.log(v, '특급 해외 전지훈련 — 전 선수 EXP +' + DS.V107.CAMP.exp + (lvUp ? ' · 레벨업 ' + lvUp + '회' : ''));
      save();
      renderClub();
      toast('✈️ 전지훈련 완료 — 전 선수 EXP +' + fmt(DS.V107.CAMP.exp) + (lvUp ? ' · 레벨업 ' + lvUp : ''));
      return true;
    }
    if (act === 'v107fire' || act === 'v107emb') {
      var isFire = act === 'v107fire', key = t.getAttribute('data-k');
      var table = isFire ? DS.V107.FIRE : DS.V107.EMB;
      var box = isFire ? v.fire : v.emb, def = table[key];
      if (!def) { return true; }
      if (box.owned.indexOf(key) < 0) {
        if (!v107MoneyOk(def.price)) { return true; }
        S.money -= def.price;
        box.owned.push(key);
        box.on = key;
        DS.V107.log(v, (isFire ? '골 폭죽' : '엠블럼') + ' 스킨 구매 — ' + def.name);
        save();
        renderClub();
        renderHeader();
        toast(def.name + ' 스킨 구매 · 장착 완료');
        return true;
      }
      box.on = key;
      save();
      renderClub();
      renderHeader();
      toast(def.name + ' 스킨 장착');
      return true;
    }
    if (act === 'v107wcaccept') {
      /* v109 — 수락하면 먼저 1·2부 전 구단에서 18명을 소집한다 */
      if (DS.V109) {
        DS.V109.wcNew(S, S.season);
        natEdit = null;
        save();
        renderSmatch();
        v109NatSheet();
        toast('🌍 대표팀 감독 취임 — 1·2부 전 구단에서 18명을 소집하세요!');
        return true;
      }
      DS.V107.wcNew(S, S.season);
      DS.V107.log(v, '국가대표팀 임시 감독 수락 — 월드컵 시작');
      save();
      renderSmatch();
      toast('🌍 대표팀 감독 취임 — 8강부터 3경기, 우승에 도전하세요!');
      return true;
    }
    if (act === 'v107wc') { closeModal(); startMatch('worldcup'); return true; }
    if (act === 'v107plazareg') {
      var ex = myPvpCode();
      if (!ex || !ex.ok) { toast((ex && ex.error) || '구단 코드를 만들지 못했습니다.'); return true; }
      toast('광장에 등록하는 중…');
      DS.V107.plaza.register(S, {
        name: S.club.name, power: teamPower(), formation: S.formation,
        style: mgr().tacticStyle, code: ex.code, kit: S.club.kit, emblem: S.club.emblem,
        season: S.season
      }).then(function (r) {
        /* 등록 직후 상대 목록까지 한 번에 불러온다(사용자가 한 번 더 누르지 않게) */
        return DS.V107.plaza.list(S, 12).then(function () { return r; }, function () { return r; });
      }).then(function (r) {
        save();
        renderSmatch();
        toast('🏟 광장 등록 완료 — ' + (r.mode === 'remote' ? '서버' : '오프라인 목') + ' / 내 구단 ' + S.club.name);
      }, function (e) {
        toast('등록 실패 — ' + (e && e.message ? e.message : '서버 응답 없음'));
      });
      return true;
    }
    if (act === 'v107plazalist') {
      toast('광장 상대를 불러오는 중…');
      DS.V107.plaza.list(S, 12).then(function (r) {
        save();
        renderSmatch();
        toast('광장 상대 ' + (r.clubs ? r.clubs.length : 0) + '팀 (' + (r.mode === 'remote' ? '서버' : '오프라인 목') + ')');
      }, function () { toast('광장 연결 실패 — 서버 주소를 확인하세요.'); });
      return true;
    }
    if (act === 'v107plazafight') { v107PlazaFight(t.getAttribute('data-id')); return true; }
    if (act === 'v107defclaim') {
      DS.V107.plaza.claimDefense(S).then(function (r) {
        if (!r.ok) {
          toast(r.error === 'ALREADY' ? '오늘 방어 보상은 이미 받았습니다.' : '방어 보상 — 광장에 먼저 등록하세요.');
          return;
        }
        S.money += r.gold;
        DS.V107.log(v, '광장 방어 성공 보상 +' + fmt(r.gold));
        save();
        renderSmatch();
        toast('🛡 방어 보상 +' + fmt(r.gold) + ' (방어 ' + (r.defenses || 1) + '회)');
      });
      return true;
    }
    if (act === 'v107pvpurl') { v107PlazaUrlSheet(); return true; }
    if (act === 'v107pvpsave') {
      var el = document.getElementById('v107-plaza-url');
      v.plaza.url = el ? String(el.value || '').trim().replace(/\/+$/, '') : '';
      save();
      closeModal();
      renderSmatch();
      toast(v.plaza.url ? '서버 주소 저장 — 다음 요청부터 실시간 모드' : '서버 주소를 비웠습니다 — 오프라인 목 모드');
      return true;
    }
    return false;
  }

  /* ═══════════════ v42 액션 라우터 ═══════════════ */
  /* ═══════════════ v60 액션 라우터 (100시즌 장기 순환) ═══════════════ */
  function v60Action(act, t) {
    if (act === 'cwc') {
      closeModal();
      startMatch('cwc');
      return true;
    }
    if (act === 'cwcbracket') { lgCwcBracketHTML(); return true; }
    if (act === 'lgrule') { lgRuleModal(); return true; }
    if (act === 'lgrulepick') {
      var lk = t.getAttribute('data-k');
      closeModal();
      lgRulePick(lk);
      return true;
    }
    if (act === 'lgrecord') {
      closeModal();
      clubSub = 'record';
      if (S.v42) { S.v42.sub = 'record'; }
      save();
      setTab('club');
      renderClub();
      var lgm = document.getElementById('main');
      if (lgm) { lgm.scrollTop = 0; }
      return true;
    }
    if (act === 'lgoffer') { lgOfferModal(); return true; }
    if (act === 'lgtake') {
      var tk = t.getAttribute('data-k');
      closeModal();
      lgAcceptOffer(tk);
      return true;
    }
    if (act === 'lgcycle') { lgRecordHTML(); return true; }
    return false;
  }

  function v42Action(act, t) {
    /* v109 — 7종 성향 팀컬러·상성표·국가대표 선발/변수 */
    if (typeof v109Action === 'function' && v109Action(act, t)) { return true; }
    if (act === 'tc7') { tc7Sheet(); return true; }
    if (typeof v107Action === 'function' && v107Action(act, t)) { return true; }
    var id, v = ensureV42(), p;
    if (act === 'clubsub') {
      clubSub = t.getAttribute('data-k') || 'team';
      v.sub = clubSub;
      save();
      renderClub();
      var main = document.getElementById('main');
      if (main) { main.scrollTop = 0; }
      return true;
    }
    if (act === 'awaken') { doAwaken(t.getAttribute('data-id')); return true; }
    if (act === 'passslot') {
      p = byId(t.getAttribute('data-id')) || youthById(t.getAttribute('data-id'));
      if (p) { passPickModal(p, parseInt(t.getAttribute('data-slot'), 10) || 0); }
      return true;
    }
    /* v61 — 패시브 필터(전체/GK/공격/미드/수비): 모달을 다시 그린다 */
    if (act === 'passfilter') {
      passFilter = t.getAttribute('data-k') || 'all';
      p = byId(t.getAttribute('data-id')) || youthById(t.getAttribute('data-id'));
      if (p) {
        var fslot = parseInt(t.getAttribute('data-slot'), 10) || 0;
        var sheetBody = document.getElementById('modal');
        if (sheetBody && sheetBody.querySelector('.pfl')) {
          var holder = sheetBody.querySelector('.sheet-body');
          if (holder) { holder.innerHTML = passModalBody(p, fslot); }
          else { passPickModal(p, fslot); }
        } else { passPickModal(p, fslot); }
      }
      return true;
    }
    if (act === 'passset') {
      id = t.getAttribute('data-id');
      p = byId(id) || youthById(id);
      var slot = parseInt(t.getAttribute('data-slot'), 10) || 0, k = t.getAttribute('data-k');
      if (!p) { return true; }
      var ps = DS.passiveOf(k);
      if (!ps) { return true; }
      /* v61 — GK 전용 6종은 골키퍼 선수만 장착 */
      if (ps.gk && p.pos !== 'GK') { toast('골키퍼 전용 패시브입니다 — GK 선수만 장착할 수 있습니다.'); return true; }
      if (!learnedPass(k)) { toast('전술 연구소에서 먼저 해금해야 합니다.'); return true; }
      ensureV42Player(p);
      var other = p.pass[1 - slot];
      if (other && other.k === k) { toast('같은 패시브를 두 슬롯에 장착할 수 없습니다.'); return true; }
      p.pass[slot] = { k: k, lv: other && other.k === k ? other.lv : 1 };
      save();
      playerModal(p);
      toast(p.name + ' · ' + ps.name + ' 장착 (경기 엔진 반영)');
      return true;
    }
    if (act === 'passclear') {
      id = t.getAttribute('data-id');
      p = byId(id) || youthById(id);
      if (p) {
        ensureV42Player(p);
        p.pass[parseInt(t.getAttribute('data-slot'), 10) || 0] = null;
        save(); playerModal(p); toast('패시브 슬롯을 비웠습니다.');
      }
      return true;
    }
    if (act === 'passup') {
      id = t.getAttribute('data-id');
      p = byId(id) || youthById(id);
      if (!p) { return true; }
      ensureV42Player(p);
      var sl = parseInt(t.getAttribute('data-slot'), 10) || 0, cur = p.pass[sl];
      if (!cur) { return true; }
      var capLv = DS.PASS_LV_CAP(p.awaken);
      if (cur.lv >= capLv) { toast('강화 상한 Lv.' + capLv + ' — 각성하면 상한이 열립니다.'); return true; }
      var cost = DS.PASSIVE_COST(cur.lv);
      if (v.items.book < cost.book) { toast('훈련 교본이 부족합니다. (필요 ' + cost.book + ')'); return true; }
      if (S.money < cost.money) { toast('금화가 부족합니다. (필요 ' + fmt(cost.money) + ')'); return true; }
      v.items.book -= cost.book;
      S.money -= cost.money;
      cur.lv += 1;
      save();
      playerModal(p);
      toast(DS.passiveOf(cur.k).name + ' Lv.' + cur.lv + ' 강화 완료');
      return true;
    }
    if (act === 'skilltree') { skillTreeHTML(); return true; }
    if (act === 'mpex') { mpExchange(t.getAttribute('data-k')); return true; }
    if (act === 'skillbuy') { buySkill(t.getAttribute('data-k')); return true; }
    if (act === 'retire') { retireModal(byId(t.getAttribute('data-id'))); return true; }
    if (act === 'retireask') { retireAskSheet(); return true; }
    if (act === 'retireyes') { doRetireYes(t.getAttribute('data-id')); return true; }
    if (act === 'retireno') { retireDecline(t.getAttribute('data-id')); return true; }
    /* v98 ⑧ — 은퇴 모아보기·원플릭·일괄 */
    if (act === 'retirelist') { retireListModal(); return true; }
    if (act === 'retirequick') { doRetireQuick(t.getAttribute('data-id')); return true; }
    if (act === 'retireall') { retireAllModal(); return true; }
    if (act === 'retireallok') { doRetireAll(); return true; }
    if (act === 'retirerole') { retireModal(byId(t.getAttribute('data-id')), t.getAttribute('data-k')); return true; }
    if (act === 'stafffire') { doStaffFire(t.getAttribute('data-id')); return true; }
    if (act === 'retirego') { doRetire(t.getAttribute('data-id'), t.getAttribute('data-k') || 'coach'); return true; }
    if (act === 'farewellgo') {
      var fwId = t.getAttribute('data-id'), fwP = byId(fwId);
      if (!fwP) { toast('선수를 찾을 수 없습니다.'); return true; }
      closeModal();
      startMatch('farewell', { retireId: fwId });
      return true;
    }
    if (act === 'coachfire') { doCoacFire(t.getAttribute('data-id')); return true; }
    if (act === 'contbracket') { contBracketHTML(); return true; }
    if (act === 'cont') { closeModal(); startMatch('cont'); return true; }
    if (act === 'tower') {
      var fl = parseInt(t.getAttribute('data-k'), 10) || 1;
      startMatch('tower', { floor: fl });
      return true;
    }
    if (act === 'research') { doResearch(t.getAttribute('data-k')); return true; }
    if (act === 'researchbatch') { doResearchBatch(); return true; }
    if (act === 'researchpass') { doResearchPass(t.getAttribute('data-id'), t.getAttribute('data-k')); return true; }
    if (act === 'deal') { pickDeal(t.getAttribute('data-k')); return true; }
    if (act === 'mentoropen') { mentorPickModal(); return true; }
    if (act === 'mentorset') { setMentor(t.getAttribute('data-side'), t.getAttribute('data-id')); return true; }
    if (act === 'mentorclear') { v.mentor = null; save(); renderClub(); toast('멘토링을 해제했습니다.'); return true; }
    if (act === 'auditionroll') {
      if (S.round % 5 !== 0) { toast('오디션은 5라운드마다 열립니다. (현재 ' + S.round + 'R)'); return true; }
      auditionRoll(true);
      save(); renderClub(); toast('스카우트 오디션 — 특수 유망주 3명이 도착했습니다');
      return true;
    }
    if (act === 'auditionpick') { pickAudition(t.getAttribute('data-id')); return true; }
    return false;
  }

  function setTab(tab) {
    var sec = document.getElementById('screen-' + tab);
    if (!sec) { return; }
    currentTab = tab;
    var i, secs = document.querySelectorAll('.screen'), btns = document.querySelectorAll('.tabbar button');
    for (i = 0; i < secs.length; i++) { secs[i].classList.toggle('on', secs[i].id === 'screen-' + tab); }
    var active = tab === 'match' ? 'home' : tab;
    for (i = 0; i < btns.length; i++) { btns[i].classList.toggle('on', btns[i].getAttribute('data-tab') === active); }
    var main = document.getElementById('main');
    if (main) { main.scrollTop = 0; }
    if (tab !== 'match') { document.body.classList.remove('in-match'); }
    /* v38 — 경기 화면을 떠나면 코치마크 오버레이가 남아 다른 탭을 가리지 않게 정리한다 */
    if (tab !== 'match') {
      var ovT = document.getElementById('m-overlay');
      if (ovT && ovT.querySelector('.tut')) { ovT.classList.remove('on'); ovT.innerHTML = ''; }
    }
    renderAll();
    /* v21b ⑥ — 마이팀·클럽을 둘러보면 가이드 단계가 완료된다 */
    if (tab === 'squad') { guideMark('team'); }
    else if (tab === 'club') { guideMark('club'); }
  }

  function renderAll() {
    /* v106 — 화면을 그리기 전에 S.condition(선발 평균)을 현재 선발·개인 체력과 맞춘다 */
    try { syncTeamCond(); } catch (eSC) { /* S 가 없으면 무시 */ }
    ensureSeasonExtras();
    ensureV44Season();
    renderHeader();
    if (currentTab === 'home') { renderHome(); }
    else if (currentTab === 'smatch') { renderSmatch(); }
    else if (currentTab === 'squad') { renderSquad(); }
    else if (currentTab === 'club') { renderClub(); }
    else if (currentTab === 'shop') { renderShop(); }
    else if (currentTab === 'match') { renderMatchIdle(); }
    /* v79 — 렌더 뒤 그리드 빈 칸을 재고 긴 카드를 전체 폭으로 편다 */
    scheduleBalance();
  }

  /* ═════════════════  액션 ═════════════════ */
  function doFormation(f) {
    if (!DS.FORMATIONS[f]) { return; }
    /* v117 — 감독이 들고 있는 3개 밖의 대형은 고를 수 없다(화면에도 3개만 나온다) */
    if (!DS.mgrOwnsFormation(mgr(), f)) {
      toast('지금 감독의 고유 포메이션 3개 중에서만 고를 수 있습니다 — 감독을 바꾸면 새 3개를 쓸 수 있어요.');
      return;
    }
    S.formation = f;
    /* v98 ⑤ — 사용자가 짠 선발 11명은 그대로 두고 새 포메이션 슬롯에 적성 기준으로 앉힌다.
       (자동 배치는 별도 [자동 배치] 버튼 — act=autolineup) */
    S.lineup = reflowLineup(S.lineup, S.squad, f);
    S.bench = autoBench(S.squad, S.lineup);
    selId = null;
    autoRoles();
    save();
    renderAll();
    toast((DS.FORMATIONS[f].name || f) + ' · ' + DS.formationLineup(f) + ' 적용 · 선발 유지');
  }

  function swapSlot(fromId, slot) {
    var cur = S.lineup[slot], i;
    var benchIdx = -1, lineIdx = -1;
    for (i = 0; i < S.bench.length; i++) { if (S.bench[i] === fromId) { benchIdx = i; } }
    for (i = 0; i < S.lineup.length; i++) { if (S.lineup[i] === fromId) { lineIdx = i; } }
    if (lineIdx >= 0) {
      S.lineup[lineIdx] = cur;
      S.lineup[slot] = fromId;
    } else if (benchIdx >= 0) {
      S.bench[benchIdx] = cur;
      S.lineup[slot] = fromId;
    } else {
      S.lineup[slot] = fromId;
    }
    selId = null;
    autoRoles();
    save();
    renderAll();
    toast('자리를 바꿨습니다.');
  }

  function doTrain() {
    var p = byId(trainSel.playerId);
    var course = trainSel.course ? DS.trainCourseOf(trainSel.course) : null;
    if (!p || !course) { toast('선수와 특훈 코스를 선택하세요.'); return; }
    if (course.gkOnly && p.pos !== 'GK') { toast('수문장 집중 코스는 GK 선수만 받을 수 있습니다.'); return; }
    /* v42 — 감독 스킬 [트레이너 팀] 특훈 비용 −20% */
    var cost = Math.round((300 + p.level * 120) * (1 - Math.min(0.4, skillFx().trainCost)) * (course.costK || 1));
    if (S.money < cost) { toast('금화가 부족합니다.'); return; }
    S.money -= cost;
    /* v33 — 잠재력 상한: 이미 OVR=잠재력이면 레벨·능력치가 더 오르지 않는다.
       (특성은 능력치와 별개라 그대로 익힌다) */
    var cap0 = DS.atPotCap(p);
    /* v39 — 특훈은 레벨 +1을 주지 않는다. 다음 레벨 요구치의 45%를 훈련 EXP로 주고
       레벨은 EXP 누적(addExp)으로만 오른다. */
    /* v42 — 전담 코치(레전드 코치)의 포지션 훈련 배율을 훈련 EXP에 반영 */
    /* v60 — 영구 결번·동상 버프: 훈련 EXP +N% */
    var trainExp = cap0 ? 0 : Math.round(DS.trainExpGain(p) * coachTrainMult(p) * lgBuffMult('train'));
    var trainUps = trainExp ? DS.addExp(p, trainExp, mgr(), 'first') : 0;
    var gain = { s: 0, t: 0, p: 0, cap: 0, fk: 0, ck: 0 }, k;
    for (k in course.gain) { if (course.gain.hasOwnProperty(k)) { gain[k] += course.gain[k]; } }
    /* 같은 자리(포지션)에 맞는 코스를 고르면 추가 성장 확률 +25% — "누구에게 무슨 훈련"이 보인다 */
    var fit = !!(course.fit && course.fit.indexOf(p.pos) >= 0);
    if (fit && chance(0.25)) { gain[pick(['s', 't', 'p'])] += 1; }
    /* 코스 특성은 선수에게 그대로 남는다 */
    p.skill = course.skill;
    if (S.combos.indexOf(course.skill) < 0) { S.combos.push(course.skill); }
    if (!p.trained) { p.trained = []; }
    if (p.trained.indexOf(course.name) < 0) { p.trained.push(course.name); }
    var bonus = facValue('training');
    if (bonus > 0 && chance(bonus / 100)) { gain[pick(['s', 't', 'p'])] += 1; }
    /* v38 — 라커룸 성향·개성에 따른 훈련 효율 (헌신 ×1.25 · 승부욕 ×1.12 · 냉정 ×1.08 · 창의 ×1.06,
       성실 개성 ×1.10 / 기복 ×0.94). 배율의 소수부만 추가 성장 확률로 바꾼다. */
    var tm = DS.trainMultOf(p), tmHit = false;
    if (tm > 1 && chance(tm - 1)) {
      var wtr = DS.POS[p.pos].w;
      var bestK = wtr.s >= wtr.t && wtr.s >= wtr.p ? 's' : (wtr.t >= wtr.p ? 't' : 'p');
      gain[bestK] += 1; tmHit = true;
    }
    var applied = 0;
    /* v39 — 특훈 능력치도 소수 배율(0.45)로 부분 적용 — 한 번의 특훈에 OVR이 7~14씩 뛰디 않게 */
    var tk = DS.TRAIN_GAIN_K;
    applied += DS.applyGain(p, 's', gain.s * tk);
    applied += DS.applyGain(p, 't', gain.t * tk);
    applied += DS.applyGain(p, 'p', gain.p * tk);
    p.set.cap = clamp(p.set.cap + gain.cap, 1, 10);
    p.set.fk = clamp(p.set.fk + gain.fk, 1, 10);
    p.set.ck = clamp(p.set.ck + gain.ck, 1, 10);
    p.stats = DS.statSheet(p);
    trainSel.course = null;
    save();
    renderAll();
    var capped = cap0 || DS.atPotCap(p);
    toast('특훈 ' + course.name + ' · ' + p.name + ' 완료 (Lv.' + (p.level || 0) + (trainUps ? ' · +' + trainUps + '레벨' : '') + ')' +
      ' · 특성 [' + course.skill + ']' +
      ' · 훈련 EXP +' + trainExp +
      ' · 성향 보정 ×' + tm.toFixed(2) + (tmHit ? ' (추가 성장)' : '') + (fit ? ' · 적합 보너스' : '') +
      (capped ? ' · 잠재력 한계(OVR ' + DS.ratingOf(p) + '/' + p.pot + ') — 능력치는 더 오르지 않습니다' : ''));
  }

  function doEvolve(p, key) {
    var r = DS.roleOf(key);
    if (!p || !r) { return; }
    if ((p.level || 0) < r.need) { toast('Lv.' + r.need + ' 이상이어야 합니다.'); return; }
    if (S.money < EVO_COST) { toast('금화가 부족합니다.'); return; }
    S.money -= EVO_COST;
    /* v57 — 상승치는 p.roleBonus 에 담는다(교체 방식). 예전처럼 p.stats.atk/def 를 직접 더하면
       다음 DS.statSheet(레벨업·특훈·포지션 변경)에서 덮어써져 사라졌다. */
    var was = DS.roleBonusOf(p), now = DS.applyRole(p, key);
    save();
    closeModal();
    renderAll();
    var gainTxt = DS.roleGainList(r).map(function (g) { return '+' + g.label + ' ' + g.v; }).join(' · ');
    toast(p.name + ' → ' + r.name + ' 진화 완료' + (gainTxt ? ' · ' + gainTxt : '') + ' (상승치는 계속 유지됩니다)');
    return { was: was, now: now };
  }

  function doScoutNormal() {
    if (S.money < 600) { toast('금화가 부족합니다.'); return; }
    if (squadFull()) { toast('선수단이 가득 찼습니다. IN/OUT으로 교환하세요.'); return; }
    S.money -= 600;
    var p = DS.makePlayer({ rarity: DS.pickRarity('normal') });
    p.pic = 0;
    S.squad.push(p);
    EXTRA[p.id] = p;
    ensureUniquePic(p);
    S.dex.players[p.name] = 1;
    S.bench = autoBench(S.squad, S.lineup);
    save();
    renderAll();
    toast(DS.RARITY[p.rarity].name + ' 등급 ' + p.name + ' 영입');
  }

  function doScoutConfirm() {
    var cand = byId(ioState.candId);
    var outP = byId(ioState.outId);
    if (!cand || !outP) { toast('방출할 선수를 선택하세요.'); return; }
    if (S.money < scoutCost(CAND_COST)) { toast('금화가 부족합니다.'); return; }
    S.money -= scoutCost(CAND_COST);
    var li = S.lineup.indexOf(outP.id), bi = S.bench.indexOf(outP.id);
    if (li >= 0) { S.lineup[li] = cand.id; }
    if (bi >= 0) { S.bench[bi] = cand.id; }
    S.squad = S.squad.filter(function (x) { return x.id !== outP.id; });
    ensureUniquePic(cand);
    S.squad.push(cand);
    delete EXTRA[cand.id];
    S.dex.players[cand.name] = 1;
    if (S.roles.cap === outP.id || S.roles.fk === outP.id || S.roles.ck === outP.id || S.roles.pk === outP.id) { autoRoles(); }
    S.scoutCandidates = S.scoutCandidates.filter(function (x) { return x.id !== cand.id; });
    /* v41 — 오래 활약한 선수를 내보내면 명예의 전당에 남긴다 */
    hofAdd(outP, 'S' + S.season + ' 방출', 'transfer');
    /* v15 — 천장(마일리지): 스페셜 영입 1회당 +1, 30 도달 시 다음 영입은 레전드 확정 */
    if (cand.guaranteed) {
      S.scoutPity = 0;
    } else {
      S.scoutPity = Math.min(30, (S.scoutPity || 0) + 1);
    }
    if (!S.scoutCandidates.length || (S.scoutPity >= 30 && !S.scoutCandidates.some(function (x) { return x.guaranteed; }))) {
      rollScout();
    }
    save();
    closeModal();
    renderAll();
    toast('IN ' + cand.name + ' / OUT ' + outP.name);
  }

  function onAction(act, t) {
    var id, v, j;
    if (!act) { return; }
    /* v60 — 100시즌 장기 순환(클럽 월드컵·특수 룰·기록실·계약 오퍼) */
    if (v60Action(act, t)) { return; }
    /* v78 — 폼·서사 편지·올스타 11 */
    if (v78Action(act, t)) { return; }
    /* v42 — 각성·패시브·감독 스킬트리·은퇴식·대륙 챔피언스·타워·연구소·스폰서·멘토링·오디션·클럽 서브탭 */
    if (v42Action(act, t)) { return; }
    if (act === 'closemodal') {
      closeModal();
      /* v22 — 시즌 최종전 결과서를 닫으면 시즌 결산 모달을 한 번 이어서 보여준다 */
      if (S.seasonOver && S.seasonReview && !S.seasonReview.seen) {
        S.seasonReview.seen = 1;
        save();
        global.setTimeout(openSeasonReview, 200);
      } else if (S.events && S.events.pending && S.events.auto !== S.round) {
        /* v41 — 결과서를 닫으면 대기 중인 라커룸 이벤트를 이어서 보여준다(한 번만)
           v89 — 비서 보고가 뜰 차례면 비서가 먼저 보고하고, 그 [확인] 뒤에 이어진다 */
        if (secBriefPending()) { secEventAfterBrief = true; save(); }
        else {
          S.events.auto = S.round;
          save();
          global.setTimeout(openLockerEvent, 180);
        }
      }
      return;
    }
    if (act === 'wipok') {
      /* v104 — 세이브 정리 안내 확인 → 안내를 닫고 창단식 3단계로 이어간다(안내는 이 한 번뿐) */
      closeModal();
      global.__DS_WIPED = 0;
      global.setTimeout(function () { secTutMaybeStart(); }, 120);
      return;
    }
    if (act === 'maptab' || act === 'mapside') {
      /* v19 ④ — 상세 결과서 미니피치 탭 · 홈/원정 토글 */
      var mcard = t;
      while (mcard && (!mcard.getAttribute || mcard.getAttribute('data-rmap') !== '1')) { mcard = mcard.parentNode; }
      if (!mcard || !mcard.setAttribute) { return; }
      var isTab = act === 'maptab';
      var mval = isTab ? t.getAttribute('data-map') : t.getAttribute('data-side');
      if (!mval) { return; }
      mcard.setAttribute(isTab ? 'data-mapmode' : 'data-mapside', mval);
      var mkey = isTab ? 'data-map' : 'data-side';
      var mbase = isTab ? 'rmap-tab' : 'rmap-side';
      var mlist = mcard.querySelectorAll ? mcard.querySelectorAll('.' + mbase) : [];
      var mi;
      for (mi = 0; mi < mlist.length; mi++) {
        mlist[mi].className = mbase + (mlist[mi].getAttribute(mkey) === mval ? ' on' : '');
      }
      paintShotMaps(document.getElementById('modal'));
      return;
    }
    if (act === 'tab') { closeModal(); setTab(t.getAttribute('data-tab')); return; }
    /* v68 — 로비 벤토 카드 → 탭(선택한 클럽 서브탭 포함) 이동 */
    if (act === 'lobbygo') {
      var ltab = t.getAttribute('data-tab'), lsub = t.getAttribute('data-sub');
      secClose();
      if (lsub) {
        clubSub = lsub;
        var lv42 = ensureV42();
        if (lv42) { lv42.sub = lsub; }
        save();
      }
      closeModal();
      if (ltab) { setTab(ltab); }
      return;
    }
    /* v94c — 로비 '구단 정보' 시트 접기/펼치기 */
    if (act === 'lobbyhome') {
      lobbyMoreOpen = !lobbyMoreOpen;
      var lmW = document.querySelector('#screen-home .lobby-more');
      if (lmW) {
        lmW.classList.toggle('open', lobbyMoreOpen);
        t.setAttribute('aria-expanded', lobbyMoreOpen ? 'true' : 'false');
      }
      return;
    }
    /* v68 — 히어로 보조 버튼: 아래 '구단 정보' 섬의 순위표·스카우팅 카드로 부드럽게 이동 */
    if (act === 'scrollto') {
      var scId = t.getAttribute('data-to'), scEl = scId ? document.getElementById(scId) : null;
      var scMain = document.getElementById('main');
      /* v94c — 접힌 시트 안의 카드로 가는 칩은 먼저 시트를 펼친다 */
      var lmBox = document.querySelector('#screen-home .lobby-more');
      if (scEl && lmBox && !lmBox.classList.contains('open') && lmBox.contains(scEl)) {
        lobbyMoreOpen = true;
        lmBox.classList.add('open');
        var lmTg = lmBox.querySelector('.lm-toggle');
        if (lmTg) { lmTg.setAttribute('aria-expanded', 'true'); }
      }
      if (scEl && scMain) {
        var scR = scEl.getBoundingClientRect(), scM = scMain.getBoundingClientRect();
        var scTop = Math.max(0, scMain.scrollTop + scR.top - scM.top - 6);
        if (scMain.scrollTo) { scMain.scrollTo({ top: scTop, behavior: 'smooth' }); } else { scMain.scrollTop = scTop; }
      }
      return;
    }
    /* v21b ⑥ — 초보자 가이드: 열기 / 접기 / 다시 보지 않기 */
    if (act === 'guidego') {
      var gtab = t.getAttribute('data-tab'), gmk = t.getAttribute('data-k');
      if (gmk) { guideMark(gmk); }
      if (gtab) { closeModal(); setTab(gtab); }
      return;
    }
    /* v47 — 초보 감독 도감(3탭) · 경기 중 전술 팁 토글 · 1줄 힌트 닫기 */
    if (act === 'guidesheet') { guideSheet(); return; }
    /* v92 — 오프닝 다시 보기(초보자 가이드 시트). 시트를 닫고 4컷을 다시 띄운다 */
    if (act === 'opening') { closeModal(); opOpen(false); return; }
    if (act === 'guidebook') { guideBookModal(); return; }
    if (act === 'gbtab') { guideBookModal(t.getAttribute('data-t') || 'tac'); return; }
    if (act === 'tiptoggle') {
      var gtp = guideState();
      gtp.tips = !guideTipsOn();
      save();
      if (DS.Match && DS.Match.setTips) { DS.Match.setTips(gtp.tips); }
      guideBookModal();
      toast(gtp.tips ? '경기 중 전술 팁을 켰습니다' : '경기 중 전술 팁을 껐습니다');
      return;
    }
    if (act === 'hintclose') {
      var ghc = guideState();
      if (!ghc.hide) { ghc.hide = {}; }
      ghc.hide[t.getAttribute('data-k') || 'squad'] = 1;
      save();
      renderAll();
      return;
    }
    /* 경기 중 힌트 바 닫기(이번 경기만) */
    if (act === 'tipclose') {
      if (DS.Match && DS.Match.hideTip) { DS.Match.hideTip(); }
      return;
    }
    if (act === 'secrep') {
      if (DS.Match && DS.Match.applySecReport) { DS.Match.applySecReport(); }
      return;
    }
    if (act === 'secrepclose') {
      if (DS.Match && DS.Match.dismissSecReport) { DS.Match.dismissSecReport(); }
      return;
    }
    if (act === 'guidefold') { guideState().open = false; save(); renderHome(); return; }
    if (act === 'guideopen') { guideState().open = true; save(); renderHome(); return; }
    /* ═════════ v89 — 구단 비서 ═════════ */
    if (act === 'secretary') { secretarySheet(); return; }
    if (act === 'secroom') {
      secBriefMark();
      secAnimatedClose(function () {
        renderHeader();
        if (currentTab === 'home') { renderHome(); }
        secretarySheet();
      });
      return;
    }
    if (act === 'secclose') { secBriefClose(); return; }
    /* ═════════ v91 — 창단식 위자드 ═════════ */
    if (act === 'fdcountry') { fdCountryPick(t.getAttribute('data-c')); return; }
    if (act === 'fdchip') {
      var fdD = fdDraft();
      fdD.name = (t.getAttribute('data-n') || '').slice(0, fdNameMax());
      var fdI = document.getElementById('fdw-name');
      if (fdI) { fdI.value = fdD.name; }
      fdPaint();
      return;
    }
    if (act === 'fdshirt') { fdDraft().shirt = t.getAttribute('data-c'); fdPaint(); return; }
    if (act === 'fdshorts') { fdDraft().shorts = t.getAttribute('data-c'); fdPaint(); return; }
    if (act === 'fdemb') { fdDraft().emblem = t.getAttribute('data-e'); fdPaint(); return; }
    if (act === 'fddone') { fdDone(); return; }
    if (act === 'fdskip') { fdSkip(); return; }
    /* v102 — 창단식 2·3단계 */
    if (act === 'fdmpick') { fdMgrPick(t.getAttribute('data-id')); return; }
    if (act === 'fdmgrlater') { fdMgrLater(); return; }
    if (act === 'fdmgrad') { fdMgrAdReroll(); return; }
    if (act === 'fddflip') { fdDraftFlip(t.getAttribute('data-i'), t); return; }
    if (act === 'fddreroll') { fdDraftRerollNow(); return; }
    if (act === 'fddad') { fdDraftAdReroll(); return; }
    if (act === 'fddraftdone') { fdDraftDone(); return; }
    if (act === 'fdbrief') { fdDraftCards = null; secState().tut.step = 0; secTutOpen(0); return; }
    /* 보고 행 → 비서가 내려간 뒤 그 자리로 (시트가 오버레이에 가리지 않게) */
    if (act === 'secjump') {
      var jAct = t.getAttribute('data-a');
      if (!jAct) { return; }
      secBriefMark();
      /* v102 — 첫 브리핑에서 항목을 눌러 이동했으면 그 브리핑은 본 것으로 본다(다시 열리지 않게) */
      try {
        if (document.querySelector('#m-sec .sec--a .sec-tut')) {
          var xt = secState();
          xt.tut.done = true; xt.tut.step = 0; xt.tut.runs = (xt.tut.runs || 0) + 1;
          save();
        }
      } catch (eJump) { /* 무시 */ }
      secAnimatedClose(function () {
        onAction(jAct, t);
      });
      return;
    }
    /* 특별 이벤트 보고 — [나중에]는 이번 라운드 배너만 내리고, [확인]은 이벤트를 연다 */
    if (act === 'seclater') {
      secState().hide = S.round;
      save();
      secAnimatedClose(function () { renderHome(); });
      return;
    }
    if (act === 'seceventgo') {
      var evk = t.getAttribute('data-k');
      secBriefMark();
      secAnimatedClose(function () {
        renderHeader();
        if (currentTab === 'home') { renderHome(); }
        global.setTimeout(function () {
          onAction(evk === 'story' ? 'storyopen' : 'eventopen', t);
        }, 60);
      });
      return;
    }
    if (act === 'secbanner') {
      var xb = secState();
      if (S.lastReport && xb.brief !== S.round && secShowBrief()) { return; }
      if (secTopEvent() && secShowEventBrief()) { return; }
      if (S.lastReport && secShowBrief()) { return; }
      secretarySheet();
      return;
    }
    if (act === 'sechide') { secState().hide = S.round; save(); renderHome(); return; }
    if (act === 'sectnext') {
      var stn = secState();
      if (stn.tut.step >= secTutDef().length - 1) { secTutFinish(); }
      else { secTutOpen(stn.tut.step + 1); }
      return;
    }
    if (act === 'sectprev') { secTutOpen((secState().tut.step || 0) - 1); return; }
    if (act === 'sectskip') { secTutFinish(); return; }
    if (act === 'sectreplay') { closeModal(); secTutOpen(0); return; }
    if (act === 'secpick') { secPick(t.getAttribute('data-id')); return; }
    if (act === 'secunlock') {
      if (!adminOn()) { return; }
      var si, ux = secState();
      for (si = 0; si < DS.SECRETARIES.length; si++) {
        if (ux.unlocked.indexOf(DS.SECRETARIES[si].id) < 0) { ux.unlocked.push(DS.SECRETARIES[si].id); }
      }
      save();
      renderHeader();
      secretarySheet();
      toast('🔧 관리자 — 스페셜 비서 ' + (DS.SECRETARIES.length - 1) + '명 전체 해금');
      return;
    }
    if (act === 'guidehide') { var gs = guideState(); gs.hidden = true; gs.open = false; save(); renderHome(); return; }

    if (act === 'player') {
      id = t.getAttribute('data-id');
      var pp = byId(id) || youthById(id) || null;
      if (pp) { playerModal(pp, { market: t.getAttribute('data-cmp') === '1', cmp: t.getAttribute('data-cmp') === '1' }); }
      return;
    }
    if (act === 'backup') { id = t.getAttribute('data-id'); if (selId) { swapSlot(id, findBestSlot(id)); return; } var bp = byId(id); if (bp) { playerModal(bp); } return; }

    if (act === 'ctac') {
      var ck3 = t.getAttribute('data-k'), cv = parseInt(t.getAttribute('data-v'), 10);
      if (!S.ctac) { S.ctac = { line: 50, press: 50, wide: 50 }; }
      if ((ck3 === 'line' || ck3 === 'press' || ck3 === 'wide') && !isNaN(cv)) {
        S.ctac[ck3] = clamp(cv, 0, 100);
        ctacTouchSync();          /* v123 — 터치라인 지시(드로어)도 같은 값으로 */
        save();
        renderSquad();
        var rowName = ck3 === 'line' ? '수비 라인' : (ck3 === 'press' ? '압박 강도' : '측면 전개');
        toast(rowName + ' 지시 저장 · 경기 엔진에 바로 반영');
      }
      return;
    }
    /* v40 — 원터치 프리셋 · 내 전술 1슬롯 저장/불러오기 */
    /* v123 — 공격 성향(마이팀 전술·지시) → 경기 중 터치라인 지시와 같은 S.touch.mentality */
    if (act === 'ctactouch') {
      var tk2 = t.getAttribute('data-k'), tv2 = t.getAttribute('data-v');
      if (tk2 === 'mentality' && touchValid('mentality', tv2, null)) {
        if (!S.touch || typeof S.touch !== 'object') { S.touch = touchInit(); }
        S.touch.mentality = tv2;
        save();
        if (DS.Match && DS.Match.running && DS.Match.setTouch) { DS.Match.setTouch('mentality', tv2); }
        renderSquad();
        toast('공격 성향 · ' + MEN_KO[tv2] + ' 저장 · 경기 엔진에 바로 반영');
      }
      return;
    }
    if (act === 'ctacpreset') {
      var pk = t.getAttribute('data-k'), pr = null, pi;
      for (pi = 0; pi < CTAC_PRESETS.length; pi++) { if (CTAC_PRESETS[pi].k === pk) { pr = CTAC_PRESETS[pi]; } }
      if (pr) { ctacApply({ line: pr.v.line, press: pr.v.press, wide: pr.v.wide, m: pr.m }, '[' + pr.name + '] 프리셋 적용 · 경기 엔진에 바로 반영'); }
      return;
    }
    if (act === 'ctacsave') {
      var cn1 = parseInt(t.getAttribute('data-n'), 10) || 1;
      if (cn1 > 1 && !(DS.IAP && DS.IAP.presetSlots && DS.IAP.presetSlots() >= cn1)) { toast('슬롯 ' + cn1 + '은 감독 편의 패스가 필요합니다'); return; }
      ctacTouchSync();          /* v123 — 저장 직전에 터치라인 지시도 맞춰 둔다 */
      ctacSlotSet(cn1, { line: ctacVal('line'), press: ctacVal('press'), wide: ctacVal('wide'),
        touch: { line: (S.touch && S.touch.line) || null, pressing: (S.touch && S.touch.pressing) || null,
          mentality: (S.touch && S.touch.mentality) || null },
        at: Date.now() });
      save();
      renderSquad();
      toast('현재 전술을 ' + cn1 + '번 칸에 담았습니다');
      return;
    }
    if (act === 'ctacload') {
      var cn2 = parseInt(t.getAttribute('data-n'), 10) || 1;
      var csv = ctacSlotGet(cn2);
      if (!csv) { toast('저장된 전술이 없습니다.'); return; }
      ctacApply(csv, cn2 + '번 칸 전술 불러오기 · 경기 엔진에 바로 반영');
      return;
    }
    if (act === 'tutnext') { var ts1 = tutState(); if (ts1.step >= TUT_STEPS.length - 1) { tutFinish(true); toast('가이드 완료 · 경기를 시작합니다'); } else { tutOpen(ts1.step + 1); } return; }
    if (act === 'tutprev') { tutOpen(tutState().step - 1); return; }
    if (act === 'tutskip') { tutFinish(true); toast('가이드를 건너뜁니다 · 마이팀에서 다시 볼 수 있어요'); return; }
    if (act === 'tutreplay') {
      var tr1 = tutState(); tr1.done = false; tr1.step = 0; save();
      if (DS.Match && DS.Match.running) { if (DS.Match.pause) { DS.Match.pause(); } tutOpen(0); toast('코치마크를 다시 켰습니다'); }
      else { toast('다음 공식전에서 코치마크가 다시 나옵니다'); }
      return;
    }
    if (act === 'formation') { doFormation(t.getAttribute('data-f')); return; }

    if (act === 'mgrmodal') { managerRoom(); return; }
    if (act === 'mgrset') {
      id = t.getAttribute('data-id');
      if (!id || S.managers.indexOf(id) < 0) { return; }
      S.manager = id;
      /* v117 — 새 감독의 고유 3개 밖에 서 있었다면 그 감독의 대형으로 맞춘다 */
      var movedF = ensureMgrFormation(true);
      save(); renderAll(); managerRoom();
      toast(DS.managerOf(id).name + ' 감독 선임' + (movedF ? ' · ' + S.formation + ' 로 자동 조정' : ''));
      return;
    }
    if (act === 'mgrsign') {
      /* v99 ③ — 바로 선임하지 않고 협상(밀당) 화면을 연다 */
      negoStart('manager', t.getAttribute('data-id'));
      return;
    }
    if (act === 'negooffer') { negoOffer(); return; }
    if (act === 'negocounter') { negoCounter(); return; }
    if (act === 'negostamp') { negoStamp(); return; }
    if (act === 'negocancel') { negoCancel(); return; }
    if (act === 'mgrreroll') {
      if (S.money < REROLL_COST) { toast('금화가 부족합니다.'); return; }
      S.money -= REROLL_COST;
      pickMgrCandidates(); save(); renderAll(); managerRoom();
      toast('감독 후보를 새로 뽑았습니다.');
      return;
    }
    if (act === 'mgrform') {
      closeModal();
      doFormation(mgr().formation);
      return;
    }
    if (act === 'autolineup') {
      S.lineup = autoLineup(S.squad, S.formation);
      S.bench = autoBench(S.squad, S.lineup);
      autoRoles(); selId = null; save(); renderAll();
      toast('최적 라인업으로 자동 배치했습니다.'); return;
    }
    if (act === 'bench') {
      id = t.getAttribute('data-id');
      selId = (selId === id) ? null : id;
      renderSquad();
      if (selId) { toast('피치에서 바꿀 선수를 선택하세요.'); }
      return;
    }
    if (act === 'starter') {
      var slot = parseInt(t.getAttribute('data-slot'), 10);
      id = t.getAttribute('data-id');
      if (selId) { swapSlot(selId, slot); return; }
      if (!id) { toast('빈 자리입니다. 벤치 선수를 먼저 선택하세요.'); return; }
      var sp = byId(id); if (sp) { playerModal(sp); } return;
    }

    if (act === 'deck') { deckDraft = S.deck.slice(); deckModal(); return; }
    if (act === 'mudex') { muDexSheet(); return; }
    if (act === 'deckpick') {
      if (!deckDraft) { deckDraft = S.deck.slice(); }
      var dk = t.getAttribute('data-k'), di = deckDraft.indexOf(dk);
      if (di >= 0) { if (deckDraft.length <= 1) { toast('최소 1장은 필요합니다.'); return; } deckDraft.splice(di, 1); }
      else if (deckDraft.length >= 6) { toast('덱은 6장까지입니다. 하나를 빼세요.'); return; }
      else { deckDraft.push(dk); }
      deckModal(); return;
    }
    if (act === 'decksave') {
      if (!deckDraft.length) { return; }
      S.deck = deckDraft.slice();
      save(); closeModal(); renderAll();
      toast('전술 카드 덱 ' + S.deck.length + '장 편성 완료'); return;
    }

    if (act === 'rolesheet') { rolePick = null; roleModal(); return; }
    if (act === 'roleopen') { rolePick = t.getAttribute('data-k'); roleModal(); return; }
    if (act === 'roleset') {
      S.roles[t.getAttribute('data-k')] = t.getAttribute('data-id');
      rolePick = null; save(); renderSquad(); roleModal(); toast('역할을 지정했습니다.'); return;
    }
    if (act === 'autorole') { autoRoles(); save(); renderSquad(); roleModal(); toast('능력치 기준으로 지정했습니다.'); return; }

    if (act === 'sqpane') {
      var pk = t.getAttribute('data-k');
      if (pk === 'form' || pk === 'tac' || pk === 'deck' || pk === 'team') { sqPane = pk; renderSquad(); }
      return true;
    }
    if (act === 'uimode') {
      S.uiMode = t.getAttribute('data-v') === 'master' ? 'master' : 'basic';
      save();
      renderSquad();
      toast(S.uiMode === 'master' ? '마스터 모드 · 세부 전술 표시' : '기본 모드 · 간단 표시');
      return;
    }
    if (act === 'evolvelist') { evolveListModal(); return; }
    if (act === 'evolve') { var ep = byId(t.getAttribute('data-id')); if (ep) { evolveModal(ep); } return; }
    if (act === 'evolvepick') { doEvolve(byId(t.getAttribute('data-p')), t.getAttribute('data-k')); return; }

    /* v51 — 시설 버튼은 바로 차감하지 않고 확인 모달을 거친다 */
    /* v53 — 시설 건설/증축 액션은 없어졌다(클럽하우스 시설 키우기 제거). 옛 버튼·세이브는 조용히 무시 */
    if (act === 'facility' || act === 'facilitygo') { toast('시설 키우기는 v53에서 정리했습니다. 구단 운영은 감독 스킬·전술 연구소·스폰서로 이뤄집니다.'); return; }
    /* v25 — 체력 회복 · 무료 휴식 */
    if (act === 'rest') { restTeam(); return; }
    if (act === 'roletoggle') { clubRoleOpen = !clubRoleOpen; renderClub(); return; }
    if (act === 'condrest') {
      /* v25c (L7) — 클럽 탭의 인라인 회복 카드에서 누른 것이면 경기 예약(pendingStart)이 없다.
         그때까지 킥오프 모달을 열면 클럽에서 경기가 시작될 수 있으니, 회복만 하고 끝낸다. */
      var hadPending = !!pendingStart;
      var rested = restTeam();
      if (hadPending) {
        openConditionModal(pendingStart.kind, pendingStart.opt);
      } else if (rested) {
        renderAll();
      }
      return;
    }
    if (act === 'conddrink') {
      if (S.money < DRINK_PRICE) { toast('금화가 부족합니다.'); return; }
      S.money -= DRINK_PRICE;
      var cg = DS.V106.drinkGain;
      teamCond(cg, { tiredBonus: DS.V106.drinkTiredBonus, tiredBelow: 40 });
      save();
      if (pendingStart) { openConditionModal(pendingStart.kind, pendingStart.opt); }
      else { renderAll(); }
      toast('체력 드링크 · 전원 체력 +' + cg + ' (지친 선수 +' + (cg + DS.V106.drinkTiredBonus) + ') · 평균 ' + S.condition);
      return;
    }
    if (act === 'condclub') { closeModal(); setTab('club'); return; }
    /* v98 ⑩ · ⑪ — 보상형 광고 */
    if (act === 'adsheet') { adSheet(); return; }
    if (act === 'adgold') { startAdReward('gold'); return; }
    if (act === 'adcond') { startAdReward('cond'); return; }
    if (act === 'condgo') {
      if (!pendingStart) { closeModal(); return; }
      var ps = pendingStart;
      pendingStart = null;
      closeModal();
      startMatch(ps.kind, ps.opt);
      return;
    }

    /* ── v21: 이적시장 ── */
    if (act === 'sign') { negoStart('player', t.getAttribute('data-id')); return; }
    if (act === 'nego') { doNegotiate(t.getAttribute('data-id')); return; }
    /* v44 — 정원 초과 동선 · 유소년 승격식 */
    if (act === 'releasefor') {
      var pend = t.getAttribute('data-pending') || '', pp = pend ? pend.split(':') : null;
      releaseFor(t.getAttribute('data-id'), pp && pp[0] ? { kind: pp[0], id: pp.slice(1).join(':') } : null);
      return;
    }
    /* v105 (B6) — 마이팀 성인 선수 방출: 목록 → 확인 모달 → 실행 */
    if (act === 'releaselist') { openReleaseList(); return; }
    if (act === 'releaseask') { openReleaseAsk(t.getAttribute('data-id')); return; }
    if (act === 'releaseok') {
      var rok = byId(t.getAttribute('data-id'));
      if (!rok) { closeModal(); return; }
      releaseFor(rok.id, null);
      return;
    }
    if (act === 'cerpromote') { doCeremonyPromote(t.getAttribute('data-id')); return; }
    if (act === 'cerclose') { closeModal(); return; }
    if (act === 'youthceremony') { openYouthCeremony(); return; }
    if (act === 'list') { doListPlayer(t.getAttribute('data-id')); return; }
    if (act === 'unlist') { doUnlistPlayer(t.getAttribute('data-id')); return; }
    if (act === 'sellnow') { doSellNow(t.getAttribute('data-id')); return; }
    if (act === 'mktrefresh') {
      if (!mktOpen()) { toast('이적시장이 마감됐습니다 · ' + mktNextLabel()); return; }
      if (S.money < scoutCost(MKT_REROLL)) { toast('자금이 부족합니다.'); return; }
      S.money -= scoutCost(MKT_REROLL);
      S.transfer.listings = freshMarketListings(MKT_SIZE, (S.season || 1) * 1000 + (S.round || 0) + Math.floor(Math.random() * 9000), { round: S.round });
      S.transfer.season = S.season; S.transfer.round = S.round;
      S.transfer.window = mktWindowKey();
      save(); renderShop(); toast('매물을 새로 불러왔습니다.'); return;
    }

    /* ── v21: 유소년 아카데미 ── */
    if (act === 'youthpick') {
      youthSel.id = t.getAttribute('data-id');
      var yp0 = youthById(youthSel.id);
      if (yp0) { youthSel.pos = yp0.pos; }
      renderClub(); return;
    }
    if (act === 'youthpos') { youthSel.pos = t.getAttribute('data-k'); renderClub(); return; }
    if (act === 'youthcoach') { doYouthCoach(); return; }
    if (act === 'youthpromote') { doYouthPromote(youthSel.id); return; }
    if (act === 'youthreserve') { doYouthReserve(t.getAttribute('data-id') || youthSel.id); return; }
    if (act === 'youthsell') { doYouthSell(youthSel.id); return; }
    if (act === 'youthreroll') { doYouthReroll(); return; }
    /* v56 — 유소년 졸업 결정(2군 잔류 / 매각 & 새 유소년) */
    if (act === 'ygradopen') { openYouthGrad(); return; }
    if (act === 'ygrad') {
      if (t.getAttribute('data-k') === 'keep') { doYouthGradKeep(t.getAttribute('data-id')); }
      else { doYouthGradSell(t.getAttribute('data-id')); }
      return;
    }
    if (act === 'traincourse') {
      var ck0 = t.getAttribute('data-k');
      trainSel.course = (trainSel.course === ck0) ? null : ck0;
      renderClub();
      return;
    }
    if (act === 'trainmenu') {
      /* 옛 버튼이 남아 있는 화면에서 눌러도 코스 선택으로 이어진다 */
      var ck1 = t.getAttribute('data-k');
      trainSel.course = (trainSel.course === ck1) ? null : ck1;
      renderClub(); return;
    }
    if (act === 'trainrun') { doTrain(); return; }
    if (act === 'sponsor') {
      /* v106 — 기본 스폰서 폐지. 옛 화면의 버튼이 남아 있어도 계약 없이 안내만 한다 */
      toast('기본 스폰서는 v106에서 정리됐습니다. 시즌 스폰서 계약(승리 수당형·관중 수익형·유망주 지원형)을 쓰세요.');
      return;
    }
    if (act === 'kit') {
      S.club.kit.shirt = t.getAttribute('data-c');
      S.club.kit.trim = DS.Art.shade(S.club.kit.shirt, 80);
      S.dex.kits[S.club.kit.shirt] = 1;
      save(); renderAll(); return;
    }
    if (act === 'shorts') { S.club.kit.shorts = t.getAttribute('data-c'); save(); renderAll(); return; }
    if (act === 'emblem') { S.club.emblem = t.getAttribute('data-e'); S.dex.emblems[S.club.emblem] = 1; save(); renderAll(); return; }
    if (act === 'rename') {
      var inp = document.getElementById('club-name-input');
      if (!inp) { return; }
      var name = (inp.value || '').trim();
      if (name.length < 2) { toast('구단명은 2자 이상이어야 합니다.'); return; }
      S.club.name = name.slice(0, 12);
      save(); renderAll(); toast('구단명 변경 완료'); return;
    }

    /* v51 — 포지션 변경: 칩 선택(부분 갱신) → 확인 버튼(차감·적용) */
    if (act === 'pospick') {
      var pcp = byId(t.getAttribute('data-id'));
      if (!pcp) { return; }
      posPick = { id: pcp.id, pos: t.getAttribute('data-pos') };
      paintPosPick(pcp, posPick.pos);
      return;
    }
    if (act === 'poschange') { doPosChange(byId(t.getAttribute('data-id')), t.getAttribute('data-pos')); return; }

    if (act === 'saveplayer') {
      var pid = t.getAttribute('data-id'), p = byId(pid);
      if (!p) { return; }
      var ni = document.getElementById('pd-name'), nu = document.getElementById('pd-num');
      if (ni) {
        var nm = (ni.value || '').trim();
        if (nm.length < 2) { toast('이름은 2자 이상이어야 합니다.'); return; }
        delete S.dex.players[p.name];
        p.name = nm.slice(0, 8);
        S.dex.players[p.name] = 1;
      }
      if (nu) {
        var no = parseInt(nu.value, 10);
        if (isNaN(no) || no < 1 || no > 99) { toast('등번호는 1~99 사이입니다.'); return; }
        p.number = no;
      }
      save(); playerModal(p); renderAll(); toast('선수 정보를 저장했습니다.'); return;
    }

    if (act === 'scoutpick') {
      var cand = byId(t.getAttribute('data-id'));
      if (!cand) { return; }
      ioState = { candId: cand.id, outId: null };
      scoutModal(cand); return;
    }
    if (act === 'outpick') { ioState.outId = t.getAttribute('data-id'); scoutModal(byId(ioState.candId)); return; }
    if (act === 'scoutconfirm') { doScoutConfirm(); return; }
    if (act === 'reroll') {
      if (S.money < scoutCost(REROLL_COST)) { toast('금화가 부족합니다.'); return; }
      S.money -= scoutCost(REROLL_COST); rollScout(); save(); renderAll(); toast('리스트를 갱신했습니다.'); return;
    }
    if (act === 'normalScout') { doScoutNormal(); return; }
    if (act === 'item') {
      var kk = t.getAttribute('data-k');
      if (kk === 'drink') { if (S.money < DRINK_PRICE) { toast('금화가 부족합니다.'); return; } S.money -= DRINK_PRICE; teamCond(DS.V106.drinkGain, { tiredBonus: DS.V106.drinkTiredBonus, tiredBelow: 40 }); save(); renderAll(); toast('체력 드링크 · 전원 체력 +' + DS.V106.drinkGain + ' · 평균 ' + S.condition); }
      else { if (S.money < 900) { toast('금화가 부족합니다.'); return; } S.money -= 900; teamCond(12); save(); renderAll(); toast('회복 파티 · 전원 체력 +12'); }
      return;
    }

    if (act === 'kickoff') {
      /* v17 — 첫 사용자 터치에서 오디오 문을 연다 (모바일 자동재생 정책) */
      if (DS.Match && DS.Match.audioUnlock) { DS.Match.audioUnlock(); }
      /* v68 — 가이드 모달 등 시트에서 바로 킥오프해도 경기 화면을 가리지 않게 */
      closeModal();
      /* v79 — FA컵 게이트가 열렸으면 기본 킥오프가 FA컵으로 간다 */
      startMatch(nextMatchKind() === 'cup' ? 'cup' : 'league'); return;
    }
    /* ── v79 — 관리자 모드(로고 5번 터치) · 경기 스킵 ── */
    if (act === 'admintap') { adminTap(); return; }
    /* v94 — 구단 상점(테스트 기간 · 관리자 모드에서만) */
    if (act === 'iap') {
      if (!DS.IAP) { toast('상점을 불러오지 못했습니다.'); return; }
      if (!DS.IAP.visible()) { toast('상점은 테스트 기간 동안 관리자 모드에서만 열립니다.'); return; }
      DS.IAP.open(t.getAttribute('data-tab') || 'sec', t.getAttribute('data-id') || null);
      return;
    }
    /* v94 — 감독 편의 패스: 하위·친선 경기 원터치 시뮬(실제 엔진 90분) */
    if (act === 'quicksim') {
      if (!iapOwns('pass_coach')) { toast('감독 편의 패스가 필요합니다 · 상점에서 해금'); return; }
      if (DS.Match && DS.Match.running && DS.Match.skipToEnd) {
        if (!quickSimEligible(LIVE_KIND)) { toast('이 경기는 빠른 진행 대상이 아닙니다'); return; }
        DS.Match.skipToEnd();
        closeMatchOverlays();
        toast('⏭ 빠른 진행 — 90분을 실제 엔진으로 돌렸습니다');
        return;
      }
      var qk = nextMatchKind();
      if (qk === 'none') { toast('지금은 치를 경기가 없습니다.'); return; }
      var qn = qk === 'cup' ? 'cup' : 'league';
      if (!quickSimEligible(qn)) { toast('빠른 진행은 친선·하위 경기에서만 됩니다'); return; }
      startMatch(qn, { quickSim: true });
      return;
    }
    if (act === 'adminskip') {
      if (!adminOn()) { toast('관리자 모드가 꺼져 있습니다.'); return; }
      closeModal();
      adminSkipNext();
      return;
    }
    if (act === 'challenge') { startMatch('challenge'); return; }
    /* ── v24 — 유저 대전 (비동기 PvP) ── */
    if (act === 'pvpmycode') { pvpMyCodeModal(); return; }
    if (act === 'pvpcopy') {
      var pvWhich = t.getAttribute('data-which');
      var pvField = document.getElementById(pvWhich === 'code' ? 'pvp-code' : 'pvp-link');
      var pvVal = pvField ? pvField.value : '';
      copyText(pvVal, function (ok) {
        toast(ok ? '복사했습니다. 카톡에 붙여넣으세요.' : '복사가 막혔습니다. 입력창을 길게 눌러 직접 복사하세요.');
      });
      return;
    }
    if (act === 'pvpenter') {
      setSheet('상대 구단 코드로 도전',
        '<div class="tiny muted" style="margin-bottom:6px">친구에게 받은 구단 코드나 링크(?vs=)를 붙여넣으세요. 링크 전체를 넣어도 됩니다.</div>' +
        '<textarea class="pvp-input" id="pvp-in" rows="4" spellcheck="false" autocomplete="off" placeholder="DSP1-... 또는 https://...?vs=DSP1-..."></textarea>' +
        '<div class="row" style="gap:5px;margin-top:6px">' +
        '<button class="btn primary" data-act="pvpdecode">코드 확인</button>' +
        '<button class="btn ghost" data-act="closemodal">닫기</button></div>' +
        '<div class="tiny muted" style="margin-top:6px">· 코드에는 구단명 · 포메이션 · 전술 · 선수 18명(선발 11 + 벤치 7)이 담깁니다.<br>· 16명 이하 구버전 코드는 부족한 벤치 자리만 아카데미 선수로 채웁니다.<br>· 비정상 수치(스탯·레벨)는 자동으로 상한 처리됩니다.<br>· 리그 승점·일정에는 영향이 없습니다.</div>');
      return;
    }
    if (act === 'pvpdecode') {
      var pvpIn = document.getElementById('pvp-in');
      var pvpRaw = pvpIn ? pvpIn.value : '';
      var pvpRes = DS.Pvp.importSquadCode(pvpRaw);
      if (!pvpRes.ok) { toast(pvpRes.error); return; }
      pvpPreview = { snap: pvpRes.snap, code: pvpRes.code };
      pvpChallengeModal(pvpRes.snap, '붙여넣은 코드를 확인했습니다.');
      return;
    }
    if (act === 'pvprival') {
      var prKey = t.getAttribute('data-k'), prList = DS.Pvp.presets(), pi;
      for (pi = 0; pi < prList.length; pi++) {
        if (prList[pi].key === prKey) {
          pvpPreview = { snap: prList[pi].snap, code: prList[pi].code };
          pvpChallengeModal(prList[pi].snap, prList[pi].tag + ' · ' + prList[pi].desc);
          return;
        }
      }
      return;
    }
    if (act === 'pvpstart') {
      if (!pvpPreview) { toast('상대 구단 정보가 없습니다. 코드를 다시 넣어 주세요.'); return; }
      var pvpSnap = pvpPreview.snap;
      closeModal();
      startPvp(pvpSnap);
      return;
    }
    if (act === 'smatch') {
      var key2 = t.getAttribute('data-k'), list = smatchList(), i2;
      for (i2 = 0; i2 < list.length; i2++) {
        if (list[i2].key === key2) {
          /* v80 — S4 는 DS.TEAMS 에 없는 합성 구단(카운터 FC)이므로 팀 객체를 그대로 넘긴다 */
          if (list[i2].s4) { startMatch('smatch', { team: list[i2].team, s4: true }); return; }
          startMatch('smatch', { teamId: list[i2].team.id });
          return;
        }
      }
      return;
    }
    if (act === 'smatchticket') {
      if (S.money < 800) { toast('금화가 부족합니다.'); return; }
      S.money -= 800; S.smatchTickets++; save(); renderAll(); toast('S매치 이용권 +1'); return;
    }
    if (act === 'newseason') { if (!S.seasonOver) { return; } closeModal(); newSeason(); return; }
    if (act === 'report') { if (S.lastReport) { showReport(S.lastReport); } return; }
    if (act === 'seasonreview') { openSeasonReview(); return; }
    /* ── v41 시즌 콘텐츠 4종 ── */
    if (act === 'cupstart') { closeModal(); startMatch('cup'); return; }
    if (act === 'cupbracket') { setSheet('FA컵 대진표 · 1·2부 32강', cupBracketHTML(), 'bk-sheet'); return; }
    if (act === 'hofopen') { setSheet('명예의 전당', hofAllHTML(), 'hof-sheet'); return; }
    if (act === 'eventopen') { openLockerEvent(); return; }
    if (act === 'eventpick') { pickEventOption(parseInt(t.getAttribute('data-i'), 10) || 0); return; }
    if (act === 'smatchchal') {
      var thk = t.getAttribute('data-k'), thi;
      for (thi = 0; thi < SM_THEMES.length; thi++) {
        if (SM_THEMES[thi].id === thk) {
          startMatch('smatch', { team: SM_THEMES[thi], themeId: thk, weekly: smWeeklyTheme().id === thk });
          return;
        }
      }
      return;
    }
    if (act === 'divview') {
      var dv = parseInt(t.getAttribute('data-v'), 10);
      if (dv === 1 || dv === 2) { S.divView = dv; save(); renderHome(); }
      return;
    }

    if (act === 'playcard') {
      var ck = t.getAttribute('data-k');
      var ok = DS.Match ? DS.Match.playCard(ck) : false;
      if (!ok) {
        var hs = DS.Match && DS.Match.handState ? DS.Match.handState() : null;
        toast(hs && hs.usesLeft === 0 ? '이번 경기는 개입 ' + (hs.limit || 6) + '회를 모두 사용했습니다.' : '모멘텀이 부족합니다.');
      }
      return;
    }
    if (act === 'speed') {
      v = parseInt(t.getAttribute('data-v'), 10);
      if (DS.Match) { DS.Match.setSpeed(v); }
      var sib = document.querySelectorAll('#m-speeds button');
      for (j = 0; j < sib.length; j++) { sib[j].classList.toggle('on', sib[j] === t); }
      return;
    }
    if (act === 'cutintoggle') {
      /* v62 — 원치 않는 유저는 끌 수 있다. 설정은 localStorage 에 남아 다음 경기에도 유지 */
      var cOn = DS.Match && DS.Match.setCutin ? DS.Match.setCutin() : true;
      if (t && t.textContent !== undefined) {
        t.textContent = '컷인 ' + (cOn ? 'ON' : 'OFF');
        t.classList.toggle('on', cOn);
      }
      toast(cOn ? '웹툰 컷인 ON — 골·선방·헤더 순간에 카드가 뜹니다.' : '웹툰 컷인 OFF — 경기 화면만 봅니다.');
      return;
    }
    if (act === 'touchdrawer') {
      var tdr = document.getElementById('m-touch');
      var tstrip = document.getElementById('m-tl-strip');
      if (!tdr) { return; }
      var openNow = !tdr.classList.contains('on');
      tdr.classList.toggle('on', openNow);
      if (tstrip) { tstrip.classList.toggle('on', openNow); }
      return;
    }
    if (act === 'touch') {
      var tk = t.getAttribute('data-k'), tv = t.getAttribute('data-v');
      if (DS.Match && DS.Match.setTouch) {
        DS.Match.setTouch(tk, tv);
        var stT = DS.Match.touchState ? DS.Match.touchState() : null;
        if (stT) { updateTouchHud(stT); }
        /* v84 — 마지막 지시를 세이브에 남긴다 */
        var stS = DS.Match.touchState ? DS.Match.touchState() : null;
        if (stS) {
          S.touch = { mentality: stS.mentality, pressing: stS.pressing, line: stS.line, focus: stS.focus };
          save();
        }
      }
      return;
    }
    if (act === 'tactics') {
      v = t.getAttribute('data-v');
      S.tactics = v; save();
      if (DS.Match) { DS.Match.setTactics(v); }
      /* v98 ⑥ — 전술 버튼도 터치라인 지시의 '성향'과 같은 상태를 쓴다(경기 밖에서 바꿔도
         다음 킥오프에 그대로 걸리도록 세이브에도 맞춰 둔다). */
      var mentMap = { defense: 'defensive', defensive: 'defensive', balanced: 'balanced',
        attack: 'attacking', attacking: 'attacking', allout: 'allout' };
      if (mentMap[v]) {
        if (!S.touch) { S.touch = touchInit(); }
        S.touch.mentality = mentMap[v];
        save();
        try { renderMatchIdle(); } catch (eTI) { /* 경기 화면이 아니면 무시 */ }
      }
      var sib2 = document.querySelectorAll('#m-tactics button');
      for (j = 0; j < sib2.length; j++) { sib2[j].classList.toggle('on', sib2[j] === t); }
      toast(t.textContent + ' 전술로 전환');
      return;
    }
    if (act === 'auto') {
      var autoOn = (DS.Match && DS.Match.setAuto) ? DS.Match.setAuto(!(DS.Match.isAuto && DS.Match.isAuto())) : false;
      var ab = document.getElementById('m-auto');
      if (ab) { ab.classList.toggle('on', !!autoOn); }
      return;
    }
    if (act === 'snd') {
      if (!DS.Match || !DS.Match.toggleMute) { return; }
      var sm = DS.Match.toggleMute();
      paintSndChip();
      var mb0 = document.getElementById('m-mute');
      if (mb0) { mb0.textContent = sm ? '🔇' : '🔊'; mb0.classList.toggle('off', !!sm); }
      toast(sm ? '소리를 껐습니다' : '소리를 켰습니다');
      return;
    }
    if (act === 'mute') {
      if (!DS.Match || !DS.Match.toggleMute) { return; }
      var mm = DS.Match.toggleMute();
      t.textContent = mm ? '🔇' : '🔊';
      t.classList.toggle('off', !!mm);
      paintSndChip();
      return;
    }
    if (act === 'pause') {
      if (!DS.Match || !DS.Match.running) { return; }
      if (DS.Match.paused) { DS.Match.resume(true); } else { DS.Match.pause(); }
      var pb = document.getElementById('m-pause');
      if (pb) {
        pb.classList.toggle('on', !!DS.Match.paused);
        pb.textContent = DS.Match.paused ? '▶' : 'Ⅱ';
      }
      return;
    }
    if (act === 'exitmatch') {
      if (global.confirm('경기를 중단하고 나가시겠어요?')) { leaveMatchNow(); }
      return;
    }
    if (act === 'rotgo') {
      /* v30 — 완전 가로 전용: 세로에서는 플레이 화면을 열지 않는다.
         가로 잠금을 시도하고, 회전되면 checkRotate()가 안내를 걷힌다. */
      try {
        var de = document.documentElement;
        var lock = function () {
          try {
            if (global.screen && screen.orientation && screen.orientation.lock) {
              var pr = screen.orientation.lock('landscape');
              if (pr && pr['catch']) { pr['catch'](function () {}); }
            }
          } catch (e) { /* 미지원 기기 */ }
        };
        if (de.requestFullscreen) {
          var fr = de.requestFullscreen();
          if (fr && fr.then) { fr.then(lock)['catch'](lock); } else { lock(); }
        } else { lock(); }
      } catch (e2) { /* 미지원 기기 */ }
      toast('가로 화면으로 전환합니다.');
      return;
    }
    if (act === 'isotoggle') {
      /* v63 — 사선 ↔ 기본 시점 전환 (렌더 계층만 교체, 설정은 localStorage 에 유지) */
      if (DS.Match && DS.Match.toggleIso) {
        var isoOn2 = DS.Match.toggleIso();
        var ib = document.getElementById('m-iso');
        if (ib) {
          ib.innerHTML = isoOn2 ? '📐 사선' : '▭ 기본';
          ib.classList.toggle('on', isoOn2);
        }
        toast(isoOn2 ? '사선 뷰 — 비스듬히 내려다보는 대형 피치'
                     : '기본 뷰 — 정면에서 보는 대형 중계 카메라');
      }
      return;
    }
    if (act === 'viewmode') {
      if (DS.Match && DS.Match.toggleView) {
        var vm = DS.Match.toggleView();
        var vb = document.getElementById('m-view');
        if (vb) {
          vb.innerHTML = vm === 'full' ? '🗺 전체' : '📺 중계';
          vb.classList.toggle('on', vm === 'full');
        }
        toast(vm === 'full' ? '전체뷰 — 피치 전체·전술 배치를 한눈에' : '중계뷰 — 공을 따라가는 대형 클로즈업 카메라');
      }
      return;
    }
    if (act === 'subs') { openSubs(false); return; }
    /* ── v28 — 수석코치 하프타임 교체 추천서 ── */
    if (act === 'advopen') {
      if (DS.Match && DS.Match.paused) { openAdvice(false); }
      else { toast('하프타임에만 열 수 있습니다.'); }
      return;
    }
    if (act === 'advstart') {
      if (DS.Match) { DS.Match.resume(); }
      subHalf = false; closeSubs(); return;
    }
    if (act === 'advsubs') { openSubs(true); return; }
    /* v40 → v113 — 하프타임 팀 토크: 고르면 패널을 다시 그리고(선택 표시), 후반 시작 때 배너로 알린다 */
    if (act === 'ttalk' || act === 'wktalk') {
      var ttK = t.getAttribute('data-k');
      if (!DS.Match || !DS.Match.teamTalk) { return; }
      var ttSt = DS.Match.teamTalk(ttK);
      var ttPicked = ttSt && ttSt.key;
      v113Talk.key = ttPicked || null;
      if (document.getElementById('modal') && document.getElementById('modal').classList.contains('on')) {
        /* 시트에서 골랐다 — 시트를 먼저 닫고 기존 추천서·교체창으로 이어간다 */
        closeModal();
        if (ttPicked) { toast(T('후반 팀 토크 · {n} — 후반 시작에 적용됩니다', { n: T(ttSt.name || '') })); }
        v113HalftimeAfter();
        return;
      }
      if (ttPicked) { toast(T('후반 팀 토크 · {n} — 후반 시작에 적용됩니다', { n: T(ttSt.name || '') })); }
      var advNow = DS.Match.adviceState ? DS.Match.adviceState() : null;
      if (subHalf && advNow && document.querySelector('#m-overlay .adv-panel')) { renderAdvice(advNow); }
      else if (subHalf) { openSubs(true); }
      return;
    }
    /* v123 — 하프타임 교체창·추천서의 [🎙 하프타임 팀 토크] 상자를 눌러 시트를 연다 */
    if (act === 'wktalkopen') {
      if (!v113TalkOpen(true)) { toast('지금은 하프타임 팀 토크를 열 수 없습니다.'); }
      return;
    }
    /* v113 — 팀 토크 시트를 건너뛰고 기본값(효과 없음)으로 후반 */
    if (act === 'wktalkskip') {
      if (DS.Match && DS.Match.teamTalk) { DS.Match.teamTalk(''); }
      v113Talk.key = null;
      closeModal();
      v113HalftimeAfter();
      return;
    }
    /* v113 — 주간 디비전 상세·미션 수령·정산 확인 */
    if (act === 'wkopen') { openWkSheet(); return; }
    if (act === 'wkclaim') { wkClaimAct(t.getAttribute('data-k')); return; }
    if (act === 'wksettleok') { closeModal(); if (currentTab === 'home') { renderHome(); } return; }
    if (act === 'advsub') {
      var aOut = t.getAttribute('data-out'), aIn = t.getAttribute('data-in');
      var aSt = DS.Match && DS.Match.adviceState ? DS.Match.adviceState() : null;
      if (!aOut || !aIn || !DS.Match || !aSt) { return; }
      var aOutP = null, aInB = null, ai;
      for (ai = 0; ai < aSt.onPitch.length; ai++) { if (aSt.onPitch[ai].id === aOut) { aOutP = aSt.onPitch[ai]; } }
      for (ai = 0; ai < aSt.bench.length; ai++) { if (aSt.bench[ai].id === aIn) { aInB = aSt.bench[ai]; } }
      if (!aOutP || !aInB) { return; }
      if (aSt.subsLeft <= 0) { toast('교체 횟수를 모두 사용했습니다.'); return; }
      if (!DS.Match.substitute(aIn, aOut)) { toast('교체할 수 없습니다.'); return; }
      advDone.push({
        outId: aOutP.id, outName: aOutP.name, outPos: aOutP.pos,
        inId: aInB.id, inName: aInB.name, inPos: aInB.pos,
        reason: '전반 ' + aSt.minute + "' 교체"
      });
      toast('교체 완료 — ' + aOutP.name + ' OUT · ' + aInB.name + ' IN');
      renderAdvice(DS.Match.adviceState());
      return;
    }
    if (act === 'subclose') {
      if (DS.Match && DS.Match.running) { DS.Match.resume(subHalf ? false : true); }
      subHalf = false; closeSubs(); return;
    }
    if (act === 'halftime2') { if (DS.Match) { DS.Match.resume(); } subHalf = false; closeSubs(); return; }
    if (act === 'subpick') {
      var side = t.getAttribute('data-side');
      if (side === 'in') { subState.inId = t.getAttribute('data-id'); }
      else { subState.outId = t.getAttribute('data-id'); }
      openSubs(subHalf); return;
    }
    if (act === 'subconfirm') {
      if (!subState.inId || !subState.outId) { return; }
      var done = DS.Match ? DS.Match.substitute(subState.inId, subState.outId) : false;
      if (done) { toast('선수 교체 완료'); subState.inId = null; subState.outId = null; openSubs(subHalf); }
      else { toast('교체할 수 없습니다.'); }
      return;
    }

    /* v120 — '게임 초기화'가 안 먹던 문제 수정.
       예전에는 window.confirm() 으로 물어봤는데, 안드로이드 WebView·인앱 브라우저·일부 PWA 에서는
       confirm() 이 조용히 false 를 돌려줘(또는 다이얼로그가 안 떠서) 버튼을 눌러도 아무 일이 없었다.
       이제 네이티브 다이얼로그 없이 **앱 안 확인 창**(모달 시트)을 거쳐 두 번 눌러야 초기화한다.
       초기화 뒤에는 열려 있던 건물 창을 닫고 탭을 홈으로 돌린 뒤 창단식(비서 창단 안내)을 다시 연다. */
    if (act === 'reset') {
      var rm = document.getElementById('modal');
      if (!rm) { return; }
      rm.className = 'on';
      rm.removeAttribute('data-report');
      /* v121 — en 등 다른 언어에서 로마자 폴백으로 나오던 문구를 사전으로 옮긴다 */
      rm.innerHTML = '<div class="sheet narrow"><div class="sheet-head"><b>' + esc(T('게임 초기화')) + '</b>' +
        '<button class="x" data-act="closemodal">' + esc(T('닫기')) + ' ✕</button></div>' +
        '<div class="sheet-body">' +
        '<div class="card"><b style="font-size:12px">' + esc(T('정말 처음부터 다시 시작할까요?')) + '</b>' +
        '<div class="tiny" style="margin-top:4px;line-height:1.5">' + esc(T('지금 슬롯의 저장 데이터(구단·선수·시즌·금화)가 모두 사라지고 새 구단으로 시작합니다. 되돌릴 수 없습니다.')) + '</div></div>' +
        '<div class="row between" style="gap:8px;margin-top:10px">' +
        '<button class="btn" data-act="resetback" style="flex:1 1 0">' + esc(T('취소')) + '</button>' +
        '<button class="btn red" data-act="resetgo" style="flex:1 1 0">' + esc(T('초기화')) + '</button></div>' +
        '</div></div>';
      return;
    }
    if (act === 'resetback') {
      /* 취소하면 보던 곳(구단 사무국)으로 돌아간다 */
      closeModal();
      if (DS.Hub && DS.Hub.open) { DS.Hub.open('club', 'office'); }
      return;
    }
    if (act === 'resetgo') {
      /* v94 — 지금 플레이 중인 슬롯만 비운다(다른 슬롯의 구단은 그대로) */
      localStorage.removeItem(slotKeyOf(ACTIVE_SLOT));
      ACTIVE_SLOT = 1;
      try { localStorage.setItem(SLOT_PTR_KEY, '1'); } catch (eR) { /* 무시 */ }
      defaultState();
      save();
      /* v120 — 창단식이 열릴 수 있게 먼저 모달을 닫는다(예전엔 사무국 창이 'on' 인 채라
         secTutMaybeStart 가 그대로 return 해 버려 새 게임이 시작되지 않은 것처럼 보였다) */
      closeModal();
      setTab('home');
      if (typeof renderAll === 'function') { renderAll(); }
      toast('새 게임을 시작합니다.');
      /* v89 — 새 구단이면 기본 비서가 첫 브리핑(창단식)을 연다 */
      secTutMaybeStart();
      return;
    }
  }

  function findBestSlot(playerId) {
    var p = byId(playerId), f = DS.FORMATIONS[S.formation];
    if (!p) { return 0; }
    var best = 0, score = -999, i, s;
    for (i = 0; i < f.slots.length; i++) {
      s = (f.slots[i].pos === p.pos ? 30 : 0) + (p.apt[f.slots[i].pos] || 0) * 2;
      if (s > score) { score = s; best = i; }
    }
    return best;
  }

  /* ═════════════════  뒤로가기 가드 (앱 이탈 방지) ═════════════════ */
  var backGuard = { lastAt: 0, leaving: false, armed: false };

  function anyOverlayOpen() {
    var m = document.getElementById('modal');
    if (m && String(m.className).indexOf('on') >= 0) { return true; }
    var ov = document.getElementById('m-overlay');
    if (ov && String(ov.className).indexOf('on') >= 0) { return true; }
    return false;
  }
  function armGuard() {
    try { history.pushState({ ds: 'guard' }, ''); backGuard.armed = true; } catch (e) { /* noop */ }
  }
  function leaveMatchNow() {
    if (DS.Match && DS.Match.running) { DS.Match.stop(); }
    if (DS.Match && DS.Match.resume) { try { DS.Match.resume(true); } catch (e) { /* noop */ } }
    closeSubs();
    setTab('home');
    toast('경기를 중단했습니다.');
  }
  function installBackGuard() {
    if (!global.history || !history.pushState || !global.addEventListener) { return; }
    try {
      history.replaceState({ ds: 'root' }, '');
      history.pushState({ ds: 'guard' }, '');
      backGuard.armed = true;
    } catch (e) { return; }
    global.addEventListener('popstate', function () {
      if (backGuard.leaving) { return; }
      /* 1) 경기 진행 중 — 확인 후 중단 */
      if (DS.Match && DS.Match.running && !DS.Match.paused) {
        if (global.confirm('경기를 중단하고 나가시겠어요?')) { leaveMatchNow(); }
        armGuard();
        return;
      }
      /* 2) 열린 시트/모달 닫기 (하프타임 교체창이면 후반도 함께 시작) */
      if (anyOverlayOpen()) {
        var wasHalf = subHalf;
        closeSubs();
        closeModal();
        if (wasHalf && DS.Match && DS.Match.resume) { subHalf = false; DS.Match.resume(); }
        armGuard();
        return;
      }
      /* 3) 다른 탭이면 홈으로 */
      if (currentTab !== 'home') { setTab('home'); armGuard(); return; }
      /* 4) 홈 — 두 번 누르면 종료 */
      var now = Date.now();
      if (now - backGuard.lastAt < 2000) {
        backGuard.leaving = true;
        try { history.back(); } catch (e) { /* noop */ }
        return;
      }
      backGuard.lastAt = now;
      toast('한 번 더 누르면 종료됩니다');
      armGuard();
    });
  }

  /* ═════════════════  가로 회전 안내 ═════════════════
     v30 — 완전 가로 전용 게임. 세로(폭 900px 이하)에서는 플레이 화면을 그리지 않고
     전체 화면 회전 안내만 띄운다. 가로로 돌리면 즉시 걷힌다. */
  function checkRotate() {
    var w = global.innerWidth || 0, h = global.innerHeight || 0;
    var portrait = h > w && w > 0 && w <= 900;
    if (document.body && document.body.classList) {
      document.body.classList.toggle('rot', portrait);
    }
    return portrait;
  }

  /* ═════════════════  부트 ═════════════════ */
  function ensureStart102(d) {
    d = d || S;
    if (!d || !d.totals || d.totals.matches > 0) { return false; }
    if (d.startFix === 102) { return false; }
    d.startFix = 102;
    d.condition = 100;
    d.restRound = -1;
    if (!d.log) { d.log = []; }
    d.log.push('v102 새 구단 시작 — 체력 100 · 무료 회복 초기화');
    return true;
  }

  function boot() {
    /* v94 — 활성 세이브 슬롯 복원(없거나 잠긴 슬롯이면 1번) */
    try {
      var as = parseInt(localStorage.getItem(SLOT_PTR_KEY), 10);
      ACTIVE_SLOT = (as >= 1 && as <= 5) ? as : 1;
      if (ACTIVE_SLOT > 1 && !(DS.IAP && DS.IAP.ownsSlot && DS.IAP.ownsSlot(ACTIVE_SLOT))) { ACTIVE_SLOT = 1; }
    } catch (eSlot) { ACTIVE_SLOT = 1; }
    var saved = load();
    if (saved) { S = saved; } else { defaultState(); save(); }
    /* v116 — 이름 복구(v108 '이름 성' 버그)가 실제로 고친 이름이 있으면 바로 저장한다. */
    try { if (NAME_FIX_HITS > 0) { NAME_FIX_HITS = 0; save(); } } catch (eNF) { /* 무시 */ }
    /* v102 — 첫 경기 전 새 구단은 체력 100 · 무료 회복 미사용으로 다시 맞춘다(92·사용함 버그) */
    try { if (ensureStart102(S)) { save(); } } catch (eStart) { /* 무시 */ }
    /* v100b — 부팅 때 리그 얼굴 장부를 깔고, 옛 세이브에 남은 중복 얼굴만 정리한다 */
    try { normalizeFaces(); } catch (eFace) { if (!global.__DS_FACE_ERR) { global.__DS_FACE_ERR = String((eFace && eFace.stack) || eFace); } }
    ensureLong();
    lgLegacyScan(true);
    ensureV44();
    ensureV44Season();
    /* v78 — 폼·서사·올스타전 상태 보정(옛 세이브 호환) */
    ensureV78();
    /* v113 — 주간 디비전 상태 보정 + 주가 넘어졌으면 정산(옛 세이브는 기본값으로 보정) */
    try { if (DS.V113) { DS.V113.ensure(S); } } catch (eV113) { if (!global.__DS_V113_ERR) { global.__DS_V113_ERR = String(eV113); } }
    ensureFormsAll();
    ensureAdmin();
    /* v94 — ?admin=1 로도 관리자 모드를 켠다(로고 5연타와 같은 상태). 상점 테스트용 진입로. */
    try {
      if (/(?:^|[?&])admin=1(?:&|$)/.test((global.location && global.location.search) || '')) {
        ensureAdmin().on = true; save();
      }
    } catch (eAdm) { /* 무시 */ }
    applyAdminClass();
    /* v79 — 엔진의 경기 스킵(M.skipToEnd)은 언제 불려도 하프타임 패널을 먼저 닫는다 */
    if (DS.Match && DS.Match.skipToEnd && !DS.Match.__v79skip) {
      DS.Match.__v79skip = DS.Match.skipToEnd;
      DS.Match.skipToEnd = function (o) {
        var r = DS.Match.__v79skip(o);
        closeMatchOverlays();
        return r;
      };
    }
    var i;
    for (i = 0; i < S.squad.length; i++) { EXTRA[S.squad[i].id] = S.squad[i]; }
    /* v113 — 주간 디비전 타이머(1분): 주 경계를 넘으면 정산·리셋, 아니면 배지의 남은 시간만 갱신 */
    if (DS.V113 && !global.__DS_WK_TIMER) {
      global.__DS_WK_TIMER = global.setInterval(function () {
        try { wkTick(); } catch (eWk) { /* 타이머 오류는 게임을 막지 않는다 */ }
      }, 60000);
    }
    renderHeader();
    setTab('home');
    /* v89 — 새 구단이면 기본 비서가 첫 브리핑을 연다(이미 경기를 치른 세이브는 건너뛰다). */
    secTutMaybeStart();
    /* v26 — 로비 BGM: 첫 터치에서 오디오를 열고 재생을 시작한다 */
    try { if (DS.Bgm) { DS.Bgm.play('lobby'); } } catch (e) { /* 무시 */ }

    /* v24 — ?vs= 공유 링크로 들어오면 도전장을 바로 띄운다 */
    var vsCode = (DS.Pvp && DS.Pvp.codeFromUrl) ? DS.Pvp.codeFromUrl(global.location && global.location.href) : '';
    if (vsCode) {
      global.setTimeout(function () { pvpIncoming(vsCode); }, 320);
    }

    document.addEventListener('click', function (e) {
      var t = e.target;
      while (t && t !== document && !(t.getAttribute && t.getAttribute('data-act'))) { t = t.parentNode; }
      if (!t || t === document || !t.getAttribute) { return; }
      e.preventDefault();
      onAction(t.getAttribute('data-act'), t);
    });

    document.addEventListener('change', function (e) {
      var t = e.target;
      if (t && t.id === 'train-player') {
        trainSel.playerId = t.value;
        renderClub();
      }
    });

    /* v79 — 탭·서브탭이 바뀌거나 내용이 늘어나면 그리드 빈 칸을 다시 잰다 */
    try {
      var gridRoot = document.getElementById('main') || document.body;
      global.MutationObserver && new global.MutationObserver(function () { scheduleBalance(); })
        .observe(gridRoot, { childList: true, subtree: true });
    } catch (eGrid) { /* 무시 */ }

    global.addEventListener('resize', function () {
      checkRotate();
      if (currentTab === 'squad') { drawPitchBG(); placePitchPlayers(); }
      if (DS.Match && DS.Match.running) { DS.Match.resize(); }
      var sc = document.getElementById('m-mom-scale');
      if (sc) { layoutMomScale(sc); }
    });
    if (global.addEventListener) { global.addEventListener('orientationchange', checkRotate); }
    checkRotate();
    /* v22 — assets/tactics/{cardId}.webp 가 있으면 그 이미지로 바꿔 그린다 */
    if (DS.probeTacticArt) {
      DS.probeTacticArt(function () {
        if (DS.Match && DS.Match.running) { return; }
        if (currentTab === 'home') { renderHome(); }
      });
    }

    document.addEventListener('visibilitychange', function () { if (document.hidden) { save(); } });
    global.addEventListener('beforeunload', save);
    installBackGuard();
  }


  /* ═══════════════════════════════════════════════════════════════════════════
     v60 ② — 100시즌 장기 순환 시스템
       ① AI 라이벌 동반 성장 · 다이나믹 생태계 (신흥 강호 / AI 원더키드)
       ② 세계 클럽 월드컵 · 5·10시즌 특수 룰 시즌
       ③ 영구 결번 · 레전드 동상 · 100시즌 기록실(연대기)
       ④ 감독 3년 계약 · 타 구단 이적 오퍼
     기존 1~2시즌 초반 흐름은 그대로 두고, 시즌이 쌓일수록 차례로 열린다.
     상태는 전부 S.long 한 곳에 모아 저장 용량을 작게 유지한다(연대기 100줄 · 기록 TOP10).
     ═══════════════════════════════════════════════════════════════════════════ */
  var LG_ALMANAC_MAX = 100;
  var LG_STARS_MAX = 5;
  var MGR_OFFER_CLUBS = [
    { id: 'off_gyeongseong', name: '경성 유나이티드', short: '경성', emblem: 'crown', division: 2,
      kit: { shirt: '#6b2f8c', shorts: '#22102c', trim: '#f0d8ff' },
      tag: '2부 몰락 명문', line: '왕년 1부 우승 3회 · 지금은 2부에서 재건 중' },
    { id: 'off_seohae', name: '서해 철강', short: '서해', emblem: 'bolt', division: 1,
      kit: { shirt: '#2f5fa8', shorts: '#101a2c', trim: '#d8e8ff' },
      tag: '1부 중위 새 도전', line: '전력은 있지만 우승이 없는 팀 · 새 전술로 정상 도전' },
    { id: 'off_namdo', name: '남도 농협', short: '남도', emblem: 'flame', division: 2,
      kit: { shirt: '#3f8a3f', shorts: '#12241c', trim: '#d8f0b0' },
      tag: '2부 유망 구단', line: '유소년에 투자하는 2부 구단 · 새 챕터' },
    { id: 'off_capital', name: '수도 그랜드', short: '수도', emblem: 'star', division: 1,
      kit: { shirt: '#c8432f', shorts: '#241414', trim: '#ffd8a8' },
      tag: '1부 명문 새 판', line: '자금은 넘치지만 라커룸이 흔들리는 명문' }
  ];

  function defaultLong() {
    return {
      v: 1,
      ai: { grow: 0, lastEco: null, history: [] },
      cwc: { q: false, init: false, season: 0, rounds: [], r: 0, out: false, best: 0, champion: null, trophies: 0, history: [], last: null },
      rule: null, ruleLog: [], ruleAsk: false,
      legacy: { numbers: [], buff: { train: 0, morale: 0, youth: 0 } },
      stars: { league: 0, cup: 0, cont: 0, cwc: 0 },
      almanac: [],
      records: { goals: [], assists: [], apps: [] },
      contract: null, offers: null, chapterLog: [],
      seen: {}
    };
  }
  function ensureLong(d) {
    d = d || S;
    var season = (d && d.season) || (S && S.season) || 1;
    if (!d.long || typeof d.long !== 'object') { d.long = defaultLong(); }
    var L = d.long, base = defaultLong(), k, sub;
    for (k in base) {
      if (!base.hasOwnProperty(k)) { continue; }
      if (base[k] && typeof base[k] === 'object' && !Array.isArray(base[k])) {
        if (!L[k] || typeof L[k] !== 'object' || Array.isArray(L[k])) { L[k] = base[k]; }
        else {
          for (sub in base[k]) {
            if (base[k].hasOwnProperty(sub) && L[k][sub] === undefined) { L[k][sub] = base[k][sub]; }
          }
        }
      } else if (L[k] === undefined) { L[k] = base[k]; }
    }
    if (!Array.isArray(L.almanac)) { L.almanac = []; }
    if (!Array.isArray(L.ruleLog)) { L.ruleLog = []; }
    if (!Array.isArray(L.chapterLog)) { L.chapterLog = []; }
    if (!Array.isArray(L.ai.history)) { L.ai.history = []; }
    if (!Array.isArray(L.cwc.history)) { L.cwc.history = []; }
    if (!Array.isArray(L.cwc.rounds)) { L.cwc.rounds = []; }
    if (!Array.isArray(L.legacy.numbers)) { L.legacy.numbers = []; }
    if (!L.legacy.buff || typeof L.legacy.buff !== 'object') { L.legacy.buff = { train: 0, morale: 0, youth: 0 }; }
    if (!L.records || typeof L.records !== 'object') { L.records = { goals: [], assists: [], apps: [] }; }
    /* 계약 — 옛 세이브는 '지금 시즌부터 3년'으로 자동 보정한다(진행 중인 판을 끊지 않는다) */
    var ct = L.contract;
    if (!ct || typeof ct !== 'object' || !ct.end) {
      L.contract = { start: season, end: season + 2, years: 3, renew: 0, chapter: 1, club: (d.club && d.club.name) || '', ask: false };
    } else {
      if (typeof ct.chapter !== 'number') { ct.chapter = 1; }
      if (typeof ct.renew !== 'number') { ct.renew = 0; }
      if (!ct.club) { ct.club = (d.club && d.club.name) || ''; }
    }
    return L;
  }
  /* 구단 별(★) — 1부 · FA컵 · 대륙 · 클럽 월드컵 우승 누적 (최대 5개까지 표시) */
  function lgStars() {
    var L = ensureLong(), out = { league: 0, cup: 0, cont: 0, cwc: 0 }, i, c;
    for (i = 0; i < (S.career || []).length; i++) {
      c = S.career[i];
      if (c.division === 1 && c.rank === 1) { out.league++; }
    }
    out.cup = (S.cup && S.cup.trophies) || 0;
    out.cont = (S.v42 && S.v42.cont && S.v42.cont.trophies) || 0;
    out.cwc = (L.cwc && L.cwc.trophies) || 0;
    out.total = out.league + out.cup + out.cont + out.cwc;
    return out;
  }
  function lgStarText(n) {
    var i, out = '';
    var k = Math.min(5, n || 0);
    for (i = 0; i < k; i++) { out += '★'; }
    if ((n || 0) > 5) { out += '+' + ((n || 0) - 5); }
    return out || '—';
  }
  function lgBuffPct(k) {
    var L = ensureLong();
    return Math.min(LG_STARS_MAX, (L.legacy.buff && L.legacy.buff[k]) || 0);
  }
  function lgBuffMult(k) { return 1 + lgBuffPct(k) / 100; }

  /* ── ① AI 동반 성장 · 세대교체 · 신흥 강호 / 원더키드 ── */
  /* v88 — AI 성장 보정 계산을 한 곳으로(검증 하네스가 같은 식을 본다).
     부(部) 유지 +1 · 별 3개 +1 · 별 8개 +1 · 우리와의 격차(5점 초과분 3당 +1, 최대 +6) · 압살 시즌 +2 */
  function lgGrowBoost(gap, prevDiv, stars, smash) {
    var b = 0;
    if (prevDiv === 1) { b += 1; }
    if (stars >= 3) { b += 1; }
    if (stars >= 8) { b += 1; }
    if (gap > 5) { b += Math.min(6, Math.round((gap - 5) / 3)); }
    if (smash) { b += 2; }
    return b;
  }
  function lgAIGrow(prevDiv, rank) {
    var L = ensureLong(), i, t, d1 = DS.teamsOf(1), avg = 0;
    var mine = teamPower(), stars = lgStars().total;
    for (i = 0; i < d1.length; i++) { avg += d1[i].strength; }
    avg = avg / Math.max(1, d1.length);
    /* v88 — 격차를 실전 전력 잣대로 잰다(AI 표시·경기 전력 = strength + 8). 격차 연동을 강화:
       기존 '5점 초과분 5당 +1, 최대 +3' → '3당 +1, 최대 +6'. 다시즌을 반복해도 리그 경쟁이 유지되게. */
    var gap = mine - (avg + AI_EFF_BONUS);
    var meRow = tableRow('me'), smash = !!(meRow && meRow.p >= 30 && meRow.l <= 2);
    var boost = lgGrowBoost(gap, prevDiv, stars, smash);
    /* 기본 성장 — 전 구단 +1 (기존 v39 규칙). 우리 리그 상위 8팀은 +1 더 (상향 평준화)
       v114 — +1 → +0.6/시즌 · 상한 94 → 88. 15시즌 실측에서 AI 1부 평균이 84.9 → 91.9 로
       올라 '우리 76 고정'과 격차가 벌어졌다. 누적 소수를 strength 에 더해 두어(반올림 없음)
       같은 시즌에 전 구단이 동시에 1을 먹는 '계단' 없이 완만하게 오르게 한다. */
    var myDivTeams = DS.teamsOf(S.division).slice().sort(function (a, b) { return b.strength - a.strength; });
    var topEight = {}, k;
    for (i = 0; i < 8 && i < myDivTeams.length; i++) { topEight[myDivTeams[i].id] = 1; }
    for (i = 0; i < DS.TEAMS.length; i++) {
      t = DS.TEAMS[i];
      t.strength = clamp(t.strength + 0.6 + (topEight[t.id] ? Math.min(5, boost) : 0), 52, 88);
    }
    /* 세대교체 — 한 팀은 뛰어오르고(신흥 강호) 한 팀은 내려간다(세대교체 실패) */
    var rng = lcg(h32('v60ai|' + S.season + '|' + S.club.name));
    var pool = myDivTeams.slice(0, 14), sur = null, fall = null, j;
    if (pool.length >= 4) {
      var idx = Math.floor(rng() * pool.length), idx2 = (idx + 3 + Math.floor(rng() * 5)) % pool.length;
      sur = pool[idx];
      fall = pool[idx2] === sur ? pool[(idx2 + 1) % pool.length] : pool[idx2];
      var gain = 2 + (boost >= 2 ? 1 : 0);
      sur.strength = clamp(sur.strength + gain, 52, 88);
      fall.strength = clamp(fall.strength - 2, 52, 88);
    }
    /* AI 슈퍼스타 원더키드 — 매 시즌 리그에 한 명씩 등장 */
    var wonder = null;
    if (pool.length) {
      t = pool[Math.floor(rng() * Math.min(8, pool.length))];
      var POSG = ['ST', 'AM', 'CM', 'CB', 'GK'], pos = POSG[Math.floor(rng() * POSG.length)];
      wonder = {
        season: S.season, name: aiPosName(h32('wonder|' + S.season + '|' + t.id)),
        team: t.name, teamShort: t.short, teamId: t.id, pos: pos,
        ovr: Math.round(clamp(t.strength + 6 + rng() * 6, 60, 96)),
        age: 17 + Math.floor(rng() * 3)
      };
    }
    L.ai.grow = (L.ai.grow || 0) + boost;
    L.ai.lastEco = {
      season: S.season, boost: boost, smash: smash, div: S.division,
      surprise: sur ? { id: sur.id, name: sur.name, short: sur.short, gain: boost >= 2 ? 3 : 2, strength: sur.strength } : null,
      fall: fall ? { id: fall.id, name: fall.name, short: fall.short, strength: fall.strength } : null,
      wonder: wonder, avg: Math.round(avg * 10) / 10, mine: mine
    };
    L.ai.history.push(L.ai.lastEco);
    if (L.ai.history.length > 30) { L.ai.history.shift(); }
    if (sur) { S.log.push('S' + S.season + ' 신흥 강호 — ' + sur.name + ' 전력 ' + effPowOf(sur) + ' (리그 상향 평준화)'); }
    if (wonder) { S.log.push('S' + S.season + ' AI 원더키드 — ' + wonder.name + ' (' + wonder.teamShort + ' · ' + wonder.pos + ' · OVR ' + wonder.ovr + ')'); }
    return L.ai.lastEco;
  }

  /* ── ③ 시즌 연대기(기록실) ── */
  function lgSeasonRecord(snap, rank, prevDiv) {
    var L = ensureLong(), me = tableRow('me'), aw = snap && snap.awards;
    var entry = {
      s: S.season, div: prevDiv, rank: rank, out: snap ? snap.outcome : '',
      champ: snap ? (snap.champion1 || '') : '',
      cup: snap ? (snap.cupChampion || '') : '', cupMe: !!(snap && snap.cupMine),
      cont: snap ? (snap.contText || '') : '', contMe: !!(snap && snap.contMine),
      cwc: snap ? (snap.cwcText || '') : '',
      stars: lgStars().total,
      gf: me ? me.gf : 0, ga: me ? me.ga : 0, pts: me ? me.pts : 0,
      top: aw && aw.scorer ? { name: aw.scorer.name, team: aw.scorer.teamShort, g: aw.scorer.g, mine: !!aw.scorer.mine } : null,
      wonder: L.ai.lastEco && L.ai.lastEco.wonder ? L.ai.lastEco.wonder.name : ''
    };
    L.almanac.push(entry);
    if (L.almanac.length > LG_ALMANAC_MAX) { L.almanac = L.almanac.slice(-LG_ALMANAC_MAX); }
    return entry;
  }
  function lgRecordsUpdate() {
    var L = ensureLong(), pool = {}, i, p, e, list, key;
    function add(id, name, pos, g, a, apps, mine) {
      if (!id) { return; }
      var cur = pool[id];
      if (!cur) { pool[id] = { id: id, name: name, pos: pos, g: g || 0, a: a || 0, apps: apps || 0, mine: !!mine }; return; }
      cur.g = Math.max(cur.g, g || 0);
      cur.a = Math.max(cur.a, a || 0);
      cur.apps = Math.max(cur.apps, apps || 0);
    }
    for (i = 0; i < S.squad.length; i++) {
      p = S.squad[i];
      add(p.id, p.name, p.pos, p.goals, p.assists, p.apps, true);
    }
    for (i = 0; i < S.hof.length; i++) {
      e = S.hof[i];
      add(e.id, e.name, e.pos, e.goals, e.assists, e.apps, false);
    }
    list = [];
    for (key in pool) { if (pool.hasOwnProperty(key)) { list.push(pool[key]); } }
    function top(k) {
      var arr = list.slice();
      arr.sort(function (a, b) { return (b[k] || 0) - (a[k] || 0); });
      return arr.slice(0, 10);
    }
    L.records = { goals: top('g'), assists: top('a'), apps: top('apps') };
    return L.records;
  }

  /* ── ③ 영구 결번 · 레전드 동상 (구단 영구 버프) ── */
  function lgLegacyScan(silent) {
    var L = ensureLong(), i, e, p, had = {}, added = 0, no;
    for (i = 0; i < L.legacy.numbers.length; i++) { had[L.legacy.numbers[i].id] = 1; }
    for (i = 0; i < S.hof.length; i++) {
      e = S.hof[i];
      if (!e || had[e.id]) { continue; }
      p = byId(e.id);
      if (p && e.kind !== 'retire') { continue; }          /* 아직 뛰는 선수는 결번하지 않는다 */
      var seasons = (e.to || 0) - (e.from || 0) + 1;
      var legend = e.kind === 'retire' || (e.apps || 0) >= 100 || seasons >= 5;
      if (!legend) { continue; }
      no = e.no || (p && p.no) || ((L.legacy.numbers.length * 3 + 7) % 40 + 1);
      L.legacy.numbers.push({
        id: e.id, no: no, name: e.name, pos: e.pos, season: e.to || S.season,
        apps: e.apps || 0, goals: e.goals || 0, assists: e.assists || 0
      });
      had[e.id] = 1;
      added++;
    }
    if (L.legacy.numbers.length > 12) { L.legacy.numbers = L.legacy.numbers.slice(-12); }
    var bp = Math.min(LG_STARS_MAX, L.legacy.numbers.length);
    L.legacy.buff = { train: bp, morale: bp, youth: bp };
    if (added && !silent) {
      S.log.push('S' + S.season + ' 구단 영구 결번 ' + added + '건 · 레전드 동상 건립 — 훈련·체력·유소년 +' + bp + '%');
    }
    return added;
  }

  /* ── ② 특수 룰 시즌 ── */
  function lgRuleCurrent() {
    var L = ensureLong(), r = L.rule;
    if (!r || r.season !== S.season) { return null; }
    var key = r.key || (r.opts && r.opts[0]);
    var def = DS.seasonRuleOf(key);
    if (!def) { return null; }
    return { def: def, key: key, rec: r, picked: !!r.key };
  }
  function lgRuleLineupOk() {
    var cur = lgRuleCurrent();
    if (!cur) { return true; }
    return !!cur.def.check(starters(), S);
  }
  function lgRuleStart() {
    var L = ensureLong();
    L.rule = null;
    L.ruleAsk = false;
    if (!DS.isRuleSeason(S.season)) { return null; }
    var pool = DS.SEASON_RULES, seed = h32('rule|' + S.season + '|' + S.club.name), i, r;
    /* 지금 선수단으로 지킬 수 있는 룰을 먼저 제시한다 — 지킬 수 없는 룰만 두 개 뜨면 선택이 아니라 함정이다 */
    var rot = [], feas = [], rest = [];
    for (i = 0; i < pool.length; i++) { rot.push(pool[(seed + i) % pool.length]); }
    for (i = 0; i < rot.length; i++) {
      r = rot[i];
      var canN = 0, j;
      for (j = 0; j < S.squad.length; j++) { if (r.check([S.squad[j]], S)) { canN++; } }
      if (canN >= (r.need || 1)) { feas.push(r); } else { rest.push(r); }
    }
    var order = feas.concat(rest);
    var a = order[0], b = order[1] || order[0];
    L.rule = {
      season: S.season, key: null, opts: [a.key, b.key], comply: 0, played: 0,
      grand: DS.isGrandSeason(S.season), done: false
    };
    L.ruleAsk = true;
    S.log.push('S' + S.season + ' 특수 룰 시즌 — 테마 룰을 고르세요 (' + a.name + ' / ' + b.name + ')');
    return L.rule;
  }
  function lgRulePick(key) {
    var L = ensureLong(), r = L.rule;
    if (!r || r.season !== S.season) { return false; }
    if (r.opts.indexOf(key) < 0) { return false; }
    r.key = key;
    L.ruleAsk = false;
    var def = DS.seasonRuleOf(key);
    S.log.push('S' + S.season + ' 특수 룰 확정 — ' + (def ? def.name : key));
    save();
    renderAll();
    toast('S' + S.season + ' 테마 룰 · ' + (def ? def.name : key));
    return true;
  }
  /* 리그 경기마다 룰 준수 여부를 센다 */
  function lgRuleMatch() {
    var cur = lgRuleCurrent();
    if (!cur) { return null; }
    cur.rec.played = (cur.rec.played || 0) + 1;
    var ok = !!cur.def.check(starters(), S);
    if (ok) { cur.rec.comply = (cur.rec.comply || 0) + 1; }
    return ok;
  }
  /* 시즌 결산 — 준수율 60% 이상이면 특별 보상 (10시즌 마일스톤은 ×1.6) */
  function lgRuleSettle() {
    var L = ensureLong(), r = L.rule;
    if (!r || r.season !== S.season || !r.played) { return null; }
    var def = DS.seasonRuleOf(r.key || (r.opts && r.opts[0]));
    if (!def) { return null; }
    var pct = r.comply / r.played, ok = pct >= 0.6;
    var mult = r.grand ? 1.6 : 1, out = { key: def.key, name: def.name, pct: pct, ok: ok, mult: mult, reward: null };
    if (ok) {
      var rw = def.reward;
      var money = Math.round(rw.money * mult), rep = Math.round(rw.rep * mult);
      S.money += money;
      S.fans += Math.round(120 * mult);
      addItems({ shard: rw.shard, core: rw.core }, '특수 룰 시즌');
      repAdd(rep, '특수 룰 시즌 달성');
      out.reward = { money: money, rep: rep, shard: rw.shard, core: rw.core };
      S.log.push('S' + S.season + ' 특수 룰 [' + def.name + '] 달성 ' + Math.round(pct * 100) + '% — ' + fmt(money) + ' · 명성 ' + rep);
    } else {
      S.log.push('S' + S.season + ' 특수 룰 [' + def.name + '] 미달 ' + Math.round(pct * 100) + '% — 보상 없음');
    }
    L.ruleLog.push({ season: S.season, key: def.key, name: def.name, pct: Math.round(pct * 100), ok: ok });
    if (L.ruleLog.length > 24) { L.ruleLog.shift(); }
    r.done = true;
    return out;
  }

  /* ── ② 세계 클럽 월드컵 ── */
  function lgCwcInit() {
    var L = ensureLong(), c = L.cwc = { q: !!(L.cwc && L.cwc.q), init: false, season: S.season, rounds: [], r: 0, out: false, best: 0, champion: null, trophies: (L.cwc && L.cwc.trophies) || 0, history: (L.cwc && L.cwc.history) || [], last: null };
    if (!c.q) { return c; }
    var pool = [], i;
    for (i = 0; i < DS.CWC_CLUBS.length; i++) { pool.push({ id: DS.CWC_CLUBS[i].id, pow: DS.CWC_CLUBS[i].strength }); }
    pool.sort(function (a, b) { return b.pow - a.pow; });
    pool = pool.slice(0, 7);                        /* 대륙 최강 7팀 + 우리 구단 = 8팀 */
    pool.push({ id: 'me', pow: teamPower() });
    pool.sort(function (a, b) { return b.pow - a.pow; });
    var meAt = -1, mid = 3;
    for (i = 0; i < pool.length; i++) { if (pool[i].id === 'me') { meAt = i; } }
    if (meAt >= 0 && meAt !== mid) { var tmp = pool[mid]; pool[mid] = pool[meAt]; pool[meAt] = tmp; }
    var ties = [];
    for (i = 0; i < pool.length / 2; i++) {
      ties.push({ h: pool[i].id, a: pool[pool.length - 1 - i].id, hs: null, as: null, pk: null, win: null });
    }
    c.rounds = [ties];
    c.init = true;
    return c;
  }
  function lgCwcTeam(id) {
    if (id === 'me') { return { id: 'me', name: S.club.name, short: S.club.name.split(' ')[0], strength: teamPower(), emblem: S.club.emblem, kit: S.club.kit }; }
    var cc = DS.cwcClubOf(id);
    if (cc) { return cc; }
    return opponentTeam(id);
  }
  function lgCwcStr(id) { return id === 'me' ? teamPower() : (lgCwcTeam(id).strength || 80); }
  function lgCwcName(id) { return lgCwcTeam(id).name; }
  function lgCwcShort(id) {
    if (id === 'me') { return S.club.name.split(' ')[0]; }
    return lgCwcTeam(id).short;
  }
  function lgCwcUserTie(idx) {
    var L = ensureLong(), ties = (L.cwc.rounds[idx]) || [], i;
    for (i = 0; i < ties.length; i++) { if (ties[i].h === 'me' || ties[i].a === 'me') { return ties[i]; } }
    return null;
  }
  function lgCwcNext() {
    var L = ensureLong(), c = L.cwc;
    if (!c || !c.init || !c.q || c.out || c.r >= DS.CWC_ROUNDS.length) { return null; }
    var tie = lgCwcUserTie(c.r);
    if (!tie) { return null; }
    var opp = tie.h === 'me' ? tie.a : tie.h;
    return {
      r: c.r, round: DS.CWC_ROUNDS[c.r], gate: DS.CWC_GATES[c.r],
      open: S.round >= DS.CWC_GATES[c.r] && !S.seasonOver,
      opp: opp, oppName: lgCwcName(opp), oppShort: lgCwcShort(opp), home: tie.h === 'me'
    };
  }
  function lgCwcSimTie(t) {
    var sa = lgCwcStr(t.h) + 2, sb = lgCwcStr(t.a);
    var ga = simGoals(sa, sb), gb = simGoals(sb, sa);
    t.hs = ga; t.as = gb; t.pk = null;
    if (ga === gb) {
      var p = pkPair(0.72, 0.72);
      t.pk = [p[0], p[1]];
      t.win = p[0] > p[1] ? t.h : t.a;
    } else { t.win = ga > gb ? t.h : t.a; }
    return t;
  }
  function lgCwcResolve(idx) {
    var L = ensureLong(), ties = L.cwc.rounds[idx] || [], i;
    for (i = 0; i < ties.length; i++) { if (!ties[i].win) { lgCwcSimTie(ties[i]); } }
  }
  function lgCwcAdvance(idx) {
    var L = ensureLong(), ties = L.cwc.rounds[idx] || [], next = [], i;
    if (!ties.length) { return; }
    for (i = 0; i + 1 < ties.length; i += 2) {
      next.push({ h: ties[i].win, a: ties[i + 1].win, hs: null, as: null, pk: null, win: null });
    }
    if (idx + 1 < DS.CWC_ROUNDS.length && next.length) { L.cwc.rounds[idx + 1] = next; }
    else { L.cwc.champion = ties[0].win; }
  }
  /* 자동 결산 — 이미 지난 라운드(리그 라운드가 게이트를 넘긴 경우) */
  function lgCwcAutoPlay() {
    var L = ensureLong(), c = L.cwc, guard = 0;
    if (!c || !c.init || !c.q) { return; }
    while (c.r < DS.CWC_ROUNDS.length && S.round >= DS.CWC_GATES[c.r] && guard++ < 4) {
      var tie = lgCwcUserTie(c.r);
      lgCwcResolve(c.r);
      lgCwcAdvance(c.r);
      if (tie && tie.win) {
        if (tie.win === 'me') { c.best = Math.max(c.best || 0, c.r + 1); }
        else { c.out = true; }
      }
      c.r++;
    }
  }
  function lgCwcApply(gf, ga, pkSo) {
    var L = ensureLong(), c = L.cwc;
    if (!c || !c.init || !c.q || c.out || c.r >= DS.CWC_ROUNDS.length) { return null; }
    var idx = c.r, tie = lgCwcUserTie(idx);
    if (!tie) { return null; }
    var opp = tie.h === 'me' ? tie.a : tie.h, home = tie.h === 'me';
    var drew = gf === ga, myPk = null, oppPk = null, won = gf > ga;
    if (drew) {
      /* v92 — 직접 찬 승부차기 결과가 있으면 그대로 쓴다(스코어·진출 판정이 화면과 일치) */
      var p = pkSo ? [pkSo.ours, pkSo.theirs] : pkShootout();
      myPk = p[0]; oppPk = p[1];
      won = myPk > oppPk;
      tie.pk = home ? [myPk, oppPk] : [oppPk, myPk];
    }
    tie.hs = home ? gf : ga;
    tie.as = home ? ga : gf;
    tie.win = won ? 'me' : opp;
    var out = {
      idx: idx, round: DS.CWC_ROUNDS[idx], opp: lgCwcShort(opp), oppName: lgCwcName(opp), home: home,
      won: won, gf: gf, ga: ga, pk: drew ? [myPk, oppPk] : null, prize: 0, fans: 0, rep: 0, champion: false
    };
    if (won) {
      c.best = Math.max(c.best || 0, idx + 1);
      out.prize = cash(DS.CWC_PRIZE[idx]); out.fans = DS.CWC_FANS[idx]; out.rep = DS.CWC_REP[idx];
      S.money += out.prize; S.fans += out.fans;
      repAdd(out.rep, '클럽 월드컵 ' + DS.CWC_ROUNDS[idx] + ' 승리');
    } else { c.out = true; }
    lgCwcResolve(idx);
    lgCwcAdvance(idx);
    c.r = idx + 1;
    if (idx === DS.CWC_ROUNDS.length - 1 && won) {
      out.champion = true;
      out.prize += cash(DS.CWC_CHAMP); out.fans += 900; out.rep += DS.CWC_CHAMP_REP;
      S.money += DS.CWC_CHAMP; S.fans += 900;
      repAdd(DS.CWC_CHAMP_REP, '클럽 월드컵 우승');
      c.trophies = (c.trophies || 0) + 1;
    }
    if (!won) {
      var guard = 0;
      while (c.r < DS.CWC_ROUNDS.length && guard++ < 4) { lgCwcResolve(c.r); lgCwcAdvance(c.r); c.r++; }
    }
    c.last = out;
    var result = out.champion ? '우승' : (won ? DS.CWC_ROUNDS[idx] + ' 승리' : DS.CWC_ROUNDS[idx] + ' 탈락');
    c.history.push({ season: S.season, result: result, champion: c.champion ? lgCwcName(c.champion) : null, mine: c.champion === 'me' });
    if (c.history.length > 12) { c.history.shift(); }
    S.log.push('클럽 월드컵 ' + DS.CWC_ROUNDS[idx] + ' ' + out.opp + ' ' + gf + ':' + ga +
      (out.pk ? ' (PK ' + out.pk[0] + '-' + out.pk[1] + ')' : '') + (won ? ' 승' : ' 패'));
    return out;
  }

  /* ── ④ 감독 3년 계약 · 이적 오퍼 ── */
  function lgContractYearsLeft() {
    var L = ensureLong(), ct = L.contract;
    return Math.max(0, (ct.end || 0) - S.season + 1);
  }
  function lgContractCheck() {
    var L = ensureLong(), ct = L.contract;
    if (!ct || !ct.end) { return false; }
    if (S.season <= ct.end) { return false; }
    if (L.offers && L.offers.season === S.season) { return true; }
    L.offers = { season: S.season, list: lgOfferList() };
    return true;
  }
  function lgOfferList() {
    var L = ensureLong(), stars = lgStars().total, rep = repNow();
    var renewBonus = 6000 + stars * 900 + Math.round(rep * 6);
    var list = [{
      key: 'renew', kind: 'renew', title: '재계약 · ' + S.club.name + ' 왕조 이어가기',
      sub: '지금 구단에서 3년 더 — 선수단·기록·명성이 그대로', division: S.division,
      club: { name: S.club.name, emblem: S.club.emblem, kit: S.club.kit },
      tags: ['현 구단 유지', '재계약 보너스 ' + fmt(renewBonus)], money: renewBonus
    }];
    /* 이적 오퍼는 늘 두 갈래 — 2부 몰락 명문 재건 / 1부 새 전술 도전 (지금 리그와 다른 무대를 보여 준다) */
    var kk = (S.season + stars) % 2;
    var a = MGR_OFFER_CLUBS[kk === 0 ? 0 : 2], b = MGR_OFFER_CLUBS[kk === 0 ? 1 : 3];
    if (S.division === 2) { a = MGR_OFFER_CLUBS[0]; b = MGR_OFFER_CLUBS[1]; }
    [a, b].forEach(function (t) {
      if (!t) { return; }
      list.push({
        key: 'move:' + t.id, kind: 'move', title: '이적 오퍼 · ' + t.name,
        sub: t.tag + ' — ' + t.line, division: t.division,
        club: { name: t.name, emblem: t.emblem, kit: t.kit },
        tags: [t.tag, (t.division === 1 ? '1부 리그' : '2부 리그'), '새 챕터 시작'],
        money: t.division === 1 ? 9000 + stars * 700 : 7000 + stars * 500
      });
    });
    return list;
  }
  function lgAcceptOffer(key) {
    var L = ensureLong(), ct = L.contract, list = (L.offers && L.offers.list) || [], i, off = null;
    for (i = 0; i < list.length; i++) { if (list[i].key === key) { off = list[i]; } }
    if (!off) { return false; }
    S.money += off.money || 0;
    if (off.kind === 'renew') {
      ct.start = S.season;
      ct.end = S.season + 2;
      ct.renew = (ct.renew || 0) + 1;
      S.log.push('S' + S.season + ' 재계약 — ' + S.club.name + '와 3년 (' + (ct.renew + 1) + '번째 계약, 보너스 ' + fmt(off.money) + ')');
      toast('재계약 완료 — ' + S.club.name + '와 3년 더');
    } else {
      var from = S.club.name, fromDiv = S.division;
      S.club.name = off.club.name;
      S.club.emblem = off.club.emblem;
      S.club.kit = off.club.kit;
      S.division = off.division;
      ct.start = S.season;
      ct.end = S.season + 2;
      ct.chapter = (ct.chapter || 1) + 1;
      ct.club = off.club.name;
      L.chapterLog.push({ chapter: ct.chapter, season: S.season, from: from, to: off.club.name, div: off.division });
      /* 새 구단 · 새 챕터: 리그 소속과 대진표를 다시 짠다 (시즌 0R, 전적은 새 구단 기준) */
      normalizeDivs(S);
      S.divView = S.division;
      S.table = makeTable(S.division, true);
      S.fixtures = makeFixtures(S.division, true);
      S.otherTable = makeTable(3 - S.division, false);
      S.otherFixtures = makeFixtures(3 - S.division, false);
      S.seasonOver = false;
      S.seasonReview = null;
      S.round = 0;
      S.log.push('S' + S.season + ' 이적 — ' + from + ' → ' + off.club.name + ' (' + divName(off.division) + ' · ' + ct.chapter + '번째 챕터)');
      toast(off.club.name + ' 취임 — 새 챕터 시작');
    }
    L.offers = null;
    L.seen.offers = S.season;
    save();
    renderAll();
    return true;
  }

  /* ── 시즌 전환 훅 ── */
  /* 이전 시즌 마감 스냅샷 — newSeason 첫머리(대륙/컵 오브젝트가 아직 살아 있을 때)에서 뜬다 */
  function lgCloseSeason(rv) {
    var c = S.v42 && S.v42.cont ? S.v42.cont : null, cw = ensureLong().cwc;
    var contText = '';
    if (c && c.init && c.q) {
      contText = c.champion === 'me' ? '우승' : (c.out ? (DS.CONT_ROUNDS[Math.max(0, (c.best || 1) - 1)] + ' 탈락') : '');
    }
    var cwcText = (cw && cw.last) ? (cw.last.champion ? '우승' : cw.last.round + (cw.last.won ? ' 승' : ' 탈락')) : '';
    return {
      outcome: rv ? rv.outcome : '', champion1: rv ? rv.champion1 : '',
      cupChampion: (S.cup && S.cup.champion) ? cupName(S.cup.champion) : '',
      cupMine: !!(S.cup && S.cup.champion === 'me'),
      contText: contText, contMine: !!(c && c.champion === 'me'), contBest: (c && c.best) || 0,
      cwcText: cwcText, awards: rv ? rv.awards : null,
      winnerCwc: !!(cw && cw.champion === 'me')
    };
  }
  function lgOpenSeason(snap, rank, prevDiv) {
    var L = ensureLong();
    /* ③ 연대기 */
    lgSeasonRecord(snap, rank, prevDiv);
    /* ② 클럽 월드컵 — 대륙 챔피언스 우승/결승 진출 시 다음 시즌 해금 */
    var unlocked = !!(snap && (snap.contMine || snap.contBest >= 4));
    L.cwc.q = unlocked;
    if (unlocked) { S.log.push('S' + S.season + ' 세계 클럽 월드컵 출전권 획득 — 대륙 챔피언스 성적'); }
    lgCwcInit();
    /* ① AI 동반 성장 · 생태계 */
    lgAIGrow(prevDiv, rank);
    /* ② 룰 시즌 열기 + 지난 시즌 룰 결산은 newSeason 에서 먼저 처리 */
    lgRuleStart();
    /* ③ 영구 결번 · 기록실 */
    lgLegacyScan();
    lgRecordsUpdate();
    /* ④ 3년 계약 만료 → 이적/재계약 오퍼 */
    /* 다른 모달(유소년 졸업·결산)이 떠 있으면 비켜 줬다가 다시 시도한다 */
    function lgLaterAsk(fn, delay, tries) {
      global.setTimeout(function () {
        if (anyOverlayOpen()) {
          if (tries > 0) { lgLaterAsk(fn, 2600, tries - 1); }
          return;
        }
        fn();
      }, delay);
    }
    if (lgContractCheck()) { lgLaterAsk(lgOfferModal, 900, 3); }
    if (L.ruleAsk) { lgLaterAsk(lgRuleModal, 1800, 3); }
  }

  /* ── UI ── */
  function lgStarChipsHTML() {
    var st = lgStars();
    return '<span class="lg-stars" title="구단 별">' + lgStarText(st.total) + '</span>';
  }
  /* 홈 — 클럽 월드컵 카드 */
  function lgCwcHTML() {
    var L = ensureLong(), c = L.cwc, nx = lgCwcNext(), html = '';
    if (!c || !c.q) {
      return '<div class="card tight"><div class="row between"><div style="min-width:0">' +
        '<div class="b" style="font-size:11.5px">🌍 세계 클럽 월드컵</div>' +
        '<div class="tiny muted">대륙 챔피언스 <b>우승 또는 결승 진출</b> 시 다음 시즌 출전권이 열립니다' +
        (c && c.trophies ? ' · 우승 ' + c.trophies + '회' : '') + '</div></div>' +
        '<span class="chip">잠김</span></div></div>';
    }
    html += '<div class="card cwc-card"><div class="card-head"><span class="dot"></span><b>🌍 세계 클럽 월드컵</b>' +
      '<span class="meta">CLUB WORLD CUP · 8강</span></div>';
    var chips = '', i;
    for (i = 0; i < DS.CWC_ROUNDS.length; i++) {
      var tie = lgCwcUserTie(i), cls = 'cwc-chip', txt = DS.CWC_ROUNDS[i];
      if (tie && tie.win) {
        cls += tie.win === 'me' ? ' w' : ' l';
        txt += tie.win === 'me' ? ' ✓' : ' ✗';
      } else if (i === c.r) { txt += ' · 다음'; }
      chips += '<span class="' + cls + '">' + txt + '</span>';
    }
    html += '<div class="cwc-row">' + chips + '</div>';
    if (nx) {
      html += '<div class="cwc-row" style="justify-content:space-between"><div style="min-width:0">' +
        '<div class="tiny" style="color:rgba(238,242,255,.62)">' + nx.round + (nx.home ? ' · 홈' : ' · 원정') + '</div>' +
        '<div class="b" style="color:#eef2ff;font-size:12px">vs ' + esc(nx.oppShort) + ' <span class="tiny">전력 ' + lgCwcStr(nx.opp) + '</span></div></div>' +
        (nx.open ? '<button class="btn primary" data-act="cwc">클럽 월드컵 킥오프</button>' :
          '<span class="cwc-chip">리그 ' + nx.gate + 'R 후 개최</span>') + '</div>';
    } else if (c.champion === 'me') {
      html += '<div class="cwc-row"><span class="cwc-trophy">🏆</span><div class="b" style="font-size:12px">세계 클럽 월드컵 우승!</div>' +
        '<span class="cwc-chip w">우승 ' + (c.trophies || 0) + '회</span></div>';
    } else {
      html += '<div class="cwc-row"><span class="cwc-chip">' + (c.champion ? '탈락 · 우승 ' + esc(lgCwcShort(c.champion)) : '대진을 기다립니다') + '</span>' +
        '<span class="cwc-chip">우승 ' + (c.trophies || 0) + '회</span></div>';
    }
    html += '<div class="cwc-row"><button class="btn ghost sm" data-act="cwcbracket">대진표 보기</button>' +
      '<span class="tiny" style="color:rgba(238,242,255,.55)">라운드 경기는 리그 라운드를 소모하지 않습니다</span></div>';
    html += '</div>';
    return html;
  }
  function lgCwcBracketHTML() {
    var L = ensureLong(), c = L.cwc, i, j, col = '', cols = '';
    for (i = 0; i < DS.CWC_ROUNDS.length; i++) {
      var ties = c.rounds[i] || [];
      col = '<div class="bk-h">' + DS.CWC_ROUNDS[i] + '<em>' + (ties.length ? ties.length + '경기' : '대기') + '</em></div>';
      for (j = 0; j < ties.length; j++) {
        var t = ties[j], mine = (t.h === 'me' || t.a === 'me');
        col += '<div class="bk-tie' + (mine ? ' me' : '') + '"><span class="bk-t' + (t.win && t.win === t.h ? ' w' : '') + '">' + esc(lgCwcShort(t.h)) + '</span>' +
          '<b class="bk-s">' + (t.hs === null ? '-' : t.hs) + (t.pk ? '<em>PK' + t.pk[0] + '</em>' : '') + '</b></div>' +
          '<div class="bk-tie' + (mine ? ' me' : '') + '"><span class="bk-t' + (t.win && t.win === t.a ? ' w' : '') + '">' + esc(lgCwcShort(t.a)) + '</span>' +
          '<b class="bk-s">' + (t.as === null ? '-' : t.as) + (t.pk ? '<em>PK' + t.pk[1] + '</em>' : '') + '</b></div>';
      }
      cols += '<div class="bk-col">' + col + '</div>';
    }
    var hist = '', h;
    for (i = 0; i < c.history.length; i++) {
      h = c.history[i];
      hist += '<div class="row between tiny" style="padding:2px 0"><span>S' + h.season + ' · ' + esc(h.result || '') + '</span>' +
        '<span class="muted">' + esc(h.champion || '—') + '</span></div>';
    }
    setSheet('세계 클럽 월드컵 대진표',
      '<div class="bk-wrap">' + cols + '</div>' +
      '<div class="band">HISTORY<span>시즌별 성적</span></div>' + (hist || '<div class="tiny muted">아직 기록이 없습니다.</div>'));
  }
  /* 홈 — 특수 룰 시즌 카드 */
  function lgRuleHTML() {
    var cur = lgRuleCurrent(), L = ensureLong();
    if (!cur) { return ''; }
    var d = cur.def, r = cur.rec, pct = r.played ? Math.round((r.comply / r.played) * 100) : 0;
    var okNow = lgRuleLineupOk();
    return '<div class="card rule-card"><div class="card-head"><span class="dot"></span><b>' + d.icon + ' 특수 룰 시즌 · ' + esc(d.name) + '</b>' +
      '<span class="meta">S' + r.season + (r.grand ? ' · 10시즌 마일스톤 ×1.6' : '') + '</span></div>' +
      '<div class="tiny" style="color:rgba(253,243,216,.86)">' + esc(d.desc) + '</div>' +
      '<div class="cwc-row"><span class="cwc-chip' + (okNow ? ' w' : ' l') + '">' + (okNow ? '지금 선발 OK' : '지금 선발 위반') + '</span>' +
      '<span class="cwc-chip">준수 ' + (r.comply || 0) + '/' + (r.played || 0) + '경기 (' + pct + '%)</span>' +
      '<span class="cwc-chip">목표 60%</span>' +
      '<button class="btn ghost sm" data-act="lgrule">룰 보기</button></div>' +
      (okNow ? '' : '<div class="tiny" style="color:#ffc6b8;margin-top:3px">이대로 경기하면 <b>xG -8%·패스 오차 +5%</b> 패널티가 붙습니다 — 마이팀에서 ' + d.human + ' 선발을 채우세요.</div>') +
      '</div>';
  }
  /* 홈 — 100시즌 순환 요약(생태계 · 별 · 계약) */
  function lgCycleHTML() {
    var L = ensureLong(), eco = L.ai.lastEco, st = lgStars(), ct = L.contract, left = lgContractYearsLeft();
    var years = '', i;
    for (i = 0; i < 3; i++) { years += '<span class="ct-year' + (i < left ? ' on' : '') + '"></span>'; }
    var html = '';
    /* AI 생태계 */
    if (eco) {
      html += '<div class="card tight"><div class="card-head"><b>리그 생태계</b><span class="meta">S' + eco.season + ' · AI 동반 성장</span></div>';
      if (eco.wonder) {
        html += '<div class="lg-row"><span class="s">⭐</span><span class="t"><b>' + esc(eco.wonder.name) + '</b> <span class="tiny muted">' + esc(eco.wonder.teamShort) + ' · ' + eco.wonder.pos + ' · ' + eco.wonder.age + '세</span></span>' +
          '<span class="v gold">OVR ' + eco.wonder.ovr + '</span></div>';
      }
      if (eco.surprise) {
        html += '<div class="lg-row"><span class="s">📈</span><span class="t"><b>' + esc(eco.surprise.name) + '</b> <span class="tiny muted">올해의 신흥 강호</span></span>' +
          '<span class="v lime">+' + eco.surprise.gain + ' → ' + Math.round(eco.surprise.strength + AI_EFF_BONUS) + '</span></div>';
      }
      if (eco.fall) {
        html += '<div class="lg-row"><span class="s">📉</span><span class="t"><b>' + esc(eco.fall.name) + '</b> <span class="tiny muted">세대교체 실패</span></span>' +
          '<span class="v coral">' + Math.round(eco.fall.strength + AI_EFF_BONUS) + '</span></div>';
      }
      html += '<div class="tiny muted" style="margin-top:3px">우리 전력 ' + eco.mine + ' vs 1부 평균 ' + (eco.avg + AI_EFF_BONUS) +
        ' · 1부 상위 팀이 매 시즌 따라 올라옵니다 (상향 평준화 ' + (eco.boost ? '+' + eco.boost : '기본') + ')</div></div>';
    }
    /* 별 · 계약 */
    html += '<div class="card tight"><div class="card-head"><b>구단 유산</b><span class="meta">' + (ct.chapter || 1) + '번째 챕터 · 시즌 ' + S.season + '</span></div>' +
      '<div class="lg-grid">' +
      '<div class="lg-kpi"><b class="lg-stars">' + lgStarText(st.total) + '</b><span>구단 별 ' + st.total + '</span></div>' +
      '<div class="lg-kpi"><b>' + (L.legacy.numbers || []).length + '</b><span>영구 결번</span></div>' +
      '<div class="lg-kpi"><b class="lime">+' + lgBuffPct('train') + '%</b><span>구단 영구 버프</span></div>' +
      '</div>' +
      '<div class="row between" style="margin-top:5px"><div><div class="b" style="font-size:10.5px">감독 3년 계약</div>' +
      '<div class="tiny muted">' + (ct.start || 1) + '~' + (ct.end || 3) + ' 시즌 · ' + (left > 0 ? 'D-' + left : '만료 — 오퍼 대기') + '</div></div>' +
      '<div class="b" style="font-size:10px">' + lgStarChipsHTML() + '</div></div>' +
      '<div class="ct-years">' + years + '</div>' +
      '<div class="row" style="gap:4px;margin-top:4px"><button class="btn ghost sm" data-act="lgrecord">100시즌 기록실</button>' +
      (L.offers && L.offers.season === S.season ? '<button class="btn primary sm" data-act="lgoffer">계약 오퍼 보기</button>' : '') +
      '</div></div>';
    return html;
  }
  /* 클럽 · 기록 탭 — 100시즌 기록실 */
  function lgRecordHTML(part) {
    var L = ensureLong(), st = lgStars(), i, e, rows = '', nums = '', rec, list;
    var al = L.almanac.slice(-12).reverse();
    for (i = 0; i < al.length; i++) {
      e = al[i];
      rows += '<div class="lg-row"><span class="s">S' + e.s + '</span><span class="t">' + divName(e.div) + ' ' + e.rank + '위' +
        (e.champ ? ' · 🏆 ' + esc(e.champ) : '') + (e.contMe ? ' · 대륙 🏆' : '') + (e.cupMe ? ' · FA 🏆' : '') +
        (e.top ? ' · 득점왕 ' + esc(e.top.name) : '') + '</span>' +
        '<span class="v ' + (e.rank === 1 ? 'gold' : (e.out === '승격' ? 'lime' : (e.out === '강등' ? 'coral' : ''))) + '">' + esc(e.out || '') + '</span></div>';
    }
    var nn = (L.legacy.numbers || []).slice().reverse();
    for (i = 0; i < nn.length; i++) {
      e = nn[i];
      nums += '<div class="lg-relic"><span class="lg-no">' + e.no + '</span><div class="nm">' + esc(e.name) +
        '<em>' + e.pos + ' · S' + e.season + ' 은퇴 · ' + (e.apps || 0) + '경기 ' + (e.goals || 0) + '골</em></div>' +
        '<span class="lg-buff">동상</span></div>';
    }
    function recTable(title, arr, unit) {
      var h = '', j, r;
      for (j = 0; j < arr.length; j++) {
        r = arr[j];
        h += '<div class="lg-row"><span class="s">' + (j + 1) + '</span><span class="t">' + esc(r.name) + (r.mine ? ' <span class="chip lime">우리</span>' : '') + '</span>' +
          '<span class="v">' + (r[unit.k] || 0) + unit.u + '</span></div>';
      }
      return h ? '<div class="band">' + title + '<span>통산 TOP 10</span></div>' + h : '';
    }
    var chronicle = '<div class="card"><div class="card-head"><span class="dot"></span><b>100시즌 기록실</b>' +
      '<span class="meta">클럽 연혁 · ' + (L.almanac.length) + '시즌</span></div>' +
      '<div class="lg-grid">' +
      '<div class="lg-kpi"><b class="lg-stars">' + lgStarText(st.total) + '</b><span>별 ' + st.total + '</span></div>' +
      '<div class="lg-kpi"><b>' + st.league + '</b><span>1부 우승</span></div>' +
      '<div class="lg-kpi"><b>' + (st.cont + st.cwc) + '</b><span>대륙+월드컵</span></div>' +
      '</div>' +
      '<div class="tiny muted" style="margin-top:4px">FA컵 ' + st.cup + '회 · 대륙 챔피언스 ' + st.cont + '회 · 클럽 월드컵 ' + st.cwc + '회 · ' +
      '영구 버프 훈련·체력·유소년 +' + lgBuffPct('train') + '%</div>' +
      (rows ? '<div class="band">연대기<span>최근 12시즌</span></div>' + rows : '<div class="tiny muted" style="margin-top:4px">아직 연대기가 없습니다 — 시즌을 마치면 기록됩니다.</div>') +
      '</div>';
    var legacy = '<div class="card"><div class="card-head"><b>영구 결번 · 레전드 동상</b><span class="meta">' + (L.legacy.numbers || []).length + '명</span></div>' +
      (nums || '<div class="tiny muted">아직 결번이 없습니다. 통산 100경기 또는 5시즌 이상 뛴 레전드가 은퇴하면 등번호가 영구 결번되고 구단 버프(+1%)가 붙습니다.</div>') +
      '<div class="tiny muted" style="margin-top:4px">결번 1명당 훈련·체력·유소년 +1% (최대 +' + LG_STARS_MAX + '%)</div></div>';
    var totals = '<div class="card"><div class="card-head"><b>통산 기록</b><span class="meta">100시즌 보존</span></div>' +
      (recTable('최다 득점', L.records.goals, { k: 'g', u: '골' }) +
        recTable('최다 도움', L.records.assists, { k: 'a', u: '도움' }) +
        recTable('최다 출전', L.records.apps, { k: 'apps', u: '경기' }) ||
        '<div class="tiny muted">기록이 쌓이면 여기에 통산 TOP 10이 표시됩니다.</div>') +
      '</div>';
    /* v80 — 감독 챕터는 비어 있어도 카드를 남긴다(2열 짝이 무너지지 않게) */
    var chapter = '<div class="card"><div class="card-head"><b>감독 챕터</b><span class="meta">' + L.chapterLog.length + '번 이적</span></div>' +
      (L.chapterLog.length
        ? L.chapterLog.slice(-6).reverse().map(function (c) {
          return '<div class="lg-row"><span class="s">#' + c.chapter + '</span><span class="t">' + esc(c.from) + ' → <b>' + esc(c.to) + '</b> (' + divName(c.div) + ')</span><span class="v">S' + c.season + '</span></div>';
        }).join('')
        : '<div class="tiny muted">아직 구단을 옮긴 적이 없습니다. 3년 계약이 끝나고 다른 구단의 오퍼를 받으면 챕터가 늘어납니다.</div>') +
      '</div>';
    if (part === 'chronicle') { return chronicle; }
    if (part === 'legacy') { return legacy; }
    if (part === 'totals') { return totals; }
    if (part === 'chapter') { return chapter; }
    return chronicle + legacy + totals + chapter;
  }
  function lgRuleModal() {
    var L = ensureLong(), r = L.rule;
    if (!r) { return; }
    var cur = lgRuleCurrent(), sel = r.key || (cur ? cur.key : ''), i, opts = '';
    for (i = 0; i < r.opts.length; i++) {
      var d = DS.seasonRuleOf(r.opts[i]);
      if (!d) { continue; }
      opts += '<button class="rule-opt' + (sel === d.key ? ' on' : '') + '" data-act="lgrulepick" data-k="' + d.key + '">' +
        '<b>' + d.icon + ' ' + d.name + '</b><em>' + esc(d.line) + '</em>' +
        '<span class="rw">보상 ' + fmt(d.reward.money) + (r.grand ? ' ×1.6' : '') + ' · 명성 ' + d.reward.rep + '</span></button>';
    }
    setSheet('S' + r.season + ' 특수 룰 시즌',
      '<div class="tiny muted">' + (r.grand ? '10시즌 마일스톤 — 보상 ×1.6 · ' : '') +
      '이번 시즌 테마 룰을 하나 고르세요. 룰은 리그 경기 엔진에도 걸립니다(위반 시 xG -8% · 패스 오차 +5%).</div>' +
      '<div class="rule-pick" style="grid-template-columns:1fr">' + opts + '</div>' +
      '<div class="tiny muted" style="margin-top:6px">준수율 60% 이상이면 시즌 결산에서 특별 보상을 지급합니다.</div>', '', 1);
  }
  /* 계약 오퍼 모달 */
  function lgOfferModal() {
    var L = ensureLong(), list = (L.offers && L.offers.list) || [];
    if (!list.length) { return; }
    var i, rows = '';
    for (i = 0; i < list.length; i++) {
      var o = list[i];
      rows += '<div class="offer-card"><b>' + esc(o.title) + '</b><div class="sub">' + esc(o.sub) + '</div>' +
        '<div class="tags">' + o.tags.map(function (t) { return '<span class="chip">' + esc(t) + '</span>'; }).join('') +
        '<span class="chip lime">보너스 ' + fmt(o.money) + '</span></div>' +
        '<button class="btn ' + (o.kind === 'renew' ? 'primary' : '') + ' sm" data-act="lgtake" data-k="' + o.key + '">' +
        (o.kind === 'renew' ? '재계약 · 3년 더' : '이적 수락 · 새 챕터') + '</button></div>';
    }
    setSheet('감독 계약 만료 — 선택',
      '<div class="tiny muted">3년 계약이 끝났습니다. <b>감독 명성·스킬·100시즌 기록실 연대기는 그대로</b> 이어집니다. ' +
      '이적하면 새 구단에서 새 챕터가 시작됩니다(선수단·유산은 유지).</div>' + rows, '', 1);
  }

  /* ═══════════════ v109 — 7종 성향 팀컬러 · 7각 상성 · 국가대표팀 개편 ═══════════════ */
  function v109s() { return DS.V109 ? DS.V109.ensureState(S) : null; }
  function mgrLockNow() { return DS.V109 ? DS.V109.mgrLock(mgr()) : 'fight'; }
  function teamColorNow() { return DS.V109 ? DS.V109.teamColor(starters(), mgrLockNow()) : null; }
  function awayColorOf(prep) {
    if (!DS.V109 || !prep || !prep.squad) { return null; }
    return DS.V109.teamColor(prep.squad.slice(0, 11), prep.mgr ? DS.V109.mgrLock(prep.mgr) : null);
  }
  /* 국가대표팀 이름 — 나라 이름 + 대표팀(언어별) */
  /* 이 경기가 '국가대표팀' 경기인가 — HUD·결과서의 홈 이름을 바꾼다 */
  function natSideOn(kind) {
    return kind === 'worldcup' && !!DS.V109 && !!v107() && !!v107().wc.state && !!v107().wc.state.selDone;
  }
  function homeSideName(kind) { return natSideOn(kind) ? natTeamName() : S.club.name; }
  function natTeamName() {
    var nm = DS.Country ? DS.Country.name(S.country) : '';
    var sfx = (DS.I18N && DS.I18N.lang !== 'ko') ? DS.I18N.t('대표팀') : '대표팀';
    return nm ? nm + ' ' + sfx : sfx;
  }
  /* 선수 카드 옆 성향 배지 — 이적시장·유소년·선발 모두 같은 모양 */
  function lockChip(p) {
    if (!DS.V109 || !p || !p.lock) { return ''; }
    var L = DS.V109.lockOf(p.lock);
    return '<span class="lockchip" style="--lc:' + L.color + '"><i>' + DS.V109.iconOf(p.lock) + '</i>' + esc(L.name) + '</span>';
  }
  /* 감독 성향 배지 — 선수 lockChip 과 같은 모양·색·다국어 처리.
     v109 가 감독 50명에게 7종 성향을 균등 배분했지만 화면에 안 보이던 것을 채운다. */
  function mgrLockChip(m) {
    if (!DS.V109 || !m) { return ''; }
    var k = DS.V109.mgrLock(m);
    if (!k) { return ''; }
    var L = DS.V109.lockOf(k);
    return '<span class="lockchip mgrlk" style="--lc:' + L.color + '"><i>' + DS.V109.iconOf(k) + '</i>' + esc(L.name) + '</span>';
  }
  /* 스쿼드 상단 팀컬러 바 — '투지 4/5 · 다음 단계(+6)까지 1명' + 감독 일치 ×1.5 */
  function tcBarHTML() {
    var tc = teamColorNow();
    if (!DS.V109 || !tc) { return ''; }
    if (!tc.key) {
      return '<span class="tcbar off"><b>팀컬러</b><span>같은 성향 3명부터 시너지</span></span>';
    }
    return '<span class="tcbar" style="--tc:' + tc.color + '">' +
      '<b>' + tc.icon + ' ' + esc(tc.name) + ' ' + tc.count + (tc.next ? '/' + tc.next.need : '') + '</b>' +
      (tc.value ? '<em>+' + tc.value + '</em>' : '') +
      (tc.mgrMatch ? '<i class="x15">감독 일치 ×1.5</i>' : '') +
      (tc.next ? '<span class="tcnext">다음 단계(+' + tc.next.value + ')까지 ' + (tc.next.need - tc.count) + '명</span>' : '<span class="tcnext">최고 단계</span>') +
      '<button class="tcq" data-act="tc7" aria-label="7각 상성표">?</button></span>';
  }
  /* 경기 전 상대 주력 성향 상성 배지 + ? */
  function tcMatchHTML(prepH) {
    if (!DS.V109 || !prepH) { return ''; }
    var mine = teamColorNow(), theirs = awayColorOf(prepH);
    if (!mine || !theirs || !mine.key || !theirs.key) { return ''; }
    var mu = DS.V109.matchupText(mine.key, theirs.key);
    var cls = mu.edge > 0 ? 'win' : (mu.edge < 0 ? 'lose' : 'even');
    return '<div class="lb-tc ' + cls + '">' +
      '<span class="lbt-b" style="--lc:' + mine.color + '">' + mine.icon + ' ' + esc(mine.name) + ' ' + mine.count + '</span>' +
      '<b class="lbt-a">' + (mu.edge > 0 ? '▶' : (mu.edge < 0 ? '◀' : '·')) + '</b>' +
      '<span class="lbt-b r" style="--lc:' + theirs.color + '">' + theirs.icon + ' ' + esc(theirs.name) + ' ' + theirs.count + '</span>' +
      '<em>' + (mu.edge > 0 ? '상성 우위 +3~4%' : (mu.edge < 0 ? '⚠ 상대에게 상성 불리' : '상성 무관')) + '</em>' +
      '<button class="tcq" data-act="tc7" aria-label="7각 상성표">?</button></div>';
  }
  /* 7각 상성표 — 한눈에 보는 시트 */
  function tc7Sheet() {
    if (!DS.V109) { return; }
    var C = DS.V109.CYCLE, i, n = C.length, cx = 150, cy = 146, r = 104;
    function pt(i2) {
      var a = (-90 + i2 * 360 / n) * Math.PI / 180;
      return { x: cx + Math.cos(a) * r, y: cy + Math.sin(a) * r };
    }
    var lines = '', nodes = '', legend = '';
    for (i = 0; i < n; i++) {
      var p1 = pt(i), p2 = pt((i + 1) % n), a1 = Math.atan2(p2.y - p1.y, p2.x - p1.x);
      var x1 = p1.x + Math.cos(a1) * 22, y1 = p1.y + Math.sin(a1) * 22;
      var x2 = p2.x - Math.cos(a1) * 26, y2 = p2.y - Math.sin(a1) * 26;
      var L = DS.V109.lockOf(C[i]);
      lines += '<line x1="' + x1.toFixed(1) + '" y1="' + y1.toFixed(1) + '" x2="' + x2.toFixed(1) + '" y2="' + y2.toFixed(1) + '" stroke="' + L.color + '" stroke-width="1.6" opacity=".55" marker-end="url(#tc7a)"/>';
      legend += '<span class="tc7-lg" style="--lc:' + L.color + '">' + DS.V109.iconOf(C[i]) + ' ' + esc(L.name) + ' ▶ ' + esc(DS.V109.nameOf(C[(i + 1) % n])) + '</span>';
    }
    for (i = 0; i < n; i++) {
      var pp = pt(i), LL = DS.V109.lockOf(C[i]);
      nodes += '<g class="tc7-n"><circle cx="' + pp.x.toFixed(1) + '" cy="' + pp.y.toFixed(1) + '" r="19" fill="' + LL.color + '26" stroke="' + LL.color + '" stroke-width="1.6"/>' +
        '<text x="' + pp.x.toFixed(1) + '" y="' + (pp.y + 4).toFixed(1) + '" text-anchor="middle" font-size="11" font-weight="700" fill="' + LL.color + '">' + esc(LL.name) + '</text></g>';
    }
    setSheet('7각 성향 상성표',
      '<div class="tc7-flex"><div class="tc7-wrap"><svg viewBox="0 0 300 292" class="tc7svg">' +
      '<defs><marker id="tc7a" markerWidth="7" markerHeight="7" refX="6" refY="3" orient="auto"><path d="M0,0 L7,3 L0,6 z" fill="#d8e2c8"/></marker></defs>' +
      lines + nodes + '</svg></div>' +
      '<div class="tc7-side"><div class="tc7-top">상대 주력 성향을 상성으로 이기면 경기에서 <b>조직력·결정력 +3~4%</b> 우위가 붙습니다. 11명 중 가장 많은 성향이 그 팀의 주력입니다.</div>' +
      '<div class="tc7-legend">' + legend + '</div>' +
      '<div class="tiny muted">바깥 화살표는 ‘이긴다’ 방향입니다. 3·5·7·9·11명 팀컬러 시너지(조직력 +2·4·6·8·10)는 감독 성향이 같으면 ×1.5(3·6·9·12·15)가 됩니다.</div></div></div>',
      'tc7-sheet');
  }

  /* ── 국가대표팀 선발 시트 ─────────────────────────── */
  var natEdit = null;
  function natEditInit() {
    var w = v107() && v107().wc.state;
    var list = (w && w.squad && w.squad.length) ? w.squad.slice(0, 18) : DS.V109.autoNat(S, DS.V109.natPool(S), S.formation);
    natEdit = { list: list, filter: 'all', sort: 'ovr' };
    return natEdit;
  }
  function natPoolRows() {
    var pool = DS.V109.natPool(S), sel = {}, i, p, out = [];
    for (i = 0; i < natEdit.list.length; i++) { if (natEdit.list[i]) { sel[natEdit.list[i].id] = 1; } }
    for (i = 0; i < pool.length; i++) {
      p = pool[i];
      if (sel[p.id]) { continue; }
      if (natEdit.filter === 'd1' && p.homeDiv !== 1) { continue; }
      if (natEdit.filter === 'd2' && p.homeDiv !== 2) { continue; }
      if (natEdit.filter !== 'all' && natEdit.filter !== 'd1' && natEdit.filter !== 'd2' && p.lock !== natEdit.filter) { continue; }
      out.push(p);
    }
    if (natEdit.sort === 'lock') {
      out.sort(function (a, b) {
        var ia = DS.V109.CYCLE.indexOf(a.lock), ib = DS.V109.CYCLE.indexOf(b.lock);
        return (ia - ib) || (DS.ratingOf(b) - DS.ratingOf(a));
      });
    } else if (natEdit.sort === 'age') {
      out.sort(function (a, b) { return (a.age || 99) - (b.age || 99); });
    } else {
      out.sort(function (a, b) { return DS.ratingOf(b) - DS.ratingOf(a); });
    }
    return out;
  }
  function v109NatSheet() {
    if (!DS.V109) { return; }
    var w = v107() && v107().wc.state;
    if (!w) { toast('먼저 대표팀 감독 제안을 수락해 주세요.'); return; }
    if (!natEdit) { natEditInit(); }
    var i, p, chk = DS.V109.checkNat(natEdit.list);
    var tc = DS.V109.teamColor(natEdit.list.slice(0, 11), mgrLockNow());
    var divF = [{ k: 'all', n: '전체' }, { k: 'd1', n: '1부' }, { k: 'd2', n: '2부' }], divChips = '', lockChips = '', schips = '';
    for (i = 0; i < divF.length; i++) {
      divChips += '<button class="nfchip' + (natEdit.filter === divF[i].k ? ' on' : '') + '" data-act="v109natfilter" data-k="' + divF[i].k + '">' + divF[i].n + '</button>';
    }
    for (i = 0; i < DS.V109.CYCLE.length; i++) {
      var lk = DS.V109.CYCLE[i], lc = DS.V109.lockOf(lk);
      lockChips += '<button class="nfchip lk' + (natEdit.filter === lk ? ' on' : '') + '" style="--lc:' + lc.color + '" data-act="v109natfilter" data-k="' + lk + '">' + DS.V109.iconOf(lk) + ' ' + lc.name + '</button>';
    }
    var sorts = [{ k: 'ovr', n: 'OVR순' }, { k: 'lock', n: '성향순' }, { k: 'age', n: '나이순' }];
    for (i = 0; i < sorts.length; i++) {
      schips += '<button class="nfchip s' + (natEdit.sort === sorts[i].k ? ' on' : '') + '" data-act="v109natsort" data-k="' + sorts[i].k + '">' + sorts[i].n + '</button>';
    }
    var selRows = '', poolRows = '', pool = natPoolRows();
    for (i = 0; i < natEdit.list.length; i++) {
      p = natEdit.list[i];
      if (!p) { continue; }
      selRows += '<div class="natsel-row' + (i < 11 ? ' xi' : '') + '">' +
        '<span class="nsi">' + (i + 1) + '</span><b>' + esc(shortName(p.name)) + '</b>' +
        '<span class="nsp">' + esc(p.pos) + '</span>' + lockChip(p) +
        '<span class="nst">' + esc(p.homeTeam === 'me' ? '내 구단' : '') + '</span>' +
        '<em>' + DS.ratingOf(p) + '</em>' +
        '<button class="nsx" data-act="v109natdel" data-id="' + p.id + '" aria-label="빼기">✕</button></div>';
    }
    if (!selRows) { selRows = '<div class="tiny muted">아직 아무도 없습니다 — [추천 명단]을 눌러 시작하세요.</div>'; }
    for (i = 0; i < pool.length && i < 120; i++) {
      p = pool[i];
      poolRows += '<button class="natp-row" data-act="v109natadd" data-id="' + p.id + '">' +
        '<b>' + esc(shortName(p.name)) + '</b><span class="nsp">' + esc(p.pos) + '</span>' + lockChip(p) +
        '<span class="nst">' + esc(DS.V109.poolTeamName(S, p.homeTeam)) + '</span>' +
        '<em>' + DS.ratingOf(p) + '</em><span class="nadd">＋</span></button>';
    }
    if (!poolRows) { poolRows = '<div class="tiny muted" style="padding:8px">이 필터에 더 넣을 선수가 없습니다.</div>'; }
    var warnHTML = '';
    for (i = 0; i < chk.warn.length; i++) { warnHTML += '<div class="natwarn ' + chk.warn[i].k + '">' + esc(chk.warn[i].text) + '</div>'; }
    var body = '<div class="nat-top">' +
      '<div class="nat-sum"><b>' + chk.n + '</b><span>/18명</span></div>' +
      '<div class="nat-btns">' +
      '<button class="btn primary sm" data-act="v109natfill">추천 명단</button>' +
      '<button class="btn dark sm" data-act="v109natclear">비우기</button>' +
      '<button class="btn gold sm" data-act="v109natok">18명 확정</button>' +
      '</div></div>' + warnHTML +
      '<div class="nat-tc" style="--lc:' + tc.color + '">' + (tc.key ? ('🌐 ' + tc.name + ' 팀컬러 ' + tc.count + ' · 조직력 +' + tc.value + (tc.mgrMatch ? ' · 감독 일치 ×1.5' : '')) : '같은 성향 3명부터 팀컬러 시너지') + '</div>' +
      '<div class="nat-filter"><span>부</span>' + divChips + '<i class="nfsep"></i><span>성향</span>' + lockChips + '<i class="nfsep"></i>' + schips + '</div>' +
      '<div class="nat-cols"><div class="nat-col"><div class="nc-h">소집 명단 (1~11 선발 · 12~18 벤치)</div>' + selRows + '</div>' +
      '<div class="nat-col"><div class="nc-h">1·2부 전 구단 후보 ' + pool.length + '명</div>' +
      '<div class="nat-pool">' + poolRows + '</div></div></div>';
    setSheet('국가대표팀 선발 — 1·2부 전 구단', body, 'nat-sheet');
  }
  function v109NatConfirm() {
    var w = v107() && v107().wc.state;
    if (!w || !natEdit) { return; }
    var chk = DS.V109.checkNat(natEdit.list);
    if (!chk.ok) { toast(chk.warn.length ? chk.warn[0].text : '선발 11명이 필요합니다.'); return; }
    w.squad = natEdit.list.slice(0, 18);
    w.selDone = true;
    w.formation = S.formation;
    if (!w.opinion || typeof w.opinion.score !== 'number') {
      w.opinion = DS.V109.opinionStart(w.squad, mgrLockNow(), S);
    }
    natEdit = null;
    closeModal();
    save();
    renderSmatch();
    var tc = DS.V109.teamColor(w.squad.slice(0, 11), mgrLockNow());
    toast('🌍 대표팀 18명 확정 — ' + DS.V109.colorLine(tc));
  }

  /* ── 대회 직전 돌발 변수 (1회 · 2~3택) ─────────────── */
  function v109WcEventSheet() {
    var w = v107() && v107().wc.state;
    if (!w || !DS.V109) { return; }
    var ev = DS.V109.eventFor(w.season);
    w._evKey = ev.k;
    var i, opts = '';
    for (i = 0; i < ev.opts.length; i++) {
      var o = ev.opts[i];
      opts += '<button class="wcev-opt" data-act="v109wcev" data-k="' + o.k + '"><b>' + esc(o.name) + '</b><span>' + esc(o.desc) + '</span></button>';
    }
    setSheet('대회 직전 돌발 변수 · ' + ev.name,
      '<div class="tiny muted">' + esc(ev.desc) + '</div>' + opts +
      '<div class="tiny muted">선택은 이번 대회 1회뿐입니다.</div>', 'wcev', 1);
  }
  function v109WcEventPick(k) {
    var w = v107() && v107().wc.state;
    if (!w || !DS.V109) { return; }
    var ev = DS.V109.eventFor(w.season), i, opt = null;
    for (i = 0; i < ev.opts.length; i++) { if (ev.opts[i].k === k) { opt = ev.opts[i]; } }
    if (!opt) { return; }
    DS.V109.applyEvent(w, opt);
    closeModal();
    save();
    renderSmatch();
    toast('📰 [한하늘 특파원] ' + opt.name + ' — ' + opt.desc);
  }

  /* ── 국가대표팀 월드컵 카드 ───────────────────────── */
  function v109WcHTML() {
    if (!DS.V109 || !DS.V107) { return typeof v107WcHTML === 'function' ? v107WcHTML() : ''; }
    var v = v107(), n = DS.V109.ensureState(S).nat, w = v && v.wc.state;
    var unlocked = DS.V109.unlocked(S);
    var head = '<div class="card wc-card span2"><div class="card-head"><span class="dot"></span><b>🌍 국가대표팀 · 월드컵</b>' +
      '<span class="meta">' + (unlocked ? '1부 우승 해금' : '1부 우승 시 해금') + '</span></div>';
    var last = '';
    if (w && w.results && w.results.length) {
      last = '<div class="tiny" style="color:rgba(238,242,255,.5);margin-top:3px">지난 대회(S' + w.season + ') — ' +
        (w.champion ? '🏆 우승' : (w.results[w.results.length - 1].stage + ' 탈락')) + ' · 통산 우승 ' + (v.wc.trophies || 0) + '회</div>';
    }
    if (!unlocked) {
      return head + '<div class="wc-lock"><b>🔒 1부 리그 우승을 달성하면 국가대표팀 감독 제안이 열립니다.</b>' +
        '<span>' + (S.division === 1 ? ('지금 1부 ' + ourRank() + '위 — 우승까지 ' + Math.max(0, ourRank() - 1) + '계단') : '지금 2부 리그 — 먼저 1부 승격을 노리세요') + '</span></div>' + last + '</div>';
    }
    var active = !!(w && w.started && w.season === S.season && w.alive && w.round < DS.V109.WC.stages.length);
    if (!active) {
      if (DS.V109.wcDue(S, S.season)) {
        return head + '<div class="tiny" style="color:rgba(238,242,255,.62);margin-bottom:7px">시즌 ' + S.season + ' — 대표팀 감독 제안이 도착했습니다. <b>1·2부 전 구단</b>에서 18명을 직접 소집해 <b>조별 3경기 → 4강 → 결승</b>을 지휘합니다.</div>' +
          '<button class="btn gold wide" data-act="v107wcaccept">대표팀 감독 수락 · 선수단 구성</button>' + last + '</div>';
      }
      return head + '<div class="tiny" style="color:rgba(238,242,255,.62)">다음 월드컵은 <b>시즌 ' + (n.nextAt || 0) +
        '</b> — 4시즌마다 대표팀 감독 제안이 옵니다.' + (n.titles ? ' · 1부 우승 ' + n.titles + '회' : '') + '</div>' + last + '</div>';
    }
    var nx = DS.V109.wcNext(S), op = w.opinion || { score: 50 }, ol = DS.V109.opinionLabel(op.score || 50);
    var tc = (w.squad && w.squad.length) ? DS.V109.teamColor(w.squad.slice(0, 11), mgrLockNow()) : null;
    var group = w.round < DS.V109.WC.groupGames;
    var stageLine = group ? ('조별리그 ' + (w.round + 1) + '/3 · ' + w.wins + '승 — 2승 이상이면 4강') : (DS.V109.WC.stages[w.round] + ' · 지면 탈락');
    return head +
      '<div class="wc-row"><span class="wc-chip">' + DS.V109.WC.stages[w.round] + '</span>' +
      '<b class="b" style="color:#eef2ff;font-size:12px">vs ' + esc(nx ? nx.team.short : '') + ' <span class="tiny">전력 ' + (nx ? nx.team.strength : '') + '</span></b>' +
      (w.selDone ? '<button class="btn gold sm" data-act="v109wckick">월드컵 킥오프</button>' : '<button class="btn gold sm" data-act="v109natsheet">선수단 구성</button>') +
      '</div>' +
      '<div class="wc-op-row"><span>국민 여론</span><div class="wc-op-bar"><i style="width:' + clamp(op.score || 50, 0, 100) + '%;background:' + ol.color + '"></i></div>' +
      '<b style="color:' + ol.color + '">' + ol.name + ' ' + (op.score || 50) + '</b></div>' +
      (op.head ? '<div class="wc-op-head">📰 ' + esc(op.head) + '</div>' : '') +
      '<div class="tiny" style="color:rgba(238,242,255,.55);margin-top:4px">' + stageLine +
      (tc && tc.key ? ' · 팀컬러 ' + esc(tc.name) + ' ' + tc.count + ' (+' + tc.value + ')' : '') + '</div>' +
      '<div class="row" style="gap:4px;margin-top:5px;flex-wrap:wrap">' +
      (w.selDone ? '<button class="btn dark sm" data-act="v109natsheet">선발 명단 · 교체</button>' : '') +
      (!w.event && w.round === 0 ? '<button class="btn sm" data-act="v109wcev0">대회 직전 변수</button>' : '') +
      '<button class="btn ghost sm" data-act="tc7">7각 상성표 ?</button></div>' +
      '<div class="tiny" style="color:rgba(238,242,255,.4);margin-top:4px">무승부는 승부차기 · 리그 라운드·S매치 이용권을 쓰지 않습니다</div></div>';
  }
  function v109WcKick() {
    var w = v107() && v107().wc.state;
    if (!w || !DS.V109) { return; }
    if (!w.selDone || !w.squad || w.squad.length < 11) { v109NatSheet(); toast('먼저 선발 11명을 확정해 주세요.'); return; }
    if (!w.event && w.round === 0) { v109WcEventSheet(); return; }
    closeModal();
    startMatch('worldcup');
  }
  function v109Action(act, t) {
    if (!act || act.indexOf('v109') !== 0) { return false; }
    var k = (t && t.getAttribute) ? t.getAttribute('data-k') : '';
    var id = (t && t.getAttribute) ? t.getAttribute('data-id') : '';
    if (act === 'v109tc7') { tc7Sheet(); return true; }
    if (act === 'v109natsheet') { v109NatSheet(); return true; }
    if (act === 'v109natfilter') { if (natEdit) { natEdit.filter = k; } v109NatSheet(); return true; }
    if (act === 'v109natsort') { if (natEdit) { natEdit.sort = k; } v109NatSheet(); return true; }
    if (act === 'v109natadd') {
      if (!natEdit) { natEditInit(); }
      if (natEdit.list.length >= 18) { toast('18명이 가득 찼습니다 — 한 명을 빼고 넣어 주세요.'); return true; }
      var pool = DS.V109.natPool(S), i, hit = null;
      for (i = 0; i < pool.length; i++) { if (pool[i].id === id) { hit = pool[i]; } }
      if (hit) { natEdit.list.push(hit); v109NatSheet(); }
      return true;
    }
    if (act === 'v109natdel') {
      if (!natEdit) { return true; }
      natEdit.list = natEdit.list.filter(function (p) { return p && p.id !== id; });
      v109NatSheet();
      return true;
    }
    if (act === 'v109natfill') {
      natEdit.list = DS.V109.autoNat(S, DS.V109.natPool(S), S.formation);
      v109NatSheet();
      return true;
    }
    if (act === 'v109natclear') { natEdit.list = []; v109NatSheet(); return true; }
    if (act === 'v109natok') { v109NatConfirm(); return true; }
    if (act === 'v109wckick') { v109WcKick(); return true; }
    if (act === 'v109wcev0') { v109WcEventSheet(); return true; }
    if (act === 'v109wcev') { v109WcEventPick(k); return true; }
    return false;
  }

  /* ═══════════════════════════════════════════════════════════════════
     v114 — 건물 진입형 허브(클럽 · S매치 · 이적시장) 연결부
     화면(2.5D 건물 캠퍼스)은 js/v114.js 가 그린다. 여기서는 그 화면이
     쓰는 ① 건물 안 본문(기존 생성기 재사용) ② 상태 배지 ③ 머리칩 ④ 시트 열기를 준다.
     ═══════════════════════════════════════════════════════════════════ */
  function v114Items() {
    var it = (S.v42 && S.v42.items) ? S.v42.items : null;
    if (!it) { return { book: 0, shard: 0, core: 0, sum: 0 }; }
    var b = it.book || 0, s = it.shard || 0, c = it.core || 0;
    return { book: b, shard: s, core: c, sum: b + s + c };
  }
  /* 허브 문구는 7개 언어 사전(js/i18n/v114-*.js)을 거친다 */
  function v114T(s, vars) {
    try { return (DS.I18N && DS.I18N.t) ? DS.I18N.t(s, vars) : s; } catch (e) { return s; }
  }
  DS.Zone = {
    /* ① 건물 안 본문 — renderClub/renderSmatch/renderShop 의 해당 섹션 */
    body: function (zone, key) {
      if (zone === 'club') { return renderClub(key) || ''; }
      if (zone === 'smatch') { return renderSmatch(key) || ''; }
      if (zone === 'shop') { return renderShop(key) || ''; }
      return '';
    },
    /* ② 건물 카드 배지 — '지금 할 수 있는 것'만 짧게 */
    badge: function (zone, key) {
      if (zone === 'club') {
        if (key === 'tactics') {
          var v = v114Items();
          return v.sum > 0 ? { t: v114T('교본 {a} · 조각 {b}', { a: v.book, b: v.shard }), tone: 'gold' }
            : { t: v114T('교본 {a} · 조각 {b}', { a: 0, b: 0 }), tone: 'mute' };
        }
        if (key === 'medical') {
          var tired = tiredCount();
          if (tired > 0) { return { t: v114T('지친 선수 {n}명', { n: tired }), tone: '' }; }
          return restAvailable() ? { t: v114T('무료 휴식 가능'), tone: 'lime' } : { t: v114T('휴식 사용함'), tone: 'mute' };
        }
        if (key === 'youth') {
          var ny = (S.youth && S.youth.intake) ? S.youth.intake.length : 0;
          return { t: v114T('유망주 {n}명', { n: ny }), tone: ny > 0 ? '' : 'mute' };
        }
        if (key === 'training') {
          var rc = retireCandidates().length, nr = (S.reserve && S.reserve.ids) ? S.reserve.ids.length : 0;
          if (rc > 0) { return { t: v114T('은퇴 {n}명', { n: rc }), tone: 'lime' }; }
          return { t: v114T('2군 {n}명', { n: nr }), tone: nr > 0 ? '' : 'mute' };
        }
        if (key === 'hof') {
          var tr = (S.cup && S.cup.trophies) ? S.cup.trophies : 0;
          var hall = (S.hof && S.hof.length) ? S.hof.length : 0;
          return { t: v114T('트로피 {a} · 명전 {b}', { a: tr, b: hall }), tone: tr > 0 ? 'gold' : 'mute' };
        }
        if (key === 'office') { return { t: v114T('자금 {v}', { v: fmt(S.money) }), tone: 'gold' }; }
      }
      if (zone === 'smatch') {
        if (key === 'stadium') { return { t: v114T('이용권 {n}장', { n: S.smatchTickets }), tone: S.smatchTickets > 0 ? 'lime' : 'mute' }; }
        if (key === 'arena') {
          var m = ensureSMatch();
          return { t: m.weekCleared ? v114T('이번 주 클리어') : v114T('이번 주 도전'), tone: m.weekCleared ? 'lime' : '' };
        }
        if (key === 'hall') {
          var m2 = ensureSMatch(), got = 0, bi;
          for (bi = 0; bi < SM_BADGES.length; bi++) { if (m2.badges[SM_BADGES[bi].k]) { got++; } }
          return { t: v114T('승 {a} · 배지 {b}/{c}', { a: m2.w, b: got, c: SM_BADGES.length }), tone: got > 0 ? 'gold' : 'mute' };
        }
      }
      if (zone === 'shop') {
        var t = ensureMarket();
        if (key === 'nego') { return { t: mktOpen() ? v114T('매물 {n}명', { n: t.listings.length }) : v114T('이적시장 마감'), tone: mktOpen() ? 'lime' : 'mute' }; }
        if (key === 'scout') { return { t: v114T('갱신 {v}', { v: fmt(scoutCost(MKT_REROLL)) }), tone: S.money >= scoutCost(MKT_REROLL) ? '' : 'mute' }; }
        if (key === 'out') { return { t: v114T('내 매물 {n}', { n: t.myListings.length }), tone: t.myListings.length > 0 ? 'gold' : 'mute' }; }
      }
      return null;
    },
    /* ③ 허브 머리칩 */
    chips: function (zone) {
      if (zone === 'club') {
        var v = v114Items();
        return '<span class="cp-chip">' + esc(v114T('명성 {v}', { v: repNow() })) + '</span>' +
          '<span class="cp-chip gold">MP ' + mpNow() + '</span>' +
          '<span class="cp-chip">' + V42_ITEM_ICON.book + ' ' + v.book + ' · ' + V42_ITEM_ICON.shard + ' ' + v.shard + '</span>';
      }
      if (zone === 'smatch') {
        return '<span class="cp-chip lime">' + esc(v114T('이용권 {n}장', { n: S.smatchTickets })) + '</span>' +
          '<span class="cp-chip' + (S.smatchStreak >= 3 ? ' gold' : '') + '">' + esc(v114T('연승 {n}', { n: S.smatchStreak })) + '</span>' +
          '<span class="cp-chip">' + esc(roundLabel()) + '</span>';
      }
      if (zone === 'shop') {
        var mk = ensureMarket(), op = mktOpen();
        return '<span class="cp-chip gold">' + esc(v114T('자금 {v}', { v: fmt(S.money) })) + '</span>' +
          '<span class="cp-chip ' + (op ? 'lime' : '') + '">' + esc(op ? v114T('개장 · 매물 {n}', { n: mk.listings.length }) : v114T('이적시장 마감')) + '</span>' +
          '<span class="cp-chip">' + esc(v114T('선수단 {n}/18', { n: S.squad.length })) + '</span>';
      }
      return '';
    },
    /* ④ 건물 창 열기 — 기존 #modal(sheet) 그대로 */
    sheet: function (title, body, cls) {
      setSheet(title, body, cls || 'hb-sheet');
      var m = document.getElementById('modal');
      if (m) { try { paintEmblems(m); } catch (ePE) { /* 캔버스 없음 */ } }
      return m;
    },
    close: closeModal,
    clubSub: function (v) {
      if (v) { clubSub = v; if (S.v42) { S.v42.sub = v; } }
      return clubSub;
    }
  };

  DS.game = {
    state: function () { return S; },
    /* v89 — 구단 비서 QA 훅(검수 하네스 전용) */
    secretary: {
      state: function () { return secState(); },
      cur: function () { return secCur(); },
      open: function () { secretarySheet(); },
      tut: function (step) { secTutOpen(step || 0); },
      tutStart: function () { return secTutMaybeStart(); },
      brief: function () { return secShowBrief(); },
      notices: function () { return secNotices(); },
      count: function () { return secNoticeCount(); },
      pick: function (id) { secPick(id); },
      afterMatch: function () { secAfterMatch(); },
      /* v91 — 창단식 QA 훅 */
      found: {
        open: function () { return secFoundOpen(); },
        need: function () { return !secState().found; },
        draft: function () { return foundDraft ? JSON.parse(JSON.stringify(foundDraft)) : null; },
        done: function () { return fdDone(); },
        skip: function () { return fdSkip(); },
        club: clubFounded
      }
    },
    save: save,
    /* v98 — 보상형 광고 보상 적용(iap.js 가 부른다) */
    applyAdReward: function (kind, amount) { return applyAdReward(kind, amount); },
    /* v90 — 방어 코드 QA 훅(검수 하네스 전용) */
    qa: {
      autoLineup: function (squad, form) { return autoLineup(squad || S.squad, form || S.formation); },
      moneySafe: moneySafe,
      saveError: function () { return { fails: SAVE_FAILED, msg: SAVE_ERR_MSG }; },
      saveNow: function () { return save(); },
      /* v98 — ⑤·⑥·⑧·⑨ QA */
      fillHole: function (lineup, squad, form) { return fillHoleLineup(lineup || S.lineup, squad || S.squad, form || S.formation); },
      reflow: function (lineup, squad, form) { return reflowLineup(lineup || S.lineup, squad || S.squad, form || S.formation); },
      removeFromSquad: function (id) { var p = byId(id); if (!p) { return false; } removeFromSquad(p); save(); return true; },
      doFormation: function (f) { doFormation(f); return S.lineup.slice(); },
      lineup: function () { return S.lineup.slice(); },
      bench: function () { return S.bench.slice(); },
      touchInit: function () { return touchInit(); },
      ctacVal: ctacVal,
      condCost: condCostOf,
      condCostText: condCostText,
      /* v105 — 방출·정원 초과 시트 QA(하네스 전용) */
      squadSheet: function (pending) {
        var t = null;
        try { t = ensureMarket(); } catch (e) { t = null; }
        var id = pending && pending.id ? pending.id : (t && t.listings && t.listings[0] ? t.listings[0].id : '');
        openSquadFullSheet({ kind: (pending && pending.kind) || 'sign', id: id });
        return true;
      },
      releaseList: function () { openReleaseList(); return true; },
      releaseAsk: function (id) { openReleaseAsk(id || (S.squad[0] && S.squad[0].id)); return true; },
      halfMin: halfMinOf,
      incomeK: function () { return INCOME_K; },
      cash: cash,
      seasonPrize: seasonPrize,
      retireCandidates: function () { return retireCandidates().map(function (p) { return { id: p.id, name: p.name, age: p.age, pos: p.pos }; }); },
      retireNextRole: retireNextRole,
      staff: function () { return JSON.parse(JSON.stringify(ensureV80().staff)); },
      service: function () { return { condition: S.condition, money: S.money, squad: S.squad.length, round: S.round, season: S.season }; },
      /* v112 — 코믹 톤 문구 QA(하네스 전용 · 읽기만 한다) */
      v112: {
        events: function () {
          return EVENT_POOL.map(function (e) {
            return { k: e.k, name: e.name, desc: e.desc,
              opts: e.opts.map(function (o) { return { name: o.name, note: o.note }; }) };
          });
        },
        cuts: function () { return OP_CUTS.map(function (c) { return { t: c.t, p: c.p }; }); },
        managers: function () { return DS.MANAGERS.map(function (m) { return { id: m.id, line: m.tacticLine, story: m.story }; }); },
        lines: function () { return DS.V112 ? DS.V112.lines() : []; },
        scenario: function (gf, ga, goals) { return DS.V112 ? DS.V112.scenario(gf, ga, goals || []) : ''; },
        eventOpen: function (k) { var ev = ensureEvents(); ev.pending = k; save(); return openLockerEvent(); }
      },
      /* v113 — 하프타임 팀 토크 · 주간 디비전 QA(하네스 전용) */
      v113: {
        talk: function () { return DS.V113 ? DS.V113.qa.talk() : []; },
        talkSheet: function () { v113Talk = { shown: 0, key: null }; return v113TalkOpen(); },
        talkState: function () { return talkStateNow(); },
        talkPick: function (k) { return DS.Match && DS.Match.teamTalk ? DS.Match.teamTalk(k) : null; },
        talkSkip: function () { if (DS.Match && DS.Match.teamTalk) { DS.Match.teamTalk(''); } v113Talk.key = null; return true; },
        talkInfo: function () { return (DS.Match && DS.Match.v113) ? DS.Match.v113() : null; },
        talkAfter: function () { v113HalftimeAfter(); return true; },
        wk: function () { return DS.V113 ? DS.V113.state(S) : null; },
        wkRaw: function () { return S.wkdiv ? JSON.parse(JSON.stringify(S.wkdiv)) : null; },
        badge: function () { var e = document.querySelector('#screen-home .wk-badge'); return e ? e.innerText.replace(/\n/g, ' ').trim() : ''; },
        open: function () { return openWkSheet(); },
        claim: function (k) { return DS.V113 ? DS.V113.claim(S, k) : null; },
        claimUi: function (k) { return wkClaimAct(k); },
        settleSheet: function (sum) {
          var s2 = sum || (S.wkdiv && S.wkdiv.settle) || (S.wkdiv && S.wkdiv.hist && S.wkdiv.hist[S.wkdiv.hist.length - 1]);
          if (!s2) { return false; }
          setSheet('🏅 ' + T('주간 정산'), wkSettleHTML(s2), 'wk-sheet', 1);
          return true;
        },
        league: function (gf, ga, win) { return DS.V113 ? DS.V113.onLeague(S, gf, ga, win) : null; },
        setWeekStart: function (ms) { if (S.wkdiv) { S.wkdiv.start = ms; } return S.wkdiv ? S.wkdiv.start : null; },
        tick: function () { wkTick(); return DS.V113 ? DS.V113.state(S) : null; },
        save: function () { return save(); },
        /* 경기 중 실시간 선발 평균 체력(교체창 숫자) */
        liveAvg: liveSquadAvg
      },
      /* v99 ④ — 사기 표시 검증용: 화면에 찍힌 값과 내부 계산값을 그대로 대조한다 */
      /* v106 — 사기 → 개인 체력: 화면 값과 내부 값을 그대로 대조한다 */
      mood: function () {
        var st = starters(), i, sum = 0, n = 0;
        for (i = 0; i < st.length; i++) { if (st[i]) { sum += condOf(st[i]); n += 1; } }
        return { condition: S.condition, avg: n ? Math.round(sum / n) : 0, tired: tiredCount(), morale: 66,
          form: (S.form || []).slice(), moraleRemoved: true };
      },
      /* v106 — 개인 체력·연구소 개인 전수·특훈 코스·상금/2부 상향 검증 훅 */
      v106: function () {
        return {
          ver: 106, sponsors: DS.SPONSORS.length, gate: COND_GATE, drink: DRINK_PRICE,
          benchRecover: DS.V106.benchRecover, div2Boost: DS.V106.div2Boost, agingStart: DS.AGING_START,
          academy: academyRewardTable(),
          avg: S.condition, tired: tiredCount(),
          cond: S.squad.map(function (p) { return { id: p.id, name: p.name, cond: condOf(p), xi: S.lineup.indexOf(p.id) >= 0 }; }),
          courses: DS.TRAIN_COURSES.map(function (c) { return { key: c.key, name: c.name, skill: c.skill, gkOnly: !!c.gkOnly, gain: c.gain }; }),
          research: DS.RESEARCH.map(function (r) { return { k: r.k, name: r.name, cost: r.cost, personal: DS.researchIsPersonal(r.k) }; }),
          owned: (function () { var o = {}, i; for (i = 0; i < S.squad.length; i++) { o[S.squad[i].id] = passOwnedOf(S.squad[i]).slice(); } return o; })()
        };
      },
      setCond: function (id, v) { var p = byId(id); if (!p) { return null; } setCond(p, v); syncTeamCond(); save(); return p.cond; },
      teamCond: function (v) { return teamCond(v); },
      trainCourse: function (key, id) {
        var p = byId(id) || starters()[0];
        if (!p) { return null; }
        trainSel.playerId = p.id; trainSel.course = key;
        S.money = Math.max(S.money, 50000);
        var before = { s: p.s, t: p.t, p: p.p, skill: p.skill };
        doTrain();
        return { before: before, after: { s: p.s, t: p.t, p: p.p, skill: p.skill }, trained: (p.trained || []).slice() };
      },
      researchPick: function (k, id) { doResearchPass(id, k); return true; },
      researchSheet: function (k) { researchTargetSheet(k); return true; },
      grantItems: function (shard, book) { var v = ensureV42(); v.items.shard = shard; v.items.book = book; save(); return v.items; },
      aging: function (id, n) {
        var p = byId(id) || S.squad[0], i, out = { before: DS.ratingOf(p), s: p.s, pp: p.p, t: p.t, hits: 0 };
        for (i = 0; i < (n || 100); i++) { if (DS.agingTick(p)) { out.hits += 1; } }
        p.stats = DS.statSheet(p);
        out.after = DS.ratingOf(p); out.s2 = p.s; out.p2 = p.p; out.t2 = p.t;
        out.f = { s: Math.round((p.fs || 0) * 100) / 100, t: Math.round((p.ft || 0) * 100) / 100, p: Math.round((p.fp || 0) * 100) / 100 };
        save();
        return out;
      },
      div2: function () {
        var t2 = null, i;
        for (i = 0; i < DS.TEAMS.length; i++) { if (teamDiv(DS.TEAMS[i].id) === 2) { t2 = DS.TEAMS[i]; break; } }
        if (!t2) { return null; }
        var sq = buildAwaySquad(t2, '4-4-2'), sum = 0, j;
        for (j = 0; j < sq.length; j++) { sum += DS.ratingOf(sq[j]); }
        return { id: t2.id, name: t2.name, strength: t2.strength, eff: effPowOf(t2), squadAvg: Math.round(sum / Math.max(1, sq.length) * 10) / 10 };
      },
      /* ═════════ v107 QA — 스킬트리 게이트 · 시너지 · 비서 2줄 · 스킨 · 프레스티지/캠프 · 월드컵 · 광장 ═════════ */
      /* v109 — 7종 성향 팀컬러·7각 상성·국가대표 개편 계측 */
      v109: function () {
        var s9 = DS.V109 ? DS.V109.ensureState(S) : null, w = v107() ? v107().wc.state : null;
        var tc = teamColorNow();
        return {
          ver: 109, unlocked: DS.V109 ? DS.V109.unlocked(S) : false,
          nat: s9 ? JSON.parse(JSON.stringify(s9.nat)) : null,
          due: DS.V109 ? DS.V109.wcDue(S, S.season) : false,
          nextAt: DS.V109 ? DS.V109.nextWindow(S) : 0,
          teamColor: tc, mgrLock: mgrLockNow(), mgrDist: DS.V109 ? DS.V109.mgrDist() : null,
          wc: w ? { round: w.round, wins: w.wins, alive: w.alive, selDone: !!w.selDone, squad: (w.squad || []).length,
            opinion: w.opinion || null, event: w.event || null, results: (w.results || []).slice(),
            next: DS.V109 ? DS.V109.wcNext(S) : null } : null,
          steps: DS.V109 ? DS.V109.qa.steps() : null,
          dist7: DS.V109 ? DS.V109.qa.dist7(S) : null
        };
      },
      /* v109 — 검수 하네스: 대표팀 수락 → 추천 명단 → 확정 → 한 경기 정산 */
      v109nat: {
        accept: function () { return v107Action('v107wcaccept', null); },
        open: function () { v109NatSheet(); return true; },
        auto: function () { natEdit = null; natEditInit(); return natEdit.list.map(function (p) { return { name: p.name, pos: p.pos, lock: p.lock, ovr: DS.ratingOf(p) }; }); },
        confirm: function () { if (!natEdit) { natEditInit(); } v109NatConfirm(); return v107() ? v107().wc.state : null; },
        filter: function (k) { if (natEdit) { natEdit.filter = k; } v109NatSheet(); return true; },
        poolSize: function () { return DS.V109.natPool(S).length; },
        event: function (k) { if (k) { v109WcEventPick(k); } else { v109WcEventSheet(); } return true; },
        finish: function (gf, ga, pk) { return v107WcFinish(gf, ga, pk || null); },
        kick: function () { v109WcKick(); return true; },
        title: function () { DS.V109.titleWon(S, S.season); var o = DS.V109.offer(S, S.season); return { titles: DS.V109.ensureState(S).nat.titles, offer: o }; }
      },
      v107: function () {
        var v = v107(), ms = DS.V107.mpState(S);
        return {
          ver: 107,
          mp: mpNow(), season: S.season, mpState: ms, mpCap: DS.V107.mpCap(S.season),
          prestige: v.prestige, prestigeFx: prestigeNow(),
          camp: { season: v.camp.season, count: v.camp.count, per: DS.V107.CAMP.perSeason, cost: DS.V107.CAMP.cost },
          fire: { on: v.fire.on, owned: v.fire.owned.slice() },
          emb: { on: v.emb.on, owned: v.emb.owned.slice() },
          ai: { bonus: DS.V107.aiBonus(S), hist: v.ai.hist.slice(-3) },
          wc: { due: DS.V107.wcDue(S.season), state: v.wc.state ? JSON.parse(JSON.stringify(v.wc.state)) : null, trophies: v.wc.trophies || 0, next: DS.V107.wcNext(S) },
          tree: (function () {
            var brs = DS.V107.tree(mgr().tacticStyle), out = [], i, j, b, n;
            for (i = 0; i < brs.length; i++) {
              b = brs[i]; var nodes = [];
              for (j = 0; j < b.nodes.length; j++) {
                n = b.nodes[j];
                var g = DS.V107.nodeGate(n, S.season, !!b.style);
                nodes.push({ k: n.k, name: n.name, cost: n.cost, season: g.need, open: g.ok, owned: skillOwned(n.k) });
              }
              out.push({ key: b.key, name: b.name, style: !!b.style, nodes: nodes });
            }
            return out;
          })(),
          synergy: synNow().map(function (x) { return { k: x.k, name: x.name, fx: x.fx }; }),
          synFx: DS.V107.synFx(synNow()),
          sec: (function () {
            var id = (S.secretary && S.secretary.id) || '', ln = secLinesOf(id);
            return { id: id, main: DS.V107.sec(id) ? DS.V107.sec(id).main : null,
              sub: DS.V107.sec(id) ? DS.V107.sec(id).sub : null,
              active: !!secMainNow(), lines: ln,
              table: Object.keys(DS.V107.SEC).map(function (k) {
                var d = DS.V107.SEC[k];
                return { id: k, form: d.main.form, pos: d.main.pos, stat: d.main.stat, lvl: d.main.lvl, sub: d.sub.k, subV: d.sub.v };
              }) };
          })(),
          plaza: (function () {
            var PL = DS.V107.plaza;
            return { mode: PL.mode(S), daily: PL.daily(S), url: v.plaza.url, clubId: v.plaza.clubId,
              list: (v.plaza.list || []).length, rank: v.plaza.rank || null, tiers: PL.TIERS.map(function (x) { return x.k; }) };
          })()
        };
      },
      v107Eff: function (id) { var t = opponentTeam(id); return { id: id, strength: t.strength, eff: effPowOf(t) }; },
      v107SetSeason: function (n) { S.season = Math.max(1, Math.round(n || 1)); save(); return S.season; },
      v107Mp: function (n) { var got = addMp(n, 'QA'); save(); return { got: got, mp: mpNow(), state: DS.V107.mpState(S) }; },
      /* ── v114 장기 밸런스 검수 훅 ── */
      v114Wage: function (ovrs) {
        var out = [], i, c = DS.WAGE_CFG, list = ovrs || [55, 63, 65, 68, 70, 72, 75, 78, 80, 82, 85, 88];
        for (i = 0; i < list.length; i++) {
          var o = list[i], raw = Math.pow(o / 55, c.exp) * c.base * c.fee * c.pre;
          if (o >= DS.WAGE_ELITE_OVR) { raw *= DS.WAGE_ELITE_MULT; }
          else if (o >= DS.WAGE_TOP_OVR) { raw *= DS.WAGE_TOP_MULT; }
          out.push({ ovr: o, wage: Math.max(c.min, Math.round(raw / 10) * 10) });
        }
        return { cfg: DS.WAGE_CFG, top: [DS.WAGE_TOP_OVR, DS.WAGE_TOP_MULT], elite: [DS.WAGE_ELITE_OVR, DS.WAGE_ELITE_MULT], list: out };
      },
      v114WageTag: function () { return { bill: wageBill(), income: leagueRoundIncomeEst(S.division), ratio: Math.round(wageRatioNow() * 1000) / 1000, warn: WAGE_WARN, tag: wageBadgeTag() }; },
      v114Income: function () { return { tv: DIV_TV, k: INCOME_K, mday: 1400, winBase: 580 }; },
      v114Ai: function () { return { cap: DS.V107.AI_CAP, step: DS.V107.AI_STEP, base: DS.V107.AI_BASE, bonus: DS.V107.aiBonus(S), hist: (v107().ai.hist || []).slice(-4) }; },
      v114Retire: function () {
        return { askAge: RETIRE_ASK_AGE, forceAge: RETIRE_FORCE_AGE, ask: retireAskOf().map(function (p) { return { id: p.id, name: p.name, age: p.age }; }),
          log: (S.retireLog || []).slice(0, 8), old: S.squad.filter(function (p) { return (p.age || 0) >= 36; }).length,
          youthPromoMax: YOUTH_PROMO_MAX, promoUsed: youthPromoUsed() };
      },
      v114RetireOpen: function () { retireAskSheet(); return retireAskOf().length; },
      v114Open: function (what) {
        if (what === 'skills') { skillTreeHTML(); }
        else if (what === 'club') { setTab('club'); }
        else if (what === 'retire') { retireAskSheet(); }
        return true;
      },
      v114RetireTick: function () { var r = retireAutoTick(); save(); renderAll(); return r; },
      v114ResearchPlan: function () { return { plan: researchBatchPlan(), items: { shard: ensureV42().items.shard, book: ensureV42().items.book } }; },
      v114ResearchBatch: function () { return { done: doResearchBatch() }; },
      v114MpEx: function () { return { ex: MP_EX.map(function (x) { return { k: x.k, cost: x.cost, money: x.money || 0 }; }), mp: mpNow(), skills: skillOwnedCount(), html: mpSurplusHTML().length }; },
      v114Prestige: function () { return { total: DS.V107.PRESTIGE.reduce(function (a, x) { return a + x.cost; }, 0), costs: DS.V107.PRESTIGE.map(function (x) { return x.cost; }) }; },
      v107Buy: function (k) { buySkill(k); return { owned: skillOwned(k), mp: mpNow(), skills: Object.keys(S.v42.skills) }; },
      v107Traits: function (list) {
        /* 선발 11명의 성향을 지정 목록으로 채운다(시너지 검증용) — ['fight','tech',...] */
        var i, arr = list || [];
        for (i = 0; i < S.lineup.length && i < 11; i++) {
          var p = byId(S.lineup[i]);
          if (p) { p.lock = arr.length ? arr[i % arr.length] : null; }
        }
        save();
        return starters().map(function (p) { return p.lock || ''; });
      },
      v107Tactic: function (t) { S.tactics = t || 'balanced'; save(); return S.tactics; },
      v107Sec: function (id) {
        var x = secState();
        if (DS.secretaryOf(id) && secUnlocked(id)) { x.id = id; }
        else if (DS.secretaryOf(id)) { x.unlocked = (x.unlocked || []).concat([id]); x.id = id; }
        save(); return x.id;
      },
      v107Skin: function (k, kind) { return v107Action(kind === 'emb' ? 'v107emb' : 'v107fire', { getAttribute: function () { return k; } }); },
      v107Prestige: function () { return v107Action('v107prestige', null); },
      v107Camp: function () { return v107Action('v107camp', null); },
      v107WcAccept: function () { return v107Action('v107wcaccept', null); },
      v107WcSim: function (gf, ga) { return v107WcFinish(gf, ga, null); },
      v107WcForce: function (season) { var v = v107(); v.wc.state = null; v.wc.offeredSeason = 0; S.season = season; return DS.V107.wcDue(season); },
      v107AiNext: function () { var b = DS.V107.aiNext(S, teamPower(), 1, S.division); save(); return { bonus: b, hist: v107().ai.hist.slice(-2) }; },
      v107PlazaReg: function () {
        var ex = myPvpCode();
        return DS.V107.plaza.register(S, { name: S.club.name, power: teamPower(), formation: S.formation, style: mgr().tacticStyle, code: ex.ok ? ex.code : '', kit: S.club.kit, emblem: S.club.emblem })
          .then(function (r) { save(); return { ok: r.ok, mode: r.mode, id: S.v107.plaza.clubId }; });
      },
      v107PlazaList: function () {
        return DS.V107.plaza.list(S, 8).then(function (r) { save(); return { ok: r.ok, mode: r.mode, n: (r.clubs || []).length, first: (r.clubs && r.clubs[0]) ? r.clubs[0].name : '' }; });
      },
      v107PlazaReport: function (oppId, gf, ga) {
        var PL = DS.V107.plaza, daily = PL.daily(S);
        if (daily.left <= 0) { return Promise.resolve({ ok: false, error: 'DAILY_LIMIT' }); }
        PL.useDaily(S);
        return PL.report(S, { oppId: oppId, gf: gf, ga: ga, oppName: 'QA' }).then(function (r) { save(); return r; });
      },
      v107PlazaClaim: function () { return DS.V107.plaza.claimDefense(S).then(function (r) { save(); return r; }); },
      v107PlazaUrl: function (u) { S.v107.plaza.url = u || ''; save(); return DS.V107.plaza.mode(S); },

      /* v100b — 리그 전체 얼굴 중복 감시. build=true 면 39개 구단 스쿼드를 실제로 만들어 대조한다. */
      facePic: function () {
        return { picCount: DS.PIC_COUNT, gk: DS.GK_PORTRAITS.length, field: DS.FIELD_PORTRAITS.length,
          season: faceBookRoot().season, bookClubs: Object.keys(faceBookRoot().teams).length };
      },
      faceBook: function () { return JSON.parse(JSON.stringify(faceBookRoot())); },
      faceDupes: function (build) {
        var rows = [], seen = {}, dups = [], badPos = [], i, j, p, sq;
        function add(group, arr) {
          if (!arr) { return; }
          for (i = 0; i < arr.length; i++) {
            p = arr[i];
            if (!p || typeof p.pic !== 'number' || !p.pic) { continue; }
            rows.push({ g: group, id: p.id, name: p.name, pos: p.pos, pic: p.pic });
          }
        }
        add('squad', S.squad);
        if (S.youth) { add('youth', S.youth.intake); }
        add('market', marketPlayersOf());
        add('scout', S.scoutCandidates);
        if (build) {
          var clubs = DS.TEAMS || [];
          for (j = 0; j < clubs.length; j++) {
            sq = buildAwaySquad(clubs[j], '4-4-2');
            add('club:' + clubs[j].id, sq);
          }
        }
        for (i = 0; i < rows.length; i++) {
          if (seen[rows[i].pic]) { dups.push([seen[rows[i].pic], rows[i]]); }
          else { seen[rows[i].pic] = rows[i]; }
          if (!DS.picAllowed(rows[i].pos, rows[i].pic)) { badPos.push(rows[i]); }
        }
        return { rows: rows.length, dupes: dups.length, dupList: dups.slice(0, 12), badPos: badPos.length,
          badPosList: badPos.slice(0, 12), groups: rows.reduce(function (a, r) { a[r.g] = (a[r.g] || 0) + 1; return a; }, {}) };
      },
      /* v99 ⑤ — 유소년 인테이크 등급 분포(n회). forceBonus를 주면 그 보너스를 강제로 얹는다 */
      youthIntake: function (n, forceBonus) {
        n = Math.max(1, Math.min(2000, n || 100));
        var i, p, raw = {}, bon = {}, legacy = {}, potM = { raw: 0, bon: 0 }, legRaw = 0, legBon = 0, legOld = 0;
        var fb = (typeof forceBonus === 'number') ? forceBonus : youthPotBonus();
        for (i = 0; i < n; i++) {
          p = DS.makeYouthProspect({});
          raw[p.rarity] = (raw[p.rarity] || 0) + 1;
          potM.raw += p.pot;
          if (p.rarity === 'legend') { legRaw += 1; }
          /* v99 ⑤ 비교용 — 수정 전 규칙(보너스를 94까지 그대로 더하고 등급을 다시 계산) */
          var oldPot = clamp(p.pot + fb, 20, 94), oldRar = DS.youthRarityForPot(oldPot);
          legacy[oldRar] = (legacy[oldRar] || 0) + 1;
          if (oldRar === 'legend') { legOld += 1; }
          var q = applyYouthBonus(p, (typeof forceBonus === 'number') ? forceBonus : undefined);
          bon[q.rarity] = (bon[q.rarity] || 0) + 1;
          potM.bon += q.pot;
          if (q.rarity === 'legend') { legBon += 1; }
        }
        return { n: n, bonusNow: youthPotBonus(), forceBonus: (typeof forceBonus === 'number') ? forceBonus : null,
          appliedBonus: fb, raw: raw, withBonus: bon, legacy: legacy,
          legendRaw: legRaw, legendBonus: legBon, legendLegacy: legOld,
          potAvgRaw: Math.round(potM.raw / n * 10) / 10, potAvgBonus: Math.round(potM.bon / n * 10) / 10 };
      },
      youthBonusNow: function () { return youthPotBonus(); },
      addPlayer: function (opt) {
        var p = DS.makePlayer(Object.assign({ pos: 'CM', s: 5, t: 5, p: 5, pot: 90, rarity: 'eun',
          trait: 'diligent', lock: 'fight', age: 34, tenure: 3, number: 30 + S.squad.length, name: 'QA노장' }, opt || {}));
        S.squad.push(p); save(); return p.id;
      },
      resetDaily: function () { return DS.IAP && DS.IAP.rewardState ? DS.IAP.rewardState() : null; }
    },
    /* ═════════ v108 QA — 다국어·국가 프리셋 ═════════ */
    v108: {
      countries: function () {
        return (DS.Country ? DS.Country.LIST : []).map(function (c) {
          return { code: c.code, flag: c.flag, name: c.name, lang: c.lang };
        });
      },
      country: function () { return DS.Country ? DS.Country.code : 'KR'; },
      teams: function (code) {
        var arr = (DS.Country && code) ? DS.Country.teams(code) : DS.TEAMS;
        return arr.slice(0, 6).map(function (t) { return { id: t.id, name: t.name, short: t.short, div: t.division, strength: t.strength }; });
      },
      open: function () { return fdCountryOpen(); },
      pick: function (code) { return fdCountryPick(code); },
      suggest: function (code) { return DS.Country ? DS.Country.suggest(code) : []; },
      lang: function (k) {
        if (k && DS.I18N) { DS.I18N.setLang(k); renderHeader(); renderAll(); }
        return DS.I18N ? DS.I18N.lang : 'ko';
      },
      koNodes: function () { return (DS.I18N && DS.I18N.scanHangul) ? DS.I18N.scanHangul() : []; },
      squadNames: function () { return S.squad.slice(0, 6).map(function (p) { return p.name; }); },
      away: function () {
        var t = null, i;
        for (i = 0; i < DS.TEAMS.length; i++) { if (DS.TEAMS[i].division === S.division) { t = DS.TEAMS[i]; break; } }
        if (!t) { return null; }
        var sq = buildAwaySquad(t, '4-4-2');
        return { team: t.name, names: sq.slice(0, 5).map(function (p) { return p.name; }) };
      }
    },
    setTab: setTab,
    closeModal: function () { closeModal(); },
    toast: toast,
    playerModal: playerModal,
    showReport: showReport,
    managerRoom: managerRoom,
    act: function (a, el) { onAction(a, el); },
    currentTab: function () { return currentTab; },
    renderAll: renderAll,
    /* QA·디버깅용 — 저장소 밖 하네스가 결과를 검증할 때만 쓴다 */
    finishMatch: finishMatch,
    awardMatchExp: awardMatchExp,
    roundInfo: roundInfo,
    ensureMarket: ensureMarket,
    /* v87 — 이적시장 개장/마감 QA 훅 */
    market: function () {
      ensureMarket();
      var t = S.transfer || {}, w = mktWindow(), n = w ? null : mktNextInfo();
      return {
        open: !!w, window: w ? w.key : '', name: w ? w.name : '', from: w ? w.from : 0, to: w ? w.to : 0,
        cur: mktCurRound(), key: mktWindowKey(), stored: t.window || '',
        listings: (t.listings || []).length, myListings: (t.myListings || []).length,
        ids: (t.listings || []).map(function (x) { return x.id; }),
        next: n ? { name: n.w.name, round: n.round, d: w ? 0 : (S.seasonOver ? 0 : n.w.from - mktCurRound()), nextSeason: !!n.nextSeason } : null,
        nextLabel: mktNextLabel(), short: mktShortLabel()
      };
    },
    marketTick: marketRoundTick,
    ensureYouth: ensureYouth,
    /* v51 — 1군 포지션 변경(v59 등급별 차등) QA 훅 */
    posChange: function (id, pos) { doPosChange(byId(id), pos); },
    posChangeCost: function (p) { return posChangeCost(typeof p === 'string' ? byId(p) : p); },
    posChangeCosts: function () { return DS.POS_CHANGE_COSTS; },
    posLog: function (id) { var p = byId(id); return p && p.posLog ? p.posLog.slice() : []; },
    /* v39 — 유소년 승격/매각 흐름 검증용 */
    youthPromote: doYouthPromote,
    /* v78 — 폼 드라마 · 서사 편지 · 명예의 전당 올스타 11 (검증 하네스 전용) */
    v100: {
      /* v100 ⑤ — 대표팀 차출 순환 검증: natAce() · 명단 마킹/초기화 · storyAce 와의 차이 */
      natAce: function () { var p = natAce(); return p ? { id: p.id, name: p.name, pos: p.pos, ovr: DS.ratingOf(p) } : null; },
      natList: function () { return natState().ids.slice(); },
      natMark: function (id) { var p = byId(id); if (p) { natMark(p); } return natState().ids.slice(); },
      natReset: function () { natState().ids = []; return true; },
      /* v100 ⑦ — 빅클럽 오퍼 이적료(시장가 배율 1.05~1.15) */
      offerFee: function (id) {
        var p = (typeof id === 'number') ? S.squad[id] : (id ? byId(id) : (S.squad[0] || null));
        if (!p) { return null; }
        var fee = offerFeeOf(p), mv = DS.marketValue(p);
        return { fee: fee, mv: mv, k: mv ? Math.round(fee / mv * 1000) / 1000 : 0, n: S.squad.length };
      },
      /* v100 — 빅매치 BGM 판정(결승·최종전·더비·올스타전) */
      big: function (kind, cupRound) {
        var prep = { cupRound: cupRound, contRound: cupRound, cwcRound: cupRound };
        var out = {}, i, ks = ['league', 'cup', 'cont', 'cwc', 'hof', 'farewell', 'challenge'];
        for (i = 0; i < ks.length; i++) { out[ks[i]] = bigMatchInfo(ks[i], prep); }
        /* 리그 최종전 — 마지막 라운드 기준으로만 판정되므로 잠깐 돌려 본다 */
        var keep = S.round, total = (S.fixtures ? S.fixtures.length : 38);
        S.round = total - 1;
        out.leagueLast = bigMatchInfo('league', {});
        S.round = keep;
        return out;
      }
    },
    v102: {
      /* 창단식 3단계 상태 — 클럽명·감독 택1·드래프트 진행 */
      state: function () {
        var x = secState();
        return { step: fdFlowStep(), found: !!x.found, mgrPick: !!x.mgrPick, draft: !!x.draft,
          mgr: S.manager, mgrName: mgr().name, formation: S.formation,
          condition: S.condition, restRound: S.restRound, round: S.round, rest: restAvailable(),
          squad: S.squad.length, bench: S.bench.length, lineup: S.lineup.length, tut: x.tut.done,
          mgrAd: x.mgrAd | 0, draftAd: x.draftAd | 0, mgrAdLeft: fdAdLeft('mgr'), draftAdLeft: fdAdLeft('draft'),
          mgrSeen: (x.mgrSeen || []).length, reroll: fdDraftReroll, flips: fdDraftFlipCount() };
      },
      mgrAdReroll: function () { return fdMgrAdReroll(); },
      draftAdReroll: function () { return fdDraftAdReroll(); },
      mgrPool: function () { return fdMgrPool().slice(); },
      pickMgr: function (id) { fdMgrPick(id || fdMgrPool()[0]); return { mgr: S.manager, formation: S.formation, lineup: S.lineup.slice() }; },
      roll: function () { fdDraftRoll(); return fdDraftCards.map(function (c) { return { pos: c.pos, name: c.p.name, age: c.p.age, rarity: c.p.rarity, ovr: DS.ratingOf(c.p) }; }); },
      draftCards: function () {
        if (!fdDraftCards) { fdDraftRoll(); }
        return fdDraftCards.map(function (c) { return { pos: c.pos, name: c.p.name, age: c.p.age, rarity: c.p.rarity, ovr: DS.ratingOf(c.p), pot: DS.potOf(c.p), id: c.p.id }; });
      },
      flip: function (i) { fdDraftFlip(i, document.querySelector('#m-sec .fdd-card[data-i="' + i + '"]')); return fdDraftFlipCount(); },
      reroll: function () { fdDraftRerollNow(); return fdDraftCards ? 1 : 0; },
      finishDraft: function () { var before = S.squad.length; fdDraftDone(); return { added: fdDraftAdded.length, before: before, after: S.squad.length, lineup: S.lineup.slice() }; },
      /* 포메이션 CF 슬롯 계측 — CF 슬롯이 있는 포메이션 목록 */
      cfForms: function () {
        var out = [], k, f, i, n, cf, st;
        for (k in DS.FORMATIONS) {
          if (!DS.FORMATIONS.hasOwnProperty(k)) { continue; }
          f = DS.FORMATIONS[k]; cf = 0; st = 0;
          for (i = 0; i < (f.slots || []).length; i++) {
            if (f.slots[i].pos === 'CF') { cf++; }
            if (f.slots[i].pos === 'ST') { st++; }
          }
          if (cf) { out.push({ key: k, fam: DS.familyOf(k), cf: cf, st: st, lineup: DS.formationLineup(k) }); }
        }
        return out;
      },
      slots: function (key) {
        var f = DS.FORMATIONS[key || S.formation] || DS.FORMATIONS['4-4-2'];
        return f.slots.map(function (s) { return { pos: s.pos, x: s.x, y: s.y, k: !!s.k }; });
      }
    },
    v104: {
      /* 세이브 정리(1회성 게이트) 계측 — 검수 하네스 전용 */
      verdict: function (o) { return wipeKeep(o) ? 'kept' : 'wiped'; },
      check: function (o) { return wipeCheck(o); },
      format: function () { return S && S.saveFormat; },
      wiped: function () { return global.__DS_WIPED ? 1 : 0; },
      noticeOpen: function () {
        var m = document.getElementById('modal');
        return !!(m && String(m.className).indexOf('on') >= 0 && m.querySelector('[data-act="wipok"]'));
      }
    },
    v102c: {
      /* 라커룸 이벤트 시트 계측 — 제보된 '방송 인터뷰' 등 아무 이벤트나 바로 열어 본다 */
      event: function (k) { var ev = ensureEvents(); ev.pending = k || 'media'; ev.lastRound = S.round; openLockerEvent(); return ev.pending; },
      events: function () {
        var out = [], i;
        for (i = 0; i < EVENT_POOL.length; i++) { out.push({ k: EVENT_POOL[i].k, name: EVENT_POOL[i].name }); }
        return out;
      },
      /* 오프닝 자동 표시 상태 — 창단 전에는 타이틀에서 뜨지 않는다 */
      opening: function () {
        return { seen: opSeen(), open: OP.open, i: OP.i, founded: opFounded(), allowed: opAutoAllowed() };
      }
    },
    v78: {
      state: function () { return ensureV78(); },
      ensureAll: function () { return ensureFormsAll(); },
      formOf: function (id) { var p = byId(id); return p ? DS.ensureForm(p) : null; },
      formK: function (id) { var p = byId(id); return p ? DS.formK(p) : 1; },
      setForm: function (id, v) {
        var p = byId(id); if (!p) { return null; }
        var f = DS.ensureForm(p); f.v = Math.max(0, Math.min(100, v));
        if (f.v >= 55 && f.rev > 0) { f.rev = 0; }
        f.st = DS.formStateKey(f); save(); return f;
      },
      setRevive: function (id, n) {
        var p = byId(id); if (!p) { return null; }
        var f = DS.ensureForm(p); f.rev = (typeof n === 'number' ? n : 2); f.st = DS.formStateKey(f); save(); return f;
      },
      states: function () {
        return DS.FORM_STATES.map(function (s) { return { k: s.k, name: s.name, icon: s.icon, d: s.d }; });
      },
      drama: function () { return ensureV78().drama.slice(); },
      formAfter: formAfterMatch,
      maybeStory: function () { return v78MaybeStory(); },
      formCard: function () { return formDramaHTML(); },
      storyPending: function () { return ensureV78().story.pending; },
      storyLog: function () { return ensureV78().story.log.slice(); },
      storyCard: function () { return storyCardHTML(); },
      forceStory: function (type, id) {
        var p = id ? byId(id) : storyAce();
        if (!p) { return null; }
        var st = ensureV78().story;
        if (type === 'offer') {
          var club = DS.storyClubByIdx(st.count + S.season);
          st.pending = { type: 'offer', pid: p.id, name: p.name, club: club.id, fee: offerFeeOf(p), at: Date.now() };
        } else {
          st.pending = { type: 'national', pid: p.id, name: p.name, at: Date.now() };
        }
        save(); renderAll();
        return st.pending;
      },
      openStory: function (type, id) { storyModal(type, id || null); return true; },
      resolveStory: function (choice, type, id, club) { return storyResolve(choice, type, id, club); },
      clubs: function () { return DS.STORY_CLUBS.slice(); },
      natTeam: function () { return DS.NAT_TEAM; },
      hofPlan: function () {
        var plan = hofAsPlan(), i, rows = [];
        for (i = 0; i < plan.picks.length; i++) {
          rows.push({ slot: plan.picks[i].slot, name: plan.picks[i].player.name, src: plan.picks[i].src || null, ovr: DS.ratingOf(plan.picks[i].player) });
        }
        return { mine: plan.mine, legend: plan.legendUse, strength: plan.strength, formation: plan.formation, rows: rows };
      },
      hofTeam: hofAsTeam,
      hofStart: function () { startMatch('hof', {}); return true; },
      hofRecord: function () { return ensureV78().hof; },
      hofFinish: function (gf, ga, win, draw) { return v78HofFinish(gf, ga, win, draw); },
      hofModal: function () { setSheet('명예의 전당', hofAllHTML(), 'hof-sheet'); return true; }
    },
    youthList: function () { return (S.youth && S.youth.intake) ? S.youth.intake.slice() : []; },
    /* v80 — 베테랑(플레잉 코치·노련미) · S4 · 은퇴 전직 (검증 하네스 전용) */
    v80: {
      state: function () { return ensureV80(); },
      coach: function () {
        var pc = playingCoach(), i, out = { n: pc.n, formGuard: pc.formGuard, expBonus: pc.expBonus, morale: pc.morale, names: [] };
        for (i = 0; i < pc.vets.length; i++) { out.names.push({ id: pc.vets[i].id, name: pc.vets[i].name, age: pc.vets[i].age, pos: pc.vets[i].pos }); }
        return out;
      },
      setAge: function (id, age) { var p = byId(id); if (!p) { return null; } p.age = age; save(); renderAll(); return p.age; },
      nous: function (id) { var p = byId(id); return p ? DS.veteranNousBonus(p) : null; },
      vet: function (id) { var p = byId(id); return p ? (p.vet || null) : null; },
      aging: function (id) { var p = byId(id); return p ? DS.veteranSeasonAging(p) : null; },
      expMult: function (id) {
        var p = byId(id); if (!p) { return 1; }
        return DS.veteranExpMult(p, playingCoach());
      },
      formAfter: function (res, kind) { return formAfterMatch(res, kind); },
      formOf: function (id) { var p = byId(id); return p ? DS.ensureForm(p) : null; },
      setForm: function (id, v) { var p = byId(id); if (!p) { return null; } var f = DS.ensureForm(p); f.v = v; f.st = DS.formStateKey(f); save(); return f; },
      s4: function () { var l = smatchList(), i; for (i = 0; i < l.length; i++) { if (l[i].s4) { return { key: l[i].key, name: l[i].name, strength: l[i].team.strength, formation: l[i].team.formation, reward: l[i].reward, stars: l[i].starsN }; } } return null; },
      counter: function () { return counterFormationOf(S.formation); },
      retireModal: function (id, role) { retireModal(byId(id), role); return true; },
      retire: function (id, role) { doRetire(id, role); return true; },
      staff: function () { return ensureV80().staff.slice(); },
      roles: function () { var out = [], k; for (k in STAFF_ROLES) { if (STAFF_ROLES.hasOwnProperty(k)) { out.push({ k: k, name: STAFF_ROLES[k].name, fx: STAFF_ROLES[k].fx, full: staffRoleFull(k) }); } } return out; },
      effects: function () { return { scoutDiscount: scoutDiscount(), academyPot: academyPotBonus(), academyGrowth: academyGrowthMult(), youthPot: youthPotBonus(), c: scoutCost(CAND_COST), mkt: marketFee(3000) }; },
      card: function () { return veteranCoachHTML(); },
      staffCard: function () { return staffListHTML(); },
      farewell: function () { return ensureV80().farewell; },
      farewellStart: function (id) { startMatch('farewell', { retireId: id }); return true; }
    },
    /* v23 — 2군 리그 · 나이 곡선 검증용 */
    ensureReserve: ensureReserve,
    reserveList: reserveList,
    playReserveRound: playReserveRound,
    ageSeason: ageSeason,
    youthReserve: doYouthReserve,
    /* v46 — 유망주 자동 2군 등록 · U-18 순위 보상 (QA 훅) */
    isReserve: isReserve,    autoReserve: autoReserveProspects,
    reserveIds: function () { return ensureReserve().ids.slice(); },
    reservePlayedCount: function () { return ensureReserve().played; },
    academyResult: function () { return academySeasonResult(); },
    academyRewards: function () { return academyRewardTable(); },
    applyAcademyReward: function (aca) { var out = applyAcademySeasonReward(aca); save(); return out; },
    /* v44 — 숙적 · U-18 리그 · 개인상 레이스 · 정원 초과 동선 · 승격식 (QA 훅) */
    v44: function () { return ensureV44(); },
    v44Season: function () { ensureV44Season(); return ensureV44(); },
    rival: function () { return rivalNow(); },
    rivalHist: function () { return ensureV44().rivalHist; },
    race: function () { return seasonRace(); },
    reserveLeague: function () { return reserveLeague(); },
    reserveTop: function (n) { return reserveTopScorers(n); },
    reserveMVP: function () { return reserveMVPCand(); },
    youthCeremony: function () { return youthCeremonyReady(); },
    openYouthCeremony: openYouthCeremony,
    squadFullSheet: openSquadFullSheet,
    projStam: projStam,
    academyPanel: function () { return academyPanelHTML(); },
    /* v47 — 초보 감독 도감 · 홈 4단계 · 1줄 힌트 · 경기 중 전술 팁 (QA 훅) */
    guideBook: function (tab) { guideBookModal(tab); return true; },
    guideTips: function () { return guideTipsOn(); },
    setGuideTips: function (on) { var g = guideState(); g.tips = !!on; save(); return g.tips; },
    guideSteps: function () {
      return GUIDE_STEPS.map(function (s) { return { k: s.k, n: s.n, t: s.t, d: s.d, done: guideDone(s.k) }; });
    },
    tutSteps: function () {
      return TUT_STEPS.map(function (s) { return { k: s.k, title: s.title, body: s.body, sel: s.sel }; });
    },
    hintHidden: function (k) { return hintHidden(k); },
    /* v28 — 하프타임 교체 추천서 렌더 검증용(합성 스냅샷으로 체력·경고·빈 상태 분기 확인) */
    advicePreview: function (st) {
      if (!st) { return false; }
      advDone = [];
      renderAdvice(st);
      return true;
    },
    /* v44 — 하프타임 교체창 높이 검증용 */
    openSubs: function (halftime) { openSubs(!!halftime); return true; },
    /* v113 — 하프타임 화면 QA 훅 */
    openAdvice: function (fresh) { return openAdvice(fresh !== false); },
    openTalkSheet: function () { v113Talk = { shown: 0, key: null }; return v113TalkOpen(); },
    /* v24 — 비동기 PvP 검증용 */
    pvpExport: function () { return myPvpCode(); },
    pvpImport: function (code) { return DS.Pvp.importSquadCode(code); },
    pvpPresets: function () {
      return DS.Pvp.presets().map(function (x) {
        return { key: x.key, tag: x.tag, club: x.snap.club, power: x.snap.power, code: x.code };
      });
    },
    pvpStart: function (code) {
      var r = DS.Pvp.importSquadCode(code);
      if (!r.ok) { return r; }
      startPvp(r.snap);
      return { ok: true, power: r.snap.power, club: r.snap.club };
    },
    pvpStartPreset: function (key) {
      var list = DS.Pvp.presets(), i;
      for (i = 0; i < list.length; i++) { if (list[i].key === key) { startPvp(list[i].snap); return { ok: true }; } }
      return { ok: false, error: '프리셋을 찾지 못했습니다.' };
    },
    pvpState: function () { return ensurePvp(); },
    pvpIncoming: pvpIncoming,
    load: load,
    defaultState: defaultState,
    saveKey: SAVE_KEY,
    sellPlayer: removeFromSquad,
    fixturesValid: fixturesValid,
    /* v22 — 1·2부 리그 검증용 */
    newSeason: newSeason,
    ensureSeasonReview: ensureSeasonReview,
    openSeasonReview: openSeasonReview,
    makeTable: makeTable,
    makeFixtures: makeFixtures,
    teamPower: teamPower,
    /* v88 — 전력 '자' 통일 검증용: AI 실전 전력 계수 · 표기 전력 · 체력 상수 */
    aiEffBonus: function () { return AI_EFF_BONUS; },
    effPowOf: effPowOf,
    lgGrowBoost: lgGrowBoost,
    condCfg: function () { return { gate: COND_GATE, rest: REST_GAIN, drink: DRINK_PRICE, warn: COND_WARN }; },
    youthCost: youthCost,
    restTeam: restTeam,
    openCondModal: function (kind) { openConditionModal(kind || 'league', {}); return true; },
    restGainNow: restGainNow,
    seasonPrize: seasonPrize,
    /* v39c — 경기 cfg를 실행 없이 돌려주는 QA 훅(검증 하네스 전용).
       startMatch와 '같은' 경로(buildAwaySquad → buildMatchCfg)를 지나므로
       화면 표시 전력·상대 strength·실제 powerGap을 한 번에 대조할 수 있다. */
    qaCfg: function (kind, opt) {
      opt = opt || {};
      var prep = opt.prep || prepareOpp(kind || 'league', opt);
      if (!prep) { return null; }
      /* v109 — 국가대표팀 월드컵은 소집 명단으로 cfg 를 만든다(실제 startMatch 와 같은 경로) */
      var lu = matchLineup();
      if ((kind || 'league') === 'worldcup' && DS.V109 && v107() && v107().wc.state && v107().wc.state.selDone) {
        var nl9 = DS.V109.natLineup(v107().wc.state);
        if (nl9.length >= 8) { lu = nl9; }
      }
      var cfg = buildMatchCfg(prep, kind || 'league', lu);
      var mine = [], i;
      for (i = 0; i < lu.length; i++) { mine.push(lu[i].player); }
      return {
        cfg: cfg, teamPower: teamPower(), awayPower: cfg.awayPower,
        oppStrength: prep.team.strength, oppName: prep.team.short, oppId: prep.id, awayFormation: prep.formation,
        homeRawAvg: Math.round(squadRawAvg(mine) * 10) / 10,
        awayRawAvg: Math.round(squadRawAvg(prep.squad) * 10) / 10,
        awayPowerEff: Math.round(squadPower(prep.squad, prep.formation) * 10) / 10,
        homePowerEff: Math.round(squadPower(mine, cfg.homeFormation) * 10) / 10,
        oppPowerDisp: effPowOf(prep.team)
      };
    },
    squadPower: squadPower,
    squadRawAvg: squadRawAvg,
    divTeams: divTeams,
    teamDiv: teamDiv,
    /* 리그 한 라운드를 경기 화면 없이 즉시 결산 (QA 시즌 시뮬레이션용) */
    simRound: function () {
      if (S.seasonOver) { return null; }
      var o = currentOpponent();
      if (!o) { return null; }
      var sa = strengthOf(o.id);
      var g1 = simGoals(teamPower(), sa), g2 = simGoals(sa, teamPower());
      playMatchRows(g1, g2, o.id);
      S.round++;
      marketRoundTick();
      /* QA 시즌 시뮬레이션에서도 2군 라운드를 함께 진행한다 */
      playReserveRound();
      /* v42 — 시뮬 결산도 리그 경기와 같은 포메이션 숙련도를 쌓는다 */
      formXpAdd(S.formation, Math.round((10 + (g1 > g2 ? 10 : 0)) * 10) / 10);
      if (S.round >= S.fixtures.length) { S.seasonOver = true; ensureSeasonReview(); }
      save();
      return { me: g1, opp: g2, round: S.round };
    },
    /* v41 — FA컵·시상식·보드진 목표·라커룸 이벤트·S매치 검증용 */
    seasonExtras: ensureSeasonExtras,
    cup: function () { return S.cup; },
    cupNext: cupNext,
    /* v79 — FA컵 일정 통합 · 관리자 모드 · 대표팀 활약 (QA 훅) */
    cupOpenNow: cupOpenNow,
    nextMatchKind: nextMatchKind,
    scheduleRows: function (n) {
      return scheduleRows(n).map(function (r) {
        return { kind: r.kind, when: r.when, title: r.title, sub: r.sub, st: r.st, cls: r.cls };
      });
    },
    scheduleHTML: function () { return scheduleHTML(); },
    admin: {
      on: function () { return adminOn(); },
      tap: function (n) { var i, v = adminOn(); for (i = 0; i < (n || 1); i++) { v = adminTap(); } return v; },
      set: function (on) {
        var a = ensureAdmin(); a.on = !!on; a.taps = 0; a.at = 0; save();
        applyAdminClass(); renderHeader();
        if (currentTab === 'home') { renderHome(); }
        if (!a.on && DS.IAP && DS.IAP.close) { DS.IAP.close(); }
        return a.on;
      },
      skip: function () { return adminSkipNext(); }
    },
    /* v94 — 테스트 상점(IAP) 훅. 상품·권한은 js/iap.js, 효과는 game.js(스페셜 비서·지원금·슬롯·편의) */
    iap: {
      shopOn: iapShopOn,
      owns: iapOwns,
      open: function (tab, id) { return DS.IAP ? DS.IAP.open(tab, id) : false; },
      apply: function (id) { return iapApply(id); },
      pickSecretary: iapPickSecretary,
      slots: function () { var o = [], i; for (i = 1; i <= 5; i++) { o.push(iapSlotMeta(i)); } return o; },
      slotMeta: iapSlotMeta,
      slotSave: iapSlotSave,
      slotLoad: iapSlotLoad,
      quick: quickSimEligible,
      quickKind: function () { return LIVE_KIND; },
      presetSlots: function () { return (DS.IAP && DS.IAP.presetSlots) ? DS.IAP.presetSlots() : 1; },
      presetGet: ctacSlotGet,
      presetSet: ctacSlotSet,
      owner: function () { return iapOwns('owner_pack'); },
      adState: function () { return DS.IAP ? DS.IAP.adState() : null; }
    },
    nat: {
      group: function (id) { var p = byId(id); return p ? natGroupOf(p.pos) : null; },
      gainKeys: function (pos) { return (NAT_SUBS[natGroupOf(pos)] || []).map(function (x) { return x[0]; }); },
      callup: function (id) { var p = byId(id); if (!p) { return null; } var r = natCallup(p); save(); return r; },
      report: function (id) { var p = byId(id); return p ? (p.natRep || null) : null; },
      sheet: function (id) { var p = byId(id); if (!p || !p.natRep) { return false; } natReportSheet(p, p.natRep); return true; },
      subB: function (id) { var p = byId(id); return p ? (p.subB || {}) : null; },
      subs: function (id) { var p = byId(id); return p ? DS.subStats(p) : null; },
      accept: function (type, id) { return storyResolve('yes', type || 'national', id || null); }
    },
    cupInit: cupInit,
    cupApply: cupApply,
    cupSim: function () {
      var nx = cupNext();
      if (!nx) { return null; }
      if (!nx.open) { return { open: false, round: nx.round, gate: nx.gate }; }
      var sa = strengthOf(nx.opp);
      var g1 = simGoals(teamPower(), sa), g2 = simGoals(sa, teamPower());
      var out = cupApply(g1, g2);
      save();
      return { open: true, gf: g1, ga: g2, out: out };
    },
    board: function () {
      return (S.boardGoals || []).map(function (g) {
        return { label: g.label, value: boardValue(g), target: g.target, pct: Math.round(boardPct(g) * 100), done: boardDone(g) };
      });
    },
    boardPool: boardPool,
    eventPool: function () { return EVENT_POOL.map(function (e) { return { k: e.k, name: e.name, opts: e.opts.length }; }); },
    forceEvent: function (k) { var ev = ensureEvents(); ev.pending = k || EVENT_POOL[0].k; save(); return ev.pending; },
    pickEvent: pickEventOption,
    smatch: function () { return ensureSMatch(); },
    smatchRecord: smatchRecord,
    smThemes: function () {
      var wk = smWeeklyTheme();
      return SM_THEMES.map(function (t) { return { id: t.id, name: t.name, strength: t.strength, weekly: t.id === wk.id }; });
    },
    hof: function () { return ensureHof().slice(); },
    stats: function () { return ensureStats(); },
    /* v42 — RPG 장기 성장 · 클럽하우스 검증용 */
    v42: function () { return ensureV42(); },
    rep: function () { return { pts: repNow(), tier: repTier(), next: DS.repNext(repNow()) }; },
    repAdd: repAdd,
    mp: mpNow,
    skillFx: skillFx,
    buySkill: buySkill,
    skillsOwned: function () { return Object.keys((S.v42 && S.v42.skills) || {}); },
    formLv: function (f) { return { lv: formLvOf(f || S.formation), xp: formXpOf(f || S.formation) }; },
    cont: function () { return S.v42.cont; },
    contNext: contNext,
    contInit: contInit,
    contApply: contApply,
    contSim: function () {
      var nx = contNext();
      if (!nx) { return null; }
      if (!nx.open) { return { open: false, round: nx.round, gate: nx.gate }; }
      var sa = contStrength(nx.opp);
      var g1 = simGoals(teamPower(), sa), g2 = simGoals(sa, teamPower());
      var out = contApply(g1, g2);
      save();
      return { open: true, gf: g1, ga: g2, out: out };
    },
    tower: function () { return S.v42.tower; },
    towerStart: function (n) { startMatch('tower', { floor: n }); },
    towerClear: towerClear,
    awakenInfo: awakenInfo,
    awaken: doAwaken,
    passLv: function (id, k) { var pp = byId(id) || youthById(id); return pp ? passLvOf(pp, k) : 0; },
    equipPass: function (id, slot, k) {
      var pp = byId(id) || youthById(id);
      if (!pp) { return false; }
      ensureV42Player(pp);
      if (!learnedPass(k)) { return false; }
      pp.pass[slot] = { k: k, lv: 1 };
      save();
      return true;
    },
    coaches: function () { return { list: coachesNow().slice(), slots: coachSlotsNow() }; },
    retire: doRetire,
    retireList: function () { return retireCandidates().map(function (x) { return { id: x.id, name: x.name, age: x.age }; }); },
    research: function () { return { done: Object.keys(S.v42.research), items: S.v42.items, list: DS.RESEARCH.map(function (r) { return { k: r.k, name: r.name, cost: r.cost }; }) }; },
    doResearch: doResearch,
    deal: function () { return S.v42.deal; },
    pickDeal: pickDeal,
    mentor: function () { return S.v42.mentor; },
    setMentor: setMentor,
    mentorTick: mentorTick,
    audition: function () { return S.v42.audition; },
    rollAudition: auditionRoll,
    pickAudition: pickAudition,
    facilityInfo: function () {
      var out = [], i, f;
      for (i = 0; i < DS.FACILITIES.length; i++) {
        f = DS.FACILITIES[i];
        out.push({ key: f.key, name: f.name, lv: facLv(f.key), max: DS.FAC_LV_MAX, base: true, removed: true });
      }
      return out;
    },
    viewClub: function (sub) { clubSub = sub || 'team'; S.v42.sub = clubSub; renderClub(); return clubSub; },
    v42Payload: v42MatchPayload,
    /* ═════════ v60 — 감독 3축 · 100시즌 장기 순환 (QA 훅) ═════════ */
    v60: function () {
      var L = ensureLong(), ax = DS.mgrAxes(mgr()), p = DS.pressStyleOf(ax.press), r = DS.attackRouteOf(ax.route);
      return {
        axes: { press: ax.press, route: ax.route, shape: ax.shape, roles: ax.roles.slice(), cards: ax.cards.slice() },
        axesName: p.name + ' · ' + r.name + ' · ' + DS.shapeOf(ax.shape).name,
        managerStatTotal: mgr().traits.reduce(function (a, t) { return a + t.v; }, 0),
        contract: { start: L.contract.start, end: L.contract.end, left: lgContractYearsLeft(), chapter: L.contract.chapter },
        stars: lgStars(), legacy: { numbers: (L.legacy.numbers || []).slice(), buff: L.legacy.buff },
        almanac: L.almanac.slice(), records: L.records,
        rule: lgRuleCurrent() ? { key: lgRuleCurrent().key, name: lgRuleCurrent().def.name, opts: L.rule.opts.slice(), played: L.rule.played, comply: L.rule.comply, grand: L.rule.grand } : null,
        cwc: { q: L.cwc.q, init: L.cwc.init, r: L.cwc.r, champion: L.cwc.champion, trophies: L.cwc.trophies, history: L.cwc.history.slice(0, 4), next: lgCwcNext() },
        eco: L.ai.lastEco, offers: L.offers
      };
    },
    /* QA 훅 — 3축을 강제로 바꿔 같은 대진을 비교한다(세이브에는 남기지 않는다) */
    v60Axes: function (obj) {
      var m = mgr();
      if (!obj) { return DS.mgrAxes(m); }
      if (obj.press && DS.PRESS_STYLES[obj.press]) { m.axes = null; m.axes = { press: obj.press, route: (obj.route || DS.mgrAxes(m).route), shape: (obj.shape || DS.mgrAxes(m).shape), roles: DS.mgrAxes(m).roles, cards: DS.mgrAxes(m).cards }; }
      return DS.mgrAxes(m);
    },
    v60Menu: function (id) { return DS.MGR_SHAPES[id] || null; },
    v60Season: function () {
      return {
        rule: S.long.rule, ruleAsk: S.long.ruleAsk, ruleLog: S.long.ruleLog.slice(-6),
        cwc: S.long.cwc, contract: S.long.contract, offers: S.long.offers,
        eco: S.long.ai.lastEco, ecoHist: S.long.ai.history.slice(-4)
      };
    },
    v60RulePick: lgRulePick,
    v60RuleOk: lgRuleLineupOk,
    v60RuleModal: function () { lgRuleModal(); return true; },
    v60OfferModal: function () { lgOfferModal(); return true; },
    v60Take: lgAcceptOffer,
    v60CwcStart: function () { startMatch('cwc'); return true; },
    v60CwcApply: lgCwcApply,
    v60CwcNext: lgCwcNext,
    v60RuleMatch: lgRuleMatch,
    v60RuleSettle: lgRuleSettle,
    v60SeasonClose: function () { return lgCloseSeason(DS.game.state().seasonReview); },
    v60CwcSim: function () {
      var nx = lgCwcNext();
      if (!nx) { return null; }
      if (!nx.open) { return { open: false, round: nx.round, gate: nx.gate }; }
      var sa = lgCwcStr(nx.opp);
      var g1 = simGoals(teamPower(), sa), g2 = simGoals(sa, teamPower());
      var out = lgCwcApply(g1, g2);
      save();
      return { open: true, gf: g1, ga: g2, out: out };
    },
    v60ForceCwc: function (on) {
      var L = ensureLong();
      L.cwc.q = !!on;
      if (!on) { L.cwc = defaultLong().cwc; }
      lgCwcInit();
      save();
      renderAll();
      return L.cwc.q;
    },
    v60Legacy: function () { return lgLegacyScan(); },
    v60Records: function () { lgRecordsUpdate(); return S.long.records; },
    /* v122 — 검수 하네스: 비서 전신이 서는 보고/이벤트 시트를 이름으로 연다 */
    v122sheet: function (name) {
      var L, d, w;
      if (name === 'season') {
        S.seasonOver = true; ensureSeasonReview(); openSeasonReview(); return true;
      }
      if (name === 'weekly') {
        var sum = { start: Date.now() - 604800000, end: Date.now(), tier: '',
          pts: 120, w: 3, d: 1, l: 1, claims: 2, claimGold: 900, claimBook: 0, tierGold: 1200, totalGold: 2100, weeksSkipped: 1 };
        setSheet('🏅 주간 정산', wkSettleHTML(sum), 'wk-sheet', 1); return true;
      }
      if (name === 'event') {
        var ev = ensureEvents(); ev.pending = EVENT_POOL[0].k; save(); openLockerEvent(); return true;
      }
      if (name === 'rule') {
        L = ensureLong(); d = DS.seasonRuleOf('u21');
        L.rule = { season: S.season, key: d.key, opts: [d.key, d.key], comply: 0, played: 0, grand: DS.isGrandSeason(S.season), done: false };
        lgRuleModal(); return true;
      }
      if (name === 'offer') {
        L = ensureLong();
        L.offers = { list: [
          { title: '재계약 오퍼 · 꼬마일레븐 FC', sub: '3년 재계약 · 연봉 12,000', tags: ['안정', '명성 유지'], money: 12000, kind: 'renew', key: 'qa_renew' },
          { title: '이적 오퍼 · 항구 유나이티드', sub: '새 챕터 · 1부 리그', tags: ['1부', '새 구단'], money: 24000, kind: 'move', key: 'qa_move' }
        ] };
        lgOfferModal(); return true;
      }
      if (name === 'wcev') {
        w = v107(); if (!w) { return false; }
        w.wc.state = { season: S.season, round: 0, alive: true, results: [], started: true };
        v109WcEventSheet(); return true;
      }
      return false;
    },
    v60RuleForce: function (key) {
      var L = ensureLong(), d = DS.seasonRuleOf(key || 'u21');
      if (!d) { return false; }
      L.rule = { season: S.season, key: d.key, opts: [d.key, d.key], comply: 0, played: 0, grand: DS.isGrandSeason(S.season), done: false };
      save();
      renderAll();
      return true;
    }
  };


  /* ═══════════════════════════════════════════════════════════════════════════
     v76 — 코믹 타이틀(접속) 화면
       시안(title_chaos_manager.png)을 844×390 에서 잘리지 않게 2.16:1 로 다듬은
       assets/lobby/title-splash.webp(1600×739)를 object-fit:cover 로 화면에 꽉 채운다.
       그림 아래 중앙에 이미 금색 '게임 시작' 리본이 그려져 있으므로 새 버튼을 덧대지 않고,
       리본과 똑같은 자리에 투명 버튼(#title-start)만 겹쳐 숨쉬는 금빛 글로우를 준다.
       누르면 0.5초 페이드아웃 → 그대로 v68 로비(부트가 이미 그려 둔 화면) + 로비 BGM.
       세이브는 건드리지 않는다(새 게임 아님). 자동화: ?notitle=1 · window.__DS_SKIP_TITLE()
     ═══════════════════════════════════════════════════════════════════════════ */
  var TITLE_ART = 'assets/lobby/title-splash.webp';
  /* title-splash.webp 안에서 금색 리본이 차지하는 비율(px/1600, px/739 → 비율) — 위 그림에서 실측 */
  var TITLE_PLATE = { x0: 586 / 1672, y0: 589 / 772, x1: 1088 / 1672, y1: 710 / 772 };
  var TITLE_PAD = { x: 0.0055, y: 0.0095 };   /* 손가락 터치 여유 */
  var TITLE_IW = 1600, TITLE_IH = 739;
  /* v77 — 검은망고 배지 자리. 그림 1600×739 안에서 오른쪽 위 '어두운 하늘'(관중석 조명 x≈1510 왼쪽,
     로고·감독·기자와 겹치지 않는 빈 하늘 y 0~110)에 오른쪽 끝을 맞춘다.
     h = 배지 높이(그림 세로 대비) — 844×390 에서 34px 이 된다. 비율은 badge.svg 200×52. */
  var TITLE_BADGE = { x1: 1470 / 1600, y0: 40 / 739, h: 65 / 739, aspect: 200 / 52 };
  var titleDone = false, titleHooked = false;

  function titleEls() {
    var el = document.getElementById('title-splash');
    return {
      el: el,
      img: el ? el.querySelector('.ts-art') : null,
      btn: document.getElementById('title-start'),
      badge: document.getElementById('title-badge')
    };
  }

  /* object-fit:cover + object-position:center 로 실제로 그려진 그림 좌표계를 그대로 계산해
     투명 버튼을 리본 위에 정확히 얹는다(해상도·크롭이 달라도 항상 같은 자리). */
  function titleLayout() {
    var t = titleEls();
    if (!t.el || !t.btn) { return null; }
    var cw = t.el.clientWidth || global.innerWidth || 0;
    var ch = t.el.clientHeight || global.innerHeight || 0;
    var iw = (t.img && t.img.naturalWidth) || TITLE_IW;
    var ih = (t.img && t.img.naturalHeight) || TITLE_IH;
    var s = Math.max(cw / iw, ch / ih);
    var dw = iw * s, dh = ih * s;
    var ox = (cw - dw) / 2, oy = (ch - dh) / 2;
    var x0 = TITLE_PLATE.x0 - TITLE_PAD.x, x1 = TITLE_PLATE.x1 + TITLE_PAD.x;
    var y0 = TITLE_PLATE.y0 - TITLE_PAD.y, y1 = TITLE_PLATE.y1 + TITLE_PAD.y;
    var rect = { left: ox + x0 * dw, top: oy + y0 * dh, width: (x1 - x0) * dw, height: (y1 - y0) * dh };
    t.btn.style.left = Math.round(rect.left) + 'px';
    t.btn.style.top = Math.round(rect.top) + 'px';
    t.btn.style.width = Math.round(rect.width) + 'px';
    t.btn.style.height = Math.round(rect.height) + 'px';
    rect.viewW = cw; rect.viewH = ch; rect.scale = s; rect.coverX = ox; rect.coverY = oy;
    global.__DS_TITLE_RECT = rect;
    /* v77 — 검은망고 배지도 같은 그림 좌표계로 앉힌다(해상도·크롭이 달라도 그림 위 같은 자리).
       세로가 긴 화면(세로 폰)에서는 그림이 크게 크롭돼 자리가 화면 밖으로 나가므로 8px 안으로 조여 둔다. */
    if (t.badge) {
      var bh = TITLE_BADGE.h * dh, bw = bh * TITLE_BADGE.aspect, m = 8;
      var bx = ox + TITLE_BADGE.x1 * dw - bw, by = oy + TITLE_BADGE.y0 * dh;
      var roomX = cw - bw, roomY = ch - bh;
      if (roomX < m * 2) { bw = Math.max(64, cw - m * 2); bh = bw / TITLE_BADGE.aspect; roomX = cw - bw; roomY = ch - bh; }
      bx = Math.max(m, Math.min(bx, Math.max(m, roomX - m)));
      by = Math.max(m, Math.min(by, Math.max(m, roomY - m)));
      t.badge.style.left = Math.round(bx) + 'px';
      t.badge.style.top = Math.round(by) + 'px';
      t.badge.style.width = Math.round(bw) + 'px';
      t.badge.style.height = Math.round(bh) + 'px';
      global.__DS_TITLE_BADGE_RECT = { left: Math.round(bx), top: Math.round(by),
        width: Math.round(bw), height: Math.round(bh) };
      /* v113 — 언어 버튼·캡션 묶음을 배지 '아래 줄'로 내린다(배지와 글자가 겹치던 문제).
         가로 844×390 · 세로 390×844 둘 다 배지 아래에 앉고, 화면 밖으로 나가면 위로 조인다. */
      var mount = document.querySelector('#title-splash .ia-title-mount');
      if (mount) {
        var mh = mount.offsetHeight || 44;
        var mtop = by + bh + 6;
        if (mtop + mh > ch - 6) { mtop = Math.max(6, ch - 6 - mh); }
        mount.style.top = Math.round(mtop) + 'px';
        mount.style.right = '8px';
        var cap = mount.querySelector('.ia-title-cap');
        if (cap) { cap.style.maxWidth = Math.round(Math.min(cw * 0.56, Math.max(150, bw + 30))) + 'px'; }
      }
    }
    return rect;
  }

  function titleHide(instant) {
    if (titleDone) { return false; }
    titleDone = true;
    global.__DS_TITLE_STATE = 'hidden';
    /* 타이틀을 누른 그 제스처로 로비 BGM 을 연다(bgm.js 가 첫 제스처에서 AudioContext unlock) */
    try { if (DS.Bgm && DS.Bgm.play) { DS.Bgm.play('lobby'); } } catch (e) { /* 무시 */ }
    var t = titleEls();
    if (!t.el) { return true; }
    t.el.classList.add('ts-out');
    t.el.setAttribute('aria-hidden', 'true');
    if (t.btn && t.btn.blur) { try { t.btn.blur(); } catch (e) { /* 무시 */ } }
    if (instant) {
      t.el.classList.add('ts-gone');
    } else {
      global.setTimeout(function () {
        var e2 = document.getElementById('title-splash');
        if (e2) { e2.classList.add('ts-gone'); }
      }, 560);
    }
    /* v92 — 첫 실행이면 타이틀이 걷힌 뒤 오프닝 4컷을 이어서 보여 준다 */
    if (!instant) { global.setTimeout(function () { opMaybeAuto(); }, 620); }
    return true;
  }

  function titleShow() {
    var t = titleEls();
    if (!t.el) { return false; }
    titleDone = false;
    global.__DS_TITLE_STATE = 'shown';
    t.el.classList.remove('ts-out');
    t.el.classList.remove('ts-gone');
    t.el.removeAttribute('aria-hidden');
    titleLayout();
    return true;
  }

  function titleInit() {
    var t = titleEls();
    if (!t.el || !t.btn) { return; }
    /* 자동화/검수용 — notitle=1 또는 window.__DS_SKIP_TITLE = true 로 미리 끌 수 있다 */
    var skip = false;
    try {
      skip = /(?:^|[?&])notitle=1(?:&|$)/.test((global.location && global.location.search) || '') ||
             global.__DS_SKIP_TITLE === true || global.__DS_NO_TITLE === true;
    } catch (e) { /* 무시 */ }
    titleLayout();
    if (t.img) {
      if (t.img.complete) { titleLayout(); }
      else { t.img.addEventListener('load', titleLayout); }
    }
    global.addEventListener('resize', titleLayout);
    global.addEventListener('orientationchange', function () { global.setTimeout(titleLayout, 120); });
    global.addEventListener('load', titleLayout);
    if (!titleHooked) {
      titleHooked = true;
      /* 그림 어디를 눌러도 시작(리본 위 버튼이 정식 타깃) */
      t.el.addEventListener('click', function (e) { e.preventDefault(); titleHide(false); });
      /* v77 — 검은망고 배지는 바깥 링크다. 화면 아무 곳 탭 = 시작 규칙에 먹히지 않게 막는다 */
      if (t.badge) {
        t.badge.addEventListener('click', function (e) { e.stopPropagation(); });
      }
      t.btn.addEventListener('keydown', function (e) {
        if (e.key === 'Enter' || e.key === ' ' || e.key === 'Spacebar') { e.preventDefault(); titleHide(false); }
      });
    }
    if (skip) { titleHide(true); }
    global.__DS_TITLE_STATE = skip ? 'hidden' : 'shown';
    /* QA 훅 */
    global.__DS_SKIP_TITLE = function (instant) { return titleHide(instant === false ? false : true); };
    global.__DS_TITLE_SHOW = titleShow;
    global.__DS_TITLE_LAYOUT = titleLayout;
    if (DS.game) {
      DS.game.v76Title = {
        show: titleShow,
        hide: titleHide,
        layout: titleLayout,
        plate: TITLE_PLATE,
        state: function () {
          return { shown: global.__DS_TITLE_STATE === 'shown', done: titleDone,
                   rect: global.__DS_TITLE_RECT || null };
        }
      };
    }
  }

  /* ═══════════════════════════════════════════════════════════════════════════
     v92 — 오프닝 4컷 (코믹 · 진짜 전술로 승부 · 목표는 우승)
       v102c — 호진님 지시 "오프닝일러는 구단 창단후 뜨는걸로": 새 게임은
       타이틀 → 창단식 3단계(구단명·유니폼 → 감독 택1 → 드래프트)를 먼저 끝내고,
       창단이 완료된 그 자리(fdDraftDone · fdSkip)에서 4장이 이어진다.
       이미 구단이 있는 세이브(창단 완료)는 예전처럼 타이틀 뒤 로비에서 한 번.
       · 그림 4장(assets/opening/op-1~4.webp · 16:9)을 화면에 꽉 채우고(cover)
         아래 그라데이션 위에 CHAPTER 띠 + 제목 + 두 줄 카피 + 4점 + [건너뛰기][이전][다음].
         마지막 장 버튼은 [시작하기] — 누르면 보던 화면(창단 완료 카드 또는 로비).
       · 좌우 스와이프 · ←/→ · Esc. 한 번 보면 localStorage(dot-soccer-opening-v1)로 기억하고,
         다시 보기는 [? 가이드] 시트의 [▶ 오프닝 다시 보기].
       · 실명 · 실제 협회 이름은 쓰지 않는다(스토어 정책) — 전부 가상의 '협회 · 전임 감독 · 낙하산'.
       자동화: ?noopening=1 · window.__DS_OPENING_SHOW() · __DS_OPENING_HIDE() · __DS_OPENING_STATE
     ═══════════════════════════════════════════════════════════════════════════ */
  var OP_KEY = 'dot-soccer-opening-v1';
  /* v112 — 코믹 톤. 그림 네 장(회견장·비 오는 훈련장·전술판 앞·트로피)에 붙는 내레이션을
     상황 코미디로 바꿨다. 기능·분기·길이(4컷)는 v111 그대로다. */
  var OP_CUTS = [
    { src: 'assets/opening/op-1.webp', kick: 'CHAPTER 01 · 취임',
      t: '마이크는 서른 개, 준비는 0개',
      p: '“질문은 한 개만 받겠습니다.” 마이크가 서른 개인데 질문은 한 개. 회견은 유쾌하게 끝났고, 커피는 신입 선수 유니폼에 쏟아졌다.' },
    { src: 'assets/opening/op-2.webp', kick: 'CHAPTER 02 · 파국',
      t: '전술판은 거꾸로, 선수는 그대로',
      p: '비 오는 훈련장, 전술판은 거꾸로 걸렸고 클립보드는 물웅덩이에 빠졌다. 선수 셋은 고개만 긁적인다. “아이디어는 있었습니다. 방향이 없었을 뿐.”' },
    { src: 'assets/opening/op-3.webp', kick: 'CHAPTER 03 · 전환',
      t: '이제, 켜진 전술판을 든 사람이 감독이다',
      p: '낙하산 인맥은 끝. 이제 켜진 전술판 하나와 초록 유니폼 열한 명이 전부다. 첫 지시만 남았다 — 이번엔 거꾸로 들지 말고.' },
    { src: 'assets/opening/op-4.webp', kick: 'CHAPTER 04 · 우승',
      t: '금빛 트로피, 그리고 험담은 웃음으로',
      p: '조명이 꺼지고 관중이 일어선다. 열한 명이 금빛 트로피를 함께 들어 올린다. 지난 시즌의 모든 험담이 이 순간 “미리 말했지”로 바뀐다. 목표는 하나 — 우승.' }
  ];
  var OP = { i: 0, open: false, auto: false };
  var opHooked = false, opPreloaded = false;

  function opSeen() {
    try { return global.localStorage.getItem(OP_KEY) === '1'; } catch (e) { return false; }
  }
  function opMarkSeen() {
    try { global.localStorage.setItem(OP_KEY, '1'); } catch (e) { /* 무시 */ }
  }
  function opEls() {
    return {
      root: document.getElementById('opening'),
      art: document.getElementById('op-art'),
      head: document.querySelector('#opening .op-head'),
      step: document.getElementById('op-step'),
      cap: document.querySelector('#opening .op-cap'),
      kick: document.getElementById('op-kick'),
      title: document.getElementById('op-title'),
      text: document.getElementById('op-text'),
      dots: document.getElementById('op-dots'),
      prev: document.getElementById('op-prev'),
      next: document.getElementById('op-next'),
      skip: document.getElementById('op-skip')
    };
  }
  function opPreload() {
    if (opPreloaded) { return; }
    opPreloaded = true;
    var i, im;
    for (i = 1; i < OP_CUTS.length; i++) {
      im = new global.Image();
      im.src = OP_CUTS[i].src + '?v=91&b=94';
    }
  }
  function opRender() {
    var e = opEls(), c = OP_CUTS[OP.i], i, dots = '';
    if (!e.root || !c) { return; }
    if (e.art) {
      var want = c.src + '?v=91&b=94';
      if (e.art.getAttribute('src') !== want) { e.art.setAttribute('src', want); }
      e.art.classList.remove('op-in');
      void e.art.offsetWidth;
      e.art.classList.add('op-in');
    }
    if (e.kick) { e.kick.textContent = c.kick; }
    if (e.title) { e.title.textContent = c.t; }
    if (e.text) { e.text.textContent = c.p; }
    if (e.step) { e.step.textContent = (OP.i + 1) + ' / ' + OP_CUTS.length; }
    for (i = 0; i < OP_CUTS.length; i++) {
      dots += '<i class="' + (i === OP.i ? 'on' : '') + '"></i>';
    }
    if (e.dots) { e.dots.innerHTML = dots; }
    if (e.cap) {
      e.cap.classList.remove('op-in');
      void e.cap.offsetWidth;
      e.cap.classList.add('op-in');
    }
    if (e.prev) { e.prev.disabled = OP.i === 0; }
    if (e.next) { e.next.textContent = OP.i === OP_CUTS.length - 1 ? '시작하기' : '다음'; }
    global.__DS_OPENING_STATE = OP.open ? ('shown:' + (OP.i + 1)) : 'hidden';
  }
  function opOpen(auto) {
    var e = opEls();
    if (!e.root) { return false; }
    OP.i = 0; OP.open = true; OP.auto = !!auto;
    e.root.classList.add('on');
    e.root.removeAttribute('aria-hidden');
    opRender();
    opPreload();
    /* 오프닝은 타이틀에서 이미 연 로비 BGM 위에 그대로 얹힌다 */
    try { if (DS.Bgm && DS.Bgm.play) { DS.Bgm.play('lobby'); } } catch (err) { /* 무시 */ }
    return true;
  }
  function opGo(d) {
    var next = clamp(OP.i + d, 0, OP_CUTS.length - 1);
    if (next === OP.i) { if (d > 0) { opClose(false); } return; }
    OP.i = next;
    opRender();
  }
  function opClose(skipped) {
    var e = opEls();
    if (!e.root || !OP.open) { return false; }
    OP.open = false;
    e.root.classList.remove('on');
    e.root.setAttribute('aria-hidden', 'true');
    opMarkSeen();
    /* v111 — 세이브에도 본 기록(새 구단 첫 완료 자리의 오프닝을 마친 것) */
    try { if (S && S.club && !S.openingSeen) { S.openingSeen = true; save(); } } catch (e) { /* 무시 */ }
    global.__DS_OPENING_STATE = 'hidden';
    if (skipped) { toast('오프닝은 [? 가이드]에서 다시 볼 수 있습니다'); }
    return true;
  }
  /* 자동화·검수는 ?noopening=1 (또는 window.__DS_NO_OPENING) — 한 번 본 세이브는 다시 띄우지 않는다 */
  function opBlocked() {
    try {
      return /(?:^|[?&])noopening=1(?:&|$)/.test((global.location && global.location.search) || '') ||
             global.__DS_NO_OPENING === true;
    } catch (e) { return false; }
  }
  /* v111 — 세이브에도 본 기록을 남긴다(localStorage 를 못 쓰는 사생활 보호 모드 대비) */
  function opSaveSeen() {
    try { return !!(S && S.openingSeen); } catch (e) { return false; }
  }
  function opAutoAllowed() {
    return !opBlocked() && !opSeen() && !opSaveSeen();
  }
  /* v102c — 오프닝은 '구단 창단 뒤'에 온다.
     호진님 지시: "오프닝일러는 구단 창단후 뜨는걸로".
     새 게임은 타이틀 → 창단식 3단계(구단명·유니폼 → 감독 택1 → 드래프트)를 먼저 마치고,
     창단이 끝난 그 자리(fdDraftDone · fdSkip)에서 4컷이 이어진다. 이미 구단이 있는 세이브는
     예전처럼 타이틀을 누르면 로비에서 한 번 뜬다(아직 오프닝을 안 본 세이브에 한해). */
  function opFounded() {
    try { return !!(secState().found || (S.totals && S.totals.matches > 0)); } catch (e) { return true; }
  }
  /* 창단 완료 화면이 한 박자 보인 뒤 4컷을 얹는다(완료 카드가 바로 가려지지 않게)
     v111 — force: 새 구단을 막 마친 자리는 localStorage 의 '본 적 있음'과 무관하게 한 번 띄운다.
     (예전 버전에서 오프닝을 본 브라우저는 dot-soccer-opening-v1='1' 이 남아 새 게임에서도 안 떴다.)
     자동화 차단(?noopening=1 · __DS_NO_OPENING)은 force 에서도 그대로 존중한다. */
  var opFoundingFired = false;
  function opAfterFounding(delay, force) {
    if (force) {
      if (opFoundingFired || opBlocked()) { return false; }
    } else if (!opAutoAllowed()) { return false; }
    global.setTimeout(function () {
      if (OP.open) { return; }
      if (force) {
        if (opFoundingFired || opBlocked()) { return; }
        opFoundingFired = true;
      } else if (!opAutoAllowed()) { return; }
      opOpen(true);
    }, typeof delay === 'number' ? delay : 900);
    return true;
  }
  /* 타이틀을 눌러 들어왔을 때, 창단을 마친 구단에서만 처음 한 번 띄운다(자동화·검수는 ?noopening=1) */
  function opMaybeAuto() {
    if (!opAutoAllowed()) { return false; }
    if (!opFounded()) { return false; }
    return opOpen(true);
  }
  function opInit() {
    var e = opEls();
    if (!e.root) { return; }
    global.__DS_OPENING_SHOW = function () { return opOpen(false); };
    global.__DS_OPENING_HIDE = function () { return opClose(false); };
    global.__DS_OPENING_STATE = OP.open ? ('shown:' + (OP.i + 1)) : 'hidden';
    if (DS.game) {
      DS.game.v92Opening = {
        show: opOpen, hide: opClose, go: opGo,
        cuts: OP_CUTS, auto: opMaybeAuto, seen: opSeen,
        state: function () { return { open: OP.open, i: OP.i, seen: opSeen() }; }
      };
    }
    if (opHooked) { return; }
    opHooked = true;
    if (e.skip) { e.skip.addEventListener('click', function () { opClose(true); }); }
    if (e.prev) { e.prev.addEventListener('click', function () { opGo(-1); }); }
    if (e.next) { e.next.addEventListener('click', function () { opGo(1); }); }
    /* 그림 위를 좌우로 쓸어 넘기기 — 버튼 술어와 입지 않게 스테이지에서만 */
    var stg = e.root.querySelector('.op-stage');
    if (stg) {
      var x0 = null;
      stg.addEventListener('pointerdown', function (ev) { x0 = ev.clientX; });
      stg.addEventListener('pointerup', function (ev) {
        if (x0 === null) { return; }
        var dx = ev.clientX - x0; x0 = null;
        if (Math.abs(dx) > 42) { opGo(dx < 0 ? 1 : -1); }
      });
      stg.addEventListener('pointercancel', function () { x0 = null; });
    }
    document.addEventListener('keydown', function (ev) {
      if (!OP.open) { return; }
      if (ev.key === 'ArrowRight') { opGo(1); }
      else if (ev.key === 'ArrowLeft') { opGo(-1); }
      else if (ev.key === 'Escape') { opClose(true); }
    });
  }


  if (document.readyState === 'loading') {
    document.addEventListener('DOMContentLoaded', boot);
    document.addEventListener('DOMContentLoaded', titleInit);
    document.addEventListener('DOMContentLoaded', opInit);
  } else {
    boot();
    titleInit();
    opInit();
  }

})(window);
