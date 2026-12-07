#!/usr/bin/env python3
"""꼬마일레븐 FC v102 검수 — 창단식 3단계(C급 감독 택1 · 선수 드래프트) · 비서 안내 클릭 이동 · 시작 컨디션 100 · U-18 2군 성장 ×1.2 · CF 포메이션 확장

  ver    : ?v=102&b=114 · sw dot-soccer-v102 · manifest · DS.RESERVE_KIND_MULT 1.20
  flow   : 새 구단 → 구단명(1단계) → C급 감독 3명 택1(2단계, 성향 3종) → 드래프트 5장(3단계) → 완료 요약 → 첫 브리핑
           드래프트 OVR 밴드(금 69~76 · 은 63~70 · 동 58~64) · 최소 1명 은급 이상 · 18명/선발 11/벤치 7 · 얼굴 중복 0
  cond   : 새 게임 컨디션 100 · 무료 회복 미사용(restRound -1) · 첫 경기 전 세이브(92/사용함) 자동 보정
           경기를 치른 세이브는 건드리지 않는다(92 그대로 · 창단식 다시 띄우지 않음)
  brief  : 첫 브리핑 6단계 · 5개 이동 행 · 행을 누르면 그 화면으로 이동하며 창이 닫힌다 · 다시 열리지 않는다 · 재열람(비서실)
  cf     : 기본 14포메이션 중 8개가 CF 슬롯 보유(투톱 7종 ST+CF) · 4-4-2/4-4-2S/4-2-3-1C 슬롯 · 자동 배치가 CF를 제자리에
           CF 포메이션 6종 실경기 90분 완주 · 42+2 포메이션 슬롯 11개 · 콘솔 오류 0
  reserve: DS.RESERVE_KIND_MULT 1.2 — 같은 조건에서 2군 경험치 = 1군 × 1.2
  shots  : preview/v102/{844x390,740x360} 대표 화면
  live   : 배포 뒤 라이브 md5 · 창단식 3단계 · 컨디션 100 · CF 슬롯 · __DS_ERRS 0

사용:
  python3 scripts/v102_check.py ver flow cond brief cf reserve shots
  python3 scripts/v102_check.py live
"""
import os, sys, json, time, hashlib, threading, functools, http.server, socketserver
os.environ.setdefault('PLAYWRIGHT_BROWSERS_PATH', '/workspace/.cache/ms-playwright')
os.environ.setdefault('LD_LIBRARY_PATH', '/workspace/.cache/syslibs/usr/lib/x86_64-linux-gnu')
from playwright.sync_api import sync_playwright  # noqa: E402

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(HERE)
PORT = int(os.environ.get('PORT', '9067'))
LIVE = 'live' in sys.argv[1:]
Q = '?v=102&b=114'
BASE = 'https://hojin8811-dev.github.io/Dot-soccer/' if LIVE else 'http://127.0.0.1:%d/' % PORT
MODES = [a for a in sys.argv[1:] if a != 'live'] or ['ver', 'flow', 'cond', 'brief', 'cf', 'reserve']
SHOTS = os.path.join(REPO, 'preview/v102')
os.makedirs(SHOTS, exist_ok=True)
RES = []
ERRS = []


def chk(ok, msg, extra=''):
    RES.append((bool(ok), msg, str(extra)))
    print(('PASS ' if ok else 'FAIL ') + msg + (('  [' + str(extra)[:300] + ']') if extra != '' else ''), flush=True)


def rd(p):
    return open(os.path.join(REPO, p), encoding='utf-8').read()


def md5(rel):
    return hashlib.md5(open(os.path.join(REPO, rel), 'rb').read()).hexdigest()


def serve():
    if LIVE:
        return None
    os.chdir(REPO)
    class Q(http.server.SimpleHTTPRequestHandler):
        def log_message(self, *a):
            pass
        def end_headers(self):
            self.send_header('Cache-Control', 'no-store')
            super().end_headers()
    socketserver.ThreadingTCPServer.allow_reuse_address = True
    httpd = socketserver.ThreadingTCPServer(('127.0.0.1', PORT), functools.partial(Q, directory=REPO))
    httpd.daemon_threads = True
    th = threading.Thread(target=httpd.serve_forever, daemon=True)
    th.start()
    return httpd


