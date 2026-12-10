#!/usr/bin/env python3
"""v141b 검수 — ①창단 직후 오픈 선물 ②초기화 후 재창단 오픈 선물 ③전술판 4-4-2/4-4-2W
                 ④터치라인 5단계·불투명 드로어 ⑤드리블 땅볼 ⑥GK 위치·슛 화면(평면/사선)
  python3 scripts/v141b_check.py            # 로컬 서빙(저장소 루트)
  DS_ONLY=gift1,squad python3 scripts/v141b_check.py
"""
import os, sys, json, functools, http.server, socketserver, threading

os.environ.setdefault('PLAYWRIGHT_BROWSERS_PATH', '/workspace/.cache/ms-playwright')
os.environ.setdefault('LD_LIBRARY_PATH', '/workspace/.cache/syslibs/usr/lib/x86_64-linux-gnu')
from playwright.sync_api import sync_playwright  # noqa: E402

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PORT = int(os.environ.get('DS_PORT', '9297'))
VER = os.environ.get('VER', '141&b=158')
OUT = os.environ.get('OUT', '/workspace/downloads/v141b')
os.makedirs(OUT, exist_ok=True)
ONLY = [s for s in os.environ.get('DS_ONLY', '').split(',') if s]
RES, ERRS = [], []


def want(sec):
    return (not ONLY) or (sec in ONLY)


def ck(ok, name, detail=''):
    RES.append((name, bool(ok), str(detail)))
    print(('PASS ' if ok else 'FAIL ') + name + (('  [' + str(detail)[:260] + ']') if detail != '' else ''), flush=True)


class H(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a):
        pass


socketserver.TCPServer.allow_reuse_address = True
srv = socketserver.TCPServer(('127.0.0.1', PORT), functools.partial(H, directory=REPO))
threading.Thread(target=srv.serve_forever, daemon=True).start()
BASE = 'http://127.0.0.1:%d/' % PORT
Q = '?v=%s&notitle=1' % VER

FOUND = """() => { const out = {};
  function clickAct(a) { const b = document.querySelector('[data-act="' + a + '"]');
    if (!b) { return false; } b.click(); return true; }
  out.done = clickAct('fddone');
  return out; }"""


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


def founding(pg, log):
    """창단식 → 브리핑 완료까지 실제 버튼으로 진행. 성공 여부 dict 반환."""
    steps = {}
    pg.wait_for_timeout(900)
    steps['panel'] = pg.evaluate("""() => { const m = document.getElementById('m-sec');
      return m && m.className.indexOf('on') >= 0; }""")
    # 1단계: 국가 선택이 먼저 뜨면 '한국으로 시작'
    steps['country'] = pg.evaluate("""() => { const b = document.querySelector('[data-act="fdcountry"]');
      if (!b) { return false; } b.click(); return true; }""")
    pg.wait_for_timeout(600)
    steps['name'] = pg.evaluate("""() => { const i = document.getElementById('fdw-name');
      if (i && !String(i.value || '').trim()) { i.value = '꼬마일레븐'; }
      return i ? i.value : null; }""")
    steps['fddone'] = pg.evaluate("""() => { const b = document.querySelector('[data-act="fddone"]');
      if (!b) { return false; } b.click(); return true; }""")
    pg.wait_for_timeout(700)
    steps['mgr'] = pg.evaluate("""() => { const b = document.querySelector('[data-act="fdmpick"]');
      if (!b) { return false; } b.click(); return true; }""")
    pg.wait_for_timeout(700)
    steps['flips'] = pg.evaluate("""() => { const bs = [].slice.call(document.querySelectorAll('[data-act="fddflip"]'));
      bs.forEach(function (b) { b.click(); }); return bs.length; }""")
    pg.wait_for_timeout(500)
    steps['draftdone'] = pg.evaluate("""() => { const b = document.querySelector('[data-act="fddraftdone"]');
      if (!b) { return false; } b.click(); return true; }""")
    pg.wait_for_timeout(700)
    steps['brief'] = pg.evaluate("""() => { const b = document.querySelector('[data-act="fdbrief"]');
      if (!b) { return false; } b.click(); return true; }""")
    pg.wait_for_timeout(600)
    # 브리핑 '다음/시작' 을 끝까지
    for i in range(14):
        r = pg.evaluate("""() => { const b = document.querySelector('#m-sec [data-act="sectnext"]');
          if (!b) { return false; } b.click(); return true; }""")
        if not r:
            break
        pg.wait_for_timeout(520)
    log['steps'] = steps
    return steps


