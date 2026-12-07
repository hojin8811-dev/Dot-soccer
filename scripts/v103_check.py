#!/usr/bin/env python3
"""v103 밸런스 패치 검수 — 로컬(또는 라이브)에서 항목별로 실제 동작을 잰다.

  python3 scripts/v103_check.py            # 로컬 work-dotsoccer (844×390)
  python3 scripts/v103_check.py live       # 라이브 https://hojin8811-dev.github.io/Dot-soccer

항목: 버전/캐시 · 컨디션 게이트 30 · 드링크 1,200 유지 · 중계권 실효 +39 · 경기 EXP
      (기본 105 · 골 35 · 도움 25 · DF/GK 클린시트 40 · FW 0) · 사기 승/무/패 델타 · 결산 재정 블록 · 콘솔 오류 0
"""
import os, sys, threading, functools, http.server, socketserver, json

os.environ.setdefault('PLAYWRIGHT_BROWSERS_PATH', '/workspace/.cache/pw-browsers')
os.environ['LD_LIBRARY_PATH'] = '/workspace/.cache/syslibs/usr/lib/x86_64-linux-gnu' + (
    ':' + os.environ['LD_LIBRARY_PATH'] if os.environ.get('LD_LIBRARY_PATH') else '')
from playwright.sync_api import sync_playwright

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
CHROME = os.environ.get('CHROME', '/workspace/.cache/pw-browsers/chromium-1255/chrome-linux64/chrome')
PORT = int(os.environ.get('PORT', '8940'))
LIVE = (len(sys.argv) > 1 and sys.argv[1] == 'live')
BASE_URL = 'https://hojin8811-dev.github.io/Dot-soccer' if LIVE else f'http://127.0.0.1:{PORT}'

PASS, FAIL = [], []


def ok(name, cond, detail=''):
    (PASS if cond else FAIL).append(name)
    print(('  PASS ' if cond else '  FAIL ') + name + (' — ' + str(detail) if detail != '' else ''))


class Q(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a): pass


srv = None
if not LIVE:
    h = functools.partial(Q, directory=ROOT)
    socketserver.TCPServer.allow_reuse_address = True
    srv = socketserver.TCPServer(("127.0.0.1", PORT), h)
    threading.Thread(target=srv.serve_forever, daemon=True).start()

