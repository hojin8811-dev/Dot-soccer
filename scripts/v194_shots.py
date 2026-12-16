#!/usr/bin/env python3
"""v194 ⑦ 슛 가뭄 완화 A/B — 같은 시드로 V194 off(v193 동작) / on(v194 동작)을 번갈아 90분씩 돌린다.

  python3 scripts/v194_shots.py              # 24경기 × 2모드
  DS_N=8 python3 scripts/v194_shots.py       # 짧게

측정: 팀별 슛·득점·점유·xG, 최대 무슛 구간(경기 분), 가뭄 하한 발동 횟수.
목표(라떼 QA): 점유 70%+ 인 경기에서도 90분 슛 8~12회, 득점 평균은 크게 흔들리지 않을 것.
하네스 전용 — 게임플레이 경로가 아니라 M.qaSim(동기 시뮬)을 쓴다.
"""
import os, sys, json, functools, http.server, socketserver, threading, importlib.util
os.environ.setdefault('LD_LIBRARY_PATH', '/workspace/.libs/root/usr/lib/x86_64-linux-gnu:/workspace/.libs/root/lib/x86_64-linux-gnu')
from playwright.sync_api import sync_playwright

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(HERE)
PORT = int(os.environ.get('DS_PORT', '9694'))
N = int(os.environ.get('DS_N', '24'))
Q = '?v=194&b=225'


