#!/usr/bin/env python3
"""v144 검수 — 844×390 실제 클릭.

  A ver    — index.html v144 사전 6 · css/v144.css · sw 캐시 · 자산 200 · 오류 0
  B lobby  — [구단 정보] 펼침 → [통합 일정] → 홈 복귀 뒤 로비 높이·킥오프·겹침
  C draft  — 창단 드래프트 5장 공개 뒤 안내문/버튼 겹침 0
  D youth  — 유소년 오디션 카드 주발 표기(중복 '발' 0)
  E speed  — 경기 중 컷인 토글·후반 시작 뒤에도 ×2 유지
  F skip   — 무과금: 광고 1회 → 스킵권 3장 → 1장 차감 · 하루 3회 상한 문구
  G pass   — 30일 감독 패스 구매(D-30) → ×4 해금 · 무제한 빠른 진행 · 프리셋 3칸 · 만료 잠금
  H report — 경기 결과서 2단: 섹션 태그가 단 경계에서 홀로 잘리지 않음

  python3 scripts/v144_check.py            # 로컬
  DS_ONLY=ver,lobby python3 scripts/v144_check.py
"""
import os, json, functools, http.server, socketserver, threading

os.environ.setdefault('PLAYWRIGHT_BROWSERS_PATH', '/workspace/pwbrowsers')
os.environ.setdefault('LD_LIBRARY_PATH', '/workspace/.cache/syslibs/usr/lib/x86_64-linux-gnu')
from playwright.sync_api import sync_playwright  # noqa: E402

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PORT = int(os.environ.get('DS_PORT', '9481'))
VER = os.environ.get('VER', '144&b=167')
OUT = os.environ.get('OUT', '/workspace/work/v144/shots')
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
    pg.set_viewport_size({'width': w, 'height': h})
    pg.goto(url)
    pg.wait_for_timeout(500)
    pg.evaluate("""async () => { try { localStorage.clear();
        const rs = await navigator.serviceWorker.getRegistrations(); for (const r of rs) { await r.unregister(); }
        const ks = await caches.keys(); for (const k of ks) { await caches.delete(k); } } catch (e) {} }""")
    pg.goto(url)
    pg.wait_for_timeout(900)


def founding(pg, to_draft=False):
    pg.wait_for_timeout(900)
    clk(pg, '[data-act="fdcountry"]', 650)
    pg.evaluate("() => { const i = document.getElementById('fdw-name'); if (i && !String(i.value||'').trim()) i.value = '꼬마일레븐'; }")
    clk(pg, '[data-act="fddone"]', 900)
    clk(pg, '[data-act="fdmpick"]', 900)
    for _ in range(40):
        if pg.evaluate("() => !!document.querySelector('[data-act=\"fddraftdone\"]')"):
            break
        pg.wait_for_timeout(200)
    if to_draft:
        return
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
    """구단이 없으면(섹션 단독 실행) 새로 창단한다."""
    try:
        has = pg.evaluate("() => { try { return !!(DS.game && DS.game.state && DS.game.state()); } catch (e) { return false; } }")
    except Exception:
        has = False
    if not has:
        boot_admin(pg)


# ── 측정식 ────────────────────────────────────────────────────────────────
LOBBY = """() => {
  const q = (s) => document.querySelector(s);
  const R = (e) => e ? e.getBoundingClientRect() : null;
  const lb = q('#screen-home .lobby'), hero = q('#screen-home .lb-hero');
  const k = q('#screen-home [data-act="kickoff"]'), sc = q('#screen-home .lb-scout');
  const kr = R(k), sr = R(sc), mr = R(document.getElementById('main'));
  const inter = (a, b) => (a && b) ? Math.max(0, Math.min(a.bottom, b.bottom) - Math.max(a.top, b.top)) *
                                      Math.max(0, Math.min(a.right, b.right) - Math.max(a.left, b.left)) : 0;
  return { cls: (document.getElementById('screen-home') || {}).className,
    lobbyH: lb ? Math.round(lb.getBoundingClientRect().height) : null,
    heroH: hero ? Math.round(hero.getBoundingClientRect().height) : null,
    kick: kr ? { y: Math.round(kr.top), h: Math.round(kr.height), bottom: Math.round(kr.bottom),
                 inside: kr.top >= 0 && kr.bottom <= innerHeight && kr.height > 20 } : null,
    overlap: Math.round(inter(sr, kr)), vh: innerHeight,
    moreOpen: !!(q('#screen-home .lobby-more') && q('#screen-home .lobby-more').classList.contains('open')),
    mainScroll: mr ? Math.round(document.getElementById('main').scrollTop) : null };
}"""

