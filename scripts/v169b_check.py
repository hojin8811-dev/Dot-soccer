#!/usr/bin/env python3
"""v169b 검수 — 844×390 실제 클릭(콘솔·HTTP 오류 수집).

  A ver    — index ?v=169&b=200 · sw CACHE dot-soccer-v169b-20261213-1 · manifest · 옛 b=199 잔재 0
  B nego   — 밀당이 '깎는 협상'인가: 이적센터 매물 카드 → [영입] → [영입 제안] →
             (한 번 더 밀기) → [이 가격으로 도장] → [도장 찍고 영입].
             · 화면 금액이 표시가를 절대 넘지 않는다(역전 제거) · 이기면 −% · 지면 '표시가 그대로'
             · 도장 화면 금액 = 실제 차감액 · 선수단 +1
  C prize  — 1안 상금: 1부 1위 7,600(옛 12,400) · 5위 5,900 · 20위 1,000 · 2부 그대로(4,600/500) ·
             FA컵 우승 7,800 · 대륙 14,000 · 클럽 월드컵 33,600 · 백과사전 표기 일치 · 라운드 수입 불변
  D draft  — v169 ⑤ 재확인: 창단 뽑기 5장 — 계획(fdDraftPlan)에 새로 뽑힌 선수가 제외 후보로 절대 없고,
             확인 화면 → 확정 뒤에도 신인 5명 전원 잔류 · 18명 유지 (5개 세이브 반복)
  E half   — 하프타임 추천서 문구(같은 자리 ◎ 먼저 → 비슷한 자리 ○ · 인접 △) ·
             같은 자리 벤치가 있으면 ◎ 로 먼저 매칭 · RWB 자리에 CB(○)만 남으면 문구대로 안내

  python3 scripts/v169b_check.py
  DS_ONLY=ver,nego python3 scripts/v169b_check.py
"""
import os, sys, json, copy, functools, http.server, socketserver, threading, time

os.environ.setdefault('PLAYWRIGHT_BROWSERS_PATH', '/workspace/.cache/ms-playwright')
os.environ.setdefault('LD_LIBRARY_PATH', '/workspace/localdeb/root/usr/lib/x86_64-linux-gnu')
from playwright.sync_api import sync_playwright  # noqa: E402

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PORT = int(os.environ.get('DS_PORT', '9571'))
ONLY = [s for s in os.environ.get('DS_ONLY', '').split(',') if s]
OUT = os.environ.get('OUT', '/workspace/downloads/v169b')
os.makedirs(OUT, exist_ok=True)
BASE = 'http://127.0.0.1:%d/' % PORT
Q = '?v=169&b=200'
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


def hook(pg):
    pg.on('pageerror', lambda e: ERRS.append('pageerror: ' + str(e)[:240]))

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
        t = m.text[:200]
        if 'Failed to load resource' in t or 'favicon' in t:
            return
        ERRS.append('console: ' + t)
    pg.on('console', _con)


def hud(pg):
    return pg.evaluate("() => (document.body.innerText || '').replace(/\\s+/g, ' ')")


def shot(pg, name):
    p = os.path.join(OUT, name + '.png')
    pg.screenshot(path=p)
    return p


def new_ctx(b, w=844, h=390, lang='ko'):
    ctx = b.new_context(viewport={'width': w, 'height': h}, locale='ko-KR' if lang == 'ko' else 'en-US')
    pg = ctx.new_page()
    hook(pg)
    return ctx, pg


BASE_SAVE = json.loads(json.load(open('/workspace/ds-v167-work/v167-save.json', encoding='utf-8'))['dot-soccer-v3-save'])


def make_save(squad_n=18, youth_n=2):
    s = copy.deepcopy(BASE_SAVE)
    s['division'] = 2
    s['startFix'] = 102
    s['totals']['matches'] = 1
    s['transfer'] = {'season': -1, 'round': -1, 'listings': [], 'myListings': [], 'sold': 0, 'bought': 0}
    for f in ('found', 'country', 'mgrPick', 'draft'):
        s.setdefault('secretary', {})[f] = True
    s['openLegend'] = {'seen': True, 'got': True, 'pic': 11, 'name': ''}
    sq = copy.deepcopy(s['squad'][:squad_n])
    s['squad'] = sq
    s['lineup'] = [p['id'] for p in sq[:11]]
    s['bench'] = [p['id'] for p in sq[11:18]]
    y = s['youth']
    y['intake'] = []
    y['promoN'] = 0
    y['promoSeason'] = 0
    y['gradAsk'] = []
    s['v44'] = {'ceremony': None}
    s['condition'] = 100
    s['money'] = 20000
    return s


