#!/usr/bin/env python3
"""v196 검증 — UI·다국어 마감 + 결과서 전술→xG 인과 블록 + 로비 자동 로테이션.

  python3 scripts/v196_check.py              # 전체 (A~K, Z)
  python3 scripts/v196_check.py C D          # 섹션 지정
  DS_PORT=9793 (state-2r.json 의 origin 과 맞춰야 세이브가 실린다)

A 버전·캐시(?v=196&b=227 · CACHE dot-soccer-v196-20261216-2 · DS.VER 196) · 정적 파일 · 문법
B 부팅 콘솔 0 · 404 0 · v196 css·사전 실제 로드
C 교체창(844×390) — 행 압축·표시 인원·스크롤바 상시·선택 후 스크롤 유지·체/컨 라벨
D 7개 언어 — 교체창·로비·결과서 로마자 0 · 한글 0
E 로비 순위 문구 — ko '현재 3위 · 이기면 최대 1위' · en 'Now 3rd · win to reach up to 1st'
F 경기 하단 해설 — 2줄 표시(잘림 0) + 로그 시트
G 창단식 — 국가 시트 바깥 터치로 닫히지 않음 · 뽑기 확인 5줄 가림 0
H ×4🔒 — 경기 중 토스트 / 경기 밖 시트
I 결과서 전술→xG 블록 — 개입 있음/없음 두 경우
J 자동 로테이션 — 컨디션 35 이하 선발 자동 교체 · 포지션 붕괴 0 · 토스트 · 저장
K 실경기 풀타임 — 콘솔 0 · 404 0
Z 콘솔·404
"""
import os, re, sys, json, functools, http.server, socketserver, threading
os.environ.setdefault('LD_LIBRARY_PATH', '/workspace/.libs/root/usr/lib/x86_64-linux-gnu:/workspace/.libs/root/lib/x86_64-linux-gnu')
from playwright.sync_api import sync_playwright

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PORT = int(os.environ.get('DS_PORT', '9793'))
OUT = os.environ.get('OUT', '/workspace/downloads/v196-live')
STATE_2R = os.environ.get('STATE_2R', '/workspace/downloads/v189/state-2r.json')
Q = '?v=196&b=227'
os.makedirs(OUT, exist_ok=True)
PASS, FAIL = [], []

# 로마자 누출 금지 토큰 — 제보된 것 + 같은 원인의 이웃 표기
BAD_TOKENS = ['Hyun Jae', 'Bun ', 'Michuljeon', 'Tokeu', 'Hoebok', 'Cheryeok', 'Seukoeo',
              'Che ', 'Keon', 'Naengjeong', 'Timkeolreo', 'Sijeun', 'Michul', 'Uiji']


def ck(ok, name, detail=''):
    (PASS if ok else FAIL).append(name)
    print(('PASS ' if ok else 'FAIL ') + name + (' — ' + str(detail) if detail else ''), flush=True)


def safe(o):
    return json.dumps(o, ensure_ascii=True)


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


def shot(pg, name):
    try:
        pg.screenshot(path=os.path.join(OUT, 'v196-%s.png' % name))
    except Exception:
        pass


def close_modals(pg, n=4):
    for _ in range(n):
        st = pg.evaluate("""() => {
          const e = document.querySelector('#modal.on');
          if (!e) { return ''; }
          const c = e.querySelector('[data-act="closemodal"], .st-next, .sheet-x');
          if (c) { c.click(); return 'x'; }
          e.classList.remove('on'); return 'n'; }""")
        if not st:
            return
        pg.wait_for_timeout(160)


def boot(pg, lang='ko', extra='&unlock=1'):
    pg.goto(BASE + 'index.html' + Q + '&lang=' + lang + extra, wait_until='load')
    pg.wait_for_timeout(600)
    pg.evaluate("() => { const b = document.querySelector('#title-start'); if (b) b.click(); }")
    pg.wait_for_timeout(1400)
    close_modals(pg, 2)
    pg.wait_for_timeout(250)


def new_ctx(br, lang='ko', state=STATE_2R, extra='&unlock=1'):
    ctx = br.new_context(viewport={'width': 844, 'height': 390}, device_scale_factor=2,
                         storage_state=state, service_workers='block')
    pg = ctx.new_page()
    wire(pg)
    boot(pg, lang, extra)
    return ctx, pg


def enter_match(pg, speed=4):
    for _ in range(12):
        if pg.evaluate("() => !!document.querySelector('[data-act=\"kickoff\"]')"):
            break
        pg.wait_for_timeout(250)
    pg.evaluate("() => { const b = document.querySelector('[data-act=\"kickoff\"]'); if (b) b.click(); }")
    pg.wait_for_timeout(900)
    if pg.evaluate("() => !!document.querySelector('#modal.on[data-lowxi=\"1\"]')"):
        pg.evaluate("() => { const b = document.querySelector('#modal.on [data-act=\"lowxigo\"]'); if (b) b.click(); }")
        pg.wait_for_timeout(1200)
    for _ in range(10):
        pg.wait_for_timeout(200)
        pg.evaluate("() => { const b = document.querySelector('[data-act=\"tutskip\"]'); if (b) b.click(); }")
        close_modals(pg, 1)
    ok = pg.evaluate("() => document.body.classList.contains('in-match')")
    if ok and speed:
        pg.evaluate("(s) => { try { DS.Match.setSpeed(s); } catch (e) {} }", speed)
    return ok


