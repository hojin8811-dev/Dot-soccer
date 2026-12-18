#!/usr/bin/env python3
"""v210 시즌 38R 실엔진 시뮬 — 2부 경제·컨디션 A/B (v209 값 ↔ v210 값).

  python3 scripts/v210_season.py                 # 두 모드(v209/v210) 38R씩
  DS_ONLY=v210 python3 scripts/v210_season.py    # 한 모드만
  OUT=/workspace/downloads/v210-sim

진행: 새 프로필(같은 시드 난수) → 매 라운드
  · 정책(두 모드 동일): 자동 로테이션 ON(v196AutoRotate) · 무료 휴식(선발 평균<60 이고 이번 라운드 미사용)
  · 실제 경로: 로비 [⏭ 빠른 진행](=진짜 엔진 90분 skipToEnd → finishMatch 정산) — QA 하네스용 30일 패스만 주입
  · 기록: 라운드별 경기 수입/주급/순수익 · 선발 컨디션 분포 · 저컨디션 시트/게이트 빈도
"""
import os, sys, json, re, functools, http.server, socketserver, threading
os.environ.setdefault('LD_LIBRARY_PATH', '/workspace/.libs/root/usr/lib/x86_64-linux-gnu:/workspace/.libs/root/lib/x86_64-linux-gnu')
from playwright.sync_api import sync_playwright

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(HERE)
PORT = int(os.environ.get('DS_PORT', '9791'))
OUT = os.environ.get('OUT', '/workspace/downloads/v210-sim')
ONLY = os.environ.get('DS_ONLY', '')
SEED = int(os.environ.get('DS_SEED', '2101'))
Q = '?v=210&b=241&lang=ko&noopening=1&notitle=1'
os.makedirs(OUT, exist_ok=True)


class H(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a):
        pass


socketserver.TCPServer.allow_reuse_address = True
srv = socketserver.TCPServer(('127.0.0.1', PORT), functools.partial(H, directory=REPO))
threading.Thread(target=srv.serve_forever, daemon=True).start()
BASE = 'http://127.0.0.1:%d/' % PORT

SEED_RAND = r"""(seed) => {
  let s = seed >>> 0;
  Math.random = function () { s = (s + 0x6D2B79F5) | 0; let t = Math.imul(s ^ (s >>> 15), 1 | s);
    t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t; return ((t ^ (t >>> 14)) >>> 0) / 4294967296; };
}"""

CLEAN = r"""() => {
  const m = document.getElementById('m-sec'); if (m) { while (m.firstChild) m.removeChild(m.firstChild); m.className = ''; }
  document.body.classList.remove('sec-open');
  const md = document.getElementById('modal'); if (md) { md.classList.remove('on'); md.innerHTML = ''; }
  document.querySelectorAll('.tut').forEach(e => e.remove());
  localStorage.clear(); DS.game.defaultState();
  const S = DS.game.state(); S.totals.matches = Math.max(3, S.totals.matches || 0);
  S.tut = { done: true, step: 0, runs: 1 }; S.secretary.tut.done = true; S.secretary.found = true;
  S.guide = { done: {}, open: false, hidden: true };
  S.autoRotate = true;
  S.skip = { n: 999, day: '' };
  DS.game.save(); DS.game.renderAll(); DS.game.closeModal();
  /* 시즌 38R 리그만 측정 — FA컵은 이번 판정에서 제외(renderAll 이 cupInit 을 끝낸 뒤 탈락 처리) */
  try { const c = DS.game.state().cup; if (c) { c.init = true; c.season = DS.game.state().season; c.out = true; c.r = 5; c.champion = 'x'; c.best = 0; } } catch (e) {}
  DS.game.save(); DS.game.renderAll();
}"""

PASS = r"""() => { const k='dot-soccer-iap-v1'; let d={v:1,owns:{},ad:{n:0,shown:0,last:-1},log:[],tk:{personality:0},rw:{day:'',gold:0,cond:0,scout:0,skip:0}};
  try { d = JSON.parse(localStorage.getItem(k)) || d; } catch (e) {}
  d.owns = d.owns || {}; d.owns.pass_30d = { until: Date.now() + 86400000 * 30 }; localStorage.setItem(k, JSON.stringify(d)); }"""

