#!/usr/bin/env python3
"""v135 검수 — 정식 오픈 기념 레전드 수비수 선물 · 오픈레전드 초상화 700장 보정

  python3 scripts/v135_check.py                 # 로컬(127.0.0.1:9265, 저장소 루트 서빙)
  python3 scripts/v135_check.py live            # 라이브(hojin8811-dev.github.io/Dot-soccer)
  DS_ONLY=ver,uld python3 scripts/v135_check.py

  [ver]  ?v=135&b=150 · sw CACHE·프리캐시 · v135 사전 6개 언어 배선 · 옛 v134 잔재 0
  [uld]  로비 자동 팝업(창단 전 0) → 후보 5명 선택 → 이름 입력(10자·공백 제거) → 영입 확정
         → 1군 19명 합류 · OVR 73 · 주급 0원(합계 불변) · 명단/상세 👑 배지 · 재접속 시 팝업 0 · 고른 초상화 유지
  [img]  초상화 5명 흰 공백/흰 테두리 0 · head 썸네일 200
  [i18n] 7개 언어 — 새 문구 Hangul 0자(en·ja·zh-TW·vi·es·pt)
  [reg]  기존 화면 회귀 — 리그 1경기 완주 · 명단/이적/클럽 렌더 콘솔 오류 0
캡처: preview/v135/ (로컬 · gitignore)
"""
import os, sys, json, functools, http.server, socketserver, threading, time, hashlib, re

os.environ.setdefault('PLAYWRIGHT_BROWSERS_PATH', '/workspace/.cache/ms-playwright')
os.environ.setdefault('LD_LIBRARY_PATH', '/workspace/.libs-chromium')
from playwright.sync_api import sync_playwright  # noqa: E402

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
LIVE = len(sys.argv) > 1 and sys.argv[1] == 'live'
PORT = int(os.environ.get('DS_PORT', '9265'))
SHOTS = os.path.join(REPO, 'preview', 'v135')
PFX = 'live-' if LIVE else 'local-'
os.makedirs(SHOTS, exist_ok=True)
VER = '135&b=150'
Q = '?v=%s&notitle=1&noopening=1' % VER
BASE = 'https://hojin8811-dev.github.io/Dot-soccer/' if LIVE else 'http://127.0.0.1:%d/' % PORT
RES, ERRS = [], []
ONLY = [s for s in os.environ.get('DS_ONLY', '').split(',') if s]
HANGUL = re.compile(r'[\uac00-\ud7a3]')

if not LIVE:
    class _H(http.server.SimpleHTTPRequestHandler):
        def log_message(self, *a):
            pass
    socketserver.TCPServer.allow_reuse_address = True
    _srv = socketserver.TCPServer(('127.0.0.1', PORT), functools.partial(_H, directory=REPO))
    threading.Thread(target=_srv.serve_forever, daemon=True).start()


def ck(ok, name, detail=''):
    RES.append((name, bool(ok), str(detail)))
    print(('PASS ' if ok else 'FAIL ') + str(name) + (('  [' + str(detail)[:300] + ']') if detail != '' else ''), flush=True)


def want(sec):
    return (not ONLY) or (sec in ONLY)


def rd(rel):
    return open(os.path.join(REPO, rel), encoding='utf-8').read()


def hook(pg):
    def _con(m):
        if m.type != 'error':
            return
        t = m.text[:200]
        if 'Failed to load resource' in t and '404' in t:
            return
        ERRS.append('console: ' + t)
    pg.on('console', _con)
    pg.on('pageerror', lambda e: ERRS.append('pageerror: ' + str(e)[:240]))

    def _resp(r):
        if r.status >= 400:
            ERRS.append('http%d %s' % (r.status, r.url))
    pg.on('response', _resp)


# 창단·브리핑·오프닝을 끝낸 '이미 하는 중'인 세이브를 만든다
BOOT = """() => { localStorage.clear();
  if (DS.I18N && DS.I18N.lang !== 'ko') { DS.I18N.setLang('ko'); }
  DS.game.defaultState();
  const S = DS.game.state();
  S.tut = { done: true, step: 0, runs: 1 };
  S.secretary.tut.done = true; S.secretary.found = true; S.secretary.mgrPick = true; S.secretary.draft = true;
  S.guide = { done: {}, open: false, hidden: true, tips: true };
  S.totals.matches = 9; S.money = 250000; S.condition = 95; S.fans = 6400;
  S.events = { pending: null, log: [] }; S.retireAsk = [];
  DS.game.admin.set(true);
  DS.game.save(); DS.game.renderAll(); DS.game.closeModal();
  const m = document.getElementById('m-sec'); if (m) { m.classList.remove('on'); m.innerHTML = ''; }
  document.body.classList.remove('sec-open');
  return true; }"""

