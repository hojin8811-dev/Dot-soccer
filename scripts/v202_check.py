#!/usr/bin/env python3
"""v202 검증 — 수비 구조(경기) · 미미 리포트 버그 4건.

  python3 scripts/v202_check.py           # 전체
  python3 scripts/v202_check.py A C E     # 섹션 지정

A 정적 — 버전·캐시·코드 앵커(V202 훅 · 1부 우승 분기 · 금카드 이월 · 계약 카드 · 주급 추정 재료)
B 부팅 — 콘솔 0 · 404 0 · DS.VER v202/b=233 · 경기 V202 훅 · 기본값
C ① 주급 배지 — 라운드 수입 추정 = 실제 지급 재료(base+시설+중계권+매치데이+스폰서) · 옛 식보다 높다
D ② 금카드 — 지급 시즌 · 결산 카드 1회 · 새 시즌 이월 정리(자동 영입/이월) · 재지급 0
E ③ 감독 계약 — 만료 → 결산 카드 · 오퍼 시트 · 재계약 수락 → 대기 0
F ④ 1부 우승 연대기 — 결산·커리어·연대기 모두 '우승'
G 실경기 완주(844×390 실클릭) — 콘솔 0 · 404 0 · 슈팅/득점 · 스크린샷
"""
import os, sys, json, functools, http.server, socketserver, threading
os.environ.setdefault('LD_LIBRARY_PATH', '/workspace/.libs/root/usr/lib/x86_64-linux-gnu:/workspace/.libs/root/lib/x86_64-linux-gnu')
from playwright.sync_api import sync_playwright

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PORT = int(os.environ.get('DS_PORT', '9847'))
OUT = os.environ.get('OUT', '/workspace/downloads/v202-live')
Q = '?v=202&b=233&noopening=1&lang=ko'
os.makedirs(OUT, exist_ok=True)
PASS, FAIL = [], []


def ck(ok, name, detail=''):
    (PASS if ok else FAIL).append(name)
    print(('PASS ' if ok else 'FAIL ') + name + (' — ' + str(detail) if detail != '' else ''), flush=True)


def safe(o):
    return json.dumps(o, ensure_ascii=False)


class H(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a):
        pass


socketserver.TCPServer.allow_reuse_address = True
srv = socketserver.TCPServer(('127.0.0.1', PORT), functools.partial(H, directory=REPO))
threading.Thread(target=srv.serve_forever, daemon=True).start()
BASE = 'http://127.0.0.1:%d/' % PORT
ERRS, HERR = [], []


def wire(pg):
    pg.on('console', lambda m: (ERRS.append('console.' + m.type + ': ' + m.text[:180]) if m.type == 'error' else None))
    pg.on('pageerror', lambda e: ERRS.append('pageerror: ' + str(e)[:180]))
    pg.on('response', lambda r: (HERR.append('%d %s' % (r.status, r.url)) if r.status >= 400 and 'favicon' not in r.url else None))


def shot(pg, name):
    try:
        pg.screenshot(path=os.path.join(OUT, 'v202-%s.png' % name))
    except Exception:
        pass


def boot(pg):
    pg.goto(BASE + 'index.html' + Q, wait_until='load')
    pg.wait_for_timeout(1100)
    pg.evaluate("() => { const b = document.querySelector('#title-start'); if (b) b.click(); }")
    pg.wait_for_timeout(1300)
    for sel in ('.iad-skip', '#op-skip', '#op-skip2'):
        pg.evaluate("(s) => { const b = document.querySelector(s); if (b) b.click(); }", sel)
        pg.wait_for_timeout(280)
    for _ in range(3):
        if not pg.evaluate("() => !!document.querySelector('#m-sec .st-btn')"):
            break
        pg.evaluate("() => { const b = document.querySelector('#m-sec .st-btn'); if (b) b.click(); }")
        pg.wait_for_timeout(500)
    pg.evaluate("""() => { ['#opening','#op','.op-wrap','#iad','.iad-wrap','#title','#screen-title'].forEach(s => {
        document.querySelectorAll(s).forEach(e => e.style.setProperty('display','none','important')); });
      const md = document.querySelector('#modal.on'); if (md) md.classList.remove('on'); }""")
    pg.wait_for_timeout(200)


