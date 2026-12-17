#!/usr/bin/env python3
"""v206 검증 — 구단 사무국 2블록 제거 · 벤치 체력바 위치(이름 가림 0px) · 공지 항목 제거.

  python3 scripts/v206_check.py            # 전체 (A~F)
  python3 scripts/v206_check.py A C        # 섹션 지정

A 정적 — index ?v=206&b=237 · sw CACHE · manifest · v206.css · 코드 앵커(사무국 2블록·공지·pc-face)
B 부팅 — DS.VER 206/237 · 콘솔 0 · 404 0
C 벤치 카드 — 844×390 · 882×411 · 780×360 실측: 이름/바/숫자 겹침 0px · 이름 잘림 0 · 세로 바
D 구단 사무국 — 클럽 → 구단 사무국 실클릭: 팀 컨디션·회복 / 처방 아이템 블록 0 · 1군 로스터 보임
E 우편함 공지 — '비서 13명 가격 통일 · 입문 팩 · 13명 번들'(2026.12.14) 항목 0
F 실경기 — 844×390 리그 1라운드 완주 · 콘솔 0 · 404 0
"""
import os, sys, json, re, functools, http.server, socketserver, threading
os.environ.setdefault('LD_LIBRARY_PATH', '/workspace/.libs/root/usr/lib/x86_64-linux-gnu:/workspace/.libs/root/lib/x86_64-linux-gnu')
from playwright.sync_api import sync_playwright

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PORT = int(os.environ.get('DS_PORT', '9872'))
OUT = os.environ.get('OUT', '/workspace/downloads/v206-live')
Q = '?v=206&b=237&noopening=1&lang=ko'
STATE = '/workspace/downloads/v189/state-2r.json'
os.makedirs(OUT, exist_ok=True)
PASS, FAIL = [], []
SECTIONS = [s.upper() for s in sys.argv[1:]] or ['A', 'B', 'C', 'D', 'E', 'F']


def want(sec):
    return sec in SECTIONS


def ck(ok, name, detail=''):
    (PASS if ok else FAIL).append(name)
    print(('PASS ' if ok else 'FAIL ') + name + (' — ' + str(detail) if detail != '' else ''), flush=True)


def safe(o):
    return json.dumps(o, ensure_ascii=False)


class H(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a):
        pass


socketserver.TCPServer.allow_reuse_address = True
srv = socketserver.TCPServer(('127.0.0.1', PORT), functools.partial(H, directory=REPO))
threading.Thread(target=srv.serve_forever, daemon=True).start()
BASE = 'http://127.0.0.1:%d/' % PORT
ERRS, HERR = [], []


def wire(pg, errs=None, herr=None):
    errs = ERRS if errs is None else errs
    herr = HERR if herr is None else herr
    pg.on('console', lambda m: (errs.append('console.' + m.type + ': ' + m.text[:180]) if m.type == 'error' else None))
    pg.on('pageerror', lambda e: errs.append('pageerror: ' + str(e)[:180]))
    pg.on('response', lambda r: (herr.append('%d %s' % (r.status, r.url)) if r.status >= 400 and 'favicon' not in r.url else None))


def boot(pg, w=844, h=390):
    pg.goto(BASE + 'index.html' + Q, wait_until='load')
    pg.wait_for_timeout(1300)
    pg.evaluate("() => { const b = document.querySelector('#title-start'); if (b) b.click(); }")
    pg.wait_for_timeout(1500)
    for sel in ('.iad-skip', '#op-skip', '#op-skip2'):
        pg.evaluate("(s) => { const b = document.querySelector(s); if (b) b.click(); }", sel)
        pg.wait_for_timeout(300)
    for _ in range(4):
        if not pg.evaluate("() => !!document.querySelector('#m-sec .st-btn')"):
            break
        pg.evaluate("() => { const b = document.querySelector('#m-sec .st-btn'); if (b) b.click(); }")
        pg.wait_for_timeout(700)
    pg.evaluate("""() => { ['#opening','#op','.op-wrap','#iad','.iad-wrap','#title','#screen-title'].forEach(s => {
        document.querySelectorAll(s).forEach(e => e.style.setProperty('display','none','important')); });
      document.querySelectorAll('#modal.on').forEach(m => m.classList.remove('on')); }""")
    pg.wait_for_timeout(250)


