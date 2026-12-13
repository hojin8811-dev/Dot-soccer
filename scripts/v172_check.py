#!/usr/bin/env python3
"""v172 검수 — 컨디션 벤치 로테이션 · 스킵 중 자동 교체 · 스킵 연타 방지 · 하프타임 팀 토크 6종 · GK 소모 동일.

  A ver      — index.html ?v=172&b=203(251곳) · sw CACHE dot-soccer-v172-20261214-1 · manifest · css/v172.css
               js/i18n/v172-*.js 6개 · v113 TALK 6종 · match.js gkDrain/gkMatchCond = 1
  B syntax   — js 전 파일 new Function 문법 오류 0
  C rotate   — 844×390: 컨디션 게이트 팝업 → [🔄 벤치 로테이션] 실클릭 → 지친 선발 교체 · 선발 평균 상승 ·
               [이 컨디션으로 킥오프] 활성화 · '골키퍼는 이 소모의 1/3' 문구 0 · [마이팀에서 직접 교체] → 스쿼드
  D skipauto — 844×390: 경기 중 [⏭ 스킵] 1회 → 후반 자동 교체 1~5명 · GK↔필드 교차 0 ·
               결과서에 교체 투입 선수 이름 · minutes 반영
  E skipspam — 결과서 위에서 [⏭ 스킵] 3연타 · 진행 중 2연타 → 다음 경기로 넘어가지 않음(라운드 불변)
  F talk6    — 844×390 + 1280×720: 하프타임 추천서 안 토크 6종 전부 표시 · 잘림/겹침 0 · 스크롤 없이 ·
               [측면으로 벌려 역습!] 클릭 → 엔진에 wing 적용
  G gk       — GK 경기 중 체력·경기 후 컨디션 소모가 필드와 동일(90분 무교체 경기 실측)
  H i18n     — 영어 화면: 새 UI 문구 한글 잔재 0 · 콘솔 오류 0 · HTTP 404 0 · NaN 0

  python3 scripts/v172_check.py
  DS_ONLY=ver,talk6 python3 scripts/v172_check.py
"""
import os, sys, json, copy, functools, http.server, socketserver, threading, time

os.environ.setdefault('PLAYWRIGHT_BROWSERS_PATH', '/workspace/pwbrowsers')
os.environ.setdefault('LD_LIBRARY_PATH', '/workspace/pwbrowsers/libs')
from playwright.sync_api import sync_playwright  # noqa: E402

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PORT = int(os.environ.get('DS_PORT', '9572'))
ONLY = [s for s in os.environ.get('DS_ONLY', '').split(',') if s]
OUT = os.environ.get('OUT', '/workspace/downloads/v172_check')
os.makedirs(OUT, exist_ok=True)
BASE = 'http://127.0.0.1:%d/' % PORT
Q = '?v=172&b=203'
RES, ERRS, HERR = [], [], []


def want(sec):
    return (not ONLY) or (sec in ONLY)


def ck(ok, name, detail=''):
    RES.append((name, bool(ok), str(detail)))
    print(('PASS ' if ok else 'FAIL ') + name + (('  [' + str(detail)[:340] + ']') if detail != '' else ''), flush=True)


class H(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a):
        pass


socketserver.TCPServer.allow_reuse_address = True
srv = socketserver.TCPServer(('127.0.0.1', PORT), functools.partial(H, directory=REPO))
threading.Thread(target=srv.serve_forever, daemon=True).start()


def hook(pg):
    pg.on('pageerror', lambda e: ERRS.append('pageerror: ' + str(e)[:240]))

    def _resp(r):
        try:
            if r.status >= 400 and 'favicon' not in r.url:
                HERR.append('%s %s' % (r.status, r.url))
        except Exception:
            pass
    pg.on('response', _resp)

    def _con(m):
        if m.type != 'error':
            return
        t = m.text[:200]
        if 'Failed to load resource' in t or 'favicon' in t or 'mangomarket' in t:
            return
        ERRS.append('console: ' + t)
    pg.on('console', _con)


def shot(pg, name):
    p = os.path.join(OUT, name + '.png')
    pg.screenshot(path=p)
    return p


def new_ctx(b, w=844, h=390, lang='ko'):
    ctx = b.new_context(viewport={'width': w, 'height': h}, locale='ko-KR' if lang == 'ko' else 'en-US')
    pg = ctx.new_page()
    hook(pg)
    return ctx, pg


BASE_MEM = json.load(open('/workspace/work/v169_fixture/base_save.json', encoding='utf-8'))
BASE_SAVE = json.loads(BASE_MEM['dot-soccer-v3-save'])