SNAP = r"""() => { const S = DS.game.state(); const V = DS.game.v210;
  const tf = (typeof DS.game.teamPower === 'function') ? DS.game.teamPower() : null;
  return { season: S.season, round: S.round, div: S.division, money: S.money, over: !!S.seasonOver,
    cond: S.condition, lowXiN: DS.game.v193.lowXi().n, condGate: S.condition < DS.game.v210.cfg().gate,
    restUsed: S.restRound === S.round, autoRotate: !!S.autoRotate,
    cfg: DS.game.v210.cfg(), conds: V.conds(),
    hasQuicksim: !!document.querySelector('[data-act="quicksim"]'),
    modal: (function(){ const m = document.querySelector('#modal.on'); return m ? ((m.getAttribute('data-report') === '1' ? 'report' : '') + '|' + m.className + '|' + (m.innerText||'').replace(/\s+/g,' ').slice(0, 60)) : ''; })(),
    msec: (function(){ const m = document.querySelector('#m-sec.on'); return m ? (m.innerText||'').replace(/\s+/g,' ').slice(0, 40) : ''; })(),
    inMatch: document.body.classList.contains('in-match') }; }"""


def w(pg, ms):
    pg.wait_for_timeout(ms)


def dismiss(pg, limit=6):
    """열린 모달·시트를 유저 버튼으로 닫는다(결과서 ✕ → 시상식 ✕ → 이벤트/유소년/은퇴 등)."""
    for _ in range(limit):
        did = pg.evaluate("""() => { const m = document.querySelector('#modal.on'); const ms = document.querySelector('#m-sec.on');
          if (ms) { const b = ms.querySelector('[data-act]'); if (b) { const a = b.getAttribute('data-act'); b.click(); return 'msec:' + a; } }
          if (!m) return '';
          const c = m.querySelector('[data-act="closemodal"], [data-act="reportclose"], [data-act="ok"], [data-act="confirm"], [data-act="ygrad"][data-k="keep"], [data-act="retireno"], [data-act="sectnext"], [data-act="stnext"], .x');
          if (c) { const a = c.getAttribute('data-act') || c.className; c.click(); return a; }
          return 'none:' + (m.innerText || '').replace(/\\s+/g, ' ').slice(0, 40); }""")
        if not did or str(did).startswith('none'):
            return did
        w(pg, 380)
    return 'limit'


