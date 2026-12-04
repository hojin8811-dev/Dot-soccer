#!/usr/bin/env python3
"""꼬마일레븐 FC v90 검수 — ① 전신 비서 무대(시안 A 첫 브리핑 · 시안 B 경기 후/특별 이벤트 보고)
② 등장·퇴장 애니메이션 ③ 844×390 좌표 ④ 방어 코드 5건(B-02·B-03·B-05·B-09·B-10/B-11)
⑤ v89 회귀(비서실·첫 브리핑 문구·경기 후 보고·배너·이적시장·은퇴·컨디션) ⑥ 라이브 배포.

배경: 호진님 지시 — 구단 비서를 "게임 위에 서 있는 기상캐스터"처럼 전신으로 세우고
      (시안 A·B 본게임 적용), 유효 방어 코드 5건을 함께 넣는다.

사용:
  python3 scripts/v90_check.py ver cast brief event guard ui regress
  python3 scripts/v90_check.py ver live
"""
import os, sys, time, re, json, subprocess, hashlib, urllib.request
os.environ.setdefault('PLAYWRIGHT_BROWSERS_PATH', '/workspace/.pw-browsers')
os.environ['LD_LIBRARY_PATH'] = '/workspace/.cache/syslibs/usr/lib/x86_64-linux-gnu'
from playwright.sync_api import sync_playwright  # noqa: E402

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PORT = int(os.environ.get('PORT', '8895'))
MODES = sys.argv[1:] or ['ver', 'cast', 'brief', 'event', 'guard', 'ui', 'regress']
LIVE = 'live' in MODES
SHOT = os.path.join(REPO, 'preview/v90')
os.makedirs(SHOT, exist_ok=True)
Q = '?v=90&b=93'
BASE = 'https://hojin8811-dev.github.io/Dot-soccer/' if LIVE else 'http://127.0.0.1:%d/' % PORT
RES, ERRS = [], []


def chk(ok, msg, extra=''):
    RES.append((bool(ok), msg, str(extra)))
    print(('PASS ' if ok else 'FAIL ') + msg + (('  [' + str(extra)[:320] + ']') if extra != '' else ''), flush=True)


def rd(p):
    return open(os.path.join(REPO, p), encoding='utf-8').read()


def md5(rel):
    return hashlib.md5(open(os.path.join(REPO, rel), 'rb').read()).hexdigest()


def hook(pg):
    def _con(m):
        if m.type != 'error':
            return
        t = m.text[:200]
        if 'Failed to load resource' in t and '404' in t:
            return
        ERRS.append('console: ' + t)
    pg.on('console', _con)
    pg.on('pageerror', lambda e: ERRS.append('pageerror: ' + str(e)[:240]))

    def _resp(r):
        if r.status >= 400 and '/assets/portraits/' not in r.url and '/assets/managers/' not in r.url:
            ERRS.append('http%d %s' % (r.status, r.url))
    pg.on('response', _resp)


def boot(pg, fresh=True):
    pg.set_viewport_size({'width': 844, 'height': 390})
    pg.goto(BASE + Q + '&notitle=1', wait_until='load')
    pg.wait_for_timeout(1500 if not LIVE else 2800)
    if fresh:
        pg.evaluate("""() => { localStorage.clear(); DS.game.defaultState();
            const S = DS.game.state(); S.secretary.tut.done = true; S.tut = {done:true, step:0, runs:1};
            DS.game.save(); DS.game.renderAll(); DS.game.closeModal();
            const m = document.getElementById('m-sec'); if (m) { m.classList.remove('on'); m.className = ''; m.innerHTML = ''; }
            const t = document.getElementById('toast'); if (t) { t.classList.remove('on'); }
            document.body.classList.remove('sec-open'); }""")
        pg.wait_for_timeout(360)


def rect(pg, sel):
    return pg.evaluate("""(s) => { const e = document.querySelector(s); if (!e) { return null; }
        const r = e.getBoundingClientRect();
        return {x: Math.round(r.x), y: Math.round(r.y), w: Math.round(r.width), h: Math.round(r.height),
                bottom: Math.round(r.bottom), right: Math.round(r.right)}; }""", sel)


def css(pg, sel, prop):
    return pg.evaluate("""(a) => { const e = document.querySelector(a[0]); if (!e) { return null; }
        return getComputedStyle(e)[a[1]]; }""", [sel, prop])


FAKE_REPORT_JS = """(S) => { S.round = 3; S.condition = 34; S.totals.matches = 3;
  S.lastReport = { season: S.season, round: 3, roundLabel: '3라운드', homeScore: 2, awayScore: 1,
    awayName: '한성 레전드', homeName: S.club.name, homeShort: '꼬마일레븐', awayShort: '한성',
    goals: [{min:12,half:0,side:'away',name:'박준'},{min:78,half:1,side:'home',name:'오세훈',assist:'김도윤'},{min:88,half:1,side:'home',name:'김도윤'}],
    mvp: {name:'오세훈'}, mvpRating: 7.6, reward: 1200, xg:[1.8,1.1], possession:[54,46] };
  S.lastResult = { homeName: S.club.name, awayName: '한성 레전드', gf: 2, ga: 1, mvp: '오세훈', mvpRating: 7.6, reward: 1200 }; }"""


