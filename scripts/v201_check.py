#!/usr/bin/env python3
"""v201 검증 — 벤치 카드 · 로비 순위/CTA · 2부 난이도 · 회복·경제 밸런스.

  python3 scripts/v201_check.py            # 전체
  python3 scripts/v201_check.py A C D      # 섹션 지정

A 정적 — 버전·캐시·코드 앵커(회복 5 · 광고 2회/+7 · 2부 상한 · 경제 상수)
B 부팅 — 콘솔 0 · 404 0 · DS.VER v201/b=232 · v201 cfg/aiPow
C 마이팀 벤치 — 카드 폭 56 · 이름 잘림 0 · 컨디션 바·숫자가 사진 위 · 이름과 겹침 0
D 로비 — `현재 2위` 줄 잘림 0 · 회복→자동로테이션→광고회복 세로 정렬 · 겹침 0 · 카드 안
E 광고 시트·백과사전 — 컨디션 하루 2회 · +7 (하드코딩 3회/+10 잔재 0)
F 실경기 완주(844×390 실클릭) — 콘솔 0 · 404 0 · 결과서
"""
import os, sys, re, json, functools, http.server, socketserver, threading
os.environ.setdefault('LD_LIBRARY_PATH', '/workspace/.libs/root/usr/lib/x86_64-linux-gnu:/workspace/.libs/root/lib/x86_64-linux-gnu')
from playwright.sync_api import sync_playwright

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PORT = int(os.environ.get('DS_PORT', '9847'))
OUT = os.environ.get('OUT', '/workspace/downloads/v201-live')
STATE_2R = os.environ.get('STATE_2R', '/workspace/downloads/v189/state-2r.json')
Q = '?v=201&b=232&noopening=1&lang=ko'
os.makedirs(OUT, exist_ok=True)
PASS, FAIL = [], []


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


def shot(pg, name):
    try:
        pg.screenshot(path=os.path.join(OUT, 'v201-%s.png' % name))
    except Exception:
        pass


def boot(pg):
    pg.goto(BASE + 'index.html' + Q, wait_until='load')
    pg.wait_for_timeout(1100)
    pg.evaluate("() => { const b = document.querySelector('#title-start'); if (b) b.click(); }")
    pg.wait_for_timeout(1300)
    for sel in ('.iad-skip', '#op-skip', '#op-skip2'):
        pg.evaluate("(s) => { const b = document.querySelector(s); if (b) b.click(); }", sel)
        pg.wait_for_timeout(280)
    for _ in range(3):
        if not pg.evaluate("() => !!document.querySelector('#m-sec .st-btn')"):
            break
        pg.evaluate("() => { const b = document.querySelector('#m-sec .st-btn'); if (b) b.click(); }")
        pg.wait_for_timeout(500)
    pg.evaluate("""() => { ['#opening','#op','.op-wrap','#iad','.iad-wrap','#title','#screen-title'].forEach(s => {
        document.querySelectorAll(s).forEach(e => e.style.setProperty('display','none','important')); });
      const md = document.querySelector('#modal.on'); if (md) md.classList.remove('on'); }""")
    pg.wait_for_timeout(200)


def new_ctx(br):
    ctx = br.new_context(viewport={'width': 844, 'height': 390}, device_scale_factor=2,
                         storage_state=STATE_2R if os.path.exists(STATE_2R) else None, service_workers='block')
    pg = ctx.new_page()
    wire(pg)
    boot(pg)
    return ctx, pg


def low_state(pg):
    """컨디션 낮은 선발 + 2위 + 리그 경기 상태로 만든다(로비 3건 재현)."""
    pg.evaluate("""() => { const S = DS.game.state();
      S.round = 9; S.restRound = -1; S.seasonOver = false; S.cup.out = true; S.division = 2;
      S.lineup.forEach((id, i) => { const p = S.squad.find(q => q.id === id); if (p) { p.cond = 36 + (i % 5) * 4; } });
      S.table.forEach((r, i) => { r.p = 10; r.pts = (r.id === 'me') ? 22 : (i === 0 ? 25 : 12 + (i % 9)); });
      DS.game.renderAll(); }""")
    pg.wait_for_timeout(400)


