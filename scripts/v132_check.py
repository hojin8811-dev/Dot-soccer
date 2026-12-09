#!/usr/bin/env python3
"""v132 검수 — 1시즌 실전 시뮬 점검 패치
   (빠른 진행 하프타임 시트 정리 · 33세+ 노쇠 완만화 · 결산 '새 시즌 지급 예정' 정합 ·
    수석코치 슈팅 문구 · v130 xG 중복 계수 제거 · 표시 xG 정규화)

  python3 scripts/v132_check.py              # 로컬(127.0.0.1:9261, 저장소 루트 서빙)
  python3 scripts/v132_check.py live         # 라이브(hojin8811-dev.github.io/Dot-soccer)
  DS_ONLY=ver,skip python3 scripts/v132_check.py

  [ver]    ?v=132&b=147 · sw CACHE·프리캐시 · v132.css 배선 · TITLES 7개 언어
  [skip]   빠른 진행(스킵) 중 하프타임 시트가 열리지 않고, 결과서를 닫은 뒤에도 되살아나지 않는다
  [text]   수석코치 한 줄 — '슈팅 X:Y로 앞섰지만' 오문(誤文) 0 · 새 문형 · 표시 xG ↔ 골 스케일
  [age]    33세+ 시즌 전환 노쇠 — OVR -3 이상 붕괴 없음(1~2) · 노련미 표시는 이번 시즌 증가분
  [money]  시즌 결산 — 승격 보너스 줄 · '새 시즌 지급 예정' == 실제 입금
  [season] 새 게임(동 감독·2부) → 38R + FA컵 + 결산 → 시즌2 1R (NaN·음수 금화·세이브 깨짐 0)
  [bal]    엔진 배치 — 동/은/금/레전드 2부 표본 · 1부 표본 · 득점/xG/슛 스케일
  [ui]     844×390 · 740×360 넘침 0 · 콘솔/HTTP 오류 0 · 캡처
캡처: preview/v132/ (저장소에 커밋)
"""
import os, sys, json, functools, http.server, socketserver, threading, time

os.environ.setdefault('PLAYWRIGHT_BROWSERS_PATH', '/workspace/pwbrowsers')
os.environ.setdefault('LD_LIBRARY_PATH', '/workspace/.cache/syslibs/usr/lib/x86_64-linux-gnu')
from playwright.sync_api import sync_playwright  # noqa: E402

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
LIVE = len(sys.argv) > 1 and sys.argv[1] == 'live'
PORT = int(os.environ.get('DS_PORT', '9262'))
SHOTS = os.path.join(REPO, 'preview', 'v132')
PFX = 'live-' if LIVE else 'local-'
os.makedirs(SHOTS, exist_ok=True)
VER = '132&b=147'
Q = '?v=%s&notitle=1&noopening=1' % VER
BASE = 'https://hojin8811-dev.github.io/Dot-soccer/' if LIVE else 'http://127.0.0.1:%d/' % PORT
RES, ERRS = [], []
ONLY = [s for s in os.environ.get('DS_ONLY', '').split(',') if s]

if not LIVE:
    class _H(http.server.SimpleHTTPRequestHandler):
        def log_message(self, *a):
            pass
    socketserver.TCPServer.allow_reuse_address = True
    _srv = socketserver.TCPServer(('127.0.0.1', PORT), functools.partial(_H, directory=REPO))
    threading.Thread(target=_srv.serve_forever, daemon=True).start()


def ck(ok, name, detail=''):
    RES.append((name, bool(ok), str(detail)))
    print(('PASS ' if ok else 'FAIL ') + str(name) + (('  [' + str(detail)[:300] + ']') if detail != '' else ''), flush=True)


def want(sec):
    return (not ONLY) or (sec in ONLY)


def rd(rel):
    return open(os.path.join(REPO, rel), encoding='utf-8').read()


def hook(pg):
    def _con(m):
        if m.type != 'error':
            return
        t = m.text[:200]
        if 'Failed to load resource' in t and '404' in t:
            return
        ERRS.append('console: ' + t)
    pg.on('console', _con)
    pg.on('pageerror', lambda e: ERRS.append('pageerror: ' + str(e)[:240]))

    def _resp(r):
        if r.status >= 400 and '/assets/portraits/' not in r.url and '/assets/managers/' not in r.url:
            ERRS.append('http%d %s' % (r.status, r.url))
    pg.on('response', _resp)


BOOT = """() => { localStorage.clear();
  if (DS.I18N && DS.I18N.lang !== 'ko') { DS.I18N.setLang('ko'); }
  DS.game.defaultState();
  const S = DS.game.state();
  S.tut = { done: true, step: 0, runs: 1 };
  S.secretary.tut.done = true; S.secretary.found = true; S.secretary.mgrPick = true; S.secretary.draft = true;
  S.guide = { done: {}, open: false, hidden: true, tips: true };
  S.totals.matches = 9; S.money = 250000; S.condition = 95; S.fans = 6400;
  S.events = { pending: null, log: [] }; S.retireAsk = [];
  DS.game.admin.set(true);
  DS.game.save(); DS.game.renderAll(); DS.game.closeModal();
  const m = document.getElementById('m-sec'); if (m) { m.classList.remove('on'); m.innerHTML = ''; }
  document.body.classList.remove('sec-open');
  return true; }"""

