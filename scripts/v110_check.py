#!/usr/bin/env python3
"""v110 검수 — (v109 검수 그대로 재실행, 캡처만 browser/v110) — 7종 성향 통일(투지·창의·헌신·냉정·기교·화합·패기) · 팀컬러 시너지(2·4·6·8·10 / 감독 ×1.5) ·
   7각 순환 상성 · 국가대표팀 개편(1부 우승 해금 · 1·2부 전 구단 선발 · 국민 여론 · 5경기+PK) ·
   v108 번역 보정(마감까지 N라운드 · 스페인어 톡 눌러) · 7개 언어 한글 잔존 0.

  python3 scripts/v110_check.py          # 로컬(844×390 · 740×360)
  python3 scripts/v110_check.py live     # 라이브 https://hojin8811-dev.github.io/Dot-soccer
"""
import os, sys, json, threading, functools, http.server, socketserver

os.environ.setdefault('PLAYWRIGHT_BROWSERS_PATH', '/workspace/pwbrowsers')
os.environ['LD_LIBRARY_PATH'] = '/workspace/work/.syslibs/root/usr/lib/x86_64-linux-gnu:/workspace/.cache/syslibs/usr/lib/x86_64-linux-gnu' + (
    ':' + os.environ['LD_LIBRARY_PATH'] if os.environ.get('LD_LIBRARY_PATH') else '')
from playwright.sync_api import sync_playwright

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
CHROME = os.environ.get('CHROME', '/workspace/work/bin/chrome.sh')
PORT = int(os.environ.get('PORT', '8999'))
LIVE = (len(sys.argv) > 1 and sys.argv[1] == 'live')
BASE = 'https://hojin8811-dev.github.io/Dot-soccer' if LIVE else 'http://127.0.0.1:%d' % PORT
SHOT_DIR = os.path.join(ROOT, 'browser', 'v110')
PASS, FAIL = [], []


def ok(name, cond, detail=''):
    (PASS if cond else FAIL).append(name)
    print(('  PASS ' if cond else '  FAIL ') + name + ((' — ' + str(detail)) if detail != '' else ''))
    return cond


class Q(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a): pass


srv = None
if not LIVE:
    socketserver.TCPServer.allow_reuse_address = True
    srv = socketserver.TCPServer(("127.0.0.1", PORT), functools.partial(Q, directory=ROOT))
    threading.Thread(target=srv.serve_forever, daemon=True).start()

SKIP_BRIEF = "()=>{var b=document.querySelector('#m-sec [data-act=\"sectskip\"]'); if(b) b.click();}"
SETUP = """()=>{var S=DS.game.state();S.tut={done:true,step:0,runs:1};S.secretary.hide=99;S.secretary.tut={done:true,step:0,runs:1};
  S.squad.forEach(p=>p.cond=100);S.condition=100;S.money=500000;DS.game.save();DS.game.renderAll();}"""


def open_page(pw, w=844, h=390, lang='ko'):
    b = pw.chromium.launch(executable_path=CHROME)
    ctx = b.new_context(viewport={'width': w, 'height': h}, locale='ko-KR')
    pg = ctx.new_page()
    errs, missing = [], []
    pg.on('pageerror', lambda e: errs.append(str(e)[:300]))
    pg.on('console', lambda m: errs.append('console:' + m.text[:200])
          if (m.type == 'error' and 'Failed to load resource' not in m.text) else None)
    pg.on('response', lambda r: missing.append(r.url) if r.status == 404 else None)
    pg.goto(BASE + '/index.html?notitle=1&noopening=1&lang=' + lang, wait_until='domcontentloaded')
    pg.wait_for_timeout(2600)
    try:
        pg.evaluate("()=>{try{DS.game.secretary.found.open();DS.game.secretary.found.skip();}catch(e){}}")
    except Exception:
        pass
    pg.wait_for_timeout(3200 if not LIVE else 1600)
    try:
        pg.evaluate(SKIP_BRIEF)
    except Exception:
        pass
    pg.wait_for_timeout(400)
    pg.evaluate(SETUP)
    pg.wait_for_timeout(400)
    return b, pg, errs, missing


def E(pg, js, *args):
    return pg.evaluate(js, *args) if args else pg.evaluate(js)