def goto_squad(pg):
    pg.evaluate("() => { const t = document.querySelector('[data-act=\"tab\"][data-tab=\"squad\"]'); if (t) { t.click(); } }")
    pg.wait_for_timeout(700)
    # 컨디션을 100/71/54/38/25 섞어 색·길이를 같이 본다
    pg.evaluate("""() => { const S = DS.game.state();
      (S.bench || []).forEach((id, i) => { const p = S.squad.find(q => q.id === id); if (p) { p.cond = [92, 71, 54, 38, 25, 88, 64][i % 7]; } });
      DS.game.renderAll(); }""")
    pg.wait_for_timeout(300)
    pg.evaluate("() => { const t = document.querySelector('[data-act=\"tab\"][data-tab=\"squad\"]'); if (t) { t.click(); } }")
    pg.wait_for_timeout(500)


MEA = r"""() => {
  const cards = [...document.querySelectorAll('#screen-squad .sq-bench .pcard')].filter(c => c.querySelector('.ph img'));
  const R = e => { if (!e) return null; const r = e.getBoundingClientRect();
    return {x:+r.x.toFixed(1), y:+r.y.toFixed(1), w:+r.width.toFixed(1), h:+r.height.toFixed(1), b:+r.bottom.toFixed(1), r:+r.right.toFixed(1)}; };
  return cards.map(c => {
    const face = R(c.querySelector('.pc-face')), ph = R(c.querySelector('.ph')), bar = R(c.querySelector('.pc-stam')),
          cv = R(c.querySelector('.pc-cv')), pn = R(c.querySelector('.pn')), pm = R(c.querySelector('.pm'));
    const nm = c.querySelector('.pn');
    const yOv = (a, b) => (a && b) ? +Math.max(0, Math.min(a.b, b.b) - Math.max(a.y, b.y)).toFixed(1) : 0;
    return { name: nm ? nm.textContent : '', card: R(c), face, ph, bar, cv, pn, pm,
      ovNameBar: yOv(bar, pn), ovNameCv: yOv(cv, pn), ovNamePm: yOv(pn, pm),
      barLeftOfPhoto: (bar && ph) ? (bar.r <= ph.x + 0.5) : null,
      barVertical: bar ? (bar.h >= 24 && bar.w <= 5) : null,
      cvAboveName: (cv && pn) ? (cv.b <= pn.y + 0.5) : null,
      cvInFace: (cv && face) ? (cv.y >= face.y - 0.5 && cv.b <= face.b + 0.5) : null,
      nameCut: nm ? (nm.scrollWidth - nm.clientWidth) : null,
      nameText: nm ? nm.textContent : null };
  });
}"""