# ─────────────────────────── ver ───────────────────────────
def check_ver():
    print('\n== ver: 버전 문자열 · 전신 비서 자산/구현 지점 ==', flush=True)
    ih, sw, mf, gm, dt, cs, mt = (rd('index.html'), rd('sw.js'), rd('manifest.webmanifest'),
                                  rd('js/game.js'), rd('js/data.js'), rd('css/style.css'), rd('js/match.js'))
    chk(ih.count('v=90&b=93') >= 10, 'index.html 캐시 버스터 v=90&b=93', ih.count('v=90&b=93'))
    chk('v=89&b=92' not in ih and 'v=89&b=92' not in sw and 'v=89&b=92' not in mf,
        'v=89&b=92 잔재 0', (ih.count('v=89&b=92'), sw.count('v=89&b=92'), mf.count('v=89&b=92')))
    chk('dot-soccer-v90' in sw, 'sw 캐시 이름 v90', re.findall(r'dot-soccer-v[\w-]+', sw)[:1])
    chk('index.html?v=90&b=93' in mf, 'manifest start_url v90', re.findall(r'index\.html\?[^"]+', mf)[:1])
    chk('<title>' in ih and 'v90' in ih.split('<title>')[1][:80], 'title 에 v90', ih.split('<title>')[1][:60])
    chk('기상캐스터' in ih or '전신' in ih, 'meta description 에 전신 비서', ih.count('전신'))
    # 전신 자산
    art = 'assets/secretaries/sec_haneul_full.webp'
    chk(os.path.exists(os.path.join(REPO, art)), '전신 아트 sec_haneul_full.webp 존재', art)
    chk(os.path.getsize(os.path.join(REPO, art)) <= 160000, '전신 아트 <= 160KB(모바일 부담 없음)',
        os.path.getsize(os.path.join(REPO, art)) if os.path.exists(os.path.join(REPO, art)) else 'missing')
    chk('sec_haneul_full.webp' in sw, 'sw 오프라인 캐시에 전신 아트', sw.count('sec_haneul_full.webp'))
    # 데이터/구현 지점
    chk("fullArt: 'assets/secretaries/sec_haneul_full.webp'" in dt, 'data.js — 한하늘 fullArt 필드')
    chk('fullArt' in dt.split('var SECRETARIES')[0], 'SECRETARIES 주석에 fullArt 규칙(전신 없는 비서는 art 로 대체)')
    chk('function secFullArt' in gm and 'function secHasFull' in gm, 'game.js — fullArt fallback 헬퍼')
    chk('function secStageOpen' in gm and 'function secStagePaint' in gm and 'function secAnimatedClose' in gm,
        'game.js — 전신 무대 열기/교체/퇴장')
    chk('function secEventBriefHTML' in gm and 'function secShowEventBrief' in gm, 'game.js — 특별 이벤트 보고 카드')
    chk('secCastIn' in cs and 'secCastOut' in cs and '.sec-cast' in cs and '.sec--a' in cs and '.sec--b' in cs,
        'style.css — 전신 무대·등장/퇴장 애니메이션')
    chk('translateX(100px)' in cs and '.45s' in cs and '.35s' in cs, '등장 translateX(100px) 0.45s · 퇴장 0.35s')
    chk('rgba(4,16,13,.94)' in cs and 'rgba(4,16,13,.90)' in cs and 'rgba(4,16,13,.10)' in cs,
        '스크림 좌 0.94 → 우 0.10')
    chk(ih.count('id="m-sec"') == 1, 'index.html — 비서 오버레이 #m-sec')
    # 방어 코드 지점
    chk("typeof d.v !== 'number' || d.v < 3" in gm, '[B-03] load() 상위 버전 세이브 허용')
    chk('function possPct' in mt and 'safeXg(homeXg)' in mt, '[B-02] endMatch 점유·xG 가드')
    chk('function matchMinuteOf' in mt and 'matchMinuteOf(simTime, addedTime.second)' in mt, '[B-05] 추가시간 분 기록')
    chk('lineup.indexOf(null) >= 0' in gm, '[B-09] autoLineup null 슬롯 보충')
    chk('function moneyAdd' in gm and 'moneySafe(wageBill())' in gm, '[B-10] 금화 정산 isFinite 가드')
    chk('SAVE_ERR_AT' in gm and '저장 실패' in gm, '[B-11] save() 실패 기록·안내(반복 스팸 방지)')


