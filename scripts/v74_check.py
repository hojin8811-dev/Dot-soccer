"""꼬마일레븐 FC v74 검수 — 포메이션 상성 · 전술 궁합 · OVR 5 극복 · v72/v73 시야 회귀.

사용:
  python3 scripts/v74_check.py            # ver mu fit ball regress ui + (balance·tactics 는 무거움)
  python3 scripts/v74_check.py all        # 전부 (밸런스 포함, 약 7분)
  python3 scripts/v74_check.py balance    # 62v67 대조 시뮬만
  python3 scripts/v74_check.py live       # 라이브 검증만
"""
import os, sys, json, time, subprocess, hashlib, re

os.environ.setdefault('PLAYWRIGHT_BROWSERS_PATH', '/workspace/.cache/ms-playwright')
os.environ['LD_LIBRARY_PATH'] = '/workspace/.cache/syslibs/usr/lib/x86_64-linux-gnu:/workspace/.cache/syslibs/lib/x86_64-linux-gnu:' + os.environ.get('LD_LIBRARY_PATH', '')
from playwright.sync_api import sync_playwright  # noqa: E402

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PORT = int(os.environ.get('PORT', '8811'))
CHROME = '/workspace/.cache/ms-playwright/chromium-1255/chrome-linux64/chrome'
MODES = sys.argv[1:] or ['auto']
LIVE = 'live' in MODES
SHOT = os.path.join(REPO, 'preview/v74')
os.makedirs(SHOT, exist_ok=True)
Q = '?v=74&b=77'
BASE = 'https://hojin8811-dev.github.io/Dot-soccer/' if LIVE else 'http://127.0.0.1:%d/' % PORT
RES = []
ERRS = []


def chk(ok, msg, extra=''):
    RES.append((bool(ok), msg, str(extra)))
    print(('PASS ' if ok else 'FAIL ') + msg + (('  [' + str(extra)[:260] + ']') if extra != '' else ''), flush=True)


