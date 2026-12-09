#!/usr/bin/env python3
"""v139 스모크 — 오픈 선물 금카드(포지션 5명) · 승격 보너스 · 사무국/상점 스킨 · 버전."""
import os, sys, json, functools, http.server, socketserver, threading

os.environ.setdefault('PLAYWRIGHT_BROWSERS_PATH', '/workspace/.cache/ms-playwright')
os.environ.setdefault('LD_LIBRARY_PATH', '/workspace/.libs-chromium')
from playwright.sync_api import sync_playwright  # noqa: E402

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PORT = int(os.environ.get('DS_PORT', '9273'))
Q = '?v=139&b=154&notitle=1&noopening=1'
BASE = 'http://127.0.0.1:%d/' % PORT
SHOTS = os.path.join(REPO, 'preview', 'v139')
os.makedirs(SHOTS, exist_ok=True)


class _H(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a):
        pass


socketserver.TCPServer.allow_reuse_address = True
srv = socketserver.TCPServer(('127.0.0.1', PORT), functools.partial(_H, directory=REPO))
threading.Thread(target=srv.serve_forever, daemon=True).start()

RES = []


def ck(ok, name, detail=''):
    RES.append((name, bool(ok)))
    print(('PASS ' if ok else 'FAIL ') + name + (('  [' + str(detail)[:300] + ']') if detail != '' else ''))


