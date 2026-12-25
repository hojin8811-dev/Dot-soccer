#!/usr/bin/env python3
"""v264 — 크로스 엉뚱한 곳·코너 빈 박스·FK 하늘·하늘 공 갑자기 골 (호진님 폰 체감 2026-12-25 밤).

- 동등 OVR70 같은 40시드: 기본(v264 on) vs 롤백(qaV264(0)) — 크로스 조준/착지
  최근접 공격수·빈 착지 비율·정점/착지 높이, 코너 킥 순간 박스 인원 분포·대기,
  FK크로스/직접 대기·박스 인원, 슛 정점/판정 높이, 헤더 비행, 득실·슛·패스
- 실플레이 844x390 5경기 샘플링 + 캡처(코너 킥 순간 / FK 직접슛)
- 구세이브 호환: 저장→새로고침 로드 pageerror 0, 세이브 JSON에 v264 필드 없음
DS_N 으로 시드 수 조정. 결과 JSON /tmp/v264-result.json"""
import os, sys, json, functools, http.server, socketserver, threading, importlib.util, statistics, collections
sys.path.insert(0, os.path.expanduser('~/.local/lib/python3.12/site-packages'))
from playwright.sync_api import sync_playwright
HERE = os.path.dirname(os.path.abspath(__file__)); REPO = os.path.dirname(HERE)
PORT = int(os.environ.get('DS_PORT', '9865')); N = int(os.environ.get('DS_N', '40'))
BASE = 'http://127.0.0.1:%d/' % PORT
def load(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    mod = importlib.util.module_from_spec(spec); spec.loader.exec_module(mod); return mod
V97 = load('v264_v97', os.path.join(HERE, 'v97_check.py'))
V234 = load('v264_v234', os.path.join(HERE, 'v234_check.py'))
class HX(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a): pass

def sum_t(rows):
    """v264t 원합계를 경기 전체로 합산"""
    acc = {}
    def add(dst, src):
        for k, v in src.items():
            if isinstance(v, dict): add(dst.setdefault(k, {}), v)
            elif isinstance(v, list):
                cur = dst.setdefault(k, [0] * len(v))
                for i, x in enumerate(v): cur[i] += x
            else: dst[k] = dst.get(k, 0) + v
    for r in rows: add(acc, r['t'])
    return acc

def agg(rows):
    n = len(rows); t = sum_t(rows)
    def cross(k):
        c = t[k]; ln = c['landN'] or 0
        return {'per': round(c['n'] / n, 2),
                'aimNear': round(c['aimNear'] / c['n'], 2) if c['n'] else None,
                'landNear': round(c['landNear'] / ln, 2) if ln else None,
                'landEmpty_pct': round(c['landEmpty'] / ln * 100, 1) if ln else None,
                'tgtLand': round(c['tgtLand'] / c['tgtN'], 2) if c['tgtN'] else None,
                'peakZ': round(c['peakZ'] / ln, 2) if ln else None,
                'landZ': round(c['landZ'] / ln, 2) if ln else None,
                'boxAtk': round(c['boxAtk'] / c['n'], 2) if c['n'] else None}
    cn, fk, fd, sh = t['corner'], t['fkCross'], t['fkDirect'], t['shot']
    return {
        'n': n,
        'goals_total': round(statistics.mean([r['home'] + r['away'] for r in rows]), 2),
        'gf': round(statistics.mean([r['home'] for r in rows]), 2),
        'ga': round(statistics.mean([r['away'] for r in rows]), 2),
        'shots': round(statistics.mean([r['shots']['home'] + r['shots']['away'] for r in rows]), 1),
        'passes': round(statistics.mean([r['passes']['home'] + r['passes']['away'] for r in rows]), 1),
        'air': cross('air'), 'gnd': cross('gnd'), 'cut': cross('cut'), 'spCross': cross('sp'),
        'corner': {'per': round(cn['n'] / n, 2),
                   'wait': round(cn['wait'] / cn['n'], 2) if cn['n'] else None,
                   'cap_pct': round(cn['cap'] / cn['n'] * 100, 1) if cn['n'] else None,
                   'boxAtk': round(cn['boxAtk'] / cn['n'], 2) if cn['n'] else None,
                   'buckets': cn['buckets'], 'gateHold': cn['gateHold']},
        'fkCross': {'per': round(fk['n'] / n, 2),
                    'wait': round(fk['wait'] / fk['n'], 2) if fk['n'] else None,
                    'boxAtk': round(fk['boxAtk'] / fk['n'], 2) if fk['n'] else None,
                    'gateHold': fk['gateHold']},
        'fkDirect': {'per': round(fd['n'] / n, 2),
                     'wait': round(fd['wait'] / fd['n'], 2) if fd['n'] else None,
                     'boxAtk': round(fd['boxAtk'] / fd['n'], 2) if fd['n'] else None},
        'shot': {'per': round(sh['n'] / n, 1),
                 'peakZ': round(sh['peakZ'] / sh['n'], 2) if sh['n'] else None,
                 'resolveZ': round(sh['resolveZ'] / sh['n'], 2) if sh['n'] else None,
                 'goalZ': round(sh['goalZ'] / sh['goalN'], 2) if sh['goalN'] else None},
        'head': {'per': round(t['head']['n'] / n, 2),
                 'flight': round(t['head']['flight'] / t['head']['n'], 2) if t['head']['n'] else None},
    }

def main():
    idx = open(os.path.join(REPO, 'index.html'), encoding='utf-8').read()
    assert 'v=264&b=296' in idx, 'version marker'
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
        assert 'V264' not in save_raw and 'land264' not in save_raw, 'save field leaked'
        pg.reload(wait_until='load'); pg.wait_for_timeout(1800)
        assert not errs, errs[:2]
        print('old-save reload ok, save bytes', len(save_raw), flush=True)
        pg.evaluate("() => { try { DS.game.act('kickoff'); } catch(e){} }")
        pg.wait_for_timeout(1800)
        pg.evaluate("() => { if (DS.Match.running) DS.Match.stop(); if (DS.Match.qaSetFxSeed) DS.Match.qaSetFxSeed(777); }")
        cfg = pg.evaluate("() => DS.Match.qaV264()")
        print('default cfg', cfg, flush=True)
        assert cfg['on'] == 1
        for mode, on in [('default', 1), ('rollback', 0)]:
            pg.evaluate("(o) => DS.Match.qaV264(o)", on)
            rows = []
            for i in range(N):
                seed = 9100 + i * 41
                pg.evaluate("(a) => { (" + V97.SEED + ")(a.seed); return (" + V234.BUILD + ")(a); }",
                            dict(sc, seed=seed))
                r = pg.evaluate(V234.SIM, {'seed': seed})
                t = pg.evaluate("() => DS.Match.v264().t")
                if r: rows.append(dict(r, seed=seed, t=t))
                if len(rows) % 10 == 0: print('progress', mode, len(rows), '/', N, flush=True)
            out[mode] = agg(rows)
            print(mode, json.dumps(out[mode], ensure_ascii=False), flush=True)
        pg.evaluate("() => DS.Match.qaV264(1)")
        # 실플레이 샘플링 5경기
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
            print('live match', mi, 'v264 corner', pg.evaluate("() => DS.Match.v264().t.corner"), flush=True)
        total = sum(ph.values()) or 1
        out['live'] = {
            'phase_pct': {k: round(v / total * 100, 1) for k, v in ph.items()},
            'sp': {k: {'per': round(len(v) / NM, 2), 'mean': round(statistics.mean(v), 2)}
                   for k, v in sorted(sp.items())},
        }
        print('live', NM, 'matches', json.dumps(out['live'], ensure_ascii=False), flush=True)
        # 캡처 1: 코너킥 킥 직전(박스 대형)
        pg.evaluate("(a) => { (" + V97.SEED + ")(a.seed); return (" + V234.BUILD + ")(a); }", dict(sc, seed=4242))
        pg.evaluate("() => { DS.Match.paused=false; DS.Match.start(Object.assign({}, window.__B)); DS.Match.setSpeed(2); }")
        for _ in range(40):
            pg.wait_for_timeout(500)
            if pg.evaluate("() => DS.Match.qaPosAll().play") == 'play': break
        pg.evaluate("() => { DS.Match.setSpeed(1); if (DS.Match.qaCorner) DS.Match.qaCorner('home'); }")
        pg.wait_for_timeout(2200)
        pg.screenshot(path=os.path.join(REPO, '..', 'dot-soccer-v264-corner.png'))
        # 캡처 2: FK 직접슛 궤적
        pg.wait_for_timeout(2500)
        pg.evaluate("() => { if (DS.Match.qaFreeKick) DS.Match.qaFreeKick('home', 24, false); }")
        for _ in range(30):
            pg.wait_for_timeout(200)
            st = pg.evaluate("() => { const q = DS.Match.qaPosAll(); return q.play + '/' + (q.setpiece ? q.setpiece.type : ''); }")
            if st.startswith('play/') and _ > 4: break
        pg.wait_for_timeout(250)
        pg.screenshot(path=os.path.join(REPO, '..', 'dot-soccer-v264-fk.png'))
        pg.evaluate("() => { if (DS.Match.running) DS.Match.stop(); }")
        br.close()
    print('pageerr', len(errs), errs[:2])
    assert not errs
    d, rb = out['default'], out['rollback']
    assert d['air']['peakZ'] < 6 and d['air']['peakZ'] < rb['air']['peakZ'], 'air cross peak not capped'
    assert d['spCross']['landZ'] < 4, 'sp cross land z high'
    assert d['corner']['boxAtk'] >= rb['corner']['boxAtk'], 'corner box not fuller'
    assert 2.4 < d['goals_total'] < 4.4, 'goal total out of range'
    with open('/tmp/v264-result.json', 'w', encoding='utf-8') as f:
        json.dump(out, f, ensure_ascii=False, indent=1)
    print('PASS')
if __name__ == '__main__':
    main()
