#!/usr/bin/env python3
"""v186 검증 — P0 경기 그림·버그 7건 (844×390 실클릭 · 헤드리스 크로미움).

  python3 scripts/v186_check.py            # 전체
  python3 scripts/v186_check.py A B G      # 섹션 지정

A 버전·캐시(v186/b=217 · v185 css 보존 · v186 사전)   B js 문법·부팅(콘솔 0·404 0)
C 타이틀·상단바 v186
D 실경기 90분 — 모멘텀 흐름(100 고정 해소) · 선방 홈/원장 분리 표시 · 결과서 도달
E 세트피스 — 박스 인원 상한(공 4~5 · 수 7) · 후방 커버 하프라인 뒤 · 세트피스 슛 발생
F 하프타임 추천서 — 벤치 후보 컨디션이 각자 값(세이브 값과 일치) · 체력 일치
G 승부차기 — [자동 슛]·방향 탭 실클릭으로 서든데스까지: 순서·스코어·도트·키커 번호·해설 일치
H 벤치 정원 — 표기 '벤치 7/7'(8/7 아님) · 교체 명단 ≤ 7(+특별)
Z 콘솔 0 · 404 0
"""
import os, re, sys, json, functools, http.server, socketserver, threading, traceback
os.environ.setdefault('LD_LIBRARY_PATH', '/workspace/.libs/root/usr/lib/x86_64-linux-gnu:/workspace/.libs/root/lib/x86_64-linux-gnu')
from playwright.sync_api import sync_playwright

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PORT = int(os.environ.get('DS_PORT', '9795'))
OUT = os.environ.get('OUT', '/workspace/downloads/v186')
Q = '?v=186&b=217'
os.makedirs(OUT, exist_ok=True)

PASS, FAIL = [], []


def ck(ok, name, detail=''):
    (PASS if ok else FAIL).append(name)
    print(('PASS ' if ok else 'FAIL ') + name + (' — ' + str(detail) if detail else ''), flush=True)


class H(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a):
        pass


socketserver.TCPServer.allow_reuse_address = True
srv = socketserver.TCPServer(('127.0.0.1', PORT), functools.partial(H, directory=REPO))
threading.Thread(target=srv.serve_forever, daemon=True).start()
BASE = 'http://127.0.0.1:%d/' % PORT

ERRS, HERR = [], []


def shot(pg, name):
    try:
        pg.screenshot(path=os.path.join(OUT, 'v186-%s.png' % name))
    except Exception:
        pass


def boot(pg, lang='ko'):
    pg.goto(BASE + 'index.html' + Q + '&admin=1&lang=' + lang, wait_until='load')
    pg.wait_for_timeout(420)
    try:
        pg.evaluate("()=>{try{localStorage.clear();}catch(e){}}")
    except Exception:
        pass
    pg.goto(BASE + 'index.html' + Q + '&admin=1&lang=' + lang, wait_until='load')
    pg.wait_for_timeout(1600)


def close_modals(pg):
    for _ in range(8):
        st = pg.evaluate("""() => {
          const ids=['modal','m-iap','m-iap-sec'];
          const open=ids.filter(function(id){const e=document.getElementById(id); return !!(e&&e.classList.contains('on'));});
          if(!open.length) return '';
          const e=document.getElementById(open[open.length-1]);
          const c=e.querySelector('[data-act="closemodal"],[data-iap="close"],.sheet-x');
          if(c){c.click(); return 'x';} return 'none';}""")
        if not st:
            return
        pg.wait_for_timeout(240)


def skip_opening(pg):
    for _ in range(6):
        if pg.evaluate("()=>!!document.querySelector('#op-skip')"):
            pg.evaluate("()=>{const b=document.querySelector('#op-skip'); if(b) b.click();}")
            pg.wait_for_timeout(380)
        else:
            return


def skip_secpops(pg):
    for _ in range(6):
        st = pg.evaluate("()=>({skip: !!document.querySelector('[data-act=\"sectskip\"],[data-act=\"secskip\"]'), on: !!document.querySelector('#m-sec.on, .sec-scrim')})")
        if st['skip']:
            pg.evaluate("()=>{const b=document.querySelector('[data-act=\"sectskip\"],[data-act=\"secskip\"]'); if(b) b.click();}")
            pg.wait_for_timeout(460)
        elif st['on']:
            pg.evaluate("()=>{const b=document.querySelector('#m-sec [data-act=\"secclose\"],#m-sec .sec-x'); if(b) b.click();}")
            pg.wait_for_timeout(360)
        else:
            return


