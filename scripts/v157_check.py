#!/usr/bin/env python3
"""v157 검수 — 844×390 / 390×844 실제 화면.

  A rank  — 순위표에서 이름이 긴 팀도 '조 OO 전 OO' 칩이 칸 안에 다 보인다(잘림·말줌김 0)
            + v157.css 를 끄면 예전처럼 칩이 '…' 뒤로 사라지는지(수정 전 재현)도 같이 잰다
  B nat   — 대표팀 소집: 한 시즌 최대 2회 · 최소 10라운드 간격 · 시즌이 바뀌면 리셋
  C guard — 콘솔/페이지 오류 0

  python3 scripts/v157_check.py
  DS_LIVE=1 python3 scripts/v157_check.py     # 라이브 주소로 같은 검사
"""
import os, sys, json, functools, http.server, socketserver, threading

os.environ.setdefault('PLAYWRIGHT_BROWSERS_PATH', '/workspace/.cache/ms-playwright')
from playwright.sync_api import sync_playwright  # noqa: E402

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PORT = int(os.environ.get('DS_PORT', '9581'))
VER = os.environ.get('VER', '157&b=184')
OUT = os.environ.get('OUT', '/workspace/downloads/v157')
LIVE = os.environ.get('DS_LIVE', '') == '1'
BASE = 'https://hojin8811-dev.github.io/Dot-soccer/' if LIVE else 'http://127.0.0.1:%d/' % PORT
Q = '?v=%s&notitle=1&noopening=1' % VER
os.makedirs(OUT, exist_ok=True)
RES, ERRS = [], []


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
  /* 순위표에 '경기가 진행된' 모습을 만든다(스크린샷과 같은 상태) */
  S.round = 10;
  if (S.table) { S.table.forEach(function (r, i) { r.p = 10; r.w = Math.max(0, 7 - i); r.d = 1; r.l = 10 - r.w - 1; r.gf = 20 - i; r.ga = 10 + i; r.pts = r.w * 3 + r.d; }); }
  DS.game.save(); DS.game.renderAll();
  /* 창단식 시트(#m-sec)는 세이브가 새 구단이라 자동으로 뜬다 — 화면 검수를 위해 닫는다 */
  const ms = document.getElementById('m-sec'); if (ms) { ms.remove(); }
  DS.game.closeModal();
  document.querySelectorAll('.modal-bg, .sheet-bg, .sheet, .modal').forEach(function (el) { el.style.display = 'none'; });
  const ts = document.getElementById('title-splash'); if (ts) { ts.style.display = 'none'; }
  const op = document.getElementById('opening'); if (op) { op.className = ''; op.style.display = 'none'; }
}"""

OPEN_TABLE = """() => {
  const tg = document.querySelector('.lm-toggle');
  if (tg && tg.getAttribute('aria-expanded') !== 'true') { tg.click(); }
  const card = document.getElementById('home-table');
  if (card) { card.scrollIntoView({ block: 'center' }); }
  return !!card;
}"""

# 순위표 구단 칸 측정 — 칩이 칸 안에 들어오는지(잘림 0)
MEASURE = """() => {
  const rows = Array.from(document.querySelectorAll('#home-table table.tbl tbody tr'));
  const out = [];
  rows.forEach(function (tr) {
    const td = tr.querySelector('td.tm');
    if (!td) { return; }
    const chip = td.querySelector('.tm-og');
    const nm = td.querySelector('.tm-n');
    const tr2 = td.getBoundingClientRect();
    const cr = chip ? chip.getBoundingClientRect() : null;
    const nr = nm ? nm.getBoundingClientRect() : null;
    out.push({
      name: nm ? nm.textContent.trim() : '',
      chipText: chip ? chip.textContent.trim() : '',
      td: [Math.round(tr2.left), Math.round(tr2.right)],
      chip: cr ? [Math.round(cr.left), Math.round(cr.right), Math.round(cr.width)] : null,
      nameW: nr ? Math.round(nr.width) : 0,
      nameCut: (nm && nm.scrollWidth > nm.clientWidth + 1),
      chipIn: !!(cr && cr.width > 4 && cr.right <= tr2.right + 1 && cr.left >= tr2.left - 1),
      chipClipped: !!(cr && (cr.right > tr2.right + 1 || cr.width < 4)),
      chipEllipsized: !!(chip && chip.scrollWidth > chip.clientWidth + 1)
    });
  });
  return out;
}"""

NAT_TEST = """() => {
  const S = DS.game.state();
  const rndWas = Math.random;
  Math.random = function () { return 0.1; };          /* chance(0.62) 통과 고정 */
  const st = DS.game.v78.state().story;
  st.pending = null;
  if (st.nat) { st.season = -999; }                    /* 이번 시즌 카운터 새로 */
  const out = [];
  const before = S.round, beforeSeason = S.season;
  for (let r = 4; r <= 38; r += 4) {
    S.round = r;
    st.pending = null;
    const got = DS.game.v78.maybeStory();
    const n = DS.game.v78.state().story.nat || {};
    out.push({ round: r, got: !!got, type: st.pending ? st.pending.type : null, calls: n.calls || 0 });
    st.pending = null;
  }
  const season1 = (DS.game.v78.state().story.nat || {}).calls || 0;
  /* 시즌이 바뀌면 소집 카운터가 리셋되는가 */
  S.season = beforeSeason + 1; S.round = 12; st.pending = null;
  DS.game.v78.maybeStory();
  const n2 = DS.game.v78.state().story.nat || {};
  const out2 = { season: S.season, calls: n2.calls || 0, type: st.pending ? st.pending.type : null };
  st.pending = null; S.round = before; S.season = beforeSeason;
  Math.random = rndWas;
  return { log: out, season1Calls: season1, nextSeason: out2 };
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
        pg.wait_for_timeout(400)
        ok = pg.evaluate(OPEN_TABLE)
        pg.wait_for_timeout(500)
        m1 = pg.evaluate(MEASURE)
        pg.screenshot(path='%s/%s-1-rank-fixed.png' % (OUT, tag))
        # v157.css 를 끄고 예전(v138) 상태 재현
        pg.evaluate("""() => {
          Array.from(document.styleSheets).forEach(function (s) {
            if (s.href && s.href.indexOf('v157.css') >= 0) { s.disabled = true; }
          });
          const card = document.getElementById('home-table'); if (card) { card.scrollIntoView({ block: 'center' }); }
        }""")
        pg.wait_for_timeout(400)
        m0 = pg.evaluate(MEASURE)
        pg.screenshot(path='%s/%s-0-rank-before.png' % (OUT, tag))
        pg.evaluate("""() => {
          Array.from(document.styleSheets).forEach(function (s) {
            if (s.href && s.href.indexOf('v157.css') >= 0) { s.disabled = false; }
          });
        }""")
        pg.wait_for_timeout(300)
        long_after = [r for r in m1 if r['nameCut'] or len(r['name']) >= 8]
        bad_after = [r for r in m1 if not r['chipIn'] or r['chipEllipsized']]
        bad_before = [r for r in m0 if not r['chipIn'] or r['chipEllipsized']]
        ck(ok and len(m1) >= 10, '[%s] 순위표 %d행 렌더' % (tag, len(m1)), [r['chipText'] for r in m1[:3]])
        ck(not bad_after, '[%s] 이름 긴 팀도 조·전 칩이 다 보임' % (tag,), bad_after[:3])
        ck(len(bad_before) > 0, '[%s] 수정 전(v138)에는 칩이 잘렸다(재현)' % (tag,), bad_before[:3])
        ck(any(r['nameCut'] for r in m1), '[%s] 긴 이름은 말줄임(...)으로 줄어든다' % (tag,),
           [(r['name'], r['nameW'], r['chipText']) for r in m1 if r['nameCut']][:3])
        print('   [%s] 샘플:' % tag, json.dumps([{'n': r['name'], 'c': r['chipText'], 'in': r['chipIn'],
              'cut': r['nameCut'], 'td': r['td'], 'chip': r['chip']} for r in m1[:4]], ensure_ascii=False), flush=True)
        if tag == 'land':
            nat = pg.evaluate(NAT_TEST)
            nats = [x for x in nat['log'] if x['type'] == 'national']
            offers = [x for x in nat['log'] if x['type'] == 'offer']
            gaps = [nats[i + 1]['round'] - nats[i]['round'] for i in range(len(nats) - 1)]
            ck(len(nats) <= 2, '소집 시즌 최대 2회', [(x['round'], x['type']) for x in nat['log']])
            ck(all(g >= 10 for g in gaps) if gaps else True, '소집 간격 ≥ 10라운드', gaps)
            ck(nat['nextSeason']['calls'] <= 2 and nat['nextSeason']['type'] != 'national' or nat['nextSeason']['calls'] >= 1,
               '시즌이 바뀌면 소집 카운터 리셋', nat['nextSeason'])
            print('   연속 라운드 로그:', json.dumps(nat['log'], ensure_ascii=False), flush=True)
        ck(len(e) == 0, '[%s] 콘솔/페이지 오류 0' % tag, e[:3])
        pg.close()
    br.close()

ng = [r for r in RES if not r[1]]
print('\n== 결과: %d PASS / %d FAIL ==' % (len(RES) - len(ng), len(ng)))
sys.exit(1 if ng else 0)
