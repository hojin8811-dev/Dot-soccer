#!/usr/bin/env python3
"""v201 시즌 실측용 '전력 80' 세이브 만들기 — state-2r 선수 스탯·잠재만 올려 재생성한다.

  python3 scripts/v201_mkstate.py            # 기본 목표 전력 80
  DS_POWER=79 python3 scripts/v201_mkstate.py
"""
import os, json, functools, http.server, socketserver, threading
os.environ.setdefault('LD_LIBRARY_PATH', '/workspace/.libs/root/usr/lib/x86_64-linux-gnu:/workspace/.libs/root/lib/x86_64-linux-gnu')
from playwright.sync_api import sync_playwright

REPO = '/workspace/ds-v200-work'
PORT = 9793
SRC = '/workspace/downloads/v189/state-2r.json'
TARGET = float(os.environ.get('DS_POWER', '80'))
DST = os.environ.get('DST', '/workspace/downloads/v201-season/state-power%d.json' % round(TARGET))
Q = '?v=200&b=231&noopening=1'
os.makedirs(os.path.dirname(DST), exist_ok=True)


class H(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a):
        pass


socketserver.TCPServer.allow_reuse_address = True
srv = socketserver.TCPServer(('127.0.0.1', PORT), functools.partial(H, directory=REPO))
threading.Thread(target=srv.serve_forever, daemon=True).start()
BASE = 'http://127.0.0.1:%d/' % PORT

with sync_playwright() as p:
    br = p.chromium.launch(args=['--no-sandbox'])
    ctx = br.new_context(viewport={'width': 844, 'height': 390}, storage_state=SRC, service_workers='block')
    pg = ctx.new_page()
    pg.goto(BASE + 'index.html' + Q, wait_until='load')
    pg.wait_for_timeout(1200)
    pg.evaluate("() => { ['#title','#screen-title','#opening','#op'].forEach(s => document.querySelectorAll(s).forEach(e => e.style.setProperty('display','none','important'))); }")
    info = pg.evaluate("""(target) => {
      const S = DS.game.state();
      // 잠재 상한을 열고(동·은 등급도 100), 스탯을 공통 값 x 로 맞춘다(개인차 ±2 유지)
      const base = S.squad.map(p => p.s - p.t);      // 개인차 보존용
      for (const p of S.squad) { p.pot = 100; p.level = p.level || 0; }
      const xi = new Set(S.lineup);
      let x = 5, lo = 1, hi = 9.9, power = 0;
      for (let it = 0; it < 26; it++) {
        x = (lo + hi) / 2;
        S.squad.forEach((p, i) => {
          const d = ((i % 5) - 2) * 0.12;              // −0.24 ~ +0.24
          const k = xi.has(p.id) ? 1.0 : 0.80;          // 벤치는 한 단계 아래
          p.s = Math.max(1, Math.min(9.9, x * k + d));
          p.t = Math.max(1, Math.min(9.9, x * k - d));
          p.p = Math.max(1, Math.min(9.9, x * k));
          p.cond = 100;
        });
        DS.game.renderAll();
        power = DS.game.v193.stat().power;
        if (it < 4) window.__dbg = (window.__dbg||[]).concat([[Math.round(x*10)/10, power]]);
        if (power < target) lo = x; else hi = x;
      }
      // 자동 배치(전원 제자리) + 역할 자동 지정까지 끝낸 '정상 배치' 상태
      const al = document.querySelector('[data-act="autolineup"]'); if (al) al.click();
      S.condition = 100; S.money = 8174; S.round = 1; S.restRound = -1; S.season = 1;
      S.division = 2; S.seasonOver = false; S.drinkBuff = null;
      DS.game.save();
      return { dbg: window.__dbg, power: DS.game.v193.stat().power, ovr: S.squad.map(p => DS.ratingOf(p)),
               xiOvr: S.lineup.map(id => DS.ratingOf(S.squad.find(q => q.id === id))) };
    }""", TARGET)
    print('power', info['power'], 'dbg', info.get('dbg'))
    print('ovr', info['ovr'])
    print('xi ovr', info['xiOvr'])
    pg.wait_for_timeout(300)
    json.dump(ctx.storage_state(), open(DST, 'w'))
    print('saved', DST, os.path.getsize(DST))
    ctx.close()
    br.close()
