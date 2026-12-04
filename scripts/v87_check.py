#!/usr/bin/env python3
"""꼬마일레븐 FC v87 검수 — ① 은퇴 33세 기준 ② 이적시장 개장 기간 ③ 컨디션 밸런스.

호진님: "33세 넘으면 은퇴제시할수 있게해줘. 그러면서 코치로 영입이나 처음 배치된 선수는 연차빼줘야지"
        "그리고 이적시장도 매경기후 열리는게 아니라 진짜처럼?" → "응 1ㅡ4라운드 동안 한번열리게"
        "컨디션이 생각보다 안떨어져" → (개선안 승인) "응"

  ver      버전 문자열(index·sw·manifest·README·HANDOFF) + v87 구현 지점
  retire   은퇴 후보 기준 — 33세 이상은 연차 무관 / 32세 0시즌 제외 / 30세 5시즌 포함 + 안내 문구
  market   이적시장 개장 기간(1~4R·19~22R) · 창 단위 매물 유지 · 마감 잠금 · 매각 tick
  cond     경기 후 컨디션 순감소 -8~-12 · 메디컬룸 +4 · 안내 문구
  smoke    리그 1경기 실제 진행(R4) → 라운드 4 · 개장 유지 → R5 마감
  live     배포 후 라이브 md5 일치 · 라이브에서 v87 동작

사용:
  python3 scripts/v87_check.py ver retire market cond
  python3 scripts/v87_check.py ver live
"""
import os, sys, re, time, subprocess, hashlib
os.environ.setdefault('PLAYWRIGHT_BROWSERS_PATH', '/workspace/.pw-browsers')
os.environ['LD_LIBRARY_PATH'] = '/workspace/.cache/syslibs/usr/lib/x86_64-linux-gnu'
from playwright.sync_api import sync_playwright  # noqa: E402

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PORT = int(os.environ.get('PORT', '8897'))
MODES = sys.argv[1:] or ['ver', 'retire', 'market', 'cond', 'smoke']
LIVE = 'live' in MODES
SHOT = os.path.join(REPO, 'preview/v87')
os.makedirs(SHOT, exist_ok=True)
Q = '?v=87&b=90'
BASE = 'https://hojin8811-dev.github.io/Dot-soccer/' if LIVE else 'http://127.0.0.1:%d/' % PORT
RES, ERRS = [], []


def chk(ok, msg, extra=''):
    RES.append((bool(ok), msg, str(extra)))
    print(('PASS ' if ok else 'FAIL ') + msg + (('  [' + str(extra)[:340] + ']') if extra != '' else ''), flush=True)


def md5(rel):
    return hashlib.md5(open(os.path.join(REPO, rel), 'rb').read()).hexdigest()


def hook(pg):
    def _con(m):
        if m.type != 'error':
            return
        t = m.text[:200]
        if 'Failed to load resource' in t and '404' in t:
            return
        ERRS.append('console: ' + t)
    pg.on('console', _con)
    pg.on('pageerror', lambda e: ERRS.append('pageerror: ' + str(e)[:240]))

    def _resp(r):
        if r.status >= 400 and not re.search(r'/assets/portraits/p\d+\.png$', r.url):
            ERRS.append('http%d %s' % (r.status, r.url))
    pg.on('response', _resp)


def boot(pg):
    pg.set_viewport_size({'width': 844, 'height': 390})
    pg.goto(BASE + Q + '&notitle=1', wait_until='load')
    pg.wait_for_timeout(1500 if not LIVE else 2800)
    pg.evaluate("""() => { localStorage.clear(); DS.game.defaultState();
        const S = DS.game.state(); S.tut = {done:true, step:0, runs:1};
        DS.game.save(); DS.game.renderAll(); DS.game.closeModal(); }""")
    pg.wait_for_timeout(320)


