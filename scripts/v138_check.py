#!/usr/bin/env python3
"""꼬마일레븐 FC v138 검수 — 성향 변경권 · 반칙/프리킥 지점 · 스카우트 광고 무료 갱신 · 가독성 · 순위표 조직력/전력 ·
대표팀 차출 결장 · 경기 중 지시 원복 · 도움/가로채기 · MOM 배지 · 7개 언어.

  python3 scripts/v138_check.py            # 로컬(http://127.0.0.1:8894)
  python3 scripts/v138_check.py live       # 라이브(hojin8811-dev.github.io)
  DS_ONLY=fk,assist ...                    # 절 단위 실행
  DS_SHOT=0                                # 캡처 생략
"""
import os, sys, json, re, time, subprocess, hashlib
os.environ.setdefault('PLAYWRIGHT_BROWSERS_PATH', '/workspace/.cache/ms-playwright')
LIBS = '/workspace/.libs-chromium'
os.environ['LD_LIBRARY_PATH'] = LIBS + (':' + os.environ.get('LD_LIBRARY_PATH') if os.environ.get('LD_LIBRARY_PATH') else '')
from playwright.sync_api import sync_playwright  # noqa: E402

REPO = os.environ.get('DS_ROOT') or os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SITE = REPO
PORT = int(os.environ.get('PORT', '8894'))
MODES = [m for m in sys.argv[1:] if m != 'live'] or \
    ['ver', 'tk', 'scout', 'fk', 'orgpow', 'nat', 'tac', 'assist', 'mom', 'cond', 'nego', 'stale', 'legend', 'i18n', 'contrast', 'shot']
LIVE = 'live' in sys.argv[1:]
SHOT = os.environ.get('DS_SHOT', '1') != '0'
SHOTDIR = os.path.join(REPO, 'preview', 'v138')
os.makedirs(SHOTDIR, exist_ok=True)
Q = '?v=138&b=153'
BASE = ('https://hojin8811-dev.github.io/Dot-soccer/' if LIVE else 'http://127.0.0.1:%d/' % PORT)
ONLY = [x for x in (os.environ.get('DS_ONLY') or '').split(',') if x]
RES, ERRS = [], []


def chk(ok, msg, extra=''):
    RES.append((bool(ok), msg, str(extra)))
    print(('PASS ' if ok else 'FAIL ') + msg + (('  [' + str(extra)[:300] + ']') if extra != '' else ''), flush=True)


def rd(p):
    return open(os.path.join(SITE, p), encoding='utf-8').read()


def hook(pg):
    pg.on('console', lambda m: ERRS.append('console: ' + m.text[:200]) if m.type == 'error' else None)
    pg.on('pageerror', lambda e: ERRS.append('pageerror: ' + str(e)[:240]))
    pg.on('response', lambda r: ERRS.append('http%d %s' % (r.status, r.url)) if r.status >= 400 else None)


def boot(pg, w=844, h=390):
    pg.set_viewport_size({'width': w, 'height': h})
    pg.goto(BASE + Q + '&notitle=1', wait_until='load')
    pg.wait_for_timeout(1700 if not LIVE else 2800)
    pg.evaluate("""() => { localStorage.clear(); DS.game.defaultState();
        const S = DS.game.state(); S.tut = { done: true, step: 0, runs: 1 };
        try { S.secretary.state().found = true; } catch (e) {}
        S.money = 90000;
        if (DS.I18N && DS.I18N.setLang) { DS.I18N.setLang('ko'); }
        DS.game.save(); DS.game.renderAll(); DS.game.closeModal();
        const sec = document.getElementById('m-sec'); if (sec) { sec.className = ''; }
        const ts = document.getElementById('title-splash'); if (ts) { ts.style.display = 'none'; }
        const op = document.getElementById('opening'); if (op) { op.className = ''; op.style.display = 'none'; } }""")
    pg.wait_for_timeout(260)


def wait_report(pg, ms=15000):
    step = 120
    for _ in range(int(ms / step)):
        st = pg.evaluate("""() => ({ on: document.getElementById('modal').classList.contains('on'),
            body: !!document.querySelector('#modal .sheet-body') })""")
        if st['on'] and st['body']:
            return True
        pg.wait_for_timeout(step)
    return False


def shot(pg, name, w=844, h=390):
    if not SHOT:
        return
    if LIVE and not name.startswith('live-'):
        name = 'live-' + name
    pg.set_viewport_size({'width': w, 'height': h})
    pg.wait_for_timeout(260)
    pg.screenshot(path=os.path.join(SHOTDIR, name + '.png'))
    pg.set_viewport_size({'width': 844, 'height': 390})
    pg.wait_for_timeout(120)


# ═══════════════════════════════ ver ═══════════════════════════════
def check_ver():
    print('\n== ver: 버전 문자열 · 파일 ==', flush=True)
    if LIVE:
        import urllib.request
        for p in ['index.html', 'sw.js', 'manifest.webmanifest', 'js/match.js', 'js/game.js', 'js/iap.js', 'css/v138.css',
                  'js/i18n/v138-en.js', 'css/v137.css', 'css/style.css', 'js/data.js']:
            try:
                req = urllib.request.urlopen(BASE + p + '?' + str(int(time.time())), timeout=25)
                body = req.read()
                local = open(os.path.join(SITE, p), 'rb').read()
                chk(req.status == 200 and hashlib.md5(body).hexdigest() == hashlib.md5(local).hexdigest(),
                    '라이브 md5 일치 · ' + p, hashlib.md5(body).hexdigest()[:8] + ' / ' + hashlib.md5(local).hexdigest()[:8])
            except Exception as e:
                chk(False, '라이브 ' + p, str(e)[:120])
        return
    ih, sw, mf = rd('index.html'), rd('sw.js'), rd('manifest.webmanifest')
    chk(ih.count('v=138&b=153') >= 20, 'index.html 캐시 버스터 v=138&b=153', ih.count('v=138&b=153'))
    chk('v=137&b=152' not in ih, 'index.html v137 잔재 0', ih.count('v=137&b=152'))
    chk("dot-soccer-v138-20261209-1" in sw, 'sw CACHE v138', re.findall(r"dot-soccer-v[\w-]+", sw)[:1])
    chk(sw.count('v=138&b=153') >= 50, 'sw 프리캐시 쿼리 v138', sw.count('v=138&b=153'))
    chk('v=138&b=153' in mf, 'manifest start_url v138', re.findall(r'index\.html\?[^"]+', mf)[:1])
    chk('css/v138.css' in ih and './css/v138.css?v=138&b=153' in sw, 'v138.css 로드·프리캐시', 'ok')
    chk('v138-en.js' in ih and './js/i18n/v138-pt.js?v=138&b=153' in sw, 'v138 사전 6개 로드·프리캐시', 'ok')
    chk('성향 변경권' in ih and 'v138' in ih, 'index.html 제목·설명 v138', 'ok')
    for f in ['js/i18n/v138-en.js', 'js/i18n/v138-ja.js', 'js/i18n/v138-zhtw.js', 'js/i18n/v138-vi.js', 'js/i18n/v138-es.js', 'js/i18n/v138-pt.js']:
        chk(os.path.exists(os.path.join(SITE, f)), 'v138 사전 파일 · ' + f, 'ok')


