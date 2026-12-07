#!/usr/bin/env python3
"""v104 검증 — 1회성 세이브 정리(구세대 판정 · 삭제 · 유지 · 1회 안내) · 버전 표기 · 콘솔 오류 0.

  ROOT=/workspace/work/dot-soccer-v99 python3 scripts/v104_check.py preview/v104 static
  ROOT=/workspace/work/dot-soccer-v99 python3 scripts/v104_check.py preview/v104 local
  URL=https://hojin8811-dev.github.io/Dot-soccer/?v=104&b=119 python3 scripts/v104_check.py browser/v104-live live
"""
import json, os, subprocess, sys, time

os.environ.setdefault('PLAYWRIGHT_BROWSERS_PATH', '/workspace/.cache/ms-playwright')
os.environ.setdefault('LD_LIBRARY_PATH', '/workspace/.libs-chromium:' + os.environ.get('LD_LIBRARY_PATH', ''))
from playwright.sync_api import sync_playwright

ROOT = os.environ.get('ROOT', '/workspace/work/dot-soccer-v99')
CHROME = os.environ.get('CHROME', '/workspace/.cache/ms-playwright/chromium_headless_shell-1255/'
                        'chrome-headless-shell-linux64/chrome-headless-shell')
PORT = int(os.environ.get('PORT', str(8700 + (os.getpid() % 200))))
B, BB = '104', '119'
LOCAL = f'http://127.0.0.1:{PORT}/index.html?v={B}&b={BB}'
URL = os.environ.get('URL') or LOCAL
_BASE = URL.split('?')[0].rsplit('/', 1)[0]
BLANK = _BASE + '/privacy.html'      # 같은 오리진의 게임 없는 페이지 — 세이브만 심는 자리(로컬·라이브 공용)
MODE = sys.argv[2] if len(sys.argv) > 2 else 'all'
OUT = os.path.join(ROOT, sys.argv[1] if len(sys.argv) > 1 else 'preview/v104')
os.makedirs(OUT, exist_ok=True)
SAVE_KEY = 'dot-soccer-v3-save'

RES = []
def chk(ok, msg, extra=''):
    RES.append((bool(ok), msg, extra))
    print(('PASS ' if ok else 'FAIL ') + msg + (('  ' + str(extra)) if extra else ''))

def start_srv():
    return subprocess.Popen([sys.executable, '-m', 'http.server', str(PORT), '--bind', '127.0.0.1'], cwd=ROOT,
                            stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)

# 페이지 안에서 localStorage.removeItem 을 기록해 두는 init 스크립트(삭제 증거)
TRACE = """
(() => { window.__REMOVED = [];
  const rm = Storage.prototype.removeItem;
  Storage.prototype.removeItem = function (k) { try { window.__REMOVED.push(String(k)); } catch (e) {} return rm.apply(this, arguments); };
})();
"""

VERDICT_JS = """() => {
  const S = window.DS.game.state(), q = window.DS.game.v104;
  return { wiped: q ? q.wiped() : -1, notice: q ? q.noticeOpen() : false,
    format: q ? q.format() : null, season: S.season, round: S.round,
    matches: (S.totals && S.totals.matches) | 0,
    step: (window.DS.game.v102 && window.DS.game.v102.state().step) || null,
    modalOn: (document.getElementById('modal') || {}).className === 'on',
    removed: window.__REMOVED || [],
    rawLen: (localStorage.getItem('dot-soccer-v3-save') || '').length };
}"""

def new_page(br, w=844, h=390):
    ctx = br.new_context(viewport={'width': w, 'height': h}, device_scale_factor=1,
                         locale='ko-KR', timezone_id='Asia/Seoul')
    pg = ctx.new_page()
    pg.add_init_script(TRACE)
    errs, f404 = [], []
    pg.on('pageerror', lambda e: errs.append('pageerror: ' + str(e)))
    pg.on('console', lambda m: errs.append('console: ' + m.text) if m.type == 'error' else None)
    pg.on('response', lambda r: f404.append(r.url.split('/')[-1].split('?')[0]) if r.status == 404 else None)
    return ctx, pg, errs, f404

