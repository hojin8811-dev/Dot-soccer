#!/usr/bin/env python3
"""v40 검증 — 하프타임 팀 토크 · 수석코치 한 줄 총평 · 커스텀 전술 프리셋/내 저장 · 90분 완주 · 회전 안내.

사용:
  python3 scripts/v40_check.py [출력폴더] [all|squad|match|rotate|talk|live]

  · squad  : 마이팀 커스텀 전술 카드의 원터치 프리셋 4종 · [내 저장]/[불러오기] · 844×390 레이아웃 계측
  · talk   : 실제 경기에서 하프타임 패널(수석코치 추천서)의 후반 한마디 선택 → 후반 시작 배너 확인
  · match  : 90분 완주 · 결과서의 수석코치 1줄 총평(.cr1) · 초상화 토큰 · fps · 오류
  · rotate : 390×844 세로 회전 안내
  · live   : URL=... 으로 라이브를 지정하면 같은 검사를 라이브에서 (squad/talk/match 대신 간단 완주)

환경: PLAYWRIGHT_BROWSERS_PATH=/workspace/.cache/pw-browsers
      LD_LIBRARY_PATH=/workspace/.cache/syslibs/usr/lib/x86_64-linux-gnu
"""
import json, os, subprocess, sys, time

os.environ.setdefault('PLAYWRIGHT_BROWSERS_PATH', '/workspace/.cache/pw-browsers')
os.environ['LD_LIBRARY_PATH'] = '/workspace/.cache/syslibs/usr/lib/x86_64-linux-gnu' + (
    ':' + os.environ.get('LD_LIBRARY_PATH', ''))
from playwright.sync_api import sync_playwright

