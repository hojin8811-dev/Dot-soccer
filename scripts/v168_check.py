#!/usr/bin/env python3
"""v168 오픈 전 마감 패치 검수 — 844×390 · 390×844 실제 버튼 클릭.

  A ver     — index.html ?v=168&b=198 · sw CACHE · manifest · 옛 버전 잔재 0 · v168 css/사전 6종 200
  B found   — 새 게임: 타이틀 [게임 시작] → 국가 선택 → 구단(내 구단·이름) → 감독 택1
              → 창단 선수 뽑기(눌러서 확인·공짜로 다시 뽑기·뽑기 끝내기) → 브리핑 → 로비
  C reload  — 창단 완료 뒤 재로드에서 국가 선택이 다시 뜨지 않는지 · 중간 단계 재로드도 확인
  D market  — 1부 세이브: 이적 협상실 매물 8명 중 2명이 OVR 82~86 / 2부 세이브: 그 구간 없음
  E power   — 컨디션 30 세이브: 로비 '전력 76 · 실전 74' · 엔진 powerGap == 실전 − 상대
  F match   — 실제 1경기(×2): 킥오프 → 하프타임(팀 토크 건너뛰기 → 추천서 [그대로 후반 시작])
              → 종료 → 결과서 → 이적센터/쿠폰/감독실 입장
  G i18n    — 영어 브라우저(lang=en): 세로 회전 안내는 한국어 그대로 · 창단 뽑기 문구는 영어
  H portrait— 390×844 에서 회전 안내 한국어 노출 · 콘솔 오류 0

  python3 scripts/v168_check.py              # 로컬
  DS_LIVE=1 python3 scripts/v168_check.py    # 라이브
  DS_ONLY=ver,found python3 scripts/v168_check.py
"""
import os, sys, json, functools, http.server, socketserver, threading, time

os.environ.setdefault('PLAYWRIGHT_BROWSERS_PATH', '/workspace/.cache/ms-playwright')
os.environ.setdefault('LD_LIBRARY_PATH', '/workspace/localdeb/root/usr/lib/x86_64-linux-gnu')
from playwright.sync_api import sync_playwright  # noqa: E402

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PORT = int(os.environ.get('DS_PORT', '9531'))
LIVE = os.environ.get('DS_LIVE', '') == '1'
ONLY = [s for s in os.environ.get('DS_ONLY', '').split(',') if s]
OUT = os.environ.get('OUT', '/workspace/downloads/v168')
os.makedirs(OUT, exist_ok=True)
BASE = 'https://hojin8811-dev.github.io/Dot-soccer/' if LIVE else 'http://127.0.0.1:%d/' % PORT
PFX = 'live-' if LIVE else ''
Q = '?v=168&b=198'
RES, ERRS = [], []


def want(sec):
    return (not ONLY) or (sec in ONLY)


def ck(ok, name, detail=''):
    RES.append((name, bool(ok), str(detail)))
    print(('PASS ' if ok else 'FAIL ') + name + (('  [' + str(detail)[:400] + ']') if detail != '' else ''), flush=True)


class H(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a):
        pass


if not LIVE:
    socketserver.TCPServer.allow_reuse_address = True
    srv = socketserver.TCPServer(('127.0.0.1', PORT), functools.partial(H, directory=REPO))
    threading.Thread(target=srv.serve_forever, daemon=True).start()


def hook(pg):
    pg.on('pageerror', lambda e: ERRS.append('pageerror: ' + str(e)[:200]))

    def _con(m):
        if m.type != 'error':
            return
        t = m.text[:180]
        if 'Failed to load resource' in t or 'favicon' in t:
            return
        ERRS.append('console: ' + t)
    pg.on('console', _con)


def hud(pg):
    return pg.evaluate("() => (document.body.innerText || '').replace(/\\s+/g, ' ')")


def shot(pg, name):
    p = os.path.join(OUT, PFX + name + '.png')
    pg.screenshot(path=p)
    return p


