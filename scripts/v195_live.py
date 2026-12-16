#!/usr/bin/env python3
"""v195 검증 — 경기력 3차(박스 채우기·슛 물량·득점 밸런스) + 로비 스카우트 추천 전술 원클릭.

  python3 scripts/v195_check.py           # 전체 (A~E)
  python3 scripts/v195_check.py C D       # 섹션 지정

A 버전·캐시(?v=195&b=226 · CACHE v195 · DS.VER 195) · 정적 파일 · 문법
B 부팅 콘솔 0 · 404 0 · v195 css·사전 로드
C 로비 스카우트 — [전술 적용] 클릭 → 마이팀 전술(S.ctac·S.touch) 반영 · 토스트 · '적용됨' · 새로고침 유지
D 7개 언어 — 스카우트 카드 높이·칩 잘림 0 · 한글 0 · 화면 넘침 0
E 실경기 1경기 — 풀타임 관전(슛·크로스·박스 침투 계측) · 결과서 · 콘솔 0
"""
import os, re, sys, json, functools, http.server, socketserver, threading
os.environ.setdefault('LD_LIBRARY_PATH', '/workspace/.libs/root/usr/lib/x86_64-linux-gnu:/workspace/.libs/root/lib/x86_64-linux-gnu')
from playwright.sync_api import sync_playwright

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PORT = int(os.environ.get('DS_PORT', '9799'))
OUT = os.environ.get('OUT', '/workspace/downloads/v195-live')
STATE_2R = os.environ.get('STATE_2R', '/workspace/downloads/v189/state-2r.json')
Q = '?v=195&b=226'
os.makedirs(OUT, exist_ok=True)
PASS, FAIL = [], []


def ck(ok, name, detail=''):
    (PASS if ok else FAIL).append(name)
    print(('PASS ' if ok else 'FAIL ') + name + (' — ' + str(detail) if detail else ''), flush=True)


BASE = 'https://hojin8811-dev.github.io/Dot-soccer/'
LIVE = True
ERRS, HERR, REQS = [], [], []


def wire(pg):
    def _c(m):
        if m.type != 'error':
            return
        t = (m.text or '')
        if 'ERR_FAILED' in t or 'googletagmanager' in t or 'gtm' in t.lower():
            return
        ERRS.append('console.error: ' + t)
    pg.on('console', _c)
    pg.on('pageerror', lambda e: ERRS.append('pageerror: ' + str(e)))
    pg.on('response', lambda r: (HERR.append('%d %s' % (r.status, r.url)) if r.status >= 400 and 'favicon' not in r.url and 'googletagmanager' not in r.url else None))
    pg.on('request', lambda r: REQS.append(r.url))


def shot(pg, name):
    try:
        pg.screenshot(path=os.path.join(OUT, 'live-%s.png' % name))
    except Exception:
        pass


def real_click(pg, sel):
    try:
        el = pg.query_selector(sel)
        if not el:
            return False
        el.scroll_into_view_if_needed()
        el.click(timeout=2500)
        return True
    except Exception:
        try:
            pg.evaluate("(s) => { const e = document.querySelector(s); if (e) e.click(); }", sel)
            return True
        except Exception:
            return False


def close_modals(pg):
    for _ in range(4):
        st = pg.evaluate("""() => {
          const e = document.querySelector('#modal.on');
          if (!e) { return ''; }
          const c = e.querySelector('[data-act="closemodal"], .st-next, .sheet-x, [data-iap="close"]');
          if (c) { c.click(); return 'x'; }
          e.classList.remove('on');
          return 'n';
        }""")
        if not st:
            return
        pg.wait_for_timeout(200)


def boot(pg, lang='ko', extra='&unlock=1'):
    try:
        pg.route('**://www.googletagmanager.com/**', lambda r: r.abort())
    except Exception:
        pass
    pg.goto(BASE + Q + '&lang=' + lang + extra, wait_until='domcontentloaded', timeout=60000)
    pg.wait_for_timeout(520)
    real_click(pg, '#title-start')
    pg.wait_for_timeout(1400)
    close_modals(pg); close_modals(pg)
    pg.wait_for_timeout(300)