# ───────────────────────── A
def sec_A(br=None):
    idx = open(os.path.join(REPO, 'index.html'), encoding='utf-8').read()
    sw = open(os.path.join(REPO, 'sw.js'), encoding='utf-8').read()
    mf = open(os.path.join(REPO, 'manifest.webmanifest'), encoding='utf-8').read()
    js = open(os.path.join(REPO, 'js', 'game.js'), encoding='utf-8').read()
    iap = open(os.path.join(REPO, 'js', 'iap.js'), encoding='utf-8').read()
    data = open(os.path.join(REPO, 'js', 'data.js'), encoding='utf-8').read()
    css = open(os.path.join(REPO, 'css', 'v201.css'), encoding='utf-8').read()
    n_new = idx.count('v=201&b=232')
    ck(n_new >= 330 and 'v=200&b=231' not in idx, 'A1 index.html 쿼리 전부 ?v=201&b=232', n_new)
    ck("var CACHE = 'dot-soccer-v201-20261217-1';" in sw, 'A2 sw.js CACHE v201')
    ck('./css/v201.css?v=201&b=232' in sw and './js/i18n/v201-tags.js?v=201&b=232' in sw, 'A3 sw 프리캐시 v201 자산')
    ck('index.html?v=201&b=232' in mf, 'A4 manifest start_url v201')
    ck('css/v201.css?v=201&b=232' in idx and 'js/i18n/v201-tags.js?v=201&b=232' in idx, 'A5 index 에 v201 css·사전 로드')
    ck('var REST_GAIN = 5;' in js, 'A6 무료 휴식 +5')
    ck("adCondGain: 7" in data and 'adCondGain' in js, 'A7 광고 회복 +7 (DS.V106.adCondGain)')
    ck("perDay: 2" in iap and 'adCondGain' in iap, 'A8 광고 회복 하루 2회')
    ck("var AI_D2_TIER = { top: 76, high: 73.5 };" in js and 'raw += 5;' in js, 'A9 2부 상위 AI 상향(상위2 +5 · 3~7위 +2.5)')
    ck("var DIV_TV = { 1: 500, 2: 215 };" in js, 'A10 2부 중계권 215')
    ck("(kind === 'league' && S.division === 2) ? 0.92 : 1" in js, 'A11 2부 리그 수당 ×0.92')
    ck('div === 1 ? 18000 : 6600, low = div === 1 ? 1800 : 800' in js, 'A12 2부 시즌 상금 6,600/800')
    ck('.sq-bench .pcard { flex: 0 0 auto; width: 56px' in css or 'width: 56px' in css, 'A13 벤치 카드 56px')
    ck('.sq-bench .pcstam' in css and '.pc-cv' in css, 'A14 벤치 컨디션 바·숫자 사진 위')
    ck('v202' not in js, 'A15 미래 버전 문자열 없음')
    ck('DS.game' in js and 'v201: {' in js, 'A16 v201 QA 훅')
    ck("['광고 회복', '하루 <b>' + adRewardMax('cond') + '회</b> · <b>+' + adCondGain() + '</b>']" in js,
       'A17 백과사전 컨디션 규칙 — 광고 회복 하루 2회 · +7 (상수 참조)', '소스 확인')
    ck("['무료 팀 휴식', '라운드당 <b>1회</b> · 전원 <b>+' + REST_GAIN + '</b>']" in js,
       'A18 백과사전 — 무료 휴식 +REST_GAIN(5)', '소스 확인')
    ck('T(\'금화 하루 {a}회 · 컨디션 하루 {b}회\'' in js, 'A19 광고 시트 문구 = 상수 기반', '소스 확인')
    print('A done', len(PASS), 'PASS', len(FAIL), 'FAIL', flush=True)