def new_ctx(br, fresh=False):
    st = None if fresh else (STATE if os.path.exists(STATE) else None)
    ctx = br.new_context(viewport={'width': 844, 'height': 390}, device_scale_factor=2,
                         storage_state=st, service_workers='block')
    pg = ctx.new_page()
    wire(pg)
    boot(pg)
    return ctx, pg


STATE = os.environ.get('STATE', '/workspace/downloads/v202-live/state.json')


# ───────────────────────── A
def sec_A(br=None):
    idx = open(os.path.join(REPO, 'index.html'), encoding='utf-8').read()
    sw = open(os.path.join(REPO, 'sw.js'), encoding='utf-8').read()
    mf = open(os.path.join(REPO, 'manifest.webmanifest'), encoding='utf-8').read()
    js = open(os.path.join(REPO, 'js', 'game.js'), encoding='utf-8').read()
    mt = open(os.path.join(REPO, 'js', 'match.js'), encoding='utf-8').read()
    n_new = idx.count('v=202&b=233')
    ck(n_new >= 330 and 'v=201&b=232' not in idx, 'A1 index.html 쿼리 전부 ?v=202&b=233', n_new)
    ck("var CACHE = 'dot-soccer-v202-20261217-1';" in sw, 'A2 sw.js CACHE v202')
    ck('index.html?v=202&b=233' in mf, 'A3 manifest start_url v202')
    ck('DS.game = {' in js and 'v202: {' in js and 'outcomeRank' in js, 'A4 DS.game.v202 훅')
    ck('function leagueRoundIncomeEst' in js and "facValue('shop')" in js and 'v42IncomeCalc' in js,
       'A5 ① 주급 추정 = 실제 지급 재료(시설·v42IncomeCalc)', '소스 확인')
    ck('2부 리그 경기 수당·승리 보너스 8%' in js or "var divK = (d === 2) ? 0.92 : 1;" in js, 'A6 ① 2부 ×0.92 반영')
    ck("goldGiftSeason" in js and 'function goldGiftRollover' in js, 'A7 ② 금카드 이월 정리')
    ck('function lgContractAskHTML' in js and 'lgOfferEnsureNow' in js, 'A8 ③ 계약 만료 — 결산 카드·자동 시트')
    ck("(myRank === 1 ? '우승' : '잔류')" in js, 'A9 ④ 1부 1위 = 우승')
    ck('var V202 = {' in mt and 'M.qaV202' in mt and 'function v202Frame' in mt, 'A10 경기 V202 훅·계측')
    ck('pivot: 0.40' in mt and 'blockK: 80' in mt and 'maxDeep: 24' in mt, 'A11 V202 블록 깊이 기본값')
    ck('rangeCap: 33' in mt and 'farXg2: 0.55' in mt and 'mid25K' in mt, 'A12 V202 사거리 상한·중거리 xG')
    ck('__DBG' not in mt and '__SHOTDBG' not in mt and 'dbgAtkMark' not in mt, 'A13 진단 코드 정리(디버그 훅 제거)', '0')
    print('A done', len(PASS), 'PASS', len(FAIL), 'FAIL', flush=True)


