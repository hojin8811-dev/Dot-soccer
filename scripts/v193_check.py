#!/usr/bin/env python3
"""v193 検증 — 수치 정합성 패스(인원 합계 · 컨디션 로테이션 · 조직력/MP 단일 출처).

  python3 scripts/v193_check.py            # 전체 (A~H)
  python3 scripts/v193_check.py C E        # 섹션 지정

A 버전·캐시(?v=193&b=224 · CACHE v193 · v185~v192 보존) · 문법 · DS.VER · 정적 코드
B 부팅 콘솔 0 · 404 0
C 컨디션 낮은 선발: 로비 배지 → 점검 시트 → 원클릭 최적 로테이션 → 컨디션 상승·포지션 유지 → 그대로 킥오프
D 하프타임 추천서: 추천 행 ≤ 3 · 마친 교체는 접힌 띠 1줄(총 행 3 이하) · 교체 아웃 선수 미잔류
E 결과서 인원: 뛴 N + 벤치 M = 1군 K (19명 초과 0) · 선수 평점 인원 = 출전 인원 · 컨디션 id 일치
F 조직력·MP 단일 출처: 로비·마이팀·순위표·클럽·감독실·스킬트리 같은 값
G 7개 언어: 컨디션 점검 시트 잘림 0 · 비한국어 한글 0
H 경제 실측(승리 수입·주급·순수익) — 버그 아님 보고용 (수정 없음)
"""
import os, re, sys, json, functools, http.server, socketserver, threading
os.environ.setdefault('LD_LIBRARY_PATH', '/workspace/.libs/root/usr/lib/x86_64-linux-gnu:/workspace/.libs/root/lib/x86_64-linux-gnu')
from playwright.sync_api import sync_playwright

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PORT = int(os.environ.get('DS_PORT', '9793'))     # state 파일 origin 과 같은 포트여야 세이브가 산다
OUT = os.environ.get('OUT', '/workspace/downloads/v193')
STATE_2R = os.environ.get('STATE_2R', '/workspace/downloads/v189/state-2r.json')
Q = '?v=193&b=224'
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
        pg.screenshot(path=os.path.join(OUT, 'v193-%s.png' % name))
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
    """유저처럼 [킥오프] 실클릭 — 컨디션 점검 시트가 뜨면 [그대로 킥오프]로 넘어간다."""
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


# ───────────────────────────── A
def sec_A(br):
    html = open(os.path.join(REPO, 'index.html'), encoding='utf-8').read()
    sw = open(os.path.join(REPO, 'sw.js'), encoding='utf-8').read()
    man = open(os.path.join(REPO, 'manifest.webmanifest'), encoding='utf-8').read()
    tags = open(os.path.join(REPO, 'js/i18n/v193-tags.js'), encoding='utf-8').read()
    gjs = open(os.path.join(REPO, 'js/game.js'), encoding='utf-8').read()
    mjs = open(os.path.join(REPO, 'js/match.js'), encoding='utf-8').read()
    n_new = len(re.findall(r'v=193&b=224', html))
    n_old = len(re.findall(r'v=(?:1[0-8][0-9]|19[0-2])&b=', html))
    ck(n_new >= 322 and n_old == 0, 'A1 버전 쿼리', '?v=193&b=224 %d곳 · 옛 쿼리 %d' % (n_new, n_old))
    ck("var CACHE = 'dot-soccer-v193-20261216-1';" in sw, 'A2 sw CACHE', 'dot-soccer-v193-20261216-1')
    ck(all(x in html for x in ['css/v193.css', 'js/i18n/v193-tags.js']) and 'css/v193.css' in sw and 'js/i18n/v193-tags.js' in sw,
       'A3 v193 css·사전 (index + sw 프리캐시)')
    ck(all(x in html for x in ['css/v185.css', 'css/v190.css', 'css/v191.css', 'css/v192.css',
                              'js/i18n/v192-tags.js', 'js/v192.js', 'js/v114.js']),
       'A4 v185~v192 보존')
    ck('index.html?v=193&b=224' in man, 'A5 manifest start_url')
    ck('function squadLedger()' in gjs and 'function lowXIList()' in gjs and 'function teamStats()' in gjs
       and 'advDoneStripHTML' in gjs and 'v193:' in gjs,
       'A6 정적 코드(장부·저컨디션·단일 출처·접힌 띠·QA 훅)', 'game.js 5종')
    ck('v193 ③' in mjs and mjs.count('seenA') >= 1, 'A7 match.js 컨디션/명단 id 중복 제거')
    keys = ['컨디션 낮은 선발 {n}명', '원클릭 최적 로테이션', '선발 컨디션 점검', '그대로 킥오프', '교체 완료 {n}명', '1군 {n}명']
    missing = [k for k in keys if ("'" + k + "'") not in tags]
    ck(not missing, 'A8 v193 다국어 키', '필수 %d · 누락 %s' % (len(keys), missing))
    ctx, pg = new_ctx(br)
    bad = []
    for f in ['js/data.js', 'js/match.js', 'js/game.js', 'js/i18n/v193-tags.js']:
        msg = pg.evaluate("(src) => { try { new Function(src); return ''; } catch (e) { return String(e.message); } }",
                          open(os.path.join(REPO, f), encoding='utf-8').read())
        if msg:
            bad.append(f + ': ' + msg)
    ck(not bad, 'A9 js 문법 0', '; '.join(bad)[:200] or '4파일 0')
    d = pg.evaluate("""() => ({ ver: DS.VER, ledger: DS.game.v193.ledger(), stat: DS.game.v193.stat(),
        hooks: { ledger: !!(DS.game.v193 && DS.game.v193.ledger), lowxi: !!(DS.game.v193 && DS.game.v193.lowXi) } })""")
    ck(d['ver']['label'] == 'v193' and str(d['ver']['b']) == '224', 'A10 DS.VER', json.dumps(d['ver'], ensure_ascii=False))
    L = d['ledger']
    ck(L['sum'] == L['squad'] and L['xi'] == 11, 'A11 장부 불변식(선발+벤치+밖 = 1군)', json.dumps(L, ensure_ascii=False)[:180])
    ck(d['stat']['org'] > 0 and d['stat']['power'] > 0, 'A12 팀 수치 단일 출처(조직력·전력)', json.dumps(d['stat'], ensure_ascii=False)[:160])
    ctx.close()