def dismiss_title(pg):
    """타이틀 스플래시(z 250)는 실제 플레이어가 [게임 시작]을 눌러 걷는다 — 하네스도 같게 한다."""
    try:
        if pg.evaluate("() => { const t = document.getElementById('title-splash'); "
                       "return !!t && getComputedStyle(t).display !== 'none' && !t.classList.contains('ts-gone'); }"):
            pg.click('#title-start')
            pg.wait_for_timeout(900)
    except Exception as e:
        print('   (title skip: %s)' % e)

def template_save(br):
    """기본 세이브 템플릿(부팅이 만든 새 세이브)을 뜬 뒤 게임 페이지를 unload 훅 없이 닫는다."""
    ctx, pg, errs, f404 = new_page(br)
    pg.goto(LOCAL, wait_until='load')
    pg.wait_for_timeout(1600)
    raw = pg.evaluate("() => localStorage.getItem('dot-soccer-v3-save')")
    ctx.close()
    return json.loads(raw)

def seed(pg, save_obj):
    """같은 컨텍스트(같은 localStorage)의 게임 없는 페이지에서 세이브만 갈아 끼운다."""
    pg.goto(BLANK, wait_until='load')
    pg.evaluate("(o) => { localStorage.clear(); localStorage.setItem('dot-soccer-v3-save', o); }",
                json.dumps(save_obj, ensure_ascii=False))
    return pg.evaluate("(k) => (localStorage.getItem(k) || '').length", SAVE_KEY)

def legacy(tpl, season=1, round_=0, season_over=False, matches=0):
    o = json.loads(json.dumps(tpl))
    o['season'] = season
    o['round'] = round_
    if season_over:
        o['seasonOver'] = True
    else:
        o.pop('seasonOver', None)
    o.setdefault('totals', {})['matches'] = matches
    o['secretary'] = dict(o.get('secretary') or {})
    o['secretary'].update({'found': True, 'mgrPick': True, 'draft': True,
                           'tut': {'done': True, 'step': 0, 'runs': 1}})
    o.pop('saveFormat', None)      # v104 이전 세이브 = saveFormat 없음
    return o

# ───────────── 정적 ─────────────
def check_static():
    idx = open(os.path.join(ROOT, 'index.html'), encoding='utf-8').read()
    man = open(os.path.join(ROOT, 'manifest.webmanifest'), encoding='utf-8').read()
    sw = open(os.path.join(ROOT, 'sw.js'), encoding='utf-8').read()
    css = open(os.path.join(ROOT, 'css/style.css'), encoding='utf-8').read()
    game = open(os.path.join(ROOT, 'js/game.js'), encoding='utf-8').read()
    chk(idx.count('?v=104&b=119') >= 9, 'ver: index.html ?v=104&b=119 (9곳 이상)', idx.count('?v=104&b=119'))
    chk('?v=103&b=118' not in idx, 'ver: index v103 잔재 0')
    chk('?v=104&b=119' in man and 'v104' in man, 'ver: manifest v104')
    chk('dot-soccer-v104-20261207-1' in sw, 'ver: sw 캐시 v104')
    chk(sw.count('?v=104&b=119') >= 10, 'ver: sw 선캐시 쿼리 v104', sw.count('?v=104&b=119'))
    chk('v104 — 테스트 기간 세이브 정리' in sw, 'ver: sw 헤더 v104')
    chk('v104 — 테스트 기간 세이브 정리 안내' in css, 'ver: css v104 블록')
    chk('function wipeCheck' in game and 'saveFormat' in game, 'code: wipeCheck/saveFormat 존재')
    chk('SAVE_FORMAT = 2' in game, 'code: SAVE_FORMAT = 2')
    chk(game.count("if (S && typeof S.saveFormat !== 'number') { S.saveFormat = SAVE_FORMAT; }") == 1,
        'code: save() 에 saveFormat 스탬프 1곳')

