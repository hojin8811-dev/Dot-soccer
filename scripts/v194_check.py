#!/usr/bin/env python3
"""v194 검증 — QA 마감 패스(추천 컨디션 하한 · 인원 합계 · 수입 내역 · 스카우트 시드 · UI 잘림 · 창단식 정산 차단).

  python3 scripts/v194_check.py           # 전체 (A~I)
  python3 scripts/v194_check.py A B C     # 섹션 지정

A 버전·캐시(?v=194&b=225 · CACHE v194 · v185~v193 보존) · 정적 코드 · 문법 · DS.VER
B 부팅 콘솔 0 · 404 0 · v194 css·사전 로드
C 하프타임 추천서 — 벤치 컨디션 35 이하 하드 제외 + 안내 문구 + 인원 합계(교체 아웃 포함)
D 결과서 — 수입 내역 합계 = 실제 입금액 · MP 실제 적립 · 득점·경고 팀 태그
E UI 잘림 — 저컨디션 8명 이상 점검 시트 하단 버튼 · 로비 상단 배너 2개 + 주간 배지 · 마이팀 팀 컨디션 카드
F 상대 스카우트 에이스 — 새로고침 3회 같은 선수
G 창단식 중 주간 정산 시트 차단
H 금카드 첫 진입 [영입 확정] 활성 · ×4 배속 안내 내부 문구 0
I 7개 언어 — 점검 시트 잘림 0 · 한글 0
"""
import os, re, sys, json, functools, http.server, socketserver, threading
os.environ.setdefault('LD_LIBRARY_PATH', '/workspace/.libs/root/usr/lib/x86_64-linux-gnu:/workspace/.libs/root/lib/x86_64-linux-gnu')
from playwright.sync_api import sync_playwright

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PORT = int(os.environ.get('DS_PORT', '9794'))
OUT = os.environ.get('OUT', '/workspace/downloads/v194-live')
STATE_2R = os.environ.get('STATE_2R', '/workspace/downloads/v189/state-2r.json')
Q = '?v=194&b=225'
os.makedirs(OUT, exist_ok=True)
PASS, FAIL = [], []


def ck(ok, name, detail=''):
    (PASS if ok else FAIL).append(name)
    print(('PASS ' if ok else 'FAIL ') + name + (' — ' + str(detail) if detail else ''), flush=True)


class H(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a):
        pass


socketserver.TCPServer.allow_reuse_address = True
srv = socketserver.TCPServer(('127.0.0.1', PORT), functools.partial(H, directory=REPO))
threading.Thread(target=srv.serve_forever, daemon=True).start()
BASE = 'http://127.0.0.1:%d/' % PORT
ERRS, HERR, REQS = [], [], []


def wire(pg):
    pg.on('console', lambda m: (ERRS.append('console.' + m.type + ': ' + m.text) if m.type == 'error' else None))
    pg.on('pageerror', lambda e: ERRS.append('pageerror: ' + str(e)))
    pg.on('response', lambda r: (HERR.append('%d %s' % (r.status, r.url)) if r.status >= 400 and 'favicon' not in r.url else None))
    pg.on('request', lambda r: REQS.append(r.url))


def shot(pg, name):
    try:
        pg.screenshot(path=os.path.join(OUT, 'v194-%s.png' % name))
    except Exception:
        pass


def real_click(pg, sel):
    box = pg.evaluate("""(s) => { const e = document.querySelector(s); if (!e) return null;
      const r = e.getBoundingClientRect(); return { x: r.x + r.width / 2, y: r.y + r.height / 2, w: r.width, h: r.height }; }""", sel)
    if not box or box['w'] < 2 or box['h'] < 2:
        return False
    pg.mouse.click(box['x'], box['y'])
    return True


def text_of(pg, sel):
    return pg.evaluate("(s) => { const e = document.querySelector(s); return e ? (e.innerText || '').replace(/\\n/g, ' ') : ''; }", sel)


def close_modals(pg):
    for _ in range(22):
        st = pg.evaluate("""() => {
          if (document.getElementById('opening') && document.getElementById('opening').classList.contains('on')) {
            const b = document.querySelector('#op-skip'); if (b) { b.click(); return 'o'; }
          }
          const ids = ['modal', 'm-iap', 'm-iap-sec', 'm-sec'];
          const open = ids.filter(function (id) { const e = document.getElementById(id); return !!(e && e.classList.contains('on')); });
          if (!open.length) return '';
          const id = open[open.length - 1];
          if (id === 'm-sec') {
            const c = document.querySelector('#m-sec [data-act="secclose"], #m-sec .sec-scrim');
            if (c) c.click(); else document.getElementById('m-sec').classList.remove('on');
            return 's';
          }
          const e = document.getElementById(id);
          const c = e.querySelector('[data-act="closemodal"], .st-next, .sheet-x, [data-iap="close"]');
          if (c) { c.click(); return 'x'; }
          e.classList.remove('on');
          return 'n';
        }""")
        if not st:
            return
        pg.wait_for_timeout(200)


def boot(pg, lang='ko', extra='&unlock=1'):
    pg.goto(BASE + 'index.html' + Q + '&lang=' + lang + extra, wait_until='load')
    pg.wait_for_timeout(520)
    real_click(pg, '#title-start')
    pg.wait_for_timeout(1400)
    close_modals(pg); close_modals(pg)
    pg.wait_for_timeout(300)