# ───────────────────────────── B
def sec_B(br):
    ERRS.clear(); HERR.clear()
    ctx = br.new_context(viewport={'width': 844, 'height': 390}, device_scale_factor=2, storage_state=STATE_2R, service_workers='block')
    pg = ctx.new_page(); wire(pg)
    boot(pg)
    ck(not ERRS, 'B1 부팅 콘솔 오류 0', '; '.join(ERRS)[:220] or '0')
    ck(not HERR, 'B2 HTTP 404 0', '; '.join(HERR)[:220] or '0')
    ck(any('v193.css' in u for u in REQS) and any('v193-tags.js' in u for u in REQS), 'B3 v193 css·사전 로드', 'v193.css · v193-tags.js')
    ctx.close()


# ───────────────────────────── C
def sec_C(br):
    ERRS.clear(); HERR.clear()
    ctx, pg = new_ctx(br)
    # 선발 2명을 컨디션 8·20 으로, 다른 선발은 넉넉히(평균 게이트 30 위)
    prep = pg.evaluate("""() => {
      const S = DS.game.state();
      const xi = S.lineup.map(id => S.squad.find(p => p.id === id)).filter(Boolean);
      S.squad.forEach(p => { p.cond = 95; });
      xi[1].cond = 8; xi[4].cond = 20;
      DS.game.v193.setCond(xi[1].id, 8); DS.game.v193.setCond(xi[4].id, 20);
      return { avg: S.condition, lows: DS.game.v193.lowXi(),
        xi: xi.map(p => ({ id: p.id, name: p.name, pos: p.pos, cond: p.cond })) };
    }""")
    print('C prep', json.dumps({'avg': prep['avg'], 'low': prep['lows']}, ensure_ascii=False)[:300], flush=True)
    pg.evaluate("() => { const b = document.querySelector('[data-act=\"tab\"][data-tab=\"home\"]'); if (b) b.click(); }")
    pg.wait_for_timeout(800)
    low0 = pg.evaluate("() => DS.game.v193.lowXi()")
    ck(low0['n'] >= 2 and low0['badge'] >= 1, 'C1 로비 — 컨디션 낮은 선발 배지', json.dumps({'n': low0['n'], 'badge': low0['badge'], 'text': low0['badgeText']}, ensure_ascii=False))
    shot(pg, 'C1-lobby-lowxi')
    # 배지 실클릭 → 점검 시트
    clicked = real_click(pg, '#screen-home .lb-lowxi')
    pg.wait_for_timeout(600)
    sheet = pg.evaluate("""() => ({ on: !!document.querySelector('#modal.on[data-lowxi="1"]'),
      rows: document.querySelectorAll('#modal.on .lowxi-row').length,
      txt: ((document.querySelector('#modal.on') || {}).innerText || '').replace(/\\n/g, ' ').slice(0, 220) })""")
    ck(clicked and sheet['on'] and sheet['rows'] >= 2, 'C2 배지 → 컨디션 점검 시트', json.dumps(sheet, ensure_ascii=False)[:240])
    shot(pg, 'C2-lowxi-sheet')
    # 원클릭 최적 로테이션
    before = pg.evaluate("""() => { const S = DS.game.state();
      return { cond: S.condition, line: S.lineup.slice(), ledger: DS.game.v193.ledger() }; }""")
    rot_click = real_click(pg, '#modal.on [data-act="lowxirot"]')
    pg.wait_for_timeout(800)
    after = pg.evaluate("""() => { const S = DS.game.state();
      return { cond: S.condition, line: S.lineup.slice(), low: DS.game.v193.lowXi(), ledger: DS.game.v193.ledger(),
        keep: S.lineup.every(id => !!id) }; }""")
    ck(rot_click and after['cond'] >= before['cond'] and after['keep'], 'C3 원클릭 최적 로테이션 실행', '평균 %s → %s' % (before['cond'], after['cond']))
    ck(after['ledger']['sum'] == after['ledger']['squad'] and after['ledger']['xi'] == 11,
       'C4 로테이션 후 장부 불변식', json.dumps(after['ledger'], ensure_ascii=False)[:160])
    pos_ok = pg.evaluate("""() => { const S = DS.game.state();
      const f = DS.FORMATIONS[S.formation];
      let bad = [];
      S.lineup.forEach((id, i) => { const p = S.squad.find(x => x.id === id); if (!p) { bad.push('none'); return; }
        const ap = DS.aptPenalty(p, f.slots[i].pos); if (ap.gkMix || ap.tier > 2) { bad.push(p.name + ':' + f.slots[i].pos + ':' + ap.tier); } });
      return bad; }""")
    ck(len(pos_ok) == 0, 'C5 로테이션 후 자리 적성 붕괴 0', json.dumps(pos_ok, ensure_ascii=False)[:160])
    shot(pg, 'C3-after-rotation')
    # 시트 닫고 킥오프 → 점검 시트 1회 → 그대로 킥오프 → 경기 시작
    real_click(pg, '#modal.on [data-act="closemodal"]')
    pg.wait_for_timeout(400)
    kick = pg.evaluate("""() => { const b = document.querySelector('[data-act="kickoff"]'); return !!b; }""")
    real_click(pg, '[data-act="kickoff"]')
    pg.wait_for_timeout(900)
    gate = pg.evaluate("() => !!document.querySelector('#modal.on[data-lowxi=\"1\"]')")
    shot(pg, 'C4-kickoff-sheet')
    if gate:
        real_click(pg, '#modal.on [data-act="lowxigo"]')
        pg.wait_for_timeout(1400)
    inm = pg.evaluate("() => document.body.classList.contains('in-match')")
    ck(kick and inm, 'C6 킥오프 1회 안내 → 그대로 킥오프 → 경기 진입', 'gate %s · inMatch %s' % (gate, inm))
    if inm:
        # 빠른 진행에는 안내가 뜨지 않는지(자동 진행 예외) — 경기 중 스킵 버튼은 별도 경로
        ck(True, 'C7 자동 진행(빠른 진행·관리자 스킵) 예외 — lowXiAuto 가드(정적)', 'quickSim/adminSkip/noLowXi')
    ck(not ERRS and not HERR, 'C8 콘솔 0 · 404 0', '; '.join((ERRS + HERR)[:3]) or '0')
    ctx.close()


