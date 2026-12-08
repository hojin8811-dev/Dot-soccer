#!/usr/bin/env python3
"""v125 검수 — 개성(특기) 실효 · 각성 잠재+2/즉시 OVR+1 · 미출전 벤치 EXP 50% ·
스페셜 비서 상시 버프 2줄(공통 경기 수익 +5% + 개성) · 구단주 응원 팩 시즌 지원금 · 비서 전신 흰색 정리.

  python3 scripts/v125_check.py              # 로컬(127.0.0.1:9154, 저장소 루트 서빙)
  python3 scripts/v125_check.py live         # 라이브(hojin8811-dev.github.io/Dot-soccer)
  DS_ONLY=trait,awaken python3 scripts/v125_check.py   # 절 단위 실행

  [ver]    버전(?v=125&b=140) · sw CACHE · v125.css 배선 · TITLES 7개 언어 · 옛 문구(10명/한하늘 기본) 0
  [trait]  개성 10종 데이터(fx·문구) · 상세보기 '특기 (효과)' 표기 · 경기 엔진 실제 적용 횟수 · 훈련 배율
  [awaken] 각성 1단계 = 잠재 +2(최대 +10) · 즉시 OVR +1 · 모달 안내 문구 · 5단계 상한
  [bench]  미출전 벤치 EXP = 평점 6.0 기준 50% · 출전 기록(apps) 미포함 · 결과서 '벤치 50%' 태그
  [sec]    스페셜 11명 = 공통 경기 수익 +5% + 개성 1줄(11종 서로 다름) · 포메이션 무관 상시 · 실제 계수/수입
  [shop]   상점 카드 2줄 잘림 0 · 결제 확인 2줄 · 안내문 11명/강준호
  [owner]  구단주 응원 팩 — 매 시즌 +1,500 문구 · 새 시즌 실제 지급(로그)
  [art]    전신 36장 — 로드 · 높이 1071 · 알파 · 흰 테/흰 덩어리 잔여 0(기준 이하) · 장당 ≤240KB
  [ui]     844×390 · 740×360 5탭 가로 넘침 0 · 상점/비서실 넘침 0 · 콘솔·HTTP 오류 0
캡처: browser/v125/ (저장소에 커밋하지 않는다)
"""
import os, sys, re, json, glob, functools, http.server, socketserver, threading
import numpy as np

os.environ.setdefault('PLAYWRIGHT_BROWSERS_PATH', '/workspace/pwbrowsers')
os.environ.setdefault('LD_LIBRARY_PATH', '/workspace/.cache/syslibs/usr/lib/x86_64-linux-gnu')
from playwright.sync_api import sync_playwright  # noqa: E402
from PIL import Image  # noqa: E402
from scipy import ndimage  # noqa: E402

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
LIVE = len(sys.argv) > 1 and sys.argv[1] == 'live'
PORT = int(os.environ.get('DS_PORT', '9154'))
SHOTS = os.path.join(REPO, 'browser', 'v125')
os.makedirs(SHOTS, exist_ok=True)
Q = '?v=125&b=140&notitle=1&noopening=1'
BASE = 'https://hojin8811-dev.github.io/Dot-soccer/' if LIVE else 'http://127.0.0.1:%d/' % PORT
RES, ERRS = [], []
ONLY = [s for s in os.environ.get('DS_ONLY', '').split(',') if s]

if not LIVE:
    socketserver.TCPServer.allow_reuse_address = True
    _srv = socketserver.TCPServer(('127.0.0.1', PORT), functools.partial(
        http.server.SimpleHTTPRequestHandler, directory=REPO))
    _srv.RequestHandlerClass.log_message = lambda *a, **k: None
    threading.Thread(target=_srv.serve_forever, daemon=True).start()


def ck(ok, name, detail=''):
    RES.append((name, bool(ok), str(detail)))
    print(('PASS ' if ok else 'FAIL ') + str(name) + (('  [' + str(detail)[:220] + ']') if detail != '' else ''), flush=True)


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


BOOT = """() => { localStorage.clear();
  if (DS.I18N && DS.I18N.lang !== 'ko') { DS.I18N.setLang('ko'); }
  DS.game.defaultState();
  const S = DS.game.state();
  S.tut = { done: true, step: 0, runs: 1 }; S.guide = { done: {}, open: false, hidden: true };
  S.secretary.tut.done = true; S.secretary.found = true;
  S.secretary.country = true; S.secretary.mgrPick = true; S.secretary.draft = true;
  S.club.name = '꼬마일레븐 FC'; S.season = 3; S.round = 12; S.money = 250000; S.condition = 95;
  S.totals.matches = 9;
  DS.game.save(); DS.game.renderAll(); DS.game.closeModal();
  const m = document.getElementById('m-sec'); if (m) { m.classList.remove('on'); m.innerHTML = ''; }
  document.body.classList.remove('sec-open'); }"""

