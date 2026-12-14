/*! 꼬마일레븐 FC v142 — 📬 우편함 · 공지 탭.
 *
 *   호진님 요청: “메일함을 새로 만들어서 주는건 어때?” + “공지탭도”
 *     · 오픈 이벤트 선물(금카드)·점검 보상·시즌 보상·이벤트 안내를 **닫기 실수로 놓치지 않게**
 *       상용 게임처럼 한 곳에서 확인·수령한다.
 *
 *   구조 (앞으로 운영 보상을 쉽게 얹기 위한 자리)
 *     ① 우편 = **세이브에서 계산되는 것**(오픈 선물) + **저장되는 것**(S.mail.custom: 운영 보상) 두 갈래.
 *        · 오픈 선물은 v135 의 상태(S.openLegend.got)를 그대로 읽는다 — 우편함이 따로 지급하지 않으므로
 *          중복 지급이 생길 수 없다(이미 받은 구단은 '수령 완료'로만 보인다).
 *        · 운영 보상은 DS.Mail.add({ id, title, from, lines, reward:{type:'money'|'gift', n}, ... }) 한 줄로 추가한다.
 *     ② 읽음/수령 기록은 **S.mail.read · S.mail.claimed**(세이브 안)에만 남긴다. 구단을 초기화하면 함께 사라진다.
 *     ③ 상단 바 [우편함] 칩의 빨간 배지 = 받지 않은 우편 + 읽지 않은 우편·공지.
 *     ④ 모달은 #modal 을 그대로 쓴다 — 안드로이드 뒤로가기(popstate)가 closeModal 로 닫아 주는 기존 규칙을 따른다.
 *
 *   v142 — 이 파일 하나로 붙는다(game.js 는 상단 바 칩 한 줄만 추가). game.js 1.2MB 를 건드리지 않기 위해
 *           v135.js 와 같은 방식(공개 훅 DS.game.state/save/renderAll/toast/closeModal)만 쓴다.
 */
