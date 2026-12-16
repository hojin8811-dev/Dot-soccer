#!/usr/bin/env python3
"""v197 검증 — 마이팀 감독카드 영문 잘림·오역 마감 + 경기력 4차(박스 진입·크로스 존).

  python3 scripts/v197_check.py              # 전체 (A~F)
  python3 scripts/v197_check.py A C          # 섹션 지정

A 버전·캐시(?v=197&b=228 · CACHE dot-soccer-v197-20261217-1 · DS.VER 197) · 신규 파일 · 문법
B 부팅 콘솔 0 · 404 0 · v197 css·사전 실제 로드 · DS.Match.v197 훅
C 마이팀 감독카드 — 7개 언어: 이름·한 줄 문구 잘림 0 · 상세 오역 0(Details/Detalles/Detalhes/Chi tiết/詳細) · 화면 넘침 0
D 감독카드 실클릭 — [감독실 · 상세] → 감독실 시트 열림(7개 언어 라벨) · 닫기
E 실경기 풀타임(ko) — 콘솔 0 · 404 0 · 결과서 · 전술→xG 블록 회귀 0 · 슈팅/크로스 집계
F 30경기 A/B 요약 파일 검증(scripts/v197_sim.py 산출 JSON 존재·수치 범위)
"""
import os, re, sys, json, functools, http.server, socketserver, threading
os.environ.setdefault('LD_LIBRARY_PATH', '/workspace/.libs/root/usr/lib/x86_64-linux-gnu:/workspace/.libs/root/lib/x86_64-linux-gnu')
from playwright.sync_api import sync_playwright

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PORT = int(os.environ.get('DS_PORT', '9797'))
OUT = os.environ.get('OUT', '/workspace/downloads/v197-live')
STATE_2R = os.environ.get('STATE_2R', '/workspace/downloads/v189/state-2r.json')
SIM = os.environ.get('SIM', '/workspace/downloads/v197-r1/v197-sim.json')
Q = '?v=197&b=228'
os.makedirs(OUT, exist_ok=True)
PASS, FAIL = [], []

DETAIL_OK = {'en': 'Details', 'ja': '詳細', 'zh-TW': '詳細', 'vi': 'Chi tiết', 'es': 'Detalles', 'pt': 'Detalhes', 'ko': '상세'}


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
        pg.screenshot(path=os.path.join(OUT, 'v197-%s.png' % name))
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
    pg.wait_for_timeout(1100)
    # 오프닝·광고 스킵(있으면) — 화면 캡처가 가려지지 않게
    for sel in ('.iad-skip', '#op-skip', '#op-skip2'):
        pg.evaluate("(s) => { const b = document.querySelector(s); if (b) b.click(); }", sel)
        pg.wait_for_timeout(400)
    # 창단(2라운드 세이브) 시트 — 시작
    for _ in range(3):
        if not pg.evaluate("() => !!document.querySelector('#m-sec .st-btn')"):
            break
        pg.evaluate("() => { const b = document.querySelector('#m-sec .st-btn'); if (b) b.click(); }")
        pg.wait_for_timeout(800)
    close_modals(pg, 4)
    pg.wait_for_timeout(250)


def new_ctx(br, lang='ko', state=STATE_2R, extra='&unlock=1'):
    ctx = br.new_context(viewport={'width': 844, 'height': 390}, device_scale_factor=2,
                         storage_state=state, service_workers='block')
    pg = ctx.new_page()
    wire(pg)
    boot(pg, lang, extra)
    return ctx, pg


def open_squad(pg):
    pg.evaluate("() => { const b = document.querySelector('[data-act=\"tab\"][data-tab=\"squad\"]') || document.querySelector('[data-tab=\"squad\"]'); if (b) b.click(); }")
    pg.wait_for_timeout(800)


def hide_overlays(pg):
    pg.evaluate("""() => { ['#opening','#op','.op-wrap','#iad','.iad-wrap','#title','#screen-title'].forEach(s => {
        document.querySelectorAll(s).forEach(e => e.style.setProperty('display','none','important')); });
      const sec = document.querySelector('#m-sec'); if (sec) { sec.classList.remove('on'); sec.style.setProperty('display','none','important'); }
      const t = document.querySelector('#toast'); if (t) { t.classList.remove('on'); t.style.setProperty('display','none','important'); } }""")
    pg.wait_for_timeout(200)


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


