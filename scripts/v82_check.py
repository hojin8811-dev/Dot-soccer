#!/usr/bin/env python3
"""꼬마일레븐 FC v82 검수 — 진짜 축구 AI(템포 3단계 · 포지션 앵커링 · 순환 패스 · 원투/오버래핑 · 세컨볼/블록 · 세트피스 대형).

사용:
  python3 scripts/v82_check.py ver       # 버전 문자열(HANDOFF·README·sw·index·manifest)
  python3 scripts/v82_check.py tempo     # 템포 3단계: 판단 간격·패스 페이스·스프린트 비율 + 스샷
  python3 scripts/v82_check.py anchor    # 앵커링 A/B(테더 OFF vs ON): 앵커 반경 밖 추적 목표 비율
  python3 scripts/v82_check.py circ      # 순환 패스·반대 전환 빈도 · 첫 터치 호흡
  python3 scripts/v82_check.py link      # 원투(주고 뛰기) · 풀백 오버래핑 + 스샷
  python3 scripts/v82_check.py block     # 슈팅 블록 → 세컨볼 공방 + 스샷
  python3 scripts/v82_check.py set       # 코너·프리킥 박스 대형 인원 + 스샷
  python3 scripts/v82_check.py regress   # v81 수비 블록·v75 질서·90분 완주
  python3 scripts/v82_check.py bal       # 62v62 골 밸런스
  python3 scripts/v82_check.py run       # 90분 완주 · 오류 0
  python3 scripts/v82_check.py live      # 배포 후 라이브 md5·API
"""
import os, sys, json, re, time, subprocess, hashlib
os.environ.setdefault('PLAYWRIGHT_BROWSERS_PATH', '/workspace/.cache/ms-playwright')
os.environ['LD_LIBRARY_PATH'] = '/workspace/.cache/syslibs/usr/lib/x86_64-linux-gnu:/workspace/tmp/libroot/usr/lib/x86_64-linux-gnu'
from playwright.sync_api import sync_playwright  # noqa: E402

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PORT = int(os.environ.get('PORT', '8885'))
MODES = sys.argv[1:] or ['ver', 'tempo', 'anchor', 'circ', 'link', 'block', 'set', 'regress', 'run']
LIVE = 'live' in MODES
SHOT = os.path.join(REPO, 'preview/v82')
os.makedirs(SHOT, exist_ok=True)
Q = '?v=82&b=85'
BASE = 'https://hojin8811-dev.github.io/Dot-soccer/' if LIVE else 'http://127.0.0.1:%d/' % PORT
RES, ERRS = [], []


def chk(ok, msg, extra=''):
    RES.append((bool(ok), msg, str(extra)))
    print(('PASS ' if ok else 'FAIL ') + msg + (('  [' + str(extra)[:300] + ']') if extra != '' else ''), flush=True)


def md5(rel):
    return hashlib.md5(open(os.path.join(REPO, rel), 'rb').read()).hexdigest()


def hook(pg):
    pg.on('console', lambda m: ERRS.append('console: ' + m.text[:200]) if m.type == 'error' else None)
    pg.on('pageerror', lambda e: ERRS.append('pageerror: ' + str(e)[:240]))
    pg.on('response', lambda r: ERRS.append('http%d %s' % (r.status, r.url)) if r.status >= 400 else None)


BUILD = r"""
(a) => {
  const hf = DS.FORMATIONS[a.hform] || DS.FORMATIONS['4-4-2'];
  const af = DS.FORMATIONS[a.aform] || DS.FORMATIONS['4-4-2'];
  function mkExact(pos, idx, tag, ovr) {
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
    home.push({ player: mkExact(s.pos, i, 'H', a.hovr), role: s.role, pos: s.pos, x: s.x, y: s.y });
    awayP.push(mkExact(t.pos, i, 'A', a.aovr));
  }
  window.__B = {
    homeName: 'H', awayName: 'A', homeShort: 'H', awayShort: 'A',
    homeKit: '#2f8dff', awayKit: '#ff4b4b', homeEmblem: 1, awayEmblem: 2,
    lineup: home, bench: [], homeFormation: a.hform, awayPlayers: awayP, awayFormation: a.aform,
    homeTacticStyle: a.htac, awayTacticStyle: a.atac, homePower: a.hovr, awayPower: a.aovr,
    tactics: 'balanced', condition: 80, morale: 66,
    ctac: { line: 50, press: 50, wide: 50 }, deck: [], managerFx: {}, roles: {}, kind: 'league'
  };
  return true;
}
"""

