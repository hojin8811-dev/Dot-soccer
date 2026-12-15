#!/usr/bin/env python3
"""v180 밸런스·체감 A/B 시뮬 — 같은 시드로 v179 동작(V180 off)과 v180 동작(V180 on)을
번갈아 90분씩 돌려 평균 득점·슈팅·점유·체력과 이동·연쇄·리드패스 계측을 비교한다.

  python3 scripts/v180_sim.py            # 기본 16경기 × 2모드
  DS_N=24 python3 scripts/v180_sim.py
  DS_ONLY=v179 python3 scripts/v180_sim.py   # 한 모드만

하네스 전용 — 게임플레이 경로가 아니라 M.qaSim(동기 시뮬)을 쓴다.
"""
import os, sys, json, functools, http.server, socketserver, threading, importlib.util
os.environ.setdefault('LD_LIBRARY_PATH', '/workspace/.libs/root/usr/lib/x86_64-linux-gnu:/workspace/.libs/root/lib/x86_64-linux-gnu')
from playwright.sync_api import sync_playwright

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(HERE)
PORT = int(os.environ.get('DS_PORT', '9681'))
N = int(os.environ.get('DS_N', '16'))
ONLY = os.environ.get('DS_ONLY', '')
OUT = os.environ.get('OUT', '/workspace/downloads/v180')
os.makedirs(OUT, exist_ok=True)
BASE = 'http://127.0.0.1:%d/' % PORT
Q = '?v=180&b=211'