# ─────────────────────────── cast (시안 A) ───────────────────────────
def check_cast(br):
    print('\n== cast: 시안 A — 전신 비서 첫 브리핑(등장·단계·퇴장) ==', flush=True)
    ctx = br.new_context(viewport={'width': 844, 'height': 390}, is_mobile=True, has_touch=True)
    pg = ctx.new_page()
    hook(pg)
    pg.goto(BASE + Q + '&notitle=1', wait_until='load')
    pg.wait_for_timeout(1500)
    # 등장 애니메이션 — 무대를 띄운 직후(0.45s 전)에는 오른쪽에서 슬라이드 중
    early = pg.evaluate("""() => { DS.game.secretary.tut(0); const c = document.querySelector('#m-sec .sec-cast');
        if (!c) { return null; } const g = getComputedStyle(c);
        return {name: g.animationName, dur: g.animationDuration, op: g.opacity, tr: g.transform}; }""")
    chk(early and early['name'] == 'secCastIn', '전신 비서 등장 애니메이션 secCastIn', early)
    chk(early and early['dur'].startswith('0.45s'), '등장 길이 0.45s', early)
    pg.wait_for_timeout(120)
    t = pg.evaluate("""() => { const ov = document.getElementById('m-sec');
        return {on: ov.classList.contains('on'), step: DS.game.state().secretary.tut.step,
                done: DS.game.state().secretary.tut.done, txt: (ov.innerText || '').replace(/\\s+/g, ' '),
                body: document.body.className}; }""")
    chk(t['on'] and t['step'] == 0 and t['done'] is False, '새 게임 → 전신 브리핑 자동 시작(1/5)', (t['on'], t['step']))
    chk('감독님' in t['txt'] and '1 / 5' in t['txt'], '비서가 "감독님"으로 부르며 1/5', t['txt'][:100])
    chk('sec-open' in t['body'], '오버레이 동안 body.sec-open(홈 배너 가림)')
    # 무대 좌표 — 844×390
    cast = rect(pg, '#m-sec .sec-cast')
    panel = rect(pg, '#m-sec .sec-panel')
    floor = rect(pg, '#m-sec .sec-floor')
    chk(cast and 346 <= cast['h'] <= 368, '전신 비서 높이 346~368px', cast)
    chk(cast and 24 <= 844 - cast['right'] <= 32, '전신 비서 right 24~32px', cast)
    chk(cast and 386 <= cast['bottom'] <= 390, '전신 비서 발이 화면 바닥(bottom:0)', cast)
    chk(floor and abs(floor['right'] - (844 - 30)) <= 3, '발밑 그림자가 발 아래', floor)
    chk(panel and panel['x'] == 24 and panel['y'] == 30 and 500 <= panel['w'] <= 520,
        '브리핑 패널 left 24 · top 30 · 폭 512~520', panel)
    chk(panel and panel['right'] <= cast['x'] + 10, '패널과 전신이 겹치지 않는다', (panel['right'], cast['x']))
    chk(panel and panel['bottom'] <= 390, '패널이 844×390 안에 들어온다', panel)
    scrim = css(pg, '#m-sec .sec-scrim', 'backgroundImage')
    chk(scrim and 'linear-gradient' in scrim and 'rgba(4, 16, 13, 0.94)' in scrim.replace('0.9)', '0.90)'),
        '스크림 좌 0.94 그라데이션', scrim[:120])
    pg.screenshot(path=os.path.join(SHOT, 'v90-tut-1-844x390.png'))

    seen = []
    for i in range(4):
        pg.evaluate("() => document.querySelector('[data-act=sectnext]').click()")
        pg.wait_for_timeout(200)
        seen.append(pg.evaluate("() => (document.getElementById('m-sec').innerText || '').replace(/\\s+/g, ' ')"))
        if i == 2:
            pg.screenshot(path=os.path.join(SHOT, 'v90-tut-3-844x390.png'))
    chk(all('감독님' in s for s in seen), '2~5단계도 감독님 호칭 유지', [s[:30] for s in seen])
    chk('무료 휴식(+4' in seen[2] and '1,200' in seen[2], '4단계 — 무료 휴식 +4 · 드링크 1,200 실수치', seen[2][:120])
    chk('1~4' in seen[3] and '19~22' in seen[3], '5단계 — 이적시장 1~4R · 19~22R', seen[3][:120])
    chk('5 / 5' in seen[3] and '시작' in seen[3], '마지막 단계 5/5 · [시작]', seen[3][-40:])
    chk(rect(pg, '#m-sec .sec-cast') is not None, '단계를 넘겨도 전신 비서는 그대로 서 있다')
    step_rect = rect(pg, '#m-sec .sec-panel')
    chk(step_rect and step_rect['bottom'] <= 390, '5단계 패널도 화면 안', step_rect)
    pg.screenshot(path=os.path.join(SHOT, 'v90-tut-5-844x390.png'))

    # 이전 버튼
    pg.evaluate("() => document.querySelector('[data-act=sectprev]').click()")
    pg.wait_for_timeout(160)
    prev = pg.evaluate("() => (document.getElementById('m-sec').innerText || '').match(/\\d \\/ 5/)[0]")
    chk(prev == '4 / 5', '이전 버튼 — 4/5로 복귀', prev)

    # 퇴장 애니메이션 — [시작] 뒤 0.35s 동안 스르륵 사라지고, 그 뒤 오버레이 해제
    pg.evaluate("() => { const b = document.querySelector('[data-act=sectnext]'); if (b) { b.click(); } }")
    pg.wait_for_timeout(160)
    pg.evaluate("() => { const b = document.querySelector('[data-act=sectnext]'); if (b) { b.click(); } }")
    pg.wait_for_timeout(150)
    mid = pg.evaluate("""() => { const ov = document.getElementById('m-sec'), c = document.querySelector('#m-sec .sec-cast');
        const g = c ? getComputedStyle(c) : null; return {cls: ov.className, castOp: g ? parseFloat(g.opacity) : null,
        name: g ? g.animationName : '', dur: g ? g.animationDuration : ''}; }""")
    chk('out' in mid['cls'] and mid['name'] == 'secCastOut', '퇴장 애니메이션 secCastOut 시작', mid)
    chk(mid['castOp'] is not None and mid['castOp'] < 1, '퇴장 중 전신이 스르륵 사라진다(opacity<1)', mid)
    chk(mid['dur'].startswith('0.35s'), '퇴장 길이 0.35s', mid)
    pg.screenshot(path=os.path.join(SHOT, 'v90-tut-exit-844x390.png'))
    pg.wait_for_timeout(500)
    fin = pg.evaluate("""() => { const ov = document.getElementById('m-sec'); const s = DS.game.state().secretary;
        return {on: ov.classList.contains('on'), html: ov.innerHTML.length, cls: ov.className,
                done: s.tut.done, runs: s.tut.runs, body: document.body.className}; }""")
    chk(not fin['on'] and fin['html'] == 0 and 'out' not in fin['cls'], '퇴장 뒤 오버레이 해제(잔여 DOM 0)', fin)
    chk(fin['done'] and fin['runs'] == 1, '브리핑 완료 저장(tut.runs 1)', fin)
    chk('sec-open' not in fin['body'], '닫힌 뒤 body.sec-open 해제', fin['body'])

    # 비서실 → 다시 보기(전신 무대 재등장)
    pg.evaluate("() => document.querySelector('[data-act=secretary]').click()")
    pg.wait_for_timeout(260)
    pg.evaluate("() => document.querySelector('[data-act=sectreplay]').click()")
    pg.wait_for_timeout(500)
    rep = pg.evaluate("""() => ({on: document.getElementById('m-sec').classList.contains('on'),
        cast: !!document.querySelector('#m-sec .sec-cast'), txt: (document.getElementById('m-sec').innerText || '').replace(/\\s+/g, ' ').slice(0, 60)})""")
    chk(rep['on'] and rep['cast'] and '1 / 5' in rep['txt'], '비서실 — 첫 브리핑 다시 보기(전신 재등장)', rep)
    pg.evaluate("() => document.querySelector('[data-act=sectskip]').click()")
    pg.wait_for_timeout(600)
    chk(pg.evaluate("() => DS.game.state().secretary.tut.done") is True, '건너뛰기 — 퇴장 뒤 완료로 기억')
    ctx.close()


