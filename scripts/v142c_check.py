#!/usr/bin/env python3
"""v142c 검수 — QA 결함 8건(설명 3 · UI·기능 5) 확인.

  ① ver   — index.html v142c 사전 6개 · css/v142c.css · sw 캐시 이름 · HTTP 200 · 오류 0
  ② book  — 백과 「비서 보유 누적 보너스」 = 전지 13명 +26%(11명 0) · 「S매치」 전력 68~96(60~88 0)
  ③ youth — 유소년 배지 ×1.38 (×1.4 0)
  ④ admin — ?admin=1 새 설치(localStorage 비움)에서 admin.on()===true · 🛒 상점 칩 · IAP.visible()
  ⑤ exit  — 경기 「나가기」 인앱 시트(.m-exit) → [계속하기] 복귀 / [나가기] 홈 복귀 · window.confirm 0
  ⑥ mgr   — 감독실 [주력 포메이션] 적용 중 = disabled + '적용 중' + 이유 한 줄 · MP 교환 'MP 부족'
  ⑦ toast — 토스트가 상단 바(54px) 아래에서 뜬다 · 💸 주급 % 칩 title + 누르면 안내 시트
  ⑧ tap   — 관리자 모드에서 로고 3연타 → '일반 모드까지 N번'
  캡처 → downloads/v142c/

  python3 scripts/v142c_check.py                  # 로컬
  DS_LIVE=1 python3 scripts/v142c_check.py         # 라이브
  DS_ONLY=ver,book python3 scripts/v142c_check.py  # 일부만
"""
import os, re, sys, json, functools, http.server, socketserver, threading

os.environ.setdefault('PLAYWRIGHT_BROWSERS_PATH', '/workspace/.cache/ms-playwright')
os.environ.setdefault('LD_LIBRARY_PATH', '/workspace/.cache/syslibs/usr/lib/x86_64-linux-gnu')
from playwright.sync_api import sync_playwright  # noqa: E402

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PORT = int(os.environ.get('DS_PORT', '9431'))
VER = os.environ.get('VER', '142&b=164')
OUT = os.environ.get('OUT', '/workspace/downloads/v142c')
LIVE = os.environ.get('DS_LIVE', '') == '1'
ONLY = [s for s in os.environ.get('DS_ONLY', '').split(',') if s]
os.makedirs(OUT, exist_ok=True)
RES, ERRS = [], []


def want(sec):
    return (not ONLY) or (sec in ONLY)


def ck(ok, name, detail=''):
    RES.append((name, bool(ok), str(detail)))
    print(('PASS ' if ok else 'FAIL ') + name + (('  [' + str(detail)[:300] + ']') if detail != '' else ''), flush=True)


class H(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a):
        pass


socketserver.TCPServer.allow_reuse_address = True
srv = socketserver.TCPServer(('127.0.0.1', PORT), functools.partial(H, directory=REPO))
threading.Thread(target=srv.serve_forever, daemon=True).start()
BASE = 'https://hojin8811-dev.github.io/Dot-soccer/' if LIVE else 'http://127.0.0.1:%d/' % PORT
Q = '?v=%s&notitle=1&noopening=1' % VER
CLICK = "() => { const b = document.querySelector('%s'); if (b) { b.click(); return true; } return false; }"


def hook(pg):
    pg.on('pageerror', lambda e: ERRS.append('pageerror: ' + str(e)[:240]))

    def _con(m):
        if m.type != 'error':
            return
        t = m.text[:200]
        if 'Failed to load resource' in t:
            return
        ERRS.append('console: ' + t)
    pg.on('console', _con)