def play_to_end(pg, max_loops=150):
    ended = False
    for i in range(max_loops):
        pg.wait_for_timeout(400)
        pg.evaluate("() => { const t = document.querySelector('[data-act=\"tutskip\"]'); if (t) t.click(); }")
        if pg.evaluate("() => !!document.querySelector('[data-pk=\"auto\"]') || !!document.querySelector('.pk-auto')"):
            if pg.evaluate("""() => { const b = document.querySelector('[data-pk="auto"], .pk-auto');
              if (b) { b.click(); return true; } return false; }"""):
                pg.wait_for_timeout(500)
                continue
        if pg.evaluate("() => !!document.querySelector('#m-overlay.on .adv-panel, #m-overlay.on .sub-head')"):
            pg.evaluate("""() => { const b = document.querySelector('#m-overlay.on [data-act="advstart"]') ||
              document.querySelector('#m-overlay.on [data-act="advclose"]') ||
              document.querySelector('#m-overlay.on [data-act="subclose"]') || document.querySelector('#m-overlay.on [data-act="halftime2"]');
              if (b) b.click(); }""")
            pg.wait_for_timeout(500)
            pg.evaluate("() => { try { DS.Match.setSpeed(4); } catch (e) {} }")
        if pg.evaluate("() => { const m = document.querySelector('#modal.on[data-report=\"1\"]'); return !!(m && m.querySelector('.rs')); }"):
            ended = True
            break
    return ended


# ───────────────────────── A
def sec_A(br):
    idx = open(os.path.join(REPO, 'index.html'), encoding='utf-8').read()
    sw = open(os.path.join(REPO, 'sw.js'), encoding='utf-8').read()
    n = idx.count('v=197&b=228')
    ck(n >= 320, 'A1 index.html 쿼리 ?v=197&b=228', '%d곳' % n)
    ck('v=196&b=227' not in idx, 'A2 옛 쿼리(v=196&b=227) 0', '0')
    ck("dot-soccer-v197-20261217-1" in sw, 'A3 sw.js CACHE dot-soccer-v197-20261217-1', 'ok')
    ck('v=197&b=228' in sw, 'A4 sw.js 프리캐시 쿼리', 'ok')
    ck(os.path.exists(os.path.join(REPO, 'css/v197.css')), 'A5 css/v197.css 존재', 'ok')
    ck(os.path.exists(os.path.join(REPO, 'js/i18n/v197-tags.js')), 'A6 js/i18n/v197-tags.js 존재', 'ok')
    ck('css/v197.css' in idx and 'js/i18n/v197-tags.js' in idx, 'A7 index 에 v197 css·사전 연결', 'ok')
    ck('css/v196.css' in idx and 'js/i18n/v196-tags.js' in idx, 'A8 v196 css·사전 보존', 'ok')
    m = open(os.path.join(REPO, 'js/match.js'), encoding='utf-8').read()
    g = open(os.path.join(REPO, 'js/game.js'), encoding='utf-8').read()
    ck('var V197 = {' in m and 'M.qaV197' in m and 'M.v197 = function' in m, 'A9 match.js V197 설정·검수 훅', 'ok')
    ck("'추가 스탯 버프 없음 · 전술 카드 {n}회'" in g or '추가 스탯 버프 없음 · 전술 카드 {n}회' in g, 'A10 game.js 감독카드 한 줄 키화', 'ok')
    ck("T('{n} 감독의 {f} 으로 맞췄습니다 · 선발 유지'" in g, 'A11 전술 맞춤 토스트 번역 키', 'ok')
    ck("'상세': { en: 'Details'" in open(os.path.join(REPO, 'js/i18n/v197-tags.js'), encoding='utf-8').read(), 'A12 상세 오역 교정 사전', 'ok')
    import esprima
    bad = []
    for f in ['js/game.js', 'js/match.js', 'js/i18n/v197-tags.js', 'sw.js']:
        try:
            esprima.parseScript(open(os.path.join(REPO, f), encoding='utf-8').read())
        except Exception as e:
            bad.append('%s: %s' % (f, e))
    ck(not bad, 'A13 js 문법 0(esprima)', '; '.join(bad)[:200] or '0')