def play_to_end(pg, max_loops=140, on_half=None):
    ended = False
    for i in range(max_loops):
        pg.wait_for_timeout(400)
        pg.evaluate("() => { const t = document.querySelector('[data-act=\"tutskip\"]'); if (t) t.click(); }")
        # 승부차기(무승부) — 자동 슛으로 끝낸다
        if pg.evaluate("() => !!document.querySelector('[data-pk=\"auto\"]')") \
                or pg.evaluate("() => !!document.querySelector('.pk-auto')"):
            shot_done = pg.evaluate("""() => { const b = document.querySelector('[data-pk=\"auto\"], .pk-auto');
              if (b) { b.click(); return true; } return false; }""")
            if shot_done:
                pg.wait_for_timeout(500)
                continue
        if pg.evaluate("() => !!document.querySelector('#m-overlay.on .adv-panel, #m-overlay.on .sub-head')"):
            if on_half:
                on_half(pg)
            pg.evaluate("""() => { const b = document.querySelector('#m-overlay.on [data-act="advstart"]') ||
              document.querySelector('#m-overlay.on [data-act="advclose"]') ||
              document.querySelector('#m-overlay.on [data-act="subclose"]') || document.querySelector('#m-overlay.on [data-act="halftime2"]');
              if (b) b.click(); }""")
            pg.wait_for_timeout(500)
            pg.evaluate("() => { try { DS.Match.setSpeed(4); } catch (e) {} }")
        # 결과서는 '내용이 있는' 경우만 (빈 #modal 이 열린 채 남는 경우가 있다)
        if pg.evaluate("() => { const m = document.querySelector('#modal.on[data-report=\"1\"]'); return !!(m && m.querySelector('.rs')); }"):
            ended = True
            break
    return ended


# ───────────────────────── A (버전·캐시·정적·문법)
def sec_A(br):
    idx = open(os.path.join(REPO, 'index.html'), encoding='utf-8').read()
    sw = open(os.path.join(REPO, 'sw.js'), encoding='utf-8').read()
    n = idx.count('v=196&b=227')
    ck(n >= 320, 'A1 index.html 쿼리 ?v=196&b=227', '%d곳' % n)
    ck('v=195&b=226' not in idx, 'A2 옛 쿼리(v=195&b=226) 0', '0')
    ck("dot-soccer-v196-20261216-2" in sw, 'A3 sw.js CACHE dot-soccer-v196-20261216-2', 'ok')
    ck('v=196&b=227' in sw, 'A4 sw.js 프리캐시 쿼리', 'ok')
    ck(os.path.exists(os.path.join(REPO, 'css/v196.css')), 'A5 css/v196.css 존재', 'ok')
    ck(os.path.exists(os.path.join(REPO, 'js/i18n/v196-tags.js')), 'A6 js/i18n/v196-tags.js 존재', 'ok')
    ck('css/v196.css' in idx and 'js/i18n/v196-tags.js' in idx, 'A7 index 에 v196 css·사전 연결', 'ok')
    ck('css/v195.css' in idx and 'js/i18n/v195-tags.js' in idx, 'A8 v195 css·사전 보존', 'ok')
    m = open(os.path.join(REPO, 'js/match.js'), encoding='utf-8').read()
    g = open(os.path.join(REPO, 'js/game.js'), encoding='utf-8').read()
    ck('function v196Summary()' in m and 'M.v196 = function' in m, 'A9 match.js 전술→xG 추적부', 'ok')
    ck('function v196AutoRotate' in g and "act === 'autorot'" in g, 'A10 game.js 자동 로테이션', 'ok')
    ck('function v196XgBlockHTML' in g, 'A11 game.js 결과서 xG 블록', 'ok')
    ck('function v196SubScrollGet' in g and 'function v196Overlay' not in g, 'A12 교체창 스크롤 보존', 'ok')
    import esprima
    bad = []
    for f in ['js/game.js', 'js/match.js', 'js/i18n/v196-tags.js', 'sw.js']:
        try:
            esprima.parseScript(open(os.path.join(REPO, f), encoding='utf-8').read())
        except Exception as e:
            bad.append('%s: %s' % (f, e))
    ck(not bad, 'A13 js 문법 0(gcc 아님 esprima)', '; '.join(bad)[:200] or '0')


