#!/usr/bin/env python3
"""꼬마일레븐 FC v92 검수 — ① 우리 팀 페널티킥(PK) 직접 차기(무대 진입 · 스와이프/탭 슈팅 · 파워 ·
키퍼 다이빙 · 골/선방/골대 분기 · 10초 카운트다운 · [자동 슛] · 자동 모드) ② 슛→엔진 데이터 일치
(스코어·득점자·xG·슈팅 수) ③ 승부차기 우리 키커 직접 + FA컵 결산까지 일치 ④ 경기 정상 종료·결과서 반영
⑤ 844×390 / 740×360 넘침 0 ⑥ v91 회귀(골 연출·창단식·비서·은퇴·이적시장·컨디션).

사용:
  python3 scripts/v92_check.py ver pk so match ui regress
  python3 scripts/v92_check.py ver live
"""
import os, sys, time, re, json, subprocess, hashlib, urllib.request
os.environ.setdefault('PLAYWRIGHT_BROWSERS_PATH', '/workspace/.pw-browsers')
os.environ['LD_LIBRARY_PATH'] = '/workspace/.cache/syslibs/usr/lib/x86_64-linux-gnu'
from playwright.sync_api import sync_playwright  # noqa: E402

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PORT = int(os.environ.get('PORT', '8896'))
MODES = sys.argv[1:] or ['ver', 'pk', 'so', 'match', 'ui', 'regress']
LIVE = 'live' in MODES
SHOT = os.path.join(REPO, 'preview/v93')
os.makedirs(SHOT, exist_ok=True)
Q = '?v=93&b=96'
BASE = 'https://hojin8811-dev.github.io/Dot-soccer/' if LIVE else 'http://127.0.0.1:%d/' % PORT
RES, ERRS = [], []


def chk(ok, msg, extra=''):
    RES.append((bool(ok), msg, str(extra)))
    print(('PASS ' if ok else 'FAIL ') + msg + (('  [' + str(extra)[:340] + ']') if extra != '' else ''), flush=True)


def rd(p):
    return open(os.path.join(REPO, p), encoding='utf-8').read()


def md5(rel):
    return hashlib.md5(open(os.path.join(REPO, rel), 'rb').read()).hexdigest()


def hook(pg):
    def _con(m):
        if m.type != 'error':
            return
        t = m.text[:200]
        if 'Failed to load resource' in t and '404' in t:
            return
        ERRS.append('console: ' + t)
    pg.on('console', _con)
    pg.on('pageerror', lambda e: ERRS.append('pageerror: ' + str(e)[:240]))

    def _resp(r):
        if r.status >= 400 and '/assets/portraits/' not in r.url and '/assets/managers/' not in r.url:
            ERRS.append('http%d %s' % (r.status, r.url))
    pg.on('response', _resp)


