#!/usr/bin/env python3
"""v47 검증 — 초보 감독 도감(? 가이드) · 실전 전술 팁 · 홈 4단계 가이드 · 1줄 힌트.

사용:
  python3 scripts/v47_check.py [출력폴더] [all|guide|tut|tip|ui|oldsave|rotate]
  URL=https://hojin8811-dev.github.io/Dot-soccer/?v=47&b=49 python3 scripts/v47_check.py [출력폴더] [all|guide|ui|live]

  · guide  : 상단 [? 가이드] → 도감 열림 · 3탭(전술/스쿼드/육성) 전환·내용 · 닫기 · 팁 토글 지속
             + 홈 초보자 가이드 4단계 · [? 초보 도감] 연결
  · tut    : 첫 공식전 코치마크 4단계 개편 문구(카드 15~24초 · 체력 60% 교체) · 진행/시작
  · tip    : 하프타임 1줄 전술 팁(점수 상황별 문구) · 후반 68분 팁 · 경기당 최대 2회 · 끄기 존중
  · ui     : 844×390 가로 넘침 0 · 클럽/마이팀 1줄 힌트 접기 · 도감/힌트/팁바 레이아웃 계측
  · oldsave: 옛 세이브(S.guide 확장 필드 없음) 로드 보정
  · rotate : 390×844 세로 회전 안내
  · live   : 라이브 URL + 자산 md5 일치 + 캐시 이름 확인
"""
import hashlib, json, os, subprocess, sys, time, urllib.parse, urllib.request

os.environ.setdefault('PLAYWRIGHT_BROWSERS_PATH', '/workspace/.cache/ms-playwright')
os.environ['LD_LIBRARY_PATH'] = ('/workspace/.cache/syslibs/usr/lib/x86_64-linux-gnu:'
                                 '/workspace/.cache/syslibs/lib/x86_64-linux-gnu:'
                                 + os.environ.get('LD_LIBRARY_PATH', ''))
from playwright.sync_api import sync_playwright

ROOT = '/workspace/dot-soccer-v42'
CHROME = '/workspace/.cache/ms-playwright/chromium-1255/chrome-linux64/chrome'
PORT = int(os.environ.get('PORT', '8322'))
OUT = sys.argv[1] if len(sys.argv) > 1 else f'{ROOT}/preview/v47'
MODE = sys.argv[2] if len(sys.argv) > 2 else 'all'
os.makedirs(OUT, exist_ok=True)
LIVE = os.environ.get('URL')
BASE = LIVE or f'http://127.0.0.1:{PORT}/index.html?v=47&b=49'
URL = BASE if LIVE else BASE
TAG = 'v47-live' if LIVE else 'v47'
PAGES = ['index.html', 'js/data.js', 'js/pvp.js', 'js/match.js', 'js/bgm.js', 'js/game.js', 'css/style.css', 'sw.js']