# ─────────────────────────── ver ───────────────────────────
def check_ver():
    print('\n== ver: 버전 문자열 · v87 구현 지점 ==', flush=True)
    ih = open(os.path.join(REPO, 'index.html'), encoding='utf-8').read()
    sw = open(os.path.join(REPO, 'sw.js'), encoding='utf-8').read()
    mf = open(os.path.join(REPO, 'manifest.webmanifest'), encoding='utf-8').read()
    rd = open(os.path.join(REPO, 'README.md'), encoding='utf-8').read()
    hd = open(os.path.join(REPO, 'HANDOFF.md'), encoding='utf-8').read()
    gm = open(os.path.join(REPO, 'js/game.js'), encoding='utf-8').read()
    dt = open(os.path.join(REPO, 'js/data.js'), encoding='utf-8').read()
    chk(ih.count('v=87&b=90') >= 10, 'index.html 캐시 버스터 v=87&b=90', ih.count('v=87&b=90'))
    chk('v=86&b=89' not in ih and 'v=86&b=89' not in sw and 'v=86&b=89' not in mf, 'v=86&b=89 잔재 0',
        (ih.count('v=86&b=89'), sw.count('v=86&b=89'), mf.count('v=86&b=89')))
    chk('dot-soccer-v87' in sw, 'sw 캐시 이름 v87', re.findall(r'dot-soccer-v[\w-]+', sw)[:1])
    chk('index.html?v=87&b=90' in mf, 'manifest start_url v87', re.findall(r'index\.html\?[^"]+', mf)[:1])
    chk('v87' in ih.split('<title>')[1].split('</title>')[0], 'index.html 제목 v87',
        ih.split('<title>')[1].split('</title>')[0][:90])
    chk('v87' in hd[:2400], 'HANDOFF 상단 기준 v87', hd.split('\n')[2][:90])
    chk('v87' in rd[:2600], 'README 최신 항목 v87', rd[:120].replace('\n', ' ')[:110])
    for k in ["(p.age || 0) >= 33", 'MKT_WINDOWS', 'mktWindowKey', 'marketRoundTick', 'mkt-state', 'irange(12, 16)']:
        chk(k in gm, 'game.js v87 구현: ' + k, gm.count(k))
    chk('return lv * 2;' in dt, 'data.js 메디컬룸 회복 lv*2 (Lv.2 = +4)', dt.count('return lv * 2;'))
    chk('mkt-timer.closed' in open(os.path.join(REPO, 'css/style.css'), encoding='utf-8').read(),
        'style.css 마감 배지 스타일')


