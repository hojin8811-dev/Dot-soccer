#!/usr/bin/env python3
"""v177 라이브 검수 — 실제 https://hojin8811-dev.github.io/Dot-soccer/ 에서 844×390 실클릭.

  타이틀 → 창단식(감독 택1 → 카드 5장 → [뽑기 끝내기] 1클릭) → 로비(이기면 순위 줄 · 상단바)
  → 클럽 감독실([감독 교체] 첫 화면) → 유소년(졸업/중도 방출 문구 · 액션 바 불투명)
  python3 scripts/v177_live.py
"""
import os, sys, json
os.environ.setdefault('LD_LIBRARY_PATH', '/workspace/.libs/root/usr/lib/x86_64-linux-gnu:/workspace/.libs/root/lib/x86_64-linux-gnu')
from playwright.sync_api import sync_playwright

LIVE = 'https://hojin8811-dev.github.io/Dot-soccer/'
OUT = os.environ.get('OUT', '/workspace/downloads/v177')
os.makedirs(OUT, exist_ok=True)
RES, ERRS, HERR = [], [], []


def ck(ok, name, detail=''):
    RES.append((name, bool(ok), str(detail)))
    print(('PASS ' if ok else 'FAIL ') + name + (('  [' + str(detail)[:280] + ']') if detail != '' else ''), flush=True)


def shot(pg, name):
    pg.screenshot(path=os.path.join(OUT, name + '.png'))


HIT_JS = """(sel) => {
  const e = document.querySelector(sel);
  if (!e) return null;
  const r = e.getBoundingClientRect();
  const cx = r.left + Math.min(r.width - 2, Math.max(2, r.width / 2));
  const cy = Math.min(window.innerHeight - 2, Math.max(2, r.top + r.height / 2));
  const hit = document.elementFromPoint(cx, cy);
  let node = hit, isBtn = false;
  while (node && node !== document) { if (node.tagName === 'BUTTON' || (node.getAttribute && node.getAttribute('data-act'))) { isBtn = true; break; } node = node.parentNode; }
  return { y: Math.round(r.top), b: Math.round(r.bottom), inside: r.top >= 0 && r.bottom <= window.innerHeight + .5 && r.width > 4, hitBtn: isBtn };
}"""

BOX_JS = '(sel) => { const e=document.querySelector(sel); if(!e) return null; const r=e.getBoundingClientRect(); return {x:r.left,y:r.top,w:r.width,h:r.height}; }'


def box(pg, sel):
    return pg.evaluate(HIT_JS, sel)


def tap(pg, sel, dy=24):
    bb = pg.evaluate(BOX_JS, sel)
    if not bb:
        return False
    pg.mouse.click(bb['x'] + bb['w'] / 2, min(389, bb['y'] + min(dy, bb['h'] / 2)))
    return True


def up(pg, sel):
    return pg.evaluate("(s) => !!document.querySelector(s)", sel)


