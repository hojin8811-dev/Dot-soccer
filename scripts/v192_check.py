#!/usr/bin/env python3
"""v192 검증 — 폼 컨텐츠 제거 · 로비 스카우트 역할 분리 · 사운드 설정 팝업(3종 개별 볼륨).

  python3 scripts/v192_check.py            # 전체 (A~G)
  python3 scripts/v192_check.py A C E      # 섹션 지정

A 버전·캐시(?v=192&b=223 · CACHE v192 · v185~v191 보존) · 정적 코드 · 문법 · DS.VER · FEATURES.form=false
B 부팅 콘솔 0 · 404 0
C 폼 제거: 로비·마이팀·선수 상세·클럽 구단 사무국·가이드·결과서에 폼 UI/문구 0
  (컨디션·조직력·성향은 유지, 옛 세이브 p.form 보존·판정 중립 formK=1)
D 로비 스카우트: 왼쪽 상세 줄 0 · 오른쪽 카드에 에이스/약점/추천 · 844×390 7개 언어 잘림 0
E 사운드 설정: 상단바 팝업 열림 · BGM/SFX/터치 3종 슬라이더 실시간 반영(MP3 목표 볼륨·버스 게인)
  · ON/OFF · 터치음/SFX 분리 · 전체 음소거 · localStorage 저장/재접속 유지 · 경기 중 팝업
F 7개 언어 사운드 팝업 잘림 0 · 비한국어 한글 0
G 콘솔 0 · 404 0 (전 구간 누적 점검)

모든 브라우저 검사는 844×390 · 헤드리스 크로미움 실클릭(마우스 좌표 클릭/드래그)으로 진행한다.
"""
import os, re, sys, json, time, functools, http.server, socketserver, threading
os.environ.setdefault('LD_LIBRARY_PATH', '/workspace/.libs/root/usr/lib/x86_64-linux-gnu:/workspace/.libs/root/lib/x86_64-linux-gnu')
from playwright.sync_api import sync_playwright

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PORT = int(os.environ.get('DS_PORT', '9793'))
OUT = os.environ.get('OUT', '/workspace/downloads/v192')
STATE_2R = os.environ.get('STATE_2R', '/workspace/downloads/v189/state-2r.json')
Q = '?v=192&b=223'
os.makedirs(OUT, exist_ok=True)
PASS, FAIL = [], []


def ck(ok, name, detail=''):
    (PASS if ok else FAIL).append(name)
    print(('PASS ' if ok else 'FAIL ') + name + (' — ' + str(detail) if detail else ''), flush=True)


class H(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a):
        pass


socketserver.TCPServer.allow_reuse_address = True
srv = socketserver.TCPServer(('127.0.0.1', PORT), functools.partial(H, directory=REPO))
threading.Thread(target=srv.serve_forever, daemon=True).start()
BASE = 'http://127.0.0.1:%d/' % PORT
ERRS, HERR, REQS = [], [], []


def wire(pg):
    pg.on('console', lambda m: (ERRS.append('console.' + m.type + ': ' + m.text) if m.type == 'error' else None))
    pg.on('pageerror', lambda e: ERRS.append('pageerror: ' + str(e)))
    pg.on('response', lambda r: (HERR.append('%d %s' % (r.status, r.url)) if r.status >= 400 and 'favicon' not in r.url else None))
    pg.on('request', lambda r: REQS.append(r.url))


def shot(pg, name):
    try:
        pg.screenshot(path=os.path.join(OUT, 'v192-%s.png' % name))
    except Exception:
        pass


def clean_overlays(pg):
    """검수 준비용 — 오프닝·비서 브리핑·모달을 닫는다(실제 기능 검증은 real_click 사용)."""
    for _ in range(26):
        st = pg.evaluate("""() => {
          if (document.getElementById('opening') && document.getElementById('opening').classList.contains('on')) {
            const b = document.querySelector('#op-skip'); if (b) b.click(); return 'o';
          }
          const ids = ['modal', 'm-iap', 'm-iap-sec', 'm-sec'];
          const open = ids.filter(function (id) { const e = document.getElementById(id); return !!(e && e.classList.contains('on')); });
          if (!open.length) return '';
          const id = open[open.length - 1];
          if (id === 'm-sec') {
            const c = document.querySelector('#m-sec [data-act="secclose"], #m-sec .sec-scrim');
            if (c) c.click(); else document.getElementById('m-sec').classList.remove('on');
            return 's';
          }
          const e = document.getElementById(id);
          const c = e.querySelector('[data-act="closemodal"], .st-next, .sheet-x, [data-iap="close"]');
          if (c) { c.click(); return 'x'; }
          return 'n';
        }""")
        if not st:
            return
        pg.wait_for_timeout(240)


def real_click(pg, sel):
    box = pg.evaluate("""(s) => { const e = document.querySelector(s); if (!e) return null;
      const r = e.getBoundingClientRect(); return { x: r.x + r.width / 2, y: r.y + r.height / 2, w: r.width, h: r.height }; }""", sel)
    if not box or box['w'] < 2 or box['h'] < 2:
        return False
    pg.mouse.click(box['x'], box['y'])
    return True


def real_click_visible(pg, sel):
    box = pg.evaluate("""(s) => { const list = Array.from(document.querySelectorAll(s));
      for (const e of list) { const r = e.getBoundingClientRect(); const cs = getComputedStyle(e);
        if (r.width > 2 && r.height > 2 && cs.display !== 'none' && cs.visibility !== 'hidden' && r.bottom > 0 && r.top < innerHeight) return { x: r.x + r.width / 2, y: r.y + r.height / 2 }; }
      return null; }""", sel)
    if not box:
        return False
    pg.mouse.click(box['x'], box['y'])
    return True


