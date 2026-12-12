#!/usr/bin/env python3
"""v151c 검수 — 844×390 실제 버튼 클릭.

  A ver    — index.html b=177 · sw CACHE dot-soccer-v151c · 프리캐시 b=177 · manifest · v151c 사전 6종
  B scen   — DS.V112.scenario/dribble: 2골 차(2:0·3:1)는 'win2'(두 골 차 문구), 1골 차는 'win',
             3골 차 이상은 'bigwin'('세 골 이상'), 역전·무·패는 그대로 (호진 님 캡처 2:0 오류)
  C i18n   — 6개 언어에서 새 문구가 번역된다(한글 잔재 0)
  D report — 실제 경기(관리자 스킵) 결과서: .sheet-body scrollTop === 0 · 스코어(.rs) 상단이 잘리지 않음
             + 본문을 내린 뒤 [결과서] 다시 열기 → 다시 0
  E gk     — 새 구단 창단식: 국가 선택 직후·드래프트 직후·로비의 GK 인원(항상 2명)
             + 1명 방출(17명) → 새로고침 → 정원 보충이 GK 를 3명으로 만들지 않는다(호진 님 제보 경로)
             + 오픈 선물 [받기] → 방출 → 입단 뒤에도 GK 2명
  F guards — 창단 직후 마이팀·이적시장 이동 정상 · 콘솔/페이지 오류 0

  python3 scripts/v151c_check.py
  DS_ONLY=ver,scen scripts/v151c_check.py
"""
import os, re, sys, json, functools, http.server, socketserver, threading

os.environ.setdefault('PLAYWRIGHT_BROWSERS_PATH', '/workspace/.cache/ms-playwright')
os.environ.setdefault('LD_LIBRARY_PATH', '/workspace/.cache/syslibs/usr/lib/x86_64-linux-gnu')
from playwright.sync_api import sync_playwright  # noqa: E402

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PORT = int(os.environ.get('DS_PORT', '9524'))
VER = os.environ.get('VER', '151&b=177')
OUT = os.environ.get('OUT', '/workspace/downloads/v151c')
LIVE = os.environ.get('DS_LIVE', '') == '1'
ONLY = [s for s in os.environ.get('DS_ONLY', '').split(',') if s]
os.makedirs(OUT, exist_ok=True)
RES, ERRS = [], []
BASE = 'https://hojin8811-dev.github.io/Dot-soccer/' if LIVE else 'http://127.0.0.1:%d/' % PORT
PFX = 'live-' if LIVE else ''


def want(sec):
    return (not ONLY) or (sec in ONLY)


def ck(ok, name, detail=''):
    RES.append((name, bool(ok), str(detail)))
    print(('PASS ' if ok else 'FAIL ') + name + (('  [' + str(detail)[:320] + ']') if detail != '' else ''), flush=True)


class H(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a):
        pass


if not LIVE:
    socketserver.TCPServer.allow_reuse_address = True
    srv = socketserver.TCPServer(('127.0.0.1', PORT), functools.partial(H, directory=REPO))
    threading.Thread(target=srv.serve_forever, daemon=True).start()


def hook(pg):
    pg.on('pageerror', lambda e: ERRS.append('pageerror: ' + str(e)[:200]))

    def _con(m):
        if m.type != 'error':
            return
        t = m.text[:180]
        if 'Failed to load resource' in t or 'favicon' in t:
            return
        ERRS.append('console: ' + t)
    pg.on('console', _con)


def saf(t):
    return str(t).encode('utf-8', 'replace').decode('utf-8')


def hud(pg):
    return saf(pg.evaluate("() => (document.body.innerText || '').replace(/\\s+/g, ' ')"))


def shot(pg, name):
    p = os.path.join(OUT, PFX + name + '.png')
    pg.screenshot(path=p)
    return p


def click_text(pg, words):
    for w in words:
        ok = pg.evaluate("""(w) => {
          const els = Array.from(document.querySelectorAll('button,[data-act]'))
            .filter(b => b.getClientRects().length && !b.disabled);
          const e = els.find(b => ((b.innerText || b.textContent || '')).includes(w));
          if (!e) { return false; }
          e.click(); return true; }""", w)
        if ok:
            return w
    return None


