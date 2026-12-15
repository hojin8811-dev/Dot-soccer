#!/usr/bin/env python3
"""v188 탐침 — 844×390 실클릭으로 로비·상점·경기장 전광판/잔디·골 VFX·효과음 상태를 눈으로 본다.
  python3 scripts/v188_probe.py [tag]
스크린샷은 /workspace/downloads/v188-probe/ 에 쌓인다(개발 중 확인용).
"""
import os, sys, json, functools, http.server, socketserver, threading
os.environ.setdefault('LD_LIBRARY_PATH', '/workspace/.libs/root/usr/lib/x86_64-linux-gnu:/workspace/.libs/root/lib/x86_64-linux-gnu')
from playwright.sync_api import sync_playwright

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PORT = int(os.environ.get('DS_PORT', '9798'))
OUT = os.environ.get('OUT', '/workspace/downloads/v188-probe')
Q = '?v=188&b=219'
TAG = sys.argv[1] if len(sys.argv) > 1 else 'p'
os.makedirs(OUT, exist_ok=True)


class H(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a):
        pass


socketserver.TCPServer.allow_reuse_address = True
srv = socketserver.TCPServer(('127.0.0.1', PORT), functools.partial(H, directory=REPO))
threading.Thread(target=srv.serve_forever, daemon=True).start()
BASE = 'http://127.0.0.1:%d/' % PORT

ERRS, HERR = [], []


def shot(pg, name):
    p = os.path.join(OUT, 'v188-%s-%s.png' % (TAG, name))
    try:
        pg.screenshot(path=p)
        print('shot', p, flush=True)
    except Exception as e:
        print('shot fail', name, e, flush=True)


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
    pg.wait_for_timeout(400)
    pg.evaluate("()=>{try{localStorage.clear();}catch(e){}}")
    pg.goto(BASE + 'index.html' + Q + '&admin=1&lang=' + lang, wait_until='load')
    pg.wait_for_timeout(1700)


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
    pg.wait_for_timeout(800)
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
        pg.wait_for_timeout(120)
    pg.evaluate("()=>{const b=document.querySelector('[data-act=\"fddraftdone\"]'); if(b) b.click();}")
    for _ in range(10):
        pg.wait_for_timeout(340)
        if pg.evaluate("()=>!!document.querySelector('[data-act=\"fddback\"]')"):
            break
    pg.evaluate("()=>{const b=document.querySelector('[data-act=\"fddcommit\"]'); if(b) b.click();}")
    pg.wait_for_timeout(1300)
    for _ in range(12):
        skip_opening(pg); close_modals(pg); skip_secpops(pg)
        if pg.evaluate("()=>!!document.querySelector('[data-act=\"kickoff\"]')"):
            break
        pg.wait_for_timeout(320)


