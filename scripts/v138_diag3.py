#!/usr/bin/env python3
"""v138 진단 3 — 90분 실경기 소크: 프리킥 셋피스 수 vs spLaunch 기록 수(=giveBall 분기) · 공 점프."""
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
  const v15 = M.v15(), v18 = M.v18(), v50 = M.v50(), v98 = M.v98();
  const fk = (v18.spLaunch || []).filter(x => x.type === 'fk');
  return {
    score: [q.home, q.away], shots: q.shots,
    sp: v15.setpiece,
    launchN: fk.length, launchMaxD: fk.reduce((m, x) => Math.max(m, x.d), 0),
    launchTypes: (v18.spLaunch || []).reduce((o, x) => { o[x.type] = (o[x.type] || 0) + 1; return o; }, {}),
    fkShort: v98.t.fkShort, fkCross: v98.t.fkCross, fkDirect: v98.t.fkDirect,
    fouls: v98.t.fouls, lastFoul: v98.t.lastFoul,
    jump: v50.jump, jumpScripted: v50.jumpScripted, maxD: v50.maxD, maxAt: v50.maxAt,
    jumps: (v50.jumps || []).slice(0, 6)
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
        boot(pg)
        for i in range(3):
            boot(pg)
            start_match(pg)
            r = pg.evaluate(SOAK)
            print('=== match', i, json.dumps(r, ensure_ascii=False)[:1200], flush=True)
        br.close()
    finally:
        srv.terminate()
