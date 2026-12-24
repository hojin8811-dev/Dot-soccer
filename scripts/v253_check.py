#!/usr/bin/env python3
"""v253 — 감사 H3(첫 경기까지 게이트/드래프트 스킵) + 허브 보조 정보 가독성 검증.

H3 전(실측 17클릭): 타이틀1·국가1·창단완료1·감독1·카드뒤집기5·뽑기끝내기1·
  확인1·브리핑듣기1·오프닝건너뛰기1·브리핑시작1·선물2·킥오프1.
H3 후: [전부 뒤집기] 1클릭(-4) + 완료 화면에 브리핑 본문 합쳐 [시작](-1) = 12클릭.
  오프닝(호진님 지시: 창단 후)·오픈 선물(첫 시작 즉시)은 의도된 연출이라 유지.
허브: 844x390 보조 텍스트 최소 6.5px -> 8.5px(아이콘 제외), 잘림 0, 가로 넘침 0.
"""
import os, json, functools, http.server, socketserver, threading
from playwright.sync_api import sync_playwright
HERE = os.path.dirname(os.path.abspath(__file__)); REPO = os.path.dirname(HERE)
PORT = int(os.environ.get('DS_PORT', '9853')); BASE = 'http://127.0.0.1:%d/' % PORT
KEY = 'dot-soccer-v3-save'
class HX(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a): pass

def static_checks():
    out = {}
    for f in ('index.html', 'sw.js', 'manifest.webmanifest'):
        s = open(os.path.join(REPO, f), encoding='utf-8').read()
        assert 'v=253&b=285' in s and 'v=252' not in s, f
    game = open(os.path.join(REPO, 'js/game.js'), encoding='utf-8').read()
    for needle in ('fddflipall', 'fdDraftFlipAll', "act === 'fdstart'", 'secTutDef()[0].b'):
        assert needle in game, needle
    assert 'data-act="fdbrief"' not in game  # 완료 화면은 [시작]으로 합쳐짐
    bundle = open(os.path.join(REPO, 'css/bundle.css'), encoding='utf-8').read()
    assert 'v253 (감사 H3 후속)' in bundle and 'lbp-scout .lbp-form { font-size: 8.5px; max-width: 48%; }' in bundle
    en = open(os.path.join(REPO, 'js/i18n/v253-en.js'), encoding='utf-8').read()
    assert "'전부 뒤집기': 'Flip all'" in en
    out['static'] = 'ok'
    return out

def click(pg, clicks, sel, label, wait=650):
    el = pg.wait_for_selector(sel, timeout=8000)
    el.click(); clicks.append(label); pg.wait_for_timeout(wait)

def walk_to_draft(pg, clicks):
    pg.goto(BASE, wait_until='load'); pg.wait_for_timeout(2200)
    click(pg, clicks, '#title-start', '타이틀 게임시작')
    click(pg, clicks, '[data-act="fdcountry"][data-c="KR"]', '국가 KR')
    click(pg, clicks, '[data-act="fddone"]', '창단 완료', 900)
    click(pg, clicks, '[data-act="fdmpick"]', '감독 택1', 900)

