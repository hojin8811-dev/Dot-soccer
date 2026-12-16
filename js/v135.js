/*! 꼬마일레븐 FC v135 — 정식 오픈 기념 '금카드 오픈 스페셜' 선물(구단(세이브)마다 1회 · 2027-01-10 23:59:59까지).
 *
 *   · 기간 안에 구단을 창단하고 로비에 들어오면 자동으로 한 번 뜬다(팝업을 닫아도 다음 실행에서 다시 뜬다).
 *   · 후보 5명(수비수 CB 2명 + 미드필더 DM·CM 3명) 중 마음에 드는 포지션·외모의 선수 한 명을 고르고 이름을 직접 적는다.
 *   · [영입 확정] → 1군 선수단에 합류. 정원(18명)이 차 있어도 특별 편입으로 막히지 않는다.
 *   · 주급은 0원(명예 계약) — DS.wageOf 가 openLegend 선수를 0으로 돌려준다.
 *   · 스펙은 모두에게 같다: 금(geum) 등급 · OVR 69 · 잠재 89 · 20세 · ⭐ 오픈 스페셜.
 *
 *   v140b — 호진님 지시(2건):
 *     ① '첫시작 선물 안주는데?' → **세이브(구단)마다 1회**로 바꿨다. 예전에는 localStorage
 *        'dot-soccer-v135-legend-got' 로 **기기 1회** 제한이라, 한 번 받은 폰에서는 구단을 초기화하고
 *        새로 창단해도 다시 뜨지 않았다. 이제 받았는지는 세이브의 S.openLegend.got 만 본다
 *        (LS_GOT 는 옛 세이브 호환용으로 reset 에서만 지운다).
 *     ② '그리고 나선 구단주 응원 팩에 넣어' → 오픈 기간(2027-01-10)이 끝난 뒤에도
 *        **구단주 응원 팩(owner_pack) 보유 구단**이면 이 금카드 1명 영입을 열어 준다.
 *        기간 종료 뒤에 시작한 유저도 상점 1,900원 팩으로 '오픈 스페셜'을 받는 구조다.
 *        (세이브마다 1회라 이미 무료로 받은 구단은 중복 지급되지 않는다)
 *
 *   v139 — 호진님 지시로 '레전드(OVR 73)' → '금카드(OVR 69)' 로 낮추고,
 *          5명 전원 CB 고정이던 후보를 수비수(CB)·미드필더(DM·CM)로 섞었다.
 *          특별 자리(+1) · 주급 0원 · 방출/해외 오퍼 제외 보호는 그대로다.
 *
 *   왜 별도 파일인가: game.js 는 1.2MB 라 큰 수술을 피하려고, 노출된 DS.game 훅(save · renderAll ·
 *   state · closeModal · toast)만 써서 이 파일 하나로 기능을 붙인다. game.js 안에서 바꾼 곳은
 *   선수 카드 두 군데(명단 · 상세)의 배지 표시뿐이다.
 */