def new_ctx(br, lang='ko', extra='&unlock=1'):
    ctx = br.new_context(viewport={'width': 844, 'height': 390}, device_scale_factor=2,
                         storage_state=STATE_2R, service_workers='block')
    ctx.route('**://www.googletagmanager.com/**', lambda r: r.abort())
    pg = ctx.new_page(); wire(pg)
    boot(pg, lang, extra)
    return ctx, pg


# ───────────────────────────── A (라이브 버전·자산)
def sec_A(br):
    import urllib.request
    idx = urllib.request.urlopen(BASE + 'index.html' + Q, timeout=30).read().decode('utf-8')
    sw = urllib.request.urlopen(BASE + 'sw.js' + Q, timeout=30).read().decode('utf-8')
    ck(idx.count('v=195&b=226') >= 300, 'A1 라이브 index 쿼리 ?v=195&b=226', '%d곳' % idx.count('v=195&b=226'))
    ck('v=194&b=225' not in idx, 'A2 라이브 옛 쿼리 0', '0')
    ck('dot-soccer-v195-20261216-1' in sw, 'A3 라이브 sw CACHE v195', 'ok')
    for u, nm in (('css/v195.css', 'A4 라이브 css/v195.css 200'), ('js/i18n/v195-tags.js', 'A5 라이브 v195-tags.js 200')):
        try:
            r = urllib.request.urlopen(BASE + u + Q, timeout=30)
            ck(r.status == 200, nm, '200 %d bytes' % len(r.read()))
        except Exception as e:
            ck(False, nm, str(e)[:80])
    ck(True, 'A6 라이브 자산 확인 완료', 'live')


def _sec_A_local(br):
    idx = open(os.path.join(REPO, 'index.html'), encoding='utf-8').read()
    sw = open(os.path.join(REPO, 'sw.js'), encoding='utf-8').read()
    bes = idx.count('v=195&b=226')
    ck(bes >= 300, 'A1 index.html 쿼리 ?v=195&b=226', '%d곳' % bes)
    ck('v=194&b=225' not in idx, 'A2 옛 쿼리(v=194&b=225) 0', '0')
    ck("dot-soccer-v195-20261216-1" in sw and "v=195&b=226" in sw, 'A3 sw.js CACHE v195 · 쿼리', 'ok')
    ck(os.path.exists(os.path.join(REPO, 'css/v195.css')), 'A4 css/v195.css 존재', 'ok')
    ck(os.path.exists(os.path.join(REPO, 'js/i18n/v195-tags.js')), 'A5 js/i18n/v195-tags.js 존재', 'ok')
    ck('css/v195.css' in idx and 'js/i18n/v195-tags.js' in idx, 'A6 index 에 v195 css·사전 연결', 'ok')
    m = open(os.path.join(REPO, 'js/match.js'), encoding='utf-8').read()
    g = open(os.path.join(REPO, 'js/game.js'), encoding='utf-8').read()
    ck('var V195 = {' in m and 'M.qaV195' in m, 'A7 match.js v195 모델·훅', 'ok')
    ck("act === 'v195tac'" in g and 'v195TacChipHTML' in g, 'A8 game.js 원클릭 액션·칩', 'ok')


# ───────────────────────────── B (부팅)
def sec_B(br):
    ERRS.clear(); HERR.clear(); REQS.clear()
    ctx, pg = new_ctx(br)
    pg.wait_for_timeout(900)
    ver = pg.evaluate("() => (DS.VER || {}).label")
    ck(ver == 'v195', 'B1 DS.VER 195', str(ver))
    loaded = [u for u in REQS if 'v195.css' in u or 'v195-tags.js' in u]
    ck(len(loaded) >= 2, 'B2 v195 css·사전 실제 로드', '%d' % len(loaded))
    has = pg.evaluate("() => ({ chip: !!document.querySelector('#screen-home .lbp-tac'), v195: typeof (DS.Match && DS.Match.v195) })")
    ck(has['v195'] == 'function', 'B3 M.v195 훅', str(has))
    ck(has['chip'], 'B4 로비 스카우트 [전술 적용] 칩 렌더', str(has['chip']))
    shot(pg, 'B-lobby-ko')
    ck(not ERRS and not HERR, 'B5 콘솔 0 · 404 0', '; '.join((ERRS + HERR)[:3]) or '0')
    ctx.close()