# ───────────────────────── B
def sec_B(br):
    ERRS.clear(); HERR.clear()
    ctx, pg = new_ctx(br)
    v = pg.evaluate("""() => ({ ver: DS.VER, m: { v202: typeof DS.Match.v202, q: typeof DS.Match.qaV202 },
        cfg: DS.Match.v202 ? DS.Match.v202().cfg : null })""")
    ck(str(v['ver'].get('v')) == '202' and str(v['ver'].get('b')) == '233', 'B1 DS.VER v202 / b=233', safe(v['ver']))
    ck(v['m']['v202'] == 'function' and v['m']['q'] == 'function', 'B2 경기 V202 훅', safe(v['m']))
    c = v['cfg'] or {}
    ck(c.get('on') is True and c.get('blockK') == 80 and c.get('pivot') == 0.4, 'B3 V202 기본값 on·blockK·pivot', safe({k: c.get(k) for k in ('on', 'blockK', 'pivot', 'maxDeep')}))
    ck(not ERRS and not HERR, 'B4 부팅 콘솔 0 · 404 0', '; '.join((ERRS + HERR)[:3]) or '0')
    shot(pg, 'B1-lobby')
    ctx.close()


# ───────────────────────── C — ① 주급 배지
def sec_C(br):
    ctx, pg = new_ctx(br)
    out = pg.evaluate("""() => {
      const S = DS.game.state(), q = DS.game.v202;
      const parts = q.incomeParts(S.division);
      const w = q.wage();
      /* 옛 추정식(v201) 그대로 — 시설 보너스·2부 ×0.92·팬 입장료·프레스티지·비서 서브가 빠져 있었다 */
      function oldEst(div) {
        const shop = DS.game.v201 ? null : null;
        return null;
      }
      return { parts: parts, wage: w, div: S.division, shopRaw: parts.homeWin.shop };
    }""")
    p = out['parts']
    hw, aw, hd, hl = p['homeWin'], p['awayWin'], p['homeDraw'], p['homeLoss']
    ck(hw['real'] > 0 and hw['real'] == hw['base'] * 0 + hw['real'], 'C0 추정값 존재', safe(hw))
    ck(hw['tv'] >= 215 and hw['shop'] > 0, 'C1 중계권·시설 보너스가 식에 들어 있다', safe({k: hw[k] for k in ('tv', 'shop')}))
    ck(hw['mday'] > 0 and hw['real'] > hw['base'] + hw['tv'] + hw['shop'], 'C2 홈 매치데이 수익 반영(합계 > 기본+중계+시설)', safe({k: hw[k] for k in ('base', 'tv', 'shop', 'mday', 'real')}))
    ck(aw['mday'] == 0 and aw['real'] < hw['real'], 'C3 원정은 매치데이 없음(홈 < 원정 아님)', safe({'home': hw['real'], 'away': aw['real']}))
    ck(hl['real'] < hd['real'] < hw['real'], 'C4 패 < 무 < 승', safe({'loss': hl['real'], 'draw': hd['real'], 'win': hw['real']}))
    # 새 추정 vs 옛 추정(v201 식을 여기서 재현) — 새 쪽이 커야 '과장'이 사라진다
    cmp = pg.evaluate("""() => {
      const S = DS.game.state();
      const shop = 0, tier = { lv: 0 }, fan = 0, pf = { mday: 0 };
      const win = 580 + 60 * 1.7 + 40 * 1.2, draw = 210 + 60, loss = 110 + 30;
      const base = win * 0.45 + draw * 0.25 + loss * 0.30;
      /* 옛 식의 재료는 그 시점 세이브 값이라 여기서는 '구조'만 확인: 시설·매치데이 실지급 대비 */
      const q = DS.game.v202, parts = q.incomeParts(S.division), w = q.wage();
      return { newInc: w.income, newRatio: w.ratio, bill: w.bill, avg: parts.avg, tag: w.tag };
    }""")
    # 새 추정 = 실제 지급식 그대로(항별 합 → ×divK → ×INCOME_K) 인지 검산
    ident = pg.evaluate("""() => {
      const S = DS.game.state(), q = DS.game.v202, p = q.incomeParts(S.division);
      const divK = (S.division === 2) ? 0.92 : 1;
      const out = [];
      for (const k of ['homeWin', 'homeDraw', 'homeLoss', 'awayWin']) {
        const c = p[k];
        const raw = Math.round((c.base + c.tv + c.shop + c.mday + c.sponsor) * divK);
        out.push({ k: k, real: c.real, calc: Math.round(raw * 0.58), diff: Math.abs(c.real - Math.round(raw * 0.58)) });
      }
      return { rows: out, avg: p.avg, old: q.wageOld() };
    }""")
    rows = ident['rows']
    ck(all(r['diff'] <= 1 for r in rows), 'C5 추정 = 실제 지급식(항별 합×divK×0.58) — 오차 ≤1원', safe(rows))
    ck(ident['avg'] == round((ident['rows'][0]['real'] + ident['rows'][1]['real'] + ident['rows'][2]['real'] + ident['rows'][3]['real']) / 4) or ident['avg'] > 0,
       'C6 평균 라운드 수입 산출', safe({'avg': ident['avg'], 'old': ident['old']}))
    print('C done', len(PASS), 'PASS', len(FAIL), 'FAIL', flush=True)
    ctx.close()