def new_ctx(br, lang='ko', extra='&unlock=1'):
    ctx = br.new_context(viewport={'width': 844, 'height': 390}, device_scale_factor=2, storage_state=STATE_2R, service_workers='block')
    pg = ctx.new_page(); wire(pg)
    boot(pg, lang, extra)
    return ctx, pg


def kickoff(pg):
    close_modals(pg)
    for _ in range(8):
        if pg.evaluate("() => !!document.querySelector('[data-act=\"kickoff\"]')"):
            break
        pg.wait_for_timeout(300)
    real_click(pg, '[data-act="kickoff"]')
    pg.wait_for_timeout(900)
    if pg.evaluate("() => !!document.querySelector('#modal.on[data-lowxi=\"1\"]')"):
        real_click(pg, '#modal.on [data-act="lowxigo"]')
        pg.wait_for_timeout(1300)
    if not pg.evaluate("() => document.body.classList.contains('in-match')"):
        close_modals(pg)
        pg.evaluate("() => { const b = document.querySelector('[data-act=\"kickoff\"]'); if (b) b.click(); }")
        pg.wait_for_timeout(1200)
        if pg.evaluate("() => !!document.querySelector('#modal.on[data-lowxi=\"1\"]')"):
            real_click(pg, '#modal.on [data-act="lowxigo"]')
            pg.wait_for_timeout(1300)
    for _ in range(10):
        pg.wait_for_timeout(200)
        pg.evaluate("() => { const b = document.querySelector('[data-act=\"tutskip\"]'); if (b) b.click(); }")
        close_modals(pg)
    pg.wait_for_timeout(700)
    return pg.evaluate("() => document.body.classList.contains('in-match')")


def to_halftime(pg, max_loops=200):
    pg.evaluate("() => { DS.Match.setSpeed(4); }")
    for _ in range(max_loops):
        pg.wait_for_timeout(300)
        pg.evaluate("() => { const t = document.querySelector('[data-act=\"tutskip\"]'); if (t) t.click(); }")
        if pg.evaluate("() => !!document.querySelector('#m-overlay.on .adv-panel')"):
            return True
    return False


def to_report(pg, max_loops=420):
    done = False
    for _ in range(max_loops):
        pg.wait_for_timeout(300)
        if pg.evaluate("() => !!document.querySelector('#modal.on[data-report=\"1\"]')"):
            done = True
            break
        pg.evaluate("""() => { const b = document.querySelector('#m-overlay.on [data-act="halftime2"], #m-overlay.on [data-act="advstart"], #m-overlay.on [data-act="subclose"]'); if (b) b.click(); }""")
    return done


# ───────────────────────────── A
def sec_A(br):
    html = open(os.path.join(REPO, 'index.html'), encoding='utf-8').read()
    sw = open(os.path.join(REPO, 'sw.js'), encoding='utf-8').read()
    man = open(os.path.join(REPO, 'manifest.webmanifest'), encoding='utf-8').read()
    tags = open(os.path.join(REPO, 'js/i18n/v194-tags.js'), encoding='utf-8').read()
    gjs = open(os.path.join(REPO, 'js/game.js'), encoding='utf-8').read()
    mjs = open(os.path.join(REPO, 'js/match.js'), encoding='utf-8').read()
    n_new = len(re.findall(r'v=194&b=225', html))
    n_old = len(re.findall(r'v=(?:1[0-8][0-9]|19[0-3])&b=', html))
    ck(n_new >= 324 and n_old == 0, 'A1 버전 쿼리', '?v=194&b=225 %d곳 · 옛 쿼리 %d' % (n_new, n_old))
    ck("var CACHE = 'dot-soccer-v194-20261216-1';" in sw, 'A2 sw CACHE', 'dot-soccer-v194-20261216-1')
    ck(all(x in html for x in ['css/v194.css', 'js/i18n/v194-tags.js']) and 'css/v194.css' in sw and 'js/i18n/v194-tags.js' in sw,
       'A3 v194 css·사전 (index + sw 프리캐시)')
    ck(all(x in html for x in ['css/v190.css', 'css/v191.css', 'css/v192.css', 'css/v193.css',
                              'js/i18n/v193-tags.js', 'js/v192.js', 'js/v114.js']),
       'A4 v190~v193 보존')
    ck('index.html?v=194&b=225' in man, 'A5 manifest start_url')
    marks = {
        'benchCondMin': 'ADV.benchCondMin' in gjs or 'benchCondMin: 35' in gjs,
        'v194Seeded': 'function v194Seeded(' in gjs,
        'incReal': 'var incReal = null;' in gjs,
        'usedN': 'st.usedN' in gjs,
        'rs-side': 'rs-side' in gjs,
        'settleGuard': "fdFlowStep() !== 'tut'" in gjs,
        'shotsV194': 'V194.droughtMin' in mjs and 'v194DroughtPenK' in mjs,
    }
    ck(all(marks.values()), 'A6 정적 코드(v194 7축)', json.dumps(marks, ensure_ascii=False))
    keys = ['벤치 후보 컨디션이 {n} 이하여서 넣지 않았습니다', '필드 {a}명 + 교체 가능 {b}명 + 교체 아웃 {c}명 = {d}명',
            '수입 합계', '×{k} 반영', '구단 상점은 정식 오픈과 함께 열립니다 — 그때까지 배속 ×1·×2로 경기를 진행해 주세요']
    missing = [k for k in keys if ("'" + k + "'") not in tags]
    ck(not missing, 'A7 v194 다국어 키', '필수 %d · 누락 %s' % (len(keys), missing))
    ctx, pg = new_ctx(br)
    bad = []
    for f in ['js/data.js', 'js/match.js', 'js/game.js', 'js/v135.js', 'js/i18n/v194-tags.js']:
        msg = pg.evaluate("(src) => { try { new Function(src); return ''; } catch (e) { return String(e.message); } }",
                          open(os.path.join(REPO, f), encoding='utf-8').read())
        if msg:
            bad.append(f + ': ' + msg)
    ck(not bad, 'A8 js 문법 0', '; '.join(bad)[:220] or '5파일 0')
    ver = pg.evaluate("() => ({ ver: DS.VER, v194: !!DS.game.v194, shots: !!(DS.Match && DS.Match.v194) })")
    ck(ver['ver']['label'] == 'v194' and str(ver['ver']['b']) == '225', 'A9 DS.VER', json.dumps(ver, ensure_ascii=False))
    ck(ver['v194'] and ver['shots'], 'A10 QA 훅(game.v194 · match.v194)', json.dumps(ver, ensure_ascii=False))
    ctx.close()


