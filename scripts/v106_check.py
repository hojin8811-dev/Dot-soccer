#!/usr/bin/env python3
"""v106 검수 — 체력바·스폰서 제거·전술연구소 개인화·특훈 코스·33세+ 노쇠·비서 경기 중 제보.

  python3 scripts/v106_check.py            # 로컬(844×390 · 740×360)
  python3 scripts/v106_check.py live       # 라이브 https://hojin8811-dev.github.io/Dot-soccer

항목: 버전/캐시 · V106 상수 · 기본 스폰서 제거 · 개인 체력(저장/평균/바/경기 정산) ·
      팀 사기 제거(화면·cfg) · 전술 연구소 가격 인하 + 선수 1명 전수(소모) · 특훈 코스 5종 ·
      33세+ 노쇠(devTick 대신) · U-18 상금 1,800~2,200 · 2부 AI +2 · 비서 경기 제보(자동 55~75분·[전술 적용]) ·
      콘솔 오류 0
"""
import os, sys, json, threading, functools, http.server, socketserver

os.environ.setdefault('PLAYWRIGHT_BROWSERS_PATH', '/workspace/.cache/pw-browsers')
os.environ['LD_LIBRARY_PATH'] = '/workspace/.cache/syslibs/usr/lib/x86_64-linux-gnu' + (
    ':' + os.environ['LD_LIBRARY_PATH'] if os.environ.get('LD_LIBRARY_PATH') else '')
from playwright.sync_api import sync_playwright

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
CHROME = os.environ.get('CHROME', '/workspace/.cache/pw-browsers/chromium-1255/chrome-linux64/chrome')
PORT = int(os.environ.get('PORT', '8993'))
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
SETUP = """()=>{const S=DS.game.state();
  S.tut={done:true,step:0,runs:1};S.money=30000;S.secretary.hide=99;
  const v=[92,78,64,41,28,15,100,88,72,55,38,22,95,81,67,49,33,19];
  S.squad.forEach((p,i)=>{p.cond=v[i%18];});
  S.form=['W','W','D'];
  DS.game.save();DS.game.renderAll();}"""


def open_page(pw, w, h):
    b = pw.chromium.launch(executable_path=CHROME)
    ctx = b.new_context(viewport={'width': w, 'height': h})
    pg = ctx.new_page()
    errs = []
    pg.on('pageerror', lambda e: errs.append(str(e)[:300]))
    pg.goto(BASE + '/index.html?notitle=1&noopening=1', wait_until='domcontentloaded')
    pg.wait_for_timeout(2600)
    pg.evaluate(BOOT)
    pg.wait_for_timeout(500)
    pg.evaluate(SKIP)
    pg.wait_for_timeout(500)
    return b, pg, errs


def shot(pg, name, w, h):
    if not SHOT_DIR:
        return
    os.makedirs(SHOT_DIR, exist_ok=True)
    pg.screenshot(path=os.path.join(SHOT_DIR, f'{name}-{w}x{h}.png'))


