#!/usr/bin/env python3
"""v183 밸런스·체감 A/B 시뮬 — 같은 시드로 v182 동작(V183 off)과 v183 동작(V183 on)을
번갈아 90분씩 돌려 평균 득점·슈팅·xG·점유·이동거리·체력과 레스트/추월/박스/마중/지터 계측을 비교한다.

  python3 scripts/v183_sim.py                 # 기본 24경기 × 2모드
  DS_N=24 python3 scripts/v183_sim.py
  DS_MODES=isolate python3 scripts/v183_sim.py  # 축별 격리
  DS_ONLY=v183 python3 scripts/v183_sim.py

하네스 전용 — 게임플레이 경로가 아니라 M.qaSim(동기 시뮬)을 쓴다.
"""
import os, sys, json, functools, http.server, socketserver, threading, importlib.util
os.environ.setdefault('LD_LIBRARY_PATH', '/workspace/.libs/root/usr/lib/x86_64-linux-gnu:/workspace/.libs/root/lib/x86_64-linux-gnu')
from playwright.sync_api import sync_playwright

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(HERE)
PORT = int(os.environ.get('DS_PORT', '9691'))
N = int(os.environ.get('DS_N', '24'))
ONLY = os.environ.get('DS_ONLY', '')
OUT = os.environ.get('OUT', '/workspace/downloads/v183')
os.makedirs(OUT, exist_ok=True)
BASE = 'http://127.0.0.1:%d/' % PORT
BOOT = '?v=183&b=214&notitle=1&noopening=1'


