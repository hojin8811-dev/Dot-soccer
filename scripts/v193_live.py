#!/usr/bin/env python3
"""v193 라이브 확인 — 실제 GitHub Pages(https://hojin8811-dev.github.io/Dot-soccer/?v=193&b=224)
844×390 실클릭 검증. 로컬 검증(scripts/v193_check.py)과 같은 항목을 라이브에서 다시 본다.
"""
import os, sys, json
os.environ.setdefault('LD_LIBRARY_PATH', '/workspace/.libs/root/usr/lib/x86_64-linux-gnu:/workspace/.libs/root/lib/x86_64-linux-gnu')
from playwright.sync_api import sync_playwright

LIVE = 'https://hojin8811-dev.github.io/Dot-soccer/index.html?v=193&b=224&lang=ko'
OUT = os.environ.get('OUT', '/workspace/downloads/v193-live')
os.makedirs(OUT, exist_ok=True)
PASS, FAIL = [], []
ERRS, HERR = [], []


def ck(ok, name, detail=''):
    (PASS if ok else FAIL).append(name)
    print(('PASS ' if ok else 'FAIL ') + name + (' — ' + str(detail) if detail else ''), flush=True)


def shot(pg, name):
    try:
        pg.screenshot(path=os.path.join(OUT, 'v193-live-%s.png' % name))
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