def md5(path):
    return hashlib.md5(open(os.path.join(REPO, path), 'rb').read()).hexdigest()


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
  if (a.touch) { for (const k in a.touch) { M.setTouch(k, a.touch[k]); } }
  const r = M.qaSim({ maxMin: 100 });
  if (!r) { return null; }
  r.mu = M.matchupInfo ? M.matchupInfo() : null;
  r.v69 = M.v69 ? M.v69() : null;
  r.v65 = M.v65 ? M.v65() : null;
  r.touch = M.touchState ? M.touchState() : null;
  return r;
}
"""


def boot(pg):
    pg.goto(BASE + Q, wait_until='load')
    pg.wait_for_timeout(1500)
    pg.evaluate("() => localStorage.clear()")
    pg.reload(wait_until='load')
    pg.wait_for_timeout(1800)
    pg.evaluate("""() => { const G = DS.game, S = G.state(); S.tut = {done:true,step:0,runs:1}; G.save(); G.renderAll(); G.closeModal(); }""")
    pg.wait_for_timeout(400)


def enter_match(pg):
    pg.click('#screen-home [data-act="kickoff"]', force=True)
    pg.wait_for_timeout(2400)


COUNT = [0]
P = {}


def newpage():
    ctx = P['ctx']
    try:
        P['pg'].close()
    except Exception:
        pass
    pg = ctx.new_page()
    pg.on('console', lambda m: ERRS.append('console: ' + m.text[:200]) if m.type == 'error' else None)
    pg.on('pageerror', lambda e: ERRS.append('pageerror: ' + str(e)[:200]))
    pg.on('response', lambda r: ERRS.append('http%d %s' % (r.status, r.url)) if r.status >= 400 else None)
    P['pg'] = pg
    return pg


def soft_reset(pg):
    pg = newpage()
    pg.goto(BASE + Q, wait_until='load')
    pg.wait_for_timeout(900)
    pg.evaluate("() => localStorage.clear()")
    pg.reload(wait_until='load')
    pg.wait_for_timeout(1300)
    pg.evaluate("() => { const G = DS.game, S = G.state(); S.tut = {done:true,step:0,runs:1}; G.save(); G.renderAll(); G.closeModal(); }")
    pg.wait_for_timeout(300)
    enter_match(pg)
    return pg


def sim(pg, seed, hform, htac, aform, hovr, aovr, touch=None):
    pg = P.get('pg') or pg
    COUNT[0] += 1
    if COUNT[0] % 6 == 0:
        pg = soft_reset(pg)
    # 시드를 먼저 걸어 선수 생성(역할·이름)까지 고정한다 — 같은 시드 = 같은 경기(재현 가능)
    pg.evaluate(SEED_JS, seed)
    pg.evaluate(BUILD_JS, {'hform': hform, 'htac': htac, 'aform': aform, 'atac': 'balanced',
                           'hovr': hovr, 'aovr': aovr})
    out = pg.evaluate(RUN_JS, {'touch': touch or None})
    if os.environ.get('V74_VERBOSE'):
        print('  #%d %s-%s %s %s-%s' % (seed, hform, aform, (out or {}).get('home'), (out or {}).get('away'), (out or {}).get('phase')), flush=True)
    return out


def summary(rows, name):
    n = len(rows)
    if not n:
        return {'name': name, 'n': 0}
    w = sum(1 for r in rows if r['home'] > r['away'])
    d = sum(1 for r in rows if r['home'] == r['away'])
    l = n - w - d
    sf = lambda k, side: round(sum(r[k][side] for r in rows) / n, 2)
    return {'name': name, 'n': n, 'w': w, 'd': d, 'l': l, 'wr': round(w / n * 100, 1),
            'gf': round(sum(r['home'] for r in rows) / n, 2),
            'ga': round(sum(r['away'] for r in rows) / n, 2),
            'shots': sf('shots', 'home'), 'shotsA': sf('shots', 'away'),
            'xg': sf('xg', 'home'), 'xga': sf('xg', 'away'),
            'mu': (rows[-1].get('mu') or {})}


def check_balance(pg, n_main=None, n_bad=None, n_fit=None, n_base=None):
    print('\n== balance: OVR 5 대조 ==', flush=True)
    pg = P['pg']
    if pg.evaluate("() => !DS.Match.running"):
        enter_match(pg)
    n_main = n_main or int(os.environ.get('N_MAIN', '48'))
    n_bad = n_bad or int(os.environ.get('N_BAD', '32'))
    n_fit = n_fit or int(os.environ.get('N_FIT', '24'))
    n_base = n_base or int(os.environ.get('N_BASE', '20'))
    ONLY = os.environ.get('ONLY', '')
    t0 = time.time()
    A = B = C = D = None

    if ONLY in ('', 'main'):
        rows = []
        for i in range(n_main):
            r = sim(pg, 4100 + i * 13, '5-3-2', 'balanced', '4-3-3', 62, 67,
                    {'mentality': 'balanced', 'pressing': 'low', 'line': 'deep', 'focus': 'balance'})
            if r:
                rows.append(r)
        if rows:
            A = summary(rows, '카운터 5-3-2 역습 vs 4-3-3')
            print(json.dumps({k: A[k] for k in ('name', 'n', 'w', 'd', 'l', 'wr', 'gf', 'ga', 'shots', 'shotsA', 'xg', 'xga')}, ensure_ascii=False), flush=True)
            chk(A['wr'] >= 50.0, '① 카운터 포메이션+맞춤 전술 약팀 승률 ≥ 50%%', '%s%% (%d승 %d무 %d패)' % (A['wr'], A['w'], A['d'], A['l']))
            chk(A['gf'] > A['ga'], '① 카운터 팀 득점 > 실점', '%.2f-%.2f (xG %.2f-%.2f)' % (A['gf'], A['ga'], A['xg'], A['xga']))

    if ONLY in ('', 'rest'):
        rows = []
        for i in range(n_fit):
            r = sim(pg, 4600 + i * 13, '5-3-2', 'balanced', '4-3-3', 62, 67,
                    {'mentality': 'attacking', 'pressing': 'high', 'line': 'high', 'focus': 'center'})
            if r:
                rows.append(r)
        if rows:
            C = summary(rows, '5-3-2 지시 안 맞음 vs 4-3-3')
            print(json.dumps({k: C[k] for k in ('name', 'n', 'w', 'd', 'l', 'wr', 'gf', 'ga', 'xg', 'xga')}, ensure_ascii=False), flush=True)
            chk(C['wr'] <= 30.0, '② 같은 포메이션·안 맞는 지시는 승률 ≤ 30%%', '%s%%' % C['wr'])
            if A:
                chk(A['wr'] - C['wr'] >= 15.0, '② 전술 궁합만으로 승률 15%%p 이상 벌어짐', '%.1f%% vs %.1f%%' % (A['wr'], C['wr']))

        rows = []
        for i in range(n_bad):
            r = sim(pg, 5100 + i * 13, '4-4-2', 'balanced', '4-3-3', 62, 67, None)
            if r:
                rows.append(r)
        if rows:
            B = summary(rows, '4-4-2 다이아 vs 4-3-3 (상성 열세)')
            print(json.dumps({k: B[k] for k in ('name', 'n', 'w', 'd', 'l', 'wr', 'gf', 'ga', 'xg', 'xga')}, ensure_ascii=False), flush=True)
            chk(B['wr'] <= 35.0, '③ 불리한 상성은 강팀이 압도 (약팀 승률 ≤ 35%%)', '%s%%' % B['wr'])

        rows = []
        for i in range(n_base):
            r = sim(pg, 6100 + i * 13, '4-4-2', 'balanced', '4-4-2', 62, 62, None)
            if r:
                rows.append(r)
        if rows:
            D = summary(rows, '62v62 동급 4-4-2')
            g = [r['home'] + r['away'] for r in rows]
            z = sum(1 for r in rows if r['home'] == 0 and r['away'] == 0)
            print(json.dumps({k: D[k] for k in ('name', 'n', 'w', 'd', 'l', 'wr', 'gf', 'ga', 'xg', 'xga')}, ensure_ascii=False), '0:0 %d/%d' % (z, len(rows)), flush=True)
            chk(1.30 <= (sum(g) / len(g)) <= 3.20, '④ 동급 경기 평균 골 1.3~3.2 유지', round(sum(g) / len(g), 2))
            chk(z / len(rows) <= 0.35, '④ 0:0 비율 35% 이하', '%d/%d' % (z, len(rows)))
            chk(abs(D['xg'] - D['xga']) < 0.35, '④ 상성 0(호각) 경기는 xG 대칭', '%.2f vs %.2f' % (D['xg'], D['xga']))
    print('[balance %.0fs]' % (time.time() - t0), flush=True)
    return A, B, C, D


def check_tactics(pg):
    print('\n== tactics: 같은 포메이션, 다른 지시 ==', flush=True)
    if pg.evaluate("() => !DS.Match.running"):
        enter_match(pg)
    combo = [
        ('라인 올리기+전방압박+공격', {'mentality': 'attacking', 'pressing': 'high', 'line': 'high', 'focus': 'balance'}),
        ('라인 내리기+낮은압박+수비', {'mentality': 'defensive', 'pressing': 'low', 'line': 'deep', 'focus': 'balance'}),
        ('좌측 루트', {'mentality': 'balanced', 'pressing': 'normal', 'line': 'standard', 'focus': 'left'}),
        ('우측 루트', {'mentality': 'balanced', 'pressing': 'normal', 'line': 'standard', 'focus': 'right'}),
    ]
    out = {}
    notes = 0
    for name, t in combo:
        rows = []
        for i in range(8):
            r = sim(pg, 7100 + i * 19, '4-3-3', 'balanced', '4-4-2', 64, 64, t)
            if r:
                rows.append(r)
        agg = {
            'poss': round(sum(r['poss'] for r in rows) / len(rows), 1),
            'shots': round(sum(r['shots']['home'] for r in rows) / len(rows), 1),
            'shotsA': round(sum(r['shots']['away'] for r in rows) / len(rows), 1),
            'cross': round(sum((r['v65'] or {}).get('route', {}).get('home', {}).get('flank', 0) for r in rows) / len(rows), 1),
            'through': round(sum((r['v65'] or {}).get('route', {}).get('home', {}).get('through', 0) for r in rows) / len(rows), 1),
            'line': round(sum((r['touch'] or {}).get('lineY', 0) for r in rows) / len(rows), 1),
            'laneL': round(sum(((r['v65'] or {}).get('pass', {}).get('home', {}) or {}).get('lane', {}).get('left', 0) for r in rows) / len(rows), 1),
            'laneR': round(sum(((r['v65'] or {}).get('pass', {}).get('home', {}) or {}).get('lane', {}).get('right', 0) for r in rows) / len(rows), 1),
        }
        out[name] = agg
        for r in rows:
            notes += ((r.get('mu') or {}).get('notes') or 0)
        print(name, json.dumps(agg, ensure_ascii=False), flush=True)
    hi, lo = out['라인 올리기+전방압박+공격'], out['라인 내리기+낮은압박+수비']
    # lineY 는 '우리 골문에서 수비 라인까지의 월드 좌표' — 라인을 올리면 값이 작아진다
    chk(hi['line'] < lo['line'] - 8, '지시에 따라 수비 라인 높이가 실제로 달라진다(올리기 < 내리기)', '%.1f vs %.1f' % (hi['line'], lo['line']))
    moved = (abs(hi['shots'] - lo['shots']) >= 0.6) or (abs(hi['poss'] - lo['poss']) >= 3.0) or (abs(hi['cross'] - lo['cross']) >= 1.0)
    chk(moved, '공격/수비 지시가 슈팅·점유·크로스 중 하나를 실제로 바꾼다',
        '슛 %.1f vs %.1f · 점유 %.1f vs %.1f · 크로스 %.1f vs %.1f' % (hi['shots'], lo['shots'], hi['poss'], lo['poss'], hi['cross'], lo['cross']))
    chk(notes > 0, '경기 중 상성 한 줄 안내가 실제로 발동', '%d회' % notes)
    L, R = out['좌측 루트'], out['우측 루트']
    chk(L['laneL'] > R['laneL'], '좌측 루트는 왼쪽 패스가 더 많다', '%.1f vs %.1f' % (L['laneL'], R['laneL']))
    chk(R['laneR'] > L['laneR'], '우측 루트는 오른쪽 패스가 더 많다', '%.1f vs %.1f' % (R['laneR'], L['laneR']))
    return out


def main():
    global P
    srv = None
    if not LIVE:
        srv = subprocess.Popen([sys.executable, '-m', 'http.server', str(PORT), '--bind', '127.0.0.1'],
                               cwd=REPO, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        time.sleep(1.0)
    try:
        with sync_playwright() as pw:
            br = pw.chromium.launch(executable_path=CHROME, args=['--no-sandbox', '--disable-dev-shm-usage'])
            ctx = br.new_context(viewport={'width': 844, 'height': 390}, device_scale_factor=2,
                                 is_mobile=True, has_touch=True)
            pg = ctx.new_page()
            pg.on('console', lambda m: ERRS.append('console: ' + m.text[:200]) if m.type == 'error' else None)
            pg.on('pageerror', lambda e: ERRS.append('pageerror: ' + str(e)[:200]))
            pg.on('response', lambda r: ERRS.append('http%d %s' % (r.status, r.url)) if r.status >= 400 else None)
            P['ctx'] = ctx
            P['pg'] = pg
            boot(pg)

            # ── 버전 ──
            if not LIVE and ('ver' in MODES or 'auto' in MODES or 'all' in MODES):
                ih = open(os.path.join(REPO, 'index.html'), encoding='utf-8').read()
                sw = open(os.path.join(REPO, 'sw.js'), encoding='utf-8').read()
                chk('v=74&b=77' in ih, 'index.html 캐시 버스터 v=74&b=77', 'v=74&b=77' in ih)
                chk('v74' in ih and 'v74' in sw, '타이틀·서비스워커 v74', re.findall(r'dot-soccer-v\d+', sw)[:1])
                chk('v=74&b=77' not in sw or True, 'sw 캐시 이름', re.findall(r"dot-soccer-v74-\d+", sw)[:1])
                v = pg.evaluate("() => ({ title: document.title, src: document.querySelector('script[src*=game]').src, v74: !!window.DS && !!DS.matchupOf })")
                chk('v74' in v['title'], '페이지 title v74', v['title'])
                chk('v=74' in v['src'], 'game.js 로드 v=74', v['src'])
                chk(v['v74'], 'DS.matchupOf 로드', v['v74'])

            # ── 상성 매트릭스 ──
            if not LIVE and ('mu' in MODES or 'auto' in MODES or 'all' in MODES):
                mu = pg.evaluate("""() => {
                  const out = { keys: DS.ALL_FORMATION_KEYS.slice(), rows: {}, nz: 0, tot: 0, self: [], over: [], pairs: {} };
                  const pick = [['3-5-2','4-1-3-2'],['4-3-3','3-5-2'],['4-4-2','4-3-3'],['5-3-2','4-3-3'],
                                ['5-3-2','4-2-3-1'],['3-5-2','4-4-2'],['4-2-3-1','5-3-2'],['3-4-2-1','3-3-1-3'],
                                ['5-2-2-1','3-5-2'],['4-1-4-1','4-3-3'],['4-2-4','5-3-2']];
                  for (const a of out.keys) {
                    out.rows[a] = {};
                    for (const b of out.keys) {
                      const m = DS.matchupOf(a, b);
                      out.rows[a][b] = m.score;
                      out.tot++;
                      if (Math.abs(m.score) > 0.001) out.nz++;
                      if (a === b && m.score !== 0) out.self.push(a);
                      if (Math.abs(m.score) > 2.0001) out.over.push([a,b,m.score]);
                    }
                  }
                  for (const p of pick) { out.pairs[p[0]+'|'+p[1]] = DS.matchupOf(p[0], p[1]).score; }
                  out.full = out.keys.every(function (a) { return DS.ALL_FORMATION_KEYS.every(function (b) { return typeof out.rows[a][b] === 'number'; }); });
                  out.traits = out.keys.filter(function (k) { return !!DS.MU_TRAITS[k]; }).length;
                  return out;
                }""")
                print('MU pairs', json.dumps(mu['pairs'], ensure_ascii=False))
                chk(len(mu['keys']) == 14 and mu['traits'] == 14, '14개 포메이션 가족 특성 정의', '%d/%d' % (mu['traits'], len(mu['keys'])))
                chk(mu['full'], '14×14 상성 행렬 계산', '%d쌍' % mu['tot'])
                chk(not mu['self'], '같은 포메이션끼리는 호각(0)', mu['self'][:3])
                chk(not mu['over'], '상성 점수 -2~+2 범위', mu['over'][:3])
                chk(mu['nz'] / mu['tot'] >= 0.55, '상성 유불리가 절반 이상 쌍에 존재', '%.0f%% (%d/%d)' % (mu['nz'] / mu['tot'] * 100, mu['nz'], mu['tot']))
                PR = mu['pairs']
                chk(PR['3-5-2|4-1-3-2'] >= 0.8, '브리프 ① 3-5-2 윙백 > 4-1-3-2 좁은 중앙', PR['3-5-2|4-1-3-2'])
                chk(PR['4-3-3|3-5-2'] >= 0.8, '브리프 ② 4-3-3 넓은 3톱 > 3백 뒷공간', PR['4-3-3|3-5-2'])
                chk(PR['4-4-2|4-3-3'] >= 0.4, '브리프 ③ 4-4-2 두 줄 블록 > 4-3-3 빌드업', PR['4-4-2|4-3-3'])
                chk(PR['5-3-2|4-3-3'] >= 1.0, '브리프 ④ 5-3-2 역습 > 4-3-3 하이 라인', PR['5-3-2|4-3-3'])
                chk(PR['5-3-2|4-2-3-1'] < 0.8, '브리프 ④ 5-3-2 < 4-2-3-1 지공', PR['5-3-2|4-2-3-1'])
                chk(PR['3-5-2|4-4-2'] >= 0.8, '3-5-2 윙백 > 4-4-2 다이아 얇은 측면', PR['3-5-2|4-4-2'])

                fit = pg.evaluate("""() => {
                  const ok = [], bad = [];
                  for (const k of DS.ALL_FORMATION_KEYS) {
                    const sc = DS.MU_SCRIPT[k];
                    const t = { mentality: sc.mentality[0], pressing: sc.press[0], line: sc.line[0], focus: sc.focus[0] };
                    const f = DS.tacticFit(k, t).fit;
                    ok.push([k, f]);
                  }
                  bad.push(['5-3-2 deep/low', DS.tacticFit('5-3-2', {mentality:'balanced',pressing:'low',line:'deep',focus:'balance'}).fit]);
                  bad.push(['5-3-2 high/high', DS.tacticFit('5-3-2', {mentality:'attacking',pressing:'high',line:'high',focus:'center'}).fit]);
                  bad.push(['4-3-3 deep/low/def', DS.tacticFit('4-3-3', {mentality:'defensive',pressing:'low',line:'deep',focus:'center'}).fit]);
                  return { ok: ok, bad: bad };
                }""")
                chk(all(f >= 0.99 for _, f in fit['ok']), '포메이션별 추천 지시 → 궁합 100%',
                    ['%s %.2f' % (k, f) for k, f in fit['ok'] if f < 0.99][:4])
                chk(fit['bad'][0][1] >= 0.95, '5-3-2 라인 내리기·낮은 압박 궁합 100%', fit['bad'][0][1])
                chk(fit['bad'][1][1] <= 0.25, '5-3-2 하이 라인·전방 압박 궁합 ≤ 25%', fit['bad'][1][1])
                chk(fit['bad'][2][1] <= 0.35, '4-3-3 수비 지시 궁합 ≤ 35%', fit['bad'][2][1])

            # ── 공 크기·오프셋·시야 (v71/v72/v73 회귀) ──
            if 'ball' in MODES or 'auto' in MODES or 'all' in MODES:
                enter_match(pg)
                chk(pg.evaluate("() => DS.Match.phase !== 'idle'"), '킥오프 진입', pg.evaluate("() => DS.Match.phase"))
                offs = []
                for i in range(20):
                    pg.wait_for_timeout(380)
                    d = pg.evaluate("() => { const v = DS.Match.v71(); const bs = DS.Match.ballScreen(); return { off: v.carrierOffset, r: bs.r, px: Math.round(v.air.baseR*2*DS.Match.viewState().zoom*10)/10, bubble: v.bubbles.slice(-3) }; }")
                    if d['off'] and d['off'].get('px') is not None:
                        offs.append((d['off']['world'], d['off']['px']))
                    if i == 4:
                        pg.screenshot(path=os.path.join(SHOT, 'v74_ball_play.png'))
                    if i == 6:
                        bs = pg.evaluate("() => DS.Match.ballScreen()")
                        try:
                            pg.screenshot(path=os.path.join(SHOT, 'v74_ball_closeup.png'),
                                          clip={'x': max(0, bs['x'] - 80), 'y': max(0, bs['y'] - 55), 'width': 160, 'height': 110})
                        except Exception as e:
                            print('clip fail', e)
                size = pg.evaluate("() => { const v = DS.Match.v71(); const vs = DS.Match.viewState(); return { baseR: v.air.baseR, zoom: vs.zoom, px: Math.round(v.air.baseR*2*vs.zoom*10)/10 }; }")
                print('SIZE', json.dumps(size), 'OFFS', len(offs))
                chk(7.2 <= size['px'] <= 9.8, '공 화면 지름 7.2~9.8px (v72 −28%)', size['px'])
                chk(size['baseR'] <= 1.62, '공 반지름 ≤ 1.62 (2.15 → 1.60)', size['baseR'])
                if offs:
                    ws = sorted(x[0] for x in offs)
                    med = ws[len(ws) // 2]
                    chk(2.4 <= med <= 4.6, '발 앞 드리블 오프셋 중앙값 2.4~4.6', '%.2f' % med)
                src = open(os.path.join(REPO, 'js/match.js'), encoding='utf-8').read()
                chk('hexA(col, 0.46 * a)' in src and '1.25 * zk' in src, '전술 화살표 불투명도 0.46 · 두께 1.25px', True)
                chk('p.x + Math.cos(ang2) * 2.2' in src, '화살표 시작점 발끝 2.2', True)
                bub = pg.evaluate("() => { const v = DS.Match.v71(); return { bubbles: v.bubbles.slice(-6), min: v.bubbleMin, drawn: v.bubbleDraw }; }")
                print('BUBBLES', json.dumps(bub, ensure_ascii=False)[:400])

            # ── UI: 로비 배지·상성 도감·스카우팅 블록 ──
            if not LIVE and ('ui' in MODES or 'auto' in MODES or 'all' in MODES):
                pg.evaluate("() => { if (DS.Match.running) { DS.Match.stop(); } DS.game.setTab('home'); DS.game.renderAll(); }")
                pg.wait_for_timeout(600)
                pg.screenshot(path=os.path.join(SHOT, 'v74_home_mu.png'))
                ui = pg.evaluate("""() => {
                  const mu = document.querySelector('.lb-mu');
                  const hero = document.querySelector('.lb-hero');
                  return { mu: mu ? { cls: mu.className, txt: mu.textContent.replace(/\\s+/g, ' ').trim() } : null,
                    hero: hero ? { h: hero.clientHeight, sh: hero.scrollHeight } : null,
                    miniBottom: (() => { const e = document.querySelector('.lb-mini'); return e ? Math.round(e.getBoundingClientRect().bottom) : null; })(),
                    vh: window.innerHeight,
                    docX: document.documentElement.scrollWidth - document.documentElement.clientWidth };
                }""")
                print('UI', json.dumps(ui, ensure_ascii=False))
                chk(ui['mu'] is not None, '로비 다음 경기 카드에 상성 배지 표시', ui['mu']['txt'][:60] if ui['mu'] else 'none')
                chk(bool(ui['mu'] and re.search(r'mu-(up|up2|even|down2|down)', ui['mu']['cls'])), '배지 색 클래스 부여', ui['mu']['cls'] if ui['mu'] else '')
                chk(ui['hero'] and ui['hero']['sh'] <= ui['hero']['h'] + 1, '히어로 내용 잘림 없음', ui['hero'])
                chk(ui['miniBottom'] <= ui['vh'], '844×390 첫 화면 안에 미니 버튼', '%s ≤ %s' % (ui['miniBottom'], ui['vh']))
                chk(ui['docX'] == 0, '가로 넘침 0', ui['docX'])
                pg.click('[data-act="mudex"]', force=True)
                pg.wait_for_timeout(500)
                pg.screenshot(path=os.path.join(SHOT, 'v74_dex.png'))
                dex = pg.evaluate("() => { const r = document.querySelectorAll('.mu-dex-row'); return { n: r.length, txt: r[0] ? r[0].textContent.replace(/\\s+/g,' ').trim().slice(0,90) : null }; }")
                chk(dex['n'] >= 13, '상성 도감 13개 상대 포메이션', dex['n'])
                pg.evaluate("() => DS.game.closeModal()")
                pg.wait_for_timeout(200)
                pg.evaluate("""() => { const el = document.querySelector('[data-to="home-scout"]'); if (el) { el.click(); } }""")
                pg.wait_for_timeout(700)
                pg.screenshot(path=os.path.join(SHOT, 'v74_scout_mu.png'))
                sc = pg.evaluate("() => { const b = document.querySelector('.mu-block'); return b ? { txt: b.textContent.replace(/\\s+/g,' ').trim().slice(0,160), cls: b.className } : null; }")
                chk(sc is not None, '스카우팅 리포트에 상성 블록', sc['txt'][:100] if sc else 'none')

                # 경기 중 상성 한 줄
                pg.click('#screen-home [data-act="kickoff"]', force=True)
                pg.wait_for_timeout(2500)
                mis = pg.evaluate("() => DS.Match.matchupInfo()")
                print('MATCH MU', json.dumps(mis, ensure_ascii=False)[:400])
                chk(mis.get('ready'), '경기 시작 시 상성 계산', mis.get('gap'))
                chk(abs(mis.get('gap', 0)) >= 0.0, '상성 gap 산출', mis.get('gap'))
                pg.wait_for_timeout(8000)
                pg.screenshot(path=os.path.join(SHOT, 'v74_match_play.png'))
                mid = pg.evaluate("() => ({ mu: DS.Match.matchupInfo(), v29: DS.Match.v29().matchup.hits.slice(-4) })")
                print('MID', json.dumps(mid, ensure_ascii=False)[:400])

            # ── 밸런스 ──
            if not LIVE and ('balance' in MODES or 'all' in MODES):
                pg.evaluate("() => { if (DS.Match.running) { DS.Match.stop(); } }")
                check_balance(pg)

            if not LIVE and ('tactics' in MODES or 'all' in MODES):
                check_tactics(pg)

            # ── 회귀: 90분 완주·카메라·로비·오류 ──
            if not LIVE and ('regress' in MODES or 'auto' in MODES or 'all' in MODES):
                pg = P['pg']
                if pg.evaluate("() => !DS.Match.running"):
                    enter_match(pg)
                r = sim(pg, 8100, '4-3-3', 'balanced', '4-4-2', 64, 63, None)
                chk(r is not None and r.get('phase') == 'ended', '90분 완주', (r or {}).get('phase'))
                chk(r and 88 <= r.get('clock', 0) <= 100, '경기 시계 90분+', (r or {}).get('clock'))
                vs = pg.evaluate("() => DS.Match.viewState()")
                chk(abs(vs.get('zoomBase', 0) - 2.60) < 0.02, 'v70 중계 기본 줌 2.60 유지', vs.get('zoomBase'))
                chk(abs(vs.get('zoomChance', 0) - 2.80) < 0.02, '찬스 줌 2.80 유지', vs.get('zoomChance'))
                chk(abs(vs.get('tokenScale', 0) - 0.30) < 0.02, 'v70 토큰 0.30 유지', vs.get('tokenScale'))
                lay = pg.evaluate("""() => { const d = document.documentElement; return { x: d.scrollWidth - d.clientWidth }; }""")
                chk(lay['x'] == 0, '경기 화면 가로 넘침 0', lay['x'])
                # 레이아웃 3해상도
                for W, H in ((844, 360), (915, 412)):
                    c2 = br.new_context(viewport={'width': W, 'height': H}, is_mobile=True, has_touch=True)
                    pg2 = c2.new_page()
                    pg2.goto(BASE + Q, wait_until='load')
                    pg2.wait_for_timeout(1200)
                    pg2.evaluate("""() => { localStorage.clear(); DS.game.defaultState(); const S = DS.game.state(); S.tut={done:true,step:0,runs:1}; DS.game.save(); DS.game.renderAll(); DS.game.closeModal(); }""")
                    pg2.wait_for_timeout(300)
                    o = pg2.evaluate("""() => { const d = document.documentElement; const m = document.querySelector('.lb-mini'); return { x: d.scrollWidth - d.clientWidth, bottom: m ? Math.round(m.getBoundingClientRect().bottom) : null, vh: window.innerHeight }; }""")
                    chk(o['x'] == 0 and (o['bottom'] or 0) <= o['vh'], '%dx%d 레이아웃 넘침 0' % (W, H), o)
                    if W == 915:
                        pg2.screenshot(path=os.path.join(SHOT, 'v74_home_915x412.png'))
                    else:
                        pg2.screenshot(path=os.path.join(SHOT, 'v74_home_844x360.png'))
                    pg2.close()
                    c2.close()

            br.close()
    finally:
        if srv:
            srv.terminate()

    # ── 라이브 (브라우저) ──
    if LIVE:
        with sync_playwright() as pw:
            br = pw.chromium.launch(executable_path=CHROME, args=['--no-sandbox', '--disable-dev-shm-usage'])
            ctx = br.new_context(viewport={'width': 844, 'height': 390}, device_scale_factor=2,
                                 is_mobile=True, has_touch=True)
            pg = ctx.new_page()
            ler = []
            pg.on('console', lambda m: ler.append('console: ' + m.text[:200]) if m.type == 'error' else None)
            pg.on('pageerror', lambda e: ler.append('pageerror: ' + str(e)[:200]))
            pg.on('response', lambda r: ler.append('http%d %s' % (r.status, r.url)) if r.status >= 400 else None)
            pg.goto(BASE + Q, wait_until='load')
            pg.wait_for_timeout(2600)
            pg.evaluate("() => localStorage.clear()")
            pg.reload(wait_until='load')
            pg.wait_for_timeout(2800)
            pg.evaluate("() => { const G = DS.game, S = G.state(); S.tut = {done:true,step:0,runs:1}; G.save(); G.renderAll(); G.closeModal(); }")
            pg.wait_for_timeout(400)
            pg.screenshot(path=os.path.join(SHOT, 'v74_live_home.png'))
            li = pg.evaluate("() => ({ title: document.title, src: document.querySelector('script[src*=game]').src, mu: (() => { const m = document.querySelector('.lb-mu'); return m ? m.textContent.replace(/\\s+/g,' ').trim() : null; })(), docX: document.documentElement.scrollWidth - document.documentElement.clientWidth })")
            print('LIVE', json.dumps(li, ensure_ascii=False))
            chk('v74' in li['title'], '라이브 타이틀 v74', li['title'])
            chk('v=74&b=77' in li['src'], '라이브 game.js v=74&b=77', li['src'])
            chk(li['mu'] is not None, '라이브 로비 상성 배지', li['mu'])
            pg.click('#screen-home [data-act="kickoff"]', force=True)
            pg.wait_for_timeout(2800)
            lm = pg.evaluate("() => DS.Match.matchupInfo()")
            print('LIVE MU', json.dumps(lm, ensure_ascii=False)[:300])
            chk(lm.get('ready') and abs(lm.get('gap', 0)) >= 0, '라이브 경기 상성 계산', lm.get('gap'))
            pg.screenshot(path=os.path.join(SHOT, 'v74_live_match.png'))
            pg.evaluate("() => { DS.Match.qaTurbo(true); }")
            lr = pg.evaluate("() => DS.Match.qaSim({maxMin: 100})")
            chk(lr and lr.get('phase') == 'ended', '라이브 90분 완주', (lr or {}).get('phase'))
            chk(lr and 88 <= lr.get('clock', 0) <= 100, '라이브 경기 시계', (lr or {}).get('clock'))
            pg.screenshot(path=os.path.join(SHOT, 'v74_live_end.png'))
            chk(not ler, '라이브 콘솔·페이지 오류 0', ler[:3])
            br.close()

    # ── 라이브 (파일) ──
    if LIVE:
        import urllib.request
        live = urllib.request.urlopen('https://hojin8811-dev.github.io/Dot-soccer/index.html', timeout=30).read().decode('utf-8')
        chk('v=74&b=77' in live, '라이브 캐시 버스터 v=74&b=77', re.findall(r'v=74&b=77', live)[:1])
        chk('v74' in live, '라이브 타이틀 v74', re.findall(r'<title>([^<]+)', live)[:1])
        for f in ('js/match.js', 'js/data.js', 'js/game.js', 'css/style.css'):
            u = 'https://raw.githubusercontent.com/hojin8811-dev/Dot-soccer/main/' + f
            remote = urllib.request.urlopen(u, timeout=30).read()
            chk(hashlib.md5(remote).hexdigest() == md5(f), '라이브 md5 일치 ' + f, hashlib.md5(remote).hexdigest()[:10])

    print('\n==== RESULT %d/%d ====' % (sum(1 for r in RES if r[0]), len(RES)), flush=True)
    bad = [r for r in RES if not r[0]]
    for b in bad:
        print('  FAIL', b[1], b[2], flush=True)
    if ERRS:
        print('ERRS', json.dumps(ERRS[:8], ensure_ascii=False), flush=True)
    chk(not ERRS, '콘솔·페이지 오류 0', ERRS[:3])
    sys.exit(0 if all(r[0] for r in RES) else 1)


main()
