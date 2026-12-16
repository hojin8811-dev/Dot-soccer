#!/usr/bin/env python3
"""v190 라이브 확인 — 실제 GitHub Pages(https://hojin8811-dev.github.io/Dot-soccer/?v=190&b=221)를 844×390 실클릭으로 검사.
  python3 scripts/v190_live.py
새 구단 창단 → 1R 로비 → 첫 경기(ko) 상단바·지시 줄 레이아웃 → ?admin=1 로 S매치 건물 시트에서 경기 시작(모달 닫힘)
→ en 로비/경기 상단바 레이아웃. 콘솔 0 · 404 0.
"""
import os, sys, json, time
os.environ.setdefault('LD_LIBRARY_PATH', '/workspace/.libs/root/usr/lib/x86_64-linux-gnu:/workspace/.libs/root/lib/x86_64-linux-gnu')
from playwright.sync_api import sync_playwright

BASE = 'https://hojin8811-dev.github.io/Dot-soccer/'
Q = '?v=190&b=221'
OUT = os.environ.get('OUT', '/workspace/downloads/v190-live')
os.makedirs(OUT, exist_ok=True)
PASS, FAIL = [], []


def ck(ok, name, detail=''):
    (PASS if ok else FAIL).append(name)
    print(('PASS ' if ok else 'FAIL ') + name + (' — ' + str(detail) if detail else ''), flush=True)


def shot(pg, name):
    try:
        pg.screenshot(path=os.path.join(OUT, 'v190-live-%s.png' % name))
    except Exception:
        pass


def skip_opening(pg):
    for _ in range(6):
        if pg.evaluate("()=>!!(document.getElementById('opening')&&document.getElementById('opening').classList.contains('on'))"):
            pg.evaluate("()=>{const b=document.querySelector('#op-skip'); if(b) b.click();}")
            pg.wait_for_timeout(380)
        else:
            return


def close_modals(pg):
    for _ in range(10):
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


def real_click(pg, sel):
    box = pg.evaluate("""(s)=>{const e=document.querySelector(s); if(!e) return null;
      const r=e.getBoundingClientRect(); return {x:r.x+r.width/2, y:r.y+r.height/2, w:r.width, h:r.height};}""", sel)
    if not box or box['w'] < 2 or box['h'] < 2:
        return False
    pg.mouse.click(box['x'], box['y'])
    return True


def click_in_sheet(pg, sel):
    ok = pg.evaluate("""(s)=>{const e=document.querySelector(s); if(!e) return false; try{e.scrollIntoView({block:'center'});}catch(_){} return true;}""", sel)
    if not ok:
        return False
    pg.wait_for_timeout(280)
    return real_click(pg, sel)


def enter(pg, url):
    pg.goto(url, wait_until='load')
    pg.wait_for_timeout(2200)
    if pg.evaluate("()=>!!document.querySelector('#title-start')"):
        real_click(pg, '#title-start')
        pg.wait_for_timeout(1300)
    skip_opening(pg); close_modals(pg); pg.wait_for_timeout(320)
    skip_opening(pg); close_modals(pg); pg.wait_for_timeout(220)


def kickoff(pg):
    close_modals(pg); skip_opening(pg)
    for _ in range(8):
        if pg.evaluate("()=>!!document.querySelector('[data-act=\"kickoff\"]')"):
            break
        pg.wait_for_timeout(350)
    real_click(pg, '[data-act="kickoff"]')
    pg.wait_for_timeout(1500)
    if not pg.evaluate("()=>document.body.classList.contains('in-match')"):
        close_modals(pg)
        pg.evaluate("()=>{const b=document.querySelector('[data-act=\"kickoff\"]'); if(b) b.click();}")
        pg.wait_for_timeout(1500)
        close_modals(pg)
    for _ in range(10):
        pg.wait_for_timeout(260)
        pg.evaluate("()=>{const b=document.querySelector('[data-act=\"tutskip\"]'); if(b) b.click();}")
        close_modals(pg)
    pg.wait_for_timeout(900)
    return pg.evaluate("()=>document.body.classList.contains('in-match')")


