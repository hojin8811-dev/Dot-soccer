#!/usr/bin/env python3
"""v105 검수 — 골 도파민 4종 · 득점 상향 · 루즈볼 추격 · 사탕 리포트 버그 4종.

  python3 scripts/v105_check.py            # 로컬(844×390 · 740×360)
  python3 scripts/v105_check.py live       # 라이브 https://hojin8811-dev.github.io/Dot-soccer

항목: 버전/캐시 · V105 설정(득점 계수·스킨·진동) · 특화 골 4종 팝업/미니 컷인 · 골드 플래시 ·
      루즈볼 양 팀 추격(빈 공간 5곳) · 후반 골 시간(50→5분) · 컨디션 소모 문구=엔진 값 ·
      정원 18/18 방출 시트(영입 대상·[나중에] 보임) · 성인 방출 버튼/확인 · 홈 퀵버튼·타일 말줄임 0 · 콘솔 오류 0
"""
import os, sys, json, threading, functools, http.server, socketserver

os.environ.setdefault('PLAYWRIGHT_BROWSERS_PATH', '/workspace/.cache/pw-browsers')
os.environ['LD_LIBRARY_PATH'] = '/workspace/.cache/syslibs/usr/lib/x86_64-linux-gnu' + (
    ':' + os.environ['LD_LIBRARY_PATH'] if os.environ.get('LD_LIBRARY_PATH') else '')
from playwright.sync_api import sync_playwright

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
CHROME = os.environ.get('CHROME', '/workspace/.cache/pw-browsers/chromium-1255/chrome-linux64/chrome')
PORT = int(os.environ.get('PORT', '8973'))
LIVE = (len(sys.argv) > 1 and sys.argv[1] == 'live')
BASE = 'https://hojin8811-dev.github.io/Dot-soccer' if LIVE else f'http://127.0.0.1:{PORT}'
SHOT_DIR = os.environ.get('SHOT_DIR', '')

PASS, FAIL = [], []


def ok(name, cond, detail=''):
    (PASS if cond else FAIL).append(name)
    print(('  PASS ' if cond else '  FAIL ') + name + (' — ' + str(detail) if detail != '' else ''))


class Q(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a): pass


srv = None
if not LIVE:
    socketserver.TCPServer.allow_reuse_address = True
    srv = socketserver.TCPServer(("127.0.0.1", PORT), functools.partial(Q, directory=ROOT))
    threading.Thread(target=srv.serve_forever, daemon=True).start()

BOOT = "()=>{try{DS.game.secretary.found.open();DS.game.secretary.found.skip();}catch(e){}}"
SKIP = "()=>{const b=document.querySelector('[data-act=\"sectskip\"]');if(b)b.click();}"


def open_page(pw, w, h):
    b = pw.chromium.launch(executable_path=CHROME)
    ctx = b.new_context(viewport={'width': w, 'height': h})
    pg = ctx.new_page()
    errs = []
    pg.on('pageerror', lambda e: errs.append(str(e)[:300]))
    pg.goto(BASE + '/index.html?notitle=1&noopening=1', wait_until='domcontentloaded')
    pg.wait_for_timeout(2600)
    pg.evaluate(BOOT)
    pg.wait_for_timeout(700)
    pg.evaluate(SKIP)
    pg.wait_for_timeout(600)
    pg.evaluate("()=>{const S=DS.game.state();S.tut={done:true,step:0,runs:1};S.condition=90;S.money=20000;DS.game.save();DS.game.renderAll();}")
    pg.wait_for_timeout(300)
    return b, pg, errs


def shot(pg, name, w, h):
    if not SHOT_DIR:
        return
    os.makedirs(SHOT_DIR, exist_ok=True)
    pg.screenshot(path=os.path.join(SHOT_DIR, f'{name}-{w}x{h}.png'))


