#!/usr/bin/env python3
"""v138 검증 — 90분 소크: 프리킥 셋피스 수 == 재개 기록 수 · 오차 d 최대값 · 반칙 지점 대조."""
import os, sys, json, subprocess, time
os.environ.setdefault('PLAYWRIGHT_BROWSERS_PATH', '/workspace/.cache/ms-playwright')
LIBS = '/workspace/.libs-chromium'
os.environ['LD_LIBRARY_PATH'] = LIBS + (':' + os.environ.get('LD_LIBRARY_PATH', ''))
from playwright.sync_api import sync_playwright
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from v138_probe_fk import REPO, PORT, BASE, Q, boot, start_match

SOAK = r"""
() => {
  const M = DS.Match;
  const q = M.qaSim({ maxMin: 100 });
  const v15 = M.v15(), v18 = M.v18(), v98 = M.v98(), v138 = M.v138();
  const fk = (v138.sp || []).filter(x => x.type === 'fk');
  const fkKick = fk.filter(x => x.out === 'kick' || x.out === 'take');
  return {
    score: [q.home, q.away], sp: v15.setpiece, fouls: v98.t.fouls,
    v138n: v138.n, seq: v138.seq, maxD: v138.maxD, over: v138.over, out: v138.out,
    fkRec: fk.length, fkNone: fk.filter(x => !x.out).length,
    fkMaxD: Math.max.apply(null, fk.map(x => x.d == null ? -1 : x.d).concat([0])),
    fkRows: fk.slice(-6),
    launchMaxD: (v18.spLaunch || []).reduce((m, x) => Math.max(m, x.d), 0)
  };
}
"""

with sync_playwright() as p:
    srv = subprocess.Popen([sys.executable, '-m', 'http.server', str(PORT), '--bind', '127.0.0.1'],
                           cwd=REPO, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    time.sleep(1.0)
    try:
        br = p.chromium.launch(args=['--no-sandbox', '--disable-dev-shm-usage'])
        pg = br.new_page()
        for i in range(3):
            boot(pg)
            start_match(pg)
            r = pg.evaluate(SOAK)
            print('=== match', i, json.dumps(r, ensure_ascii=False)[:1500], flush=True)
        br.close()
    finally:
        srv.terminate()