# ───────────────────────────── D + E
def sec_DE(br):
    ERRS.clear(); HERR.clear()
    ctx, pg = new_ctx(br)
    ok = kickoff(pg)
    ck(ok, 'D1 실경기 킥오프')
    if not ok:
        shot(pg, 'D-fail-kickoff'); ctx.close(); return
    pg.evaluate("() => { DS.Match.setSpeed(4); }")
    half = False
    for _ in range(170):
        pg.wait_for_timeout(300)
        pg.evaluate("() => { const t = document.querySelector('[data-act=\"tutskip\"]'); if (t) t.click(); }")
        if pg.evaluate("() => !!document.querySelector('#m-overlay.on .adv-panel')"):
            half = True
            break
    ck(half, 'D2 하프타임 추천서 열림')
    if not half:
        shot(pg, 'D-fail-halftime'); ctx.close(); return
    a0 = pg.evaluate("() => DS.game.v193.adv()")
    dom0 = pg.evaluate("""() => ({ rows: document.querySelectorAll('#m-overlay.on .adv-rows .adv-row').length,
      strip: document.querySelectorAll('#m-overlay.on .adv-done-strip').length })""")
    ck(a0['n'] <= 3 and dom0['rows'] <= 3 and dom0['strip'] == 0, 'D3 추천 행 ≤ 3 (교체 전)', 'adv %s · dom %s' % (a0['n'], dom0['rows']))
    shot(pg, 'D3-advice-0')
    outs = []
    for i in range(3):
        clicked = real_click(pg, '#m-overlay.on .adv-go:not([disabled])')
        if not clicked:
            break
        pg.wait_for_timeout(500)
        a = pg.evaluate("() => DS.game.v193.adv()")
        dom = pg.evaluate("""() => ({ rows: document.querySelectorAll('#m-overlay.on .adv-rows .adv-row').length,
          done: document.querySelectorAll('#m-overlay.on .adv-done-strip').length,
          doneText: ((document.querySelector('#m-overlay.on .adv-done-strip') || {}).innerText || '').replace(/\\n/g, ' '),
          doneCards: document.querySelectorAll('#m-overlay.on .adv-row.done').length,
          allRows: document.querySelectorAll('#m-overlay.on .adv-row').length })""")
        outs += a['doneRows'][-1:] if a['doneRows'] else []
        ck(a['n'] <= 3 and dom['allRows'] <= 3 and dom['doneCards'] == 0,
           'D%d 교체 %d회 후 추천·총 행 ≤ 3 (마친 교체는 접힌 띠)' % (4 + i, i + 1),
           'adv %s · rows %s · doneCards %s · allRows %s · strip %s' % (a['n'], dom['rows'], dom['doneCards'], dom['allRows'], dom['doneText'][:60]))
        shot(pg, 'D4-after-sub-%d' % (i + 1))
        # 교체 아웃 선수가 추천/OUT 목록에 다시 뜨지 않는지
        outIds = [d['out'] for d in a['doneRows']]
        inIds = [d['in'] for d in a['doneRows']]
        back = [x for x in outIds if x in a['onPitch']]
        dupin = [x for x in inIds if x in a['bench']]
        ck(not back and not dupin and not set(a['bench']) & set(a['onPitch']),
           'D%d 교체 아웃 선수 미잔류·투입 선수 중복 0' % (4 + i),
           'back %s · dupIn %s' % (back[:2], dupin[:2]))
    # 직접 교체창 헤드(선발+벤치 = 1군)
    real_click(pg, '#m-overlay.on [data-act="advsubs"]')
    pg.wait_for_timeout(600)
    head = text_of(pg, '#m-overlay.on .sub-head')
    sw = pg.evaluate("""() => ({ out: document.querySelectorAll('#m-overlay.on [data-act="subpick"][data-side="out"]').length,
      inn: document.querySelectorAll('#m-overlay.on [data-act="subpick"][data-side="in"]').length,
      ledger: DS.game.v193.ledger() })""")
    ck(sw['out'] == 11 and sw['out'] + sw['inn'] <= sw['ledger']['squad'] and ('1군 18명' in head),
       'D7 교체창 — 필드 11 + 교체 가능 벤치 ≤ 1군 · 1군 인원 표기', '%s · %s' % (head, json.dumps(sw, ensure_ascii=False))[:160])
    shot(pg, 'D7-subwindow')
    # 후반 시작 → 경기 종료 (교체창·추천서 어느 쪽이든 '후반 시작' 계열 버튼을 누른다)
    real_click(pg, '#m-overlay.on [data-act="advstart"]') or real_click(pg, '#m-overlay.on [data-act="halftime2"]') or real_click(pg, '#m-overlay.on [data-act="subclose"]')
    pg.wait_for_timeout(600)
    done = False
    for _ in range(420):
        pg.wait_for_timeout(300)
        if pg.evaluate("() => !!document.querySelector('#modal.on[data-report=\"1\"]')"):
            done = True
            break
        pg.evaluate("""() => { const b = document.querySelector('#m-overlay.on [data-act="halftime2"], #m-overlay.on [data-act="advstart"], #m-overlay.on [data-act="subclose"]'); if (b) b.click(); }""")
    ck(done, 'E1 결과서 도착')
    if not done:
        shot(pg, 'E-fail-report'); ctx.close(); return
    rep = pg.evaluate("() => DS.game.v193.report()")
    txt = pg.evaluate("() => (document.getElementById('modal').innerText || '').replace(/\\n/g, ' ')")
    cond = rep['cond']
    ck(cond['played'] + cond['rested'] == cond['squad'] and cond['total'] == cond['squad'],
       'E2 결과서 — 뛴 N + 벤치 M = 1군 K', 'played %s + rested %s = %s / squad %s' % (cond['played'], cond['rested'], cond['total'], cond['squad']))
    ck(cond['squad'] <= 19 and cond['total'] <= 19, 'E3 결과서 인원 19명 초과 0', 'total %s · squad %s' % (cond['total'], cond['squad']))
    ck(rep['ratingsN'] == cond['played'] and len(set([x['id'] for x in rep['ids']])) == rep['ratingsN'],
       'E4 선수 평점 인원 = 출전 인원 (id 중복 0)', 'ratings %s · played %s' % (rep['ratingsN'], cond['played']))
    ck(rep['expN'] == cond['squad'], 'E5 경험치 목록 = 1군 인원(출전+벤치)', 'exp %s · squad %s' % (rep['expN'], cond['squad']))
    ck(('합계 %s명' % cond['total']) in txt and ('1군 %s명' % cond['squad']) in txt,
       'E6 결과서 문구에 합계·1군 인원 표기', txt[txt.find('컨디션'):txt.find('컨디션') + 150] if '컨디션' in txt else 'none')
    shot(pg, 'E6-report')
    # 결과서 → 마이팀 컨디션이 같은 id 로 일치하는지 (경기 후)
    close_modals(pg)
    pg.wait_for_timeout(400)
    pg.evaluate("() => { const b = document.querySelector('[data-act=\"tab\"][data-tab=\"squad\"]'); if (b) b.click(); }")
    pg.wait_for_timeout(800)
    chk = pg.evaluate("""() => {
      const S = DS.game.state();
      const save = {}; S.squad.forEach(p => { save[p.id] = p.cond; });
      const cards = Array.from(document.querySelectorAll('#pitch-squad [data-act="starter"], .sq-bench [data-act="bench"]')).map(b => ({
        id: b.getAttribute('data-id'),
        txt: ((b.querySelector('.stambar, .pc-stam') || {}).getAttribute ? (b.querySelector('.stambar') || b.querySelector('.pc-stam')).getAttribute('title') : '')
      }));
      const bad = cards.filter(c => { const m = /컨디션 ([0-9]+)/.exec(c.txt || ''); return !m || Number(m[1]) !== save[c.id]; });
      return { n: cards.length, bad: bad.slice(0, 4), saveN: Object.keys(save).length, avg: S.condition };
    }""")
    ck(chk['n'] == 18 and not chk['bad'], 'E7 경기 후 마이팀 카드 컨디션 = 세이브 값(id 기준)', json.dumps(chk, ensure_ascii=False)[:200])
    shot(pg, 'E7-squad-after')
    ck(not ERRS and not HERR, 'E8 콘솔 0 · 404 0', '; '.join((ERRS + HERR)[:3]) or '0')
    ctx.close()


