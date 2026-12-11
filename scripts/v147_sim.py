#!/usr/bin/env python3
"""v147 참고용 시뮬 — 세트피스 도착 대기·프레임 점프·코너 빈도·포지션별 득점 분포 측정.

  python3 scripts/v147_sim.py --matches 6

  · 시드는 경기마다 고정(같은 시드로 전후 비교).
  · 화면·세이브에는 영향 없음(검증은 실제 클릭으로 따로 한다 — scripts/v147_check.py).
  · 출력: 경기별 골(홈:원정) · 코너(홈/원정) · DF 득점 비중 · 프레임 점프(>5유닛) ·
          세트피스 도착 대기(초) · 벽 이탈(유닛)
"""
import os, json, argparse, functools, http.server, socketserver, threading

os.environ.setdefault('PLAYWRIGHT_BROWSERS_PATH', '/workspace/.cache/ms-playwright')
os.environ.setdefault('LD_LIBRARY_PATH', '/workspace/.cache/syslibs/usr/lib/x86_64-linux-gnu')
from playwright.sync_api import sync_playwright  # noqa: E402

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PORT = int(os.environ.get('DS_PORT', '9512'))
VER = os.environ.get('VER', '146&b=170')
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
  const ts = document.getElementById('title-splash'); if (ts) { ts.style.display = 'none'; }
  const op = document.getElementById('opening'); if (op) { op.className = ''; op.style.display = 'none'; }
}"""

READ = """() => {
  const M = DS.Match, v = M.v147(), g = M.v130();
  const by = { home: { DF: 0, MF: 0, FW: 0, GK: 0, all: 0 }, away: { DF: 0, MF: 0, FW: 0, GK: 0, all: 0 } };
  g.players.forEach(function (p) {
    const grp = DS.groupOf ? DS.groupOf(p.pos) : (/GK/.test(p.pos) ? 'GK' : (/CB|LB|RB|LWB|RWB|SW/.test(p.pos) ? 'DF' : (/DM|CM|AM|LM|RM|M/.test(p.pos) ? 'MF' : 'FW')));
    const n = (p.c && p.c.gl) || 0;
    if (!n) { return; }
    by[p.side][grp] += n; by[p.side].all += n;
  });
  return { min: v ? null : null, jumps: v.jumps, jumpList: v.jumpList.slice(0, 6),
    stepCapHits: v.stepCapHits, sepCapHits: v.sepCapHits, snapSkip: v.snapSkip,
    spWait: v.spWait, corners: v.corners, cornerFirstH: v.cornerFirstH, missionFail: v.missionFail,
    takerSkip: v.takerSkip, mission: v.mission, src: v.src,
    wallTagSkip: v.wallTagSkip, wallTagDraw: v.wallTagDraw, goals: by,
    score: [M.homeScore, M.awayScore], minute: g.minute };
}"""


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--matches', type=int, default=6)
    ap.add_argument('--seed', type=int, default=11)
    ap.add_argument('--fm', default='4-4-2')
    ap.add_argument('--json', default='')
    a = ap.parse_args()

    per = []
    errs = []
    with sync_playwright() as pw:
        br = pw.chromium.launch(args=['--no-sandbox', '--disable-dev-shm-usage'])
        pg = br.new_page(viewport={'width': 844, 'height': 390})
        pg.on('console', lambda m: errs.append(m.text) if m.type == 'error' else None)
        pg.on('pageerror', lambda e: errs.append(str(e)))
        pg.goto(BASE + Q, wait_until='load')
        pg.wait_for_timeout(1600)
        pg.evaluate(BOOT)
        pg.wait_for_timeout(250)
        for i in range(a.matches):
            pg.evaluate(SEED, a.seed + i * 17)
            pg.evaluate("(f) => DS.game.qa.startForm(f, 'league')", a.fm)
            pg.wait_for_timeout(900)
            if not pg.evaluate("() => !!(DS.Match && DS.Match.running)"):
                print('match %d did not start' % i)
                break
            pg.evaluate("() => DS.Match.qaRunTo(92, 900000)")
            r = pg.evaluate(READ)
            per.append(r)
            G = r['goals']
            dF = G['home']['DF'] + G['away']['DF']
            allg = G['home']['all'] + G['away']['all']
            print('M%d  %d분 %d:%d  코너 %d/%d (전반홈 %d)  골 %d  DF %d (%.0f%%)  FW %d  점프 %d  스냅skip %d  대기 %s  미션 %s' % (
                i, r['minute'], r['score'][0], r['score'][1], r['corners']['home'], r['corners']['away'],
                r['cornerFirstH'], allg, dF, (100.0 * dF / allg if allg else 0), G['home']['FW'] + G['away']['FW'],
                r['jumps'], r['snapSkip'], r['spWait'], (r['mission'] or {}).get('key')), flush=True)
            print('    src:', json.dumps(r.get('src') or {}, ensure_ascii=False), 'jumps/stepCap/sepCap', r['jumps'], r['stepCapHits'], r['sepCapHits'], flush=True)
            if r['jumpList']:
                print('    jumps:', json.dumps(r['jumpList'], ensure_ascii=False), flush=True)
            pg.evaluate("() => { try { DS.Match.stop(); } catch(e) {} }")
            pg.evaluate("() => { DS.game.state().tut.done = true; DS.game.closeModal(); }")
            pg.wait_for_timeout(200)
        br.close()

    n = max(1, len(per))
    tg = sum(r['goals']['home']['all'] + r['goals']['away']['all'] for r in per)
    tdf = sum(r['goals']['home']['DF'] + r['goals']['away']['DF'] for r in per)
    tfw = sum(r['goals']['home']['FW'] + r['goals']['away']['FW'] for r in per)
    tc = sum(r['corners']['home'] + r['corners']['away'] for r in per)
    tch = sum(r['corners']['home'] for r in per)
    tj = sum(r['jumps'] for r in per)
    waits = [w for r in per for w in [r['spWait']]]
    print('\n== 합계 %d경기 ==' % len(per))
    print('경기당 골 %.2f · DF 득점 %.1f%% (%d/%d) · FW %d' % (tg / n, (100.0 * tdf / tg if tg else 0), tdf, tg, tfw))
    print('경기당 코너 %.2f (홈 %.2f) · 전반 홈코너 표본 %s' % (tc / n, tch / n, [r['cornerFirstH'] for r in per]))
    print('세트피스 대기 표본 %s' % waits)
    print('프레임 점프(>5유닛) %d건 / %d경기' % (tj, len(per)))
    print('콘솔 오류 %d %s' % (len(errs), errs[:3]))
    if a.json:
        with open(a.json, 'w') as f:
            json.dump(dict(per=per, errs=errs), f, ensure_ascii=False, indent=1)


if __name__ == '__main__':
    main()