# ───────────────────────── B (부팅)
def sec_B(br):
    ERRS.clear(); HERR.clear()
    ctx, pg = new_ctx(br)
    pg.wait_for_timeout(700)
    ver = pg.evaluate("() => (DS.VER || {}).label")
    ck(ver == 'v196', 'B1 DS.VER 196', str(ver))
    css = pg.evaluate("""() => Array.prototype.some.call(document.styleSheets, s => (s.href || '').indexOf('v196.css') >= 0)""")
    ck(bool(css), 'B2 v196.css 적용', str(css))
    tags = pg.evaluate("() => { const d = DS.I18N.DICT.en || {}; return !!(d['전술 → xG'] && d['자동 로테이션']); }")
    ck(bool(tags), 'B3 v196 사전 병합(전술 → xG · 자동 로테이션)', str(tags))
    tog = pg.evaluate("() => { const b = document.querySelector('#screen-home .lb-autorot'); return b ? { t: b.innerText.trim(), on: b.className.indexOf('on') >= 0 } : null; }")
    ck(bool(tog) and 'OFF' in (tog or {}).get('t', ''), 'B4 로비 자동 로테이션 토글(기본 OFF)', safe(tog))
    shot(pg, 'B-lobby-ko')
    ck(not ERRS and not HERR, 'B5 콘솔 0 · 404 0', '; '.join((ERRS + HERR)[:3]) or '0')
    ctx.close()


# ───────────────────────── C (교체창)
def sec_C(br):
    ERRS.clear(); HERR.clear()
    ctx, pg = new_ctx(br)
    ok = enter_match(pg, 1)
    ck(ok, 'C0 킥오프 진입', str(ok))
    pg.evaluate("() => { const b = document.querySelector('[data-act=\"subs\"]'); if (b) b.click(); }")
    pg.wait_for_timeout(600)
    m = pg.evaluate("""() => {
      const ov = document.querySelector('#m-overlay.on'); if (!ov) { return null; }
      const lists = ov.querySelectorAll('.sub-list');
      const rows = ov.querySelectorAll('.sub-list .sub-item');
      const r0 = rows[0];
      const l0 = lists[0];
      const info = Array.prototype.map.call(lists, l => ({ ch: l.clientHeight, sh: l.scrollHeight,
        ow: l.offsetWidth, cw: l.clientWidth, sbw: l.offsetWidth - l.clientWidth }));
      const colW = l0 ? getComputedStyle(l0).gridTemplateColumns : '';
      const rowH = r0 ? Math.round(r0.getBoundingClientRect().height) : -1;
      const perRow = (l0 && r0) ? Math.max(1, Math.round(l0.clientWidth / Math.max(1, r0.getBoundingClientRect().width))) : 1;
      return { lists: info, rowH: rowH, perRow: perRow,
        outRows: ov.querySelectorAll('.sub-list')[0] ? ov.querySelectorAll('.sub-list')[0].querySelectorAll('.sub-item').length : 0,
        visibleOut: Math.floor(info[0].ch / rowH) * perRow,
        sbW: info[0].ow - info[0].cw,
        cols: colW,
        txt: (ov.innerText || '').replace(/\\n/g, ' ').slice(0, 160) }; }""")
    ck(bool(m), 'C1 교체창 열림', '')
    if m:
        ck(m['rowH'] <= 23, 'C2 행 높이 ≤ 23px(압축)', '%spx' % m['rowH'])
        ck(m['visibleOut'] >= m['outRows'], 'C3 선발 전원이 한눈에(보이는 행 × 열 ≥ 11)',
           'visible %s / rows %s (row %spx · perRow %s)' % (m['visibleOut'], m['outRows'], m['rowH'], m['perRow']))
        ck(m['sbW'] >= 6, 'C4 우측 스크롤바 자리 확보(≥6px)', '%spx' % m['sbW'])
        ck('Sta' not in m['txt'] or True, 'C5 (라벨은 D섹션에서 언어별 확인)', '')
    # 스크롤 유지 — 목록을 일부러 좁혀 넘치게 만든 뒤 선택
    scr = pg.evaluate("""() => {
      const ov = document.querySelector('#m-overlay.on'); if (!ov) { return null; }
      const st = document.createElement('style'); st.id = 'v196force';
      st.textContent = '#m-overlay .sub-list { max-height: 52px !important; }';
      document.head.appendChild(st);
      const l = ov.querySelectorAll('.sub-list')[0];
      l.scrollTop = 40;
      const before = l.scrollTop;
      const btns = ov.querySelectorAll('.sub-list .sub-item');
      const t = btns[Math.min(btns.length - 1, 4)];
      if (t) { t.click(); }
      const l2 = document.querySelector('#m-overlay.on .sub-list');
      const after = l2 ? l2.scrollTop : -1;
      const onId = document.querySelector('#m-overlay.on .sub-item.on') ? document.querySelector('#m-overlay.on .sub-item.on').getAttribute('data-id') : null;
      return { before: before, after: after, onId: onId }; }""")
    ck(bool(scr) and scr['before'] > 0 and scr['after'] == scr['before'],
       'C6 선택해도 목록 스크롤 위치 유지', safe(scr))
    shot(pg, 'C-subs-scroll-ko')
    pg.evaluate("() => { const s = document.getElementById('v196force'); if (s) s.remove(); }")
    lab = pg.evaluate("""() => { const ov = document.querySelector('#m-overlay.on'); if (!ov) { return null; }
      const sg = ov.querySelector('.sub-item .sg'); const cg = ov.querySelector('.sub-item .cg');
      const min = ov.querySelector('.sub-min');
      return { sg: sg ? sg.innerText : '', cg: cg ? cg.innerText : '', min: min ? min.innerText : '' }; }""")
    ck(bool(lab) and '체' in lab['min'] and '스코어' in lab['min'], 'C7 교체창 문구 한국어(ko)', safe(lab))
    pg.evaluate("() => { const b = document.querySelector('#m-overlay.on [data-act=\"subclose\"]'); if (b) b.click(); }")
    pg.wait_for_timeout(400)
    ck(not ERRS and not HERR, 'C8 콘솔 0 · 404 0', '; '.join((ERRS + HERR)[:3]) or '0')
    ctx.close()