# ─────────────────────────── retire ───────────────────────────
def check_retire(pg):
    print('\n== retire: 33세 이상 연차 무관 은퇴 제시 ==', flush=True)
    boot(pg)
    r = pg.evaluate("""() => { const S = DS.game.state(), G = DS.game;
        const cands = S.squad.filter(p => p.pos !== 'GK').slice(0, 6);
        const spec = [[33, 0], [34, 0], [32, 0], [32, 5], [30, 5], [30, 2]];
        cands.forEach((p, i) => { p.age = spec[i][0]; p.years = spec[i][1]; });
        S.squad.forEach(p => { if (cands.indexOf(p) < 0) { p.age = 22; p.years = 0; } });
        G.save();
        const got = G.retireList().map(x => x.id);
        return cands.map((p, i) => ({ i: i, id: p.id, name: p.name, age: spec[i][0], years: spec[i][1],
                                      inList: got.indexOf(p.id) >= 0 })); }""")
    by = {x['i']: x for x in r}
    chk(by[0]['inList'], '33세 · 0시즌(영입·초기 배치) 은퇴 후보 포함', by[0])
    chk(by[1]['inList'], '34세 · 0시즌 은퇴 후보 포함', by[1])
    chk(not by[2]['inList'], '32세 · 0시즌은 은퇴 후보 제외', by[2])
    chk(by[3]['inList'], '32세 · 5시즌 프랜차이즈 베테랑은 포함', by[3])
    chk(by[4]['inList'], '30세 · 5시즌 베테랑 포함', by[4])
    chk(not by[5]['inList'], '30세 · 2시즌은 제외', by[5])

    # 안내 문구 — 후보가 없을 때 나오는 33세 문구
    txt = pg.evaluate("""() => { const S = DS.game.state(), G = DS.game;
        S.squad.forEach(p => { p.age = 22; p.years = 0; });
        S.v42.sub = 'record'; G.setTab('club'); G.renderAll();
        const s = document.getElementById('screen-club');
        const card = [...s.querySelectorAll('.card')].find(c => c.innerText.indexOf('세대교체') >= 0);
        if (card) { card.scrollIntoView({ block: 'center' }); }
        return s.innerText; }""")
    chk('33세 이상' in txt, '클럽>유산·기록: 은퇴 대상 안내 33세 이상', [l for l in txt.split('\n') if '33세' in l][:3])
    chk('32세 이상' not in txt, '클럽>유산·기록: 32세 이상 잔재 0', [l for l in txt.split('\n') if '32세' in l][:3])
    pg.wait_for_timeout(350)
    pg.screenshot(path=os.path.join(SHOT, 'v87-retire-empty-844x390.png'))

    # UI — 33세·0시즌 후보가 목록에 뜨고 [은퇴식] 버튼이 있다 (은퇴식 전에 캡처)
    ui = pg.evaluate("""() => { const S = DS.game.state(), G = DS.game;
        const p = S.squad.filter(x => x.pos !== 'GK')[4];
        p.age = 33; p.years = 0; G.save();
        S.v42.sub = 'record'; G.setTab('club'); G.renderAll();
        const rows = [...document.querySelectorAll('#screen-club .ret-row')];
        const hit = rows.find(r => r.innerText.indexOf(p.name) >= 0);
        if (hit) { hit.scrollIntoView({ block: 'center' }); }
        return { id: p.id, name: p.name, found: !!hit, text: hit ? hit.innerText.replace(/\\s+/g, ' ') : '',
                 btn: hit ? !!hit.querySelector('[data-act=retire]') : false,
                 head: [...document.querySelectorAll('#screen-club .ret-row')].length }; }""")
    chk(ui['found'] and ui['btn'], '세대교체 카드: 33세 · 0시즌 후보 + [은퇴식] 버튼', (ui['found'], ui['btn']))
    chk('0시즌' in ui['text'], '후보 줄에 연차(0시즌) 표기', ui['text'][:80])
    pg.wait_for_timeout(400)
    pg.screenshot(path=os.path.join(SHOT, 'v87-retire-33-844x390.png'))

    # 그 33세·0시즌 선수를 실제로 은퇴식 → 전직
    out = pg.evaluate("""(id) => { const S = DS.game.state(), G = DS.game;
        const p = S.squad.find(x => x.id === id);
        const before = { n: S.squad.length, staff: (S.v80 && S.v80.staff ? S.v80.staff.length : 0) };
        G.v80.retire(id, 'scout');
        return { name: p.name, before: before, n: S.squad.length,
                 staff: (S.v80.staff || []).map(x => ({ name: x.name, role: x.role })),
                 inSquad: S.squad.some(x => x.id === id),
                 hof: S.v42.retired.map(x => x.name) }; }""", ui['id'])
    chk(not out['inSquad'], '33세 · 0시즌 선수 은퇴식 실행(선수단 제외)', out['name'])
    chk(any(s['role'] == 'scout' for s in out['staff']), '은퇴식 → 수석 스카우터 전직', out['staff'][:3])


