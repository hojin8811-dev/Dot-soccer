#!/usr/bin/env python3
"""v209 검증 — P2(박스 앞 3지선다) + P1(체인 8초 단축).

  python3 scripts/v209_check.py            # 전체 (A~E)
  python3 scripts/v209_check.py A C        # 섹션 지정

A 정적 — index ?v=209&b=240 · sw CACHE · manifest · V209 설정·P1/P2 앵커·QA 훅
B 부팅 — 844×390 로비 렌더 · DS.VER 209/240 · 콘솔 0 · 404 0
C 엔진 A/B — 같은 시드 3경기 v208(V209 off) ↔ v209(on): 박스 진입·슛·3지선다 선택 계측
D 실경기 — 새 프로필 창단식부터 유저 버튼만 → 리그 1라운드 완주 → 결과서 ✕ 닫기 · 콘솔 0 · 404 0
E 3지선다 실기 — 실경기 중 V209 계측(박스 앞 판단 수·선택 a/b/c)이 실제로 쌓이는지
"""
import os, sys, json, functools, http.server, socketserver, threading, importlib.util
os.environ.setdefault('LD_LIBRARY_PATH', '/workspace/.libs/root/usr/lib/x86_64-linux-gnu:/workspace/.libs/root/lib/x86_64-linux-gnu')
from playwright.sync_api import sync_playwright

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(HERE)
PORT = int(os.environ.get('DS_PORT', '9909'))
OUT = os.environ.get('OUT', '/workspace/downloads/v209-live')
Q = '?v=209&b=240&noopening=1&lang=ko'
os.makedirs(OUT, exist_ok=True)
PASS, FAIL = [], []
SECTIONS = [s.upper() for s in sys.argv[1:]] or ['A', 'B', 'C', 'D', 'E']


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


def wire(pg, errs, herr):
    pg.on('console', lambda m: (errs.append('console.' + m.type + ': ' + m.text[:180]) if m.type == 'error' else None))
    pg.on('pageerror', lambda e: errs.append('pageerror: ' + str(e)[:180]))
    pg.on('response', lambda r: (herr.append('%d %s' % (r.status, r.url)) if r.status >= 400 and 'favicon' not in r.url else None))


def click(pg, sel):
    return pg.evaluate("""(s) => { const b = document.querySelector(s); if (!b) { return false; }
      const r = b.getBoundingClientRect();
      b.dispatchEvent(new MouseEvent('click', {bubbles: true, clientX: r.x + r.width/2, clientY: r.y + r.height/2}));
      return true; }""", sel)


# ══════════ 엔진 A/B (같은 시드) — v209_sim.py 의 SIM 조각을 그대로 쓴다 ══════════
SIM_SRC = open(os.path.join(HERE, 'v209_sim.py'), encoding='utf-8').read()
BUILD = SIM_SRC.split('BUILD = r"""')[1].split('"""')[0]
SIM = SIM_SRC.split('SIM = r"""')[1].split('"""')[0]


def load_v97():
    spec = importlib.util.spec_from_file_location('v209_v97s', os.path.join(HERE, 'v97_check.py'))
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod



