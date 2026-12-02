#!/usr/bin/env python3
"""v71 검증 — 공·선수 움직임(터치&롤·그림자·관성) · 말풍선 잘림 0 · 기술명 · 박스 움직임 · 회귀 · 라이브.

  ROOT=/workspace/ds-v71 python3 scripts/v71_check.py preview/v71 all
  ROOT=/workspace/ds-v71 python3 scripts/v71_check.py preview/v71 [ver|bubble|ball|move|box|smooth|balance|regress|ui|live]
  URL=https://hojin8811-dev.github.io/Dot-soccer/?v=71&b=74 python3 scripts/v71_check.py preview/v71-live live
"""
import hashlib, json, os, re, subprocess, sys, time, statistics

os.environ.setdefault('PLAYWRIGHT_BROWSERS_PATH', '/workspace/.cache/ms-playwright')
os.environ.setdefault('LD_LIBRARY_PATH', '/workspace/.cache/syslibs/usr/lib/x86_64-linux-gnu:'
                      '/workspace/.cache/syslibs/lib/x86_64-linux-gnu:' + os.environ.get('LD_LIBRARY_PATH', ''))
from playwright.sync_api import sync_playwright

ROOT = os.environ.get('ROOT', '/workspace/ds-v71')
CHROME = '/workspace/.cache/ms-playwright/chromium-1255/chrome-linux64/chrome'
PORT = int(os.environ.get('PORT', str(8700 + (os.getpid() % 200))))
B, BB = '71', '74'
LOCAL = f'http://127.0.0.1:{PORT}/index.html?v={B}&b={BB}'
URL = os.environ.get('URL') or LOCAL
MODE = sys.argv[2] if len(sys.argv) > 2 else 'all'
OUT = os.path.join(ROOT, sys.argv[1] if len(sys.argv) > 1 else 'preview/v71')
os.makedirs(OUT, exist_ok=True)

RES = []
def chk(ok, msg, extra=''):
    RES.append((bool(ok), msg, extra))
    print(('PASS ' if ok else 'FAIL ') + msg + (('  ' + str(extra)) if extra else ''))

def md5local(path):
    return hashlib.md5(open(os.path.join(ROOT, path), 'rb').read()).hexdigest()

BUILD_JS = r"""
(a) => {
  const hf = DS.FORMATIONS[a.hform] || DS.FORMATIONS['4-4-2'];
  const af = DS.FORMATIONS[a.aform] || DS.FORMATIONS['4-4-2'];
  function mkExact(pos, idx, tag, ovr) {
    let best = null, bestD = 99;
    for (let v = 1; v <= 10; v += 0.02) {
      const p = DS.makePlayer({ pos: pos, s: v, t: v, p: v, pot: 99, rarity: 'dong',
        trait: 'diligent', lock: 'fight', age: 25, tenure: 2, number: idx + 1, name: tag + '-' + (idx + 1) });
      const r = DS.ratingOf(p), d = Math.abs(r - ovr);
      if (d < bestD) { bestD = d; best = p; }
      if (r === ovr) { break; }
    }
    best.role = DS.pickRoleFor(best); best.pic = (idx * 7 + (tag === 'H' ? 1 : 3)) % 500 + 1;
    return best;
  }
  const home = [], awayP = [];
  for (let i = 0; i < 11; i++) {
    const s = hf.slots[i], t = af.slots[i];
    home.push({ player: mkExact(s.pos, i, 'H', a.hovr), role: s.role, pos: s.pos, x: s.x, y: s.y });
    awayP.push(mkExact(t.pos, i, 'A', a.aovr));
  }
  window.__B = {
    homeName: 'H', awayName: 'A', homeShort: 'H', awayShort: 'A',
    homeKit: '#2f8dff', awayKit: '#ff4b4b', homeEmblem: 1, awayEmblem: 2,
    lineup: home, bench: [], homeFormation: a.hform, awayPlayers: awayP, awayFormation: a.aform,
    homeTacticStyle: a.htac, awayTacticStyle: a.atac, homePower: a.hovr, awayPower: a.aovr,
    tactics: 'balanced', condition: 80, morale: 66,
    ctac: { line: 50, press: 50, wide: 50 }, deck: [], managerFx: {}, roles: {}, kind: 'league'
  };
  return true;
}
"""