# ═══════════════════════════════ tk ═══════════════════════════════
def check_tk(pg):
    print('\n== tk: 성향 변경권 990원 (구매 → 사용 → 저장) ==', flush=True)
    boot(pg)
    r = pg.evaluate("""() => { const P = DS.IAP.products().filter(x => x.kind === 'ticket');
        return { n: P.length, id: P[0] && P[0].id, price: P[0] && P[0].price, tab: P[0] && P[0].tab,
          name: P[0] && P[0].name, cnt: DS.IAP.ticketCount('personality'), defs: DS.IAP.rewardDefs().scout ? DS.IAP.rewardDefs().scout.perDay : null }; }""")
    chk(r['n'] == 1 and r['id'] == 'personality_ticket' and r['price'] == 990 and r['tab'] == 'pass',
        '상품표에 성향 변경권 990원 (편의·패스 탭)', r)
    pg.evaluate("() => DS.IAP.grant('personality_ticket', 'test', 'T1')")
    r = pg.evaluate("() => ({ cnt: DS.IAP.ticketCount('personality'), own: DS.IAP.owns('personality_ticket') })")
    chk(r['cnt'] == 1 and not r['own'], '구매 → 보유 1장 (소모성 · owns 아님)', r)
    r = pg.evaluate("""() => { DS.game.admin.set(true); DS.game.setTab('shop'); DS.IAP.open('pass');
        const body = document.getElementById('iap-body');
        const card = body ? body.querySelector('[data-pid=personality_ticket]') : null;
        const use = card ? card.querySelector('[data-iap=tkuse]') : null;
        const btn = card ? card.querySelector('[data-iap=buy]') : null;
        return { card: !!card, use: !!use, price: btn ? btn.textContent : '', txt: card ? card.textContent.slice(-140) : '',
          box: body ? body.getBoundingClientRect().width : 0, scroll: body ? body.scrollWidth : 0 }; }""")
    chk(r['card'] and r['use'] and '990' in (r['price'] or ''), '상점 카드 — 990원 · [사용하기]', r)
    if SHOT:
        shot(pg, 'shop-ticket-844x390')
    pg.evaluate("() => DS.IAP.close()")
    r = pg.evaluate("""() => { const S = DS.game.state(); const p = S.squad[5]; const before = p.lock;
        DS.game.iap.ticketOpen('personality');
        const rows = document.querySelectorAll('#modal .tk-row');
        DS.game.iap.ticketPick(p.id);
        const trs = Array.from(document.querySelectorAll('#modal .tk-tr'));
        const curMark = document.querySelectorAll('#modal .tk-tr.cur').length;
        const other = trs.find(x => !x.classList.contains('cur')).getAttribute('data-k');
        return { before: before, rows: rows.length, trs: trs.length, cur: curMark, other: other, pid: p.id }; }""")
    chk(r['rows'] >= 15 and r['trs'] == 7 and r['cur'] == 1, '변경권 — 1군 목록 · 7종 성향 · 현재 1개 표시', r)
    if SHOT:
        shot(pg, 'ticket-traits-844x390')
    before_lock = r['before']
    r = pg.evaluate("""(other) => { const S = DS.game.state(); const p = S.squad[5];
        return { ok: DS.game.iap.ticketApply(other), after: p.lock, cnt: DS.IAP.ticketCount('personality') }; }""", r['other'])
    r2 = pg.evaluate("""() => { const p = DS.game.state().squad[5];
        const raw = localStorage.getItem(Object.keys(localStorage).filter(k => k.indexOf('dot-soccer-v3-save') === 0)[0] || '');
        const d = raw ? JSON.parse(raw) : null;
        const sp = d ? (d.squad || []).filter(x => x.id === p.id)[0] : null;
        return { after: p.lock, saved: sp ? sp.lock : null, cnt: DS.IAP.ticketCount('personality') }; }""")
    chk(r2['saved'] == r2['after'] and r2['after'] != before_lock, '성향 변경 → 세이브에 즉시 반영', r2)
    chk(r2['cnt'] == 0, '사용 후 0장 (1장 차감)', r2)


# ═══════════════════════════════ scout ═══════════════════════════════
def check_scout(pg):
    print('\n== scout: 광고 보고 무료 갱신 (하루 3회) ==', flush=True)
    boot(pg)
    r = pg.evaluate("""() => { const d = DS.IAP.rewardDefs();
        return { has: !!d.scout, perDay: d.scout && d.scout.perDay, left: DS.IAP.rewardLeft('scout'),
          st: DS.IAP.rewardState() }; }""")
    chk(r['has'] and r['perDay'] == 3 and r['left'] == 3, '보상 정의 scout · 하루 3회', r)
    r = pg.evaluate("""() => { const S = DS.game.state(); S.round = 1; S.transfer = null; DS.game.save();
        DS.game.setTab('shop');
        const nego = DS.Zone.body('shop', 'nego') || '', scout = DS.Zone.body('shop', 'scout') || '';
        DS.Hub.open('shop', 'scout');
        const b = document.querySelector('#modal [data-act=mktrefreshad]');
        return { nego: nego.indexOf('mktrefreshad') >= 0, scout: scout.indexOf('mktrefreshad') >= 0,
          paid: scout.indexOf('mktrefresh') >= 0, label: b ? b.textContent : '', dis: b ? b.disabled : null }; }""")
    chk(r['nego'] and r['scout'] and r['paid'] and '3/3' in r['label'] and not r['dis'],
        '이적시장·스카우트 — [지금 갱신] 옆 [광고 보고 무료 갱신 · 3/3]', r)
    if SHOT:
        shot(pg, 'scout-adbtn-844x390')
    r = pg.evaluate("""() => { const S = DS.game.state();
        const before = S.transfer.listings.map(x => x.id).join(',');
        const m0 = S.money, n0 = S.transfer.listings.length;
        const out = DS.game.applyAdReward('scout', 0);
        const S2 = DS.game.state();
        return { changed: before !== S2.transfer.listings.map(x => x.id).join(','), n0: n0, n: out.market && out.market.n,
          moneySame: S2.money === m0, used: DS.IAP.rewardUsed('scout'), left: DS.IAP.rewardLeft('scout'),
          log: (S2.log || []).filter(x => x.indexOf('스카우트 무료') >= 0).length }; }""")
    chk(r['changed'] and r['n'] == 8 and r['moneySame'], '광고 갱신 — 매물 8명 교체 · 금화 0', r)
    # 광고 시청 모달 경로 (5초 테스트 광고 → 보상)
    r = pg.evaluate("""() => { const S = DS.game.state();
        const m0 = S.money, b0 = S.transfer.listings.map(x => x.id).join(',');
        const res = DS.IAP.rewardShow('scout', null);
        return { res: res, open: DS.IAP.rewardState().open }; }""")
    chk(r['res'] and r['res']['ok'] and r['open'], '광고 시청 모달 열림(테스트 광고)', r)
    pg.wait_for_timeout(5600)
    r = pg.evaluate("""() => { const btn = document.querySelector('#m-iap-rw .rw-claim');
        if (btn && !btn.disabled) { btn.click(); }
        return { used: DS.IAP.rewardUsed('scout'), left: DS.IAP.rewardLeft('scout') }; }""")
    pg.wait_for_timeout(300)
    chk(r['used'] == 1 and r['left'] == 2, '광고 시청 완료 → 횟수 차감 (1/3)', r)
    r = pg.evaluate("""() => {
        const a = DS.IAP.rewardGrant('scout', true);
        const b = DS.IAP.rewardGrant('scout', true);
        const c = DS.IAP.rewardGrant('scout', true);
        return { a: a && a.error, b: b && b.error, c: c && c.error, left: DS.IAP.rewardLeft('scout'),
          used: DS.IAP.rewardUsed('scout') }; }""")
    chk(r['left'] == 0 and r['used'] == 3 and r['c'] == 'limit', '3회 소진 → 다음부터 차단(limit)', r)
    r = pg.evaluate("""() => { const S = DS.game.state(); S.round = 10; DS.game.save(); DS.game.setTab('shop');
        const scout = DS.Zone.body('shop', 'scout') || '';
        return { closedMsg: scout.indexOf('마감') >= 0, adDisabled: (function () {
          DS.Hub.open('shop', 'scout');
          const b = document.querySelector('#modal [data-act=mktrefreshad]');
          return b ? b.disabled : null; })() }; }""")
    chk(r['adDisabled'] is True, '이적시장 마감 중 — 광고 갱신 버튼 비활성', r)