def new_ctx(b, w=844, h=390, lang='ko'):
    ctx = b.new_context(viewport={'width': w, 'height': h}, locale='ko-KR' if lang == 'ko' else 'en-US')
    pg = ctx.new_page()
    hook(pg)
    return ctx, pg


def seed_js(seed):
    parts = ["localStorage.clear();"]
    for k, v in seed.items():
        parts.append("localStorage.setItem(%s, %s);" % (json.dumps(k), json.dumps(v)))
    return ''.join(parts)


def close_modal(pg):
    for sel in ['#modal [data-act="wktalkskip"]', '#modal [data-act="closemodal"]']:
        try:
            el = pg.query_selector(sel)
            if el and el.is_visible():
                el.click(); pg.wait_for_timeout(700); return sel
        except Exception:
            pass
    return ''


def close_sec(pg):
    """비서 무대(#m-sec)가 떠 있으면 닫는다 — 확인/✕/건너뛰기 순서."""
    for sel in ['#m-sec [data-act="sectskip"]', '#m-sec [data-act="secclose"]', '#m-sec .sc-x']:
        try:
            el = pg.query_selector(sel)
            if el and el.is_visible():
                el.click(); pg.wait_for_timeout(600); return sel
        except Exception:
            pass
    return ''


def to_lobby(pg, url, wait=2400):
    pg.goto(url, wait_until='load')
    pg.wait_for_timeout(wait)
    if pg.query_selector('#title-start'):
        pg.click('#title-start'); pg.wait_for_timeout(2000)
    for _ in range(4):
        close_modal(pg)
        close_sec(pg)
    return hud(pg)


BASE_SAVE = None
try:
    base_path = os.environ.get('DS_SAVE') or '/workspace/ds-v167-work/v167-save.json'
    BASE_SAVE = json.load(open(base_path, encoding='utf-8'))
except Exception as e:
    BASE_SAVE = None


def base_state(div=2, cond=None):
    s = json.loads(BASE_SAVE['dot-soccer-v3-save'])
    s['division'] = div
    s['startFix'] = 102
    s['totals']['matches'] = 1
    s['transfer'] = {'season': -1, 'round': -1, 'listings': [], 'myListings': [], 'sold': 0, 'bought': 0}
    for f in ('found', 'country', 'mgrPick', 'draft'):
        s.setdefault('secretary', {})[f] = True
    s['openLegend'] = {'seen': True, 'got': True, 'pic': 11, 'name': ''}
    if cond is not None:
        s['condition'] = cond
        for p in s['squad']:
            p['cond'] = cond
    return s


def seed_save(s):
    return {'dot-soccer-v3-save': json.dumps(s, ensure_ascii=False), 'dot-soccer-lang': 'ko',
            'dot-soccer-v135-legend-got': '1'}