# ─────────────────────────── brief (시안 B) ───────────────────────────
def check_brief(pg):
    print('\n== brief: 시안 B — 경기 후 전신 보고 ==', flush=True)
    boot(pg)
    pg.evaluate("() => { const S = DS.game.state(); (%s)(S); DS.game.save(); DS.game.renderAll(); DS.game.closeModal(); }" % FAKE_REPORT_JS)
    pg.wait_for_timeout(320)
    pg.evaluate("() => DS.game.secretary.afterMatch()")
    pg.wait_for_timeout(900)
    b = pg.evaluate("""() => { const ov = document.getElementById('m-sec'), c = document.querySelector('#m-sec .sec-card');
        const lr = DS.game.state().lastReport;
        return {on: ov.classList.contains('on'), has: !!c, txt: (ov.innerText || '').replace(/\\s+/g, ' '),
                mute: c ? getComputedStyle(c).backgroundColor : '', brief: DS.game.state().secretary.brief,
                round: DS.game.state().round, cast: !!document.querySelector('#m-sec .sec-cast')}; }""")
    chk(b['on'] and b['has'] and b['cast'], '결과서를 닫으면 전신 비서 보고 카드가 뜬다', (b['on'], b['has']))
    chk('감독님' in b['txt'] and ('승리' in b['txt']), '보고 — "감독님" 호칭 · 승/무/패 한 줄', b['txt'][:110])
    chk('컨디션' in b['txt'] and '이적시장' in b['txt'], '보고 — 컨디션 · 이적시장 핵심', b['txt'][:200])
    chk('다음 상대' in b['txt'], '보고 — 다음 상대', b['txt'][-90:])
    chk('후반 88분' in b['txt'] and '김도윤' in b['txt'], '보고 — 마지막 득점 장면(후반 88분 · 득점자)', b['txt'][:160])
    chk(b['brief'] == b['round'], '보고한 라운드 기록(brief = round)', (b['brief'], b['round']))
    # 시안 B 좌표
    cast = rect(pg, '#m-sec .sec-cast')
    panel = rect(pg, '#m-sec .sec-panel')
    chk(cast and 346 <= cast['h'] <= 368, '시안 B 전신 높이 346~368px', cast)
    chk(cast and 24 <= 844 - cast['right'] <= 32, '시안 B 전신 right 24~32px', cast)
    chk(cast and 386 <= cast['bottom'] <= 390, '시안 B 전신 발이 바닥', cast)
    chk(panel and panel['x'] == 22 and panel['y'] == 24 and 512 <= panel['w'] <= 520,
        '시안 B 카드 left 22 · top 24 · 폭 520', panel)
    chk(panel and panel['bottom'] <= 390, '시안 B 카드가 844×390 안', panel)
    chk(panel and panel['right'] <= cast['x'] + 14, '카드가 전신을 가리지 않는다', (panel['right'], cast['x']))
    scope = css(pg, '#m-sec .sec-scrim', 'backgroundImage')
    chk(scope and 'rgba(4, 16, 13, 0.9)' in scope, '시안 B 스크림 좌 0.90', scope[:100])
    pg.screenshot(path=os.path.join(SHOT, 'v90-brief-844x390.png'))

    # [확인] → 퇴장 연출 뒤 홈 배너
    pg.evaluate("() => document.querySelector('#m-sec [data-act=secclose]').click()")
    pg.wait_for_timeout(120)
    mid = pg.evaluate("() => ({cls: document.getElementById('m-sec').className})")
    chk('out' in mid['cls'], '[확인] — 퇴장 애니메이션부터', mid)
    pg.wait_for_timeout(700)
    ban = pg.evaluate("""() => { const e = document.querySelector('.sec-banner');
        return {has: !!e, txt: e ? e.innerText.replace(/\\s+/g, ' ') : '',
                home: document.getElementById('screen-home').classList.contains('has-brief'),
                sec: document.getElementById('m-sec').className}; }""")
    chk(ban['has'] and ban['home'], '홈 한 줄 배너 — 복귀 후에도 요약 유지', ban)
    chk('직전' in ban['txt'] and '컨디션' in ban['txt'], '배너 — 직전 결과 · 컨디션', ban['txt'])
    chk('on' not in ban['sec'].split(), '배너가 뜰 때 오버레이는 이미 닫혀 있다', ban['sec'])
    pg.screenshot(path=os.path.join(SHOT, 'v90-home-banner-844x390.png'))

    # 배너 ✕ — 이번 라운드 숨김
    pg.evaluate("() => document.querySelector('[data-act=sechide]').click()")
    pg.wait_for_timeout(300)
    hid = pg.evaluate("() => ({has: !!document.querySelector('.sec-banner'), hide: DS.game.state().secretary.hide, round: DS.game.state().round})")
    chk(not hid['has'] and hid['hide'] == hid['round'], '배너 ✕ — 이번 라운드 숨김 기억', hid)


# ─────────────────────────── event ───────────────────────────
def check_event(pg):
    print('\n== event: 특별 이벤트 보고(같은 전신 연출) ==', flush=True)
    boot(pg)
    pg.evaluate("""() => { const S = DS.game.state(); S.round = 8; S.condition = 88; S.totals.matches = 5;
        S.events.pending = 'fanmeet'; DS.game.secretary.state().brief = 8; DS.game.secretary.state().hide = -1;
        DS.game.save(); DS.game.renderAll(); }""")
    pg.wait_for_timeout(320)
    ev = pg.evaluate("""() => { const e = document.querySelector('.sec-banner');
        return {txt: e ? e.innerText.replace(/\\s+/g, ' ') : '', top: document.getElementById('topbar').innerText.replace(/\\s+/g, ' ')}; }""")
    chk('보고드릴 일이 있습니다' in ev['txt'], '이벤트 발생 — 배너 "감독님, 보고드릴 일이 있습니다"', ev['txt'])
    pg.screenshot(path=os.path.join(SHOT, 'v90-event-banner-844x390.png'))
    badge = pg.evaluate("""() => { const b = document.querySelector('.tb-sec .tb-gb');
        return {show: b && !b.classList.contains('hide'), n: b ? b.textContent : ''}; }""")
    chk(badge['show'] and int(badge['n'] or 0) >= 1, '상단 비서 칩 — 보고 배지', badge)

    pg.evaluate("() => document.querySelector('[data-act=secbanner]').click()")
    pg.wait_for_timeout(800)
    card = pg.evaluate("""() => { const c = document.querySelector('#m-sec .sec-card');
        return {has: !!c, cast: !!document.querySelector('#m-sec .sec-cast'),
                txt: (document.getElementById('m-sec').innerText || '').replace(/\\s+/g, ' '),
                pill: (document.querySelector('#m-sec .sc-pill') || {}).textContent || ''}; }""")
    chk(card['has'] and card['cast'], '배너 → 특별 이벤트 보고도 전신 연출', card['has'])
    chk('특별 이벤트' in card['pill'], '카드 머리 — "특별 이벤트 · 대기"', card['pill'])
    chk('팬 사인회' in card['txt'] and '감독님' in card['txt'], '이벤트 이름 · 감독님 호칭', card['txt'][:160])
    chk('나중에' in card['txt'] and '확인' in card['txt'], '[나중에] · [확인] 버튼', card['txt'][-40:])
    pg.screenshot(path=os.path.join(SHOT, 'v90-event-brief-844x390.png'))

    # [나중에] → 퇴장 + 이번 라운드 배너 숨김
    pg.evaluate("() => document.querySelector('#m-sec [data-act=seclater]').click()")
    pg.wait_for_timeout(700)
    later = pg.evaluate("() => ({on: document.getElementById('m-sec').classList.contains('on'), ban: !!document.querySelector('.sec-banner'), hide: DS.game.state().secretary.hide})")
    chk(not later['on'] and not later['ban'], '[나중에] — 퇴장 뒤 이번 라운드 배너 숨김', later)

    # [확인] → 퇴장 + 이벤트 선택지
    pg.evaluate("() => { DS.game.state().secretary.hide = -1; DS.game.renderAll(); }")
    pg.wait_for_timeout(300)
    pg.evaluate("() => document.querySelector('[data-act=secbanner]').click()")
    pg.wait_for_timeout(800)
    pg.evaluate("() => document.querySelector('#m-sec [data-act=seceventgo]').click()")
    pg.wait_for_timeout(900)
    opened = pg.evaluate("""() => ({title: (document.querySelector('#modal .sheet-head b') || {}).textContent || '',
        opts: document.querySelectorAll('#modal .ev-opt').length,
        sec: document.getElementById('m-sec').className})""")
    chk(opened['opts'] >= 2, '[확인] — 퇴장 뒤 라커룸 이벤트 선택지가 열린다', opened)
    chk('on' not in opened['sec'].split(), '이벤트 시트가 오버레이에 가리지 않는다', opened['sec'])
    pg.evaluate("() => DS.game.closeModal()")


