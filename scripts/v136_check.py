#!/usr/bin/env python3
"""v136 검수 — 동(브론즈) 등급 색상 파랑 통일 · 마이팀 벤치 얼굴 32px

  python3 scripts/v136_check.py                # 로컬(127.0.0.1:9266, 저장소 루트 서빙)
  python3 scripts/v136_check.py live           # 라이브(hojin8811-dev.github.io/Dot-soccer)
  DS_ONLY=ver,rar,bench,reg python3 scripts/v136_check.py

  [ver]  ?v=136&b=151 · sw CACHE dot-soccer-v136-20261209-1 · 옛 v135 캐시버스터 0 · title/desc v136
  [rar]  DS.RARITY.dong.color #3478c6 · light #bad6ff · 금(#c1911b/#ffe7a4) 불변
         전술판 .tok.r-dong .ring 테두리 rgb(52,120,198) · 금 링 rgb(217,164,39) 그대로
         옛 동색 하드코딩(#a86a26/#b8792f/#e7c191/#cd7f32) 0건 · 등급 배지 .tier.t-dong 파랑 그라데이션
  [bench] 844×390 · 740×360 · 915×412 — 벤치 얼굴 32px(≤380px 화면 30px) · 벤치/전술판 넘침 0
         벤치 카드 하단 ≤ 화면 하단 · 전술판 토큰 이름이 전술판 밖으로 잘리지 않음
  [reg]  리그 1경기 완주 · 콘솔 오류 0 · 감독실/클럽 명부 렌더 콘솔 오류 0
캡처: preview/v136/ (로컬 · gitignore)
"""
import os, sys, json, functools, http.server, socketserver, threading, time, re

os.environ.setdefault('PLAYWRIGHT_BROWSERS_PATH', '/workspace/.cache/ms-playwright')
os.environ.setdefault('LD_LIBRARY_PATH', '/workspace/.libs-chromium')
from playwright.sync_api import sync_playwright  # noqa: E402

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
LIVE = len(sys.argv) > 1 and sys.argv[1] == 'live'
PORT = int(os.environ.get('DS_PORT', '9266'))
SHOTS = os.path.join(REPO, 'preview', 'v136')
PFX = 'live-' if LIVE else 'local-'
os.makedirs(SHOTS, exist_ok=True)
VER = '136&b=151'
Q = '?v=%s&notitle=1&noopening=1' % VER
BASE = 'https://hojin8811-dev.github.io/Dot-soccer/' if LIVE else 'http://127.0.0.1:%d/' % PORT
RES, ERRS = [], []
ONLY = [s for s in os.environ.get('DS_ONLY', '').split(',') if s]

if not LIVE:
    class _H(http.server.SimpleHTTPRequestHandler):
        def log_message(self, *a):
            pass
    socketserver.TCPServer.allow_reuse_address = True
    _srv = socketserver.TCPServer(('127.0.0.1', PORT), functools.partial(_H, directory=REPO))
    threading.Thread(target=_srv.serve_forever, daemon=True).start()


def ck(ok, name, detail=''):
    RES.append((name, bool(ok), str(detail)))
    print(('PASS ' if ok else 'FAIL ') + str(name) + (('  [' + str(detail)[:300] + ']') if detail != '' else ''), flush=True)


def want(sec):
    return (not ONLY) or (sec in ONLY)


def rd(rel):
    return open(os.path.join(REPO, rel), encoding='utf-8').read()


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
        if r.status >= 400:
            ERRS.append('http%d %s' % (r.status, r.url))
    pg.on('response', _resp)


BOOT = """() => { localStorage.clear();
  if (DS.I18N && DS.I18N.lang !== 'ko') { DS.I18N.setLang('ko'); }
  DS.game.defaultState();
  const S = DS.game.state();
  S.tut = { done: true, step: 0, runs: 1 };
  S.secretary.tut.done = true; S.secretary.found = true; S.secretary.mgrPick = true; S.secretary.draft = true;
  S.guide = { done: {}, open: false, hidden: true, tips: true };
  S.totals.matches = 9; S.money = 250000; S.condition = 95; S.fans = 6400;
  S.events = { pending: null, log: [] }; S.retireAsk = [];
  try { localStorage.setItem('dot-soccer-v135-legend-got', '1'); } catch (eLS) {}
  if (S.openLegend) { S.openLegend = S.openLegend || null; }
  DS.game.admin.set(true);
  DS.game.save(); DS.game.renderAll(); DS.game.closeModal();
  const m = document.getElementById('m-sec'); if (m) { m.classList.remove('on'); m.innerHTML = ''; }
  document.body.classList.remove('sec-open');
  return true; }"""