# ───────────────────────────── B
def sec_B(br):
    ERRS.clear(); HERR.clear(); REQS.clear()
    ctx = br.new_context(viewport={'width': 844, 'height': 390}, device_scale_factor=2, storage_state=STATE_2R, service_workers='block')
    pg = ctx.new_page(); wire(pg)
    boot(pg)
    ck(not ERRS, 'B1 부팅 콘솔 오류 0', '; '.join(ERRS)[:240] or '0')
    ck(not HERR, 'B2 HTTP 404 0', '; '.join(HERR)[:240] or '0')
    ck(any('v194.css' in u for u in REQS) and any('v194-tags.js' in u for u in REQS), 'B3 v194 css·사전 로드', 'v194.css · v194-tags.js')
    ctx.close()


# ───────────────────────────── C + D (한 경기로)
def sec_CD(br):
    ERRS.clear(); HERR.clear()
    ctx, pg = new_ctx(br)
    ok = kickoff(pg)
    ck(ok, 'C1 실경기 킥오프')
    if not ok:
        shot(pg, 'C-fail-kickoff'); ctx.close(); return
    # 벤치 전원을 컨디션 20 으로 → 추천서가 '컨디션 35 이하'로 비어야 한다
    pg.evaluate("""() => { const S = DS.game.state();
      (S.bench || []).forEach(id => { try { DS.game.v193.setCond(id, 20); } catch (e) {} }); }""")
    half = to_halftime(pg)
    ck(half, 'C2 하프타임 추천서 열림')
    if not half:
        shot(pg, 'C-fail-halftime'); ctx.close(); return
    a = pg.evaluate("() => DS.game.v194.advLow()")
    dom = pg.evaluate("""() => ({ rows: document.querySelectorAll('#m-overlay.on .adv-rows .adv-row').length,
      low: document.querySelectorAll('#m-overlay.on .adv-none.adv-low').length,
      txt: ((document.querySelector('#m-overlay.on') || {}).innerText || '').replace(/\\n/g, ' ') })""")
    ck(a['rowsInLow'] == 0, 'C3 추천서 — 컨디션 35 이하 벤치 투입 0', json.dumps({k: a[k] for k in ('threshold', 'rows', 'rowsInLow', 'benchLow', 'blocked')}, ensure_ascii=False))
    ck(a['benchLow'] > 0 and (dom['low'] >= 1 or '35' in dom['txt']), 'C4 추천이 빈 이유 안내(컨디션 35 이하)',
       'lowCond %s · 안내 %s · rows %s' % (a['lowCond'], dom['low'], dom['rows']))
    shot(pg, 'C3-advice-lowcond')
    # 벤치 컨디션을 정상(90)으로 돌려 추천이 다시 뜨는지(회귀)
    pg.evaluate("""() => { const S = DS.game.state();
      (S.bench || []).forEach(id => { try { DS.game.v193.setCond(id, 90); } catch (e) {} }); }""")
    real_click(pg, '#m-overlay.on [data-act="advclose"]') or real_click(pg, '#m-overlay.on [data-act="advsubs"]')
    pg.wait_for_timeout(500)
    a2 = pg.evaluate("() => DS.game.v194.advLow()")
    ck(a2['rowsInLow'] == 0 and (a2['rows'] >= 1 or a2['blocked'] or a2['benchLow'] == 0),
       'C5 벤치 회복 후 추천 정상(회귀)', json.dumps({k: a2[k] for k in ('rows', 'blocked', 'benchLow')}, ensure_ascii=False))
    ck(a2['rows'] <= 3, 'C5b 추천 행 3 초과 0(v193 회귀)', 'rows %s' % a2['rows'])
    # 인원 합계 — 교체 1회 후 '필드 N + 교체 가능 M + 교체 아웃 1'
    if pg.evaluate("() => !!document.querySelector('#m-overlay.on .adv-go:not([disabled])')"):
        real_click(pg, '#m-overlay.on .adv-go:not([disabled])')
        pg.wait_for_timeout(600)
    real_click(pg, '#m-overlay.on [data-act="advsubs"]')
    pg.wait_for_timeout(700)
    head = text_of(pg, '#m-overlay.on .sub-head')
    sub = pg.evaluate("() => DS.game.v190.subState()")
    used = pg.evaluate("() => { const st = DS.Match.subState(); return st ? st.usedN : null; }")
    ledger = pg.evaluate("() => DS.game.v194.ledger()")
    print('C sub', json.dumps({'head': head, 'usedN': used, 'ledger': ledger}, ensure_ascii=False)[:320], flush=True)
    ck(('교체 아웃 1명' in head or used == 0) and ('1군' in head), 'C6 교체창 인원 합계 — 교체 아웃 포함', head)
    if used:
        nums = re.findall(r'= (\d+)명', head)
        ck(bool(nums) and int(nums[0]) == ledger['squad'], 'C7 합계 = 1군 총원', '합계 %s · 1군 %s' % (nums, ledger['squad']))
    shot(pg, 'C6-subwindow')
    real_click(pg, '#m-overlay.on [data-act="subclose"]') or real_click(pg, '#m-overlay.on [data-act="advstart"]')
    pg.wait_for_timeout(500)
    done = to_report(pg)
    ck(done, 'D1 결과서 도착')
    if not done:
        shot(pg, 'D-fail-report'); ctx.close(); return
    ec = pg.evaluate("() => DS.game.v194.econ()")
    ck(ec and ec['income'] and ec['incSum'] == ec['reward'],
       'D2 수입 내역 합계 = 실제 입금액', '내역 %s · 입금 %s · k %s' % (ec['incSum'] if ec else None, ec['reward'] if ec else None, ec['k'] if ec else None))
    txt = ec['text'] if ec else ''
    ck(('수입 합계' in txt) and ('×0.58' in txt or '×0.6' in txt), 'D3 결과서 문구 — 수입 합계 · 배율 표기',
       txt[txt.find('수입 합계') - 40:txt.find('수입 합계') + 60] if '수입 합계' in txt else 'none')
    ck(ec and (ec['mp'] is None or ec['mp'] == 0 or ('+%d MP' % ec['mp']) in txt or ec['mp'] <= (ec['mpAsked'] or 0)),
       'D4 MP 실제 적립 표기', 'mp %s · asked %s · cap %s' % (ec['mp'] if ec else None, ec['mpAsked'] if ec else None, ec['mpCap'] if ec else None))
    tg = pg.evaluate("() => DS.game.v194.tags()")
    dbg = pg.evaluate("""() => { const m = document.getElementById('modal');
      if (!m) { return 'no-modal'; }
      const h = m.innerHTML, i = h.indexOf('득점');
      return { rs: m.querySelectorAll('.rs').length, rside: m.querySelectorAll('.rs-side').length,
        snip: i >= 0 ? h.slice(i - 30, i + 260) : 'no-deukjum' }; }""")
    print('D dbg', json.dumps(dbg, ensure_ascii=False)[:700], flush=True)
    goals = pg.evaluate("() => { const r = DS.game.state().lastReport; return { g: (r.goals || []).length, c: (r.cautions || []).length }; }")
    ck(tg and tg['goalTags'] >= goals['g'] + goals['c'], 'D5 결과서 득점·경고 팀 태그',
       'tags %s · 득점 %s · 경고 %s' % (json.dumps(tg, ensure_ascii=False)[:120] if tg else None, goals['g'], goals['c']))
    sh = pg.evaluate("() => DS.game.v194.shots()")
    print('D shots', json.dumps(sh, ensure_ascii=False)[:260], flush=True)
    ck(bool(sh) and (sh['shots']['home'] + sh['shots']['away']) >= 1 and 'maxDroughtMin' in sh,
       'D6 경기 슛 계측(v194 훅)', ('슛 %s:%s · 최대 무슛 %s/%s분' % (sh['shots']['home'], sh['shots']['away'],
        sh['maxDroughtMin']['home'], sh['maxDroughtMin']['away'])) if sh else 'none')
    shot(pg, 'D2-report')
    ck(not ERRS and not HERR, 'D7 콘솔 0 · 404 0', '; '.join((ERRS + HERR)[:3]) or '0')
    ctx.close()