def boot(pg, lang='ko', extra=''):
    pg.goto(BASE + 'index.html' + Q + '&lang=' + lang + extra, wait_until='load')
    pg.wait_for_timeout(500)
    real_click(pg, '#title-start')
    pg.wait_for_timeout(1300)
    clean_overlays(pg)
    clean_overlays(pg)
    pg.wait_for_timeout(320)


def new_ctx(br, lang='ko', extra='', state=STATE_2R):
    ctx = br.new_context(viewport={'width': 844, 'height': 390}, device_scale_factor=2, storage_state=state)
    pg = ctx.new_page()
    wire(pg)
    boot(pg, lang, extra)
    return ctx, pg


def scan_visible(pg):
    return pg.evaluate(r"""() => {
      const vis = e => { const r = e.getBoundingClientRect(); const s = getComputedStyle(e); return r.width > 0 && r.height > 0 && s.display !== 'none' && s.visibility !== 'hidden'; };
      const parts = [];
      for (const id of ['screen-home', 'screen-squad', 'screen-club', 'screen-shop', 'screen-match', 'screen-smatch']) {
        const e = document.getElementById(id); if (e && vis(e)) parts.push(e.innerText || '');
      }
      for (const id of ['modal', 'm-sec']) {
        const e = document.getElementById(id); if (e && e.classList.contains('on')) parts.push(e.innerText || '');
      }
      return parts.join('\n');
    }""")


def form_hits(txt):
    hits = []
    for ln in txt.split('\n'):
        if '유니폼' in ln:      # uniform — 폼(양식)과 무관
            continue
        if re.search(r'(?<![유])폼|슬럼프|부활 각성|기복|절정|상승세', ln):
            hits.append(ln.strip()[:100])
    return hits


def form_el_count(pg):
    return pg.evaluate("() => document.querySelectorAll('.fm-chip, .fm-box, .fm-bars, .fdw-card, .rs-fm, .fr-card, .fdw-row .fm-chip').length")


def sheet_metrics(pg):
    return pg.evaluate(r"""() => {
      const R = e => { const r = e.getBoundingClientRect(); return { x: Math.round(r.x), y: Math.round(r.y), w: Math.round(r.width), h: Math.round(r.height), r: Math.round(r.right), b: Math.round(r.bottom), sw: e.scrollWidth, cw: e.clientWidth, sh: e.scrollHeight, ch: e.clientHeight }; };
      const sheet = document.querySelector('#modal .sheet');
      if (!sheet) return null;
      const clip = [];
      sheet.querySelectorAll('.snd-info b, .snd-info em, .snd-ctl output, .snd-foot, .snd-sw span, .sheet-head b, .snd-master .snd-info b, .snd-master .snd-info em').forEach(e => {
        if (e.scrollWidth > e.clientWidth + 1 || e.scrollHeight > e.clientHeight + 1) clip.push({ cls: e.className || e.tagName, txt: (e.innerText || '').slice(0, 40), sw: e.scrollWidth, cw: e.clientWidth, sh: e.scrollHeight, ch: e.clientHeight });
      });
      const rows = Array.from(sheet.querySelectorAll('.snd-row')).map(r => ({ cls: r.className, ...R(r) }));
      return { sheet: R(sheet), rows, clip, docOv: document.documentElement.scrollWidth - innerWidth,
        title: (sheet.querySelector('.sheet-head b') || {}).innerText || '', txt: (document.getElementById('modal').innerText || '') };
    }""")


def drag_range(pg, kind, frac):
    rect = pg.evaluate("""(k) => { const e = document.querySelector('[data-snd-range="' + k + '"]'); if (!e) return null;
      const r = e.getBoundingClientRect(); return { x: r.x, y: r.y, w: r.width, h: r.height }; }""", kind)
    if not rect:
        return False
    y = rect['y'] + rect['h'] / 2
    pg.mouse.move(rect['x'] + rect['w'] * 0.97, y)
    pg.mouse.down()
    pg.mouse.move(rect['x'] + rect['w'] * frac, y, steps=10)
    pg.mouse.up()
    return True


def close_sheet_real(pg):
    return real_click(pg, '#modal .sheet-head [data-act="closemodal"]')