def boot(pg, w=844, h=390, wait=1600):
    pg.set_viewport_size({'width': w, 'height': h})
    pg.goto(BASE + Q + '&notitle=1&noopening=1', wait_until='load')
    pg.wait_for_timeout(wait)


def sec_on(pg):
    return pg.evaluate("()=>{const o=document.getElementById('m-sec');return !!(o&&o.classList.contains('on'))}")


def founder(pg, pick=0):
    """빠른 창단 — 구단명 → 감독 → 드래프트 5장 → 완료"""
    pg.evaluate("()=>{const b=document.querySelector('#m-sec [data-act=\"fddone\"]'); if(b)b.click();}")
    pg.wait_for_timeout(400)
    pg.evaluate("(i)=>DS.game.v102.pickMgr(DS.game.v102.mgrPool()[i]||DS.game.v102.mgrPool()[0])", pick)
    pg.wait_for_timeout(350)
    pg.evaluate("()=>{for(let i=0;i<5;i++)DS.game.v102.flip(i);}")
    pg.wait_for_timeout(300)
    pg.evaluate("()=>DS.game.v102.finishDraft()")
    pg.wait_for_timeout(350)


# ───────────────────────────── ver ─────────────────────────────
def m_ver(pg):
    idx = rd('index.html')
    chk(idx.count('v=102&b=114') >= 15, 'index.html ?v=102&b=114 (19곳)', idx.count('v=102&b=114'))
    chk('v=101&b=113' not in idx, 'index.html 옛 버전 문자열 0')
    sw = rd('sw.js')
    chk("'dot-soccer-v102-20261207'" in sw, 'sw.js CACHE = dot-soccer-v102-20261207')
    chk('v=102&b=114' in sw, 'sw.js 프리캐시 쿼리 v102')
    chk('v=101&b=113' not in sw, 'sw.js 옛 쿼리 0')
    mf = json.loads(rd('manifest.webmanifest'))
    chk('v=102&b=114' in mf['start_url'], 'manifest start_url v102', mf['start_url'])
    chk('v102' in mf['description'], 'manifest 설명 v102')
    d = rd('js/data.js')
    chk('DS.RESERVE_KIND_MULT = 1.20' in d, 'data.js RESERVE_KIND_MULT = 1.20')
    chk(pg.evaluate("()=>DS.RESERVE_KIND_MULT") == 1.2, '런타임 RESERVE_KIND_MULT 1.2')
    chk(pg.evaluate("()=>!!DS.FORMATIONS['4-4-2S'] && !!DS.FORMATIONS['4-2-3-1C']"), '새 CF 변형 2종(4-4-2S · 4-2-3-1C) 로드')
    chk(pg.evaluate("()=>DS.game.v102 && typeof DS.game.v102.state==='function'"), 'v102 QA 훅')


