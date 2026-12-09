#!/usr/bin/env python3
"""v139 시즌 시뮬레이터 — 2부 새 구단 + 오픈 선물로 1시즌(38R) '스킵' 진행 후 최종 순위.

  python3 scripts/v139_sim.py --boost 2 --gift legend --seed 11
  python3 scripts/v139_sim.py --boost 4 --gift gold --seed 11 --runs 3

  실측 경로: 새 구단(2부) → 오픈 선물 영입(DS.V135.claim) → 38라운드 각각
  [필요하면 팀 휴식·컨디션 드링크] → 킥오프 → 90분 스킵 → 결과서 닫기.
  --boost: DS.V106.div2Boost 런타임 덮어쓰기(테스트용). --gift: legend(OVR73) / gold(OVR69) / none.
"""
import os, sys, json, argparse, functools, http.server, socketserver, threading, time

os.environ.setdefault('PLAYWRIGHT_BROWSERS_PATH', '/workspace/.cache/ms-playwright')
os.environ.setdefault('LD_LIBRARY_PATH', '/workspace/.libs-chromium')
from playwright.sync_api import sync_playwright  # noqa: E402

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PORT = int(os.environ.get('DS_PORT', '9271'))
VER = os.environ.get('VER', '139&b=154')
Q = '?v=%s&notitle=1&noopening=1' % VER
BASE = 'http://127.0.0.1:%d/' % PORT


class _H(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a):
        pass


socketserver.TCPServer.allow_reuse_address = True
srv = socketserver.TCPServer(('127.0.0.1', PORT), functools.partial(_H, directory=REPO))
threading.Thread(target=srv.serve_forever, daemon=True).start()

SHOTS = os.path.join(REPO, 'preview', 'v139')
os.makedirs(SHOTS, exist_ok=True)

SEED = """(n) => { let x = n >>> 0; Math.random = function () { x ^= x << 13; x >>>= 0; x ^= x >> 17; x ^= x << 5; x >>>= 0; return x / 4294967296; }; }"""

BOOT = """() => { localStorage.clear(); DS.game.defaultState();
    const S = DS.game.state(); S.tut = { done: true, step: 0, runs: 1 };
    try { S.secretary.state().found = true; } catch (e) {}
    S.money = 120000;
    if (DS.I18N && DS.I18N.setLang) { DS.I18N.setLang('ko'); }
    DS.game.save(); DS.game.renderAll(); DS.game.closeModal();
    const ts = document.getElementById('title-splash'); if (ts) { ts.style.display = 'none'; }
    const op = document.getElementById('opening'); if (op) { op.className = ''; op.style.display = 'none'; }
    window.__v139log = []; }"""


def close_all(pg):
    pg.evaluate("""() => { try { DS.game.closeModal(); } catch (e) {}
        const m = document.getElementById('modal'); if (m) { m.className = ''; m.innerHTML = ''; }
        const s = document.getElementById('m-sec'); if (s) { s.className = ''; }
        const ov = document.getElementById('m-overlay'); if (ov) { ov.className = ''; } }""")