BOOT_NOLANG = BOOT.replace("if (DS.I18N && DS.I18N.lang !== 'ko') { DS.I18N.setLang('ko'); }", "")

SEED = """(s) => { window.__s = s; Math.random = function () {
  window.__s = (window.__s * 1103515245 + 12345) % 2147483648; return window.__s / 2147483648; }; return true; }"""


def boot(pg, w=844, h=390):
    pg.set_viewport_size({'width': w, 'height': h})
    pg.goto(BASE + 'index.html' + Q)
    pg.wait_for_timeout(700)
    pg.evaluate("""async () => { try {
      const rs = await navigator.serviceWorker.getRegistrations(); for (const r of rs) { await r.unregister(); }
      const ks = await caches.keys(); for (const k of ks) { await caches.delete(k); }
    } catch (e) {} return true; }""")
    pg.goto(BASE + 'index.html' + Q)
    pg.wait_for_timeout(1400)
    pg.evaluate(BOOT)
    pg.wait_for_timeout(300)


def shot(pg, name):
    p = os.path.join(SHOTS, PFX + name + '.png')
    pg.screenshot(path=p)
    return p


def play_one(pg, form='4-2-3-1', kind='league'):
    pg.evaluate(SEED, 1234567)
    pg.evaluate("(o) => { DS.game.qa.startForm(o.form, o.kind); }", {'form': form, 'kind': kind})
    pg.wait_for_timeout(200)
    sk = pg.evaluate("() => { try { return DS.Match.skipToEnd(); } catch (e) { return { err: String(e) }; } }")
    pg.wait_for_timeout(320)
    return sk


def legend_metrics(path):
    """초상화 한 장의 흰 테두리(rim) 픽셀 수 — 0에 가까울수록 깨끗하다."""
    try:
        import numpy as np
        from PIL import Image
        from scipy import ndimage
    except Exception:
        return None
    a = np.array(Image.open(path).convert('RGBA')).astype(np.int32)
    al = a[..., 3]
    rgb = a[..., :3]
    lum = rgb.mean(axis=2)
    sat = rgb.max(axis=2) - rgb.min(axis=2)
    dist = ndimage.distance_transform_edt(al > 40)
    ind = ndimage.distance_transform_edt(~(dist >= 4.5), return_distances=False, return_indices=True)
    rim = (dist > 0) & (dist <= 2.2) & (al > 128) & (lum > 230) & (sat < 25)
    ry, rx = np.nonzero(rim)
    if not len(ry):
        return 0
    il = lum[ind[0][ry, rx], ind[1][ry, rx]]
    is_ = sat[ind[0][ry, rx], ind[1][ry, rx]]
    return int(((il < 200) | (is_ > 40)).sum())