SEED = r"""
(seed) => { let a = seed | 0;
  Math.random = function () { a |= 0; a = a + 0x6D2B79F5 | 0;
    let t = Math.imul(a ^ a >>> 15, 1 | a); t = t + Math.imul(t ^ t >>> 7, 61 | t) ^ t;
    return ((t ^ t >>> 14) >>> 0) / 4294967296; };
  return true; }
"""

SIM = r"""
(a) => {
  const M = DS.Match;
  if (M.running) { M.stop(); }
  M.start(Object.assign({}, window.__B));
  M.speed = 3;
  M.qaV82Fix(!!a.fix);
  M.qaV82Tune(a.tune || {});
  M.qaV82(false); M.qaV82(true);
  M.qaV81(true);
  M.qaV75(false); M.qaV75(true);
  const r = M.qaSim({ maxMin: 100 });
  if (!r) { return null; }
  r.out = M.qaV82Out();
  r.v75 = M.qaV75Out();
  r.v = M.v82();
  return r;
}
"""


def hideover(pg):
    """QA 스크린샷용 — 미션 카드·컷인·오버레이가 화면을 덮지 않게 숨긴다(게임 상태는 그대로)."""
    pg.evaluate("""() => { ['.m-mission', '.m-cutin', '.m-wcut', '#m-overlay', '#m-cutin', '#m-wcut']
        .forEach(function (sel) { var e = document.querySelector(sel); if (e) { e.style.setProperty('display', 'none', 'important'); } }); }""")


def boot(pg):
    pg.goto(BASE + Q + '&notitle=1', wait_until='load')
    pg.wait_for_timeout(1500 if not LIVE else 2800)
    pg.evaluate("""() => { localStorage.clear(); DS.game.defaultState();
        const S = DS.game.state(); S.tut = {done:true, step:0, runs:1};
        DS.game.save(); DS.game.renderAll(); DS.game.closeModal(); }""")
    pg.wait_for_timeout(300)


def kickoff(pg):
    if pg.evaluate("() => !DS.Match.running"):
        pg.evaluate("() => document.querySelector('[data-act=\\\"kickoff\\\"]').click()")
        pg.wait_for_timeout(2400)


def setup(pg, hform='4-4-2', aform='4-3-3', hovr=62, aovr=62, seed=4242):
    pg.evaluate(SEED, seed)
    pg.evaluate(BUILD, {'hform': hform, 'htac': 'balanced', 'aform': aform, 'atac': 'balanced',
                        'hovr': hovr, 'aovr': aovr})


# ─────────────────────────── ver ───────────────────────────
def check_ver():
    print('\n== ver: 버전 문자열 ==', flush=True)
    ih = open(os.path.join(REPO, 'index.html'), encoding='utf-8').read()
    sw = open(os.path.join(REPO, 'sw.js'), encoding='utf-8').read()
    mf = open(os.path.join(REPO, 'manifest.webmanifest'), encoding='utf-8').read()
    rd = open(os.path.join(REPO, 'README.md'), encoding='utf-8').read()
    hd = open(os.path.join(REPO, 'HANDOFF.md'), encoding='utf-8').read()
    chk(ih.count('v=82&b=85') >= 10, 'index.html 캐시 버스터 v=82&b=85', ih.count('v=82&b=85'))
    chk('v=81&b=84' not in ih and 'v=81&b=84' not in sw and 'v=81&b=84' not in mf, 'v=81&b=84 잔재 0',
        (ih.count('v=81&b=84'), sw.count('v=81&b=84'), mf.count('v=81&b=84')))
    chk('dot-soccer-v82' in sw, 'sw 캐시 이름 v82', re.findall(r'dot-soccer-v[\w-]+', sw)[:1])
    chk('index.html?v=82&b=85' in mf, 'manifest start_url v82', re.findall(r'index\.html\?[^"]+', mf)[:1])
    chk('v82' in ih and ('템포' in ih or 'AI' in ih), 'index.html 제목·설명 v82(진짜 축구 AI)', 'v82' in ih)
    chk('v82' in hd[:1200], 'HANDOFF 상단 기준 v82', hd.split('\n')[1][:90])
    chk('v82' in rd[:2500], 'README 최신 항목 v82', rd[:160].replace('\n', ' ')[:90])
    src = open(os.path.join(REPO, 'js/match.js'), encoding='utf-8').read()
    for k in ['var V82', 'v82TempoOf', 'v82AnchorR', 'v82BlockCandidate', 'v82SnapSetpiece', 'M.qaV82']:
        chk(k in src, 'match.js v82 구현: ' + k, src.count(k))


