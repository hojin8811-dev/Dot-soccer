#!/usr/bin/env python3
"""v200 검증 — 중원 돌파·중거리 슛 억제 · 슈퍼세이브 컷인 모순 수정 · 컷인 표시 시간 단축.

  python3 scripts/v200_check.py            # 전체
  python3 scripts/v200_check.py A B C D    # 섹션 지정

A 정적 — 버전·캐시(?v=200&b=231 · sw CACHE) · 코드 앵커(컷인 시간·세이브 컷인 게이트)
B 부팅 — 콘솔 0 · 404 0 · DS.VER v200/b=231 · v200 기본값(중거리 억제·컷인 0.70)
C 실경기 완주(ko · 844×390 실클릭) — 콘솔 0 · 404 0 · 결과서 · 슛 수
D 컷인 — 슈퍼세이브 웹툰 컷인 0.7초 표시·그동안 경기 시계 정지 · 해제 후 재개
"""
import os, sys, re, json, functools, http.server, socketserver, threading
os.environ.setdefault('LD_LIBRARY_PATH', '/workspace/.libs/root/usr/lib/x86_64-linux-gnu:/workspace/.libs/root/lib/x86_64-linux-gnu')
from playwright.sync_api import sync_playwright

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PORT = int(os.environ.get('DS_PORT', '9841'))
OUT = os.environ.get('OUT', '/workspace/downloads/v200-live')
STATE_2R = os.environ.get('STATE_2R', '/workspace/downloads/v189/state-2r.json')
Q = '?v=200&b=231&noopening=1'
os.makedirs(OUT, exist_ok=True)
PASS, FAIL = [], []


def ck(ok, name, detail=''):
    (PASS if ok else FAIL).append(name)
    print(('PASS ' if ok else 'FAIL ') + name + (' — ' + str(detail) if detail else ''), flush=True)


def clean(s):
    return str(s).encode('utf-8', 'replace').decode('utf-8') if isinstance(s, str) else s


def safe(o):
    return clean(json.dumps(o, ensure_ascii=False))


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
        pg.screenshot(path=os.path.join(OUT, 'v200-%s.png' % name))
    except Exception:
        pass


def hide_overlays(pg):
    pg.evaluate("""() => { ['#opening','#op','.op-wrap','#iad','.iad-wrap','#title','#screen-title'].forEach(s => {
        document.querySelectorAll(s).forEach(e => e.style.setProperty('display','none','important')); });
      const md = document.querySelector('#modal.on'); if (md) { md.classList.remove('on'); } }""")
    pg.wait_for_timeout(120)


def close_modals(pg, n=4):
    for _ in range(n):
        st = pg.evaluate("""() => {
          const e = document.querySelector('#modal.on');
          if (!e) { return ''; }
          const c = e.querySelector('[data-act="closemodal"], .st-next, .sheet-x');
          if (c) { c.click(); return 'x'; }
          e.classList.remove('on'); return 'n'; }""")
        if not st:
            return
        pg.wait_for_timeout(140)


def boot(pg, lang='ko', extra=''):
    pg.goto(BASE + 'index.html' + Q + '&lang=' + lang + extra, wait_until='load')
    pg.wait_for_timeout(600)
    pg.evaluate("() => { const b = document.querySelector('#title-start'); if (b) b.click(); }")
    pg.wait_for_timeout(1100)
    for sel in ('.iad-skip', '#op-skip', '#op-skip2'):
        pg.evaluate("(s) => { const b = document.querySelector(s); if (b) b.click(); }", sel)
        pg.wait_for_timeout(350)
    for _ in range(3):
        if not pg.evaluate("() => !!document.querySelector('#m-sec .st-btn')"):
            break
        pg.evaluate("() => { const b = document.querySelector('#m-sec .st-btn'); if (b) b.click(); }")
        pg.wait_for_timeout(700)
    close_modals(pg, 4)
    pg.wait_for_timeout(250)


def new_ctx(br, lang='ko', extra=''):
    st = STATE_2R if os.path.exists(STATE_2R) else None
    ctx = br.new_context(viewport={'width': 844, 'height': 390}, device_scale_factor=2,
                         storage_state=st, service_workers='block')
    pg = ctx.new_page()
    wire(pg)
    boot(pg, lang, extra)
    hide_overlays(pg)
    return ctx, pg


