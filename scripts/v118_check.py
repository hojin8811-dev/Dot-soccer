#!/usr/bin/env python3
"""v118 검수 — 페널티킥(PK) 무대 그래픽 리뉴얼.

  python3 scripts/v118_check.py              # 로컬(127.0.0.1:9081, 저장소 루트 서빙)
  python3 scripts/v118_check.py live         # 라이브(hojin8811-dev.github.io/Dot-soccer)

확인 항목
  [ver]  버전 문자열 · PK 구현 지점 · 이번에 넣은 연출 훅
  [aim]  정규 경기 PK 무대(조준) — 무대가 피치를 덮고, 배경/골대/키퍼/공이 실제로 그려짐(픽셀 검사)
  [shot] 직접 차기 — 엔진 스코어·슈팅·xG 가 계획과 일치(확률·판정 무변경 확인)
  [so]   승부차기 무대 — 조준/비행/골(그물 출렁임·폭죽·관중 점프·흔들림)/선방(스파크)
  [ui]   뷰포트 4종(844×390 · 740×360 · 960×450 · 390×844) — 캔버스가 피치에 맞고 HUD 겹침 0
  [misc] 콘솔 오류 0 · HTTP 4xx 0 · 경기 정상 진행
캡처: browser/v118/  (저장소에 커밋하지 않는다)
"""
import os, sys, re, json, functools, http.server, socketserver, threading

os.environ.setdefault('PLAYWRIGHT_BROWSERS_PATH', '/workspace/.cache/ms-playwright')
os.environ.setdefault('LD_LIBRARY_PATH',
                      '/workspace/.libs-chromium:/workspace/.chromedeps/root/usr/lib/x86_64-linux-gnu')
from playwright.sync_api import sync_playwright  # noqa: E402

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
LIVE = (len(sys.argv) > 1 and sys.argv[1] == 'live')
PORT = int(os.environ.get('DS_PORT', '9081'))
SHOTS = os.path.join(REPO, 'browser', 'v118')
os.makedirs(SHOTS, exist_ok=True)
Q = '?v=118&b=133&notitle=1&noopening=1'
BASE = 'https://hojin8811-dev.github.io/Dot-soccer/' if LIVE else 'http://127.0.0.1:%d/' % PORT
RES, ERRS = [], []

if not LIVE:
    socketserver.TCPServer.allow_reuse_address = True
    _srv = socketserver.TCPServer(('127.0.0.1', PORT), functools.partial(
        http.server.SimpleHTTPRequestHandler, directory=REPO))
    threading.Thread(target=_srv.serve_forever, daemon=True).start()


def ck(ok, name, detail=''):
    RES.append((name, bool(ok), str(detail)))
    print(('PASS ' if ok else 'FAIL ') + str(name) + (('  [' + str(detail)[:300] + ']') if detail != '' else ''), flush=True)


def rd(rel):
    return open(os.path.join(REPO, rel), encoding='utf-8').read()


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


CLEAN = """() => { const m = document.getElementById('m-sec'); if (m) { m.classList.remove('on'); m.innerHTML = ''; m.className = ''; }
  document.body.classList.remove('sec-open');
  document.querySelectorAll('.tut').forEach(e => e.remove());
  const md = document.getElementById('modal'); if (md) { md.classList.remove('on'); md.innerHTML = ''; }
  const t = document.getElementById('toast'); if (t) { t.classList.remove('on'); t.textContent = ''; } }"""

