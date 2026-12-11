#!/usr/bin/env python3
"""v145 검수 — 844×390 실제 버튼 클릭.

  A ver    — index.html v145 사전 6 · css/v145.css · sw 캐시 · 자산 200 · 오류 0
  B ad     — 보상형 광고 금화 500(600 → 500 원복) · 라벨/백과 표기 · en 라벨
  C ladder — 감독 승급 사다리: 2부 우승 → 은 · 1부 우승 → 금(카드 한도 4 → 5)
  D gift   — 최초 2부 우승 금카드 1명: 만석(18/18) → 1명 방출 후 영입 · 1회 한정
  E boost  — MP 12 승부처 1경기 부스트 켜기 → 페이로드 +15/−5 → 킥오프에서 1회 발동 후 해제
  F nego   — 이적 창 매물 갱신/마감 때 열려 있던 협상 시트가 닫히지 않는다

  python3 scripts/v145_check.py            # 로컬
  DS_ONLY=ver,ad python3 scripts/v145_check.py
"""
import os, json, functools, http.server, socketserver, threading

os.environ.setdefault('PLAYWRIGHT_BROWSERS_PATH', '/workspace/pwbrowsers')
os.environ.setdefault('LD_LIBRARY_PATH', '/workspace/.cache/syslibs/usr/lib/x86_64-linux-gnu')
from playwright.sync_api import sync_playwright  # noqa: E402

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PORT = int(os.environ.get('DS_PORT', '9485'))
VER = os.environ.get('VER', '145&b=168')
OUT = os.environ.get('OUT', '/workspace/work/v145/shots')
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
LIVE = os.environ.get('DS_LIVE', '') == '1'
BASE = 'https://hojin8811-dev.github.io/Dot-soccer/' if LIVE else 'http://127.0.0.1:%d/' % PORT
Q = '?v=%s&notitle=1&noopening=1' % VER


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


def clk(pg, sel, wait=550):
    ok = pg.evaluate("(s) => { const b = document.querySelector(s); if (b) { b.click(); return true; } return false; }", sel)
    pg.wait_for_timeout(wait)
    return ok


def closeall(pg, n=6):
    for _ in range(n):
        if not pg.evaluate("() => (document.getElementById('modal').className||'').indexOf('on') >= 0"):
            break
        pg.evaluate("() => { try { DS.game.closeModal(); } catch (e) {} }")
        pg.wait_for_timeout(220)
    for _ in range(4):
        if not pg.evaluate("() => { const s = document.getElementById('m-sec'); return !!(s && s.classList.contains('on')); }"):
            break
        clk(pg, '#m-sec [data-act="secclose"]', 500)


def clear(pg, url, w=844, h=390):
    """새 컨텍스트(=저장소 없음)에서 한 번만 연다.
    예전처럼 한 페이지에서 두 번 goto 하면 Chromium 렌더러가 죽는 경우가 있었다(간헐 TargetClosed)."""
    pg.set_viewport_size({'width': w, 'height': h})
    pg.goto(url)
    pg.wait_for_timeout(1100)
    pg.evaluate("""async () => { try {
        const rs = await navigator.serviceWorker.getRegistrations(); for (const r of rs) { await r.unregister(); }
        const ks = await caches.keys(); for (const k of ks) { await caches.delete(k); } } catch (e) {} }""")
    pg.wait_for_timeout(200)


def founding(pg):
    pg.wait_for_timeout(900)
    clk(pg, '[data-act="fdcountry"]', 650)
    pg.evaluate("() => { const i = document.getElementById('fdw-name'); if (i && !String(i.value||'').trim()) i.value = '꼬마일레븐'; }")
    clk(pg, '[data-act="fddone"]', 900)
    clk(pg, '[data-act="fdmpick"]', 900)
    for _ in range(40):
        if pg.evaluate("() => !!document.querySelector('[data-act=\"fddraftdone\"]')"):
            break
        pg.wait_for_timeout(200)
    pg.evaluate("() => { [].slice.call(document.querySelectorAll('[data-act=\"fddflip\"]')).forEach(function (b) { b.click(); }); }")
    pg.wait_for_timeout(500)
    clk(pg, '[data-act="fddraftdone"]', 800)
    clk(pg, '[data-act="fdbrief"]', 650)
    for _ in range(16):
        if not pg.evaluate("() => { const b = document.querySelector('#m-sec [data-act=\"sectnext\"]'); if (!b) return false; b.click(); return true; }"):
            break
        pg.wait_for_timeout(380)
    closeall(pg)


def shot(pg, name):
    pg.screenshot(path=os.path.join(OUT, name + ('-live' if LIVE else '') + '.png'))


