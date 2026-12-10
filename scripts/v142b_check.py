#!/usr/bin/env python3
"""v142b 검수 — 유저용 문구 정리(버전·테스트·내부 어휘 분리) 확인.

  ① 자산 — index.html v142b 사전 6개 · sw 캐시 이름 · HTTP 200 · 콘솔 오류 0
  ② 문서 제목 — 7개 언어 모두 버전·패치 내역 없음
  ③ 공지·우편 — 제목 3건에서 버전 코드 0
  ④ 백과사전 — 6탭 전체에서 버전 코드·패치노트 어휘 0
  ⑤ 비서실 — '준비 중'·버전 코드 0
  ⑥ 광고 시트(일반) — '테스트 광고' 0 / 관리자 — 유지
  ⑦ 유저 대전 광장 — '목/로컬' 0, '서버 주소' 는 관리자만
  ⑧ 상점(관리자) — '테스트 기간 · 관리자 전용' 유지 · 'AndroidAds' 0
  ⑨ 7개 언어 — 바뀐 문구가 번역되어 한글 잔여 0
  ⑩ WIP 안내(정적) — '테스트 기간 개편/세이브 정리' 0
  캡처 → downloads/v142b/

  python3 scripts/v142b_check.py            # 로컬
  DS_LIVE=1 python3 scripts/v142b_check.py   # 라이브
  DS_ONLY=copy python3 scripts/v142b_check.py
"""
import os, re, sys, functools, http.server, socketserver, threading

os.environ.setdefault('PLAYWRIGHT_BROWSERS_PATH', '/workspace/.cache/ms-playwright')
os.environ.setdefault('LD_LIBRARY_PATH', '/workspace/.cache/syslibs/usr/lib/x86_64-linux-gnu')
from playwright.sync_api import sync_playwright  # noqa: E402

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PORT = int(os.environ.get('DS_PORT', '9402'))
VER = os.environ.get('VER', '142&b=163')
OUT = os.environ.get('OUT', '/workspace/downloads/v142b')
LIVE = os.environ.get('DS_LIVE', '') == '1'
ONLY = [s for s in os.environ.get('DS_ONLY', '').split(',') if s]
os.makedirs(OUT, exist_ok=True)
RES, ERRS = [], []
VERRX = re.compile(r'(?<![A-Za-z0-9_])v\d{2,3}[a-z]?(?![A-Za-z0-9_])')


def want(sec):
    return (not ONLY) or (sec in ONLY)


def ck(ok, name, detail=''):
    RES.append((name, bool(ok), str(detail)))
    print(('PASS ' if ok else 'FAIL ') + name + (('  [' + str(detail)[:280] + ']') if detail != '' else ''), flush=True)


class H(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a):
        pass


socketserver.TCPServer.allow_reuse_address = True
srv = socketserver.TCPServer(('127.0.0.1', PORT), functools.partial(H, directory=REPO))
threading.Thread(target=srv.serve_forever, daemon=True).start()
BASE = 'https://hojin8811-dev.github.io/Dot-soccer/' if LIVE else 'http://127.0.0.1:%d/' % PORT
Q = '?v=%s&notitle=1&noopening=1&lang=ko' % VER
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
        if not pg.evaluate("() => { const b = document.querySelector('#m-sec [data-act=\"sectnext\"]'); if (!b) return false; b.click(); return true; }"):
            break
        pg.wait_for_timeout(430)
    for _ in range(8):
        if not pg.evaluate("() => (document.getElementById('modal').className||'').indexOf('on') >= 0"):
            break
        pg.evaluate("() => { try { DS.game.closeModal(); } catch (e) {} }")
        pg.wait_for_timeout(300)


def boot(pg):
    pg.goto(BASE + 'index.html' + Q)
    pg.wait_for_timeout(800)
    pg.evaluate("""async () => { try { localStorage.clear();
        const rs = await navigator.serviceWorker.getRegistrations(); for (const r of rs) { await r.unregister(); }
        const ks = await caches.keys(); for (const k of ks) { await caches.delete(k); } } catch (e) {} }""")
    pg.goto(BASE + 'index.html' + Q)
    founding(pg)


