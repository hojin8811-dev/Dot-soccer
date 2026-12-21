#!/usr/bin/env python3
"""v241 — 이동 모델 재설계(의도 커밋) + 전술 트레이드오프 + 죽은 스탯 연결 검증.

DS_MODE=measure : 측정만 (성향별 10경기)
기본(check)     : cfg·vis·개인편차 단언 + 동등 12경기 + 수비/총공세 각 8경기, pageerror 0
"""
import os, sys, functools, http.server, socketserver, threading, importlib.util
from collections import Counter
from playwright.sync_api import sync_playwright

HERE = os.path.dirname(os.path.abspath(__file__)); REPO = os.path.dirname(HERE)
PORT = int(os.environ.get('DS_PORT', '9796')); MODE = os.environ.get('DS_MODE', 'check')
BASE = 'http://127.0.0.1:%d/' % PORT

def load(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    mod = importlib.util.module_from_spec(spec); spec.loader.exec_module(mod); return mod

V97 = load('v241_v97', os.path.join(HERE, 'v97_check.py'))
V234 = load('v241_v234', os.path.join(HERE, 'v234_check.py'))

class HX(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a): pass

def run_matches(pg, ment, n, seed0=9100):
    rows = []
    for i in range(n):
        seed = seed0 + i * 41
        sc = {'hform': '4-4-2', 'htac': 'balanced', 'aform': '4-4-2', 'atac': 'balanced',
              'hovr': 70, 'aovr': 70, 'ment': ment}
        pg.evaluate("(a) => { (" + V97.SEED + ")(a.seed); return (" + V234.BUILD + ")(a); }",
                    dict(sc, seed=seed))
        r = pg.evaluate(V234.SIM, {'seed': seed})
        extra = pg.evaluate("""() => { const v = DS.Match.v183(); const t = DS.Match.v216().t;
          return {stamH: v.stam.home.avg, box: v.box.avg, sync: v.sync.pct,
                  move241: t.move241 || 0, pickH: t.pick.home}; }""")
        if r: rows.append(dict(r, **extra))
    return rows

def report(name, rows):
    n = len(rows)
    def avg(f): return sum(f(r) for r in rows) / n
    pk = Counter()
    for r in rows:
        for k, v in r['pickH'].items(): pk[k] += v
    tot = sum(pk.values()) or 1
    print('%-14s n=%d 득%.2f 실%.2f xG%.2f xGA%.2f 슛%.1f 피슛%.1f 점유%.1f 패스%.0f 체력%.1f 박스%.2f 동기%.0f%% 의도커밋%.0f 루트%s' % (
        name, n, avg(lambda r: r['home']), avg(lambda r: r['away']),
        avg(lambda r: r['xg']['home']), avg(lambda r: r['xg']['away']),
        avg(lambda r: r['shots']['home']), avg(lambda r: r['shots']['away']),
        avg(lambda r: r['poss']), avg(lambda r: r['passes']['home']),
        avg(lambda r: r['stamH']), avg(lambda r: r['box']), avg(lambda r: r['sync']),
        avg(lambda r: r['move241']),
        {k: round(v / tot * 100) for k, v in pk.most_common(5)}), flush=True)
    return rows

def main():
    socketserver.TCPServer.allow_reuse_address = True
    srv = socketserver.ThreadingTCPServer(('127.0.0.1', PORT), functools.partial(HX, directory=REPO))
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    errs = []
    with sync_playwright() as pw:
        br = pw.chromium.launch(executable_path='/home/hatch/.cache/ms-playwright/chromium-1260/chrome-linux64/chrome',
                                args=['--no-sandbox', '--disable-dev-shm-usage'])
        pg = br.new_page(viewport={'width': 844, 'height': 390})
        pg.on('pageerror', lambda e: errs.append(str(e)[:160]))
        pg.goto(BASE + '?lang=ko&notitle=1&noopening=1', wait_until='load')
        pg.wait_for_timeout(1800); pg.evaluate(V97.CLEAN); pg.wait_for_timeout(300)
        pg.evaluate("() => { try { DS.game.act('kickoff'); } catch(e){} }")
        pg.wait_for_timeout(1800)
        pg.evaluate("() => { if (DS.Match.running) DS.Match.stop(); if (DS.Match.qaSetFxSeed) DS.Match.qaSetFxSeed(777); }")

        cfg = pg.evaluate("() => DS.Match.v216().cfg")
        print('cfg move241=%s tac241=%s' % (cfg.get('move241'), cfg.get('tac241')), flush=True)

        # 죽은 스탯 연결: vis 존재 + 개인 편차로 같은 s/t/p 선수들의 세부 스탯이 갈리는지
        stat = pg.evaluate("""() => {
          const out = {vis: [], fin: [], pas: [], phy66: 0, pas66: 0};
          for (let i = 0; i < 40; i++) {
            const p = DS.makePlayer({id: 's' + i, pos: 'CM', s: 6, t: 6, p: 6, pot: 99,
              rarity: 'dong', trait: 'diligent', age: 25, name: 'S' + i});
            const ss = DS.subStats(p);
            out.vis.push(ss.vis); out.fin.push(ss.fin); out.pas.push(ss.pas);
            if (ss.phy >= 66) out.phy66++;
            if (ss.pas >= 66) out.pas66++;
          }
          const spread = a => Math.max(...a) - Math.min(...a);
          return {visSpread: spread(out.vis), finSpread: spread(out.fin), pasSpread: spread(out.pas),
                  visMin: Math.min(...out.vis), phy66: out.phy66, pas66: out.pas66};
        }""")
        print('substats', stat, flush=True)

        bal = report('balanced', run_matches(pg, 'balanced', 12))
        dfn = report('defensive', run_matches(pg, 'defensive', 8))
        alo = report('allout', run_matches(pg, 'allout', 8))
        br.close()

    print('pageerrors', len(errs), errs[:3], flush=True)
    if MODE == 'check':
        assert cfg.get('move241') == 1 and cfg.get('tac241') == 1, cfg
        assert stat['visMin'] > 20 and stat['visSpread'] >= 4, stat
        assert stat['finSpread'] >= 4 and stat['pasSpread'] >= 4, stat
        print('clocks', [r['clock'] for r in bal+dfn+alo], [r['phase'] for r in bal+dfn+alo])
        assert all(r['clock'] >= 85 for r in bal + dfn + alo)  # qaSim 상한 내 86~90분 도달
        assert sum(r['move241'] for r in bal) > 0
        assert not errs
        print('v241_check PASS', flush=True)
    return 0

if __name__ == '__main__':
    sys.exit(main())
