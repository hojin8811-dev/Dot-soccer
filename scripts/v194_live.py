#!/usr/bin/env python3
"""v194 라이브 확인 — 실제 GitHub Pages(https://hojin8811-dev.github.io/Dot-soccer/?v=194&b=225)
844×390 실클릭 검증. 로컬 검증(scripts/v194_check.py)의 핵심 항목을 라이브에서 다시 본다.

  python3 scripts/v194_live.py
"""
import os, sys, json
os.environ.setdefault('LD_LIBRARY_PATH', '/workspace/.libs/root/usr/lib/x86_64-linux-gnu:/workspace/.libs/root/lib/x86_64-linux-gnu')
from playwright.sync_api import sync_playwright

LIVE = 'https://hojin8811-dev.github.io/Dot-soccer/index.html?v=194&b=225&lang=ko'
OUT = os.environ.get('OUT', '/workspace/downloads/v194-live')
os.makedirs(OUT, exist_ok=True)
PASS, FAIL = [], []
ERRS, HERR = [], []


def ck(ok, name, detail=''):
    (PASS if ok else FAIL).append(name)
    print(('PASS ' if ok else 'FAIL ') + name + (' — ' + str(detail) if detail else ''), flush=True)


def shot(pg, name):
    try:
        pg.screenshot(path=os.path.join(OUT, 'v194-live-%s.png' % name))
    except Exception:
        pass


def real_click(pg, sel):
    box = pg.evaluate("""(s) => { const e = document.querySelector(s); if (!e) return null;
      const r = e.getBoundingClientRect(); return { x: r.x + r.width / 2, y: r.y + r.height / 2, w: r.width, h: r.height }; }""", sel)
    if not box or box['w'] < 2 or box['h'] < 2:
        return False
    pg.mouse.click(box['x'], box['y'])
    return True


def close_modals(pg):
    for _ in range(20):
        st = pg.evaluate("""() => {
          if (document.getElementById('opening') && document.getElementById('opening').classList.contains('on')) {
            const b = document.querySelector('#op-skip'); if (b) { b.click(); return 'o'; }
          }
          const ids = ['modal', 'm-iap', 'm-iap-sec', 'm-sec'];
          const open = ids.filter(function (id) { const e = document.getElementById(id); return !!(e && e.classList.contains('on')); });
          if (!open.length) return '';
          const id = open[open.length - 1];
          if (id === 'm-sec') {
            const c = document.querySelector('#m-sec [data-act="secclose"], #m-sec .sec-scrim');
            if (c) c.click(); else document.getElementById('m-sec').classList.remove('on');
            return 's';
          }
          const e = document.getElementById(id);
          const c = e.querySelector('[data-act="closemodal"], .st-next, .sheet-x, [data-iap="close"]');
          if (c) { c.click(); return 'x'; }
          e.classList.remove('on');
          return 'n';
        }""")
        if not st:
            return
        pg.wait_for_timeout(200)


def wire(pg):
    pg.on('console', lambda m: (ERRS.append('console.' + m.type + ': ' + m.text) if m.type == 'error' else None))
    pg.on('pageerror', lambda e: ERRS.append('pageerror: ' + str(e)))
    pg.on('response', lambda r: (HERR.append('%d %s' % (r.status, r.url)) if r.status >= 400 and 'favicon' not in r.url else None))