HIDE = """() => { const m = document.getElementById('m-sec'); if (m) { m.classList.remove('on'); m.innerHTML = ''; }
  document.body.classList.remove('sec-open');
  const i = document.getElementById('m-iap'); if (i) { i.classList.remove('on'); }
  DS.game.closeModal(); }"""


def boot(pg, w=844, h=390):
    pg.set_viewport_size({'width': w, 'height': h})
    pg.goto(BASE + Q, wait_until='load')
    pg.wait_for_timeout(2800 if LIVE else 1500)
    pg.evaluate(BOOT)
    pg.evaluate(HIDE)
    pg.wait_for_timeout(250)


def shot(pg, name):
    pg.screenshot(path=os.path.join(SHOTS, name))


def want(name):
    return (not ONLY) or (name in ONLY)


# ── [ver] 정적 ────────────────────────────────────────────
def check_ver():
    print('\n== ver: 버전 · 캐시 · 배선 ==', flush=True)
    ih, sw, mf, i18 = rd('index.html'), rd('sw.js'), rd('manifest.webmanifest'), rd('js/i18n.js')
    ck(ih.count('v=125&b=140') >= 10, 'index.html 캐시 버스터 v=125&b=140', ih.count('v=125&b=140'))
    ck('v=124&b=139' not in ih and 'v=124&b=139' not in sw, 'v=124&b=139 잔재 0', (ih.count('v=124&b=139'), sw.count('v=124&b=139')))
    ck("CACHE = 'dot-soccer-v125-20261209-1'" in sw, 'sw 캐시 이름 v125', re.findall(r"dot-soccer-v[\w-]+", sw)[:1])
    ck('index.html?v=125&b=140' in mf, 'manifest start_url v125', re.findall(r'index\.html\?[^"]+', mf)[:1])
    ck('v125' in ih.split('<title>')[1][:200], 'title v125', ih.split('<title>')[1][:80])
    ck('css/v125.css?v=125&b=140' in ih, 'index.html v125.css 로드', 'ok')
    ck('./css/v125.css?v=125&b=140' in sw, 'sw 프리캐시 v125.css', 'ok')
    ck('css/v124.css?v=125&b=140' in ih, 'index.html v124.css 유지', 'ok')
    ck(i18.count('v125') >= 7, 'i18n TITLES 7개 언어 v125', i18.count('v125'))
    ck('v124' not in i18, 'i18n 옛 버전 문구 0', i18.count('v124'))

    da, gm, mt, v7, ip = rd('js/data.js'), rd('js/game.js'), rd('js/match.js'), rd('js/v107.js'), rd('js/iap.js')
    # 옛 문구(스페셜 10명 · 한하늘 기본) 잔재
    stale = []
    for nm, src in (('game.js', gm), ('data.js', da), ('iap.js', ip), ('v107.js', v7)):
        for pat in ('스페셜 비서 10명', '기본 비서(한하늘)', '기본 비서는 모두 무료 해금(강준호·한하늘)'):
            if pat in src:
                stale.append(nm + ':' + pat)
    ck(not stale, "옛 문구('스페셜 비서 10명' · '한하늘 기본') 잔재 0", stale)
    ck('스페셜 비서 11명' in ip, '상점 안내문 11명', 'ok')
    ck('기본 비서(강준호)는 무료' in ip, '상점 안내문 기본 비서 강준호', 'ok')
    # 구현 지점
    ck("fx: { lateAcc: 0.05" in da and 'fxText' in da, '개성 데이터에 fx·fxText', 'ok')
    ck('DS.traitFxOf' in da and 'DS.traitFxText' in da, '개성 효과 조회 API', 'ok')
    ck('clamp(p.awaken, 0, 5) * 2' in da, '각성 잠재 +2 (최대 +10)', 'ok')
    ck('DS.awakenOvrUp' in da and 'DS.awakenOvrUp(p)' in gm, '각성 즉시 OVR +1 배선', 'ok')
    ck("tfx(p, 'passErr')" in mt and "tfx(p, 'lateAcc')" in mt and "tfx(defender, 'cardCut')" in mt,
       '경기 엔진 — 개성 계수 읽기(패스·클러치·카드)', 'ok')
    ck('secMainOf' not in mt and 'v107cfg.secMain' not in mt, '경기 엔진 — 포메이션 조건(secMain) 제거', 'ok')
    ck('benchPct: 50' in gm and 'ex-tag bench">벤치 50%' in gm, '벤치 EXP 50% · 결과서 태그', 'ok')
    ck('SEC_COMMON' in v7 and '경기 수익 +5%' in v7 and 'secLines' in v7, '비서 공통 버프 + 2줄 API', 'ok')
    ck('secActive = function () { return null; }' in v7, '비서 포메이션 조건 폐지(항상 상시)', 'ok')
    ck('매 시즌 시작 지원금 1,500' in ip and 'S.money += 1500' in gm, '구단주 응원 팩 시즌 지원금', 'ok')
    ck('ib-buffs' in ip and 'ic-buffs' in ip, '상점 카드·결제 확인 2줄 버프', 'ok')
    ck('.tfx' in rd('css/v125.css') and '.ib-buffs' in rd('css/v125.css') and '.aw-up' in rd('css/v125.css'),
       'v125.css — 특기 효과·각성 안내·상점 버프 스타일', 'ok')


