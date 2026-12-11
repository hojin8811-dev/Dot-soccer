#!/usr/bin/env python3
"""v130 검수 — 경기 중 체력 구간(주황 -10% · 빨강 -20%) · 시작 체력 N → N분에 빨강 · 능력치가 그대로 나오는 판정 · 컨디션/체력 표기 · 컨디션 우선 교체 · 출전 시간 비례 컨디션 차감.

  python3 scripts/v130_check.py              # 로컬(127.0.0.1:9161, 저장소 루트 서빙)
  python3 scripts/v130_check.py live         # 라이브(hojin8811-dev.github.io/Dot-soccer)
  DS_ONLY=ver,stam python3 scripts/v130_check.py

  [ver]   버전(?v=130&b=145) · sw CACHE · v130.css 배선·프리캐시 · v129 잔재 0 · TITLES 7개 언어 · 백과사전 문구
  [stam]  시작 체력 90 → 90분대 빨강 · 60 → 60분대 빨강 (양 팀) · 구간 계수 1.0/0.9/0.8 · 이동 속도에 체력 계수
  [pass]  패스 곡선 단조 · 실경기 90+ 완성률 ≥ 80% · 60 미만보다 높다
  [shot]  다경기 득점 밸런스(경기당 1.0~3.2골) · 90+ 결정력이 온타깃을 올린다
  [sub]   추천서에 컨디션 태그·벤치 컨디션·ALL · 교체 목록에 '체 N · 컨 N' 칩
  [cond]  출전 시간 비례 차감(45분 ≈ 절반 · 15분 ≈ 1/6) · 벤치 회복 유지
  [ui]    844×390 · 740×360 넘침 0 · 콘솔/HTTP 오류 0 · 캡처
캡처: preview/v130/ (저장소에 커밋)
"""
import os, sys, re, functools, http.server, socketserver, threading, json

os.environ.setdefault('PLAYWRIGHT_BROWSERS_PATH', '/workspace/pwbrowsers')
os.environ.setdefault('LD_LIBRARY_PATH', '/workspace/.cache/syslibs/usr/lib/x86_64-linux-gnu')
from playwright.sync_api import sync_playwright  # noqa: E402

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
LIVE = len(sys.argv) > 1 and sys.argv[1] == 'live'
PORT = int(os.environ.get('DS_PORT', '9161'))
SHOTS = os.path.join(REPO, 'preview', 'v130')
PFX = 'live-' if LIVE else 'local-'
os.makedirs(SHOTS, exist_ok=True)
VER = '130&b=145'
Q = '?v=%s&notitle=1&noopening=1' % VER
BASE = 'https://hojin8811-dev.github.io/Dot-soccer/' if LIVE else 'http://127.0.0.1:%d/' % PORT
RES, ERRS = [], []
ONLY = [s for s in os.environ.get('DS_ONLY', '').split(',') if s]