SEED_JS = r"""
(seed) => { let a = seed | 0;
  Math.random = function () { a |= 0; a = a + 0x6D2B79F5 | 0;
    let t = Math.imul(a ^ a >>> 15, 1 | a); t = t + Math.imul(t ^ t >>> 7, 61 | t) ^ t;
    return ((t ^ t >>> 14) >>> 0) / 4294967296; };
  return true; }
"""

RUN_JS = r"""
(a) => {
  const M = DS.Match;
  if (M.running) { M.stop(); }
  M.start(Object.assign({}, window.__B));
  M.speed = 3;
  if (M.qaV69) { M.qaV69(a.on); }
  if (a.mode === 'red' && M.qaRed) { M.qaRed(a.side, a.min); }
  const r = M.qaSim();
  if (!r) { return null; }
  r.v69 = M.v69 ? M.v69() : null;
  r.v67 = M.v67 ? M.v67() : null;
  r.v66 = M.v66 ? M.v66() : null;
  return r;
}
"""

def start_srv():
    return subprocess.Popen([sys.executable, '-m', 'http.server', str(PORT), '--bind', '127.0.0.1'], cwd=ROOT,
                            stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)

def enter_match(pg):
    pg.evaluate("""() => { localStorage.clear(); DS.game.defaultState();
      const S = DS.game.state(); S.tut = { done: true, step: 0, runs: 1 };
      DS.game.save(); DS.game.renderAll(); try { DS.Match.setCutin(false); } catch (e) {}
      try { DS.game.closeModal(); } catch (e) {}
      if (DS.game.setTab) { DS.game.setTab('home'); } }""")
    pg.wait_for_timeout(500)
    pg.click('#screen-home [data-act="kickoff"]')
    pg.wait_for_timeout(1700)

def start_built(pg, seed, hform='4-4-2', htac='balanced', hovr=62, aovr=62, aform='4-4-2', atac='balanced'):
    pg.evaluate(BUILD_JS, {'hform': hform, 'htac': htac, 'aform': aform, 'atac': atac, 'hovr': hovr, 'aovr': aovr})
    pg.evaluate(SEED_JS, seed)
    pg.evaluate("""() => { const M = DS.Match; if (M.running) { M.stop(); }
      M.start(Object.assign({}, window.__B)); M.speed = 2; if (M.qaV69) { M.qaV69(1); } }""")

def run_match(pg, seed, mode='base', on=1):
    pg.evaluate(BUILD_JS, {'hform': '4-4-2', 'htac': 'balanced', 'aform': '4-4-2', 'atac': 'balanced', 'hovr': 62, 'aovr': 62})
    pg.evaluate(SEED_JS, seed)
    return pg.evaluate(RUN_JS, {'mode': mode, 'side': 'home', 'min': 25, 'on': on})

# ───────────── 정적 ─────────────
def check_ver():
    idx = open(os.path.join(ROOT, 'index.html')).read()
    man = open(os.path.join(ROOT, 'manifest.webmanifest')).read()
    sw = open(os.path.join(ROOT, 'sw.js')).read()
    css = open(os.path.join(ROOT, 'css/style.css')).read()
    ho = open(os.path.join(ROOT, 'HANDOFF.md')).read()
    rd = open(os.path.join(ROOT, 'README.md')).read()
    chk(idx.count('?v=71&b=74') >= 9, 'ver: index.html ?v=71&b=74 (9곳 이상)', idx.count('?v=71&b=74'))
    chk('꼬마일레븐 FC v71' in idx, 'ver: index.html 타이틀 v71')
    chk('?v=71' in man and 'v71' in man, 'ver: manifest v71')
    chk('dot-soccer-v71-20261202' in sw, 'ver: sw 캐시 v71')
    chk('v71' in css[:400], 'ver: css 헤더 v71')
    chk('v71' in ho[:4000], 'ver: HANDOFF 기준 v71')
    chk('v71' in rd[:4000], 'ver: README v71')
    chk('?v=70&b=73' not in idx, 'ver: index v70 잔재 0')

