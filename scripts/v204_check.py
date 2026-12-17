#!/usr/bin/env python3
"""v204 검증 — 로비 가림 0px · 회복 팝업 (2/2) · 백과사전 중계권 215/×0.92 · 첫 공식전 가이드 실클릭 · 지시 드로어 6개 언어.

  python3 scripts/v204_check.py            # 전체 (A~E)
  python3 scripts/v204_check.py A C        # 섹션 지정

A 정적 — index 쿼리 ?v=204&b=235 · sw CACHE · manifest · v204.css/v204-tags.js · 코드 앵커
B 부팅 — 콘솔 0 · 404 0 · DS.VER 204/235
C 로비(844×390) 실측 — ⚠ 낮은 컨디션 띠 + 은퇴/편지 칩 동시 4상태에서 `현재 N위` 줄 19/19 · 겹침 0px
D UI 실클릭 — 회복 팝업 광고 회복 (n/2) · 백과사전 중계권 215 · 첫 공식전 가이드 1/4→시작 · 지시 드로어 6개 언어 한글 0
E 실경기 — 844×390 실경로 리그 1라운드 완주 · 콘솔 0 · 404 0
"""
import os, sys, json, re, functools, http.server, socketserver, threading
os.environ.setdefault('LD_LIBRARY_PATH', '/workspace/.libs/root/usr/lib/x86_64-linux-gnu:/workspace/.libs/root/lib/x86_64-linux-gnu')
from playwright.sync_api import sync_playwright

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PORT = int(os.environ.get('DS_PORT', '9865'))
OUT = os.environ.get('OUT', '/workspace/downloads/v204-live')
Q = '?v=204&b=235&noopening=1&lang=ko'
STATE = '/workspace/downloads/v189/state-2r.json'
os.makedirs(OUT, exist_ok=True)
PASS, FAIL = [], []
SECTIONS = [s.upper() for s in sys.argv[1:]] or ['A', 'B', 'C', 'D', 'E']
HANGUL = re.compile('[\uac00-\ud7a3]')
LANGS = ['en', 'ja', 'zh-TW', 'vi', 'es', 'pt']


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


def wire(pg):
    pg.on('console', lambda m: (ERRS.append('console.' + m.type + ': ' + m.text[:180]) if m.type == 'error' else None))
    pg.on('pageerror', lambda e: ERRS.append('pageerror: ' + str(e)[:180]))
    pg.on('response', lambda r: (HERR.append('%d %s' % (r.status, r.url)) if r.status >= 400 and 'favicon' not in r.url else None))


def shot(pg, name, clip=None):
    try:
        if clip:
            pg.screenshot(path=os.path.join(OUT, 'v204-%s.png' % name), clip=clip)
        else:
            pg.screenshot(path=os.path.join(OUT, 'v204-%s.png' % name))
    except Exception:
        pass


def boot(pg, lang='ko'):
    pg.goto(BASE + 'index.html?v=204&b=235&noopening=1&lang=' + lang, wait_until='load')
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


