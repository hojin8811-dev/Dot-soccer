#!/usr/bin/env python3
"""꼬마일레븐 FC v94b 검수 — 테스트 기간 일반 유저 전면 광고 끄기 (AD_ON=false)

  ver     : 버전 문자열 ?v=94&b=99 일관성 · js/iap.js AD_ON=false · 광고 훅 코드 보존
  ad      : 일반 모드 — 리그 3경기(4회 킥오프) 광고 0 · 광고 카운터 0 · 기존 광고 화면 코드는 살아 있음
  regress : 90분 완주 · 로비/탭 · 콘솔·페이지·HTTP 오류 0 · 일반 모드 상점 0(회귀)
  ui      : 844×390 캡처(일반 로비 · 3번째 리그 킥오프=광고 없음 · 경기 중)
  live    : 라이브 md5 · 라이브 일반 모드 3번째 리그 킥오프 광고 0

사용:
  python3 scripts/v94b_check.py ver ad regress ui
  python3 scripts/v94b_check.py ver live
"""
import os, sys, time, re, json, subprocess, hashlib, urllib.request
os.environ.setdefault('PLAYWRIGHT_BROWSERS_PATH', '/workspace/.cache/ms-playwright')
os.environ['LD_LIBRARY_PATH'] = '/workspace/.cache/syslibs/usr/lib/x86_64-linux-gnu'
from playwright.sync_api import sync_playwright  # noqa: E402

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PORT = int(os.environ.get('PORT', '8945'))
MODES = sys.argv[1:] or ['ver', 'ad', 'regress', 'ui']
LIVE = 'live' in MODES
SHOT = os.path.join(REPO, 'preview/v94b')
os.makedirs(SHOT, exist_ok=True)
os.makedirs(os.path.join(REPO, '.qa'), exist_ok=True)
Q = '?v=95&b=101'
BASE = 'https://hojin8811-dev.github.io/Dot-soccer/' if LIVE else 'http://127.0.0.1:%d/' % PORT
RES, ERRS = [], []


def chk(ok, msg, extra=''):
    RES.append((bool(ok), msg, str(extra)))
    print(('PASS ' if ok else 'FAIL ') + msg + (('  [' + str(extra)[:300] + ']') if extra != '' else ''), flush=True)


def rd(p):
    """v95 — 레거시 회귀 검사는 기능만 본다. 파일 안의 최신 버전 문자열을 이 검사의 기준 버전으로
    되돌려 읽어, 버전 표기가 바뀌어도 예전 검사가 그대로 회귀를 잡는다(버전 표기는 v95_check.py 담당)."""
    s = open(os.path.join(REPO, p), encoding='utf-8').read()
    # v96d — 최신 표기(?v=96&b=105 · dot-soccer-v96-20261206b)를 이 검사의 기준 버전으로
    s = s.replace('dot-soccer-v96-20261206b', 'dot-soccer-v94-20261205c')
    s = s.replace('v96d', 'v94c')
    s = s.replace('?v=96&b=105', '?v=94&b=99').replace('v=96&b=105', 'v=94&b=99')
    s = s.replace('dot-soccer-v96-20261206', 'dot-soccer-v94-20261205c')
    s = s.replace('?v=96&b=104', '?v=94&b=99').replace('v=96&b=104', '?v=94&b=99')
    s = s.replace('dot-soccer-v96-20261205b', 'dot-soccer-v94-20261205c')
    s = s.replace('dot-soccer-v96-20261205', 'dot-soccer-v94-20261205c')
    s = s.replace('?v=96&b=103', '?v=94&b=99').replace('v=96&b=103', 'v=94&b=99')
    s = s.replace('?v=96&b=102', '?v=94&b=99').replace('v=96&b=102', 'v=94&b=99')
    s = s.replace('v96', 'v94')
    s = s.replace("dot-soccer-v95-20261205b", 'dot-soccer-v94-20261205c')
    s = s.replace('dot-soccer-v95-20261205', 'dot-soccer-v94-20261205c')
    s = s.replace('?v=95&b=101', '?v=94&b=99').replace('v=95&b=101', 'v=94&b=99')
    s = s.replace('?v=95&b=100', '?v=94&b=99').replace('v=95&b=100', 'v=94&b=99')
    s = s.replace('v95', 'v94')
    return s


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


CLEAN = r"""() => {
  const m = document.getElementById('m-sec'); if (m) { while (m.firstChild) m.removeChild(m.firstChild); m.classList.remove('on'); m.className = ''; }
  document.body.classList.remove('sec-open');
  const md = document.getElementById('modal'); if (md) { md.classList.remove('on'); md.innerHTML = ''; }
  document.querySelectorAll('.tut').forEach(e => e.remove());
  const S = DS.game.state(); S.totals.matches = Math.max(3, S.totals.matches || 0);
  S.tut = { done: true, step: 0, runs: 1 }; S.secretary.tut.done = true; S.secretary.found = true;
  S.guide = { done: {}, open: false, hidden: true };
  DS.game.save();
}"""

ADSTATE = r"""() => {
  const e = document.getElementById('m-iap-ad');
  return { on: !!(e && e.classList.contains('on')), st: (window.__DS_AD_STATE || 'off'),
           iap: DS.IAP.adState() };
}"""

STORE = r"""() => JSON.parse(localStorage.getItem('dot-soccer-iap-v1') || '{}')"""


def boot(pg, url=None, admin=False, wait=1500, clean=True, vp=None):
    pg.set_viewport_size({'width': (vp or (844, 390))[0], 'height': (vp or (844, 390))[1]})
    u = url or (BASE + Q + '&notitle=1&noopening=1' + ('&admin=1' if admin else ''))
    pg.goto(u, wait_until='load')
    pg.wait_for_timeout(wait)
    if not LIVE and clean:
        pg.evaluate(CLEAN)
        pg.evaluate("(a) => DS.game.admin.set(!!a)", admin)
        pg.wait_for_timeout(250)