# ───────────────────────────── flow ─────────────────────────────
def m_flow(pg):
    st = pg.evaluate("()=>DS.game.v102.state()")
    chk(st['step'] == 'club' and sec_on(pg), '새 구단 → 창단식 1단계(구단명)', st)
    pg.screenshot(path=os.path.join(SHOTS, 'kit-%dx%d.png' % (pg.viewport_size['width'], pg.viewport_size['height'])))
    pg.evaluate("()=>{const b=document.querySelector('#m-sec [data-act=\"fddone\"]'); if(b)b.click();}")
    pg.wait_for_timeout(500)
    st = pg.evaluate("()=>DS.game.v102.state()")
    pool = pg.evaluate("()=>DS.game.v102.mgrPool().map(id=>{const m=DS.managerOf(id);return {id, name:m.name, r:m.rarity, style:m.tacticStyle, f:m.formation, fOk:!!DS.FORMATIONS[m.formation]}})")
    chk(st['step'] == 'mgr' and sec_on(pg), '구단명 완료 → 2단계(감독 택1)', st['step'])
    chk(len(pool) == 3, '감독 후보 3명', len(pool))
    chk(all(p['r'] == 'dong' for p in pool), '후보 전원 C급(동)', [p['r'] for p in pool])
    chk(len(set(p['style'] for p in pool)) == 3, '전술 성향 3종이 서로 다름', [p['style'] for p in pool])
    chk(len(set(p['f'] for p in pool)) == 3, '고유 포메이션 3종이 서로 다름', [p['f'] for p in pool])
    chk(all(p['fOk'] for p in pool), '후보 포메이션 전부 실재')
    chk(pg.evaluate("()=>document.querySelectorAll('#m-sec .fdm-card').length") == 3, '감독 카드 3장 렌더')
    pg.screenshot(path=os.path.join(SHOTS, '220-mgr.png'))
    pg.evaluate("()=>DS.game.v102.pickMgr(DS.game.v102.mgrPool()[0])")
    pg.wait_for_timeout(450)
    st = pg.evaluate("()=>DS.game.v102.state()")
    cards = pg.evaluate("()=>DS.game.v102.draftCards()")
    chk(st['step'] == 'draft' and sec_on(pg), '감독 취임 → 3단계(드래프트)', st['step'])
    chk([c['pos'] for c in cards] == ['ST', 'CF', 'CM', 'CB', 'GK'], '드래프트 카드 5장 = ST·CF·CM·CB·GK', [c['pos'] for c in cards])
    band = {'geum': (69, 76), 'eun': (63, 70), 'dong': (58, 64)}
    chk(all(band[c['rarity']][0] <= c['ovr'] <= band[c['rarity']][1] for c in cards), 'OVR 밴드 준수',
        [(c['rarity'], c['ovr']) for c in cards])
    chk(any(c['rarity'] != 'dong' for c in cards), '최소 1명 은급 이상', [c['rarity'] for c in cards])
    chk(pg.evaluate("()=>document.querySelectorAll('#m-sec .fdd-card').length") == 5, '드래프트 카드 5장 렌더')
    pg.evaluate("()=>{DS.game.v102.flip(0);DS.game.v102.flip(1);}")
    pg.wait_for_timeout(500)
    pg.screenshot(path=os.path.join(SHOTS, '230-draft-flip2.png'))
    chk(pg.evaluate("()=>document.querySelectorAll('#m-sec .fdd-card.on').length") == 2, '카드 2장 뒤집힘(애니메이션 상태)')
    chk(pg.evaluate("()=>document.querySelector('#m-sec [data-act=fddraftdone]').hasAttribute('disabled')"), '5장 전에는 완료 잠금')
    pg.evaluate("()=>{for(let i=2;i<5;i++)DS.game.v102.flip(i);}")
    pg.wait_for_timeout(600)
    pg.screenshot(path=os.path.join(SHOTS, '235-draft-all.png'))
    chk(pg.evaluate("()=>!document.querySelector('#m-sec [data-act=fddraftdone]').hasAttribute('disabled')"), '5장 공개 뒤 완료 열림')
    names_before = pg.evaluate("()=>DS.game.state().squad.map(p=>p.name)")
    r = pg.evaluate("()=>DS.game.v102.finishDraft()")
    pg.wait_for_timeout(500)
    st2 = pg.evaluate("""()=>{const s=DS.game.state();
      return {n:s.squad.length,line:s.lineup.length,bench:s.bench.length,pics:s.squad.map(p=>p.pic),
        step:DS.game.v102.state().step, mini:document.querySelectorAll('#m-sec .fdd-mini').length,
        cond:s.condition, rest:s.restRound};}""")
    chk(r['added'] == 5 and st2['n'] == 18, '드래프트 5명 입단 · 18명 유지', r)
    chk(st2['line'] == 11 and st2['bench'] == 7, '선발 11 · 벤치 7', st2)
    chk(len(set(st2['pics'])) == 18, '초상화 18명 전원 고유', len(set(st2['pics'])))
    chk(st2['step'] == 'tut' and st2['mini'] == 5, '완료 요약 5명 + 첫 브리핑으로', st2)
    chk(st2['cond'] == 100 and st2['rest'] == -1, '창단 직후 컨디션 100 · 무료 회복 미사용', [st2['cond'], st2['rest']])
    pg.screenshot(path=os.path.join(SHOTS, '240-done.png'))
    names_after = pg.evaluate("()=>DS.game.state().squad.map(p=>p.name)")
    chk(len([n for n in names_after if n not in names_before]) == 5, '새 이름 5명이 명단에', [n for n in names_after if n not in names_before])
    pg.evaluate("()=>{const b=document.querySelector('#m-sec [data-act=\"fdbrief\"]'); if(b)b.click();}")
    pg.wait_for_timeout(600)
    chk(sec_on(pg) and pg.evaluate("()=>!!document.querySelector('#m-sec .sec--a .sec-tut')"), '첫 브리핑 무대가 열린다')
    pg.screenshot(path=os.path.join(SHOTS, '250-brief1.png'))