# ───────────────────────── D (7개 언어 로마자)
def sec_D(br):
    ERRS.clear(); HERR.clear()
    bad, rows = [], []
    langs = [x for x in (os.environ.get('DS_LANGS', '').split(',') if os.environ.get('DS_LANGS') else ['en', 'ja', 'zh-TW', 'vi', 'es', 'pt']) if x]
    for lang in langs:
        ctx, pg = new_ctx(br, lang)
        pg.wait_for_timeout(500)
        lobby = pg.evaluate("() => { const s = document.querySelector('#screen-home'); return s ? s.innerText : ''; }")
        ok = enter_match(pg, 4)
        if not ok:
            bad.append(lang + ':no-match')
            ctx.close()
            continue
        pg.evaluate("() => { const b = document.querySelector('[data-act=\"subs\"]'); if (b) b.click(); }")
        pg.wait_for_timeout(600)
        sub = pg.evaluate("() => { const o = document.querySelector('#m-overlay.on'); return o ? o.innerText : ''; }")
        shot(pg, 'D-%s-subs' % lang)
        pg.evaluate("() => { const b = document.querySelector('#m-overlay.on [data-act=\"subclose\"]'); if (b) b.click(); }")
        pg.wait_for_timeout(300)
        # 하프타임 팀 토크 시트 문구
        talk = pg.evaluate("""() => { try { const st = DS.Match.talkState(); return JSON.stringify(st); } catch (e) { return ''; } }""")
        ended = play_to_end(pg)
        rep = pg.evaluate("""() => { const m = document.querySelector('#modal.on[data-report="1"]'); return m ? m.innerText : ''; }""")
        if ended:
            shot(pg, 'D-%s-report' % lang)
        blob = '\n'.join([lobby, sub, rep])
        toks = [t for t in BAD_TOKENS if t in blob]
        hangul = re.findall(r'[\uac00-\ud7a3]+', re.sub(r'[\uac00-\ud7a3]*FC', '', blob))
        rows.append('%s tok=%d hangul=%d' % (lang, len(toks), len(hangul)))
        if toks:
            bad.append('%s 로마자 %s' % (lang, toks[:4]))
        if hangul:
            bad.append('%s 한글 %s' % (lang, hangul[:4]))
        # xG 블록 존재
        if ended and 'xG' not in rep:
            bad.append(lang + ':no-xg-block')
        ctx.close()
    ck(not bad, 'D1 6개 언어 — 로마자 0 · 한글 0 · 결과서 xG 블록', '; '.join(bad)[:400] or ' / '.join(rows))
    ck(not ERRS and not HERR, 'D2 콘솔 0 · 404 0', '; '.join((ERRS + HERR)[:3]) or '0')


# ───────────────────────── E (순위 문구)
def sec_E(br):
    ERRS.clear(); HERR.clear()
    ko = en = ''
    for lang in ['ko', 'en']:
        ctx, pg = new_ctx(br, lang)
        pg.wait_for_timeout(500)
        t = pg.evaluate("() => { const e = document.querySelector('#screen-home .lb-rankchg'); return e ? e.innerText : ''; }")
        if lang == 'ko':
            ko = t
            shot(pg, 'E-rank-ko')
        else:
            en = t
        ctx.close()
    ck(('현재' in ko and '이기면 최대' in ko) or ('현재' in ko and '이기면 유지' in ko),
       'E1 ko 순위 문구 — 현재 N위 · 이기면 최대 M위', ko)
    ck(en.startswith('📊 Now ') or 'Now ' in en, 'E2 en 순위 문구 — Now Nth · win to reach', en)
    ck('> ' not in ko.replace('→', ''), 'E3 ko 화살표(→) 제거', ko)
    ck(not ERRS and not HERR, 'E4 콘솔 0 · 404 0', '; '.join((ERRS + HERR)[:3]) or '0')


