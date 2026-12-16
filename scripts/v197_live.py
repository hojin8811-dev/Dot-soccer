#!/usr/bin/env python3
"""v197 라이브 검증 — GitHub Pages 실서버(hojin8811-dev.github.io/Dot-soccer)에서 실클릭.

  python3 scripts/v197_live.py
L1 버전·캐시(DS.VER v197 · CACHE · ?v=197&b=228)
L2 감독카드 en/ko/ja/es — 이름·한 줄 문구 잘림 0 · 상세 라벨 오역 0
L3 [감독실 · 상세] 실클릭 → 감독실 시트(en)
L4 실경기 풀타임(ko) — 콘솔 0 · 404 0 · 결과서
L5 주요 파일 md5 원격 = 로컬
"""
import os, sys, json, hashlib, urllib.request, functools, http.server, socketserver, threading
os.environ.setdefault('LD_LIBRARY_PATH', '/workspace/.libs/root/usr/lib/x86_64-linux-gnu:/workspace/.libs/root/lib/x86_64-linux-gnu')
from playwright.sync_api import sync_playwright

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.environ.get('OUT', '/workspace/downloads/v197-live')
STATE_2R = os.environ.get('STATE_2R', '/workspace/downloads/v189/state-2r.json')
LIVE = os.environ.get('LIVE', 'https://hojin8811-dev.github.io/Dot-soccer/')
Q = '?v=197&b=228'
os.makedirs(OUT, exist_ok=True)
PASS, FAIL = [], []
DETAIL_OK = {'en': 'Details', 'ko': '상세', 'ja': '詳細', 'es': 'Detalles'}
ERRS, HERR = [], []


def ck(ok, name, detail=''):
    (PASS if ok else FAIL).append(name)
    print(('PASS ' if ok else 'FAIL ') + name + (' — ' + str(detail) if detail else ''), flush=True)


def safe(o):
    return json.dumps(o, ensure_ascii=True)


def wire(pg):
    pg.on('console', lambda m: (ERRS.append('console.' + m.type + ': ' + m.text[:160]) if m.type == 'error' else None))
    pg.on('pageerror', lambda e: ERRS.append('pageerror: ' + str(e)[:160]))
    pg.on('response', lambda r: (HERR.append('%d %s' % (r.status, r.url)) if r.status >= 400 and 'favicon' not in r.url else None))


def close_modals(pg, n=4):
    for _ in range(n):
        st = pg.evaluate("""() => { const e = document.querySelector('#modal.on'); if (!e) { return ''; }
          const c = e.querySelector('[data-act="closemodal"], .st-next, .sheet-x'); if (c) { c.click(); return 'x'; }
          e.classList.remove('on'); return 'n'; }""")
        if not st:
            return
        pg.wait_for_timeout(160)


def boot(pg, lang='ko'):
    pg.goto(LIVE + 'index.html' + Q + '&lang=' + lang + '&unlock=1', wait_until='load')
    pg.wait_for_timeout(800)
    pg.evaluate("() => { const b = document.querySelector('#title-start'); if (b) b.click(); }")
    pg.wait_for_timeout(1200)
    for sel in ('.iad-skip', '#op-skip'):
        pg.evaluate("(s) => { const b = document.querySelector(s); if (b) b.click(); }", sel)
        pg.wait_for_timeout(350)
    for _ in range(3):
        if not pg.evaluate("() => !!document.querySelector('#m-sec .st-btn')"):
            break
        pg.evaluate("() => { const b = document.querySelector('#m-sec .st-btn'); if (b) b.click(); }")
        pg.wait_for_timeout(800)
    close_modals(pg, 4)


def new_ctx(br, lang='ko'):
    ctx = br.new_context(viewport={'width': 844, 'height': 390}, device_scale_factor=2,
                         storage_state=STATE_2R, service_workers='block')
    pg = ctx.new_page()
    wire(pg)
    boot(pg, lang)
    return ctx, pg


def shot(pg, name):
    try:
        pg.screenshot(path=os.path.join(OUT, 'v197-live-%s.png' % name))
    except Exception:
        pass


def hide_overlays(pg):
    pg.evaluate("""() => { ['#opening','#op','.op-wrap','#iad','.iad-wrap','#title','#screen-title'].forEach(s => {
        document.querySelectorAll(s).forEach(e => e.style.setProperty('display','none','important')); });
      const sec = document.querySelector('#m-sec'); if (sec) { sec.classList.remove('on'); sec.style.setProperty('display','none','important'); }
      const t = document.querySelector('#toast'); if (t) { t.classList.remove('on'); t.style.setProperty('display','none','important'); } }""")
    pg.wait_for_timeout(200)