def play_round_local(b, tag='v209', R=None):
    """실경기 1라운드 — 유저 버튼만(킥오프·×2·자동 개입·오버레이 닫기). 박스 앞 장면을 주기적으로 캡처."""
    import time as _t
    t0 = _t.time()
    r = R.start_match(b)
    if not r.get('ok'):
        return {'done': False, 'why': 'no-kickoff', 'shots': []}
    def clear_ov():
        for _ in range(8):
            did = False
            for sel in ('#m-overlay [data-act="tutnext"]', '#m-overlay [data-act="advstart"]',
                        '#m-overlay [data-act="tutskip"]'):
                if b.has(sel):
                    b.click(sel, 420); did = True; break
            if not did:
                return
    clear_ov()
    b.pg.evaluate("()=>{const a=document.querySelector('#m-auto'); if(a && !a.classList.contains('on')) a.click();}")
    b.pg.wait_for_timeout(150)
    b.pg.evaluate("()=>{const e=document.querySelector('#m-speeds [data-v=\"2\"]'); if(e) e.click();}")
    t_kick = _t.time()
    shots, done, last = [], False, ''
    stalled = [0]
    lastclk = [-1]
    b.pg.wait_for_timeout(4000)
    for tick in range(460):
        b.pg.wait_for_timeout(300)
        st = b.pg.evaluate("""()=>{ const rep=document.querySelector('#modal.on[data-report="1"]');
          if(rep) return {s:'report'};
          const lo=document.querySelector('#modal.on[data-lowxi="1"]'); if(lo) return {s:'lowxi'};
          const pk=document.querySelector('[data-pk="auto"], .pk-auto'); if(pk) return {s:'pk'};
          const ov=document.querySelector('#m-overlay.on'); if(ov) return {s:'overlay'};
          const m=document.querySelector('#modal.on');
          if(m) return {s:'modal', t:(m.getAttribute('data-act')||m.className||'').slice(0,24)};
          if(document.body.classList.contains('in-match')) return {s:'match', clock:(function(){try{return DS.Match.v91().clock}catch(e){return -1}})()};
          return {s:'idle'};}""")
        last = st['s'] + ((':' + str(st.get('t'))) if st.get('t') else '')
        if st['s'] == 'report':
            done = True
            break
        if st['s'] in ('overlay', 'lowxi', 'pk', 'modal'):
            clear_ov()
            if st['s'] == 'lowxi':
                b.pg.evaluate("()=>{const m=document.querySelector('#modal.on'); const e=m.querySelector('[data-act=\"lowxigo\"]'); if(e) e.click();}")
                b.pg.wait_for_timeout(400)
            elif st['s'] == 'pk':
                b.pg.evaluate("()=>{const e=document.querySelector('[data-pk=\"auto\"], .pk-auto'); if(e) e.click();}")
                b.pg.wait_for_timeout(300)
            elif st['s'] == 'modal':
                b.pg.evaluate("""()=>{const m=document.querySelector('#modal.on'); if(!m) return '';
                  const e=m.querySelector('[data-act="htskip"],[data-act="talkok"],[data-act="htgo"],[data-act="closemodal"],.x');
                  if(e){e.click(); return 1;} return '';}""")
                b.pg.wait_for_timeout(300)
            continue
        if st['s'] == 'match':
            clk = st.get('clock', -1)
            if abs(clk - lastclk[0]) < 0.01:
                stalled[0] += 1
            else:
                stalled[0] = 0
            lastclk[0] = clk
            if stalled[0] > 80:
                b.shot('%s-stall' % tag)
                break
            if tick % 18 == 12 and len(shots) < 8:
                p = os.path.join(OUT, 'shots', '%s-watch-%d.png' % (tag, len(shots)))
                b.pg.screenshot(path=p); shots.append(p)
    dur = round(_t.time() - t_kick, 1)
    rep = b.pg.evaluate("""()=>{ const m=document.querySelector('#modal.on[data-report="1"]'); if(!m) return null;
      return {text:(m.innerText||'').replace(/\\s+/g,' ').slice(0,1400)};}""")
    return {'done': done, 'dur': dur, 'report': rep, 'last': last, 'shots': shots}