def _load(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


V97 = _load('v194_v97', os.path.join(HERE, 'v97_check.py'))

BOOT = '?v=194&b=225&notitle=1&noopening=1'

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
    tactics: a.tactic || 'balanced', condition: 80, morale: 66,
    ctac: { line: 50, press: 50, wide: 50 }, deck: [], managerFx: {}, roles: {}, kind: 'league',
    tips: false, touch: { mentality: a.ment || 'balanced', pressing: 'normal', line: 'standard', focus: 'balance' }
  };
  return true;
}
"""

SIM = r"""
(a) => {
  const M = DS.Match;
  if (M.running) { M.stop(); }
  M.start(Object.assign({}, window.__B));
  M.qaV194(!!a.on, a.tune || null);
  const r = M.qaSim({ maxMin: 100 });
  if (!r) { return { dbg: { running: !!M.running, phase: M.phase }, r: null }; }
  return { r: r, v: M.v194(), d: (M.v48 ? M.v48() : null), stats: (M.stats ? M.stats() : null) };
}
"""


class HX(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a):
        pass


socketserver.TCPServer.allow_reuse_address = True
srv = socketserver.TCPServer(('127.0.0.1', PORT), functools.partial(HX, directory=REPO))
threading.Thread(target=srv.serve_forever, daemon=True).start()
BASE = 'http://127.0.0.1:%d/' % PORT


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
            pg.wait_for_timeout(1800)
            pg.evaluate("() => { if (DS.Match.running) { DS.Match.stop(); } }")
            pg.wait_for_timeout(250)

        open_match_screen()
        has = pg.evaluate("() => ({ v: typeof (DS.Match && DS.Match.v194), q: typeof (DS.Match && DS.Match.qaV194) })")
        print('hooks', has, flush=True)
        if has['v'] != 'function':
            print('FATAL — v194 훅 없음', errs[:4], flush=True)
            br.close()
            return 1
        seeds = [8100 + i * 41 for i in range(N)]
        TUNE = json.loads(os.environ.get('DS_TUNE', 'null')) if os.environ.get('DS_TUNE') else None
        MODES = [('v193', False, None)] + [('v194', True, TUNE)]
        # 상대 전력·전술을 조금씩 섞는다(같은 팀만 반복하면 우연에 치우친다)
        atacs = ['balanced', 'tikitaka', 'counter', 'direct']
        aforms = ['4-3-3', '4-4-2', '4-2-3-1', '3-5-2']
        ments = ['balanced', 'attack', 'defensive']
        for idx, seed in enumerate(seeds):
            for name, on, tune in MODES:
                pg.evaluate(V97.SEED, seed)
                pg.evaluate(BUILD, {'hform': '4-4-2', 'htac': 'balanced',
                                    'aform': aforms[idx % len(aforms)], 'atac': atacs[idx % len(atacs)],
                                    'hovr': 62, 'aovr': 62, 'ment': ments[idx % len(ments)]})
                out = pg.evaluate(SIM, {'on': on, 'tune': tune})
                r = out['r'] or {}
                v = out['v'] or {}
                if os.environ.get('DS_PROBE') and idx < 2:
                    print('PROBE %s d=%s stats=%s v=%s' % (name,
                          json.dumps((out.get('d') or {}).get('diag'), ensure_ascii=False),
                          json.dumps(out.get('stats'), ensure_ascii=False),
                          json.dumps(v, ensure_ascii=False)), flush=True)
                rows.setdefault(name, []).append({'seed': seed, 'r': r, 'v': v})
                if idx == 0 and not r:
                    print('DBG', json.dumps(out.get('dbg'), ensure_ascii=False)[:400], flush=True)
                if (len(rows.get(name, [])) % 8) == 0:
                    open_match_screen()
            rr = rows['v194'][-1]
            print('seed=%d v193 %d:%d shots %s/%s | v194 %d:%d shots %s/%s drought %s/%s boost %d'
                  % (seed,
                     (rows['v193'][-1]['r'].get('home', 0)), (rows['v193'][-1]['r'].get('away', 0)),
                     (rows['v193'][-1]['r'].get('shots') or {}).get('home'), (rows['v193'][-1]['r'].get('shots') or {}).get('away'),
                     rr['r'].get('home', 0), rr['r'].get('away', 0),
                     (rr['r'].get('shots') or {}).get('home'), (rr['r'].get('shots') or {}).get('away'),
                     (rr['v'].get('maxDroughtMin') or {}).get('home'), (rr['v'].get('maxDroughtMin') or {}).get('away'),
                     rr['v'].get('boost', 0)), flush=True)
        br.close()

    def sumstat(lst, key, side=None):
        out = []
        for x in lst:
            s = (x['r'].get('shots') or {})
            if key == 'shots':
                out.append(s.get(side or 'home') or 0)
            elif key == 'xg':
                xg = x['r'].get('xg') or [0, 0]
                out.append(xg[0] if (side or 'home') == 'home' else xg[1])
            elif key == 'gf':
                out.append(x['r'].get('home') if (side or 'home') == 'home' else x['r'].get('away'))
        return out

    print('\n===== 24경기 A/B 요약 =====', flush=True)
    summ = {}
    for name in ('v193', 'v194'):
        lst = rows.get(name) or []
        if not lst:
            continue
        sh = sumstat(lst, 'shots', 'home') + sumstat(lst, 'shots', 'away')
        gf = [x['r'].get('home', 0) + x['r'].get('away', 0) for x in lst]
        wins = sum(1 for x in lst if x['r'].get('home', 0) > x['r'].get('away', 0))
        draws = sum(1 for x in lst if x['r'].get('home', 0) == x['r'].get('away', 0))
        losses = sum(1 for x in lst if x['r'].get('home', 0) < x['r'].get('away', 0))
        poss = [x['r'].get('poss') for x in lst if isinstance(x['r'].get('poss'), (int, float))]
        drought = [((x['v'].get('maxDroughtMin') or {}).get('home') or 0) for x in lst]
        n8 = sum(1 for s in sumstat(lst, 'shots', 'home') if 8 <= s <= 12)
        n_hi = sum(1 for s in sumstat(lst, 'shots', 'home') if s > 12)
        summ[name] = {'matches': len(lst), 'shots_avg': round(mean(sh), 2),
                      'shots_home_avg': round(mean(sumstat(lst, 'shots', 'home')), 2),
                      'shots_away_avg': round(mean(sumstat(lst, 'shots', 'away')), 2),
                      'goals_avg': round(mean(gf), 2), 'w/d/l': (wins, draws, losses),
                      'poss_avg': round(mean(poss), 1),
                      'maxDrought_avg': round(mean(drought), 1),
                      'home_shots_8to12': n8, 'home_shots_over12': n_hi,
                      'errors': len(errs)}
        print(name, json.dumps(summ[name], ensure_ascii=False), flush=True)
    if errs:
        print('CONSOLE ERRORS', errs[:6], flush=True)
    os.makedirs('/workspace/downloads/v194-live', exist_ok=True)
    with open('/workspace/downloads/v194-live/v194-shots-sim.json', 'w', encoding='utf-8') as f:
        json.dump({'summary': summ, 'rows': [{'seed': x['seed'], 'score': [x['r'].get('home'), x['r'].get('away')],
                                              'shots': x['r'].get('shots'), 'v': x['v']} for x in rows.get('v194', [])]}, f, ensure_ascii=False)
    return 0


if __name__ == '__main__':
    sys.exit(main())
