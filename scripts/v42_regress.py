#!/usr/bin/env python3
"""v41 검증 — FA컵 · 시즌 시상식/명예의 전당 · 보드진 목표/라커룸 이벤트 · S매치 챌린지 · 90분 완주 · 회전.

사용:
  python3 scripts/v41_check.py [출력폴더] [all|cup|club|smatch|season|event|match|cupmatch|smmatch|rotate|oldsave|live]

  · cup    : 32강 편성(대진표·우리 상대) · 게이트 개방 · 라운드 통과 상금 · 승부차기 · 우승 트로피
  · club   : 클럽 탭 보드진 목표/트로피/명예의 전당 렌더
  · smatch : 테마 챌린지 4팀 · 주간 챌린지 · 전적/배지 · 테마 경기 cfg
  · season : 38라운드 + FA컵 결산 → 시상식(MVP·득점왕·도움왕·베스트11) → 새 시즌 보드진 보상·명예의 전당
  · event  : 라커룸 이벤트 풀 9종 · 선택 적용
  · match  : 844×390 90분 완주 · fps · 토큰 · 오류
  · rotate : 390×844 세로 회전 안내
  · oldsave: v40 세이브(신규 필드 없음) 로드 보정
  · live   : URL=... 로 라이브 검증

환경: PLAYWRIGHT_BROWSERS_PATH=/workspace/.cache/ms-playwright
      LD_LIBRARY_PATH=/workspace/.cache/syslibs/usr/lib/x86_64-linux-gnu
"""
import json, os, subprocess, sys, time

os.environ.setdefault('PLAYWRIGHT_BROWSERS_PATH', '/workspace/.cache/ms-playwright')
os.environ['LD_LIBRARY_PATH'] = '/workspace/.cache/syslibs/usr/lib/x86_64-linux-gnu' + (
    ':' + os.environ.get('LD_LIBRARY_PATH', ''))
from playwright.sync_api import sync_playwright

ROOT = '/workspace/dot-soccer-v42'
CHROME = '/workspace/.cache/ms-playwright/chromium-1255/chrome-linux64/chrome'
PORT = int(os.environ.get('PORT', '8253'))
OUT = sys.argv[1] if len(sys.argv) > 1 else f'{ROOT}/preview/v42/regress'
MODE = sys.argv[2] if len(sys.argv) > 2 else 'all'
os.makedirs(OUT, exist_ok=True)
LIVE = os.environ.get('URL')
URL = LIVE or f'http://127.0.0.1:{PORT}/index.html?v=42&b=44'
TAG = 'v42-regress-live' if LIVE else 'v42-regress'