# ───────────── 로컬 기능 ─────────────
def case_wipe(br, tpl, name, save_obj, expect_wiped=True, shot=None):
    ctx, pg, errs, f404 = new_page(br)
    seed(pg, save_obj)
    pg.goto(LOCAL, wait_until='load')
    pg.wait_for_timeout(2200)
    st = pg.evaluate(VERDICT_JS)
    dismiss_title(pg)
    tag = f'[{name}]'
    if expect_wiped:
        chk(SAVE_KEY in st['removed'], tag + ' removeItem(' + SAVE_KEY + ') 호출', st['removed'])
        chk(st['wiped'] == 1, tag + ' __DS_WIPED = 1', st['wiped'])
        chk(st['notice'] is True, tag + ' 정리 안내 1회 표시', st['notice'])
        chk(st['season'] == 1 and st['round'] == 0 and st['matches'] == 0,
            tag + ' 새 게임 상태(시즌1 · 0R · 0경기)', (st['season'], st['round'], st['matches']))
        chk(st['format'] == 2, tag + ' 새 세이브 saveFormat', st['format'])
        chk(st['step'] == 'club', tag + ' 창단식 1단계 대기', st['step'])
        if shot:
            pg.screenshot(path=os.path.join(OUT, shot))
    else:
        chk(SAVE_KEY not in st['removed'], tag + ' removeItem 없음', st['removed'])
        chk(st['wiped'] == 0, tag + ' __DS_WIPED = 0', st['wiped'])
        chk(st['notice'] is False, tag + ' 정리 안내 없음', st['notice'])
        chk(st['format'] == 2, tag + ' saveFormat = 2 찍힘', st['format'])
        chk(st['season'] == save_obj['season'] and st['round'] == save_obj['round'],
            tag + ' 진행 그대로', (st['season'], st['round'], save_obj['season'], save_obj['round']))
    chk(not errs, tag + ' 콘솔 오류 0', errs[:3])
    if f404:
        print('   (404: ' + ', '.join(sorted(set(f404))[:6]) + ')')
    ctx.close()
    return st

def case_flow(br, tpl):
    """삭제 → 안내 → 확인 → 창단식 / 저장 뒤 재부팅해도 다시 안 지움"""
    ctx, pg, errs, f404 = new_page(br)
    seed(pg, legacy(tpl, 1, 3, matches=3))
    pg.goto(LOCAL, wait_until='load')
    pg.wait_for_timeout(2200)
    st = pg.evaluate(VERDICT_JS)
    chk(st['notice'] is True, '[flow] 삭제 직후 안내(타이틀 아래에서 열림)', st['notice'])
    dismiss_title(pg)
    st = pg.evaluate(VERDICT_JS)
    chk(st['notice'] is True, '[flow] 게임 시작 → 안내 카드 보임', st['notice'])
    pg.screenshot(path=os.path.join(OUT, 'v104-notice-844x390.png'))
    box = pg.evaluate("""() => { const s = document.querySelector('#modal .wip-sheet');
        if (!s) { return null; } const r = s.getBoundingClientRect();
        return { w: Math.round(r.width), h: Math.round(r.height), top: Math.round(r.top),
                 vw: innerWidth, vh: innerHeight }; }""")
    chk(box and box['top'] >= 0 and box['w'] <= box['vw'] and box['h'] <= box['vh'],
        '[flow] 844×390 안내 카드 잘림 0', box)
    pg.click('#modal [data-act="wipok"]')
    pg.wait_for_timeout(1500)
    st2 = pg.evaluate(VERDICT_JS)
    chk(st2['notice'] is False, '[flow] 확인 → 안내 닫힘', st2['notice'])
    chk(st2['wiped'] == 0, '[flow] 확인 뒤 플래그 소거', st2['wiped'])
    chk(st2['step'] == 'club', '[flow] 확인 → 창단식 1단계', st2['step'])
    pg.screenshot(path=os.path.join(OUT, 'v104-after-ok-founding-844x390.png'))
    pg.evaluate("() => DS.game.save()")
    pg.goto(LOCAL, wait_until='load')
    pg.wait_for_timeout(2000)
    st3 = pg.evaluate(VERDICT_JS)
    chk(st3['wiped'] == 0 and st3['notice'] is False, '[flow] 재부팅 — 다시 안 지움 · 안내 없음',
        (st3['wiped'], st3['notice']))
    chk(SAVE_KEY not in st3['removed'], '[flow] 재부팅 removeItem 없음', st3['removed'])
    chk(st3['format'] == 2, '[flow] 재부팅 saveFormat 유지', st3['format'])
    chk(not errs, '[flow] 콘솔 오류 0', errs[:3])
    ctx.close()

