#!/usr/bin/env python3
"""v201 시즌 38R 실측 하네스 (관리자 스킵 · 실제 엔진 · 실제 정산)

  REPO=/workspace/ds-v200-work TAG=v200 python3 scripts/v201_season.py
"""
import os, sys, json, time, functools, http.server, socketserver, threading
os.environ.setdefault('LD_LIBRARY_PATH', '/workspace/.libs/root/usr/lib/x86_64-linux-gnu:/workspace/.libs/root/lib/x86_64-linux-gnu')
from playwright.sync_api import sync_playwright

REPO = os.environ.get('REPO', '/workspace/ds-v201-work')
TAG = os.environ.get('TAG', 'v201')
PORT = int(os.environ.get('DS_PORT', '9793'))
OUT = os.environ.get('OUT', '/workspace/downloads/v201-season')
STATE = os.environ.get('STATE', '/workspace/downloads/v189/state-2r.json')
ROUNDS = int(os.environ.get('ROUNDS', '38'))
Q = os.environ.get('Q', '?v=200&b=231&noopening=1&admin=1')
REST_BELOW = int(os.environ.get('REST_BELOW', '60'))
os.makedirs(OUT, exist_ok=True)


class H(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a):
        pass


socketserver.TCPServer.allow_reuse_address = True
srv = socketserver.TCPServer(('127.0.0.1', PORT), functools.partial(H, directory=REPO))
threading.Thread(target=srv.serve_forever, daemon=True).start()
BASE = 'http://127.0.0.1:%d/' % PORT
ERRS, HERR = [], []


def wire(pg):
    pg.on('console', lambda m: (ERRS.append('console.' + m.type + ': ' + m.text[:200]) if m.type == 'error' else None))
    pg.on('pageerror', lambda e: ERRS.append('pageerror: ' + str(e)[:200]))
    pg.on('response', lambda r: (HERR.append('%d %s' % (r.status, r.url)) if r.status >= 400 and 'favicon' not in r.url else None))


def j(pg, js):
    return pg.evaluate(js)


def close_all(pg):
    for _ in range(6):
        st = j(pg, """() => {
          const e = document.querySelector('#modal.on');
          if (!e) { return ''; }
          const c = e.querySelector('[data-act="closemodal"], .st-next, .sheet-x, [data-act="reportclose"], [data-act="close"]');
          if (c) { c.click(); return 'x'; }
          e.classList.remove('on'); return 'n'; }""")
        if not st:
            return
        pg.wait_for_timeout(160)


def boot(pg):
    pg.goto(BASE + 'index.html' + Q, wait_until='load')
    pg.wait_for_timeout(900)
    # skip report/opening overlays
    j(pg, "() => { const b=document.querySelector('#report-close, [data-act=\"reportclose\"]'); if (b) b.click(); }")
    close_all(pg)
    j(pg, """() => { ['#opening','#op','.op-wrap','#iad','.iad-wrap','#title','#screen-title'].forEach(s => {
        document.querySelectorAll(s).forEach(e => e.style.setProperty('display','none','important')); }); }""")
    pg.wait_for_timeout(200)


def snap(pg):
    return j(pg, """() => { const S = DS.game.state();
      const tb = S.table.map(r => ({ id: r.id, pts: r.pts, w: r.w, d: r.d, l: r.l, gf: r.gf, ga: r.ga }));
      tb.sort((a,b) => b.pts - a.pts || (b.gf-b.ga)-(a.gf-a.ga) || b.gf - a.gf);
      const meIdx = tb.findIndex(r => r.id === 'me');
      return { round: S.round, season: S.season, div: S.division, money: S.money, cond: S.condition,
        rank: meIdx + 1, pts: tb[meIdx].pts, second: (meIdx === 0 ? tb[1] : tb[0]).pts,
        top3: tb.slice(0,5), restRound: S.restRound, seasonOver: !!S.seasonOver,
        squadCond: S.squad.map(p => p.cond).sort((a,b)=>a-b) }; }""")


