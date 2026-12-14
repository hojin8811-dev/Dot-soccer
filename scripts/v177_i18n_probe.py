#!/usr/bin/env python3
"""v177 사전 인벤토리 — 영어(en) 모드로 화면을 돌며 DS.I18N.misses(로마자 폴백된 한국어)를 모은다.

  python3 scripts/v177_i18n_probe.py            # 화면별 misses 출력
  OUT=/workspace/downloads/v177 python3 scripts/v177_i18n_probe.py shots
"""
import os, sys, json, functools, http.server, socketserver, threading
os.environ.setdefault('LD_LIBRARY_PATH', '/workspace/.libs/root/usr/lib/x86_64-linux-gnu:/workspace/.libs/root/lib/x86_64-linux-gnu')
from playwright.sync_api import sync_playwright

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PORT = int(os.environ.get('DS_PORT', '9631'))
BASE = 'http://127.0.0.1:%d/' % PORT
OUT = os.environ.get('OUT', '/workspace/downloads/v177')
os.makedirs(OUT, exist_ok=True)
SHOTS = 'shots' in sys.argv

class H(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a):
        pass

socketserver.TCPServer.allow_reuse_address = True
srv = socketserver.TCPServer(('127.0.0.1', PORT), functools.partial(H, directory=REPO))
threading.Thread(target=srv.serve_forever, daemon=True).start()


def misses(pg):
    return pg.evaluate("() => JSON.parse(JSON.stringify((window.DS && DS.I18N && DS.I18N.misses) || {}))")


def reset_misses(pg):
    pg.evaluate("() => { if (window.DS && DS.I18N) { DS.I18N.misses = {}; } }")


def shot(pg, name):
    if SHOTS:
        pg.screenshot(path=os.path.join(OUT, name + '.png'))


def up(pg, sel):
    return pg.evaluate("(s) => { const e=document.querySelector(s); return !!(e && e.getBoundingClientRect().height>0 && getComputedStyle(e).display!=='none'); }", sel)


def close_modal(pg):
    for _ in range(3):
        try:
            pg.click('#modal [data-act="closemodal"]', timeout=1500)
            pg.wait_for_timeout(400)
        except Exception:
            break