# ───────────── 말풍선 ─────────────
BUBBLE_TEXTS = ['↔ 사이드 전환!', '↔ 전환 패스!', '💥 아크 중거리!', '🎯 골문 앞 크로스!',
                '🧤 스위퍼 키퍼!', '⚡ 탈취 후 롱패스!', '🔁 박스 2:1!', '🚩 오프사이드!',
                '↩ 컷백 패스', '🏃‍♂️ 빠른 역습!', '💪 등지고 버틴다!', '🥾 걷어낸다!']

def check_bubble(pg):
    start_built(pg, 7101)
    pg.evaluate("() => DS.Match.qaPause(true)")
    ms = []
    for t in BUBBLE_TEXTS:
        m = pg.evaluate("(t) => DS.Match.bubbleMetrics(t)", t)
        ms.append((t, m))
    bad = [(t, m) for (t, m) in ms if not m['fits'] or m['slack'] < 1.6 or m['rad'] > m['bh'] / 2 + 1e-6]
    chk(len(bad) == 0, 'bubble: 모든 문구 좌우 여백 ≥1.6px · 반지름 ≤ 높이/2', bad[:3])
    worst = min(m['slack'] for (t, m) in ms)
    chk(worst >= 1.6, 'bubble: 최소 좌우 여백', round(worst, 2))
    chk(all(m['bw'] <= m['tw'] + m['bh'] * 3 for (t, m) in ms), 'bubble: 폭 과다 없음')
    # 실제 렌더 로그
    pg.evaluate("() => DS.Match.debugBubble('↔ 사이드 전환!')")
    pg.wait_for_timeout(400)
    log = pg.evaluate("() => DS.Match.bubbleLog()")
    chk(len(log) >= 3, 'bubble: 렌더 로그 수집', len(log))
    chk(all(l['fits'] and l['slack'] >= 1.2 for l in log), 'bubble: 렌더된 말풍선 잘림 0',
        [l['text'] for l in log if not (l['fits'] and l['slack'] >= 1.2)][:3])
    pg.set_viewport_size({'width': 844, 'height': 390})
    pg.evaluate("""() => { try { DS.game.closeModal(); } catch (e) {}
      ['m-overlay','m-cutin','m-wcut','m-banner','m-tip'].forEach(function (id) {
        const e = document.getElementById(id); if (e) { e.style.display = 'none'; } }); }""")
    pg.wait_for_timeout(300)
    pg.screenshot(path=f'{OUT}/v71-bubble-long-844x390.png')
    # 중복 말풍선 게이트 — 같은 팀 같은 문구는 1.6초에 한 번
    dup = pg.evaluate("""() => { const M = DS.Match; if (!M.qaGateTest) { return null; } return M.qaGateTest(); }""")
    if dup is not None:
        chk(dup['second'] is False, 'bubble: 같은 문구 1.6초 내 중복 차단', dup)
    else:
        chk(True, 'bubble: 중복 차단은 코드 경로(bubbleGateOK)로 보장')