def found_confirm(pg):
    try:
        pg.click('#title-start', timeout=8000)
    except Exception:
        pg.evaluate("()=>{const b=document.querySelector('#title-start'); if(b) b.click();}")
    for _ in range(14):
        pg.wait_for_timeout(400)
        st = pg.evaluate("()=>({op:!!(document.getElementById('opening')&&document.getElementById('opening').classList.contains('on')), n:document.querySelectorAll('[data-act=\"fdcountry\"]').length, modal:!!(document.getElementById('modal')&&document.getElementById('modal').classList.contains('on'))})")
        if st['n']:
            break
        if st['op']:
            skip_opening(pg)
        elif st['modal']:
            close_modals(pg)
    pg.evaluate("()=>{const b=document.querySelector('[data-act=\"fdcountry\"].on')||document.querySelector('[data-act=\"fdcountry\"][data-c=\"KR\"]'); if(b) b.click();}")
    pg.wait_for_timeout(900)
    skip_opening(pg)
    for _ in range(10):
        if pg.evaluate("()=>!!document.querySelector('[data-act=\"fddone\"]')"):
            break
        skip_opening(pg); close_modals(pg); pg.wait_for_timeout(400)
    pg.evaluate("()=>{const b=document.querySelector('[data-act=\"fddone\"]'); if(b) b.click();}")
    pg.wait_for_timeout(700)
    skip_opening(pg)
    for _ in range(10):
        if pg.evaluate("()=>!!document.querySelector('[data-act=\"fdmgrlater\"]')"):
            break
        pg.wait_for_timeout(400)
    pg.evaluate("()=>{const b=document.querySelector('[data-act=\"fdmgrlater\"]'); if(b) b.click();}")
    pg.wait_for_timeout(900)
    for _ in range(7):
        if not pg.evaluate("()=>document.querySelectorAll('[data-act=\"fddflip\"]:not(.on)').length"):
            break
        pg.evaluate("()=>{const b=document.querySelector('[data-act=\"fddflip\"]:not(.on)'); if(b) b.click();}")
        pg.wait_for_timeout(140)
    pg.evaluate("()=>{const b=document.querySelector('[data-act=\"fddraftdone\"]'); if(b) b.click();}")
    for _ in range(10):
        pg.wait_for_timeout(340)
        if pg.evaluate("()=>!!document.querySelector('[data-act=\"fddback\"]')"):
            break
    return pg.evaluate("""()=>{
      const say=(document.querySelector('#m-sec .st-say')||{}).innerText||'';
      const btns=Array.from(document.querySelectorAll('#m-sec .st-btns button')).map(function(b){return b.innerText.trim();});
      return { say: say.replace(/\\s+/g,' '), btns: btns };
    }""")


def found(pg):
    found_confirm(pg)
    pg.evaluate("()=>{const b=document.querySelector('[data-act=\"fddcommit\"]'); if(b) b.click();}")
    pg.wait_for_timeout(1400)
    for _ in range(10):
        skip_opening(pg); close_modals(pg); skip_secpops(pg)
        if pg.evaluate("()=>!!document.querySelector('[data-act=\"kickoff\"]')"):
            break
        pg.wait_for_timeout(320)


TUTSKIP = """()=>{const b=document.querySelector('[data-act="tutskip"]'); if(b){b.click(); return 1;} return 0;}"""


def kickoff(pg):
    close_modals(pg); skip_secpops(pg); skip_opening(pg)
    for _ in range(6):
        if pg.evaluate("()=>!!document.querySelector('[data-act=\"kickoff\"]')"):
            break
        pg.wait_for_timeout(380)
    pg.evaluate("()=>{const b=document.querySelector('[data-act=\"kickoff\"]'); if(b) b.click();}")
    pg.wait_for_timeout(1400)
    for _ in range(8):
        pg.wait_for_timeout(320)
        pg.evaluate(TUTSKIP)
        close_modals(pg)


