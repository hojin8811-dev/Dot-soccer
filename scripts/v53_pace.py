#!/usr/bin/env python3
"""v53 성장 페이스 — 등급별 완숙 곡선(동 26~27 · 은 25~26 · 금 24~25 · 레전드 22~23) 실측.

18세(및 16세) 유소년이 등급별 잠재 구간에서 몇 시즌 만에 잠재 상한 근처에 닿는지,
시즌별 OVR 이 어떤 곡선을 그리는지 38라운드 단위로 굴려 계측한다.

사용:
  python3 scripts/v53_pace.py                 # 현재 코드 값
  python3 scripts/v53_pace.py --share 0.15    # DS.LEVEL_SHARE 덮어쓰기
  python3 scripts/v53_pace.py --json out.json
"""
import json, os, subprocess, sys, time

os.environ.setdefault('PLAYWRIGHT_BROWSERS_PATH', '/workspace/.cache/ms-playwright')
os.environ['LD_LIBRARY_PATH'] = ('/workspace/.cache/syslibs/usr/lib/x86_64-linux-gnu:'
                                 '/workspace/.cache/syslibs/lib/x86_64-linux-gnu:'
                                 + os.environ.get('LD_LIBRARY_PATH', ''))
from playwright.sync_api import sync_playwright

ROOT = os.environ.get('ROOT', '/workspace/ds-v53')
CHROME = '/workspace/.cache/ms-playwright/chromium-1255/chrome-linux64/chrome'
PORT = int(os.environ.get('PORT') or (8400 + (os.getpid() % 300)))
URL = f'http://127.0.0.1:{PORT}/index.html?v=53&b=55'

JS = r"""
(args) => {
  if (args.share != null) { DS.LEVEL_SHARE = args.share; }
  if (args.fill != null) { DS.MATURE_FILL = args.fill; }
  if (args.exp != null) { var ek = args.exp; DS.expToNext = function (lv) { return Math.round((4700 + (lv || 0) * 2150) * ek); }; }
  if (args.lvbonus != null) { DS.LEVEL_BONUS_RATE = args.lvbonus; }
  var REPS = args.reps || 12, SEASONS = args.seasons || 12, ROUNDS = 38;
  var MGR = DS.managerOf('m01');
  function mk(pos, ovr, pot, rarity, age, youth) {
    var best = null, bd = 99;
    for (var v = 1; v <= 10; v += 0.02) {
      var p = DS.makePlayer({ pos: pos, s: v, t: v, p: v, rarity: rarity, age: age, trait: 'diligent', lock: 'fight' });
      var r = DS.ratingOf(p), d = Math.abs(r - ovr);
      if (d < bd) { bd = d; best = p; }
      if (r === ovr) { break; }
    }
    best.pot = pot;
    if (youth) { best.youth = true; best.originYouth = true; }
    best.age = age;
    return best;
  }
  function trainOnce(p, mgr, mode) {
    if (DS.atPotCap(p)) { return; }
    var e = DS.trainExpGain(p);
    if (e) { DS.addExp(p, e, mgr, mode); }
    var tm = DS.trainMultOf(p);
    var gain = { s: 1, t: 1 };
    if (tm > 1 && Math.random() < tm - 1) { gain.t += 1; }
    DS.applyGain(p, 's', gain.s * DS.TRAIN_GAIN_K);
    DS.applyGain(p, 't', gain.t * DS.TRAIN_GAIN_K);
  }
  function sim(spec, trainPerSeason) {
    var p = mk(spec.pos || 'CM', spec.ovr, spec.pot, spec.rarity, spec.age, true);
    var trainEvery = trainPerSeason > 0 ? Math.max(1, Math.round(ROUNDS / trainPerSeason)) : 0;
    var capSeason = null, capAge = null, cap95 = null, cap95Age = null;
    var end = [];
    for (var s = 1; s <= SEASONS; s++) {
      for (var r = 1; r <= ROUNDS; r++) {
        var academy = s <= (spec.academy || 0);
        if (academy) {
          var o1 = DS.matchExpGain(p, { rating: 6.05 + (Math.random() - 0.5) * 1.2, goals: 0, assists: 0, base: 70,
            kindMult: DS.RESERVE_KIND_MULT, mgr: MGR });
          DS.addExp(p, Math.max(1, Math.round(o1.exp * 1.15)), MGR, 'reserve');
          DS.devTick(p, { play: 0.92 });
        } else {
          var o2 = DS.matchExpGain(p, { rating: 6.6 + (Math.random() - 0.5) * 0.7,
            goals: Math.random() < 0.3 ? 1 : 0, assists: Math.random() < 0.2 ? 1 : 0,
            base: 70, kindMult: 1, mgr: MGR });
          DS.addExp(p, o2.exp, MGR, 'first');
          DS.devTick(p, { play: 1 });
        }
        var raw = DS.rawRating(p), pot = DS.potOf(p);
        if (capSeason === null && raw >= pot) { capSeason = s; capAge = p.age; }
        if (cap95 === null && raw >= pot - 2) { cap95 = s; cap95Age = p.age; }
        if (trainEvery && r % trainEvery === 0) { trainOnce(p, MGR, academy ? 'reserve' : 'first'); }
      }
      p.age = p.age + 1;
      end.push({ s: s, age: p.age, ovr: DS.ratingOf(p), lv: p.level });
    }
    return { rarity: spec.rarity, age0: spec.age, ovr0: spec.ovr, pot: spec.pot,
      capSeason: capSeason, capAge: capAge, cap95: cap95, cap95Age: cap95Age, end: end };
  }
  function avg(list) {
    var out = { rarity: list[0].rarity, age0: list[0].age0, ovr0: list[0].ovr0, pot: list[0].pot, caps: [], c95: [], ovr: [] };
    var i, j;
    for (i = 0; i < list.length; i++) {
      out.caps.push(list[i].capSeason === null ? 99 : list[i].capSeason);
      out.c95.push(list[i].cap95 === null ? 99 : list[i].cap95);
      for (j = 0; j < list[i].end.length; j++) {
        if (!out.ovr[j]) { out.ovr[j] = []; }
        out.ovr[j].push(list[i].end[j].ovr);
      }
    }
    function mean(a) { var t = 0, k; for (k = 0; k < a.length; k++) { t += a[k]; } return Math.round(t / a.length * 10) / 10; }
    var caps = out.caps.filter(function (x) { return x < 99; });
    var c95 = out.c95.filter(function (x) { return x < 99; });
    return {
      rarity: out.rarity, age0: out.age0, ovr0: out.ovr0, pot: out.pot,
      capSeason: caps.length ? mean(caps) : null, capAge: caps.length ? out.age0 + mean(caps) : null,
      cap95Season: c95.length ? mean(c95) : null, cap95Age: c95.length ? out.age0 + mean(c95) : null,
      capRate: Math.round(caps.length / out.caps.length * 100),
      curve: out.ovr.map(function (a) { return mean(a); })
    };
  }
  var specs = args.specs, res = [], k, r, trimmed;
  for (k = 0; k < specs.length; k++) {
    var rows = [];
    for (r = 0; r < REPS; r++) { rows.push(sim(specs[k], args.train || 0)); }
    res.push(avg(rows));
  }
  return res;
}
"""


