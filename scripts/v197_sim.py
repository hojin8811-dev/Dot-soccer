#!/usr/bin/env python3
"""v197 경기력 4차(박스 진입 확대 · 크로스 존 활성화) A/B 시뮬.

같은 시드로 V195 off(v194 동작) / on(v195 동작)을 번갈아 90분씩 돌린다.

  python3 scripts/v197_sim.py                 # 기본 30경기 × 2모드
  DS_N=8 python3 scripts/v197_sim.py          # 짧게(튜닝 루프)
  DS_TUNE='{"soloK":1.3}' python3 scripts/v197_sim.py
  DS_ONLY=v197 python3 scripts/v197_sim.py

측정(모드별):
  · shots/팀 · 0슛 경기 수 · 팀당 7~11슛 비율
  · 박스 안 슛 · 크로스/컷백 성공 · 늦은 주자 · 공중 마무리
  · 득점 합계·팀당 · 승/무/패 · 점유 · 최대 무슛 구간
하네스 전용 — 게임플레이 경로가 아니라 M.qaSim(동기 시뮬)을 쓴다.
"""
import os, sys, json, functools, http.server, socketserver, threading, importlib.util
os.environ.setdefault('LD_LIBRARY_PATH', '/workspace/.libs/root/usr/lib/x86_64-linux-gnu:/workspace/.libs/root/lib/x86_64-linux-gnu')
from playwright.sync_api import sync_playwright

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(HERE)
PORT = int(os.environ.get('DS_PORT', '9697'))
N = int(os.environ.get('DS_N', '24'))
ONLY = os.environ.get('DS_ONLY', '')
OUT = os.environ.get('OUT', '/workspace/downloads/v197-sim')
SEED0 = int(os.environ.get('SEED0', '8100'))
os.makedirs(OUT, exist_ok=True)
BASE = 'http://127.0.0.1:%d/' % PORT
BOOT = '?v=197&b=228&notitle=1&noopening=1'


