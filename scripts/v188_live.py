#!/usr/bin/env python3
"""v188 라이브 확인 — 실제 GitHub Pages(https://hojin8811-dev.github.io/Dot-soccer/)를 844×390 실클릭으로 검사한다.
  python3 scripts/v188_live.py
"""
import os, sys, json
os.environ.setdefault('LD_LIBRARY_PATH', '/workspace/.libs/root/usr/lib/x86_64-linux-gnu:/workspace/.libs/root/lib/x86_64-linux-gnu')
from playwright.sync_api import sync_playwright

BASE = 'https://hojin8811-dev.github.io/Dot-soccer/'
Q = '?v=188&b=219'
OUT = os.environ.get('OUT', '/workspace/downloads/v188-live')
os.makedirs(OUT, exist_ok=True)
PASS, FAIL = [], []


def ck(ok, name, detail=''):
    (PASS if ok else FAIL).append(name)
    print(('PASS ' if ok else 'FAIL ') + name + (' — ' + str(detail) if detail else ''), flush=True)


def shot(pg, name):
    try:
        pg.screenshot(path=os.path.join(OUT, 'v188-live-%s.png' % name))
    except Exception:
        pass


def close_modals(pg):
    for _ in range(8):
        st = pg.evaluate("""() => {
          const ids=['modal','m-iap','m-iap-sec'];
          const open=ids.filter(function(id){const e=document.getElementById(id); return !!(e&&e.classList.contains('on'));});
          if(!open.length) return '';
          const e=document.getElementById(open[open.length-1]);
          const c=e.querySelector('[data-act="closemodal"],[data-iap="close"],.sheet-x');
          if(c){c.click(); return 'x';} return 'none';}""")
        if not st:
            return
        pg.wait_for_timeout(240)


def skip_opening(pg):
    for _ in range(6):
        if pg.evaluate("()=>!!document.querySelector('#op-skip')"):
            pg.evaluate("()=>{const b=document.querySelector('#op-skip'); if(b) b.click();}")
            pg.wait_for_timeout(380)
        else:
            return


def skip_secpops(pg):
    for _ in range(6):
        st = pg.evaluate("()=>({skip: !!document.querySelector('[data-act=\"sectskip\"],[data-act=\"secskip\"]'), on: !!document.querySelector('#m-sec.on, .sec-scrim')})")
        if st['skip']:
            pg.evaluate("()=>{const b=document.querySelector('[data-act=\"sectskip\"],[data-act=\"secskip\"]'); if(b) b.click();}")
            pg.wait_for_timeout(460)
        elif st['on']:
            pg.evaluate("()=>{const b=document.querySelector('#m-sec [data-act=\"secclose\"],#m-sec .sec-x'); if(b) b.click();}")
            pg.wait_for_timeout(360)
        else:
            return


def boot(pg, lang='ko'):
    pg.goto(BASE + 'index.html' + Q + '&admin=1&lang=' + lang, wait_until='load')
    pg.wait_for_timeout(500)
    try:
        pg.evaluate("()=>{try{localStorage.clear();}catch(e){}}")
    except Exception:
        pass
    pg.goto(BASE + 'index.html' + Q + '&admin=1&lang=' + lang, wait_until='load')
    pg.wait_for_timeout(2200)


def real_click(pg, sel):
    box = pg.evaluate("""(s)=>{const e=document.querySelector(s); if(!e) return null;
      const r=e.getBoundingClientRect(); return {x:r.x+r.width/2, y:r.y+r.height/2, w:r.width, h:r.height};}""", sel)
    if not box or box['w'] < 2 or box['h'] < 2:
        return False
    pg.mouse.click(box['x'], box['y'])
    return True