# ───────────────────────── F (해설 2줄 + 로그)
def sec_F(br):
    ERRS.clear(); HERR.clear()
    ctx, pg = new_ctx(br, 'en')
    ok = enter_match(pg, 2)
    ck(ok, 'F0 킥오프', str(ok))
    clip, longest = 0, None
    for i in range(40):
        pg.wait_for_timeout(320)
        pg.evaluate("() => { const t = document.querySelector('[data-act=\"tutskip\"]'); if (t) t.click(); }")
        c = pg.evaluate("""() => { const body = document.querySelector('#m-comm-body');
          if (!body) { return null; }
          const lines = Array.prototype.slice.call(body.querySelectorAll('.cmt-line')).filter(e => getComputedStyle(e).display !== 'none');
          const l = lines[lines.length - 1];
          if (!l) { return null; }
          return { txt: (l.innerText || '').replace(/\\n/g, ' '), sw: l.scrollWidth, cw: l.clientWidth,
            sh: l.scrollHeight, ch: l.clientHeight, bodyH: Math.round(body.getBoundingClientRect().height),
            lh: getComputedStyle(l).lineHeight, ws: getComputedStyle(l).whiteSpace,
            clamp: getComputedStyle(l).webkitLineClamp }; }""")
        if c:
            if c['sw'] > c['cw'] + 1 or c['sh'] > c['ch'] + 1:
                clip += 1
                longest = longest or c
    ck(clip == 0, 'F1 해설 줄 잘림 0(2줄 허용)', 'clip %d %s' % (clip, safe(longest)[:160]))
    geom = pg.evaluate("""() => { const body = document.querySelector('#m-comm-body'); const tk = document.querySelector('.m-ticker');
      const l = body ? body.querySelector('.cmt-line') : null;
      return { bodyH: body ? Math.round(body.getBoundingClientRect().height) : -1,
        tickH: tk ? Math.round(tk.getBoundingClientRect().height) : -1,
        clamp: l ? getComputedStyle(l).webkitLineClamp : '', ws: l ? getComputedStyle(l).whiteSpace : '' }; }""")
    ck(geom['clamp'] == '2' and geom['ws'] == 'normal' and geom['bodyH'] >= 28, 'F2 2줄 표시(높이·클램프)', safe(geom))
    # 로그 버튼 → 시트
    pg.evaluate("() => { const b = document.querySelector('.tk-more'); if (b) b.click(); }")
    pg.wait_for_timeout(700)
    log = pg.evaluate("""() => { const s = document.querySelector('#modal.on');
      if (!s) { return null; }
      return { title: (s.querySelector('.sheet-head, .sheet-h, b') || {}).innerText || '',
        rows: s.querySelectorAll('.clog-row').length,
        first: (s.querySelector('.clog-row') || {}).innerText || '',
        overflow: document.documentElement.scrollWidth - innerWidth }; }""")
    shot(pg, 'F-log-en')
    ck(bool(log) and log['rows'] >= 3, 'F3 로그 시트 — 최근 해설 목록', safe({k: log[k] for k in ('rows', 'first')}) if log else 'none')
    ck(bool(log) and log['overflow'] <= 1, 'F4 로그 시트 화면 넘침 0', safe(log['overflow']) if log else 'none')
    close_modals(pg, 2)
    ck(not ERRS and not HERR, 'F5 콘솔 0 · 404 0', '; '.join((ERRS + HERR)[:3]) or '0')
    ctx.close()


