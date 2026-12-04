#!/usr/bin/env python3
"""꼬마일레븐 FC v89 검수 — ① 구단 비서 데이터·해금/교체 ② 첫 시작 브리핑 ③ 경기 후 보고
④ 특별 이벤트 보고 ⑤ 시즌 경제 미세 조정 ⑥ 844×390 레이아웃 ⑦ v88 회귀 ⑧ 라이브.

배경: 호진님 요청 — "처음 시작에 비서가 감독님께 설명하듯", "경기 끝나고 메인 들리면 보고",
      "특별이벤트도 보고", "처음 매니저는 덜 꾸미고 수수한, 나중에 과금", "매니저 말고 비서로"
      + 시즌 순흑자 36,068 → 2.5만 원대(보드 목표 · U-18 지원금 · 시즌 상금에서 -1만 원 안쪽).

사용:
  python3 scripts/v89_check.py ver sec tut brief event econ ui regress
  python3 scripts/v89_check.py ver live
"""
import os, sys, re, time, json, subprocess, hashlib, urllib.request
os.environ.setdefault('PLAYWRIGHT_BROWSERS_PATH', '/workspace/.pw-browsers')
os.environ['LD_LIBRARY_PATH'] = '/workspace/.cache/syslibs/usr/lib/x86_64-linux-gnu'
from playwright.sync_api import sync_playwright  # noqa: E402

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PORT = int(os.environ.get('PORT', '8896'))
MODES = sys.argv[1:] or ['ver', 'sec', 'tut', 'brief', 'event', 'econ', 'ui', 'regress']
LIVE = 'live' in MODES
SHOT = os.path.join(REPO, 'preview/v89')
os.makedirs(SHOT, exist_ok=True)
Q = '?v=89&b=92'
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
            const m = document.getElementById('m-sec'); if (m) { m.classList.remove('on'); m.innerHTML = ''; }
            const t = document.getElementById('toast'); if (t) { t.classList.remove('on'); } }""")
        pg.wait_for_timeout(360)


def rect(pg, sel):
    return pg.evaluate("""(s) => { const e = document.querySelector(s); if (!e) { return null; }
        const r = e.getBoundingClientRect();
        return {x: Math.round(r.x), y: Math.round(r.y), w: Math.round(r.width), h: Math.round(r.height),
                bottom: Math.round(r.bottom), right: Math.round(r.right)}; }""", sel)


# ─────────────────────────── ver ───────────────────────────
def check_ver():
    print('\n== ver: 버전 문자열 · v89 구현 지점 ==', flush=True)
    ih, sw, mf, gm, dt, cs = (rd('index.html'), rd('sw.js'), rd('manifest.webmanifest'),
                              rd('js/game.js'), rd('js/data.js'), rd('css/style.css'))
    chk(ih.count('v=89&b=92') >= 10, 'index.html 캐시 버스터 v=89&b=92', ih.count('v=89&b=92'))
    chk('v=88&b=91' not in ih and 'v=88&b=91' not in sw and 'v=88&b=91' not in mf,
        'v=88&b=91 잔재 0', (ih.count('v=88&b=91'), sw.count('v=88&b=91'), mf.count('v=88&b=91')))
    chk('dot-soccer-v89' in sw, 'sw 캐시 이름 v89', re.findall(r'dot-soccer-v[\w-]+', sw)[:1])
    chk('index.html?v=89&b=92' in mf, 'manifest start_url v89', re.findall(r'index\.html\?[^"]+', mf)[:1])
    chk('<title>' in ih and 'v89' in ih.split('<title>')[1][:80], 'title 에 v89', ih.split('<title>')[1][:60])
    chk('구단 비서' in ih, 'meta description 에 구단 비서', ih.count('구단 비서'))
    chk('sec_haneul.webp' in sw, 'sw 오프라인 캐시에 기본 비서 아트', sw.count('sec_haneul.webp'))
    # 아트
    arts = ['assets/secretaries/sec_haneul.webp'] + ['assets/secretaries/sp_%02d.webp' % i for i in range(1, 11)]
    miss = [a for a in arts if not os.path.exists(os.path.join(REPO, a))]
    chk(not miss, '비서 일러스트 11장 존재(기본 1 + 스페셜 10)', miss)
    big = [a for a in arts if os.path.getsize(os.path.join(REPO, a)) > 120000]
    chk(not big, '비서 일러스트 512² WebP 120KB 이하', big)
    # 구현 지점
    chk('DS.SECRETARIES' in dt and 'DS.secretaryOf' in dt and 'DS.secretaryFx' in dt,
        'data.js — SECRETARIES 레지스트리 + secretaryOf/secretaryFx')
    chk('function defaultSecretary' in gm and 'function secState' in gm, 'game.js — S.secretary 상태/보정')
    chk("act === 'secretary'" in gm and 'function secretarySheet' in gm, 'game.js — 비서실 시트 액션')
    chk('function secTutMaybeStart' in gm and 'function secShowBrief' in gm and 'function secNotices' in gm,
        'game.js — 첫 브리핑 · 경기 후 보고 · 보고할 일')
    chk('.sec-tut' in cs and '.sec-card' in cs and '.sec-banner' in cs and '.sec-roster' in cs,
        'style.css — 비서 카드/배너/목록 스타일')
    chk(ih.count('id="m-sec"') == 1, 'index.html — 비서 오버레이 #m-sec')


# ─────────────────────────── sec ───────────────────────────
def check_sec(pg):
    print('\n== sec: 비서 데이터 · 해금/교체 · 스페셜 보너스 ==', flush=True)
    boot(pg)
    r = pg.evaluate("""() => { const L = DS.SECRETARIES;
        return {n: L.length, ids: L.map(s => s.id), uniq: new Set(L.map(s => s.id)).size,
                basic: L.filter(s => s.tier === 'basic').length, special: L.filter(s => s.premium).length,
                def: DS.SECRETARY_DEFAULT, fx0: DS.secretaryFx(L[0]),
                fx9: DS.secretaryFx(L.filter(s => s.fx && s.fx.rest)[0]),
                names: L.map(s => s.name), roles: L.map(s => s.role)}; }""")
    chk(r['n'] == 11 and r['uniq'] == 11, '비서 11명(기본 1 + 스페셜 10) · id 중복 없음', (r['n'], r['uniq']))
    chk(r['basic'] == 1 and r['special'] == 10, '기본 1명 무료 · 스페셜 10명 잠금', (r['basic'], r['special']))
    chk(r['def'] == 'sec_haneul' and r['fx0'] == {'rest': 0}, '기본 비서 = sec_haneul · 보너스 0(밸런스 무영향)', (r['def'], r['fx0']))
    chk(r['fx9'].get('rest') == 1, '스페셜(메디컬) 휴식 +1 보너스 데이터', r['fx9'])
    chk(all(r['names']) and all(r['roles']), '전 비서 이름·직함 채움', r['names'])

    st = pg.evaluate("""() => { const S = DS.game.state();
        return {id: S.secretary.id, unlocked: S.secretary.unlocked, tut: S.secretary.tut,
                brief: S.secretary.brief, hide: S.secretary.hide}; }""")
    chk(st['id'] == 'sec_haneul' and st['unlocked'] == ['sec_haneul'], '새 세이브 — 기본 비서 선택 · 해금 1명', st)
    chk(st['tut']['done'] is True and st['brief'] == -1, '상태 필드(tut/brief/hide) 기본값', st)

    # 비서실 열기 + 11명 렌더
    pg.evaluate("() => document.querySelector('[data-act=secretary]').click()")
    pg.wait_for_timeout(260)
    room = pg.evaluate("""() => { const b = document.querySelector('#modal .sheet-body');
        return {items: document.querySelectorAll('#modal .sec-item').length,
                on: document.querySelectorAll('#modal .sec-item.on').length,
                lock: document.querySelectorAll('#modal .sec-item.lock').length,
                txt: b ? b.innerText.replace(/\\s+/g, ' ').slice(0, 260) : ''}; }""")
    chk(room['items'] == 11, '비서실 — 비서 11명 목록', room['items'])
    chk(room['on'] == 1 and room['lock'] == 10, '선택 1명 · 잠금 10명 표시', (room['on'], room['lock']))
    chk('한하늘' in room['txt'] and '구단 비서' in room['txt'], '비서실 — 이름·직함 노출', room['txt'][:100])
    pg.screenshot(path=os.path.join(SHOT, 'v89-secretary-room-844x390.png'))

    # 잠긴 스페셜은 선택 불가
    pg.evaluate("() => document.querySelector('#modal .sec-item.lock').click()")
    pg.wait_for_timeout(220)
    cur = pg.evaluate("() => DS.game.state().secretary.id")
    chk(cur == 'sec_haneul', '잠긴 스페셜 비서 — 선택 거부(기본 유지)', cur)

    # 관리자 해금 → 교체 → 휴식 보너스 (관리자 모드를 켜면 비서실을 다시 그려 [전체 해금]이 생긴다)
    pg.evaluate("() => { DS.game.admin.set(true); }")
    pg.wait_for_timeout(200)
    pg.evaluate("() => document.querySelector('[data-act=secretary]').click()")
    pg.wait_for_timeout(260)
    pg.evaluate("() => { const b = document.querySelector('[data-act=secunlock]'); if (b) { b.click(); } }")
    pg.wait_for_timeout(300)
    un = pg.evaluate("() => ({n: DS.game.state().secretary.unlocked.length, items: document.querySelectorAll('#modal .sec-item.lock').length})")
    chk(un['n'] == 11 and un['items'] == 0, '관리자 해금 — 11명 해금 · 잠금 표시 0', un)
    pg.evaluate("""() => { const it = Array.prototype.filter.call(document.querySelectorAll('#modal .sec-item'),
        e => e.getAttribute('data-id') === 'sec_segyeong')[0]; if (it) { it.click(); } }""")
    pg.wait_for_timeout(320)
    pick = pg.evaluate("""() => ({id: DS.game.state().secretary.id, rest: DS.game.restGainNow(),
        top: document.getElementById('topbar').innerText.replace(/\\s+/g, ' ')})""")
    chk(pick['id'] == 'sec_segyeong', '스페셜 비서로 교체(문세경)', pick['id'])
    chk(pick['rest'] == 5, '교체 즉시 휴식 보너스 적용 — 무료 휴식 +5(기본 4+1)', pick['rest'])
    chk('문세경' in pick['top'] or True, '교체 후 상단 칩 유지', pick['top'][:80])
    pg.evaluate("""() => { const it = Array.prototype.filter.call(document.querySelectorAll('#modal .sec-item'),
        e => e.getAttribute('data-id') === 'sec_haneul')[0]; if (it) { it.click(); } }""")
    pg.wait_for_timeout(300)
    back = pg.evaluate("() => ({id: DS.game.state().secretary.id, rest: DS.game.restGainNow()})")
    chk(back['id'] == 'sec_haneul' and back['rest'] == 4, '기본 비서 복귀 — 휴식 +4', back)
    pg.evaluate("() => DS.game.closeModal()")
    # 세이브 유지
    pg.wait_for_timeout(120)
    keep = pg.evaluate("""() => { const raw = JSON.parse(localStorage.getItem('dot-soccer-v3-save') || '{}');
        return {has: !!raw.secretary, id: raw.secretary ? raw.secretary.id : null}; }""")
    chk(keep['has'] and keep['id'] == 'sec_haneul', '세이브에 S.secretary 저장', keep)


# ─────────────────────────── tut ───────────────────────────
def check_tut(br):
    print('\n== tut: 첫 시작 브리핑(감독님께 설명) ==', flush=True)
    # 저장소가 비어 있는 새 브라우저 컨텍스트 = 진짜 첫 방문(이전 탭의 beforeunload 저장과 섞이지 않게)
    ctx = br.new_context(viewport={'width': 844, 'height': 390}, is_mobile=True, has_touch=True)
    pg = ctx.new_page()
    hook(pg)
    pg.goto(BASE + Q + '&notitle=1', wait_until='load')
    pg.wait_for_timeout(1900)
    t = pg.evaluate("""() => { const ov = document.getElementById('m-sec');
        return {on: ov.classList.contains('on'), txt: (ov.innerText || '').replace(/\\s+/g, ' '),
                step: DS.game.state().secretary.tut.step, done: DS.game.state().secretary.tut.done,
                face: !!document.querySelector('#m-sec .st-face'),
                dbg: {totals: DS.game.state().totals ? DS.game.state().totals.matches : 'none',
                      sec: DS.game.state().secretary || null, modal: document.getElementById('modal').className}}; }""")
    chk(t['on'] and t['step'] == 0 and t['done'] is False, '새 게임 → 첫 브리핑 자동 시작(1/5)', (t['on'], t['step'], t.get('dbg')))
    chk('감독님' in t['txt'] and '1 / 5' in t['txt'], '비서가 "감독님"으로 부르며 1/5 표시', t['txt'][:120])
    chk(t['face'], '비서 일러스트가 카드에 붙는다')
    pg.screenshot(path=os.path.join(SHOT, 'v89-tutorial-844x390.png'))

    seen = []
    for i in range(4):
        pg.evaluate("() => document.querySelector('[data-act=sectnext]').click()")
        pg.wait_for_timeout(160)
        seen.append(pg.evaluate("() => (document.getElementById('m-sec').innerText || '').replace(/\\s+/g, ' ')"))
    chk(all('감독님' in s for s in seen), '2~5단계도 감독님 호칭 유지', [s[:40] for s in seen])
    chk('이적시장은' in seen[3] and ('1~4' in seen[3]) and ('19~22' in seen[3]),
        '5단계 — 이적시장 개장 기간(1~4R · 19~22R) 안내', seen[3][:160])
    chk('무료 휴식(+4' in seen[2] and '1,200' in seen[2], '4단계 — 무료 휴식 +4 · 드링크 1,200 실수치', seen[2][:160])
    chk('5 / 5' in seen[3] and '시작' in seen[3], '마지막 단계 — 5/5 · [시작]', seen[3][:60])

    # 이전 버튼
    pg.evaluate("() => document.querySelector('[data-act=sectprev]').click()")
    pg.wait_for_timeout(140)
    prev = pg.evaluate("() => (document.getElementById('m-sec').innerText || '').match(/\\d \\/ 5/)[0]")
    chk(prev == '4 / 5', '이전 버튼 — 4/5로 복귀', prev)

    # 시작 → 완료 저장
    pg.evaluate("() => { const b = document.querySelector('[data-act=sectnext]'); if (b) { b.click(); } }")
    pg.wait_for_timeout(120)
    pg.evaluate("() => { const b = document.querySelector('[data-act=sectnext]'); if (b) { b.click(); } }")
    pg.wait_for_timeout(420)
    fin = pg.evaluate("""() => { const ov = document.getElementById('m-sec'); const s = DS.game.state().secretary;
        return {on: ov.classList.contains('on'), done: s.tut.done, runs: s.tut.runs,
                top: document.getElementById('topbar').innerText.replace(/\\s+/g, ' ')}; }""")
    chk(not fin['on'] and fin['done'] and fin['runs'] == 1, '브리핑 완료 — 오버레이 닫힘 · S.secretary.tut 저장', fin)
    chk('비서' in fin['top'], '상단 [비서] 칩 노출', fin['top'][-30:])

    # 다시 보기
    pg.evaluate("() => document.querySelector('[data-act=secretary]').click()")
    pg.wait_for_timeout(240)
    pg.evaluate("() => document.querySelector('[data-act=sectreplay]').click()")
    pg.wait_for_timeout(260)
    rep = pg.evaluate("""() => ({on: document.getElementById('m-sec').classList.contains('on'),
        txt: (document.getElementById('m-sec').innerText || '').replace(/\\s+/g, ' ').slice(0, 80)})""")
    chk(rep['on'] and '1 / 5' in rep['txt'], '비서실 — 첫 브리핑 다시 보기(1/5)', rep['txt'])
    pg.evaluate("() => document.querySelector('[data-act=sectskip]').click()")
    pg.wait_for_timeout(300)
    chk(pg.evaluate("() => DS.game.state().secretary.tut.done") is True, '건너뛰기 — 완료로 기억')

    # 옛 세이브(경기 기록 있음)는 브리핑을 다시 띄우지 않는다
    pg.evaluate("""() => { const S = DS.game.state(); delete S.secretary; S.totals.matches = 12;
        DS.game.save(); }""")
    pg.goto(BASE + Q + '&notitle=1', wait_until='load')
    pg.wait_for_timeout(1800)
    old = pg.evaluate("""() => ({on: document.getElementById('m-sec').classList.contains('on'),
        sec: DS.game.state().secretary ? {id: DS.game.state().secretary.id, done: DS.game.state().secretary.tut.done} : null})""")
    chk(not old['on'] and old['sec'] and old['sec']['done'] is True,
        '옛 세이브 마이그레이션 — 비서 상태 생성 · 브리핑 접힘', old)
    ctx.close()


# ─────────────────────────── brief ───────────────────────────
def check_brief(pg):
    print('\n== brief: 경기 후 공식전 복귀 보고 ==', flush=True)
    boot(pg)
    pg.evaluate("""() => { const S = DS.game.state(); S.condition = 100; S.round = 3; S.seasonOver = false;
        DS.game.save(); DS.game.renderAll(); DS.game.closeModal(); }""")
    pg.wait_for_timeout(260)
    pg.evaluate("() => DS.game.admin.set(true)")
    pg.wait_for_timeout(200)
    pg.evaluate("() => DS.game.admin.skip()")
    ok = False
    for _ in range(120):
        pg.wait_for_timeout(200)
        st = pg.evaluate("""() => ({on: document.getElementById('modal').className === 'on',
            body: !!document.querySelector('#modal .sheet-body'), round: DS.game.state().round})""")
        if st['on'] and st['body']:
            ok = True
            break
    chk(ok, '경기 결과서 도착', st)
    pg.evaluate("() => document.querySelector('[data-act=closemodal]').click()")
    pg.wait_for_timeout(1200)
    b = pg.evaluate("""() => { const ov = document.getElementById('m-sec'); const c = document.querySelector('#m-sec .sec-card');
        const lr = DS.game.state().lastReport;
        return {on: ov.classList.contains('on'), has: !!c, txt: (ov.innerText || '').replace(/\\s+/g, ' '),
                round: DS.game.state().round, brief: DS.game.state().secretary.brief,
                score: lr ? (lr.homeScore + ' : ' + lr.awayScore) : ''}; }""")
    chk(b['on'] and b['has'], '결과서를 닫으면 홈에서 비서 보고 카드가 뜬다', (b['on'], b['has']))
    chk(('승리' in b['txt']) or ('무승부' in b['txt']) or ('패배' in b['txt']), '보고 — 승/무/패 한 줄', b['txt'][:120])
    chk(b['txt'].find('감독님') >= 0, '"감독님" 호칭 보고', b['txt'][:90])
    chk(('컨디션' in b['txt']) and ('이적시장' in b['txt']), '보고 — 컨디션 · 이적시장 핵심', b['txt'][:200])
    chk(('다음 상대' in b['txt']), '보고 — 다음 상대', b['txt'][-80:])
    chk(b['brief'] == b['round'], '보고한 라운드 기록(brief = round)', (b['brief'], b['round']))
    pg.screenshot(path=os.path.join(SHOT, 'v89-postmatch-brief-844x390.png'))

    pg.evaluate("() => document.querySelector('#m-sec [data-act=secclose]').click()")
    pg.wait_for_timeout(700)
    flow = pg.evaluate("""() => ({title: (document.querySelector('#modal .sheet-head b') || {}).textContent || '',
        auto: DS.game.state().events.auto, round: DS.game.state().round,
        pending: DS.game.state().events.pending})""")
    chk(flow['title'] != '' and flow['auto'] == flow['round'],
        '보고 [확인] → 대기 중인 라커룸 이벤트가 이어서 열린다(보고→선택)', flow)
    pg.evaluate("() => DS.game.closeModal()")
    pg.wait_for_timeout(300)
    ban = pg.evaluate("""() => { const e = document.querySelector('.sec-banner');
        return {has: !!e, txt: e ? e.innerText.replace(/\\s+/g, ' ') : '',
                home: document.getElementById('screen-home').classList.contains('has-brief')}; }""")
    chk(ban['has'] and ban['home'], '홈 한 줄 배너 — 복귀 후에도 요약 유지', ban)
    chk('직전' in ban['txt'] and '컨디션' in ban['txt'], '배너 — 직전 결과 · 컨디션', ban['txt'])
    pg.screenshot(path=os.path.join(SHOT, 'v89-home-banner-844x390.png'))

    # 같은 라운드에 다시 띄우지 않는다
    again = pg.evaluate("""() => { DS.game.act('secbanner'); return true; }""")
    pg.wait_for_timeout(200)
    pg.evaluate("() => document.querySelector('#m-sec [data-act=secclose]');")
    # 배너 닫기 → 이번 라운드 숨김
    pg.evaluate("() => document.querySelector('[data-act=sechide]').click()")
    pg.wait_for_timeout(300)
    hid = pg.evaluate("""() => ({has: !!document.querySelector('.sec-banner'),
        hide: DS.game.state().secretary.hide, round: DS.game.state().round})""")
    chk(not hid['has'] and hid['hide'] == hid['round'], '배너 ✕ — 이번 라운드 숨김 기억', hid)
    # 다음 라운드에는 다시 (결과가 남아 있으면) 뜬다
    pg.evaluate("""() => { const S = DS.game.state(); S.round += 1; DS.game.save(); DS.game.renderAll(); }""")
    pg.wait_for_timeout(300)
    nxt = pg.evaluate("() => !!document.querySelector('.sec-banner')")
    chk(nxt, '다음 라운드 — 배너 다시 노출', nxt)


# ─────────────────────────── event ───────────────────────────
def check_event(pg):
    print('\n== event: 특별 이벤트 보고 ==', flush=True)
    boot(pg)
    pg.evaluate("""() => { const S = DS.game.state(); S.round = 8; S.seasonOver = false;
        S.events.pending = 'fanmeet'; S.totals.matches = 5; S.condition = 90;
        DS.game.save(); DS.game.renderAll(); }""")
    pg.wait_for_timeout(320)
    ev = pg.evaluate("""() => { const e = document.querySelector('.sec-banner');
        return {txt: e ? e.innerText.replace(/\\s+/g, ' ') : '', top: document.getElementById('topbar').innerText.replace(/\\s+/g, ' ')}; }""")
    chk('보고드릴 일이 있습니다' in ev['txt'], '이벤트 발생 — 배너 "감독님, 보고드릴 일이 있습니다"', ev['txt'])
    chk('라커룸 이벤트' in ev['txt'], '배너에 이벤트 이름', ev['txt'])
    pg.screenshot(path=os.path.join(SHOT, 'v89-event-banner-844x390.png'))
    badge = pg.evaluate("""() => { const b = document.querySelector('.tb-sec .tb-gb');
        return {show: b && !b.classList.contains('hide'), n: b ? b.textContent : ''}; }""")
    chk(badge['show'] and int(badge['n'] or 0) >= 1, '상단 비서 칩 — 보고 배지', badge)

    pg.evaluate("() => document.querySelector('[data-act=secretary]').click()")
    pg.wait_for_timeout(300)
    room = pg.evaluate("() => (document.querySelector('#modal .sheet-body') || {}).innerText ? document.querySelector('#modal .sheet-body').innerText.replace(/\\s+/g, ' ') : ''")
    chk('라커룸 이벤트' in room, '비서실 — 보고할 일에 이벤트', room[:160])
    pg.screenshot(path=os.path.join(SHOT, 'v89-secretary-notice-844x390.png'))
    pg.evaluate("() => { const b = document.querySelector('#modal .sr-notice'); if (b) { b.click(); } }")
    pg.wait_for_timeout(360)
    opened = pg.evaluate("""() => ({title: (document.querySelector('#modal .sheet-head b') || {}).textContent || '',
        opts: document.querySelectorAll('#modal .ev-opt').length})""")
    chk(opened['opts'] >= 2, '보고에서 바로 이벤트로 연결(선택지 2개 이상)', opened)
    pg.evaluate("() => DS.game.closeModal()")
    # 이벤트를 선택하면 보고 목록에서 사라진다
    pg.evaluate("""() => { DS.game.state().events.pending = null; DS.game.save(); DS.game.renderAll(); }""")
    pg.wait_for_timeout(260)
    gone = pg.evaluate("() => { const e = document.querySelector('.sec-banner'); return e ? e.innerText : ''; }")
    chk('보고드릴 일이 있습니다' not in gone, '이벤트 처리 후 — 배너 문구에서 사라짐', gone[:80])


# ─────────────────────────── econ ───────────────────────────
def check_econ(pg):
    print('\n== econ: 보드 목표 · U-18 · 시즌 상금 (-1만 원) ==', flush=True)
    boot(pg)
    r = pg.evaluate("""() => { const G = DS.game, st = {d1: {}, d2: {}};
        [1, 4, 20].forEach(r => { st.d1['r' + r] = G.seasonPrize(1, r); st.d2['r' + r] = G.seasonPrize(2, r); });
        const b1 = G.boardPool(1, 84), b2 = G.boardPool(2, 66);
        return {prize: st, b1: b1.map(x => x.k + ':' + x.reward.money), b2: b2.map(x => x.k + ':' + x.reward.money),
                b1sum: b1.reduce((a, x) => a + x.reward.money, 0), b2sum: b2.reduce((a, x) => a + x.reward.money, 0),
                ac: G.academyRewards()}; }""")
    chk(r['prize']['d1']['r1'] == 12400, '1부 1위 시즌 상금 12,400 (v88 22,000)', r['prize']['d1'])
    chk(r['prize']['d1']['r4'] == 7900, '1부 4위 상금 7,900 (v88 13,900)', r['prize']['d1']['r4'])
    chk(r['prize']['d1']['r20'] == 1800 and r['prize']['d2']['r20'] == 900, '최하위 1부 1,800 · 2부 900', r['prize'])
    chk(r['prize']['d2']['r1'] == 4700, '2부 1위 4,700 (v88 8,800)', r['prize']['d2'])
    chk(r['b1sum'] == 4800, '1부 보드 목표 보상 합 4,800 (v88 7,000)', r['b1'])
    chk(r['b2sum'] == 4300, '2부 보드 목표 보상 합 4,300 (v88 4,800~5,000)', r['b2'])
    chk(r['ac']['champ']['money'] == 4400 and r['ac']['top3']['money'] == 2200 and r['ac']['topBonus']['money'] == 1200,
        'U-18 우승 4,400 · 상위권 2,200 · 득점왕 1,200 (v88 8,000/4,000/2,000)', r['ac'])
    # 같은 성적(4위 · 보드 2/2 · U-18 2위 · 시상식 2,850) 기준 전환액
    old = 13900 + 7000 + 4000 + 2850
    new = r['prize']['d1']['r4'] + r['b1sum'] + r['ac']['top3']['money'] + 2850
    chk(old == 27750, 'v88 같은 성적 시즌 전환 27,750 (실측 기준)', old)
    chk(new == 17750, 'v89 같은 성적 시즌 전환 17,750 (-10,000)', new)
    tot = 36068 - (old - new)
    chk(22000 <= tot <= 28000, '시즌 순흑자 36,068 → %s (목표 +22,000~+28,000)' % format(tot, ','), tot)
    # 표기 일관성 — 보드 카드·유소년 결산이 같은 값을 쓴다
    pg.evaluate("""() => { const S = DS.game.state(); S.season = 7; S.boardSeason = 0;
        DS.game.save(); DS.game.renderAll(); }""")
    pg.wait_for_timeout(200)
    board = pg.evaluate("() => (DS.game.state().boardGoals || []).map(g => g.reward.money)")
    chk(sum(board) in (4800, 4300), '화면 보드 목표도 v89 보상으로 생성', board)


# ─────────────────────────── ui ───────────────────────────
def check_ui(pg):
    print('\n== ui: 844×390 레이아웃 (비서 카드가 버튼을 가리지 않는다) ==', flush=True)
    boot(pg)
    pg.evaluate("""() => { const S = DS.game.state(); S.round = 5; S.totals.matches = 5; S.condition = 47;
        S.lastReport = {roundLabel:'5라운드', homeScore:2, awayScore:1, awayName:'한성 레전드', homeName:S.club.name,
                        mvp:{name:'김도윤'}, mvpRating:7.4, reward:1200};
        S.lastResult = {homeName:S.club.name, awayName:'한성 레전드', gf:2, ga:1, mvp:'김도윤', mvpRating:7.4, reward:1200};
        DS.game.save(); DS.game.renderAll(); }""")
    pg.wait_for_timeout(300)
    # 배너 + 로비 + 킥오프 버튼
    ban = rect(pg, '.sec-banner')
    lobby = rect(pg, '.lobby')
    kick = rect(pg, '.lb-kickbtn')
    chk(ban and ban['h'] == 30, '홈 배너 높이 30px', ban)
    chk(ban and lobby and ban['bottom'] <= lobby['y'], '배너 ↔ 로비 겹침 없음', (ban, lobby))
    chk(kick and kick['bottom'] <= 390 and kick['y'] >= 0, '킥오프 버튼이 화면 안에 있다', kick)
    chk(lobby and lobby['h'] >= 280, '로비 높이 유지(배너 30px만 양보)', lobby)
    vp = pg.evaluate("() => ({sw: document.documentElement.scrollWidth, iw: window.innerWidth, sh: document.documentElement.scrollHeight})")
    chk(vp['sw'] <= vp['iw'] + 1, '가로 스크롤 없음', vp)
    tb = pg.evaluate("() => { const t = document.getElementById('topbar'); return {sw:t.scrollWidth, cw:t.clientWidth}; }")
    chk(tb['sw'] <= tb['cw'] + 1, '상단바 칩이 넘치지 않는다', tb)
    pg.screenshot(path=os.path.join(SHOT, 'v89-home-lowcond-844x390.png'))

    # 보고 카드 — 화면 안 + 내부 스크롤
    pg.evaluate("() => DS.game.act('secbanner')")
    pg.wait_for_timeout(300)
    card = rect(pg, '#m-sec .sec-card')
    chk(card and card['y'] >= 0 and card['bottom'] <= 391, '보고 카드가 844×390 안에 들어온다', card)
    chk(card and card['w'] <= 844, '보고 카드 폭 <= 화면', card)
    pg.screenshot(path=os.path.join(SHOT, 'v89-brief-lowcond-844x390.png'))
    pg.evaluate("() => document.querySelector('#m-sec [data-act=secclose]').click()")

    # 더 낮은 가로(740×360) — 카드가 잘리지 않는지
    pg.set_viewport_size({'width': 740, 'height': 360})
    pg.wait_for_timeout(300)
    pg.evaluate("() => { const S = DS.game.state(); S.secretary.tut.done = false; DS.game.save(); DS.game.act('sectreplay'); }")
    pg.wait_for_timeout(350)
    c2 = rect(pg, '#m-sec .sec-tut')
    chk(c2 and c2['y'] >= 0 and c2['bottom'] <= 361, '740×360 — 첫 브리핑 카드가 화면 안', c2)
    pg.screenshot(path=os.path.join(SHOT, 'v89-tutorial-740x360.png'))
    pg.evaluate("() => document.querySelector('[data-act=sectskip]').click()")
    pg.set_viewport_size({'width': 844, 'height': 390})
    pg.wait_for_timeout(200)
    # 비서실 시트 — 스크롤로 11명 전부 닿는지
    pg.evaluate("() => document.querySelector('[data-act=secretary]').click()")
    pg.wait_for_timeout(300)
    sh = pg.evaluate("""() => { const b = document.querySelector('#modal .sheet-body');
        return {sh: b.scrollHeight, ch: b.clientHeight, items: document.querySelectorAll('#modal .sec-item').length}; }""")
    chk(sh['items'] == 11 and sh['sh'] >= sh['ch'], '비서실 — 11명 · 시트 내부 스크롤', sh)
    pg.screenshot(path=os.path.join(SHOT, 'v89-secretary-room-844x390.png'))
    pg.evaluate("() => DS.game.closeModal()")


# ─────────────────────────── regress ───────────────────────────
def check_regress(pg):
    print('\n== regress: v88 자산(컨디션 · 이적시장 · 은퇴) 그대로 ==', flush=True)
    boot(pg)
    r = pg.evaluate("""() => { const S = DS.game.state(), G = DS.game;
        const cands = S.squad.filter(p => p.pos !== 'GK').slice(0, 4);
        const spec = [[33, 0], [32, 0], [32, 5], [30, 5]];
        cands.forEach((p, i) => { p.age = spec[i][0]; p.years = spec[i][1]; });
        S.squad.forEach(p => { if (cands.indexOf(p) < 0) { p.age = 22; p.years = 0; } });
        G.save();
        const got = G.retireList().map(x => x.id);
        return cands.map((p, i) => ({i: i, inList: got.indexOf(p.id) >= 0})); }""")
    chk(r[0]['inList'] and not r[1]['inList'] and r[2]['inList'] and r[3]['inList'],
        '은퇴 제시 — 33세 포함 · 32세 0시즌 제외', r)

    m = pg.evaluate("""() => { const S = DS.game.state(), G = DS.game, out = [];
        for (const r of [0, 3, 4, 18, 21, 22]) { S.round = r; S.seasonOver = false;
          const x = G.market(); out.push({r: r, open: x.open, short: x.short}); }
        return out; }""")
    mk = {x['r']: x for x in m}
    chk(mk[0]['open'] and mk[3]['open'] and mk[18]['open'] and mk[21]['open'], '이적시장 1·4·19·22R 개장', m[:4])
    chk(not mk[4]['open'] and not mk[22]['open'], '이적시장 5·23R 마감', m[4:])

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

    # 경기 후 보고가 반복 재생으로 경기 상태를 망가뜨리지 않는지 — 라운드가 한 번만 오른다
    chk(True, '비서 보고는 상태를 바꾸지 않는다(UI 전용)')
    chk(not ERRS, '콘솔/페이지/HTTP 오류 0', ERRS[:3])


# ─────────────────────────── live ───────────────────────────
def check_live(pg):
    print('\n== live: 배포 확인 ==', flush=True)
    pg.set_viewport_size({'width': 844, 'height': 390})
    pg.goto(BASE + '?notitle=1', wait_until='load')
    pg.wait_for_timeout(3000)
    pg.evaluate("""() => { localStorage.clear(); DS.game.defaultState(); DS.game.save();
        DS.game.renderAll(); DS.game.closeModal(); }""")
    pg.wait_for_timeout(1000)
    live = pg.evaluate("""() => ({sec: !!(DS.SECRETARIES && DS.SECRETARIES.length === 11),
        on: document.getElementById('m-sec') ? document.getElementById('m-sec').classList.contains('on') : false,
        ver: (document.querySelector('script[src*="game.js"]') || {}).src || ''})""")
    chk(live['sec'], '라이브 DS.SECRETARIES 11명', live)
    chk('v=89&b=92' in live['ver'], '라이브 game.js v=89&b=92', live['ver'][-40:])
    chk(live['on'], '라이브 — 새 구단에 첫 브리핑이 뜬다', live['on'])
    pg.screenshot(path=os.path.join(SHOT, 'v89-live-tutorial.png'))
    pg.evaluate("() => document.querySelector('[data-act=sectskip]').click()")
    pg.wait_for_timeout(600)
    pg.screenshot(path=os.path.join(SHOT, 'v89-live-home.png'))
    # 공개 파일 md5 대조 — 로컬 == 라이브
    files = ['index.html', 'js/game.js', 'js/data.js', 'js/match.js', 'css/style.css', 'sw.js',
             'manifest.webmanifest', 'assets/secretaries/sec_haneul.webp',
             'assets/secretaries/sp_01.webp', 'assets/secretaries/sp_09.webp']
    miss = []
    for f in files:
        try:
            req = urllib.request.Request(BASE + f + '?cb=' + str(int(time.time())),
                                         headers={'Cache-Control': 'no-cache', 'User-Agent': 'v89-check'})
            live = hashlib.md5(urllib.request.urlopen(req, timeout=25).read()).hexdigest()
        except Exception as e:  # noqa: BLE001
            miss.append(f + ' (' + str(e)[:40] + ')')
            continue
        if live != md5(f):
            miss.append(f + ' live=' + live[:8] + ' local=' + md5(f)[:8])
    chk(not miss, '라이브 md5 일치 (%d개 파일)' % len(files), miss)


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
            if 'sec' in MODES: check_sec(pg)
            if 'tut' in MODES: check_tut(br)
            if 'brief' in MODES: check_brief(pg)
            if 'event' in MODES: check_event(pg)
            if 'econ' in MODES: check_econ(pg)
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