BUILD = r"""
(a) => {
  const hf = DS.FORMATIONS[a.hform] || DS.FORMATIONS['4-4-2'];
  const af = DS.FORMATIONS[a.aform] || DS.FORMATIONS['4-3-3'];
  function mk(pos, idx, tag) {
    const p = DS.makePlayer({ pos: pos, s: 6, t: 6, p: 6, pot: 90, rarity: 'dong',
      trait: 'diligent', lock: 'fight', age: 25, tenure: 2, number: idx + 1, name: tag + '-' + (idx + 1) });
    p.role = DS.pickRoleFor(p); p.pic = (idx * 7 + 3) % 500 + 1; return p;
  }
  const home = [], awayP = [];
  for (let i = 0; i < 11; i++) {
    const s = hf.slots[i], t = af.slots[i];
    home.push({ player: mk(s.pos, i, 'H'), role: s.role, pos: s.pos, x: s.x, y: s.y });
    awayP.push(mk(t.pos, i, 'A'));
  }
  window.__B = {
    homeName: '호진 FC', awayName: '오창 유나이티드', homeShort: '호진', awayShort: '오창',
    homeKit: { shirt: '#2f8dff', shorts: '#123a6b', trim: '#ffffff' },
    awayKit: { shirt: '#ff4b4b', shorts: '#5a1414', trim: '#ffffff' },
    homeEmblem: 1, awayEmblem: 2,
    lineup: home, bench: [], homeFormation: a.hform, awayPlayers: awayP, awayFormation: a.aform,
    homeTacticStyle: 'balanced', awayTacticStyle: 'balanced', homePower: 62, awayPower: 62,
    tactics: 'balanced', condition: 80, morale: 66,
    ctac: { line: 50, press: 50, wide: 50 }, deck: [], managerFx: {}, roles: {}, kind: 'league'
  };
  return true;
}
"""


def boot(pg, w=844, h=390, portrait_qa=False):
    pg.set_viewport_size({'width': w, 'height': h})
    pg.goto(BASE + Q, wait_until='load')
    pg.wait_for_timeout(1700 if not LIVE else 2800)
    pg.evaluate("""() => { localStorage.clear(); DS.game.defaultState();
        const S = DS.game.state();
        S.tut = { done: true, step: 0, runs: 1 }; S.guide = { done: {}, open: false, hidden: true };
        S.secretary.tut.done = true; S.secretary.found = true;
        DS.game.save(); DS.game.renderAll(); DS.game.closeModal(); }""")
    pg.evaluate(CLEAN)
    pg.wait_for_timeout(260)
    if portrait_qa:
        pg.evaluate("() => document.body.classList.remove('rot')")
        pg.wait_for_timeout(200)


def start_match(pg):
    if pg.evaluate("() => !DS.Match.running"):
        pg.evaluate("() => document.querySelector('[data-act=kickoff]').click()")
        pg.wait_for_timeout(2600)
    pg.evaluate(CLEAN)
    pg.evaluate(BUILD, {'hform': '4-4-2', 'aform': '4-3-3'})
    pg.evaluate("""() => { const M = DS.Match; if (M.running) { M.stop(); }
        M.start(Object.assign({}, window.__B)); M.speed = 1; M.qaPause(true);
        M.qaV82Fix(true); M.qaV81(true); M.qaV82(true); M.qaStep(60); }""")
    pg.wait_for_timeout(220)
    pg.evaluate(CLEAN)


def pk_match(pg):
    return pg.evaluate("""() => { const M = DS.Match; M.qaPause(false); M.debugSetpiece('pk','home'); M.qaPause(true);
        M.qaStep(200); return M.pkState(); }""")


def settle(pg, ms=180):
    try:
        pg.evaluate("() => new Promise(r => requestAnimationFrame(() => requestAnimationFrame(() => setTimeout(r, 40))))")
    except Exception:
        pass
    pg.wait_for_timeout(100)
    try:
        pg.screenshot(path=os.path.join(REPO, '.qa', '_warm.png'))
    except Exception:
        pass
    pg.wait_for_timeout(ms)


def snap(pg, name):
    settle(pg, 90)
    p = os.path.join(SHOTS, name)
    pg.screenshot(path=p)
    print('  shot', os.path.basename(p), flush=True)
    return p


def rect(pg, sel):
    return pg.evaluate("""(s) => { const e = document.querySelector(s); if (!e) { return null; }
        const r = e.getBoundingClientRect();
        return {x: Math.round(r.x), y: Math.round(r.y), w: Math.round(r.width), h: Math.round(r.height),
                bottom: Math.round(r.bottom), right: Math.round(r.right)}; }""", sel)


