#!/usr/bin/env python3
"""v56 검증 — 경기 중 상시 관중 함성 노이즈 제거 · 경기/로비 BGM 강화

① 오디오 문(audioUnlock) · 경기 중 앰비언스 루프 0(ambSrc/amb2Src false, gain 0)
② 경기 BGM 존재감(BASE.match 0.82 · 하프타임 0.94 감쇠 완화 · 실측 RMS/peak · 클리핑 0)
③ 순간 효과음 유지(골 함성·휘슬·킥) + 그 순간 BGM 덕킹
④ 로비 BGM 신곡 구조(32마디 A-B-C-A' · 9th 화성 · 멜로디 4프레이즈 · 구간별 밀도 변화)
⑤ 화면 회귀(홈·스쿼드·경기 HUD · 가로 넘침 0 · 콘솔 에러 0)
⑥ 라이브(?v=56&b=58) md5 · 오디오 상태

사용:
  python3 scripts/v56_check.py [출력폴더] [all|audio|lobby|youth|layout|live]
  URL='https://hojin8811-dev.github.io/Dot-soccer/?v=56&b=58' python3 scripts/v56_check.py out live
"""
import hashlib, os, subprocess, sys, time, urllib.parse, urllib.request

os.environ.setdefault('PLAYWRIGHT_BROWSERS_PATH', '/workspace/.cache/ms-playwright')
os.environ['LD_LIBRARY_PATH'] = ('/workspace/.cache/syslibs/usr/lib/x86_64-linux-gnu:'
                                 '/workspace/.cache/syslibs/lib/x86_64-linux-gnu:'
                                 + os.environ.get('LD_LIBRARY_PATH', ''))
from playwright.sync_api import sync_playwright

ROOT = os.environ.get('ROOT', '/workspace/ds-v55')
PORT = int(os.environ.get('PORT') or (8900 + (os.getpid() % 400)))
OUT = sys.argv[1] if len(sys.argv) > 1 else f'{ROOT}/preview/v56'
MODE = sys.argv[2] if len(sys.argv) > 2 else 'all'
os.makedirs(OUT, exist_ok=True)
LIVE = os.environ.get('URL')
BASE = LIVE or f'http://127.0.0.1:{PORT}/index.html?v=56&b=58'
TAG = 'v56-live' if LIVE else 'v56'
PAGES = ['index.html', 'js/data.js', 'js/pvp.js', 'js/match.js', 'js/bgm.js', 'js/game.js', 'css/style.css', 'sw.js']