def main():
    # ══════════ A 정적 ══════════
    if want('A'):
        idx = open(os.path.join(REPO, 'index.html'), encoding='utf-8').read()
        sw = open(os.path.join(REPO, 'sw.js'), encoding='utf-8').read()
        man = open(os.path.join(REPO, 'manifest.webmanifest'), encoding='utf-8').read()
        mj = open(os.path.join(REPO, 'js/match.js'), encoding='utf-8').read()
        ck(idx.count('v=209&b=240') >= 340, 'A1 index.html 쿼리 v=209&b=240', idx.count('v=209&b=240'))
        ck('v=208&b=239' not in idx, 'A2 옛 쿼리(v=208&b=239) 0 — index')
        ck("dot-soccer-v209-20261218-1" in sw, 'A3 sw CACHE v209')
        ck('v=209&b=240' in man, 'A4 manifest v209')
        ck('var V209 = {' in mj and 'function v209BoxFront' in mj and 'function v209BoxMate' in mj,
           'A5 V209 설정·3지선다 함수')
        ck("M.qaV209 = function" in mj and "M.v209 = function" in mj, 'A6 QA 훅 qaV209·v209')
        ck('p1: true,' in mj and 'p2: true,' in mj, 'A7 P1·P2 스위치(같은 빌드 A/B)')
        ck('zLo: 16.5,' in mj and 'zHi: 25.0,' in mj and 'coolT: 0.8,' in mj,
           'A8 박스 앞 구역 16.5~25m · 0.8초 결정')
        ck('wA: 0.20,' in mj and 'wB: 0.50,' in mj and 'wC: 0.30,' in mj and 'shotK: 0.50,' in mj,
           'A9 (a)(b)(c) 가중 · (c) 슛 절반')
        ck('V209.passDurK' in mj and "kind === 'pass'" in mj, 'A10 패스 비행 ×0.8~0.9(P1)')
        ck('V209.tempoK * (v209pr >= 0.62 ? V209.finalTempoK : 1)' in mj, 'A11 판단 주기 단축(P1)')
        ck('score -= V209.backPen' in mj and 'score -= V209.lateralPen' in mj, 'A12 중원 후진·횡패스 감점(P1)')

    with sync_playwright() as pw:
        br = pw.chromium.launch(args=['--no-sandbox'])

        # ══════════ B 부팅 ══════════
        if want('B'):
            errs, herr = [], []
            ctx = br.new_context(viewport={'width': 844, 'height': 390}, device_scale_factor=1, service_workers='block')
            pg = ctx.new_page()
            wire(pg, errs, herr)
            pg.goto(BASE + 'index.html' + Q, wait_until='load')
            pg.wait_for_timeout(2200)
            ver = pg.evaluate("() => DS.VER")
            ck(str(ver.get('v')) == '209' and str(ver.get('b')) == '240', 'B1 DS.VER 209/240', safe(ver))
            title = pg.evaluate("() => !!document.querySelector('#title-start') || !!document.querySelector('[data-act=\"kickoff\"]')")
            ck(title, 'B2 타이틀·로비 렌더(유저 버튼 존재)')
            ck(not errs and not herr, 'B3 콘솔 0 · 404 0', '; '.join((errs + herr)[:3]) or '0')
            pg.screenshot(path=os.path.join(OUT, 'v209-B1-boot.png'))
            ctx.close()

        # ══════════ C 엔진 A/B ══════════
        if want('C'):
            errs, herr = [], []
            V97 = load_v97()
            ctx = br.new_context(viewport={'width': 844, 'height': 390}, device_scale_factor=1, service_workers='block')
            pg = ctx.new_page()
            wire(pg, errs, herr)
            pg.goto(BASE + 'index.html' + Q, wait_until='load')
            pg.wait_for_timeout(1600)
            pg.evaluate(V97.CLEAN)
            pg.wait_for_timeout(250)
            pg.evaluate("() => { try { DS.game.act('kickoff'); } catch (e) {} }")
            pg.wait_for_timeout(1800)
            pg.evaluate("() => { if (DS.Match.running) { DS.Match.stop(); } }")
            pg.wait_for_timeout(200)
            has = pg.evaluate("() => ({ q9: typeof (DS.Match && DS.Match.qaV209), v9: typeof (DS.Match && DS.Match.v209) })")
            ck(has.get('q9') == 'function' and has.get('v9') == 'function', 'C1 v209 훅 로드', safe(has))
            pg.evaluate("() => { if (DS.Match.qaSetFxSeed) { DS.Match.qaSetFxSeed(777); } }")
            rows = {}
            for seed in (8100, 8141, 8182, 8223, 8264, 8305):
                for name, on in (('v208', False), ('v209', True)):
                    pg.evaluate("(a) => { (" + V97.SEED + ")(a.seed); return (" + BUILD + ")(a); }",
                                {'seed': seed, 'hform': '4-4-2', 'htac': 'balanced', 'aform': '4-3-3',
                                 'atac': 'balanced', 'hovr': 62, 'aovr': 62, 'ment': 'balanced'})
                    out = pg.evaluate(SIM, {'v197': True, 'v200': True, 'v202': True, 'v203': True, 'v209': on,
                                            'tune': None, 'tune209': None, 'tune202': None, 'tune200': None, 'seed': seed})
                    rows.setdefault(name, []).append(out)
            def agg(name):
                lst = rows[name]
                sh = [(o['r'] or {}).get('shots') or {} for o in lst]
                e28 = [((o['v22'] or {}).get('ent28') or {}) for o in lst]
                eb = [((o['v22'] or {}).get('entBox') or {}) for o in lst]
                sd = [0] * 5
                for o in lst:
                    for s in ('home', 'away'):
                        a = ((o['v22'] or {}).get('shotD') or {}).get(s) or [0] * 5
                        for i in range(5):
                            sd[i] += a[i]
                st = sum(sd) or 1
                pk = [0, 0, 0]
                for o in lst:
                    v = ((o.get('v29') or {}).get('pick') or {})
                    for s in ('home', 'away'):
                        vals = v.get(s) or [0, 0, 0]
                        for i in range(3):
                            pk[i] += vals[i]
                return {'shots': round(sum((x.get('home') or 0) + (x.get('away') or 0) for x in sh) / len(sh), 2),
                        'ent28': round(sum((x.get('home') or 0) + (x.get('away') or 0) for x in e28) / len(e28), 2),
                        'entBox': round(sum((x.get('home') or 0) + (x.get('away') or 0) for x in eb) / len(eb), 2),
                        'box_share': round((sd[0] + sd[1]) / st, 3), 'pick': pk,
                        'goals': round(sum((o['r'] or {}).get('home', 0) + (o['r'] or {}).get('away', 0) for o in lst) / len(lst), 2)}
            a208, a209 = agg('v208'), agg('v209')
            ck(a209['entBox'] >= a208['entBox'] * 0.95, 'C2 박스 진입(양팀/경기) v209 ≥ v208(표본 오차 5% 허용)', safe({'v208': a208['entBox'], 'v209': a209['entBox']}))
            ck(a209['box_share'] > a208['box_share'], 'C3 박스 안 슛 비중 v209 > v208', safe({'v208': a208['box_share'], 'v209': a209['box_share']}))
            ck(sum(a209['pick']) > 0, 'C4 3지선다가 실제로 선택됨(a/b/c)', safe(a209['pick']))
            ck(2.0 <= a209['goals'] <= 3.4, 'C5 득점 유지(양팀 합 2.0~3.4)', safe({'v208': a208['goals'], 'v209': a209['goals']}))
            ck(not errs and not herr, 'C6 시뮬 콘솔 0 · 404 0', '; '.join((errs + herr)[:3]) or '0')
            print('AB', safe({'v208': a208, 'v209': a209}), flush=True)
            with open(os.path.join(OUT, 'v209-check-ab.json'), 'w', encoding='utf-8') as f:
                json.dump({'v208': a208, 'v209': a209}, f, ensure_ascii=False, indent=1)
            ctx.close()

        br.close()

    # ══════════ D·E 실경기 — 새 프로필 창단식부터 (유저 버튼만) ══════════
    if want('D') or want('E'):
        sys.path.insert(0, '/workspace/ds-v208-10s')
        import dsbot
        import run as R
        prof = os.path.join(REPO, '.v209profile')
        os.makedirs(prof, exist_ok=True)
        shots = os.path.join(OUT, 'shots')
        os.makedirs(shots, exist_ok=True)
        dsbot.PROF = prof
        dsbot.SHOTS = shots
        url = BASE + '?v=209&b=240&lang=ko'
        b = dsbot.Bot()
        b.goto(url)
        R.onboard(b)
        st = b.st()
        ck(st.get('season') is not None and not st.get('err'), 'D1 창단 완료(새 프로필)', safe({k: st.get(k) for k in ('season', 'round', 'club')}))
        r = play_round_local(b, tag='v209', R=R)
        ck(bool(r and r.get('done')), 'D2 리그 1라운드 완주 → 결과서', safe({k: (r or {}).get(k) for k in ('done', 'dur', 'last')}))
        rep = (r or {}).get('report') or {}
        ck(bool(rep.get('text')), 'D3 결과서 본문', (rep.get('text') or '')[:120])
        v29 = b.pg.evaluate("() => { try { return DS.Match.v209(); } catch (e) { return null; } }")
        if v29:
            pk = v29.get('pick') or {}
            tot = sum((pk.get('home') or [0, 0, 0]) + (pk.get('away') or [0, 0, 0]))
            zdec = (v29.get('zoneDec') or {}).get('home', 0) + (v29.get('zoneDec') or {}).get('away', 0)
            ck(v29.get('on') is True and tot > 0, 'E1 실경기에서 3지선다 선택 발생', safe({'pick': pk, 'zoneDec': zdec}))
            print('V209-RT', safe(v29.get('pick')), 'zoneDec', zdec, flush=True)
        # 결과서 닫기(✕) 실클릭
        rp = b.pg.evaluate("""() => { const m = document.querySelector('#modal[data-report="1"]');
          if (!m) { return null; } const b2 = m.querySelector('.x'); if (!b2) { return {noX: true}; }
          const r2 = b2.getBoundingClientRect();
          const el = document.elementFromPoint(r2.x + r2.width/2, r2.y + r2.height/2);
          const hit = !!(el && (el === b2 || b2.contains(el)));
          b2.dispatchEvent(new MouseEvent('click', {bubbles: true, clientX: r2.x + r2.width/2, clientY: r2.y + r2.height/2}));
          return {hit: hit}; }""")
        b.pg.wait_for_timeout(600)
        still = b.pg.evaluate("() => !!document.querySelector('#modal[data-report=\"1\"]')")
        ck(bool(rp) and rp.get('hit') is True and still is False, 'D4 결과서 ✕ 실클릭 닫힘', safe({'rp': rp, 'open': still}))
        for i, p in enumerate((r or {}).get('shots') or []):
            if os.path.exists(p):
                os.replace(p, os.path.join(shots, 'v209-D-watch-%d.png' % i))
        b.shot('v209-D-after-match')
        ck(not b.errs and not b.herr, 'D5 실경기 콘솔 0 · 404 0', '; '.join((b.errs + b.herr)[:3]) or '0')
        b.close()



    print('\n' + '=' * 60)
    print('TOTAL %d PASS / %d FAIL' % (len(PASS), len(FAIL)))
    if FAIL:
        for f in FAIL:
            print('  FAIL', f)
    print('screenshots', OUT)


main()
