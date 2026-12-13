#!/usr/bin/env python3
"""v169 검수 — 844×390 실제 클릭(콘솔·HTTP 오류 수집).

  A ver    — index ?v=169&b=199 · sw CACHE dot-soccer-v169-20261213-1 · manifest · v169 자산 · JS 문법 0
  B gold   — ① 금화 광고 500 원복: 광고 시트·백과사전 표기 500/1,500 · 실제 수령 +500(금화 시트→5초 광고→보상 받기)
  C pk     — ② PK 반대 골문 버그: 수비팀 박스 안 반칙 → 공격팀 PK(스팟·키커·골키퍼) · 박스 밖은 프리킥
  D clear  — ③ 걷어내기 문턱: clearPress 3.8(회귀 재현) 0회 vs 8.2 1회 이상 발동
  E elite  — ④ 1부 이적시장 elite 매물 OVR 82~86 — 1,000시드 스윕 100%
  F draft  — ⑤ 창단 뽑기: 같은 포지션 겹침에서 '방금 뽑은 신인'이 빠지지 않는다 · 확인 화면 = 계획 · 18명 유지
  G match  — ⑥ 실경기 90분 완주(킥오프→2배속→후반) · 콘솔 오류 0 · HTTP 404 0 · NaN 0
  H i18n   — ⑥ '실전 N' 라벨 분리(영어 Live) · 골키퍼 1/3 문장 6개 언어 사전 · 광고 500 문구

  python3 scripts/v169_check.py
  DS_ONLY=ver,gold python3 scripts/v169_check.py
"""
import os, sys, json, copy, functools, http.server, socketserver, threading, time

os.environ.setdefault('PLAYWRIGHT_BROWSERS_PATH', '/workspace/pwbrowsers')
os.environ.setdefault('LD_LIBRARY_PATH', '/workspace/.cache/syslibs/usr/lib/x86_64-linux-gnu')
from playwright.sync_api import sync_playwright  # noqa: E402

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PORT = int(os.environ.get('DS_PORT', '9581'))
ONLY = [s for s in os.environ.get('DS_ONLY', '').split(',') if s]
OUT = os.environ.get('OUT', '/workspace/downloads/v169_check')
FIXTURE = os.environ.get('DS_FIXTURE', '/workspace/work/v169_fixture/base_save.json')
os.makedirs(OUT, exist_ok=True)
BASE = 'http://127.0.0.1:%d/' % PORT
Q = '?v=169&b=199'
RES, ERRS, HERR = [], [], []


def want(sec):
    return (not ONLY) or (sec in ONLY)


def ck(ok, name, detail=''):
    RES.append((name, bool(ok), str(detail)))
    print(('PASS ' if ok else 'FAIL ') + name + (('  [' + str(detail)[:300] + ']') if detail != '' else ''), flush=True)


class H(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a):
        pass


socketserver.TCPServer.allow_reuse_address = True
srv = socketserver.TCPServer(('127.0.0.1', PORT), functools.partial(H, directory=REPO))
threading.Thread(target=srv.serve_forever, daemon=True).start()

RAW = json.load(open(FIXTURE, encoding='utf-8'))
BASE_STATE = json.loads(RAW['dot-soccer-v3-save'])


def hook(pg):
    pg.on('pageerror', lambda e: ERRS.append('pageerror: ' + str(e)[:220]))

    def _resp(r):
        try:
            if r.status >= 400:
                HERR.append('%s %s' % (r.status, r.url))
        except Exception:
            pass
    pg.on('response', _resp)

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


def modal_text(pg):
    return pg.evaluate("()=>{const m=document.getElementById('modal'); return (m&&m.className.indexOf('on')>=0)?(m.innerText||'').replace(/\\s+/g,' '):'';}")


def rw_text(pg):
    return pg.evaluate("()=>{const r=document.getElementById('m-iap-rw'); return (r&&r.className.indexOf('on')>=0)?(r.innerText||'').replace(/\\s+/g,' '):'';}")


def sec_text(pg):
    return pg.evaluate("()=>{const e=document.getElementById('m-sec'); return e?(e.innerText||'').replace(/\\s+/g,' '):'';}")


