#!/usr/bin/env python3
"""v146 밸런스 대조 실측 v2 — 양 팀 OVR 73 통제 · 90분 풀엔진 · **같은 시드 = 같은 결과**.

  python3 scripts/v146_bal2.py --matches 30
  python3 scripts/v146_bal2.py --archetypes defend --matches 40 --v146 0
  python3 scripts/v146_bal2.py --mirror

v1(v146_bal.py)은 페이지 로드 뒤 raf 가 몇 프레임 도는지에 따라 결과가 달라져
같은 시드로도 표본이 흔들렸다. v2 는 **경기 cfg 템플릿을 한 번만 잡아 두고**,
한 evaluate 안에서 [시드 고정 → DS.Match.start → qaRunTo(92) → 계측 → stop] 을 끝낸다.
(raf 콜백은 evaluate 가 끝난 뒤에야 돌므로 경기 중간에 끼어들지 못한다)
"""
import os, sys, json, time, argparse, functools, http.server, socketserver, threading
import math as _math
from concurrent.futures import ThreadPoolExecutor

os.environ.setdefault('PLAYWRIGHT_BROWSERS_PATH', '/workspace/.cache/ms-playwright')
os.environ.setdefault('LD_LIBRARY_PATH', '/workspace/.cache/syslibs/usr/lib/x86_64-linux-gnu')
from playwright.sync_api import sync_playwright  # noqa: E402

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PORT = int(os.environ.get('DS_PORT', '9498'))
VER = os.environ.get('VER', '146&b=170')
BASE = 'http://127.0.0.1:%d/' % PORT
Q = '?v=%s&notitle=1&noopening=1' % VER
SEED0 = int(os.environ.get('DS_SEED', '20261211'))
OUT = os.environ.get('OUT', '/workspace/downloads/v146')

ARCHS = {
    'control': {'form': '4-4-2', 'style': 'balanced'},
    'attack': {'form': '4-3-3', 'style': 'gegenpress'},
    'defend': {'form': '5-3-2', 'style': 'counter'},
    'poss': {'form': '4-4-2', 'style': 'tikitaka'},
    'wing': {'form': '4-2-3-1', 'style': 'wingplay'},
}


class H(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a):
        pass


socketserver.TCPServer.allow_reuse_address = True
srv = socketserver.TCPServer(('127.0.0.1', PORT), functools.partial(H, directory=REPO))
threading.Thread(target=srv.serve_forever, daemon=True).start()

BOOT = """() => {
  window.__sd = 1;
  Math.random = function () {
    window.__sd = (window.__sd * 1103515245 + 12345) % 2147483648;
    return window.__sd / 2147483648;
  };
  localStorage.clear();
  DS.game.defaultState();
  const S = DS.game.state();
  S.tut = { done: true, step: 0, runs: 1 };
  try { S.secretary.tut.done = true; S.secretary.found = true; S.secretary.mgrPick = true; S.secretary.draft = true; } catch (e) {}
  if (DS.I18N && DS.I18N.setLang) { DS.I18N.setLang('ko'); }
  S.manager = 'm01';
  DS.managerOf('m01').tacticStyle = 'balanced';
  S.touch = { mentality: 'balanced', line: 'standard', pressing: 'normal', focus: 'balance' };
  if (DS.game.qa.doFormation) { DS.game.qa.doFormation('4-4-2'); }
  S.condition = 95;
  DS.game.save(); DS.game.renderAll(); DS.game.closeModal();
  const ts = document.getElementById('title-splash'); if (ts) { ts.style.display = 'none'; }
  const op = document.getElementById('opening'); if (op) { op.className = ''; op.style.display = 'none'; }
  window.__cfg = null;
  window.__origStart = DS.Match.start;
  /* startForm 이 만든 cfg 만 받고 **경기는 띄우지 않는다** — 계측 전에 엔진이 한 프레임이라도
     돌면 그 잔여 상태가 첫 측정 경기로 새어 결과가 흔들린다(누수). */
  DS.Match.start = function (c) { window.__cfg = c; return null; };
  window.__pin = function (p) {
    p.level = 0; p.pot = 100; p.awaken = 0; p.roleBonus = null; p.subB = {};
    p.fs = 0; p.ft = 0; p.fp = 0; p.subKey = null;
    p.height = 178; p.weight = 72; p.set = { pk: 5, fk: 5, ck: 5, jump: 5 };
    p.pic = 0; p.form = 0; p.cond = 95;
    let x = 7;
    for (let i = 0; i < 60; i++) {
      p.s = p.t = p.p = x;
      const r = DS.rawRating(p);
      if (r === 73) { break; }
      x += (73 - r) / 7.2;
    }
    p.s = p.t = p.p = Math.min(10, Math.max(1, x));
    p.stats = DS.statSheet(p);
    return DS.ratingOf(p);
  };
  window.__squad = function (form, tag) {
    const f = DS.FORMATIONS[form] || DS.FORMATIONS['4-4-2'];
    const LK = ['fight', 'crea', 'dev', 'calm'], TR = ['clutch', 'gale', 'artist', 'spirit'];
    return f.slots.map(function (sl, i) {
      const p = DS.makePlayer({ pos: sl.pos, id: tag + i, name: tag + i, rarity: 'dong' });
      p.lock = LK[i % LK.length]; p.trait = TR[i % TR.length]; p.foot = '오른발';
      p.tenure = 3; p.age = 26; p.number = i + 1;
      window.__pin(p);
      return { player: p, pos: sl.pos, role: sl.role, x: sl.x, y: sl.y };
    });
  };
  return { ok: true, squad: S.squad.length };
}"""

