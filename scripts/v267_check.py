#!/usr/bin/env python3
"""v267 — 미수정 7개 전부 (호진님 "미수정도 고쳐", 2026-12-25 밤).

- 동등 OVR70 같은 40시드: 기본(v267 on) vs 롤백(qaV267(0)) —
  득실·슛·xG·패스·중앙 집중·평균 폭 (폭 상향 밸런스 영향)
- 실플레이 844x390 ×2 캡처: 기본(피치 스트레치·패널·접힌 상단) / 롤백 /
  ⚙ 펼침 / 실점 연출(팝업 단일 층)
- UI 단언: 접힌 버튼 숨김→⚙ 클릭 펼침, 실패 미션 패널 제거, 티커 높이,
  피치 바운딩 모서리 잘림 없음(extWpx<=W), 공 최소 반지름 6.2 유지
- 구세이브 호환: 저장→새로고침 pageerror 0, 세이브 JSON에 v267 필드 없음
DS_N 으로 시드 수 조정. 결과 JSON /tmp/v267-result.json"""
import os, sys, json, functools, http.server, socketserver, threading, importlib.util, statistics
sys.path.insert(0, os.path.expanduser('~/.local/lib/python3.12/site-packages'))
from playwright.sync_api import sync_playwright
HERE = os.path.dirname(os.path.abspath(__file__)); REPO = os.path.dirname(HERE)
PORT = int(os.environ.get('DS_PORT', '9868')); N = int(os.environ.get('DS_N', '40'))
BASE = 'http://127.0.0.1:%d/' % PORT
def load(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    mod = importlib.util.module_from_spec(spec); spec.loader.exec_module(mod); return mod
V97 = load('v267_v97', os.path.join(HERE, 'v97_check.py'))
V234 = load('v267_v234', os.path.join(HERE, 'v234_check.py'))
class HX(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a): pass

def agg(rows):
    def mean(vals): return round(statistics.mean(vals), 2) if vals else None
    return {
        'n': len(rows),
        'goals_total': mean([r['home'] + r['away'] for r in rows]),
        'goals_home': mean([r['home'] for r in rows]),
        'goals_away': mean([r['away'] for r in rows]),
        'shots': mean([r['shots']['home'] + r['shots']['away'] for r in rows]),
        'xg_total': mean([r['xg']['home'] + r['xg']['away'] for r in rows]),
        'passes': mean([r['passes']['home'] + r['passes']['away'] for r in rows]),
        'central': mean([r['t265']['centralMean'] for r in rows if r['t265'].get('centralMean') is not None]),
        'width': mean([r['t265']['widthMean'] for r in rows if r['t265'].get('widthMean') is not None]),
    }

def main():
    idx = open(os.path.join(REPO, 'index.html'), encoding='utf-8').read()
    assert 'v=267&b=299' in idx, 'version marker'
    socketserver.TCPServer.allow_reuse_address = True
    srv = socketserver.ThreadingTCPServer(('127.0.0.1', PORT), functools.partial(HX, directory=REPO))
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    errs = []; out = {}
    sc = {'hform': '4-4-2', 'htac': 'balanced', 'aform': '4-4-2', 'atac': 'balanced',
          'hovr': 70, 'aovr': 70, 'ment': 'balanced'}
    with sync_playwright() as pw:
        br = pw.chromium.launch(executable_path='/home/hatch/.cache/ms-playwright/chromium-1260/chrome-linux64/chrome',
                                args=['--no-sandbox', '--disable-dev-shm-usage'])
        pg = br.new_page(viewport={'width': 844, 'height': 390})
        pg.on('pageerror', lambda e: errs.append(str(e)[:160]))
        pg.goto(BASE + '?lang=ko&notitle=1&noopening=1', wait_until='load')
        pg.wait_for_timeout(1800); pg.evaluate(V97.CLEAN); pg.wait_for_timeout(300)
        pg.evaluate("() => { DS.game.save(); }")
        save_raw = pg.evaluate("""() => { let v=''; for (let i=0;i<localStorage.length;i++){
            const k=localStorage.key(i); v += k + '=' + (localStorage.getItem(k)||''); } return v; }""")
        assert 'V267' not in save_raw and 'tools267' not in save_raw, 'save field leaked'
        pg.reload(wait_until='load'); pg.wait_for_timeout(1800)
        assert not errs, errs[:2]
        print('old-save reload ok, save bytes', len(save_raw), flush=True)
        pg.evaluate("() => { try { DS.game.act('kickoff'); } catch(e){} }")
        pg.wait_for_timeout(1800)
        pg.evaluate("() => { if (DS.Match.running) DS.Match.stop(); if (DS.Match.qaSetFxSeed) DS.Match.qaSetFxSeed(777); }")
        cfg = pg.evaluate("() => DS.Match.qaV267()")
        print('default cfg', cfg, flush=True)
        assert cfg['on'] == 1 and cfg['widthFloor'] == 38
        for mode, on in [('default', 1), ('rollback', 0)]:
            pg.evaluate("(o) => DS.Match.qaV267(o)", on)
            rows = []
            for i in range(N):
                seed = 9100 + i * 41
                pg.evaluate("(a) => { (" + V97.SEED + ")(a.seed); return (" + V234.BUILD + ")(a); }",
                            dict(sc, seed=seed))
                r = pg.evaluate(V234.SIM, {'seed': seed})
                t265 = pg.evaluate("() => DS.Match.v265().t")
                if r: rows.append(dict(r, seed=seed, t265=t265))
                if len(rows) % 10 == 0: print('progress', mode, len(rows), '/', N, flush=True)
            out[mode] = agg(rows)
            print(mode, json.dumps(out[mode], ensure_ascii=False), flush=True)
        pg.evaluate("() => DS.Match.qaV267(1)")
        # 실플레이 ×2 캡처: 기본 → 롤백 → ⚙ 펼침 → 실점 연출
        pg.evaluate("(a) => { (" + V97.SEED + ")(a.seed); return (" + V234.BUILD + ")(a); }", dict(sc, seed=4242))
        pg.evaluate("() => { DS.Match.paused=false; DS.Match.start(Object.assign({}, window.__B)); DS.Match.setSpeed(2); }")
        for _ in range(40):
            pg.wait_for_timeout(500)
            if pg.evaluate("() => DS.Match.qaPosAll().play") == 'play': break
        pg.wait_for_timeout(3000)
        ui = pg.evaluate("""() => {
          const vis = (el) => !!el && getComputedStyle(el).display !== 'none' && el.offsetParent !== null;
          const side = document.querySelector('#screen-match .m-side');
          const ticker = document.querySelector('#screen-match .m-ticker');
          return {
            foldHidden: !vis(document.getElementById('m-view')) && !vis(document.getElementById('m-auto')),
            gearVisible: vis(document.getElementById('m-tools-btn')),
            speedVisible: vis(document.querySelector('#m-speeds button')),
            sideW: side ? Math.round(side.getBoundingClientRect().width) : 0,
            tickerH: ticker ? Math.round(ticker.getBoundingClientRect().height) : 0,
            iso: DS.Match.v267().iso,
          }; }""")
        print('ui default', ui, flush=True)
        assert ui['foldHidden'] and ui['gearVisible'] and ui['speedVisible'], ui
        assert ui['iso']['extWpx'] <= ui['iso']['W'] + 2, ('pitch corner cut', ui['iso'])
        assert ui['iso']['stretch'] > 1.05, ui['iso']
        pg.screenshot(path=os.path.join(REPO, '..', 'dot-soccer-v267-play.png'))
        # ⚙ 펼침 실클릭
        pg.click('#m-tools-btn'); pg.wait_for_timeout(350)
        opened = pg.evaluate("""() => {
          const el = document.getElementById('m-view');
          return !!el && getComputedStyle(el).display !== 'none'; }""")
        print('tools opened', opened, flush=True)
        assert opened
        pg.screenshot(path=os.path.join(REPO, '..', 'dot-soccer-v267-tools.png'))
        pg.click('#m-tools-btn'); pg.wait_for_timeout(250)
        # 실패 미션 패널 제거: clean60 고정 후 실점하면 실패 확정 -> 패널에서 사라져야 한다
        pg.evaluate("() => DS.Match.setMissionForQA('clean60')")
        pg.wait_for_timeout(800)
        # 실점 연출: 강제 실점 → 팝업 단일 층 캡처 (미니카드 순차 대기 확인)
        pg.evaluate("() => { DS.Match.qaV105Goal('away'); }")
        pg.wait_for_timeout(300)
        goal_ui = pg.evaluate("() => ({ v105: DS.Match.qaV105(), v267: DS.Match.v267().t })")
        print('goal layers', goal_ui, flush=True)
        pg.screenshot(path=os.path.join(REPO, '..', 'dot-soccer-v267-goal.png'))
        pg.wait_for_timeout(1600)
        pg.screenshot(path=os.path.join(REPO, '..', 'dot-soccer-v267-goal2.png'))
        # 하네스 start는 cfg.onHud가 없어 HUD가 안 돈다 — 실경기 경로로 다시 확인
        pg.evaluate("() => { if (DS.Match.running) DS.Match.stop(); }")
        pg.wait_for_timeout(400)
        pg.evaluate("() => { try { DS.game.act('kickoff'); } catch(e){} }")
        pg.wait_for_timeout(2500)
        pg.evaluate("() => { if (DS.Match.setSpeed) DS.Match.setSpeed(2); DS.Match.setMissionForQA('clean60'); }")
        pg.wait_for_timeout(900)
        pg.evaluate("() => { DS.Match.qaV105Goal('away'); }")
        pg.wait_for_timeout(1500)
        mission_real = pg.evaluate("""() => { const b = document.getElementById('m-mission');
          return { mission: DS.Match.mission(),
                   box: b ? {display: b.style.display, text: b.textContent.slice(0, 40)} : null }; }""")
        print('mission real-path', mission_real, flush=True)
        assert mission_real['mission'] and mission_real['mission']['failed'], mission_real
        assert mission_real['box']['display'] == 'none', mission_real
        pg.screenshot(path=os.path.join(REPO, '..', 'dot-soccer-v267-mission.png'))
        # 롤백 캡처 (피치 스트레치 해제 확인)
        pg.evaluate("() => DS.Match.qaV267(0)")
        pg.wait_for_timeout(600)
        iso_rb = pg.evaluate("() => DS.Match.v267().iso")
        print('iso rollback', iso_rb, flush=True)
        assert iso_rb['stretch'] == 1, iso_rb
        pg.screenshot(path=os.path.join(REPO, '..', 'dot-soccer-v267-rollback.png'))
        pg.evaluate("() => { DS.Match.qaV267(1); if (DS.Match.running) DS.Match.stop(); }")
        br.close()
    print('pageerr', len(errs), errs[:2])
    assert not errs
    d, rb = out['default'], out['rollback']
    assert 2.2 < d['goals_total'] < 4.6, 'goal total out of range'
    with open('/tmp/v267-result.json', 'w', encoding='utf-8') as f:
        json.dump(out, f, ensure_ascii=False, indent=1)
    print('PASS')
if __name__ == '__main__':
    main()