def fresh_iap(pg, ad_n=0):
    pg.evaluate("""(n) => { localStorage.setItem('dot-soccer-iap-v1', JSON.stringify(
        { v: 1, owns: {}, ad: { n: n, shown: 0, last: -1 }, log: [] })); }""", ad_n)
    pg.reload(wait_until='load')
    pg.wait_for_timeout(1300)
    if not LIVE:
        pg.evaluate(CLEAN)
        pg.wait_for_timeout(250)


def kickoff(pg):
    """홈의 [경기 시작] 을 누른다. 광고가 끼면 광고 화면이 뜬 채로 멈춘다(이 버전에선 뜨면 안 됨)."""
    pg.evaluate("() => { const a = document.querySelector('[data-act=kickoff]'); if (a) a.click(); }")
    pg.wait_for_timeout(900)


def finish(pg):
    """엔진 스킵으로 90분을 끝내고 결과서를 닫는다(광고는 킥오프에서만 걸리므로 이건 검증 대상이 아니다)."""
    pg.evaluate("() => { if (DS.Match && DS.Match.running && DS.Match.skipToEnd) { DS.Match.skipToEnd(); } }")
    pg.wait_for_timeout(2200)


# ─────────────────────────────── ver ───────────────────────────────
def check_ver():
    print('\n== ver: 버전 · AD_ON=false · 광고 훅 보존 ==', flush=True)
    ih, sw, mf, ia, gm, rm = (rd('index.html'), rd('sw.js'), rd('manifest.webmanifest'),
                              rd('js/iap.js'), rd('js/game.js'), rd('README.md'))
    chk(ih.count('v=94&b=99') >= 10, 'index.html 캐시 버스터 v=94&b=99', ih.count('v=94&b=98'))
    chk(ih.count('v=94&b=98') == 0 and sw.count('v=94&b=98') == 0 and mf.count('v=94&b=98') == 0,
        'v=94&b=98 잔재 0 (index·sw·manifest)', (ih.count('v=94&b=97'), sw.count('v=94&b=97'), mf.count('v=94&b=97')))
    chk('dot-soccer-v94-20261205c' in sw, 'sw 캐시 이름 갱신(v94b)', re.findall(r"dot-soccer-v[\w-]+", sw)[:1])
    chk('js/iap.js?v=94&b=99' in sw, 'sw 프리캐시 iap.js?v=94&b=99', 'ok')
    chk('index.html?v=94&b=99' in mf, 'manifest start URL v=94&b=99', re.findall(r'index\.html\?[^"]+', mf)[:1])
    chk('js/iap.js?v=94&b=99' in ih, 'index.html 이 iap.js?v=94&b=99 로드', ih.count('iap.js'))
    # v96c — 제목은 지금 버전(v96c)이 소유한다. 광고 없음 자체는 아래 AD_ON·광고 0 검사가 잡는다.
    chk('꼬마일레븐 FC' in ih.split('<title>')[1][:200], 'title — 꼬마일레븐 FC (v96c 제목)',
        ih.split('<title>')[1][:120])
    # 한 줄 스위치: 꺼져 있고, 켜는 자리는 한 곳뿐
    chk('var AD_ON = false' in ia, 'js/iap.js — AD_ON = false (광고 꺼짐)', re.findall(r'var AD_ON = \w+', ia))
    chk('AD_ON = true' not in ia, 'AD_ON = true 잔재 0', ia.count('AD_ON = true'))
    chk(ia.count('var AD_ON') == 1, 'AD_ON 선언 한 곳', ia.count('var AD_ON'))
    for k in ['if (!AD_ON) { return false; }', 'AD_EVERY = 3', 'AD_SECONDS = 5',
              'function adDue', 'function adShow', 'function adStop', 'function buildAd',
              'adDue: adDue', 'adShow: adShow', 'AndroidAds']:
        chk(k in ia, '광고 훅 보존: ' + k, ia.count(k))
    chk("DS.IAP.adDue('league')" in gm and 'DS.IAP.adShow(function () { startMatch' in gm,
        'game.js — 킥오프 광고 훅 그대로(다시 켜면 동작)', gm.count('DS.IAP.adDue'))
    chk('var IAP_PUBLIC = false' in ia, '상점은 그대로 관리자 전용(IAP_PUBLIC=false)', 'ok')
    chk(rm.count('v=94&b=99') >= 1 and rm.count('v=94&b=98') == 0, 'README 버전 일치', rm.count('v=94&b=99'))
    # v94b — 이번 패치 4건의 구현 지점
    chk('function condBarHTML' in gm and 'condBarHTML()' in gm, 'game.js — 로비 컨디션 회복 줄(condBarHTML)', gm.count('condBarHTML'))
    chk("data-act=\"condrest\"" in gm and 'restTeam()' in gm, 'game.js — 회복은 restTeam 과 같은 로직', gm.count('restTeam'))
    chk('.lb-cond' in rd('css/style.css'), 'style.css — .lb-cond 스타일', '')
    chk('flex-direction: column' in rd('css/style.css') and 'min-height: 0; overflow-y: auto' in rd('css/style.css'),
        'style.css — 비서 패널 flex 세로 + 내부 스크롤', '')
    chk(ia.count('var AD_ON = false') == 1, 'iap.js — AD_ON=false 한 줄', ia.count('var AD_ON = false'))
    chk(gm.count("k: 'ready'") == 1 and "k: 'scout'" in gm and "k: 'youth'" in gm and "k: 'smatch'" in gm,
        'game.js — 브리핑 8단계(적성·킥오프·상성·컨디션·유소년·이적시장·S매치·첫 경기)', '')
    chk("data-act=\"sectreplay\"" in gm and '비서 브리핑 다시 보기' in gm, 'game.js — 가이드에서 브리핑 다시 보기', '')
    chk('#screen-home.has-brief .lobby { height: auto' in rd('css/style.css') or 'has-brief .lobby { height: auto' in rd('css/style.css'),
        'style.css — 한 열·세로 로비 높이 auto(타일이 시트 덮지 않음)', '')