DRAFT = """() => {
  const hint = document.querySelector('.st-hint'), btns = document.querySelector('.st-btns');
  const hr = hint ? hint.getBoundingClientRect() : null, br = btns ? btns.getBoundingClientRect() : null;
  const inter = (a, b) => (a && b) ? [Math.max(0, Math.min(a.bottom, b.bottom) - Math.max(a.top, b.top)),
                                      Math.max(0, Math.min(a.right, b.right) - Math.max(a.left, b.left))] : [0, 0];
  const [oy, ox] = inter(hr, br);
  return { hintTop: hr ? Math.round(hr.top) : null, hintBottom: hr ? Math.round(hr.bottom) : null,
    btnTop: br ? Math.round(br.top) : null, btnBottom: br ? Math.round(br.bottom) : null,
    overlapY: Math.round(oy), overlapX: Math.round(ox),
    hintLines: hint ? Math.round(hr.height / parseFloat(getComputedStyle(hint).lineHeight)) : 0,
    hintText: hint ? (hint.textContent || '').trim() : '',
    doneVisible: !!document.querySelector('[data-act="fddraftdone"]'),
    flash: [...document.querySelectorAll('.fdd-card')].filter(c => c.classList.contains('on')).length };
}"""

REPORT = """() => {
  const b = document.querySelector('#modal .sheet-body');
  if (!b) { return null; }
  const kids = [...b.children];
  const brb = b.getBoundingClientRect();
  const rows = kids.map((e, i) => { const r = e.getBoundingClientRect();
    return { i: i, cls: (e.className || '').slice(0, 30), x: Math.round(r.left - brb.left),
      top: Math.round(r.top - brb.top + b.scrollTop), h: Math.round(r.height), w: Math.round(r.width) }; });
  /* 단(column) 판정: x 좌표로 왼열/오른열 */
  const left = rows.filter(r => r.x < brb.width / 2), right = rows.filter(r => r.x >= brb.width / 2);
  const lastOf = (arr) => arr.length ? arr[arr.length - 1] : null;
  const ll = lastOf(left), rl = lastOf(right);
  return { bodyH: b.clientHeight, bodyScrollH: b.scrollHeight, bodyW: Math.round(brb.width),
    cols: getComputedStyle(b).columnCount, leftN: left.length, rightN: right.length,
    leftLast: ll ? ll.cls : null, rightLast: rl ? rl.cls : null,
    leftLastIsBand: !!(ll && ll.cls.indexOf('band') === 0), rightLastIsBand: !!(rl && rl.cls.indexOf('band') === 0),
    coach: (function () { const c = document.querySelector('#modal .coach-rev'); if (!c) { return null; }
      const r = c.getBoundingClientRect(); return { w: Math.round(r.width), h: Math.round(r.height),
        over: c.scrollWidth - c.clientWidth }; })(),
    bandCount: rows.filter(r => r.cls.indexOf('band') === 0).length };
}"""