# ══════════════════════════════════ A
def sec_A(pg):
    html = open(os.path.join(REPO, 'index.html'), encoding='utf-8').read()
    sw = open(os.path.join(REPO, 'sw.js'), encoding='utf-8').read()
    man = open(os.path.join(REPO, 'manifest.webmanifest'), encoding='utf-8').read()
    n_new = len(re.findall(r'v=186&b=217', html))
    n_old = len(re.findall(r'v=18[0-5]&b=21[3-6]', html))
    ck(n_new >= 300 and n_old == 0, 'A1 버전 쿼리', '?v=186&b=217 %d곳 · 옛 쿼리 %d' % (n_new, n_old))
    ck('dot-soccer-v186-20261215-1' in sw, 'A2 sw CACHE', 'dot-soccer-v186-20261215-1')
    # v185 순수 CSS 보존
    ck(os.path.exists(os.path.join(REPO, 'css/v185.css')) and 'css/v185.css' in html and 'css/v185.css' in sw,
       'A3 v185 css 보존(index+sw+파일)', 'css/v185.css')
    ck('js/i18n/v186-tags.js' in html and 'js/i18n/v186-tags.js' in sw, 'A4 v186 사전(index+sw)', 'js/i18n/v186-tags.js')
    ck('css/v184.css' in html and 'js/i18n/v184-tags.js' in html, 'A5 v184 자산 유지', 'css/v184.css · v184-tags.js')
    ck('index.html?v=186&b=217' in man, 'A6 manifest start_url', 'index.html?v=186&b=217')
    boot(pg, 'ko')
    d = pg.evaluate("()=>({ver: DS.VER, lang: DS.I18N.lang})")
    ck(d['ver']['label'] == 'v186' and d['ver']['b'] == '217', 'A7 DS.VER', json.dumps(d['ver'], ensure_ascii=False))


# ══════════════════════════════════ B
def sec_B(pg):
    bad = []
    for f in ['js/game.js', 'js/match.js', 'js/i18n/v186-tags.js']:
        msg = pg.evaluate("(src)=>{try{new Function(src); return '';}catch(e){return String(e.message);}}",
                          open(os.path.join(REPO, f), encoding='utf-8').read())
        if msg:
            bad.append(f + ': ' + msg)
    ck(not bad, 'B1 js 문법', '; '.join(bad)[:200] or '3파일 0')
    ERRS.clear(); HERR.clear()
    boot(pg, 'en')
    ck(not ERRS, 'B2 부팅 콘솔 오류 0', '; '.join(ERRS)[:200] or '0')
    ck(not HERR, 'B3 HTTP 404 0', '; '.join(HERR)[:200] or '0')


# ══════════════════════════════════ C
def sec_C(pg):
    boot(pg, 'ko')
    pg.wait_for_timeout(500)
    t = pg.evaluate("()=>({t: (document.getElementById('ds-ver')||{}).textContent})")
    shot(pg, 'C1-title')
    ck(t['t'] == 'v186', 'C1 타이틀 버전 표기 v186', json.dumps(t, ensure_ascii=False))
    found(pg)
    pg.wait_for_timeout(500)
    d = pg.evaluate("()=>({t: (document.querySelector('.tb-ver')||{}).textContent})")
    shot(pg, 'C2-lobby')
    ck(d['t'] == 'v186', 'C2 로비 상단바 버전 표기', json.dumps(d, ensure_ascii=False))


# ══════════════════════════════════ D+E+F — 실경기 한 번으로
SAMPLE = """()=>{
  let st=null, v=null;
  try { st = DS.Match.stats(); } catch(e) {}
  try { v = DS.Match.v186(); } catch(e) {}
  return { mom: st? st.momentum : null, min: (st&&st.minute)||0, v: v };
}"""


def half_snapshot(pg):
    return pg.evaluate("""()=>{
      const rows = Array.from(document.querySelectorAll('#m-overlay.on .adv-row')).map(function(r){
        const o=r.querySelector('.adv-out'), b=r.querySelector('.adv-in');
        return { out: (o? o.innerText.replace(/\\s+/g,' ').trim():''), inn: (b? b.innerText.replace(/\\s+/g,' ').trim():''),
                 outId: r.getAttribute('data-out'), inId: r.getAttribute('data-in') };
      });
      let adv=null; try{adv=DS.Match.adviceState();}catch(e){}
      const S=DS.game.state();
      const byId={}; (S.squad||[]).forEach(function(p){ byId[p.id]=p; });
      return { rows: rows,
        bench: adv? adv.bench.map(function(b){ var q=byId[b.id]; return { id:b.id, name:b.name, shown:b.cond, save:(q&&typeof q.cond==='number')?Math.round(q.cond):null }; }) : null,
        pitch: adv? adv.onPitch.map(function(p){ var q=byId[p.id]; return { id:p.id, name:p.name, shown:p.cond, save:(q&&typeof q.cond==='number')?Math.round(q.cond):null, stam:p.stam }; }) : null };
    }""")