SEED = """(s) => { window.__s = s; Math.random = function () {
  window.__s = (window.__s * 1103515245 + 12345) % 2147483648; return window.__s / 2147483648; }; return true; }"""


def boot(pg, w=844, h=390):
    pg.set_viewport_size({'width': w, 'height': h})
    pg.goto(BASE + 'index.html' + Q)
    pg.wait_for_timeout(700)
    pg.evaluate("""async () => { try {
      const rs = await navigator.serviceWorker.getRegistrations(); for (const r of rs) { await r.unregister(); }
      const ks = await caches.keys(); for (const k of ks) { await caches.delete(k); }
    } catch (e) {} return true; }""")
    pg.goto(BASE + 'index.html' + Q)
    pg.wait_for_timeout(1400)
    pg.evaluate(BOOT)
    pg.wait_for_timeout(300)


def shot(pg, name):
    p = os.path.join(SHOTS, PFX + name + '.png')
    pg.screenshot(path=p)
    return p


# ── 마이팀 화면 계측 ─────────────────────────────────────────────
MEAS = """() => {
  const q = (s) => document.querySelector(s);
  const box = (el) => { if (!el) return null; const b = el.getBoundingClientRect();
    return {t:+b.top.toFixed(1), b:+b.bottom.toFixed(1), l:+b.left.toFixed(1), r:+b.right.toFixed(1), w:+b.width.toFixed(1), h:+b.height.toFixed(1)}; };
  const cs = (el, p) => el ? getComputedStyle(el)[p] : null;
  const scr = q('#screen-squad'), left = q('.sq-left'), pitch = q('.sq-pitch'), bench = q('.sq-bench');
  const ph = q('.sq-bench .pcard .ph'), ring0 = q('.sq-pitch .tok .ring');
  const toks = Array.from(document.querySelectorAll('.sq-pitch .tok .nm')).map(n => n.getBoundingClientRect().bottom);
  const cards = Array.from(document.querySelectorAll('.sq-bench .pcard')).map(box);
  const rings = Array.from(document.querySelectorAll('.sq-pitch .tok')).map(t => {
    const r = t.querySelector('.ring'); return r ? { cls: t.className.replace(/tok ?/, ''), bc: getComputedStyle(r).borderColor } : null; }).filter(Boolean);
  const tags = Array.from(document.querySelectorAll('.tier')).map(t => ({ cls: t.className, bg: getComputedStyle(t).backgroundImage }));
  return {
    vw: innerWidth, vh: innerHeight,
    screen: box(scr), left: box(left), pitch: box(pitch), bench: box(bench),
    benchH: bench ? bench.getBoundingClientRect().height : null,
    benchOverflowY: bench ? bench.scrollHeight - bench.clientHeight : null,
    benchOverflowX: bench ? bench.scrollWidth - bench.clientWidth : null,
    leftOverflowY: left ? left.scrollHeight - left.clientHeight : null,
    docOverflowY: document.documentElement.scrollHeight - innerHeight,
    phW: ph ? cs(ph, 'width') : null, phH: ph ? cs(ph, 'height') : null, phBW: ph ? cs(ph, 'borderWidth') : null,
    phBox: box(ph),
    ring: ring0 ? { w: cs(ring0, 'width'), h: cs(ring0, 'height'), bc: cs(ring0, 'borderColor') } : null,
    rings: rings,
    lowestNameBottom: toks.length ? Math.max.apply(null, toks) : null,
    cardMinH: cards.length ? Math.min.apply(null, cards.map(c => c.h)) : null,
    cardMaxBottom: cards.length ? Math.max.apply(null, cards.map(c => c.b)) : null,
    tier: tags,
    rar: (window.DS && DS.RARITY) ? { dong: DS.RARITY.dong.color + '/' + DS.RARITY.dong.light,
      geum: DS.RARITY.geum.color + '/' + DS.RARITY.geum.light } : null
  };
}"""


def play_one(pg, form='4-2-3-1', kind='league'):
    pg.evaluate(SEED, 1234567)
    pg.evaluate("(o) => { DS.game.qa.startForm(o.form, o.kind); }", {'form': form, 'kind': kind})
    pg.wait_for_timeout(200)
    sk = pg.evaluate("() => { try { return DS.Match.skipToEnd(); } catch (e) { return { err: String(e) }; } }")
    pg.wait_for_timeout(320)
    return sk