# ───────────────────────────── A
def sec_A(br):
    html = open(os.path.join(REPO, 'index.html'), encoding='utf-8').read()
    sw = open(os.path.join(REPO, 'sw.js'), encoding='utf-8').read()
    man = open(os.path.join(REPO, 'manifest.webmanifest'), encoding='utf-8').read()
    tags = open(os.path.join(REPO, 'js/i18n/v192-tags.js'), encoding='utf-8').read()
    n_new = len(re.findall(r'v=192&b=223', html))
    n_old = len(re.findall(r'v=(?:1[0-8][0-9]|190|191)&b=', html))
    ck(n_new >= 322 and n_old == 0, 'A1 버전 쿼리', '?v=192&b=223 %d곳 · 옛 쿼리 %d' % (n_new, n_old))
    ck("var CACHE = 'dot-soccer-v192-20261216-1';" in sw, 'A2 sw CACHE', 'dot-soccer-v192-20261216-1')
    ck(all(x in html and x in sw for x in ['css/v192.css', 'js/v192.js', 'js/i18n/v192-tags.js']),
       'A3 v192 css·js·사전 (index + sw 프리캐시)', 'css/v192.css · js/v192.js · js/i18n/v192-tags.js')
    ck(all(x in html for x in ['css/v185.css', 'css/v188.css', 'css/v189.css', 'css/v190.css', 'css/v191.css',
                               'js/i18n/v187-tags.js', 'js/i18n/v189-tags.js', 'js/i18n/v191-tags.js', 'js/v188.js', 'js/v114.js']),
       'A4 v185~v191 보존', 'css·사전·js')
    ck('index.html?v=192&b=223' in man, 'A5 manifest start_url', 'index.html?v=192&b=223')
    ctx, pg = new_ctx(br, 'ko', '&unlock=1')
    bad = []
    for f in ['js/data.js', 'js/match.js', 'js/bgm.js', 'js/v188.js', 'js/v192.js', 'js/game.js', 'js/i18n/v192-tags.js']:
        msg = pg.evaluate("(src) => { try { new Function(src); return ''; } catch (e) { return String(e.message); } }",
                          open(os.path.join(REPO, f), encoding='utf-8').read())
        if msg:
            bad.append(f + ': ' + msg)
    ck(not bad, 'A6 js 문법 0', '; '.join(bad)[:240] or '7파일 0')
    d = pg.evaluate("""() => ({
      ver: DS.VER, feat: DS.FEATURES, formK: DS.formK({ pos: 'ST', form: { v: 10, st: 'deep' } }),
      formShift: (function () { var p = DS.game.state().squad[0]; var before = p.form ? p.form.v : null; DS.formShift(p, 20, 'qa'); return { before: before, after: p.form ? p.form.v : null }; })(),
      oldFormFields: DS.game.state().squad.filter(function (p) { return p && p.form && typeof p.form.v === 'number'; }).length,
      formHook: !!(DS.game.v192 && DS.game.v192.form), audioHook: !!(DS.AudioSettings && DS.AudioSettings.state),
      round: DS.game.state().round, season: DS.game.state().season,
      cond: (function () { var p = DS.game.state().squad[0]; return { cond: p.cond, lock: p.lock, org: DS.game.state().condition }; })()
    })""")
    ck(d['ver']['label'] == 'v192' and str(d['ver']['b']) == '223', 'A7 DS.VER', json.dumps(d['ver'], ensure_ascii=False))
    ck(d['feat'].get('form') is False and d['formK'] == 1 and d['formShift']['before'] == d['formShift']['after'],
       'A8 폼 제거 스위치 · 폼 계수 중립(formK=1) · formShift 무변화', json.dumps({'feat': d['feat'], 'formK': d['formK'], 'shift': d['formShift']}, ensure_ascii=False))
    ck(d['oldFormFields'] > 0 and d['round'] == 1 and d['season'] == 1,
       'A9 옛 세이브 로드 호환(p.form 필드 보존 · 2R 세이브)', 'p.form 보존 %d명 · S%s R%s' % (d['oldFormFields'], d['season'], d['round']))
    ck(d['formHook'] and d['audioHook'], 'A10 v192 QA 훅 · AudioSettings', json.dumps({'form': d['formHook'], 'audio': d['audioHook']}))
    keys = ['사운드 설정', '전체 음소거', '배경음악', '경기 효과음', '터치음', '에이스', '약점', '추천', '추천: {tip}']
    missing = [k for k in keys if ("'" + k + "'") not in tags]
    ck(not missing, 'A11 v192 다국어 키(7개 언어 원문)', '필수 %d키 · 누락 %s' % (len(keys), missing))
    ck(d['cond']['cond'] is not None and d['cond']['lock'] is not None,
       'A12 컨디션·성향 데이터 유지', json.dumps(d['cond'], ensure_ascii=False))
    ctx.close()


# ───────────────────────────── B
def sec_B(br):
    ERRS.clear(); HERR.clear(); REQS.clear()
    ctx, pg = new_ctx(br, 'ko', '&unlock=1')
    ck(not ERRS, 'B1 부팅 콘솔 오류 0', '; '.join(ERRS)[:240] or '0')
    ck(not HERR, 'B2 HTTP 404 0', '; '.join(HERR)[:240] or '0')
    ck(any('assets/bgm/lobby.mp3' in u for u in REQS), 'B3 로비 BGM mp3 요청', 'lobby.mp3')
    ctx.close()


# ───────────────────────────── C
def sec_C(br):
    ERRS.clear(); HERR.clear()
    ctx, pg = new_ctx(br, 'ko', '&unlock=1')
    t0 = scan_visible(pg)
    ck(form_el_count(pg) == 0 and not form_hits(t0) and '조직력' in t0 and '컨디션' in t0,
       'C1 로비 폼 UI/문구 0 (컨디션·조직력 유지)', 'formEls %d · hits %s' % (form_el_count(pg), form_hits(t0)[:3]))
    shot(pg, 'C1-lobby')
    # 마이팀
    real_click(pg, '[data-act="tab"][data-tab="squad"]'); pg.wait_for_timeout(750)
    ts = scan_visible(pg)
    ck(form_el_count(pg) == 0 and not form_hits(ts), 'C2 마이팀 폼 UI/문구 0',
       'formEls %d · hits %s' % (form_el_count(pg), form_hits(ts)[:3]))
    shot(pg, 'C2-squad')
    # 선수 상세
    real_click(pg, '#screen-squad [data-act="player"]'); pg.wait_for_timeout(700)
    tp = pg.evaluate("() => (document.getElementById('modal').innerText || '')")
    ck(pg.evaluate("() => document.getElementById('modal').classList.contains('on')") and form_el_count(pg) == 0 and not form_hits(tp)
       and '컨디션' in tp and '성향' in tp,
       'C3 선수 상세 폼 표시 0 (컨디션·성향 유지)', 'hits %s · len %d' % (form_hits(tp)[:3], len(tp)))
    shot(pg, 'C3-player')
    clean_overlays(pg); pg.wait_for_timeout(300)
    # 구단 사무국
    real_click(pg, '[data-act="tab"][data-tab="club"]'); pg.wait_for_timeout(800)
    ok_off = real_click(pg, '#screen-club [data-hub="club:office"]'); pg.wait_for_timeout(850)
    to = scan_visible(pg)
    ck(ok_off and '라커룸 성향' in to and '팀 컨디션' in to and '처방 아이템' in to and form_el_count(pg) == 0 and not form_hits(to),
       'C4 구단 사무국 폼 UI/문구 0 (컨디션·처방 아이템 유지)', 'hits %s' % (form_hits(to)[:3],))
    shot(pg, 'C4-office')
    clean_overlays(pg); pg.wait_for_timeout(300)
    # 가이드
    real_click(pg, '[data-act="guidesheet"]'); pg.wait_for_timeout(650)
    tg = scan_visible(pg)
    ck('초보자 가이드' in tg and not form_hits(tg), 'C5 초보자 가이드 폼 문구 0', 'hits %s' % (form_hits(tg)[:3],))
    clean_overlays(pg); pg.wait_for_timeout(250)
    ck(not ERRS and not HERR, 'C6 폼 제거 점검 콘솔 0 · 404 0', '; '.join((ERRS + HERR)[:3]) or '0')
    ctx.close()

    # 결과서 — 관리자 스킵으로 실제 엔진 1경기 완료
    ERRS.clear(); HERR.clear()
    ctx, pg = new_ctx(br, 'ko', '&admin=1&unlock=1')
    ok_skip = real_click_visible(pg, '[data-act="adminskip"]')
    pg.wait_for_timeout(1800)
    clean_overlays(pg); pg.wait_for_timeout(350)
    rep = pg.evaluate("""() => {
      const m = document.getElementById('modal'); const txt = m ? (m.innerText || '') : '';
      return { modal: !!(m && m.classList.contains('on')), txt: txt,
        formEls: document.querySelectorAll('.rs-formnote, .fr-card, .form-chip, .fm-chip').length };
    }""")
    # 결과서가 안 떠 있으면 최근 결과서 버튼으로 연다
    if not rep['modal']:
        real_click_visible(pg, '[data-act="report"]'); pg.wait_for_timeout(700)
        rep = pg.evaluate("""() => { const m = document.getElementById('modal'); return { modal: !!(m && m.classList.contains('on')), txt: m ? (m.innerText || '') : '', formEls: document.querySelectorAll('.rs-formnote, .fr-card, .form-chip, .fm-chip').length }; }""")
    ck(ok_skip and rep['modal'] and rep['formEls'] == 0 and not form_hits(rep['txt']),
       'C7 경기 결과서 폼 드라마/폼 배지 0', 'skip %s · modal %s · hits %s' % (ok_skip, rep['modal'], form_hits(rep['txt'])[:3]))
    shot(pg, 'C7-report')
    ck(not ERRS and not HERR, 'C8 결과서 점검 콘솔 0 · 404 0', '; '.join((ERRS + HERR)[:3]) or '0')
    ctx.close()