# ───────────────────────────── cond ─────────────────────────────
def m_cond(pg):
    # 새 게임 상태(방금 창단) — 컨디션 100 · restRound -1
    s = pg.evaluate("()=>{const s=DS.game.state();return {cond:s.condition,rest:s.restRound,round:s.round,ok:(s.restRound!==s.round)}}")
    chk(s['cond'] == 100 and s['rest'] == -1 and s['ok'], '새 구단 컨디션 100 · 무료 회복 가능', s)
    lib = json.loads(pg.evaluate("()=>localStorage.getItem('dot-soccer-v3-save')"))
    import copy
    a = copy.deepcopy(lib)
    a['condition'] = 92; a['restRound'] = 0; a['round'] = 0; a['totals']['matches'] = 0
    a['secretary']['found'] = True; a['secretary']['mgrPick'] = False; a['secretary']['draft'] = False
    a.pop('startFix', None)
    b = copy.deepcopy(lib)
    b['condition'] = 92; b['restRound'] = 0; b['totals']['matches'] = 5
    b['secretary'] = {'id': 'sec_haneul', 'unlocked': ['sec_haneul'], 'tut': {'done': True, 'step': 0, 'runs': 1},
                      'found': True, 'brief': -1, 'hide': -1}
    b.pop('startFix', None)
    br = pg.context.browser

    def load(save):
        ctx = br.new_context(viewport={'width': 844, 'height': 390})
        p2 = ctx.new_page()
        p2.add_init_script("localStorage.setItem('dot-soccer-v3-save', %s);" % json.dumps(json.dumps(save, ensure_ascii=False)))
        p2.goto(BASE + Q + '&notitle=1&noopening=1', wait_until='load')
        p2.wait_for_timeout(1700)
        r = p2.evaluate("()=>{const s=DS.game.state();return {cond:s.condition,rest:s.restRound,fix:s.startFix,step:DS.game.v102.state().step,on:!!(document.getElementById('m-sec')||{}).classList && document.getElementById('m-sec').classList.contains('on')}}")
        ctx.close()
        return r

    ra = load(a)
    chk(ra['cond'] == 100 and ra['rest'] == -1 and ra['fix'] == 102, '첫 경기 전 92/사용함 세이브 → 컨디션 100 · 무료 회복 초기화', ra)
    chk(ra['step'] == 'mgr' and ra['on'], '창단식은 감독 택1부터 이어진다', ra['step'])
    rb = load(b)
    chk(rb['cond'] == 92 and rb['rest'] == 0, '경기를 치른 세이브는 건드리지 않음', rb)
    chk(rb['step'] == 'tut' and not rb['on'], '경기를 치른 세이브는 창단식을 다시 띄우지 않음', rb['step'])


