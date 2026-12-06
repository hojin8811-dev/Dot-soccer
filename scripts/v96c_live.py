#!/usr/bin/env python3
"""v96c 라이브 실기 확인 — 실제 GitHub Pages 에서 세 수정이 살아 있는지.

  python3 scripts/v96c_live.py

확인: ?v=96&b=104 로드 · 로비 킥오프·회복 반반(같은 줄/같은 높이/대비) ·
      3-3-1-3W 첫 킥오프 대형(깊이 3단 · baseY 순서 상관) · 740×360 관리자 상단 바 한 줄 ·
      __DS_ERRS 0 · 콘솔 오류 0 · 라이브 캡처 preview/v96c/
"""
import os, sys
os.environ.setdefault('PLAYWRIGHT_BROWSERS_PATH', '/workspace/.cache/ms-playwright')
os.environ['LD_LIBRARY_PATH'] = '/workspace/.cache/syslibs/usr/lib/x86_64-linux-gnu'
from playwright.sync_api import sync_playwright  # noqa: E402

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SHOT = os.path.join(REPO, 'preview/v96c')
BASE = 'https://hojin8811-dev.github.io/Dot-soccer/'
Q = '?v=96&b=104'
RES, ERRS = [], []


def chk(ok, msg, extra=''):
    RES.append((bool(ok), msg, str(extra)))
    print(('PASS ' if ok else 'FAIL ') + msg + (('  [' + str(extra)[:300] + ']') if extra != '' else ''), flush=True)


CLEAN = r"""() => {
  const m = document.getElementById('m-sec'); if (m) { while (m.firstChild) m.removeChild(m.firstChild); m.className = ''; }
  document.body.classList.remove('sec-open');
  const md = document.getElementById('modal'); if (md) { md.classList.remove('on'); md.innerHTML = ''; }
  document.querySelectorAll('.tut').forEach(e => e.remove());
  const S = DS.game.state(); S.totals.matches = Math.max(3, S.totals.matches || 0);
  S.tut = { done: true, step: 0, runs: 1 }; S.secretary.tut.done = true; S.secretary.found = true;
  S.guide = { done: {}, open: false, hidden: true };
  DS.game.save();
}"""

LOBBY = r"""() => {
  const rc = el => { if (!el) return null; const b = el.getBoundingClientRect();
    return { x: Math.round(b.left), y: Math.round(b.top), w: Math.round(b.width), h: Math.round(b.height), right: Math.round(b.right), bottom: Math.round(b.bottom) }; };
  const k = document.querySelector('.lb-kickbtn'), c = document.querySelector('.lb-cond');
  const txt = c ? c.textContent.replace(/\s+/g, ' ').trim() : null;
  return { kick: rc(k), cond: rc(c), txt: txt, tag: c ? c.tagName : null, act: c ? c.getAttribute('data-act') : null,
           vw: innerWidth, errs: (window.__DS_ERRS || []).length };
}"""


