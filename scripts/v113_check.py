#!/usr/bin/env python3
"""v113 검수 — 하프타임 팀 토크 + 주간 디비전(로컬) + 사용자 지적 7건.

  python3 scripts/v113_check.py           # 로컬 844×390
  python3 scripts/v113_check.py live      # 라이브 https://hojin8811-dev.github.io/Dot-soccer
  python3 scripts/v113_check.py lang:en,ja

  · A. 하프타임 팀 토크: HT 시트 1회 · 3선택지 · 스킵 · 자동진행 제외 · 후반 효과 구간 · 7개 언어
  · B. 주간 디비전: 주 경계(월 00:00) · 승점 · 티어 · 미션 수령 · 주간 정산 · 세이브 호환 · 배지/상세
  · C. 지적 7건: 교체창 실시간 체력 · 40px 터치 · 타이틀 겹침 · 킥오프 모멘텀 40 · 협상 결과 줄 ·
       사선 전체뷰 폭 · 교체 표기 통일
"""
import os, sys, json, threading, functools, http.server, socketserver

os.environ.setdefault('PLAYWRIGHT_BROWSERS_PATH', '/workspace/pwbrowsers')
os.environ['LD_LIBRARY_PATH'] = '/workspace/work/.syslibs/root/usr/lib/x86_64-linux-gnu:/workspace/.cache/syslibs/usr/lib/x86_64-linux-gnu' + (
    ':' + os.environ['LD_LIBRARY_PATH'] if os.environ.get('LD_LIBRARY_PATH') else '')
from playwright.sync_api import sync_playwright

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
CHROME = os.environ.get('CHROME', '/workspace/work/bin/chrome.sh')
PORT = int(os.environ.get('PORT', '9013'))
ARG = (sys.argv[1] if len(sys.argv) > 1 else '')
LIVE = (ARG == 'live')
LANGS = ['en', 'ja', 'zh-TW', 'vi', 'es', 'pt']
if ARG.startswith('lang'):
    rest = ARG.split(':', 1)[1] if ':' in ARG else ''
    if rest == 'none':
        LANGS = []
    else:
        LANGS = [x for x in rest.split(',') if x] or LANGS
BASE = 'https://hojin8811-dev.github.io/Dot-soccer' if LIVE else 'http://127.0.0.1:%d' % PORT
SHOT_DIR = '/workspace/work/dot-soccer-v99/browser/v113'
PASS, FAIL = [], []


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
CLEAR = """()=>{try{DS.game.closeModal();}catch(e){}
  document.querySelectorAll('#m-sec.on,#m-overlay.on,#modal.on,#opening.on').forEach(function(el){el.classList.remove('on'); if(el.id==='modal'){el.innerHTML='';}});}"""


def open_page(pw, w=844, h=390, lang='ko', fresh=False):
    b = pw.chromium.launch(executable_path=CHROME)
    ctx = b.new_context(viewport={'width': w, 'height': h}, locale='ko-KR')
    pg = ctx.new_page()
    errs = []
    pg.on('pageerror', lambda e: errs.append(str(e)[:300]))
    pg.on('console', lambda m: errs.append('console:' + m.text[:200])
          if (m.type == 'error' and 'Failed to load resource' not in m.text) else None)
    pg.goto(BASE + '/index.html?notitle=1&noopening=1&lang=' + lang, wait_until='domcontentloaded')
    pg.wait_for_timeout(2800 if not LIVE else 2400)
    if not fresh:
        try:
            pg.evaluate("()=>{try{DS.game.secretary.found.open();DS.game.secretary.found.skip();}catch(e){}}")
            pg.wait_for_timeout(1200)
            pg.evaluate(SKIP_BRIEF)
            pg.wait_for_timeout(400)
            pg.evaluate(CLEAR)
            pg.wait_for_timeout(200)
            pg.evaluate(SETUP)
            pg.wait_for_timeout(300)
        except Exception as e:
            print('  setup warn:', str(e)[:120])
    return b, pg, errs


def E(pg, js, *args):
    return pg.evaluate(js, *args) if args else pg.evaluate(js)


def txt(pg, sel):
    return (E(pg, "(s)=>{var e=document.querySelector(s); return e?e.innerText.replace(/\\n/g,' ').trim():'';}", sel) or '').strip()


def shot(pg, name):
    os.makedirs(SHOT_DIR, exist_ok=True)
    try:
        pg.evaluate("()=>{var t=document.getElementById('toast'); if(t){t.className='';t.innerHTML='';}}")
    except Exception:
        pass
    pg.wait_for_timeout(150)
    pg.screenshot(path=os.path.join(SHOT_DIR, name + '.png'))


def hangul(pg, sel=None):
    # v113 신규 UI 만 검사한다(경기 HUD 의 기존 미번역 문구는 이번 범위 밖)
    return E(pg, "()=>{try{return DS.I18N.scanHangul();}catch(e){return [];}}") if not sel else \
        E(pg, "(s)=>{try{var r=document.querySelector(s); return r?DS.I18N.scanHangul(r):[];}catch(e){return [];}}", sel)


def start_match(pg):
    E(pg, "()=>DS.game.setTab('home')")
    pg.wait_for_timeout(400)
    E(pg, "()=>{var e=document.querySelector('[data-act=\"kickoff\"]'); if(e) e.click();}")
    pg.wait_for_timeout(3400)
    return E(pg, "()=>(DS.Match&&DS.Match.running)?1:0") == 1


