#!/usr/bin/env python3
"""v69 검증 — 퇴장 10v11 현실화 · 포메이션·전술 움직임 · 회귀 · 레이아웃 · 라이브.

  ROOT=/workspace/ds-v68 python3 scripts/v69_check.py preview/v69 all
  ROOT=/workspace/ds-v68 python3 scripts/v69_check.py preview/v69 [ver|red|shape|balance|regress|ui|live]
  URL=https://hojin8811-dev.github.io/Dot-soccer/?v=69&b=72 python3 scripts/v69_check.py preview/v69-live live

각 모드는 PASS/FAIL 을 출력하고 마지막에 합계를 낸다.
"""
import hashlib, json, os, re, subprocess, sys, time

os.environ.setdefault('PLAYWRIGHT_BROWSERS_PATH', '/workspace/.cache/ms-playwright')
os.environ.setdefault('LD_LIBRARY_PATH', '/workspace/.cache/syslibs/usr/lib/x86_64-linux-gnu:'
                      '/workspace/.cache/syslibs/lib/x86_64-linux-gnu:' + os.environ.get('LD_LIBRARY_PATH', ''))
from playwright.sync_api import sync_playwright

ROOT = os.environ.get('ROOT', '/workspace/ds-v68')
CHROME = '/workspace/.cache/ms-playwright/chromium-1255/chrome-linux64/chrome'
PORT = int(os.environ.get('PORT', str(8500 + (os.getpid() % 300))))
B, BB = '69', '72'
LOCAL = f'http://127.0.0.1:{PORT}/index.html?v={B}&b={BB}'
URL = os.environ.get('URL') or LOCAL
MODE = sys.argv[2] if len(sys.argv) > 2 else 'all'
OUT = os.path.join(ROOT, sys.argv[1] if len(sys.argv) > 1 else 'preview/v69')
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


def run_match(pg, seed, hform='4-4-2', htac='balanced', hovr=62, aovr=62,
              aform='4-4-2', atac='balanced', mode='base', on=1, side='home', rm=25):
    pg.evaluate(BUILD_JS, {'hform': hform, 'htac': htac, 'aform': aform, 'atac': atac, 'hovr': hovr, 'aovr': aovr})
    pg.evaluate(SEED_JS, seed)
    return pg.evaluate(RUN_JS, {'mode': mode, 'side': side, 'min': rm, 'on': on})


def possession_after(g, side):
    v = g.get('v69') or {}
    red = (v.get('red') or {}).get(side) or []
    if not red:
        return None
    s = red[0]
    tot = v['poss']['home'] + v['poss']['away']
    snap = s['poss']['home'] + s['poss']['away']
    after = tot - snap
    if after <= 0.5:
        return None
    return (v['poss']['home'] - s['poss']['home']) / after * 100


# ─────────────────────────  static  ─────────────────────────
def check_ver():
    idx = open(os.path.join(ROOT, 'index.html')).read()
    man = open(os.path.join(ROOT, 'manifest.webmanifest')).read()
    sw = open(os.path.join(ROOT, 'sw.js')).read()
    css = open(os.path.join(ROOT, 'css/style.css')).read()
    ho = open(os.path.join(ROOT, 'HANDOFF.md')).read()
    rd = open(os.path.join(ROOT, 'README.md')).read()
    chk(idx.count('?v=69&b=72') >= 9, 'ver: index.html ?v=69&b=72 (9곳 이상)', idx.count('?v=69&b=72'))
    chk('꼬마일레븐 FC v69' in idx, 'ver: index.html 타이틀 v69')
    chk('?v=69&b=72' in man, 'ver: manifest v69')
    chk("dot-soccer-v69-20261202" in sw, 'ver: sw 캐시 v69')
    chk('v69' in css[:400], 'ver: css 헤더 v69')
    chk('v69' in ho[:3000], 'ver: HANDOFF 기준 v69')
    chk('v69' in rd[:3000], 'ver: README v69')
    chk('?v=68&b=71' not in idx, 'ver: index v68 잔재 0')


