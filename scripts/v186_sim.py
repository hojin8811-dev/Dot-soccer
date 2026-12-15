#!/usr/bin/env python3
"""v186 밸런스·그림 A/B 시뮬 — 같은 시드로 v185 동작(V186 off)과 v186 동작(V186 on)을 번갈아
90분씩 돌려 득점·슈팅·xG·점유·체력과 세트피스 박스 인원·후방 커버·모멘텀을 비교한다.

  python3 scripts/v186_sim.py              # 기본 20경기 × 2모드
  DS_N=24 python3 scripts/v186_sim.py
  DS_ONLY=v186 python3 scripts/v186_sim.py

하네스 전용 — 게임플레이 경로가 아니라 M.qaSim(동기 시뮬)을 쓴다.
"""
import os, sys, json, functools, http.server, socketserver, threading, importlib.util
os.environ.setdefault('LD_LIBRARY_PATH', '/workspace/.libs/root/usr/lib/x86_64-linux-gnu:/workspace/.libs/root/lib/x86_64-linux-gnu')
from playwright.sync_api import sync_playwright

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(HERE)
PORT = int(os.environ.get('DS_PORT', '9694'))
N = int(os.environ.get('DS_N', '20'))
ONLY = os.environ.get('DS_ONLY', '')
OUT = os.environ.get('OUT', '/workspace/downloads/v186')
os.makedirs(OUT, exist_ok=True)
BASE = 'http://127.0.0.1:%d/' % PORT
BOOT = '?v=186&b=216&notitle=1&noopening=1'