def case_portrait(br, tpl):
    ctx, pg, errs, f404 = new_page(br, 390, 844)
    seed(pg, legacy(tpl, 1, 3, matches=3))
    pg.goto(LOCAL, wait_until='load')
    pg.wait_for_timeout(2200)
    pg.screenshot(path=os.path.join(OUT, 'v104-portrait-390x844-rotate.png'))
    st = pg.evaluate(VERDICT_JS)
    rot = pg.evaluate("() => ({ rot: document.body.classList.contains('rot'), "
                      "vis: (() => { const r = document.querySelector('.rotate'); return r ? getComputedStyle(r).display : null; })() })")
    chk(rot['rot'] is True, '[390×844] 세로 → 회전 안내 표시(설계값)', rot)
    chk(st['notice'] is True, '[390×844] 안내는 열려 있음(회전 안내 z300 아래)', st['notice'])
    # 세로에서는 회전 안내(z 300)가 모든 터치를 받는다 — 검수용으로만 걷고 타이틀 → 안내를 찍는다
    pg.evaluate("() => document.body.classList.remove('rot')")
    dismiss_title(pg)
    # 세로에서도 안내 카드가 390 폭에 잘리지 않는지 — 회전 안내를 잠시 걷고 잰다(검수용)
    box = pg.evaluate("""() => { document.body.classList.remove('rot');
        const s = document.querySelector('#modal .wip-sheet'); if (!s) { return null; }
        const r = s.getBoundingClientRect();
        return { notice: !!document.querySelector('#modal.on [data-act="wipok"]'),
                 w: Math.round(r.width), h: Math.round(r.height), top: Math.round(r.top),
                 vw: innerWidth, vh: innerHeight }; }""")
    chk(box and box['notice'] and box['w'] <= 390 and box['top'] >= 0 and box['h'] <= 844,
        '[390×844] 안내 카드 폭·위치 잘림 0', box)
    pg.screenshot(path=os.path.join(OUT, 'v104-notice-390x844.png'))
    chk(not errs, '[390×844] 콘솔 오류 0', errs[:3])
    ctx.close()

def case_empty(br):
    """세이브가 아예 없는 새 플레이어 — 정리 안내가 뜨면 안 된다(정리는 '있던 세이브'만)"""
    ctx, pg, errs, f404 = new_page(br)
    pg.goto(BLANK, wait_until='load')
    pg.evaluate("() => localStorage.clear()")
    pg.goto(LOCAL, wait_until='load')
    pg.wait_for_timeout(2200)
    st = pg.evaluate(VERDICT_JS)
    chk(st['wiped'] == 0 and st['notice'] is False, '[D] 세이브 없음 → 정리·안내 없음', (st['wiped'], st['notice']))
    chk(st['format'] == 2 and st['season'] == 1 and st['round'] == 0, '[D] 새 세이브 saveFormat=2 · 시즌1 0R', st['format'])
    chk(st['step'] == 'club', '[D] 창단식 1단계', st['step'])
    chk(not errs, '[D] 콘솔 오류 0', errs[:3])
    ctx.close()

def run_local(br):
    tpl = template_save(br)
    print('── 1) season1 · round3 (구세대 진행 중) → 삭제')
    case_wipe(br, tpl, 'A', legacy(tpl, 1, 3, matches=3), True, 'v104-A-wiped-844x390.png')
    print('── 2) season1 · round20 (경계 — 38R 미만) → 삭제')
    case_wipe(br, tpl, 'A2', legacy(tpl, 1, 20, matches=20), True)
    print('── 3) season1 · round38 · seasonOver → 유지')
    case_wipe(br, tpl, 'B', legacy(tpl, 1, 38, season_over=True, matches=38), False)
    print('── 4) season3 · round12 → 유지')
    case_wipe(br, tpl, 'C', legacy(tpl, 3, 12, matches=88), False)
    print('── 5) 판정 규칙 매트릭스')
    ctx, pg, errs, f404 = new_page(br)
    pg.goto(LOCAL, wait_until='load')
    pg.wait_for_timeout(1600)
    m = pg.evaluate("""() => {
      const q = DS.game.v104, cases = [
        [{season:1,round:0}, 'wiped'], [{season:1,round:3}, 'wiped'], [{season:1,round:20}, 'wiped'],
        [{season:1,round:37}, 'wiped'], [{season:1,round:38}, 'kept'], [{season:1,round:0,seasonOver:true}, 'kept'],
        [{season:2,round:0}, 'kept'], [{season:3,round:12}, 'kept'], [{season:'2'}, 'kept'], [{}, 'wiped']];
      return cases.map(function (c) { return { o: JSON.stringify(c[0]), want: c[1], got: q.verdict(c[0]) }; });
    }""")
    bad = [x for x in m if x['want'] != x['got']]
    chk(not bad, '[rule] 판정 매트릭스 10/10', bad)
    chk(pg.evaluate("() => DS.game.v104.check({season:1,round:3})") == 'wiped', '[rule] check() = wiped')
    chk(pg.evaluate("() => { const o = {season:1,round:38}; const r = DS.game.v104.check(o); "
                    "return r + '/' + o.saveFormat; }") == 'kept/2', '[rule] 살린 세이브에 saveFormat=2')
    chk(pg.evaluate("() => { const o = {season:2,round:5,saveFormat:1}; return DS.game.v104.check(o); }") == 'kept-format',
        '[rule] saveFormat 있는 세이브는 검사 안 함')
    ctx.close()
    print('── 6) 세이브 없음(신규 플레이어) — 안내 없음')
    case_empty(br)
    print('── 7) 안내 → 확인 → 창단식 → 재부팅')
    case_flow(br, tpl)
    print('── 8) 390×844 (세로)')
    case_portrait(br, tpl)