(function (global) {
  'use strict';
  var DS = global.DS || (global.DS = {});
  if (!DS.game) { return; }

  /* ─────────── 작은 도구 ─────────── */
  function T(s, vars) { return (DS.I18N && DS.I18N.t) ? DS.I18N.t(s, vars) : s; }
  function toast(msg) { try { DS.game.toast(msg); } catch (e) { /* 무시 */ } }
  function esc(s) {
    return String(s == null ? '' : s).replace(/[&<>"']/g, function (c) {
      return { '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c];
    });
  }
  function S() { try { return DS.game.state(); } catch (e) { return null; } }
  function today() {
    var d = new Date();
    function p(n) { return n < 10 ? '0' + n : String(n); }
    return d.getFullYear() + '.' + p(d.getMonth() + 1) + '.' + p(d.getDate());
  }

  /* ─────────── 세이브(읽음 · 수령 · 운영 보상) ─────────── */
  function store() {
    var s = S();
    if (!s) { return null; }
    if (!s.mail || typeof s.mail !== 'object') { s.mail = {}; }
    var m = s.mail;
    if (!m.read || typeof m.read !== 'object') { m.read = {}; }
    if (!m.claimed || typeof m.claimed !== 'object') { m.claimed = {}; }
    if (!m.custom || typeof m.custom !== 'object') { m.custom = {}; }
    return m;
  }
  function isRead(id) { var m = store(); return !!(m && m.read[id]); }
  function markRead(id) { var m = store(); if (m && id) { m.read[id] = 1; } }
  function isClaimed(id) { var m = store(); return !!(m && m.claimed[id]); }

  /* 창단식(구단명·감독·드래프트)을 마친 구단인가 — v135 와 같은 판정 */
  function founded() {
    try {
      var x = DS.game.secretary.state();
      if (x && x.found === true) { return true; }
    } catch (e1) { /* 무시 */ }
    try { return !!(DS.game.secretary && DS.game.secretary.found && DS.game.secretary.found.club()); } catch (e2) { return false; }
  }
  function giftSt() { try { return DS.V135 ? DS.V135.state() : null; } catch (e) { return null; } }
  function giftOpenFor() { try { return DS.V135 ? DS.V135.openFor() : ''; } catch (e) { return ''; } }

  /* ─────────── 공지 ───────────
     정적 목록이다(세이브와 무관). 새 소식은 맨 위에 한 덩이 더하면 되고,
     읽음 여부만 S.mail.read['n:'+id] 에 남긴다. */
  var NOTICES = [
    {
      id: 'v175-shop', date: '2026.12.14', tag: '업데이트',
      title: '👩‍👩‍👧 비서 13명 가격 통일 · 입문 팩 · 13명 번들',
      lines: [
        '스페셜 비서 13명 가격을 모두 2,200원으로 통일했습니다(이전 1,900원 · 신규 2명 2,500원).',
        '13명 전원 번들 19,900원 — 한 명씩 사는 28,600원보다 약 30% 쌉니다. 사면 비서실 잠금이 모두 열립니다.',
        '첫 구매 입문 팩 900원(계정당 1회) — 금화 5,000 + 컨디션 드링크 3장. 구단 상점에서 확인하세요.'
      ]
    },
    {
      id: 'v142-mail', date: '2026.12.10', tag: '업데이트',
      title: '📬 우편함과 공지가 열렸습니다',
      lines: [
        '선물과 보상이 이제 우편함으로 도착합니다. 닫기 실수로 놓쳐도 우편함에서 다시 받을 수 있어요.',
        '[받기]로 하나씩, [모두 받기]로 한 번에 받을 수 있습니다. 오픈 기념 금카드 선물도 우편함에서 영입합니다.',
        '공지 탭에는 업데이트 소식과 이벤트 안내를 모아 두었습니다. 상단 바 [우편함] 버튼의 빨간 배지로 새 소식을 알려 드려요.'
      ]
    },
    {
      id: 'open-gift', date: '2026.12.10', tag: '이벤트',
      title: '🎁 정식 오픈 기념 · 금카드 선물',
      lines: [
        '구단마다 한 번, 금카드 선수 1명(OVR 69 · 잠재 89 · 20세)을 영입할 수 있습니다. 주급은 0원 명예 계약입니다.',
        '수비수 2명 · 미드필더 3명 중 마음에 드는 포지션과 얼굴을 고르고 이름을 정해 주세요.',
        '2027년 1월 10일 23:59까지이며, 기간이 지나면 구단주 응원 팩을 보유한 구단이 이 혜택을 받습니다.'
      ]
    },
    {
      id: 'v141e-pitch', date: '2026.12.10', tag: '업데이트',
      title: '⚽ 경기장과 전술판을 다듬었습니다',
      lines: [
        '기본(평면) 뷰에서 골키퍼가 골문 앞에 정확히 서고, 골이 들어간 공도 골망 안으로 들어갑니다.',
        '창단할 때 감독을 고르는 창의 안내를 "구단주님, 우리 팀을 이끌 초대 감독을 골라 주세요"로 다듬었습니다.',
        '마이팀 전술판은 가로로 돌아가며 ALL · CAP 배지와 이름표가 흰 선 안에 들어옵니다.'
      ]
    },
    {
      id: 'v141-staff', date: '2026.12.10', tag: '업데이트',
      title: '👩‍💼 새 비서 2명과 8가지 특별 장면',
      lines: [
        '후생·멘탈 매니저 김다정, 수석 협상 실장 차유나가 스페셜 비서로 합류했습니다. 각 전신 5컷입니다.',
        '이적 협상 · 오피셜 입단 · 리그 우승 · 재계약 · 빅매치 · 월드컵 · 클럽 월드컵 · 감독 진급 8개 장면에 일러스트를 넣었습니다.'
      ]
    }
  ];
  function noticeRead(id) { return isRead('n:' + id); }
  function noticeList() {
    var out = [], i;
    for (i = 0; i < NOTICES.length; i++) {
      var n = NOTICES[i];
      out.push({ id: n.id, date: n.date, tag: n.tag, title: n.title, lines: n.lines, read: noticeRead(n.id) });
    }
    return out;
  }

  /* ─────────── 우편 목록 ─────────── */
  /* 한 통의 우편 = { id, ic, from, title, tag, lines[], reward?, expire?, claim?, done, read } */
  function mailList() {
    var out = [], m = store(), g = giftSt(), open = giftOpenFor(), k;

    /* ① 창단 축하 안내(보상 없음) — 창단을 마친 구단에 자동 도착 */
    if (founded()) {
      out.push({
        id: 'welcome', ic: '🏟', from: '구단 사무국', tag: '축하', date: '2026.12.10',
        title: '새 구단 창단을 축하합니다',
        lines: [
          '감독님, 창단을 진심으로 축하드립니다. 이제 선물과 보상은 모두 우편함으로 도착합니다.',
          '닫기 실수로 놓친 우편도 여기서 다시 받을 수 있어요. 상단 바 [우편함] 버튼의 빨간 배지는 새 소식입니다.'
        ],
        done: true, read: isRead('welcome')
      });
    }

    /* ② 정식 오픈 기념 금카드 선물(v135 연동) — 창단하면 자동 도착, 지급은 v135 가 한다 */
    if (open || (g && g.got)) {
      var got = !!(g && g.got);
      var nm = (g && g.name) ? g.name : '';
      out.push({
        id: 'open-gift', ic: '🎁', from: '구단 사무국', tag: '이벤트', date: '2026.12.10',
        title: '정식 오픈 기념 · 금카드 선물',
        reward: '금카드 1명',
        expire: open === 'pack' ? '구단주 응원 팩 혜택 · 기간 제한 없음'
          : (open === 'period' ? '2027년 1월 10일 23:59까지' : ''),
        claim: !got,
        done: got,
        vars: { name: nm || '오픈 스페셜' },
        lines: got
          ? ['{name} 님 영입 완료 — 주급 0원 명예 계약으로 1군에 있습니다.',
             '오픈 기념 선물은 구단마다 한 번입니다. 이미 받은 구단에는 다시 지급되지 않습니다.']
          : ['수비수·미드필더 5명 중 마음에 드는 포지션과 얼굴의 선수를 골라 1군에 영입하세요.',
             '[받기]를 누르면 선수 선택 창이 열립니다. 주급 0원 명예 계약이라 구단 운영비가 늘지 않습니다.'],
        read: isRead('open-gift')
      });
    }

    /* ③ v142 업데이트 안내(보상 없음) */
    out.push({
      id: 'v142-note', ic: '📬', from: '운영팀', tag: '안내', date: '2026.12.10',
      title: '우편함과 공지를 새로 열었습니다',
      lines: [
        '선물 · 점검 보상 · 이벤트 보상을 우편함에서 한 번에 받을 수 있습니다.',
        '공지 탭에서는 업데이트 소식과 이벤트 안내를 볼 수 있어요. 궁금한 점은 언제든 [공지]를 열어 확인해 주세요.'
      ],
      done: true, read: isRead('v142-note')
    });

    /* ④ 운영 보상(DS.Mail.add 로 쌓이는 우편) */
    if (m && m.custom) {
      for (k in m.custom) {
        if (!m.custom.hasOwnProperty(k)) { continue; }
        var c = m.custom[k] || {};
        var rw = c.reward || null;
        var claimed = isClaimed(k);
        out.push({
          id: k, ic: c.ic || '🎁', from: c.from || '운영팀', tag: c.tag || '보상', date: c.date || today(),
          title: c.title || '운영 보상', lines: (c.lines && c.lines.length) ? c.lines : [c.body || ''],
          reward: rewardText(rw), expire: c.expire || '', claim: !!(rw && !claimed), done: !rw || claimed,
          canGrant: !!(rw && !claimed), rewardDef: rw, read: isRead(k), custom: true
        });
      }
    }

    /* 받을 것이 위로 — 그다음 최신순(목록 자체가 최신이 위) */
    out.sort(function (a, b) {
      var ca = a.claim ? 0 : 1, cb = b.claim ? 0 : 1;
      if (ca !== cb) { return ca - cb; }
      return 0;
    });
    return out;
  }
  function rewardText(rw) {
    if (!rw) { return ''; }
    if (rw.type === 'money') { return T('금화 {n}', { n: rw.n || 0 }); }
    if (rw.type === 'gift') { return T('선물 1개'); }
    return '';
  }
  function claimableCount() {
    var list = mailList(), i, n = 0;
    for (i = 0; i < list.length; i++) { if (list[i].claim) { n += 1; } }
    return n;
  }
  /* v176 ⑨ — 배지와 시트의 숫자가 왜 다른지 한 곳에서 맞춘다.
     배지 = 받을 우편(claim) + 안 읽은 우편(read=false) + 안 읽은 공지.
     시트는 앞의 두 수를 함께 보여 주어 합이 배지와 같아지게 했다. */
  function unreadMailCount() {
    var list = mailList(), i, n = 0;
    for (i = 0; i < list.length; i++) { if (!list[i].claim && !list[i].read) { n += 1; } }
    return n;
  }
  function mailFlagCount() {
    var list = mailList(), i, n = 0;
    for (i = 0; i < list.length; i++) { if (list[i].claim || !list[i].read) { n += 1; } }
    return n;
  }
  function noticeUnreadCount() {
    var l = noticeList(), i, n = 0;
    for (i = 0; i < l.length; i++) { if (!l[i].read) { n += 1; } }
    return n;
  }

  /* ─────────── 배지 ───────────
     받지 않은 우편 + 읽지 않은 우편 + 읽지 않은 공지 */
  function badge() {
    return mailFlagCount() + noticeUnreadCount();
  }
  function paintBadge() {
    var chip = document.querySelector('#topbar .tb-mail');
    if (!chip) { return 0; }
    var b = chip.querySelector('.tb-gb');
    var n = badge();
    if (b) {
      var txt = n > 99 ? '99+' : String(n);
      if (b.textContent !== txt) { b.textContent = txt; }
      var cls = 'tb-gb' + (n ? '' : ' hide');
      if (b.className !== cls) { b.className = cls; }
    }
    return n;
  }

  /* ─────────── 모달 ─────────── */
  var VIEW = { tab: 'mail', openId: '' };

  function rowHTML(d) {          /* 우편 한 통 */
    var open = VIEW.openId === d.id;
    var lines = [], i;
    var max = open ? d.lines.length : 1;
    for (i = 0; i < max; i++) { lines.push('<p class="mb-line">' + esc(T(d.lines[i], d.vars)) + '</p>'); }
    var right = '';
    if (d.claim) {
      right = '<button class="btn primary sm mb-claim" data-act="mbclaim" data-id="' + esc(d.id) + '">' + T('받기') + '</button>';
    } else if (d.done && d.reward) {
      right = '<span class="mb-done">✓ ' + T('수령 완료') + '</span>';
    }
    var foot = '';
    if (d.reward) { foot += '<span class="mb-rw">🎁 ' + esc(T(d.reward)) + '</span>'; }
    if (d.expire) { foot += '<span class="mb-exp">' + esc(T(d.expire)) + '</span>'; }
    return '<article class="mb-row' + (d.claim ? ' claimable' : '') + (open ? ' open' : '') +
      '" data-act="mbox" data-id="' + esc(d.id) + '" role="button" tabindex="0">' +
      '<span class="mb-ic">' + d.ic + '</span>' +
      '<div class="mb-main">' +
      '<div class="mb-ttl"><b>' + esc(T(d.title)) + '</b>' +
      '<em class="mb-tag">' + esc(T(d.tag)) + '</em></div>' +
      '<div class="mb-meta"><span>' + esc(T('보낸이')) + ' ' + esc(T(d.from)) + '</span><i>·</i><span>' + esc(d.date) + '</span></div>' +
      lines.join('') +
      (foot ? '<div class="mb-foot">' + foot + '</div>' : '') +
      '</div>' + (right ? '<div class="mb-right">' + right + '</div>' : '') +
      '</article>';
  }
  function mailBodyHTML() {
    var list = mailList(), i, rows = '', n = claimableCount(), um = unreadMailCount(), un = noticeUnreadCount();
    for (i = 0; i < list.length; i++) { rows += rowHTML(list[i]); }
    /* v176 ⑨ — '받지 않은 우편 1통'만 적혀 배지(8)와 달라 보였다. 두 수를 나란히 적고 합계를 명시 */
    var sum = (n || um || un)
      ? esc(T('📮 받을 우편 {n}통 · 안 읽은 소식 {u}건', { n: n, u: um + un }))
      : esc(T('✉️ 받을 우편이 없습니다'));
    return '<div class="mb-bar">' +
      '<span class="mb-sum" title="' + esc(T('상단 배지 = 받을 우편 + 안 읽은 소식')) + '">' + sum +
      ((n || um || un) ? '<i class="mb-total">' + esc(T('배지 {t}', { t: n + um + un })) + '</i>' : '') + '</span>' +
      '<button class="btn sm mb-all' + (n ? ' primary' : '') + '" data-act="mball"' + (n ? '' : ' disabled') + '>' + T('모두 받기') + '</button>' +
      '</div><div class="mb-list">' + rows + '</div>';
  }
  function noticeBodyHTML() {
    var list = noticeList(), i, h = '';
    for (i = 0; i < list.length; i++) {
      var d = list[i], open = VIEW.openId === ('n:' + d.id), lines = [], j;
      var max = open ? d.lines.length : 1;
      for (j = 0; j < max; j++) { lines.push('<p>' + esc(T(d.lines[j])) + '</p>'); }
      h += '<article class="mb-doc' + (open ? ' open' : '') + '" data-act="mbdoc" data-id="' + esc(d.id) + '" role="button" tabindex="0">' +
        '<div class="mb-doc-head"><em class="mb-tag">' + esc(T(d.tag)) + '</em>' +
        '<b>' + esc(T(d.title)) + '</b><span class="mb-date">' + esc(d.date) + '</span></div>' +
        '<div class="mb-doc-body">' + lines.join('') + '</div>' +
        '<span class="mb-more">' + (open ? T('접기') : T('더 보기')) + '</span></article>';
    }
    return '<div class="mb-list docs">' + (h || '<div class="mb-empty">' + T('공지가 없습니다') + '</div>') + '</div>';
  }
  function sheetHTML() {
    var tab = VIEW.tab;
    var n = claimableCount();
    return '<div class="sheet mb-sheet">' +
      '<div class="sheet-head mb-head">' +
      '<div class="mb-tabs">' +
      '<button class="mb-tab' + (tab === 'mail' ? ' on' : '') + '" data-act="mbtab" data-t="mail">' +
      '<i>📬</i><span>' + T('우편함') + '</span>' + (n ? '<b class="mb-n">' + n + '</b>' : '') + '</button>' +
      '<button class="mb-tab' + (tab === 'notice' ? ' on' : '') + '" data-act="mbtab" data-t="notice">' +
      '<i>📢</i><span>' + T('공지') + '</span>' + (noticeUnread() ? '<b class="mb-dot"></b>' : '') + '</button>' +
      '</div>' +
      '<button class="x" data-act="closemodal">' + T('닫기 ✕') + '</button>' +
      '</div>' +
      '<div class="sheet-body mb-body">' + (tab === 'mail' ? mailBodyHTML() : noticeBodyHTML()) + '</div>' +
      '</div>';
  }
  function noticeUnread() {
    var l = noticeList(), i;
    for (i = 0; i < l.length; i++) { if (!l[i].read) { return true; } }
    return false;
  }
  function paint() {
    var m = document.getElementById('modal');
    if (!m) { return false; }
    m.className = 'on';
    m.innerHTML = sheetHTML();
    m.scrollTop = 0;
    return true;
  }
  function markTabRead() {
    var i, list;
    if (VIEW.tab === 'mail') {
      list = mailList();
      for (i = 0; i < list.length; i++) { markRead(list[i].id); }
    } else {
      list = noticeList();
      for (i = 0; i < list.length; i++) { markRead('n:' + list[i].id); }
    }
    try { DS.game.save(); } catch (e) { /* 무시 */ }
  }
  function open(tab) {
    if (tab === 'mail' || tab === 'notice') { VIEW.tab = tab; }
    VIEW.openId = '';
    if (!paint()) { return false; }
    markTabRead();
    paintBadge();
    return true;
  }
  function closeMail() {
    try { DS.game.closeModal(); } catch (e) { /* 무시 */ }
    paintBadge();
  }

  /* ─────────── 수령 ─────────── */
  function findMail(id) {
    var list = mailList(), i;
    for (i = 0; i < list.length; i++) { if (list[i].id === id) { return list[i]; } }
    return null;
  }
  function grantMoney(d) {
    var s = S(), m = store();
    if (!s || !m || !d || !d.rewardDef) { return false; }
    if (d.rewardDef.type !== 'money') { return false; }
    if (m.claimed[d.id]) { return false; }
    var n = Math.max(0, Math.round(Number(d.rewardDef.n) || 0));
    s.money = (Number(s.money) || 0) + n;
    m.claimed[d.id] = 1;
    try { DS.game.save(); } catch (e) { /* 무시 */ }
    toast(T('우편에서 {n} 금화를 받았습니다', { n: n }));
    try { DS.game.renderAll(); } catch (e2) { /* 무시 */ }
    return true;
  }
  function claim(id) {
    var d = findMail(id);
    if (!d) { return false; }
    if (!d.claim) { toast(T('이미 받았습니다')); return false; }
    /* 오픈 선물 — v135 의 선택 시트를 그대로 연다(지급·중복 차단은 v135 가 한다) */
    if (d.id === 'open-gift') {
      closeMail();
      var ok = false;
      try { ok = !!(DS.V135 && DS.V135.open && DS.V135.open()); } catch (e) { ok = false; }
      if (!ok) { toast(T('선물을 열 수 없습니다')); }
      return ok;
    }
    if (d.rewardDef && d.rewardDef.type === 'money') {
      var g = grantMoney(d);
      if (g && VIEW.tab === 'mail') { paint(); }
      paintBadge();
      return g;
    }
    return false;
  }
  function claimAll() {
    var list = mailList(), i, d, gift = null, n = 0;
    for (i = 0; i < list.length; i++) {
      d = list[i];
      if (!d.claim) { continue; }
      if (d.id === 'open-gift') { gift = d; continue; }
      if (d.rewardDef && d.rewardDef.type === 'money' && grantMoney(d)) { n += 1; }
    }
    if (gift) {
      closeMail();
      var ok = false;
      try { ok = !!(DS.V135 && DS.V135.open && DS.V135.open()); } catch (e) { ok = false; }
      if (ok) { return n + 1; }
    }
    if (!n) { toast(T('받을 우편이 없습니다')); paintBadge(); return 0; }
    toast(T('우편 {n}통을 모두 받았습니다', { n: n }));
    paint();
    paintBadge();
    return n;
  }

  /* ─────────── 공개 훅 ─────────── */
  /* 운영 보상 우편 추가 — reward 는 { type:'money', n:1000 } 형태만 지급한다(그 밖의 형식은 안내 우편으로 둔다) */
  function add(def) {
    var m = store();
    if (!m || !def || !def.id) { return false; }
    var rw = def.reward && def.reward.type === 'money' ? def.reward : null;
    m.custom[def.id] = {
      id: def.id, ic: def.ic || '🎁', from: def.from || '운영팀', tag: def.tag || '보상',
      date: def.date || today(), title: def.title || '운영 보상',
      lines: def.lines || (def.body ? [def.body] : ['운영 보상이 도착했습니다.']),
      reward: rw, expire: def.expire || ''
    };
    delete m.claimed[def.id];
    delete m.read[def.id];
    try { DS.game.save(); } catch (e) { /* 무시 */ }
    paintBadge();
    return true;
  }

  DS.Mail = {
    open: open, close: closeMail, badge: badge, paint: paintBadge,
    mails: mailList, notices: noticeList, claim: claim, claimAll: claimAll, add: add,
    claimedCount: claimableCount,
    /* 검수용 */
    qa: {
      tab: function () { return VIEW.tab; },
      open: function (t) { return open(t || 'mail'); },
      add: add,
      reset: function () { var s = S(); if (s) { s.mail = null; } try { DS.game.save(); } catch (e) { } paintBadge(); return true; },
      state: function () { var m = store(); return m ? { read: Object.keys(m.read).length, claimed: Object.keys(m.claimed).length, custom: Object.keys(m.custom).length } : null; }
    }
  };

  /* ─────────── 클릭 ─────────── */
  document.addEventListener('click', function (e) {
    var t = e.target;
    while (t && t !== document && !(t.getAttribute && t.getAttribute('data-act'))) { t = t.parentNode; }
    if (!t || t === document || !t.getAttribute) { return; }
    var act = t.getAttribute('data-act'), id;
    if (act === 'mailbox') {
      e.preventDefault(); e.stopPropagation();
      open(VIEW.tab);
      return;
    }
    if (act === 'mbtab') {
      e.preventDefault(); e.stopPropagation();
      VIEW.tab = t.getAttribute('data-t') === 'notice' ? 'notice' : 'mail';
      VIEW.openId = '';
      paint();
      markTabRead();
      paintBadge();
      return;
    }
    if (act === 'mbox') {
      e.preventDefault(); e.stopPropagation();
      id = t.getAttribute('data-id');
      VIEW.openId = VIEW.openId === id ? '' : id;
      if (VIEW.openId) { markRead(id); }
      paint();
      paintBadge();
      return;
    }
    if (act === 'mbdoc') {
      e.preventDefault(); e.stopPropagation();
      id = 'n:' + t.getAttribute('data-id');
      VIEW.openId = VIEW.openId === id ? '' : id;
      paint();
      return;
    }
    if (act === 'mbclaim') {
      e.preventDefault(); e.stopPropagation();
      claim(t.getAttribute('data-id'));
      return;
    }
    if (act === 'mball') {
      e.preventDefault(); e.stopPropagation();
      claimAll();
      return;
    }
  }, true);

  /* ─────────── 부팅 ───────────
     game.js 첫 renderHeader 는 이 파일보다 먼저 돌 수 있으므로 배지를 한 번 다시 칠하고,
     상단 바가 다시 그려질 때마다(innerHTML 교체) 배지 숫자를 맞춘다. */
  function boot() {
    paintBadge();
    var bar = document.getElementById('topbar');
    if (bar && global.MutationObserver) {
      try {
        var mo = new MutationObserver(function () { paintBadge(); });
        mo.observe(bar, { childList: true });
      } catch (e) { /* 무시 */ }
    }
  }
  if (document.readyState === 'loading') {
    document.addEventListener('DOMContentLoaded', function () { global.setTimeout(boot, 500); });
  } else {
    global.setTimeout(boot, 500);
  }

  /* 창단식·초기화 뒤에도 배지가 새 상태를 따라가게 — v135 가 세션을 다시 시작하는 시점에 맞춘다 */
  try {
    var _onReset = DS.V135 && DS.V135.onReset;
    if (_onReset && !_onReset.__v142) {
      var wrapped = function () { var r = _onReset.apply(null, arguments); global.setTimeout(paintBadge, 60); return r; };
      wrapped.__v142 = 1;
      DS.V135.onReset = wrapped;
    }
  } catch (e) { /* 무시 */ }
})(typeof window !== 'undefined' ? window : this);
