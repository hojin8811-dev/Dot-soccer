/*! 꼬마일레븐 FC v108 — 다국어(i18n) 엔진.
    7개 언어: ko(기본) · en · ja · zh-TW · vi · es · pt.

    이 게임은 화면을 모두 JS(innerHTML)로 그리므로, 번역은 두 겹으로 처리한다.
      ① 사전(js/i18n-dict.js): 한국어 원문 → 각 언어. 화면에 그대로 찍히는 문구.
      ② 패턴(PATT): 숫자·이름이 끼는 동적 문장을 정규식으로 받아 옮긴다.
      ③ 세그먼트: "시즌 1 · 2부 · 1/38R" 처럼 ' · ' 로 이어진 조각을 하나씩 옮긴다.
      ④ 폴백: 사전에 없는 고유명사(선수·구단 이름)는 로마자 표기로 바꾼다.
    MutationObserver 가 새로 그려지는 DOM 을 따라가며 글자·placeholder·title·aria-label 을 번역한다.

    로드 순서: data.js → i18n.js → i18n-dict.js → pvp.js → v108.js → v107.js → match.js → game.js */
(function (global) {
  'use strict';

  var DS = global.DS || (global.DS = {});
  var IA = DS.I18N = {};
  var LS_KEY = 'dot-soccer-lang';
  var HANGUL = /[\uac00-\ud7a3]/;
  var HANGUL_G = /[\uac00-\ud7a3]+/g;

  IA.LANGS = [
    { k: 'ko',    label: '한국어',      native: '한국어',        flag: '🇰🇷' },
    { k: 'en',    label: 'English',    native: 'English',      flag: '🇺🇸' },
    { k: 'ja',    label: '日本語',      native: '日本語',        flag: '🇯🇵' },
    { k: 'zh-TW', label: '繁體中文',    native: '繁體中文',      flag: '🇹🇼' },
    { k: 'vi',    label: 'Tiếng Việt', native: 'Tiếng Việt',   flag: '🇻🇳' },
    { k: 'es',    label: 'Español',    native: 'Español',      flag: '🇪🇸' },
    { k: 'pt',    label: 'Português',  native: 'Português',    flag: '🇧🇷' }
  ];
  IA.lang = 'ko';
  IA.DICT = IA.DICT || {};     /* i18n-dict.js 가 채운다: DICT.en = {'한국어': 'English', …} */
  IA.PATT = IA.PATT || {};     /* i18n-dict.js 가 채운다: PATT.en = [[/^…$/, '…{0}…'], …] */
  IA.misses = {};              /* 검수용 — 사전·패턴에 없어 로마자로 넘긴 문장(번역 보강 대상) */
  var LISTEN = [];

  /* ───────────────────────── 언어 코드 정규화 ───────────────────────── */
  IA.normalize = function (tag) {
    var t = String(tag || '').toLowerCase().replace('_', '-');
    if (!t) { return ''; }
    if (t.indexOf('ko') === 0) { return 'ko'; }
    if (t.indexOf('ja') === 0) { return 'ja'; }
    if (t.indexOf('vi') === 0) { return 'vi'; }
    if (t.indexOf('es') === 0) { return 'es'; }
    if (t.indexOf('pt') === 0) { return 'pt'; }
    if (t.indexOf('en') === 0) { return 'en'; }
    /* zh-Hant / zh-TW / zh-HK / zh-MO → 번체. 그 밖의 중국어도 이 게임은 번체 하나만 쓴다. */
    if (t.indexOf('zh') === 0) { return 'zh-TW'; }
    return '';
  };

  IA.detect = function () {
    var nav = global.navigator || {};
    var list = nav.languages && nav.languages.length ? nav.languages : [nav.language || ''];
    var i, k;
    for (i = 0; i < list.length; i++) {
      k = IA.normalize(list[i]);
      if (k) { return k; }
    }
    return 'en';
  };

  IA.saved = function () {
    try { return global.localStorage.getItem(LS_KEY) || ''; } catch (e) { return ''; }
  };

  /* 첫 실행(저장된 언어 없음)에서 ?lang= → navigator 순서로 정한다. */
  IA.initial = function () {
    var q = '';
    try {
      var m = /[?&]lang=([^&#]+)/.exec(global.location.search || '');
      if (m) { q = IA.normalize(decodeURIComponent(m[1])); }
    } catch (e) { q = ''; }
    if (q) { return { k: q, auto: false }; }
    var s = IA.saved();
    if (s && IA.normalize(s)) { return { k: IA.normalize(s), auto: false }; }
    return { k: IA.detect(), auto: true };
  };

  /* ───────────────────────── 한글 로마자 표기 ─────────────────────────
     사전에 없는 고유명사(선수 이름·구단 이름)를 영어/일본어/베트남어 화면에서도 읽을 수 있게.
     성은 관용 표기(김 Kim, 이 Lee …), 이름은 음절 단위 표기. */
  var SURNAME_RM = {
    '김': 'Kim', '이': 'Lee', '박': 'Park', '최': 'Choi', '정': 'Jung', '강': 'Kang',
    '조': 'Cho', '윤': 'Yoon', '장': 'Jang', '임': 'Lim', '한': 'Han', '오': 'Oh',
    '서': 'Seo', '신': 'Shin', '권': 'Kwon', '황': 'Hwang', '안': 'Ahn', '송': 'Song',
    '전': 'Jeon', '홍': 'Hong', '유': 'Yoo', '고': 'Ko', '문': 'Moon', '양': 'Yang',
    '손': 'Son', '배': 'Bae', '백': 'Baek', '허': 'Heo', '남': 'Nam', '심': 'Shim',
    '노': 'Noh', '하': 'Ha', '곽': 'Kwak', '성': 'Sung', '차': 'Cha', '주': 'Joo',
    '우': 'Woo', '구': 'Koo', '민': 'Min', '류': 'Ryu', '나': 'Na', '진': 'Jin',
    '지': 'Ji', '엄': 'Eom', '채': 'Chae', '원': 'Won', '천': 'Cheon', '방': 'Bang',
    '공': 'Gong', '현': 'Hyun', '함': 'Ham', '변': 'Byun', '염': 'Yeom', '여': 'Yeo',
    '추': 'Chu', '도': 'Do', '석': 'Seok', '선': 'Sun', '설': 'Seol', '마': 'Ma',
    '길': 'Gil', '연': 'Yeon', '위': 'Wi', '표': 'Pyo', '명': 'Myung', '기': 'Ki',
    '반': 'Ban', '왕': 'Wang', '금': 'Keum', '옥': 'Ok', '육': 'Yook', '인': 'In',
    '맹': 'Maeng', '제': 'Je', '모': 'Mo', '탁': 'Tak', '국': 'Kook', '어': 'Eo',
    '은': 'Eun', '편': 'Pyun', '용': 'Yong', '예': 'Ye', '경': 'Kyung', '봉': 'Bong',
    '사': 'Sa', '부': 'Boo', '황보': 'Hwangbo', '제갈': 'Jegal', '남궁': 'Namgung',
    '선우': 'Sunwoo', '독고': 'Dokgo', '동방': 'Dongbang'
  };
  /* 초성/중성/종성 표기 — 음절 로마자 표기(성씨 예외는 위 표). */
  var RM_L = ['g', 'kk', 'n', 'd', 'tt', 'r', 'm', 'b', 'pp', 's', 'ss', '', 'j', 'jj', 'ch', 'k', 't', 'p', 'h'];
  var RM_V = ['a', 'ae', 'ya', 'yae', 'eo', 'e', 'yeo', 'ye', 'o', 'wa', 'wae', 'oe', 'yo', 'u', 'wo', 'we', 'wi', 'yu', 'eu', 'ui', 'i'];
  var RM_T = ['', 'k', 'k', 'k', 'n', 'n', 'n', 't', 'l', 'l', 'l', 'l', 'l', 'l', 'l', 'l', 'm', 'p', 'p', 't', 't', 'ng', 't', 't', 'k', 't', 'p', 't'];
  function syl(ch) {
    var c = ch.charCodeAt(0);
    if (c < 0xac00 || c > 0xd7a3) { return ch; }
    var i = c - 0xac00;
    var l = Math.floor(i / 588), v = Math.floor((i % 588) / 28), t = i % 28;
    return RM_L[l] + RM_V[v] + RM_T[t];
  }
  function cap(s) { return s ? s.charAt(0).toUpperCase() + s.slice(1) : s; }
  IA.romanizeWord = function (w) {
    if (!w) { return w; }
    if (SURNAME_RM[w]) { return SURNAME_RM[w]; }
    /* 흔한 두 글자 성(황보·남궁 등) */
    if (w.length >= 3 && SURNAME_RM[w.slice(0, 2)] && HANGUL.test(w)) {
      return SURNAME_RM[w.slice(0, 2)] + ' ' + cap(IA.romanizeWord(w.slice(2)));
    }
    if (SURNAME_RM[w.charAt(0)] && w.length >= 2) {
      return SURNAME_RM[w.charAt(0)] + ' ' + cap(IA.romanizeWord(w.slice(1)));
    }
    var out = '', i;
    for (i = 0; i < w.length; i++) { out += syl(w.charAt(i)); }
    return cap(out);
  };

  /* ───────────────────────── 사전 조회 ───────────────────────── */
  function norm(s) { return String(s).replace(/\s+/g, ' ').replace(/^ | $/g, ''); }
  /* 따옴표·마침표 차이만 다른 문장도 같은 것으로 본다(템플릿과 렌더 결과의 미세한 차이) */
  function bare(s) {
    return norm(s).replace(/^[“”"'‘’「」『』\[\]()]+/, '').replace(/[“”"'‘’「」『』\[\]()]+$/, '').replace(/[.。!?！？]+$/, '');
  }

  function lookup(s) {
    var lang = IA.lang, d, e, n, b;
    if (lang === 'ko') { return s; }
    var keys = [s, norm(s)];
    n = norm(s); b = bare(s);
    if (b && b !== n) { keys.push(b); }
    d = IA.DICT[lang];
    e = IA.DICT.en;
    for (var i = 0; i < keys.length; i++) {
      if (d && d[keys[i]] != null) { return d[keys[i]]; }
      if (e && e[keys[i]] != null) { return e[keys[i]]; }
    }
    return lookupNoSpace(s);
  }

  /* 띄어쓰기만 다른 문장('한하늘입니다' vs '한하늘 입니다')도 같은 문장으로 본다.
     한국어는 조사가 붙어 쓰이기도 해서, 템플릿과 렌더 결과의 공백 차이가 잦다. */
  var NOSP = {};
  function stripSp(s) { return String(s).replace(/\s+/g, ''); }
  function lookupNoSpace(s) {
    var lang = IA.lang, k;
    if (!NOSP[lang]) {
      var m = {}, d = IA.DICT[lang] || {}, e = (lang !== 'en' ? IA.DICT.en : null);
      for (k in d) { if (d.hasOwnProperty(k)) { m[stripSp(k)] = d[k]; } }
      if (e) { for (k in e) { if (e.hasOwnProperty(k) && m[stripSp(k)] == null) { m[stripSp(k)] = e[k]; } } }
      NOSP[lang] = m;
    }
    var hit = NOSP[lang][stripSp(s)];
    return hit == null ? null : hit;
  }
  IA.resetIndex = function () { NOSP = {}; };

  function applyPatterns(s, depth) {
    var lang = IA.lang, lists = [], i, arr, m;
    if (IA.PATT[lang]) { lists.push(IA.PATT[lang]); }
    if (lang !== 'en' && IA.PATT.en) { lists.push(IA.PATT.en); }
    for (i = 0; i < lists.length; i++) {
      arr = lists[i];
      for (var j = 0; j < arr.length; j++) {
        if (typeof arr[j][0] === 'string' || !arr[j][0].__flex) {
          var src = (typeof arr[j][0] === 'string') ? arr[j][0] : arr[j][0].source;
          /* 띄어쓰기 차이는 무시한다(한국어는 조사가 붙어 쓰이기도 한다) */
          var flex = src.replace(/ /g, '\\s*');
          var re = new RegExp(flex);
          re.__flex = 1;
          arr[j][0] = re;
        }
        /* 치환문이 자리표시자뿐인 패턴(^(.+)$ → {0})은 모든 문장을 삼킨다 — 건너뛴다.
           v142c — 다만 정규식 자체에 한글·낱말이 남아 있는 패턴(^(\d+)위$ → {0}, ^(\d+)명$ → {0})은
           '아무 문장이나 삼키는' 패턴이 아니므로 살린다. 그동안 이 가드 때문에 '1위'·'3명' 같은
           숫자 표기가 사전·패턴을 다 지나쳐 로마자(1Wi · 3Myeong)로 떨어졌다. */
        if (arr[j][1] && arr[j][1].replace(/\{\d+\}/g, '').replace(/[\s.·:!?…\-]/g, '') === '') {
          var bare = String(arr[j][0].source == null ? arr[j][0] : arr[j][0].source)
            .replace(/\^|\$/g, '').replace(/\\./g, '').replace(/\[[^\]]*\]/g, '');
          if (!/[가-힣A-Za-z]/.test(bare)) { continue; }
        }
        m = arr[j][0].exec(s);
        if (m) {
          var rep = arr[j][1], k;
          for (k = m.length - 1; k >= 1; k--) {
            rep = rep.split('{' + (k - 1) + '}').join(IA.translate(m[k], (depth || 0) + 1));
          }
          return rep;
        }
      }
    }
    return null;
  }

  /* 한 문장 번역 — 사전 → 패턴 → ' · ' 조각 → 로마자 폴백. */
  IA.translate = function (input, depth) {
    if (input == null) { return input; }
    var s = String(input);
    if (IA.lang === 'ko') { return s; }
    if (!HANGUL.test(s)) { return s; }
    depth = depth || 0;
    /* '다음 ›' 처럼 화살표가 붙은 라벨은 본문만 옮기고 화살표를 되붙인다 */
    var arrow = '';
    var am = /^([\s\S]*?)(\s*[›»>→]+)$/.exec(s);
    if (am && am[1] && HANGUL.test(am[1])) {
      arrow = am[2];
      s = am[1];
    }
    var hit = lookup(s);
    if (hit != null) { return hit + arrow; }
    if (depth > 3) { return IA.romanizeText(s) + arrow; }
    /* v177 ⑩ — 앞에 이모지·기호가 붙은 라벨('🇰🇷 시즌 4' · '📨 보고할 일 4건' · '💚 휴식 +4')은
       접두 기호를 떼고 본문만 옮긴 뒤 다시 붙인다. 접두 기호 때문에 사전·패턴 조회가 빗나가
       문장 전체가 로마자로 떨어지던 문제(2사이클 QA: 'Sijeun 4' · 'Bogohal Il 4Geon' · 'Hyusik +4'). */
    var pre = /^([^\uAC00-\uD7A3A-Za-z0-9]+)([\s\S]+)$/.exec(s);
    if (pre && pre[2] && HANGUL.test(pre[2])) {
      var inner = IA.translate(pre[2], depth + 1);
      if (inner !== pre[2] && !HANGUL.test(inner)) { return pre[1] + inner + arrow; }
    }
    /* ' · ' 로 이어진 조각은 따로 옮긴다(시즌 1 · 2부 · 1/38R …) */
    if (s.indexOf(' · ') >= 0) {
      var parts = s.split(' · '), out = [], i, p;
      for (i = 0; i < parts.length; i++) {
        p = parts[i];
        out.push(HANGUL.test(p) ? IA.translate(p, depth + 1) : p);
      }
      return out.join(' · ') + arrow;
    }
    var pat = applyPatterns(s, depth);
    if (pat != null) { return pat + arrow; }
    /* v142c — 붙여 쓴 가운뎃점('타겟맨·폴스 나인·메짤라')도 조각으로 나눈다.
       추천 롤·지시·카드처럼 조합이 매번 달라지는 목록이 로마자로 떨어지던 문제. */
    if (s.indexOf('·') >= 0) {
      var sp = s.split(/\s*·\s*/), so = [], any = false, j;
      for (j = 0; j < sp.length; j++) {
        if (!sp[j]) { continue; }
        if (HANGUL.test(sp[j])) { any = true; so.push(IA.translate(sp[j], depth + 1)); }
        else { so.push(sp[j]); }
      }
      if (any && so.length) { return so.join(' · ') + arrow; }
    }
    return IA.romanizeText(s) + arrow;
  };

  /* 한글이 남은 문장의 마지막 그물 — 단어 단위 로마자/기호 변환 */
  IA.romanizeText = function (s) {
    var str = String(s);
    /* 검수 기록은 '아직 번역 안 된 순수 한국어' 문장만 — 이미 로마자로 바뀐 조각이 섞인
       누적 문장까지 쌓으면 번역 표가 지저분해진다. */
    if (str.length > 1 && IA.lang !== 'ko' && !/[A-Za-z]/.test(str)) { IA.misses[str] = (IA.misses[str] || 0) + 1; }
    return str.replace(HANGUL_G, function (w) { return IA.romanizeWord(w); });
  };

  /* 코드에서 직접 쓰는 번역 함수. IA.t('한국어', {n: 3}) — {n} 치환 지원 */
  IA.t = function (s, vars) {
    var out = IA.translate(s);
    if (vars) {
      for (var k in vars) {
        if (vars.hasOwnProperty(k)) { out = out.split('{' + k + '}').join(String(vars[k])); }
      }
    }
    return out;
  };
  IA.has = function (s) { return !!lookup(s); };
  /* 사전 병합 — 언어별 파일(js/i18n/*.js)이 자기 몫을 넣는다. 나중에 병합한 것이 이긴다 */
  IA.merge = function (lang, obj) {
    if (!lang || !obj) { return; }
    NOSP = {};
    var d = IA.DICT[lang] || (IA.DICT[lang] = {});
    for (var k in obj) { if (obj.hasOwnProperty(k)) { d[k] = obj[k]; } }
  };

  /* ───────────────────────── DOM 번역 ───────────────────────── */
  var WRITING = 0;
  var SKIP_TAG = { SCRIPT: 1, STYLE: 1, NOSCRIPT: 1, TEXTAREA: 1, CANVAS: 1, SVG: 1 };

  function trKeepingSpace(raw) {
    var m = /^(\s*)([\s\S]*?)(\s*)$/.exec(raw);
    if (!m) { return raw; }
    var body = m[2];
    if (!body) { return raw; }
    var out = IA.translate(body);
    return m[1] + out + m[3];
  }

  function doText(node) {
    var p = node.parentNode;
    if (!p || SKIP_TAG[p.nodeName]) { return; }
    if (node.__i18nLock) { return; }
    if (i18nKept(node)) { return; }        /* v168 ④ — 회전 안내 등 '한국어 고정' 구역 */
    var raw = node.__i18nKo != null ? node.__i18nKo : node.nodeValue;
    if (IA.lang === 'ko') {
      if (node.__i18nKo != null && node.nodeValue !== node.__i18nKo) { node.nodeValue = node.__i18nKo; }
      return;
    }
    if (!HANGUL.test(raw)) { return; }
    node.__i18nKo = raw;
    var out = trKeepingSpace(raw);
    if (out !== node.nodeValue) {
      node.nodeValue = out;
      IA.lastSwapped = (IA.lastSwapped || 0) + 1;
    }
  }

  function doAttr(el, name) {
    if (!el.getAttribute) { return; }
    if (el.__i18nLockAttr && el.__i18nLockAttr[name]) { return; }
    if (i18nKept(el)) { return; }          /* v168 ④ — 한국어 고정 구역의 속성(aria-label·title) */
    var store = el.__i18nKoAttr || (el.__i18nKoAttr = {});
    var raw = store[name] != null ? store[name] : el.getAttribute(name);
    if (raw == null || raw === '') { return; }
    if (IA.lang === 'ko') {
      if (store[name] != null && el.getAttribute(name) !== store[name]) { el.setAttribute(name, store[name]); }
      return;
    }
    if (!HANGUL.test(raw)) { return; }
    store[name] = raw;
    var out = IA.translate(raw);
    /* v251 — 속성 관찰을 켜면 같은 값 재설정이 관찰자를 다시 깨우므로 동일값은 건너뛴다 */
    if (out !== raw && el.getAttribute(name) !== out) { el.setAttribute(name, out); }
  }

  var ATTRS = ['placeholder', 'title', 'aria-label', 'alt'];

  var INLINE = { B: 1, STRONG: 1, I: 1, EM: 1, SPAN: 1, SMALL: 1, U: 1, A: 1, BR: 1, SUP: 1, SUB: 1 };
  /* 제목 안의 <b>구단</b> 처럼 문장이 여러 글자 노드로 쪼개진 경우:
     조각마다 사전에 있으면 그대로 두고(강조 유지), 한 조각이라도 모르면 문장 전체를 한 번에 옮겨
     첫 글자 노드에 넣고 나머지를 비운다. */
  function tryMerged(el) {
    if (!el || el.nodeType !== 1 || !el.childNodes || el.childNodes.length < 2) { return; }
    var txt = '', i, nd;
    for (i = 0; i < el.childNodes.length; i++) {
      nd = el.childNodes[i];
      if (nd.nodeType === 3) { txt += nd.nodeValue; }
      else if (nd.nodeType === 1 && INLINE[nd.nodeName] && nd.childNodes.length === 1 && nd.firstChild.nodeType === 3) { txt += nd.firstChild.nodeValue; }
      else { return; }
    }
    if (!HANGUL.test(txt)) { return; }
    txt = txt.replace(/\s+/g, ' ').replace(/^ | $/g, '');
    var hit = lookup(txt);
    if (hit == null) { return; }
    /* 조각이 모두 번역되는지 본다 */
    var allFrag = true, frags = [];
    for (i = 0; i < el.childNodes.length; i++) {
      nd = el.childNodes[i];
      var f = nd.nodeType === 3 ? nd.nodeValue : nd.firstChild.nodeValue;
      f = f.replace(/\s+/g, ' ').replace(/^ | $/g, '');
      if (!f) { continue; }
      frags.push({ node: nd, raw: f });
      if (HANGUL.test(f) && lookup(f) == null) { allFrag = false; }
    }
    if (allFrag) { return; }
    for (i = 0; i < frags.length; i++) {
      if (frags[i].node.nodeType === 3) { frags[i].node.nodeValue = i === 0 ? hit : ''; }
      else { frags[i].node.firstChild.nodeValue = i === 0 ? hit : ''; }
    }
    IA.lastSwapped = (IA.lastSwapped || 0) + 1;
  }

  /* v168 ④ — 세로 회전 안내(#rotate)는 영어 브라우저에서도 **한국어 그대로** 둔다.
     호진님 지시: "390×844 세로 화면 회전 안내가 영어로 치환되지 않고 한국어로 나오도록".
     (기계번역 사전이 '가로 화면 전용 게임'을 영어로 바꾸고 있었다.) 마크업에 data-i18n-keep 를 달면
     그 안의 글자·속성은 번역하지 않는다. */
  function i18nKept(node) {
    var el = node;
    if (!el) { return false; }
    if (el.nodeType === 3) { el = el.parentNode; }
    if (!el || el.nodeType !== 1) { return false; }
    try {
      if (el.closest && el.closest('[data-i18n-keep]')) { return true; }
      for (var p = el; p && p.nodeType === 1; p = p.parentNode) {
        if (p.getAttribute && p.getAttribute('data-i18n-keep') != null) { return true; }
      }
    } catch (e) { return false; }
    return false;
  }
  IA.kept = i18nKept;
  IA.apply = function (root) {
    if (!root) { return; }
    if (i18nKept(root)) { return; }
    WRITING++;
    try {
      if (root.nodeType === 3) { doText(root); }
      else if (root.nodeType === 1) {
        var tw = document.createTreeWalker(root, 4 /* SHOW_TEXT */, null, false), n;
        var nodes = [], parents = [], seenP = [];
        while ((n = tw.nextNode())) {
          nodes.push(n);
          if (n.parentNode && seenP.indexOf(n.parentNode) < 0) { seenP.push(n.parentNode); parents.push(n.parentNode); }
        }
        /* 문장이 여러 노드로 쪼개진 제목은 먼저 통째로 옮긴다(그 뒤 글자노드는 건드리지 않는다) */
        for (var pi = 0; pi < parents.length; pi++) { tryMerged(parents[pi]); }
        for (var ni = 0; ni < nodes.length; ni++) { doText(nodes[ni]); }
        var els = root.querySelectorAll('[placeholder],[title],[aria-label],[alt]'), i, j, el;
        for (i = 0; i < els.length; i++) {
          el = els[i];
          for (j = 0; j < ATTRS.length; j++) { if (el.hasAttribute(ATTRS[j])) { doAttr(el, ATTRS[j]); } }
        }
        if (root.nodeType === 1) {
          for (j = 0; j < ATTRS.length; j++) { if (root.hasAttribute && root.hasAttribute(ATTRS[j])) { doAttr(root, ATTRS[j]); } }
        }
      }
    } catch (e) {
      if (global.console && console.warn) { console.warn('i18n apply', e); }
    }
    WRITING--;
  };

  var pendingRoots = [];
  function flush() {
    var list = pendingRoots.slice();
    pendingRoots.length = 0;
    for (var i = 0; i < list.length; i++) {
      if (list[i] && list[i].isConnected !== false) { IA.apply(list[i]); }
    }
  }
  function queue(root) {
    if (!root) { return; }
    if (pendingRoots.indexOf(root) < 0) { pendingRoots.push(root); }
    if (pendingRoots.length > 400) { pendingRoots.shift(); }
  }

  function onMutations(muts) {
    if (WRITING || IA.lang === 'ko') { return; }
    var i, m;
    for (i = 0; i < muts.length; i++) {
      m = muts[i];
      if (m.type === 'characterData') { queue(m.target); }
      /* v251 (감사 M4) — setAttribute 로 나중에 붙는 title/aria-label(예: ×4 잠금 안내)도 번역한다 */
      else if (m.type === 'attributes') { queue(m.target); }
      else if (m.addedNodes && m.addedNodes.length) {
        for (var j = 0; j < m.addedNodes.length; j++) {
          var nd = m.addedNodes[j];
          if (nd.nodeType === 3) { queue(nd); }
          else if (nd.nodeType === 1) { queue(nd); }
        }
      }
    }
  }

  var OBS = null, RAF = 0;
  function startObserver() {
    if (OBS || !global.MutationObserver || !document.body) { return; }
    OBS = new global.MutationObserver(function (muts) {
      if (WRITING || IA.lang === 'ko') { return; }
      onMutations(muts);
      if (RAF) { return; }
      RAF = global.requestAnimationFrame ? global.requestAnimationFrame(function () { RAF = 0; flush(); })
        : global.setTimeout(function () { RAF = 0; flush(); }, 16);
    });
    OBS.observe(document.body, { childList: true, subtree: true, characterData: true,
      attributes: true, attributeFilter: ATTRS });
  }

  /* 렌더 직후 강제 통과(관찰자를 기다리지 않는다) */
  IA.refresh = function () {
    if (IA.lang === 'ko') { return; }
    IA.apply(document.body);
  };

  /* 검수용 — 화면에 보이는 한글 글자(번역 누락)를 모은다 */
  IA.scanHangul = function (root) {
    var out = [], base = root || document.body;
    if (!base) { return out; }
    var tw = document.createTreeWalker(base, 4, null, false), n, p;
    while ((n = tw.nextNode())) {
      if (!HANGUL.test(n.nodeValue)) { continue; }
      p = n.parentNode;
      if (!p || SKIP_TAG[p.nodeName]) { continue; }
      if (p.offsetParent === null && p.nodeName !== 'OPTION') { continue; }
      out.push({ t: String(n.nodeValue).replace(/\s+/g, ' ').slice(0, 140), cls: String((p.className || '')).slice(0, 48) });
    }
    var els = base.querySelectorAll ? base.querySelectorAll('[placeholder],[title],[aria-label],[alt]') : [];
    for (var i = 0; i < els.length; i++) {
      for (var j = 0; j < ATTRS.length; j++) {
        var v = els[i].getAttribute(ATTRS[j]);
        if (v && HANGUL.test(v)) { out.push({ t: ATTRS[j] + ': ' + v.slice(0, 120), cls: 'attr' }); }
      }
    }
    return out;
  };

  /* ───────────────────────── 제목·메타 ───────────────────────── */
  /* v116 — 긴급 수정(가독성·겹침·이름 표시). 문구는 7개 언어로 손번역. */
  /* v142b — 창(탭)·앱 전환기에 보이는 문서 제목. 예전에는 버전·패치 내역을 늘어놓았는데
     유저에게는 게임 이름과 장르만 보이면 된다(내부 버전·수정 내역은 화면 밖). */
  var TITLES = {
    ko: '꼬마일레븐 FC — 축구 구단 경영 RPG',
    en: 'Little Eleven FC — Football Club Management RPG',
    ja: 'リトルイレブンFC — サッカークラブ経営RPG',
    'zh-TW': '小足球十一人 FC — 足球俱樂部經營RPG',
    vi: 'Little Eleven FC — RPG quản lý câu lạc bộ bóng đá',
    es: 'Little Eleven FC — RPG de gestión de club de fútbol',
    pt: 'Little Eleven FC — RPG de gestão de clube de futebol'
  };


  function syncChrome() {
    try {
      if (document.documentElement) { document.documentElement.setAttribute('lang', IA.lang); }
      document.title = TITLES[IA.lang] || TITLES.en;
      var b = document.body;
      if (b) {
        b.className = b.className.replace(/\blang-[a-zA-Z-]+\b/g, '').replace(/\s+/g, ' ').replace(/^ | $/g, '');
        b.className = (b.className ? b.className + ' ' : '') + 'lang-' + IA.lang.toLowerCase();
      }
      var ap = document.getElementById('ia-flag');
      if (ap) { ap.textContent = flagOfLang(IA.lang); }
    } catch (e) { /* 무시 */ }
  }
  function flagOfLang(k) {
    for (var i = 0; i < IA.LANGS.length; i++) { if (IA.LANGS[i].k === k) { return IA.LANGS[i].flag; } }
    return '🌐';
  }

  IA.setLang = function (k, opts) {
    var n = IA.normalize(k) || 'ko';
    opts = opts || {};
    /* v229 lazy load — 아직 받지 않은 언어로 바꾸면 저장 후 새로고침해 해당 언어 파일만 받는다 */
    var loaded = global.__DS_I18N_LOADED || 'ko';
    var want = (n === 'zh-TW') ? 'zhtw' : n;
    if (!opts.silent && want !== loaded && want !== 'ko') {
      try { global.localStorage.setItem(LS_KEY, n); } catch (e) {}
      try { global.location.reload(); } catch (e2) {}
      return n;
    }
    IA.lang = n;
    if (!opts.silent) {
      try { global.localStorage.setItem(LS_KEY, n); } catch (e) { /* 사생활 보호 모드 */ }
    }
    syncChrome();
    if (!opts.noApply) { IA.apply(document.body); }
    for (var i = 0; i < LISTEN.length; i++) {
      try { LISTEN[i](n, opts); } catch (e2) { /* 무시 */ }
    }
    return n;
  };
  IA.onChange = function (fn) { if (typeof fn === 'function') { LISTEN.push(fn); } };

  /* ───────────────────────── 언어 선택 시트 ─────────────────────────
     게임 화면 구조(game.js)에 기대지 않는 독립 오버레이다. 타이틀·상단바의 🌐 버튼이 연다. */
  function closePicker() {
    var el = document.getElementById('ia-pick');
    if (el && el.parentNode) { el.parentNode.removeChild(el); }
  }
  IA.pickerOpen = function () { return !!document.getElementById('ia-pick'); };

  IA.openPicker = function () {
    closePicker();
    var i, rows = '', L = IA.LANGS;
    for (i = 0; i < L.length; i++) {
      rows += '<button class="ia-lang' + (L[i].k === IA.lang ? ' on' : '') + '" data-ialang="' + L[i].k + '">' +
        '<span class="ia-f">' + L[i].flag + '</span><b>' + L[i].native + '</b>' +
        '<em>' + L[i].k + '</em>' + (L[i].k === IA.lang ? '<i>✓</i>' : '') + '</button>';
    }
    var box = document.createElement('div');
    box.id = 'ia-pick';
    box.className = 'ia-dim';
    box.innerHTML = '<div class="ia-sheet" role="dialog" aria-modal="true">' +
      '<div class="ia-head"><b>' + IA.t('언어') + '</b><span>Language · 언어 · 言語 · 語言 · Ngôn ngữ · Idioma</span>' +
      '<button class="ia-x" id="ia-close" aria-label="close">✕</button></div>' +
      '<div class="ia-grid">' + rows + '</div>' +
      '<div class="ia-foot">' + IA.t('언제든 바꿀 수 있습니다. 선택한 언어는 이 기기에 저장됩니다.') + '</div></div>';
    document.body.appendChild(box);
    box.addEventListener('click', function (e) {
      var t = e.target;
      while (t && t !== box && !(t.getAttribute && t.getAttribute('data-ialang'))) { t = t.parentNode; }
      if (t && t !== box && t.getAttribute) {
        IA.setLang(t.getAttribute('data-ialang'));
        closePicker();
        try { if (DS.game && DS.game.renderAll) { DS.game.renderAll(); } } catch (e2) { /* 무시 */ }
        return;
      }
      if (e.target === box || (e.target.id === 'ia-close')) { closePicker(); }
    });
  };

  /* 🌐 버튼 — 타이틀(첫 화면)과 상단바에서 쓰인다 */
  IA.buttonHTML = function (extraClass) {
    return '<button class="ia-btn ' + (extraClass || '') + '" data-iabtn="1" aria-label="' + IA.t('언어 바꾸기') + '" title="' + IA.t('언어 바꾸기') + '">' +
      '<span id="ia-flag">' + flagOfLang(IA.lang) + '</span><em>' + IA.lang + '</em></button>';
  };
  IA.bindButton = function (root) {
    if (!root || root.__iaBound) { return; }
    root.__iaBound = true;
    root.addEventListener('click', function (e) {
      var t = e.target;
      while (t && t !== root && !(t.getAttribute && t.getAttribute('data-iabtn'))) { t = t.parentNode; }
      if (t && t !== root && t.getAttribute && t.getAttribute('data-iabtn')) {
        e.preventDefault(); e.stopPropagation();
        IA.openPicker();
      }
    });
  };

  /* 타이틀 화면(첫 화면)에 언어 버튼을 얹는다 — 게임 코드를 건드리지 않는다 */
  var CAPTIONS = {
    ko: '꼬마일레븐 FC — 7개 언어 · 16개국 리그',
    en: 'Little Eleven FC — 7 languages · 16 country leagues',
    ja: 'リトルイレブンFC — 7言語 · 16か国リーグ',
    'zh-TW': '小足球十一人 FC — 7 種語言 · 16 國聯賽',
    vi: 'Little Eleven FC — 7 ngôn ngữ · 16 giải quốc gia',
    es: 'Little Eleven FC — 7 idiomas · 16 ligas de países',
    pt: 'Little Eleven FC — 7 idiomas · 16 ligas de países'
  };
  function mountTitleButton() {
    var ts = document.getElementById('title-splash');
    if (!ts) { return; }
    var cap = ts.querySelector('.ia-title-cap');
    if (cap) { cap.textContent = CAPTIONS[IA.lang] || CAPTIONS.en; }
    if (ts.querySelector('[data-iabtn]')) { return; }
    var wrap = document.createElement('div');
    wrap.className = 'ia-title-mount';
    wrap.innerHTML = IA.buttonHTML('on-title') +
      '<div class="ia-title-cap">' + (CAPTIONS[IA.lang] || CAPTIONS.en) + '</div>';
    ts.appendChild(wrap);
    IA.bindButton(wrap);
    /* v113 — 배지 아래 줄에 앉힐 자리를 다시 잰다(타이틀 레이아웃이 배지 위치를 안다) */
    try { if (global.__DS_TITLE_LAYOUT) { global.__DS_TITLE_LAYOUT(); } } catch (eTL) { /* 무시 */ }
  }

  /* ───────────────────────── 부팅 ───────────────────────── */
  IA.boot = function () {
    var ini = IA.initial();
    IA.lang = ini.k;
    syncChrome();
    if (!document.body) { return; }
    startObserver();
    IA.apply(document.body);
    mountTitleButton();
    /* 게임 렌더가 끝난 뒤 한 번 더(타이틀·상단바는 나중에 그려진다) */
    var tries = 0;
    var iv = global.setInterval(function () {
      tries++;
      mountTitleButton();
      IA.refresh();
      if (tries > 20) { global.clearInterval(iv); }
    }, 250);
  };

  /* 공개 도우미 — game.js/match.js/iap.js 가 필요할 때 */
  IA.fmt = function (s) { return IA.lang === 'ko' ? s : IA.translate(s); };

  if (document.readyState === 'loading') {
    document.addEventListener('DOMContentLoaded', IA.boot, { once: true });
  } else {
    IA.boot();
  }
})(window);