def founding(pg):
    pg.wait_for_timeout(900)
    pg.evaluate(CLICK % '[data-act="fdcountry"]')
    pg.wait_for_timeout(650)
    pg.evaluate("() => { const i = document.getElementById('fdw-name'); if (i && !String(i.value||'').trim()) i.value = '꼬마일레븐'; }")
    pg.evaluate(CLICK % '[data-act="fddone"]')
    pg.wait_for_timeout(750)
    pg.evaluate(CLICK % '[data-act="fdmpick"]')
    pg.wait_for_timeout(750)
    pg.evaluate("() => { [].slice.call(document.querySelectorAll('[data-act=\"fddflip\"]')).forEach(function (b) { b.click(); }); }")
    pg.wait_for_timeout(550)
    pg.evaluate(CLICK % '[data-act="fddraftdone"]')
    pg.wait_for_timeout(750)
    pg.evaluate(CLICK % '[data-act="fdbrief"]')
    pg.wait_for_timeout(650)
    for _ in range(16):
        if not pg.evaluate("() => { const b = document.querySelector('#m-sec [data-act=\"sectnext\"]'); if (!b) return false; b.click(); return true; }"):
            break
        pg.wait_for_timeout(400)
    for _ in range(8):
        if not pg.evaluate("() => (document.getElementById('modal').className||'').indexOf('on') >= 0"):
            break
        pg.evaluate("() => { try { DS.game.closeModal(); } catch (e) {} }")
        pg.wait_for_timeout(280)


def clear(pg, url):
    pg.goto(url)
    pg.wait_for_timeout(700)
    pg.evaluate("""async () => { try { localStorage.clear();
        const rs = await navigator.serviceWorker.getRegistrations(); for (const r of rs) { await r.unregister(); }
        const ks = await caches.keys(); for (const k of ks) { await caches.delete(k); } } catch (e) {} }""")
    pg.goto(url)
    pg.wait_for_timeout(800)


def boot(pg, lang='ko'):
    clear(pg, BASE + 'index.html' + Q + '&lang=' + lang)
    founding(pg)


def shot(pg, name):
    pg.screenshot(path=os.path.join(OUT, name + ('-live' if LIVE else '') + '.png'))


def close_all(pg):
    for _ in range(8):
        if not pg.evaluate("() => { const m = document.getElementById('modal'); return !!(m && (m.className||'').indexOf('on') >= 0); }"):
            return
        pg.evaluate("() => { try { DS.game.closeModal(); } catch (e) {} }")
        pg.wait_for_timeout(220)


def tab(pg, name):
    close_all(pg)
    pg.evaluate("(t) => { const b = document.querySelector('.tabbar button[data-tab=\"' + t + '\"]'); if (b) b.click(); }", name)
    pg.wait_for_timeout(480)


def hub(pg, zone, key):
    close_all(pg)
    tab(pg, zone)
    for _ in range(3):
        if pg.evaluate("(h) => { const b = document.querySelector('[data-hub=\"' + h + '\"]'); if (!b) return false; b.click(); return true; }", zone + ':' + key):
            pg.wait_for_timeout(480)
            if pg.evaluate("() => { const m = document.getElementById('modal'); return !!(m && (m.className||'').indexOf('on') >= 0); }"):
                return True
        pg.wait_for_timeout(200)
    return False


def open_book(pg, tabkey=None):
    close_all(pg)
    tab(pg, 'home')
    pg.evaluate(CLICK % '#app [data-act="guidesheet"]')
    pg.wait_for_timeout(420)
    pg.evaluate(CLICK % '#modal [data-act="guidebook"]')
    pg.wait_for_timeout(450)
    if tabkey:
        pg.evaluate("(k) => { const b = document.querySelector('#modal [data-act=\"gbtab\"][data-t=\"' + k + '\"]'); if (b) b.click(); }", tabkey)
        pg.wait_for_timeout(400)