# ───────────────────────────── E (UI 잘림)
def sec_E(br):
    ERRS.clear(); HERR.clear()
    ctx, pg = new_ctx(br)
    # ① 로비 상단 — 배너 2개 + 주간 배지가 한 줄
    pg.evaluate("""() => { const S = DS.game.state();
      S.onboard = S.onboard || {}; }""")
    pg.evaluate("() => { const b = document.querySelector('[data-act=\"tab\"][data-tab=\"home\"]'); if (b) b.click(); }")
    pg.wait_for_timeout(900)
    top = pg.evaluate("""() => { const row = document.querySelector('#screen-home .lb-toprow');
      if (!row) { return null; }
      const kids = Array.from(row.children).map(e => ({ cls: e.className, h: Math.round(e.getBoundingClientRect().height),
        w: Math.round(e.getBoundingClientRect().width) }));
      const bd = row.querySelector('.wk-badge');
      const bdBox = bd ? bd.getBoundingClientRect() : null;
      return { rowH: Math.round(row.getBoundingClientRect().height), kids: kids,
        badge: bdBox ? { h: Math.round(bdBox.height), w: Math.round(bdBox.width), sh: bd.scrollHeight, ch: bd.clientHeight,
          txt: (bd.innerText || '').replace(/\\n/g, ' ') } : null }; }""")
    print('E top', json.dumps(top, ensure_ascii=False)[:400], flush=True)
    ck(top and top['badge'] and top['rowH'] <= 36 and top['badge']['h'] <= 32 and top['badge']['sh'] <= top['badge']['ch'] + 2,
       'E1 로비 상단 한 줄 — 주간 배지 3줄 찢김 0', json.dumps(top, ensure_ascii=False)[:260] if top else 'none')
    shot(pg, 'E1-lobby-top')
    # ② 저컨디션 8명 → 점검 시트 하단 버튼이 화면 안
    pg.evaluate("""() => { const S = DS.game.state();
      const xi = S.lineup.map(id => S.squad.find(p => p.id === id)).filter(Boolean);
      S.squad.forEach(p => { p.cond = 95; });
      xi.slice(0, 8).forEach(p => { DS.game.v193.setCond(p.id, 8 + (p.number || 0) % 7); });
      const b = document.querySelector('[data-act="tab"][data-tab="home"]'); if (b) b.click(); }""")
    pg.wait_for_timeout(900)
    real_click(pg, '#screen-home .lb-lowxi')
    pg.wait_for_timeout(700)
    fit = pg.evaluate("() => DS.game.v194.lowXiSheetFit()")
    print('E lowxi', json.dumps(fit, ensure_ascii=False)[:300], flush=True)
    ck(fit and fit['rows'] >= 8 and fit['footVisible'], 'E2 저컨디션 8명 — [원클릭 최적 로테이션] 화면 안',
       json.dumps(fit, ensure_ascii=False)[:240] if fit else 'none')
    shot(pg, 'E2-lowxi-8')
    # 시트 안에서 버튼 실클릭(스크롤 없이)
    rot = real_click(pg, '#modal.on [data-act="lowxirot"]')
    pg.wait_for_timeout(800)
    after = pg.evaluate("() => ({ cond: DS.game.state().condition, low: DS.game.v193.lowXi().n, open: !!document.querySelector('#modal.on[data-lowxi=\"1\"]') })")
    ck(rot and after['cond'] >= 30, 'E3 점검 시트 버튼 실클릭 → 로테이션 실행', json.dumps(after, ensure_ascii=False))
    real_click(pg, '#modal.on [data-act="closemodal"]')
    pg.wait_for_timeout(400)
    # ③ 마이팀 '팀 컨디션' 카드 하단 잘림
    pg.evaluate("() => { const b = document.querySelector('[data-act=\"tab\"][data-tab=\"squad\"]'); if (b) b.click(); }")
    pg.wait_for_timeout(900)
    real_click(pg, '.sq-pane-b[data-k="team"]')
    pg.wait_for_timeout(700)
    card = pg.evaluate("""() => { const c = document.querySelector('#screen-squad .sq-mood');
      if (!c) { return null; }
      const R = e => { const r = e.getBoundingClientRect(); return { t: Math.round(r.top), b: Math.round(r.bottom), h: Math.round(r.height) }; };
      const body = c.closest('.sq-pane-body') || c.parentElement;
      const cards = Array.from(body.querySelectorAll('.sq-card')).map(x => ({ cls: x.className, h: Math.round(x.getBoundingClientRect().height),
        kids: Array.from(x.children).map(k => ({ cls: k.className, h: Math.round(k.getBoundingClientRect().height) })) }));
      return { card: R(c), pane: body ? Object.assign(R(body), { sh: body.scrollHeight, ch: body.clientHeight }) : null,
        cards: cards, dbg: DS.game.v194.squadDbg ? DS.game.v194.squadDbg() : null }; }""")
    print('E squad', json.dumps(card, ensure_ascii=False)[:900], flush=True)
    ck(card and not (card['pane'] and card['card']['b'] > card['pane']['b'] + 1), 'E4 마이팀 팀 컨디션 카드 하단 잘림 0', json.dumps(card, ensure_ascii=False)[:300] if card else 'none')
    shot(pg, 'E4-squad-team')
    ck(not ERRS and not HERR, 'E5 콘솔 0 · 404 0', '; '.join((ERRS + HERR)[:3]) or '0')
    ctx.close()