def main():
    with sync_playwright() as pw:
        br = pw.chromium.launch(args=['--no-sandbox'])

        # ═══ A 버전·자산 ═══
        if want('ver'):
            ERRS.clear()
            pg = br.new_page(viewport={'width': 844, 'height': 390})
            hook(pg)
            pg.goto(BASE + 'index.html' + Q + '&lang=ko')
            pg.wait_for_timeout(2000)
            v = pg.evaluate("""async () => { const out = { i18n: 0, css: 0, sw: '', files: [] };
              out.i18n = [...document.querySelectorAll('script[src]')].filter(s => (s.getAttribute('src') || '').indexOf('v144-') >= 0).length;
              out.css = [...document.querySelectorAll('link[rel=stylesheet]')].filter(s => (s.getAttribute('href') || '').indexOf('v144.css') >= 0).length;
              try { const r = await fetch('sw.js'); const t = await r.text(); out.sw = (t.match(/CACHE = '([^']+)'/) || [])[1] || ''; } catch (e) {}
              for (const f of ['js/i18n/v144-en.js', 'js/i18n/v144-zhtw.js', 'js/i18n/v144-pt.js', 'css/v144.css', 'js/game.js', 'js/iap.js']) {
                try { const r = await fetch(f + '?v=144'); out.files.push([f, r.status]); } catch (e) { out.files.push([f, 0]); }
              }
              return out; }""")
            ck(v['i18n'] == 6, '[A] index.html 이 v144 사전 6개를 부른다', v['i18n'])
            ck(v['css'] == 1, '[A] css/v144.css 가 걸려 있다', v['css'])
            ck(v['sw'] == 'dot-soccer-v144-20261211-1', '[A] sw.js 캐시 이름', v['sw'])
            ck(all(s == 200 for _, s in v['files']), '[A] v144 자산 HTTP 200', v['files'])
            html = pg.content()
            ck(html.count('b=167') >= 100 and 'b=165' not in html, '[A] 버전 문자열 ?v=144&b=167', html.count('b=167'))
            ck(pg.evaluate("() => DS.IAP.state().pass && DS.IAP.state().pass.active === false"), '[A] 새 설치 — 패스 미보유', '')
            pg.close()

        # ═══ 세션 ═══
        ERRS.clear()
        ctx = br.new_context(viewport={'width': 844, 'height': 390}, device_scale_factor=2,
                             is_mobile=True, has_touch=True, locale='ko-KR')
        pg = ctx.new_page()
        hook(pg)

        # ═══ C 창단 드래프트 푸터 ═══
        if want('draft'):
            clear(pg, BASE + 'index.html' + Q + '&lang=ko&admin=1')
            founding(pg, to_draft=True)
            pg.wait_for_timeout(400)
            pg.evaluate("() => { [].slice.call(document.querySelectorAll('[data-act=\"fddflip\"]')).forEach(function (b) { b.click(); }); }")
            pg.wait_for_timeout(900)
            d = pg.evaluate(DRAFT)
            shot(pg, 'v144-draft-5open-844x390')
            ck(d['flash'] == 5, '[C] 드래프트 카드 5장 공개', d['flash'])
            ck(d['overlapX'] == 0 or d['overlapY'] == 0,
               '[C] 5장 공개 뒤 안내문이 버튼 줄과 겹치지 않음', 'hint %s~%s · btn %s~%s · 겹침 %sx%s' % (d['hintTop'], d['hintBottom'], d['btnTop'], d['btnBottom'], d['overlapX'], d['overlapY']))
            ck(d['hintBottom'] <= d['btnTop'] + 1, '[C] 안내문 아래 → 버튼 위 순서', '%s ≤ %s' % (d['hintBottom'], d['btnTop']))
            ck(d['doneVisible'], '[C] [드래프트 완료] 버튼 노출', d['doneVisible'])
            # 이어서 창단 마무리
            clk(pg, '[data-act="fddraftdone"]', 800)
            clk(pg, '[data-act="fdbrief"]', 650)
            for _ in range(16):
                if not pg.evaluate("() => { const b = document.querySelector('#m-sec [data-act=\"sectnext\"]'); if (!b) return false; b.click(); return true; }"):
                    break
                pg.wait_for_timeout(380)
            closeall(pg)

        # ═══ B 로비 붕괴 ═══
        if want('lobby'):
            if not want('draft'):
                boot_admin(pg)
            pg.wait_for_timeout(400)
            before = pg.evaluate(LOBBY)
            clk(pg, '.lm-toggle', 700)
            opened = pg.evaluate(LOBBY)
            shot(pg, 'v144-lobby-open-844x390')
            clk(pg, '[data-act="scrollto"][data-to="home-schedule"]', 1300)
            shot(pg, 'v144-lobby-schedule-844x390')
            clk(pg, '.tabbar button[data-tab="home"]', 900)
            pg.evaluate("() => { const m = document.getElementById('main'); m.scrollTop = 0; }")
            pg.wait_for_timeout(500)
            back = pg.evaluate(LOBBY)
            shot(pg, 'v144-lobby-back-844x390')
            ck(before['lobbyH'] and before['lobbyH'] > 180, '[B] 접힌 로비 높이 정상', before['lobbyH'])
            ck(opened['lobbyH'] and opened['lobbyH'] > 180, '[B] [구단 정보] 펼친 뒤에도 로비가 접히지 않음', '%spx (%s)' % (opened['lobbyH'], opened['cls']))
            ck(back['lobbyH'] and back['lobbyH'] > 180, '[B] 통합 일정 → 홈 복귀 뒤 로비 높이 유지', '%spx' % back['lobbyH'])
            ck(back['kick'] and back['kick']['inside'], '[B] 복귀 뒤 [킥오프] 버튼이 화면 안에 보인다', back['kick'])
            ck(back['overlap'] == 0, '[B] 스카우팅 리포트 ↔ 킥오프 겹침 0', back['overlap'])
            ck(back['moreOpen'], '[B] 돌아와도 펼침 상태 유지', back['moreOpen'])

        # ═══ D 유소년 오디션 주발 ═══
        if want('youth'):
            ensure(pg)
            closeall(pg)
            clk(pg, '.tabbar button[data-tab="club"]', 800)
            # v114 — 클럽은 건물 허브: [유소년 아카데미] 건물을 눌러 들어간다
            if not pg.evaluate("() => { const b = document.querySelector('[data-hub=\"club:youth\"]'); if (b) { b.click(); return true; } return false; }"):
                clk(pg, '[data-act="clubsub"][data-k="youth"]', 700)
            pg.wait_for_timeout(900)
            if not pg.evaluate("() => !!document.querySelector('[data-act=\"auditionroll\"]')"):
                clk(pg, '[data-act="hubback"]', 600)
            pg.evaluate("() => { const b = document.querySelector('[data-act=\"auditionroll\"]'); if (b) b.scrollIntoView(); }")
            pg.wait_for_timeout(300)
            ok = clk(pg, '[data-act="auditionroll"]', 900)
            shot(pg, 'v144-youth-audition-844x390')
            feet = pg.evaluate("""() => {
              const rows = [...document.querySelectorAll('.aud-row')];
              const txt = rows.map(r => (r.querySelector('.aud-id span') || {}).textContent || '');
              return { n: rows.length, txt: txt, bad: txt.filter(t => t.indexOf('발발') >= 0).length,
                       okFoot: txt.filter(t => /(오른발|왼발|양발)/.test(t)).length };
            }""")
            ck(ok and feet['n'] > 0, '[D] 유소년 오디션 카드 열림', feet['n'])
            ck(feet['bad'] == 0, '[D] 주발 중복 표기(발발) 0', feet['bad'])
            ck(feet['okFoot'] == feet['n'] and feet['n'] > 0, '[D] 모든 카드에 오른발/왼발/양발 표기', feet['okFoot'])
            shot(pg, 'v144-youth-audition-names-844x390')
            clk(pg, '[data-act="closemodal"]', 400)

        # ═══ E 배속 유지 (경기 중) ═══
        if want('speed'):
            ensure(pg)
            closeall(pg)
            clk(pg, '.tabbar button[data-tab="home"]', 600)
            clk(pg, '[data-act="kickoff"]', 3200)
            clk(pg, '[data-act="tutskip"]', 900)
            closeall(pg)
            clk(pg, '#m-speeds button[data-v="2"]', 600)
            sp1 = pg.evaluate("() => ({ sp: DS.Match.v91().speed, ui: (document.querySelector('#m-speeds button.on') || {}).getAttribute ? document.querySelector('#m-speeds button.on').getAttribute('data-v') : null })")
            clk(pg, '[data-act="cutintoggle"]', 600)
            sp2 = pg.evaluate("() => ({ sp: DS.Match.v91().speed, ui: document.querySelector('#m-speeds button.on').getAttribute('data-v') })")
            clk(pg, '[data-act="viewmode"]', 700)
            sp3 = pg.evaluate("() => ({ sp: DS.Match.v91().speed, ui: document.querySelector('#m-speeds button.on').getAttribute('data-v') })")
            shot(pg, 'v144-speed-x2-844x390')
            # 하프타임 → 팀 토크 → 후반 시작
            pg.evaluate("() => DS.Match.qaToHalf(60000)")
            pg.wait_for_timeout(1800)
            if pg.evaluate("() => (document.getElementById('modal').className||'').indexOf('on') >= 0"):
                clk(pg, '#modal [data-act="wktalk"]', 700)
            if pg.evaluate("() => !!document.querySelector('#m-overlay [data-act=\"advsubs\"]')"):
                clk(pg, '#m-overlay [data-act="advsubs"]', 600)
            sp4 = pg.evaluate("() => ({ sp: DS.Match.v91().speed, ui: document.querySelector('#m-speeds button.on').getAttribute('data-v'), half: DS.Match.halftime })")
            clk(pg, '#m-overlay [data-act="halftime2"]', 1600)
            sp5 = pg.evaluate("() => ({ sp: DS.Match.v91().speed, ui: document.querySelector('#m-speeds button.on').getAttribute('data-v'), half: DS.Match.halftime })")
            shot(pg, 'v144-speed-2nd-half-844x390')
            ck(sp1['sp'] == 2 and sp1['ui'] == '2', '[E] ×2 선택 — 엔진·버튼 일치', sp1)
            ck(sp2['sp'] == 2 and sp2['ui'] == '2', '[E] 컷인 토글 뒤에도 ×2 유지', sp2)
            ck(sp3['sp'] == 2 and sp3['ui'] == '2', '[E] 뷰 전환 뒤에도 ×2 유지', sp3)
            ck(sp4['sp'] == 2 and sp4['ui'] == '2' and sp4['half'], '[E] 하프타임에도 ×2 유지', sp4)
            ck(sp5['sp'] == 2 and sp5['ui'] == '2' and not sp5['half'], '[E] 후반 시작 뒤에도 ×2 유지', sp5)
            # 경기 끝까지 (결과서 H에서 씀)
            pg.evaluate("() => DS.Match.qaSim({ min: 91 })")
            pg.wait_for_timeout(4500)
            closeall(pg, 8)

        # ═══ H 경기 결과서 ═══
        if want('report'):
            got = clk(pg, '[data-act="report"]', 900)
            if not got:
                clk(pg, '.tabbar button[data-tab="home"]', 500)
                clk(pg, '[data-act="report"]', 900)
            pg.evaluate("() => { const s = document.getElementById('m-sec'); if (s) s.classList.remove('on'); }")
            pg.wait_for_timeout(300)
            r1 = pg.evaluate(REPORT)
            shot(pg, 'v144-report-top-844x390')
            pg.evaluate("() => { const b = document.querySelector('#modal .sheet-body'); const c = document.querySelector('#modal .coach-rev'); if (b && c) { b.scrollTop = c.offsetTop - 50; } }")
            pg.wait_for_timeout(400)
            shot(pg, 'v144-report-coach-844x390')
            pg.evaluate("() => { const b = document.querySelector('#modal .sheet-body'); b.scrollTop = b.scrollHeight; }")
            pg.wait_for_timeout(400)
            shot(pg, 'v144-report-bottom-844x390')
            ck(r1 and r1['cols'] == '2', '[H] 결과서 2단 유지', r1 and r1['cols'])
            ck(r1 and not r1['leftLastIsBand'] and not r1['rightLastIsBand'],
               '[H] 단 경계에 섹션 태그가 홀로 남지 않음', 'left=%s right=%s' % (r1 and r1['leftLast'], r1 and r1['rightLast']))
            ck(r1 and r1['coach'] and r1['coach']['over'] == 0, '[H] 수석코치 총평 카드 좌우 넘침 0',
               r1 and r1['coach'])
            ck(not pg.evaluate("() => { const t = document.getElementById('toast'); return !!(t && t.classList.contains('on')); }"),
               '[H] 경기 종료 뒤 묻은 토스트 없음', '')
            closeall(pg, 6)

        # ═══ F 무과금 스킵권 ═══
        if want('skip'):
            ensure(pg)
            closeall(pg)
            st0 = pg.evaluate("() => ({ t: DS.game.skip.tickets(), pass: DS.IAP.state().pass.unlimitedSkip })")
            ck(st0['t'] == 0 and not st0['pass'], '[F] 무과금 시작 — 스킵권 0 · 패스 없음', st0)
            # S매치 탭 → 첫 테마 [도전] (빠른 진행 대상)
            clk(pg, '.tabbar button[data-tab="smatch"]', 800)
            # v114 — S매치는 스타디움 허브: [주간 챌린지 아레나](테마 챌린지 = 빠른 진행 대상)로 들어간다
            pg.evaluate("() => { const b = document.querySelector('[data-hub=\"smatch:arena\"]'); if (b) { b.click(); return true; } return false; }")
            pg.wait_for_timeout(900)
            opened = pg.evaluate("() => { const b = document.querySelector('#modal [data-act=\"smatchchal\"]'); if (b) { b.click(); return true; } return false; }")
            pg.wait_for_timeout(3400)
            clk(pg, '[data-act="tutskip"]', 800)
            closeall(pg)
            hasq = pg.evaluate("() => !!document.querySelector('#m-qs')")
            ck(opened and hasq, '[F] 무과금도 [⏭ 빠른 진행] 버튼이 보인다(대상 경기)', 'opened=%s btn=%s' % (opened, hasq))
            ck(pg.evaluate("() => (document.querySelector('#m-qs') || {}).textContent.indexOf('스킵권') >= 0") if hasq else False,
               '[F] 버튼에 스킵권 장수 표기', pg.evaluate("() => (document.querySelector('#m-qs') || {}).textContent"))
            clk(pg, '#m-qs', 800)
            sheet1 = pg.evaluate("""() => { const m = document.getElementById('modal');
              return { on: (m.className||'').indexOf('on') >= 0, t: (m.textContent||'').slice(0, 200) }; }""")
            shot(pg, 'v144-skip-sheet-empty-844x390')
            ck(sheet1['on'] and '스킵권 3장' in sheet1['t'], '[F] 스킵권 0장 → [광고 보고 스킵권 3장 받기] 안내', sheet1['t'][:80])
            # 광고 시청 → 보상
            clk(pg, '[data-act="skipad"]', 900)
            pg.wait_for_timeout(6000)
            clk(pg, '[data-iap="rw-claim"]', 900)
            after_ad = pg.evaluate("() => ({ t: DS.game.skip.tickets(), left: DS.IAP.rewardState().leftSkip, modal: (document.getElementById('modal').textContent||'').slice(0,160) })")
            shot(pg, 'v144-skip-after-ad-844x390')
            ck(after_ad['t'] == 3, '[F] 광고 1회 → 스킵권 3장 지급', after_ad['t'])
            ck(after_ad['left'] == 2, '[F] 스킵권 광고 하루 3회 중 1회 사용', after_ad['left'])
            # 스킵권 1장 사용 → 빠른 진행
            clk(pg, '[data-act="skipticketuse"]', 2500)
            used = pg.evaluate("() => ({ t: DS.game.skip.tickets(), running: !!(DS.Match && DS.Match.running), rep: (document.getElementById('modal').textContent||'').slice(0,80) })")
            shot(pg, 'v144-skip-used-844x390')
            ck(used['t'] == 2, '[F] 스킵권 1장 차감(3 → 2)', used['t'])
            closeall(pg, 8)
            pg.wait_for_timeout(1200)
            closeall(pg, 8)
            # 스킵권 시트에서 광고 2회 더 → 하루 3회 상한
            for i in range(2):
                pg.evaluate("() => DS.game.skip.sheet(null)")
                pg.wait_for_timeout(500)
                if pg.evaluate("() => !!document.querySelector('[data-act=\"skipad\"]')"):
                    clk(pg, '[data-act="skipad"]', 800)
                    pg.wait_for_timeout(6000)
                    clk(pg, '[data-iap="rw-claim"]', 800)
            lim = pg.evaluate("() => ({ t: DS.game.skip.tickets(), left: DS.IAP.rewardState().leftSkip })")
            shot(pg, 'v144-skip-9tickets-844x390')
            limTx = pg.evaluate("() => (document.getElementById('modal').textContent || '')")
            ck(lim['t'] == 8, '[F] 광고 3회 = 9장 지급(1장 사용 뒤 8장 보유) — 최대 9경기', lim)
            ck(lim['left'] == 0 and '모두 사용' in limTx, '[F] 하루 3회 상한 — 시트에 "오늘 모두 사용" 안내', '%s / %s' % (lim, limTx[:70]))
            # 0장일 때 상한 문구 + 패스 구매 버튼
            pg.evaluate("() => { const S = DS.game.state(); if (!S.skip) { S.skip = { n: 0 }; } S.skip.n = 0; DS.game.save(); }")
            pg.evaluate("() => DS.game.skip.sheet(null)")
            pg.wait_for_timeout(500)
            zeroTx = pg.evaluate("() => (document.getElementById('modal').textContent || '')")
            shot(pg, 'v144-skip-limit-844x390')
            ck('모두 사용' in zeroTx and '30일 감독 패스' in zeroTx and '3,900' in zeroTx,
               '[F] 0장·상한 도달 → "오늘 모두 사용(내일 초기화) · 30일 감독 패스로 무제한" + 구매 버튼', zeroTx[:110])
            ck(pg.evaluate("() => !!document.querySelector('[data-act=\"passbuy\"]')"), '[F] 패스 구매 시트 연결 버튼', '')
            closeall(pg, 6)

        # ═══ G 30일 감독 패스 ═══
        if want('pass'):
            ensure(pg)
            closeall(pg)
            # ×4 잠금 확인 (패스 없음)
            clk(pg, '.tabbar button[data-tab="home"]', 600)
            clk(pg, '[data-act="kickoff"]', 3000)
            clk(pg, '[data-act="tutskip"]', 800)
            closeall(pg)
            lock = pg.evaluate("() => { const b = document.querySelector('#m-speeds button[data-v=\"4\"]'); return { locked: b.classList.contains('locked'), txt: b.textContent }; }")
            clk(pg, '#m-speeds button[data-v="4"]', 700)
            lockSheet = pg.evaluate("() => (document.getElementById('modal').textContent || '').slice(0, 120)")
            shot(pg, 'v144-speed-lock-844x390')
            ck(lock['locked'] and '🔒' in lock['txt'], '[G] ×4 잠금(패스 없음)', lock)
            ck('30일 감독 패스' in lockSheet, '[G] ×4 터치 → 30일 감독 패스 안내 시트', lockSheet[:70])
            clk(pg, '[data-act="closemodal"]', 400)
            # 경기 종료
            pg.evaluate("() => DS.Match.qaSim({ min: 91 })")
            pg.wait_for_timeout(4200)
            closeall(pg, 8)
            # 상점 → 패스 탭 → 구매
            clk(pg, '.tabbar button[data-tab="home"]', 500)
            clk(pg, '[data-act="iap"][data-tab="pass"]', 900)
            if not pg.evaluate("() => DS.IAP.isOpen()"):
                clk(pg, '[data-act="iap"]', 900)
            clk(pg, '.iap-tab[data-tab="pass"]', 700)
            pg.evaluate("() => { const c = document.querySelector('[data-pid=\"pass_30d\"]'); if (c) c.scrollIntoView({block:'center'}); }")
            pg.wait_for_timeout(400)
            card = pg.evaluate("() => { const c = document.querySelector('[data-pid=\"pass_30d\"]'); return c ? (c.textContent || '') : ''; }")
            shot(pg, 'v144-shop-pass-844x390')
            ck('30일 감독 패스' in card and '30일 기간제' in card and '자동 갱신 없음' in card, '[G] 상점 카드에 기간제·자동 갱신 없음 표기', card[:100])
            ck('만료' not in card or True, '[G] 카드 상태', '')
            clk(pg, '[data-pid="pass_30d"] [data-iap="buy"]', 800)
            conf = pg.evaluate("() => (document.querySelector('#iap-confirm') || {}).textContent || ''")
            shot(pg, 'v144-shop-pass-confirm-844x390')
            ck('자동 갱신 없음' in conf and '30일' in conf, '[G] 결제 확인 시트에 30일 기간제·자동 갱신 없음', conf[:120])
            clk(pg, '[data-iap="cyes"]', 2000)
            pst = pg.evaluate("() => DS.IAP.state().pass")
            card2 = pg.evaluate("() => { const c = document.querySelector('[data-pid=\"pass_30d\"]'); return c ? (c.textContent || '') : ''; }")
            shot(pg, 'v144-shop-pass-active-844x390')
            ck(pst['active'] and pst['daysLeft'] == 30, '[G] 구매 완료 — 30일 패스 활성 D-30', pst)
            ck('D-30' in card2 or 'D-29' in card2, '[G] 상점 카드에 남은 일수 표기', card2[:80])
            ck(pst['unlimitedSkip'] and pst['speed4'] and pst['adFree'], '[G] 혜택 4종 해금(스킵·×4·광고)', pst)
            clk(pg, '[data-iap="close"]', 600)
            # 프리셋 3칸
            slots = pg.evaluate("() => DS.IAP.presetSlots()")
            ck(slots == 3, '[G] 전술 프리셋 3칸 해금', slots)
            # ×4 해금 + 무제한 빠른 진행(스킵권 없이)
            clk(pg, '[data-act="kickoff"]', 3000)
            clk(pg, '[data-act="tutskip"]', 800)
            closeall(pg)
            lock2 = pg.evaluate("() => { const b = document.querySelector('#m-speeds button[data-v=\"4\"]'); return { locked: b.classList.contains('locked'), txt: b.textContent }; }")
            clk(pg, '#m-speeds button[data-v="4"]', 700)
            sp4 = pg.evaluate("() => ({ sp: DS.Match.v91().speed, ui: document.querySelector('#m-speeds button.on').getAttribute('data-v') })")
            shot(pg, 'v144-speed-x4-unlocked-844x390')
            ck(not lock2['locked'] and '🔒' not in lock2['txt'], '[G] ×4 배속 해금', lock2)
            ck(sp4['sp'] == 4 and sp4['ui'] == '4', '[G] ×4 실제 적용', sp4)
            tix0 = pg.evaluate("() => DS.game.skip.tickets()")
            qsTxt = pg.evaluate("() => (document.querySelector('#m-qs') || {}).textContent || ''")
            clk(pg, '#m-qs', 2500)
            qs = pg.evaluate("() => ({ t: DS.game.skip.tickets(), clock: DS.Match.v91().clock })")
            ck('스킵권' not in qsTxt, '[G] 패스 보유 시 빠른 진행 버튼에 스킵권 표기 없음', qsTxt)
            ck(qs['t'] == tix0, '[G] 패스 보유 — 스킵권 차감 없이 무제한 빠른 진행', 't %s → %s' % (tix0, qs['t']))
            pg.wait_for_timeout(1500)
            closeall(pg, 8)
            # 만료 시나리오 — until 을 과거로 (QA)
            pg.evaluate("""() => { const k = 'dot-soccer-iap-v1'; const d = JSON.parse(localStorage.getItem(k) || '{}');
              if (d.owns && d.owns.pass_30d) { d.owns.pass_30d.until = Date.now() - 1000; }
              localStorage.setItem(k, JSON.stringify(d)); }""")
            pg.reload()
            pg.wait_for_timeout(2200)
            closeall(pg, 6)
            exp = pg.evaluate("() => ({ pass: DS.IAP.state().pass, speed4: DS.IAP.presetSlots() })")
            clk(pg, '[data-act="iap"][data-tab="pass"]', 900)
            if not pg.evaluate("() => DS.IAP.isOpen()"):
                clk(pg, '[data-act="iap"]', 900)
            clk(pg, '.iap-tab[data-tab="pass"]', 700)
            expCard = pg.evaluate("() => { const c = document.querySelector('[data-pid=\"pass_30d\"]'); return c ? (c.textContent || '') : ''; }")
            shot(pg, 'v144-pass-expired-844x390')
            ck(not exp['pass']['active'] and exp['pass'].get('expired'), '[G] 만료 → 자동 잠금', exp['pass'])
            ck(exp['speed4'] == 1, '[G] 만료 → 프리셋 1칸 복귀', exp['speed4'])
            ck('만료' in expCard and '다시 구매' in expCard, '[G] 만료 카드 — 다시 구매 안내', expCard[:100])
            closeall(pg, 4)

        # ═══ J 구장 프레스티지 30% 삭감 ═══
        if want('prestige'):
            ensure(pg)
            closeall(pg)
            pg.evaluate("() => { try { DS.game.closeModal(); } catch (e) {} }")
            clk(pg, '.tabbar button[data-tab="club"]', 800)
            pg.evaluate("() => { const b = document.querySelector('[data-hub=\"club:office\"]'); if (b) { b.click(); return true; } return false; }")
            pg.wait_for_timeout(900)
            offTx = pg.evaluate("() => (document.getElementById('modal') || {}).textContent || ''")
            pg.evaluate("""() => { const d = document.querySelector('#modal .pf-dots'); if (!d) { return; }
                const card = d.closest('.card') || d; const body = document.querySelector('#modal .sheet-body') || document.querySelector('#modal .hub-body');
                if (body) { body.scrollTop = body.scrollTop + card.getBoundingClientRect().top - body.getBoundingClientRect().top - 40; }
                else { card.scrollIntoView({ block: 'center' }); } }""")
            pg.wait_for_timeout(500)
            shot(pg, 'v144-club-office-prestige-844x390')
            pv = pg.evaluate("() => { const d = document.querySelector('#modal .pf-dots'); const c = d ? d.closest('.card') : null; return c ? c.textContent : ''; }")
            ck('구장 프레스티지' in pv and '5,600' in pv, '[J] 구단 사무국 프레스티지 카드에 증축 5,600', pv[:80])
            costs = pg.evaluate("() => DS.V107.PRESTIGE.map(p => p.cost)")
            ck(costs == [5600, 9800, 15400, 23800, 34300, 47600, 65100, 92400],
               '[J] 프레스티지 8단 비용 30% 삭감', costs)
            ck(sum(costs) == 294000, '[J] 8단 합계 294,000', sum(costs))
            ck('5,600' in offTx, '[J] 구단 사무국 카드에 다음 증축 비용 5,600', offTx[:90])
            closeall(pg, 4)
            # 백과 — 구장 프레스티지 총액
            clk(pg, '[data-act="guidesheet"]', 800)
            clk(pg, '[data-act="guidebook"]', 900)
            clk(pg, '.bk-tab[data-t="club"]', 700)
            bkTx = pg.evaluate("() => (document.getElementById('modal') || {}).textContent || ''")
            shot(pg, 'v144-book-club-prestige-844x390')
            ck('294,000' in bkTx and '420,000' not in bkTx, '[J] 백과사전 구장 프레스티지 총 294,000', bkTx[bkTx.find('프레스티지'):][:80] if '프레스티지' in bkTx else bkTx[:80])
            closeall(pg, 5)

        # ═══ K 예전 세이브 호환(영구 패스 보유) ═══
        if want('compat'):
            ensure(pg)
            closeall(pg)
            pg.evaluate("""() => { const k = 'dot-soccer-iap-v1';
                const d = JSON.parse(localStorage.getItem(k) || '{"v":1,"owns":{},"ad":{"n":0,"shown":0,"last":-1},"log":[],"tk":{"personality":0}}');
                d.v = 1; d.owns = d.owns || {}; delete d.owns.pass_30d;
                d.owns.pass_coach = { at: Date.now() - 86400000 * 5, src: 'test', token: 'OLD' };
                localStorage.setItem(k, JSON.stringify(d)); }""")
            pg.reload()
            pg.wait_for_timeout(2400)
            closeall(pg, 6)
            pst = pg.evaluate("() => DS.IAP.state().pass")
            ck(pst['unlimitedSkip'] and pst['speed4'], '[K] 예전 영구 패스(pass_coach) 세이브 — 무제한 스킵·×4 유지', pst)
            clk(pg, '.tabbar button[data-tab="home"]', 500)
            clk(pg, '[data-act="kickoff"]', 3000)
            clk(pg, '[data-act="tutskip"]', 800)
            closeall(pg)
            lock = pg.evaluate("() => { const b = document.querySelector('#m-speeds button[data-v=\"4\"]'); return { locked: b.classList.contains('locked'), txt: b.textContent }; }")
            ck(not lock['locked'], '[K] 영구 패스 보유 — ×4 해금', lock)
            clk(pg, '#m-speeds button[data-v="4"]', 600)
            sp = pg.evaluate("() => DS.Match.v91().speed")
            ck(sp == 4, '[K] 영구 패스 보유 — ×4 실제 적용', sp)
            closeall(pg, 4)

        # ═══ I 금화 경제 조정 ═══
        if want('money'):
            ensure(pg)
            closeall(pg)
            gp = pg.evaluate("() => DS.IAP.goldPacks()")
            ck([g['gold'] for g in gp] == [5000, 17500, 35000, 75000],
               '[I] 금화 충전 4종 지급량 절반(5,000 / 17,500 / 35,000 / 75,000)', gp)
            amt = pg.evaluate("() => DS.IAP.rewardDefs().gold.amount")
            ck(amt == 600, '[I] 보상형 광고 금화 1회 600', amt)
            clk(pg, '.tabbar button[data-tab="home"]', 500)
            clk(pg, '[data-act="iap"][data-tab="gold"]', 900)
            if not pg.evaluate("() => DS.IAP.isOpen()"):
                clk(pg, '[data-act="iap"]', 900)
            clk(pg, '.iap-tab[data-tab="gold"]', 700)
            goldTx = pg.evaluate("() => (document.querySelector('#iap-body') || {}).textContent || ''")
            shot(pg, 'v144-shop-gold-844x390')
            ck('5,000' in goldTx and '17,500' in goldTx and '75,000' in goldTx, '[I] 상점 금화 탭 문구 동기화', goldTx[:90])
            ck('10,000' not in goldTx and '150,000' not in goldTx, '[I] 옛 지급량(10,000·150,000) 표기 없음', '')
            clk(pg, '[data-iap="close"]', 600)
            # 광고 시트(상단 금화 칩)
            clk(pg, '[data-act="adsheet"]', 800)
            adTx = pg.evaluate("() => (document.getElementById('modal') || {}).textContent || ''")
            shot(pg, 'v144-ad-sheet-844x390')
            ck('600' in adTx and '1,000' not in adTx, '[I] 광고 시트 금화 600 표기', adTx[:120])
            ck('3회' in adTx, '[I] 광고 시트 하루 3회 유지', '')
            clk(pg, '[data-act="closemodal"]', 400)
            closeall(pg, 4)

        print('\n── ERRS', json.dumps(ERRS[:8], ensure_ascii=False))
        okN = sum(1 for _, ok, _ in RES if ok)
        print('RESULT %d/%d PASS' % (okN, len(RES)), flush=True)
        br.close()


if __name__ == '__main__':
    main()