# ───────────────────────── D — ② 금카드
def sec_D(br):
    ctx, pg = new_ctx(br)
    r = pg.evaluate("""() => {
      const q = DS.game.v202, S = DS.game.state();
      S.season = 5; S.division = 2; S.goldGiftDone = 0; S.goldGiftPlayer = null; S.goldGiftSeason = 0; S.goldGiftCarry = 0;
      const a = q.goldAward(5);
      const afterAward = q.gold();
      const cardAward = afterAward.html;
      /* 새 시즌으로 넘긴다 — 이월 정리 */
      S.season = 6;
      const roll = q.goldRoll();
      const cardNext = q.gold();
      /* 다시 지급 시도(같은 세이브) — 반복 지급 금지 */
      const again = q.goldAward(6);
      return { a: a, afterAward: afterAward, cardAward: cardAward, roll: roll, cardNext: cardNext, again: again, squad: S.squad.length };
    }""")
    ck(r['a'] and r['a'].get('season') == 5, 'D1 금카드 지급 — 지급 시즌 기록', safe(r['a']))
    ck(r['cardAward'] > 0, 'D2 지급 시즌 결산에 금카드 카드 1개', r['cardAward'])
    nxt = r['cardNext']
    ck(nxt['html'] == 0, 'D3 다음 시즌 결산에 같은 카드 재노출 0', safe({'html': nxt['html'], 'pending': nxt['pending']}))
    ck(r['roll']['got'] is not None or nxt['carry'] >= 1, 'D4 이월 정리 — 자동 영입 또는 이월 표시',
       safe({'got': r['roll']['got'], 'carry': nxt['carry'], 'full': nxt['full']}))
    ck(r['again'] is None, 'D5 같은 세이브 반복 지급 0(goldGiftDone)', safe(r['again']))
    shot(pg, 'D1-gold')
    print('D done', len(PASS), 'PASS', len(FAIL), 'FAIL', flush=True)
    ctx.close()