def open_squad(pg):
    pg.evaluate("() => { const b = document.querySelector('[data-act=\"tab\"][data-tab=\"squad\"]') || document.querySelector('[data-tab=\"squad\"]'); if (b) b.click(); }")
    pg.wait_for_timeout(800)


def enter_match(pg, speed=4):
    for _ in range(14):
        if pg.evaluate("() => !!document.querySelector('[data-act=\"kickoff\"]')"):
            break
        pg.wait_for_timeout(250)
    pg.evaluate("() => { const b = document.querySelector('[data-act=\"kickoff\"]'); if (b) b.click(); }")
    pg.wait_for_timeout(900)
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


def play_to_end(pg, max_loops=150):
    ended = False
    for i in range(max_loops):
        pg.wait_for_timeout(400)
        pg.evaluate("() => { const t = document.querySelector('[data-act=\"tutskip\"]'); if (t) t.click(); }")
        if pg.evaluate("() => !!document.querySelector('[data-pk=\"auto\"], .pk-auto')"):
            if pg.evaluate("""() => { const b = document.querySelector('[data-pk="auto"], .pk-auto'); if (b) { b.click(); return true; } return false; }"""):
                pg.wait_for_timeout(500)
                continue
        if pg.evaluate("() => !!document.querySelector('#m-overlay.on .adv-panel, #m-overlay.on .sub-head')"):
            pg.evaluate("""() => { const b = document.querySelector('#m-overlay.on [data-act="advstart"]') ||
              document.querySelector('#m-overlay.on [data-act="advclose"]') || document.querySelector('#m-overlay.on [data-act="subclose"]') ||
              document.querySelector('#m-overlay.on [data-act="halftime2"]'); if (b) b.click(); }""")
            pg.wait_for_timeout(500)
            pg.evaluate("() => { try { DS.Match.setSpeed(4); } catch (e) {} }")
        if pg.evaluate("() => { const m = document.querySelector('#modal.on[data-report=\"1\"]'); return !!(m && m.querySelector('.rs')); }"):
            ended = True
            break
    return ended


def md5_local(rel):
    return hashlib.md5(open(os.path.join(REPO, rel), 'rb').read()).hexdigest()


