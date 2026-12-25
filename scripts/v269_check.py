#!/usr/bin/env python3
"""v269 — 영상(v268 ×2 60초) 후속 보이는 층 정리 3차 (2026-12-26 새벽).

- 동등 OVR70 같은 40시드 ×3모드: 기본(v269 on) vs 롤백(qaV269(0)) vs
  폭 강화 실험(widthExp=1, 기본 꺼짐 — 밸런스 결정용 수치만)
  득실·슛·패스·중앙 집중·평균 폭·오프사이드·라인 콜아웃·말풍선 억제
- 실플레이 844x390 ×2 캡처: 플레이(공 후광) / 도구모음 펼침+자동 접힘 /
  전술 패널 일시정지 / 해설 기록 일시정지 / 골 미니카드
- 모멘텀 표시 슬루: 골 직후 표시값 상승 속도 상한 실측
- 구세이브 호환: 저장→새로고침 pageerror 0, 세이브 JSON에 v269 필드 없음
DS_N 으로 시드 수 조정. 결과 JSON /tmp/v269-result.json"""
import os, sys, json, functools, http.server, socketserver, threading, importlib.util, statistics
sys.path.insert(0, os.path.expanduser('~/.local/lib/python3.12/site-packages'))
from playwright.sync_api import sync_playwright
HERE = os.path.dirname(os.path.abspath(__file__)); REPO = os.path.dirname(HERE)
PORT = int(os.environ.get('DS_PORT', '9871')); N = int(os.environ.get('DS_N', '40'))
BASE = 'http://127.0.0.1:%d/' % PORT
def load(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    mod = importlib.util.module_from_spec(spec); spec.loader.exec_module(mod); return mod
V97 = load('v269_v97', os.path.join(HERE, 'v97_check.py'))
V234 = load('v269_v234', os.path.join(HERE, 'v234_check.py'))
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
        'passes': mean([r['passes']['home'] + r['passes']['away'] for r in rows]),
        'central': mean([r['t265']['centralMean'] for r in rows if r['t265'].get('centralMean') is not None]),
        'width': mean([r['t265']['widthMean'] for r in rows if r['t265'].get('widthMean') is not None]),
        'offside': mean([r['offside'] for r in rows]),
        'line_call': mean([r['lineCall'] for r in rows]),
        'bubble_crowd_skip': mean([r['t269']['bubbleCrowdSkip'] for r in rows]),
        'kick_stagger': mean([r['t269']['kickStaggerN'] for r in rows]),
        'bubble_shown': mean([r['t268']['bubbleShown'] for r in rows]),
        'bubble_suppressed': mean([r['t268']['bubbleSuppressed'] for r in rows]),
    }