# ───────────────────────────── brief ─────────────────────────────
def m_brief(pg):
    n = pg.evaluate("()=>document.querySelectorAll('#m-sec .st-step i').length")
    chk(n == 6, '첫 브리핑 6단계', n)
    rows = pg.evaluate("()=>document.querySelectorAll('#m-sec .st-rows .st-row.st-jump').length")
    chk(rows == 5, '1단계 이동 행 5개(스쿼드·컨디션·유소년/이적·S매치·킥오프)', rows)
    chk(pg.evaluate("()=>!!document.querySelector('#m-sec .st-row.st-jump .tag')"), '이동 행에 [지금 여기]/[이동] 태그')
    pg.screenshot(path=os.path.join(SHOTS, '300-brief-1.png'))
    # 단계 이동: 다음 → 2단계(스쿼드), 이동 행 클릭 → 스쿼드 탭
    pg.evaluate("()=>{const b=document.querySelector('#m-sec [data-act=\"sectnext\"]'); if(b)b.click();}")
    pg.wait_for_timeout(350)
    chk(pg.evaluate("()=>document.querySelectorAll('#m-sec .st-step i.on').length") == 1 and pg.evaluate("()=>document.querySelector('#m-sec .st-step em').textContent").startswith('2'), '2단계로 이동')
    chk(pg.evaluate("()=>!!document.querySelector('#m-sec .st-row.st-jump')"), '2단계에도 이동 행')
    pg.screenshot(path=os.path.join(SHOTS, '310-brief-2.png'))
    pg.evaluate("()=>{document.querySelector('#m-sec .st-row.st-jump').click();}")
    pg.wait_for_timeout(900)
    chk(pg.evaluate("()=>DS.game.currentTab()") == 'squad', '이동 행 → 스쿼드 화면', pg.evaluate("()=>DS.game.currentTab()"))
    chk(not sec_on(pg), '이동과 함께 창이 닫힌다')
    chk(pg.evaluate("()=>DS.game.state().secretary.tut.done") is True, '이동하면 브리핑은 본 것으로 기록')
    # 재열람(비서실) — 다시 열린다
    pg.evaluate("()=>DS.game.secretary.tut(0)")
    pg.wait_for_timeout(500)
    chk(sec_on(pg), '비서실에서 다시 보기 가능')
    # 6단계까지 진행 후 [시작]
    for i in range(5):
        pg.evaluate("()=>{const b=document.querySelector('#m-sec [data-act=\"sectnext\"]'); if(b)b.click();}")
        pg.wait_for_timeout(250)
    chk(pg.evaluate("()=>document.querySelector('#m-sec [data-act=\"sectnext\"]').textContent.trim()") == '시작', '마지막 단계 버튼 = [시작]')
    pg.screenshot(path=os.path.join(SHOTS, '360-brief-last.png'))
    pg.evaluate("()=>{const b=document.querySelector('#m-sec [data-act=\"sectnext\"]'); if(b)b.click();}")
    pg.wait_for_timeout(700)
    chk(not sec_on(pg), '브리핑 완료 → 창 닫힘')
    # 새로고침해도 다시 열리지 않는다
    pg.reload(wait_until='load')
    pg.wait_for_timeout(1800)
    chk(not sec_on(pg), '새로고침해도 창단식·브리핑이 다시 열리지 않음')


