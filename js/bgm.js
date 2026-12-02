/*! 꼬마일레븐 FC v56 — BGM (Web Audio 합성 · 외부 음원 0)
    ─ 오디오 엔진: 마스터 컴프레서(DynamicsCompressor) + 핑퐁 딜레이 · 짧은 스테레오 리버브 샌드 버스
      → 음압이 균형 잡히고 평평한 전자음 대신 공간감 있는 사운드트랙이 된다.
    ─ 드럼: 킥(피치 스윕 + 클릭/바디) · 스네어(필터드 노이즈 + 톤 바디) · 하이햇(고역 노이즈 엔벨로프)
    ─ 로비 테마: F장조 100BPM **32마디 A-B-C-A'** — 따뜻한 9th 패드 + 일렉피아노 컴핑·8분 아르페지오
      + 부드러운 베이스/림/셰이커 + 귀에 감기는 플럭·벨 멜로디(4마디 프레이즈 4개). C구간은 브레이크다운.
    ─ 경기 테마: A단조 132BPM **16마디 A-B**, 드라이빙 신스 베이스 + 리듬 기타/플럭 아르페지오
      + 옥타브 스타디움 리드. 하프타임엔 필터를 부드럽게 내리고 편성을 가볍게 한다.
    ─ AudioContext는 경기 사운드(match.js SND)가 만든 것을 그대로 빌려 쓴다(중복 생성·누수 없음).
      음소거(dot-soccer-mute)는 SND 마스터 게인 하나로 함께 꺼진다.
    ─ 첫 사용자 제스처에서 resume, 탭 비활성/백그라운드에서 자동 일시정지 → 복귀 시 재개.
    ─ 효과음(휘슬·골·카드 컷인) 순간에는 볼륨을 잠깐 덕킹한다. */
