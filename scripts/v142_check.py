#!/usr/bin/env python3
"""v142 검수 — ① 상단 바 [우편함] 칩·빨간 배지(844×390·740×360 넘침 0)
   ② [우편함 | 공지] 2탭 모달 ③ 오픈 선물 우편 연동(받기 → v135 선택 시트 → 수령 완료·중복 0)
   ④ 모두 받기 ⑤ 공지 4건·접기/펼치기·읽음 ⑥ 뒤로가기(popstate) 닫기
   ⑦ 7개 언어(zh-TW 병합 오타 수정 포함) ⑧ 콘솔/페이지 오류 0
  python3 scripts/v142_check.py                 # 로컬
  DS_LIVE=1 python3 scripts/v142_check.py        # 라이브
  DS_ONLY=ui,mail python3 scripts/v142_check.py
"""
import os, sys, json, functools, http.server, socketserver, threading

os.environ.setdefault('PLAYWRIGHT_BROWSERS_PATH', '/workspace/.cache/ms-playwright')
os.environ.setdefault('LD_LIBRARY_PATH', '/workspace/.cache/syslibs/usr/lib/x86_64-linux-gnu')
from playwright.sync_api import sync_playwright  # noqa: E402

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PORT = int(os.environ.get('DS_PORT', '9397'))
VER = os.environ.get('VER', '142&b=163')
OUT = os.environ.get('OUT', '/workspace/downloads/v142')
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
Q = '?v=%s&notitle=1&noopening=1&lang=ko' % VER
BOOT = open(os.path.join(REPO, 'scripts', 'v141e_check.py'), encoding='utf-8').read().split('BOOT = """')[1].split('"""')[0]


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


FOUNDING = """
() => {
  const out = {};
  function click(sel) { const b = document.querySelector(sel); if (!b) { return false; } b.click(); return true; }
  out.country = click('[data-act="fdcountry"]');
  const i = document.getElementById('fdw-name');
  if (i && !String(i.value || '').trim()) { i.value = '꼬마일레븐'; }
  return out;
}"""


def founding(pg):
    """창단식 → 브리핑까지 실제 버튼으로."""
    steps = {}
    pg.wait_for_timeout(800)
    steps['country'] = pg.evaluate("() => { const b = document.querySelector('[data-act=\"fdcountry\"]'); if (!b) { return false; } b.click(); return true; }")
    pg.wait_for_timeout(600)
    pg.evaluate("() => { const i = document.getElementById('fdw-name'); if (i && !String(i.value || '').trim()) { i.value = '꼬마일레븐'; } }")
    steps['fddone'] = pg.evaluate("() => { const b = document.querySelector('[data-act=\"fddone\"]'); if (!b) { return false; } b.click(); return true; }")
    pg.wait_for_timeout(700)
    steps['mgr'] = pg.evaluate("() => { const b = document.querySelector('[data-act=\"fdmpick\"]'); if (!b) { return false; } b.click(); return true; }")
    pg.wait_for_timeout(700)
    pg.evaluate("() => { const bs = [].slice.call(document.querySelectorAll('[data-act=\"fddflip\"]')); bs.forEach(function (b) { b.click(); }); }")
    pg.wait_for_timeout(500)
    steps['draft'] = pg.evaluate("() => { const b = document.querySelector('[data-act=\"fddraftdone\"]'); if (!b) { return false; } b.click(); return true; }")
    pg.wait_for_timeout(700)
    steps['brief'] = pg.evaluate("() => { const b = document.querySelector('[data-act=\"fdbrief\"]'); if (!b) { return false; } b.click(); return true; }")
    pg.wait_for_timeout(600)
    for _ in range(14):
        r = pg.evaluate("() => { const b = document.querySelector('#m-sec [data-act=\"sectnext\"]'); if (!b) { return false; } b.click(); return true; }")
        if not r:
            break
        pg.wait_for_timeout(460)
    return steps