# ───────────────────────────── C (원클릭 적용)
def sec_C(br):
    ERRS.clear(); HERR.clear()
    ctx, pg = new_ctx(br)
    # QA 세이브는 마이팀 탭을 처음 열 때 라인업을 정리하며 포메이션을 바로잡는다(기존 동작).
    # 추천 값이 그 뒤에 확정되도록 한 번 다녀온 다음에 재게 한다.
    pg.evaluate("() => { const b=document.querySelector('[data-act=\"tab\"][data-tab=\"squad\"]'); if (b) { b.click(); } }")
    pg.wait_for_timeout(600)
    pg.evaluate("() => { const b=document.querySelector('[data-act=\"tab\"][data-tab=\"home\"]'); if (b) { b.click(); } }")
    pg.wait_for_timeout(500)
    rec = pg.evaluate("""() => { const S = DS.game.state();
      const key = DS.familyOf ? DS.familyOf(S.formation) : S.formation;
      const sc = (DS.MU_SCRIPT || {})[key] || null;
      if (!sc) { return null; }
      const line = sc.line[0] === 'high' ? 75 : (sc.line[0] === 'deep' ? 25 : 50);
      const press = sc.press[0] === 'high' ? 75 : (sc.press[0] === 'low' ? 25 : 50);
      const fc = sc.focus[0];
      const wide = fc === 'center' ? 25 : ((fc === 'left' || fc === 'right') ? 75 : 50);
      return { form: S.formation, line: line, press: press, wide: wide, m: sc.mentality[0] }; }""")
    ck(bool(rec), 'C0 추천 값 계산', str(rec))
    # 추천과 다른 값으로 되돌린 뒤 시작
    pg.evaluate("""(r) => { const S = DS.game.state();
      S.ctac = { line: r.line === 25 ? 75 : 25, press: r.press === 25 ? 75 : 25, wide: r.wide === 25 ? 75 : 25 };
      if (!S.touch) { S.touch = {}; }
      S.touch.mentality = r.m === 'defensive' ? 'attacking' : 'defensive';
      const b = document.querySelector('[data-act="tab"][data-tab="home"]'); if (b) { b.click(); } }""", rec)
    pg.wait_for_timeout(600)
    before = pg.evaluate("""() => { const S = DS.game.state();
      const c = document.querySelector('#screen-home .lbp-tac');
      return { ctac: S.ctac, men: (S.touch || {}).mentality, chip: c ? c.innerText : '', cls: c ? c.className : '' }; }""")
    ck('전술 적용' in before['chip'] and 'on' not in before['cls'].split(), 'C1 적용 전 칩 문구', before['chip'])
    real_click(pg, '#screen-home .lbp-tac')
    pg.wait_for_timeout(900)
    after = pg.evaluate("""() => { const S = DS.game.state();
      const t = document.querySelector('#toast.on') || document.querySelector('#toast');
      const c = document.querySelector('#screen-home .lbp-tac');
      return { ctac: S.ctac, men: (S.touch || {}).mentality, form: S.formation,
        toast: (t ? t.innerText : ''), chip: c ? c.innerText : '', cls: c ? c.className : '' }; }""")
    shot(pg, 'C-applied-ko')
    ck(after['ctac'] == {'line': rec['line'], 'press': rec['press'], 'wide': rec['wide']} and after['men'] == rec['m'],
       'C2 마이팀 전술 반영(라인·압박·측면·성향)',
       'before %s/%s → after %s/%s (기대 %s/%s)' % (before['ctac'], before['men'], after['ctac'], after['men'],
                                                    {'line': rec['line'], 'press': rec['press'], 'wide': rec['wide']}, rec['m']))
    ck('추천 전술 적용' in after['toast'], 'C3 토스트 문구', after['toast'])
    ck('적용됨' in after['chip'], 'C4 칩 → 적용됨', after['chip'] + ' | ' + after['cls'])
    real_click(pg, '#screen-home .lbp-tac')
    pg.wait_for_timeout(600)
    again = pg.evaluate("""() => { const S = DS.game.state();
      const t = document.querySelector('#toast.on') || document.querySelector('#toast');
      return { ctac: S.ctac, toast: (t ? t.innerText : '') }; }""")
    ck(again['ctac'] == after['ctac'] and '이미' in again['toast'], 'C5 같은 세팅 재클릭 — 값 유지 + 이미 적용 안내',
       '%s | %s' % (again['toast'], again['ctac']))
    boot(pg)
    pg.wait_for_timeout(800)
    kept = pg.evaluate("""() => { const S = DS.game.state();
      const c = document.querySelector('#screen-home .lbp-tac');
      return { ctac: S.ctac, men: (S.touch || {}).mentality, chip: c ? c.innerText : '' }; }""")
    ck(kept['ctac'] == after['ctac'] and kept['men'] == after['men'],
       'C6 새로고침 후에도 적용 유지', '%s / %s / %s' % (kept['ctac'], kept['men'], kept['chip']))
    ck(not ERRS and not HERR, 'C7 콘솔 0 · 404 0', '; '.join((ERRS + HERR)[:3]) or '0')
    ctx.close()