def main():
    idx = open(os.path.join(REPO, 'index.html'), encoding='utf-8').read()
    assert 'v=269&b=301' in idx, 'version marker'
    sw = open(os.path.join(REPO, 'sw.js'), encoding='utf-8').read()
    mf = open(os.path.join(REPO, 'manifest.webmanifest'), encoding='utf-8').read()
    assert 'dot-soccer-v269-20261226-1' in sw and 'v=269&b=301' in mf, 'sw/manifest marker'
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
        assert 'V269' not in save_raw and 'kickStagger269' not in save_raw and 'drawerPause269' not in save_raw, 'save field leaked'
        pg.reload(wait_until='load'); pg.wait_for_timeout(1800)
        assert not errs, errs[:2]
        print('old-save reload ok, save bytes', len(save_raw), flush=True)
        pg.evaluate("() => { try { DS.game.act('kickoff'); } catch(e){} }")
        pg.wait_for_timeout(1800)
        pg.evaluate("() => { if (DS.Match.running) DS.Match.stop(); if (DS.Match.qaSetFxSeed) DS.Match.qaSetFxSeed(777); }")
        cfg = pg.evaluate("() => DS.Match.qaV269()")
        print('default cfg', cfg, flush=True)
        assert cfg['on'] == 1 and cfg['widthExp'] == 0 and cfg['momSlew'] == 6
        # 워밍업 1경기 (하네스 상태 누수 분리, v268과 동일)
        pg.evaluate("(a) => { (" + V97.SEED + ")(a.seed); return (" + V234.BUILD + ")(a); }",
                    dict(sc, seed=1234))
        pg.evaluate(V234.SIM, {'seed': 1234})
        modes = [('default', "() => { DS.Match.qaV269(1); DS.Match.qaV269(null,{widthExp:0}); }"),
                 ('rollback', "() => { DS.Match.qaV269(0); }"),
                 ('widthExp', "() => { DS.Match.qaV269(1); DS.Match.qaV269(null,{widthExp:1}); }")]
        for mode, setup in modes:
            pg.evaluate(setup)
            rows = []
            for i in range(N):
                seed = 9100 + i * 41
                pg.evaluate("(a) => { (" + V97.SEED + ")(a.seed); return (" + V234.BUILD + ")(a); }",
                            dict(sc, seed=seed))
                r = pg.evaluate(V234.SIM, {'seed': seed})
                t265 = pg.evaluate("() => DS.Match.v265().t")
                t269 = pg.evaluate("() => DS.Match.v269().t")
                t268 = pg.evaluate("() => DS.Match.v268().t")
                off = pg.evaluate("() => { const v = DS.Match.v15(); return v && v.offside ? v.offside.home + v.offside.away : 0; }")
                lc = pg.evaluate("() => DS.Match.v180().lineCall")
                if r: rows.append(dict(r, seed=seed, t265=t265, t269=t269, t268=t268, offside=off, lineCall=lc))
                if len(rows) % 10 == 0: print('progress', mode, len(rows), '/', N, flush=True)
            out[mode] = agg(rows)
            print(mode, json.dumps(out[mode], ensure_ascii=False), flush=True)
        pg.evaluate("() => { DS.Match.qaV269(1); DS.Match.qaV269(null,{widthExp:0}); }")

        def start_live(seed):
            pg.evaluate("(a) => { (" + V97.SEED + ")(a.seed); return (" + V234.BUILD + ")(a); }",
                        dict(sc, seed=seed))
            pg.evaluate("() => { if (DS.Match.running) DS.Match.stop(); DS.Match.paused=false;"
                        " DS.Match.start(Object.assign({}, window.__B)); DS.Match.setSpeed(2); }")
            for _ in range(40):
                pg.wait_for_timeout(500)
                if pg.evaluate("() => DS.Match.qaPosAll().play") == 'play': break

        # 실플레이 ×2 캡처 (공 후광·손패 압축)
        start_live(4242); pg.wait_for_timeout(3000)
        pg.screenshot(path=os.path.join(REPO, '..', 'dot-soccer-v269-play.png'))
        halo = pg.evaluate("() => DS.Match.v269()")
        print('halo frames', halo['t']['ballHaloFrames'], 'ballR', halo['ballR'], flush=True)
        assert halo['t']['ballHaloFrames'] > 30, halo
        # 공 최소 반지름 6.2px(uiK 스케일 전 기준값) 유지: 롤백과 같은 순간 반지름 동일
        rb_r = pg.evaluate("() => { DS.Match.qaV269(0); const r = DS.Match.v269().ballR; DS.Match.qaV269(1); return r; }")
        print('ballR on/off', halo['ballR'], rb_r, flush=True)
        assert abs(halo['ballR'] - rb_r) < 0.6, (halo['ballR'], rb_r)

        # ① 도구모음: 펼침 → 3.5초 자동 접힘
        pg.evaluate("() => document.getElementById('m-tools-btn').click()")
        pg.wait_for_timeout(300)
        tools = pg.evaluate("""() => { const el = document.getElementById('m-tools');
          const r = el.getBoundingClientRect();
          return { open: el.classList.contains('open267'), w: Math.round(r.width), x: Math.round(r.x) }; }""")
        print('tools open', tools, flush=True)
        assert tools['open'] and tools['w'] <= 844 * 0.5, tools
        pg.screenshot(path=os.path.join(REPO, '..', 'dot-soccer-v269-tools.png'))
        pg.wait_for_timeout(3800)
        tools2 = pg.evaluate("() => document.getElementById('m-tools').classList.contains('open267')")
        print('tools auto-collapsed', not tools2, flush=True)
        assert not tools2

        # ④ 전술 패널: 열면 일시정지, 닫으면 재개
        pg.evaluate("() => document.getElementById('m-tl-strip').click()")
        pg.wait_for_timeout(400)
        dr = pg.evaluate("""() => ({ paused: DS.Match.paused, drawer: DS.Match.v269().drawerPause,
          open: document.getElementById('m-touch').classList.contains('on') })""")
        print('drawer open', dr, flush=True)
        assert dr['open'] and dr['paused'] and dr['drawer'], dr
        pg.screenshot(path=os.path.join(REPO, '..', 'dot-soccer-v269-drawer.png'))
        pg.evaluate("() => document.getElementById('m-tl-strip').click()")
        pg.wait_for_timeout(400)
        dr2 = pg.evaluate("() => ({ paused: DS.Match.paused, drawer: DS.Match.v269().drawerPause })")
        print('drawer closed', dr2, flush=True)
        assert not dr2['paused'] and not dr2['drawer'], dr2

        # ⑥ 해설 기록: 사용자 탭으로 열면 일시정지, 닫으면 재개
        pg.evaluate("() => document.querySelector('.tk-more').click()")
        pg.wait_for_timeout(400)
        cl = pg.evaluate("""() => ({ paused: DS.Match.paused,
          modal: document.getElementById('modal').classList.contains('on') })""")
        print('commlog open', cl, flush=True)
        assert cl['modal'] and cl['paused'], cl
        pg.screenshot(path=os.path.join(REPO, '..', 'dot-soccer-v269-commlog.png'))
        pg.evaluate("() => document.querySelector('#modal .x').click()")
        pg.wait_for_timeout(400)
        cl2 = pg.evaluate("() => DS.Match.paused")
        print('commlog closed paused', cl2, flush=True)
        assert not cl2

        # ② 모멘텀 표시 슬루 + ⑤ 골 미니카드 위치
        start_live(7171); pg.wait_for_timeout(2000)
        pg.evaluate("""() => { window.__mom = [];
          window.__momi = setInterval(() => { window.__mom.push(DS.Match.handState().momentum); }, 200); }""")
        pg.evaluate("() => DS.Match.qaV105Goal('home')")
        pg.wait_for_timeout(900)
        g = pg.evaluate("() => DS.Match.v269()")
        print('goal miniY', g['miniY'], 'mom', g['momentum'], 'disp', g['momDisp'], flush=True)
        pg.screenshot(path=os.path.join(REPO, '..', 'dot-soccer-v269-goal.png'))
        pg.wait_for_timeout(1600)
        mom = pg.evaluate("() => { clearInterval(window.__momi); return window.__mom; }")
        deltas = [mom[i+1] - mom[i] for i in range(len(mom)-1)]
        print('mom samples', mom, 'maxDelta/0.2s', max(deltas) if deltas else None, flush=True)
        # 슬루 6/시뮬초 × ×2 = 12/실시간초 → 0.2초당 최대 2.4 (+반올림 1)
        assert (max(deltas) if deltas else 0) <= 4, mom

        # 롤백: 전술 패널 열어도 일시정지 없음
        pg.evaluate("() => DS.Match.qaV269(0)")
        start_live(8181); pg.wait_for_timeout(1500)
        pg.evaluate("() => document.getElementById('m-tl-strip').click()")
        pg.wait_for_timeout(400)
        rb = pg.evaluate("() => DS.Match.paused")
        print('rollback drawer paused (expect False)', rb, flush=True)
        assert not rb
        pg.evaluate("() => { document.getElementById('m-tl-strip').click(); DS.Match.qaV269(1);"
                    " if (DS.Match.running) DS.Match.stop(); }")
        br.close()
    print('pageerr', len(errs), errs[:2])
    assert not errs
    d = out['default']
    if N >= 20:
        assert 2.2 < d['goals_total'] < 4.6, 'goal total out of range'
    with open('/tmp/v269-result.json', 'w', encoding='utf-8') as f:
        json.dump(out, f, ensure_ascii=False, indent=1)
    print('PASS')
if __name__ == '__main__':
    main()