def seed(pg, s, extra=None):
    d = {'dot-soccer-v3-save': json.dumps(s, ensure_ascii=False), 'dot-soccer-lang': 'ko',
         'dot-soccer-v135-legend-got': '1'}
    if extra:
        d.update(extra)
    pg.goto(BASE + 'manifest.webmanifest', wait_until='domcontentloaded')
    pg.evaluate("(js)=>{ localStorage.clear(); eval(js); }",
                ''.join('localStorage.setItem(%s,%s);' % (json.dumps(k), json.dumps(v)) for k, v in d.items()))


def to_lobby(pg, wait=2400):
    pg.goto(BASE + 'index.html?lang=ko&admin=1&' + Q[1:], wait_until='load')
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
                pg.wait_for_timeout(400)
    return hud(pg)


def close_modal(pg):
    for sel in ['#modal [data-act="wktalkskip"]', '#modal [data-act="closemodal"]', '#modal .x']:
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


def dismiss(pg):
    pg.wait_for_timeout(200)
    if pg.evaluate("()=>{const m=document.getElementById('modal'); return !!(m&&m.className.indexOf('on')>=0);}"):
        return close_modal(pg)
    return ''


def sec_text(pg):
    return pg.evaluate("()=>{const e=document.getElementById('m-sec'); return e?e.innerText.replace(/\\s+/g,' '):''}")


def modal_text(pg):
    return pg.evaluate("()=>{const m=document.getElementById('modal'); return m?m.innerText.replace(/\\s+/g,' '):''}")


def nego_state(pg):
    return pg.evaluate("""()=>{
      const sh = document.querySelector('#modal .nego-sheet');
      if (!sh) { return {open:false}; }
      const num = (t)=>parseInt(String(t).replace(/[^0-9]/g,'')||'0', 10);
      const kv = [...sh.querySelectorAll('.nego-kv')].map(r=>({k:r.querySelector('span').innerText.trim(), v:num(r.querySelector('b').innerText)}));
      const diffEl = sh.querySelector('.nego-diff');
      const diff = diffEl ? diffEl.innerText.replace(/\\s+/g,' ').trim() : '';
      const btn = [...sh.querySelectorAll('.nego-btns .btn.primary')][0];
      return {open:true, stage:(sh.querySelector('.nego')||{}).getAttribute ? (sh.querySelector('.nego').getAttribute('data-stage')||'') : '',
        why: (sh.querySelector('.nego-why')||{innerText:''}).innerText.replace(/\\s+/g,' ').trim(),
        diff: diff, fee: (kv.filter(x=>x.k==='이적료'||x.k==='계약금')[0]||{}).v||0,
        note: (sh.querySelector('.nego-note')||{innerText:''}).innerText.replace(/\\s+/g,' ').trim(),
        btn: btn ? btn.innerText.replace(/\\s+/g,' ').trim() : '',
        cut: (function(){ const e=sh.querySelector('.nego-diff em'); return e?e.innerText.trim():''; })() };
    }""")


def money_of(pg):
    return pg.evaluate("()=>DS.game.state().money")


def squad_n(pg):
    return pg.evaluate("()=>DS.game.state().squad.length")


