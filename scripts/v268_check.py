#!/usr/bin/env python3
"""v268 — 영상(v266 ×2) 후속 보이는 층 정리 2차 (2026-12-25 밤).

- 동등 OVR70 같은 40시드: 기본(v268 on) vs 롤백(qaV268(0)) —
  득실·슛·패스·중앙 집중·평균 폭 (뭉침/폭 밸런스 무변경 확인용 A/B 수치)
- 실플레이 844x390 ×2 캡처: 플레이 / 전술 카드 작은 카드 / 롤백 풀스크린 /
  실점 팝업 / 득점자 미니카드 / 반칙 링 / 말풍선 상한
- 연출 동시 표시 계측: 인페이지 16ms 샘플러 + 엔진 v268t.layerMax/overlapFrames,
  연속 골·종료(skipToEnd) 경로 포함해 동시 2층 이상 0 단언
- 구세이브 호환: 저장→새로고침 pageerror 0, 세이브 JSON에 v268 필드 없음
DS_N 으로 시드 수 조정. 결과 JSON /tmp/v268-result.json"""
import os, sys, json, functools, http.server, socketserver, threading, importlib.util, statistics
sys.path.insert(0, os.path.expanduser('~/.local/lib/python3.12/site-packages'))
from playwright.sync_api import sync_playwright
HERE = os.path.dirname(os.path.abspath(__file__)); REPO = os.path.dirname(HERE)
PORT = int(os.environ.get('DS_PORT', '9869')); N = int(os.environ.get('DS_N', '40'))
BASE = 'http://127.0.0.1:%d/' % PORT
def load(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    mod = importlib.util.module_from_spec(spec); spec.loader.exec_module(mod); return mod
V97 = load('v268_v97', os.path.join(HERE, 'v97_check.py'))
V234 = load('v268_v234', os.path.join(HERE, 'v234_check.py'))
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
        'bubble_shown': mean([r['t268']['bubbleShown'] for r in rows]),
        'bubble_suppressed': mean([r['t268']['bubbleSuppressed'] for r in rows]),
        'mini_card': mean([r['t268']['miniCard'] for r in rows]),
    }