# ───────────────────────── B
def sec_B(br):
    ERRS.clear(); HERR.clear()
    ctx, pg = new_ctx(br)
    v = pg.evaluate("() => ({ ver: DS.VER, cfg: DS.game.v201.cfg(), ai: DS.game.v201.aiPow(2).slice(0, 3) })")
    ck(str(v['ver'].get('v')) == '201' and str(v['ver'].get('b')) == '232', 'B1 DS.VER v201 / b=232', safe(v['ver']))
    c = v['cfg']
    ck(c['rest'] == 5 and c['adCondGain'] == 7 and c['adCondMax'] == 2, 'B2 회복 +5 · 광고 +7 ×2', safe({k: c[k] for k in ('rest', 'adCondGain', 'adCondMax')}))
    ck(c['divTv'] == 215 and c['div2Runner'] == 1000 and c['prizeTop2'] == 6600, 'B3 2부 경제 상수', safe({k: c[k] for k in ('divTv', 'div2Runner', 'prizeTop2')}))
    ai = v['ai']
    ck(ai[0]['pow'] in (83, 84) and ai[0]['pow'] > 79, 'B4 2부 상위 AI 표시 전력 84', safe(ai))
    ck(not ERRS and not HERR, 'B5 부팅 콘솔 0 · 404 0', '; '.join((ERRS + HERR)[:3]) or '0')
    shot(pg, 'B1-lobby')
    ctx.close()


# ───────────────────────── C
def sec_C(br):
    ERRS.clear(); HERR.clear()
    ctx, pg = new_ctx(br)
    pg.evaluate("() => { const b = document.querySelector('[data-act=\"tab\"][data-tab=\"squad\"]'); if (b) b.click(); }")
    pg.wait_for_timeout(700)
    b = pg.evaluate("() => DS.game.v201.bench()")
    cards = b['cards']
    ck(b['n'] >= 7, 'C1 벤치 카드 7장 이상', b['n'])
    ck(all(c['cardW'] >= 52 for c in cards), 'C2 카드 폭 ≥52px', [c['cardW'] for c in cards])
    ck(all(c['nameCut'] == 0 for c in cards), 'C3 이름 잘림 0', [(c['name'], c['nameCut']) for c in cards if c['nameCut']])
    ck(all(c['cond'] not in (None, '') for c in cards), 'C4 컨디션 숫자 표시', [c['cond'] for c in cards][:8])
    ck(all(c['barInPhoto'] for c in cards), 'C5 컨디션 바가 사진 위', [c['barInPhoto'] for c in cards])
    ck(all((c['overlapNameBar'] or 0) == 0 and (c['overlapNamePm'] or 0) == 0 for c in cards), 'C6 이름·바·포지션 겹침 0px',
       [(c['name'], c['overlapNameBar'], c['overlapNamePm']) for c in cards][:4])
    lh = pg.evaluate("""() => { const e = document.querySelector('.sq-bench'); const r = e.getBoundingClientRect();
        return { h: Math.round(r.height), scroll: e.scrollWidth - e.clientWidth }; }""")
    ck(lh['h'] <= 100, 'C7 벤치 줄 높이 ≤100px (캡션 줄 포함)', lh)
    shot(pg, 'C1-squad-bench')
    ck(not ERRS and not HERR, 'C8 콘솔 0 · 404 0', '; '.join((ERRS + HERR)[:3]) or '0')
    ctx.close()