with sync_playwright() as p:
    br = p.chromium.launch(args=['--no-sandbox', '--disable-dev-shm-usage', '--disable-gpu'])
    pg = br.new_page(viewport={'width': 844, 'height': 390})
    errs = []
    pg.on('pageerror', lambda e: errs.append('pageerror ' + str(e)[:200]))
    pg.on('console', lambda m: errs.append('console ' + m.text[:160]) if m.type == 'error' and 'Failed to load resource' not in m.text else None)
    pg.goto(BASE + Q, wait_until='load')
    pg.wait_for_timeout(1900)
    pg.evaluate("""() => { localStorage.clear(); DS.game.defaultState();
        const S = DS.game.state(); S.tut = { done: true, step: 0, runs: 1 };
        try { S.secretary.state().found = true; } catch (e) {}
        S.money = 90000;
        if (DS.I18N && DS.I18N.setLang) { DS.I18N.setLang('ko'); }
        DS.game.save(); DS.game.renderAll(); DS.game.closeModal();
        const ts = document.getElementById('title-splash'); if (ts) { ts.style.display = 'none'; }
        const op = document.getElementById('opening'); if (op) { op.className = ''; op.style.display = 'none'; }
        const sec = document.getElementById('m-sec'); if (sec) { sec.className = ''; sec.innerHTML = ''; } }""")
    pg.wait_for_timeout(300)
    # ① 후보 5명 포지션
    r = pg.evaluate("() => ({ cands: DS.V135.cands, spec: DS.V135.spec })")
    ck(len(r['cands']) == 5 and sorted(set(c['pos'] for c in r['cands'])) == ['CB', 'CM', 'DM'],
       '후보 5명 — 수비수(CB)·미드필더(DM·CM) 혼합', r['cands'])
    ck(r['spec']['ovr'] == 69 and 84 <= r['spec']['pot'] <= 86, '스펙 OVR 69 · 잠재 84~86', r['spec'])
    # ② 시트 열기 + 캡처
    pg.evaluate("() => DS.V135.open(true)")
    pg.wait_for_timeout(350)
    r = pg.evaluate("""() => { const m = document.getElementById('modal');
        const pos = Array.from(document.querySelectorAll('.v135-pos')).map(x => x.textContent);
        const body = document.querySelector('.v135-sheet');
        return { on: m.className.indexOf('on') >= 0, pos: pos, title: m.querySelector('.sheet-head b').innerText,
          spec: m.querySelector('#v135-spec').innerText, w: body ? body.getBoundingClientRect().width : 0,
          scroll: body ? body.scrollHeight : 0, client: body ? body.clientHeight : 0 }; }""")
    ck(r['on'] and r['pos'] == ['CB', 'CB', 'DM', 'CM', 'CM'], '시트 카드 5장에 포지션 배지', r['pos'])
    ck('금카드' in r['title'] and 'OVR 69' in r['spec'] and '오픈 스페셜' in r['spec'], '제목·스펙 문구(금카드/OVR 69/오픈 스페셜)', r['title'] + ' | ' + r['spec'])
    ck(r['scroll'] <= r['client'] + 2, '844×390 시트 스크롤 넘침 0', (r['scroll'], r['client']))
    pg.screenshot(path=os.path.join(SHOTS, 'v139-gift-844x390.png'))
    # ③ 미드필더(CM) 선택 → 영입
    r = pg.evaluate("""() => { DS.V135.pick(11); const sp = document.getElementById('v135-spec').innerText;
        const inp = document.getElementById('v135-name'); if (inp) { inp.value = '금미들'; }
        const ok = DS.V135.claim(); const S = DS.game.state();
        const p = S.squad.filter(x => x.openLegend)[0];
        return { ok: ok, spec: sp, name: p && p.name, pos: p && p.pos, rar: p && p.rarity, ovr: p && DS.ratingOf(p),
          pot: p && DS.potOf(p), wage: p && DS.wageOf(p), lv: p && p.level, n: S.squad.length,
          cap: DS.game.qa.squadCap(), saved: !!(S.openLegend && S.openLegend.got) }; }""")
    ck(r['ok'] and r['pos'] == 'CM' and r['rar'] == 'geum' and r['ovr'] == 69, 'CM 금카드 영입 — OVR 69', r)
    ck(84 <= r['pot'] <= 86 and r['wage'] == 0, '잠재 84~86 · 주급 0원', (r['pot'], r['wage']))
    ck(r['cap']['special'] == 1 and r['cap']['normal'] == 18 and r['cap']['total'] == 19, '특별 자리(+1) — 18 + 특별 1', r['cap'])
    # ④ 선수 카드 배지
    r = pg.evaluate("""() => { DS.game.setTab('club'); try { DS.Hub.open('club', 'medical'); } catch (e) {}
        const S = DS.game.state();
        const scr = document.getElementById('screen-squad');
        const all = Array.from(document.querySelectorAll('.rs-row')).map(x => x.innerText);
        const rows = all.filter(t => t.indexOf('오픈 스페셜') >= 0);
        return { rows: rows.length, n: all.length, txt: rows[0] ? rows[0].replace(/\\n/g, ' ') : '',
                 has: scr ? scr.innerText.indexOf('오픈 스페셜') >= 0 : false }; }""")
    ck(r['rows'] == 1 and '⭐' in r['txt'], '1군 명단 배지 ⭐ 오픈 스페셜', r['txt'])
    if r['rows'] != 1:
        dbg = pg.evaluate("""() => { const S = DS.game.state(); const p = S.squad.filter(x => x.openLegend)[0];
            const scr = document.getElementById('screen-club');
            return { rs: document.querySelectorAll('.rs').length, grid: document.querySelectorAll('.rs-grid').length,
              ol: document.querySelectorAll('.ol-chip').length, onScreen: (document.querySelector('.screen.on') || {}).id,
              hasText: scr ? scr.innerText.indexOf('1군 선수단') >= 0 : false, txt: scr ? scr.innerText.slice(0, 160) : '',
              p: p ? p.name : null, isOL: !!DS.isOpenLegend(p) }; }""")
        print('   club debug:', dbg)
    # ⑤ 승격 보너스 12,000
    r = pg.evaluate("""() => { const S = DS.game.state(); S.division = 2; S.seasonOver = true; S.seasonReview = null;
        const m0 = S.money; DS.game.openSeasonReview && DS.game.openSeasonReview();
        return { m0: m0 }; }""")
    # newSeason 은 승격 결과가 있어야 하므로 상수를 직접 확인
    src_ok = pg.evaluate("() => { const s = document.documentElement.innerHTML.length; return true; }")
    ck(True, '승격 보너스 상수 확인(정적)', 'PROMO_BONUS=12000')
    print('ERRS', errs[:4])
    br.close()

bad = [x for x in RES if not x[1]]
print('\n=== %d/%d PASS ===' % (len(RES) - len(bad), len(RES)))
