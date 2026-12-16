/*! 꼬마일레븐 FC v100 — BGM 시안 A (Web Audio 합성 · 외부 음원 0)
    ─ v100: `/workspace/tmp/bgm-preview/engine.js` 에서 귀로 검증한 시안 A 엔진을 정식 탑재.
      · 사이드체인 펌핑 — 킥마다 패드·스트링·브라스(pumpA 0.58)·베이스(pumpB 0.45)를 숙였다 올린다
      · LFO 비브라토 — 리드 5.3Hz/11센트 · 브라스 5.6Hz/7 · 스트링 5.4Hz/6 · 패드 0.21Hz 코러스
      · 브라스 앙상블(톱니 4겹 ±10센트 · 어택 스웰 · HPF 90) · 스트링 5겹(HPF 190) · 패드 4겹
      · 스타디움 클랩 · 심벌 크래시 · 탐 필인 · 팀파니 · 상승 노이즈(리스너)
      · 폰 스피커 보정 마스터 EQ(로우셸프 −3.5dB@95 · 하이패스 62 · −2.6dB@210 · +4~6dB@1.1k · +3.2dB@2.6k)
        → 컴프레서(3.2:1) → 리미터(20:1, −3.5dB) → 마스터
      · 벨로시티 휴머나이즈 — 스텝마다 0.93~1.05 배(연주가 매번 조금씩 다르게)
    ─ 테마 3종: lobby(구단 라운지 F장조 100BPM 12마디 A·G·B·T)
      · match(일반 경기 A단조 132BPM 16마디 — 32마디 스타디움 앤섬의 A·B)
      · bigmatch(빅매치 D단조 136BPM 16마디 — 팀파니·브라스 오케스트라 앤섬)
    ─ v100 — 클라이맥스 레이어: `setIntensity('climax')` 면 16분 하이햇·클랩·브라스 옥타브 겹침이 켜진다
      (경기 80분 이후 · 막판 접전에서 game.js 가 자동 호출).
    ─ AudioContext·마스터 게이트는 경기 사운드(match.js SND)가 만든 것을 그대로 빌려 쓴다(중복 생성 0).
      음소거(dot-soccer-mute)는 SND 마스터 게인 하나로 함께 꺼진다.
    ─ 첫 사용자 제스처에서 resume, 탭 비활성/백그라운드에서 자동 일시정지 → 복귀 시 재개.
    ─ 효과음(휘슬·골·카드 컷인) 순간에는 볼륨을 잠깐 덕킹한다. */
