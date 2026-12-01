#!/usr/bin/env python3
"""v65 검증 — 공격 루트 다양화 · 전환 패스 · 스페이싱

① ver    : index/sw/manifest 가 v65(?v=65&b=68) 로 일관 갱신 · viewport meta 유지
② spacing: SEP_K 1.38 → 1.62 확인 · 90분 경기에서 화면 밀집(nearPair → 0 · crowd ↓ · 폭 ↑ · nnPx ↑)
③ passmap: 패스맵(좌/중/우 레인 비중·도착 좌표 분산) · 11명 볼 터치 분산(최다 비중·CV·최소)
④ routes : 네 가지 공격 루트(측면 돌파·크로스 / 스루패스 / 아크 정면 중거리 / 박스 2:1)가 실제로 갈라지는가
⑤ switch : 반대편(30+) 전환 패스 가산 · 고립 보정이 실제로 걸리는가
⑥ regress: v63b 사선 경기장 · 토큰 22 · v64 주급 배지/정산 · 콘솔·페이지 오류 0 · 4xx 0
⑦ layout : 844×390 · 844×360 · 915×412 가로 넘침 0 · 390×844 회전 안내
⑧ balance: 10경기 득점 분포(0:0 편중·평균 골)
⑨ live   : 라이브 md5 9/9 · 버전 · 실경기 1회

사용:
  ROOT=/workspace/ds-v65 python3 scripts/v65_check.py [출력폴더] [all|ver|spacing|passmap|routes|switch|regress|layout|balance|live]
  URL='https://hojin8811-dev.github.io/Dot-soccer/?v=65&b=68' python3 scripts/v65_check.py preview/v65 live
"""
import hashlib, json, os, subprocess, sys, time, urllib.parse, urllib.request

os.environ.setdefault('PLAYWRIGHT_BROWSERS_PATH', '/workspace/.cache/ms-playwright')
os.environ.setdefault('LD_LIBRARY_PATH', '/workspace/.cache/syslibs/usr/lib/x86_64-linux-gnu:'
                      '/workspace/.cache/syslibs/lib/x86_64-linux-gnu:' + os.environ.get('LD_LIBRARY_PATH', ''))
from playwright.sync_api import sync_playwright

ROOT = os.environ.get('ROOT', '/workspace/ds-v65')
PORT = int(os.environ.get('PORT') or (9850 + (os.getpid() % 140)))
OUT = sys.argv[1] if len(sys.argv) > 1 else f'{ROOT}/preview/v65'
MODE = sys.argv[2] if len(sys.argv) > 2 else 'all'
os.makedirs(OUT, exist_ok=True)
LIVE = os.environ.get('URL')
BASE = LIVE or f'http://127.0.0.1:{PORT}/index.html?v=65&b=68'
TAG = 'v65-live' if LIVE else 'v65'
PAGES = ['index.html', 'js/data.js', 'js/pvp.js', 'js/match.js', 'js/bgm.js', 'js/game.js',
         'css/style.css', 'sw.js', 'manifest.webmanifest']