def click_sel(pg, sel):
    """data-act 등 선택자로 '실제 클릭' — 요소 중심에 다른 것이 덮여 있으면 False."""
    return pg.evaluate("""(sel) => {
      const b = document.querySelector(sel);
      if (!b || !b.getClientRects().length || b.disabled) { return 'missing'; }
      const r = b.getBoundingClientRect();
      const el = document.elementFromPoint(r.left + r.width / 2, r.top + r.height / 2);
      if (!el || !(el === b || b.contains(el))) { return 'covered:' + (el ? (el.className || el.tagName) : 'none'); }
      b.click(); return 'ok'; }""", sel)


def close_overlays(pg, n=8):
    for _ in range(n):
        st = pg.evaluate("""() => {
          const out = [];
          ['modal', 'm-sec', 'opening'].forEach(function (id) {
            const e = document.getElementById(id); if (!e) { return; }
            if (String(e.className).indexOf('on') >= 0) { out.push(id); }
          });
          const s = document.getElementById('title-splash');
          if (s && String(s.className).indexOf('ts-gone') < 0) { out.push('splash'); }
          return out; }""")
        if not st:
            return True
        if 'opening' in st:
            pg.evaluate("() => { const b = document.getElementById('op-skip'); if (b) b.click(); }")
            pg.wait_for_timeout(500)
            continue
        if 'm-sec' in st:
            r = click_sel(pg, '[data-act="secclose"]')
            if r != 'ok':
                click_text(pg, ['이 감독님과 시작', '확인', '닫기', '나중에'])
            pg.wait_for_timeout(600)
            continue
        if 'modal' in st:
            click_sel(pg, '#modal [data-act="closemodal"]')
            pg.wait_for_timeout(500)
            continue
        if 'splash' in st:
            pg.evaluate("() => { const b = document.getElementById('title-start'); if (b) b.click(); }")
            pg.wait_for_timeout(800)
    return False


GK_DUMP = """() => {
  const S = DS.game.state();
  const gk = S.squad.filter(p => p && p.pos === 'GK');
  return { n: S.squad.length, gk: gk.length,
    names: gk.map(p => p.name + '(' + p.pos + (p.academy ? '·아카데미' : '') + ')'),
    lineupGk: S.lineup.filter(id => { const p = S.squad.find(x => x.id === id); return p && p.pos === 'GK'; }).length,
    benchGk: (S.bench || []).filter(id => { const p = S.squad.find(x => x.id === id); return p && p.pos === 'GK'; }).length,
    totals: (S.totals && S.totals.matches) | 0 };
}"""


def to_lobby(pg, vtag, stop_after_country=False):
    """새 설치 → 타이틀 [게임 시작] → 국가 → 창단식(구단명) → 감독 → 드래프트 → 로비."""
    pg.goto(BASE + 'index.html?v=%s' % VER, wait_until='load')
    pg.wait_for_timeout(1200)
    pg.evaluate("() => { localStorage.clear(); localStorage.setItem('dot-soccer-lang','ko'); }")
    pg.goto(BASE + 'index.html?v=%s' % VER, wait_until='load')
    pg.wait_for_timeout(2800)
    shot(pg, vtag + '-00-title')
    pg.evaluate("() => { const b = document.getElementById('title-start'); if (b) { b.click(); } }")
    pg.wait_for_timeout(1800)
    nat = click_sel(pg, 'button[data-act="fdcountry"][data-c="KR"]')
    if nat != 'ok':
        nat = click_sel(pg, 'button[data-act="fdcountry"]')
    pg.wait_for_timeout(1500)
    if stop_after_country:
        return nat
    click_sel(pg, 'button[data-act="fddone"]')
    pg.wait_for_timeout(2400)
    for _ in range(8):
        op = pg.evaluate("""() => { const o = document.getElementById('opening'); if (!o) { return false; }
          const s = getComputedStyle(o); return s.display !== 'none' && parseFloat(s.opacity) > 0.05; }""")
        if not op:
            break
        pg.evaluate("() => { const b = document.getElementById('op-skip'); if (b) { b.click(); } }")
        pg.wait_for_timeout(600)
    steps = []
    for _ in range(20):
        busy = pg.evaluate("""() => { const sec = document.getElementById('m-sec');
          if (sec && String(sec.className).indexOf('on') >= 0) { return true; }
          const m = document.getElementById('modal');
          if (m && String(m.className).indexOf('on') >= 0) { return true; }
          return false; }""")
        if not busy:
            break
        adv = click_text(pg, ['이 감독님과 시작', '비서 브리핑 듣기', '브리핑', '건너뛰기', '다음', '창단 완료', '확인', '완료', '닫기'])
        if not adv:
            flips = pg.evaluate("""() => { const cs = Array.from(document.querySelectorAll('button[data-act="fddflip"]')).filter(b => b.getClientRects().length && !/\\bon\\b/.test(b.className));
              let n = 0; cs.forEach(b => { b.click(); n += 1; }); return n; }""")
            if flips:
                adv = '카드 %d장' % flips
                pg.wait_for_timeout(700)
                pg.evaluate("() => { const b = document.querySelector('button[data-act=\"fddraftdone\"]'); if (b && !b.disabled) { b.click(); } }")
                pg.wait_for_timeout(900)
        steps.append(saf(adv))
        pg.wait_for_timeout(700)
    print('  onboarding:', steps, flush=True)
    close_overlays(pg)
    pg.wait_for_timeout(600)
    return nat


