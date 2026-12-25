#!/usr/bin/env python3
"""v263 — 제안③ FK 직접슛 조기 킥 기본 켜짐(호진님 채택 2026-12-25).

- 기본값 단언: qaProp() == comeback 0 / wide 0 / fkDirect 1 (①②는 비추천이라 꺼짐 유지)
- 동등 OVR70 같은 40시드: 기본(fkDirect 1) vs 롤백(fkDirect 0) — FK 대기/조기 킥/
  박스 인원/후속 슛·골, 득실·슛·패스·선제골 승률·3골차+
- 실플레이 844x390 qaStep 0.1초 샘플링 5경기(기본값): 세트피스 종류별 대기·FK 직접슛 대기
- 구세이브 호환: 세이브 저장→새로고침 로드 pageerror 0, 세이브 JSON에 제안 필드 없음
- 캡처: FK 벽(dot-soccer-v263-fkwall.png)
DS_N 으로 시드 수 조정. 결과 JSON /tmp/v263-result.json"""
import os, sys, json, math, functools, http.server, socketserver, threading, importlib.util, statistics, collections
sys.path.insert(0, os.path.expanduser('~/.local/lib/python3.12/site-packages'))
from playwright.sync_api import sync_playwright
HERE = os.path.dirname(os.path.abspath(__file__)); REPO = os.path.dirname(HERE)
PORT = int(os.environ.get('DS_PORT', '9864')); N = int(os.environ.get('DS_N', '40'))
BASE = 'http://127.0.0.1:%d/' % PORT
def load(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    mod = importlib.util.module_from_spec(spec); spec.loader.exec_module(mod); return mod
V97 = load('v263_v97', os.path.join(HERE, 'v97_check.py'))
V234 = load('v263_v234', os.path.join(HERE, 'v234_check.py'))
class HX(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a): pass

def agg(rows):
    n = len(rows)
    fg = [r for r in rows if r['prop']['firstGoal']]
    def fg_win(r):
        if r['home'] == r['away']: return 0
        return 1 if ('home' if r['home'] > r['away'] else 'away') == r['prop']['firstGoal'] else 0
    fk_n = sum(r['prop']['fk']['n'] for r in rows)
    def fk_w(key):
        return round(sum((r['prop']['fk'][key] or 0) * r['prop']['fk']['n'] for r in rows) / fk_n, 2) if fk_n else None
    return {
        'n': n,
        'first_win_pct': round(sum(fg_win(r) for r in fg) / len(fg) * 100, 1) if fg else None,
        'margin3_pct': round(sum(1 for r in rows if abs(r['home'] - r['away']) >= 3) / n * 100, 1),
        'goals_total': round(statistics.mean([r['home'] + r['away'] for r in rows]), 2),
        'gf': round(statistics.mean([r['home'] for r in rows]), 2),
        'ga': round(statistics.mean([r['away'] for r in rows]), 2),
        'shots': round(statistics.mean([r['shots']['home'] + r['shots']['away'] for r in rows]), 1),
        'passes': round(statistics.mean([r['passes']['home'] + r['passes']['away'] for r in rows]), 1),
        'fk_per': round(fk_n / n, 2), 'fk_wait': fk_w('wait'),
        'fk_early_per': round(sum(r['prop']['fk']['early'] for r in rows) / n, 2),
        'fk_box_atk': fk_w('boxAtk'), 'fk_box_def': fk_w('boxDef'),
        'fk_arrived_pct': fk_w('arrivedPct'),
        'fk_direct_goal_per': round(sum(r['prop']['fk']['directGoal'] for r in rows) / n, 3),
        'fk_follow_shot_per': round(sum(r['prop']['fk']['followShot'] for r in rows) / n, 3),
        'fk_follow_goal_per': round(sum(r['prop']['fk']['followGoal'] for r in rows) / n, 3),
    }

def main():
    idx = open(os.path.join(REPO, 'index.html'), encoding='utf-8').read()
    assert 'v=263&b=295' in idx, 'version marker'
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
        # 구세이브 호환: 저장 → 세이브 JSON에 제안 필드 없음 → 새로고침 로드 정상
        pg.evaluate("() => { DS.game.save(); }")
        save_raw = pg.evaluate("""() => { let v=''; for (let i=0;i<localStorage.length;i++){
            const k=localStorage.key(i); v += k + '=' + (localStorage.getItem(k)||''); } return v; }""")
        assert 'fkDirect' not in save_raw and 'PROP262' not in save_raw, 'save field leaked'
        pg.reload(wait_until='load'); pg.wait_for_timeout(1800)
        assert not errs, errs[:2]
        print('old-save reload ok, save bytes', len(save_raw), flush=True)
        pg.evaluate("() => { try { DS.game.act('kickoff'); } catch(e){} }")
        pg.wait_for_timeout(1800)
        pg.evaluate("() => { if (DS.Match.running) DS.Match.stop(); if (DS.Match.qaSetFxSeed) DS.Match.qaSetFxSeed(777); }")
        default_cfg = pg.evaluate("() => DS.Match.qaProp()")
        print('default cfg', default_cfg, flush=True)
        assert default_cfg['comeback'] == 0 and default_cfg['wide'] == 0 and default_cfg['fkDirect'] == 1, \
            'v263 defaults: fkDirect on, comeback/wide off'
        # ── A/B: 기본(fkDirect 1) vs 롤백(fkDirect 0), 같은 40시드 ──
        for mode, cfg in [('default', {'comeback': 0, 'wide': 0, 'fkDirect': 1}),
                          ('rollback', {'comeback': 0, 'wide': 0, 'fkDirect': 0})]:
            pg.evaluate("(c) => DS.Match.qaProp(c)", cfg)
            rows = []
            for i in range(N):
                seed = 9100 + i * 41
                pg.evaluate("(a) => { (" + V97.SEED + ")(a.seed); return (" + V234.BUILD + ")(a); }",
                            dict(sc, seed=seed))
                r = pg.evaluate(V234.SIM, {'seed': seed})
                prop = pg.evaluate("() => DS.Match.prop262()")
                if r: rows.append(dict(r, seed=seed, prop=prop))
                if len(rows) % 10 == 0: print('progress', mode, len(rows), '/', N, flush=True)
            out[mode] = agg(rows)
            print(mode, json.dumps(out[mode], ensure_ascii=False), flush=True)
        # ── 실플레이 샘플링 5경기 (기본값 그대로) ──
        pg.evaluate("() => DS.Match.qaProp({comeback:0, wide:0, fkDirect:1})")
        RUN = r"""()=>{ const out=[]; DS.Match.paused=true; if(DS.Match.pkQaAuto)DS.Match.pkQaAuto(true);
         for(let i=0;i<4000;i++){ DS.Match.qaStep(6); const q=DS.Match.qaPosAll();
          let plan=''; if(q.setpiece&&(q.setpiece.type==='fk'||q.setpiece.type==='corner')){try{plan=(DS.Match.v98().setpiece||{}).plan||''}catch(e){}}
          out.push([q.play,q.setpiece?q.setpiece.type:'',plan]);
          if(q.phase==='ended')break; }
         return out; }"""
        NM = int(os.environ.get('DS_LIVE_N', '5'))
        ph = collections.Counter(); sp = collections.defaultdict(list)
        for mi in range(NM):
            seed = 4242 + mi * 977
            pg.evaluate("(a) => { (" + V97.SEED + ")(a.seed); return (" + V234.BUILD + ")(a); }", dict(sc, seed=seed))
            pg.evaluate("() => { DS.Match.start(Object.assign({}, window.__B)); }")
            rows = pg.evaluate(RUN)
            cur = None
            for r in rows:
                ph[r[0]] += 1
                key = r[1] + ('/' + r[2] if r[2] else '')
                if r[0] == 'setpiece':
                    if cur and cur[0] == key: cur[1] += 0.1
                    else:
                        if cur: sp[cur[0]].append(cur[1])
                        cur = [key, 0.1]
                else:
                    if cur: sp[cur[0]].append(cur[1]); cur = None
            prop = pg.evaluate("() => DS.Match.prop262()")
            print('live match', mi, 'fk', prop['fk'], flush=True)
        total = sum(ph.values()) or 1
        out['live'] = {
            'phase_pct': {k: round(v / total * 100, 1) for k, v in ph.items()},
            'sp': {k: {'per': round(len(v) / NM, 2), 'mean': round(statistics.mean(v), 2)}
                   for k, v in sorted(sp.items())},
        }
        print('live', NM, 'matches', json.dumps(out['live'], ensure_ascii=False), flush=True)
        # 캡처: FK 벽 (기본값)
        pg.evaluate("(a) => { (" + V97.SEED + ")(a.seed); return (" + V234.BUILD + ")(a); }", dict(sc, seed=4242))
        pg.evaluate("() => { DS.Match.paused=false; DS.Match.start(Object.assign({}, window.__B)); DS.Match.setSpeed(2); }")
        for _ in range(40):
            pg.wait_for_timeout(500)
            if pg.evaluate("() => DS.Match.qaPosAll().play") == 'play':
                break
        pg.evaluate("() => { DS.Match.setSpeed(1); if (DS.Match.qaFreeKick) DS.Match.qaFreeKick('home', 24, false); }")
        pg.wait_for_timeout(1200)
        pg.screenshot(path=os.path.join(REPO, '..', 'dot-soccer-v263-fkwall.png'))
        pg.evaluate("() => { if (DS.Match.running) DS.Match.stop(); }")
        br.close()
    print('pageerr', len(errs), errs[:2])
    assert not errs
    d, rb = out['default'], out['rollback']
    if d['fk_wait'] is not None and rb['fk_wait'] is not None:
        assert d['fk_wait'] < rb['fk_wait'], 'fk wait not improved'
        assert d['fk_wait'] <= 2.0, 'fk wait above 2s'
    assert 2.4 < d['goals_total'] < 4.4, 'goal total out of range'
    with open('/tmp/v263-result.json', 'w', encoding='utf-8') as f:
        json.dump(out, f, ensure_ascii=False, indent=1)
    print('PASS')
if __name__ == '__main__':
    main()