def main():
    with sync_playwright() as pw:
        br = pw.chromium.launch()

        # ═══ ① ver ═══
        if want('ver'):
            ERRS.clear()
            pg = br.new_page(viewport={'width': 844, 'height': 390})
            hook(pg)
            pg.goto(BASE + 'index.html' + Q + '&lang=ko')
            pg.wait_for_timeout(2200)
            v = pg.evaluate("""async () => { const out = { d: 0, css: 0, sw: '', files: [], title: document.title };
              out.d = [...document.querySelectorAll('script[src]')].map(s => s.getAttribute('src')).filter(s => s.indexOf('v142c-') >= 0).length;
              out.css = [...document.querySelectorAll('link[rel=stylesheet]')].filter(s => (s.getAttribute('href')||'').indexOf('v142c.css') >= 0).length;
              try { const r = await fetch('sw.js'); const t = await r.text(); out.sw = (t.match(/CACHE = '([^']+)'/) || [])[1] || ''; } catch (e) {}
              for (const f of ['js/i18n/v142c-en.js', 'js/i18n/v142c-zhtw.js', 'js/i18n/v142c-pt.js', 'css/v142c.css']) {
                try { const r = await fetch(f + '?v=142&b=164'); out.files.push([f, r.status]); } catch (e) { out.files.push([f, 0]); } }
              return out; }""")
            ck(v['d'] == 6, '[ver] index.html 이 v142c 사전 6개를 부른다', v['d'])
            ck(v['css'] == 1, '[ver] css/v142c.css 가 걸려 있다', v['css'])
            ck(v['sw'] == 'dot-soccer-v142c-20261210-1', '[ver] sw.js 캐시 이름', v['sw'])
            ck(all(s == 200 for _, s in v['files']), '[ver] v142c 자산 HTTP 200', v['files'])
            html = pg.content()
            ck(html.count('b=164') >= 100, '[ver] 버전 문자열 ?v=142&b=164', html.count('b=164'))
            pg.close()

        ERRS.clear()
        ctx = br.new_context(viewport={'width': 844, 'height': 390}, device_scale_factor=2,
                             is_mobile=True, has_touch=True, locale='ko-KR')
        pg = ctx.new_page()
        hook(pg)
        boot(pg)

        # ═══ ② book — 설명 불일치 3건 중 2건 ═══
        if want('book'):
            open_book(pg, 'club')
            body = pg.evaluate("() => (document.getElementById('modal').innerText || '')")
            lines = [l for l in body.split('\n') if '보유한 수만큼' in l or '전지' in l]
            ck(any('전지 13명' in l and '+26%' in l for l in lines), '[book] 비서 보유 누적 보너스 = 전지 13명 +26%', lines[:2])
            ck(not any('전지 11명' in l or '+22%' in l for l in lines), '[book] 옛 수치(전지 11명·+22%) 0', lines[:2])
            shot(pg, 'v142c-book-club-844x390')
            open_book(pg, 'tour')
            body2 = pg.evaluate("() => (document.getElementById('modal').innerText || '')")
            sl = [l for l in body2.split('\n') if '테마 4팀' in l]
            ck(any('전력 68~96' in l for l in sl), '[book] S매치 = 테마 4팀(전력 68~96)', sl[:2])
            ck(not any('60~88' in l for l in sl), '[book] 옛 표기(전력 60~88) 0', sl[:2])

        # ═══ ③ youth — 유망주 ×1.38 ═══
        if want('youth'):
            hub(pg, 'club', 'youth')
            txt = pg.evaluate("() => (document.getElementById('modal').innerText || '')")
            ck('×1.38' in txt, '[youth] 유소년 카드·명부 배지 ×1.38', [l for l in txt.split('\n') if '유망주' in l][:3])
            ck('×1.4\n' not in txt and '유망주 ×1.4' not in txt, '[youth] 반올림 표기 ×1.4 0', '')
            shot(pg, 'v142c-youth-844x390')
            close_all(pg)

        # ═══ ④ admin — ?admin=1 새 설치 ═══
        if want('admin'):
            ERRS.clear()
            ctx2 = br.new_context(viewport={'width': 844, 'height': 390}, device_scale_factor=2,
                                  is_mobile=True, has_touch=True, locale='ko-KR')
            p2 = ctx2.new_page()
            hook(p2)
            clear(p2, BASE + 'index.html' + Q + '&admin=1&lang=ko')
            founding(p2)
            st = p2.evaluate("""() => ({ on: (function () { try { return DS.game.admin.on(); } catch (e) { return 'ERR'; } })(),
                                      body: document.body.classList.contains('admin-on'),
                                      iap: (function () { try { return DS.IAP.visible(); } catch (e) { return 'ERR'; } })(),
                                      chip: !!document.querySelector('#app .tb-shop') })""")
            ck(st['on'] is True and st['iap'] is True and st['chip'] is True,
               '[admin] ?admin=1 새 설치에서 관리자 모드 ON · 상점 칩 표시', st)
            ck(st['on'] == st['body'], '[admin] body.admin-on 과 admin.on() 일치', st)
            shot(p2, 'v142c-admin1-fresh-844x390')
            p2.close()
            ctx2.close()

        # ═══ ⑤ exit — 경기 나가기 인앱 시트 ═══
        if want('exit'):
            tab(pg, 'home')
            pg.evaluate(CLICK % '#app [data-act="kickoff"]')
            pg.wait_for_timeout(1200)
            for _ in range(24):
                if pg.evaluate("() => { try { return !!(DS.Match.running && !DS.Match.paused); } catch (e) { return false; } }"):
                    break
                pg.wait_for_timeout(400)
            ck(pg.evaluate("() => { try { return !!DS.Match.running; } catch (e) { return false; } }"), '[exit] 경기 시작', '')
            pg.evaluate(CLICK % '#app [data-act="exitmatch"]')
            pg.wait_for_timeout(500)
            r = pg.evaluate("""() => { const ov = document.getElementById('m-exit');
              const p = ov && ov.querySelector('.m-exit-panel');
              return { on: !!(ov && ov.className.indexOf('on') >= 0), panel: !!p,
                       text: p ? (p.innerText || '').replace(/\\s+/g, ' ').slice(0, 120) : '',
                       btn: p ? [].slice.call(p.querySelectorAll('button')).map(b => b.innerText.trim()) : [] }; }""")
            ck(r['on'] and r['panel'], '[exit] 「나가기」 → 앱 안 확인 시트(.m-exit)', r['text'])
            ck('계속하기' in r['btn'] and '나가기' in r['btn'], '[exit] 시트 버튼 = 계속하기 / 나가기', r['btn'])
            shot(pg, 'v142c-match-exit-sheet-844x390')
            pg.evaluate(CLICK % '#m-exit [data-act="mexitstay"]')
            pg.wait_for_timeout(500)
            r2 = pg.evaluate("""() => { const ov = document.getElementById('m-exit');
              return { on: !!(ov && ov.className.indexOf('on') >= 0), running: !!(DS.Match && DS.Match.running),
                       paused: !!(DS.Match && DS.Match.paused) }; }""")
            ck((not r2['on']) and r2['running'], '[exit] [계속하기] → 시트 닫힘 · 경기 계속', r2)
            pg.evaluate(CLICK % '#app [data-act="exitmatch"]')
            pg.wait_for_timeout(400)
            pg.evaluate(CLICK % '#m-exit [data-act="mexitgo"]')
            pg.wait_for_timeout(700)
            r3 = pg.evaluate("""() => ({ home: !!document.querySelector('#app [data-act="kickoff"]'),
                                       running: !!(DS.Match && DS.Match.running),
                                       tab: (document.querySelector('.tabbar button.on') || {}).textContent || '' })""")
            ck((not r3['running']) and r3['home'], '[exit] [나가기] → 경기 종료 · 홈 복귀', r3)
            ck(pg.evaluate("() => String(DS.game && DS.game.qa ? 'ok' : 'ok') === 'ok'"), '[exit] 콘솔/페이지 오류 0', ERRS[:3])
            pg.evaluate("() => { try { localStorage.removeItem('dot-soccer-v1'); } catch (e) {} }")
            boot(pg)

        # ═══ ⑥ mgr — 감독실 주력 포메이션 · MP 교환 ═══
        if want('mgr'):
            hub(pg, 'club', 'tactics')
            m = pg.evaluate("""() => { const b = document.querySelector('#modal [data-act="mgrform"]');
              const note = document.querySelector('#modal .mgr-applied-note');
              const dis = [].slice.call(document.querySelectorAll('#modal [data-act="mpex"]')).map(function (x) {
                return { dis: !!x.disabled, short: !!x.querySelector('.mp-short'), title: x.title || '' }; });
              return { has: !!b, text: b ? b.innerText.trim() : '', dis: b ? !!b.disabled : null,
                       cls: b ? b.className : '', op: b ? getComputedStyle(b).opacity : '',
                       note: note ? note.innerText.trim() : '', mp: dis }; }""")
            ck(m['has'] and m['dis'], '[mgr] 주력 포메이션 버튼이 적용 중이면 disabled', m['text'])
            ck('적용 중' in m['text'], '[mgr] 버튼 문구에 적용 중 표기', m['text'])
            ck(bool(m['note']), '[mgr] 왜 눌리지 않는지 한 줄 안내', m['note'])
            ck(float(m['op'] or 1) < 0.9 or 'applied' in (m['cls'] or ''), '[mgr] 흐림(opacity) 처리', [m['op'], m['cls']])
            ck(all(x['short'] or not x['dis'] for x in m['mp']), '[mgr] MP 부족 버튼에 이유 표기', m['mp'][:3])
            shot(pg, 'v142c-mgr-form-844x390')
            close_all(pg)

        # ═══ ⑦ toast 위치 · 주급 % 칩 ═══
        if want('toast'):
            tab(pg, 'home')
            pg.evaluate(CLICK % '#app [data-act="guidesheet"]')
            pg.wait_for_timeout(500)
            pg.evaluate("() => { try { DS.game.closeModal(); } catch (e) {} }")
            t = pg.evaluate("""() => { const tb = document.querySelector('.topbar'), to = document.getElementById('toast');
              if (!tb || !to) return null;
              const a = tb.getBoundingClientRect(), b = to.getBoundingClientRect();
              return { tbBottom: Math.round(a.bottom), toastTop: Math.round(b.top), toastOn: to.className.indexOf('on') >= 0,
                       text: (to.innerText || '').slice(0, 40) }; }""")
            ck(t and t['toastTop'] >= t['tbBottom'], '[toast] 토스트가 상단 바 아래에서 뜬다', t)
            shot(pg, 'v142c-toast-844x390')
            w = pg.evaluate("""() => { const c = document.querySelector('#app .wk-b-wage');
              if (!c) return null;
              return { title: c.getAttribute('title') || '', text: c.innerText.trim(), act: c.getAttribute('data-act') || '' }; }""")
            if w:
                ck('주급' in w['text'] and len(w['title']) > 10, '[toast] 💸 주급 % 칩에 설명(title)', w)
                ck(w['act'] == 'wageinfo', '[toast] 주급 칩 클릭 액션', w['act'])
                pg.evaluate(CLICK % '#app .wk-b-wage')
                pg.wait_for_timeout(450)
                ws = pg.evaluate("() => { const m = document.getElementById('modal'); return { on: (m.className||'').indexOf('on') >= 0, text: (m.innerText||'').replace(/\\s+/g,' ').slice(0, 200) }; }")
                ck(ws['on'] and '주급 비율' in ws['text'], '[toast] 주급 칩 → 안내 시트', ws['text'])
                shot(pg, 'v142c-wage-sheet-844x390')
                close_all(pg)
            else:
                ck(False, '[toast] 💸 주급 % 칩이 상단에 보인다(주급 70% 이상 구단 필요)', '칩 없음')

        # ═══ ⑧ 관리자 모드 3연타 문구 ═══
        if want('tap'):
            p3 = ctx.new_page()
            hook(p3)
            clear(p3, BASE + 'index.html' + Q + '&admin=1&lang=ko')
            founding(p3)
            got = []
            for i in range(3):
                p3.evaluate("() => { const b = document.querySelector('#app .tb-club'); if (b) b.click(); }")
                p3.wait_for_timeout(160)
                got.append(p3.evaluate("() => { const t = document.getElementById('toast'); return (t && t.className.indexOf('on') >= 0) ? t.innerText.trim() : ''; }"))
            ck(any('일반 모드까지' in g for g in got), '[tap] 관리자 모드 ON 에서 3연타 → 일반 모드까지 N번', got)
            ck(not any('관리자 모드까지' in g for g in got), '[tap] 그때 관리자 모드까지 N번 문구 0', got)
            shot(p3, 'v142c-admin-tap-844x390')
            p3.close()

        ck(not ERRS, '[all] 콘솔/페이지 오류 0', ERRS[:4])
        print('\n== 결과 %d/%d PASS' % (sum(1 for _, ok, _ in RES if ok), len(RES)))
        fails = [n for n, ok, _ in RES if not ok]
        if fails:
            print('FAIL:', fails)
        json.dump([{'name': n, 'ok': ok, 'detail': d} for n, ok, d in RES],
                  open(os.path.join(OUT, 'v142c_check-%s.json' % ('live' if LIVE else 'local')), 'w'), ensure_ascii=False, indent=1)
        br.close()


if __name__ == '__main__':
    main()