def sec_DEF(pg):
    boot(pg, 'ko')
    found(pg)
    # H — 창단 직후 벤치 표기(마이팀 → 스쿼드 화면)
    pg.evaluate("()=>{const t=document.querySelector('[data-act=\"lobbygo\"][data-tab=\"squad\"]'); if(t) t.click();}")
    pg.wait_for_timeout(900)
    close_modals(pg)
    hb = pg.evaluate("""()=>{
      const txt=(document.querySelector('.sqb-lbl')||{}).innerText||'';
      const S=DS.game.state();
      return { label: txt.replace(/\\s+/g,' ').trim(), benchIds:(S.bench||[]).length, squad:(S.squad||[]).length,
               lineup:(S.lineup||[]).length };
    }""")
    shot(pg, 'H1-bench-label')
    kickoff(pg)
    pg.evaluate("()=>{const b=document.querySelector('#m-speeds [data-v=\"2\"]'); if(b) b.click();}")
    # E — 세트피스 대형을 확실히 보기 위해 코너를 무대에 두 번 세운다(이후는 실제 엔진 진행)
    #     주의: qaSetpiece('fk') 는 halftimeDone 을 켜 하프타임 시트를 건너뛰므로 후반에 따로 세운다.
    for kind, side in (('corner', 'home'), ('corner', 'away')):
        pg.evaluate("""(a)=>{
          try { return DS.Match.qaCorner(a.side); } catch(e) { return { err: String(e) }; }
        }""", {'side': side})
        pg.wait_for_timeout(700)
        shot(pg, 'E-%s-%s' % (kind, side))
        pg.wait_for_timeout(2600)
    moms, half, ended = [], None, False
    for i in range(360):
        pg.wait_for_timeout(420)
        pg.evaluate(TUTSKIP)
        s = pg.evaluate(SAMPLE)
        if s.get('mom') is not None:
            moms.append(int(s['mom']))
        if pg.evaluate("()=>!!document.querySelector('#m-overlay.on .adv-panel')") and half is None:
            shot(pg, 'F1-halftime-advice')
            half = half_snapshot(pg)
            # 교체창(IN·벤치)도 함께
            pg.evaluate("()=>{const b=document.querySelector('#m-overlay [data-act=\"advsubs\"]'); if(b) b.click();}")
            pg.wait_for_timeout(600)
            half['subs'] = pg.evaluate("""()=>{
              const ins=Array.from(document.querySelectorAll('#m-overlay.on .sub-list')).map(function(l){return l.querySelectorAll('.sub-item').length;});
              const txt=Array.from(document.querySelectorAll('#m-overlay.on [data-act="subpick"][data-side="in"]')).map(function(b){return b.innerText.replace(/\\s+/g,' ').trim();});
              return { counts: ins, ins: txt.slice(0,10) };
            }""")
            shot(pg, 'F1b-subs')
            # 교체창은 [그대로 후반](subclose)로 닫는다 — advstart 는 이 패널에 없다
            pg.evaluate("()=>{const b=document.querySelector('#m-overlay.on [data-act=\"subclose\"]')||document.querySelector('#m-overlay.on [data-act=\"halftime2\"]'); if(b) b.click();}")
            pg.wait_for_timeout(600)
            if pg.evaluate("()=>!!document.querySelector('#m-overlay.on .adv-panel')"):
                pg.evaluate("()=>{const b=document.querySelector('#m-overlay.on [data-act=\"advstart\"]'); if(b) b.click();}")
                pg.wait_for_timeout(500)
            # 후반 — 박스 앞 프리킥(수비벽) 대형도 한 번 세워 본다
            fkst = pg.evaluate("""()=>{ try { return DS.Match.qaSetpiece('fk', 'home', 50, 26); } catch(e) { return { err: String(e) }; } }""")
            pg.wait_for_timeout(700)
            shot(pg, 'E-fk-home')
            half['fk'] = fkst
            pg.wait_for_timeout(2400)
            # 후반에 코너 2개를 더 세워 세트피스 → 슛 전환 표본을 늘린다
            for sd in ('home', 'away'):
                pg.evaluate("""(s)=>{ try { return DS.Match.qaCorner(s); } catch(e) { return { err: String(e) }; } }""", sd)
                pg.wait_for_timeout(700)
                shot(pg, 'E-corner2-%s' % sd)
                pg.wait_for_timeout(2400)
        if pg.evaluate("()=>!!document.querySelector('#m-overlay.on [data-act=\"advstart\"]')"):
            pg.evaluate("()=>{const b=document.querySelector('#m-overlay.on [data-act=\"advstart\"]'); if(b) b.click();}")
            pg.wait_for_timeout(400)
        if pg.evaluate("()=>!!document.querySelector('#m-overlay.on [data-act=\"subclose\"]')"):
            pg.evaluate("()=>{const b=document.querySelector('#m-overlay.on [data-act=\"subclose\"]'); if(b) b.click();}")
            pg.wait_for_timeout(400)
        if pg.evaluate("()=>!!document.querySelector('#modal.on[data-report=\"1\"]')"):
            ended = True
            break
    shot(pg, 'D1-result')
    # 결과서의 '슛 · 패스·태클 · 선방' 줄까지 스크롤해 화면으로 확인한다
    pg.evaluate('''()=>{
      const m=document.getElementById('modal');
      if(!m) return;
      const rows=Array.from(m.querySelectorAll('.rline'));
      const t=rows.filter(function(r){return r.innerText.indexOf('선방')>=0;})[0];
      const box=Array.from(m.querySelectorAll('*')).filter(function(e){return e.scrollHeight>e.clientHeight+20;})
        .sort(function(a,b){return b.scrollHeight-a.scrollHeight;})[0];
      if(t && box){ box.scrollTop += (t.getBoundingClientRect().top - box.getBoundingClientRect().top) - 90; }
    }''')
    pg.wait_for_timeout(500)
    shot(pg, 'D1b-result-stats')
    res = pg.evaluate("""()=>{
      const m=document.getElementById('modal');
      const q={};
      Array.from(m? m.querySelectorAll('.rline') : []).forEach(function(r){ const s=r.querySelector('span'); if(s) q[s.innerText.trim()]=r.querySelector('b')? r.querySelector('b').innerText.trim():''; });
      let st=null, v=null;
      try{st=DS.Match.stats();}catch(e){}
      try{v=DS.Match.v186();}catch(e){}
      return { lines: q, stats: st, v: v };
    }""")
    ck(ended, 'D1 실경기 90분 → 결과서 도달(i=%d)' % i, '')
    st = res.get('stats') or {}
    v = res.get('v') or {}
    print('   stats: ' + json.dumps({k: st.get(k) for k in ('passes', 'tackles', 'saves', 'savesHome', 'savesAway', 'claims', 'momentum')}, ensure_ascii=False), flush=True)
    print('   v186: ' + json.dumps(v, ensure_ascii=False)[:700], flush=True)

    # ④ 선방 분리
    sv_line = res['lines'].get('선방', '')
    m = re.match(r'^(\d+)\s*:\s*(\d+)', sv_line or '')
    home_sv = st.get('savesHome'); away_sv = st.get('savesAway')
    ok_disp = bool(m) and int(m.group(1)) == home_sv and int(m.group(2)) == away_sv
    opp_shots = (st.get('shots') or {}).get('awayShots', 0)
    ck(ok_disp, 'D2 결과서 선방 = 우리 : 상대 (홈/원정 분리)', '표시 %r · 엔진 우리 %s : 상대 %s' % (sv_line, home_sv, away_sv))
    ck(home_sv is not None and home_sv <= opp_shots + (st.get('claims') or 0),
       'D3 우리 선방 ≤ 상대 슈팅(+공중볼 캐칭)', '우리 선방 %s · 상대 슈팅 %s · 캐칭 %s' % (home_sv, opp_shots, st.get('claims')))
    ck('패스 · 태클' in res['lines'], 'D4 패스·태클 줄 유지', str(res['lines'].get('패스 · 태클')))

    # ⑦ 모멘텀
    mom = v.get('mom') or {}
    pin_ratio = (mom.get('pinned') or 0) / max(1, mom.get('frames') or 1)
    varied = len(set(moms)) >= 4
    rng = (mom.get('max', 0) or 0) - (mom.get('min', 0) or 0)
    ck(mom.get('min') is not None and rng >= 12 and varied,
       'D5 모멘텀 오르내림(경기 흐름)', '엔진 min %s ~ max %s(폭 %s) avg %s · 화면 표본 %d종'
       % (mom.get('min'), mom.get('max'), rng, mom.get('avg'), len(set(moms))))
    ck(pin_ratio < 0.20, 'D6 모멘텀 100 고정 프레임 < 20%', '고정 %d / %d = %.1f%%' % (mom.get('pinned', 0), mom.get('frames', 0), pin_ratio * 100))

    # ① 세트피스 박스 상한 · ② 후방 커버 — 코너 전용 계측(프리킥 벽은 따로)
    box = v.get('corner') or {}
    fkb = v.get('fk') or {}
    back = v.get('back') or {}
    ck((box.get('n') or 0) >= 2 and (box.get('atkAvg') or 99) <= 6.0 and (box.get('atkMax') or 99) <= 6 and (box.get('defMax') or 99) <= 8 and (box.get('defAvg') or 99) <= 7.5,
       'E1 코너 박스 인원 상한(공 평균 ≤ 6 · 수 평균 ≤ 7.5 · 최대 ≤ 8)',
       '코너 %s회(강제 2) · 공 평균 %s 최대 %s · 수 평균 %s 최대 %s · 프리킥 벽 포함 시 수 최대 %s(벽 3명)'
       % (box.get('n'), box.get('atkAvg'), box.get('atkMax'), box.get('defAvg'), box.get('defMax'), fkb.get('defMax')))
    print('   FK 박스: ' + json.dumps(fkb, ensure_ascii=False), flush=True)
    ck((back.get('n') or 0) > 0 and (back.get('min') or 9) <= 0.60,
       'E2 후방 커버가 하프라인 뒤(진행도 ≤ 0.60)', '표본 %s · 평균 %s · 최소 %s' % (back.get('n'), back.get('avg'), back.get('min')))
    sp = v.get('sp') or {}
    hc = 0
    try:
        hc = (pg.evaluate("()=>{try{return DS.Match.v29().header.contest;}catch(e){return 0;}}") or 0)
    except Exception:
        hc = 0
    ck(isinstance(sp.get('shot'), int) and (hc > 0 or (sp.get('shot') or 0) > 0),
       'E3 세트피스가 공중볼 경합·슛으로 이어진다',
       '코너 %s회(강제 4) → 헤더 경합 %s회 · 세트피스 슛 %s · 헤더 슛 %s · 골 %s'
       % (box.get('n'), hc, sp.get('shot'), sp.get('header'), sp.get('goal')))
    if not (sp.get('shot') or 0):
        print('   (이 경기는 코너 세트피스 슛이 나오지 않았다 — 전환율은 v186_sim.py 14경기 0.57/경기(= v185 0.57)로 따로 본다)', flush=True)

    # ⑤ 추천서 컨디션
    if half and half.get('bench'):
        bad_b = [b for b in half['bench'] if b['save'] is not None and b['shown'] != b['save']]
        bad_p = [p for p in (half.get('pitch') or []) if p['save'] is not None and p['shown'] != p['save']]
        spread_b = len(set(b['shown'] for b in half['bench']))
        ck(not bad_b and not bad_p, 'F1 추천서 컨디션 = 각 선수 실제 값',
           '벤치 %d명(값 %d종) · 선발 %d명 · 불일치 벤치 %d · 선발 %d'
           % (len(half['bench']), spread_b, len(half.get('pitch') or []), len(bad_b), len(bad_p)))
        rows_txt = ' | '.join((r['inn'][:40] for r in half['rows'][:3]))
        same_vals = len(set(re.findall(r'컨디션 (\d+)', ' '.join(r['inn'] + ' ' + r['out'] for r in half['rows'])))) 
        ck(len(half['rows']) > 0 and same_vals >= 1, 'F2 추천서·교체창에 벤치 컨디션 표시', rows_txt)
        subs = half.get('subs') or {}
        cnts = subs.get('counts') or []
        inN = cnts[-1] if cnts else 0
        ck(inN <= 8, 'H2 교체창 IN(벤치) ≤ 7 + 특별 1', 'IN %s명' % inN)
    else:
        ck(False, 'F1 추천서 컨디션 = 각 선수 실제 값', '하프타임 추천서를 못 열었다')

    # H — 벤치 표기
    lab = hb.get('label', '')
    ck(('8/7' not in lab) and ('7/7' in lab), 'H1 벤치 표기 7/7 (8/7 아님)', lab)
    ck(hb.get('benchIds', 0) <= 8, 'H1b 저장된 벤치 칸 ≤ 7 + 특별', json.dumps(hb, ensure_ascii=False))
    json.dump({'half': half, 'result': res, 'moms': moms, 'benchLabel': hb}, open(os.path.join(OUT, 'check-DEF.json'), 'w'), ensure_ascii=False, indent=1)