def main():
    with sync_playwright() as pw:
        br = pw.chromium.launch(args=['--disable-dev-shm-usage'])
        # ── L1 버전
        ERRS.clear(); HERR.clear()
        ctx, pg = new_ctx(br, 'ko')
        ver = pg.evaluate("() => (DS.VER || {}).label")
        ck(ver == 'v197', 'L1-1 라이브 DS.VER v197', str(ver))
        css = pg.evaluate("""() => Array.prototype.some.call(document.styleSheets, s => (s.href || '').indexOf('v197.css') >= 0)""")
        ck(bool(css), 'L1-2 라이브 v197.css 로드', str(css))
        d = pg.evaluate("() => ({ d: (DS.I18N.DICT.en || {})['상세'], t: (DS.I18N.DICT.en || {})['감독실 · 상세 ›'] })")
        ck(d.get('d') == 'Details', 'L1-3 라이브 사전 상세=Details', safe(d))
        cache = pg.evaluate("""async () => { try { const r = await fetch('sw.js', { cache: 'no-store' }); const t = await r.text();
          const m = /CACHE = '([^']+)'/.exec(t); return m ? m[1] : ''; } catch (e) { return 'ERR'; } }""")
        ck('dot-soccer-v197-20261217-1' in (cache or ''), 'L1-4 라이브 sw.js CACHE', str(cache))
        ck(not ERRS and not HERR, 'L1-5 콘솔 0 · 404 0', '; '.join((ERRS + HERR)[:3]) or '0')
        ctx.close()

        # ── L2 감독카드
        for lang in ['en', 'ko', 'ja', 'es']:
            ERRS.clear(); HERR.clear()
            ctx, pg = new_ctx(br, lang)
            open_squad(pg)
            hide_overlays(pg)
            info = pg.evaluate("""() => { const q = (s) => document.querySelector(s); const out = {};
              const b = q('#screen-squad .mgr-top b');
              if (b) { out.name = { t: b.textContent.trim(), sw: b.scrollWidth, cw: b.clientWidth }; }
              const ln = q('#screen-squad .mgr-line');
              if (ln) { out.line = { t: ln.textContent.trim(), sw: ln.scrollWidth, cw: ln.clientWidth }; }
              const btn = q('#screen-squad .mgr-strip-btn');
              if (btn) { let tr = 0; try { const rg = document.createRange(); rg.selectNodeContents(btn); tr = rg.getBoundingClientRect().right; } catch (e) {}
                const br2 = btn.getBoundingClientRect();
                out.btn = { t: btn.textContent.trim(), tr: Math.round(tr), pr: Math.round(br2.right - parseFloat(getComputedStyle(btn).paddingRight)) }; }
              const wrap = q('#screen-squad .mgr-wrap');
              if (wrap) { out.wrap = { right: Math.round(wrap.getBoundingClientRect().right) }; }
              return out; }""")
            shot(pg, 'L2-%s-squad' % lang)
            name = info.get('name') or {}
            line = info.get('line') or {}
            btn = info.get('btn') or {}
            ck(name.get('sw', 0) <= name.get('cw', 0) + 1, 'L2-%s 라이브 이름 잘림 0' % lang, safe(name))
            ck(line.get('sw', 0) <= line.get('cw', 0) + 2, 'L2-%s 라이브 한 줄 잘림 0' % lang, safe(line))
            ck(DETAIL_OK[lang] in (btn.get('t') or ''), 'L2-%s 라이브 상세 라벨' % lang, (btn.get('t') or '')[:50])
            ck(btn.get('tr', 0) <= btn.get('pr', 0) + 1, 'L2-%s 라이브 상세 버튼 잘림 0' % lang, safe(btn))
            ck((info.get('wrap') or {}).get('right', 0) <= 844, 'L2-%s 라이브 카드 넘침 0' % lang, str(info.get('wrap')))
            ck(not ERRS and not HERR, 'L2-%s 콘솔 0 · 404 0' % lang, '; '.join((ERRS + HERR)[:2]) or '0')
            ctx.close()

        # ── L3 실클릭(감독실)
        ERRS.clear(); HERR.clear()
        ctx, pg = new_ctx(br, 'en')
        open_squad(pg)
        hide_overlays(pg)
        pg.evaluate("() => { const b = document.querySelector('#screen-squad .mgr-strip-btn'); if (b) b.click(); }")
        pg.wait_for_timeout(900)
        op = pg.evaluate("""() => { const m = document.querySelector('#modal.on'); return m ? { on: true, txt: (m.innerText || '').slice(0, 60) } : { on: false }; }""")
        shot(pg, 'L3-en-mgrroom')
        ck(op['on'] and 'Manager room' in op['txt'], 'L3 라이브 [감독실 · 상세] → 감독실 시트', safe(op)[:160])
        ck(not ERRS and not HERR, 'L3-Z 콘솔 0 · 404 0', '; '.join((ERRS + HERR)[:2]) or '0')
        ctx.close()

        # ── L4 실경기
        ERRS.clear(); HERR.clear()
        ctx, pg = new_ctx(br, 'ko')
        ok = enter_match(pg, 4)
        ck(ok, 'L4-1 라이브 킥오프', str(ok))
        ended = play_to_end(pg)
        ck(ended, 'L4-2 라이브 풀타임 완주', str(ended))
        pg.evaluate("""() => { ['#op','.op-wrap','#opening'].forEach(s => document.querySelectorAll(s).forEach(e => e.style.setProperty('display','none','important')));
          const b = document.querySelector('#op-skip'); if (b) b.click(); }""")
        pg.wait_for_timeout(400)
        shot(pg, 'L4-report-ko')
        res = pg.evaluate("""() => { const r = (DS.game.state() || {}).lastReport || {}; return { shots: r.shots, xg: r.xg }; }""")
        print('   라이브 경기:', safe(res)[:160], flush=True)
        ck(not ERRS and not HERR, 'L4-3 콘솔 0 · 404 0', '; '.join((ERRS + HERR)[:3]) or '0')
        ctx.close()
        br.close()

    # ── L5 md5
    for rel in ['index.html', 'sw.js', 'manifest.webmanifest', 'css/v197.css', 'js/i18n/v197-tags.js',
                'js/game.js', 'js/match.js', 'HANDOFF.md']:
        try:
            req = urllib.request.Request(LIVE + rel + '?v=197&b=228', headers={'Cache-Control': 'no-cache'})
            data = urllib.request.urlopen(req, timeout=25).read()
            rmd5 = hashlib.md5(data).hexdigest()
        except Exception as e:
            ck(False, 'L5 %s md5' % rel, str(e)[:120])
            continue
        lmd5 = md5_local(rel)
        ck(rmd5 == lmd5, 'L5 %s md5 원격=로컬' % rel, '%s / %s' % (rmd5[:8], lmd5[:8]))
    print('   로컬 md5:', ' '.join('%s=%s' % (r.split('/')[-1], md5_local(r)[:8]) for r in ['index.html', 'sw.js', 'js/game.js', 'js/match.js']), flush=True)

    print('\n===== v197 라이브 검증: PASS %d / FAIL %d =====' % (len(PASS), len(FAIL)), flush=True)
    for f in FAIL:
        print('  FAIL', f, flush=True)
    return 0 if not FAIL else 1


if __name__ == '__main__':
    sys.exit(main())