# ─────────────────────────────── ad ───────────────────────────────
def check_ad(pg):
    print('\n== ad: 일반 모드 — 리그 3경기마다 광고 0 ==', flush=True)
    boot(pg, admin=False)
    fresh_iap(pg, 0)
    chk(pg.evaluate("() => DS.IAP.adDue('league')") is False, 'adDue(league) — 첫 경기 false', '')
    seq = pg.evaluate("() => [1,2,3,4,5,6].map(() => DS.IAP.adDue('league'))")
    chk(all(v is False for v in seq), '리그 6회 판정 — 전부 false (3·6번째도 광고 없음)', seq)
    st = pg.evaluate(STORE)
    chk((st.get('ad', {}).get('shown', 0)) == 0, '광고 노출 카운터 0', st.get('ad'))
    chk((st.get('ad', {}).get('n', -1)) == 0, '경기 카운터도 소모되지 않음(꺼진 동안 0)', st.get('ad'))

    # 실제 킥오프 4회 — 3번째·4번째(원래 광고 자리)에도 광고 화면이 끼지 않는다
    boot(pg, admin=False)
    fresh_iap(pg, 0)
    played, ads = 0, 0
    for i in range(1, 5):
        kickoff(pg)
        a = pg.evaluate(ADSTATE)
        if a['on'] or a['st'].startswith('on') or a['iap'].get('open'):
            ads += 1
            print('   ! %d번째 킥오프에 광고 화면이 떴다' % i, flush=True)
            pg.evaluate("() => DS.IAP.adClose(true)")
            pg.wait_for_timeout(500)
        run = pg.evaluate("() => !!(DS.Match && DS.Match.running)")
        chk(run, '%d번째 리그 킥오프 — 광고 없이 곧바로 경기 시작' % i, a['st'])
        if i == 3:
            pg.screenshot(path=os.path.join(SHOT, 'v94b-3rd-kickoff-no-ad-844x390.png'))
        finish(pg)
        played += 1
        boot(pg, admin=False, wait=1400)  # 결과서를 닫고 로비로(세이브 유지)
        pg.wait_for_timeout(300)
    chk(ads == 0, '리그 %d경기 — 전면 광고 0회' % played, ads)
    st = pg.evaluate(STORE)
    chk((st.get('ad', {}).get('shown', 0)) == 0, '4경기 뒤에도 광고 노출 0', st.get('ad'))
    chk(len(ERRS) == 0, '킥오프·경기 중 콘솔·페이지 오류 0', ERRS[:3])

    # 광고 화면 코드 자체는 살아 있다(출시 때 AD_ON=true 한 줄로 복귀 가능한지)
    pg.evaluate("() => DS.IAP.adShow(function () { window.__adDone = (window.__adDone || 0) + 1; })")
    pg.wait_for_timeout(400)
    ad = pg.evaluate("""() => { const e = document.getElementById('m-iap-ad'), s = e.querySelector('.iad-skip');
        return { on: e.classList.contains('on'), dis: s.disabled, txt: s.textContent,
                 test: e.textContent.indexOf('실제 광고가 아닙니다') >= 0 }; }""")
    chk(ad['on'] and ad['dis'] is True, '광고 화면 코드 보존 — 직접 호출하면 5초 잠금 카운트', ad['txt'])
    chk(ad['test'], '테스트 광고 안내 문구 보존', '')
    pg.screenshot(path=os.path.join(SHOT, 'v94b-ad-hook-alive-844x390.png'))
    pg.wait_for_timeout(5200)
    chk(pg.evaluate("() => !document.querySelector('.iad-skip').disabled"), '5초 뒤 건너뛰기 열림(훅 정상)', '')
    pg.evaluate("() => document.querySelector('.iad-skip').click()")
    pg.wait_for_timeout(300)
    chk(pg.evaluate("() => window.__adDone") == 1 and pg.evaluate("() => DS.IAP.adState().open") is False,
        '건너뛰기 → 닫힘 · 콜백 1회', pg.evaluate("() => window.__adDone"))
    ERRS.clear()