# ─────────────────────────── guard (방어 코드 5건) ───────────────────────────
def check_guard(br):
    print('\n== guard: 유효 방어 코드 5건 ==', flush=True)
    pg = br.new_page(viewport={'width': 844, 'height': 390}, is_mobile=True, has_touch=True)
    hook(pg)
    boot(pg)

    # [B-03] 상위 버전 세이브 소실 방지 — 같은 세이브의 v 만 바꿔 새 브라우저 컨텍스트에서 연다
    # (같은 탭에서 바꾸면 beforeunload 저장이 덮어쓰므로 컨텍스트를 새로 만든다)
    base = pg.evaluate("""() => { localStorage.clear(); DS.game.defaultState(); const S = DS.game.state();
        S.club.name = '미래구단'; S.money = 4321; S.totals.matches = 3; DS.game.save();
        return localStorage.getItem('dot-soccer-v3-save'); }""")
    chk(isinstance(base, str) and len(base) > 1000, '[B-03] 기준 세이브 생성', len(base or ''))

    def load_with(v):
        d = json.loads(base)
        if v is None:
            d.pop('v', None)
        else:
            d['v'] = v
        ctx = br.new_context(viewport={'width': 844, 'height': 390})
        ctx.add_init_script("try{localStorage.setItem('dot-soccer-v3-save', %s);}catch(e){}" % json.dumps(json.dumps(d)))
        p2 = ctx.new_page()
        p2.goto(BASE + Q + '&notitle=1', wait_until='load')
        p2.wait_for_timeout(1300)
        out = p2.evaluate("() => { const S = DS.game.state(); return {club: S.club.name, money: S.money}; }")
        ctx.close()
        return out
    v99 = load_with(99)
    chk(v99['club'] == '미래구단' and v99['money'] == 4321, '[B-03] v=99(상위 버전) 세이브를 버리지 않는다', v99)
    v7 = load_with(7)
    chk(v7['club'] == '미래구단', '[B-03] v=7 세이브 그대로', v7)
    v2 = load_with(2)
    chk(v2['club'] != '미래구단', '[B-03] v=2(구버전)는 새 게임으로 시작(기존 규칙 유지)', v2['club'])
    vnone = load_with(None)
    chk(vnone['club'] != '미래구단', '[B-03] v 누락 세이브는 새 게임', vnone['club'])
    boot(pg)

    # [B-02] endMatch 점유·xG 가드
    r = pg.evaluate("""() => ({p00: DS.Match.qaPoss(0, 0), pn: DS.Match.qaPoss(NaN, 10), p3070: DS.Match.qaPoss(30, 70),
        xgNaN: DS.Match.qaXg(NaN), xg: DS.Match.qaXg(1.234), xgInf: DS.Match.qaXg(Infinity)})""")
    chk(r['p00'] == 50, '[B-02] 점유 0:0 → 50% (0 나눗셈 방지)', r)
    chk(r['pn'] == 0 and r['p3070'] == 30, '[B-02] NaN 점유 · 정상 점유 계산', r)
    chk(r['xgNaN'] == 0 and r['xg'] == 1.2 and r['xgInf'] == 0, '[B-02] xG NaN/Infinity → 0 · 정상값 유지', r)
    # 실제 경기 종료 경로에서 NaN 이 섞여도 결과서가 오염되지 않는지
    r = pg.evaluate("""() => { const S = DS.game.state(); const team = {id:'x', name:'테스트', short:'테스트',
        emblem:'bolt', kit:{shirt:'#111',shorts:'#111',trim:'#111'}};
        const res = {homeScore:1, awayScore:0, half:[1,0], goals:[], cautions:[], ratings:[], mvp:{name:S.squad[0].name}, mvpRating:7,
          shots:{home:5,away:3}, passes:{home:100,away:90}, tackles:{home:9,away:8}, saves:{home:2,away:2},
          possession:[NaN,0], cards:0, xg:[NaN,Infinity], touch:null, v29:null, v40:null, matchup:null,
          opponent:{}, ours:{}, stamina:[], tele:null, v19:null};
        S.condition = 100; try { DS.game.finishMatch(res, team, 'x', 'league', true, {}); } catch (e) { return {err: String(e).slice(0,160)}; }
        const lr = S.lastReport; return {poss: lr.possession, xg: lr.xg, ok: isFinite(lr.possession[0]) && isFinite(lr.xg[0])}; }""")
    chk(r.get('ok') is True and r['poss'][0] == 50, '[B-02] 결과서 점유율·xG 에 NaN 이 새지 않는다', r)

    # [B-05] 추가시간 득점 분
    r = pg.evaluate("""() => { const MS = DS.Match.qaMatchSeconds;
        return {n92: DS.Match.qaMinuteOf(MS * 92 / 90, 4), n95: DS.Match.qaMinuteOf(MS * 95 / 90, 4),
                n90: DS.Match.qaMinuteOf(MS * 92 / 90, 0), half: DS.Match.qaMinuteOf(MS * 45 / 90, 4),
                zero: DS.Match.qaMinuteOf(0, 2), nan: DS.Match.qaMinuteOf(NaN, 2)}; }""")
    chk(r['n92'] == 92, '[B-05] 90+2분 득점 → 92분으로 기록(예전 90)', r)
    chk(r['n95'] == 94, '[B‐05] 추가시간 상한(90+4)을 넘지 않는다', r)
    chk(r['n90'] == 90, '[B-05] 추가시간 0 이면 90분 상한 유지', r)
    chk(r['half'] == 45 and r['zero'] == 0 and r['nan'] == 0, '[B-05] 전반·시작·NaN 경계', r)

    # [B-09] autoLineup null 슬롯 보충
    r = pg.evaluate("""() => { const S = DS.game.state();
        const few = S.squad.slice(0, 6), full = S.squad.slice(0, 18);
        const l6 = DS.game.qa.autoLineup(few, '4-2-3-1'), l18 = DS.game.qa.autoLineup(full, '4-2-3-1');
        return {n6: l6.length, null6: l6.filter(x => !x).length, ids6: new Set(l6).size,
                n18: l18.length, null18: l18.filter(x => !x).length, uniq18: new Set(l18).size}; }""")
    chk(r['n6'] == 11 and r['null6'] == 0, '[B-09] 6명 스쿼드여도 선발 11명(null 0)', r)
    chk(r['ids6'] <= 6, '[B-09] 부족한 자리는 있는 선수로 채운다(중복 허용)', r)
    chk(r['n18'] == 11 and r['null18'] == 0 and r['uniq18'] == 11, '[B-09] 18명이면 11명 전원 다른 선수', r)

    # [B-10] 금화 정산 isFinite
    r = pg.evaluate("""() => { const S = DS.game.state(); const team = {id:'x', name:'테스트', short:'테스트',
        emblem:'bolt', kit:{shirt:'#111',shorts:'#111',trim:'#111'}};
        const res = () => ({homeScore:2, awayScore:1, half:[1,0], goals:[], cautions:[], ratings:[], mvp:{name:S.squad[0].name}, mvpRating:7,
          shots:{home:9,away:5}, passes:{home:200,away:180}, tackles:{home:15,away:12}, saves:{home:3,away:4},
          possession:[55,45], cards:0, xg:[1.4,0.9], touch:null, v29:null, v40:null, matchup:null,
          opponent:{}, ours:{}, stamina:[], tele:null, v19:null});
        S.money = NaN; S.condition = 100;
        try { DS.game.finishMatch(res(), team, 'x', 'league', true, {}); } catch (e) { return {err: String(e).slice(0,160)}; }
        const a = {money: S.money, reward: S.lastReport.reward};
        S.money = Infinity; S.condition = 100;
        try { DS.game.finishMatch(res(), team, 'x', 'league', true, {}); } catch (e) { return {err: String(e).slice(0,160)}; }
        return {a: a, b: {money: S.money, reward: S.lastReport.reward}}; }""")
    chk(isinstance(r.get('a'), dict) and r['a']['money'] >= 0 and r['a']['reward'] is not None,
        '[B-10] 금화가 NaN 이어도 정산 뒤 유한값', r.get('a'))
    chk(isinstance(r.get('b'), dict) and r['b']['money'] >= 0, '[B-10] 금화가 Infinity 여도 정산 뒤 유한값', r.get('b'))

    # [B-11] save() 실패 — 기록 + 안내 1회(반복 스팸 방지)
    r = pg.evaluate("""() => { const orig = Storage.prototype.setItem;
        Storage.prototype.setItem = function () { throw new Error('QuotaExceededError'); };
        const t = document.getElementById('toast'); t.classList.remove('on'); t.textContent = '';
        const ok1 = DS.game.save();
        const first = {txt: t.textContent, on: t.classList.contains('on'), err: DS.game.qa.saveError()};
        t.classList.remove('on'); t.textContent = '';
        const ok2 = DS.game.save();
        const second = {txt: t.textContent, on: t.classList.contains('on'), err: DS.game.qa.saveError()};
        Storage.prototype.setItem = orig;
        const S = DS.game.state();
        return {ok1: ok1, ok2: ok2, first: first, second: second,
                log: (S.errLog || []).length, global: !!window.__DS_SAVE_ERR}; }""")
    chk(r['ok1'] is False and r['first']['on'] and '저장 실패' in r['first']['txt'],
        '[B-11] 저장 실패 — 안내 토스트 1회', r['first'])
    chk(r['first']['err']['fails'] == 1 and r['second']['err']['fails'] == 2, '[B-11] 실패 횟수 누적 기록', r['second']['err'])
    chk(r['second']['txt'] == '' and not r['second']['on'], '[B-11] 20초 안 반복 실패는 토스트를 다시 띄우지 않는다(스팸 방지)', r['second'])
    chk(r['log'] >= 1 and r['global'], '[B-11] 오류 기록(S.errLog · window.__DS_SAVE_ERR)', (r['log'], r['global']))
    # 저장이 다시 되면 조용히 회복
    r = pg.evaluate("() => ({ok: DS.game.save(), err: DS.game.qa.saveError()})")
    chk(r['ok'] is True and r['err']['fails'] == 0, '[B-11] 저장이 되면 실패 상태 해제', r)