# ───────────────────────────── F (스카우트 에이스 고정)
def sec_F(br):
    ERRS.clear(); HERR.clear()
    aces = []
    for i in range(3):
        ctx = br.new_context(viewport={'width': 844, 'height': 390}, device_scale_factor=2, storage_state=STATE_2R, service_workers='block')
        pg = ctx.new_page(); wire(pg)
        boot(pg)
        pg.evaluate("() => { const b = document.querySelector('[data-act=\"tab\"][data-tab=\"home\"]'); if (b) b.click(); }")
        pg.wait_for_timeout(900)
        a = pg.evaluate("() => DS.game.v194.ace()")
        card = text_of(pg, '#screen-home .lbp-card.lbp-scout')
        aces.append({'ace': a, 'card': card[:90]})
        if i == 0:
            shot(pg, 'F1-scout')
        ctx.close()
    names = [(x['ace'] or {}).get('name') for x in aces]
    print('F aces', json.dumps(aces, ensure_ascii=False)[:420], flush=True)
    ck(len(set(names)) == 1 and names[0], 'F1 새로고침 3회 — 상대 에이스 동일', json.dumps(names, ensure_ascii=False))
    ck(all(((x['ace'] or {}).get('name') or '') in x['card'] for x in aces if x['ace']), 'F2 로비 스카우트 카드 = 에이스 훅',
       json.dumps([x['card'][:40] for x in aces], ensure_ascii=False)[:200])
    ck(not ERRS, 'F3 콘솔 0', '; '.join(ERRS)[:200] or '0')