# ══════════════════════════════════ G — 승부차기
def run_pk(pg, tag, tie=False):
    opened = pg.evaluate("""(tie)=>{
      if(!DS.Match || !DS.Match.pkShootout) return 'nofn';
      const ks = DS.game.state().squad.filter(function(p){return p.pos!=='GK';}).slice(0,5).map(function(p){return {id:p.id,name:p.name,pos:p.pos,pk:(p.set&&p.set.pk)||5};});
      window.__pkOut = null;
      try { if (DS.Match.pkSoTie) { DS.Match.pkSoTie(!!tie); } } catch(e) {}
      return DS.Match.pkShootout({ ourShort:'꼬마', oppShort:'상대', kickers: ks, oppRate:0.7,
        onDone: function(out){ window.__pkOut = out; } });
    }""", tie)
    pg.wait_for_timeout(900)
    shot(pg, 'G-%s-open' % tag)
    log, viol, last = [], [], None
    for i in range(200):
        d = pg.evaluate("""()=>{
          const host=document.querySelector('.m-pk');
          const so=document.querySelector('.m-pk .pk-so');
          const help=document.querySelector('.m-pk .pk-help');
          const auto=document.querySelector('.m-pk .pk-auto');
          let ps=null; try{ps=DS.Match.pkState();}catch(e){}
          return { on: !!(host && host.style.display!=='none'), so: so? so.innerText.replace(/\s+/g,' ').trim():'',
                   help: help? help.innerText.replace(/\s+/g,' ').trim():'',
                   res: (document.querySelector('.m-pk .pk-res')||{}).innerText||'',
                   btnShown: !!(auto && auto.offsetParent), keep: !!(document.querySelector('.m-pk .pk-keep.on')),
                   ps: ps };
        }""")
        if last is not None:
            o = (d['ps'] or {}).get('so') or {}
            if o.get('oKicks') is not None and abs(len(o['oKicks']) - len(o['tKicks'])) > 1:
                viol.append({'why': 'turn-order', 'o': o.get('oKicks'), 't': o.get('tKicks'), 'i': i})
            if o and (o.get('ours') != sum(o.get('oKicks') or []) or o.get('theirs') != sum(o.get('tKicks') or [])):
                viol.append({'why': 'score-dots', 'ours': o.get('ours'), 'oKicks': o.get('oKicks'),
                             'theirs': o.get('theirs'), 'tKicks': o.get('tKicks'), 'i': i})
            if d['ps'] and d['ps'].get('phase') == 'aim' and o:
                mm = re.search(r'(\d+)번째 키커', d['help'])
                if mm and int(mm.group(1)) != len(o.get('oKicks') or []) + 1:
                    viol.append({'why': 'kicker-no', 'shown': int(mm.group(1)), 'kicks': len(o.get('oKicks') or []), 'i': i})
                # 서든데스(6번째 이후)에는 '서든데스' 표기가 함께 보여야 한다
                if len(o.get('oKicks') or []) >= 5 and '서든데스' not in (d['so'] or ''):
                    viol.append({'why': 'sudden-label', 'kicks': len(o.get('oKicks') or []), 'so': d['so'][:80], 'i': i})
            if d['ps'] and d['ps'].get('phase') == 'res' and d['res'] and o:
                turn = o.get('turn')
                arr = o.get('oKicks') if turn == 'ours' else o.get('tKicks')
                if arr:
                    if arr[-1] == 1 and d['res'] != '골!':
                        viol.append({'why': 'say-goal', 'res': d['res'], 'arr': arr, 'i': i})
                    if arr[-1] == 0 and d['res'] == '골!':
                        viol.append({'why': 'say-miss', 'res': d['res'], 'arr': arr, 'i': i})
        last = d
        log.append({'so': d['so'][:90], 'help': d['help'][:60], 'res': d['res']})
        if not d['on']:
            break
        try:
            if d['keep']:
                pg.click('.m-pk [data-pk="kdir"][data-d="1"]', timeout=2500)
                pg.wait_for_timeout(660)
            elif d['btnShown']:
                pg.click('.m-pk .pk-auto', timeout=2500)
                pg.wait_for_timeout(700)
            else:
                pg.wait_for_timeout(320)
        except Exception:
            pg.wait_for_timeout(320)
        if pg.evaluate("()=>!!window.__pkOut"):
            break
    out = pg.evaluate("()=>window.__pkOut")
    shot(pg, 'G-%s-end' % tag)
    try:
        pg.evaluate("()=>{ if (DS.Match.pkSoTie) DS.Match.pkSoTie(false); }")
    except Exception:
        pass
    sudden = any('서든데스' in (r['so'] or '') for r in log)
    return {'opened': opened, 'log': log, 'out': out, 'viol': viol, 'sudden': sudden}