def boot_admin(pg, lang='ko'):
    clear(pg, BASE + 'index.html' + Q + '&lang=' + lang + '&admin=1')
    founding(pg)


def ensure(pg):
    try:
        has = pg.evaluate("() => { try { return !!(DS.game && DS.game.state && DS.game.state()); } catch (e) { return false; } }")
    except Exception:
        has = False
    if not has:
        boot_admin(pg)


def home(pg):
    closeall(pg)
    clk(pg, '.tabbar button[data-tab="home"]', 600)
    pg.evaluate("() => { const m = document.getElementById('main'); if (m) m.scrollTop = 0; }")
    pg.wait_for_timeout(250)


def main():
    with sync_playwright() as pw:
        br = pw.chromium.launch(args=['--no-sandbox', '--disable-dev-shm-usage', '--disable-gpu',
                                    '--disable-software-rasterizer', '--js-flags=--max-old-space-size=2048'])

        # ═══ A 버전·자산 ═══
        if want('ver'):
            ERRS.clear()
            pg = br.new_page(viewport={'width': 844, 'height': 390})
            hook(pg)
            pg.goto(BASE + 'index.html' + Q + '&lang=ko')
            pg.wait_for_timeout(2200)
            v = pg.evaluate("""async () => { const out = { i18n: 0, css: 0, sw: '', files: [] };
              out.i18n = [...document.querySelectorAll('script[src]')].filter(s => (s.getAttribute('src') || '').indexOf('v145-') >= 0).length;
              out.css = [...document.querySelectorAll('link[rel=stylesheet]')].filter(s => (s.getAttribute('href') || '').indexOf('v145.css') >= 0).length;
              try { const r = await fetch('sw.js'); const t = await r.text(); out.sw = (t.match(/CACHE = '([^']+)'/) || [])[1] || ''; } catch (e) {}
              for (const f of ['js/i18n/v145-en.js', 'js/i18n/v145-zhtw.js', 'js/i18n/v145-pt.js', 'css/v145.css', 'js/game.js', 'js/iap.js']) {
                try { const r = await fetch(f + '?v=145'); out.files.push([f, r.status]); } catch (e) { out.files.push([f, 0]); }
              }
              return out; }""")
            ck(v['i18n'] == 6, '[A] index.html 이 v145 사전 6개를 부른다', v['i18n'])
            ck(v['css'] == 1, '[A] css/v145.css 가 걸려 있다', v['css'])
            ck(v['sw'] == 'dot-soccer-v145b-20261211-1', '[A] sw.js 캐시 이름 (v145b)', v['sw'])
            ck(all(s == 200 for _, s in v['files']), '[A] v145 자산 HTTP 200', v['files'])
            html = pg.content()
            ck(html.count('b=169') >= 150 and 'b=168' not in html, '[A] 버전 문자열 ?v=145&b=169 (v145b)', html.count('b=169'))
            ck(not ERRS, '[A] 첫 로드 콘솔/페이지 오류 0', ERRS[:2])
            pg.close()

        # ═══ 세션 (섹션마다 새 렌더러 — 장시간 한 페이지에서 돌리면 Chromium 이 죽는다) ═══
        ERRS.clear()

        def newpg(lang='ko'):
            c = br.new_context(viewport={'width': 844, 'height': 390}, device_scale_factor=2,
                               is_mobile=True, has_touch=True,
                               locale='ko-KR' if lang == 'ko' else 'en-US')
            p = c.new_page()
            hook(p)
            boot_admin(p, lang)
            home(p)
            return c, p

        def recycle(pg, ctx):
            try:
                pg.close(); ctx.close()
            except Exception:
                pass
            return newpg()

        ctx, pg = newpg()

        # ═══ B 광고 금화 500 ═══
        if want('ad'):
            boot_admin(pg)
            home(pg)
            clk(pg, '[data-act="adsheet"]', 800)
            txt = pg.evaluate("() => (document.getElementById('modal').textContent || '')")
            shot(pg, 'v145-ad-sheet-844x390')
            ck('500' in txt and '600' not in txt, '[B] 광고 시트 — 금화 500 · 600 없음', txt[:120])
            amt = pg.evaluate("() => { try { return DS.IAP.state().reward; } catch (e) { return null; } }")
            gold = pg.evaluate("""() => { const b = document.querySelector('[data-act="adgold"]');
              return b ? b.textContent : ''; }""")
            ck('500' in gold, '[B] [광고 보고 지원금 · 500] 버튼 라벨', gold)
            closeall(pg)
            # 백과사전 표기 (상단 [? 가이드] → [📖 구단 백과사전])
            clk(pg, '[data-act="guidesheet"]', 700)
            opened = clk(pg, '[data-act="guidebook"]', 900) or pg.evaluate("() => !!document.querySelector('#modal .bk-tab')")
            if opened:
                clk(pg, '#modal .bk-tab[data-t="club"]', 700)
                bclub = pg.evaluate("() => { const b = document.querySelector('#modal .bk-body'); return b ? b.textContent : ''; }")
                shot(pg, 'v145-book-club-844x390')
                ck('금화 500' in bclub and '금화 600' not in bclub, '[B] 백과사전(컨디션·구단) — 보상형 광고 금화 500', bclub.count('금화 500'))
                clk(pg, '#modal .bk-tab[data-t="tour"]', 700)
                btour = pg.evaluate("() => { const b = document.querySelector('#modal .bk-body'); return b ? b.textContent : ''; }")
                shot(pg, 'v145-book-tour-844x390')
                ck('8 + 1' in btour and '20 MP' in btour, '[B] 백과사전(대회·감독) — MP 8 + 1×(시즌−1) · 최대 20', '')
                ck('2부 우승' in btour and '1부 우승' in btour and '클럽 월드컵 우승' not in btour, '[B] 백과사전 — 승급 사다리 2부/1부 우승 · 클럽 월드컵 제외', '')
            else:
                ck(False, '[B] 백과사전 열기', 'guidebook 버튼 없음')
            closeall(pg)
            # en 라벨 (새 페이지 — 한 세션에서 재로드하면 렌더러가 죽는 경우가 있어 분리)
            ctx2 = br.new_context(viewport={'width': 844, 'height': 390}, device_scale_factor=2,
                                  is_mobile=True, has_touch=True, locale='en-US')
            pg2 = ctx2.new_page()
            hook(pg2)
            boot_admin(pg2, 'en')
            home(pg2)
            clk(pg2, '[data-act="adsheet"]', 800)
            entxt = pg2.evaluate("() => (document.getElementById('modal').textContent || '')")
            shot(pg2, 'v145-ad-sheet-en-844x390')
            en_line = pg2.evaluate("() => DS.I18N.t('광고를 끝까지 보면 금화 500을 받습니다')")
            ck('500' in en_line and '600' not in en_line and 'gold' in (en_line or '').lower(), '[B] en 사전 — 500 gold 문장', en_line)
            clk(pg2, '[data-act="adgold"]', 1200)
            adtitle = pg2.evaluate("() => { const t = document.querySelector('#m-iap-rw .rw-title'); return t ? t.textContent : ''; }")
            shot(pg2, 'v145-ad-mock-en-844x390')
            ck('500' in adtitle and '600' not in adtitle, '[B] en 광고 재생 — 금화 500', adtitle)
            clk(pg2, '[data-iap="rw-close"]', 500)
            closeall(pg2)
            pg2.close()
            ctx2.close()
            home(pg)

        # ═══ C 감독 승급 사다리 ═══
        if want('ladder'):
            ctx, pg = recycle(pg, ctx)
            ensure(pg)
            closeall(pg)
            pg.evaluate("() => { DS.game.v145.resetPromo(); }")
            base_rate = pg.evaluate("() => DS.game.v124.mgr().rarity")
            d2 = pg.evaluate("() => DS.game.v145.leagueTitle(2)")
            pg.wait_for_timeout(600)
            shot(pg, 'v145-ladder-div2')
            ck(base_rate == 'dong', '[C] 시작 감독 등급 동', base_rate)
            ck(d2 and d2['promo'] and d2['promo']['to'] == 'eun', '[C] 2부 우승 → 은 승급', d2 and d2['promo'])
            ck(d2 and d2['promo'] and '2부' in (d2['promo'].get('why') or ''), '[C] 승급 사유 = 2부 리그 우승', d2 and d2['promo'] and d2['promo'].get('why'))
            rar1 = pg.evaluate("() => DS.game.v124.mgr().rarity")
            # 결산 시트에 사다리 문구가 실제로 보이는지
            pg.evaluate("() => DS.game.renderAll()")
            home(pg)
            clk(pg, '[data-act="seasonreview"]', 900)
            rvtxt = pg.evaluate("() => (document.getElementById('modal').textContent || '')")
            shot(pg, 'v145-review-div2-844x390')
            ck('2부 리그 우승' in rvtxt, '[C] 결산 시트 — 2부 리그 우승 승급 줄', rvtxt[:120])
            closeall(pg)
            # 1부 우승 → 금
            pg.evaluate("() => { DS.game.v145.resetPromo(); }")
            d1 = pg.evaluate("() => DS.game.v145.leagueTitle(1)")
            pg.wait_for_timeout(500)
            rar2 = pg.evaluate("() => DS.game.v124.mgr().rarity")
            ck(rar1 == 'eun', '[C] 2부 우승 뒤 등급 은', rar1)
            ck(d1 and d1['promo'] and d1['promo']['to'] == 'geum', '[C] 1부 우승 → 금 승급(은→금)', d1 and d1['promo'])
            ck(rar2 == 'geum', '[C] 1부 우승 뒤 감독 등급 금', rar2)
            quota = pg.evaluate("() => { try { return DS.cardQuotaOf(DS.game.v124.mgr()); } catch (e) { return null; } }")
            ck(quota and quota['uses'] == 5, '[C] 금 감독 전술 카드 슬롯 5회', quota)
            # 건너뛴 구단(동급에서 1부 우승)도 막히지 않는다
            pg.evaluate("() => { DS.game.v145.resetPromo(); }")
            skip = pg.evaluate("() => DS.game.v145.leagueTitle(1)")
            ck(skip and skip['promo'] and skip['promo']['to'] == 'geum', '[C] 동급에서 1부 우승해도 금까지 승급', skip and skip['promo'])
            closeall(pg)
            # 월드컵 우승 → 레전드 + 전용 오라 추첨(기존 동작 유지)
            pg.evaluate("() => { DS.game.v145.resetPromo(); DS.game.v145.setPromo('geum'); }")
            wc = pg.evaluate("() => DS.game.v124.titleWin('wc')")
            ck(wc and wc['to'] == 'legend' and bool(wc['auraKey']), '[C] 월드컵 우승 → 레전드 + 전용 오라 추첨', wc)
            rar3 = pg.evaluate("() => DS.game.v124.mgr().rarity")
            ck(rar3 == 'legend', '[C] 레전드 등급 반영', rar3)
            # 클럽 월드컵 우승은 사다리에서 뺐다
            pg.evaluate("() => { DS.game.v145.resetPromo(); DS.game.v145.setPromo('eun'); }")
            cwc = pg.evaluate("() => DS.game.v124.titleWin('cwc')")
            rar4 = pg.evaluate("() => DS.game.v124.mgr().rarity")
            ck(cwc is None and rar4 == 'eun', '[C] 클럽 월드컵 우승은 승급 없음(은 유지)', '%s/%s' % (cwc, rar4))
            # MP 적립 상한 실측 — 1시즌에 40 을 요구해도 8 만 들어간다
            pg.evaluate("() => { const S = DS.game.state(); S.season = 1; DS.game.save(); }")
            earn = pg.evaluate("() => DS.game.v145.earn(40)")
            ck(earn and earn['got'] == 8, '[C] 1시즌 MP 적립 상한 8 — 40 요구해도 8', earn)
            closeall(pg)

        # ═══ D 금카드 (최초 2부 우승 1명) ═══
        if want('gift'):
            ctx, pg = recycle(pg, ctx)
            ensure(pg)
            closeall(pg)
            pg.evaluate("() => { DS.game.v145.resetPromo(); DS.game.v145.resetGift(); }")
            g0 = pg.evaluate("() => DS.game.v145.goldGift()")
            ck(g0['done'] == 0 and g0['pending'] is None, '[D] 시작 — 받을 금카드 없음', g0)
            r = pg.evaluate("() => DS.game.v145.leagueTitle(2)")
            pg.wait_for_timeout(500)
            g1 = pg.evaluate("() => DS.game.v145.goldGift()")
            ck(g1['pending'] and g1['done'] == 1, '[D] 2부 우승 → 금카드 1명 대기 · 1회 플래그', g1['pending'])
            ck(g1['pending'] and g1['pending']['rarity'] == 'geum', '[D] 등급 금', g1['pending'] and g1['pending']['rarity'])
            ck(g1['pending'] and 70 <= g1['pending']['ovr'] <= 80, '[D] OVR 70~80(바로 쓸 수 있는 카드 · 상한 80)', g1['pending'] and g1['pending']['ovr'])
            ck(g1['full'] is True, '[D] 선수단 18/18 만석', g1['squad'])
            saved = pg.evaluate("""() => { try {
                const k = localStorage.getItem('dot-soccer-active-slot') || '1';
                const keys = ['dot-soccer-v3-save','dot-soccer-v3-slot-2','dot-soccer-v3-slot-3','dot-soccer-v3-slot-4','dot-soccer-v3-slot-5'];
                const j = JSON.parse(localStorage.getItem(keys[(parseInt(k,10)||1)-1]) || '{}');
                return { done: j.goldGiftDone, pending: j.goldGiftPlayer ? j.goldGiftPlayer.id : null };
              } catch (e) { return null; } }""")
            ck(saved and saved['done'] == 1 and saved['pending'] == g1['pending']['id'], '[D] 세이브에 남는다(새로고침·앱 종료 뒤에도 대기)', saved)
            # 결산 시트에 금카드 카드가 보인다
            pg.evaluate("() => DS.game.renderAll()")
            home(pg)
            clk(pg, '[data-act="seasonreview"]', 900)
            gift_txt = pg.evaluate("() => { const el = document.querySelector('#modal .v145gold'); return el ? el.textContent : ''; }")
            shot(pg, 'v145-gift-review-844x390')
            ck(len(gift_txt) > 0 and '금카드' in gift_txt, '[D] 결산 시트 — 금카드 영입 카드', gift_txt[:90])
            # [금카드 영입] → 만석이므로 방출 시트
            clk(pg, '#modal [data-act="goldgift"]', 800)
            rel = pg.evaluate("""() => { const m = document.getElementById('modal');
              return { on: (m.className||'').indexOf('on') >= 0, sf: !!m.querySelector('.sf-sheet'),
                       tag: (m.querySelector('.sf-t-tag')||{}).textContent || '',
                       rows: m.querySelectorAll('[data-act="releasefor"]').length }; }""")
            shot(pg, 'v145-gift-release-844x390')
            ck(rel['on'] and rel['sf'], '[D] 만석 → 1명 방출 시트가 열린다(닫히지 않음)', rel)
            ck('[금카드]' in rel['tag'] or '금카드' in rel['tag'], '[D] 방출 시트 — 금카드 영입 대상 표기', rel['tag'])
            ck(rel['rows'] > 0, '[D] 방출 후보 목록', rel['rows'])
            before = pg.evaluate("() => DS.game.state().squad.length")
            gift_id = g2id = g1['pending']['id']
            clk(pg, '#modal [data-act="releasefor"]', 900)
            pg.wait_for_timeout(700)
            g2 = pg.evaluate("() => DS.game.v145.goldGift()")
            after = pg.evaluate("() => DS.game.state().squad.length")
            shot(pg, 'v145-gift-signed-844x390')
            ck(g2['pending'] is None, '[D] 영입 뒤 대기 카드 없음', g2['pending'])
            ck(after == before, '[D] 방출 1 + 영입 1 — 정원 18 유지(19명 초과 없음)', '%s → %s' % (before, after))
            inq = pg.evaluate("(id) => !!DS.game.state().squad.filter(function (p) { return p.id === id; }).length", gift_id)
            ck(inq, '[D] 금카드가 1군 명단에 들어갔다', '%s in squad=%s' % (gift_id, inq))
            closeall(pg)
            # 반복 우승에도 다시 지급되지 않는다
            pg.evaluate("() => { DS.game.v145.resetPromo(); }")
            r2 = pg.evaluate("() => DS.game.v145.leagueTitle(2)")
            g3 = pg.evaluate("() => DS.game.v145.goldGift()")
            ck(g3['pending'] is None and g3['done'] == 1, '[D] 두 번째 2부 우승 — 금카드 다시 없음(1회 한정)', g3)
            closeall(pg)
            # 홈 시즌 종료 히어로에서도 열린다 (대기 카드가 있을 때)
            pg.evaluate("() => { DS.game.v145.resetPromo(); DS.game.v145.resetGift(); }")
            pg.evaluate("() => DS.game.v145.leagueTitle(2)")
            home(pg)
            has_lb = pg.evaluate("() => !!document.querySelector('.lb-mini [data-act=\"goldgift\"]')")
            shot(pg, 'v145-gift-lobby-844x390')
            ck(has_lb, '[D] 홈 시즌 종료 히어로 — [금카드 영입] 버튼', has_lb)
            closeall(pg)
            # 빈 자리가 있으면(17/18) 방출 없이 바로 영입
            pg.evaluate("() => { DS.game.v145.dropPlayer(); DS.game.v145.resetGift(); DS.game.v145.resetPromo(); }")
            n17 = pg.evaluate("() => DS.game.state().squad.length")
            pg.evaluate("() => DS.game.v145.leagueTitle(2)")
            pg.evaluate("() => DS.game.renderAll()")
            home(pg)
            clk(pg, '.lb-mini [data-act="goldgift"]', 900)
            pg.wait_for_timeout(600)
            nx = pg.evaluate("() => ({ sq: DS.game.state().squad.length, pend: DS.game.v145.goldGift().pending })")
            shot(pg, 'v145-gift-direct-844x390')
            ck(nx['pend'] is None and nx['sq'] == n17 + 1, '[D] 자리가 있으면 방출 없이 바로 영입(17 → 18)', nx)
            closeall(pg)

        # ═══ E MP 승부처 부스트 ═══
        if want('boost'):
            ctx, pg = recycle(pg, ctx)
            ensure(pg)
            closeall(pg)
            # 앞 섹션이 시즌 종료 상태로 두었을 수 있다 — 1라운드 정상 상태로 돌린다
            pg.evaluate("() => DS.game.v145.resetSeason()")
            home(pg)
            mp = pg.evaluate("() => DS.game.v145.mp()")
            ck(mp['caps'] == [8, 9, 12, 17, 20, 20], '[E] 시즌 MP 상한 8·9·12·17·20(최대 20)', mp['caps'])
            # MP 를 채워 둔다(검수용)
            pg.evaluate("() => { const S = DS.game.state(); S.v42.mp = 30; S.mpBoost = { armed: 0 }; DS.game.save(); }")
            clk(pg, '.tabbar button[data-tab="club"]', 800)
            okhub = pg.evaluate("() => { const b = document.querySelector('[data-hub=\"club:tactics\"]'); if (b) { b.click(); return true; } return false; }")
            pg.wait_for_timeout(900)
            boost_btn = pg.evaluate("() => !!document.querySelector('#modal [data-act=\"mpboost\"]')")
            pg.evaluate("() => { const e = document.querySelector('#modal .mpb-card'); if (e) e.scrollIntoView({ block: 'center' }); }")
            pg.wait_for_timeout(350)
            shot(pg, 'v145-boost-card-844x390')
            ck(okhub and boost_btn, '[E] 감독실(전술 연구소)에 [승부처 부스트] 버튼', '%s/%s' % (okhub, boost_btn))
            b0 = pg.evaluate("() => DS.game.v145.boost()")
            clk(pg, '#modal [data-act="mpboost"]', 900)
            b1 = pg.evaluate("() => DS.game.v145.boost()")
            pg.evaluate("() => { const e = document.querySelector('#modal .mpb-card'); if (e) e.scrollIntoView({ block: 'center' }); }")
            pg.wait_for_timeout(300)
            shot(pg, 'v145-boost-on-844x390')
            ck(b1['armed'] is True, '[E] 켜짐 — 부스트 armed', b1['armed'])
            bsaved = pg.evaluate("""() => { try {
                const k = localStorage.getItem('dot-soccer-active-slot') || '1';
                const keys = ['dot-soccer-v3-save','dot-soccer-v3-slot-2','dot-soccer-v3-slot-3','dot-soccer-v3-slot-4','dot-soccer-v3-slot-5'];
                const j = JSON.parse(localStorage.getItem(keys[(parseInt(k,10)||1)-1]) || '{}');
                return { armed: j.mpBoost ? j.mpBoost.armed : null, mp: j.v42 ? j.v42.mp : null };
              } catch (e) { return null; } }""")
            ck(bsaved and bsaved['armed'] == 1, '[E] 세이브에 armed=1 (새로고침에도 유지)', bsaved)
            ck(b1['mp'] == b0['mp'] - 12, '[E] MP 12 차감', '%s → %s' % (b0['mp'], b1['mp']))
            ck(b1['payloadMom'] == b0['payloadMom'] + 15, '[E] 페이로드 시작 모멘텀 +15', '%s → %s' % (b0['payloadMom'], b1['payloadMom']))
            ck(b1['payloadCard'] == b0['payloadCard'] + 5, '[E] 페이로드 카드 코스트 −5', '%s → %s' % (b0['payloadCard'], b1['payloadCard']))
            # 해제하면 MP 반환
            clk(pg, '#modal [data-act="mpboost"]', 800)
            b2 = pg.evaluate("() => DS.game.v145.boost()")
            ck(b2['armed'] is False and b2['mp'] == b1['mp'] + 12, '[E] 해제 — MP 12 반환', '%s → %s' % (b1['mp'], b2['mp']))
            # 다시 켜고 실제 킥오프
            clk(pg, '#modal [data-act="mpboost"]', 700)
            clk(pg, '#modal [data-act="closemodal"]', 500)
            home(pg)
            line = pg.evaluate("() => { const el = document.querySelector('#screen-home .lb-boost'); return el ? el.textContent : ''; }")
            shot(pg, 'v145-boost-prep-844x390')
            ck('부스트' in line, '[E] 다음 경기 카드 — 부스트 배지', line[:70])
            clk(pg, '[data-act="kickoff"]', 3200)
            clk(pg, '[data-act="tutskip"]', 900)
            closeall(pg)
            b3 = pg.evaluate("() => DS.game.v145.boost()")
            pg.wait_for_timeout(400)
            ck(b3['armed'] is False, '[E] 킥오프 — 부스트 1회 발동 후 해제', b3['armed'])
            pg.evaluate("() => DS.Match.qaSim({ min: 91 })")
            pg.wait_for_timeout(4200)
            closeall(pg, 8)
            b4 = pg.evaluate("() => DS.game.v145.boost()")
            ck(b4['armed'] is False and b4['payloadMom'] == b0['payloadMom'], '[E] 다음 경기에는 남지 않는다', '%s/%s' % (b4['armed'], b4['payloadMom']))
            # MP 부족 시 잠금
            pg.evaluate("() => { const S = DS.game.state(); S.v42.mp = 3; S.mpBoost = { armed: 0 }; DS.game.save(); }")
            clk(pg, '.tabbar button[data-tab="club"]', 700)
            pg.evaluate("() => { const b = document.querySelector('[data-hub=\"club:tactics\"]'); if (b) b.click(); }")
            pg.wait_for_timeout(800)
            dis = pg.evaluate("() => { const b = document.querySelector('#modal [data-act=\"mpboost\"]'); return b ? { dis: b.disabled, t: b.textContent } : null; }")
            pg.evaluate("() => { const e = document.querySelector('#modal .mpb-card'); if (e) e.scrollIntoView({ block: 'center' }); }")
            pg.wait_for_timeout(300)
            shot(pg, 'v145-boost-locked-844x390')
            ck(dis and dis['dis'] is True and '부족' in dis['t'], '[E] MP 부족 — 버튼 잠금 + MP 부족 안내', dis)
            closeall(pg)

        # ═══ F 이적 창 갱신 때 협상 시트 유지 ═══
        if want('nego'):
            ctx, pg = recycle(pg, ctx)
            ensure(pg)
            closeall(pg)
            pg.evaluate("() => { const S = DS.game.state(); S.round = 0; S.seasonOver = false; S.money = 500000; DS.game.save(); }")
            drop = pg.evaluate("() => DS.game.v145.dropPlayer()")
            ck(drop and drop['squad'] < 18, '[F] 협상 전 정원 한 자리 확보(17명)', drop)
            clk(pg, '.tabbar button[data-tab="shop"]', 800)
            okh = pg.evaluate("() => { const b = document.querySelector('[data-hub=\"shop:nego\"]'); if (b) { b.click(); return true; } return false; }")
            pg.wait_for_timeout(900)
            nego_btn = pg.evaluate("() => !!document.querySelector('#modal [data-act=\"sign\"]')")
            ck(okh and nego_btn, '[F] 이적 협상실 열림 · 매물 있음', '%s/%s' % (okh, nego_btn))
            clk(pg, '#modal [data-act="sign"]', 900)
            n0 = pg.evaluate("() => DS.game.v145.nego()")
            shot(pg, 'v145-nego-sheet-844x390')
            ck(n0['open'] is True and n0['stage'] == 'offer', '[F] 협상 시트 열림(제안 단계)', n0['stage'])
            # ① 매물 갱신(다음 창 매물이 통째로 올라옴)
            refres = pg.evaluate("() => { DS.game.v145.marketRefresh(); return DS.game.v145.nego(); }")
            pg.wait_for_timeout(600)
            n1 = pg.evaluate("() => DS.game.v145.nego()")
            shot(pg, 'v145-nego-refresh-844x390')
            ck(n1['open'] is True, '[F] 매물 갱신 뒤에도 협상 시트가 닫히지 않는다', 'open=%s stale=%s' % (n1['open'], n1['stale']))
            ck(n1['stale'] == 'gone' and '내려갔습니다' in n1['text'], '[F] 매물 갱신 안내 문구', n1['text'][:90])
            ck(n1['name'] == n0['name'], '[F] 협상하던 선수 정보 유지', '%s / %s' % (n0['name'], n1['name']))
            # [이적시장으로] → 이적 센터로 복귀
            clk(pg, '#modal [data-act="negocancel"]', 900)
            back = pg.evaluate("() => ({ tab: DS.game.currentTab(), modal: (document.getElementById('modal').className||'') })")
            ck(back['tab'] == 'shop', '[F] [이적시장으로] — 이적 탭 복귀', back)
            closeall(pg)
            # ② 창 마감(마지막 라운드 통과)
            pg.evaluate("() => { const S = DS.game.state(); S.round = 0; S.seasonOver = false; DS.game.save(); }")
            clk(pg, '.tabbar button[data-tab="shop"]', 700)
            pg.evaluate("() => { const b = document.querySelector('[data-hub=\"shop:nego\"]'); if (b) b.click(); }")
            pg.wait_for_timeout(800)
            clk(pg, '#modal [data-act="sign"]', 900)
            n2 = pg.evaluate("() => DS.game.v145.nego()")
            cl = pg.evaluate("() => DS.game.v145.marketClose()")
            clk(pg, '#modal [data-act="negooffer"]', 800)
            n3 = pg.evaluate("() => DS.game.v145.nego()")
            shot(pg, 'v145-nego-closed-844x390')
            ck(n2['open'] is True and n2['stage'] == 'offer', '[F] 창 마감 전 협상 시트 열림', n2['stage'])
            ck(n3['open'] is True, '[F] 창이 닫힌 뒤에도 협상 시트가 닫히지 않는다(예전엔 닫힘)', 'open=%s stale=%s' % (n3['open'], n3['stale']))
            ck(n3['stale'] == 'closed' and '마감' in n3['text'], '[F] 창 마감 안내 문구', n3['text'][:90])
            closeall(pg)
            pg.evaluate("() => { const S = DS.game.state(); S.round = 0; S.seasonOver = false; DS.game.save(); }")

        # ═══ G 6개 언어(영어) — 새 화면 문구가 로마자/한글로 새지 않는지 ═══
        if want('i18n'):
            ctx, pg = recycle(pg, ctx)
            ctx3 = br.new_context(viewport={'width': 844, 'height': 390}, device_scale_factor=2,
                                  is_mobile=True, has_touch=True, locale='en-US')
            pg3 = ctx3.new_page()
            hook(pg3)
            boot_admin(pg3, 'en')
            HANG = "/[가-힣]/"
            # ① 승부처 부스트 카드
            pg3.evaluate("() => { const S = DS.game.state(); S.v42.mp = 30; S.mpBoost = { armed: 0 }; DS.game.save(); DS.game.v145.boostOn(); }")
            clk(pg3, '.tabbar button[data-tab="club"]', 800)
            pg3.evaluate("() => { const b = document.querySelector('[data-hub=\"club:tactics\"]'); if (b) b.click(); }")
            pg3.wait_for_timeout(900)
            btx = pg3.evaluate("() => { const e = document.querySelector('#modal .mpb-card'); return e ? e.textContent : ''; }")
            bhang = pg3.evaluate("(s) => /[\uac00-\ud7a3]/.test(s)", btx)
            shot(pg3, 'v145-boost-en-844x390')
            ck(len(btx) > 0 and not bhang, '[G] en 승부처 부스트 카드 — 한글 잔여 0', btx[:90])
            ck('12' in btx and '15' in btx, '[G] en 부스트 카드 — MP 12 · 모멘텀 15', btx[:90])
            closeall(pg3)
            # ② 금카드 카드
            pg3.evaluate("() => { DS.game.v145.resetPromo(); DS.game.v145.resetGift(); DS.game.v145.leagueTitle(2); DS.game.renderAll(); }")
            home(pg3)
            clk(pg3, '[data-act="seasonreview"]', 900)
            gtx = pg3.evaluate("() => { const e = document.querySelector('#modal .v145gold'); return e ? e.textContent : ''; }")
            ghang = pg3.evaluate("(s) => /[\uac00-\ud7a3]/.test(s)", gtx)
            shot(pg3, 'v145-gift-en-844x390')
            ck(len(gtx) > 0 and not ghang, '[G] en 금카드 카드 — 한글 잔여 0', gtx[:90])
            closeall(pg3)
            # ③ 협상 시트 안내
            pg3.evaluate("() => { const S = DS.game.state(); S.round = 0; S.seasonOver = false; S.money = 500000; DS.game.save(); DS.game.v145.dropPlayer(); }")
            clk(pg3, '.tabbar button[data-tab="shop"]', 800)
            pg3.evaluate("() => { const b = document.querySelector('[data-hub=\"shop:nego\"]'); if (b) b.click(); }")
            pg3.wait_for_timeout(900)
            clk(pg3, '#modal [data-act="sign"]', 900)
            pg3.evaluate("() => DS.game.v145.marketRefresh()")
            pg3.wait_for_timeout(600)
            stx = pg3.evaluate("() => { const e = document.querySelector('#modal .nego-stale-box'); return e ? e.textContent : ''; }")
            shang = pg3.evaluate("(s) => /[\uac00-\ud7a3]/.test(s)", stx)
            shot(pg3, 'v145-nego-stale-en-844x390')
            ck(len(stx) > 0 and not shang, '[G] en 협상 갱신 안내 — 한글 잔여 0', stx[:110])
            closeall(pg3)
            pg3.close()
            ctx3.close()

        ck(not ERRS, '[Z] 콘솔/페이지 오류 0', ERRS[:3])
        pg.close()
        br.close()

    ok = sum(1 for _, o, _ in RES if o)
    print('\n== v145 검수 %d/%d PASS ==' % (ok, len(RES)), flush=True)
    for n, o, d in RES:
        if not o:
            print('  FAIL ' + n + ('  [' + d[:160] + ']' if d else ''))
    if ERRS:
        print('  ERRS:', ERRS[:6])


if __name__ == '__main__':
    main()