# ─────────────────────────── ui ───────────────────────────
def check_ui(pg):
    print('\n== ui: 844×390 · 740×360 레이아웃 ==', flush=True)
    boot(pg)
    pg.evaluate("() => { const S = DS.game.state(); (%s)(S); DS.game.save(); DS.game.renderAll(); }" % FAKE_REPORT_JS)
    pg.wait_for_timeout(300)
    pg.evaluate("() => DS.game.secretary.brief()")
    pg.wait_for_timeout(700)
    vp = pg.evaluate("() => ({sw: document.documentElement.scrollWidth, iw: window.innerWidth, sh: document.documentElement.scrollHeight, ih: window.innerHeight})")
    chk(vp['sw'] <= vp['iw'] + 1 and vp['sh'] <= vp['ih'] + 1, '가로·세로 스크롤 없음(844×390)', vp)
    over = pg.evaluate("""() => { const bad = [];
        document.querySelectorAll('#m-sec .sec-panel, #m-sec .sec-cast, #m-sec .sc-row, #m-sec .sc-foot').forEach(e => {
          const r = e.getBoundingClientRect(); if (r.right > 845 || r.bottom > 391 || r.left < -1 || r.top < -1) {
            bad.push([e.className, Math.round(r.left), Math.round(r.top), Math.round(r.right), Math.round(r.bottom)]); } });
        return bad; }""")
    chk(not over, '오버레이 요소가 화면 밖으로 나가지 않는다', over)
    clip = pg.evaluate("""() => { const p = document.querySelector('#m-sec .sec-panel');
        return {sh: p.scrollHeight, ch: p.clientHeight}; }""")
    chk(clip['sh'] <= clip['ch'] + 1, '패널 내용이 잘리지 않는다(스크롤 없음)', clip)

    # 740×360 — 낮은 가로에서도 패널·전신이 화면 안
    pg.set_viewport_size({'width': 740, 'height': 360})
    pg.wait_for_timeout(400)
    rects = pg.evaluate("""() => { const p = document.querySelector('#m-sec .sec-panel'), c = document.querySelector('#m-sec .sec-cast');
        const a = p.getBoundingClientRect(), b = c.getBoundingClientRect();
        return {panel: [Math.round(a.x), Math.round(a.y), Math.round(a.width), Math.round(a.height), Math.round(a.bottom)],
                cast: [Math.round(b.x), Math.round(b.y), Math.round(b.width), Math.round(b.height), Math.round(b.bottom)]}; }""")
    chk(rects['panel'][4] <= 360 and rects['panel'][0] >= 0, '740×360 — 보고 카드가 화면 안', rects['panel'])
    chk(rects['cast'][4] <= 360 and rects['cast'][3] >= 330, '740×360 — 전신이 화면 높이에 맞춰 선다', rects['cast'])
    chk(rects['panel'][2] < rects['cast'][0] + 40, '740×360 — 카드와 전신이 겹치지 않는다', (rects['panel'], rects['cast']))
    pg.screenshot(path=os.path.join(SHOT, 'v90-brief-740x360.png'))
    pg.evaluate("() => document.querySelector('#m-sec [data-act=secclose]').click()")
    pg.wait_for_timeout(600)

    # 740×360 첫 브리핑(가장 긴 4단계)
    pg.evaluate("() => { DS.game.state().secretary.tut.done = false; DS.game.save(); DS.game.secretary.tut(2); }")
    pg.wait_for_timeout(600)
    t3 = rect(pg, '#m-sec .sec-panel')
    chk(t3 and t3['bottom'] <= 360, '740×360 — 첫 브리핑 3단계 패널이 화면 안', t3)
    pg.screenshot(path=os.path.join(SHOT, 'v90-tut-740x360.png'))
    pg.evaluate("() => document.querySelector('[data-act=sectskip]').click()")
    pg.wait_for_timeout(600)
    pg.set_viewport_size({'width': 844, 'height': 390})
    pg.wait_for_timeout(300)


