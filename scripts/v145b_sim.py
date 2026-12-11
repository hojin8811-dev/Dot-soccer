#!/usr/bin/env python3
"""v145b 참고용 시뮬 — 패스 성공률/득점 분포 측정(밸런스 튜닝 근거).

  python3 scripts/v145b_sim.py --matches 6 --pas 70

  · 시드는 경기마다 고정(같은 시드로 전후 비교).
  · 화면·세이브에는 영향 없음(검증은 실제 클릭으로 따로 한다).
  · 출력: 경기별 패스 시도/성공/실패 · 성공·실패 판정 실제 연결률 · 차단 수 · 득점
"""
import os, sys, json, argparse, functools, http.server, socketserver, threading

os.environ.setdefault('PLAYWRIGHT_BROWSERS_PATH', '/workspace/.cache/ms-playwright')
os.environ.setdefault('LD_LIBRARY_PATH', '/workspace/.cache/syslibs/usr/lib/x86_64-linux-gnu')
from playwright.sync_api import sync_playwright  # noqa: E402

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PORT = int(os.environ.get('DS_PORT', '9276'))
VER = os.environ.get('VER', '145&b=168')
BASE = 'http://127.0.0.1:%d/' % PORT
Q = '?v=%s&notitle=1&noopening=1' % VER


class H(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a):
        pass


socketserver.TCPServer.allow_reuse_address = True
srv = socketserver.TCPServer(('127.0.0.1', PORT), functools.partial(H, directory=REPO))
threading.Thread(target=srv.serve_forever, daemon=True).start()

SEED = """(n) => { let x = n >>> 0; Math.random = function () { x ^= x << 13; x >>>= 0; x ^= x >> 17; x ^= x << 5; x >>>= 0; return x / 4294967296; }; }"""

BOOT = """(pas) => {
  localStorage.clear(); DS.game.defaultState();
  const S = DS.game.state();
  S.tut = { done: true, step: 0, runs: 1 };
  try { S.secretary.state().found = true; } catch (e) {}
  S.money = 200000;
  if (DS.I18N && DS.I18N.setLang) { DS.I18N.setLang('ko'); }
  if (pas) {
    const ids = DS.game.qa.autoLineup(S.squad, S.formation) || [];
    S.squad.filter(p => ids.indexOf(p.id) >= 0).forEach(p => {
      p.subB = p.subB || {};
      p.subB.pas = (p.subB.pas || 0) + (pas - DS.subVal(p, 'pas'));
      p._subKey = null; p._sub = null;
    });
  }
  DS.game.save(); DS.game.renderAll(); DS.game.closeModal();
  const ts = document.getElementById('title-splash'); if (ts) { ts.style.display = 'none'; }
  const op = document.getElementById('opening'); if (op) { op.className = ''; op.style.display = 'none'; }
}"""


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--matches', type=int, default=6)
    ap.add_argument('--pas', type=int, default=0)
    ap.add_argument('--seed', type=int, default=11)
    ap.add_argument('--json', default='')
    a = ap.parse_args()

    tot = dict(try_=0, ok=0, fail=0, gN=0, gOk=0, bN=0, bOk=0, badTo=0, intc=0, gh=0, ga=0, shot=0)
    per = []
    with sync_playwright() as pw:
        br = pw.chromium.launch(args=['--no-sandbox', '--disable-dev-shm-usage'])
        pg = br.new_page(viewport={'width': 844, 'height': 390})
        errs = []
        pg.on('console', lambda m: errs.append(m.text) if m.type == 'error' else None)
        pg.on('pageerror', lambda e: errs.append(str(e)))
        pg.goto(BASE + Q, wait_until='load')
        pg.wait_for_timeout(1600)
        pg.evaluate(BOOT, a.pas)
        pg.wait_for_timeout(250)
        for i in range(a.matches):
            pg.evaluate(SEED, a.seed + i * 17)
            pg.evaluate("() => DS.game.qa.startForm('4-4-2', 'league')")
            pg.wait_for_timeout(900)
            if not pg.evaluate("() => !!(DS.Match && DS.Match.running)"):
                print('match %d did not start' % i)
                break
            pg.evaluate("() => DS.Match.qaRunTo(92, 600000)")
            v = pg.evaluate("() => { const v = DS.Match.v130(); return { t: v.t, minute: v.minute, pas: v.players.filter(r=>r.side==='home'&&!r.off).map(r=>r.sub.pas) }; }")
            t = v['t']
            row = dict(i=i, min=v['minute'],
                       try_=t['passTry']['home'] + t['passTry']['away'],
                       ok=t['passOk']['home'] + t['passOk']['away'],
                       fail=t['passFail']['home'] + t['passFail']['away'],
                       gN=t.get('gN', 0), gOk=t.get('gOk', 0), bN=t.get('bN', 0), bOk=t.get('bOk', 0),
                       badTo=t.get('badDrift', 0), shortN=t.get('shortN', 0), intc=t['intc']['home'] + t['intc']['away'],
                       gh=t['goal']['home'], ga=t['goal']['away'], shot=t['shot']['home'] + t['shot']['away'])
            per.append(row)
            for k in ('try_', 'ok', 'fail', 'gN', 'gOk', 'bN', 'bOk', 'badTo', 'intc', 'gh', 'ga', 'shot'):
                tot[k] += row[k]
            print('M%d  min %s  pass %d/%d (%.1f%%)  gN %d→%d  bN %d→%d  drift %d  intc %d  goals %d:%d  shots %d' % (
                i, row['min'], row['ok'], row['try_'], 100.0 * row['ok'] / max(1, row['try_']),
                row['gN'], row['gOk'], row['bN'], row['bOk'], row['badTo'], row['intc'], row['gh'], row['ga'], row['shot']), flush=True)
            pg.evaluate("() => { try { DS.Match.stop(); } catch(e) {} }")
            pg.evaluate("() => { DS.game.state().tut.done = true; DS.game.closeModal(); }")
            pg.wait_for_timeout(200)
        br.close()

    n = max(1, len(per))
    print('\n== 합계 %d경기 ==' % len(per))
    print('전체 패스 성공률 %.1f%% (%d/%d)' % (100.0 * tot['ok'] / max(1, tot['try_']), tot['ok'], tot['try_']))
    print('성공판정 실제 연결 %.1f%% (%d/%d) · 실패판정 실제 실패 %.1f%% (%d/%d)' % (
        100.0 * tot['gOk'] / max(1, tot['gN']), tot['gOk'], tot['gN'],
        100.0 * (tot['bN'] - tot['bOk']) / max(1, tot['bN']), tot['bN'] - tot['bOk'], tot['bN']))
    print('경기당 골 %.2f (홈 %.2f · 원정 %.2f) · 경기당 차단 %.1f · 실패패스→상대발앞 %.1f' % (
        (tot['gh'] + tot['ga']) / n, tot['gh'] / n, tot['ga'] / n, tot['intc'] / n, tot['badTo'] / n))
    print('콘솔 오류 %d %s' % (len(errs), errs[:3]))
    if a.json:
        with open(a.json, 'w') as f:
            json.dump(dict(per=per, tot=tot, errs=errs), f, ensure_ascii=False, indent=1)


if __name__ == '__main__':
    main()