STATE = """() => { const S = DS.game.state();
  return { got: !!(S.openLegend && S.openLegend.got), seen: !!(S.openLegend && S.openLegend.seen),
    name: (S.openLegend && S.openLegend.name) || '', squad: S.squad.length, money: S.money,
    mail: S.mail ? { read: Object.keys(S.mail.read || {}).length, claimed: Object.keys(S.mail.claimed || {}).length } : null,
    openMail: DS.Mail ? DS.Mail.badge() : -1,
    modalOn: (document.getElementById('modal').className || '').indexOf('on') >= 0,
    v135: document.getElementById('modal').getAttribute('data-v135') === '1',
    sheet: (function () { const m = document.getElementById('modal'); return m.className.indexOf('on') >= 0 ? m.innerText.slice(0, 60).replace(/\\n/g, '|') : ''; })() }; }"""

MAILBOX = """() => { const m = document.getElementById('modal');
  const on = (m.className || '').indexOf('on') >= 0;
  const tabs = [].slice.call(m.querySelectorAll('.mb-tab')).map(function (b) { return { t: b.getAttribute('data-t'), on: b.className.indexOf('on') >= 0, txt: b.innerText.replace(/\\n/g, ' ') }; });
  const rows = [].slice.call(m.querySelectorAll('.mb-row')).map(function (r) {
    return { id: r.getAttribute('data-id'), ttl: (r.querySelector('.mb-ttl b') || {}).textContent || '',
      claim: !!r.querySelector('.mb-claim'), done: !!r.querySelector('.mb-done'),
      doneTxt: (r.querySelector('.mb-done') || {}).textContent || '', open: r.className.indexOf('open') >= 0,
      lines: r.querySelectorAll('.mb-line').length }; });
  const docs = [].slice.call(m.querySelectorAll('.mb-doc')).map(function (d) {
    return { id: d.getAttribute('data-id'), ttl: (d.querySelector('b') || {}).textContent || '', open: d.className.indexOf('open') >= 0,
      ps: d.querySelectorAll('.mb-doc-body p').length }; });
  const all = m.querySelector('.mb-all');
  return { on: on, tabs: tabs, rows: rows, docs: docs,
    sum: (m.querySelector('.mb-sum') || {}).textContent || '',
    allDisabled: all ? all.disabled : null,
    h: Math.round(m.getBoundingClientRect().height), w: Math.round(m.getBoundingClientRect().width),
    scrollOver: (function () { const b = m.querySelector('.mb-body'); return b ? Math.round(b.scrollWidth - b.clientWidth) : null; })() }; }"""

HEADER = """() => { const t = document.getElementById('topbar'); const chip = t.querySelector('.tb-mail');
  const b = chip ? chip.querySelector('.tb-gb') : null;
  const bars = t.querySelector('.tb-chips');
  const r = chip ? chip.getBoundingClientRect() : null; const br = t.getBoundingClientRect();
  return { chip: !!chip, badge: b ? b.textContent : null, hidden: b ? b.className.indexOf('hide') >= 0 : null,
    overflow: t.scrollWidth - t.clientWidth, chipsW: Math.round(bars.getBoundingClientRect().width),
    inBar: r ? (r.left >= br.left - 0.5 && r.right <= br.right + 0.5 && r.top >= br.top - 0.5 && r.bottom <= br.bottom + 0.5) : false,
    h: Math.round(br.height), label: chip ? chip.innerText.replace(/\\n/g, ' ') : '' }; }"""


def shot(pg, name):
    pg.screenshot(path=os.path.join(OUT, name + ('-live' if LIVE else '') + '.png'))


def wait_gift(pg, secs=16):
    """v135 오픈 선물 시트가 뜰 때까지 기다린다. 다른 시트(백과사전·브리핑)가 떠 있으면 닫아 준다."""
    n = 0
    for _ in range(int(secs * 4)):
        n += 1
        st = pg.evaluate("() => ({ v135: document.getElementById('modal').getAttribute('data-v135') === '1',\n          on: (document.getElementById('modal').className || '').indexOf('on') >= 0 })")
        if st['v135'] and st['on']:
            return True
        if st['on'] and n in (8, 20, 32):
            pg.evaluate("() => { try { DS.game.closeModal(); } catch (e) {} }")
        pg.wait_for_timeout(250)
    return False