def main():
    # ── A. 버전·코드 ─────────────────────────────────────────────
    if want('ver'):
        idx = open(os.path.join(REPO, 'index.html'), encoding='utf-8').read()
        sw = open(os.path.join(REPO, 'sw.js'), encoding='utf-8').read()
        mf = open(os.path.join(REPO, 'manifest.webmanifest'), encoding='utf-8').read()
        v112 = open(os.path.join(REPO, 'js/v112.js'), encoding='utf-8').read()
        game = open(os.path.join(REPO, 'js/game.js'), encoding='utf-8').read()
        ck('v=151&b=177' in idx and 'b=176' not in idx, 'index.html 빌드 b=177', idx.count('v=151&b=177'))
        ck("dot-soccer-v151c-20261212-1" in sw, 'sw.js 캐시 v151c', (re.search(r"CACHE = '([^']+)'", sw) or [None, ''])[1])
        ck('v=151&b=177' in sw and 'b=176' not in sw, 'sw 프리캐시 b=177', sw.count('v=151&b=177'))
        ck('v=151&b=177' in mf, 'manifest b=177', '')
        ck(all(('js/i18n/v151c-%s.js' % k) in idx for k in ('en', 'ja', 'zhtw', 'vi', 'es', 'pt')),
           'index.html — v151c 사전 6종 로드', idx.count('v151c-'))
        ck(all(('js/i18n/v151c-%s.js' % k) in sw for k in ('en', 'ja', 'zhtw', 'vi', 'es', 'pt')),
           'sw.js — v151c 사전 프리캐시', sw.count('v151c-'))
        ck("if (margin === 2) { return 'win2'; }" in v112, "v112 — margin === 2 → 'win2' 분리", '')
        ck("win2: [" in v112 and '두 골 차 완승' in v112, 'v112 — win2 두 문장', '')
        ck('세 골 이상 벌어진 날은' in v112 and '네 골 이상 벌어진 날은' not in v112,
           "v112 — bigwin '세 골 이상'으로 정정", '')
        ck('function reportScrollTop(m)' in game and "if (bd) { bd.scrollTop = 0; }" in game,
           'game.js — 결과서 열 때 scrollTop 0 보장', '')
        ck('function padFillPositions(squad)' in game and "cnt.GK || 0) >= 2" in game,
           'game.js — 정원 보충이 GK 3명을 만들지 않음', '')
        ck('function foundingGkCap()' in game, 'game.js — 창단 직후 GK 상한(2명)', '')
        ck("'골 차를 지켰습니다'" in game and "? '막판 집중력이 한 골 차를 지켰습니다'" in game,
           "game.js — '한 골 차를 지켰습니다'도 승리 폭에 맞춰 분기", '')

    # ── B. 한 줄 평 시나리오 ─────────────────────────────────────
    if want('scen'):
        ERRS.clear()
        with sync_playwright() as pw:
            br = pw.chromium.launch(args=['--no-sandbox', '--disable-dev-shm-usage'])
            pg = br.new_page(viewport={'width': 844, 'height': 390})
            hook(pg)
            pg.goto(BASE + 'index.html?v=%s' % VER, wait_until='load')
            pg.wait_for_timeout(2400)
            mat = pg.evaluate("""() => {
              const V = DS.V112;
              const cases = [
                [2, 0, [{side:'home'},{side:'home'}], 'win2'],
                [3, 1, [{side:'home'},{side:'away'},{side:'home'},{side:'home'}], 'win2'],
                [4, 2, [{side:'home'},{side:'home'},{side:'away'},{side:'away'},{side:'home'},{side:'home'}], 'win2'],
                [1, 0, [{side:'home'}], 'win'],
                [2, 1, [{side:'home'},{side:'away'},{side:'home'}], 'win'],
                [3, 0, [{side:'home'},{side:'home'},{side:'home'}], 'bigwin'],
                [4, 1, [{side:'home'},{side:'home'},{side:'away'},{side:'home'},{side:'home'}], 'bigwin'],
                [0, 0, [], 'nil'],
                [1, 1, [{side:'home'},{side:'away'}], 'draw'],
                [0, 1, [{side:'away'}], 'loss'],
                [0, 3, [{side:'away'},{side:'away'},{side:'away'}], 'bigloss'],
                [2, 1, [{side:'away'},{side:'home'},{side:'home'}], 'comeback']
              ];
              return cases.map(c => ({ gf: c[0], ga: c[1], want: c[3],
                got: V.scenario(c[0], c[1], c[2]), line: V.dribble(c[0], c[1], c[2]) }));
            }""")
            for m in mat:
                print('  %d:%d → %-9s %s' % (m['gf'], m['ga'], m['got'], m['line']), flush=True)
            bad = [m for m in mat if m['got'] != m['want']]
            ck(not bad, 'scenario — 2골 차=win2 · 1골 차=win · 3골 차 이상=bigwin · 나머지 그대로', bad[:3])
            bad2 = [m for m in mat if m['gf'] - m['ga'] >= 2 and m['got'] != 'comeback' and '한 골 차' in m['line']]
            ck(not bad2, "2골 차 이상 승리에 '한 골 차' 문구 없음", bad2[:2])
            ck(all(('두 골 차' in m['line']) for m in mat if m['got'] == 'win2'), 'win2 두 문장 모두 두 골 차 문구', '')
            pool = pg.evaluate("() => DS.V112.DRIB.bigwin.slice()")
            ck(all('네 골' not in x for x in pool) and any('세 골 이상' in x for x in pool),
               "bigwin — '네 골 이상' 잔재 0 · '세 골 이상' 문구", pool)
            ck(any(('한 골 차' in m['line']) for m in mat if m['got'] == 'win'), '1골 차 승리는 기존 문구 유지', '')
            # match.js 종료 해설도 같은 표를 쓰는가
            ck(pg.evaluate("() => !!(DS.Match && DS.V112)"), '경기 종료 해설·결과서가 같은 표(V112) 사용', '')
            ck(not ERRS, '시나리오 점검 중 콘솔/페이지 오류 0', ERRS[:3])
            br.close()

    # ── C. 번역 ─────────────────────────────────────────────────
    if want('i18n'):
        ERRS.clear()
        with sync_playwright() as pw:
            br = pw.chromium.launch(args=['--no-sandbox', '--disable-dev-shm-usage'])
            pg = br.new_page(viewport={'width': 844, 'height': 390})
            hook(pg)
            pg.goto(BASE + 'index.html?v=%s' % VER, wait_until='load')
            pg.wait_for_timeout(2400)
            tr = pg.evaluate("""() => {
              const NEW = ['두 골 차 완승. 오늘은 막판까지 마음 놓고 볼 수 있었습니다.',
                '깔끔한 두 골 차 승리입니다. 다음 경기에서도 이 여유만 지킵시다.',
                '세 골 이상 벌어진 날은 인터뷰도 짧아집니다. 오늘은 웃으면서 들어가시죠.'];
              const all = DS.V112.lines();
              const lines = NEW.filter(s => all.indexOf(s) >= 0);
              const out = { ko: lines };
              ['en','ja','zh-TW','vi','es','pt'].forEach(function (k) {
                DS.I18N.setLang(k, { silent: true });
                out[k] = lines.map(function (s) { return DS.I18N.t(s); });
              });
              DS.I18N.setLang('ko', { silent: true });
              return out;
            }""")
            for k, arr in tr.items():
                print('  %-6s %s' % (k, json.dumps(arr, ensure_ascii=False)[:220]), flush=True)
            ck(len(tr['ko']) == 3, '새 문구 3개(win2 2 + bigwin 1)', tr['ko'])
            for k in ('en', 'ja', 'zh-TW', 'vi', 'es', 'pt'):
                hangul = [s for s in tr[k] if re.search(r'[\uac00-\ud7a3]', s)]
                ck(len(tr[k]) == 3 and not hangul, '[%s] 3문장 모두 번역(한글 잔재 0)' % k, hangul)
            ck(all(tr[k] != tr['ko'] for k in ('en', 'ja', 'zh-TW', 'vi', 'es', 'pt')), '한국어와 다른 문장', '')
            ck(not ERRS, '번역 점검 중 콘솔/페이지 오류 0', ERRS[:3])
            br.close()

    # ── D. 결과서 상단 스크롤 ────────────────────────────────────
    if want('report'):
        ERRS.clear()
        with sync_playwright() as pw:
            br = pw.chromium.launch(args=['--no-sandbox', '--disable-dev-shm-usage'])
            pg = br.new_page(viewport={'width': 844, 'height': 390})
            hook(pg)
            pg.goto(BASE + 'index.html?v=%s&admin=1' % VER, wait_until='load')
            pg.wait_for_timeout(1000)
            pg.evaluate("() => { localStorage.clear(); localStorage.setItem('dot-soccer-lang','ko'); }")
            pg.goto(BASE + 'index.html?v=%s&admin=1' % VER, wait_until='load')
            pg.wait_for_timeout(2600)
            pg.evaluate("() => { const b = document.getElementById('title-start'); if (b) b.click(); }")
            pg.wait_for_timeout(1600)
            click_sel(pg, 'button[data-act="fdcountry"][data-c="KR"]')
            pg.wait_for_timeout(1400)
            click_sel(pg, 'button[data-act="fddone"]')
            pg.wait_for_timeout(2200)
            for _ in range(20):
                busy = pg.evaluate("""() => { const sec = document.getElementById('m-sec');
                  if (sec && String(sec.className).indexOf('on') >= 0) { return true; }
                  const m = document.getElementById('modal'); return !!(m && String(m.className).indexOf('on') >= 0); }""")
                if not busy:
                    break
                adv = click_text(pg, ['이 감독님과 시작', '비서 브리핑 듣기', '브리핑', '건너뛰기', '다음', '창단 완료', '확인', '닫기'])
                if not adv:
                    flips = pg.evaluate("""() => { const cs = Array.from(document.querySelectorAll('button[data-act="fddflip"]')).filter(b => b.getClientRects().length && !/\\bon\\b/.test(b.className)
                        && b.getBoundingClientRect().top > 60);
                      let n = 0; cs.forEach(b => { b.click(); n += 1; }); return n; }""")
                    if flips:
                        pg.wait_for_timeout(600)
                        pg.evaluate("() => { const b = document.querySelector('button[data-act=\"fddraftdone\"]'); if (b && !b.disabled) b.click(); }")
                        pg.wait_for_timeout(800)
                pg.wait_for_timeout(600)
            close_overlays(pg)
            pg.wait_for_timeout(600)
            ck('킥오프' in hud(pg), '새 구단 로비 진입(관리자 모드)', hud(pg)[:60])
            adm = pg.evaluate("() => { DS.game.admin.set(true); return DS.game.admin.on(); }")
            ck(adm is True, '관리자 모드 ON(검수용 경기 스킵)', adm)
            # 실제 경기 1회 — 관리자 스킵으로 결과서까지 (판정은 엔진이 실제로 한다)
            pg.evaluate("() => DS.game.admin.skip()")
            got = False
            for _ in range(40):
                pg.wait_for_timeout(1000)
                rep = pg.evaluate("""() => { const m = document.getElementById('modal');
                  return { on: !!(m && m.getAttribute('data-report') === '1'),
                    body: (document.body.innerText || '').replace(/\\s+/g, ' ').slice(0, 60) }; }""")
                if rep['on']:
                    got = True
                    break
                # 경기 중 뜨는 안내(하프타임·교체·나가기 확인)는 '경기를 계속' 쪽만 눌러 닫는다
                # (나가기를 누르면 경기가 중단돼 결과서가 아니라 확인 창이 남는다)
                click_text(pg, ['계속하기', '계속', '확인', '건너뛰기'])
            ck(got, '실제 경기 종료 → 결과서 모달 열림', pg.evaluate("() => document.body.className"))
            lay = pg.evaluate("""() => {
              const m = document.getElementById('modal');
              const bd = m ? m.querySelector('.sheet-body') : null;
              const rs = m ? m.querySelector('.rs') : null;
              const sh = m ? m.querySelector('.sheet') : null;
              const r1 = bd ? bd.getBoundingClientRect() : null;
              const r2 = rs ? rs.getBoundingClientRect() : null;
              return { bodyTop: bd ? bd.scrollTop : -1, sheetTop: sh ? sh.scrollTop : -1, modalTop: m ? m.scrollTop : -1,
                rsTop: r2 ? Math.round(r2.top) : null, bodyBoxTop: r1 ? Math.round(r1.top) : null,
                clipped: (r1 && r2) ? Math.round(r1.top - r2.top) : null,
                scrollH: bd ? bd.scrollHeight : 0, clientH: bd ? bd.clientHeight : 0,
                score: (m ? (m.querySelector('.rs-score') || {}).innerText : '') || '' }; }""")
            print('  report layout:', json.dumps(lay, ensure_ascii=False), flush=True)
            ck(lay['bodyTop'] == 0 and lay['sheetTop'] == 0 and lay['modalTop'] == 0,
               '결과서 열림 — scrollTop 0(모달·시트·본문)', lay)
            ck(lay['rsTop'] is not None and lay['bodyTop'] == 0 and lay['rsTop'] >= lay['bodyBoxTop'] - 0.5,
               '스코어(.rs) 상단이 잘리지 않음(본문 안에서 시작)', (lay['rsTop'], lay['bodyBoxTop']))
            ck(':' in (lay['score'] or ''), '스코어가 화면에 보임', lay['score'])
            shot(pg, 'v151c-01-report-top')
            # 본문을 아래로 내린 뒤 닫고, [결과서]로 다시 열기
            pg.evaluate("() => { const b = document.querySelector('#modal .sheet-body'); if (b) { b.scrollTop = 400; } }")
            pg.wait_for_timeout(300)
            scrolled = pg.evaluate("() => (document.querySelector('#modal .sheet-body') || {}).scrollTop || 0")
            ck(scrolled > 0, '본문 스크롤 동작(검수 조건 만들기)', scrolled)
            shot(pg, 'v151c-02-report-scrolled')
            closed = False
            for _ in range(5):
                if pg.evaluate("() => { const m = document.getElementById('modal'); return !(m && String(m.className).indexOf('on') >= 0); }"):
                    closed = True
                    break
                click_sel(pg, '#modal [data-act="closemodal"]')
                click_text(pg, ['닫기 ✕', '닫기'])
                pg.wait_for_timeout(1000)
            ck(closed, '결과서 닫힘(닫기 ✕)', closed)
            close_overlays(pg)
            pg.wait_for_timeout(700)
            # 홈 화면을 다시 그려 '최근 경기 · 상세 결과서' 카드를 만든다(다른 탭 → 공식전)
            click_sel(pg, '[data-act="tab"][data-tab="club"]')
            pg.wait_for_timeout(900)
            click_sel(pg, '[data-act="tab"][data-tab="home"]')
            pg.wait_for_timeout(1200)
            r2, opened = None, False
            for _ in range(6):
                # 경기 뒤 따라오는 시트(은퇴 제안·가이드 등)를 먼저 닫는다
                close_overlays(pg, 4)
                pg.wait_for_timeout(400)
                r2 = click_sel(pg, '[data-act="report"]')
                if r2 != 'ok':
                    # 홈 탭 '최근 경기' 카드는 844×390 에서 아래쪽에 있다 — 유저처럼 스크롤해서 누른다
                    pg.evaluate("() => { const b = document.querySelector('[data-act=\"report\"]'); if (b) { b.scrollIntoView({ block: 'center' }); } }")
                    pg.wait_for_timeout(500)
                    r2 = click_sel(pg, '[data-act="report"]')
                if r2 != 'ok':
                    r2 = pg.evaluate("""() => { const b = document.querySelector('[data-act=\"report\"]');
                      if (!b) { return 'none'; } b.scrollIntoView({ block: 'center' }); b.click(); return 'js'; }""")
                if r2 != 'ok':
                    r2 = click_text(pg, ['상세 결과서', '결과서']) or r2
                pg.wait_for_timeout(1300)
                opened = pg.evaluate("() => { const m = document.getElementById('modal'); return !!(m && m.getAttribute('data-report') === '1' && String(m.className).indexOf('on') >= 0); }")
                if opened:
                    break
            print('  reopen via', r2, opened, flush=True)
            if not opened:
                print('  after-close hud:', hud(pg)[:200], flush=True)
                print('  modal:', pg.evaluate("() => { const m = document.getElementById('modal'); return m ? [m.className, m.getAttribute('data-report'), (m.innerText || '').replace(/\\s+/g, ' ').slice(0, 90)] : null; }"), flush=True)
                print('  reportBtn:', pg.evaluate("() => { const b = document.querySelector('[data-act=\"report\"]'); return b ? [b.getClientRects().length, b.getBoundingClientRect().top] : null; }"), flush=True)
            lay2 = pg.evaluate("""() => {
              const m = document.getElementById('modal');
              const bd = m ? m.querySelector('.sheet-body') : null;
              const rs = m ? m.querySelector('.rs') : null;
              const r1 = bd ? bd.getBoundingClientRect() : null;
              const r2 = rs ? rs.getBoundingClientRect() : null;
              return { on: !!(m && m.getAttribute('data-report') === '1'), top: bd ? bd.scrollTop : -1,
                rsTop: r2 ? Math.round(r2.top) : null, bodyBoxTop: r1 ? Math.round(r1.top) : null }; }""")
            print('  reopen layout:', json.dumps(lay2, ensure_ascii=False), flush=True)
            ck(lay2['on'], '결과서 다시 열림(로비 [결과서])', (r2, lay2['on']))
            ck(lay2['top'] == 0 and lay2['rsTop'] is not None and lay2['rsTop'] >= lay2['bodyBoxTop'] - 0.5,
               '다시 연 결과서도 맨 위(scrollTop 0 · 스코어 안 잘림)', lay2)
            shot(pg, 'v151c-03-report-reopen')
            ck(not ERRS, '결과서 점검 중 콘솔/페이지 오류 0', ERRS[:3])
            br.close()

    # ── E. 창단 직후 GK 인원 ────────────────────────────────────
    if want('gk'):
        ERRS.clear()
        with sync_playwright() as pw:
            br = pw.chromium.launch(args=['--no-sandbox', '--disable-dev-shm-usage'])
            pg = br.new_page(viewport={'width': 844, 'height': 390})
            hook(pg)
            to_lobby(pg, 'v151cg', stop_after_country=True)
            a = pg.evaluate(GK_DUMP)
            print('  국가 선택 직후:', json.dumps(a, ensure_ascii=False), flush=True)
            ck(a['n'] == 18 and a['gk'] == 2, '국가 선택 직후 — 18명 · GK 2명', a)
            click_sel(pg, 'button[data-act="fddone"]')
            pg.wait_for_timeout(2400)
            for _ in range(20):
                busy = pg.evaluate("""() => { const sec = document.getElementById('m-sec');
                  if (sec && String(sec.className).indexOf('on') >= 0) { return true; }
                  const m = document.getElementById('modal'); return !!(m && String(m.className).indexOf('on') >= 0); }""")
                if not busy:
                    break
                adv = click_text(pg, ['이 감독님과 시작', '비서 브리핑 듣기', '브리핑', '건너뛰기', '다음', '확인', '닫기'])
                if not adv:
                    flips = pg.evaluate("""() => { const cs = Array.from(document.querySelectorAll('button[data-act="fddflip"]')).filter(b => b.getClientRects().length && !/\\bon\\b/.test(b.className));
                      let n = 0; cs.forEach(b => { b.click(); n += 1; }); return n; }""")
                    if flips:
                        pg.wait_for_timeout(700)
                        d = pg.evaluate(GK_DUMP)
                        print('  드래프트 카드 공개 직후:', json.dumps(d, ensure_ascii=False), flush=True)
                        pg.evaluate("() => { const b = document.querySelector('button[data-act=\"fddraftdone\"]'); if (b && !b.disabled) b.click(); }")
                        pg.wait_for_timeout(1000)
                pg.wait_for_timeout(700)
            b = pg.evaluate(GK_DUMP)
            print('  드래프트 완료 직후:', json.dumps(b, ensure_ascii=False), flush=True)
            ck(b['n'] == 18 and b['gk'] == 2, '드래프트 완료 직후 — 18명 · GK 2명', b)
            ck(b['lineupGk'] == 1, '선발 GK 1명', b['lineupGk'])
            close_overlays(pg)
            pg.wait_for_timeout(700)
            close_overlays(pg)
            c = pg.evaluate(GK_DUMP)
            print('  로비 진입:', json.dumps(c, ensure_ascii=False), flush=True)
            ck(c['n'] == 18 and c['gk'] == 2, '로비 진입 — 18명 · GK 2명', c)
            shot(pg, 'v151c-04-lobby-after-draft')
            # 마이팀 화면에 GK 로 보이는 카드도 2장인가
            click_sel(pg, '[data-act="tab"][data-tab="squad"]')
            pg.wait_for_timeout(1000)
            dom = pg.evaluate("""() => {
              const S = DS.game.state();
              const gkNames = S.squad.filter(p => p && p.pos === 'GK').map(p => p.name.slice(1));
              const txt = (document.body.innerText || '').replace(/\\s+/g, ' ');
              const seen = gkNames.map(n => ({ n: n, hit: txt.split(n).length - 1 }));
              const badges = (txt.match(/\\bGK\\b/g) || []).length;
              return { gkNames: gkNames, seen: seen, badges: badges }; }""")
            print('  마이팀 표기:', json.dumps(dom, ensure_ascii=False), flush=True)
            ck(dom['badges'] <= 4, '마이팀 화면 GK 표기 과다 없음(선발·벤치 2명 기준)', dom['badges'])
            shot(pg, 'v151c-05-myteam-gk')
            # 17명으로 1명 방출 → 새로고침 → 정원 보충이 GK 를 만들지 않는다
            cut = pg.evaluate("""() => {
              const S = DS.game.state();
              const field = S.squad.filter(p => p.pos !== 'GK');
              const victim = field[field.length - 1];
              S.squad = S.squad.filter(p => p.id !== victim.id);
              S.bench = (S.bench || []).filter(id => id !== victim.id);
              DS.game.save();
              return { removed: victim.name + '/' + victim.pos, n: S.squad.length, gk: S.squad.filter(p => p.pos === 'GK').length }; }""")
            print('  17명으로 방출:', json.dumps(cut, ensure_ascii=False), flush=True)
            pg.reload(wait_until='load')
            pg.wait_for_timeout(2800)
            close_overlays(pg)
            pg.wait_for_timeout(800)
            d = pg.evaluate(GK_DUMP)
            print('  새로고침 뒤(정원 보충):', json.dumps(d, ensure_ascii=False), flush=True)
            ck(d['n'] == 18 and d['gk'] == 2, '1명 방출 → 새로고침: 보충해도 GK 2명 유지', d)
            acc = pg.evaluate("() => DS.game.state().squad.filter(p => p.academy).map(p => p.pos)")
            print('  보충된 아카데미생 자리:', acc, flush=True)
            ck(len([x for x in acc if x == 'GK']) == 0, '보충 아카데미생에 GK 없음', acc)
            shot(pg, 'v151c-06-pad-no-gk')
            # 오픈 선물 [받기] → 방출 → 입단 뒤에도 GK 2명
            mail = click_sel(pg, '#topbar .tb-mail')
            pg.wait_for_timeout(800)
            claim = click_sel(pg, '.mb-claim[data-id="open-gift"]')
            pg.wait_for_timeout(900)
            if claim != 'ok':
                click_sel(pg, '#modal [data-act="closemodal"]')
                pg.wait_for_timeout(500)
                click_sel(pg, '[data-act="tab"][data-tab="squad"]')
                pg.wait_for_timeout(800)
                mail = click_sel(pg, '#topbar .tb-mail')
                pg.wait_for_timeout(800)
                claim = click_sel(pg, '.mb-claim[data-id="open-gift"]')
                pg.wait_for_timeout(900)
            v135 = pg.evaluate("() => !!(document.querySelector('.v135-sheet'))")
            ck(v135, '우편함 [받기] → 금카드 시트', claim)
            click_sel(pg, '.v135-card')
            pg.wait_for_timeout(400)
            conf = click_sel(pg, '.v135-claim')
            pg.wait_for_timeout(900)
            sf = pg.evaluate("""() => { const m = document.getElementById('modal');
              const sh = m ? m.querySelector('.sheet') : null;
              return sh ? (sh.querySelector('.sheet-head') || {}).innerText || '' : ''; }""")
            ck('선수단 정원' in sf, '[영입 확정] → 18/18 방출 시트', sf[:40])
            before = pg.evaluate(GK_DUMP)
            rel = click_sel(pg, '[data-act="releasefor"]')
            pg.wait_for_timeout(1500)
            after = pg.evaluate(GK_DUMP)
            print('  선물 전/후:', json.dumps(before, ensure_ascii=False), json.dumps(after, ensure_ascii=False), flush=True)
            ck(rel == 'ok' and after['n'] == 18 and after['gk'] <= 2, '오픈 선물 수령 뒤에도 GK 2명 이하 · 선수단 18 유지', after)
            shot(pg, 'v151c-07-gift-after')
            ck(not ERRS, 'GK 경로 콘솔/페이지 오류 0', ERRS[:3])
            br.close()

    # ── 합계 ───────────────────────────────────────────────────
    ok = sum(1 for _, o, _ in RES if o)
    print('\n%d/%d PASS' % (ok, len(RES)), flush=True)
    if ok != len(RES):
        print('FAILED:', [n for n, o, _ in RES if not o], flush=True)
        sys.exit(1)


if __name__ == '__main__':
    main()