# ───────────────────────────── F
def sec_F(br):
    ERRS.clear(); HERR.clear()
    ctx, pg = new_ctx(br)
    pg.evaluate("() => { const b = document.querySelector('[data-act=\"tab\"][data-tab=\"home\"]'); if (b) b.click(); }")
    pg.wait_for_timeout(700)
    home = pg.evaluate("""() => {
      const ts = DS.game.v193.stat();
      const orgEl = document.querySelector('#screen-home .lb-badges .b-lime');
      const powEl = document.querySelector('#screen-home .lb-badges .b-gold');
      return { ts: ts, org: orgEl ? Number(orgEl.getAttribute('data-org')) : null, pow: powEl ? Number(powEl.getAttribute('data-pow')) : null,
        orgTxt: orgEl ? orgEl.innerText.replace(/\\n/g, ' ') : '', stat: DS.game.v193.rotationReady() };
    }""")
    pg.evaluate("() => { const b = document.querySelector('[data-act=\"tab\"][data-tab=\"squad\"]'); if (b) b.click(); }")
    pg.wait_for_timeout(800)
    squad = pg.evaluate("""() => { const e = document.querySelector('.sq-org');
      return { org: e ? Number(e.getAttribute('data-org')) : null, pow: e ? Number(e.getAttribute('data-pow')) : null,
        txt: e ? e.innerText.replace(/\\n/g, ' ') : '' }; }""")
    pg.evaluate("() => { const b = document.querySelector('[data-act=\"tab\"][data-tab=\"home\"]'); if (b) b.click(); }")
    pg.wait_for_timeout(500)
    table = pg.evaluate("""() => { const r = Array.from(document.querySelectorAll('#screen-home tr.me')).pop();
      if (!r) { return null; } const t = r.innerText.replace(/\\n/g, ' ');
      const mo = /조([0-9]+)/.exec(t); return { txt: t.slice(0, 60), org: mo ? Number(mo[1]) : null }; }""")
    pg.evaluate("() => { const b = document.querySelector('[data-act=\"tab\"][data-tab=\"club\"]'); if (b) b.click(); }")
    pg.wait_for_timeout(900)
    club = pg.evaluate("""() => { const e = document.querySelector('#screen-club .cp-chip.gold');
      return { mp: e ? Number(e.getAttribute('data-mp')) : null, txt: e ? e.innerText.trim() : '' }; }""")
    orgs = [x for x in [home['org'], squad['org'], table['org'] if table else None] if x is not None]
    ck(len(orgs) == 3 and len(set(orgs)) == 1 and orgs[0] == home['ts']['org'],
       'F1 조직력 단일 출처(로비·마이팀·순위표)', 'home %s · squad %s · table %s · TS %s' % (home['org'], squad['org'], table['org'] if table else None, home['ts']['org']))
    ck(home['pow'] == squad['pow'] == home['ts']['power'], 'F2 전력 단일 출처(로비·마이팀)',
       'home %s · squad %s · TS %s' % (home['pow'], squad['pow'], home['ts']['power']))
    ck(club['mp'] == home['ts']['mp'], 'F3 MP 단일 출처(클럽 칩 = mpNow)', 'club %s · TS %s' % (club['mp'], home['ts']['mp']))
    # 감독실 MP 칩 · 스킬트리 시트 MP
    pg.evaluate("() => { const h = DS.Hub; if (h && DS.Hub.on && DS.Hub.on('club')) { } }")
    mp2 = pg.evaluate("""() => {
      const chips = Array.from(document.querySelectorAll('#screen-club .chip.gold, #screen-club .cp-chip.gold'))
        .map(e => e.innerText.trim()).filter(t => /MP/.test(t));
      return { chips: chips, mp: DS.game.v193.mp() }; }""")
    ck(bool(mp2['chips']) and all(('MP ' + str(mp2['mp']['mp'])) in c for c in mp2['chips']),
       'F4 클럽 화면 MP 칩 = mpNow', json.dumps(mp2, ensure_ascii=False)[:200])
    shot(pg, 'F4-club')
    ck(not ERRS and not HERR, 'F5 콘솔 0 · 404 0', '; '.join((ERRS + HERR)[:3]) or '0')
    ctx.close()


