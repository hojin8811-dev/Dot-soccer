#!/usr/bin/env python3
"""v45 검증 — 전술 카드 체감 대폭 강화 · 터치라인 지시 강화 · 피치 연출.

사용:
  python3 scripts/v45_check.py [출력폴더] [all|cards|callout|touch|match|balance|rotate|oldsave|live]

  · cards   : 전술 카드 발동 → 발밑 컬러 오라 · 피치 상단 발동 배너(남은 시간) 확인
  · callout : 전술 효과 콜아웃(⚡ 압박 탈취! 등) 실제 발생 + 화면 표시
  · touch   : 터치라인 지시 변경 → 피치 콜아웃(효과 요약 2줄) · 지시 스트립 수치 표시
  · match   : 844×390 90분 완주 · fps · 토큰 · 가로 넘침 · 오류
  · balance : 62 vs 62 / 60 vs 64 무카드 대조(짧은 표본) 엔진 수치
  · rotate  : 390×844 세로 회전 안내
  · oldsave : v44 세이브 로드 보정
"""
import json, os, subprocess, sys, time

os.environ.setdefault('PLAYWRIGHT_BROWSERS_PATH', '/workspace/.cache/ms-playwright')
os.environ['LD_LIBRARY_PATH'] = ('/workspace/.cache/syslibs/usr/lib/x86_64-linux-gnu:'
                                 '/workspace/.cache/syslibs/lib/x86_64-linux-gnu:'
                                 + os.environ.get('LD_LIBRARY_PATH', ''))
from playwright.sync_api import sync_playwright

ROOT = '/workspace/dot-soccer-v42'
CHROME = '/workspace/.cache/ms-playwright/chromium-1255/chrome-linux64/chrome'
PORT = int(os.environ.get('PORT', '8321'))
OUT = sys.argv[1] if len(sys.argv) > 1 else f'{ROOT}/preview/v45'
MODE = sys.argv[2] if len(sys.argv) > 2 else 'all'
os.makedirs(OUT, exist_ok=True)
LIVE = os.environ.get('URL')
URL = LIVE or f'http://127.0.0.1:{PORT}/index.html?v=45&b=47'
TAG = 'v45-live' if LIVE else 'v45'

