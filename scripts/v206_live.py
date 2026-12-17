#!/usr/bin/env python3
"""v206 라이브 검증 — 실제 GitHub Pages 에서 버전 · 벤치 체력바 · 사무국 2블록 제거 · 공지 · md5.

  python3 scripts/v206_live.py
"""
import os, sys, json, hashlib, urllib.request
os.environ.setdefault('LD_LIBRARY_PATH', '/workspace/.libs/root/usr/lib/x86_64-linux-gnu:/workspace/.libs/root/lib/x86_64-linux-gnu')
from playwright.sync_api import sync_playwright

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.environ.get('OUT', '/workspace/downloads/v206-live')
STATE = os.environ.get('STATE', '/workspace/downloads/v189/state-2r.json')
os.makedirs(OUT, exist_ok=True)
BASE = 'https://hojin8811-dev.github.io/Dot-soccer/'
PASS, FAIL = [], []
FILES = ['index.html', 'sw.js', 'manifest.webmanifest', 'js/game.js', 'js/v142.js', 'css/v206.css']


def ck(ok, name, detail=''):
    (PASS if ok else FAIL).append(name)
    print(('PASS ' if ok else 'FAIL ') + name + (' — ' + str(detail) if detail != '' else ''), flush=True)


def md5_local(rel):
    return hashlib.md5(open(os.path.join(REPO, rel), 'rb').read()).hexdigest()


def md5_remote(rel):
    for _ in range(3):
        try:
            with urllib.request.urlopen(BASE + rel + '?cb=' + str(os.getpid()), timeout=25) as r:
                return hashlib.md5(r.read()).hexdigest()
        except Exception:
            pass
    return 'ERR'


def boot(pg):
    pg.goto(BASE + 'index.html?v=206&b=237&noopening=1&lang=ko&admin=1&unlock=1', wait_until='load')
    pg.wait_for_timeout(2200)
    pg.evaluate("() => { const b = document.querySelector('#title-start'); if (b) b.click(); }")
    pg.wait_for_timeout(1800)
    for sel in ('.iad-skip', '#op-skip', '#op-skip2'):
        pg.evaluate("(s) => { const b = document.querySelector(s); if (b) b.click(); }", sel)
        pg.wait_for_timeout(300)
    pg.evaluate("""() => { ['#opening','#op','.op-wrap','#iad','.iad-wrap','#title','#screen-title'].forEach(s => {
        document.querySelectorAll(s).forEach(e => e.style.setProperty('display','none','important')); });
      document.querySelectorAll('#modal.on').forEach(m => m.classList.remove('on')); }""")
    pg.wait_for_timeout(300)


MEA = r"""() => {
  const cards = [...document.querySelectorAll('#screen-squad .sq-bench .pcard')].filter(c => c.querySelector('.ph img'));
  const R = e => { if (!e) return null; const r = e.getBoundingClientRect();
    return {x:+r.x.toFixed(1), y:+r.y.toFixed(1), w:+r.width.toFixed(1), h:+r.height.toFixed(1), b:+r.bottom.toFixed(1), r:+r.right.toFixed(1)}; };
  return cards.map(c => {
    const ph = R(c.querySelector('.ph')), bar = R(c.querySelector('.pc-stam')), cv = R(c.querySelector('.pc-cv')),
          pn = R(c.querySelector('.pn')), pm = R(c.querySelector('.pm'));
    const nm = c.querySelector('.pn');
    const yOv = (a, b) => (a && b) ? +Math.max(0, Math.min(a.b, b.b) - Math.max(a.y, b.y)).toFixed(1) : 0;
    return { name: nm ? nm.textContent : '', ovNameBar: yOv(bar, pn), ovNameCv: yOv(cv, pn), ovNamePm: yOv(pn, pm),
             nameCut: nm ? nm.scrollWidth - nm.clientWidth : null,
             barVertical: bar ? (bar.h >= 24 && bar.w <= 5) : null, barLeft: (bar && ph) ? bar.r <= ph.x + 0.5 : null,
             cvAbove: (cv && pn) ? cv.b <= pn.y + 0.5 : null };
  });
}"""