# 템플릿 cfg 확보 — 한 번만 실제 경기를 띄워 cfg 를 복제해 둔다
CAPTURE = """() => {
  const S = DS.game.state();
  S.formation = '4-4-2';
  DS.managerOf('m01').tacticStyle = 'balanced';
  window.__cfg = null;
  DS.game.qa.startForm('4-4-2', 'league');
  return { armed: true };
}"""

CAPTURE2 = """() => {
  const c = window.__cfg;
  if (!c) { return { err: 'no cfg' }; }
  window.__tpl = JSON.parse(JSON.stringify({
    homeName: c.homeName, awayName: c.awayName, homeShort: c.homeShort, awayShort: c.awayShort,
    homeKit: c.homeKit, awayKit: c.awayKit, homeEmblem: c.homeEmblem, awayEmblem: c.awayEmblem,
    homeFormation: '4-4-2', awayFormation: '4-4-2',
    homeTacticStyle: 'balanced', awayTacticStyle: 'balanced',
    homeAxes: null, awayAxes: null,
    tactics: 'balanced', condition: 95, roles: c.roles, deck: [],
    cardQuota: { uses: 6, gap: 14, rarity: 'legend' },
    mgrLine: null, managerFx: null, managerTune: null, managerSync: null,
    kind: 'league', v100: { big: false }, tips: false,
    ctac: { line: 50, press: 50, wide: 50 },
    lockerSyn: null, lockCounts: {},
    morale: 66, formMult: 1, homePower: 73, awayPower: 73,
    v42: {}, v44: { baseMomentum: 0, mission: false, rival: false },
    secretary: c.secretary, v107: c.v107, v109: null
  }));
  return { ok: true, keys: Object.keys(window.__tpl).length };
}"""