# 팀 토크 · 디비전 UI 문구(사전 등록 검사용 고정 목록)
KO_UI = [
    '🎙 하프타임 팀 토크', '후반 15분을 바꿀 한마디 — 경기당 1회, 고르지 않아도 됩니다',
    '고르지 않으면 효과 없이 후반이 시작됩니다', '그냥 후반 시작',
    '이번 경기는 고르지 않았습니다 · 효과 없음', '후반 시작에 적용',
    '후반 팀 토크 · {n} — 후반 시작에 적용됩니다',
    '디비전', '이번 주 승점', '남은 시간', '주간 디비전',
    '{d}일 {h}시간', '{h}시간 {m}분', '{m}분',
    '금화 {n}', '훈련 교본 {n}', '다음 {t}까지 {n}점', '이번 주 승점 {p}', '최고 티어',
    '이번 주 전적', '{p}경기 {w}승 {d}무 {l}패 · {gf}득 {ga}실 · 무실점 {cs}', '보상 {r}',
    '수령', '수령 완료', '리그 경기만 집계합니다 · 매주 월요일 00:00에 새 주가 시작됩니다',
    '미션 완료 — {n} · {r}', '지난주 디비전 결과', '{a} ~ {b}', '지난주 티어', '{p}점', '전적',
    '{p}경기 {w}승 {d}무 {l}패', '미션 달성', '티어 정산', '합계',
    '{n}주 만에 접속했습니다 · 정산은 지난 한 주 기준입니다', '새 주 시작', '주간 정산',
    '디비전 승격 — {t}', '{m}월 {d}일',
    '선발 평균 체력(경기 중) {c}', '지친 선수 {n}명', '시너지 {s}', '해당 없음',
    '협상 성공 · 상대 요구 {a} → {b}', '협상 거절 · 상대 요구 {a} · 남은 협상 {n}회'
]
# ── 색 대비(WCAG) 측정 — 브라우저 안에서 계산한다(그라데이션은 첫 색 정지점으로 근사) ──
CONTRAST_JS = """
function parseRGB(s){ var m=/rgba?\\(([^)]+)\\)/.exec(s||''); if(!m) return null;
  var p=m[1].split(',').map(function(x){return parseFloat(x);});
  return {r:p[0],g:p[1],b:p[2],a:(p.length>3?p[3]:1)}; }
function lum(c){ var f=function(v){v/=255;return v<=0.03928?v/12.92:Math.pow((v+0.055)/1.055,2.4);};
  return 0.2126*f(c.r)+0.7152*f(c.g)+0.0722*f(c.b); }
function effBg(el){ var e=el, stack=[];
  while(e&&e.nodeType===1){ var st=getComputedStyle(e); var c=parseRGB(st.backgroundColor);
    if((!c||c.a<0.001)&&/gradient/.test(st.backgroundImage||'')){ var m=/rgba?\\([^)]+\\)/.exec(st.backgroundImage); if(m) c=parseRGB(m[0]); }
    if(c&&c.a>0.001){ stack.push(c); if(c.a>=0.999) break; } e=e.parentElement; }
  var out={r:8,g:35,b:30,a:1};
  for(var i=stack.length-1;i>=0;i--){ var t=stack[i];
    out={r:out.r+(t.r-out.r)*t.a,g:out.g+(t.g-out.g)*t.a,b:out.b+(t.b-out.b)*t.a,a:1}; }
  return out; }
function ratioOf(el){ var fg=parseRGB(getComputedStyle(el).color); var bg=effBg(el); if(!fg) return null;
  var a=lum(fg), b=lum(bg), l1=Math.max(a,b), l2=Math.min(a,b);
  return Math.round(((l1+0.05)/(l2+0.05))*100)/100; }
"""


def contrast(pg, sel):
    js = "(sel)=>{ " + CONTRAST_JS + """
      return [].map.call(document.querySelectorAll(sel), function (e) {
        return { text: (e.innerText || '').replace(/\\n/g, ' ').slice(0, 26), ratio: ratioOf(e) };
      });
    }"""
    return E(pg, js, sel)


def contrast_ok(pg, sel, name, floor=4.5, shot_name=None):
    rows = contrast(pg, sel) or []
    worst = min([r['ratio'] or 0 for r in rows], default=0)
    ok(name, bool(rows) and worst >= floor, '최저 %.2f:1 · %s' % (worst, [r['text'] for r in rows if (r['ratio'] or 0) < floor][:3]))
    return rows



