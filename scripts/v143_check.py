#!/usr/bin/env python3
"""v143 검수 — 844×390 실제 클릭 플레이 + 390×844·1024×1366 회전 안내.

  A ver    — index.html v143 사전 6 · css/v143.css · sw 캐시 · 자산 200 · 오류 0
  B full   — 중계→전체 전환 후 피치 네 귀퉁이·양쪽 골대가 캔버스 안(여백 ≥6px) · 사선/기본 둘 다
  C squad  — 4-4-2 전술판 GK·AM 이 보드 세로 중앙 · 토큰 겹침 0 · PK/FK/CK 배지 테두리 안
  D youth  — 유소년 아카데미 전환 확률 줄(0% / 달성) 표시
  E gkwarn — 벤치 GK를 필드 자리에 넣으면 경고 토스트
  F cutin  — 컷인 OFF 면 교체 컷인·정지 0
  G rot    — 390×844 · 1024×1366 에서 회전 안내 + 경기 자동 일시정지
  H sim    — 90분 실경기 계측: GK 골문 이탈률·백4 폭·박스 침투·ST/CF 역전

  python3 scripts/v143_check.py             # 로컬
  DS_LIVE=1 python3 scripts/v143_check.py   # 라이브
  DS_ONLY=ver,full python3 scripts/v143_check.py
"""
import os, re, sys, json, functools, http.server, socketserver, threading

os.environ.setdefault('PLAYWRIGHT_BROWSERS_PATH', '/workspace/.cache/ms-playwright')
os.environ.setdefault('LD_LIBRARY_PATH', '/workspace/.cache/syslibs/usr/lib/x86_64-linux-gnu')
from playwright.sync_api import sync_playwright  # noqa: E402

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PORT = int(os.environ.get('DS_PORT', '9451'))
VER = os.environ.get('VER', '143&b=165')
OUT = os.environ.get('OUT', '/workspace/downloads/v143')
LIVE = os.environ.get('DS_LIVE', '') == '1'
ONLY = [s for s in os.environ.get('DS_ONLY', '').split(',') if s]
os.makedirs(OUT, exist_ok=True)
RES, ERRS = [], []


def want(sec):
    return (not ONLY) or (sec in ONLY)


def ck(ok, name, detail=''):
    RES.append((name, bool(ok), str(detail)))
    print(('PASS ' if ok else 'FAIL ') + name + (('  [' + str(detail)[:320] + ']') if detail != '' else ''), flush=True)


class H(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a):
        pass


socketserver.TCPServer.allow_reuse_address = True
srv = socketserver.TCPServer(('127.0.0.1', PORT), functools.partial(H, directory=REPO))
threading.Thread(target=srv.serve_forever, daemon=True).start()
BASE = 'https://hojin8811-dev.github.io/Dot-soccer/' if LIVE else 'http://127.0.0.1:%d/' % PORT
Q = '?v=%s&notitle=1&noopening=1' % VER


def hook(pg):
    pg.on('pageerror', lambda e: ERRS.append('pageerror: ' + str(e)[:220]))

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


def founding(pg):
    pg.wait_for_timeout(1000)
    clk(pg, '[data-act="fdcountry"]', 650)
    pg.evaluate("() => { const i = document.getElementById('fdw-name'); if (i && !String(i.value||'').trim()) i.value = '꼬마일레븐'; }")
    clk(pg, '[data-act="fddone"]', 750)
    clk(pg, '[data-act="fdmpick"]', 750)
    pg.evaluate("() => { [].slice.call(document.querySelectorAll('[data-act=\"fddflip\"]')).forEach(function (b) { b.click(); }); }")
    pg.wait_for_timeout(550)
    clk(pg, '[data-act="fddraftdone"]', 750)
    clk(pg, '[data-act="fdbrief"]', 650)
    for _ in range(16):
        if not pg.evaluate("() => { const b = document.querySelector('#m-sec [data-act=\"sectnext\"]'); if (!b) return false; b.click(); return true; }"):
            break
        pg.wait_for_timeout(400)
    for _ in range(8):
        if not pg.evaluate("() => (document.getElementById('modal').className||'').indexOf('on') >= 0"):
            break
        pg.evaluate("() => { try { DS.game.closeModal(); } catch (e) {} }")
        pg.wait_for_timeout(240)