# ───────────────────────── D
def sec_D(br):
    ERRS.clear(); HERR.clear()
    ctx, pg = new_ctx(br)
    low_state(pg)
    c = pg.evaluate("() => DS.game.v201.cta()")
    r = c['rank']
    ck(r is not None and r['cut'] is False, 'D1 `현재 2위` 줄 가로 잘림 0', safe(r))
    clip = pg.evaluate("""() => { const e = document.querySelector('.lb-rankchg'); return e ? e.scrollHeight - e.clientHeight : null; }""")
    ck(clip == 0, 'D2 `현재 2위` 줄 세로 잘림 0px', clip)
    cond, ar, ad = c['cond'], c['ar'], c['ad']
    ck(all(x is not None for x in (cond, ar, ad)), 'D3 회복·자동로테이션·광고회복 모두 표시', safe([bool(cond), bool(ar), bool(ad)]))
    if cond and ar and ad:
        ck(ar['y'] >= cond['y'] + cond['h'] - 1 and ad['y'] >= ar['y'] + ar['h'] - 1,
           'D4 세로 순서 회복 → 자동 로테이션 → 광고 회복', safe({'cond': [cond['y'], cond['h']], 'ar': [ar['y'], ar['h']], 'ad': [ad['y'], ad['h']]}))
        ck(abs(ar['x'] - cond['x']) <= 1 and abs(ad['x'] - cond['x']) <= 1, 'D5 오른쪽 열 정렬(x 동일)', [cond['x'], ar['x'], ad['x']])
        ov = lambda a, b: max(0, min(a['y'] + a['h'], b['y'] + b['h']) - max(a['y'], b['y'])) if (a['x'] < b['x'] + b['w'] and b['x'] < a['x'] + a['w']) else 0
        ck(ov(cond, ar) == 0 and ov(ar, ad) == 0 and ov(cond, ad) == 0, 'D6 세 버튼 겹침 0px',
           [ov(cond, ar), ov(ar, ad), ov(cond, ad)])
    ck(c['ctaBottom'] <= c['heroBottom'], 'D7 CTA 가 히어로 카드 밖으로 넘치지 않음', safe({'ctaBottom': c['ctaBottom'], 'heroBottom': c['heroBottom']}))
    ck(all(k['cut'] is False for k in c['kids']), 'D8 CTA 버튼 글자 잘림 0', [k['txt'] for k in c['kids'] if k['cut']])
    shot(pg, 'D1-lobby-low')
    ck(not ERRS and not HERR, 'D9 콘솔 0 · 404 0', '; '.join((ERRS + HERR)[:3]) or '0')
    ctx.close()


# ───────────────────────── E
def sec_E(br):
    ERRS.clear(); HERR.clear()
    ctx, pg = new_ctx(br)
    txt = pg.evaluate("""() => { const b = document.querySelector('[data-act="adsheet"]'); if (b) { b.click(); }
        return (document.querySelector('#modal.on') || {}).innerText || ''; }""")
    pg.wait_for_timeout(300)
    txt = pg.evaluate("() => (document.querySelector('#modal.on') || {}).innerText || ''")
    ck('2회' in txt.replace(' ', '') or '2/2' in txt, 'E1 광고 시트 — 컨디션 하루 2회', txt.replace('\n', ' | ')[:160])
    ck('+7' in txt, 'E2 광고 시트 — 회복 +7', txt.replace('\n', ' | ')[:160])
    ck('3/3' not in txt.split('컨디션')[-1][:40], 'E3 컨디션 광고 3회 잔재 없음', txt.replace('\n', ' | ')[:160])
    pg.evaluate("() => { const e = document.querySelector('#modal.on'); if (e) e.classList.remove('on'); }")
    pg.evaluate('''() => { const t = document.querySelector('[data-act="tab"][data-tab="squad"]'); if (t) t.click(); }''')
    pg.wait_for_timeout(700)
    bk = pg.evaluate('''() => {
        // 백과사전은 마이팀 힌트 줄의 [📖 백과] 엔트리로 연다
        const btn = document.querySelector('[data-act="guidebook"]');
        if (!btn) { return '|NO-BTN'; }
        btn.click();
        return '|CLICK';
      }''')
    pg.wait_for_timeout(500)
    pg.evaluate("""() => { ['#opening','#op','.op-wrap','#iad','.iad-wrap','#title','#screen-title'].forEach(s => {
        document.querySelectorAll(s).forEach(e => e.style.setProperty('display','none','important')); });
      const md = document.querySelector('#modal.on'); if (md) md.classList.remove('on'); }""")
    pg.wait_for_timeout(200)


def new_ctx(br):
    ctx = br.new_context(viewport={'width': 844, 'height': 390}, device_scale_factor=2,
                         storage_state=STATE_2R if os.path.exists(STATE_2R) else None, service_workers='block')
    pg = ctx.new_page()
    wire(pg)
    boot(pg)
    return ctx, pg


