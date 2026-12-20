#!/usr/bin/env python3
"""v237 — 시설 3차(경기장·상업) 검증.

  python3 scripts/v237_facility3_check.py

확인: 옛 세이브 tier 0 · 갈래 효과(부수입/스폰서/팬/입장료 상한/보드 보상)
· 공사 중 홈 3경기 매치데이 -30% · 유지비 미납 정지/복구
· UI 카드/갈래 시트 스크린샷 · pageerror 0
"""
import os, functools, http.server, socketserver, threading, importlib.util, json
from playwright.sync_api import sync_playwright

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(HERE)
PORT = int(os.environ.get('DS_PORT', '9797'))
BASE = 'http://127.0.0.1:%d/' % PORT
BOOT = 'index.html?lang=ko&notitle=1&noopening=1'
SHOTS = os.path.expanduser('~/workspace/projects')


def _load(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


V97 = _load('v237_v97', os.path.join(HERE, 'v97_check.py'))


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

        # 1) 기초 상태 — 효과 중립 (부수입 280 · 팬 +48% · 상한 10%)
        st = pg.evaluate("() => DS.game.v235.state()")
        print('init', st['fac']['stadium'], {k: st['fx'][k] for k in
              ('shopIncome', 'sponsorK', 'fanWinK', 'fanGainK', 'fanGateCap', 'mdayBaseK', 'boardK', 'homeCut')})
        assert st['fac']['stadium']['tier'] == 0
        fx = st['fx']
        assert fx['shopIncome'] == 280 and fx['sponsorK'] == 1 and fx['fanGainK'] == 1
        assert abs(fx['fanWinK'] - 1.48) < 1e-9 and abs(fx['fanGateCap'] - 0.10) < 1e-9
        assert fx['mdayBaseK'] == 1 and fx['boardK'] == 1 and fx['homeCut'] == 0
        mday0 = fx['incomeHomeWin']['mday']
        assert mday0 > 0

        # 2) 굿즈·상업 확장 — 공사 중 홈 매치데이 -30% (효과는 공사 후)
        out = pg.evaluate("""() => {
          const S = DS.game.state(); S.money += 200000; DS.game.save();
          const r = DS.game.v235.build('stadium', 'commerce');
          return { r, st: DS.game.v235.state() };
        }""")
        print('commerce expand', out['r'], out['st']['fac']['stadium'])
        assert out['r']['ok'] and out['r']['cost'] == 10000 and out['r']['rounds'] == 2
        assert out['st']['fac']['stadium']['active'] is None
        assert out['st']['fac']['stadium']['homeCut'] == 3
        cut_mday = out['st']['fx']['incomeHomeWin']['mday']
        print('mday base/cut', mday0, cut_mday)
        assert abs(cut_mday - round(mday0 * 0.7)) <= 1

        # 3) 공사 완료 — 부수입 520 · 스폰서 1.10 · 팬 증가 0.8 (홈 컷은 남음)
        st = pg.evaluate("""() => { const S = DS.game.state(); S.round = 2; DS.game.save();
          return DS.game.v235.state(); }""")
        print('commerce active', st['fac']['stadium'], st['fx']['shopIncome'], st['fx']['sponsorK'])
        assert st['fac']['stadium']['active'] == 'commerce'
        assert st['fx']['shopIncome'] == 520
        assert abs(st['fx']['sponsorK'] - 1.10) < 1e-9
        assert abs(st['fx']['fanGainK'] - 0.8) < 1e-9
        assert st['fac']['stadium']['upkeepSeason'] == 1200
        assert st['fac']['stadium']['upkeepRound'] == 32

        # 4) 유지비 차감 → 미납 정지 → 복구
        out = pg.evaluate("""() => {
          const S = DS.game.state(); const m0 = S.money;
          const s1 = DS.game.v235.settle(); const m1 = S.money;
          S.money = 0; const s2 = DS.game.v235.settle();
          const stopped = DS.game.v235.state();
          S.money = 5000; const s3 = DS.game.v235.settle();
          const resumed = DS.game.v235.state();
          return { m0, m1, s1, s2, s3, stopped: stopped.fac.stadium, resumed: resumed.fac.stadium,
                   stoppedFx: stopped.fx, resumedFx: resumed.fx };
        }""")
        print('upkeep', out['s1'], out['stopped'], out['resumed'])
        assert out['s1']['bill'] == 32 and out['m0'] - out['m1'] == 32
        assert out['stopped']['unpaid'] and out['stopped']['active'] is None
        assert out['stoppedFx']['shopIncome'] == 280
        assert out['s3']['paid'] == 32 and out['resumed']['active'] == 'commerce'
        assert out['resumedFx']['shopIncome'] == 520

        # 5) 개막 전 갈래 변경 → 팬 친화 (승리 팬 1.80 · 상한 14% · 부수입 140 · 홈 컷 재설정)
        out = pg.evaluate("""() => {
          const S = DS.game.state();
          const mid = DS.game.v235.build('stadium', 'fan');
          S.round = 0; S.season = 2; S.fans = 30000; S.money += 60000; DS.game.save();
          const pre = DS.game.v235.build('stadium', 'fan');
          const during = DS.game.v235.state();
          S.round = 3; DS.game.save();
          return { mid, pre, during, st: DS.game.v235.state() };
        }""")
        print('fan', out['mid'], out['pre'], out['st']['fx']['fanWinK'], out['st']['fx']['fanGateRate'])
        assert not out['mid']['ok']
        assert out['pre']['ok'] and out['pre']['cost'] == 5000
        assert out['during']['fac']['stadium']['homeCut'] == 3
        assert abs(out['st']['fx']['fanWinK'] - 1.80) < 1e-9
        assert abs(out['st']['fx']['fanGateCap'] - 0.14) < 1e-9
        assert abs(out['st']['fx']['fanGateRate'] - 0.14) < 1e-9  # 팬 30,000 → 상한까지
        assert out['st']['fx']['shopIncome'] == 140

        # 6) 개막 전 변경 → 지역 밀착 (스폰서 1.10 · 보드 1.10 · 매치데이 기본 0.95)
        out = pg.evaluate("""() => {
          const S = DS.game.state(); S.round = 0; S.season = 3; S.money += 60000; DS.game.save();
          const pre = DS.game.v235.build('stadium', 'local');
          S.round = 3; DS.game.save();
          return { pre, st: DS.game.v235.state() };
        }""")
        print('local', out['pre'], out['st']['fx']['sponsorK'], out['st']['fx']['boardK'], out['st']['fx']['mdayBaseK'])
        assert out['pre']['ok']
        assert abs(out['st']['fx']['sponsorK'] - 1.10) < 1e-9
        assert abs(out['st']['fx']['boardK'] - 1.10) < 1e-9
        assert abs(out['st']['fx']['mdayBaseK'] - 0.95) < 1e-9
        assert out['st']['fx']['shopIncome'] == 280

        # 7) UI — 갈래 시트 + 사무국 카드 스크린샷
        pg.evaluate("() => { DS.game.v235.open('stadium'); }")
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
        pg.screenshot(path=os.path.join(SHOTS, 'dot-soccer-v237-stadium-sheet.png'))
        pg.evaluate("() => { DS.game.closeModal(); DS.Hub.open('club', 'office'); }")
        pg.wait_for_timeout(600)
        card = pg.evaluate("""() => {
          const c = document.querySelector('[data-fac="stadium"]');
          if (c) { c.scrollIntoView(); }
          return c ? c.innerText.replace(/\\n/g, ' | ').slice(0, 220) : null;
        }""")
        print('stadium card', card)
        assert card and '경기장' in card
        pg.wait_for_timeout(300)
        pg.screenshot(path=os.path.join(SHOTS, 'dot-soccer-v237-stadium-card.png'))

        # 8) 옛 세이브 — fac2 삭제 후 재로드 tier 0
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
        print('old save', st['fac']['stadium'], st['fx']['shopIncome'])
        assert st['fac']['stadium']['tier'] == 0
        assert st['fx']['shopIncome'] == 280 and st['fx']['homeCut'] == 0

        print('pageerrors', len(errs), errs[:3])
        assert not errs
        br.close()
    print('v237_facility3_check PASS')


if __name__ == '__main__':
    main()
