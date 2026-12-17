#!/usr/bin/env python3
"""v205 검증 — 마이팀 커스텀 전술 카드 6개 언어 손번역 · 회복 시트 하단 가림 해소.

  python3 scripts/v205_check.py            # 전체 (A~F)
  python3 scripts/v205_check.py A C        # 섹션 지정

A 정적 — index 쿼리 ?v=205&b=236 · sw CACHE · manifest · v205.css/v205-tags.js · 코드 앵커
B 부팅 — 콘솔 0 · 404 0 · DS.VER 205/236
C 커스텀 전술 카드 — 6개 언어 한글 0 · 잘림 0 · 기계번역 잔재 0 · 축/프리셋 값
D 카드 실클릭 — 프리셋 · 저장 · 불러오기 · 슬라이더(ko·en)
E 회복 시트 — 6개 언어: 처음 열었을 때 마지막 안내 줄까지 완전히 보임 · 목록 끝 스크롤 마지막 줄 ·
  하단 고정 바 겹침 0
F 실경기 — 844×390 리그 1라운드 완주 · 콘솔 0 · 404 0
"""
import os, sys, json, re, functools, http.server, socketserver, threading
os.environ.setdefault('LD_LIBRARY_PATH', '/workspace/.libs/root/usr/lib/x86_64-linux-gnu:/workspace/.libs/root/lib/x86_64-linux-gnu')
from playwright.sync_api import sync_playwright

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PORT = int(os.environ.get('DS_PORT', '9881'))
OUT = os.environ.get('OUT', '/workspace/downloads/v205-live')
STATE = '/workspace/downloads/v189/state-2r.json'
Q = '?v=205&b=236'
os.makedirs(OUT, exist_ok=True)
PASS, FAIL = [], []
SECTIONS = [s.upper() for s in sys.argv[1:]] or ['A', 'B', 'C', 'D', 'E', 'F']
HANGUL = re.compile('[\uac00-\ud7a3]')
LANGS = ['en', 'ja', 'zh-TW', 'vi', 'es', 'pt']
# v204까지 기계번역으로 새어 나오던 말들 — v205에서 하나도 남지 않아야 한다
BAD = {
    'en': ['Lateral deployment', 'defensive line height', 'blank space', 'One touch preset', 'custom tactics instruction'],
    'ja': ['選手費逆襲', '空のカーン', '出版物', '圧迫強度'],
    'zh-TW': ['橫向部署比例', '匹配引擎集成', '手術', '一鍵預設'],
    'vi': ['báo chí cao', 'khoảng trống', 'Tích hợp công cụ', 'triển khai bên'],
    'es': ['prensa alta', 'espacio en blanco', 'Proporción de despliegue', 'Preajuste de un toque'],
    'pt': ['alta pressão', 'espaço em branco', 'Proporção de implantação', 'Predefinição de um toque']
}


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


def wire(pg, errs, herr):
    pg.on('console', lambda m: errs.append('console.' + m.type + ': ' + m.text[:180]) if m.type == 'error' else None)
    pg.on('pageerror', lambda e: errs.append('pageerror: ' + str(e)[:180]))
    pg.on('response', lambda r: herr.append('%d %s' % (r.status, r.url)) if r.status >= 400 and 'favicon' not in r.url else None)