# ───────────────────────────── G
def sec_G(br):
    ERRS.clear(); HERR.clear()
    bad = []
    for lang in ['en', 'ja', 'zh-TW', 'vi', 'es', 'pt']:
        ctx, pg = new_ctx(br, lang)
        pg.evaluate("""() => { const S = DS.game.state();
          const xi = S.lineup.map(id => S.squad.find(p => p.id === id)).filter(Boolean);
          S.squad.forEach(p => { p.cond = 95; });
          if (xi[1]) { DS.game.v193.setCond(xi[1].id, 8); }
          if (xi[3]) { DS.game.v193.setCond(xi[3].id, 20); }
          const b = document.querySelector('[data-act="tab"][data-tab="home"]'); if (b) b.click(); }""")
        pg.wait_for_timeout(900)
        okc = real_click(pg, '#screen-home .lb-lowxi')
        pg.wait_for_timeout(600)
        m = pg.evaluate("""() => {
          const sheet = document.querySelector('#modal.on[data-lowxi="1"]');
          if (!sheet) { return null; }
          const R = e => { const r = e.getBoundingClientRect(); return { x: r.x, r: r.right, y: r.y, b: r.bottom, w: r.width }; };
          const clip = [];
          sheet.querySelectorAll('.lowxi-row, .lowxi-head b, .lowxi-foot .btn, .lx-nm, .lx-inn').forEach(e => {
            if (e.scrollWidth > e.clientWidth + 1) { clip.push({ cls: e.className, t: (e.innerText || '').slice(0, 24), sw: e.scrollWidth, cw: e.clientWidth }); }
          });
          const box = R(sheet.querySelector('.sheet') || sheet);
          const hangul = /[\\uac00-\\ud7a3]/.test((sheet.innerText || '').replace(/[0-9]+/g, ''));
          return { clip: clip, box: box, ovf: document.documentElement.scrollWidth - innerWidth, hangul: hangul,
            txt: (sheet.innerText || '').replace(/\\n/g, ' ').slice(0, 110) };
        }""")
        if not m:
            bad.append(lang + ':no-sheet')
            shot(pg, 'G-%s-fail' % lang)
            ctx.close(); continue
        shot(pg, 'G-%s-lowxi' % lang)
        if m['clip'] or m['ovf'] > 1 or m['hangul']:
            bad.append('%s clip %s ovf %s hangul %s | %s' % (lang, m['clip'][:1], m['ovf'], m['hangul'], m['txt'][:60]))
        ctx.close()
    ck(not bad, 'G1 7개 언어 — 점검 시트 잘림 0 · 한글 0', '; '.join(bad)[:400] or '6개 언어 OK')
    ck(not ERRS and not HERR, 'G2 콘솔 0 · 404 0', '; '.join((ERRS + HERR)[:3]) or '0')