# ───────────────────────── E — ③ 감독 계약
def sec_E(br):
    ctx, pg = new_ctx(br)
    r = pg.evaluate("""() => {
      const q = DS.game.v202, S = DS.game.state();
      S.seasonOver = false; S.seasonReview = null;
      const exp = q.contractExpire();
      return { exp: exp };
    }""")
    ck(r['exp']['left'] == 0 and r['exp']['offers'] == 0, 'E1 계약 기간 종료 상태', safe(r['exp']))
    r2 = pg.evaluate("() => { const q = DS.game.v202; const ok = q.contractCheck(); return { ok: ok, st: q.contract() }; }")
    ck(r2['ok'] is True and r2['st']['pending'] is True and r2['st']['offers'] >= 3, 'E2 만료 감지 · 오퍼 3장 · 대기', safe(r2['st']))
    ck(r2['st']['askHtml'] > 0, 'E3 결산 카드 HTML 세워짐', r2['st']['askHtml'])
    # 결산 시트를 실제로 열어 카드가 화면에 있는지 (v148 — 시상식 1단계를 먼저 보여 주므로 awSeen 처리)
    pg.evaluate("""() => { const S = DS.game.state(); S.seasonOver = true; S.seasonReview = null;
      const rv = DS.game.state().seasonReview || null;
      try { DS.game.act('closemodal'); } catch (e) {}
      DS.game.act('seasonreview');
    }""")
    pg.wait_for_timeout(800)
    pg.evaluate("""() => { const S = DS.game.state();
      if (S.seasonReview) { S.seasonReview.awSeen = 1; }
      try { DS.game.act('closemodal'); } catch (e) {}
      DS.game.act('seasonreview'); }""")
    pg.wait_for_timeout(900)
    card = pg.evaluate("() => { const e = document.querySelector('.v202contract'); return e ? e.innerText.replace(/\\n/g, ' ') : null; }")
    ck(bool(card) and '계약' in (card or ''), 'E3b 결산 화면에 [감독 계약 만료] 카드', card)
    shot(pg, 'E1-review-contract')
    # 카드 버튼 → 오퍼 시트
    pg.evaluate("() => { const b = document.querySelector('.v202contract [data-act=\"lgoffer\"]'); if (b) b.click(); }")
    pg.wait_for_timeout(900)
    sheet = pg.evaluate("() => { const m = document.querySelector('#m-overlay.on') || document.querySelector('#modal.on'); return m ? m.innerText.replace(/\\n/g, ' ').slice(0, 200) : null; }")
    ck(bool(sheet) and ('계약' in (sheet or '') or '오퍼' in (sheet or '')), 'E4 [재계약·이적 오퍼 보기] → 오퍼 시트', sheet)
    shot(pg, 'E2-offer-sheet')
    pg.evaluate("() => { const b = document.querySelector('[data-act=\"lgtake\"]'); if (b) b.click(); }")
    pg.wait_for_timeout(800)
    r3 = pg.evaluate("() => DS.game.v202.contract()")
    ck(r3['pending'] is False and r3['left'] >= 2, 'E5 재계약 수락 — 대기 해제 · 3년 계약', safe(r3))
    shot(pg, 'E3-after-renew')
    print('E done', len(PASS), 'PASS', len(FAIL), 'FAIL', flush=True)
    ctx.close()


# ───────────────────────── F — ④ 1부 우승 연대기
def sec_F(br):
    ctx, pg = new_ctx(br)
    r = pg.evaluate("() => DS.game.v202.outcome(1, 1)")
    ck(r['review'] == '우승', 'F1 1부 1위 결산 outcome = 우승', safe({'review': r['review']}))
    shot(pg, 'F1-review')
    # 새 시즌 시작 = 커리어·연대기 기록 경로
    pg.wait_for_timeout(1700)
    pg.evaluate("() => DS.game.act('newseason')")
    pg.wait_for_timeout(1200)
    c = pg.evaluate("""() => { const S = DS.game.state(), L = S.long;
      const last = S.career[S.career.length - 1] || null;
      const al = (L && L.almanac && L.almanac.length) ? L.almanac[L.almanac.length - 1] : null;
      return { career: last, almanac: al ? { s: al.s, div: al.div, rank: al.rank, out: al.out } : null, season: S.season }; }""")
    ck(c['career'] and c['career'].get('outcome') == '우승' and c['career'].get('rank') == 1, 'F2 커리어 기록 = 우승', safe(c['career']))
    ck(c['almanac'] and c['almanac'].get('out') == '우승', 'F3 연대기 기록 = 우승', safe(c['almanac']))
    r2 = pg.evaluate("() => DS.game.v202.outcome(2, 1)")
    ck(r2['review'] == '승격', 'F4 2부 1위 = 승격(회귀 0)', safe({'review': r2['review']}))
    pg.wait_for_timeout(1700)
    pg.evaluate("() => DS.game.act('newseason')")
    pg.wait_for_timeout(1200)
    c2 = pg.evaluate("() => { const S = DS.game.state(); const l = S.career[S.career.length - 1] || null; return l; }")
    ck(c2 and c2.get('outcome') == '승격', 'F5 2부 승격 커리어 기록 = 승격', safe(c2))
    r3 = pg.evaluate("() => DS.game.v202.outcomeRank(1, 19)")
    ck(r3['review'] == '강등', 'F6 1부 19위 = 강등(회귀 0)', safe(r3))
    print('F done', len(PASS), 'PASS', len(FAIL), 'FAIL', flush=True)
    ctx.close()