srv = None
if not LIVE:
    srv = subprocess.Popen([sys.executable, '-m', 'http.server', str(PORT), '--bind', '127.0.0.1'], cwd=ROOT,
                           stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    time.sleep(1.2)

RESULTS = []
ERRS = []
R4 = []


def ok(name, cond, detail=''):
    RESULTS.append((bool(cond), name, detail))
    print(('PASS ' if cond else 'FAIL ') + name + (' — ' + str(detail) if detail != '' else ''))


def shot(pg, name):
    pg.screenshot(path=f'{OUT}/{name}.png')


def shot_pitch(pg, name):
    """경기 화면: 하프타임 모달·오버레이를 걷고 한 프레임 그린 뒤 찍는다."""
    pg.evaluate("""() => { try { DS.game.closeModal(); } catch (e) {}
        const o = document.getElementById('m-overlay'); if (o) { o.style.display = 'none'; }
        const c = document.getElementById('m-cutin'); if (c) { c.style.display = 'none'; }
        DS.Match.qaPause(true); }""")
    time.sleep(0.8)
    pg.screenshot(path=f'{OUT}/{name}.png')
    pg.evaluate("() => { DS.Match.qaPause(false); }")


def goto(pg, url=None):
    pg.goto(url or BASE, wait_until='networkidle')
    time.sleep(0.8)


def js(pg, body, arg=None):
    return pg.evaluate("(a) => { try { return (function(){ " + body + " })(); } catch (e) { return { __err: String(e) + ' @ ' + String((e.stack || '').split('\\n')[1] || '') }; } }", arg)


def fresh(pg, url=None):
    goto(pg, url)
    pg.evaluate("""() => {
        try { localStorage.clear(); } catch (e) {}
        DS.game.closeModal();
        if (DS.Match && DS.Match.running) { DS.Match.stop(); }
        DS.game.defaultState();
        const S = DS.game.state();
        S.tut = { done: true, step: 0, runs: 1 };
        S.condition = 92; S.morale = 70;
        DS.game.save(); DS.game.renderAll(); DS.game.closeModal();
        return true; }""")
    time.sleep(0.25)


def open_match(pg):
    pg.evaluate("() => { const b = document.querySelector('#screen-home [data-act=\"kickoff\"]'); if (b) { b.click(); } }")
    time.sleep(1.7)
    return pg.evaluate("() => !!(DS.Match && DS.Match.running)")


def play(pg, minutes=120):
    """한 경기를 실제 엔진으로 돌리고 계측을 모은다(끝까지)."""
    return pg.evaluate("""(m) => {
      const q = DS.Match.qaSim({ maxMin: m });
      const out = { q: q, v65: DS.Match.v65 ? DS.Match.v65() : null, v52: DS.Match.v52 ? DS.Match.v52() : null,
        v35: DS.Match.v35 ? DS.Match.v35() : null, v54: DS.Match.v54 ? DS.Match.v54() : null,
        v63: DS.Match.v63 ? DS.Match.v63() : null, rep: DS.Match.report ? DS.Match.report() : null };
      return out; }""", minutes)


# ───────────────────────── ① 버전 ─────────────────────────
def run_ver(pg):
    fresh(pg)
    v = js(pg, """return { d: (document.querySelector('meta[name=viewport]')||{}).content || null,
        title: document.title,
        scripts: Array.from(document.querySelectorAll('script[src]')).map(s => s.getAttribute('src')),
        css: (document.querySelector('link[rel=stylesheet]') || {}).getAttribute ? document.querySelector('link[rel=stylesheet]').getAttribute('href') : null };""")
    ok('ver · viewport meta 유지(필수)', v['d'] is not None and 'width=device-width' in (v['d'] or ''), v['d'])
    ok('ver · 타이틀 v65', 'v65' in (v['title'] or ''), v['title'])
    ok('ver · 스크립트 5개 모두 ?v=65&b=68', len([s for s in v['scripts'] if '?v=65&b=68' in s]) >= 5, v['scripts'])
    ok('ver · CSS ?v=65&b=68', '?v=65&b=68' in (v['css'] or ''), v['css'])
    sw = open(os.path.join(ROOT, 'sw.js'), encoding='utf-8').read()
    ok('ver · sw 캐시 v65', "'dot-soccer-v65-20261202'" in sw, sw.split('\n')[1][:60])
    ok('ver · sw 프리캐시 ?v=65&b=68', sw.count('?v=65&b=68') >= 5, sw.count('?v=65&b=68'))
    ok('ver · manifest 버전', '?v=65&b=68' in open(os.path.join(ROOT, 'manifest.webmanifest'), encoding='utf-8').read(), 'manifest')


# ───────────────────────── 공통: 여러 경기 계측 ─────────────────────────
def matches(pg, n, minutes=120):
    runs = []
    for i in range(n):
        fresh(pg)
        if not open_match(pg):
            print('   kickoff 실패', i)
            continue
        runs.append(play(pg, minutes))
        pg.evaluate("() => { try { DS.Match.stop(); } catch (e) {} DS.game.closeModal(); }")
        time.sleep(0.15)
    return runs


def mean(a):
    return round(sum(a) / len(a), 2) if a else None


# ───────────────────────── ② 스페이싱 ─────────────────────────
def run_spacing(pg):
    fresh(pg)
    assert open_match(pg), '경기 시작 실패'
    k = js(pg, "const i = DS.Match.inspect(); return { sepK: i.view.sepK, token: i.view.tokenScale };")
    ok('spacing · SEP_K 1.38 → 1.62 (＋17%)', abs((k.get('sepK') or 0) - 1.62) < 0.001, k)
    play(pg, 16)
    shot_pitch(pg, f'{TAG}-match-spacing-844x390')
    r = play(pg, 55)
    v = r['v52'] or {}
    ok('spacing · 10분 이상 표본', (v.get('samples') or 0) > 200, v.get('samples'))
    ok('spacing · 토큰 지름 안에 붙은 쌍 0%', v.get('nearPairPct') == 0, v.get('nearPairPct'))
    ok('spacing · 최근접 동료 화면거리 ≥ 55px', (v.get('nnPx') or 0) >= 55, v.get('nnPx'))
    ok('spacing · 공에 5명+ 몰린 표본 ≤ 65%', (v.get('crowdPct') or 100) <= 65, v.get('crowdPct'))
    ok('spacing · 평균 폭(|x−50|) ≥ 20', (v.get('widthAvg') or 0) >= 20, v.get('widthAvg'))


# ───────────────────────── ③ 패스맵 · 터치 분산 ─────────────────────────
def run_passmap(pg):
    runs = matches(pg, 10)
    lanes = {'left': [], 'center': [], 'right': []}
    tops, cvs, zeros, sw, iso, mins = [], [], [], [], [], []
    sdx, sdy = [], []
    for r in runs:
        v = (r.get('v65') or {}).get('pass', {})
        h = v.get('home') or {}
        if not h:
            continue
        for k in lanes:
            lanes[k].append((h.get('lane') or {}).get(k, 0))
        sdx.append(h.get('sdX') or 0); sdy.append(h.get('sdY') or 0)
        t = ((r.get('v65') or {}).get('touch') or {}).get('home') or {}
        if t:
            tops.append(round((t.get('max') or 0) / max(1, t.get('n') or 1) * 100, 1))
            cvs.append(t.get('cv') or 0)
            zeros.append(sum(1 for p in (t.get('players') or []) if p['n'] <= 1 and p.get('pos') != 'GK'))
            mins.append(t.get('min') or 0)
        v6 = (r.get('v65') or {})
        sw.append(((v6.get('switchSide') or {}).get('home')) or 0)
        iso.append(((v6.get('isoBoost') or {}).get('home')) or 0)
    print('   lanes', {k: mean(v) for k, v in lanes.items()}, 'top', mean(tops), 'cv', mean(cvs), 'zero', mean(zeros))
    ok('passmap · 10경기 표본', len(sdx) == 10, len(sdx))
    ok('passmap · 좌 레인 비중 ≥ 18%', (mean(lanes['left']) or 0) >= 18, mean(lanes['left']))
    ok('passmap · 우 레인 비중 ≥ 18%', (mean(lanes['right']) or 0) >= 18, mean(lanes['right']))
    ok('passmap · 중앙 레인 비중 ≥ 10%', (mean(lanes['center']) or 0) >= 10, mean(lanes['center']))
    ok('passmap · 좌우 차이 ≤ 25%p', abs((mean(lanes['left']) or 0) - (mean(lanes['right']) or 0)) <= 25,
       [mean(lanes['left']), mean(lanes['right'])])
    ok('passmap · 패스 도착 x 분산(sdX) ≥ 18', (mean(sdx) or 0) >= 18, mean(sdx))
    ok('touch · 최다 선수 비중 ≤ 23%', (mean(tops) or 100) <= 23, mean(tops))
    ok('touch · 분산계수 CV ≤ 0.62', (mean(cvs) or 9) <= 0.62, mean(cvs))
    ok('touch · 0~1터치 고립 필드플레이어 ≤ 1.2명 (10명 기준)', (mean(zeros) or 9) <= 1.2, mean(zeros))
    ok('switch · 반대편 전환 패스 발생', (mean(sw) or 0) > 0, mean(sw))
    ok('iso · 고립 보정이 실제로 걸림', (mean(iso) or 0) > 0, mean(iso))


# ───────────────────────── ④ 네 가지 루트 ─────────────────────────
def run_routes(pg):
    runs = matches(pg, 6)
    agg = {'flank': 0, 'through': 0, 'arc': 0, 'box21': 0}
    per = []
    for r in runs:
        rt = ((r.get('v65') or {}).get('route') or {}).get('home') or {}
        row = {k: rt.get(k, 0) for k in agg}
        per.append(row)
        for k in agg:
            agg[k] += row[k]
    print('   routes', agg, per)
    ok('routes · 6경기 표본', len(per) == 6, len(per))
    ok('routes · ① 측면 돌파·크로스(6경기 ≥ 4)', agg['flank'] >= 4, agg['flank'])
    ok('routes · ② 수비 뒷공간 스루패스(6경기 ≥ 20)', agg['through'] >= 20, agg['through'])
    ok('routes · ③ 아크 정면 중거리(6경기 ≥ 1)', agg['arc'] >= 1, agg['arc'])
    ok('routes · ④ 박스 2:1 원투(6경기 ≥ 1)', agg['box21'] >= 1, agg['box21'])
    kinds = [sum(1 for k in row if row[k] > 0) for row in per]
    ok('routes · 6경기 중 4경기 이상이 2종 이상 루트', sum(1 for k in kinds if k >= 2) >= 4, kinds)
    ok('routes · 네 루트가 모두 최소 1회 등장', all(agg[k] >= 1 for k in agg), agg)
    # 실제로 갈라진 장면을 한 장 남긴다
    fresh(pg)
    assert open_match(pg)
    play(pg, 22)
    shot_pitch(pg, f'{TAG}-match-build-844x390')
    play(pg, 26)
    shot_pitch(pg, f'{TAG}-match-build2-844x390')


# ───────────────────────── ⑥ 회귀 ─────────────────────────
def run_regress(pg):
    fresh(pg)
    assert open_match(pg)
    time.sleep(0.5)
    v = js(pg, "const f = DS.Match.v63 ? DS.Match.v63() : null; return f ? { on: f.on, span: f.span, canvas: f.canvas, players: f.players, drawn: f.drawn, mini: f.minimap } : null;")
    ok('regress · v63b 사선 경기장 유지', v is not None and v['on'] is True, v and v.get('on'))
    ok('regress · 사선 세로 92%↑', v and v['span']['y'] >= v['canvas']['h'] * 0.92, v and v.get('span'))
    ok('regress · 선수 22명 렌더 · 미니맵', v and v['players'] == 22 and v['drawn'] >= 20 and v['mini']['w'] > 60, v and v.get('drawn'))
    r = play(pg, 120)
    ok('regress · 90분 완주', (r['q'] or {}).get('phase') == 'ended', (r['q'] or {}).get('phase'))
    errs = pg.evaluate("() => window.__DS_ERRS || []")
    ok('regress · 내부 오류 0', errs == [], errs[:3])
    # v64 주급 회귀
    fresh(pg)
    w = js(pg, """const S = DS.game.state();
      const b = document.querySelector('.sq-wage');
      const pairs = S.fixtures[S.round]; let pair = null;
      for (const pr of pairs) { if (pr[0] === 'me' || pr[1] === 'me') { pair = pr; break; } }
      const homeW = pair[0] === 'me';
      const rat = S.lineup.map(id => { const p = S.squad.find(x => x.id === id);
        return p ? { id: p.id, name: p.name, rating: 7, pos: p.pos, role: p.role || 'CM' } : null; }).filter(Boolean);
      const m0 = S.money, totalBefore = DS.totalWage(S.squad);
      DS.game.finishMatch({ homeScore: 2, awayScore: 1, goals: [], cautions: [], ratings: rat, shots: { home: 9, away: 6 },
        passes: 88, tackles: 14, saves: 3, possession: [54, 46], xg: [1.8, 1.1], cards: 2, half: { home: 1, away: 0 } },
        { name: '상대FC', short: '상대', emblem: 'bolt', kit: { shirt: '#fff', trim: '#000' }, strength: 58 },
        homeW ? pair[1] : pair[0], 'league', homeW, { venueHome: homeW });
      const r = S.lastReport;
      DS.game.closeModal();
      return { total: DS.totalWage(S.squad), totalBefore: totalBefore, wage: r.wage, reward: r.reward, delta: S.money - m0, money: S.money };""")
    ok('regress · v64 주급 정산 유지', isinstance(w.get('wage'), dict) and w['delta'] == w['reward'] - w['wage']['bill'], w.get('wage'))
    ok('regress · v64 주급 = 경기 전 1군 18명 합계', w.get('wage') and w['wage']['bill'] == w.get('totalBefore'), [w.get('wage'), w.get('totalBefore')])
    pg.evaluate("() => DS.game.setTab('squad')")
    time.sleep(0.4)
    d = js(pg, "const b = document.querySelector('.sq-wage'); return { badge: b ? b.textContent : null };")
    ok('regress · 마이팀 주급 배지 표시', d.get('badge') is not None, d.get('badge'))
    shot(pg, f'{TAG}-squad-wage-844x390')


# ───────────────────────── ⑦ 레이아웃 ─────────────────────────
def run_layout(pg):
    for w, h, tag in [(844, 390, '844x390'), (844, 360, '844x360'), (915, 412, '915x412')]:
        fresh(pg)
        pg.set_viewport_size({'width': w, 'height': h})
        time.sleep(0.4)
        pg.evaluate("() => DS.game.setTab('squad')")
        time.sleep(0.4)
        d = js(pg, """const main = document.querySelector('main'), body = document.body;
          return { mainOver: main.scrollWidth - main.clientWidth, bodyOver: body.scrollWidth - window.innerWidth };""")
        ok(f'layout · {tag} 가로 넘침 0', d['mainOver'] <= 0 and d['bodyOver'] <= 0, d)
        if tag == '844x390':
            shot(pg, f'{TAG}-layout-844x390')
    pg.set_viewport_size({'width': 390, 'height': 844})
    fresh(pg)
    time.sleep(0.4)
    rot = js(pg, "const r = document.getElementById('rotate'); const cs = getComputedStyle(r); return { display: cs.display, opacity: cs.opacity };")
    ok('layout · 390×844 회전 안내', rot['display'] == 'flex' and float(rot['opacity']) > 0.5, rot)
    shot(pg, f'{TAG}-rotate-390x844')
    pg.set_viewport_size({'width': 844, 'height': 390})


# ───────────────────────── ⑧ 밸런스 ─────────────────────────
def fresh_seeded(pg, seed):
    goto(pg)
    pg.evaluate("""(seed) => {
        try { localStorage.clear(); } catch (e) {}
        DS.game.closeModal();
        if (DS.Match && DS.Match.running) { DS.Match.stop(); }
        let a = seed;
        Math.random = function () { a |= 0; a = a + 0x6D2B79F5 | 0;
          let t = Math.imul(a ^ a >>> 15, 1 | a); t = t + Math.imul(t ^ t >>> 7, 61 | t) ^ t;
          return ((t ^ t >>> 14) >>> 0) / 4294967296; };
        DS.game.defaultState();
        const S = DS.game.state();
        S.tut = { done: true, step: 0, runs: 1 };
        S.condition = 92; S.morale = 70;
        DS.game.save(); DS.game.renderAll(); DS.game.closeModal();
        return true; }""", seed)
    time.sleep(0.2)


def run_balance(pg):
    runs = []
    for i in range(10):
        fresh_seeded(pg, 1000 + i)
        if not open_match(pg):
            continue
        runs.append(play(pg, 120))
        pg.evaluate("() => { try { DS.Match.stop(); } catch (e) {} DS.game.closeModal(); }")
        time.sleep(0.1)
    goals = []
    zz = 0
    for r in runs:
        q = r.get('q') or {}
        g = (q.get('home') or 0) + (q.get('away') or 0)
        goals.append(g)
        if (q.get('home') or 0) == 0 and (q.get('away') or 0) == 0:
            zz += 1
    print('   goals', goals)
    ok('balance · 10경기 완주', len(goals) == 10, len(goals))
    ok('balance · 경기당 평균 골 1.0~3.2 (고정 시드 10경기)', 1.0 <= (mean(goals) or 0) <= 3.2, mean(goals))
    ok('balance · 0:0 비율 ≤ 30%', zz / max(1, len(goals)) <= 0.30, f'{zz}/{len(goals)}')


# ───────────────────────── ⑨ 라이브 ─────────────────────────
def md5_local(rel):
    with open(os.path.join(ROOT, rel), 'rb') as f:
        return hashlib.md5(f.read()).hexdigest()


def md5_live(base, rel):
    u = urllib.parse.urlsplit(base)
    root = u.scheme + '://' + u.netloc + u.path.rstrip('/') + '/'
    req = urllib.request.Request(root + rel, headers={'Cache-Control': 'no-cache'})
    with urllib.request.urlopen(req, timeout=25) as r:
        return hashlib.md5(r.read()).hexdigest()


def run_live(pg):
    goto(pg)
    try:
        sw = urllib.request.urlopen(urllib.request.Request(
            BASE.split('/index.html')[0].rsplit('/', 1)[0] + '/sw.js', headers={'Cache-Control': 'no-cache'}), timeout=25).read().decode('utf-8')
    except Exception as e:
        sw = ''
        print('   sw fetch fail', e)
    ok('live · sw 캐시 v65', "'dot-soccer-v65-20261202'" in sw, sw.split('\n')[1][:60] if sw else '')
    same = 0
    for rel in PAGES:
        try:
            if md5_live(BASE, rel) == md5_local(rel):
                same += 1
        except Exception as e:
            print('   md5 fail', rel, e)
    ok('live · 자산 md5 9/9 일치', same == len(PAGES), f'{same}/{len(PAGES)}')
    fresh(pg)
    title = js(pg, "return { t: document.title };")
    ok('live · v65 타이틀', 'v65' in (title.get('t') or ''), title.get('t'))
    assert open_match(pg)
    r = play(pg, 120)
    ok('live · 실경기 90분 완주', (r['q'] or {}).get('phase') == 'ended', (r['q'] or {}).get('phase'))
    ok('live · 네 루트 계측 동작', (r.get('v65') or {}).get('route') is not None, (r.get('v65') or {}).get('route'))
    errs = pg.evaluate("() => window.__DS_ERRS || []")
    ok('live · 라이브 내부 오류 0', errs == [], errs[:3])
    shot(pg, f'{TAG}-live-report-844x390')


ALL = {'ver': run_ver, 'spacing': run_spacing, 'passmap': run_passmap, 'routes': run_routes,
       'regress': run_regress, 'layout': run_layout, 'balance': run_balance, 'live': run_live}
try:
    with sync_playwright() as pw:
        br = pw.chromium.launch()
        ctx = br.new_context(viewport={'width': 844, 'height': 390}, device_scale_factor=2,
                             is_mobile=False, has_touch=True)
        pg = ctx.new_page()
        pg.on('console', lambda m: ERRS.append('console:' + m.text) if (m.type == 'error' and '404' not in m.text) else None)
        pg.on('pageerror', lambda e: ERRS.append('pageerror:' + str(e)))
        pg.on('response', lambda r: R4.append(f'{r.status} {r.url}') if (r.status >= 400 and '/assets/portraits/' not in r.url and '/icons/' not in r.url) else None)
        goto(pg)
        if MODE == 'all':
            order = ['ver', 'spacing', 'passmap', 'routes', 'regress', 'layout', 'balance']
        elif MODE == 'live':
            order = ['live']
        else:
            order = [MODE]
        for name in order:
            print(f'\n== {name} ==')
            ALL[name](pg)
        ok('공통 · 콘솔 error 0', ERRS == [], ERRS[:4])
        ok('공통 · pageerror 0', not any(e.startswith('pageerror') for e in ERRS), ERRS[:4])
        ok('공통 · HTTP 4xx/5xx 0', R4 == [], R4[:4])
        br.close()
finally:
    if srv:
        srv.terminate()

p = sum(1 for r in RESULTS if r[0]); n = len(RESULTS)
print(f'\n=== v65 {MODE}: {p}/{n} PASS' + ('' if p == n else ' — FAIL 있음') + ' ===')
for good, name, det in RESULTS:
    if not good:
        print('  FAIL', name, det)
sys.exit(0 if p == n else 1)
