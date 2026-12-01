#!/usr/bin/env python3
"""v55 검증 — 이적시장 '선수 방출 · 내놓기' 목록의 1군 선발 · 벤치 · 후보 뱃지

① 뱃지 판정(선발 11 / 벤치 7 / 후보 0) ② 844×390 레이아웃·가로 넘침 0 ③ 내 매물 뱃지
④ 정원 18/18 방출 시트 뱃지 ⑤ 옛 세이브(16명) 보정 후에도 뱃지 정상 ⑥ 콘솔 에러 0

사용:
  python3 scripts/v55_check.py [출력폴더] [all|badge|layout|mine|full|oldsave|live]
  URL='https://hojin8811-dev.github.io/Dot-soccer/?v=55&b=57' python3 scripts/v55_check.py out live
"""
import hashlib, os, subprocess, sys, time, urllib.parse, urllib.request

os.environ.setdefault('PLAYWRIGHT_BROWSERS_PATH', '/workspace/.cache/ms-playwright')
os.environ['LD_LIBRARY_PATH'] = ('/workspace/.cache/syslibs/usr/lib/x86_64-linux-gnu:'
                                 '/workspace/.cache/syslibs/lib/x86_64-linux-gnu:'
                                 + os.environ.get('LD_LIBRARY_PATH', ''))
from playwright.sync_api import sync_playwright

ROOT = os.environ.get('ROOT', '/workspace/ds-v55')
PORT = int(os.environ.get('PORT') or (8900 + (os.getpid() % 400)))
OUT = sys.argv[1] if len(sys.argv) > 1 else f'{ROOT}/preview/v55'
MODE = sys.argv[2] if len(sys.argv) > 2 else 'all'
os.makedirs(OUT, exist_ok=True)
LIVE = os.environ.get('URL')
BASE = LIVE or f'http://127.0.0.1:{PORT}/index.html?v=55&b=57'
TAG = 'v55-live' if LIVE else 'v55'
PAGES = ['index.html', 'js/data.js', 'js/pvp.js', 'js/match.js', 'js/bgm.js', 'js/game.js', 'css/style.css', 'sw.js']