# ───────────── 라이브 ─────────────
def run_live(br):
    ctx, pg, errs, f404 = new_page(br)
    pg.goto(URL, wait_until='load')
    pg.wait_for_timeout(2600)
    ver = pg.evaluate("""() => ({
      hook: !!(window.DS && DS.game && DS.game.v104),
      format: (DS.game.state() || {}).saveFormat,
      src: [].slice.call(document.querySelectorAll('script[src]')).map(function (s) { return s.getAttribute('src'); }).join(' ') })""")
    chk(ver['hook'] is True, '[live] v104 훅 로드', ver['hook'])
    chk('js/game.js?v=104' in ver['src'], '[live] game.js?v=104', ver['src'])
    chk(ver['format'] == 2, '[live] 새 세이브 saveFormat=2', ver['format'])
    raw = pg.evaluate("() => localStorage.getItem('dot-soccer-v3-save')")
    ctx.close()
    tpl = json.loads(raw)
    ctx, pg, errs, f404 = new_page(br)
    seed(pg, legacy(tpl, 1, 3, matches=3))
    pg.goto(URL, wait_until='load')
    pg.wait_for_timeout(2600)
    st = pg.evaluate(VERDICT_JS)
    chk(SAVE_KEY in st['removed'] and st['wiped'] == 1, '[live] 구세대 세이브 삭제', st['removed'])
    chk(st['notice'] is True, '[live] 안내 표시', st['notice'])
    dismiss_title(pg)
    pg.screenshot(path=os.path.join(OUT, 'v104-LIVE-notice-844x390.png'))
    pg.click('#modal [data-act="wipok"]')
    pg.wait_for_timeout(1600)
    st2 = pg.evaluate(VERDICT_JS)
    chk(st2['step'] == 'club', '[live] 확인 → 창단식', st2['step'])
    pg.screenshot(path=os.path.join(OUT, 'v104-LIVE-founding-844x390.png'))
    pg.evaluate("() => DS.game.save()")
    pg.goto(URL, wait_until='load')
    pg.wait_for_timeout(2200)
    st3 = pg.evaluate(VERDICT_JS)
    chk(st3['wiped'] == 0 and SAVE_KEY not in st3['removed'], '[live] 재부팅 — 다시 안 지움', st3['removed'])
    chk(not errs, '[live] 콘솔 오류 0', errs[:3])
    if f404:
        print('   (404: ' + ', '.join(sorted(set(f404))[:8]) + ')')
    ctx.close()

def main():
    srv = None
    try:
        if MODE in ('local', 'all'):
            srv = start_srv()
            time.sleep(1.2)
        with sync_playwright() as p:
            br = p.chromium.launch(executable_path=CHROME if os.path.exists(CHROME) else None,
                                   args=['--no-sandbox', '--disable-dev-shm-usage'])
            if MODE in ('static', 'all'):
                check_static()
            if MODE in ('local', 'all'):
                run_local(br)
            if MODE == 'live':
                run_live(br)
            br.close()
    finally:
        if srv:
            srv.terminate()
    ok = sum(1 for r in RES if r[0])
    print(f'\n===== {ok}/{len(RES)} PASS =====')
    for good, msg, extra in RES:
        if not good:
            print('  FAIL ' + msg + '  ' + str(extra))
    sys.exit(0 if ok == len(RES) else 1)

if __name__ == '__main__':
    main()
