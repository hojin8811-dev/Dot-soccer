#!/usr/bin/env python3
"""v236 — 시설 2차(유소년 아카데미·의료실) 검증.

  python3 scripts/v236_facility2_check.py

확인: 옛 세이브 tier 0 · 아카데미 갈래(정원/오디션/코칭비/EXP/승격 제한)
· 의료실 갈래(회복/휴식/드링크/게이트/소모 상한) · 유지비 미납 정지/복구
· UI 카드/갈래 시트 스크린샷 · pageerror 0
"""
import os, functools, http.server, socketserver, threading, importlib.util, json
from playwright.sync_api import sync_playwright

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(HERE)
PORT = int(os.environ.get('DS_PORT', '9796'))
BASE = 'http://127.0.0.1:%d/' % PORT
BOOT = 'index.html?lang=ko&notitle=1&noopening=1'
SHOTS = os.path.expanduser('~/workspace/projects')


def _load(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


V97 = _load('v236_v97', os.path.join(HERE, 'v97_check.py'))


class HX(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a):
        pass

    def handle_error(self, *a):
        pass


def main():
    socketserver.TCPServer.allow_reuse_address = True
    srv = socketserver.ThreadingTCPServer(('127.0.0.1', PORT), functools.partial(HX, directory=REPO))
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    errs = []
    with sync_playwright() as pw:
        br = pw.chromium.launch(
            executable_path='/home/hatch/.cache/ms-playwright/chromium-1259/chrome-linux64/chrome',
            args=['--no-sandbox', '--disable-dev-shm-usage'])
        pg = br.new_page(viewport={'width': 844, 'height': 390})
        pg.on('pageerror', lambda e: errs.append(str(e)[:160]))
        pg.goto(BASE + BOOT, wait_until='load')
        pg.wait_for_timeout(2000)
        pg.evaluate(V97.CLEAN)
        pg.wait_for_timeout(500)

        # 1) 기초 상태 — 효과 중립
        st = pg.evaluate("() => DS.game.v235.state()")
        print('init', st['fac']['academy'], st['fac']['medical'], st['fx'])
        assert st['fac']['academy']['tier'] == 0 and st['fac']['medical']['tier'] == 0
        fx = st['fx']
        assert fx['youthSize'] == 3 and fx['auditionN'] == 3 and fx['promoMax'] == 1
        assert fx['youthCost'] == 500 and fx['medDelta'] == 0 and fx['gate'] == 30
        assert fx['drinkGain'] == 10 and fx['condCapL'] == 99

        # 2) 아카데미 대량 발굴 확장 — 공사 중 정지 + 동시 공사 제한
        out = pg.evaluate("""() => {
          const S = DS.game.state(); S.money += 120000; DS.game.save();
          const r1 = DS.game.v235.build('academy', 'mass');
          const r2 = DS.game.v235.build('medical', 'recover');
          return { r1, r2, st: DS.game.v235.state() };
        }""")
        print('academy expand', out['r1'], out['r2'])
        assert out['r1']['ok'] and out['r1']['cost'] == 9000 and out['r1']['rounds'] == 2
        assert not out['r2']['ok']
        assert out['st']['fac']['academy']['active'] is None

        # 3) 공사 완료 — 정원 4 · 오디션 5 · 코칭 750
        st = pg.evaluate("""() => { const S = DS.game.state(); S.round = 2; DS.game.save();
          return DS.game.v235.state(); }""")
        print('mass active', st['fac']['academy'], st['fx'])
        assert st['fac']['academy']['active'] == 'mass'
        assert st['fx']['youthSize'] == 4 and st['fx']['auditionN'] == 5
        assert st['fx']['youthCost'] == 750
        assert st['fac']['academy']['upkeepSeason'] == 1500
        assert st['fac']['academy']['upkeepRound'] == 39

        # 4) 유지비 차감 → 미납 정지 → 복구
        out = pg.evaluate("""() => {
          const S = DS.game.state(); const m0 = S.money;
          const s1 = DS.game.v235.settle(); const m1 = S.money;
          S.money = 0; const s2 = DS.game.v235.settle();
          const stopped = DS.game.v235.state();
          S.money = 5000; const s3 = DS.game.v235.settle();
          const resumed = DS.game.v235.state();
          return { m0, m1, s1, s2, s3, stopped: stopped.fac.academy, resumed: resumed.fac.academy,
                   stoppedFx: stopped.fx, resumedFx: resumed.fx };
        }""")
        print('upkeep', out)
        assert out['s1']['bill'] == 39 and out['m0'] - out['m1'] == 39
        assert out['stopped']['unpaid'] and out['stopped']['active'] is None
        assert out['stoppedFx']['youthSize'] == 3
        assert out['s3']['paid'] == 39 and out['resumed']['active'] == 'mass'
        assert out['resumedFx']['youthSize'] == 4

        # 5) 개막 전 갈래 변경 → 엘리트 (오디션 2 · EXP 1.10 · 유지비 1.5배)
        out = pg.evaluate("""() => {
          const S = DS.game.state();
          const mid = DS.game.v235.build('academy', 'elite');
          S.round = 0; S.season = 2; DS.game.save();
          const pre = DS.game.v235.build('academy', 'elite');
          S.round = 3; DS.game.save();
          return { mid, pre, st: DS.game.v235.state() };
        }""")
        print('elite', out['mid'], out['pre'], out['st']['fx'])
        assert not out['mid']['ok']
        assert out['pre']['ok'] and out['pre']['cost'] == 4500
        assert out['st']['fx']['auditionN'] == 2
        assert abs(out['st']['fx']['youthExpK'] - 1.10) < 1e-9
        assert out['st']['fac']['academy']['upkeepSeason'] == 2250

        # 6) 의료실 회복 중심 — 회복 +3 · 휴식 +2 · 드링크 8
        rest0 = out['st']['fx']['restNow']
        out = pg.evaluate("""() => {
          DS.game.state().money += 60000; const r = DS.game.v235.build('medical', 'recover');
          const S = DS.game.state(); S.round = 5; DS.game.save();
          return { r, st: DS.game.v235.state() };
        }""")
        print('medical recover', out['r'], out['st']['fx'])
        assert out['r']['ok'] and out['r']['cost'] == 6000
        assert out['st']['fx']['medDelta'] == 3
        assert out['st']['fx']['restBonus'] == 2
        assert out['st']['fx']['restNow'] == rest0 + 2
        assert out['st']['fx']['drinkGain'] == 8
        assert out['st']['fac']['medical']['upkeepSeason'] == 900

        # 7) 개막 전 변경 → 강행 관리 (게이트 25 · 회복 -2 · 폼 완화 0.35)
        out = pg.evaluate("""() => {
          const S = DS.game.state(); S.round = 0; S.season = 3; DS.game.save();
          const pre = DS.game.v235.build('medical', 'push');
          S.round = 3; DS.game.save();
          return { pre, st: DS.game.v235.state() };
        }""")
        print('push', out['pre'], out['st']['fx'])
        assert out['pre']['ok'] and out['pre']['cost'] == 3000
        assert out['st']['fx']['gate'] == 25 and out['st']['fx']['medDelta'] == -2
        assert abs(out['st']['fx']['pushK'] - 0.35) < 1e-9

        # 8) 개막 전 변경 → 예방·데이터 (패배 소모 상한 12)
        out = pg.evaluate("""() => {
          const S = DS.game.state(); S.round = 0; S.season = 4; DS.game.save();
          const pre = DS.game.v235.build('medical', 'prevent');
          S.round = 3; DS.game.save();
          return { pre, st: DS.game.v235.state() };
        }""")
        print('prevent', out['pre'], out['st']['fx'])
        assert out['pre']['ok']
        assert out['st']['fx']['condCapL'] == 12 and out['st']['fx']['gate'] == 30

        # 8b) 아카데미 조기 승격 — 승격 2명 · 2군 EXP 1.15 · 배율 나이 19
        out = pg.evaluate("""() => {
          const S = DS.game.state(); S.round = 0; S.season = 5; S.money += 60000; DS.game.save();
          const pre = DS.game.v235.build('academy', 'early');
          S.round = 3; DS.game.save();
          return { pre, st: DS.game.v235.state() };
        }""")
        print('early', out['pre'], out['st']['fx'])
        assert out['pre']['ok']
        assert out['st']['fx']['promoMax'] == 2
        assert abs(out['st']['fx']['reserveExpK'] - 1.15) < 1e-9
        assert out['st']['fx']['youthAgeMax'] == 19

        # 9) UI — 아카데미 갈래 시트 + 의료실 카드 스크린샷
        pg.evaluate("() => { DS.game.v235.open('academy'); }")
        pg.wait_for_timeout(400)
        sheet = pg.evaluate("""() => {
          const m = document.getElementById('modal');
          const cards = m.querySelectorAll('.fac-branch').length;
          const foot = m.querySelector('.sheet-foot .btn');
          return { cards, footVisible: foot ? foot.getBoundingClientRect().bottom <= 390 : false,
                   text: m.innerText.slice(0, 200) };
        }""")
        print('sheet', sheet)
        assert sheet['cards'] == 3 and sheet['footVisible']
        pg.screenshot(path=os.path.join(SHOTS, 'dot-soccer-v236-academy-sheet.png'))
        pg.evaluate("() => { DS.game.closeModal(); DS.Hub.open('club', 'office'); }")
        pg.wait_for_timeout(600)
        card = pg.evaluate("""() => {
          const c = document.querySelector('[data-fac="medical"]');
          return c ? c.innerText.replace(/\\n/g, ' | ').slice(0, 220) : null;
        }""")
        print('medical card', card)
        assert card and '의료실' in card
        pg.screenshot(path=os.path.join(SHOTS, 'dot-soccer-v236-medical-card.png'))
        pg.evaluate("() => { DS.game.closeModal(); DS.Hub.open('shop', 'youth'); }")
        pg.wait_for_timeout(600)
        acard = pg.evaluate("""() => {
          const c = document.querySelector('[data-fac="academy"]');
          return c ? c.innerText.replace(/\\n/g, ' | ').slice(0, 220) : null;
        }""")
        print('academy card', acard)
        assert acard and '유소년 아카데미' in acard
        pg.screenshot(path=os.path.join(SHOTS, 'dot-soccer-v236-academy-card.png'))

        # 10) 옛 세이브 — fac2 삭제 후 재로드 tier 0
        old_raw = pg.evaluate("""() => {
          const raw = JSON.parse(localStorage.getItem(DS.game.saveKey));
          delete raw.fac2;
          return JSON.stringify(raw);
        }""")
        pg2 = br.new_page(viewport={'width': 844, 'height': 390})
        pg2.on('pageerror', lambda e: errs.append(str(e)[:160]))
        pg2.add_init_script(
            "localStorage.setItem('dot-soccer-v3-save', %s);" % json.dumps(old_raw))
        pg2.goto(BASE + BOOT, wait_until='load')
        pg2.wait_for_timeout(2000)
        st = pg2.evaluate("() => DS.game.v235.state()")
        print('old save', st['fac'], st['fx'])
        assert st['fac']['academy']['tier'] == 0 and st['fac']['medical']['tier'] == 0
        assert st['fx']['youthSize'] == 3 and st['fx']['gate'] == 30

        print('pageerrors', len(errs), errs[:3])
        assert not errs
        br.close()
    print('v236_facility2_check PASS')


if __name__ == '__main__':
    main()