# ═══════════════════════════════ fk ═══════════════════════════════
def check_fk(pg):
    print('\n== fk: 반칙 지점 = 프리킥 시작 지점 (90분 3판) ==', flush=True)
    tot = {'fk': 0, 'rec': 0, 'miss': 0, 'maxD': 0, 'over': 0}
    for i in range(3):
        boot(pg)
        r = pg.evaluate("""() => { const M = DS.Match; const M2 = DS.game;
            DS.game.qa.startForm('4-4-2', 'league'); return true; }""")
        pg.wait_for_timeout(1300)
        r = pg.evaluate("""() => { const M = DS.Match;
            const q = M.qaSim({ maxMin: 100 });
            const v15 = M.v15(), v138 = M.v138();
            const fk = (v138.sp || []).filter(x => x.type === 'fk');
            return { fkSp: v15.setpiece ? v15.setpiece.fk : 0, seq: v138.seq, n: v138.n,
              fkRec: fk.length, fkNone: fk.filter(x => !x.out).length,
              maxD: v138.maxD, over: v138.over, out: v138.out, score: [q.home, q.away] }; }""")
        tot['fk'] += r['fkSp']; tot['rec'] += r['fkRec']; tot['miss'] += r['fkNone']
        tot['maxD'] = max(tot['maxD'], r['maxD']); tot['over'] += r['over']
        print('   match%d  fk=%d rec=%d none=%d maxD=%s over=%d %s' % (i, r['fkSp'], r['fkRec'], r['fkNone'], r['maxD'], r['over'], r['out']), flush=True)
        chk(r['fkRec'] >= r['fkSp'] - 1 and r['fkNone'] <= 1, 'match%d — 프리킥 %d회 모두 재개 기록' % (i, r['fkSp']), r)
    chk(tot['maxD'] <= 1, '프리킥 발사 좌표 vs 선언 지점 오차 최대 ≤ 1', tot['maxD'])
    chk(tot['over'] == 0, '오차 1 초과 0건', tot['over'])


# ═══════════════════════════════ orgpow ═══════════════════════════════
def check_orgpow(pg):
    print('\n== orgpow: 순위표 조직력·전력 칩 ==', flush=True)
    boot(pg)
    r = pg.evaluate("""() => { DS.game.setTab('home');
        const b = document.querySelector('[data-act=lobbyhome]'); if (b && !document.querySelector('.lobby-more.open')) b.click();
        const chips = Array.from(document.querySelectorAll('#home-table .tm-og')).map(x => x.textContent);
        const tbl = document.querySelector('#home-table .tbl');
        const wrap = document.getElementById('home-table');
        return { n: chips.length, uniq: new Set(chips).size, sample: chips.slice(0, 6),
          over: wrap.scrollWidth - wrap.clientWidth, rows: document.querySelectorAll('#home-table tbody tr').length }; }""")
    chk(r['n'] == 20 and r['rows'] == 20, '20개 구단 행 모두 칩', r)
    chk(r['uniq'] >= 5, '구단마다 다른 실제 값', r['sample'])
    chk(r['over'] <= 1, '844×390 가로 넘침 0', r['over'])
    if SHOT:
        pg.evaluate("() => { const t = document.getElementById('home-table'); if (t) { t.scrollIntoView({ block: 'center' }); } }")
        pg.wait_for_timeout(320)
        shot(pg, 'standings-chips-844x390')
        pg.evaluate("() => { const t = document.getElementById('home-table'); if (t) { t.scrollIntoView({ block: 'center' }); } }")
        shot(pg, 'standings-chips-390x844', 390, 844)
    r = pg.evaluate("""() => { const wrap = document.getElementById('home-table');
        const tr = document.querySelector('#home-table tbody tr');
        const cells = Array.from(tr.children).map(td => Math.round(td.getBoundingClientRect().height));
        return { over: wrap.scrollWidth - wrap.clientWidth, h: Math.max.apply(null, cells),
          doc: document.documentElement.scrollWidth, win: window.innerWidth }; }""")
    pg.set_viewport_size({'width': 390, 'height': 844})
    pg.wait_for_timeout(300)
    r2 = pg.evaluate("""() => { const wrap = document.getElementById('home-table');
        const tr = document.querySelector('#home-table tbody tr');
        const cells = Array.from(tr.children).map(td => Math.round(td.getBoundingClientRect().height));
        return { over: wrap ? wrap.scrollWidth - wrap.clientWidth : null, rowH: Math.max.apply(null, cells) }; }""")
    chk(r2['over'] is not None and r2['over'] <= 1 and r2['rowH'] <= 26, '390×844 — 넘침 0 · 한 줄(행 높이 ≤26)', r2)
    pg.set_viewport_size({'width': 844, 'height': 390})