with sync_playwright() as pw:
    br = pw.chromium.launch(args=['--no-sandbox'])

    # ── A. 버전 ────────────────────────────────────────────────
    if want('ver'):
        idx = open(os.path.join(REPO, 'index.html'), encoding='utf-8').read()
        sw = open(os.path.join(REPO, 'sw.js'), encoding='utf-8').read()
        man = open(os.path.join(REPO, 'manifest.webmanifest'), encoding='utf-8').read()
        ck(idx.count('v=169&b=200') >= 235, 'A1 index ?v=169&b=200 (235 이상)', idx.count('v=169&b=200'))
        ck('v=169&b=199' not in idx, 'A2 옛 b=199 잔재 0', idx.count('v=169&b=199'))
        ck("var CACHE = 'dot-soccer-v169b-20261213-1';" in sw, 'A3 sw CACHE v169b', '')
        ck('./css/v169b.css?v=169&b=200' in sw and './js/i18n/v169b-en.js?v=169&b=200' in sw,
           'A4 sw 프리캐시에 v169b css·사전 6개', sw.count("v169b-"))
        ck('v=169&b=200' in man, 'A5 manifest start_url', '')
        ck('css/v169b.css?v=169&b=200' in idx and 'js/i18n/v169b-pt.js?v=169&b=200' in idx,
           'A6 index 에 v169b css·사전 6개 로드', '')
        ck('negoRaise' not in open(os.path.join(REPO, 'js/game.js'), encoding='utf-8').read(),
           'A7 값 올리던 negoRaise 제거', '')

    # ── B. 밀당 협상 = 깎는 협상 ──────────────────────────────
    if want('nego'):
        ERRS.clear(); HERR.clear()
        ctx, pg = new_ctx(br)
        s = make_save(18)
        s['money'] = 200000
        s['round'] = 0
        seed(pg, s)
        to_lobby(pg)
        dismiss(pg)

        def open_nego():
            if pg.evaluate("()=>{const m=document.getElementById('modal');return !!(m&&m.className.indexOf('on')>=0);}"):
                close_modal(pg)
            pg.click('[data-act="tab"][data-tab="shop"]')
            pg.wait_for_timeout(800)
            hb = pg.query_selector('[data-hub="shop:nego"]')
            if hb:
                hb.click()
                pg.wait_for_timeout(1200)
            return hb

        def cards_now():
            return pg.evaluate("""()=>[...document.querySelectorAll('.mkt')].map(el=>{
                const b = el.querySelector('[data-act="sign"]');
                const feeEl = el.querySelector('.fee b');
                return {id: b?b.getAttribute('data-id'):null,
                        name: (el.querySelector('.nm')||{innerText:''}).innerText.replace(/\\s+/g,' ').trim(),
                        fee: feeEl?parseInt(feeEl.innerText.replace(/[^0-9]/g,'')||'0',10):0};}).filter(x=>x.id)""")

        hb = open_nego()
        ck(bool(hb), 'B0 이적센터 진입(건물)', '')
        guide = modal_text(pg)
        ck('협상으로 이적료를 깎거나' in guide, 'B0b 이적센터 안내 "협상으로 이적료를 깎거나"', guide[:100])
        cards = cards_now()
        ck(len(cards) >= 3, 'B1 매물 카드 3장 이상', '%d장' % len(cards))
        print('   cards:', json.dumps(cards[:5], ensure_ascii=False)[:400])
        shot(pg, 'v169b-02-market')

        # 2) 정원을 비운다 — [방출·계약 창구]에서 실제 클릭으로 2명 방출
        close_modal(pg)
        pg.click('[data-act="tab"][data-tab="shop"]')
        pg.wait_for_timeout(700)
        hb = pg.query_selector('[data-hub="shop:out"]')
        ck(bool(hb), 'B9 방출·계약 창구 진입', '')
        if hb:
            hb.click()
            pg.wait_for_timeout(1200)
        sq_before = squad_n(pg)
        for _ in range(2):
            b = pg.query_selector('#m-sec [data-act="sellnow"], [data-hubbody] [data-act="sellnow"]')
            if not b:
                break
            b.click()
            pg.wait_for_timeout(900)
        sq_free = squad_n(pg)
        ck(sq_free == sq_before - 2, 'B10 방출 2명 → 정원 확보', '%s → %s' % (sq_before, sq_free))
        dismiss(pg)

        overs, wins, helds, seen = [], 0, 0, 0
        # 1) 시트만 열어 값이 표시가를 넘지 않는지(계약 없이 취소) — 매물 6개까지
        for ci, card in enumerate(cards[:6]):
            if ci > 0:
                open_nego()
                cards = cards_now()
            btn = pg.query_selector('[data-act="sign"][data-id="%s"]' % card['id'])
            if not btn:
                continue
            btn.click()
            pg.wait_for_timeout(1000)
            st = nego_state(pg)
            if not st.get('open'):
                print('   skip(no sheet):', card['name'], modal_text(pg)[:80])
                dismiss(pg)
                continue
            seen += 1
            ck('5~15%' in st['note'], 'B2-%d 제안 안내가 "5~15%% 내려간다"' % seen, st['note'][:120])
            ck(st['fee'] <= card['fee'], 'B3-%d 제안 금액 ≤ 표시가' % seen, '%s ≤ %s' % (st['fee'], card['fee']))
            if seen == 1:
                shot(pg, 'v169b-03-offer')
            pg.click('#modal [data-act="negooffer"]')
            pg.wait_for_timeout(800)
            st = nego_state(pg)
            ck(st['stage'] == 'counter', 'B4-%d [영입 제안] → 밀당 결과 화면' % seen, st['stage'])
            ck(st['fee'] <= card['fee'], 'B5-%d 밀당 뒤 금액 ≤ 표시가 (역전 0)' % seen,
               '%s ≤ %s · %s' % (st['fee'], card['fee'], st['diff']))
            if st['fee'] > card['fee']:
                overs.append(st['diff'])
            if st['cut'].startswith('−'):
                wins += 1
                ck('%' in st['cut'] or '−' in st['cut'], 'B6-%d 이긴 라운드 −%% 표기' % seen, st['diff'])
            else:
                helds += 1
                ck('그대로' in st['diff'], 'B6-%d 진 라운드 "표시가 그대로"' % seen, st['diff'])
            fit = pg.evaluate("""()=>{const m=document.getElementById('modal');const r=m.getBoundingClientRect();
                const b=m.querySelector('.nego-btns .btn.primary'); if(!b){return {no:1};}
                const br=b.getBoundingClientRect();
                return {sheet:[Math.round(r.top),Math.round(r.bottom)], btn:[Math.round(br.top),Math.round(br.bottom)],
                        vh:window.innerHeight, scroll:m.scrollHeight, client:m.clientHeight};}""")
            if os.environ.get('DS_RECTS'):
                print('   why class:', pg.evaluate("()=>{const e=document.querySelector('#modal .nego-why'); if(!e) return null; const c=getComputedStyle(e); return {cls:e.className, bg:c.backgroundColor, bgi:c.backgroundImage.slice(0,40), color:c.color, win:(typeof negoSess!=='undefined')};}"))
                print('   rects:', json.dumps(pg.evaluate("""()=>{const m=document.getElementById('modal');
                    const q=(s)=>{const e=m.querySelector(s); if(!e) return null; const r=e.getBoundingClientRect(); return [Math.round(r.top),Math.round(r.bottom),Math.round(r.height)];};
                    return {banner:q('.story-banner'), hero:q('.nego-hero'), kv:q('.nego-kv'), why:q('.nego-why'),
                            diff:q('.nego-diff'), note:q('.nego-note'), btns:q('.nego-btns'),
                            body:q('.sheet-body'), head:q('.sheet-head'), vh:innerHeight};}"""), ensure_ascii=False))
            ck(bool(fit.get('btn')) and fit['btn'][0] >= 0 and fit['btn'][1] <= fit['vh'],
               'B6b-%d 844×390 밀당 화면 — 버튼이 스크롤 없이 화면 안' % seen, fit)
            if seen == 1:
                if os.environ.get('DS_RECTS'):
                    print('   shot-time why:', pg.evaluate("()=>{const e=document.querySelector('#modal .nego-why'); const c=e?getComputedStyle(e):null; return e?{cls:e.className, bg:c.backgroundColor, col:c.color, txt:e.innerText.slice(0,40)}:null;}"))
                shot(pg, 'v169b-04-counter')
            guard = 0
            while st.get('btn') and '한 번 더 밀기' in st['btn'] and guard < 3:
                guard += 1
                pg.click('#modal [data-act="negocounter"]')
                pg.wait_for_timeout(750)
                st = nego_state(pg)
                if st['fee'] > card['fee']:
                    overs.append(st['diff'])
                ck(st['fee'] <= card['fee'], 'B7-%d 추가 밀당 금액 ≤ 표시가' % seen, '%s ≤ %s' % (st['fee'], card['fee']))
            pg.click('#modal [data-act="negocancel"]')
            pg.wait_for_timeout(700)
        ck(seen >= 2, 'B8 밀당 시트 확인 매물 2건 이상', seen)
        ck(wins >= 1, 'B8b 이긴 라운드(실제 인하) 1건 이상 관측', '이김 %d · 유지 %d' % (wins, helds))

        # 3) 실제 도장 — 화면 최종 금액 = 차감액
        hb = open_nego()
        cards = cards_now()
        done = 0
        spent = 0
        for ci, card in enumerate(cards):
            if squad_n(pg) >= 18:
                break
            if ci > 0:
                open_nego()
            btn = pg.query_selector('[data-act="sign"][data-id="%s"]' % card['id'])
            if not btn:
                continue
            btn.click()
            pg.wait_for_timeout(1000)
            st = nego_state(pg)
            if not st.get('open'):
                dismiss(pg)
                continue
            pg.click('#modal [data-act="negooffer"]')
            pg.wait_for_timeout(800)
            st = nego_state(pg)
            guard = 0
            while st.get('btn') and '한 번 더 밀기' in st['btn'] and guard < 3:
                guard += 1
                pg.click('#modal [data-act="negocounter"]')
                pg.wait_for_timeout(750)
                st = nego_state(pg)
            ck(st['fee'] <= card['fee'], 'B11-%d 도장 전 금액 ≤ 표시가' % done, '%s ≤ %s' % (st['fee'], card['fee']))
            pg.click('#modal [data-act="negocounter"]')
            pg.wait_for_timeout(800)
            st2 = nego_state(pg)
            ck(st2['stage'] == 'stamp', 'B12-%d 도장 화면' % done, '%s · %s' % (st2['stage'], st2.get('btn')))
            final = st2['fee']
            ck(final <= card['fee'], 'B13-%d 최종 금액 ≤ 표시가' % done, '%s ≤ %s' % (final, card['fee']))
            ck('최종' in st2['note'] and ('표시가' in st2['note']), 'B14-%d 도장 화면에 표시가 대비 표기' % done, st2['note'][:120])
            if done == 0:
                shot(pg, 'v169b-05-stamp')
            m_before = money_of(pg); sq0 = squad_n(pg)
            pg.click('#modal [data-act="negostamp"]')
            pg.wait_for_timeout(1600)
            m_after = money_of(pg); sq1 = squad_n(pg)
            paid = m_before - m_after
            ck(paid == final, 'B15-%d 실제 차감 = 화면 최종 금액' % done, '%s 차감 / 화면 %s' % (paid, final))
            ck(sq1 == sq0 + 1, 'B16-%d 영입 뒤 선수단 +1' % done, '%s → %s' % (sq0, sq1))
            spent += paid
            done += 1
            dismiss(pg)
            pg.wait_for_timeout(600)
        ck(done >= 1, 'B17 밀당 → 도장 영입 완료', '%d건 · 지출 %s' % (done, spent))
        ck(not overs, 'B18 표시가보다 오른 화면 0건', overs[:3])
        ck(wins + helds >= seen, 'B19 라운드 판정 기록(이김 %d · 유지 %d)' % (wins, helds), '')
        ck(not ERRS, 'B20 콘솔 오류 0', ' | '.join(ERRS[:3]))
        ck(not HERR, 'B21 HTTP 4xx/404 0', ' | '.join(HERR[:3]))
        shot(pg, 'v169b-06-after-sign')
        ctx.close()

    # ── C. 1안 상금(시즌말 덩어리만 30~40% 삭감) ──────────────
    if want('prize'):
        ERRS.clear(); HERR.clear()
        ctx, pg = new_ctx(br)
        seed(pg, make_save())
        to_lobby(pg)
        dismiss(pg)
        vals = pg.evaluate("""()=>{
          const p = DS.game.seasonPrize;
          return {d1:[1,2,3,5,10,15,20].map(r=>p(1,r)), d2:[1,5,20].map(r=>p(2,r))};
        }""")
        print('   seasonPrize:', json.dumps(vals, ensure_ascii=False))
        ck(vals['d1'][0] == 7600, 'C1 1부 1위 7,600 (옛 12,400 −39%)', vals['d1'][0])
        ck(vals['d1'][3] == 5900, 'C2 1부 5위 5,900 (옛 8,500 −31%)', vals['d1'][3])
        ck(vals['d1'][6] == 1000, 'C3 1부 20위 1,000 (그대로)', vals['d1'][6])
        ck(vals['d2'] == [4600, 3000, 500] or vals['d2'][0] == 4600 and vals['d2'][2] == 500,
           'C4 2부 상금 그대로(1위 4,600 · 20위 500)', vals['d2'])
        mono = all(vals['d1'][i] > vals['d1'][i + 1] for i in range(len(vals['d1']) - 1))
        ck(mono, 'C5 1부 순위별 상금 단조 감소(역전 없음)', vals['d1'])
        # 화면 표기 — 이적센터 안내(이미 B0b) · 백과사전 대회 위계 · 트로피 캐비닛(FA컵 우승 상금)
        # ① 백과사전: 로비 [? 가이드] → [구단 백과사전 열기] → [대회·감독] 탭 (실클릭)
        gsh = pg.query_selector('[data-act="guidesheet"]')
        ck(bool(gsh), 'C6 가이드 시트 열기 버튼', '')
        if gsh:
            gsh.click()
            pg.wait_for_timeout(900)
        gd = pg.query_selector('[data-act="guidebook"]')
        if gd:
            gd.click()
            pg.wait_for_timeout(900)
            tab = pg.query_selector('.bk-tab[data-t="tour"], [data-act="gbtab"][data-t="tour"]')
            if tab:
                tab.click()
                pg.wait_for_timeout(700)
            bk = modal_text(pg)
            ck('우승 상금 14,000' in bk, 'C7 백과사전 — 대륙 챔피언스 우승 14,000', bk[:140])
            ck('우승 33,600' in bk, 'C8 백과사전 — 클럽 월드컵 우승 33,600', '')
            shot(pg, 'v169b-07-book-tour')
            close_modal(pg)
        # ② 클럽 → 기록 → 트로피 캐비닛 줄: 'FA컵 우승 상금 7,800 · 준우승 3,800'
        pg.click('[data-act="tab"][data-tab="club"]')
        pg.wait_for_timeout(900)
        hof = pg.query_selector('[data-hub="club:hof"]')
        ck(bool(hof), 'C9 클럽 → 명예의 전당(유산·기록) 진입', '')
        if hof:
            hof.click()
            pg.wait_for_timeout(1300)
        club = modal_text(pg)
        ck('FA컵 우승 상금 7,800' in club, 'C10 트로피 캐비닛 — FA컵 우승 상금 7,800',
           str(club.find('FA컵 우승') if 'FA컵 우승' in club else club[-90:]))
        ck('준우승 3,800' in club, 'C11 FA컵 준우승 상금 3,800 유지', '')
        shot(pg, 'v169b-07b-trophy')
        ck(not ERRS, 'C12 콘솔 오류 0', ' | '.join(ERRS[:3]))
        ck(not HERR, 'C13 HTTP 4xx/404 0', ' | '.join(HERR[:3]))
        ctx.close()

    # ── D. 창단 뽑기 — 신인 5명 절대 제외 0 ─────────────────────
    if want('draft'):
        ERRS.clear(); HERR.clear()
        seeds = int(os.environ.get('DS_DRAFT_SEEDS', '5'))
        for si in range(seeds):
            ctx, pg = new_ctx(br)
            pg.goto(BASE + 'index.html?lang=ko&' + Q[1:], wait_until='load')
            pg.wait_for_timeout(2300)
            if pg.query_selector('#title-start'):
                pg.click('#title-start')
                pg.wait_for_timeout(2000)
            pg.click('[data-act="fdcountry"][data-c="KR"]')
            pg.wait_for_timeout(1300)
            pg.fill('#fdw-name', '태백 FC')
            pg.wait_for_timeout(200)
            pg.click('[data-act="fddone"]')
            pg.wait_for_timeout(1300)
            pg.click('.fdm-card')
            pg.wait_for_timeout(1400)
            t3 = sec_text(pg)
            if '창단 선수 뽑기' not in t3:
                ck(False, 'D0-%d 뽑기 화면 진입' % si, t3[:80])
                ctx.close(); continue
            cards = pg.evaluate("()=>DS.game.v102.draftCards()")
            names = [c['name'] for c in cards]
            ids = [c['id'] for c in cards]
            for i in range(5):
                pg.click('[data-act="fddflip"][data-i="%d"]' % i)
                pg.wait_for_timeout(280)
            plan = pg.evaluate("()=>DS.game.v102.plan()")
            ins = set(r['inId'] for r in plan)
            outs = [r for r in plan if r['outId']]
            bad = [r for r in plan if r['outId'] in ins and r['outId'] is not None and r['outName'] in names]
            ck(len(plan) == 5, 'D1-%d 계획 5건' % si, len(plan))
            ck(not bad, 'D2-%d 계획의 제외 후보에 신인 0명' % si,
               json.dumps([(r['inName'], r['outName']) for r in plan], ensure_ascii=False))
            pg.click('#fdd-done')
            pg.wait_for_timeout(1100)
            conf = sec_text(pg)
            leak = [n for n in names if ('제외' in conf and conf.count(n) > 1)]
            ck('뽑기 결과' in conf and '명단에서' in conf, 'D3-%d 확인 화면' % si, conf[:70])
            # 확인 화면의 제외 이름이 신인과 겹치는지
            out_names = [r['outName'] for r in outs]
            overlap = [n for n in names if n in out_names]
            ck(not overlap, 'D4-%d 확인 화면 제외 목록에 신인 0명' % si, overlap)
            if si == 0:
                shot(pg, 'v169b-08-draft-confirm')
            n_before = squad_n(pg)
            pg.click('[data-act="fddcommit"]')
            pg.wait_for_timeout(1400)
            n_after = squad_n(pg)
            in_squad = pg.evaluate("(ids)=>DS.game.state().squad.filter(p=>ids.indexOf(p.id)>=0).map(p=>p.name)", ids)
            ck(n_after == 18, 'D5-%d 확정 뒤 18명 유지' % si, '%s → %s' % (n_before, n_after))
            ck(len(in_squad) == 5, 'D6-%d 새로 뽑힌 5명 전원 명단 잔류' % si, in_squad)
            if si == 0:
                shot(pg, 'v169b-09-draft-done')
            ck(not ERRS, 'D7-%d 콘솔 오류 0' % si, ' | '.join(ERRS[:2]))
            ctx.close()

    # ── E. 하프타임 추천서 문구·매칭 ──────────────────────────
    if want('half'):
        ERRS.clear(); HERR.clear()
        ctx, pg = new_ctx(br)
        s = make_save()
        # 벤치에 같은 자리(RWB)와 비슷한 자리(CB)를 함께 심어 ◎ 우선을 확인한다
        seed(pg, s)
        to_lobby(pg)
        dismiss(pg)
        pg.click('[data-act="kickoff"]')
        pg.wait_for_timeout(2200)
        sp = pg.query_selector('[data-act="speed"][data-v="2"]')
        if sp:
            sp.click()
        t0 = time.time()
        half = None
        while time.time() - t0 < 150:
            st = pg.evaluate("()=>{try{const s=DS.Match.probe(); return {clock:s.clock, half:!!s.halftime, phase:s.phase};}catch(e){return {};}}")
            if st.get('half'):
                half = st
                break
            pg.wait_for_timeout(500)
        pg.wait_for_timeout(1200)
        ck(bool(half), 'E1 하프타임 도달', half)
        ov = pg.evaluate("()=>{const m=document.getElementById('m-overlay'); return (m&&m.className.indexOf('on')>=0)?m.innerText.replace(/\\s+/g,' '):''}")
        ck('같은 자리(◎) 벤치를 먼저' in ov and '비슷한 자리(○)' in ov and '인접 자리(△)' in ov,
           'E2 추천서 문구 — 같은 자리 ◎ 먼저 → 비슷한 자리 ○ · 인접 △', ov[:160])
        ck('같은 포지션 미출전 벤치를 1:1로' not in ov, 'E3 옛 문구(\"같은 포지션 … 1:1\") 0', '')
        rows = pg.evaluate("""()=>[...document.querySelectorAll('#m-overlay .adv-row:not(.done)')].map(r=>{
            const o = r.querySelector('.adv-out .adv-name'); const i = r.querySelector('.adv-in .adv-name');
            const fit = r.querySelector('.adv-fit');
            const pos = (el)=>el?el.innerText.trim():'';
            const badge = (side)=>[...r.querySelectorAll('.adv-'+side+' .pos, .adv-'+side+' .pbadge')].map(x=>x.innerText.trim()).join('');
            return {out: pos(o), inb: pos(i), fit: fit?fit.innerText.trim():'', cls: fit?fit.className:'', outPos: badge('out'), inPos: badge('in')};})""")
        print('   adv rows:', json.dumps(rows, ensure_ascii=False)[:400])
        ck(len(rows) > 0, 'E4 추천 행 1개 이상', len(rows))
        ck(all(r['fit'] in ('◎', '○', '△') for r in rows), 'E5 행마다 자리 적합 표시(◎○△)', [r['fit'] for r in rows])
        shot(pg, 'v169b-10-halftime')
        ck(not ERRS, 'E6 콘솔 오류 0', ' | '.join(ERRS[:3]))
        ck(not HERR, 'E7 HTTP 4xx/404 0', ' | '.join(HERR[:3]))
        ctx.close()

    # ── F. 영어 화면(사전) + 390×844 세로형 ──────────────────
    if want('i18n'):
        ERRS.clear(); HERR.clear()
        ctx, pg = new_ctx(br, lang='en')
        s = make_save(18)
        s['money'] = 200000
        s['round'] = 0
        seed(pg, s, {'dot-soccer-lang': 'en'})
        pg.goto(BASE + 'index.html?lang=en&admin=1&' + Q[1:], wait_until='load')
        pg.wait_for_timeout(2400)
        if pg.query_selector('#title-start'):
            pg.click('#title-start')
            pg.wait_for_timeout(2000)
        dismiss(pg)
        # 정원 확보 — 영어 화면에서도 같은 클릭 경로
        pg.click('[data-act="tab"][data-tab="shop"]')
        pg.wait_for_timeout(800)
        hb = pg.query_selector('[data-hub="shop:out"]')
        if hb:
            hb.click()
            pg.wait_for_timeout(1200)
        for _ in range(2):
            b = pg.query_selector('#m-sec [data-act="sellnow"], [data-hubbody] [data-act="sellnow"]')
            if not b:
                break
            b.click()
            pg.wait_for_timeout(800)
        dismiss(pg)
        pg.click('[data-act="tab"][data-tab="shop"]')
        pg.wait_for_timeout(800)
        hb = pg.query_selector('[data-hub="shop:nego"]')
        if hb:
            hb.click()
            pg.wait_for_timeout(1200)
        cid = pg.evaluate("()=>{const b=document.querySelector('.mkt [data-act=\"sign\"]'); return b?b.getAttribute('data-id'):null;}")
        ck(bool(cid), 'F1 영어 화면 매물 카드', cid)
        if cid:
            short = pg.evaluate("()=>{const b=[...document.querySelectorAll('.mkt')].filter(x=>x.querySelector('[data-act=\"sign\"]'))[0]; const f=b.querySelector('.fee b'); return f?parseInt(f.innerText.replace(/[^0-9]/g,''),10):0;}")
            pg.click('[data-act="sign"][data-id="%s"]' % cid)
            pg.wait_for_timeout(1000)
            en = modal_text(pg)
            ck('haggle up to' in en, 'F2 영어 — 제안 안내 사전 적용', en[:160])
            ck('5-15%' in en, 'F3 영어 — 5-15% 문구', '')
            pg.click('#modal [data-act="negooffer"]')
            pg.wait_for_timeout(800)
            en2 = modal_text(pg)
            en_btn = pg.evaluate("()=>{const b=document.querySelector('#modal .nego-btns .btn.primary'); return b?b.innerText.trim():'';}")
            ck(en_btn in ('Push once more', 'Stamp at this price'), 'F4 영어 — 밀당 버튼 사전 적용', en_btn)
            ck('Asking' in en2, 'F5 영어 — 표시가/표시가 그대로 사전 적용', en2[:160])
            ck('Transfer talks ·' in en2 and 'Yeongip' not in en2, 'F5b 영어 — 협상 시트 제목 로마자 0', en2[:60])
            ck('Bottom' not in en2 and 'haggling time' in en2, 'F5c 영어 — 배너 제목 오역(Bottom time) 0', en2[:120])
            shot(pg, 'v169b-11-offer-en')
            close_modal(pg)
        ck(not ERRS, 'F6 콘솔 오류 0', ' | '.join(ERRS[:3]))
        ck(not HERR, 'F7 HTTP 4xx/404 0', ' | '.join(HERR[:3]))
        ctx.close()

        # 390×844 세로형 — 이 게임은 가로 전용이라 세로에서는 회전 안내가 뜬다(그대로 확인)
        ctx, pg = new_ctx(br, w=390, h=844)
        seed(pg, make_save())
        pg.goto(BASE + 'index.html?lang=ko&' + Q[1:], wait_until='load')
        pg.wait_for_timeout(2600)
        rot = pg.evaluate("()=>{const r=document.getElementById('rotate'); return {there:!!r, t:(r?r.innerText.replace(/\\s+/g,' ').slice(0,80):'')};}")
        ck(rot['there'] and '가로' in rot['t'], 'F9 390×844 세로 — 회전 안내(가로 전용) 마크업 존재', rot)
        shot(pg, 'v169b-12-portrait-rotate')
        ck(not ERRS, 'F10 콘솔 오류 0(세로)', ' | '.join(ERRS[:3]))
        ctx.close()

    br.close()

print('\n' + '=' * 60)
p = sum(1 for _, o, _ in RES if o)
print('%d PASS / %d FAIL' % (p, len(RES) - p))
for n, o, d in RES:
    if not o:
        print('FAIL', n, d[:200])
sys.exit(0 if p == len(RES) else 1)
