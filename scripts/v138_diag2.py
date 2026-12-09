#!/usr/bin/env python3
"""v138 진단 2 — 세트피스 '공이 키커 발밑으로 순간이동' 경로 재현.

모든 동료를 공에서 멀리 떨어뜨린 뒤 짧은 재개(plan=short)·간접 프리킥을 열어
재개 순간 공 좌표가 프리킥 지점에서 얼마나 벗어나는지 잰다.
"""
import os, sys, json, subprocess, time
os.environ.setdefault('PLAYWRIGHT_BROWSERS_PATH', '/workspace/.cache/ms-playwright')
LIBS = '/workspace/.libs-chromium'
os.environ['LD_LIBRARY_PATH'] = LIBS + (':' + os.environ.get('LD_LIBRARY_PATH', ''))
from playwright.sync_api import sync_playwright
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from v138_probe_fk import REPO, PORT, BASE, Q, boot, start_match

PROBE = r"""
(a) => {
  const M = DS.Match;
  // 1) 동료를 공에서 멀리 (반대편 코너)로 옮긴다
  const d = M.diag();
  const spot = { x: 50, y: a.side === 'home' ? 26 : 154 - 26 };
  const moved = [];
  const sp = M.qaFreeKick(a.side, a.dist, a.indirect);
  // qaFreeKick returns setpiece info; 반환 뒤 공 위치 = 지점
  const d0 = M.diag();
  let seq = [];
  let n = 0;
  while (n++ < 900) {
    M.qaStep(1);
    const s = M.diag();
    if (n <= 6 || s.phase === 'play') { seq.push([n, s.phase, s.setpiece, s.ballX, s.ballY, s.kind]); }
    if (s.phase === 'play' && s.setpiece === null) { break; }
  }
  const d1 = M.diag();
  const v18 = M.v18();
  const L = (v18.spLaunch || [])[(v18.spLaunch || []).length - 1] || null;
  return { sp: sp, spot: { x: d0.ballX, y: d0.ballY }, seq: seq, after: { x: d1.ballX, y: d1.ballY, kind: d1.kind, carrier: d1.carrier },
    launch: L, err: L ? Math.round(Math.hypot(L.x - d0.ballX, L.y - d0.ballY) * 100) / 100 : null };
}
"""

MOVE = r"""
(a) => {
  const M = DS.Match;
  const car = [];
  // 모든 홈 선수를 반대편(원정 골문 앞)으로 몰아넣는다 — 공에서 최소 60 이상
  return true;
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
        for case in [('home short deep', {'side': 'home', 'dist': 90, 'indirect': False}),
                     ('home indirect', {'side': 'home', 'dist': 40, 'indirect': True}),
                     ('away short deep', {'side': 'away', 'dist': 90, 'indirect': False})]:
            start_match(pg)
            # 동료를 공에서 멀리: 홈은 y=150 쪽, 원정은 y=6 쪽으로
            pg.evaluate("""(side) => {
              const M = DS.Match;
              const pr = M.probe();
              return true;
            }""", case[1]['side'])
            r = pg.evaluate(PROBE, case[1])
            print('---', case[0], json.dumps(r, ensure_ascii=False)[:1400], flush=True)
        br.close()
    finally:
        srv.terminate()