def main():
    errs, herr = [], []
    with sync_playwright() as pw:
        br = pw.chromium.launch(args=['--disable-dev-shm-usage'])
        ctx = br.new_context(viewport={'width': 844, 'height': 390}, device_scale_factor=2, service_workers='block',
                             storage_state=STATE if os.path.exists(STATE) else None)
        pg = ctx.new_page()
        pg.on('console', lambda m: (errs.append('console.' + m.type + ': ' + m.text[:160]) if m.type == 'error' else None))
        pg.on('pageerror', lambda e: errs.append('pageerror: ' + str(e)[:160]))
        pg.on('response', lambda r: (herr.append('%d %s' % (r.status, r.url)) if r.status >= 400 and 'favicon' not in r.url else None))
        boot(pg)
        ver = pg.evaluate("() => DS.VER")
        ck(str(ver.get('v')) == '206' and str(ver.get('b')) == '237', 'L1 DS.VER 206 / b=237', json.dumps(ver, ensure_ascii=False))
        css = pg.evaluate("""() => [...document.styleSheets].map(s => (s.href || '')).filter(h => h.indexOf('v206.css') >= 0).length""")
        ck(css >= 1, 'L2 v206.css 로드', css)

        # 벤치 카드
        pg.evaluate("() => { const t = document.querySelector('[data-act=\"tab\"][data-tab=\"squad\"]'); if (t) { t.click(); } }")
        pg.wait_for_timeout(900)
        pg.evaluate("""() => { const S = DS.game.state();
          (S.bench || []).forEach((id, i) => { const p = S.squad.find(q => q.id === id); if (p) { p.cond = [92, 71, 54, 38, 25, 88, 64][i % 7]; } });
          DS.game.renderAll(); }""")
        pg.wait_for_timeout(300)
        pg.evaluate("() => { const t = document.querySelector('[data-act=\"tab\"][data-tab=\"squad\"]'); if (t) { t.click(); } }")
        pg.wait_for_timeout(700)
        d = pg.evaluate(MEA)
        ck(len(d) >= 6, 'L3 라이브 벤치 카드 %d장' % len(d), len(d))
        bad = [c for c in d if c['ovNameBar'] or c['ovNameCv'] or c['ovNamePm']]
        ck(not bad, 'L4 이름 ↔ 바·숫자·포지션 겹침 0px', json.dumps([{c['name']: (c['ovNameBar'], c['ovNameCv'], c['ovNamePm'])} for c in bad], ensure_ascii=False) if bad else '0')
        ck(all((c['nameCut'] or 0) <= 0 for c in d), 'L5 이름 잘림 0', '0' if not any((c['nameCut'] or 0) > 0 for c in d) else 'cut')
        ck(all(c['barVertical'] and c['barLeft'] and c['cvAbove'] for c in d), 'L6 세로 바(초상화 왼쪽) · 숫자(초상화 오른쪽)',
           json.dumps([c for c in d if not (c['barVertical'] and c['barLeft'] and c['cvAbove'])], ensure_ascii=False)[:300] or 'ok')
        ben = pg.evaluate("() => { const e = document.querySelector('#screen-squad .sq-bench'); const r = e.getBoundingClientRect(); return {x:r.x,y:r.y,w:r.width,h:r.height}; }")
        pg.screenshot(path=os.path.join(OUT, 'v206-L3-bench.png'),
                      clip={'x': max(0, ben['x'] - 3), 'y': max(0, ben['y'] - 3), 'width': min(ben['w'] + 6, 844 - max(0, ben['x'] - 3)), 'height': ben['h'] + 6})
        pg.screenshot(path=os.path.join(OUT, 'v206-L4-squad.png'))

        # 구단 사무국 — 두 블록 제거
        pg.evaluate("() => { const S = DS.game.state(); S.round = 9; DS.game.renderAll(); }")
        pg.wait_for_timeout(400)
        pg.evaluate("() => { const t = document.querySelector('[data-act=\"tab\"][data-tab=\"club\"]'); if (t) { t.click(); } }")
        pg.wait_for_timeout(900)
        ok = pg.evaluate("""() => { const b = document.querySelector('[data-hub="club:office"]'); if (!b) { return false; }
          b.scrollIntoView({block: 'center'}); b.click(); return true; }""")
        pg.wait_for_timeout(900)
        off = pg.evaluate("""() => { const m = document.querySelector('#modal.on'); if (!m) { return null; }
          const body = m.querySelector('.hb-body') || m; const txt = body.innerText || '';
          return { cond: txt.indexOf('팀 컨디션') >= 0, drink: txt.indexOf('처방') >= 0 || txt.indexOf('드링크') >= 0 || txt.indexOf('회복 파티') >= 0,
                   rows: body.querySelectorAll('.rs-row').length,
                   heads: [...body.querySelectorAll('.card-head b')].map(e => e.innerText.trim()).slice(0, 6) }; }""")
        ck(bool(ok and off), 'L7 라이브 구단 사무국 열림', json.dumps(off, ensure_ascii=False)[:200] if off else ok)
        if off:
            ck(not off['cond'], 'L8 `팀 컨디션 · 회복` 블록 0', off['cond'])
            ck(not off['drink'], 'L9 `처방 아이템`(드링크·회복 파티) 블록 0', off['drink'])
            ck(off['rows'] >= 11, 'L10 1군 로스터 %d줄' % off['rows'], off['rows'])
        pg.screenshot(path=os.path.join(OUT, 'v206-L5-office.png'))
        pg.evaluate("() => { const m = document.querySelector('#modal.on'); if (m) { m.classList.remove('on'); } }")
        pg.wait_for_timeout(200)

        # 공지 탭
        pg.evaluate("() => { try { DS.Mail.open('notice'); } catch (e) {} }")
        pg.wait_for_timeout(700)
        nt = pg.evaluate("""() => { const m = document.querySelector('#modal.on'); if (!m) { return null; }
          const arts = [...m.querySelectorAll('.mb-doc')].map(a => ({ t: (a.querySelector('b') || {}).innerText || '', d: (a.querySelector('.mb-date') || {}).innerText || '' }));
          return { n: arts.length, arts: arts }; }""")
        ck(nt is not None and nt['n'] == 4, 'L11 공지 4건(비서 13명·입문 팩 제거)', json.dumps(nt['arts'], ensure_ascii=False) if nt else 'none')
        if nt:
            ck(all('13명' not in a['t'] and '입문 팩' not in a['t'] for a in nt['arts']) and '2026.12.14' not in [a['d'] for a in nt['arts']],
               'L12 2026.12.14 비서 가격·상품 공지 0', '0')
        pg.screenshot(path=os.path.join(OUT, 'v206-L6-notice.png'))
        pg.evaluate("() => { const m = document.querySelector('#modal.on'); if (m) { m.classList.remove('on'); } }")

        ck(not errs and not herr, 'L13 콘솔 0 · 404 0', '; '.join((errs + herr)[:3]) or '0')

        # md5
        bad_md5 = []
        for rel in FILES:
            a, b = md5_local(rel), md5_remote(rel)
            if a != b:
                bad_md5.append((rel, a[:8], b[:8]))
        ck(not bad_md5, 'L14 md5 라이브 = 로컬 (%d파일)' % len(FILES), json.dumps(bad_md5, ensure_ascii=False) if bad_md5 else 'ok')
        br.close()

    print('\n=== v206 라이브 %d PASS / %d FAIL ===' % (len(PASS), len(FAIL)), flush=True)
    if FAIL:
        for f in FAIL:
            print('  FAIL', f, flush=True)
        sys.exit(1)


main()
