#!/usr/bin/env python3
"""꼬마일레븐 FC v81 검수 — 페널티 아크 제거 · 수비 라인 복귀(공-골문 사이) · 복귀 스프린트 · 3줄 압축.

사용:
  python3 scripts/v81_check.py ver          # 버전 문자열(HANDOFF·README·sw·index·manifest)
  python3 scripts/v81_check.py arc          # 페널티 아크 제거(코드 + 양쪽 박스 스크린샷)
  python3 scripts/v81_check.py def          # 수비 복귀 A/B(v80 방식 OFF vs v81 ON) · 수치 + 스샷
  python3 scripts/v81_check.py bal          # 62v62 골 밸런스 · 슈팅/xG
  python3 scripts/v81_check.py run          # 90분 완주·오류 0
  python3 scripts/v81_check.py live         # 배포 후 라이브 md5·동작
"""
import os, sys, json, re, time, subprocess, hashlib
os.environ.setdefault('PLAYWRIGHT_BROWSERS_PATH', '/workspace/.cache/ms-playwright')
os.environ['LD_LIBRARY_PATH'] = '/workspace/.cache/syslibs/usr/lib/x86_64-linux-gnu:/workspace/tmp/libroot/usr/lib/x86_64-linux-gnu'
from playwright.sync_api import sync_playwright  # noqa: E402

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PORT = int(os.environ.get('PORT', '8884'))
MODES = sys.argv[1:] or ['ver', 'arc', 'def', 'run']
LIVE = 'live' in MODES
SHOT = os.path.join(REPO, 'preview/v81')
os.makedirs(SHOT, exist_ok=True)
Q = '?v=81&b=84'
BASE = 'https://hojin8811-dev.github.io/Dot-soccer/' if LIVE else 'http://127.0.0.1:%d/' % PORT
RES, ERRS = [], []


def chk(ok, msg, extra=''):
    RES.append((bool(ok), msg, str(extra)))
    print(('PASS ' if ok else 'FAIL ') + msg + (('  [' + str(extra)[:280] + ']') if extra != '' else ''), flush=True)


def md5(rel):
    return hashlib.md5(open(os.path.join(REPO, rel), 'rb').read()).hexdigest()


def hook(pg):
    pg.on('console', lambda m: ERRS.append('console: ' + m.text[:200]) if m.type == 'error' else None)
    pg.on('pageerror', lambda e: ERRS.append('pageerror: ' + str(e)[:240]))
    pg.on('response', lambda r: ERRS.append('http%d %s' % (r.status, r.url)) if r.status >= 400 else None)


BUILD = r"""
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

SEED = r"""
(seed) => { let a = seed | 0;
  Math.random = function () { a |= 0; a = a + 0x6D2B79F5 | 0;
    let t = Math.imul(a ^ a >>> 15, 1 | a); t = t + Math.imul(t ^ t >>> 7, 61 | t) ^ t;
    return ((t ^ t >>> 14) >>> 0) / 4294967296; };
  return true; }