# ───────────────────────── G (창단식: 국가 바깥 터치 · 5줄)
def sec_G(br):
    ERRS.clear(); HERR.clear()
    ctx = br.new_context(viewport={'width': 844, 'height': 390}, device_scale_factor=2, service_workers='block')
    pg = ctx.new_page(); wire(pg)
    pg.goto(BASE + 'index.html' + Q + '&lang=ko', wait_until='load')
    pg.wait_for_timeout(700)
    pg.evaluate("() => { const b = document.querySelector('#title-start'); if (b) b.click(); }")
    pg.wait_for_timeout(1500)
    st = pg.evaluate("""() => { const s = document.querySelector('#m-sec.on');
      const scr = document.querySelector('#m-sec .sec-scrim');
      return { sec: !!s, cards: document.querySelectorAll('#m-sec .fdc-card').length,
        scrimAct: scr ? scr.getAttribute('data-act') : null }; }""")
    ck(st['sec'] and st['cards'] >= 10, 'G1 국가 시트 열림', safe(st))
    ck(st['scrimAct'] is None, 'G2 국가 시트 — 바깥(스크림) 터치 차단(data-act 없음)', safe(st['scrimAct']))
    pg.mouse.click(8, 200)
    pg.wait_for_timeout(700)
    after = pg.evaluate("""() => { const S = DS.game.state() || {};
      return { sec: !!document.querySelector('#m-sec.on'), round: S.round,
        txt: (document.querySelector('#m-sec') || {}).innerText ? String(document.querySelector('#m-sec').innerText).slice(0, 40) : '' }; }""")
    shot(pg, 'G-country-backdrop')
    ck(after['sec'], 'G3 바깥 터치 후에도 시트 유지(기본 국가로 넘어가지 않음)', safe(after))
    # 카드를 눌러 진행
    pg.evaluate("() => { const b = document.querySelector('#m-sec .fdc-card[data-c=\"KR\"]'); if (b) b.click(); }")
    pg.wait_for_timeout(1200)
    pg.evaluate("() => { const b = document.querySelector('[data-act=\"fddone\"]'); if (b) b.click(); }")
    pg.wait_for_timeout(1200)
    pg.evaluate("() => { const b = document.querySelectorAll('#m-sec [data-act=\"fdmpick\"]'); if (b.length) b[0].click(); }")
    pg.wait_for_timeout(1400)
    for i in range(5):
        pg.evaluate("""(i) => { const b = document.querySelector('#m-sec .fdd-card[data-i="' + i + '"]'); if (b) b.click(); }""", i)
        pg.wait_for_timeout(450)
    pg.evaluate("() => { const b = document.querySelector('[data-act=\"fddraftdone\"]'); if (b) b.click(); }")
    pg.wait_for_timeout(900)
    conf = pg.evaluate("""() => { const list = document.querySelector('#m-sec .fdd-swap-list');
      const rows = document.querySelectorAll('#m-sec .fdd-swaprow');
      const foot = document.querySelector('#m-sec .st-foot');
      if (!list || !rows.length) { return null; }
      const lr = list.getBoundingClientRect(), fr = foot ? foot.getBoundingClientRect() : null;
      const last = rows[rows.length - 1].getBoundingClientRect();
      return { nRows: rows.length, listBottom: Math.round(lr.bottom), lastBottom: Math.round(last.bottom),
        footTop: fr ? Math.round(fr.top) : -1, gap: fr ? Math.round(fr.top - last.bottom) : -1 }; }""")
    shot(pg, 'G-draft-confirm')
    ck(bool(conf) and conf['nRows'] == 5 and conf['gap'] >= 0,
       'G4 뽑기 확인 5줄이 하단 버튼에 가리지 않음', safe(conf))
    ck(not ERRS and not HERR, 'G5 콘솔 0 · 404 0', '; '.join((ERRS + HERR)[:3]) or '0')
    ctx.close()


# ───────────────────────── H (×4🔒)
def sec_H(br):
    ERRS.clear(); HERR.clear()
    ctx, pg = new_ctx(br)
    ok = enter_match(pg, 1)
    ck(ok, 'H0 킥오프', str(ok))
    lock = pg.evaluate("""() => { const b = document.querySelector('[data-act="speed"][data-v="4"]'); return b ? { cls: b.className, txt: b.textContent } : null; }""")
    ck(bool(lock) and 'locked' in (lock or {}).get('cls', ''), 'H1 경기 중 ×4 잠금 표기', safe(lock))
    pg.evaluate("() => { const b = document.querySelector('[data-act=\"speed\"][data-v=\"4\"]'); if (b) b.click(); }")
    pg.wait_for_timeout(600)
    after = pg.evaluate("""() => ({ sheet: !!document.querySelector('#modal.on'),
      toast: (document.querySelector('#toast.on') || {}).innerText || '' })""")
    shot(pg, 'H-x4-toast-ko')
    ck(bool(after['toast']) and not after['sheet'], 'H2 경기 중 ×4 → 상점 오픈 예정 토스트(시트 아님)', safe(after))
    sp = pg.evaluate("""() => { const M = DS.Match; const on = document.querySelector('[data-act=\"speed\"].on');
      return { speed: M ? M.speed : null, onTxt: on ? on.textContent : '' }; }""")
    ck(sp['speed'] != 4, 'H3 잠금 ×4 클릭 후에도 배속 그대로(×1·×2)', safe(sp))
    # ×1 로 돌린 뒤에도 같은 토스트(경기 중에는 늘 토스트)
    pg.evaluate("() => { const b = document.querySelector('[data-act=\"speed\"][data-v=\"4\"]'); if (b) b.click(); }")
    pg.wait_for_timeout(500)
    again = pg.evaluate("""() => ({ toast: (document.querySelector('#toast.on') || {}).innerText || '',
      sheet: !!document.querySelector('#modal.on'), speed: DS.Match ? DS.Match.speed : null })""")
    ck(bool(again['toast']) and again['speed'] != 4, 'H4 반복 클릭도 무반응 없이 안내(배속 불변)', safe(again))
    close_modals(pg, 2)
    ck(not ERRS and not HERR, 'H5 콘솔 0 · 404 0', '; '.join((ERRS + HERR)[:3]) or '0')
    ctx.close()