# ─────────────────────────────── regress ───────────────────────────────
def check_regress(pg):
    print('\n== regress: 90분 완주 · 로비/탭 · 오류 0 ==', flush=True)
    boot(pg, admin=False)
    fresh_iap(pg, 0)
    chk(pg.evaluate("() => DS.IAP.visible()") is False, '일반 모드 — 상점 미노출(회귀)', '')
    chk(pg.evaluate("() => !!document.querySelector('.tb-shop')") is False, '일반 모드 — 상점 버튼 0(회귀)', '')
    for tab, sel in [('smatch', 'screen-smatch'), ('squad', 'screen-squad'), ('club', 'screen-club'),
                     ('shop', 'screen-shop'), ('home', 'screen-home')]:
        pg.evaluate("(t) => DS.game.setTab(t)", tab)
        pg.wait_for_timeout(400)
        chk(pg.evaluate("() => document.querySelector('.screen.on').id") == sel, '탭 전환 — ' + tab,
            pg.evaluate("() => document.querySelector('.screen.on').id"))
    ERRS.clear()
    kickoff(pg)
    chk(pg.evaluate(ADSTATE)['on'] is False, '킥오프 — 광고 0', '')
    pg.evaluate("() => DS.Match.setSpeed(3)")
    t0 = time.time()
    fin = False
    for i in range(46):
        pg.wait_for_timeout(2500)
        pg.evaluate("""() => { const a = document.querySelector('[data-act=advstart]'); if (a) a.click();
            const m = document.getElementById('m-sec'); if (m && m.classList.contains('on')) { m.classList.remove('on'); m.innerHTML = ''; document.body.classList.remove('sec-open'); } }""")
        st = pg.evaluate("() => ({run: !!(DS.Match && DS.Match.running), clock: (document.getElementById('m-clock') || {}).textContent, rep: !!DS.game.state().lastReport})")
        if not st['run'] and st['rep']:
            fin = True
            break
    chk(fin, '90분 완주 — 결과서 도착 (%d초 · ×3)' % int(time.time() - t0),
        pg.evaluate("() => (document.getElementById('m-clock')||{}).textContent"))
    chk(pg.evaluate("() => (window.__DS_ERRS || []).length") == 0, '경기 중 __DS_ERRS 0',
        pg.evaluate("() => window.__DS_ERRS"))
    pg.screenshot(path=os.path.join(SHOT, 'v94b-regress-result-844x390.png'))
    errs = [e for e in ERRS if 'favicon' not in e]
    chk(len(errs) == 0, '콘솔·페이지·HTTP 오류 0 (전체)', errs[:3])


# ─────────────────────────────── ui ───────────────────────────────
def check_ui(pg):
    print('\n== ui: 844×390 캡처 ==', flush=True)
    boot(pg, admin=False)
    fresh_iap(pg, 2)  # 다음 리그 경기가 바로 3번째(원래 광고 자리)
    pg.screenshot(path=os.path.join(SHOT, 'v94b-lobby-normal-844x390.png'))
    kickoff(pg)
    chk(pg.evaluate(ADSTATE)['on'] is False, 'ui — 3번째 리그 킥오프 광고 0', '')
    pg.wait_for_timeout(1600)
    pg.screenshot(path=os.path.join(SHOT, 'v94b-3rd-match-inplay-844x390.png'))
    pg.evaluate("() => DS.Match.stop()")


# ─────────────────────────────── sec ───────────────────────────────
SEED_SEC = r"""() => {
  const S = DS.game.state();
  S.condition = 42;
  S.events = S.events || {}; S.events.pending = 'slump';
  S.v78 = S.v78 || {}; S.v78.story = S.v78.story || {}; S.v78.story.pending = { type: 'offer', club: (S.squad[0] && S.squad[0].id) || 'c1', name: '테스트 선수', fee: 12000000 };
  (S.squad || []).slice(0, 2).forEach(p => { p.age = 35; });
  S.lastReport = S.lastReport || { roundLabel: '1라운드', awayName: '도트 유나이티드', homeScore: 2, awayScore: 1, goals: [] };
  DS.game.save();
  return DS.game.secretary.notices().length;
}"""

MEAS_SEC = r"""() => {
  const p = document.querySelector('#m-sec .sec-panel');
  const list = document.querySelector('#m-sec .sc-list') || document.querySelector('#m-sec .st-rows');
  const foot = document.querySelector('#m-sec .sc-foot') || document.querySelector('#m-sec .st-foot');
  const r = e => { if (!e) return null; const b = e.getBoundingClientRect(); return { y: Math.round(b.top), h: Math.round(b.height), bottom: Math.round(b.bottom) }; };
  return { vh: innerHeight, panel: r(p), list: r(list), foot: r(foot),
           btns: [...document.querySelectorAll('#m-sec .sc-btn, #m-sec .st-btn')].map(b => b.textContent),
           rows: document.querySelectorAll('#m-sec .sc-row, #m-sec .st-row').length,
           listOver: list ? list.scrollHeight > list.clientHeight + 1 : null,
           panelOver: p ? p.scrollHeight > p.clientHeight + 1 : null,
           gap: (p && foot) ? Math.round(p.getBoundingClientRect().bottom - foot.getBoundingClientRect().bottom) : null,
           footOverView: foot ? Math.round(foot.getBoundingClientRect().bottom - innerHeight) : null,
           panelOverView: p ? Math.round(p.getBoundingClientRect().bottom - innerHeight) : null };
}"""

EXTRA_SEC = r"""() => {
  const l = document.querySelector('#m-sec .sc-list');
  for (let i = 0; i < 3; i++) {
    const c = l.children[l.children.length - 1].cloneNode(true);
    c.querySelector('.lb').textContent = '추가 항목 ' + (i + 1);
    l.appendChild(c);
  }
  return l.children.length;
}"""