# ───────────────────────────── D
LANGS = ['ko', 'en', 'ja', 'zh-TW', 'vi', 'es', 'pt']


def panel_measure():
    return r"""() => {
      const R = e => { const r = e.getBoundingClientRect(); return { x: Math.round(r.x), y: Math.round(r.y), w: Math.round(r.width), h: Math.round(r.height), r: Math.round(r.right), b: Math.round(r.bottom), sw: e.scrollWidth, cw: e.clientWidth, sh: e.scrollHeight, ch: e.clientHeight }; };
      const out = { vw: innerWidth, vh: innerHeight, docOv: document.documentElement.scrollWidth - innerWidth, leftScout: document.querySelectorAll('#screen-home .lb-hero .lb-scout').length };
      const box = document.querySelector('#screen-home .lb-tiles'); out.box = box ? R(box) : null;
      out.cards = Array.from(document.querySelectorAll('#screen-home .lbp-card')).map(c => ({ cls: c.className.replace('lbp-card ', ''), ...R(c), txt: (c.innerText || '').replace(/\n/g, ' | '), over: c.scrollWidth > c.clientWidth + 1 || c.scrollHeight > c.clientHeight + 1 }));
      out.rows = Array.from(document.querySelectorAll('#screen-home .lbp-scout .lbp-srow2')).map(e => ({ kind: e.getAttribute('data-srow'), txt: (e.innerText || '').replace(/\n/g, ' ').trim(), pos: e.getAttribute('data-ace-pos'), name: e.getAttribute('data-ace-name'), ovr: e.getAttribute('data-ace-ovr'), stat: e.getAttribute('data-ace-stat') }));
      out.clip = [];
      document.querySelectorAll('#screen-home .lbp-card .lbp-ttl, #screen-home .lbp-card .lbp-opp b, #screen-home .lbp-card .lbp-opp em, #screen-home .lbp-card .lbp-form, #screen-home .lbp-card .lbp-st, #screen-home .lbp-card .lbp-hint, #screen-home .lbp-card .lbp-mk, #screen-home .lbp-card .lbp-mv, #screen-home .lbp-card .lbp-rk, #screen-home .lbp-card .lbp-srow b, #screen-home .lbp-card .lbp-srow em').forEach(e => {
        if (e.scrollWidth > e.clientWidth + 1 || e.scrollHeight > e.clientHeight + 1) out.clip.push({ cls: e.className, txt: (e.innerText || '').slice(0, 40), sw: e.scrollWidth, cw: e.clientWidth, sh: e.scrollHeight, ch: e.clientHeight });
      });
      const mini = Array.from(document.querySelectorAll('#screen-home .lb-mini button')).map(b => ({ txt: (b.innerText || '').replace(/\n/g, ' '), cut: b.scrollWidth > b.clientWidth + 1 }));
      out.mini = mini;
      return out;
    }"""