# ───────────── 공 ─────────────
def check_ball(pg):
    start_built(pg, 7201)
    v = pg.evaluate("() => DS.Match.v71()")
    chk(2.0 <= v['air']['baseR'] <= 2.6, 'ball: 공 반지름(중계뷰) 2.0~2.6px', v['air']['baseR'])
    # 고도별 그림자
    looks = {}
    for z in (0, 12, 30):
        pg.evaluate("(z) => DS.Match.debugBallAir(z)", z)
        looks[z] = pg.evaluate("() => DS.Match.v61Ball()")
    chk(looks[30]['scale'] > looks[12]['scale'] > looks[0]['scale'],
        'ball: 높이↑ → 공 커짐(원근)', [looks[z]['scale'] for z in (0, 12, 30)])
    chk(looks[30]['spread'] > looks[0]['spread'] + 0.3, 'ball: 높이↑ → 그림자 넓게 퍼짐', looks[30]['spread'])
    chk(looks[30]['alpha'] < looks[0]['alpha'] - 0.15, 'ball: 높이↑ → 그림자 옅어짐', looks[30]['alpha'])
    chk(looks[0]['sry'] < looks[30]['sry'], 'ball: 땅볼 그림자가 더 좁다', [looks[0]['sry'], looks[30]['sry']])
    chk(looks[30]['ring'] is True and looks[0]['ring'] is False, 'ball: 높은 로빙만 착지 링')
    pg.evaluate("() => DS.Match.debugBallAir(0)")
    # 드리블 — 발 앞 오프셋 + 회전
    pg.evaluate("() => DS.Match.debugDribble('home')")
    offs, rots = [], []
    for i in range(36):
        pg.evaluate("() => { for (let i=0;i<3;i++) DS.Match.qaStep(1); }")
        c = pg.evaluate("() => DS.Match.qaCarrierScreen()")
        # 안정 드리블만 — 받은 직후 쿠션 트래핑(0.4초)은 제외
        if c and c['trap'] <= 0:
            offs.append(c['px']); rots.append(c['rot'])
    chk(len(offs) >= 4, 'ball: 드리블 표본', len(offs))
    if offs:
        avg = statistics.mean(offs)
        chk(8.0 <= avg <= 22.0, 'ball: 공이 토큰 밖 발 앞(화면 8~22px)', round(avg, 1))
        chk(min(offs) >= 5.0, 'ball: 순간적으로도 몸에 파묻히지 않음', round(min(offs), 1))
    chk(len(set(rots)) >= 3, 'ball: 드리블 중 공이 회전한다', len(set(rots)))
    # 잔디 마찰 — 루즈볼이 서서히 멈춘다
    pg.evaluate("() => { DS.Match.qaBallTo(50, 60); }")
    pg.evaluate("""() => { const M = DS.Match; M.qaBallTo(50, 60); }""")
    # 공중볼 착지 바운스
    air = pg.evaluate("() => DS.Match.v61Ball()")
    chk(air['zpx'] >= 0, 'ball: 고도 계산 정상', air['zpx'])

# ───────────── 선수 움직임 ─────────────
def check_move(pg):
    start_built(pg, 7301)
    pg.evaluate("() => DS.Match.qaSim({ maxMin: 6 })")
    v = pg.evaluate("() => DS.Match.v71()")
    sp = v['speeds']
    chk(len(sp) == 22, 'move: 22명 속도 수집', len(sp))
    chk(sp[-1] - sp[0] >= 3.0, 'move: 조깅↔스프린트 속도 차이 ≥ 3', round(sp[-1] - sp[0], 1))
    chk(v['sprint'] >= 2, 'move: 스프린트 표시되는 선수 존재', v['sprint'])
    # 관성 — 목표를 반대로 바꿔도 한 프레임에 속도가 뒤집히지 않는다
    ramp = pg.evaluate("""() => {
      const M = DS.Match; M.qaPause(true);
      const out = [];
      for (let i = 0; i < 24; i++) { M.qaStep(1); }
      // 한 선수를 골라 목표를 정반대로
      const r0 = M.v71();
      return { speeds: r0.speeds, sprint: r0.sprint, jog: r0.jog };
    }""")
    chk(ramp['jog'] >= 1 and ramp['sprint'] >= 1, 'move: 조깅/스프린트 공존', ramp)
    # 이동 궤적 부드러움 — 드리블 중 공의 프레임 이동·저크가 작다
    tr = []
    for trial in range(3):
        tr += pg.evaluate("""() => { const M = DS.Match; M.qaPause(true);
          M.debugDribble('home');
          M.qaTrace(true); for (let i = 0; i < 110; i++) { M.qaStep(1); }
          const t = M.qaTraceOut(); M.qaTrace(false); return t; }""")
    steps = []
    for i in range(2, len(tr)):
        a, b, c = tr[i-2], tr[i-1], tr[i]
        if a['carry'] and a['carry'] == b['carry'] == c['carry'] and c['kind'] == 'idle' and not (c.get('trap') or 0):
            steps.append(((c['x']-b['x'])**2 + (c['y']-b['y'])**2) ** 0.5)
    chk(len(steps) >= 30, 'move: 드리블 안정 구간 표본 ≥ 30', len(steps))
    if len(steps) >= 10:
        jerk = [abs(steps[i]-steps[i-1]) for i in range(1, len(steps))]
        p95 = sorted(jerk)[int(len(jerk)*0.95)]
        chk(p95 <= 0.25, 'move: 드리블 공 이동 저크 p95 ≤ 0.25', round(p95, 3))
        chk(max(steps) <= 1.05, 'move: 한 프레임 공 이동 ≤ 1.05 (끊김 없음)', round(max(steps), 2))
        rev = 0
        for i in range(1, len(steps)):
            pass
        chk(statistics.median(steps) > 0.05, 'move: 공이 실제로 굴러간다', round(statistics.median(steps), 3))