def run_mode(br, mode, on):
    errs = []
    ctx = br.new_context(viewport={'width': 844, 'height': 390}, device_scale_factor=1, service_workers='block')
    pg = ctx.new_page()
    pg.on('console', lambda m: errs.append('console.' + m.type + ': ' + m.text[:160]) if m.type == 'error' else None)
    pg.on('pageerror', lambda e: errs.append('pageerror: ' + str(e)[:200]))
    pg.goto(BASE + 'index.html' + Q, wait_until='load')
    pg.wait_for_timeout(1200)
    pg.evaluate(PASS)
    pg.reload(wait_until='load')
    pg.wait_for_timeout(1200)
    pg.evaluate(SEED_RAND, SEED)
    pg.evaluate(CLEAN)
    w(pg, 300)
    cfg = pg.evaluate("(on) => DS.game.v210.switch(!!on)", on)
    w(pg, 120)
    rows = []
    print('\n==== MODE %s (on=%s) ====' % (mode, on), flush=True)
    print('  cfg', json.dumps({k: cfg[k] for k in ('on', 'div2K', 'condCost', 'benchRecover', 'wage', 'incomeEst')}, ensure_ascii=False), flush=True)
    stuck = None
    for i in range(40):
        s = pg.evaluate(SNAP)
        if s['over'] or s['round'] >= 38:
            break
        if s['modal'] or s['msec']:
            dismiss(pg, 6); w(pg, 250)
            s = pg.evaluate(SNAP)
        # ── 정책: 무료 휴식(선발 평균<74, 이번 라운드 미사용 — v208 QA 봇과 같은 기준)
        rest = False
        if s['cond'] < 74 and not s['restUsed'] and pg.evaluate("() => !!document.querySelector('[data-act=\"rest\"]')"):
            pg.evaluate("() => { const b = document.querySelector('[data-act=\"rest\"]'); if (b) b.click(); }")
            w(pg, 250)
            rest = True
        # ── 자동 로테이션(킥오프와 같은 함수)
        ar = pg.evaluate("() => DS.game.v210.autoRotate()")
        w(pg, 120)
        s2 = pg.evaluate(SNAP)
        gateCondPre = bool(s2['condGate'])
        lowXiGateWould = bool(s2['lowXiN'] > 0)            # 자동 로테이션 뒤 남은 45 이하 선발
        # v210: 자동 로테이션이 ON 이면 lowxi 시트를 띄우지 않고 바로 킥오프 → 시트 발생 0
        lowXiSheetShown = (lowXiGateWould and not (on and s2['autoRotate']))
        # ── 빠른 진행(실제 엔진 90분 → finishMatch)
        ok = False
        for _try in range(4):
            ok = pg.evaluate("() => { const b = document.querySelector('[data-act=\"quicksim\"]'); if (!b) return false; b.click(); return true; }")
            if not ok:
                break
            w(pg, 420)
            moved = pg.evaluate("() => !!(document.body.classList.contains('in-match') || document.querySelector('#modal.on'))")
            if moved:
                break
            print('    (quicksim click blocked — retry)', flush=True)
            dismiss(pg, 4); w(pg, 900)
        if not ok:
            stuck = 'no-quicksim'; break
        # 게이트 시트가 떴으면(평균<30) 휴식으로 통과 시도
        for _ in range(10):
            w(pg, 200)
            g = pg.evaluate("() => { const m = document.querySelector('#modal.on'); return m ? (m.querySelector('[data-act=\"condgo\"]') ? 'condgate' : (m.getAttribute('data-lowxi') === '1' ? 'lowxi' : 'other')) : ''; }")
            if g == 'condgate':
                pg.evaluate("() => { const m = document.querySelector('#modal.on'); const b = m.querySelector('[data-act=\"condrest\"]'); if (b && !b.disabled) b.click(); }")
                w(pg, 250)
                pg.evaluate("() => { const m = document.querySelector('#modal.on'); const b = m && m.querySelector('[data-act=\"condgo\"]'); if (b && !b.disabled) b.click(); }")
                w(pg, 300)
            elif g == 'lowxi':
                pg.evaluate("() => { const b = document.querySelector('#modal.on [data-act=\"lowxigo\"]'); if (b) b.click(); }")
                w(pg, 300)
            elif g == 'other':
                pg.evaluate("() => { const b = document.querySelector('#modal.on [data-act=\"closemodal\"]'); if (b) b.click(); }")
                w(pg, 250)
            else:
                break
        # 결과서 대기
        got = False
        for _ in range(60):
            w(pg, 120)
            if pg.evaluate("() => !!document.querySelector('#modal.on[data-report=\"1\"]')"):
                got = True
                break
        if not got:
            s3 = pg.evaluate(SNAP)
            stuck = 'no-report:' + str(s3.get('modal'))[:60] + ' inmatch=' + str(s3.get('inMatch'))
            break
        rep = pg.evaluate("""() => { const S = DS.game.state(); const r = S.lastReport || {};
          const w = r.wage || {}; const c = r.cond || {};
          return { reward: r.reward, net: w.net, bill: w.bill, paid: w.paid, short: w.short, gf: r.homeScore, ga: r.awayScore,
            points: r.points, condBefore: c.before, condAfter: c.after, cost: c.cost, money: S.money, round: S.round,
            over: !!S.seasonOver, season: S.season }; }""")
        if rows and rep['round'] == rows[-1]['round'] and rep['points'] is None:
            print('  (non-league report skipped)', flush=True); dismiss(pg, 6); w(pg, 2500); continue
        row = {'i': i, 'season': rep['season'], 'round': rep['round'], 'gf': rep['gf'], 'ga': rep['ga'], 'pts': rep['points'],
               'rest': rest, 'autoRot': ar['n'], 'condPre': s2['cond'], 'condPost': rep['condAfter'],
               'xiMin': s2['conds']['xi']['min'], 'xiAvg': s2['conds']['xi']['avg'], 'allMin': s2['conds']['all']['min'],
               'lowXiN': s2['lowXiN'], 'lowXiGateWould': lowXiGateWould, 'lowXiSheetShown': lowXiSheetShown,
               'condGate': gateCondPre, 'income': rep['reward'], 'wage': rep['bill'], 'net': rep['net'],
               'short': rep['short'] or 0, 'money': rep['money'], 'cfg': {'div2K': s2['cfg']['div2K'], 'benchRecover': s2['cfg']['benchRecover']}}
        rows.append(row)
        def gv(fn, d=0):
            v = fn()
            return d if v is None else v
        print('  R%s %s:%s pts %s noRot %s rest %s | pre %s post %s xiMin %s lowXi %s sheet %s gate %s | +%s -%s = %s | money %s ar=%s' % (
            rep['round'], rep['gf'], rep['ga'], rep['points'], ar.get('n'), ('Y' if rest else '-'),
            s2['cond'], rep['condAfter'], s2['conds']['xi']['min'], s2['lowXiN'], ('Y' if lowXiSheetShown else '-'),
            ('Y' if gateCondPre else '-'), rep['reward'], rep['bill'], rep['net'], rep['money'], json.dumps(ar, ensure_ascii=False)[:80]), flush=True)
        # 결과서 닫기 → 시즌 종료면 시상식/결산 시트도 정리
        dismiss(pg, 8)
        w(pg, 200)
        # 결산 시즌 종료면 새 시즌으로 넘기지 않고 멈춘다(시즌 말 금화 계측)
        s4 = pg.evaluate(SNAP)
        if s4['over']:
            break
        # 스킵 연타 방지 쿨다운(2.5초) 대기
        w(pg, 2500)
    final = pg.evaluate(SNAP)
    out = {'mode': mode, 'on': on, 'seed': SEED, 'rows': rows, 'final': {k: final[k] for k in ('season', 'round', 'money', 'cond', 'over')}, 'errs': errs[:5], 'stuck': stuck}
    with open(os.path.join(OUT, 'v210-season-%s.json' % mode), 'w', encoding='utf-8') as f:
        json.dump(out, f, ensure_ascii=False, indent=1)
    ctx.close()
    return out