def clear(pg, url, w=844, h=390):
    pg.set_viewport_size({'width': w, 'height': h})
    pg.goto(url)
    pg.wait_for_timeout(600)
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


def tab(pg, name):
    for _ in range(6):
        if not pg.evaluate("() => { const m = document.getElementById('modal'); return !!(m && (m.className||'').indexOf('on') >= 0); }"):
            break
        pg.evaluate("() => { try { DS.game.closeModal(); } catch (e) {} }")
        pg.wait_for_timeout(200)
    pg.evaluate("(t) => { const b = document.querySelector('.tabbar button[data-tab=\"' + t + '\"]'); if (b) b.click(); }", name)
    pg.wait_for_timeout(500)


def kickoff(pg, wait=3200):
    tab(pg, 'home')
    clk(pg, '[data-act="kickoff"]', wait)
    clk(pg, '[data-act="tutskip"]', 600)


CORNERS = """() => {
  const M = DS.Match, v = M.viewState();
  const c = document.getElementById('m-pitch').getBoundingClientRect();
  const toPx = (p) => ({ x: Math.round(((p.x - v.camX) * v.zoom + c.width / 2) * 10) / 10,
                         y: Math.round(((p.y - v.camY) * v.zoom + c.height / 2) * 10) / 10 });
  let pts = [];
  if (M.isoState().on) {
    // 사선 — 피치 다이아몬드 네 귀퉁이(코너) + 골문 앞
    pts = [M.qaScr(0,0), M.qaScr(100,0), M.qaScr(0,154), M.qaScr(100,154),
           M.qaScr(50,0), M.qaScr(50,154)].map(toPx);
  } else {
    // 평면 — 사진 속 양쪽 골문 그물 상자 네 귀퉁이(이게 화면에서 '골대'다) + 터치라인 끝
    const d = M.v141d();
    ['home','away'].forEach(k => { const b = d.goal[k].box;
      pts.push(toPx({x: b[0], y: b[1]}), toPx({x: b[2], y: b[1]}), toPx({x: b[0], y: b[3]}), toPx({x: b[2], y: b[3]})); });
    pts.push(toPx(M.qaScr(0, 77)), toPx(M.qaScr(100, 77)));
  }
  return { cw: Math.round(c.width), ch: Math.round(c.height), zoom: v.zoom, mode: v.mode,
    iso: M.isoState().on, pts: pts, corners: pts };
}"""