def dismiss(pg, w=844, h=390, rounds=10):
    for _ in range(rounds):
        if pg.evaluate("() => { const s=document.getElementById('m-sec'); return !!(s&&s.classList.contains('on')); }"):
            done = False
            for sel in ('#m-sec [data-act="sectskip"]', '#m-sec [data-act="secclose"]'):
                try:
                    pg.click(sel, timeout=1200); done = True; break
                except Exception:
                    continue
            if not done:
                pg.mouse.click(w - 24, h - 15)
            pg.wait_for_timeout(600); continue
        if pg.evaluate("() => { const o=document.getElementById('opening'); return !!(o&&o.classList.contains('on')); }"):
            try:
                pg.click('#op-skip', timeout=1500)
            except Exception:
                pass
            pg.wait_for_timeout(600); continue
        if pg.evaluate("() => { const t=document.getElementById('title-splash'); return !!(t && !t.classList.contains('ts-gone') && getComputedStyle(t).display!=='none' && t.getBoundingClientRect().height>40); }"):
            pg.mouse.click(w // 2, int(h * 0.45)); pg.wait_for_timeout(900); continue
        if pg.evaluate("() => { const m=document.getElementById('modal'); return !!(m&&m.classList.contains('on')); }"):
            close_modal(pg); continue
        break


def main():
    allm = {}
    with sync_playwright() as p:
        b = p.chromium.launch()
        ctx = b.new_context(viewport={'width': 844, 'height': 390}, locale='en-US')
        pg = ctx.new_page()
        pg.goto(BASE + 'index.html?admin=1', wait_until='load')
        pg.wait_for_timeout(1800)
        try:
            pg.click('.ia-btn', timeout=4000); pg.wait_for_timeout(500)
            pg.click('[data-ialang="en"]', timeout=3000); pg.wait_for_timeout(800)
        except Exception as e:
            print('lang pick', str(e)[:120])
        print('lang =', pg.evaluate("() => DS.I18N.lang"))
        shot(pg, 'v177-en-00-lang')
        pg.click('#title-start', timeout=6000); pg.wait_for_timeout(1300)
        pg.click('[data-act="fdcountry"][data-c="KR"]', timeout=9000); pg.wait_for_timeout(900)
        pg.click('[data-act="fddone"]', timeout=9000); pg.wait_for_timeout(1100)
        shot(pg, 'v177-en-01-fd2')
        try:
            pg.click('[data-act="fdmgrlater"]', timeout=5000)
        except Exception:
            pass
        pg.wait_for_timeout(1200)
        for _ in range(6):
            try:
                pg.click('[data-act="fddflip"]:not(.on)', timeout=1800)
                pg.wait_for_timeout(240)
            except Exception:
                break
        shot(pg, 'v177-en-02-draft')
        try:
            pg.click('[data-act="fddraftdone"]', timeout=6000); pg.wait_for_timeout(700)
        except Exception:
            pass
        shot(pg, 'v177-en-03-draftdone')
        try:
            pg.click('[data-act="fddcommit"]', timeout=4000); pg.wait_for_timeout(1500)
        except Exception:
            pass
        dismiss(pg)
        allm['창단'] = misses(pg)
        shot(pg, 'v177-en-04-lobby')

        def grab(tag):
            reset_misses(pg)
            pg.wait_for_timeout(500)
            m = misses(pg)
            if m:
                allm[tag] = m
            shot(pg, 'v177-en-' + tag)

        reset_misses(pg); pg.wait_for_timeout(600)
        allm['홈'] = misses(pg)
        shot(pg, 'v177-en-05-home')

        # 클럽 허브 → 건물들
        for sub, tag in (('team', 'club-team'), ('youth', 'club-youth'), ('record', 'club-record'), ('tactics', 'club-tactics'), ('medical', 'club-medical')):
            reset_misses(pg)
            try:
                pg.click('#tabbar [data-tab="club"]', timeout=5000); pg.wait_for_timeout(700)
                pg.click('[data-hub="club:%s"]' % sub, timeout=5000); pg.wait_for_timeout(1100)
                pg.evaluate("() => { const b=document.querySelector('#modal .sheet-body'); if(b) b.scrollTop = 0; }")
                pg.wait_for_timeout(300)
                m = misses(pg)
                if m:
                    allm[tag] = m
                shot(pg, 'v177-en-06-' + tag)
                close_modal(pg)
            except Exception as e:
                print('club', sub, str(e)[:110])

        # 상점 허브
        for sub, tag in (('nego', 'shop-nego'), ('scout', 'shop-scout'), ('out', 'shop-out')):
            reset_misses(pg)
            try:
                pg.click('#tabbar [data-tab="shop"]', timeout=5000); pg.wait_for_timeout(700)
                pg.click('[data-hub="shop:%s"]' % sub, timeout=5000); pg.wait_for_timeout(1100)
                m = misses(pg)
                if m:
                    allm[tag] = m
                shot(pg, 'v177-en-07-' + tag)
                close_modal(pg)
            except Exception as e:
                print('shop', sub, str(e)[:110])

        # 결과서 — 관리자 스킵으로 한 경기
        try:
            pg.click('#tabbar [data-tab="home"]', timeout=5000); pg.wait_for_timeout(700)
            reset_misses(pg)
            pg.click('[data-act="adminskip"]', timeout=6000)
            for _ in range(25):
                pg.wait_for_timeout(1000)
                if pg.evaluate("() => { const m=document.getElementById('modal'); return !!(m && m.getAttribute('data-report')==='1'); }"):
                    break
            m = misses(pg)
            if m:
                allm['결과서'] = m
            shot(pg, 'v177-en-08-result')
        except Exception as e:
            print('result', str(e)[:140])

        b.close()

    merged = {}
    for tag, m in allm.items():
        for k, v in m.items():
            merged.setdefault(k, []).append(tag)
    print('\n===== 화면별 misses =====')
    for tag, m in allm.items():
        print('\n## %s (%d)' % (tag, len(m)))
        for k in m:
            print('  - ' + k)
    print('\n===== 병합 %d개 =====' % len(merged))
    for k in merged:
        print(json.dumps(k, ensure_ascii=False), '·', ','.join(merged[k]))
    open('/workspace/downloads/v177/misses.json', 'w', encoding='utf-8').write(json.dumps(merged, ensure_ascii=False, indent=1))


if __name__ == '__main__':
    main()
