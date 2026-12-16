#!/usr/bin/env python3
"""v189 라이브 확인 — 실제 GitHub Pages(https://hojin8811-dev.github.io/Dot-soccer/)를 844×390 실클릭으로 검사.
  python3 scripts/v189_live.py
새 구단 창단(뽑기 에이스 연출) → 1컷 브리핑 → 1R 잠금 → ?admin=1 전체 개방 → 1R 경기 ×2 기본·140초 → 2R 해금 1컷 → 2R 로비
→ 2경기 ×2 → 3R 해금 1컷 → 3R 전체 개방.
"""
import os, re, sys, json, time
os.environ.setdefault('LD_LIBRARY_PATH', '/workspace/.libs/root/usr/lib/x86_64-linux-gnu:/workspace/.libs/root/lib/x86_64-linux-gnu')
from playwright.sync_api import sync_playwright

BASE = 'https://hojin8811-dev.github.io/Dot-soccer/'
Q = '?v=189&b=220'
OUT = os.environ.get('OUT', '/workspace/downloads/v189-live')
os.makedirs(OUT, exist_ok=True)
PASS, FAIL = [], []


def ck(ok, name, detail=''):
    (PASS if ok else FAIL).append(name)
    print(('PASS ' if ok else 'FAIL ') + name + (' — ' + str(detail) if detail else ''), flush=True)


def shot(pg, name):
    try:
        pg.screenshot(path=os.path.join(OUT, 'v189-live-%s.png' % name))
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


def play_to_result(pg, max_loops=300, poll=450):
    t0 = time.time()
    for _ in range(max_loops):
        pg.wait_for_timeout(poll)
        pg.evaluate("""()=>{
          const a=document.querySelector('#m-overlay.on [data-act="advstart"]'); if(a){a.click(); return;}
          const h=document.querySelector('[data-act="halftime2"]'); if(h){h.click(); return;}
          const sc=document.querySelector('#m-overlay.on [data-act="subclose"]'); if(sc){sc.click(); return;}
          const t=document.querySelector('[data-act="tutskip"]'); if(t){t.click(); return;}
          const c=document.querySelector('[data-act="tutnext"]'); if(c){c.click();}
        }""")
        if pg.evaluate("()=>!!document.querySelector('#modal.on[data-report=\"1\"]')"):
            return time.time() - t0
        if pg.evaluate("()=>!document.body.classList.contains('in-match') && !!document.querySelector('[data-act=\"report\"]')"):
            real_click(pg, '[data-act="report"]')
            pg.wait_for_timeout(900)
            if pg.evaluate("()=>!!document.querySelector('#modal.on[data-report=\"1\"]')"):
                return time.time() - t0
    return -1


def close_report_cut(pg):
    real_click(pg, '#modal.on [data-act="closemodal"]')
    cut = ''
    for _ in range(18):
        pg.wait_for_timeout(300)
        st = pg.evaluate("""()=>({secOn:!!(document.getElementById('m-sec')&&document.getElementById('m-sec').classList.contains('on')),
          cutBtn:!!document.querySelector('#m-sec [data-act="onboardcutok"]'),
          txt:(((document.querySelector('#m-sec .sec-panel'))||{}).innerText||''),
          modalOn:!!(document.getElementById('modal')&&document.getElementById('modal').classList.contains('on'))})""")
        if st['secOn'] and st['cutBtn']:
            cut = st['txt']
            break
        if st['modalOn']:
            close_modals(pg)
    return cut


def lobby(pg):
    return pg.evaluate("""()=>({stage: DS.V189.stage(), saved: DS.V189.saved(),
      locks:{shop:DS.V189.locked('shop'),club:DS.V189.locked('club'),smatch:DS.V189.locked('smatch'),youth:DS.V189.locked('youth'),record:DS.V189.locked('record'),scout:DS.V189.locked('scout'),deck:DS.V189.locked('deck')},
      tb:Array.from(document.querySelectorAll('#tabbar button')).map(function(b){return {tab:b.getAttribute('data-tab'),locked:b.classList.contains('locked'),badge:(b.querySelector('.tb-lock')||{}).textContent||''};}),
      tiles:Array.from(document.querySelectorAll('#screen-home .lb-tile')).map(function(t){return {cls:t.className,badge:(t.querySelector('.lb-lock')||{}).textContent||''};}),
      ovf: document.documentElement.scrollWidth - window.innerWidth})""")