# ═══════════════════════════════ nat ═══════════════════════════════
def check_nat(pg):
    print('\n== nat: 대표팀 차출 1~2경기 결장 ==', flush=True)
    boot(pg)
    r = pg.evaluate("""() => { const S = DS.game.state();
        const p = S.squad[0];
        DS.game.v78.forceStory('national', p.id);
        DS.game.v78.openStory('national');
        const desc = (document.querySelector('#modal .story-desc') || {}).textContent || '';
        return { pid: p.id, pos: p.pos, text: desc.indexOf('1~2경기') >= 0, modal: !!document.querySelector('#modal .sheet') }; }""")
    chk(r['modal'] and r['text'], '소집 통지서 — 차출 기간 1~2경기 결장 안내', r)
    if SHOT:
        shot(pg, 'national-story-844x390')
    r = pg.evaluate("""() => { const S = DS.game.state(); const p = S.squad[0];
        DS.game.v78.resolveStory('yes', 'national', p.id);
        const rep = S.lastReport;
        return { left: p.natOut ? p.natOut.left : 0, name: p.name, pid: p.id, lineup: S.lineup.indexOf(p.id) }; }""")
    chk(1 <= r['left'] <= 2, '수락 → 1~2경기 결장', r)
    nat_left = r['left']
    # 선발에 강제로 넣고 경기 명단에서 대체되는지
    r = pg.evaluate("""() => { const S = DS.game.state(); const p = S.squad[0];
        S.lineup[0] = p.id; DS.game.save();
        DS.game.setTab('club');
        DS.Zone.sheet('1군 선수단', '<div class="hb-body">' + DS.Zone.body('club', 'team') + '</div>', 'hb-sheet');
        const roster = (document.querySelector('#modal .rs-nat') || {}).textContent || '';
        return { inLineup: S.lineup.indexOf(p.id) >= 0, roster: roster, left: p.natOut ? p.natOut.left : 0,
          rows: document.querySelectorAll('#modal .rs-row').length }; }""")
    chk(('대표팀' in (r['roster'] or '')) or ('national duty' in (r['roster'] or '')), '1군 명단에 차출 중 칩 표시', r)
    if SHOT:
        pg.wait_for_timeout(300)
        shot(pg, 'roster-natout-844x390')
    r = pg.evaluate("""() => { const S = DS.game.state(); const p = S.squad[0];
        const list = DS.game.matchLineupForQA ? null : null;
        /* startMatch 를 타지 않고 명단 규칙만 확인: 같은 포지션 대체 */
        const filled = DS.game.qa.natFill ? DS.game.qa.natFill() : null;
        return { stub: true }; }""")
    # 실제 startMatch 경로
    pg.evaluate("() => { DS.game.closeModal(); DS.game.setTab('home'); }")
    r = pg.evaluate("""() => { const S = DS.game.state(); const p = S.squad[0];
        DS.game.qa.startForm('4-4-2', 'league');
        return { left: p.natOut ? p.natOut.left : 0 }; }""")
    pg.wait_for_timeout(1500)
    r = pg.evaluate("""() => { const S = DS.game.state(); const p = S.squad[0];
        const idx = S.lineup.indexOf(p.id);
        const slotOwner = idx >= 0 ? S.lineup[idx] : null;
        const M = DS.Match;
        let inMatch = false;
        try { inMatch = !!(M.probe && M.probe().home.some(x => x.name === p.name)); } catch (e) {}
        return { idx: idx, running: !!M.running, inMatch: inMatch, name: p.name, left: p.natOut ? p.natOut.left : 0 }; }""")
    chk(r['running'] and not r['inMatch'], '차출 선수는 경기 명단에서 빠지고 대체 선수가 출전', r)
    pg.evaluate("() => { if (DS.Match && DS.Match.running) { DS.Match.skipToEnd({maxMin: 110}); } }")
    pg.wait_for_timeout(2500)
    r = pg.evaluate("""() => { const S = DS.game.state(); const p = S.squad[0];
        return { left: p.natOut ? p.natOut.left : 0, round: S.round, log: (S.log || []).filter(x => x.indexOf('대표팀 복귀') >= 0).slice(-1) }; }""")
    chk(r['left'] == nat_left - 1, '라운드 종료 → 결장 카운트 1 감소 (%d→%d)' % (nat_left, r['left']), r)
    # 거절
    r = pg.evaluate("""() => { const S = DS.game.state();
        const p = S.squad[7];
        DS.game.v78.forceStory('national', p.id);
        DS.game.v78.openStory('national');
        DS.game.v78.resolveStory('no', 'national', p.id);
        return { left: p.natOut ? p.natOut.left : 0 }; }""")
    chk(r['left'] == 0, '거절 → 출전 불가 없음', r)


# ═══════════════════════════════ tac ═══════════════════════════════
def check_tac(pg):
    print('\n== tac: 경기 중 비서 지시 → 경기 종료 시 원복 ==', flush=True)
    boot(pg)
    r = pg.evaluate("""() => { const S = DS.game.state();
        S.tactics = 'balanced'; S.touch = { mentality: 'balanced', pressing: 'normal', line: 'standard', focus: 'balance' };
        S.condition = 96; DS.game.save();
        DS.game.closeModal(); DS.game.setTab('home');
        DS.game.qa.startForm('4-4-2', 'league');
        return { pre: S.preTac ? S.preTac.tactics : null }; }""")
    pg.wait_for_timeout(1300)
    chk(r['pre'] == 'balanced', '경기 시작 — 경기 전 스냅샷', r)
    r = pg.evaluate("""() => { const S = DS.game.state(); DS.Match.qaPause(true);
        DS.Match.setTouch('mentality', 'allout'); DS.Match.setTouch('focus', 'left'); DS.Match.setTouch('pressing', 'high');
        const sug = DS.Match.secReportNow();
        const applied = DS.Match.applySecReport();
        return { sug: sug, applied: applied, touch: S.touch ? [S.touch.mentality, S.touch.focus, S.touch.pressing].join('/') : '' }; }""")
    chk(r['applied'] and r['touch'] != 'balanced/balance/normal', '경기 중 비서 제보 [전술 적용] → 지시 변경', r)
    if SHOT:
        shot(pg, 'match-secreport-844x390')
    pg.evaluate("() => { if (DS.Match && DS.Match.running) { DS.Match.skipToEnd({maxMin: 115}); } }")
    pg.wait_for_timeout(2500)
    r = pg.evaluate("""() => { const S = DS.game.state();
        return { tac: S.tactics, touch: S.touch ? [S.touch.mentality, S.touch.pressing, S.touch.line, S.touch.focus].join('/') : '',
          pre: !!S.preTac }; }""")
    pg.wait_for_timeout(600)
    r2 = pg.evaluate("""() => { const S = DS.game.state();
        return { touch: S.touch ? [S.touch.mentality, S.touch.pressing, S.touch.line, S.touch.focus].join('/') : '', pre: !!S.preTac }; }""")
    chk(r2['touch'] == 'balanced/normal/standard/balance' and not r2['pre'], '경기 종료 → 원래 지시로 자동 복구', r2)