def shot(pg, name):
    p = os.path.join(OUT, name + '.png')
    pg.screenshot(path=p)
    return p


def new_ctx(br, w=844, h=390, lang='ko'):
    ctx = br.new_context(viewport={'width': w, 'height': h}, locale='ko-KR' if lang == 'ko' else 'en-US')
    pg = ctx.new_page()
    hook(pg)
    return ctx, pg


def make_save(cond=100, money=20000, weak=False):
    s = copy.deepcopy(BASE_STATE)
    s['division'] = 2
    s['condition'] = cond
    for p in s.get('squad', []):
        p['cond'] = cond
        if weak:
            p['s'] = 2; p['t'] = 2; p['p'] = 2
    s['money'] = money
    for f in ('found', 'country', 'mgrPick', 'draft'):
        s.setdefault('secretary', {})[f] = True
    s['openLegend'] = {'seen': True, 'got': True, 'pic': 11, 'name': ''}
    s['v44'] = {'ceremony': None}
    return s


def seed(pg, s, lang='ko', extra=None):
    d = {'dot-soccer-v3-save': json.dumps(s, ensure_ascii=False), 'dot-soccer-lang': lang,
         'dot-soccer-v135-legend-got': '1'}
    for k in ('dot-soccer-iap-v1', 'dot-soccer-opening-v1', 'dot-soccer-v135-legend-seen'):
        if k in RAW:
            d.setdefault(k, RAW[k])
    if extra:
        d.update(extra)
    pg.goto(BASE + 'manifest.webmanifest', wait_until='domcontentloaded')
    pg.evaluate("(js)=>{ localStorage.clear(); eval(js); }",
                ''.join('localStorage.setItem(%s,%s);' % (json.dumps(k), json.dumps(v)) for k, v in d.items()))


def to_lobby(pg, lang='ko', wait=2600):
    pg.goto(BASE + 'index.html?lang=%s&admin=1&%s' % (lang, Q[1:]), wait_until='load')
    pg.wait_for_timeout(wait)
    if pg.query_selector('#title-start'):
        pg.click('#title-start')
        pg.wait_for_timeout(2000)
    for sel in ['#modal [data-act="wktalkskip"]', '#modal [data-act="closemodal"]', '#m-sec [data-act="sectskip"]', '#m-sec .sc-x']:
        for _ in range(3):
            el = pg.query_selector(sel)
            if el and el.is_visible():
                try:
                    el.click()
                except Exception:
                    pass
                pg.wait_for_timeout(380)
    return hud(pg)


def close_modal(pg):
    for sel in ['#modal [data-act="wktalkskip"]', '#modal [data-act="closemodal"]', '#modal .x', '#m-iap [data-iap="close"]']:
        el = pg.query_selector(sel)
        if el and el.is_visible():
            try:
                el.click()
            except Exception:
                pass
            pg.wait_for_timeout(450)
            if not pg.evaluate("()=>{const m=document.getElementById('modal'); return !!(m&&m.className.indexOf('on')>=0);}"):
                return sel
    try:
        pg.evaluate("()=>{try{DS.game.closeModal();}catch(e){}}")
    except Exception:
        pass
    pg.wait_for_timeout(300)
    return 'js'


def skip_tut(pg):
    for _ in range(3):
        el = pg.query_selector('[data-act="tutskip"]')
        if el and el.is_visible():
            try:
                el.click()
            except Exception:
                pass
            pg.wait_for_timeout(500)
        else:
            break


def to_draft(pg, name='태백 FC'):
    pg.goto(BASE + 'index.html?lang=ko&' + Q[1:], wait_until='load')
    pg.wait_for_timeout(2400)
    pg.click('#title-start')
    pg.wait_for_timeout(2000)
    pg.click('[data-act="fdcountry"][data-c="KR"]')
    pg.wait_for_timeout(1400)
    pg.fill('#fdw-name', name)
    pg.wait_for_timeout(200)
    pg.click('[data-act="fddone"]')
    pg.wait_for_timeout(1400)
    pg.click('.fdm-card')
    pg.wait_for_timeout(1600)


def kickoff(pg):
    pg.click('[data-act="kickoff"]')
    pg.wait_for_timeout(1900)
    skip_tut(pg)
    pg.wait_for_timeout(600)


