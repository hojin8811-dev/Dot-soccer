#!/usr/bin/env python3
"""v277 — 영상(v276 x2 0-2 62초) 후속 보이는 층 정리 검증 (로컬만, 푸시 금지).
- sim: 동등 OVR70 같은 40시드 기본 vs qaV277(0) — 표시층만이라 시드별
  득실/슛/xG/패스 완전 일치 단언 + 반칙/오프사이드/중앙 집중 실측
- live 844x390 x2: 터치라인 드로어 라벨 잘림 0·설명줄 겹침 0, 잠긴 카드 겹침,
  달성 미션 한 줄, 전술 캡 숨김, 코너 캡처, 구세이브, pageerror 0, ballR
결과 /tmp/v277-result.json"""
import os, sys, json, functools, http.server, socketserver, threading, importlib.util, statistics, subprocess, tempfile
sys.path.insert(0, os.path.expanduser('~/.local/lib/python3.12/site-packages'))
from playwright.sync_api import sync_playwright
HERE = os.path.dirname(os.path.abspath(__file__)); REPO = os.path.dirname(HERE)
PORT = int(os.environ.get('DS_PORT', '9895'))
BASE = 'http://127.0.0.1:%d/' % PORT
def load(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    mod = importlib.util.module_from_spec(spec); spec.loader.exec_module(mod); return mod
V97 = load('v277_v97', os.path.join(HERE, 'v97_check.py'))
V234 = load('v277_v234', os.path.join(HERE, 'v234_check.py'))
class HX(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a): pass
SC = {'hform': '4-4-2', 'htac': 'balanced', 'aform': '4-4-2', 'atac': 'balanced',
      'hovr': 70, 'aovr': 70, 'ment': 'balanced'}

def boot(pg, errs):
    pg.on('pageerror', lambda e: errs.append(str(e)[:160]))
    pg.goto(BASE + '?lang=ko&notitle=1&noopening=1', wait_until='load')
    pg.wait_for_timeout(1800); pg.evaluate(V97.CLEAN); pg.wait_for_timeout(300)
    pg.evaluate("() => { try { DS.game.act('kickoff'); } catch(e){} }")
    pg.wait_for_timeout(1800)
    pg.evaluate("() => { if (DS.Match.running) DS.Match.stop(); if (DS.Match.qaSetFxSeed) DS.Match.qaSetFxSeed(777); }")

def run_rows(pg, seeds):
    rows = []
    for seed in seeds:
        pg.evaluate("(a) => { (" + V97.SEED + ")(a.seed); return (" + V234.BUILD + ")(a); }",
                    dict(SC, seed=seed))
        r = pg.evaluate(V234.SIM, {'seed': seed})
        t = pg.evaluate("() => DS.Match.v270().t")
        fouls = pg.evaluate("() => { const v = DS.Match.v98().t; return (v.fouls.home||0)+(v.fouls.away||0); }")
        off = pg.evaluate("() => { const v = DS.Match.v15(); return v && v.offside ? v.offside.home + v.offside.away : 0; }")
        if r: rows.append(dict(r, seed=seed, central=t.get('centralMean'),
                               width=t.get('widthMean'), crowd=t.get('ballCrowdMean'),
                               fouls=fouls, off=off))
    return rows

def agg(rows):
    m = lambda f: round(statistics.mean([f(r) for r in rows]), 2)
    return {'n': len(rows), 'goals': m(lambda r: r['home']+r['away']),
            'shots': m(lambda r: r['shots']['home']+r['shots']['away']),
            'xg': m(lambda r: r['xg']['home']+r['xg']['away']),
            'passes': m(lambda r: r['passes']['home']+r['passes']['away']),
            'central': m(lambda r: r['central']), 'width': m(lambda r: r['width']),
            'crowd': m(lambda r: r['crowd']), 'fouls': m(lambda r: r['fouls']),
            'offside': m(lambda r: r['off'])}


def worker():
    job = json.load(open(os.environ['DS277_JOB'], encoding='utf-8'))
    errs = []; out = {}
    socketserver.TCPServer.allow_reuse_address = True
    srv = socketserver.ThreadingTCPServer(('127.0.0.1', PORT), functools.partial(HX, directory=REPO))
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    with sync_playwright() as pw:
        br = pw.chromium.launch(executable_path='/home/hatch/.cache/ms-playwright/chromium-1260/chrome-linux64/chrome',
                                args=['--no-sandbox', '--disable-dev-shm-usage'])
        pg = br.new_page(viewport={'width': 844, 'height': 390})
        boot(pg, errs)
        pg.evaluate("() => DS.Match.qaV277(%d)" % job['on'])
        out['rows'] = run_rows(pg, job['seeds'])
        br.close()
    json.dump({'rows': out['rows'], 'errs': errs}, open(os.environ['DS277_OUT'], 'w', encoding='utf-8'),
              ensure_ascii=False)
    print('worker done', job['on'], len(out['rows']), 'errs', len(errs), flush=True)

def run_parallel(seeds, on):
    chunks = [seeds[i::3] for i in range(3)]
    tmp = tempfile.mkdtemp(prefix='v277-'); procs = []
    for wi, ch in enumerate(chunks):
        jf = os.path.join(tmp, 'job%d.json' % wi); of = os.path.join(tmp, 'out%d.json' % wi)
        json.dump({'seeds': ch, 'on': on}, open(jf, 'w'))
        env = dict(os.environ, DS277_JOB=jf, DS277_OUT=of, DS_PORT=str(PORT + 10 + wi + (0 if on else 5)))
        procs.append((subprocess.Popen([sys.executable, '-u', os.path.abspath(__file__)], env=env,
                                       stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True), of))
    rows = []
    for pr, of in procs:
        log, _ = pr.communicate(); print(log[-500:], flush=True)
        assert pr.returncode == 0
        res = json.load(open(of, encoding='utf-8')); assert not res['errs'], res['errs'][:2]
        rows += res['rows']
    rows.sort(key=lambda r: r['seed'])
    return rows

def main():
    idx = open(os.path.join(REPO, 'index.html'), encoding='utf-8').read()
    assert 'v=277&b=309' in idx, 'version marker'
    sw = open(os.path.join(REPO, 'sw.js'), encoding='utf-8').read()
    mf = open(os.path.join(REPO, 'manifest.webmanifest'), encoding='utf-8').read()
    assert 'dot-soccer-v277-20261226-1' in sw and 'v=277&b=309' in mf
    bundle = open(os.path.join(REPO, 'css/bundle.css'), encoding='utf-8').read()
    assert 'v277 — 영상' in bundle, 'bundle stale'
    errs = []; out = {}
    socketserver.TCPServer.allow_reuse_address = True
    srv = socketserver.ThreadingTCPServer(('127.0.0.1', PORT), functools.partial(HX, directory=REPO))
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    seeds = [15660 + i * 41 for i in range(40)]  # v276(12380+41i<80) 다음 구간
    with sync_playwright() as pw:
        br = pw.chromium.launch(executable_path='/home/hatch/.cache/ms-playwright/chromium-1260/chrome-linux64/chrome',
                                args=['--no-sandbox', '--disable-dev-shm-usage'])
        pg = br.new_page(viewport={'width': 844, 'height': 390})
        boot(pg, errs)
        # 구세이브: 저장 -> 새로고침 -> v277 필드 없음
        pg.evaluate("() => { DS.game.save(); }")
        save_raw = pg.evaluate("""() => { let v=''; for (let i=0;i<localStorage.length;i++){
            const k=localStorage.key(i); v += k + '=' + (localStorage.getItem(k)||''); } return v; }""")
        for bad in ['V277', 'v277t']:
            assert bad not in save_raw, ('save field leaked', bad)
        pg.reload(wait_until='load'); pg.wait_for_timeout(1800)
        assert not errs, errs[:2]
        print('old-save reload ok', flush=True)
        boot(pg, errs)
        assert pg.evaluate("() => DS.Match.qaV277()")['on'] == 1
        rows_on = run_parallel(seeds, 1)
        rows_off = run_parallel(seeds, 0)
        out['default'] = agg(rows_on); out['rollback'] = agg(rows_off)
        print('default', json.dumps(out['default'], ensure_ascii=False), flush=True)
        print('rollback', json.dumps(out['rollback'], ensure_ascii=False), flush=True)
        diffs = [a['seed'] for a, b in zip(rows_on, rows_off)
                 if (a['home'], a['away'], a['shots'], a['xg'], a['passes']) !=
                    (b['home'], b['away'], b['shots'], b['xg'], b['passes'])]
        out['exact_diff_seeds'] = diffs
        print('exact-match diff seeds', diffs, flush=True)
        assert not diffs, 'display-only change altered balance'
        # live x2
        pg.evaluate("(a) => { (" + V97.SEED + ")(a.seed); return (" + V234.BUILD + ")(a); }",
                    dict(SC, seed=4242))
        pg.evaluate("""() => { if (DS.Match.running) DS.Match.stop(); DS.Match.paused=false;
            DS.Match.start(Object.assign({}, window.__B)); DS.Match.setSpeed(2); }""")
        for _ in range(40):
            pg.wait_for_timeout(500)
            if pg.evaluate("() => DS.Match.qaPosAll().play") == 'play': break
        pg.wait_for_timeout(12000)
        pg.screenshot(path=os.path.join(REPO, '..', 'dot-soccer-v277-play.png'))
        ball_r = pg.evaluate("() => DS.Match.v269().ballR")
        print('ballR', ball_r, flush=True); assert ball_r >= 3.9
        # 터치라인 드로어: 라벨 잘림/설명줄 겹침 실측
        pg.evaluate("() => { const b=document.querySelector('[data-act=\"touchdrawer\"]'); if(b) b.click(); }")
        pg.wait_for_timeout(600)
        drawer = pg.evaluate("""() => {
          const box = document.getElementById('m-touch');
          const btns = [...box.querySelectorAll('.mt-opts button')];
          const trunc = btns.filter(b => b.scrollWidth > b.clientWidth + 1)
                            .map(b => b.textContent + ':' + b.scrollWidth + '>' + b.clientWidth);
          const foot = box.querySelector('.mt-foot').getBoundingClientRect();
          const groups = box.querySelector('.mt-groups').getBoundingClientRect();
          const br2 = box.getBoundingClientRect();
          return { open: box.classList.contains('on'), btns: btns.length, trunc: trunc,
                   footTop: Math.round(foot.top), groupsBottom: Math.round(groups.bottom),
                   boxBottom: Math.round(br2.bottom), footBottom: Math.round(foot.bottom),
                   overlap: Math.round(groups.bottom - foot.top) };
        }""")
        print('drawer', json.dumps(drawer, ensure_ascii=False), flush=True)
        out['drawer'] = drawer
        pg.screenshot(path=os.path.join(REPO, '..', 'dot-soccer-v277-drawer.png'))
        assert drawer['open'] and not drawer['trunc'], drawer
        assert drawer['groupsBottom'] <= drawer['boxBottom'] + 1, drawer  # mt-foot는 낮은 가로에서 display:none
        pg.evaluate("() => { const b=document.querySelector('.mt-x'); if(b) b.click(); }")
        pg.wait_for_timeout(400)
        # 잠긴 카드/달성 미션/전술 캡 CSS 실측 (클래스 주입)
        ui = pg.evaluate("""() => {
          const card = document.querySelector('.tcard.v7');
          let cardRes = null;
          if (card) { card.classList.add('locked');
            const tag = card.querySelector('.tag');
            cardRes = { tagDisplay: getComputedStyle(tag).display,
                        h: Math.round(card.getBoundingClientRect().height) }; }
          const mis = document.getElementById('m-mission');
          let misRes = null;
          if (mis) { mis.style.display=''; mis.className='m-mission done';
            mis.innerHTML='<div class=\"mm-top\"><b>x</b><span>달성</span></div><div class=\"mm-bar\"><i></i></div><div class=\"mm-hint\">y</div>';
            misRes = { bar: getComputedStyle(mis.querySelector('.mm-bar')).display,
                       hint: getComputedStyle(mis.querySelector('.mm-hint')).display,
                       h: Math.round(mis.getBoundingClientRect().height) }; }
          const strip = document.getElementById('m-tacstrip');
          let capRes = null;
          if (strip) { strip.innerHTML='<div class=\"tac-cap v45\">cap</div>';
            capRes = getComputedStyle(strip.querySelector('.tac-cap')).display; }
          return { card: cardRes, mission: misRes, tacCap: capRes };
        }""")
        print('ui', json.dumps(ui, ensure_ascii=False), flush=True)
        out['ui'] = ui
        if ui['card']: assert ui['card']['tagDisplay'] == 'none' and ui['card']['h'] <= 40, ui
        if ui['mission']: assert ui['mission']['bar'] == 'none' and ui['mission']['hint'] == 'none', ui
        assert ui['tacCap'] == 'none', ui
        # 코너 세트피스 캡처 + v277 계측
        pg.evaluate("""() => { DS.Match.paused = true;
            for (let i=0;i<60;i++) DS.Match.qaStep(6);
            DS.Match.debugSetpiece('corner', 'home');
            for (let i=0;i<30;i++) DS.Match.qaStep(6); }""")
        pg.wait_for_timeout(800)
        pg.screenshot(path=os.path.join(REPO, '..', 'dot-soccer-v277-corner.png'))
        v277 = pg.evaluate("() => DS.Match.v277()")
        print('v277t', json.dumps(v277, ensure_ascii=False), flush=True)
        out['v277'] = v277
        assert v277['t']['cornerCam'] > 0, v277
        # 롤백 캡처
        pg.evaluate("() => { DS.Match.qaV277(0); DS.Match.paused = false; }")
        pg.wait_for_timeout(3000)
        pg.screenshot(path=os.path.join(REPO, '..', 'dot-soccer-v277-rollback.png'))
        pg.evaluate("() => { if (DS.Match.running) DS.Match.stop(); }")
        br.close()
    print('pageerr', len(errs), errs[:2])
    assert not errs
    json.dump(out, open('/tmp/v277-result.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    print('PASS')
if __name__ == '__main__':
    if os.environ.get('DS277_JOB'):
        worker()
    else:
        main()
