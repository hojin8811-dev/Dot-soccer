#!/usr/bin/env python3
"""v112 코믹 톤 패치 검수 — (v111 위에 문장만 얹은 패치)
   · 7개 언어(ko·en·ja·zh-TW·vi·es·pt) 신규 문구 사전 등록 · 화면 한글 잔존 0 · 콘솔 오류 0
   · 창단식 1~3단계 비서 대사 · 오프닝 4컷 · 감독실(감독 50명 한마디/소개) · 라커룸 이벤트
   · 경기 중 비서 제보 사전 · 결과서 코믹 한 줄 · 종료 해설
   · 수치·밸런스·세이브 키 무변경은 별도 정적 검사(scripts/_v112_static.py)가 맡는다.

  python3 scripts/v112_check.py          # 로컬 844×390
  python3 scripts/v112_check.py live     # 라이브 https://hojin8811-dev.github.io/Dot-soccer
"""
import os, sys, json, threading, functools, http.server, socketserver

os.environ.setdefault('PLAYWRIGHT_BROWSERS_PATH', '/workspace/pwbrowsers')
os.environ['LD_LIBRARY_PATH'] = '/workspace/work/.syslibs/root/usr/lib/x86_64-linux-gnu:/workspace/.cache/syslibs/usr/lib/x86_64-linux-gnu' + (
    ':' + os.environ['LD_LIBRARY_PATH'] if os.environ.get('LD_LIBRARY_PATH') else '')
from playwright.sync_api import sync_playwright

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
CHROME = os.environ.get('CHROME', '/workspace/work/bin/chrome.sh')
PORT = int(os.environ.get('PORT', '9011'))
ARG = (sys.argv[1] if len(sys.argv) > 1 else '')
LIVE = (ARG == 'live')
MODE = 'all'
LANG_ONLY = []
if ARG.startswith('lang'):
    MODE = 'lang'
    rest = ARG.split(':', 1)[1] if ':' in ARG else ''
    LANG_ONLY = [x for x in rest.split(',') if x]
elif ARG == 'ko':
    MODE = 'ko'
BASE = 'https://hojin8811-dev.github.io/Dot-soccer' if LIVE else 'http://127.0.0.1:%d' % PORT
SHOT_DIR = os.path.join(ROOT, 'browser', 'v112')
PASS, FAIL = [], []
LANGS = ['en', 'ja', 'zh-TW', 'vi', 'es', 'pt']
if LANG_ONLY:
    LANGS = [l for l in LANGS if l in LANG_ONLY]


def ok(name, cond, detail=''):
    (PASS if cond else FAIL).append(name)
    print(('  PASS ' if cond else '  FAIL ') + name + ((' — ' + str(detail)) if detail != '' else ''))
    return cond


class Q(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a): pass


if not LIVE:
    socketserver.TCPServer.allow_reuse_address = True
    srv = socketserver.TCPServer(("127.0.0.1", PORT), functools.partial(Q, directory=ROOT))
    threading.Thread(target=srv.serve_forever, daemon=True).start()

SKIP_BRIEF = "()=>{var b=document.querySelector('#m-sec [data-act=\"sectskip\"]'); if(b) b.click();}"
SETUP = """()=>{var S=DS.game.state();S.tut={done:true,step:0,runs:1};S.secretary.hide=99;S.secretary.tut={done:true,step:0,runs:1};
  S.squad.forEach(p=>p.cond=100);S.condition=100;S.money=500000;DS.game.save();DS.game.renderAll();}"""
FOUNDING_RESTART = """()=>{var S=DS.game.state(); var x=DS.game.secretary.state();
  x.found=false; x.mgrPick=false; x.draft=false; x.mgrCand=[]; x.country=false; x.mgrSeen=[]; x.mgrAd=0; x.draftAd=0;
  S.tut={done:false,step:0,runs:0}; DS.game.save();
  document.querySelectorAll('#m-sec.on,#modal.on').forEach(function(el){el.classList.remove('on'); if(el.id==='modal'){el.innerHTML='';}});
  DS.game.v108.open(); }"""