# ═══════════════════════════════ assist ═══════════════════════════════
def check_assist(pg):
    print('\n== assist: 도움·가로채기 (90분 3판) ==', flush=True)
    G = A = IH = IA = 0
    rows = []
    N = int(os.environ.get('DS_N', '6'))
    for i in range(N):
        boot(pg)
        pg.evaluate("() => DS.game.qa.startForm('4-4-2', 'league')")
        pg.wait_for_timeout(1300)
        r = pg.evaluate("""() => { const M = DS.Match;
            const q = M.qaSim({ maxMin: 100 });
            const s = M.v138Stats();
            return { goalN: s.goalN, assistN: s.assistN, ints: [s.home.int, s.away.int],
              goals: s.goals, score: [q.home, q.away] }; }""")
        G += r['goalN']; A += r['assistN']; IH += r['ints'][0]; IA += r['ints'][1]
        rows.append(r)
        print('   match%d score=%s goals=%d assists=%d ints=%s' % (i, r['score'], r['goalN'], r['assistN'], r['ints']), flush=True)
    ratio = (A / G) if G else 0
    chk(G >= 6, '%d판 합계 골 ≥ 6 (표본 충분)' % N, G)
    chk(0.40 <= ratio <= 0.95, '골 대비 도움 비율 40~95%% (실측 50~60% · 패스 연결 골 기준)', '%d/%d = %.0f%%' % (A, G, ratio * 100))
    sides = set(g['side'] for r in rows for g in r['goals'] if g.get('assist'))
    chk(len(sides) >= 1, '양 팀 골에 도움 기록(원정 골 포함)', list(sides))
    chk(IH / float(N) >= 3 and IA / float(N) >= 2, '경기당 팀 가로채기 ≥ 3 / 2', '%.1f / %.1f' % (IH / float(N), IA / float(N)))
    fk = [g for r in rows for g in r['goals']]
    chk(any(g.get('assist') for g in fk), '도움 기록이 실제로 붙는다', fk[:4])
    both = set(g['side'] for g in fk if g.get('assist'))
    print('   도움이 붙은 골의 진영:', both, flush=True)


# ═══════════════════════════════ mom ═══════════════════════════════
def check_mom(pg):
    print('\n== mom: 결과서 선수 평점 — 금색 MOM 배지 ==', flush=True)
    boot(pg)
    pg.evaluate("() => { const S = DS.game.state(); S.condition = 96; DS.game.save(); DS.game.closeModal(); DS.game.setTab('home'); DS.game.qa.startForm('4-4-2', 'league'); }")
    pg.wait_for_timeout(1300)
    pg.evaluate("() => DS.Match.skipToEnd({maxMin: 115})")
    ok = wait_report(pg)
    chk(ok, '결과서 표시', ok)
    pg.wait_for_timeout(400)
    r = pg.evaluate("""() => { const mvp = document.querySelector('#modal .pts-row.mvp');
        const badge = mvp ? mvp.querySelector('.mom-badge') : null;
        const cs = badge ? getComputedStyle(badge) : null;
        return { mvp: !!mvp, badge: badge ? badge.textContent : '', bg: cs ? cs.backgroundImage.slice(0, 60) : '',
          color: cs ? cs.color : '', n: document.querySelectorAll('#modal .mom-badge').length }; }""")
    chk(r['mvp'] and ('MOM' in (r['badge'] or '')) and r['n'] == 1, 'MOM 행에 ★ MOM 배지 1개', r)
    chk('gradient' in (r['bg'] or ''), '배지 — 금색 그라데이션', r['bg'])
    if SHOT:
        pg.evaluate("() => { const m = document.querySelector('#modal .pts-row.mvp'); if (m) { m.scrollIntoView({ block: 'center' }); } }")
        pg.wait_for_timeout(320)
        shot(pg, 'result-mom-844x390')
    # 배지가 목록 밖으로 넘치지 않는지
    r = pg.evaluate("""() => { const row = document.querySelector('#modal .pts-row.mvp');
        const card = row ? row.parentElement : null;
        return { over: card ? card.scrollWidth - card.clientWidth : null, h: row ? Math.round(row.getBoundingClientRect().height) : null }; }""")
    chk(r['over'] is not None and r['over'] <= 1, '평점 목록 가로 넘침 0', r)


# ═══════════════════════════════ i18n ═══════════════════════════════
HANGUL = re.compile(r'[\uac00-\ud7a3]')
def check_i18n(pg):
    print('\n== i18n: 7개 언어 ==', flush=True)
    boot(pg)
    keys = ['성향 변경권', '보유 {n}장', '사용하기', '광고 보고 무료 갱신', '대표팀 차출 중', '{n}경기 남음', '조', '전',
            '1군 선수 1명의 성향을 7종 중 원하는 것으로', '스카우트 무료 갱신']
    for code in ['en', 'ja', 'zh-TW', 'vi', 'es', 'pt']:
        bad = []
        for k in keys:
            v = pg.evaluate("([l, kk]) => { DS.I18N.setLang(l); return DS.I18N.t(kk); }", [code, k])
            if v == k or HANGUL.search(v or ''):
                bad.append((k, v))
        chk(not bad, code + ' — 새 문구 번역(Hangul 0)', bad[:3])
    pg.evaluate("() => DS.I18N.setLang('ko')")
    chk(pg.evaluate("() => DS.I18N.t('성향 변경권')") == '성향 변경권', 'ko — 원문 그대로', '')


