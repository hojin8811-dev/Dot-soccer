#!/usr/bin/env python3
"""v207 라이브 검증 — 실제 GitHub Pages 에서 버전 · 로테이션 · 모달 ✕ · 전술 · 폭죽 · 쿠폰 · md5.

  python3 scripts/v207_live.py
"""
import os, sys, json, hashlib, urllib.request
os.environ.setdefault('LD_LIBRARY_PATH', '/workspace/.libs/root/usr/lib/x86_64-linux-gnu:/workspace/.libs/root/lib/x86_64-linux-gnu')
from playwright.sync_api import sync_playwright

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.environ.get('OUT', '/workspace/downloads/v207-live')
STATE = os.environ.get('STATE', '/workspace/downloads/v189/state-2r.json')
os.makedirs(OUT, exist_ok=True)
BASE = 'https://hojin8811-dev.github.io/Dot-soccer/'
PASS, FAIL = [], []
FILES = ['index.html', 'sw.js', 'manifest.webmanifest', 'js/game.js', 'js/v107.js',
         'js/data.js', 'js/match.js', 'js/iap.js', 'css/v207.css', 'js/i18n/v207-tags.js']


def ck(ok, name, detail=''):
    (PASS if ok else FAIL).append(name)
    print(('PASS ' if ok else 'FAIL ') + name + (' — ' + str(detail) if detail != '' else ''), flush=True)


def md5_local(rel):
    return hashlib.md5(open(os.path.join(REPO, rel), 'rb').read()).hexdigest()


def md5_remote(rel):
    for _ in range(4):
        try:
            with urllib.request.urlopen(BASE + rel + '?cb=' + str(os.getpid()), timeout=25) as r:
                return hashlib.md5(r.read()).hexdigest()
        except Exception:
            pass
    return 'ERR'


def boot(pg):
    pg.goto(BASE + 'index.html?v=207&b=238&noopening=1&lang=ko', wait_until='load')
    pg.wait_for_timeout(2400)
    pg.evaluate("() => { const b = document.querySelector('#title-start'); if (b) b.click(); }")
    pg.wait_for_timeout(1900)
    for sel in ('.iad-skip', '#op-skip', '#op-skip2'):
        pg.evaluate("(s) => { const b = document.querySelector(s); if (b) b.click(); }", sel)
        pg.wait_for_timeout(320)
    for _ in range(5):
        if not pg.evaluate("() => !!document.querySelector('#m-sec .st-btn')"):
            break
        pg.evaluate("() => { const b = document.querySelector('#m-sec .st-btn'); if (b) b.click(); }")
        pg.wait_for_timeout(600)
    pg.evaluate("""() => { ['#opening','#op','.op-wrap','#iad','.iad-wrap','#title','#screen-title'].forEach(s => {
        document.querySelectorAll(s).forEach(e => e.style.setProperty('display','none','important')); });
      document.querySelectorAll('#modal.on').forEach(m => m.classList.remove('on')); }""")
    pg.wait_for_timeout(300)