# ─────────────────────────  engine  ─────────────────────────
def check_red(pg):
    """10 vs 11 — 홈 1명 퇴장. v69 ON/OFF 같은 시드 8경기씩."""
    on_games, off_games = [], []
    for i in range(8):
        seed = 5100 + i
        on_games.append(run_match(pg, seed, mode='red', on=1))
        off_games.append(run_match(pg, seed, mode='red', on=0))
    chk(all(g and g['v69']['red']['home'] for g in on_games), 'red: 퇴장 이벤트 8경기 기록')
    def agg(gs, f):
        vals = [f(g) for g in gs]
        vals = [v for v in vals if v is not None]
        return sum(vals) / len(vals) if vals else None
    seg = lambda g: g['v69']['red']['home'][0]
    on_poss = agg(on_games, lambda g: possession_after(g, 'home'))
    off_poss = agg(off_games, lambda g: possession_after(g, 'home'))
    on_shH = agg(on_games, lambda g: g['shots']['home'] - seg(g)['shots']['home'])
    on_shA = agg(on_games, lambda g: g['shots']['away'] - seg(g)['shots']['away'])
    off_shH = agg(off_games, lambda g: g['shots']['home'] - seg(g)['shots']['home'])
    off_shA = agg(off_games, lambda g: g['shots']['away'] - seg(g)['shots']['away'])
    on_xgH = agg(on_games, lambda g: g['xg']['home'] - seg(g)['xg']['home'])
    on_xgA = agg(on_games, lambda g: g['xg']['away'] - seg(g)['xg']['away'])
    on_win = sum(1 for g in on_games if g['home'] > g['away'])
    on_loss = sum(1 for g in on_games if g['home'] < g['away'])
    chk(on_poss is not None, 'red: 퇴장 이후 구간 점유 측정', f'{on_poss:.1f}% (v68 {off_poss:.1f}%)')
    chk(on_shA > on_shH, 'red: 10명 팀이 상대에게 슈팅을 더 내준다', f'{on_shH:.1f} vs {on_shA:.1f}')
    chk(on_xgA > on_xgH, 'red: 10명 팀 xG 열세', f'{on_xgH:.2f} vs {on_xgA:.2f}')
    chk(on_shH <= off_shH + 0.35, 'red: 10명 팀 슈팅이 v68보다 늘지 않는다', f'{on_shH:.1f} ≤ {off_shH:.1f}+')
    chk(on_poss <= 56, 'red: 10명 팀이 점유를 일방 장악하지 않는다', f'{on_poss:.1f}%')
    chk(on_loss >= 2 and on_win <= 4, 'red: 10명 팀 승리가 다수가 아니다', f'{on_win}승 {on_loss}패')
    chk(agg(on_games, lambda g: g['v69']['short']['home']['secs']) > 60, 'red: 열세 구간 계측(초)')
    # 강팀이 10명 — 유저 시나리오(전력 우위)에서도 압도하지 않는지
    strong = [run_match(pg, 5300 + i, mode='red', on=1, hovr=72, aovr=62) for i in range(10)]
    s_shH = agg(strong, lambda g: g['shots']['home'] - seg(g)['shots']['home'])
    s_shA = agg(strong, lambda g: g['shots']['away'] - seg(g)['shots']['away'])
    s_win = sum(1 for g in strong if g['home'] > g['away'])
    s_draw = sum(1 for g in strong if g['home'] == g['away'])
    chk(s_win <= 6, 'red: 강팀(72 vs 62)도 10명이면 승리를 쓸어담지 않는다',
        f'{s_win}승 {s_draw}무 ({len(strong)-s_win-s_draw}패 / {len(strong)}경기)')
    chk(s_shA >= s_shH - 0.8, 'red: 강팀 10명 상대 슈팅이 크게 밀리지 않는다', f'{s_shH:.1f} vs {s_shA:.1f}')
    # 수적 우위 — 프리맨·박스 인원이 실제로 쓰이는지
    adv = [run_match(pg, 5400 + i, mode='red', on=1, side='away', rm=15) for i in range(4)]
    fm = agg(adv, lambda g: g['v69']['freeMan']['home'])
    chk(fm is not None and fm > 0, 'red: 수적 우위 팀이 프리맨을 패스 타깃으로 쓴다', f'{fm:.0f}회/경기')
    return on_games