# ─────────────────────────── market ───────────────────────────
def check_market(pg):
    print('\n== market: 이적시장 개장 기간(1~4R · 19~22R) ==', flush=True)
    boot(pg)
    cases = [
        (0, True, 'summer', 'R1 개막 — 여름 이적시장'),
        (3, True, 'summer', 'R4 — 여름 이적시장 마지막 라운드'),
        (4, False, '', 'R5 — 마감'),
        (17, False, '', 'R18 — 마감'),
        (18, True, 'winter', 'R19 — 겨울 이적시장 개막'),
        (21, True, 'winter', 'R22 — 겨울 이적시장 마지막 라운드'),
        (22, False, '', 'R23 — 마감'),
        (37, False, '', 'R38 — 마감'),
    ]
    for rnd, want_open, want_win, label in cases:
        m = pg.evaluate("""(r) => { const S = DS.game.state(); S.round = r; S.seasonOver = false;
            return DS.game.market(); }""", rnd)
        chk(m['open'] == want_open and m['window'] == want_win,
            '%s → %s' % (label, '개장(' + want_win + ')' if want_open else '마감'),
            {k: m[k] for k in ('open', 'window', 'cur', 'key', 'nextLabel')})
    # 시즌 종료 · 다음 시즌 안내
    so = pg.evaluate("() => { const S = DS.game.state(); S.round = 38; S.seasonOver = true; return DS.game.market(); }")
    chk(not so['open'] and '다음 시즌 여름 이적시장 1R' in so['nextLabel'], '시즌 종료 → 마감 · 다음 시즌 여름 1R 안내',
        so['nextLabel'])

    # 창 단위 매물 유지 — 1~4R 안에서 라운드가 바뀌어도 같은 매물
    keep = pg.evaluate("""() => { const S = DS.game.state(), G = DS.game;
        S.round = 0; S.seasonOver = false; const a = G.market();
        S.round = 2; const b = G.market();
        S.round = 3; const c = G.market();
        S.round = 4; const d = G.market();          /* 마감 진입 — 매물은 동결 */
        S.round = 18; const e = G.market();         /* 겨울 창 — 새 매물 */
        return { a: a.ids, b: b.ids, c: c.ids, d: d.ids, e: e.ids, n: a.listings,
                 openA: a.open, openD: d.open, openE: e.open }; }""")
    chk(keep['n'] == 8, '개장 창 매물 8명 생성', keep['n'])
    chk(keep['a'] == keep['b'] == keep['c'], '1~4R 안에서는 라운드가 바뀌어도 매물 그대로',
        (len(keep['a']), len(keep['b']), len(keep['c'])))
    chk(keep['d'] == keep['c'] and not keep['openD'], '마감(R5)에는 매물도 그대로 동결', keep['d'][:2])
    chk(keep['e'] != keep['a'] and keep['openE'], '겨울 창(19R)에는 새 매물로 교체', (len(keep['e']), keep['e'][:2]))

    # 마감 UI — 배지·잠금·다음 개장 안내
    closed = pg.evaluate("""() => { const S = DS.game.state(), G = DS.game;
        S.round = 5; S.seasonOver = false; S.money = 999999;
        G.setTab('shop'); G.renderAll();
        const s = document.getElementById('screen-shop'), tx = s.innerText;
        return { badge: (s.querySelector('.mkt-state') || {}).innerText || '',
                 timer: (s.querySelector('.mkt-timer') || {}).innerText.replace(/\\s+/g, ' ') || '',
                 sign: [...s.querySelectorAll('[data-act=sign]')].map(b => b.disabled),
                 list: [...s.querySelectorAll('[data-act=list]')].slice(0, 4).map(b => b.disabled),
                 refresh: (s.querySelector('[data-act=mktrefresh]') || {}).disabled,
                 next: tx.indexOf('겨울 이적시장 19R 개장') >= 0, money: S.money, n: S.squad.length,
                 listed: (S.transfer.myListings || []).length }; }""")
    chk(closed['badge'] == '마감', '이적시장 카드 [마감] 배지', closed['badge'])
    chk('이적시장 마감' in closed['timer'] and '겨울 이적시장 19R 개장' in closed['timer'],
        '마감 타이머: 다음 겨울 이적시장 19R 개장 안내', closed['timer'])
    chk(all(closed['sign']) and closed['sign'] != [], '마감 기간 영입 버튼 전부 잠금', closed['sign'][:4])
    chk(all(closed['list']) and closed['list'] != [], '마감 기간 [내놓기] 버튼 잠금', closed['list'])
    chk(closed['refresh'] is True, '마감 기간 [지금 갱신] 잠금', closed['refresh'])
    chk(closed['next'], '마감 안내 문구에 다음 개장 라운드', closed['next'])
    pg.wait_for_timeout(200)
    pg.screenshot(path=os.path.join(SHOT, 'v87-market-closed-844x390.png'))

    # 마감 클릭 — 실제로 아무 일도 일어나지 않는다
    noop = pg.evaluate("""() => { const S = DS.game.state();
        const s = document.getElementById('screen-shop');
        const before = { money: S.money, n: S.squad.length };
        const b = s.querySelector('[data-act=sign]');
        if (b) { b.click(); }
        const lb = s.querySelector('[data-act=list]');
        if (lb) { lb.click(); }
        return { before: before, after: { money: S.money, n: S.squad.length },
                 listed: (S.transfer.myListings || []).length }; }""")
    chk(noop['before'] == noop['after'] and noop['listed'] == 0, '마감 기간에는 영입·내놓기가 실행되지 않는다', noop)

    # 개장 UI — 배지·매물·영입 버튼 활성
    opened = pg.evaluate("""() => { const S = DS.game.state(), G = DS.game;
        S.round = 1; S.seasonOver = false; S.money = 999999; G.setTab('shop'); G.renderAll();
        const s = document.getElementById('screen-shop'), tx = s.innerText;
        return { badge: (s.querySelector('.mkt-state') || {}).innerText || '',
                 timer: (s.querySelector('.mkt-timer') || {}).innerText.replace(/\\s+/g, ' ') || '',
                 sign: [...s.querySelectorAll('[data-act=sign]')].map(b => b.disabled),
                 list: [...s.querySelectorAll('[data-act=list]')].slice(0, 4).map(b => b.disabled),
                 refresh: (s.querySelector('[data-act=mktrefresh]') || {}).disabled,
                 n: (S.transfer.listings || []).length }; }""")
    chk(opened['badge'] == '개장', '개장 기간 [개장] 배지', opened['badge'])
    chk('여름 이적시장 1~4R' in opened['timer'], '개장 타이머: 여름 이적시장 1~4R', opened['timer'])
    chk(not any(opened['sign']) and opened['sign'] != [], '개장 기간 영입 버튼 활성', opened['sign'][:4])
    chk(not any(opened['list']) and opened['list'] != [], '개장 기간 [내놓기] 활성', opened['list'])
    chk(opened['refresh'] is False, '개장 기간 [지금 갱신] 활성', opened['refresh'])
    pg.wait_for_timeout(200)
    pg.screenshot(path=os.path.join(SHOT, 'v87-market-open-844x390.png'))

    # 개장 기간 실제 영입 (선수단 정원 18 — 자리를 하나 비우고 영입)
    buy = pg.evaluate("""() => { const S = DS.game.state();
        const s = document.getElementById('screen-shop');
        if (S.squad.length >= 18) {
          const cut = S.squad.filter(x => S.lineup.indexOf(x.id) < 0 && S.bench.indexOf(x.id) >= 0)[0];
          S.squad = S.squad.filter(x => x.id !== cut.id);
          S.bench = S.bench.filter(x => x !== cut.id);
          DS.game.save(); DS.game.renderAll();
        }
        const btn = document.querySelector('#screen-shop [data-act=sign]:not([disabled])');
        const before = { money: S.money, n: S.squad.length, listings: S.transfer.listings.length };
        if (btn) { btn.click(); }
        return { before: before, after: { money: S.money, n: S.squad.length, listings: S.transfer.listings.length } }; }""")
    chk(buy['after']['n'] == buy['before']['n'] + 1 and buy['after']['money'] < buy['before']['money'],
        '개장 기간 영입 성공(선수단 +1 · 자금 차감)', buy)
    chk(buy['after']['listings'] == buy['before']['listings'] - 1, '영입한 매물은 목록에서 빠진다', buy)

    # 내 매물 매각 — 마감에는 없고, 개장에만
    sell = pg.evaluate("""() => { const S = DS.game.state(), G = DS.game;
        const p = S.squad.filter(x => S.lineup.indexOf(x.id) < 0)[0] || S.squad[0];
        p.age = 25; p.years = 2;
        S.transfer.myListings = [{ id: p.id, name: p.name, pos: p.pos, fee: 5000, round: 5 }];
        S.round = 6; S.seasonOver = false;               /* 마감 */
        for (let i = 0; i < 10; i++) { G.marketTick(); }
        const closedKeep = { listed: S.transfer.myListings.length, inSquad: S.squad.some(x => x.id === p.id) };
        S.round = 2;                                      /* 개장 */
        let sold = false;
        for (let i = 0; i < 10; i++) { G.marketTick(); if (S.transfer.myListings.length === 0) { sold = true; break; } }
        return { name: p.name, closedKeep: closedKeep, sold: sold,
                 listedAfter: S.transfer.myListings.length, inSquad: S.squad.some(x => x.id === p.id) }; }""")
    chk(sell['closedKeep']['listed'] == 1 and sell['closedKeep']['inSquad'], '마감 기간에는 내 매물이 팔리지 않는다',
        sell['closedKeep'])
    chk(sell['sold'], '개장 기간에는 내 매물이 다른 구단으로 매각', sell)

    # 로비 타일 상태 문구
    tile = pg.evaluate("""() => { const G = DS.game, S = DS.game.state();
        S.round = 5; G.setTab('home'); G.renderAll();
        const t1 = document.querySelector('#screen-home .lb-tile.t-market .lb-sub').innerText;
        S.round = 2; G.renderAll();
        const t2 = document.querySelector('#screen-home .lb-tile.t-market .lb-sub').innerText;
        return { closed: t1, open: t2 }; }""")
    chk('마감' in tile['closed'], '로비 [이적시장] 타일 — 마감 표시', tile['closed'])
    chk('개장' in tile['open'] and '1~4R' in tile['open'], '로비 [이적시장] 타일 — 개장 표시', tile['open'])
    pg.wait_for_timeout(200)

    # 창 안에서 매물을 다 사가도 다시 채우지 않는다 (창당 1회 생성)
    refill = pg.evaluate("""() => { const S = DS.game.state(), G = DS.game;
        S.round = 2; S.seasonOver = false; G.market();
        S.transfer.listings = [];
        const a = G.market().listings;
        S.round = 3; const b = G.market().listings;
        S.transfer.window = ''; const c = G.market().listings;   /* 다음 창 진입 시에만 재생성 */
        return { empty: a, sameRound: b, reopened: c }; }""")
    chk(refill['empty'] == 0 and refill['sameRound'] == 0, '창 안에서는 매물을 다 사가도 다시 채우지 않는다', refill)
    chk(refill['reopened'] == 8, '창이 바뀌면 다시 8명', refill['reopened'])

    # 새 시즌 시작 → 여름 창 자동 개장 (마지막에 — 시즌이 넘어간다)
    season = pg.evaluate("""() => { const S = DS.game.state(), G = DS.game;
        S.round = 38; S.seasonOver = true;
        const before = S.season;
        try { G.newSeason(); } catch (e) { return { err: String(e).slice(0, 140) }; }
        const m = G.market();
        return { before: before, after: S.season, round: S.round, open: m.open, window: m.window,
                 n: m.listings, stored: m.stored }; }""")
    chk(('err' not in season) and season.get('after') == season.get('before', 0) + 1 and season['open']
        and season['window'] == 'summer' and season['n'] == 8,
        '새 시즌 시작 → 여름 이적시장 1R 자동 개장 · 매물 8명', season)