def boot(pg, lang='ko', state=True):
    pg.goto(BASE + 'index.html' + Q + '&lang=' + lang + '&unlock=1', wait_until='load')
    pg.wait_for_timeout(900)
    pg.evaluate("() => { const b = document.querySelector('#title-start'); if (b) b.click(); }")
    pg.wait_for_timeout(1400)
    for sel in ('.iad-skip', '#op-skip', '#op-skip2'):
        pg.evaluate("(s) => { const b = document.querySelector(s); if (b) b.click(); }", sel)
        pg.wait_for_timeout(320)
    for _ in range(6):
        st = pg.evaluate("""() => { const e = document.querySelector('#modal.on'); if (!e) { return ''; }
          const c = e.querySelector('[data-act="closemodal"], .st-next, .sheet-x'); if (c) { c.click(); return 'x'; }
          e.classList.remove('on'); return 'n'; }""")
        pg.wait_for_timeout(200)
        if not st:
            break
    pg.evaluate("""() => { ['#opening','#op','.op-wrap','#op-card','#iad','.iad-wrap','#title','#screen-title'].forEach(s => {
        document.querySelectorAll(s).forEach(e => e.style.setProperty('display','none','important')); });
      const sec = document.querySelector('#m-sec'); if (sec) { sec.classList.remove('on'); sec.style.setProperty('display','none','important'); } }""")
    pg.wait_for_timeout(280)


def open_ctac(pg):
    pg.evaluate("() => { const b = document.querySelector('[data-act=\"tab\"][data-tab=\"squad\"]') || document.querySelector('[data-tab=\"squad\"]'); if (b) b.click(); }")
    pg.wait_for_timeout(750)
    pg.evaluate("() => { const b = document.querySelector('[data-act=\"sqpane\"][data-k=\"tac\"]'); if (b) b.click(); }")
    pg.wait_for_timeout(600)


def open_cond(pg):
    pg.evaluate("""() => { const S = DS.game.state(); S.squad.forEach(p => { p.cond = 25; });
      S.lineup.forEach(id => { const p = S.squad.find(q => q.id === id); if (p) { p.cond = 25; } });
      if (S.squad[0]) { S.squad[0].cond = 12; }
      DS.game.renderAll(); }""")
    pg.wait_for_timeout(450)
    pg.evaluate("() => { try { DS.game.act('kickoff'); } catch (e) {} }")
    pg.wait_for_timeout(1100)


CTAC = """() => {
  const card = document.querySelector('#screen-squad .sq-ctac');
  if (!card) { return null; }
  const leaf = Array.from(card.querySelectorAll('*')).filter(e => e.children.length === 0 && (e.innerText || '').trim());
  const cut = [];
  leaf.forEach(e => { const cs = getComputedStyle(e);
    if (e.scrollWidth > e.clientWidth + 1 && e.clientWidth > 0 && cs.overflow !== 'visible') {
      cut.push({ t: (e.innerText || '').trim().slice(0, 34), sw: e.scrollWidth, cw: e.clientWidth }); } });
  card.querySelectorAll('[title],[aria-label]').forEach(e => { ['title', 'aria-label'].forEach(a => {
    const v = e.getAttribute(a); if (v) { const sw = v.length; if (e.scrollWidth > e.clientWidth + 1 && e.clientWidth > 0) {} } }); });
  return { texts: leaf.map(e => (e.innerText || '').trim()), cut: cut,
           rows: Array.from(card.querySelectorAll('.ctac-row')).map(r => {
             const lb = r.querySelector('.ctac-lb'), v = r.querySelector('.ctac-lb b');
             const sp = r.querySelector('.ctac-lb span');
             return { name: sp ? sp.innerText.trim() : null, val: v ? v.innerText.trim() : null,
                      spCut: !!(sp && sp.scrollWidth > sp.clientWidth + 1) }; }),
           pres: Array.from(card.querySelectorAll('.ctac-pre-btn')).map(b => ({ t: b.innerText.trim(), sw: b.scrollWidth, cw: b.clientWidth })),
           men: Array.from(card.querySelectorAll('.ctac-men-seg button')).map(b => ({ t: b.innerText.trim(), sw: b.scrollWidth, cw: b.clientWidth })),
           slot: Array.from(card.querySelectorAll('.ctac-slot')).map(s => s.innerText.split(String.fromCharCode(10)).join(' | ')),
           attrs: Array.from(card.querySelectorAll('[title],[aria-label]')).map(e => (e.getAttribute('title') || e.getAttribute('aria-label'))).slice(0, 30),
           head: (card.querySelector('.card-head') || {}).innerText || '' };
}"""