ONE = """(o) => {
  const out = { err: null };
  try {
    window.__sd = (1234567 + o.seed * 7919) >>> 0;
    out.sd0 = window.__sd;
    const cfg = JSON.parse(JSON.stringify(window.__tpl));
    const home = window.__squad(o.form, 'H');
    const away = window.__squad(o.awayForm || '4-4-2', 'A');
    cfg.lineup = home;
    cfg.bench = [];
    cfg.awayPlayers = away.map(function (x) { return x.player; });
    cfg.homeFormation = o.form;
    cfg.awayFormation = o.awayForm || '4-4-2';
    cfg.homeTacticStyle = o.style;
    cfg.awayTacticStyle = o.awayStyle || 'balanced';
    window.__origStart.call(DS.Match, cfg);
    if (DS.Match.qaV146) { DS.Match.qaV146(o.v146 == null ? 1 : o.v146); }
    if (o.tune && DS.Match.qaV146Tune) { DS.Match.qaV146Tune(o.tune); }
    out.sd1 = window.__sd;
    const cv = document.getElementById('m-pitch');
    out.canvas = cv ? [cv.width, cv.height, cv.clientWidth, cv.clientHeight] : null;
    out.view = (function () { try { return DS.Match.viewState(); } catch (e) { return null; } })();
    out.run = DS.Match.qaRunTo(92, 900000);
    out.sd2 = window.__sd;
    const h = DS.Match.v21().hud;
    out.score = [DS.Match.homeScore, DS.Match.awayScore];
    out.pos = h.poss; out.xg = h.xg; out.shots = h.shots; out.onT = h.onTarget;
    const v49 = DS.Match.v49();
    out.overlap = [v49.overlap.home, v49.overlap.away];
    out.overlap19 = [v49.overlap.home, v49.overlap.away];
    const v35 = DS.Match.v35();
    out.cross = [v35.cross.home, v35.cross.away];
    out.cutback = [v35.cutback.home, v35.cutback.away];
    out.flank = [v35.flankEntry.home, v35.flankEntry.away];
    const v54 = DS.Match.v54();
    out.shot = v54.shot; out.boxShot = v54.boxShot;
    const v146 = DS.Match.v146();
    out.v146 = { low: v146.low, wing: v146.wing, atk: v146.atk, lowFrames: v146.lowFrames,
      overlap: v146.overlap, crossFin: v146.crossFin, lowShot: v146.lowShot };
    const v48 = DS.Match.v48();
    out.airCross = [v48.airCross.home, v48.airCross.away];
    out.airLand = [v48.airLand.home, v48.airLand.away];
    out.finish = v48.finish;
    out.pen = [v48.penetrate, v48.penetrateTry];
    const v19 = DS.Match.v19();
    out.cut19 = v19.cutback; out.cont19 = v19.contest; out.clear19 = v19.clearances; out.second19 = v19.secondBalls;
    const v82 = DS.Match.v82();
    out.ov82 = v82.overlap; out.blk82 = v82.blockShot; out.sp = v82.sp; out.press3 = v82.giveGo;
    DS.Match.stop();
  } catch (e) { out.err = String(e); try { DS.Match.stop(); } catch (e2) {} }
  return out;
}"""

MET = dict(score='score', pos='pos', xg='xg', shots='shots', overlap='overlap', cross='cross',
           cutback='cutback', flank='flank', shot='shot', boxShot='boxShot', ov82='ov82')


def run_arch(name, n, mirror, errs_by_page, v146=1, tune=None):
    a = ARCHS[name]
    away_form = a['form'] if mirror else '4-4-2'
    away_style = a['style'] if mirror else 'balanced'
    rows, errs = [], []
    with sync_playwright() as pw:
        br = pw.chromium.launch(args=['--no-sandbox', '--disable-dev-shm-usage', '--disable-gpu'])
        pg = br.new_page(viewport={'width': 844, 'height': 390})
        pg.on('console', lambda m: errs.append(m.text) if m.type == 'error' else None)
        pg.on('pageerror', lambda e: errs.append(str(e)))
        pg.goto(BASE + 'index.html' + Q, wait_until='load')
        pg.wait_for_timeout(1400)
        pg.evaluate(BOOT)
        pg.evaluate(CAPTURE)
        pg.wait_for_timeout(400)
        cap = pg.evaluate(CAPTURE2)
        if cap.get('err'):
            print('  [%s] 템플릿 실패 %s' % (name, cap), flush=True)
            return name, [{'err': cap['err']}]
        # 예열 1경기(버림) — 엔진 첫 start 가 캐시를 채우는 구간을 모든 표본이 똑같이 겪는다
        if os.environ.get('DS_WARM', '1') == '1':
            pg.evaluate(ONE, {'form': a['form'], 'style': a['style'], 'awayForm': away_form,
                              'awayStyle': away_style, 'seed': 4242, 'v146': v146, 'tune': tune})
        for i in range(n):
            seed = SEED0 + i * 97
            r = pg.evaluate(ONE, {'form': a['form'], 'style': a['style'], 'awayForm': away_form,
                                  'awayStyle': away_style, 'seed': seed, 'v146': v146, 'tune': tune})
            r['i'] = i
            r['seed'] = seed
            rows.append(r)
            print('  [%s] M%d %s  %s:%s  점유 %s  xG %s  슛 %s  오버 %s  크로스 %s' % (
                name, i, (r.get('run') or {}).get('min'), (r.get('score') or ['?', '?'])[0],
                (r.get('score') or ['?', '?'])[1], r.get('pos'), r.get('xg'), r.get('shots'),
                r.get('overlap'), r.get('cross')), flush=True)
        errs_by_page[name] = errs
        br.close()
    return name, rows


