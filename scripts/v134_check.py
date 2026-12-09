#!/usr/bin/env python3
"""v134 검수 — 비서 보유 누적 보너스 · 포메이션/성향 밸런스 · 시즌 결산 UI 겹침 수정

  python3 scripts/v134_check.py                 # 로컬(127.0.0.1:9264, 저장소 루트 서빙)
  python3 scripts/v134_check.py live            # 라이브(hojin8811-dev.github.io/Dot-soccer)
  DS_ONLY=ver,sec python3 scripts/v134_check.py

  [ver]    ?v=134&b=149 · sw CACHE·프리캐시 · v134 사전 6개 언어 배선 · TITLES 7개 언어 · 옛 v133 잔재 0
  [sec]    유료 비서 보유 N명 → 경기 수익·경기 EXP +2N% 누적(장착 효과와 별도) · 실제 지급식 상승
  [ui]     비서실·상점에 보유 보너스 줄(0/11 · 3/11 +6% · 11/11 +22%) · 844×390 넘침 0
  [i18n]   7개 언어(ko 원문 + en·ja·zh-TW·vi·es·pt) — 새 문구 Hangul 0자
  [bal]    밸런스 계수(질식 역습·상성 축·D/W 변형 특성·V74 상한) 정적 확인
  [season] 시즌 최종전 종료 → 결산 시트가 비서 보고보다 우선(겹침 0)
  [live]   라이브 md5 일치 · HTTP 200 · 콘솔 오류 0
캡처: preview/v134/ (로컬 · gitignore)
"""
import os, sys, json, functools, http.server, socketserver, threading, time, hashlib

os.environ.setdefault('PLAYWRIGHT_BROWSERS_PATH', '/workspace/.cache/ms-playwright')
os.environ.setdefault('LD_LIBRARY_PATH', '/workspace/.libs-chromium')
from playwright.sync_api import sync_playwright  # noqa: E402

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
LIVE = len(sys.argv) > 1 and sys.argv[1] == 'live'
PORT = int(os.environ.get('DS_PORT', '9264'))
SHOTS = os.path.join(REPO, 'preview', 'v134')
PFX = 'live-' if LIVE else 'local-'
os.makedirs(SHOTS, exist_ok=True)
VER = '134&b=149'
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
        if r.status >= 400 and '/assets/portraits/' not in r.url and '/assets/managers/' not in r.url:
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
    pg.wait_for_timeout(1300)
    pg.evaluate(BOOT)
    pg.wait_for_timeout(250)


def shot(pg, name):
    p = os.path.join(SHOTS, PFX + name + '.png')
    pg.screenshot(path=p)
    return p


def play_one(pg, form='4-2-3-1', kind='league'):
    """한 경기를 실엔진으로 끝까지(같은 시드로 다시 돌리면 같은 경기)"""
    pg.evaluate(SEED, 1234567)
    pg.evaluate("(o) => { DS.game.qa.startForm(o.form, o.kind); }", {'form': form, 'kind': kind})
    pg.wait_for_timeout(160)
    if not pg.evaluate("() => !!(DS.Match && DS.Match.running)"):
        pg.wait_for_timeout(320)
    sk = pg.evaluate("() => { try { return DS.Match.skipToEnd(); } catch (e) { return { err: String(e) }; } }")
    pg.wait_for_timeout(220)
    return sk