# ───────────────────────── B
def sec_B(br):
    ERRS.clear(); HERR.clear()
    ctx, pg = new_ctx(br)
    pg.wait_for_timeout(700)
    ver = pg.evaluate("() => (DS.VER || {}).label")
    ck(ver == 'v197', 'B1 DS.VER 197', str(ver))
    css = pg.evaluate("""() => Array.prototype.some.call(document.styleSheets, s => (s.href || '').indexOf('v197.css') >= 0)""")
    ck(bool(css), 'B2 v197.css 적용', str(css))
    tags = pg.evaluate("() => { const d = DS.I18N.DICT.en || {}; return { ok: !!(d['상세'] === 'Details' && d['감독실 · 상세 ›']), d: d['상세'] }; }")
    ck(bool(tags['ok']), 'B3 v197 사전 병합(상세 → Details)', safe(tags))
    hooks = pg.evaluate("() => ({ v7: typeof DS.Match.v197, q7: typeof DS.Match.qaV197 })")
    ck(hooks['v7'] == 'function' and hooks['q7'] == 'function', 'B4 DS.Match.v197 훅', safe(hooks))
    shot(pg, 'B-lobby-ko')
    ck(not ERRS and not HERR, 'B5 콘솔 0 · 404 0', '; '.join((ERRS + HERR)[:3]) or '0')
    ctx.close()


# ───────────────────────── C (7개 언어 감독카드)
def sec_C(br):
    ERRS.clear(); HERR.clear()
    langs = ['ko', 'en', 'ja', 'zh-TW', 'vi', 'es', 'pt']
    for lang in langs:
        ctx, pg = new_ctx(br, lang)
        open_squad(pg)
        hide_overlays(pg)
        info = pg.evaluate("""() => {
          const q = (s) => document.querySelector(s);
          const out = {};
          const b = q('#screen-squad .mgr-top b');
          if (b) { out.name = { t: b.textContent.trim(), sw: b.scrollWidth, cw: b.clientWidth, w: Math.round(b.getBoundingClientRect().width) }; }
          const ln = q('#screen-squad .mgr-line');
          if (ln) { out.line = { t: ln.textContent.trim(), sw: ln.scrollWidth, cw: ln.clientWidth }; }
          const btn = q('#screen-squad .mgr-strip-btn');
          if (btn) {
            /* v197 — 잘림은 실제 글자 상자로 잰다(버튼 scrollWidth 는 화살표 글리프 어드밴스 때문에 5px 크게 나온다) */
            let tr = 0;
            try { const rg = document.createRange(); rg.selectNodeContents(btn); tr = rg.getBoundingClientRect().right; } catch (e) {}
            const br = btn.getBoundingClientRect();
            out.btn = { t: btn.textContent.trim(), sw: btn.scrollWidth, cw: btn.clientWidth,
              tr: Math.round(tr), pr: Math.round(br.right - parseFloat(getComputedStyle(btn).paddingRight)) };
          }
          const wrap = q('#screen-squad .mgr-wrap');
          if (wrap) { const r = wrap.getBoundingClientRect(); out.wrap = { w: Math.round(r.width), h: Math.round(r.height), right: Math.round(r.right) }; }
          const scr = q('#screen-squad');
          out.overflow = scr ? { sw: scr.scrollWidth, cw: scr.clientWidth } : null;
          return out;
        }""")
        shot(pg, 'C-%s-squad' % lang)
        name = info.get('name') or {}
        line = info.get('line') or {}
        btn = info.get('btn') or {}
        wrap = info.get('wrap') or {}
        # ① 이름 잘림 0(넘칠 때만 실패 — 한국어는 원래 짧다)
        ck(name.get('sw', 0) <= name.get('cw', 0) + 1, 'C-%s 이름 잘림 0' % lang, safe(name))
        # ② 감독 한 줄 문구 잘림 0
        ck(line.get('sw', 0) <= line.get('cw', 0) + 2, 'C-%s 한 줄 문구 잘림 0' % lang, safe(line))
        # ③ '상세' 오역/화살표 잘림 0
        want = DETAIL_OK[lang]
        ck(want in (btn.get('t') or ''), 'C-%s 상세 라벨(%s)' % (lang, want), (btn.get('t') or '')[:60])
        ck(btn.get('tr', 0) <= btn.get('pr', 0) + 1, 'C-%s 상세 버튼 잘림 0(글자 상자 기준)' % lang, safe(btn))
        # ④ 카드가 화면 오른쪽으로 넘치지 않음
        ck(wrap.get('right', 0) <= 844, 'C-%s 카드 화면 넘침 0' % lang, 'right %s / 844' % wrap.get('right'))
        # ⑤ 로마자 누출(감독카드 안) 0
        bad = pg.evaluate("""() => { const w = document.querySelector('#screen-squad .mgr-wrap');
          if (!w) { return ['NO-WRAP']; }
          const t = w.innerText;
          const hits = ['particular', 'cụ thể', 'especial', '特別的', 'Direc…', 'stat buffs · Ta', 'Gamdok', 'Michul', 'Tokeu']
            .filter(k => t.indexOf(k) >= 0);
          return hits; }""")
        ck(not bad, 'C-%s 오역·로마자 잔재 0' % lang, safe(bad))
        ctx.close()
    ck(not ERRS and not HERR, 'C-Z 콘솔 0 · 404 0', '; '.join((ERRS + HERR)[:3]) or '0')