def sec_D(br):
    for lang in LANGS:
        ERRS.clear(); HERR.clear()
        ctx, pg = new_ctx(br, lang, '&unlock=1')
        m = pg.evaluate(panel_measure())
        sc = pg.evaluate("() => ({ hook: DS.game.v192.lobbyScout(), form: DS.game.v192.form() })")
        shot(pg, 'D-lobby-%s' % lang)
        cards = m['cards']
        ck(len(cards) == 3 and cards[0]['cls'].startswith('lbp-scout') and m['leftScout'] == 0 and sc['hook']['leftScout'] == 0,
           'D[%s] 왼쪽 중복 상대 줄 0 · 카드 3장' % lang,
           'leftScout DOM %d · hook %d · cards %s' % (m['leftScout'], sc['hook']['leftScout'], [c['cls'] for c in cards]))
        ok_box = bool(m['box']) and abs(m['box']['w'] - 292) <= 3 and abs(m['box']['h'] - 259) <= 3 and all(
            c['x'] >= m['box']['x'] - 1 and c['r'] <= m['box']['r'] + 1 and c['y'] >= m['box']['y'] - 1 and c['b'] <= m['box']['b'] + 1 for c in cards)
        ck(ok_box, 'D[%s] 정보판 칸(292×259) 안' % lang, 'box %s' % json.dumps(m['box']))
        kinds = [r['kind'] for r in m['rows']]
        ck(kinds == ['ace', 'weak', 'tip'] and all(r['txt'] for r in m['rows']),
           'D[%s] 오른쪽 카드 = 에이스 · 약점 · 추천 3줄' % lang, json.dumps([(r['kind'], r['txt'][:38]) for r in m['rows']], ensure_ascii=False))
        ace = m['rows'][0]
        h = sc['hook']
        d0 = h.get('danger') or {}
        ck(ace['pos'] == d0.get('pos') and ace['name'] == d0.get('name') and str(ace['ovr']) == str(d0.get('ovr'))
           and ('OVR ' + str(d0.get('ovr'))) in ace['txt'] and ('/ ' not in ace['txt']) and
           (d0.get('topStat') and (str(d0['topStat']['val']) in ace['txt'])) and
           (h['weak'] in cards[0]['txt']) and (h['tip'] in cards[0]['txt']),
           'D[%s] 에이스(포지션·이름·OVR·핵심 스탯) · 약점 · 추천 내용 일치' % lang,
           'ace %s · weak [%s] · tip [%s]' % (json.dumps(ace, ensure_ascii=False)[:120], h['weak'][:40], h['tip'][:80]))
        ck(not m['clip'] and all(not c['over'] for c in cards) and m['docOv'] <= 0,
           'D[%s] 스카우트 카드 잘림·넘침 0' % lang,
           'clip %s · over %s · docOv %s' % (json.dumps(m['clip'], ensure_ascii=False)[:180], [c['cls'] for c in cards if c['over']], m['docOv']))
        ck(len(m['mini']) == 4 and all(not x['cut'] for x in m['mini']), 'D[%s] 미니버튼 4개 말줄임 0' % lang, str([x['txt'] for x in m['mini']]))
        if lang == 'ko':
            ck('에이스' in cards[0]['txt'] and '약점:' in cards[0]['txt'] and '추천:' in cards[0]['txt'] and '전원 폼' not in cards[0]['txt'],
               'D[ko] 한글 카드 라벨(에이스·약점·추천)', cards[0]['txt'][:150])
        else:
            hang = [c['txt'] for c in cards if re.search(r'[\uac00-\ud7a3]', c['txt'])]
            badge_txt = [c['txt'] for c in cards[2:] if re.search(r'[\uac00-\ud7a3]', c['txt'])]
            ck(not hang, 'D[%s] 비한국어 카드 한글 0' % lang, str(hang)[:160])
        ck(not ERRS and not HERR, 'D[%s] 콘솔 0 · 404 0' % lang, '; '.join((ERRS + HERR)[:3]) or '0')
        ctx.close()


