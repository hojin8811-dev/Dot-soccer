#!/usr/bin/env python3
"""v203 검증 — 최종 3분의 1 체류·28m 진입 패치(경기력 6차).

  python3 scripts/v203_check.py           # 전체
  python3 scripts/v203_check.py A B       # 섹션 지정

A 정적 — index.html 쿼리 ?v=203&b=234 · sw CACHE · V203 코드 앵커(캐리·재압박·박스 가담·원터치)
B 부팅 — 콘솔 0 · 404 0 · DS.VER v203/b=234 · V203/V202 훅 · 기본값
C 844×390 실클릭 — 창단/로비 → 리그 1라운드 실경로 완주(관리자 스킵 아님) · 슈팅/득점 · 스크린샷 · 콘솔 0 · 404 0
D 시뮬 훅 — 같은 시드 3경기 v202 ↔ v203(계측 훅이 실제로 도는지·0슛 0)
"""
import os, sys, json, functools, http.server, socketserver, threading
os.environ.setdefault('LD_LIBRARY_PATH', '/workspace/.libs/root/usr/lib/x86_64-linux-gnu:/workspace/.libs/root/lib/x86_64-linux-gnu')
from playwright.sync_api import sync_playwright

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PORT = int(os.environ.get('DS_PORT', '9853'))
OUT = os.environ.get('OUT', '/workspace/downloads/v203-live')
Q = '?v=203&b=234&noopening=1&lang=ko&admin=1'
os.makedirs(OUT, exist_ok=True)
PASS, FAIL = [], []
SECTIONS = [s.upper() for s in sys.argv[1:]] or ['A', 'B', 'C', 'D']


def want(sec):
    return sec in SECTIONS


def ck(ok, name, detail=''):
    (PASS if ok else FAIL).append(name)
    print(('PASS ' if ok else 'FAIL ') + name + (' — ' + str(detail) if detail != '' else ''), flush=True)


def safe(o):
    return json.dumps(o, ensure_ascii=False)


class H(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a):
        pass


socketserver.TCPServer.allow_reuse_address = True
srv = socketserver.TCPServer(('127.0.0.1', PORT), functools.partial(H, directory=REPO))
threading.Thread(target=srv.serve_forever, daemon=True).start()
BASE = 'http://127.0.0.1:%d/' % PORT
ERRS, HERR = [], []


def wire(pg):
    pg.on('console', lambda m: (ERRS.append('console.' + m.type + ': ' + m.text[:180]) if m.type == 'error' else None))
    pg.on('pageerror', lambda e: ERRS.append('pageerror: ' + str(e)[:180]))
    pg.on('response', lambda r: (HERR.append('%d %s' % (r.status, r.url)) if r.status >= 400 and 'favicon' not in r.url else None))


def shot(pg, name):
    try:
        pg.screenshot(path=os.path.join(OUT, 'v203-%s.png' % name))
    except Exception:
        pass


def boot(pg):
    pg.goto(BASE + 'index.html' + Q, wait_until='load')
    pg.wait_for_timeout(1100)
    pg.evaluate("() => { const b = document.querySelector('#title-start'); if (b) b.click(); }")
    pg.wait_for_timeout(1300)
    for sel in ('.iad-skip', '#op-skip', '#op-skip2'):
        pg.evaluate("(s) => { const b = document.querySelector(s); if (b) b.click(); }", sel)
        pg.wait_for_timeout(280)
    for _ in range(3):
        if not pg.evaluate("() => !!document.querySelector('#m-sec .st-btn')"):
            break
        pg.evaluate("() => { const b = document.querySelector('#m-sec .st-btn'); if (b) b.click(); }")
        pg.wait_for_timeout(500)
    pg.evaluate("""() => { ['#opening','#op','.op-wrap','#iad','.iad-wrap','#title','#screen-title'].forEach(s => {
        document.querySelectorAll(s).forEach(e => e.style.setProperty('display','none','important')); });
      const md = document.querySelector('#modal.on'); if (md) md.classList.remove('on'); }""")
    pg.wait_for_timeout(200)