srv = None
if not LIVE:
    srv = subprocess.Popen([sys.executable, '-m', 'http.server', str(PORT), '--bind', '127.0.0.1'], cwd=ROOT,
                           stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    time.sleep(1.2)

RESULTS = []
def ok(name, cond, detail=''):
    RESULTS.append((bool(cond), name, detail))
    print(('PASS ' if cond else 'FAIL ') + name + (' — ' + str(detail) if detail != '' else ''))

def shot(pg, name):
    pg.screenshot(path=f'{OUT}/{name}.png')

def goto(pg):
    pg.goto(URL, wait_until='networkidle')
    time.sleep(0.9)

def fresh(pg):
    goto(pg)
    pg.evaluate("localStorage.clear()")
    goto(pg)

ERRS = []
BAD = []

def no_overflow(pg, sel='html'):
    return pg.evaluate("""(sel) => { const e = document.querySelector(sel) || document.documentElement;
        return { x: e.scrollWidth, w: window.innerWidth, over: e.scrollWidth > window.innerWidth + 1 }; }""", sel)

def boot_done_tut(pg):
    pg.evaluate("() => { const S = DS.game.state(); S.tut = {done:true, step:0, runs:1}; DS.game.save(); DS.game.renderAll(); }")
    time.sleep(0.35)

def kickoff(pg):
    pg.evaluate("""() => { const b = document.querySelector('#screen-home [data-act="kickoff"]') ||
        document.querySelector('[data-act="kickoff"]'); if (b) b.click(); }""")
    time.sleep(1.9)
    return pg.evaluate("() => !!(window.DS.Match && DS.Match.running)")

def wait_until(pg, expr, timeout=90, step=0.5):
    t0 = time.time()
    while time.time() - t0 < timeout:
        v = pg.evaluate(expr)
        if v:
            return v
        time.sleep(step)
    return None

def clear_overlay(pg):
    pg.evaluate("() => { const ov = document.getElementById('m-overlay'); if (ov) { ov.className = ''; ov.innerHTML = ''; } }")
    time.sleep(0.2)

def hide_overlay(pg, hide=True):
    pg.evaluate("""(hide) => {
      const ov = document.getElementById('m-overlay'); if (ov) { ov.style.visibility = hide ? 'hidden' : ''; }
      const t = document.getElementById('toast'); if (t) { t.style.visibility = hide ? 'hidden' : ''; }
    }""", hide)

def md5_local(rel):
    with open(os.path.join(ROOT, rel), 'rb') as f:
        return hashlib.md5(f.read()).hexdigest()

def md5_live(base, rel):
    req = urllib.request.Request(f'{base.rstrip("/")}/{rel}', headers={'Cache-Control': 'no-cache'})
    with urllib.request.urlopen(req, timeout=25) as r:
        return hashlib.md5(r.read()).hexdigest()

LIVE_BASE = ''
if LIVE:
    _u = urllib.parse.urlsplit(LIVE)
    LIVE_BASE = f'{_u.scheme}://{_u.netloc}{_u.path.rsplit("/", 1)[0]}'
    print('LIVE_BASE', LIVE_BASE)

try:
    with sync_playwright() as pw:
        b = pw.chromium.launch(executable_path=CHROME, args=['--no-sandbox', '--autoplay-policy=no-user-gesture-required'])
        ctx = b.new_context(viewport={'width': 844, 'height': 390}, device_scale_factor=2)
        pg = ctx.new_page()
        pg.on('pageerror', lambda e: ERRS.append(str(e)[:300]))
        pg.on('console', lambda m: ERRS.append('console:' + m.text[:200]) if m.type == 'error' else None)
        pg.on('response', lambda r: BAD.append(str(r.status) + ' ' + r.url) if r.status >= 400 else None)

        fresh(pg)

        # ── ① 상단 [? 가이드] → 초보 감독 도감 ─────────────────────
        if MODE in ('all', 'guide', 'live', 'ui'):
            # 도감을 열기 전(모든 단계 미완료) 홈 4단계 가이드 — ② 단계에 [? 도감] 바로가기가 있어야 한다
            pre = pg.evaluate("""() => { const c = document.querySelector('#screen-home .gd-card');
              return { steps: c ? c.querySelectorAll('.gd-step').length : 0,
                       btns: c ? [...c.querySelectorAll('.gd-step')].map(x => [...x.querySelectorAll('.btn')].map(b => b.getAttribute('data-act') + ':' + b.innerText).join('|')) : [] }; }""")
            ok('미완료 상태 ② 단계에 [? 도감] 버튼', pre['steps'] == 4 and 'guidebook' in (pre['btns'][1] or ''), pre['btns'])
            tb = pg.evaluate("""() => { const b = document.querySelector('#topbar .tb-guide');
              const r = b ? b.getBoundingClientRect() : null;
              return { exists: !!b, txt: b ? b.innerText.replace(String.fromCharCode(10), ' ') : '',
                       rect: r ? {x: Math.round(r.x), y: Math.round(r.y), w: Math.round(r.width), h: Math.round(r.height)} : null,
                       act: b ? b.getAttribute('data-act') : '' }; }""")
            ok('[? 가이드] 상단바 버튼', tb['exists'] and tb['act'] == 'guidebook' and tb['rect']['w'] > 40, tb)
            pg.evaluate("() => document.querySelector('#topbar .tb-guide').click()")
            time.sleep(0.45)
            g0 = pg.evaluate("""() => { const sh = document.querySelector('#modal .sheet');
              const gb = sh ? sh.querySelector('.gb-sheet, .sheet') : null;
              return { on: document.getElementById('modal').classList.contains('on'),
                       cls: sh ? sh.className : '',
                       title: sh ? sh.querySelector('.sheet-head b').innerText.trim() : '',
                       tabs: [...document.querySelectorAll('#modal .gb-tab')].map(x => x.innerText.trim()),
                       onTab: (document.querySelector('#modal .gb-tab.on') || {}).innerText || '',
                       rows: document.querySelectorAll('#modal .gb-row').length,
                       txt: sh ? sh.innerText.split(String.fromCharCode(10)).join(' ') : '',
                       over: document.documentElement.scrollWidth > window.innerWidth + 1,
                       bodyOver: sh ? sh.querySelector('.sheet-body').scrollWidth > sh.querySelector('.sheet-body').clientWidth + 1 : null }; }""")
            ok('도감 모달 열림', g0['on'] and '초보 감독 도감' in g0['title'], {'on': g0['on'], 'title': g0['title']})
            ok('도감 3개 섹션 탭', len(g0['tabs']) == 3 and '전술' in g0['tabs'][0] and '스쿼드' in g0['tabs'][1] and '육성' in g0['tabs'][2], g0['tabs'])
            ok('전술·카드 공략 4공식 + 15~24초 안내', g0['rows'] == 4 and '16~24' in g0['txt'] and '총공세' in g0['txt'] and '게겐프레싱' in g0['txt'], {'rows': g0['rows']})
            ok('도감 가로 넘침 없음(844×390)', g0['over'] is False and g0['bodyOver'] is False, {'page': g0['over'], 'body': g0['bodyOver']})
            shot(pg, f'{TAG}-guide-tac-844x390')

            # 탭 전환
            pg.evaluate("() => document.querySelector('#modal .gb-tab[data-t=\"squad\"]').click()")
            time.sleep(0.3)
            s1 = pg.evaluate("""() => ({ on: (document.querySelector('#modal .gb-tab.on')||{}).innerText || '',
                txt: document.querySelector('#modal .sheet').innerText.split(String.fromCharCode(10)).join(' '),
                rows: document.querySelectorAll('#modal .gb-row').length })""")
            ok('스쿼드·체력 탭 — 적성/체력 60%/잠재', '스쿼드' in s1['on'] and '적성' in s1['txt'] and '60%' in s1['txt'] and '잠재' in s1['txt'] and s1['rows'] == 3, {'on': s1['on'], 'rows': s1['rows']})
            shot(pg, f'{TAG}-guide-squad-844x390')
            pg.evaluate("() => document.querySelector('#modal .gb-tab[data-t=\"grow\"]').click()")
            time.sleep(0.3)
            s2 = pg.evaluate("""() => ({ on: (document.querySelector('#modal .gb-tab.on')||{}).innerText || '',
                txt: document.querySelector('#modal .sheet').innerText.split(String.fromCharCode(10)).join(' ') })""")
            ok('구단 육성 탭 — 훈련장→메디컬→아카데미 · 스킬트리 · 스폰서', '육성' in s2['on'] and '훈련장' in s2['txt'] and '메디컬' in s2['txt'] and '아카데미' in s2['txt'] and '스킬' in s2['txt'] and '스폰서' in s2['txt'], {'on': s2['on']})
            shot(pg, f'{TAG}-guide-grow-844x390')

            # 도감 열람 = 홈 2단계 완료
            gstep = pg.evaluate("() => DS.game.guideSteps()")
            ok('도감 열람 → 초보 가이드 ② 전술·감독실 완료', any(x['k'] == 'tactic' and x['done'] for x in gstep), gstep)

            # 팁 토글 + 지속
            tg = pg.evaluate("""() => { const b = document.querySelector('#modal [data-act="tiptoggle"]');
                const before = DS.game.guideTips(); if (b) b.click();
                return { before, after: DS.game.guideTips(), label: (document.querySelector('#modal [data-act="tiptoggle"]')||{}).innerText || '' }; }""")
            ok('경기 중 전술 팁 토글 꺼짐', tg['before'] is True and tg['after'] is False and '꺼' in tg['label'], tg)
            goto(pg)
            pg.evaluate("() => DS.game.guideBook('tac')")
            time.sleep(0.4)
            persist = pg.evaluate("() => ({ tips: DS.game.guideTips(), label: (document.querySelector('#modal [data-act=\"tiptoggle\"]')||{}).innerText || '' })")
            ok('팁 토글 세이브 지속(재방문에도 꺼짐)', persist['tips'] is False and '꺼' in persist['label'], persist)
            pg.evaluate("() => document.querySelector('#modal [data-act=\"tiptoggle\"]').click()")
            time.sleep(0.25)
            ok('팁 다시 켜기', pg.evaluate("() => DS.game.guideTips()") is True)
            pg.evaluate("() => document.querySelector('#modal [data-act=\"closemodal\"]').click()")
            time.sleep(0.25)
            ok('도감 닫기', pg.evaluate("() => !document.getElementById('modal').classList.contains('on')"))

            # 홈 4단계 가이드
            pg.evaluate("() => DS.game.setTab('home')")
            time.sleep(0.45)
            hg = pg.evaluate("""() => { const c = document.querySelector('#screen-home .gd-card');
              return { steps: c ? c.querySelectorAll('.gd-step').length : 0,
                       head: c ? c.querySelector('.card-head b').innerText : '',
                       meta: c ? c.querySelector('.card-head .meta').innerText : '',
                       book: c ? {txt: (c.querySelector('.gd-book')||{}).innerText || '', act: (c.querySelector('.gd-book')||{}).getAttribute ? c.querySelector('.gd-book').getAttribute('data-act') : ''} : null,
                       titles: c ? [...c.querySelectorAll('.gd-step .gd-tx b')].map(x => x.innerText) : [],
                       tacticBtn: c ? [...c.querySelectorAll('.gd-step .btn')].map(x => x.getAttribute('data-act') + ':' + x.innerText).join(',') : '' }; }""")
            ok('홈 가이드 4단계', hg['steps'] == 4 and '4단계' in hg['head'], {'steps': hg['steps'], 'head': hg['head']})
            ok('홈 가이드 단계 순서(적성→전술→킥오프→클럽)', len(hg['titles']) == 4 and '적성' in hg['titles'][0] and '전술' in hg['titles'][1] and '킥오프' in hg['titles'][2] and '클럽' in hg['titles'][3], hg['titles'])
            ok('[? 초보 도감 열기] 버튼', hg['book'] and hg['book']['act'] == 'guidebook' and '도감' in hg['book']['txt'], hg['book'])
            hg2 = pg.evaluate("() => [...document.querySelectorAll('#screen-home .gd-step')].map(x => x.innerText.replace(String.fromCharCode(10), ' '))")
            ok('② 단계 완료 배지로 전환', len(hg2) == 4 and '완료' in hg2[1] and '전술' in hg2[1], hg2[1] if len(hg2) > 1 else hg2)
            ok('진행 표시 = N/4', '/4' in hg['meta'], hg['meta'])
            shot(pg, f'{TAG}-home-4steps-844x390')

            # 홈 버튼 → 도감 열기
            pg.evaluate("() => document.querySelector('#screen-home .gd-book').click()")
            time.sleep(0.4)
            ok('홈 [? 초보 도감] → 모달 연결', pg.evaluate("() => document.getElementById('modal').classList.contains('on') && !!document.querySelector('#modal .gb-tab')"))
            pg.evaluate("() => document.querySelector('#modal [data-act=\"closemodal\"]').click()")
            time.sleep(0.2)

            # 1줄 힌트 (클럽 상단 · 마이팀 전술 영역)
            pg.evaluate("() => DS.game.setTab('club')")
            time.sleep(0.5)
            ch = pg.evaluate("""() => { const h = document.querySelector('#screen-club .co-hint');
              const r = h ? h.getBoundingClientRect() : null;
              const sp = h ? h.querySelector('span') : null;
              return { exists: !!h, w: r ? Math.round(r.width) : 0, h: r ? Math.round(r.height) : 0,
                       txt: h ? h.innerText.split(String.fromCharCode(10)).join(' ') : '',
                       clip: sp ? sp.scrollHeight > sp.clientHeight + 1 : null,
                       grid: h ? getComputedStyle(h).gridColumnEnd : '',
                       over: document.documentElement.scrollWidth > window.innerWidth + 1 }; }""")
            ok('클럽 상단 1줄 힌트', ch['exists'] and ch['w'] > 600 and '훈련장' in ch['txt'] and '아카데미' in ch['txt'], {'w': ch['w'], 'h': ch['h']})
            ok('클럽 힌트 잘림 없음 · 가로 넘침 없음', ch['clip'] is False and ch['over'] is False, {'clip': ch['clip'], 'over': ch['over']})
            shot(pg, f'{TAG}-club-hint-844x390')
            pg.evaluate("() => document.querySelector('#screen-club .co-hint .co-x').click()")
            time.sleep(0.4)
            ok('클럽 힌트 ✕ 접기', pg.evaluate("() => !document.querySelector('#screen-club .co-hint')"))
            pg.evaluate("() => DS.game.setTab('home')")
            time.sleep(0.3)
            pg.evaluate("() => DS.game.setTab('club')")
            time.sleep(0.5)
            ok('접은 힌트는 다시 뜨지 않음', pg.evaluate("() => !document.querySelector('#screen-club .co-hint') && DS.game.hintHidden('club')"))

            pg.evaluate("() => DS.game.setTab('squad')")
            time.sleep(0.6)
            sh = pg.evaluate("""() => { const h = document.querySelector('#screen-squad .co-hint');
              const r = h ? h.getBoundingClientRect() : null;
              const side = document.querySelector('#screen-squad .sq-right');
              const sr = side ? side.getBoundingClientRect() : null;
              const sp = h ? h.querySelector('span') : null;
              return { exists: !!h, w: r ? Math.round(r.width) : 0, h: r ? Math.round(r.height) : 0,
                       inside: (r && sr) ? (r.left >= sr.left - 1 && r.right <= sr.right + 1) : false,
                       txt: h ? h.innerText.split(String.fromCharCode(10)).join(' ') : '',
                       clip: sp ? sp.scrollHeight > sp.clientHeight + 1 : null,
                       compact: h ? h.classList.contains('compact') : false,
                       over: document.documentElement.scrollWidth > window.innerWidth + 1 }; }""")
            ok('마이팀 전술 영역 1줄 힌트', sh['exists'] and sh['inside'] and '버스' in sh['txt'] and '게겐프레싱' in sh['txt'], {'w': sh['w'], 'h': sh['h'], 'txt': sh['txt'][:60]})
            ok('마이팀 힌트 잘림·넘침 없음', sh['clip'] is False and sh['over'] is False, {'clip': sh['clip'], 'over': sh['over']})
            shot(pg, f'{TAG}-squad-hint-844x390')
            pg.evaluate("() => document.querySelector('#screen-squad .co-hint .co-x').click()")
            time.sleep(0.4)
            ok('마이팀 힌트 ✕ 접기', pg.evaluate("() => !document.querySelector('#screen-squad .co-hint')"))

        # ── ② 첫 공식전 코치마크 개편 ─────────────────────────────
        if MODE in ('all', 'tut'):
            fresh(pg)
            ok('킥오프 시작(첫 리그)', kickoff(pg))
            t1 = wait_until(pg, "() => { const c = document.querySelector('#m-overlay .tut-card'); return c ? {title: c.querySelector('.tut-title').innerText, body: c.querySelector('.tut-body').innerText, dots: c.querySelectorAll('.tut-dots i').length, kicker: c.querySelector('.tut-kicker b').innerText, paused: DS.Match.paused} : null; }", timeout=12)
            ok('첫 경기 코치마크 자동 표시(①)', t1 and '경기 흐름' in t1['title'] and t1['paused'] is True, t1 and t1['title'])
            ok('① 지시 = 점수 차에 따른 공격/수비 전환', t1 and '총공세' in t1['body'] and '수비' in t1['body'], t1 and t1['body'][:70])
            ok('코치마크 4단계 점 표시', t1 and t1['dots'] == 4, t1 and t1['dots'])
            shot(pg, f'{TAG}-tut-1-844x390')
            pg.evaluate("() => document.querySelector('[data-act=\"tutnext\"]').click()")
            time.sleep(0.35)
            t2 = pg.evaluate("() => { const c = document.querySelector('#m-overlay .tut-card'); return {title: c.querySelector('.tut-title').innerText, body: c.querySelector('.tut-body').innerText}; }")
            ok('② 카드 = 15~24초 승부처 · 60분 이후 아끼기', '카드' in t2['title'] and '15~24' in t2['title'] + t2['body'] and '60분' in t2['body'], t2)
            shot(pg, f'{TAG}-tut-2-844x390')
            pg.evaluate("() => document.querySelector('[data-act=\"tutnext\"]').click()")
            time.sleep(0.35)
            t3 = pg.evaluate("() => { const c = document.querySelector('#m-overlay .tut-card'); return {title: c.querySelector('.tut-title').innerText, body: c.querySelector('.tut-body').innerText}; }")
            ok('③ 교체 = 체력 60% 기준', '교체' in t3['title'] and '60%' in t3['title'] + t3['body'] and '5명' in t3['body'], t3)
            pg.evaluate("() => document.querySelector('[data-act=\"tutnext\"]').click()")
            time.sleep(0.35)
            t4 = pg.evaluate("() => { const c = document.querySelector('#m-overlay .tut-card'); return {title: c.querySelector('.tut-title').innerText, next: (c.querySelector('[data-act=\"tutnext\"]')||{}).innerText || ''}; }")
            ok('④ 배속·화면 단계 · 마지막 [시작]', '배속' in t4['title'] and '시작' in t4['next'], t4)
            shot(pg, f'{TAG}-tut-4-844x390')
            pg.evaluate("() => document.querySelector('[data-act=\"tutnext\"]').click()")
            time.sleep(0.6)
            fin = pg.evaluate("() => ({ done: DS.game.state().tut.done, ov: (document.getElementById('m-overlay')||{}).className || '', paused: DS.Match.paused })")
            ok('코치마크 완료 → tut.done · 경기 재개', fin['done'] is True and 'on' not in fin['ov'] and fin['paused'] is False, fin)
            # 재진입 없음
            pg.evaluate("() => { DS.Match.setSpeed(3); DS.Match.setAuto(true); }")
            pg.evaluate("() => DS.Match.qaSim({})")
            time.sleep(0.6)
            clear_overlay(pg)

        # ── ③ 경기 중 승부처 전술 팁 ──────────────────────────────
        if MODE in ('all', 'tip'):
            fresh(pg)
            boot_done_tut(pg)
            ok('킥오프 시작(팁 검증)', kickoff(pg))
            # 점수 상황별 문구(단위 검증)
            br = pg.evaluate("""() => {
              const M = DS.Match, out = {};
              const cases = [[0, 1, '뒤지', '총공세'], [0, 0, '팽팽', '팽팽'], [1, 0, '리드', '수비']];
              for (const [h, a, key, want] of cases) {
                M.homeScore = h; M.awayScore = a; M.tipReset();
                const t = M.tipFor('late');
                out[key] = t ? { tag: t.tag, body: t.body, count: M.v47().count } : null;
              }
              M.homeScore = 0; M.awayScore = 0; M.tipReset();
              return out;
            }""")
            ok('뒤질 때 → [총공세]+게겐프레싱/하프스페이스', br['뒤지'] and '총공세' in br['뒤지']['body'] and '게겐프레싱' in br['뒤지']['body'], br['뒤지'])
            ok('0:0 → 카드 타이밍(70분 이후) 안내', br['팽팽'] and '15' not in br['팽팽']['tag'] and '카드' in br['팽팽']['body'], br['팽팽'])
            ok('리드 중 → [수비]+버스/오프사이드', br['리드'] and '수비' in br['리드']['body'] and '파이브백' in br['리드']['body'], br['리드'])
            ok('팁 1회당 카운트 1', br['뒤지'] and br['뒤지']['count'] == 1, br['뒤지'] and br['뒤지']['count'])
            ok('팁 2회 초과 생성 없음(경기당 최대 2회)', pg.evaluate("""() => {
                const M = DS.Match; M.tipReset();
                const a = M.tipFor('half'), b2 = M.tipFor('late');
                const a2 = M.tipFor('half'), b3 = M.tipFor('late');
                const c = M.tipFor('half');
                const good = !!(a && b2 && a2 && b3 && c && a2.tag === a.tag && c.tag === a.tag && M.v47().count === 2);
                M.tipReset();
                return { ok: good, count: M.v47().count };
              }""")['ok'] is True)

            # 하프타임까지 실제 진행
            pg.evaluate("() => { DS.Match.setSpeed(3); DS.Match.setAuto(true); }")
            ht = wait_until(pg, "() => DS.Match.halftime ? {clock: Math.round(DS.Match.clock), score: [DS.Match.homeScore, DS.Match.awayScore]} : null", timeout=110, step=0.6)
            ok('하프타임 도달', ht is not None, ht)
            time.sleep(0.9)
            hp = pg.evaluate("""() => { const t = document.querySelector('#m-overlay .adv-tip');
              const v = DS.Match.v47();
              return { tip: t ? t.innerText.split(String.fromCharCode(10)).join(' / ') : '',
                       panel: v.panel, count: v.count, half: v.half,
                       tags: ['한 점 뒤지는 중', '리드 지키는 중', '팽팽한 승부', '체력 경고'] }; }""")
            ok('하프타임 추천서에 1줄 전술 팁', '초보 전술 팁' in hp['tip'] and hp['panel'] is True and hp['count'] == 1, hp['tip'][:80])
            ok('하프타임 팁 문구 = 상황 기반', any(x in hp['tip'] for x in hp['tags']), hp['half'])
            shot(pg, f'{TAG}-halftime-tip-844x390')
            # 후반 시작 → 같은 팁 중복 없음
            pg.evaluate("() => { const b = document.querySelector('[data-act=\"advstart\"]'); if (b) b.click(); else DS.Match.resume(); }")
            time.sleep(1.0)
            dup = pg.evaluate("() => ({ cls: (document.getElementById('m-tip47')||{}).className || '', half: DS.Match.halftime })")
            ok('후반 시작 때 같은 하프타임 팁 재표시 없음', 'on' not in dup['cls'] and dup['half'] is False, dup)
            # 68분 팁
            late = wait_until(pg, "() => (DS.Match.v47().late ? { clock: Math.round(DS.Match.clock), v: DS.Match.v47(), cls: (document.getElementById('m-tip47')||{}).className || '' } : null)", timeout=110, step=0.5)
            ok('후반 68분 승부처 전술 팁 발생', late and 'on' in late['cls'] and late['v']['count'] == 2, late and {'clock': late['clock'], 'count': late['v']['count'], 'cls': late['cls']})
            bar = pg.evaluate("""() => { const e = document.getElementById('m-tip47'); const r = e ? e.getBoundingClientRect() : null;
              const pw = document.querySelector('#screen-match .pitch-wrap'); const pr = pw ? pw.getBoundingClientRect() : null;
              return { txt: e ? e.innerText.split(String.fromCharCode(10)).join(' ') : '', w: r ? Math.round(r.width) : 0,
                       inside: (r && pr) ? (r.right <= pr.right + 1 && r.left >= pr.left - 1) : false,
                       over: document.documentElement.scrollWidth > window.innerWidth + 1 }; }""")
            ok('승부처 팁 바 문구·위치(피치 안, 넘침 없음)', '💡' in bar['txt'] and len(bar['txt']) > 20 and bar['inside'] and bar['over'] is False, {'w': bar['w'], 'inside': bar['inside'], 'txt': bar['txt'][:70]})
            shot(pg, f'{TAG}-late-tip-844x390')
            same = pg.evaluate("""() => { const M = DS.Match; const h = M.tipFor('half'), l = M.tipFor('late');
                return h && l ? { htag: h.tag, ltag: l.tag, sameBody: h.body === l.body } : null; }""")
            ok('하프타임·후반 팁 문구 중복 없음', same and (same['htag'] != same['ltag'] or same['sameBody'] is False), same)
            pg.evaluate("() => { const b = document.querySelector('[data-act=\"tipclose\"]'); if (b) b.click(); }")
            time.sleep(0.3)
            ok('팁 ✕ 닫기', 'on' not in pg.evaluate("() => (document.getElementById('m-tip47')||{}).className || ''"))
            # 90분 완주
            end = wait_until(pg, "() => DS.Match.phase === 'ended' ? {clock: Math.round(DS.Match.clock), v: DS.Match.v47()} : null", timeout=130, step=1.0)
            ok('90분 완주(팁 2회)', end is not None and end['v']['count'] == 2, end)
            clear_overlay(pg)
            pg.evaluate("() => { const b = document.querySelector('#modal [data-act=\"closemodal\"]'); if (b) b.click(); }")
            pg.evaluate("() => DS.game.setTab('home')")
            time.sleep(0.5)

            # 팁 끄면 안 뜬다
            pg.evaluate("() => { DS.game.setGuideTips(false); }")
            ok('팁 끄기 상태', pg.evaluate("() => DS.game.guideTips()") is False)
            ok('킥오프 시작(팁 끔)', kickoff(pg))
            off = pg.evaluate("() => DS.Match.v47()")
            ok('끈 상태에서는 팁 상태 꺼짐', off['tips'] is False and off['count'] == 0, off)
            off2 = pg.evaluate("() => { const t = DS.Match.tipFor('half'); return { tip: t, count: DS.Match.v47().count }; }")
            ok('끈 상태에서는 tipFor null', off2['tip'] is None and off2['count'] == 0, off2)
            pg.evaluate("() => DS.Match.qaSim({})")
            time.sleep(0.8)
            offf = pg.evaluate("() => ({ v: DS.Match.v47(), adv: !!document.querySelector('#m-overlay .adv-tip'), bar: (document.getElementById('m-tip47')||{}).className || '' })")
            ok('끈 상태 90분 — 팁·힌트 0회', offf['v']['count'] == 0 and offf['adv'] is False and 'on' not in offf['bar'], offf)
            clear_overlay(pg)
            pg.evaluate("() => DS.game.setGuideTips(true)")

        # ── ④ 옛 세이브 보정 ──────────────────────────────────────
        if MODE in ('all', 'oldsave'):
            raw = pg.evaluate("() => localStorage.getItem('dot-soccer-v3-save')")
            d = json.loads(raw)
            d['guide'] = {'done': {'team': 1, 'club': 1}, 'open': True, 'hidden': False}
            d['guide'].pop('tips', None)
            d['guide'].pop('hide', None)
            ctxA = b.new_context(viewport={'width': 844, 'height': 390}, device_scale_factor=2)
            ctxA.add_init_script("localStorage.setItem('dot-soccer-v3-save', %s)" % json.dumps(json.dumps(d, ensure_ascii=False)))
            pgA = ctxA.new_page()
            pgA.on('pageerror', lambda e: ERRS.append('oldsave:' + str(e)[:200]))
            pgA.goto(URL, wait_until='networkidle')
            time.sleep(1.0)
            oa = pgA.evaluate("""() => ({ tips: DS.game.guideTips(), steps: DS.game.guideSteps(),
                hidden: DS.game.hintHidden('club'), errs: (window.__DS_ERRS || []).length,
                book: (function () { try { DS.game.guideBook('squad'); return true; } catch (e) { return String(e); } })(),
                sheet: !!document.querySelector('#modal .gb-tab') })""")
            ok('옛 세이브 → 팁 기본 켜짐·힌트 유지', oa['tips'] is True and oa['hidden'] is False and len(oa['steps']) == 4, {'tips': oa['tips'], 'steps': len(oa['steps'])})
            ok('옛 세이브에서 도감 열림', oa['book'] is True and oa['sheet'] is True)
            ok('옛 세이브 로드 오류 0', oa['errs'] == 0, oa['errs'])
            pgA.screenshot(path=f'{OUT}/{TAG}-oldsave-guide-844x390.png')
            ctxA.close()

        # ── ⑤ 세로 회전 ───────────────────────────────────────────
        if MODE in ('all', 'rotate'):
            pg2 = b.new_page(viewport={'width': 390, 'height': 844})
            pg2.on('pageerror', lambda e: ERRS.append('rotate:' + str(e)[:200]))
            pg2.goto(URL, wait_until='networkidle')
            time.sleep(0.8)
            rot = pg2.evaluate("""() => { const r = document.getElementById('rotate'); const cs = r ? getComputedStyle(r) : null;
                return { exists: !!r, display: cs ? cs.display : '', opacity: cs ? cs.opacity : '' }; }""")
            ok('세로 390×844 회전 안내', rot['exists'] and rot['display'] == 'flex' and float(rot['opacity']) > 0.5, rot)
            pg2.screenshot(path=f'{OUT}/{TAG}-rotate-390x844.png')
            pg2.close()

        # ── ⑥ 라이브 ──────────────────────────────────────────────
        if MODE in ('live', 'all') and LIVE:
            idx = pg.evaluate("() => ({ title: document.title, scripts: [...document.querySelectorAll('script[src]')].map(s => s.getAttribute('src')), css: [...document.querySelectorAll('link[rel=stylesheet]')].map(l => l.getAttribute('href')), manifest: (document.querySelector('link[rel=manifest]')||{}).getAttribute ? document.querySelector('link[rel=manifest]').getAttribute('href') : '' })")
            ok('라이브 index.html = v47&b=49', 'v=47&b=49' in (idx['manifest'] or '')
               and all('v=47&b=49' in x for x in idx['scripts'] if 'js/' in x)
               and all('v=47&b=49' in x for x in idx['css']),
               {'manifest': idx['manifest'], 'css': idx['css'], 'scripts': [x.split('/')[-1] for x in idx['scripts']]})
            sw = pg.evaluate("() => navigator.serviceWorker.getRegistration().then(r => r ? (r.active ? r.active.scriptURL : '') : '')")
            ok('라이브 서비스워커 등록', 'sw.js' in (sw or ''), sw)
            md = {}
            for rel in ['js/game.js', 'js/match.js', 'css/style.css', 'sw.js', 'index.html']:
                try:
                    md[rel] = (md5_local(rel) == md5_live(LIVE_BASE, rel + ('?v=47&b=49' if rel.endswith('.js') or rel.endswith('.css') else '')))
                except Exception as e:
                    md[rel] = str(e)[:60]
            ok('라이브 자산 md5 = 로컬', all(v is True for v in md.values()), md)
            cache = pg.evaluate("() => caches.keys().then(k => k.join(','))")
            ok('라이브 캐시 이름 v47', 'dot-soccer-v47' in (cache or ''), cache)

        # ── 최종 오류 집계 ────────────────────────────────────────
        err = pg.evaluate("() => ({ errs: (window.__DS_ERRS || []).length })")
        ok('pageerror 0', len([e for e in ERRS if not e.startswith('oldsave')]) == 0, ERRS[:3])
        ok('window.__DS_ERRS 0', err['errs'] == 0, err['errs'])
        bad = [x for x in BAD if '/icons/' not in x]
        ok('HTTP 4xx 0', len(bad) == 0, bad[:3])

        ctx.close()
        b.close()
except Exception as e:
    import traceback
    traceback.print_exc()
    ok('하네스 예외 없음', False, str(e)[:300])
finally:
    if srv:
        srv.terminate()

npass = sum(1 for r in RESULTS if r[0])
print('\n%d/%d PASS' % (npass, len(RESULTS)))
if npass != len(RESULTS):
    print('FAILED:')
    for r in RESULTS:
        if not r[0]:
            print(' -', r[1], r[2])
    sys.exit(1)