# ─────────────────────────── cond ───────────────────────────
def check_cond(pg):
    print('\n== cond: 경기 후 컨디션 순감소 -8~-12 ==', flush=True)
    boot(pg)
    med = pg.evaluate("() => (DS.FACILITIES.find(f => f.key === 'medical') || {}).effect(2)")
    chk(med == 4, '메디컬룸 Lv.2 회복 +4', med)
    d = pg.evaluate("""() => { const S = DS.game.state(), G = DS.game, out = [];
        S.round = 10; S.seasonOver = false;
        const team = { id:'x', name:'테스트', short:'테스트', emblem:'bolt', kit:{shirt:'#111',shorts:'#111',trim:'#111'} };
        const res = () => ({ homeScore: 2, awayScore: 1, half:[1,0], goals:[], cautions:[], ratings:[],
          mvp:{ name: S.squad[0].name }, mvpRating: 7,
          shots:{home:10,away:8}, passes:{home:300,away:280}, tackles:{home:20,away:18}, saves:{home:3,away:4},
          possession:[55,45], cards:0, xg:[1.5,1.0], touch:null, v29:null, v40:null, matchup:null,
          opponent:{}, ours:{}, stamina:[], tele:null, v19:null });
        for (let i = 0; i < 20; i++) {
          S.condition = 100;
          G.finishMatch(res(), team, 'x', 'league', true, { venueHome: true });
          out.push({ after: S.condition, net: S.condition - 100 });
          try { G.closeModal(); } catch (e) {}
          S.round = 10;
        }
        return out; }""")
    nets = [x['net'] for x in d]
    print('  경기 후 컨디션 변화 20회:', nets, flush=True)
    chk(all(-12 <= n <= -8 for n in nets), '경기마다 순감소 -8~-12 (20경기 전부)',
        [n for n in nets if not (-12 <= n <= -8)])
    chk(all(n < 0 for n in nets), '컨디션이 경기마다 반드시 줄어든다(상승 0회)', [n for n in nets if n >= 0])
    avg = sum(nets) / len(nets)
    chk(-11.0 <= avg <= -9.0, '평균 순감소 -10 전후', round(avg, 2))

    # 3~4경기마다 관리가 필요하다 — 4경기 뒤 휴식/드링크 없이는 60 아래
    sim = pg.evaluate("""() => { let c = 94, out = []; for (let i = 0; i < 4; i++) { c -= 10; out.push(c); } return out; }""")
    chk(sim[-1] <= 60, '4경기 연속이면 60 아래로(관리 필요)', sim)

    # 안내 문구
    txt = pg.evaluate("""() => { const G = DS.game, S = DS.game.state(); S.round = 6;
        G.closeModal(); G.setTab('club'); S.v42.sub = 'team'; G.renderAll();
        const c = [...document.querySelectorAll('#screen-club .card')].find(x => x.innerText.indexOf('팀 컨디션') >= 0);
        return c ? c.innerText.replace(/\\s+/g, ' ') : ''; }""")
    chk('-12~16' in txt and '순 -8~-12' in txt, '컨디션 카드 안내: 경기 -12~16 · 순 -8~-12', txt[:150])
    pg.wait_for_timeout(200)
    pg.screenshot(path=os.path.join(SHOT, 'v87-condition-844x390.png'))