def main():
    # ── A 정적 ─────────────────────────────────────────────
    if want('A'):
        idx = open(os.path.join(REPO, 'index.html'), encoding='utf-8').read()
        sw = open(os.path.join(REPO, 'sw.js'), encoding='utf-8').read()
        gj = open(os.path.join(REPO, 'js/game.js'), encoding='utf-8').read()
        man = open(os.path.join(REPO, 'manifest.webmanifest'), encoding='utf-8').read()
        v142 = open(os.path.join(REPO, 'js/v142.js'), encoding='utf-8').read()
        css = open(os.path.join(REPO, 'css/v206.css'), encoding='utf-8').read()
        ck(idx.count('v=206&b=237') >= 300, 'A1 index.html 쿼리 v=206&b=237', idx.count('v=206&b=237'))
        ck('dot-soccer-v206-20261217-1' in sw, 'A2 sw CACHE dot-soccer-v206-20261217-1')
        ck('v=206&b=237' in man, 'A3 manifest v206')
        ck('css/v206.css?v=206&b=237' in idx, 'A4 v206.css 로드')
        ck(idx.index('v205.css') < idx.index('v206.css'), 'A5 v206.css 가 v205.css 뒤')
        ck('./css/v206.css?v=206&b=237' in sw, 'A6 sw 프리캐시에 v206.css')
        # ① 사무국 2블록 제거 — 사무국 분기 안에만 없으면 된다
        off = gj[gj.index("cs === 'office' || cs === 'medical'"):]
        off = off[:off.index('if (hubSub) { return out; }')]
        ck('팀 컨디션 · 회복' not in off and 'conditionModalHTML' not in off, 'A7 사무국 분기에 팀 컨디션·회복 블록 없음')
        ck('<b>처방 아이템</b>' not in off and 'data-k="party"' not in off and 'data-k="drink"' not in off and '회복 파티' not in off, 'A8 사무국 분기에 처방 블록 없음')
        ck('rosterHTML()' in off, 'A9 사무국 분기에 1군 로스터는 그대로')
        ck('<b>처방 아이템</b>' not in gj and 'data-k="party"' not in gj, 'A10 처방 블록 마크업이 game.js 전체에 없음')
        # ② 벤치 — 초상화+컨디션 한 상자(.pc-face), 세로 바
        ck("'<span class=\"pc-face\"><span class=\"ph\">" in gj, 'A11 벤치 카드에 .pc-face 상자')
        ck('height:' + "' + condOf(b) + '%" in gj, 'A12 바 채움을 height(%)로도 출력(세로 바)')
        ck('.pc-face' in css and 'align-items: flex-end' in css and 'width: 3.5px' in css, 'A13 v206.css 세로 바 규칙')
        ck('.pc-face .pc-cv' in css and 'translateY(-50%)' in css, 'A14 v206.css 숫자 세로 가운데 규칙')
        # ③ 공지 항목 제거
        ck('v175-shop' not in v142 and '13명 번들' not in v142 and '입문 팩' not in v142 and '가격 통일' not in v142, 'A15 공지에서 비서 13명·입문 팩 항목 제거')
        ck("id: 'v142-mail'" in v142 and "id: 'open-gift'" in v142, 'A16 나머지 공지 4건 유지')

    with sync_playwright() as pw:
        br = pw.chromium.launch(args=['--no-sandbox'])

        # ── B 부팅 ─────────────────────────────────────────
        if want('B'):
            errs, herr = [], []
            ctx = br.new_context(viewport={'width': 844, 'height': 390}, device_scale_factor=2, service_workers='block')
            pg = ctx.new_page()
            wire(pg, errs, herr)
            boot(pg)
            ver = pg.evaluate("() => DS.VER")
            ck(str(ver.get('v')) == '206' and str(ver.get('b')) == '237', 'B1 DS.VER 206 / b=237', safe(ver))
            ck(not errs and not herr, 'B2 부팅 콘솔 0 · 404 0', '; '.join((errs + herr)[:3]) or '0')
            pg.screenshot(path=os.path.join(OUT, 'v206-B1-lobby.png'))
            ctx.close()

        # ── C 벤치 카드 3해상도 ─────────────────────────────
        if want('C'):
            for w, h, dpr in ((844, 390, 3), (882, 411, 3), (780, 360, 3)):
                errs, herr = [], []
                ctx = br.new_context(viewport={'width': w, 'height': h}, device_scale_factor=dpr,
                                     storage_state=STATE if os.path.exists(STATE) else None, service_workers='block')
                pg = ctx.new_page()
                wire(pg, errs, herr)
                boot(pg, w, h)
                goto_squad(pg)
                d = pg.evaluate(MEA)
                tag = '%dx%d' % (w, h)
                ck(len(d) >= 6, 'C %s 벤치 카드 %d장' % (tag, len(d)), len(d))
                bad = [c for c in d if c['ovNameBar'] or c['ovNameCv'] or c['ovNamePm']]
                ck(not bad, 'C %s 이름 ↔ 바·숫자·포지션 겹침 0px' % tag,
                   safe([{c['name']: (c['ovNameBar'], c['ovNameCv'], c['ovNamePm'])} for c in bad]) if bad else '0')
                ck(all((c['nameCut'] or 0) <= 0 for c in d), 'C %s 이름 잘림 0' % tag,
                   safe([(c['name'], c['nameCut']) for c in d if (c['nameCut'] or 0) > 0]) if any((c['nameCut'] or 0) > 0 for c in d) else '0')
                ck(all(c['barVertical'] for c in d), 'C %s 체력바가 세로(폭 ≤5 · 높이 ≥24)' % tag,
                   safe([(c['name'], c['bar']['w'], c['bar']['h']) for c in d if not c['barVertical']]) if any(not c['barVertical'] for c in d) else 'w3.5')
                ck(all(c['barLeftOfPhoto'] for c in d), 'C %s 체력바가 초상화 왼쪽' % tag,
                   safe([(c['name'], c['bar']['r'], c['ph']['x']) for c in d if not c['barLeftOfPhoto']]) if any(not c['barLeftOfPhoto'] for c in d) else 'ok')
                ck(all(c['cvAboveName'] for c in d), 'C %s 숫자 배지가 이름 줄 위' % tag,
                   safe([(c['name'], c['cv']['b'], c['pn']['y']) for c in d if not c['cvAboveName']]) if any(not c['cvAboveName'] for c in d) else 'ok')
                ck(all(c['cvInFace'] for c in d), 'C %s 숫자 배지가 초상화 상자 안' % tag, 'ok')
                ck(all(c['card']['h'] <= 66 for c in d), 'C %s 카드 높이 유지(≤66px)' % tag,
                   safe([(c['name'], c['card']['h']) for c in d]))
                ben = pg.evaluate("() => { const e = document.querySelector('#screen-squad .sq-bench'); const r = e.getBoundingClientRect(); return {x:r.x,y:r.y,w:r.width,h:r.height}; }")
                pg.screenshot(path=os.path.join(OUT, 'v206-C1-bench-%s.png' % tag),
                              clip={'x': max(0, ben['x'] - 3), 'y': max(0, ben['y'] - 3),
                                    'width': min(ben['w'] + 6, w - max(0, ben['x'] - 3)), 'height': ben['h'] + 6})
                pg.screenshot(path=os.path.join(OUT, 'v206-C2-squad-%s.png' % tag))
                ck(not errs and not herr, 'C %s 콘솔 0 · 404 0' % tag, '; '.join((errs + herr)[:3]) or '0')
                if w == 844:
                    print('   bench detail:', safe([{c['name']: c['cond'] if 'cond' in c else None, 'bar': c['bar'], 'cv': c['cv'], 'pn': c['pn']} for c in d[:2]]), flush=True)
                ctx.close()

        # ── D 구단 사무국 ──────────────────────────────────
        if want('D'):
            errs, herr = [], []
            ctx = br.new_context(viewport={'width': 844, 'height': 390}, device_scale_factor=2,
                                 storage_state=STATE if os.path.exists(STATE) else None, service_workers='block')
            pg = ctx.new_page()
            wire(pg, errs, herr)
            boot(pg)
            # 클럽 탭은 3R 부터 열린다(저장 상태가 2R) — 3R 로 맞추고 연다
            pg.evaluate("() => { const S = DS.game.state(); S.round = 9; DS.game.renderAll(); }")
            pg.wait_for_timeout(500)
            pg.evaluate("() => { const t = document.querySelector('[data-act=\"tab\"][data-tab=\"club\"]'); if (t) { t.click(); } }")
            pg.wait_for_timeout(900)
            pg.screenshot(path=os.path.join(OUT, 'v206-D1-club-hub.png'))
            opened = pg.evaluate("""() => { const b = document.querySelector('[data-hub="club:office"]'); if (!b) { return false; }
              b.scrollIntoView({block: 'center'}); b.click(); return true; }""")
            pg.wait_for_timeout(900)
            ck(opened, 'D1 클럽 → 구단 사무국 열기', opened)
            info = pg.evaluate("""() => {
              const m = document.querySelector('#modal.on');
              if (!m) { return null; }
              const body = m.querySelector('.hb-body') || m;
              const txt = body.innerText || '';
              const rows = body.querySelectorAll('.rs-row');
              const first = body.querySelector('.card');
              const r = rows.length ? rows[0].getBoundingClientRect() : null;
              const mb = body.getBoundingClientRect();
              const heads = [...body.querySelectorAll('.card-head b')].map(e => e.innerText.trim());
              return { hasCond: txt.indexOf('팀 컨디션') >= 0, hasDrink: txt.indexOf('처방') >= 0,
                hasDrinkWord: txt.indexOf('드링크') >= 0, hasParty: txt.indexOf('회복 파티') >= 0,
                rows: rows.length, firstHead: heads.slice(0, 8),
                rosterFirstRowY: r ? Math.round(r.y) : null, bodyTop: Math.round(mb.y), bodyH: Math.round(body.scrollHeight),
                viewH: Math.round(mb.height), title: (m.querySelector('.sheet-head') || {}).innerText || '' };
            }""")
            ck(info is not None, 'D2 사무국 시트 열림', safe(info and info.get('title')))
            if info:
                ck(not info['hasCond'], 'D3 `팀 컨디션 · 회복` 블록 없음', info['hasCond'])
                ck(not info['hasDrink'] and not info['hasDrinkWord'] and not info['hasParty'], 'D4 `처방 아이템`(드링크·회복 파티) 블록 없음',
                   safe({k: info[k] for k in ('hasDrink', 'hasDrinkWord', 'hasParty')}))
                ck(info['rows'] >= 11, 'D5 1군 로스터 줄 보임(%d줄)' % info['rows'], info['rows'])
                print('   카드 머리 순서:', safe(info['firstHead']), flush=True)
                print('   로스터 첫 줄 y=%s (시트 상단 %s · 높이 %s)' % (info['rosterFirstRowY'], info['bodyTop'], info['viewH']), flush=True)
            pg.screenshot(path=os.path.join(OUT, 'v206-D2-office-top.png'))
            pg.evaluate("() => { const s = document.querySelector('#modal.on .sheet-body') || document.querySelector('#modal.on .hb-body'); if (s) { s.scrollTop = 260; } }")
            pg.wait_for_timeout(400)
            pg.screenshot(path=os.path.join(OUT, 'v206-D3-office-scroll.png'))
            ck(not errs and not herr, 'D6 사무국 콘솔 0 · 404 0', '; '.join((errs + herr)[:3]) or '0')
            ctx.close()

        # ── E 우편함 공지 ──────────────────────────────────
        if want('E'):
            errs, herr = [], []
            ctx = br.new_context(viewport={'width': 844, 'height': 390}, device_scale_factor=2,
                                 storage_state=STATE if os.path.exists(STATE) else None, service_workers='block')
            pg = ctx.new_page()
            wire(pg, errs, herr)
            boot(pg)
            pg.evaluate("() => { try { DS.Mail.open('notice'); } catch (e) {} }")
            pg.wait_for_timeout(700)
            docs = pg.evaluate("""() => { const m = document.querySelector('#modal.on'); if (!m) { return null; }
              const arts = [...m.querySelectorAll('.mb-doc')].map(a => ({ t: (a.querySelector('b') || {}).innerText || '',
                d: (a.querySelector('.mb-date') || {}).innerText || '', tag: (a.querySelector('.mb-tag') || {}).innerText || '' }));
              return { n: arts.length, arts: arts, txt: m.innerText.slice(0, 400), body: m.innerText }; }""")
            ck(docs is not None, 'E1 우편함 → 공지 탭 열림')
            if docs:
                ck(docs['n'] == 4, 'E2 공지 4건(1건 제거)', docs['n'])
                ck(all('13명' not in a['t'] and '입문 팩' not in a['t'] and '가격 통일' not in a['t'] for a in docs['arts']),
                   'E3 공지 목록에 비서 13명·입문 팩 항목 0', safe([a['t'] for a in docs['arts']]))
                ck('2026.12.14' not in docs['body'], 'E4 2026.12.14 항목 0', [a['d'] for a in docs['arts']])
                ck(any('우편함과 공지가 열렸습니다' in a['t'] for a in docs['arts']), 'E5 2026.12.10 공지는 그대로', safe([a['t'] for a in docs['arts']]))
            pg.screenshot(path=os.path.join(OUT, 'v206-E1-notice.png'))
            ck(not errs and not herr, 'E6 공지 콘솔 0 · 404 0', '; '.join((errs + herr)[:3]) or '0')
            ctx.close()

        # ── F 실경기 ───────────────────────────────────────
        if want('F'):
            errs, herr = [], []
            ctx = br.new_context(viewport={'width': 844, 'height': 390}, device_scale_factor=2, service_workers='block')
            pg = ctx.new_page()
            wire(pg, errs, herr)
            pg.goto(BASE + 'index.html' + Q, wait_until='load')
            pg.wait_for_timeout(1400)
            pg.evaluate("() => { const b = document.querySelector('#title-start'); if (b) b.click(); }")
            pg.wait_for_timeout(1600)
            for sel in ('.iad-skip', '#op-skip'):
                pg.evaluate("(s) => { const b = document.querySelector(s); if (b) b.click(); }", sel)
                pg.wait_for_timeout(400)
            for _ in range(8):
                st = pg.evaluate("""() => { const e = document.querySelector('#modal.on'); if (!e) { return ''; }
                  const c = e.querySelector('[data-act="closemodal"], .st-next, .sheet-x'); if (c) { c.click(); return 'x'; }
                  e.classList.remove('on'); return 'n'; }""")
                pg.wait_for_timeout(200)
                if not st:
                    break
            pg.evaluate("""() => { ['#opening','#op','.op-wrap','#op-card','#iad','.iad-wrap','#title','#screen-title'].forEach(s => {
                document.querySelectorAll(s).forEach(e => e.style.setProperty('display','none','important')); });
              const sec = document.querySelector('#m-sec'); if (sec) { sec.classList.remove('on'); sec.style.setProperty('display','none','important'); } }""")
            kb = pg.query_selector('[data-act="kickoff"]')
            if kb:
                bx = kb.bounding_box()
                pg.mouse.click(bx['x'] + bx['width'] / 2, bx['y'] + bx['height'] / 2)
            pg.wait_for_timeout(1500)
            for _ in range(30):
                g = pg.query_selector('.tut-card [data-act="tutskip"]')
                if g:
                    bb = g.bounding_box()
                    if bb:
                        pg.mouse.click(bb['x'] + bb['width'] / 2, bb['y'] + bb['height'] / 2)
                    pg.wait_for_timeout(500)
                if not pg.evaluate("() => !!document.querySelector('.tut-card')"):
                    break
            for _ in range(6):
                if not pg.evaluate("() => !!document.querySelector('#modal.on .cf-go, #modal.on [data-act=\\\"condrotate\\\"]')"):
                    break
                pg.evaluate("""() => { const r = document.querySelector('#modal.on [data-act="condrotate"]'); if (r) { r.click(); } }""")
                pg.wait_for_timeout(600)
                pg.evaluate("""() => { const g = document.querySelector('#modal.on .cf-go'); if (g && !g.disabled) { g.click(); } }""")
                pg.wait_for_timeout(800)
            started = pg.evaluate("() => !!(DS.Match && DS.Match.running)")
            pg.evaluate("() => { try { DS.Match.setSpeed && DS.Match.setSpeed(4); } catch (e) {} }")
            played, mid = False, 0
            for i in range(70):
                pg.wait_for_timeout(1200)
                r = pg.evaluate("""() => { const M = DS.Match, S = DS.game.state();
                  return { running: !!(M && M.running), clock: (M && M.clock) || 0, rep: !!(S && S.lastReport), half: !!(M && M.halftime) }; }""")
                if r['running'] and mid < 2 and (r['clock'] or 0) > 20 + mid * 30:
                    mid += 1
                    pg.screenshot(path=os.path.join(OUT, 'v206-F1-pitch-%d.png' % mid))
                if r['half']:
                    adv = pg.query_selector('.adv-start, [data-act="advstart"], [data-act="halftime2"], [data-act="wktalkskip"]')
                    if adv:
                        bb = adv.bounding_box()
                        if bb:
                            pg.mouse.click(bb['x'] + bb['width'] / 2, bb['y'] + bb['height'] / 2)
                if r['rep']:
                    played = True
                    break
                if i == 12 and not played and (r['clock'] or 0) < 1.5:
                    pg.evaluate("""() => { const b = document.querySelector('[data-act="adminskip"]'); if (b) { b.click(); } }""")
            rep = pg.evaluate("""() => { const S = DS.game.state(); const r = S.lastReport;
              return r ? { shots: r.shots, score: [r.homeScore, r.awayScore], round: r.roundLabel || r.round || null } : null; }""")
            ck(started, 'F1 리그 1라운드 킥오프(회복 시트 통과)', started)
            ck(played and bool(rep), 'F2 844×390 리그 1라운드 완주', safe(rep))
            pg.screenshot(path=os.path.join(OUT, 'v206-F2-report.png'))
            ck(not errs and not herr, 'F3 실경기 콘솔 0 · 404 0', '; '.join((errs + herr)[:3]) or '0')
            ctx.close()

        br.close()


main()
print('\n=== v206 %d PASS / %d FAIL ===' % (len(PASS), len(FAIL)), flush=True)
if FAIL:
    for f in FAIL:
        print('  FAIL', f, flush=True)