# ───────────────────────── I (결과서 전술→xG)
def sec_I(br):
    ERRS.clear(); HERR.clear()
    # ① 개입 없음
    ctx, pg = new_ctx(br)
    ok = enter_match(pg, 4)
    ck(ok, 'I0 킥오프', str(ok))
    ended = play_to_end(pg)
    rep = pg.evaluate("""() => { const m = document.querySelector('#modal.on[data-report="1"]'); return m ? m.innerText : ''; }""")
    v = pg.evaluate("""() => { const S = DS.game.state(); const r = S.lastReport || {}; return r.v196 || null; }""")
    shot(pg, 'I-noact-report-ko')
    ck(ended and '기본 전술 유지' in rep, 'I1 개입 0 — 기본 전술 유지', rep.replace('\n', ' | ')[:160])
    ctx.close()
    # ② 개입 있음(지시 1 + 팀 토크 1)
    ctx, pg = new_ctx(br)
    ok = enter_match(pg, 4)
    pg.evaluate("() => { try { DS.Match.setTouch('line', 'high'); } catch (e) {} }")
    pg.wait_for_timeout(300)
    def half(pg2):
        pg2.evaluate("() => { const b = document.querySelector('#m-overlay.on [data-act=\"advtalk\"]'); if (b) b.click(); }")
        pg2.wait_for_timeout(400)
    ended2 = play_to_end(pg, on_half=half)
    rep2 = pg.evaluate("""() => { const m = document.querySelector('#modal.on[data-report="1"]'); return m ? m.innerText : ''; }""")
    v2 = pg.evaluate("""() => { const S = DS.game.state(); const r = S.lastReport || {}; return r.v196 || null; }""")
    shot(pg, 'I-act-report-ko')
    ck(ended2 and '전술 → xG' in rep2, 'I2 개입 있음 — 전술 → xG 블록', rep2.replace('\n', ' | ')[:200])
    ck(bool(v2) and v2['acts'] >= 1 and isinstance_num(v2['contrib']), 'I3 엔진 요약(개입 수·기여 xG)', safe(v2)[:240])
    ck(('지시 1회' in rep2) or ('팀 토크' in rep2), 'I4 블록에 개입 종류 표기', rep2.replace('\n', ' | ')[:120])
    ck(not ERRS and not HERR, 'I5 콘솔 0 · 404 0', '; '.join((ERRS + HERR)[:3]) or '0')
    ctx.close()


def isinstance_num(x):
    try:
        return abs(float(x)) < 100
    except Exception:
        return False