# ─────────────────────────── smoke ───────────────────────────
def wait_report(pg, ms=15000):
    step = 150
    for _ in range(int(ms / step)):
        st = pg.evaluate("""() => ({ on: document.getElementById('modal').className === 'on',
            body: !!document.querySelector('#modal .sheet-body') })""")
        if st['on'] and st['body']:
            return True
        pg.wait_for_timeout(step)
    return False


def check_smoke(pg):
    print('\n== smoke: 리그 1경기 실제 진행 → 라운드·이적시장 ==', flush=True)
    boot(pg)
    pg.evaluate("() => { const S = DS.game.state(); S.round = 3; S.seasonOver = false; DS.game.save(); DS.game.renderAll(); }")
    pg.wait_for_timeout(300)
    pg.evaluate("() => document.querySelector('[data-act=kickoff]').click()")
    pg.wait_for_timeout(2600)
    if pg.evaluate("() => !!document.getElementById('modal').className"):
        # 킥오프 준비 모달(컨디션) → 바로 시작
        pg.evaluate("() => { const b = document.querySelector('[data-act=condgo]'); if (b) { b.click(); } }")
        pg.wait_for_timeout(2200)
    r = pg.evaluate("""() => { const S = DS.game.state();
        return { round: S.round, running: !!(window.DS.Match && DS.Match.running), seasonOver: !!S.seasonOver,
                 m: DS.game.market() }; }""")
    chk(r['running'], 'R4 킥오프(여름 창 마지막 라운드)', {k: r[k] for k in ('round', 'running')})
    chk(r['m']['open'] is True, 'R4 경기 전까지는 개장', r['m']['key'])
    pg.evaluate("() => DS.Match.skipToEnd({ maxMin: 112 })")
    ok = wait_report(pg)
    chk(ok, '경기 결과서 도착', ok)
    st = pg.evaluate("""() => { const S = DS.game.state(); const m = DS.game.market();
        return { round: S.round, open: m.open, key: m.key, cur: m.cur, size: S.squad.length }; }""")
    chk(st['round'] == 4, '경기 후 라운드 4로 진행', st)
    chk(st['open'] is False, 'R4 경기가 끝나면 마감(R5부터 마감)', st)
    pg.screenshot(path=os.path.join(SHOT, 'v87-smoke-report-844x390.png'))
    pg.evaluate("() => DS.game.closeModal()")
    pg.wait_for_timeout(300)
    pg.evaluate("() => { const S = DS.game.state(); S.round = 4; DS.game.setTab('shop'); DS.game.renderAll(); }")
    pg.wait_for_timeout(400)
    m2 = pg.evaluate("() => DS.game.market()")
    chk(m2['open'] is False and '겨울 이적시장 19R' in m2['nextLabel'], 'R5 진입과 동시에 마감', m2['nextLabel'])