srv = None
if not LIVE:
    srv = subprocess.Popen([sys.executable, '-m', 'http.server', str(PORT), '--bind', '127.0.0.1'], cwd=ROOT,
                           stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    time.sleep(1)

res = {'url': URL}
try:
    with sync_playwright() as pw:
        b = pw.chromium.launch(executable_path=CHROME)
        pg = b.new_page(viewport={'width': 844, 'height': 390})
        errs, cons, bad = [], [], []
        pg.on('pageerror', lambda e: errs.append(str(e)[:300]))
        pg.on('console', lambda m: cons.append(m.text[:160]) if m.type == 'error' else None)
        pg.on('response', lambda r: bad.append(f'{r.status} {r.url}') if r.status >= 400 else None)
        pg.goto(URL, wait_until='load')
        pg.evaluate("localStorage.clear()")
        pg.goto(URL, wait_until='load')
        pg.wait_for_timeout(1500)

        res['build'] = pg.evaluate("""() => ({
          game: (document.querySelector('script[src*="game.js"]') || {}).src,
          css: (document.querySelector('link[href*="style.css"]') || {}).href,
          title: document.title,
          sw: (document.querySelector('script') || {}).textContent ? null : null,
          cupApi: typeof DS.game.cup, boardApi: typeof DS.game.board, smatchApi: typeof DS.game.smatch,
          eventPool: DS.game.eventPool().length,
          boards: DS.game.board().length,
          themes: DS.game.smThemes().length,
          pvpApi: typeof DS.Pvp.importSquadCode,
          seedNext: DS.game.cupNext()
        })""")
        # 복귀 유저 상태로 (코치마크·가이드 닫기)
        pg.evaluate("""() => { const S = DS.game.state();
          S.tut = { done: true, step: 0, runs: 1 }; S.guide = { done: {}, open: false, hidden: true };
          DS.game.save(); DS.game.renderAll(); }""")

        if MODE == 'live':
            res['liveCup'] = pg.evaluate("""() => ({
              cupCard: !!document.querySelector('.cup-card'),
              path: Array.from(document.querySelectorAll('.cup-ch')).map(x => x.textContent),
              next: DS.game.cupNext(),
              boards: DS.game.board().map(b => b.label),
              themes: DS.game.smThemes().map(t => t.name + '/' + t.strength + (t.weekly ? '*' : '')),
              events: DS.game.eventPool().length,
              pw: DS.game.teamPower()
            })""")
            pg.evaluate("() => DS.game.act('cupbracket')")
            pg.wait_for_timeout(400)
            res['liveBracket'] = pg.evaluate("() => ({ cols: document.querySelectorAll('.bk-col').length, path: document.querySelectorAll('.bk-prow').length })")
            pg.screenshot(path=f'{OUT}/{TAG}-bracket-844x390.png')
            pg.evaluate("() => { const x = document.querySelector('#modal .x'); if (x) { x.click(); } }")
            pg.wait_for_timeout(300)
            pg.click('.tabbar [data-act=\"tab\"][data-tab=\"club\"]')
            pg.wait_for_timeout(700)
            res['liveClub'] = pg.evaluate("() => ({ board: !!document.querySelector('.bg-row'), trophy: !!document.querySelector('.trophy-card'), hof: !!document.querySelector('.card-head b') })")
            pg.screenshot(path=f'{OUT}/{TAG}-club-844x390.png')
        if MODE in ('all', 'cup'):
            res['cup32'] = pg.evaluate("""() => {
              const c = DS.game.cup(), next = DS.game.cupNext();
              const ties = c.rounds[0];
              return { ties: ties.length, teams: new Set(ties.flatMap(t => [t.h, t.a])).size,
                next: next, oppStrength: DS.TEAMS.filter(t => t.id === (next && next.opp)).map(t => t.strength)[0],
                path: Array.from(document.querySelectorAll('.cup-ch')).map(x => x.textContent) };
            }""")
            res['cupGate'] = pg.evaluate("""() => {
              const out = [];
              for (let i = 0; i < 6; i++) { DS.game.simRound(); out.push({ round: DS.game.state().round, open: (DS.game.cupNext() || {}).open }); }
              return out;
            }""")
            pg.evaluate("() => DS.game.renderAll()")
            pg.wait_for_timeout(250)
            pg.screenshot(path=f'{OUT}/{TAG}-home-cup-card-844x390.png')
            # 통과 상금·팬: 32강 3:0 승리를 직접 넣어 확인
            res['cupWin'] = pg.evaluate("""() => {
              const S = DS.game.state();
              S.round = 0; DS.game.cupInit(); S.round = 6;
              const before = { money: S.money, fans: S.fans };
              const out = DS.game.cupApply(3, 0);
              const c = DS.game.cup();
              return { out: out, before: before, after: { money: S.money, fans: S.fans }, r: c.r, best: c.best,
                nextTies: c.rounds[1].length, nextWin: c.rounds[0][1].win };
            }""")
            # 승부차기: 다음 라운드 1:1 무승부 → PK로 승자 결정
            res['cupPk'] = pg.evaluate("""() => {
              const c = DS.game.cup();
              const out = DS.game.cupApply(1, 1);
              const tie = c.rounds[1].filter(t => t.h === 'me' || t.a === 'me')[0];
              return { out: out, tie: tie, c: { r: c.r, best: c.best, out: c.out } };
            }""")
            # 남은 라운드는 시뮬로 채워 우승/탈락 기록 확인
            res['cupRest'] = pg.evaluate("""() => {
              const log = [];
              for (let i = 0; i < 5; i++) {
                const n = DS.game.cupNext();
                if (!n) { break; }
                log.push({ round: n.round });
                DS.game.state().round = Math.max(DS.game.state().round, n.gate);
                const r = DS.game.cupSim();
                log[log.length - 1].res = r && r.out ? { gf: r.gf, ga: r.ga, won: r.out.won, pk: r.out.pk, prize: r.out.prize } : r;
              }
              const c = DS.game.cup();
              return { log: log, r: c.r, out: c.out, champion: c.champion, trophies: c.trophies, history: c.history };
            }""")
            pg.evaluate("() => DS.game.renderAll()")
            pg.wait_for_timeout(250)
            res['clubCup'] = pg.evaluate("""() => ({
              trophyMeta: (document.querySelector('.trophy-card .meta') || {}).textContent,
              trRows: Array.from(document.querySelectorAll('.tr-row')).map(x => x.textContent)
            })""")
            pg.click('[data-act="cupbracket"]')
            pg.wait_for_timeout(400)
            res['bracket'] = pg.evaluate("""() => ({
              cols: document.querySelectorAll('.bk-col').length,
              ties: document.querySelectorAll('.bk-tie').length,
              meRows: document.querySelectorAll('.bk-tie.me').length,
              sheet: !!document.querySelector('#modal .bk-wrap')
            })""")
            pg.screenshot(path=f'{OUT}/{TAG}-cup-bracket-844x390.png')
            pg.click('#modal [data-act="closemodal"]')
            pg.wait_for_timeout(300)

        if MODE in ('all', 'club'):
            pg.click('.tabbar [data-act="tab"][data-tab="club"]')
            pg.wait_for_timeout(700)
            res['club'] = pg.evaluate("""() => ({
              boardRows: Array.from(document.querySelectorAll('.bg-row')).map(r => ({
                label: (r.querySelector('.bg-top b') || {}).textContent,
                pct: (r.querySelector('.bg-top span') || {}).textContent
              })),
              trophy: !!document.querySelector('.trophy-card'),
              hofCard: !!document.querySelector('.hof-row'),
              hofTitle: (Array.from(document.querySelectorAll('.card-head b')).map(x => x.textContent).filter(t => t.indexOf('명예의 전당') >= 0)),
              scroll: (function () { const m = document.getElementById('main'); return m.scrollHeight - m.clientHeight; })()
            })""")
            pg.screenshot(path=f'{OUT}/{TAG}-club-board-hof-844x390.png')

        if MODE in ('all', 'smatch'):
            pg.click('.tabbar [data-act="tab"][data-tab="smatch"]')
            pg.wait_for_timeout(700)
            res['smatch'] = pg.evaluate("""() => ({
              themes: Array.from(document.querySelectorAll('.theme-card .card-head b')).map(x => x.textContent),
              weekly: (document.querySelector('.th-week') || {}).textContent,
              kpi: Array.from(document.querySelectorAll('.smv .kpi b')).map(x => x.textContent),
              badges: Array.from(document.querySelectorAll('.bdg')).map(x => x.textContent.trim()),
              on: document.querySelectorAll('.bdg.on').length,
              buttons: Array.from(document.querySelectorAll('[data-act="smatchchal"]')).map(x => x.textContent.slice(0, 12))
            })""")
            pg.screenshot(path=f'{OUT}/{TAG}-smatch-themes-844x390.png')
            res['smatchCfg'] = pg.evaluate("""() => {
              const th = DS.game.smThemes()[0];
              const team = { id: th.id, name: th.name, short: '테스트', strength: th.strength,
                emblem: 'star', kit: { shirt: '#7aa832', shorts: '#1b2a20', trim: '#e6ffb8' }, formation: '4-4-2' };
              const q = DS.game.qaCfg('smatch', { team: team, themeId: th.id, weekly: true });
              return { power: q.teamPower, awayPower: q.awayPower, oppStrength: q.oppStrength, formation: q.awayFormation, awayRaw: q.awayRawAvg };
            }""")
            res['pvp'] = pg.evaluate("""() => ({
              presets: DS.game.pvpPresets().length,
              myCode: (DS.game.pvpExport() || {}).code ? String(DS.game.pvpExport().code).slice(0, 8) : null,
              codeLen: String((DS.game.pvpExport() || {}).code || '').length,
              state: DS.game.pvpState(),
              importOk: DS.game.pvpImport(DS.game.pvpExport().code).ok,
              vsUrl: DS.Pvp.codeFromUrl('https://x/?vs=' + encodeURIComponent(DS.game.pvpExport().code)).length > 0
            })""")
            res['smatchRec'] = pg.evaluate("""() => {
              const out = [];
              out.push(DS.game.smatchRecord(true, false, 3, 0, { themeId: 'sm_rookie', weekly: true, oppShort: '루키' }));
              out.push(DS.game.smatchRecord(true, false, 2, 0, { themeId: 'sm_iron', weekly: false, oppShort: '강철' }));
              out.push(DS.game.smatchRecord(true, false, 1, 0, { themeId: 'sm_flame', weekly: false, oppShort: '화염' }));
              out.push(DS.game.smatchRecord(false, false, 0, 2, { themeId: 'sm_legend', weekly: false, oppShort: '레전드' }));
              const m = DS.game.smatch();
              return { out: out, w: m.w, d: m.d, l: m.l, best: m.best, badges: Object.keys(m.badges), weekCleared: m.weekCleared, themeWins: m.themeWins };
            }""")
            pg.evaluate("() => DS.game.renderAll()")
            pg.wait_for_timeout(300)
            res['smatchAfter'] = pg.evaluate("""() => ({ kpi: Array.from(document.querySelectorAll('.smv .kpi b')).map(x => x.textContent), on: document.querySelectorAll('.bdg.on').length, cleared: document.querySelectorAll('.th-clr').length })""")
            pg.screenshot(path=f'{OUT}/{TAG}-smatch-badges-844x390.png')

        if MODE in ('all', 'event'):
            res['events'] = pg.evaluate("() => DS.game.eventPool()")
            res['eventForce'] = pg.evaluate("""() => { DS.game.forceEvent('camp'); DS.game.setTab('home'); return { pending: DS.game.state().events.pending, card: !!document.querySelector('.event-card') }; }""")
            pg.wait_for_timeout(400)
            pg.click('[data-act="eventopen"]')
            pg.wait_for_timeout(350)
            res['eventSheet'] = pg.evaluate("""() => ({ opts: Array.from(document.querySelectorAll('.ev-opt b')).map(x => x.textContent), notes: Array.from(document.querySelectorAll('.ev-opt em')).map(x => x.textContent) })""")
            pg.screenshot(path=f'{OUT}/{TAG}-locker-event-844x390.png')
            res['eventPick'] = pg.evaluate("""() => {
              const S = DS.game.state(); const before = { money: S.money, fans: S.fans, morale: S.morale, cond: S.condition };
              document.querySelector('.ev-opt[data-i="0"]').click();
              return { before: before, after: { money: S.money, fans: S.fans, morale: S.morale, cond: S.condition },
                pending: S.events.pending, log: S.events.log.slice(0, 1), toast: (document.getElementById('toast') || {}).textContent };
            }""")
            pg.wait_for_timeout(400)

        if MODE in ('all', 'season'):
            res['season'] = pg.evaluate("""() => {
              const S = DS.game.state();
              // 우리 스트라이커에게 시즌 기록을 넣어 시상식·명예의 전당 경로를 확인한다
              const st = S.lineup.map(id => S.squad.find(p => p.id === id)).filter(Boolean);
              const star = st.slice().sort((a, b) => DS.ratingOf(b) - DS.ratingOf(a))[0];
              S.stats.by[star.id] = { name: star.name, pos: star.pos, g: 31, a: 7, apps: 34, rt: 7.4 * 34, n: 34 };
              // 남은 리그 라운드를 즉시 결산 (컵은 게이트마다 시뮬)
              let guard = 0;
              while (!S.seasonOver && guard++ < 60) {
                const n = DS.game.cupNext();
                if (n && n.open) { DS.game.cupSim(); }
                DS.game.simRound();
                if (S.events && S.events.pending) { DS.game.pickEvent(0); }
              }
              const rv = DS.game.ensureSeasonReview();
              return {
                seasonOver: S.seasonOver, round: S.round,
                rank: rv.rank, outcome: rv.outcome,
                cup: rv.cup,
                awards: rv.awards ? {
                  mvp: rv.awards.mvp && { name: rv.awards.mvp.name, mine: rv.awards.mvp.mine, ovr: rv.awards.mvp.ovr },
                  scorer: rv.awards.scorer && { name: rv.awards.scorer.name, g: rv.awards.scorer.g, mine: rv.awards.scorer.mine },
                  assist: rv.awards.assist && { name: rv.awards.assist.name, a: rv.awards.assist.a, mine: rv.awards.assist.mine },
                  xi: rv.awards.best11.map(x => x.pos + ' ' + x.name + (x.mine ? '*' : '')),
                  bonus: rv.awards.bonus, ourWins: rv.awards.ourWins
                } : null,
                board: rv.board,
                stats: Object.keys(DS.game.stats().by).length
              };
            }""")
            pg.evaluate("() => DS.game.openSeasonReview()")
            pg.wait_for_timeout(600)
            res['reviewUI'] = pg.evaluate("""() => ({
              awSec: !!document.querySelector('.aw-sec'),
              awRows: Array.from(document.querySelectorAll('.aw-row .aw-nm')).map(x => x.textContent.trim()).slice(0, 4),
              xi: document.querySelectorAll('.aw-pill').length,
              cupRow: Array.from(document.querySelectorAll('.rv-row')).map(x => x.textContent).filter(t => t.indexOf('FA컵') >= 0 || t.indexOf('우리 구단') >= 0),
              boardRows: Array.from(document.querySelectorAll('.rv-sec')).map(s => (s.querySelector('.rv-h') || {}).textContent).filter(Boolean)
            })""")
            pg.screenshot(path=f'{OUT}/{TAG}-season-awards-844x390.png')
            res['nextSeason'] = pg.evaluate("""() => {
              const S = DS.game.state();
              const before = { money: S.money, fans: S.fans, season: S.season, hof: S.hof.length };
              DS.game.newSeason();
              return { before: before, after: { money: S.money, fans: S.fans, season: S.season, hof: S.hof.length },
                board: DS.game.board(), cup: { init: S.cup.init, season: S.cup.season, r: S.cup.r, trophies: S.cup.trophies },
                stats: S.stats.season, hofList: S.hof.slice(0, 3) };
            }""")
            pg.wait_for_timeout(500)
            res['seasonLog'] = pg.evaluate("() => DS.game.state().log.slice(-6)")

        if MODE in ('all', 'oldsave'):
            res['oldsave'] = pg.evaluate("""() => {
              const S = DS.game.state();
              const clone = JSON.parse(JSON.stringify(S));
              ['cup', 'stats', 'hof', 'boardGoals', 'boardSeason', 'sMatch', 'events'].forEach(k => delete clone[k]);
              clone.squad.forEach(p => { delete p.years; delete p.ovrMax; delete p.fromSeason; delete p.awardList; });
              localStorage.setItem('dot-soccer-v3-save', JSON.stringify(clone));
              return { key: true };
            }""")
            pg.reload(wait_until='load')
            pg.wait_for_timeout(1500)
            res['oldsaveLoaded'] = pg.evaluate("""() => {
              const S = DS.game.state();
              return { cupInit: !!(S.cup && S.cup.init), cupSeason: S.cup && S.cup.season, r: S.cup && S.cup.r,
                out: S.cup && S.cup.out, stats: S.stats && S.stats.season, hof: (S.hof || []).length,
                boards: (S.boardGoals || []).length, sMatch: !!S.sMatch, events: !!S.events,
                years: S.squad.slice(0, 2).map(p => p.years), errs: (window.__DS_ERRS || []).length };
            }""")
            pg.screenshot(path=f'{OUT}/{TAG}-oldsave-home-844x390.png')

        if MODE in ('all', 'match', 'live'):
            # 새 세이브로 돌아가 90분 완주
            pg.evaluate("localStorage.clear()")
            pg.goto(URL, wait_until='load')
            pg.wait_for_timeout(1500)
            pg.evaluate("""() => { const S = DS.game.state();
              S.tut = { done: true, step: 0, runs: 1 }; S.guide = { done: {}, open: false, hidden: true };
              DS.game.save(); DS.game.renderAll(); }""")
            pg.click('#screen-home [data-act="kickoff"]')
            pg.wait_for_timeout(2200)
            res['kick'] = pg.evaluate("() => ({ running: DS.Match.running, gap: DS.Match.v33().gap })")
            pg.evaluate("() => DS.Match.setSpeed(1)")
            res['full'] = pg.evaluate("""() => new Promise(resolve => {
              let n = 0, t0 = performance.now(), frames = 0;
              function tick() {
                n++;
                if (n < 80) { requestAnimationFrame(tick); return; }
                frames = n;
                const dt = (performance.now() - t0) / 1000;
                const r = DS.Match.qaSim();
                setTimeout(() => resolve({
                  fps: Math.round(frames / dt * 10) / 10,
                  score: r ? (r.home + ':' + r.away) : null,
                  phase: DS.Match.phase, clock: DS.Match.clock, running: DS.Match.running,
                  tokens: DS.Match.probe ? { ready: DS.Match.probe().view.portraitsReady, total: DS.Match.probe().view.portraitsTotal } : null
                }), 1200);
              }
              requestAnimationFrame(tick);
            })""")
            pg.wait_for_timeout(1500)
            # 하프타임 패널이 남아 있으면 걷어낸 뒤 결과서를 찍는다(스크린샷용)
            pg.evaluate("() => { const el = document.getElementById('m-overlay'); if (el) { el.classList.remove('on'); el.innerHTML = ''; const b = document.getElementById('m-banner'); if (b) { b.className = ''; } } }")
            pg.wait_for_timeout(300)
            res['report'] = pg.evaluate("""() => {
              const S = DS.game.state();
              const m = document.getElementById('modal');
              return { shown: !!(m && m.className.indexOf('on') >= 0), score: S.lastReport && (S.lastReport.homeScore + ':' + S.lastReport.awayScore),
                v40: !!(S.lastReport && S.lastReport.v40), cup: S.lastReport && S.lastReport.cup, sm: S.lastReport && S.lastReport.sm };
            }""")
            # 캡처용: 하프타임 패널이 HUD 틱에 다시 그려질 수 있어 요소를 잠시 숨긴다(게임 상태는 건드리지 않음)
            pg.evaluate("() => { const el = document.getElementById('m-overlay'); if (el) { el.style.display = 'none'; } }")
            pg.wait_for_timeout(350)
            pg.screenshot(path=f'{OUT}/{TAG}-match-report-844x390.png')
            pg.evaluate("() => { const el = document.getElementById('m-overlay'); if (el) { el.style.display = ''; } }")

        if MODE in ('cupmatch', 'smmatch'):
            pg.evaluate("localStorage.clear()")
            pg.goto(URL, wait_until='load')
            pg.wait_for_timeout(1500)
            pg.evaluate("""() => { const S = DS.game.state();
              S.tut = { done: true, step: 0, runs: 1 }; S.guide = { done: {}, open: false, hidden: true }; DS.game.save(); }""")
            if MODE == 'cupmatch':
                pg.evaluate("() => { const S = DS.game.state(); S.round = 6; DS.game.save(); DS.game.renderAll(); }")
                pg.wait_for_timeout(400)
                res['cupBtn'] = pg.evaluate("() => !!document.querySelector('[data-act=\"cupstart\"]')")
                pg.screenshot(path=f'{OUT}/{TAG}-cup-ready-844x390.png')
                pg.click('[data-act="cupstart"]')
            else:
                pg.click('.tabbar [data-act="tab"][data-tab="smatch"]')
                pg.wait_for_timeout(600)
                pg.click('[data-act="smatchchal"]')
            pg.wait_for_timeout(2400)
            res['live'] = pg.evaluate("() => ({ running: DS.Match.running, gap: DS.Match.v33().gap, kind: (DS.game.state().cup || {}).r })")
            res['played'] = pg.evaluate("""() => new Promise(resolve => {
              DS.Match.setSpeed(1);
              const r = DS.Match.qaSim();
              setTimeout(() => resolve({ phase: DS.Match.phase, clock: DS.Match.clock, score: r ? [r.home, r.away] : null }), 1300);
            })""")
            pg.wait_for_timeout(1400)
            res['repCup'] = pg.evaluate("""() => {
              const S = DS.game.state(), r = S.lastReport;
              return { kind: r && r.kind, roundLabel: r && r.roundLabel, competition: r && r.competition,
                cup: r && r.cup, sm: r && r.sm, money: S.money, fans: S.fans, r2: S.cup && S.cup.r,
                sheetHasCup: (document.querySelector('#modal .sheet-body') || {}).textContent ? document.querySelector('#modal .sheet-body').textContent.indexOf('FA컵') >= 0 : false,
                sheetText: ((document.querySelector('#modal .sheet-body') || {}).textContent || '').slice(0, 60),
                smatch: S.sMatch ? { w: S.sMatch.w, l: S.sMatch.l, badges: Object.keys(S.sMatch.badges) } : null,
                stats: Object.keys(DS.game.stats().by).length };
            }""")
            pg.screenshot(path=f'{OUT}/{TAG}-' + ('cup-report' if MODE == 'cupmatch' else 'smatch-report') + '-844x390.png')

        if MODE in ('all', 'rotate', 'live'):
            pg.set_viewport_size({'width': 390, 'height': 844})
            pg.wait_for_timeout(900)
            res['rotate'] = pg.evaluate("""() => { const r = document.getElementById('rotate');
              return r ? { display: getComputedStyle(r).display, opacity: getComputedStyle(r).opacity } : null; }""")
            pg.screenshot(path=f'{OUT}/{TAG}-rotate-390x844.png')

        res['errs'] = errs[:6]
        res['console'] = cons[:8]
        res['bad'] = bad[:8]
        try:
            res['dsErrs'] = pg.evaluate("() => (window.__DS_ERRS || []).slice(0, 6)")
        except Exception:
            res['dsErrs'] = None
        b.close()
finally:
    if srv:
        srv.terminate()
print(json.dumps(res, ensure_ascii=False, indent=1))