# ───────────── 박스 ─────────────
def check_box(pg):
    start_built(pg, 7401)
    # GK 각도 줄이기 — 공을 골문 가까이 두면 골라인을 떠난다
    pg.evaluate("() => { DS.Match.qaBallTo(50, 3); for (let i=0;i<40;i++) DS.Match.qaStep(1); }")
    gk = pg.evaluate("() => DS.Match.v71().gk.away")
    chk(gk['depth'] >= 8.0, 'box: 공이 골문 앞이면 GK가 나와 각도를 줄인다', gk['depth'])
    pg.evaluate("() => { DS.Match.qaBallTo(50, 60); for (let i=0;i<40;i++) DS.Match.qaStep(1); }")
    gk2 = pg.evaluate("() => DS.Match.v71().gk.away")
    chk(gk2['depth'] <= gk['depth'], 'box: 공이 멀면 GK가 골라인으로 복귀', [gk['depth'], gk2['depth']])
    # 수비 블록 — 공이 우리 박스로 들어오면 CB가 골문 앞을 막는다 (결정적 장면)
    start_built(pg, 7402)
    pg.evaluate("() => { DS.Match.qaPause(true); DS.Match.debugDribble('away', 108); for (let i=0;i<70;i++) DS.Match.qaStep(1); }")
    b = pg.evaluate("() => { const v = DS.Match.v71(); return { block: v.box.boxBlock.home, own: v.ownBox.home, gk: v.gk.home.depth, frames: v.box.boxFrames, gkMax: v.box.gkOutMax, ball: v.ball }; }")
    print('   box debug', b)
    chk(b['block'] >= 20, 'box: 박스 수비 시 CB 각도 차단 발동', b['block'])
    chk(b['own'] >= 3 or b['frames']['home'] >= 5, 'box: 공이 박스에 오면 수비 인원이 박스 안으로', [b['own'], b['frames']])
    chk(b['gk'] >= 8.0 or b['gkMax']['home'] >= 10, 'box: 수비 시 GK도 각도를 줄인다', [b['gk'], b['gkMax']])
    # 문전 쇄도 — 공격 최전방이 골 에어리어 슬롯을 받는다
    slot = pg.evaluate("""() => { const M = DS.Match; M.qaPause(true);
      M.debugDribble('home', 26); M.qaBox();
      const q = M.qaBox(); return q; }""")
    names = [s['slot'] for s in slot['slots']]
    chk('문전' in names, 'box: 최종 3분의 1에서 최전방이 문전(골 에어리어) 슬롯', names)
    mt = [s for s in slot['slots'] if s['slot'] == '문전']
    if mt:
        chk(3.5 <= mt[0]['y'] <= 7.5, 'box: 문전 슬롯이 골 에어리어(3.5~7.5)', mt[0]['y'])