def open_mail(pg, tab=None):
    pg.evaluate("() => { const b = document.querySelector('[data-act=\"mailbox\"]'); if (b) { b.click(); } }")
    pg.wait_for_timeout(320)
    if tab == 'notice':
        pg.evaluate("() => { const b = document.querySelector('[data-act=\"mbtab\"][data-t=\"notice\"]'); if (b) { b.click(); } }")
        pg.wait_for_timeout(280)


def main():
    with sync_playwright() as pw:
        br = pw.chromium.launch()

        # ═══ [ver] 버전·자산 ═══
        if want('ver'):
            ERRS.clear()
            pg = br.new_page(viewport={'width': 844, 'height': 390})
            hook(pg)
            pg.goto(BASE + 'index.html' + Q)
            pg.wait_for_timeout(2400)
            v = pg.evaluate("""async () => { const out = { ver: '', sw: '', files: [] };
              out.ver = [...document.querySelectorAll('script[src]')].map(s => s.getAttribute('src')).filter(s => s.indexOf('v142') >= 0).length;
              out.css = [...document.querySelectorAll('link[rel=stylesheet]')].map(s => s.getAttribute('href') || '').filter(s => s.indexOf('v142.css') >= 0).length;
              try { const r = await fetch('sw.js'); const t = await r.text(); out.sw = (t.match(/CACHE = '([^']+)'/) || [])[1] || ''; } catch (e) {}
              const list = ['css/v142.css', 'js/v142.js', 'js/i18n/v142-en.js', 'js/i18n/v142-zhtw.js'];
              for (const f of list) { try { const r = await fetch(f + '?v=142&b=163'); out.files.push([f, r.status]); } catch (e) { out.files.push([f, 0]); } }
              out.hasMail = !!(window.DS && DS.Mail);
              return out; }""")
            ck(v['ver'] == 19, '[ver] index.html 이 v142·v142b·v142c 스크립트 19개(v142.js + i18n 6 + v142b 6 + v142c 6)를 부른다', v['ver'])
            ck(v['css'] == 1, '[ver] css/v142.css 연결', v['css'])
            ck(v['sw'] == 'dot-soccer-v142c-20261210-1', '[ver] sw.js 캐시 이름', v['sw'])
            ck(all(s == 200 for _, s in v['files']), '[ver] v142 자산 HTTP 200', v['files'])
            ck(v['hasMail'], '[ver] DS.Mail 로드', v['hasMail'])
            ck(not ERRS, '[ver] 콘솔/페이지 오류 0', ERRS[:3])
            pg.close()

        # ═══ [ui] 상단 바 칩·배지 (844×390 · 740×360) ═══
        if want('ui'):
            for W, H in [(844, 390), (740, 360)]:
                ERRS.clear()
                ctx = br.new_context(viewport={'width': W, 'height': H})
                pg = ctx.new_page()
                hook(pg)
                pg.goto(BASE + 'index.html' + Q)
                pg.wait_for_timeout(800)
                pg.evaluate("""async () => { try { localStorage.clear();
                  const rs = await navigator.serviceWorker.getRegistrations(); for (const r of rs) { await r.unregister(); }
                  const ks = await caches.keys(); for (const k of ks) { await caches.delete(k); } } catch (e) {} }""")
                pg.goto(BASE + 'index.html' + Q)
                pg.wait_for_timeout(1700)
                founding(pg)
                pg.wait_for_timeout(900)
                pg.evaluate("() => { try { DS.game.closeModal(); } catch (e) {} }")
                pg.wait_for_timeout(400)
                h = pg.evaluate(HEADER)
                ck(h['chip'], '[ui %dx%d] 상단 바에 [우편함] 칩' % (W, H), h['label'])
                ck(h['overflow'] <= 0 and h['inBar'], '[ui %dx%d] 상단 바 넘침 0 · 칩이 바 안' % (W, H), 'overflow=%s inBar=%s' % (h['overflow'], h['inBar']))
                ck(h['badge'] and h['badge'] != '0' and not h['hidden'], '[ui %dx%d] 빨간 배지 숫자 표시' % (W, H), h['badge'])
                shot(pg, 'v142-topbar-%dx%d' % (W, H))
                open_mail(pg)
                box = pg.evaluate("""() => { const m = document.querySelector('#modal .sheet'); const b = document.querySelector('#modal .mb-body');
                  const r = m.getBoundingClientRect();
                  return { w: Math.round(r.width), h: Math.round(r.height), over: Math.round(b.scrollWidth - b.clientWidth),
                    vh: window.innerHeight, vw: window.innerWidth, tabs: document.querySelectorAll('.mb-tab').length }; }""")
                ck(box['tabs'] == 2 and box['over'] <= 0 and box['h'] <= box['vh'] and box['w'] <= box['vw'],
                   '[ui %dx%d] [우편함|공지] 2탭 모달 · 가로 넘침 0 · 화면 안' % (W, H), box)
                shot(pg, 'v142-mail-%dx%d' % (W, H))
                open_mail(pg, 'notice')
                pg.wait_for_timeout(200)
                ck(pg.evaluate("() => document.querySelectorAll('#modal .mb-doc').length") == 4, '[ui %dx%d] 공지 4건' % (W, H))
                shot(pg, 'v142-notice-%dx%d' % (W, H))
                ck(not ERRS, '[ui %dx%d] 콘솔/페이지 오류 0' % (W, H), ERRS[:3])
                ctx.close()

        # ═══ [mail] 우편함 탭 · 오픈 선물 연동 · 읽음 · 뒤로가기 ═══
        if want('mail'):
            ERRS.clear()
            ctx = br.new_context(viewport={'width': 844, 'height': 390})
            pg = ctx.new_page()
            hook(pg)
            pg.goto(BASE + 'index.html' + Q)
            pg.wait_for_timeout(800)
            pg.evaluate("""async () => { try { localStorage.clear();
              const rs = await navigator.serviceWorker.getRegistrations(); for (const r of rs) { await r.unregister(); }
              const ks = await caches.keys(); for (const k of ks) { await caches.delete(k); } } catch (e) {} }""")
            pg.goto(BASE + 'index.html' + Q)
            pg.wait_for_timeout(1700)
            founding(pg)
            pg.wait_for_timeout(900)
            # 실제 유저 흐름 그대로 — 자동 팝업에서 후보를 골라 영입
            got = wait_gift(pg, 16)
            st0 = pg.evaluate(STATE)
            if not st0['got']:
                pg.evaluate("() => { const b = document.querySelector('[data-act=\"olpick\"]'); if (b) { b.click(); } }")
                pg.wait_for_timeout(250)
                pg.evaluate("() => { const b = document.querySelector('[data-act=\"olclaim\"]'); if (b) { b.click(); } }")
                pg.wait_for_timeout(600)
            pg.evaluate("() => { try { DS.game.closeModal(); } catch (e) {} }")
            pg.wait_for_timeout(400)
            st0 = pg.evaluate(STATE)
            ck(got and st0['got'], '[mail] 창단 직후 오픈 선물 자동 팝업 → 영입(got=1)', '%s / %s' % (got, st0['name']))
            # 우편함 === 받은 뒤에는 '수령 완료'
            open_mail(pg)
            mb = pg.evaluate(MAILBOX)
            gift = [r for r in mb['rows'] if r['id'] == 'open-gift']
            ck(len(mb['rows']) == 3, '[mail] 우편 3통(오픈 선물·창단 축하·업데이트)', [r['id'] for r in mb['rows']])
            ck(gift and gift[0]['done'] and not gift[0]['claim'], '[mail] 이미 받은 구단 → 오픈 선물 우편이 수령 완료', gift[0]['doneTxt'] if gift else 'none')
            ck(mb['allDisabled'] is True, '[mail] 모두 받기 비활성(받을 우편 0)', mb['sum'])
            shot(pg, 'v142-mail-claimed-844x390')
            # 중복 지급 차단
            squad0 = st0['squad']
            dup = pg.evaluate("() => DS.Mail.claim('open-gift')")
            pg.wait_for_timeout(200)
            st1 = pg.evaluate(STATE)
            ck(dup is False and st1['squad'] == squad0, '[mail] 직접 claim() 호출도 중복 지급 0', 'ret=%s squad %s→%s' % (dup, squad0, st1['squad']))
            # 뒤로가기로 모달 닫기
            opened = pg.evaluate("() => { try { DS.Mail.open('mail'); } catch (e) { return false; } return true; }")
            pg.wait_for_timeout(300)
            pg.go_back()
            pg.wait_for_timeout(500)
            closed = pg.evaluate("() => (document.getElementById('modal').className || '').indexOf('on') < 0")
            ck(opened and closed, '[mail] 안드로이드 뒤로가기(popstate)로 모달 닫힘', {'opened': opened, 'closed': closed})
            # 공지 읽음 → 배지 감소
            b_before = pg.evaluate("() => DS.Mail.badge()")
            open_mail(pg, 'notice')
            pg.wait_for_timeout(300)
            b_after = pg.evaluate("() => DS.Mail.badge()")
            ck(b_after < b_before, '[mail] 공지 탭을 열면 배지가 줄어든다', '%s → %s' % (b_before, b_after))
            # 공지 펼치기
            pg.evaluate("() => { const d = document.querySelector('#modal .mb-doc'); if (d) { d.click(); } }")
            pg.wait_for_timeout(250)
            mb2 = pg.evaluate(MAILBOX)
            ck(mb2['docs'][0]['open'] and mb2['docs'][0]['ps'] >= 2, '[mail] 공지 펼치기(본문 2줄 이상)', mb2['docs'][0])
            shot(pg, 'v142-notice-open-844x390')
            # 세이브에 읽음·수령 기록
            st2 = pg.evaluate(STATE)
            ck(st2['mail'] and st2['mail']['read'] >= 3, '[mail] 읽음 기록이 세이브(S.mail.read)에 남는다', st2['mail'])
            pg.evaluate("() => { try { DS.game.closeModal(); } catch (e) {} }")
            ck(not ERRS, '[mail] 콘솔/페이지 오류 0', ERRS[:3])
            ctx.close()

        # ═══ [claim] 미수령 상태에서 우편함 [받기] → v135 선택 시트 → 영입 ═══
        if want('claim'):
            ERRS.clear()
            ctx = br.new_context(viewport={'width': 844, 'height': 390})
            pg = ctx.new_page()
            hook(pg)
            pg.goto(BASE + 'index.html' + Q)
            pg.wait_for_timeout(800)
            pg.evaluate("""async () => { try { localStorage.clear();
              const rs = await navigator.serviceWorker.getRegistrations(); for (const r of rs) { await r.unregister(); }
              const ks = await caches.keys(); for (const k of ks) { await caches.delete(k); } } catch (e) {} }""")
            pg.goto(BASE + 'index.html' + Q)
            pg.wait_for_timeout(1700)
            founding(pg)
            pg.wait_for_timeout(1100)
            # 선물을 '미수령'으로 되돌린다(팝업을 닫아 자동 지급된 상태를 해제)
            pg.evaluate("() => { try { DS.game.closeModal(); } catch (e) {} DS.V135.reset(); }")
            pg.wait_for_timeout(400)
            st = pg.evaluate(STATE)
            ck(not st['got'], '[claim] 미수령 상태 준비(openLegend 해제)', st['got'])
            open_mail(pg)
            mb = pg.evaluate(MAILBOX)
            gift = [r for r in mb['rows'] if r['id'] == 'open-gift'][0]
            ck(gift['claim'] and not gift['done'], '[claim] 오픈 선물 우편이 [받기] 대기', gift)
            ck(mb['allDisabled'] is False, '[claim] 모두 받기 활성', mb['sum'])
            shot(pg, 'v142-mail-claimable-844x390')
            pg.evaluate("() => { const b = document.querySelector('#modal [data-act=\"mbclaim\"]'); if (b) { b.click(); } }")
            pg.wait_for_timeout(500)
            st2 = pg.evaluate(STATE)
            ck(st2['v135'] and st2['modalOn'], '[claim] [받기] → v135 선수 선택 시트가 열린다', st2['sheet'])
            shot(pg, 'v142-mail-to-gift-844x390')
            squad0 = st2['squad']
            pg.evaluate("() => { const b = document.querySelector('[data-act=\"olpick\"]'); if (b) { b.click(); } }")
            pg.wait_for_timeout(250)
            pg.evaluate("() => { const b = document.querySelector('[data-act=\"olclaim\"]'); if (b) { b.click(); } }")
            pg.wait_for_timeout(600)
            st3 = pg.evaluate(STATE)
            ck(st3['got'] and st3['squad'] == squad0 + 1, '[claim] 영입 확정 → 1군 +1 · got=1', 'squad %s→%s name=%s' % (squad0, st3['squad'], st3['name']))
            pg.evaluate("() => { try { DS.Mail.open('mail'); } catch (e) {} }")
            pg.wait_for_timeout(350)
            mb3 = pg.evaluate(MAILBOX)
            gift3 = [r for r in mb3['rows'] if r['id'] == 'open-gift'][0]
            ck(gift3['done'] and not gift3['claim'], '[claim] 수령 뒤 우편함이 수령 완료로 바뀐다', gift3['doneTxt'])
            shot(pg, 'v142-mail-after-claim-844x390')
            # 모두 받기 경로 — 다시 미수령으로 되돌려 [모두 받기] → 시트
            pg.evaluate("() => { try { DS.game.closeModal(); } catch (e) {} DS.V135.reset(); }")
            pg.wait_for_timeout(300)
            pg.evaluate("() => { try { DS.Mail.open('mail'); } catch (e) {} }")
            pg.wait_for_timeout(300)
            pg.evaluate("() => { const b = document.querySelector('#modal [data-act=\"mball\"]'); if (b) { b.click(); } }")
            pg.wait_for_timeout(450)
            st4 = pg.evaluate(STATE)
            ck(st4['v135'] or st4['got'], '[claim] 모두 받기 → 오픈 선물 선택 시트', st4['sheet'])
            ck(not ERRS, '[claim] 콘솔/페이지 오류 0', ERRS[:3])
            ctx.close()

        # ═══ [i18n] 7개 언어 · zh-TW 병합 오타 수정 ═══
        if want('i18n'):
            ERRS.clear()
            pg = br.new_page(viewport={'width': 844, 'height': 390})
            hook(pg)
            pg.goto(BASE + 'index.html' + Q)
            pg.wait_for_timeout(800)
            pg.evaluate("""async () => { try { localStorage.clear();
              const rs = await navigator.serviceWorker.getRegistrations(); for (const r of rs) { await r.unregister(); }
              const ks = await caches.keys(); for (const k of ks) { await caches.delete(k); } } catch (e) {} }""")
            pg.goto(BASE + 'index.html' + Q)
            pg.wait_for_timeout(1700)
            founding(pg)
            pg.wait_for_timeout(900)
            pg.evaluate("() => { try { DS.game.closeModal(); } catch (e) {} }")
            pg.wait_for_timeout(300)
            # zh-TW 병합 오타 — v138·v141b 사전이 실제로 번체로 들어왔는지
            zt = pg.evaluate("""() => { DS.I18N.setLang('zh-TW'); return {
              v141b: DS.I18N.t('전방압박'), v138: DS.I18N.t('성향 변경권'), v142: DS.I18N.t('우편함') }; }""")
            ck(zt['v141b'] == '前場壓迫', '[i18n] zh-TW v141b 사전(터치라인) 병합 수정', zt['v141b'])
            ck(zt['v138'] == '性格變更券', '[i18n] zh-TW v138 사전(성향 변경권) 병합 수정', zt['v138'])
            ck(zt['v142'] == '信箱', '[i18n] zh-TW v142 우편함', zt['v142'])
            for lang, w1, w2 in [('en', 'Mailbox', 'Notices'), ('ja', 'メールボックス', 'お知らせ'), ('zh-TW', '信箱', '公告'),
                                 ('vi', 'Hộp thư', 'Thông báo'), ('es', 'Buzón', 'Anuncios'), ('pt', 'Caixa de entrada', 'Avisos')]:
                pg.evaluate("(l) => { DS.I18N.setLang(l); DS.Mail.open('mail'); }", lang)
                pg.wait_for_timeout(350)
                txt = pg.evaluate("""() => { const m = document.querySelector('#modal .mb-sheet');
                  const t = [].slice.call(m.querySelectorAll('.mb-tab span')).map(function (s) { return s.textContent; });
                  const hangul = (m.innerText.match(/[\\uac00-\\ud7a3]+/g) || []);
                  return { tabs: t, hangul: hangul.slice(0, 6), n: hangul.length, sum: (m.querySelector('.mb-sum') || {}).textContent || '' }; }""")
                ck(txt['tabs'][:2] == [w1, w2] and txt['n'] == 0, '[i18n] %s 우편함·공지 라벨 번역 · 한글 잔여 0' % lang, txt)
                if lang in ('en', 'zh-TW'):
                    shot(pg, 'v142-mail-%s-844x390' % lang)
                pg.evaluate("() => { try { DS.game.closeModal(); } catch (e) {} }")
                pg.wait_for_timeout(150)
            pg.evaluate("() => DS.I18N.setLang('ko')")
            ck(not ERRS, '[i18n] 콘솔/페이지 오류 0', ERRS[:3])
            pg.close()

        # ═══ [ops] DS.Mail.add — 운영·점검·시즌 보상을 한 줄로 얹기(세이브 연동) ═══
        if want('ops'):
            ERRS.clear()
            pg = br.new_page(viewport={'width': 844, 'height': 390})
            hook(pg)
            pg.goto(BASE + 'index.html' + Q)
            pg.wait_for_timeout(2400)
            pg.evaluate(BOOT)
            pg.wait_for_timeout(400)
            pg.evaluate("""() => { DS.Mail.add({ id: 'qa-ops-1', ic: '🛠', from: '운영팀', tag: '보상',
              title: '점검 보상 우편(검수)', lines: ['점검 보상이 도착했습니다.', '잠시 불편을 드려 죄송합니다.'],
              reward: { type: 'money', n: 1200 }, expire: '2026년 12월 31일까지' }); }""")
            pg.wait_for_timeout(250)
            money0 = pg.evaluate("() => DS.game.state().money")
            pg.evaluate("() => { try { DS.Mail.open('mail'); } catch (e) {} }")
            pg.wait_for_timeout(300)
            mb = pg.evaluate(MAILBOX)
            op = [r for r in mb['rows'] if r['id'] == 'qa-ops-1']
            ck(len(op) == 1 and op[0]['claim'], '[ops] DS.Mail.add 로 운영 보상 우편 1통 도착', op)
            pg.evaluate("() => { const b = document.querySelector('#modal [data-act=\"mbclaim\"]'); if (b) { b.click(); } }")
            pg.wait_for_timeout(500)
            money1 = pg.evaluate("() => DS.game.state().money")
            ck(money1 == money0 + 1200, '[ops] [받기] → 금화 1,200 지급', '%s → %s' % (money0, money1))
            again = pg.evaluate("() => DS.Mail.claim('qa-ops-1')")
            money2 = pg.evaluate("() => DS.game.state().money")
            ck(again is False and money2 == money1, '[ops] 중복 수령 0', 'ret=%s %s' % (again, money2))
            # 세이브에 남는가 — 새로고침 뒤에도 '수령 완료'
            pg.reload()
            pg.wait_for_timeout(2600)
            pg.evaluate("() => { try { DS.game.closeModal(); } catch (e) {} }")
            pg.wait_for_timeout(300)
            pg.evaluate("() => { try { DS.Mail.open('mail'); } catch (e) {} }")
            pg.wait_for_timeout(350)
            mb2 = pg.evaluate(MAILBOX)
            op2 = [r for r in mb2['rows'] if r['id'] == 'qa-ops-1']
            ck(bool(op2) and op2[0]['done'], '[ops] 새로고침 뒤에도 수령 완료로 남는다(세이브)', op2)
            shot(pg, 'v142-mail-ops-844x390')
            ck(not ERRS, '[ops] 콘솔/페이지 오류 0', ERRS[:3])
            pg.close()

        # ═══ [reset] 게임 초기화(resetgo) 뒤 우편함·배지가 새 구단 기준으로 돌아간다 ═══
        if want('reset'):
            ERRS.clear()
            ctx = br.new_context(viewport={'width': 844, 'height': 390})
            pg = ctx.new_page()
            hook(pg)
            pg.goto(BASE + 'index.html' + Q)
            pg.wait_for_timeout(800)
            pg.evaluate("""async () => { try { localStorage.clear();
              const rs = await navigator.serviceWorker.getRegistrations(); for (const r of rs) { await r.unregister(); }
              const ks = await caches.keys(); for (const k of ks) { await caches.delete(k); } } catch (e) {} }""")
            pg.goto(BASE + 'index.html' + Q)
            pg.wait_for_timeout(1700)
            founding(pg)
            pg.wait_for_timeout(800)
            wait_gift(pg, 8)
            pg.evaluate("() => { const b = document.querySelector('[data-act=\"olpick\"]'); if (b) { b.click(); } }")
            pg.wait_for_timeout(200)
            pg.evaluate("() => { const b = document.querySelector('[data-act=\"olclaim\"]'); if (b) { b.click(); } }")
            pg.wait_for_timeout(500)
            before = pg.evaluate(STATE)
            # 초기화 → 재창단
            pg.evaluate("() => { const b = document.createElement('button'); b.setAttribute('data-act', 'reset'); document.body.appendChild(b); b.click(); b.remove(); }")
            pg.wait_for_timeout(500)
            pg.evaluate("() => { const b = document.querySelector('[data-act=\"resetgo\"]'); if (b) { b.click(); } }")
            pg.wait_for_timeout(900)
            founding(pg)
            pg.wait_for_timeout(900)
            pg.evaluate("() => { try { DS.game.closeModal(); } catch (e) {} }")
            pg.wait_for_timeout(300)
            after = pg.evaluate(STATE)
            pg.evaluate("() => { try { DS.Mail.open('mail'); } catch (e) {} }")
            pg.wait_for_timeout(350)
            mb = pg.evaluate(MAILBOX)
            g2 = [r for r in mb['rows'] if r['id'] == 'open-gift']
            ck(before['got'] and not after['got'], '[reset] 초기화 뒤 새 구단은 오픈 선물을 다시 받을 수 있다', '%s → %s' % (before['got'], after['got']))
            ck(bool(g2) and g2[0]['claim'], '[reset] 새 구단 우편함에 오픈 선물이 [받기] 상태로 도착', g2)
            ck(pg.evaluate("() => DS.Mail.badge()") >= 1, '[reset] 배지도 새 구단 기준으로 다시 계산', pg.evaluate("() => DS.Mail.badge()"))
            ck(not ERRS, '[reset] 콘솔/페이지 오류 0', ERRS[:3])
            ctx.close()

        br.close()
    pass_n = sum(1 for _, ok, _ in RES if ok)
    print('\n== v142 검수 %d/%d PASS · 오류 %d ==' % (pass_n, len(RES), len(ERRS)))
    for n, ok, d in RES:
        if not ok:
            print('  FAIL', n, d[:200])
    sys.exit(0 if pass_n == len(RES) else 1)


main()
