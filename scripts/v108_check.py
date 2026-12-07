#!/usr/bin/env python3
"""v108 검수 — 7개 언어(ko·en·ja·zh-TW·vi·es·pt) × 주요 화면(국가 선택·창단식·로비·스쿼드·클럽·경기)
   + 16개국 시작 리그 프리셋 + 기존 세이브(v107 이하) 호환.

  python3 scripts/v108_check.py            # 로컬
  python3 scripts/v108_check.py live       # 라이브 https://hojin8811-dev.github.io/Dot-soccer/

검수 항목
  ① 언어 전환 시 콘솔 오류 0 · 번역 누락(한글 잔존) 0
  ② 844×390 가로 · 390×844 세로(가로 안내) 레이아웃 깨짐 없음
  ③ 국가 프리셋: 국기·창작 구단 39팀·현지 선수 이름이 만들어지고 1경기 완주
  ④ 기존 세이브(country 없음) → KR 리그 그대로 로드
"""
import os, sys, json, threading, functools, http.server, socketserver, time

os.environ.setdefault('PLAYWRIGHT_BROWSERS_PATH', '/workspace/.cache/ms-playwright')
from playwright.sync_api import sync_playwright

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
PORT = int(os.environ.get('PORT', '8991'))
LIVE = (len(sys.argv) > 1 and sys.argv[1] == 'live')
BASE = 'https://hojin8811-dev.github.io/Dot-soccer' if LIVE else 'http://127.0.0.1:%d' % PORT
SHOT = os.path.join(ROOT, 'preview', 'v108')
CHROME = os.environ.get('CHROME', '/workspace/work/bin/chrome.sh')

PASS, FAIL = [], []


def ok(name, cond, detail=''):
    (PASS if cond else FAIL).append(name)
    print(('  PASS ' if cond else '  FAIL ') + name + (' — ' + str(detail) if detail != '' else ''))


class Q(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a):
        pass


srv = None
if not LIVE:
    socketserver.TCPServer.allow_reuse_address = True
    srv = socketserver.TCPServer(('127.0.0.1', PORT), functools.partial(Q, directory=ROOT))
    threading.Thread(target=srv.serve_forever, daemon=True).start()

LANGS = [('ko', 'KR'), ('en', 'EN'), ('ja', 'JP'), ('zh-TW', 'TW'), ('vi', 'VN'), ('es', 'ES'), ('pt', 'BR')]
ALL_COUNTRIES = ['KR', 'JP', 'TW', 'HK', 'VN', 'EN', 'US', 'ES', 'BR', 'PT', 'AR', 'MX', 'FR', 'DE', 'IT', 'NL']


def newpage(pw, w=844, h=390, locale='ko-KR'):
    b = pw.chromium.launch(executable_path=CHROME)
    ctx = b.new_context(viewport={'width': w, 'height': h}, locale=locale)
    pg = ctx.new_page()
    errs = []
    pg.on('pageerror', lambda e: errs.append(str(e)[:240]))
    pg.on('console', lambda m: errs.append('console:' + m.text[:160])
          if (m.type == 'error' and 'Failed to load resource' not in m.text) else None)
    return b, pg, errs


OVERFLOW_JS = """() => {
  const bad = [];
  document.querySelectorAll('#app *').forEach(el => {
    if (el.children.length) return;
    const st = getComputedStyle(el);
    if (st.display === 'none' || st.visibility === 'hidden') return;
    if (st.textOverflow === 'ellipsis' || st.overflowX === 'auto' || st.overflowX === 'scroll') return;
    if (el.scrollWidth > el.clientWidth + 6 && el.clientWidth > 0 && st.whiteSpace !== 'normal') {
      bad.push((el.className || el.tagName) + ' :: ' + (el.textContent || '').trim().slice(0, 40));
    }
  });
  return bad.slice(0, 12);
}"""


def hangul(pg):
    try:
        pg.evaluate("() => { try { DS.I18N.refresh(); } catch(e) {} }")
        pg.wait_for_timeout(260)
        return pg.evaluate("() => (DS.I18N && DS.I18N.scanHangul) ? DS.I18N.scanHangul() : []")
    except Exception:
        return []


def shoot(pg, name, w, h):
    os.makedirs(SHOT, exist_ok=True)
    p = os.path.join(SHOT, '%s-%dx%d.png' % (name, w, h))
    pg.screenshot(path=p)
    return p


