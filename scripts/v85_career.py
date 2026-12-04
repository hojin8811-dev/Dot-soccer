#!/usr/bin/env python3
"""v85 — 장기 커리어(시즌5+) 상태에서 클럽>유산·기록 카드가 채워졌을 때 레이아웃 확인.

특수 룰 시즌 · 구단 유산(별/계약) · 리그 생태계 · 세계 클럽 월드컵(해금) 카드를
상태로 강제로 채운 뒤 유산·기록 탭을 캡처하고 가로 넘침·콘솔 오류를 본다.
"""
import os, sys, subprocess, time
os.environ.setdefault('PLAYWRIGHT_BROWSERS_PATH', '/workspace/.pw-browsers')
os.environ['LD_LIBRARY_PATH'] = '/workspace/.cache/syslibs/usr/lib/x86_64-linux-gnu'
from playwright.sync_api import sync_playwright  # noqa: E402

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PORT = int(os.environ.get('PORT', '8901'))
OUT = os.path.join(REPO, 'preview/v85')
Q = '?v=85&b=88'
BASE = 'http://127.0.0.1:%d/' % PORT
ERRS = []


def main():
    srv = subprocess.Popen([sys.executable, '-m', 'http.server', str(PORT), '--bind', '127.0.0.1'],
                           cwd=REPO, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    time.sleep(1.0)
    try:
        with sync_playwright() as p:
            br = p.chromium.launch()
            pg = br.new_page(viewport={'width': 844, 'height': 390}, device_scale_factor=2,
                             is_mobile=True, has_touch=True)
            pg.on('console', lambda m: ERRS.append('console:' + m.text[:160]) if m.type == 'error' else None)
            pg.on('pageerror', lambda e: ERRS.append('pageerror:' + str(e)[:200]))
            pg.goto(BASE + Q + '&notitle=1', wait_until='load')
            pg.wait_for_timeout(1500)
            pg.evaluate("""() => { localStorage.clear(); DS.game.defaultState();
                const S = DS.game.state(); S.tut = {done:true, step:0, runs:1};
                DS.game.save(); DS.game.renderAll(); DS.game.closeModal(); }""")
            pg.wait_for_timeout(300)
            st = pg.evaluate("""() => {
              const S = DS.game.state();
              /* 장기 커리어 상태를 강제로 만든다 — 시즌 5, 특수 룰 · 구단 별 · 생태계 · 클럽 월드컵 해금 */
              S.season = 5;
              S.long.rule = { season: 5, key: 'u21', opts: ['u21', 'home'], played: 12, comply: 9, grand: false, picked: true };
              S.long.legacy.numbers = [{ id: 'lg1', no: 7, name: '차이안', pos: 'RWF', season: 3, apps: 120, goals: 44, assists: 31 },
                                        { id: 'lg2', no: 10, name: '전하준', pos: 'LB', season: 4, apps: 98, goals: 6, assists: 22 }];
              S.long.legacy.buff = { train: 3, morale: 2, youth: 4 };
              S.long.legacy.stars = 7;
              S.long.contract = { start: 4, end: 6, years: 3, renew: 0, chapter: 2, club: S.club.name, ask: false };
              S.long.ai.lastEco = { season: 4, wonder: { name: '김도윤', teamShort: '별빛', pos: 'FW', age: 19, ovr: 84 },
                                    surprise: { name: '벽호 유나이티드', gain: 6, strength: 74 },
                                    fall: { name: '설악 FC', strength: 58 }, mine: 71, avg: 69, boost: 2 };
              S.long.cwc.q = 1; S.long.cwc.r = 0; S.long.cwc.champion = null; S.long.cwc.trophies = 1;
              S.long.cwc.rounds = [[{ h: 'me', a: 'byeoksan', hs: 2, as: 1, win: 'me' }]];
              DS.game.save(); DS.game.renderAll();
              document.querySelector('[data-act=tab][data-tab=club]').click();
              DS.game.viewClub('record');
              const s = document.getElementById('screen-club');
              return { txt: ['구단 유산', '세계 클럽 월드컵', '특수 룰 시즌', '리그 생태계'].filter(k => s.innerText.indexOf(k) < 0),
                       cards: s.querySelectorAll(':scope > .card').length,
                       overX: s.scrollWidth - s.clientWidth,
                       mainX: document.getElementById('main').scrollWidth - document.getElementById('main').clientWidth };
            }""")
            print(st, flush=True)
            pg.wait_for_timeout(600)
            pg.screenshot(path=os.path.join(OUT, 'v85-record-career.png'))
            # 스크롤해서 룰·월드컵 카드 확인
            pg.evaluate("() => { document.getElementById('main').scrollTop = 300; }")
            pg.wait_for_timeout(400)
            pg.screenshot(path=os.path.join(OUT, 'v85-record-career-2.png'))
            print('ERRS', len(ERRS), ERRS[:5], flush=True)
            br.close()
    finally:
        srv.terminate()


if __name__ == '__main__':
    main()