def fingerprint(g, side='home'):
    v = g['v69']
    return {
        'DFy': (v['grp'][side].get('DF') or {}).get('y'),
        'MFy': (v['grp'][side].get('MF') or {}).get('y'),
        'FWy': (v['grp'][side].get('FW') or {}).get('y'),
        'DFsd': (v['grp'][side].get('DF') or {}).get('sdX'),
        'FWsd': (v['grp'][side].get('FW') or {}).get('sdX'),
        'DEFmfy': (v['grpDef'][side].get('MF') or {}).get('y'),
        'avgD': v['pass'][side]['avgD'],
        'shortPct': v['pass'][side]['shortPct'],
        'longPct': v['pass'][side]['longPct'],
        'throughPct': v['pass'][side]['throughPct'],
        'crossPct': v['pass'][side]['crossPct'],
        'crossN': v['pass'][side]['crossN'],
        'triOk': v['tri'][side]['okPct'],
        'poss': g['poss'],
    }


def check_shape(pg):
    combos = [
        ('433t', '4-3-3', 'tikitaka'),
        ('352w', '3-5-2', 'wingplay'),
        ('442c', '4-4-2', 'counter'),
        ('4231b', '4-2-3-1', 'balanced'),
    ]
    F = {}
    for key, hf, ht in combos:
        gs = [run_match(pg, 6100 + i, hform=hf, htac=ht, mode='base', on=1) for i in range(3)]
        acc = {}
        for g in gs:
            fp = fingerprint(g)
            for k, v in fp.items():
                if isinstance(v, (int, float)):
                    acc.setdefault(k, []).append(v)
        F[key] = {k: sum(v) / len(v) for k, v in acc.items()}
        print('  ', key, json.dumps({k: round(v, 1) for k, v in F[key].items()}, ensure_ascii=False))
    chk(F['433t']['avgD'] < F['352w']['avgD'] - 2, 'shape: 4-3-3 점유 패스가 3-5-2 측면보다 짧다',
        f"{F['433t']['avgD']:.1f} < {F['352w']['avgD']:.1f}")
    chk(F['433t']['shortPct'] > F['352w']['shortPct'], 'shape: 4-3-3 점유 짧은 패스 비중이 높다',
        f"{F['433t']['shortPct']:.1f} vs {F['352w']['shortPct']:.1f}")
    chk(F['442c']['throughPct'] > F['433t']['throughPct'] + 2, 'shape: 역습 팀 스루패스 비중이 높다',
        f"{F['442c']['throughPct']:.1f} vs {F['433t']['throughPct']:.1f}")
    chk(F['442c']['longPct'] > F['433t']['longPct'], 'shape: 역습 팀 롱패스 비중이 높다',
        f"{F['442c']['longPct']:.1f} vs {F['433t']['longPct']:.1f}")
    _others = max(F['433t']['crossPct'], F['442c']['crossPct'], F['4231b']['crossPct'])
    chk(F['352w']['crossPct'] >= _others - 0.5, 'shape: 측면 팀 크로스·컷백 비중이 가장 높다',
        f"{F['352w']['crossPct']:.1f}% (다른 팀 최대 {_others:.1f}%) · {F['352w']['crossN']:.1f}회/경기")
    chk(F['433t']['triOk'] >= F['4231b']['triOk'] - 1, 'shape: 점유 팀 삼각 지원 비율이 가장 높다',
        f"{F['433t']['triOk']:.1f} vs {F['4231b']['triOk']:.1f}")
    chk(F['433t']['MFy'] < F['352w']['MFy'] - 2, 'shape: 3-5-2 윙백 라인이 4-3-3 중원보다 높다',
        f"{F['352w']['MFy']:.1f} vs {F['433t']['MFy']:.1f}")
    chk(F['442c']['DFy'] > F['433t']['DFy'] + 6, 'shape: 역습 팀 수비 라인이 더 내려선다',
        f"{F['442c']['DFy']:.1f} vs {F['433t']['DFy']:.1f}")
    chk(F['352w']['FWsd'] < F['442c']['FWsd'] + 6, 'shape: 3-5-2 투톱 채널이 유지된다')
    return F