def open_page(pw, w=844, h=390, lang='ko', fresh=False):
    b = pw.chromium.launch(executable_path=CHROME)
    ctx = b.new_context(viewport={'width': w, 'height': h}, locale='ko-KR')
    pg = ctx.new_page()
    errs = []
    pg.on('pageerror', lambda e: errs.append(str(e)[:300]))
    pg.on('console', lambda m: errs.append('console:' + m.text[:200])
          if (m.type == 'error' and 'Failed to load resource' not in m.text) else None)
    pg.goto(BASE + '/index.html?notitle=1&noopening=1&lang=' + lang, wait_until='domcontentloaded')
    pg.wait_for_timeout(2800 if not LIVE else 2200)
    if not fresh:
        try:
            pg.evaluate("()=>{try{DS.game.secretary.found.open();DS.game.secretary.found.skip();}catch(e){}}")
        except Exception:
            pass
        pg.wait_for_timeout(1600)
        try:
            pg.evaluate(SKIP_BRIEF)
        except Exception:
            pass
        pg.wait_for_timeout(300)
        pg.evaluate(SETUP)
        pg.wait_for_timeout(300)
    return b, pg, errs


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


def clear(pg):
    pg.evaluate("""()=>{try{DS.game.closeModal();}catch(e){}
      document.querySelectorAll('#m-sec.on,#m-overlay.on,#modal.on,#opening.on').forEach(function(el){el.classList.remove('on'); if(el.id==='modal'){el.innerHTML='';}});}""")


def txt(pg, sel):
    return (E(pg, "(s)=>{var e=document.querySelector(s); return e?e.innerText.replace(/\\n/g,' ').trim():'';}", sel) or '').strip()


def hangul(pg):
    return E(pg, "()=>{try{return DS.I18N.scanHangul();}catch(e){return [];}}")