def main():
    with sync_playwright() as pw:
        br = pw.chromium.launch()
        ctx = br.new_context(viewport={'width': 844, 'height': 390}, device_scale_factor=2, service_workers='block')
        pg = ctx.new_page()
        pg.on('console', lambda m: (ERRS.append('console.' + m.type + ': ' + m.text) if m.type == 'error' else None))
        pg.on('pageerror', lambda e: ERRS.append('pageerror: ' + str(e)))
        pg.on('response', lambda r: (HERR.append('%d %s' % (r.status, r.url)) if r.status >= 400 and 'favicon' not in r.url else None))
        pg.goto(LIVE + '&unlock=1', wait_until='load')
        pg.wait_for_timeout(1200)
        real_click(pg, '#title-start')
        pg.wait_for_timeout(1800)
        close_modals(pg); close_modals(pg)
        pg.wait_for_timeout(400)
        ver = pg.evaluate("() => DS.VER")
        ck(ver['label'] == 'v193' and str(ver['b']) == '224', 'L1 라이브 DS.VER', json.dumps(ver, ensure_ascii=False))
        # 컨디션 낮은 선발 2명 만들기(플레이 상태를 QA 훅으로)
        prep = pg.evaluate("""() => { const S = DS.game.state();
          const xi = S.lineup.map(id => S.squad.find(p => p.id === id)).filter(Boolean);
          S.squad.forEach(p => { p.cond = 95; });
          if (xi[1]) DS.game.v193.setCond(xi[1].id, 8);
          if (xi[4]) DS.game.v193.setCond(xi[4].id, 20);
          const b = document.querySelector('[data-act="tab"][data-tab="home"]'); if (b) b.click();
          return { xi: xi.length, low: DS.game.v193.lowXi().n }; }""")
        pg.wait_for_timeout(900)
        low = pg.evaluate("() => DS.game.v193.lowXi()")
        ck(low['n'] >= 2 and low['badge'] >= 1, 'L2 로비 컨디션 경고 띠', json.dumps({'n': low['n'], 'text': low['badgeText']}, ensure_ascii=False))
        shot(pg, 'L2-lobby-lowxi')
        clicked = real_click(pg, '#screen-home .lb-lowxi')
        pg.wait_for_timeout(700)
        sheet = pg.evaluate("""() => ({ on: !!document.querySelector('#modal.on[data-lowxi="1"]'),
          rows: document.querySelectorAll('#modal.on .lowxi-row').length })""")
        ck(clicked and sheet['on'] and sheet['rows'] >= 2, 'L3 점검 시트 실클릭', json.dumps(sheet, ensure_ascii=False))
        shot(pg, 'L3-lowxi-sheet')
        before = pg.evaluate("() => DS.game.state().condition")
        rot = real_click(pg, '#modal.on [data-act="lowxirot"]')
        pg.wait_for_timeout(900)
        after = pg.evaluate("""() => ({ cond: DS.game.state().condition, ledger: DS.game.v193.ledger(), low: DS.game.v193.lowXi().n })""")
        ck(rot and after['cond'] >= before and after['ledger']['sum'] == after['ledger']['squad'],
           'L4 원클릭 최적 로테이션', '평균 %s → %s · 장부 %s' % (before, after['cond'], json.dumps(after['ledger'], ensure_ascii=False)[:120]))
        shot(pg, 'L4-after-rotation')
        real_click(pg, '#modal.on [data-act="closemodal"]')
        pg.wait_for_timeout(400)
        # 마이팀 라벨 · 조직력/MP 단일 출처
        pg.evaluate("() => { const b = document.querySelector('[data-act=\"tab\"][data-tab=\"squad\"]'); if (b) b.click(); }")
        pg.wait_for_timeout(900)
        sq = pg.evaluate("""() => { const e = document.querySelector('.sq-org');
          return { org: e ? Number(e.getAttribute('data-org')) : null, ts: DS.game.v193.stat(),
            lbl: ((document.querySelector('.sqb-lbl') || {}).innerText || '') }; }""")
        ck('1군' in sq['lbl'] and sq['org'] == sq['ts']['org'], 'L5 마이팀 라벨·조직력 단일 출처',
           '%s · org %s / TS %s' % (sq['lbl'], sq['org'], sq['ts']['org']))
        shot(pg, 'L5-squad')
        pg.evaluate("() => { const b = document.querySelector('[data-act=\"tab\"][data-tab=\"club\"]'); if (b) b.click(); }")
        pg.wait_for_timeout(900)
        mp = pg.evaluate("""() => { const e = document.querySelector('#screen-club .cp-chip.gold');
          return { mp: e ? Number(e.getAttribute('data-mp')) : null, ts: DS.game.v193.mp() }; }""")
        ck(mp['mp'] == mp['ts']['mp'], 'L6 MP 단일 출처(클럽 칩)', json.dumps(mp, ensure_ascii=False)[:160])
        shot(pg, 'L6-club')
        # 하프타임 추천서 — 추천 행 ≤ 3 · 접힌 띠
        pg.evaluate("() => { const b = document.querySelector('[data-act=\"tab\"][data-tab=\"home\"]'); if (b) b.click(); }")
        pg.wait_for_timeout(600)
        real_click(pg, '[data-act="kickoff"]')
        pg.wait_for_timeout(1000)
        if pg.evaluate("() => !!document.querySelector('#modal.on[data-lowxi=\"1\"]')"):
            real_click(pg, '#modal.on [data-act="lowxigo"]')
            pg.wait_for_timeout(1400)
        inm = pg.evaluate("() => document.body.classList.contains('in-match')")
        ck(inm, 'L7 라이브 실경기 킥오프')
        if inm:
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
                a0 = pg.evaluate("() => DS.game.v193.adv()")
                shot(pg, 'L8-advice')
                okrows = a0['n'] <= 3
                for i in range(2):
                    if not real_click(pg, '#m-overlay.on .adv-go:not([disabled])'):
                        break
                    pg.wait_for_timeout(500)
                    a = pg.evaluate("() => DS.game.v193.adv()")
                    dom = pg.evaluate("""() => ({ rows: document.querySelectorAll('#m-overlay.on .adv-rows .adv-row').length,
                      all: document.querySelectorAll('#m-overlay.on .adv-row').length,
                      strip: document.querySelectorAll('#m-overlay.on .adv-done-strip').length })""")
                    okrows = okrows and a['n'] <= 3 and dom['all'] <= 3 and dom['strip'] == 1
                    ck(okrows, 'L9-%d 라이브 교체 %d회 후 추천·총 행 ≤ 3 · 접힌 띠' % (i + 1, i + 1),
                       'adv %s · all %s · strip %s' % (a['n'], dom['all'], dom['strip']))
                shot(pg, 'L9-after-subs')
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
                rep = pg.evaluate("() => DS.game.v193.report()")
                txt = pg.evaluate("() => (document.getElementById('modal').innerText || '').replace(/\\n/g, ' ')")
                c = rep['cond']
                ck(c['total'] == c['squad'] and c['played'] + c['rested'] == c['squad'],
                   'L11 결과서 뛴+벤치 = 1군', 'played %s + rested %s = %s / squad %s' % (c['played'], c['rested'], c['total'], c['squad']))
                ck(rep['ratingsN'] == c['played'], 'L12 선수 평점 인원 = 출전 인원', 'ratings %s · played %s' % (rep['ratingsN'], c['played']))
                ck(('합계 %s명' % c['total']) in txt, 'L13 결과서 합계 문구', txt[txt.find('컨디션'):txt.find('컨디션') + 120])
                shot(pg, 'L10-report')
        ck(not ERRS, 'L14 라이브 콘솔 오류 0', '; '.join(ERRS[:3]) or '0')
        ck(not HERR, 'L15 라이브 404 0', '; '.join(HERR[:3]) or '0')
        ctx.close(); br.close()
    print('\n===== 라이브 %d PASS / %d FAIL =====' % (len(PASS), len(FAIL)))
    for f in FAIL:
        print('  FAIL ' + f)
    print('screenshots', OUT)


if __name__ == '__main__':
    main()