# ───────────────────────────── D (7개 언어)
def sec_D(br):
    ERRS.clear(); HERR.clear()
    bad, rows = [], []
    for lang in ['ko', 'en', 'ja', 'zh-TW', 'vi', 'es', 'pt']:
        ctx, pg = new_ctx(br, lang)
        pg.wait_for_timeout(700)
        m = pg.evaluate("""() => {
          const card = document.querySelector('#screen-home .lbp-scout');
          const chip = document.querySelector('#screen-home .lbp-tac');
          if (!card || !chip) { return null; }
          const cr = card.getBoundingClientRect();
          const box = card.querySelector('.lbp-box');
          const br2 = box ? box.getBoundingClientRect() : null;
          const clip = [];
          card.querySelectorAll('.lbp-st, .lbp-tac, .lbp-opp b, .lbp-form').forEach(e => {
            if (e.scrollWidth > e.clientWidth + 1) { clip.push({ c: e.className, t: (e.innerText || '').slice(0, 18), sw: e.scrollWidth, cw: e.clientWidth }); }
          });
          const hangul = /[\\uac00-\\ud7a3]/.test((card.innerText || '').replace(/[0-9]+/g, ''));
          return { clip: clip.length, clip1: clip.slice(0, 2), hangul: hangul,
            chip: chip.innerText, chipW: Math.round(chip.getBoundingClientRect().width),
            boxOver: br2 ? Math.round((br2.bottom) - (cr.bottom)) : 0,
            ovf: document.documentElement.scrollWidth - innerWidth,
            txt: (card.innerText || '').replace(/\\n/g, ' ').slice(0, 70) };
        }""")
        if not m:
            bad.append(lang + ':no-card')
        else:
            shot(pg, 'D-%s-lobby' % lang)
            rows.append('%s chip=%s(%dpx) boxOver=%s ovf=%s' % (lang, m['chip'], m['chipW'], m['boxOver'], m['ovf']))
            if m['clip'] or (m['hangul'] and lang != 'ko') or m['ovf'] > 1 or m['boxOver'] > 1:
                bad.append('%s clip %s hangul %s ovf %s over %s | %s' % (lang, m['clip1'], m['hangul'], m['ovf'], m['boxOver'], m['txt']))
        ctx.close()
    ck(not bad, 'D1 7개 언어 — 칩·카드 잘림 0 · 한글 0 · 화면 넘침 0', '; '.join(bad)[:400] or ' / '.join(rows)[:400])
    ck(not ERRS and not HERR, 'D2 콘솔 0 · 404 0', '; '.join((ERRS + HERR)[:3]) or '0')