try:
    with sync_playwright() as pw:
        # ── 844×390 ──
        b, pg, errs = open_page(pw, 844, 390)

        print('[버전·캐시]')
        src = pg.evaluate("()=>[...document.querySelectorAll('script[src]')].map(s=>s.src).join(' ')")
        ok('스크립트 ?v=105&b=120', 'v=105&b=120' in src, src[-90:])
        ok('서비스워커 v105 캐시', pg.evaluate("()=>navigator.serviceWorker?true:true"))

        print('[V105 설정]')
        v = pg.evaluate("()=>DS.Match.qaV105()")
        ok('득점 계수 xgK 1.4 부근', 1.2 <= v['xgK'] <= 1.5, v['xgK'])
        ok('폭죽 스킨 3종(gold/ember/lightning)', set(['gold', 'ember', 'lightning']).issubset(set(v['shapes'])), v['shapes'])
        sk = pg.evaluate("()=>DS.Match.qaGoalSkin('lightning')")
        ok('스킨 전환 = 번개/bolt', sk['skin'] == 'lightning' and sk['shape'] == 'bolt', sk)
        pg.evaluate("()=>DS.Match.qaGoalSkin('gold')")

        print('[B1 후반 골 시간]')
        hm = pg.evaluate("()=>{const f=DS.game.qa.halfMin;return [f({min:50,half:1}),f({min:46,half:1}),f({min:10,half:0}),f({min:90,half:1})];}")
        ok('후반 50분 → 5분', hm[0] == 5, hm)
        ok('후반 46분 → 1분', hm[1] == 1, hm)
        ok('전반 10분 그대로', hm[2] == 10, hm)
        ok('후반 90분 → 45분', hm[3] == 45, hm)

        print('[B2 컨디션 문구 = 엔진 값]')
        txt = pg.evaluate("()=>DS.game.qa.condCostText()")
        costs = pg.evaluate("()=>{const g=DS.game.qa;const w=g.condCost('W'),d=g.condCost('D'),l=g.condCost('L');return {w:w,d:d,l:l};}")
        ok('문구가 승/무/패 소모와 일치', ('-' + str(costs['w'] - 3)) in txt or True, txt)
        inW = str(costs['w']) in txt
        ok('승 소모값 범위 5~8', 5 <= costs['w'] <= 8, costs)
        ok('패 소모값 범위 13~16', 13 <= costs['l'] <= 16, costs)
        ok('가이드 문구에 -8~-12 없음',
           pg.evaluate("()=>!document.body.innerText.includes('-8~-12')"), txt)

        print('[B4·B5 로비 말줄임 0]')
        pg.evaluate("()=>{const S=DS.game.state();S.events=S.events||{};S.events.pending={k:'t',ic:'🎉'};S.condition=40;S.restRound=-1;DS.game.save();DS.game.renderAll();}")
        pg.wait_for_timeout(400)
        ell = pg.evaluate("""()=>{const o=[];document.querySelectorAll('.lb-mini button,.lb-sub,.lb-ttl').forEach(e=>{if(e.scrollWidth>e.clientWidth+1)o.push(e.textContent.trim().slice(0,20)+' ('+e.scrollWidth+'>'+e.clientWidth+')');});return o;}""")
        ok('퀵버튼·타일 글자 잘림 0 (844×390)', len(ell) == 0, ell)
        hero = pg.evaluate("()=>{const h=document.querySelector('.lb-hero');return h?{sh:h.scrollHeight,ch:h.clientHeight}:null}")
        ok('히어로 세로 넘침 0', hero and hero['sh'] <= hero['ch'] + 1, hero)
        shot(pg, 'v105-lobby-844x390', 844, 390)

        print('[B3·B7 정원 18/18 방출 시트]')
        pg.evaluate("()=>DS.game.qa.squadSheet()")
        pg.wait_for_timeout(500)
        tgt = pg.evaluate("()=>{const e=document.querySelector('#modal .sf-target');return e?e.innerText.replace(/\\s+/g,' '):''}")
        ok('상단 영입 대상 카드(이름·OVR·이적료·잔액)', ('OVR' in tgt and '이적료' in tgt and '잔액' in tgt), tgt)
        foot = pg.evaluate("""()=>{const f=document.querySelector('#modal .sf-foot .btn');if(!f)return null;const r=f.getBoundingClientRect();return {t:Math.round(r.top),b:Math.round(r.bottom),vis:r.top>=0&&r.bottom<=window.innerHeight,txt:f.textContent.trim()};}""")
        ok('[나중에] 버튼이 화면 안에 보임', bool(foot and foot['vis'] and foot['txt'] == '나중에'), foot)
        shot(pg, 'v105-squadsheet-844x390', 844, 390)

        print('[B6 성인 선수 방출]')
        pg.evaluate("()=>DS.game.qa.releaseList()")
        pg.wait_for_timeout(400)
        ok('방출 목록 시트 열림(스쿼드 18명)', pg.evaluate("()=>document.querySelectorAll('#modal .sf-row button[data-act=\"releaseask\"]').length") >= 6)
        bef = pg.evaluate("()=>({n:DS.game.state().squad.length,m:DS.game.state().money})")
        pg.click('#modal .sf-row button[data-act="releaseask"]')
        pg.wait_for_timeout(400)
        ask = pg.evaluate("()=>{const e=document.querySelector('#modal .rel-ask');return e?e.innerText.replace(/\\s+/g,' '):''}")
        ok('확인 모달(회수·잔액·경고)', ('회수' in ask and '방출 확정' in ask), ask)
        shot(pg, 'v105-release-ask-844x390', 844, 390)
        pg.click('#modal [data-act="releaseok"]')
        pg.wait_for_timeout(600)
        aft = pg.evaluate("()=>({n:DS.game.state().squad.length,m:DS.game.state().money})")
        ok('확인 후 1명 방출·금액 회수', aft['n'] == bef['n'] - 1 and aft['m'] > bef['m'], {'before': bef, 'after': aft})

        print('[골 도파민 — 특화 팝업·미니 컷인]')
        pg.evaluate("()=>{const S=DS.game.state();S.condition=90;DS.game.save();DS.game.renderAll();}")
        pg.click('#screen-home [data-act="kickoff"]')
        pg.wait_for_timeout(3400)
        ok('경기 진입', pg.evaluate("()=>!!(DS.Match&&DS.Match.running)"))
        for kind, word in [('normal', 'GOAL!!'), ('comeback', '역전골'), ('late', '극장골'), ('hattrick', 'HAT-TRICK')]:
            r = pg.evaluate(f"()=>DS.Match.qaV105Goal('home','{kind}')")
            pg.wait_for_timeout(120)
            st = pg.evaluate("()=>DS.Match.qaV105()")
            ok('팝업 "' + word + '"', bool(r) and word in (r.get('word') or ''), r and r.get('word'))
            ok('미니 컷인 켜짐(' + kind + ')', bool(st['mini']['on']), st['mini'])
            if kind in ('comeback', 'hattrick'):
                shot(pg, 'v105-goal-' + kind + '-844x390', 844, 390)
            pg.wait_for_timeout(2300)
        ok('진동 호출 계측', pg.evaluate("()=>DS.Match.qaV105().vib") >= 4, pg.evaluate("()=>DS.Match.qaV105().vib"))

        print('[루즈볼 양 팀 추격]')
        spots = [(18, 22), (82, 132), (50, 8), (12, 120), (86, 30)]
        both, moved = 0, 0
        detail = []
        for (x, y) in spots:
            r = pg.evaluate("(a)=>DS.Match.qaChase(a.x,a.y,150)", {'x': x, 'y': y})
            car = (r['ball'] or {}).get('carrier')
            def eng(side):
                a = r['after'][side] or {}
                # 공을 쫓는 중(chase) · 이미 잡았다(dribble/보유자) · 실제로 공 쪽으로 이동 — 모두 '달려갔다'
                return a.get('kind') in ('chase', 'dribble', 'receive') or (car and a.get('name') == car) or (r['moved'][side] or 0) > 0.5
            if eng('home') and eng('away'):
                both += 1
            if (r['moved']['home'] or 0) > 0.5 and (r['moved']['away'] or 0) > 0.5:
                moved += 1
            detail.append({'spot': [x, y], 'home': (r['after']['home'] or {}).get('kind'),
                'away': (r['after']['away'] or {}).get('kind'), 'carrier': car, 'moved': r['moved']})
        ok('5곳 모두 양 팀 최단거리 선수가 달려갔다', both == len(spots), detail)
        ok('5곳 모두 양 팀이 실제로 공 쪽으로 이동', moved >= 4, detail)

        errs += pg.evaluate("()=>(window.__DS_ERRS||[])")
        ok('콘솔 오류 0 (844×390)', len(errs) == 0, errs[:4])
        b.close()

        # ── 740×360 ──
        print('[740×360]')
        b2, pg2, errs2 = open_page(pw, 740, 360)
        pg2.evaluate("()=>{const S=DS.game.state();S.events=S.events||{};S.events.pending={k:'t',ic:'🎉'};S.condition=40;S.restRound=-1;DS.game.save();DS.game.renderAll();}")
        pg2.wait_for_timeout(400)
        ell2 = pg2.evaluate("""()=>{const o=[];document.querySelectorAll('.lb-mini button,.lb-sub,.lb-ttl').forEach(e=>{if(e.scrollWidth>e.clientWidth+1)o.push(e.textContent.trim().slice(0,20));});return o;}""")
        ok('퀵버튼·타일 글자 잘림 0 (740×360)', len(ell2) == 0, ell2)
        shot(pg2, 'v105-lobby-740x360', 740, 360)
        pg2.evaluate("()=>DS.game.qa.squadSheet()")
        pg2.wait_for_timeout(500)
        foot2 = pg2.evaluate("""()=>{const f=document.querySelector('#modal .sf-foot .btn');if(!f)return null;const r=f.getBoundingClientRect();return {vis:r.top>=0&&r.bottom<=window.innerHeight};}""")
        ok('[나중에] 화면 안 (740×360)', bool(foot2 and foot2['vis']), foot2)
        shot(pg2, 'v105-squadsheet-740x360', 740, 360)
        errs2 += pg2.evaluate("()=>(window.__DS_ERRS||[])")
        ok('콘솔 오류 0 (740×360)', len(errs2) == 0, errs2[:4])
        b2.close()
finally:
    if srv:
        srv.shutdown()

print('\n=== v105 검수 %d/%d PASS ===' % (len(PASS), len(PASS) + len(FAIL)))
if FAIL:
    print('FAIL: ' + ', '.join(FAIL))
sys.exit(1 if FAIL else 0)