def _load(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


V97 = _load('v195_v97', os.path.join(HERE, 'v97_check.py'))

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
    ctac: { line: 50, press: 50, wide: 50 }, deck: [], managerFx: {}, roles: {}, kind: 'league',
    tips: false, touch: { mentality: a.ment || 'balanced', pressing: 'normal', line: 'standard', focus: 'balance' }
  };
  return true;
}
"""

SIM = r"""
(a) => {
  const M = DS.Match;
  /* v197 — 같은 시드 A/B 가 페이지 타이머에 흔들리지 않도록 시뮬 전체를 자체 시드 난수로 감싼다 */
  let gs = (a.seed | 0) >>> 0;
  const savedRandom = Math.random;
  Math.random = function () {
    gs = (gs + 0x6D2B79F5) | 0;
    let t = Math.imul(gs ^ (gs >>> 15), 1 | gs);
    t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t;
    return ((t ^ (t >>> 14)) >>> 0) / 4294967296;
  };
  try {
    if (M.setMuted) { M.setMuted(true); }      /* v197 — 사운드 스케줄(Math.random 소비)이 판정 흐름을 흔들지 않게 음소거 */
    if (M.running) { M.stop(); }
    M.start(Object.assign({}, window.__B));
    M.qaV195(true, a.v195tune || null);
    M.qaV197(!!a.v197, a.tune || null);
    const r = M.qaSim({ maxMin: 100 });
    if (!r) { return { dbg: { running: !!M.running, phase: M.phase }, r: null }; }
    return { r: r, v: M.v195(), v197: (M.v197 ? M.v197() : null), v194: M.v194(), d: (M.v48 ? M.v48() : null),
             v66: (M.v66 ? M.v66() : null), v183: (M.v183 ? M.v183() : null) };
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


def main():
    errs, rows = [], {}
    TUNE = json.loads(os.environ.get('DS_TUNE')) if os.environ.get('DS_TUNE') else None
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
        has = pg.evaluate("() => ({ v: typeof (DS.Match && DS.Match.v195), q: typeof (DS.Match && DS.Match.qaV195), v7: typeof (DS.Match && DS.Match.v197), q7: typeof (DS.Match && DS.Match.qaV197) })")
        print('hooks', has, flush=True)
        if has['v'] != 'function' or has['v7'] != 'function':
            print('FATAL — v197 훅 없음', errs[:4], flush=True)
            br.close()
            return 1
        pg.evaluate("() => { if (DS.Match.qaSetFxSeed) { DS.Match.qaSetFxSeed(777); } }")
        # v197 — 첫 M.start 는 지연 초기화 상태가 섞여 결과가 한 번 흔들린다(실측 rep0≠rep1, rep2=rep3).
        # 워밍업 1경기를 버리고 그 다음부터 측정해 같은 시드 A/B 가 정확히 같은 상태에서 출발하게 한다.
        COMB0 = "(a) => { (" + V97.SEED + ")(a.seed); return (" + BUILD + ")(a); }"
        pg.evaluate(COMB0, {'seed': 1, 'hform': '4-4-2', 'htac': 'balanced',
                            'aform': '4-3-3', 'atac': 'balanced', 'hovr': 62, 'aovr': 62, 'ment': 'balanced'})
        pg.evaluate(SIM, {'v197': False, 'tune': None, 'seed': 1})
        seeds = [int(os.environ.get('SEED0', '8100')) + i * 41 for i in range(N)]
        MODES = [('v196', False, None), ('v197', True, TUNE)]
        if ONLY in ('v196', 'v197'):
            MODES = [m for m in MODES if m[0] == ONLY]
        atacs = ['balanced', 'tikitaka', 'counter', 'direct']
        aforms = ['4-3-3', '4-4-2', '4-2-3-1', '3-5-2']
        ments = ['balanced', 'attack', 'defensive']
        for idx, seed in enumerate(seeds):
            for name, on, tune in MODES:
                COMB = "(a) => { (" + V97.SEED + ")(a.seed); return (" + BUILD + ")(a); }"
                pg.evaluate(COMB,
                            {'seed': seed,
                             'hform': '4-4-2', 'htac': 'balanced',
                             'aform': aforms[idx % len(aforms)], 'atac': atacs[idx % len(atacs)],
                             'hovr': 62, 'aovr': 62, 'ment': ments[idx % len(ments)]})
                # v197 — 모듈 상태가 한 판으로 완전히 초기화되지 않아 첫 판이 흔들린다(실측: 같은 시드 2판째부터 동일).
                # 같은 시드·같은 조건을 연달아 두 번 돌려 두 번째 판을 측정값으로 쓴다.
                out = None
                for _rep in range(2):
                    out = pg.evaluate(SIM, {'v197': on, 'tune': tune, 'seed': seed})
                r = out['r'] or {}
                v = out['v'] or {}
                rows.setdefault(name, []).append({'seed': seed, 'r': r, 'v': v, 'v7': out.get('v197') or {},
                                                  'd': out.get('d') or {}, 'v66': out.get('v66') or {},
                                                  'v183': out.get('v183') or {}})
                if idx == 0 and not r:
                    print('DBG', json.dumps(out.get('dbg'), ensure_ascii=False)[:400], flush=True)
            rr = rows[list(rows.keys())[-1]][-1]
            line = 'seed=%d' % seed
            for name in [m[0] for m in MODES]:
                x = rows[name][-1]
                sh = x['r'].get('shots') or {}
                line += ' | %s %d:%d shots %s/%s box %s/%s cross %s/%s cut %s/%s ent28 %s/%s decF %s' % (
                    name, x['r'].get('home', 0), x['r'].get('away', 0),
                    sh.get('home'), sh.get('away'),
                    (x['v'].get('boxShot') or {}).get('home'), (x['v'].get('boxShot') or {}).get('away'),
                    (x['v'].get('cross') or {}).get('home'), (x['v'].get('cross') or {}).get('away'),
                    (x['v'].get('cut') or {}).get('home'), (x['v'].get('cut') or {}).get('away'),
                    ((x.get('v7') or {}).get('ent28') or {}).get('home'), ((x.get('v7') or {}).get('ent28') or {}).get('away'),
                    (x['v'].get('dec') or {}).get('final'))
            print(line, flush=True)
        br.close()

    def side_vals(lst, side, fn):
        return [fn(x, side) for x in lst]

    print('\n===== A/B 요약 (%d경기) =====' % N, flush=True)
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
        box = [((x['v'].get('boxShot') or {}).get('home') or 0) + ((x['v'].get('boxShot') or {}).get('away') or 0) for x in lst]
        cross = [((x['v'].get('cross') or {}).get('home') or 0) + ((x['v'].get('cross') or {}).get('away') or 0) for x in lst]
        cut = [((x['v'].get('cut') or {}).get('home') or 0) + ((x['v'].get('cut') or {}).get('away') or 0) for x in lst]
        late = [((x['v'].get('late') or {}).get('home') or 0) + ((x['v'].get('late') or {}).get('away') or 0) for x in lst]
        air = [((x['d'].get('airCross') or {}).get('home') or 0) + ((x['d'].get('airCross') or {}).get('away') or 0) for x in lst]
        head = [((x['d'].get('finishShot') or {}).get('home') or 0) + ((x['d'].get('finishShot') or {}).get('away') or 0) for x in lst]
        decF = [(x['v'].get('dec') or {}).get('final') or 0 for x in lst]
        decB = [(x['v'].get('dec') or {}).get('box') or 0 for x in lst]
        drought = [max((x['v'].get('drought') or {}).get('home') or 0, (x['v'].get('drought') or {}).get('away') or 0) for x in lst]
        xg = [(x['r'].get('xg') or {}).get('home', 0) + (x['r'].get('xg') or {}).get('away', 0) for x in lst]
        box183 = [(x['v183'].get('box') or {}).get('crossAvg') or 0 for x in lst]
        clean = sum(1 for s in allsh if s == 0)
        s7_11 = sum(1 for s in allsh if 7 <= s <= 11)
        s_hi = sum(1 for s in allsh if s > 11)
        h_clean = sum(1 for s in hsh if s == 0)
        a_clean = sum(1 for s in ash if s == 0)
        summ[name] = {
            'matches': len(lst),
            'shots_team_avg': round(mean(allsh), 2),
            'shots_home_avg': round(mean(hsh), 2), 'shots_away_avg': round(mean(ash), 2),
            'shots_team_min': min(allsh) if allsh else 0, 'shots_team_max': max(allsh) if allsh else 0,
            'zero_shot_sides': clean, 'zero_home': h_clean, 'zero_away': a_clean,
            'team7_11': s7_11, 'team_over11': s_hi,
            'box_shot_avg': round(mean(box), 2),
            'cross_avg': round(mean(cross), 2), 'cut_avg': round(mean(cut), 2),
            'late_avg': round(mean(late), 2), 'air_avg': round(mean(air), 2), 'finish_avg': round(mean(head), 2),
            'dec_final_avg': round(mean(decF), 1), 'dec_box_avg': round(mean(decB), 1),
            'goals_avg': round(mean(goals), 2), 'goals_team_avg': round(mean(gf + ga), 2),
            'xg_avg': round(mean(xg), 2),
            'w/d/l': [wins, draws, losses], 'poss_avg': round(mean(poss), 1),
            'drought_max_avg': round(mean(drought), 1),
            'errors': len(errs)
        }
        v7s = [x.get('v7') or {} for x in lst]
        def _v7sum(path):
            out = []
            for v in v7s:
                cur = v
                for k in path:
                    cur = (cur or {}).get(k) if isinstance(cur, dict) else None
                out.append(cur or 0)
            return out
        e66 = _v7sum(['ent66', 'home']); e66a = _v7sum(['ent66', 'away'])
        e28 = _v7sum(['ent28', 'home']); e28a = _v7sum(['ent28', 'away'])
        ebx = _v7sum(['entBox', 'home']); ebxa = _v7sum(['entBox', 'away'])
        summ[name].update({
            'ent66_team_avg': round(mean(e66 + e66a), 2),
            'ent28_team_avg': round(mean(e28 + e28a), 2),
            'entBox_team_avg': round(mean(ebx + ebxa), 2),
            'ent28_min': min(e28 + e28a) if (e28 + e28a) else 0,
            'ent28_max': max(e28 + e28a) if (e28 + e28a) else 0,
            'ent28_sides_le1': sum(1 for x in e28 + e28a if x <= 1),
            'turn_own_avg': round(mean(_v7sum(['turn', 'home']) and [x[0] for x in _v7sum(['turn', 'home'])] or []) + 0, 2),
        })
        t_all = [[0, 0, 0]] * len(v7s)
        def _turn(z):
            out = []
            for v in v7s:
                th = ((v or {}).get('turn') or {}).get('home') or [0, 0, 0]
                ta = ((v or {}).get('turn') or {}).get('away') or [0, 0, 0]
                out.append((th[z] or 0) + (ta[z] or 0))
            return out
        summ[name].update({
            'turn_own': round(mean(_turn(0)), 1), 'turn_mid': round(mean(_turn(1)), 1), 'turn_final': round(mean(_turn(2)), 1),
            'team7_11_rate': round(s7_11 / len(allsh), 2) if allsh else 0,
            'v7_solo': [round(mean(_v7sum(['solo', 'home'])), 1), round(mean(_v7sum(['solo', 'away'])), 1)],
        })
        summ[name].pop('turn_own_avg', None)
        print(name, json.dumps(summ[name], ensure_ascii=False), flush=True)
    if errs:
        print('CONSOLE ERRORS', errs[:6], flush=True)
    with open(os.path.join(OUT, 'v197-sim.json'), 'w', encoding='utf-8') as f:
        json.dump({'n': N, 'tune': TUNE, 'summary': summ, 'modes': [m[0] for m in MODES],
                   'rows': [{'mode': name, 'seed': x['seed'],
                             'score': [x['r'].get('home'), x['r'].get('away')],
                             'shots': x['r'].get('shots'), 'v': x['v'], 'v7': x.get('v7') or {}}
                            for name in [m[0] for m in MODES] for x in rows.get(name, [])]},
                  f, ensure_ascii=False)
    return 0


if __name__ == '__main__':
    sys.exit(main())