# ─────────────────────────── regress (v89) ───────────────────────────
def check_regress(pg):
    print('\n== regress: v89 비서·밸런스 그대로 ==', flush=True)
    boot(pg)
    r = pg.evaluate("""() => { const L = DS.SECRETARIES;
        return {n: L.length, ids: new Set(L.map(s => s.id)).size, basic: L.filter(s => s.tier === 'basic').length,
                special: L.filter(s => s.premium).length, def: DS.SECRETARY_DEFAULT,
                full: L.map(s => [s.id, s.fullArt || s.art])}; }""")
    chk(r['n'] == 11 and r['ids'] == 11 and r['basic'] == 1 and r['special'] == 10, '비서 11명(기본 1 + 스페셜 10)', r['n'])
    chk(r['full'][0][1].endswith('sec_haneul_full.webp'), '한하늘은 전신 아트로 선다', r['full'][0])
    chk(all(x[1].startswith('assets/secretaries/') for x in r['full']), '전신 없는 스페셜은 art 로 fallback', r['full'][1:3])
    # 전신 아트가 없는 비서로 바꿔도 무대가 깨지지 않는다(fallback)
    pg.evaluate("""() => { const x = DS.game.secretary.state(); x.unlocked = DS.SECRETARIES.map(s => s.id);
        x.id = 'sec_segyeong'; DS.game.save(); DS.game.renderAll(); DS.game.secretary.tut(0); }""")
    pg.wait_for_timeout(600)
    fb = pg.evaluate("""() => { const c = document.querySelector('#m-sec .sec-cast');
        return c ? {src: c.getAttribute('src'), portrait: c.classList.contains('is-portrait'),
                    h: Math.round(c.getBoundingClientRect().height)} : null; }""")
    chk(fb and fb['portrait'] and fb['src'].endswith('sp_09.webp'), '전신 없는 비서 — 초상화 액자로 fallback', fb)
    pg.screenshot(path=os.path.join(SHOT, 'v90-fallback-844x390.png'))
    pg.evaluate("() => { const x = DS.game.secretary.state(); x.id = 'sec_haneul'; DS.game.save(); document.querySelector('[data-act=sectskip]').click(); }")
    pg.wait_for_timeout(600)

    # 비서실
    pg.evaluate("() => document.querySelector('[data-act=secretary]').click()")
    pg.wait_for_timeout(300)
    room = pg.evaluate("""() => ({items: document.querySelectorAll('#modal .sec-item').length,
        on: document.querySelectorAll('#modal .sec-item.on').length,
        lock: document.querySelectorAll('#modal .sec-item.lock').length})""")
    chk(room['items'] == 11 and room['on'] == 1, '비서실 — 11명 · 선택 1명', room)
    pg.screenshot(path=os.path.join(SHOT, 'v90-secretary-room-844x390.png'))
    pg.evaluate("() => DS.game.closeModal()")

    # 은퇴 제시(33세 포함 · 32세 0시즌 제외)
    r = pg.evaluate("""() => { const S = DS.game.state(), G = DS.game;
        const cands = S.squad.filter(p => p.pos !== 'GK').slice(0, 4);
        const spec = [[33, 0], [32, 0], [32, 5], [30, 5]];
        cands.forEach((p, i) => { p.age = spec[i][0]; p.years = spec[i][1]; });
        S.squad.forEach(p => { if (cands.indexOf(p) < 0) { p.age = 22; p.years = 0; } });
        G.save();
        const got = G.retireList().map(x => x.id);
        return cands.map((p, i) => ({i: i, inList: got.indexOf(p.id) >= 0})); }""")
    chk(r[0]['inList'] and not r[1]['inList'] and r[2]['inList'] and r[3]['inList'], '은퇴 제시 — 33세 포함 · 32세 0시즌 제외', r)

    # 이적시장 창
    m = pg.evaluate("""() => { const S = DS.game.state(), G = DS.game, out = [];
        for (const r of [0, 3, 4, 18, 21, 22]) { S.round = r; S.seasonOver = false;
          const x = G.market(); out.push({r: r, open: x.open}); }
        return out; }""")
    mk = {x['r']: x for x in m}
    chk(mk[0]['open'] and mk[3]['open'] and mk[18]['open'] and mk[21]['open'], '이적시장 1·4·19·22R 개장', m[:4])
    chk(not mk[4]['open'] and not mk[22]['open'], '이적시장 5·23R 마감', m[4:])

    # 컨디션 -8~-12
    d2 = pg.evaluate("""() => { const S = DS.game.state(), G = DS.game, out = [];
        S.round = 10; S.seasonOver = false;
        const team = { id:'x', name:'테스트', short:'테스트', emblem:'bolt', kit:{shirt:'#111',shorts:'#111',trim:'#111'} };
        const res = () => ({ homeScore: 2, awayScore: 1, half:[1,0], goals:[], cautions:[], ratings:[],
          mvp:{ name: S.squad[0].name }, mvpRating: 7,
          shots:{home:10,away:8}, passes:{home:300,away:280}, tackles:{home:20,away:18}, saves:{home:3,away:4},
          possession:[55,45], cards:0, xg:[1.5,1.0], touch:null, v29:null, v40:null, matchup:null,
          opponent:{}, ours:{}, stamina:[], tele:null, v19:null });
        for (let i = 0; i < 12; i++) {
          S.condition = 100;
          try { G.finishMatch(res(), team, 'x', 'league', true, { venueHome: true }); } catch (e) { return [{err: String(e).slice(0,120)}]; }
          out.push(S.condition - 100);
          try { G.closeModal(); } catch (e) {}
          S.round = 10;
        }
        return out; }""")
    nets = [x for x in d2 if isinstance(x, int)]
    chk(len(nets) == 12 and all(-12 <= n <= -8 for n in nets), '경기 후 컨디션 -8~-12 (12회)', d2)
    chk(not ERRS, '콘솔/페이지/HTTP 오류 0', ERRS[:3])