# ─────────────────────────── tempo ───────────────────────────
def check_tempo(pg):
    print('\n== tempo: 경기 템포 3단계 ==', flush=True)
    kickoff(pg)
    setup(pg)
    r = pg.evaluate(SIM, {'fix': 1})
    o = r['out']
    print('  zone frames %s/%s/%s  dec %s/%s/%s  pace %s/%s/%s  sprint%% %s/%s/%s' % (
        o['zone_build'], o['zone_mid'], o['zone_final'], o['dec_build'], o['dec_mid'], o['dec_final'],
        o['passPace_build'], o['passPace_mid'], o['passPace_final'],
        o['sprintPct_build'], o['sprintPct_mid'], o['sprintPct_final']), flush=True)
    chk(o['cfg']['build'] == 0.9 and o['cfg']['mid'] == 1.17 and o['cfg']['final'] == 1.46,
        '① 템포 상수 0.90 / 1.17 / 1.46', o['cfg'])
    for z in ('build', 'mid', 'final'):
        chk(o['zone_' + z] > 400, '② %s 단계가 실제로 존재(프레임 400+)' % z, o['zone_' + z])
    # 판단 빈도: 프레임 1000당 결정 수
    d1 = o['dec_build'] / max(1, o['zone_build']) * 1000
    d3 = o['dec_final'] / max(1, o['zone_final']) * 1000
    chk(d3 > d1 * 1.25, '③ 파이널 서드 판단이 빌드업보다 1.25배 이상 빠르다',
        'build %.1f/1000f → final %.1f/1000f' % (d1, d3))
    chk(o['passPace_final'] > o['passPace_build'] * 1.08, '④ 패스 페이스(속도/거리) 파이널 > 빌드업 +8%',
        '%s → %s' % (o['passPace_build'], o['passPace_final']))
    chk(o['sprintPct_final'] > o['sprintPct_build'] + 5, '⑤ 파이널 서드 스프린트 비율이 빌드업보다 높다',
        '%s%% → %s%%' % (o['sprintPct_build'], o['sprintPct_final']))
    chk(r['v']['home']['tempo'] in (0.9, 1.17, 1.46) or r['v']['away']['tempo'] in (0.9, 1.17, 1.46),
        '⑥ M.v82 템포 스냅샷', (r['v']['home']['tempo'], r['v']['away']['tempo']))
    # 스샷: 빌드업 / 파이널 서드 장면
    pg.evaluate("""() => { const M = DS.Match; M.qaPause(true); M.qaHoldBall('home', 50, 96); M.qaStep(30); }""")
    pg.wait_for_timeout(400); hideover(pg)
    pg.screenshot(path=os.path.join(SHOT, 'v82-tempo-build.png'))
    pg.evaluate("""() => { const M = DS.Match; M.qaHoldBall('home', 50, 26); M.qaStep(30); }""")
    pg.wait_for_timeout(400); hideover(pg)
    pg.screenshot(path=os.path.join(SHOT, 'v82-tempo-final.png'))
    print('  SHOT preview/v82/v82-tempo-build.png · v82-tempo-final.png', flush=True)