def found(pg):
    pg.evaluate("()=>{const b=document.querySelector('#title-start'); if(b) b.click();}")
    for _ in range(16):
        pg.wait_for_timeout(400)
        st = pg.evaluate("()=>({op:!!(document.getElementById('opening')&&document.getElementById('opening').classList.contains('on')), n:document.querySelectorAll('[data-act=\"fdcountry\"]').length, modal:!!(document.getElementById('modal')&&document.getElementById('modal').classList.contains('on'))})")
        if st['n']:
            break
        if st['op']:
            skip_opening(pg)
        elif st['modal']:
            close_modals(pg)
    pg.evaluate("()=>{const b=document.querySelector('[data-act=\"fdcountry\"].on')||document.querySelector('[data-act=\"fdcountry\"][data-c=\"KR\"]'); if(b) b.click();}")
    pg.wait_for_timeout(900)
    skip_opening(pg)
    for _ in range(10):
        if pg.evaluate("()=>!!document.querySelector('[data-act=\"fddone\"]')"):
            break
        skip_opening(pg); close_modals(pg); pg.wait_for_timeout(400)
    pg.evaluate("()=>{const b=document.querySelector('[data-act=\"fddone\"]'); if(b) b.click();}")
    pg.wait_for_timeout(700)
    for _ in range(10):
        if pg.evaluate("()=>!!document.querySelector('[data-act=\"fdmgrlater\"]')"):
            break
        pg.wait_for_timeout(400)
    pg.evaluate("()=>{const b=document.querySelector('[data-act=\"fdmgrlater\"]'); if(b) b.click();}")
    pg.wait_for_timeout(900)
    for _ in range(7):
        if not pg.evaluate("()=>document.querySelectorAll('[data-act=\"fddflip\"]:not(.on)').length"):
            break
        pg.evaluate("()=>{const b=document.querySelector('[data-act=\"fddflip\"]:not(.on)'); if(b) b.click();}")
        pg.wait_for_timeout(140)
    pg.evaluate("()=>{const b=document.querySelector('[data-act=\"fddraftdone\"]'); if(b) b.click();}")
    for _ in range(10):
        pg.wait_for_timeout(340)
        if pg.evaluate("()=>!!document.querySelector('[data-act=\"fddback\"]')"):
            break
    pg.evaluate("()=>{const b=document.querySelector('[data-act=\"fddcommit\"]'); if(b) b.click();}")
    pg.wait_for_timeout(1400)
    for _ in range(12):
        skip_opening(pg); close_modals(pg); skip_secpops(pg)
        if pg.evaluate("()=>!!document.querySelector('[data-act=\"kickoff\"]')"):
            break
        pg.wait_for_timeout(320)