def run_interleaved(names, n, mirror, errs_by_page, v146=1, tune=None, seed_off=0, pages=1):
    """페이지마다 성향들을 **같은 시드로 번갈아** 돌린다 — 페이지/세션 상태 편향을 상쇄.
    여러 페이지에 나눠 담아(각 페이지 = 같은 시드 묶음) 페이지 고유 편향까지 평균낸다."""
    rows = {nm: [] for nm in names}
    alerr = []
    per = max(1, int(_math.ceil(n / max(1, pages))))
    with sync_playwright() as pw:
        br = pw.chromium.launch(args=['--no-sandbox', '--disable-dev-shm-usage', '--disable-gpu'])
        done = 0
        for pi in range(pages):
            pg = br.new_page(viewport={'width': 844, 'height': 390})
            pg.on('console', lambda m: alerr.append(m.text) if m.type == 'error' else None)
            pg.on('pageerror', lambda e: alerr.append(str(e)))
            pg.goto(BASE + 'index.html' + Q, wait_until='load')
            pg.wait_for_timeout(1300)
            pg.evaluate(BOOT)
            pg.evaluate(CAPTURE)
            pg.wait_for_timeout(250)
            cap = pg.evaluate(CAPTURE2)
            if cap.get('err'):
                alerr.append('template: %s' % cap['err'])
                pg.close()
                continue
            if os.environ.get('DS_WARM', '1') == '1':
                a0 = ARCHS[names[0]]
                pg.evaluate(ONE, {'form': a0['form'], 'style': a0['style'], 'awayForm': '4-4-2',
                                  'awayStyle': 'balanced', 'seed': 4242, 'v146': v146, 'tune': tune})
            for i in range(per):
                if done >= n:
                    break
                seed = SEED0 + (seed_off + done) * 97
                for nm in names:
                    a = ARCHS[nm]
                    af = a['form'] if mirror else '4-4-2'
                    ast = a['style'] if mirror else 'balanced'
                    r = pg.evaluate(ONE, {'form': a['form'], 'style': a['style'], 'awayForm': af,
                                          'awayStyle': ast, 'seed': seed, 'v146': v146, 'tune': tune})
                    r['i'] = done
                    r['seed'] = seed
                    r['page'] = pi
                    rows[nm].append(r)
                print('  p%d seed %d  ' % (pi, seed) + '  '.join('%s %s' % (nm, (rows[nm][-1].get('score') or '?')) for nm in names), flush=True)
                done += 1
            pg.close()
            if os.environ.get('DS_PARTIAL'):
                with open(os.environ['DS_PARTIAL'], 'w', encoding='utf-8') as f:
                    json.dump({'rows': rows, 'done': done}, f, ensure_ascii=False)
        errs_by_page['all'] = alerr
        br.close()
    return rows, errs_by_page