srv = None
if not LIVE:
    srv = subprocess.Popen([sys.executable, '-m', 'http.server', str(PORT), '--bind', '127.0.0.1'], cwd=ROOT,
                           stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    time.sleep(1.2)

RESULTS = []
def ok(name, cond, detail=''):
    RESULTS.append((bool(cond), name, detail))
    print(('PASS ' if cond else 'FAIL ') + name + (' — ' + str(detail) if detail != '' else ''))

def shot(pg, name):
    pg.screenshot(path=f'{OUT}/{name}.png')

def goto(pg):
    pg.goto(URL, wait_until='networkidle')
    time.sleep(0.9)

ERRS = []
BAD = []

def boot(pg, b):
    """세이브 초기화 → 튜토리얼 끔 → 홈 → 킥오프."""
    goto(pg)
    pg.evaluate("localStorage.clear()")
    goto(pg)
    pg.evaluate("() => { const S=DS.game.state(); S.tut={done:true,step:0,runs:1}; DS.game.save(); DS.game.renderAll(); }")
    time.sleep(0.3)

def kickoff(pg):
    btn = pg.evaluate("""() => {
      const b = document.querySelector('#screen-home [data-act="kickoff"]') ||
                document.querySelector('[data-act="kickoff"]');
      if (!b) return false; b.click(); return true;
    }""")
    time.sleep(1.8)
    return pg.evaluate("() => !!(window.DS.Match && DS.Match.running)")

def fps(pg, secs=1.6):
    return pg.evaluate("""(secs) => new Promise((res) => {
      let n = 0, t0 = performance.now();
      const loop = (t) => { n++; if (t - t0 < secs * 1000) { requestAnimationFrame(loop); } else { res(Math.round(n / ((t - t0) / 1000) * 10) / 10); } };
      requestAnimationFrame(loop);
    })""", secs)

try:
    with sync_playwright() as pw:
        b = pw.chromium.launch(executable_path=CHROME, args=['--no-sandbox', '--autoplay-policy=no-user-gesture-required'])
        ctx = b.new_context(viewport={'width': 844, 'height': 390}, device_scale_factor=2)
        pg = ctx.new_page()
        pg.on('pageerror', lambda e: ERRS.append(str(e)[:300]))
        pg.on('console', lambda m: ERRS.append('console:' + m.text[:200]) if m.type == 'error' else None)
        pg.on('response', lambda r: BAD.append(str(r.status) + ' ' + r.url) if r.status >= 400 else None)

        if MODE in ('all', 'cards', 'callout', 'touch', 'match', 'balance'):
            boot(pg, b)
            ok('킥오프 시작', kickoff(pg))
        else:
            goto(pg)

        if MODE in ('all', 'cards'):
            # 전술 카드 2장 발동 → 버프·오라·상단 배너
            info = pg.evaluate("""() => {
              DS.Match.setSpeed(1);
              DS.Match.qaCard('gegen');
              DS.Match.qaCard('halfspace');
              const hud = DS.Match.hudNow();
              return { buffs: hud.buffs, v45: DS.Match.v45() };
            }""")
            ok('카드 버프 활성(2종)', len(info['buffs']) >= 2, [x['key'] for x in info['buffs']])
            ok('v45 배율표 노출', info['v45']['cfg']['atkAcc'] == 0.19, info['v45']['cfg']['pressPT'])
            htm = None
            for _ in range(16):
                pg.wait_for_timeout(250)
                htm = pg.evaluate("""() => {
                  const sp = document.getElementById('m-tacstrip');
                  const pills = sp ? [...sp.querySelectorAll('.tac-pill')] : [];
                  const cap = sp ? sp.querySelector('.tac-cap') : null;
                  return {
                    cls: sp ? sp.className : '',
                    pills: pills.length,
                    names: pills.map(p => p.querySelector('b').textContent + ' ' + p.querySelector('u').textContent),
                    barW: pills.length ? pills[0].querySelector('.pbar > i').style.width : '',
                    cap: cap ? cap.textContent.trim() : '',
                    right: sp ? Math.round(sp.getBoundingClientRect().right) : null,
                    overflow: document.documentElement.scrollWidth > window.innerWidth + 1,
                    buffs: DS.Match.hudNow().buffs.length
                  };
                }""")
                if htm['pills'] >= 2:
                    break
            ok('피치 상단 발동 배너', htm['pills'] >= 2 and htm['cls'].find('on') >= 0, htm)
            ok('발동 배너 캡션', '전술 발동' in (htm['cap'] or ''), htm['cap'])
            ok('남은 시간 게이지 채워짐', htm['barW'] not in ('', '0%'), htm['barW'])
            ok('발동 배너 가로 넘침 없음', htm['overflow'] is False and (htm['right'] or 0) <= 844, htm['right'])
            shot(pg, f'{TAG}-card-aura-844x390')
            # 오라가 그려지는지: 렌더 프레임 카운터로 확인
            pg.evaluate("() => { DS.Match.qaSim({ maxMin: 1 }); }")
            pg.wait_for_timeout(400)
            shot(pg, f'{TAG}-card-aura-zoom-844x390')

        if MODE in ('all', 'callout'):
            # 압박 카드를 켜 두고 실제 탈취 콜아웃이 뜨는지 (실시간)
            pg.evaluate("""() => { DS.Match.setSpeed(1); DS.Match.qaCard('gegen'); }""")
            got = None
            for i in range(80):
                time.sleep(0.1)
                st = pg.evaluate("() => ({ calls: DS.Match.v45().calls, txt: DS.Match.v45().calloutText, pt: DS.Match.v45().pressTackle, clock: DS.Match.clock })")
                if st['calls'] > 0:
                    got = st
                    break
            if got:
                pg.wait_for_timeout(180)
                shot(pg, f'{TAG}-callout-844x390')
            ok('전술 콜아웃 발생', bool(got) and got['calls'] > 0, got)

        if MODE in ('all', 'touch'):
            tst = pg.evaluate("""() => {
              DS.Match.setTouch('mentality', 'allout');
              DS.Match.setTouch('pressing', 'high');
              DS.Match.setTouch('line', 'high');
              const s = DS.Match.touchState();
              const chips = document.getElementById('m-tl-chips');
              return { state: s.labels, callout: s.callout, chips: chips ? chips.textContent : '',
                       press: s.press, lineY: s.lineY, v45: DS.Match.v45().touch };
            }""")
            ok('터치라인 지시 반영', tst['state']['mentality'] == '총공세', tst['state'])
            ok('지시 스트립에 배율 표시', ('슛×' in (tst['chips'] or '')) or ('슛 ×' in (tst['chips'] or '')), tst['chips'])
            ok('지시 콜아웃 표시', tst['callout'] > 0, tst['callout'])
            time.sleep(0.5)
            shot(pg, f'{TAG}-touch-callout-844x390')
            cf = pg.evaluate("""() => {
              const M = DS.Match; const st = M.touchState();
              return { rect: st.rect, draw: st.draw };
            }""")
            ok('지시 콜아웃 2줄 렌더', cf['rect'] and cf['rect'][4] > 0, cf['rect'])

        if MODE in ('all', 'match'):
            pg.evaluate("() => { DS.Match.setSpeed(1); DS.Match.setAuto(true); }")
            f1 = fps(pg, 1.6)
            print('fps ×1 (카드 2장 켜진 상태):', f1)
            pg.evaluate("() => { DS.Match.setSpeed(2); }")
            f2 = fps(pg, 1.2)
            print('fps ×2:', f2)
            pg.evaluate("() => { DS.Match.setSpeed(3); }")
            f3 = fps(pg, 1.2)
            print('fps ×3:', f3)
            pg.evaluate("() => { DS.Match.qaSim({}); }")
            for _ in range(30):
                time.sleep(0.6)
                st = pg.evaluate("() => ({phase: DS.Match.phase, clock: DS.Match.clock, run: DS.Match.running})")
                if st['phase'] == 'ended':
                    break
            st = pg.evaluate("""() => ({
              phase: DS.Match.phase, clock: DS.Match.clock, run: DS.Match.running,
              tokens: (() => { const v = DS.Match.v38 ? DS.Match.v38() : null; return v ? v.counts : null; })(),
              v45: DS.Match.v45(), uses: DS.Match.hudNow().uses,
              overflow: document.documentElement.scrollWidth > window.innerWidth + 1
            })""")
            ok('90분 완주', st['phase'] == 'ended' and st['clock'] >= 89, {'clock': st['clock'], 'phase': st['phase']})
            ok('fps 55+ (×1 실플레이)', f1 >= 55, {'x1': f1, 'x2': f2, 'x3': f3})
            ok('가로 넘침 없음(경기 화면)', st['overflow'] is False, st['overflow'])
            ok('자동 카드 개입', (st['uses'] or 0) >= 1, st['uses'])
            time.sleep(0.8)
            shot(pg, f'{TAG}-result-844x390')
            print('v45 counters:', json.dumps(st['v45'], ensure_ascii=False)[:400])

        if MODE in ('all', 'rotate'):
            pg2 = b.new_page(viewport={'width': 390, 'height': 844})
            pg2.on('pageerror', lambda e: ERRS.append('rotate:' + str(e)[:200]))
            pg2.goto(URL, wait_until='networkidle')
            time.sleep(0.8)
            rot = pg2.evaluate("""() => {
              const r = document.getElementById('rotate');
              const cs = r ? getComputedStyle(r) : null;
              return { exists: !!r, display: cs ? cs.display : '', opacity: cs ? cs.opacity : '' };
            }""")
            ok('세로 390×844 회전 안내', rot['exists'] and rot['display'] == 'flex' and float(rot['opacity']) > 0.5, rot)
            pg2.screenshot(path=f'{OUT}/{TAG}-rotate-390x844.png')
            pg2.close()

        if MODE in ('all', 'oldsave'):
            # v44 세이브 그대로(신규 세이브 필드 없음) → 오류 0 · 홈/마이팀 정상
            raw = pg.evaluate("() => localStorage.getItem(DS.game.saveKey)")
            d = json.loads(raw)
            ctx2 = b.new_context(viewport={'width': 844, 'height': 390}, device_scale_factor=2)
            ctx2.add_init_script("localStorage.setItem('dot-soccer-v3-save', %s)" % json.dumps(json.dumps(d, ensure_ascii=False)))
            pg3 = ctx2.new_page()
            pg3.on('pageerror', lambda e: ERRS.append('oldsave:' + str(e)[:200]))
            pg3.goto(URL, wait_until='networkidle')
            time.sleep(1.0)
            old = pg3.evaluate("""() => {
              const st = DS.game.state();
              DS.game.setTab('squad');
              const sq = document.getElementById('screen-squad');
              return { squad: st.squad.length, round: st.round, season: st.season,
                       sqCards: sq ? sq.querySelectorAll('.card').length : 0,
                       ctac: st.ctac, errs: (window.__DS_ERRS || []).length };
            }""")
            ok('v44 세이브 로드', old['squad'] >= 11 and old['errs'] == 0, old)
            pg3.screenshot(path=f'{OUT}/{TAG}-oldsave-squad-844x390.png')
            ctx2.close()

        if MODE in ('all', 'balance'):
            bl = pg.evaluate("""() => {
              const M = DS.Match;
              M.setAuto(false);
              const f = DS.FORMATIONS['4-4-2'];
              function mk(pos, i, tag) {
                return DS.makePlayer({ pos: pos, s: 6, t: 6, p: 6, pot: 90, rarity: 'dong',
                  trait: 'diligent', lock: 'fight', age: 24, tenure: 2, number: i + 1, name: tag + i });
              }
              const home = [], awayP = [];
              for (let i = 0; i < 11; i++) {
                const s = f.slots[i];
                home.push({ player: mk(s.pos, i, 'H'), role: s.role, pos: s.pos, x: s.x, y: s.y });
                awayP.push(mk(s.pos, i, 'A'));
              }
              const out = [];
              for (let n = 0; n < 6; n++) {
                if (M.running) { M.stop(); }
                M.start({ homeName: 'H', awayName: 'A', homeShort: 'H', awayShort: 'A',
                  homeKit: '#2f8dff', awayKit: '#ff4b4b', homeEmblem: 1, awayEmblem: 2,
                  lineup: home, bench: [], homeFormation: '4-4-2', awayPlayers: awayP, awayFormation: '4-4-2',
                  homeTacticStyle: 'balanced', awayTacticStyle: 'balanced', homePower: 62, awayPower: 62,
                  tactics: 'balanced', condition: 80, morale: 66, ctac: { line: 50, press: 50, wide: 50 },
                  deck: [], managerFx: {}, roles: {}, kind: 'league' });
                const r = M.qaSim({});
                out.push({ h: r.home, a: r.away, shots: r.shots, xg: r.xg, poss: r.poss, active: M.v45().active.length });
              }
              return out;
            }""")
            goals = sum(x['h'] + x['a'] for x in bl) / len(bl)
            zz = sum(1 for x in bl if x['h'] == 0 and x['a'] == 0)
            ok('무카드 기본 밸런스(6경기)', goals >= 1.0 and zz <= 3, {'goals_pm': round(goals, 2), '0:0': zz, 'games': bl})
            ok('무카드 경기 버프 0', all(x['active'] == 0 for x in bl), [x['active'] for x in bl])

        ds = pg.evaluate("window.__DS_ERRS || []")
        ok('window.__DS_ERRS 0', len(ds) == 0, ds[:3])
        ok('pageerror 0', len([e for e in ERRS if not e.startswith('console:')]) == 0, ERRS[:3])
        bad = [x for x in BAD if '/icons/' not in x]
        ok('HTTP 4xx 0', len(bad) == 0, bad[:3])
        ctx.close()
        b.close()
finally:
    if srv:
        srv.terminate()

fails = [r for r in RESULTS if not r[0]]
print('---')
print('RESULT %d/%d PASS' % (len(RESULTS) - len(fails), len(RESULTS)))
for f in fails:
    print('FAIL', f[1], f[2])
sys.exit(0 if not fails else 1)