def main():
    idx = open(os.path.join(REPO, 'index.html'), encoding='utf-8').read()
    assert 'v=268&b=300' in idx, 'version marker'
    sw = open(os.path.join(REPO, 'sw.js'), encoding='utf-8').read()
    mf = open(os.path.join(REPO, 'manifest.webmanifest'), encoding='utf-8').read()
    assert 'dot-soccer-v268-20261225-1' in sw and 'v=268&b=300' in mf, 'sw/manifest marker'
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
        assert 'V268' not in save_raw and 'mini268' not in save_raw, 'save field leaked'
        pg.reload(wait_until='load'); pg.wait_for_timeout(1800)
        assert not errs, errs[:2]
        print('old-save reload ok, save bytes', len(save_raw), flush=True)
        pg.evaluate("() => { try { DS.game.act('kickoff'); } catch(e){} }")
        pg.wait_for_timeout(1800)
        pg.evaluate("() => { if (DS.Match.running) DS.Match.stop(); if (DS.Match.qaSetFxSeed) DS.Match.qaSetFxSeed(777); }")
        cfg = pg.evaluate("() => DS.Match.qaV268()")
        print('default cfg', cfg, flush=True)
        assert cfg['on'] == 1 and cfg['bubbleMax'] == 2
        # 워밍업 1경기: 같은 페이지 재실행 시 하네스 상태 누수(v262 기록)로 첫 경기가 갈린다.
        # 워밍업 뒤에는 on/off 같은 시드가 동일하게 재현되는 것을 확인했다(표시 층 전용 변경).
        pg.evaluate("(a) => { (" + V97.SEED + ")(a.seed); return (" + V234.BUILD + ")(a); }",
                    dict(sc, seed=1234))
        pg.evaluate(V234.SIM, {'seed': 1234})
        for mode, on in [('default', 1), ('rollback', 0)]:
            pg.evaluate("(o) => DS.Match.qaV268(o)", on)
            rows = []
            for i in range(N):
                seed = 9100 + i * 41
                pg.evaluate("(a) => { (" + V97.SEED + ")(a.seed); return (" + V234.BUILD + ")(a); }",
                            dict(sc, seed=seed))
                r = pg.evaluate(V234.SIM, {'seed': seed})
                t265 = pg.evaluate("() => DS.Match.v265().t")
                t268 = pg.evaluate("() => DS.Match.v268().t")
                if r: rows.append(dict(r, seed=seed, t265=t265, t268=t268))
                if len(rows) % 10 == 0: print('progress', mode, len(rows), '/', N, flush=True)
            out[mode] = agg(rows)
            print(mode, json.dumps(out[mode], ensure_ascii=False), flush=True)
        pg.evaluate("() => DS.Match.qaV268(1)")

        def start_live(seed):
            pg.evaluate("(a) => { (" + V97.SEED + ")(a.seed); return (" + V234.BUILD + ")(a); }",
                        dict(sc, seed=seed))
            pg.evaluate("() => { if (DS.Match.running) DS.Match.stop(); DS.Match.paused=false;"
                        " DS.Match.start(Object.assign({}, window.__B)); DS.Match.setSpeed(2); }")
            for _ in range(40):
                pg.wait_for_timeout(500)
                if pg.evaluate("() => DS.Match.qaPosAll().play") == 'play': break

        # 실플레이 ×2 + 전술 카드 작은 카드 (보급형 수비)
        start_live(4242); pg.wait_for_timeout(3000)
        pg.screenshot(path=os.path.join(REPO, '..', 'dot-soccer-v268-play.png'))
        pg.evaluate("() => DS.Match.qaCard('bguard')")
        pg.wait_for_timeout(350)
        card = pg.evaluate("""() => { const h = document.getElementById('m-cutin');
          const el = h && h.querySelector('.cutin'); const r = el ? el.getBoundingClientRect() : null;
          return { on: !!(h && h.classList.contains('on')), mini: !!(el && el.classList.contains('mini268')),
                   w: r ? Math.round(r.width) : 0, h: r ? Math.round(r.height) : 0,
                   text: el ? el.textContent.slice(0, 60) : '', t: DS.Match.v268().t }; }""")
        print('tactic card', card, flush=True)
        assert card['on'] and card['mini'] and card['w'] < 844 * 0.6 and card['h'] < 390 * 0.35, card
        assert '보급형 수비' in card['text'], card
        pg.screenshot(path=os.path.join(REPO, '..', 'dot-soccer-v268-card.png'))
        pg.wait_for_timeout(1400)
        # 롤백: 풀스크린 컷인 복원 확인
        pg.evaluate("() => { DS.Match.qaV268(0); DS.Match.qaCard('bguard'); }")
        pg.wait_for_timeout(150)  # 롤백 컷인은 cutinHold 만료(×2 약 0.35초)와 함께 걷힌다
        rb = pg.evaluate("""() => { const h = document.getElementById('m-cutin');
          const el = h && h.querySelector('.cutin'); const r = el ? el.getBoundingClientRect() : null;
          return { mini: !!(el && el.classList.contains('mini268')),
                   w: r ? Math.round(r.width) : 0, h: r ? Math.round(r.height) : 0 }; }""")
        print('rollback card', rb, flush=True)
        assert not rb['mini'] and rb['w'] > 844 * 0.8 and rb['h'] > 390 * 0.8, rb
        pg.screenshot(path=os.path.join(REPO, '..', 'dot-soccer-v268-rollback.png'))
        pg.evaluate("() => DS.Match.qaV268(1)")
        pg.wait_for_timeout(1200)

        # 반칙 접촉 링: ×2에서도 실시간 0.62초 보장 계측 + 캡처
        start_live(5151); pg.wait_for_timeout(1500)
        foul = pg.evaluate("() => DS.Match.qaFoulAt('home', 50, 60)")
        pg.wait_for_timeout(350)
        ft = pg.evaluate("() => DS.Match.v268().t")
        print('foul', foul, 't', {k: ft[k] for k in ('foulFxN', 'foulFxRealMin')}, flush=True)
        assert ft['foulFxN'] >= 1 and ft['foulFxRealMin'] >= 0.6, ft
        pg.screenshot(path=os.path.join(REPO, '..', 'dot-soccer-v268-foul.png'))

        # 말풍선 상한: 직접 대입 3개(debugBubble)여도 그리기 상한 2
        start_live(6161); pg.wait_for_timeout(1500)
        pg.evaluate("() => DS.Match.debugBubble()")
        pg.wait_for_timeout(400)
        bt = pg.evaluate("() => DS.Match.v268()")
        print('bubbles', bt['bubbles'], 'drawnMax', bt['t']['bubbleDrawnMax'], flush=True)
        assert bt['t']['bubbleDrawnMax'] <= 2, bt
        pg.screenshot(path=os.path.join(REPO, '..', 'dot-soccer-v268-bubble.png'))

        # 실점 연출 한 층: 팝업 → 미니카드 순차, 연속 골, 종료 직전(skipToEnd)
        start_live(7171); pg.wait_for_timeout(2000)
        pg.evaluate("""() => { window.__L = { max: 0, over: 0, n: 0, seen: {} };
          window.__Li = setInterval(() => { const L = DS.Match.v268().layers;
            window.__L.n++; window.__L.max = Math.max(window.__L.max, L.length);
            if (L.length > 1) window.__L.over++;
            L.forEach(x => { window.__L.seen[x] = 1; }); }, 16); }""")
        pg.evaluate("() => DS.Match.qaV105Goal('away')")
        pg.wait_for_timeout(300)
        g1 = pg.evaluate("() => DS.Match.v268()")
        print('goal pop layers', g1['layers'], flush=True)
        assert g1['layers'] == ['pop'], g1
        pg.screenshot(path=os.path.join(REPO, '..', 'dot-soccer-v268-goal.png'))
        pg.wait_for_timeout(700)
        g2 = pg.evaluate("() => DS.Match.v268()")
        print('goal mini layers', g2['layers'], flush=True)
        assert g2['layers'] == ['mini'], g2
        pg.screenshot(path=os.path.join(REPO, '..', 'dot-soccer-v268-goal2.png'))
        # 연속 골: 미니카드 표시 중 다시 실점
        pg.evaluate("() => DS.Match.qaV105Goal('away')")
        pg.wait_for_timeout(300)
        g3 = pg.evaluate("() => DS.Match.v268()")
        print('consecutive goal layers', g3['layers'], flush=True)
        assert len(g3['layers']) <= 1, g3
        pg.wait_for_timeout(1800)
        # 종료 직전 골 → 빠른 진행으로 종료: 잔재 층 0
        pg.evaluate("() => DS.Match.qaV105Goal('home')")
        pg.wait_for_timeout(250)
        pg.evaluate("() => DS.Match.skipToEnd()")
        pg.wait_for_timeout(400)
        samp = pg.evaluate("() => { clearInterval(window.__Li); return window.__L; }")
        gt = pg.evaluate("() => DS.Match.v268()")
        print('layer sampler', samp, 'engine t', {k: gt['t'][k] for k in
              ('layerSamples', 'layerMax', 'overlapFrames', 'goalSuppressed')}, 'layers now', gt['layers'], flush=True)
        assert samp['over'] == 0 and samp['max'] <= 1, samp
        assert gt['t']['overlapFrames'] == 0 and gt['t']['layerMax'] <= 1, gt['t']
        assert gt['layers'] == [], gt
        pg.evaluate("() => { if (DS.Match.running) DS.Match.stop(); }")
        br.close()
    print('pageerr', len(errs), errs[:2])
    assert not errs
    d = out['default']
    if N >= 20:
        assert 2.2 < d['goals_total'] < 4.6, 'goal total out of range'
    with open('/tmp/v268-result.json', 'w', encoding='utf-8') as f:
        json.dump(out, f, ensure_ascii=False, indent=1)
    print('PASS')
if __name__ == '__main__':
    main()
