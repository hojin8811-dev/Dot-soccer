#!/usr/bin/env python3
"""v161 ⑫ 검수 — 마이팀 전술판: 같은 포메이션에서 자리를 여러 번 바꿔도 11명 좌표가 고정인지.

  A pos  — 3-5-2W 에서 선수 5쌍을 실제 클릭으로 맞바꾸며 매번 11명 left/top 이 같은지
  B over — 토큰 겹침(DOM 실측) 0 · 판 밖 잘림 0
  C size — 토큰 원 크기가 v160(32px)보다 줄었는지
  D guard— 콘솔/페이지 오류 0

  python3 scripts/v161_check.py          (DS_LIVE=1 로 라이브도)
"""
import os, sys, json, functools, http.server, socketserver, threading

os.environ.setdefault('PLAYWRIGHT_BROWSERS_PATH', '/workspace/.cache/ms-playwright')
from playwright.sync_api import sync_playwright  # noqa: E402

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PORT = int(os.environ.get('DS_PORT', '9611'))
VER = os.environ.get('VER', '161&b=189')
OUT = os.environ.get('OUT', '/workspace/downloads/v161')
LIVE = os.environ.get('DS_LIVE', '') == '1'
BASE = 'https://hojin8811-dev.github.io/Dot-soccer/' if LIVE else 'http://127.0.0.1:%d/' % PORT
Q = '?v=%s&notitle=1&noopening=1' % VER
os.makedirs(OUT, exist_ok=True)
RES = []


def ck(ok, name, detail=''):
    RES.append((name, bool(ok), str(detail)))
    print(('PASS ' if ok else 'FAIL ') + name + (('  [' + str(detail)[:400] + ']') if detail != '' else ''), flush=True)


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

GO_SQUAD = """(form) => {
  const S = DS.game.state();
  if (form) { S.formation = form; DS.game.qa.setFormation ? DS.game.qa.setFormation(form) : 0; }
  if (DS.game.qa.setFormation) { DS.game.qa.setFormation(form); }
  DS.game.save();
  const bt = document.querySelector('.tabbar [data-act="tab"][data-tab="squad"]');
  if (bt) { bt.click(); }
  return !!document.getElementById('pitch-squad');
}"""

TOKENS = """() => {
  const els = Array.from(document.querySelectorAll('#pitch-squad .tok'));
  return els.map(function (el) {
    const r = el.getBoundingClientRect();
    return { slot: parseInt(el.getAttribute('data-slot'), 10), left: el.style.left, top: el.style.top,
      s: el.style.transform, x: Math.round(r.left * 10) / 10, y: Math.round(r.top * 10) / 10,
      w: Math.round(r.width * 10) / 10, h: Math.round(r.height * 10) / 10,
      badges: Array.from(el.querySelectorAll('.tbadge')).map(function (b) { return b.textContent.trim()[0]; }).join(''),
      id: el.getAttribute('data-id') || '', nm: (el.querySelector('.nm') || {}).textContent || '' };
  });
}"""

OVER = """() => {
  const pitch = document.getElementById('pitch-squad');
  const pr = pitch.getBoundingClientRect();
  const bs = Array.from(document.querySelectorAll('#pitch-squad .tok')).map(function (el) {
    const kids = el.querySelectorAll('*');
    let x0 = 1e9, y0 = 1e9, x1 = -1e9, y1 = -1e9;
    for (const k of kids) { const r = k.getBoundingClientRect(); if (!r.width || !r.height) { continue; }
      x0 = Math.min(x0, r.left); y0 = Math.min(y0, r.top); x1 = Math.max(x1, r.right); y1 = Math.max(y1, r.bottom); }
    return { x0: x0, y0: y0, x1: x1, y1: y1 };
  });
  let ov = 0, out = 0;
  for (let i = 0; i < bs.length; i++) {
    if (bs[i].x0 < pr.left - 0.5 || bs[i].x1 > pr.right + 0.5 || bs[i].y0 < pr.top - 0.5 || bs[i].y1 > pr.bottom + 0.5) { out++; }
    for (let j = i + 1; j < bs.length; j++) {
      const bx = Math.min(bs[i].x1, bs[j].x1) - Math.max(bs[i].x0, bs[j].x0);
      const by = Math.min(bs[i].y1, bs[j].y1) - Math.max(bs[i].y0, bs[j].y0);
      if (bx > 1.2 && by > 1.2 && bx * by > 6) { ov++; }
    }
  }
  const ring = document.querySelector('#pitch-squad .tok .ring');
  const rr = ring ? ring.getBoundingClientRect() : null;
  return { overlap: ov, outside: out, pitch: [Math.round(pr.width), Math.round(pr.height)],
    ringW: rr ? Math.round(rr.width * 10) / 10 : null,
    meter: (function () { try { return DS.game.v142squad || null; } catch (e) { return null; } })() };
}"""

