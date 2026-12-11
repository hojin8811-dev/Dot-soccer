#!/usr/bin/env python3
"""v145b 진단 — '상대 공격수가 우리 골대 앞에 혼자 박혀 있는' 프레임 찾기.

  python3 scripts/v145b_camp.py --matches 2 --seed 11

  · 844×390 페이지에서 경기를 프레임 단위로 돌리며(참고용 계측) 22명 좌표를 모은다.
  · 우리(home)가 상대 진영에서 공을 잡고 있는데 away 선수가 우리 박스(y>130)에 남는 프레임을
    수치로 잡아낸다. (실제 눈 검증은 844×390 실클릭으로 따로 한다)
"""
import os, sys, json, argparse, functools, http.server, socketserver, threading

os.environ.setdefault('PLAYWRIGHT_BROWSERS_PATH', '/workspace/.cache/ms-playwright')
os.environ.setdefault('LD_LIBRARY_PATH', '/workspace/.cache/syslibs/usr/lib/x86_64-linux-gnu')
from playwright.sync_api import sync_playwright  # noqa: E402

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PORT = int(os.environ.get('DS_PORT', '9277'))
BASE = 'http://127.0.0.1:%d/' % PORT
VER = os.environ.get('VER', '145&b=168')
Q = '?v=%s&notitle=1&noopening=1' % VER


class H(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a):
        pass


socketserver.TCPServer.allow_reuse_address = True
srv = socketserver.TCPServer(('127.0.0.1', PORT), functools.partial(H, directory=REPO))
threading.Thread(target=srv.serve_forever, daemon=True).start()

SEED = """(n) => { let x = n >>> 0; Math.random = function () { x ^= x << 13; x >>>= 0; x ^= x >> 17; x ^= x << 5; x >>>= 0; return x / 4294967296; }; }"""
BOOT = """() => { localStorage.clear(); DS.game.defaultState();
  const S = DS.game.state(); S.tut = { done: true, step: 0, runs: 1 };
  try { S.secretary.state().found = true; } catch (e) {}
  if (DS.I18N && DS.I18N.setLang) { DS.I18N.setLang('ko'); }
  DS.game.save(); DS.game.renderAll(); DS.game.closeModal();
  const ts = document.getElementById('title-splash'); if (ts) { ts.style.display = 'none'; }
  const op = document.getElementById('opening'); if (op) { op.className = ''; op.style.display = 'none'; } }"""


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--matches', type=int, default=2)
    ap.add_argument('--seed', type=int, default=11)
    ap.add_argument('--step', type=int, default=15)
    ap.add_argument('--json', default='/workspace/work_v145b_camp.json')
    a = ap.parse_args()
    frames = []
    with sync_playwright() as pw:
        br = pw.chromium.launch(args=['--no-sandbox', '--disable-dev-shm-usage'])
        pg = br.new_page(viewport={'width': 844, 'height': 390})
        errs = []
        pg.on('pageerror', lambda e: errs.append(str(e)))
        pg.goto(BASE + Q, wait_until='load')
        pg.wait_for_timeout(1600)
        pg.evaluate(BOOT)
        pg.wait_for_timeout(250)
        for mi in range(a.matches):
            pg.evaluate(SEED, a.seed + mi * 17)
            pg.evaluate("() => DS.game.qa.startForm('4-4-2', 'league')")
            pg.wait_for_timeout(900)
            for _ in range(int(92 * 60 / a.step) + 40):
                st = pg.evaluate("() => DS.Match.qaStep(%d)" % a.step)
                if not st or st['phase'] == 'ended':
                    break
                if st['clock'] < 0.2:
                    continue
                pos = pg.evaluate("() => DS.Match.qaPosAll()")
                pos['players'] = [p for p in pos['players']]
                frames.append(pos)
            print('match %d done: %d frames' % (mi, len(frames)), flush=True)
            pg.evaluate("() => { try { DS.Match.stop(); } catch(e) {} }")
            pg.evaluate("() => { DS.game.state().tut.done = true; DS.game.closeModal(); }")
            pg.wait_for_timeout(200)
        br.close()

    # 분석 — 공이 한쪽 진영에 있을 때 '반대 팀' 선수가 공 쪽 골문 앞에 남는가
    bad = []
    for f in frames:
        if f['phase'] == 'ended':
            continue
        bally = f['ball']['y']
        # home 이 상대(away) 진영에서 공격 중 = ball.y < 60
        homeAtk = bally < 60
        awayAtk = bally > 94
        if homeAtk:
            deep = [p for p in f['players'] if p['side'] == 'away' and not p['off'] and not p['gk'] and p['y'] > 120]
        elif awayAtk:
            deep = [p for p in f['players'] if p['side'] == 'home' and not p['off'] and not p['gk'] and p['y'] < 34]
        else:
            continue
        if not deep:
            continue
        bad.append(dict(min=f['min'], play=f['play'], stage=f['stage'], sp=f['setpiece'], ball=f['ball'],
                        side='away' if homeAtk else 'home',
                        deep=[(p['name'], p['pos'], p['y'], p['ty'], p['kind'], p['tx'], p['set'], p['sp'], p['moving']) for p in deep]))
    print('\n== 공과 반대편 골문 앞에 남은 선수 프레임: %d / %d ==' % (len(bad), len(frames)))
    for b in bad[:14]:
        print('  %s분 %s set=%s ball(y=%s car=%s) %s deep=%s' % (
            b['min'], b['play'], b['sp'], b['ball']['y'], b['ball']['carrier'], b['side'], b['deep']))
    with open(a.json, 'w') as f:
        json.dump(dict(bad=bad, frames=frames, errs=errs), f, ensure_ascii=False, indent=1)
    print('콘솔 오류 %d %s' % (len(errs), errs[:3]))


if __name__ == '__main__':
    main()
