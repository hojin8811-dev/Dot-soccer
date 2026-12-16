/*! 꼬마일레븐 FC v192 — 🔊 사운드 설정(배경음악 · 경기 효과음 · 터치음 개별 볼륨/ON-OFF · 전체 음소거)
   ─ 저장: localStorage 'dot-soccer-audio-v1' (기존 전체 음소거는 'dot-soccer-mute' 그대로)
   ─ 실제 게인: match.js SND 버스(sfx/touch) · bgm.js MP3/합성 BGM · v188.js 효과음 레이어
   ─ 7개 언어 문구는 js/i18n/v192-tags.js. 화면은 에메랄드+골드 톤(흰 둥근 카드 금지). */
(function (global) {
  'use strict';

  var DS = global.DS = global.DS || {};
  var KEY = 'dot-soccer-audio-v1';
  var KINDS = ['bgm', 'sfx', 'touch'];
  var DEF = {
    bgm: { on: true, vol: 100 },
    sfx: { on: true, vol: 100 },
    touch: { on: true, vol: 100 }
  };
  var state = load();

  function esc(s) {
    return String(s == null ? '' : s).replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;').replace(/"/g, '&quot;');
  }
  function T(s, vars) {
    try {
      if (DS.I18N && DS.I18N.t) { return DS.I18N.t(s, vars); }
    } catch (e) { /* 무시 */ }
    var out = String(s);
    if (vars) {
      for (var k in vars) { if (vars.hasOwnProperty(k)) { out = out.split('{' + k + '}').join(String(vars[k])); } }
    }
    return out;
  }
  function clamp(v, a, b) { v = Number(v); if (!isFinite(v)) { v = a; } return Math.max(a, Math.min(b, v)); }
  function copy() {
    return { bgm: { on: state.bgm.on, vol: state.bgm.vol }, sfx: { on: state.sfx.on, vol: state.sfx.vol }, touch: { on: state.touch.on, vol: state.touch.vol } };
  }
  function load() {
    var raw = null;
    try { raw = JSON.parse(global.localStorage.getItem(KEY) || 'null'); } catch (e) { raw = null; }
    var out = { bgm: { on: true, vol: 100 }, sfx: { on: true, vol: 100 }, touch: { on: true, vol: 100 } };
    if (raw && typeof raw === 'object') {
      for (var i = 0; i < KINDS.length; i++) {
        var k = KINDS[i], r = raw[k];
        if (r && typeof r === 'object') {
          out[k].on = (r.on === undefined) ? true : !!r.on;
          out[k].vol = Math.round(clamp(r.vol === undefined ? 100 : r.vol, 0, 100));
        }
      }
    }
    return out;
  }
  function save() {
    try { global.localStorage.setItem(KEY, JSON.stringify(state)); } catch (e) { /* 무시 */ }
  }
  function masterMuted() {
    try { return !!(DS.Match && DS.Match.isMuted && DS.Match.isMuted()); } catch (e) { return false; }
  }
  /* 카테고리 실효 배율(0~1). 전체 음소거는 SND 마스터 게인이 담당하므로 여기서는 카테고리만 본다. */
  function amount(kind) {
    var c = state[kind];
    if (!c) { return 1; }
    return c.on ? (c.vol / 100) : 0;
  }
  function categoryOn(kind) {
    var c = state[kind];
    return !!(c && c.on && c.vol > 0);
  }
  function apply() {
    try { if (DS.Match && DS.Match.applyMix) { DS.Match.applyMix(); } } catch (e) { /* 무시 */ }
    try { if (DS.Bgm && DS.Bgm.refreshVolume) { DS.Bgm.refreshVolume(); } } catch (e2) { /* 무시 */ }
    paint();
  }
  function set(kind, patch) {
    if (!state[kind] || !patch) { return copy(); }
    if (patch.on !== undefined) { state[kind].on = !!patch.on; }
    if (patch.vol !== undefined) { state[kind].vol = Math.round(clamp(patch.vol, 0, 100)); }
    save();
    apply();
    return copy();
  }
  function setMasterMuted(v) {
    var m = !!v;
    try {
      if (DS.Match && DS.Match.setMuted) { DS.Match.setMuted(m); }
      else if (DS.Match && DS.Match.toggleMute && masterMuted() !== m) { DS.Match.toggleMute(); }
    } catch (e) { /* 무시 */ }
    apply();
    return m;
  }
  function toggleMasterMuted() { return setMasterMuted(!masterMuted()); }
  function reset() {
    state = { bgm: { on: true, vol: 100 }, sfx: { on: true, vol: 100 }, touch: { on: true, vol: 100 } };
    save(); apply(); return copy();
  }

  function rowHTML(kind, icon, label, sub) {
    var c = state[kind], val = c.vol;
    return '<div class="snd-row' + (c.on ? '' : ' off') + '" data-snd-row="' + kind + '">' +
      '<span class="snd-ic" aria-hidden="true">' + icon + '</span>' +
      '<div class="snd-info"><b>' + esc(T(label)) + '</b><em>' + esc(T(sub)) + '</em></div>' +
      '<button type="button" class="snd-sw' + (c.on ? ' on' : '') + '" data-snd-toggle="' + kind + '" role="switch" aria-checked="' + (c.on ? 'true' : 'false') + '" aria-label="' + esc(T(label)) + '">' +
      '<i></i><span>' + (c.on ? 'ON' : 'OFF') + '</span></button>' +
      '<div class="snd-ctl">' +
      '<input type="range" min="0" max="100" step="1" value="' + val + '" data-snd-range="' + kind + '" aria-label="' + esc(T(label) + ' ' + T('볼륨')) + '">' +
      '<output data-snd-out="' + kind + '">' + val + '%</output>' +
      '</div></div>';
  }
  function sheetHTML() {
    var muted = masterMuted();
    return '<div class="snd-sheet" data-snd-sheet="1">' +
      '<div class="snd-master' + (muted ? ' off' : '') + '" data-snd-mrow="1">' +
        '<span class="snd-ic big" aria-hidden="true">' + (muted ? '🔇' : '🔊') + '</span>' +
        '<div class="snd-info"><b>' + esc(T('전체 음소거')) + '</b><em data-snd-mstate>' + esc(T(muted ? '음소거됨' : '소리 켜짐')) + '</em></div>' +
        '<button type="button" class="snd-sw master' + (muted ? ' on' : '') + '" data-snd-master="1" role="switch" aria-checked="' + (muted ? 'true' : 'false') + '" aria-label="' + esc(T('전체 음소거')) + '">' +
          '<i></i><span>' + (muted ? 'ON' : 'OFF') + '</span></button>' +
      '</div>' +
      '<div class="snd-rows">' +
        rowHTML('bgm', '🎵', '배경음악', '로비·경기 음악') +
        rowHTML('sfx', '⚽', '경기 효과음', '휘슬·킥·골·관중') +
        rowHTML('touch', '👆', '터치음', '버튼·탭·모달 클릭') +
      '</div>' +
      '<div class="snd-foot">' + esc(T('설정은 이 기기에 자동 저장됩니다')) + '</div>' +
      '</div>';
  }
  function paint(root) {
    var r = root || global.document;
    if (!r || !r.querySelectorAll) { return; }
    /* 상단바 · 경기 중 스피커 아이콘 */
    var muted = masterMuted(), allOff = !state.bgm.on && !state.sfx.on && !state.touch.on;
    var ico = (muted || allOff) ? '🔇' : ((state.bgm.on && state.sfx.on && state.touch.on) ? '🔊' : '🔉');
    var label = T('사운드 설정');
    var tb = r.querySelectorAll('.tb-snd');
    for (var i = 0; i < tb.length; i++) {
      tb[i].innerHTML = ico;
      tb[i].classList.toggle('off', muted || allOff);
      tb[i].setAttribute('aria-label', label);
      tb[i].setAttribute('title', label);
    }
    var mm = global.document && global.document.getElementById('m-mute');
    if (mm) {
      mm.textContent = ico;
      mm.classList.toggle('off', muted || allOff);
      mm.setAttribute('title', label);
      mm.setAttribute('aria-label', label);
    }
    /* 팝업 내부 */
    var sheet = r.querySelector ? r.querySelector('[data-snd-sheet]') : null;
    if (!sheet) { return; }
    var mrow = sheet.querySelector('[data-snd-mrow]');
    var msw = sheet.querySelector('[data-snd-master]');
    var mstate = sheet.querySelector('[data-snd-mstate]');
    if (mrow) {
      mrow.classList.toggle('off', muted);
      var mic = mrow.querySelector('.snd-ic');
      if (mic) { mic.textContent = muted ? '🔇' : '🔊'; }
    }
    if (mstate) { mstate.textContent = T(muted ? '음소거됨' : '소리 켜짐'); }
    if (msw) {
      msw.classList.toggle('on', muted);
      msw.setAttribute('aria-checked', muted ? 'true' : 'false');
      var ms = msw.querySelector('span'); if (ms) { ms.textContent = muted ? 'ON' : 'OFF'; }
    }
    var rows = sheet.querySelectorAll('[data-snd-row]');
    for (var j = 0; j < rows.length; j++) {
      var row = rows[j], kind = row.getAttribute('data-snd-row'), c = state[kind];
      if (!c) { continue; }
      row.classList.toggle('off', !c.on);
      var sw = row.querySelector('[data-snd-toggle]');
      if (sw) {
        sw.classList.toggle('on', c.on);
        sw.setAttribute('aria-checked', c.on ? 'true' : 'false');
        var ss = sw.querySelector('span'); if (ss) { ss.textContent = c.on ? 'ON' : 'OFF'; }
      }
      var rg = row.querySelector('[data-snd-range]');
      if (rg) {
        if (String(rg.value) !== String(c.vol)) { rg.value = c.vol; }
        rg.style.setProperty('--v', c.vol + '%');
      }
      var out = row.querySelector('[data-snd-out]');
      if (out) { out.textContent = c.vol + '%'; }
    }
  }
  function bind(root) {
    if (!root) { return; }
    if (!root.__sndBound) {
      root.__sndBound = true;
      root.addEventListener('input', function (e) {
        var rg = e.target && e.target.closest ? e.target.closest('[data-snd-range]') : null;
        if (!rg) { return; }
        set(rg.getAttribute('data-snd-range'), { vol: rg.value });
      });
      root.addEventListener('click', function (e) {
        var tg = e.target && e.target.closest ? e.target.closest('[data-snd-toggle]') : null;
        if (tg) {
          var kind = tg.getAttribute('data-snd-toggle');
          if (state[kind]) { set(kind, { on: !state[kind].on }); }
          return;
        }
        var ms = e.target && e.target.closest ? e.target.closest('[data-snd-master]') : null;
        if (ms) { toggleMasterMuted(); }
      });
    }
    paint(root);
  }

  DS.AudioSettings = {
    KEY: KEY,
    KINDS: KINDS.slice(),
    load: load, save: save, get: copy,
    amount: amount, categoryOn: categoryOn,
    set: set, setMasterMuted: setMasterMuted, toggleMasterMuted: toggleMasterMuted, reset: reset,
    apply: apply, paint: paint, bind: bind, sheetHTML: sheetHTML,
    masterMuted: masterMuted,
    state: function () { return { masterMuted: masterMuted(), bgm: { on: state.bgm.on, vol: state.bgm.vol }, sfx: { on: state.sfx.on, vol: state.sfx.vol }, touch: { on: state.touch.on, vol: state.touch.vol } }; }
  };
  DS.V192 = {
    audio: function () { return DS.AudioSettings.state(); },
    audioAmount: amount,
    form: function () { return !!(DS.FEATURES && DS.FEATURES.form); }
  };
})(typeof window !== 'undefined' ? window : this);
