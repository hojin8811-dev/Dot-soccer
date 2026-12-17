#!/usr/bin/env python3
"""v202 경기력 A/B 시뮬 — 수비 블록 깊이·오프사이드 경계 개편의 효과를 같은 시드로 비교한다.

  python3 scripts/v202_sim.py                      # 기본 30경기 × 2모드
  DS_N=8 python3 scripts/v202_sim.py               # 짧게(튜닝 루프)
  DS_VARIANTS='[{"n":"base"},{"n":"p","tune":{"passFinalK":1.25}}]' python3 scripts/v203_sweep.py
  DS_ONLY=v202 python3 scripts/v202_sim.py
  DS_SCEN=tac python3 scripts/v202_sim.py          # 지시(멘탈리티·루트·압박) 스윕

측정(모드별): 팀당 슛 · 득점 · 박스/28m 진입(v202 프레임 계측) · 슛·골 거리 구간
  거리 구간(m): 0:<11(6야드) 1:11~16.5(박스) 2:16.5~25 3:25~30 4:30+
  파생: box_edge_goal_share = (0+1+2)/전체 · mid25_goal_share = (3+4)/전체
"""
import os, sys, json, functools, http.server, socketserver, threading, importlib.util
os.environ.setdefault('LD_LIBRARY_PATH', '/workspace/.libs/root/usr/lib/x86_64-linux-gnu:/workspace/.libs/root/lib/x86_64-linux-gnu')
from playwright.sync_api import sync_playwright

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(HERE)
PORT = int(os.environ.get('DS_PORT', '9695'))
N = int(os.environ.get('DS_N', '30'))
ONLY = os.environ.get('DS_ONLY', '')
OUT = os.environ.get('OUT', '/workspace/downloads/v203-sweep')
SEED0 = int(os.environ.get('SEED0', '8100'))
SCEN = os.environ.get('DS_SCEN', 'main')
os.makedirs(OUT, exist_ok=True)
BASE = 'http://127.0.0.1:%d/' % PORT
BOOT = '?v=203&b=234&notitle=1&noopening=1'