def main():
    res = static_checks()
    socketserver.TCPServer.allow_reuse_address = True
    srv = socketserver.ThreadingTCPServer(('127.0.0.1', PORT), functools.partial(HX, directory=REPO))
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    errs = []
    with sync_playwright() as pw:
        br = pw.chromium.launch(
            executable_path='/home/hatch/.cache/ms-playwright/chromium-1260/chrome-linux64/chrome',
            args=['--no-sandbox', '--disable-dev-shm-usage'])
        # ── 1) 신규 시작 -> 첫 경기 클릭 수 (최소 경로) ──
        ctx = br.new_context(viewport={'width': 844, 'height': 390}, locale='ko-KR')
        pg = ctx.new_page(); pg.on('pageerror', lambda e: errs.append(str(e)[:160]))
        clicks = []
        walk_to_draft(pg, clicks)
        assert pg.query_selector('[data-act="fddflipall"]'), '전부 뒤집기 버튼 없음'
        pg.screenshot(path='/tmp/ds-v253-draft.png')
        click(pg, clicks, '[data-act="fddflipall"]', '전부 뒤집기', 900)
        st = pg.evaluate("""() => ({on: document.querySelectorAll('#m-sec .fdd-card.on').length,
          flipall: !!document.querySelector('[data-act="fddflipall"]'),
          doneDisabled: document.getElementById('fdd-done').disabled})""")
        assert st == {'on': 5, 'flipall': False, 'doneDisabled': False}, st
        click(pg, clicks, '[data-act="fddraftdone"]', '뽑기 끝내기')
        click(pg, clicks, '[data-act="fddcommit"]', '이대로 시작하기', 1400)
        # 완료 화면에 브리핑 본문이 실렸는지 + 오프닝이 덮으면 건너뛰기
        hint = pg.evaluate("() => (document.querySelector('#m-sec .st-hint')||{}).textContent || ''")
        assert '킥오프' in hint, hint
        if pg.evaluate("() => document.getElementById('opening').classList.contains('on')"):
            click(pg, clicks, '#op-skip', '오프닝 건너뛰기')
        click(pg, clicks, '[data-act="fdstart"]', '완료 화면 시작(브리핑 합침)', 1200)
        tut = pg.evaluate("() => { const s = JSON.parse(localStorage.getItem('%s')); return s; }" % KEY)
        click(pg, clicks, '[data-act="olclaim"]', '오픈 선물 영입', 900)
        click(pg, clicks, '[data-act="releasefor"]', '선물 자리 방출', 1000)
        pg.screenshot(path='/tmp/ds-v253-hub.png')
        click(pg, clicks, '[data-act="kickoff"]', '킥오프', 2500)
        in_match = pg.evaluate("() => document.body.classList.contains('in-match')")
        assert in_match, '경기 진입 실패'
        res['clicks'] = clicks; res['clickCount'] = len(clicks)
        assert len(clicks) == 12, clicks
        # 구세이브 재료: 현재 세이브에서 신규 필드 제거본
        seed = pg.evaluate("""() => { const s = JSON.parse(localStorage.getItem('%s'));
          delete s.fac2; delete s.phil246; delete s.matchPend250;
          return {raw: JSON.stringify(s), money: s.money}; }""" % KEY)
        ctx.close()
        # ── 2) 개별 뒤집기 + 남은 카드 전부 뒤집기 회귀 ──
        ctx = br.new_context(viewport={'width': 844, 'height': 390}, locale='ko-KR')
        pg = ctx.new_page(); pg.on('pageerror', lambda e: errs.append(str(e)[:160]))
        walk_to_draft(pg, [])
        click(pg, [], '[data-act="fddflip"]:not(.on)', '카드 1장 개별 뒤집기')
        click(pg, [], '[data-act="fddflipall"]', '남은 카드 전부 뒤집기', 900)
        on = pg.evaluate("() => document.querySelectorAll('#m-sec .fdd-card.on').length")
        assert on == 5, on
        res['mixedFlip'] = on
        ctx.close()
        # ── 3) 허브 폰트/넘침 (844x390 + 390x844) ──
        for vp in ({'width': 844, 'height': 390}, {'width': 390, 'height': 844}):
            ctx = br.new_context(viewport=vp, locale='ko-KR')
            pg = ctx.new_page(); pg.on('pageerror', lambda e: errs.append(str(e)[:160]))
            pg.goto(BASE + '?notitle=1&noopening=1', wait_until='load'); pg.wait_for_timeout(2200)
            pg.evaluate("""() => { const s = document.getElementById('m-sec');
              if (s) { s.classList.remove('on'); s.innerHTML = ''; }
              document.body.classList.remove('sec-open'); }""")
            pg.wait_for_timeout(300)
            hub = pg.evaluate("""() => {
              const rows = [], seen = new Set();
              for (const e of document.querySelectorAll('#screen-home *, header *, nav *')) {
                if (seen.has(e)) continue; seen.add(e);
                const txt = [...e.childNodes].filter(n => n.nodeType === 3)
                  .map(n => n.textContent.trim()).join(' ').trim();
                if (!txt) continue;
                const r = e.getBoundingClientRect(), s = getComputedStyle(e);
                if (!r.width || !r.height || s.display === 'none' || s.visibility === 'hidden') continue;
                rows.push({fs: parseFloat(s.fontSize), txt: txt.slice(0, 30),
                  trunc: e.scrollWidth > e.clientWidth + 1});
              }
              return {rows, docSw: document.documentElement.scrollWidth,
                      docCw: document.documentElement.clientWidth};
            }""")
            icon_only = ('📺', '⭐', '⚠', '💡')
            text_rows = [r for r in hub['rows'] if r['txt'] not in icon_only]
            key = '%dx%d' % (vp['width'], vp['height'])
            res['hub_' + key] = {
                'minFs': min(r['fs'] for r in text_rows),
                'under85': [r for r in text_rows if r['fs'] < 8.5],
                'trunc': [r for r in hub['rows'] if r['trunc']],
                'docOverflow': hub['docSw'] - hub['docCw']}
            if vp['width'] == 844:
                assert res['hub_' + key]['minFs'] >= 8.5, res['hub_' + key]
                assert res['hub_' + key]['trunc'] == [], res['hub_' + key]
                assert res['hub_' + key]['docOverflow'] == 0
            else:
                # 세로는 기존 그대로 — 기준선(잘림 10)보다 늘지 않음만 확인
                assert len(res['hub_' + key]['trunc']) <= 10, res['hub_' + key]
            ctx.close()
        # ── 4) 구세이브 호환 (390x844) + EN 사전 ──
        ctx = br.new_context(viewport={'width': 390, 'height': 844}, locale='ko-KR')
        pg = ctx.new_page(); pg.on('pageerror', lambda e: errs.append(str(e)[:160]))
        pg.add_init_script("try{localStorage.setItem(%s,%s)}catch(e){}"
                           % (json.dumps(KEY), json.dumps(seed['raw'])))
        pg.goto(BASE + '?notitle=1&noopening=1', wait_until='load'); pg.wait_for_timeout(2200)
        money = pg.evaluate("() => DS.game.state().money")
        assert money == seed['money'], (money, seed['money'])
        res['oldSaveMoney'] = money
        ctx.close()
        ctx = br.new_context(viewport={'width': 844, 'height': 390}, locale='en-US')
        pg = ctx.new_page(); pg.on('pageerror', lambda e: errs.append(str(e)[:160]))
        pg.goto(BASE + '?notitle=1&noopening=1', wait_until='load'); pg.wait_for_timeout(2200)
        res['enFlipAll'] = pg.evaluate("() => DS.I18N.t('전부 뒤집기')")
        assert res['enFlipAll'] == 'Flip all', res['enFlipAll']
        ctx.close()
        br.close()
    assert not errs, errs
    res['pageerror'] = 0
    print(json.dumps(res, ensure_ascii=False, indent=1))
    print('v253_check PASS')

if __name__ == '__main__':
    main()