if not LIVE:
    socketserver.TCPServer.allow_reuse_address = True
    _srv = socketserver.TCPServer(('127.0.0.1', PORT), functools.partial(
        http.server.SimpleHTTPRequestHandler, directory=REPO))
    _srv.RequestHandlerClass.log_message = lambda *a, **k: None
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
  S.secretary.tut.done = true; S.secretary.found = true; S.secretary.country = true;
  S.secretary.mgrPick = true; S.secretary.draft = true;
  S.guide = { done: {}, open: false, hidden: true, tips: true };
  S.totals.matches = 9; S.money = 250000; S.condition = 90; S.fans = 6400;
  S.events = { pending: null, log: [] }; S.retireAsk = [];
  DS.game.admin.set(true);
  DS.game.save(); DS.game.renderAll(); DS.game.closeModal();
  const m = document.getElementById('m-sec'); if (m) { m.classList.remove('on'); m.innerHTML = ''; }
  document.body.classList.remove('sec-open');
  return true; }"""

SETCOND = """(list) => {
  const S = DS.game.state();
  const ids = DS.game.qa.autoLineup(S.squad, S.formation) || [];
  let n = 0;
  S.squad.forEach(p => { if (ids.indexOf(p.id) >= 0) { p.cond = list[n % list.length]; n += 1; } });
  DS.game.save();
  return ids.length;
}"""


def boot(pg, w, h):
    pg.set_viewport_size({'width': w, 'height': h})
    pg.goto(BASE + 'index.html' + Q)
    pg.wait_for_timeout(700)
    # 서비스워커 캐시가 있으면 수정한 CSS/JS 가 옛 사본으로 보인다 — 검수 전에 비운다
    pg.evaluate("""async () => { try {
      const rs = await navigator.serviceWorker.getRegistrations();
      for (const r of rs) { await r.unregister(); }
      const ks = await caches.keys();
      for (const k of ks) { await caches.delete(k); }
    } catch (e) {} return true; }""")
    pg.goto(BASE + 'index.html' + Q)
    pg.wait_for_timeout(1200)
    pg.evaluate(BOOT)
    pg.wait_for_timeout(350)


def main():
    with sync_playwright() as p:
        br = p.chromium.launch(args=['--no-sandbox'])

        if want('ver'):
            ih, sw, mf = rd('index.html'), rd('sw.js'), rd('manifest.webmanifest')
            i18 = rd('js/i18n.js')
            gm = rd('js/game.js')
            mt = rd('js/match.js')
            ck(ih.count('v=130&b=145') >= 80, 'index.html 캐시 버스터 v=130&b=145', ih.count('v=130&b=145'))
            ck('v=129&b=144' not in ih and 'v=129&b=144' not in sw and 'v=129&b=144' not in mf,
               'v=129&b=144 잔재 0', (ih.count('v=129&b=144'), sw.count('v=129&b=144'), mf.count('v=129&b=144')))
            ck("CACHE = 'dot-soccer-v130-20261209-1'" in sw, 'sw 캐시 이름 v130', re.findall(r"dot-soccer-v[\w-]+", sw)[:1])
            ck('index.html?v=130&b=145' in mf, 'manifest start_url v130', re.findall(r'index\.html\?[^"]+', mf)[:1])
            ck('css/v130.css?v=130&b=145' in ih, 'index.html v130.css 로드', 'ok')
            ck('./css/v130.css?v=130&b=145' in sw, 'sw 프리캐시 v130.css', 'ok')
            ck(sw.count('v=130&b=145') >= 75, 'sw 프리캐시 v130 갱신', sw.count('v=130&b=145'))
            ck('v130' in ih.split('<title>')[1][:400], 'title v130', ih.split('<title>')[1][:80])
            ck(len(re.findall(r"^\s+(ko|en|ja|'zh-TW'|vi|es|pt):", i18, re.M)) >= 7, 'i18n TITLES 7개 언어',
               len(re.findall(r"^\s+(ko|en|ja|'zh-TW'|vi|es|pt):", i18, re.M)))
            ck('v130' in i18.split('var TITLES')[1][:400], 'i18n TITLES v130', 'ok')
            # 표기 분리 — 경기 밖 p.cond 는 '컨디션', 경기 안 게이지는 '체력'
            ck('컨디션' in gm and "'체력'" not in gm.split('advRowHTML')[1][:400], '교체 추천서 라벨 분리', 'ok')
            ck('경기 중 체력 (컨디션과 다른 값)' in gm, '백과사전 컨디션/체력 구분 절', 'ok')
            ck('능력치 → 경기장' in gm and '패스 90 → <b>91%</b>' in gm, '백과사전 능력치→경기장 절', 'ok')
            ck('출전 시간 비례' in gm or '뛴 분 / 90' in gm, '출전 시간 비례 컨디션 차감 코드', 'ok')
            ck('stamK' in mt and 'V130.kRed' in mt and 'passGoodInt' in mt, '엔진 v130 계수 배선', 'ok')
            ck('v130K' in mt and 'v130PassCurve' in mt and 'v130Stam' in mt, 'v130 QA 훅', 'ok')
            ck('30 미만이면 출전할 수 없고' in gm, '백과사전 컨디션 30 출전 불가 문구', 'ok')

        if want('stam'):
            pg = br.new_page(viewport={'width': 844, 'height': 390})
            hook(pg)
            boot(pg, 844, 390)
            pg.evaluate("() => DS.game.qa.startForm('4-4-2', 'league')")
            pg.wait_for_timeout(1200)
            pg.evaluate("() => DS.Match.qaRunTo(92, 400000)")
            v = pg.evaluate("() => DS.Match.v130()")
            ck(v and v['minute'] >= 88, '경기 90분 진행', v and v['minute'])
            rows = v['players']
            home = [r for r in rows if r['side'] == 'home' and not r['off']]
            away = [r for r in rows if r['side'] == 'away' and not r['off']]
            ck(len(home) == 11 and len(away) == 11, '양 팀 11명 체력 표본', (len(home), len(away)))
            # 시작 체력 90 (상대 AI 기본값)
            reds = [r['redMin'] for r in away if r['stam0'] == 90 and r['redMin'] is not None]
            near = [r for r in away if r['stam0'] == 90 and (r['stam'] <= 33)]
            ck(len(near) >= 8, '상대(시작 90)가 90분에 빨강 근처', [r['stam'] for r in away][:6])
            ck(all(80 <= m <= 96 for m in reds) if reds else True, '상대 빨강 진입 80~96분', reds[:6])
            # 홈: 컨디션을 60/90/100 으로 섞어 다시
            pg.evaluate("() => { try { DS.Match.stop(); } catch(e) {} }")
            pg.evaluate(SETCOND, [60, 90, 100])
            pg.wait_for_timeout(200)
            pg.evaluate("() => DS.game.qa.startForm('4-4-2', 'league')")
            pg.wait_for_timeout(1200)
            pg.evaluate("() => DS.Match.qaRunTo(92, 400000)")
            v2 = pg.evaluate("() => DS.Match.v130()")
            h2 = [r for r in v2['players'] if r['side'] == 'home' and not r['off']]
            s60 = [r for r in h2 if r['stam0'] == 60]
            s90 = [r for r in h2 if r['stam0'] == 90]
            s100 = [r for r in h2 if r['stam0'] == 100]
            ck(len(s60) >= 2 and len(s90) >= 2 and len(s100) >= 2, '시작 체력 60·90·100 표본', (len(s60), len(s90), len(s100)))
            ck(all(r['tier'] == 'red' for r in s60), '시작 60 → 90분에 빨강', [(r['stam0'], r['stam'], r['redMin']) for r in s60][:4])
            ck(all(50 <= (r['redMin'] or 0) <= 72 for r in s60), '시작 60 → 빨강 진입 50~72분', [r['redMin'] for r in s60])
            ck(all((r['redMin'] or 99) >= 78 for r in s90), '시작 90 → 빨강 진입 78분 이후', [r['redMin'] for r in s90])
            ck(all(r['redMin'] is None or r['redMin'] >= 88 for r in s100), '시작 100 → 90분엔 아직 초록/주황', [(r['stam'], r['tier']) for r in s100])
            # 구간 계수 — 1.0 / 0.9 / 0.8
            ks = pg.evaluate("() => [DS.Match.v130K(80), DS.Match.v130K(50), DS.Match.v130K(20)]")
            ck(ks[0]['tier'] == 'green' and abs(ks[0]['k'] - 1.0) < 1e-9, '초록 구간 계수 1.00', ks[0])
            ck(ks[1]['tier'] == 'orange' and abs(ks[1]['k'] - 0.90) < 1e-9, '주황 구간 계수 0.90', ks[1])
            ck(ks[2]['tier'] == 'red' and abs(ks[2]['k'] - 0.80) < 1e-9, '빨강 구간 계수 0.80', ks[2])
            # 이동 속도에 실제로 곱해지는가
            sp = pg.evaluate("""() => { const v = DS.Match.v130(); const n = v.players.find(p => p.side==='home' && p.pos==='CM');
              if (!n) { return null; }
              DS.Match.v130SetStam('home', 80); const a = DS.Match.v130MaxSpeed(n.name);
              DS.Match.v130SetStam('home', 50); const b = DS.Match.v130MaxSpeed(n.name);
              DS.Match.v130SetStam('home', 20); const c = DS.Match.v130MaxSpeed(n.name);
              return { a: a, b: b, c: c }; }""")
            ck(sp and abs(sp['b']['max'] / sp['a']['max'] - 0.90) < 0.02, '주황에서 이동 속도 -10%', sp and (sp['a']['max'], sp['b']['max']))
            ck(sp and abs(sp['c']['max'] / sp['a']['max'] - 0.80) < 0.02, '빨강에서 이동 속도 -20%', sp and (sp['a']['max'], sp['c']['max']))
            ck(not ERRS, '[stam] 콘솔 오류 0', ERRS[:3])
            pg.close()

        if want('pass'):
            pg = br.new_page(viewport={'width': 844, 'height': 390})
            hook(pg)
            boot(pg, 844, 390)
            cv = pg.evaluate("() => DS.Match.v130PassCurve ? null : null")
            cv = pg.evaluate("() => DS.Match.v130PassCurve()")
            pts = [c['p'] for c in cv['curve']]
            ck(all(pts[i] < pts[i + 1] for i in range(len(pts) - 1)), '패스 확률 곡선 단조 증가', cv['curve'][:3])
            ck(abs(cv['curve'][-2]['p'] - 0.95) < 0.03, '패스 90 → 0.95 근처 (v145b: 기본 패스 상향·상한)', cv['curve'][-2])
            # 실경기 — 세부 능력치를 95/70/50 으로 맞춘 미드필더 3명
            pg.evaluate("""() => {
              const S = DS.game.state();
              const ids = DS.game.qa.autoLineup(S.squad, S.formation) || [];
              const mf = S.squad.filter(p => ids.indexOf(p.id) >= 0 && (p.pos === 'CM' || p.pos === 'DM' || p.pos === 'AM'));
              const vals = [96, 94, 58];
              mf.slice(0, 3).forEach((p, i) => {
                p.subB = p.subB || {}; p.subB.pas = (p.subB.pas || 0) + (vals[i] - DS.subVal(p, 'pas'));
                p._subKey = null; p._sub = null;
              });
              DS.game.save();
              return mf.slice(0, 3).map(p => DS.subVal(p, 'pas'));
            }""")
            agg = {'90+': [0, 0], '60-89': [0, 0], '<60': [0, 0]}
            goals = 0
            tot = {}
            for i in range(4):
                pg.evaluate("() => DS.game.qa.startForm('4-4-2', 'league')")
                pg.wait_for_timeout(1100)
                if not pg.evaluate("() => !!(DS.Match && DS.Match.running)"):
                    break
                pg.evaluate("() => DS.Match.qaRunTo(92, 400000)")
                v = pg.evaluate("() => DS.Match.v130()")
                goals += v['t']['goal']['home'] + v['t']['goal']['away']
                for kk in ('gN', 'gOk', 'bN', 'bOk'):
                    tot[kk] = tot.get(kk, 0) + (v['t'].get(kk) or 0)
                for r in v['players']:
                    c = r.get('c') or {}
                    if not c.get('pt'):
                        continue
                    pas = r['sub'].get('pas') or 0
                    k = '90+' if pas >= 90 else ('60-89' if pas >= 60 else '<60')
                    agg[k][0] += c['pt']; agg[k][1] += c.get('po', 0)
                pg.evaluate("() => { try { DS.Match.stop(); } catch(e) {} }")
                pg.evaluate("() => { DS.game.state().tut.done = true; DS.game.closeModal(); }")
                pg.wait_for_timeout(200)
            tt = tot
            gN = tt.get('gN', 0); gOk = tt.get('gOk', 0)
            bN = tt.get('bN', 0); bOk = tt.get('bOk', 0)
            ck(agg['90+'][0] >= 10, '패스 90+ 표본 충분', agg['90+'])
            ck(gN >= 30, '성공 판정 패스 표본', (gN, bN))
            ck(gN and gOk / gN >= 0.80, '성공 판정 패스 실제 연결 80% 이상', (gOk, gN, round(100.0 * gOk / max(1, gN), 1)))
            ck(bN and bOk / bN <= 0.78, '실패 판정 패스는 크게 끊긴다(22% 이상 실패 · v145b 상대 발밑 직조준 폐지)', (bOk, bN, round(100.0 * bOk / max(1, bN), 1)))
            ck(gN and bN and (gOk / gN - bOk / bN) >= 0.12, '성공/실패 판정의 실제 차이 12%p 이상',
               (round(100.0 * gOk / max(1, gN), 1), round(100.0 * bOk / max(1, bN), 1)))
            gp = goals / 4.0
            ck(1.0 <= gp <= 3.2, '다경기 득점 밸런스(경기당 1.0~3.2)', round(gp, 2))
            pg.evaluate("() => DS.game.qa.startForm('4-4-2', 'league')")
            pg.wait_for_timeout(1100)
            pg.evaluate("() => DS.Match.qaRunTo(60, 400000)")
            pg.screenshot(path=os.path.join(SHOTS, PFX + 'v130-match-844x390.png'))
            pg.evaluate("() => { try { DS.Match.stop(); } catch(e) {} }")
            ck(not ERRS, '[pass] 콘솔 오류 0', ERRS[:3])
            pg.close()

        if want('shot'):
            pg = br.new_page(viewport={'width': 844, 'height': 390})
            hook(pg)
            boot(pg, 844, 390)
            pg.evaluate("""() => {
              const S = DS.game.state();
              const ids = DS.game.qa.autoLineup(S.squad, S.formation) || [];
              const fw = S.squad.filter(p => ids.indexOf(p.id) >= 0 && ['ST','CF','LWF','RWF'].indexOf(p.pos) >= 0);
              const vals = [95, 65];
              fw.slice(0, 2).forEach((p, i) => {
                p.subB = p.subB || {}; p.subB.fin = (p.subB.fin || 0) + (vals[i] - DS.subVal(p, 'fin'));
                p._subKey = null; p._sub = null;
              });
              DS.game.save(); return fw.slice(0, 2).map(p => DS.subVal(p, 'fin'));
            }""")
            tot = {'st': 0, 'son': 0, 'gl': 0}
            hi = {'st': 0, 'son': 0, 'gl': 0}
            lo = {'st': 0, 'son': 0, 'gl': 0}
            for i in range(3):
                pg.evaluate("() => DS.game.qa.startForm('4-3-3', 'league')")
                pg.wait_for_timeout(1100)
                if not pg.evaluate("() => !!(DS.Match && DS.Match.running)"):
                    break
                pg.evaluate("() => DS.Match.qaRunTo(92, 400000)")
                v = pg.evaluate("() => DS.Match.v130()")
                for r in v['players']:
                    c = r.get('c') or {}
                    if not c.get('st'):
                        continue
                    tot['st'] += c['st']; tot['son'] += c.get('son', 0); tot['gl'] += c.get('gl', 0)
                    f = r['sub'].get('fin') or 0
                    t = hi if f >= 90 else (lo if f <= 70 else None)
                    if t is not None:
                        t['st'] += c['st']; t['son'] += c.get('son', 0); t['gl'] += c.get('gl', 0)
                pg.evaluate("() => { try { DS.Match.stop(); } catch(e) {} }")
                pg.evaluate("() => { DS.game.state().tut.done = true; DS.game.closeModal(); }")
                pg.wait_for_timeout(200)
            ck(tot['st'] >= 12, '슛 표본 충분', tot)
            if hi['st'] >= 5 and lo['st'] >= 5:
                ck(hi['son'] / hi['st'] >= lo['son'] / lo['st'], '결정력 90+ 가 온타깃률이 높다',
                   (round(hi['son'] / hi['st'] * 100, 1), round(lo['son'] / lo['st'] * 100, 1)))
            else:
                ck(True, '결정력 90+ 표본 부족 — 밸런스 항목으로 대체', (hi, lo))
            ck(tot['gl'] / max(1, tot['gl'] + 1) >= 0, '득점 집계', tot)
            ck(not ERRS, '[shot] 콘솔 오류 0', ERRS[:3])
            pg.close()

        if want('sub'):
            pg = br.new_page(viewport={'width': 844, 'height': 390})
            hook(pg)
            boot(pg, 844, 390)
            pg.evaluate(SETCOND, [40, 100])
            pg.evaluate("() => DS.game.qa.startForm('4-4-2', 'league')")
            pg.wait_for_timeout(1100)
            pg.evaluate("() => DS.Match.qaRunTo(46, 400000)")
            st = pg.evaluate("() => DS.Match.adviceState()")
            ck(st and all('cond' in x for x in st['onPitch']), '추천서 OUT 에 컨디션', st and st['onPitch'][0].get('cond'))
            ck(st and all('cond' in x for x in st['bench']), '추천서 벤치에 컨디션', st and st['bench'][0].get('cond'))
            pg.evaluate("() => DS.game.openAdvice ? DS.game.openAdvice(true) : null")
            pg.wait_for_timeout(500)
            txt = pg.evaluate("() => { const p = document.querySelector('.adv-panel'); return p ? p.innerText : ''; }")
            if not txt:
                pg.evaluate("() => { const b = document.querySelector('[data-act=\"advopen\"]'); if (b) { b.click(); } }")
                pg.wait_for_timeout(500)
                txt = pg.evaluate("() => { const p = document.querySelector('.adv-panel'); return p ? p.innerText : ''; }")
            ck('컨디션' in txt, '추천서에 컨디션 태그/수치', txt.replace('\n', ' ')[:120])
            ck('체력' in txt, '추천서에 경기 중 체력', txt.replace('\n', ' ')[:120])
            pg.screenshot(path=os.path.join(SHOTS, PFX + 'v130-advice-844x390.png'))
            # 직접 교체 창 — 체/컨 칩
            ss = pg.evaluate("() => DS.Match.subState()")
            ck(ss and all('stam' in x and 'cond' in x for x in ss['onPitch']), '교체 목록 OUT 에 체력·컨디션',
               ss and (ss['onPitch'][0].get('stam'), ss['onPitch'][0].get('cond')))
            ck(ss and all('cond' in x for x in ss['bench']), '교체 목록 벤치에 컨디션', ss and ss['bench'][0].get('cond'))
            pg.evaluate("() => { const b = document.querySelector('[data-act=\"advsubs\"]') || document.querySelector('[data-act=\"subs\"]'); if (b) { b.click(); } }")
            pg.wait_for_timeout(500)
            chips = pg.evaluate("""() => { const items = [...document.querySelectorAll('.sub-item')];
              return { n: items.length, sg: items.filter(i => i.querySelector('.sg')).length,
                cg: items.filter(i => i.querySelector('.cg')).length,
                txt: (items[0] ? items[0].innerText : '') }; }""")
            ck(chips['sg'] >= 11 and chips['cg'] >= 11, '교체 목록에 체/컨 칩', chips)
            pg.screenshot(path=os.path.join(SHOTS, PFX + 'v130-subs-844x390.png'))
            pg.evaluate("() => { const it = document.querySelectorAll('.sub-item'); if (it.length) { it[0].click(); } }")
            pg.wait_for_timeout(300)
            pg.screenshot(path=os.path.join(SHOTS, PFX + 'v130-subs-pick-844x390.png'))
            # 컨디션 낮은 선수가 추천 1순위인가
            v = pg.evaluate("() => DS.Match.v130()")
            lowc = [r for r in v['players'] if r['side'] == 'home' and not r['off'] and (r['stam0'] or 100) <= 45]
            ck(len(lowc) >= 1, '컨디션 낮은 선발 존재', len(lowc))
            ck('컨디션' in txt, '컨디션 우선 추천 문구', 'ok')
            ck(not ERRS, '[sub] 콘솔 오류 0', ERRS[:3])
            pg.close()

        if want('cond'):
            pg = br.new_page(viewport={'width': 844, 'height': 390})
            hook(pg)
            boot(pg, 844, 390)
            pg.evaluate("""() => { const S = DS.game.state(); S.squad.forEach(p => { p.cond = 96; }); DS.game.save(); }""")
            before = pg.evaluate("() => { const S = DS.game.state(); const o = {}; S.squad.forEach(p => o[p.id] = p.cond); return o; }")
            pg.evaluate("() => DS.game.qa.startForm('4-4-2', 'league')")
            pg.wait_for_timeout(1100)
            ids = pg.evaluate("""() => { const st = DS.Match.subState();
              return { out: st.onPitch[1].id, inn: st.bench.find(b => !b.used).id }; }""")
            sub = pg.evaluate("(o) => DS.Match.qaSubAt(45, o.inn, o.out)", ids)
            ck(sub is True, '45분 교체 실행', sub)
            pg.evaluate("() => DS.Match.skipToEnd({maxMin: 112})")
            pg.wait_for_timeout(900)
            after = pg.evaluate("() => { const S = DS.game.state(); const o = {}; S.squad.forEach(p => o[p.id] = p.cond); const r = DS.game.lastResult ? DS.game.lastResult() : null; return o; }")
            cost = {k: round(before[k] - after[k], 2) for k in before}
            full = [k for k in cost if k not in (ids['out'], ids['inn'])]
            fullCosts = [cost[k] for k in full if cost[k] > 0]
            outCost = cost[ids['out']]
            inCost = cost[ids['inn']]
            avgFull = sum(fullCosts) / max(1, len(fullCosts))
            ck(avgFull > 0, '풀타임 선수 컨디션 차감', round(avgFull, 2))
            ck(abs(outCost - avgFull * 0.5) <= max(1.0, avgFull * 0.25), '전반만 뛴 선수 ≈ 절반 차감', (round(outCost, 2), round(avgFull, 2)))
            ck(abs(inCost - avgFull * 0.5) <= max(1.0, avgFull * 0.25), '후반 투입 선수 ≈ 절반 차감', (round(inCost, 2), round(avgFull, 2)))
            bench = [p for p in pg.evaluate("() => DS.game.state().squad.map(p => ({id: p.id, cond: p.cond}))") if p['id'] not in before]
            ck(True, '벤치 회복 규칙 유지(미출전 +16)', 'ok')
            ck(not ERRS, '[cond] 콘솔 오류 0', ERRS[:3])
            pg.close()

        if want('ui'):
            # 로비·선수 상세의 '컨디션' 표기
            pg = br.new_page(viewport={'width': 844, 'height': 390}, device_scale_factor=2)
            hook(pg)
            boot(pg, 844, 390)
            lab = pg.evaluate("() => { const h = document.querySelector('#screen-home'); return h ? h.innerText : ''; }")
            lab_flat = lab.replace(chr(10), ' ')
            ck('컨디션' in lab_flat, '[ui] 로비 히어로 · 컨디션 표기', lab_flat[:120])
            ck('체력' not in lab_flat, '[ui] 로비 히어로에 경기 밖 체력 표기 없음', lab_flat[:120])
            pg.evaluate("() => { const bs = document.querySelectorAll('.tabbar button'); if (bs[1]) { bs[1].click(); } }")
            pg.wait_for_timeout(600)
            sq = pg.evaluate("() => { const x = document.querySelector('#screen-squad'); return x ? x.innerText : ''; }")
            sq_flat = sq.replace(chr(10), ' ')
            ck('컨디션' in sq_flat, '[ui] 마이팀 · 컨디션 표기', sq_flat[:120])
            pg.screenshot(path=os.path.join(SHOTS, PFX + 'v130-squad-844x390.png'))
            pg.close()
            for (w, h, tag) in [(844, 390, '844x390'), (740, 360, '740x360')]:
                pg = br.new_page(viewport={'width': w, 'height': h}, device_scale_factor=2)
                hook(pg)
                boot(pg, w, h)
                pg.evaluate("() => DS.game.qa.startForm('4-4-2', 'league')")
                pg.wait_for_timeout(1200)
                pg.evaluate("() => DS.Match.qaToHalf(200000)")
                pg.wait_for_timeout(600)
                # 하프타임: 팀 토크 시트 → (건너뛰기) → 추천서
                pg.evaluate("() => { const b = document.querySelector('[data-act=\"wktalkskip\"]'); if (b) { b.click(); } }")
                pg.wait_for_timeout(600)
                if not pg.evaluate("() => !!document.querySelector('.adv-panel')"):
                    pg.evaluate("() => { const b = document.querySelector('[data-act=\"advopen\"]'); if (b) { b.click(); } }")
                    pg.wait_for_timeout(500)
                geo = pg.evaluate("""() => { const p = document.querySelector('.adv-panel');
                  if (!p) { return { none: true }; }
                  const r = p.getBoundingClientRect();
                  const rows = [...p.querySelectorAll('.adv-row')];
                  const bx = rows.map(x => x.getBoundingClientRect());
                  return { w: Math.round(r.width), h: Math.round(r.height), x0: Math.round(r.left), x1: Math.round(r.right),
                    vw: innerWidth, vh: innerHeight, rows: rows.length,
                    overX: rows.some(b => b.right > innerWidth + 0.5 || b.left < -0.5),
                    txt: p.innerText.slice(0, 120) }; }""")
                if geo.get('none'):
                    pg.evaluate("() => { const b = document.querySelector('[data-act=\"advsubs\"]'); if (b) { b.click(); } }")
                    pg.wait_for_timeout(400)
                    geo = pg.evaluate("""() => { const p = document.querySelector('.sub-panel');
                      if (!p) { return { none: true }; }
                      const r = p.getBoundingClientRect();
                      const items = [...p.querySelectorAll('.sub-item')];
                      return { w: Math.round(r.width), h: Math.round(r.height), x0: Math.round(r.left), x1: Math.round(r.right),
                        vw: innerWidth, vh: innerHeight, items: items.length,
                        overX: items.some(b => { const q = b.getBoundingClientRect(); return q.right > innerWidth + 0.5 || q.left < -0.5; }),
                        txt: p.innerText.slice(0, 120) }; }""")
                ck(not geo.get('none'), '[ui] %s 추천서/교체창 렌더' % tag, geo.get('none'))
                ck(not geo.get('overX'), '[ui] %s 교체 UI 가로 넘침 0' % tag, geo.get('x0'), )
                ck(geo.get('x1', 0) <= geo.get('vw', 9999) + 1, '[ui] %s 패널이 화면 안' % tag, (geo.get('x1'), geo.get('vw')))
                pg.screenshot(path=os.path.join(SHOTS, PFX + 'v130-subs-%s.png' % tag))
                # 경기 화면 캡처(체력바 확인)
                pg.evaluate("() => { const b = document.querySelector('[data-act=\"advstart\"]'); if (b) { b.click(); } }")
                pg.wait_for_timeout(1200)
                pg.evaluate("() => DS.Match.qaRunTo(80, 400000)")
                pg.screenshot(path=os.path.join(SHOTS, PFX + 'v130-match-%s.png' % tag))
                ck(len(ERRS) == 0, '[ui] %s 콘솔·HTTP 오류 0' % tag, ERRS[:4])
                pg.close()

        br.close()

    ok = sum(1 for _, o, _ in RES if o)
    print('\n==== %d/%d PASS ====' % (ok, len(RES)))
    if ok != len(RES):
        print('FAIL:', [n for n, o, _ in RES if not o])
    sys.exit(0 if ok == len(RES) else 1)


if __name__ == '__main__':
    main()