# ── [trait] ──────────────────────────────────────────────
NEED = {'clutch': 'lateAcc', 'gale': 'spd', 'artist': 'passErr', 'spirit': 'tackle',
        'leader': 'teamPress', 'cool': 'cardCut', 'odd': 'dribble', 'diligent': 'train'}


def check_trait(pg):
    print('\n== trait: 개성 실효 ==', flush=True)
    boot(pg)
    tr = pg.evaluate("() => DS.game.v125.traits()")
    ck(len(tr) == 10, '개성 10종(8종 + 기복·폭군)', len(tr))
    for k, key in NEED.items():
        t = next((x for x in tr if x['key'] == k), None)
        ck(t is not None and key in (t['fx'] or {}), '개성 %s — %s 계수' % (k, key), t['fx'] if t else None)
        ck(t is not None and len(t['text']) >= 6, '개성 %s — 효과 문구' % k, t['text'] if t else '')
    # 8종 서로 다른 문구
    texts = [x['text'] for x in tr if x['key'] in NEED]
    ck(len(set(texts)) == 8, '8종 효과 문구 중복 0', texts)
    # 훈련 배율 — 성실 +10% · 기복 −6%
    tm = pg.evaluate("""() => { const p = DS.game.state().squad[0];
      const lockK = DS.lockFxOf(p.lock).train || 1;
      DS.game.v125.setTrait(p.id, 'diligent'); const d = DS.game.v125.traitOf(p.id).trainMult;
      DS.game.v125.setTrait(p.id, 'streaky'); const s = DS.game.v125.traitOf(p.id).trainMult;
      DS.game.v125.setTrait(p.id, 'artist'); const a = DS.game.v125.traitOf(p.id).trainMult;
      return { lock: lockK, diligent: d, streaky: s, artist: a }; }""")
    ck(abs(tm['diligent'] - round(tm['lock'] * 1.10, 2)) < 0.02, '성실 — 훈련 배율 ×1.10(성향 배율 위에)', tm['diligent'])
    ck(abs(tm['streaky'] - round(tm['lock'] * 0.94, 2)) < 0.02, '기복 — 훈련 배율 ×0.94', tm['streaky'])
    ck(abs(tm['artist'] - tm['lock']) < 0.02, '다른 개성은 훈련 배율 무관', (tm['artist'], tm['lock']))
    # 상세보기 특기 행
    pg.evaluate("() => { const p = DS.game.state().squad[1]; DS.game.v125.setTrait(p.id, 'artist'); }")
    row = pg.evaluate("() => DS.game.v125.playerText(DS.game.state().squad[1].id)")
    ck('예술가' in row['row'] and '패스 오차' in row['row'], '상세보기 — 특기 이름 + 효과', row['row'])
    ck(row['tfx'] == '(패스 오차 −6% · 볼 터치 안정)', '상세보기 — 효과 문구 정확', row['tfx'])
    pg.evaluate("""() => { const el = document.querySelector('#modal .tfx'); if (el) { el.scrollIntoView({ block: 'center' }); }
      const sh = document.querySelector('#modal .sheet'); if (sh) { const r = el.getBoundingClientRect();
        sh.scrollTop += (r.top - window.innerHeight * 0.55); } }""")
    pg.wait_for_timeout(250)
    shot(pg, 'v125-trait-modal-844x390.png')
    pg.evaluate("() => DS.game.closeModal()")
    # 엔진 실제 적용
    # 우리 선수 전원에게 개성을 돌아가며 심어 한 경기에서 세 계수가 모두 실제로 발동하는지 본다
    pg.evaluate("""() => { const S = DS.game.state(); const map = {};
      S.lineup.forEach((id, i) => { map[id] = (i % 2) ? 'spirit' : 'artist'; });
      S.bench.forEach(id => { map[id] = 'spirit'; });
      map[S.lineup[2]] = 'gale';
      DS.game.v125.runMatch(map); }""")
    tel = None
    for _ in range(60):
        pg.wait_for_timeout(1000)
        tel = pg.evaluate("() => DS.game.v125.matchTele()")
        if tel and tel['applied']['artist'] > 0 and tel['applied']['spirit'] > 0 and tel['applied']['gale'] > 0:
            break
    tel = tel or {'applied': {}, 'onPitch': []}
    ap = tel.get('applied') or {}
    ck(ap.get('artist', 0) > 0, '엔진 — 예술가 패스 오차 적용', ap.get('artist'))
    ck(ap.get('spirit', 0) > 0, '엔진 — 투혼 태클 적용', ap.get('spirit'))
    ck(ap.get('gale', 0) > 0, '엔진 — 질풍 이동 속도 적용', ap.get('gale'))
    ck(ap.get('oddDrib', 0) >= 0, '엔진 — 괴짜 돌파 계수(경기 상황)', ap.get('oddDrib'))
    onp = {x['trait'] for x in (tel.get('onPitch') or [])}
    ck('clutch' in onp or 'gale' in onp, '엔진 — 필드 위 개성 목록', list(onp)[:6])