MEASURE = """()=>{
  const top=document.querySelector('.m-top'); const out={vw:innerWidth, ovf:document.documentElement.scrollWidth-innerWidth, topSw:top?top.scrollWidth:0, topH:top?Math.round(top.getBoundingClientRect().height):0};
  if(top){
    const h=top.querySelector('.mt-team.home .mt-name'), a=top.querySelector('.mt-team.away .mt-name');
    out.home={txt:h?h.innerText:'', cw:h?h.clientWidth:0, sw:h?h.scrollWidth:0};
    out.away={txt:a?a.innerText:'', cw:a?a.clientWidth:0, sw:a?a.scrollWidth:0};
    const gf=document.getElementById('m-gf'), cl=document.getElementById('m-clock');
    out.gf=gf?{y:Math.round(gf.getBoundingClientRect().y), b:Math.round(gf.getBoundingClientRect().bottom)}:null;
    out.clock=cl?{y:Math.round(cl.getBoundingClientRect().y), b:Math.round(cl.getBoundingClientRect().bottom)}:null;
    out.tools=Array.from(top.querySelectorAll('.mt-tools > *')).filter(function(c){return c.getBoundingClientRect().width>1;}).length;
    const over=Array.from(top.querySelectorAll('.mt-tools > *')).filter(function(c){return c.getBoundingClientRect().width>1 && (c.scrollWidth>c.clientWidth+1 || c.getBoundingClientRect().right>innerWidth+1);});
    out.toolsOver=over.map(function(c){return (c.innerText||'').slice(0,16);});
  }
  const act=document.querySelector('.m-actrow');
  if(act){
    const vals=act.querySelector('.tl-vals'), num=act.querySelector('.tl-num'), sub=act.querySelector('.m-sub'), go=act.querySelector('.tl-go');
    out.vals=vals?{txt:vals.innerText, sw:vals.scrollWidth, cw:vals.clientWidth}:null;
    out.num=num?{sw:num.scrollWidth, cw:num.clientWidth}:null;
    out.go=go?Math.round(go.getBoundingClientRect().width):0;
    out.sub=sub?Math.round(sub.getBoundingClientRect().width):0;
  }
  return out;
}"""


