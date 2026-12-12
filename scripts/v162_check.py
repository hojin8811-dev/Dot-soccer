#!/usr/bin/env python3
"""v162 검수 — 최초 '2부 승격' 금카드 무료 영입 조건.

  A 1위      — 2부 1위 결산 → 승격 · 금카드 지급(로그 '2부 리그 우승')
  B 2위      — 2부 2위 결산 → 승격 · 금카드 지급(로그 '2부 리그 2위 승격')
  C PO 승격  — 2부 3~6위에서 승격 플레이오프 승리 → 금카드 지급(로그 '...플레이오프 승리')
  D PO 탈락  — 2부 3~6위에서 플레이오프 패배 → 지급 없음(goldGiftDone 0 그대로)
  E 1부 1위  — 1부 우승 → 지급 없음(2부만)
  F 1부 5위  — 1부 잔류 → 지급 없음
  G 중복      — 같은 세이브에서 승격 결산을 두 번 돌려도 1장만(세이브당 1회)
  H 영입      — [금카드 영입] → 선수단 +1 · 대기 카드 비움 · 로그 '2부 승격 보상'
  I 화면      — 결산 모달 카드 문구 '2부 승격 보상'(옛 '2부 우승 보상' 없음)
  J 오류      — 콘솔/페이지 오류 0 · ?v=162 반영

  python3 scripts/v162_check.py            (DS_LIVE=1 로 라이브도)
"""
import os, sys, json, functools, http.server, socketserver, threading

os.environ.setdefault('PLAYWRIGHT_BROWSERS_PATH', '/workspace/.cache/ms-playwright')
from playwright.sync_api import sync_playwright  # noqa: E402

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PORT = int(os.environ.get('DS_PORT', '9612'))
VER = os.environ.get('VER', '162&b=190')
OUT = os.environ.get('OUT', '/workspace/downloads/v162')
LIVE = os.environ.get('DS_LIVE', '') == '1'
BASE = 'https://hojin8811-dev.github.io/Dot-soccer/' if LIVE else 'http://127.0.0.1:%d/' % PORT
Q = '?v=%s&notitle=1&noopening=1' % VER
os.makedirs(OUT, exist_ok=True)
RES = []


def ck(ok, name, detail=''):
    RES.append((name, bool(ok), str(detail)))
    print(('PASS ' if ok else 'FAIL ') + name + (('  [' + str(detail)[:500] + ']') if detail != '' else ''), flush=True)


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

SCEN = """() => {
  const qa = DS.game.v145;
  const S = DS.game.state();
  const out = {};
  function reset() { qa.resetGift(); S.seasonOver = false; S.seasonReview = null; }
  function snap() {
    const g = qa.goldGift();
    return { done: g.done,
      pending: g.pending ? { name: g.pending.name, ovr: g.pending.ovr, id: g.pending.id } : null,
      html: g.html, squad: g.squad, full: g.full,
      log: (S.log || []).slice(-2),
      rank: S.seasonReview ? S.seasonReview.rank : 0,
      outcome: S.seasonReview ? S.seasonReview.outcome : '',
      po: S.seasonReview ? (S.seasonReview.playoffText || '') : '' };
  }
  /* A — 2부 1위 */
  reset(); out.Aret = qa.leagueTitle(2, 1); out.A = snap();
  /* B — 2부 2위 */
  reset(); out.Bret = qa.leagueTitle(2, 2); out.B = snap();
  /* C — 2부 3~6위 PO 승리 */
  reset(); out.Ctries = 0;
  for (let i = 0; i < 150; i++) {
    reset(); qa.leagueTitle(2, 3 + (i % 4)); out.Ctries++;
    if (S.seasonReview && S.seasonReview.outcome === '승격') { out.C = snap(); break; }
  }
  /* D — 2부 3~6위 PO 탈락 */
  reset(); out.Dtries = 0;
  for (let i = 0; i < 250; i++) {
    reset(); qa.leagueTitle(2, 3 + (i % 4)); out.Dtries++;
    if (S.seasonReview && S.seasonReview.outcome === '잔류') { out.D = snap(); break; }
  }
  /* E — 1부 1위 · F — 1부 5위 */
  reset(); out.Eret = qa.leagueTitle(1, 1); out.E = snap();
  reset(); out.Fret = qa.leagueTitle(1, 5); out.F = snap();
  /* G — 같은 세이브에서 승격 결산 두 번 */
  reset(); qa.leagueTitle(2, 1);
  const id1 = S.goldGiftPlayer ? S.goldGiftPlayer.id : null;
  const n0 = (S.log || []).length;
  qa.leagueTitle(2, 1);
  out.G = { done: S.goldGiftDone || 0, same: !!(S.goldGiftPlayer && S.goldGiftPlayer.id === id1),
    pending: !!S.goldGiftPlayer,
    logGift: (S.log || []).slice(n0).filter(function (x) { return String(x).indexOf('2부 승격 보상') >= 0; }).length };
  /* H — 영입 */
  if (qa.goldGift().full) { qa.dropPlayer(); }
  out.Hbefore = S.squad.length;
  out.Hclaim = qa.claimGold() || null;
  out.H = { before: out.Hbefore, after: S.squad.length, pending: !!S.goldGiftPlayer,
    log: (S.log || []).slice(-1) };
  return out;
}"""

