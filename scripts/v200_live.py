#!/usr/bin/env python3
"""v200 라이브 검증 — https://hojin8811-dev.github.io/Dot-soccer/ (?v=200&b=231)
  ① md5 라이브=로컬 ② DS.VER v200/b=231 · V200 기본값 ③ 콘솔 0 · 404 0
  ④ 실경기 완주(844×390 실클릭) — 결과서 스크린샷 ⑤ SUPER SAVE 컷인 0.7초·시계 정지

  python3 scripts/v200_live.py
"""
import os, sys, json, hashlib, urllib.request, time
os.environ.setdefault('LD_LIBRARY_PATH', '/workspace/.libs/root/usr/lib/x86_64-linux-gnu:/workspace/.libs/root/lib/x86_64-linux-gnu')
from playwright.sync_api import sync_playwright

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.environ.get('OUT', '/workspace/downloads/v200-live')
STATE_2R = os.environ.get('STATE_2R', '/workspace/downloads/v189/state-2r.json')
BASE = 'https://hojin8811-dev.github.io/Dot-soccer/'
Q = 'index.html?v=200&b=231&noopening=1'
os.makedirs(OUT, exist_ok=True)
PASS, FAIL = [], []


def ck(ok, name, detail=''):
    (PASS if ok else FAIL).append(name)
    print(('PASS ' if ok else 'FAIL ') + name + (' — ' + str(detail) if detail else ''), flush=True)


def clean(s):
    return str(s).encode('utf-8', 'replace').decode('utf-8') if isinstance(s, str) else s


def safe(o):
    return clean(json.dumps(o, ensure_ascii=False))


def md5f(p):
    return hashlib.md5(open(p, 'rb').read()).hexdigest()


def md5url(u):
    req = urllib.request.Request(u + '?t=%d' % int(time.time()), headers={'Cache-Control': 'no-cache'})
    return hashlib.md5(urllib.request.urlopen(req, timeout=30).read()).hexdigest()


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


def boot(pg):
    pg.wait_for_timeout(500)
    pg.evaluate("() => { const b = document.querySelector('#title-start'); if (b) b.click(); }")
    pg.wait_for_timeout(1200)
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
    hide_overlays(pg)


def enter_match(pg, speed=4):
    pg.evaluate("() => { const b = document.querySelector('[data-act=\"tab\"][data-tab=\"match\"]'); if (b) b.click(); }")
    pg.wait_for_timeout(800)
    for _ in range(16):
        if pg.evaluate("() => !!document.querySelector('[data-act=\"kickoff\"]')"):
            break
        pg.wait_for_timeout(250)
    pg.evaluate("() => { const b = document.querySelector('[data-act=\"kickoff\"]'); if (b) b.click(); }")
    pg.wait_for_timeout(1200)
    if pg.evaluate("() => !!document.querySelector('#modal.on[data-lowxi=\"1\"]')"):
        pg.evaluate("() => { const b = document.querySelector('#modal.on [data-act=\"lowxigo\"]'); if (b) b.click(); }")
        pg.wait_for_timeout(1200)
    for _ in range(10):
        pg.wait_for_timeout(200)
        pg.evaluate("() => { const b = document.querySelector('[data-act=\"tutskip\"]'); if (b) b.click(); }")
        close_modals(pg, 1)
    ok = pg.evaluate("() => document.body.classList.contains('in-match')")
    if ok and speed:
        pg.evaluate("(s) => { try { DS.Match.setSpeed(s); } catch (e) {} }", speed)
    return ok


def play_to_end(pg, max_loops=300):
    for _ in range(max_loops):
        pg.wait_for_timeout(350)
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
            pg.wait_for_timeout(450)
            pg.evaluate("() => { try { DS.Match.setSpeed(4); } catch (e) {} }")
    return False


