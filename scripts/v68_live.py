#!/usr/bin/env python3
"""v68 라이브 확인 — 로비·가이드 모달·경기 진입 스크린샷(라이브 URL)."""
import hashlib, json, os, time

os.environ.setdefault('PLAYWRIGHT_BROWSERS_PATH', '/workspace/.cache/ms-playwright')
os.environ.setdefault('LD_LIBRARY_PATH', '/workspace/.cache/syslibs/usr/lib/x86_64-linux-gnu:'
                      '/workspace/.cache/syslibs/lib/x86_64-linux-gnu:' + os.environ.get('LD_LIBRARY_PATH', ''))
from playwright.sync_api import sync_playwright

ROOT = '/workspace/ds-v67'
OUT = os.path.join(ROOT, 'preview/v68-live')
os.makedirs(OUT, exist_ok=True)
URL = os.environ.get('URL', 'https://hojin8811-dev.github.io/Dot-soccer/?v=68&b=71')
errs = []

with sync_playwright() as pw:
    br = pw.chromium.launch()
    for w, h, tag in ((844, 390, '844x390'), (844, 360, '844x360')):
        ctx = br.new_context(viewport={'width': w, 'height': h}, device_scale_factor=2, has_touch=True)
        pg = ctx.new_page()
        pg.on('pageerror', lambda e: errs.append('pageerror:' + str(e)))
        pg.on('console', lambda m: errs.append('console:' + m.text) if m.type == 'error' else None)
        pg.goto(URL + '&live=%d' % int(time.time()), wait_until='networkidle')
        time.sleep(1.0)
        pg.evaluate("""() => { localStorage.clear(); DS.game.closeModal(); DS.game.defaultState();
           const S = DS.game.state(); S.tut = { done: true, step: 0, runs: 1 }; S.condition = 92; S.morale = 70;
           DS.game.save(); DS.game.renderAll(); DS.game.closeModal(); }""")
        time.sleep(1.2)
        pg.screenshot(path=f'{OUT}/v68-live-lobby-{tag}.png')
        m = pg.evaluate("""() => ({ tiles: document.querySelectorAll('.lb-tile').length,
            bgs: [...document.querySelectorAll('.lb-art, .lb-hero-art')].map(e => getComputedStyle(e).backgroundImage),
            sw: document.documentElement.scrollWidth, iw: innerWidth,
            badge: document.querySelector('.tb-guide .tb-gb').textContent.trim() })""")
        print(tag, m['tiles'], m['sw'], m['iw'], m['badge'], all('.webp' in b for b in m['bgs']))
        if tag == '844x390':
            pg.evaluate("() => document.querySelector('.tb-guide').click()")
            time.sleep(0.7)
            pg.screenshot(path=f'{OUT}/v68-live-guide-{tag}.png')
            pg.evaluate("() => DS.game.closeModal()")
            time.sleep(0.3)
            pg.evaluate("() => document.querySelector('.lb-kickbtn[data-act=\"kickoff\"]').click()")
            time.sleep(3.0)
            pg.evaluate("""() => { const o = document.getElementById('m-overlay'); if (o) o.style.display='none';
                try { DS.Match.qaPause(true); } catch (e) {} }""")
            time.sleep(0.8)
            pg.screenshot(path=f'{OUT}/v68-live-match-{tag}.png')
            print('match', pg.evaluate("() => ({ inMatch: document.body.classList.contains('in-match'), run: !!(DS.Match && DS.Match.running) })"))
            pg.evaluate("() => { try { DS.Match.stop(); } catch (e) {} }")
        ctx.close()
    br.close()

print('errs', errs[:5])

# 로컬 ↔ 라이브 파일 해시 대조 (sha256 앞 8바이트)
for rel in ('index.html', 'js/game.js', 'css/style.css', 'sw.js', 'js/match.js', 'js/data.js', 'js/pvp.js', 'js/bgm.js'):
    h = hashlib.sha256(open(os.path.join(ROOT, rel), 'rb').read()).hexdigest()[:16]
    print('local', rel, h)