# ── 무대 픽셀 통계: 영역별 색 분산으로 '실제로 그려졌는지' 확인 ──
PIX = """(sel) => {
  const cv = document.querySelector(sel);
  if (!cv) { return null; }
  const g = cv.getContext('2d');
  const w = cv.width, h = cv.height;
  const out = {};
  const zones = {
    sky:    [0, 0, w, Math.round(h * 0.10)],
    stands: [0, Math.round(h * 0.12), w, Math.round(h * 0.18)],
    ads:    [0, Math.round(h * 0.60), w, Math.round(h * 0.02)],
    grass:  [0, Math.round(h * 0.76), w, Math.round(h * 0.20)],
    goal:   [Math.round(w * 0.30), Math.round(h * 0.30), Math.round(w * 0.40), Math.round(h * 0.30)]
  };
  for (const k in zones) {
    const z = zones[k];
    const d = g.getImageData(z[0], z[1], Math.max(1, z[2]), Math.max(1, z[3])).data;
    let n = 0, sr = 0, sg = 0, sb = 0, colors = {};
    for (let i = 0; i < d.length; i += 4 * 13) {
      sr += d[i]; sg += d[i + 1]; sb += d[i + 2]; n++;
      const key = (d[i] >> 4) + ',' + (d[i + 1] >> 4) + ',' + (d[i + 2] >> 4);
      colors[key] = 1;
    }
    out[k] = { r: Math.round(sr / n), g: Math.round(sg / n), b: Math.round(sb / n), uniq: Object.keys(colors).length };
  }
  return out;
}"""


# ── [ver] ──────────────────────────────────────────────────
def check_ver():
    print('\n== ver: 버전 문자열 · PK 연출 구현 지점 ==', flush=True)
    ih, sw, mf, mt, cs, i18 = rd('index.html'), rd('sw.js'), rd('manifest.webmanifest'), rd('js/match.js'), rd('css/style.css'), rd('js/i18n.js')
    ck(ih.count('v=118&b=133') >= 10, 'index.html 캐시 버스터 v=118&b=133', ih.count('v=118&b=133'))
    ck('v=117&b=132' not in ih and 'v=117&b=132' not in sw and 'v=117&b=132' not in mf,
        'v=117&b=132 잔재 0', (ih.count('v=117&b=132'), sw.count('v=117&b=132'), mf.count('v=117&b=132')))
    ck("CACHE = 'dot-soccer-v118-20261208-1'" in sw, 'sw 캐시 이름 v118', re.findall(r'dot-soccer-v[\w-]+', sw)[:1])
    ck('index.html?v=118&b=133' in mf, 'manifest start_url v118', re.findall(r'index\.html\?[^"]+', mf)[:1])
    ck('v118' in ih.split('<title>')[1][:90], 'title 에 v118', ih.split('<title>')[1][:90])
    ck('페널티킥' in ih.split('<title>')[1][:160], 'title 에 PK 무대 리뉴얼', ih.split('<title>')[1][:120])
    ck('v118' in i18 and 'TITLES' in i18, 'i18n TITLES v118', re.findall(r"ko: '[^']{0,40}", i18)[:1])
    for k in ['function pkShotPlan', 'function pkBeginMatch', 'function pkStartShot', 'M.pkState', 'M.pkAim',
              'M.pkGeom', 'PK_TIME = 10']:
        ck(k in mt, 'match.js 기존 PK 구현 유지: ' + k, mt.count(k))
    for k in ['function pkDrawNight', 'function pkDrawStands', 'function pkDrawAdBoards', 'function pkDrawPitch',
              'function pkDrawMarkings', 'function pkDrawGoal', 'function pkDrawKeeper', 'function pkDrawBall',
              'function pkDrawPreview', 'function pkDrawFx', 'function pkFxTick', 'function pkImpact',
              'function pkDrawJumpers', 'function pkDrawGoalCached', 'function pkBgBuild']:
        ck(k in mt, 'match.js v118 연출: ' + k, mt.count(k))
    ck('rip' in mt and 'PK.fx' in mt, '그물 출렁임 상태(PK.fx.rip)', mt.count('rip'))
    ck('var gw = Math.min(w * 0.64, h * 1.90)' in mt and 'var gy = h * 0.685' in mt,
        '골문 기하(관중석 자리 확보) v118 값', 'ok')
    for k in ['.m-pk .pk-cv', '.m-pk .pk-auto', '.m-pk .pk-so', '.m-pk .pk-res.goal']:
        ck(k in cs, 'style.css PK 스타일 유지: ' + k, cs.count(k))
    # 엔진 손대지 않았는지 — 확률·xG 상수 그대로
    ck('var spread = (0.085 + 0.15 * power) * (1.20 - 0.55 * q) * PK_SPREAD_K;' in mt,
        '조준 오차 모델 무변경', 'ok')
    ck('var pStay = clamp(0.30 + read * 0.30, 0.28, 0.48);' in mt and
       'var pRead = clamp(0.46 + read * 0.55, 0.44, 0.74);' in mt, '세이브 확률 모델 무변경', 'ok')
    ck('xg = clamp(1 - pSave, 0.04, 0.93);' in mt, 'xG 식 무변경', 'ok')