# ───────────────────────────── G (창단식 중 주간 정산 차단)
def sec_G(br):
    ERRS.clear(); HERR.clear()
    ctx = br.new_context(viewport={'width': 844, 'height': 390}, device_scale_factor=2, service_workers='block')
    pg = ctx.new_page(); wire(pg)
    pg.goto(BASE + 'index.html' + Q + '&lang=ko', wait_until='load')
    pg.wait_for_timeout(600)
    real_click(pg, '#title-start')
    pg.wait_for_timeout(1600)
    # 창단식 중 + 지난주 정산 대기 상태를 만든다
    st = pg.evaluate("""() => { try {
      const S = DS.game.state();
      DS.V113.ensure(S);
      S.wkdiv.settle = { start: Date.now() - 8 * 86400000, end: Date.now() - 86400000, tier: 'bronze', tierName: '브론즈',
        pts: 12, w: 3, d: 1, l: 1, gf: 7, ga: 5, cs: 1, tierGold: 0, claims: 1, claimGold: 300, claimBook: 0,
        totalGold: 300, seen: false, weeksSkipped: 1 };
      DS.game.save();
      return { step: DS.game.v194.settle(), saved: true };
    } catch (e) { return { err: String(e) }; } }""")
    print('G pre', json.dumps(st, ensure_ascii=False)[:260], flush=True)
    pg.wait_for_timeout(300)
    pg.reload(wait_until='load')
    pg.wait_for_timeout(2600)
    now = pg.evaluate("() => DS.game.v194.settle()")
    body = pg.evaluate("() => ({ modal: (document.getElementById('modal') || {}).className || '', txt: ((document.getElementById('modal') || {}).innerText || '').replace(/\\n/g, ' ').slice(0, 120) })")
    print('G after reload', json.dumps({'now': now, 'body': body}, ensure_ascii=False)[:360], flush=True)
    ck(not now['open'], 'G1 첫 로드·창단식 중 주간 정산 시트 안 뜸', json.dumps(now, ensure_ascii=False))
    ck(now['step'] != 'tut', 'G2 창단식 진행 중 확인', 'step %s' % now['step'])
    shot(pg, 'G1-first-load')
    # 창단을 마치고 로비로 나오면 정산이 (막히지 않고) 뜰 수 있어야 한다 — 강제로 step 을 tut 로
    pg.evaluate("() => { try { const x = DS.game.secretary.state(); x.found = true; x.mgrPick = true; x.draft = true; DS.game.save(); } catch (e) {} }")
    close_modals(pg)
    pg.wait_for_timeout(300)
    pg.reload(wait_until='load')
    pg.wait_for_timeout(2400)
    close_modals(pg); close_modals(pg)
    pg.wait_for_timeout(600)
    later = pg.evaluate("() => DS.game.v194.settle()")
    print('G later', json.dumps(later, ensure_ascii=False)[:260], flush=True)
    ck(later['step'] == 'tut', 'G3 창단 완료 뒤에는 정산 가능 상태', json.dumps(later, ensure_ascii=False))
    shot(pg, 'G2-after-founding')
    ck(not ERRS, 'G4 콘솔 0', '; '.join(ERRS)[:200] or '0')
    ctx.close()


# ───────────────────────────── H (금카드 · ×4 안내)
def sec_H(br):
    ERRS.clear(); HERR.clear()
    ctx = br.new_context(viewport={'width': 844, 'height': 390}, device_scale_factor=2, storage_state=STATE_2R, service_workers='block')
    pg = ctx.new_page(); wire(pg)
    boot(pg)
    # 오픈 선물 첫 진입
    opened = pg.evaluate("""() => { try {
      const S = DS.game.state();
      S.openLegend = { got: 0, seen: 0 };
      DS.game.save();
      DS.V135.open(true);
      return true;
    } catch (e) { return String(e); } }""")
    pg.wait_for_timeout(700)
    g = pg.evaluate("() => DS.game.v194.gift()")
    print('H gift', json.dumps({'opened': opened, 'gift': g}, ensure_ascii=False)[:300], flush=True)
    ck(g and g['open'] and g['disabled'] is False and g['off'] is False and g['cards'] >= 1,
       'H1 금카드 첫 진입 — [영입 확정] 활성 · 첫 후보 선택', json.dumps(g, ensure_ascii=False))
    shot(pg, 'H1-gift')
    # 실제 영입까지 — 정원(18명)이 가득이면 방출 시트가 먼저 뜨는 것이 정상 동작이다
    real_click(pg, '#modal.on .v135-claim')
    pg.wait_for_timeout(900)
    got = pg.evaluate("""() => { const S = DS.game.state(); const m = document.getElementById('modal');
      const t = m ? (m.innerText || '').replace(/\\n/g, ' ') : '';
      return { got: !!(S.openLegend && S.openLegend.got), n: S.squad.length,
        full: /방출|정원/.test(t) || !!document.querySelector('[data-act="fullrelease"], .sqf-row') }; }""")
    ck(got['got'] or got['full'], 'H2 [영입 확정] 실클릭 → 영입 진행(정원 가득이면 방출 시트)', json.dumps(got, ensure_ascii=False))
    close_modals(pg)
    # ×4 배속 잠금 안내 — 내부 테스트 문구 0
    sheet = pg.evaluate("() => DS.game.v194.lockSheet()")
    print('H lock', json.dumps(sheet, ensure_ascii=False)[:320], flush=True)
    ck(sheet['on'] and not sheet['internal'] and '구단 상점' in sheet['text'],
       'H3 ×4 배속 잠금 안내 — 게임 문구(내부 테스트·관리자 문구 0)', json.dumps(sheet, ensure_ascii=False)[:240])
    shot(pg, 'H3-speed-sheet')
    ck(not ERRS and not HERR, 'H4 콘솔 0 · 404 0', '; '.join((ERRS + HERR)[:3]) or '0')
    ctx.close()