def enter_match(pg, speed=4):
    pg.evaluate("() => { const b = document.querySelector('[data-act=\"tab\"][data-tab=\"match\"]'); if (b) b.click(); }")
    pg.wait_for_timeout(700)
    for _ in range(14):
        if pg.evaluate("() => !!document.querySelector('[data-act=\"kickoff\"]')"):
            break
        pg.wait_for_timeout(250)
    pg.evaluate("() => { const b = document.querySelector('[data-act=\"kickoff\"]'); if (b) b.click(); }")
    pg.wait_for_timeout(1100)
    if pg.evaluate("() => !!document.querySelector('#modal.on[data-lowxi=\"1\"]')"):
        pg.evaluate("() => { const b = document.querySelector('#modal.on [data-act=\"lowxigo\"]'); if (b) b.click(); }")
        pg.wait_for_timeout(1100)
    for _ in range(10):
        pg.wait_for_timeout(200)
        pg.evaluate("() => { const b = document.querySelector('[data-act=\"tutskip\"]'); if (b) b.click(); }")
        close_modals(pg, 1)
    ok = pg.evaluate("() => document.body.classList.contains('in-match')")
    if ok and speed:
        pg.evaluate("(s) => { try { DS.Match.setSpeed(s); } catch (e) {} }", speed)
    return ok


def play_to_end(pg, max_loops=260):
    for _ in range(max_loops):
        pg.wait_for_timeout(300)
        st = pg.evaluate("""() => {
          const t = document.querySelector('[data-act="tutskip"]'); if (t) t.click();
          const pk = document.querySelector('[data-pk="auto"], .pk-auto'); if (pk) { pk.click(); return 'pk'; }
          const rep = document.querySelector('#modal.on[data-report="1"]');
          if (rep && rep.querySelector('.rs')) { return 'end'; }
          const adv = document.querySelector('#m-overlay.on .adv-panel, #m-overlay.on .sub-head');
          if (adv) { return 'half'; }
          return ''; }""")
        if st == 'pk':
            pg.wait_for_timeout(400)
            continue
        if st == 'end':
            return True
        if st == 'half':
            pg.evaluate("""() => { const b = document.querySelector('#m-overlay.on [data-act="advstart"]') ||
              document.querySelector('#m-overlay.on [data-act="advclose"]') ||
              document.querySelector('#m-overlay.on [data-act="subclose"]') || document.querySelector('#m-overlay.on [data-act="halftime2"]');
              if (b) b.click(); }""")
            pg.wait_for_timeout(400)
            pg.evaluate("() => { try { DS.Match.setSpeed(4); } catch (e) {} }")
    return False


# ───────────────────────── A
def sec_A(br=None):
    idx = open(os.path.join(REPO, 'index.html'), encoding='utf-8').read()
    sw = open(os.path.join(REPO, 'sw.js'), encoding='utf-8').read()
    mf = open(os.path.join(REPO, 'manifest.webmanifest'), encoding='utf-8').read()
    js = open(os.path.join(REPO, 'js', 'match.js'), encoding='utf-8').read()
    n_new = idx.count('v=200&b=231')
    ck(n_new >= 300 and 'v=199&b=230' not in idx, 'A1 index.html 쿼리 전부 ?v=200&b=231', n_new)
    ck("var CACHE = 'dot-soccer-v200-20261217-1';" in sw and 'dot-soccer-v199' not in sw.split('\n')[1], 'A2 sw.js CACHE v200')
    ck('./css/v199.css?v=200&b=231' in sw and './js/i18n/v199-tags.js?v=200&b=231' in sw, 'A3 sw 프리캐시 v199 자산 유지')
    ck('index.html?v=200&b=231' in mf, 'A4 manifest start_url v200')
    # 코드 앵커 — 컷인 시간 단축 · 세이브 컷인 게이트 · 중거리 억제 키
    ck("cutinHold = cutinCritical() ? 0 : (V200.on ? 0.70 : 1.7);" in js, 'A5 전술 일러 cutinHold 0.70')
    ck("cutinHold = V200.on ? 0.70 : 1.05;" in js, 'A6 레전드 컷인 cutinHold 0.70')
    ck("opts.ms || (V200.on ? 700 : 1000)" in js, 'A7 웹툰 컷인 표시 700ms')
    ck("if (V200.on && kind === 'save') { wcutPause = v200wms / 1000; }" in js, 'A8 슈퍼세이브 컷인 중 시계 정지(wcutPause)')
    ck("} else if (!parry && !v200SaveHold) {" in js and 'function v200SaveCutin(gk)' in js, 'A9 SUPER SAVE 컷인 = 클린 세이브/아웃 확인 뒤에만')
    ck("farXgK: 0.6" in js and "arcShotK: 0.6" in js and "boxShotK: 2.1" in js, 'A10 중거리 억제·박스 가중 기본값')
    ck("M.qaV200 = function" in js and "M.v200 = function" in js, 'A11 v200 QA 훅')
    print('A done', len(PASS), 'PASS', len(FAIL), 'FAIL', flush=True)