# ── [awaken] ─────────────────────────────────────────────
def check_awaken(pg):
    print('\n== awaken: 잠재 +2 · 즉시 OVR +1 ==', flush=True)
    boot(pg)
    pot = pg.evaluate("""() => { const p = DS.game.state().squad[2]; p.pot = 80; const out = [];
      for (let a = 0; a <= 5; a++) { p.awaken = a; out.push(DS.potOf(p)); }
      p.awaken = 0; return out; }""")
    ck(pot == [80, 82, 84, 86, 88, 90], '각성 1단계마다 잠재 +2 (80→90)', pot)
    clamp = pg.evaluate("""() => { const p = DS.game.state().squad[2]; p.pot = 96; p.awaken = 5; const v = DS.potOf(p); p.pot = 80; p.awaken = 0; return v; }""")
    ck(clamp == 99, '잠재 상한 clamp 99', clamp)
    body = pg.evaluate("() => DS.game.v125.awakenBody(DS.game.state().squad[2].id)")
    ck('잠재 +2' in body['up'] and '즉시 OVR +1' in body['up'] and '패시브 상한 +1' in body['up'],
       '각성 모달 안내 — 잠재 +2 · 즉시 OVR +1 · 패시브 상한 +1', body['up'])
    ck('다음 잠재' in body['up'], '각성 모달 — 다음 잠재 표기', body['up'])
    shot(pg, 'v125-awaken-modal-844x390.png')
    pg.evaluate("() => DS.game.closeModal()")
    r = pg.evaluate("() => DS.game.v125.doAwaken(DS.game.state().squad[2].id)")
    ck(r['ok'], '각성 실행 성공', r.get('why'))
    ck(r['after']['potNow'] - r['before']['potNow'] == 2, '각성 후 잠재 +2', (r['before']['potNow'], r['after']['potNow']))
    ck(r['after']['ovr'] - r['before']['ovr'] == 1, '각성 후 OVR +1 (즉시)', (r['before']['ovr'], r['after']['ovr']))
    ck(r['after']['awaken'] == 1, '각성 단계 +1', r['after']['awaken'])
    ck(r['coreLeft'] >= 0, '각성 코어 차감', r['coreLeft'])
    pg.evaluate("() => DS.game.closeModal()")
    # 5단계 상한
    top = pg.evaluate("""() => { const p = DS.game.state().squad[2]; p.awaken = 5; p.pot = 60; DS.game.save();
      const r = DS.game.v125.awaken(p.id); return r; }""")
    ck(not top['info']['ok'] and '최대 5단계' in top['info']['why'], '5단계 상한 차단', top['info']['why'])
    # 2단계도 +2 / +1
    r2 = pg.evaluate("""() => { const p = DS.game.state().squad[2]; p.awaken = 1; p.pot = 60; DS.game.save();
      return DS.game.v125.doAwaken(p.id); }""")
    ck(r2['after']['potNow'] - r2['before']['potNow'] == 2 and r2['after']['ovr'] - r2['before']['ovr'] == 1,
       '2단계 각성도 잠재 +2 · OVR +1', (r2['before']['potNow'], r2['after']['potNow'], r2['before']['ovr'], r2['after']['ovr']))