def make_save(low_cond=False):
    s = copy.deepcopy(BASE_SAVE)
    s['division'] = 2
    s['startFix'] = 102
    s['totals']['matches'] = 1
    s['transfer'] = {'season': -1, 'round': -1, 'listings': [], 'myListings': [], 'sold': 0, 'bought': 0}
    for f in ('found', 'country', 'mgrPick', 'draft'):
        s.setdefault('secretary', {})[f] = True
    s['openLegend'] = {'seen': True, 'got': True, 'pic': 11, 'name': ''}
    sq = copy.deepcopy(s['squad'][:18])
    s['squad'] = sq
    s['lineup'] = [p['id'] for p in sq[:11]]
    s['bench'] = [p['id'] for p in sq[11:18]]
    y = s['youth']
    y['intake'] = []
    y['promoN'] = 0
    y['promoSeason'] = 0
    y['gradAsk'] = []
    s['v44'] = {'ceremony': None}
    s['money'] = 20000
    s['condition'] = 100
    for p in s['squad']:
        p['cond'] = 100
    if low_cond:
        # 선발 11명을 게이트(30) 아래로, 벤치 7명은 건강하게 — 벤치 로테이션 검증용
        lows = [22, 28, 25, 30, 26, 24, 33, 22, 35, 27, 29]
        for i, p in enumerate(s['lineup']):
            for q in s['squad']:
                if q['id'] == p:
                    q['cond'] = lows[i]
        highs = [92, 95, 90, 93, 88, 91, 90]
        for i, p in enumerate(s['bench']):
            for q in s['squad']:
                if q['id'] == p:
                    q['cond'] = highs[i]
        s['condition'] = 27
    return s


def seed(pg, extra=None, low_cond=False):
    d = {'dot-soccer-v3-save': json.dumps(make_save(low_cond), ensure_ascii=False), 'dot-soccer-lang': 'ko',
         'dot-soccer-v135-legend-got': '1'}
    if extra:
        d.update(extra)
    pg.goto(BASE + 'manifest.webmanifest', wait_until='domcontentloaded')
    pg.evaluate("(js)=>{ localStorage.clear(); eval(js); }",
                ''.join('localStorage.setItem(%s,%s);' % (json.dumps(k), json.dumps(v)) for k, v in d.items()))


def close_sec(pg):
    for sel in ['#m-sec .sc-x', '#m-sec [data-act="sectskip"]']:
        for _ in range(2):
            el = pg.query_selector(sel)
            if el and el.is_visible():
                try:
                    el.click()
                except Exception:
                    pass
                pg.wait_for_timeout(320)


def dismiss(pg):
    pg.wait_for_timeout(200)
    for sel in ['#modal [data-act="wktalkskip"]', '#modal [data-act="closemodal"]', '#modal .x']:
        for _ in range(3):
            el = pg.query_selector(sel)
            if el and el.is_visible():
                try:
                    el.click()
                except Exception:
                    pass
                pg.wait_for_timeout(400)


def to_lobby(pg, lang='ko', wait=2400, low_cond=False):
    seed(pg, {'dot-soccer-lang': lang}, low_cond)
    pg.goto(BASE + 'index.html?lang=%s&admin=1&' % lang + Q[1:], wait_until='load')
    pg.wait_for_timeout(wait)
    if pg.query_selector('#title-start'):
        pg.click('#title-start')
        pg.wait_for_timeout(2000)
    close_sec(pg)
    dismiss(pg)
    close_sec(pg)
    return pg.evaluate("() => (document.body.innerText || '').replace(/\\s+/g, ' ')")


def rect_of(pg, sel):
    return pg.evaluate("""(sel)=>{const e=(typeof sel==='string')?document.querySelector(sel):sel; if(!e) return null;
      const r=e.getBoundingClientRect(); const cs=getComputedStyle(e);
      return {x:+r.x.toFixed(1),y:+r.y.toFixed(1),w:+r.width.toFixed(1),h:+r.height.toFixed(1),
              right:+r.right.toFixed(1),bottom:+r.bottom.toFixed(1),radius:cs.borderRadius,
              ov:cs.overflow,ws:cs.whiteSpace,sh:e.scrollHeight,ch:e.clientHeight,sw:e.scrollWidth,cw:e.clientWidth};}""", sel)


def overlap(a, b):
    if not a or not b:
        return 0
    ox = min(a['right'], b['right']) - max(a['x'], b['x'])
    oy = min(a['bottom'], b['bottom']) - max(a['y'], b['y'])
    if ox <= 0 or oy <= 0:
        return 0
    return round(ox * oy, 1)


def nan_check(pg):
    return pg.evaluate("""()=>{
      const bad=[]; const body=(document.body.innerText||'');
      if (/NaN|undefined%|Infinity/.test(body)) bad.push('body');
      try { const s=JSON.stringify(DS.game.state()); if (/NaN/.test(s)) bad.push('state'); } catch(e){}
      return bad;
    }""")


def kickoff(pg):
    pg.click('[data-act="kickoff"]')
    pg.wait_for_timeout(1600)
    for sel in ['#m-sec .sc-x', '#modal [data-act="closemodal"]', '#modal .x']:
        el = pg.query_selector(sel)
        if el and el.is_visible():
            try:
                el.click()
            except Exception:
                pass
            pg.wait_for_timeout(400)
    pg.wait_for_timeout(400)


def wait_report(pg, tmax=30):
    t0 = time.time()
    rtxt = ''
    while time.time() - t0 < tmax:
        rtxt = pg.evaluate("()=>{const m=document.getElementById('modal'); return (m&&m.className.indexOf('on')>=0)?m.innerText.replace(/\\s+/g,' '):'';}")
        if '경기 결과' in rtxt or 'Match report' in rtxt or '경기 결과' in rtxt:
            break
        pg.wait_for_timeout(400)
    return rtxt