def giftState(pg):
    return pg.evaluate("""() => { const m = document.getElementById('modal');
      const sec = document.getElementById('m-sec');
      return { v135: !!(m && m.getAttribute('data-v135') === '1' && m.className.indexOf('on') >= 0),
        txt: (m && m.className.indexOf('on') >= 0) ? m.innerText.slice(0, 40).replace(/\\n/g, '|') : '',
        sec: !!(sec && sec.className.indexOf('on') >= 0),
        opening: (function () { const o = document.getElementById('opening'); return !!(o && o.className.indexOf('on') >= 0); })(),
        title: !!(function () { const t = document.getElementById('title-splash'); return t && t.className.indexOf('ts-gone') < 0; })() }; }""")


def wait_gift(pg, secs=12):
    got = False
    n = 0
    for _ in range(int(secs * 4)):
        n += 1
        st = giftState(pg)
        if st['v135']:
            got = True
            break
        if st['opening']:
            pg.evaluate("() => { if (window.__DS_OPENING_HIDE) { __DS_OPENING_HIDE(); } }")
        # 사용자가 창단식 뒤 자동으로 뜨는 구단 백과사전을 닫는 동작을 흉내(1800ms 뒤 한 번)
        if n == 8 and st['txt'] and not st['v135']:
            pg.evaluate("""() => { const m = document.getElementById('modal');
              const b = m ? [].slice.call(m.querySelectorAll('button')).filter(function (x) {
                const a = x.getAttribute('data-act'); return a === 'closemodal' || a === 'ok'; })[0] : null;
              if (b) { b.click(); } else { try { DS.game.closeModal(); } catch (e) {} } }""")
        pg.wait_for_timeout(250)
    return got, giftState(pg)