def main():
    ERRS, HERR, NET = [], [], []
    with sync_playwright() as pw:
        br = pw.chromium.launch(args=['--autoplay-policy=no-user-gesture-required'])
        ctx = br.new_context(viewport={'width': 844, 'height': 390}, device_scale_factor=2)
        pg = ctx.new_page()
        pg.on('console', lambda m: (ERRS.append('console.' + m.type + ': ' + m.text) if m.type == 'error' else None))
        pg.on('pageerror', lambda e: ERRS.append('pageerror: ' + str(e)))
        pg.on('response', lambda r: (HERR.append('%d %s' % (r.status, r.url)) if r.status >= 400 else NET.append('%d %s' % (r.status, r.url))))

        boot(pg)
        d = pg.evaluate("()=>({ver: DS.VER})")
        ck(d['ver']['label'] == 'v188' and str(d['ver']['b']) == '219', 'L1 라이브 DS.VER', json.dumps(d['ver'], ensure_ascii=False))

        found(pg)
        pg.wait_for_timeout(700)
        close_modals(pg)
        pg.wait_for_timeout(300)
        shot(pg, 'lobby')
        d = pg.evaluate("""()=>{
          const tabs=Array.from(document.querySelectorAll('#tabbar img.tb-ico')).map(function(i){return i.getAttribute('src')||'';});
          const tiles=Array.from(document.querySelectorAll('.lb-tile .lb-ico img')).length;
          const kw=document.querySelector('.lb-kickbtn');
          return {alTabs: tabs.filter(function(t){return t.indexOf('assets/al/icons/')===0;}).length, tiles: tiles,
                  kick: kw?getComputedStyle(kw).backgroundImage:'', ovf: document.documentElement.scrollWidth - window.innerWidth};
        }""")
        ck(d['alTabs'] == 5 and d['tiles'] == 4, 'L2 라이브 로비 — 탭 5 · 타일 4 al 아이콘', d)
        ck('btn_gold.webp' in (d['kick'] or ''), 'L3 라이브 킥오프 = 골드 버튼', (d['kick'] or '')[:100])

        # 실클릭 효과음
        real_click(pg, '[data-act="tab"][data-tab="squad"]')
        pg.wait_for_timeout(1000)
        real_click(pg, '[data-act="tab"][data-tab="home"]')
        pg.wait_for_timeout(1400)
        s = pg.evaluate("()=>({s: DS.Sfx188.stats(), ctx: DS.Match.audioState().ctx})")
        ck(s['s']['played'] >= 1 and 'ui' in s['s']['ready'] and s['ctx'] == 'running',
           'L4 라이브 실클릭 효과음', 'played %d · ready %s · ctx %s' % (s['s']['played'], s['s']['ready'], s['ctx']))
        ck(not s['s']['fail'] and not s['s']['miss'], 'L5 효과음 로드 실패 0', s['s'])

        # 경기 진입
        close_modals(pg); skip_secpops(pg)
        real_click(pg, '[data-act="kickoff"]')
        pg.wait_for_timeout(1500)
        if not pg.evaluate("()=>document.body.classList.contains('in-match')"):
            close_modals(pg); skip_secpops(pg)
            pg.evaluate("()=>{const b=document.querySelector('[data-act=\"kickoff\"]'); if(b) b.click();}")
            pg.wait_for_timeout(1600)
        for _ in range(8):
            pg.wait_for_timeout(300)
            pg.evaluate("()=>{const b=document.querySelector('[data-act=\"tutskip\"]'); if(b) b.click();}")
            close_modals(pg)
        pg.wait_for_timeout(1800)
        shot(pg, 'match')
        m = pg.evaluate("""()=>{
          const gf=document.getElementById('m-gf');
          let fok=false; try{fok=document.fonts.check('700 19px DSEG7');}catch(e){}
          const st=DS.Bgm.state();
          return {fam: gf?getComputedStyle(gf).fontFamily:'', fok: fok, bgm: st.mp3, v: DS.Match.v188()};
        }""")
        ck('DSEG7' in (m['fam'] or '') and m['fok'], 'L6 라이브 전광판 DSEG7', '%s · %s' % (m['fam'], m['fok']))
        ck('assets/al/bgm/' in ((m['bgm'] or {}).get('url') or '') and (m['bgm'] or {}).get('loop') is True,
           'L7 라이브 BGM = al-office 루프', m['bgm'])
        ck(m['v']['turf'] is True, 'L8 라이브 잔디 질감 켜짐', m['v'])
        n = pg.evaluate("()=>DS.Match.v188Fx()")
        pg.wait_for_timeout(220)
        shot(pg, 'goalfx')
        ck(n >= 1, 'L9 라이브 골 VFX 프레임 생성', 'fxLive %s' % n)

        turf = [x for x in NET if 'grass_turf.webp' in x]
        font = [x for x in NET if 'DSEG7' in x]
        sfx = [x for x in NET if 'assets/al/sfx/' in x]
        ck(any(x.startswith('200') for x in turf), 'L10 grass_turf 200', turf[-1] if turf else '없음')
        ck(any(x.startswith('200') for x in font), 'L11 DSEG7 200', font[-1] if font else '없음')
        ck(all(x.startswith('200') for x in sfx) and len(sfx) > 0, 'L12 효과음 요청 전부 200', '%d건' % len(sfx))
        ck(not ERRS, 'L13 라이브 콘솔 0', '; '.join(ERRS)[:240] or '0')
        ck(not HERR, 'L14 라이브 404 0', '; '.join(HERR)[:240] or '0')
        br.close()
    print('\n=== LIVE %d PASS / %d FAIL ===' % (len(PASS), len(FAIL)), flush=True)
    sys.exit(1 if FAIL else 0)


main()