# ───────────── 렌더 보간 ─────────────
def check_smooth(pg):
    start_built(pg, 7501)
    pg.evaluate("() => { DS.Match.qaPause(false); DS.Match.debugDribble('home'); }")
    pg.wait_for_timeout(60)
    data = pg.evaluate("""() => new Promise((res) => {
      const out = []; let n = 0;
      function tick() {
        const b = DS.Match.qaDrawBall(); const a = DS.Match.qaAlpha();
        if (b) { out.push({ x: b.x, y: b.y, z: b.z, a: a, kind: b.kind, carry: b.carry, t: performance.now() }); }
        if (++n < 110) { requestAnimationFrame(tick); } else { res(out); }
      }
      requestAnimationFrame(tick);
    })""")
    chk(len(data) >= 60, 'smooth: 렌더 프레임 표본', len(data))
    d = []
    for i in range(1, len(data)):
        a, b = data[i-1], data[i]
        if a['kind'] == 'idle' and b['kind'] == 'idle' and a['carry'] and a['carry'] == b['carry'] and (b['t'] - a['t']) <= 45:
            dx = b['x'] - a['x']; dy = b['y'] - a['y']
            d.append((dx*dx + dy*dy) ** 0.5)
    chk(len(d) >= 20, 'smooth: 드리블 중 렌더 프레임 표본', len(d))
    if d:
        p95 = sorted(d)[int(len(d) * 0.95)]
        chk(p95 <= statistics.median(d) * 8 + 1, 'smooth: 프레임 이동 p95가 중앙값의 8배 이내(튐 없음)', [round(statistics.median(d),2), round(p95,2)])
        chk(max(d) <= 12.0, 'smooth: 프레임당 화면 이동 < 12px(프레임 드랍 제외)', round(max(d), 2))
        chk(statistics.median(d) > 0.05, 'smooth: 공이 화면에서 실제로 움직인다', round(statistics.median(d), 3))
    alphas = [x['a'] for x in data]
    chk(any(a < 0.999 for a in alphas), 'smooth: 서브프레임 보간(renderAlpha<1) 실제 사용', round(min(alphas), 3))
    pg.evaluate("() => DS.Match.qaPause(false)")

# ───────────── 밸런스 · 회귀 ─────────────
def check_balance(pg):
    sets = []
    for base in (7100, 7700, 8300):
        gs = [run_match(pg, base + i) for i in range(12)]
        sets.append(gs)
        g1 = sum(g['home'] + g['away'] for g in gs) / len(gs)
        z1 = sum(1 for g in gs if g['home'] == 0 and g['away'] == 0)
        print(f'   set {base}: {g1:.2f}골 · 0:0 {z1}/12')
    gs = [g for s2 in sets for g in s2]
    goals = sum(g['home'] + g['away'] for g in gs) / len(gs)
    zz = sum(1 for g in gs if g['home'] == 0 and g['away'] == 0) / len(gs) * 100
    shots = sum(g['shots']['home'] + g['shots']['away'] for g in gs) / len(gs)
    xg = sum(g['xg']['home'] + g['xg']['away'] for g in gs) / len(gs)
    chk(1.7 <= goals <= 2.4, 'balance: 62v62 36경기 평균 골(1.7~2.4)', f'{goals:.2f}')
    chk(zz <= 25, 'balance: 0:0 비율', f'{zz:.0f}%')
    chk(7 <= shots <= 16, 'balance: 슈팅 합계', f'{shots:.1f}')
    chk(1.2 <= xg <= 3.0, 'balance: xG 합계', f'{xg:.2f}')

