/*! 꼬마일레븐 FC v114 — 건물 진입형 허브
   클럽 · S매치 · 이적시장 탭을 웹 대시보드식 세로 나열에서
   '2.5D 건물을 눌러 들어가는 캠퍼스' 한 화면으로 바꾼다.

   · 화면(허브)만 이 파일이 그리고, 건물 안 본문은 js/game.js 의 기존 생성기를
     DS.Zone.body(zone, key) 로 그대로 불러 쓴다 — 기능이 하나도 빠지지 않는다.
   · 건물 창은 기존 #modal(sheet) 구조 그대로라 뒤로가기(popstate) 가드가
     이미 하던 대로 '열린 창만 닫고' 탭·상태는 그대로 남는다.
   · 안쪽 시트(선수 상세 등)를 닫으면 보던 건물 창으로 되돌아온다.
   · 건물 이름·설명의 이모지는 따로 span 에 두어 번역 대상 글자만 남긴다. */
(function (global) {
  'use strict';
  var DS = global.DS;
  if (!DS) { return; }

  var IMG_V = '114';

  /* ── 탭별 건물 배치 ─────────────────────────────────────────────
     k = game.js 본문 섹션 키, img = assets/buildings/<img>.webp */
  var ZONES = {
    club: {
      ico: '🏟', title: '구단 캠퍼스',
      sub: '건물을 눌러 시설로 들어가세요',
      /* v191 — 메디컬 센터(라커룸·컨디션·처방)는 구단 사무국으로, 유소년 아카데미는 이적시장으로 옮겼다.
         클럽에는 감독실/전술연구소 · 훈련장 · 명예의 전당 · 구단 사무국 4채만 남는다. */
      rows: [['tactics', 'training'], ['hof']],
      foot: 'office',
      b: {
        tactics: { ico: '📐', n: '전술 연구소', d: '훈련 교본 · 전술 조각 전수 · 감독 스킬', img: 'bldg_tactics' },
        training: { ico: '🏋️', n: '훈련장 · 2군실', d: '특훈 · 롤 진화 · 2군 · 플레잉 코치', img: 'bldg_training' },
        hof: { ico: '🏆', n: '명예의 전당', d: '우승 컵 · 통산 기록 · 레전드', img: 'bldg_hof' },
        office: { ico: '🏛', n: '구단 사무국', d: '라커룸 시너지 · 구단 꾸미기 · 스폰서 · 구장 프레스티지 · 보유 스킨 장착', img: '' }
      }
    },
    smatch: {
      ico: '⚽', title: '스페셜 스타디움',
      sub: '경기장을 눌러 입장하세요',
      rows: [['stadium', 'arena', 'hall']],
      b: {
        stadium: { ico: '🏟️', n: '스페셜 매치 경기장', d: 'S1~S4 연습 경기 · 이용권 충전 · 월드컵', img: 'bldg_smatch_stadium' },
        arena: { ico: '🔥', n: '주간 챌린지 아레나', d: '테마 챌린지 · 챌린지 타워 · 유저 대전', img: 'bldg_smatch_arena' },
        hall: { ico: '🎖️', n: 'S매치 전적 · 배지관', d: '통산 승무패 · 7종 배지 · 대전 전적', img: 'bldg_smatch_hall' }
      }
    },
    shop: {
      ico: '💼', title: '이적 센터',
      sub: '건물을 눌러 들어가세요',
      /* v191 — 이적 협상실 + 스카우트 사무소를 '영입 · 스카우트' 한 채로 합치고,
         유소년 아카데미를 클럽에서 이곳으로 옮겨 3채(영입·스카우트 / 방출·계약 / 유소년)로 정리. */
      rows: [['nego', 'out', 'youth']],
      b: {
        nego: { ico: '🤝', n: '영입 · 스카우트', d: '영입 매물 · 밀당 협상 · 스카우트 파견', img: 'bldg_mkt_nego' },
        out: { ico: '🚪', n: '방출 · 계약 창구', d: '선수 방출 · 내놓기 · 즉시 매각', img: 'bldg_mkt_out' },
        youth: { ico: '🌱', n: '유소년 아카데미', d: '유망주 육성 · 승격 · 졸업', img: 'bldg_youth' }
      }
    }
  };
  /* 옛 서브탭 이름 → 건물 */
  var ALIAS = { team: 'office', medical: 'office', record: 'hof', campus: '', youth: 'youth' };
  var SHOP_ALIAS = { youth: 'youth', scout: 'nego', nego: 'nego', out: 'out' }; 

  /* v140 — 감춘 시스템의 건물 이름·설명은 화면에서 바꿔 단다.
     전술 연구소(훈련 교본·전술 조각)를 감추면 그 건물은 '감독실'(감독 스킬트리)로 남는다.
     베테랑 플레잉 코치를 감추면 훈련장 설명에서 그 이름을 뺀다. */
  function featOff(k) { return !!(DS.FEATURES && DS.FEATURES[k] === false); }
  function zoneFix() {
    var b = (ZONES.club && ZONES.club.b) || {};
    if (b.tactics) {
      if (featOff('tacticsLab')) { b.tactics.ico = '📐'; b.tactics.n = '감독실'; b.tactics.d = '감독 스킬트리 · 포메이션 숙련도'; }
    }
    if (b.training && featOff('morale')) { b.training.d = '특훈 · 롤 진화 · 2군실'; }
  }
  zoneFix();

  var cur = null;          /* 지금 열린 건물 {zone, k} */
  var lastSub = null;      /* 클럽 서브탭 이동 감지용 */

  function T(s, vars) {
    try { return (DS.I18N && DS.I18N.t) ? DS.I18N.t(s, vars) : s; } catch (e) { return s; }
  }
  function esc(s) {
    return String(s === undefined || s === null ? '' : s)
      .replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;').replace(/"/g, '&quot;');
  }
  function of(zone) { return ZONES[zone] || null; }
  function bldg(zone, k) { var z = of(zone); return (z && z.b[k]) || null; }
  function nm(b) { return T(b.n); }
  function ds(b) { return T(b.d); }
  function icoHTML(ico, cls) { return '<span class="' + (cls || 'cp-ico') + '">' + ico + '</span>'; }

  /* v191 — 초반 단계 해금: 잠긴 건물(이적시장의 유소년 아카데미 = 3R)은 흐리게 + 잠금 배지 */
  function isLocked(k) {
    try { return !!(DS.Zone && DS.Zone.locked && DS.Zone.locked(k)); } catch (eLk) { return false; }
  }
  function gateOk(k) {
    try { return !(DS.Zone && DS.Zone.gate && !DS.Zone.gate(k)); } catch (eGt) { return true; }
  }

  /* ── 건물 카드 한 장 ── */
  function tileHTML(zone, k, small) {
    var b = bldg(zone, k);
    if (!b) { return ''; }
    var bd = null;
    try { bd = DS.Zone && DS.Zone.badge ? DS.Zone.badge(zone, k) : null; } catch (e) { bd = null; }
    var badge = bd && bd.t ? '<span class="cp-badge ' + (bd.tone || '') + '">' + esc(bd.t) + '</span>' : '';
    var art = b.img
      ? '<span class="cp-art" style="background-image:url(\'assets/buildings/' + b.img + '.webp?v=' + IMG_V + '\')"></span>'
      : '';
    var lk = isLocked(k) ? ' cp-lock' : '';
    return '<button type="button" class="cp-b' + (small ? ' cp-sm' : '') + lk + '" data-act="hub:' + zone + ':' + k + '" data-hub="' + zone + ':' + k + '" aria-label="' + esc(nm(b)) + '">' +
      art + '<span class="cp-scrim"></span>' + badge +
      '<span class="cp-tx"><span class="cp-nm"><b>' + icoHTML(b.ico) + ' ' + esc(nm(b)) + '</b><em>' + esc(ds(b)) + '</em></span>' +
      (small ? '' : '<span class="cp-go">' + esc(T('입장 ›')) + '</span>') + '</span></button>';
  }

  function officeHTML(zone, k) {
    var b = bldg(zone, k);
    if (!b) { return ''; }
    var bd = null;
    try { bd = DS.Zone && DS.Zone.badge ? DS.Zone.badge(zone, k) : null; } catch (e) { bd = null; }
    return '<button type="button" class="cp-office" data-act="hub:' + zone + ':' + k + '" data-hub="' + zone + ':' + k + '">' +
      '<b>' + icoHTML(b.ico) + ' ' + esc(nm(b)) + '</b>' +
      '<em>' + esc(ds(b)) + '</em>' +
      (bd && bd.t ? '<span class="cp-chip ' + (bd.tone || '') + '">' + esc(bd.t) + '</span>' : '') +
      '<span class="cp-go">' + esc(T('열기 ›')) + '</span></button>';
  }

  /* ── 허브 화면 ── */
  function screenHTML(zone) {
    var z = of(zone);
    if (!z) { return ''; }
    var i, j, row, rows = '';
    for (i = 0; i < z.rows.length; i++) {
      row = z.rows[i];
      var cls = 'cp-row ' + (row.length >= 3 ? 'r2' : 'r1') + (row.length === 1 ? ' one' : '');
      var cells = '';
      /* v191 — 클럽은 4채(2+1 줄 + 사무국 바) · 이적시장은 3채 한 줄이라 작은 카드 규칙을 쓰지 않는다 */
      var small = false;
      for (j = 0; j < row.length; j++) { cells += tileHTML(zone, row[j], small); }
      rows += '<div class="' + cls + '">' + cells + '</div>';
    }
    var chips = '';
    try { chips = (DS.Zone && DS.Zone.chips) ? DS.Zone.chips(zone) : ''; } catch (e) { chips = ''; }
    var foot = z.foot ? '<div class="cp-foot">' + officeHTML(zone, z.foot) + '</div>' : '';
    return '<div class="cp-wrap" data-hubzone="' + zone + '">' +
      '<div class="cp-head"><span class="cp-hl"><b>' + icoHTML(z.ico) + ' ' + esc(T(z.title)) + '</b><em>' + esc(T(z.sub)) + '</em></span>' +
      '<span class="cp-hr">' + (chips || '') + '</span></div>' +
      rows + foot + '</div>';
  }

  /* ── 건물 열기 ── */
  function leadHTML(b) {
    if (!b) { return ''; }
    return '<div class="hb-lead">' +
      (b.img ? '<img class="cp-mini" src="assets/buildings/' + b.img + '.webp?v=' + IMG_V + '" alt="">' : '') +
      '<span class="hb-t"><b>' + icoHTML(b.ico) + ' ' + esc(nm(b)) + '</b><em>' + esc(ds(b)) + '</em></span></div>';
  }
  function bodyOf(zone, k) {
    var body = '';
    try { body = DS.Zone.body(zone, k) || ''; } catch (eBody) { body = ''; }
    return body || '<div class="tiny muted">' + esc(T('지금은 열 수 없습니다.')) + '</div>';
  }
  function sheetTitle(b) { return icoHTML(b.ico) + ' ' + esc(nm(b)); }

  function open(zone, k) {
    var b = bldg(zone, k);
    if (!b || !DS.Zone || !DS.Zone.sheet) { return false; }
    cur = { zone: zone, k: k };
    DS.Zone.sheet(sheetTitle(b), '<div class="hb-body" data-hubbody="1">' + leadHTML(b) + bodyOf(zone, k) + '</div>', 'hb-sheet');
    global.setTimeout(function () { keepScroll(); }, 0);
    return true;
  }
  /* v191 — 잠금 확인을 거쳐 건물을 연다(막히면 game.js 가 안내 토스트를 띄운다) */
  function go(zone, k) {
    if (!bldg(zone, k)) { return false; }
    if (!gateOk(k)) { return false; }
    return open(zone, k);
  }

  /* 리스트를 보던 위치가 튀지 않게 */
  var scrollMemo = {};
  function sheetBody() {
    var m = document.getElementById('modal');
    return m && m.querySelector ? m.querySelector('.sheet-body') : null;
  }
  function keepScroll() {
    var b = sheetBody();
    if (!b || !cur) { return; }
    var key = cur.zone + ':' + cur.k;
    if (typeof scrollMemo[key] === 'number') { b.scrollTop = scrollMemo[key]; }
  }
  function saveScroll() {
    var b = sheetBody();
    if (!b || !cur) { return; }
    scrollMemo[cur.zone + ':' + cur.k] = b.scrollTop;
  }

  function modalHasHub() {
    var m = document.getElementById('modal');
    return !!(m && m.querySelector && m.querySelector('[data-hubbody]'));
  }

  /* 건물 안에서 무언가를 하면(영입·특훈·회복 …) 본문을 다시 그린다.
     game.js 쪽 상태 변경 → 렌더가 끝난 뒤 한 박자 늦게 갱신한다. */
  function refresh() {
    if (!cur) { return; }
    if (!modalHasHub()) { return; }
    var z = cur.zone, k = cur.k, b = bldg(z, k);
    saveScroll();
    DS.Zone.sheet(b ? sheetTitle(b) : '', '<div class="hb-body" data-hubbody="1">' + leadHTML(b) + bodyOf(z, k) + '</div>', 'hb-sheet');
    keepScroll();
  }

  /* ── 클릭: 건물 열기 · 안쪽 시트에서 돌아오기 ── */
  function actOf(t) {
    while (t && t !== document && !(t.getAttribute && (t.getAttribute('data-act') || t.getAttribute('data-hub')))) {
      t = t.parentNode;
    }
    return t && t.getAttribute ? t : null;
  }
  document.addEventListener('click', function (e) {
    var t = actOf(e.target);
    if (!t) { return; }
    var hub = t.getAttribute('data-hub');
    if (hub) {
      var p = String(hub).split(':');
      if (go(p[0], p[1])) {
        /* game.js 쪽 탭 액션으로 새지 않게 */
        e.preventDefault();
        e.stopPropagation();
      }
      return;
    }
    var act = t.getAttribute('data-act');
    if (act === 'closemodal') {
      if (modalHasHub()) { cur = null; return; }         /* 건물 창 자체를 닫음 */
      if (cur) {                                          /* 안쪽 시트만 닫힘 → 건물로 복귀 */
        var back = cur;
        global.setTimeout(function () { open(back.zone, back.k); }, 30);
      }
      return;
    }
    /* 건물 안에서 실행한 액션 → 한 박자 뒤 본문 갱신(상태·배지 최신화) */
    if (cur && modalHasHub()) {
      global.setTimeout(function () {
        var m = document.getElementById('modal');
        if (!m || String(m.className).indexOf('on') < 0) { cur = null; return; }  /* 액션이 창을 닫았으면 정리 */
        if (modalHasHub()) { refresh(); }
        /* 안쪽 시트(선수 상세 등)가 열렸으면 cur 를 남긴다 — 닫으면 그 건물로 돌아온다 */
      }, 90);
    }
  }, true);

  /* 뒤로가기로 창이 닫히면 상태만 정리한다(닫는 일은 game.js popstate 가드가 한다) */
  global.addEventListener('popstate', function () {
    global.setTimeout(function () {
      if (!modalHasHub()) { cur = null; }
    }, 0);
  });

  /* ── game.js 가 부르는 진입점 ── */
  DS.Hub = {
    on: function (zone) { return !!of(zone); },
    open: open,
    /* v191 — 잠금 확인을 거쳐 건물을 여는 진입점(lobbygo·비서 이동에서 직접 호출) */
    go: go,
    clubScreen: function () { return screenHTML('club'); },
    smatchScreen: function () { return screenHTML('smatch'); },
    shopScreen: function () { return screenHTML('shop'); },
    /* 서브탭(lobby 타일·비서·가이드의 '유소년/기록' 이동)이 바뀌면 그 건물을 바로 연다.
       v191 — 유소년 아카데미가 클럽 → 이적시장으로 옮겨져 shop 도 같은 방식으로 받는다. */
    afterScreen: function (zone) {
      if (zone !== 'club' && zone !== 'shop') { return; }
      var sub = '';
      try { sub = (DS.Zone && DS.Zone.clubSub) ? DS.Zone.clubSub() : ''; } catch (e) { sub = ''; }
      if (lastSub === null) { lastSub = sub; return; }
      if (sub === lastSub) { return; }
      lastSub = sub;
      if (zone === 'club') {
        var k = ALIAS[sub] || sub;
        if (k && bldg('club', k)) { go('club', k); }
      } else {
        var ks = SHOP_ALIAS[sub] || sub;
        if (ks && bldg('shop', ks)) { go('shop', ks); }
      }
    },
    key: function () { return cur ? (cur.zone + ':' + cur.k) : ''; },
    close: function () { cur = null; if (DS.Zone && DS.Zone.close) { DS.Zone.close(); } }
  };
})(window);