COND = """() => {
  const sh = document.querySelector('#modal.on .sheet.cond-gate') || document.querySelector('#modal.on .sheet');
  if (!sh) { return null; }
  const body = sh.querySelector('.sheet-body'), foot = sh.querySelector('.sheet-foot');
  const list = sh.querySelector('.ct-list');
  const R = (e) => { const r = e.getBoundingClientRect(); return { top: Math.round(r.top), bottom: Math.round(r.bottom), h: Math.round(r.height) }; };
  const inside = (e, a) => { const r = e.getBoundingClientRect(), b = a.getBoundingClientRect();
    return r.top >= b.top - 0.6 && r.bottom <= b.bottom + 0.6; };
  const statics = Array.from(body.querySelectorAll('*')).filter(e => e.children.length === 0 && (e.innerText || '').trim())
    .filter(e => !(list && (list === e || list.contains(e))));
  const cutStatic = statics.filter(e => !inside(e, body)).map(e => ({ t: (e.innerText || '').trim().slice(0, 40), r: R(e) }));
  const rows = list ? Array.from(list.querySelectorAll('.ct-row')) : [];
  const lastRow = rows.length ? rows[rows.length - 1] : null;
  const out = {
    body: R(body), foot: R(foot), list: list ? R(list) : null,
    bodyScroll: { st: body.scrollTop, sh: body.scrollHeight, ch: body.clientHeight },
    hasGate: !!sh.classList.contains('cond-gate'),
    statics: statics.map(e => ({ t: (e.innerText || '').trim().slice(0, 46), bottom: Math.round(e.getBoundingClientRect().bottom) })),
    cutStatic: cutStatic,
    listScroll: list ? { st: list.scrollTop, sh: list.scrollHeight, ch: list.clientHeight } : null,
    listMore: list ? list.classList.contains('ct-more') : null,
    rows: rows.length,
    lastRowInList: (list && lastRow) ? inside(lastRow, list) : null,
    overlapFoot: Math.max(0, Math.round(body.getBoundingClientRect().bottom - foot.getBoundingClientRect().top)),
    text: body.innerText.split(String.fromCharCode(10)).filter(x => x.trim())
  };
  return out;
}"""