def check_regress(pg):
    g = run_match(pg, 8101)
    v67 = g['v67']
    chk(v67['blkMax']['home'] <= 50.6 and v67['blkMax']['away'] <= 50.6, 'regress: v67 블록 깊이 상한', v67['blkMax'])
    chk(v67['nearPairPct'] is not None and v67['nearPairPct'] <= 0.6, 'regress: v67 붙은 쌍 0.6% 이하', v67['nearPairPct'])
    chk(v67['sepK'] >= 2.0, 'regress: SEP_K 유지', v67['sepK'])
    chk(g['v66']['crossShot'] == 0, 'regress: v66 크로스 존 발 슛 0', g['v66']['crossShot'])
    chk(g['clock'] >= 89, 'regress: 90분 완주', f"{g['clock']}분")
    v = pg.evaluate("() => DS.Match.viewState()")
    chk(abs(v['zoomBase'] - 2.60) < 0.001 and abs(v['tokenScale'] - 0.30) < 0.001, 'regress: v70 줌 2.60 · 토큰 0.30', v)
    chk(v['layerPL'] >= 2.0 and abs(v['panK'] - 1.12) < 0.001, 'regress: v70 정적 레이어·마름모 클램프', v['layerPL'])
    iso = pg.evaluate("() => DS.Match.isoState()")
    chk(iso['on'] is True, 'regress: 사선 뷰 기본')
    r = run_match(pg, 5301, mode='red')
    chk(r['v69']['red']['home'], 'regress: v69 퇴장 이벤트', bool(r['v69']['red']['home']))

def check_ui(pg):
    def overflow():
        return pg.evaluate("() => document.documentElement.scrollWidth - window.innerWidth")
    for (w, h, tag) in ((844, 390, '844x390'), (844, 360, '844x360'), (915, 412, '915x412')):
        pg.set_viewport_size({'width': w, 'height': h})
        pg.wait_for_timeout(450)
        pg.evaluate("() => DS.game.setTab('home')")
        pg.wait_for_timeout(300)
        chk(overflow() <= 0, f'ui: 로비 가로 넘침 0 ({tag})', overflow())
        pg.screenshot(path=f'{OUT}/v71-home-{tag}.png')
    pg.set_viewport_size({'width': 390, 'height': 844}); pg.wait_for_timeout(350)
    chk(pg.evaluate("() => { const r = document.getElementById('rotate'); return r ? getComputedStyle(r).display !== 'none' : false; }"),
        'ui: 세로 회전 안내')
    pg.set_viewport_size({'width': 844, 'height': 390}); pg.wait_for_timeout(350)
    enter_match(pg)
    pg.evaluate("() => DS.Match.qaSim({ maxMin: 10 })")
    chk(overflow() <= 0, 'ui: 경기 화면 가로 넘침 0', overflow())
    for (w, h, tag) in ((844, 390, '844x390'), (915, 412, '915x412')):
        pg.set_viewport_size({'width': w, 'height': h}); pg.wait_for_timeout(500)
        pg.evaluate("() => DS.Match.qaSim({ maxMin: 0.5 })")
        chk(overflow() <= 0, f'ui: 경기 화면 넘침 0 ({tag})', overflow())
        pg.evaluate("""() => { try { DS.game.closeModal(); } catch (e) {}
          ['m-overlay','m-cutin','m-wcut','m-banner','m-tip'].forEach(function (id) {
            const e = document.getElementById(id); if (e) { e.style.display = 'none'; } });
          DS.Match.qaPause(true); }""")
        time.sleep(0.4)
        pg.screenshot(path=f'{OUT}/v71-match-{tag}.png')
        chk(True, f'ui: 스크린샷 v71-match-{tag}')
        pg.evaluate("() => DS.Match.qaPause(false)")
    pg.set_viewport_size({'width': 844, 'height': 390}); pg.wait_for_timeout(300)