(function (global) {
  'use strict';

  var DS = global.DS = global.DS || {};

  /* 테마별 기본 음량 — v56: 경기 BGM을 또렷하게 올리고(0.62→0.82), 로비도 피로 없이
     들리도록 살짝 올린다(0.60→0.68). 경기 사운드(SFX)는 master 0.85 그대로. */
  var BASE = { lobby: 0.68, match: 0.82 };
  var BPM = { lobby: 100, match: 132 };
  var LEN = 256;                 /* 경기: 16분음표 × 16 × 16마디 = 루프 한 바퀴 */
  var LOB_BARS = 32;             /* v56 로비: A(8) - B(8) - C(8) - A'(8) 32마디 = 512스텝 */
  function lenOf() { return want === 'lobby' ? LOB_BARS * 16 : LEN; }

  var A = null, dest = null;     /* 빌려 쓴 AudioContext · 마스터 게인(음소거 담당) */
  var busIn = null, comp = null, tone = null, duckN = null, bgN = null;
  var sendD = null, sendR = null, dL = null, dR = null;
  var an = null;                 /* QA용 미터 */
  var nb = null, ir = null;      /* 노이즈 버퍼 · 리버브 임펄스 */
  var timer = null, nextT = 0, step = 0;
  var want = '', playing = false, half = false;
  var gen = 0, notes = 0, hidden = false, unlocked = false;

  /* ── 음이름 → 주파수 ── */
  var PC = { C: 0, D: 2, E: 4, F: 5, G: 7, A: 9, B: 11 };
  function nn(s) {
    var m = /^([A-Ga-g])(#|b)?(-?\d)$/.exec(s);
    if (!m) { return 60; }
    var v = PC[m[1].toUpperCase()] + (m[2] === '#' ? 1 : (m[2] === 'b' ? -1 : 0));
    return v + (parseInt(m[3], 10) + 1) * 12;
  }
  function mtof(m) { return 440 * Math.pow(2, (m - 69) / 12); }
  function chord(list) { var out = [], i; for (i = 0; i < list.length; i++) { out.push(nn(list[i])); } return out; }
  /* 'A4 C5 - E5' → [69, 72, 0, 76] (0 = 쉼표) */
  function seq(s) {
    var p = s.split(' '), out = [], i;
    for (i = 0; i < p.length; i++) { out.push(!p[i] || p[i] === '-' ? 0 : nn(p[i])); }
    return out;
  }

  /* ═════════════════ 악보 ═════════════════ */
  /* v56 로비 — F장조 32마디 A-B-C-A'
       A (1~8)   Fmaj9 · Dm9 · B♭maj9 · C13 · Am9 · Dm9 · Gm9 · C13
                 따뜻한 9th 패드 + 일렉피아노 컴핑 + 부드러운 베이스 + 8분 아르페지오 + 4마디 멜로디
       B (9~16)  같은 화성을 한 옥타브 위 멜로디로 → B♭maj9 · Am7 · Gm9 · C9 · Fmaj9 · Dm9 · Gm9 · C13
                 드럼·아르페지오가 살아나고 멜로디에 옥타브 아래 겹침(두껍게)
       C (17~24) 브레이크다운 — Dm9 · B♭maj9 · F/A · C9 · Gm9 · Am7 · B♭maj9 · C13
                 패드 + 벨 멜로디만 남기는 숨 고르기(오래 들어도 지겹지 않게)
       A' (25~32) 풀 편성 + 멜로디 옥타브 겹침 + 마지막 두 마디 턴어라운드          */
  var LOB = [
    /* A — 1~8 */
    { b: 'F2', c: chord(['F3', 'A3', 'C4', 'E4', 'G4']), m: seq('A4 - C5 E5 - D5 C5 -') },
    { b: 'D2', c: chord(['D3', 'F3', 'A3', 'C4', 'E4']), m: seq('D5 - F5 A5 - G5 F5 -') },
    { b: 'Bb1', c: chord(['Bb2', 'D3', 'F3', 'A3', 'C4']), m: seq('F5 - D5 Bb4 - D5 F5 -') },
    { b: 'C2', c: chord(['C3', 'E3', 'G3', 'Bb3', 'D4']), m: seq('E5 - G5 Bb5 - A5 G5 -') },
    { b: 'A1', c: chord(['A2', 'C3', 'E3', 'G3', 'B3']), m: seq('C5 - E5 A5 - G5 E5 -') },
    { b: 'D2', c: chord(['D3', 'F3', 'A3', 'C4', 'E4']), m: seq('F5 - A5 D6 - C6 A5 -') },
    { b: 'G1', c: chord(['G2', 'Bb2', 'D3', 'F3', 'A3']), m: seq('Bb5 - A5 G5 - F5 D5 -') },
    { b: 'C2', c: chord(['C3', 'E3', 'G3', 'Bb3', 'D4']), m: seq('E5 - G5 - C6 - - -') },
    /* B — 9~16 */
    { b: 'Bb1', c: chord(['Bb2', 'D3', 'F3', 'A3', 'C4']), m: seq('D6 - C6 A5 - F5 A5 -') },
    { b: 'A1', c: chord(['A2', 'C3', 'E3', 'G3', 'B3']), m: seq('C6 - A5 E5 - C5 E5 -') },
    { b: 'G1', c: chord(['G2', 'Bb2', 'D3', 'F3', 'A3']), m: seq('D6 - Bb5 G5 - D5 G5 -') },
    { b: 'C2', c: chord(['C3', 'E3', 'G3', 'Bb3', 'D4']), m: seq('E6 - D6 Bb5 - G5 E5 -') },
    { b: 'F2', c: chord(['F3', 'A3', 'C4', 'E4', 'G4']), m: seq('F6 - E6 C6 - A5 C6 -') },
    { b: 'D2', c: chord(['D3', 'F3', 'A3', 'C4', 'E4']), m: seq('D6 - A5 F5 - D5 F5 -') },
    { b: 'G1', c: chord(['G2', 'Bb2', 'D3', 'F3', 'A3']), m: seq('Bb5 - D6 G5 - Bb5 D6 -') },
    { b: 'C2', c: chord(['C3', 'E3', 'G3', 'Bb3', 'D4']), m: seq('C6 - - E6 - D6 C6 -') },
    /* C — 17~24 브레이크다운(벨 멜로디) */
    { b: 'D2', c: chord(['D3', 'F3', 'A3', 'E4']), m: seq('A5 - - - F5 - D5 -') },
    { b: 'Bb1', c: chord(['Bb2', 'D3', 'F3', 'C4']), m: seq('F5 - - - D5 - Bb4 -') },
    { b: 'A1', c: chord(['A2', 'C3', 'F3', 'E4']), m: seq('C5 - - - A4 - F4 -') },
    { b: 'C2', c: chord(['C3', 'E3', 'G3', 'Bb3']), m: seq('G4 - - - C5 - E5 -') },
    { b: 'G1', c: chord(['G2', 'Bb2', 'D3', 'F3']), m: seq('D5 - - - Bb4 - G4 -') },
    { b: 'A1', c: chord(['A2', 'C3', 'E3', 'G3']), m: seq('A4 - - - C5 - E5 -') },
    { b: 'Bb1', c: chord(['Bb2', 'D3', 'F3', 'A3']), m: seq('F5 - - - D5 - Bb4 -') },
    { b: 'C2', c: chord(['C3', 'E3', 'G3', 'Bb3']), m: seq('E5 - - G5 - - C6 -') },
    /* A' — 25~32 (A를 다시, 더 두껍게 · 마지막 두 마디 턴어라운드) */
    { b: 'F2', c: chord(['F3', 'A3', 'C4', 'E4', 'G4']), m: seq('A4 - C5 E5 - D5 C5 -') },
    { b: 'D2', c: chord(['D3', 'F3', 'A3', 'C4', 'E4']), m: seq('D5 - F5 A5 - G5 F5 -') },
    { b: 'Bb1', c: chord(['Bb2', 'D3', 'F3', 'A3', 'C4']), m: seq('F5 - D5 Bb4 - D5 F5 -') },
    { b: 'C2', c: chord(['C3', 'E3', 'G3', 'Bb3', 'D4']), m: seq('E5 - G5 Bb5 - A5 G5 -') },
    { b: 'A1', c: chord(['A2', 'C3', 'E3', 'G3', 'B3']), m: seq('C5 - E5 A5 - C6 A5 -') },
    { b: 'D2', c: chord(['D3', 'F3', 'A3', 'C4', 'E4']), m: seq('D6 - C6 A5 - F5 A5 -') },
    { b: 'G1', c: chord(['G2', 'Bb2', 'D3', 'F3', 'A3']), m: seq('G5 - Bb5 D6 - C6 Bb5 -') },
    { b: 'C2', c: chord(['C3', 'E3', 'G3', 'Bb3', 'D4']), m: seq('A5 - G5 E5 - C5 - -') }
  ];
  /* 구간 — 8마디씩 A · B · C(브레이크다운) · A' */
  var LOB_SEC = 'AAAAAAAABBBBBBBBCCCCCCCCDDDDDDDD';
  /* 8분 아르페지오 순서(화음 인덱스) — 9th까지 훑고 내려온다 */
  var LOB_ARP = [0, 2, 1, 3, 2, 4, 3, 1];

  /* 경기 — A단조 16마디: A(1~8) Am Am F G Am C F G
     B(9~16) Dm Am F G Am F G E (긴장 → Am 복귀) */
  var MAT = [
    { r: 33, c: chord(['A3', 'C4', 'E4']), l: seq('A4 C5') },           /* Am */
    { r: 33, c: chord(['A3', 'C4', 'E4']), l: seq('A4 -') },
    { r: 29, c: chord(['F3', 'A3', 'C4']), l: seq('F4 A4') },           /* F  */
    { r: 31, c: chord(['G3', 'B3', 'D4']), l: seq('G4 B4') },           /* G  */
    { r: 33, c: chord(['A3', 'C4', 'E4']), l: seq('A4 E5') },
    { r: 36, c: chord(['C4', 'E4', 'G4']), l: seq('E5 C5') },           /* C  */
    { r: 29, c: chord(['F3', 'A3', 'C4']), l: seq('F4 A4') },
    { r: 31, c: chord(['G3', 'B3', 'D4']), l: seq('G4 D5') },
    { r: 38, c: chord(['D3', 'F3', 'A3']), l: seq('D5 F5') },           /* Dm */
    { r: 33, c: chord(['A3', 'C4', 'E4']), l: seq('E5 C5') },
    { r: 29, c: chord(['F3', 'A3', 'C4']), l: seq('A4 C5') },
    { r: 31, c: chord(['G3', 'B3', 'D4']), l: seq('B4 D5') },
    { r: 33, c: chord(['A3', 'C4', 'E4']), l: seq('A4 E5') },
    { r: 29, c: chord(['F3', 'A3', 'C4']), l: seq('F4 A4') },
    { r: 31, c: chord(['G3', 'B3', 'D4']), l: seq('G4 B4') },
    { r: 40, c: chord(['E3', 'G#3', 'B3']), l: seq('E5 -') }            /* E7 → Am */
  ];
  var MAT_BS = [0, 0, 12, 0, 7, 0, 12, 10];       /* 8분음표 8개 — 루트·옥타브·5도 드라이빙 */
  var MAT_ARP = [0, 1, 2, 3, 4, 5, 4, 3, 0, 2, 4, 5, 3, 1, 2, 4];

  /* ═════════════════ 그래프 ═════════════════ */
  function makeNoise() {
    var n = Math.floor(A.sampleRate * 1.2), i, buf = A.createBuffer(1, n, A.sampleRate), d = buf.getChannelData(0);
    for (i = 0; i < n; i++) { d[i] = Math.random() * 2 - 1; }
    return buf;
  }
  /* 짧은 스테레오 리버브 — 지수 감쇠 노이즈 임펄스(외부 IR 없음) */
  function makeIR() {
    var sr = A.sampleRate, len = Math.floor(sr * 1.05), ch, i;
    var buf = A.createBuffer(2, len, sr);
    for (ch = 0; ch < 2; ch++) {
      var d = buf.getChannelData(ch), pre = Math.floor(sr * 0.014);
      for (i = 0; i < len; i++) {
        if (i < pre) { d[i] = 0; continue; }
        var t = (i - pre) / (len - pre);
        d[i] = (Math.random() * 2 - 1) * Math.pow(1 - t, 2.7) * (ch ? 0.9 : 1);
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
    A = b.ctx; dest = b.dest || b.ctx.destination;
    nb = makeNoise();
    ir = makeIR();
    return true;
  }
  function panner(v) {
    if (!A || !A.createStereoPanner) { return null; }
    var p = A.createStereoPanner();
    p.pan.value = v;
    return p;
  }
  function stepDur() {
    var sd = 60 / (BPM[want] || 110) / 4;
    if (half) { sd *= 0.94; }             /* 하프타임은 아주 살짝 늘어져 긴장을 푼다 */
    return sd;
  }

  /* 테마가 바뀔 때마다 출력 체인을 새로 만든다 — 이전 테마의 잔향(패드 꼬리)이
     새 테마 위에 겹쳐 들리지 않고, 끊긴 노드는 그대로 GC된다. */
  function chain() {
    busIn = A.createGain();
    busIn.gain.value = 0.92;

    /* 마스터 컴프레서 — 음압 균형(작은 소리는 살리고 큰 소리는 눌러 클리핑 방지) */
    comp = A.createDynamicsCompressor();
    comp.threshold.value = -16;
    comp.knee.value = 18;
    comp.ratio.value = 3.6;
    comp.attack.value = 0.006;
    comp.release.value = 0.24;

    tone = A.createBiquadFilter();
    tone.type = 'lowpass'; tone.frequency.value = 5200; tone.Q.value = 0.5;
    duckN = A.createGain(); duckN.gain.value = 1;
    bgN = A.createGain(); bgN.gain.value = 0.0001;

    busIn.connect(comp); comp.connect(tone); tone.connect(duckN); duckN.connect(bgN); bgN.connect(dest);

    /* ── 딜레이 샌드(핑퐁) — 좌우로 번지는 짧은 잔향 ── */
    sendD = A.createGain(); sendD.gain.value = 0.30;
    dL = A.createDelay(1.5); dR = A.createDelay(1.5);
    var dt = 60 / (BPM[want] || 110) * 0.75;
    dL.delayTime.value = dt; dR.delayTime.value = dt;
    var dhp = A.createBiquadFilter(); dhp.type = 'highpass'; dhp.frequency.value = 340;
    var dlp = A.createBiquadFilter(); dlp.type = 'lowpass'; dlp.frequency.value = 3400;
    var fb = A.createGain(); fb.gain.value = 0.30;
    var dWet = A.createGain(); dWet.gain.value = 0.42;
    var pL = panner(-0.78), pR = panner(0.78);
    sendD.connect(dhp); dhp.connect(dL);
    if (pL) { dL.connect(pL); pL.connect(dWet); } else { dL.connect(dWet); }
    dL.connect(dR);
    if (pR) { dR.connect(pR); pR.connect(dWet); } else { dR.connect(dWet); }
    dR.connect(fb); fb.connect(dlp); dlp.connect(dL);
    dWet.connect(busIn);

    /* ── 리버브 샌드(짧은 스테레오 감쇠) ── */
    sendR = A.createGain(); sendR.gain.value = 0.40;
    var rlp = A.createBiquadFilter(); rlp.type = 'lowpass'; rlp.frequency.value = 4300;
    var cv = A.createConvolver(); cv.buffer = ir;
    var rWet = A.createGain(); rWet.gain.value = 0.40;
    sendR.connect(rlp); rlp.connect(cv); cv.connect(rWet); rWet.connect(busIn);

    an = null;
  }
  function level() {
    var base = BASE[want] || 0.2;
    /* v56 — 하프타임 감쇠 완화(0.82 → 0.94): 전반·후반 내내 BGM이 시원하게 들린다 */
    if (want === 'match' && half) { base *= 0.94; }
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

  /* ═════════════════ 악기 ═════════════════ */
  /* 따뜻한 패드 — 살짝 디튠한 톱니 두 겹을 로우패스로 감고 좌우로 벌린다 */
  function pad(freqs, when, dur, gain) {
    var lp = A.createBiquadFilter(), i;
    lp.type = 'lowpass'; lp.Q.value = 0.7;
    lp.frequency.setValueAtTime(620, when);
    lp.frequency.linearRampToValueAtTime(1650, when + Math.min(0.9, dur * 0.45));
    lp.frequency.linearRampToValueAtTime(760, when + dur);
    lp.connect(busIn);
    if (sendR) { lp.connect(sendR); }
    for (i = 0; i < freqs.length; i++) {
      var o = A.createOscillator(), o2 = A.createOscillator(), g = A.createGain(), g2 = A.createGain();
      var pan = panner(freqs.length > 1 ? -0.55 + i * (1.1 / (freqs.length - 1)) : 0);
      o.type = 'sawtooth'; o.frequency.value = freqs[i]; o.detune.value = -5;
      o2.type = 'sawtooth'; o2.frequency.value = freqs[i]; o2.detune.value = 7;
      g2.gain.value = 0.55;
      g.gain.setValueAtTime(0.0001, when);
      g.gain.linearRampToValueAtTime(gain, when + 0.42);
      g.gain.setValueAtTime(gain, when + dur * 0.62);
      g.gain.linearRampToValueAtTime(0.0001, when + dur);
      o.connect(g); o2.connect(g2); g2.connect(g);
      if (pan) { g.connect(pan); pan.connect(lp); } else { g.connect(lp); }
      o.start(when); o.stop(when + dur + 0.06);
      o2.start(when); o2.stop(when + dur + 0.06);
    }
  }

  /* 일렉트릭 피아노 — FM(모듈레이터가 빨리 잦아들며 벨 같은 어택) + 로우패스 엔벨로프 */
  function epiano(freqs, when, dur, gain) {
    var lp = A.createBiquadFilter(), i;
    lp.type = 'lowpass'; lp.Q.value = 0.6;
    lp.frequency.setValueAtTime(3000, when);
    lp.frequency.exponentialRampToValueAtTime(820, when + Math.min(0.85, dur * 0.6));
    lp.connect(busIn);
    if (sendD) { lp.connect(sendD); }
    for (i = 0; i < freqs.length; i++) {
      var f = freqs[i], o = A.createOscillator(), mod = A.createOscillator(), mg = A.createGain(), g = A.createGain();
      o.type = 'sine'; o.frequency.value = f;
      mod.type = 'sine'; mod.frequency.value = f * 2;
      mg.gain.setValueAtTime(f * 1.15, when);
      mg.gain.exponentialRampToValueAtTime(f * 0.05, when + 0.42);
      mod.connect(mg); mg.connect(o.frequency);
      g.gain.setValueAtTime(0.0001, when);
      g.gain.linearRampToValueAtTime(gain, when + 0.014);
      g.gain.exponentialRampToValueAtTime(gain * 0.42, when + 0.28);
      g.gain.exponentialRampToValueAtTime(0.0001, when + dur);
      o.connect(g); g.connect(lp);
      o.start(when); o.stop(when + dur + 0.05);
      mod.start(when); mod.stop(when + dur + 0.05);
    }
  }

  /* 맑은 플럭 — 삼각파 + 옥타브 사각파 살짝, 필터가 빠르게 닫힌다 */
  function pluck(freq, when, dur, gain) {
    var o = A.createOscillator(), o2 = A.createOscillator(), g = A.createGain(), g2 = A.createGain();
    var lp = A.createBiquadFilter();
    o.type = 'triangle'; o.frequency.value = freq;
    o2.type = 'square'; o2.frequency.value = freq * 2; g2.gain.value = 0.20;
    lp.type = 'lowpass'; lp.Q.value = 0.9;
    lp.frequency.setValueAtTime(Math.min(9000, freq * 8), when);
    lp.frequency.exponentialRampToValueAtTime(Math.max(700, freq * 2.1), when + Math.max(0.09, dur * 0.7));
    g.gain.setValueAtTime(0.0001, when);
    g.gain.exponentialRampToValueAtTime(gain, when + 0.006);
    g.gain.exponentialRampToValueAtTime(0.0001, when + dur);
    o.connect(g); o2.connect(g2); g2.connect(g); g.connect(lp); lp.connect(busIn);
    if (sendD) { lp.connect(sendD); }
    o.start(when); o.stop(when + dur + 0.02);
    o2.start(when); o2.stop(when + dur + 0.02);
  }

  /* 워킹 업라이트 베이스 — 둥근 삼각파 + 서브, 몸통만 남기는 로우패스 */
  function bass(freq, when, dur, gain) {
    var o = A.createOscillator(), o2 = A.createOscillator(), g = A.createGain(), g2 = A.createGain();
    var lp = A.createBiquadFilter();
    o.type = 'triangle'; o.frequency.value = freq;
    o2.type = 'sine'; o2.frequency.value = freq * 0.5; g2.gain.value = 0.45;
    lp.type = 'lowpass'; lp.frequency.value = 520; lp.Q.value = 0.6;
    g.gain.setValueAtTime(0.0001, when);
    g.gain.exponentialRampToValueAtTime(gain, when + 0.022);
    g.gain.exponentialRampToValueAtTime(gain * 0.36, when + dur * 0.55);
    g.gain.exponentialRampToValueAtTime(0.0001, when + dur);
    o.connect(g); o2.connect(g2); g2.connect(g); g.connect(lp); lp.connect(busIn);
    o.start(when); o.stop(when + dur + 0.02);
    o2.start(when); o2.stop(when + dur + 0.02);
  }

  /* 드라이빙 신스 베이스 — 톱니+사각 디튠, 공격적인 필터 엔벨로프 */
  function bassSyn(freq, when, dur, gain) {
    var o = A.createOscillator(), o2 = A.createOscillator(), g = A.createGain(), g2 = A.createGain();
    var lp = A.createBiquadFilter();
    o.type = 'sawtooth'; o.frequency.value = freq;
    o2.type = 'square'; o2.frequency.value = freq; o2.detune.value = -8; g2.gain.value = 0.30;
    lp.type = 'lowpass'; lp.Q.value = 5.2;
    lp.frequency.setValueAtTime(1450, when);
    lp.frequency.exponentialRampToValueAtTime(240, when + Math.max(0.11, dur));
    g.gain.setValueAtTime(0.0001, when);
    g.gain.exponentialRampToValueAtTime(gain, when + 0.007);
    g.gain.exponentialRampToValueAtTime(0.0001, when + dur);
    o.connect(g); o2.connect(g2); g2.connect(g); g.connect(lp); lp.connect(busIn);
    o.start(when); o.stop(when + dur + 0.02);
    o2.start(when); o2.stop(when + dur + 0.02);
  }

  /* 옥타브 스타디움 리드 — 톱니 두 겹(좌우) + 옥타브 위 한 겹(가운데) */
  function lead(freq, when, dur, gain) {
    var lp = A.createBiquadFilter(), g = A.createGain(), i;
    lp.type = 'lowpass'; lp.Q.value = 1.1;
    lp.frequency.setValueAtTime(4400, when);
    lp.frequency.linearRampToValueAtTime(2000, when + dur);
    g.gain.setValueAtTime(0.0001, when);
    g.gain.linearRampToValueAtTime(gain, when + 0.055);
    g.gain.setValueAtTime(gain * 0.88, when + dur * 0.55);
    g.gain.linearRampToValueAtTime(0.0001, when + dur);
    g.connect(lp); lp.connect(busIn);
    if (sendD) { lp.connect(sendD); }
    if (sendR) { lp.connect(sendR); }
    var spec = [[freq, -0.55, 1], [freq, 0.55, 1], [freq * 2, 0, 0.42]];
    for (i = 0; i < spec.length; i++) {
      var o = A.createOscillator(), vg = A.createGain(), pan = panner(spec[i][1]);
      o.type = 'sawtooth'; o.frequency.value = spec[i][0];
      o.detune.value = i === 0 ? -7 : (i === 1 ? 7 : 0);
      vg.gain.value = spec[i][2];
      o.connect(vg);
      if (pan) { vg.connect(pan); pan.connect(g); } else { vg.connect(g); }
      o.start(when); o.stop(when + dur + 0.05);
    }
  }

  /* 리듬 기타 — 오프비트 짧은 스탭, 밴드패스로 톡 쏘는 질감 */
  function guitar(freqs, when, gain) {
    var bp = A.createBiquadFilter(), i;
    bp.type = 'bandpass'; bp.frequency.value = 1500; bp.Q.value = 0.85;
    bp.connect(busIn);
    for (i = 0; i < freqs.length; i++) {
      var o = A.createOscillator(), g = A.createGain();
      o.type = 'sawtooth'; o.frequency.value = freqs[i];
      g.gain.setValueAtTime(0.0001, when);
      g.gain.exponentialRampToValueAtTime(gain / freqs.length, when + 0.004);
      g.gain.exponentialRampToValueAtTime(0.0001, when + 0.12);
      o.connect(g); g.connect(bp);
      o.start(when); o.stop(when + 0.14);
    }
  }

  /* ── 드럼 ── */
  function kick(when, gain) {
    var o = A.createOscillator(), g = A.createGain();
    o.type = 'sine';
    o.frequency.setValueAtTime(152, when);
    o.frequency.exponentialRampToValueAtTime(44, when + 0.105);
    g.gain.setValueAtTime(0.0001, when);
    g.gain.exponentialRampToValueAtTime(gain, when + 0.005);
    g.gain.exponentialRampToValueAtTime(gain * 0.34, when + 0.09);
    g.gain.exponentialRampToValueAtTime(0.0001, when + 0.30);
    o.connect(g); g.connect(busIn);
    o.start(when); o.stop(when + 0.33);
    /* 클릭(비터) — 어택을 살린다 */
    var s = A.createBufferSource(), hp = A.createBiquadFilter(), cg = A.createGain();
    s.buffer = nb; hp.type = 'highpass'; hp.frequency.value = 1900;
    cg.gain.setValueAtTime(gain * 0.32, when);
    cg.gain.exponentialRampToValueAtTime(0.0001, when + 0.022);
    s.connect(hp); hp.connect(cg); cg.connect(busIn);
    s.start(when, Math.random() * 0.3); s.stop(when + 0.03);
  }
  function snare(when, gain) {
    var s = A.createBufferSource(), bp = A.createBiquadFilter(), hp = A.createBiquadFilter(), g = A.createGain();
    s.buffer = nb;
    hp.type = 'highpass'; hp.frequency.value = 700;
    bp.type = 'bandpass'; bp.frequency.value = 1900; bp.Q.value = 0.8;
    g.gain.setValueAtTime(0.0001, when);
    g.gain.exponentialRampToValueAtTime(gain, when + 0.003);
    g.gain.exponentialRampToValueAtTime(0.0001, when + 0.16);
    s.connect(hp); hp.connect(bp); bp.connect(g); g.connect(busIn);
    if (sendR) { g.connect(sendR); }
    s.start(when, Math.random() * 0.4); s.stop(when + 0.18);
    var o = A.createOscillator(), og = A.createGain();
    o.type = 'triangle';
    o.frequency.setValueAtTime(212, when);
    o.frequency.exponentialRampToValueAtTime(148, when + 0.07);
    og.gain.setValueAtTime(0.0001, when);
    og.gain.exponentialRampToValueAtTime(gain * 0.72, when + 0.004);
    og.gain.exponentialRampToValueAtTime(0.0001, when + 0.10);
    o.connect(og); og.connect(busIn);
    o.start(when); o.stop(when + 0.12);
  }
  function hat(when, gain) {
    var s = A.createBufferSource(), hp = A.createBiquadFilter(), g = A.createGain();
    s.buffer = nb;
    hp.type = 'highpass'; hp.frequency.value = 8200; hp.Q.value = 0.6;
    g.gain.setValueAtTime(0.0001, when);
    g.gain.exponentialRampToValueAtTime(gain, when + 0.002);
    g.gain.exponentialRampToValueAtTime(0.0001, when + 0.055);
    s.connect(hp); hp.connect(g); g.connect(busIn);
    s.start(when, Math.random() * 0.5); s.stop(when + 0.07);
  }
  function openHat(when, gain) {
    var s = A.createBufferSource(), hp = A.createBiquadFilter(), g = A.createGain();
    s.buffer = nb;
    hp.type = 'highpass'; hp.frequency.value = 7200; hp.Q.value = 0.5;
    g.gain.setValueAtTime(0.0001, when);
    g.gain.exponentialRampToValueAtTime(gain, when + 0.003);
    g.gain.exponentialRampToValueAtTime(0.0001, when + 0.17);
    s.connect(hp); hp.connect(g); g.connect(busIn);
    s.start(when, Math.random() * 0.5); s.stop(when + 0.19);
  }

  /* v56 — 부드러운 림(스틱) — 얇은 노이즈 + 짧은 몸통. 로비 그루브의 2·4박 */
  function rim(when, gain) {
    var s = A.createBufferSource(), bp = A.createBiquadFilter(), g = A.createGain();
    s.buffer = nb;
    bp.type = 'bandpass'; bp.frequency.value = 2600; bp.Q.value = 1.6;
    g.gain.setValueAtTime(0.0001, when);
    g.gain.exponentialRampToValueAtTime(gain, when + 0.004);
    g.gain.exponentialRampToValueAtTime(0.0001, when + 0.075);
    s.connect(bp); bp.connect(g); g.connect(busIn);
    if (sendR) { g.connect(sendR); }
    s.start(when, Math.random() * 0.4); s.stop(when + 0.09);
  }
  /* v56 — 셰이커 — 아주 짧고 부드러운 고역 노이즈(8분 뒤박) */
  function shaker(when, gain) {
    var s = A.createBufferSource(), hp = A.createBiquadFilter(), g = A.createGain();
    s.buffer = nb;
    hp.type = 'highpass'; hp.frequency.value = 5600; hp.Q.value = 0.4;
    g.gain.setValueAtTime(0.0001, when);
    g.gain.exponentialRampToValueAtTime(gain, when + 0.008);
    g.gain.exponentialRampToValueAtTime(0.0001, when + 0.085);
    s.connect(hp); hp.connect(g); g.connect(busIn);
    s.start(when, Math.random() * 0.6); s.stop(when + 0.10);
  }
  /* v56 — 벨 — 사인 캐리어 + 2.76배 FM 부분음(종소리 계열), 긴 여운. 브레이크다운 멜로디 */
  function bell(freq, when, dur, gain) {
    var o = A.createOscillator(), mod = A.createOscillator(), mg = A.createGain(), g = A.createGain();
    var pan = panner(((when * 37) % 1) * 0.6 - 0.3);
    o.type = 'sine'; o.frequency.value = freq;
    mod.type = 'sine'; mod.frequency.value = freq * 2.76;
    mg.gain.setValueAtTime(freq * 0.5, when);
    mg.gain.exponentialRampToValueAtTime(freq * 0.012, when + Math.max(0.2, dur * 0.55));
    mod.connect(mg); mg.connect(o.frequency);
    g.gain.setValueAtTime(0.0001, when);
    g.gain.linearRampToValueAtTime(gain, when + 0.012);
    g.gain.exponentialRampToValueAtTime(gain * 0.30, when + dynSwell(dur, when));
    g.gain.exponentialRampToValueAtTime(0.0001, when + dur);
    o.connect(g);
    if (pan) { g.connect(pan); pan.connect(busIn); } else { g.connect(busIn); }
    if (sendR) { g.connect(sendR); }
    o.start(when); o.stop(when + dur + 0.05);
    mod.start(when); mod.stop(when + dur + 0.05);
  }
  /* 벨 감쇠 중간 지점 — dur 의 40% (최소 0.05초) */
  function dynSwell(dur) { return Math.max(0.05, dur * 0.4); }

  /* ═════════════════ 한 스텝(16분음표) ═════════════════ */
  function stepLobby(when, bar, i, sd) {
    var b = bar % LOB_BARS, sec = LOB_SEC.charAt(b), L = LOB[b], c = L.c, k, arp, m, cl = c.length;
    var full = (sec === 'B' || sec === 'D');        /* 멜로디·아르페지오가 두꺼운 구간 */
    var calm = (sec === 'C');                       /* 브레이크다운 — 벨 멜로디만 */
    /* ── 드럼: 부드러운 4/4 그루브 (킥은 1·3박, 림은 2·4박) ── */
    if (!calm) {
      if (i === 0) { kick(when, full ? 0.30 : 0.24); }
      if (i === 8) { kick(when, full ? 0.20 : 0.15); }
      if (i === 6 && b % 2 === 1) { kick(when, 0.11); }
      if (i === 4 || i === 12) { rim(when, full ? 0.085 : 0.060); }
      if (full && i === 14 && b % 4 === 3) { rim(when, 0.042); }
      if (i % 2 === 0) { hat(when, i % 4 === 0 ? (full ? 0.024 : 0.017) : 0.011); }
      if (i % 2 === 1) { shaker(when, full ? 0.010 : 0.007); }
      if (i === 14 && b % 8 === 7) { openHat(when, 0.030); }
      if (i === 15 && (b % 8 === 7)) { shaker(when, 0.013); }
    } else {
      /* 브레이크다운 — 킥 하나와 아주 성긴 셰이커로 공간을 남긴다 */
      if (i === 0) { kick(when, 0.15); }
      if (i % 4 === 2) { shaker(when, 0.008); }
      if (i === 12 && b % 4 === 3) { hat(when, 0.010); }
    }
    /* ── 패드: 마디마다 9th 포함 5화음, 브레이크다운은 조금 크게(비어 있어도 따뜻하게) ── */
    if (i === 0) { pad(c, when, sd * 16.4, calm ? 0.030 : 0.024); }
    /* ── 일렉트릭 피아노: 컴핑 + 8분 아르페지오 ── */
    if (calm) {
      if (i === 0) { epiano(c, when, sd * 9.0, 0.032); }
    } else {
      if (i === 0) { epiano(c, when, sd * 5.6, 0.030); }
      if (i === 11) { epiano(c, when, sd * 3.4, 0.022); }          /* 살짝 늦게 떨어지는 컴핑 */
      if (full && i === 6) { epiano(c, when, sd * 2.0, 0.017); }
      if (i % 2 === 0) {
        arp = LOB_ARP[i / 2];
        k = c[arp % cl] + Math.floor(arp / cl) * 12 + 12;
        pluck(mtof(k), when, sd * 1.9, i % 4 === 0 ? 0.033 : 0.021);
      }
    }
    /* ── 베이스: 루트(1박) · 5도 · 루트 · 옥타브 · (풀 구간) 패싱 ── */
    if (i === 0) { bass(mtof(nn(L.b)), when, sd * 6.0, 0.26); }
    if (i === 6) { bass(mtof(nn(L.b) + 7), when, sd * 2.4, 0.17); }
    if (i === 8) { bass(mtof(nn(L.b)), when, sd * 3.2, 0.21); }
    if (i === 12) { bass(mtof(nn(L.b) + 12), when, sd * 2.0, 0.14); }
    if (full && i === 14) { bass(mtof(nn(L.b) + 10), when, sd * 1.4, 0.11); }
    /* ── 메인 멜로디: 4마디 프레이즈 (A · B · C · A' 서로 다른 흐름) ── */
    if (i % 2 === 0) {
      m = L.m[i / 2];
      if (m) {
        if (calm) {
          bell(mtof(m), when, sd * (i % 8 === 0 ? 8.0 : 5.0), i % 8 === 0 ? 0.075 : 0.055);
        } else {
          pluck(mtof(m), when, sd * (i === 0 ? 5.2 : 3.4), i === 0 ? 0.070 : 0.052);
          if (full) { pluck(mtof(m - 12), when, sd * 2.6, 0.019); }              /* 옥타브 아래로 두껍게 */
          if (sec === 'D' && i % 8 === 0) { bell(mtof(m + 12), when, sd * 6, 0.025); }  /* 위쪽 반짝임 */
        }
      }
    }
    /* ── 구간 경계 필인 (A→B · B→C · C→A') ── */
    if (i === 13 && (b === 7 || b === 15 || b === 23)) { rim(when, 0.045); }
    if (i === 15 && (b === 7 || b === 15 || b === 23)) { rim(when, 0.055); shaker(when, 0.010); }
  }

  /* ───────────────────────── 경기 테마 한 스텝 ─────────────────────────
     v72 — v56~v71 동안 이 함수가 **없었다**(`tick()` 이 부르는데 정의가 지워져 있었고,
     tick 의 try/catch 가 ReferenceError 를 삼켜 경기 BGM은 무음이었다: notes 3 → 3, peak 0).
     A단조 132BPM 16마디(A-B) 드라이빙 신스 베이스 + 리듬 기타 오프비트 + 16분 아르페지오
     + 옥타브 스타디움 리드 + 4온더플로어 킥/2·4박 스네어 — 중계 화면에서 '신나게' 들리는 편성.
     · 베이스: 8분음표로 루트·옥타브·5도(10도)를 훑는 톱니 신스 (MAT_BS)
     · 기타: 8분 뒤박(오프비트) 밴드패스 스탭 — 달리는 리듬
     · 아르페지오: 16분마다 화음 위를 오르내리는 플럭(MAT_ARP) · 리드: 8분 멜로디(MAT[].l)
     · 하프타임에는 필터가 내려가고 편성이 얇아진다(level 0.94 · tone 2400Hz). */
  function stepMatch(when, bar, i, sd) {
    var b = bar % MAT.length, M0 = MAT[b], c = M0.c, cl = c.length;
    var k, m, nb2 = (b === 15);
    /* ── 드럼: 4온더플로어 + 2·4박 스네어 + 8분/16분 하이햇 ── */
    if (i % 4 === 0) { kick(when, (i === 0 || i === 8) ? 0.40 : 0.33); }
    if (i === 6 && (b % 2 === 1)) { kick(when, 0.20); }
    if (i === 4 || i === 12) { snare(when, 0.26); }
    if (i % 4 === 2) { hat(when, 0.048); } else if (i % 2 === 1) { hat(when, 0.024); }
    if (i % 4 === 3) { shaker(when, 0.014); }
    if (i === 14 && b % 4 === 3) { openHat(when, 0.062); }
    if (i === 0 && b % 4 === 0) { openHat(when, 0.052); }          /* 4마디마다 크래시 */
    if (nb2 && i >= 13) { snare(when, 0.20 + (i - 13) * 0.05); }   /* 마지막 마디 필인 */
    if (i === 15 && b % 8 === 7) { snare(when, 0.30); kick(when, 0.34); }
    /* ── 베이스: 8분 드라이빙 ── */
    if (i % 2 === 0) {
      k = MAT_BS[(i / 2) % MAT_BS.length];
      bassSyn(mtof(M0.r + k), when, sd * 1.75, (i % 4 === 0) ? 0.34 : 0.25);
    }
    /* ── 리듬 기타: 오프비트 스탭 ── */
    if (i === 2 || i === 7 || i === 10 || i === 15) { guitar(c, when, 0.16); }
    /* ── 16분 아르페지오: 화음을 위로 훑는다 ── */
    k = MAT_ARP[i % MAT_ARP.length];
    pluck(mtof(c[k % cl] + 12), when, sd * 1.15, (i % 4 === 0) ? 0.040 : 0.022);
    /* ── 리드 멜로디: 마디당 네 번, 두 음 모티프를 굴린다 ── */
    if (i % 4 === 0) {
      m = M0.l[(i / 4) % M0.l.length];
      if (m) {
        lead(mtof(m), when, sd * (i === 0 ? 4.6 : 3.4), i === 0 ? 0.090 : 0.070);
        if (b % 4 === 3 && i === 8) { lead(mtof(m + 12), when, sd * 3.0, 0.040); }   /* 구간 끝 반짝임 */
      }
    }
    /* ── 구간 경계 필인 (8마디 A→B) ── */
    if (i === 15 && b === 7) { snare(when, 0.24); openHat(when, 0.050); }
  }

  function tick() {
    if (!playing || !A || hidden) { return; }
    var horizon = A.currentTime + 0.18, sd = stepDur(), guard = 0;
    while (nextT < horizon && guard++ < 20) {
      var bar = Math.floor(step / 16), i = step % 16;
      try {
        if (want === 'lobby') { stepLobby(nextT, bar, i, sd); }
        else { stepMatch(nextT, bar, i, sd); }
        notes++;
      } catch (e) { /* 오디오 미지원 · 무시 */ }
      step = (step + 1) % lenOf();
      nextT += sd;
    }
    if (nextT < A.currentTime - 1) { nextT = A.currentTime + 0.05; }   /* 백그라운드에서 밀렸을 때 */
  }
  function stopTimer() { if (timer) { clearInterval(timer); timer = null; } }

  function begin(name, fadeIn) {
    want = name;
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

  /* ── 공개 API ── */
  function play(name, fadeOut) {
    if (!name) { return; }
    if (want === name && playing && !hidden) { return; }
    /* 아직 사용자 제스처가 없으면 컨텍스트를 만들지 않고 예약만 해 둔다
       (모바일 자동재생 경고를 만들지 않기 위해 첫 터치까지 기다린다) */
    if (!unlocked && !A) {
      want = name;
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
      want = name;
      return;
    }
    gen++;
    begin(name, 0.7);
  }
  function stop(fadeOut) {
    want = '';
    gen++;
    stopTimer();
    playing = false;
    if (A && bgN) {
      var now = A.currentTime, f = Math.max(0.05, (fadeOut || 0.3) / 3);
      try {
        bgN.gain.cancelScheduledValues(now);
        bgN.gain.setTargetAtTime(0.0001, now, f);
      } catch (e) { /* 무시 */ }
    }
  }
  /* 하프타임 — 부드러운 필터 다운(고역을 걷어내고 조금 낮춘다) */
  function setHalf(v) {
    var h = !!v;
    if (h === half) { return; }
    half = h;
    if (!A || !tone) { return; }
    var now = A.currentTime;
    try {
      tone.frequency.cancelScheduledValues(now);
      tone.frequency.setValueAtTime(tone.frequency.value, now);
      tone.frequency.linearRampToValueAtTime(half ? 2400 : 5200, now + 0.60);
      if (bgN) {
        bgN.gain.cancelScheduledValues(now);
        bgN.gain.setTargetAtTime(playing ? level() : 0.0001, now, 0.18);
      }
    } catch (e) { /* 무시 */ }
  }
  function duck(ms) {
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
  function refreshMute() {
    var muted = !!(DS.Match && DS.Match.isMuted && DS.Match.isMuted());
    if (muted) { stopTimer(); playing = false; }
    else if (want && !hidden) { begin(want, 0.6); }
  }
  function onHide() {
    if (hidden) { return; }
    hidden = true;
    stopTimer();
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
    if (!A) { return; }
    if (A.state === 'suspended') {
      try { var pr = A.resume(); if (pr && pr['catch']) { pr['catch'](function () {}); } } catch (e) { /* 무시 */ }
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
    if (!ensure()) { return; }
    if (want) { begin(want, 0.8); }
  }
  function state() {
    var muted = !!(DS.Match && DS.Match.isMuted && DS.Match.isMuted());
    return {
      theme: want, playing: !!playing, half: !!half, muted: muted,
      ctx: A ? A.state : 'none', gain: bgN ? Math.round(bgN.gain.value * 100) / 100 : 0,
      duck: duckN ? Math.round(duckN.gain.value * 100) / 100 : 0,
      step: step, notes: notes, unlocked: unlocked, hidden: hidden,
      bars: want === 'lobby' ? LOB_BARS : 16, comp: comp ? Math.round(comp.reduction * 10) / 10 : 0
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

  /* QA — v56 로비 편곡 구조(32마디 4구간 · 화성 · 멜로디 밀도) */
  function score() {
    var i, s2, n2, sizes = [], mel = [], secs = {};
    for (i = 0; i < LOB.length; i++) {
      sizes.push(LOB[i].c.length);
      n2 = 0;
      for (s2 = 0; s2 < LOB[i].m.length; s2++) { if (LOB[i].m[s2]) { n2++; } }
      mel.push(n2);
      secs[LOB_SEC.charAt(i)] = (secs[LOB_SEC.charAt(i)] || 0) + 1;
    }
    return {
      bars: LOB.length, lobbyBars: LOB_BARS, matchBars: MAT.length, bpm: BPM,
      secs: secs, chordSizes: sizes, melNotes: mel, base: BASE,
      uniqMel: (function () { var seen = {}, u = 0, j; for (j = 0; j < LOB.length; j++) { var k = LOB[j].m.join(','); if (!seen[k]) { seen[k] = 1; u++; } } return u; })()
    };
  }

  DS.Bgm = {
    play: play, stop: stop, setHalf: setHalf, duck: duck, refreshMute: refreshMute,
    unlock: unlock, onHide: onHide, onShow: onShow, state: state, meter: meter, score: score
  };

  /* 첫 사용자 제스처에서 오디오 문을 연다 (모바일 자동재생 정책) */
  function onFirst() {
    if (unlocked) { return; }
    offGesture();
    unlock();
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
    if (global.document && global.document.addEventListener) {
      global.document.addEventListener('visibilitychange', function () {
        if (global.document.visibilityState === 'hidden') { onHide(); } else { onShow(); }
      });
      global.addEventListener('pagehide', onHide);
      global.addEventListener('pageshow', onShow);
    }
  })();

})(window);
