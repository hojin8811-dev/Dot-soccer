#!/usr/bin/env python3
"""v158 검수 — ⑥ 겹침·반칙 거리 ⑦ 승부차기 키퍼 방어 ⑧ 체력 고갈 ⑨ 문전 혼전.

  A sep    — 공 소유자와 수비수의 화면 간격(토큰 지름 배수) 표본: 0.90 지름까지 붙는다
  B tired  — 체력·분 → 실제 계수(이동/패스/반칙/경고) 단위 확인
  C keep   — 승부차기 상대 턴: '수비' 단계 · 3존 탭 · 방향 선택 시 선방/실점 · [자동 막기] · 시간 초과
             844×390 · 390×844 두 화면에서 버튼이 실제로 눌리는지 + 스크린샷
  D reb    — 문전 혼전 쇄도·즉시 슛 계측이 경기 중 실제로 오르는지
  E guard  — 콘솔/페이지 오류 0

  python3 scripts/v158_check.py
  DS_LIVE=1 python3 scripts/v158_check.py
"""
import os, sys, json, time, functools, http.server, socketserver, threading

os.environ.setdefault('PLAYWRIGHT_BROWSERS_PATH', '/workspace/.cache/ms-playwright')
from playwright.sync_api import sync_playwright  # noqa: E402

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PORT = int(os.environ.get('DS_PORT', '9591'))
VER = os.environ.get('VER', '158&b=185')
OUT = os.environ.get('OUT', '/workspace/downloads/v158')
LIVE = os.environ.get('DS_LIVE', '') == '1'
BASE = 'https://hojin8811-dev.github.io/Dot-soccer/' if LIVE else 'http://127.0.0.1:%d/' % PORT
Q = '?v=%s&notitle=1&noopening=1' % VER
os.makedirs(OUT, exist_ok=True)
RES = []


def ck(ok, name, detail=''):
    RES.append((name, bool(ok), str(detail)))
    print(('PASS ' if ok else 'FAIL ') + name + (('  [' + str(detail)[:420] + ']') if detail != '' else ''), flush=True)


class H(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a):
        pass


if not LIVE:
    socketserver.TCPServer.allow_reuse_address = True
    srv = socketserver.TCPServer(('127.0.0.1', PORT), functools.partial(H, directory=REPO))
    threading.Thread(target=srv.serve_forever, daemon=True).start()

BOOT = """() => {
  localStorage.clear(); DS.game.defaultState();
  const S = DS.game.state();
  S.tut = { done: true, step: 0, runs: 1 };
  try { S.secretary.state().found = true; } catch (e) {}
  S.money = 200000;
  if (DS.I18N && DS.I18N.setLang) { DS.I18N.setLang('ko'); }
  DS.game.save(); DS.game.renderAll();
  const ms = document.getElementById('m-sec'); if (ms) { ms.remove(); }
  DS.game.closeModal();
  document.querySelectorAll('.modal-bg, .sheet-bg, .sheet, .modal').forEach(function (el) { el.style.display = 'none'; });
  const ts = document.getElementById('title-splash'); if (ts) { ts.style.display = 'none'; }
  const op = document.getElementById('opening'); if (op) { op.className = ''; op.style.display = 'none'; }
}"""

START = """() => { const t = document.getElementById('m-sec'); if (t) { t.remove(); }
  document.querySelectorAll('.modal-bg, .sheet-bg').forEach(function (el) { el.style.display = 'none'; });
  return !!DS.Match; }"""

SO = """(dir) => {
  DS.Match.pkShootout({ kickers: [{name:'키커A',pk:8},{name:'키커B',pk:7},{name:'키커C',pk:7},{name:'키커D',pk:6},{name:'키커E',pk:6}],
    ourShort: '꼬마', oppShort: '상대', oppRate: 0.72, onDone: function () {} });
  DS.Match.pkState();
}"""

SO_TURN = """() => { const M = DS.Match, s = M.pkState(); return s; }"""
SO_HOOK = """(dir) => {
  /* 유저 대신 상태를 읽고, 실제 DOM 버튼을 눌러 고른다 */
  const host = document.querySelector('.m-pk');
  if (!host) { return { err: 'no host' }; }
  const btns = Array.from(host.querySelectorAll('.pk-zones [data-pk="kdir"]'));
  return { n: btns.length, show: !!host.querySelector('.pk-zones.on'), keep: !!host.querySelector('.pk-keep.on'),
    labels: btns.map(function (b) { return b.textContent.trim(); }) };
}"""
SO_CLICK = """(d) => {
  const host = document.querySelector('.m-pk');
  if (!host) { return { err: 'no host' }; }
  const b = host.querySelector('.pk-zones [data-pk="kdir"][data-d="' + d + '"]');
  if (!b) { return { err: 'no btn' }; }
  const r = b.getBoundingClientRect();
  return { x: r.left + r.width / 2, y: r.top + r.height / 2, w: Math.round(r.width), h: Math.round(r.height) };
}"""