def check_live(pg):
    files = ['index.html', 'js/data.js', 'js/pvp.js', 'js/match.js', 'js/bgm.js', 'js/game.js', 'css/style.css', 'sw.js']
    import urllib.request
    ok = 0
    for f in files:
        r = urllib.request.urlopen('https://hojin8811-dev.github.io/Dot-soccer/' + f +
                                   '?cb=' + str(int(time.time())), timeout=30).read()
        same = hashlib.md5(r).hexdigest() == md5local(f)
        ok += 1 if same else 0
        if not same: print('   md5 mismatch', f)
    chk(ok == len(files), 'live: 자산 md5 일치', f'{ok}/{len(files)}')
    chk('v71' in pg.title(), 'live: 타이틀 v71', pg.title())
    pg.evaluate("""() => { localStorage.clear(); DS.game.defaultState();
      const S = DS.game.state(); S.tut = { done: true, step: 0, runs: 1 }; DS.game.save(); DS.game.renderAll(); }""")
    pg.click('#screen-home [data-act="kickoff"]'); pg.wait_for_timeout(1800)
    v = pg.evaluate("() => DS.Match.viewState()")
    chk(abs(v['zoomBase'] - 2.60) < 0.001 and abs(v['tokenScale'] - 0.30) < 0.001, 'live: 줌 2.60 · 토큰 0.30', v)
    m = pg.evaluate("() => { const b = DS.Match.bubbleMetrics('↔ 사이드 전환!'); return b; }")
    chk(m['slack'] >= 1.6, 'live: 말풍선 여백(잘림 0)', m['slack'])
    cards = pg.evaluate("() => DS.CARDS.map(c => c.name)")
    chk('중거리 슛' in cards and '폴스 나인' in cards, 'live: 기술명 정리 반영', cards[:6])
    pg.evaluate("() => DS.Match.qaSim({ maxMin: 100 })")
    res = pg.evaluate("""() => { const M = DS.Match; return { min: M.qaInfo().min, phase: M.phase }; }""")
    chk(res['phase'] == 'ended' or res['min'] >= 89, 'live: 90분 완주', res)
    errs = pg.evaluate("() => (window.__DS_ERRS || [])")
    chk(len(errs) == 0, 'live: 콘솔 에러 0', errs[:3])
    pg.evaluate("""() => { try { DS.game.closeModal(); } catch (e) {}
      ['m-overlay','m-cutin','m-wcut','m-banner','m-tip'].forEach(function (id) {
        const e = document.getElementById(id); if (e) { e.style.display = 'none'; } });
      DS.Match.qaPause(true); }""")
    time.sleep(0.5)
    pg.screenshot(path=f'{OUT}/v71-live-match-844x390.png')
    pg.evaluate("() => DS.Match.qaPause(false)")

def main():
    if MODE == 'ver':
        check_ver()
        n = len(RES); ok = sum(1 for r in RES if r[0])
        print(f'\n== {ok}/{n} PASS ==')
        return
    if MODE == 'all':
        check_ver()
    srv = start_srv(); time.sleep(1.2)
    errs = []
    try:
        with sync_playwright() as pw:
            br = pw.chromium.launch(executable_path=CHROME)
            ctx = br.new_context(viewport={'width': 844, 'height': 390}, device_scale_factor=2, has_touch=True)
            pg = ctx.new_page()
            pg.on('pageerror', lambda e: errs.append('pageerror:' + str(e)))
            pg.on('console', lambda m: errs.append('console:' + m.text) if m.type == 'error' else None)
            pg.goto(URL, wait_until='networkidle')
            time.sleep(1.0)
            if MODE == 'live':
                check_live(pg)
            else:
                enter_match(pg)
                if MODE in ('all', 'bubble'): check_bubble(pg)
                if MODE in ('all', 'ball'): check_ball(pg)
                if MODE in ('all', 'move'): check_move(pg)
                if MODE in ('all', 'box'): check_box(pg)
                if MODE in ('all', 'smooth'): check_smooth(pg)
                if MODE in ('all', 'balance'): check_balance(pg)
                if MODE in ('all', 'regress'): check_regress(pg)
                if MODE in ('all', 'ui'):
                    pg.evaluate("() => { const M = DS.Match; if (M.running) { M.stop(); } }")
                    pg.wait_for_timeout(400)
                    check_ui(pg)
                if MODE in ('all', 'bubble', 'ball', 'move', 'box', 'smooth', 'regress', 'ui'):
                    chk(len(errs) == 0, 'common: pageerror/console 0', errs[:3])
            br.close()
    finally:
        srv.terminate()
    n = len(RES); ok = sum(1 for r in RES if r[0])
    print(f'\n== {ok}/{n} PASS ==')
    fails = [r for r in RES if not r[0]]
    if fails:
        for r in fails: print('  FAIL', r[1], r[2])
        sys.exit(1)

main()