def main():
    with sync_playwright() as pw:
        br = pw.chromium.launch(args=['--autoplay-policy=no-user-gesture-required'])
        ctx = br.new_context(viewport={'width': 844, 'height': 390}, device_scale_factor=2)
        pg = ctx.new_page()
        pg.on('console', lambda m: (ERRS.append('console.' + m.type + ': ' + m.text) if m.type == 'error' else None))
        pg.on('pageerror', lambda e: ERRS.append('pageerror: ' + str(e)))
        pg.on('response', lambda r: (HERR.append('%d %s' % (r.status, r.url.split(BASE)[-1])) if r.status >= 400 and 'favicon' not in r.url else None))

        boot(pg)
        pg.wait_for_timeout(500)
        shot(pg, '01-title')
        found(pg)
        pg.wait_for_timeout(500)
        shot(pg, '02-lobby')
        # 컨디션 회복 모달 등이 떠 있으면 닫고 한 번 더
        close_modals(pg)
        pg.wait_for_timeout(300)
        shot(pg, '03-lobby-clean')
        if os.environ.get('MODE') == 'lobby':
            print('ERRS', json.dumps(ERRS[:10], ensure_ascii=False), flush=True)
            print('HERR', json.dumps(HERR[:20], ensure_ascii=False), flush=True)
            br.close()
            return
        # 상점(이적시장) 탭
        pg.evaluate("()=>{const b=document.querySelector('[data-act=\"tab\"][data-tab=\"shop\"]'); if(b) b.click();}")
        pg.wait_for_timeout(900)
        shot(pg, '04-shop')
        # 마이팀 탭
        pg.evaluate("()=>{const b=document.querySelector('[data-act=\"tab\"][data-tab=\"squad\"]'); if(b) b.click();}")
        pg.wait_for_timeout(900)
        shot(pg, '05-squad')
        # 로비로 돌아가 킥오프
        pg.evaluate("()=>{const b=document.querySelector('[data-act=\"tab\"][data-tab=\"home\"]'); if(b) b.click();}")
        pg.wait_for_timeout(700)
        close_modals(pg)
        skip_secpops(pg)
        pg.evaluate("()=>{const b=document.querySelector('[data-act=\"kickoff\"]'); if(b) b.click();}")
        pg.wait_for_timeout(1500)
        for _ in range(8):
            pg.wait_for_timeout(300)
            pg.evaluate("()=>{const b=document.querySelector('[data-act=\"tutskip\"]'); if(b) b.click();}")
            close_modals(pg)
        pg.wait_for_timeout(1500)
        shot(pg, '06-match-start')
        if os.environ.get('MODE') == 'goal':
            base = pg.evaluate("()=>[+(document.getElementById('m-gf')||{}).textContent||0, +(document.getElementById('m-ga')||{}).textContent||0]")
            # QA 훅으로 골 VFX 를 직접 터뜨려 화면에서 확인
            pg.evaluate("()=>{const b=document.querySelector('[data-act=\"speed\"][data-v=\"1\"]'); if(b) b.click();}")
            pg.wait_for_timeout(400)
            n = pg.evaluate("()=>DS.Match.v188Fx(" + os.environ.get('FXAT','50,50') + ")")
            print('FX live', n, flush=True)
            pg.wait_for_timeout(240)
            shot(pg, 'goal-QA-a')
            pg.wait_for_timeout(160)
            shot(pg, 'goal-QA-b')
            pg.wait_for_timeout(200)
            shot(pg, 'goal-QA-c')
            got = 0
            for _ in range(140):
                pg.wait_for_timeout(500)
                cur = pg.evaluate("()=>[+(document.getElementById('m-gf')||{}).textContent||0, +(document.getElementById('m-ga')||{}).textContent||0]")
                if cur != base:
                    pg.wait_for_timeout(120)
                    live = pg.evaluate("()=>({v: DS.Match.v188(), feed: ((document.querySelector('#m-comm-body')||{}).innerText||'').slice(0,120)})")
                    print('GOAL', cur, json.dumps(live, ensure_ascii=False)[:400], flush=True)
                    shot(pg, 'goal-%d-a' % got)
                    pg.wait_for_timeout(300)
                    shot(pg, 'goal-%d-b' % got)
                    got += 1
                    base = cur
                    if got >= 3:
                        break
            print('ERRS', json.dumps(ERRS[:10], ensure_ascii=False), flush=True)
            print('HERR', json.dumps(HERR[:20], ensure_ascii=False), flush=True)
            br.close()
            return
        if os.environ.get('MODE') == 'match':
            info = pg.evaluate("""()=>{
              const gf=document.getElementById('m-gf');
              const cl=document.getElementById('m-clock');
              const cs=gf?getComputedStyle(gf):null;
              let fontOk=false;
              try{fontOk=document.fonts.check('700 19px DSEG7');}catch(e){}
              const mid=document.querySelector('.mt-mid');
              return {fam: cs&&cs.fontFamily, size: cs&&cs.fontSize, clockFam: cl?getComputedStyle(cl).fontFamily:null,
                      fontOk: fontOk,
                      box: mid?JSON.parse(JSON.stringify(mid.getBoundingClientRect())):null,
                      turf: !!document.querySelector('link[href*="v188.css"]'),
                      sfx: (DS.Sfx188&&DS.Sfx188.stats)?DS.Sfx188.stats():null};
            }""")
            print('MATCHINFO', json.dumps(info, ensure_ascii=False), flush=True)
            try:
                pg.locator('.m-top').screenshot(path=os.path.join(OUT, 'v188-%s-topbar.png' % TAG))
            except Exception as e:
                print('locator shot fail', e, flush=True)
            if os.environ.get('AB') == '1':
                pg.wait_for_timeout(600)
                shot(pg, '08-turf-on')
                pg.evaluate("()=>DS.Match.qaV188(false)")
                pg.wait_for_timeout(900)
                shot(pg, '09-turf-off')
                pg.evaluate("()=>DS.Match.qaV188(true)")
                pg.wait_for_timeout(900)
                shot(pg, '10-turf-back')
            print('ERRS', json.dumps(ERRS[:10], ensure_ascii=False), flush=True)
            print('HERR', json.dumps(HERR[:20], ensure_ascii=False), flush=True)
            br.close()
            return
        # ×2 배속으로 25초
        pg.evaluate("()=>{const b=document.querySelector('[data-act=\"speed\"][data-v=\"2\"]'); if(b) b.click();}")
        for i in range(6):
            pg.wait_for_timeout(4000)
            shot(pg, '07-match-%d' % i)
        st = pg.evaluate("""()=>({sfx: (DS.Sfx188&&DS.Sfx188.stats)?DS.Sfx188.stats():null,
            bgm: (DS.Bgm&&DS.Bgm.state)?DS.Bgm.state():null,
            clock: (document.getElementById('m-clock')||{}).textContent,
            score: [(document.getElementById('m-gf')||{}).textContent,(document.getElementById('m-ga')||{}).textContent],
            goalFx: (DS.Match&&DS.Match.qa)?null:null})""")
        print('STATE', json.dumps(st, ensure_ascii=False)[:1200], flush=True)
        # 결과서까지
        for _ in range(40):
            if pg.evaluate("()=>!!document.querySelector('[data-act=\"adminskip\"],#m-skip')") and False:
                pass
            pg.wait_for_timeout(3000)
            if pg.evaluate("()=>!!document.querySelector('[data-act=\"report\"]')") or pg.evaluate("()=>!!document.querySelector('.report, #screen-report')"):
                break
            pg.evaluate("()=>{const b=document.querySelector('[data-act=\"speed\"][data-v=\"4\"]'); if(b) b.click();}")
        shot(pg, '08-after')
        print('ERRS', json.dumps(ERRS[:10], ensure_ascii=False), flush=True)
        print('HERR', json.dumps(HERR[:20], ensure_ascii=False), flush=True)
        br.close()


main()
