#!/usr/bin/env python3
"""v142b — 건물(허브) 시트 전수 텍스트 덤프 + 내부 문구 검출.

  python3 scripts/v142b_crawl.py       # club·shop·smatch 모든 건물 시트를 열어 텍스트를 모은다
  → /workspace/tmp142b/crawl.txt
"""
import os, re, functools, http.server, socketserver, threading

os.environ.setdefault('PLAYWRIGHT_BROWSERS_PATH', '/workspace/.cache/ms-playwright')
os.environ.setdefault('LD_LIBRARY_PATH', '/workspace/.cache/syslibs/usr/lib/x86_64-linux-gnu')
from playwright.sync_api import sync_playwright  # noqa: E402

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PORT = 9403
OUT = '/workspace/tmp142b'
Q = '?v=142&b=163&notitle=1&noopening=1&lang=ko'


class H(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a):
        pass


socketserver.TCPServer.allow_reuse_address = True
srv = socketserver.TCPServer(('127.0.0.1', PORT), functools.partial(H, directory=REPO))
threading.Thread(target=srv.serve_forever, daemon=True).start()
BASE = 'http://127.0.0.1:%d/' % PORT
CLICK = "() => { const b = document.querySelector('%s'); if (b) { b.click(); return true; } return false; }"

TOKENS = [
    ('VER', re.compile(r'(?<![A-Za-z0-9_])v\d{2,3}[a-z]?(?![A-Za-z0-9_])')),
    ('테스트', re.compile(r'테스트|시범|베타|가짜')),
    ('목업', re.compile(r'목업|목으로|mock|placeholder|dummy', re.I)),
    ('내부', re.compile(r'브리지|QA|디버그|debug|관리자|어드민|admin|로컬|local|심사|저장소|커밋|스키마|마이그레이션|페이로드|판정식|엔진|함수', re.I)),
    ('계획', re.compile(r'순차\s*업데이트|추후\s*(?:오픈|공개|추가|업데이트|지원)|오픈\s*예정|공개\s*예정|출시\s*예정|업데이트\s*예정|준비\s*중|개발\s*중|미구현|미완성|향후|차기\s*버전|다음\s*버전')),
    ('패치노트', re.compile(r'예전|옛 세이브|정리했습니다|정리됐습니다|삭제|폐지|기존 \d+종')),
]

ZONES = {'club': ['tactics', 'medical', 'youth', 'training', 'hof', 'office'],
         'shop': ['nego', 'scout', 'out'],
         'smatch': ['stadium', 'arena', 'hall']}


def main():
    out = open(os.path.join(OUT, 'crawl.txt'), 'w', encoding='utf-8')
    hits = []
    with sync_playwright() as pw:
        br = pw.chromium.launch()
        pg = br.new_page(viewport={'width': 844, 'height': 390})
        ERRS = []
        pg.on('pageerror', lambda e: ERRS.append(str(e)[:200]))
        pg.goto(BASE + 'index.html' + Q)
        pg.wait_for_timeout(800)
        pg.evaluate("async () => { try { localStorage.clear(); } catch (e) {} }")
        pg.goto(BASE + 'index.html' + Q)
        pg.wait_for_timeout(900)
        pg.evaluate(CLICK % '[data-act="fdcountry"]')
        pg.wait_for_timeout(600)
        pg.evaluate("() => { const i = document.getElementById('fdw-name'); if (i && !i.value) i.value = '꼬마일레븐'; }")
        pg.evaluate(CLICK % '[data-act="fddone"]')
        pg.wait_for_timeout(700)
        pg.evaluate(CLICK % '[data-act="fdmpick"]')
        pg.wait_for_timeout(700)
        pg.evaluate("() => { [].slice.call(document.querySelectorAll('[data-act=\"fddflip\"]')).forEach(function (b) { b.click(); }); }")
        pg.wait_for_timeout(500)
        pg.evaluate(CLICK % '[data-act="fddraftdone"]')
        pg.wait_for_timeout(700)
        pg.evaluate(CLICK % '[data-act="fdbrief"]')
        pg.wait_for_timeout(700)
        for _ in range(16):
            if not pg.evaluate("() => { const b = document.querySelector('#m-sec [data-act=\"sectnext\"]'); if (!b) return false; b.click(); return true; }"):
                break
            pg.wait_for_timeout(400)
        for _ in range(8):
            if not pg.evaluate("() => (document.getElementById('modal').className||'').indexOf('on') >= 0"):
                break
            pg.evaluate("() => { try { DS.game.closeModal(); } catch (e) {} }")
            pg.wait_for_timeout(250)

        for tab, zone in [('club', 'club'), ('shop', 'shop'), ('smatch', 'smatch')]:
            pg.evaluate("(t) => { const b = document.querySelector('.tabbar button[data-tab=\"' + t + '\"]'); if (b) b.click(); }", tab)
            pg.wait_for_timeout(700)
            for k in ZONES[zone]:
                ok = pg.evaluate(CLICK % ('[data-hub="%s:%s"]' % (zone, k)))
                pg.wait_for_timeout(750)
                txt = pg.evaluate("() => { const m = document.getElementById('modal'); return ((m.className||'').indexOf('on') >= 0 ? m.innerText : ''); }")
                out.write('\n\n===== [hub:%s:%s] %s =====\n' % (zone, k, '' if ok else '(버튼 없음)'))
                out.write(txt)
                for line in txt.split('\n'):
                    s = line.strip()
                    if not s:
                        continue
                    why = [n for n, rx in TOKENS if rx.search(s)]
                    if why:
                        hits.append((zone + ':' + k, ','.join(why), s[:220]))
                pg.evaluate("() => { try { DS.game.closeModal(); } catch (e) {} }")
                pg.wait_for_timeout(300)
        br.close()
    out.write('\n\n================ 검출 ================\n')
    for h in hits:
        out.write('%-16s [%s]  %s\n' % h)
    out.write('\n총 %d 건 / 오류 %d\n' % (len(hits), len(ERRS)))
    out.close()
    print('crawl →', os.path.join(OUT, 'crawl.txt'), 'hits', len(hits), 'errs', len(ERRS))
    for h in hits:
        print(h[0], '|', h[1], '|', h[2][:170])


main()