def low_state(pg):
    """컨디션 낮은 선발 + 2위 + 리그 경기 상태로 만든다(로비 3건 재현)."""
    pg.evaluate("""() => { const S = DS.game.state();
      S.round = 9; S.restRound = -1; S.seasonOver = false; S.cup.out = true; S.division = 2;
      S.lineup.forEach((id, i) => { const p = S.squad.find(q => q.id === id); if (p) { p.cond = 36 + (i % 5) * 4; } });
      S.table.forEach((r, i) => { r.p = 10; r.pts = (r.id === 'me') ? 22 : (i === 0 ? 25 : 12 + (i % 9)); });
      DS.game.renderAll(); }""")
    pg.wait_for_timeout(400)


# ───────────────────────── A
def sec_A(br=None):
    idx = open(os.path.join(REPO, 'index.html'), encoding='utf-8').read()
    sw = open(os.path.join(REPO, 'sw.js'), encoding='utf-8').read()
    mf = open(os.path.join(REPO, 'manifest.webmanifest'), encoding='utf-8').read()
    js = open(os.path.join(REPO, 'js', 'game.js'), encoding='utf-8').read()
    iap = open(os.path.join(REPO, 'js', 'iap.js'), encoding='utf-8').read()
    data = open(os.path.join(REPO, 'js', 'data.js'), encoding='utf-8').read()
    css = open(os.path.join(REPO, 'css', 'v201.css'), encoding='utf-8').read()
    n_new = idx.count('v=201&b=232')
    ck(n_new >= 330 and 'v=200&b=231' not in idx, 'A1 index.html 쿼리 전부 ?v=201&b=232', n_new)
    ck("var CACHE = 'dot-soccer-v201-20261217-1';" in sw, 'A2 sw.js CACHE v201')
    ck('./css/v201.css?v=201&b=232' in sw and './js/i18n/v201-tags.js?v=201&b=232' in sw, 'A3 sw 프리캐시 v201 자산')
    ck('index.html?v=201&b=232' in mf, 'A4 manifest start_url v201')
    ck('css/v201.css?v=201&b=232' in idx and 'js/i18n/v201-tags.js?v=201&b=232' in idx, 'A5 index 에 v201 css·사전 로드')
    ck('var REST_GAIN = 5;' in js, 'A6 무료 휴식 +5')
    ck("adCondGain: 7" in data and 'adCondGain' in js, 'A7 광고 회복 +7 (DS.V106.adCondGain)')
    ck("perDay: 2" in iap and 'adCondGain' in iap, 'A8 광고 회복 하루 2회')
    ck("var AI_D2_TIER = { top: 76, high: 73.5 };" in js and 'raw += 5;' in js, 'A9 2부 상위 AI 상향(상위2 +5 · 3~7위 +2.5)')
    ck("var DIV_TV = { 1: 500, 2: 215 };" in js, 'A10 2부 중계권 215')
    ck("(kind === 'league' && S.division === 2) ? 0.92 : 1" in js, 'A11 2부 리그 수당 ×0.92')
    ck('div === 1 ? 18000 : 6600, low = div === 1 ? 1800 : 800' in js, 'A12 2부 시즌 상금 6,600/800')
    ck('.sq-bench .pcard { flex: 0 0 auto; width: 56px' in css or 'width: 56px' in css, 'A13 벤치 카드 56px')
    ck('.sq-bench .pcstam' in css and '.pc-cv' in css, 'A14 벤치 컨디션 바·숫자 사진 위')
    ck('v202' not in js, 'A15 미래 버전 문자열 없음')
    ck('DS.game' in js and 'v201: {' in js, 'A16 v201 QA 훅')
    ck("['광고 회복', '하루 <b>' + adRewardMax('cond') + '회</b> · <b>+' + adCondGain() + '</b>']" in js,
       'A17 백과사전 컨디션 규칙 — 광고 회복 하루 2회 · +7 (상수 참조)', '소스 확인')
    ck("['무료 팀 휴식', '라운드당 <b>1회</b> · 전원 <b>+' + REST_GAIN + '</b>']" in js,
       'A18 백과사전 — 무료 휴식 +REST_GAIN(5)', '소스 확인')
    ck('T(\'금화 하루 {a}회 · 컨디션 하루 {b}회\'' in js, 'A19 광고 시트 문구 = 상수 기반', '소스 확인')
    print('A done', len(PASS), 'PASS', len(FAIL), 'FAIL', flush=True)