srv = None
if not LIVE:
    srv = subprocess.Popen([sys.executable, '-m', 'http.server', str(PORT), '--bind', '127.0.0.1'], cwd=ROOT,
                           stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    time.sleep(1.2)

RESULTS = []
ERRS = []
CONS = []


def ok(name, cond, detail=''):
    RESULTS.append((bool(cond), name, detail))
    print(('PASS ' if cond else 'FAIL ') + name + (' — ' + str(detail) if detail != '' else ''))


def shot(pg, name):
    pg.screenshot(path=f'{OUT}/{name}.png')


def goto(pg, url=None):
    pg.goto(url or BASE, wait_until='networkidle')
    time.sleep(0.7)


def fresh(pg):
    goto(pg)
    pg.evaluate('localStorage.clear()')
    goto(pg)
    pg.evaluate("() => { const S = DS.game.state(); S.tut = { done: true, step: 0, runs: 1 }; DS.game.save(); DS.game.renderAll(); }")


def no_overflow(pg):
    return pg.evaluate("""() => {
        const e = document.documentElement;
        return { sw: e.scrollWidth, w: window.innerWidth, over: e.scrollWidth > window.innerWidth + 1 }; }""")


def md5_local(rel):
    with open(os.path.join(ROOT, rel), 'rb') as f:
        return hashlib.md5(f.read()).hexdigest()


def md5_live(base, rel):
    u = urllib.parse.urlsplit(base)
    root = u.scheme + '://' + u.netloc + u.path.rstrip('/') + '/'
    req = urllib.request.Request(root + rel, headers={'Cache-Control': 'no-cache'})
    with urllib.request.urlopen(req, timeout=25) as r:
        return hashlib.md5(r.read()).hexdigest()


# 오디오 문 열기 + 마스터(최종 출력) 탭에 분석기 연결
UNLOCK = """() => {
  DS.Match.audioUnlock();
  DS.Bgm.unlock();            /* 첫 터치 제스처와 같은 효과(모바일 자동재생 정책 우회) */
  const b = DS.Match.audioBus();
  if (!b || !b.ctx) { return { ok: false }; }
  if (!window.__van) {
    const an = b.ctx.createAnalyser(); an.fftSize = 2048;
    const z = b.ctx.createGain(); z.gain.value = 0;
    b.dest.connect(an); an.connect(z); z.connect(b.ctx.destination);
    window.__van = an;
  }
  return { ok: true, ctx: b.ctx.state, sr: b.ctx.sampleRate };
}"""

MEASURE = """async (ms) => {
  const an = window.__van; if (!an) { return { err: 'no an' }; }
  const buf = new Float32Array(an.fftSize);
  const t0 = performance.now(); let pk = 0, clip = 0, sum = 0, n = 0;
  while (performance.now() - t0 < ms) {
    an.getFloatTimeDomainData(buf);
    for (let i = 0; i < buf.length; i++) {
      const v = Math.abs(buf[i]);
      if (v > pk) { pk = v; }
      if (v > 0.985) { clip++; }
      sum += buf[i] * buf[i];
    }
    n++;
    await new Promise(r => setTimeout(r, 25));
  }
  return { peak: Math.round(pk * 1000) / 1000, rms: Math.round(Math.sqrt(sum / (buf.length * Math.max(1, n))) * 10000) / 10000,
           clip: clip, frames: n };
}"""


def match_on(pg):
    pg.evaluate("() => { const b = document.querySelector('#screen-home [data-act=\"kickoff\"]'); if (b) { b.click(); } }")
    time.sleep(1.8)


# ─────────────────────  ① 앰비언스 0 · 경기 BGM  ─────────────────────
def run_audio(pg):
    fresh(pg)
    u = pg.evaluate(UNLOCK)
    ok('audio · audioUnlock 후 AudioContext running', bool(u.get('ok')) and u.get('ctx') == 'running', u)
    time.sleep(0.8)
    lobby = pg.evaluate("() => ({ bgm: DS.Bgm.state(), aud: DS.Match.audioState() })")
    ok('audio · 로비에서 오디오 ready (AudioContext 생성)', lobby['aud']['ready'] and lobby['aud']['ctx'] == 'running', lobby['aud'])
    ok('audio · 경기 전에는 앰비언스 미가동(ambSrc 없음)', not lobby['aud']['ambSrc'] and not lobby['aud']['amb2Src'], lobby['aud'])
    ok('audio · 로비 BGM 재생 중 · 볼륨 0.68 · 32마디', lobby['bgm']['theme'] == 'lobby' and lobby['bgm']['playing']
       and abs(lobby['bgm']['gain'] - 0.68) < 0.02 and lobby['bgm']['bars'] == 32, lobby['bgm'])

    # 경기 시작
    match_on(pg)
    st = pg.evaluate("() => ({ run: !!DS.Match.running, ph: DS.Match.phase, bgm: DS.Bgm.state(), aud: DS.Match.audioState() })")
    ok('audio · 경기 시작됨', st['run'] or st['ph'] in ('play', 'kickoff'), st['ph'])
    ok('audio · 경기 중 앰비언스 루프 0 (ambSrc·amb2Src false · gain 0)',
       st['aud']['amb'] is True and st['aud']['ambSrc'] is False and st['aud']['amb2Src'] is False and st['aud']['ambGain'] == 0, st['aud'])
    ok('audio · 경기 BGM = match · 볼륨 0.82', st['bgm']['theme'] == 'match' and st['bgm']['playing']
       and abs(st['bgm']['gain'] - 0.82) < 0.03, st['bgm'])

    # 8초 동안 앰비언스가 절대 켜지지 않는지(경기 진행 중 상시 루프 미생성)
    amb = pg.evaluate("""async () => {
      const t0 = performance.now(); let bad = 0, seen = 0;
      while (performance.now() - t0 < 8000) {
        const a = DS.Match.audioState();
        seen++;
        if (a.ambSrc || a.amb2Src || a.ambGain > 0) { bad++; }
        await new Promise(r => setTimeout(r, 200));
      }
      return { bad: bad, seen: seen };
    }""")
    ok('audio · 8초 경기 진행 내내 앰비언스 0 (샘플 40회)', amb['bad'] == 0 and amb['seen'] >= 30, amb)

    m = pg.evaluate(MEASURE, 3000)
    ok('audio · 경기 BGM 실측 소리 있음 (RMS > 0.01)', m['rms'] > 0.01, m)
    ok('audio · 최종 출력 클리핑 0 (±0.985 초과 샘플 0)', m['clip'] == 0, m)
    ok('audio · 최종 peak 0.95 이하 (여유 있음)', m['peak'] <= 0.95, m)

    # 하프타임 감쇠 완화
    halfst = pg.evaluate("""async () => {
      DS.Bgm.setHalf(true);
      await new Promise(r => setTimeout(r, 700));
      const h = DS.Bgm.state();
      const m = await 0;
      return { st: h };
    }""")
    ok('audio · 하프타임 BGM 볼륨 0.75~0.79 (0.94 감쇠)', 0.75 <= halfst['st']['gain'] <= 0.79, halfst['st'])
    mh = pg.evaluate(MEASURE, 2000)
    ok('audio · 하프타임에도 BGM 들림 (RMS > 0.01)', mh['rms'] > 0.01, mh)
    pg.evaluate("() => DS.Bgm.setHalf(false)")
    time.sleep(0.5)

    # 순간 효과음 유지 + 덕킹
    fx = pg.evaluate("""async () => {
      const before = DS.Bgm.state().duck;
      const a = DS.Match.sfx('cheer', 1, 2.0);
      await new Promise(r => setTimeout(r, 260));
      const duck = DS.Bgm.state().duck;
      return { before: before, ret: a, duck: duck };
    }""")
    ok('audio · 골 함성 효과음 트리거됨', fx['ret'] is True, fx)
    ok('audio · 함성 순간 BGM 덕킹(0.55 이하)', fx['duck'] <= 0.55, fx)
    # BGM을 잠시 멈춘 무음 상태에서 효과음만 측정 — 관중 노이즈 없이도 타격감이 살아 있는지
    time.sleep(2.2)
    pg.evaluate("() => { if (DS.Match.running) { DS.Match.stop(); } }")
    time.sleep(1.0)
    pg.evaluate("() => DS.Bgm.stop(0)")
    time.sleep(1.0)
    base = pg.evaluate(MEASURE, 800)
    pg.evaluate("() => DS.Match.sfx('kick', 1)")
    mk = pg.evaluate(MEASURE, 700)
    time.sleep(0.5)
    pg.evaluate("() => DS.Match.sfx('cheer', 1, 1.6)")
    mc = pg.evaluate(MEASURE, 1400)
    ok('audio · BGM 끈 무음 기준선 peak ≈ 0', base['peak'] < 0.05, base)
    ok('audio · 관중 노이즈 없이도 킥 효과음 들림 (peak > 0.1)', mk['peak'] > 0.10, mk)
    ok('audio · 관중 노이즈 없이도 골 함성 들림 (peak > 0.12)', mc['peak'] > 0.12, mc)
    w = pg.evaluate("() => ({ w: DS.Match.sfx('whistle', 'long'), k: DS.Match.sfx('kick', 1), p: DS.Match.sfx('pass') })")
    ok('audio · 휘슬·킥·패스 효과음 살아 있음', w['w'] and w['k'] and w['p'], w)
    time.sleep(0.3)
    pg.evaluate("() => DS.Bgm.play('match', 0.2)")
    time.sleep(1.0)
    # 음소거 토글 — 실제로 소리가 0 이 되는지
    mute = pg.evaluate("""async () => {
      const on = DS.Match.toggleMute();
      await new Promise(r => setTimeout(r, 400));
      const a = DS.Match.audioState(), b = DS.Bgm.state();
      const off = DS.Match.toggleMute();
      await new Promise(r => setTimeout(r, 400));
      const a2 = DS.Match.audioState();
      return { on: on, master: a.master, playing: b.playing, off: off, master2: a2.master };
    }""")
    ok('audio · 음소거 시 마스터 0 · BGM 정지 · 해제 시 복귀', mute['on'] is True and mute['master'] == 0
       and mute['playing'] is False and mute['off'] is False and mute['master2'] > 0, mute)
    pg.evaluate("() => DS.Match.stop()")   # 경기 종료 → 로비 테마 복귀 경로
    time.sleep(1.2)
    time.sleep(1.0)
    back = pg.evaluate("() => ({ bgm: DS.Bgm.state(), aud: DS.Match.audioState() })")
    ok('audio · 경기 종료 후 로비 테마 복귀 · 앰비언스 off', back['bgm']['theme'] == 'lobby' and back['aud']['amb'] is False, back)


# ─────────────────────  ② 로비 BGM 품질 구조  ─────────────────────
def run_lobby(pg):
    fresh(pg)
    pg.evaluate(UNLOCK)
    time.sleep(1.0)
    sc = pg.evaluate("() => DS.Bgm.score()")
    ok('lobby · 32마디 A-B-C-A\' 4구간 8마디씩', sc['lobbyBars'] == 32 and sc['bars'] == 32
       and sc['secs'] == {'A': 8, 'B': 8, 'C': 8, 'D': 8}, sc['secs'])
    ok('lobby · 9th 포함 4~5성부 화성 (모든 마디 4화음 이상)', min(sc['chordSizes']) >= 4, sorted(set(sc['chordSizes'])))
    ok('lobby · 멜로디 프레이즈 4종 이상 (마디별 4~6음)', sc['uniqMel'] >= 4 and
       all(3 <= n <= 6 for n in sc['melNotes']), f"uniq {sc['uniqMel']} / mel {sc['melNotes']}")
    ok('lobby · 브레이크다운(C)은 성기고 A·B·A\'는 촘촘', sum(sc['melNotes'][16:24]) < sum(sc['melNotes'][0:8]), sc['melNotes'])
    ok('lobby · 경기 트랙 16마디 · BPM 100/132', sc['matchBars'] == 16 and sc['bpm'] == {'lobby': 100, 'match': 132}, sc['bpm'])
    ok('lobby · BASE lobby 0.68 / match 0.82', sc['base'] == {'lobby': 0.68, 'match': 0.82}, sc['base'])
    m = pg.evaluate(MEASURE, 3000)
    ok('lobby · 로비 BGM 실측 소리 있음 (RMS > 0.008)', m['rms'] > 0.008, m)
    ok('lobby · 로비 peak 0.95 이하 · 클리핑 0', m['peak'] <= 0.95 and m['clip'] == 0, m)
    # 12초 동안 음량이 살아서 움직이는지(단조 반복 아님 · 마디 편성이 변함)
    var = pg.evaluate("""async () => {
      const an = window.__van, buf = new Float32Array(an.fftSize);
      const vals = [];
      for (let k = 0; k < 12; k++) {
        let s = 0, n = 0;
        const t0 = performance.now();
        while (performance.now() - t0 < 700) {
          an.getFloatTimeDomainData(buf);
          for (let i = 0; i < buf.length; i++) { s += buf[i] * buf[i]; }
          n++; await new Promise(r => setTimeout(r, 25));
        }
        vals.push(Math.round(Math.sqrt(s / (buf.length * Math.max(1, n))) * 10000) / 10000);
      }
      return vals;
    }""")
    distinct = len(set(var))
    ok('lobby · 12초 음량 곡선이 단조롭지 않음(서로 다른 값 4종 이상)', distinct >= 4, var)
    st = pg.evaluate("() => DS.Bgm.state()")
    ok('lobby · 재생 유지 · 노트 계속 생성', st['playing'] and st['notes'] > 60, f"notes {st['notes']}")

    # 경기 → 로비 페이드 전환
    match_on(pg)
    time.sleep(1.2)
    tr = pg.evaluate("() => DS.Bgm.state()")
    ok('lobby · 경기 전환 시 match 테마 · 16마디', tr['theme'] == 'match' and tr['bars'] == 16, tr)
    pg.evaluate("() => { if (DS.Match.running) { DS.Match.stop(); } }")
    time.sleep(1.4)
    bk = pg.evaluate("() => DS.Bgm.state()")
    ok('lobby · 경기→로비 복귀 · 32마디', bk['theme'] == 'lobby' and bk['bars'] == 32, bk)


# ─────────────────────  v56 유소년 졸업 결정  ─────────────────────
SEASON_END = """() => {
  const G = DS.game, S = G.state();
  let guard = 0;
  while (!S.seasonOver && guard++ < 60) { G.simRound(); }
  return { over: S.seasonOver, round: S.round, season: S.season };
}"""


def run_youth(pg):
    fresh(pg)
    # 1명을 21세로 만들어 시즌 끝 졸업 대상으로
    setup = pg.evaluate("""() => {
      const G = DS.game, S = G.state();
      const y = S.youth.intake;
      y[0].age = 21; y[0].name = '졸업테스트'; y[0].pot = Math.max(y[0].pot || 70, 78);
      y[1].age = 16; y[2].age = 17;
      G.save(); G.renderAll();
      return { age: y[0].age, id: y[0].id, n: y.length };
    }""")
    ok('youth · 21세 유망주 준비', setup['age'] == 21 and setup['n'] == 3, setup)
    se = pg.evaluate(SEASON_END)
    ok('youth · 시즌 종료 도달', se['over'] is True, se)

    # ── ① 시즌 종료 → 무조건 팔리지 않고 결정 대기 ──
    ns = pg.evaluate("""() => {
      const G = DS.game, S = G.state();
      const before = { money: S.money, ids: S.youth.intake.map(q => q.id), n: S.youth.intake.length,
                       sold: (S.transfer && S.transfer.sold) || 0, season: S.season, gradLog: (S.youth.gradLog || []).length };
      G.newSeason();
      const S2 = G.state();
      return { before: before, season: S2.season, ask: S2.youth.gradAsk.length,
               askIds: S2.youth.gradAsk.map(q => q.id), askName: S2.youth.gradAsk[0] ? S2.youth.gradAsk[0].name : '',
               intake: S2.youth.intake.map(q => q.id), intakeN: S2.youth.intake.length,
               money: S2.money, sold: (S2.transfer && S2.transfer.sold) || 0, gradLog: (S2.youth.gradLog || []).length,
               log: (S2.log || []).slice(-3) };
    }""")
    ok('youth · 21세 유망주가 결정 대기로 이동', ns['ask'] == 1 and ns['askIds'] == [setup['id']], ns)
    ok('youth · 매각 처리 없음 — 매각수·졸업 기록·졸업 매각 로그 그대로',
       ns['sold'] == ns['before']['sold'] and ns['gradLog'] == ns['before']['gradLog']
       and not any('졸업 매각' in l for l in ns['log']),
       {'sold': ns['sold'], 'gradLog': ns['gradLog'], 'moneyBefore': ns['before']['money'], 'moneyAfter': ns['money']})
    ok('youth · 아카데미에서 빠지고 3명 보충도 미룸', setup['id'] not in ns['intake'] and ns['intakeN'] == 2, ns)
    ok('youth · 로그에 결정 대기 기록', any('졸업 대상' in l for l in ns['log']), ns['log'])

    time.sleep(1.0)
    modal = pg.evaluate("""() => {
      const m = document.getElementById('modal');
      const rows = [...m.querySelectorAll('.yg-row')];
      return { on: m ? m.className.indexOf('on') >= 0 : false, title: m ? (m.querySelector('.sheet-head b') || {}).textContent : '',
               rows: rows.length, btns: rows.map(r => [...r.querySelectorAll('button')].map(b => b.textContent.trim())),
               who: rows.map(r => (r.querySelector('.yg-who') || {}).innerText || ''),
               fee: rows.map(r => (r.querySelector('.yg-fee b') || {}).textContent),
               over: m ? m.scrollWidth > m.clientWidth + 1 : null };
    }""")
    ok('youth · 시즌 시작 시 결정 모달 자동 표시', modal['on'] and '졸업 결정' in modal['title'] and modal['rows'] == 1, modal)
    ok('youth · 선택지 두 개 (2군 잔류 / 매각 & 새 유소년)', modal['rows'] == 1 and len(modal['btns'][0]) == 2
       and '2군 잔류' in modal['btns'][0][0] and '매각' in modal['btns'][0][1], modal['btns'])
    ok('youth · 모달 가로 넘침 0 · 이름·이적료 표시', modal['over'] is False and '졸업테스트' in modal['who'][0]
       and any(c.isdigit() for c in (modal['fee'][0] or '')), modal['who'])
    time.sleep(0.2)
    shot(pg, f'{TAG}-youth-grad-ask')

    # ── ② [2군 잔류] — 아카데미로 복귀해 계속 육성 ──
    keep = pg.evaluate("""() => {
      const S = DS.game.state();
      const p = S.youth.gradAsk[0];
      const around = { id: p.id, name: p.name, age: p.age, ovr: DS.ratingOf(p), exp: p.expTotal || 0, lvl: p.level || 0 };
      const b = [...document.querySelectorAll('#modal .yg-row button')].find(x => x.textContent.indexOf('2군 잔류') >= 0);
      if (b) { b.click(); }
      const S2 = DS.game.state();
      const q = S2.youth.intake.find(x => x.id === around.id);
      return { around: around, ask: S2.youth.gradAsk.length, inIntake: !!q, age: q ? q.age : null,
               reserve: DS.game.reserveIds().indexOf(around.id) >= 0, intakeN: S2.youth.intake.length,
               money: S2.money, modalOn: document.getElementById('modal').className.indexOf('on') >= 0,
               log: (S2.log || []).slice(-2) };
    }""")
    ok('youth · [2군 잔류] 결정 후 대기 0', keep['ask'] == 0, keep)
    ok('youth · 아카데미에 그대로 남음 (계속 육성)', keep['inIntake'] is True and keep['intakeN'] >= 3, keep)
    ok('youth · 2군(U-18) 출전 등록도 유지', keep['reserve'] is True, keep['reserve'])
    ok('youth · 잔류는 매각이 아님 (자금 그대로)', keep['money'] == ns['money'], {'before': ns['money'], 'after': keep['money']})
    ok('youth · 모달 정리 (남은 대상 없음)', keep['modalOn'] is False, keep['modalOn'])
    ok('youth · 로그에 2군 잔류 기록', any('2군 잔류' in l for l in keep['log']), keep['log'])

    # ── ③ 잔류 선수가 다음 시즌에도 U-18 경기로 계속 성장하는가 ──
    grow = pg.evaluate("""() => {
      const G = DS.game, S = G.state();
      const p = S.youth.intake.find(x => x.id === '%s');
      const b = { exp: p.expTotal || 0, lvl: p.level || 0, ovr: DS.ratingOf(p), age: p.age, season: S.season };
      let guard = 0; while (!S.seasonOver && guard++ < 60) { G.simRound(); }
      const p2 = G.state().youth.intake.find(x => x.id === '%s');
      return { b: b, exp: p2 ? (p2.expTotal || 0) : -1, lvl: p2 ? (p2.level || 0) : -1, ovr: p2 ? DS.ratingOf(p2) : -1,
               season: G.state().season, over: G.state().seasonOver, inIntake: !!p2,
               reserve: G.reserveIds().indexOf('%s') >= 0 };
    }""" % (setup['id'], setup['id'], setup['id']))
    ok('youth · 잔류 선수가 다음 시즌 U-18 경기로 성장 (EXP 증가)', grow['inIntake'] and grow['exp'] > grow['b']['exp'], grow)
    ok('youth · 잔류 선수 2군 등록 유지', grow['reserve'] is True, grow)

    # ── ④ [매각 & 새 유소년] — 이적료 입금 + 자리 충원 ──
    ns2 = pg.evaluate("""() => {
      const G = DS.game, S = G.state();
      const before = { money: S.money, ids: S.youth.intake.map(q => q.id) };
      G.newSeason();
      const S2 = G.state();
      return { before: before, ask: S2.youth.gradAsk.length, askIds: S2.youth.gradAsk.map(q => q.id),
               askName: S2.youth.gradAsk[0] ? S2.youth.gradAsk[0].name : '', money: S2.money,
               intake: S2.youth.intake.map(q => q.id) };
    }""")
    ok('youth · 잔류시킨 22세 유망주가 다음 시즌 다시 결정 대상', ns2['ask'] == 1 and setup['id'] in ns2['askIds'], ns2)
    time.sleep(1.0)
    sell = pg.evaluate("""() => {
      const S = DS.game.state();
      const p = S.youth.gradAsk[0];
      const ovr = DS.ratingOf(p), pot = p.pot || 0;
      const feeExp = Math.max(600, Math.round(((ovr - 40) * (ovr - 40) * 4.2 + Math.max(0, pot - ovr) * 70 + (p.goals || 0) * 60) / 100) * 100);
      const before = { money: S.money, ids: S.youth.intake.map(q => q.id), sold: (S.transfer && S.transfer.sold) || 0, grad: (S.youth.gradLog || []).length };
      const b = [...document.querySelectorAll('#modal .yg-row button')].find(x => x.textContent.indexOf('매각') >= 0);
      if (b) { b.click(); }
      const S2 = DS.game.state();
      return { feeExp: feeExp, ovr: ovr, before: before, money: S2.money, d: S2.money - before.money,
               ask: S2.youth.gradAsk.length, intake: S2.youth.intake.map(q => q.id), intakeN: S2.youth.intake.length,
               sold: (S2.transfer && S2.transfer.sold) || 0, grad: (S2.youth.gradLog || []).length,
               gradName: S2.youth.gradLog[0] ? S2.youth.gradLog[0].name : '',
               modalOn: document.getElementById('modal').className.indexOf('on') >= 0,
               newcomers: S2.youth.intake.filter(q => before.ids.indexOf(q.id) < 0).map(q => ({ name: q.name, rar: q.rarity, pot: q.pot })) };
    }""")
    ok('youth · [매각] 이적료 입금 = 졸업 이적료 공식', sell['d'] == sell['feeExp'], sell)
    ok('youth · 결정 대기 0 · 아카데미 3명 충원', sell['ask'] == 0 and sell['intakeN'] == 3, sell)
    ok('youth · 새 유소년 입단 (은 등급 이상)', len(sell['newcomers']) == 1
       and sell['newcomers'][0]['rar'] in ('eun', 'geum', 'legend', 'silver', 'gold'), sell['newcomers'])
    ok('youth · 졸업 기록 · 매각 수 반영', sell['grad'] > sell['before']['grad'] and sell['sold'] == sell['before']['sold'] + 1,
       {'grad': sell['grad'], 'sold': sell['sold']})
    ok('youth · 모달 정리', sell['modalOn'] is False, sell['modalOn'])

    # ── ⑤ 아카데미 카드의 결정 대기 안내 · 재진입 버튼 ──
    pg.evaluate("""() => {
      const G = DS.game, S = G.state();
      const p = S.youth.intake[0];
      S.youth.intake = S.youth.intake.filter(q => q.id !== p.id);
      S.youth.gradAsk.push(p);
      G.save(); G.renderAll();
    }""")
    pg.evaluate("() => { DS.game.setTab('club'); DS.game.viewClub('youth'); }")
    time.sleep(0.6)
    card = pg.evaluate("""() => {
      const box = document.querySelector('.yth-grad.ask');
      const btn = box ? box.querySelector('button[data-act="ygradopen"]') : null;
      return { found: !!box, txt: box ? box.innerText.replace(/\\s+/g, ' ').trim() : '', btn: btn ? btn.textContent.trim() : null,
               over: document.documentElement.scrollWidth > window.innerWidth + 1 };
    }""")
    ok('youth · 아카데미 카드에 졸업 결정 대기 안내', card['found'] and '졸업 결정 대기' in card['txt'] and bool(card['btn']), card)
    ok('youth · 카드 가로 넘침 0', not card['over'], card)
    shot(pg, f'{TAG}-youth-card')
    pg.evaluate("() => { const b = document.querySelector('button[data-act=\"ygradopen\"]'); if (b) { b.click(); } }")
    time.sleep(0.5)
    again = pg.evaluate("""() => { const m = document.getElementById('modal');
      return { on: m.className.indexOf('on') >= 0, rows: m.querySelectorAll('.yg-row').length }; }""")
    ok('youth · 카드에서 모달 다시 열기', again['on'] and again['rows'] == 1, again)
    shot(pg, f'{TAG}-youth-grad-modal')
    pg.evaluate("() => DS.game.closeModal()")


# ─────────────────────  ③ 화면 회귀  ─────────────────────
def run_layout(pg):
    fresh(pg)
    ov = no_overflow(pg)
    ok('layout · 홈 가로 넘침 0', not ov['over'], ov)
    shot(pg, f'{TAG}-home')
    ml = pg.evaluate("() => ({ home: !!document.getElementById('screen-home'), errs: (window.__DS_ERRS || []).length })")
    ok('layout · 홈 화면 렌더 · 에러 0', ml['home'] and ml['errs'] == 0, ml)
    pg.evaluate("() => DS.game.setTab('squad')")
    time.sleep(0.5)
    sq = pg.evaluate("() => ({ over: document.documentElement.scrollWidth > window.innerWidth + 1, tok: document.querySelectorAll('#screen-squad .tok, #screen-squad .pcard').length })")
    ok('layout · 스쿼드 가로 넘침 0 · 선수 토큰 표시', not sq['over'] and sq['tok'] > 0, sq)
    shot(pg, f'{TAG}-squad')
    pg.evaluate("() => DS.game.setTab('home')")
    time.sleep(0.3)
    match_on(pg)
    mv = pg.evaluate("""() => ({ over: document.documentElement.scrollWidth > window.innerWidth + 1,
      hud: !!(document.querySelector('.m-top') && document.getElementById('m-gf') && document.getElementById('m-clock')),
      mute: !!document.getElementById('m-mute'),
      errs: (window.__DS_ERRS || []).length })""")
    ok('layout · 경기 HUD(스코어·시계·음소거) 표시 · 가로 넘침 0 · 에러 0',
       mv['hud'] and mv['mute'] and not mv['over'] and mv['errs'] == 0, mv)
    shot(pg, f'{TAG}-match')
    time.sleep(1.5)
    shot(pg, f'{TAG}-match-b')
    pg.evaluate("() => { if (DS.Match.running) { DS.Match.stop(); } }")
    time.sleep(0.6)
    ok('layout · 콘솔 에러 0', not ERRS, ERRS[:3])


# ─────────────────────  ④ 라이브  ─────────────────────
def run_live(pg):
    for rel in PAGES:
        try:
            a, b = md5_local(rel), md5_live(BASE, rel)
            ok('live · md5 ' + rel, a == b, a[:8] + ' / ' + b[:8])
        except Exception as e:
            ok('live · md5 ' + rel, False, str(e)[:80])
    goto(pg)
    ok('live · URL v=56&b=58', 'v=56&b=58' in pg.url, pg.url)
    pg.evaluate('localStorage.clear()')
    goto(pg)
    pg.evaluate("() => { const S = DS.game.state(); S.tut = { done: true, step: 0, runs: 1 }; DS.game.save(); DS.game.renderAll(); }")
    u = pg.evaluate(UNLOCK)
    time.sleep(0.8)
    l = pg.evaluate("() => ({ bgm: DS.Bgm.state(), aud: DS.Match.audioState(), sc: DS.Bgm.score(), title: document.title })")
    ok('live · 로비 BGM 32마디 · 볼륨 0.68', l['bgm']['theme'] == 'lobby' and l['bgm']['bars'] == 32 and abs(l['bgm']['gain'] - 0.68) < 0.02, l['bgm'])
    ok('live · v56 타이틀', 'v56' in l['title'], l['title'])
    match_on(pg)
    s = pg.evaluate("() => ({ bgm: DS.Bgm.state(), aud: DS.Match.audioState(), errs: (window.__DS_ERRS || []).length })")
    ok('live · 경기 앰비언스 0 · 경기 BGM 0.82', s['aud']['ambSrc'] is False and s['aud']['ambGain'] == 0
       and s['bgm']['theme'] == 'match' and abs(s['bgm']['gain'] - 0.82) < 0.03, s)
    m = pg.evaluate(MEASURE, 2500)
    ok('live · 경기 BGM 소리 있음 · 클리핑 0', m['rms'] > 0.01 and m['clip'] == 0, m)
    ok('live · JS 에러 0', s['errs'] == 0 and not ERRS, ERRS[:3])
    shot(pg, f'{TAG}-live-match')
    pg.evaluate("() => { if (DS.Match.running) { DS.Match.stop(); } }")


def main():
    with sync_playwright() as p:
        b = p.chromium.launch(args=['--no-sandbox', '--autoplay-policy=no-user-gesture-required'])
        pg = b.new_page(viewport={'width': 844, 'height': 390})
        pg.on('console', lambda m: (CONS.append(m.text), ERRS.append('CONSOLE ' + m.text)) if m.type == 'error' else CONS.append(m.text))
        pg.on('pageerror', lambda e: ERRS.append('PAGEERROR ' + str(e)))
        pg.on('response', lambda r: ERRS.append(f'HTTP {r.status} {r.url}') if r.status >= 400 else None)
        try:
            if LIVE or MODE == 'live':
                run_live(pg)
            else:
                if MODE in ('all', 'audio'):
                    run_audio(pg)
                if MODE in ('all', 'lobby'):
                    run_lobby(pg)
                if MODE in ('all', 'youth'):
                    run_youth(pg)
                if MODE in ('all', 'layout'):
                    run_layout(pg)
                ok('console · 에러 0', not ERRS, ERRS[:3])
        finally:
            b.close()
    if srv:
        srv.terminate()
    bad = [r for r in RESULTS if not r[0]]
    print(f"\n=== {len(RESULTS) - len(bad)}/{len(RESULTS)} PASS ===")
    if bad:
        print('FAILED: ' + ', '.join(r[1] for r in bad))
        sys.exit(1)


main()