def run_season(pg, boost, gift, seed, manage='high'):
    pg.goto(BASE + Q, wait_until='load')
    pg.wait_for_timeout(1700)
    pg.evaluate(BOOT)
    pg.wait_for_timeout(200)
    pg.evaluate(SEED, seed)
    pg.evaluate("(b) => { DS.V106.div2Boost = b; }", boost)
    info = {}
    if gift != 'none':
        res = pg.evaluate("""(g) => {
            const c = DS.V135.cands.map(x => ({ pic: x.pic, pos: x.pos, name: x.name }));
            DS.V135.open(true);
            DS.V135.pick(c[0].pic);
            const inp = document.getElementById('v135-name');
            if (inp) { inp.value = '테스트'; }
            const ok = DS.V135.claim();
            const S = DS.game.state();
            const p = S.squad.filter(x => x.openLegend)[0];
            return { ok: ok, cands: c, name: p ? p.name : null, pos: p ? p.pos : null,
              ovr: p ? DS.ratingOf(p) : null, rar: p ? p.rarity : null, pot: p ? p.pot : null,
              n: S.squad.length }; }""", gift)
        info['gift'] = res
        if gift == 'legend73':
            r2 = pg.evaluate("""() => { const S = DS.game.state(); const p = S.squad.filter(x => x.openLegend)[0];
                p.rarity = 'legend'; p.s = 5; p.t = 5; p.p = 7; p.pot = 88; DS.game.save();
                return { rar: p.rarity, ovr: DS.ratingOf(p), pot: DS.potOf(p) }; }""")
            info['legend73'] = r2
    pg.wait_for_timeout(200)
    close_all(pg)
    t0 = time.time()
    log = []
    for r in range(44):
        st = pg.evaluate("() => ({ round: DS.game.state().round, over: !!DS.game.state().seasonOver, cond: DS.game.state().condition })")
        if st['over'] or st['round'] >= 38:
            break
        # 컨디션 관리 — 구단 캠퍼스 > 메디컬 센터의 [팀 휴식]·[컨디션 드링크] 실제 버튼
        hi = 92 if manage == 'high' else 55
        for _ in range(8):
            cond = pg.evaluate("() => DS.game.state().condition")
            if cond >= hi:
                break
            ok1 = pg.evaluate("""() => { try { DS.game.setTab('club'); DS.Hub.open('club', 'medical'); } catch (e) {}
                const b = document.querySelector('[data-act=condrest]:not([disabled])');
                if (b) { b.click(); return true; } return false; }""")
            pg.wait_for_timeout(140)
            if not ok1:
                break
            cond = pg.evaluate("() => DS.game.state().condition")
            if cond < hi:
                ok2 = pg.evaluate("""() => { const b = document.querySelector('[data-act=conddrink]:not([disabled])');
                    if (b) { b.click(); return true; } return false; }""")
                pg.wait_for_timeout(140)
                if not ok2:
                    break
        pg.evaluate("""() => { try { DS.Hub.close(); } catch (e) {} DS.game.setTab('home'); }""")
        pg.wait_for_timeout(140)
        kind = pg.evaluate("""() => { try { const k = DS.game.nextMatchKind ? DS.game.nextMatchKind() : 'league';
            return k === 'none' ? null : (k === 'cup' ? 'cup' : 'league'); } catch (e) { return 'league'; } }""")
        if not kind:
            break
        run = pg.evaluate("(k) => { const S = DS.game.state(); try { DS.game.qa.startForm(S.formation, k); } catch (e) { return String(e); } return !!(DS.Match && DS.Match.running); }", kind)
        if not run:
            pg.wait_for_timeout(220)
            run = pg.evaluate("() => !!(DS.Match && DS.Match.running)")
        if not run:
            # 게이트 모달 → 회복 후 재시도
            pg.evaluate("() => { const b = document.querySelector('[data-act=condrest]:not([disabled])'); if (b) { b.click(); } }")
            pg.wait_for_timeout(120)
            pg.evaluate("() => { const b = document.querySelector('[data-act=conddrink]:not([disabled])'); if (b) { b.click(); } }")
            pg.wait_for_timeout(120)
            pg.evaluate("() => { const b = document.querySelector('[data-act=condgo]:not([disabled])'); if (b) { b.click(); } }")
            pg.wait_for_timeout(300)
            run = pg.evaluate("() => !!(DS.Match && DS.Match.running)")
            if not run:
                log.append({'r': st['round'], 'skip': 'no-start', 'cond': st['cond']})
                close_all(pg)
                continue
        pg.evaluate("() => { try { DS.Match.skipToEnd(); } catch (e) {} }")
        pg.wait_for_timeout(320)
        st2 = pg.evaluate("""() => { const S = DS.game.state();
            const lr = (S.lastReport || null);
            return { round: S.round, cond: S.condition, over: !!S.seasonOver, money: S.money,
              hs: lr ? lr.homeScore : null, as: lr ? lr.awayScore : null, kind: lr ? lr.kind : null }; }""")
        log.append({'r': st['round'], 'k': kind, 'cond': st['cond'], 'hs': st2['hs'], 'as': st2['as'], 'after': st2['round'], 'money': st2['money']})
        close_all(pg)
        if st2['over']:
            break
    out = pg.evaluate("""() => { const S = DS.game.state();
        const t = (S.table || []).slice().sort((a, b) => (b.pts - a.pts) || ((b.gf - b.ga) - (a.gf - a.ga)) || (b.gf - a.gf));
        const me = t.map((x, i) => ({ i: i + 1, id: x.id })).filter(x => x.id === 'me')[0] || {};
        const row = t.filter(x => x.id === 'me')[0] || {};
        return { rank: me.i, pts: row.pts, w: row.w, d: row.d, l: row.l, gf: row.gf, ga: row.ga,
          top5: t.slice(0, 6).map(x => x.id + ' ' + x.pts), over: !!S.seasonOver, round: S.round,
          cond: S.condition, money: S.money, review: S.seasonReview ? { rank: S.seasonReview.rank, outcome: S.seasonReview.outcome, pts: S.seasonReview.pts } : null }; }""")
    # 캡처 — 결산 시트 · 2부 순위표(조/전 칩)
    try:
        pg.evaluate("""() => { const b = document.querySelector('#modal [data-act=closemodal]'); if (b) { b.click(); }
            try { DS.game.closeModal(); } catch (e) {} const m = document.getElementById('modal'); if (m) { m.className = ''; m.innerHTML = ''; } }""")
        pg.wait_for_timeout(600)
        pg.evaluate("""() => { const S = DS.game.state();
            if (S.seasonReview && S.seasonReview.outcome !== '승격') { S.seasonReview._orig = S.seasonReview.outcome; S.seasonReview.outcome = '승격'; }
            try { DS.game.openSeasonReview(); } catch (e) {} }""")
        pg.wait_for_timeout(800)
        pg.screenshot(path=os.path.join(SHOTS, 'v139-season-review-844x390.png'))
        try:
            loc = pg.locator('#modal .rv-sec', has_text='재정 결산').first
            loc.scroll_into_view_if_needed()
            pg.wait_for_timeout(200)
            loc.screenshot(path=os.path.join(SHOTS, 'v139-promo-row-844x390.png'))
        except Exception as e1:
            out['crop_err'] = str(e1)[:100]
        out['review_row'] = pg.evaluate("""() => { const m = document.getElementById('modal');
            const rows = Array.from(m.querySelectorAll('.rv-row')).map(x => x.innerText.replace(/\\n/g, ' '));
            const hit = rows.filter(t => t.indexOf('승격 보너스') >= 0)[0] || '';
            const S = DS.game.state();
            const title = m.querySelector('.sheet-head b') ? m.querySelector('.sheet-head b').innerText : '';
            const out = { open: m.className.indexOf('on') >= 0, row: hit, outcome: (S.seasonReview||{}).outcome, title: title };
            if (S.seasonReview && S.seasonReview._orig) { S.seasonReview.outcome = S.seasonReview._orig; delete S.seasonReview._orig; }
            return out; }""")
        pg.evaluate("() => { try { DS.game.closeModal(); } catch (e) {} document.getElementById('modal').className = ''; }")
        pg.evaluate("() => { DS.game.setTab('home'); const b = document.querySelector('[data-act=scrollto][data-to=home-table]'); if (b) { b.click(); } }")
        pg.wait_for_timeout(400)
        chips = pg.evaluate("() => document.querySelectorAll('#home-table .tm-og').length")
        if chips < 15:
            pg.evaluate("() => { DS.game.state().divView = 2; DS.game.setTab('home'); const b = document.querySelector('[data-act=scrollto][data-to=home-table]'); if (b) { b.click(); } }")
            pg.wait_for_timeout(400)
            chips = pg.evaluate("() => document.querySelectorAll('#home-table .tm-og').length")
        pg.evaluate("""() => { const t = document.getElementById('home-table'); if (!t) { return; }
            const r = t.getBoundingClientRect(); window.scrollBy(0, r.top - 58); }""")
        pg.wait_for_timeout(400)
        pg.screenshot(path=os.path.join(SHOTS, 'v139-table-div2-844x390.png'))
        out['table_chips'] = chips
    except Exception as e:
        out['shot_err'] = str(e)[:120]
    out['secs'] = round(time.time() - t0, 1)
    out['rounds'] = len(log)
    out['log'] = log
    out['info'] = info
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--boost', type=float, default=2)
    ap.add_argument('--gift', default='gold')
    ap.add_argument('--seed', type=int, default=11)
    ap.add_argument('--runs', type=int, default=1)
    ap.add_argument('--manage', default='high')
    a = ap.parse_args()
    with sync_playwright() as p:
        br = p.chromium.launch(args=['--no-sandbox', '--disable-dev-shm-usage', '--disable-gpu'])
        for i in range(a.runs):
            pg = br.new_page(viewport={'width': 844, 'height': 390})
            errs = []
            pg.on('pageerror', lambda e: errs.append(str(e)[:160]))
            try:
                o = run_season(pg, a.boost, a.gift, a.seed + i * 101, a.manage)
                print(json.dumps({k: o[k] for k in ('rank', 'pts', 'w', 'd', 'l', 'gf', 'ga', 'top5', 'rounds', 'secs', 'money', 'review', 'review_row', 'table_chips', 'info')}, ensure_ascii=False))
                print('   cond trail:', [x.get('cond') for x in o['log']])
                print('   score trail:', [(x.get('hs'), x.get('as')) for x in o['log']][:40])
                if errs:
                    print('   ERRS', errs[:3])
            finally:
                pg.close()
        br.close()


main()