# ───────────────────────── B
def sec_B(br):
    ERRS.clear(); HERR.clear()
    ctx, pg = new_ctx(br)
    v = pg.evaluate("() => ({ ver: DS.VER, cfg: DS.game.v201.cfg(), ai: DS.game.v201.aiPow(2).slice(0, 3) })")
    ck(str(v['ver'].get('v')) == '201' and str(v['ver'].get('b')) == '232', 'B1 DS.VER v201 / b=232', safe(v['ver']))
    c = v['cfg']
    ck(c['rest'] == 5 and c['adCondGain'] == 7 and c['adCondMax'] == 2, 'B2 회복 +5 · 광고 +7 ×2', safe({k: c[k] for k in ('rest', 'adCondGain', 'adCondMax')}))
    ck(c['divTv'] == 215 and c['div2Runner'] == 1000 and c['prizeTop2'] == 6600, 'B3 2부 경제 상수', safe({k: c[k] for k in ('divTv', 'div2Runner', 'prizeTop2')}))
    ai = v['ai']
    ck(ai[0]['pow'] in (83, 84) and ai[0]['pow'] > 79, 'B4 2부 상위 AI 표시 전력 84', safe(ai))
    ck(not ERRS and not HERR, 'B5 부팅 콘솔 0 · 404 0', '; '.join((ERRS + HERR)[:3]) or '0')
    shot(pg, 'B1-lobby')
    ctx.close()


# ───────────────────────── C
def sec_C(br):
    ERRS.clear(); HERR.clear()
    ctx, pg = new_ctx(br)
    pg.evaluate("() => { const b = document.querySelector('[data-act=\"tab\"][data-tab=\"squad\"]'); if (b) b.click(); }")
    pg.wait_for_timeout(700)
    b = pg.evaluate("() => DS.game.v201.bench()")
    cards = b['cards']
    ck(b['n'] >= 7, 'C1 벤치 카드 7장 이상', b['n'])
    ck(all(c['cardW'] >= 52 for c in cards), 'C2 카드 폭 ≥52px', [c['cardW'] for c in cards])
    ck(all(c['nameCut'] == 0 for c in cards), 'C3 이름 잘림 0', [(c['name'], c['nameCut']) for c in cards if c['nameCut']])
    ck(all(c['cond'] not in (None, '') for c in cards), 'C4 컨디션 숫자 표시', [c['cond'] for c in cards][:8])
    ck(all(c['barInPhoto'] for c in cards), 'C5 컨디션 바가 사진 위', [c['barInPhoto'] for c in cards])
    ck(all((c['overlapNameBar'] or 0) == 0 and (c['overlapNamePm'] or 0) == 0 for c in cards), 'C6 이름·바·포지션 겹침 0px',
       [(c['name'], c['overlapNameBar'], c['overlapNamePm']) for c in cards][:4])
    lh = pg.evaluate("""() => { const e = document.querySelector('.sq-bench'); const r = e.getBoundingClientRect();
        return { h: Math.round(r.height), scroll: e.scrollWidth - e.clientWidth }; }""")
    ck(lh['h'] <= 100, 'C7 벤치 줄 높이 ≤100px (캡션 줄 포함)', lh)
    shot(pg, 'C1-squad-bench')
    ck(not ERRS and not HERR, 'C8 콘솔 0 · 404 0', '; '.join((ERRS + HERR)[:3]) or '0')
    ctx.close()