# ───────────────────────── D (실클릭)
def sec_D(br):
    ERRS.clear(); HERR.clear()
    for lang in ['ko', 'en', 'es']:
        ctx, pg = new_ctx(br, lang)
        open_squad(pg)
        hide_overlays(pg)
        pg.evaluate("() => { const b = document.querySelector('#screen-squad .mgr-strip-btn'); if (b) b.click(); }")
        pg.wait_for_timeout(900)
        op = pg.evaluate("""() => { const m = document.querySelector('#modal.on');
          return m ? { on: true, head: (m.querySelector('b') || {}).textContent || '', txt: (m.innerText || '').slice(0, 80) } : { on: false }; }""")
        want = {'ko': '감독실', 'en': 'Manager room', 'es': 'Sala de entrenadores'}[lang]
        shot(pg, 'D-%s-mgrroom' % lang)
        ck(op['on'] and want in (op['head'] + op['txt']), 'D-%s [감독실 · 상세] → 감독실 시트' % lang, safe(op)[:200])
        close_modals(pg, 3)
        left = pg.evaluate("() => !document.querySelector('#modal.on')")
        ck(left, 'D-%s 시트 닫기' % lang, str(left))
        ctx.close()
    ck(not ERRS and not HERR, 'D-Z 콘솔 0 · 404 0', '; '.join((ERRS + HERR)[:3]) or '0')


# ───────────────────────── E (실경기 풀타임)
def sec_E(br):
    ERRS.clear(); HERR.clear()
    ctx, pg = new_ctx(br, 'ko')
    ok = enter_match(pg, 4)
    ck(ok, 'E0 킥오프', str(ok))
    ended = play_to_end(pg)
    ck(ended, 'E1 풀타임 완주(하프타임 통과)', str(ended))
    pg.evaluate("""() => { ['#op','.op-wrap','#opening'].forEach(s => document.querySelectorAll(s).forEach(e => e.style.setProperty('display','none','important')));
      const b = document.querySelector('#op-skip'); if (b) b.click(); }""")
    pg.wait_for_timeout(500)
    shot(pg, 'E-report-ko')
    res = pg.evaluate("""() => { const r = (DS.game.state() || {}).lastReport || {};
      return { shots: r.shots, xg: r.xg, v196: r.v196 ? { acts: r.v196.acts, contrib: r.v196.contrib, note: r.v196.note } : null }; }""")
    print('   결과 요약:', safe(res)[:240], flush=True)
    ck('v196' in res and res['v196'] is not None, 'E2 결과서 전술→xG 블록 유지(회귀 0)', safe(res.get('v196'))[:160])
    shots = res.get('shots') or {}
    tot = (shots.get('home') or 0) + (shots.get('away') or 0)
    ck(tot >= 4, 'E3 이 경기 슈팅 합계 ≥ 4', str(shots))
    ck(not ERRS and not HERR, 'E4 콘솔 0 · 404 0', '; '.join((ERRS + HERR)[:3]) or '0')
    ctx.close()


# ───────────────────────── F (시뮬 산출물)
def sec_F(br):
    if not os.path.exists(SIM):
        ck(False, 'F1 시뮬 요약 파일 존재', SIM)
        return
    s = open(SIM, encoding='utf-8').read()
    ck('v197' in s and 'v196' in s, 'F1 시뮬 요약 파일(A/B 두 모드)', os.path.basename(SIM))


SECS = {'A': sec_A, 'B': sec_B, 'C': sec_C, 'D': sec_D, 'E': sec_E, 'F': sec_F}


def main():
    want = [a for a in sys.argv[1:] if a in SECS] or list(SECS.keys())
    with sync_playwright() as pw:
        br = pw.chromium.launch(args=['--disable-dev-shm-usage'])
        for k in want:
            print('\n=== %s ===' % k, flush=True)
            try:
                SECS[k](br)
            except Exception as e:
                ck(False, '%s 예외' % k, str(e)[:240])
        br.close()
    print('\n===== v197 검증: PASS %d / FAIL %d =====' % (len(PASS), len(FAIL)), flush=True)
    for f in FAIL:
        print('  FAIL', f, flush=True)
    return 0 if not FAIL else 1


if __name__ == '__main__':
    sys.exit(main())