def _load(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


V97 = _load('v183_v97', os.path.join(HERE, 'v97_check.py'))

BUILD = r"""
(a) => {
  const hf = DS.FORMATIONS[a.hform] || DS.FORMATIONS['4-4-2'];
  const af = DS.FORMATIONS[a.aform] || DS.FORMATIONS['4-4-2'];
  function mk(pos, idx, tag, ovr) {
    let best = null, bestD = 99;
    for (let v = 1; v <= 10; v += 0.02) {
      const p = DS.makePlayer({ pos: pos, s: v, t: v, p: v, pot: 99, rarity: 'dong',
        trait: 'diligent', lock: 'fight', age: 25, tenure: 2, number: idx + 1, name: tag + '-' + (idx + 1) });
      const r = DS.ratingOf(p), d = Math.abs(r - ovr);
      if (d < bestD) { bestD = d; best = p; }
      if (r === ovr) { break; }
    }
    best.role = DS.pickRoleFor(best); best.pic = (idx * 7 + (tag === 'H' ? 1 : 3)) % 500 + 1;
    return best;
  }
  const home = [], awayP = [];
  for (let i = 0; i < 11; i++) {
    const s = hf.slots[i], t = af.slots[i];
    home.push({ player: mk(s.pos, i, 'H', a.hovr), role: s.role, pos: s.pos, x: s.x, y: s.y });
    awayP.push(mk(t.pos, i, 'A', a.aovr));
  }
  window.__B = {
    homeName: 'H', awayName: 'A', homeShort: 'H', awayShort: 'A',
    homeKit: '#2f8dff', awayKit: '#ff4b4b', homeEmblem: 1, awayEmblem: 2,
    lineup: home, bench: [], homeFormation: a.hform, awayPlayers: awayP, awayFormation: a.aform,
    homeTacticStyle: a.htac, awayTacticStyle: a.atac, homePower: a.hovr, awayPower: a.aovr,
    tactics: 'balanced', condition: 80, morale: 66,
    ctac: { line: 50, press: 50, wide: 50 }, deck: [], managerFx: {}, roles: {}, kind: 'league',
    tips: false, touch: { mentality: 'balanced', pressing: 'normal', line: 'standard', focus: 'balance' }
  };
  return true;
}
"""

SIM = r"""
(a) => {
  const M = DS.Match;
  if (M.running) { M.stop(); }
  M.start(Object.assign({}, window.__B));
  M.qaV183(!!a.on, a.tune || null);
  const st0 = { running: !!M.running, phase: M.phase, home: M.homeScore, away: M.awayScore };
  const r = M.qaSim({ maxMin: 100 });
  if (!r) { return { dbg: { st0: st0, running: !!M.running, phase: M.phase }, r: null, v183: null }; }
  const v = M.v183();
  const out = { r: r, v183: v };
  try { out.v180 = M.v180(); } catch (e) { out.v180 = null; }
  try { out.stats = M.stats(); } catch (e) { out.stats = null; }
  return out;
}
"""


class H(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a):
        pass


socketserver.TCPServer.allow_reuse_address = True
srv = socketserver.TCPServer(('127.0.0.1', PORT), functools.partial(H, directory=REPO))
threading.Thread(target=srv.serve_forever, daemon=True).start()


def mean(xs):
    xs = [x for x in xs if isinstance(x, (int, float))]
    return sum(xs) / len(xs) if xs else 0


def main():
    errs = []
    rows = {}
    with sync_playwright() as pw:
        br = pw.chromium.launch(args=['--disable-dev-shm-usage'])
        pg = br.new_page(viewport={'width': 844, 'height': 390})
        pg.on('console', lambda m: errs.append(m.text) if m.type == 'error' else None)
        pg.on('pageerror', lambda e: errs.append(str(e)))

        def open_match_screen():
            pg.goto(BASE + BOOT, wait_until='load')
            pg.wait_for_timeout(1600)
            pg.evaluate(V97.CLEAN)
            pg.wait_for_timeout(300)
            pg.evaluate("() => { try { DS.game.act('kickoff'); } catch (e) {} }")
            pg.wait_for_timeout(2200)
            pg.evaluate("() => { if (DS.Match.running) { DS.Match.stop(); } }")
            pg.wait_for_timeout(300)

        open_match_screen()
        has = pg.evaluate("() => ({ v183: typeof (DS.Match && DS.Match.v183), qa: typeof (DS.Match && DS.Match.qaV183) })")
        print('hooks', has, flush=True)
        if has['v183'] != 'function':
            print('FATAL — v183 훅 없음(js 오류 의심)', errs[:4], flush=True)
            br.close()
            return 1
        seeds = [8100 + i * 41 for i in range(N)]
        off = {'rest': False, 'overlap': False, 'box': False, 'meet': False, 'hold': False,
               'jitter': False, 'shot': False, 'gk': False, 'say': False}
        allon = {k: True for k in off}

        def var(keep):
            d = dict(off)
            for k in keep:
                d[k] = True
            return d

        MODES = os.environ.get('DS_MODES', '')
        if MODES == 'isolate':
            modes = [('v182', False, off), ('v183', True, allon)]
            for k in ['rest', 'overlap', 'box', 'meet', 'hold', 'jitter', 'shot', 'gk']:
                modes.append(('only_' + k, True, var([k])))
        else:
            modes = [('v182', False, off), ('v183', True, allon)]
        if ONLY in ('v182', 'v183'):
            modes = [m for m in modes if m[0] == ONLY]
        pick = [x for x in os.environ.get('DS_PICK', '').split(',') if x]
        if pick:
            modes = [m for m in modes if m[0] in pick]

        for idx, seed in enumerate(seeds):
            for name, on, tune in modes:
                pg.evaluate(V97.SEED, seed)
                pg.evaluate(BUILD, {'hform': '4-4-2', 'htac': 'balanced', 'aform': '4-3-3', 'atac': 'balanced',
                                    'hovr': 62, 'aovr': 62})
                out = pg.evaluate(SIM, {'on': on, 'tune': tune})
                r = out['r'] or {}
                v = out['v183'] or {}
                rows.setdefault(name, []).append({'seed': seed, 'r': r, 'v': v})
                if idx == 0 and not r:
                    print('DBG', json.dumps(out.get('dbg'), ensure_ascii=False)[:600], flush=True)
                if (len(rows.get(name, [])) % 6) == 0:
                    open_match_screen()
                print('%s seed=%d %d:%d shots=%s/%s xg=%s/%s poss=%s rest=%s(avg %s·min %s·viol %s%%) ov=%s(ahead %s) box=%s(cross %s/%s%%) meet=%s lag=%s sync=%s%% stam=%s/%s'
                      % (name, seed, r.get('home', 0), r.get('away', 0),
                         (r.get('shots') or {}).get('home'), (r.get('shots') or {}).get('away'),
                         (r.get('xg') or {}).get('home'), (r.get('xg') or {}).get('away'), r.get('poss'),
                         (v.get('rest') or {}).get('atkF'), (v.get('rest') or {}).get('avg'),
                         (v.get('rest') or {}).get('min'), (v.get('rest') or {}).get('pctViol'),
                         (v.get('ov') or {}).get('frames'), (v.get('ov') or {}).get('ahead'),
                         (v.get('box') or {}).get('avg'), (v.get('box') or {}).get('crossAvg'),
                         (v.get('box') or {}).get('cross2Pct'),
                         (v.get('meet') or {}).get('avg'), (v.get('lag') or {}).get('avg'),
                         (v.get('sync') or {}).get('pct'),
                         (v.get('stam') or {}).get('home', {}).get('avg'), (v.get('stam') or {}).get('away', {}).get('avg')), flush=True)
        br.close()

    base = {x['seed']: x for x in rows.get('v182', [])}
    paired = {}
    for name, lst in rows.items():
        if name == 'v182' or not base:
            continue
        dg, ds, dx, dd, dsf, dst = [], [], [], [], [], []
        for x in lst:
            b = base.get(x['seed'])
            if not b:
                continue
            dg.append((x['r'].get('home', 0) + x['r'].get('away', 0)) - (b['r'].get('home', 0) + b['r'].get('away', 0)))
            ds.append(((x['r'].get('shots') or {}).get('home', 0) + (x['r'].get('shots') or {}).get('away', 0))
                      - ((b['r'].get('shots') or {}).get('home', 0) + (b['r'].get('shots') or {}).get('away', 0)))
            dx.append(((x['r'].get('xg') or {}).get('home', 0) + (x['r'].get('xg') or {}).get('away', 0))
                      - ((b['r'].get('xg') or {}).get('home', 0) + (b['r'].get('xg') or {}).get('away', 0)))
            dd.append(x['r'].get('poss', 0) - b['r'].get('poss', 0))
            dsf.append((((x['v'].get('stam') or {}).get('home') or {}).get('min', 0)) - (((b['v'].get('stam') or {}).get('home') or {}).get('min', 0)))
            dst.append((((x['v'].get('sync') or {}).get('pct', 0))) - (((b['v'].get('sync') or {}).get('pct', 0))))

        def st(a):
            if len(a) < 2:
                return None
            m = sum(a) / len(a)
            v = sum((y - m) ** 2 for y in a) / (len(a) - 1)
            return [round(m, 3), round((v / len(a)) ** 0.5, 3), len(a)]
        paired[name] = {'goals': st(dg), 'shots': st(ds), 'xg': st(dx), 'poss': st(dd), 'stamMin': st(dsf), 'syncPct': st(dst)}

    summary = {}
    for name, lst in rows.items():
        if not lst:
            continue

        def m1(fn):
            return round(mean([fn(x) for x in lst]), 3)
        summary[name] = {
            'n': len(lst),
            'goals': m1(lambda x: x['r'].get('home', 0) + x['r'].get('away', 0)),
            'shots': m1(lambda x: ((x['r'].get('shots') or {}).get('home', 0) + (x['r'].get('shots') or {}).get('away', 0))),
            'xg': m1(lambda x: ((x['r'].get('xg') or {}).get('home', 0) + (x['r'].get('xg') or {}).get('away', 0))),
            'poss': m1(lambda x: x['r'].get('poss', 0)),
            'restAtkF': m1(lambda x: (x['v'].get('rest') or {}).get('atkF', 0)),
            'restAvg': m1(lambda x: (x['v'].get('rest') or {}).get('avg', 0)),
            'restMin': m1(lambda x: (x['v'].get('rest') or {}).get('min', 0)),
            'restViolPct': m1(lambda x: (x['v'].get('rest') or {}).get('pctViol', 0)),
            'ovFrames': m1(lambda x: (x['v'].get('ov') or {}).get('frames', 0)),
            'ovSet': m1(lambda x: (x['v'].get('ov') or {}).get('set', 0)),
            'ovAhead': m1(lambda x: (x['v'].get('ov') or {}).get('ahead', 0)),
            'boxAvg': m1(lambda x: (x['v'].get('box') or {}).get('avg', 0)),
            'boxMax': m1(lambda x: (x['v'].get('box') or {}).get('max', 0)),
            'crossAvg': m1(lambda x: (x['v'].get('box') or {}).get('crossAvg', 0)),
            'cross2Pct': m1(lambda x: (x['v'].get('box') or {}).get('cross2Pct', 0)),
            'meetAvg': m1(lambda x: (x['v'].get('meet') or {}).get('avg', 0)),
            'holdFrames': m1(lambda x: (x['v'].get('hold') or {}).get('frames', 0)),
            'lagAvg': m1(lambda x: (x['v'].get('lag') or {}).get('avg', 0)),
            'syncPct': m1(lambda x: (x['v'].get('sync') or {}).get('pct', 0)),
            'shotGuard': m1(lambda x: (x['v'].get('shot') or {}).get('guard', 0)),
            'gkFrames': m1(lambda x: (x['v'].get('gk') or {}).get('frames', 0)),
            'gkMax': m1(lambda x: (x['v'].get('gk') or {}).get('max', 0)),
            'sayDeep': m1(lambda x: (x['v'].get('say') or {}).get('deep', 0)),
            'stamAvg': m1(lambda x: ((x['v'].get('stam') or {}).get('home') or {}).get('avg', 0)),
            'stamMin': m1(lambda x: ((x['v'].get('stam') or {}).get('home') or {}).get('min', 0)),
            'distAvg': m1(lambda x: ((x['v'].get('stam') or {}).get('home') or {}).get('avg', 0)),
        }
    gd = [(x['r'].get('home', 0) + x['r'].get('away', 0)) for x in rows.get('v183', [])]
    gb = [(x['r'].get('home', 0) + x['r'].get('away', 0)) for x in rows.get('v182', [])]
    print('\n=== PER-GAME GOALS v182', gb, flush=True)
    print('=== PER-GAME GOALS v183', gd, flush=True)
    print('\n=== SUMMARY', json.dumps(summary, ensure_ascii=False, indent=1), flush=True)
    print('\n=== PAIRED vs v182 (mean diff, se, n)', json.dumps(paired, ensure_ascii=False), flush=True)
    json.dump({'summary': summary, 'paired': paired, 'rows': rows, 'errs': errs[:6]},
              open(os.path.join(OUT, 'sim.json'), 'w'), ensure_ascii=False)
    print('errs', errs[:4], flush=True)
    return 0


sys.exit(main())