MODAL = """() => {
  const b = document.querySelector('[data-act="seasonreview"]');
  if (!b) { return { err: 'no review button' }; }
  b.click();
  const g = document.querySelector('#modal .v145gold');
  const body = document.querySelector('#modal .sheet-body') || document.querySelector('#modal');
  const t = g ? g.innerText : '';
  const all = body ? body.innerText : '';
  return { gift: t.slice(0, 300), hasNew: t.indexOf('2부 승격 보상') >= 0, hasOld: t.indexOf('2부 우승 보상') >= 0,
    allNew: all.indexOf('2부 승격 보상') >= 0, allOld: all.indexOf('2부 우승 보상') >= 0,
    hasBtn: !!document.querySelector('#modal [data-act="goldgift"]') };
}"""

errs = []
with sync_playwright() as pw:
    br = pw.chromium.launch(args=['--no-sandbox', '--disable-dev-shm-usage'])
    pg = br.new_page(viewport={'width': 844, 'height': 390})
    e = []
    pg.on('console', lambda m, e=e: e.append(m.text) if m.type == 'error' and 'Failed to load resource' not in m.text else None)
    pg.on('pageerror', lambda x, e=e: e.append('PAGEERROR ' + str(x)))
    pg.goto(BASE + Q, wait_until='load')
    pg.wait_for_timeout(2200)
    pg.evaluate(BOOT)
    pg.wait_for_timeout(250)
    r = pg.evaluate(SCEN)
    print(json.dumps(r, ensure_ascii=False, indent=1)[:4000], flush=True)

    A, B, C, D = r.get('A'), r.get('B'), r.get('C'), r.get('D')
    E, F, G, H = r.get('E'), r.get('F'), r.get('G'), r.get('H')

    ck(A and A['rank'] == 1 and A['outcome'] == '승격', 'A 2부 1위 → 승격 결산', A)
    ck(A and A['pending'] and A['done'] == 1, 'A 2부 1위 → 금카드 지급', A and A['pending'])
    ck(A and any('2부 리그 우승' in str(x) for x in (A['log'] or [])), 'A 로그에 경로(2부 리그 우승)', A and A['log'])
    ck(B and B['rank'] == 2 and B['outcome'] == '승격', 'B 2부 2위 → 승격 결산', B)
    ck(B and B['pending'] and B['done'] == 1, 'B 2부 2위(직행 승격) → 금카드 지급', B and B['pending'])
    ck(B and any('2부 리그 2위 승격' in str(x) for x in (B['log'] or [])), 'B 로그에 경로(2부 리그 2위 승격)', B and B['log'])
    ck(C and C['outcome'] == '승격' and C['pending'] and C['done'] == 1, 'C 2부 3~6위 PO 승리 → 금카드 지급',
       C and {'tries': r.get('Ctries'), 'outcome': C['outcome'], 'pending': C['pending'], 'po': C['po']})
    ck(C and any('2부 승격 플레이오프 승리' in str(x) for x in (C['log'] or [])), 'C 로그에 경로(PO 승리)', C and C['log'])
    ck(D and D['outcome'] == '잔류' and not D['pending'] and D['done'] == 0, 'D 2부 PO 탈락 → 지급 없음',
       D and {'tries': r.get('Dtries'), 'outcome': D['outcome'], 'done': D['done'], 'pending': D['pending']})
    ck(E and E['rank'] == 1 and not E['pending'] and E['done'] == 0, 'E 1부 1위 → 금카드 지급 없음', E)
    ck(F and not F['pending'] and F['done'] == 0, 'F 1부 5위 → 금카드 지급 없음', F)
    ck(G and G['done'] == 1 and G['same'] and G['logGift'] == 0, 'G 승격 결산 2회 → 세이브당 1장만(두 번째 지급·로그 없음)', G)
    Hclaim = r.get('Hclaim')
    okset = bool(H and Hclaim and H['after'] == H['before'] + 1 and not H['pending'])
    ck(okset and any('2부 승격 보상' in str(x) for x in (H['log'] or [])), 'H 금카드 영입 → 선수단 +1 · 로그 문구', H)

    # I — 결산 모달 문구(2부 1위 결산을 다시 만들어 카드가 뜬 상태에서)
    pg.evaluate("() => { const S = DS.game.state(); DS.game.v145.resetGift(); S.seasonOver = false; S.seasonReview = null; DS.game.v145.leagueTitle(2, 1); if (S.seasonReview) { S.seasonReview.awSeen = 1; } DS.game.save(); DS.game.renderAll(); }")
    pg.wait_for_timeout(400)
    m = pg.evaluate(MODAL)
    pg.wait_for_timeout(300)
    pg.screenshot(path='%s/review-2bu-seunggyeok.png' % OUT)
    ck(m.get('hasNew') and not m.get('hasOld') and m.get('hasBtn'), 'I 결산 모달 — 2부 승격 보상 카드(옛 문구 없음)',
       {'gift': m.get('gift'), 'hasNew': m.get('hasNew'), 'hasOld': m.get('hasOld'), 'hasBtn': m.get('hasBtn'), 'err': m.get('err')})

    # J — 버전 반영 · 오류 0
    ver = pg.evaluate("() => { const l = document.querySelector('link[rel=manifest]'); return l ? l.getAttribute('href') : ''; }")
    ck('v=162' in str(ver), 'J index.html ?v=162 반영', ver)
    ck(len(e) == 0, 'J 콘솔/페이지 오류 0', e[:4])
    pg.close()
    br.close()

ng = [x for x in RES if not x[1]]
print('\n== 결과: %d PASS / %d FAIL ==' % (len(RES) - len(ng), len(ng)))
sys.exit(1 if ng else 0)