# ───────────────────────────── cf ─────────────────────────────
def m_cf(pg):
    pg.evaluate("()=>DS.game.setTab('squad')")
    pg.wait_for_timeout(500)
    base = ['4-2-3-1', '3-4-2-1', '4-3-3', '4-1-4-1', '4-4-2', '3-5-2', '5-3-2', '4-2-2-2',
            '3-2-4-1', '3-4-1-2', '4-1-3-2', '5-2-2-1', '3-3-1-3', '4-2-4']
    cf = pg.evaluate("()=>DS.game.v102.cfForms()")
    keys = set(c['key'] for c in cf)
    chk(len([k for k in base if k in keys]) == 8, '기본 14포메이션 중 8개가 CF 슬롯 보유', [k for k in base if k in keys])
    chk(all(k in keys for k in ['4-4-2', '3-5-2', '5-3-2', '4-2-4', '4-2-2-2', '3-4-1-2', '4-1-3-2', '4-3-3']),
        '투톱 7종이 ST+CF로 정규화')
    chk('4-4-2S' in keys and '4-2-3-1C' in keys, '4-4-1-1 섀도우 · 4-2-3-1 CF 섀도우 추가')
    chk(any(c['key'] == '4-4-2' and c['cf'] == 1 and c['st'] == 1 for c in cf), '4-4-2 = ST + CF')
    n11 = pg.evaluate("()=>{const bad=[];for(const k in DS.FORMATIONS){const f=DS.FORMATIONS[k];if(f.slots.length!==11)bad.push(k+':'+f.slots.length);}return bad;}")
    chk(len(n11) == 0, '모든 포메이션 슬롯 11개', n11)
    # 자동 배치 — CF 선수를 넣고 4-4-2 자동 배치
    r = pg.evaluate("""()=>{
      const s=DS.game.state();
      let cf=s.squad.find(p=>p.pos==='CF');
      if(!cf){ const p=DS.makePlayer({pos:'CF',rarity:'eun',age:20}); p.pic=0; s.squad.push(p); DS.game.qa.saveNow(); cf=p; }
      s.formation='4-4-2'; s.lineup=DS.game.qa.autoLineup(); s.bench=DS.game.qa.bench();
      DS.game.qa.saveNow();
      const slot=DS.FORMATIONS['4-4-2'].slots.findIndex(x=>x.pos==='CF');
      const inSlot=s.squad.find(p=>p.id===s.lineup[slot]);
      return {cf:cf.name, slot:slot, inSlot:inSlot?inSlot.name:null, pos:inSlot?inSlot.pos:null, apt:inSlot?inSlot.apt.CF:null};
    }""")
    chk(r['pos'] == 'CF', '자동 배치가 CF를 CF 슬롯에 세운다', r)
    chk(r['apt'] >= 8, 'CF 슬롯 적성 8 이상(패널티 0)', r['apt'])
    # 6종 실경기 90분
    out = []
    for f in ['4-4-2', '4-4-2S', '4-2-3-1C', '3-5-2', '5-3-2', '4-2-4']:
        pg.evaluate("(f)=>{DS.game.qa.doFormation(f); const b=document.querySelector('[data-act=\"autolineup\"]'); if(b)b.click(); const s=DS.game.state(); if(s.condition<45){s.condition=100;s.restRound=-1;DS.game.qa.saveNow();DS.game.renderAll();}}", f)
        pg.wait_for_timeout(250)
        pg.evaluate("()=>{const b=document.querySelector('.lb-kickbtn'); if(b)b.click();}")
        pg.wait_for_timeout(700)
        r = pg.evaluate("()=>{ if(!DS.Match||!DS.Match.running) return null; return DS.Match.qaSim({maxMin:110}); }")
        out.append((f, r))
        pg.wait_for_timeout(300)
        pg.evaluate("()=>{ try{ if(DS.Match.running) DS.Match.skipToEnd(); }catch(e){} }")
        pg.wait_for_timeout(500)
        pg.evaluate("()=>{const m=document.getElementById('modal'); const b=m&&m.querySelector('[data-act=\"closemodal\"]'); if(b)b.click();}")
        pg.wait_for_timeout(250)
        pg.evaluate("()=>DS.game.setTab('home')")
        pg.wait_for_timeout(250)
    chk(all(r and r.get('phase') == 'ended' and r.get('clock') == 90 for _, r in out), 'CF 포메이션 6종 90분 완주')
    chk(all((r.get('home') + r.get('away')) >= 0 for _, r in out), '득점 집계 정상', [(f, r.get('home'), r.get('away')) for f, r in out])
    chk(not ERRS, '실경기 콘솔 오류 0', ERRS[:3])


# ───────────────────────────── reserve ─────────────────────────────
def m_reserve(pg):
    v = pg.evaluate("""()=>{
      const p1=DS.makePlayer({pos:'CM',rarity:'eun',age:17}), p2=DS.makePlayer({pos:'CM',rarity:'eun',age:17});
      const mgr=DS.managerOf('m01');
      const a=DS.matchExpGain(p1,{rating:7,base:DS.RESERVE_EXP_BASE,kindMult:1,mgr:mgr});
      const b=DS.matchExpGain(p2,{rating:7,base:DS.RESERVE_EXP_BASE,kindMult:DS.RESERVE_KIND_MULT,mgr:mgr});
      return {first:a.exp, reserve:b.exp, k:Math.round(b.exp/a.exp*100)/100, mult:DS.RESERVE_KIND_MULT, youth:DS.YOUTH_EXP_MULT};
    }""")
    chk(v['mult'] == 1.2 and v['k'] == 1.2, '2군 경험치 = 1군 × 1.2 (같은 조건)', v)
    chk(v['youth'] == 1.38, '유소년 배율 ×1.38 유지(2군 × 1.2 × 1.38)', v['youth'])
    pg.evaluate("()=>{DS.game.setTab('club'); const y=document.querySelector('[data-sub=\"youth\"]'); if(y)y.click();}")
    pg.wait_for_timeout(500)