srv = None
if not LIVE:
    srv = subprocess.Popen([sys.executable, '-m', 'http.server', str(PORT), '--bind', '127.0.0.1'], cwd=ROOT,
                           stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    time.sleep(1.2)

RESULTS = []
ERRS = []
CONS = []


def ok(name, cond, detail=''):
    RESULTS.append((bool(cond), name, detail))
    print(('PASS ' if cond else 'FAIL ') + name + (' — ' + str(detail) if detail != '' else ''))


def shot(pg, name):
    pg.screenshot(path=f'{OUT}/{name}.png')


def goto(pg, url=None):
    pg.goto(url or BASE, wait_until='networkidle')
    time.sleep(0.7)


def fresh(pg):
    goto(pg)
    pg.evaluate('localStorage.clear()')
    goto(pg)
    pg.evaluate("() => { const S = DS.game.state(); S.tut = { done: true, step: 0, runs: 1 }; DS.game.save(); DS.game.renderAll(); }")


def shop(pg):
    pg.evaluate("() => DS.game.setTab('shop')")
    time.sleep(0.5)


def no_overflow(pg):
    return pg.evaluate("""() => {
        const e = document.documentElement;
        return { sw: e.scrollWidth, w: window.innerWidth, over: e.scrollWidth > window.innerWidth + 1 }; }""")


def md5_local(rel):
    with open(os.path.join(ROOT, rel), 'rb') as f:
        return hashlib.md5(f.read()).hexdigest()


def md5_live(base, rel):
    u = urllib.parse.urlsplit(base)
    root = u.scheme + '://' + u.netloc + u.path.rstrip('/') + '/'
    req = urllib.request.Request(root + rel, headers={'Cache-Control': 'no-cache'})
    with urllib.request.urlopen(req, timeout=25) as r:
        return hashlib.md5(r.read()).hexdigest()


# ─────────────────────  ① 뱃지 판정  ─────────────────────
def run_badge(pg):
    fresh(pg)
    shop(pg)
    info = pg.evaluate("""() => {
      const s = document.getElementById('screen-shop');
      const S = DS.game.state();
      const rows = [...s.querySelectorAll('.sl-list .sl-row')];
      const badges = rows.map(r => { const b = r.querySelector('.sl-role'); return b ? b.textContent.trim() : null; });
      const cls = rows.map(r => r.className);
      const legend = s.querySelector('.sl-legend');
      const cnt = legend ? [...legend.querySelectorAll('.sl-count')].map(x => x.textContent.trim()) : [];
      const colors = {};
      ['st','bn'].forEach(k => { const e = s.querySelector('.sl-role.' + k); if (e) { const c = getComputedStyle(e); colors[k] = c.backgroundColor + ' / ' + c.color; } });
      return {
        n: rows.length, st: badges.filter(x => x === '선발').length, bn: badges.filter(x => x === '벤치').length,
        res: badges.filter(x => x === '후보').length, none: badges.filter(x => !x).length,
        rSt: cls.filter(c => / r-st(\\s|$)/.test(c)).length, rBn: cls.filter(c => / r-bn(\\s|$)/.test(c)).length,
        legend: legend ? legend.innerText.replace(/\\s+/g, ' ').trim() : null, cnt: cnt, colors: colors,
        lineup: S.lineup.filter(Boolean).length, bench: S.bench.length, squad: S.squad.length,
        warn: legend ? !!legend.querySelector('.sl-warn') : false
      };
    }""")
    ok('badge · 방출 목록 행 = 선수단 18명', info['n'] == 18 and info['squad'] == 18, f"{info['n']} / squad {info['squad']}")
    ok('badge · 선발 11명', info['st'] == 11 and info['lineup'] == 11, f"{info['st']} (lineup {info['lineup']})")
    ok('badge · 벤치 7명', info['bn'] == 7 and info['bench'] == 7, f"{info['bn']} (bench {info['bench']})")
    ok('badge · 후보 0 · 뱃지 빠진 행 0', info['res'] == 0 and info['none'] == 0, f"res {info['res']} none {info['none']}")
    ok('badge · 행 클래스 r-st 11 · r-bn 7', info['rSt'] == 11 and info['rBn'] == 7, f"{info['rSt']} / {info['rBn']}")
    ok('badge · 범례 "선발 11명 · 벤치 7명"', info['cnt'][:2] == ['11명', '7명'] and info['warn'], info['legend'])
    ok('badge · 선발 초록 / 벤치 주황', 'rgb(200, 241, 105)' in (info['colors'].get('st') or '') and
       'rgb(255, 226, 169)' in (info['colors'].get('bn') or ''), info['colors'])


# ─────────────────────  ② 레이아웃  ─────────────────────
def run_layout(pg):
    fresh(pg)
    shop(pg)
    pg.evaluate("() => { const e = document.querySelector('.mkt-sell'); if (e) { e.scrollIntoView({ block: 'center' }); } }")
    time.sleep(0.4)
    lay = pg.evaluate("""() => {
      const card = document.querySelector('.mkt-sell');
      const list = document.querySelector('.sl-list');
      const rows = [...document.querySelectorAll('.sl-list .sl-row')];
      const out = rows.map(r => {
        const rb = r.getBoundingClientRect();
        const kids = [...r.children].map(c => { const b = c.getBoundingClientRect(); return { w: +b.width.toFixed(1), left: +b.left.toFixed(1), right: +b.right.toFixed(1) }; });
        const badge = r.querySelector('.sl-role');
        const bb = badge ? badge.getBoundingClientRect() : null;
        const nm = r.querySelector('.nm');
        const nb = nm ? nm.getBoundingClientRect() : null;
        return { h: +rb.height.toFixed(1), right: +rb.right.toFixed(1), maxRight: Math.max(...kids.map(k => k.right)),
                 badgeRight: bb ? +bb.right.toFixed(1) : null, badgeLeft: bb ? +bb.left.toFixed(1) : null,
                 nmRight: nb ? +nb.right.toFixed(1) : null, nKids: kids.length,
                 badgeFs: badge ? getComputedStyle(badge).fontSize : null, accent: getComputedStyle(r).boxShadow };
      });
      const legend = document.querySelector('.sl-legend');
      const lb = legend.getBoundingClientRect();
      const cardBox = card.getBoundingClientRect();
      return { cardW: +cardBox.width.toFixed(1), cardRight: +cardBox.right.toFixed(1),
               rows: out, rowCount: rows.length,
               listScroll: list.scrollHeight, listClient: list.clientHeight,
               legendFits: legend.scrollWidth <= legend.clientWidth + 1,
               legendW: +lb.width.toFixed(1), legendRight: +lb.right.toFixed(1),
               trimmed: rows.filter(r => { const nm = r.querySelector('.nm'); return nm.scrollWidth > nm.clientWidth + 1; }).length };
    }""")
    rows = lay['rows']
    ov = no_overflow(pg)
    ok('layout · 가로 넘침 0 (문서)', not ov['over'], ov)
    ok('layout · 카드 안에서 행이 넘치지 않음', all(r['maxRight'] <= lay['cardRight'] + 0.6 for r in rows),
       max(r['maxRight'] for r in rows) if rows else None)
    ok('layout · 행마다 사진·이름·뱃지·값·버튼2 = 6칸', all(r['nKids'] == 6 for r in rows), sorted(set(r['nKids'] for r in rows)))
    ok('layout · 뱃지가 이름과 값 사이', all(r['badgeLeft'] and r['nmRight'] and r['badgeLeft'] >= r['nmRight'] - 1 and r['badgeRight'] <= r['right'] for r in rows))
    ok('layout · 행 높이 34~40px', all(34 <= r['h'] <= 40 for r in rows), sorted(set(r['h'] for r in rows)))
    ok('layout · 뱃지 글자 7px 이상', all(float((r['badgeFs'] or '0px')[:-2]) >= 7 for r in rows), sorted(set(r['badgeFs'] for r in rows)))
    accent = pg.evaluate("""() => { const rows = [...document.querySelectorAll('.sl-list .sl-row')];
      return { st: rows.filter(r => r.classList.contains('r-st') && /inset/.test(getComputedStyle(r).boxShadow) && /140, 195, 36/.test(getComputedStyle(r).boxShadow)).length,
               bn: rows.filter(r => r.classList.contains('r-bn') && /inset/.test(getComputedStyle(r).boxShadow) && /238, 180, 75/.test(getComputedStyle(r).boxShadow)).length,
               stBg: rows.filter(r => r.classList.contains('r-st') && getComputedStyle(r).backgroundImage !== 'none').length }; }""")
    ok('layout · 선발 11행 초록 왼쪽 띠 + 배경', accent['st'] == 11 and accent['stBg'] == 11, accent)
    ok('layout · 벤치 7행 주황 왼쪽 띠', accent['bn'] == 7, accent)
    ok('layout · 범례 한 줄에 들어감', lay['legendFits'], f"w {lay['legendW']} / right {lay['legendRight']} <= card {lay['cardRight']}")
    ok('layout · 이름 말줄임 0', lay['trimmed'] == 0, lay['trimmed'])
    shot(pg, f'{TAG}-release-list')


# ─────────────────────  ③ 내 매물 뱃지  ─────────────────────
def run_mine(pg):
    fresh(pg)
    shop(pg)
    res = pg.evaluate("""() => {
      const s = document.getElementById('screen-shop');
      const S = DS.game.state();
      const rows = [...s.querySelectorAll('.sl-list .sl-row')];
      const pick = (cls) => { const r = [...document.querySelectorAll('.sl-list .sl-row')].find(x => x.classList.contains(cls) && !x.querySelector('.tag')); return r ? r.querySelector('button[data-act="list"]') : null; };
      const b = pick('r-st'); if (b) { b.click(); }
      const c = pick('r-bn'); if (c) { c.click(); }   /* renderShop 이 DOM 을 다시 그리므로 두 번째는 재조회 */
      return { listed: DS.game.ensureMarket().myListings.length };
    }""")
    time.sleep(0.5)
    mine = pg.evaluate("""() => {
      const rows = [...document.querySelectorAll('.mkt-mine .ml-row')];
      return { n: rows.length, rows: rows.map(r => ({ txt: r.innerText.replace(/\\n/g, ' | '), badge: r.querySelector('.sl-role') ? r.querySelector('.sl-role').textContent.trim() : null })),
               over: document.documentElement.scrollWidth > window.innerWidth + 1 };
    }""")
    ok('mine · 내 매물 2건', mine['n'] == 2, mine['n'])
    ok('mine · 내 매물에도 선발/벤치 뱃지', sorted([r['badge'] for r in mine['rows']]) == ['벤치', '선발'], mine['rows'])
    ok('mine · 가로 넘침 0', not mine['over'])
    pg.evaluate("() => { const e = document.querySelector('.mkt-mine'); if (e) { e.scrollIntoView({ block: 'center' }); } }")
    time.sleep(0.4)
    shot(pg, f'{TAG}-my-listings')
    # 철회해서 되돌리기
    for _ in range(3):
        pg.evaluate("() => { const b = document.querySelector('.mkt-mine .ml-row button'); if (b) { b.click(); } }")
        time.sleep(0.3)
    left = pg.evaluate("() => DS.game.ensureMarket().myListings.length")
    ok('mine · 철회 후 0건(원상 복구)', left == 0, left)


# ─────────────────────  ④ 정원 18/18 방출 시트  ─────────────────────
def run_full(pg):
    fresh(pg)
    shop(pg)
    pg.evaluate("() => { const S = DS.game.state(); S.money = 999999; DS.game.save(); DS.game.renderAll(); }")
    time.sleep(0.3)
    pressed = pg.evaluate("""() => {
      const b = document.querySelector('#screen-shop .mkt-grid button[data-act="sign"]:not([disabled])');
      if (!b) { return false; } b.click(); return true;
    }""")
    time.sleep(0.6)
    sf = pg.evaluate("""() => {
      const m = document.getElementById('modal');
      const rows = [...document.querySelectorAll('#modal .sf-row')];
      return { open: m && m.className.indexOf('on') >= 0, n: rows.length,
               badges: rows.map(r => r.querySelector('.sl-role') ? r.querySelector('.sl-role').textContent.trim() : null),
               cls: rows.map(r => r.className),
               title: m ? (m.querySelector('.sheet-head b') || {}).textContent : null,
               over: m ? m.scrollWidth > m.clientWidth + 1 : null };
    }""")
    ok('full · 정원 18/18 방출 시트 열림', pressed and sf['open'], sf['title'])
    ok('full · 시트 행마다 뱃지', sf['n'] > 0 and all(sf['badges']), sf['badges'])
    if sf['open']:
        pg.evaluate("() => { const S = DS.game.state(); S.money = 7200; DS.game.save(); }")
        shot(pg, f'{TAG}-squad-full')
        pg.evaluate("() => DS.game.closeModal()")
        time.sleep(0.3)


def run_shots(pg):
    """문서용 — 새 세이브 자연 상태에서 이적시장 첫 화면과 방출 목록."""
    fresh(pg)
    shop(pg)
    shot(pg, f'{TAG}-market')
    pg.evaluate("() => { const e = document.querySelector('.mkt-sell'); if (e) { e.scrollIntoView({ block: 'center' }); } }")
    time.sleep(0.4)
    shot(pg, f'{TAG}-release-list')


# ─────────────────────  ⑤ 옛 세이브(16명 · bench 없음)  ─────────────────────
def run_oldsave(pg):
    goto(pg)
    pg.evaluate('localStorage.clear()')
    goto(pg)
    info = pg.evaluate("""() => {
      const S = DS.game.state();
      S.tut = { done: true, step: 0, runs: 1 };
      S.squad = S.squad.slice(0, 16);
      S.bench = [];
      S.lineup = S.lineup.map(id => S.squad.some(p => p.id === id) ? id : null);
      DS.game.save();
      return { squad: S.squad.length, lineup: S.lineup.filter(Boolean).length };
    }""")
    goto(pg)  # 로드 → padSquadTo18 · autoBench 보정
    time.sleep(0.6)
    shop(pg)
    fix = pg.evaluate("""() => {
      const S = DS.game.state();
      const rows = [...document.querySelectorAll('.sl-list .sl-row')];
      const b = rows.map(r => r.querySelector('.sl-role') ? r.querySelector('.sl-role').textContent.trim() : null);
      return { squad: S.squad.length, lineup: S.lineup.filter(Boolean).length, bench: S.bench.length,
               rows: rows.length, st: b.filter(x => x === '선발').length, bn: b.filter(x => x === '벤치').length,
               none: b.filter(x => !x).length, errs: (window.__DS_ERRS || []).length };
    }""")
    ok('oldsave · 16명 → 18명 보정', fix['squad'] == 18 and fix['bench'] == 7, fix)
    ok('oldsave · 뱃지 선발 11 · 벤치 7 · 누락 0', fix['st'] == 11 and fix['bn'] == 7 and fix['none'] == 0, fix)
    ok('oldsave · JS 에러 0', fix['errs'] == 0 and not ERRS, ERRS[:2])


# ─────────────────────  ⑥ 라이브 검증  ─────────────────────
def run_live(pg):
    for rel in PAGES:
        try:
            a, b = md5_local(rel), md5_live(BASE, rel)
            ok('live · md5 ' + rel, a == b, a[:8] + ' / ' + b[:8])
        except Exception as e:
            ok('live · md5 ' + rel, False, str(e)[:80])
    goto(pg)
    ok('live · URL v=55&b=57', 'v=55&b=57' in pg.url, pg.url)
    pg.evaluate('localStorage.clear()')
    goto(pg)
    pg.evaluate("() => { const S = DS.game.state(); S.tut = { done: true, step: 0, runs: 1 }; DS.game.save(); DS.game.renderAll(); }")
    shop(pg)
    info = pg.evaluate("""() => {
      const rows = [...document.querySelectorAll('.sl-list .sl-row')];
      const b = rows.map(r => r.querySelector('.sl-role') ? r.querySelector('.sl-role').textContent.trim() : null);
      return { v: (document.querySelector('title') || {}).textContent, rows: rows.length,
               st: b.filter(x => x === '선발').length, bn: b.filter(x => x === '벤치').length,
               over: document.documentElement.scrollWidth > window.innerWidth + 1,
               errs: (window.__DS_ERRS || []).length };
    }""")
    ok('live · 방출 목록 뱃지 선발 11 · 벤치 7', info['st'] == 11 and info['bn'] == 7, info)
    ok('live · 가로 넘침 0 · JS 에러 0', not info['over'] and info['errs'] == 0 and not ERRS, info)
    pg.evaluate("() => { const s = document.getElementById('screen-shop'); if (s) { s.scrollTop = 0; } }")
    time.sleep(0.3)
    shot(pg, f'{TAG}-market')
    pg.evaluate("() => { const e = document.querySelector('.mkt-sell'); if (e) { e.scrollIntoView({ block: 'center' }); } }")
    time.sleep(0.4)
    shot(pg, f'{TAG}-release-list')


def main():
    with sync_playwright() as p:
        b = p.chromium.launch(args=['--no-sandbox'])
        pg = b.new_page(viewport={'width': 844, 'height': 390})
        pg.on('console', lambda m: (CONS.append(m.text), ERRS.append('CONSOLE ' + m.text)) if m.type == 'error' else CONS.append(m.text))
        pg.on('pageerror', lambda e: ERRS.append('PAGEERROR ' + str(e)))
        pg.on('response', lambda r: ERRS.append(f'HTTP {r.status} {r.url}') if r.status >= 400 else None)
        try:
            if LIVE or MODE == 'live':
                run_live(pg)
            else:
                if MODE in ('all', 'badge'):
                    run_badge(pg)
                if MODE in ('all', 'layout'):
                    run_layout(pg)
                if MODE in ('all', 'mine'):
                    run_mine(pg)
                if MODE in ('all', 'full'):
                    run_full(pg)
                if MODE in ('all', 'oldsave'):
                    run_oldsave(pg)
                if MODE in ('all', 'badge', 'layout'):
                    run_shots(pg)
                ok('console · 에러 0', not ERRS, ERRS[:3])
        finally:
            b.close()
    if srv:
        srv.terminate()
    bad = [r for r in RESULTS if not r[0]]
    print(f"\n=== {len(RESULTS) - len(bad)}/{len(RESULTS)} PASS ===")
    if bad:
        print('FAILED: ' + ', '.join(r[1] for r in bad))
        sys.exit(1)


main()
