#!/usr/bin/env python3
"""v156 참고용 시뮬 — ① 박스 안 반칙=PK ② GK 루즈볼 출동 ③ 뻥축구(걷어내기) 완화 A/B 측정.

  python3 scripts/v156_sim.py --matches 4                # 기본(자연 매치업)
  python3 scripts/v156_sim.py --matches 3 --touch defensive   # 걷어내기 스트레스(지시: 수비적)

  · 같은 시드로 v156 켬/끔을 번갈아 돌려 비교한다(전후 대조).
  · 화면·세이브에는 영향 없음(실제 클릭 검수는 scripts/v156_check.py).
  · 출력: 골·슈팅·xG·점유 / 반칙·PK / 박스 안 프리킥(0이어야 함) / 걷어내기·안전패스 /
          롱패스 비중·평균 패스 거리 / GK 루즈볼 출동·회수
"""
import os, json, argparse, functools, http.server, socketserver, threading

os.environ.setdefault('PLAYWRIGHT_BROWSERS_PATH', '/workspace/.cache/ms-playwright')
from playwright.sync_api import sync_playwright  # noqa: E402

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PORT = int(os.environ.get('DS_PORT', '9561'))
VER = os.environ.get('VER', '156&b=183')
BASE = 'http://127.0.0.1:%d/' % PORT
Q = '?v=%s&notitle=1&noopening=1' % VER


class H(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a):
        pass


socketserver.TCPServer.allow_reuse_address = True
srv = socketserver.TCPServer(('127.0.0.1', PORT), functools.partial(H, directory=REPO))
threading.Thread(target=srv.serve_forever, daemon=True).start()

SEED = """(n) => { let x = n >>> 0; Math.random = function () { x ^= x << 13; x >>>= 0; x ^= x >> 17; x ^= x << 5; x >>>= 0; return x / 4294967296; }; }"""

BOOT = """() => {
  localStorage.clear(); DS.game.defaultState();
  const S = DS.game.state();
  S.tut = { done: true, step: 0, runs: 1 };
  try { S.secretary.state().found = true; } catch (e) {}
  S.money = 200000;
  if (DS.I18N && DS.I18N.setLang) { DS.I18N.setLang('ko'); }
  DS.game.save(); DS.game.renderAll(); DS.game.closeModal();
  if (DS.Match && DS.Match.qaTurbo) { DS.Match.qaTurbo(true); }
  const ts = document.getElementById('title-splash'); if (ts) { ts.style.display = 'none'; }
  const op = document.getElementById('opening'); if (op) { op.className = ''; op.style.display = 'none'; }
}"""

READ = """() => {
  const M = DS.Match, a = M.v156(), p = M.v69();
  return {
    score: [M.homeScore, M.awayScore], minute: p.minute, poss: p.poss,
    t: a.t, cfgOn: a.cfg.on, pk: a.fouls.pk, fouls: a.fouls,
    longHome: p.pass.home.longPct, longAway: p.pass.away.longPct,
    avgDHome: p.pass.home.avgD, avgDAway: p.pass.away.avgD,
    passNHome: p.pass.home.n, passNAway: p.pass.away.n,
    shortHome: p.pass.home.shortPct, shortAway: p.pass.away.shortPct
  };
}"""

SIMOPT = "() => DS.Match.qaSim({ maxMin: 110 })"


