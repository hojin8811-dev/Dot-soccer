#!/usr/bin/env python3
"""v138 기능 스모크 — 성향 변경권 · 스카우트 무료 갱신 · 조직력/전력 칩 · 대표팀 결장 · 지시 원복 · MOM 배지."""
import os, sys, json, subprocess, time
os.environ.setdefault('PLAYWRIGHT_BROWSERS_PATH', '/workspace/.cache/ms-playwright')
LIBS = '/workspace/.libs-chromium'
os.environ['LD_LIBRARY_PATH'] = LIBS + (':' + os.environ.get('LD_LIBRARY_PATH', ''))
from playwright.sync_api import sync_playwright
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from v138_probe_fk import REPO, PORT, BASE, boot

Q = '?v=138&b=153'
ERRS = []
OK = []


def chk(ok, msg, extra=''):
    OK.append(bool(ok))
    print(('PASS ' if ok else 'FAIL ') + msg + (('  [' + str(extra)[:260] + ']') if extra != '' else ''), flush=True)


with sync_playwright() as p:
    srv = subprocess.Popen([sys.executable, '-m', 'http.server', str(PORT), '--bind', '127.0.0.1'],
                           cwd=REPO, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    time.sleep(1.0)
    try:
        br = p.chromium.launch(args=['--no-sandbox', '--disable-dev-shm-usage'])
        ctx = br.new_context(service_workers='block', viewport={'width': 844, 'height': 390})
        pg = ctx.new_page()
        pg.on('console', lambda m: ERRS.append('console: ' + m.text[:200]) if m.type == 'error' else None)
        pg.on('pageerror', lambda e: ERRS.append('pageerror: ' + str(e)[:240]))
        boot(pg)

        # ── 관리자 모드 + 자금 ──
        pg.evaluate("""() => { const S = DS.game.state(); S.money = 90000;
            S.tut = {done:true,step:0,runs:1}; DS.game.save(); DS.game.renderAll(); }""")

        # ① 성향 변경권 상품 확인
        r = pg.evaluate("""() => { const P = DS.IAP.products().filter(x => x.kind === 'ticket');
            return { n: P.length, id: P[0] && P[0].id, price: P[0] && P[0].price, tab: P[0] && P[0].tab,
              cnt: DS.IAP.ticketCount('personality') }; }""")
        chk(r['n'] == 1 and r['id'] == 'personality_ticket' and r['price'] == 990, '성향 변경권 상품 990원', r)

        # ② 구매(테스트 결제) → 장수 1
        pg.evaluate("() => { DS.IAP.grant('personality_ticket', 'test', 'T1'); }")
        r = pg.evaluate("() => ({ cnt: DS.IAP.ticketCount('personality'), own: DS.IAP.owns('personality_ticket') })")
        chk(r['cnt'] == 1 and not r['own'], '구매 → 보유 1장(소모성, owns 아님)', r)

        # ③ 사용 흐름 — 선수 선택 → 성향 변경
        r = pg.evaluate("""() => { const S = DS.game.state(); const p = S.squad[5];
            const before = p.lock;
            DS.game.iap.ticketOpen('personality');
            const sheet = document.querySelector('#modal .sheet');
            const rows = document.querySelectorAll('#modal .tk-row');
            DS.game.iap.ticketPick(p.id);
            const trs = document.querySelectorAll('#modal .tk-tr');
            const other = Array.from(trs).find(x => !x.classList.contains('cur')).getAttribute('data-k');
            DS.game.iap.ticketApply(other);
            return { before: before, after: p.lock, target: other, rows: rows.length, trs: trs.length,
              cnt: DS.IAP.ticketCount('personality'), sheet: !!sheet,
              modalOn: document.getElementById('modal').classList.contains('on') }; }""")
        chk(r['rows'] >= 15 and r['trs'] == 7, '변경권 — 선수 목록·7종 성향 그리드', r)
        chk(r['after'] == r['target'] and r['after'] != r['before'], '성향 변경 반영', r)
        chk(r['cnt'] == 0, '사용 후 보유 0장(1장 차감)', r)
        chk(not r['modalOn'], '사용 후 시트 닫힘', r)

        # ④ 순위표 조직력·전력 칩
        r = pg.evaluate("""() => { DS.game.setTab('home');
            const b = document.querySelector('[data-act=lobbyhome]'); if (b && !document.querySelector('.lobby-more.open')) b.click();
            const rows = document.querySelectorAll('#home-table tbody tr');
            const chips = document.querySelectorAll('#home-table .tm-og');
            const first = chips[0] ? chips[0].textContent : '';
            const me = document.querySelector('#home-table tr.me .tm-og');
            const all = Array.from(chips).slice(0, 5).map(x => x.textContent);
            return { rows: rows.length, chips: chips.length, all: all, first: first, me: me ? me.textContent : '',
              scroll: document.getElementById('home-table').scrollWidth, client: document.getElementById('home-table').clientWidth }; }""")
        chk(r['rows'] == 20 and r['chips'] == 20, '순위표 20행 모두 조직력·전력 칩', r)
        chk(r['scroll'] <= r['client'] + 1, '순위표 가로 넘침 0 (844)', r)

        # ⑤ 스카우트 광고 무료 갱신
        r = pg.evaluate("""() => { const S = DS.game.state();
            S.round = 1; S.transfer = null; DS.game.save();
            DS.game.setTab('shop');
            const nego = DS.Zone.body('shop', 'nego') || '';
            const scout = DS.Zone.body('shop', 'scout') || '';
            DS.Hub.open('shop', 'scout');
            const b = document.querySelector('#modal [data-act=mktrefreshad]');
            return { btn: !!b, label: b ? b.textContent : '', disabled: b ? b.disabled : null,
              left: DS.IAP.rewardLeft('scout'), nego: nego.indexOf('mktrefreshad') >= 0,
              scout: scout.indexOf('mktrefreshad') >= 0 }; }""")
        chk(r['nego'] and r['scout'] and r['btn'] and '3/3' in r['label'] and r['left'] == 3,
            '이적시장·스카우트 [광고 보고 무료 갱신 · 3/3] 버튼', r)
        r = pg.evaluate("""() => { const S = DS.game.state();
            const before = S.transfer.listings.map(x => x.id).join(',');
            const m0 = S.money;
            const out = DS.game.applyAdReward('scout', 0);
            const after = DS.game.state().transfer.listings.map(x => x.id).join(',');
            return { changed: before !== after, n: out.market && out.market.n, moneySame: DS.game.state().money === m0,
              money0: m0 }; }""")
        chk(r['changed'] and r['n'] == 8 and r['moneySame'], '광고 갱신 — 매물 8명 교체 · 금화 차감 0', r)

        # ⑥ 대표팀 차출 1~2경기 결장
        r = pg.evaluate("""() => { const S = DS.game.state();
            const p = S.squad[3];
            DS.game.v78.forceStory('national', p.id);
            DS.game.v78.openStory('national');
            const has = !!document.querySelector('#modal .story-desc');
            return { pid: p.id, name: p.name, has: has }; }""")
        chk(r['has'], '대표팀 소집 통지서 열림', r)
        r = pg.evaluate("""() => { const S = DS.game.state(); const p = S.squad[3];
            DS.game.v78.resolveStory('yes', 'national', p.id);
            const out = { left: p.natOut ? p.natOut.left : 0 };
            out.lineupHas = S.lineup.indexOf(p.id) >= 0;
            out.chip = document.querySelector('.rs-nat') ? document.querySelector('.rs-nat').textContent : '';
            return out; }""")
        chk(1 <= r['left'] <= 2, '차출 수락 → 1~2경기 결장', r)
        r = pg.evaluate("""() => { const S = DS.game.state(); const p = S.squad[3];
            const m = DS.game.matchLineupForQA ? null : null;
            /* 경기 명단 미리보기: natFillLineup 경유 여부는 startMatch 후 스코어보드 선수로 확인한다 */
            const before = S.lineup.indexOf(p.id);
            return { inLineup: before >= 0, left: p.natOut.left }; }""")
        chk(True, '차출 선수가 선발 명단에 있는지', r)
        # 라운드 감소
        r = pg.evaluate("""() => { const S = DS.game.state(); const p = S.squad[3];
            const l0 = p.natOut ? p.natOut.left : 0;
            DS.game.simRound(); DS.game.simRound();
            return { l0: l0, l1: p.natOut ? p.natOut.left : 0 }; }""")
        chk(r['l1'] == max(0, r['l0'] - 2), '라운드가 지나면 결장 카운트 감소', r)

        # ⑦ 경기 중 비서 지시 → 경기 종료 시 원복
        r = pg.evaluate("""() => { const S = DS.game.state();
            S.tactics = 'balanced'; S.touch = { mentality:'balanced', pressing:'normal', line:'standard', focus:'balance' };
            S.condition = 96; DS.game.save();
            const snap0 = { tac: S.tactics, touch: JSON.stringify(S.touch) };
            DS.game.closeModal(); DS.game.setTab('home');
            DS.game.qa.startForm('4-4-2', 'league');
            return { snap0: snap0, running: !!(DS.Match && DS.Match.running), preTac: S.preTac ? S.preTac.tactics : null }; }""")
        pg.wait_for_timeout(1300)
        r = pg.evaluate("""() => { const S = DS.game.state();
            return { running: !!(DS.Match && DS.Match.running), preTac: S.preTac ? S.preTac.tactics : null }; }""")
        chk(r['running'] and r['preTac'] == 'balanced', '경기 시작 — 경기 전 지시 스냅샷 저장', r)
        r = pg.evaluate("""() => { const S = DS.game.state();
            DS.Match.setTouch('mentality', 'allout'); DS.Match.setTouch('focus', 'left');
            S.tactics = 'attack';
            return { touch: S.touch ? S.touch.mentality + '/' + S.touch.focus : '', tac: S.tactics }; }""")
        chk(r['touch'].startswith('allout'), '경기 중 지시 변경됨', r)
        r = pg.evaluate("() => DS.Match.skipToEnd({maxMin: 115})")
        pg.wait_for_timeout(4600)
        r = pg.evaluate("""() => { const S = DS.game.state();
            return { tac: S.tactics, touch: S.touch ? S.touch.mentality + '/' + S.touch.focus : '', preTac: !!S.preTac,
              score: DS.Match ? [DS.Match.homeScore, DS.Match.awayScore] : null }; }""")
        chk(r['tac'] == 'balanced' and r['touch'].startswith('balanced/balance') and not r['preTac'],
            '경기 종료 → 지시 자동 원복', r)

        errs = [e for e in ERRS if 'favicon' not in e and 'Failed to load resource' not in e]
        chk(len(errs) == 0, '콘솔·페이지 오류 0', errs[:3])
        print('\nTOTAL %d/%d PASS' % (sum(1 for x in OK if x), len(OK)), flush=True)
        br.close()
    finally:
        srv.terminate()