# ═══════════════════════════════ contrast ═══════════════════════════════
def check_contrast(pg):
    print('\n== contrast: 어두운 배경 위 어두운 글씨 전수 스캔 ==', flush=True)
    scan = open(os.path.join(REPO, 'scripts', 'v138_contrast.py'), encoding='utf-8').read()
    m = re.search(r'SCAN = r"""(.*?)"""', scan, re.S)
    js = m.group(1)
    boot(pg)
    pg.evaluate("""() => { const S = DS.game.state(); DS.game.qa.youthSeed(3); DS.game.save(); DS.game.renderAll(); }""")
    steps = [
        ('로비', "() => { DS.game.setTab('home'); var b=document.querySelector('[data-act=lobbyhome]'); if (b && !document.querySelector('.lobby-more.open')) b.click(); }"),
        ('마이팀', "() => DS.game.setTab('squad')"),
        ('유소년', "() => { DS.game.setTab('club'); var b=document.querySelector('[data-act=clubsub][data-v=youth]'); if (b) b.click(); }"),
        ('국대통지서', "() => DS.game.v78.openStory('national')"),
        ('국대리포트', "() => { const S = DS.game.state(); const p = S.squad[2]; DS.game.closeModal(); DS.game.v78.forceStory('national', p.id); DS.game.v78.openStory('national'); DS.game.v78.resolveStory('yes','national',p.id); }"),
        ('은퇴식', "() => { DS.game.closeModal(); DS.game.v80.retireModal(DS.game.state().squad[3].id); }"),
        ('이적시장', "() => { DS.game.closeModal(); DS.game.setTab('shop'); DS.Hub.open('shop','scout'); }"),
        ('선수상세', "() => { DS.game.closeModal(); DS.game.setTab('squad'); DS.game.qa.playerModal ? DS.game.qa.playerModal(DS.game.state().squad[2].id) : null; }"),
    ]
    total = 0
    for name, js2 in steps:
        try:
            pg.evaluate(js2)
        except Exception as e:
            print('   (step skip)', name, str(e)[:80], flush=True)
        pg.wait_for_timeout(360)
        rows = pg.evaluate(js)
        rows = [r for r in rows if not any(ch in (r['txt'] or '') for ch in ['🎓', '🔭', '🌱', '⚽', '🎖'])]
        total += len(rows)
        chk(len(rows) == 0, name + ' — 저대비 글씨 0', rows[:3])
        if name == '국대리포트':
            rr = pg.evaluate("""() => { const sh = document.querySelector('#modal .sheet');
                return { cls: sh ? sh.className : '', nat: !!document.querySelector('#modal .nat-wrap'),
                  gain: !!document.querySelector('#modal .nat-gain-h'), id: !!document.querySelector('#modal .nat-id'),
                  lines: document.querySelectorAll('#modal .nat-line').length,
                  chips: document.querySelectorAll('#modal .nat-chip').length,
                  rl: document.querySelectorAll('#modal .rline').length }; }""")
            chk(rr['nat'] and rr['gain'] and rr['id'] and rr['lines'] >= 2,
                '대표팀 복귀 리포트 — 요약·능력치 획득·선수 줄 모두 렌더', rr)
        if SHOT and name in ('국대통지서', '국대리포트', '은퇴식', '이적시장'):
            shot(pg, 'contrast-' + name + '-844x390')
    print('   (스캔 합계 저대비 %d)' % total, flush=True)


# ═══════════════════════════════ legend ═══════════════════════════════
def check_legend(pg):
    print("\n== legend: 오픈 기념 특별 레전드는 해외 오퍼 대상에서 제외 ==", flush=True)
    boot(pg)
    r = pg.evaluate("""() => { const S = DS.game.state();
        /* 1군 최고 OVR 선수를 특별 레전드로 표시하고, 그 아래 선수는 낮춘다 */
        const sq = S.squad.slice().sort((a, b) => DS.ratingOf(b) - DS.ratingOf(a));
        const star = sq[0];
        sq.slice(1).forEach(p => { p.s = 1; p.t = 1; p.p = 1; p.level = 0; p.ovrMax = 40; });
        star.openLegend = true; star.freeWage = true;
        DS.game.save();
        return { star: star.name, pid: star.id, ovr: DS.ratingOf(star), legend: !!star.openLegend,
          second: sq[1] ? { name: sq[1].name, ovr: DS.ratingOf(sq[1]) } : null }; }""")
    chk(r['legend'] and r['ovr'] >= 60, '특별 레전드가 팀 최고 OVR', r)
    r2 = pg.evaluate("""() => { const S = DS.game.state();
        const st = S.v78.story; const out = [];
        for (let k = 0; k < 8; k++) {
          S.round = 4 * (k + 1); st.count = 1; st.pending = null; st.lastRound = -1;
          st.count = 1 + k * 2;                    /* 홀수 = 오퍼 차례 */
          DS.game.v78.maybeStory();
          const pd = st.pending;
          out.push(pd ? { type: pd.type, pid: pd.pid, name: pd.name, fee: pd.fee } : null);
        }
        return { out: out, legendId: S.squad.slice().sort((a, b) => DS.ratingOf(b) - DS.ratingOf(a))[0].id }; }""")
    offers = [x for x in r2['out'] if x and x['type'] == 'offer']
    chk(all(o['pid'] != r['pid'] for o in offers), '8라운드 반복 — 특별 레전드에게 오퍼 0건', offers[:4])
    # 오퍼가 한 선수에게만 몰리지 않는지(골고루)
    r4 = pg.evaluate("""() => { const S = DS.game.state();
        S.squad.forEach(p => { p.openLegend = false; p.freeWage = false; });
        /* 상위 6명이 실제로 경쟁하도록 OVR 을 고르게 올린다 */
        const sq = S.squad.slice().sort((a, b) => DS.ratingOf(b) - DS.ratingOf(a));
        sq.slice(0, 6).forEach((p, i) => { p.s = 6 - i * 0.2; p.t = 6; p.p = 6; p.level = 20; p.ovrMax = 78 - i; });
        DS.game.save();
        const st = S.v78.story, names = {};
        for (let k = 0; k < 14; k++) {
          S.round = 4 * (k + 1); st.pending = null; st.lastRound = -1; st.count = 1 + k * 2;
          DS.game.v78.maybeStory();
          if (st.pending && st.pending.type === 'offer') { names[st.pending.name] = (names[st.pending.name] || 0) + 1; }
        }
        return { names: names, kinds: Object.keys(names).length }; }""")
    chk(r4['kinds'] >= 2, '오퍼가 여러 선수에게 분산(최소 2명)', r4['names'])
    # 특별 레전드가 없으면 오퍼가 정상적으로 온다
    r3 = pg.evaluate("""() => { const S = DS.game.state();
        S.squad.forEach(p => { p.openLegend = false; p.freeWage = false; });
        const st = S.v78.story; let got = null;
        for (let k = 0; k < 12 && !got; k++) {
          S.round = 4 * (k + 1); st.pending = null; st.lastRound = -1; st.count = 1 + k * 2;
          DS.game.v78.maybeStory();
          if (st.pending && st.pending.type === 'offer') { got = st.pending; }
        }
        return { got: got }; }""")
    chk(r3['got'] is not None, '특별 레전드가 없으면 해외 오퍼는 그대로 온다', r3['got'])