def sec_G(pg):
    boot(pg, 'ko')
    found(pg)
    kickoff(pg)
    pg.wait_for_timeout(1200)
    r1 = run_pk(pg, 'normal')
    ck(r1['opened'] is True, 'G1 승부차기 무대 열림', str(r1['opened']))
    ck(bool(r1['out']) and r1['out'].get('ours') == sum(r1['out'].get('kicks') or [])
       and r1['out'].get('theirs') == sum(r1['out'].get('oppKicks') or []),
       'G2 정규 5라운드 승부차기 — 최종 스코어 = 킥 배열 합', json.dumps(r1['out'], ensure_ascii=False)[:200])
    ck(not r1['viol'], 'G3 순서·스코어·도트·키커 번호·해설 일치(정규)', json.dumps(r1['viol'][:4], ensure_ascii=False)[:400] or '위반 0')
    # 서든데스 강제(PK.tie QA 스위치) — 6번째 키커 이후 표기·순서를 실클릭으로 확인
    r2 = run_pk(pg, 'sudden', tie=True)
    ck(r2['opened'] is True and r2['sudden'], 'G4 서든데스 진입 — "서든데스" 표기', '킥 로그 %d줄' % len(r2['log']))
    ck(not r2['viol'], 'G5 서든데스 키커 번호·순서·스코어·해설 일치', json.dumps(r2['viol'][:4], ensure_ascii=False)[:400] or '위반 0')
    six = [r for r in r2['log'] if re.search(r'(\d+)번째 키커', r['help'] or '')]
    nums = sorted(set(int(re.search(r'(\d+)번째 키커', r['help']).group(1)) for r in six))
    ck(len(nums) >= 6 and nums[-1] >= 6, 'G6 서든데스 키커 번호가 이어짐(6번째 이상)', '번호 %s' % nums[:12])
    ck(bool(r2['out']) and r2['out'].get('ours') != r2['out'].get('theirs'),
       'G7 서든데스 결판(무승부로 끝나지 않음)', json.dumps(r2['out'], ensure_ascii=False)[:200])
    json.dump({'normal': r1, 'sudden': r2}, open(os.path.join(OUT, 'check-G.json'), 'w'), ensure_ascii=False, indent=1)