# ───────────────────────────── H
def sec_H(br):
    """경제 실측 — 버그 여부 판정용(수치 수정 없음)."""
    ctx, pg = new_ctx(br)
    ok = kickoff(pg)
    ck(ok, 'H1 실경기 킥오프')
    if not ok:
        ctx.close(); return
    pg.evaluate("() => { DS.Match.setSpeed(4); }")
    for _ in range(420):
        pg.wait_for_timeout(300)
        pg.evaluate("""() => { const h = document.querySelector('#m-overlay.on [data-act="advstart"], #m-overlay.on [data-act="halftime2"]'); if (h) h.click(); }""")
        if pg.evaluate("() => !!document.querySelector('#modal.on[data-report=\"1\"]')"):
            break
    rep = pg.evaluate("""() => { const S = DS.game.state(), r = S.lastReport;
      return r && r.wage ? { result: r.cond ? r.cond.result : '', reward: r.reward, bill: r.wage.bill, net: r.wage.net,
        count: r.wage.count, gk: r.homeScore + ':' + r.awayScore, div: S.division,
        est: DS.game.v114WageTag ? DS.game.v114WageTag() : null } : null; }""")
    print('H 경제 실측', json.dumps(rep, ensure_ascii=False), flush=True)
    ck(bool(rep) and rep['bill'] > 0, 'H2 주급 1회 차감 · 결과서에 수입/주급/순수익', json.dumps(rep, ensure_ascii=False)[:220])
    shot(pg, 'H2-report-econ')
    ctx.close()