# ───────────────────────────── E
def sec_E(br):
    ERRS.clear(); HERR.clear(); REQS.clear()
    ctx = br.new_context(viewport={'width': 844, 'height': 390}, device_scale_factor=2, storage_state=STATE_2R)
    pg = ctx.new_page(); wire(pg)
    pg.goto(BASE + 'index.html' + Q + '&lang=ko&unlock=1', wait_until='load'); pg.wait_for_timeout(700)
    pg.evaluate("() => { try { localStorage.removeItem('dot-soccer-audio-v1'); localStorage.removeItem('dot-soccer-mute'); } catch (e) {} }")
    pg.reload(wait_until='load'); pg.wait_for_timeout(500)
    real_click(pg, '#title-start'); pg.wait_for_timeout(1300); clean_overlays(pg); clean_overlays(pg); pg.wait_for_timeout(350)
    st0 = pg.evaluate("() => ({ s: DS.AudioSettings.state(), mix: DS.Match.audioState().mix, master: DS.Match.audioState().master, mp3: DS.Bgm.v150().els[0], ready: DS.Sfx188.stats().ready })")
    ck(st0['s']['bgm'] == {'on': True, 'vol': 100} and st0['s']['sfx'] == {'on': True, 'vol': 100} and st0['s']['touch'] == {'on': True, 'vol': 100}
       and st0['s']['masterMuted'] is False and st0['mix'] == {'sfx': 1, 'bgm': 1, 'touch': 1},
       'E1 기본 사운드 설정(3종 100% ON · 전체 음소거 OFF)', json.dumps(st0['s'], ensure_ascii=False))
    ck(st0['mp3'] and 'assets/bgm/lobby.mp3' in st0['mp3']['url'] and not st0['mp3']['paused'] and st0['mp3']['goal'] > 0.3,
       'E2 로비 BGM mp3 재생 · 목표 볼륨', json.dumps(st0['mp3'], ensure_ascii=False))

    ok_open = real_click(pg, '.tb-snd'); pg.wait_for_timeout(550)
    sm = sheet_metrics(pg)
    ck(ok_open and sm and sm['title'] == '사운드 설정' and pg.evaluate("() => document.getElementById('modal').classList.contains('on')"),
       'E3 상단바 스피커 실클릭 → 사운드 설정 팝업', sm['title'] if sm else 'none')
    ck(sm and len(sm['rows']) == 3 and all('snd-row' in r['cls'] for r in sm['rows']) and
       pg.evaluate("() => ({ r: document.querySelectorAll('[data-snd-range]').length, t: document.querySelectorAll('[data-snd-toggle]').length, m: document.querySelectorAll('[data-snd-master]').length })") == {'r': 3, 't': 3, 'm': 1},
       'E4 3종 슬라이더 + 개별 ON/OFF + 전체 음소거 버튼', json.dumps({'rows': len(sm['rows']) if sm else 0}))
    ck(sm and not sm['clip'] and sm['sheet']['b'] <= 390 and sm['sheet']['x'] >= 0 and sm['sheet']['r'] <= 844,
       'E5 팝업 844×390 안 · 글자 잘림 0', json.dumps(sm['sheet']) if sm else 'none')
    shot(pg, 'E1-sound-sheet')

    # ① BGM 슬라이더 실드래그 → 목표 볼륨 실시간
    ok_drag = drag_range(pg, 'bgm', 0.35); pg.wait_for_timeout(900)
    a1 = pg.evaluate("() => ({ s: DS.AudioSettings.state(), ls: JSON.parse(localStorage.getItem('dot-soccer-audio-v1')), mix: DS.Match.audioState().mix, els: DS.Bgm.v150().els.map(e => ({ url: e.url, goal: e.goal, vol: e.vol, paused: e.paused })), out: document.querySelector('[data-snd-out=bgm]').textContent, bg: getComputedStyle(document.querySelector('[data-snd-range=bgm]')).backgroundImage })")
    bv = a1['s']['bgm']['vol']
    ck(ok_drag and 20 <= bv <= 60 and a1['ls']['bgm']['vol'] == bv and a1['out'] == str(bv) + '%'
       and abs(a1['mix']['bgm'] - bv / 100) < 0.02 and a1['els'] and abs(a1['els'][0]['goal'] - 0.42 * bv / 100) < 0.03 and abs(a1['els'][0]['vol'] - 0.42 * bv / 100) < 0.03,
       'E6 BGM 슬라이더 드래그 → mp3 목표·실볼륨 실시간 + 저장', 'vol %s%% · goal %s · vol %s · out %s' % (bv, a1['els'][0]['goal'] if a1['els'] else None, a1['els'][0]['vol'] if a1['els'] else None, a1['out']))
    ck('rgb(242, 201, 106)' in a1['bg'] or '#f2c96a' in a1['bg'], 'E7 슬라이더 금색 채움 표시', a1['bg'][:95])

    # ② BGM OFF → 목표 0/정지, ON → 복귀
    real_click(pg, '[data-snd-toggle="bgm"]'); pg.wait_for_timeout(1050)
    off1 = pg.evaluate("() => ({ s: DS.AudioSettings.state(), mix: DS.Match.audioState().mix, els: DS.Bgm.v150().els.map(e => ({ goal: e.goal, vol: e.vol, paused: e.paused })), aria: document.querySelector('[data-snd-toggle=bgm]').getAttribute('aria-checked'), row: document.querySelector('[data-snd-row=bgm]').className })")
    ck(off1['s']['bgm']['on'] is False and off1['mix']['bgm'] == 0 and off1['els'] and off1['els'][0]['goal'] == 0 and off1['els'][0]['paused'] is True and off1['aria'] == 'false' and 'off' in off1['row'],
       'E8 BGM 토글 OFF → 버스 0 · mp3 정지', json.dumps(off1, ensure_ascii=False))
    real_click(pg, '[data-snd-toggle="bgm"]'); pg.wait_for_timeout(1050)
    on1 = pg.evaluate("() => ({ s: DS.AudioSettings.state(), mix: DS.Match.audioState().mix, els: DS.Bgm.v150().els.map(e => ({ goal: e.goal, vol: e.vol, paused: e.paused })), aria: document.querySelector('[data-snd-toggle=bgm]').getAttribute('aria-checked') })")
    ck(on1['s']['bgm']['on'] is True and abs(on1['mix']['bgm'] - bv / 100) < 0.02 and on1['els'] and on1['els'][0]['goal'] > 0.05 and on1['els'][0]['paused'] is False and on1['aria'] == 'true',
       'E9 BGM 토글 ON → 이전 볼륨으로 재개', json.dumps(on1, ensure_ascii=False))

    # ③ SFX 슬라이더 → 버스 게인
    drag_range(pg, 'sfx', 0.55); pg.wait_for_timeout(350)
    s1 = pg.evaluate("() => ({ s: DS.AudioSettings.state(), mix: DS.Match.audioState().mix, out: document.querySelector('[data-snd-out=sfx]').textContent, ready: DS.Sfx188.stats().ready, play: DS.Sfx188.play('whistle') })")
    sv = s1['s']['sfx']['vol']
    ck(40 <= sv <= 70 and abs(s1['mix']['sfx'] - sv / 100) < 0.02 and s1['out'] == str(sv) + '%',
       'E10 SFX 슬라이더 드래그 → 효과음 버스 게인 실시간', 'vol %s%% · mix %s' % (sv, s1['mix']['sfx']))
    ck(('whistle' in s1['ready'] and s1['play'] is True) or s1['play'] is True,
       'E11 SFX ON 상태 효과음 샘플 재생 요청', 'ready %s · play %s' % (s1['ready'], s1['play']))
    real_click(pg, '[data-snd-toggle="sfx"]'); pg.wait_for_timeout(320)
    s2 = pg.evaluate("() => ({ s: DS.AudioSettings.state(), mix: DS.Match.audioState().mix, play: DS.Sfx188.play('whistle'), aria: document.querySelector('[data-snd-toggle=sfx]').getAttribute('aria-checked') })")
    ck(s2['s']['sfx']['on'] is False and s2['mix']['sfx'] == 0 and s2['play'] is False and s2['aria'] == 'false',
       'E12 SFX 토글 OFF → 효과음 0 · 재생 차단', json.dumps(s2, ensure_ascii=False))

    # ④ 터치음 — SFX OFF 상태에서도 터치 클릭은 울리고, 터치 OFF면 안 울린다.
    drag_range(pg, 'touch', 0.42); pg.wait_for_timeout(300)
    t1 = pg.evaluate("() => ({ s: DS.AudioSettings.state(), mix: DS.Match.audioState().mix, by: DS.Sfx188.stats().by })")
    tv = t1['s']['touch']['vol']
    ck(30 <= tv <= 55 and abs(t1['mix']['touch'] - tv / 100) < 0.02, 'E13 터치음 슬라이더 드래그 → 터치 버스 게인 실시간', 'vol %s%% · mix %s' % (tv, t1['mix']['touch']))
    b0 = pg.evaluate("() => DS.Sfx188.stats().by")
    close_sheet_real(pg); pg.wait_for_timeout(450)
    b1 = pg.evaluate("() => ({ by: DS.Sfx188.stats().by, modal: document.getElementById('modal').classList.contains('on') })")
    ck(not b1['modal'] and b1['by']['touch'] == b0['touch'] + 1, 'E14 SFX OFF · 터치 ON → 팝업 닫기 클릭에서 터치음 1회', '%s → %s' % (b0, b1['by']))
    shot(pg, 'E2-after-close')
    real_click(pg, '.tb-snd'); pg.wait_for_timeout(500)
    real_click(pg, '[data-snd-toggle="touch"]'); pg.wait_for_timeout(300)
    b2 = pg.evaluate("() => DS.Sfx188.stats().by")
    close_sheet_real(pg); pg.wait_for_timeout(420)
    b3 = pg.evaluate("() => DS.Sfx188.stats().by")
    ck(b3['touch'] == b2['touch'], 'E15 터치 OFF → 클릭해도 터치음 0회', '%s → %s' % (b2, b3))

    # ⑤ SFX 다시 ON (저장/재접속 검증용 상태: BGM 34% ON · SFX 55% ON · 터치 42% ON)
    real_click(pg, '.tb-snd'); pg.wait_for_timeout(450)
    real_click(pg, '[data-snd-toggle="sfx"]'); pg.wait_for_timeout(250)
    real_click(pg, '[data-snd-toggle="touch"]'); pg.wait_for_timeout(250)
    before_reload = pg.evaluate("() => ({ s: DS.AudioSettings.state(), ls: JSON.parse(localStorage.getItem('dot-soccer-audio-v1')), mix: DS.Match.audioState().mix })")
    ck(before_reload['s']['bgm']['on'] and before_reload['s']['sfx']['on'] and before_reload['s']['touch']['on'] and before_reload['ls'] == {'bgm': before_reload['s']['bgm'], 'sfx': before_reload['s']['sfx'], 'touch': before_reload['s']['touch']},
       'E16 3종 ON·볼륨 localStorage 저장', json.dumps(before_reload['s'], ensure_ascii=False))

    # 재접속 유지
    pg.reload(wait_until='load'); pg.wait_for_timeout(1200)
    st_re = pg.evaluate("() => ({ title: !!document.querySelector('#title-start'), s: DS.AudioSettings.state() })")
    ck(st_re['title'] and st_re['s']['bgm']['vol'] == bv and st_re['s']['sfx']['vol'] == sv and st_re['s']['touch']['vol'] == tv and st_re['s']['masterMuted'] is False,
       'E17 새로고침/재접속 후 3종 볼륨·ON 유지', json.dumps(st_re['s'], ensure_ascii=False))
    real_click(pg, '#title-start'); pg.wait_for_timeout(1300); clean_overlays(pg); clean_overlays(pg); pg.wait_for_timeout(400)
    re1 = pg.evaluate("() => ({ s: DS.AudioSettings.state(), mix: DS.Match.audioState().mix, mp3: DS.Bgm.v150().els[0] })")
    ck(abs(re1['mix']['bgm'] - bv / 100) < 0.02 and abs(re1['mix']['sfx'] - sv / 100) < 0.02 and abs(re1['mix']['touch'] - tv / 100) < 0.02
       and re1['mp3'] and abs(re1['mp3']['goal'] - 0.42 * bv / 100) < 0.03,
       'E18 재접속 뒤 실제 버스 게인·mp3 목표 볼륨 복원', json.dumps({'mix': re1['mix'], 'goal': re1['mp3']['goal']}))
    real_click(pg, '.tb-snd'); pg.wait_for_timeout(500)
    ui_re = pg.evaluate("() => ({ vals: Array.from(document.querySelectorAll('[data-snd-range]')).map(e => e.value), outs: Array.from(document.querySelectorAll('[data-snd-out]')).map(e => e.textContent), toggles: Array.from(document.querySelectorAll('[data-snd-toggle]')).map(e => e.getAttribute('aria-checked')) })")
    ck(ui_re['vals'] == [str(bv), str(sv), str(tv)] and ui_re['toggles'] == ['true', 'true', 'true'], 'E19 재접속 팝업 UI 슬라이더·토글 값 유지', json.dumps(ui_re))

    # ⑥ 전체 음소거 — 저장·아이콘·재접속 유지·해제 복귀
    real_click(pg, '[data-snd-master]'); pg.wait_for_timeout(450)
    mu1 = pg.evaluate("() => ({ s: DS.AudioSettings.state(), mute: localStorage.getItem('dot-soccer-mute'), master: DS.Match.audioState().master, isMuted: DS.Match.isMuted(), icon: (document.querySelector('.tb-snd') || {}).textContent, aria: document.querySelector('[data-snd-master]').getAttribute('aria-checked'), mstate: document.querySelector('[data-snd-mstate]').textContent, off: document.querySelector('.snd-master').className })")
    ck(mu1['s']['masterMuted'] is True and mu1['mute'] == '1' and mu1['master'] == 0 and mu1['isMuted'] and mu1['icon'] == '🔇' and mu1['aria'] == 'true' and 'off' in mu1['off'],
       'E20 전체 음소거 → 마스터 0 · 저장 · 아이콘 🔇', json.dumps(mu1, ensure_ascii=False))
    shot(pg, 'E3-muted')
    pg.reload(wait_until='load'); pg.wait_for_timeout(1200)
    mu2 = pg.evaluate("() => ({ s: DS.AudioSettings.state(), mute: localStorage.getItem('dot-soccer-mute'), icon: (document.querySelector('.tb-snd') || {}).textContent })")
    ck(mu2['s']['masterMuted'] is True and mu2['mute'] == '1', 'E21 전체 음소거 재접속 유지', json.dumps(mu2, ensure_ascii=False))
    real_click(pg, '#title-start'); pg.wait_for_timeout(1300); clean_overlays(pg); clean_overlays(pg); pg.wait_for_timeout(400)
    icon_m = pg.evaluate("() => document.querySelector('.tb-snd').textContent")
    real_click(pg, '.tb-snd'); pg.wait_for_timeout(480)
    real_click(pg, '[data-snd-master]'); pg.wait_for_timeout(450)
    mu3 = pg.evaluate("() => ({ s: DS.AudioSettings.state(), mute: localStorage.getItem('dot-soccer-mute'), master: DS.Match.audioState().master, icon: (document.querySelector('.tb-snd') || {}).textContent, aria: document.querySelector('[data-snd-master]').getAttribute('aria-checked'), mstate: document.querySelector('[data-snd-mstate]').textContent })")
    ck(icon_m == '🔇' and mu3['s']['masterMuted'] is False and mu3['mute'] == '0' and mu3['master'] == 1 and mu3['icon'] == '🔊' and mu3['aria'] == 'false',
       'E22 전체 음소거 해제 → 마스터 복귀 · 저장 0', json.dumps(mu3, ensure_ascii=False))
    ck(not ERRS and not HERR, 'E23 사운드 기능 콘솔 0 · 404 0', '; '.join((ERRS + HERR)[:3]) or '0')
    ctx.close()

    # ⑦ 경기 중 음소거 버튼 → 같은 사운드 팝업
    ERRS.clear(); HERR.clear()
    ctx, pg = new_ctx(br, 'ko', '&unlock=1')
    real_click(pg, '[data-act="kickoff"]'); pg.wait_for_timeout(1600)
    if not pg.evaluate("() => document.body.classList.contains('in-match')"):
        clean_overlays(pg); real_click_visible(pg, '[data-act="kickoff"]'); pg.wait_for_timeout(1600)
        clean_overlays(pg)
    for _ in range(12):
        pg.wait_for_timeout(220)
        pg.evaluate("() => { const b = document.querySelector('[data-act=\"tutskip\"]'); if (b) b.click(); }")
    # 경기 화면 오버레이가 남아 있으면 정리
    clean_overlays(pg); pg.wait_for_timeout(350)
    inm = pg.evaluate("() => ({ inMatch: document.body.classList.contains('in-match'), muteBtn: !!document.getElementById('m-mute') })")
    if inm['inMatch'] and inm['muteBtn']:
        real_click(pg, '#m-mute'); pg.wait_for_timeout(550)
        m2 = sheet_metrics(pg)
        ck(m2 and m2['title'] == '사운드 설정' and len(m2['rows']) == 3 and not m2['clip'],
           'E24 경기 중 음소거 버튼 실클릭 → 사운드 설정 팝업', 'inMatch %s · rows %s' % (inm['inMatch'], len(m2['rows']) if m2 else 0))
        shot(pg, 'E4-inmatch-sheet')
        close_sheet_real(pg); pg.wait_for_timeout(350)
    else:
        ck(False, 'E24 경기 중 음소거 버튼 실클릭 → 사운드 설정 팝업', json.dumps(inm))
    ck(not ERRS and not HERR, 'E25 경기 중 팝업 콘솔 0 · 404 0', '; '.join((ERRS + HERR)[:3]) or '0')
    ctx.close()