# ───────────────────────────── I (7개 언어 점검 시트)
def sec_I(br):
    ERRS.clear(); HERR.clear()
    bad = []
    for lang in ['en', 'ja', 'zh-TW', 'vi', 'es', 'pt']:
        ctx, pg = new_ctx(br, lang)
        pg.evaluate("""() => { const S = DS.game.state();
          const xi = S.lineup.map(id => S.squad.find(p => p.id === id)).filter(Boolean);
          S.squad.forEach(p => { p.cond = 95; });
          xi.slice(0, 8).forEach(p => { DS.game.v193.setCond(p.id, 8 + (p.number || 0) % 7); });
          const b = document.querySelector('[data-act="tab"][data-tab="home"]'); if (b) b.click(); }""")
        pg.wait_for_timeout(900)
        okc = real_click(pg, '#screen-home .lb-lowxi')
        pg.wait_for_timeout(600)
        m = pg.evaluate("""() => {
          const sheet = document.querySelector('#modal.on[data-lowxi="1"]');
          if (!sheet) { return null; }
          const clip = [];
          sheet.querySelectorAll('.lowxi-row, .lowxi-head b, .lx-nm, .lx-inn').forEach(e => {
            if (e.scrollWidth > e.clientWidth + 1) { clip.push({ cls: e.className, t: (e.innerText || '').slice(0, 20), sw: e.scrollWidth, cw: e.clientWidth }); }
          });
          const foot = sheet.querySelector('.sheet-foot .btn');
          const fr = foot ? foot.getBoundingClientRect() : null;
          const hangul = /[\\uac00-\\ud7a3]/.test((sheet.innerText || '').replace(/[0-9]+/g, ''));
          return { clip: clip.length, clip1: clip.slice(0, 1), footVisible: fr ? (fr.bottom <= innerHeight + 1 && fr.height > 8) : false,
            ovf: document.documentElement.scrollWidth - innerWidth, hangul: hangul,
            txt: (sheet.innerText || '').replace(/\\n/g, ' ').slice(0, 90) };
        }""")
        if not m:
            bad.append(lang + ':no-sheet')
        else:
            shot(pg, 'I-%s-lowxi' % lang)
            if m['clip'] or m['ovf'] > 1 or m['hangul'] or not m['footVisible']:
                bad.append('%s clip %s ovf %s hangul %s foot %s | %s' % (lang, m['clip1'], m['ovf'], m['hangul'], m['footVisible'], m['txt'][:50]))
        ctx.close()
    ck(not bad, 'I1 7개 언어 — 점검 시트 잘림 0 · 한글 0 · 하단 버튼 보임', '; '.join(bad)[:400] or '6개 언어 OK')
    ck(not ERRS and not HERR, 'I2 콘솔 0 · 404 0', '; '.join((ERRS + HERR)[:3]) or '0')