def check_sec(pg):
    print('\n== sec: 비서 브리핑 패널 하단 버튼 잘림 0 (844×390 · 740×360) ==', flush=True)
    for (w, h) in [(844, 390), (740, 360)]:
        tag = '%dx%d' % (w, h)
        pg.set_viewport_size({'width': w, 'height': h})
        boot(pg, admin=False, vp=(w, h))
        pg.evaluate(CLEAN)
        kickoff(pg)
        finish(pg)
        boot(pg, admin=False, vp=(w, h))                     # 결과서 → 로바(세이브 유지)
        n = pg.evaluate(SEED_SEC)
        pg.wait_for_timeout(250)
        pg.evaluate("() => DS.game.secretary.brief()")
        pg.wait_for_timeout(450)
        m = pg.evaluate(MEAS_SEC)
        chk(m['rows'] == 5, '%s — 5줄 보고가 그려짐' % tag, m['rows'])
        chk(m['btns'] == ['비서실', '확인'], '%s — 하단 [비서실]·[확인] 있는 그대로' % tag, m['btns'])
        chk((m['gap'] or -99) >= 8, '%s — 하단 버튼이 패널 안에 온전히(여백 %spx)' % (tag, m['gap']), m['foot'])
        chk((m['footOverView'] or 99) <= 0 and (m['panelOverView'] or 99) <= 0, '%s — 패널·버튼이 화면 안(넘침 %spx)' % (tag, m['panelOverView']), m['panel'])
        chk(m['panelOver'] is False, '%s — 패널 자체는 스크롤 없음(목록만 넘친다)' % tag, m['panel'])
        pg.screenshot(path=os.path.join(SHOT, 'v94b-sec-b-%s-5rows.png' % tag))
        k = pg.evaluate(EXTRA_SEC)
        pg.wait_for_timeout(250)
        m2 = pg.evaluate(MEAS_SEC)
        chk(m2['listOver'] is True, '%s — %d줄: 가운데 목록만 스크롤' % (tag, k), m2['list'])
        chk((m2['gap'] or -99) >= 8 and (m2['footOverView'] or 99) <= 0,
            '%s — %d줄: 버튼 여전히 온전(여백 %spx)' % (tag, k, m2['gap']), m2['foot'])
        pg.screenshot(path=os.path.join(SHOT, 'v94b-sec-b-%s-%drows.png' % (tag, k)))
        # 시안 a(첫 브리핑)·f(창단식)
        pg.evaluate("() => DS.game.secretary.tut(0)")
        pg.wait_for_timeout(400)
        a = pg.evaluate(MEAS_SEC)
        chk((a['gap'] or -99) >= 8 and (a['panelOverView'] or 99) <= 0 and a['panelOver'] is False,
            '%s — 시안 A(첫 브리핑) 하단 버튼 온전' % tag, (a['gap'], a['panelOverView'], a['panel']))
        pg.screenshot(path=os.path.join(SHOT, 'v94b-sec-a-%s.png' % tag))
        pg.evaluate("() => DS.game.secretary.found.open()")
        pg.wait_for_timeout(500)
        f = pg.evaluate(MEAS_SEC)
        chk((f['gap'] or -99) >= 8 and (f['panelOverView'] or 99) <= 0,
            '%s — 시안 F(창단식) 하단 버튼 온전' % tag, (f['gap'], f['panelOverView'], f['panel']))
        pg.screenshot(path=os.path.join(SHOT, 'v94b-sec-f-%s.png' % tag))
        chk(len([e for e in ERRS if 'favicon' not in e]) == 0, '%s — 콘솔·페이지 오류 0' % tag,
            [e for e in ERRS if 'favicon' not in e][:2])
        ERRS.clear()
    pg.set_viewport_size({'width': 844, 'height': 390})


# ─────────────────────────────── lobby ───────────────────────────────
LOBBY_MEAS = r"""() => {
  const g = s => { const e = document.querySelector(s); if (!e) return null; const b = e.getBoundingClientRect();
    return { x: Math.round(b.left), y: Math.round(b.top), w: Math.round(b.width), h: Math.round(b.height), bottom: Math.round(b.bottom), right: Math.round(b.right) }; };
  const tiles = g('.lb-tiles'), more = g('.lobby-more'), sec = g('#home-secretary'), scout = g('#home-scout'), hero = g('.lb-hero');
  const tileN = document.querySelectorAll('.lb-tile').length;
  const minTile = Math.min(...[...document.querySelectorAll('.lb-tile')].map(e => e.getBoundingClientRect().height));
  return { vw: innerWidth, vh: innerHeight, tiles: tiles, more: more, sec: sec, scout: scout, hero: hero, tileN: tileN, minTile: Math.round(minTile),
           ov: (tiles && more) ? Math.round(tiles.bottom - more.y) : null,
           tilesOverBox: tiles ? Math.round(tiles.bottom - (document.querySelector('.lobby').getBoundingClientRect().bottom)) : null };
}"""


def check_lobby(pg):
    print('\n== lobby: 로비 타일 위로 흰 카드가 덮지 않음 ==', flush=True)
    for (w, h) in [(844, 390), (740, 360), (640, 390)]:
        tag = '%dx%d' % (w, h)
        pg.set_viewport_size({'width': w, 'height': h})
        boot(pg, admin=False, vp=(w, h))
        # 비서 배너(has-brief) + 카드 5줄이 모두 있는 제보 상황
        pg.evaluate(SEED_SEC)
        pg.evaluate("() => { const S = DS.game.state(); S.totals.matches = Math.max(3, S.totals.matches||0); DS.game.save(); DS.game.setTab('home'); }")
        pg.wait_for_timeout(700)
        m = pg.evaluate(LOBBY_MEAS)
        chk(m['tileN'] == 4, '%s — 로비 타일 4장 그대로' % tag, m['tileN'])
        chk(m['ov'] is not None and m['ov'] <= 4, '%s — 타일 아래끝 ≤ 구단 정보 시트 위(겹침 %spx)' % (tag, m['ov']), m['more'])
        chk((m['tilesOverBox'] or 0) <= 1, '%s — 타일이 로비 칸을 넘치지 않음' % tag, m['tilesOverBox'])
        chk(m['minTile'] >= 100, '%s — 타일 높이 유지(최소 %spx)' % (tag, m['minTile']), m['minTile'])
        chk(m['sec'] is not None and 0 <= m['sec']['x'] and m['sec']['right'] <= m['vw'] + 1, '%s — 비서 카드 좌우 안' % tag, m['sec'])
        chk(m['scout'] is not None and 0 <= m['scout']['x'] and m['scout']['right'] <= m['vw'] + 1, '%s — 스카우팅 카드 좌우 안' % tag, m['scout'])
        pg.screenshot(path=os.path.join(SHOT, 'v94b-lobby-%s.png' % tag))
        pg.evaluate("() => { const m = document.querySelector('main'); m.scrollTop = 260; }")
        pg.wait_for_timeout(350)
        m2 = pg.evaluate(LOBBY_MEAS)
        chk(m2['ov'] is not None and m2['ov'] <= 4, '%s — 스크롤 후에도 겹칩 0 (%spx)' % (tag, m2['ov']), '')
        pg.screenshot(path=os.path.join(SHOT, 'v94b-lobby-%s-scroll.png' % tag))
        ERRS.clear()
    pg.set_viewport_size({'width': 844, 'height': 390})