with sync_playwright() as pw:
    br = pw.chromium.launch(args=['--no-sandbox'])

    # ── A. 버전·정적 ────────────────────────────────────────────────
    if want('ver'):
        if LIVE:
            import urllib.request
            idx = urllib.request.urlopen(BASE + 'index.html', timeout=20).read().decode('utf-8', 'replace')
            sw = urllib.request.urlopen(BASE + 'sw.js', timeout=20).read().decode('utf-8', 'replace')
            man = urllib.request.urlopen(BASE + 'manifest.webmanifest', timeout=20).read().decode('utf-8', 'replace')
            ck(Q in idx, 'A1 index ?v=168&b=198', idx.count('v=168&b=198'))
            ck('dot-soccer-v168-' in sw, 'A2 sw CACHE v168', sw.split('\n')[1][:60])
            ck('v=168&b=198' in man, 'A3 manifest start_url', '')
            for l in ('en', 'ja', 'zhtw', 'vi', 'es', 'pt'):
                try:
                    r = urllib.request.urlopen(BASE + 'js/i18n/v168-%s.js' % l, timeout=15)
                    ok = r.status == 200 and len(r.read()) > 500
                except Exception as e:
                    ok = False
                ck(ok, 'A4 v168 사전 %s 200' % l, '')
            for f in ('css/v168.css', 'js/game.js', 'js/data.js', 'js/match.js'):
                try:
                    r = urllib.request.urlopen(BASE + f, timeout=20)
                    ck(r.status == 200, 'A5 %s 200' % f, len(r.read()))
                except Exception as e:
                    ck(False, 'A5 %s 200' % f, str(e)[:80])
        else:
            idx = open(os.path.join(REPO, 'index.html'), encoding='utf-8').read()
            sw = open(os.path.join(REPO, 'sw.js'), encoding='utf-8').read()
            man = open(os.path.join(REPO, 'manifest.webmanifest'), encoding='utf-8').read()
            ck(idx.count('v=168&b=198') >= 215, 'A1 index ?v=168&b=198 (215+)', idx.count('v=168&b=198'))
            ck('v=167&b=195' not in idx, 'A2 옛 b=195 잔재 0', idx.count('v=167&b=195'))
            ck("var CACHE = 'dot-soccer-v168c-20261213-1';" in sw, 'A3 sw CACHE v168', '')
            ck('v=168&b=198' in man, 'A4 manifest start_url', '')

    # ── B. 창단식 실클릭 ─────────────────────────────────────────────
    if want('found'):
        ctx, pg = new_ctx(br)
        url = BASE + 'index.html?lang=ko&' + Q[1:]
        pg.goto(url, wait_until='load'); pg.wait_for_timeout(2200)
        pg.click('#title-start'); pg.wait_for_timeout(2000)
        t1 = pg.evaluate("()=>{const e=document.getElementById('m-sec'); return e?e.innerText.replace(/\\s+/g,' '):''}")
        ck('어느 나라에서 첫 휘슬' in t1, 'B1 국가 선택 화면', t1[:60])
        ck('자동으로 만들어집니다' in t1, 'B2 국가 안내 문구(자연 한국어)', t1[-90:])
        ck('알아서 만들어집니다' not in t1, 'B2b 옛 기계번역 문구 0', '')
        shot(pg, 'v168-01-country')
        pg.click('[data-act="fdcountry"][data-c="KR"]'); pg.wait_for_timeout(1300)
        t2 = pg.evaluate("()=>{const e=document.getElementById('m-sec'); return e?e.innerText.replace(/\\s+/g,' '):''}")
        ck('내 구단' in t2, 'B3 구단 단계 내 구단 표기(영어 MY CLUB 0)', 'MY CLUB' in t2)
        shot(pg, 'v168-02-club')
        pg.fill('#fdw-name', '태백 FC'); pg.wait_for_timeout(200)
        pg.click('[data-act="fddone"]'); pg.wait_for_timeout(1300)
        pg.click('.fdm-card'); pg.wait_for_timeout(1300)
        t3 = pg.evaluate("()=>{const e=document.getElementById('m-sec'); return e?e.innerText.replace(/\\s+/g,' '):''}")
        ck('창단 선수 뽑기' in t3, 'B4 뽑기 제목(자연 한국어)', t3[:50])
        ck('눌러서 확인' in t3 and '탭해서 공개' not in t3, 'B5 카드 뒷면 눌러서 확인', '')
        ck('공짜로 다시 뽑기' in t3 and '무료 재추첨' not in t3, 'B6 공짜로 다시 뽑기', '')
        ck('뽑기 끝내기' in t3, 'B7 뽑기 끝내기 버튼', '')
        shot(pg, 'v168-03-draft')
        for i in range(5):
            pg.click('[data-act="fddflip"][data-i="%d"]' % i); pg.wait_for_timeout(260)
        t4 = pg.evaluate("()=>{const e=document.querySelector('#m-sec .st-hint'); return e?e.innerText.replace(/\\s+/g,' '):''}")
        ck('다섯 명 모두 확인' in t4 and '뽑기 끝내기' in t4, 'B8 5장 완료 안내(문구-동작 일치)', t4[:120])
        shot(pg, 'v168-04-draft-done')
        pg.click('#fdd-done'); pg.wait_for_timeout(1400)
        # v168c ② — 끝내기 전 '명단에서 누가 빠지는지' 확인 화면이 한 단계 늘었다(오픈 전 P0 수정)
        if pg.query_selector('[data-act="fddcommit"]'):
            pg.click('[data-act="fddcommit"]'); pg.wait_for_timeout(1600)
        t5 = pg.evaluate("()=>{const e=document.getElementById('m-sec'); return e?e.innerText.replace(/\\s+/g,' '):''}")
        ck('환영합니다' in t5, 'B9 드래프트 종료 → 완료 시트', t5[:50])
        shot(pg, 'v168-05-done')
        for _ in range(10):
            b2 = pg.query_selector('[data-act="sectnext"]')
            if not b2:
                break
            b2.click(); pg.wait_for_timeout(420)
        pg.wait_for_timeout(1200)
        if pg.query_selector('#op-skip'):
            try:
                pg.click('#op-skip'); pg.wait_for_timeout(900)
            except Exception:
                pass
        h = hud(pg)
        ck('태백 FC' in h and ('킥오프' in h), 'B10 브리핑 → 로비 진입', h[:80])
        shot(pg, 'v168-06-lobby')
        pg.reload(wait_until='load'); pg.wait_for_timeout(2600)
        # 타이틀은 매 접속마다 뜬다 — [게임 시작]을 눌러 '이어하기'가 되는지만 본다
        if pg.query_selector('#title-start'):
            pg.click('#title-start'); pg.wait_for_timeout(2000)
        for _ in range(3):
            close_modal(pg)
        h2 = hud(pg)
        ck(('킥오프' in h2) or ('태백 FC' in h2), 'C1 재로드 → [게임 시작]으로 세이브 복귀(새 창단 아님)', h2[:90])
        t6 = pg.evaluate("()=>{const e=document.getElementById('m-sec'); return e?e.innerText.replace(/\\s+/g,' '):''}")
        ck('어느 나라에서 첫 휘슬' not in t6 and '어느 나라에서 첫 휘슬' not in h2, 'C2 재로드 뒤 국가 선택 재노출 0', t6[:80])
        shot(pg, 'v168-07-reload')
        ctx.close()

    # ── C-2. 창단 중간(국가 선택 직후) 재로드 ──────────────────────────
    if want('reloadmid'):
        ctx, pg = new_ctx(br)
        url = BASE + 'index.html?lang=ko&' + Q[1:]
        pg.goto(url, wait_until='load'); pg.wait_for_timeout(2000)
        pg.click('#title-start'); pg.wait_for_timeout(1800)
        pg.click('[data-act="fdcountry"][data-c="KR"]'); pg.wait_for_timeout(1200)
        pg.reload(wait_until='load'); pg.wait_for_timeout(2400)
        t = pg.evaluate("()=>{const e=document.getElementById('m-sec'); return e?e.innerText.replace(/\\s+/g,' '):''}")
        ck('어느 나라에서 첫 휘슬' not in t, 'C3 국가 선택 직후 재로드 → 국가 선택 재노출 0', t[:70])
        shot(pg, 'v168-08-reload-mid')
        ctx.close()

    # ── D. 1부/2부 이적시장 ─────────────────────────────────────────
    if want('market') and BASE_SAVE:
        for div in (1, 2):
            ctx, pg = new_ctx(br)
            pg.add_init_script(seed_js(seed_save(base_state(div))))
            to_lobby(pg, BASE + 'index.html?lang=ko&' + Q[1:])
            pg.click('[data-act="tab"][data-tab="shop"]'); pg.wait_for_timeout(900)
            pg.click('[data-hub="shop:nego"]'); pg.wait_for_timeout(1300)
            mk = pg.evaluate("()=>DS.game.market()")
            lst = pg.evaluate("""()=>{const S=DS.game.state(); return (S.transfer.listings||[]).map(function(x){
                return {ovr:DS.ratingOf(x.player), rar:x.player.rarity, lvl:x.player.level||0, age:x.player.age,
                        fee:x.fee, wage:x.wage, name:x.player.name, elite:!!x.elite};});}""")
            ovrs = [x['ovr'] for x in lst]
            elite = [x for x in lst if x['elite']]
            if div == 1:
                ck(mk['open'] and len(lst) == 8, 'D1 1부 이적창 매물 8명', '%s %s' % (mk['open'], len(lst)))
                ck(len(elite) == 2 and all(82 <= x['ovr'] <= 86 for x in elite),
                   'D2 1부 즉시전력 2명이 OVR 82~86', [(x['name'], x['ovr'], x['lvl'], x['fee']) for x in elite])
                ck(all(x['lvl'] <= 2 for x in elite), 'D3 1부 즉시전력 레벨 조작 없음(기본기로 OVR)', [(x['lvl']) for x in elite])
                ck(len([x for x in lst if not x['elite']]) == 6, 'D4 나머지 6명은 종전 규칙 그대로', max(ovrs))
            else:
                ck(mk['open'] and len(lst) == 8, 'D5 2부 이적창 매물 8명', len(lst))
                ck(len([x for x in lst if 82 <= x['ovr'] <= 86]) <= 1, 'D6 2부는 82~86 보장 없음(종전 규칙)', ovrs)
            shot(pg, 'v168-09-market-div%d' % div)
            # 매물 카드가 보이게 스크롤한 화면도 남긴다(84·86 카드 눈 검수용)
            pg.evaluate("()=>{const c=document.querySelectorAll('#modal .mkt'); if(c.length){const t=c[c.length-1]; t.scrollIntoView({block:'center'});}}")
            pg.wait_for_timeout(600)
            shot(pg, 'v168-09b-market-div%d-cards' % div)
            print('   DIV%d OVRs=%s' % (div, ovrs))
            ctx.close()

    # ── E. 표시 전력 ↔ 엔진 ────────────────────────────────────────
    if want('power') and BASE_SAVE:
        ctx, pg = new_ctx(br)
        pg.add_init_script(seed_js(seed_save(base_state(2, cond=30))))
        to_lobby(pg, BASE + 'index.html?lang=ko&' + Q[1:])
        info = pg.evaluate("""()=>{const g=DS.game; const q=g.qaCfg('league');
            return {cond:g.state().condition, line:(document.querySelector('.lb-team span')||{}).innerText||'',
              badges:(document.querySelector('.lb-badges')||{}).innerText.replace(/\\s+/g,' '),
              tp:q.teamPower, live:q.livePower, adj:q.condAdj, away:q.awayPower, awayLive:q.cfg.awayPower};}""")
        ck('실전' in info['line'], 'E1 컨디션 30 — 로비에 실전 전력 표기', info['line'])
        ck(info['live'] == info['tp'] + round(info['adj']), 'E2 실전 = 전력 + 컨디션 보정', '%s = %s + %s' % (info['live'], info['tp'], info['adj']))
        ck(info['adj'] < 0 and info['adj'] >= -3, 'E3 보정 폭 −3 이내', info['adj'])
        shot(pg, 'v168-10-power-cond30')
        # 엔진 powerGap 실제 값(킥오프 후 report.v39) — 컨디션 30 그대로 시작
        pg.click('[data-act="kickoff"]'); pg.wait_for_timeout(2500)
        gap = pg.evaluate("()=>{const g=DS.Match.v33(); const pr=DS.Match.probe(); return {gap:g.gap.diff, home:g.gap.home, away:g.gap.away, ff:(pr.v38&&pr.v38.formFactor)};}")
        ck(abs(gap['gap'] - (info['live'] - info['away'])) <= 1.2,
           'E4 엔진 powerGap ≈ 실전 − 상대', '%s vs %s' % (gap, round(info['live'] - info['away'], 1)))
        ck(gap['ff'] is not None and gap['ff'] < 1, 'E5 엔진 폼 계수도 1 미만(컨디션 30)', gap['ff'])
        pg.evaluate("()=>{try{DS.Match.quit?DS.Match.quit():0;}catch(e){}}")
        ctx.close()

    # ── F. 실제 1경기 ──────────────────────────────────────────────
    if want('match') and BASE_SAVE:
        ctx, pg = new_ctx(br)
        pg.add_init_script(seed_js(seed_save(base_state(2))))
        to_lobby(pg, BASE + 'index.html?lang=ko&' + Q[1:])
        shot(pg, 'v168-11-lobby')
        pg.click('[data-act="kickoff"]'); pg.wait_for_timeout(2500)
        sp = pg.query_selector('[data-act="speed"][data-v="2"]')
        if sp:
            sp.click(); pg.wait_for_timeout(500)
        t0 = time.time(); frames = 0; done = False; result_txt = ''
        while time.time() - t0 < 240:
            st = pg.evaluate("()=>{try{const s=DS.Match.probe(); const r=DS.Match.report(); return {phase:s.phase, clock:s.clock, paused:!!s.paused, sc:(r.score||null)};}catch(e){return {err:String(e).slice(0,80)}}}")
            if frames < 6 and (time.time() - t0) > frames * 10 and not st.get('paused'):
                shot(pg, 'v168-12-match-%d' % frames); frames += 1
            if st.get('phase') == 'ended':
                done = True
                break
            mt = pg.evaluate("()=>{const m=document.getElementById('modal'); return (m&&m.className.indexOf('on')>=0)?m.innerText.replace(/\\s+/g,' ').slice(0,200):''}")
            if mt:
                if '경기 결과' in mt:
                    done = True
                    result_txt = mt
                    break
                close_modal(pg)
            ov = pg.evaluate("()=>{const m=document.getElementById('m-overlay'); return (m&&m.className.indexOf('on')>=0)?1:0}")
            if ov:
                for sel in ['#m-overlay [data-act="advstart"]', '#m-overlay [data-act="subclose"]', '#m-overlay [data-act="halftime2"]']:
                    el = pg.query_selector(sel)
                    if el and el.is_visible():
                        shot(pg, 'v168-13-halftime')
                        el.click(); pg.wait_for_timeout(1100); break
            pg.wait_for_timeout(800)
        ck(done, 'F1 90분 실제 진행 → 종료', 'clock %s' % st.get('clock'))
        pg.wait_for_timeout(1200)
        rt = result_txt or pg.evaluate("()=>{const m=document.getElementById('modal'); return (m&&m.className.indexOf('on')>=0)?m.innerText.replace(/\\s+/g,' ').slice(0,200):''}")
        ck('경기 결과' in rt, 'F2 결과서 표시', rt[:90])
        shot(pg, 'v168-14-result')
        close_modal(pg); pg.wait_for_timeout(900)
        close_sec(pg); pg.wait_for_timeout(500)
        h = hud(pg)
        ck('2/38R' in h or '2 /38R' in h, 'F3 라운드 진행(2/38R)', h[:90])
        close_sec(pg)
        pg.click('[data-act="tab"][data-tab="shop"]'); pg.wait_for_timeout(900)
        ck('이적 센터' in hud(pg), 'F4 상점/이적센터 진입', '')
        pg.click('[data-act="tab"][data-tab="squad"]'); pg.wait_for_timeout(900)
        ck('감독실' in hud(pg), 'F5 마이팀(감독실) 진입', '')
        shot(pg, 'v168-15-squad')
        ctx.close()

    # ── I. 지난 지시서 항목 점검(① 패스·광고·쿠폰·트로피·시상식·BGM) ──
    if want('spec') and BASE_SAVE:
        import urllib.request
        for f in ('assets/bgm/lobby.mp3', 'assets/bgm/match.mp3'):
            try:
                if LIVE:
                    r = urllib.request.urlopen(BASE + f, timeout=20); n = len(r.read()); ok = r.status == 200
                else:
                    n = os.path.getsize(os.path.join(REPO, f)); ok = n > 1000000
            except Exception as e:
                ok, n = False, str(e)[:60]
            ck(ok and n > 1000000, 'I1 MP3 BGM %s' % f, n)
        ctx, pg = new_ctx(br)
        pg.add_init_script(seed_js(seed_save(base_state(2))))
        url = BASE + 'index.html?lang=ko&admin=1&' + Q[1:]
        to_lobby(pg, url)
        # 상점 30일 패스(관리자 모드) — 다른 시트를 열기 전에 먼저
        ck(bool(pg.query_selector('[data-act="iap"]')), 'I4a 관리자 모드 상점 버튼', '')
        if pg.query_selector('[data-act="iap"]'):
            pg.click('[data-act="iap"]'); pg.wait_for_timeout(1200)
            tb = pg.query_selector('#m-iap [data-iap="tab"][data-tab="pass"]')
            if tb:
                tb.click(); pg.wait_for_timeout(900)
            sh = pg.evaluate("()=>{const a=document.getElementById('m-iap'); const m=document.getElementById('modal'); return ((a&&a.className.indexOf('on')>=0)?a.innerText:(m?m.innerText:'')).replace(/\\s+/g,' ');}")
            ck('30일 감독 패스' in sh and '3,900' in sh, 'I4 상점 30일 감독 패스 3,900원', sh[:140])
            shot(pg, 'v168-19-pass')
            for sel in ['#m-iap [data-iap="close"]', '#m-iap .iap-x', '#m-iap .x', '#modal [data-act="closemodal"]']:
                el = pg.query_selector(sel)
                if el and el.is_visible():
                    el.click(); pg.wait_for_timeout(500); break
            close_modal(pg); pg.wait_for_timeout(400)
        # 쿠폰 4종
        pg.click('[data-act="couponsheet"]'); pg.wait_for_timeout(900)
        cp = pg.evaluate("()=>{const m=document.getElementById('modal'); return m?m.innerText.replace(/\\s+/g,' '):''}")
        codes = [c for c in ('ELEVENOPEN', 'COACHSTYLE', 'MANGOCLUB', 'WELCOMEFAN') if c in cp]
        ck(len(codes) == 4, 'I2 쿠폰 4종 시트', codes)
        shot(pg, 'v168-17-coupon')
        close_modal(pg); pg.wait_for_timeout(500)
        # 광고 금화 600 · 하루 3회
        pg.click('[data-act="adsheet"]'); pg.wait_for_timeout(900)
        ad = pg.evaluate("()=>{const m=document.getElementById('modal'); return m?m.innerText.replace(/\\s+/g,' '):''}")
        ck('600' in ad and '3/3' in ad.replace(' ', ''), 'I3 광고 금화 600 · 하루 3회', ad[:120])
        shot(pg, 'v168-18-ad-600')
        close_modal(pg); pg.wait_for_timeout(500)
        # 트로피 캐비닛 6종 (클럽 → 명예의 전당)
        close_sec(pg)
        pg.click('[data-act="tab"][data-tab="club"]'); pg.wait_for_timeout(1000)
        if pg.query_selector('[data-hub="club:hof"]'):
            pg.click('[data-hub="club:hof"]'); pg.wait_for_timeout(1400)
        tr = pg.evaluate("()=>{const m=document.getElementById('modal'); return m?m.innerText.replace(/\\s+/g,' '):''}")
        ck('트로피 캐비닛' in tr and '6종 대회' in tr, 'I5 트로피 캐비닛 6종', tr[:100])
        for k in ('2부 리그 우승', '1부 리그 우승', 'FA컵 우승', '대륙 챔피언스', '클럽 월드컵', '국가대표 월드컵'):
            if k not in tr:
                print('   MISSING trophy:', k)
        shot(pg, 'v168-20-trophy')
        close_modal(pg); pg.wait_for_timeout(500)
        # 시상식 — 38R 시뮬 뒤 로비 [결산 보기] → 시즌 시상식
        close_modal(pg); pg.wait_for_timeout(400)
        pg.evaluate("""()=>{const g=DS.game; for(let i=0;i<40;i++){ if(!g.simRound()) break; } g.renderAll(); }""")
        pg.wait_for_timeout(1200)
        close_sec(pg)
        pg.click('[data-act="tab"][data-tab="home"]'); pg.wait_for_timeout(1200)
        close_sec(pg)
        ck('시즌 1 종료' in hud(pg), 'I6a 38R 종료 배너', hud(pg)[:90])
        btn = pg.query_selector('[data-act="seasonreview"]')
        if btn:
            btn.click(); pg.wait_for_timeout(1600)
        mt = pg.evaluate("()=>{const m=document.getElementById('modal'); return (m&&m.className.indexOf('on')>=0)?m.innerText.replace(/\\s+/g,' ').slice(0,200):''}")
        ck(('시상식' in mt) or ('결산' in mt), 'I6 시즌 시상식 모달', mt[:120])
        shot(pg, 'v168-21-ceremony')
        ctx.close()

    # ── G. 영어 브라우저 ───────────────────────────────────────────
    if want('i18n'):
        ctx, pg = new_ctx(br, lang='en')
        url = BASE + 'index.html?lang=en&' + Q[1:]
        pg.goto(url, wait_until='load'); pg.wait_for_timeout(2200)
        rot = pg.evaluate("()=>{const r=document.getElementById('rotate'); return r?r.innerText.replace(/\\s+/g,' '):''}")
        ck('가로로' in rot and 'rotate' not in rot.lower().replace('rotate the',''), 'G1 영어 브라우저에서도 회전 안내 한국어', rot[:60])
        pg.click('#title-start'); pg.wait_for_timeout(1800)
        if pg.query_selector('[data-act="fdcountry"][data-c="KR"]'):
            pg.click('[data-act="fdcountry"][data-c="KR"]'); pg.wait_for_timeout(1000)
        t = pg.evaluate("()=>{const e=document.getElementById('m-sec'); return e?e.innerText.replace(/\\s+/g,' '):''}")
        ck('My Club' in t or 'Club' in t, 'G2 구단 단계 영어 표기', t[:80])
        ctx.close()

    # ── H. 390×844 세로 ───────────────────────────────────────────
    if want('portrait'):
        ctx, pg = new_ctx(br, w=390, h=844)
        pg.goto(BASE + 'index.html?lang=ko&' + Q[1:], wait_until='load'); pg.wait_for_timeout(2200)
        rot = pg.evaluate("()=>{const r=document.getElementById('rotate'); const on=document.body.className.indexOf('rot')>=0; return {on:on, t:r?r.innerText.replace(/\\s+/g,' '):''};}")
        ck(rot['on'], 'H1 390×844 회전 안내 표시', rot['on'])
        ck('가로로' in rot['t'], 'H2 세로 안내 한국어', rot['t'][:60])
        shot(pg, 'v168-16-portrait')
        ctx.close()

    br.close()

print('')
bad = [r for r in RES if not r[1]]
print('RESULT: %d PASS / %d FAIL' % (len(RES) - len(bad), len(bad)))
if ERRS:
    print('ERRORS(%d): %s' % (len(ERRS), ERRS[:8]))
else:
    print('ERRORS: 0 (콘솔 오류 0)')
for n, ok, d in bad:
    print('  FAIL', n, d[:200])