# ── [aim] 정규 경기 PK 무대 ────────────────────────────────
def check_aim(pg, w=844, h=390, tag='844x390', portrait=False):
    print('\n== aim: 정규 경기 PK 무대 (%s) ==' % tag, flush=True)
    boot(pg, w, h, portrait_qa=portrait)
    start_match(pg)
    st = pk_match(pg)
    ck(st['on'] and st['mode'] == 'match' and st['phase'] == 'aim',
        tag + ' PK 무대 열림(조준)', (st['on'], st['mode'], st['phase']))
    pg.wait_for_timeout(320)          # pkIn 애니메이션(scale 1.02)이 끝난 뒤 측정
    g = pg.evaluate("() => DS.Match.pkGeom()")
    pitch = rect(pg, '.pitch-wrap')
    stage = rect(pg, '.m-pk')
    ck(stage and pitch and abs(stage['w'] - pitch['w']) <= 2 and abs(stage['h'] - pitch['h']) <= 2,
        tag + ' 무대가 피치를 정확히 덮는다', (stage, pitch))
    ck(g['barY'] > 0 and g['barY'] < g['gy'] and g['gy'] < g['ball']['y'] < g['h'],
        tag + ' 골대/골라인/공 세로 순서 정상', (round(g['barY'], 1), round(g['gy'], 1), round(g['ball']['y'], 1)))
    ck(g['barY'] >= g['h'] * 0.20, tag + ' 크로스바 위 관중석 자리 확보(>=20%)', round(g['barY'] / g['h'], 3))
    ck(g['gw'] <= g['w'] + 0.5 and g['cx'] - g['gw'] / 2 > 0 and g['cx'] + g['gw'] / 2 < g['w'],
        tag + ' 골문이 화면 안에 들어온다', (round(g['gw'], 1), round(g['w'], 1)))
    settle(pg, 140)
    px = pg.evaluate(PIX, '.pk-cv')
    ck(px and px['stands'] and px['stands']['uniq'] >= 8 and px['stands']['g'] > px['stands']['r'],
        tag + ' 관중석이 그려졌다(어두운 초록 + 다양한 점)', px and px['stands'])
    ck(px and px['grass'] and px['grass']['uniq'] >= 4 and px['grass']['g'] > px['grass']['r'] + 10,
        tag + ' 잔디가 그려졌다', px and px['grass'])
    ck(px and px['goal'] and px['goal']['uniq'] >= 6, tag + ' 골문 안(그물)이 그려졌다', px and px['goal'])
    ck(px and px['sky'] and px['sky']['b'] >= px['sky']['r'], tag + ' 상단 야간 하늘/지붕 톤', px and px['sky'])
    snap(pg, 'v118-pk-aim-%s%s.png' % (tag, '-portrait' if portrait else ''))
    # 드래그 중(파워·궤적)
    cv = stage
    gg = pg.evaluate("() => DS.Match.pkGeom()")
    bx = cv['x'] + gg['ball']['x']
    by = cv['y'] + gg['ball']['y']
    tx = cv['x'] + gg['cx'] - gg['innerW'] * 0.34
    ty = cv['y'] + gg['gy'] - gg['innerH'] * 0.70
    pg.mouse.move(bx, by); pg.mouse.down(); pg.mouse.move(tx, ty, steps=8)
    pg.wait_for_timeout(80)
    drag = pg.evaluate("() => ({aim: DS.Match.pkState().aim, power: DS.Match.pkState().power})")
    ck(drag['power'] > 0.4 and drag['aim']['x'] < -0.2, tag + ' 드래그 → 조준점·파워 갱신', drag)
    snap(pg, 'v118-pk-drag-%s%s.png' % (tag, '-portrait' if portrait else ''))
    pg.mouse.up()
    pg.wait_for_timeout(140)
    after = pg.evaluate("() => DS.Match.pkState()")
    ck(not after['on'], tag + ' 드래그 후 슛 — 무대가 닫히고 엔진 슛 실행', after['on'])
    pg.evaluate("() => DS.Match.qaStep(90)")
    pg.evaluate("() => DS.Match.pkClose(true)")
    return True


