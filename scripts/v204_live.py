#!/usr/bin/env python3
"""v204 라이브 검증 — 실제 GitHub Pages 에서 버전 · 새 파일 · 로비 가림 0px · 회복 (n/2) · 지시 드로어 en · md5.

  python3 scripts/v204_live.py
"""
import os, sys, re, hashlib, json, urllib.request
os.environ.setdefault('LD_LIBRARY_PATH', '/workspace/.libs/root/usr/lib/x86_64-linux-gnu:/workspace/.libs/root/lib/x86_64-linux-gnu')
from playwright.sync_api import sync_playwright

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.environ.get('OUT', '/workspace/downloads/v204-live')
os.makedirs(OUT, exist_ok=True)
BASE = 'https://hojin8811-dev.github.io/Dot-soccer/'
Q = '?v=204&b=235&noopening=1&lang=ko&admin=1'
PASS, FAIL = [], []
HANGUL = re.compile('[\uac00-\ud7a3]')
FILES = ['index.html', 'sw.js', 'manifest.webmanifest', 'js/game.js', 'css/v204.css', 'js/i18n/v204-tags.js']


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


def boot(pg, lang='ko'):
    pg.goto(BASE + 'index.html?v=204&b=235&noopening=1&lang=' + lang + '&admin=1', wait_until='load')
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
      document.querySelectorAll('#modal.on').forEach(m => m.classList.remove('on')); }""")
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
        v = pg.evaluate("() => ({ ver: DS.VER, hook: typeof (DS.game && DS.game.v204) })")
        ck(str(v['ver'].get('v')) == '204' and str(v['ver'].get('b')) == '235', 'L1 라이브 DS.VER v204 / b=235', json.dumps(v['ver'], ensure_ascii=False))
        ck(v['hook'] == 'object', 'L2 v204 QA 훅 · v204.css/사전 로드', v['hook'])
        # 로비 — ⚠ 띠 + 은퇴/편지 칩 동시 상태에서 `현재 N위` 줄 잘림 0
        m = pg.evaluate("""() => {
          const S = DS.game.state();
          S.round = 9; S.restRound = -1; S.seasonOver = false; S.division = 2;
          if (S.cup) { S.cup.out = true; }
          S.squad.forEach(p => { p.cond = 30; });
          S.lineup.forEach(id => { const p = S.squad.find(q => q.id === id); if (p) { p.cond = 30; } });
          S.table.forEach((r, i) => { r.p = 10; r.pts = (r.id === 'me') ? 22 : (i === 0 ? 25 : 12 + (i % 9)); });
          const p0 = S.squad[0]; p0.age = 36; p0.retireDone = false;
          S.retireAsk = { season: S.season, ids: [p0.id] };
          if (!S.v78) { S.v78 = {}; }
          if (!S.v78.story) { S.v78.story = {}; }
          S.v78.story.pending = { type: 'offer', pid: S.squad[1] ? S.squad[1].id : '', season: S.season };
          DS.game.renderAll();
          return true; }""")
        pg.wait_for_timeout(800)
        box = pg.evaluate("""() => { const rk = document.querySelector('#screen-home .lb-rankchg'), cp = document.querySelector('#screen-home .lb-hero-copy');
          const row = document.querySelector('#screen-home .lb-cta > .v201c-events');
          if (!rk || !cp) { return null; }
          const r = rk.getBoundingClientRect(), c = cp.getBoundingClientRect();
          const vis = Math.round(Math.min(r.bottom, c.bottom) - r.top);
          return { h: Math.round(r.height), vis: vis, txt: (rk.innerText || '').replace(/\\n/g, ' '),
                   row: row ? Array.from(row.children).map(e => ({ cls: (e.className || '').toString(), cut: e.scrollWidth > e.clientWidth + 1 })) : [] }; }""")
        ck(bool(box) and box['vis'] == box['h'], 'L3 로비 `현재 N위` 줄 잘림 0px (⚠ 띠 + 은퇴/편지 동시)', json.dumps(box, ensure_ascii=False))
        ck(bool(box) and len(box['row']) == 2 and not any(x['cut'] for x in box['row']), 'L4 ⚠ 띠 + 칩 같은 행 · 말줄임 0', json.dumps(box['row'] if box else None, ensure_ascii=False))
        pg.screenshot(path=os.path.join(OUT, 'v204-L1-lobby.png'))
        # 회복 팝업 (n/2)
        ad = pg.evaluate("() => DS.game.v204.adCond()")
        html = pg.evaluate("() => DS.game.v204.condRecovery()")
        dm = re.search(r'\(\s*\d+\s*/\s*(\d+)\s*\)', html)
        ck(bool(dm) and dm.group(1) == str(ad.get('max')) and '/3)' not in html, 'L5 회복 팝업 광고 회복 (n/%s)' % ad.get('max'), json.dumps({'ad': ad, 'denom': dm.group(1) if dm else None}, ensure_ascii=False))
        # 백과사전 수입 문구
        inc = pg.evaluate("() => DS.game.v204.bookIncome()")
        ck('2부 215' in inc and '×0.92' in inc and '240' not in inc and '0.62' not in inc, 'L6 백과사전 수입 문구 215 · ×0.92', inc[:100])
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
        ck(bool(rep), 'L7 라이브 실경기 완주(관리자 스킵)', json.dumps(rep, ensure_ascii=False))
        pg.screenshot(path=os.path.join(OUT, 'v204-L2-match.png'))
        ck(not errs and not herr, 'L8 라이브 콘솔 0 · 404 0', '; '.join((errs + herr)[:3]) or '0')
        ctx.close()

        # 지시 드로어 en — 한글 0 · 말줄임 0 (라이브)
        ere, hre = [], []
        ctx = br.new_context(viewport={'width': 844, 'height': 390}, device_scale_factor=2, service_workers='block')
        pg = ctx.new_page()
        pg.on('console', lambda m: ere.append(m.text[:160]) if m.type == 'error' else None)
        pg.on('pageerror', lambda e: ere.append('pageerror: ' + str(e)[:160]))
        pg.on('response', lambda r: hre.append('%d %s' % (r.status, r.url)) if r.status >= 400 and 'favicon' not in r.url else None)
        boot(pg, 'en')
        if not pg.evaluate("() => !!document.querySelector('[data-act=\"kickoff\"]')"):
            pg.mouse.click(564, 341)
            pg.wait_for_timeout(1700)
        kb = pg.query_selector('[data-act="kickoff"]')
        if kb:
            bb = kb.bounding_box()
            pg.mouse.click(bb['x'] + bb['width'] / 2, bb['y'] + bb['height'] / 2)
        for _ in range(20):
            pg.wait_for_timeout(400)
            g = pg.query_selector('.tut-card [data-act="tutskip"]')
            if g:
                bb = g.bounding_box()
                if bb:
                    pg.mouse.click(bb['x'] + bb['width'] / 2, bb['y'] + bb['height'] / 2)
                pg.wait_for_timeout(700)
                if not pg.evaluate("() => !!document.querySelector('.tut-card')"):
                    break
        pg.evaluate("() => { const t = document.querySelector('.tut-card'); if (t) { t.remove(); } if (DS.Match.running) { DS.Match.pause(); } }")
        pg.wait_for_timeout(400)
        if not pg.evaluate("() => { const d = document.getElementById('m-touch'); return !!(d && d.classList.contains('on')); }"):
            pg.evaluate("() => { try { DS.game.act('touchdrawer'); } catch (e) {} }")
        pg.wait_for_timeout(900)
        dr = pg.evaluate("""() => {
          const d = document.getElementById('m-touch');
          const texts = d ? Array.from(d.querySelectorAll('*')).filter(e => e.children.length === 0 && (e.innerText || '').trim())
              .map(e => (e.innerText || '').trim()) : [];
          const cut = [];
          document.querySelectorAll('#m-touch .mt-opts button, #m-touch .mt-lbl, #m-touch .mt-head b, #m-touch .mt-foot, #m-tl-chips .tl-vals, #m-tl-chips .tl-num, #m-tl-strip .tl-go').forEach(e => {
            if (e.scrollWidth > e.clientWidth + 1) { cut.push((e.innerText || '').trim().slice(0, 20)); }
          });
          return { texts: texts, cut: cut, strip: (document.getElementById('m-tl-strip') || {}).innerText || '',
                   heads: Array.from(d.querySelectorAll('.mt-lbl')).map(e => e.innerText) };
        }""")
        hg = [t for t in dr['texts'] if HANGUL.search(t)]
        ck(not hg, 'L9 라이브 en 지시 드로어 한글 0', json.dumps({'hangul': hg[:3], 'heads': dr['heads']}, ensure_ascii=False))
        ck(not dr['cut'], 'L10 라이브 en 드로어·스트립 말줄임 0', json.dumps(dr['cut'], ensure_ascii=False))
        ck(HANGUL.search(dr['strip']) is None, 'L11 라이브 en 지시 스트립 한글 0', dr['strip'].replace('\n', '|'))
        pg.screenshot(path=os.path.join(OUT, 'v204-L3-drawer-en.png'))
        ck(not ere and not hre, 'L12 라이브 en 콘솔 0 · 404 0', '; '.join((ere + hre)[:3]) or '0')
        ctx.close()
        br.close()
    for rel in FILES:
        a, b = md5_local(rel), md5_remote(rel)
        ck(a == b, 'L13 md5 %s 라이브=로컬' % rel, '%s / %s' % (a[:8], b[:8]))
    print('\n===== v204 LIVE — %d PASS / %d FAIL =====' % (len(PASS), len(FAIL)), flush=True)
    return 0 if not FAIL else 1


if __name__ == '__main__':
    sys.exit(main())