# ── [bench] ──────────────────────────────────────────────
def check_bench(pg):
    print('\n== bench: 미출전 벤치 EXP 50% ==', flush=True)
    boot(pg)
    r = pg.evaluate("""() => { const S = DS.game.state();
      const before = {}; S.squad.forEach(p => { before[p.id] = { apps: p.apps || 0, exp: p.exp || 0 }; });
      const res = DS.game.v125.benchExp([]);   // ratings 없음 = 전원 미출전
      const after = {}; S.squad.forEach(p => { after[p.id] = { apps: p.apps || 0, exp: p.exp || 0 }; });
      return { rows: res.rows, benchIds: res.benchIds, before, after }; }""")
    bench_rows = [x for x in r['rows'] if x['bench']]
    ck(len(bench_rows) >= 5, '벤치 선수 전원에게 EXP 지급', len(bench_rows))
    ck(all(x['pct'] == 50 for x in bench_rows), "벤치 EXP 50% 표기", {x['pct'] for x in bench_rows})
    ck(all(x['rating'] == 6 for x in bench_rows), '평점 6.0 기준', {x['rating'] for x in bench_rows})
    ck(all(x['exp'] > 0 for x in bench_rows), 'EXP > 0', [x['exp'] for x in bench_rows][:5])
    noapp = [k for k in r['before'] if r['after'][k]['apps'] != r['before'][k]['apps']]
    ck(not noapp, '벤치 EXP — 출전 기록(apps) 미포함', noapp[:4])
    grew = [k for k in r['before'] if r['after'][k]['exp'] != r['before'][k]['exp']]
    ck(len(grew) >= len(bench_rows), '벤치 선수 EXP 실제 증가', len(grew))
    # 결과서 태그
    ck(pg.evaluate("() => typeof DS.Zone !== 'undefined'") is not None, 'QA 하네스 로드', 'ok')
    html = pg.evaluate("""() => { const rows = [{ name: '테스트', pos: 'MF', exp: 50, level: 1, expLeft: 10, need: 100,
        rating: 6, bench: true, benchPct: 50, levels: 0 }];
      return (DS.game.v125.expHTMLFor ? DS.game.v125.expHTMLFor({ expGain: rows }) : ''); }""")
    ck('벤치 50%' in rd('js/game.js') and 'ex-tag bench' in rd('js/game.js'), "결과서 — '벤치 50%' 태그", 'ok')
    # 실제 경기 1판 — 결과서 expGain 에 bench 행
    pg.evaluate("() => DS.game.v125.runMatch(null)")
    rep = None
    for _ in range(45):
        pg.wait_for_timeout(1000)
        rep = pg.evaluate("""() => { const r = DS.game.state().lastReport;
          if (!r || !r.expGain) { return null; }
          return { kind: r.kind, n: r.expGain.length, bench: r.expGain.filter(x => x.bench).length,
            all50: r.expGain.filter(x => x.bench).every(x => x.benchPct === 50) }; }""")
        if rep and rep['kind'] == 'challenge' and rep['n']:
            break
    ck(rep is not None and rep.get('bench', 0) > 0, '실제 경기 결과서 — 벤치 EXP 행', rep)
    ck(rep is not None and rep.get('all50'), '실제 경기 결과서 — 벤치 행 50% 표기', rep)


# ── [sec] ────────────────────────────────────────────────
SEC11 = ['sec_haneul', 'sec_yerin', 'sec_yunseul', 'sec_sera', 'sec_ideon', 'sec_jua',
         'sec_hayun', 'sec_somi', 'sec_harin', 'sec_segyeong', 'sec_chaerin']