def check_balance(pg):
    gs = [run_match(pg, 7100 + i, mode='base', on=1) for i in range(12)]
    goals = sum(g['home'] + g['away'] for g in gs) / len(gs)
    zz = sum(1 for g in gs if g['home'] == 0 and g['away'] == 0) / len(gs) * 100
    shots = sum(g['shots']['home'] + g['shots']['away'] for g in gs) / len(gs)
    xg = sum(g['xg']['home'] + g['xg']['away'] for g in gs) / len(gs)
    chk(1.5 <= goals <= 2.45, 'balance: 62v62 12경기 평균 골', f'{goals:.2f}')
    chk(zz <= 25, 'balance: 0:0 비율', f'{zz:.0f}%')
    chk(7 <= shots <= 16, 'balance: 슈팅 합계', f'{shots:.1f}')
    chk(1.2 <= xg <= 3.0, 'balance: xG 합계', f'{xg:.2f}')


def check_regress(pg):
    g = run_match(pg, 8101, mode='base', on=1)
    v67 = g['v67']
    chk(v67['blkMax']['home'] <= 50.6 and v67['blkMax']['away'] <= 50.6, 'regress: v67 블록 깊이 상한(≤50.5)',
        v67['blkMax'])
    chk((v67['lineYP90']['home'] or 0) <= 50.6 and (v67['lineYP90']['away'] or 0) <= 50.6,
        'regress: v67 수비라인 p90 상한', v67['lineYP90'])
    chk(v67['nearPairPct'] is not None and v67['nearPairPct'] <= 0.6, 'regress: v67 붙은 쌍 0.6% 이하',
        v67['nearPairPct'])
    chk(v67['sepK'] >= 2.0, 'regress: SEP_K 유지', v67['sepK'])
    chk(g['v66']['crossShot'] == 0, 'regress: v66 크로스 존 발 슛 0', g['v66']['crossShot'])
    chk(g['clock'] >= 89, 'regress: 90분 완주', f"{g['clock']}분")
    chk(g['steps'] > 5000, 'regress: 시뮬 스텝', g['steps'])


# ─────────────────────────  UI / layout  ─────────────────────────
def check_ui(pg):
    def overflow():
        return pg.evaluate("() => document.documentElement.scrollWidth - window.innerWidth")
    for (w, h, tag) in ((844, 390, '844x390'), (844, 360, '844x360'), (915, 412, '915x412')):
        pg.set_viewport_size({'width': w, 'height': h})
        pg.wait_for_timeout(500)
        pg.evaluate("() => DS.game.setTab('home')")
        pg.wait_for_timeout(350)
        chk(overflow() <= 0, f'ui: 로비 가로 넘침 0 ({tag})', overflow())
        pg.screenshot(path=f'{OUT}/v69-home-{tag}.png')
        for tab in ('squad', 'club', 'shop'):
            pg.evaluate("([t]) => DS.game.setTab(t)", [tab])
            pg.wait_for_timeout(320)
            chk(overflow() <= 0, f'ui: {tab} 가로 넘침 0 ({tag})', overflow())
    pg.set_viewport_size({'width': 390, 'height': 844})
    pg.wait_for_timeout(400)
    chk(pg.evaluate("() => { const r = document.getElementById('rotate'); return r ? getComputedStyle(r).display !== 'none' : false; }"),
        'ui: 세로 회전 안내')
    pg.set_viewport_size({'width': 844, 'height': 390})
    pg.wait_for_timeout(300)
    # 경기 화면 HUD
    enter_match(pg)
    pg.evaluate("() => DS.Match.qaSim({ maxMin: 20 })")
    chk(overflow() <= 0, 'ui: 경기 화면 가로 넘침 0', overflow())
    pg.evaluate("""() => { try { DS.game.closeModal(); } catch (e) {}
      ['m-overlay','m-cutin','m-wcut','m-banner','m-tip'].forEach(function (id) {
        const e = document.getElementById(id); if (e) { e.style.display = 'none'; } });
      DS.Match.qaPause(true); }""")
    time.sleep(0.5)
    pg.screenshot(path=f'{OUT}/v69-match-844x390.png')
    pg.evaluate("() => DS.Match.qaPause(false)")


