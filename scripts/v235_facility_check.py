#!/usr/bin/env python3
"""v235 — 시설 갈래 선택형 MVP(훈련장·스카우트실) 검증.

  python3 scripts/v235_facility_check.py

확인: 옛 세이브(fac2 없음) tier 0 초기화 · 확장 공사/동시 공사 제한 · 공사 후 효과 적용
· 유지비 차감/미납 정지/복구 · 시즌 중 갈래 변경 차단과 개막 전 변경 · 특화 명성 게이트
· 스카우트 매물 수/갱신 비용 · 성장 분배 bias · UI 카드/갈래 시트 스크린샷 · pageerror 0
"""
import os, functools, http.server, socketserver, threading, importlib.util
from playwright.sync_api import sync_playwright

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(HERE)
PORT = int(os.environ.get('DS_PORT', '9795'))
BASE = 'http://127.0.0.1:%d/' % PORT
BOOT = 'index.html?lang=ko&notitle=1&noopening=1'
SHOTS = os.path.expanduser('~/workspace/projects')


def _load(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


V97 = _load('v235_v97', os.path.join(HERE, 'v97_check.py'))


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
        print('init', st['fac'], st['fx'])
        assert st['fac']['training']['tier'] == 0 and st['fac']['scout']['tier'] == 0
        assert st['fx']['condDelta'] == 0 and st['fx']['mktSize'] == 8 and st['fx']['bias'] is None

        # 2) 훈련장 확장(피지컬) — 공사 중 효과 정지 + 동시 공사 제한
        out = pg.evaluate("""() => {
          const S = DS.game.state(); S.money += 80000; DS.game.save();
          const r1 = DS.game.v235.build('training', 'physical');
          const r2 = DS.game.v235.build('scout', 'domestic');
          return { r1, r2, st: DS.game.v235.state() };
        }""")
        print('expand', out['r1'], out['r2'])
        assert out['r1']['ok'] and out['r1']['cost'] == 8000 and out['r1']['rounds'] == 2
        assert not out['r2']['ok']  # 동시 공사 제한
        assert out['st']['fac']['training']['building'] and out['st']['fac']['training']['active'] is None

        # 3) 공사 완료(2라운드 경과) — 효과 적용
        st = pg.evaluate("""() => { const S = DS.game.state(); S.round = 2; DS.game.save();
          return DS.game.v235.state(); }""")
        print('active', st['fac']['training'], st['fx'])
        assert st['fac']['training']['active'] == 'physical'
        assert st['fx']['condDelta'] == -1 and abs(st['fx']['bias']['s'] - 1.35) < 1e-9

        # 4) 유지비 차감 → 미납 정지 → 복구
        out = pg.evaluate("""() => {
          const S = DS.game.state(); const m0 = S.money;
          const s1 = DS.game.v235.settle(); const m1 = S.money;
          S.money = 0; const s2 = DS.game.v235.settle();
          const stopped = DS.game.v235.state();
          S.money = 5000; const s3 = DS.game.v235.settle();
          const resumed = DS.game.v235.state();
          return { m0, m1, s1, s2, s3, stopped: stopped.fac.training, resumed: resumed.fac.training };
        }""")
        print('upkeep', out)
        assert out['s1']['bill'] == 32 and out['m0'] - out['m1'] == 32  # 1200/38 반올림
        assert out['s2']['short'] == 32 and out['stopped']['unpaid'] and out['stopped']['active'] is None
        assert out['s3']['paid'] == 32 and not out['resumed']['unpaid'] and out['resumed']['active'] == 'physical'

        # 5) 시즌 중 갈래 변경 차단 → 개막 전(0R) 변경 허용
        out = pg.evaluate("""() => {
          const S = DS.game.state();
          const mid = DS.game.v235.build('training', 'tech');
          S.round = 0; S.season = 2; DS.game.save();
          const pre = DS.game.v235.build('training', 'tech');
          S.round = 3; DS.game.save();
          return { mid, pre, st: DS.game.v235.state() };
        }""")
        print('change', out['mid'], out['pre'], out['st']['fx'])
        assert not out['mid']['ok']
        assert out['pre']['ok'] and out['pre']['cost'] == 4000 and out['pre']['rounds'] == 3
        assert out['st']['fac']['training']['active'] == 'tech'
        assert out['st']['fx']['condDelta'] == 1 and abs(out['st']['fx']['trainExpK'] - 1.10) < 1e-9

        # 6) 특화 명성 게이트 → 명성 충족 후 특화
        out = pg.evaluate("""() => {
          const S = DS.game.state();
          const gate = DS.game.v235.build('training', 'tech');
          S.v42.rep = 500; S.money += 80000; DS.game.save();
          const spec = DS.game.v235.build('training', 'tech');
          S.round = 7; DS.game.save();
          return { gate, spec, st: DS.game.v235.state() };
        }""")
        print('spec', out['gate'], out['spec'], out['st']['fac']['training'], out['st']['fx'])
        assert not out['gate']['ok']  # 명성 티어 2 미만
        assert out['spec']['ok'] and out['spec']['cost'] == 18000 and out['spec']['rounds'] == 4
        assert out['st']['fac']['training']['tier'] == 2
        assert abs(out['st']['fx']['trainExpK'] - 1.15) < 1e-9
        assert out['st']['fac']['training']['upkeepSeason'] == 2400

        # 7) 스카우트실 국내망 — 매물 10명 · 갱신 비용 -30%
        out = pg.evaluate("""() => {
          const S = DS.game.state();
          const r = DS.game.v235.build('scout', 'domestic');
          S.round = 9; DS.game.save();
          return { r, st: DS.game.v235.state() };
        }""")
        print('scout', out['r'], out['st']['fx'])
        assert out['r']['ok'] and out['r']['cost'] == 7000
        assert out['st']['fx']['mktSize'] == 10 and out['st']['fx']['rerollCost'] == 280

        # 8) 성장 분배 bias — devTick 칸 선택 분포 전후 비교
        dist = pg.evaluate("""() => {
          function trial(bias) {
            const cnt = { s: 0, t: 0, p: 0 };
            for (let i = 0; i < 240; i++) {
              const p = DS.makePlayer({ pos: 'CM', s: 4 + (i % 5), t: 4 + ((i * 7) % 5), p: 4 + ((i * 13) % 5),
                pot: 95, rarity: 'geum', age: 20 });
              p.devPlan = { ovr0: DS.ratingOf(p) - 10, pot: 95, rounds: 38, left: 20 };
              const before = { s: (p.fs || 0), t: (p.ft || 0), p: (p.fp || 0) };
              DS.devTick(p, { play: 1, bias: bias });
              ['s', 't', 'p'].forEach(k => { if ((p['f' + k] || 0) > before[k]) cnt[k]++; });
            }
            return cnt;
          }
          return { none: trial(null), physical: trial({ s: 1.35, p: 1.35, t: 0.7 }),
                   tech: trial({ t: 1.4, cap: 0.15 }) };
        }""")
        print('growth dist', dist)
        assert dist['physical']['t'] < dist['none']['t']
        assert dist['tech']['t'] > dist['none']['t']

        # 9) UI — 갈래 비교 시트 + 건물 카드 스크린샷 (844x390)
        pg.evaluate("() => { DS.game.v235.open('training'); }")
        pg.wait_for_timeout(400)
        sheet = pg.evaluate("""() => {
          const m = document.getElementById('modal');
          const cards = m.querySelectorAll('.fac-branch').length;
          const foot = m.querySelector('.sheet-foot .btn');
          return { cards, foot: foot ? foot.innerText.trim() : null,
                   footVisible: foot ? foot.getBoundingClientRect().bottom <= 390 : false };
        }""")
        print('sheet', sheet)
        assert sheet['cards'] == 3 and sheet['foot'] and sheet['footVisible']
        pg.screenshot(path=os.path.join(SHOTS, 'dot-soccer-v235-facility-sheet.png'))
        pg.evaluate("() => { DS.game.closeModal(); DS.Hub.open('club', 'training'); }")
        pg.wait_for_timeout(500)
        card = pg.evaluate("""() => {
          const c = document.querySelector('[data-fac="training"]');
          return c ? c.innerText.replace(/\\n/g, ' | ').slice(0, 220) : null;
        }""")
        print('card', card)
        assert card and '훈련장' in card
        pg.screenshot(path=os.path.join(SHOTS, 'dot-soccer-v235-facility-card.png'))
        pg.evaluate("() => { DS.game.closeModal(); DS.Hub.open('shop', 'nego'); }")
        pg.wait_for_timeout(500)
        scard = pg.evaluate("""() => {
          const c = document.querySelector('[data-fac="scout"]');
          return c ? c.innerText.replace(/\\n/g, ' | ').slice(0, 220) : null;
        }""")
        print('scout card', scard)
        assert scard and '스카우트실' in scard
        pg.screenshot(path=os.path.join(SHOTS, 'dot-soccer-v235-scout-card.png'))

        # 10) 옛 세이브 — fac2 삭제 후 재로드하면 tier 0 초기화
        # (beforeunload 자동 저장이 덮어쓰지 않게 새 페이지 init script로 심는다)
        old_raw = pg.evaluate("""() => {
          const raw = JSON.parse(localStorage.getItem(DS.game.saveKey));
          delete raw.fac2;
          return JSON.stringify(raw);
        }""")
        pg2 = br.new_page(viewport={'width': 844, 'height': 390})
        pg2.on('pageerror', lambda e: errs.append(str(e)[:160]))
        pg2.add_init_script(
            "localStorage.setItem('dot-soccer-v3-save', %s);" % __import__('json').dumps(old_raw))
        pg2.goto(BASE + BOOT, wait_until='load')
        pg2.wait_for_timeout(2000)
        pg = pg2
        st = pg.evaluate("() => DS.game.v235.state()")
        print('old save', st['fac'], st['fx'])
        assert st['fac']['training']['tier'] == 0 and st['fac']['scout']['tier'] == 0
        assert st['fx']['condDelta'] == 0 and st['fx']['mktSize'] == 8

        print('pageerrors', len(errs), errs[:3])
        assert not errs
        br.close()
    print('v235_facility_check PASS')


if __name__ == '__main__':
    main()
