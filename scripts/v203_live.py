#!/usr/bin/env python3
"""v203 라이브 검증 — 실제 GitHub Pages 에서 버전·md5·실경기.

  python3 scripts/v203_live.py
"""
import os, sys, hashlib, json, urllib.request
os.environ.setdefault('LD_LIBRARY_PATH', '/workspace/.libs/root/usr/lib/x86_64-linux-gnu:/workspace/.libs/root/lib/x86_64-linux-gnu')
from playwright.sync_api import sync_playwright

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.environ.get('OUT', '/workspace/downloads/v203-live')
os.makedirs(OUT, exist_ok=True)
BASE = 'https://hojin8811-dev.github.io/Dot-soccer/'
Q = '?v=203&b=234&noopening=1&lang=ko&admin=1'
PASS, FAIL = [], []
FILES = ['index.html', 'sw.js', 'manifest.webmanifest', 'js/game.js', 'js/match.js']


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
    pg.goto(BASE + 'index.html' + Q, wait_until='load')
    pg.wait_for_timeout(2000)
    pg.evaluate("() => { const b = document.querySelector('#title-start'); if (b) b.click(); }")
    pg.wait_for_timeout(1800)
    for sel in ('.iad-skip', '#op-skip', '#op-skip2'):
        pg.evaluate("(s) => { const b = document.querySelector(s); if (b) b.click(); }", sel)
        pg.wait_for_timeout(300)
    for _ in range(3):
        if not pg.evaluate("() => !!document.querySelector('#m-sec .st-btn')"):
            break
        pg.evaluate("() => { const b = document.querySelector('#m-sec .st-btn'); if (b) b.click(); }")
        pg.wait_for_timeout(500)
    pg.evaluate("""() => { ['#opening','#op','.op-wrap','#iad','.iad-wrap','#title','#screen-title'].forEach(s => {
        document.querySelectorAll(s).forEach(e => e.style.setProperty('display','none','important')); });
      const md = document.querySelector('#modal.on'); if (md) md.classList.remove('on'); }""")
    pg.wait_for_timeout(300)


def main():
    errs, herr = [], []
    with sync_playwright() as pw:
        br = pw.chromium.launch(args=['--disable-dev-shm-usage'])
        ctx = br.new_context(viewport={'width': 844, 'height': 390}, device_scale_factor=2, service_workers='block')
        pg = ctx.new_page()
        pg.on('console', lambda m: errs.append(m.text[:160]) if m.type == 'error' else None)
        pg.on('pageerror', lambda e: errs.append('pageerror: ' + str(e)[:160]))
        pg.on('response', lambda r: herr.append('%d %s' % (r.status, r.url)) if r.status >= 400 and 'favicon' not in r.url else None)
        boot(pg)
        v = pg.evaluate("() => ({ ver: DS.VER, cfg: DS.Match.v203 ? DS.Match.v203().cfg : null,
          v22: DS.Match.v202 ? DS.Match.v202().cfg : null })")
        ck(str(v['ver'].get('v')) == '203' and str(v['ver'].get('b')) == '234', 'L1 라이브 DS.VER v203 / b=234', json.dumps(v['ver'], ensure_ascii=False))
        c = v['cfg'] or {}
        c22 = v['v22'] or {}
        ck(c.get('on') is True and c.get('carryK') == 0.55 and c.get('boxN') == 4 and c22.get('on') is True and c22.get('rangeCap') == 33,
           'L2 라이브 V203 기본값(V202 위)', json.dumps({'v203': {k: c.get(k) for k in ('on', 'carryK', 'tempoOwn', 'boxN', 'repressK')},
                                                     'v202': {k: c22.get(k) for k in ('on', 'blockK', 'rangeCap')}}, ensure_ascii=False))
        pg.screenshot(path=os.path.join(OUT, 'v203-L1-lobby.png'))
        # 실경기 1회(관리자 스킵 = 실제 판정)
        pg.evaluate("() => { const S = DS.game.state(); S.seasonOver = false; S.round = 0; }")
        pg.evaluate("() => DS.game.act('adminskip')")
        rep = None
        for _ in range(14):
            pg.wait_for_timeout(1600)
            rep = pg.evaluate("""() => { const S = DS.game.state(); const r = S.lastReport, lr = S.lastResult;
              return r ? { reward: lr ? lr.reward : null, shots: r.shots, score: [r.homeScore, r.awayScore], round: r.roundLabel } : null; }""")
            if rep:
                break
        ck(bool(rep), 'L3 라이브 실경기 완주(관리자 스킵)', json.dumps(rep, ensure_ascii=False))
        pg.screenshot(path=os.path.join(OUT, 'v203-L2-match.png'))
        ck(not errs and not herr, 'L4 라이브 콘솔 0 · 404 0', '; '.join((errs + herr)[:3]) or '0')
        br.close()
    for rel in FILES:
        a, b = md5_local(rel), md5_remote(rel)
        ck(a == b, 'L5 md5 %s 라이브=로컬' % rel, '%s / %s' % (a[:8], b[:8]))
    print('\n===== v203 LIVE — %d PASS / %d FAIL =====' % (len(PASS), len(FAIL)), flush=True)
    return 0 if not FAIL else 1


if __name__ == '__main__':
    sys.exit(main())