def run(pg, seed, on, fm, touch, tune, mu=None):
    # 매 실행마다 세이브를 리셋한다 — 리그 일정이 진행되면 같은 시드라도 상대(전력)가 달라져 A/B가 흔들린다
    pg.evaluate(BOOT)
    pg.wait_for_timeout(80)
    pg.evaluate(SEED, seed)
    pg.evaluate("(f) => DS.game.qa.startForm(f, 'league')", fm)
    # v156 스위치는 경기가 만들어진 직후(=첫 프레임 전)에 건다
    pg.evaluate("(t) => { DS.Match.qaV156(t); }", dict(tune or {}, **{'on': bool(on)}))
    if touch:
        pg.evaluate("(m) => DS.Match.qaTouch(m)", touch)
    if mu is not None:
        pg.evaluate("(v) => DS.Match.qaMuOverride(v)", mu)
    pg.wait_for_timeout(250)
    if not pg.evaluate("() => !!(DS.Match && DS.Match.running)"):
        return None
    res = pg.evaluate(SIMOPT)
    r = pg.evaluate(READ)
    r['sim'] = res
    pg.evaluate("() => { try { DS.Match.stop(); } catch(e) {} }")
    pg.evaluate("() => { DS.game.state().tut.done = true; DS.game.closeModal(); }")
    pg.wait_for_timeout(120)
    return r


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--matches', type=int, default=4)
    ap.add_argument('--seed', type=int, default=11)
    ap.add_argument('--fm', default='4-4-2')
    ap.add_argument('--touch', default='')
    ap.add_argument('--json', default='')
    ap.add_argument('--boxfoulk', type=float, default=0.0)
    ap.add_argument('--mu', type=float, default=None)
    a = ap.parse_args()

    rows, errs = [], []
    with sync_playwright() as pw:
        br = pw.chromium.launch(args=['--no-sandbox', '--disable-dev-shm-usage'])
        pg = br.new_page(viewport={'width': 844, 'height': 390})
        pg.on('console', lambda m: errs.append(m.text) if m.type == 'error' and '404' not in m.text else None)
        pg.on('pageerror', lambda e: errs.append('PAGEERROR ' + str(e)))
        pg.goto(BASE + Q, wait_until='load')
        pg.wait_for_timeout(1800)
        pg.evaluate(BOOT)
        pg.wait_for_timeout(200)
        for i in range(a.matches):
            for on in (True, False):
                tune = {'boxFoulK': a.boxfoulk} if a.boxfoulk else None
                r = run(pg, a.seed + i * 17, on, a.fm, a.touch, tune, a.mu)
                if not r:
                    print('match %d did not start' % i)
                    continue
                r['on'] = on
                rows.append(r)
                print('M%-2d %s  %d:%d  슛 %d/%d  xG %.2f/%.2f  반칙 %d/%d  PK %d/%d  걷어내기 %d(앞 %d·빈땅 %d·안전 %d)  GK출동 %d 회수 %d  롱%% %.1f/%.1f  평균 %.1f/%.1f' % (
                    i, 'v156' if on else 'v155', r['score'][0], r['score'][1],
                    r['sim']['shots']['home'], r['sim']['shots']['away'], r['sim']['xg']['home'], r['sim']['xg']['away'],
                    r['fouls']['home'], r['fouls']['away'], r['pk']['home'], r['pk']['away'],
                    r['t']['clearAll'], r['t']['clearFwd'], r['t']['clearBlind'], r['t']['outlet'],
                    r['t']['gkGo'], r['t']['gkPick'],
                    r['longHome'] or 0, r['longAway'] or 0, r['avgDHome'] or 0, r['avgDAway'] or 0), flush=True)
        br.close()

    print('\n== 합계 (%s%s) ==' % (a.touch or '기본', '' if a.mu is None else ' · gap보정 %+.1f' % a.mu))
    for on in (True, False):
        sel = [r for r in rows if r['on'] == on]
        if not sel:
            continue
        n = len(sel)
        g = sum(r['score'][0] + r['score'][1] for r in sel)
        sh = sum(r['sim']['shots']['home'] + r['sim']['shots']['away'] for r in sel)
        xg = sum(r['sim']['xg']['home'] + r['sim']['xg']['away'] for r in sel)
        f = sum(r['fouls']['home'] + r['fouls']['away'] for r in sel)
        pk = sum(r['pk']['home'] + r['pk']['away'] for r in sel)
        bfk = sum(r['t']['boxFk'] for r in sel)
        cl = sum(r['t']['clearAll'] for r in sel)
        cf = sum(r['t']['clearFwd'] for r in sel)
        cb = sum(r['t']['clearBlind'] for r in sel)
        ol = sum(r['t']['outlet'] for r in sel)
        go = sum(r['t']['gkGo'] for r in sel)
        gp = sum(r['t']['gkPick'] for r in sel)
        lg = sum((r['longHome'] or 0) + (r['longAway'] or 0) for r in sel) / (2.0 * n)
        ad = sum((r['avgDHome'] or 0) + (r['avgDAway'] or 0) for r in sel) / (2.0 * n)
        print('%s · %d경기 · 경기당 골 %.2f · 슛 %.1f · xG %.2f · 반칙 %.2f · PK %.2f · 박스 안 프리킥 %d' % (
            'v156 켬' if on else 'v155 끔', n, g / n, sh / n, xg / n, f / n, pk / n, bfk))
        print('    걷어내기 %.2f(전방 %.2f · 빈땅 %.2f) · 안전패스 %.2f · GK출동 %.2f 회수 %.2f · 롱패스 %.1f%% · 평균 패스 %.1f' % (
            cl / n, cf / n, cb / n, ol / n, go / n, gp / n, lg, ad))
    print('콘솔 오류(404 제외) %d %s' % (len(errs), errs[:3]))
    if a.json:
        with open(a.json, 'w') as fh:
            json.dump(dict(rows=rows, errs=errs, touch=a.touch), fh, ensure_ascii=False, indent=1)


if __name__ == '__main__':
    main()