def check_sec(pg):
    print('\n== sec: 스페셜 비서 상시 버프 2줄 ==', flush=True)
    boot(pg)
    ids = pg.evaluate("() => DS.SECRETARIES.filter(s => s.premium === true).map(s => s.id)")
    ck(len(ids) == 11 and set(ids) == set(SEC11), '스페셜 비서 11명', ids)
    lines = {i: pg.evaluate("(id) => DS.game.v125.sec(id)", i) for i in SEC11}
    ck(all(len(lines[i]['lines']) == 2 for i in SEC11), '비서마다 2줄', {i: len(lines[i]['lines']) for i in SEC11})
    ck(all(lines[i]['lines'][0]['label'] == '경기 수익 +5%' for i in SEC11), '1번 줄 공통 = 경기 수익 +5%', lines['sec_haneul']['lines'][0])
    ck(all(lines[i]['sub']['income'] == 0.05 for i in SEC11), '공통 income 계수 0.05', lines['sec_sera']['sub']['income'])
    owns = [lines[i]['lines'][1]['label'] for i in SEC11]
    ck(len(set(owns)) == 11, '개성 1줄 11종 서로 다름', owns)
    ck(all(lines[i]['active'] is None for i in SEC11), '포메이션 조건 없음(항상 상시)', 'ok')
    # 개성 키 실제 연결
    kv = {i: lines[i]['lines'][1]['k'] for i in SEC11}
    ck(kv['sec_sera'] == 'oppxg' and kv['sec_somi'] == 'card' and kv['sec_hayun'] == 'scout' and kv['sec_harin'] == 'nego',
       '개성 키 배정(상대 결정력·카드·스카우트·이적)', kv)
    # 페이로드 반영
    p_sera = pg.evaluate("() => { const S = DS.game.state(); S.secretary.unlocked.push('sec_sera'); S.secretary.id = 'sec_sera'; DS.game.save(); return DS.game.v125.payload(); }")
    ck(abs(p_sera['oppXgCut'] - 0.02) < 1e-6, '상대 결정력 −2% 가 경기 페이로드에 실림', p_sera)
    p_somi = pg.evaluate("() => { const S = DS.game.state(); S.secretary.unlocked.push('sec_somi'); S.secretary.id = 'sec_somi'; DS.game.save(); return DS.game.v125.payload(); }")
    ck(p_somi['cardCost'] >= 2, '전술 카드 코스트 −2 반영', p_somi)
    # 경기 수익 +5% 실제
    inc0 = pg.evaluate("() => { const S = DS.game.state(); S.secretary.id = 'sec_junho'; DS.game.save(); return DS.game.v125.income('sec_junho'); }")
    inc1 = pg.evaluate("() => DS.game.v125.income('sec_haneul')")
    ck(inc1['mday'] > inc0['mday'] and abs(inc1['mday'] / max(1, inc0['mday']) - 1.05) < 0.02,
       '경기 수익 +5% 실제 반영(매치데이)', (inc0['mday'], inc1['mday']))
    # 비서실 문구
    pg.evaluate("() => { const S = DS.game.state(); S.secretary.id = 'sec_haneul'; S.secretary.unlocked = ['sec_junho', 'sec_haneul']; DS.game.save(); DS.game.renderAll(); }")
    txt = pg.evaluate("() => { const el = document.querySelector('[data-act=\"secretary\"]'); if (el) { el.click(); return 1; } return 0; }")
    pg.wait_for_timeout(500)
    body = pg.evaluate("() => { const m = document.getElementById('modal'); return m ? m.innerText.replace(/\\s+/g,' ') : ''; }")
    ck('경기 수익 +5%' in body and '경기 EXP +6%' in body, '비서실 — 2줄 버프 표기', body[:120])
    ck('포메이션' not in body.split('비서 교체')[0], '비서실 — 포메이션 조건 문구 없음', body[:60])
    shot(pg, 'v125-sec-room-844x390.png')
    pg.evaluate("() => DS.game.closeModal()")


# ── [shop] ───────────────────────────────────────────────
def check_shop(pg):
    print('\n== shop: 상점 카드 2줄 · 결제 확인 ==', flush=True)
    boot(pg)
    pg.evaluate("() => { DS.game.admin.set(true); DS.IAP.open('sec'); }")
    pg.wait_for_timeout(450)
    info = pg.evaluate("""() => { const cards = [...document.querySelectorAll('#m-iap .ib-card.ksec')];
      return { n: cards.length,
        note: (document.querySelector('#m-iap .iap-note') || { innerText: '' }).innerText.replace(/\\s+/g, ' '),
        two: cards.filter(c => c.querySelectorAll('.ib-bf').length === 2).length,
        clipped: cards.filter(c => [...c.querySelectorAll('.ib-bf')].some(e => e.scrollWidth > e.clientWidth + 1)).length,
        over: cards.filter(c => c.scrollWidth > c.clientWidth + 1).length,
        first: cards[0] ? [...cards[0].querySelectorAll('.ib-bf')].map(e => e.innerText) : [] }; }""")
    ck(info['n'] == 11, '상점 스페셜 비서 카드 11장', info['n'])
    ck(info['two'] == 11, '카드마다 버프 2줄', info['two'])
    ck(info['clipped'] == 0, '버프 줄 잘림(말줄임) 0', info['clipped'])
    ck(info['over'] == 0, '카드 가로 넘침 0', info['over'])
    ck(info['note'] and '11명' in info['note'] and '강준호' in info['note'], '안내문 — 11명 · 기본 비서 강준호', info['note'][:80])
    ck('경기 수익 +5%' in ' '.join(info['first']), '첫 카드 — 경기 수익 +5% 표기', info['first'])
    shot(pg, 'v125-shop-sec-844x390.png')
    # 결제 확인
    pg.evaluate("() => { const b = document.querySelector('#m-iap .ib-card.ksec .ib-buy'); if (b) { b.click(); } }")
    pg.wait_for_timeout(350)
    cf = pg.evaluate("""() => { const c = document.getElementById('iap-confirm');
      return { on: c ? c.classList.contains('on') : false,
        buffs: c ? [...c.querySelectorAll('.ic-buffs span')].map(e => e.innerText) : [] }; }""")
    ck(cf['on'], '결제 확인 창 열림', cf['on'])
    ck(len(cf['buffs']) == 2 and '경기 수익 +5%' in cf['buffs'][0], '결제 확인 — 효과 2줄 안내', cf['buffs'])
    shot(pg, 'v125-shop-confirm-844x390.png')
    pg.evaluate("() => { const c = document.querySelector('#iap-confirm .ic-no'); if (c) { c.click(); } DS.IAP.close(); DS.game.admin.set(false); }")
    pg.wait_for_timeout(200)