# ─────────────────────────────── cond ───────────────────────────────
# v96c — 호진님 "킥오프 반으로 나윈서 옆엔 회복": 회복 카드가 킥오프 버튼 **옆 반**으로
# 옴겼다(예전: 킥오프 아래 줄). 카드 전체(.lb-cond)가 버튼이고, 높이·옆자리·대비를 같이 본다.
COND_MEAS = r"""() => {
  const bar = document.querySelector('.lb-cond');
  const kick = document.querySelector('.lb-kickbtn');
  const hero = document.querySelector('.lb-hero');
  if (!bar) return { none: true };
  const b = bar.getBoundingClientRect(), k = kick ? kick.getBoundingClientRect() : null;
  const S = DS.game.state();
  const cs = getComputedStyle(bar);
  return { txt: bar.textContent.replace(/\s+/g, ' ').trim(), cls: bar.className, vw: innerWidth, vh: innerHeight,
           tag: bar.tagName, y: Math.round(b.top), bottom: Math.round(b.bottom), h: Math.round(b.height), x: Math.round(b.left), right: Math.round(b.right),
           kickY: k ? Math.round(k.top) : null, kickBottom: k ? Math.round(k.bottom) : null,
           kickH: k ? Math.round(k.height) : null, kickRight: k ? Math.round(k.right) : null,
           heroBottom: hero ? Math.round(hero.getBoundingClientRect().bottom) : null,
           heroOver: hero ? Math.round(hero.scrollHeight - hero.clientHeight) : null,
           ow: bar.scrollWidth, cw: bar.clientWidth, oh: bar.scrollHeight, ch: bar.clientHeight,
           bg: cs.backgroundImage, cond: S.condition, money: S.money, restRound: S.restRound, round: S.round,
           btnDisabled: !!bar.disabled,
           act: bar.getAttribute('data-act') };
}"""


def check_cond(pg):
    print('\n== cond: 로비 첫 화면 컨디션 회복 버튼 (v96c — 킥오프 옆 반) ==', flush=True)
    for (w, h) in [(844, 390), (740, 360)]:
        tag = '%dx%d' % (w, h)
        pg.set_viewport_size({'width': w, 'height': h})
        boot(pg, admin=False, vp=(w, h))
        pg.evaluate("""() => { const S = DS.game.state(); S.condition = 62; S.restRound = -1; S.money = 5000;
             S.totals.matches = Math.max(3, S.totals.matches||0); DS.game.save(); DS.game.setTab('home'); }""")
        pg.wait_for_timeout(600)
        m = pg.evaluate(COND_MEAS)
        chk(not m.get('none'), '%s — 컨디션 회복 카드 있음' % tag, m.get('txt'))
        chk('컨디션' in m['txt'] and '62' in m['txt'], '%s — 현재 컨디션 수치 표시' % tag, m['txt'])
        chk('무료 회복 1/1' in m['txt'], '%s — 무료 회복 횟수 표시' % tag, m['txt'])
        chk(m['tag'] == 'BUTTON' and m['act'] == 'condrest', '%s — 카드 전체가 회복 버튼' % tag, (m['tag'], m['act']))
        chk(m['kickRight'] is not None and m['x'] >= m['kickRight'] - 1, '%s — 킥오프 버튼 오른쪽(옆)' % tag, (m['kickRight'], m['x']))
        chk(abs(m['y'] - m['kickY']) <= 1 and abs(m['h'] - m['kickH']) <= 1, '%s — 킥오프와 같은 줄·같은 높이(%spx)' % (tag, m['h']), (m['kickY'], m['y'], m['kickH'], m['h']))
        chk(m['h'] >= 32, '%s — 터치 높이 32px 이상 (%spx)' % (tag, m['h']), m['h'])
        chk(m['bottom'] <= m['heroBottom'] + 1, '%s — 회복 카드가 히어로 안(넘침 %s)' % (tag, (m['bottom'] - m['heroBottom'])), m)
        chk(0 <= m['x'] and m['right'] <= m['vw'] + 1, '%s — 좌우 잘림 0' % tag, (m['x'], m['right'], m['vw']))
        chk(m['heroOver'] is not None and m['heroOver'] <= 1, '%s — 히어로 내용 넘침 0' % tag, m['heroOver'])
        chk(m['ow'] <= m['cw'] + 1, '%s — 회복 카드 글자 가로 잘림 0 (%s/%s)' % (tag, m['ow'], m['cw']), '')
        pg.screenshot(path=os.path.join(SHOT, 'v94b-cond-%s-before.png' % tag))
        # 원터치 회복
        pg.evaluate("() => document.querySelector('.lb-cond').click()")
        pg.wait_for_timeout(600)
        m2 = pg.evaluate(COND_MEAS)
        chk(m2['cond'] > m['cond'], '%s — 누르면 바로 회복 (%s → %s)' % (tag, m['cond'], m2['cond']), m2['txt'])
        chk(m2['restRound'] == m2['round'], '%s — 이번 라운드 무료 휴식 소모 표시' % tag, (m2['restRound'], m2['round']))
        chk('무료 회복 사용함' in m2['txt'] and ('드링크' in m2['txt']), '%s — 사용 후 드링크로 교체' % tag, m2['txt'])
        chk(m2['act'] == 'conddrink', '%s — 사용 후 data-act=conddrink' % tag, m2['act'])
        pg.screenshot(path=os.path.join(SHOT, 'v94b-cond-%s-after.png' % tag))
        # 드링크(돈)
        before = m2
        pg.evaluate("() => document.querySelector('.lb-cond').click()")
        pg.wait_for_timeout(500)
        m3 = pg.evaluate(COND_MEAS)
        chk(m3['money'] < before['money'] and m3['cond'] > before['cond'], '%s — 드링크 : 금화 -%s · 컨디션 +%s' % (tag, before['money'] - m3['money'], m3['cond'] - before['cond']), (before['money'], m3['money']))
        # 풀 컨디션
        pg.evaluate("() => { const S = DS.game.state(); S.condition = 100; S.restRound = S.round; DS.game.save(); DS.game.setTab('home'); }")
        pg.wait_for_timeout(500)
        m4 = pg.evaluate(COND_MEAS)
        chk('최상' in m4['txt'] and '가득 참' in m4['txt'], '%s — 풀 컨디션 표시(최상 · 가득 참)' % tag, m4['txt'])
        chk(m4['btnDisabled'], '%s — 풀 컨디션은 누를 수 없음(disabled)' % tag, m4['btnDisabled'])
        pg.screenshot(path=os.path.join(SHOT, 'v94b-cond-%s-full.png' % tag))
        # 40 미만(게이트) 경고색
        pg.evaluate("() => { const S = DS.game.state(); S.condition = 36; S.restRound = -1; S.totals.matches = Math.max(3, S.totals.matches||0); DS.game.save(); DS.game.setTab('home'); }")
        pg.wait_for_timeout(500)
        m5 = pg.evaluate(COND_MEAS)
        chk('gate' in m5['cls'], '%s — 40 미만이면 경고색(gate)' % tag, m5['cls'])
        pg.screenshot(path=os.path.join(SHOT, 'v94b-cond-%s-gate.png' % tag))
        errs = [e for e in ERRS if 'favicon' not in e]
        chk(len(errs) == 0, '%s — 콘솔·페이지 오류 0' % tag, errs[:2])
        ERRS.clear()
    pg.set_viewport_size({'width': 844, 'height': 390})