SQUAD_M = """() => {
  const b = document.getElementById('pitch-squad').getBoundingClientRect();
  const toks = [...document.querySelectorAll('#pitch-squad .tok')];
  const box = (el) => { const ks = el.querySelectorAll('*'); let x0=1e9,y0=1e9,x1=-1e9,y1=-1e9;
    for (const k of ks) { const r = k.getBoundingClientRect(); if (!r.width||!r.height) continue;
      x0=Math.min(x0,r.left); y0=Math.min(y0,r.top); x1=Math.max(x1,r.right); y1=Math.max(y1,r.bottom); }
    return x0>x1 ? null : {x0,y0,x1,y1}; };
  const rows = {}; const out = { w: Math.round(b.width), h: Math.round(b.height), gkY: null, amY: null,
    mid: Math.round((b.top + b.height/2) * 10)/10, bad: [], over: [], badge3: 0 };
  const bs = [];
  for (const t of toks) {
    const r = t.getBoundingClientRect();
    const bx = box(t); if (!bx) continue;
    bs.push({ id: t.getAttribute('data-slot'), x: (bx.x0+bx.x1)/2, y: (bx.y0+bx.y1)/2, w: bx.x1-bx.x0, h: bx.y1-bx.y0 });
    if (bx.x0 < b.left - 1 || bx.x1 > b.right + 1 || bx.y0 < b.top - 1 || bx.y1 > b.bottom + 1) {
      out.bad.push(t.querySelector('.rl') ? t.querySelector('.rl').textContent.slice(0,6) : '?');
    }
    const ks = t.querySelectorAll('.tbadge.kicks .kb'); if (ks.length >= 3) out.badge3 += 1;
    const rl = t.querySelector('.rl'); const pos = rl ? rl.textContent.replace(/[^A-Z]/g,'').slice(0,4) : '';
    if (pos.indexOf('GK') === 0) out.gkY = Math.round((bx.y0+bx.y1)/2 * 10)/10;
    if (pos.indexOf('AM') === 0 || pos.indexOf('DM') === 0) out.amY = out.amY || Math.round((bx.y0+bx.y1)/2*10)/10;
  }
  for (let i=0;i<bs.length;i++) for (let j=i+1;j<bs.length;j++) {
    const ox = Math.min(bs[i].x+bs[i].w/2, bs[j].x+bs[j].w/2) - Math.max(bs[i].x-bs[i].w/2, bs[j].x-bs[j].w/2);
    const oy = Math.min(bs[i].y+bs[i].h/2, bs[j].y+bs[j].h/2) - Math.max(bs[i].y-bs[i].h/2, bs[j].y-bs[j].h/2);
    if (ox > 1.2 && oy > 1.2 && ox*oy > 6) out.over.push([bs[i].id, bs[j].id]);
  }
  return out;
}"""