# ───────────────────────── B
def sec_B(br):
    ERRS.clear(); HERR.clear()
    ctx, pg = new_ctx(br)
    v = pg.evaluate("() => ({ ver: DS.VER, q: (DS.Match.qaV200 ? DS.Match.qaV200() : null), hasM: !!(DS.Match && DS.Match.v200) })")
    ck(v['ver'] and str(v['ver'].get('v')) == '200' and str(v['ver'].get('b')) == '231', 'B1 DS.VER v200 / b=231', safe(v['ver']))
    cfg = (v['q'] or {}).get('cfg') or {}
    ck((v['q'] or {}).get('on') is True and cfg.get('boxShotK') == 2.1 and cfg.get('farXgK') == 0.6 and cfg.get('xgK') == 1.3,
       'B2 V200 기본값 on·boxShotK 2.1·farXgK 0.6·xgK 1.3', safe({k: cfg.get(k) for k in ('boxShotK', 'farXgK', 'xgK', 'arcShotK', 'throughK')}))
    ck(not ERRS and not HERR, 'B3 부팅 콘솔 0 · 404 0', '; '.join((ERRS + HERR)[:3]) or '0')
    shot(pg, 'B1-boot')
    ctx.close()


# ───────────────────────── C
def sec_C(br):
    ERRS.clear(); HERR.clear()
    ctx, pg = new_ctx(br)
    ok = enter_match(pg, 4)
    ck(ok, 'C1 킥오프(ko · 844×390 실클릭)', str(ok))
    pg.wait_for_timeout(1200)
    shot(pg, 'C2-match')
    ended = play_to_end(pg)
    pg.wait_for_timeout(600)
    shot(pg, 'C3-fulltime')
    ck(ended, 'C2 실경기 완주(844×390 · ×4)', str(ended))
    rep = pg.evaluate("""() => { const m = document.querySelector('#modal.on[data-report="1"]'); if (!m) { return null; }
      const txt = (m.innerText || ''); return { n: txt.length, head: txt.slice(0, 160).replace(/\\n/g, ' ') }; }""")
    ck(bool(rep) and rep['n'] > 200, 'C3 결과서 표시', safe(rep)[:220])
    shot(pg, 'C4-report')
    ck(not ERRS and not HERR, 'C4 콘솔 0 · 404 0', '; '.join((ERRS + HERR)[:3]) or '0')
    ctx.close()


# ───────────────────────── D
def sec_D(br):
    ERRS.clear(); HERR.clear()
    ctx, pg = new_ctx(br)
    ok = enter_match(pg, 1)
    ck(ok, 'D1 킥오프(ko · 속도 ×1)', str(ok))
    pg.wait_for_timeout(1500)
    r = pg.evaluate("""() => {
      const M = DS.Match;
      const c0 = M.clock || 0;
      const okc = M.qaCutin('save');
      const after = M.v62();
      return { okc: okc, c0: c0, visible: after.visible, wcutLast: after.wcutLast };
    }""")
    ck(bool(r['okc']) and r['visible'], 'D2 qaCutin(save) 표시', safe(r)[:200])
    pg.wait_for_timeout(420)
    mid = pg.evaluate("() => ({ vis: DS.Match.v62().visible, clock: DS.Match.clock || 0 })")
    pg.wait_for_timeout(450)
    end = pg.evaluate("() => ({ vis: DS.Match.v62().visible, clock: DS.Match.clock || 0 })")
    c0 = r.get('c0') or 0
    ck(bool(mid['vis']) is True, 'D3 0.42초 시점엔 아직 표시(0.7초 창)', safe(mid))
    ck(end['vis'] is False, 'D4 0.87초 시점엔 사라짐(≤0.7초+α)', safe(end))
    # 컷인이 떠 있는 동안(0.42초 시점) 경기 시계가 멈춰 있어야 한다: 정지 없으면 ×1 기준 +0.27분 흐른다
    dm = abs((mid['clock'] or 0) - c0)
    ck(dm < 0.12, 'D5 컷인 표시 중 경기 시계 정지(0.42초 시점 Δ<0.12분)', 'clock %s → %s (Δ%.2f)' % (c0, mid['clock'], dm))
    pg.wait_for_timeout(300)
    res = pg.evaluate("() => ({ clock: DS.Match.clock || 0, running: !!DS.Match.running })")
    ck((res['clock'] or 0) > (mid['clock'] or 0), 'D6 컷인 종료 뒤 시계·시뮬 재개', safe(res))
    ck(not ERRS and not HERR, 'D7 콘솔 0 · 404 0', '; '.join((ERRS + HERR)[:3]) or '0')
    ctx.close()


def main():
    want = [a.upper() for a in sys.argv[1:]] or list('ABCD')
    if 'A' in want:
        sec_A()
        want = [w for w in want if w != 'A']
    if want:
        with sync_playwright() as p:
            br = p.chromium.launch(args=['--no-sandbox', '--mute-audio'])
            for sec in want:
                fn = globals().get('sec_' + sec)
                if not fn:
                    continue
                print('═══ ' + sec, flush=True)
                try:
                    fn(br)
                except Exception as e:
                    ck(False, '%s 섹션 예외' % sec, str(e)[:300])
            br.close()
    srv.shutdown()
    print('\n===== %d PASS / %d FAIL =====' % (len(PASS), len(FAIL)), flush=True)
    if FAIL:
        print('FAIL: ' + '; '.join(FAIL[:20]), flush=True)


if __name__ == '__main__':
    main()