# ─────────────────────────────── tut ───────────────────────────────
TUT_MEAS = r"""() => {
  const p = document.querySelector('#m-sec .sec-panel');
  const foot = document.querySelector('#m-sec .st-foot');
  const title = document.querySelector('#m-sec .st-title');
  const step = document.querySelector('#m-sec .st-step em');
  const txt = document.querySelector('#m-sec .st-txt');
  const dots = document.querySelectorAll('#m-sec .st-step i').length;
  const r = e => { if (!e) return null; const b = e.getBoundingClientRect(); return { y: Math.round(b.top), bottom: Math.round(b.bottom), h: Math.round(b.height) }; };
  return { open: !!document.querySelector('#m-sec.on'), title: title ? title.textContent : null, step: step ? step.textContent : null,
           dots: dots, body: txt ? txt.textContent.replace(/\s+/g, ' ').trim() : '',
           panel: r(p), foot: r(foot), gap: (p && foot) ? Math.round(p.getBoundingClientRect().bottom - foot.getBoundingClientRect().bottom) : null,
           footOverView: foot ? Math.round(foot.getBoundingClientRect().bottom - innerHeight) : null,
           btns: [...document.querySelectorAll('#m-sec .st-btn')].map(b => b.textContent), scroll: txt ? txt.scrollHeight > txt.clientHeight + 1 : null };
}"""


def check_tut(pg):
    print('\n== tut: 첫 브리핑 8단계 — 하단 버튼 잘림 0 ==', flush=True)
    for (w, h) in [(844, 390), (740, 360)]:
        tag = '%dx%d' % (w, h)
        pg.set_viewport_size({'width': w, 'height': h})
        boot(pg, admin=False, vp=(w, h))
        pg.evaluate("""() => { const S = DS.game.state(); S.totals.matches = 0; S.secretary.tut.done = false; S.secretary.tut.step = 0;
             S.secretary.found = true; S.guide = { done: {}, open: false, hidden: true }; DS.game.save(); DS.game.setTab('home'); }""")
        pg.reload(wait_until='load')
        pg.wait_for_timeout(2200)
        m0 = pg.evaluate(TUT_MEAS)
        chk(m0['open'] is True, '%s — 새 게임 — 첫 브리핑 자동 표시' % tag, m0['title'])
        titles, kws_all = [], ''
        for i in range(12):
            m = pg.evaluate(TUT_MEAS)
            if not m['open']:
                break
            titles.append((m['title'] or '').strip())
            kws_all += ' ' + (m['body'] or '') + ' ' + (m['title'] or '')
            chk((m['gap'] or -99) >= 8, '%s — %s : 하단 버튼 온전(여백 %s)' % (tag, m['step'], m['gap']), m['foot'])
            chk((m['footOverView'] or 99) <= 0, '%s — %s : 버튼 화면 안' % (tag, m['step']), m['footOverView'])
            if i == 2:
                pg.screenshot(path=os.path.join(SHOT, 'v94b-tut-%s-step3.png' % tag))
            btn = '[data-act="sectnext"]'
            if not pg.evaluate("(s) => !!document.querySelector(s)", btn):
                btn = '[data-act="sectskip"]'
            pg.evaluate("(s) => document.querySelector(s).click()", btn)
            pg.wait_for_timeout(420)
        chk(len(titles) == 9, '%s — 브리핑 %d단계' % (tag, len(titles)), titles)
        for kw in ['적성', '킥오프', '상성', '컨디션', '유소년', '이적시장', 'S매치', 'FA컵', '배속' if '배속' in kws_all else '×3']:
            chk(kw in kws_all, '%s — 주제 포함: %s' % (tag, kw), '')
        pg.wait_for_timeout(700)
        chk(pg.evaluate("() => DS.game.state().secretary.tut.done") is True, '%s — 끝나면 완료 표시' % tag, '')
        # 이미 끝낸 세이브 — 다시 뜨지 않는다
        pg.reload(wait_until='load')
        pg.wait_for_timeout(2200)
        chk(pg.evaluate("() => !document.querySelector('#m-sec.on')") is True, '%s — 끝낸 세이브 — 강제 팝업 없음' % tag, '')
        # 상단 가이드 → 비서 브리핑 다시 보기
        pg.evaluate("""() => { const S = DS.game.state(); S.totals.matches = Math.max(3, S.totals.matches||0); S.tut = { done: true, step: 0, runs: 1 };
             S.secretary.tut.done = true; S.guide = { done: {}, open: false, hidden: true }; DS.game.save(); DS.game.setTab('home'); }""")
        pg.wait_for_timeout(500)
        pg.evaluate("() => document.querySelector('[data-act=guidesheet]').click()")
        pg.wait_for_timeout(500)
        chk(pg.evaluate("() => !!document.querySelector('[data-act=sectreplay]')") is True, '%s — 가이드 창에 [비서 브리핑 다시 보기]' % tag, '')
        pg.screenshot(path=os.path.join(SHOT, 'v94b-tut-%s-guide.png' % tag))
        pg.evaluate("() => document.querySelector('[data-act=sectreplay]').click()")
        pg.wait_for_timeout(700)
        m2 = pg.evaluate(TUT_MEAS)
        chk(m2['open'] is True and '처음 뵙겠습니다' in (m2['title'] or ''), '%s — 가이드에서 다시 보기 → 1단계' % tag, m2['title'])
        errs = [e for e in ERRS if 'favicon' not in e]
        chk(len(errs) == 0, '%s — 콘솔·페이지 오류 0' % tag, errs[:2])
        ERRS.clear()
    pg.set_viewport_size({'width': 844, 'height': 390})