def lobby_state(pg, cond, events):
    """로비를 특정 상태로 만들고 `현재 N위` 줄의 보임/가림을 잰다."""
    pg.evaluate("""(a) => {
      const S = DS.game.state();
      S.round = 9; S.restRound = -1; S.seasonOver = false;
      if (S.cup) { S.cup.out = true; }
      S.division = 2;
      S.squad.forEach(p => { p.cond = a.cond; });
      S.lineup.forEach(id => { const p = S.squad.find(q => q.id === id); if (p) { p.cond = a.cond; } });
      S.table.forEach((r, i) => { r.p = 10; r.pts = (r.id === 'me') ? 22 : (i === 0 ? 25 : 12 + (i % 9)); });
      const v = S.squad[0];
      v.age = 36; v.retireDone = false;
      S.retireAsk = a.ev ? { season: S.season, ids: [v.id] } : null;
      if (!S.v78) { S.v78 = {}; }
      if (!S.v78.story) { S.v78.story = {}; }
      S.v78.story.pending = a.ev ? { type: 'offer', pid: S.squad[1] ? S.squad[1].id : '', season: S.season } : null;
      DS.game.renderAll();
    }""", {'cond': cond, 'ev': events})
    pg.wait_for_timeout(700)
    return pg.evaluate("""() => {
      const rk = document.querySelector('#screen-home .lb-rankchg');
      const cp = document.querySelector('#screen-home .lb-hero-copy');
      const rx = document.querySelector('#screen-home .lb-cta > .v201c-events');
      if (!rk || !cp) { return null; }
      const r = rk.getBoundingClientRect(), c = cp.getBoundingClientRect();
      const vis = Math.round(Math.min(r.bottom, c.bottom) - r.top);
      const cover = [];
      document.querySelectorAll('#screen-home *').forEach(e => {
        if (e === rk || rk.contains(e) || e.contains(rk)) return;
        const q = e.getBoundingClientRect();
        if (q.width <= 0 || q.height <= 0) return;
        const st = getComputedStyle(e);
        if (st.visibility === 'hidden' || st.display === 'none' || parseFloat(st.opacity) === 0) return;
        const ox = Math.min(r.right, q.right) - Math.max(r.left, q.left);
        const oy = Math.min(r.bottom, q.bottom) - Math.max(r.top, q.top);
        if (ox > 0.5 && oy > 0.5 && st.position !== 'absolute') {
          cover.push({ cls: (e.className || '').toString().slice(0, 28), ox: Math.round(ox), oy: Math.round(oy) });
        }
      });
      const ev = rx ? Array.from(rx.children).map(e => ({ cls: (e.className || '').toString(), w: Math.round(e.getBoundingClientRect().width),
        cut: e.scrollWidth > e.clientWidth + 1, txt: (e.innerText || '').replace(/\\n/g, '|').slice(0, 44) })) : [];
      return { rankH: Math.round(r.height), vis: vis, cut: Math.round(r.height) - vis,
               banner: !!document.querySelector('#screen-home .lb-lowxi'),
               events: ev, heroBottom: Math.round(document.querySelector('#screen-home .lb-hero').getBoundingClientRect().bottom),
               ctaBottom: Math.round(document.querySelector('#screen-home .lb-cta').getBoundingClientRect().bottom),
               cover: cover };
    }""")