def _load(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


V97 = _load('v186_v97', os.path.join(HERE, 'v97_check.py'))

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
  M.qaV186(!!a.on, a.tune || null);
  const r = M.qaSim({ maxMin: 100 });
  if (!r) { return { dbg: { running: !!M.running, phase: M.phase }, r: null }; }
  const out = { r: r };
  try { out.v186 = M.v186(); } catch (e) { out.v186 = null; }
  try { out.v183 = M.v183(); } catch (e) { out.v183 = null; }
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
    errs, rows = [], {}
    with sync_playwright() as pw:
        br = pw.chromium.launch(args=['--disable-dev-shm-usage'])
        pg = br.new_page(viewport={'width': 844, 'height': 390})
        pg.on('console', lambda m: errs.append(m.text) if m.type == 'error' else None)
        pg.on('pageerror', lambda e: errs.append(str(e)))

        def open_match_screen():
            pg.goto(BASE + BOOT, wait_until='load')
            pg.wait_for_timeout(1500)
            pg.evaluate(V97.CLEAN)
            pg.wait_for_timeout(250)
            pg.evaluate("() => { try { DS.game.act('kickoff'); } catch (e) {} }")
            pg.wait_for_timeout(2000)
            pg.evaluate("() => { if (DS.Match.running) { DS.Match.stop(); } }")
            pg.wait_for_timeout(250)

        open_match_screen()
        has = pg.evaluate("() => ({ v186: typeof (DS.Match && DS.Match.v186), qa: typeof (DS.Match && DS.Match.qaV186) })")
        print('hooks', has, flush=True)
        if has['v186'] != 'function':
            print('FATAL — v186 훅 없음', errs[:4], flush=True)
            br.close()
            return 1
        seeds = [9100 + i * 37 for i in range(N)]
        modes = [('v185', False, None), ('v186', True, None)]
        if ONLY:
            modes = [m for m in modes if m[0] == ONLY]
        for idx, seed in enumerate(seeds):
            for name, on, tune in modes:
                pg.evaluate(V97.SEED, seed)
                pg.evaluate(BUILD, {'hform': '4-4-2', 'htac': 'balanced', 'aform': '4-3-3', 'atac': 'balanced',
                                    'hovr': 62, 'aovr': 62})
                out = pg.evaluate(SIM, {'on': on, 'tune': tune})
                r = out['r'] or {}
                v = out['v186'] or {}
                rows.setdefault(name, []).append({'seed': seed, 'r': r, 'v': v, 'v183': out.get('v183') or {}})
                if idx == 0 and not r:
                    print('DBG', json.dumps(out.get('dbg'), ensure_ascii=False)[:500], flush=True)
                if (len(rows[name]) % 6) == 0:
                    open_match_screen()
                print('%s seed=%d %d:%d shots=%s/%s xg=%s/%s poss=%s box=%s/%s(max %s/%s n=%s) sp=%s back=%s(avg %s min %s over %s) mom=%s(min %s max %s pin %s)'
                      % (name, seed, r.get('home', 0), r.get('away', 0),
                         (r.get('shots') or {}).get('home'), (r.get('shots') or {}).get('away'),
                         (r.get('xg') or {}).get('home'), (r.get('xg') or {}).get('away'), r.get('poss'),
                         (v.get('box') or {}).get('atkAvg'), (v.get('box') or {}).get('defAvg'),
                         (v.get('box') or {}).get('atkMax'), (v.get('box') or {}).get('defMax'),
                         (v.get('box') or {}).get('corners'),
                         json.dumps(v.get('sp') or {}, ensure_ascii=False),
                         (v.get('back') or {}).get('n'), (v.get('back') or {}).get('avg'),
                         (v.get('back') or {}).get('min'), (v.get('back') or {}).get('over55'),
                         (v.get('mom') or {}).get('avg'), (v.get('mom') or {}).get('min'),
                         (v.get('mom') or {}).get('max'), (v.get('mom') or {}).get('pinned')), flush=True)
        br.close()

    base = {x['seed']: x for x in rows.get('v185', [])}

    def d(name, fn):
        out = []
        for x in rows.get(name, []):
            b = base.get(x['seed'])
            if not b:
                continue
            out.append(fn(x) - fn(b))
        return out

    print('\n═══ 페어드 비교 (v186 − v185, 같은 시드) ═══', flush=True)
    summary = {}
    for name in ('v186',):
        if name not in rows:
            continue
        for key, fn in [
            ('골', lambda x: x['r'].get('home', 0) + x['r'].get('away', 0)),
            ('슈팅', lambda x: (x['r'].get('shots') or {}).get('home', 0) + (x['r'].get('shots') or {}).get('away', 0)),
            ('xG', lambda x: (x['r'].get('xg') or {}).get('home', 0) + (x['r'].get('xg') or {}).get('away', 0)),
            ('점유', lambda x: x['r'].get('poss', 0)),
        ]:
            ds = d(name, fn)
            m = mean(ds)
            sd = (sum((v - m) ** 2 for v in ds) / max(1, len(ds) - 1)) ** 0.5 if len(ds) > 1 else 0
            summary[key] = {'mean': round(m, 3), 'sd': round(sd, 3), 'n': len(ds)}
            print('  Δ%-4s 평균 %+.3f  ±%.3f (1σ)  n=%d %s' % (key, m, sd, len(ds),
                  '회귀 아님' if abs(m) <= max(0.35, 1.2 * sd) else '확인 필요'), flush=True)
    for name in ('v186', 'v185'):
        if name not in rows:
            continue
        g = [x['r'].get('home', 0) + x['r'].get('away', 0) for x in rows[name]]
        s = [(x['r'].get('shots') or {}).get('home', 0) + (x['r'].get('shots') or {}).get('away', 0) for x in rows[name]]
        mo = [((x['v'].get('mom') or {}).get('avg') or 0) for x in rows[name]]
        pin = [((x['v'].get('mom') or {}).get('pinned') or 0) for x in rows[name]]
        sps = [((x['v'].get('sp') or {}).get('shot') or 0) for x in rows[name]]
        sph = [((x['v'].get('sp') or {}).get('header') or 0) for x in rows[name]]
        spg = [((x['v'].get('sp') or {}).get('goal') or 0) for x in rows[name]]
        bx = [((x['v'].get('box') or {}).get('defAvg') or 0) for x in rows[name]]
        bk = [((x['v'].get('back') or {}).get('avg') or 0) for x in rows[name]]
        print('  %s: 골 %.2f · 슈팅 %.2f · 모멘텀 평균 %.1f · 100 고정 프레임 %.1f · 세트피스 슛 %.2f/헤더 %.2f/골 %.2f · 박스 수비 %.2f · 후방커버 %.2f' %
              (name, mean(g), mean(s), mean(mo), mean(pin), mean(sps), mean(sph), mean(spg), mean(bx), mean(bk)), flush=True)
    json.dump(rows, open(os.path.join(OUT, 'sim-v186.json'), 'w'), ensure_ascii=False, indent=1)
    print('\n저장 ' + os.path.join(OUT, 'sim-v186.json'), flush=True)
    return 0


if __name__ == '__main__':
    sys.exit(main())