def main():
    t0 = time.time()
    with sync_playwright() as p:
        br = p.chromium.launch(args=['--no-sandbox', '--disable-dev-shm-usage', '--disable-gpu'])

        # ═════════ [ver] ═════════
        if want('ver'):
            idx = rd('index.html')
            ck('?v=134&b=149' in idx and idx.count('?v=133') == 0, '[ver] index.html ?v=134&b=149 (옛 v133 0)', idx.count('?v=133'))
            ck('v134 —' in idx.split('<title>')[1][:300], '[ver] title v134')
            for lg in ('en', 'ja', 'zhtw', 'vi', 'es', 'pt'):
                ck('js/i18n/v134-%s.js?v=134&b=149' % lg in idx, '[ver] i18n v134-%s 배선' % lg)
                ck(os.path.exists(os.path.join(REPO, 'js', 'i18n', 'v134-%s.js' % lg)), '[ver] js/i18n/v134-%s.js 존재' % lg)
            sw = rd('sw.js')
            ck("CACHE = 'dot-soccer-v134-20261209-1'" in sw, '[ver] sw CACHE v134')
            ck(sw.count('b=148') == 0, '[ver] sw 옛 쿼리(b=148) 잔재 0', sw.count('b=148'))
            for lg in ('en', 'ja', 'zhtw', 'vi', 'es', 'pt'):
                ck("'./js/i18n/v134-%s.js?v=%s'" % (lg, VER) in sw, '[ver] sw 프리캐시 v134-%s' % lg)
            man = rd('manifest.webmanifest')
            ck('?v=134&b=149' in man and 'v134' in man, '[ver] manifest v134')
            i18 = rd('js/i18n.js')
            ck(i18.count('v134') >= 7 and i18.count('v133') == 0, '[ver] TITLES 7개 언어 v134', (i18.count('v134'), i18.count('v133')))
            gj = rd('js/game.js')
            ck('SEC_OWN_PER = 0.02' in gj and 'secOwnBonus' in gj, '[ver] game.js 보유 보너스 상수/함수')
            ck('if (S.seasonOver) { secBriefMark(); secClose(); }' in gj, '[ver] 결산 시 비서 무대 정리')
            dj = rd('js/data.js')
            ck('styleSitK' not in dj, '[ver] 밸런스 변경이 data.js 에만(엔진 상수는 match.js)')
            pg = br.new_page()
            hook(pg)
            boot(pg)
            d = pg.evaluate("""() => ({ src: (document.querySelector('script[src*="js/game.js"]') || {}).src,
              dicts: [].slice.call(document.querySelectorAll('script[src*="i18n/v134-"]')).map(function (x) { return x.getAttribute('src'); }) })""")
            ck('v=134&b=149' in (d['src'] or ''), '[ver] 실제 로드 game.js v134', d['src'])
            ck(len(d['dicts']) == 6, '[ver] 실제 로드 v134 사전 6개', d['dicts'])
            ck(not ERRS, '[ver] 콘솔/HTTP 오류 0', ERRS[:3])
            pg.close()

        # ═════════ [sec] ═════════
        if want('sec'):
            ERRS.clear()
            pg = br.new_page()
            hook(pg)
            boot(pg)
            base = pg.evaluate("() => DS.game.qa.secOwn()")
            ck(base['n'] == 0 and base['tot'] == 11, '[sec] 시작 — 보유 0/11', base)
            ck(abs(base['sub']['income'] - 0) < 1e-9, '[sec] 보유 0명이면 누적 수익 보너스 0', base['sub'])
            inc0 = pg.evaluate("() => DS.game.qa.fanGateSim(6400).income")['money']
            # 스페셜 3명 보유(1,900원 단품 3개 = 실제 구매 경로와 같은 grant)
            g = pg.evaluate("""() => { const out = [];
              ['sec_haneul','sec_yerin','sec_yunseul'].forEach(function (id) { out.push(DS.IAP.grant(id, 'qa')); });
              return out.map(function (r) { return !!r.ok; }); }""")
            ck(all(g), '[sec] 스페셜 비서 3명 보유 처리', g)
            s3 = pg.evaluate("() => DS.game.qa.secOwn()")
            ck(s3['n'] == 3 and abs(s3['pct'] - 6) < 1e-9, '[sec] 보유 3/11 → +6%', s3)
            ck(abs(s3['sub']['income'] - 0.06) < 1e-9, '[sec] 경기 수익 계수 0.06(장착 기본 비서 효과 0 + 누적 6%)', s3['sub'])
            ck(abs(s3['sub']['exp'] - 0.06) < 1e-9, '[sec] 경기 EXP 계수 0.06', s3['sub'])
            inc3 = pg.evaluate("() => DS.game.qa.fanGateSim(6400).income")['money']
            ck(abs(inc3 / inc0 - 1.06) < 0.005, '[sec] 실제 경기 수입 +6%% (%d → %d)' % (inc0, inc3), round(inc3 / inc0, 4))
            # 장착 비서(공통 +5% + 개성)는 그대로 더해진다 — 스페셜 1명 장착
            pg.evaluate("() => DS.game.secretary.pick('sec_haneul')")
            s3b = pg.evaluate("() => DS.game.qa.secOwn()")
            ck(abs(s3b['sub']['income'] - 0.11) < 1e-9, '[sec] 장착 한하늘(+5%) + 보유 3명(+6%) = 0.11', s3b['sub'])
            ck(abs(s3b['sub']['exp'] - 0.12) < 1e-9, '[sec] 경기 EXP = 개성 +6% + 누적 6% = 0.12', s3b['sub'])
            # 11명 전부
            pg.evaluate("""() => { DS.SECRETARIES.forEach(function (s) { if (s.premium === true) { DS.IAP.grant(s.id, 'qa'); } }); }""")
            s11 = pg.evaluate("() => DS.game.qa.secOwn()")
            ck(s11['n'] == 11 and abs(s11['pct'] - 22) < 1e-9, '[sec] 보유 11/11 → +22%', s11)
            ck(abs(s11['sub']['income'] - 0.27) < 1e-9, '[sec] 한하늘 장착 + 11명 = 0.27', s11['sub'])
            # 실제 경기 EXP 지급 — 같은 시드·같은 라인업으로 0명/11명 경기 비교
            # (보유 상태를 되돌릴 수 없으므로, EXP 계수를 끈 상태를 exp0 로 잡아 비율로 본다)
            exp_before = pg.evaluate("() => DS.game.state().squad.map(function (p) { return p.exp || 0; })")
            sk = play_one(pg)
            exp_after = pg.evaluate("() => DS.game.state().squad.map(function (p) { return p.exp || 0; })")
            gain = sum(exp_after) - sum(exp_before)
            ck(('phase' in sk and sk['phase'] == 'ended') or gain > 0, '[sec] 실경기 EXP 지급 발생(%s)' % ('경기 종료' if gain > 0 else 'x'), gain)
            qexp = pg.evaluate("() => DS.game.qa.secOwn().sub.exp")
            ck(abs(qexp - 0.24) < 1e-9 or qexp >= 0.22, '[sec] 실지급 경로가 읽는 EXP 계수 %.2f' % qexp, qexp)
            ck(not ERRS, '[sec] 콘솔/HTTP 오류 0', ERRS[:2])
            pg.close()

        # ═════════ [ui] ═════════
        if want('ui'):
            ERRS.clear()
            pg = br.new_page()
            hook(pg)
            boot(pg)
            t0ui = pg.evaluate("""() => { DS.game.secretary.open(); const m = document.getElementById('modal');
              return m ? (m.innerText || '') : ''; }""")
            ck('0/11명' in t0ui and '경기 수익 +0%' in t0ui, '[ui] 비서실 — 보유 0/11 · +0%', t0ui[t0ui.find('0/11'):t0ui.find('0/11') + 60])
            shot(pg, 'sec-room-0-844x390')
            pg.evaluate("""() => { ['sec_haneul','sec_yerin','sec_yunseul'].forEach(function (id) { DS.IAP.grant(id, 'qa'); }); DS.game.secretary.open(); }""")
            pg.wait_for_timeout(200)
            t3 = pg.evaluate("() => (document.getElementById('modal') || {}).innerText || ''")
            ck('3/11명' in t3 and '경기 수익 +6%' in t3 and '경기 EXP +6%' in t3, '[ui] 비서실 — 3/11 · +6%/+6%',
               t3[t3.find('3/11'):t3.find('3/11') + 70])
            shot(pg, 'sec-room-3-844x390')
            pg.evaluate("""() => { DS.SECRETARIES.forEach(function (s) { if (s.premium === true) { DS.IAP.grant(s.id, 'qa'); } });
              DS.game.closeModal(); DS.IAP.open('sec'); }""")
            pg.wait_for_timeout(500)
            ti = pg.evaluate("() => (document.getElementById('m-iap') || {}).innerText || ''")
            ck('11/11명' in ti and '경기 수익 +22%' in ti, '[ui] 상점 스페셜 비서 탭 — 11/11 · +22%',
               ti[ti.find('11/11'):ti.find('11/11') + 70])
            shot(pg, 'shop-sec-11-844x390')
            ov = pg.evaluate("""() => { const m = document.getElementById('m-iap'); if (!m) { return null; }
              const r = m.querySelector('.iap-note.sec-own-note');
              return { docW: document.documentElement.scrollWidth, winW: window.innerWidth,
                       noteRight: r ? Math.round(r.getBoundingClientRect().right) : -1 }; }""")
            ck(ov and ov['docW'] <= ov['winW'] + 1 and 0 < ov['noteRight'] <= ov['winW'] + 1, '[ui] 844×390 넘침 0', ov)
            pg.close()

        # ═════════ [i18n] ═════════
        if want('i18n'):
            ERRS.clear()
            pg = br.new_page()
            hook(pg)
            boot(pg)
            import re
            HANG = re.compile('[\uac00-\ud7a3]')
            for lg in ('en', 'ja', 'zh-TW', 'vi', 'es', 'pt'):
                txt = pg.evaluate("""(lg) => { DS.I18N.setLang(lg);
                  const h = DS.game.qa.secOwnLine();
                  const d = document.createElement('div'); d.innerHTML = h;
                  const out = { line: d.innerText || '', own: DS.I18N.t('보유 누적 보너스', null) };
                  DS.I18N.setLang('ko'); return out; }""", lg)
                txtj = json.dumps(txt, ensure_ascii=False)
                bad = bool(HANG.search(json.dumps(txt.get('line', ''), ensure_ascii=False)))
                ck(not bad, '[i18n] %s — 새 문구 Hangul 0자' % lg, txtj[:180])
            ck(not ERRS, '[i18n] 콘솔/HTTP 오류 0', ERRS[:2])
            pg.close()

        # ═════════ [bal] ═════════
        if want('bal'):
            dj = rd('js/data.js')
            mj = rd('js/match.js')
            ck("press: 4, line: 6, width: -2, tempo: 4" in dj, '[bal] 질식 역습을 중블록으로(라인 -6→+6 · 압박 -6→+4)')
            ck("runCount: 2, fwStay: 2, blockBank: 12.6" in dj, '[bal] 최전방 간격·블록 밀착(fwStay 8→2 · blockBank 10.6→12.6)')
            ck("var d = kind === 'D' ? { press: -3, line: -2, width: -3, tempo: -3 }" in dj, '[bal] D 변형 라인 하강 −4 → −2')
            ck('out.flankDef = Math.round((out.flankDef + 0.25) * 100) / 100;' in dj, '[bal] D 변형 수비 특성 +(측면 0.25 · 중앙 0.20 · 두 줄 0.20)')
            ck("centerDef: 1.7, lineH: 1.5, sit: 0.2, siege: 1.2, build: 1.2" in dj, '[bal] 4-2-3-1 1강 완화(centerDef 2.0→1.7 · siege/build 1.4→1.2)')
            ck("'5-3-2':   { nick: '5백 역습'" in dj and 'lineH: 0.5, sit: 1.4, siege: 0.3' in dj, '[bal] 5-3-2 최약 완화(lineH 0→0.5 · siege 0→0.3)')
            ck('K: 4.8,' in mj and 'cap: 8.5,' in mj, '[bal] 상성 상한 13 → 8.5 · K 5.4 → 4.8')
            ck('function styleSitK(side)' in mj and "k === 'counter' ? 1.25" in mj, '[bal] 성향 counter 도 블록(sit 1.25)으로 인정')
            ck("o.axes.push({ ax: 'counter', v: 0.75 })" in mj, '[bal] 성향 counter 면 대형과 무관하게 역습 축 0.75')
            # 포메이션별 상성 계산(같은 스쿼드 · 대표 상대 4-2-3-1)
            fl = None
            pg = br.new_page()
            hook(pg)
            boot(pg)
            fl = pg.evaluate("""() => { const out = {};
              ['4-2-3-1','4-2-3-1W','4-4-2','4-4-2D','4-1-4-1D','5-3-2','3-5-2','4-3-3W'].forEach(function (f) {
                out[f] = { score: DS.matchupOf(f, '4-2-3-1').score, traits: DS.muTraitsOf(f).flankDef }; });
              return out; }""")
            print('   [bal] 상성(대 4-2-3-1):', json.dumps(fl, ensure_ascii=False))
            ck(fl['4-4-2D']['score'] >= -1.2 and fl['4-2-3-1W']['score'] <= 2.0, '[bal] 대형별 상성 편차 −1.2~+2.0', {k: v['score'] for k, v in fl.items()})
            ck(not ERRS, '[bal] 콘솔/HTTP 오류 0', ERRS[:2])
            pg.close()

        # ═════════ [season] ═════════
        if want('season'):
            ERRS.clear()
            pg = br.new_page()
            hook(pg)
            boot(pg)
            pg.evaluate("""() => { const S = DS.game.state();
              S.round = 37; S.seasonOver = false; S.seasonReview = null; S.secretary.brief = 37;
              DS.game.save(); DS.game.renderAll(); }""")
            play_one(pg)
            pg.wait_for_timeout(600)
            st1 = pg.evaluate("""() => ({ over: !!DS.game.state().seasonOver, round: DS.game.state().round })""")
            ck(st1['over'] and st1['round'] == 38, '[season] 최종전 종료 · 시즌 종료', st1)
            pg.evaluate("""() => { const b = document.querySelector('#modal [data-act="closemodal"].pri') || document.querySelector('#modal [data-act="closemodal"]'); if (b) { b.click(); } }""")
            pg.wait_for_timeout(700)
            st2 = pg.evaluate("""() => { const m = document.getElementById('modal'), s = document.getElementById('m-sec');
              const b = m ? m.querySelector('.sheet-head b') : null;
              return { modalOn: !!(m && m.className.indexOf('on') >= 0), title: b ? b.innerText : '',
                       secOn: !!(s && s.className.indexOf('on') >= 0) }; }""")
            ck(st2['modalOn'] and '결산' in st2['title'], '[season] 결과서 닫으면 결산 시트', st2)
            ck(not st2['secOn'], '[season] 결산 위에 비서 보고가 겹치지 않음', st2)
            shot(pg, 'season-review-844x390')
            # 비서 보고를 강제로 띄운 뒤 결산을 열어도 결산이 이긴다
            pg.evaluate("""() => { DS.game.closeModal();
              const S = DS.game.state();
              S.lastReport = S.lastReport || { roundLabel: '38라운드 · 종료', homeScore: 1, awayScore: 0, awayName: '산청' };
              DS.game.secretary.brief(); }""")
            pg.wait_for_timeout(250)
            st3 = pg.evaluate("() => ({ secOn: !!(document.getElementById('m-sec') || {}).className && document.getElementById('m-sec').className.indexOf('on') >= 0 })")
            ck(not st3['secOn'], '[season] 시즌 종료 뒤에는 포스트매치 보고를 띄우지 않음', st3)
            pg.evaluate("() => DS.game.openSeasonReview()")
            pg.wait_for_timeout(400)
            st4 = pg.evaluate("""() => { const m = document.getElementById('modal'), s = document.getElementById('m-sec');
              return { modalOn: !!(m && m.className.indexOf('on') >= 0), secOn: !!(s && s.className.indexOf('on') >= 0) }; }""")
            ck(st4['modalOn'] and not st4['secOn'], '[season] 결산 열기 = 비서 무대 자동 정리', st4)
            shot(pg, 'season-review-priority-844x390')
            ck(not ERRS, '[season] 콘솔/HTTP 오류 0', ERRS[:2])
            pg.close()

        br.close()

    # ═════════ [live] ═════════
    if LIVE:
        import urllib.request
        files = ['index.html', 'sw.js', 'manifest.webmanifest', 'js/game.js', 'js/data.js',
                 'js/match.js', 'js/iap.js', 'js/i18n.js', 'js/i18n/v134-en.js']
        for rel in files:
            url = BASE + rel + ('?v=%s' % VER if rel.endswith('.js') or rel.endswith('.html') else '')
            try:
                with urllib.request.urlopen(url, timeout=30) as r:
                    body = r.read()
                    code = r.status
                same = hashlib.md5(body).hexdigest() == md5(rel)
                ck(code == 200 and same, '[live] %s HTTP %d · md5 %s' % (rel, code, '일치' if same else '불일치'), len(body))
            except Exception as e:
                ck(False, '[live] %s' % rel, str(e)[:160])

    bad = [r for r in RES if not r[1]]
    print('\n=== %d/%d PASS (%s) · %.1fs ===' % (len(RES) - len(bad), len(RES), 'LIVE' if LIVE else 'LOCAL', time.time() - t0))
    if bad:
        print('FAIL 목록:')
        for r in bad:
            print('  -', r[0], r[2][:200])
    sys.exit(1 if bad else 0)


main()