# ─────────────────────────── anchor ───────────────────────────
def check_anchor(pg):
    print('\n== anchor: 포지션 앵커링 A/B ==', flush=True)
    kickoff(pg)
    rows = {}
    for name, tune in [('off', {'tether': 0, 'spring': 0}), ('on', {'tether': 1, 'spring': 1})]:
        agg = []
        for i in range(3):
            setup(pg, seed=5200 + i * 17)
            r = pg.evaluate(SIM, {'fix': 1, 'tune': tune})
            o = r['out']
            agg.append((o['chaseTgtOverPct'] or 0, o['chaseOverPct'] or 0, o['chaseOverMean'] or 0, o['tetherN']))
        n = len(agg)
        rows[name] = {k: round(sum(x[j] for x in agg) / n, 1) for j, k in enumerate(['tgt', 'pos', 'mean', 'tether'])}
        print('  anchor-%s  목표가 반경밖 %s%% · 위치 반경밖 %s%% · 초과 %s · 테더 %s' % (
            name, rows[name]['tgt'], rows[name]['pos'], rows[name]['mean'], rows[name]['tether']), flush=True)
    chk(rows['off']['tgt'] > 12, '① 테더 OFF에서는 공을 쫓는 목표가 앵커 반경 밖으로 나간다(12%+)', rows['off']['tgt'])
    chk(rows['on']['tgt'] <= 6, '② 테더 ON이면 추적 목표가 앵커 반경 안으로 묶인다(6% 이하)', rows['on']['tgt'])
    chk(rows['on']['tgt'] < rows['off']['tgt'] * 0.5, '③ A/B 차이 50% 이상 감소', '%s%% → %s%%' % (rows['off']['tgt'], rows['on']['tgt']))
    chk(rows['on']['tether'] > 100, '④ 테더가 실제로 발동(프레임 100+)', rows['on']['tether'])
    chk(rows['on']['pos'] <= rows['off']['pos'], '⑤ 앵커에서 벗어난 위치 비율도 악화되지 않는다',
        '%s%% → %s%%' % (rows['off']['pos'], rows['on']['pos']))
    # v81 수비 복귀가 살아 있는지 — 추적 목표 화면
    pg.evaluate("""() => { const M = DS.Match; M.qaPause(true); M.qaHoldBall('away', 50, 92); M.qaStep(90); M.setView('full'); M.qaStep(1); }""")
    pg.wait_for_timeout(400); hideover(pg)
    pg.screenshot(path=os.path.join(SHOT, 'v82-anchor-full.png'))
    print('  SHOT preview/v82/v82-anchor-full.png', flush=True)


# ─────────────────────────── circ ───────────────────────────
def check_circ(pg):
    print('\n== circ: 순환 패스 · 반대 전환 · 첫 터치 호흡 ==', flush=True)
    kickoff(pg)
    tot = {'circ': 0, 'flat': 0, 'sw': 0, 'blocked': 0, 'trap': 0, 'trapLong': 0, 'n': 0}
    for i in range(3):
        setup(pg, seed=6300 + i * 11)
        r = pg.evaluate(SIM, {'fix': 1})
        o = r['out']
        tot['circ'] += o['circ']; tot['flat'] += o['circFlat']; tot['sw'] += o['sw']
        tot['blocked'] += o['fwdBlocked']; tot['trap'] += o['trapMean'] or 0
        tot['trapLong'] += o['trapLong']; tot['n'] += 1
        print('  #%d 순환(백) %d · 횡 %d · 전환 %d · 전방막힘 %d | 첫터치 %s초(long %d)' % (
            i, o['circ'], o['circFlat'], o['sw'], o['fwdBlocked'], o['trapMean'], o['trapLong']), flush=True)
    n = tot['n']
    chk(tot['sw'] / n >= 8, '① 반대 전환 패스가 경기당 8회 이상', round(tot['sw'] / n, 1))
    chk(tot['circ'] + tot['flat'] >= 3 * n, '② 앞이 막혔을 때 순환(백·횡) 패스가 경기당 3회 이상',
        round((tot['circ'] + tot['flat']) / n, 1))
    chk(tot['blocked'] / n >= 3, '③ 전방이 막힌 상황 자체가 실제로 발생(경기당 3회+)', round(tot['blocked'] / n, 1))
    chk(0.06 <= tot['trap'] / n <= 0.20, '④ 첫 터치 호흡 0.06~0.20초(v83: 멈칫 없이 짧게)', round(tot['trap'] / n, 3))
    chk(tot['trapLong'] / n >= 10, '⑤ 롱패스·전환 패스에서 높이 받는 첫 터치가 경기당 10회+', round(tot['trapLong'] / n, 1))
    pg.evaluate(SEED, 9922)
    pg.evaluate(BUILD, {'hform': '4-3-3', 'htac': 'balanced', 'aform': '4-4-2', 'atac': 'balanced', 'hovr': 62, 'aovr': 62})
    pg.evaluate("""() => { const M = DS.Match; if (M.running) { M.stop(); }
        M.start(Object.assign({}, window.__B)); M.speed = 1; M.qaPause(true); M.qaStep(110); }""")
    r = pg.evaluate("""() => { const M = DS.Match; const sw = M.qaSwitchPass(); M.qaStep(12); return { sw: sw, v: M.v82() }; }""")
    pg.wait_for_timeout(300); hideover(pg)
    pg.screenshot(path=os.path.join(SHOT, 'v82-switch.png'))
    print('  switch %s' % json.dumps(r.get('sw'), ensure_ascii=False), flush=True)
    chk(r.get('sw') and r['sw'].get('ok'), '⑥ 반대 전환 패스가 실제로 나간다', r.get('sw'))
    print('  SHOT preview/v82/v82-switch.png', flush=True)