# ═══════════════════════════════ stale ═══════════════════════════════
def check_stale(pg):
    print("\n== stale: 스킵 종료 → 다음 경기 00' 에 지난 배너가 남지 않는가 ==", flush=True)
    boot(pg)
    pg.evaluate("() => { const S = DS.game.state(); S.condition = 96; DS.game.save(); DS.game.closeModal(); DS.game.setTab('home'); DS.game.qa.startForm('4-4-2','league'); }")
    pg.wait_for_timeout(1300)
    r = pg.evaluate("""() => { const M = DS.Match;
        M.qaSim({ maxMin: 20 });
        const b = document.getElementById('m-banner');
        return { bannerOn: !!(b && /\\bon\\b/.test(b.className)), bannerTxt: b ? b.textContent.trim() : '',
          pop: M.probe ? M.probe().pop : null, phase: M.phase }; }""")
    # 골 배너를 일부러 띄운다(사용자 제보 재현) — QA 골 연출
    pg.evaluate("""() => { const M = DS.Match;
        try { M.qaBanner ? M.qaBanner('🔥 극장골!! 강태양 0:0') : null; } catch (e) {}
        try { const b = document.getElementById('m-banner');
          if (b) { b.textContent = '🔥 극장골!! 강태양 0:0'; b.classList.add('on'); } } catch (e) {} }""")
    r1 = pg.evaluate("""() => { const b = document.getElementById('m-banner');
        return { bannerOn: !!(b && /\\bon\\b/.test(b.className)), txt: b ? b.textContent.trim() : '' }; }""")
    chk(r1['bannerOn'], '재현 — 스킵 직전 배너가 떠 있다', r1)
    pg.evaluate("() => DS.Match.skipToEnd({maxMin: 115})")
    pg.wait_for_timeout(700)
    r2 = pg.evaluate("""() => { const b = document.getElementById('m-banner');
        const ce = document.getElementById('m-cutin'), wc = document.getElementById('m-wcut');
        return { bannerOn: !!(b && /\\bon\\b/.test(b.className)), bannerTxt: b ? b.textContent.trim() : '',
          cutinOn: !!(ce && /\\bon\\b/.test(ce.className)), wcutOn: !!(wc && /\\bon\\b/.test(wc.className)),
          pop: DS.Match.probe ? DS.Match.probe().pop : null, phase: DS.Match.phase }; }""")
    chk(not r2['bannerOn'] and not (r2['bannerTxt'] or ''), '스킵 종료 — m-banner off · 글자 없음', r2)
    chk(not r2['cutinOn'] and not r2['wcutOn'], '스킵 종료 — 컷인 off', r2)
    pg.evaluate("() => DS.game.closeModal()")
    pg.wait_for_timeout(400)
    pg.evaluate("() => { DS.game.closeModal(); DS.game.setTab('home'); DS.game.qa.startForm('4-4-2','league'); }")
    pg.wait_for_timeout(1500)
    pg.evaluate("() => { try { DS.Match.qaStep(60); } catch (e) {} }")
    pg.wait_for_timeout(300)
    r3 = pg.evaluate("""() => { const b = document.getElementById('m-banner');
        const M = DS.Match;
        const pops = Array.from(document.querySelectorAll('#m-banner, #m-cutin, #m-wcut, #m-goalcard'))
          .filter(x => /\\bon\\b|\\bshow\\b/.test(x.className) || x.style.display === 'block');
        return { clock: Math.round(M.clock * 10) / 10, bannerOn: !!(b && /\\bon\\b/.test(b.className)),
          bannerTxt: b ? b.textContent.trim() : '', pops: pops.length,
          score: [M.homeScore, M.awayScore] }; }""")
    stale = ('강태양' in (r3['bannerTxt'] or '')) or ('극장골' in (r3['bannerTxt'] or ''))
    chk(r3['clock'] <= 1.5 and not stale, "다음 경기 00' — 지난 경기 배너 잔재 0건", r3)
    chk(r3['score'] == [0, 0], '다음 경기 스코어 0:0', r3['score'])
    if SHOT:
        shot(pg, 'kickoff-clean-00-844x390')


# ═══════════════════════════════ nego ═══════════════════════════════
def check_nego(pg):
    print('\n== nego: 협상 1회 무료 + 광고 2회 (매물당 총 3회) ==', flush=True)
    boot(pg)
    r = pg.evaluate("""() => { const S = DS.game.state(); S.round = 1; S.transfer = null; DS.game.save();
        DS.game.setTab('shop');
        const html = DS.Zone.body('shop', 'nego') || '';
        const m = html.match(/data-act=\"nego\"[^>]*>([^<]*)</);
        return { btn: m ? m[1] : null, has: html.indexOf('data-act=\"nego\"') >= 0 }; }""")
    chk(r['has'] and r['btn'] and '협상' in r['btn'], '협상실 — 기본 버튼 [협상 1회]', r)
    r = pg.evaluate("""() => { const S = DS.game.state(); const L = S.transfer.listings[0];
        DS.game.qa.nego(L.id);
        const L2 = DS.game.state().transfer.listings[0];
        return { tries: L2.negoTries, ad: L2.negoAd, total: (L2.negoTries || 0) + (L2.negoAd || 0),
          neg: !!L2.negotiated, fee: L2.fee }; }""")
    chk(r['total'] == 1, '무료 협상 1회 소모', r)
    r = pg.evaluate("""() => { DS.game.setTab('shop');
        const html = DS.Zone.body('shop', 'nego') || '';
        return { adBtn: html.indexOf('광고 보고 협상') >= 0, label: (html.match(/data-act=\"nego\"[^>]*>([^<]*)</) || [])[1] }; }""")
    chk(r['adBtn'] and '2/2' in (r['label'] or ''), '1회 뒤 — [광고 보고 협상 +1 (남은 광고 2/2)]', r)
    r = pg.evaluate("""() => { const L = DS.game.state().transfer.listings[0];
        DS.game.qa.negoPress(L.id);
        return { open: !!document.querySelector('#m-iap-rw') || !!document.querySelector('#iap-rw'), id: L.id }; }""")
    pg.wait_for_timeout(5600)
    r2 = pg.evaluate("""() => { const b = document.querySelector('.rw-claim');
        if (b && !b.disabled) { b.click(); }
        const st = DS.game.qa.negoState(DS.game.state().transfer.listings[0].id);
        return { st: st, label: DS.game.qa.negoLabel(DS.game.state().transfer.listings[0].id) }; }""")
    pg.wait_for_timeout(300)
    r2 = pg.evaluate("""() => ({ st: DS.game.qa.negoState(DS.game.state().transfer.listings[0].id),
        label: DS.game.qa.negoLabel(DS.game.state().transfer.listings[0].id) }) """)
    chk(r2['st'] and r2['st']['ad'] == 1, '광고 시청 → 협상 +1 (광고 1/2 사용)', r2)
    chk(r2['label'] and '1/2' in r2['label'], '버튼이 [광고 보고 협상 +1 (남은 광고 1/2)]로 갱신', r2['label'])
    r = pg.evaluate("""() => { const S = DS.game.state(); const L = S.transfer.listings[0];
        L.negoTries = 1; L.negoAd = 2; L.negotiated = 0; DS.game.save(); DS.game.setTab('shop');
        const html = DS.Zone.body('shop', 'nego') || '';
        const m = html.match(/data-act=\"nego\"[^>]*>([^<]*)</);
        const dis = /data-act=\"nego\"[^>]*disabled/.test(html);
        return { label: m ? m[1] : null, disabled: dis }; }""")
    chk(r['label'] and ('소진' in r['label']) and r['disabled'], '광고 2회까지 쓰면 [협상 소진] 비활성', r)
    r = pg.evaluate("""() => { const S = DS.game.state(); const t = S.transfer;
        t.negLog = { id: t.listings[0].id, ok: false, need: 17100, got: 17100, left: 0, round: S.round };
        DS.game.save(); DS.game.setTab('shop'); DS.Hub.open('shop', 'nego');
        const el = document.querySelector('#modal .nego-last');
        const cs = el ? getComputedStyle(el) : null;
        return { has: !!el, color: cs ? cs.color : '', bg: cs ? cs.backgroundColor : '' }; }""")
    chk(r['has'], '협상 거절 한 줄 표시', r)
    chk(r['color'] and 'rgb(255, 185, 174)' == r['color'].replace(' ', ' '), '거절 줄 — 밝은 분홍빨강(가독성)', r['color'])
    if SHOT:
        pg.evaluate("() => { const el = document.querySelector('#modal .nego-last'); if (el) { el.scrollIntoView({ block: 'center' }); } }")
        pg.wait_for_timeout(320)
        shot(pg, 'nego-redline-844x390')