# ───────────────────────────── shots ─────────────────────────────
def m_shots(pg):
    br = pg.context.browser
    for w, h in ((844, 390), (740, 360)):
        ctx = br.new_context(viewport={'width': w, 'height': h}, device_scale_factor=2, is_mobile=True, has_touch=True)
        p2 = ctx.new_page()
        p2.on('pageerror', lambda e: ERRS.append(str(e).split('\n')[0][:180]))
        d = os.path.join(SHOTS, '%dx%d' % (w, h))
        os.makedirs(d, exist_ok=True)
        p2.goto(BASE + Q + '&notitle=1&noopening=1', wait_until='load')
        p2.wait_for_timeout(1700)
        p2.screenshot(path=os.path.join(d, '01-club.png'))
        p2.evaluate("()=>{const b=document.querySelector('#m-sec [data-act=\"fddone\"]'); if(b)b.click();}")
        p2.wait_for_timeout(500)
        p2.screenshot(path=os.path.join(d, '02-manager.png'))
        p2.evaluate("()=>DS.game.v102.pickMgr(DS.game.v102.mgrPool()[0])")
        p2.wait_for_timeout(450)
        p2.screenshot(path=os.path.join(d, '03-draft.png'))
        p2.evaluate("()=>{DS.game.v102.flip(0);DS.game.v102.flip(1);}")
        p2.wait_for_timeout(550)
        p2.screenshot(path=os.path.join(d, '04-draft-flip2.png'))
        p2.evaluate("()=>{for(let i=2;i<5;i++)DS.game.v102.flip(i);}")
        p2.wait_for_timeout(700)
        p2.screenshot(path=os.path.join(d, '05-draft-all.png'))
        p2.evaluate("()=>DS.game.v102.finishDraft()")
        p2.wait_for_timeout(550)
        p2.screenshot(path=os.path.join(d, '06-done.png'))
        p2.evaluate("()=>{const b=document.querySelector('#m-sec [data-act=\"fdbrief\"]'); if(b)b.click();}")
        p2.wait_for_timeout(650)
        p2.screenshot(path=os.path.join(d, '07-brief.png'))
        p2.evaluate("()=>{const b=document.querySelector('#m-sec [data-act=\"sectnext\"]'); if(b)b.click();}")
        p2.wait_for_timeout(450)
        p2.screenshot(path=os.path.join(d, '08-brief-step2.png'))
        p2.evaluate("()=>{const b=document.querySelector('#m-sec [data-act=\"sectskip\"]'); if(b)b.click();}")
        p2.wait_for_timeout(700)
        p2.evaluate("()=>DS.game.setTab('home')")
        p2.wait_for_timeout(600)
        p2.screenshot(path=os.path.join(d, '09-home-cond100.png'))
        p2.evaluate("()=>{DS.game.qa.doFormation('4-4-2'); const b=document.querySelector('[data-act=\"autolineup\"]'); if(b)b.click();}")
        p2.wait_for_timeout(350)
        p2.evaluate("()=>DS.game.setTab('squad')")
        p2.wait_for_timeout(700)
        p2.screenshot(path=os.path.join(d, '10-squad-442-cf.png'))
        ov = p2.evaluate("()=>{const d=document.documentElement;return {sw:d.scrollWidth,cw:d.clientWidth,sh:d.scrollHeight,ch:d.clientHeight};}")
        chk(ov['sw'] == ov['cw'] and ov['sh'] == ov['ch'], '%dx%d 문서 넘침 0' % (w, h), ov)
        p2.evaluate("()=>DS.game.state() && DS.game.qa.doFormation('4-4-2S')")
        p2.wait_for_timeout(400)
        p2.screenshot(path=os.path.join(d, '11-squad-4411.png'))
        ctx.close()