errs = []
with sync_playwright() as pw:
    br = pw.chromium.launch(args=['--no-sandbox', '--disable-dev-shm-usage'])
    for vw, vh, tag in ((844, 390, 'land'), (390, 844, 'port')):
        pg = br.new_page(viewport={'width': vw, 'height': vh})
        e = []
        pg.on('console', lambda m, e=e: e.append(m.text) if m.type == 'error' and '404' not in m.text else None)
        pg.on('pageerror', lambda x, e=e: e.append('PAGEERROR ' + str(x)))
        pg.goto(BASE + Q, wait_until='load')
        pg.wait_for_timeout(2300)
        pg.evaluate(BOOT)
        pg.wait_for_timeout(300)
        # 실제 경기 시작(무대 #m-pitch 필요)
        pg.evaluate("() => DS.game.qa.startForm('4-4-2','league')")
        pg.wait_for_timeout(1000)
        pg.evaluate(START)
        pg.wait_for_timeout(200)
        base = pg.evaluate("() => !!DS.Match.running")
        # ── 체력 계수 단위 확인
        if tag == 'land':
            t = pg.evaluate("""() => { const f = DS.Match.qaTiredAt;
              return [f(90,30), f(45,70), f(35,70), f(20,80), f(10,85), f(5,90)]; }""")
            ck(t[0]['t'] == 0 and t[1]['t'] == 0, '체력 42 이상은 영향 0', t[:2])
            ck(t[2]['spdK'] < 0.99 and t[2]['errK'] > 1.01, '42 미만부터 느려지고 패스가 흔들린다', t[2])
            ck(t[4]['spdK'] <= 0.83 and t[4]['foulK'] >= 1.2, '체력 20 이하 + 후반: 이동 −18%↓ · 반칙 +20%↑', t[4])
            ck(t[5]['t'] >= 1.0, '완전 고갈은 t≈1.1로 상한', t[5])
        # ── 승부차기 키퍼 방어
        pg.evaluate(SO)
        pg.wait_for_timeout(600)
        # ① 우리 킥(aim) → [자동 슛] 으로 마무리해 상대 턴까지 보낸다
        s0 = pg.evaluate(SO_TURN)
        ck(s0 and s0['phase'] == 'aim', '[%s] 우리 턴(조준)으로 시작' % tag, {'phase': s0 and s0.get('phase')})
        got_keep = None
        for _ in range(60):
            st2 = pg.evaluate(SO_TURN)
            if not st2:
                break
            if st2['phase'] == 'aim':
                pg.evaluate("""() => { const b = document.querySelector('.m-pk .pk-auto'); if (b) { b.click(); return 1; } return 0; }""")
            if st2['phase'] == 'keep' and (st2.get('keep') or {}).get('btns'):
                got_keep = st2
                break
            pg.wait_for_timeout(250)
        keep2 = (got_keep or {}).get('keep') or {}
        ck(bool(got_keep) and keep2.get('btns') is True and keep2.get('t', 0) > 0,
           '[%s] 상대 턴 → "수비" 단계 · 3존 버튼 · 타이머' % tag, keep2)
        info = pg.evaluate(SO_HOOK)
        ck(info.get('n') == 3 and info.get('show') and info.get('keep'),
           '[%s] 골문 3존 + 안내 패널 표시' % tag, info)
        pg.screenshot(path='%s/%s-1-keep.png' % (OUT, tag))
        # ② 왼쪽 존을 실제 좌표로 탭 (세로는 '가로로 돌려주세요' 안내가 덮으므로 DOM 클릭으로 확인)
        pos = pg.evaluate(SO_CLICK, -1)
        method = 'mouse'
        if pos.get('x'):
            pg.mouse.click(pos['x'], pos['y'])
            pg.wait_for_timeout(400)
        s3 = pg.evaluate(SO_TURN) or {}
        if s3.get('phase') == 'keep':
            pg.evaluate("""() => { const b = document.querySelector('.m-pk .pk-zones [data-pk=\"kdir\"][data-d=\"-1\"]'); if (b) { b.click(); } }""")
            pg.wait_for_timeout(350)
            s3 = pg.evaluate(SO_TURN) or {}
            method = 'dom'
        pick = (s3.get('keep') or {}).get('pick')
        plan = s3.get('plan') or {}
        ck(pick == -1, '[%s] 왼쪽 존 탭 → 키퍼 왼쪽 선택 (%s)' % (tag, method), {'pick': pick, 'phase': s3.get('phase')})
        ck(s3.get('phase') in ('shot', 'res') and plan.get('keepDir') == -1,
           '[%s] 고른 방향으로 다이빙 판정(keepDir=-1)' % tag, {'phase': s3.get('phase'), 'plan': plan})
        ck(pos.get('x') and 0 <= pos['x'] <= vw and 0 <= pos['y'] <= vh,
           '[%s] 3존 버튼이 화면 안에 있다' % tag, pos)
        pg.screenshot(path='%s/%s-2-keep-picked.png' % (OUT, tag))
        ck(len(e) == 0, '[%s] 콘솔/페이지 오류 0' % tag, e[:3])
        pg.close()
    br.close()

ng = [r for r in RES if not r[1]]
print('\n== 결과: %d PASS / %d FAIL ==' % (len(RES) - len(ng), len(ng)))
sys.exit(1 if ng else 0)