# ─────────────────────────── live ───────────────────────────
def check_live(pg):
    print('\n== live: 배포 확인 ==', flush=True)
    pg.set_viewport_size({'width': 844, 'height': 390})
    pg.goto(BASE + '?notitle=1', wait_until='load')
    pg.wait_for_timeout(3200)
    pg.evaluate("""() => { localStorage.clear(); DS.game.defaultState(); DS.game.save();
        DS.game.renderAll(); DS.game.closeModal(); }""")
    pg.wait_for_timeout(1400)
    live = pg.evaluate("""() => ({sec: !!(DS.SECRETARIES && DS.SECRETARIES.length === 11),
        full: !!(DS.SECRETARIES && DS.SECRETARIES[0].fullArt),
        on: document.getElementById('m-sec') ? document.getElementById('m-sec').classList.contains('on') : false,
        cast: !!document.querySelector('#m-sec .sec-cast'),
        ver: (document.querySelector('script[src*="game.js"]') || {}).src || ''})""")
    chk(live['sec'] and live['full'], '라이브 DS.SECRETARIES 11명 · fullArt', live)
    chk('v=90&b=93' in live['ver'], '라이브 game.js v=90&b=93', live['ver'][-40:])
    chk(live['on'] and live['cast'], '라이브 — 새 구단에 전신 비서 브리핑', live)
    pg.screenshot(path=os.path.join(SHOT, 'v90-live-tutorial.png'))
    pg.evaluate("() => document.querySelector('[data-act=sectskip]').click()")
    pg.wait_for_timeout(800)
    pg.screenshot(path=os.path.join(SHOT, 'v90-live-home.png'))
    files = ['index.html', 'js/game.js', 'js/data.js', 'js/match.js', 'css/style.css', 'sw.js',
             'manifest.webmanifest', 'assets/secretaries/sec_haneul.webp',
             'assets/secretaries/sec_haneul_full.webp', 'assets/secretaries/sp_01.webp']
    miss = []
    for f in files:
        try:
            req = urllib.request.Request(BASE + f + '?cb=' + str(int(time.time())),
                                         headers={'Cache-Control': 'no-cache', 'User-Agent': 'v90-check'})
            lv = hashlib.md5(urllib.request.urlopen(req, timeout=25).read()).hexdigest()
        except Exception as e:  # noqa: BLE001
            miss.append(f + ' (' + str(e)[:40] + ')')
            continue
        if lv != md5(f):
            miss.append(f + ' live=' + lv[:8] + ' local=' + md5(f)[:8])
    chk(not miss, '라이브 md5 완전 일치 (%d개 파일)' % len(files), miss)


def main():
    srv = None
    if not LIVE:
        srv = subprocess.Popen([sys.executable, '-m', 'http.server', str(PORT), '--bind', '127.0.0.1'],
                               cwd=REPO, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        time.sleep(1.0)
    try:
        with sync_playwright() as p:
            br = p.chromium.launch()
            pg = br.new_page(viewport={'width': 844, 'height': 390}, is_mobile=True, has_touch=True)
            hook(pg)
            if 'ver' in MODES: check_ver()
            if 'cast' in MODES: check_cast(br)
            if 'brief' in MODES: check_brief(pg)
            if 'event' in MODES: check_event(pg)
            if 'guard' in MODES: check_guard(br)
            if 'ui' in MODES: check_ui(pg)
            if 'regress' in MODES: check_regress(pg)
            if LIVE: check_live(pg)
            br.close()
    finally:
        if srv:
            srv.terminate()
    ok = sum(1 for r in RES if r[0])
    print('\n=== %d/%d PASS ===' % (ok, len(RES)), flush=True)
    if ERRS:
        print('오류:', ERRS[:6], flush=True)
    sys.exit(0 if ok == len(RES) else 1)


main()