ROOT = '/workspace/dot-soccer-v18'
CHROME = '/workspace/.cache/pw-browsers/chromium-1255/chrome-linux64/chrome'
PORT = int(os.environ.get('PORT', '8250'))
OUT = sys.argv[1] if len(sys.argv) > 1 else f'{ROOT}/preview/v40'
MODE = sys.argv[2] if len(sys.argv) > 2 else 'all'
os.makedirs(OUT, exist_ok=True)
LIVE = os.environ.get('URL')
URL = LIVE or f'http://127.0.0.1:{PORT}/index.html?v=40&b=42'
TAG = 'v40-live' if LIVE else 'v40'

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
          match: (document.querySelector('script[src*="match.js"]') || {}).src,
          game: (document.querySelector('script[src*="game.js"]') || {}).src,
          css: (document.querySelector('link[href*="style.css"]') || {}).href,
          talkApi: typeof DS.Match.teamTalk,
          v40Api: typeof DS.Match.v40,
          levelMax: DS.Pvp && DS.Pvp.LIMITS ? DS.Pvp.LIMITS.levelMax : null,
          powerMax: DS.Pvp && DS.Pvp.LIMITS ? DS.Pvp.LIMITS.powerMax : null,
          legendName: DS.rarityName ? DS.rarityName('legend') : null,
          starterAvg: (function () {
            const S = DS.game.state();
            const st = S.lineup.map(id => S.squad.find(p => p.id === id)).filter(Boolean);
            const sum = st.reduce((a, p) => a + DS.ratingOf(p), 0);
            return { n: st.length, avg: Math.round(sum / st.length * 10) / 10,
                     eun: st.filter(p => p.rarity === 'eun').map(p => p.name + ' ' + DS.ratingOf(p)).join(', ') };
          })(),
          d2: (function () {
            const d = DS.TEAMS.filter(t => t.division === 2).map(t => t.strength);
            return { max: Math.max.apply(null, d), min: Math.min.apply(null, d) };
          })()
        })""")

        # 세이브 준비 (복귀 유저: 코치마크·가이드 닫기)
        pg.evaluate("""() => { const S = DS.game.state();
          S.tut = { done: true, step: 0, runs: 1 }; S.guide = { done: {}, open: false, hidden: true };
          DS.game.save(); DS.game.renderAll(); }""")

        if MODE in ('all', 'squad'):
            pg.click('.tabbar [data-act="tab"][data-tab="squad"]')
            pg.wait_for_timeout(600)
            res['squad'] = pg.evaluate("""() => {
              const right = document.querySelector('.sq-right');
              const r = n => Math.round(n);
              return {
                presets: Array.from(document.querySelectorAll('.ctac-pre-btn')).map(b => b.textContent),
                ctacH: r(document.querySelector('.sq-ctac').getBoundingClientRect().height),
                pitchBottom: r(document.querySelector('.sq-pitch').getBoundingClientRect().bottom),
                benchBottom: r(document.querySelector('.sq-bench').getBoundingClientRect().bottom),
                mainScroll: document.getElementById('main').scrollHeight - document.getElementById('main').clientHeight,
                rightScroll: right.scrollHeight - right.clientHeight,
                svLabel: (document.querySelector('.ctac-sv em') || {}).textContent,
                loadDisabled: !!document.querySelector('[data-act="ctacload"]').disabled
              };
            }""")
            pg.evaluate("() => { const c = document.querySelector('.sq-ctac'); const r = document.querySelector('.sq-right'); if (c && r) { r.scrollTop += c.getBoundingClientRect().top - r.getBoundingClientRect().top - 4; } }")
            pg.wait_for_timeout(300)
            pg.screenshot(path=f'{OUT}/{TAG}-squad-presets-844x390.png')
            # 프리셋 적용
            pg.click('[data-act="ctacpreset"][data-k="high"]')
            pg.wait_for_timeout(350)
            res['presetHigh'] = pg.evaluate("() => ({ ctac: DS.game.state().ctac, toast: (document.getElementById('toast')||{}).textContent })")
            pg.screenshot(path=f'{OUT}/{TAG}-squad-preset-applied-844x390.png')
            # 내 저장 → 새로고침 후 유지
            pg.click('[data-act="ctacsave"]')
            pg.wait_for_timeout(350)
            res['saved'] = pg.evaluate("() => DS.game.state().ctacSave")
            pg.reload(wait_until='load')
            pg.wait_for_timeout(1400)
            pg.click('.tabbar [data-act="tab"][data-tab="squad"]')
            pg.wait_for_timeout(500)
            res['afterReload'] = pg.evaluate("""() => ({
              ctac: DS.game.state().ctac, saved: DS.game.state().ctacSave,
              svLabel: (document.querySelector('.ctac-sv em') || {}).textContent,
              loadDisabled: !!document.querySelector('[data-act="ctacload"]').disabled
            })""")
            pg.click('[data-act="ctacpreset"][data-k="std"]')
            pg.wait_for_timeout(300)
            pg.click('[data-act="ctacload"]')
            pg.wait_for_timeout(350)
            res['loadedBack'] = pg.evaluate("() => DS.game.state().ctac")
            pg.click('[data-act="ctacpreset"][data-k="std"]')
            pg.wait_for_timeout(300)

        if MODE in ('all', 'talk', 'match', 'live'):
            pg.click('.tabbar [data-act="tab"][data-tab="home"]')
            pg.wait_for_timeout(400)
            pg.click('#screen-home [data-act="kickoff"]')
            pg.wait_for_timeout(2200)
            res['kick'] = pg.evaluate("() => ({ gap: DS.Match.v33().gap, running: DS.Match.running, talk: DS.Match.talkState() })")
            # 배속 ×3 → 하프타임까지 (~18초)
            pg.evaluate("() => DS.Match.setSpeed(3)")
            got_half = False
            try:
                pg.wait_for_selector('#m-overlay.on .adv-panel, #m-overlay.on .sub-panel', timeout=60000)
                got_half = True
            except Exception:
                got_half = False
            res['halftime_open'] = got_half
            if got_half:
                res['talkRow'] = pg.evaluate("""() => {
                  const box = document.querySelector('.tt-box');
                  const btns = Array.from(document.querySelectorAll('.tt-btn')).map(b => ({ k: b.getAttribute('data-k'), name: b.textContent.trim(), on: b.classList.contains('on') }));
                  const panel = document.querySelector('#m-overlay .adv-panel') ? 'adv' : 'sub';
                  return { panel: panel, hasBox: !!box, boxH: box ? Math.round(box.getBoundingClientRect().height) : 0, btns: btns,
                           scroll: (function (p) { return p ? { sh: p.scrollHeight, ch: p.clientHeight } : null; })(document.querySelector('#m-overlay .adv-panel, #m-overlay .sub-panel')) };
                }""")
                pg.screenshot(path=f'{OUT}/{TAG}-halftime-talk-844x390.png')
                pg.click('.tt-btn[data-k="encourage"]')
                pg.wait_for_timeout(450)
                res['talkPick'] = pg.evaluate("() => ({ state: DS.Match.talkState(), onBtn: (document.querySelector('.tt-btn[data-k=encourage]')||{}).className, toast: (document.getElementById('toast')||{}).textContent })")
                pg.screenshot(path=f'{OUT}/{TAG}-halftime-talk-picked-844x390.png')
                # 후반 시작 — 클릭 직전/직후 체력을 같은 틱에서 재서 격려(+3)를 결정적으로 확인한다
                pg.evaluate("""() => { const t = document.getElementById('toast'); if (t) { t.className = 'toast'; t.textContent = ''; } }""")
                res['secondHalf'] = pg.evaluate("""() => {
                  const M = DS.Match;
                  if (M.setSpeed) { M.setSpeed(1); }
                  const before = M.probe().home.map(p => p.stam);
                  const b = document.querySelector('[data-act="advstart"]') || document.querySelector('[data-act="halftime2"]');
                  const act = b ? b.getAttribute('data-act') : null;
                  if (b) { b.click(); }
                  const after = M.probe().home.map(p => p.stam);
                  return { act: act, stamBefore: before, stamAfter: after, dStam: after.map((v, i) => v - before[i]),
                    banner: (document.getElementById('m-banner') || {}).textContent,
                    bannerOn: (document.getElementById('m-banner') || {}).className,
                    talk: M.talkState(), clock: Math.round(M.clock),
                    overlayOn: (document.getElementById('m-overlay') || {}).className };
                }""")
                pg.wait_for_timeout(700)
                pg.screenshot(path=f'{OUT}/{TAG}-second-half-banner-844x390.png')
            # 90분 완주 (하프타임을 이미 통과했으면 남은 시간만)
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
                  fps: Math.round(frames / dt * 10) / 10, res: r, v40: DS.Match.v40(),
                  phase: DS.Match.phase, clock: DS.Match.clock, running: DS.Match.running,
                  tokens: (DS.Match.probe ? { ready: DS.Match.probe().view.portraitsReady, total: DS.Match.probe().view.portraitsTotal } : null)
                }), 1100);
              }
              requestAnimationFrame(tick);
            })""")
            pg.wait_for_timeout(1600)
            res['report'] = pg.evaluate("""() => {
              const S = DS.game.state();
              ['m-overlay'].forEach(id => { const el = document.getElementById(id); if (el) { el.classList.remove('on'); el.innerHTML = ''; } });
              const m = document.getElementById('modal');
              if (m) { m.className = ''; m.innerHTML = ''; }
              if (S.lastReport) { DS.game.showReport(S.lastReport); }
              const box = document.querySelector('#modal .cr1');
              const S2 = DS.game.state();
              return {
                shown: !!box,
                text: box ? box.querySelector('.cr1-tx').textContent : null,
                chips: box ? Array.from(box.querySelectorAll('.cr1-ch')).map(c => c.textContent) : null,
                reportV40: S.lastReport ? (S.lastReport.v40 || null) : null,
                score: S.lastReport ? (S.lastReport.homeScore + ':' + S.lastReport.awayScore) : null,
                goals: S.lastReport ? S.lastReport.goals.map(g => g.side + g.min) : null
              };
            }""")
            pg.wait_for_timeout(700)
            pg.screenshot(path=f'{OUT}/{TAG}-result-coachline-844x390.png')
            # 결과서 상단으로 스크롤해 코치 한 줄이 첫 화면에 보이는지
            pg.evaluate("""() => { const sh = document.querySelector('#modal .sheet'); if (sh) { sh.scrollTop = 0; } }""")
            pg.wait_for_timeout(300)
            pg.screenshot(path=f'{OUT}/{TAG}-result-top-844x390.png')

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