def main():
    args = {'share': None, 'reps': 12, 'seasons': 12, 'train': 6, 'fill': None, 'lvbonus': None, 'exp': None}
    out_json = None
    av = sys.argv[1:]
    for i, a in enumerate(av):
        if a == '--share':
            args['share'] = float(av[i + 1])
        elif a == '--fill':
            args['fill'] = float(av[i + 1])
        elif a == '--exp':
            args['exp'] = float(av[i + 1])
        elif a == '--lvbonus':
            args['lvbonus'] = float(av[i + 1])
        elif a == '--reps':
            args['reps'] = int(av[i + 1])
        elif a == '--json':
            out_json = av[i + 1]
    args['specs'] = [
        {'rarity': 'dong', 'age': 18, 'ovr': 58, 'pot': 73, 'academy': 2},
        {'rarity': 'eun', 'age': 18, 'ovr': 58, 'pot': 80, 'academy': 2},
        {'rarity': 'geum', 'age': 18, 'ovr': 60, 'pot': 85, 'academy': 2},
        {'rarity': 'legend', 'age': 18, 'ovr': 62, 'pot': 91, 'academy': 2},
        {'rarity': 'dong', 'age': 16, 'ovr': 56, 'pot': 74, 'academy': 3},
        {'rarity': 'legend', 'age': 16, 'ovr': 58, 'pot': 90, 'academy': 2},
        {'rarity': 'dong', 'age': 22, 'ovr': 62, 'pot': 72, 'academy': 0},
        {'rarity': 'eun', 'age': 24, 'ovr': 70, 'pot': 80, 'academy': 0},
    ]
    srv = subprocess.Popen([sys.executable, '-m', 'http.server', str(PORT), '--bind', '127.0.0.1'], cwd=ROOT,
                           stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    time.sleep(1.0)
    try:
        with sync_playwright() as pw:
            br = pw.chromium.launch(executable_path=CHROME, args=['--no-sandbox'])
            pg = br.new_page(viewport={'width': 844, 'height': 390})
            errs = []
            pg.on('pageerror', lambda e: errs.append(str(e)))
            pg.goto(URL, wait_until='networkidle')
            time.sleep(0.6)
            res = pg.evaluate(JS, args)
            print('LEVEL_SHARE', pg.evaluate('() => DS.LEVEL_SHARE'), 'FILL', pg.evaluate('() => DS.MATURE_FILL'),
                  'LVB', pg.evaluate('() => DS.LEVEL_BONUS_RATE'))
            for r in res:
                print('%s %d세 %d/%d → 상한 %s시즌(만 %s세) · 95%% %s시즌(만 %s세) · 도달률 %d%%'
                      % (r['rarity'], r['age0'], r['ovr0'], r['pot'],
                         r['capSeason'], r['capAge'], r['cap95Season'], r['cap95Age'], r['capRate']))
                print('    시즌별 OVR', ' '.join(str(x) for x in r['curve']))
            if errs:
                print('PAGE ERRORS', errs[:3])
            if out_json:
                with open(out_json, 'w') as f:
                    json.dump({'share': pg.evaluate('() => DS.LEVEL_SHARE'), 'rows': res}, f, ensure_ascii=False, indent=1)
            br.close()
    finally:
        srv.terminate()


main()