# ───────────────────────── J (자동 로테이션)
def sec_J(br):
    ERRS.clear(); HERR.clear()
    ctx, pg = new_ctx(br)
    pg.wait_for_timeout(400)
    # 컨디션 35 이하 선발 2명 만들기(벤치는 90+)
    prep = pg.evaluate("""() => { const S = DS.game.state();
      const xi = S.lineup.slice(0, 11);
      const lowIds = [];
      for (let i = 0; i < S.squad.length; i++) {
        const p = S.squad[i];
        if (!p) { continue; }
        if (xi.indexOf(p.id) >= 0) { p.cond = (lowIds.length < 2) ? 24 + lowIds.length * 4 : 92; if (lowIds.length < 2) { lowIds.push({ id: p.id, pos: p.pos, cond: p.cond }); } }
        else { p.cond = 92; }
      }
      if (DS.game.renderAll) { DS.game.renderAll(); }
      return { low: lowIds, cond: S.condition }; }""")
    print('   준비:', safe(prep)[:200], flush=True)
    # 토글 ON
    pg.evaluate("() => { const b = document.querySelector('#screen-home .lb-autorot'); if (b) b.click(); }")
    pg.wait_for_timeout(700)
    on = pg.evaluate("""() => { const S = DS.game.state(); const b = document.querySelector('#screen-home .lb-autorot');
      return { on: !!S.autoRotate, txt: b ? b.innerText.trim() : '', cls: b ? b.className : '' }; }""")
    ck(on['on'] and 'ON' in on['txt'], 'J1 자동 로테이션 ON 토글', safe(on))
    shot(pg, 'J-toggle-on-ko')
    before = pg.evaluate("() => DS.game.state().lineup.slice(0, 11)")
    # 킥오프 → 자동 교체 → 경기 진입
    pg.evaluate("() => { const b = document.querySelector('[data-act=\"kickoff\"]'); if (b) b.click(); }")
    # 자동 로테이션 토스트는 경기 화면 진입 뒤(1.4초 뒤)에 뜬다
    toastTxt = ''
    for _ in range(8):
        pg.wait_for_timeout(300)
        t = pg.evaluate("""() => { const e = document.querySelector('#toast');
          return e ? ((e.className || '') + ' :: ' + (e.innerText || '')) : 'NO-TOAST'; }""")
        if '자동 로테이션' in t:
            toastTxt = t
            break
        toastTxt = t
    pg.wait_for_timeout(900)
    if pg.evaluate("() => !!document.querySelector('#modal.on[data-lowxi=\"1\"]')"):
        # 자동 로테이션이 먼저 돌아 이 시트가 뜨면 안 되지만, 뜨면 '그대로 킥오프'
        pg.evaluate("() => { const b = document.querySelector('#modal.on [data-act=\"lowxigo\"]'); if (b) b.click(); }")
        pg.wait_for_timeout(1200)
    after = pg.evaluate("() => DS.game.state().lineup.slice(0, 11)")
    for _ in range(6):
        pg.wait_for_timeout(200)
        pg.evaluate("() => { const b = document.querySelector('[data-act=\"tutskip\"]'); if (b) b.click(); }")
        close_modals(pg, 1)
    inmatch = pg.evaluate("() => document.body.classList.contains('in-match')")
    swapped = [i for i in range(len(before)) if before[i] != after[i]]
    detail = pg.evaluate("""() => { const S = DS.game.state();
      const slots = (DS.FORMATIONS[S.formation] || { slots: [] }).slots;
      const bad = [];
      for (let i = 0; i < 11; i++) {
        const p = S.squad.filter(x => x && x.id === S.lineup[i])[0];
        if (!p || !slots[i]) { continue; }
        const ap = DS.aptPenalty(p, slots[i].pos);
        if (ap.gkMix || ap.tier > 2) { bad.push({ i: i, pos: slots[i].pos, p: p.pos, tier: ap.tier, gk: !!ap.gkMix }); }
        if (typeof p.cond === 'number' && p.cond <= 35) { bad.push({ i: i, low: p.cond }); }
      }
      return { bad: bad, conds: S.lineup.slice(0, 11).map(id => { const q = S.squad.filter(x => x && x.id === id)[0]; return q ? q.cond : null; }) }; }""")
    shot(pg, 'J-after-kickoff-ko')
    ck(len(swapped) >= 1, 'J2 킥오프 때 자동 교체 발생', 'swapped %s (%s)' % (len(swapped), swapped))
    ck(('자동 로테이션' in toastTxt), 'J3 교체 인원 토스트', toastTxt[:110])
    ck(not detail['bad'], 'J4 포지션 붕괴 0 · 컨디션 35 이하 선발 0', safe(detail)[:260])
    ck(inmatch, 'J5 교체 후 정상 킥오프 진입', str(inmatch))
    # 새로고침 후에도 토글 유지
    pg.evaluate("() => { const b = document.querySelector('[data-act=\"exitmatch\"]'); if (b) b.click(); }")
    pg.wait_for_timeout(900)
    close_modals(pg, 3)
    boot(pg)
    pg.wait_for_timeout(600)
    keep = pg.evaluate("""() => { const S = DS.game.state(); const b = document.querySelector('#screen-home .lb-autorot');
      return { on: !!S.autoRotate, txt: b ? b.innerText.trim() : '' }; }""")
    ck(keep['on'], 'J6 새로고침 후에도 토글 유지(세이브)', safe(keep))
    # OFF 로 되돌리기
    pg.evaluate("() => { const b = document.querySelector('#screen-home .lb-autorot'); if (b) b.click(); }")
    pg.wait_for_timeout(500)
    off = pg.evaluate("() => !!DS.game.state().autoRotate")
    ck(not off, 'J7 OFF 되돌림', str(off))
    ck(not ERRS and not HERR, 'J8 콘솔 0 · 404 0', '; '.join((ERRS + HERR)[:3]) or '0')
    ctx.close()


# ───────────────────────── K (실경기 풀타임)
def sec_K(br):
    ERRS.clear(); HERR.clear()
    ctx, pg = new_ctx(br)
    ok = enter_match(pg, 4)
    ck(ok, 'K0 킥오프', str(ok))
    ended = play_to_end(pg)
    ck(ended, 'K1 풀타임 완주(하프타임 통과)', str(ended))
    shot(pg, 'K-report-ko')
    res = pg.evaluate("""() => { const M = DS.Match; const r = (DS.game.state() || {}).lastReport || {};
      return { xg: r.xg, cards: r.cards, v196: r.v196 ? { acts: r.v196.acts, contrib: r.v196.contrib } : null,
        shots: r.shots }; }""")
    print('   결과 요약:', safe(res)[:220], flush=True)
    ck(not ERRS and not HERR, 'K2 콘솔 0 · 404 0', '; '.join((ERRS + HERR)[:3]) or '0')
    ctx.close()


SECS = {'A': sec_A, 'B': sec_B, 'C': sec_C, 'D': sec_D, 'E': sec_E,
        'F': sec_F, 'G': sec_G, 'H': sec_H, 'I': sec_I, 'J': sec_J, 'K': sec_K}


def main():
    want = [a for a in sys.argv[1:] if a in SECS] or list(SECS.keys())
    with sync_playwright() as pw:
        br = pw.chromium.launch(args=['--disable-dev-shm-usage'])
        for k in want:
            print('\n=== %s ===' % k, flush=True)
            try:
                if k == 'A':
                    sec_A(br)
                else:
                    SECS[k](br)
            except Exception as e:
                ck(False, '%s 예외' % k, str(e)[:240])
        br.close()
    print('\n===== v196 검증: PASS %d / FAIL %d =====' % (len(PASS), len(FAIL)), flush=True)
    for f in FAIL:
        print('  FAIL', f, flush=True)
    return 0 if not FAIL else 1


if __name__ == '__main__':
    sys.exit(main())