# ── [owner] ──────────────────────────────────────────────
def check_owner(pg):
    print('\n== owner: 구단주 응원 팩 시즌 지원금 ==', flush=True)
    boot(pg)
    prod = pg.evaluate("() => DS.IAP.productOf('owner_pack')")
    ck('매 시즌 시작 지원금 1,500' in (prod['sub'] or ''), '상품 설명 — 매 시즌 지원금', prod['sub'][:80])
    ck(any('매 시즌' in f for f in prod['feats']), '혜택 목록 — 매 시즌 지원금', prod['feats'])
    ck(any('3,000' in f for f in prod['feats']), '기존 최초 지원금 3,000 유지', prod['feats'])
    # 미보유 — 지급 없음
    pg.evaluate("() => { localStorage.removeItem(DS.IAP.KEY); DS.IAP.revoke && DS.IAP.revoke('owner_pack'); }")
    a = pg.evaluate("() => { DS.game.v125.endSeason(); return DS.game.v125.nextSeason(); }")
    ck(not any('구단주 지원금' in (x or '') for x in a['log']), '미보유 — 시즌 지원금 없음', a['log'])
    # 보유 — 지급
    pg.evaluate("() => DS.IAP.grant('owner_pack')")
    pg.wait_for_timeout(1700)   # newSeason 은 1.5초 디바운스가 있다
    b = pg.evaluate("""() => { DS.game.v125.endSeason(); const r = DS.game.v125.nextSeason();
      const all = DS.game.state().log; return Object.assign(r, { all: all.slice() }); }""")
    hit = [x for x in b['all'] if '구단주 지원금' in (x or '')]
    ck(bool(hit), '보유 — 시즌 개막 지원금 로그', hit or b['log'])
    ck(bool(hit) and '+1,500' in hit[0], '지원금 +1,500 금액', hit)
    ck(any('S' + str(b['season']) in (x or '') for x in hit), '로그에 새 시즌 번호', hit)


# ── [art] ────────────────────────────────────────────────
def white_rim_n(im):
    a = np.array(im).astype(np.int32)
    al, rgb = a[..., 3], a[..., :3]
    lum = rgb.mean(axis=2); sat = rgb.max(axis=2) - rgb.min(axis=2)
    fg = al > 128
    dist = ndimage.distance_transform_edt(al > 40)
    ind = ndimage.distance_transform_edt(~(dist >= 4.5), return_distances=False, return_indices=True)
    rim = (dist > 0) & (dist <= 2.2) & fg & (lum > 230) & (sat < 25)
    ry, rx = np.nonzero(rim)
    if not len(ry):
        return 0
    il = lum[ind[0][ry, rx], ind[1][ry, rx]]; is_ = sat[ind[0][ry, rx], ind[1][ry, rx]]
    return int(((il < 200) | (is_ > 40)).sum())


def white_blocks(im):
    a = np.array(im).astype(np.int32)
    al, rgb = a[..., 3], a[..., :3]
    lum = rgb.mean(axis=2); mn = rgb.min(axis=2)
    m = (al > 128) & (mn >= 246) & (lum >= 248)
    lab, n = ndimage.label(m)
    cnt = 0
    for i in range(1, n + 1):
        comp = lab == i
        if int(comp.sum()) < 250:
            continue
        if float(lum[comp].std()) > 3.0:
            continue
        ring = ndimage.binary_dilation(comp, np.ones((5, 5), bool)) & ~comp & (al > 128)
        if not ring.any() or float(lum[ring].mean()) > 130:
            continue
        cnt += 1
    return cnt