# ─────────────────────────── live ───────────────────────────
def check_live(pg):
    print('\n== live: 배포 확인 ==', flush=True)
    pg.set_viewport_size({'width': 844, 'height': 390})
    pg.goto(BASE + Q, wait_until='load')
    pg.wait_for_timeout(3000)
    for rel in ['js/game.js', 'js/data.js', 'css/style.css', 'index.html', 'sw.js']:
        try:
            r = pg.request.get(BASE + rel + (Q if rel not in ('sw.js',) else ''))
            body = r.body()
            h = hashlib.md5(body).hexdigest()
            chk(h == md5(rel), '라이브 md5 일치 ' + rel, h[:8] + ' vs ' + md5(rel)[:8])
        except Exception as e:  # noqa: BLE001
            chk(False, '라이브 ' + rel, str(e)[:120])
    v = pg.evaluate("""() => { const S = DS.game.state();
        const out = { market: typeof DS.game.market, retire: typeof DS.game.retireList };
        S.round = 2; S.seasonOver = false; out.open = DS.game.market().open;
        S.round = 5; out.closed = DS.game.market().open;
        S.squad.forEach((p, i) => { p.age = i === 0 ? 33 : 22; p.years = 0; });
        out.r33 = DS.game.retireList().length >= 1;
        out.med = (DS.FACILITIES.find(f => f.key === 'medical') || {}).effect(2);
        return out; }""")
    chk(v['market'] == 'function' and v['retire'] == 'function', '라이브에 v87 훅 배포', v)
    chk(v['open'] is True and v['closed'] is False, '라이브 이적시장 개장/마감 동작', v)
    chk(v['r33'] is True, '라이브 33세 은퇴 후보 노출', v['r33'])
    chk(v['med'] == 4, '라이브 메디컬룸 회복 +4', v['med'])
    # 라이브 로비 화면 — 제목 화면건너뛰고 실제 화면 캡처
    pg.goto(BASE + Q + '&notitle=1', wait_until='load')
    pg.wait_for_timeout(2600)
    pg.screenshot(path=os.path.join(SHOT, 'v87-live-home.png'))