with sync_playwright() as pw:
    br = pw.chromium.launch(args=['--disable-dev-shm-usage'])

    # ── A 정적 ──────────────────────────────────────────────
    if want('A'):
        idx = open(os.path.join(REPO, 'index.html'), encoding='utf-8').read()
        sw = open(os.path.join(REPO, 'sw.js'), encoding='utf-8').read()
        mf = open(os.path.join(REPO, 'manifest.webmanifest'), encoding='utf-8').read()
        gm = open(os.path.join(REPO, 'js/game.js'), encoding='utf-8').read()
        tags = open(os.path.join(REPO, 'js/i18n/v205-tags.js'), encoding='utf-8').read()
        css = open(os.path.join(REPO, 'css/v205.css'), encoding='utf-8').read()
        n = idx.count('?v=205&b=236')
        ck(n >= 330 and '?v=204&b=235' not in idx, 'A1 index 쿼리 ?v=205&b=236', n)
        ck('js/i18n/v205-tags.js?v=205&b=236' in idx and
           idx.index('v205-tags.js') > idx.index('v204-tags.js'), 'A2 v205-tags.js 가 v204-tags 뒤에 로드')
        ck('css/v205.css?v=205&b=236' in idx and idx.index('v205.css') > idx.index('v204.css'), 'A3 v205.css 가 v204.css 뒤에 로드')
        ck("CACHE = 'dot-soccer-v205-20261217-1'" in sw, 'A4 sw CACHE v205')
        ck("'./js/i18n/v205-tags.js?v=205&b=236'" in sw and "'./css/v205.css?v=205&b=236'" in sw, 'A5 sw 프리캐시 2줄')
        ck('?v=205&b=236' in mf and '?v=204' not in mf, 'A6 manifest start_url v205')
        ck("esc(T('커스텀 전술 지시'))" in gm and "esc(T('경기 엔진 연동'))" in gm, 'A7 카드 머리 T() 화')
        ck("esc(T(r.name))" in gm and "esc(T(r.opts[cur]))" in gm, 'A8 3축 라벨·값 T() 화')
        ck("esc(T('원터치 프리셋'))" in gm and "esc(T(r.name)) + '</button>'" in gm, 'A9 프리셋 라벨 T() 화')
        ck("esc(T('빈 칸'))" in gm and "'슬롯 {n}에 지금 전술 저장'" in gm, 'A10 저장칸 문구 T() 화')
        ck("'narrow cond-gate'" in gm and "cond-gate .ct-list" in css, 'A11 회복 시트 cond-gate 레이아웃')
        ck("T('경기에 뛴 선수만 감소" in gm and "esc(T('지친 선수 {n}명'" in gm, 'A12 시트 안내 줄 정리·지친 선수 N명 T() 화')
        ck(tags.count("'en':") + tags.count("en:") >= 20 and tags.count("'zh-TW'") >= 20, 'A13 v205-tags.js 6개 언어 손번역', len([l for l in tags.split('\n') if l.strip().startswith("'")]))
        ck(len(PASS) and not FAIL, 'A 정적 종합', '%d PASS' % len(PASS))

    # ── C 커스텀 전술 카드 6개 언어 ───────────────────────────
    if want('C'):
        for L in LANGS:
            errs, herr = [], []
            ctx = br.new_context(viewport={'width': 844, 'height': 390}, device_scale_factor=2,
                                 storage_state=STATE, service_workers='block')
            pg = ctx.new_page()
            wire(pg, errs, herr)
            boot(pg, L)
            open_ctac(pg)
            d = pg.evaluate(CTAC)
            if not d:
                ck(False, 'C-%s 카드 표시' % L, 'sq-ctac 없음')
                ctx.close()
                continue
            hangul = [t for t in d['texts'] + d['attrs'] if HANGUL.search(t or '')]
            bad = [b for b in BAD[L] if any(b.lower() in (t or '').lower() for t in d['texts'])]
            cut = d['cut'] + [{'t': r['name'], 'cls': 'label'} for r in d['rows'] if r['spCut']] + \
                  [{'t': p['t'], 'sw': p['sw'], 'cw': p['cw']} for p in d['pres'] if p['sw'] > p['cw'] + 1] + \
                  [{'t': m['t'], 'sw': m['sw'], 'cw': m['cw']} for m in d['men'] if m['sw'] > m['cw'] + 1]
            ck(not hangul, 'C1-%s 카드 한글 0' % L, safe(hangul[:4]))
            ck(not bad, 'C2-%s 기계번역 잔재 0' % L, safe(bad))
            ck(not cut, 'C3-%s 말줄임/잘림 0' % L, safe(cut[:4]))
            pg.screenshot(path=os.path.join(OUT, 'v205-C1-ctac-%s.png' % L.replace('/', '')))
            el = pg.query_selector('#screen-squad .sq-ctac')
            if el:
                try:
                    el.screenshot(path=os.path.join(OUT, 'v205-C2-card-%s.png' % L.replace('/', '')))
                except Exception:
                    pass
            print('   %s rows=%s pres=%s men=%s' % (L, safe(d['rows']), safe([p['t'] for p in d['pres']]), safe([m['t'] for m in d['men']])), flush=True)
            print('   %s slot=%s head=%s' % (L, safe(d['slot']), safe(d['head'].replace('\n', ' | '))), flush=True)
            ck(not errs and not herr, 'C4-%s 콘솔 0 · 404 0' % L, '; '.join((errs + herr)[:3]) or '0')
            ctx.close()

    # ── D 카드 실클릭(ko·en) ─────────────────────────────────
    if want('D'):
        for L in ('ko', 'en'):
            errs, herr = [], []
            ctx = br.new_context(viewport={'width': 844, 'height': 390}, device_scale_factor=2,
                                 storage_state=STATE, service_workers='block')
            pg = ctx.new_page()
            wire(pg, errs, herr)
            boot(pg, L)
            open_ctac(pg)

            def toast_text():
                pg.wait_for_timeout(420)
                return pg.evaluate("() => { const t = document.getElementById('toast'); return { on: !!(t && t.classList.contains('on')), t: t ? t.innerText.trim() : '' }; }")

            # 프리셋 [하이프레스] 실클릭
            pg.evaluate("""() => { const b = document.querySelector('#screen-squad .ctac-pre-btn[data-k="high"]'); if (b) b.click(); }""")
            t1 = toast_text()
            st1 = pg.evaluate("() => JSON.parse(JSON.stringify(DS.game.state().ctac))")
            ck(t1['on'] and (L == 'ko' or not HANGUL.search(t1['t'] or '')), 'D1-%s 프리셋 클릭 토스트' % L, safe(t1))
            ck(st1['line'] == 75 and st1['press'] == 100 and st1['wide'] == 50, 'D2-%s 하이프레스 값 적용' % L, safe(st1))
            pg.screenshot(path=os.path.join(OUT, 'v205-D1-preset-%s.png' % L))
            # 💾 저장
            pg.evaluate("() => { const b = document.querySelector('#screen-squad .ctac-sv-btn[data-act=\"ctacsave\"]'); if (b) b.click(); }")
            t2 = toast_text()
            ck(t2['on'] and (L == 'ko' or not HANGUL.search(t2['t'] or '')), 'D3-%s 저장 토스트' % L, safe(t2))
            # ↩ 불러오기
            pg.evaluate("() => { const b = document.querySelector('#screen-squad .ctac-sv-btn[data-act=\"ctacload\"]'); if (b) b.click(); }")
            t3 = toast_text()
            ck(t3['on'] and (L == 'ko' or not HANGUL.search(t3['t'] or '')), 'D4-%s 불러오기 토스트' % L, safe(t3))
            # 축 슬라이더 클릭(측면 4단계)
            pg.evaluate("""() => { const b = document.querySelector('#screen-squad .ctac-seg[data-ctac="wide"] button[data-v="75"]'); if (b) b.click(); }""")
            t4 = toast_text()
            st4 = pg.evaluate("() => JSON.parse(JSON.stringify(DS.game.state().ctac))")
            ck(t4['on'] and st4['wide'] == 75, 'D5-%s 측면 슬라이더 클릭 · 값 반영' % L, safe({'toast': t4['t'], 'wide': st4['wide']}))
            # 공격 성향 버튼
            pg.evaluate("""() => { const b = document.querySelector('#screen-squad .ctac-men-seg button[data-v="allout"]'); if (b) b.click(); }""")
            t5 = toast_text()
            st5 = pg.evaluate("() => DS.game.state().touch.mentality")
            ck(t5['on'] and st5 == 'allout', 'D6-%s 공격 성향 버튼 · 값 반영' % L, safe({'toast': t5['t'], 'm': st5}))
            pg.screenshot(path=os.path.join(OUT, 'v205-D2-after-%s.png' % L))
            ck(not errs and not herr, 'D7-%s 콘솔 0 · 404 0' % L, '; '.join((errs + herr)[:3]) or '0')
            ctx.close()

    # ── E 회복 시트 6개 언어 ────────────────────────────────
    if want('E'):
        for L in (['ko'] + LANGS):
            errs, herr = [], []
            ctx = br.new_context(viewport={'width': 844, 'height': 390}, device_scale_factor=2,
                                 storage_state=STATE, service_workers='block')
            pg = ctx.new_page()
            wire(pg, errs, herr)
            boot(pg, L)
            open_cond(pg)
            d = pg.evaluate(COND)
            if not d:
                ck(False, 'E0-%s 회복 시트 표시' % L, '시트 없음')
                ctx.close()
                continue
            pg.screenshot(path=os.path.join(OUT, 'v205-E1-cond-%s.png' % L.replace('/', '')))
            # ① 처음 열었을 때: 목록 밖 글자 줄이 본문 안에 완전히 들어온다
            ck(d['hasGate'], 'E1-%s cond-gate 시트' % L, d['hasGate'])
            ck(not d['cutStatic'], 'E2-%s 초기 상태 글자 줄 잘림 0(마지막 안내 줄 포함)' % L, safe(d['cutStatic'][:3]))
            ck(d['bodyScroll']['sh'] <= d['bodyScroll']['ch'] + 1, 'E3-%s 본문 자체는 스크롤 없음' % L,
               safe(d['bodyScroll']))
            ck(d['overlapFoot'] == 0, 'E4-%s 본문·하단 고정 바 겹침 0' % L, d['overlapFoot'])
            # 목록이 넘치지 않으면 페이드가 남지 않는다(마지막 선수 줄이 흐려지지 않게)
            if d['listScroll'] and d['listScroll']['sh'] <= d['listScroll']['ch'] + 1:
                ck(d['listMore'] is False, 'E4b-%s 목록 안 넘치면 페이드 없음' % L, d['listMore'])
            # ② 목록을 끝까지 내리면 마지막 선수 줄이 완전히 보인다
            pg.evaluate("() => { const l = document.querySelector('#modal .sheet.cond-gate .ct-list'); if (l) l.scrollTop = l.scrollHeight; }")
            pg.wait_for_timeout(520)
            d2 = pg.evaluate(COND)
            ck(d2['lastRowInList'] is True, 'E5-%s 목록 끝 스크롤 마지막 선수 줄 완전히 보임' % L,
               safe({'rows': d2['rows'], 'list': d2['listScroll'], 'last': d2['lastRowInList']}))
            ck(d2['listMore'] is False, 'E6-%s 끝까지 내리면 목록 페이드 없음' % L, d2['listMore'])
            pg.screenshot(path=os.path.join(OUT, 'v205-E2-cond-bottom-%s.png' % L.replace('/', '')))
            # ③ 화면에 한글 0 (비한국어)
            if L != 'ko':
                txt = pg.evaluate("() => document.querySelector('#modal.on').innerText")
                hg = [x for x in txt.split('\n') if HANGUL.search(x)]
                ck(not hg, 'E7-%s 시트 한글 0' % L, safe(hg[:4]))
                # 제목·킥오프 버튼·머리 줄이 로마자로 새지 않았는지(구 'Sun Bal Pyeonggyun …')
                bad_rom = [x for x in txt.split('\n') if re.search(r'(Pyeonggyun|Keondisyeon|Hoebokhago|Kikopeuhal|Sangieoya|Ji Chin Sun|Sun Bal)', x)]
                ck(not bad_rom, 'E7b-%s 시트 로마자 표기 0' % L, safe(bad_rom[:3]))
            ck(not errs and not herr, 'E8-%s 콘솔 0 · 404 0' % L, '; '.join((errs + herr)[:3]) or '0')
            print('   %s rows=%s body=%s list=%s statics=%s' % (L, d['rows'], safe(d['bodyScroll']),
                                                               safe(d['listScroll']), safe([s['t'][:26] for s in d['statics']])), flush=True)
            # ④ 드링크 버프 줄까지 붙은 상태(본문이 가장 길어지는 경우)
            pg.evaluate("() => { DS.game.state().drinkBuff = 1; DS.game.act('closemodal'); }")
            pg.wait_for_timeout(300)
            pg.evaluate("() => { try { DS.game.act('kickoff'); } catch (e) {} }")
            pg.wait_for_timeout(900)
            if not pg.evaluate("() => !!document.querySelector('#modal.on .sheet.cond-gate')"):
                pg.evaluate("() => { try { DS.game.act('opencond') || DS.game.act('kickoff'); } catch (e) {} }")
                pg.wait_for_timeout(700)
            d3 = pg.evaluate(COND)
            if d3:
                ck(not d3['cutStatic'] and d3['bodyScroll']['sh'] <= d3['bodyScroll']['ch'] + 1,
                   'E9-%s 드링크 버프 줄이 붙어도 글자 줄 잘림 0' % L,
                   safe({'cut': d3['cutStatic'][:2], 'body': d3['bodyScroll'], 'list': d3['listScroll']}))
                pg.screenshot(path=os.path.join(OUT, 'v205-E3-cond-buff-%s.png' % L.replace('/', '')))
            pg.evaluate("() => { try { DS.game.state().drinkBuff = 0; } catch (e) {} }")
            ctx.close()

    # ── B 부팅 / F 실경기 ───────────────────────────────────
    if want('B') or want('F'):
        errs, herr = [], []
        ctx = br.new_context(viewport={'width': 844, 'height': 390}, device_scale_factor=2, service_workers='block')
        pg = ctx.new_page()
        wire(pg, errs, herr)
        pg.goto(BASE + 'index.html' + Q + '&noopening=1&lang=ko', wait_until='load')
        pg.wait_for_timeout(1400)
        pg.evaluate("() => { const b = document.querySelector('#title-start'); if (b) b.click(); }")
        pg.wait_for_timeout(1600)
        ver = pg.evaluate("() => DS.VER")
        ck(ver.get('v') == '205' and ver.get('b') == '236', 'B1 DS.VER 205/236', safe(ver))
        if want('B'):
            ck(not errs and not herr, 'B2 부팅 콘솔 0 · 404 0', '; '.join((errs + herr)[:3]) or '0')
        if want('F'):
            # 창단 → 첫 공식전 가이드 → 리그 1라운드 완주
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
            # 회복 시트가 떴으면 [이 컨디션으로 킥오프] 또는 로테이션으로 넘긴다
            for _ in range(6):
                if not pg.evaluate("() => !!document.querySelector('#modal.on .cf-go, #modal.on [data-act=\"condrotate\"]')"):
                    break
                pg.evaluate("""() => { const r = document.querySelector('#modal.on [data-act="condrotate"]'); if (r) r.click(); }""")
                pg.wait_for_timeout(600)
                pg.evaluate("""() => { const g = document.querySelector('#modal.on .cf-go'); if (g && !g.disabled) g.click(); }""")
                pg.wait_for_timeout(800)
            started = pg.evaluate("() => !!(DS.Match && DS.Match.running)")
            # 경기 완주 — 하프타임 시트는 실유저처럼 [후반 시작]을 눌러 넘긴다
            pg.evaluate("() => { try { DS.Match.setSpeed && DS.Match.setSpeed(4); } catch (e) {} }")
            played, mid = False, 0
            for i in range(70):
                pg.wait_for_timeout(1200)
                r = pg.evaluate("""() => { const M = DS.Match, S = DS.game.state();
                  return { running: !!(M && M.running), clock: (M && M.clock) || 0, rep: !!(S && S.lastReport),
                           half: !!(M && M.halftime) }; }""")
                if r['running'] and mid < 3 and (r['clock'] or 0) > 20 + mid * 25:
                    mid += 1
                    pg.screenshot(path=os.path.join(OUT, 'v205-F1-pitch-%d.png' % mid))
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
            pg.screenshot(path=os.path.join(OUT, 'v205-F2-report.png'))
            ck(not errs and not herr, 'F3 실경기 콘솔 0 · 404 0', '; '.join((errs + herr)[:3]) or '0')
        ctx.close()

    br.close()

print('\n=== v205 %d PASS / %d FAIL ===' % (len(PASS), len(FAIL)), flush=True)
if FAIL:
    for f in FAIL:
        print('  FAIL', f, flush=True)