def main():
    with sync_playwright() as pw:
        br = pw.chromium.launch(args=['--autoplay-policy=no-user-gesture-required'])
        errs, herr = [], []
        ctx = br.new_context(viewport={'width': 844, 'height': 390}, device_scale_factor=2)
        pg = ctx.new_page()
        pg.on('console', lambda m: (errs.append('console.' + m.type + ': ' + m.text) if m.type == 'error' else None))
        pg.on('pageerror', lambda e: errs.append('pageerror: ' + str(e)))
        pg.on('response', lambda r: (herr.append('%d %s' % (r.status, r.url)) if r.status >= 400 and 'favicon' not in r.url else None))
        url = BASE + 'index.html' + Q + '&lang=ko'
        pg.goto(url, wait_until='load'); pg.wait_for_timeout(600)
        pg.evaluate("()=>{try{localStorage.clear();}catch(e){}}")
        pg.goto(url, wait_until='load'); pg.wait_for_timeout(2400)
        ver = pg.evaluate("()=>DS.VER")
        ck(ver['label'] == 'v190' and str(ver['b']) == '221', 'L1 라이브 DS.VER v190/b=221', json.dumps(ver))
        cc = pg.evaluate("()=>DS.game.v190.cond()")
        ck(cc['rest'] == 8 and cc['cost']['L'] == [15, 18] and cc['cost']['W'] == [10, 12] and cc['cost']['D'] == [13, 15],
           'L2 라이브 컨디션 상수(휴식 +8 · 패 15~18)', json.dumps(cc, ensure_ascii=False))
        # 창단 → 1R
        pg.evaluate("()=>{const b=document.querySelector('#title-start'); if(b) b.click();}")
        for _ in range(18):
            pg.wait_for_timeout(400)
            st = pg.evaluate("()=>({op:!!(document.getElementById('opening')&&document.getElementById('opening').classList.contains('on')), n:document.querySelectorAll('[data-act=\\\"fdcountry\\\"]').length, modal:!!(document.getElementById('modal')&&document.getElementById('modal').classList.contains('on'))})")
            if st['n']:
                break
            if st['op']:
                skip_opening(pg)
            elif st['modal']:
                close_modals(pg)
        pg.evaluate("()=>{const b=document.querySelector('[data-act=\\\"fdcountry\\\"][data-c=\\\"KR\\\"]')||document.querySelector('[data-act=\\\"fdcountry\\\"]'); if(b) b.click();}")
        pg.wait_for_timeout(900)
        skip_opening(pg)
        for _ in range(12):
            if pg.evaluate("()=>!!document.querySelector('[data-act=\\\"fddone\\\"]')"):
                break
            skip_opening(pg); close_modals(pg); pg.wait_for_timeout(380)
        pg.evaluate("()=>{const b=document.querySelector('[data-act=\\\"fddone\\\"]'); if(b) b.click();}")
        pg.wait_for_timeout(700)
        for _ in range(10):
            if pg.evaluate("()=>!!document.querySelector('[data-act=\\\"fdmgrlater\\\"]')"):
                break
            pg.wait_for_timeout(380)
        pg.evaluate("()=>{const b=document.querySelector('[data-act=\\\"fdmgrlater\\\"]'); if(b) b.click();}")
        for _ in range(16):
            pg.wait_for_timeout(350)
            if pg.evaluate("()=>document.querySelectorAll('.fdd-card').length >= 5"):
                break
        pg.wait_for_timeout(500)
        for i in range(5):
            real_click(pg, '.fdd-card[data-i="%d"]' % i)
            pg.wait_for_timeout(420)
            if i == 4:
                pg.wait_for_timeout(650)
        real_click(pg, '[data-act="fddraftdone"]')
        for _ in range(12):
            pg.wait_for_timeout(320)
            if pg.evaluate("()=>!!document.querySelector('[data-act=\\\"fddback\\\"]') || !!document.querySelector('[data-act=\\\"fdbrief\\\"]')"):
                break
        if pg.evaluate("()=>!!document.querySelector('[data-act=\\\"fddback\\\"]')"):
            real_click(pg, '[data-act="fddcommit"]')
            pg.wait_for_timeout(1000)
        for _ in range(24):
            pg.wait_for_timeout(400)
            st = pg.evaluate("""()=>({op:!!(document.getElementById('opening')&&document.getElementById('opening').classList.contains('on')),
              modal:!!(document.getElementById('modal')&&document.getElementById('modal').classList.contains('on')),
              secOn:!!(document.getElementById('m-sec')&&document.getElementById('m-sec').classList.contains('on')),
              fb:!!document.querySelector('#m-sec [data-act="fdbrief"]'),
              nextBtn:!!document.querySelector('#m-sec [data-act="sectnext"],#m-sec [data-act="sectskip"]')})""")
            if st['op']:
                skip_opening(pg); continue
            if st['modal'] and not st['nextBtn']:
                close_modals(pg); continue
            if st['secOn'] and st['fb']:
                real_click(pg, '#m-sec [data-act="fdbrief"]'); pg.wait_for_timeout(450); continue
            if st['secOn'] and st['nextBtn']:
                break
        real_click(pg, '[data-act="sectnext"]')
        pg.wait_for_timeout(1000); close_modals(pg); pg.wait_for_timeout(250)
        state1 = ctx.storage_state()
        # ko 첫 경기
        inmatch = kickoff(pg)
        ck(inmatch, 'L3 1R 첫 경기 킥오프', 'in-match')
        pg.wait_for_timeout(700)
        m = pg.evaluate(MEASURE)
        shot(pg, 'B1-match-ko')
        ck(m['ovf'] <= 0 and m['topSw'] <= 844, 'L4 ko 844×390 가로 넘침 0', 'ovf %s topSw %s' % (m['ovf'], m['topSw']))
        ck(m['home']['sw'] <= m['home']['cw'] + 1 and m['away']['sw'] <= m['away']['cw'] + 1 and m['home']['cw'] >= 45,
           'L5 ko 상단바 팀명 온전', 'home "%s" %s/%s · away "%s" %s/%s' % (m['home']['txt'], m['home']['cw'], m['home']['sw'], m['away']['txt'], m['away']['cw'], m['away']['sw']))
        ck(m['gf']['y'] >= 0 and m['gf']['b'] <= m['topH'] and m['clock']['y'] >= 0 and m['clock']['b'] <= m['topH'] and not m['toolsOver'],
           'L6 ko 스코어·시계·도구 버튼 온전', 'bar %s · gf %s..%s · over %s' % (m['topH'], m['gf']['y'], m['gf']['b'], m['toolsOver']))
        ck(m['vals']['sw'] <= m['vals']['cw'] + 1 and m['num']['sw'] <= m['num']['cw'] + 1 and m['sub'] >= 50 and m['go'] > 0,
           'L7 ko 우측 [지시] 줄 잘림 0', '"%s" %s/%s · sub %s' % (m['vals']['txt'], m['vals']['sw'], m['vals']['cw'], m['sub']))
        ck(not errs and not herr, 'L8 ko 콘솔 0 · 404 0', '; '.join((errs + herr)[:3]) or '0')
        ctx.close()
        # B — ?admin=1 로 S매치 건물 시트에서 경기 시작
        errs.clear(); herr.clear()
        ctxB = br.new_context(viewport={'width': 844, 'height': 390}, device_scale_factor=2, storage_state=state1)
        pb = ctxB.new_page()
        pb.on('console', lambda m: (errs.append('console.' + m.type + ': ' + m.text) if m.type == 'error' else None))
        pb.on('pageerror', lambda e: errs.append('pageerror: ' + str(e)))
        pb.on('response', lambda r: (herr.append('%d %s' % (r.status, r.url)) if r.status >= 400 and 'favicon' not in r.url else None))
        enter(pb, BASE + 'index.html' + Q + '&lang=ko&admin=1')
        real_click(pb, '[data-act="tab"][data-tab="smatch"]')
        pb.wait_for_timeout(700)
        real_click(pb, '[data-hub="smatch:stadium"]')
        pb.wait_for_timeout(650)
        sh = pb.evaluate("()=>({modalOn:document.getElementById('modal').classList.contains('on'), hub:!!document.querySelector('#modal [data-hubbody]'), btns:document.querySelectorAll('#modal [data-act=\"smatch\"]:not([disabled])').length})")
        shot(pb, 'C1-smatch-sheet')
        ck(sh['modalOn'] and sh['hub'] and sh['btns'] >= 1, 'L9 라이브 S매치 건물 시트 열림', json.dumps(sh))
        click_in_sheet(pb, '#modal [data-act="smatch"]:not([disabled])')
        pb.wait_for_timeout(1700)
        st = pb.evaluate("""()=>({inMatch:document.body.classList.contains('in-match'), modalOn:document.getElementById('modal').classList.contains('on'),
          hubKey:(DS.Hub&&DS.Hub.key)?DS.Hub.key():'', ovOn:document.getElementById('m-overlay').classList.contains('on'), running:!!(DS.Match&&DS.Match.running),
          modalDisp:getComputedStyle(document.getElementById('modal')).display})""")
        shot(pb, 'C2-smatch-match-after-start')
        ck(st['inMatch'] and st['running'] and not st['modalOn'] and not st['ovOn'] and not st['hubKey'] and st['modalDisp'] == 'none',
           'L10 라이브 S매치 시작 → 모달 닫힘 · 경기 화면', json.dumps(st, ensure_ascii=False))
        mB = pb.evaluate(MEASURE)
        shot(pb, 'C3-match-layout-live')
        ck(mB['ovf'] <= 0 and mB['home']['sw'] <= mB['home']['cw'] + 1 and mB['vals']['sw'] <= mB['vals']['cw'] + 1,
           'L11 라이브 S매치 경기 화면 레이아웃(팀명·지시 줄)', 'home %s/%s · vals %s/%s' % (mB['home']['cw'], mB['home']['sw'], mB['vals']['cw'], mB['vals']['sw']))
        ck(not errs and not herr, 'L12 라이브 S매치 콘솔 0 · 404 0', '; '.join((errs + herr)[:3]) or '0')
        ctxB.close()
        # C — en 로비/경기 레이아웃
        errs.clear(); herr.clear()
        ctxC = br.new_context(viewport={'width': 844, 'height': 390}, device_scale_factor=2, storage_state=state1)
        pc = ctxC.new_page()
        pc.on('console', lambda m: (errs.append('console.' + m.type + ': ' + m.text) if m.type == 'error' else None))
        pc.on('pageerror', lambda e: errs.append('pageerror: ' + str(e)))
        pc.on('response', lambda r: (herr.append('%d %s' % (r.status, r.url)) if r.status >= 400 and 'favicon' not in r.url else None))
        enter(pc, BASE + 'index.html' + Q + '&lang=en&admin=1')
        okc = kickoff(pc)
        pc.wait_for_timeout(600)
        mC = pc.evaluate(MEASURE)
        shot(pc, 'D1-match-en-live')
        ck(okc and mC['ovf'] <= 0 and mC['home']['sw'] <= mC['home']['cw'] + 1 and mC['away']['sw'] <= mC['away']['cw'] + 1 and mC['home']['cw'] >= 40,
           'L13 en 상단바 팀명 온전 · 넘침 0', 'home "%s" %s/%s · away "%s" %s/%s' % (mC['home']['txt'], mC['home']['cw'], mC['home']['sw'], mC['away']['txt'], mC['away']['cw'], mC['away']['sw']))
        ck(mC['vals']['sw'] <= mC['vals']['cw'] + 1 and mC['num']['sw'] <= mC['num']['cw'] + 1,
           'L14 en 우측 [지시] 줄 잘림 0', '"%s" %s/%s' % (mC['vals']['txt'], mC['vals']['sw'], mC['vals']['cw']))
        ck(not errs and not herr, 'L15 en 콘솔 0 · 404 0', '; '.join((errs + herr)[:3]) or '0')
        ctxC.close()
        br.close()
    print('\n=== %d PASS / %d FAIL ===' % (len(PASS), len(FAIL)), flush=True)
    for f in FAIL:
        print('FAIL', f, flush=True)
    sys.exit(1 if FAIL else 0)


main()