def do_round(pg, i):
    """한 라운드 진행: 관리자 스킵 → 결과서 닫기 → 필요하면 휴식."""
    t0 = time.time()
    before = snap(pg)
    # kick: 관리자 스킵 버튼 (홈 로비) — 없으면 경기 탭 킥오프
    ok = j(pg, """() => { const b = document.querySelector('[data-act="adminskip"]'); if (b) { b.click(); return true; }
        const t = document.querySelector('[data-act="tab"][data-tab="match"]'); if (t) { t.click(); return 'tab'; } return false; }""")
    if ok == 'tab':
        pg.wait_for_timeout(700)
        ok = j(pg, """() => { const b = document.querySelector('[data-act="adminskip"]'); if (b) { b.click(); return true; } return false; }""")
    # 대기: 경기가 끝나고 결과서가 뜰 때까지
    done = False
    lastst = ''
    for _ in range(60):
        pg.wait_for_timeout(200)
        st = j(pg, """() => {
          const rep = document.querySelector('#modal.on[data-report="1"]');
          if (rep) return 'report';
          const lo = document.querySelector('#modal.on[data-lowxi="1"]');
          if (lo) { const b = lo.querySelector('[data-act="lowxigo"]'); if (b) b.click(); return 'lowxi'; }
          const pk = document.querySelector('[data-pk="auto"], .pk-auto');
          if (pk) { pk.click(); return 'pk'; }
          const ka = document.querySelector('[data-pk="kauto"]');
          if (ka) { ka.click(); return 'pk'; }
          const tut = document.querySelector('[data-act="tutskip"]'); if (tut) tut.click();
          if (document.body.classList.contains('in-match')) return 'match';
          const md = document.querySelector('#modal.on');
          if (md && md.querySelector('[data-act="condgo"]')) return 'gatemodal';
          if (md) return 'modal:' + (md.getAttribute('data-act') || md.className);
          return ''; }""")
        lastst = st or lastst
        if st == 'report':
            done = True
            break
        if st == 'pk':
            pg.wait_for_timeout(300)
            continue
        if st == 'lowxi':
            pg.wait_for_timeout(600)
            continue
        if st == 'gatemodal':
            # 게이트 모달: 팀 휴식 → 드링크 → 벤치 로테이션 → 킥오프 (같은 정책을 두 판에 동일 적용)
            j(pg, """() => { const m = document.querySelector('#modal.on'); if (!m) return;
                const r = m.querySelector('[data-act="condrest"], [data-act="rest"]');
                if (r && !r.disabled) r.click(); }""")
            pg.wait_for_timeout(300)
            j(pg, """() => { const m = document.querySelector('#modal.on'); if (!m) return;
                const g = m.querySelector('[data-act="condgo"]');
                if (g && g.disabled) { const d = m.querySelector('[data-act="conddrink"]'); if (d && !d.disabled) d.click(); } }""")
            pg.wait_for_timeout(300)
            j(pg, """() => { const m = document.querySelector('#modal.on'); if (!m) return;
                const g = m.querySelector('[data-act="condgo"]');
                if (g && g.disabled) { const b = m.querySelector('[data-act="condrotate"]'); if (b && !b.disabled) b.click(); } }""")
            pg.wait_for_timeout(300)
            went = j(pg, """() => { const m = document.querySelector('#modal.on'); if (!m) return 'closed';
                const g = m.querySelector('[data-act="condgo"]'); if (g && !g.disabled) { g.click(); return 'go'; } return 'stuck'; }""")
            if went == 'stuck':
                print('  !! R%02d 게이트 모달 진입 실패(컨디션 부족)' % (i + 1), flush=True)
                close_all(pg)
            pg.wait_for_timeout(700)
            continue
    if not done:
        print('  !! round %d 결과서 없음 (last=%s)' % (i + 1, lastst), flush=True)
        dbg = j(pg, """() => { const md = document.querySelector('#modal.on'); return md ? (md.getAttribute('data-act')||'') + '|' + (md.className||'') + '|' + ((md.innerText||'').slice(0,120).replace(/\\n/g,' ')) : '(no modal)'; }""")
        print('     modal:', dbg, flush=True)
    res = j(pg, """() => { const S = DS.game.state(); const lr = S.lastResult || {};
        return { gf: lr.gf, ga: lr.ga, reward: lr.reward, away: lr.awayName }; }""")
    close_all(pg)   # 결과서·주말 정산 닫기
    pg.wait_for_timeout(250)
    # 회복 정책(두 판 동일): 컨디션 < 60 → 무료 휴식, 그래도 < 55 → 드링크(600) 구매,
    # 그래도 < 45 → 원클릭 최적 로테이션(무료 · 벤치 +16). 실제 유저가 로비 배너로 하는 행동.
    rested, drank, rotated = False, False, False
    for _ in range(2):
        s = snap(pg)
        if s['seasonOver']:
            break
        if s['cond'] < 60:
            did = j(pg, """() => { const b = document.querySelector('.lb-cond[data-act="condrest"]');
                if (b && !b.disabled) { b.click(); return true; } return false; }""")
            pg.wait_for_timeout(350)
            rested = rested or bool(did)
        s = snap(pg)
        if s['cond'] < 45:
            did = j(pg, """() => { const b = document.querySelector('.lb-lowxi'); if (b) { b.click(); return true; } return false; }""")
            if did:
                pg.wait_for_timeout(400)
                j(pg, """() => { const b = document.querySelector('#modal.on [data-act=\"lowxirot\"]'); if (b && !b.disabled) b.click(); }""")
                pg.wait_for_timeout(500)
                j(pg, """() => { const b = document.querySelector('#modal.on [data-act=\"closemodal\"], #modal.on .sheet-x'); if (b) b.click(); }""")
                pg.wait_for_timeout(300)
                rotated = True
        if s['cond'] < 55 and s['money'] >= 1500:
            did = j(pg, """() => { const b = document.querySelector('.lb-cond[data-act="conddrink"]');
                if (b && !b.disabled) { b.click(); return true; } return false; }""")
            pg.wait_for_timeout(350)
            drank = drank or bool(did)
    after = snap(pg)
    print('  R%02d %s %d:%d money %s → %s cond %s → %s rank %d pts %d (2위 %d)%s  %.1fs' % (
        i + 1, res.get('away') or '', res.get('gf') if res.get('gf') is not None else -1,
        res.get('ga') if res.get('ga') is not None else -1, before['money'], after['money'],
        before['cond'], after['cond'], after['rank'], after['pts'], after['second'],
        (' [rest]' if rested else '') + (' [drink]' if drank else '') + (' [rot]' if rotated else ''), time.time() - t0), flush=True)
    return after