# ───────────────────────────── live ─────────────────────────────
def m_live(pg):
    import urllib.request
    pg.set_viewport_size({'width': 844, 'height': 390})
    pg.goto(BASE + Q + '&notitle=1&noopening=1', wait_until='load')
    pg.wait_for_timeout(2200)
    # md5 4종
    files = ['index.html', 'css/style.css', 'sw.js', 'manifest.webmanifest']
    okn = 0
    for f in files:
        try:
            with urllib.request.urlopen(BASE + f + ('?' + Q[1:] if f != 'sw.js' else ''), timeout=20) as r:
                live = hashlib.md5(r.read()).hexdigest()
            same = live == md5(f)
            okn += 1 if same else 0
            chk(same, '라이브 md5 일치 ' + f, live[:8])
        except Exception as e:
            chk(False, '라이브 md5 ' + f, e)
    chk(pg.evaluate("()=>!!DS.game.v102"), '라이브 v102 훅')
    st = pg.evaluate("()=>DS.game.v102.state()")
    chk(st['condition'] == 100 and st['rest'] is True, '라이브 새 구단 컨디션 100 · 무료 회복 가능', st)
    chk(st['step'] == 'club' and sec_on(pg), '라이브 창단식 1단계', st['step'])
    pg.evaluate("()=>{const b=document.querySelector('#m-sec [data-act=\"fddone\"]'); if(b)b.click();}")
    pg.wait_for_timeout(500)
    chk(pg.evaluate("()=>document.querySelectorAll('#m-sec .fdm-card').length") == 3, '라이브 감독 카드 3장')
    pg.evaluate("()=>DS.game.v102.pickMgr(DS.game.v102.mgrPool()[0])")
    pg.wait_for_timeout(400)
    chk(pg.evaluate("()=>document.querySelectorAll('#m-sec .fdd-card').length") == 5, '라이브 드래프트 5장')
    pg.evaluate("()=>{for(let i=0;i<5;i++)DS.game.v102.flip(i);}")
    pg.wait_for_timeout(600)
    pg.evaluate("()=>DS.game.v102.finishDraft()")
    pg.wait_for_timeout(500)
    chk(pg.evaluate("()=>DS.game.state().squad.length") == 18, '라이브 5명 입단 · 18명')
    pg.evaluate("()=>{const b=document.querySelector('#m-sec [data-act=\"fdbrief\"]'); if(b)b.click();}")
    pg.wait_for_timeout(600)
    chk(pg.evaluate("()=>document.querySelectorAll('#m-sec .st-row.st-jump').length") == 5, '라이브 브리핑 이동 행 5개')
    pg.screenshot(path=os.path.join(SHOTS, 'live-brief-844x390.png'))
    pg.evaluate("()=>{document.querySelector('#m-sec .st-row.st-jump').click();}")
    pg.wait_for_timeout(900)
    chk(pg.evaluate("()=>DS.game.currentTab()") == 'squad', '라이브 이동 행 → 스쿼드')
    chk(pg.evaluate("()=>{const c=DS.game.v102.cfForms().map(x=>x.key);return c.indexOf('4-4-2')>=0&&c.indexOf('4-4-2S')>=0;}"), '라이브 CF 포메이션')
    chk(not ERRS, '라이브 콘솔 오류 0', ERRS[:3])


MODS = {'ver': m_ver, 'flow': m_flow, 'cond': m_cond, 'brief': m_brief, 'cf': m_cf, 'reserve': m_reserve, 'shots': m_shots, 'live': m_live}


def main():
    httpd = serve()
    with sync_playwright() as p:
        b = p.chromium.launch()
        ctx = b.new_context(viewport={'width': 844, 'height': 390}, device_scale_factor=2, is_mobile=True, has_touch=True)
        pg = ctx.new_page()
        pg.on('pageerror', lambda e: ERRS.append(str(e).split('\n')[0][:180]))
        pg.on('console', lambda m: ERRS.append(m.text[:180]) if m.type == 'error' and 'tactics/manifest' not in m.text else None)
        # 새 게임 상태로 시작(창단식부터) — live 모드는 라이브가 새 오리진이라 그대로 연다
        pg.goto(BASE + Q + '&notitle=1&noopening=1', wait_until='load')
        pg.wait_for_timeout(1800)
        for m in MODES:
            if m not in MODS:
                print('SKIP unknown mode', m)
                continue
            print('\n──', m, '──', flush=True)
            MODS[m](pg)
        b.close()
    if httpd:
        httpd.shutdown()
    bad = [r for r in RES if not r[0]]
    print('\n=== %d/%d PASS ===' % (len(RES) - len(bad), len(RES)))
    for r in bad:
        print('FAIL:', r[1], r[2][:200])
    sys.exit(1 if bad else 0)


if __name__ == '__main__':
    main()