(function (global) {
  'use strict';
  var DS = global.DS || (global.DS = {});
  if (!DS.game) { return; }

  /* ─────────── 기간 ─────────── */
  var DEADLINE = Date.parse('2027-01-10T23:59:59+09:00');   /* Asia/Seoul */
  var LS_SEEN = 'dot-soccer-v135-legend-seen';              /* 옛 버전 호환: 이 기기에서 한 번 본 적이 있는지(판정에는 쓰지 않는다) */
  var LS_GOT = 'dot-soccer-v135-legend-got';                /* 옛 버전 호환: 기기 1회 기록(reset 에서만 지운다 — 판정은 세이브 기준) */

  /* ─────────── 후보 5명 ───────────
     pic 은 assets/portraits/pNN.png 번호 그대로다. 이름은 추천일 뿐이라 유저가 고쳐 쓸 수 있다.
     v139 — CB 만 5명이면 '금 미들 수비' 선택이 안 되므로 수비수 2 + 미드필더 3 으로 섞었다. */
  var CANDS = [
    { pic: 2,  name: '강태양', pos: 'CB' },
    { pic: 4,  name: '백서준', pos: 'CB' },
    { pic: 9,  name: '서지한', pos: 'DM' },
    { pic: 11, name: '윤시우', pos: 'CM' },
    { pic: 16, name: '도재윤', pos: 'CM' }
  ];
  /* 세 후보 모두 OVR 이 같도록 스탯을 6·6·6 으로 고정한다.
     금 등급(별 4 = +2.4) · Lv.1(+1.1) · 22 + 6*7.2 + 1.1 + 2.4 = 68.7 → 69 */
  var SPEC = { ovr: 69, pot: 85, age: 20, wage: 0, s: 6, t: 6, p: 6 };

  var picked = 0;         /* 고른 후보 pic (0 = 아직 안 고름) */
  var nameDirty = false;  /* 유저가 이름을 직접 고쳤는지 */
  var openedShown = false;

  function T(s, vars) { return (DS.I18N && DS.I18N.t) ? DS.I18N.t(s, vars) : s; }
  function toast(msg) { try { DS.game.toast(msg); } catch (e) { /* 무시 */ } }
  function esc(s) {
    return String(s == null ? '' : s).replace(/[&<>"']/g, function (c) {
      return { '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c];
    });
  }
  function lsGet(k) { try { return global.localStorage.getItem(k) || ''; } catch (e) { return ''; } }
  function lsSet(k, v) { try { global.localStorage.setItem(k, v); } catch (e) { /* 사파리 프라이빗 등 */ } }
  function pad(n) { return n < 10 ? '0' + n : String(n); }
  function portraitSrc(pic) { return 'assets/portraits/p' + pad(pic) + '.png'; }
  function headSrc(pic) { return 'assets/portraits/head/p' + pad(pic) + '.png'; }
  function candOf(pic) {
    for (var i = 0; i < CANDS.length; i++) { if (CANDS[i].pic === pic) { return CANDS[i]; } }
    return null;
  }
  /* 포지션 배지 색 — data.js POS 색을 그대로 쓴다(GK 없음) */
  function posColor(pos) {
    try { return (DS.POS && DS.POS[pos] && DS.POS[pos].color) || '#2f6fbf'; } catch (e) { return '#2f6fbf'; }
  }

  /* 구단주 응원 팩(owner_pack) 보유 여부 — 오픈 기간이 끝난 뒤에는 이 팩이 '오픈 스페셜 금카드 1명' 혜택을 겸한다 */
  function ownsOwnerPack() {
    try { return !!(DS.IAP && DS.IAP.owns && DS.IAP.owns('owner_pack')); } catch (e) { return false; }
  }
  function state() {
    var S = DS.game.state();
    var x = (S && S.openLegend) || null;
    /* v140b — 받았는지·봤는지는 **이 구단(세이브)** 기준이다. 예전엔 localStorage(기기 1회)라
       구단을 초기화해도 다시 안 떴다("첫시작 선물 안주는데?"). */
    return {
      seen: !!(x && x.seen), got: !!(x && x.got),
      /* v176 ⑮ — 유저가 시트를 '닫기'로 내렸으면 자동 팝업을 멈춘다(우편함에서는 계속 열 수 있다) */
      dismiss: !!(x && x.dismiss),
      inPeriod: Date.now() <= DEADLINE,
      ownerPack: ownsOwnerPack(),
      deadline: DEADLINE,
      pick: x && x.pic ? x.pic : 0,
      name: x && x.name ? x.name : ''
    };
  }
  /* 지금 이 구단에서 오픈 선물을 받을 수 있는가 — 기간 중이면 무료, 기간 뒤라면 구단주 응원 팩 보유 구단 */
  function openFor() {
    var st = state();
    if (st.got) { return ''; }
    return st.inPeriod ? 'period' : (st.ownerPack ? 'pack' : '');
  }
  /* 구단을 창단했는가 — 창단식(구단명·감독·드래프트)을 마친 세이브만 대상이다 */
  function founded() {
    /* 창단식에서 '나중에'를 골라도(구단명·유니폼을 기본값 그대로) 대상이다 — secState().found 를 먼저 본다 */
    try {
      var x = DS.game.secretary.state();
      if (x && x.found === true) { return true; }
    } catch (e1) { /* 무시 */ }
    try { return !!(DS.game.secretary && DS.game.secretary.found && DS.game.secretary.found.club()); } catch (e2) { return false; }
  }
  function canShow() {
    /* v176 ⑮ — 받지 않고 '닫기'로 내린 구단에는 자동으로 다시 띄우지 않는다.
       (예전에는 닫아도 매 로드마다 재팝업 — 우편함 📬 에는 그대로 남아 다시 열 수 있다) */
    if (state().dismiss) { return false; }
    return !!openFor() && founded();
  }

  /* ─────────── 시트 ─────────── */
  function cardHTML(c, i) {
    return '<button class="v135-card' + (picked === c.pic ? ' on' : '') + '" data-act="olpick" data-pic="' + c.pic + '"' +
      ' aria-label="' + esc(T('후보 {n}', { n: i + 1 }) + ' · ' + c.pos) + '">' +
      '<span class="v135-ph"><img src="' + headSrc(c.pic) + '" alt="" draggable="false">' +
      '<em class="v135-pos" style="background:' + posColor(c.pos) + '">' + c.pos + '</em></span>' +
      '<span class="v135-nm">' + esc(T(c.name)) + '</span>' +
      '</button>';
  }
  function specHTML() {
    var c = picked ? candOf(picked) : null;
    var pos = c ? c.pos : CANDS[0].pos;
    return '<span class="v135-sp' + (c ? ' pos' : '') + '">' + pos + '</span>' +
      '<span class="v135-sp">OVR ' + SPEC.ovr + '</span>' +
      '<span class="v135-sp">' + T('20세') + '</span>' +
      '<span class="v135-sp gold">' + T('주급 0원 (명예 계약)') + '</span>' +
      '<span class="v135-sp crown">⭐ ' + T('오픈 스페셜 · 금카드') + '</span>';
  }
  function sheetHTML() {
    var cards = '', i;
    for (i = 0; i < CANDS.length; i++) { cards += cardHTML(CANDS[i], i); }
    var def = picked ? T((candOf(picked) || CANDS[0]).name) : T(CANDS[0].name);
    return '<div class="sheet v135-sheet"><div class="sheet-head"><b>' + T('🎉 정식 오픈 기념 · 금카드 선물') + '</b>' +
      '<button class="x" data-act="closemodal">' + T('닫기 ✕') + '</button></div>' +
      '<div class="sheet-body v135-body">' +
      '<div class="v135-lead">' + (openFor() === 'pack'
        ? T('구단주 응원 팩 혜택 · 구단마다 한 번, 금카드 1명을 영입할 수 있습니다')
        : T('2027년 1월 10일까지 · 구단마다 한 번 받을 수 있습니다')) + '</div>' +
      '<div class="v135-sub">' + T('수비수·미드필더 5명 중 마음에 드는 포지션과 얼굴의 선수를 골라 이름을 정해 주세요') + '</div>' +
      '<div class="v135-grid">' + cards + '</div>' +
      '<div class="v135-name"><label for="v135-name">' + T('이름') + '</label>' +
      '<input id="v135-name" type="text" maxlength="10" autocomplete="off" spellcheck="false" value="' + esc(def) + '"' +
      ' placeholder="' + esc(T('이름')) + '"></div>' +
      '<div class="v135-spec" id="v135-spec">' + specHTML() + '</div>' +
      '<button class="btn primary wide v135-claim' + (picked ? '' : ' off') + '" data-act="olclaim"' + (picked ? '' : ' disabled') + '>' +
      T('영입 확정') + '</button>' +
      '<div class="v135-note">' + T('1군 선수단에 바로 합류합니다 · 주급 0원 명예 계약이라 구단 운영비가 늘지 않습니다') + '</div>' +
      '</div></div>';
  }
  function paint() {
    var m = document.getElementById('modal');
    if (!m) { return; }
    m.className = 'on';
    m.setAttribute('data-v135', '1');
    m.innerHTML = sheetHTML();
    m.scrollTop = 0;
    var inp = document.getElementById('v135-name');
    if (inp) {
      inp.addEventListener('input', function () {
        nameDirty = true;
        /* 한글·영문·숫자만 남기고 공백은 지운다(최대 10자) */
        var v = String(inp.value || '').replace(/\s+/g, '').slice(0, 10);
        if (inp.value !== v) { inp.value = v; }
      });
    }
  }
  function open(force) {
    var st = state();
    if (!force) {
      if (!canShow()) { return false; }
      /* v151 — 다른 창·경기·결산 중이면 **뜨지 않고 물러난다**(부르는 쪽이 로비에서 다시 시도한다).
         예전엔 open() 이 무조건 #modal 을 덮어써서 결산 시트를 가리거나 첫 클릭을 먹었다. */
      if (busy()) { return false; }
    } else {
      /* 강제(우편함·상점 팩)는 유저가 직접 연 경우다 — 경기·결산 흐름 위에만 안 된다.
         v151b — '다른 탭(tab)'까지 막아 마이팀·클럽·이적시장·S매치에서 우편함 [받기]를 누르면
         DS.V135.open() 이 false 를 돌려주고 "선물을 열 수 없습니다"가 떴다(호진 님 제보).
         우편함 [받기]는 시트를 닫고 여는 정상 동선이므로 탭은 막지 않는다. */
      var whyF = busyWhy();
      if (whyF === 'match' || whyF === 'season') { return false; }
    }
    /* 봤다는 표시도 세이브에 남긴다(옛 기기 기록 LS_SEEN 은 더 이상 판정에 쓰지 않는다) */
    try {
      var S = DS.game.state();
      if (S) {
        if (!S.openLegend || typeof S.openLegend !== 'object') { S.openLegend = {}; }
        S.openLegend.seen = 1;
        DS.game.save();
      }
    } catch (eSeen) { /* 무시 */ }
    lsSet(LS_SEEN, '1');
    openedShown = true;
    /* v194 — 첫 진입에 [영입 확정] 버튼이 비활성으로 보이던 문제(라떼 QA).
       시트는 이미 첫 후보(강태양)를 기본으로 보여 주고 이름까지 채우면서, picked 는 0 이라
       버튼만 disabled 였다. 이제 **세이브에 고른 후보가 있으면 그 선수, 없으면 첫 후보**를
       고른 상태로 열린다(후보를 바꾸면 그대로 다시 칠해진다). */
    if (!picked) { picked = candOf(st.pick) ? st.pick : CANDS[0].pic; }
    paint();
    return true;
  }
  function closeSheet(markDismiss) {
    /* v176 ⑮ — 아직 안 받은 상태로 닫았다면 세이브에 '닫음'을 남겨 자동 팝업을 멈춘다 */
    if (markDismiss && !state().got) {
      try {
        var S0 = DS.game.state();
        if (S0) {
          if (!S0.openLegend || typeof S0.openLegend !== 'object') { S0.openLegend = {}; }
          if (!S0.openLegend.dismiss) { S0.openLegend.dismiss = Date.now(); }
          DS.game.save();
        }
      } catch (eDm) { /* 무시 */ }
    }
    var m = document.getElementById('modal');
    if (m && m.getAttribute('data-v135') === '1') { m.removeAttribute('data-v135'); }
    try { DS.game.closeModal(); } catch (e) { /* 무시 */ }
  }

  /* ─────────── 영입 ─────────── */
  function pick(pic) {
    var c = candOf(pic);
    if (!c) { return; }
    picked = pic;
    var inp = document.getElementById('v135-name');
    if (inp && !nameDirty) { inp.value = T(c.name); }
    var cards = document.querySelectorAll('.v135-card');
    for (var i = 0; i < cards.length; i++) {
      cards[i].className = 'v135-card' + (Number(cards[i].getAttribute('data-pic')) === pic ? ' on' : '');
    }
    var sp = document.getElementById('v135-spec');
    if (sp) { sp.innerHTML = specHTML(); }
    var btn = document.querySelector('.v135-claim');
    if (btn) { btn.disabled = false; btn.className = 'btn primary wide v135-claim'; }
  }

  function makeGift(name, pic, pos) {
    /* 금 등급(별 4 = +2.4) · Lv.1(+1.1) · 포지션 보정 뒤에도 스탯이 6·6·6 이 되도록 생성 뒤에 다시 앉힌다.
       22 + 6*7.2 + 1.1 + 2.4 = 68.7 → OVR 69 (포지션 가중치 합이 1이라 CB·DM·CM 모두 같은 69) */
    var p = DS.makePlayer({
      pos: pos, rarity: 'geum', age: SPEC.age, level: 1, tenure: 1,
      name: name, s: SPEC.s, t: SPEC.t, p: SPEC.p, trait: 'cool'
    });
    p.pos = pos;
    p.s = SPEC.s; p.t = SPEC.t; p.p = SPEC.p;
    p.fs = 0; p.ft = 0; p.fp = 0;      /* 훈련 보정(f스탯)도 0 에서 시작 */
    p.pic = pic;
    p.picLock = 1;       /* 부팅 때 normalizeFaces 가 얼굴을 바꾸지 않게 */
    p.openLegend = 1;    /* ⭐ 오픈 스페셜 배지 · 특별 자리(+1) */
    p.freeWage = 1;      /* 주급 0원 */
    /* v140 — 잠재는 등급 고정값. v139 오픈 선물은 금카드이므로 금 고정 잠재 89.
       (v135 레전드 시절엔 88, v139 는 금 구간 85 를 썼다) */
    p.pot = (DS.POT_FIXED && DS.POT_FIXED[p.rarity]) || SPEC.pot;
    p.number = 7;
    if (typeof p.stats !== 'object' || !p.stats) { p.stats = null; }
    return p;
  }

  function readName() {
    var inp = document.getElementById('v135-name');
    var v = inp ? String(inp.value || '') : '';
    v = v.replace(/\s+/g, '').slice(0, 10);
    return v;
  }

  function claim(nmArg, picArg, auto) {
    var pic = picArg || picked;
    if (!pic) { toast(T('선수를 먼저 골라 주세요')); return false; }
    if (state().got) { toast(T('이미 받았습니다')); return false; }   /* v140b — 세이브 기준(구단마다 1회) */
    var nm = nmArg || readName();
    if (!nm) { toast(T('이름을 입력해 주세요')); return false; }
    var S = DS.game.state();
    if (!S || !Array.isArray(S.squad)) { return false; }
    /* v143 — 정원(18명)이 가득 차면 19번째로 우겨넣지 않는다(벤치 7석이 차 19번째가 화면에서 사라졌다).
       이적 영입과 같은 '만석' 흐름: 안내 + 방출 선택 시트 → 1명 방출 뒤 18명 안으로 입단. */
    var normalN = 0, qi;
    for (qi = 0; qi < S.squad.length; qi++) { if (!(S.squad[qi] && S.squad[qi].openLegend)) { normalN += 1; } }
    if (normalN >= 18) {
      pendingClaim = { nm: nm, pic: pic };
      if (DS.game && DS.game.squadFullSheet) {
        /* v151b — 방출 시트 맨 위에 '받을 금카드'(이름·포지션·OVR)를 보여 준다(새 구단은 18/18 이 기본이라 늘 이 길로 온다) */
        var cf = candOf(pic) || CANDS[0];
        DS.game.squadFullSheet({ kind: 'gift', name: nm, pos: cf.pos, ovr: SPEC.ovr, age: SPEC.age });
      } else {
        toast(T('1군 정원 18명이 가득 찼습니다 — 먼저 1명을 방출하고 받으세요'));
      }
      return true;
    }
    var c = candOf(pic) || CANDS[0];
    var p = makeGift(nm, pic, c.pos);
    /* 정원(18명)이 차 있어도 막지 않는다 — 특별 편입 */
    S.squad.push(p);
    if (Array.isArray(S.bench) && S.bench.length < 7) { S.bench.push(p.id); }
    if (S.dex && S.dex.players) { S.dex.players[p.name] = 1; }
    if (!S.openLegend) { S.openLegend = {}; }
    if (!picked) { picked = pic; }
    S.openLegend = { got: 1, seen: 1, pic: pic, name: nm, at: Date.now(), id: p.id, pos: c.pos, rarity: 'geum' };
    lsSet(LS_SEEN, '1');
    try { DS.game.save(); } catch (e) { /* 무시 */ }
    closeSheet();
    toast(auto ? T('선물은 자동으로 지급되었습니다 · {name} 님이 1군에 합류했습니다', { name: p.name })
               : T('{name} 님이 1군에 합류했습니다', { name: p.name }));
    try { DS.game.renderAll(); } catch (e2) { /* 무시 */ }
    return true;
  }

  /* ─────────── v141e — 닫기만 눌러도 선물은 사라지지 않는다 ───────────
     호진님 제보: “받기 버튼을 누르지 않고 닫기(×)를 누르면 선물을 못 받는다”.
     시트를 닫는 동작(× · 백드롭 클릭)에서 아직 미수령이면 **그 자리에서 자동 수령**한다.
       · 고른 후보가 없으면 첫 후보(CB 강태양) — 화면에 이미 기본 이름이 찍혀 있는 그 카드다.
       · 이름을 안 적었으면 시트에 기본으로 보이는 그 이름으로 지급한다.
       · 중복 지급은 state().got 과 autoGranting 플래그로 이중으로 막는다. */
  var autoGranting = false;
  var pendingClaim = null;     /* v143 — 정원이 가득 차 방출을 기다리는 선물 수령 */
  function sheetOpen() {
    var m = document.getElementById('modal');
    return !!(m && m.getAttribute && m.getAttribute('data-v135') === '1');
  }
  function grantOnClose() {
    if (autoGranting || state().got) { return false; }
    autoGranting = true;
    var pic = picked || CANDS[0].pic;
    var nm = readName() || T((candOf(pic) || CANDS[0]).name);
    var ok = false;
    try { ok = claim(nm, pic, true); } finally { autoGranting = false; }
    if (!ok) { closeSheet(); }     /* 지급이 안 돼도 '닫기' 요청은 지킨다(시트가 붙잡히지 않게) */
    return ok;
  }

  /* game.js 가 부르는 이름 그대로의 별칭(선수 카드 배지에서 쓴다) */
  DS.isOpenLegend = function (p) { return !!(p && p.openLegend); };

  /* ─────────── 주급 0원 ───────────
     data.js 의 DS.wageOf 를 감싼다. totalWage · 이적시장 · 클럽 화면이 모두 이 함수를 지나간다. */
  (function () {
    if (DS.wageOf && !DS.wageOf.__v135) {
      var orig = DS.wageOf;
      var wrapped = function (p) {
        if (p && (p.openLegend || p.freeWage)) { return 0; }
        return orig(p);
      };
      wrapped.__v135 = 1;
      DS.wageOf = wrapped;
    }
  })();

  /* ─────────── 얼굴 고정 ───────────
     부팅 때 normalizeFaces → assignGlobalUniquePics 가 CB 풀에 없는 pic 을 다른 번호로 바꾼다.
     오픈 스페셜은 '유저가 고른 초상화'가 핵심이라 picLock 을 세운 선수는 건드리지 않는다. */
  (function () {
    if (DS.assignGlobalUniquePics && !DS.assignGlobalUniquePics.__v135) {
      var orig = DS.assignGlobalUniquePics;
      var wrapped = function (list, used, opts) {
        if (!list) { return orig(list, used, opts); }
        var i, p, keep = [];
        if (!(opts && opts.force)) {
          for (i = 0; i < list.length; i++) {
            p = list[i];
            if (p && p.picLock && typeof p.pic === 'number' && p.pic > 0) {
              keep.push(p);
              used = used || {};
              used[p.pic] = 1;
            }
          }
        }
        var rest = [];
        for (i = 0; i < list.length; i++) { if (keep.indexOf(list[i]) < 0) { rest.push(list[i]); } }
        orig(rest, used, opts);
        return list;
      };
      wrapped.__v135 = 1;
      DS.assignGlobalUniquePics = wrapped;
    }
  })();

  /* ─────────── 옛 세이브 정리 (v139) ───────────
     v135~v138 에서 이미 받은 '레전드 수비수'(OVR 73)는 그대로 두면 금카드 지급과 스펙이 어긋난다.
     아직 키우지 않은 선수(레벨 1 이하)만 새 금카드 스펙(6·6·6 · 잠재 85 · 금)으로 맞춘다.
     이름·초상화·번호·특별 자리·주급 0원 보호는 그대로. */
  function migrateOldGift() {
    var S = null, i, p, n = 0;
    try { S = DS.game.state(); } catch (e0) { return 0; }
    if (!S || !Array.isArray(S.squad)) { return 0; }
    for (i = 0; i < S.squad.length; i++) {
      p = S.squad[i];
      if (!p || !p.openLegend || p.rarity !== 'legend') { continue; }
      if ((p.level || 0) > 1) { continue; }
      p.rarity = 'geum';
      p.s = SPEC.s; p.t = SPEC.t; p.p = SPEC.p;
      p.fs = 0; p.ft = 0; p.fp = 0;
      p.pot = (DS.POT_FIXED && DS.POT_FIXED.geum) || SPEC.pot;   /* v140 — 금 고정 잠재 89 */
      p.openLegend = 1; p.freeWage = 1;
      n += 1;
    }
    if (n && S.openLegend && typeof S.openLegend === 'object') { S.openLegend.rarity = 'geum'; }
    if (n) { try { DS.game.save(); } catch (e1) { /* 무시 */ } }
    return n;
  }

  /* ─────────── 액션 ─────────── */
  document.addEventListener('click', function (e) {
    var t = e.target;
    while (t && t !== document && !(t.getAttribute && t.getAttribute('data-act'))) { t = t.parentNode; }
    if (!t || t === document || !t.getAttribute) { return; }
    var act = t.getAttribute('data-act');
    /* v143 — 닫기(×)는 '닫기'다. v141e 는 닫으면 랜덤 포지션으로 자동 지급했는데,
       호진님 제보: "포지션을 고르려고 닫았는데 선수가 들어와 버린다".
       이제 닫아도 지급하지 않고, 선물은 우편함(📬)에 그대로 남아 다시 열어 포지션을 골라 받는다. */
    if (act === 'closemodal' && sheetOpen() && !state().got) {
      e.preventDefault(); e.stopPropagation();
      closeSheet(true);          /* v176 ⑮ — 닫으면 자동 재팝업 중단(우편함에는 남는다) */
      return;
    }
    if (act === 'olpick') {
      e.preventDefault(); e.stopPropagation();
      pick(Number(t.getAttribute('data-pic')));
      return;
    }
    if (act === 'olclaim') {
      e.preventDefault(); e.stopPropagation();
      claim();
      return;
    }
    if (act === 'olopen') {
      e.preventDefault(); e.stopPropagation();
      open(true);
    }
  }, true);
  /* v143 — 백드롭을 눌러도 같은 원칙: 그냥 닫기(자동 지급 없음). 선물은 우편함에 남는다. */
  document.addEventListener('click', function (e) {
    if (!sheetOpen() || state().got) { return; }
    var m = document.getElementById('modal');
    if (!m || e.target !== m) { return; }
    e.preventDefault(); e.stopPropagation();
    closeSheet(true);            /* v176 ⑮ — 바깥을 눌러 닫아도 같이 */
  }, true);

  /* 시트를 닫는 순간(data-v135) 은 closeModal 이 #modal 을 비우므로 따로 할 일이 없다 */

  /* v151 — 경기 시작(.in-match) 순간 금카드 시트가 떠 있으면 바로 내린다.
     어떤 틈으로 그려졌더라도 경기 화면 위에 남아 첫 클릭을 먹지 않게 하는 마지막 그물. */
  function watchMatchStart() {
    if (!document.body || !global.MutationObserver) { return; }
    try {
      new global.MutationObserver(function () {
        if (!sheetOpen()) { return; }
        if (String(document.body.className || '').indexOf('in-match') >= 0) { closeSheet(); }
      }).observe(document.body, { attributes: true, attributeFilter: ['class'] });
    } catch (eW) { /* 무시 */ }
  }

  /* ─────────── 로비 진입 시 1회 자동 팝업 ───────────
     boot() 가 끝난 뒤 한 번만 시도한다. 창단식·브리핑·오프닝이 떠 있으면 물러난다.
     v151 — 미미 v148 UI 지적(오픈 금카드 시트가 결산 모달·경기 화면 위에 겹쳐 첫 클릭을 가로챔)을 고쳤다:
       ⓐ 경기 중 표식은 #app 이 아니라 **document.body** 의 .in-match 였다(예전 코드는 엉뚱한 요소를 봤다).
       ⓑ 시즌 최종전 결과서를 닫으면 200ms 뒤에 시상식/결산 시트가 열린다 — 그 **틈**에 5초 폴링이
          시트를 띄우면 결산이 덮인다. 이제 autoOpen 은 900ms 뒤 한 번 더 확인한 뒤에 연다.
       ⓒ 비서 보고 무대(body.sec-open) · 로비가 아닌 탭 · 아직 안 본 결산/시상식도 '바쁨'으로 본다. */
  function busyWhy() {
    var m = document.getElementById('modal');
    if (m && String(m.className).indexOf('on') >= 0) { return 'modal'; }
    var sec = document.getElementById('m-sec');
    if (sec && String(sec.className).indexOf('on') >= 0) { return 'sec'; }
    var op = document.getElementById('m-op');
    if (op && String(op.className).indexOf('on') >= 0) { return 'opening'; }
    var opening = document.getElementById('opening');
    if (opening && String(opening.className).indexOf('on') >= 0) { return 'opening'; }
    var splash = document.getElementById('title-splash');
    if (splash && String(splash.className).indexOf('ts-gone') < 0) { return 'splash'; }
    var bc = String((document.body && document.body.className) || '');
    if (bc.indexOf('in-match') >= 0) { return 'match'; }
    if (bc.indexOf('sec-open') >= 0) { return 'sec'; }
    var app = document.getElementById('app');
    if (app && String(app.className).indexOf('in-match') >= 0) { return 'match'; }
    try { if (DS.Match && DS.Match.running) { return 'match'; } } catch (eM) { /* 엔진 미로딩 — 무시 */ }
    var home = document.getElementById('screen-home');
    if (home && String(home.className).indexOf('on') < 0) { return 'tab'; }
    try {
      var S = DS.game.state();
      if (S && S.seasonOver && S.seasonReview && !S.seasonReview.seen) { return 'season'; }
    } catch (eS) { /* 무시 */ }
    return '';
  }
  function busy() { return !!busyWhy(); }
  var autoT = null;
  function autoOpen() {
    if (openedShown) { return; }        /* 이번 실행에서는 한 번만 */
    if (!canShow() || busy()) { return; }
    /* 결산 시트가 열리기 직전(200ms) 틈을 피해 한 박자(900ms) 뒤에 한 번 더 확인한다 */
    if (autoT) { return; }
    autoT = global.setTimeout(function () {
      autoT = null;
      if (openedShown || !canShow() || busy()) { return; }
      open(false);
    }, 900);
  }
  /* 창단식·브리핑을 마치고 로비로 나오는 시점을 놓치지 않게 5초마다 5분간 살펴본다.
     뜨고 나면(openedShown) 스스로 멈춘다. */
  function schedule() {
    var tries = 0;
    function tick() {
      tries++;
      autoOpen();
      if (openedShown || tries >= 72 || state().got) { return; }
      global.setTimeout(tick, 5000);
    }
    global.setTimeout(tick, 1400);
  }
  /* v140b — 상점에서 구단주 응원 팩을 사면(오픈 기간 뒤) 그 구단의 오픈 선물을 바로 연다.
     game.js iapApply 가 부른다. 다른 창(브리핑·창단식·경기)이 떠 있으면 잠시 뒤 다시 시도한다. */
  function tryOpenAfterPack(n) {
    n = n || 0;
    if (!canShow()) { return false; }
    /* 다른 창이 떠 있으면 잠깐 기다린다 — 무한 반복하지 않고 15번(약 18초)까지만 */
    if (busy() && n < 15) { global.setTimeout(function () { tryOpenAfterPack(n + 1); }, 1200); return false; }
    return open(false);
  }
  /* v141b — 새 세션·새 구단 초기화. 게임 초기화(resetgo)와 창단식 재시작에서 부른다.
     예전엤 openedShown 이 true 로 남고 schedule() 루프가 끝나 있어, 초기화 뒤 새 구단을 만들면
     오픈 선물이 **절대** 뜨지 않았다(호진님 제보: "첫시작때 오픈이벤트 안뜸"). */
  function resetSession() {
    openedShown = false; picked = 0; nameDirty = false;
    schedule();
    return true;
  }
  /* v141b — 창단식 직후 바로 띄우기: 200~350ms 기다렸다가 다른 창이 없으면 즉시 open.
     창단식·브리핑 오버레이·오프닝 4컷·타이틀 스플래시가 떠 있으면 조금씩 미루고,
     오래 걸리면(약 40초) 5초 폴링으로 넘긴다(둘 다 openedShown 으로 스스로 멈춘다). */
  function tryOpen(n) {
    n = n || 0;
    global.setTimeout(function () {
      if (openedShown || !canShow()) { return; }
      if (busy()) {
        if (n < 240) { tryOpen(n + 1); } else { schedule(); }
        return;
      }
      open(false);
    }, n === 0 ? 260 : 350);
    return true;
  }
  if (document.readyState === 'loading') {
    document.addEventListener('DOMContentLoaded', schedule);
  } else {
    schedule();
  }
  /* v151 — 경기 시작 감시(겹침 방지 마지막 그물) */
  watchMatchStart();

  /* ─────────── QA 훅 ─────────── */
  DS.V135 = {
    deadline: DEADLINE, cands: CANDS.slice(), spec: SPEC,
    state: state, canShow: canShow, openFor: openFor, owned: ownsOwnerPack,
    open: function () { return open(true); },
    afterPack: tryOpenAfterPack,
    /* v141b — 창단식 직후 즉시 팝업 · 게임 초기화용 세션 리셋 */
    tryOpen: tryOpen, onReset: resetSession, resetSession: resetSession,
    pick: pick, claim: claim, makeGift: makeGift, migrate: migrateOldGift,
    /* v143 — 방출 시트에서 1명을 내보낸 뒤 선물 수령을 이어간다(game.js releaseFor 가 부른다) */
    afterRelease: function () {
      if (!pendingClaim) { return false; }
      var c = pendingClaim; pendingClaim = null;
      return claim(c.nm, c.pic, false);
    },
    hasPendingClaim: function () { return !!pendingClaim; },
    /* v141e — 닫기 자동 수령(검수용) */ grantOnClose: grantOnClose, sheetOpen: sheetOpen,
    /* v151 — 겹침 방지 검수용: 지금 '바쁨'의 이유(modal · sec · opening · splash · match · tab · season) */
    busy: busy, busyWhy: busyWhy,
    posOf: function (pic) { var c = candOf(pic); return c ? c.pos : null; },
    /* 기기 기록을 지우고 다시 받을 수 있게 되돌린다(검수 전용) */
    reset: function () {
      lsSet(LS_SEEN, ''); lsSet(LS_GOT, '');
      try { global.localStorage.removeItem(LS_SEEN); global.localStorage.removeItem(LS_GOT); } catch (e) { }
      var S = DS.game.state();
      if (S) { S.openLegend = null; }
      picked = 0; nameDirty = false; openedShown = false;
      try { DS.game.save(); } catch (e2) { }
      return true;
    },
    wageOf: function (p) { return DS.wageOf(p); }
  };
  DS.game.openLegend = DS.V135;

  /* 부팅 때 한 번 — 옛 레전드 지급 선수를 금카드 스펙으로 */
  try { global.setTimeout(migrateOldGift, 900); } catch (e3) { /* 무시 */ }
})(typeof window !== 'undefined' ? window : this);