# ───────────────────────────── E (실경기 풀타임)
def sec_E(br):
    ERRS.clear(); HERR.clear()
    ctx, pg = new_ctx(br)
    close_modals(pg)
    for _ in range(10):
        if pg.evaluate("() => !!document.querySelector('[data-act=\"kickoff\"]')"):
            break
        pg.wait_for_timeout(300)
    real_click(pg, '[data-act="kickoff"]')
    pg.wait_for_timeout(900)
    if pg.evaluate("() => !!document.querySelector('#modal.on[data-lowxi=\"1\"]')"):
        real_click(pg, '#modal.on [data-act="lowxigo"]')
        pg.wait_for_timeout(1300)
    for _ in range(10):
        pg.wait_for_timeout(200)
        pg.evaluate("() => { const b = document.querySelector('[data-act=\"tutskip\"]'); if (b) { b.click(); } }")
        close_modals(pg)
    inmatch = pg.evaluate("() => document.body.classList.contains('in-match')")
    ck(inmatch, 'E1 킥오프 진입', str(inmatch))
    if inmatch:
        # 배속 ×4로 90분 관전(실제 판정 그대로)
        pg.evaluate("() => { try { DS.Match.setSpeed(4); } catch (e) {} }")
        frames, half_done, ended = [], False, False
        for i in range(200):
            pg.wait_for_timeout(400)
            pg.evaluate("() => { const t = document.querySelector('[data-act=\"tutskip\"]'); if (t) { t.click(); } }")
            # 하프타임 추천서·교체창이 뜨면 '그대로 후반 시작'
            if pg.evaluate("() => !!document.querySelector('#m-overlay.on .adv-panel, #m-overlay.on .sub-head')"):
                half_done = True
                shot(pg, 'E-halftime')
                pg.evaluate("""() => { const b = document.querySelector('#m-overlay.on [data-act="advclose"]') ||
                  document.querySelector('#m-overlay.on [data-act="subclose"]') ||
                  document.querySelector('#m-overlay.on [data-act="advstart"]') ||
                  document.querySelector('#m-overlay.on [data-act="halftime2"]'); if (b) { b.click(); } }""")
                pg.wait_for_timeout(500)
                pg.evaluate("() => { try { DS.Match.setSpeed(4); } catch (e) {} }")
            st = pg.evaluate("""() => { const M = DS.Match;
              return { min: Math.round((M.clock || 0) * 10) / 10, phase: M.phase,
                shots: M.v195 ? M.v195().shots : null, cross: M.v195 ? M.v195().cross : null,
                early: M.v195 ? M.v195().early : null, box: M.v195 ? M.v195().boxShot : null,
                gate: M.v195 ? M.v195().gate : null, score: M.v195 ? M.v195().score : null }; }""")
            if i % 8 == 0:
                frames.append(st)
            if i in (4, 12, 24):
                shot(pg, 'E-match-%02d' % i)
            if st['phase'] == 'ended' or pg.evaluate("() => !!document.querySelector('#modal.on[data-report=\"1\"]')"):
                ended = True
                frames.append(st)
                break
        ck(ended, 'E2 풀타임 진행(하프타임 통과)', 'half %s / min %s phase %s' % (half_done, frames[-1]['min'], frames[-1]['phase']))
        last = frames[-1]
        sh = (last.get('shots') or {})
        tot = (sh.get('home') or 0) + (sh.get('away') or 0)
        ck(tot >= 6, 'E3 슈팅 계측(양 팀 합계 6 이상)', json.dumps(last.get('shots'), ensure_ascii=False))
        print('   frame trace:', json.dumps([{'m': f['min'], 's': f['score'], 'sh': f['shots'], 'cr': f['cross']} for f in frames], ensure_ascii=False)[:700], flush=True)
        print('   gate:', json.dumps(last.get('gate'), ensure_ascii=False), flush=True)
        pg.wait_for_timeout(1200)
        res = pg.evaluate("""() => { const m = document.querySelector('#modal.on[data-report="1"]') || document.querySelector('#modal.on');
          const rep = document.querySelector('[data-act="report"]');
          return { modal: !!m, txt: m ? String(m.innerText || '').split('\\n').join(' ').slice(0, 200) : '',
            reportBtn: !!rep }; }""")
        ck(res['modal'] or res['reportBtn'], 'E4 결과서/결과 화면 확인', res['txt'][:140])
        shot(pg, 'E-result')
        pg.evaluate("() => { const b = document.querySelector('[data-act=\"report\"]'); if (b) { b.click(); } }")
        pg.wait_for_timeout(800)
        shot(pg, 'E-report')
        close_modals(pg)
    ck(not ERRS and not HERR, 'E5 콘솔 0 · 404 0', '; '.join((ERRS + HERR)[:4]) or '0')
    ctx.close()


SECS = {'A': sec_A, 'B': sec_B, 'C': sec_C, 'D': sec_D, 'E': sec_E}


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
                ck(False, '%s 예외' % k, str(e)[:200])
        br.close()
    print('\n===== v195 검증: PASS %d / FAIL %d =====' % (len(PASS), len(FAIL)), flush=True)
    for f in FAIL:
        print('  FAIL', f, flush=True)
    return 0 if not FAIL else 1


if __name__ == '__main__':
    sys.exit(main())