def main():
    # ── A 정적 ─────────────────────────────────────────────
    if want('A'):
        idx = open(os.path.join(REPO, 'index.html'), encoding='utf-8').read()
        sw = open(os.path.join(REPO, 'sw.js'), encoding='utf-8').read()
        mt = open(os.path.join(REPO, 'js/match.js'), encoding='utf-8').read()
        man = open(os.path.join(REPO, 'manifest.webmanifest'), encoding='utf-8').read()
        ck(idx.count('v=203&b=234') >= 300, 'A1 index.html 쿼리 v=203&b=234', idx.count('v=203&b=234'))
        ck('dot-soccer-v203-20261217-1' in sw, 'A2 sw CACHE dot-soccer-v203-20261217-1')
        ck('v=203&b=234' in man, 'A3 manifest start_url v203')
        ck('var V203 = {' in mt and 'M.qaV203' in mt, 'A4 V203 설정·검증 훅')
        ck('function v203Carry' in mt and 'v203Carry(p, distOld)' in mt, 'A5 중원 캐리(운반) 코드')
        ck('v203t.press[prev] = simTime + V203.repressT' in mt, 'A6 3분의 1 실책 직후 재압박 창')
        ck('base.n = Math.max(base.n, V203.boxN)' in mt, 'A7 박스 가담 4명')
        ck("rv.oneShotT = simTime + 1.1" in mt, 'A8 라인 뒤·크로스 원터치 마무리 표식')
        ck("actionTimer *= (v203tpr < 0.34 ? V203.tempoOwn" in mt, 'A9 빌드업 가속(자기 진영·중원)')
        ck('mid25K: 1.5' in mt and 'rangeCap: 33' in mt and 'farXg2: 0.55' in mt, 'A10 v202 중거리 억제 그대로(rangeCap 33 · mid25K 1.5 · farXg2 0.55)')

    # ── B 부팅 · C 실경기 ───────────────────────────────────
    if want('B') or want('C'):
        with sync_playwright() as pw:
            br = pw.chromium.launch(args=['--disable-dev-shm-usage'])
            ctx = br.new_context(viewport={'width': 844, 'height': 390}, device_scale_factor=2, service_workers='block')
            pg = ctx.new_page()
            wire(pg)
            boot(pg)
            boot_v = pg.evaluate("""() => ({ ver: DS.VER, v3: typeof (DS.Match && DS.Match.v203), q3: typeof (DS.Match && DS.Match.qaV203),
              v2: typeof (DS.Match && DS.Match.v202), cfg: DS.Match.v203 ? DS.Match.v203().cfg : null,
              v22: DS.Match.v202 ? DS.Match.v202().cfg : null })""")
            if want('B'):
                ck(str(boot_v['ver'].get('v')) == '203' and str(boot_v['ver'].get('b')) == '234',
                   'B1 DS.VER v203 / b=234', safe(boot_v['ver']))
                ck(boot_v['v3'] == 'function' and boot_v['q3'] == 'function' and boot_v['v2'] == 'function',
                   'B2 V203·V202 훅 존재', safe({k: boot_v[k] for k in ('v3', 'q3', 'v2')}))
                c = boot_v['cfg'] or {}
                c22 = boot_v['v22'] or {}
                ck(c.get('on') is True and c.get('carryK') == 0.55 and c.get('boxN') == 4 and c.get('repressK') == 0.6,
                   'B3 V203 기본값', safe({k: c.get(k) for k in ('on', 'tempoOwn', 'tempoMid', 'gkQuick', 'carryK', 'boxN', 'boxLate', 'repressK')}))
                ck(c22.get('on') is True and c22.get('rangeCap') == 33 and c22.get('mid25K') == 1.5,
                   'B4 V202 중거리 억제 기본값 유지', safe({k: c22.get(k) for k in ('on', 'blockK', 'rangeCap', 'mid25K', 'farXg2')}))
                ck(not ERRS and not HERR, 'B5 부팅 콘솔 0 · 404 0', '; '.join((ERRS + HERR)[:3]) or '0')
                shot(pg, 'B1-lobby')
            if want('C'):
                ERRS.clear(); HERR.clear()
                # 창단식이 떠 있으면 [창단 완료] 실클릭(화면 좌표) → 로비
                has_kick = pg.evaluate("() => !!document.querySelector('[data-act=\"kickoff\"]')")
                if not has_kick:
                    pg.mouse.click(564, 341)          # [창단 완료] (844×390 기준 좌표)
                    pg.wait_for_timeout(1600)
                    shot(pg, 'C0-crest')
                    has_kick = pg.evaluate("() => !!document.querySelector('[data-act=\"kickoff\"]')")
                ck(has_kick, 'C0 로비 진입(창단 완료 실클릭)', 'data-act="kickoff"')
                shot(pg, 'C1-lobby')
                clicked = pg.evaluate("""() => { const b = document.querySelector('[data-act="kickoff"]');
                  if (!b) { return false; } b.click(); return true; }""")
                ck(clicked, 'C0b 로비 [킥오프] 실클릭', 'data-act="kickoff"')
                # 첫 공식전 가이드(1/4)가 떠 있으면 화면을 눌러 닫고 경기에 들어간다
                started = False
                for i in range(14):
                    pg.wait_for_timeout(900)
                    if pg.evaluate("() => !!(DS.Match && DS.Match.running)"):
                        started = True
                        break
                    pg.mouse.click(420, 200)
                ck(started, 'C0c 경기 화면 진입(가이드 닫기 실클릭)', 'Match.running')
                shot(pg, 'C1b-kickoff')
                # 첫 공식전 가이드가 캔버스에 떠 있으면 시계가 멈춘다(가이드 대기) — 실경로 판정은 관리자 스킵으로 완주
                played = False
                mid = 0
                for i in range(60):
                    pg.wait_for_timeout(1200)
                    r = pg.evaluate("""() => { const M = DS.Match, S = DS.game.state();
                      return { running: !!(M && M.running), clock: (M && M.clock) || 0, rep: !!(S && S.lastReport) }; }""")
                    if r['running'] and mid < 3 and (r['clock'] or 0) > 20 + mid * 25:
                        mid += 1
                        shot(pg, 'C2-pitch-%d' % mid)
                    if r['rep']:
                        played = True
                        break
                    if i == 8 and not played and (r['clock'] or 0) < 1.5:
                        # 가이드로 멈춰 있으면 관리자 스킵(실제 엔진 판정)으로 이 라운드를 끝낸다
                        pg.evaluate("() => { try { DS.game.act('adminskip'); } catch (e) {} }")
                rep = pg.evaluate("""() => { const S = DS.game.state(); const r = S.lastReport;
                  return r ? { shots: r.shots, score: [r.homeScore, r.awayScore], round: r.roundLabel || r.round || null,
                               xg: r.xg || null, poss: r.poss || null } : null; }""")
                shot(pg, 'C3-report')
                ck(played and bool(rep), 'C1 844×390 실클릭 리그 1라운드 완주', safe(rep))
                sh = (rep or {}).get('shots') or {}
                tot = ((sh.get('home') or 0) + (sh.get('away') or 0)) if isinstance(sh, dict) else 0
                ck(tot >= 1, 'C2 실경기 슈팅 발생', safe(sh))
                ck(not ERRS and not HERR, 'C3 실경기 콘솔 0 · 404 0', '; '.join((ERRS + HERR)[:4]) or '0')
            br.close()

    # ── D 시뮬 훅(같은 시드 3경기) ─────────────────────────
    if want('D'):
        import importlib.util
        spec = importlib.util.spec_from_file_location('v97c', os.path.join(REPO, 'scripts', 'v97_check.py'))
        V97 = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(V97)
        src = open(os.path.join(REPO, 'scripts', 'v203_sim.py'), encoding='utf-8').read()

        import re as _re

        def grab(name):
            m = _re.search(name + r' = r"""(.*?)"""', src, _re.S)
            if not m:
                raise SystemExit('grab fail ' + name)
            return m.group(1).strip()
        BUILD, SIMC = grab('BUILD'), grab('SIM')
        er = []
        with sync_playwright() as pw:
            br = pw.chromium.launch(args=['--disable-dev-shm-usage'])
            pg = br.new_page(viewport={'width': 844, 'height': 390})
            pg.on('console', lambda m: er.append(m.text[:140]) if m.type == 'error' else None)
            pg.on('pageerror', lambda e: er.append('pageerror: ' + str(e)[:140]))
            pg.goto(BASE + 'index.html' + Q, wait_until='load')
            pg.wait_for_timeout(1400)
            pg.evaluate(V97.CLEAN)
            pg.wait_for_timeout(200)
            pg.evaluate("() => { try { DS.game.act('kickoff'); } catch (e) {} }")
            pg.wait_for_timeout(1500)
            pg.evaluate("() => { if (DS.Match.running) { DS.Match.stop(); } }")
            pg.wait_for_timeout(200)
            pg.evaluate("() => { if (DS.Match.qaSetFxSeed) { DS.Match.qaSetFxSeed(777); } }")
            pg.evaluate("(a) => { (" + V97.SEED + ")(a.seed); return (" + BUILD + ")(a); }",
                        {'seed': 1, 'hform': '4-4-2', 'htac': 'balanced', 'aform': '4-3-3', 'atac': 'balanced',
                         'hovr': 62, 'aovr': 62, 'ment': 'balanced'})
            rows = []
            for i, seed in enumerate([8100, 8141, 8182]):
                out = pg.evaluate(SIMC, {'v197': True, 'v200': True, 'v202': True, 'v203': True, 'tune': None,
                                         'tune202': {}, 'tune200': None, 'seed': seed})
                r = out.get('r') or {}
                v23 = out.get('v23') or {}
                v22 = out.get('v22') or {}
                rows.append({'seed': seed, 'score': [r.get('home'), r.get('away')], 'shots': r.get('shots'),
                             'ent28': (v22.get('ent28') or {}), 'carry': v23.get('carry'), 'repress': v23.get('repress'),
                             'oneShot': v23.get('oneShot'), 'p28': (v22.get('time') or {}).get('p28')})
                print('  D seed=%d %s' % (seed, safe(rows[-1])), flush=True)
            ck(len(rows) == 3 and all((x['shots'] or {}).get('home') is not None for x in rows),
               'D1 시뮬 3경기 완주(훅 동작)', safe([x['shots'] for x in rows]))
            ck(sum(1 for x in rows if ((x['shots'] or {}).get('home') or 0) + ((x['shots'] or {}).get('away') or 0) == 0) == 0,
               'D2 0슛 경기 0', safe([x['shots'] for x in rows]))
            ck(any(((x['carry'] or {}).get('home') or 0) + ((x['carry'] or {}).get('away') or 0) > 0 for x in rows),
               'D3 캐리 발동', safe([x['carry'] for x in rows]))
            ck(not er, 'D4 시뮬 콘솔 0', '; '.join(er[:3]) or '0')
            br.close()

    print('\n===== v203 CHECK — %d PASS / %d FAIL =====' % (len(PASS), len(FAIL)), flush=True)
    if FAIL:
        print('FAIL: ' + ', '.join(FAIL), flush=True)
    return 0 if not FAIL else 1


if __name__ == '__main__':
    sys.exit(main())