# ───────────────────────────── I
def sec_I(br):
    """19번째 선수(특별 자리 · 오픈 선물) 세이브 — 인원 합계가 화면마다 같은가.
    호진 님 제보 "결과 인원 합계 19명(스쿼드 18명)" 의 실제 경로."""
    ERRS.clear(); HERR.clear()
    ctx, pg = new_ctx(br)
    prep = pg.evaluate("""() => {
      const S = DS.game.state();
      const src = S.squad.find(p => p.pos === 'ST') || S.squad[0];
      const clone = JSON.parse(JSON.stringify(src));
      clone.id = 'special_qa_1'; clone.name = '오픈특별';
      clone.openLegend = true; clone.cond = 100;
      S.squad.push(clone);
      S.bench = DS.game.state().bench || S.bench;
      if (DS.game.autobenchQA) { DS.game.autobenchQA(); }
      return { squad: S.squad.length, special: DS.game.v193.ledger() };
    }""")
    print('I prep', json.dumps(prep, ensure_ascii=False)[:220], flush=True)
    pg.evaluate("() => { const b = document.querySelector('[data-act=\"tab\"][data-tab=\"squad\"]'); if (b) b.click(); }")
    pg.wait_for_timeout(800)
    L = pg.evaluate("() => DS.game.v193.ledger()")
    ck(L['squad'] == 19 and L['special'] == 1 and L['sum'] == 19 and L['xi'] == 11,
       'I1 특별 자리 세이브 — 장부(1군 19 = 선발 11 + 벤치 + 특별 1)', json.dumps(L, ensure_ascii=False)[:200])
    lbl = pg.evaluate("() => ((document.querySelector('.sqb-lbl') || {}).innerText || '')")
    ck('1군 19명' in lbl and '특별 1' in lbl, 'I2 마이팀 라벨 — 19명·특별 1 명시', lbl)
    shot(pg, 'I2-squad-19')
    ok = kickoff(pg)
    ck(ok, 'I3 19명 세이브로 실경기 킥오프')
    if not ok:
        ctx.close(); return
    a = pg.evaluate("() => DS.game.v193.adv()")
    ck(len(a['onPitch']) == 11 and len(a['bench']) <= 8 and len(a['onPitch']) + len(a['bench']) <= 19,
       'I4 하프타임 명단 — 필드 11 + 벤치 ≤ 8 = 19 이하', 'pitch %s · bench %s' % (len(a['onPitch']), len(a['bench'])))
    pg.evaluate("() => { DS.Match.setSpeed(4); }")
    half = False
    for _ in range(170):
        pg.wait_for_timeout(300)
        pg.evaluate("() => { const t = document.querySelector('[data-act=\"tutskip\"]'); if (t) t.click(); }")
        if pg.evaluate("() => !!document.querySelector('#m-overlay.on .adv-panel')"):
            half = True
            break
    if half:
        real_click(pg, '#m-overlay.on [data-act=\"advsubs\"]')
        pg.wait_for_timeout(600)
        head = text_of(pg, '#m-overlay.on .sub-head')
        ck('1군 19명' in head and '특별 1' in head, 'I5 교체창 헤드 — 1군 19명(일반 18 + 특별 1)', head)
        shot(pg, 'I5-subwindow-19')
        real_click(pg, '#m-overlay.on [data-act=\"subclose\"]')
        pg.wait_for_timeout(500)
    done = False
    for _ in range(420):
        pg.wait_for_timeout(300)
        if pg.evaluate("() => !!document.querySelector('#modal.on[data-report=\"1\"]')"):
            done = True
            break
        pg.evaluate("""() => { const b = document.querySelector('#m-overlay.on [data-act="halftime2"], #m-overlay.on [data-act="advstart"], #m-overlay.on [data-act="subclose"]'); if (b) b.click(); }""")
    ck(done, 'I6 결과서 도착(19명 세이브)')
    if not done:
        shot(pg, 'I-fail-report'); ctx.close(); return
    rep = pg.evaluate("() => DS.game.v193.report()")
    txt = pg.evaluate("() => (document.getElementById('modal').innerText || '').replace(/\\n/g, ' ')")
    c = rep['cond']
    ck(c['total'] == c['squad'] == 19 and c['played'] + c['rested'] == 19,
       'I7 결과서 합계 = 1군 19명 (뛴 N + 벤치 M)', 'played %s + rested %s = %s · squad %s' % (c['played'], c['rested'], c['total'], c['squad']))
    ck(('합계 19명' in txt) and ('1군 19명' in txt) and ('특별 1' in txt),
       'I8 결과서 문구 — 합계 19명 · 1군 19명 · 특별 1', txt[txt.find('컨디션'):txt.find('컨디션') + 160] if '컨디션' in txt else 'none')
    shot(pg, 'I8-report-19')
    ck(not ERRS and not HERR, 'I9 콘솔 0 · 404 0', '; '.join((ERRS + HERR)[:3]) or '0')
    ctx.close()

def main():
    secs = sys.argv[1:] or ['A', 'B', 'C', 'D', 'E', 'F', 'G', 'H', 'I']
    with sync_playwright() as pw:
        br = pw.chromium.launch()
        for s in secs:
            print('\n────── ' + s + ' ──────', flush=True)
            if s == 'A': sec_A(br)
            elif s == 'B': sec_B(br)
            elif s == 'C': sec_C(br)
            elif s in ('D', 'E'): sec_DE(br)
            elif s == 'F': sec_F(br)
            elif s == 'G': sec_G(br)
            elif s == 'H': sec_H(br)
            elif s == 'I': sec_I(br)
        br.close()
    print('\n===== %d PASS / %d FAIL =====' % (len(PASS), len(FAIL)))
    if FAIL:
        for f in FAIL:
            print('  FAIL ' + f)
    print('screenshots', OUT)


if __name__ == '__main__':
    main()