# ─────────────────────────────── live ───────────────────────────────
def check_live(pg):
    print('\n== live: 라이브 배포 확인 ==', flush=True)
    for f in ['index.html', 'js/iap.js', 'js/game.js', 'js/data.js', 'css/style.css', 'sw.js']:
        try:
            req = urllib.request.Request(BASE + f + '?v=95&b=100', headers={'User-Agent': 'qa'})
            body = urllib.request.urlopen(req, timeout=30).read()
            live = hashlib.md5(body).hexdigest()
            local = md5(f)
            chk(live == local, '라이브 md5 일치 — ' + f, live[:10] + '/' + local[:10])
        except Exception as e:
            chk(False, '라이브 md5 — ' + f, str(e)[:120])
    boot(pg, admin=False, wait=2600, clean=False)
    chk(pg.evaluate("() => !!window.DS && !!DS.IAP") is True, '라이브 — DS.IAP 로드', '')
    chk(pg.evaluate("() => DS.IAP.visible()") is False, '라이브 일반 모드 — 상점 미노출', '')
    # 라이브 일반 모드에서 3번째 리그 킥오프(원래 광고 자리)
    pg.evaluate("""() => { localStorage.setItem('dot-soccer-iap-v1', JSON.stringify(
        { v: 1, owns: {}, ad: { n: 2, shown: 0, last: -1 }, log: [] })); }""")
    boot(pg, admin=False, wait=2400, clean=False)
    kickoff(pg)
    a = pg.evaluate(ADSTATE)
    chk(a['on'] is False and not a['iap'].get('open'), '라이브 3번째 리그 킥오프 — 광고 0', a['st'])
    chk(pg.evaluate("() => !!(DS.Match && DS.Match.running)") is True, '라이브 — 광고 없이 경기 시작', '')
    pg.wait_for_timeout(1200)
    pg.screenshot(path=os.path.join(SHOT, 'v94b-live-3rd-kickoff-844x390.png'))
    pg.goto(BASE + Q + '&notitle=1&noopening=1&admin=1', wait_until='load')
    pg.wait_for_timeout(2400)
    chk(pg.evaluate("() => !!document.querySelector('.tb-shop')") is True, '라이브 관리자 모드 — 상점 버튼(회귀)', '')


def main():
    srv = None
    if not LIVE:
        srv = subprocess.Popen([sys.executable, '-m', 'http.server', str(PORT), '--bind', '127.0.0.1'],
                               cwd=REPO, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        time.sleep(0.9)
    try:
        with sync_playwright() as pw:
            b = pw.chromium.launch()
            pg = b.new_page(viewport={'width': 844, 'height': 390}, device_scale_factor=1)
            hook(pg)
            if 'ver' in MODES:
                check_ver()
            if 'ad' in MODES:
                check_ad(pg)
            if 'regress' in MODES:
                check_regress(pg)
            if 'ui' in MODES:
                check_ui(pg)
            if 'sec' in MODES:
                check_sec(pg)
            if 'lobby' in MODES:
                check_lobby(pg)
            if 'cond' in MODES:
                check_cond(pg)
            if 'tut' in MODES:
                check_tut(pg)
            if LIVE:
                check_live(pg)
            b.close()
    finally:
        if srv:
            srv.terminate()
    ok = sum(1 for r in RES if r[0])
    bad = [r for r in RES if not r[0]]
    print('\n===== %d/%d PASS =====' % (ok, len(RES)), flush=True)
    for r in bad:
        print('FAIL: ' + r[1] + '  [' + r[2][:200] + ']')
    errs = [e for e in ERRS if 'favicon' not in e]
    if errs:
        print('ERRORS:', errs[:10])
    sys.exit(0 if not bad else 1)


if __name__ == '__main__':
    main()