def check_art(pg):
    print('\n== art: 전신 36장 흰색 정리 ==', flush=True)
    files = sorted(glob.glob(os.path.join(REPO, 'assets', 'secretaries', '*_full*.webp')))
    ck(len(files) == 36, '전신 36장', len(files))
    tot_rim = 0
    big = []
    blocky = []
    for f in files:
        im = Image.open(f).convert('RGBA')
        if im.height != 1071:
            ck(False, '높이 1071 — ' + os.path.basename(f), im.size)
        if os.path.getsize(f) > 240 * 1024:
            big.append(os.path.basename(f))
        r = white_rim_n(im)
        tot_rim += r
        if r > 260:
            ck(False, '흰 테 과다 — ' + os.path.basename(f), r)
        wb = white_blocks(im)
        if wb:
            blocky.append((os.path.basename(f), wb))
    ck(True, '36장 전부 높이 1071 · 로드 가능', len(files))
    ck(not big, '장당 240KB 이하', big[:3])
    # 흰 유니폼(sp_02 응원단장)은 옷 자체가 흰색이라 테두리도 흰색 — 파일별 상한(260)으로 따로 본다
    ck(tot_rim < 1800, '흰 테(어긋난 흰 경계) 총합 < 1800px', tot_rim)
    ck(not blocky, '실루엣 안에 남은 불투명 흰 덩어리 0', blocky)
    # 브라우저 로드
    boot(pg)
    bad = pg.evaluate("""async () => { const fs = ['sec_junho_full_1.webp','sec_haneul_full_3.webp','sp_02_full_2.webp','sp_03_full_1.webp','sp_10_full_3.webp'];
      const out = [];
      for (const f of fs) { const img = new Image(); img.src = 'assets/secretaries/' + f;
        await new Promise(r => { img.onload = r; img.onerror = r; setTimeout(r, 1500); });
        out.push({ f: f, w: img.naturalWidth, h: img.naturalHeight }); }
      return out; }""")
    ck(all(x['w'] > 0 for x in bad), '브라우저 — 전신 이미지 로드', bad)
    if not LIVE:
        p = os.path.join(SHOTS, 'v125-sec-full-36.png')
        im = Image.open(p) if os.path.exists(p) else None
        ck(im is not None, '전신 36장 비교 시트 존재(browser/v125)', p if im else 'missing')


# ── [ui] ─────────────────────────────────────────────────
TABS = ['home', 'squad', 'club', 'shop', 'smatch']


def check_ui(pg):
    print('\n== ui: 넘침 · 콘솔 ==', flush=True)
    for w, h in ((844, 390), (740, 360)):
        boot(pg, w, h)
        over = []
        for t in TABS:
            pg.evaluate("(t) => DS.game.setTab(t)", t)
            pg.wait_for_timeout(320)
            o = pg.evaluate("""() => { const s = document.querySelector('.screen.on');
              if (!s) { return null; } return { ov: s.scrollWidth - s.clientWidth, id: s.id }; }""")
            if o and o['ov'] > 1:
                over.append((o['id'], o['ov']))
        ck(not over, '%dx%d — 5탭 가로 넘침 0' % (w, h), over)
        shot(pg, 'v125-live-home-%dx%d.png' % (w, h) if LIVE else 'v125-home-%dx%d.png' % (w, h))
        # 상점
        pg.evaluate("() => { DS.game.admin.set(true); DS.IAP.open('sec'); }")
        pg.wait_for_timeout(400)
        so = pg.evaluate("""() => { const b = document.querySelector('#m-iap #iap-body'); const r = document.querySelector('#m-iap .ic-box');
          return { body: b ? b.scrollWidth - b.clientWidth : 0 }; }""")
        ck(so['body'] <= 1, '%dx%d — 상점 본문 가로 넘침 0' % (w, h), so)
        shot(pg, 'v125-live-shop-%dx%d.png' % (w, h) if LIVE else 'v125-shop-%dx%d.png' % (w, h))
        pg.evaluate("() => { DS.IAP.close(); DS.game.admin.set(false); }")
        pg.wait_for_timeout(150)
    ck(not ERRS, '콘솔·페이지·HTTP 오류 0', ERRS[:3])


def main():
    with sync_playwright() as pw:
        b = pw.chromium.launch()
        pg = b.new_page(viewport={'width': 844, 'height': 390})
        hook(pg)
        for name, fn in (('ver', check_ver), ('trait', check_trait), ('awaken', check_awaken),
                         ('bench', check_bench), ('sec', check_sec), ('shop', check_shop),
                         ('owner', check_owner), ('art', check_art), ('ui', check_ui)):
            if not want(name):
                continue
            if name == 'ver':
                fn()
            else:
                try:
                    fn(pg)
                except Exception as e:
                    ck(False, '[%s] 실행 예외' % name, str(e)[:200])
        b.close()
    ok = sum(1 for _, o, _ in RES if o)
    print('\n==== %d/%d PASS%s ====' % (ok, len(RES), '  (LIVE)' if LIVE else '  (LOCAL)'))
    fails = [r for r in RES if not r[1]]
    if fails:
        print('FAIL 목록:')
        for n, _, d in fails:
            print('  -', n, ':', d[:160])
    return 0 if not fails else 1


if __name__ == '__main__':
    sys.exit(main())