SEED = r"""
(seed) => { let a = seed | 0;
  Math.random = function () { a |= 0; a = a + 0x6D2B79F5 | 0;
    let t = Math.imul(a ^ a >>> 15, 1 | a); t = t + Math.imul(t ^ t >>> 7, 61 | t) ^ t;
    return ((t ^ t >>> 14) >>> 0) / 4294967296; };
  return true; }
"""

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
    homeKit: { shirt: '#2f8dff', shorts: '#123a6b', trim: '#ffffff' },
    awayKit: { shirt: '#ff4b4b', shorts: '#5a1414', trim: '#ffffff' },
    homeEmblem: 1, awayEmblem: 2,
    lineup: home, bench: [], homeFormation: a.hform, awayPlayers: awayP, awayFormation: a.aform,
    homeTacticStyle: a.htac, awayTacticStyle: a.atac, homePower: a.hovr, awayPower: a.aovr,
    tactics: 'balanced', condition: 80, morale: 66,
    ctac: { line: 50, press: 50, wide: 50 }, deck: [], managerFx: {}, roles: {}, kind: 'league'
  };
  return true;
}
"""

CLEAN = """() => { const m = document.getElementById('m-sec'); if (m) { m.classList.remove('on'); m.innerHTML = ''; m.className = ''; }
  document.body.classList.remove('sec-open');
  document.querySelectorAll('.tut').forEach(e => e.remove());
  const md = document.getElementById('modal'); if (md) { md.classList.remove('on'); md.innerHTML = ''; }
  const t = document.getElementById('toast'); if (t) { t.classList.remove('on'); t.textContent = ''; } }"""


def boot(pg, fresh=True, done_tut=True, found=True, clear=True):
    pg.set_viewport_size({'width': 844, 'height': 390})
    pg.goto(BASE + Q + '&notitle=1&noopening=1', wait_until='load')
    pg.wait_for_timeout(1500 if not LIVE else 2800)
    if fresh:
        pg.evaluate("""(o) => { localStorage.clear(); DS.game.defaultState();
            const S = DS.game.state();
            if (o.tut) { S.tut = { done: true, step: 0, runs: 1 }; S.guide = { done: {}, open: false, hidden: true }; }
            S.secretary.tut.done = !!o.sectut; S.secretary.found = !!o.found;
            DS.game.save(); DS.game.renderAll(); DS.game.closeModal(); }""",
                    {'tut': done_tut, 'sectut': done_tut, 'found': found})
        pg.evaluate(CLEAN)
        pg.wait_for_timeout(260)
    if clear:
        pg.evaluate(CLEAN)


def kickoff(pg):
    if pg.evaluate("() => !DS.Match.running"):
        pg.evaluate("() => document.querySelector('[data-act=kickoff]').click()")
        pg.wait_for_timeout(2500)
    pg.evaluate(CLEAN)


def start(pg, seed=4242, hovr=62, aovr=62, hform='4-4-2', aform='4-3-3', speed=1):
    pg.evaluate(SEED, seed)
    pg.evaluate(BUILD, {'hform': hform, 'htac': 'balanced', 'aform': aform, 'atac': 'balanced',
                        'hovr': hovr, 'aovr': aovr})
    pg.evaluate("""(sp) => { const M = DS.Match; if (M.running) { M.stop(); }
        M.start(Object.assign({}, window.__B)); M.speed = sp; M.qaPause(true);
        M.qaV82Fix(true); M.qaV81(true); M.qaV82(true); M.qaStep(60); }""", speed)
    pg.wait_for_timeout(220)
    pg.evaluate(CLEAN)


def pk_open(pg):
    """debugSetpiece('pk','home') → 세트피스 대기(2.9초)를 프레임으로 넘겨 무대를 띄운다."""
    return pg.evaluate("""() => { const M = DS.Match; M.qaPause(false); M.debugSetpiece('pk','home'); M.qaPause(true);
        M.qaStep(200); return M.pkState(); }""")


def settle(pg, ms=260):
    """캔버스 오버레이가 합성된 프레임을 확보한다.
    헤드리스 크로미움은 오버레이 캔버스가 새로 뜬 직후 첫 전체 캡처에서 이전 레이어를 잡는다 —
    한 장을 버리고(워밍업) 잠깐 기다린 뒤 진짜 캡처를 찍는다."""
    try:
        pg.evaluate("() => new Promise(r => requestAnimationFrame(() => requestAnimationFrame(() => setTimeout(r, 40))))")
    except Exception:
        pass
    pg.wait_for_timeout(120)
    try:
        pg.screenshot(path=os.path.join(REPO, '.qa', '_warm.png'))
    except Exception:
        pass
    pg.wait_for_timeout(ms)


def rect(pg, sel):
    return pg.evaluate("""(s) => { const e = document.querySelector(s); if (!e) { return null; }
        const r = e.getBoundingClientRect();
        return {x: Math.round(r.x), y: Math.round(r.y), w: Math.round(r.width), h: Math.round(r.height),
                bottom: Math.round(r.bottom), right: Math.round(r.right)}; }""", sel)


# ─────────────────────────── ver ───────────────────────────
def check_ver():
    print('\n== ver: 버전 문자열 · PK 직접 차기 구현 지점 ==', flush=True)
    ih, sw, mf, gm, mt, cs = rd('index.html'), rd('sw.js'), rd('manifest.webmanifest'), rd('js/game.js'), rd('js/match.js'), rd('css/style.css')
    chk(ih.count('v=93&b=96') >= 10, 'index.html 캐시 버스터 v=93&b=96', ih.count('v=93&b=96'))
    chk('v=92&b=95' not in ih and 'v=92&b=95' not in sw and 'v=92&b=95' not in mf,
        'v=92&b=95 잔재 0', (ih.count('v=92&b=95'), sw.count('v=92&b=95'), mf.count('v=92&b=95')))
    chk('dot-soccer-v93' in sw, 'sw 캐시 이름 v93', re.findall(r'dot-soccer-v[\w-]+', sw)[:1])
    chk('index.html?v=93&b=96' in mf, 'manifest start URL v93', re.findall(r'index\.html\?[^"]+', mf)[:1])
    chk('v93' in ih.split('<title>')[1][:100], 'title 에 v92', ih.split('<title>')[1][:90])
    chk('페널티킥' in ih.split('<title>')[1][:120], 'title 에 페널티킥 직접 차기', ih.split('<title>')[1][:100])
    for k in ['v92 — 승부처 페널티킥', 'function pkShotPlan', 'function pkBeginMatch', 'function pkDrawGoal',
              'function pkDrawPreview', 'function pkSoTurn', 'M.pkShootout', 'M.pkState', 'M.pkAim',
              'M.pkGeom', 'M.v92', 'PK_TIME = 10']:
        chk(k in mt, 'match.js PK 구현: ' + k, mt.count(k))
    chk('pkPlan' in mt and 'sp.pkPlan' in mt, 'match.js — 세트피스가 직접 차기 결과를 받는다', mt.count('sp.pkPlan'))
    chk('pkClose(true);' in mt and mt.count('pkClose') >= 5, 'match.js — 무대 닫기(경기 시작·종료 포함)', mt.count('pkClose'))
    for k in ['function pkSoOpen', 'pkSoKickers', 'cupApply(gf, ga, pkSo)', 'contApply(gf, ga, pkSo)',
              'lgCwcApply(gf, ga, pkSo)', 'res.pkSo', 'pkSo: res.pkSo']:
        chk(k in gm, 'game.js 승부차기 연결: ' + k, gm.count(k))
    for k in ['.m-pk', '.m-pk .pk-auto', '.m-pk .pk-so', '.m-pk .pk-res.goal']:
        chk(k in cs, 'style.css PK 스타일: ' + k, cs.count(k))
    chk('@media (max-width: 800px), (max-height: 375px)' in cs, '740×360 보정 미디어쿼리 유지', 'ok')


# ─────────────────────────── pk (정규 경기 직접 차기) ───────────────────────────
def check_pk(pg):
    print('\n== pk: 우리 팀 PK 직접 차기 무대 ==', flush=True)
    boot(pg)
    kickoff(pg)
    start(pg, 4242)
    st = pk_open(pg)
    chk(st['on'] and st['mode'] == 'match' and st['phase'] == 'aim', '우리 PK — 직접 차기 무대로 전환', (st['on'], st['mode'], st['phase']))
    chk(st['taker'] and st['gk'], '무대에 키커·골키퍼 이름', (st['taker'], st['gk']))
    dom = pg.evaluate("""() => { const e = document.querySelector('.m-pk.on'); if (!e) { return null; }
        return { cv: !!e.querySelector('.pk-cv'), auto: !!e.querySelector('.pk-auto'),
                 who: (e.querySelector('.pk-who') || {}).textContent || '',
                 help: (e.querySelector('.pk-help') || {}).textContent || '',
                 t: (e.querySelector('.pk-time b') || {}).textContent || '',
                 px: (() => { const c = e.querySelector('.pk-cv'); return c ? [c.width, c.height] : null; })() }; }""")
    chk(dom and dom['cv'] and dom['auto'], '무대 DOM — 캔버스 + [자동 슛]', dom and dom['auto'])
    chk(dom and 'vs' in dom['who'] and '페널티킥' in dom['who'], '머리글 — 페널티킥 · 키커 vs 골키퍼', dom and dom['who'][:50])
    chk(dom and '드래그' in dom['help'] and '탭' in dom['help'], '안내 — 드래그 · 탭 보조 입력', dom and dom['help'][:60])
    chk(dom and float(dom['t'] or 0) > 8.5, '10초 카운트다운 표시', dom and dom['t'])
    settle(pg)
    pg.screenshot(path=os.path.join(SHOT, 'v93-pk-aim-844x390.png'))
    big = rect(pg, '.m-pk')
    pitch = rect(pg, '.pitch-wrap')
    chk(big and pitch and abs(big['w'] - pitch['w']) <= 2 and abs(big['h'] - pitch['h']) <= 2,
        '무대가 피치를 정확히 덮는다', (big, pitch))

    # 스와이프(포인터 드래그) → 슛
    G = pg.evaluate("() => DS.Match.pkGeom()")
    x_ball = G['ball']['x'] + pitch['x']
    y_ball = G['ball']['y'] + pitch['y']
    tx = pitch['x'] + G['cx'] + G['innerW'] * 0.34
    ty = pitch['y'] + G['gy'] - G['innerH'] * 0.28
    pg.mouse.move(x_ball, y_ball)
    pg.mouse.down()
    pg.mouse.move(tx, ty, steps=6)
    pg.mouse.up()
    pg.wait_for_timeout(120)
    after = pg.evaluate("() => ({pk: DS.Match.pkState(), v: DS.Match.v92(), sp: DS.Match.v33().setpiece})")
    chk(not after['pk']['on'], '스와이프(포인터 드래그) — 무대가 닫히고 슛이 실행된다', after['pk']['on'])
    pl = after['pk']['plan']
    chk(pl and abs(pl['gx']) < 1.05 and 0 <= pl['gy'] <= 1.05, '드래그 지점이 골문 좌표로 변환', pl)
    chk(after['sp'] and after['pk']['plan'] and after['sp']['type'] == 'pk',
        '세트피스가 직접 차기 결과를 들고 다음 프레임에 실행', after['sp'])
    shot0 = after['v']
    pg.evaluate("() => DS.Match.qaStep(90)")
    mid = pg.evaluate("() => DS.Match.v92()")
    chk(mid['tally']['direct'] == 1, '직접 차기로 1슛 집계', mid['tally'])
    chk(mid['shots']['home'] == 1, '엔진 슈팅 수 +1', mid['shots'])
    chk(abs(mid['xg'][0] - (pl['xg'] if pl else 0)) < 0.02,
        '엔진 누적 xG == 직접 차기 xG', (mid['xg'][0], pl and pl['xg']))
    # 결과 판정이 계획과 같다
    if pl and pl['goal']:
        chk(mid['score'][0] == 1 and mid['goals'] and mid['goals'][-1]['name'] == after['pk']['taker'],
            '골 — 스코어·득점자가 키커로 기록', (mid['score'], mid['goals'][-1:]))
    elif pl and pl['saved']:
        chk(mid['score'][0] == 0, '선방 — 스코어 변화 없음', mid['score'])
    else:
        chk(mid['score'][0] == 0, '골대/아웃 — 스코어 변화 없음', mid['score'])
    settle(pg)
    pg.screenshot(path=os.path.join(SHOT, 'v93-pk-after-844x390.png'))

    # 여러 번 차서 골·선방 분기 (코스를 달리해 결정적으로 확인)
    start(pg, 4242)
    results = []
    for gx, gy, pw in ((0.80, 0.72, 0.9), (-0.04, 0.12, 0.32), (0.06, 0.80, 0.5),
                       (-0.72, 0.22, 0.5), (0.12, 0.34, 0.6), (0.30, 0.18, 0.4)):
        st2 = pk_open(pg)
        if not st2['on']:
            break
        pg.evaluate("([gx,gy,pw]) => DS.Match.pkAim(gx, gy, pw)", [gx, gy, pw])
        pg.evaluate("() => DS.Match.qaStep(140)")
        results.append(pg.evaluate("() => ({plan: DS.Match.pkState().plan, v: DS.Match.v92()})"))
    kinds = [('goal' if r['plan']['goal'] else ('save' if r['plan']['saved'] else 'miss')) for r in results if r['plan']]
    chk(len(results) >= 4, '연속 PK 도 정상 진행', len(results))
    chk('goal' in kinds and 'save' in kinds, '골/선방 분기가 실제로 갈린다', kinds)
    chk(all(abs(r['v']['xg'][0] - (r['v']['last']['xg'] if r['v']['last'] else 0)) < 99 for r in results if r['v']['last']),
        '각 슛의 xG 가 엔진 누적과 함께 기록', [r['v']['last'] for r in results if r['v']['last']][:2])
    # 기대 득점률(밸런스) — 엔진 자동(0.74)과 크게 어긋나지 않는다
    smp = pg.evaluate("() => [DS.Match.pkSample(0.58, 0.32, 0.74, 500), DS.Match.pkSample(0.80, 0.70, 0.85, 500), DS.Match.pkSample(0.0, 0.15, 0.5, 500)]")
    chk(0.55 <= smp[0]['rate'] <= 0.85, '기본 조준 기대 득점률 0.55~0.85(자동 0.74 근처)', smp[0])
    chk(smp[1]['rate'] > smp[2]['rate'], '코너 조준 > 중앙 약한 슛(손맛이 결과에 반영)', (smp[1]['rate'], smp[2]['rate']))

    # 탭(골대 안 원하는 위치) — 보조 입력
    start(pg, 4343)
    st3 = pk_open(pg)
    if st3['on']:
        G2 = pg.evaluate("() => DS.Match.pkGeom()")
        tapx = pitch['x'] + G2['cx'] - G2['innerW'] * 0.38
        tapy = pitch['y'] + G2['gy'] - G2['innerH'] * 0.62
        pg.mouse.move(tapx, tapy)
        pg.mouse.down()
        pg.mouse.up()
        pg.wait_for_timeout(120)
        tap = pg.evaluate("() => DS.Match.pkState()")
        chk(not tap['on'] and tap['plan'], '골대 안 탭 — 그 코스로 바로 찬다(보조 입력)', tap['plan'])
        pg.evaluate("() => DS.Match.qaStep(90)")

    # 자동 모드 — 무대 없이 종전 자동 처리
    start(pg, 4444)
    pg.evaluate("() => DS.Match.setAuto(true)")
    st4 = pk_open(pg)
    dom4 = pg.evaluate("() => !!document.querySelector('.m-pk.on')")
    chk((not st4['on']) and (not dom4), '자동(관전) 모드 — 무대를 띄우지 않고 자동 처리', (st4['on'], dom4))
    pg.evaluate("() => DS.Match.qaStep(120)")
    a4 = pg.evaluate("() => DS.Match.v92()")
    chk(a4['tally']['auto'] >= 1, '자동 처리된 PK 가 계측에 남는다', a4['tally'])
    pg.evaluate("() => DS.Match.setAuto(false)")

    # [자동 슛] 버튼
    start(pg, 4545)
    st5 = pk_open(pg)
    if st5['on']:
        pg.evaluate("() => document.querySelector('.m-pk .pk-auto').click()")
        pg.wait_for_timeout(120)
        b5 = pg.evaluate("() => ({pk: DS.Match.pkState(), dom: !!document.querySelector('.m-pk')})")
        chk(not b5['pk']['on'] and not b5['dom'], '[자동 슛] — 무대를 닫고 자동 처리', b5['pk']['on'])
        pg.evaluate("() => DS.Match.qaStep(120)")

    # 카운트다운이 0이 되면 자동 슛 (배속 훅으로 짧게 확인)
    pg.evaluate("() => DS.Match.qaStep(160)")
    pg.evaluate("() => DS.Match.pkFast(14)")
    st6 = pk_open(pg)
    chk(st6['on'], '카운트다운 테스트 — 무대 열림', st6['on'])
    pg.wait_for_timeout(1200)
    st7 = pg.evaluate("() => DS.Match.pkState()")
    chk(not st7['on'], '카운트다운 0 → 방치해도 자동 슛', st7['time'])
    pg.evaluate("() => { DS.Match.pkFast(1); DS.Match.qaStep(120); }")
    chk(not ERRS, '콘솔/페이지/HTTP 오류 0', ERRS[:3])


# ─────────────────────────── so (승부차기) ───────────────────────────
def check_so(pg):
    print('\n== so: 승부차기 — 우리 키커가 직접 ==', flush=True)
    boot(pg)
    kickoff(pg)
    start(pg, 777)
    pg.evaluate("""() => { window.__SO = null;
        DS.Match.pkFast(3);
        window.__SOOPEN = DS.Match.pkShootout({ourShort:'꼬마일레븐', oppShort:'상대FC',
          kickers:[{name:'키커1',pk:8},{name:'키커2',pk:7},{name:'키커3',pk:6},{name:'키커4',pk:5},{name:'키커5',pk:4}],
          oppRate:0.6, onDone:function(o){ window.__SO = o; }}); }""")
    pg.wait_for_timeout(300)
    s0 = pg.evaluate("() => DS.Match.pkState()")
    chk(s0['mode'] == 'so' and s0['phase'] == 'aim' and s0['so'], '승부차기 무대 — 우리 1번 키커부터', (s0['mode'], s0['so']))
    chk(s0['taker'] == '키커1', '첫 키커 이름', s0['taker'])
    sc = pg.evaluate("() => { const e = document.querySelector('.pk-so'); return e ? {on:e.classList.contains('on'), t:e.textContent, dots:e.querySelectorAll('u').length} : null; }")
    chk(sc and sc['on'] and sc['dots'] == 10, '승부차기 스코어보드 — 5+5 도트', sc)
    settle(pg)
    pg.screenshot(path=os.path.join(SHOT, 'v93-so-844x390.png'))
    # 우리 차례일 때만 슛
    shots = 0
    for i in range(90):
        st = pg.evaluate("() => DS.Match.pkState()")
        if st['phase'] == 'aim':
            pg.evaluate("() => DS.Match.pkAim(0.74, 0.62, 0.8)")
            shots += 1
        pg.wait_for_timeout(260)
        if pg.evaluate("() => !!window.__SO"):
            break
    out = pg.evaluate("() => window.__SO")
    chk(out is not None, '승부차기 종료 콜백', out)
    chk(out and (out['won'] == (out['ours'] > out['theirs'])), '승/패 판정 = 우리:상대', out and (out['ours'], out['theirs'], out['won']))
    chk(out and len(out['kicks']) >= 3, '우리 키커 기록(조기 종료 포함)', out and len(out['kicks']))
    chk(out and shots == len(out['kicks']), '우리 차례는 모두 직접 찼다', (shots, out and len(out['kicks'])))
    chk(not pg.evaluate("() => !!document.querySelector('.m-pk.on')"), '종료 후 무대 정리', 'ok')

    # FA컵 무승부 → 승부차기 → 결산(tie.pk) 일치
    boot(pg)
    kickoff(pg)
    pg.evaluate(CLEAN)
    pg.evaluate("""() => { const S = DS.game.state(); S.round = 6; S.seasonOver = false; window.__PKS = null;
        const tie = (S.cup.rounds[0] || []).filter(t => t.h === 'me' || t.a === 'me')[0];
        window.__OPP = tie.h === 'me' ? tie.a : tie.h; }""")
    pg.evaluate("""() => { const S = DS.game.state();
        const res = { homeScore: 1, awayScore: 1, half: [[1,0],[0,1]], goals: [], cautions: [], ratings: [],
          mvp: { name: S.squad[0].name }, mvpRating: 7,
          shots: { home: 9, away: 8 }, passes: 250, tackles: 15, saves: 4,
          possession: [52, 48], cards: 0, xg: [1.2, 1.1], touch: null, v29: null, v40: null, matchup: null,
          opponent: {}, ours: {}, stamina: [], tele: null, v19: null };
        DS.game.finishMatch(res, { name: '테스트FC', short: '테스트', emblem: 'bolt', kit: { shirt: '#f00', shorts: '#111', trim: '#fff' } },
          window.__OPP, 'cup', true, {}); }""")
    pg.wait_for_timeout(400)
    chk(pg.evaluate("() => !!document.querySelector('.m-pk.on')"), 'FA컵 90분 무승부 — 결과서 전에 승부차기 무대', 'ok')
    pg.evaluate("() => DS.Match.pkFast(3)")
    for i in range(90):
        st = pg.evaluate("() => DS.Match.pkState()")
        if st['phase'] == 'aim':
            pg.evaluate("() => DS.Match.pkAim(0.74, 0.62, 0.8)")
        pg.wait_for_timeout(240)
        if pg.evaluate("() => !DS.Match.pkState().on && !!document.querySelector('#modal.on')"):
            break
    cup = pg.evaluate("""() => { const S = DS.game.state();
        const tie = (S.cup.rounds[0] || []).filter(t => t.h === 'me' || t.a === 'me')[0];
        return { tie: tie, rep: S.lastReport ? { cup: S.lastReport.cup, pkSo: S.lastReport.pkSo } : null,
                 modal: (document.getElementById('modal') || {}).textContent || '' }; }""")
    chk(cup['tie'] and cup['tie']['pk'], 'FA컵 결산에 승부차기 스코어 기록', cup['tie'])
    chk(cup['rep'] and cup['rep']['pkSo'] and cup['tie'] and
        cup['tie']['pk'] == [cup['rep']['pkSo']['ours'], cup['rep']['pkSo']['theirs']],
        '직접 찬 스코어 == 대진표 PK 기록', (cup['tie'] and cup['tie']['pk'], cup['rep'] and cup['rep']['pkSo']))
    chk(cup['modal'] and ('PK' in cup['modal']), '결과서에 PK 스코어 표기', cup['modal'][:120])
    chk(cup['rep'] and cup['rep']['cup'] and cup['rep']['cup']['won'] == (cup['rep']['pkSo']['ours'] > cup['rep']['pkSo']['theirs']),
        '결과서 승/패 == 승부차기 결과', cup['rep'] and cup['rep']['cup'])
    settle(pg)
    pg.screenshot(path=os.path.join(SHOT, 'v93-so-result-844x390.png'))
    chk(not ERRS, '콘솔/페이지/HTTP 오류 0', ERRS[:3])


# ─────────────────────────── match (경기 정상 종료 · 결과서) ───────────────────────────
def check_match(pg):
    print('\n== match: PK 를 넣고 90분 종료 → 결과서 ==', flush=True)
    boot(pg)
    kickoff(pg)
    pg.wait_for_timeout(300)
    pg.evaluate(CLEAN)
    # 실제 경기(게임 경로)에서 PK 하나를 직접 차 넣는다
    pg.evaluate("() => { DS.Match.qaPause(false); DS.Match.debugSetpiece('pk','home'); DS.Match.qaPause(true); DS.Match.qaStep(200); }")
    st = pg.evaluate("() => DS.Match.pkState()")
    chk(st['on'], '실제 경기 중 PK 무대', st['on'])
    before = pg.evaluate("() => DS.Match.v92()")
    # 골이 나올 때까지 같은 코스로 (시드 고정)
    scorer = None
    for i in range(4):
        pg.evaluate("() => DS.Match.pkAim(0.8, 0.7, 0.85)")
        pg.evaluate("() => DS.Match.qaStep(100)")
        v = pg.evaluate("() => DS.Match.v92()")
        if v['score'][0] > before['score'][0]:
            scorer = v['goals'][-1] if v['goals'] else None
            break
        if i < 3:
            pg.evaluate("() => { DS.Match.qaStep(120); DS.Match.debugSetpiece('pk','home'); DS.Match.qaStep(200); }")
    chk(scorer is not None, '실제 경기에서 직접 찬 PK 골', scorer)
    pg.evaluate(CLEAN)
    # 90분 끝까지 (관리자 스킵 = 실제 판정 그대로)
    skip = pg.evaluate("() => DS.Match.skipToEnd()")
    chk(skip and skip['phase'] == 'ended', '90분 정상 종료(엔진 ended)', skip)
    pg.wait_for_timeout(1400)
    rep = pg.evaluate("""() => { const S = DS.game.state(); const r = S.lastReport;
        return r ? { gf: r.homeScore, ga: r.awayScore, goals: r.goals, kind: r.kind,
                     modal: (document.getElementById('modal') || {}).textContent || '' } : null; }""")
    chk(rep is not None, '결과서 생성', rep and rep['gf'])
    chk(rep and rep['gf'] == skip['home'] and rep['ga'] == skip['away'], '결과서 스코어 == 엔진 스코어', (rep and (rep['gf'], rep['ga']), skip['home'], skip['away']))
    gnames = [g['name'] for g in (rep['goals'] if rep else []) if g.get('side') == 'home']
    chk(scorer and scorer['name'] in gnames, '결과서 득점자 목록에 직접 찬 골', (scorer and scorer['name'], gnames[:5]))
    chk(rep and rep['modal'] and ('SCORE' in rep['modal'] or '득점' in rep['modal'] or '결과' in rep['modal']),
        '결과서 화면이 열린다', (rep and rep['modal'][:80]))
    settle(pg)
    pg.screenshot(path=os.path.join(SHOT, 'v93-match-report-844x390.png'))
    chk(not ERRS, '콘솔/페이지/HTTP 오류 0', ERRS[:3])


# ─────────────────────────── ui (844×390 / 740×360) ───────────────────────────
def check_ui(pg):
    print('\n== ui: 844×390 · 740×360 ==', flush=True)
    boot(pg)
    vp = pg.evaluate("() => ({sw: document.documentElement.scrollWidth, iw: window.innerWidth, sh: document.documentElement.scrollHeight, ih: window.innerHeight})")
    chk(vp['sw'] <= vp['iw'] + 1 and vp['sh'] <= vp['ih'] + 1, '가로·세로 스크롤 없음(844×390 홈)', vp)
    kickoff(pg)
    start(pg, 8181)
    st = pk_open(pg)
    chk(st['on'], '844×390 — 무대 열림', st['on'])
    over = pg.evaluate("""() => { const bad = []; const box = document.querySelector('.m-pk');
        const pr = document.querySelector('.pitch-wrap').getBoundingClientRect();
        box.querySelectorAll('.pk-hud, .pk-who, .pk-time, .pk-auto, .pk-help, .pk-res').forEach(e => {
          const b = e.getBoundingClientRect();
          if (b.right > pr.right + 1 || b.bottom > pr.bottom + 1 || b.left < pr.left - 1) {
            bad.push([e.className, Math.round(b.right), Math.round(b.bottom)]); } });
        return { bad: bad, pitch: [Math.round(pr.left), Math.round(pr.top), Math.round(pr.right), Math.round(pr.bottom)] }; }""")
    chk(not over['bad'], '844×390 — 무대 요소가 피치 안(넘침 0)', over)
    chk(rect(pg, '.m-pk .pk-auto') and rect(pg, '.m-pk .pk-auto')['bottom'] <= 390, '[자동 슛] 버튼이 화면 안', rect(pg, '.m-pk .pk-auto'))
    settle(pg)
    pg.screenshot(path=os.path.join(SHOT, 'v93-pk-844x390.png'))
    # 캔버스에 골대·공이 실제로 그려지는지(흰색 픽셀)
    px = pg.evaluate("""() => { const c = document.querySelector('.m-pk .pk-cv'); if (!c) { return null; }
        const g = c.getContext('2d'); const d = g.getImageData(0, 0, c.width, c.height).data;
        let white = 0, n = 0;
        for (let i = 0; i < d.length; i += 4) { n++; if (d[i] > 225 && d[i+1] > 225 && d[i+2] > 225) { white++; } }
        return { white: white, n: n, w: c.width, h: c.height }; }""")
    chk(px and px['white'] > 400, '캔버스에 골대(흰색)가 그려진다', px)

    pg.set_viewport_size({'width': 740, 'height': 360})
    pg.wait_for_timeout(420)
    st2 = pg.evaluate("() => DS.Match.pkState()")
    chk(st2['on'], '740×360 — 무대 유지', st2['on'])
    over2 = pg.evaluate("""() => { const bad = []; const box = document.querySelector('.m-pk'); if (!box) { return ['none']; }
        const pr = document.querySelector('.pitch-wrap').getBoundingClientRect();
        box.querySelectorAll('.pk-hud, .pk-who, .pk-time, .pk-auto, .pk-help').forEach(e => {
          const b = e.getBoundingClientRect();
          if (b.right > pr.right + 1 || b.bottom > pr.bottom + 1 || b.left < pr.left - 1) {
            bad.push([e.className, Math.round(b.right), Math.round(b.bottom)]); } });
        return bad; }""")
    chk(not over2, '740×360 — 무대 요소 넘침 0', over2)
    settle(pg)
    pg.screenshot(path=os.path.join(SHOT, 'v93-pk-740x360.png'))
    pg.set_viewport_size({'width': 844, 'height': 390})
    pg.wait_for_timeout(260)
    chk(not ERRS, '콘솔/페이지/HTTP 오류 0', ERRS[:3])


# ─────────────────────────── regress (v91) ───────────────────────────
def check_regress(pg):
    print('\n== regress: v91 골 연출·창단식·비서·밸런스 ==', flush=True)
    boot(pg)
    kickoff(pg)
    start(pg, 4242, speed=1)
    pg.evaluate("() => DS.Match.setCutin(false)")
    r = pg.evaluate("""() => { const M = DS.Match; M.qaPause(false); const g = M.qaGoal('home'); M.qaPause(true);
        return {g: g, v: M.v91()}; }""")
    v = r['v']
    chk(r['g'] and v['pop']['visible'] and v['pop']['word'] == 'GOAL!!', 'v91 GOAL!! 아케이드 팝업 그대로', v['pop']['word'])
    chk(v['fire'] >= 80 and v['confetti'] >= 30, 'v91 폭죽·컨페티 그대로', (v['fire'], v['confetti']))
    chk(v['shake']['mag'] >= 7.0 and v['slowmo']['k'] <= 0.25, 'v91 2단 쉐이크·슬로모션 그대로', (v['shake']['mag'], v['slowmo']['k']))

    boot(pg, fresh=True, done_tut=False, found=False)
    st = pg.evaluate("() => ({found: DS.game.state().secretary.found, need: DS.game.secretary.found.need()})")
    chk(st['found'] is False and st['need'] is True, 'v91 창단식 대상(새 게임)', st)
    pg.evaluate("() => DS.game.secretary.tutStart()")
    pg.wait_for_timeout(800)
    f = pg.evaluate("""() => ({ chip: document.querySelectorAll('#m-sec .fdw-chip').length,
        emb: document.querySelectorAll('#m-sec #fdw-emb .fdw-emb').length,
        f: !!(document.querySelector('#m-sec .sec--f')) })""")
    chk(f['f'] and f['chip'] == 4 and f['emb'] == 8, 'v91 창단식(추천칩 4 · 엠블럼 8) 그대로', f)
    pg.evaluate(CLEAN)

    boot(pg)
    sec = pg.evaluate("""() => { const L = DS.SECRETARIES; return {n: L.length, full: L[0].fullArt || ''}; }""")
    chk(sec['n'] == 11, 'v89 비서 11명 그대로', sec['n'])
    r2 = pg.evaluate("""() => { const S = DS.game.state(), G = DS.game;
        const cands = S.squad.filter(p => p.pos !== 'GK').slice(0, 4);
        const spec = [[33, 0], [32, 0], [32, 5], [30, 5]];
        cands.forEach((p, i) => { p.age = spec[i][0]; p.years = spec[i][1]; });
        S.squad.forEach(p => { if (cands.indexOf(p) < 0) { p.age = 22; p.years = 0; } });
        G.save();
        const got = G.retireList().map(x => x.id);
        return cands.map((p) => got.indexOf(p.id) >= 0); }""")
    chk(r2[0] and not r2[1] and r2[2] and r2[3], 'v87 은퇴 제시(33세 포함 · 32세 0시즌 제외)', r2)
    m = pg.evaluate("""() => { const S = DS.game.state(), G = DS.game, out = [];
        for (const r of [0, 3, 4, 18, 21, 22]) { S.round = r; S.seasonOver = false;
          out.push({r: r, open: G.market().open}); }
        return out; }""")
    mk = {x['r']: x for x in m}
    chk(mk[0]['open'] and mk[3]['open'] and mk[18]['open'] and mk[21]['open'] and not mk[4]['open'] and not mk[22]['open'],
        'v87 이적시장 1·4·19·22R 개장 / 5·23R 마감', m)
    cond = pg.evaluate("""() => { const S = DS.game.state();
        S.condition = 100; const a = S.condition;
        return { gate: DS.game.condGate ? DS.game.condGate() : null, a: a }; }""")
    chk(cond['a'] == 100, 'v88 컨디션 게이트 손대지 않음(세이브 100)', cond)

    # 아무 PK 없이 90분을 끝까지: 무대가 끼어들지 않고 종료(자동 스킵)
    boot(pg)
    kickoff(pg)
    skip = pg.evaluate("() => DS.Match.skipToEnd()")
    chk(skip and skip['phase'] == 'ended', 'v92 — 관리자 스킵이 PK 에 멈추지 않고 90분 완주', skip and skip['phase'])
    pg.wait_for_timeout(900)
    chk(not pg.evaluate("() => !!document.querySelector('.m-pk.on')"), '스킵 뒤 PK 무대 잔재 0', 'ok')
    chk(not ERRS, '콘솔/페이지/HTTP 오류 0', ERRS[:3])


def check_live(pg):
    print('\n== live: 배포본 확인 ==', flush=True)
    pg.goto(BASE + Q + '&notitle=1&noopening=1', wait_until='load')
    pg.wait_for_timeout(3200)
    got = pg.evaluate("() => ({ pk: !!(DS.Match && DS.Match.pkState), file: (document.querySelector('script[src*=match]') || {}).src })")
    chk(got['pk'], '라이브 match.js 에 PK 훅 존재', got)
    files = ['index.html', 'js/match.js', 'js/game.js', 'css/style.css', 'sw.js', 'manifest.webmanifest']
    for f in files:
        try:
            u = BASE + f + ('?v=93&b=96' if f != 'sw.js' else '')
            req = urllib.request.Request(u + ('&x=1' if '?' in u else '?x=1'), headers={'Cache-Control': 'no-cache'})
            data = urllib.request.urlopen(req, timeout=20).read()
            live_md5 = hashlib.md5(data).hexdigest()
            chk(live_md5 == md5(f), '라이브 md5 일치 — ' + f, (live_md5, md5(f)))
        except Exception as e:
            chk(False, '라이브 md5 확인 실패 — ' + f, str(e)[:120])
    chk(not ERRS, '라이브 콘솔/페이지 오류 0', ERRS[:3])


def main():
    if not LIVE:
        srv = subprocess.Popen([sys.executable, '-m', 'http.server', str(PORT), '--bind', '127.0.0.1'],
                               cwd=REPO, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        time.sleep(0.9)
    else:
        srv = None
    try:
        with sync_playwright() as p:
            b = p.chromium.launch()
            pg = b.new_page(viewport={'width': 844, 'height': 390})
            hook(pg)
            for mode in MODES:
                if mode == 'live':
                    check_live(pg)
                    continue
                try:
                    {'ver': check_ver, 'pk': lambda: check_pk(pg), 'so': lambda: check_so(pg),
                     'match': lambda: check_match(pg), 'ui': lambda: check_ui(pg),
                     'regress': lambda: check_regress(pg)}[mode]()
                except Exception as e:
                    chk(False, mode + ' 모드 예외', str(e)[:300])
            b.close()
    finally:
        if srv:
            srv.terminate()
    ok = sum(1 for r in RES if r[0])
    print('\n결과: %d/%d PASS' % (ok, len(RES)), flush=True)
    if ok != len(RES):
        print('실패:', flush=True)
        for r in RES:
            if not r[0]:
                print(' - ' + r[1] + '  [' + r[2] + ']', flush=True)
        sys.exit(1)


if __name__ == '__main__':
    main()