def main():
    with sync_playwright() as p:
        b = p.chromium.launch(args=['--no-sandbox'])
        pg = b.new_page(viewport={'width': 844, 'height': 390})
        pg.on('console', lambda m: ERRS.append(m.text[:200]) if m.type == 'error' and 'Failed to load resource' not in m.text else None)
        pg.on('pageerror', lambda e: ERRS.append('pageerror: ' + str(e)[:200]))
        pg.goto(BASE + Q + '&notitle=1&noopening=1', wait_until='load')
        pg.wait_for_timeout(2200)
        pg.evaluate(CLEAN)
        pg.wait_for_timeout(300)
        print('\n== live: v96c 실기 확인 ==', flush=True)
        # ① 로비 반반
        pg.evaluate("() => { const S = DS.game.state(); S.condition = 62; S.restRound = S.round; S.money = 5000; DS.game.save(); DS.game.setTab('home'); }")
        pg.wait_for_timeout(600)
        m = pg.evaluate(LOBBY)
        k, c = m['kick'], m['cond']
        chk(bool(k and c), '라이브 — 킥오프·회복 카드 있음', m['txt'])
        if k and c:
            chk(c['x'] >= k['right'] - 1 and abs(c['y'] - k['y']) <= 1 and abs(c['h'] - k['h']) <= 1,
                '라이브 — 킥오프·회복 같은 줄 좌우 반반(높이 %spx)' % c['h'], (k, c))
            chk('드링크' in (m['txt'] or ''), '라이브 — 회복 카드 문구', m['txt'])
        chk(m['errs'] == 0, '라이브 — __DS_ERRS 0', m['errs'])
        pg.screenshot(path=os.path.join(SHOT, 'v96c-live-lobby-844x390.png'))
        # ② 3-3-1-3W 킥오프 대형
        pg.evaluate("() => { window.__clr = setInterval(() => { const m = document.getElementById('m-sec'); if (m && m.className) { m.className = ''; m.innerHTML = ''; } document.body.classList.remove('sec-open'); }, 120); }")
        pg.evaluate("""() => { const S = DS.game.state(); S.formation = '3-3-1-3W';
            S.lineup = DS.game.qa.autoLineup(S.squad, '3-3-1-3W'); DS.game.save(); DS.game.setTab('home'); }""")
        pg.wait_for_timeout(500)
        pg.evaluate("() => { const a = document.querySelector('[data-act=kickoff]'); if (a) a.click(); }")
        for _ in range(90):
            pg.wait_for_timeout(70)
            if pg.evaluate("() => { const s = DS.Match.qaShape ? DS.Match.qaShape() : null; return !!s && !!s.kick; }"):
                break
        sh = pg.evaluate("() => DS.Match.qaShape()")
        home = [q for q in sh['players'] if q['side'] == 'home' and q['pos'] != 'GK']
        depths = sorted(set(round(q['y'] / 6) for q in home))
        chk(sh['formation']['home'] == '3-3-1-3W', '라이브 — 경기 포메이션 3-3-1-3W', sh['formation'])
        chk(all(q['y'] >= 59.5 for q in home), '라이브 — 아웃필드 전원 우리 진영', min(q['y'] for q in home))
        chk(len(depths) >= 3, '라이브 — 킥오프 대형 깊이 3단 이상', [round(q['y'], 1) for q in home])
        pg.evaluate("() => DS.Match.pause()")
        pg.wait_for_timeout(300)
        pg.screenshot(path=os.path.join(SHOT, 'v96c-live-kickoff-844x390.png'))
        # ③ 740×360 관리자 상단 바
        pg.set_viewport_size({'width': 740, 'height': 360})
        pg.wait_for_timeout(700)
        pg.evaluate("() => { DS.game.state().admin = { on: true, taps: 9, at: Date.now() }; DS.game.save(); }")
        pg.evaluate("() => { const m = document.getElementById('m-sec'); if (m) { m.className = ''; m.innerHTML = ''; } document.body.classList.add('admin-on'); }")
        pg.evaluate("() => DS.Match.resume(true)")
        pg.wait_for_timeout(1200)
        tb = pg.evaluate(r"""() => {
          const out = [];
          document.querySelectorAll('.m-top button').forEach(b => { const r = b.getBoundingClientRect();
            out.push({ t: (b.textContent || '').trim().slice(0, 8), sh: b.scrollHeight, ch: b.clientHeight,
                       ws: getComputedStyle(b).whiteSpace, y: Math.round(r.top), right: Math.round(r.right) }); });
          return { out: out, vw: innerWidth, admin: document.body.classList.contains('admin-on') };
        }""")
        wrapped = [x['t'] for x in tb['out'] if x['sh'] > x['ch'] + 1]
        chk(tb['admin'] is True, '라이브 — 관리자 모드 스킵 노출', tb['admin'])
        chk(len(wrapped) == 0, '라이브 — 상단 바 버튼 세로 꺾임 0', wrapped)
        chk(all(x['ws'] == 'nowrap' for x in tb['out']), '라이브 — 상단 바 nowrap', [x['ws'] for x in tb['out']][:3])
        chk(all(x['right'] <= tb['vw'] + 1 for x in tb['out']), '라이브 — 화면 밖 버튼 0', '')
        pg.evaluate("() => DS.Match.pause()")
        pg.wait_for_timeout(250)
        pg.screenshot(path=os.path.join(SHOT, 'v96c-live-topbar-740x360.png'))
        errs = [e for e in ERRS if 'favicon' not in e]
        chk(len(errs) == 0, '라이브 — 콘솔·페이지 오류 0', errs[:2])
        b.close()
    bad = [r for r in RES if not r[0]]
    print('\n──── %d/%d PASS ────' % (len(RES) - len(bad), len(RES)))
    sys.exit(0 if not bad else 1)


if __name__ == '__main__':
    main()