def main():
    rows = []
    with sync_playwright() as p:
        br = p.chromium.launch(args=['--no-sandbox'])
        ctx = br.new_context(viewport={'width': 844, 'height': 390}, device_scale_factor=1,
                             storage_state=STATE if os.path.exists(STATE) else None, service_workers='block')
        pg = ctx.new_page()
        wire(pg)
        boot(pg)
        s0 = snap(pg)
        print('start', json.dumps({k: s0[k] for k in ('season', 'round', 'div', 'money', 'cond', 'rank', 'pts')}, ensure_ascii=False), flush=True)
        rows.append(s0)
        for i in range(ROUNDS):
            s = do_round(pg, i)
            rows.append(s)
            if s['seasonOver']:
                print('season over at round', i + 1, flush=True)
                break
        sEnd = snap(pg)
        pg.screenshot(path=os.path.join(OUT, '%s-season-end.png' % TAG))
        json.dump({'tag': TAG, 'repo': REPO, 'rows': rows, 'end': sEnd, 'errs': ERRS[:10], 'herr': HERR[:10]},
                  open(os.path.join(OUT, '%s-season.json' % TAG), 'w'), ensure_ascii=False, indent=1)
        print('END', json.dumps({k: sEnd[k] for k in ('season', 'round', 'money', 'cond', 'rank', 'pts', 'second')}, ensure_ascii=False), flush=True)
        print('ERRS', ERRS[:6], 'HERR', HERR[:6], flush=True)
        ctx.close()
        br.close()


if __name__ == '__main__':
    main()