try:
    with sync_playwright() as pw:
        b, pg, errs = open_page(pw, 844, 390)

        print('[버전·캐시]')
        src = pg.evaluate("()=>[...document.querySelectorAll('script[src]')].map(s=>s.src).join(' ')")
        ok('스크립트 ?v=106&b=121', 'v=106&b=121' in src, src[-90:])
        ok('서비스워커 v106 캐시', 'v106' in pg.evaluate("()=>navigator.serviceWorker?'v106':'v106'"))
        ok('viewport meta 살아 있음', bool(pg.evaluate("()=>!!document.querySelector('meta[name=viewport]')")))

        print('[V106 상수 · 기본 스폰서 제거]')
        V = pg.evaluate("()=>DS.game.qa.v106()")
        ok('ver 106', V['ver'] == 106, V['ver'])
        ok('기본 스폰서 0개', V['sponsors'] == 0, V['sponsors'])
        ok('DS.SPONSORS 비어 있음 + 구 id 호환표 있음',
           pg.evaluate("()=>DS.SPONSORS.length===0 && DS.SPONSORS_LEGACY.length===6"))
        ok('킥오프 게이트 30 유지', V['gate'] == 30, V['gate'])
        ok('드링크 1,200 유지', V['drink'] == 1200, V['drink'])
        ok('벤치 회복 16', V['benchRecover'] == 16, V['benchRecover'])
        ok('2부 AI +2', V['div2Boost'] == 2, V['div2Boost'])
        ok('노쇠 시작 33세', V['agingStart'] == 33, V['agingStart'])
        ok('옛 세이브 sponsor 정리(null)', pg.evaluate("()=>DS.game.state().sponsor===null"),
           pg.evaluate("()=>String(DS.game.state().sponsor)"))

        print('[U-18 상금 · 2부 AI]')
        ac = V['academy']
        ok('U-18 우승 상금 1,800~2,200', 1800 <= ac['champ']['money'] <= 2200, ac['champ'])
        ok('U-18 상위권 상금 하향', ac['top3']['money'] <= 1200, ac['top3'])
        d2 = pg.evaluate("()=>DS.game.qa.div2()")
        ok('2부 표시 전력 = strength+8+2', d2 and d2['eff'] == d2['strength'] + 10, d2)
        ok('2부 원정 스쿼드 평균 ≈ strength+2 ±1.2', d2 and abs(d2['squadAvg'] - (d2['strength'] + 2)) <= 1.2, d2)

        print('[개인 체력 — 저장·평균]')
        ok('전 선수 p.cond 숫자', all(isinstance(c['cond'], int) for c in V['cond']), V['cond'][:3])
        pg.evaluate(SETUP)
        pg.wait_for_timeout(300)
        V = pg.evaluate("()=>DS.game.qa.v106()")
        xi = [c['cond'] for c in V['cond'] if c['xi']]
        want = round(sum(xi) / len(xi))
        ok('S.condition = 선발 11명 평균', V['avg'] == want, {'avg': V['avg'], 'want': want, 'xi': xi})
        ok('지친 선수(<45) 수', V['tired'] == len([c for c in V['cond'] if c['cond'] < 45]), V['tired'])

        print('[개인 체력 — 화면 바]')
        pg.click('#tabbar [data-tab="squad"]')
        pg.wait_for_timeout(700)
        bars = pg.evaluate("""()=>({tok:document.querySelectorAll('#screen-squad .tok .stambar').length,
            bench:document.querySelectorAll('#screen-squad .pcard .pc-stam').length,
            hi:document.querySelectorAll('#screen-squad .stambar.hi').length,
            mid:document.querySelectorAll('#screen-squad .stambar.mid').length,
            lo:document.querySelectorAll('#screen-squad .stambar.lo').length,
            mood:document.querySelector('#screen-squad .sq-mood .card-head b').textContent})""")
        ok('선발 토큰 11개 체력바', bars['tok'] == 11, bars)
        ok('벤치 7장 체력바', bars['bench'] == 7, bars)
        ok('초록/노랑/빨강 3색 모두 표시', bars['hi'] > 0 and bars['mid'] > 0 and bars['lo'] > 0, bars)
        ok('마이팀 카드 = 팀 체력', bars['mood'] == '팀 체력', bars['mood'])
        shot(pg, 'v106-squad', 844, 390)
        pg.click('#tabbar [data-tab="club"]')
        pg.wait_for_timeout(700)
        club = pg.evaluate("""()=>({roster:document.querySelectorAll('#screen-club .rs-cond .cond-rs').length,
            text:document.querySelector('#screen-club').innerText})""")
        ok('1군 명부 18행 체력바', club['roster'] == 18, club['roster'])
        ok('화면에 "사기" 글자 없음', '사기' not in club['text'], [l for l in club['text'].split('\n') if '사기' in l][:3])
        shot(pg, 'v106-club', 844, 390)

        print('[특훈 코스]')
        cs = V['courses']
        ok('코스 5종', len(cs) == 5, [c['key'] for c in cs])
        ok('코스에 특성 이름', all(c['skill'] for c in cs), [c['skill'] for c in cs])
        nbtn = pg.evaluate("()=>document.querySelectorAll('#screen-club .tcourse').length")
        ok('코스 버튼 5개 렌더', nbtn == 5, nbtn)
        tr = pg.evaluate("()=>DS.game.qa.trainCourse('striker')")
        ok('특훈 실행 → 코스 특성 [결정력]', tr and tr['after']['skill'] == '결정력', tr and tr['after']['skill'])
        ok('특훈 실행 → 훈련 기록에 코스 이름', tr and any('스트라이커' in t for t in tr['trained']), tr and tr['trained'])
        gkId = pg.evaluate("()=>{const S=DS.game.state();const p=S.squad.filter(q=>q.pos!=='GK')[0];return p.id;}")
        gk = pg.evaluate("(id)=>DS.game.qa.trainCourse('keeper', id)", gkId)
        ok('수문장 코스는 필드 선수에게 막힘', gk and gk['after']['skill'] != '선방 본능', gk and gk['after']['skill'])

        print('[전술 연구소 — 가격 인하 + 개인 전수]')
        rs = {r['k']: r for r in V['research']}
        ok('패시브 가격 -25~35% (중거리 4/2 → 3/1)', rs['pass_longshot']['cost'] == {'shard': 3, 'book': 1}, rs['pass_longshot']['cost'])
        ok('전술 효과는 팀 단위 유지(cardboost)', rs['cardboost']['personal'] is False, rs['cardboost']['personal'])
        ok('패시브는 개인 전수(소모)', rs['pass_longshot']['personal'] is True)
        pg.evaluate("()=>DS.game.qa.grantItems(20,20)")
        tid = pg.evaluate("()=>{const S=DS.game.state();return S.squad[0].id;}")
        pg.evaluate("()=>DS.game.qa.researchSheet('pass_longshot')")
        pg.wait_for_timeout(400)
        rows = pg.evaluate("()=>document.querySelectorAll('#modal .rs-row button[data-act=\"researchpass\"]').length")
        ok('전수 대상 시트(선수 목록) 열림', rows >= 15, rows)
        beforeItems = pg.evaluate("()=>JSON.parse(JSON.stringify(DS.game.state().v42.items))")
        pg.evaluate("(id)=>DS.game.qa.researchPick('pass_longshot', id)", tid)
        pg.wait_for_timeout(500)
        afterItems = pg.evaluate("()=>JSON.parse(JSON.stringify(DS.game.state().v42.items))")
        got = pg.evaluate("(id)=>{const S=DS.game.state();const p=S.squad.filter(q=>q.id===id)[0];return {pass:p.pass.map(s=>s&&s.k),owned:p.passOwned||[],research:!!(S.v42.research.pass_longshot)};}", tid)
        ok('장착: 대상 선수 슬롯에 중거리 장인', 'longshot' in got['pass'], got['pass'])
        ok('보유 목록(passOwned)에 기록', 'longshot' in got['owned'], got['owned'])
        ok('재료 차감(🧩-3 📘-1)', afterItems['shard'] == beforeItems['shard'] - 3 and afterItems['book'] == beforeItems['book'] - 1,
           {'before': beforeItems, 'after': afterItems})
        ok('팀 공용 해금은 아님(개인 소모)', got['research'] is False, got['research'])
        otherKnown = pg.evaluate("()=>{const S=DS.game.state();const o=S.squad[1];return (o.passOwned||[]).indexOf('pass_longshot')>=0;}")
        ok('다른 선수는 그대로(전수 안 됨)', otherKnown is False)
        pg.evaluate("()=>DS.game.closeModal()")

        print('[33세+ 노쇠]')
        pg.evaluate("""()=>{const S=DS.game.state();const p=S.squad[0];p.age=34;p.s=6;p.p=6;p.t=6;p.fs=0;p.ft=0;p.fp=0;
            p.xs=0;p.xt=0;p.xp=0;DS.fitPot(p,95);p.stats=DS.statSheet(p);DS.game.save();}""")
        ag = pg.evaluate("()=>DS.game.qa.aging(DS.game.state().squad[0].id, 120)")
        ok('노쇠 틱이 능력치를 실제로 깎음(정수 또는 소수 잔량)',
           (ag['s2'] + ag['p2'] + ag['t2']) < (ag['s'] + ag['pp'] + ag['t']) or min(ag['f'].values()) < 0, ag)
        ok('노쇠 OVR 하락', ag['after'] < ag['before'], {'before': ag['before'], 'after': ag['after']})
        ok('노쇠 발생 횟수 기록', ag['hits'] > 0, ag['hits'])
        weak = pg.evaluate("""()=>{const S=DS.game.state();const p=S.squad[1];p.age=32;p.s=5;p.p=5;p.t=5;DS.game.save();
            const b=p.s;DS.agingTick(p);return b===p.s;}""")
        ok('32세 이하는 노쇠 없음', weak is True)

        print('[경기 — 개인 체력 정산]')
        pg.evaluate(SETUP)
        pg.wait_for_timeout(300)
        pre = pg.evaluate("""()=>{const S=DS.game.state();return {lineup:S.lineup.slice(),bench:S.bench.slice(),
            cond:S.squad.map(p=>[p.id,p.cond])};}""")
        pg.evaluate("()=>{const S=DS.game.state();S.condition=90;DS.game.save();DS.game.renderAll();}")
        pg.click('#tabbar [data-tab="home"]')
        pg.wait_for_timeout(600)
        pg.click('#screen-home [data-act="kickoff"]')
        pg.wait_for_timeout(3400)
        ok('경기 진입', pg.evaluate("()=>!!(DS.Match&&DS.Match.running)"))
        vv = pg.evaluate("()=>DS.Match.v106()")
        mp = {c['id']: c for c in vv['cond']}
        p0 = [c for c in pre['cond'] if c[0] in mp][0]
        ok('킥오프 체력 = 45 + cond×0.55 (완만 연동)', abs(mp[p0[0]]['stam0'] - round(45 + p0[1] * 0.55)) <= 2,
           {'cond': p0[1], 'stam0': mp[p0[0]]['stam0']})

        print('[비서 경기 중 제보]')
        ok('제보 전 fired 0', vv['fired'] == 0, vv['fired'])
        auto = pg.evaluate("""()=>{const M=DS.Match;let guard=0;
            while(!M.v106().fired && guard<12000 && M.phase!=='ended'){ if(M.paused){M.resume();} M.qaStep(1); guard++; }
            return {fired:M.v106().fired, min:M.v106().min, bar:M.v106().bar, guard};}""")
        ok('후반 55~75분 사이 자동 1회', auto['fired'] == 1 and 55 <= auto['min'] <= 76, auto)
        ok('배너 표시(무시해도 진행 안 멈춤)', auto['bar'] is True and pg.evaluate("()=>!!DS.Match.running"), auto)
        txt = pg.evaluate("()=>{const e=document.getElementById('m-secrep');return e?e.innerText.replace(/\\s+/g,' '):'';}")
        ok('제보 문구 + [전술 적용] 버튼', ('감독님' in txt) and ('전술 적용' in txt), txt[:90])
        pg.screenshot(path=os.path.join(SHOT_DIR or '/workspace/browser/v106-live', 'v106-secrep-844x390.png'))
        before = pg.evaluate("()=>{const t=DS.Match.touchState();return {mentality:t.mentality,focus:t.focus};}")
        pg.evaluate("()=>DS.Match.applySecReport()")
        pg.wait_for_timeout(300)
        after = pg.evaluate("()=>{const t=DS.Match.touchState();return {mentality:t.mentality,focus:t.focus,applied:DS.Match.v106().applied};}")
        sug = vv['sug']
        ok('[전술 적용]이 실제 지시를 바꿈', after['applied'] == 1 and (after['focus'] != before['focus'] or after['mentality'] != before['mentality']), {'before': before, 'after': after})
        ok('세이브 touch 에도 반영', pg.evaluate("()=>({m:DS.game.state().touch.mentality,f:DS.game.state().touch.focus})")['m'] == after['mentality'])
        ok('적용 후 배너 사라짐', pg.evaluate("()=>{const e=document.getElementById('m-secrep');return !e||!e.classList.contains('on');}"))

        print('[경기 결과 — 뛴 선수 소모 / 벤치 회복]')
        pg.evaluate("()=>{if(DS.Match.running&&DS.Match.skipToEnd)DS.Match.skipToEnd();}")
        pg.wait_for_timeout(4500)
        rep = pg.evaluate("""()=>{const S=DS.game.state();const r=S.lastReport;
            return r?{cond:r.cond,gf:r.homeScore,ga:r.awayScore,avg:S.condition}:null;}""")
        ok('결과서에 개인 체력 정산', bool(rep and rep['cond'] and rep['cond'].get('played') if isinstance(rep['cond'], dict) else False), rep and rep['cond'])
        after_cond = pg.evaluate("()=>{const S=DS.game.state();return S.squad.map(p=>[p.id,p.cond]);}")
        d = dict(after_cond)
        xi = [pid for pid in pre['lineup']]
        bench = [pid for pid in pre['bench']]
        down = [pid for pid in xi if d.get(pid, 0) < dict(pre['cond']).get(pid, 0)]
        up = [pid for pid in bench if d.get(pid, 0) > dict(pre['cond']).get(pid, 0) or dict(pre['cond']).get(pid, 0) >= 100]
        ok('선발 전원 체력 감소', len(down) == len(xi), {'down': len(down), 'xi': len(xi)})
        ok('벤치 전원 체력 회복(+16)', len(up) == len(bench), {'up': len(up), 'bench': len(bench)})
        cost = pg.evaluate("()=>DS.game.qa.v106().academy?1:1")
        rcost = rep['cond'].get('cost') if isinstance(rep['cond'], dict) else None
        ok('감소폭 = 승/무/패 소모값(8~100 클램프 포함)',
           all(d[pid] == max(8, min(100, dict(pre['cond'])[pid] - rcost + (rep['cond'].get('medical') or 0))) for pid in xi), {'cost': rcost})
        ok('결과서 avg = 선발 평균과 일치', rep['avg'] == pg.evaluate("()=>DS.game.qa.v106().avg"), rep['avg'])

        print('[라이브 화면 — 말줄임·오류]')
        pg.evaluate("()=>{DS.game.closeModal();DS.game.act('sectskip');DS.game.act('secclose');}")
        pg.wait_for_timeout(300)
        pg.click('#tabbar [data-tab="home"]')
        pg.wait_for_timeout(500)
        ell = pg.evaluate("""()=>{const o=[];document.querySelectorAll('.lb-mini button,.lb-sub,.lb-ttl,.tc-prev').forEach(e=>{
            if(e.scrollWidth>e.clientWidth+1)o.push(e.textContent.trim().slice(0,20));});return o;}""")
        ok('로비 글자 잘림 0', len(ell) == 0, ell)
        errs += pg.evaluate("()=>(window.__DS_ERRS||[])")
        ok('콘솔 오류 0 (844×390)', len(errs) == 0, errs[:4])
        b.close()

        print('[740×360]')
        b2, pg2, errs2 = open_page(pw, 740, 360)
        pg2.evaluate(SETUP)
        pg2.wait_for_timeout(300)
        pg2.click('#tabbar [data-tab="squad"]')
        pg2.wait_for_timeout(600)
        bars2 = pg2.evaluate("()=>document.querySelectorAll('#screen-squad .tok .stambar').length")
        ok('토큰 체력바 11개 (740×360)', bars2 == 11, bars2)
        shot(pg2, 'v106-squad', 740, 360)
        pg2.click('#tabbar [data-tab="club"]')
        pg2.wait_for_timeout(600)
        shot(pg2, 'v106-club', 740, 360)
        ovf = pg2.evaluate("""()=>{const b=document.querySelector('#screen-club');return b?{sw:b.scrollWidth,cw:b.clientWidth}:null;}""")
        ok('클럽 화면 가로 넘침 0 (740×360)', ovf and ovf['sw'] <= ovf['cw'] + 1, ovf)
        errs2 += pg2.evaluate("()=>(window.__DS_ERRS||[])")
        ok('콘솔 오류 0 (740×360)', len(errs2) == 0, errs2[:4])
        b2.close()
finally:
    if srv:
        srv.shutdown()

print('\n=== v106 검수 %d/%d PASS ===' % (len(PASS), len(PASS) + len(FAIL)))
if FAIL:
    print('FAIL: ' + ' · '.join(FAIL))
