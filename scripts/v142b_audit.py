#!/usr/bin/env python3
"""v142b — 유저 화면 텍스트 전수 덤프 + 내부 문구 검출.

  python3 scripts/v142b_audit.py             # 로컬 덤프 → /workspace/tmp142b/dump.txt
  DS_LIVE=1 python3 scripts/v142b_audit.py    # 라이브
  DS_ADMIN=1 ...                              # 관리자 모드 화면도 함께
"""
import os, sys, re, json, functools, http.server, socketserver, threading

os.environ.setdefault('PLAYWRIGHT_BROWSERS_PATH', '/workspace/.cache/ms-playwright')
os.environ.setdefault('LD_LIBRARY_PATH', '/workspace/.cache/syslibs/usr/lib/x86_64-linux-gnu')
from playwright.sync_api import sync_playwright  # noqa: E402

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PORT = int(os.environ.get('DS_PORT', '9401'))
VER = os.environ.get('VER', '142&b=163')
OUT = os.environ.get('OUT', '/workspace/tmp142b')
LIVE = os.environ.get('DS_LIVE', '') == '1'
ADMIN = os.environ.get('DS_ADMIN', '') == '1'
os.makedirs(OUT, exist_ok=True)


class H(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a):
        pass


socketserver.TCPServer.allow_reuse_address = True
srv = socketserver.TCPServer(('127.0.0.1', PORT), functools.partial(H, directory=REPO))
threading.Thread(target=srv.serve_forever, daemon=True).start()
BASE = 'https://hojin8811-dev.github.io/Dot-soccer/' if LIVE else 'http://127.0.0.1:%d/' % PORT
Q = '?v=%s&notitle=1&noopening=1&lang=ko' % VER

TOKENS = [
    ('VER', re.compile(r'(?<![A-Za-z0-9_])v\d{2,3}[a-z]?(?![A-Za-z0-9_])')),
    ('테스트', re.compile(r'테스트|시범|베타')),
    ('목업', re.compile(r'목업|목으로|mock|placeholder|dummy', re.I)),
    ('내부', re.compile(r'브리지|QA|디버그|debug|관리자|어드민|admin|로컬|local|심사|저장소|커밋|스키마|마이그레이션', re.I)),
    ('계획', re.compile(r'순차\s*업데이트|추후\s*(?:오픈|공개|추가|업데이트|지원)|오픈\s*예정|공개\s*예정|출시\s*예정|업데이트\s*예정|준비\s*중|개발\s*중|미구현|미완성|향후|차기\s*버전|다음\s*버전')),
    ('패치노트', re.compile(r'예전|옛 세이브|정리했습니다|정리됐습니다|삭제|폐지|기존 \d+종')),
]

SCREENS = ['home', 'squad', 'club', 'smatch', 'match']

CLICK = "() => { const b = document.querySelector('%s'); if (b) { b.click(); return true; } return false; }"
IS_ON = "() => (document.getElementById('modal').className||'').indexOf('on') >= 0"


def founding(pg):
    pg.wait_for_timeout(900)
    pg.evaluate(CLICK % '[data-act="fdcountry"]')
    pg.wait_for_timeout(700)
    pg.evaluate("() => { const i = document.getElementById('fdw-name'); if (i && !String(i.value||'').trim()) i.value = '꼬마일레븐'; }")
    pg.evaluate(CLICK % '[data-act="fddone"]')
    pg.wait_for_timeout(800)
    pg.evaluate(CLICK % '[data-act="fdmpick"]')
    pg.wait_for_timeout(800)
    pg.evaluate("() => { [].slice.call(document.querySelectorAll('[data-act=\"fddflip\"]')).forEach(function (b) { b.click(); }); }")
    pg.wait_for_timeout(600)
    pg.evaluate(CLICK % '[data-act="fddraftdone"]')
    pg.wait_for_timeout(800)
    pg.evaluate(CLICK % '[data-act="fdbrief"]')
    pg.wait_for_timeout(700)
    for _ in range(16):
        r = pg.evaluate("() => { const b = document.querySelector('#m-sec [data-act=\"sectnext\"]'); if (!b) return false; b.click(); return true; }")
        if not r:
            break
        pg.wait_for_timeout(430)