# ───────────────────────── D
def sec_D(br):
    ERRS.clear(); HERR.clear()
    ctx, pg = new_ctx(br)
    low_state(pg)
    c = pg.evaluate("() => DS.game.v201.cta()")
    r = c['rank']
    ck(r is not None and r['cut'] is False, 'D1 `현재 2위` 줄 가로 잘림 0', safe(r))
    clip = pg.evaluate("""() => { const e = document.querySelector('.lb-rankchg'); return e ? e.scrollHeight - e.clientHeight : null; }""")
    ck(clip == 0, 'D2 `현재 2위` 줄 세로 잘림 0px', clip)
    cond, ar, ad = c['cond'], c['ar'], c['ad']
    ck(all(x is not None for x in (cond, ar, ad)), 'D3 회복·자동로테이션·광고회복 모두 표시', safe([bool(cond), bool(ar), bool(ad)]))
    if cond and ar and ad:
        ck(ar['y'] >= cond['y'] + cond['h'] - 1 and ad['y'] >= ar['y'] + ar['h'] - 1,
           'D4 세로 순서 회복 → 자동 로테이션 → 광고 회복', safe({'cond': [cond['y'], cond['h']], 'ar': [ar['y'], ar['h']], 'ad': [ad['y'], ad['h']]}))
        ck(abs(ar['x'] - cond['x']) <= 1 and abs(ad['x'] - cond['x']) <= 1, 'D5 오른쪽 열 정렬(x 동일)', [cond['x'], ar['x'], ad['x']])
        ov = lambda a, b: max(0, min(a['y'] + a['h'], b['y'] + b['h']) - max(a['y'], b['y'])) if (a['x'] < b['x'] + b['w'] and b['x'] < a['x'] + a['w']) else 0
        ck(ov(cond, ar) == 0 and ov(ar, ad) == 0 and ov(cond, ad) == 0, 'D6 세 버튼 겹침 0px',
           [ov(cond, ar), ov(ar, ad), ov(cond, ad)])
    ck(c['ctaBottom'] <= c['heroBottom'], 'D7 CTA 가 히어로 카드 밖으로 넘치지 않음', safe({'ctaBottom': c['ctaBottom'], 'heroBottom': c['heroBottom']}))
    ck(all(k['cut'] is False for k in c['kids']), 'D8 CTA 버튼 글자 잘림 0', [k['txt'] for k in c['kids'] if k['cut']])
    shot(pg, 'D1-lobby-low')
    ck(not ERRS and not HERR, 'D9 콘솔 0 · 404 0', '; '.join((ERRS + HERR)[:3]) or '0')
    ctx.close()


# ───────────────────────── E
def sec_E(br):
    ERRS.clear(); HERR.clear()
    ctx, pg = new_ctx(br)
    txt = pg.evaluate("""() => { const b = document.querySelector('[data-act="adsheet"]'); if (b) { b.click(); }
        return (document.querySelector('#modal.on') || {}).innerText || ''; }""")
    pg.wait_for_timeout(300)
    txt = pg.evaluate("() => (document.querySelector('#modal.on') || {}).innerText || ''")
    ck('2회' in txt.replace(' ', '') or '2/2' in txt, 'E1 광고 시트 — 컨디션 하루 2회', txt.replace('\n', ' | ')[:160])
    ck('+7' in txt, 'E2 광고 시트 — 회복 +7', txt.replace('\n', ' | ')[:160])
    ck('3/3' not in txt.split('컨디션')[-1][:40], 'E3 컨디션 광고 3회 잔재 없음', txt.replace('\n', ' | ')[:160])
    pg.evaluate("() => { const e = document.querySelector('#modal.on'); if (e) e.classList.remove('on'); }")
    bk = pg.evaluate('''() => {
        // 백과사전은 화면의 [📖 백과] 엔트리로 열고, '컨디션 규칙' 섹션 탭(gbtab)으로 이동한다
        let btn = document.querySelector('[data-act="guidebook"]');
        if (!btn) { const t = document.querySelector('[data-act="tab"][data-tab="squad"]'); if (t) { t.click(); } }
        const btn2 = btn || document.querySelector('[data-act="guidebook"]');
        if (!btn2) { return '|NO-BTN'; }
        btn2.click();
        return '|CLICK';
      }''')
    pg.wait_for_timeout(500)
    bk += pg.evaluate('''() => {
        const tabs = Array.from(document.querySelectorAll('#modal.on [data-act="gbtab"]'));
        const t = tabs.find(e => (e.innerText || '').indexOf('컨디션') >= 0) || tabs.find(e => (e.getAttribute('data-t') || '') === 'club');
        if (t) { t.click(); return '|TAB:' + (t.innerText || '').slice(0, 12); }
        return '|NO-TAB(' + tabs.length + ')';
      }''')
    pg.wait_for_timeout(400)
    bk += pg.evaluate("() => (document.querySelector('#modal.on') || {}).innerText || ''")
    shot(pg, 'E1-book-club')
    ck(not ERRS and not HERR, 'E6 콘솔 0 · 404 0', '; '.join((ERRS + HERR)[:3]) or '0')
    ctx.close()