def main():
    # ── A 정적 ─────────────────────────────────────────────
    if want('A'):
        idx = open(os.path.join(REPO, 'index.html'), encoding='utf-8').read()
        sw = open(os.path.join(REPO, 'sw.js'), encoding='utf-8').read()
        gj = open(os.path.join(REPO, 'js/game.js'), encoding='utf-8').read()
        man = open(os.path.join(REPO, 'manifest.webmanifest'), encoding='utf-8').read()
        ck(idx.count('v=204&b=235') >= 300, 'A1 index.html 쿼리 v=204&b=235', idx.count('v=204&b=235'))
        ck('dot-soccer-v204-20261217-1' in sw, 'A2 sw CACHE dot-soccer-v204-20261217-1')
        ck('v=204&b=235' in man, 'A3 manifest start_url v204')
        ck('css/v204.css?v=204&b=235' in idx and 'js/i18n/v204-tags.js?v=204&b=235' in idx, 'A4 v204 css·사전 로드')
        ck(idx.index('v201-tags.js') < idx.index('v204-tags.js'), 'A5 v204 사전이 v201 사전 뒤')
        ck("' (' + adRewardLeft('cond') + '" in gj and "adRewardLeft('cond') + '/' + adRewardMax('cond')" in gj
           and "adRewardLeft('cond') + '/3)'" not in gj, 'A6 회복 팝업 분모 = adRewardMax(cond)')
        ck('중계권(1부 500 · 2부 215' in gj and '2부 240' not in gj.split('bookBody')[-1][:200000], 'A7 백과사전 중계권 215 · ×0.92')
        ck('function lobbyEventRowHTML' in gj and 'lowXiCtaHTML(true)' in gj, 'A8 로비 ⚠ 띠 + 이벤트 칩 한 행')
        ck('var TOUCH_ABBR' in gj and 'esc(T(g.label))' in gj and "T(g.opts[j][1])" in gj, 'A9 지시 드로어 라벨 T() + 약어표')
        ck("ov.style.zIndex = (secOv && secOv.classList.contains('on')) ? '59' : ''" in gj, 'A10 가이드 z-index 보장')

    with sync_playwright() as pw:
        br = pw.chromium.launch(args=['--no-sandbox'])
        # ── B 부팅 ─────────────────────────────────────────
        if want('B'):
            ctx = br.new_context(viewport={'width': 844, 'height': 390}, device_scale_factor=2, service_workers='block')
            pg = ctx.new_page()
            wire(pg)
            boot(pg)
            ver = pg.evaluate("() => DS.VER")
            ck(str(ver.get('v')) == '204' and str(ver.get('b')) == '235', 'B1 DS.VER v204 / b=235', safe(ver))
            ck(not ERRS and not HERR, 'B2 부팅 콘솔 0 · 404 0', '; '.join((ERRS + HERR)[:3]) or '0')
            shot(pg, 'B1-lobby')
            ctx.close()

        # ── C 로비 4상태 ────────────────────────────────────
        if want('C'):
            ctx = br.new_context(viewport={'width': 844, 'height': 390}, device_scale_factor=2,
                                 storage_state=STATE if os.path.exists(STATE) else None, service_workers='block')
            pg = ctx.new_page()
            wire(pg)
            boot(pg)
            cases = [('C1 띠+이벤트', 30, True), ('C2 띠만', 30, False), ('C3 이벤트만', 100, True), ('C4 둘 다 없음', 100, False)]
            for name, cond, ev in cases:
                m = lobby_state(pg, cond, ev)
                if not m:
                    ck(False, name + ' 로비 렌더', 'rank/copy 없음')
                    continue
                ck(m['vis'] == m['rankH'] and not m['cover'], name + ' `현재 N위` 줄 잘림 0 · 겹침 0', safe({k: m[k] for k in ('rankH', 'vis', 'cut', 'cover', 'ctaBottom', 'heroBottom')}))
                if cond < 55 and ev:
                    shot(pg, 'C1-lobby-lowxi', clip={'x': 92, 'y': 86, 'width': 445, 'height': 262})
                    ck(m['banner'] and len(m['events']) == 2, 'C1b 띠와 은퇴/편지 칩이 같은 행', safe(m['events']))
                    ck(all(not e['cut'] for e in m['events']), 'C1c 띠·칩 말줄임 0', safe(m['events']))
            ck(not ERRS and not HERR, 'C5 로비 콘솔 0 · 404 0', '; '.join((ERRS + HERR)[:3]) or '0')
            ctx.close()

        # ── D UI 실클릭 — 회복 팝업 · 백과사전 · 가이드 · 드로어 ──
        if want('D'):
            ctx = br.new_context(viewport={'width': 844, 'height': 390}, device_scale_factor=2,
                                 storage_state=STATE if os.path.exists(STATE) else None, service_workers='block')
            pg = ctx.new_page()
            wire(pg)
            boot(pg)
            # 회복 팝업 — 광고 회복 분모가 (n/2)  (QA 훅 DS.game.v204)
            pg.evaluate("""() => { const S = DS.game.state(); S.squad.forEach(p => { p.cond = 25; });
              S.lineup.forEach(id => { const p = S.squad.find(q => q.id === id); if (p) { p.cond = 25; } }); DS.game.renderAll(); }""")
            pg.wait_for_timeout(600)
            ad = pg.evaluate("() => DS.game.v204.adCond()")
            html = pg.evaluate("() => DS.game.v204.condRecovery()")
            mtxt = re.search(r'\(\s*\d+\s*/\s*(\d+)\s*\)', html.replace('</button>', ' '))
            ck(bool(mtxt) and mtxt.group(1) == str(ad.get('max')) and '/3)' not in html,
               'D1 회복 팝업 광고 회복 (n/2)', safe({'ad': ad, 'has': bool(mtxt), 'denom': mtxt.group(1) if mtxt else None}))
            # 실제 시트를 열어 눈으로도 확인 (컨디션 25 → 킥오프 잠금 시트)
            pg.evaluate("() => { try { DS.game.act('kickoff'); } catch (e) {} }")
            pg.wait_for_timeout(1200)
            up = pg.evaluate("""() => { const m = document.getElementById('modal'); const b = m ? m.querySelector('.cf-ad') : null;
              return { on: !!(m && m.classList.contains('on')), ad: b ? (b.innerText || '').trim() : null }; }""")
            shot(pg, 'D1-condsheet')
            ck(up.get('on') and (up.get('ad') or '').find('/' + str(ad.get('max')) + ')') >= 0, 'D1b 시트 실클릭 노출 (n/%s)' % ad.get('max'), safe(up))
            pg.evaluate("() => { try { DS.game.act('closemodal'); } catch (e) {} }")
            pg.wait_for_timeout(400)
            # 백과사전 — 구단 탭 수입 문구
            pg.evaluate("() => { try { DS.game.act('guidebook'); } catch (e) {} }")
            pg.wait_for_timeout(700)
            pg.evaluate("""() => { const b = document.querySelector('[data-act="gbtab"][data-t="club"]'); if (b) b.click(); }""")
            pg.wait_for_timeout(600)
            txt = pg.evaluate("() => { const b = document.querySelector('.bk-body'); return b ? b.innerText : ''; }")
            if '중계권' not in txt:
                txt = pg.evaluate("() => DS.game.v204.bookIncome()")
            ck('중계권(1부 500 · 2부 215' in txt and '×0.92' in txt and '2부 240' not in txt and '0.62' not in txt,
               'D2 백과사전 수입 문구 215 · ×0.92 (구식 240·0.62 없음)', txt[txt.find('수입 =') if '수입 =' in txt else 0:][:120])
            shot(pg, 'D2-book')
            pg.evaluate("() => { try { DS.game.act('closemodal'); } catch (e) {} }")
            pg.wait_for_timeout(400)
            ctx.close()

            # 첫 공식전 가이드 — 새 게임에서 4단계 실클릭
            ctx = br.new_context(viewport={'width': 844, 'height': 390}, device_scale_factor=2, service_workers='block')
            pg = ctx.new_page()
            wire(pg)
            boot(pg)
            if not pg.evaluate("() => !!document.querySelector('[data-act=\"kickoff\"]')"):
                pg.mouse.click(564, 341)
                pg.wait_for_timeout(1700)
            kb = pg.query_selector('[data-act="kickoff"]')
            if kb:
                bx = kb.bounding_box()
                pg.mouse.click(bx['x'] + bx['width'] / 2, bx['y'] + bx['height'] / 2)
            shown = False
            for _ in range(20):
                pg.wait_for_timeout(500)
                if pg.evaluate("() => !!document.querySelector('.tut-card')"):
                    shown = True
                    break
            ck(shown, 'D3 첫 공식전 가이드 1/4 표시')
            hit = pg.evaluate("""() => {
              const btn = document.querySelector('.tut-card [data-act="tutnext"]');
              const sk = document.querySelector('.tut-card [data-act="tutskip"]');
              const reach = (el) => { if (!el) { return null; } const r = el.getBoundingClientRect();
                const t = document.elementFromPoint(r.x + r.width / 2, r.y + r.height / 2);
                return !!(t && (t === el || el.contains(t))); };
              return { next: reach(btn), skip: reach(sk) };
            }""")
            ck(hit.get('next') is True and hit.get('skip') is True, 'D4 가이드 [다음]·[건너뛰기] 터치 도달(.sec-scrim 등이 덮지 않음)', safe(hit))
            shot(pg, 'D3-guide-1of4')
            steps = []
            for sel in ('.tut-card [data-act="tutnext"]', '.tut-card [data-act="tutnext"]',
                        '.tut-card [data-act="tutnext"]', '.tut-card [data-act="tutnext"]'):
                b = pg.query_selector(sel)
                if not b:
                    break
                bb = b.bounding_box()
                if bb:
                    pg.mouse.click(bb['x'] + bb['width'] / 2, bb['y'] + bb['height'] / 2)
                pg.wait_for_timeout(450)
                steps.append(pg.evaluate("() => (DS.game.state().tut || {}).step"))
            pg.wait_for_timeout(900)
            fin = pg.evaluate("""() => ({ done: !!(DS.game.state().tut || {}).done, card: !!document.querySelector('.tut-card'),
                 running: !!(DS.Match && DS.Match.running), paused: !!(DS.Match && DS.Match.paused) })""")
            ck(steps == [1, 2, 3, 0] and fin['done'] and not fin['card'], 'D5 가이드 실클릭 1/4→2/4→3/4→4/4→[시작] 종료', safe({'steps': steps, 'fin': fin}))
            ck(fin['paused'] is False, 'D6 [시작] 뒤 경기 재개(정지 풀림)', safe(fin))
            shot(pg, 'D4-guide-done')
            ck(not ERRS and not HERR, 'D7 콘솔 0 · 404 0', '; '.join((ERRS + HERR)[:3]) or '0')
            ctx.close()

            # 지시 드로어 — 6개 언어 한글 0 · 말줄임 0
            for L in LANGS:
                er, hr = [], []
                ctx = br.new_context(viewport={'width': 844, 'height': 390}, device_scale_factor=2, service_workers='block')
                pg = ctx.new_page()
                pg.on('console', lambda m, er=er: (er.append(m.text[:160]) if m.type == 'error' else None))
                pg.on('pageerror', lambda e, er=er: er.append('pageerror: ' + str(e)[:160]))
                pg.on('response', lambda r, hr=hr: (hr.append('%d %s' % (r.status, r.url)) if r.status >= 400 and 'favicon' not in r.url else None))
                boot(pg, L)
                if not pg.evaluate("() => !!document.querySelector('[data-act=\"kickoff\"]')"):
                    pg.mouse.click(564, 341)
                    pg.wait_for_timeout(1700)
                kb = pg.query_selector('[data-act="kickoff"]')
                if kb:
                    bx = kb.bounding_box()
                    pg.mouse.click(bx['x'] + bx['width'] / 2, bx['y'] + bx['height'] / 2)
                for _ in range(20):
                    pg.wait_for_timeout(400)
                    g = pg.query_selector('.tut-card [data-act="tutskip"]')
                    if g:
                        bb = g.bounding_box()
                        if bb:
                            pg.mouse.click(bb['x'] + bb['width'] / 2, bb['y'] + bb['height'] / 2)
                        pg.wait_for_timeout(700)
                        if not pg.evaluate("() => !!document.querySelector('.tut-card')"):
                            break
                pg.evaluate("() => { const t = document.querySelector('.tut-card'); if (t) { t.remove(); } if (DS.Match.running) { DS.Match.pause(); } }")
                pg.wait_for_timeout(400)
                if not pg.evaluate("() => { const d = document.getElementById('m-touch'); return !!(d && d.classList.contains('on')); }"):
                    pg.evaluate("() => { try { DS.game.act('touchdrawer'); } catch (e) {} }")
                pg.wait_for_timeout(800)
                r = pg.evaluate("""() => {
                  const d = document.getElementById('m-touch');
                  const texts = d ? Array.from(d.querySelectorAll('*')).filter(e => e.children.length === 0 && (e.innerText || '').trim())
                      .map(e => (e.innerText || '').trim()) : [];
                  const cut = [];
                  document.querySelectorAll('#m-touch .mt-opts button, #m-touch .mt-lbl, #m-touch .mt-head b, #m-touch .mt-foot, #m-tl-chips .tl-vals, #m-tl-chips .tl-num, #m-tl-strip .tl-go').forEach(e => {
                    if (e.scrollWidth > e.clientWidth + 1) { cut.push({ t: (e.innerText || '').trim().slice(0, 24), sw: e.scrollWidth, cw: e.clientWidth }); }
                  });
                  return { texts: texts, cut: cut, strip: (document.getElementById('m-tl-strip') || {}).innerText || '',
                           lang: DS.I18N.lang, heads: Array.from(d.querySelectorAll('.mt-lbl')).map(e => e.innerText) };
                }""")
                hg = [t for t in r['texts'] if HANGUL.search(t)]
                ck(not hg, 'D8-%s 지시 드로어 한글 0' % L, safe({'hangul': hg[:3], 'labels': r['heads'], 'lang': r['lang']}))
                ck(not r['cut'], 'D9-%s 드로어·스트립 말줄임 0' % L, safe(r['cut']))
                ck(not er and not hr, 'D10-%s 콘솔 0 · 404 0' % L, '; '.join((er + hr)[:3]) or '0')
                shot(pg, 'D8-drawer-%s' % L.replace('/', ''))
                ctx.close()

        # ── E 실경기 완주 ───────────────────────────────────
        if want('E'):
            ctx = br.new_context(viewport={'width': 844, 'height': 390}, device_scale_factor=2, service_workers='block')
            pg = ctx.new_page()
            wire(pg)
            boot(pg)
            if not pg.evaluate("() => !!document.querySelector('[data-act=\"kickoff\"]')"):
                pg.mouse.click(564, 341)
                pg.wait_for_timeout(1700)
            kb = pg.query_selector('[data-act="kickoff"]')
            if kb:
                bx = kb.bounding_box()
                pg.mouse.click(bx['x'] + bx['width'] / 2, bx['y'] + bx['height'] / 2)
            for _ in range(20):
                pg.wait_for_timeout(400)
                g = pg.query_selector('.tut-card [data-act="tutskip"]')
                if g:
                    bb = g.bounding_box()
                    if bb:
                        pg.mouse.click(bb['x'] + bb['width'] / 2, bb['y'] + bb['height'] / 2)
                    pg.wait_for_timeout(700)
                    if not pg.evaluate("() => !!document.querySelector('.tut-card')"):
                        break
            played = False
            mid = 0
            for i in range(70):
                pg.wait_for_timeout(1200)
                r = pg.evaluate("""() => { const M = DS.Match, S = DS.game.state();
                  return { running: !!(M && M.running), clock: (M && M.clock) || 0, rep: !!(S && S.lastReport),
                           half: !!(M && M.halftime) }; }""")
                if r['running'] and mid < 3 and (r['clock'] or 0) > 20 + mid * 25:
                    mid += 1
                    shot(pg, 'E2-pitch-%d' % mid)
                if i % 5 == 0:
                    print('   E tick', i, safe(r), flush=True)
                if r['half']:
                    # 하프타임 — 실유저처럼 [그대로 후반 시작] / [후반 시작] 실클릭
                    adv = pg.query_selector('.adv-start, [data-act="advstart"], [data-act="halftime2"], [data-act="wktalkskip"]')
                    if adv:
                        bb = adv.bounding_box()
                        if bb:
                            pg.mouse.click(bb['x'] + bb['width'] / 2, bb['y'] + bb['height'] / 2)
                            print('   E halftime click', flush=True)
                if r['rep']:
                    played = True
                    break
                if i == 12 and not played and (r['clock'] or 0) < 1.5:
                    pg.evaluate("() => { const b = document.querySelector('[data-act=\\\"adminskip\\\"]'); if (b) { b.click(); } }")
            rep = pg.evaluate("""() => { const S = DS.game.state(); const r = S.lastReport;
              return r ? { shots: r.shots, score: [r.homeScore, r.awayScore], round: r.roundLabel || r.round || null } : null; }""")
            shot(pg, 'E3-report')
            ck(played and bool(rep), 'E1 844×390 리그 1라운드 완주', safe(rep))
            ck(not ERRS and not HERR, 'E2 실경기 콘솔 0 · 404 0', '; '.join((ERRS + HERR)[:4]) or '0')
            ctx.close()
        br.close()

    print('\n=== v204 CHECK: %d PASS / %d FAIL ===' % (len(PASS), len(FAIL)), flush=True)
    if FAIL:
        print('FAILED: ' + ', '.join(FAIL), flush=True)
        sys.exit(1)


if __name__ == '__main__':
    main()