def kickoff(pg):
    close_modals(pg); skip_opening(pg)
    for _ in range(8):
        if pg.evaluate("()=>!!document.querySelector('[data-act=\"kickoff\"]')"):
            break
        pg.wait_for_timeout(350)
    real_click(pg, '[data-act="kickoff"]')
    pg.wait_for_timeout(1400)
    if not pg.evaluate("()=>document.body.classList.contains('in-match')"):
        close_modals(pg)
        pg.evaluate("()=>{const b=document.querySelector('[data-act=\"kickoff\"]'); if(b) b.click();}")
        pg.wait_for_timeout(1400)
        close_modals(pg)
    for _ in range(10):
        pg.wait_for_timeout(280)
        pg.evaluate("()=>{const b=document.querySelector('[data-act=\"tutskip\"]'); if(b) b.click();}")
        close_modals(pg)
    pg.wait_for_timeout(900)
    return pg.evaluate("()=>document.body.classList.contains('in-match')")


def main():
    with sync_playwright() as pw:
        br = pw.chromium.launch(args=['--autoplay-policy=no-user-gesture-required'])
        ctx = br.new_context(viewport={'width': 844, 'height': 390}, device_scale_factor=2)
        pg = ctx.new_page()
        errs = []
        pg.on('console', lambda m: (errs.append('console.' + m.type + ': ' + m.text) if m.type == 'error' else None))
        pg.on('pageerror', lambda e: errs.append('pageerror: ' + str(e)))
        http_err = []
        pg.on('response', lambda r: (http_err.append('%d %s' % (r.status, r.url)) if r.status >= 400 and 'favicon' not in r.url else None))
        url = BASE + 'index.html' + Q + '&lang=ko'
        pg.goto(url, wait_until='load')
        pg.wait_for_timeout(600)
        pg.evaluate("()=>{try{localStorage.clear();}catch(e){}}")
        pg.goto(url, wait_until='load')
        pg.wait_for_timeout(2400)
        ver = pg.evaluate("()=>DS.VER")
        ck(ver['label'] == 'v189' and str(ver['b']) == '220', 'L1 라이브 DS.VER v189/b=220', json.dumps(ver))
        ck(pg.evaluate("()=>DS.Match.qaMatchSeconds") == 140, 'L2 MATCH_SECONDS 140', '140')
        # 창단 → 뽑기
        pg.evaluate("()=>{const b=document.querySelector('#title-start'); if(b) b.click();}")
        for _ in range(18):
            pg.wait_for_timeout(400)
            st = pg.evaluate("()=>({op:!!(document.getElementById('opening')&&document.getElementById('opening').classList.contains('on')), n:document.querySelectorAll('[data-act=\"fdcountry\"]').length, modal:!!(document.getElementById('modal')&&document.getElementById('modal').classList.contains('on'))})")
            if st['n']:
                break
            if st['op']:
                skip_opening(pg)
            elif st['modal']:
                close_modals(pg)
        pg.evaluate("()=>{const b=document.querySelector('[data-act=\"fdcountry\"][data-c=\"KR\"]')||document.querySelector('[data-act=\"fdcountry\"]'); if(b) b.click();}")
        pg.wait_for_timeout(900)
        skip_opening(pg)
        for _ in range(12):
            if pg.evaluate("()=>!!document.querySelector('[data-act=\"fddone\"]')"):
                break
            skip_opening(pg); close_modals(pg); pg.wait_for_timeout(380)
        pg.evaluate("()=>{const b=document.querySelector('[data-act=\"fddone\"]'); if(b) b.click();}")
        pg.wait_for_timeout(700)
        for _ in range(10):
            if pg.evaluate("()=>!!document.querySelector('[data-act=\"fdmgrlater\"]')"):
                break
            pg.wait_for_timeout(380)
        pg.evaluate("()=>{const b=document.querySelector('[data-act=\"fdmgrlater\"]'); if(b) b.click();}")
        for _ in range(16):
            pg.wait_for_timeout(350)
            if pg.evaluate("()=>document.querySelectorAll('.fdd-card').length >= 5"):
                break
        pg.wait_for_timeout(500)
        pre = pg.evaluate("()=>document.querySelectorAll('.fdd-card.ace, .fdd-ace').length")
        for i in range(5):
            real_click(pg, '.fdd-card[data-i="%d"]' % i)
            pg.wait_for_timeout(420)
            if i == 4:
                pg.wait_for_timeout(650)
        d = pg.evaluate("""()=>({ace:document.querySelectorAll('.fdd-card.ace').length, badge:document.querySelectorAll('.fdd-ace').length,
          txt:(document.querySelector('.fdd-ace')||{}).textContent||'', done:document.querySelector('#fdd-done').disabled, on:document.querySelectorAll('.fdd-card.on').length})""")
        shot(pg, 'A1-draft-ace')
        ck(pre == 0 and d['on'] == 5 and d['ace'] == 1 and d['badge'] == 1 and '에이스 발탁' in d['txt'] and d['done'] is False,
           'L3 창단 뽑기 — 에이스 1장·배지·5장 뒤집기·끝내기 활성', json.dumps(d, ensure_ascii=False))
        real_click(pg, '[data-act="fddraftdone"]')
        for _ in range(12):
            pg.wait_for_timeout(320)
            if pg.evaluate("()=>!!document.querySelector('[data-act=\"fddback\"]') || !!document.querySelector('[data-act=\"fdbrief\"]')"):
                break
        if pg.evaluate("()=>!!document.querySelector('[data-act=\"fddback\"]')"):
            real_click(pg, '[data-act="fddcommit"]')
            pg.wait_for_timeout(1000)
        cut = ''
        for _ in range(24):
            pg.wait_for_timeout(400)
            st = pg.evaluate("""()=>({op:!!(document.getElementById('opening')&&document.getElementById('opening').classList.contains('on')),
              modal:!!(document.getElementById('modal')&&document.getElementById('modal').classList.contains('on')),
              secOn:!!(document.getElementById('m-sec')&&document.getElementById('m-sec').classList.contains('on')),
              fb:!!document.querySelector('#m-sec [data-act="fdbrief"]'),
              nextBtn:!!document.querySelector('#m-sec [data-act="sectnext"],#m-sec [data-act="sectskip"]'),
              txt:(((document.querySelector('#m-sec .sec-panel'))||{}).innerText||'')})""")
            if st['op']:
                skip_opening(pg); continue
            if st['modal'] and not st['nextBtn']:
                close_modals(pg); continue
            if st['secOn'] and st['fb']:
                real_click(pg, '#m-sec [data-act="fdbrief"]'); pg.wait_for_timeout(450); continue
            if st['secOn'] and st['nextBtn'] and ('취임' in st['txt'] or '마이팀' in st['txt']):
                cut = st['txt']; break
        steps = pg.evaluate("()=>document.querySelectorAll('#m-sec .st-step i').length")
        shot(pg, 'A2-cut1')
        ck(bool(cut) and steps == 1 and '마이팀' in cut and '킥오프' in cut, 'L4 1R 첫 브리핑 = 1컷(마이팀 확인·바로 킥오프)', 'steps %s' % steps)
        real_click(pg, '[data-act="sectnext"]')
        pg.wait_for_timeout(1000); close_modals(pg); pg.wait_for_timeout(250)
        st = lobby(pg)
        shot(pg, 'A3-lobby-1R')
        ck(st['stage'] == 1 and all(st['locks'].values()) and sum(t['locked'] for t in st['tb']) == 3 and sum('locked' in t['cls'] for t in st['tiles']) == 3 and st['ovf'] <= 0,
           'L5 1R 로비 잠금(탭 3·타일 3·미니 2) · 넘침 0', 'locks %s ovf %d' % (sum(st['locks'].values()), st['ovf']))
        real_click(pg, '[data-act="tab"][data-tab="shop"]')
        pg.wait_for_timeout(260)
        toast = pg.evaluate("()=>(document.querySelector('#toast')||{}).innerText||''")
        shot(pg, 'A4-lock-toast')
        ck('2R' in toast and '이적시장' in toast, 'L6 잠긴 이적시장 탭 → 2R 안내 토스트', toast)
        # ?admin=1 전체 개방 (같은 1R 세이브로 새 컨텍스트)
        state1 = ctx.storage_state()
        ctxA = br.new_context(viewport={'width': 844, 'height': 390}, device_scale_factor=2, storage_state=state1)
        pa = ctxA.new_page()
        ea = []
        pa.on('console', lambda m: (ea.append(m.text) if m.type == 'error' else None))
        pa.on('pageerror', lambda e: ea.append(str(e)))
        pa.goto(BASE + 'index.html' + Q + '&lang=ko&admin=1', wait_until='load')
        pa.wait_for_timeout(2200)
        if pa.evaluate("()=>!!document.querySelector('#title-start')"):
            real_click(pa, '#title-start'); pa.wait_for_timeout(1300)
        skip_opening(pa); close_modals(pa); pa.wait_for_timeout(300)
        lA = lobby(pa)
        shot(pa, 'A5-admin-all')
        ck(lA['stage'] == 3 and not any(lA['locks'].values()) and all(not t['locked'] for t in lA['tb']) and not ea,
           'L7 ?admin=1 전체 개방(1R 세이브)', 'stage %s locks %s errs %s' % (lA['stage'], sum(lA['locks'].values()), len(ea)))
        ctxA.close()
        # 1R 경기
        inmatch = kickoff(pg)
        ck(inmatch, 'L8 1R 첫 경기 킥오프', 'in-match')
        d0 = pg.evaluate("()=>({m:DS.Match.v189(), sel: window.__DS_SPEED_UI, saved: localStorage.getItem('dot-soccer-match-speed-v1'), btn:Array.from(document.querySelectorAll('#m-speeds button')).map(function(b){return b.getAttribute('data-v')+':'+b.className;})})")
        shot(pg, 'B1-match-x2')
        ck(d0['m']['seconds'] == 140 and d0['m']['speed'] == 2 and d0['sel'] == 2 and any(b.startswith('2:') and 'on' in b for b in d0['btn']),
           'L9 첫 경기 기본 ×2 · 140초', json.dumps(d0, ensure_ascii=False))
        real_click(pg, '#m-speeds [data-act="speed"][data-v="2"]')
        pg.wait_for_timeout(300)
        el = play_to_result(pg, max_loops=260, poll=450)
        print('live match1 elapsed (x2)', round(el, 1), flush=True)
        shot(pg, 'B2-fulltime')
        ck(el > 55 and el < 130, 'L10 ×2 실경기 완주(70초 기준)', '실측 %.1f초' % el)
        cut2 = close_report_cut(pg)
        shot(pg, 'B3-cut-2R')
        ck('2R 해금' in cut2 and '이적시장과 전술 덱이 열렸어요' in cut2, 'L11 첫 경기 후 2R 해금 비서 1컷', cut2.replace('\n', ' | ')[:110])
        real_click(pg, '[data-act="onboardcutok"]')
        pg.wait_for_timeout(900); close_modals(pg); pg.wait_for_timeout(250)
        st2 = lobby(pg)
        shot(pg, 'B4-lobby-2R')
        ck(st2['stage'] == 2 and not st2['locks']['shop'] and not st2['locks']['scout'] and not st2['locks']['deck'] and st2['locks']['club'] and st2['locks']['smatch'],
           'L12 2R 로비 — 이적시장·스카우팅·전술 덱 열림 / 클럽·S매치 잠김', json.dumps(st2['locks']))
        # 2경기 (직전 ×2 기억) → 3R
        inmatch = kickoff(pg)
        d2 = pg.evaluate("()=>({m:DS.Match.v189(), sel: window.__DS_SPEED_UI, saved: localStorage.getItem('dot-soccer-match-speed-v1')})")
        ck(inmatch and d2['m']['speed'] == 2 and d2['sel'] == 2, 'L13 2경기 — 직전 ×2 기억해 시작', json.dumps(d2))
        el2 = play_to_result(pg, max_loops=260, poll=450)
        print('live match2 elapsed (x2)', round(el2, 1), flush=True)
        ck(el2 > 55 and el2 < 130, 'L14 2경기 ×2 실경기 완주', '실측 %.1f초' % el2)
        cut3 = close_report_cut(pg)
        shot(pg, 'B5-cut-3R')
        ck('3R 해금' in cut3 and '클럽·유소년·S매치까지 모든 구단 기능이 열렸어요' in cut3, 'L15 두 경기 후 3R 해금 비서 1컷', cut3.replace('\n', ' | ')[:110])
        real_click(pg, '[data-act="onboardcutok"]')
        pg.wait_for_timeout(900); close_modals(pg); pg.wait_for_timeout(250)
        st3 = lobby(pg)
        shot(pg, 'B6-lobby-3R')
        ck(st3['stage'] == 3 and not any(st3['locks'].values()) and all(not t['locked'] for t in st3['tb']) and all('locked' not in t['cls'] for t in st3['tiles']) and st3['ovf'] <= 0,
           'L16 3R 전체 개방 · 넘침 0', 'stage %s locks %s ovf %d' % (st3['stage'], sum(st3['locks'].values()), st3['ovf']))
        ck(not errs and not http_err, 'L17 콘솔 0 · 404 0', '; '.join((errs + http_err)[:3]) or '0')
        br.close()
    print('\n=== %d PASS / %d FAIL ===' % (len(PASS), len(FAIL)), flush=True)
    for f in FAIL:
        print('FAIL', f, flush=True)
    sys.exit(1 if FAIL else 0)


main()