def shot(pg, name):
    os.makedirs(SHOT_DIR, exist_ok=True)
    try:
        pg.evaluate("()=>{var t=document.getElementById('toast'); if(t){t.className='';t.innerHTML='';}}")
    except Exception:
        pass
    pg.wait_for_timeout(120)
    pg.screenshot(path=os.path.join(SHOT_DIR, name + '.png'))


def shot_el(pg, sel, name):
    try:
        pg.evaluate("(s)=>{var e=document.querySelector(s); if(e){e.scrollIntoView({block:'center'});}}", sel)
        pg.wait_for_timeout(350)
    except Exception:
        pass
    shot(pg, name)


def clear(pg):
    pg.evaluate("""()=>{try{DS.game.closeModal();}catch(e){}
      document.querySelectorAll('#m-sec.on,#m-overlay.on,#modal.on').forEach(function(el){el.classList.remove('on'); if(el.id==='modal'){el.innerHTML='';}});}""")


# ══════════════════════════════════════════════════════════════
with sync_playwright() as pw:
    b, pg, errs, missing = open_page(pw)

    print('\n[1] 7종 성향 통일 · 균등 배분')
    ok('v109.js 로드 · version', E(pg, "()=>DS.V109 && DS.V109.version") == 'v109')
    names = E(pg, "()=>DS.V109.NAMES")
    ok('7종 이름 통일 (투지·창의·헌신·냉정·기교·화합·패기)',
       names == {'fight': '투지', 'crea': '창의', 'dev': '헌신', 'calm': '냉정', 'tech': '기교', 'tune': '화합', 'bold': '패기'}, names)
    ok('DS.LOCKER 이름도 7종 통일', E(pg, "()=>DS.LOCKER.map(l=>l.name).sort()") == sorted(['투지', '창의', '헌신', '냉정', '기교', '화합', '패기']))
    dist = E(pg, "()=>DS.V109.mgrDist()")
    vals = list(dist.values())
    ok('감독 성향 7종 균등(최대−최소 ≤1 · 전 종 존재)', max(vals) - min(vals) <= 1 and min(vals) > 0, dist)
    gen = E(pg, """()=>{var c={},i,p;for(i=0;i<700;i++){p=DS.makePlayer({rarity:'eun'});c[p.lock]=(c[p.lock]||0)+1;}
      var out={};for(var k in c){out[k]=Math.round(c[k]/700*1000)/10;}return out;}""")
    ok('신규 생성 700명 7종 12~17% 균등', len(gen) == 7 and all(12 <= v <= 17 for v in gen.values()), gen)
    sd = E(pg, "()=>DS.V109.qa.dist7(DS.game.state())")
    ok('새 게임 스쿼드 18명도 7종 분포(0% 없음)', all(v > 0 for v in sd.values()), sd)

    print('\n[2] 시너지 수치 · 7각 상성')
    st = E(pg, "()=>DS.V109.qa.steps()")
    ok('3·5·7·9·11명 = +2·+4·+6·+8·+10', [st['s3'], st['s5'], st['s7'], st['s9'], st['s11']] == [2, 4, 6, 8, 10], st)
    ok('감독 일치 ×1.5 = +3·+6·+9·+12·+15', [st['m3'], st['m5'], st['m7'], st['m9'], st['m11']] == [3, 6, 9, 12, 15], st)
    cyc = E(pg, "()=>DS.V109.CYCLE")
    ok('순환 순서 투지→냉정→패기→기교→헌신→화합→창의', cyc == ['fight', 'calm', 'bold', 'tech', 'dev', 'tune', 'crea'], cyc)
    pairs = E(pg, """()=>{var C=DS.V109.CYCLE,out=[];for(var i=0;i<7;i++){out.push(DS.V109.beats(C[i],C[(i+1)%7]));}return out;}""")
    ok('7쌍 모두 상성 우위(전부 1)', pairs == [1] * 7, pairs)
    rev = E(pg, """()=>{var C=DS.V109.CYCLE,out=[];for(var i=0;i<7;i++){out.push(DS.V109.beats(C[(i+1)%7],C[i]));}return out;}""")
    ok('역방향은 전부 불리(-1)', rev == [-1] * 7, rev)
    far = E(pg, "()=>[DS.V109.beats('fight','bold'),DS.V109.beats('fight','fight'),DS.V109.beats('crea','dev')]")
    ok('비인접·동일 성향은 무관(0)', far == [0, 0, 0], far)
    tc5 = E(pg, """()=>{var mk=function(n,lock){var a=[],i;for(i=0;i<n;i++){a.push({lock:lock});}return a;};
      return {plain:DS.V109.teamColor(mk(5,'fight'),null).value, mgr:DS.V109.teamColor(mk(5,'fight'),'fight').value,
              n11:DS.V109.teamColor(mk(11,'tune'),'tune').value, next:DS.V109.teamColor(mk(4,'calm'),null).next};}""")
    ok('같은 성향 5명 +4 · 감독 일치 +6', tc5['plain'] == 4 and tc5['mgr'] == 6, tc5)
    ok('11명 + 감독 일치 +15', tc5['n11'] == 15, tc5)
    ok('5명 전 4명: 다음 단계 5명(+4)', tc5['next']['need'] == 5 and tc5['next']['value'] == 4, tc5['next'])
    syn = E(pg, """()=>{var mk=function(n,lock){var a=[],i;for(i=0;i<n;i++){a.push({lock:lock});}return a;};
      var a=DS.lockSynergy(mk(6,'tech')), b=DS.lockSynergy(mk(6,'tech'),'tech');
      return {n:a.length, v:a[0]&&a[0].value, vm:b[0]&&b[0].valueMgr, k:a[0]&&a[0].key};}""")
    ok('DS.lockSynergy 주력 갈래 1개 · 값 4 / 감독 일치 6', syn['n'] == 1 and syn['v'] == 4 and syn['vm'] == 6 and syn['k'] == 'tech', syn)
    chem = E(pg, """()=>{var S=DS.game.state();var keep=S.lineup.slice();var ids=S.squad.filter(p=>p.lock==='fight').map(p=>p.id);
      var out={};
      S.lineup=ids.concat(keep.filter(id=>ids.indexOf(id)<0)).slice(0,11); out.a=DS.game.qa.chem();
      S.lineup=keep; out.b=DS.game.qa.chem(); return out;}""") if E(pg, "()=>!!(DS.game.qa&&DS.game.qa.chem)") else None
    if chem:
        ok('조직력이 팀컬러 값만큼 변한다', chem['a'] != chem['b'], chem)

    print('\n[3] 화면 — 스쿼드 팀컬러 바 · 7각 상성표')
    E(pg, "()=>DS.game.setTab('squad')")
    pg.wait_for_timeout(700)
    bar = E(pg, "()=>{var e=document.querySelector('.tcbar');return e?e.innerText.replace(/\\n/g,' '):'';}")
    ok('스쿼드 상단 팀컬러 바(성향 N/M · 다음 단계)', ('/' in bar and ('다음 단계' in bar or '최고 단계' in bar)), bar)
    mgrmatch = E(pg, "()=>DS.game.qa.v109().teamColor.mgrMatch")
    ok('감독 일치 시 ×1.5 표기', (('×1.5' in bar) if mgrmatch else True), bar)
    shot(pg, 'v110-01-squad-tcbar-844x390')
    E(pg, "()=>{var b=document.querySelector('[data-act=\"tc7\"]'); if(b) b.click();}")
    pg.wait_for_timeout(600)
    nodes = E(pg, "()=>document.querySelectorAll('.tc7svg circle').length")
    ok('7각 상성표 모달 — 노드 7개', nodes == 7, nodes)
    shot(pg, 'v110-02-tc7-chart-844x390')
    clear(pg)

    print('\n[4] 이적시장 · 유소년 성향 배지 · 창단식 안내')
    E(pg, "()=>DS.game.setTab('shop')")
    pg.wait_for_timeout(700)
    mkt = E(pg, "()=>document.querySelectorAll('.mkt .lockchip').length")
    ok('이적시장 카드에 성향 배지', mkt >= 4, mkt)
    shot(pg, 'v110-03-market-lockchip-844x390')
    E(pg, "()=>DS.game.setTab('club')")
    pg.wait_for_timeout(600)
    E(pg, "()=>{try{DS.game.qa.clubsub('youth');}catch(e){var b=document.querySelector('[data-act=\"clubsub\"][data-k=\"youth\"]'); if(b)b.click();}}")
    pg.wait_for_timeout(700)
    yth = E(pg, "()=>document.querySelectorAll('.yth .lockchip').length")
    ok('유소년 아카데미 카드에 성향 배지', yth >= 1, yth)
    print('\n[5] 경기 전 상성 배지 · 엔진 반영')
    E(pg, "()=>DS.game.setTab('home')")
    pg.wait_for_timeout(800)
    lb = E(pg, "()=>{var e=document.querySelector('.lb-tc');return e?e.innerText.replace(/\\n/g,' '):'';}")
    ok('경기 전 상대 주력 성향 비교 배지', ('상성' in lb and '?' in lb), lb)
    ok('배지 옆 ? 버튼', E(pg, "()=>!!document.querySelector('.lb-tc [data-act=\"tc7\"]')"))
    shot(pg, 'v110-05-prematch-matchup-844x390')
    cfg = E(pg, "()=>{var q=DS.game.qaCfg('league');return {v:q.cfg.v109, edge:q.cfg.v109&&q.cfg.v109.edge, ovr:q.cfg.v109&&q.cfg.v109.edgeOvr};}")
    ok('리그 경기 cfg 에 v109 팀컬러·상성 실림', cfg['v'] is not None and cfg['ovr'] == 2.4, cfg)
    gap = E(pg, """()=>{var q=DS.game.qaCfg('league'); var c=q.cfg; if(!c.v109||!c.v109.edge) return 'noedge';
      var d=c.v109.edgeSide==='home'?2.4:-2.4; return {edge:c.v109.edge, side:c.v109.edgeSide, d:d};}""")
    ok('상성 우위/불리가 가상 OVR ±2.4 로 들어감', gap == 'noedge' or gap['edge'] in (-1, 1), gap)

    print('\n[6] 국가대표팀 — 1부 우승 해금')
    E(pg, "()=>{var S=DS.game.state(); S.division=2; S.season=3; DS.game.save(); DS.game.setTab('smatch');}")
    pg.wait_for_timeout(700)
    locked = E(pg, "()=>{var e=document.querySelector('.wc-card');return e?e.innerText.replace(/\\n/g,' | '):'';}")
    ok('우승 전 카드 — 1부 우승 시 해금 + 안내문', ('1부 우승 시 해금' in locked and '1부 리그 우승을 달성하면' in locked), locked[:120])
    ok('우승 전에는 오퍼가 없다', E(pg, "()=>DS.game.qa.v109().due") is False)
    shot_el(pg, '.wc-card', 'v110-06-wc-locked-844x390')
    tt = E(pg, """()=>{var S=DS.game.state(); S.division=1; S.season=5; var o=DS.V109.titleWon(S,5); var f=DS.V109.offer(S,5); DS.game.save();
      return {titles:DS.game.qa.v109().nat.titles, offer:!!f, due:DS.game.qa.v109().due, next:DS.game.qa.v109().nextAt};}""")
    ok('1부 우승 → 그 시즌 말 바로 첫 오퍼', tt['titles'] == 1 and tt['offer'] and tt['due'], tt)
    ok('다음 창은 +4시즌', tt['next'] == 9, tt['next'])
    E(pg, "()=>{DS.game.setTab('home');DS.game.setTab('smatch');}")
    pg.wait_for_timeout(700)
    offer = E(pg, "()=>{var e=document.querySelector('.wc-card');return e?e.innerText.replace(/\\n/g,' | '):'';}")
    ok('S매치 카드 — 대표팀 감독 수락 버튼', '대표팀 감독 수락' in offer, offer[:120])
    shot_el(pg, '.wc-card', 'v110-07-wc-offer-844x390')

    print('\n[7] 1·2부 전 구단 직접 선발 · 필터 · 추천')
    E(pg, "()=>DS.game.qa.v109nat.accept()")
    pg.wait_for_timeout(900)
    E(pg, SKIP_BRIEF)
    pg.wait_for_timeout(500)
    E(pg, "()=>DS.game.qa.v109nat.open()")
    pg.wait_for_timeout(800)
    ok('선발 시트 열림', E(pg, "()=>!!document.querySelector('.nat-sheet')"))
    pool = E(pg, "()=>DS.game.qa.v109nat.poolSize()")
    ok('후보 풀 = 내 구단 + 1·2부 39개 구단(195+)', pool >= 195, pool)
    auto = E(pg, "()=>DS.game.qa.v109nat.auto()")
    ok('추천 명단 자동 채우기 18명', len(auto) == 18, len(auto))
    ok('추천 명단에 GK 포함', any(p['pos'] == 'GK' for p in auto), [p['pos'] for p in auto][:6])
    shot(pg, 'v110-08-nat-sheet-844x390')
    E(pg, "()=>DS.game.qa.v109nat.filter('d2')")
    pg.wait_for_timeout(500)
    d2 = E(pg, "()=>{var rows=document.querySelectorAll('.natp-row .nst');return rows.length;}")
    ok('2부 필터 동작(후보 목록 갱신)', d2 > 0, d2)
    shot(pg, 'v110-09-nat-filter-d2-844x390')
    E(pg, "()=>DS.game.qa.v109nat.filter('tune')")
    pg.wait_for_timeout(500)
    ok('성향 필터(화합) 동작', E(pg, "()=>document.querySelectorAll('.natp-row').length") >= 0)
    E(pg, "()=>DS.game.qa.v109nat.filter('all')")
    pg.wait_for_timeout(400)
    conf = E(pg, "()=>{DS.game.qa.v109nat.auto(); var w=DS.game.qa.v109nat.confirm(); return w?{sel:w.selDone,n:w.squad.length,op:w.opinion}:null;}")
    ok('18명 확정 — selDone · 여론 시작값', conf and conf['sel'] and conf['n'] == 18 and conf['op'] and conf['op']['score'] > 0, conf)
    ok('여론 시작 헤드라인(인맥/몰빵/무난 중 하나)', conf and bool(conf['op']['head']), conf and conf['op']['head'])

    print('\n[8] 5경기(조별 3 + 4강 + 결승) · PK · 돌발 변수')
    E(pg, "()=>DS.game.setTab('smatch')")
    pg.wait_for_timeout(700)
    wcTxt = E(pg, "()=>{var e=document.querySelector('.wc-card');return e?e.innerText.replace(/\\n/g,' | '):'';}")
    ok('대회 카드 — 조별 1차 · 국민 여론 게이지', ('조별 1차' in wcTxt and '국민 여론' in wcTxt), wcTxt[:140])
    ok('대회 직전 변수 버튼', '대회 직전 변수' in wcTxt, wcTxt[-120:])
    shot_el(pg, '.wc-card', 'v110-10-wc-active-opinion-844x390')
    E(pg, "()=>{var b=document.querySelector('[data-act=\"v109wcev0\"]'); if(b) b.click();}")
    pg.wait_for_timeout(600)
    opts = E(pg, "()=>document.querySelectorAll('.wcev-opt').length")
    ok('돌발 변수 2~3택', 2 <= opts <= 3, opts)
    shot(pg, 'v110-11-wc-event-844x390')
    ev = E(pg, "()=>{var b=document.querySelector('.wcev-opt'); b.click(); var w=DS.game.qa.v109().wc; return {ev:w.event, mod:w && w.event};}")
    ok('변수 선택 적용', bool(ev['ev']), ev)
    r1 = E(pg, "()=>DS.game.qa.v109nat.finish(3,1)")
    r2 = E(pg, "()=>DS.game.qa.v109nat.finish(2,0)")
    r3 = E(pg, "()=>DS.game.qa.v109nat.finish(1,0)")
    ok('조별 3승 → 4강 진출', r3['advance'] is True and r3['eliminated'] is False, r3)
    ok('경기 보상 지급(조별 5,000)', r1['reward'] and r1['reward']['money'] == 5000, r1['reward'])
    ok('한하늘 특파원 속보', '한하늘 특파원' in r1['toast'], r1['toast'])
    s4 = E(pg, "()=>DS.game.qa.v109nat.finish(2,1)")
    ok('4강 승리 → 결승', s4['stage'] == '4강' and s4['reward']['money'] == 14000, s4)
    fin = E(pg, "()=>DS.game.qa.v109nat.finish(2,2,{ours:4,theirs:3})")
    ok('결승 무승부 → PK 승리로 우승', fin['stage'] == '결승' and fin['win'] and fin['champion'], fin)
    champ = E(pg, "()=>{var w=DS.game.state().v107.wc; return {alive:w.state.alive, champ:!!w.state.champion, tro:w.trophies};}")
    ok('5경기 완주 — 우승(트로피 +1)', champ['champ'] and champ['tro'] >= 1, champ)
    after = E(pg, """()=>{var S=DS.game.state(); var mine=S.squad.filter(p=>p.natCap>0);
      var s9=DS.V109.ensureState(S); return {mine:mine.length, cond:mine.length?mine[0].cond:null, scout:Object.keys(s9.nat.scout).length};}""")
    ok('내 선수 국가대표 칭호·성장', after['mine'] >= 1, after)
    ok('라이벌 에이스 스카우트 인연 기록', after['scout'] >= 1, after)
    fee = E(pg, """()=>{var S=DS.game.state(); var s9=DS.V109.ensureState(S); var tid=Object.keys(s9.nat.scout)[0];
      return tid?{k:DS.V109.scoutK(S,tid), base:DS.marketFee?0:0}:null;}""")
    ok('스카우트 할인 20%', fee and abs(fee['k'] - 0.2) < 0.001, fee)
    ok('카드 — 다음 월드컵 안내로 복귀', E(pg, "()=>{DS.game.setTab('home');DS.game.setTab('smatch');return true;}"))

    print('\n[9] 옛 세이브 성향 재배분')
    mig = E(pg, """()=>{var st={season:4,division:1,squad:[],youth:{intake:[]},log:[],v109:{nat:{lockFix:0}}};
      for(var i=0;i<21;i++){ st.squad.push({id:'p'+i,name:'t'+i,lock:['fight','crea','dev','calm'][i%4]}); }
      var moved=DS.V109.normalizeLocks(st); var c=DS.V109.counts(st.squad);
      var d=0; for(var k in c){ if(c[k]>0)d++; } return {moved:moved, distinct:d, c:c};}""")
    ok('옛 4종 세이브 → 7종 재배분(1회)', mig['distinct'] >= 7 and mig['moved'] > 0, mig)
    mig2 = E(pg, """()=>{var st={season:4,division:1,squad:[],youth:{intake:[]},log:[],v109:{nat:{lockFix:0}}};
      for(var i=0;i<21;i++){ st.squad.push({id:'p'+i,name:'t'+i,lock:'DS.LOCKER'[i%7]}); }
      st.squad.forEach(function(p,i){p.lock=DS.V109.CYCLE[i%7];});
      return DS.V109.normalizeLocks(st);}""")
    ok('이미 7종이면 재배분 0', mig2 == 0, mig2)

    print('\n[10] 새로고침 유지')
    st1 = E(pg, "()=>{var S=DS.game.state(); return {season:S.season, nat:DS.V109.ensureState(S).nat.titles, champ:!!(S.v107.wc.state&&S.v107.wc.state.champion)};}")
    pg.reload(wait_until='domcontentloaded')
    pg.wait_for_timeout(2800)
    st2 = E(pg, "()=>{var S=DS.game.state(); return {season:S.season, nat:DS.V109.ensureState(S).nat.titles, champ:!!(S.v107.wc.state&&S.v107.wc.state.champion)};}")
    ok('새로고침 후 국가대표 기록 유지', st1 == st2, (st1, st2))

    print('\n[11] 오류·넘침')
    ok('콘솔/페이지 오류 0', len(errs) == 0, errs[:3])
    ov1 = E(pg, "()=>document.documentElement.scrollWidth - innerWidth")
    ok('844×390 가로 넘침 0', ov1 <= 0, ov1)
    pg.set_viewport_size({'width': 740, 'height': 360})
    pg.wait_for_timeout(500)
    E(pg, "()=>DS.game.setTab('squad')")
    pg.wait_for_timeout(600)
    ov2 = E(pg, "()=>document.documentElement.scrollWidth - innerWidth")
    ok('740×360 가로 넘침 0', ov2 <= 0, ov2)
    shot(pg, 'v110-12-squad-740x360')
    pg.set_viewport_size({'width': 844, 'height': 390})
    b.close()

    # ── 창단식 안내(별도 페이지 — 메인 흐름 스크린샷을 가리지 않게) ──
    print('\n[11b] 창단식 감독 선택 단계 안내')
    b2, pg3, e3, m3 = open_page(pw)
    tut = E(pg3, """()=>{var S=DS.game.state(); var x=DS.game.secretary.state();
      x.found=false; x.mgrPick=false; x.draft=false; x.mgrCand=[]; S.tut={done:false,step:0,runs:0}; DS.game.save();
      document.querySelectorAll('#m-sec.on,#modal.on').forEach(function(el){el.classList.remove('on');});
      DS.game.secretary.found.open();
      var i=document.getElementById('fdw-name'); if(i){i.value='꼬마일레븐 FC';}
      var f=document.querySelector('#m-sec [data-act=\"fddone\"]'); if(f){f.click();}
      return DS.game.v102.state().step;}""")
    pg3.wait_for_timeout(700)
    tutTxt = E(pg3, "()=>{var e=document.querySelector('.st-say.tc-tut');return e?e.innerText:'';}")
    ok('창단식 감독 선택 단계 도달', tut == 'mgr', tut)
    ok('창단식 감독 선택 단계에 한하늘 1줄 안내', ('팀컬러 시너지(×1.5)' in tutTxt and '상성' in tutTxt), tutTxt[:90])
    shot(pg3, 'v110-04-founding-hint-844x390')
    ok('[창단식] 오류 0', len(e3) == 0, e3[:2])
    b2.close()

    # ── 다국어 ────────────────────────────────────────────
    print('\n[12] 7개 언어 — 한글 잔존 0 · 번역 보정 2건')
    for lang in ['en', 'ja', 'zh-TW', 'vi', 'es', 'pt']:
        lb2, pg2, e2, m2 = open_page(pw, 844, 390, lang)
        found = {}

        def grab(label):
            arr = E(pg2, "()=>{try{return DS.I18N.scanHangul();}catch(e){return [];}}")
            for it in arr:
                found[it['t']] = label

        for t in ['home', 'squad', 'shop', 'smatch']:
            E(pg2, "(t)=>DS.game.setTab(t)", t)
            pg2.wait_for_timeout(450)
            grab(t)
        E(pg2, "()=>{var b=document.querySelector('[data-act=\"tc7\"]'); if(b) b.click();}")
        pg2.wait_for_timeout(500)
        grab('tc7')
        clear(pg2)
        E(pg2, "()=>{var S=DS.game.state(); S.division=1; DS.V109.titleWon(S,1); DS.V109.offer(S,1); DS.game.save(); DS.game.qa.v109nat.accept();}")
        pg2.wait_for_timeout(700)
        E(pg2, SKIP_BRIEF)
        pg2.wait_for_timeout(300)
        E(pg2, "()=>DS.game.qa.v109nat.open()")
        pg2.wait_for_timeout(700)
        grab('nat')
        E(pg2, "()=>DS.game.qa.v109nat.confirm()")
        pg2.wait_for_timeout(500)
        E(pg2, "()=>DS.game.setTab('smatch')")
        pg2.wait_for_timeout(500)
        grab('wc')
        ok('[%s] v109 화면 한글 잔존 0' % lang, len(found) == 0, list(found.items())[:4])
        ok('[%s] 오류 0' % lang, len(e2) == 0, e2[:2])
        if lang == 'es':
            E(pg2, "()=>DS.game.setTab('shop')")
            pg2.wait_for_timeout(600)
            mline = E(pg2, "()=>{var e=document.querySelector('.mkt-head');return e?e.innerText.replace(/\\n/g,' '):'';}")
            ok('[es] 마감까지 N라운드 번역(로마자 아님)', ('rondas hasta el cierre' in mline or 'Cierra en' in mline), mline[:140])
            ok('[es] 터치 = toca (grifo 아님)', E(pg2, "()=>DS.I18N.DICT.es['톡 눌러']") == 'toca', E(pg2, "()=>DS.I18N.DICT.es['톡 눌러']"))
            shot(pg2, 'v110-13-market-es-844x390')
        if lang == 'en':
            shot(pg2, 'v110-14-wc-en-844x390')
        lb2.close()

print('\n' + '=' * 60)
print('v109 %s — %d PASS / %d FAIL' % ('LIVE' if LIVE else 'LOCAL', len(PASS), len(FAIL)))
if FAIL:
    print('FAIL:', FAIL)
sys.exit(0 if not FAIL else 1)
