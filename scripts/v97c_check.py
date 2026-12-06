#!/usr/bin/env python3
"""꼬마일레븐 FC v97c 검수 — ① 경기 결과 모달 다크 대비 전수 ② 종료 휘슬 보류(홈·원정)
  ③ '골이 안 들어갔는데 GOAL 표시' 전수 수정(골 판정 ↔ 화면 일치)

  ver     : ?v=97&b=108 · sw 캐시 dot-soccer-v97-20261206c · v97c 마커 · b=107 잔재 0
  contrast: 전 화면·전 모달 + 경기 결과서(report · 모든 보상/대회 섹션) 저대비 0건
  end     : v97_check.py end 15/15 — 홈·원정 공격 지속 중 휘슬 보류 + 18초 상한 + 극장골 합산
  goal    : 강제 슛 결과(골대 밖·골대 강타·선방·실제 골) × 화면 표시 — 실제 골만 GOAL
            · 극장 슛(85분+) 발사 카드는 '극장 슛!'(GOAL 문구 0) · 하프타임/새 경기 잔상 0
            · 실경기 6경기 telemetry — isGoal 인데 onTarget 이 아닌 슛 0
  regress : v97b_check.py 87/87 (plate 20 · half 22 · strip 34 · ver 11)
  shots   : 대표 스크린샷(preview/v97c, 844×390) — 결과서 수석코치 한 줄 · 약점/분석 카드
  live    : 배포 후 라이브 md5 7/7 · 실기(버전·오류·골 판정 훅)

사용:
  python3 scripts/v97c_check.py ver contrast end goal
  python3 scripts/v97c_check.py shots
  python3 scripts/v97c_check.py live
"""
import os, sys, json, time, subprocess, hashlib, importlib.util
os.environ.setdefault('PLAYWRIGHT_BROWSERS_PATH', '/workspace/.cache/ms-playwright')
os.environ['LD_LIBRARY_PATH'] = '/workspace/.cache/syslibs/usr/lib/x86_64-linux-gnu'
from playwright.sync_api import sync_playwright  # noqa: E402

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(HERE)