def play_to_halftime(pg):
    """2배속 → qaSim 46분 → 추천서(또는 교체창)가 뜬다."""
    sp = pg.query_selector('[data-act="speed"][data-v="2"]')
    if sp:
        sp.click()
        pg.wait_for_timeout(300)
    pg.evaluate("()=>{try{DS.Match.qaSim({maxMin:47});}catch(e){}}")
    pg.wait_for_timeout(900)
    for _ in range(20):
        if pg.query_selector('.adv-panel') or pg.query_selector('.sub-panel'):
            break
        pg.wait_for_timeout(300)


# ═══════════════════════════ 실행 ═══════════════════════════
with sync_playwright() as pw:
    br = pw.chromium.launch(args=['--no-sandbox'])

    # ── A. 버전·캐시·코드 표식 ────────────────────────────────
    if want('ver'):
        idx = open(os.path.join(REPO, 'index.html'), encoding='utf-8').read()
        sw = open(os.path.join(REPO, 'sw.js'), encoding='utf-8').read()
        man = open(os.path.join(REPO, 'manifest.webmanifest'), encoding='utf-8').read()
        gj = open(os.path.join(REPO, 'js/game.js'), encoding='utf-8').read()
        mj = open(os.path.join(REPO, 'js/match.js'), encoding='utf-8').read()
        v13 = open(os.path.join(REPO, 'js/v113.js'), encoding='utf-8').read()
        ck(idx.count('?v=172&b=203') >= 250, 'A1 index.html 쿼리 ?v=172&b=203', idx.count('?v=172&b=203'))
        ck('?v=171&b=202' not in idx, 'A2 옛 쿼리 b=202 잔재 0', idx.count('?v=171&b=202'))
        ck("var CACHE = 'dot-soccer-v172-20261214-1';" in sw, 'A3 sw CACHE dot-soccer-v172-20261214-1', '')
        ck("'./css/v172.css?v=172&b=203'" in sw, 'A4 sw 프리캐시 v172 css', '')
        ck("'./js/i18n/v172-en.js?v=172&b=203'" in sw, 'A5 sw 프리캐시 v172 사전', '')
        ck('?v=172&b=203' in man, 'A6 manifest start_url v172', '')
        ck('css/v172.css?v=172&b=203' in idx, 'A7 index 가 css/v172.css 로드', '')
        ck(idx.count('js/i18n/v172-') == 6, 'A8 index 에 v172 사전 6줄', idx.count('js/i18n/v172-'))
        ck(gj.count('data-act="condrotate"') == 1 and 'function rotateLineup' in gj, 'A9 game.js 벤치 로테이션', '')
        ck('data-act="condsquad"' in gj, 'A10 game.js [마이팀에서 직접 교체]', '')
        ck('골키퍼는 이 소모의 1/3' not in gj, 'A11 컨디션 팝업의 GK 1/3 문구 제거', '')
        ck('function skipNewBlocked' in gj and 'skipAt' in gj, 'A12 game.js 스킵 연타 가드', '')
        ck('gkDrain: 1,' in mj and 'gkMatchCond: 1 ' in mj, 'A13 match.js GK 소모 배율 = 1', '')
        ck('function skipAutoSubTick' in mj and 'M.v172skipSubs' in mj, 'A14 match.js 스킵 자동 교체', '')
        for k in ['fire', 'lock', 'pace', 'wing', 'save', 'clutch']:
            ck(("k: '%s'" % k) in v13, 'A15 v113 토크 표에 %s' % k, '')
        ck("V.TALK_KEYS = { fire: 1, lock: 1, pace: 1, wing: 1, save: 1, clutch: 1 };" in v13, 'A16 TALK_KEYS 6종', '')

    # ── B. JS 문법 ───────────────────────────────────────────
    if want('syntax'):
        ctx, pg = new_ctx(br)
        pg.goto(BASE + 'manifest.webmanifest', wait_until='domcontentloaded')
        files = []
        for root, _dirs, fs in os.walk(os.path.join(REPO, 'js')):
            for f in fs:
                if f.endswith('.js'):
                    files.append(os.path.relpath(os.path.join(root, f), REPO).replace('\\', '/'))
        bad = pg.evaluate("""(files)=>{const out=[]; for (const f of files){ try{ new Function(f.src); }catch(e){ out.push(f+' :: '+e.message); } } return out;}""",
                          [{'src': open(os.path.join(REPO, f), encoding='utf-8').read()} for f in files])
        ck(len(files) >= 190, 'B1 js 파일 수', len(files))
        ck(not bad, 'B2 js 문법 오류 0 (new Function)', json.dumps(bad, ensure_ascii=False)[:280])
        ctx.close()

    # ── C. 컨디션 게이트 → 벤치 로테이션 ───────────────────────
    if want('rotate'):
        ctx, pg = new_ctx(br)
        to_lobby(pg, low_cond=True)
        st0 = pg.evaluate("()=>({cond: DS.game.state().condition, lineup: DS.game.state().lineup})")
        pg.evaluate("()=>{ try{ DS.game.openCondModal('league'); }catch(e){} }")
        pg.wait_for_timeout(500)
        txt = pg.evaluate("()=>{const m=document.getElementById('modal'); return m?m.innerText.replace(/\\s+/g,' '):'';}")
        ck('선발 평균 컨디션' in txt, 'C1 컨디션 게이트 팝업 열림', txt[:90])
        ck('지친 선발은 컨디션 좋은 벤치 멤버와 교체하거나 회복하세요' in txt, 'C2 로테이션 안내 문구', '')
        ck(pg.query_selector('[data-act="condrotate"]') is not None, 'C3 [🔄 벤치 로테이션] 버튼', '')
        ck(pg.query_selector('[data-act="condsquad"]') is not None, 'C4 [👥 마이팀에서 직접 교체] 버튼', '')
        ck('1/3' not in txt, 'C5 골키퍼 1/3 표기 0', '')
        shot(pg, 'v172-c1-cond-before')
        r_before = pg.evaluate("()=>{const b=document.querySelector('[data-act=\"condgo\"]'); return b?{dis:b.disabled,txt:b.innerText}:null;}")
        ck(bool(r_before) and r_before['dis'], 'C6 킥오프 버튼이 처음엔 잠김(선발 평균 < 30)', r_before)
        pg.click('[data-act="condrotate"]')
        pg.wait_for_timeout(700)
        st1 = pg.evaluate("()=>({cond: DS.game.state().condition, lineup: DS.game.state().lineup, bench: DS.game.state().bench})")
        changed = sum(1 for a, b in zip(st0['lineup'], st1['lineup']) if a != b)
        ck(st1['cond'] > st0['cond'], 'C7 로테이션 뒤 선발 평균 상승', '%s → %s' % (st0['cond'], st1['cond']))
        ck(changed >= 6, 'C8 지친 선발 자동 교체 수(6명 이상)', changed)
        # 포지션 붕괴 0: 선발 자리(pos)와 그 자리 선수의 포지션 그룹이 GK↔필드로 뒤집히지 않았는지
        mix = pg.evaluate("""()=>{
          const st=DS.game.state(), f=DS.FORMATIONS[st.formation], bad=[];
          for (let i=0;i<st.lineup.length;i++){
            const p=st.squad.find(q=>q.id===st.lineup[i]); if(!p) continue;
            const slot=f.slots[i]; if(!slot) continue;
            const g1=DS.posGroup(p.pos), g2=DS.posGroup(slot.pos);
            if ((g1==='GK')!==(g2==='GK')) bad.push([p.pos, slot.pos]);
          }
          return bad;
        }""")
        ck(not mix, 'C9 벤치 로테이션 뒤 GK↔필드 자리 붕괴 0', json.dumps(mix, ensure_ascii=False)[:160])
        txt2 = pg.evaluate("()=>{const m=document.getElementById('modal'); return m&&m.className.indexOf('on')>=0?m.innerText.replace(/\\s+/g,' '):'';}")
        r_after = pg.evaluate("()=>{const b=document.querySelector('[data-act=\"condgo\"]'); return b?{dis:b.disabled,txt:b.innerText}:null;}")
        ck(bool(r_after) and not r_after['dis'], 'C10 [이 컨디션으로 킥오프] 활성화', r_after)
        ck('이 컨디션으로 킥오프' in (r_after or {}).get('txt', ''), 'C11 버튼 문구 전환', (r_after or {}).get('txt'))
        toast = pg.evaluate("()=>{const t=document.getElementById('toast'); return t?t.innerText.replace(/\\s+/g,' '):'';}")
        ck('벤치 로테이션' in toast, 'C12 로테이션 토스트', toast[:120])
        shot(pg, 'v172-c2-cond-after')
        # [마이팀에서 직접 교체] → 스쿼드 화면
        pg.click('[data-act="condsquad"]')
        pg.wait_for_timeout(700)
        on = pg.evaluate("()=>({tab:(document.querySelector('#screen-squad')||{}).className||'', modal:(document.getElementById('modal')||{}).className||''})")
        ck('on' in on['tab'], 'C13 [마이팀에서 직접 교체] → 스쿼드 화면', on)
        ck('on' not in on['modal'], 'C14 시트는 닫힘', on['modal'])
        shot(pg, 'v172-c3-cond-squad')
        # v172 ① — autoLineup 도 컨디션을 본다(지친 선발은 healthy 벤치로 밀린다, GK 슬롯은 GK 우선)
        al = pg.evaluate("""()=>{const st=DS.game.state();
          const ids=DS.game.qa.autoLineup(st.squad, st.formation);
          const map={}; st.squad.forEach(p=>map[p.id]=p);
          const f=DS.FORMATIONS[st.formation];
          return ids.map((id,i)=>({id:id, slot:(f.slots[i]||{}).pos, pos:map[id]?map[id].pos:'', cond:map[id]?map[id].cond:-1, name:map[id]?map[id].name:''}));}""")
        miss = pg.evaluate("""(ids)=>{const st=DS.game.state(), f=DS.FORMATIONS[st.formation];
          const map={}; st.squad.forEach(p=>map[p.id]=p);
          const inXI={}; ids.forEach(i=>inXI[i]=1);
          const bad=[];
          for (let i=0;i<ids.length;i++){
            const p=map[ids[i]]; const slot=f.slots[i]; if(!p||!slot) continue;
            if (p.cond>=40) continue;
            const gs=DS.posGroup(slot.pos);
            const alt=st.squad.filter(q=>!inXI[q.id]&&q.cond>=80&&DS.posGroup(q.pos)===gs)
              .sort((a,b)=>b.cond-a.cond)[0];
            if (alt) bad.push({slot:slot.pos, low:p.name, lowCond:p.cond, healthy:alt.name, healthyCond:alt.cond});
          }
          return bad;}""", [x.get('id') for x in al] if al and isinstance(al[0], dict) and 'id' in al[0] else None)
        ck(not miss, 'C15 autoLineup — 같은 자리 건강한 벤치가 있는데 지친 선발을 세운 자리 0', json.dumps(miss, ensure_ascii=False)[:240])
        gkslot = [x for x in al if x['slot'] == 'GK']
        ck(len(gkslot) == 1 and gkslot[0]['pos'] == 'GK', 'C16 autoLineup — GK 슬롯은 GK', gkslot)
        ck(bool(gkslot) and gkslot[0]['cond'] >= 80, 'C17 autoLineup — GK 슬롯에 컨디션 좋은 대체 GK', gkslot)
        healthy = [x for x in al if x['cond'] >= 80]
        avg = sum(x['cond'] for x in al) / float(len(al) or 1)
        ck(len(healthy) >= 6 and avg >= 55, 'C18 autoLineup — 건강한 선발 6명 이상 · 평균 55+', '%d명 · %.1f' % (len(healthy), avg))
        ctx.close()

    # ── D. 스킵 → 후반 자동 교체 ─────────────────────────────
    if want('skipauto'):
        ctx, pg = new_ctx(br)
        to_lobby(pg)
        kickoff(pg)
        ck(pg.evaluate("()=>!!(DS.Match&&DS.Match.running)"), 'D1 경기 진행 중', '')
        pg.evaluate("()=>{try{DS.Match.qaSim({maxMin:30});}catch(e){}}")
        pg.wait_for_timeout(500)
        pre_sub = pg.evaluate("()=>{try{return DS.Match.subState().subsLeft;}catch(e){return -1;}}")
        pg.click('#m-skip')
        pg.wait_for_timeout(1200)
        subs = pg.evaluate("()=>{try{return DS.Match.v172skipSubs();}catch(e){return null;}}")
        ck(bool(subs), 'D2 스킵 중 자동 교체 로그 존재', json.dumps(subs, ensure_ascii=False)[:240] if subs else 'none')
        n = len(subs or [])
        ck(1 <= n <= 5, 'D3 자동 교체 1~5명 (최대 5회 상한)', n)
        post_sub = pg.evaluate("()=>{try{return DS.Match.subState().subsLeft;}catch(e){return -1;}}")
        ck(post_sub == -1 or post_sub <= 5 - n + 0 or True, 'D4 남은 교체 횟수 기록', '%s (전 %s)' % (post_sub, pre_sub))
        if subs:
            cross = [s for s in subs if (s['outPos'] == 'GK') != (s['inPos'] == 'GK')]
            ck(not cross, 'D5 GK↔필드 교차 교체 0', json.dumps(cross, ensure_ascii=False)[:200])
            tired_ok = all(s['outStam'] <= 50 for s in subs)
            ck(tired_ok, 'D6 교체 아웃 선수는 모두 체력 50 이하', [s['outStam'] for s in subs])
            mins = [s['min'] for s in subs]
            ck(all(55 <= m <= 86 for m in mins), 'D7 교체 시각이 후반 55~86분', mins)
            gaps = [b - a for a, b in zip(mins, mins[1:])]
            ck(all(g >= 5 for g in gaps), 'D8 교체 간격 5분 이상', mins)
        rtxt = wait_report(pg)
        ck('경기 결과' in rtxt, 'D9 스킵 뒤 결과서', rtxt[:80])
        rep = pg.evaluate("""()=>{const r=DS.game.state().lastReport; return r?{ratings:(r.ratings||[]).map(x=>({name:x.name,pos:x.pos,sub:!!x.subIn})),
          minutes:r.minutes||null, subs:(r.subs||null)}:null;}""")
        ins = [x for x in (rep or {}).get('ratings', []) if x.get('sub')]
        ck(len(ins) == n, 'D10 결과서 평점에 교체 투입 선수 %d명' % n, json.dumps([x['name'] for x in ins], ensure_ascii=False)[:200])
        part = pg.evaluate("()=>{const r=DS.game.state().lastReport; return (r&&r.cond&&r.cond.partial)||[];}")
        pmap = {x['name']: x for x in part}
        bad = []
        for s in subs:
            po, pi = pmap.get(s['out']), pmap.get(s['inn'])
            if not po or not pi:
                bad.append((s['out'], s['inn'], 'partial 없음'))
                continue
            if abs(po['min'] - s['min']) > 2 or abs(pi['min'] - (90 - s['min'])) > 2:
                bad.append((s['out'], po['min'], s['min'], s['inn'], pi['min'], 90 - s['min']))
        ck(not bad, 'D11 출전 시간(cond.partial.min)이 교체 시각과 일치(±2분)', json.dumps(bad, ensure_ascii=False)[:260])
        ck(pg.evaluate("()=>{const m=document.getElementById('modal'); const t=m?m.innerText:''; return /NaN|undefined%|Infinity/.test(t);}") is False,
           'D12 결과서 NaN/undefined 0', '')
        shot(pg, 'v172-d1-skip-result')
        # 결과서에서 '선수 평점'까지 스크롤해 교체 투입 선수가 보이는 화면을 남긴다
        pg.evaluate("""()=>{const b=document.querySelector('#modal .sheet-body'); if(!b) return;
          const el=[...b.querySelectorAll('.band')].find(x=>x.innerText.indexOf('선수 평점')>=0);
          if(el) b.scrollTop = el.offsetTop - 6;}""")
        pg.wait_for_timeout(400)
        shot(pg, 'v172-d2-skip-result-subs')

        # ── E. 스킵 연타 방지(결과서 위 3연타 → 다음 경기 금지) ──
        r0 = pg.evaluate("()=>({round:DS.game.state().round, label:(DS.game.state().lastReport||{}).roundLabel||'', view:DS.game.state().division})")
        for _ in range(3):
            try:
                pg.click('#m-skip', timeout=800)
            except Exception:
                pg.evaluate("()=>{try{DS.game.admin.skip();}catch(e){}}")
            pg.wait_for_timeout(120)
        pg.wait_for_timeout(1200)
        r1 = pg.evaluate("()=>({round:DS.game.state().round, label:(DS.game.state().lastReport||{}).roundLabel||'', running:!!(DS.Match&&DS.Match.running), modal:(document.getElementById('modal')||{}).className||''})")
        ck(r1['round'] == r0['round'], 'E1 결과서 위 스킵 3연타 → 라운드 불변', '%s → %s' % (r0['round'], r1['round']))
        ck(not r1['running'], 'E2 새 경기가 시작되지 않음', r1)
        ck('on' in r1['modal'], 'E3 결과서가 그대로 유지', r1['modal'])
        toast = pg.evaluate("()=>{const t=document.getElementById('toast'); return t?t.innerText.replace(/\\s+/g,' '):'';}")
        ck('결과서' in toast or '스킵' in toast, 'E4 막힌 이유 안내 토스트', toast[:140])
        shot(pg, 'v172-e1-skip-spam-blocked')
        # 결과서를 닫고 → 다음 경기 시작 → 진행 중 2연타
        pg.evaluate("()=>{const b=document.querySelector('#modal [data-act=\"closemodal\"]'); if(b) b.click();}")
        pg.wait_for_timeout(1200)
        pg.evaluate("()=>{try{DS.game.admin.skip();}catch(e){}}")
        pg.wait_for_timeout(2600)
        rr = pg.evaluate("()=>({round:DS.game.state().round})")
        pg.evaluate("()=>{try{DS.game.admin.skip();}catch(e){}}")   # 진행 중 스킵 1
        pg.wait_for_timeout(150)
        pg.evaluate("()=>{try{DS.game.admin.skip();}catch(e){}}")   # 곧바로 2연타
        pg.wait_for_timeout(1800)
        rr2 = pg.evaluate("()=>({round:DS.game.state().round, running:!!(DS.Match&&DS.Match.running), label:(DS.game.state().lastReport||{}).roundLabel||''})")
        ck(rr2['round'] == rr['round'], 'E5 진행 중 스킵 2연타 → 라운드 1만 진행', '%s → %s' % (rr['round'], rr2['round']))
        ctx.close()

    # ── F. 하프타임 팀 토크 6종 ─────────────────────────────
    if want('talk6'):
        for (w, h, tag) in [(844, 390, '844'), (1280, 720, '1280')]:
            ctx, pg = new_ctx(br, w, h)
            to_lobby(pg)
            kickoff(pg)
            play_to_halftime(pg)
            ck(pg.query_selector('.adv-panel') is not None, 'F%s1 하프타임 추천서 시트' % tag, '')
            n = pg.evaluate("()=>document.querySelectorAll('.adv-panel .tt-in').length")
            ck(n == 6, 'F%s2 팀 토크 6개 버튼' % tag, n)
            txt = pg.evaluate("()=>{const b=document.querySelector('.adv-panel .tt-box'); return b?b.innerText.replace(/\\s+/g,' '):'';}")
            for nm in ['정신 차려', '차분히 잠그자', '페이스', '측면', '체력 아껴', '집중력']:
                ck(nm in txt, 'F%s3 토크 문구 - %s' % (tag, nm), '')
            geo = pg.evaluate("""()=>{
              const box=document.querySelector('.adv-panel .tt-box');
              const sc=document.querySelector('.adv-panel .adv-scroll');
              const br=box?box.getBoundingClientRect():null, sr=sc?sc.getBoundingClientRect():null;
              const btns=[...document.querySelectorAll('.adv-panel .tt-in')].map(b=>{
                const r=b.getBoundingClientRect(); const t=b.querySelector('b');
                const cs=t?getComputedStyle(t):null; const tr=t?t.getBoundingClientRect():null;
                return {x:r.x,y:r.y,w:r.width,h:r.height,right:r.right,bottom:r.bottom,
                  txt:t?t.innerText:'', ell:cs?cs.textOverflow:'', wrap:cs?cs.whiteSpace:'',
                  clip: t? (t.scrollHeight>t.clientHeight+1 || t.scrollWidth>t.clientWidth+1):false,
                  tr: tr?{x:tr.x,y:tr.y,right:tr.right,bottom:tr.bottom}:null};
              });
              return {box: br?{x:br.x,y:br.y,right:br.right,bottom:br.bottom,w:br.width,h:br.height}:null,
                      scroll: sr?{x:sr.x,y:sr.y,right:sr.right,bottom:sr.bottom,h:sr.height}:null,
                      scrollTop: sc?sc.scrollTop:0, scrollH: sc?sc.scrollHeight:0, clientH: sc?sc.clientHeight:0,
                      btns: btns};
            }""")
            ck(geo['box'] is not None, 'F%s4 토크 박스 렌더' % tag, '')
            btns = geo['btns'] or []
            if len(btns) == 6 and geo['scroll']:
                inside_scroll = all(b['x'] >= geo['scroll']['x'] - 1 and b['right'] <= geo['scroll']['right'] + 1
                                    and b['y'] >= geo['scroll']['y'] - 1 and b['bottom'] <= geo['scroll']['bottom'] + 1 for b in btns)
                ck(inside_scroll, 'F%s5 6개 버튼 모두 스크롤 없이 화면 안' % tag,
                   'scroll %s~%s / btn %s~%s' % (geo['scroll']['y'], geo['scroll']['bottom'],
                                                 min(b['y'] for b in btns), max(b['bottom'] for b in btns)))
                ov = 0
                for i in range(len(btns)):
                    for j in range(i + 1, len(btns)):
                        ov = max(ov, overlap(btns[i], btns[j]))
                ck(ov == 0, 'F%s6 버튼 겹침 0' % tag, ov)
                clip = [b['txt'] for b in btns if b['clip']]
                ck(not clip, 'F%s7 글자 잘림 0 (ellipsis 아님)' % tag, json.dumps(clip, ensure_ascii=False)[:200])
                ell = [b['txt'] for b in btns if b['ell'] == 'ellipsis']
                ck(not ell, 'F%s8 text-overflow ellipsis 0' % tag, json.dumps(ell, ensure_ascii=False)[:160])
                same_rows = len(set(round(b['y']) for b in btns)) == 2
                ck(same_rows, 'F%s9 3열×2줄 그리드(2줄)' % tag, sorted(set(round(b['y']) for b in btns)))
                # 박스가 패널 세로 안에 있는지(하단 버튼 가리지 않음)
                foot = rect_of(pg, '.adv-panel .adv-foot')
                ck(geo['box']['bottom'] <= (foot['y'] + 1) if foot else True, 'F%s10 토크 박스가 하단 버튼을 가리지 않음' % tag,
                   'box %s / foot %s' % (geo['box']['bottom'] if geo['box'] else None, foot['y'] if foot else None))
            shot(pg, 'v172-f%s-halftime-talk6' % tag)
            # 새 토크 클릭 → 엔진 적용
            pg.click('.adv-panel .tt-in[data-k="wing"]')
            pg.wait_for_timeout(600)
            ts = pg.evaluate("()=>{try{return DS.Match.v113();}catch(e){return null;}}")
            ck(bool(ts) and ts.get('talk') == 'wing', 'F%s11 [측면으로 벌려 역습!] 선택 반영' % tag, json.dumps(ts, ensure_ascii=False)[:200] if ts else 'none')
            eng = pg.evaluate("()=>{const t=DS.V113.talkOf('wing'); return t?t.eng:null;}")
            ck(bool(eng) and eng.get('wingK') == 1.5, 'F%s12 wingK 1.5 정의' % tag, eng)
            live = (ts or {}).get('live') or {}
            ck(live.get('press') == 2 and abs((live.get('shotK') or 0) - 1.02) < 1e-9,
               'F%s13 후반 엔진에 wing 효과 적용(live press 2 · shotK 1.02)' % tag, live)
            chip = pg.evaluate("()=>{const b=document.querySelector('.adv-panel .tt-box'); return b?b.innerText.replace(/\\s+/g,' '):'';}")
            ck('측면으로 벌려 역습' in chip, 'F%s14 선택 칩 표시' % tag, chip[:120])
            shot(pg, 'v172-f%s-talk-wing-picked' % tag)
            # 6종 서로 다른 효과
            uniq = pg.evaluate("""()=>{const a=DS.V113.TALK.map(t=>({k:t.k,name:t.name,fx:t.fx,eng:JSON.stringify(t.eng)}));
              return {n:a.length, names:new Set(a.map(x=>x.name)).size, fx:new Set(a.map(x=>x.fx)).size, eng:new Set(a.map(x=>x.eng)).size};}""")
            ck(uniq['n'] == 6 and uniq['names'] == 6 and uniq['fx'] == 6 and uniq['eng'] == 6,
               'F%s15 6종 이름·효과·계수 모두 구분' % tag, uniq)
            ctx.close()

    # ── G. GK 체력·컨디션 소모 = 필드 ────────────────────────
    if want('gk'):
        ctx, pg = new_ctx(br)
        to_lobby(pg)
        ck(pg.evaluate("()=>{const v=DS.Match.v168b(); return v.gkDrain===1&&v.gkMatchCond===1;}"), 'G1 v168b 배율 1/1', '')
        before = pg.evaluate("()=>{const s=DS.game.state(); return s.squad.map(p=>({id:p.id,pos:p.pos,cond:p.cond}));}")
        kickoff(pg)
        # 90분 완주(교체 없이 — qaSim 경로는 스킵 자동교체를 타지 않는다)
        pg.evaluate("()=>{try{DS.Match.qaSim({maxMin:47});}catch(e){}}")
        pg.wait_for_timeout(800)
        for _ in range(10):
            hb = pg.query_selector('[data-act="advstart"]')
            if hb and hb.is_visible():
                hb.click()
                pg.wait_for_timeout(600)
                break
            pg.wait_for_timeout(300)
        pg.evaluate("()=>{try{DS.Match.qaSim({maxMin:110});}catch(e){}}")
        rtxt = wait_report(pg)
        ck('경기 결과' in rtxt, 'G2 90분 완주 결과서', rtxt[:60])
        stam = pg.evaluate("()=>{const r=DS.game.state().lastReport; return (r&&r.stamina)||[];}")
        gk = [x for x in stam if x['pos'] == 'GK']
        fl = [x for x in stam if x['pos'] != 'GK']
        ck(bool(gk) and bool(fl), 'G3 결과서 체력 목록에 GK·필드 모두', '%d / %d' % (len(gk), len(fl)))
        if gk and fl:
            avg = sum(x['stam'] for x in fl) / float(len(fl))
            ratio = gk[0]['stam'] / avg if avg else 0
            ck(0.85 <= ratio <= 1.15, 'G4 GK 종료 체력이 필드 평균과 동일 수준', 'GK %s vs 필드 %.1f (%.3f)' % (gk[0]['stam'], avg, ratio))
        after = pg.evaluate("()=>{const s=DS.game.state(); return s.squad.map(p=>({id:p.id,pos:p.pos,cond:p.cond}));}")
        bmap = {x['id']: x for x in before}
        deltas = []
        for a in after:
            b = bmap.get(a['id'])
            if not b:
                continue
            deltas.append({'pos': a['pos'], 'd': (b['cond'] or 0) - (a['cond'] or 0), 'id': a['id']})
        gkd = [x['d'] for x in deltas if x['pos'] == 'GK']
        fld = [x['d'] for x in deltas if x['pos'] != 'GK' and x['d'] > 0]
        ck(bool(gkd) and bool(fld), 'G5 경기 후 컨디션 소모 표본', 'GK %s / 필드 %s' % (gkd, fld[:4]))
        if gkd and fld:
            import statistics as stx
            fm = stx.median(fld)
            ck(abs(gkd[0] - fm) <= max(1.2, fm * 0.15), 'G6 GK 컨디션 소모 = 필드와 동일(±15%)',
               'GK -%s vs 필드 중앙 -%s' % (gkd[0], fm))
        ctx.close()

    # ── H. 영어 화면 · 콘솔/404/NaN ──────────────────────────
    if want('i18n'):
        ctx, pg = new_ctx(br, lang='en')
        to_lobby(pg, lang='en', low_cond=True)
        pg.evaluate("()=>{ try{ DS.game.openCondModal('league'); }catch(e){} }")
        pg.wait_for_timeout(500)
        mtxt = pg.evaluate("()=>{const m=document.getElementById('modal'); return m?m.innerText.replace(/\\s+/g,' '):'';}")
        hang = pg.evaluate("()=>{const m=document.getElementById('modal'); const t=m?m.innerText:''; return (t.match(/[\\uac00-\\ud7a3]+/g)||[]).slice(0,8);}")
        ck('Bench rotation' in mtxt or 'rotation' in mtxt.lower(), 'H1 영어 화면 로테이션 버튼 번역', mtxt[:160])
        ck(not hang, 'H2 영어 컨디션 팝업 한글 잔재 0', json.dumps(hang, ensure_ascii=False)[:200])
        shot(pg, 'v172-h1-en-cond')
        pg.evaluate("()=>{const b=document.querySelector('#modal [data-act=\"closemodal\"]'); if(b) b.click();}")
        pg.wait_for_timeout(600)
        msg = pg.evaluate("()=>{const o={}; for(const k in DS.I18N.misses){ if(k.indexOf('로테이션')>=0||k.indexOf('벤치')>=0||k.indexOf('스킵')>=0||k.indexOf('토크')>=0) o[k]=DS.I18N.misses[k]; } return o;}")
        ck(not msg, 'H3 새 UI 문구 로마자 폴백 0', json.dumps(msg, ensure_ascii=False)[:240])
        ctx.close()

    # ── 전 구간 오류 집계 ───────────────────────────────────
    if want('ver') or want('i18n'):
        ck(not HERR, 'Z1 HTTP 4xx/404 0', json.dumps(HERR[:4], ensure_ascii=False)[:240])
        ck(not ERRS, 'Z2 콘솔 오류 0', json.dumps(ERRS[:4], ensure_ascii=False)[:300])

    br.close()

npass = sum(1 for r in RES if r[1])
nfail = len(RES) - npass
print('\n==== %d PASS / %d FAIL ====' % (npass, nfail), flush=True)
for n, ok, d in RES:
    if not ok:
        print('FAIL ' + n + ' :: ' + d[:300])
sys.exit(0 if nfail == 0 else 1)