def summ(name, rows):
    ok = [r for r in rows if not r.get('err') and r.get('score')]
    n = len(ok)
    if not n:
        return None
    def m(key, idx=None):
        vals = []
        for r in ok:
            v = r.get(key)
            if idx is None:
                if isinstance(v, (int, float)):
                    vals.append(v)
            elif isinstance(v, list) and len(v) > idx and isinstance(v[idx], (int, float)):
                vals.append(v[idx])
        return round(sum(vals) / len(vals), 2) if vals else None
    gf = sum(r['score'][0] for r in ok)
    ga = sum(r['score'][1] for r in ok)
    w = sum(1 for r in ok if r['score'][0] > r['score'][1])
    d = sum(1 for r in ok if r['score'][0] == r['score'][1])
    l = sum(1 for r in ok if r['score'][0] < r['score'][1])
    return {
        'arch': name, 'n': n, 'w': w, 'd': d, 'l': l,
        'gf': round(gf / n, 2), 'ga': round(ga / n, 2), 'tg': round((gf + ga) / n, 2),
        'poss': m('pos', 0), 'xg': m('xg', 0), 'xga': m('xg', 1),
        'shots': m('shots', 0), 'shotsA': m('shots', 1),
        'shotTry': m('shot', 0), 'shotTryA': m('shot', 1),
        'box': m('boxShot', 0), 'boxA': m('boxShot', 1),
        'overlap': m('overlap', 0), 'ov82': m('ov82', 0),
        'cross': m('cross', 0), 'cutback': m('cutback', 0), 'flank': m('flank', 0),
        'bad': len(rows) - n,
    }


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--matches', type=int, default=30)
    ap.add_argument('--workers', type=int, default=2)
    ap.add_argument('--archetypes', default='control,attack,defend,poss,wing')
    ap.add_argument('--mirror', action='store_true')
    ap.add_argument('--out', default='')
    ap.add_argument('--v146', type=int, default=1)
    ap.add_argument('--tune', default='')
    ap.add_argument('--interleave', type=int, default=1)
    ap.add_argument('--seedoff', type=int, default=0)
    ap.add_argument('--pages', type=int, default=1)
    a = ap.parse_args()
    names = [x for x in a.archetypes.split(',') if x]
    tag = ('mirror' if a.mirror else 'vs442') + ('' if a.v146 else '_v146off')
    t0 = time.time()
    results, errs = {}, {}
    tune = json.loads(a.tune) if a.tune else None
    if a.interleave:
        results, errs = run_interleaved(names, a.matches, a.mirror, errs, a.v146, tune, a.seedoff, a.pages)
    else:
        with ThreadPoolExecutor(max_workers=a.workers) as ex:
            futs = [ex.submit(run_arch, nm, a.matches, a.mirror, errs, a.v146, tune) for nm in names]
            for f in futs:
                nm, rows = f.result()
                results[nm] = rows
    table = [summ(nm, results[nm]) for nm in names]
    print('\n===== v146 대조표 v2 (%s · %d경기씩 · 양 팀 OVR 73) =====' % (tag, a.matches))
    print('%-9s %2s %6s %6s %6s %6s %6s %6s %6s %6s %6s %6s %6s %6s' % (
        '성향', 'N', '득점', '실점', '점유', 'xG', 'xGA', '슛', '슛A', '박스', '박스A', 'v49오버', '크로스', '측면'))
    for s in table:
        if not s:
            continue
        print('%-9s %2d %6s %6s %6s %6s %6s %6s %6s %6s %6s %6s %6s %6s' % (
            s['arch'], s['n'], s['gf'], s['ga'], s['poss'], s['xg'], s['xga'], s['shots'],
            s['shotsA'], s['box'], s['boxA'], s['overlap'], s['cross'], s['flank']))
    print('elapsed %.1fs' % (time.time() - t0))
    for nm, e in errs.items():
        if e:
            print('콘솔 오류 [%s] %d %s' % (nm, len(e), e[:3]))
    out = a.out or os.path.join(OUT, 'bal2_%s.json' % tag)
    os.makedirs(os.path.dirname(out), exist_ok=True)
    with open(out, 'w', encoding='utf-8') as f:
        json.dump({'tag': tag, 'matches': a.matches, 'seed0': SEED0, 'ver': VER,
                   'summary': table, 'rows': results, 'errs': errs}, f, ensure_ascii=False, indent=1)
    print('saved', out)


if __name__ == '__main__':
    main()