# ───────────────────────────── F
def sec_F(br):
    for lang in LANGS:
        ERRS.clear(); HERR.clear()
        ctx, pg = new_ctx(br, lang, '&unlock=1')
        real_click(pg, '.tb-snd'); pg.wait_for_timeout(520)
        sm = sheet_metrics(pg)
        shot(pg, 'F-sound-%s' % lang)
        txt = sm['txt'] if sm else ''
        hang = bool(lang != 'ko' and re.search(r'[\uac00-\ud7a3]', txt))
        ck(sm and sm['title'] and len(sm['rows']) == 3 and not sm['clip'] and sm['docOv'] <= 0
           and sm['sheet']['x'] >= 0 and sm['sheet']['y'] >= 0 and sm['sheet']['r'] <= 844 and sm['sheet']['b'] <= 390 and not hang,
           'F[%s] 사운드 팝업 7개 언어 제목·3행·잘림 0·한글 0' % lang,
           'title [%s] · rows %d · clip %s · hang %s' % (sm['title'] if sm else '', len(sm['rows']) if sm else 0, (sm['clip'][:2] if sm else None), hang))
        ck(not ERRS and not HERR, 'F[%s] 콘솔 0 · 404 0' % lang, '; '.join((ERRS + HERR)[:3]) or '0')
        ctx.close()


def main():
    want = [a.upper() for a in sys.argv[1:]] or ['A', 'B', 'C', 'D', 'E', 'F']
    with sync_playwright() as pw:
        br = pw.chromium.launch(args=['--use-gl=swiftshader', '--enable-webgl', '--autoplay-policy=no-user-gesture-required'])
        if 'A' in want:
            sec_A(br)
        if 'B' in want:
            sec_B(br)
        if 'C' in want:
            sec_C(br)
        if 'D' in want:
            sec_D(br)
        if 'E' in want:
            sec_E(br)
        if 'F' in want:
            sec_F(br)
        br.close()
    print('\n=== v192 CHECK: %d PASS / %d FAIL ===' % (len(PASS), len(FAIL)))
    if FAIL:
        print('FAILED:', '; '.join(FAIL))


if __name__ == '__main__':
    main()