def dismiss(pg, w=844, h=390, rounds=10):
    for _ in range(rounds):
        if pg.evaluate("() => { const s=document.getElementById('m-sec'); return !!(s&&s.classList.contains('on')); }"):
            done = False
            for sel in ('#m-sec [data-act="sectskip"]', '#m-sec [data-act="secclose"]'):
                try:
                    pg.click(sel, timeout=1400); done = True; break
                except Exception:
                    continue
            if not done:
                pg.mouse.click(w - 24, h - 15)
            pg.wait_for_timeout(600); continue
        if pg.evaluate("() => { const o=document.getElementById('opening'); return !!(o&&o.classList.contains('on')); }"):
            try:
                pg.click('#op-skip', timeout=1600)
            except Exception:
                pass
            pg.wait_for_timeout(600); continue
        if pg.evaluate("() => { const t=document.querySelector('.title-splash'); return !!(t && !t.classList.contains('ts-gone') && getComputedStyle(t).display!=='none' && t.getBoundingClientRect().height>40); }"):
            pg.mouse.click(w // 2, int(h * 0.45)); pg.wait_for_timeout(900); continue
        if pg.evaluate("() => { const m=document.getElementById('modal'); return !!(m&&m.classList.contains('on')); }"):
            try:
                pg.click('#modal [data-act="closemodal"]', timeout=1600)
            except Exception:
                pass
            pg.wait_for_timeout(500); continue
        break


def founded(pg):
    tap(pg, '#title-start', 14); pg.wait_for_timeout(1400)
    tap(pg, '[data-act="fdcountry"][data-c="KR"]', 14); pg.wait_for_timeout(1000)
    tap(pg, '[data-act="fddone"]', 14); pg.wait_for_timeout(1100)
    tap(pg, '[data-act="fdmpick"]', 24); pg.wait_for_timeout(1400)
    for _ in range(8):
        if not tap(pg, '[data-act="fddflip"]:not(.on)', 30):
            break
        pg.wait_for_timeout(300)
    tap(pg, '[data-act="fddraftdone"]', 28); pg.wait_for_timeout(1000)
    done1 = pg.evaluate("() => ({ conf: !!document.querySelector('[data-act=\\\"fddcommit\\\"]'), draft: !!document.querySelector('.fdd-card') })")
    if done1['conf']:
        tap(pg, '[data-act="fddcommit"]', 14); pg.wait_for_timeout(1600)
    dismiss(pg)
    return done1


with sync_playwright() as p:
    b = p.chromium.launch()
    ctx = b.new_context(viewport={'width': 844, 'height': 390}, locale='ko-KR')
    pg = ctx.new_page()
    pg.on('pageerror', lambda e: ERRS.append('pageerror: ' + str(e)[:200]))
    pg.on('console', lambda m: ERRS.append('console: ' + m.text[:160]) if m.type == 'error' and 'Failed to load' not in m.text else None)
    pg.on('response', lambda r: HERR.append('%s %s' % (r.status, r.url)) if r.status >= 400 and 'favicon' not in r.url and 'mangomarket' not in r.url else None)
    pg.goto(LIVE + 'index.html?admin=1', wait_until='load')
    pg.wait_for_timeout(2800)
    q = pg.evaluate("() => { const s=[...document.querySelectorAll('script[src]')].map(x=>x.getAttribute('src')).filter(x=>/game\\.js/.test(x))[0]||''; return s; }")
    ck('v=177&b=208' in q, 'L1 라이브 쿼리 v=177&b=208', q)
    css = pg.evaluate("() => [...document.querySelectorAll('link[rel=\"stylesheet\"]')].map(x=>x.getAttribute('href')).filter(h=>/v177/.test(h||''))")
    ck(bool(css), 'L2 라이브 css/v177.css 로드', css)
    shot(pg, 'v177-live-01-title')
    d1 = founded(pg)
    ck(d1['conf'] or (not d1['draft']), 'L3 창단 3/3 [뽑기 끝내기] 1클릭 → 다음 단계', d1)
    shot(pg, 'v177-live-02-lobby')
    line = pg.evaluate("() => { const e=document.querySelector('.lb-rankchg'); if(!e) return null; const r=e.getBoundingClientRect(); return {txt:e.textContent.trim(), inside:(r.top>=0&&r.bottom<=390)}; }")
    ck(bool(line) and ('이기면' in (line['txt'] or '')) and line['inside'], 'L4 홈 이기면 순위 한 줄', line)
    shot(pg, 'v177-live-03-rank')
    pg.evaluate("() => { const b=document.querySelector('#tabbar [data-tab=\"club\"]'); if(b) b.click(); }")
    pg.wait_for_timeout(900)
    tap(pg, '[data-hub="club:tactics"]', 16); pg.wait_for_timeout(1200)
    m1 = box(pg, '#modal [data-act="mgrmodal"]')
    ck(bool(m1) and m1['inside'] and m1['hitBtn'], 'L5 감독실 [감독 교체] 첫 화면 안·클릭', m1)
    shot(pg, 'v177-live-04-manager')
    try:
        pg.click('#modal [data-act="closemodal"]', timeout=3000); pg.wait_for_timeout(600)
    except Exception:
        pass
    tap(pg, '[data-hub="club:youth"]', 16); pg.wait_for_timeout(1200)
    txt = pg.evaluate("() => { const m=document.getElementById('modal'); return m ? m.innerText : ''; }")
    ck(('졸업 매각' in txt) and ('중도 방출' in txt) and ('아카데미 방출 (이적료 없음)' not in txt), 'L6 유소년 문구 구분', '')
    bg = pg.evaluate("() => { const e=document.querySelector('#modal .youth-acts'); if(!e) return null; const s=getComputedStyle(e); return { img: s.backgroundImage }; }")
    ck(bool(bg) and bg['img'] != 'none' and 'rgba(' not in bg['img'], 'L7 유소년 액션 바 배경 불투명', bg)
    shot(pg, 'v177-live-05-youth')
    ck(len(ERRS) == 0 and len(HERR) == 0, 'L8 콘솔 오류 0 · 404 0', ERRS[:2] + HERR[:2])
    print('\n==== %d PASS / %d FAIL ====' % (sum(1 for r in RES if r[1]), sum(1 for r in RES if not r[1])))
    b.close()