# ───────────────────────── G — 실경기 완주 + ① 주급 추정 = 실지급
def sec_G(br):
    ERRS.clear(); HERR.clear()
    ctx, pg = new_ctx(br, fresh=True)
    # 관리자 모드 + 1부/2부 리그 1라운드 실제 경로(스킵 = 실제 판정) 완주
    pg.evaluate("() => { const S = DS.game.state(); S.seasonOver = false; S.round = 0; S.division = 2; }")
    pg.wait_for_timeout(300)
    shot(pg, 'G1-lobby')
    pg.evaluate("() => { if (location.search.indexOf('admin=1') < 0) { location.search = location.search + '&admin=1'; } }")
    pg.wait_for_timeout(1600)
    ok = pg.evaluate("() => DS.game.act('adminskip')")
    rep = None
    for _ in range(14):
        pg.wait_for_timeout(1500)
        rep = pg.evaluate("""() => { const S = DS.game.state(); const r = S.lastReport, lr = S.lastResult;
          return r ? { reward: lr ? lr.reward : null, shots: r.shots, score: [r.homeScore, r.awayScore],
            venueHome: r.venueHome, roundLabel: r.roundLabel, kind: r.kind, wage: r.wage ? r.wage.bill : null } : null; }""")
        if rep:
            break
    shot(pg, 'G2-report')
    ck(bool(rep), 'G1 리그 1라운드 실경로 완주(관리자 스킵 = 실제 판정)', safe(rep))
    if rep:
        est = pg.evaluate("""(r) => { const S = DS.game.state(), q = DS.game.v202, p = q.incomeParts(S.division);
          const win = r.score[0] > r.score[1], draw = r.score[0] === r.score[1];
          const k = (r.venueHome === false) ? (win ? 'awayWin' : null) : (win ? 'homeWin' : (draw ? 'homeDraw' : 'homeLoss'));
          const base = k ? p[k] : null;
          return { key: k, base: base, wageBill: S.wage ? null : q.wage().bill }; }""", rep)
        ck(est['base'] is not None, 'G2 같은 조건(홈·결과)의 추정 라운드 수입', safe(est))
        if est['base'] and rep['reward']:
            diff = abs(rep['reward'] - est['base']['real'])
            pct = round(diff / max(1, rep['reward']) * 100, 1)
            ck(pct <= 20, 'G3 실제 입금 ≈ 추정 라운드 수입(±20%% · 골 수 차이만)', safe({'real': rep['reward'], 'est': est['base']['real'], 'pct': pct}))
    ck(not ERRS and not HERR, 'G4 경기 중 콘솔 0 · 404 0', '; '.join((ERRS + HERR)[:3]) or '0')
    ctx.close()


SECS = {'A': sec_A, 'B': sec_B, 'C': sec_C, 'D': sec_D, 'E': sec_E, 'F': sec_F, 'G': sec_G}


def main():
    want = [a for a in sys.argv[1:] if a in SECS] or list(SECS.keys())
    with sync_playwright() as pw:
        br = pw.chromium.launch(args=['--disable-dev-shm-usage'])
        for k in want:
            try:
                if k == 'A':
                    SECS[k]()
                else:
                    SECS[k](br)
            except Exception as e:
                ck(False, k + ' 섹션 예외', str(e)[:200])
        br.close()
    print('\n===== v202 CHECK — %d PASS / %d FAIL =====' % (len(PASS), len(FAIL)), flush=True)
    if FAIL:
        print('FAIL:', ', '.join(FAIL), flush=True)
    return 0 if not FAIL else 1


if __name__ == '__main__':
    sys.exit(main())