# ─────────────────────────── link ───────────────────────────
def check_link(pg):
    print('\n== link: 원투(주고 뛰기) · 풀백 오버래핑 ==', flush=True)
    kickoff(pg)
    go = ov = cut = 0
    for i in range(3):
        setup(pg, seed=7400 + i * 9)
        r = pg.evaluate(SIM, {'fix': 1})
        o = r['out']
        go += o['giveGo']; ov += o['overlap']; cut += o['cutOverlap']
        print('  #%d 주고뛰기 %d · 오버래핑 %d · 오버래핑컷백 %d' % (i, o['giveGo'], o['overlap'], o['cutOverlap']), flush=True)
    chk(go / 3 >= 4, '① 주고 뛰기(원투)가 경기당 4회 이상', round(go / 3, 1))
    chk(ov / 3 >= 2, '② 풀백 오버래핑이 경기당 2회 이상', round(ov / 3, 1))
    pg.evaluate(SEED, 9911)
    pg.evaluate(BUILD, {'hform': '4-3-3', 'htac': 'balanced', 'aform': '4-4-2', 'atac': 'balanced', 'hovr': 62, 'aovr': 62})
    pg.evaluate("""() => { const M = DS.Match; if (M.running) { M.stop(); } M.start(Object.assign({}, window.__B)); M.speed = 1; M.qaPause(true); M.qaStep(110); }""")
    ovl = pg.evaluate("""() => { const M = DS.Match; const r = M.qaOverlap(); M.qaStep(20); return r; }""")
    print('  qaOverlap', json.dumps(ovl, ensure_ascii=False), flush=True)
    chk(ovl and ovl.get('ok') and ovl.get('fb'), '③ 윙어가 잡으면 같은 쪽 풀백이 터치라인으로 런', ovl)
    pg.wait_for_timeout(300); hideover(pg)
    pg.screenshot(path=os.path.join(SHOT, 'v82-overlap.png'))
    print('  SHOT preview/v82/v82-overlap.png', flush=True)