def main():
    errs, herr = [], []
    with sync_playwright() as pw:
        br = pw.chromium.launch(args=['--no-sandbox'])
        ctx = br.new_context(viewport={'width': 844, 'height': 390}, device_scale_factor=2,
                             storage_state=STATE if os.path.exists(STATE) else None, service_workers='block')
        pg = ctx.new_page()
        pg.on('console', lambda m: (errs.append('console.' + m.type + ': ' + m.text[:200]) if m.type == 'error' else None))
        pg.on('pageerror', lambda e: errs.append('pageerror: ' + str(e)[:200]))
        pg.on('response', lambda r: (herr.append('%d %s' % (r.status, r.url)) if r.status >= 400 and 'favicon' not in r.url else None))
        boot(pg)
        ver = pg.evaluate("() => DS.VER")
        ck(str(ver.get('v')) == '207' and str(ver.get('b')) == '238', 'L1 DS.VER v207 / b=238', json.dumps(ver, ensure_ascii=False))
        ck(pg.evaluate("() => !!document.querySelector('link[href*=\"css/v207.css\"]')"), 'L2 v207.css 로드')
        ck(pg.evaluate("() => !!(DS.I18N && DS.I18N.DICT && DS.I18N.DICT.en && DS.I18N.DICT.en['배포된 쿠폰 코드를 입력하세요'])"), 'L3 v207-tags.js 6개 언어 사전 로드')

        # 폭죽 — 기본만 무료
        fire = pg.evaluate("() => DS.game.v207.fire()")
        ck(fire['on'] == 'basic' and fire['usable']['basic'] and not fire['usable']['gold'] and not fire['usable']['aurora'],
           'L4 라이브: 기본 폭죽만 무료(황금 불꽃·오로라 잠김)', json.dumps(fire['usable'], ensure_ascii=False))

        # 로테이션
        rot = pg.evaluate("""() => { const S = DS.game.state();
          S.lineup.forEach((id, i) => { const p = S.squad.find(q => q.id === id); if (p) p.cond = (i < 4 ? 20 + i * 3 : 88); });
          (S.bench || []).forEach((id, i) => { const p = S.squad.find(q => q.id === id); if (p) p.cond = 92 - i; });
          DS.game.renderAll();
          const before = { cond: S.condition };
          const el = [...document.querySelectorAll('#screen-home .lc-sub')][0];
          const b0 = el ? el.innerText : '';
          DS.game.openCondModal('league');
          return new Promise(res => setTimeout(() => {
            const b = document.querySelector('#modal.on [data-act="condrotate"]');
            if (b) { b.click(); }
            setTimeout(() => {
              const S2 = DS.game.state();
              const st = S2.lineup.map(id => S2.squad.find(q => q.id === id)).filter(Boolean);
              const avg = Math.round(st.reduce((a, p) => a + p.cond, 0) / Math.max(1, st.length));
              const e2 = [...document.querySelectorAll('#screen-home .lc-sub')][0];
              const m = /(\\d+)/.exec(e2 ? e2.innerText : '');
              res({ before: before, beforeTxt: b0, cond: S2.condition, avg: avg,
                lobby: m ? +m[1] : null, title: (document.querySelector('#modal.on .sheet-head b') || {}).innerText || '',
                xi: S2.lineup.length, squad: S2.squad.length, overlap: S2.lineup.filter(id => S2.bench.indexOf(id) >= 0).length });
            }, 700);
          }, 500)); }""")
        ck(rot['cond'] == rot['avg'] and rot['lobby'] == rot['avg'] and rot['xi'] == 11 and rot['squad'] == 18 and rot['overlap'] == 0,
           'L5 라이브 로테이션 — 로비·선발·S.condition 일치', json.dumps(rot, ensure_ascii=False))
        pg.screenshot(path=os.path.join(OUT, 'v207-L1-rot-sheet.png'))
        pg.evaluate("() => { const b = document.querySelector('#modal.on .sheet-head .x'); if (b) b.click(); }")
        pg.wait_for_timeout(500)
        pg.screenshot(path=os.path.join(OUT, 'v207-L2-rot-lobby.png'))

        # 모달 ✕ — 비서 무대 위
        lay = pg.evaluate("""() => { const ov = document.getElementById('m-sec');
          if (!ov.querySelector('.sec-stage')) { ov.innerHTML = '<div class="sec-stage sec--b"><div class="sec-scrim"></div><div class="sec-panel"></div></div>'; }
          ov.classList.add('on');
          const m = document.getElementById('modal'); m.setAttribute('data-report','1');
          m.className = 'on';
          m.innerHTML = '<div class="sheet"><div class="sheet-head"><b>경기 결과</b><button class="x" data-act="closemodal">닫기 ✕</button></div><div class="sheet-body">x</div></div>';
          return new Promise(res => setTimeout(() => {
            const x = document.querySelector('#modal.on .sheet-head .x'); const b = x.getBoundingClientRect();
            const cx = b.x + b.width/2, cy = b.y + b.height/2; const top = document.elementFromPoint(cx, cy);
            res({ z: DS.game.v207.layers(), hitIsX: !!(top && (top === x || x.contains(top))),
              modalZ: getComputedStyle(m).zIndex, secZ: getComputedStyle(ov).zIndex, cx: cx, cy: cy });
          }, 160)); }""")
        ck(lay['hitIsX'] and int(lay['modalZ']) > int(lay['secZ']),
           'L6 라이브: 비서 무대 위에서도 [닫기 ✕] 도달(모달 z > 비서)', json.dumps({k: lay[k] for k in ('modalZ', 'secZ', 'hitIsX')}, ensure_ascii=False))
        pg.screenshot(path=os.path.join(OUT, 'v207-L3-report-over-secretary.png'))
        pg.mouse.click(lay['cx'], lay['cy'])
        pg.wait_for_timeout(700)
        ck(pg.evaluate("() => !document.querySelector('#modal.on')"), 'L7 라이브 [닫기 ✕] 실클릭 → 닫힘')

        # 전술
        tac = pg.evaluate("() => { const S = DS.game.state(); S.formation = S.formation || '4-2-3-1'; DS.game.renderAll(); return DS.game.v207.tac(); }")
        ck(tac['rec'] is not None and tac['rec']['axis'] is not None, 'L8 라이브 추천 = 상대 약점 축', json.dumps(tac['rec'], ensure_ascii=False))

        # 쿠폰
        cp = pg.evaluate("() => { DS.game.v207.couponSheet(); return null; }")
        pg.wait_for_timeout(500)
        dom = pg.evaluate("""() => { const m = document.querySelector('#modal.on'); if (!m) { return null; }
          return { cards: m.querySelectorAll('.cpn-card').length,
            codes: (m.innerText.match(/GOLDFIRE1|DRINKPACK3|GOLDBOOST1000|STYLECARD1|ELEVENOPEN|COACHSTYLE|MANGOCLUB|WELCOMEFAN/g) || []),
            lead: (m.querySelector('.cpn-lead') || {}).innerText || '' }; }""")
        ck(dom is not None and dom['cards'] == 0 and dom['codes'] == [], 'L9 라이브 쿠폰 공개 목록 0 · 코드 노출 0', json.dumps(dom, ensure_ascii=False)[:200])
        pg.screenshot(path=os.path.join(OUT, 'v207-L4-coupon.png'))
        g = pg.evaluate("() => DS.game.v207.coupon('GOLDFIRE1')")
        pg.wait_for_timeout(400)
        f2 = pg.evaluate("() => DS.game.v207.fire()")
        ck(g['ok'] and f2['on'] == 'gold' and f2['pass'] and f2['usable']['gold'], 'L10 라이브 GOLDFIRE1 → 황금 불꽃 1시즌 체험·장착', json.dumps(f2, ensure_ascii=False))
        pg.evaluate("() => { const S = DS.game.state(); S.season = S.season + 1; DS.game.renderAll(); }")
        pg.wait_for_timeout(600)
        f3 = pg.evaluate("() => DS.game.v207.fire()")
        ck(f3['on'] == 'basic' and f3['pass'] is None, 'L11 라이브 다음 시즌 → 체험 만료·기본 복귀', json.dumps(f3, ensure_ascii=False))

        ck(not errs and not herr, 'L12 라이브 콘솔 0 · 404 0', '; '.join((errs + herr)[:3]) or '0')
        ctx.close()

        # md5 — 라이브 = 로컬
        bad = []
        for rel in FILES:
            a, b = md5_local(rel), md5_remote(rel)
            if a != b:
                bad.append((rel, a[:8], b[:8]))
        ck(not bad, 'L13 md5 라이브 = 로컬 (%d파일)' % len(FILES), json.dumps(bad, ensure_ascii=False) if bad else 'ok')
        br.close()


main()
print('\n=== v207 live %d PASS / %d FAIL ===' % (len(PASS), len(FAIL)), flush=True)
if FAIL:
    for f in FAIL:
        print('  FAIL', f, flush=True)