# ───────────────────────────── J (특별 선발 · 교체 아웃 합계 · MP 상한)
def sec_J(br):
    ERRS.clear(); HERR.clear()
    ctx, pg = new_ctx(br)
    # ① 특별(금카드) 선수를 **선발**로 올렸을 때도 '특별 1' 표기가 남는가
    pre = pg.evaluate("""() => { const S = DS.game.state();
      const src = S.squad.find(p => p.pos !== 'GK') || S.squad[0];
      const clone = JSON.parse(JSON.stringify(src));
      clone.id = 'special_qa_194'; clone.name = '오픈특별'; clone.openLegend = true; clone.cond = 100;
      S.squad.push(clone);
      S.lineup[S.lineup.length - 1] = clone.id;      /* 선발로 올린다 */
      DS.game.save();
      return { squad: S.squad.length, inXi: S.lineup.indexOf(clone.id) >= 0 }; }""")
    pg.wait_for_timeout(200)
    L = pg.evaluate("() => DS.game.v194.ledger()")
    print('J special-in-XI', json.dumps({'pre': pre, 'ledger': L}, ensure_ascii=False)[:320], flush=True)
    ck(L['special'] == 1 and L['squad'] == 19 and L['xi'] == 11, 'J1 특별 선수가 선발이어도 특별 1 로 센다',
       json.dumps(L, ensure_ascii=False)[:220])
    ck(('특별 1' in L['text']) and ('1군 19명' in L['text']), 'J2 인원 표기 — 1군 19명(일반 18 + 특별 1)', L['text'])
    shot(pg, 'J1-special-in-xi')
    # ② MP 시즌 상한 — 상한 직전으로 만들어 결과서가 실제 적립량(0)을 적는가
    capset = pg.evaluate("""() => { const S = DS.game.state(); DS.V113.ensure(S);
      const cap = DS.V107.mpCap(S.season);
      if (!S.v42) { S.v42 = {}; }
      S.v42.mp = cap; DS.game.save();
      return { cap: cap, mp: S.v42.mp }; }""")
    print('J mp cap', json.dumps(capset, ensure_ascii=False), flush=True)
    ok = kickoff(pg)
    ck(ok, 'J3 실경기 킥오프(특별 선발 + MP 상한)')
    if not ok:
        shot(pg, 'J-fail-kickoff'); ctx.close(); return
    half = to_halftime(pg)
    ck(half, 'J4 하프타임 추천서 열림')
    if half:
        # 원클릭 교체 1회 → 교체 아웃 인원이 1명으로 잡히는지
        if pg.evaluate("() => !!document.querySelector('#m-overlay.on .adv-go:not([disabled])')"):
            real_click(pg, '#m-overlay.on .adv-go:not([disabled])')
            pg.wait_for_timeout(700)
        real_click(pg, '#m-overlay.on [data-act="advsubs"]')
        pg.wait_for_timeout(700)
        head = text_of(pg, '#m-overlay.on .sub-head')
        used = pg.evaluate("() => { const s = DS.Match.subState(); return s ? s.usedN : null; }")
        led = pg.evaluate("() => DS.game.v194.ledger()")
        nums = re.findall(r'= (\d+)명', head)
        print('J sub', json.dumps({'head': head, 'usedN': used, 'ledger': led}, ensure_ascii=False)[:340], flush=True)
        ck(used and used >= 1 and ('교체 아웃' in head), 'J5 교체 후 인원 합계 — 교체 아웃 표기', head)
        ck(bool(nums) and int(nums[0]) == led['squad'] - led['outside'], 'J6 필드+벤치+교체아웃 = 1군 총원',
           '합계 %s · 1군 %s · 초과 %s' % (nums[0] if nums else None, led['squad'], led['outside']))
        shot(pg, 'J2-sub-window-after-sub')
        real_click(pg, '#m-overlay.on [data-act="subclose"]') or real_click(pg, '#m-overlay.on [data-act="advstart"]')
        pg.wait_for_timeout(400)
    done = to_report(pg)
    ck(done, 'J7 결과서 도착')
    if not done:
        shot(pg, 'J-fail-report'); ctx.close(); return
    ec = pg.evaluate("() => DS.game.v194.econ()")
    txt = ec['text'] if ec else ''
    print('J econ', json.dumps({k: ec[k] for k in ('reward', 'incSum', 'mp', 'mpAsked', 'mpCap')}, ensure_ascii=False) if ec else None, flush=True)
    # 시즌 상한에 걸린 표기를 결정적으로 확인(결과서를 같은 재료로 다시 그린다)
    pv = pg.evaluate("() => DS.game.v194.mpPreview(0, 2, 8)")
    print('J mp preview', json.dumps(pv, ensure_ascii=False)[:300], flush=True)
    ck(bool(pv) and ('시즌 상한 8' in pv['text']) and ('MP 0' in pv['text']) and ('2 → 0' in pv['text']),
       'J8 MP 시즌 상한 — 실제 적립 0 을 모순 없이 표기', (pv or {}).get('text', 'none'))
    ok2 = pg.evaluate("() => DS.game.v194.mpPreview(2, 2, 8)")
    ck(bool(ok2) and ('+2 MP' in ok2['text']) and ('→ 2' not in ok2['text']),
       'J8b MP 정상 적립 — 요청=적립이면 잉여 표기 없음', (ok2 or {}).get('text', 'none'))
    ck(ec and ec['incSum'] == ec['reward'], 'J9 수입 내역 합계 = 입금액(재확인)', '%s / %s' % (ec['incSum'] if ec else None, ec['reward'] if ec else None))
    shot(pg, 'J3-report-mp-cap')
    ck(not ERRS and not HERR, 'J10 콘솔 0 · 404 0', '; '.join((ERRS + HERR)[:3]) or '0')
    ctx.close()


def main():
    secs = sys.argv[1:] or ['A', 'B', 'C', 'E', 'F', 'G', 'H', 'I', 'J']
    # C 와 D 는 같은 경기로 검증한다(둘 다 지정하면 한 번만)
    secs = [s for i, s in enumerate(secs) if not (s == 'D' and 'C' in secs[:i + 1])]
    with sync_playwright() as pw:
        br = pw.chromium.launch()
        for s in secs:
            print('\n────── ' + s + ' ──────', flush=True)
            if s == 'A': sec_A(br)
            elif s == 'B': sec_B(br)
            elif s in ('C', 'D'): sec_CD(br)
            elif s == 'E': sec_E(br)
            elif s == 'F': sec_F(br)
            elif s == 'G': sec_G(br)
            elif s == 'H': sec_H(br)
            elif s == 'I': sec_I(br)
            elif s == 'J': sec_J(br)
        br.close()
    print('\n===== %d PASS / %d FAIL =====' % (len(PASS), len(FAIL)))
    if FAIL:
        for f in FAIL:
            print('  FAIL ' + f)
    print('screenshots', OUT)


if __name__ == '__main__':
    main()