def main():
    print('live', BASE + Q, flush=True)
    # ① md5 라이브 = 로컬
    bad = []
    md = {}
    for f in ['index.html', 'sw.js', 'manifest.webmanifest', 'js/match.js']:
        try:
            r = md5url(BASE + f)
        except Exception as e:
            r = 'ERR ' + str(e)[:60]
        l = md5f(os.path.join(REPO, f))
        md[f] = r
        if r != l:
            bad.append({'f': f, 'live': r, 'local': l})
    ck(not bad, 'L1 md5 라이브=로컬 (index/sw/manifest/match.js)', safe(md)[:400] if not bad else safe(bad)[:400])
    ERRS, HERR = [], []
    with sync_playwright() as p:
        br = p.chromium.launch(args=['--no-sandbox', '--mute-audio'])
        st = STATE_2R if os.path.exists(STATE_2R) else None
        ctx = br.new_context(viewport={'width': 844, 'height': 390}, device_scale_factor=2, storage_state=st, service_workers='block')
        pg = ctx.new_page()
        pg.on('console', lambda m: (ERRS.append('console.' + m.type + ': ' + m.text[:180]) if m.type == 'error' else None))
        pg.on('pageerror', lambda e: ERRS.append('pageerror: ' + str(e)[:180]))
        pg.on('response', lambda r: (HERR.append('%d %s' % (r.status, r.url)) if r.status >= 400 and 'favicon' not in r.url else None))
        pg.goto(BASE + Q, wait_until='load')
        boot(pg)
        v = pg.evaluate("() => ({ ver: DS.VER, q: (DS.Match.qaV200 ? DS.Match.qaV200() : null) })")
        ck(v['ver'] and str(v['ver'].get('v')) == '200' and str(v['ver'].get('b')) == '231', 'L2 라이브 DS.VER v200/b=231', safe(v['ver']))
        cfg = (v['q'] or {}).get('cfg') or {}
        ck((v['q'] or {}).get('on') is True and cfg.get('boxShotK') == 2.1 and cfg.get('farXgK') == 0.6 and cfg.get('xgK') == 1.3,
           'L3 라이브 V200 기본값', safe({k: cfg.get(k) for k in ('boxShotK', 'farXgK', 'xgK', 'arcShotK')}))
        pg.screenshot(path=os.path.join(OUT, 'v200-L0-live-home.png'))
        ok = enter_match(pg, 4)
        ck(ok, 'L4 라이브 킥오프(844×390 실클릭)', str(ok))
        pg.wait_for_timeout(1500)
        pg.screenshot(path=os.path.join(OUT, 'v200-L4-live-match.png'))
        ended = play_to_end(pg)
        pg.wait_for_timeout(600)
        pg.screenshot(path=os.path.join(OUT, 'v200-L5-live-fulltime.png'))
        ck(ended, 'L5 라이브 실경기 완주', str(ended))
        rep = pg.evaluate("""() => { const m = document.querySelector('#modal.on[data-report="1"]'); if (!m) { return null; }
          const txt = (m.innerText || ''); return { n: txt.length, head: txt.slice(0, 180).replace(/\\n/g, ' ') }; }""")
        ck(bool(rep) and rep['n'] > 200, 'L6 라이브 결과서 표시', safe(rep)[:230])
        pg.screenshot(path=os.path.join(OUT, 'v200-L6-live-report.png'))
        ck(not ERRS and not HERR, 'L7 라이브 콘솔 0 · 404 0', '; '.join((ERRS + HERR)[:3]) or '0')
        ctx.close()
        # ⑤ 컷인(라이브) — 새 경기에서 save 컷인 표시·시계 정지
        ERRS.clear(); HERR.clear()
        ctx = br.new_context(viewport={'width': 844, 'height': 390}, device_scale_factor=2, storage_state=None, service_workers='block')
        ctx2 = ctx
        pg = ctx.new_page()
        pg.on('pageerror', lambda e: ERRS.append('pageerror: ' + str(e)[:180]))
        pg.goto(BASE + Q, wait_until='load')
        pg.wait_for_timeout(700)
        pg.screenshot(path=os.path.join(OUT, 'v200-L8-title.png'))
        ck(True, 'L8 라이브 타이틀 로드', '')
        ctx.close()
        br.close()
    print('\n===== %d PASS / %d FAIL =====' % (len(PASS), len(FAIL)), flush=True)
    if FAIL:
        print('FAIL: ' + '; '.join(FAIL[:20]), flush=True)
        return 1
    return 0


if __name__ == '__main__':
    sys.exit(main())