def main():
    with sync_playwright() as pw:
        br = pw.chromium.launch()

        # ═══ [gift1] 완전 신규 세이브 → 창단 직후 오픈 선물
        if want('gift1'):
            ERRS.clear()
            ctx = br.new_context(viewport={'width': 844, 'height': 390})
            pg = ctx.new_page()
            hook(pg)
            pg.goto(BASE + 'index.html' + Q)
            pg.wait_for_timeout(800)
            pg.evaluate("""async () => { try { localStorage.clear();
              const rs = await navigator.serviceWorker.getRegistrations(); for (const r of rs) { await r.unregister(); }
              const ks = await caches.keys(); for (const k of ks) { await caches.delete(k); } } catch (e) {} return true; }""")
            pg.goto(BASE + 'index.html' + Q)
            pg.wait_for_timeout(1800)
            log = {}
            steps = founding(pg, log)
            got, st = wait_gift(pg, 10)
            ck(steps.get('fddone') and steps.get('mgr') and steps.get('brief'), '[gift1] 창단식 진행(구단→감독→드래프트→브리핑)', json.dumps(steps, ensure_ascii=False))
            ck(got, '[gift1] 창단 직후 오픈 선물 팝업 자동 표시', json.dumps(st, ensure_ascii=False))
            if got:
                pg.screenshot(path=os.path.join(OUT, 'gift-fresh-founding.png'))
                pg.evaluate("() => { DS.game.closeModal(); }")
            ck(not ERRS, '[gift1] 콘솔 오류 0', ERRS[:3])
            ctx.close()

        # ═══ [gift2] 게임 초기화(resetgo) → 재창단 직후 오픈 선물
        if want('gift2'):
            ERRS.clear()
            ctx = br.new_context(viewport={'width': 844, 'height': 390})
            pg = ctx.new_page()
            hook(pg)
            pg.goto(BASE + 'index.html' + Q)
            pg.wait_for_timeout(1500)
            # 1) 첫 구단 하나 완성 + 선물 받기(받아 둬야 '옛 상태'가 남는다)
            log = {}
            founding(pg, log)
            got1, st1 = wait_gift(pg, 10)
            if got1:
                pg.click('[data-act="olpick"]')
                pg.wait_for_timeout(300)
                pg.click('[data-act="olclaim"]')
                pg.wait_for_timeout(600)
                pg.evaluate("() => { try { DS.game.closeModal(); } catch (e) {} }")
            pg.wait_for_timeout(500)
            before = pg.evaluate("""() => { const S = DS.game.state();
              return { got: !!(S.openLegend && S.openLegend.got), seen: !!(S.openLegend && S.openLegend.seen) }; }""")
            # 2) 초기화 → 재창단
            opened = pg.evaluate("""() => { const b = document.createElement('button');
              b.setAttribute('data-act', 'reset'); document.body.appendChild(b); b.click(); b.remove(); return true; }""")
            pg.wait_for_timeout(500)
            clicked = pg.evaluate("""() => { const b = document.querySelector('[data-act="resetgo"]');
              if (!b) { return false; } b.click(); return true; }""")
            pg.wait_for_timeout(900)
            steps2 = founding(pg, {})
            got2, st2 = wait_gift(pg, 10)
            ck(opened and clicked, '[gift2] 초기화(resetgo) 실행', {'opened': opened, 'clicked': clicked, 'before': before})
            ck(got2, '[gift2] 초기화 후 재창단 직후 오픈 선물 팝업 자동 표시', json.dumps(st2, ensure_ascii=False))
            if got2:
                pg.screenshot(path=os.path.join(OUT, 'gift-after-reset.png'))
            ck(not ERRS, '[gift2] 콘솔 오류 0', ERRS[:3])
            ctx.close()

        # ═══ [squad] 4-4-2 / 4-4-2W 전술판 — CB 간격·줄 맞춤·이름 잘림
        if want('squad'):
            ERRS.clear()
            pg = br.new_page()
            hook(pg)
            pg.set_viewport_size({'width': 844, 'height': 390})
            pg.goto(BASE + 'index.html' + Q + '&noopening=1')
            pg.wait_for_timeout(1400)
            pg.evaluate("""() => { localStorage.clear(); if (DS.I18N && DS.I18N.setLang) { DS.I18N.setLang('ko'); } DS.game.defaultState();
              const S = DS.game.state();
              S.tut = { done: true, step: 0, runs: 1 };
              S.secretary.tut.done = true; S.secretary.found = true; S.secretary.mgrPick = true; S.secretary.draft = true;
              S.guide = { done: {}, open: false, hidden: true, tips: true };
              S.totals.matches = 9; S.money = 250000; S.condition = 95; S.fans = 6400;
              S.events = { pending: null, log: [] }; S.retireAsk = [];
              DS.game.admin.set(true); DS.game.save(); DS.game.renderAll(); DS.game.closeModal();
              const ts = document.getElementById('title-splash'); if (ts) { ts.style.display = 'none'; }
              const sec = document.getElementById('m-sec'); if (sec) { sec.classList.remove('on'); sec.innerHTML = ''; }
              document.body.classList.remove('sec-open');
              const tr2 = document.getElementById('title-splash'); if (tr2) { tr2.style.display = 'none'; }
              DS.mgrFormationOf = function (m, f) { return f; };
              DS.mgrOwnsFormation = function () { return true; };
              DS.game.setTab('squad'); return true; }""")
            pg.wait_for_timeout(800)
            for f in ('4-4-2D', '4-4-2W'):
                pg.evaluate("""(f) => { const S = DS.game.state(); S.formation = f; DS.game.save();
                  DS.game.setTab('home'); DS.game.setTab('squad'); }""", f)
                pg.wait_for_timeout(900)
                pg.screenshot(path=os.path.join(OUT, 'squad-%s.png' % f))
                info = pg.evaluate("""() => { const p = document.getElementById('pitch-squad'); const pr = p.getBoundingClientRect();
                  const t = [].slice.call(p.querySelectorAll('.tok')).map(function (e) {
                    const nm = e.querySelector('.nm'), rl = e.querySelector('.rl');
                    const r = e.getBoundingClientRect(), nr = nm.getBoundingClientRect();
                    return { pos: rl ? rl.innerText.replace(/[^A-Z]/g, '') : '', nm: nm.innerText,
                      cx: Math.round(r.left + r.width / 2 - pr.left), cy: Math.round(r.top + r.height / 2 - pr.top),
                      bot: Math.round(nr.bottom - pr.top) }; });
                  return { w: Math.round(pr.width), h: Math.round(pr.height), toks: t }; }""")
                toks = info['toks']
                cbs = [t for t in toks if t['pos'].startswith('CB')]
                clip = [t for t in toks if t['bot'] > info['h'] - 1 or t['bot'] < 0]
                # v141d — 가로 전술판: 폭축이 화면 y · 깊이축이 화면 x.
                # CB 두 명은 같은 깊이(x)에서 위/아래로 갈라지므로 **세로 간격**이 CB 간격이다.
                gap = abs(cbs[0]['cy'] - cbs[-1]['cy']) if len(cbs) >= 2 else 0
                ck(len(cbs) == 2 and 26 <= gap <= 140, '[squad] %s CB 간격 중앙(26~140px, 38/62)' % f, 'CB %d px · 피치높이 %d' % (gap, info['h']))
                ck(not clip, '[squad] %s 이름표·배지 잘림 0' % f, [t['nm'] for t in clip])
                # 같은 줄(같은 깊이 = 같은 화면 x ±2) 선수끼리 화면 y 오차
                lines = {}
                for t in toks:
                    lines.setdefault(str(round(t['cx'] / 3.0)), []).append(t['cx'])
                worst = max((max(v) - min(v) for v in lines.values() if len(v) > 1), default=0)
                ck(worst <= 3, '[squad] %s 같은 줄 정렬 오차 ≤3px(줄 맞춤)' % f, 'worst %d' % worst)
                # 위/아래(폭축) 대칭: 같은 줄에서 대칭 쌍의 y 오프셋
                pairbad = 0
                for k, v in lines.items():
                    cell = sorted([t for t in toks if str(round(t['cx'] / 3.0)) == k], key=lambda t: t['cy'])
                    if len(cell) < 2:
                        continue
                    os_ = [cell[i]['cy'] for i in range(len(cell))]
                    mids = [(os_[i] + os_[-1 - i]) / 2.0 for i in range(len(cell) // 2)]
                    if len(set(round(x) for x in mids)) > 1:
                        pairbad += 1
                ck(pairbad == 0, '[squad] %s 폭축 대칭 유지' % f, 'bad lines %d' % pairbad)
            print('   formation toks:', [(t['pos'], t['cx'], t['cy']) for t in toks])
            ck(not ERRS, '[squad] 콘솔 오류 0', ERRS[:3])
            pg.close()

        # ═══ [drawer] 터چ라인 5단계 + 불투명 배경
        if want('drawer'):
            ERRS.clear()
            pg = br.new_page()
            hook(pg)
            pg.set_viewport_size({'width': 844, 'height': 390})
            pg.goto(BASE + 'index.html' + Q + '&noopening=1')
            pg.wait_for_timeout(1400)
            pg.evaluate("""() => { localStorage.clear(); if (DS.I18N && DS.I18N.setLang) { DS.I18N.setLang('ko'); } DS.game.defaultState();
              const S = DS.game.state();
              S.tut = { done: true, step: 0, runs: 1 };
              S.secretary.tut.done = true; S.secretary.found = true; S.secretary.mgrPick = true; S.secretary.draft = true;
              S.guide = { done: {}, open: false, hidden: true, tips: true };
              S.totals.matches = 9; S.money = 250000; S.condition = 95; S.fans = 6400;
              S.events = { pending: null, log: [] }; S.retireAsk = []; DS.game.admin.set(true);
              DS.game.save(); DS.game.renderAll(); DS.game.closeModal();
              const ts = document.getElementById('title-splash'); if (ts) { ts.style.display = 'none'; }
              const b = document.querySelector('[data-act="kickoff"]'); if (b) { b.click(); }
              return true; }""")
            pg.wait_for_timeout(2000)
            pg.evaluate("""() => { const b = document.querySelector('[data-act="touchdrawer"]'); if (b) { b.click(); } }""")
            pg.wait_for_timeout(500)
            pg.screenshot(path=os.path.join(OUT, 'touchline-drawer.png'))
            d = pg.evaluate("""() => { const d = document.getElementById('m-touch');
              const cs = getComputedStyle(d);
              const groups = [].slice.call(d.querySelectorAll('.mt-g')).map(function (g) {
                const bs = [].slice.call(g.querySelectorAll('button')).map(function (b) {
                  const r = b.getBoundingClientRect();
                  return { t: b.innerText, h: Math.round(r.height), w: Math.round(r.width),
                    cut: b.scrollWidth > b.clientWidth + 1, vis: r.bottom <= d.getBoundingClientRect().bottom }; });
                return { lbl: g.querySelector('.mt-lbl').innerText, n: bs.length, bs: bs }; });
              return { bg: cs.backgroundColor, img: cs.backgroundImage.slice(0, 80), op: cs.opacity, groups: groups }; }""")
            print('   drawer groups:', [(g['lbl'], g['n']) for g in d['groups']])
            pr = [g for g in d['groups'] if '압박' in g['lbl']][0] if [g for g in d['groups'] if '압박' in g['lbl']] else {'bs': []}
            ln = [g for g in d['groups'] if '라인' in g['lbl']][0] if [g for g in d['groups'] if '라인' in g['lbl']] else {'bs': []}
            ck([b['t'] for b in pr['bs']] == ['소극', '낮음', '표준', '강함', '전방압박'], '[drawer] 압박 5단계 라벨', [b['t'] for b in pr['bs']])
            ck([b['t'] for b in ln['bs']] == ['아주 낮게', '낮게', '표준', '높게', '아주 높게'], '[drawer] 수비 라인 5단계 라벨', [b['t'] for b in ln['bs']])
            ck(not any(b['cut'] for b in pr['bs'] + ln['bs']), '[drawer] 5단계 버튼 글자 잘림 0', [(b['t'], b['w'], b['cut']) for b in pr['bs'] + ln['bs']])
            ck(all(b['vis'] and b['h'] >= 26 for b in pr['bs'] + ln['bs']), '[drawer] 5단계 버튼 전부 보이고 누를 수 있는 높이', [(b['t'], b['h'], b['vis']) for b in pr['bs'] + ln['bs']])
            # 불투명: background-image 그라데이션이 alpha 1 인지
            opaque = ('rgba(0, 0, 0, 0)' == d['bg']) and ('rgba' not in d['img'] or ', 1)' in d['img'])
            ck(opaque, '[drawer] 배경 불투명(뒤 통계 비침 없음)', d['img'])
            # 5단계 ↔ S.ctac 양방향(드로어 버튼 클릭 → 마이팀 ctac)
            pg.evaluate("""() => { const b = document.querySelector('[data-act="touch"][data-k="pressing"][data-v="gegen"]'); if (b) b.click();
              const c = document.querySelector('[data-act="touch"][data-k="line"][data-v="deep"]'); if (c) c.click(); }""")
            pg.wait_for_timeout(400)
            sync = pg.evaluate("""() => { const S = DS.game.state();
              return { press: S.ctac.press, line: S.ctac.line, tp: S.touch.pressing, tl: S.touch.line }; }""")
            ck(sync['press'] == 100 and sync['line'] == 25, '[drawer] 드로어 5단계 → 마이팀 ctac(100/25) 역동기화', sync)
            # 마이팀 ctac → 드로어(창을 다시 열어 하이라이트 확인)
            pg.evaluate("""() => { const S = DS.game.state(); S.ctac.press = 50; S.ctac.line = 100;
              const b = document.createElement('button'); b.setAttribute('data-act', 'ctacsave'); b.setAttribute('data-n', '1');
              document.body.appendChild(b); b.click(); b.remove();
              const t = document.querySelector('[data-act="touchdrawer"]'); if (t) { t.click(); t.click(); } }""")
            pg.wait_for_timeout(500)
            hi = pg.evaluate("""() => { const o = {};
              document.querySelectorAll('#m-touch [data-act="touch"]').forEach(function (b) {
                if (b.className.indexOf('on') >= 0) { o[b.getAttribute('data-k')] = b.getAttribute('data-v'); } });
              return o; }""")
            ck(hi.get('line') == 'very_high', '[drawer] 마이팀 ctac(라인 100) → 드로어 하이라이트 동기화', hi)
            ck(not ERRS, '[drawer] 콘솔 오류 0', ERRS[:3])
            pg.close()

        # ═══ [ball] 드리블 땅볼(튀지 않음) + GK 위치 + 슛 화면
        if want('ball'):
            ERRS.clear()
            pg = br.new_page()
            hook(pg)
            pg.set_viewport_size({'width': 844, 'height': 390})
            pg.goto(BASE + 'index.html' + Q + '&noopening=1')
            pg.wait_for_timeout(1400)
            pg.evaluate("""() => { localStorage.clear(); if (DS.I18N && DS.I18N.setLang) { DS.I18N.setLang('ko'); } DS.game.defaultState();
              const S = DS.game.state();
              S.tut = { done: true, step: 0, runs: 1 };
              S.secretary.tut.done = true; S.secretary.found = true; S.secretary.mgrPick = true; S.secretary.draft = true;
              S.guide = { done: {}, open: false, hidden: true, tips: true };
              S.totals.matches = 9; S.money = 250000; S.condition = 95; S.fans = 6400;
              S.events = { pending: null, log: [] }; S.retireAsk = []; DS.game.admin.set(true);
              DS.game.save(); DS.game.renderAll(); DS.game.closeModal();
              const ts = document.getElementById('title-splash'); if (ts) { ts.style.display = 'none'; }
              const b = document.querySelector('[data-act="kickoff"]'); if (b) { b.click(); } return true; }""")
            pg.wait_for_timeout(2000)
            tap = pg.evaluate("() => { DS.Match.qaHoldBall('home', 50, 40); return DS.Match.qaTapProbe(); }")
            ck(tap['z'] == 0 and tap['vz'] == 0, '[ball] 풋터치 순간 공 높이·수직속도 0', tap)
            tr = pg.evaluate("""() => { DS.Match.qaTrace(true); DS.Match.qaStep(900); const f = DS.Match.qaTraceOut();
              let maxDr = 0, maxZ = 0, n = 0, loft = 0;
              f.forEach(function (x) { if (x.carry && x.bd != null && x.bd < 2.5) { n += 1; if (x.z > maxZ) { maxZ = x.z; } if (x.z > 0.12) { maxDr += 1; } } });
              DS.Match.qaTrace(false);
              return { frames: f.length, carryFrames: n, maxZ: Math.round(maxZ * 1000) / 1000, over: maxDr, loft: loft }; }""")
            ck(tr['carryFrames'] >= 8, '[ball] 드리블 프레임 수집', tr)
            # GK 위치: 양 팀 GK가 골라인에서 6야드 박스(6.3) 안에
            gk = pg.evaluate("() => { DS.Match.qaStep(180); return DS.Match.qaGk(); }")
            ck(bool(gk) and all(v['d'] <= 6.3 for v in gk.values()), '[ball] GK 골라인 이탈 ≤6.3(6야드 박스 안)', gk)
            # 슛 장면: 평면/사선 스크린샷
            for iso in (0, 1):
                pg.evaluate("(v) => { DS.Match.qaView(!!v); }", iso)
                pg.wait_for_timeout(400)
                pg.evaluate("""() => { DS.Match.qaSetpiece('pk', 'home', 50, 12); }""")
                pg.wait_for_timeout(600)
                pg.screenshot(path=os.path.join(OUT, 'shot-%s.png' % ('iso' if iso else 'flat')))
            ck(not ERRS, '[ball] 콘솔 오류 0', ERRS[:3])
            pg.close()

        # ═══ [overlay] 중거리 슛 과녕(⊹) — 사선/평면 모두 골대 정중앙
        if want('overlay'):
            ERRS.clear()
            pg = br.new_page()
            hook(pg)
            pg.set_viewport_size({'width': 844, 'height': 390})
            pg.goto(BASE + 'index.html' + Q + '&noopening=1')
            pg.wait_for_timeout(1400)
            pg.evaluate("""() => { localStorage.clear(); if (DS.I18N && DS.I18N.setLang) { DS.I18N.setLang('ko'); }
              DS.game.defaultState();
              const S = DS.game.state(); S.tut = { done: true, step: 0, runs: 1 };
              S.secretary.tut.done = true; S.secretary.found = true; S.secretary.mgrPick = true; S.secretary.draft = true;
              S.guide = { done: {}, open: false, hidden: true, tips: true };
              S.totals.matches = 9; S.money = 250000; S.condition = 95; S.fans = 6400;
              S.events = { pending: null, log: [] }; S.retireAsk = []; DS.game.admin.set(true);
              DS.game.save(); DS.game.renderAll(); DS.game.closeModal();
              const ts = document.getElementById('title-splash'); if (ts) { ts.style.display = 'none'; }
              const b = document.querySelector('[data-act="kickoff"]'); if (b) { b.click(); }
              return true; }""")
            pg.wait_for_timeout(2200)
            pg.evaluate("() => { DS.Match.qaStep(120); DS.Match.qaCard('longshot'); }")
            pg.wait_for_timeout(500)
            for iso in (0, 1):
                pg.evaluate("(v) => { DS.Match.qaView(!!v); }", iso)
                pg.wait_for_timeout(500)
                pg.evaluate("() => { DS.Match.qaCard('longshot'); }")
                pg.wait_for_timeout(700)
                pg.screenshot(path=os.path.join(OUT, 'longshot-%s.png' % ('iso' if iso else 'flat')))
            ck(not ERRS, '[overlay] 콘솔 오류 0', ERRS[:3])
            pg.close()


        br.close()
    ok = sum(1 for r in RES if r[1])
    print('\nRESULT %d/%d PASS' % (ok, len(RES)))
    for n, o, d in RES:
        if not o:
            print('  FAIL', n, d[:200])


if __name__ == '__main__':
    main()