# ─────────────────────────── block ───────────────────────────
def check_block(pg):
    print('\n== block: 슈팅 블록 · 세컨볼 공방 ==', flush=True)
    kickoff(pg)
    blk = cand = scram = 0
    for i in range(4):
        setup(pg, seed=8500 + i * 7)
        r = pg.evaluate(SIM, {'fix': 1})
        o = r['out']
        blk += o['block']['home'] + o['block']['away']
        cand += o['blockCand']; scram += o['rebScramble']
        print('  #%d 블록 %d/%d · 후보 %d · 세컨볼 %d · 펀칭 %d · 골대 %d' % (
            i, o['block']['home'], o['block']['away'], o['blockCand'], o['rebScramble'], o['parry'], o['post']), flush=True)
    chk(cand / 4 >= 0.8, '① 슛 라인에 수비수가 서는 장면이 경기당 1회 이상', round(cand / 4, 2))
    chk(blk / 4 >= 0.6, '② 슈팅 블록이 경기당 0.6회 이상', round(blk / 4, 2))
    chk(scram / 4 >= 1.5, '③ 세컨볼(블록·펀칭·골대) 공방이 경기당 1.5회 이상', round(scram / 4, 2))
    pg.evaluate(SEED, 7777)
    pg.evaluate(BUILD, {'hform': '4-4-2', 'htac': 'balanced', 'aform': '4-3-3', 'atac': 'balanced', 'hovr': 62, 'aovr': 62})
    pg.evaluate("""() => { const M = DS.Match; if (M.running) { M.stop(); }
        M.start(Object.assign({}, window.__B)); M.speed = 1; M.qaPause(true); M.qaStep(110);
        M.qaV82(false); M.qaV82(true); M.qaV82Tune({blockK: 1, blockCap: 1}); }""")
    res = pg.evaluate("""() => { const M = DS.Match;
        const shot = M.qaBlockShot(); M.qaStep(10); const o = M.qaV82Out();
        return { block: o.block, scram: o.rebScramble, shot: shot }; }""")
    print('  qaBlockShot', json.dumps(res, ensure_ascii=False)[:260], flush=True)
    chk((res['block']['away'] + res['block']['home']) >= 1, '④ 강제 블록 시나리오에서 몸 맞고 굴절', res['block'])
    pg.wait_for_timeout(300); hideover(pg)
    pg.evaluate("""() => { const M = DS.Match; M.qaStep(4); }""")
    pg.screenshot(path=os.path.join(SHOT, 'v82-block.png'))
    print('  SHOT preview/v82/v82-block.png', flush=True)
    pg.evaluate("""() => { const M = DS.Match; M.qaStep(12); }""")
    pg.wait_for_timeout(300); hideover(pg)
    pg.screenshot(path=os.path.join(SHOT, 'v82-secondball.png'))
    print('  SHOT preview/v82/v82-secondball.png', flush=True)


# ─────────────────────────── set ───────────────────────────
def check_set(pg):
    print('\n== set: 코너 · 프리킥 세트피스 대형 ==', flush=True)
    kickoff(pg)
    setup(pg)
    pg.evaluate("""() => { const M = DS.Match; if (M.running) { M.stop(); }
        M.start(Object.assign({}, window.__B)); M.speed = 1; M.qaPause(true); M.qaStep(110);
        M.qaV82(false); M.qaV82(true); }""")
    for kind, tag in (('corner', 'corner'), ('fk', 'fk')):
        r = pg.evaluate("""(k) => { const M = DS.Match;
            const sp = M.qaSetpiece(k, 'home');
            M.qaStep(110);
            M.setView('full'); M.qaStep(2);
            return { sp: sp, phase: M.qaInfo().phase }; }""", kind)
        print('  %s 대형 %s' % (tag, json.dumps(r, ensure_ascii=False)[:280]), flush=True)
        pg.wait_for_timeout(400); hideover(pg)
        pg.screenshot(path=os.path.join(SHOT, 'v82-set-%s.png' % tag))
        sp = r['sp'] or {}
        chk(sp.get('slots', 0) >= 8, '① %s 대형 슬롯 8개 이상' % tag, sp.get('slots'))
        chk(sp.get('box', 0) >= 4, '② %s 박스 안 공격수 4명 이상(니어·파·스팟·6야드)' % tag, sp.get('box'))
        if kind == 'fk':
            chk(sp.get('wall', 0) >= 2, '③ 프리킥 수비벽 2명 이상', sp.get('wall'))
        kick = pg.evaluate("""() => { const M = DS.Match; M.qaStep(120); const o = M.qaV82Out().sp;
            return { sp: o, phase: M.qaInfo().phase }; }""")
        print('  %s 킥 %s' % (tag, json.dumps(kick, ensure_ascii=False)[:280]), flush=True)
        k = kick['sp'] or {}
        last = k.get('last') or {}
        chk((last.get('atk') or 0) >= 4, '④ %s 킥 순간 박스 안 공격수 4명 이상' % tag, last)
        chk((last.get('def') or 0) >= 3, '⑤ %s 킥 순간 박스 안 수비수 3명 이상' % tag, last)
        if kind == 'fk':
            chk((last.get('wall') or 0) >= 2, '⑥ 프리킥 순간 수비벽 유지' % (), last)
        pg.evaluate("""() => { const M = DS.Match; if (M.qaInfo().phase !== 'play') { M.qaStep(60); } M.setView('broadcast'); }""")
    out = pg.evaluate("""() => { const M = DS.Match; return M.qaV82Out().sp; }""")
    chk((out.get('corner') or 0) >= 1 and (out.get('fk') or 0) >= 1, '⑦ 코너·프리킥 대형 계측이 남는다', out)
    chk((out.get('atkInBox') or 0) >= 4, '⑧ 킥 순간 박스 안 공격 인원 평균 4명 이상', out.get('atkInBox'))
    chk((out.get('defInBox') or 0) >= 3, '⑨ 킥 순간 박스 안 수비 인원 평균 3명 이상', out.get('defInBox'))