OLD_BRONZE = ['#a86a26', '#b8792f', '#e7c191', '#cd7f32']


def main():
    t0 = time.time()

    # ═════════ [ver] ═════════
    if want('ver'):
        idx = rd('index.html')
        ck('?v=136&b=151' in idx and '?v=135&b=' not in idx, '[ver] index.html ?v=136&b=151 (옛 v135 0)', idx.count('?v=135'))
        ck('꼬마일레븐 FC v136' in idx.split('<title>')[1][:600], '[ver] title v136')
        ck('동(브론즈) 등급 색상을 청동에서 파랑' in idx, '[ver] description v136')
        sw = rd('sw.js')
        ck("dot-soccer-v136-20261209-1" in sw and 'dot-soccer-v135' not in sw, '[ver] sw CACHE v136')
        ck("'./css/style.css?v=136&b=151'" in sw and "'./js/data.js?v=136&b=151'" in sw, '[ver] sw 프리캐시 v136')
        stale = []
        for rel in ('index.html', 'sw.js'):
            stale += [rel] if '?v=135&b=' in rd(rel) else []
        ck(not stale, '[ver] 옛 캐시버스터 잔재 0', stale)

    # ═════════ [rar] ═════════
    if want('rar'):
        datajs = rd('js/data.js')
        ck("color: '#3478c6', light: '#bad6ff'" in datajs, '[rar] data.js 동 = #3478c6 / #bad6ff')
        ck("geum:   { key: 'geum',   name: '금',     en: 'GOLD',   color: '#c1911b', light: '#ffe7a4'" in datajs,
           '[rar] 금 등급 색 불변')
        hits = []
        for rel in ('css/style.css', 'js/data.js', 'index.html'):
            t = rd(rel).lower()
            hits += [(rel, h) for h in OLD_BRONZE if h in t]
        ck(not hits, '[rar] 옛 동색 하드코딩 0', hits)
        css = rd('css/style.css')
        ck('.tok.r-dong .ring { border-color: #3478c6; }' in css, '[rar] 전술판 동 링 = #3478c6')
        ck('#b8792f' not in css.lower(), '[rar] 옛 링 색(#b8792f) 0')
        zone = [z for z in re.findall(r'\.tier\.t-dong[^{]*\{[^}]*\}', css) if 'background' in z]
        ck(len(zone) >= 3 and not any(h in z for z in zone for h in ('#e8c39a', '#b07a34', '#7d4f16', '#d8b184', '#9a6524', '#c08d52')),
           '[rar] 등급 배지 t-dong 청동 그라데이션 0', len(zone))
        ck(all(('#bad6ff' in z or '#3a7fc9' in z or '#3478c6' in z or '#2a66ad' in z or '#7fabd6' in z) for z in zone),
           '[rar] 등급 배지 t-dong 파랑 그라데이션', zone[:2])

    # ═════════ [youth] 유소년 승격 1명 · [au] 오디션 = 이적시장 창 ═════════
    if want('youth') or want('au'):
        gj = rd('js/game.js')
        ck('var YOUTH_PROMO_MAX = 1;' in gj, '[youth] YOUTH_PROMO_MAX = 1', gj.count('var YOUTH_PROMO_MAX'))
        ck('한 시즌 <b>최대 1명</b>' in gj, '[youth] 백과사전 문구 \'한 시즌 최대 1명\'')
        ck('S.round % 5' not in gj, '[au] 5라운드 주기 게이팅 0', gj.count('% 5'))
        ck('function auditionDue()' in gj and 'a.win !== mktWindowKey()' in gj, '[au] 창 키 기준 개장 판정')
        ck("a.win = mktWindowKey();" in gj, '[au] 개최 시 창 키 기록')

        with sync_playwright() as p:
            br = p.chromium.launch(args=['--no-sandbox', '--disable-dev-shm-usage', '--disable-gpu'])
            pg = br.new_page(viewport={'width': 844, 'height': 390}, device_scale_factor=2)
            hook(pg)
            boot(pg, 844, 390)
            pg.evaluate("() => DS.game.setTab('club')")
            pg.wait_for_timeout(400)
            pg.click("[data-hub='club:youth']")
            pg.wait_for_timeout(600)
            tA = pg.inner_text('#modal')
            pg.evaluate("""() => { const b = Array.from(document.querySelectorAll('#modal .btn')).filter(x => x.textContent.indexOf('1군 승격') >= 0)[0];
              if (b) { b.scrollIntoView({ block: 'center' }); } return !!b; }""")
            pg.wait_for_timeout(300)
            shot(pg, 'youth-promo-844x390')
            if want('youth'):
                ck('1군 승격 (1명 남음)' in tA, '[youth] 승격 버튼 1명 남음', tA[-260:])
                ck('승격 0/1' in tA, '[youth] 아카데미 머리 \'승격 0/1\'', tA[:200])
            if want('au'):
                ck('오늘 개장' in tA and '여름 이적시장' in tA, '[au] 시즌 시작 여름 창 = 오늘 개장', tA[-300:])
                pg.evaluate("""() => { const h = Array.from(document.querySelectorAll('#modal .card-head b')).filter(x => x.textContent.indexOf('유소년 스카우트 오디션') >= 0)[0];
                  if (h) { h.closest('.card').scrollIntoView({ block: 'center' }); } return !!h; }""")
                pg.wait_for_timeout(300)
                shot(pg, 'youth-audition-open-844x390')
                pg.click("[data-act='auditionroll']")
                pg.wait_for_timeout(500)
                n = pg.eval_on_selector_all('.aud-row', 'els => els.length')
                ck(n == 3, '[au] 오디션 후보 3명', n)
                shot(pg, 'youth-audition-cands-844x390')
                pg.click("[data-act='auditionpick']")
                pg.wait_for_timeout(500)
                tp = pg.inner_text('#modal')
                ck('아카데미로 데려왔습니다' in tp and '다음 오디션' in tp, '[au] 지명 뒤 다음 오디션 안내', tp[-220:])
                # 같은 창에서 라운드가 흘러도 재개최 없음
                pg.evaluate("() => { DS.game.state().round = 2; }")
                pg.evaluate("() => DS.game.closeModal()")
                pg.evaluate("() => { DS.game.setTab('home'); DS.game.setTab('club'); }")
                pg.wait_for_timeout(400)
                pg.click("[data-hub='club:youth']")
                pg.wait_for_timeout(500)
                t3 = pg.inner_text('#modal')
                ck('아카데미로 데려왔습니다' in t3, '[au] 같은 창(여름) 재개최 없음', t3[-200:])
                # 마감 기간(R11)
                pg.evaluate("() => { DS.game.state().v42.audition = { round: 0, win: '', cands: [], picked: null }; DS.game.state().round = 10; }")
                pg.evaluate("() => DS.game.closeModal()")
                pg.evaluate("() => { DS.game.setTab('home'); DS.game.setTab('club'); }")
                pg.wait_for_timeout(400)
                pg.click("[data-hub='club:youth']")
                pg.wait_for_timeout(500)
                t4 = pg.inner_text('#modal')
                ck('오디션은 여름(1~4R)·겨울(19~22R) 이적시장 기간에 열립니다' in t4, '[au] 마감 기간 안내 문구', t4[-300:])
                shot(pg, 'youth-audition-closed-844x390')
                # 겨울 창(R19)
                pg.evaluate("() => { DS.game.state().round = 18; }")
                pg.evaluate("() => DS.game.closeModal()")
                pg.evaluate("() => { DS.game.setTab('home'); DS.game.setTab('club'); }")
                pg.wait_for_timeout(400)
                pg.click("[data-hub='club:youth']")
                pg.wait_for_timeout(500)
                t5 = pg.inner_text('#modal')
                ck('오늘 개장' in t5 and '겨울 이적시장' in t5, '[au] 겨울 창 재개장', t5[-300:])
                shot(pg, 'youth-audition-winter-844x390')
            pg.close()

            if want('au'):
                # 경기 뒤 자동 개최 (여름 창)
                pg2 = br.new_page(viewport={'width': 844, 'height': 390}, device_scale_factor=2)
                hook(pg2)
                boot(pg2, 844, 390)
                sk = play_one(pg2)
                pg2.wait_for_timeout(300)
                a = pg2.evaluate("() => { const v = DS.game.state().v42; return { round: DS.game.state().round, win: v.audition.win, n: v.audition.cands.length, ids: v.audition.cands.map(c => c.id) }; }")
                ck(a['n'] == 3 and a['win'].endswith('_summer'), '[au] 리그 1경기 뒤 여름 오디션 자동 개최', a)
                pg2.evaluate("() => DS.game.closeModal()")
                play_one(pg2, '4-2-3-1', 'league')
                pg2.wait_for_timeout(300)
                b = pg2.evaluate("() => { const v = DS.game.state().v42; return { round: DS.game.state().round, win: v.audition.win, ids: v.audition.cands.map(c => c.id) }; }")
                ck(b['ids'] == a['ids'], '[au] 같은 창 2경기째 재추첨 없음', [a['ids'][:2], b['ids'][:2]])
                pg2.close()
            br.close()

    # ═════════ [bench] ═════════
    if want('bench') or want('rar') or not ONLY:
        with sync_playwright() as p:
            br = p.chromium.launch(args=['--no-sandbox', '--disable-dev-shm-usage', '--disable-gpu'])
            for (w, h) in ((844, 390), (740, 360), (915, 412)):
                pg = br.new_page(viewport={'width': w, 'height': h}, device_scale_factor=2)
                hook(pg)
                boot(pg, w, h)
                pg.evaluate("() => { DS.game.setTab('squad'); }")
                pg.wait_for_timeout(600)
                m = pg.evaluate(MEAS)
                tag = '%dx%d' % (w, h)
                print('  · bench %s — ph %s / bench %s / pitch %s / nameBottom %s' %
                      (tag, m['phH'], m['benchH'], m['pitch']['h'] if m['pitch'] else None, m['lowestNameBottom']))
                if want('rar'):
                    ck(m['rar'] == {'dong': '#3478c6/#bad6ff', 'geum': '#c1911b/#ffe7a4'}, '[rar] %s RARITY 런타임 값' % tag, m['rar'])
                    dongRings = {r['bc'] for r in m['rings'] if r['cls'].startswith('r-dong')}
                    ck(dongRings == {'rgb(52, 120, 198)'}, '[rar] %s 동 링 렌더 파랑' % tag, dongRings)
                    ck(all('58, 191' not in r['bc'] and '184, 121' not in r['bc'] for r in m['rings']),
                       '[rar] %s 청동 링 잔재 0' % tag, m['rings'][:3])
                    ck(m['ring']['w'] == '32px' and m['phH'] in ('32px', '30px'), '[rar] %s 선발 원 32px · 벤치 얼굴 %s' % (tag, m['phH']))
                if want('bench'):
                    minPh = 32 if h > 380 else 30
                    ck(m['phH'] == '%dpx' % minPh and m['phW'] == '%dpx' % minPh,
                       '[bench] %s 벤치 얼굴 %dpx' % (tag, minPh), m['phH'])
                    ck(m['phBW'] == '2px', '[bench] %s 벤치 얼굴 테두리 2px' % tag, m['phBW'])
                    ck(m['bench']['b'] <= m['screen']['b'] + 0.5, '[bench] %s 벤치 하단이 화면 안' % tag,
                       [m['bench']['b'], m['screen']['b']])
                    ck(m['cardMaxBottom'] <= m['bench']['b'] + 0.5, '[bench] %s 벤치 카드 잘림 0' % tag,
                       [m['cardMaxBottom'], m['bench']['b']])
                    ck(m['leftOverflowY'] == 0 and m['benchOverflowY'] == 0, '[bench] %s 좌측 열·벤치 세로 넘침 0' % tag,
                       [m['leftOverflowY'], m['benchOverflowY']])
                    ck(m['docOverflowY'] == 0, '[bench] %s 문서 세로 넘침 0' % tag, m['docOverflowY'])
                    ck(m['lowestNameBottom'] <= m['pitch']['b'] + 0.5, '[bench] %s 전술판 토큰 이름 잘림 0' % tag,
                       [m['lowestNameBottom'], m['pitch']['b']])
                    ck(m['pitch']['h'] >= 150, '[bench] %s 전술판 높이 %s' % (tag, m['pitch']['h']))
                    ck(m['benchH'] >= 64 and m['benchH'] <= 92, '[bench] %s 벤치 블록 높이 %s' % (tag, m['benchH']), m['benchH'])
                if (w, h) == (844, 390):
                    shot(pg, 'squad-844x390')
                    for k, nm in (('tac', 'squad-tac'), ('deck', 'squad-deck'), ('team', 'squad-team')):
                        pg.evaluate("(k) => { const b = document.querySelector('.sq-pane-b[data-k=\"' + k + '\"]'); if (b) b.click(); }", k)
                        pg.wait_for_timeout(400)
                        shot(pg, '%s-844x390' % nm)
                elif (w, h) == (740, 360):
                    shot(pg, 'squad-740x360')
                else:
                    shot(pg, 'squad-915x412')
                pg.close()

            # ── 등급 4색이 함께 보이는 화면: 클럽 1군 명부(+ 등급 배지) · 감독실 ──
            pg = br.new_page(viewport={'width': 844, 'height': 390}, device_scale_factor=2)
            hook(pg)
            boot(pg, 844, 390)
            pg.evaluate("""() => {
              const S = DS.game.state();
              ['eun', 'geum', 'legend'].forEach(r => {
                const p = DS.makePlayer({ pos: 'CM', rarity: r, age: 24 });
                if (p) { p.name = '검수' + DS.RARITY[r].name; S.squad.push(p); }
              });
              DS.game.save(); DS.game.renderAll(); DS.game.setTab('club');
            }""")
            pg.wait_for_timeout(500)
            pg.click("[data-hub='club:medical']")
            pg.wait_for_timeout(700)
            pg.evaluate("""() => { const hs = Array.from(document.querySelectorAll('#modal .card-head b'));
              const h = hs.filter(x => x.textContent.indexOf('1군 선수단') >= 0)[0];
              if (h) { h.closest('.card').scrollIntoView({ block: 'start' }); }
              return !!h; }""")
            pg.wait_for_timeout(400)
            shot(pg, 'roster-grades-844x390')
            tiers = pg.evaluate("""() => Array.from(document.querySelectorAll('#modal .rs-nm .tier')).map(t => ({ c: t.className, b: getComputedStyle(t).backgroundImage }))""")
            ck(len(tiers) >= 4, '[rar] 클럽 명부 등급 배지 4종 이상', len(tiers))
            dongbg = [t['b'] for t in tiers if 't-dong' in t['c']]
            geumbg = [t['b'] for t in tiers if 't-geum' in t['c']]
            ck(bool(dongbg) and all(('156, 200, 244' in b or '58, 127, 201' in b or '22, 65, 111' in b or '127, 171, 214' in b or '42, 102, 173' in b or '14, 49, 89' in b) for b in dongbg),
               '[rar] 명부 동 배지 파랑 그라데이션', dongbg[:1])
            ck(bool(geumbg) and all(('255, 244, 196' in b or '232, 191, 73' in b or '166, 124, 17' in b) for b in geumbg),
               '[rar] 명부 금 배지 노랑 그대로', geumbg[:1])
            pg.evaluate("() => DS.game.closeModal()")
            pg.evaluate("() => DS.game.setTab('squad')")
            pg.wait_for_timeout(400)
            pg.click("[data-act='mgrmodal']")
            pg.wait_for_timeout(600)
            shot(pg, 'mgr-room-844x390')
            mgr = pg.evaluate("""() => {
              const rows = Array.from(document.querySelectorAll('#modal .mrow-side')).map(c => ({ t: c.textContent.trim().slice(0, 6), col: getComputedStyle(c).color }));
              const chips = Array.from(document.querySelectorAll('#modal .chip')).map(c => ({ t: c.textContent.trim(), col: getComputedStyle(c).color }));
              return { rows: rows, chips: chips.slice(0, 6), n: rows.length }; }""")
            ck(any(r['t'].startswith('동') and r['col'] == 'rgb(52, 120, 198)' for r in mgr['rows']),
               '[rar] 감독실 동 감독 글자색 파랑', mgr['rows'][:3])
            ck(mgr['n'] > 0 and len(mgr['chips']) > 0, '[rar] 감독실 등급 표시 렌더', mgr['chips'][:3])
            pg.close()

            # ── [reg] 리그 1경기 완주 ──
            if want('reg'):
                pg = br.new_page(viewport={'width': 844, 'height': 390}, device_scale_factor=2)
                hook(pg)
                boot(pg, 844, 390)
                sk = play_one(pg)
                ck(isinstance(sk, dict) and sk.get('home') is not None and not sk.get('err'), '[reg] 리그 1경기 완주', sk)
                pg.wait_for_timeout(300)
                pg.evaluate("() => DS.game.closeModal()")
                pg.evaluate("() => DS.game.setTab('squad')")
                pg.wait_for_timeout(400)
                shot(pg, 'reg-after-match-844x390')
                pg.close()
            ck(not ERRS, '[reg] 콘솔·HTTP 오류 0', ERRS[:6])
            br.close()

    ok = sum(1 for _, o, _ in RES if o)
    print('\n%d/%d PASS  (%.1fs)' % (ok, len(RES), time.time() - t0), flush=True)
    fails = [n for n, o, _ in RES if not o]
    if fails:
        print('FAILED:', fails, flush=True)
    return 0 if ok == len(RES) else 1


sys.exit(main())