def _load(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


V97 = _load('v180_v97', os.path.join(HERE, 'v97_check.py'))

BOOT = '?v=180&b=211&notitle=1&noopening=1'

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
  M.qaV180(!!a.on, a.tune || null);
  const st0 = { running: !!M.running, phase: M.phase, home: M.homeScore, away: M.awayScore };
  const r = M.qaSim({ maxMin: 100 });
  if (!r) { return { dbg: { st0: st0, running: !!M.running, phase: M.phase, nplayers: (M.players ? 1 : 0) }, r: null, v180: null }; }
  const v = M.v180();
  const out = { r: r, v180: v };
  try { out.stats = M.stats(); } catch (e) { out.stats = null; }
  try { out.v149 = M.v149 ? M.v149() : null; } catch (e) { out.v149 = null; }
  return out;
}
"""

STAM = r"""
() => {
  const M = DS.Match;
  if (!M.running) { return null; }
  return M.probe();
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
        pass
        has = pg.evaluate("() => ({ v180: typeof (DS.Match && DS.Match.v180), qa: typeof (DS.Match && DS.Match.qaV180) })")
        print('hooks', has, flush=True)
        if has['v180'] != 'function':
            print('FATAL — v180 훅 없음(js 오류 의심)', errs[:4], flush=True)
            br.close()
            return 1
        seeds = [7300 + i * 37 for i in range(N)]
        # 각 모드 = (이름, V180 on/off, 하위 축 스위치)
        off = {'tempo': False, 'shape': False, 'lead': False, 'chain': False, 'press': False, 'paint': False}
        allon = {'tempo': True, 'shape': True, 'lead': True, 'chain': True, 'press': True, 'paint': True}
        def var(keep):
            d = dict(off)
            for k in keep:
                d[k] = True
            return d
        MODES = os.environ.get('DS_MODES', '')
        if MODES == 'isolate':
            modes2 = [('v179', False, off), ('full', True, allon)]
            for k in ['tempo', 'shape', 'lead', 'chain']:
                modes2.append(('only_' + k, True, var([k])))
            for k in ['bias', 'open', 'morph', 'pair']:
                modes2.append(('only_' + k, True, var(['shape', k])))
            modes2.append(('no_tempo', True, var(['shape', 'lead', 'chain', 'press', 'paint'])))
            modes2.append(('no_lead', True, var(['tempo', 'shape', 'chain', 'press', 'paint'])))
            modes2.append(('no_chain', True, var(['tempo', 'shape', 'lead', 'press', 'paint'])))
            modes2.append(('no_shape', True, var(['tempo', 'lead', 'chain', 'press', 'paint'])))
        elif MODES == 'tune':
            modes2 = [('v179', False, off), ('full', True, allon)]
        else:
            modes2 = [('v179', False, off), ('v180', True, allon)]
        if ONLY == 'v179':
            modes2 = [('v179', False, off)]
        elif ONLY == 'v180':
            modes2 = [('v180', True, allon)]
        pick = [x for x in os.environ.get('DS_PICK', '').split(',') if x]
        if pick:
            modes2 = [m for m in modes2 if m[0] in pick]
        modes = modes2
        for idx, seed in enumerate(seeds):
            for name, on, tune in modes:
                pg.evaluate(V97.SEED, seed)
                pg.evaluate(BUILD, {'hform': '4-4-2', 'htac': 'balanced', 'aform': '4-3-3', 'atac': 'balanced',
                                    'hovr': 62, 'aovr': 62})
                out = pg.evaluate(SIM, {'on': on, 'tune': tune})
                r = out['r'] or {}
                v = out['v180'] or {}
                rows.setdefault(name, []).append({'seed': seed, 'r': r, 'v': v, 'stats': out.get('stats')})
                if idx == 0 and not r:
                    print('DBG', json.dumps(out.get('dbg'), ensure_ascii=False)[:600], flush=True)
                if (len(rows.get(name, [])) % 6) == 0:
                    open_match_screen()
                print('%s seed=%d %d:%d shots=%s/%s poss=%s dist=%s/%s jog=%d near=%d spr=%d lead=%d chain=%s run=%s marks=%d'
                      % (name, seed, r.get('home', 0), r.get('away', 0),
                         (r.get('shots') or {}).get('home'), (r.get('shots') or {}).get('away'),
                         r.get('poss'), (v.get('dist') or {}).get('avg', {}).get('home'),
                         (v.get('dist') or {}).get('avg', {}).get('away'),
                         v.get('jog', 0), v.get('near', 0), v.get('sprint', 0), (v.get('lead') or {}).get('n', 0),
                         json.dumps(v.get('chain', {}), ensure_ascii=False),
                         json.dumps(v.get('run', {}), ensure_ascii=False), v.get('marks', 0)), flush=True)
        br.close()
    base = {x['seed']: x for x in rows.get('v179', [])}
    paired = {}
    for name, lst in rows.items():
        if name == 'v179' or not base:
            continue
        dg, ds, dx, dd, dsp, dsf = [], [], [], [], [], []
        for x in lst:
            b = base.get(x['seed'])
            if not b:
                continue
            dg.append((x['r'].get('home', 0) + x['r'].get('away', 0)) - (b['r'].get('home', 0) + b['r'].get('away', 0)))
            ds.append(((x['r'].get('shots') or {}).get('home', 0) + (x['r'].get('shots') or {}).get('away', 0))
                      - ((b['r'].get('shots') or {}).get('home', 0) + (b['r'].get('shots') or {}).get('away', 0)))
            dx.append(((x['r'].get('xg') or {}).get('home', 0) + (x['r'].get('xg') or {}).get('away', 0))
                      - ((b['r'].get('xg') or {}).get('home', 0) + (b['r'].get('xg') or {}).get('away', 0)))
            dd.append((((x['v'].get('dist') or {}).get('avg') or {}).get('home', 0) or 0) - (((b['v'].get('dist') or {}).get('avg') or {}).get('home', 0) or 0))
            dsp.append(x['v'].get('sprint', 0) - b['v'].get('sprint', 0))
            dsf.append(x['v'].get('sprFrames', 0) - b['v'].get('sprFrames', 0))
        def st(a):
            if len(a) < 2:
                return None
            m = sum(a) / len(a)
            v = sum((y - m) ** 2 for y in a) / (len(a) - 1)
            return [round(m, 3), round((v / len(a)) ** 0.5, 3), len(a)]
        paired[name] = {'goals': st(dg), 'shots': st(ds), 'xg': st(dx), 'dist': st(dd), 'sprint': st(dsp), 'sprFrames': st(dsf)}
    summary = {}
    for name, lst in rows.items():
        if not lst:
            continue
        goals = [x['r'].get('home', 0) + x['r'].get('away', 0) for x in lst]
        shots = [((x['r'].get('shots') or {}).get('home', 0) + (x['r'].get('shots') or {}).get('away', 0)) for x in lst]
        poss = [x['r'].get('poss', 0) for x in lst]
        dist = [((x['v'].get('dist') or {}).get('avg') or {}).get('home', 0) for x in lst]
        jog = [x['v'].get('jog', 0) for x in lst]
        spr = [x['v'].get('sprint', 0) for x in lst]
        lead = [(x['v'].get('lead') or {}).get('n', 0) for x in lst]
        ch = {}
        for x in lst:
            for k, val in (x['v'].get('chain') or {}).items():
                ch[k] = ch.get(k, 0) + (val or 0)
        rn = {}
        for x in lst:
            for k, val in (x['v'].get('run') or {}).items():
                rn[k] = rn.get(k, 0) + (val or 0)
        shp = [x['v'].get('shape') or {} for x in lst]
        summary[name] = {
            'n': len(lst), 'goals': round(mean(goals), 3), 'shots': round(mean(shots), 2),
            'poss': round(mean(poss), 1), 'distAvg': round(mean(dist), 1),
            'jog': round(mean(jog), 1), 'sprint': round(mean(spr), 1), 'lead': round(mean(lead), 2),
            'sprFrames': round(mean([x['v'].get('sprFrames', 0) for x in lst]), 0),
            'chain': ch, 'run': rn, 'marks': round(mean([x['v'].get('marks', 0) for x in lst]), 1),
            'atkW': round(mean([s.get('atkW', 0) for s in shp]), 1),
            'defW': round(mean([s.get('defW', 0) for s in shp]), 1),
            'push': round(mean([s.get('push', 0) for s in shp]), 3),
            'pull': round(mean([s.get('pull', 0) for s in shp]), 1),
            'xgs': round(mean([((x['r'].get('xg') or {}).get('home', 0) + (x['r'].get('xg') or {}).get('away', 0)) for x in lst]), 2)
        }
    print('\n=== SUMMARY', json.dumps(summary, ensure_ascii=False, indent=1), flush=True)
    print('\n=== PAIRED vs v179 (mean diff, se, n)', json.dumps(paired, ensure_ascii=False), flush=True)
    json.dump({'summary': summary, 'paired': paired, 'rows': rows, 'errs': errs[:6]}, open(os.path.join(OUT, 'sim.json'), 'w'), ensure_ascii=False)
    print('errs', errs[:4], flush=True)
    return 0


sys.exit(main())