# ─────────────────────────── regress ───────────────────────────
def check_regress(pg):
    print('\n== regress: v81 수비 블록 · v75 GK 질서 ==', flush=True)
    kickoff(pg)
    setup(pg)
    r = pg.evaluate(SIM, {'fix': 1})
    v75 = r.get('v75') or {}
    print('  v75 pairs %s tbehind %s%% behind %s%%' % (v75.get('pairs'), v75.get('tbehindPct'), v75.get('behindPct')), flush=True)
    chk((v75.get('tbehind') or 0) == 0, '① v75 질서 — 수비수 목표가 GK 뒤 0', v75.get('tbehind'))
    chk((v75.get('behindPct') or 0) <= 0.12, '② 실제 위치가 GK 뒤인 비율 12% 이하', v75.get('behindPct'))
    # v81 — 공이 박스 앞일 때 수비 라인이 내려서는지
    hold = """() => { const M = DS.Match; M.stop(); M.start(Object.assign({}, window.__B)); M.speed = 1; M.qaPause(true);
        M.qaV82Fix(1); for (let f = 0; f < 420; f++) { M.qaHoldBall('away', 50, 92); M.qaStep(1); }
        const v = M.v81(); return { bd: v.home.ballDepth, df: v.home.df.map(d => d.d), mem: v.home.gk }; }"""
    setup(pg)
    h = pg.evaluate(hold)
    dfm = sum(h['df']) / max(1, len(h['df']))
    print('  v81 공깊이 %s · 수비 평균깊이 %.1f · 골키퍼 %s' % (h['bd'], dfm, h['mem']), flush=True)
    chk(dfm <= 18, '③ 공이 박스 앞(깊이 28)일 때 수비 라인 평균 깊이 18 이하(v81 복귀 유지)', round(dfm, 1))
    chk(sum(1 for d in h['df'] if d < 20) >= 2, '④ 골문 앞(깊이 20) 수비 2명 이상', [round(d, 1) for d in h['df']])
    chk(dfm > h['mem']['d'], '⑤ 수비 라인이 골키퍼보다 앞(골라인에서 멀다) — v75 질서', '%s vs %s' % (round(dfm, 1), h['mem']['d']))


# ─────────────────────────── bal ───────────────────────────
def check_bal(pg):
    print('\n== bal: 62v62 골 밸런스 ==', flush=True)
    kickoff(pg)
    N = int(os.environ.get('NBAL', '12'))
    goals, shots, xgs, z = [], [], [], 0
    for i in range(N):
        if i and i % 6 == 0:
            pg.evaluate("() => localStorage.clear()"); pg.reload(wait_until='load'); pg.wait_for_timeout(1500)
            pg.evaluate("""() => { const G = DS.game, S = G.state(); S.tut = {done:true,step:0,runs:1}; G.save(); G.renderAll(); G.closeModal(); }""")
            kickoff(pg)
        setup(pg, hform='4-4-2' if i % 2 == 0 else '4-3-3', aform='4-3-3' if i % 2 == 0 else '4-4-2',
              seed=6100 + i * 13)
        r = pg.evaluate(SIM, {'fix': 1})
        if not r:
            continue
        o = r['out']
        g = r['home'] + r['away']
        goals.append(g); shots.append(r['shots']['home'] + r['shots']['away'])
        xgs.append(r['xg']['home'] + r['xg']['away'])
        if g == 0:
            z += 1
        print('  #%d %d-%d 슈팅 %d xG %.2f | 블록 %d/%d 세컨볼 %d · 템포 %s/%s/%s' % (
            i, r['home'], r['away'], shots[-1], xgs[-1], o['block']['home'], o['block']['away'],
            o['rebScramble'], o['cfg']['build'], o['cfg']['mid'], o['cfg']['final']), flush=True)
    n = max(1, len(goals))
    print('  평균 골 %.2f · 슈팅 %.1f · xG %.2f · 0:0 %d/%d' % (
        sum(goals) / n, sum(shots) / n, sum(xgs) / n, z, len(goals)), flush=True)
    chk(1.3 <= sum(goals) / n <= 2.3, '62v62 평균 골 1.3~2.3', round(sum(goals) / n, 2))
    chk(z / n <= 0.35, '0:0 비율 35% 이하', '%d/%d' % (z, len(goals)))
    chk(7 <= sum(shots) / n <= 26, '경기당 슈팅 7~26', round(sum(shots) / n, 1))