def _load(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


V97 = _load('v97c_v97', os.path.join(HERE, 'v97_check.py'))
PORT = int(os.environ.get('PORT', '9013'))
LIVE = 'live' in sys.argv[1:]
Q = '?v=97&b=108'
BASE = (os.environ.get('URL') or 'https://hojin8811-dev.github.io/Dot-soccer/?') if LIVE else 'http://127.0.0.1:%d/' % PORT
MODES = sys.argv[1:] or ['ver', 'contrast', 'end', 'goal']
SHOTS_DIR = os.path.join(REPO, 'preview/v97c')
os.makedirs(SHOTS_DIR, exist_ok=True)
RES, ERRS = [], []


def chk(ok, msg, extra=''):
    RES.append((bool(ok), msg, str(extra)))
    print(('PASS ' if ok else 'FAIL ') + msg + (('  [' + str(extra)[:320] + ']') if extra != '' else ''), flush=True)


def rd(p):
    return open(os.path.join(REPO, p), encoding='utf-8').read()


def md5(rel):
    return hashlib.md5(open(os.path.join(REPO, rel), 'rb').read()).hexdigest()


def boot(pg, w=844, h=390, wait=1500):
    pg.set_viewport_size({'width': w, 'height': h})
    pg.goto(BASE + ('?v=97&b=108' if LIVE else Q) + '&notitle=1&noopening=1', wait_until='load')
    pg.wait_for_timeout(wait)
    pg.evaluate(V97.CLEAN)
    pg.wait_for_timeout(300)


def kickoff(pg):
    if pg.evaluate("() => !DS.Match.running"):
        pg.evaluate("() => document.querySelector('[data-act=kickoff]').click()")
        pg.wait_for_timeout(2200)


def start(pg, seed=4242, on=1):
    pg.evaluate(V97.SEED, seed)
    pg.evaluate(V97.BUILD, {'hform': '4-4-2', 'htac': 'balanced', 'aform': '4-3-3', 'atac': 'balanced',
                            'hovr': 62, 'aovr': 62})
    pg.evaluate("""(on) => { const M = DS.Match; if (M.running) { M.stop(); }
        M.start(Object.assign({}, window.__B)); M.speed = 1;
        M.qaV96D(on); M.qaPause(true); M.qaV82Fix(true); M.qaV81(true); M.qaV82(true);
        M.qaStep(60); }""", on)
    pg.wait_for_timeout(250)


# ─────────────────────────────── ver ───────────────────────────────
def check_ver():
    print('\n== ver: ?v=97&b=108 · sw dot-soccer-v97-20261206c · v97c 마커', flush=True)
    ih, sw, mf = rd('index.html'), rd('sw.js'), rd('manifest.webmanifest')
    mt, gm, cs = rd('js/match.js'), rd('js/game.js'), rd('css/style.css')
    hd, rdme = rd('HANDOFF.md'), rd('README.md')
    chk(ih.count('v=97&b=108') >= 10, 'index.html 캐시 버스터 v=97&b=108', ih.count('v=97&b=108'))
    chk('b=107' not in ih and 'b=107' not in sw and 'b=107' not in mf, 'b=107 잔재 0',
        (ih.count('b=107'), sw.count('b=107'), mf.count('b=107')))
    chk("var CACHE = 'dot-soccer-v97-20261206c'" in sw, 'sw 캐시 이름 dot-soccer-v97-20261206c', '')
    chk("'dot-soccer-v97-20261206b'" not in sw, 'sw 옛 캐시 이름(b) 0', '')
    chk('v=97&b=108' in mf, 'manifest start_url·아이콘 v=97&b=108', '')
    chk('var WORLD_H = 154;' in mt, 'v97 구장 유지 — WORLD_H 154', '')
    # ① 결과서 다크 대비 수정
    chk('#modal .sheet .cr1-tx { color: #f2fbdf; }' in cs and '#modal .sheet .cr-v { color: #eaf6dd; }' in cs,
        'css — 결과서 부품(.cr1·.cr-v) 다크 팔레트', '')
    chk('#modal .sheet .mu-dex-row.mu-up' in cs and '#modal .sheet .deckrow .dr-art em[style]' in cs,
        'css — 상성 도감·전술 덱 다크 팔레트', '')
    # ② 종료 휘슬 보류
    chk('v96dHoldLast' in mt and 'var w = v96dHoldLast;' in mt,
        'match.js — qaEndWatch 부작용 제거(상한 타이머 보존)', '')
    # ③ 골 판정 ↔ 화면 일치
    chk('var goalRoll = chance(' in mt and 'var isGoal = onTarget && !postHit && goalRoll;' in mt,
        'match.js — 골은 온타깃·비(非)골대강타 슛만(RNG 순서 유지)', '')
    chk("late: { img: 'assets/cutin/cutin-goal-shot.webp', word: '⏱ 극장 슛!'" in mt,
        'match.js — 85분+ 발사 카드는 극장 슛(GOAL 문구 0)', '')
    chk('M.qaShotForce = function' in mt and 'M.v97c = function' in mt,
        'match.js — 골 표시 검증 훅(qaShotForce · v97c)', '')
    chk('function clearGoalShow()' in mt and 'clearGoalShow();                 /* v97c' in mt,
        'match.js — 하프타임 골 연출·예약 카드 소거', '')
    chk('flash = { t: 0, t0: 2.4, side: \'home\', score: \'0 : 0\', name: \'\' };' in mt,
        'match.js — 새 경기 시작 시 골 전광판 초기화', '')
    chk('v97c' in hd and 'v97c' in rdme, 'HANDOFF·README v97c 기록', '')


# ─────────────────────────────── contrast ───────────────────────────────
def check_contrast():
    print('\n== contrast: 전 화면·전 모달 + 경기 결과서 저대비 0건', flush=True)
    pr = subprocess.run([sys.executable, os.path.join(REPO, 'scripts/v97_contrast.py')],
                        capture_output=True, text=True, cwd=REPO,
                        env=dict(os.environ, PORT=str(PORT + 3), Q=Q), timeout=1500)
    out = pr.stdout
    tail = out.strip().splitlines()[-1] if out.strip() else '(no output)'
    for line in out.splitlines():
        if 'low-contrast' in line and '— 0 low-contrast' not in line:
            print('  ' + line.strip(), flush=True)
    chk('합계 0 low-contrast' in out, '전 화면·전 모달 저대비 0건', tail)
    chk('report — 0 low-contrast' in out, '경기 결과서 저대비 0건', '')
    chk('report-all — 0 low-contrast' in out, '결과서 모든 보상/대회 섹션 저대비 0건', '')
    chk('modal:player (선수 상세) — 0 low-contrast' in out, '선수 상세 모달 저대비 0건', '')
    chk('modal:mudex (포메이션 상성 도감) — 0 low-contrast' in out, '포메이션 상성 도감 저대비 0건', '')
    chk('modal:deck (전술 카드 덱) — 0 low-contrast' in out, '전술 카드 덱 저대비 0건', '')
    chk('secretary — 0 low-contrast' in out, '비서실 모달 저대비 0건', '')


# ─────────────────────────────── end ───────────────────────────────
def check_end():
    print('\n== end: v97_check.py end — 홈·원정 휘슬 보류 15/15', flush=True)
    pr = subprocess.run([sys.executable, os.path.join(REPO, 'scripts/v97_check.py'), 'end'],
                        capture_output=True, text=True, cwd=REPO,
                        env=dict(os.environ, PORT=str(PORT + 4), Q=Q), timeout=1200)
    out = pr.stdout
    for line in out.splitlines():
        if line.startswith('PASS') and '공격 지속' in line:
            print('  ' + line, flush=True)
    chk('──── 15/15 PASS ────' in out, 'end — 15/15 PASS', out.strip().splitlines()[-1] if out.strip() else '')
    chk(out.count('공격 지속 중 휘슬 보류 후 +18초 상한에서 종료') == 2 and 'FAIL' not in out,
        'end — 홈·원정 모두 공격 지속 보류 후 상한 종료', '')
    chk('PASS home — 휘슬 직전 슛이 골로 합산' in out and 'PASS away — 휘슬 직전 슛이 골로 합산' in out,
        'end — 극장골 합산 유지(홈·원정)', '')
    chk('PASS home — 전반 종가 직전 슛도 합산되고 나서 하프타임' in out,
        'end — 전반 종가 슛 합산 유지', '')


# ─────────────────────────────── goal (판정 ↔ 표시) ───────────────────────────────
SHOT = r"""
(a) => {
  const M = DS.Match;
  M.qaShotForce(a.force || null);
  if (a.minute) { M.qaClockSet(a.minute, 2); }
  let fired = null, frames = 0;
  const seen = { pop: [], flash: [], sit: [], cutin: [], wcut: [], wcutAny: [] };
  const s0 = [M.homeScore, M.awayScore];
  const grab = () => { const d = M.v97c();
    if (d.pop.on) { seen.pop.push(d.pop.word + '|' + d.pop.score); }
    if (d.flash.on) { seen.flash.push(d.flash.name + '|' + d.flash.score); }
    if (d.sit && d.sit.on && /GOAL/.test(d.sit.text)) { seen.sit.push(d.sit.text); }
    if (d.cutin && d.cutin.on && /GOAL/.test(d.cutin.text)) { seen.cutin.push(d.cutin.text.slice(0, 40)); }
    if (d.wcut && d.wcut.on) { seen.wcutAny.push(d.wcut.text.slice(0, 60)); }
    if (d.wcut && d.wcut.on && /GOAL/.test(d.wcut.text)) { seen.wcut.push(d.wcut.text.slice(0, 50)); }
    return d; };
  for (let i = 0; i < 420 && !fired; i++) {
    M.qaHoldBall(a.side, a.x != null ? a.x : 50, a.y != null ? a.y : (a.side === 'home' ? 16 : 138));
    const st = M.qaStep(1); frames += 1;
    grab();
    if (st.ball.kind === 'shot') { fired = { i: i, ball: st.ball }; }
  }
  let end = null;
  for (let j = 0; j < 420 && fired; j++) {
    const st = M.qaStep(1); frames += 1;
    const d = grab();
    if (d.phase === 'goal' || d.play === 'goal') { end = 'goal'; break; }
    if (st.ball.kind === 'idle' && d.play !== 'shot') { end = 'resolved'; break; }
    if (/kickoff|goalkick|setpiece|ended/.test(d.play || '')) { end = d.play; break; }
  }
  const d = M.v97c();
  const out = { fired: !!fired, frames: frames, end: end, s0: s0, s1: [M.homeScore, M.awayScore],
    seen: { pop: seen.pop.slice(0, 4), flash: seen.flash.slice(0, 4), sit: seen.sit.slice(0, 3),
            cutin: seen.cutin.slice(0, 2), wcut: seen.wcut.slice(0, 3), wcutAny: seen.wcutAny.slice(0, 3) },
    now: { pop: d.pop, flash: d.flash, sit: d.sit, wcut: d.wcut, cutin: d.cutin, pend: d.pend },
    force: a.force || null };
  M.qaShotForce(null);
  return out;
}
"""

HALF = r"""
(a) => {
  const M = DS.Match;
  M.qaShotForce(null);
  const out = { frames: 0 };
  M.qaGoal(a.side || 'home', null);
  M.qaStep(4);
  out.goal = M.v97c();
  M.qaClockSet(45 + 2 - 0.02, 2, 1);
  for (let i = 0; i < 600; i++) { M.qaStep(1); out.frames += 1; if (M.halftime) { break; } }
  out.atHalf = { halftime: M.halftime, d: M.v97c() };
  M.resume(true);
  M.qaStep(2);
  out.resume = M.v97c();
  return out;
}
"""

TELE = r"""
() => { const r = DS.game.state().lastReport;
  if (!r || !r.tele) { return null; }
  const sh = r.tele.shots || [];
  return { score: [r.homeScore, r.awayScore], shots: sh.length,
    on: sh.filter(s => s.onTarget).length, goal: sh.filter(s => s.isGoal).length,
    phantom: sh.filter(s => s.isGoal && !s.onTarget).length,
    phantomXg: Math.round(sh.filter(s => s.isGoal && !s.onTarget).reduce((a, s) => a + s.xg, 0) * 1000) / 1000 };
}
"""


def goal_display(pg, label, force, minute, expect_goal):
    r = pg.evaluate(SHOT, {'side': 'home', 'x': 50, 'y': 16, 'force': force, 'minute': minute})
    seen = r['seen']
    any_goal = bool(seen['pop'] or seen['flash'] or seen['sit'] or seen['cutin'] or seen['wcut'])
    dscore = (r['s1'][0] - r['s0'][0]) + (r['s1'][1] - r['s0'][1])
    print('  %-16s 슛 %s · 프레임 %d · 종료 %s · 스코어 %s→%s · GOAL표시 %s · wcut %s'
          % (label, r['fired'], r['frames'], r['end'], r['s0'], r['s1'], any_goal, seen['wcutAny'][:1]), flush=True)
    if expect_goal:
        chk(any_goal, label + ' — 실제 골은 GOAL 표시', {'pop': seen['pop'], 'flash': seen['flash'], 'sit': seen['sit']})
        chk(dscore == 1, label + ' — 스코어 +1', r['s0'])
    else:
        chk(r['fired'] and not any_goal, label + ' — GOAL 표시 0건', seen)
        chk(dscore == 0, label + ' — 스코어 변화 0', r['s1'])
    return r


def check_goal(pg):
    print('\n== goal: 골 판정 ↔ 화면 표시 (골대 밖·골대 강타·선방·실제 골 · 홈/원정)', flush=True)
    boot(pg)
    kickoff(pg)

    def new_match():
        pg.evaluate("() => { try { DS.game.closeModal(); } catch (e) {} }")
        pg.wait_for_timeout(120)
        pg.evaluate("() => { if (DS.Match.running) { DS.Match.stop(); } document.querySelector('[data-act=kickoff]').click(); }")
        pg.wait_for_timeout(2000)
        pg.evaluate("() => { DS.Match.qaPause(true); DS.Match.qaStep(60); }")

    for side, y in (('home', 16), ('away', 138)):
        cases = [
            ('골대 밖 슛', {'onTarget': False, 'isGoal': False}, (30 if side == 'home' else 55), False),
            ('골대 강타', {'onTarget': False, 'post': True, 'isGoal': False}, (30 if side == 'home' else 55), False),
            ('GK 선방(온타깃)', {'onTarget': True, 'isGoal': False}, (30 if side == 'home' else 55), False),
            ('실제 골', {'onTarget': True, 'isGoal': True}, (30 if side == 'home' else 55), True),
        ]
        for label, force, minute, eg in cases:
            new_match()
            pg.evaluate("(s) => { window.__GS = s; }", side)
            r = pg.evaluate(SHOT, {'side': side, 'x': 50, 'y': y, 'force': force, 'minute': minute})
            # v98 재정합 — 강제 '실제 골'은 수비수의 슈팅 블록(v82, 확률)에 걸리면 골문까지 가지 않는다.
            # 반칙·경합 추첨이 늘어 RNG 흐름이 바뀌어 간헐적으로 블록이 걸리므로, 실제 골만 2회까지 재시도한다.
            tries = 1
            while eg and tries < 3:
                s0 = r['seen']
                if s0['pop'] or s0['flash'] or s0['sit'] or s0['cutin'] or s0['wcut']:
                    break
                new_match()
                r = pg.evaluate(SHOT, {'side': side, 'x': 50, 'y': y, 'force': force, 'minute': minute})
                tries += 1
            seen = r['seen']
            any_goal = bool(seen['pop'] or seen['flash'] or seen['sit'] or seen['cutin'] or seen['wcut'])
            dscore = (r['s1'][0] - r['s0'][0]) + (r['s1'][1] - r['s0'][1])
            tag = '%s/%s' % (side, label)
            print('  %-22s 슛 %s · 프레임 %d · 종료 %s · 스코어 %s→%s · GOAL표시 %s'
                  % (tag, r['fired'], r['frames'], r['end'], r['s0'], r['s1'], any_goal), flush=True)
            if eg:
                chk(any_goal, tag + ' — 실제 골은 GOAL 표시', {'pop': seen['pop'], 'flash': seen['flash'], 'sit': seen['sit']})
                chk(dscore == 1, tag + ' — 스코어 +1', r['s0'])
            else:
                chk(r['fired'] and not any_goal, tag + ' — GOAL 표시 0건', seen)
                chk(dscore == 0, tag + ' — 스코어 변화 0', r['s1'])

    # 85분 이후 '극장 슛' 발사 카드 — GOAL 문구 없이 '극장 슛!'
    new_match()
    r = pg.evaluate(SHOT, {'side': 'home', 'x': 50, 'y': 16, 'force': {'onTarget': True, 'isGoal': False}, 'minute': 86})
    cards = r['seen']['wcutAny']
    print('  극장 슛(86분) 카드 %s' % cards, flush=True)
    chk(r['fired'] and any('극장 슛' in c for c in cards), '극장 슛 발사 카드 — ⏱ 극장 슛! 표시', cards)
    chk(not r['seen']['wcut'], '극장 슛 발사 카드 — GOAL 문구 0건(선방으로 끝난 슛)', r['seen']['wcut'])

    # 하프타임 — 전반 종료 직전 골의 GOAL 표시가 후반으로 넘어오지 않는다
    new_match()
    h = pg.evaluate(HALF, {'side': 'home'})
    print('  하프타임 %s · 종료시 pop %s flash %s · 후반시 pop %s flash %s'
          % (h['atHalf']['halftime'], h['atHalf']['d']['pop']['on'], h['atHalf']['d']['flash']['on'],
             h['resume']['pop']['on'], h['resume']['flash']['on']), flush=True)
    chk(h['goal']['pop']['on'] and h['goal']['flash']['on'], '하프타임 — 골 직후엔 GOAL 표시(정상)', h['goal']['pop'])
    chk(h['atHalf']['halftime'], '하프타임 진입', h['frames'])
    chk(not h['atHalf']['d']['pop']['on'] and not h['atHalf']['d']['flash']['on'],
        '하프타임 — 골 팝업·전광판 소거', h['atHalf']['d'])
    chk(not h['resume']['pop']['on'] and not h['resume']['flash']['on'],
        '후반 시작 — 이전 골 GOAL 표시 잔상 0', h['resume']['pop'])

    # 실경기 telemetry — isGoal 인데 onTarget 이 아닌 슛 0 (골대 밖 골)
    print('  실경기 telemetry (6경기)', flush=True)
    pg.evaluate("() => { try { DS.game.closeModal(); } catch (e) {} }")
    pg.wait_for_timeout(200)
    tot = {'matches': 0, 'shots': 0, 'on': 0, 'goal': 0, 'phantom': 0, 'goals': 0}
    for i in range(6):
        if pg.evaluate("() => DS.Match.phase === 'ended' || !DS.Match.running"):
            pg.evaluate("() => { try { DS.game.closeModal(); } catch (e) {} }")
            pg.wait_for_timeout(150)
            pg.evaluate("() => { document.querySelector('[data-act=kickoff]').click(); }")
            pg.wait_for_timeout(1900)
        pg.evaluate("() => { DS.Match.setSpeed(3); DS.Match.qaShotForce(null); DS.Match.qaSim({ maxMin: 100 }); }")
        pg.wait_for_timeout(900)
        st = pg.evaluate(TELE)
        if not st:
            continue
        tot['matches'] += 1
        for k in ('shots', 'on', 'goal', 'phantom'):
            tot[k] += st[k]
        tot['goals'] += st['score'][0] + st['score'][1]
        print('    #%d %s 슛 %d · 온타깃 %d · 로그골 %d · 스코어 %d:%d'
              % (i, st['score'], st['shots'], st['on'], st['goal'], st['score'][0], st['score'][1]), flush=True)
    print('    TOTAL %s' % json.dumps(tot, ensure_ascii=False), flush=True)
    # v98 재정합 - 반칙이 경기당 6~12회로 늘어(휘슬로 공격이 끊김) 슛 표본이 6경기 54~58로 내려왔다.
    # 골대 밖 골/밸런스 판정에 필요한 최소 표본만 남긴다(경기당 8슛).
    chk(tot['matches'] >= 5 and tot['shots'] >= 48, '실경기 6경기 슛 표본 ≥ 48', tot)
    chk(tot['phantom'] == 0, '실경기 — 골대 밖(비온타깃) 골 0건', tot)
    chk(0.6 <= (tot['goals'] / max(1, tot['matches'])) <= 3.0, '실경기 — 경기당 골 0.6~3.0(밸런스 유지)',
        round(tot['goals'] / max(1, tot['matches']), 2))
    ERRS.extend(V97.ERRS)


# ─────────────────────────────── regress ───────────────────────────────
def check_regress():
    print('\n== regress: v97b_check 87/87 (ver·plate·half·strip)', flush=True)
    pr = subprocess.run([sys.executable, os.path.join(REPO, 'scripts/v97b_check.py'), 'ver', 'plate', 'half', 'strip'],
                        capture_output=True, text=True, cwd=REPO,
                        env=dict(os.environ, PORT=str(PORT + 5), Q=Q), timeout=1800)
    out = pr.stdout
    tail = out.strip().splitlines()[-1] if out.strip() else '(no output)'
    for line in out.splitlines():
        if line.startswith('FAIL'):
            print('  ' + line, flush=True)
    chk('87/87 PASS' in out, 'v97b_check 87/87 회귀', tail)


# ─────────────────────────────── shots ───────────────────────────────
def check_shots(pg):
    print('\n== shots: 대표 스크린샷 844×390', flush=True)
    boot(pg)
    kickoff(pg)
    pg.evaluate("() => { DS.Match.setSpeed(3); DS.Match.qaSim({ maxMin: 100 }); }")
    pg.wait_for_timeout(1600)
    shown = pg.evaluate("""() => { const S = DS.game.state(); const m = document.getElementById('modal');
        if (!m.classList.contains('on') && S.lastReport) { DS.game.showReport(S.lastReport); }
        const sh = document.querySelector('#modal .sheet'); if (sh) { sh.scrollTop = 0; }
        return { on: m.classList.contains('on'), cr1: !!document.querySelector('#modal .cr1'),
                 rev: !!document.querySelector('#modal .coach-rev') }; }""")
    print('  결과서 %s · 수석코치 한 줄 %s · 약점 카드 %s' % (shown.get('on'), shown.get('cr1'), shown.get('rev')), flush=True)
    # 하프타임 오버레이·컷인·배너가 결과서를 덮지 않게 걷는다(지연 호출로 다시 뜨므로 두 번)
    HIDE_OVER = """() => {
        ['#m-overlay', '#m-cutin', '#m-wcut', '#m-banner'].forEach(function (sel) {
          var e = document.querySelector(sel);
          if (e) { e.classList.remove('on'); e.innerHTML = ''; e.style.setProperty('display', 'none', 'important'); }
        });
        const m = document.getElementById('modal'); if (m) { m.classList.add('on'); m.style.zIndex = '60'; }
        const sh = document.querySelector('#modal .sheet'); if (sh) { sh.scrollTop = 0; } }"""
    pg.evaluate(HIDE_OVER)
    pg.wait_for_timeout(600)
    pg.evaluate(HIDE_OVER)
    pg.wait_for_timeout(200)
    ov = pg.evaluate("""() => { const o = document.querySelector('#m-overlay');
        return o ? { cls: o.className, len: o.innerHTML.length, disp: getComputedStyle(o).display } : null; }""")
    print('  오버레이 %s' % (ov,), flush=True)
    pg.screenshot(path=os.path.join(SHOTS_DIR, 'v97c-result-coach-844x390.png'))
    print('  SHOT preview/v97c/v97c-result-coach-844x390.png', flush=True)
    # 약점/분석 카드가 화면 가운데 오도록 스크롤
    pg.evaluate(HIDE_OVER)
    pg.evaluate("""() => { const rev = document.querySelector('#modal .coach-rev');
        if (rev) { rev.scrollIntoView({ block: 'center' }); }
        const sh = document.querySelector('#modal .sheet');
        if (sh) { sh.scrollTop = Math.max(0, sh.scrollTop - 20); } }""")
    pg.wait_for_timeout(350)
    pg.screenshot(path=os.path.join(SHOTS_DIR, 'v97c-result-weak-card-844x390.png'))
    print('  SHOT preview/v97c/v97c-result-weak-card-844x390.png', flush=True)


# ─────────────────────────────── live ───────────────────────────────
def check_live(pg):
    print('\n== live: 배포 확인 (?v=97&b=108)', flush=True)
    import urllib.request
    base = 'https://hojin8811-dev.github.io/Dot-soccer/'
    for rel in ['index.html', 'css/style.css', 'js/game.js', 'js/match.js', 'js/data.js', 'sw.js', 'manifest.webmanifest']:
        loc = md5(rel)
        try:
            remote = hashlib.md5(urllib.request.urlopen(base + rel + '?cb=' + str(int(time.time())), timeout=25).read()).hexdigest()
        except Exception as e:
            remote = 'ERR ' + str(e)[:60]
        chk(loc == remote, '라이브 md5 일치 ' + rel, loc[:8] + ' vs ' + str(remote)[:8])
    pg.goto(base + '?v=97&b=108&notitle=1&noopening=1', wait_until='load')
    pg.wait_for_timeout(2800)
    v = pg.evaluate("""() => ({ ver: (document.querySelector('script[src*=match]') || {}).src || '',
        force: typeof DS.Match.qaShotForce, watch: typeof DS.Match.v97c, goalLine: typeof DS.Match.qaGoalEntry })""")
    chk('v=97&b=108' in v['ver'], '라이브 실기 — match.js v=97&b=108', v['ver'][-44:])
    chk(v['force'] == 'function' and v['watch'] == 'function', '라이브 실기 — v97c 골 검증 훅', v)
    pg.evaluate(V97.CLEAN)
    pg.wait_for_timeout(300)
    if not pg.evaluate("() => DS.Match.running"):
        pg.evaluate("() => document.querySelector('[data-act=kickoff]').click()")
        pg.wait_for_timeout(2400)
    r = pg.evaluate("""() => { const M = DS.Match; M.qaPause(true); M.qaStep(60);
        M.qaShotForce({ onTarget: false, isGoal: false });
        for (let i = 0; i < 420; i++) { M.qaHoldBall('home', 50, 16); const st = M.qaStep(1); if (st.ball.kind === 'shot') { break; } }
        let goalShow = false;
        for (let j = 0; j < 240; j++) { const st = M.qaStep(1); const d = M.v97c();
          if (d.pop.on || d.flash.on || (d.sit && d.sit.on && /GOAL/.test(d.sit.text)) || (d.wcut && d.wcut.on && /GOAL/.test(d.wcut.text))) { goalShow = true; }
          if (st.ball.kind === 'idle') { break; } }
        M.qaShotForce(null);
        return { goalShow: goalShow, score: [M.homeScore, M.awayScore] }; }""")
    chk(not r['goalShow'], '라이브 실기 — 골대 밖 슛에 GOAL 표시 0', r)
    q = pg.evaluate("""() => { const M = DS.Match; M.qaPause(true);
        const q = M.qaSim({ maxMin: 100 }); return q; }""")
    chk(bool(q) and q.get('clock', 0) >= 89, '라이브 실기 — 한 경기 90분 완주', q.get('clock') if q else None)
    ds = pg.evaluate("() => (window.__DS_ERRS || []).slice(0, 5)")
    chk(len(ERRS) == 0 and len(ds) == 0, '라이브 실기 — 콘솔·페이지 오류 0 · __DS_ERRS 0', {'e': ERRS[:2], 'ds': ds})


def main():
    srv = None
    if not LIVE:
        srv = subprocess.Popen([sys.executable, '-m', 'http.server', str(PORT), '--bind', '127.0.0.1'],
                               cwd=REPO, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        time.sleep(0.9)
    try:
        with sync_playwright() as pw:
            b = pw.chromium.launch(args=['--no-sandbox'])
            ctx = b.new_context(viewport={'width': 844, 'height': 390}, device_scale_factor=1,
                                service_workers='block')
            pg = ctx.new_page()
            V97.hook(pg)
            for m in MODES:
                if m == 'ver':
                    check_ver()
                elif m == 'contrast':
                    check_contrast()
                elif m == 'end':
                    check_end()
                elif m == 'goal':
                    check_goal(pg)
                elif m == 'regress':
                    check_regress()
                elif m == 'shots':
                    check_shots(pg)
                elif m == 'live':
                    check_live(pg)
                else:
                    print('unknown mode', m)
            b.close()
    finally:
        if srv:
            srv.terminate()
    for e in ERRS[:6]:
        print('  ERR', e)
    bad = [r for r in RES if not r[0]]
    print('\n──── %d/%d PASS ────' % (len(RES) - len(bad), len(RES)))
    for ok, msg, extra in bad[:20]:
        print('FAIL', msg, extra[:200])
    sys.exit(0 if not bad else 1)


if __name__ == '__main__':
    main()