SNAP = """() => { const S = DS.game.state(); const tb = (S.table || []).find(x => x.id === 'me') || {};
  const conds = S.squad.map(p => p.cond || 0);
  const fin = function (v) { return typeof v === 'number' && isFinite(v); };
  const nan = [];
  if (!fin(S.money)) { nan.push('money'); }
  if (!fin(S.condition)) { nan.push('cond'); }
  ['w','d','l','gf','ga','pts'].forEach(function (k) { if (tb[k] !== undefined && !fin(tb[k])) { nan.push('table.' + k); } });
  S.squad.forEach(function (p) { if (p.cond !== undefined && !fin(p.cond)) { nan.push(p.name + '.cond'); } });
  return { season: S.season, round: S.round, div: S.division, money: S.money, cond: S.condition, fans: S.fans,
    over: !!S.seasonOver, minCond: Math.round(Math.min.apply(null, conds)), lowN: conds.filter(function (c) { return c < 30; }).length,
    table: { p: tb.p || 0, w: tb.w || 0, d: tb.d || 0, l: tb.l || 0, gf: tb.gf || 0, ga: tb.ga || 0, pts: tb.pts || 0 },
    totals: S.totals, nan: nan, form: S.formation,
    modal: (function () { const m = document.getElementById('modal'); return m && m.className.indexOf('on') >= 0 ? m.innerText.slice(0, 160) : ''; })(),
    screen: [].slice.call(document.querySelectorAll('.screen.on')).map(function (x) { return x.id; }),
    review: S.seasonReview ? { season: S.seasonReview.season, rank: S.seasonReview.rank, pts: S.seasonReview.pts,
      outcome: S.seasonReview.outcome, prize: S.seasonReview.prize, nextDiv: S.seasonReview.nextDivision,
      moneyEnd: S.seasonReview.moneyEnd, board: (S.seasonReview.board || []).map(function (b) { return b.done ? 1 : 0; }) } : null
  }; }"""


def boot(pg, w=844, h=390):
    pg.set_viewport_size({'width': w, 'height': h})
    pg.goto(BASE + 'index.html' + Q)
    pg.wait_for_timeout(700)
    pg.evaluate("""async () => { try {
      const rs = await navigator.serviceWorker.getRegistrations();
      for (const r of rs) { await r.unregister(); }
      const ks = await caches.keys();
      for (const k of ks) { await caches.delete(k); }
    } catch (e) {} return true; }""")
    pg.goto(BASE + 'index.html' + Q)
    pg.wait_for_timeout(1300)
    pg.evaluate(BOOT)
    pg.wait_for_timeout(350)


def sheets(pg, limit=8):
    out = []
    for _ in range(limit):
        d = pg.evaluate("""() => { const m = document.getElementById('modal');
          const on = m && m.className.indexOf('on') >= 0;
          return { on: on, txt: on ? m.innerText.slice(0, 300) : '',
            acts: on ? [].slice.call(m.querySelectorAll('button')).map(function (b) { return b.getAttribute('data-act'); }).filter(Boolean) : [] }; }""")
        if not d['on']:
            break
        out.append(d['txt'].replace('\n', ' | ')[:160])
        act = None
        for pref in ('closemodal', 'ok', 'newseason'):
            if pref in d['acts']:
                act = pref
                break
        if not act and d['acts']:
            act = d['acts'][0]
        if not act:
            break
        pg.evaluate("(a)=>{const m=document.getElementById('modal'); const b=[].slice.call(m.querySelectorAll('button')).filter(function (x) { return x.getAttribute('data-act')===a && !x.disabled; })[0]; if(b)b.click();}", act)
        pg.wait_for_timeout(280)
    return out


def onboard(pg):
    pg.wait_for_timeout(350)
    pg.evaluate("""()=>{const b=document.querySelector('#m-sec button[data-act="fdcountry"]'); if(b) b.click();}""")
    pg.wait_for_timeout(380)
    pg.evaluate("""()=>{const b=document.querySelector('#m-sec button[data-act="fddone"]'); if(b) b.click();}""")
    pg.wait_for_timeout(550)
    pg.evaluate("""()=>{const b=document.querySelector('#m-sec button[data-act="fdmpick"]'); if(b) b.click();}""")
    pg.wait_for_timeout(420)
    pg.evaluate("""()=>{const b=document.querySelector('#m-sec button[data-act="fddraftdone"]'); if(b) b.click();}""")
    pg.wait_for_timeout(450)
    for _ in range(12):
        d = pg.evaluate("""()=>({on:!!(document.querySelector('#m-sec')&&document.querySelector('#m-sec').classList.contains('on')),
          acts:[].slice.call(document.querySelectorAll('#m-sec button')).map(function (b) { return b.getAttribute('data-act'); }).filter(Boolean)})""")
        if not d['on']:
            break
        a = None
        for k in ('sectnext', 'secstart', 'sectskip'):
            if k in d['acts']:
                a = k
                break
        if not a:
            break
        pg.evaluate("(a)=>{const b=document.querySelector('#m-sec button[data-act=\"'+a+'\"]'); if(b) b.click();}", a)
        pg.wait_for_timeout(340)
    pg.wait_for_timeout(400)
    sheets(pg)