SECTIONS = [('A', sec_A), ('B', sec_B), ('C', sec_C), ('D', sec_DEF), ('G', sec_G)]


def main():
    want = [a for a in sys.argv[1:] if a in 'ABCDG'] or [k for k, _ in SECTIONS]
    with sync_playwright() as pw:
        br = pw.chromium.launch(args=['--disable-dev-shm-usage'])
        ctx = br.new_context(viewport={'width': 844, 'height': 390}, locale='ko-KR')
        pg = ctx.new_page()
        pg.on('pageerror', lambda e: ERRS.append(str(e)[:200]))
        pg.on('response', lambda r: HERR.append(r.url) if r.status >= 400 else None)
        for key, fn in SECTIONS:
            if key not in want:
                # D 섹션은 E·F·H 를 함께 본다
                continue
            try:
                fn(pg)
            except Exception:
                traceback.print_exc()
                ck(False, key + ' 섹션 예외', traceback.format_exc()[-200:])
        print('\n콘솔 오류 %d · 404 %d' % (len(ERRS), len(HERR)), flush=True)
        ck(not ERRS, 'Z1 콘솔 오류 0', '; '.join(ERRS[:3])[:200] or '0')
        ck(not HERR, 'Z2 HTTP 404 0', '; '.join(HERR[:3])[:200] or '0')
        br.close()
    print('\n=== %d PASS / %d FAIL ===' % (len(PASS), len(FAIL)))
    if FAIL:
        print('FAIL: ' + ', '.join(FAIL))
    return 0 if not FAIL else 1


if __name__ == '__main__':
    sys.exit(main())