def _load(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


V97 = _load('v202_v97s', os.path.join(HERE, 'v97_check.py'))
BUILD = r"""
(a) => {
  const hf = DS.FORMATIONS[a.hform] || DS.FORMATIONS['4-4-2'];
  const af = DS.FORMATIONS[a.aform] || DS.FORMATIONS['4-4-2'];
  function mk(pos, idx, tag, ovr) {
    let best = null, bestD = 99;
    for (let v = 1; v <= 10; v += 0.02) {
      const p = DS.makePlayer({ id: 'q' + tag + (idx + 1), pos: pos, s: v, t: v, p: v, pot: 99, rarity: 'dong',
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
    ctac: { line: 50, press: 50, wide: a.wide == null ? 50 : a.wide }, deck: [], managerFx: {}, roles: {}, kind: 'league',
    tips: false, touch: { mentality: a.ment || 'balanced', pressing: a.pressing || 'normal', line: a.line || 'standard', focus: a.focus || 'balance' }
  };
  return true;
}
"""

SIM = r"""
(a) => {
  const M = DS.Match;
  let gs = (a.seed | 0) >>> 0;
  const savedRandom = Math.random;
  Math.random = function () {
    gs = (gs + 0x6D2B79F5) | 0;
    let t = Math.imul(gs ^ (gs >>> 15), 1 | gs);
    t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t;
    return ((t ^ (t >>> 14)) >>> 0) / 4294967296;
  };
  try {
    if (M.setMuted) { M.setMuted(true); }
    if (M.running) { M.stop(); }
    M.start(Object.assign({}, window.__B));
    M.qaV195(true, null);
    M.qaV197(!!a.v197, null);
    M.qaV200(!!a.v200, a.tune200 || null);
    M.qaV202(!!a.v202, a.tune202 || null);
    M.qaV203(!!a.v203, a.tune || null);
    const r = M.qaSim({ maxMin: 100 });
    if (!r) { return { dbg: { running: !!M.running, phase: M.phase }, r: null }; }
    return { r: r, v: M.v195(), v7: (M.v197 ? M.v197() : null), v20: (M.v200 ? M.v200() : null),
             v22: (M.v202 ? M.v202() : null), v23: (M.v203 ? M.v203() : null),
             v98t: (M.v98 ? M.v98().t : null), d: (M.v48 ? M.v48() : null) };
  } finally { Math.random = savedRandom; }
}
"""


class HX(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a):
        pass


socketserver.TCPServer.allow_reuse_address = True
srv = socketserver.TCPServer(('127.0.0.1', PORT), functools.partial(HX, directory=REPO))
threading.Thread(target=srv.serve_forever, daemon=True).start()


def mean(xs):
    xs = [x for x in xs if isinstance(x, (int, float))]
    return sum(xs) / len(xs) if xs else 0


def scenarios(n):
    if SCEN == 'tac':
        combos = [
            {'ment': 'balanced', 'focus': 'balance', 'pressing': 'normal', 'label': '균형'},
            {'ment': 'attacking', 'focus': 'balance', 'pressing': 'normal', 'label': '공격적'},
            {'ment': 'allout', 'focus': 'balance', 'pressing': 'high', 'label': '총공세+전방압박'},
            {'ment': 'defensive', 'focus': 'balance', 'pressing': 'low', 'label': '수비적'},
            {'ment': 'balanced', 'focus': 'left', 'pressing': 'normal', 'label': '측면 루트'},
            {'ment': 'balanced', 'focus': 'center', 'pressing': 'normal', 'label': '중앙 루트'},
        ]
        out = []
        for i in range(n):
            c = dict(combos[i % len(combos)])
            c.update({'hform': '4-4-2', 'aform': '4-3-3', 'htac': 'balanced', 'atac': 'balanced', 'hovr': 62, 'aovr': 62})
            out.append(c)
        return out
    if SCEN == 'form':
        hforms = ['4-4-2', '4-3-3', '4-2-3-1', '3-5-2', '5-3-2']
        out = []
        for i in range(n):
            out.append({'hform': hforms[i % len(hforms)], 'htac': 'balanced', 'aform': '4-3-3', 'atac': 'balanced',
                        'hovr': 62, 'aovr': 62, 'ment': 'balanced', 'focus': 'balance', 'label': hforms[i % len(hforms)]})
        return out
    aforms = ['4-3-3', '4-4-2', '4-2-3-1', '3-5-2']
    atacs = ['balanced', 'tikitaka', 'counter', 'direct']
    ments = ['balanced', 'attacking', 'defensive', 'allout']
    out = []
    for i in range(n):
        out.append({'hform': '4-4-2', 'htac': 'balanced', 'aform': aforms[i % len(aforms)], 'atac': atacs[i % len(atacs)],
                    'hovr': 62, 'aovr': 62, 'ment': ments[i % len(ments)], 'focus': 'balance',
                    'label': ments[i % len(ments)]})
    return out


def main():
    errs, rows = [], {}
    TUNE = json.loads(os.environ.get('DS_TUNE')) if os.environ.get('DS_TUNE') else None
    TUNE200 = json.loads(os.environ.get('DS_TUNE200')) if os.environ.get('DS_TUNE200') else None
    with sync_playwright() as pw:
        br = pw.chromium.launch(args=['--disable-dev-shm-usage'])
        pg = br.new_page(viewport={'width': 844, 'height': 390})
        pg.on('console', lambda m: errs.append(m.text) if m.type == 'error' else None)
        pg.on('pageerror', lambda e: errs.append(str(e)))
        pg.goto(BASE + BOOT, wait_until='load')
        pg.wait_for_timeout(1500)
        pg.evaluate(V97.CLEAN)
        pg.wait_for_timeout(250)
        pg.evaluate("() => { try { DS.game.act('kickoff'); } catch (e) {} }")
        pg.wait_for_timeout(1800)
        pg.evaluate("() => { if (DS.Match.running) { DS.Match.stop(); } }")
        pg.wait_for_timeout(250)
        has = pg.evaluate("() => ({ v: typeof (DS.Match && DS.Match.v202), q: typeof (DS.Match && DS.Match.qaV202), q2: typeof (DS.Match && DS.Match.qaV200), v3: typeof (DS.Match && DS.Match.v203), q3: typeof (DS.Match && DS.Match.qaV203) })")
        print('hooks', has, flush=True)
        if has['v'] != 'function' or has['q'] != 'function':
            print('FATAL — v202 훅 없음', errs[:4], flush=True)
            br.close()
            return 1
        pg.evaluate("() => { if (DS.Match.qaSetFxSeed) { DS.Match.qaSetFxSeed(777); } }")
        pg.evaluate("(a) => { (" + V97.SEED + ")(a.seed); return (" + BUILD + ")(a); }",
                    {'seed': 1, 'hform': '4-4-2', 'htac': 'balanced', 'aform': '4-3-3', 'atac': 'balanced',
                     'hovr': 62, 'aovr': 62, 'ment': 'balanced'})
        pg.evaluate(SIM, {'v197': True, 'v200': True, 'v202': True, 'v203': False, 'tune': None, 'tune202': None, 'tune200': None, 'seed': 1})
        seeds = [SEED0 + i * 41 for i in range(N)]
        VARIANTS = json.loads(os.environ.get('DS_VARIANTS') or '[{"n":"base"}]')
        MODES = [(v['n'], True, v.get('tune'), v.get('tune202')) for v in VARIANTS]
        scens = scenarios(N)
        for idx, seed in enumerate(seeds):
            sc = dict(scens[idx])
            for name, on, tune, tune202 in MODES:
                COMB = "(a) => { (" + V97.SEED + ")(a.seed); return (" + BUILD + ")(a); }"
                pg.evaluate(COMB, dict(sc, seed=seed))
                out = None
                for _rep in range(2):
                    out = pg.evaluate(SIM, {'v197': True, 'v200': True, 'v202': True, 'v203': True, 'tune': tune, 'tune202': tune202 or {}, 'tune200': None, 'seed': seed})
                r = out['r'] or {}
                rows.setdefault(name, []).append({'seed': seed, 'sc': sc, 'r': r, 'v': out['v'] or {}, 'v7': out.get('v7') or {},
                                                  'v20': out.get('v20') or {}, 'v22': out.get('v22') or {},
                                                  'v23': out.get('v23') or {},
                                                  'v98t': out.get('v98t') or {}, 'd': out.get('d') or {}})
                if idx == 0 and not r:
                    print('DBG', json.dumps(out.get('dbg'), ensure_ascii=False)[:400], flush=True)
            line = 'seed=%d %s' % (seed, sc.get('label', ''))
            for name in [m[0] for m in MODES]:
                x = rows[name][-1]
                sh = x['r'].get('shots') or {}
                v22 = x['v22']
                line += ' | %s %d:%d sh %s/%s ent28 %s/%s box %s/%s p28 %s' % (
                    name, x['r'].get('home', 0), x['r'].get('away', 0), sh.get('home'), sh.get('away'),
                    (v22.get('ent28') or {}).get('home'), (v22.get('ent28') or {}).get('away'),
                    (v22.get('entBox') or {}).get('home'), (v22.get('entBox') or {}).get('away'),
                    (v22.get('time') or {}).get('p28'))
            print(line, flush=True)
        br.close()

    print('\n===== A/B 요약 (%d경기 · %s) =====' % (N, SCEN), flush=True)
    summ = {}
    for name in [m[0] for m in MODES]:
        lst = rows.get(name) or []
        if not lst:
            continue
        sh = [x['r'].get('shots') or {} for x in lst]
        hsh = [s.get('home') or 0 for s in sh]
        ash = [s.get('away') or 0 for s in sh]
        allsh = hsh + ash
        gf = [x['r'].get('home', 0) for x in lst]
        ga = [x['r'].get('away', 0) for x in lst]
        goals = [a + b for a, b in zip(gf, ga)]
        wins = sum(1 for a, b in zip(gf, ga) if a > b)
        draws = sum(1 for a, b in zip(gf, ga) if a == b)
        losses = sum(1 for a, b in zip(gf, ga) if a < b)
        poss = [x['r'].get('poss') for x in lst if isinstance(x['r'].get('poss'), (int, float))]
        xg = [(x['r'].get('xg') or {}).get('home', 0) + (x['r'].get('xg') or {}).get('away', 0) for x in lst]
        box = [((x['v'].get('boxShot') or {}).get('home') or 0) + ((x['v'].get('boxShot') or {}).get('away') or 0) for x in lst]
        cross = [((x['v'].get('cross') or {}).get('home') or 0) + ((x['v'].get('cross') or {}).get('away') or 0) for x in lst]
        cut = [((x['v'].get('cut') or {}).get('home') or 0) + ((x['v'].get('cut') or {}).get('away') or 0) for x in lst]
        pInOk = [(x['v20'].get('passInOk') or {}).get('home', 0) + (x['v20'].get('passInOk') or {}).get('away', 0) for x in lst]
        pInTry = [(x['v20'].get('passInTry') or {}).get('home', 0) + (x['v20'].get('passInTry') or {}).get('away', 0) for x in lst]
        thr = [(x['v20'].get('through') or {}).get('home', 0) + (x['v20'].get('through') or {}).get('away', 0) for x in lst]
        ent28 = [(x['v22'].get('ent28') or {}).get('home', 0) + (x['v22'].get('ent28') or {}).get('away', 0) for x in lst]
        entBox = [(x['v22'].get('entBox') or {}).get('home', 0) + (x['v22'].get('entBox') or {}).get('away', 0) for x in lst]
        shotD = [0, 0, 0, 0, 0]
        goalD = [0, 0, 0, 0, 0]
        for x in lst:
            for sd in ('home', 'away'):
                sdv = (x['v22'].get('shotD') or {}).get(sd) or [0, 0, 0, 0, 0]
                gdv = (x['v22'].get('goalD') or {}).get(sd) or [0, 0, 0, 0, 0]
                for i in range(5):
                    shotD[i] += sdv[i]; goalD[i] += gdv[i]
        lineAvg = [((x['v22'].get('lineAvg') or {}).get(sd) or 0) for x in lst for sd in ('home', 'away')]
        gt = sum(goalD) or 1
        stt = sum(shotD) or 1
        clean = sum(1 for s in allsh if s == 0)
        s7_11 = sum(1 for s in allsh if 7 <= s <= 11)
        summ[name] = {
            'matches': len(lst),
            'shots_team_avg': round(mean(allsh), 2),
            'shots_home_avg': round(mean(hsh), 2), 'shots_away_avg': round(mean(ash), 2),
            'shots_team_min': min(allsh) if allsh else 0, 'shots_team_max': max(allsh) if allsh else 0,
            'zero_shot_sides': clean, 'team7_11': s7_11, 'team7_11_rate': round(s7_11 / len(allsh), 2) if allsh else 0,
            'goals_avg': round(mean(goals), 2), 'goals_team_avg': round(mean(gf + ga), 2),
            'goal_hist': {k: sum(1 for g in goals if g == k) for k in range(0, 8)},
            'wg_2_2_3_2_rate': round(sum(1 for g in goals if 2.2 <= g <= 3.2) / len(goals), 2),
            'xg_avg': round(mean(xg), 2), 'w/d/l': [wins, draws, losses], 'poss_avg': round(mean(poss), 1),
            'box_shot_avg': round(mean(box), 2), 'cross_avg': round(mean(cross), 2), 'cut_avg': round(mean(cut), 2),
            'pass28_try_team': round(mean(pInTry), 2), 'pass28_ok_team': round(mean(pInOk), 2),
            'through_avg': round(mean(thr), 2),
            'ent28_team_avg': round(mean(ent28), 2), 'entBox_team_avg': round(mean(entBox), 2),
            'dec_all': round(mean([(x['v7'].get('decAll') or {}).get('home', 0) + (x['v7'].get('decAll') or {}).get('away', 0) for x in lst]), 1),
            'dec_range': round(mean([(x['v7'].get('decRange') or {}).get('home', 0) + (x['v7'].get('decRange') or {}).get('away', 0) for x in lst]), 1),
            'dec_box': round(mean([(x['v7'].get('decBox') or {}).get('home', 0) + (x['v7'].get('decBox') or {}).get('away', 0) for x in lst]), 1),
            'blockline_avg_m': round(mean(lineAvg), 1),
            'shotD': [round(v / len(lst), 2) for v in shotD],
            'goalD': [round(v / len(lst), 2) for v in goalD],
            'goalD_share': [round(v / gt, 3) for v in goalD],
            'shotD_share': [round(v / stt, 3) for v in shotD],
            'box_edge_goal_share': round(sum(goalD[:3]) / gt, 3),
            'mid25_goal_share': round(sum(goalD[3:]) / gt, 3),
            'p28_time': round(mean([(x['v22'].get('time') or {}).get('p28') for x in lst]), 1),
            'pbox_time': round(mean([(x['v22'].get('time') or {}).get('pbox') for x in lst]), 1),
            'chain_n': round(mean([(x.get('v23') or {}).get('chain', {}).get('n', 0) for x in lst]), 1),
            'chain_reach2': round(mean([(x.get('v23') or {}).get('chain', {}).get('reach2', 0) for x in lst]), 2),
            'chain_dec_avg': round(mean([(x.get('v23') or {}).get('chain', {}).get('decSum', 0) / max(1, (x.get('v23') or {}).get('chain', {}).get('n', 1)) for x in lst]), 2),
            'chain_by0': [sum(((x.get('v23') or {}).get('chain', {}).get('byBand') or [[0,0,0],[0,0,0],[0,0,0]])[i][0] for x in lst) for i in range(3)],
            'chain_reach_by0': [sum(((x.get('v23') or {}).get('chain', {}).get('byBand') or [[0,0,0],[0,0,0],[0,0,0]])[i][1] for x in lst) for i in range(3)],
            'carry': round(mean([((x.get('v23') or {}).get('carry') or {}).get('home', 0) + ((x.get('v23') or {}).get('carry') or {}).get('away', 0) for x in lst]), 2),
            'repress': round(mean([((x.get('v23') or {}).get('repress') or {}).get('home', 0) + ((x.get('v23') or {}).get('repress') or {}).get('away', 0) for x in lst]), 2),
            'repress_win': round(mean([((x.get('v23') or {}).get('repressWin') or {}).get('home', 0) + ((x.get('v23') or {}).get('repressWin') or {}).get('away', 0) for x in lst]), 2),
            'ent_shot': round(mean([((x.get('v23') or {}).get('entShot') or {}).get('home', 0) + ((x.get('v23') or {}).get('entShot') or {}).get('away', 0) for x in lst]), 2),
            'ent_turn': round(mean([((x.get('v23') or {}).get('entTurn') or {}).get('home', 0) + ((x.get('v23') or {}).get('entTurn') or {}).get('away', 0) for x in lst]), 2),
            'ent_out': round(mean([((x.get('v23') or {}).get('entOut') or {}).get('home', 0) + ((x.get('v23') or {}).get('entOut') or {}).get('away', 0) for x in lst]), 2),
            'errors': len(errs)
        }
        if SCEN in ('tac', 'form'):
            bylab = {}
            for x in lst:
                k = x['sc'].get('label', '?')
                b = bylab.setdefault(k, {'n': 0, 'shots': 0, 'goals': 0, 'ent28': 0, 'box': 0, 'cross': 0, 'goalD': [0, 0, 0, 0, 0]})
                s = x['r'].get('shots') or {}
                b['n'] += 1
                b['shots'] += (s.get('home') or 0)
                b['goals'] += (x['r'].get('home', 0) or 0)
                b['ent28'] += ((x['v22'].get('ent28') or {}).get('home') or 0)
                b['box'] += ((x['v'].get('boxShot') or {}).get('home') or 0)
                b['cross'] += ((x['v'].get('cross') or {}).get('home') or 0)
                gdv = (x['v22'].get('goalD') or {}).get('home') or [0, 0, 0, 0, 0]
                for i in range(5):
                    b['goalD'][i] += gdv[i]
            summ[name]['by_label'] = {k: {'n': v['n'], 'shots_home_avg': round(v['shots'] / v['n'], 2),
                                          'goals_home_avg': round(v['goals'] / v['n'], 2),
                                          'ent28_home_avg': round(v['ent28'] / v['n'], 2),
                                          'box_home_avg': round(v['box'] / v['n'], 2),
                                          'cross_home_avg': round(v['cross'] / v['n'], 2),
                                          'goalD_home': v['goalD']} for k, v in bylab.items()}
        print(name, json.dumps(summ[name], ensure_ascii=False), flush=True)
    if errs:
        print('CONSOLE ERRORS', errs[:6], flush=True)
    with open(os.path.join(OUT, 'v203-sweep-%s.json' % SCEN), 'w', encoding='utf-8') as f:
        json.dump({'n': N, 'scen': SCEN, 'tune': TUNE, 'summary': summ, 'modes': [m[0] for m in MODES],
                   'rows': [{'mode': name, 'seed': x['seed'], 'sc': x['sc'],
                             'score': [x['r'].get('home'), x['r'].get('away')],
                             'shots': x['r'].get('shots'), 'v': x['v'], 'v7': x.get('v7') or {},
                             'v20': x.get('v20') or {}, 'v22': x.get('v22') or {}, 'v23': x.get('v23') or {}}
                            for name in [m[0] for m in MODES] for x in rows.get(name, [])]},
                  f, ensure_ascii=False)
    return 0


if __name__ == '__main__':
    sys.exit(main())