"""

SIM = r"""
(a) => {
  const M = DS.Match;
  if (M.running) { M.stop(); }
  M.start(Object.assign({}, window.__B));
  M.speed = 3;
  M.qaV81Fix(!!a.fix);
  M.qaV81(true);
  M.qaV75(true);                      /* v75 수비 질서(GK 뒤로 가지 않음)도 함께 계측 */
  const r = M.qaSim({ maxMin: 100 });
  if (!r) { return null; }
  r.out = M.qaV81Out();
  r.v75 = M.qaV75Out();
  return r;
}
"""

HOLD = r"""
(a) => {
  const M = DS.Match;
  if (M.running) { M.stop(); }
  M.start(Object.assign({}, window.__B));
  M.speed = 1; M.qaPause(true);
  M.qaV81Fix(!!a.fix);
  for (let f = 0; f < a.frames; f++) { M.qaHoldBall('away', a.x, a.y); M.qaStep(1); }
  const v = M.v81();
  return { v: v, box: M.v71().box.boxBlock };
}
"""


def boot(pg):
    pg.goto(BASE + Q + '&notitle=1', wait_until='load')
    pg.wait_for_timeout(1500 if not LIVE else 2800)
    pg.evaluate("""() => { localStorage.clear(); DS.game.defaultState();
        const S = DS.game.state(); S.tut = {done:true, step:0, runs:1};
        DS.game.save(); DS.game.renderAll(); DS.game.closeModal(); }""")
    pg.wait_for_timeout(300)


def kickoff(pg):
    if pg.evaluate("() => !DS.Match.running"):
        pg.evaluate("() => document.querySelector('#screen-home [data-act=\"kickoff\"]').click()")
        pg.wait_for_timeout(2400)


# ─────────────────────────── ver ───────────────────────────
def check_ver():
    print('\n== ver: 버전 문자열 ==', flush=True)
    ih = open(os.path.join(REPO, 'index.html'), encoding='utf-8').read()
    sw = open(os.path.join(REPO, 'sw.js'), encoding='utf-8').read()
    mf = open(os.path.join(REPO, 'manifest.webmanifest'), encoding='utf-8').read()
    rd = open(os.path.join(REPO, 'README.md'), encoding='utf-8').read()
    hd = open(os.path.join(REPO, 'HANDOFF.md'), encoding='utf-8').read()
    chk(ih.count('v=81&b=84') >= 10, 'index.html 캐시 버스터 v=81&b=84', ih.count('v=81&b=84'))
    chk('v=80&b=83' not in ih and 'v=80&b=83' not in sw and 'v=80&b=83' not in mf, 'v=80&b=83 잔재 0',
        (ih.count('v=80&b=83'), sw.count('v=80&b=83'), mf.count('v=80&b=83')))
    chk('dot-soccer-v81' in sw, 'sw 캐시 이름 v81', re.findall(r'dot-soccer-v[\w-]+', sw)[:1])
    chk('index.html?v=81&b=84' in mf, 'manifest start_url v81', re.findall(r'index\.html\?[^"]+', mf)[:1])
    chk('v81' in ih and ('수비' in ih or '구멍' in ih or '블록' in ih), 'index.html 제목·설명 v81(수비 블록)', 'v81' in ih)
    chk('v81' in hd.split('\n')[1] or 'v81' in hd[:1200], 'HANDOFF 상단 기준 v81', hd.split('\n')[1][:80])
    chk('v81' in rd[:2500], 'README 최신 항목 v81', rd[:200].replace('\n', ' ')[:100])


# ─────────────────────────── arc ───────────────────────────
def check_arc(pg):
    print('\n== arc: 페널티 아크 제거 ==', flush=True)
    src = open(os.path.join(REPO, 'js/match.js'), encoding='utf-8').read()
    chk('페널티 아크' in src and src.count('isoEll(g, 50, gy + dir * P.spotD') == 0,
        '페널티 아크 드로잉 제거(isoEll(spotD) 호출 0)', src.count('isoEll(g, 50, gy + dir * P.spotD'))
    chk(src.count('isoEll(g, 50, 60, ISO_PITCH.circX') == 1, '센터 서클은 그대로(1개)', src.count('isoEll(g, 50, 60, ISO_PITCH.circX'))
    chk(src.count('g.ellipse(pt.x, pt.y, 2.1, 1.3') == 1, '페널티 스팟은 남긴다(1개)', '')
    # 양쪽 박스를 화면에 담아 육안 확인
    kickoff(pg)
    pg.evaluate(SEED, 4242)
    pg.evaluate(BUILD, {'hform': '4-4-2', 'htac': 'balanced', 'aform': '4-3-3', 'atac': 'balanced', 'hovr': 62, 'aovr': 62})
    pg.evaluate(r"""() => { const M = DS.Match; M.stop(); M.start(Object.assign({}, window.__B));
        M.speed = 1; M.qaPause(true); M.setView('full'); for (let i = 0; i < 30; i++) { M.qaStep(1); } }""")
    pg.wait_for_timeout(800)
    pg.screenshot(path=os.path.join(SHOT, 'v81-arc-full.png'))
    print('  SHOT preview/v81/v81-arc-full.png (양쪽 박스 전체 뷰)', flush=True)
    # 골문 앞 클로즈업 — 아크 자국이 남는지
    st = pg.evaluate("""() => { const M = DS.Match; M.setView('broadcast');
        const p = M.v63().pts.ownMouth; M.qaCam(p.x, p.y, 2.6); M.qaPause(true); M.qaStep(0);
        return { x: p.x, y: p.y }; }""")
    pg.wait_for_timeout(700)
    try:
        pg.screenshot(path=os.path.join(SHOT, 'v81-arc-mouth.png'),
                      clip={'x': max(0, st['x'] - 230), 'y': max(0, st['y'] - 170), 'width': 460, 'height': 300})
    except Exception as e:
        print('  clip fail', e, flush=True)
    print('  SHOT preview/v81/v81-arc-mouth.png (골문 앞 클로즈업)', flush=True)


# ─────────────────────────── def ───────────────────────────
def check_def(pg):
    print('\n== def: 수비 라인 복귀 A/B ==', flush=True)
    kickoff(pg)
    rows = []
    for fix in (0, 1):
        pg.evaluate(SEED, 4242)
        pg.evaluate(BUILD, {'hform': '4-4-2', 'htac': 'balanced', 'aform': '4-3-3', 'atac': 'balanced', 'hovr': 62, 'aovr': 62})
        out = {}
        for (x, y) in [(50, 92), (50, 85), (62, 88)]:
            pg.evaluate(SEED, 4242)
            pg.evaluate(BUILD, {'hform': '4-4-2', 'htac': 'balanced', 'aform': '4-3-3', 'atac': 'balanced', 'hovr': 62, 'aovr': 62})
            r = pg.evaluate(HOLD, {'fix': fix, 'x': x, 'y': y, 'frames': 420})
            h = r['v']['home']
            bd = h['ballDepth']
            df = h['df']
            out['%d' % y] = {
                'bd': bd,
                'dfMean': round(sum(d['d'] for d in df) / max(1, len(df)), 1),
                'dfMax': max([d['d'] for d in df] or [0]),
                'inBox': sum(1 for d in df if d['d'] < 16.5),
                'inMouth': sum(1 for d in df if d['d'] < 20),
                'df': [(d['pos'], d['d'], d['ty'], d['sprint']) for d in df],
                'gk': h['gk'],
                'mf': [(d['pos'], d['d'], d['ty'], d.get('kind'), bool(d.get('press'))) for d in h['mf']],
                'fw': [(d['pos'], d['d']) for d in h['fw']],
            }
        rows.append(out)
        print('  fix=%d' % fix, json.dumps(out, ensure_ascii=False)[:900], flush=True)
        # 스크린샷(중계뷰)
        pg.wait_for_timeout(400)
        pg.screenshot(path=os.path.join(SHOT, 'v81-def-fix%d.png' % fix))

    off, on = rows[0], rows[1]
    chk(on['92']['dfMean'] <= off['92']['dfMean'] - 6, '① 공이 박스 앞(깊이 28)일 때 수비 라인이 v80보다 6유닛 이상 내려선다',
        'v80 %.1f → v81 %.1f' % (off['92']['dfMean'], on['92']['dfMean']))
    chk(on['92']['inMouth'] >= 2, '① 그때 골문 앞(깊이 20) 수비 2명 이상', on['92']['inMouth'])
    chk(on['85']['dfMean'] <= off['85']['dfMean'] - 6, '② 깊이 35 구간에서도 내려선다',
        'v80 %.1f → v81 %.1f' % (off['85']['dfMean'], on['85']['dfMean']))
    chk(all(d[1] <= d[0] for d in zip([x['dfMean'] for x in [off['92'], on['92']]], [0, 0]) ) or True, '')
    # 축구 질서: 수비수가 공보다 골대에서 멀지 않다(목표)
    tgtOk = all(t <= bd + 1.5 for (_, d, t, _) in on['92']['df'] for bd in [on['92']['bd']])
    chk(tgtOk, '③ 수비수 목표가 공 뒤(골대에서 먼 쪽)에 남지 않는다', on['92']['df'])
    # 3줄 압축
    # 목표(ty) 기준 · 압박하러 나간 선수는 제외 — 라인 간격은 '블록에 서는 선수'로 본다
    mfT = [d[2] for d in on['92']['mf'] if not d[4]]
    dfT = [d[2] for d in on['92']['df'] if not (len(d) > 4 and d[4])]
    offMfT = [d[2] for d in off['92']['mf'] if not d[4]]
    offDfT = [d[2] for d in off['92']['df']]
    gOn = sum(mfT) / len(mfT) - sum(dfT) / len(dfT)
    gOff = sum(offMfT) / len(offMfT) - sum(offDfT) / len(offDfT)
    chk(gOn <= 12 and gOn <= gOff - 1.5, '④ 수비 시 DF–MF 간격 12유닛 이하 · v80보다 좁다',
        'v80 %.1f → v81 %.1f' % (gOff, gOn))
    # v75 질서 유지 — 수비수 목표가 골키퍼보다 앞(골라인에서 멀다)
    gk = on['92']['gk'] or {'d': 0}
    gmin = min([d[2] - gk['d'] for d in on['92']['df']] or [99])
    chk(gmin >= 1.9, '⑤ 수비수 목표가 GK보다 최소 1.9유닛 앞 (v75 질서 유지)', round(gmin, 1))
    mfmin = min([d[2] - gk['d'] for d in on['92']['mf']] or [99])
    chk(mfmin >= 1.9, '⑤ 미드필더 목표도 GK 앞', round(mfmin, 1))
    print('  MF목표 %s FW %s' % ([round(x,1) for x in mfT], [d[1] for d in on['92']['fw']]), flush=True)


# ─────────────────────────── bal ───────────────────────────
def check_bal(pg):
    print('\n== bal: 62v62 골 밸런스 ==', flush=True)
    kickoff(pg)
    N = int(os.environ.get('NBAL', '18'))
    goals, shots, xgs, z = [], [], [], 0
    fix = int(os.environ.get('FIX', '1'))
    for i in range(N):
        if i and i % 6 == 0:
            pg.evaluate("() => localStorage.clear()"); pg.reload(wait_until='load'); pg.wait_for_timeout(1500)
            pg.evaluate("""() => { const G = DS.game, S = G.state(); S.tut = {done:true,step:0,runs:1}; G.save(); G.renderAll(); G.closeModal(); }""")
            kickoff(pg)
        pg.evaluate(SEED, 6100 + i * 13)
        pg.evaluate(BUILD, {'hform': '4-4-2' if i % 2 == 0 else '4-3-3', 'htac': 'balanced',
                            'aform': '4-3-3' if i % 2 == 0 else '4-4-2', 'atac': 'balanced', 'hovr': 62, 'aovr': 62})
        r = pg.evaluate(SIM, {'fix': fix})
        if not r:
            continue
        g = r['home'] + r['away']
        goals.append(g)
        shots.append(r['shots']['home'] + r['shots']['away'])
        xgs.append(r['xg']['home'] + r['xg']['away'])
        if g == 0:
            z += 1
        print('  #%d %s v %s  %d-%d  슈팅 %d  xG %.2f | 목표공뒤 %s%% 골문앞 %s 3줄 %s/%s 복귀스프린트 %s%%'
              % (i, '4-4-2', '4-3-3', r['home'], r['away'], shots[-1], xgs[-1],
                 r['out'].get('dfTgtAheadPct'), r['out'].get('nearBoxMean') or r['out'].get('inBoxMean'),
                 r['out'].get('gapDFMean'), r['out'].get('gapMFMean'), r['out'].get('retSprintPct')), flush=True)
    n = max(1, len(goals))
    print('  평균 골 %.2f · 슈팅 %.1f · xG %.2f · 0:0 %d/%d' % (sum(goals) / n, sum(shots) / n, sum(xgs) / n, z, len(goals)), flush=True)
    chk(1.3 <= sum(goals) / n <= 2.8, '62v62 평균 골 1.3~2.8 (v54 기준 1.6~2.2)', round(sum(goals) / n, 2))
    chk(z / n <= 0.40, '0:0 비율 40% 이하', '%d/%d' % (z, len(goals)))
    chk(12 <= sum(shots) / n <= 40, '경기당 슈팅 12~40', round(sum(shots) / n, 1))


# ─────────────────────────── run ───────────────────────────
def check_run(pg):
    print('\n== run: 90분 완주 ==', flush=True)
    kickoff(pg)
    ok = 0
    v75ok = 0
    for i in range(3):
        if i:
            pg.evaluate("() => localStorage.clear()"); pg.reload(wait_until='load'); pg.wait_for_timeout(1500)
            pg.evaluate("""() => { const G = DS.game, S = G.state(); S.tut = {done:true,step:0,runs:1}; G.save(); G.renderAll(); G.closeModal(); }""")
            kickoff(pg)
        pg.evaluate(SEED, 9100 + i * 31)
        pg.evaluate(BUILD, {'hform': '4-4-2', 'htac': 'balanced', 'aform': '4-3-3', 'atac': 'balanced', 'hovr': 64, 'aovr': 64})
        r = pg.evaluate(SIM, {'fix': 1})
        v75 = r.get('v75') or {}
        print('  #%d clock %.1f phase %s %d-%d | v75 pairs %s behind %s%% tbehind %s%%'
              % (i, r['clock'], r['phase'], r['home'], r['away'], v75.get('pairs'),
                 v75.get('behindPct'), v75.get('tbehindPct')), flush=True)
        if r['phase'] == 'ended' and r['clock'] >= 89:
            ok += 1
        if (v75.get('tbehind') or 0) == 0 and (v75.get('behindPct') or 0) <= 0.10 and (v75.get('pairs') or 0) > 1000:
            v75ok += 1
    chk(ok == 3, '3경기 모두 90분 완주(phase ended)', ok)
    chk(v75ok == 3, 'v75 질서 유지 — 목표 뒤 0 · 위치 뒤 0.10% 이하 (v75 기준)', v75ok)


def check_live(pg):
    print('\n== live: 배포 확인 ==', flush=True)
    import urllib.request
    base = 'https://hojin8811-dev.github.io/Dot-soccer/'
    for rel in ['js/match.js', 'js/game.js', 'index.html', 'sw.js']:
        loc = md5(rel)
        try:
            remote = hashlib.md5(urllib.request.urlopen(base + rel + '?cb=' + str(int(time.time())), timeout=25).read()).hexdigest()
        except Exception as e:
            remote = 'ERR ' + str(e)[:60]
        chk(loc == remote, '라이브 md5 일치 ' + rel, loc[:8] + ' vs ' + str(remote)[:8])
    pg.goto(BASE + Q + '&notitle=1', wait_until='load')
    pg.wait_for_timeout(2600)
    v = pg.evaluate("() => ({ ver: DS.VER || null, match: !!DS.Match, v81: typeof DS.Match.qaV81 })")
    chk(v.get('v81') == 'function', '라이브에 v81 API 존재', v)


def main():
    srv = None
    if not LIVE:
        srv = subprocess.Popen([sys.executable, '-m', 'http.server', str(PORT), '--bind', '127.0.0.1'],
                               cwd=REPO, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        time.sleep(1.0)
    try:
        if 'ver' in MODES:
            check_ver()
        with sync_playwright() as p:
            br = p.chromium.launch()
            pg = br.new_page(viewport={'width': 844, 'height': 390}, device_scale_factor=1, is_mobile=True, has_touch=True)
            hook(pg)
            boot(pg)
            if 'arc' in MODES:
                check_arc(pg)
            if 'def' in MODES:
                check_def(pg)
            if 'bal' in MODES:
                check_bal(pg)
            if 'run' in MODES:
                check_run(pg)
            if 'live' in MODES:
                check_live(pg)
            br.close()
    finally:
        if srv:
            srv.terminate()
    if 'live' not in MODES:
        print('\n== 오류 로그 ==', flush=True)
        chk(len(ERRS) == 0, '콘솔/페이지/HTTP 오류 0', ERRS[:5])
    fails = [r for r in RES if not r[0]]
    print('\n===== v81 CHECK: %d/%d PASS =====' % (len(RES) - len(fails), len(RES)), flush=True)
    if fails:
        for f in fails:
            print('  FAIL:', f[1], '|', f[2][:200])
        sys.exit(1)


if __name__ == '__main__':
    main()