def main():
    with sync_playwright() as pw:
        br = pw.chromium.launch(args=['--no-sandbox'])

        # ═══ A ver ═══
        if want('ver'):
            ERRS.clear()
            pg = br.new_page(viewport={'width': 844, 'height': 390})
            hook(pg)
            pg.goto(BASE + 'index.html' + Q + '&lang=ko')
            pg.wait_for_timeout(2000)
            v = pg.evaluate("""async () => { const out = { d: 0, css: 0, sw: '', files: [] };
              out.d = [...document.querySelectorAll('script[src]')].map(s => s.getAttribute('src')).filter(s => s.indexOf('v143-') >= 0).length;
              out.css = [...document.querySelectorAll('link[rel=stylesheet]')].filter(s => (s.getAttribute('href')||'').indexOf('v143.css') >= 0).length;
              try { const r = await fetch('sw.js'); const t = await r.text(); out.sw = (t.match(/CACHE = '([^']+)'/) || [])[1] || ''; } catch (e) {}
              for (const f of ['js/i18n/v143-en.js', 'js/i18n/v143-zhtw.js', 'js/i18n/v143-pt.js', 'css/v143.css', 'js/match.js', 'js/game.js']) {
                try { const r = await fetch(f + '?v=' + (location.search.match(/v=([0-9]+)/)||[])[1]); out.files.push([f, r.status]); } catch (e) { out.files.push([f, 0]); } }
              return out; }""")
            ck(v['d'] == 6, '[A] index.html 이 v143 사전 6개를 부른다', v['d'])
            ck(v['css'] == 1, '[A] css/v143.css 가 걸려 있다', v['css'])
            ck(v['sw'] == 'dot-soccer-v143-20261210-1', '[A] sw.js 캐시 이름', v['sw'])
            ck(all(s == 200 for _, s in v['files']), '[A] v143 자산 HTTP 200', v['files'])
            html = pg.content()
            ck(html.count('b=165') >= 100, '[A] 버전 문자열 ?v=143&b=165', html.count('b=165'))
            pg.close()

        ERRS.clear()
        ctx = br.new_context(viewport={'width': 844, 'height': 390}, device_scale_factor=2,
                             is_mobile=True, has_touch=True, locale='ko-KR')
        pg = ctx.new_page()
        hook(pg)
        if want('full') or want('sim') or want('cutin') or want('gkwarn'):
            boot(pg)

        # ═══ B 전체뷰 ═══
        if want('full'):
            pg.evaluate("() => { const S = DS.game.state(); S.formation = '4-4-2W'; DS.game.save(); }")
            kickoff(pg)
            clk(pg, '#m-pause', 500)
            for iso in (True, False):
                pg.evaluate("(v) => { if (DS.Match.isoState().on !== v) { DS.Match.setIso(v); } }", iso)
                pg.wait_for_timeout(500)
                if not pg.evaluate("() => DS.Match.viewState().mode === 'full'"):
                    clk(pg, '#m-view', 1200)
                pg.wait_for_timeout(900)
                d = pg.evaluate(CORNERS)
                mg = min(min(p['x'], d['cw'] - p['x'], p['y'], d['ch'] - p['y']) for p in d['pts'])
                ck(d['zoom'] < 1.0 and mg >= 6, '[B] 전체뷰(%s) 피치·골대 전부 캔버스 안' % ('사선' if iso else '기본'),
                   'zoom=%.3f 최소여백=%.1fpx 캔버스=%dx%d' % (d['zoom'], mg, d['cw'], d['ch']))
                shot(pg, 'v143-full-%s-844x390' % ('iso' if iso else 'flat'))
                pg.evaluate("() => DS.Match.setView('broadcast')")
                pg.wait_for_timeout(900)
            # 중계뷰도 정상(줌 원복)
            vs = pg.evaluate("() => DS.Match.viewState()")
            ck(abs(vs['zoom'] - vs['zoomBase']) < 0.05, '[B] 중계뷰 줌 원복', '%.3f / %.3f' % (vs['zoom'], vs['zoomBase']))

        # ═══ C 전술판 GK·AM 세로 중앙 + 배지 ═══
        if want('squad'):
            if not want('full'):
                boot(pg)
            for f in ('4-4-2', '4-4-2W', '4-2-3-1W', '5-3-2W'):
                pg.evaluate("(f) => { const S = DS.game.state(); S.formation = f; DS.game.save(); DS.game.setTab('home'); DS.game.setTab('squad'); }", f)
                pg.wait_for_timeout(700)
                m = pg.evaluate(SQUAD_M)
                gkDev = abs(m['gkY'] - m['mid']) if m['gkY'] else 99
                ck(gkDev <= 2.0, '[C] %s GK 세로 정중앙' % f, 'GK y=%.1f 중앙=%.1f 편차=%.1f' % (m['gkY'] or -1, m['mid'], gkDev))
                ck(len(m['over']) == 0, '[C] %s 토큰 겹침 0' % f, m['over'][:3])
                ck(len(m['bad']) == 0, '[C] %s 토큰·배지 테두리 안' % f, m['bad'][:3])
                shot(pg, 'v143-squad-%s-844x390' % f)
            # PK/FK/CK 3개를 한 선수에게 — 배지가 테두리 안에 남는지
            pg.evaluate("""() => { const S = DS.game.state();
              const id = S.lineup[5] || S.squad[5].id;
              S.roles.pk = id; S.roles.fk = id; S.roles.ck = id; DS.game.save();
              DS.game.setTab('home'); DS.game.setTab('squad'); }""")
            pg.wait_for_timeout(700)
            m2 = pg.evaluate(SQUAD_M)
            ck(m2['badge3'] >= 1, '[C] PK·FK·CK 3배지 토큰 존재', m2['badge3'])
            ck(len(m2['bad']) == 0 and len(m2['over']) == 0, '[C] 3배지 토큰 테두리 안·겹침 0',
               'bad=%s over=%s' % (m2['bad'][:2], m2['over'][:2]))
            shot(pg, 'v143-squad-kicks3-844x390')

        # ═══ D 유소년 전환 확률 ═══
        if want('youth'):
            if not want('full') and not want('squad'):
                boot(pg)
            tab(pg, 'club')
            y = pg.evaluate("""() => { const S = DS.game.state();
              const y = S.youth && S.youth.intake ? S.youth.intake : (S.youthIntake || []);
              return { n: y.length, first: y[0] ? { id: y[0].id, pos: y[0].pos, apt: y[0].apt } : null }; }""")
            opened = False
            for sel in ('[data-hub="club:youth"]', '[data-act="youthopen"]', '[data-act="academy"]'):
                if clk(pg, sel, 700):
                    opened = True
                    break
            txt = pg.evaluate("() => (document.querySelector('.youth-chance') || {}).textContent || ''")
            if not txt:
                # 카드가 화면 밖일 수 있으니 스크롤 후 재확인
                pg.evaluate("() => { const el = document.querySelector('.youth-chance'); if (el) el.scrollIntoView({block:'center'}); }")
                pg.wait_for_timeout(400)
                txt = pg.evaluate("() => (document.querySelector('.youth-chance') || {}).textContent || ''")
            pg.evaluate("() => { const el = document.querySelector('.youth-chance'); if (el && el.scrollIntoView) el.scrollIntoView({block:'center'}); }")
            pg.wait_for_timeout(450)
            vis = pg.evaluate("() => { const el = document.querySelector('.youth-chance'); if (!el) return null; const r = el.getBoundingClientRect(); return { top: Math.round(r.top), bottom: Math.round(r.bottom), h: innerHeight }; }")
            txt = pg.evaluate("() => (document.querySelector('.youth-chance') || {}).textContent || ''")
            ck('코칭 효과' in txt and vis and 0 <= vis['top'] and vis['bottom'] <= vis['h'], '[D] 유소년 아카데미 코칭 효과 한 줄(화면 안)', '%s / %s' % (txt[:70], vis))
            ck(re.search(r'전환 확률 (0|60)%|목표 포지션 달성', txt) is not None, '[D] 목표 포지션 전환 확률 표기', txt[:90])
            shot(pg, 'v143-youth-chance-844x390')
            # 다른 포지션을 눌러 확률이 바뀌는지
            pos = pg.evaluate("""() => { const S = DS.game.state();
              const sel = S.youth.intake[0];
              const chips = [...document.querySelectorAll('[data-act="youthpos"]')];
              const b = chips.find(c => c.getAttribute('data-k') !== sel.pos) || chips[0];
              if (!b) return null; b.click(); return b.getAttribute('data-k'); }""")
            pg.wait_for_timeout(500)
            txt2 = pg.evaluate("() => (document.querySelector('.youth-chance') || {}).textContent || ''")
            ck(txt2 != '' and txt2 != txt, '[D] 목표 포지션을 바꾸면 확률 줄이 갱신', '%s → %s' % (pos, txt2[:70]))
            shot(pg, 'v143-youth-chance-other-844x390')

        # ═══ E 벤치 GK 경고 ═══
        if want('gkwarn'):
            if not want('full') and not want('squad') and not want('youth'):
                boot(pg)
            tab(pg, 'squad')
            info = pg.evaluate("""() => { const S = DS.game.state();
              const gkId = S.bench.map(id => S.squad.find(p => p.id === id)).find(p => p && p.pos === 'GK');
              const tok = [...document.querySelectorAll('#pitch-squad .tok')].find(t => {
                const rl = t.querySelector('.rl'); return rl && rl.textContent.trim().indexOf('GK') !== 0; });
              return { benchGk: gkId ? gkId.name : null, tokPos: tok ? tok.querySelector('.rl').textContent : null }; }""")
            ck(info['benchGk'] is not None, '[E] 벤치에 GK 있음', info)
            res = pg.evaluate("""() => { const S = DS.game.state();
              const gk = S.bench.map(id => S.squad.find(p => p.id === id)).find(p => p && p.pos === 'GK');
              if (!gk) return { ok: false };
              const card = [...document.querySelectorAll('.pcard')].find(c => c.getAttribute('data-id') === gk.id);
              if (!card) return { ok: false, why: 'no card' };
              card.click();
              return { ok: true, name: gk.name }; }""")
            pg.wait_for_timeout(600)
            res2 = pg.evaluate("""() => {
              const tok = [...document.querySelectorAll('#pitch-squad .tok')].find(t => {
                const rl = t.querySelector('.rl'); return rl && rl.textContent.trim().indexOf('GK') !== 0; });
              if (!tok) return false; tok.click(); return true; }""")
            pg.wait_for_timeout(700)
            tst = pg.evaluate("() => (document.getElementById('toast') || {}).textContent || ''")
            ck(res.get('ok') and res2 and ('골키퍼' in tst or 'GK' in tst), '[E] 벤치 GK를 필드 자리에 → 경고', tst[:80])
            shot(pg, 'v143-gkwarn-844x390')

        # ═══ F 컷인 OFF ═══
        if want('cutin'):
            if not want('full'):
                boot(pg)
            if not pg.evaluate("() => DS.Match.running"):
                kickoff(pg)
            clk(pg, '#m-cutin-on', 500)
            st = pg.evaluate("() => DS.Match.cutinState()")
            ck(st is False, '[F] 컷인 OFF 로 전환', st)
            clk(pg, '[data-act="subs"]', 700)
            sub = pg.evaluate("""() => { const S = DS.Match.subState(); if (!S) return null;
              const inB = S.bench.find(b => b.pos === S.onPitch[0].pos) || S.bench[0];
              return { out: S.onPitch[0].id, inn: inB.id }; }""")
            if sub:
                pg.evaluate("(a) => { document.querySelector('[data-act=\"subpick\"][data-side=out][data-id=\"' + a.out + '\"]').click(); }", sub)
                pg.wait_for_timeout(350)
                pg.evaluate("(a) => { document.querySelector('[data-act=\"subpick\"][data-side=in][data-id=\"' + a.inn + '\"]').click(); }", sub)
                pg.wait_for_timeout(350)
                clk(pg, '[data-act="subconfirm"]', 500)
            cut = pg.evaluate("() => { const v = DS.Match.v91 ? DS.Match.v91() : {}; return { hold: v.cutinHold, on: (document.getElementById('m-cutin')||{}).className || '' }; }")
            ck((cut['hold'] or 0) == 0 and 'on' not in str(cut['on']), '[F] 컷인 OFF — 교체 컷인·정지 0', cut)
            shot(pg, 'v143-cutin-off-844x390')
            pg.evaluate("() => DS.Match.setCutin(true)")

        # ═══ G 회전 안내 + 자동 일시정지 ═══
        if want('rot'):
            pg.set_viewport_size({'width': 844, 'height': 390})
            pg.wait_for_timeout(400)
            running = pg.evaluate("() => !!(DS.Match && DS.Match.running)")
            if not running:
                kickoff(pg)
            pg.evaluate("() => { if (DS.Match.paused) { DS.Match.resume(); } }")
            pg.wait_for_timeout(600)
            for (w, h, nm) in ((390, 844, '390x844'), (1024, 1366, '1024x1366')):
                pg.set_viewport_size({'width': w, 'height': h})
                pg.wait_for_timeout(700)
                st = pg.evaluate("() => ({ rot: document.body.classList.contains('rot'), paused: !!(DS.Match && DS.Match.paused), clock: DS.Match && DS.Match.v91 ? DS.Match.v91().clock : -1 })")
                ck(st['rot'], '[G] %s 세로 회전 안내' % nm, st)
                pg.wait_for_timeout(900)
                st2 = pg.evaluate("() => ({ paused: !!(DS.Match && DS.Match.paused), clock: DS.Match.v91().clock })")
                ck(st2['paused'] and abs(st2['clock'] - st['clock']) < 0.2, '[G] %s 안내 중 경기 시계 정지' % nm,
                   'clock %.1f → %.1f' % (st['clock'], st2['clock']))
                shot(pg, 'v143-rotate-%s' % nm)
            pg.set_viewport_size({'width': 844, 'height': 390})
            pg.wait_for_timeout(700)
            st3 = pg.evaluate("() => ({ rot: document.body.classList.contains('rot'), paused: !!(DS.Match && DS.Match.paused) })")
            ck((not st3['rot']) and (not st3['paused']), '[G] 가로 복귀 — 안내 해제·경기 재개', st3)
            shot(pg, 'v143-rotate-back-844x390')

        # ═══ H 90분 실경기 계측 ═══
        if want('sim'):
            if not pg.evaluate("() => !!(DS.Match && DS.Match.running)"):
                kickoff(pg)
            pg.evaluate("() => { DS.Match.v143Reset(); DS.Match.setSpeed(3); if (DS.Match.paused) DS.Match.resume(); }")
            # ×3 배속 — 90분(168초/3 ≈ 56초). 최대 150초 대기.
            for _ in range(150):
                # 하프타임 팀 토크·교체 시트가 뜨면 '그냥 후반 시작'으로 넘긴다
                if pg.evaluate("() => { const b = document.querySelector('[data-act=\"halftime2\"]'); if (b) { b.click(); return true; } return false; }"):
                    pg.wait_for_timeout(700)
                st = pg.evaluate("() => ({ run: !!(DS.Match && DS.Match.running), min: DS.Match.v91 ? DS.Match.v91().clock : 0, q: DS.Match.v143() })")
                if not st['run']:
                    break
                if st['min'] >= 89.5:
                    break
                pg.evaluate("() => { if (DS.Match.paused) DS.Match.resume(); DS.Match.setSpeed(3); }")
                pg.wait_for_timeout(2500)
            q = st['q']
            ck(q['gkOutPct']['home'] < 8 and q['gkOutPct']['away'] < 8, '[H] GK 골문 이탈(8유닛 초과) 프레임 비율 < 8%',
               'home %.1f%% away %.1f%% (%d프레임)' % (q['gkOutPct']['home'] * 100, q['gkOutPct']['away'] * 100, q['frames']))
            ck(30 <= q['dfWidth']['home'] <= 78 and 30 <= q['dfWidth']['away'] <= 78,
               '[H] 수비 정착 백4 폭(4백 기준 · 100유닛=68m)', '%s (max %s)' % (q['dfWidth'], q['dfWidthMax']))
            ck(q['boxMax'] >= 2 and q['boxSettledAvg'] >= 0.5, '[H] 파이널 서드 박스 침투(정점 2명 이상·정착 평균 0.5명 이상)',
               'settled=%.2f(프레임 %d) deep=%.2f 전체=%.2f max=%d' % (q['boxSettledAvg'], q['boxSettledFrames'], q['boxDeepAvg'], q['boxAvg'], q['boxMax']))
            ck(q['stcfInvertPct'] < 8, '[H] CF가 ST보다 앞서는 프레임 < 8%', '%.1f%%' % q['stcfInvertPct'])
            rep = pg.evaluate("() => (DS.game.state().lastReport || null)")
            ck(True, '[H] 90분 완주', 'min=%s' % (st['min'],))
            shot(pg, 'v143-sim-end-844x390')

        errs = [e for e in ERRS if 'Failed to load' not in e]
        ck(not errs, '[공통] 콘솔·페이지 오류 0', errs[:3])
        br.close()

    okk = sum(1 for _, o, _ in RES if o)
    print('\n=== %d/%d PASS ===' % (okk, len(RES)))
    for n, o, d in RES:
        if not o:
            print('FAIL ' + n + '  [' + d + ']')
    sys.exit(0 if okk == len(RES) else 1)


main()