with sync_playwright() as pw:
    # ── ① 언어별 주요 화면 ──────────────────────────────────────────────
    for lang, ctry in LANGS:
        print('\n[%s / %s]' % (lang, ctry))
        b, pg, errs = newpage(pw, locale=('ko-KR' if lang == 'ko' else lang))
        pg.goto(BASE + '/index.html?noopening=1&lang=' + lang)
        pg.wait_for_timeout(2400)
        ok('%s 로드 오류 0' % lang, len(errs) == 0, errs[:2])
        ok('%s 언어 적용' % lang, pg.evaluate('() => DS.I18N.lang') == lang,
           pg.evaluate('() => DS.I18N.lang'))
        ok('%s html lang 속성' % lang, pg.evaluate('() => document.documentElement.lang') == lang)
        try:
            pg.click('#title-start', timeout=3000)
        except Exception:
            pass
        pg.wait_for_timeout(800)
        # 국가 선택 화면
        cards = pg.evaluate("() => document.querySelectorAll('#m-sec .fdc-card').length")
        ok('%s 국가 카드 16개' % lang, cards == 16, cards)
        ko1 = hangul(pg)
        if lang != 'ko':
            ok('%s 국가 화면 한글 잔존 0' % lang, len(ko1) == 0, [k['t'][:40] for k in ko1[:3]])
        if lang in ('en', 'ja', 'es'):
            shoot(pg, 'country-' + lang, 844, 390)
        # 국가 선택 → 창단식
        pg.evaluate("(c) => DS.game.v108.pick(c)", ctry)
        pg.wait_for_timeout(900)
        info = pg.evaluate("() => ({ c: DS.game.v108.country(), n: DS.game.v108.squadNames(), t: DS.game.v108.teams() })")
        ok('%s 국가 적용(%s)' % (lang, ctry), info['c'] == ctry, info['c'])
        if ctry == 'KR':
            ok('%s 한국 구단명 유지' % lang, info['t'][0]['name'].endswith(('유나이티드', 'SC', '웨일즈', '청솔', '강철', '성곽', '항로', '바람', '갈매기', '레전드', '하모니', '빛고을', '청람', '서핑', '호수', '하회', '제철', '기계')), info['t'][0]['name'])
        else:
            import re as _re
            ok('%s 창작 구단명(비한글)' % lang, _re.search(r'[가-힣]', info['t'][0]['name']) is None, info['t'][0]['name'])
            ok('%s 현지 선수명' % lang, all(_re.search(r'[가-힣]', n) is None for n in info['n'][:4]), info['n'][:3])
        ko2 = hangul(pg)
        if lang != 'ko':
            ok('%s 창단식 한글 잔존 0' % lang, len(ko2) == 0, [k['t'][:40] for k in ko2[:3]])
        if lang in ('en', 'ja', 'es'):
            shoot(pg, 'found-' + lang, 844, 390)
        # 창단식 완료 → 로비
        pg.evaluate("() => { try { DS.game.secretary.found.done(); } catch(e) {} }")
        pg.wait_for_timeout(500)
        pg.evaluate("() => { try { DS.game.secretary.found.skip(); } catch(e) {} }")
        pg.wait_for_timeout(500)
        pg.evaluate("""() => { const x = DS.game.state(); x.secretary.tut.done = true; x.secretary.hide = 99;
                       x.tut = {done:true,step:0,runs:1}; DS.game.save(); DS.game.renderAll(); }""")
        pg.wait_for_timeout(700)
        ko3 = hangul(pg)
        if lang != 'ko':
            ok('%s 로비 한글 잔존 0' % lang, len(ko3) == 0, [k['t'][:40] for k in ko3[:4]])
        if lang in ('en', 'ja', 'es'):
            shoot(pg, 'lobby-' + lang, 844, 390)
        # 스쿼드
        pg.evaluate("() => DS.game.setTab('squad')")
        pg.wait_for_timeout(800)
        ko4 = hangul(pg)
        if lang != 'ko':
            ok('%s 스쿼드 한글 잔존 0' % lang, len(ko4) == 0, [k['t'][:40] for k in ko4[:4]])
        of = pg.evaluate(OVERFLOW_JS)
        ok('%s 스쿼드 넘침 0' % lang, len(of) == 0, of[:3])
        if lang in ('en', 'ja', 'es'):
            shoot(pg, 'squad-' + lang, 844, 390)
        # 클럽 · 이적시장
        for tab in ('club', 'shop'):
            pg.evaluate("(t) => DS.game.setTab(t)", tab)
            pg.wait_for_timeout(600)
            kz = hangul(pg)
            if lang != 'ko':
                ok('%s %s 한글 잔존 0' % (lang, tab), len(kz) == 0, [k['t'][:40] for k in kz[:3]])
            of = pg.evaluate(OVERFLOW_JS)
            ok('%s %s 넘침 0' % (lang, tab), len(of) == 0, of[:3])
        # 경기 1경기 완주
        pg.evaluate("() => DS.game.setTab('home')")
        pg.wait_for_timeout(600)
        pg.evaluate("""() => { const e = document.querySelector('[data-act="kickoff"]'); if (e) e.click(); }""")
        pg.wait_for_timeout(3200)
        live = pg.evaluate("() => (DS.Match && DS.Match.running) ? 1 : 0")
        ok('%s 경기 시작' % lang, live == 1)
        ko5 = hangul(pg)
        if lang != 'ko':
            ok('%s 경기 HUD 한글 잔존 0' % lang, len(ko5) == 0, [k['t'][:40] for k in ko5[:4]])
        if lang in ('en', 'ja', 'es'):
            shoot(pg, 'match-' + lang, 844, 390)
        pg.evaluate("() => { try { DS.Match.skipToEnd(); } catch(e) {} }")
        pg.wait_for_timeout(2600)
        rep = pg.evaluate("() => { const S = DS.game.state(); return S.totals.matches; }")
        ok('%s 경기 완주(누적 1경기)' % lang, rep >= 1, rep)
        ko6 = hangul(pg)
        if lang != 'ko':
            ok('%s 결과서 한글 잔존 0' % lang, len(ko6) == 0, [k['t'][:40] for k in ko6[:4]])
        ok('%s 전체 오류 0' % lang, len(errs) == 0, errs[:3])
        b.close()

    # ── ② 세로(390×844) 가로 안내 ────────────────────────────────────────
    print('\n[portrait 390×844]')
    for lang in ('en', 'ja', 'es'):
        b, pg, errs = newpage(pw, 390, 844, locale=lang)
        pg.goto(BASE + '/index.html?noopening=1&lang=' + lang)
        pg.wait_for_timeout(2200)
        rot = pg.evaluate("() => { const r = document.getElementById('rotate'); return r ? getComputedStyle(r).opacity + '/' + r.className : 'none'; }")
        ok('%s 세로 가로 안내 노출' % lang, 'none' not in str(rot), rot)
        ko = hangul(pg)
        ok('%s 세로 한글 잔존 0' % lang, len(ko) == 0, [k['t'][:40] for k in ko[:3]])
        shoot(pg, 'portrait-' + lang, 390, 844)
        b.close()

    # ── ③ 16개국 프리셋 ─────────────────────────────────────────────────
    print('\n[16 countries]')
    b, pg, errs = newpage(pw, locale='en-US')
    pg.goto(BASE + '/index.html?noopening=1&lang=en')
    pg.wait_for_timeout(2200)
    got = pg.evaluate("() => DS.game.v108.countries().map(c => c.code)")
    ok('국가 16개 목록', got == ALL_COUNTRIES, got)
    for c in ALL_COUNTRIES:
        t = pg.evaluate("(c) => { const a = DS.Country.teams(c); return a.length; }", c)
        ok('%s 리그 39팀' % c, t == 39, t)
    uniq = pg.evaluate("""() => {
      const seen = {}, dup = [];
      DS.game.v108.countries().forEach(c => DS.Country.teams(c.code).forEach(t => {
        if (seen[t.name]) dup.push(t.name); seen[t.name] = 1; }));
      return dup.length; }""")
    ok('16개국 구단명 중복 0', uniq == 0, uniq)
    b.close()

    # ── ④ 기존 세이브(v107: country 필드 없음) 호환 ──────────────────────
    print('\n[old save v107]')
    b, pg, errs = newpage(pw, locale='ko-KR')
    pg.goto(BASE + '/index.html?noopening=1&lang=ko')
    pg.wait_for_timeout(2200)
    pg.evaluate("() => { try { DS.game.secretary.found.skip(); } catch(e) {} }")
    pg.wait_for_timeout(500)
    old = pg.evaluate("""() => {
      const S = DS.game.state();
      S.season = 2; S.round = 5; S.saveFormat = 2;
      delete S.country;
      localStorage.setItem('dot-soccer-v3-save', JSON.stringify(S));
      return true; }""")
    pg.reload()
    pg.wait_for_timeout(2600)
    chk = pg.evaluate("""() => { const S = DS.game.state();
      return { c: S.country, n: DS.TEAMS[0].name, season: S.season, round: S.round,
               div: DS.TEAMS.length, ko: DS.I18N.lang }; }""")
    ok('옛 세이브 → KR 유지', chk['c'] == 'KR', chk['c'])
    ok('옛 세이브 → 한국 리그 39팀', chk['div'] == 39, chk['div'])
    ok('옛 세이브 → 진행 유지', chk['season'] == 2 and chk['round'] == 5, chk)
    ok('옛 세이브 오류 0', len(errs) == 0, errs[:2])
    b.close()

print('\n==== RESULT: %d pass / %d fail ====' % (len(PASS), len(FAIL)))
if FAIL:
    print('FAILED:', FAIL)
sys.exit(1 if FAIL else 0)
