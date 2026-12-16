/*! 꼬마일레븐 FC v188 — 🔊 al-office 실제 효과음 레이어 + 골 VFX 스프라이트
   ─ 출처: al-office 공용 에셋 창고 v2.5.0 (`assets/al/sfx/*`, `assets/al/vfx/*`)
     · 효과음 18종은 전부 CC0 1.0(또는 자체 생성) — 상업 이용·수정 가능, 표기 불필요.
       ogg 원본을 **mp3 로만 다시 인코딩**해 브라우저 호환을 넓혔다(소리 내용·길이는 그대로).
   ─ 규칙
     · 소리는 언제나 **SND 마스터(match.js)** 를 지난다 → 음소거(dot-soccer-mute) · 리미터 · 볼륨이 그대로 적용된다.
       (별도 AudioContext 를 만들지 않는다 — 중복 생성 0)
     · 첫 사용자 제스처 전에는 디코드만 예약하고 재생하지 않는다(자동재생 정책 · 콘솔 에러 0).
     · 파일을 못 불러왔거나 아직 디코드 전이면 **false 를 돌려주고**, 부르는 쪽은 기존 합성음으로 그대로 진행한다.
       그래서 404 · 미지원 브라우저에서도 게임이 조용해지거나 깨지지 않는다.
   ─ 겉모습·소리만 바꾼다. 게임 로직·밸런스·세이브 무변경. */