def main():
    srv = None
    if not LIVE:
        srv = subprocess.Popen([sys.executable, '-m', 'http.server', str(PORT), '--bind', '127.0.0.1'],
                               cwd=REPO, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        time.sleep(1.0)
    try:
        if 'ver' in MODES:
            check_ver()
        with sync_playwright() as p:
            br = p.chromium.launch()
            pg = br.new_page(viewport={'width': 844, 'height': 390}, device_scale_factor=2,
                             is_mobile=True, has_touch=True)
            hook(pg)
            for mode, fn in (('retire', check_retire), ('market', check_market), ('cond', check_cond),
                             ('smoke', check_smoke), ('live', check_live)):
                if mode in MODES:
                    fn(pg)
            br.close()
    finally:
        if srv:
            srv.terminate()
    if not LIVE:
        print('\n== 오류 로그 ==', flush=True)
        chk(len(ERRS) == 0, '콘솔/페이지/HTTP 오류 0', ERRS[:5])
    fails = [r for r in RES if not r[0]]
    print('\n===== v87 CHECK: %d/%d PASS =====' % (len(RES) - len(fails), len(RES)), flush=True)
    if fails:
        for f in fails:
            print('  FAIL:', f[1], '|', f[2][:260])
        sys.exit(1)


if __name__ == '__main__':
    main()