with sync_playwright() as pw:
    br = pw.chromium.launch(args=['--no-sandbox'])

    # ── A. 버전 · 자산 · 문법 ───────────────────────────────────────
    if want('ver'):
        idx = open(os.path.join(REPO, 'index.html'), encoding='utf-8').read()
        sw = open(os.path.join(REPO, 'sw.js'), encoding='utf-8').read()
        man = open(os.path.join(REPO, 'manifest.webmanifest'), encoding='utf-8').read()
        ck(idx.count('v=169&b=199') >= 229, 'A1 index ?v=169&b=199 (222곳 + v169 7곳)', idx.count('v=169&b=199'))
        ck(idx.count('v=168&b=198') == 0, 'A2 옛 v=168&b=198 잔재 0', idx.count('v=168&b=198'))
        ck("var CACHE = 'dot-soccer-v169-20261213-1';" in sw, 'A3 sw CACHE dot-soccer-v169-20261213-1', '')
        ck(sw.count('v169-') >= 6 and 'css/v169.css?v=169&b=199' in sw, 'A4 sw 프리캐시 v169 자산', '')
        ck('index.html?v=169&b=199' in man, 'A5 manifest start_url v169', '')
        files = ['js/i18n/v169-en.js', 'js/i18n/v169-ja.js', 'js/i18n/v169-zhtw.js', 'js/i18n/v169-vi.js',
                 'js/i18n/v169-es.js', 'js/i18n/v169-pt.js', 'css/v169.css', 'scripts/v169_check.py']
        miss = [f for f in files if not os.path.exists(os.path.join(REPO, f))]
        ck(not miss, 'A6 v169 신규 파일 존재', miss)
        # 문법 — 브라우저 파서로 new Function (실행하지 않음)
        ctx, pg = new_ctx(br)
        pg.goto(BASE + 'manifest.webmanifest', wait_until='domcontentloaded')
        bad = pg.evaluate("""(files)=>{
          const out=[];
          for (const f of files) {
            try { new Function(f.src); } catch (e) { out.push(f.n + ': ' + e.message); }
          }
          return out;
        }""", [{'n': f, 'src': open(os.path.join(REPO, f), encoding='utf-8').read()}
               for f in ('js/data.js', 'js/match.js', 'js/game.js', 'js/iap.js', 'js/i18n.js',
                         'js/i18n/v169-en.js', 'js/i18n/v169-ja.js', 'js/i18n/v169-zhtw.js',
                         'js/i18n/v169-vi.js', 'js/i18n/v169-es.js', 'js/i18n/v169-pt.js')])
        ck(not bad, 'A7 JS 문법 오류 0 (data·match·game·iap·i18n·v169)', bad[:3])
        ctx.close()

    # ── B. ① 금화 광고 500 ─────────────────────────────────────────
    if want('gold'):
        ERRS.clear(); HERR.clear()
        ctx, pg = new_ctx(br)
        s = make_save(money=20000)
        seed(pg, s)
        to_lobby(pg)
        pg.click('[data-act="adsheet"]')
        pg.wait_for_timeout(900)
        ad = modal_text(pg)
        ck('500' in ad and '600' not in ad, 'B1 광고 시트에 금화 500 표기(600 없음)', ad[:150])
        ck('1/3' in ad.replace(' ', '') or '0/3' in ad, 'B2 광고 시트 일일 한도 표기', ad[:80])
        shot(pg, 'v169-01-ad-sheet')
        money0 = pg.evaluate("()=>DS.game.state().money")
        pg.click('[data-act="adgold"]')
        pg.wait_for_timeout(900)
        rw = rw_text(pg)
        ck('500' in rw and '600' not in rw, 'B3 보상 광고 카드 문구에 500(600 없음)', rw[:160])
        shot(pg, 'v169-02-ad-watch')
        # 5초 테스트 광고 → 보상 받기
        t0 = time.time()
        while time.time() - t0 < 9:
            btn = pg.query_selector('.rw-claim')
            if btn and not btn.is_disabled():
                break
            pg.wait_for_timeout(500)
        btn = pg.query_selector('.rw-claim')
        ck(bool(btn) and not btn.is_disabled(), 'B4 5초 뒤 [보상 받기] 활성', '')
        if btn:
            btn.click()
            pg.wait_for_timeout(1200)
        money1 = pg.evaluate("()=>DS.game.state().money")
        used = pg.evaluate("()=>DS.IAP.rewardUsed ? DS.IAP.rewardUsed('gold') : -1")
        ck(money1 - money0 == 500, 'B5 실제 수령 +500 (금화 증가)', '%d → %d' % (money0, money1))
        ck(used == 1, 'B6 오늘 사용 1/3 기록', used)
        shot(pg, 'v169-03-ad-received')
        # 백과사전 표기
        close_modal(pg)
        pg.evaluate("()=>DS.game.guideBook('club')")
        pg.wait_for_timeout(1100)
        bk = pg.evaluate("()=>{const m=document.getElementById('modal'); return m?(m.innerText||'').replace(/\\s+/g,' '):'';}")
        ck('금화 500' in bk and '1,500' in bk, 'B7 백과사전 — 1회 500 · 하루 최대 1,500', [x for x in bk.split('보상형')[-1:]][:1])
        ck('금화 600' not in bk and '1,800' not in bk, 'B8 백과사전 옛 600/1,800 잔재 0', '')
        shot(pg, 'v169-04-book-gold')
        ck(not ERRS, 'B9 콘솔 오류 0', ' | '.join(ERRS[:3]))
        ck(not HERR, 'B10 HTTP 4xx/404 0', ' | '.join(HERR[:3]))
        ctx.close()

    # ── C. ② PK 반대 골문 ────────────────────────────────────────
    if want('pk'):
        ERRS.clear(); HERR.clear()
        ctx, pg = new_ctx(br)
        seed(pg, make_save())
        to_lobby(pg)
        kickoff(pg)
        ck(pg.evaluate("()=>DS.Match.qaInfo().phase") == 'play', 'C0 킥오프 뒤 경기 진행', pg.evaluate("()=>DS.Match.qaInfo().phase"))
        box = pg.evaluate("()=>({away: DS.Match.qaInBox('away',50,6), home: DS.Match.qaInBox('home',50,6)})")
        ck(box['away'] and not box['home'], 'C1 페널티 박스 판정 = 수비팀 박스(골문 앞)', box)
        r1 = pg.evaluate("()=>DS.Match.qaFoulAt('home',50,6)")
        ok1 = (r1 and r1['sp'] and r1['sp']['type'] == 'pk' and r1['sp']['side'] == 'home'
               and r1['spot']['y'] < 20 and r1['taker'] and r1['taker']['side'] == 'home'
               and r1['gk'] and r1['gk']['side'] == 'away' and r1['pkDelta'] == 1)
        ck(ok1, 'C2 home이 away 박스에서 반칙 → home PK · 스팟 away 골문 앞 · 키커 home · GK away', json.dumps(r1, ensure_ascii=False))
        shot(pg, 'v169-05-pk-home')
        pg.evaluate("()=>{try{DS.Match.qaStep(120);}catch(e){}}")
        pg.wait_for_timeout(400)
        r2 = pg.evaluate("()=>DS.Match.qaFoulAt('away',50,148)")
        ok2 = (r2 and r2['sp'] and r2['sp']['type'] == 'pk' and r2['sp']['side'] == 'away'
               and r2['spot']['y'] > 140 and r2['taker'] and r2['taker']['side'] == 'away'
               and r2['gk'] and r2['gk']['side'] == 'home' and r2['pkDelta'] == 1)
        ck(ok2, 'C3 away가 home 박스에서 반칙 → away PK · 스팟 home 골문 앞 · 키커 away · GK home', json.dumps(r2, ensure_ascii=False))
        shot(pg, 'v169-06-pk-away')
        pg.evaluate("()=>{try{DS.Match.qaStep(120);}catch(e){}}")
        pg.wait_for_timeout(400)
        r3 = pg.evaluate("()=>DS.Match.qaFoulAt('home',50,60)")
        ok3 = (r3 and r3['sp'] and r3['sp']['type'] != 'pk' and r3['pkDelta'] == 0)
        ck(ok3, 'C4 박스 밖 반칙 → 프리킥(PK 아님)', json.dumps(r3, ensure_ascii=False)[:220])
        shot(pg, 'v169-07-fk-outside')
        ck(not ERRS, 'C5 콘솔 오류 0', ' | '.join(ERRS[:3]))
        ck(not HERR, 'C6 HTTP 4xx/404 0', ' | '.join(HERR[:3]))
        ctx.close()

    # ── D. ③ 걷어내기 문턱 ───────────────────────────────────────
    if want('clear'):
        ERRS.clear(); HERR.clear()
        out = {}
        for tune in (3.8, 8.2):
            per = []
            for _ in range(3):
                ctx, pg = new_ctx(br)
                seed(pg, make_save(weak=True))
                to_lobby(pg)
                kickoff(pg)
                pg.evaluate("(v)=>DS.Match.qaV156({clearPress:v})", tune)
                pg.evaluate("()=>{try{DS.Match.qaTouch('defensive');}catch(e){}}")
                pg.evaluate("()=>DS.Match.qaSim({maxMin:110})")
                t = pg.evaluate("()=>DS.Match.v156()")['t']
                per.append({'all': t['clearAll'], 'outlet': t['outlet'], 'fwd': t['clearFwd'], 'blind': t['clearBlind']})
                ctx.close()
            out[tune] = {'per': per, 'sum': sum(x['all'] for x in per)}
        ck(out[3.8]['sum'] == 0, 'D1 clearPress 3.8(회귀) — 압박받는 약팀 90분 ×3 걷어내기 0회', out[3.8])
        ck(out[8.2]['sum'] >= 3, 'D2 clearPress 8.2(수정) — 같은 조건에서 걷어내기 정상 발동', out[8.2])
        ck(all(x['all'] <= 8 for x in out[8.2]['per']), 'D3 8.2 가 뻥축구로 되돌아가지 않음(경기당 8회 이하)', out[8.2])

    # ── E. ④ elite 매물 82~86 ────────────────────────────────────
    if want('elite'):
        ctx, pg = new_ctx(br)
        pg.goto(BASE + 'index.html?lang=ko&' + Q[1:], wait_until='load')
        pg.wait_for_timeout(2200)
        sw = pg.evaluate("""()=>{
          let bad=0, min=999, max=0, n=0, d2elite=0, badSeed=[];
          for (let s=1; s<=1000; s++) {
            const L = DS.makeMarketListings(8, s*37+11, {div:1});
            L.slice(-3).forEach(it=>{ if (it.elite) { const o=DS.ratingOf(it.player); n++; min=Math.min(min,o); max=Math.max(max,o);
              if (o<82||o>86) { bad++; if (badSeed.length<3) badSeed.push([s,o]); } } });
            const L2 = DS.makeMarketListings(8, s*37+11, {div:2});
            L2.forEach(it=>{ if (it.elite) d2elite++; });
          }
          return {bad, min, max, n, d2elite, badSeed};
        }""")
        ck(sw['bad'] == 0 and sw['min'] >= 82 and sw['max'] <= 86, 'E1 1부 elite 1,000시드 × 3매물 전부 82~86', sw)
        ck(sw['d2elite'] == 0, 'E2 2부 창에는 elite 없음(손대지 않음)', sw['d2elite'])
        ctx.close()

    # ── F. ⑤ 창단 뽑기 겹침 교체 ─────────────────────────────────
    if want('draft'):
        ERRS.clear(); HERR.clear()
        # F13/F14 — 옛 규칙(v168c) vs 새 규칙(v169 ⑤)을 같은 창단 명단에서 40회 비교(별도 컨텍스트)
        ctx2, pg2 = new_ctx(br)
        to_draft(pg2, '비교 FC')
        cmp = pg2.evaluate("""()=>{
          const S=DS.game.state();
          function run(cards, excludeFresh){
            const virt=S.squad.map(q=>({grp:DS.posGroup(q.pos), score:(S.lineup.indexOf(q.id)>=0?1000:0)+DS.ratingOf(q), fresh:false}));
            let bad=0;
            cards.forEach(c=>{
              const grp=DS.posGroup(c.pos); let best=-1, bs=0, j;
              for(j=0;j<virt.length;j++){ if(virt[j].grp!==grp) continue; if(excludeFresh&&virt[j].fresh) continue;
                if(best<0||virt[j].score<bs){best=j;bs=virt[j].score;} }
              if(best<0&&!excludeFresh){ for(j=0;j<virt.length;j++){ if(best<0||virt[j].score<bs){best=j;bs=virt[j].score;} } }
              if(best<0&&excludeFresh){ for(j=0;j<virt.length;j++){ if(virt[j].fresh) continue; if(best<0||virt[j].score<bs){best=j;bs=virt[j].score;} } }
              if(best>=0){ if(virt[best].fresh){ bad++; } virt.splice(best,1); }
              virt.push({grp:grp, score:c.ovr, fresh:true});
            });
            return bad;
          }
          let oldBad=0, newBad=0, n=0;
          for(let o=45;o<=72;o++){
            const cards=[{pos:'ST', ovr:o}, {pos:'CF', ovr:70}];
            oldBad += run(cards, false);
            newBad += run(cards, true);
            n++;
          }
          const fw=S.squad.filter(q=>DS.posGroup(q.pos)==='FW').map(q=>DS.ratingOf(q));
          return {n, oldBad, newBad, fw: fw};
        }""")
        ck(cmp['oldBad'] >= 1, 'F13 옛 규칙 재현 — 새 ST 가 기존 FW 최약체보다 약하면 그 신인이 밀려남(회귀 증거)', cmp)
        ck(cmp['newBad'] == 0, 'F14 새 규칙 — 같은 28가지에서 신인 유지 0건 밀려남', cmp)
        ctx2.close()

        ctx, pg = new_ctx(br)
        to_draft(pg)
        t3 = sec_text(pg)
        ck('창단 선수 뽑기' in t3, 'F0 뽑기 화면', t3[:60])
        cards = pg.evaluate("()=>DS.game.v102.draftCards()")
        squad0 = pg.evaluate("()=>DS.game.state().squad.map(p=>({id:p.id,name:p.name,pos:p.pos,ovr:DS.ratingOf(p)}))")
        cids = [c['id'] for c in cards]
        cpos = [c['pos'] for c in cards]
        fw_n = len([p for p in cpos if p in ('ST', 'CF')])
        for i in range(5):
            pg.click('[data-act="fddflip"][data-i="%d"]' % i)
            pg.wait_for_timeout(330)
        swaps = pg.evaluate("()=>[...document.querySelectorAll('#m-sec .fdd-swap')].map(x=>x.innerText.replace(/\\s+/g,' '))")
        ck(len(swaps) == 5, 'F1 카드마다 자리 안내 5장', swaps)
        shot(pg, 'v169-08-draft-front')
        plan = pg.evaluate("()=>DS.game.v102.plan()")
        outs = [r for r in plan if r['outId']]
        ck(len(outs) == 5, 'F2 계획 — 5명 합류 · 5명 제외', len(outs))
        new_out = [r for r in outs if r['outId'] in cids]
        ck(not new_out, 'F3 방금 뽑은 신인은 제외 대상이 아니다', new_out)
        fw_in = [r for r in plan if r['inPos'] in ('ST', 'CF')]
        fw_out = [r['outPos'] for r in fw_in if r['outId']]
        fw_out_names = [r['outName'] for r in fw_in if r['outId']]
        fw_ok = (fw_n >= 2 and len(fw_out) == len(fw_in) and all(o in ('ST', 'CF', 'LWF', 'RWF') for o in fw_out)
                 and len(set(fw_out_names)) == len(fw_out_names))
        ck(fw_ok, 'F4 같은 포지션(FW) 카드 2장 — 기존 FW 최약체가 차례로 빠짐', json.dumps(fw_in, ensure_ascii=False))
        n_before = pg.evaluate("()=>DS.game.state().squad.length")
        pg.click('#fdd-done')
        pg.wait_for_timeout(1300)
        conf = sec_text(pg)
        ck('뽑기 결과' in conf and '제외' in conf, 'F5 [뽑기 끝내기] → 확인 화면', conf[:90])
        plan_names = [r['outName'] for r in outs if r['outName']]
        shown = [n for n in plan_names if n in conf]
        ck(len(shown) == len(plan_names), 'F6 확인 화면에 계획한 제외 5명 그대로', {'plan': plan_names, 'shown': shown})
        rows = pg.evaluate("""()=>[...document.querySelectorAll('#m-sec .fdd-swaprow')].map(r=>{
              const i=r.querySelector('.sr.in b'), o=r.querySelector('.sr.out b');
              return {i:i?i.textContent:'', o:o?o.textContent:''};})""")
        cnames = [c['name'] for c in cards]
        new_shown_out = [r['o'] for r in rows if r['o'] in cnames]
        ck(len(rows) == 5 and not new_shown_out, 'F7 확인 화면 5줄 · 제외 칸에 신인 이름 0', {'rows': rows, 'newOut': new_shown_out})
        n_mid = pg.evaluate("()=>DS.game.state().squad.length")
        ck(n_mid == n_before, 'F8 확인 단계 명단 불변', '%s → %s' % (n_before, n_mid))
        shot(pg, 'v169-09-draft-confirm')
        pg.click('[data-act="fddcommit"]')
        pg.wait_for_timeout(1600)
        done = sec_text(pg)
        ck('환영합니다' in done, 'F9 확정 → 완료 화면', done[:60])
        n_after = pg.evaluate("()=>DS.game.state().squad.length")
        ck(n_after == 18, 'F10 확정 뒤 선수단 18명 유지', n_after)
        in_squad = pg.evaluate("(ids)=>ids.map(id=>DS.game.state().squad.some(p=>p.id===id))", cids)
        ck(all(in_squad), 'F11 뽑은 5명 전원 1군 명단에 남음', in_squad)
        left = pg.evaluate("(nm)=>DS.game.state().squad.filter(p=>nm.indexOf(p.name)>=0).map(p=>p.name)", plan_names)
        ck(not left, 'F12 계획대로 빠진 5명은 명단에 없음', left)
        shot(pg, 'v169-10-draft-done')
        ck(not ERRS, 'F15 콘솔 오류 0', ' | '.join(ERRS[:3]))
        ck(not HERR, 'F16 HTTP 4xx/404 0', ' | '.join(HERR[:3]))
        ctx.close()

    # ── G. 실경기 90분 완주 ──────────────────────────────────────
    if want('match'):
        ERRS.clear(); HERR.clear()
        ctx, pg = new_ctx(br)
        seed(pg, make_save())
        to_lobby(pg)
        kickoff(pg)
        sp = pg.query_selector('[data-act="speed"][data-v="2"]')
        if sp:
            sp.click()
            pg.wait_for_timeout(600)
        # 하프타임을 건너뛰고 실제 step 으로 90분을 끝까지 돌린다
        pg.evaluate("()=>{try{DS.Match.qaRunTo(45, 999999);}catch(e){}}")
        pg.wait_for_timeout(600)
        sim = pg.evaluate("()=>{try{return DS.Match.qaSim({maxMin:110});}catch(e){return {err:String(e)};}}")
        pg.wait_for_timeout(800)
        st = pg.evaluate("()=>{try{return DS.Match.qaInfo();}catch(e){return null;}}")
        ck(bool(sim) and sim.get('phase') == 'ended' and float(sim.get('clock', 0)) >= 90,
           'G1 90분 완주(엔진 종료 · 시계 90분)', {'sim': sim, 'after': st})
        t0 = time.time()
        rtxt = ''
        while time.time() - t0 < 25:
            rtxt = modal_text(pg)
            if '결과' in rtxt or '경기' in rtxt:
                break
            pg.wait_for_timeout(600)
        ck('결과' in rtxt, 'G2 결과서 표시', rtxt[:90])
        shot(pg, 'v169-11-result')
        nan = pg.evaluate("""()=>{
          const body=(document.body.innerText||'');
          const bad=[];
          if (/NaN|undefined%|Infinity/.test(body)) bad.push('body');
          try { const s=JSON.stringify(DS.game.state()); if (/NaN/.test(s)) bad.push('state'); } catch(e){}
          return bad;
        }""")
        ck(not nan, 'G3 화면·세이브 NaN 0', nan)
        ck(not ERRS, 'G4 콘솔 오류 0', ' | '.join(ERRS[:3]))
        ck(not HERR, 'G5 HTTP 4xx/404 0', ' | '.join(HERR[:3]))
        ctx.close()

    # ── H. i18n — 실전 라벨 · 골키퍼 1/3 · 광고 500 ─────────────
    if want('i18n'):
        ERRS.clear(); HERR.clear()
        res = {}
        for lang in ('ko', 'en'):
            ctx, pg = new_ctx(br, lang=lang)
            seed(pg, make_save(cond=45), lang=lang)
            to_lobby(pg, lang=lang)
            tag = pg.evaluate("()=>[...document.querySelectorAll('.lp-cond')].map(x=>x.innerText.replace(/\\s+/g,' '))")
            res[lang] = {'tag': tag}
            shot(pg, 'v169-12-live-tag-%s' % lang)
            pg.evaluate("()=>DS.game.openCondModal('league')")
            pg.wait_for_timeout(900)
            ct = modal_text(pg)
            res[lang]['cond'] = ct
            shot(pg, 'v169-13-cond-%s' % lang)
            close_modal(pg)
            pg.click('[data-act="adsheet"]')
            pg.wait_for_timeout(900)
            res[lang]['ad'] = modal_text(pg)
            shot(pg, 'v169-14-ad-%s' % lang)
            pg.click('[data-act="adgold"]')
            pg.wait_for_timeout(800)
            res[lang]['rw'] = rw_text(pg) or modal_text(pg)
            shot(pg, 'v169-15-reward-%s' % lang)
            ctx.close()
        ko, en = res['ko'], res['en']
        ck(any('실전' in x for x in ko['tag']), 'H1 한국어 로비 — 실전 N 라벨', ko['tag'])
        ck(any('Live' in x for x in en['tag']) and not any('Siljeon' in x for x in en['tag']), 'H2 영어 로비 — 실전 → Live (로마자 0)', en['tag'])
        ck('골키퍼는 이 소모의 1/3' in ko['cond'], 'H3 한국어 컨디션 안내 — 골키퍼 1/3 문구', ko['cond'][-160:])
        ck('Keepers lose only 1/3' in en['cond'], 'H4 영어 컨디션 안내 — Keepers lose only 1/3', en['cond'][-200:])
        ck('Medical room' in en['cond'] and 'Kickoff gate' in en['cond'] and 'Sala médico' not in en['cond'],
           'H5 영어 컨디션 안내 — 메디컬룸·킥오프 게이트까지 번역', en['cond'][-200:])
        ck('500' in ko['rw'] and '금화 500' in ko['rw'], 'H6 한국어 보상 광고 문구 500', ko['rw'][:120])
        ck('500' in en['rw'] and '600' not in en['rw'], 'H7 영어 보상 광고 문구 500(600 없음)', en['rw'][:160])
        # 6개 언어 사전 키 존재 확인 (파일 정적 검사)
        need = ['골키퍼는 이 소모의 1/3', '경기에 뛴 선수만 컨디션이 줄고', '킥오프 게이트 {n}', '메디컬룸 +{n}', '승 -{a}~{b}', '광고를 끝까지 보면 금화 500을 받습니다']
        miss = {}
        for lg in ('en', 'ja', 'zhtw', 'vi', 'es', 'pt'):
            src = open(os.path.join(REPO, 'js/i18n/v169-%s.js' % lg), encoding='utf-8').read()
            m = [k for k in need if k not in src]
            if m:
                miss[lg] = m
        ck(not miss, 'H8 i18n 6개 언어 — v169 사전 키 전부 존재', miss)
        ck(not ERRS, 'H9 콘솔 오류 0', ' | '.join(ERRS[:3]))
        ck(not HERR, 'H10 HTTP 4xx/404 0', ' | '.join(HERR[:3]))

    br.close()

print('')
bad = [r for r in RES if not r[1]]
print('=' * 64)
print('%d PASS / %d FAIL' % (len(RES) - len(bad), len(bad)))
for r in bad:
    print('  FAIL: %s  [%s]' % (r[0], r[2][:200]))
print('screenshots:', OUT)
sys.exit(1 if bad else 0)