(function (global) {
  'use strict';

  var DS = global.DS = global.DS || {};
  var VER = '?v=192&b=223';
  var DIR = 'assets/al/sfx/';

  /* 이름 → 파일 · 기본 볼륨 */
  var MAP = {
    ui: 'ui_click.mp3', ui_confirm: 'ui_confirm.mp3', select: 'select_soft.mp3',
    coin: 'coin.mp3', coin_burst: 'coin_burst.mp3', purchase: 'purchase.mp3',
    card_flip: 'card_flip.mp3', card_place: 'card_place.mp3',
    whistle: 'whistle.mp3', goal: 'goal.mp3', cheer: 'crowd_cheer.mp3',
    applause: 'applause.mp3', glove: 'glove_catch.mp3',
    fanfare: 'fanfare_short.mp3', victory: 'victory.mp3', defeat: 'defeat.mp3',
    levelup: 'levelup.mp3'
  };
  var VOL = {
    ui: 0.26, ui_confirm: 0.40, select: 0.28, coin: 0.44, coin_burst: 0.50, purchase: 0.46,
    card_flip: 0.40, card_place: 0.42, whistle: 0.46, goal: 0.55, cheer: 0.50,
    applause: 0.48, glove: 0.42, fanfare: 0.50, victory: 0.52, defeat: 0.44, levelup: 0.48
  };
  /* UI 액션 → 효과음 (없으면 기본 클릭) */
  var ACT = {
    kickoff: 'whistle', cupstart: 'whistle', quicksim: 'whistle',
    playcard: 'card_place', deck: 'card_flip', deckpick: 'card_flip', cardunlock: 'card_place',
    fddflip: 'card_flip', fddraftdone: 'ui_confirm',
    report: 'applause', seasonreview: 'applause', youthceremony: 'applause', goldgift: 'coin_burst',
    sign: 'purchase', conddrink: 'coin', condheal: 'coin', researchbatch: 'purchase',
    skillbuy: 'purchase', passbuy: 'purchase', speedbuy: 'purchase', mktrefresh: 'coin',
    wkclaim: 'coin_burst', adgold: 'coin_burst', couponuse: 'coin_burst',
    evolve: 'levelup', nego: 'select', smatch: 'select', challenge: 'select'
  };
  /* v192 — 터치음(UI 클릭 계열)은 touch 버스, 나머지 효과음·카드·구매음은 sfx 버스로 보낸다. */
  var CAT = { ui: 'touch', ui_confirm: 'touch', select: 'touch' };
  var ctx = null, dest = null, dests = null;
  var buf = {}, loading = {}, dead = {}, lastAt = {};
  var st = { played: 0, loaded: 0, fail: 0, miss: [], fb: 0, by: { sfx: 0, touch: 0 } };
  var primed = false;

  function bus() {
    if (ctx && dest) { return ctx; }
    if (!DS.Match || !DS.Match.audioBus) { return null; }
    var b = null;
    try { b = DS.Match.audioBus(); } catch (e) { b = null; }
    if (b && b.ctx && b.dest) { ctx = b.ctx; dest = b.dest; dests = b; return ctx; }
    return null;
  }
  function muted() {
    try { return !!(DS.Match && DS.Match.isMuted && DS.Match.isMuted()); } catch (e) { return false; }
  }
  function catOf(name) { return CAT[name] || 'sfx'; }
  function catOn(name) {
    try {
      if (DS.AudioSettings && DS.AudioSettings.amount) { return DS.AudioSettings.amount(catOf(name)) > 0; }
    } catch (e) { /* 무시 */ }
    return true;
  }
  function destOf(name) {
    var c = catOf(name);
    if (dests && c === 'touch' && dests.touch) { return dests.touch; }
    if (dests && c === 'sfx' && dests.sfx) { return dests.sfx; }
    return dest;
  }
  function unlock() {
    /* SND 컨텍스트를 만드는 유일한 경로 — 첫 제스처에서 한 번만 */
    if (ctx && dest) { return ctx; }
    try { if (DS.Match && DS.Match.audioUnlock) { DS.Match.audioUnlock(); } } catch (e) { /* 무시 */ }
    return bus();
  }
  function load(name) {
    if (buf[name] || loading[name] || dead[name]) { return; }
    var c = bus();
    if (!c || !MAP[name]) { return; }
    var url = DIR + MAP[name] + VER;
    loading[name] = 1;
    var done = function (x) {
      loading[name] = 0;
      if (x) { buf[name] = x; st.loaded += 1; }
      else { dead[name] = 1; st.fail += 1; if (st.miss.length < 20) { st.miss.push(name); } }
    };
    try {
      if (global.fetch) {
        global.fetch(url).then(function (r) {
          if (!r || !r.ok) { throw new Error('http ' + (r && r.status)); }
          return r.arrayBuffer();
        }).then(function (ab) {
          /* decodeAudioData 는 콜백형이 표준(구형 사파리 포함) — Promise 로 감싼다 */
          return new Promise(function (res, rej) {
            try { c.decodeAudioData(ab, res, rej); } catch (e) { rej(e); }
          });
        }).then(function (b) { done(b); })['catch'](function () { done(null); });
      } else {
        var xhr = new global.XMLHttpRequest();
        xhr.open('GET', url, true);
        xhr.responseType = 'arraybuffer';
        xhr.onload = function () {
          try { c.decodeAudioData(xhr.response, function (b) { done(b); }, function () { done(null); }); }
          catch (e) { done(null); }
        };
        xhr.onerror = function () { done(null); };
        xhr.send();
      }
    } catch (e) {
      loading[name] = 0; dead[name] = 1; st.fail += 1;
    }
  }
  /* 재생 — 성공하면 true, 아직 준비 안 됐거나 음소거면 false(부르는 쪽이 합성음으로 폴백) */
  function play(name, vol, opt) {
    if (!MAP[name]) { return false; }
    if (muted() || !catOn(name)) { return false; }
    var c = bus();
    if (!c) { return false; }
    if (!buf[name]) { load(name); return false; }
    var now = c.currentTime;
    var gap = (name === 'ui' || name === 'select') ? 0.05 : 0.028;
    if (lastAt[name] && now - lastAt[name] < gap) { return true; }
    lastAt[name] = now;
    try {
      var src = c.createBufferSource();
      src.buffer = buf[name];
      var g = c.createGain();
      var v = (vol === undefined || vol === null) ? (VOL[name] || 0.4) : vol;
      g.gain.value = Math.max(0, Math.min(1.2, v));
      src.connect(g); g.connect(destOf(name));
      var at = now + ((opt && opt.delay) || 0);
      src.start(at);
      if (opt && opt.rate) { try { src.playbackRate.value = opt.rate; } catch (eR) { /* 무시 */ } }
      st.played += 1;
      st.by[catOf(name)] = (st.by[catOf(name)] || 0) + 1;
      return true;
    } catch (e) {
      st.fail += 1;
      return false;
    }
  }
  /* 첫 제스처 — 컨텍스트를 열고 자주 쓰는 소리만 미리 디코드한다(약 60KB). */
  function prime() {
    if (primed || muted()) { return; }
    var c = unlock();
    if (!c) { return; }
    primed = true;
    ['ui', 'whistle', 'coin', 'purchase', 'card_place', 'glove', 'fanfare'].forEach(function (n) {
      global.setTimeout(function () { load(n); }, 40);
    });
  }

  /* ── 전역 UI 사운드 — 버튼을 누를 때(이벤트 위임 · 개별 호출부를 건드리지 않는다) ── */
  function actOf(el) {
    var n = el, depth = 0;
    while (n && n.getAttribute && depth < 4) {
      var a = n.getAttribute('data-act');
      if (a) { return a; }
      n = n.parentNode; depth++;
    }
    return '';
  }
  function clickHandler(ev) {
    var el = ev && ev.target;
    if (!el || !el.closest) { return; }
    var btn = el.closest('button,[data-act]');
    if (!btn || btn.disabled) { return; }
    prime();
    var act = actOf(btn);
    if (act && ACT[act]) { play(ACT[act]); return; }
    if (btn.tagName === 'BUTTON' || act) { play('ui'); }
  }
  if (global.document && global.document.addEventListener) {
    /* pointerdown 이 click 보다 빠르고 모바일에서 확실하다(캡처 단계 — 게임 핸들러보다 먼저) */
    global.document.addEventListener('pointerdown', clickHandler, true);
    global.document.addEventListener('touchstart', function (ev) {
      if (!primed) { prime(); }
    }, { capture: true, passive: true });
    global.document.addEventListener('keydown', function (ev) {
      if (ev && (ev.key === 'Enter' || ev.key === ' ')) { clickHandler(ev); }
    }, true);
  }

  DS.Sfx188 = {
    play: play,
    load: load,
    prime: prime,
    stats: function () {
      return { played: st.played, by: { sfx: st.by.sfx || 0, touch: st.by.touch || 0 }, loaded: st.loaded, fail: st.fail, miss: st.miss.slice(), ready: Object.keys(buf), primed: primed };
    }
  };
})(typeof window !== 'undefined' ? window : this);