def shot(pg, name):
    pg.screenshot(path=os.path.join(OUT, name + ('-live' if LIVE else '') + '.png'))


def main():
    with sync_playwright() as pw:
        br = pw.chromium.launch()

        # ═══ ① 자산 ═══
        if want('ver'):
            ERRS.clear()
            pg = br.new_page(viewport={'width': 844, 'height': 390})
            hook(pg)
            pg.goto(BASE + 'index.html' + Q)
            pg.wait_for_timeout(2400)
            v = pg.evaluate("""async () => { const out = { d: 0, sw: '', files: [], title: document.title };
              out.d = [...document.querySelectorAll('script[src]')].map(s => s.getAttribute('src')).filter(s => s.indexOf('v142b-') >= 0).length;
              try { const r = await fetch('sw.js'); const t = await r.text(); out.sw = (t.match(/CACHE = '([^']+)'/) || [])[1] || ''; } catch (e) {}
              for (const f of ['js/i18n/v142b-en.js', 'js/i18n/v142b-zhtw.js', 'js/i18n/v142b-pt.js']) {
                try { const r = await fetch(f + '?v=142&b=163'); out.files.push([f, r.status]); } catch (e) { out.files.push([f, 0]); } }
              return out; }""")
            ck(v['d'] == 6, '[ver] index.html 이 v142b 사전 6개를 부른다', v['d'])
            ck(v['sw'] == 'dot-soccer-v142c-20261210-1', '[ver] sw.js 캐시 이름', v['sw'])
            ck(all(s == 200 for _, s in v['files']), '[ver] v142b 자산 HTTP 200', v['files'])
            ck(not VERRX.search(v['title']), '[ver] 문서 제목에 버전 코드 0', v['title'])
            ck(not ERRS, '[ver] 콘솔/페이지 오류 0', ERRS[:3])
            pg.close()

        ERRS.clear()
        ctx = br.new_context(viewport={'width': 844, 'height': 390})
        pg = ctx.new_page()
        hook(pg)
        boot(pg)

        # ═══ ② 문서 제목 7개 언어 ═══
        if want('title'):
            got = {}
            for lang in ['ko', 'en', 'ja', 'zh-TW', 'vi', 'es', 'pt']:
                t = pg.evaluate("(l) => { try { DS.I18N.setLang(l); } catch (e) {} return document.title; }", lang)
                got[lang] = t
            bad = {k: v for k, v in got.items() if VERRX.search(v or '') or ('—' not in (v or ''))}
            ck(not bad, '[title] 7개 언어 제목이 게임 이름 + 장르(버전·패치 내역 없음)', got)
            pg.evaluate("() => { try { DS.I18N.setLang('ko'); } catch (e) {} }")
            pg.wait_for_timeout(300)

        # ═══ ③ 우편함 · 공지 ═══
        if want('notice'):
            pg.evaluate("() => { try { DS.Mail.qa.open('notice'); } catch (e) {} }")
            pg.wait_for_timeout(500)
            n = pg.evaluate("""() => { const m = document.getElementById('modal');
              return { on: (m.className||'').indexOf('on') >= 0,
                docs: [].slice.call(m.querySelectorAll('.mb-doc b')).map(function (b) { return b.textContent; }),
                body: m.innerText }; }""")
            ck(n['on'] and len(n['docs']) == 4, '[notice] 공지 4건', n['docs'])
            ck(not any(VERRX.search(t or '') for t in n['docs']), '[notice] 공지 제목에 버전 코드 0', n['docs'])
            ck('(v142)' not in n['body'] and 'v141e' not in n['body'] and 'v141 ' not in n['body'], '[notice] 본문에 버전 코드 0', n['body'][:120])
            ck('모달 문구' not in n['body'], '[notice] 개발자 말투("모달 문구") 0', '')
            shot(pg, 'v142b-notice-844x390')
            pg.evaluate("() => { try { DS.game.closeModal(); } catch (e) {} }")
            pg.wait_for_timeout(250)
            pg.evaluate(CLICK % '[data-act="mailbox"]')
            pg.wait_for_timeout(420)
            shot(pg, 'v142b-mail-844x390')
            pg.evaluate("() => { try { DS.game.closeModal(); } catch (e) {} }")
            pg.wait_for_timeout(250)

        # ═══ ④ 백과사전 6탭 ═══
        if want('book'):
            pg.evaluate(CLICK % '[data-act="guidesheet"]')
            pg.wait_for_timeout(420)
            pg.evaluate(CLICK % '[data-act="guidebook"]')
            pg.wait_for_timeout(560)
            texts = {}
            for t in ['grow', 'trait', 'tactic', 'club', 'tour', 'youth']:
                pg.evaluate("(t) => { const b = document.querySelector('[data-act=\"gbtab\"][data-t=\"' + t + '\"]'); if (b) b.click(); }", t)
                pg.wait_for_timeout(380)
                texts[t] = pg.evaluate("() => document.getElementById('modal').innerText")
                if t == 'club':
                    shot(pg, 'v142b-book-club-844x390')
            allt = '\n'.join(texts.values())
            ck(not VERRX.search(allt), '[book] 6탭 전체 버전 코드 0', (VERRX.search(allt) or [''])[0])
            bad = [w for w in ['예전', '정리했습니다', '정리됐습니다', '페이로드', '판정식', '세이브 원본', '서버 URL', '오프라인 목'] if w in allt]
            ck(not bad, '[book] 패치노트·개발 어휘 0', bad)
            pg.evaluate("() => { try { DS.game.closeModal(); } catch (e) {} }")
            pg.wait_for_timeout(250)

        # ═══ ⑤ 비서실 ═══
        if want('sec'):
            pg.evaluate(CLICK % '[data-act="secretary"]')
            pg.wait_for_timeout(560)
            s = pg.evaluate("() => document.getElementById('modal').innerText")
            ck('준비 중' not in s, '[sec] "준비 중" 0', '')
            ck(not VERRX.search(s), '[sec] 버전 코드 0', (VERRX.search(s) or [''])[0])
            ck('스페셜 비서' in s, '[sec] 스페셜 비서 안내 유지', '')
            shot(pg, 'v142b-secretary-844x390')
            pg.evaluate("() => { try { DS.game.closeModal(); } catch (e) {} }")
            pg.wait_for_timeout(250)

        # ═══ ⑥ 광고 시트(일반 ↔ 관리자) ═══
        if want('ad'):
            pg.evaluate(CLICK % '[data-act="adsheet"]')
            pg.wait_for_timeout(460)
            u = pg.evaluate("() => document.getElementById('modal').innerText")
            ck('테스트' not in u, '[ad] 일반 유저 광고 안내에 "테스트" 0', u[:80])
            ck('광고를 끝까지 보면' in u, '[ad] 일반 유저 광고 안내 문구', '')
            pg.evaluate("() => { try { DS.game.closeModal(); } catch (e) {} }")
            pg.wait_for_timeout(250)
            pg.evaluate("() => { try { DS.game.admin.set(true); } catch (e) {} }")
            pg.wait_for_timeout(500)
            pg.evaluate(CLICK % '[data-act="adsheet"]')
            pg.wait_for_timeout(460)
            a = pg.evaluate("() => document.getElementById('modal').innerText")
            ck('테스트 광고' in a, '[ad] 관리자에게는 테스트 광고 안내 유지', a[:80])
            pg.evaluate("() => { try { DS.game.closeModal(); } catch (e) {} }")
            pg.wait_for_timeout(250)
            shot(pg, 'v142b-admin-header-844x390')

        # ═══ ⑦ 유저 대전 광장 ═══
        if want('plaza'):
            # 광장 카드는 S매치 → 주간 챌린지 아레나 안에 있다
            pg.evaluate("() => { const b = document.querySelector('.tabbar button[data-tab=\"smatch\"]'); if (b) b.click(); }")
            pg.wait_for_timeout(650)
            pg.evaluate(CLICK % '[data-hub="smatch:arena"]')
            pg.wait_for_timeout(800)
            txt = pg.evaluate("() => { const m = document.getElementById('modal'); return ((m.className||'').indexOf('on') >= 0 ? m.innerText : (document.getElementById('main')||document.body).innerText); }")
            has = ('유저 대전 광장' in txt)
            ck(has, '[plaza] 광장 카드가 화면에 있다', has)
            ck('오프라인 목' not in txt and '로컬' not in txt and 'Cloudflare' not in txt, '[plaza] 목/로컬/Cloudflare 0', '')
            btn = pg.evaluate("() => !!document.querySelector('[data-act=\"v107pvpurl\"]')")
            ck(btn, '[plaza] 관리자 모드에서 [서버 주소] 노출', btn)
            if has:
                pg.evaluate("() => { const b = document.querySelector('[data-act=\"v107plazareg\"]'); if (b) b.scrollIntoView({ block: 'center' }); }")
                pg.wait_for_timeout(350)
                shot(pg, 'v142b-plaza-admin-844x390')
            pg.evaluate("() => { try { DS.game.closeModal(); } catch (e) {} }")
            pg.evaluate("() => { try { DS.game.admin.set(false); } catch (e) {} }")
            pg.wait_for_timeout(450)
            pg.evaluate(CLICK % '[data-hub="smatch:arena"]')
            pg.wait_for_timeout(800)
            btn2 = pg.evaluate("() => !!document.querySelector('[data-act=\"v107pvpurl\"]')")
            txt2 = pg.evaluate("() => { const m = document.getElementById('modal'); return ((m.className||'').indexOf('on') >= 0 ? m.innerText : ''); }")
            ck(not btn2, '[plaza] 일반 유저에게 [서버 주소] 숨김', btn2)
            ck('연습 모드' in txt2 and '오프라인 목' not in txt2, '[plaza] 일반 유저 카드 = 연습 모드 문구', txt2[:100])
            if has:
                pg.evaluate("() => { const b = document.querySelector('[data-act=\"v107plazareg\"]'); if (b) b.scrollIntoView({ block: 'center' }); }")
                pg.wait_for_timeout(350)
                shot(pg, 'v142b-plaza-user-844x390')
            pg.evaluate("() => { try { DS.game.closeModal(); } catch (e) {} }")
            pg.wait_for_timeout(250)

        # ═══ ⑧ 상점(관리자) ═══
        if want('shop'):
            pg.evaluate("() => { try { DS.game.admin.set(true); } catch (e) {} }")
            pg.wait_for_timeout(500)
            pg.evaluate(CLICK % '[data-act="iap"]')
            pg.wait_for_timeout(700)
            sh = pg.evaluate("() => { const m = document.getElementById('m-iap'); return m ? m.innerText : ''; }")
            ck('테스트 기간 · 관리자 전용' in sh, '[shop] 관리자 전용 배지 유지', '')
            ck('AndroidAds' not in sh and '브리지' not in sh, '[shop] 개발 용어(AndroidAds·브리지) 0', '')
            pg.evaluate("(t) => { const b = document.querySelector('[data-iap=\"tab\"][data-tab=\"' + t + '\"]'); if (b) b.click(); }", 'sec')
            pg.wait_for_timeout(420)
            sec = pg.evaluate("() => document.getElementById('m-iap').innerText")
            ck(not VERRX.search(sec), '[shop] 스페셜 비서 탭 버전 코드 0', (VERRX.search(sec) or [''])[0])
            shot(pg, 'v142b-shop-sec-admin-844x390')
            pg.evaluate("() => { try { DS.IAP.close(); } catch (e) {} }")
            pg.wait_for_timeout(300)
            pg.evaluate("() => { try { DS.game.admin.set(false); } catch (e) {} }")
            pg.wait_for_timeout(400)

        # ═══ ⑨ 7개 언어 — 바뀐 문구 번역 확인 ═══
        if want('i18n'):
            got = {}
            for lang in ['en', 'ja', 'zh-TW', 'vi', 'es', 'pt']:
                got[lang] = pg.evaluate("""(l) => { try { DS.I18N.setLang(l); } catch (e) {}
                  var T = DS.I18N.t;
                  return { key: T('📬 우편함과 공지가 열렸습니다'),
                           pitch: T('⚽ 경기장과 전술판을 다듬었습니다'),
                           staff: T('👩‍💼 새 비서 2명과 8가지 특별 장면'),
                           sec: T('스페셜 비서는 누구나 경기 수익 +5%(신규 2명은 +8%)가 늘 켜지고, 저마다 개성 효과가 붙습니다(신규 2명은 2줄). 포메이션과 상관없이 항상 적용됩니다. 보유한 스페셜 비서 수만큼 경기 수익·경기 EXP가 한 명당 +2%씩 더 누적됩니다(장착한 비서와 별개). 기본 비서(강준호)는 무료입니다.') }; }""", lang)
            hangul = re.compile(r'[\uac00-\ud7a3]')
            bad = {l: v for l, v in got.items() if any(hangul.search(str(x)) for x in v.values())}
            ck(not bad, '[i18n] 6개 언어 — 바뀐 문구 번역(한글 잔여 0)', bad or got['en']['key'])
            pg.evaluate("() => { try { DS.I18N.setLang('en'); } catch (e) {} }")
            pg.wait_for_timeout(400)
            pg.evaluate("() => { try { DS.Mail.qa.open('notice'); } catch (e) {} }")
            pg.wait_for_timeout(500)
            en = pg.evaluate("() => document.getElementById('modal').innerText")
            ck('📬 Mailbox and notices are open' in en, '[i18n] 영어 공지 제목 반영', en[:80])
            shot(pg, 'v142b-notice-en-844x390')
            pg.evaluate("() => { try { DS.game.closeModal(); } catch (e) {} }")
            pg.wait_for_timeout(250)
            pg.evaluate("() => { try { DS.I18N.setLang('zh-TW'); } catch (e) {} }")
            pg.wait_for_timeout(400)
            pg.evaluate("() => { try { DS.Mail.qa.open('notice'); } catch (e) {} }")
            pg.wait_for_timeout(500)
            zt = pg.evaluate("() => document.getElementById('modal').innerText")
            ck('📬 信箱與公告已開放' in zt, '[i18n] 번체 공지 제목 반영', zt[:80])
            shot(pg, 'v142b-notice-zhtw-844x390')
            pg.evaluate("() => { try { DS.game.closeModal(); } catch (e) {} }")
            pg.evaluate("() => { try { DS.I18N.setLang('ko'); } catch (e) {} }")
            pg.wait_for_timeout(300)

        # ═══ ⑩ WIP 안내(정적) ═══
        if want('wip'):
            src = open(os.path.join(REPO, 'js', 'game.js'), encoding='utf-8').read()
            ck('wip-tag\">테스트 기간 개편' not in src and 'wip-h\">세이브 정리 안내' not in src, '[wip] 안내 카드에 "테스트 기간 개편/세이브 정리" 0', '')
            ck('업데이트 안내' in src and '구단을 새로 시작합니다' in src, '[wip] 새 안내 문구(업데이트 안내 · 구단을 새로 시작합니다)', '')

        ck(not ERRS, '[err] 전체 콘솔/페이지 오류 0', ERRS[:3])
        br.close()

    ok = sum(1 for _, p, _ in RES if p)
    print('\n=== %d/%d PASS ===' % (ok, len(RES)))
    for n, p, d in RES:
        if not p:
            print('  FAIL', n, d[:200])
    sys.exit(0 if ok == len(RES) else 1)


main()