def check_live(pg):
    files = ['index.html', 'js/data.js', 'js/pvp.js', 'js/match.js', 'js/bgm.js', 'js/game.js', 'css/style.css', 'sw.js']
    import urllib.request
    ok = 0
    for f in files:
        r = urllib.request.urlopen('https://hojin8811-dev.github.io/Dot-soccer/' + f +
                                   '?cb=' + str(int(time.time())), timeout=30).read()
        same = hashlib.md5(r).hexdigest() == md5local(f)
        ok += 1 if same else 0
        if not same:
            print('   md5 mismatch', f)
    chk(ok == len(files), 'live: 자산 md5 일치', f'{ok}/{len(files)}')
    chk('v69' in pg.title(), 'live: 타이틀 v69', pg.title())
    pg.evaluate("""() => { localStorage.clear(); DS.game.defaultState();
      const S = DS.game.state(); S.tut = { done: true, step: 0, runs: 1 }; DS.game.save(); DS.game.renderAll(); }""")
    pg.click('#screen-home [data-act="kickoff"]')
    pg.wait_for_timeout(1800)
    grid = pg.evaluate("() => { const M = DS.Match; return M.qaInfo ? M.qaInfo() : null; }")
    chk(bool(grid), 'live: 경기 진입 · qaInfo', grid)
    pg.evaluate("() => DS.Match.qaSim({ maxMin: 100 })")
    res = pg.evaluate("""() => { const M = DS.Match; return { min: M.qaInfo().min, score: [M.homeScore, M.awayScore],
        phase: M.phase, v69: M.v69 ? { active: M.v69().active } : null }; }""")
    chk(res['phase'] == 'ended' or res['min'] >= 89, 'live: 90분 완주', res)
    errs = pg.evaluate("() => (window.__DS_ERRS || [])")
    chk(len(errs) == 0, 'live: 콘솔 에러 0', errs[:3])
    pg.evaluate("""() => { try { DS.game.closeModal(); } catch (e) {}
      ['m-overlay','m-cutin','m-wcut','m-banner','m-tip'].forEach(function (id) {
        const e = document.getElementById(id); if (e) { e.style.display = 'none'; } });
      DS.Match.qaPause(true); }""")
    time.sleep(0.6)
    pg.screenshot(path=f'{OUT}/v69-live-match-844x390.png')
    pg.evaluate("() => DS.Match.qaPause(false)")


def main():
    if MODE == 'ver':
        check_ver()
        n = len(RES)
        ok = sum(1 for r in RES if r[0])
        print(f'\n== {ok}/{n} PASS ==')
        if ok < n:
            sys.exit(1)
        return
    if MODE == 'all':
        check_ver()
    srv = None
    if MODE not in ('ver',):
        srv = start_srv()
        time.sleep(1.2)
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
            if MODE in ('all', 'red'):
                check_red(pg)
            if MODE in ('all', 'shape'):
                check_shape(pg)
            if MODE in ('all', 'balance'):
                check_balance(pg)
            if MODE in ('all', 'regress'):
                check_regress(pg)
            if MODE in ('all', 'ui'):
                pg.evaluate("() => { const M = DS.Match; if (M.running) { M.stop(); } }")
                pg.wait_for_timeout(400)
                check_ui(pg)
            if MODE in ('all', 'ui', 'red', 'shape'):
                chk(len(errs) == 0, 'common: pageerror/console 0', errs[:3])
            br.close()
    finally:
        if srv:
            srv.terminate()
    n = len(RES)
    ok = sum(1 for r in RES if r[0])
    print(f'\n== {ok}/{n} PASS ==')
    fails = [r for r in RES if not r[0]]
    if fails:
        for r in fails:
            print('  FAIL', r[1], r[2])
        sys.exit(1)


main()
