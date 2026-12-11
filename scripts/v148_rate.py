#!/usr/bin/env python3
"""v148 ④ 실측 — 경기 평점이 OVR·핵심 스탯을 반영하는가 (90분 풀엔진 · 844×390).

  python3 scripts/v148_rate.py --matches 12
  python3 scripts/v148_rate.py --matches 12 --tune '{"ovrK":0}'

측정 항목(경기마다 11명 홈):
  · 평점 평균 · 표준편차 · 최소/최대
  · OVR ↔ 평점 상관계수
  · 패스 성공률(pcP/pa) ↔ 평점 기여
  · MOM 이 최고 OVR 인 비율
v147 까지의 기준선: 표준편차 0.17 · OVR 상관 −0.13 (HANDOFF 기록).
"""
import os, sys, json, math, argparse, functools, http.server, socketserver, threading

os.environ.setdefault('PLAYWRIGHT_BROWSERS_PATH', '/workspace/.cache/ms-playwright')
os.environ.setdefault('LD_LIBRARY_PATH', '/workspace/.cache/syslibs/usr/lib/x86_64-linux-gnu')
from playwright.sync_api import sync_playwright  # noqa: E402

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PORT = int(os.environ.get('DS_PORT', '9497'))
VER = os.environ.get('VER', '148&b=172')
BASE = 'http://127.0.0.1:%d/' % PORT
Q = '?v=%s&notitle=1&noopening=1' % VER
SEED0 = int(os.environ.get('DS_SEED', '20261211'))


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
  DS.Match.start = function (c) { window.__cfg = c; return null; };
  /* 선수 하나를 목표 OVR 로 고정한다(스탯 재계산 포함) */
  window.__pin = function (p, want) {
    p.level = 0; p.pot = 100; p.awaken = 0; p.roleBonus = null; p.subB = {};
    p.fs = 0; p.ft = 0; p.fp = 0; p.subKey = null;
    p.height = 178; p.weight = 72; p.set = { pk: 5, fk: 5, ck: 5, jump: 5 };
    p.pic = 0; p.form = 0; p.cond = 95;
    let x = 6;
    for (let i = 0; i < 90; i++) {
      p.s = p.t = p.p = Math.min(10, Math.max(1, x));
      const r = DS.rawRating(p);
      if (r >= want) { break; }
      x += (want - r) / 7.0;
    }
    p.s = p.t = p.p = Math.min(10, Math.max(1, x));
    p.stats = DS.statSheet(p);
    return DS.ratingOf(p);
  };
  /* 슬롯별 목표 OVR — 한 팀 안에 55~90 이 섞이게 해 상관을 본다 */
  window.__squad = function (form, tag, targets) {
    const f = DS.FORMATIONS[form] || DS.FORMATIONS['4-4-2'];
    const LK = ['fight', 'crea', 'dev', 'calm'], TR = ['clutch', 'gale', 'artist', 'spirit'];
    return f.slots.map(function (sl, i) {
      const p = DS.makePlayer({ pos: sl.pos, id: tag + i, name: tag + i, rarity: 'dong' });
      p.lock = LK[i % LK.length]; p.trait = TR[i % TR.length]; p.foot = '오른발';
      p.tenure = 3; p.age = 26; p.number = i + 1;
      window.__pin(p, targets[i % targets.length]);
      return { player: p, pos: sl.pos, role: sl.role, x: sl.x, y: sl.y };
    });
  };
  return { ok: true, squad: S.squad.length };
}"""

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
    const cfg = JSON.parse(JSON.stringify(window.__tpl));
    const home = window.__squad(o.form || '4-4-2', 'H', o.targets);
    const away = window.__squad('4-4-2', 'A', [73, 73, 73, 73, 73, 73, 73, 73, 73, 73, 73]);
    cfg.lineup = home;
    cfg.bench = [];
    cfg.awayPlayers = away.map(function (x) { return x.player; });
    if (o.tune && DS.Match.qaV148) { DS.Match.qaV148(o.tune); }
    window.__origStart.call(DS.Match, cfg);
    out.run = DS.Match.qaRunTo(92, 900000);
    /* 90분 표시 직후에는 아직 추가시간 판정이 남아 있다 — 실제 판정 그대로 끝까지 돌린다(관리자 스킵) */
    out.skip = DS.Match.skipToEnd({});
    out.score = [DS.Match.homeScore, DS.Match.awayScore];
    out.v148 = DS.Match.v148();
    DS.Match.stop();
  } catch (e) { out.err = String(e); try { DS.Match.stop(); } catch (e2) {} }
  return out;
}"""


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--matches', type=int, default=12)
    ap.add_argument('--tune', default='')
    ap.add_argument('--targets', default='55,60,66,72,78,84,90,58,80,70,88')
    a = ap.parse_args()
    targets = [int(x) for x in a.targets.split(',') if x.strip()]
    tune = json.loads(a.tune) if a.tune else None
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
        print('template', cap, flush=True)
        pg.evaluate(ONE, {'seed': 4242, 'targets': targets, 'tune': tune})   # 예열(버림)
        for i in range(a.matches):
            r = pg.evaluate(ONE, {'seed': SEED0 + i * 97, 'targets': targets, 'tune': tune})
            r['i'] = i
            rows.append(r)
            v = r.get('v148') or {}
            print('  M%d %s  mean %s  sd %s  min %s max %s  corr %s  err %s' % (
                i, r.get('score'), v.get('mean'), v.get('sd'), v.get('min'), v.get('max'), v.get('corr'),
                (r.get('err') or '')[:80]), flush=True)
        br.close()

    ok = [r for r in rows if not r.get('err') and r.get('v148') and r['v148'].get('rate')]
    print('\n== 요약  %d/%d 경기 유효 ==' % (len(ok), len(rows)))
    if not ok:
        print('NO DATA', errs[:5])
        return
    def stats_of(r):
        v = r['v148']
        rt = [x['rating'] for x in v['rate'] if isinstance(x.get('rating'), (int, float))]
        pairs = [(x['ovr'], x['rating']) for x in v['rate']
                 if isinstance(x.get('ovr'), (int, float)) and isinstance(x.get('rating'), (int, float))]
        n = len(rt)
        m = sum(rt) / n
        sd = (sum((x - m) ** 2 for x in rt) / n) ** 0.5
        corr = None
        if len(pairs) >= 3:
            mx = sum(a for a, b in pairs) / len(pairs)
            my = sum(b for a, b in pairs) / len(pairs)
            sxy = sum((a - mx) * (b - my) for a, b in pairs)
            sx = sum((a - mx) ** 2 for a, b in pairs) ** 0.5
            sy = sum((b - my) ** 2 for a, b in pairs) ** 0.5
            corr = round(sxy / (sx * sy), 3) if sx and sy else None
        return {'mean': round(m, 3), 'sd': round(sd, 3), 'min': min(rt), 'max': max(rt), 'corr': corr}

    def avg(key):
        vals = [stats_of(r)[key] for r in ok if stats_of(r).get(key) is not None]
        return round(sum(vals) / len(vals), 3) if vals else None
    print('평점 평균 %s · 표준편차 %s · 최소 %s · 최대 %s · OVR 상관 %s · 팀OVR %s' % (
        avg('mean'), avg('sd'), avg('min'), avg('max'), avg('corr'), (ok[0]['v148'].get('teamOvr') if ok else None)))
    # OVR 상위 3명 vs 하위 3명 평균
    hi, lo, momHi, momN, accHi, accLo = [], [], 0, 0, [], []
    for r in ok:
        if not r['v148'].get('detail'):
            continue
        d = sorted(r['v148']['detail'], key=lambda x: x['ovr'], reverse=True)
        rt = {x['id']: x['rating'] for x in r['v148']['rate']}
        top = [rt.get(x['id']) for x in d[:3] if rt.get(x['id']) is not None]
        bot = [rt.get(x['id']) for x in d[-3:] if rt.get(x['id']) is not None]
        if top:
            hi.extend(top)
        if bot:
            lo.extend(bot)
        best = max(r['v148']['rate'], key=lambda x: x['rating'])
        momN += 1
        if d and best['id'] == d[0]['id']:
            momHi += 1
        for x in d:
            if x['pa'] >= 8:
                acc = x['pcP'] / x['pa']
                (accHi if acc >= 0.80 else accLo).append(rt.get(x['id'], 0))
    if hi and lo:
        print('OVR 상위3 평점 %s · 하위3 평점 %s' % (round(sum(hi) / len(hi), 2), round(sum(lo) / len(lo), 2)))
    print('MOM = 팀 최고 OVR 비율 %d/%d' % (momHi, momN))
    if accHi and accLo:
        print('패스 80%% 이상 평점 %s · 미만 평점 %s' % (round(sum(accHi) / len(accHi), 2), round(sum(accLo) / len(accLo), 2)))
    print('콘솔 오류', errs[:3])


if __name__ == '__main__':
    main()