def summarize(out):
    rows = out['rows']
    if not rows:
        print('  (no rows)', out.get('stuck'))
        return
    n = len(rows)
    inc = sum((r['income'] or 0) for r in rows) / n
    wg = sum((r['wage'] or 0) for r in rows) / n
    net = sum((r['net'] or 0) for r in rows) / n
    wins = sum(1 for r in rows if r['pts'] == 3)
    draws = sum(1 for r in rows if r['pts'] == 1)
    losses = n - wins - draws
    xi_avg = sum(r['xiAvg'] for r in rows) / n
    xi_min = min(r['xiMin'] for r in rows)
    low45 = sum(1 for r in rows if r['xiMin'] <= 45)
    le30 = sum(1 for r in rows if r['xiMin'] <= 30)
    sheet = sum(1 for r in rows if r['lowXiSheetShown'])
    gate = sum(1 for r in rows if r['condGate'])
    rest = sum(1 for r in rows if r['rest'])
    rot = sum(r['autoRot'] for r in rows)
    short = sum(1 for r in rows if r['short'])
    print('\n-- %s: %d라운드 (W/D/L %d/%d/%d) — 시즌 말 금화 %s' % (out['mode'], n, wins, draws, losses, out['final']['money']))
    print('   라운드 평균 수입 %d · 주급 %d · 순수익 %+.1f원 (적자 라운드 %d·주급 미지급 %d)' % (round(inc), round(wg), net, sum(1 for r in rows if r['net'] < 0), short))
    print('   선발 컨디션 평균 %.1f · 최저 %d · 컨디션 45 이하 선발 라운드 %d/%d(%.0f%%) · 30 이하 %d' % (xi_avg, xi_min, low45, n, 100.0 * low45 / n, le30))
    print('   저컨디션 시트 노출 %d/%d(%.0f%%) · 평균<30 게이트 %d · 자동 로테이션 교체 합계 %d명 · 무료 휴식 %d회' % (
        sheet, n, 100.0 * sheet / n, gate, rot, rest))


def main():
    modes = [('v209', False), ('v210', True)]
    if ONLY:
        modes = [m for m in modes if m[0] == ONLY]
    outs = []
    with sync_playwright() as pw:
        br = pw.chromium.launch(args=['--no-sandbox'])
        for mode, on in modes:
            out = run_mode(br, mode, on)
            summarize(out)
            outs.append(out)
        br.close()
    with open(os.path.join(OUT, 'v210-season-summary.json'), 'w', encoding='utf-8') as f:
        json.dump(outs, f, ensure_ascii=False, indent=1)


if __name__ == '__main__':
    main()