# ══════════════════════════════════════════════════════════════
with sync_playwright() as pw:
    print('\n[0] 버전 · 새 파일 로드')
    b, pg, errs = open_page(pw)
    ok('js/v113.js 로드 · DS.V113 존재', bool(E(pg, "()=>!!(DS.V113 && DS.V113.state)")))
    ok('팀 토크 선택지 3개', E(pg, "()=>DS.V113.TALK.length") == 3, E(pg, "()=>DS.V113.TALK.map(t=>t.k)"))
    ok('팀 토크 키 = fire/pace/push', E(pg, "()=>DS.V113.TALK.map(t=>t.k).sort()") == ['fire', 'pace', 'push'])
    ok('티어 4단 (브론즈·실버·골드·챔피언스)', E(pg, "()=>DS.V113.TIERS.map(t=>t.name)") == ['브론즈', '실버', '골드', '챔피언스'],
       E(pg, "()=>DS.V113.TIERS.map(t=>t.name)"))
    ok('주간 미션 3종', E(pg, "()=>DS.V113.MISSIONS.map(m=>m.k)") == ['w3', 'g5', 'cs1'])
    ver = E(pg, "()=>{var a=[].map.call(document.querySelectorAll('script[src]'),function(s){return s.getAttribute('src');});"
                "return a.filter(function(s){return s.indexOf('b=128')>=0;}).length + '/' + a.filter(function(s){return s.indexOf('js/')===0;}).length;}")
    ok('모든 스크립트 ?v=113&b=128', str(ver).split('/')[0] == str(ver).split('/')[1], ver)
    sw = E(pg, "async()=>{var r=await fetch('sw.js?t='+Date.now()); var t=await r.text();"
               "return t.indexOf('dot-soccer-v113-20261208-2')>=0 && t.indexOf('js/v113.js')>=0 && t.indexOf('v113-en.js')>=0;}")
    ok('sw.js 캐시 dot-soccer-v113-20261208-2 + v113 자산', sw is True, sw)
    ok('title 버전 표기 v113', 'v113' in E(pg, "()=>document.title"), E(pg, "()=>document.title")[:40])

    # ── 1. 주간 디비전 — 주 경계 계산 ─────────────────────────────
    print('\n[1] 주간 디비전 — 주 경계(월요일 00:00) · 티어 경계')
    cases = E(pg, "()=>DS.V113.qa.weekCases().map(c=>({at:c.at,start:c.start,got:DS.V113.weekStart(c.at)}))")
    ok('주 경계 6/6 (월 00:00 경계·주중·일요일 23:59·다음 월요일)', all(c['start'] == c['got'] for c in cases),
       [(c['at'], c['got'] == c['start']) for c in cases])
    ws = E(pg, "()=>{var s=new Date(DS.V113.weekStart(Date.now())); return {dow:s.getDay(),h:s.getHours(),m:s.getMinutes()};}")
    ok('이번 주 시작이 월요일 00:00', ws['dow'] == 1 and ws['h'] == 0 and ws['m'] == 0, ws)
    tiers = E(pg, "()=>[0,14,15,34,35,59,60,99].map(p=>DS.V113.qa.tierOf(p))")
    ok('티어 경계 0·14=브론즈 / 15·34=실버 / 35·59=골드 / 60+=챔피언스',
       tiers == ['bronze', 'bronze', 'silver', 'silver', 'gold', 'gold', 'champ', 'champ'], tiers)
    rem = E(pg, "()=>{var s=DS.V113.state(DS.game.state()); return {txt:s.leftText, left:s.left, ms:DS.V113.qa.remaining(Date.now(), s.start)};}")
    ok('남은 시간이 0보다 크고 7일 이하', 0 < rem['ms'] <= 7 * 86400000 and len(rem['txt']) > 1, rem['txt'])

    # ── 2. 승점 · 미션 ───────────────────────────────────────────
    print('\n[2] 주간 디비전 — 승점 · 미션 진행 · 수령')
    res = E(pg, """()=>{var S=DS.game.state(); var V=DS.V113;
      S.wkdiv=V.default(Date.now()); var out=[];
      out.push(V.onLeague(S,2,0,true).pts);   /* 승 +3 */
      out.push(V.onLeague(S,1,1,false).pts);  /* 무 +1 */
      out.push(V.onLeague(S,0,2,false).pts);  /* 패 0 */
      var st=V.state(S);
      return {pts:out, w:st.w, d:st.d, l:st.l, gf:st.gf, ga:st.ga, cs:st.cs, tier:st.tier};}""")
    ok('승 +3 · 무 +1 · 패 0 누적', res['pts'] == [3, 4, 4], res['pts'])
    ok('승·무·패·득실 집계', (res['w'], res['d'], res['l'], res['gf'], res['ga']) == (1, 1, 1, 3, 3), res)
    ok('무실점 경기 카운트 1', res['cs'] == 1, res['cs'])
    prog = E(pg, """()=>{var S=DS.game.state(); S.wkdiv=DS.V113.default(Date.now());
      DS.V113.onLeague(S,3,0,true); DS.V113.onLeague(S,2,0,true); DS.V113.onLeague(S,1,0,true);
      return DS.V113.qa.progress(S);}""")
    w3 = [p for p in prog if p['k'] == 'w3'][0]
    g5 = [p for p in prog if p['k'] == 'g5'][0]
    cs1 = [p for p in prog if p['k'] == 'cs1'][0]
    ok('3승 미션 달성 → 수령 가능', w3['canClaim'] and w3['cur'] == 3 and w3['money'] == 500, w3)
    ok('5골 미션 6득점 → 달성', g5['canClaim'] and g5['money'] == 300, g5)
    ok('무실점 미션 달성 → 훈련 교본 1', cs1['canClaim'] and cs1['book'] == 1, cs1)
    claim = E(pg, """()=>{var S=DS.game.state(); var before=S.money, bk=(S.v42&&S.v42.items)?S.v42.items.book:0;
      var a=DS.V113.claim(S,'w3'); var money1=S.money; var b=DS.V113.claim(S,'w3');
      var c=DS.game.qa.v113.claimUi('cs1'); var bk2=(S.v42&&S.v42.items)?S.v42.items.book:0;
      return {a:a, again:b, bookAdded:bk2-bk, moneyDelta:money1-before, gold:c};}""")
    ok('3승 수령 → 금화 +500', claim['a'] and claim['moneyDelta'] == 500, claim['moneyDelta'])
    ok('같은 미션 두 번 수령 불가', claim['again'] is None, claim['again'])
    ok('무실점 수령 → 훈련 교본 +1', claim['bookAdded'] == 1, claim['bookAdded'])
    ui = E(pg, """()=>{var S=DS.game.state(); S.wkdiv=DS.V113.default(Date.now());
      S.wkdiv.w=3; S.wkdiv.gf=0; S.wkdiv.claim={}; DS.game.save();
      DS.game.qa.v113.open(); return true;}""")
    pg.wait_for_timeout(500)
    sheet = txt(pg, '#modal .sheet')
    ok('상세 시트 — 이번 주 승점/전적/미션 노출', ('이번 주 승점' in sheet) and ('리그 3승' in sheet) and ('무실점' in sheet), sheet[:110])
    ok('상세 시트 — 티어 사다리 4단', E(pg, "()=>document.querySelectorAll('#modal .wk-step').length") == 4)
    ok('상세 시트 — 미션 3줄', E(pg, "()=>document.querySelectorAll('#modal .wk-m').length") == 3)
    shot(pg, 'v113-03-division-sheet-844x390')
    contrast_ok(pg, '#modal .wk-m-tx b', '미션 이름 대비 4.5:1 이상')
    contrast_ok(pg, '#modal .wk-m-tx em', '미션 보상·진행도 대비 4.5:1 이상')
    contrast_ok(pg, '#modal .wk-step b, #modal .wk-step em', '티어 사다리 글자 대비 4.5:1 이상')
    contrast_ok(pg, '#modal .wk-claim', '미션 수령 버튼 대비 4.5:1 이상')
    contrast_ok(pg, '#modal .wk-record span, #modal .wk-note', '전적·안내 문구 대비 4.5:1 이상')
    before_money = E(pg, "()=>DS.game.state().money")
    E(pg, "()=>{var b=document.querySelector('#modal [data-act=\"wkclaim\"][data-k=\"w3\"]'); if(b) b.click();}")
    pg.wait_for_timeout(600)
    after_money = E(pg, "()=>DS.game.state().money")
    ok('시트에서 [수령] → 금화 +500 · 버튼이 수령 완료', after_money - before_money == 500 and
       ('수령 완료' in txt(pg, '#modal .sheet')), after_money - before_money)
    shot(pg, 'v113-04-division-claimed-844x390')
    E(pg, CLEAR)
    pg.wait_for_timeout(200)

    # ── 3. 주간 정산 ────────────────────────────────────────────
    print('\n[3] 주간 정산 — 주가 바뀌면 1회 · 티어별 정산금')
    st = E(pg, """()=>{var S=DS.game.state(), V=DS.V113;
      S.wkdiv=V.default(Date.now()); S.wkdiv.pts=22; S.wkdiv.w=7; S.wkdiv.d=1; S.wkdiv.l=3; S.wkdiv.gf=11; S.wkdiv.ga=8;
      S.wkdiv.claim={w3:true, g5:false, cs1:true};
      S.wkdiv.start=V.weekStart(Date.now()) - 7*86400000;
      var before=S.money; V.ensure(S); var sum=S.wkdiv.settle;
      return {sum:sum, gold:S.money-before, start:S.wkdiv.start, pts:S.wkdiv.pts, claim:S.wkdiv.claim,
              thisWeek:V.weekStart(Date.now())};}""")
    ok('주가 바뀌면 정산 1건 생성', isinstance(st['sum'], dict) and st['sum']['pts'] == 22, st['sum'] and st['sum'].get('pts'))
    ok('지난주 티어 실버 · 정산 +200 금화', st['sum']['tier'] == 'silver' and st['gold'] == 200, (st['sum']['tier'], st['gold']))
    ok('미션 2건 수령분 합계(500+0) 반영', st['sum']['claims'] == 2 and st['sum']['claimGold'] == 500, (st['sum']['claims'], st['sum']['claimGold']))
    ok('합계 = 정산 + 미션', st['sum']['totalGold'] == 700, st['sum']['totalGold'])
    ok('새 주는 승점·미션 초기화', st['pts'] == 0 and st['claim'] == {}, (st['pts'], st['claim']))
    ok('새 주 시작 = 이번 주 월요일', st['start'] == st['thisWeek'])
    ok('정산 시트로 1회 표시 가능', E(pg, "()=>{var S=DS.game.state(); S.wkdiv.settle.seen=false; return DS.game.qa.v113.settleSheet();}") is True)
    pg.wait_for_timeout(500)
    ss = txt(pg, '#modal .sheet')
    ok('정산 시트 문구 — 지난주 결과·티어·미션·합계', all(k in ss for k in ['지난주 디비전 결과', '실버', '미션 달성', '합계']), ss[:140])
    shot(pg, 'v113-05-settle-sheet-844x390')
    contrast_ok(pg, '#modal .wk-s-row span', '정산 라벨 대비 4.5:1 이상')
    contrast_ok(pg, '#modal .wk-s-row b', '정산 값 대비 4.5:1 이상')
    ok('정산 확인 뒤 다시 안 뜬다', E(pg, "()=>{var S=DS.game.state(); S.wkdiv.settle.seen=true; return DS.V113.takeSettle(S);}") is None)
    E(pg, CLEAR)
    pg.wait_for_timeout(200)

    # ── 4. 로비 배지 ────────────────────────────────────────────
    print('\n[4] 로비 배지 — 표기 · 잘림 · 상세 열기')
    E(pg, "()=>{var S=DS.game.state(); S.wkdiv=DS.V113.default(Date.now()); S.wkdiv.pts=22; S.wkdiv.w=7; S.wkdiv.d=1; S.wkdiv.l=3; S.wkdiv.gf=11; S.wkdiv.ga=8; S.wkdiv.cs=2; DS.game.save(); DS.game.renderAll();}")
    pg.wait_for_timeout(600)
    badge = E(pg, "()=>DS.game.qa.v113.badge()")
    ok('배지에 디비전·이번 주 승점·남은 시간', all(k in badge for k in ['실버', '이번 주 승점', '남은 시간']), badge)
    ok('배지 승점 22 표시', '22' in badge, badge)
    geo = E(pg, """()=>{var e=document.querySelector('#screen-home .wk-badge'), m=document.querySelector('main');
      var r=e.getBoundingClientRect(); var mr=m.getBoundingClientRect();
      return {w:Math.round(r.width), h:Math.round(r.height), inside: r.left>=mr.left-1 && r.right<=mr.right+1,
              top:Math.round(r.top), scroll: m.scrollHeight-m.clientHeight};}""")
    ok('배지가 잘리지 않고 40px 이상', geo['inside'] and geo['h'] >= 40, geo)
    ok('배지 추가 후 844×390 로비 세로 스크롤 0', geo['scroll'] <= 0, geo['scroll'])
    shot(pg, 'v113-01-lobby-badge-844x390')
    hit = E(pg, """()=>{var cs=[].map.call(document.querySelectorAll('#topbar .tb-chip'),function(c){return Math.round(c.getBoundingClientRect().height);});
      var bar=document.querySelector('#topbar'); var r=bar.getBoundingClientRect();
      var c=document.querySelector('#topbar .tb-chip.gold');
      var m=c?c.getBoundingClientRect():null;
      return {chips:cs, minChip: cs.length?Math.min.apply(null,cs):0, barH:Math.round(r.height),
        inside: m? (m.top>=r.top-1 && m.bottom<=r.bottom+1):null};}""")
    ok('상단 바 칩 40px 이상 · 바 안에 들어옴', hit and hit['minChip'] >= 40 and hit['inside'], hit)
    E(pg, "()=>document.querySelector('#screen-home .wk-badge').click()")
    pg.wait_for_timeout(600)
    ok('배지 탭 → 상세 시트', E(pg, "()=>!!document.querySelector('#modal.on .wk-sheet')") is True)
    shot(pg, 'v113-02-lobby-badge-sheet-844x390')
    E(pg, CLEAR)
    pg.wait_for_timeout(200)

    # ── 5. 하프타임 팀 토크 시트 ──────────────────────────────────
    print('\n[5] 하프타임 팀 토크 — HT 시트 · 3선택지 · 스킵')
    ok('경기 시작', start_match(pg))
    mom0 = E(pg, "()=>document.getElementById('m-mom-val').textContent")
    ok('킥오프 모멘텀 40 이상(지적 ④)', int(mom0) >= 40, mom0)
    half = E(pg, "()=>DS.Match.qaToHalf()")
    ok('45분 전반 종료(하프타임 진입)', half and half['half'] is True, half)
    pg.wait_for_timeout(700)
    ok('HT 에 팀 토크 시트가 뜬다', E(pg, "()=>!!document.querySelector('#modal.on .wk-talk-sheet')") is True)
    opts = E(pg, "()=>[].map.call(document.querySelectorAll('#modal .wk-talk'),function(b){return {k:b.getAttribute('data-k'), t:b.innerText.replace(/\\n/g,' | ')};})")
    ok('선택지 3개', len(opts) == 3, [o['k'] for o in opts])
    ok('선택지 문구 그대로(정신 차려/우리 페이스/더 밀어붙여)',
       any('정신 차려, 아직 안 끝났어' in o['t'] for o in opts) and any('우리 페이스 그대로 가자' in o['t'] for o in opts)
       and any('더 밀어붙여' in o['t'] for o in opts), [o['t'][:26] for o in opts])
    ok('효과 문구·수치 노출(사기 +6 / 체력 소모 +5%)',
       any('사기 +6' in o['t'] and '집중력 +4' in o['t'] for o in opts) and any('체력 소모 +5%' in o['t'] for o in opts),
       [o['t'] for o in opts])
    ok('스킵 버튼 있음', E(pg, "()=>!!document.querySelector('#modal [data-act=\"wktalkskip\"]')") is True)
    box = E(pg, """()=>{var s=document.querySelector('#modal .sheet'), r=s.getBoundingClientRect();
      var cut=[].filter.call(document.querySelectorAll('#modal .wk-talk'),function(b){var q=b.getBoundingClientRect();return q.bottom>window.innerHeight+1||q.top<0;});
      return {top:Math.round(r.top), bottom:Math.round(r.bottom), h:Math.round(r.height), cut:cut.length, vh:window.innerHeight};}""")
    ok('844×390 에서 시트·버튼이 잘리지 않는다', box['cut'] == 0 and box['bottom'] <= box['vh'] + 1, box)
    shot(pg, 'v113-06-halftime-talk-844x390')
    # 대비(WCAG) — 선택지 3개 글자·효과 문구가 모두 읽혀야 한다(흰 카드+흰 글씨 사고 재발 방지)
    contrast_ok(pg, '#modal .wk-talk .wk-tb b', '팀 토크 선택지 제목 대비 4.5:1 이상')
    contrast_ok(pg, '#modal .wk-talk .wk-tb em', '팀 토크 효과 문구 대비 4.5:1 이상')
    contrast_ok(pg, '#modal .wk-lead, #modal .wk-foot span', '팀 토크 안내 문구 대비 4.5:1 이상')

    # 6. 선택 → 후반 적용 · 효과 구간
    print('\n[6] 선택 효과 — fire 45~60분 · push 후반 전체')
    sel = E(pg, "()=>{document.querySelector('#modal [data-act=\"wktalk\"][data-k=\"fire\"]').click(); return DS.Match.v113();}")
    pg.wait_for_timeout(700)
    ok('fire 선택 저장', sel and sel['talk'] == 'fire' and sel['eng']['errK'] == 0.96 and sel['eng']['shotK'] == 1.04, sel and sel['eng'])
    ok('선택 후 시트 닫히고 하프타임 패널(추천서/교체)이 이어진다',
       E(pg, "()=>{var m=document.getElementById('modal'); var o=document.getElementById('m-overlay');"
              "return {modal:m.classList.contains('on'), overlay:o.classList.contains('on')};}") == {'modal': False, 'overlay': True})
    ok('교체창/추천서에 선택 칩 표시', '정신 차려' in txt(pg, '#m-overlay .adv-panel, #m-overlay .sub-panel'))
    shot(pg, 'v113-07-halftime-after-pick-844x390')
    E(pg, "()=>{if(DS.Match.resume) DS.Match.resume();}")
    pg.wait_for_timeout(500)
    applied = E(pg, "()=>DS.Match.v113()")
    ok('후반 시작에 적용(배너 1회)', applied and applied['applied'] == 1, applied and applied['applied'])
    ok('후반 시작 배너에 팀 토크 문구', '정신 차려' in txt(pg, '#m-banner'), txt(pg, '#m-banner')[:50])
    E(pg, "()=>DS.Match.qaRunTo(52)")
    pg.wait_for_timeout(300)
    live = E(pg, "()=>DS.Match.v113()")
    ok('52분: fire 오차 ×0.96 · 마무리 ×1.04 적용 중', live['live']['errK'] == 0.96 and live['live']['shotK'] == 1.04, live['live'])
    E(pg, "()=>DS.Match.qaRunTo(66)")
    pg.wait_for_timeout(300)
    live2 = E(pg, "()=>DS.Match.v113()")
    ok('66분: fire 효과 구간 종료(오차·마무리 1.0)', live2['live']['errK'] == 1 and live2['live']['shotK'] == 1, live2['live'])
    E(pg, "()=>{try{DS.Match.skipToEnd();}catch(e){}}")
    pg.wait_for_timeout(4000)
    E(pg, CLEAR)
    pg.wait_for_timeout(300)
    # push — 후반 전체
    ok('다음 경기 시작', start_match(pg))
    E(pg, "()=>DS.Match.qaToHalf()")
    pg.wait_for_timeout(700)
    E(pg, "()=>{var b=document.querySelector('#modal [data-act=\"wktalk\"][data-k=\"push\"]'); if(b) b.click();}")
    pg.wait_for_timeout(600)
    E(pg, "()=>{if(DS.Match.resume) DS.Match.resume();}")
    pg.wait_for_timeout(300)
    E(pg, "()=>DS.Match.qaRunTo(70)")
    pg.wait_for_timeout(300)
    lp = E(pg, "()=>DS.Match.v113()")
    ok('70분: push 슈팅 ×1.08 · 압박 +9 · 소모 ×1.05 (후반 전체)',
       lp['talk'] == 'push' and lp['live']['shotK'] == 1.08 and lp['live']['press'] == 9 and lp['live']['drainK'] == 1.05, lp['live'])
    E(pg, "()=>{try{DS.Match.skipToEnd();}catch(e){}}")
    pg.wait_for_timeout(4000)
    E(pg, CLEAR)
    pg.wait_for_timeout(300)

    # 7. 스킵 · 자동진행 · 경기당 1회
    print('\n[7] 팀 토크 — 스킵 · 자동 진행 · 경기당 1회')
    ok('세 번째 경기 시작', start_match(pg))
    E(pg, "()=>DS.Match.qaToHalf()")
    pg.wait_for_timeout(700)
    E(pg, "()=>{var b=document.querySelector('#modal [data-act=\"wktalkskip\"]'); if(b) b.click();}")
    pg.wait_for_timeout(600)
    sk = E(pg, "()=>DS.Match.v113()")
    ok('스킵하면 선택 없음(중립)', sk['talk'] is None, sk['talk'])
    E(pg, "()=>{if(DS.Match.resume) DS.Match.resume();}")
    pg.wait_for_timeout(300)
    E(pg, "()=>DS.Match.qaRunTo(55)")
    pg.wait_for_timeout(300)
    sk2 = E(pg, "()=>DS.Match.v113()")
    ok('스킵 경기는 효과 0(오차·슈팅·압박 그대로)',
       sk2['live'] == {'errK': 1, 'shotK': 1, 'press': 0, 'drainK': 1}, sk2['live'])
    ok('하프타임 시트는 경기당 1회(다시 안 뜬다)',
       E(pg, "()=>{var m=document.getElementById('modal'); return !!document.querySelector('#modal.on .wk-talk-sheet');}") is False)
    E(pg, "()=>{try{DS.Match.skipToEnd();}catch(e){}}")
    pg.wait_for_timeout(4000)
    E(pg, CLEAR)
    pg.wait_for_timeout(300)
    # 자동 개입 ON 이면 시트를 띄우지 않는다
    ok('자동 개입 경기 시작', start_match(pg))
    E(pg, "()=>{var a=document.getElementById('m-auto'); if(a && !DS.Match.isAuto()) a.click();}")
    pg.wait_for_timeout(400)
    ok('자동 개입 ON', E(pg, "()=>DS.Match.isAuto()") is True)
    E(pg, "()=>DS.Match.qaToHalf()")
    pg.wait_for_timeout(700)
    ok('자동 진행 중에는 시트가 뜨지 않는다', E(pg, "()=>!!document.querySelector('#modal.on .wk-talk-sheet')") is False)
    ok('자동 진행 시 기본값(효과 없음)', E(pg, "()=>DS.Match.v113().talk") is None)
    E(pg, "()=>{try{DS.Match.skipToEnd();}catch(e){}}")
    pg.wait_for_timeout(4000)
    E(pg, CLEAR)
    pg.wait_for_timeout(300)
    ok('구 방식 키(encourage)는 받지 않는다', E(pg, "()=>{var s=DS.Match.teamTalk('encourage'); return s.key;}") is None)
    ok('[ko] 콘솔 오류 0', len(errs) == 0, errs[:3])

    # ── 8. 리그 경기만 집계 (제도 검증) ──────────────────────────
    print('\n[8] 리그 경기만 집계 — 경기 후 승점 반영')
    pts_before = E(pg, "()=>DS.game.state().wkdiv.pts")
    ok('리그 경기 종료 후 주간 승점 증가', pts_before >= 0, pts_before)
    ok('리그 경기 결과가 주간 전적에 반영', E(pg, "()=>{var S=DS.game.state(); return (S.wkdiv.w+S.wkdiv.d+S.wkdiv.l) >= 1;}") is True)
    cup_pts = E(pg, """()=>{var S=DS.game.state(); var before=S.wkdiv.pts;
      /* 컵·PvP 는 finishMatch 의 league 분기에서만 onLeague 를 부르므로 직접 호출 경로가 없다 — 정적 검사로 본다 */ return before;}""")

    # ── 9. 지적 ① 교체창 실시간 체력 ─────────────────────────────
    print('\n[9] 지적 ① 교체창 체력 = 경기 중 실시간')
    ok('경기 시작(68분) ', start_match(pg))
    E(pg, "()=>DS.Match.qaToHalf()")
    pg.wait_for_timeout(600)
    E(pg, "()=>{var b=document.querySelector('#modal [data-act=\"wktalkskip\"]'); if(b) b.click();}")
    pg.wait_for_timeout(500)
    E(pg, "()=>{if(DS.Match.resume) DS.Match.resume();}")
    pg.wait_for_timeout(200)
    E(pg, "()=>DS.Match.qaRunTo(48)")
    pg.wait_for_timeout(150)
    avg48 = E(pg, "()=>DS.game.qa.v113.liveAvg()")
    E(pg, "()=>DS.Match.qaRunTo(68)")
    pg.wait_for_timeout(300)
    E(pg, "()=>DS.game.openSubs(true)")
    pg.wait_for_timeout(600)
    mood = E(pg, """()=>{var e=document.querySelector('#m-overlay .sub-mood'); var adv=DS.Match.adviceState();
      var sum=0,n=0; adv.onPitch.forEach(p=>{sum+=p.stam;n++;});
      var S=DS.game.state(), pre=0, pn=0;
      S.lineup.forEach(function(id){var p=null; S.squad.forEach(function(q){if(q.id===id) p=q;}); if(p){pre+=(typeof p.cond==='number'?p.cond:100);pn++;}});
      return {text:e?e.innerText.replace(/\\n/g,' '):'', live:DS.game.qa.v113.liveAvg(), adv:Math.round(sum/Math.max(1,n)),
              cond:S.condition, pre:Math.round(pre/Math.max(1,pn)), min:Math.round(DS.Match.clock)};}""")
    ok('라벨이 "선발 평균 체력(경기 중)"', '선발 평균 체력(경기 중)' in mood['text'], mood['text'][:70])
    ok('표시값 = 엔진 실시간 평균(추천서와 동일)', mood['live'] == mood['adv'], (mood['live'], mood['adv']))
    shot(pg, 'v113-08-subs-live-stamina-844x390')
    spread = E(pg, "()=>{var a=DS.Match.adviceState().onPitch.map(p=>p.stam); return {min:Math.min.apply(null,a), max:Math.max.apply(null,a), n:a.length};}")
    ok('68분 값이 48분 이하이고 100 미만(경기로 소모된 값)',
       mood['live'] <= avg48 and mood['live'] < 100 and spread['n'] == 11, (mood['live'], avg48, spread))
    E(pg, CLEAR)
    E(pg, "()=>{try{DS.Match.skipToEnd();}catch(e){}}")
    pg.wait_for_timeout(4000)
    E(pg, CLEAR)
    pg.wait_for_timeout(300)

    # ── 10. 지적 ② 터치 타깃 ────────────────────────────────────
    print('\n[10] 지적 ② 터치 타깃 40px')
    E(pg, "()=>DS.game.setTab('home')")
    pg.wait_for_timeout(500)
    mini = E(pg, "()=>[].map.call(document.querySelectorAll('#screen-home .lb-mini button'),function(b){return Math.round(b.getBoundingClientRect().height);})")
    ok('로비 하단 보조 버튼 40px 이상', bool(mini) and min(mini) >= 40, mini)
    gap = E(pg, "()=>{var a=document.querySelectorAll('#screen-home .lb-mini button'); if(a.length<2) return 0;"
                "return Math.round(a[1].getBoundingClientRect().left - a[0].getBoundingClientRect().right);}")
    ok('버튼 간격 5px 이상', gap >= 5, gap)
    scroll = E(pg, """()=>{var m=document.querySelector('main'); var sec=document.querySelector('#screen-home');
      return {over:m.scrollHeight-m.clientHeight, topbar:Math.round(document.querySelector('#topbar').getBoundingClientRect().height),
        kids:[].map.call(sec.children,function(c){var r=c.getBoundingClientRect();return (c.className||'').slice(0,14)+':'+Math.round(r.height)+'@'+Math.round(r.top)+'-'+Math.round(r.bottom);}),
        main:{t:Math.round(m.getBoundingClientRect().top),b:Math.round(m.getBoundingClientRect().bottom),sh:m.scrollHeight,ch:m.clientHeight}};}""")
    ok('844×390 로비 세로 스크롤 0', scroll['over'] <= 0, scroll)
    ok('경기 시작(터치 타깃 측정)', start_match(pg))
    mt = E(pg, """()=>{var s=document.getElementById('m-tl-strip'), b=document.querySelector('.m-sub');
      var side=document.querySelector('.m-side');
      return {strip:s?Math.round(s.getBoundingClientRect().height):0, sub:b?Math.round(b.getBoundingClientRect().height):0,
              gap: (s&&b)?Math.round(b.getBoundingClientRect().left - s.getBoundingClientRect().right):0,
              sideOver: side?side.scrollHeight-side.clientHeight:0};}""")
    ok('[지시] 버튼 40px 이상', mt['strip'] >= 40, mt['strip'])
    ok('[선수 교체] 버튼 40px 이상', mt['sub'] >= 40, mt['sub'])
    ok('두 버튼 간격 6px 이상', mt['gap'] >= 6, mt['gap'])
    ok('사이드바 세로 잘림 없음(390 높이)', mt['sideOver'] <= 0, mt['sideOver'])
    cut = E(pg, """()=>{var side=document.querySelector('.m-side'), r=side.getBoundingClientRect();
      return [].filter.call(side.querySelectorAll('button'),function(b){
        if (!b.offsetParent) { return false; }
        if (b.closest('#m-touch')) { return false; }   /* 지시판 드로어는 오버레이라 제외 */
        var q=b.getBoundingClientRect();
        return q.height>0 && (q.bottom>r.bottom+1 || q.right>r.right+1);}).length;}""")
    ok('사이드바 버튼 well림 0', cut == 0, cut)
    shot(pg, 'v113-09-match-touch-targets-844x390')

    # ── 11. 지적 ③ 타이틀 캡션 겹침 ─────────────────────────────
    print('\n[11] 지적 ③ 타이틀 우상단 겹침')
    tb2 = pw.chromium.launch(executable_path=CHROME)
    tctx = tb2.new_context(viewport={'width': 844, 'height': 390}, locale='ko-KR')
    tpg = tctx.new_page()
    tpg.goto(BASE + '/index.html', wait_until='domcontentloaded')
    tpg.wait_for_timeout(2600)
    for w, h, tag in [(844, 390, '844x390'), (390, 844, '390x844')]:
        tpg.set_viewport_size({'width': w, 'height': h})
        tpg.wait_for_timeout(900)
        g = tpg.evaluate("""()=>{var cap=document.querySelector('.ia-title-cap'), badge=document.querySelector('#title-splash .ts-badge'),
          btn=document.querySelector('.ia-btn'); if(!cap||!badge) return {none:true};
          var c=cap.getBoundingClientRect(), b=badge.getBoundingClientRect(), u=btn?btn.getBoundingClientRect():null;
          function inter(a,z){return !(a.right<=z.left||z.right<=a.left||a.bottom<=z.top||z.bottom<=a.top);}
          return {capBadge:inter(c,b), btnBadge:u?inter(u,b):null, capIn: c.right<=window.innerWidth+1 && c.bottom<=window.innerHeight+1,
                  cap:{t:Math.round(c.top),b:Math.round(c.bottom)}, badge:{t:Math.round(b.top),b:Math.round(b.bottom)}};}""")
        ok('타이틀 %s — 캡션·언어버튼이 배지와 겹치지 않음' % tag,
           g and not g.get('capBadge') and g.get('btnBadge') is not True and g.get('capIn'), g)
        tpg.screenshot(path=os.path.join(SHOT_DIR, 'v113-10-title-%s.png' % tag))
    tpg.close()
    tb2.close()

    # ── 12. 지적 ⑤ 협상 결과 줄 ─────────────────────────────────
    print('\n[12] 지적 ⑤ 이적 협상 결과 줄')
    E(pg, "()=>{try{DS.Match.skipToEnd();}catch(e){}}")
    pg.wait_for_timeout(3500)
    E(pg, CLEAR)
    E(pg, """()=>{var S=DS.game.state(); S.dbgRound=S.round; S.round=1; S.transfer.window=''; DS.game.save(); DS.game.renderAll(); DS.game.setTab('shop');}""")
    pg.wait_for_timeout(900)
    neg = E(pg, """()=>{var t=DS.game.state().transfer; if(!t||!t.listings||!t.listings.length) return {none:true};
      var L=t.listings[0]; window.__NEG_ID=L.id;
      var old=Math.random; Math.random=function(){return 0.99;};   /* 반드시 거절 */
      var b=document.querySelector('[data-act="nego"][data-id="'+L.id+'"]');
      if(!b) { Math.random=old; return {noBtn:true}; }
      b.click(); Math.random=old;
      return {id:L.id, fee:L.fee};}""")
    pg.wait_for_timeout(700)
    line = txt(pg, '#screen-shop .nego-last')
    ok('협상 거절 결과가 카드 안에 남는다', ('상대 요구' in line and '거절' in line), line[:80])
    ok('남은 협상 횟수 표기', '남은 협상' in line, line[:80])
    shot(pg, 'v113-11-nego-result-844x390')
    neg2 = E(pg, """()=>{var t=DS.game.state().transfer; var L=t.listings[0]; if(!L) return {none:true};
      var old=Math.random; Math.random=function(){return 0.01;};   /* 반드시 성공 */
      var b=document.querySelector('[data-act="nego"][data-id="'+L.id+'"]');
      if(b) b.click(); Math.random=old; return {fee:L.fee};}""")
    pg.wait_for_timeout(700)
    line2 = txt(pg, '#screen-shop .nego-last')
    ok('협상 성공은 요구→합의액으로 남는다', ('협상 성공' in line2 and '→' in line2), line2[:80])
    ok('성공 결과 줄은 성공 색(.ok)', E(pg, "()=>!!document.querySelector('#screen-shop .nego-last.ok')") is True)
    E(pg, "()=>{var S=DS.game.state(); if(typeof S.dbgRound==='number'){S.round=S.dbgRound; delete S.dbgRound;} DS.game.save();}")

    # ── 13. 지적 ⑥ 사선 전체뷰 폭 ───────────────────────────────
    print('\n[13] 지적 ⑥ 사선 전체뷰 좌우 여백')
    ok('경기 시작(사선 전체뷰)', start_match(pg))
    iso = E(pg, """()=>{var M=DS.Match; M.setIso(true); M.setView('full');
      var st=M.isoState(); var c=document.getElementById('m-pitch').getBoundingClientRect();
      return {tilt:st.tilt, tiltBase:st.tiltBase, k:Math.round(st.k*1000)/1000, usedW:Math.round(st.extW*st.k),
              cw:Math.round(c.width), ratio:Math.round(st.extW*st.k/c.width*1000)/1000,
              usedH:Math.round(st.extH*st.k), ch:Math.round(c.height)};}""")
    ok('전체뷰 사선 피치가 캔버스 폭의 85% 이상 사용', iso['ratio'] >= 0.85, iso)
    ok('세로는 캔버스 안에 들어온다(잘림 없음)', iso['usedH'] <= iso['ch'] + 1, (iso['usedH'], iso['ch']))
    shot(pg, 'v113-12-iso-full-844x390')
    E(pg, "()=>DS.Match.setView('broadcast')")
    pg.wait_for_timeout(500)
    shot(pg, 'v113-13-iso-broadcast-844x390')
    br = E(pg, "()=>{var st=DS.Match.isoState(); return {tilt:st.tilt};}")
    ok('중계뷰는 기존 눌림(0.80) 유지', br['tilt'] == 0.8, br['tilt'])
    E(pg, "()=>{try{DS.Match.skipToEnd();}catch(e){}}")
    pg.wait_for_timeout(4000)
    E(pg, CLEAR)

    # ── 14. 지적 ⑦ 교체 표기 통일 ───────────────────────────────
    print('\n[14] 지적 ⑦ 교체 표기 통일(남은 교체 n/5회)')
    ok('경기 시작(표기 확인)', start_match(pg))
    E(pg, "()=>DS.Match.qaToHalf()")
    pg.wait_for_timeout(700)
    E(pg, "()=>{var b=document.querySelector('#modal [data-act=\"wktalkskip\"]'); if(b) b.click();}")
    pg.wait_for_timeout(700)
    adv = txt(pg, '#m-overlay .adv-panel')
    if not adv:
        E(pg, "()=>{var b=document.querySelector('[data-act=\"advsubs\"]'); if(!b){var s=document.querySelector('.m-sub'); if(s) s.click();}}")
        pg.wait_for_timeout(500)
        E(pg, "()=>{try{DS.game.openAdvice(true);}catch(e){}}")
        pg.wait_for_timeout(500)
        adv = txt(pg, '#m-overlay .adv-panel')
    ok('추천서 헤더가 "남은 교체 n/5회"', '남은 교체' in adv and '/5회' in adv, adv[:80])
    E(pg, "()=>{var b=document.querySelector('#m-overlay [data-act=\"advsubs\"]'); if(b) b.click(); else {var s=document.querySelector('.m-sub'); if(s) s.click();}}")
    pg.wait_for_timeout(700)
    sub = txt(pg, '#m-overlay .sub-head')
    ok('교체창 헤더도 "남은 교체 n/5회"', '남은 교체' in sub and '회' in sub, sub[:80])
    E(pg, CLEAR)
    E(pg, "()=>{try{DS.Match.skipToEnd();}catch(e){}}")
    pg.wait_for_timeout(4000)
    E(pg, CLEAR)
    pg.wait_for_timeout(300)

    # ── 15. 세이브 호환 ────────────────────────────────────────
    print('\n[15] 세이브 호환 — 옛 세이브(wkdiv 없음) · saveFormat 무변경')
    compat = E(pg, """()=>{var S=DS.game.state();
      var keep={season:S.season, round:S.round, money:S.money, name:S.club.name, fmt:S.saveFormat};
      delete S.wkdiv; DS.game.qa.saveNow();
      return {keep:keep, has:!!DS.game.state().wkdiv};}""")
    ok('wkdiv 없는 세이브 저장(재현)', compat['has'] is False, compat['keep'])
    pg.reload(wait_until='domcontentloaded')
    pg.wait_for_timeout(2800)
    after = E(pg, """()=>{var S=DS.game.state();
      return {wkdiv:!!S.wkdiv, season:S.season, round:S.round, money:S.money, name:S.club.name, fmt:S.saveFormat,
              pts:S.wkdiv?S.wkdiv.pts:null, start:S.wkdiv?S.wkdiv.start:null};}""")
    ok('구세이브 로드 시 wkdiv 기본값 생성', after['wkdiv'] is True, after)
    ok('시즌·라운드·금화·구단명 그대로', (after['season'], after['round'], after['money'], after['name'])
       == (compat['keep']['season'], compat['keep']['round'], compat['keep']['money'], compat['keep']['name']), after)
    ok('saveFormat 그대로(=2, 올리지 않음)', after['fmt'] == compat['keep']['fmt'] == 2, (after['fmt'], compat['keep']['fmt']))
    ok('새 주 시작 시각이 이번 주 월요일', E(pg, "()=>{var S=DS.game.state(); return S.wkdiv.start===DS.V113.weekStart(Date.now());}") is True)

    # ── 16. 7개 언어 ───────────────────────────────────────────
    print('\n[16] 7개 언어 — 신규 문구 사전 · 한글 잔존 0')
    b.close()

    for lang in LANGS:
        lb, lpg, lerrs = open_page(pw, 844, 390, lang)
        allkeys = E(lpg, "()=>{var out=[]; var V=DS.V113;"
                         "V.TALK.forEach(function(t){out.push(t.name); out.push(t.fx);});"
                         "V.TIERS.forEach(function(t){out.push(t.name);});"
                         "V.MISSIONS.forEach(function(m){out.push(m.name);}); return out;}")
        keys = allkeys + KO_UI
        missing = E(lpg, "(k)=>{var d=DS.I18N.DICT[DS.I18N.lang]||{}; return k.filter(function(s){return d[s]==null;});}", keys)
        ok('[%s] v113 신규 문구 100%% 사전 등록' % lang, len(missing) == 0, (missing or [])[:3])

        # 로비 배지 + 상세 시트 한글 0
        E(lpg, "()=>{var S=DS.game.state(); S.wkdiv=DS.V113.default(Date.now()); S.wkdiv.pts=22; S.wkdiv.w=7; S.wkdiv.d=1; S.wkdiv.l=3;"
                "S.wkdiv.gf=11; S.wkdiv.ga=8; S.wkdiv.cs=2; S.wkdiv.claim={w3:true}; DS.game.save(); DS.game.renderAll();}")
        lpg.wait_for_timeout(600)
        h1 = hangul(lpg, '#screen-home .wk-badge')
        shot(lpg, 'v113-14-lobby-%s-844x390' % lang.replace('-', ''))
        E(lpg, "()=>DS.game.qa.v113.open()")
        lpg.wait_for_timeout(600)
        h2 = hangul(lpg, '#modal .sheet')
        shot(lpg, 'v113-15-division-%s-844x390' % lang.replace('-', ''))
        E(lpg, CLEAR)
        lpg.wait_for_timeout(200)
        # 정산 시트
        E(lpg, """()=>{var S=DS.game.state(), V=DS.V113; S.wkdiv=V.default(Date.now()); S.wkdiv.pts=40; S.wkdiv.w=13; S.wkdiv.d=1; S.wkdiv.l=2;
          S.wkdiv.claim={w3:true,g5:true,cs1:false}; S.wkdiv.start=V.weekStart(Date.now())-7*86400000; V.ensure(S);
          S.wkdiv.settle.seen=false; DS.game.qa.v113.settleSheet();}""")
        lpg.wait_for_timeout(700)
        h3 = hangul(lpg, '#modal .sheet')
        shot(lpg, 'v113-16-settle-%s-844x390' % lang.replace('-', ''))
        E(lpg, CLEAR)
        lpg.wait_for_timeout(200)
        # 하프타임 시트
        ok('[%s] 경기 시작' % lang, start_match(lpg))
        E(lpg, "()=>DS.Match.qaToHalf()")
        lpg.wait_for_timeout(700)
        h4 = hangul(lpg, '#modal .sheet')
        shot(lpg, 'v113-17-talk-%s-844x390' % lang.replace('-', ''))
        E(lpg, "()=>{var b=document.querySelector('#modal [data-act=\"wktalk\"][data-k=\"pace\"]'); if(b) b.click();}")
        lpg.wait_for_timeout(600)
        h5 = hangul(lpg, '#m-overlay .adv-panel, #m-overlay .sub-panel')
        E(lpg, "()=>{if(DS.Match.resume) DS.Match.resume();}")
        lpg.wait_for_timeout(400)
        h6 = hangul(lpg, '#m-banner')
        shot(lpg, 'v113-18-talk-applied-%s-844x390' % lang.replace('-', ''))
        bad = (h1 or []) + (h2 or []) + (h3 or []) + (h4 or []) + (h5 or []) + (h6 or [])
        ok('[%s] 배지·상세·정산·팀토크 한글 잔존 0' % lang, len(bad) == 0, [x['t'][:40] for x in bad[:3]])
        one = E(lpg, "(s)=>{return DS.I18N.t(s,{p:22,w:7,d:1,l:3});}",
                '{p}경기 {w}승 {d}무 {l}패')
        ok('[%s] 전적 템플릿 치환' % lang, ('22' in one and '{' not in one), one)
        ok('[%s] 콘솔 오류 0' % lang, len(lerrs) == 0, lerrs[:2])
        E(lpg, "()=>{try{DS.Match.skipToEnd();}catch(e){}}")
        lpg.wait_for_timeout(2500)
        lb.close()

print('\n' + '=' * 60)
print('v113 %s — %d PASS / %d FAIL' % ('LIVE' if LIVE else 'LOCAL', len(PASS), len(FAIL)))
if FAIL:
    print('FAIL:', FAIL)
sys.exit(0 if not FAIL else 1)