# ── [shot] 직접 차기 — 엔진 데이터 일치(판정 무변경) ──────────
def check_shot(pg):
    print('\n== shot: 직접 차기 → 엔진 결과 일치 ==', flush=True)
    boot(pg)
    start_match(pg)
    st = pk_match(pg)
    ck(st['on'], '무대 열림', st['on'])
    pg.evaluate("() => DS.Match.pkSpread(0)")
    res = pg.evaluate("""() => { const p = DS.Match.pkAim(0.72, 0.55, 0.9);
        return { ok: p, plan: DS.Match.pkState().plan, v: DS.Match.v92() }; }""")
    pg.evaluate("() => DS.Match.qaStep(120)")
    v1 = pg.evaluate("() => DS.Match.v92()")
    pl = res['plan']
    ck(res['ok'] and pl, '직접 차기 실행 · 계획 생성', pl)
    ck(v1['shots']['home'] == res['v']['shots']['home'] + 1, '엔진 슈팅 수 +1',
       (res['v']['shots']['home'], v1['shots']['home']))
    ck(abs(v1['xg'][0] - (res['v']['xg'][0] + (pl['xg'] if pl else 0))) < 0.03,
        '엔진 누적 xG == 이전 + 계획 xG', (v1['xg'][0], pl and pl['xg']))
    if pl and pl['goal']:
        ck(v1['score'][0] == res['v']['score'][0] + 1, '골 — 스코어 +1', (res['v']['score'], v1['score']))
    else:
        ck(v1['score'][0] == res['v']['score'][0], '선방/실패 — 스코어 변화 없음', (res['v']['score'], v1['score']))
    smp = pg.evaluate("""() => [DS.Match.pkSample(0.58, 0.32, 0.74, 400), DS.Match.pkSample(0.82, 0.62, 0.8, 400)]""")
    ck(0.50 <= smp[0]['rate'] <= 0.90, '기본 조준 기대 득점률 0.50~0.90(밸런스 유지)', smp[0])
    ck(smp[1]['rate'] > smp[0]['rate'], '코너 조준이 중앙보다 득점률 높다', (smp[1]['rate'], smp[0]['rate']))
    pg.evaluate("() => DS.Match.pkSpread(1)")
    pg.evaluate("() => { DS.Match.pkClose(true); }")


# ── [so] 승부차기 — 조준/비행/골/선방 ────────────────────────
def open_so(pg):
    pg.evaluate("""() => { DS.Match.pkSpread(0.0); DS.Match.pkFast(0.10); return DS.Match.pkShootout({
        kickers: [{name:'강태양',pk:7},{name:'윤서준',pk:6},{name:'박도현',pk:6},{name:'한지우',pk:5},{name:'임시우',pk:5}],
        ourShort: '호진', oppShort: '오창', oppRate: 0.7 }); }""")
    pg.wait_for_timeout(320)