def main():
    path = os.path.join(OUT, 'dump.txt')
    out = open(path, 'w', encoding='utf-8')
    hits = []
    with sync_playwright() as pw:
        br = pw.chromium.launch()
        pg = br.new_page(viewport={'width': 844, 'height': 390})
        pg.goto(BASE + 'index.html' + Q)
        pg.wait_for_timeout(900)
        pg.evaluate("""async () => { try { localStorage.clear();
            const rs = await navigator.serviceWorker.getRegistrations(); for (const r of rs) { await r.unregister(); }
            const ks = await caches.keys(); for (const k of ks) { await caches.delete(k); } } catch (e) {} }""")
        pg.goto(BASE + 'index.html' + Q)
        founding(pg)
        for _ in range(8):
            if not pg.evaluate(IS_ON):
                break
            pg.evaluate("() => { try { DS.game.closeModal(); } catch (e) {} }")
            pg.wait_for_timeout(300)

        def dump(tag, js="() => (document.getElementById('main')||document.body).innerText"):
            txt = pg.evaluate(js) or ''
            out.write('\n\n===== [%s] =====\n' % tag)
            out.write(txt)
            for line in txt.split('\n'):
                s = line.strip()
                if not s:
                    continue
                why = [n for n, rx in TOKENS if rx.search(s)]
                if why:
                    hits.append((tag, ','.join(why), s[:220]))

        def tap(sel, wait=520):
            return pg.evaluate(CLICK % sel) and wait or wait

        for sc in SCREENS:
            pg.evaluate("(t) => { const b = document.querySelector('.tabbar button[data-tab=\"' + t + '\"]'); if (b) b.click(); }", sc)
            pg.wait_for_timeout(700)
            if sc == 'squad':
                pg.evaluate("() => { [].slice.call(document.querySelectorAll('[data-act=\"sqpane\"]')).forEach(function (b) { b.click(); }); }")
                pg.wait_for_timeout(500)
            dump('screen:' + sc)

        def modal(tag, sel, wait=520):
            ok = pg.evaluate(CLICK % sel)
            pg.wait_for_timeout(wait)
            if pg.evaluate(IS_ON):
                dump('modal:' + tag, "() => document.getElementById('modal').innerText")
                pg.evaluate("() => { try { DS.game.closeModal(); } catch (e) {} }")
                pg.wait_for_timeout(260)
                return True
            out.write('\n\n===== [modal:%s] (열리지 않음 · %s) =====\n' % (tag, sel))
            return False

        # 가이드 시트 → 백과사전
        modal('guidesheet', '[data-act="guidesheet"]')
        pg.evaluate(CLICK % '[data-act="guidesheet"]')
        pg.wait_for_timeout(420)
        pg.evaluate(CLICK % '[data-act="guidebook"]')
        pg.wait_for_timeout(560)
        for t in ['grow', 'trait', 'tactic', 'club', 'tour', 'youth']:
            pg.evaluate("(t) => { const b = document.querySelector('[data-act=\"gbtab\"][data-t=\"' + t + '\"]'); if (b) b.click(); }", t)
            pg.wait_for_timeout(420)
            if pg.evaluate(IS_ON):
                dump('book:' + t, "() => document.getElementById('modal').innerText")
            else:
                out.write('\n\n===== [book:%s] (열리지 않음) =====\n' % t)
        pg.evaluate("() => { try { DS.game.closeModal(); } catch (e) {} }")
        pg.wait_for_timeout(300)

        modal('secretary', '[data-act="secretary"]')
        modal('mail', '[data-act="mailbox"]')
        pg.evaluate("() => { try { DS.Mail.qa.open('notice'); } catch (e) {} }")
        pg.wait_for_timeout(480)
        if pg.evaluate(IS_ON):
            dump('modal:notice', "() => document.getElementById('modal').innerText")
            pg.evaluate("() => { try { DS.game.closeModal(); } catch (e) {} }")
            pg.wait_for_timeout(260)
        modal('player', '[data-act="player"]')
        modal('mgrmodal', '[data-act="mgrmodal"]')
        modal('storyopen', '[data-act="storyopen"]')
        modal('hofopen', '[data-act="hofopen"]')
        modal('retirelist', '[data-act="retirelist"]')
        modal('adsheet', '[data-act="adgold"]')

        if ADMIN:
            pg.evaluate("() => { try { DS.game.qa.admin.set(true); } catch (e) {} }")
            pg.wait_for_timeout(600)
            dump('admin:header')
            pg.evaluate(CLICK % '[data-act="iap"]')
            pg.wait_for_timeout(700)
            dump('admin:shop', "() => { const m = document.getElementById('m-iap'); return m ? m.innerText : '(none)'; }")
            for t in ['gold', 'pass', 'skin', 'club']:
                pg.evaluate("(t) => { const b = document.querySelector('[data-iap=\"tab\"][data-tab=\"' + t + '\"]'); if (b) b.click(); }", t)
                pg.wait_for_timeout(440)
                dump('admin:shop-' + t, "() => { const m = document.getElementById('m-iap'); return m ? m.innerText : '(none)'; }")
            pg.evaluate("(t) => { const b = document.querySelector('[data-iap=\"tab\"][data-tab=\"' + t + '\"]'); if (b) b.click(); }", 'gold')
            pg.wait_for_timeout(420)
            pg.evaluate(CLICK % '[data-iap="buy"]')
            pg.wait_for_timeout(520)
            dump('admin:confirm', "() => { const c = document.getElementById('iap-confirm'); return c ? c.innerText : '(none)'; }")
            pg.evaluate("() => { try { DS.IAP.close(); } catch (e) {} }")
            pg.wait_for_timeout(300)

        br.close()
    out.write('\n\n================ 검출 ================\n')
    for h in hits:
        out.write('%-26s [%s]  %s\n' % h)
    out.write('\n총 %d 건\n' % len(hits))
    out.close()
    print('dump →', path, 'hits:', len(hits))
    for h in hits[:100]:
        print(h[0], '|', h[1], '|', h[2][:160])


main()
