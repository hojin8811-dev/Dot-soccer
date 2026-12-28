#!/usr/bin/env python3
"""v289 — 실험장 이식 2단계 검증 (로컬만, 푸시 금지).
- 카드 27종 전부: qaCard 전후 엔진 파라미터(CMD.p) 변화 단언 (장면 번역 증거)
- 실제 손패 playCard: 모멘텀 차감/사용 횟수/손패 교체/버프 활성
- 전술: setTouch(라인/압박/포커스)·setTactics(총공세)·setCustomTactics(폭)·teamTalk
- 교체: subState 벤치 -> substitute -> XI/교체 로그/남은 횟수 반영
- 844x390 x2 캡처(카드 전/후), 스킵 종료, 롤백 qaLab(0), 구세이브, pageerror 0
"""
import os, sys, json, functools, http.server, socketserver, threading, importlib.util
sys.path.insert(0, os.path.expanduser('~/.local/lib/python3.12/site-packages'))
from playwright.sync_api import sync_playwright
HERE = os.path.dirname(os.path.abspath(__file__)); REPO = os.path.dirname(HERE)
WS = os.path.dirname(REPO)
PORT = int(os.environ.get('DS_PORT', '9979'))
BASE = 'http://127.0.0.1:%d/' % PORT
def load(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    mod = importlib.util.module_from_spec(spec); spec.loader.exec_module(mod); return mod
V97 = load('v289_v97', os.path.join(HERE, 'v97_check.py'))
class HX(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a): pass

def main():
    errs = []; out = {}
    socketserver.TCPServer.allow_reuse_address = True
    srv = socketserver.ThreadingTCPServer(('127.0.0.1', PORT), functools.partial(HX, directory=REPO))
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    with sync_playwright() as pw:
        br = pw.chromium.launch(
            executable_path='/home/hatch/.cache/ms-playwright/chromium-1260/chrome-linux64/chrome',
            args=['--no-sandbox', '--disable-dev-shm-usage'])
        pg = br.new_page(viewport={'width': 844, 'height': 390})
        pg.on('pageerror', lambda e: errs.append(str(e)[:200]))
        pg.goto(BASE + '?v=289&b=321&lang=ko&notitle=1&noopening=1', wait_until='load', timeout=120000)
        pg.wait_for_timeout(2000)
        pg.evaluate(V97.CLEAN); pg.wait_for_timeout(400)
        out['qaLabDefault'] = pg.evaluate("() => DS.Match.qaLab()")
        pg.evaluate("() => { try { DS.game.act('kickoff'); } catch(e){ window.__koErr=String(e); } }")
        pg.wait_for_timeout(5000)
        out['lab1'] = pg.evaluate("() => DS.Match.labState()")
        out['handHud'] = pg.evaluate("""() => ({hand: DS.Match.handState().hand.map(c=>c.key),
            momentum: DS.Match.handState().momentum,
            handDom: document.querySelectorAll('#m-hand [data-act="playcard"], #m-hand button').length})""")
        pg.screenshot(path=os.path.join(WS, 'dot-soccer-v289-before.png'))

        # 카드 27종 전후 파라미터 변화 (버프 초기화 후 1장씩)
        out['cards'] = pg.evaluate("""() => {
          const res = {};
          for (const def of DS.CARDS) {
            DS.Match.qaCardClear();
            const before = DS.Match.labState().params;
            const momB = DS.Match.labState().momentum;
            const ok = DS.Match.qaCard(def.key);
            const st = DS.Match.labState();
            const diff = Object.keys(st.params).filter(k =>
              Math.abs((st.params[k]||0) - (before[k]||0)) > 0.001);
            res[def.key] = {ok, diff, buffs: st.buffs, momDelta: st.momentum - momB};
          }
          DS.Match.qaCardClear();
          return res;
        }""")
        out['cardKeys'] = pg.evaluate("() => DS.Match.labCardKeys()")

        # 실제 손패 사용
        out['playCard'] = pg.evaluate("""() => {
          DS.Match.v131Mom(100);
          const before = DS.Match.labState();
          const key = before.hand[0];
          const cost = DS.cardOf(key).cost;
          const ok = DS.Match.playCard(key);
          const after = DS.Match.labState();
          return {key, cost, ok, uses: after.uses, buffs: after.buffs,
                  momBefore: before.momentum, momAfter: after.momentum,
                  handAfter: after.hand};
        }""")

        # 전술 변경 반영
        out['tactics'] = pg.evaluate("""() => {
          const r = {};
          DS.Match.setTouch('line', 'very_deep');
          r.deepLine = DS.Match.labState().params.line;
          DS.Match.setTouch('line', 'very_high');
          r.highLine = DS.Match.labState().params.line;
          DS.Match.setTouch('pressing', 'gegen');
          r.gegenPress = DS.Match.labState().params.press;
          DS.Match.setTouch('focus', 'left');
          r.focus = DS.Match.labState().params.focus;
          DS.Match.setTactics('allout');
          r.mentality = DS.Match.touchState().mentality;
          r.alloutRun = DS.Match.labState().params.run;
          DS.Match.setCustomTactics({wide: 100});
          r.wide100 = DS.Match.labState().params.width;
          DS.Match.setCustomTactics({wide: 0});
          r.wide0 = DS.Match.labState().params.width;
          DS.Match.setCustomTactics({wide: 50});
          DS.Match.teamTalk('push');
          r.talk = DS.Match.talkState().key;
          r.touch = DS.Match.touchState();
          return r;
        }""")

        # 카드 장면 캡처: 게겐프레싱 + 총공세 상태로 몇 초 진행
        pg.evaluate("""() => { DS.Match.qaCardClear();
          DS.Match.setTouch('mentality','balanced'); DS.Match.setTouch('pressing','normal');
          DS.Match.setTouch('line','standard'); DS.Match.setTouch('focus','balance');
          DS.Match.teamTalk(''); DS.Match.qaCard('gegen'); }""")
        pg.wait_for_timeout(3500)
        out['labCardScene'] = pg.evaluate("() => DS.Match.labState()")
        pg.screenshot(path=os.path.join(WS, 'dot-soccer-v289-card.png'))

        # 교체 반영
        out['sub'] = pg.evaluate("""() => {
          const st = DS.Match.subState();
          const bench = st.bench[0];
          const outP = st.onPitch.filter(p => p.role !== 'GK')[5] || st.onPitch[5];
          const ok = DS.Match.substitute(bench.id, outP.id);
          const after = DS.Match.labState();
          const st2 = DS.Match.subState();
          return {benchId: bench.id, benchName: bench.name, outId: outP.id,
                  outName: outP.name, ok, subsLeft: after.subsLeft,
                  subLog: after.subLog,
                  inXI: after.homeXI.some(p => p.id === bench.id),
                  outGone: !after.homeXI.some(p => p.id === outP.id),
                  benchLeft: st2.bench.length,
                  adviceOk: !!DS.Match.adviceState()};
        }""")
        pg.wait_for_timeout(1500)
        pg.screenshot(path=os.path.join(WS, 'dot-soccer-v289-sub.png'))

        # 스킵 종료
        pg.evaluate("() => DS.Match.skipToEnd()")
        pg.wait_for_timeout(3500)
        out['afterSkip'] = pg.evaluate("""() => ({running: !!DS.Match.running,
            text: document.body.innerText.slice(0, 200)})""")
        out['saveKeys'] = pg.evaluate("""() => {
            const keys = Object.keys(localStorage); let bad = [];
            for (const k of keys) { const v = localStorage.getItem(k) || '';
              if (v.includes('lab289') || v.includes('V289')) bad.push(k); }
            return {keys: keys.length, bad}; }""")

        # 롤백 구 엔진
        pg.evaluate("() => { DS.Match.qaLab(0); try { DS.game.act('kickoff'); } catch(e){} }")
        pg.wait_for_timeout(5000)
        out['rollback'] = pg.evaluate("""() => ({qa: DS.Match.qaLab(), running: !!DS.Match.running,
            labRunning: DS.Match.labState().running})""")
        pg.screenshot(path=os.path.join(WS, 'dot-soccer-v289-rollback.png'))
        pg.evaluate("() => { if (DS.Match.running) DS.Match.stop(); DS.Match.qaLab(1); }")
        pg.reload(wait_until='load', timeout=120000); pg.wait_for_timeout(2000)
        out['reload'] = pg.evaluate("() => ({state: !!(DS.game && DS.game.state && DS.game.state()), qa: DS.Match.qaLab()})")
        br.close()
    out['errs'] = errs
    print(json.dumps(out, ensure_ascii=False, indent=1))
    cards = out.get('cards', {})
    cards_ok = len(cards) == 27 and all(v['ok'] and v['diff'] for v in cards.values())
    t = out.get('tactics', {}); pc = out.get('playCard', {}); sb = out.get('sub', {})
    ok = (out['qaLabDefault']['on'] == 1 and out['lab1']['running']
          and len(out['lab1']['hand']) == 3 and out['handHud']['handDom'] >= 3 and cards_ok
          and len(out['cardKeys']) == 27
          and pc.get('ok') and pc.get('uses') == 1 and pc.get('buffs')
          and pc.get('momAfter', 999) < pc.get('momBefore', 0)
          and t.get('highLine', 0) > t.get('deepLine', 0) + 10
          and t.get('gegenPress', 0) >= 1.4 and t.get('focus') == -1
          and t.get('mentality') == 'allout' and t.get('wide100', 0) > t.get('wide0', 9)
          and t.get('talk') == 'push'
          and sb.get('ok') and sb.get('inXI') and sb.get('outGone')
          and sb.get('subsLeft') == 4 and sb.get('adviceOk')
          and not out['afterSkip']['running'] and not out['saveKeys']['bad']
          and out['rollback']['running'] and not out['rollback']['labRunning']
          and out['reload']['state'] and not errs)
    print('cards_ok', cards_ok, 'n=', len(cards))
    print('V289 CHECK', 'PASS' if ok else 'FAIL')
    return 0 if ok else 1

if __name__ == '__main__':
    sys.exit(main())