# ─────────────────────────── run ───────────────────────────
def check_run(pg):
    print('\n== run: 90분 완주 ==', flush=True)
    kickoff(pg)
    ok = 0
    for i in range(3):
        if i:
            pg.evaluate("() => localStorage.clear()"); pg.reload(wait_until='load'); pg.wait_for_timeout(1500)
            pg.evaluate("""() => { const G = DS.game, S = G.state(); S.tut = {done:true,step:0,runs:1}; G.save(); G.renderAll(); G.closeModal(); }""")
            kickoff(pg)
        setup(pg, hovr=64, aovr=64, seed=9100 + i * 31)
        r = pg.evaluate(SIM, {'fix': 1})
        print('  #%d clock %.1f phase %s %d-%d 슈팅 %d' % (i, r['clock'], r['phase'], r['home'], r['away'],
                                                             r['shots']['home'] + r['shots']['away']), flush=True)
        if r['phase'] == 'ended' and r['clock'] >= 89:
            ok += 1
    chk(ok == 3, '3경기 모두 90분 완주(phase ended)', ok)


def check_live(pg):
    print('\n== live: 배포 확인 ==', flush=True)
    import urllib.request
    base = 'https://hojin8811-dev.github.io/Dot-soccer/'
    for rel in ['js/match.js', 'js/game.js', 'index.html', 'sw.js']:
        loc = md5(rel)
        try:
            remote = hashlib.md5(urllib.request.urlopen(base + rel + '?cb=' + str(int(time.time())), timeout=25).read()).hexdigest()
        except Exception as e:
            remote = 'ERR ' + str(e)[:60]
        chk(loc == remote, '라이브 md5 일치 ' + rel, loc[:8] + ' vs ' + str(remote)[:8])
    pg.goto(BASE + Q + '&notitle=1', wait_until='load')
    pg.wait_for_timeout(2600)
    v = pg.evaluate("() => ({ match: !!DS.Match, v82: typeof DS.Match.qaV82, v82m: typeof DS.Match.v82 })")
    chk(v.get('v82') == 'function' and v.get('v82m') == 'function', '라이브에 v82 API 존재', v)


def main():
    srv = None
    if not LIVE:
        srv = subprocess.Popen([sys.executable, '-m', 'http.server', str(PORT), '--bind', '127.0.0.1'],
                               cwd=REPO, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        time.sleep(1.0)
    try:
        if 'ver' in MODES:
            check_ver()
        with sync_playwright() as p:
            br = p.chromium.launch()
            pg = br.new_page(viewport={'width': 844, 'height': 390}, device_scale_factor=1, is_mobile=True, has_touch=True)
            hook(pg)
            boot(pg)
            for mode, fn in (('tempo', check_tempo), ('anchor', check_anchor), ('circ', check_circ),
                             ('link', check_link), ('block', check_block), ('set', check_set),
                             ('regress', check_regress), ('bal', check_bal), ('run', check_run),
                             ('live', check_live)):
                if mode in MODES:
                    fn(pg)
            br.close()
    finally:
        if srv:
            srv.terminate()
    if 'live' not in MODES:
        print('\n== 오류 로그 ==', flush=True)
        chk(len(ERRS) == 0, '콘솔/페이지/HTTP 오류 0', ERRS[:5])
    fails = [r for r in RES if not r[0]]
    print('\n===== v82 CHECK: %d/%d PASS =====' % (len(RES) - len(fails), len(RES)), flush=True)
    if fails:
        for f in fails:
            print('  FAIL:', f[1], '|', f[2][:220])
        sys.exit(1)


if __name__ == '__main__':
    main()