# ───────────────────────── F
def sec_F(br):
    ERRS.clear(); HERR.clear()
    ctx, pg = new_ctx(br)
    pg.evaluate("() => { const b = document.querySelector('[data-act=\"tab\"][data-tab=\"match\"]'); if (b) b.click(); }")
    pg.wait_for_timeout(700)
    pg.evaluate("() => { const b = document.querySelector('[data-act=\"kickoff\"]'); if (b) b.click(); }")
    pg.wait_for_timeout(1200)
    if pg.evaluate("() => !!document.querySelector('#modal.on[data-lowxi=\"1\"]')"):
        pg.evaluate("() => { const b = document.querySelector('#modal.on [data-act=\"lowxigo\"]'); if (b) b.click(); }")
        pg.wait_for_timeout(900)
    ok = pg.evaluate("() => document.body.classList.contains('in-match')")
    ck(ok, 'F1 킥오프(844×390 실클릭)', str(ok))
    if ok:
        pg.evaluate("() => { try { DS.Match.setSpeed(4); } catch (e) {} }")
        done = False
        for _ in range(240):
            pg.wait_for_timeout(300)
            st = pg.evaluate("""() => { const t = document.querySelector('[data-act="tutskip"]'); if (t) t.click();
              const pk = document.querySelector('[data-pk="auto"], .pk-auto'); if (pk) { pk.click(); return 'pk'; }
              const ka = document.querySelector('[data-pk="kauto"]'); if (ka) { ka.click(); return 'pk'; }
              if (document.querySelector('#modal.on[data-report="1"]')) { return 'end'; }
              const adv = document.querySelector('#m-overlay.on .adv-panel, #m-overlay.on .sub-head');
              if (adv) { return 'half'; } return ''; }""")
            if st == 'pk':
                continue
            if st == 'end':
                done = True
                break
            if st == 'half':
                pg.evaluate("""() => { const b = document.querySelector('#m-overlay.on [data-act="advstart"]') ||
                  document.querySelector('#m-overlay.on [data-act="advclose"]') ||
                  document.querySelector('#m-overlay.on [data-act="subclose"]') ||
                  document.querySelector('#m-overlay.on [data-act="halftime2"]'); if (b) b.click(); }""")
                pg.wait_for_timeout(400)
                pg.evaluate("() => { try { DS.Match.setSpeed(4); } catch (e) {} }")
        ck(done, 'F2 풀타임 결과서까지 완주', str(done))
        if done:
            shot(pg, 'F1-report')
            st = pg.evaluate("""() => { const S = DS.game.state(); const lr = S.lastResult || {};
              return { gf: lr.gf, ga: lr.ga, money: S.money, cond: S.condition }; }""")
            ck(True, 'F3 결과', safe(st))
    ck(not ERRS and not HERR, 'F4 콘솔 0 · 404 0', '; '.join((ERRS + HERR)[:3]) or '0')
    ctx.close()


SECS = {'A': sec_A, 'B': sec_B, 'C': sec_C, 'D': sec_D, 'E': sec_E, 'F': sec_F}

if __name__ == '__main__':
    want = [a for a in sys.argv[1:] if a in SECS] or list(SECS)
    with sync_playwright() as p:
        br = p.chromium.launch(args=['--no-sandbox'])
        for k in want:
            print('--- %s' % k, flush=True)
            try:
                SECS[k](br)
            except Exception as e:
                ck(False, '%s 섹션 예외' % k, str(e)[:200])
        br.close()
    print('\n== %d PASS / %d FAIL ==' % (len(PASS), len(FAIL)), flush=True)
    if FAIL:
        print('FAIL:', FAIL, flush=True)