def check_so(pg):
    print('\n== so: 승부차기 무대 — 조준/비행/골/선방 ==', flush=True)
    boot(pg)
    start_match(pg)
    open_so(pg)
    st = pg.evaluate("() => DS.Match.pkState()")
    ck(st['on'] and st['mode'] == 'so', '승부차기 무대 열림', (st['on'], st['mode']))
    snap(pg, 'v118-pk-so-aim-844x390.png')
    # 골 — 그물 출렁임 · 폭죽 · 관중 점프 · 흔들림 (골이 나올 때까지 코스를 바꿔 찬다)
    plan = None
    for gx, gy, pw in [(-0.86, 0.30, 0.95), (0.86, 0.30, 0.95), (-0.86, 0.55, 0.95), (0.86, 0.55, 0.95),
                       (-0.70, 0.45, 0.9), (0.70, 0.45, 0.9), (-0.60, 0.20, 0.6), (0.60, 0.20, 0.6)]:
        if pg.evaluate("() => DS.Match.pkState().phase") != 'aim':
            pg.evaluate("() => DS.Match.pkFast(12)")
            for _ in range(90):
                if pg.evaluate("() => DS.Match.pkState().phase") == 'aim' or not pg.evaluate("() => DS.Match.pkState().on"):
                    break
                pg.wait_for_timeout(80)
            pg.evaluate("() => DS.Match.pkFast(0.10)")
            if not pg.evaluate("() => DS.Match.pkState().on"):
                open_so(pg)
            continue
        plan = pg.evaluate("""([a,b,c]) => { DS.Match.pkAim(a,b,c); return DS.Match.pkState().plan; }""", [gx, gy, pw])
        if plan and plan['goal']:
            break
        pg.evaluate("() => DS.Match.pkFast(12)")
        for _ in range(90):
            if pg.evaluate("() => DS.Match.pkState().phase") == 'aim' or not pg.evaluate("() => DS.Match.pkState().on"):
                break
            pg.wait_for_timeout(80)
        pg.evaluate("() => DS.Match.pkFast(0.10)")
    ck(plan and plan['goal'], '코너 조준 → 골 계획', plan)
    for _ in range(140):
        sh = pg.evaluate("() => DS.Match.pkState().shot")
        if sh and sh['t'] >= sh['dur'] * 0.40:
            break
        pg.wait_for_timeout(90)
    snap(pg, 'v118-pk-goal-flight-844x390.png')
    for _ in range(160):
        s2 = pg.evaluate("() => DS.Match.pkState()")
        if s2['phase'] != 'shot':
            break
        pg.wait_for_timeout(90)
    fx = pg.evaluate("() => DS.Match.pkState().fx")
    ck(fx and fx['rip'] and fx['rip']['on'] and fx['rip']['amp'] >= 0.99, '골 — 그물 출렁임 켜짐(rip on)',
       fx and fx['rip'])
    ck(fx and fx['parts'] >= 20, '골 — 폭죽 파티클 생성', fx and fx['parts'])
    ck(fx and fx['crowd'] > 0.3, '골 — 관중 점프', fx and fx['crowd'])
    ck(fx and 0 < fx['shake'] <= 1.01, '골 — 카메라 흔들림', fx and fx['shake'])
    snap(pg, 'v118-pk-goal-ripple-844x390.png')
    pg.wait_for_timeout(600)
    snap(pg, 'v118-pk-goal-res-844x390.png')
    # 선방 — 스파크 · 그물은 출렁이지 않는다
    pg.evaluate("() => DS.Match.pkFast(12)")
    for _ in range(90):
        if pg.evaluate("() => DS.Match.pkState().phase") == 'aim':
            break
        pg.wait_for_timeout(80)
    pg.evaluate("() => DS.Match.pkFast(0.10)")
    got = None
    tries = [(0.0, 0.06, 0.30), (0.10, 0.05, 0.28), (-0.12, 0.08, 0.30), (0.20, 0.12, 0.35),
             (0.0, 0.20, 0.30), (-0.20, 0.15, 0.30), (0.35, 0.06, 0.30), (-0.35, 0.06, 0.30),
             (0.0, 0.35, 0.30), (0.25, 0.30, 0.30), (-0.25, 0.30, 0.30), (0.05, 0.12, 0.35),
             (0.0, 0.02, 0.25), (0.0, 0.45, 0.30), (0.4, 0.2, 0.3), (-0.4, 0.2, 0.3)]
    for gx, gy, pw in tries:
        # 우리 차례(aim)가 될 때까지 기다린다 — 후보를 낭비하지 않는다
        ok_aim = False
        for _ in range(200):
            ph = pg.evaluate("() => DS.Match.pkState()")
            if not ph['on']:
                open_so(pg)
                continue
            if ph['phase'] == 'aim':
                ok_aim = True
                break
            pg.wait_for_timeout(90)
        if not ok_aim:
            open_so(pg)
            continue
        pl = pg.evaluate("([a,b,c]) => { DS.Match.pkAim(a,b,c); return DS.Match.pkState().plan; }", [gx, gy, pw])
        if pl and pl['saved']:
            got = pl
            break
        pg.evaluate("() => DS.Match.pkFast(12)")
        pg.wait_for_timeout(200)
        pg.evaluate("() => DS.Match.pkFast(0.10)")
    if got:
        for _ in range(220):
            s3 = pg.evaluate("() => DS.Match.pkState()")
            if s3['phase'] != 'shot':
                break
            pg.wait_for_timeout(90)
        fx2 = pg.evaluate("() => DS.Match.pkState().fx")
        ck(fx2 and fx2['parts'] > 0, '선방 — 펀칭 스파크', fx2 and fx2['parts'])
        ck(fx2 and (not fx2['rip'] or not fx2['rip']['on']), '선방 — 그물은 출렁이지 않는다', fx2 and fx2['rip'])
        snap(pg, 'v118-pk-save-844x390.png')
    else:
        ck(False, '선방 장면 재현 실패(참고)', tries)
    pg.evaluate("() => { DS.Match.pkFast(1); DS.Match.pkClose(true); }")