def main():
    aces = []
    with sync_playwright() as pw:
        br = pw.chromium.launch()
        # L1~L3 — 새로고침 3회: 에이스 고정 + 버전
        for i in range(3):
            ctx = br.new_context(viewport={'width': 844, 'height': 390}, device_scale_factor=2, service_workers='block')
            pg = ctx.new_page(); wire(pg)
            pg.goto(LIVE + '&unlock=1', wait_until='load')
            pg.wait_for_timeout(1300)
            real_click(pg, '#title-start')
            pg.wait_for_timeout(1900)
            close_modals(pg); close_modals(pg)
            pg.wait_for_timeout(400)
            ver = pg.evaluate("() => DS.VER")
            if i == 0:
                ck(ver['label'] == 'v194' and str(ver['b']) == '225', 'L1 라이브 DS.VER', json.dumps(ver, ensure_ascii=False))
            pg.evaluate("() => { const b = document.querySelector('[data-act=\"tab\"][data-tab=\"home\"]'); if (b) b.click(); }")
            pg.wait_for_timeout(800)
            a = pg.evaluate("() => DS.game.v194.ace()")
            aces.append({'n': a['name'] if a else None, 'pos': a['pos'] if a else None, 'ovr': a['ovr'] if a else None})
            if i == 0:
                shot(pg, 'L2-scout')
                # L4~L6 — 저컨디션 8명 점검 시트 하단 버튼
                pg.evaluate("""() => { const S = DS.game.state();
                  const xi = S.lineup.map(id => S.squad.find(p => p.id === id)).filter(Boolean);
                  S.squad.forEach(p => { p.cond = 95; });
                  xi.slice(0, 8).forEach(p => { DS.game.v193.setCond(p.id, 8 + (p.number || 0) % 7); });
                  const b = document.querySelector('[data-act="tab"][data-tab="home"]'); if (b) b.click(); }""")
                pg.wait_for_timeout(900)
                real_click(pg, '#screen-home .lb-lowxi')
                pg.wait_for_timeout(700)
                fit = pg.evaluate("() => DS.game.v194.lowXiSheetFit()")
                ck(fit and fit['rows'] >= 8 and fit['footVisible'], 'L3 저컨디션 8명 — 하단 버튼 화면 안',
                   json.dumps(fit, ensure_ascii=False)[:200] if fit else 'none')
                shot(pg, 'L3-lowxi-8')
                b4 = pg.evaluate("() => DS.game.state().condition")
                rot = real_click(pg, '#modal.on [data-act="lowxirot"]')
                pg.wait_for_timeout(900)
                aft = pg.evaluate("() => ({ cond: DS.game.state().condition, low: DS.game.state().lineup.length })")
                ck(rot is not None and aft['cond'] >= b4, 'L4 원클릭 최적 로테이션 실클릭', '평균 %s → %s' % (b4, aft['cond']))
                shot(pg, 'L4-after-rotation')
                close_modals(pg)
                pg.wait_for_timeout(300)
                # L5 — 로비 상단 한 줄(주간 배지 3줄 아님)
                top = pg.evaluate("""() => { const b = document.querySelector('#screen-home .lb-toprow .wk-badge');
                  if (!b) { return null; } const r = b.getBoundingClientRect();
                  return { h: Math.round(r.height), sh: b.scrollHeight, ch: b.clientHeight,
                    rowH: Math.round(document.querySelector('#screen-home .lb-toprow').getBoundingClientRect().height) }; }""")
                ck(top and top['h'] <= 32 and top['sh'] <= top['ch'] + 2, 'L5 로비 상단 한 줄 — 배지 3줄 찢김 0', json.dumps(top, ensure_ascii=False) if top else 'none')
                # L6 — 마이팀 팀 컨디션 카드
                pg.evaluate("() => { const b = document.querySelector('[data-act=\"tab\"][data-tab=\"squad\"]'); if (b) b.click(); }")
                pg.wait_for_timeout(900)
                real_click(pg, '.sq-pane-b[data-k="team"]')
                pg.wait_for_timeout(700)
                card = pg.evaluate("""() => { const c = document.querySelector('#screen-squad .sq-mood');
                  if (!c) { return null; } const b = c.closest('.sq-pane-body');
                  return { cardB: Math.round(c.getBoundingClientRect().bottom), paneB: b ? Math.round(b.getBoundingClientRect().bottom) : null,
                    sh: b ? b.scrollHeight : null, ch: b ? b.clientHeight : null }; }""")
                ck(card and card['paneB'] and card['cardB'] <= card['paneB'] + 1, 'L6 마이팀 팀 컨디션 카드 하단 잘림 0',
                   json.dumps(card, ensure_ascii=False) if card else 'none')
                shot(pg, 'L6-squad-team')
            ctx.close()
        names = [x['n'] for x in aces]
        ck(len(set(names)) == 1 and names[0], 'L2 새로고침 3회 — 상대 에이스 동일', json.dumps(aces, ensure_ascii=False))
        # L7~L11 — 한 경기: 추천 컨디션 하한 · 결과서 수입/태그
        ctx = br.new_context(viewport={'width': 844, 'height': 390}, device_scale_factor=2, service_workers='block')
        pg = ctx.new_page(); wire(pg)
        pg.goto(LIVE + '&unlock=1', wait_until='load')
        pg.wait_for_timeout(1300)
        real_click(pg, '#title-start')
        pg.wait_for_timeout(1900)
        close_modals(pg); close_modals(pg)
        real_click(pg, '[data-act="kickoff"]')
        pg.wait_for_timeout(1000)
        if pg.evaluate("() => !!document.querySelector('#modal.on[data-lowxi=\"1\"]')"):
            real_click(pg, '#modal.on [data-act="lowxigo"]')
            pg.wait_for_timeout(1400)
        inm = pg.evaluate("() => document.body.classList.contains('in-match')")
        ck(inm, 'L7 라이브 실경기 킥오프')
        if inm:
            pg.evaluate("""() => { const S = DS.game.state();
              (S.bench || []).forEach(id => { try { DS.game.v193.setCond(id, 20); } catch (e) {} }); }""")
            pg.evaluate("() => { DS.Match.setSpeed(4); }")
            half = False
            for _ in range(170):
                pg.wait_for_timeout(300)
                pg.evaluate("() => { const t = document.querySelector('[data-act=\"tutskip\"]'); if (t) t.click(); }")
                if pg.evaluate("() => !!document.querySelector('#m-overlay.on .adv-panel')"):
                    half = True
                    break
            ck(half, 'L8 라이브 하프타임 추천서')
            if half:
                al = pg.evaluate("() => DS.game.v194.advLow()")
                ck(al and al['rowsInLow'] == 0 and al['benchLow'] > 0, 'L9 추천서 — 컨디션 35 이하 벤치 투입 0',
                   json.dumps({k: al[k] for k in ('rows', 'rowsInLow', 'benchLow', 'blocked')}, ensure_ascii=False) if al else 'none')
                shot(pg, 'L9-advice-lowcond')
                pg.evaluate("""() => { const S = DS.game.state();
                  (S.bench || []).forEach(id => { try { DS.game.v193.setCond(id, 90); } catch (e) {} }); }""")
                real_click(pg, '#m-overlay.on [data-act="advstart"]') or real_click(pg, '#m-overlay.on [data-act="halftime2"]')
                pg.wait_for_timeout(600)
            done = False
            for _ in range(420):
                pg.wait_for_timeout(300)
                if pg.evaluate("() => !!document.querySelector('#modal.on[data-report=\"1\"]')"):
                    done = True
                    break
                pg.evaluate("""() => { const b = document.querySelector('#m-overlay.on [data-act="halftime2"], #m-overlay.on [data-act="advstart"], #m-overlay.on [data-act="subclose"]'); if (b) b.click(); }""")
            ck(done, 'L10 라이브 결과서')
            if done:
                ec = pg.evaluate("() => DS.game.v194.econ()")
                tg = pg.evaluate("() => DS.game.v194.tags()")
                ck(ec and ec['incSum'] == ec['reward'], 'L11 수입 내역 합계 = 실제 입금액',
                   '내역 %s · 입금 %s' % (ec['incSum'] if ec else None, ec['reward'] if ec else None))
                goals = pg.evaluate("() => { const r = DS.game.state().lastReport; return (r.goals || []).length + (r.cautions || []).length; }")
                ck(tg and tg['goalTags'] >= goals, 'L12 결과서 득점·경고 팀 태그', json.dumps(tg, ensure_ascii=False)[:160] if tg else 'none')
                shot(pg, 'L10-report')
        ck(not ERRS, 'L13 라이브 콘솔 오류 0', '; '.join(ERRS[:3]) or '0')
        ck(not HERR, 'L14 라이브 404 0', '; '.join(HERR[:3]) or '0')
        ctx.close(); br.close()
    print('\n===== 라이브 %d PASS / %d FAIL =====' % (len(PASS), len(FAIL)))
    for f in FAIL:
        print('  FAIL ' + f)
    print('screenshots', OUT)


if __name__ == '__main__':
    main()