try:
    with sync_playwright() as pw:
        b = pw.chromium.launch(executable_path=CHROME)
        ctx = b.new_context(viewport={'width': 844, 'height': 390})
        pg = ctx.new_page()
        errs = []
        pg.on('pageerror', lambda e: errs.append(str(e)[:300]))
        pg.goto(BASE_URL + '/index.html?notitle=1&noopening=1', wait_until='domcontentloaded')
        pg.wait_for_timeout(2600)
        pg.evaluate("() => { if (DS.game.secretary.found.open) DS.game.secretary.found.open(); DS.game.secretary.found.skip(); }")
        pg.wait_for_timeout(600)
        pg.evaluate("() => DS.game.admin.set(true)")

        print('[기본값]')
        cfg = pg.evaluate("() => DS.game.condCfg()")
        ok('컨디션 게이트 30', cfg['gate'] == 30, cfg)
        ok('드링크 1,200 유지', cfg['drink'] == 1200, cfg['drink'])
        ok('무료 휴식 +4 유지', cfg['rest'] == 4, cfg['rest'])
        consts = pg.evaluate("() => ({base: DS.EXP_BASE, r: DS.EXP_RATING_K, g: DS.EXP_GOAL, a: DS.EXP_ASSIST, cs: DS.EXP_CLEANSHEET})")
        ok('기본 EXP 105', consts['base'] == 105, consts)
        ok('골 35 · 도움 25 · 평점 60', consts['g'] == 35 and consts['a'] == 25 and consts['r'] == 60, consts)
        ok('클린시트 40', consts['cs'] == 40, consts['cs'])

        print('[중계권]')
        tv = pg.evaluate("() => DS.game.qa.cash(1000 + 180) - DS.game.qa.cash(1000 + 120)")
        ok('2부 중계권 실효 +39/리그경기', tv == 39, tv)
        rv = pg.evaluate("""() => { const S = DS.game.state(); const keep = [S.round, S.seasonOver];
            S.round = 38; S.seasonOver = true; S.seasonReview = null;
            const r = DS.game.ensureSeasonReview(); S.round = keep[0]; S.seasonOver = keep[1]; S.seasonReview = null;
            return r ? { tvFrom: r.tvFrom, tvTo: r.tvTo } : null; }""")
        ok('결산 중계권 표기 180', rv and rv['tvFrom'] == 180 and rv['tvTo'] == 180, rv)

        print('[경기 EXP 공식]')
        exp = pg.evaluate("""() => {
          const S = DS.game.state();
          const gk = S.squad.filter(p => p.pos === 'GK')[0];
          const df = S.squad.filter(p => p.pos === 'CB' || p.pos === 'LB')[0];
          const fw = S.squad.filter(p => p.pos === 'ST' || p.pos === 'CF')[0];
          const e = (p, o) => DS.matchExpGain(p, o).exp;
          return {
            gk_cs: e(gk, { rating: 7, base: 105, cleanSheet: true }) - e(gk, { rating: 7, base: 105 }),
            df_cs: e(df, { rating: 7, base: 105, cleanSheet: true }) - e(df, { rating: 7, base: 105 }),
            fw_cs: e(fw, { rating: 7, base: 105, cleanSheet: true }) - e(fw, { rating: 7, base: 105 }),
            goal: e(fw, { rating: 6, base: 0, goals: 1 }), assist: e(fw, { rating: 6, base: 0, assists: 1 }),
            r6: e(fw, { rating: 6, base: 0 }), r7: e(fw, { rating: 7, base: 0 }),
            base105: e(fw, { rating: 5, base: 105 }), base70: e(fw, { rating: 5, base: 70 })
          };
        }""")
        ok('GK 클린시트 보너스 > 0', exp['gk_cs'] > 0, exp['gk_cs'])
        ok('DF 클린시트 보너스 > 0', exp['df_cs'] > 0, exp['df_cs'])
        ok('FW 클린시트 보너스 0', exp['fw_cs'] == 0, exp['fw_cs'])
        ok('골 보너스 < 도움×2 (편중 완화)', exp['goal'] < exp['assist'] * 2, (exp['goal'], exp['assist']))
        ok('기본 105가 70보다 큼', exp['base105'] > exp['base70'], (exp['base105'], exp['base70']))

        print('[게이트 동작]')
        pg.evaluate("""() => { const S = DS.game.state(); S.condition = 38; DS.game.save(); DS.game.renderAll(); DS.game.act('kickoff', null); }""")
        pg.wait_for_timeout(900)
        st = pg.evaluate("""() => { const m = document.getElementById('modal');
            return { running: !!(DS.Match && DS.Match.running), condModal: !!(m && m.classList.contains('on') && (m.innerText || '').indexOf('회복하고 킥오프') >= 0) }; }""")
        ok('컨디션 38 → 킥오프 허용(구 게이트 40이면 막힘)', st['running'] and not st['condModal'], st)
        pg.evaluate("() => { if (DS.Match.running && DS.Match.stop) DS.Match.stop(); DS.game.closeModal(); }")
        pg.wait_for_timeout(300)

        pg.evaluate("""() => { const S = DS.game.state(); S.condition = 26; S.restRound = -1; DS.game.save(); DS.game.renderAll(); DS.game.act('rest', null); }""")
        pg.wait_for_timeout(250)
        st2 = pg.evaluate("""() => { const S = DS.game.state(); DS.game.act('kickoff', null);
            const m = document.getElementById('modal');
            return { cond: S.condition, condModal: !!(m && m.classList.contains('on') && (m.innerText || '').indexOf('회복하고 킥오프') >= 0) }; }""")
        pg.wait_for_timeout(900)
        st2['running'] = pg.evaluate("() => !!(DS.Match && DS.Match.running)")
        ok('컨디션 26 → 휴식 +4 = 30 → 킥오프 허용', st2['cond'] == 30 and st2['running'] and not st2['condModal'], st2)
        pg.evaluate("() => { if (DS.Match.running && DS.Match.stop) DS.Match.stop(); DS.game.closeModal(); }")
        pg.wait_for_timeout(300)

        print('[사기 델타 · 결산 재정 블록]')
        # 1경기를 관리자 스킵으로 치러 결과에 따른 사기 변화가 규칙과 같은지
        res = pg.evaluate("""() => { const S = DS.game.state(); S.morale = 50; S.condition = 100; DS.game.save();
            window.__m0 = 50; DS.game.act('adminskip', null); return true; }""")
        pg.wait_for_timeout(4200)
        got = pg.evaluate("""() => { const S = DS.game.state(); const r = S.lastReport;
            return { morale: S.morale, gf: r ? r.homeScore : -1, ga: r ? r.awayScore : -1 }; }""")
        if got['gf'] >= 0:
            want = 5 if got['gf'] > got['ga'] else (-1 if got['gf'] == got['ga'] else None)
            if want is None:
                ok('사기 패배 델타 -4(코치) ~ -7', (got['morale'] - 50) in (-4, -7), got)
            else:
                ok('사기 %s 델타 %+d' % ('승' if want == 5 else '무', want), got['morale'] - 50 == want, got)
        else:
            ok('사기 델타 측정', False, '경기 결과 없음')

        pg.evaluate("""() => { const S = DS.game.state(); S.money = 568;
            S.lastReport = { wage: { net: -730 }, roundLabel: '38라운드' };
            S.round = 38; S.seasonOver = true; S.seasonReview = null; DS.game.save(); }""")
        pg.evaluate("() => { DS.game.act('sectskip', null); DS.game.act('secclose', null); DS.game.act('closemodal', null); }")
        pg.wait_for_timeout(400)
        pg.evaluate("() => DS.game.act('seasonreview', null)")
        pg.wait_for_timeout(600)
        txt = pg.evaluate("() => { const m = document.getElementById('modal'); return m && m.classList.contains('on') ? m.innerText : ''; }")
        ok('결산 재정 블록 — 재정 결산', '재정 결산' in txt, '')
        ok('  시즌 종료 잔액 568', '시즌 종료 잔액' in txt and '568' in txt, '')
        ok('  마지막 라운드 순수익 -730', '마지막 라운드 순수익' in txt and '-730' in txt, '')
        ok('  새 시즌 지급 예정', '새 시즌 지급 예정' in txt, '')

        ok('콘솔 오류 0', len(errs) == 0 and pg.evaluate("() => (window.__DS_ERRS || []).length") == 0, errs[:2])
        b.close()
finally:
    if srv: srv.shutdown()

print('\n결과: %d PASS / %d FAIL' % (len(PASS), len(FAIL)))
if FAIL:
    print('실패:', FAIL)
    sys.exit(1)