# ── [ui] 뷰포트 매트릭스 ────────────────────────────────────
def check_ui(p, w, h, portrait=False):
    tag = '%dx%d' % (w, h)
    print('\n== ui: %s ==' % tag, flush=True)
    b = p.chromium.launch()
    pg = b.new_page(viewport={'width': w, 'height': h}, device_scale_factor=2)
    hook(pg)
    boot(pg, w, h, portrait_qa=portrait)
    start_match(pg)
    st = pk_match(pg)
    ck(st['on'], tag + ' PK 무대 열림', st['on'])
    pg.wait_for_timeout(320)
    stage = rect(pg, '.m-pk')
    pitch = rect(pg, '.pitch-wrap')
    ck(stage and pitch and abs(stage['w'] - pitch['w']) <= 2 and abs(stage['h'] - pitch['h']) <= 2,
        tag + ' 무대 = 피치 크기', (stage, pitch))
    kids = pg.evaluate("""() => ['pk-who','pk-time','pk-auto','pk-help','pk-res'].map(function (k) {
        const e = document.querySelector('.m-pk .' + k); if (!e) { return null; }
        const r = e.getBoundingClientRect();
        const vis = getComputedStyle(e).display !== 'none' && r.width > 0;
        return { k: k, x: Math.round(r.x), y: Math.round(r.y), r: Math.round(r.right), b: Math.round(r.bottom), vis: vis,
                 inside: r.x >= stageX - 2 && r.right <= stageX + stageW + 2 && r.y >= stageY - 2 && r.bottom <= stageY + stageH + 2 };
      })""".replace('stageX', str(stage['x'])).replace('stageY', str(stage['y'])).replace('stageW', str(stage['w'])).replace('stageH', str(stage['h'])))
    vis = [k for k in kids if k and k['vis']]
    ck(all(k['inside'] for k in vis), tag + ' HUD 요소가 무대 안에 있다', [(k['k'], k['inside']) for k in vis])
    # 겹침 — 표시 중인 요소끼리
    ov = []
    for i in range(len(vis)):
        for j in range(i + 1, len(vis)):
            a, c = vis[i], vis[j]
            if a['k'] in ('pk-res',) or c['k'] in ('pk-res',):
                continue      # 결과 문구는 가운데에 크게 뜨는 연출이라 제외
            if not (a['r'] <= c['x'] + 1 or c['r'] <= a['x'] + 1 or a['b'] <= c['y'] + 1 or c['b'] <= a['y'] + 1):
                ov.append((a['k'], c['k']))
    ck(not ov, tag + ' HUD 겹침 0', ov)
    snap(pg, 'v118-pk-ui-%s.png' % tag)
    b.close()
    return not ERRS


def main():
    with sync_playwright() as p:
        if not LIVE:
            check_ver()
        b = p.chromium.launch()
        pg = b.new_page(viewport={'width': 844, 'height': 390}, device_scale_factor=2)
        hook(pg)
        check_aim(pg, 844, 390, '844x390')
        check_shot(pg)
        check_so(pg)
        # 경기 정상 진행 — PK 무대가 닫힌 뒤에도 엔진이 돈다
        pg.evaluate("() => { DS.Match.qaPause(false); DS.Match.qaStep(120); }")
        st = pg.evaluate("() => ({ run: DS.Match.running, min: DS.Match.qaMinuteOf ? DS.Match.qaMinuteOf() : null })")
        ck(st['run'], '경기 엔진 정상 진행', st)
        ck(not ERRS, '콘솔/페이지/HTTP 오류 0', ERRS[:3])
        b.close()
        check_ui(p, 740, 360)
        check_ui(p, 960, 450)
        check_ui(p, 390, 844, portrait=True)
    ok = sum(1 for r in RES if r[1])
    print('\n' + ('=' * 60))
    print('%d/%d PASS' % (ok, len(RES)))
    if ok != len(RES):
        for n, o, d in RES:
            if not o:
                print('FAIL ' + n + '  [' + d[:200] + ']')
    print('캡처:', SHOTS)


if __name__ == '__main__':
    main()