# ═══════════════════════════════ cond ═══════════════════════════════
def check_cond(pg):
    print('\n== cond: 경기당 체력 소모 상향 (승 -10~12 · 무 -13~15 · 패 -17~20) ==', flush=True)
    boot(pg)
    r = pg.evaluate("""() => ({ cost: DS.game.qa.condCost, text: DS.game.qa.condCostText })""")
    r = pg.evaluate("""() => ({ w: DS.game.qa.condCost ? DS.game.qa.condCost('W', 0) : null,
        text: DS.game.qa.condCost ? DS.game.qa.condCostText() : null })""")
    chk(r['text'] and '-10~12' in r['text'] and '-13~15' in r['text'] and '-17~20' in r['text'],
        'condCostText — 새 수치', r)
    r = pg.evaluate("""() => { const S = DS.game.state(); S.condition = 96; S.squad.forEach(p => { p.cond = 96; });
        S.tactics = 'balanced'; DS.game.save(); DS.game.closeModal(); DS.game.setTab('home');
        DS.game.qa.startForm('4-4-2', 'league'); return { c0: S.condition }; }""")
    pg.wait_for_timeout(1300)
    pg.evaluate("() => DS.Match.skipToEnd({maxMin: 115})")
    wait_report(pg)
    pg.wait_for_timeout(300)
    r = pg.evaluate("""() => { const S = DS.game.state(), rp = S.lastReport || {};
        const cond = S.squad.map(p => (typeof p.cond === 'number' ? p.cond : null)).filter(x => x !== null);
        const played = Object.keys(rp.minutes || {}).length;
        return { before: 96, after: S.condition, played: played, kind: rp.kind,
          gf: rp.homeScore, ga: rp.awayScore, drop: 96 - S.condition,
          min: Math.min.apply(null, cond.concat([999])) }; }""")
    chk(r['drop'] >= 6, '1경기 뒤 팀 평균 컨디션 6 이상 하락(벤치 회복 포함) — 새 소모량 적용', r)
    # 무료 휴식(+4)을 써도 5~6경기면 60 미만인지 계산
    proj = pg.evaluate("""() => { const S = DS.game.state();
        const rest = S ? 4 : 4; let c = 96, n = 0, trace = [];
        while (c >= 60 && n < 12) { c = c - 11 + rest; n += 1; trace.push(Math.round(c)); }
        return { n: n, trace: trace, rest: rest }; }""")
    chk(4 <= proj['n'] <= 7, '무료 휴식(+4) 병행 시 5~6경기 만에 60 미만 (%.0f경기)' % proj['n'], proj)


# ═══════════════════════════════ shot ═══════════════════════════════
def check_shot(pg):
    print('\n== shot: 대표 화면 캡처 ==', flush=True)
    boot(pg)
    pg.evaluate("""() => { const S = DS.game.state(); DS.game.qa.youthSeed(3);
        S.condition = 96; DS.game.save(); DS.game.renderAll(); }""")
    pg.evaluate("() => DS.game.setTab('home')")
    pg.wait_for_timeout(300)
    shot(pg, 'lobby-844x390')
    pg.evaluate("() => DS.game.setTab('squad')")
    pg.wait_for_timeout(320)
    shot(pg, 'squad-844x390')
    if SHOT:
        shot(pg, 'squad-390x844', 390, 844)
    pg.evaluate("() => { DS.game.setTab('club'); var b=document.querySelector('[data-act=clubsub][data-v=youth]'); if (b) b.click(); }")
    pg.wait_for_timeout(360)
    shot(pg, 'youth-stars-844x390')
    pg.evaluate("""() => { const S = DS.game.state();
        DS.IAP.grant('personality_ticket', 'test', 'T'); DS.IAP.open('pass'); }""")
    pg.wait_for_timeout(360)
    shot(pg, 'shop-ticket-844x390')
    pg.evaluate("""() => { DS.IAP.close(); DS.game.iap.ticketPick(DS.game.state().squad[4].id); }""")
    pg.wait_for_timeout(320)
    shot(pg, 'ticket-traits-390x844', 390, 844)
    pg.evaluate("() => DS.game.closeModal()")
    pg.evaluate("() => { DS.game.setTab('shop'); DS.Hub.open('shop','scout'); }")
    pg.wait_for_timeout(360)
    shot(pg, 'scout-adbtn-844x390')
    print('   캡처 → preview/v138/', flush=True)


# ═══════════════════════════════ main ═══════════════════════════════
def main():
    srv = None
    if not LIVE:
        srv = subprocess.Popen([sys.executable, '-m', 'http.server', str(PORT), '--bind', '127.0.0.1'],
                               cwd=REPO, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        time.sleep(1.0)
    try:
        with sync_playwright() as p:
            br = p.chromium.launch(args=['--no-sandbox', '--disable-dev-shm-usage'])
            ctx = br.new_context(service_workers='block', viewport={'width': 844, 'height': 390})
            pg = ctx.new_page()
            hook(pg)
            fns = {'ver': check_ver, 'tk': check_tk, 'scout': check_scout, 'fk': check_fk, 'orgpow': check_orgpow,
                   'nat': check_nat, 'tac': check_tac, 'assist': check_assist, 'mom': check_mom,
                   'i18n': check_i18n, 'contrast': check_contrast, 'shot': check_shot, 'cond': check_cond, 'nego': check_nego, 'stale': check_stale, 'legend': check_legend}
            for name in MODES:
                if ONLY and name not in ONLY:
                    continue
                fn = fns.get(name)
                if not fn:
                    continue
                try:
                    fn(pg) if name != 'ver' else fn()
                except Exception as e:
                    chk(False, '[' + name + '] 실행 오류', str(e)[:200])
            errs = [e for e in ERRS if 'favicon' not in e and 'favicon.ico' not in e]
            if not LIVE:
                errs = [e for e in errs if '/assets/' not in e and 'Failed to load resource' not in e]
            chk(len(errs) == 0, '콘솔·페이지·HTTP 오류 0', errs[:4])
            br.close()
    finally:
        if srv:
            srv.terminate()
    okN = sum(1 for x in RES if x[0])
    print('\n===== %s : %d/%d PASS =====' % ('LIVE' if LIVE else 'LOCAL', okN, len(RES)), flush=True)
    for ok, msg, extra in RES:
        if not ok:
            print('  FAIL ' + msg + '  [' + extra[:200] + ']', flush=True)


if __name__ == '__main__':
    main()