# ══════════════════════════════════════════════════════════════
with sync_playwright() as pw:
    if MODE.startswith('lang'):
        pass
    print('\n[0] 버전 · 새 파일 로드')
    b, pg, errs = open_page(pw)
    ok('js/v112.js 로드 · DS.V112 존재', bool(E(pg, "()=>!!(DS.V112 && DS.V112.dribble)")))
    ok('결과서 한 줄 7가지 상황', E(pg, "()=>Object.keys(DS.V112.DRIB).sort()") ==
       ['bigloss', 'bigwin', 'comeback', 'draw', 'loss', 'nil', 'win'],
       E(pg, "()=>Object.keys(DS.V112.DRIB)"))
    ok('시나리오 판정: 0:0 = nil', E(pg, "()=>DS.V112.scenario(0,0,[])") == 'nil')
    ok('시나리오 판정: 4:1 대승', E(pg, "()=>DS.V112.scenario(4,1,[{side:'home'},{side:'home'},{side:'home'},{side:'home'},{side:'away'}])") == 'bigwin')
    ok('시나리오 판정: 0:3 대패', E(pg, "()=>DS.V112.scenario(0,3,[{side:'away'},{side:'away'},{side:'away'}])") == 'bigloss')
    ok('시나리오 판정: 역전승', E(pg, "()=>DS.V112.scenario(2,1,[{side:'away'},{side:'home'},{side:'home'}])") == 'comeback')
    ok('시나리오 판정: 1:0 신승', E(pg, "()=>DS.V112.scenario(1,0,[{side:'home'}])") == 'win')
    ok('시나리오 판정: 2:2 무승부', E(pg, "()=>DS.V112.scenario(2,2,[{side:'home'},{side:'away'}])") == 'draw')
    ver = E(pg, "()=>{var a=[].map.call(document.querySelectorAll('script[src]'),function(s){return s.getAttribute('src');});"
                "return a.filter(function(s){return s.indexOf('b=127')>=0;}).length + '/' + a.filter(function(s){return s.indexOf('js/')===0;}).length;}")
    ok('모든 스크립트 ?v=112&b=127', str(ver).split('/')[0] == str(ver).split('/')[1], ver)
    sw = E(pg, "async()=>{var r=await fetch('sw.js?t='+Date.now()); var t=await r.text(); return t.indexOf('dot-soccer-v112-20261208-1')>=0 && t.indexOf('js/v112.js')>=0;}")
    ok('sw.js 캐시 dot-soccer-v112-20261208-1 + v112.js 포함', sw is True, sw)

    # ── 1. 창단식 1단계 ───────────────────────────────────────────
    print('\n[1] 창단식 1단계 — 구단명·유니폼 비서 대사')
    E(pg, FOUNDING_RESTART)
    pg.wait_for_timeout(700)
    ct = txt(pg, '#m-sec .st-title')
    cs = txt(pg, '#m-sec .st-say')
    ok('0단계(국가) 비서 질문 코믹', ('첫 휘슬' in ct), ct[:60])
    ok('0단계 대사 코믹', ('여기서 바꾸시는 분은 아직 못 봤습니다' in cs), cs[:80])
    shot(pg, 'v112-01-founding-country-844x390')
    E(pg, "()=>DS.game.v108.pick('KR')")
    pg.wait_for_timeout(800)
    s1 = txt(pg, '#m-sec .st-say')
    h1 = txt(pg, '#m-sec .st-hint')
    ok('1단계 비서 대사 — 얇은 지갑', ('지갑은 얇아도' in s1), s1[:70])
    ok('1단계 힌트 — 세탁', ('세탁해도' in h1), h1[:70])
    shot(pg, 'v112-02-founding-club-844x390')

    # ── 2. 창단식 2단계 — 감독 3장 ─────────────────────────────────
    print('\n[2] 창단식 2단계 — 감독 카드 한마디')
    mg = E(pg, "()=>DS.game.qa.v112.managers()")
    E(pg, "()=>{var d=document.querySelector('[data-act=\"fddone\"]'); if(d) d.click();}")
    pg.wait_for_timeout(800)
    cards = E(pg, "()=>Array.from(document.querySelectorAll('#m-sec .fdm-card')).map(function(c){"
                  "var l=c.querySelector('.fdm-line'); return l?l.innerText.replace(/[“”\\n]/g,'').trim():'';})")
    ok('감독 카드 3장', len(cards) == 3, len(cards))
    old_lines = ['간격과 기본기 — 화려함 없이 4-4-2 균형을 지킨다', '산악 훈련으로 만든 체력 — 전방에서부터 물고 늘어진다',
                 '측면에서 올려주고 골문 앞에서 마무리 — 크로스 축구']
    cur_lines = [m['line'] for m in mg]
    ok('카드 한마디가 새 코믹 문구', all(c in cur_lines and c not in old_lines for c in cards), cards)
    ok('한마디 3장 모두 다름', len(set(cards)) == 3, cards)
    s2 = txt(pg, '#m-sec .st-say')
    ok('2단계 대사 — 몸값은 같습니다', ('몸값은 같습니다' in s2), s2[:70])
    tut = txt(pg, '#m-sec .st-say.tc-tut')
    ok('팀컬러 시너지(×1.5)·상성 안내 유지', ('팀컬러 시너지(×1.5)' in tut and '상성' in tut), tut[:80])
    shot(pg, 'v112-03-founding-mgr-844x390')

    # ── 3. 창단식 3단계 — 드래프트 ────────────────────────────────
    print('\n[3] 창단식 3단계 — 드래프트 · 완료 카드')
    E(pg, "()=>{var c=document.querySelector('#m-sec .fdm-card'); if(c) c.click();}")
    pg.wait_for_timeout(800)
    s3 = txt(pg, '#m-sec .st-say')
    ok('3단계 대사 — 뽑기는 운', ('뽑기는 운이지만' in s3), s3[:80])
    ok('3단계 대사에 감독 이름이 붙는다', ('감독님과 함께할' in s3), s3[:60])
    shot(pg, 'v112-04-founding-draft-844x390')
    E(pg, "()=>{document.querySelectorAll('[data-act=\"fddflip\"]').forEach(function(e){e.click();});}")
    pg.wait_for_timeout(400)
    E(pg, "()=>{var d=document.getElementById('fdd-done'); if(d){d.removeAttribute('disabled'); d.click();}}")
    pg.wait_for_timeout(600)
    s4 = txt(pg, '#m-sec .st-say')
    h4 = txt(pg, '#m-sec .st-hint')
    ok('완료 카드 대사 — 커피값', ('커피값' in s4), s4[:80])
    ok('완료 카드 힌트 — 서류상', ('서류상으로는' in h4), h4[:70])
    shot(pg, 'v112-05-founding-done-844x390')

    # ── 4. 오프닝 4컷 ─────────────────────────────────────────────
    print('\n[4] 오프닝 4컷 — 코믹 내레이션')
    E(pg, "()=>{try{DS.game.v92Opening.show();}catch(e){}}")
    pg.wait_for_timeout(500)
    st = E(pg, "()=>window.__DS_OPENING_STATE")
    ok('오프닝 표시(수동 재생)', str(st).startswith('shown'), st)
    CUTS = E(pg, "()=>DS.game.v92Opening.cuts.map(function(c){return {t:c.b||c.t, p:c.p};})")
    titles = [c['t'] for c in CUTS]
    ok('1컷 제목 — 마이크 30개', '마이크는 서른 개' in titles[0], titles[0])
    ok('2컷 제목 — 전술판 거꾸로', '전술판은 거꾸로' in titles[1], titles[1])
    ok('3컷 제목 — 켜진 전술판', '켜진 전술판' in titles[2], titles[2])
    ok('4컷 제목 — 금빛 트로피', '금빛 트로피' in titles[3], titles[3])
    ok('모든 컷 카피 40자 이상', all(len(c['p']) >= 40 for c in CUTS), [len(c['p']) for c in CUTS])
    shot(pg, 'v112-06-opening-cut1-844x390')
    for i in range(3):
        E(pg, "()=>{var n=document.getElementById('op-next'); if(n) n.click();}")
        pg.wait_for_timeout(420)
        if i == 2:
            shot(pg, 'v112-07-opening-cut4-844x390')
    ok('4컷/4 표시', E(pg, "()=>document.getElementById('op-step').textContent") == '4 / 4',
       E(pg, "()=>document.getElementById('op-step')&&document.getElementById('op-step').textContent"))
    E(pg, "()=>{try{window.__DS_OPENING_HIDE();}catch(e){}}")
    pg.wait_for_timeout(300)

    # ── 5. 감독 50명 — 한마디·소개 ────────────────────────────────
    print('\n[5] 감독 50명 — 한마디 · 소개')
    mg = E(pg, "()=>DS.game.qa.v112.managers()")
    ok('감독 50명 전원 문구 있음', len(mg) == 50 and all(m['line'] and m['story'] for m in mg), len(mg))
    ok('한마디 50개 모두 다름', len(set([m['line'] for m in mg])) == 50, len(set([m['line'] for m in mg])))
    ok('소개 50개 모두 다름', len(set([m['story'] for m in mg])) == 50, len(set([m['story'] for m in mg])))
    ok('소개가 2문장 이상', all(m['story'].count('.') >= 2 for m in mg), [m['id'] for m in mg if m['story'].count('.') < 2][:5])
    E(pg, "()=>{DS.game.setTab('club');}")
    pg.wait_for_timeout(700)
    E(pg, "()=>{var e=document.querySelector('[data-act=\"mgrmodal\"]'); if(e) e.click();}")
    pg.wait_for_timeout(900)
    room = E(pg, "()=>{var t=document.querySelector('#modal .sheet'); return t?t.innerText.replace(/\\n/g,' '):'';}")
    ok('감독실 화면에 새 한마디/소개 노출', any(m['line'][:12] in room for m in mg), str(room)[:90])
    shot(pg, 'v112-08-manager-room-844x390')
    clear(pg)
    pg.wait_for_timeout(300)

    # ── 6. 라커룸 이벤트 ─────────────────────────────────────────
    print('\n[6] 라커룸 이벤트 — 상황 설명·선택지')
    evs = E(pg, "()=>DS.game.qa.v112.events()")
    ok('이벤트 11종', len(evs) == 11, len(evs))
    ok('모든 설명 40자 이상', all(len(e['desc']) >= 40 for e in evs), [len(e['desc']) for e in evs])
    ok('선택지 라벨에 괄호 코멘트', all(all('(' in o['name'] for o in e['opts']) for e in evs),
       [e['k'] for e in evs if not all('(' in o['name'] for o in e['opts'])])
    ok('효과 수치(note) 그대로', evs[0]['opts'][0]['note'] == '팬 +220 · 체력 -6', evs[0]['opts'][0]['note'])
    E(pg, "()=>DS.game.qa.v112.eventOpen('media')")
    pg.wait_for_timeout(700)
    sheet = txt(pg, '#modal .sheet')
    ok('방송 인터뷰 설명 코믹', ('웃는 연습' in sheet), str(sheet)[:90])
    opted = E(pg, "()=>Array.from(document.querySelectorAll('#modal .ev-opt')).map(function(b){return b.innerText.replace(/\\n/g,' ');})")
    ok('선택지 2개 · 코믹 라벨', len(opted) == 2 and ('카메라 앞 미소' in opted[0]), opted)
    shot(pg, 'v112-09-locker-event-844x390')
    E(pg, "()=>{try{DS.game.closeModal();}catch(e){}}")
    pg.wait_for_timeout(300)

    # ── 7. 결과서 한 줄 · 종료 해설 ───────────────────────────────
    print('\n[7] 결과서 코믹 한 줄 · 경기 종료 해설')
    clear(pg)
    E(pg, "()=>DS.game.setTab('home')")
    pg.wait_for_timeout(600)
    E(pg, "()=>{var e=document.querySelector('[data-act=\"kickoff\"]'); if(e) e.click();}")
    pg.wait_for_timeout(3200)
    ok('경기 시작', E(pg, "()=>(DS.Match && DS.Match.running)?1:0") == 1)
    rep = E(pg, "()=>{try{return DS.Match.secReportNow();}catch(e){return 'ERR';}}")
    ok('비서 제보 훅 동작', isinstance(rep, dict), str(rep)[:80])
    if isinstance(rep, dict):
        ok('제보 문구 코믹(새 문장)', ('걸어다닙니다' in rep['body'] or '관중석' in rep['body'] or '자물쇠' in rep['body'] or '우리 겁니다' in rep['body']), rep['body'])
    shot(pg, 'v112-10-match-secrep-844x390')
    E(pg, "()=>{try{DS.Match.skipToEnd();}catch(e){}}")
    pg.wait_for_timeout(4200)
    comm = txt(pg, '#m-comm-body')
    drips = E(pg, "()=>DS.V112.lines()")
    ok('종료 해설에 코믹 한 줄', any((d[:14] in comm) for d in drips), comm[-160:])
    rp = E(pg, "()=>{var S=DS.game.state(); var r=S.lastReport; return r?{gf:r.homeScore,ga:r.awayScore,n:r.goals.length}:null;}")
    ok('결과서 저장', bool(rp), str(rp))
    E(pg, "()=>{var S=DS.game.state(); if(S.lastReport) DS.game.showReport(S.lastReport);}")
    pg.wait_for_timeout(900)
    d = txt(pg, '#modal .cr1-drip')
    ok('결과서에 코믹 한 줄(.cr1-drip)', len(d) > 10, d[:80])
    ok('코믹 한 줄이 V112 표의 문장', d in [x for x in drips] or any(d.startswith(x[:10]) for x in drips), d[:40])
    ok('수석코치 한 줄(지표) 유지', bool(txt(pg, '#modal .cr1-chips')), txt(pg, '#modal .cr1-chips')[:60])
    shot(pg, 'v112-11-report-oneline-844x390')
    E(pg, "()=>{var s=document.querySelector('#modal .sheet'); if(s){s.scrollTop=260;}}")
    pg.wait_for_timeout(300)
    shot(pg, 'v112-12-report-full-844x390')
    ok('[ko] 콘솔 오류 0', len(errs) == 0, errs[:3])

    # ── 8. 7개 언어 ──────────────────────────────────────────────
    print('\n[8] 7개 언어 — 신규 문구 사전 등록 · 한글 잔존 0')
    KO_KEYS = E(pg, """()=>{
      var out=[], i, m=DS.game.qa.v112.managers(), c=DS.game.qa.v112.cuts(), e=DS.game.qa.v112.events();
      m.forEach(function(x){out.push(x.line); out.push(x.story);});
      c.forEach(function(x){out.push(x.t); out.push(x.p);});
      e.forEach(function(x){out.push(x.desc); x.opts.forEach(function(o){out.push(o.name);});});
      DS.V112.lines().forEach(function(s){out.push(s);});
      ['감독님, 어느 나라에서 첫 휘슬을 불까요?',
       '국기 하나만 골라 주세요. 그 나라 1·2부 리그와 선수 이름이 알아서 만들어집니다. 나중에 새 게임에서 다시 고를 수 있는데, 여기서 바꾸시는 분은 아직 못 봤습니다.',
       '감독님, 지갑은 얇아도 이름은 길게 짓는 게 좋습니다. 우리 구단 이름과 유니폼부터 정하고 시작하실까요?',
       '이름은 [클럽 → 구단 꾸미기]에서 언제든 바꿀 수 있어요. 유니폼 색은 세탁해도 안 바뀝니다',
       '세 분 모두 동급이라 몸값은 같습니다. 전술 색만 다르니, 마음에 드는 색으로 고르세요.',
       '감독님과 같은 성향 선수를 3·5·7·9·11명 모으면 팀컬러 시너지(×1.5)가 붙습니다! 성향끼리 물고 물리는 상성도 있으니, 상대 색깔은 경기 전에 확인하세요 — 이기고 나서 확인하면 늦습니다.',
       '{n} 감독님과 함께할 다섯 명을 모셨습니다. 뽑기는 운이지만, 키우는 건 실력입니다. 직접 뒤집어 주세요!',
       '감독님, 우리 구단을 창단합니다',
       '감독님을 모실 수석급 감독을 골라 주세요',
       '창단 드래프트 — 카드 다섯 장을 뒤집으세요',
       '감독님, 다섯 명 모두 도장을 찍었습니다. 이제 남은 건 훈련과 커피값입니다. 진짜 시작이에요!',
       '취임하시면 그 감독의 포메이션으로 첫 선발을 짜 드립니다. 감독 교체는 다음 이적시장에서요',
       '구단명·유니폼·감독·선수까지 — 서류상으로는 완벽한 구단입니다. 이제 경기만 남았습니다',
       '무득점 — 오늘은 골대가 제일 바빴습니다. 다음 경기에서 만회하겠습니다',
       '감독님, 시간은 아직 있습니다! [공격적]으로 올려 한 번 몰아붙일까요? 관중석도 그걸 원합니다.',
       '감독님, 지금 이기고 있습니다. [수비적]으로 내려서 자물쇠를 채울까요?',
       '감독님, 동점입니다. 한 번만 더 밀면 이 경기는 우리 겁니다. [공격적]으로 갈까요?'].forEach(function(s){out.push(s);});
      return out;}""")
    KO_KEYS = [k for k in KO_KEYS if k]
    print('  신규 한국어 문장 %d개' % len(KO_KEYS))

    for lang in LANGS:
        lb, lpg, lerrs = open_page(pw, 844, 390, lang)
        missing = E(lpg, "(k)=>{var d=DS.I18N.DICT[DS.I18N.lang]||{}; return k.filter(function(s){return d[s]==null;});}", KO_KEYS)
        ok('[%s] 신규 100%% 사전 등록' % lang, len(missing) == 0, (missing or [])[:2])
        # 창단식 3단계 + 오프닝 + 이벤트 + 결과서 화면에 한글 0
        E(lpg, FOUNDING_RESTART)
        lpg.wait_for_timeout(700)
        f1 = hangul(lpg)
        E(lpg, "()=>DS.game.v108.pick('KR')")
        lpg.wait_for_timeout(800)
        f1b = hangul(lpg)
        E(lpg, "()=>{var d=document.querySelector('[data-act=\"fddone\"]'); if(d) d.click();}")
        lpg.wait_for_timeout(900)
        f2 = hangul(lpg)
        mline = txt(lpg, '#m-sec .fdm-card .fdm-line').strip('“”\"\' ')
        dict_vals = E(lpg, "(k)=>{var d=DS.I18N.DICT[DS.I18N.lang]||{}; return k.map(function(s){return d[s];});}",
                      [m['line'] for m in mg])
        ok('[%s] 감독 카드 한마디가 번역문(로마자 아님)' % lang,
           any(mline and v and mline.strip('“”\"\' ') == v.strip() for v in dict_vals if v), mline[:60])
        E(lpg, "()=>{var c=document.querySelector('#m-sec .fdm-card'); if(c) c.click();}")
        lpg.wait_for_timeout(700)
        f3 = hangul(lpg)
        shot(lpg, 'v112-13-founding-%s-844x390' % lang.replace('-', ''))
        E(lpg, "()=>{try{DS.game.v92Opening.show();}catch(e){}}")
        lpg.wait_for_timeout(500)
        f4 = hangul(lpg)
        shot(lpg, 'v112-14-opening-%s-844x390' % lang.replace('-', ''))
        E(lpg, "()=>{try{window.__DS_OPENING_HIDE();}catch(e){}}")
        lpg.wait_for_timeout(200)
        clear(lpg)
        E(lpg, "()=>DS.game.qa.v112.eventOpen('fanmeet')")
        lpg.wait_for_timeout(700)
        f5 = hangul(lpg)
        shot(lpg, 'v112-15-event-%s-844x390' % lang.replace('-', ''))
        E(lpg, "()=>{try{DS.game.closeModal();}catch(e){}}")
        lpg.wait_for_timeout(200)
        bad = [x for x in (f1 + f1b + f2 + f3 + f4 + f5)]
        ok('[%s] 창단식·오프닝·이벤트 한글 잔존 0' % lang, len(bad) == 0, [b['t'][:40] for b in bad[:3]])
        sr = E(lpg, "()=>{var s='감독님, 상대 왼쪽 풀백이 이제 걸어다닙니다! 왼쪽 측면 돌파로 바꿀까요?';"
                       "return {tr:DS.I18N.translate(s), rom:DS.I18N.romanizeText(s)};}")
        ok('[%s] 비서 제보 문장 패턴 번역' % lang,
           bool(sr) and sr['tr'] != sr['rom'] and '왼쪽' not in sr['tr'] and len(sr['tr']) > 20,
           (sr or {}).get('tr', '')[:80])
        ok('[%s] 콘솔 오류 0' % lang, len(lerrs) == 0, lerrs[:2])
        lb.close()

print('\n' + '=' * 60)
print('v112 %s — %d PASS / %d FAIL' % ('LIVE' if LIVE else 'LOCAL', len(PASS), len(FAIL)))
if FAIL:
    print('FAIL:', FAIL)
sys.exit(0 if not FAIL else 1)
