#!/usr/bin/env python3
"""v46 검증 — U-18 유망주 자동 2군 출전 등록 · 아카데미 리그 순위 보상.

사용:
  python3 scripts/v46_check.py [출력폴더] [all|auto|round|manual|reward|reward2|oldsave|ui|rotate|live]
  URL=https://... python3 scripts/v46_check.py [출력폴더] [all|auto|round|reward|live]   # 라이브 검증

  · auto    : 새 세이브 → 아카데미 3명이 S.reserve.ids 에 자동 등록 · 클럽>유소년 카드 '▶' 표시
  · round   : 리그 1라운드 → U-18 경기 자동 진행 · 평점/EXP/순위표 갱신
  · manual  : 유저가 1명 '대기'로 돌리면 ensureYouth 재호출·리렌더·라운드 진행에도 다시 켜지지 않음
  · reward  : 시즌 말 U-18 1위 → 우승 보상 8,000·명성12·코어1·조각2 + 득점왕 +2,000/EXP150
              결산 화면 표시 · 새 시즌 1회 지급 · 중복 지급 없음 · 2~3위/경기없음 경계
  · reward2 : 시즌 말 U-18 2위(다른 구단 득점왕) → 상위권 보상 4,000·명성6·조각1 (코어 없음)
  · oldsave : 옛 세이브(등록 0·경기 0) 1회 보정 / 이미 진행 중인 세이브는 그대로
  · ui      : 클럽>유소년 U-18 카드 · 결산 U-18 블록 레이아웃(가로 넘침 0)
  · rotate  : 390×844 세로 회전 안내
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
OUT = sys.argv[1] if len(sys.argv) > 1 else f'{ROOT}/preview/v46'
MODE = sys.argv[2] if len(sys.argv) > 2 else 'all'
os.makedirs(OUT, exist_ok=True)
LIVE = os.environ.get('URL')
URL = LIVE or f'http://127.0.0.1:{PORT}/index.html?v=46&b=48'
TAG = 'v46-live' if LIVE else 'v46'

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

def boot(pg):
    """세이브 초기화 → 튜토리얼 끔 → 홈(아카데미 3명 생성)."""
    goto(pg)
    pg.evaluate("localStorage.clear()")
    goto(pg)
    pg.evaluate("() => { const S=DS.game.state(); S.tut={done:true,step:0,runs:1}; DS.game.save(); DS.game.renderAll(); }")
    time.sleep(0.4)

def kickoff(pg):
    pg.evaluate("""() => {
      const b = document.querySelector('#screen-home [data-act="kickoff"]') ||
                document.querySelector('[data-act="kickoff"]');
      if (b) b.click();
    }""")
    time.sleep(1.6)
    return pg.evaluate("() => !!(window.DS.Match && DS.Match.running)")

def fps(pg, secs=1.4):
    return pg.evaluate("""(secs) => new Promise((res) => {
      let n = 0, t0 = performance.now();
      const loop = (t) => { n++; if (t - t0 < secs * 1000) { requestAnimationFrame(loop); } else { res(Math.round(n / ((t - t0) / 1000) * 10) / 10); } };
      requestAnimationFrame(loop);
    })""", secs)

def clear_sheet(pg):
    pg.evaluate("() => { const b = document.querySelector('#modal [data-act=\"sheetclose\"], #modal [data-act=\"close\"], #modal .sheet-close'); if (b) b.click(); const m = document.getElementById('modal'); if (m) { setTimeout(() => m.classList.remove('on'), 0); } }")
    time.sleep(0.25)
    pg.evaluate("() => { const m = document.getElementById('modal'); if (m) { m.classList.remove('on'); } }")
    time.sleep(0.15)

def hide_overlay(pg, hide=True):
    pg.evaluate("""(hide) => {
      const ov = document.getElementById('m-overlay'); if (ov) { ov.style.visibility = hide ? 'hidden' : ''; }
      const t = document.getElementById('toast'); if (t && hide) { t.style.visibility = 'hidden'; } else if (t) { t.style.visibility = ''; }
    }""", hide)

def club_card(pg, text):
    """클럽 탭에서 해당 카드를 화면 가운데로 스크롤"""
    pg.evaluate("""(t) => {
      const c = [...document.querySelectorAll('#screen-club .card')].find(x => x.innerText.includes(t));
      if (c) c.scrollIntoView({ block: 'center' });
    }""", text)
    time.sleep(0.35)

def sheet_block(pg, text):
    """결산 시트에서 해당 블록을 가운데로 — 경기 오버레이(하프타임 패널)는 가린다"""
    hide_overlay(pg, True)
    pg.evaluate("""(t) => {
      const m = document.getElementById('modal'); if (m) { m.classList.add('on'); }
      const sh = document.querySelector('#modal .sheet');
      const nodes = [...(sh ? sh.querySelectorAll('.rv-sec') : [])];
      const nd = nodes.find(x => x.innerText.indexOf(t) >= 0);
      if (nd) { nd.scrollIntoView({ block: 'center' }); }
    }""", text)
    time.sleep(0.35)

try:
    with sync_playwright() as pw:
        b = pw.chromium.launch(executable_path=CHROME, args=['--no-sandbox', '--autoplay-policy=no-user-gesture-required'])
        ctx = b.new_context(viewport={'width': 844, 'height': 390}, device_scale_factor=2)
        pg = ctx.new_page()
        pg.on('pageerror', lambda e: ERRS.append(str(e)[:300]))
        pg.on('console', lambda m: ERRS.append('console:' + m.text[:200]) if m.type == 'error' else None)
        pg.on('response', lambda r: BAD.append(str(r.status) + ' ' + r.url) if r.status >= 400 else None)

        boot(pg)

        # ── ① 새 세이브 자동 등록 ──────────────────────────────
        if MODE in ('all', 'auto', 'live'):
            a0 = pg.evaluate("""() => {
              const G = DS.game, S = G.state();
              const y = S.youth.intake, ids = G.reserveIds();
              return {
                intake: y.length, ids: ids.length,
                allIn: y.every(p => ids.indexOf(p.id) >= 0),
                played: G.reservePlayedCount(), autoReg: S.reserve.autoReg,
                log: (S.log || []).filter(l => l.indexOf('U-18') >= 0).slice(-3)
              };
            }""")
            ok('새 세이브 아카데미 3명', a0['intake'] == 3, a0['intake'])
            ok('신규 유망주 전원 U-18 자동 등록', a0['allIn'] and a0['ids'] == a0['intake'], {'ids': a0['ids'], 'intake': a0['intake']})
            ok('자동 등록 로그', any('자동 출전 등록' in l for l in a0['log']), a0['log'])
            pg.evaluate("() => { DS.game.setTab('club'); DS.game.viewClub('youth'); }")
            time.sleep(0.5)
            dom = pg.evaluate("""() => {
              const card = [...document.querySelectorAll('#screen-club .card')].find(x => x.innerText.includes('U-18 2군 리그'));
              const chips = card ? [...card.querySelectorAll('.rvp')] : [];
              const rew = document.querySelector('#screen-club .ac-rew');
              return {
                found: !!card, chips: chips.length, on: chips.filter(c => c.className.indexOf('on') >= 0).length,
                txt: card ? card.innerText.split(String.fromCharCode(10)).join(' ').slice(0, 160) : '',
                rew: rew ? rew.innerText.split(String.fromCharCode(10)).join(' ') : '',
                overflow: document.documentElement.scrollWidth > window.innerWidth + 1
              };
            }""")
            ok('클럽>유소년 U-18 카드 — 3명 출전 등록(▶)', dom['found'] and dom['chips'] == 3 and dom['on'] == 3, {'chips': dom['chips'], 'on': dom['on']})
            ok('U-18 보상 안내 표시', '1위' in dom['rew'] and '8,000' in dom['rew'], dom['rew'][:90])
            ok('가로 넘침 없음(유소년 탭)', dom['overflow'] is False, dom['overflow'])
            hide_overlay(pg, True)
            club_card(pg, 'U-18 2군 리그')
            shot(pg, f'{TAG}-auto-reserve-844x390')
            hide_overlay(pg, False)

        # ── ② 1라운드 → U-18 자동 출전 ─────────────────────────
        if MODE in ('all', 'round', 'live'):
            pg.evaluate("() => { DS.game.setTab('home'); }")
            time.sleep(0.3)
            ok('킥오프 시작', kickoff(pg))
            pg.evaluate("() => { DS.Match.setSpeed(1); DS.Match.setAuto(true); }")
            f1 = fps(pg, 1.4)
            pg.evaluate("() => { DS.Match.setSpeed(3); }")
            pg.evaluate("() => { DS.Match.qaSim({}); }")
            st = None
            for _ in range(30):
                time.sleep(0.6)
                st = pg.evaluate("() => ({phase: DS.Match.phase, clock: DS.Match.clock, run: DS.Match.running})")
                if st['phase'] == 'ended':
                    break
            ok('90분 완주', st and st['phase'] == 'ended' and st['clock'] >= 89, st)
            ok('fps 55+ (×1 실플레이)', f1 >= 55, f1)
            time.sleep(0.8)
            r1 = pg.evaluate("""() => {
              const G = DS.game, S = G.state(), r = S.reserve, last = r.last;
              const L = G.reserveLeague(), me = L.teams.find(t => t.me);
              const intake = S.youth.intake;
              return {
                report: S.lastReport ? {gf: S.lastReport.homeScore, ga: S.lastReport.awayScore} : null,
                played: r.played, ids: r.ids.length,
                me: me ? {p: me.p, w: me.w, d: me.d, l: me.l, pts: me.pts, gf: me.gf, ga: me.ga,
                          rank: L.teams.findIndex(t => t.me) + 1} : null,
                rows: last ? last.rows.map(x => ({id: x.id, name: x.name, rt: x.rating, g: x.goals, exp: x.exp, from: x.ovrFrom, to: x.ovrTo})) : [],
                spot: last ? last.spot : '',
                apps: intake.map(p => ({id: p.id, apps: p.apps || 0, exp: p.exp || 0})),
                aiScorers: Object.keys((L.scorers) || {}).filter(k => L.scorers[k].ai).length,
                top: G.reserveTop(3)
              };
            }""")
            ok('리그 라운드에 U-18 1경기 자동 진행', r1['played'] == 1 and r1['me'] and r1['me']['p'] == 1, {'played': r1['played'], 'me': r1['me']})
            ok('출전 등록 3명 전원 평점·EXP 기록', len(r1['rows']) == 3 and all(x['exp'] > 0 and x['rt'] > 0 for x in r1['rows']), r1['rows'])
            ok('유망주 통산 출전 증가', all(a['apps'] >= 1 for a in r1['apps']), r1['apps'])
            ok('U-18 순위표 문구 갱신', 'U-18' in (r1['spot'] or '') and '경기' in (r1['spot'] or ''), r1['spot'])
            ok('다른 구단 득점자 기록(득점왕 경쟁)', r1['aiScorers'] >= 1, r1['aiScorers'])
            time.sleep(0.4)
            shot(pg, f'{TAG}-round-result-844x390')
            clear_sheet(pg)
            pg.evaluate("() => { DS.game.setTab('club'); DS.game.viewClub('youth'); }")
            time.sleep(0.5)
            u18dom = pg.evaluate("""() => {
              const card = [...document.querySelectorAll('#screen-club .card')].find(x => x.innerText.includes('U-18 2군 리그'));
              const tb = [...document.querySelectorAll('#screen-club .card')].find(x => x.innerText.includes('U-18 아카데미 리그'));
              return {
                reserve: card ? card.innerText.split(String.fromCharCode(10)).join(' ').slice(0, 200) : '',
                rows: tb ? tb.querySelectorAll('tbody tr').length : 0,
                head: tb ? tb.querySelector('.card-head').innerText.split(String.fromCharCode(10)).join(' ') : '',
                sc: tb ? tb.querySelectorAll('.acs-row').length : 0
              };
            }""")
            ok('U-18 카드 최근 경기·순위 표시', 'vs' in u18dom['reserve'] and ':' in u18dom['reserve'], u18dom['reserve'][:120])
            ok('아카데미 리그 표 8팀 · 득점 순위', u18dom['rows'] == 8 and u18dom['sc'] >= 1, {'rows': u18dom['rows'], 'sc': u18dom['sc'], 'head': u18dom['head']})
            hide_overlay(pg, True)
            club_card(pg, 'U-18 2군 리그')
            shot(pg, f'{TAG}-round-u18-844x390')
            club_card(pg, 'U-18 아카데미 리그')
            shot(pg, f'{TAG}-round-academy-844x390')
            hide_overlay(pg, False)

        # ── ③ 수동 대기 존중 ───────────────────────────────────
        if MODE in ('all', 'manual', 'live'):
            m1 = pg.evaluate("""() => {
              const G = DS.game, S = G.state();
              const id = S.youth.intake[0].id, name = S.youth.intake[0].name;
              G.youthReserve(id);                    // 유저가 직접 '대기'로
              const off1 = !G.isReserve(id);
              G.ensureYouth(); G.renderAll();        // 렌더/아카데미 재호출
              const off2 = !G.isReserve(id);
              G.setTab('club'); G.viewClub('youth');
              const card = [...document.querySelectorAll('#screen-club .card')].find(x => x.innerText.includes('U-18 2군 리그'));
              const chips = card ? [...card.querySelectorAll('.rvp')] : [];
              const onChips = chips.filter(c => c.className.indexOf('on') >= 0).length;
              G.simRound();                          // 라운드 진행
              const off3 = !G.isReserve(id);
              const last = S.reserve.last;
              const inLast = last ? last.rows.some(r => r.id === id) : true;
              return { name, off1, off2, off3, ids: G.reserveIds().length, onChips, inLast,
                       round: S.round, played: G.reservePlayedCount() };
            }""")
            ok('수동 대기 전환', m1['off1'] is True, m1)
            ok('ensureYouth·리렌더 후에도 대기 유지', m1['off2'] is True, {'off2': m1['off2']})
            ok('라운드 진행 후에도 대기 유지', m1['off3'] is True and m1['ids'] == 2, {'off3': m1['off3'], 'ids': m1['ids']})
            ok('대기 선수는 U-18 경기 명단에서 제외', m1['inLast'] is False, m1['inLast'])
            ok('카드에서 2명만 ▶', m1['onChips'] == 2, m1['onChips'])
            pg.evaluate("() => { DS.game.setTab('club'); DS.game.viewClub('youth'); }")
            time.sleep(0.5)
            hide_overlay(pg, True)
            club_card(pg, 'U-18 2군 리그')
            shot(pg, f'{TAG}-manual-bench-844x390')
            hide_overlay(pg, False)

        # ── ④ 시즌 말 1위 우승 보상 ────────────────────────────
        if MODE in ('all', 'reward', 'live'):
            rv0 = pg.evaluate("""() => {
              const G = DS.game, S = G.state();
              let guard = 0;
              while (!S.seasonOver && guard++ < 60) {
                const L = G.reserveLeague(), me = L.teams.find(t => t.me);
                if (S.round >= S.fixtures.length - 1) {
                  /* 마지막 라운드 직전: 다른 구단 승점을 0으로 → 우리 U-18 1위.
                     득점왕은 우리 유망주가 다른 구단 1위보다 앞서게 (실제 득점 기반). */
                  L.teams.forEach(t => { if (!t.me) { t.pts = 0; } });
                  const aiBest = Math.max.apply(null, Object.keys(L.scorers).filter(k => L.scorers[k].ai).map(k => L.scorers[k].g).concat([0]));
                  const id = G.reserveIds()[0] || (S.youth.intake[0] && S.youth.intake[0].id);
                  const p = S.youth.intake.find(q => q.id === id);
                  if (id) {
                    L.scorers[id] = L.scorers[id] || { id: id, name: p ? p.name : '유망주', pos: p ? p.pos : 'ST', g: 0, a: 0, n: 1, rt: 6.5 };
                    L.scorers[id].g = aiBest + 12;
                  }
                }
                G.simRound();
              }
              const rv = S.seasonReview;
              return { over: S.seasonOver, rounds: S.round, season: S.season,
                       aca: rv ? rv.academy : null, prize: rv ? rv.prize : 0, outcome: rv ? rv.outcome : '',
                       division: rv ? rv.division : 0, rank: rv ? rv.rank : 0,
                       board: rv ? (rv.board || []).map(x => ({label: x.label, done: x.done, money: x.reward.money, fans: x.reward.fans})) : [],
                       awards: rv && rv.awards ? {money: rv.awards.bonus.money, fans: rv.awards.bonus.fans} : null,
                       money: S.money, fans: S.fans, rep: G.rep().pts, items: G.v42().items,
                       intakeIds: S.youth.intake.map(q => q.id),
                       table: G.academyRewards(),
                       log: (S.log || []).filter(l => l.indexOf('U-18') >= 0).slice(-3) };
            }""")
            aca = rv0['aca'] or {}
            ok('시즌 종료·결산 생성', rv0['over'] and aca != {}, {'rounds': rv0['rounds'], 'season': rv0['season']})
            ok('U-18 결산 — 1경기 이상', aca.get('played') and aca.get('p', 0) > 0, {'p': aca.get('p')})
            ok('U-18 승점 = 3×승 + 1×무 (집계 정합)', aca.get('pts') == (aca.get('w') or 0) * 3 + (aca.get('d') or 0), {'pts': aca.get('pts'), 'w': aca.get('w'), 'd': aca.get('d'), 'l': aca.get('l'), 'p': aca.get('p')})
            ok('U-18 최종 1위', aca.get('rank') == 1 and aca.get('tier') == 'champ', {'rank': aca.get('rank'), 'tier': aca.get('tier')})
            ok('보상표 1위 = 8,000·명성12·코어1·조각2', rv0['table']['champ'] == {'money': 8000, 'rep': 12, 'core': 1, 'shard': 2}, rv0['table']['champ'])
            ok('우승 보상 + 득점왕 2,000', aca.get('reward', {}).get('money') == 10000 and aca.get('reward', {}).get('rep') == 12
               and aca.get('reward', {}).get('core') == 1 and aca.get('reward', {}).get('shard') == 2, aca.get('reward'))
            ok('득점왕 보너스 대상 = 우리 유망주', bool(aca.get('scorerBonus')) and (aca.get('topScorer') or {}).get('ai') is not True and (aca.get('scorerBonus') or {}).get('id') in (rv0.get('intakeIds') or []), aca.get('scorerBonus'))
            ok('아직 미지급(awarded=false)', aca.get('awarded') is False, aca.get('awarded'))
            pg.evaluate("() => { DS.game.openSeasonReview(); }")
            time.sleep(0.6)
            rvd = pg.evaluate("""() => {
              const sh = document.querySelector('#modal .sheet');
              const txt = sh ? sh.innerText.split(String.fromCharCode(10)).join(' ') : '';
              const node = [...(sh ? sh.querySelectorAll('.rv-sec') : [])].find(x => x.innerText.indexOf('U-18') >= 0);
              return { txt: txt.slice(0, 1200), found: !!node,
                       node: node ? node.innerText.split(String.fromCharCode(10)).join(' ') : '',
                       overflow: sh ? sh.scrollWidth > sh.clientWidth + 1 : null };
            }""")
            ok('결산 화면에 U-18 블록', rvd['found'] and '최종 순위' in rvd['node'], rvd['node'][:160])
            ok('결산 화면 — 1위 우승 · 10,000 표시', '1위' in rvd['node'] and '10,000' in rvd['node'] and '우승' in rvd['node'], rvd['node'][:200])
            ok('결산 화면 가로 넘침 없음', rvd['overflow'] is False, rvd['overflow'])
            sheet_block(pg, 'U-18')
            shot(pg, f'{TAG}-season-u18-844x390')
            hide_overlay(pg, False)
            clear_sheet(pg)

            pay = pg.evaluate("""() => {
              const G = DS.game, S = G.state();
              const rv = S.seasonReview, aca = rv.academy;
              const scId = aca.scorerBonus ? aca.scorerBonus.id : '';
              const scP = scId ? S.youth.intake.find(q => q.id === scId) : null;
              const before = { money: S.money, fans: S.fans, rep: G.rep().pts, items: JSON.parse(JSON.stringify(G.v42().items)),
                               scExp: scP ? (scP.expTotal || 0) : -1,
                               preIds: G.reserveIds(), preIntake: S.youth.intake.map(q => q.id) };
              /* 기대값 — newSeason 의 다른 지급 항목까지 같은 식으로 계산 */
              let mExp = rv.prize || 0;
              if (rv.outcome === '승격') mExp += 12000;
              (rv.board || []).forEach(x => { if (x.done) { mExp += x.reward.money; } });
              if (rv.awards) { mExp += rv.awards.bonus.money; }
              mExp += aca.reward.money;
              let repS = 5;
              if (rv.division === 1) { repS += (rv.rank <= 4 ? 25 : (rv.rank <= 10 ? 12 : 4)); }
              if (rv.outcome === '승격') { repS += 20; }
              if (rv.awards) { repS += 15; }
              const repExp = repS + aca.reward.rep;
              G.newSeason();
              const S2 = G.state();
              const after = { money: S2.money, fans: S2.fans, rep: G.rep().pts, items: G.v42().items };
              const dup = G.applyAcademyReward(aca);   // 같은 객체 재지급 시도
              const afterDup = { money: G.state().money, log: (G.state().log || []).slice(-2) };
              return {
                before, after, mExp, repExp, dup,
                dMoney: after.money - before.money, dRep: after.rep - before.rep,
                dCore: after.items.core - before.items.core, dShard: after.items.shard - before.items.shard,
                dFan: after.fans - before.fans,
                scId: scId, dScExp: (() => { const q = scId ? S2.youth.intake.find(x => x.id === scId) : null; return q ? (q.expTotal || 0) - before.scExp : -1; })(),
                dupSame: afterDup.money === after.money,
                season: S2.season, over: S2.seasonOver,
                ids: G.reserveIds().length, intake: S2.youth.intake.length,
                newAllIn: S2.youth.intake.filter(q => before.preIntake.indexOf(q.id) < 0).every(q => G.reserveIds().indexOf(q.id) >= 0),
                newest: S2.youth.intake.filter(q => before.preIntake.indexOf(q.id) < 0).length,
                kept: S2.youth.intake.filter(q => before.preIntake.indexOf(q.id) >= 0).every(q => (before.preIds.indexOf(q.id) >= 0) === (G.reserveIds().indexOf(q.id) >= 0)),
                leagueSeason: G.v44().reserve ? G.v44().reserve.season : 0,
                meP: (() => { const L = G.reserveLeague(); const me = L.teams.find(t => t.me); return me ? me.p : -1; })(),
                log: (S2.log || []).filter(l => l.indexOf('U-18') >= 0).slice(-3)
              };
            }""")
            ok('새 시즌 시작에 U-18 보상 지급(총액 일치)', pay['dMoney'] == pay['mExp'], {'delta': pay['dMoney'], 'expect': pay['mExp'], 'detail': {'prize': rv0['prize'], 'aca': aca.get('reward', {}).get('money'), 'outcome': rv0['outcome']}})
            ok('각성 코어 +1 지급', pay['dCore'] == aca.get('reward', {}).get('core'), {'core': pay['dCore']})
            ok('전술 조각 +2 (+시즌 결산 2) 지급', pay['dShard'] == aca.get('reward', {}).get('shard', 0) + 2, {'shard': pay['dShard']})
            ok('명성 +12 반영', pay['dRep'] == pay['repExp'], {'delta': pay['dRep'], 'expect': pay['repExp']})
            ok('로그에 U-18 1위 우승 · 보상', any('U-18 아카데미 리그 1위' in l and '우승' in l for l in pay['log']), pay['log'])
            ok('득점왕 유망주 EXP +150 지급', pay['dScExp'] == 150, {'id': pay['scId'], 'dExp': pay['dScExp']})
            ok('중복 지급 없음(awarded 재호출 null)', pay['dup'] is None and pay['dupSame'], {'dup': pay['dup'], 'same': pay['dupSame']})
            ok('새 시즌 U-18 리그 초기화', pay['leagueSeason'] == pay['season'] and pay['meP'] == 0, {'season': pay['season'], 'league': pay['leagueSeason'], 'meP': pay['meP']})
            ok('새 시즌 유망주 등록 상태 유지/신규 반영', pay['newAllIn'] is True and pay['kept'] is True, {'ids': pay['ids'], 'intake': pay['intake'], 'new': pay['newest'], 'kept': pay['kept']})
            fill = pg.evaluate("""() => {
              const G = DS.game, S = G.state();
              /* 매각·승격으로 아카데미 자리가 빈 채 새 시즌을 맞은 상황 */
              const keep = S.youth.intake[0];
              S.youth.intake = [keep];
              S.youth.season = S.season - 1;
              const before = G.reserveIds();
              G.ensureYouth();
              const ids = G.reserveIds();
              const fresh = S.youth.intake.filter(p => p.id !== keep.id);
              return { fresh: fresh.length, freshIn: fresh.every(p => ids.indexOf(p.id) >= 0),
                       keepWas: before.indexOf(keep.id) >= 0, keepNow: ids.indexOf(keep.id) >= 0,
                       ids: ids.length, intake: S.youth.intake.length };
            }""")
            ok('아카데미 빈자리 충원 유망주도 자동 등록', fill['fresh'] == 2 and fill['freshIn'] is True and fill['keepWas'] == fill['keepNow'], fill)

            edge = pg.evaluate("""() => {
              const G = DS.game, S = G.state();
              const t = G.academyRewards();
              const b0 = { money: S.money, rep: G.rep().pts, items: JSON.parse(JSON.stringify(G.v42().items)) };
              /* 2~3위 지급 경로 */
              const top3 = G.applyAcademyReward({ played: true, season: S.season, rank: 2, tier: 'top3', p: 12, w: 8, d: 2, l: 2, gf: 30, ga: 12, pts: 26,
                reward: Object.assign({}, t.top3), topScorer: null, scorerBonus: null, awarded: false });
              const a1 = { money: S.money, rep: G.rep().pts, items: G.v42().items };
              /* 경기 없음(개막 전) → 지급 없음 */
              const none = G.applyAcademyReward({ played: true, season: S.season, rank: 1, tier: 'champ', p: 0,
                reward: Object.assign({}, t.champ), awarded: false });
              const a2 = { money: S.money };
              return { top3: !!top3, dMoney: a1.money - b0.money, dRep: a1.rep - b0.rep,
                       dCore: a1.items.core - b0.items.core, dShard: a1.items.shard - b0.items.shard,
                       none: none, noneSame: a2.money === a1.money, table: t.top3 };
            }""")
            ok('2~3위 보상 4,000·명성6·조각1 (코어 없음)', edge['top3'] and edge['dMoney'] == 4000 and edge['dRep'] == 6 and edge['dShard'] == 1 and edge['dCore'] == 0, {'money': edge['dMoney'], 'rep': edge['dRep'], 'shard': edge['dShard'], 'core': edge['dCore']})
            ok('경기 없음(row.p 0)이면 보상 없음', edge['none'] is None and edge['noneSame'], {'none': edge['none']})

        # ── ⑤ 시즌 말 2위 상위권 보상 ──────────────────────────
        if MODE in ('all', 'reward2', 'live'):
            r2 = pg.evaluate("""() => {
              const G = DS.game, S = G.state();
              let guard = 0;
              while (!S.seasonOver && guard++ < 60) {
                const L = G.reserveLeague(), me = L.teams.find(t => t.me);
                const other = L.teams.filter(t => !t.me);
                if (S.round >= S.fixtures.length - 1) {
                  /* 마지막 라운드 직전: 한 구단만 우리보다 승점이 높게 → U-18 2위 */
                  other.forEach((t, i) => { t.pts = i === 0 ? me.pts + 9 : Math.max(0, me.pts - 12); });
                  const myBest = Math.max.apply(null, Object.keys(L.scorers).filter(k => !L.scorers[k].ai).map(k => L.scorers[k].g).concat([0]));
                  Object.keys(L.scorers).forEach(k => { if (L.scorers[k].ai) { L.scorers[k].g = myBest + 15; } });
                }
                G.simRound();
              }
              const rv = S.seasonReview;
              return { aca: rv ? rv.academy : null, table: G.academyRewards() };
            }""")
            a2 = r2['aca'] or {}
            ok('U-18 최종 2위 · 상위권', a2.get('rank') in (2, 3) and a2.get('tier') == 'top3', {'rank': a2.get('rank'), 'tier': a2.get('tier')})
            ok('2~3위 보상 4,000·명성6·조각1', a2.get('reward') == {'money': 4000, 'rep': 6, 'core': 0, 'shard': 1}, a2.get('reward'))
            ok('다른 구단 득점왕 → 득점왕 보너스 없음', a2.get('scorerBonus') is None and bool(a2.get('topScorer')) and a2['topScorer'].get('ai') is True, {'top': a2.get('topScorer'), 'bonus': a2.get('scorerBonus')})
            pg.evaluate("() => { DS.game.openSeasonReview(); }")
            time.sleep(0.5)
            sheet_block(pg, 'U-18')
            shot(pg, f'{TAG}-season-u18-top3-844x390')
            hide_overlay(pg, False)
            clear_sheet(pg)
            pay2 = pg.evaluate("""() => {
              const G = DS.game, S = G.state();
              const aca = S.seasonReview.academy;
              const b = { money: S.money, rep: G.rep().pts, items: JSON.parse(JSON.stringify(G.v42().items)) };
              G.applyAcademyReward(aca);
              return { dMoney: S.money - b.money, dRep: G.rep().pts - b.rep,
                       dCore: G.v42().items.core - b.items.core, dShard: G.v42().items.shard - b.items.shard, awarded: aca.awarded };
            }""")
            ok('2위 실제 지급 — 4,000·명성6·조각1·코어0', pay2['dMoney'] == 4000 and pay2['dRep'] == 6 and pay2['dShard'] == 1 and pay2['dCore'] == 0 and pay2['awarded'] is True, pay2)

        # ── ⑥ 옛 세이브 보정 ───────────────────────────────────
        if MODE in ('all', 'oldsave'):
            raw = pg.evaluate("() => localStorage.getItem(DS.game.saveKey)")
            d = json.loads(raw)
            # (a) v45 세이브: 등록 0 · 경기 0 → 1회 보정
            da = json.loads(json.dumps(d))
            da['reserve'] = {'ids': [], 'log': [], 'last': None, 'played': 0}
            da['reserve'].pop('autoReg', None)
            da['youth']['intake'] = da['youth']['intake'][:3]
            da['youth']['season'] = da['season']
            idsA = [p['id'] for p in da['youth']['intake']]
            ctxA = b.new_context(viewport={'width': 844, 'height': 390}, device_scale_factor=2)
            ctxA.add_init_script("localStorage.setItem('dot-soccer-v3-save', %s)" % json.dumps(json.dumps(da, ensure_ascii=False)))
            pgA = ctxA.new_page()
            pgA.on('pageerror', lambda e: ERRS.append('oldsave:' + str(e)[:200]))
            pgA.goto(URL, wait_until='networkidle')
            time.sleep(1.0)
            oA = pgA.evaluate("""() => {
              const G = DS.game, S = G.state();
              return { ids: G.reserveIds(), intake: S.youth.intake.map(p => p.id), autoReg: S.reserve.autoReg,
                       log: (S.log || []).filter(l => l.indexOf('옛 세이브') >= 0).slice(-2),
                       errs: (window.__DS_ERRS || []).length };
            }""")
            ok('옛 세이브(등록0·경기0) → 유망주 자동 등록', sorted(oA['ids']) == sorted(idsA) and len(oA['ids']) == len(idsA), {'ids': len(oA['ids']), 'intake': len(idsA)})
            ok('옛 세이브 보정 로그', any('옛 세이브 보정' in l for l in oA['log']), oA['log'])
            ok('옛 세이브 로드 오류 0', oA['errs'] == 0, oA['errs'])
            pgA.screenshot(path=f'{OUT}/{TAG}-oldsave-auto-844x390.png')
            ctxA.close()

            # (b) 이미 진행 중(등록·경기 있음) → 건드리지 않는다
            db = json.loads(json.dumps(d))
            keepId = db['youth']['intake'][1]['id'] if len(db['youth']['intake']) > 1 else db['youth']['intake'][0]['id']
            db['reserve'] = {'ids': [keepId], 'log': [], 'last': None, 'played': 7}
            db['reserve'].pop('autoReg', None)
            db['youth']['season'] = db['season']
            ctxB = b.new_context(viewport={'width': 844, 'height': 390}, device_scale_factor=2)
            ctxB.add_init_script("localStorage.setItem('dot-soccer-v3-save', %s)" % json.dumps(json.dumps(db, ensure_ascii=False)))
            pgB = ctxB.new_page()
            pgB.on('pageerror', lambda e: ERRS.append('oldsave2:' + str(e)[:200]))
            pgB.goto(URL, wait_until='networkidle')
            time.sleep(1.0)
            oB = pgB.evaluate("""() => {
              const G = DS.game, S = G.state();
              return { ids: G.reserveIds(), played: G.reservePlayedCount(), errs: (window.__DS_ERRS || []).length,
                       autoReg: S.reserve.autoReg };
            }""")
            ok('진행 중이던 세이브는 그대로(등록 1·경기 7)', oB['ids'] == [keepId] and oB['played'] == 7, oB)
            ok('진행 중 세이브 로드 오류 0', oB['errs'] == 0, oB['errs'])
            ctxB.close()

        # ── ⑦ UI 계측 ──────────────────────────────────────────
        if MODE in ('all', 'ui'):
            pg.evaluate("() => { DS.game.setTab('club'); DS.game.viewClub('youth'); }")
            time.sleep(0.5)
            lay = pg.evaluate("""() => {
              const card = [...document.querySelectorAll('#screen-club .card')].find(x => x.innerText.includes('U-18 2군 리그'));
              const tb = [...document.querySelectorAll('#screen-club .card')].find(x => x.innerText.includes('U-18 아카데미 리그'));
              const rew = document.querySelector('#screen-club .ac-rew');
              const btn = card ? card.querySelector('.rvp') : null;
              return {
                cardH: card ? Math.round(card.getBoundingClientRect().height) : 0,
                tblH: tb ? Math.round(tb.getBoundingClientRect().height) : 0,
                rewH: rew ? Math.round(rew.getBoundingClientRect().height) : 0,
                rewFs: rew ? parseFloat(getComputedStyle(rew).fontSize) : 0,
                btn: btn ? {w: Math.round(btn.getBoundingClientRect().width), h: Math.round(btn.getBoundingClientRect().height)} : null,
                overflow: document.documentElement.scrollWidth > window.innerWidth + 1,
                scroll: document.querySelector('main') ? document.querySelector('main').scrollWidth : 0
              };
            }""")
            ok('U-18 카드 레이아웃 계측', lay['cardH'] > 40 and lay['tblH'] > 60, {'cardH': lay['cardH'], 'tblH': lay['tblH'], 'btn': lay['btn']})
            ok('보상 안내 8.5px 이상', lay['rewFs'] >= 8.5 and lay['rewH'] > 8, {'fs': lay['rewFs'], 'h': lay['rewH']})
            ok('유소년 탭 가로 넘침 없음', lay['overflow'] is False, lay['overflow'])
            hide_overlay(pg, True)
            club_card(pg, 'U-18 2군 리그')
            shot(pg, f'{TAG}-ui-youth-844x390')
            hide_overlay(pg, False)

        # ── ⑧ 세로 회전 ────────────────────────────────────────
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

        # ── 최종 오류 집계 ─────────────────────────────────────
        err = pg.evaluate("() => ({ errs: (window.__DS_ERRS || []).length })")
        ok('pageerror 0', len([e for e in ERRS if not e.startswith('oldsave')]) == 0, ERRS[:3])
        ok('window.__DS_ERRS 0', err['errs'] == 0, err['errs'])
        bad = [x for x in BAD if '/icons/' not in x]
        ok('HTTP 4xx 0', len(bad) == 0, bad[:3])

        ctx.close()
        b.close()
except Exception as e:
    import traceback
    traceback.print_exc()
    ok('하네스 예외 없음', False, str(e)[:300])
finally:
    if srv:
        srv.terminate()

npass = sum(1 for r in RESULTS if r[0])
print('\n%d/%d PASS' % (npass, len(RESULTS)))
if npass != len(RESULTS):
    print('FAILED:')
    for r in RESULTS:
        if not r[0]:
            print(' -', r[1], r[2])
    sys.exit(1)