SWAP_BENCH = """(i) => {
  /* 벤치 i번 카드를 골라(selId) 선발 슬롯에 넣는다 */
  const bios = Array.from(document.querySelectorAll('.sq-bench [data-act="bench"]'));
  if (!bios[i]) { return { err: 'no bench', n: bios.length }; }
  bios[i].click();
  return { n: bios.length, id: bios[i].getAttribute('data-id') };
}"""
SWAP_SLOT = """(slot) => {
  const t = document.querySelector('#pitch-squad .tok[data-slot="' + slot + '"]');
  if (!t) { return { err: 'no slot' }; }
  t.click();
  return { ok: true };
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
        pg.wait_for_timeout(2200)
        pg.evaluate(BOOT)
        pg.wait_for_timeout(250)
        ok = pg.evaluate(GO_SQUAD, '3-5-2W')
        pg.wait_for_timeout(600)
        if not ok:
            pg.evaluate("() => { const bt = document.querySelector('.tabbar [data-act=\"tab\"][data-tab=\"squad\"]'); if (bt) bt.click(); }")
            pg.wait_for_timeout(500)
        base = pg.evaluate(TOKENS)
        over0 = pg.evaluate(OVER)
        pg.screenshot(path='%s/%s-1-squad.png' % (OUT, tag))
        # 벤치 ↔ 선발 교체를 반복해도 '슬롯 좌표'가 그대로여야 한다(배지 유무가 달라져도)
        def by_slot(arr):
            return {t['slot']: (t['left'], t['top']) for t in arr}
        seq = [base]
        moves = []
        for bi, slot in ((0, 9), (1, 0), (2, 5), (0, 3), (1, 9)):
            r1 = pg.evaluate(SWAP_BENCH, bi)
            pg.wait_for_timeout(180)
            pg.evaluate(SWAP_SLOT, slot)
            pg.wait_for_timeout(330)
            seq.append(pg.evaluate(TOKENS))
            moves.append({'bench': bi, 'slot': slot, 'benchId': (r1 or {}).get('id')})
        # 좌표 비교 — 슬롯 번호 기준 left/top 이 모두 같은가
        diffs = []
        b0 = by_slot(seq[0])
        for i in range(1, len(seq)):
            cur = by_slot(seq[i])
            for k, v0 in b0.items():
                if k in cur and cur[k] != v0:
                    diffs.append({'swap': i, 'slot': k, 'before': list(v0), 'after': list(cur[k])})
        lineupChanged = len({tuple(t['id'] for t in sorted(x, key=lambda z: z['slot'])) for x in seq}) > 1
        badgeChanged = len({tuple(t['badges'] for t in sorted(x, key=lambda z: z['slot'])) for x in seq}) > 1
        ck(lineupChanged, '[%s] 실제로 선수를 바꿨다(교체 발생)' % tag, moves)
        ck(badgeChanged, '[%s] 자리마다 배지(CAP/ALL 등) 구성이 달라졌다' % tag,
           [''.join(t['badges'] for t in sorted(x, key=lambda z: z['slot'])) for x in seq][:3])
        ck(len(base) == 11, '[%s] 전술판 토큰 11개' % tag, len(base))
        ck(not diffs, '[%s] 교체를 반복해도 11명 슬롯 좌표 그대로' % tag, diffs[:3])
        ck(over0['overlap'] == 0, '[%s] 토큰 겹침 0' % tag, over0['overlap'])
        ck(over0['outside'] == 0, '[%s] 판 밖으로 잘린 토큰 0' % tag, over0['outside'])
        ck(over0['ringW'] is not None and over0['ringW'] <= 32.5, '[%s] 얼굴 원 32px 이하(축소)' % tag, over0['ringW'])
        pg.screenshot(path='%s/%s-2-after-swaps.png' % (OUT, tag))
        print('   [%s] 계측 %s' % (tag, json.dumps(over0['meter'], ensure_ascii=False)), flush=True)
        ck(len(e) == 0, '[%s] 콘솔/페이지 오류 0' % tag, e[:3])
        pg.close()
    br.close()

ng = [r for r in RES if not r[1]]
print('\n== 결과: %d PASS / %d FAIL ==' % (len(RES) - len(ng), len(ng)))
sys.exit(1 if ng else 0)