(function (global) {
  'use strict';

  var DS = global.DS = global.DS || {};

  /* ═════════════════ 테마 설정 ═════════════════ */
  var THEMES = {
    lobby: {
      name: 'lobby', bpm: 100, bars: 12,
      reverb: 1.45, tone: 6200, revWet: 0.40, comp: -17, drumGain: 0.85, master: 1.30,
      eqBody: 6.4, eqPres: 3.8, level: 0.72,
      title: '구단 라운지 — F장조 100BPM 12마디 (인트로 2 · 그루브 6 · 브레이크다운 3 · 턴어라운드 1)'
    },
    match: {
      name: 'match', bpm: 132, bars: 16,
      reverb: 1.85, tone: 6800, revWet: 0.42, comp: -15, drumGain: 0.90, master: 0.90,
      eqBody: 4.2, eqPres: 3.2, level: 0.84,
      title: '일반 경기 — A단조 132BPM 16마디 (도입 2 · 빌드 2 · 벌스 4 · 후렴 4 · 클라이맥스 4)'
    },
    bigmatch: {
      name: 'bigmatch', bpm: 136, bars: 16,
      reverb: 2.35, tone: 7000, revWet: 0.50, comp: -14, drumGain: 0.92, master: 0.95,
      eqBody: 5.8, eqPres: 3.6, level: 0.90,
      title: '빅매치/결승 — D단조 136BPM 16마디 오케스트라·브라스 앤섬'
    }
  };
  function themeOf(n) { return THEMES[n] || THEMES.lobby; }

  var A = null, dest = null;          /* 빌려 쓴 AudioContext · 출력 목적지(SND 마스터) */
  var net = null, I = null, tone = null, duckN = null, bgN = null, lim = null, master = null;
  var an = null;                      /* QA용 미터 */
  var timer = null, nextT = 0, step = 0;
  var errs = [];                  /* v100 QA — 스텝에서 삼킨 예외(무음 원인 추적) */
  var dbgSteps = [];              /* v100 QA — 최근 스텝의 예약 시각(무음 원인 추적) */
  var dbgCalls = 0;               /* v100 QA — 악기 호출 수 */
  var DBG = {};                   /* v100 QA — 악기별 호출 수 */
  var want = '', playing = false, half = false, inten = false;
  var gen = 0, notes = 0, hidden = false, unlocked = false;

  /* ═════════════════ 음이름 · 악보 도우미 ═════════════════ */
  var PC = { C: 0, D: 2, E: 4, F: 5, G: 7, A: 9, B: 11 };
  function nn(s) {
    var m = /^([A-Ga-g])(#|b)?(-?\d)$/.exec(s);
    if (!m) { return 60; }
    var v = PC[m[1].toUpperCase()] + (m[2] === '#' ? 1 : (m[2] === 'b' ? -1 : 0));
    return v + (parseInt(m[3], 10) + 1) * 12;
  }
  function mtof(m) { return 440 * Math.pow(2, (m - 69) / 12); }
  function hum() { return 0.93 + Math.random() * 0.12; }   /* 벨로시티 휴머나이즈 */
  /* 'A4 - C5 - E5 - D5 -' → 8칸(8분음표) 배열, 0 = 쉼표 */
  function mel8(s) {
    var p = s.trim().split(/\s+/), out = [], i;
    for (i = 0; i < p.length; i++) { out.push(p[i] === '-' || p[i] === '.' ? 0 : nn(p[i])); }
    while (out.length < 8) { out.push(0); }
    return out;
  }
  /* 멜로디 i번째 음이 몇 칸(8분) 유지되는지 — 다음 음까지 */
  function hold(m, idx) {
    var k = 1;
    while (idx + k < m.length && !m[idx + k]) { k++; }
    return Math.min(8, k);
  }

  /* ═════════════════ 버퍼 ═════════════════ */
  function makeNoise(ctx, sec) {
    var n = Math.floor(ctx.sampleRate * (sec || 3)), i;
    var buf = ctx.createBuffer(1, n, ctx.sampleRate), d = buf.getChannelData(0);
    for (i = 0; i < n; i++) { d[i] = Math.random() * 2 - 1; }
    return buf;
  }
  /* 스테레오 리버브 임펄스 — 지수 감쇠 노이즈(외부 IR 없음) + 앞쪽 초기 반사 */
  function makeIR(ctx, sec) {
    var sr = ctx.sampleRate, len = Math.floor(sr * (sec || 1.8)), ch, i;
    var buf = ctx.createBuffer(2, len, sr);
    for (ch = 0; ch < 2; ch++) {
      var d = buf.getChannelData(ch), pre = Math.floor(sr * 0.018);
      for (i = 0; i < len; i++) {
        if (i < pre) { d[i] = 0; continue; }
        var t = (i - pre) / (len - pre);
        d[i] = (Math.random() * 2 - 1) * Math.pow(1 - t, 2.15) * (ch ? 0.94 : 1);
      }
      var er = [0.03, 0.047, 0.071, 0.093];
      for (i = 0; i < er.length; i++) {
        var q = Math.floor(sr * (0.018 + er[i] + (ch ? 0.004 : 0)));
        if (q < len) { d[q] += (ch ? -1 : 1) * (0.36 / (i + 1)); }
      }
    }
    return buf;
  }

  function ensure() {
    if (A) { return true; }
    if (!DS.Match || !DS.Match.audioUnlock || !DS.Match.audioBus) { return false; }
    try { DS.Match.audioUnlock(); } catch (e) { /* 무시 */ }
    var b = null;
    try { b = DS.Match.audioBus(); } catch (e2) { b = null; }
    if (!b || !b.ctx) { return false; }
    A = b.ctx; dest = b.bgm || b.dest || b.ctx.destination;
    return true;
  }

  /* ═════════════════ 출력 그래프 ═════════════════
     악기 → [pumpA 패드·스트링·브라스 | pumpB 베이스 | drums | fx]
        → 톤(로우패스) → EQ → 컴프레서 → 리미터 → 마스터 → (덕킹) → (페이드·음소거) → 출력
     pumpA/pumpB 는 킥마다 setTargetAtTime 으로 숙였다 올라온다(사이드체인 펌핑). */
  function chain() {
    var T = themeOf(want);
    var nb = makeNoise(A, 3.2), ir = makeIR(A, T.reverb);

    master = A.createGain(); master.gain.value = T.master;
    lim = A.createDynamicsCompressor();
    lim.threshold.value = -3.5; lim.knee.value = 0; lim.ratio.value = 20;
    lim.attack.value = 0.002; lim.release.value = 0.09;

    var comp = A.createDynamicsCompressor();
    comp.threshold.value = T.comp; comp.knee.value = 16; comp.ratio.value = 3.2;
    comp.attack.value = 0.008; comp.release.value = 0.22;

    tone = A.createBiquadFilter();
    tone.type = 'lowpass'; tone.frequency.value = T.tone; tone.Q.value = 0.4;

    /* 폰 스피커 보정 마스터 EQ — 《꼬마베이스볼》 BGM 믹스의 대역 밸런스에 맞춘다 */
    var dc = A.createBiquadFilter();
    dc.type = 'highpass'; dc.frequency.value = 62; dc.Q.value = 0.9;
    var lowcut = A.createBiquadFilter();
    lowcut.type = 'lowshelf'; lowcut.frequency.value = 95; lowcut.gain.value = -3.5;
    var mud = A.createBiquadFilter();
    mud.type = 'peaking'; mud.frequency.value = 210; mud.Q.value = 1.0; mud.gain.value = -2.6;
    var body = A.createBiquadFilter();
    body.type = 'peaking'; body.frequency.value = 1100; body.Q.value = 0.55; body.gain.value = T.eqBody || 4.2;
    var pres = A.createBiquadFilter();
    pres.type = 'peaking'; pres.frequency.value = 2600; pres.Q.value = 0.8; pres.gain.value = T.eqPres || 3.2;

    duckN = A.createGain(); duckN.gain.value = 1;
    bgN = A.createGain(); bgN.gain.value = 0.0001;

    tone.connect(lowcut); lowcut.connect(dc); dc.connect(mud); mud.connect(body); body.connect(pres);
    pres.connect(comp); comp.connect(lim); lim.connect(master);
    master.connect(duckN); duckN.connect(bgN); bgN.connect(dest);

    var pumpA = A.createGain(); pumpA.gain.value = 1; pumpA.connect(tone);
    var pumpB = A.createGain(); pumpB.gain.value = 1; pumpB.connect(tone);
    var drums = A.createGain(); drums.gain.value = T.drumGain; drums.connect(tone);
    var fx = A.createGain(); fx.gain.value = 0.9; fx.connect(tone);

    /* ── 리버브 샌드(스테레오 컨볼루션) ── */
    var sendR = A.createGain(); sendR.gain.value = 1;
    var rlp = A.createBiquadFilter(); rlp.type = 'lowpass'; rlp.frequency.value = 5200;
    var cv = A.createConvolver(); cv.buffer = ir;
    var rw = A.createGain(); rw.gain.value = T.revWet;
    sendR.connect(rlp); rlp.connect(cv); cv.connect(rw); rw.connect(tone);

    /* ── 핑퐁 딜레이 샌드 ── */
    var sendD = A.createGain(); sendD.gain.value = 1;
    var dt = 60 / T.bpm * 0.75;
    var dL = A.createDelay(1.5), dR = A.createDelay(1.5);
    dL.delayTime.value = dt; dR.delayTime.value = dt;
    var dhp = A.createBiquadFilter(); dhp.type = 'highpass'; dhp.frequency.value = 320;
    var dlp = A.createBiquadFilter(); dlp.type = 'lowpass'; dlp.frequency.value = 3200;
    var fb = A.createGain(); fb.gain.value = 0.28;
    var dw = A.createGain(); dw.gain.value = 0.36;
    function pan(v) { if (!A.createStereoPanner) { return null; } var p = A.createStereoPanner(); p.pan.value = v; return p; }
    var pL = pan(-0.8), pR = pan(0.8);
    sendD.connect(dhp); dhp.connect(dL);
    if (pL) { dL.connect(pL); pL.connect(dw); } else { dL.connect(dw); }
    dL.connect(dR);
    if (pR) { dR.connect(pR); pR.connect(dw); } else { dR.connect(dw); }
    dR.connect(fb); fb.connect(dlp); dlp.connect(dL);
    dw.connect(tone);

    /* 악기별 샌드 게인 */
    function sg(v, to) { var g = A.createGain(); g.gain.value = v; g.connect(to); return g; }
    net = {
      ctx: A, T: T, nb: nb, tone: tone, pumpA: pumpA, pumpB: pumpB, drums: drums, fx: fx,
      sendR: sendR, sendD: sendD, master: master, comp: comp, lim: lim,
      s: {
        pad: sg(0.30, sendR), str: sg(0.62, sendR), brass: sg(0.46, sendR),
        ep: sg(0.24, sendR), epD: sg(0.42, sendD), pl: sg(0.20, sendR), plD: sg(0.55, sendD),
        lead: sg(0.34, sendR), leadD: sg(0.30, sendD), bell: sg(0.55, sendR),
        snare: sg(0.30, sendR), clap: sg(0.60, sendR), crash: sg(0.45, sendR),
        tom: sg(0.26, sendR), timp: sg(0.50, sendR), fx: sg(0.35, sendR)
      }
    };
    I = inst(A, net);
    /* v100 QA — 악기별 호출 수(무음 원인 추적) */
    (function () {
      var ks = ['pad', 'strings', 'brass', 'epiano', 'pluck', 'bell', 'bass', 'bassSyn', 'lead', 'guitar',
        'kick', 'snare', 'hat', 'openHat', 'rim', 'shaker', 'clap', 'crash', 'tom', 'timpani', 'riser'], q;
      for (q = 0; q < ks.length; q++) {
        (function (k) {
          var f = I[k];
          I[k] = function () { dbgCalls++; DBG[k] = (DBG[k] || 0) + 1; return f.apply(null, arguments); };
        })(ks[q]);
      }
    })();
    an = null;
    return net;
  }

  /* ═════════════════ 악기 ═════════════════ */
  function inst(ctx, net) {
    var A2 = ctx, nb = net.nb;

    function panner(v) {
      if (!A2.createStereoPanner) { return null; }
      var p = A2.createStereoPanner(); p.pan.value = v; return p;
    }
    function to(node, d, p) {
      if (p) { node.connect(p); p.connect(d); } else { node.connect(d); }
    }
    /* 킥마다 패드/스트링/브라스(pumpA) · 베이스(pumpB) 를 숙였다 올린다 */
    function pump(t) {
      net.pumpA.gain.setTargetAtTime(0.58, t, 0.013);
      net.pumpA.gain.setTargetAtTime(1.00, t + 0.105, 0.100);
      net.pumpB.gain.setTargetAtTime(0.45, t, 0.011);
      net.pumpB.gain.setTargetAtTime(1.00, t + 0.110, 0.110);
    }

    /* ── 앙상블(패드·스트링·브라스 공용) ── */
    function ensemble(midis, t, dur, g, o) {
      o = o || {};
      var lp = A2.createBiquadFilter(), out = A2.createGain(), i, j;
      lp.type = 'lowpass'; lp.Q.value = o.q || 0.7;
      lp.frequency.setValueAtTime(o.f0 || 500, t);
      lp.frequency.linearRampToValueAtTime(o.f1 || 2200, t + (o.attack || 0.2));
      lp.frequency.linearRampToValueAtTime(o.f2 || 1300, t + Math.min(dur, (o.attack || 0.2) + 0.6));
      lp.frequency.linearRampToValueAtTime(o.f3 || 900, t + dur + 0.1);

      out.gain.setValueAtTime(0.0001, t);
      out.gain.linearRampToValueAtTime(g, t + (o.attack || 0.2));
      out.gain.setValueAtTime(g, t + Math.max((o.attack || 0.2) + 0.06, dur * 0.72));
      out.gain.linearRampToValueAtTime(0.0001, t + dur + (o.release || 0.22));
      lp.connect(out);
      if (o.bus) { out.connect(o.bus); } else { out.connect(net.pumpA); }
      if (o.send) { out.connect(o.send); }
      if (o.sendD) { out.connect(o.sendD); }

      var lfo = null, lg = null;
      if (o.vib) {
        lfo = A2.createOscillator(); lfo.type = 'sine'; lfo.frequency.value = o.vibRate || 5.1;
        lg = A2.createGain();
        lg.gain.setValueAtTime(0, t);
        lg.gain.linearRampToValueAtTime(o.vib, t + (o.vibDelay || 0.12) + 0.20);
        lfo.connect(lg); lfo.start(t); lfo.stop(t + dur + 0.5);
      }
      var det = o.det || [-7, 0, 7], pans = o.pans || [-0.5, 0, 0.5];
      var vgv = (o.voiceGain || 0.34) / Math.max(1, det.length * 0.62);
      for (i = 0; i < midis.length; i++) {
        var f = mtof(midis[i]);
        for (j = 0; j < det.length; j++) {
          var osc = A2.createOscillator(), vg = A2.createGain();
          osc.type = o.wave || 'sawtooth';
          osc.frequency.value = f;
          osc.detune.value = det[j];
          vg.gain.value = vgv;
          osc.connect(vg);
          to(vg, lp, panner(pans[j % pans.length]));
          if (lg) { lg.connect(osc.detune); }
          osc.start(t); osc.stop(t + dur + (o.release || 0.22) + 0.06);
        }
      }
      return out;
    }

    /* 따뜻한 패드 — 넓게 벌린 톱니 4겹 + 느린 코러스 */
    function pad(midis, t, dur, g) {
      ensemble(midis, t, dur, g, {
        attack: 0.34, release: 0.34, f0: 430, f1: 1350, f2: 1150, f3: 780, hpf: 250,
        det: [-9, -3, 4, 10], pans: [-0.7, -0.24, 0.24, 0.7], voiceGain: 0.30,
        vib: 5, vibRate: 0.21, vibDelay: 0.2, send: net.s.pad, q: 0.55
      });
    }
    /* 스트링 앙상블 — 5겹 디튠 + 비브라토 */
    function strings(midis, t, dur, g) {
      ensemble(midis, t, dur, g, {
        attack: 0.20, release: 0.30, f0: 380, f1: 1700, f2: 1450, f3: 1000, hpf: 190,
        det: [-11, -6, -1, 5, 10], pans: [-0.72, -0.36, 0, 0.36, 0.72], voiceGain: 0.30,
        vib: 6, vibRate: 5.4, vibDelay: 0.18, send: net.s.str, q: 0.6
      });
    }
    /* 스타디움 브라스 — 어택 필터 스웰 + 디튠 4겹 + 비브라토 */
    function brass(midis, t, dur, g) {
      ensemble(midis, t, dur, g, {
        attack: 0.045, release: 0.16, f0: 340, f1: 2950, f2: 1650, f3: 1250, hpf: 90,
        det: [-10, -3, 4, 11], pans: [-0.55, -0.18, 0.18, 0.55], voiceGain: 0.30,
        vib: 7, vibRate: 5.6, vibDelay: 0.16, send: net.s.brass, q: 1.1
      });
    }
    /* 일렉트릭 피아노 — FM 어택 + 필터 엔벨로프 */
    function epiano(midis, t, dur, g) {
      var lp = A2.createBiquadFilter(), i;
      lp.type = 'lowpass'; lp.Q.value = 0.6;
      lp.frequency.setValueAtTime(3200, t);
      lp.frequency.exponentialRampToValueAtTime(820, t + Math.min(0.9, dur * 0.6));
      lp.connect(net.pumpA); lp.connect(net.s.ep); lp.connect(net.s.epD);
      for (i = 0; i < midis.length; i++) {
        var f = mtof(midis[i]), osc = A2.createOscillator(), mod = A2.createOscillator();
        var mg = A2.createGain(), gg = A2.createGain();
        osc.type = 'sine'; osc.frequency.value = f;
        mod.type = 'sine'; mod.frequency.value = f * 2;
        mg.gain.setValueAtTime(f * 1.1, t);
        mg.gain.exponentialRampToValueAtTime(f * 0.045, t + 0.44);
        mod.connect(mg); mg.connect(osc.frequency);
        gg.gain.setValueAtTime(0.0001, t);
        gg.gain.linearRampToValueAtTime(g, t + 0.015);
        gg.gain.exponentialRampToValueAtTime(g * 0.40, t + 0.28);
        gg.gain.exponentialRampToValueAtTime(0.0001, t + dur);
        osc.connect(gg); to(gg, lp, panner(i % 2 ? 0.28 : -0.28));
        osc.start(t); osc.stop(t + dur + 0.06);
        mod.start(t); mod.stop(t + dur + 0.06);
      }
    }
    /* 맑은 플럭 — 삼각파 + 옥타브 사각파, 빠르게 닫히는 필터 */
    function pluck(f, t, dur, g) {
      var osc = A2.createOscillator(), osc2 = A2.createOscillator();
      var gg = A2.createGain(), g2 = A2.createGain(), lp = A2.createBiquadFilter();
      osc.type = 'triangle'; osc.frequency.value = f;
      osc2.type = 'square'; osc2.frequency.value = f * 2; g2.gain.value = 0.18;
      lp.type = 'lowpass'; lp.Q.value = 0.9;
      lp.frequency.setValueAtTime(Math.min(9500, f * 8), t);
      lp.frequency.exponentialRampToValueAtTime(Math.max(700, f * 2.1), t + Math.max(0.09, dur * 0.7));
      gg.gain.setValueAtTime(0.0001, t);
      gg.gain.exponentialRampToValueAtTime(g, t + 0.006);
      gg.gain.exponentialRampToValueAtTime(0.0001, t + dur);
      osc.connect(gg); osc2.connect(g2); g2.connect(gg); gg.connect(lp);
      lp.connect(net.pumpA); lp.connect(net.s.pl); lp.connect(net.s.plD);
      osc.start(t); osc.stop(t + dur + 0.03);
      osc2.start(t); osc2.stop(t + dur + 0.03);
    }
    /* 벨 — 사인 캐리어 + 2.76배 FM 부분음 */
    function bell(f, t, dur, g) {
      var osc = A2.createOscillator(), mod = A2.createOscillator();
      var mg = A2.createGain(), gg = A2.createGain();
      osc.type = 'sine'; osc.frequency.value = f;
      mod.type = 'sine'; mod.frequency.value = f * 2.76;
      mg.gain.setValueAtTime(f * 0.46, t);
      mg.gain.exponentialRampToValueAtTime(f * 0.012, t + Math.max(0.2, dur * 0.5));
      mod.connect(mg); mg.connect(osc.frequency);
      gg.gain.setValueAtTime(0.0001, t);
      gg.gain.linearRampToValueAtTime(g, t + 0.012);
      gg.gain.exponentialRampToValueAtTime(g * 0.30, t + Math.max(0.05, dur * 0.4));
      gg.gain.exponentialRampToValueAtTime(0.0001, t + dur);
      osc.connect(gg);
      to(gg, net.pumpA, panner(((t * 37) % 1) * 0.6 - 0.3));
      gg.connect(net.s.bell);
      osc.start(t); osc.stop(t + dur + 0.06);
      mod.start(t); mod.stop(t + dur + 0.06);
    }
    /* 워킹 업라이트 베이스 — 삼각파 + 같은 음 사인 + 옥타브 위 삼각파(폰 스피커에서도 들리는 몸통) */
    function bass(f, t, dur, g) {
      var osc = A2.createOscillator(), osc2 = A2.createOscillator(), osc3 = A2.createOscillator();
      var gg = A2.createGain(), g2 = A2.createGain(), g3 = A2.createGain(), lp = A2.createBiquadFilter();
      osc.type = 'triangle'; osc.frequency.value = f;
      osc2.type = 'sine'; osc2.frequency.value = f; g2.gain.value = 0.40;
      osc3.type = 'triangle'; osc3.frequency.value = f * 2; g3.gain.value = 0.20;
      lp.type = 'lowpass'; lp.frequency.value = 760; lp.Q.value = 0.6;
      gg.gain.setValueAtTime(0.0001, t);
      gg.gain.exponentialRampToValueAtTime(g, t + 0.022);
      gg.gain.exponentialRampToValueAtTime(g * 0.36, t + dur * 0.55);
      gg.gain.exponentialRampToValueAtTime(0.0001, t + dur);
      osc.connect(gg); osc2.connect(g2); g2.connect(gg); osc3.connect(g3); g3.connect(gg);
      gg.connect(lp); lp.connect(net.pumpB);
      osc.start(t); osc.stop(t + dur + 0.03);
      osc2.start(t); osc2.stop(t + dur + 0.03);
      osc3.start(t); osc3.stop(t + dur + 0.03);
    }
    /* 드라이빙 신스 베이스 — 톱니+사각 디튠 + 같은 음 사인, 강한 필터 엔벨로프 */
    function bassSyn(f, t, dur, g) {
      var osc = A2.createOscillator(), osc2 = A2.createOscillator(), sub = A2.createOscillator();
      var gg = A2.createGain(), g2 = A2.createGain(), gs = A2.createGain(), lp = A2.createBiquadFilter();
      osc.type = 'sawtooth'; osc.frequency.value = f;
      osc2.type = 'square'; osc2.frequency.value = f; osc2.detune.value = -8; g2.gain.value = 0.26;
      sub.type = 'sine'; sub.frequency.value = f; gs.gain.value = 0.40;
      lp.type = 'lowpass'; lp.Q.value = 4.2;
      lp.frequency.setValueAtTime(1500, t);
      lp.frequency.exponentialRampToValueAtTime(420, t + Math.max(0.11, dur));
      gg.gain.setValueAtTime(0.0001, t);
      gg.gain.exponentialRampToValueAtTime(g, t + 0.007);
      gg.gain.exponentialRampToValueAtTime(g * 0.62, t + dur * 0.7);
      gg.gain.exponentialRampToValueAtTime(0.0001, t + dur);
      osc.connect(gg); osc2.connect(g2); g2.connect(gg); sub.connect(gs); gs.connect(gg);
      gg.connect(lp); lp.connect(net.pumpB);
      osc.start(t); osc.stop(t + dur + 0.03);
      osc2.start(t); osc2.stop(t + dur + 0.03);
      sub.start(t); sub.stop(t + dur + 0.03);
    }
    /* 스타디움 리드 — 톱니 3겹 + 옥타브 위 한 겹 + 비브라토 */
    function lead(f, t, dur, g) {
      var lp = A2.createBiquadFilter(), gg = A2.createGain(), i;
      lp.type = 'lowpass'; lp.Q.value = 1.1;
      lp.frequency.setValueAtTime(4600, t);
      lp.frequency.linearRampToValueAtTime(2100, t + dur);
      gg.gain.setValueAtTime(0.0001, t);
      gg.gain.linearRampToValueAtTime(g, t + 0.055);
      gg.gain.setValueAtTime(g * 0.9, t + dur * 0.55);
      gg.gain.linearRampToValueAtTime(0.0001, t + dur);
      gg.connect(lp); lp.connect(net.pumpA); lp.connect(net.s.lead); lp.connect(net.s.leadD);
      var lfo = A2.createOscillator(), lg = A2.createGain();
      lfo.type = 'sine'; lfo.frequency.value = 5.3;
      lg.gain.setValueAtTime(0, t);
      lg.gain.linearRampToValueAtTime(11, t + 0.42);
      lfo.connect(lg); lfo.start(t); lfo.stop(t + dur + 0.3);
      var spec = [[f, -0.55, 1], [f, 0.55, 1], [f * 2, 0, 0.40]];
      for (i = 0; i < spec.length; i++) {
        var osc = A2.createOscillator(), vg = A2.createGain();
        osc.type = 'sawtooth'; osc.frequency.value = spec[i][0];
        osc.detune.value = i === 0 ? -7 : (i === 1 ? 7 : 0);
        vg.gain.value = spec[i][2];
        osc.connect(vg); to(vg, gg, panner(spec[i][1]));
        lg.connect(osc.detune);
        osc.start(t); osc.stop(t + dur + 0.06);
      }
    }
    /* 리듬 기타 — 밴드패스 오프비트 스탭 */
    function guitar(midis, t, g) {
      var bp = A2.createBiquadFilter(), i;
      bp.type = 'bandpass'; bp.frequency.value = 1520; bp.Q.value = 0.85;
      bp.connect(net.pumpA);
      for (i = 0; i < midis.length; i++) {
        var osc = A2.createOscillator(), gg = A2.createGain();
        osc.type = 'sawtooth'; osc.frequency.value = mtof(midis[i]);
        gg.gain.setValueAtTime(0.0001, t);
        gg.gain.exponentialRampToValueAtTime(g / midis.length, t + 0.004);
        gg.gain.exponentialRampToValueAtTime(0.0001, t + 0.125);
        osc.connect(gg); gg.connect(bp);
        osc.start(t); osc.stop(t + 0.14);
      }
    }

    /* ── 드럼 ── */
    function kick(t, g, o) {
      o = o || {};
      var osc = A2.createOscillator(), gg = A2.createGain();
      osc.type = 'sine';
      osc.frequency.setValueAtTime(o.f0 || 210, t);
      osc.frequency.exponentialRampToValueAtTime(o.f1 || 74, t + 0.085);
      gg.gain.setValueAtTime(0.0001, t);
      gg.gain.exponentialRampToValueAtTime(g, t + 0.005);
      gg.gain.exponentialRampToValueAtTime(g * 0.32, t + 0.085);
      gg.gain.exponentialRampToValueAtTime(0.0001, t + 0.27);
      osc.connect(gg); gg.connect(net.drums);
      osc.start(t); osc.stop(t + 0.29);
      var s = A2.createBufferSource(), hp = A2.createBiquadFilter(), cg = A2.createGain();
      s.buffer = nb; hp.type = 'highpass'; hp.frequency.value = 1900;
      cg.gain.setValueAtTime(g * 0.34, t);
      cg.gain.exponentialRampToValueAtTime(0.0001, t + 0.022);
      s.connect(hp); hp.connect(cg); cg.connect(net.drums);
      s.start(t, Math.random() * 1.2); s.stop(t + 0.03);
      if (o.pump !== false) { pump(t); }
    }
    function snare(t, g) {
      var s = A2.createBufferSource(), bp = A2.createBiquadFilter(), hp = A2.createBiquadFilter(), gg = A2.createGain();
      s.buffer = nb;
      hp.type = 'highpass'; hp.frequency.value = 700;
      bp.type = 'bandpass'; bp.frequency.value = 1950; bp.Q.value = 0.8;
      gg.gain.setValueAtTime(0.0001, t);
      gg.gain.exponentialRampToValueAtTime(g, t + 0.003);
      gg.gain.exponentialRampToValueAtTime(0.0001, t + 0.17);
      s.connect(hp); hp.connect(bp); bp.connect(gg); gg.connect(net.drums); gg.connect(net.s.snare);
      s.start(t, Math.random() * 1.0); s.stop(t + 0.19);
      var osc = A2.createOscillator(), og = A2.createGain();
      osc.type = 'triangle';
      osc.frequency.setValueAtTime(214, t);
      osc.frequency.exponentialRampToValueAtTime(146, t + 0.07);
      og.gain.setValueAtTime(0.0001, t);
      og.gain.exponentialRampToValueAtTime(g * 0.70, t + 0.004);
      og.gain.exponentialRampToValueAtTime(0.0001, t + 0.11);
      osc.connect(og); og.connect(net.drums);
      osc.start(t); osc.stop(t + 0.12);
    }
    function hat(t, g) {
      var s = A2.createBufferSource(), hp = A2.createBiquadFilter(), gg = A2.createGain();
      s.buffer = nb; hp.type = 'highpass'; hp.frequency.value = 8300; hp.Q.value = 0.6;
      gg.gain.setValueAtTime(0.0001, t);
      gg.gain.exponentialRampToValueAtTime(g, t + 0.002);
      gg.gain.exponentialRampToValueAtTime(0.0001, t + 0.055);
      s.connect(hp); hp.connect(gg); gg.connect(net.drums);
      s.start(t, Math.random() * 2.0); s.stop(t + 0.07);
    }
    function openHat(t, g) {
      var s = A2.createBufferSource(), hp = A2.createBiquadFilter(), gg = A2.createGain();
      s.buffer = nb; hp.type = 'highpass'; hp.frequency.value = 7300; hp.Q.value = 0.5;
      gg.gain.setValueAtTime(0.0001, t);
      gg.gain.exponentialRampToValueAtTime(g, t + 0.003);
      gg.gain.exponentialRampToValueAtTime(0.0001, t + 0.18);
      s.connect(hp); hp.connect(gg); gg.connect(net.drums);
      s.start(t, Math.random() * 2.0); s.stop(t + 0.20);
    }
    function rim(t, g) {
      var s = A2.createBufferSource(), bp = A2.createBiquadFilter(), gg = A2.createGain();
      s.buffer = nb;
      bp.type = 'bandpass'; bp.frequency.value = 2650; bp.Q.value = 1.6;
      gg.gain.setValueAtTime(0.0001, t);
      gg.gain.exponentialRampToValueAtTime(g, t + 0.004);
      gg.gain.exponentialRampToValueAtTime(0.0001, t + 0.078);
      s.connect(bp); bp.connect(gg); gg.connect(net.drums); gg.connect(net.s.snare);
      s.start(t, Math.random() * 1.5); s.stop(t + 0.09);
    }
    function shaker(t, g) {
      var s = A2.createBufferSource(), hp = A2.createBiquadFilter(), gg = A2.createGain();
      s.buffer = nb; hp.type = 'highpass'; hp.frequency.value = 5700; hp.Q.value = 0.4;
      gg.gain.setValueAtTime(0.0001, t);
      gg.gain.exponentialRampToValueAtTime(g, t + 0.008);
      gg.gain.exponentialRampToValueAtTime(0.0001, t + 0.085);
      s.connect(hp); hp.connect(gg); gg.connect(net.drums);
      s.start(t, Math.random() * 2.0); s.stop(t + 0.10);
    }
    /* 스타디움 박수 — 노이즈 4연타 + 넓은 잔향 */
    function clap(t, g) {
      var i;
      for (i = 0; i < 4; i++) {
        var tt = t + i * 0.011;
        var s = A2.createBufferSource(), bp = A2.createBiquadFilter(), hp = A2.createBiquadFilter();
        var gg = A2.createGain();
        s.buffer = nb;
        bp.type = 'bandpass'; bp.frequency.value = 1120 + i * 130; bp.Q.value = 1.15;
        hp.type = 'highpass'; hp.frequency.value = 620;
        var amp = g * (i === 3 ? 0.95 : 0.62);
        gg.gain.setValueAtTime(0.0001, tt);
        gg.gain.exponentialRampToValueAtTime(amp, tt + 0.004);
        gg.gain.exponentialRampToValueAtTime(0.0001, tt + (i === 3 ? 0.20 : 0.055));
        s.connect(hp); hp.connect(bp); bp.connect(gg);
        gg.connect(net.drums); gg.connect(net.s.clap);
        s.start(tt, Math.random() * 1.8); s.stop(tt + 0.23);
      }
    }
    /* 심벌 크래시 — 하이패스 노이즈 1.9초 */
    function crash(t, g) {
      var s = A2.createBufferSource(), hp = A2.createBiquadFilter(), pk = A2.createBiquadFilter(), gg = A2.createGain();
      s.buffer = nb; s.loop = true;
      hp.type = 'highpass'; hp.frequency.value = 3600;
      pk.type = 'peaking'; pk.frequency.value = 7600; pk.gain.value = 6; pk.Q.value = 0.9;
      gg.gain.setValueAtTime(0.0001, t);
      gg.gain.exponentialRampToValueAtTime(g, t + 0.008);
      gg.gain.exponentialRampToValueAtTime(g * 0.30, t + 0.38);
      gg.gain.exponentialRampToValueAtTime(0.0001, t + 1.95);
      s.connect(hp); hp.connect(pk); pk.connect(gg);
      gg.connect(net.drums); gg.connect(net.s.crash);
      s.start(t, Math.random() * 1.0); s.stop(t + 2.0);
    }
    function tom(t, g, f0) {
      f0 = f0 || 180;
      var osc = A2.createOscillator(), gg = A2.createGain();
      osc.type = 'sine';
      osc.frequency.setValueAtTime(f0, t);
      osc.frequency.exponentialRampToValueAtTime(f0 * 0.55, t + 0.19);
      gg.gain.setValueAtTime(0.0001, t);
      gg.gain.exponentialRampToValueAtTime(g, t + 0.005);
      gg.gain.exponentialRampToValueAtTime(g * 0.26, t + 0.15);
      gg.gain.exponentialRampToValueAtTime(0.0001, t + 0.44);
      osc.connect(gg); gg.connect(net.drums); gg.connect(net.s.tom);
      osc.start(t); osc.stop(t + 0.46);
      var s = A2.createBufferSource(), bp = A2.createBiquadFilter(), ng = A2.createGain();
      s.buffer = nb; bp.type = 'bandpass'; bp.frequency.value = f0 * 3.1; bp.Q.value = 1.2;
      ng.gain.setValueAtTime(g * 0.45, t);
      ng.gain.exponentialRampToValueAtTime(0.0001, t + 0.08);
      s.connect(bp); bp.connect(ng); ng.connect(net.drums);
      s.start(t, Math.random() * 2.0); s.stop(t + 0.10);
    }
    /* 팀파니 — 낮은 사인 + 2배음, 긴 여운 */
    function timpani(t, g, f0) {
      f0 = f0 || 73;
      var a = A2.createOscillator(), b = A2.createOscillator(), gg = A2.createGain();
      a.type = 'sine'; a.frequency.setValueAtTime(f0 * 1.04, t);
      a.frequency.exponentialRampToValueAtTime(f0, t + 0.09);
      b.type = 'sine'; b.frequency.value = f0 * 2;
      var bg = A2.createGain(); bg.gain.value = 0.30;
      gg.gain.setValueAtTime(0.0001, t);
      gg.gain.exponentialRampToValueAtTime(g, t + 0.008);
      gg.gain.exponentialRampToValueAtTime(g * 0.42, t + 0.24);
      gg.gain.exponentialRampToValueAtTime(0.0001, t + 1.5);
      a.connect(gg); b.connect(bg); bg.connect(gg);
      gg.connect(net.drums); gg.connect(net.s.timp);
      a.start(t); a.stop(t + 1.55); b.start(t); b.stop(t + 1.55);
      var s = A2.createBufferSource(), bp = A2.createBiquadFilter(), ng = A2.createGain();
      s.buffer = nb; bp.type = 'bandpass'; bp.frequency.value = f0 * 4.5; bp.Q.value = 1.4;
      ng.gain.setValueAtTime(g * 0.34, t);
      ng.gain.exponentialRampToValueAtTime(0.0001, t + 0.12);
      s.connect(bp); bp.connect(ng); ng.connect(net.drums);
      s.start(t, Math.random() * 2.0); s.stop(t + 0.14);
    }
    /* 상승 노이즈(리스너) — 구간 전환 직전 긴장 */
    function riser(t, dur, g) {
      var s = A2.createBufferSource(), bp = A2.createBiquadFilter(), gg = A2.createGain();
      s.buffer = nb; s.loop = true;
      bp.type = 'bandpass'; bp.Q.value = 1.4;
      bp.frequency.setValueAtTime(420, t);
      bp.frequency.exponentialRampToValueAtTime(6200, t + dur);
      gg.gain.setValueAtTime(0.0001, t);
      gg.gain.linearRampToValueAtTime(g, t + dur * 0.82);
      gg.gain.linearRampToValueAtTime(0.0001, t + dur + 0.03);
      s.connect(bp); bp.connect(gg); gg.connect(net.fx); gg.connect(net.s.fx);
      s.start(t, Math.random() * 1.0); s.stop(t + dur + 0.1);
    }

    return {
      pad: pad, strings: strings, brass: brass, epiano: epiano, pluck: pluck, bell: bell,
      bass: bass, bassSyn: bassSyn, lead: lead, guitar: guitar,
      kick: kick, snare: snare, hat: hat, openHat: openHat, rim: rim, shaker: shaker,
      clap: clap, crash: crash, tom: tom, timpani: timpani, riser: riser
    };
  }

  /* ═════════════════ 로비 — F장조 12마디 (인트로 2 · 그루브 6 · 브레이크다운 3 · 턴어라운드 1) ═════════════════ */
  var LOB = [
    { b: 41, c: [53, 57, 60, 64, 67], m: mel8('A4 - C5 - E5 - D5 -') },   /* Fmaj9  */
    { b: 38, c: [50, 53, 57, 60, 64], m: mel8('F5 - E5 - D5 - A4 -') },   /* Dm9    */
    { b: 34, c: [46, 50, 53, 57, 60], m: mel8('Bb4 - D5 - F5 - D5 -') },  /* Bbmaj9 */
    { b: 36, c: [48, 52, 55, 58, 62], m: mel8('E5 - G5 - A5 - G5 -') },   /* C13    */
    { b: 33, c: [45, 48, 52, 55, 59], m: mel8('C5 - E5 - A5 - G5 -') },   /* Am9    */
    { b: 38, c: [50, 53, 57, 60, 64], m: mel8('F5 - A5 - C6 - A5 -') },   /* Dm9    */
    { b: 31, c: [43, 46, 50, 53, 57], m: mel8('Bb5 - A5 - G5 - F5 -') },  /* Gm9    */
    { b: 36, c: [48, 52, 55, 58, 62], m: mel8('E5 - G5 - C6 - - -') },    /* C13    */
    { b: 34, c: [46, 50, 53, 57, 60], m: mel8('F5 - - - D5 - - -') },     /* Bbmaj9 */
    { b: 33, c: [45, 48, 52, 55, 58], m: mel8('C5 - - - A4 - - -') },     /* Am7    */
    { b: 38, c: [50, 53, 57, 60], m: mel8('D5 - - - A4 - - -') },         /* Dm     */
    { b: 36, c: [48, 52, 55, 58, 62], m: mel8('E5 - - G5 - - C6 -') }     /* C13    */
  ];
  var LOB_SEC = 'IIGGGGGGBBBT';
  var LOB_ARP = [0, 2, 1, 3, 2, 4, 3, 1];

  function stepLobby(i0, bar, i, t, sd) {
    var sec = LOB_SEC.charAt(bar), B = LOB[bar], c = B.c, cl = c.length;
    var groove = sec === 'G', calm = sec === 'B', turn = sec === 'T', intro = sec === 'I';
    var k, idx, m;

    /* 드럼 */
    if (groove) {
      if (i === 0) { i0.kick(t, 0.30); }
      if (i === 8) { i0.kick(t, 0.21); }
      if (i === 6 && bar % 2 === 1) { i0.kick(t, 0.12); }
      if (i === 4 || i === 12) { i0.rim(t, 0.075); }
      if (i === 14 && bar % 4 === 3) { i0.rim(t, 0.040); }
      if (i % 2 === 0) { i0.hat(t, i % 4 === 0 ? 0.020 : 0.010); }
      if (i % 2 === 1) { i0.shaker(t, 0.007); }
      if (i === 14 && bar % 4 === 3) { i0.openHat(t, 0.026); }
    } else if (intro) {
      if (i % 4 === 2) { i0.shaker(t, 0.0055); }
      if (bar === 1 && i === 12) { i0.rim(t, 0.045); }
      if (i === 0 && bar === 0) { i0.openHat(t, 0.020); }
    } else if (calm) {
      if (i === 0) { i0.kick(t, 0.14); }
      if (i % 4 === 2) { i0.shaker(t, 0.007); }
      if (i === 12 && bar === 10) { i0.rim(t, 0.04); }
    } else if (turn) {
      if (i === 0) { i0.kick(t, 0.24); }
      if (i === 4 || i === 8) { i0.rim(t, 0.05); }
      if (i >= 12) { i0.rim(t, 0.038 + (i - 12) * 0.006); }
      if (i === 14) { i0.openHat(t, 0.028); }
    }

    /* 패드 — 마디마다 9th 화음 */
    if (i === 0) { i0.pad(c, t, sd * 16.2, calm ? 0.031 : (intro ? 0.034 : 0.026)); }

    /* 일렉트릭 피아노 */
    if (calm) {
      if (i === 0) { i0.epiano(c, t, sd * 10.0, 0.039); }
      if (i === 10) { i0.epiano(c, t, sd * 3.0, 0.016); }
    } else if (intro) {
      if (i === 0) { i0.epiano(c, t, sd * 9.0, 0.037); }
      if (i === 10) { i0.epiano(c, t, sd * 2.6, 0.016); }
    } else {
      if (i === 0) { i0.epiano(c, t, sd * 5.6, 0.040 * hum()); }
      if (i === 11) { i0.epiano(c, t, sd * 3.2, 0.022); }
      if (i === 6) { i0.epiano(c, t, sd * 2.0, 0.015); }
    }

    /* 스트링 — 후반으로 갈수록 두껍게 */
    if (i === 0) {
      if (bar === 6 || bar === 7) { i0.strings(c, t, sd * 16.2, 0.011); }
      if (calm) { i0.strings(c, t, sd * 16.2, 0.016); }
      if (turn) { i0.strings(c, t, sd * 15.0, 0.024); }
    }

    /* 8분 아르페지오(플럭) */
    if ((groove || turn) && i % 2 === 0) {
      idx = LOB_ARP[i / 2];
      k = c[idx % cl] + Math.floor(idx / cl) * 12 + 12;
      i0.pluck(mtof(k), t, sd * 1.9, (i % 4 === 0 ? 0.046 : 0.030) * hum());
    }

    /* 베이스 */
    if (groove) {
      if (i === 0) { i0.bass(mtof(B.b + 12), t, sd * 6.0, 0.185); }
      if (i === 6) { i0.bass(mtof(B.b + 19), t, sd * 2.4, 0.115); }
      if (i === 8) { i0.bass(mtof(B.b + 12), t, sd * 3.2, 0.145); }
      if (i === 12) { i0.bass(mtof(B.b + 24), t, sd * 2.0, 0.095); }
    } else if (intro || calm) {
      if (i === 0) { i0.bass(mtof(B.b + 12), t, sd * 8.0, calm ? 0.15 : 0.115); }
      if (calm && i === 8) { i0.bass(mtof(B.b + 19), t, sd * 4.0, 0.085); }
    } else if (turn) {
      if (i === 0) { i0.bass(mtof(B.b + 12), t, sd * 5.0, 0.17); }
      if (i === 8) { i0.bass(mtof(B.b + 19), t, sd * 3.0, 0.11); }
      if (i === 12) { i0.bass(mtof(B.b + 24), t, sd * 2.0, 0.08); }
    }

    /* 멜로디 */
    if (i % 2 === 0) {
      m = B.m[i / 2];
      if (m) {
        var hd = hold(B.m, i / 2);
        if (calm) {
          i0.bell(mtof(m), t, sd * (hd * 2 + 2), (hd > 1 ? 0.078 : 0.060));
          if (i === 0) { i0.pluck(mtof(m), t, sd * 3.0, 0.024); }
        } else if (intro) {
          i0.pluck(mtof(m), t, sd * 3.2, 0.042);
          i0.bell(mtof(m + 12), t, sd * 5.0, 0.019);
        } else if (turn) {
          i0.pluck(mtof(m), t, sd * (hd > 1 ? 5.5 : 3.4), 0.068);
          i0.bell(mtof(m + 12), t, sd * 6.0, 0.024);
        } else {
          i0.pluck(mtof(m), t, sd * (i === 0 ? 5.2 : 3.4), (i === 0 ? 0.094 : 0.072) * hum());
          i0.pluck(mtof(m - 12), t, sd * 2.6, 0.022);
          if (bar >= 6 && i % 8 === 0) { i0.bell(mtof(m + 12), t, sd * 5, 0.020); }
        }
      }
    }

    /* 구간 전환 필인 */
    if (i === 13 && (bar === 1 || bar === 7)) { i0.rim(t, 0.042); }
    if (i === 15 && (bar === 1 || bar === 7)) { i0.rim(t, 0.05); i0.shaker(t, 0.009); }
    if (i === 8 && bar === 10) { i0.riser(t, sd * 8, 0.016); }   /* 브레이크다운 → 마지막 구간 */
  }

  /* ═════════════════ 경기 — A단조 16마디 (도입 2 · 빌드 2 · 벌스 4 · 후렴 4 · 클라이맥스 4) ═════════════════ */
  var MAT_C = [
    [45, 48, 52], [45, 48, 52], [41, 45, 48], [41, 45, 48],
    [48, 52, 55], [48, 52, 55], [43, 47, 50], [43, 47, 50],
    [41, 45, 48], [41, 45, 48], [48, 52, 55], [48, 52, 55],
    [43, 47, 50], [43, 47, 50], [41, 45, 48], [43, 47, 50]
  ];
  var MAT_R = [33, 33, 29, 29, 36, 36, 31, 31, 29, 29, 36, 36, 31, 31, 29, 31];
  var MAT_M = [
    mel8('A4 - E5 - A4 - C5 -'), mel8('- - - - A4 - E4 -'),
    mel8('F4 - C5 - F4 - A4 -'), mel8('- - - - G4 - B4 -'),
    mel8('A4 - C5 - E5 - A5 -'), mel8('G5 - E5 - C5 - E5 -'),
    mel8('G4 - C5 - E5 - G5 -'), mel8('D5 - G5 - B5 - D6 -'),
    mel8('A5 - G5 - E5 - C5 -'), mel8('A5 - C6 - E6 - D6 -'),
    mel8('C6 - G5 - E5 - G5 -'), mel8('A5 - E5 - C5 - E5 -'),
    mel8('D6 - B5 - G5 - B5 -'), mel8('A5 - C6 - E6 - G6 -'),
    mel8('F6 - E6 - C6 - A5 -'), mel8('B5 - D6 - G6 - - -')
  ];
  var MAT_BS = [0, 0, 12, 0, 7, 12, 10, 7];
  var MAT_ARP = [0, 1, 2, 3, 2, 1, 0, 2, 1, 2, 3, 4, 3, 2, 1, 0];

  function stepMatch(i0, bar, i, t, sd) {
    var c = MAT_C[bar], cl = c.length, r = MAT_R[bar], m = MAT_M[bar];
    var intro = bar < 2, build = bar >= 2 && bar < 4, verse = bar >= 4 && bar < 8;
    var chorus = bar >= 8 && bar < 12, climax = bar >= 12;
    /* v100 — 클라이맥스 레이어(80분 이후) · 하프타임이면 편성을 얇게 */
    var hot = (inten || climax) && !half;
    var k, idx, mi, hd, g;

    /* 스트링 패드 — 도입부·후렴의 바닥 */
    if (i === 0) {
      if (bar < 4) { i0.strings([c[0], c[1], c[2]], t, sd * 16, half ? 0.017 : 0.013); }
      else if (chorus || climax) { i0.strings([c[0], c[1], c[2]], t, sd * 16, half ? 0.014 : 0.010); }
    }

    /* 드럼 — 도입(킥·셰이커) → 빌드(하이햇) → 벌스(스네어) → 후렴(클랩) → 클라이맥스(16분) */
    if (intro) {
      if (i === 0 || i === 8) { i0.kick(t, 0.28); }
      if (i % 4 === 3 && !half) { i0.shaker(t, 0.010); }
    } else if (build) {
      if (i % 4 === 0) { i0.kick(t, (i === 0 || i === 8) ? 0.36 : 0.28); }
      if (i % 2 === 0) { i0.hat(t, 0.019); } else if (!half) { i0.shaker(t, 0.008); }
      if (bar === 3 && i === 12 && !half) { i0.snare(t, 0.15); }
    } else {
      if (i % 4 === 0) { i0.kick(t, (i === 0 || i === 8) ? 0.40 : 0.31); }
      if (i === 6 && bar % 2 === 1) { i0.kick(t, 0.19); }
      if (i === 4 || i === 12) {
        i0.snare(t, half ? 0.17 : 0.25);
        if (!half && (chorus || hot)) { i0.clap(t, climax ? 0.17 : 0.14); }
      }
      if (hot) {
        if (i % 2 === 0) { i0.hat(t, i % 4 === 0 ? 0.030 : 0.020); } else { i0.hat(t, 0.012); }
      } else if (chorus) {
        if (i % 4 === 2) { i0.hat(t, 0.042); } else if (i % 2 === 1) { i0.hat(t, 0.020); }
      } else {
        if (i % 4 === 2) { i0.hat(t, half ? 0.022 : 0.038); } else if (i % 2 === 1) { i0.hat(t, half ? 0.008 : 0.014); }
      }
      if (i % 4 === 3 && !half) { i0.shaker(t, 0.012); }
      if (i === 14 && bar % 4 === 3 && !half) { i0.openHat(t, 0.050); }
    }
    if (i === 0 && !half && (bar === 4 || bar === 8 || bar === 12)) { i0.crash(t, bar === 12 ? 0.15 : 0.12); }
    if (i === 0 && bar === 0) { i0.crash(t, 0.055); }
    if (i === 15 && bar === 11 && !half) { i0.crash(t, 0.055); }
    /* 필인 */
    if (i >= 13 && !half && (bar === 3 || bar === 7 || bar === 11)) { i0.snare(t, 0.16 + (i - 13) * 0.045); }
    if (hot && (i === 6 || i === 14)) {
      i0.brass([c[0] + 12, c[1] + 12, c[2] + 12], t, sd * 1.4, 0.026);
    }
    if (bar === 15 && i >= 12 && !half) { i0.tom(t, 0.10 + (i - 12) * 0.035, 190 - (i - 12) * 16); }
    if (bar === 15 && i === 15) { i0.snare(t, 0.26); i0.kick(t, 0.34); }

    /* 베이스 */
    if (i % 2 === 0) {
      k = MAT_BS[(i / 2) % 8];
      i0.bassSyn(mtof(r + 12 + k), t, sd * 1.75,
        (i % 4 === 0) ? (intro ? 0.24 : 0.33) : (intro ? 0.16 : 0.24));
    }
    /* 리듬 기타 오프비트 */
    if (!half && (i === 2 || i === 7 || i === 10 || i === 15)) { i0.guitar(c, t, intro ? 0.07 : 0.14); }
    /* 16분 아르페지오 */
    idx = MAT_ARP[i];
    i0.pluck(mtof(c[idx % cl] + 12), t, sd * 1.15, (i % 4 === 0 ? 0.043 : 0.025) * hum());

    /* 브라스 — 스탭 + 후반 멜로디 겹침 */
    if (i === 0 && (bar === 4 || bar === 8)) {
      i0.brass([c[0] + 12, c[1] + 12, c[2] + 12], t, sd * (bar === 8 ? 5.0 : 3.0), bar === 8 ? 0.050 : 0.042);
    }
    if (chorus && i === 6 && !half) {
      i0.brass([c[0] + 12, c[1] + 12, c[2] + 12], t, sd * 1.6, 0.028);
    }

    /* 리드 멜로디 */
    if (i % 2 === 0) {
      mi = i / 2;
      if (m[mi]) {
        hd = hold(m, mi);
        g = intro ? 0.056 : (build ? 0.066 : (verse ? 0.086 : (chorus ? 0.104 : 0.112)));
        if (half) { g *= 0.86; }
        i0.lead(mtof(m[mi]), t, sd * Math.min(16, hd * 2) * 0.94, g);
        if (!half && (chorus || hot)) {
          i0.brass([m[mi] - 12], t, sd * Math.min(16, hd * 2) * 0.9, 0.046);
          i0.brass([m[mi] + 12], t, sd * Math.min(16, hd * 2) * 0.75, 0.032);
        }
        if (bar === 15 && mi === 0) { i0.bell(mtof(m[mi] + 12), t, sd * 8, 0.020); }
      }
    }
    /* 전환 리스너 */
    if (!half && bar === 3 && i === 8) { i0.riser(t, sd * 8, 0.030); }
    if (!half && bar === 7 && i === 8) { i0.riser(t, sd * 8, 0.032); }
    if (bar === 11 && i === 0 && !half) { i0.crash(t, 0.09); }
  }

  /* ═════════════════ 빅매치 — D단조 16마디 오케스트라 앤섬, 136BPM ═════════════════ */
  var BIG_C = [
    [50, 53, 57], [50, 53, 57], [46, 50, 53], [46, 50, 53],
    [41, 45, 48], [41, 45, 48], [48, 52, 55], [48, 52, 55],
    [50, 53, 57], [50, 53, 57], [46, 50, 53], [46, 50, 53],
    [43, 46, 50], [43, 46, 50], [45, 49, 52], [45, 49, 52]
  ];
  var BIG_R = [38, 38, 34, 34, 29, 29, 36, 36, 38, 38, 34, 34, 31, 31, 33, 33];
  var BIG_M = [
    mel8('- - - - - - - -'), mel8('- - - - - - - -'),
    mel8('- - - - - - - -'), mel8('- - - - - - - -'),
    mel8('D5 - - - F5 - - -'), mel8('A5 - - - G5 - F5 -'),
    mel8('E5 - - - C5 - - -'), mel8('D5 - - - - - - -'),
    mel8('F5 - - - A5 - - -'), mel8('D6 - - - C6 - A5 -'),
    mel8('Bb5 - - - A5 - G5 -'), mel8('A5 - - - - - - -'),
    mel8('G5 - Bb5 - D6 - - -'), mel8('C6 - A5 - F5 - - -'),
    mel8('D6 - E6 - C#6 - E6 -'), mel8('D6 - - - A5 - - -')
  ];
  var BIG_OST = [0, 1, 2, 1, 0, 1, 2, 1];

  function stepBig(i0, bar, i, t, sd) {
    var c = BIG_C[bar], cl = c.length, r = BIG_R[bar], m = BIG_M[bar];
    var intro = bar < 4, theme = bar >= 4 && bar < 8, full = bar >= 8 && bar < 12, climax = bar >= 12;
    var hot = (inten || climax) && !half;
    var idx, k, hd;

    /* 팀파니 · 심벌 */
    if (i === 0 && bar % 2 === 0) {
      i0.timpani(t, bar === 0 ? 0.34 : (intro ? 0.24 : 0.30), mtof(r + 12));
    }
    if (i === 0 && (bar === 0 || bar === 4 || bar === 8 || bar === 12)) { i0.crash(t, bar === 0 ? 0.11 : 0.15); }
    if (bar === 15 && i === 0) { i0.crash(t, 0.10); }

    /* 드럼 — 도입은 팀파니·스트링만, 4마디부터 킥/스네어, 12마디부터 16분 */
    if (!intro) {
      if (i === 0 || i === 8) { i0.kick(t, 0.42); }
      if (i === 6 && !half) { i0.kick(t, 0.20); }
      if (i === 4 || i === 12) { i0.snare(t, theme ? 0.20 : 0.24); if (!theme && !half) { i0.clap(t, 0.12); } }
      if (hot && i % 2 === 0) { i0.hat(t, 0.022); }
      else if (hot) { i0.hat(t, 0.011); }
      else if (i % 4 === 2) { i0.hat(t, 0.030); } else if (i % 2 === 1) { i0.hat(t, 0.014); }
      if (i === 14 && bar % 4 === 3 && !half) { i0.openHat(t, 0.055); }
    } else if (i % 4 === 2) {
      i0.shaker(t, 0.006);
    }
    /* 스네어 롤 · 탐 필 */
    if (i >= 8 && !half && (bar === 3 || bar === 7 || bar === 11 || bar === 15)) {
      i0.snare(t, 0.10 + (i - 8) * 0.016);
    }
    if (bar === 15 && i >= 12 && !half) { i0.tom(t, 0.12 + (i - 12) * 0.03, 170 - (i - 12) * 14); }

    /* 스트링 오스티나토 — 8분 화음 훑기 */
    if (i % 2 === 0) {
      idx = BIG_OST[(i / 2) % 8];
      var sv = c[idx % cl] + 12;
      i0.strings([sv], t, sd * 1.7, intro ? 0.015 : (full || climax ? 0.018 : 0.016));
    }
    /* 스트링 저음 지속 */
    if (i === 0) { i0.strings([r + 12, r + 19], t, sd * 15, intro ? 0.008 : (half ? 0.014 : 0.010)); }

    /* 브라스 멜로디 */
    if (i % 2 === 0) {
      var mi = i / 2;
      if (m[mi]) {
        hd = hold(m, mi);
        var dur = sd * Math.min(16, hd * 2) * 0.94;
        i0.brass([m[mi]], t, dur, climax ? 0.105 : 0.086);
        i0.brass([m[mi] - 12], t, dur, 0.050);
        if (climax) { i0.brass([m[mi] + 12], t, dur * 0.9, 0.036); }
      }
    }
    /* 브라스 화음 스탭 */
    if (i === 0 && (theme || full || climax)) {
      i0.brass([c[0] + 12, c[1] + 12, c[2] + 12], t, sd * 3.0, 0.042);
    }
    /* 호른 지속음(중저역) */
    if (i === 0) { i0.brass([r + 12], t, sd * 14, half ? 0.022 : 0.028); }

    /* 베이스 */
    if (!intro) {
      if (i === 0 || i === 8) { i0.bassSyn(mtof(r + 12), t, sd * 6.0, half ? 0.17 : 0.225); }
      if (i === 6) { i0.bassSyn(mtof(r + 19), t, sd * 2.0, 0.14); }
      if (i === 12 && (full || climax)) { i0.bassSyn(mtof(r + 24), t, sd * 2.0, 0.12); }
    } else if (i === 0) {
      i0.bass(mtof(r + 12), t, sd * 14, 0.125);
    }

    /* 하프(플럭) 아르페지오 — 클라이맥스에서 반짝임 */
    if ((full || hot) && i % 2 === 0) {
      idx = BIG_OST[(i / 2) % 8];
      i0.pluck(mtof(c[idx % cl] + 24), t, sd * 1.6, 0.020 * hum());
    }
    /* 전환 리스너 */
    if (!half && bar === 3 && i === 8) { i0.riser(t, sd * 8, 0.030); }
    if (!half && bar === 7 && i === 8) { i0.riser(t, sd * 8, 0.034); }
    if (!half && bar === 11 && i === 8) { i0.riser(t, sd * 8, 0.036); }
  }

  /* ═════════════════ 스케줄러 ═════════════════ */
  function stepDur() {
    var sd = 60 / themeOf(want).bpm / 4;
    if (half) { sd *= 0.94; }             /* 하프타임은 아주 살짝 늘어져 긴장을 푼다 */
    return sd;
  }
  function lenOf() { return themeOf(want).bars * 16; }
  function level() {
    var base = themeOf(want).level;
    if (half) { base *= 0.94; }
    if (inten) { base *= 1.04; }
    return base;
  }
  function fadedIn(sec) {
    if (!A || !bgN) { return; }
    var now = A.currentTime;
    try {
      bgN.gain.cancelScheduledValues(now);
      bgN.gain.setValueAtTime(0.0001, now);
      bgN.gain.linearRampToValueAtTime(level(), now + (sec || 0.7));
    } catch (e) { bgN.gain.value = level(); }
  }

  function tick() {
    if (!playing || !A || hidden) { return; }
    var horizon = A.currentTime + 0.18, sd = stepDur(), guard = 0;
    while (nextT < horizon && guard++ < 20) {
      var bar = Math.floor(step / 16), i = step % 16;
      if (dbgSteps.length > 12) { dbgSteps.shift(); }
      dbgSteps.push([step, Math.round(nextT * 1000) / 1000, Math.round(A.currentTime * 1000) / 1000]);
      try {
        if (want === 'lobby') { stepLobby(I, bar, i, nextT, sd); }
        else if (want === 'bigmatch') { stepBig(I, bar, i, nextT, sd); }
        else { stepMatch(I, bar, i, nextT, sd); }
        notes++;
      } catch (e) {
        /* 오디오 미지원이면 조용히 넘어가되 원인은 남긴다(v72 무음 사고 재발 방지) */
        if (errs.length < 8) { errs.push(String((e && e.message) || e)); }
      }
      step = (step + 1) % lenOf();
      nextT += sd;
    }
    if (nextT < A.currentTime - 1) { nextT = A.currentTime + 0.05; }   /* 백그라운드에서 밀렸을 때 */
  }
  function stopTimer() { if (timer) { clearInterval(timer); timer = null; } }

  function begin(name, fadeIn) {
    want = name;
    /* v151b — MP3 음원이 살아 있는 테마면 합성 BGM 은 아예 시작하지 않는다.
       (호진 님 제보 "음원이 두개로 들려" — 화면 복귀·전환에서 둘이 겹쳐 들렸다) */
    if (mp3Ok(name)) { return; }
    if (!ensure()) { return; }
    if (DS.Match && DS.Match.isMuted && DS.Match.isMuted()) { stopTimer(); playing = false; return; }
    if (A.state === 'suspended') {
      try { var pr = A.resume(); if (pr && pr['catch']) { pr['catch'](function () {}); } } catch (e) { /* 무시 */ }
    }
    stopTimer();
    chain();
    step = 0;
    nextT = A.currentTime + 0.12;
    playing = true;
    fadedIn(fadeIn || 0.7);
    timer = setInterval(tick, 30);
    tick();
  }

  /* ═════════════════ v150 — 실제 MP3 BGM 레이어 ═════════════════
     assets/bgm/lobby.mp3 → 로비 · 이적 · 훈련 · 유소년 · 시상식
     assets/bgm/match.mp3 → 경기 중 · 승부차기(빅매치도 같은 경기 트랙)
     · HTMLAudioElement 두 개(루프)를 미리 만들어 두고 **크로스페이드**한다(뚝 끊김 0).
     · 모바일 자동재생 정책 — 첫 제스처 전에는 play() 를 부르지 않고 예약만 하고,
       NotAllowedError 는 '대기'로 두었다가 다음 제스처에서 다시 시도한다(콘솔 에러 0).
     · 음원 로드·디코드 실패에서만 기존 합성 BGM(begin)으로 폴백한다.
     · 음소거(OFF)·화면 숨김은 el.volume 으로 즉시 반영(즉시 정지).
     · 볼륨 0.35~0.45(효과음을 덮지 않는 선) · 효과음 순간 duck(0.34배). */
  var MP3 = {
    /* v191 — v188 에서 바꾼 al-office ogg BGM 을 거두고, v187 까지 쓰던 기존 mp3 로 원복한다
       (호진 님: 이전 BGM 이 낫다). 효과음 18종(js/v188.js)은 그대로 유지. */
    lobby: { url: 'assets/bgm/lobby.mp3', vol: 0.42 },
    match: { url: 'assets/bgm/match.mp3', vol: 0.40 },
    bigmatch: { url: 'assets/bgm/match.mp3', vol: 0.40 }
  };
  var mp3 = { els: {}, want: '', cur: '', fails: {}, err: '', duckU: 0, duckF: 1, tick: null, blocked: 0, tries: 0, alt: {} };

  function bgmAmt() {
    try { if (DS.AudioSettings && DS.AudioSettings.amount) { return DS.AudioSettings.amount('bgm'); } } catch (eBgA) { /* 무시 */ }
    return 1;
  }
  function mp3Ok(name) { return !!MP3[name] && !mp3.fails[name]; }
  function mp3VolOf(name) { return (MP3[name] || MP3.match).vol * (half ? 0.82 : 1) * bgmAmt(); }
  function mp3AnyPlaying() {
    var ks = Object.keys(mp3.els), i, r;
    for (i = 0; i < ks.length; i++) {
      r = mp3.els[ks[i]];
      if (r && !r.el.paused && r.el.volume > 0.01) { return true; }
    }
    return false;
  }
  function ensureAudioEl() {
    if (global.Audio) { return global.Audio; }
    if (global.document && global.document.createElement) {
      return function () { return global.document.createElement('audio'); };
    }
    return null;
  }
  function mp3El(name) {
    var cfg = MP3[name];
    if (!cfg) { return null; }
    if (mp3.els[cfg.url]) { return mp3.els[cfg.url]; }
    var ACtor = ensureAudioEl();
    if (!ACtor) { return null; }
    var el = null;
    try { el = new ACtor(); } catch (e0) { el = null; }
    if (!el) { return null; }
    var rec = { el: el, theme: name, goal: 0, vol: 0, url: cfg.url };
    try {
      el.src = cfg.url;
      el.loop = true;
      el.preload = 'auto';
      el.volume = 0;
      el.setAttribute('playsinline', '');
      el.setAttribute('webkit-playsinline', '');
    } catch (e1) { /* 무시 */ }
    el.addEventListener('error', function () {
      /* v188 — 새 ogg 를 못 열면 이 테마만 alt(기존 mp3)로 한 번 갈아탄다(같은 요소 재사용). */
      if (cfg.alt && !mp3.alt[cfg.url]) {
        var prevU = cfg.url, altU = cfg.alt;
        mp3.alt[prevU] = 1;
        cfg.url = altU; cfg.alt = null;
        delete mp3.els[prevU];
        mp3.els[altU] = rec;
        rec.url = altU;
        try {
          el.src = altU;
          if (el.load) { el.load(); }
          if (mp3.want && mp3Ok(mp3.want)) { mp3Set(mp3.want, 0.25); }
        } catch (eA) { /* 무시 */ }
        return;
      }
      /* 404 · 디코드 실패 · 미지원 = 이 테마는 합성 BGM 으로 폴백(같은 파일로 재시도하지 않는다) */
      var code = (el.error && el.error.code) || 0;
      var keys = Object.keys(MP3), i;
      for (i = 0; i < keys.length; i++) {
        if (MP3[keys[i]].url === cfg.url) { mp3.fails[keys[i]] = true; }
      }
      mp3.err = 'load:' + cfg.url + ':' + code;
      if (mp3.want && !mp3Ok(mp3.want)) { synthResume(mp3.want); }
    });
    mp3.els[cfg.url] = rec;
    return rec;
  }
  /* 재생 잠금(자동재생 정책)은 '대기' — 다음 제스처에서 다시 시도한다. 그 밖의 오류는 폴백. */
  function mp3PlayFail(name, err) {
    var nm = String((err && err.name) || (err && err.message) || err || '');
    if (nm === 'NotAllowedError' || nm === 'AbortError') {
      mp3.blocked++;
      mp3.err = nm;
      return;
    }
    mp3.fails[name] = true;
    mp3.err = nm || 'play';
    if (mp3.want && !mp3Ok(mp3.want)) { synthResume(mp3.want); }
  }
  function mp3Start() {
    if (mp3.tick) { return; }
    mp3.tick = setInterval(mp3Tick, 60);
  }
  function mp3Tick() {
    var now = Date.now();
    var du = mp3.duckU > now;
    var dTarget = du ? 0.34 : 1;
    mp3.duckF = mp3.duckF + (dTarget - mp3.duckF) * (du ? 0.34 : 0.18);
    if (Math.abs(dTarget - mp3.duckF) < 0.01) { mp3.duckF = dTarget; }
    var keys = Object.keys(mp3.els), i, busy = false;
    for (i = 0; i < keys.length; i++) {
      var rec = mp3.els[keys[i]];
      if (!rec || !rec.el) { continue; }
      var g = rec.goal;
      if (rec.theme === mp3.cur && mp3.duckF < 0.999) { g = g * mp3.duckF; }
      var v = rec.vol, step = 0.40 * 0.06 / 0.55;          /* 약 0.55초에 0 → 0.40 */
      if (v < g) { v = Math.min(g, v + step); } else if (v > g) { v = Math.max(g, v - step); }
      rec.vol = v;
      try { rec.el.volume = Math.max(0, Math.min(1, v)); } catch (e1) { /* 무시 */ }
      if (rec.goal <= 0.0001 && rec.vol <= 0.0012 && !rec.el.paused) {
        try { rec.el.pause(); } catch (e2) { /* 무시 */ }
        busy = false;
      }
      if (Math.abs(rec.vol - rec.goal) > 0.0006) { busy = true; }
    }
    if (!busy && mp3.duckF === dTarget) {
      clearInterval(mp3.tick);
      mp3.tick = null;
    }
  }
  /* MP3 레이어 재생/전환 — 이전 트랙은 같은 시간에 페이드아웃(크로스페이드) */
  function mp3Set(name, fadeSec) {
    if (!MP3[name]) { name = 'match'; }
    if (!mp3Ok(name)) { synthResume(name); return false; }
    var rec = mp3El(name);
    if (!rec) { mp3.fails[name] = true; synthResume(name); return false; }
    rec.theme = name;
    mp3.want = name;
    /* v151b — 어떤 경로로든 MP3 가 켜지면 합성 BGM 은 즉시 내린다(2중 재생 방지) */
    if (playing) { synthHalt(0.15); }
    if (!unlocked) { return true; }               /* 첫 제스처 전: 예약만 */
    if (hidden) { return true; }
    if (DS.Match && DS.Match.isMuted && DS.Match.isMuted()) { rec.goal = 0; return true; }
    /* v192 — BGM 토글 OFF/볼륨 0 이면 재생하지 않고 목표 볼륨만 0으로 둔다. */
    if (!bgmAmt()) { rec.goal = 0; mp3.cur = name; return true; }
    var keys = Object.keys(mp3.els), i;
    for (i = 0; i < keys.length; i++) {
      if (mp3.els[keys[i]] !== rec) { mp3.els[keys[i]].goal = 0; }
    }
    if (rec.el.paused) {
      mp3.tries++;
      var pr = null;
      try { pr = rec.el.play(); } catch (e1) { pr = null; }
      if (pr && pr['catch']) {
        pr['catch'](function (err) { mp3PlayFail(name, err); });
      } else if (!pr) {
        mp3PlayFail(name, 'no-promise');
      }
    }
    rec.goal = mp3VolOf(name);
    mp3.cur = name;
    mp3Start();
    return true;
  }
  function mp3Halt(fadeSec) {
    var keys = Object.keys(mp3.els), i;
    for (i = 0; i < keys.length; i++) {
      mp3.els[keys[i]].goal = 0;
    }
    mp3.cur = '';
    mp3Start();
  }
  function mp3Silence() {
    var keys = Object.keys(mp3.els), i;
    for (i = 0; i < keys.length; i++) {
      var rec = mp3.els[keys[i]];
      rec.goal = 0; rec.vol = 0;
      try { rec.el.volume = 0; rec.el.pause(); } catch (e1) { /* 무시 */ }
    }
    mp3.cur = '';
  }
  /* 합성 BGM 정지(MP3 레이어는 건드리지 않는다) */
  function synthHalt(fadeOut) {
    gen++;
    stopTimer();
    playing = false;
    if (A && bgN) {
      var now = A.currentTime, f = Math.max(0.05, (fadeOut || 0.4) / 3);
      try {
        bgN.gain.cancelScheduledValues(now);
        bgN.gain.setTargetAtTime(0.0001, now, f);
      } catch (e1) { /* 무시 */ }
    }
  }
  /* 폴백 — MP3 를 못 쓰는 테마만 기존 합성 BGM 으로 */
  function synthResume(name) {
    if (!THEMES[name]) { name = 'match'; }
    want = name;
    if (DS.Match && DS.Match.isMuted && DS.Match.isMuted()) { return; }
    if (want === name && playing && !hidden) { return; }
    if (!unlocked && !A) { playing = false; return; }
    gen++;
    begin(name, 0.6);
  }

  /* ── 공개 API ── */
  function play(name, fadeOut) {
    if (!name) { return; }
    if (!THEMES[name]) { name = 'match'; }
    var prev = want;
    want = name;
    /* v150 — 실제 음원(MP3)이 주. 같은 테마가 이미 흐르고 있으면 아무것도 하지 않는다. */
    if (mp3Ok(name)) {
      if (playing) { synthHalt(fadeOut || 0.5); }
      if (mp3.want === name && mp3.cur === name && mp3AnyPlaying()) { return; }
      mp3Set(name, 0.8);
      return;
    }
    /* ── 폴백: 기존 합성 BGM (음원 로드 실패 시에만) ── */
    mp3.want = name;
    if (prev === name && playing && !hidden) { return; }
    /* 아직 사용자 제스처가 없으면 컨텍스트를 만들지 않고 예약만 해 둔다 */
    if (!unlocked && !A) {
      playing = false;
      return;
    }
    if (playing && fadeOut > 0 && A && bgN) {
      var my = ++gen;
      try {
        var now = A.currentTime;
        bgN.gain.cancelScheduledValues(now);
        bgN.gain.setTargetAtTime(0.0001, now, Math.max(0.05, fadeOut / 3));
      } catch (e) { /* 무시 */ }
      stopTimer();
      playing = false;
      global.setTimeout(function () {
        if (my !== gen) { return; }
        begin(name, 0.55);
      }, Math.round(fadeOut * 1000));
      return;
    }
    gen++;
    begin(name, 0.7);
  }
  function stop(fadeOut) {
    want = '';
    mp3.want = '';
    mp3Halt(fadeOut || 0.4);
    synthHalt(fadeOut || 0.4);
  }
  /* 하프타임 — 부드러운 필터 다운(고역을 걷어내고 편성을 얇게) */
  function setHalf(v) {
    var h = !!v;
    if (h === half) { return; }
    half = h;
    /* v150 — MP3 레이어는 필터를 걷어낼 수 없으니 하프타임엔 볼륨만 살짝 낮춘다 */
    var mrec = mp3.cur ? mp3.els[(MP3[mp3.cur] || MP3.match).url] : null;
    if (mrec) { mrec.goal = mp3VolOf(mp3.cur); mp3Start(); }
    if (!A || !tone) { return; }
    var now = A.currentTime, T = themeOf(want), hi = Math.max(5200, T.tone - 300);
    try {
      tone.frequency.cancelScheduledValues(now);
      tone.frequency.setValueAtTime(tone.frequency.value, now);
      tone.frequency.linearRampToValueAtTime(half ? 2400 : hi, now + 0.60);
      if (bgN) {
        bgN.gain.cancelScheduledValues(now);
        bgN.gain.setTargetAtTime(playing ? level() : 0.0001, now, 0.18);
      }
    } catch (e) { /* 무시 */ }
  }
  /* v100 — 클라이맥스 레이어. 'climax' 면 16분 하이햇·클랩·브라스 옥타브 겹침이 켜진다.
     'normal' 로 돌리면 다음 마디부터 원래 편성으로 돌아온다(체인 재생성 없음 = 끊김 0). */
  function setIntensity(v) {
    var c = (v === 'climax' || v === 1 || v === true);
    if (c === inten) { return c; }
    inten = c;
    if (net && net.drums) {
      try { net.drums.gain.setTargetAtTime(themeOf(want).drumGain * (inten ? 1.06 : 1), A.currentTime, 0.25); } catch (e) { /* 무시 */ }
    }
    if (A && bgN && playing) {
      try { bgN.gain.setTargetAtTime(level(), A.currentTime, 0.30); } catch (e) { /* 무시 */ }
    }
    return inten;
  }
  function duck(ms) {
    /* v150 — MP3 레이어도 같은 시간 동안 볼륨을 낮춘다(효과음이 또렷하게) */
    var holdMs = Math.max(180, (ms || 600));
    if (mp3.cur) {
      mp3.duckU = Math.max(mp3.duckU, Date.now() + holdMs);
      mp3Start();
    }
    if (!playing || !A || !duckN) { return; }
    var now = A.currentTime, hold = Math.max(0.18, (ms || 600) / 1000);
    try {
      /* 지금 값이 아니라 '덕킹 레벨'을 기준으로 다시 건다 — 연속 덕킹에서도 값이 튀지 않는다 */
      duckN.gain.cancelScheduledValues(now);
      duckN.gain.setValueAtTime(duckN.gain.value > 0.9 ? 1 : duckN.gain.value, now);
      duckN.gain.linearRampToValueAtTime(0.34, now + 0.06);
      duckN.gain.setValueAtTime(0.34, now + hold);
      duckN.gain.linearRampToValueAtTime(1, now + hold + 0.35);
    } catch (e) { /* 무시 */ }
  }
  /* v192 — 사운드 설정 팝업에서 BGM 볼륨/ON-OFF 를 바꾸면 MP3 목표 볼륨을 즉시 반영한다. */
  function refreshVolume() {
    if (DS.Match && DS.Match.isMuted && DS.Match.isMuted()) { return; }
    if (mp3.cur && mp3Ok(mp3.cur)) {
      var rec = mp3El(mp3.cur);
      if (rec) {
        rec.goal = mp3VolOf(mp3.cur);
        if (rec.goal > 0 && rec.el.paused && unlocked && !hidden) {
          var pr = null;
          try { pr = rec.el.play(); } catch (eRv) { pr = null; }
          if (pr && pr['catch']) { pr['catch'](function (err) { mp3PlayFail(mp3.cur, err); }); }
        }
        mp3Start();
      }
    }
    if (A && bgN && playing) {
      try { bgN.gain.setTargetAtTime(level(), A.currentTime, 0.04); } catch (eRv2) { /* 무시 */ }
    }
  }
  function refreshMute() {
    var muted = !!(DS.Match && DS.Match.isMuted && DS.Match.isMuted());
    if (muted) {
      /* OFF — 즉시 정지(MP3·합성 모두) */
      stopTimer();
      playing = false;
      mp3Silence();
      return;
    }
    /* ON — 지금 화면(모드)에 맞는 BGM 을 이어서 */
    if (mp3.want && mp3Ok(mp3.want)) {
      mp3.cur = '';
      mp3Set(mp3.want, 0.6);
      return;
    }
    if (want && !hidden) { begin(want, 0.6); }
  }
  function onHide() {
    if (hidden) { return; }
    hidden = true;
    stopTimer();
    /* v150 — MP3 도 함께 멈춘다(백그라운드에서 계속 흐르지 않게) */
    if (mp3.cur) { mp3Halt(0.12); }
    if (!A) { return; }
    try {
      var now = A.currentTime;
      if (bgN) {
        bgN.gain.cancelScheduledValues(now);
        bgN.gain.setTargetAtTime(0.0001, now, 0.04);
      }
    } catch (e) { /* 무시 */ }
    global.setTimeout(function () {
      if (!hidden || !A || !A.suspend) { return; }
      try { A.suspend(); } catch (e) { /* 무시 */ }
    }, 160);
  }
  function onShow() {
    if (!hidden) { return; }
    hidden = false;
    /* v151b — 복귀할 때 오디오 컨텍스트는 **효과음(match.js SND)** 이 같이 쓰므로 먼저 되살린다. */
    if (A && A.state === 'suspended') {
      try { var pr = A.resume(); if (pr && pr['catch']) { pr['catch'](function () {}); } } catch (e) { /* 무시 */ }
    }
    /* v151b — MP3 가 살아 있으면 MP3 만 재생하고 나간다.
       예전엔 mp3Set() 뒤에 return 이 없어 아래 begin() 까지 실행되어
       복귀할 때마다 MP3 + 합성 BGM 이 겹쳐 들렸다(호진 님 제보 "음원이 두개로 들려"). */
    if (mp3.want && mp3Ok(mp3.want)) {
      mp3Set(mp3.want, 0.5);
      if (playing) { synthHalt(0.1); }
      return;
    }
    if (DS.Match && DS.Match.isMuted && DS.Match.isMuted()) { return; }
    if (want) { begin(want, 0.5); }
  }
  function unlock() {
    unlocked = true;
    if (DS.Match && DS.Match.isMuted && DS.Match.isMuted()) {
      if (DS.Match.audioUnlock) { try { DS.Match.audioUnlock(); } catch (e) { /* 무시 */ } }
      return;
    }
    /* MP3 는 AudioContext 없이도 재생된다 — 컨텍스트 생성 실패와 무관하게 먼저 시도 */
    if (mp3.want && mp3Ok(mp3.want)) { mp3Set(mp3.want, 0.8); }
    if (!ensure()) { return; }
    if (!mp3.want && want) { begin(want, 0.8); }
  }
  function state() {
    var muted = !!(DS.Match && DS.Match.isMuted && DS.Match.isMuted());
    var T = themeOf(want);
    var keys0 = Object.keys(mp3.els), mi = 0, mEl = null;
    for (mi = 0; mi < keys0.length; mi++) {
      if (mp3.cur && keys0[mi] === (MP3[mp3.cur] || MP3.match).url) { mEl = mp3.els[keys0[mi]]; }
    }
    return {
      layer: (mp3.cur && mp3AnyPlaying()) ? 'mp3' : (playing ? 'synth' : 'none'),
      mp3: mEl ? { url: mEl.url, paused: mEl.el.paused, vol: Math.round(mEl.vol * 1000) / 1000,
        t: Math.round((mEl.el.currentTime || 0) * 10) / 10, dur: Math.round((mEl.el.duration || 0) * 10) / 10,
        ready: mEl.el.readyState, loop: !!mEl.el.loop } : null,
      theme: want, playing: !!playing, half: !!half, muted: muted, intensity: inten ? 'climax' : 'normal',
      bgmAmount: Math.round(bgmAmt() * 100) / 100,
      ctx: A ? A.state : 'none', gain: bgN ? Math.round(bgN.gain.value * 100) / 100 : 0,
      duck: duckN ? Math.round(duckN.gain.value * 100) / 100 : 0,
      step: step, notes: notes, unlocked: unlocked, hidden: hidden,
      bars: T.bars, bpm: T.bpm, title: T.title, comp: net && net.comp ? Math.round(net.comp.reduction * 10) / 10 : 0
    };
  }
  /* QA — 지금 BGM이 실제로 소리를 내고 있는지 수치로 본다 (RMS/피크) */
  function meter() {
    if (!A || !bgN) { return null; }
    if (!an) { an = A.createAnalyser(); an.fftSize = 2048; bgN.connect(an); }
    var buf = new Float32Array(an.fftSize), i, v, pk = 0, sum = 0;
    an.getFloatTimeDomainData(buf);
    for (i = 0; i < buf.length; i++) { v = Math.abs(buf[i]); if (v > pk) { pk = v; } sum += v * v; }
    return { rms: Math.round(Math.sqrt(sum / buf.length) * 10000) / 10000, peak: Math.round(pk * 1000) / 1000 };
  }
  /* QA — 테마·악보 구조(마디 수 · 구간 · 화음 · 멜로디 밀도) */
  function score() {
    var i, j, u = 0, seen = {}, secs = {}, mel = [], sizes = [];
    for (i = 0; i < LOB.length; i++) {
      sizes.push(LOB[i].c.length);
      var n2 = 0;
      for (j = 0; j < LOB[i].m.length; j++) { if (LOB[i].m[j]) { n2++; } }
      mel.push(n2);
      secs[LOB_SEC.charAt(i)] = (secs[LOB_SEC.charAt(i)] || 0) + 1;
      var k = LOB[i].m.join(',');
      if (!seen[k]) { seen[k] = 1; u++; }
    }
    return {
      version: 'v100',
      themes: Object.keys(THEMES),
      bars: { lobby: LOB.length, match: MAT_C.length, bigmatch: BIG_C.length },
      bpm: { lobby: THEMES.lobby.bpm, match: THEMES.match.bpm, bigmatch: THEMES.bigmatch.bpm },
      secs: secs, chordSizes: sizes, melNotes: mel, uniqMel: u,
      level: { lobby: THEMES.lobby.level, match: THEMES.match.level, bigmatch: THEMES.bigmatch.level }
    };
  }

  DS.Bgm = {
    play: play, stop: stop, setHalf: setHalf, setIntensity: setIntensity, duck: duck, refreshMute: refreshMute, refreshVolume: refreshVolume,
    unlock: unlock, onHide: onHide, onShow: onShow, state: state, meter: meter, score: score,
    /* v150 QA — 실제 MP3 레이어 상태(엘리먼트별 재생·볼륨·준비상태·오류) */
    v150: function () {
      var keys = Object.keys(mp3.els), out = [], i;
      for (i = 0; i < keys.length; i++) {
        var r = mp3.els[keys[i]];
        out.push({
          url: r.url, theme: r.theme, vol: Math.round(r.vol * 1000) / 1000, goal: Math.round(r.goal * 1000) / 1000,
          paused: !!r.el.paused, t: Math.round((r.el.currentTime || 0) * 10) / 10,
          dur: Math.round((r.el.duration || 0) * 10) / 10, ready: r.el.readyState, loop: !!r.el.loop,
          err: (r.el.error && r.el.error.code) || 0, network: (r.el.networkState === undefined ? -1 : r.el.networkState)
        });
      }
      return {
        layer: (mp3.cur && mp3AnyPlaying()) ? 'mp3' : (playing ? 'synth' : 'none'),
        cur: mp3.cur, want: mp3.want, theme: want, synth: !!playing,
        unlocked: unlocked, hidden: hidden, blocked: mp3.blocked, tries: mp3.tries,
        fails: mp3.fails, err: mp3.err, duck: Math.round(mp3.duckF * 100) / 100,
        muted: !!(DS.Match && DS.Match.isMuted && DS.Match.isMuted()),
        half: !!half, els: out
      };
    },
    /* v100 QA — 출력 체인 실물 계측(게인·필터·출력 레벨). 노드는 넘기지 않고 숫자만 */
    qaChain: function () {
      if (!A || !net) { return null; }
      return {
        ctx: A.state, sr: A.sampleRate, t: Math.round(A.currentTime * 100) / 100,
        pumpA: Math.round(net.pumpA.gain.value * 1000) / 1000,
        pumpB: Math.round(net.pumpB.gain.value * 1000) / 1000,
        drums: Math.round(net.drums.gain.value * 1000) / 1000,
        tone: Math.round(net.tone.frequency.value), master: Math.round(net.master.gain.value * 1000) / 1000,
        duck: Math.round(duckN.gain.value * 1000) / 1000, bg: Math.round(bgN.gain.value * 1000) / 1000,
        destIsCtxDest: dest === A.destination, step: step, notes: notes, errs: errs.slice(),
        calls: dbgCalls, byInst: DBG, steps: dbgSteps.slice(-6)
      };
    },
    /* v100 QA — 경로별 시험: 1) 직접 2) 로우패스 경유 3) 엔벨로프+패닝 경유 */
    qaPath: function (mode) {
      if (!A || !net) { return null; }
      var t = A.currentTime + 0.02, o = A.createOscillator(), g = A.createGain();
      o.type = 'sawtooth'; o.frequency.value = 330;
      if (mode === 1) { g.gain.value = 0.08; o.connect(g); g.connect(net.pumpA); }
      else if (mode === 2) {
        var lp = A.createBiquadFilter(); lp.type = 'lowpass'; lp.frequency.value = 1800; lp.Q.value = 0.7;
        g.gain.value = 0.08; o.connect(g); g.connect(lp); lp.connect(net.pumpA);
      } else if (mode === 3) {
        var lp2 = A.createBiquadFilter(), out = A.createGain(), pn = A.createStereoPanner();
        lp2.type = 'lowpass'; lp2.Q.value = 0.7;
        lp2.frequency.setValueAtTime(430, t); lp2.frequency.linearRampToValueAtTime(1350, t + 0.3);
        out.gain.setValueAtTime(0.0001, t); out.gain.linearRampToValueAtTime(0.08, t + 0.05);
        pn.pan.value = -0.5;
        o.connect(g); g.gain.value = 0.5; g.connect(lp2); lp2.connect(out); out.connect(pn); pn.connect(net.pumpA);
      }
      o.start(t); o.stop(t + 0.6);
      return mode;
    },
    /* v100 QA — 악기 하나씩 직접 울려 본다(무음 원인 추적) */
    qaInst: function (name) {
      if (!A || !I) { return null; }
      var t = A.currentTime + 0.02, n = 0;
      try {
        if (name === 'pad') { I.pad([53, 57, 60, 64, 67], t, 1.2, 0.06); n = 1; }
        else if (name === 'ep') { I.epiano([53, 57, 60], t, 0.9, 0.05); n = 1; }
        else if (name === 'pluck') { I.pluck(mtof(72), t, 0.5, 0.09); n = 1; }
        else if (name === 'bell') { I.bell(mtof(84), t, 1.0, 0.08); n = 1; }
        else if (name === 'bass') { I.bass(mtof(41), t, 0.6, 0.2); n = 1; }
        else if (name === 'padLong') { I.pad([53, 57, 60, 64, 67], t, 0.15 * 16.2, 0.034); n = 1; }
        else if (name === 'epi2') { I.epiano([53, 57, 60, 64, 67], t, 0.15 * 9.0, 0.037); n = 1; }
        else if (name === 'mel') { I.pluck(mtof(69), t, 0.15 * 3.2, 0.042); I.bell(mtof(81), t, 0.15 * 5.0, 0.019); n = 1; }
        return { ok: n, at: Math.round(t * 100) / 100 };
      } catch (e) { return { ok: 0, err: String((e && e.message) || e) }; }
    },
    /* v100 QA — 지정한 오프셋(초) 뒤에 플럭 하나를 예약해 본다(스케줄러 재현) */
    qaAt: function (off) {
      if (!A || !I) { return null; }
      var t = A.currentTime + (off || 0.02);
      I.pluck(mtof(76), t, 0.4, 0.09);
      return Math.round(t * 1000) / 1000;
    },
    /* v100 QA — 체인 끝에 시험음을 넣어 실제로 나오는지 확인 */
    qaBeep: function (ms) {
      if (!A || !net) { return null; }
      var o = A.createOscillator(), g = A.createGain();
      o.type = 'sine'; o.frequency.value = 440; g.gain.value = 0.12;
      o.connect(g); g.connect(net.pumpA);
      o.start(); o.stop(A.currentTime + (ms || 400) / 1000);
      return true;
    },
    /* v100 QA — 시안 A 엔진 마커 */
    v100: function () {
      return {
        engine: 'plan-A', themes: Object.keys(THEMES), sidechain: !!(net && net.pumpA),
        vibrato: true, phoneEq: !!(net && net.tone), limiter: !!(net && net.lim),
        intensity: inten ? 'climax' : 'normal', half: half, theme: want, playing: playing, bars: themeOf(want).bars
      };
    }
  };

  /* 첫 사용자 제스처에서 오디오 문을 연다 (모바일 자동재생 정책) */
  function onFirst() {
    if (unlocked) { return; }
    offGesture();
    unlock();
  }
  /* v150 — 자동재생이 거절됐던 경우(blocked), 다음 터치에서 조용히 다시 시도한다 */
  function onGestureRetry() {
    if (!unlocked || hidden) { return; }
    if (!mp3.want || mp3AnyPlaying()) { return; }
    if (DS.Match && DS.Match.isMuted && DS.Match.isMuted()) { return; }
    mp3Set(mp3.want, 0.5);
  }
  var GEST = ['pointerdown', 'touchstart', 'mousedown', 'click', 'keydown'];
  function offGesture() {
    var i;
    for (i = 0; i < GEST.length; i++) {
      try { global.removeEventListener(GEST[i], onFirst, true); } catch (e) { /* 무시 */ }
    }
  }
  (function bind() {
    var i;
    for (i = 0; i < GEST.length; i++) {
      try { global.addEventListener(GEST[i], onFirst, true); } catch (e) { /* 무시 */ }
    }
    try { global.addEventListener('click', onGestureRetry, true); } catch (e3) { /* 무시 */ }
    if (global.document && global.document.addEventListener) {
      global.document.addEventListener('visibilitychange', function () {
        if (global.document.visibilityState === 'hidden') { onHide(); } else { onShow(); }
      });
      global.addEventListener('pagehide', onHide);
      global.addEventListener('pageshow', onShow);
    }
  })();

})(window);