def main():
    t0 = time.time()
    with sync_playwright() as p:
        br = p.chromium.launch(args=['--no-sandbox', '--disable-dev-shm-usage', '--disable-gpu'])

        # ═════════ [ver] ═════════
        if want('ver'):
            idx = rd('index.html')
            ck('?v=135&b=150' in idx and idx.count('?v=134') == 0, '[ver] index.html ?v=135&b=150 (옛 v134 0)', idx.count('?v=134'))
            ck('꼬마일레븐 FC v135' in idx.split('<title>')[1][:400], '[ver] title v135')
            for lg in ('en', 'ja', 'zhtw', 'vi', 'es', 'pt'):
                ck('js/i18n/v135-%s.js?v=135&b=150' % lg in idx, '[ver] i18n v135-%s 배선' % lg)
            ck('js/v135.js?v=135&b=150' in idx and 'css/v135.css?v=135&b=150' in idx, '[ver] v135.js · v135.css 배선')
            sw = rd('sw.js')
            ck("dot-soccer-v135-20261209-1" in sw and sw.count('?v=134') == 0, '[ver] sw CACHE v135 (옛 v134 0)', sw.count('?v=134'))
            ck("'./js/v135.js?v=135&b=150'" in sw and "'./css/v135.css?v=135&b=150'" in sw, '[ver] sw 프리캐시 v135')

        # ═════════ [img] ═════════
        if want('img') and not LIVE:
            for pid in ('p02', 'p04', 'p09', 'p11', 'p16'):
                for sub in ('assets/portraits/%s.png', 'assets/portraits/head/%s.png'):
                    relp = sub % pid
                    ok = os.path.exists(os.path.join(REPO, relp))
                    ck(ok, '[img] %s 존재' % relp)
            worst = []
            for pid in ('p02', 'p04', 'p09', 'p11', 'p16'):
                v = legend_metrics(os.path.join(REPO, 'assets/portraits/%s.png' % pid))
                worst.append((pid, v))
                ck(v is not None and v <= 12, '[img] %s 흰 테두리 잔여 ≤12' % pid, v)
            ck(all(v is not None and v <= 12 for _, v in worst), '[img] 오픈 레전드 후보 5명 테두리 정리', worst)

        # ═════════ [uld] ═════════
        if want('uld'):
            pg = br.new_page()
            hook(pg)
            boot(pg)
            # ① 창단 전(구단 없음)에는 대상이 아니다 — 새 상태에서 게이트만 확인
            g = pg.evaluate("() => { DS.game.defaultState(); return { can: DS.V135.canShow(), found: DS.game.secretary.state().found }; }")
            ck(g['can'] is False and g['found'] is False, '[uld] 창단 전 대상 아님', g)
            # ② 기기 기록을 지우고 창단된 세이브로 다시 켠다
            pg.evaluate("() => { try { DS.V135.reset(); } catch (e) {} return true; }")
            pg.evaluate("() => { localStorage.removeItem('dot-soccer-v135-legend-seen'); localStorage.removeItem('dot-soccer-v135-legend-got'); }")
            pg.evaluate(BOOT)
            pg.evaluate("() => { try { DS.game.v92Opening.hide(); } catch (e) {} ; var s=document.getElementById('title-splash'); if (s) { s.className = 'ts-gone'; } return true; }")
            pg.wait_for_timeout(300)
            # ③ 로비 자동 팝업 (5초 폴링)
            got = False
            for _ in range(9):
                pg.wait_for_timeout(1000)
                if pg.evaluate("() => document.querySelectorAll('.v135-card').length") == 5:
                    got = True
                    break
            ck(got, '[uld] 로비 자동 팝업 · 후보 5장')
            ck(pg.evaluate("() => { var b=document.querySelector('.v135-claim'); return !!(b && b.disabled); }"),
               '[uld] 고르기 전 [영입 확정] 잠김')
            shot(pg, 'uld-1-sheet')
            # ③ 후보 선택 → 이름 자동 추천
            pg.evaluate("() => document.querySelector('.v135-card[data-pic=\"11\"]').click()")
            pg.wait_for_timeout(200)
            st = pg.evaluate("() => ({ on: document.querySelectorAll('.v135-card.on').length, name: document.getElementById('v135-name').value, dis: document.querySelector('.v135-claim').disabled })")
            ck(st['on'] == 1 and st['dis'] is False, '[uld] 후보 선택 · 버튼 열림', st)
            ck(st['name'] == '윤시우', '[uld] 추천 이름 채움', st['name'])
            shot(pg, 'uld-2-pick')
            # ④ 이름 입력 — 공백 제거 · 10자 제한
            pg.fill('#v135-name', '')
            pg.type('#v135-name', '가 나 다 라 마 바 사 아 자 차 카 타', delay=8)
            nm = pg.evaluate("() => document.getElementById('v135-name').value")
            ck(nm == '가나다라마바사아자차', '[uld] 공백 제거 · 10자 제한', nm)
            pg.fill('#v135-name', '')
            pg.type('#v135-name', '윤시우', delay=20)
            shot(pg, 'uld-3-name')
            # ⑤ 영입 확정
            before = pg.evaluate("() => { var S=DS.game.state(); return { n:S.squad.length, wage: DS.totalWage(S.squad) }; }")
            pg.evaluate("() => document.querySelector('.v135-claim').click()")
            pg.wait_for_timeout(700)
            r = pg.evaluate("""() => { var S=DS.game.state(); var p=S.squad.filter(function(x){return x.openLegend;})[0];
                return { n:S.squad.length, wage: DS.totalWage(S.squad), total: S.squad.length,
                  p: p ? { name:p.name, pos:p.pos, ovr:DS.ratingOf(p), age:p.age, pic:p.pic, wage:DS.wageOf(p), free:!!p.freeWage } : null,
                  modal: document.getElementById('modal').className }; }""")
            ck(r['p'] is not None, '[uld] 오픈 레전드 1군 합류', r['p'])
            ck(r['n'] == before['n'] + 1, '[uld] 정원이 차 있어도 편입(19명)', '%s → %s' % (before['n'], r['n']))
            ck(r['p'] and r['p']['pos'] == 'CB' and r['p']['ovr'] == 73 and r['p']['age'] == 20, '[uld] 스펙 CB · OVR 73 · 20세', r['p'])
            ck(r['p'] and r['p']['wage'] == 0, '[uld] 주급 0원', r['p'] and r['p']['wage'])
            ck(r['wage'] == before['wage'], '[uld] 1군 주급 합계 불변', '%s → %s' % (before['wage'], r['wage']))
            ck(r['p'] and r['p']['pic'] == 11 and r['p']['name'] == '윤시우', '[uld] 고른 초상화·이름 그대로', r['p'])
            ck(r['modal'] == '', '[uld] 확정 뒤 시트 닫힘', r['modal'])
            shot(pg, 'uld-4-after')
            # ⑥ 명단 · 상세 배지
            pg.evaluate("() => { DS.game.setTab('club'); }")
            pg.wait_for_timeout(400)
            pg.evaluate("() => { try { DS.Hub.open('club','medical'); } catch (e) {} }")
            pg.wait_for_timeout(700)
            badge = pg.evaluate("""() => { var rows=[].slice.call(document.querySelectorAll('.rs-row'));
                for (var i=0;i<rows.length;i++){ if (rows[i].textContent.indexOf('오픈 레전드')>=0) return rows[i].textContent.replace(/\\s+/g,' ').slice(0,90); }
                return 'NONE'; }""")
            ck(badge != 'NONE', '[uld] 명단 👑 오픈 레전드 배지', badge)
            shot(pg, 'uld-5-roster')
            pm = pg.evaluate("""() => { var S=DS.game.state(); var p=S.squad.filter(function(x){return x.openLegend;})[0];
                DS.game.playerModal(p); return document.querySelector('#modal').innerText.replace(/\\s+/g,' ').slice(0,300); }""")
            ck('오픈 레전드' in pm and '주급' in pm and '0원' in pm, '[uld] 상세 👑 배지 · 주급 0원', pm[:160])
            shot(pg, 'uld-6-detail')
            pg.evaluate("() => DS.game.closeModal()")
            # ⑦ 재접속 — 팝업 다시 0 · 고른 초상화 유지(부팅 얼굴 정규화가 바꾸지 않는다)
            pg.evaluate("() => DS.game.save()")
            pg.goto(BASE + 'index.html' + Q)
            pg.wait_for_timeout(3000)
            r2 = pg.evaluate("""() => { var S=DS.game.state(); var p=S.squad.filter(function(x){return x.openLegend;})[0];
                return { cards: document.querySelectorAll('.v135-card').length, got: DS.V135.state().got, pic: p && p.pic, wage: p && DS.wageOf(p) }; }""")
            ck(r2['cards'] == 0 and r2['got'] is True, '[uld] 재접속 뒤 자동 팝업 0', r2)
            ck(r2['pic'] == 11 and r2['wage'] == 0, '[uld] 재접속 뒤 초상화·주급 0원 유지', r2)
            ck(not ERRS, '[uld] 콘솔 오류 0', ERRS[:3])
            pg.close()

        # ═════════ [i18n] ═════════
        if want('i18n'):
            BASE_EN = BASE + 'index.html' + Q
            for lang in ('en', 'ja', 'zh-TW', 'vi', 'es', 'pt'):
                pg = br.new_page()
                hook(pg)
                pg.add_init_script("try{localStorage.setItem('dot-soccer-lang','%s');}catch(e){}" % lang)
                pg.goto(BASE_EN)
                pg.wait_for_timeout(1500)
                pg.evaluate(BOOT_NOLANG)
                pg.wait_for_timeout(200)
                pg.evaluate("() => { try { DS.V135.open(); } catch (e) {} }")
                pg.wait_for_timeout(500)
                txt = pg.evaluate("() => document.getElementById('modal').innerText")
                val = pg.evaluate("() => { var i=document.getElementById('v135-name'); return i ? i.value : ''; }")
                h1 = len(HANGUL.findall(txt))
                h2 = len(HANGUL.findall(val))
                ck(h1 == 0 and h2 == 0, '[i18n] %s 시트 Hangul 0자' % lang, (h1, h2, txt[:80]))
                shot(pg, 'i18n-%s' % lang)
                pg.close()

        # ═════════ [reg] ═════════
        if want('reg'):
            pg = br.new_page()
            hook(pg)
            boot(pg)
            sk = play_one(pg)
            ck(not (isinstance(sk, dict) and sk.get('err')), '[reg] 리그 1경기 완주', sk if not isinstance(sk, dict) else sk.get('err'))
            pg.wait_for_timeout(400)
            pg.evaluate("() => { try { DS.game.closeModal(); } catch (e) {} }")
            for tab in ('home', 'squad', 'club', 'shop'):
                pg.evaluate("(t) => DS.game.setTab(t)", tab)
                pg.wait_for_timeout(320)
            rows = pg.evaluate("() => document.querySelectorAll('.card, .rs-row, .mkt').length")
            ck(rows > 0, '[reg] 화면 렌더(카드 수)', rows)
            ck(not ERRS, '[reg] 콘솔 오류 0', ERRS[:4])
            shot(pg, 'reg-home')
            pg.close()
        br.close()

    ok = sum(1 for _, o, _ in RES if o)
    n = len(RES)
    print('\n=== v135 %s : %d/%d PASS (%.1fs) ===' % ('LIVE' if LIVE else 'LOCAL', ok, n, time.time() - t0))
    if ERRS:
        print('오류 기록:', ERRS[:6])
    sys.exit(0 if ok == n else 1)


if __name__ == '__main__':
    main()