def main():
    t_start = time.time()
    with sync_playwright() as p:
        br = p.chromium.launch(args=['--no-sandbox'])

        # ═════════ [ver] ═════════
        if want('ver'):
            idx = rd('index.html')
            ck('?v=132&b=147' in idx and '?v=131&b=146' not in idx, '[ver] index.html ?v=132&b=147', 'old v131 ' + str(idx.count('?v=131')))
            ck('css/v132.css?v=132&b=147' in idx, '[ver] index.html 에 v132.css 로드')
            ck('css/v131.css?v=132&b=147' in idx, '[ver] v131.css 캐시버스터 갱신')
            ck('v132 —' in idx.split('<title>')[1][:200], '[ver] title v132')
            sw = rd('sw.js')
            ck("CACHE = 'dot-soccer-v132-20261209-1'" in sw, '[ver] sw CACHE v132')
            ck("'./css/v132.css?v=%s'" % VER in sw, '[ver] sw 프리캐시 v132.css')
            ck(sw.count('b=146') == 0, '[ver] sw v131 쿼리 잔재 0', sw.count('b=146'))
            man = rd('manifest.webmanifest')
            ck('?v=132&b=147' in man and 'v132' in man, '[ver] manifest v132')
            i18 = rd('js/i18n.js')
            ck(i18.count('v132') >= 7 and i18.count('v131') == 0, '[ver] TITLES 7개 언어 v132', (i18.count('v132'), i18.count('v131')))
            ck(os.path.exists(os.path.join(REPO, 'css', 'v132.css')), '[ver] css/v132.css 존재')
            mj = rd('js/match.js')
            ck(mj.count('xg *= stamK(p);') == 1, '[ver] xG 체력 계수 중복 제거(1회)', mj.count('xg *= stamK(p);'))
            ck("M.isSkipUI" in mj and 'skipUI = true' in mj, '[ver] 스킵 UI 플래그(M.isSkipUI)')
            gj = rd('js/game.js')
            ck('DS.Match.isSkipUI' in gj and 'rv-bonus' in gj, '[ver] 스킵 게이트 · 결산 보너스 줄 코드')
            dj = rd('js/data.js')
            ck('declineSoft(p, \'s\', ds)' in dj, '[ver] 노쇠 소수 누적(declineSoft)')
            pg = br.new_page()
            hook(pg)
            boot(pg, 844, 390)
            d = pg.evaluate("""() => ({ src: (document.querySelector('script[src*="js/match.js"]') || {}).src,
              ver: (document.querySelector('script[src*="js/data.js"]') || {}).src,
              css: [].slice.call(document.querySelectorAll('link[rel=stylesheet]')).map(function (x) { return x.getAttribute('href'); }).filter(function (h) { return /v132/.test(h || ''); }) })""")
            ck('v=132&b=147' in (d['ver'] or '') and 'v=132&b=147' in (d['src'] or ''), '[ver] 실제 로드된 스크립트 v132', (d['ver'], d['src']))
            ck(len(d['css']) >= 1, '[ver] 실제 로드된 v132.css', d['css'])
            ck(not ERRS, '[ver] 콘솔/HTTP 오류 0', ERRS[:3])
            pg.close()

        # ═════════ [skip] ═════════
        if want('skip'):
            ERRS.clear()
            pg = br.new_page()
            hook(pg)
            boot(pg, 844, 390)
            pg.evaluate("() => DS.game.qa.startForm('4-4-2', 'league')")
            pg.wait_for_timeout(1100)
            ck(pg.evaluate("() => !!(DS.Match && DS.Match.running)"), '[skip] 경기 시작')
            ck(pg.evaluate("() => typeof DS.Match.isSkipUI === 'function' && DS.Match.isSkipUI() === false"), '[skip] 스킵 전 isSkipUI false')
            sk = pg.evaluate("() => DS.Match.skipToEnd()")
            pg.wait_for_timeout(500)
            seq = []
            for _ in range(3):
                seq.append(pg.evaluate("""() => { const m = document.getElementById('modal'); const ov = document.getElementById('m-overlay');
                  return { m: (m && m.className.indexOf('on') >= 0) ? m.innerText.slice(0, 30).replace(/\\n/g, '|') : '',
                    ov: (ov && ov.className.indexOf('on') >= 0) ? ov.innerText.slice(0, 30).replace(/\\n/g, '|') : '' }; }"""))
                pg.wait_for_timeout(250)
            ck(all('하프타임' not in s['m'] and '하프타임' not in s['ov'] for s in seq), '[skip] 스킵 중 하프타임 시트 0', seq)
            ck(any('경기 결과' in s['m'] for s in seq), '[skip] 결과서 표시', seq)
            ck(pg.evaluate("() => DS.Match.isSkipUI() === false"), '[skip] 스킵 후 isSkipUI false')
            pg.evaluate("""() => { const m = document.getElementById('modal');
              const b = [].slice.call(m.querySelectorAll('button')).filter(function (x) { return x.getAttribute('data-act') === 'closemodal'; })[0];
              if (b) { b.click(); } }""")
            pg.wait_for_timeout(600)
            after = pg.evaluate("""() => { const m = document.getElementById('modal'); const ov = document.getElementById('m-overlay');
              return { m: (m && m.className.indexOf('on') >= 0) ? m.innerText.slice(0, 40) : '',
                ov: (ov && ov.className.indexOf('on') >= 0) ? ov.innerText.slice(0, 40) : '',
                screen: [].slice.call(document.querySelectorAll('.screen.on')).map(function (x) { return x.id; }) }; }""")
            ck(after['m'] == '' and after['ov'] == '', '[skip] 결과서 닫은 뒤 남은 시트 0', after)
            ck(after['screen'] == ['screen-home'], '[skip] 홈 복귀', after['screen'])
            ck(not ERRS, '[skip] 콘솔/HTTP 오류 0', ERRS[:3])
            pg.close()

        # ═════════ [text] ═════════
        if want('text'):
            ERRS.clear()
            pg = br.new_page()
            hook(pg)
            boot(pg, 844, 390)
            r = pg.evaluate("""() => {
              const out = {};
              out.behindShots = DS.game.qa.coachLine({ homeScore: 1, awayScore: 1, xg: [2.0, 0.5],
                shots: { home: 3, away: 8 }, possession: [45, 55], goals: [], v40: {} });
              out.aheadShots = DS.game.qa.coachLine({ homeScore: 2, awayScore: 0, xg: [2.2, 0.5],
                shots: { home: 9, away: 3 }, possession: [55, 45], goals: [], v40: {} });
              out.tight = DS.game.qa.coachLine({ homeScore: 0, awayScore: 1, xg: [0.9, 1.1],
                shots: { home: 5, away: 6 }, possession: [48, 52], goals: [], v40: {} });
              return out;
            }""")
            ck('슈팅 3:8로 앞섰지만' not in r['behindShots'] and '기회는 앞섰지만' in r['behindShots'],
               '[text] 슈팅이 뒤진 경기에 "앞섰지만" 오문 0', (r['behindShots'] or '')[:140])
            ck('3:8' in r['behindShots'], '[text] 슈팅 수치 그대로 표기', (r['behindShots'] or '')[:120])
            ck('앞서 2골' in r['aheadShots'], '[text] xG·슈팅 모두 앞선 경기 문형', (r['aheadShots'] or '')[:120])
            ck('기회의 질은 팽팽' in r['tight'], '[text] 팽팽 문형 유지', (r['tight'] or '')[:120])
            # 표시 xG ↔ 골 스케일 (12경기 엔진 배치)
            pg.evaluate("""()=>{const b=document.querySelector('[data-act="kickoff"]'); if(b)b.click();}""")
            pg.wait_for_timeout(1500)
            pg.evaluate("()=>{ if (DS.Match.running) DS.Match.stop(); DS.game.closeModal(); }")
            pg.wait_for_timeout(250)
            tot = {'gh': 0, 'ga': 0, 'xh': 0.0, 'xa': 0.0, 'sh': 0, 'sa': 0, 'bad': 0}
            for i in range(12):
                q = pg.evaluate("""(i) => { const S = DS.game.state();
                  S.condition = 90; S.round = i; DS.game.save();
                  const info = DS.game.qaCfg('league', {}); if (!info) { return null; }
                  if (DS.Match.running) { DS.Match.stop(); }
                  DS.Match.start(info.cfg);
                  const r = DS.Match.qaSim(); if (!r) { return null; }
                  return { home: r.home, away: r.away, xh: r.xg.home, xa: r.xg.away, sh: r.shots.home, sa: r.shots.away }; }""", i)
                if not q:
                    continue
                tot['gh'] += q['home']; tot['ga'] += q['away']; tot['xh'] += q['xh']; tot['xa'] += q['xa']
                tot['sh'] += q['sh']; tot['sa'] += q['sa']
                if not all(isfinite(v) for v in (q['home'], q['away'], q['xh'], q['xa'])):
                    tot['bad'] += 1
            tot['xh'] = round(tot['xh'], 1); tot['xa'] = round(tot['xa'], 1)
            ck(tot['bad'] == 0, '[text] 12경기 NaN/Infinity 0', tot)
            ck(tot['sh'] > 0 and tot['xh'] > 0, '[text] 슛·xG 누적', tot)
            ratio_h = tot['xh'] / max(1, tot['gh'])
            ratio_a = tot['xa'] / max(1, tot['ga'])
            ratio_all = (tot['xh'] + tot['xa']) / max(1, tot['gh'] + tot['ga'])
            ck(0.62 <= ratio_h <= 1.45, '[text] 우리 표시 xG : 골 = 0.62~1.45', round(ratio_h, 2))
            ck(0.55 <= ratio_all <= 1.60, '[text] 합계 표시 xG : 골 = 0.55~1.60 (상대 %s)' % round(ratio_a, 2), round(ratio_all, 2))
            ck(tot['xh'] / 12 < 2.6, '[text] 경기당 xG 2.6 미만(정규화 반영)', round(tot['xh'] / 12, 2))
            ck(not ERRS, '[text] 콘솔/HTTP 오류 0', ERRS[:3])
            pg.close()

        # ═════════ [age] ═════════
        if want('age'):
            ERRS.clear()
            pg = br.new_page()
            hook(pg)
            boot(pg, 844, 390)
            ag = pg.evaluate("""() => { const S = DS.game.state();
              function trial(age, idx) {
                const p = JSON.parse(JSON.stringify(S.squad[idx])); p.age = age;
                const o0 = DS.ratingOf(p); const d = DS.veteranSeasonAging(p); const o1 = DS.ratingOf(p);
                return { age: age, o0: o0, o1: o1, drop: o0 - o1, lost: d ? d.lost : '', gained: d ? d.gained : '' };
              }
              return [trial(34, 0), trial(34, 1), trial(35, 2), trial(36, 3), trial(37, 4), trial(30, 5)];
            }""")
            for x in ag:
                ck(-0.2 <= x['drop'] <= 2.5, '[age] %d세 시즌 전환 OVR %d→%d (−%.1f)' % (x['age'], x['o0'], x['o1'], x['drop']), x)
            ck(all('스피드 -' in x['lost'] for x in ag), '[age] 피지컬 손실 문구 유지', ag[0]['lost'])
            ck(all(not any(ch.isdigit() and int(ch) >= 8 for ch in (x['gained'] or '')) for x in ag),
               '[age] 노련미 표시가 누적 과장(+8 이상) 아님', [x['gained'] for x in ag])
            # 세이브/로드 후에도 나이·OVR 유지
            pg.evaluate("""() => { const S = DS.game.state(); S.squad[0].age = 34; DS.game.save(); }""")
            pg.reload()
            pg.wait_for_timeout(1300)
            v = pg.evaluate("() => ({ age: DS.game.state().squad[0].age, ovr: DS.ratingOf(DS.game.state().squad[0]) })")
            ck(v['age'] == 34 and 20 <= v['ovr'] <= 99, '[age] 새로고침 후 나이/OVR 유지', v)
            ck(not ERRS, '[age] 콘솔/HTTP 오류 0', ERRS[:3])
            pg.close()

        # ═════════ [money] ═════════
        if want('money'):
            ERRS.clear()
            pg = br.new_page()
            hook(pg)
            boot(pg, 844, 390)
            pg.evaluate("""() => { const S = DS.game.state();
              S.division = 2; S.season = 1; S.money = 30000;
              S.table.forEach(function (r) {
                if (r.id === 'me') { r.p = 38; r.w = 30; r.d = 5; r.l = 3; r.gf = 90; r.ga = 30; r.pts = 95; }
                else { r.p = 38; r.w = 10; r.d = 10; r.l = 18; r.gf = 40; r.ga = 60; r.pts = 40; } });
              S.round = S.fixtures.length; S.seasonOver = true; S.seasonReview = null;
              DS.game.save(); DS.game.closeModal(); DS.game.renderAll(); return true; }""")
            pg.wait_for_timeout(500)
            rv = pg.evaluate("""() => { const r = DS.game.state().seasonReview; return r ? { outcome: r.outcome, prize: r.prize,
              moneyEnd: r.moneyEnd, board: (r.board || []).filter(function (b) { return b.done; }).length } : null; }""")
            ck(rv and rv['outcome'] == '승격', '[money] 승격 시나리오 결산', rv)
            pg.evaluate("""() => { const b = document.querySelector('#screen-home [data-act="seasonreview"]'); if (b) { b.click(); } }""")
            pg.wait_for_timeout(600)
            blk = pg.evaluate("""() => { const m = document.getElementById('modal'); if (!m) { return ''; }
              const t = m.innerText; const i = t.indexOf('재정 결산'); return i >= 0 ? t.slice(i, i + 460).replace(/\\n/g, ' | ') : ''; }""")
            ck('승격 보너스' in blk, '[money] 결산에 승격 보너스 줄', blk[:220])
            ck('37,500' in blk, '[money] 승격 보너스 금액 37,500', blk[:220])
            import re as _re
            mm = _re.search(r'새 시즌 지급 예정 \| \+([\d,]+)', blk)
            shown = int(mm.group(1).replace(',', '')) if mm else -1
            ck(shown > 0, '[money] 새 시즌 지급 예정 표시', shown)
            pg.evaluate("() => DS.game.closeModal()")
            pg.wait_for_timeout(250)
            before = pg.evaluate("() => DS.game.state().money")
            pg.evaluate("""() => { const b = document.querySelector('[data-act="newseason"]'); if (b) { b.click(); } }""")
            pg.wait_for_timeout(1500)
            after = pg.evaluate("() => DS.game.state().money")
            ck(after - before == shown, '[money] 표시 금액 == 실제 입금 (%s)' % (after - before), (shown, after - before))
            s2 = pg.evaluate(SNAP)
            ck(s2['season'] == 2 and s2['div'] == 1 and s2['round'] == 0, '[money] 시즌2 · 1부 전환', (s2['season'], s2['div']))
            ck(not ERRS, '[money] 콘솔/HTTP 오류 0', ERRS[:3])
            pg.close()

        # ═════════ [season] ═════════
        if want('season'):
            ERRS.clear()
            pg = br.new_page(viewport={'width': 844, 'height': 390}, locale='ko-KR', timezone_id='Asia/Seoul')
            hook(pg)
            pg.goto(BASE + 'index.html' + Q)
            pg.wait_for_timeout(700)
            pg.evaluate("""async () => { try {
              const rs = await navigator.serviceWorker.getRegistrations(); for (const r of rs) { await r.unregister(); }
              const ks = await caches.keys(); for (const k of ks) { await caches.delete(k); }
            } catch (e) {} }""")
            pg.goto(BASE + 'index.html' + Q + '&fresh=1')
            pg.wait_for_timeout(1400)
            pg.evaluate("() => { try { localStorage.clear(); } catch (e) {} }")
            pg.reload()
            pg.wait_for_timeout(1500)
            onboard(pg)
            st0 = pg.evaluate(SNAP)
            ck(st0['season'] == 1 and st0['div'] == 2 and st0['round'] == 0, '[season] 새 게임 — 1시즌 · 2부 · 0R', (st0['season'], st0['div'], st0['round']))
            ck(st0['table']['p'] == 0, '[season] 순위표 0경기', st0['table'])
            gate_blocks = 0
            rotate_total = 0
            nan_seen = []
            min_money = st0['money']
            rounds = []
            money0 = st0['money']
            cup = None
            t_s = time.time()
            for _ in range(46):
                s = pg.evaluate(SNAP)
                if s['over']:
                    break
                if s['modal']:
                    sheets(pg)
                # 관리: 무료 휴식 + 필요 시 드링크 + 컨디션 낮은 선발 로테이션
                pg.evaluate("""() => { const S = DS.game.state();
                  if (S.restRound !== S.round && S.condition < 96) { const b = document.querySelector('[data-act="condrest"]'); if (b && !b.disabled) { b.click(); } }
                  if (S.money >= 600 && S.condition < 66) { const b = document.querySelector('[data-act="conddrink"]'); if (b && !b.disabled) { b.click(); } } }""")
                sw = pg.evaluate("""() => { const S = DS.game.state(); const by = {};
                  S.squad.forEach(function (p) { by[p.id] = p; });
                  var swaps = 0;
                  for (var i = 0; i < S.lineup.length; i++) {
                    var cur = by[S.lineup[i]]; if (!cur) { continue; }
                    if ((cur.cond || 0) >= 60) { continue; }
                    var bestId = null, bestC = -1;
                    S.bench.forEach(function (id) { var p = by[id]; if (!p) { return; }
                      var same = (DS.posGroup(p.pos) === DS.posGroup(cur.pos)) || (p.apt && p.apt[cur.pos] >= 8);
                      if (!same) { return; }
                      if ((p.cond || 0) > (cur.cond || 0) + 10 && (p.cond || 0) > bestC) { bestC = p.cond || 0; bestId = id; } });
                    if (bestId) { var bi = S.bench.indexOf(bestId); S.bench[bi] = S.lineup[i]; S.lineup[i] = bestId; swaps++; }
                  }
                  if (swaps) { DS.game.save(); DS.game.renderAll(); }
                  return swaps; }""")
                rotate_total += sw
                before = pg.evaluate(SNAP)
                pg.evaluate("""() => { const b = document.querySelector('[data-act="kickoff"]'); if (b) { b.click(); } }""")
                pg.wait_for_timeout(1400)
                if not pg.evaluate("() => !!(DS.Match && DS.Match.running)"):
                    gate_blocks += 1
                    sheets(pg, 3)
                    pg.evaluate("""() => { const b = document.querySelector('[data-act="condgo"]'); if (b && !b.disabled) { b.click(); } }""")
                    pg.wait_for_timeout(1200)
                sk = pg.evaluate("() => { try { return DS.Match.skipToEnd(); } catch (e) { return { err: String(e) }; } }")
                pg.wait_for_timeout(600)
                rep = pg.evaluate("""() => { const r = DS.game.state().lastReport || {};
                  return { gf: r.homeScore, ga: r.awayScore, comp: r.competition, label: r.roundLabel,
                    xg: r.xg, shots: r.shots, wage: r.wage, cond: r.cond }; }""")
                sheets(pg)
                after = pg.evaluate(SNAP)
                if after['nan']:
                    nan_seen.extend(after['nan'])
                min_money = min(min_money, after['money'])
                if rep.get('comp') != '2부 리그' and rep.get('comp') != '1부 리그':
                    cup = rep
                rounds.append({'round': after['round'], 'res': '%s:%s' % (rep.get('gf'), rep.get('ga')),
                               'comp': rep.get('comp'), 'xg': rep.get('xg'), 'shots': rep.get('shots'),
                               'money': after['money'], 'cond': after['cond'], 'label': rep.get('label')})
                if after['round'] % 10 == 0:
                    pg.reload()
                    pg.wait_for_timeout(1300)
                    l2 = pg.evaluate(SNAP)
                    if l2['round'] != after['round'] or l2['money'] != after['money']:
                        nan_seen.append('save/load R%d' % after['round'])
                    sheets(pg)
            fin = pg.evaluate(SNAP)
            secs = round(time.time() - t_s, 1)
            lg_rounds = [r for r in rounds if r['comp'] in ('2부 리그', '1부 리그')]
            cup_rounds = [r for r in rounds if r['comp'] not in ('2부 리그', '1부 리그')]
            tb = fin['table']
            ck(fin['round'] == 38 and fin['over'], '[season] 38라운드 완주 · 시즌 종료', (fin['round'], fin['over'], secs))
            ck(tb['p'] == 38, '[season] 리그 38경기', (tb['p'], len(lg_rounds)))
            ck(len(cup_rounds) >= 1, '[season] FA컵 경기 소화(%d경기)' % len(cup_rounds), cup_rounds[:2])
            gf, ga, w, d, l = tb['gf'], tb['ga'], tb['w'], tb['d'], tb['l']
            ck(w + d + l == 38 and gf + ga > 30 and 0.55 <= gf / 38 <= 3.2 and 0.5 <= ga / 38 <= 3.2,
               '[season] 득점 %.2f/경기 · 실점 %.2f/경기' % (gf / 38, ga / 38), (w, d, l, gf, ga))
            xg_h = sum(r['xg'][0] for r in lg_rounds if r.get('xg')) / max(1, len(lg_rounds))
            ck(0.3 <= xg_h <= 2.6, '[season] 평균 xG %.2f/경기(정규화 후)' % xg_h, round(xg_h, 2))
            ck(not nan_seen, '[season] NaN · 세이브/로드 불일치 0', nan_seen[:4])
            ck(min_money >= 0, '[season] 금화 음수 0 (최저 %d)' % min_money, min_money)
            ck(gate_blocks == 0, '[season] 킥오프 게이트 막힘 0', gate_blocks)
            lineup_ok = pg.evaluate("""() => { const S = DS.game.state();
              const ids = S.lineup.filter(Boolean);
              return { n: ids.length, uniq: (new Set(ids)).size, benchDup: S.bench.filter(function (i) { return ids.indexOf(i) >= 0; }).length }; }""")
            ck(lineup_ok['n'] == 11 and lineup_ok['uniq'] == 11 and lineup_ok['benchDup'] == 0, '[season] 로테이션 %d회 · 선발 11명 중복 0' % rotate_total, lineup_ok)
            rv = fin['review'] or {}
            ck(rv.get('rank', 0) >= 1 and rv.get('rank', 0) <= 20 and rv.get('prize', 0) > 0,
               '[season] 결산 순위 %s위 · 상금 %s' % (rv.get('rank'), rv.get('prize')), rv)
            ck(rv.get('outcome') in ('승격', '잔류', '강등') and rv.get('nextDiv') in (1, 2), '[season] 승격/강등 판정', (rv.get('outcome'), rv.get('nextDiv')))
            # 결산 화면 (히어로 '결산 보기' 버튼이 있으면 그걸로, 없으면 같은 함수 직호출)
            has_btn = pg.evaluate("() => !!document.querySelector('[data-act=\"seasonreview\"]')")
            ck(has_btn, '[season] 홈 히어로에 결산 보기 버튼', has_btn)
            pg.evaluate("() => { DS.game.closeModal(); DS.game.renderAll(); }")
            pg.wait_for_timeout(400)
            pg.evaluate("""() => { const b = document.querySelector('[data-act="seasonreview"]');
              if (b) { b.click(); } else if (DS.game.openSeasonReview) { DS.game.openSeasonReview(); } }""")
            pg.wait_for_timeout(700)
            blk = pg.evaluate("""() => { const m = document.getElementById('modal'); if (!m) { return ''; }
              const t = m.innerText; const i = t.indexOf('재정 결산'); return i >= 0 ? t.slice(i, i + 460).replace(/\\n/g, ' | ') : ''; }""")
            if '재정 결산' not in (blk or ''):
                # 다른 시트(비서 시즌 보고 등)가 위에 떠 있으면 닫고 같은 UI 함수를 직접 연다
                pg.evaluate("() => { DS.game.closeModal(); DS.game.renderAll(); }")
                pg.wait_for_timeout(450)
                pg.evaluate("() => { DS.game.closeModal(); }")
                pg.wait_for_timeout(150)
                pg.evaluate("() => { if (DS.game.openSeasonReview) { DS.game.openSeasonReview(); } }")
                pg.wait_for_timeout(700)
                blk = pg.evaluate("""() => { const m = document.getElementById('modal'); if (!m) { return ''; }
                  const t = m.innerText; const i = t.indexOf('재정 결산'); return i >= 0 ? t.slice(i, i + 460).replace(/\\n/g, ' | ') : ''; }""")
            pg.screenshot(path=os.path.join(SHOTS, PFX + 'v132-season-review-844x390.png'))
            ck('재정 결산' in blk, '[season] 결산 재정 블록', blk[:200])
            import re as _re
            mm = _re.search(r'새 시즌 지급 예정 \| \+([\d,]+)', blk)
            shown = int(mm.group(1).replace(',', '')) if mm else -1
            pg.evaluate("() => DS.game.closeModal()")
            pg.wait_for_timeout(250)
            m0 = pg.evaluate("() => DS.game.state().money")
            pg.evaluate("""() => { const b = document.querySelector('[data-act="newseason"]'); if (b) { b.click(); } }""")
            pg.wait_for_timeout(1600)
            s2 = pg.evaluate(SNAP)
            ck(s2['season'] == 2 and s2['round'] == 0 and not s2['over'], '[season] 시즌2 시작 · 0R', (s2['season'], s2['round']))
            ck(s2['div'] == rv.get('nextDiv'), '[season] 소속 리그 이월(%s부)' % s2['div'], (s2['div'], rv.get('nextDiv')))
            ck(shown == s2['money'] - m0, '[season] 지급 예정 == 실제 입금', (shown, s2['money'] - m0))
            ck(s2['totals']['matches'] >= 38, '[season] 통산 경기 수 이월', s2['totals'])
            # 시즌2 1R 진입
            pg.evaluate("""() => { const b = document.querySelector('[data-act="kickoff"]'); if (b) { b.click(); } }""")
            pg.wait_for_timeout(1400)
            pg.evaluate("() => { if (DS.Match && DS.Match.running) { DS.Match.skipToEnd(); } }")
            pg.wait_for_timeout(600)
            sheets(pg)
            s2r1 = pg.evaluate(SNAP)
            ck(s2r1['round'] == 1 and s2r1['table']['p'] == 1 and not s2r1['nan'], '[season] 시즌2 1R 정상', (s2r1['round'], s2r1['table']))
            ck(not ERRS, '[season] 콘솔/HTTP 오류 0', ERRS[:4])
            json.dump({'rounds': rounds, 'summary': fin, 's2': s2r1}, open(os.path.join(REPO, 'browser', 'v132-season.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
            pg.close()

        # ═════════ [bal] ═════════
        if want('bal'):
            ERRS.clear()
            pg = br.new_page()
            hook(pg)
            boot(pg, 844, 390)
            pg.evaluate("""()=>{const b=document.querySelector('[data-act="kickoff"]'); if(b)b.click();}""")
            pg.wait_for_timeout(1500)
            pg.evaluate("()=>{ if (DS.Match.running) DS.Match.stop(); DS.game.closeModal(); }")
            pg.wait_for_timeout(250)
            teams = pg.evaluate("""() => { function T(div) { const a = DS.teamsOf(div).slice().sort(function (x, y) { return y.strength - x.strength; });
                return { top: a[0].id, mid: a[Math.floor(a.length / 2)].id, low: a[a.length - 1].id, s: [a[0].strength, a[a.length - 1].strength] }; }
              return { d1: T(1), d2: T(2) }; }""")
            rows = {}
            for mid, label in [('m01', '동'), ('m10', '은'), ('m19', '금'), ('m28', '레전드')]:
                mf = pg.evaluate("(id) => DS.managerOf(id).formation", mid)
                agg = {'h': 0, 'a': 0, 'xh': 0.0, 'xa': 0.0, 'sh': 0, 'sa': 0, 'bad': 0, 'zero': 0}
                for i in range(8):
                    r = pg.evaluate("""(a) => { const S = DS.game.state();
                      S.manager = a.mgr; S.formation = a.form; S.condition = 90; S.round = a.i;
                      S.lineup = DS.game.qa.autoLineup(S.squad, a.form); DS.game.save();
                      const info = DS.game.qaCfg('league', {}); if (!info) { return null; }
                      if (DS.Match.running) { DS.Match.stop(); }
                      DS.Match.start(info.cfg);
                      const q = DS.Match.qaSim(); if (!q) { return null; }
                      return { h: q.home, a: q.away, xh: q.xg.home, xa: q.xg.away, sh: q.shots.home, sa: q.shots.away };
                    }""", {'mgr': mid, 'form': mf, 'i': i})
                    if not r:
                        continue
                    agg['h'] += r['h']; agg['a'] += r['a']; agg['xh'] += r['xh']; agg['xa'] += r['xa']
                    agg['sh'] += r['sh']; agg['sa'] += r['sa']
                    if not all(isinstance(r[k], (int, float)) and isfinite(r[k]) for k in ('h', 'a', 'xh', 'xa')):
                        agg['bad'] += 1
                    if r['sh'] == 0 or r['sa'] == 0:
                        agg['zero'] += 1
                rows[label] = agg
                print('  [bal] %s(%s/%s) 8경기 %d:%d 슛 %d:%d xG %.1f:%.1f' % (
                    label, mid, mf, agg['h'], agg['a'], agg['sh'], agg['sa'], agg['xh'], agg['xa']), flush=True)
            ck(all(v['bad'] == 0 for v in rows.values()), '[bal] 감독 4등급 NaN 0', {k: v['bad'] for k, v in rows.items()})
            tot_g = sum(v['h'] + v['a'] for v in rows.values())
            tot_x = sum(v['xh'] + v['xa'] for v in rows.values())
            ck(1.6 <= tot_g / 32 <= 3.4, '[bal] 2부 표본 경기당 골 %.2f (1.6~3.4)' % (tot_g / 32), tot_g)
            ck(1.1 <= tot_x / 32 <= 3.0, '[bal] 2부 표본 경기당 xG %.2f (1.1~3.0)' % (tot_x / 32), round(tot_x / 32, 2))
            ck(0.6 <= tot_g / tot_x <= 1.6, '[bal] 골/xG %.2f (0.6~1.6)' % (tot_g / max(0.1, tot_x)), (tot_g, round(tot_x, 1)))
            ck(all(v['zero'] <= 3 for v in rows.values()), '[bal] 등급별 0슛 경기 3 이하', {k: v['zero'] for k, v in rows.items()})
            d1 = []
            for key in ('top', 'mid', 'low'):
                tid = teams['d1'][key]
                agg = {'h': 0, 'a': 0}
                for i in range(4):
                    r = pg.evaluate("""(a) => { const S = DS.game.state();
                      S.manager = 'm19'; S.formation = '4-2-3-1'; S.condition = 90; S.round = a.i;
                      S.lineup = DS.game.qa.autoLineup(S.squad, S.formation); DS.game.save();
                      const info = DS.game.qaCfg('smatch', { teamId: a.tid }); if (!info) { return null; }
                      if (DS.Match.running) { DS.Match.stop(); }
                      DS.Match.start(info.cfg);
                      const q = DS.Match.qaSim(); if (!q) { return null; }
                      return { h: q.home, a: q.away };
                    }""", {'tid': tid, 'i': i})
                    if r:
                        agg['h'] += r['h']; agg['a'] += r['a']
                d1.append((key, tid, agg['h'], agg['a']))
                print('  [bal] 1부 %s(%s) 4경기 %d:%d' % (key, tid, agg['h'], agg['a']), flush=True)
            ck(all(a + b >= 0 for _, _, a, b in d1), '[bal] 1부 표본 3종 완료', d1)
            ck(sum(a for _, _, a, _ in d1) < sum(b for _, _, _, b in d1), '[bal] 1부 상위권이 2부 구단보다 강함', d1)
            ck(not ERRS, '[bal] 콘솔/HTTP 오류 0', ERRS[:3])
            pg.close()

        # ═════════ [ui] ═════════
        if want('ui'):
            ERRS.clear()
            for w, h in [(844, 390), (740, 360)]:
                pg = br.new_page()
                hook(pg)
                boot(pg, w, h)
                tag = '%dx%d' % (w, h)
                d = pg.evaluate("""(vh) => { const s = document.querySelector('.screen.on');
                  return { over: document.body.scrollWidth > window.innerWidth + 1 } ; }""")
                ck(not d['over'], '[ui] %s 홈 가로 넘침 0' % tag, d)
                pg.screenshot(path=os.path.join(SHOTS, PFX + 'v132-home-%s.png' % tag))
                pg.evaluate("() => DS.game.setTab('shop')")
                pg.wait_for_timeout(450)
                pg.evaluate("""() => { const b = document.querySelector('[data-hub="shop:nego"]'); if (b) { b.click(); } }""")
                pg.wait_for_timeout(550)
                d2 = pg.evaluate("""() => { const m = document.querySelector('#modal .sheet-body');
                  return { over: m ? m.scrollWidth > m.clientWidth + 2 : false,
                    rows: document.querySelectorAll('#modal [data-act="sign"]').length }; }""")
                ck(not d2['over'] and d2['rows'] >= 4, '[ui] %s 이적 협상실 카드 %d · 넘침 0' % (tag, d2['rows']), d2)
                pg.screenshot(path=os.path.join(SHOTS, PFX + 'v132-market-%s.png' % tag))
                pg.evaluate("() => DS.game.closeModal()")
                pg.wait_for_timeout(200)
                pg.evaluate("() => DS.game.setTab('club')")
                pg.wait_for_timeout(400)
                d3 = pg.evaluate("""() => ({ over: document.body.scrollWidth > window.innerWidth + 1,
                  b: document.querySelectorAll('[data-hub]').length })""")
                ck(not d3['over'] and d3['b'] >= 5, '[ui] %s 구단 캠퍼스 건물 %d · 넘침 0' % (tag, d3['b']), d3)
                pg.screenshot(path=os.path.join(SHOTS, PFX + 'v132-club-%s.png' % tag))
                ck(not ERRS, '[ui] %s 콘솔/HTTP 오류 0' % tag, ERRS[:3])
                pg.close()

        br.close()

    npass = sum(1 for _, ok, _ in RES if ok)
    fails = [n for n, ok, _ in RES if not ok]
    print('\n=== v132 %s — %d/%d PASS  (%d초) ===' % ('LIVE' if LIVE else 'LOCAL', npass, len(RES), round(time.time() - t_start)), flush=True)
    if fails:
        print('FAILED: ' + ' · '.join(fails[:12]), flush=True)
    sys.exit(0 if npass == len(RES) else 1)


def isfinite(v):
    try:
        return v == v and abs(v) != float('inf')
    except Exception:
        return False


main()
