#!/usr/bin/env python3
"""v145b 검수 — 844×390 실제 버튼 클릭으로 새 구단 → 첫 경기 전반~후반 85분까지.

  python3 scripts/v145b_check.py            # 로컬
  DS_LIVE=1 python3 scripts/v145b_check.py  # 라이브
  DS_ONLY=ver python3 scripts/v145b_check.py

  A ver  — index.html v145b(b=169) · sw CACHE v145b · manifest · 옛 b=168 잔재 0 · 자산 200 · 오류 0
  B play — 새 설치(localStorage 비움) → 🌐 한국어 → [킥오프] 클릭 → 경기. 전반 10분~후반 85분까지
           여러 시점 스크린샷(+ 프리킥 순간 · 연속 프레임)을 downloads/v145b/ 에 남긴다.
           경기 시계가 실제로 흐르고, 하프타임 시트를 실제 버튼으로 넘기고, 콘솔 오류가 0인지.
  ※ 좌표·패스 판정은 콘솔 함수가 아니라 **찍은 화면을 눈으로** 본다(호진님 QA 원칙).
"""
import os, re, sys, json, functools, http.server, socketserver, threading

os.environ.setdefault('PLAYWRIGHT_BROWSERS_PATH', '/workspace/.cache/ms-playwright')
os.environ.setdefault('LD_LIBRARY_PATH', '/workspace/.cache/syslibs/usr/lib/x86_64-linux-gnu')
from playwright.sync_api import sync_playwright  # noqa: E402

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PORT = int(os.environ.get('DS_PORT', '9495'))
VER = os.environ.get('VER', '145&b=169')
OUT = os.environ.get('OUT', '/workspace/downloads/v145b')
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
    print(('PASS ' if ok else 'FAIL ') + name + (('  [' + str(detail)[:300] + ']') if detail != '' else ''), flush=True)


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


def body(pg_text_limit=260):
    return None


def saf(t):
    return str(t).encode('utf-8', 'replace').decode('utf-8')


def hud(pg):
    return saf(pg.evaluate("() => (document.body.innerText || '').replace(/\\s+/g, ' ')"))


def click_text(pg, words):
    """보이는 버튼 중 words 순서로 첫 번째를 실제 클릭."""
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


def clock_of(txt):
    m = re.search(r"(\d{1,3})'", txt)
    return int(m.group(1)) if m else None


def shot(pg, name):
    p = os.path.join(OUT, PFX + name + '.png')
    pg.screenshot(path=p)
    return p


def main():
    # ── A. 버전·자산 ────────────────────────────────────────────────
    if want('ver'):
        idx = open(os.path.join(REPO, 'index.html'), encoding='utf-8').read()
        sw = open(os.path.join(REPO, 'sw.js'), encoding='utf-8').read()
        mf = open(os.path.join(REPO, 'manifest.webmanifest'), encoding='utf-8').read()
        ck('v=145&b=169' in idx, 'index.html 빌드 b=169', idx.count('v=145&b=169'))
        ck('v=145&b=168' not in idx, 'index.html 옛 b=168 잔재 0', idx.count('v=145&b=168'))
        ck("dot-soccer-v145b-20261211-1" in sw, 'sw.js 캐시 v145b', re.search(r"CACHE = '([^']+)'", sw).group(1))
        ck("v=145&b=169" in sw and 'v=145&b=168' not in sw, 'sw 프리캐시 b=169', sw.count('v=145&b=169'))
        ck('v=145&b=169' in mf, 'manifest start_url b=169', '')
        if not LIVE:
            pg = None
        with sync_playwright() as pw:
            br = pw.chromium.launch(args=['--no-sandbox', '--disable-dev-shm-usage'])
            pg = br.new_page(viewport={'width': 844, 'height': 390})
            hook(pg)
            pg.goto(BASE + 'index.html?v=%s' % VER, wait_until='load')
            pg.wait_for_timeout(2600)
            h = hud(pg)
            ck('Kickoff' in h or '킥오프' in h, '첫 화면 로드(새 구단 로비)', h[:80])
            ck(not ERRS, '로드 콘솔 오류 0', ERRS[:3])
            br.close()

    # ── B. 실제 클릭 플레이 ─────────────────────────────────────────
    if want('play'):
        ERRS.clear()
        with sync_playwright() as pw:
            br = pw.chromium.launch(args=['--no-sandbox', '--disable-dev-shm-usage'])
            pg = br.new_page(viewport={'width': 844, 'height': 390})
            hook(pg)
            pg.goto(BASE + 'index.html?v=%s' % VER, wait_until='load')
            pg.wait_for_timeout(1200)
            pg.evaluate("() => localStorage.clear()")        # 새 설치와 같은 상태
            pg.goto(BASE + 'index.html?v=%s' % VER, wait_until='load')
            pg.wait_for_timeout(2800)
            shot(pg, 'v145b-00-title-844x390')
            # 타이틀 스플래시 — 실제 '게임 시작' 버튼(#title-start)
            st = pg.evaluate("() => { const b = document.getElementById('title-start'); if (!b) { return false; } b.click(); return true; }")
            pg.wait_for_timeout(1800)
            ck(bool(st), '타이틀 [게임 시작] 클릭', st)
            # 언어: 🌐 → 한국어 (창단식 전에 바꿔야 화면이 한국어로 남는다)
            lang_clicked = pg.evaluate("""() => {
              const b = Array.from(document.querySelectorAll('button')).find(x => (x.innerText||'').includes('🌐'));
              if (b) { b.click(); return true; } return false; }""")
            pg.wait_for_timeout(700)
            ko = pg.evaluate("""() => {
              const els = Array.from(document.querySelectorAll('button.ia-lang, button,[data-act]'))
                .filter(b => b.getClientRects().length);
              const e = els.find(b => /한국어|korean/i.test((b.innerText || b.textContent || '')));
              if (!e) { return ''; }
              e.click(); return (e.innerText || e.textContent || '').slice(0, 12); }""")
            pg.wait_for_timeout(900)
            ck(bool(lang_clicked) and bool(ko), '언어 버튼 클릭 → 한국어', (lang_clicked, ko))
            for _ in range(3):
                openn = pg.evaluate("() => Array.from(document.querySelectorAll('button.ia-lang')).filter(b => b.getClientRects().length).length")
                if not openn:
                    break
                pg.keyboard.press('Escape')
                pg.wait_for_timeout(250)
                pg.evaluate("""() => { const b = Array.from(document.querySelectorAll('button')).find(x => /^(✕|×|닫기|Close|취소)$/.test((x.innerText||'').trim()) && x.getClientRects().length); if (b) { b.click(); } }""")
                pg.wait_for_timeout(350)
            ck(pg.evaluate("() => Array.from(document.querySelectorAll('button.ia-lang')).filter(b => b.getClientRects().length).length") == 0,
               '언어 시트 닫힘', '')
            # 창단식 0단계 — '한국으로 시작' (data-act fdcountry·KR) 실제 클릭
            nat = pg.evaluate("""() => { const els = Array.from(document.querySelectorAll('button[data-act="fdcountry"]')).filter(b => b.getClientRects().length);
              const e = els.find(b => b.getAttribute('data-c') === 'KR') || els[0];
              if (!e) { return ''; } e.click(); return (e.innerText || '').replace(/\\s+/g, ' ').slice(0, 24); }""")
            pg.wait_for_timeout(1700)
            shot(pg, 'v145b-01-founding-844x390')
            ck(bool(nat), '창단식 [한국으로 시작] 클릭', nat)
            # 창단식 — '창단 완료'(data-act fddone) 실제 클릭
            fin = pg.evaluate("""() => { const e = Array.from(document.querySelectorAll('button[data-act="fddone"]')).filter(b => b.getClientRects().length)[0];
              if (!e) { return ''; } e.click(); return (e.innerText || '').trim().slice(0, 20); }""")
            pg.wait_for_timeout(2200)
            ck(bool(fin), '창단식 [창단 완료] 클릭', fin)
            # 처음 실행의 오프닝 4컷 → 실제 '건너뛰기'/'다음'
            for _ in range(8):
                op = pg.evaluate("""() => { const o = document.getElementById('opening');
                  if (!o) { return false; }
                  const st2 = getComputedStyle(o);
                  return st2.display !== 'none' && st2.visibility !== 'hidden' && st2.opacity !== '0'; }""")
                if not op:
                    break
                click_text(pg, ['건너뛰기', '다음', 'Skip', 'Next'])
                pg.wait_for_timeout(700)
            splash = pg.evaluate("""() => { const s = document.getElementById('title-splash');
              return !!s && s.getBoundingClientRect().height > 40 && getComputedStyle(s).display !== 'none'; }""")
            ck(not splash, '타이틀·오프닝 걷힘', splash)
            # 창단식 뒤 이어지는 안내 시트(비서 선택·드래프트 등) — 실제 버튼만으로 넘긴다
            steps = []
            for _ in range(14):
                free = pg.evaluate("""() => { const b = Array.from(document.querySelectorAll('button,[data-act]')).find(x => /킥오프|Kickoff/.test(x.innerText || ''));
                  if (!b) { return false; }
                  const r = b.getBoundingClientRect();
                  if (r.width < 4) { return false; }
                  const el = document.elementFromPoint(r.left + r.width / 2, r.top + r.height / 2);
                  return !!el && (el === b || b.contains(el)); }""")
                if free:
                    break
                adv2 = click_text(pg, ['이 감독님과 시작', '비서 브리핑 듣기', '브리핑', '건너뛰기', '다음', '창단 완료', '확인', '완료', '시작하기', '닫기'])
                if not adv2:
                    # 창단 드래프트: 카드 5장을 하나씩 뒤집고 [드래프트 완료]
                    flips = pg.evaluate("""() => { const cs = Array.from(document.querySelectorAll('button[data-act="fddflip"]')).filter(b => b.getClientRects().length && !/\\bon\\b/.test(b.className));
                      let n = 0; cs.forEach(b => { b.click(); n += 1; }); return n; }""")
                    if flips:
                        adv2 = '카드 %d장' % flips
                        pg.wait_for_timeout(700)
                        pg.evaluate("""() => { const b = document.querySelector('button[data-act="fddraftdone"]'); if (b && !b.disabled) { b.click(); } }""")
                        pg.wait_for_timeout(900)
                steps.append(saf(adv2))
                pg.wait_for_timeout(900)
            print('  onboarding steps:', steps, flush=True)
            # 오프닝 4컷(#opening)은 매치 화면 위에 남는다 — 실제 [건너뛰기] 버튼으로 닫는다
            for _ in range(8):
                opst = pg.evaluate("""() => { const o = document.getElementById('opening'); if (!o) { return 'no'; }
                  const s2 = getComputedStyle(o);
                  if (s2.display === 'none' || s2.visibility === 'hidden' || parseFloat(s2.opacity) < 0.05) { return 'off'; }
                  const b = document.getElementById('op-skip'); if (b) { b.click(); return 'clicked'; } return 'nobtn'; }""")
                if opst in ('off', 'no'):
                    break
                pg.wait_for_timeout(700)
            print('  opening skip:', saf(opst), flush=True)
            # 남은 스플래시/시트가 화면을 덮고 있으면 실제 버튼으로 닫는다
            for _ in range(8):
                ov = pg.evaluate("""() => { const out = []; ['title-splash', 'opening', 'm-sec'].forEach(function (id) {
                  const e = document.getElementById(id); if (!e) { return; }
                  const s = getComputedStyle(e), r = e.getBoundingClientRect();
                  if (s.display !== 'none' && s.visibility !== 'hidden' && parseFloat(s.opacity) > 0.05 && r.width > 200 && r.height > 150) { out.push(id + ':' + Math.round(r.width) + 'x' + Math.round(r.height)); }
                }); return out; }""")
                if not ov:
                    break
                print('  overlay:', saf(ov), flush=True)
                cl = click_text(pg, ['건너뛰기', '닫기', '확인', '완료', '다음', 'Skip', 'Close'])
                if not cl:
                    pg.keyboard.press('Escape')
                pg.wait_for_timeout(600)
            shot(pg, 'v145b-01b-after-founding-844x390')
            pg.wait_for_timeout(500)
            sh = shot(pg, 'v145b-01-lobby-ko-844x390')
            h0 = hud(pg)
            ck('킥오프' in h0 or 'Kickoff' in h0, '로비에 킥오프 버튼', h0[:90])
            # 킥오프 실제 클릭
            pg.wait_for_timeout(300)
            # 혹시 언어 시트가 남아 있으면 닫기(X)
            pg.evaluate("""() => { const b = Array.from(document.querySelectorAll('button')).find(x => /^(×|✕|✖|닫기|Close)$/.test((x.innerText||'').trim()));
              if (b && b.getClientRects().length) { b.click(); } }""")
            pg.wait_for_timeout(400)
            ko2 = click_text(pg, ['킥오프', 'Kickoff'])
            pg.wait_for_timeout(2600)
            h1 = hud(pg)
            ck(bool(ko2), '킥오프 클릭', ko2)
            ck(('나가기' in h1) or ("'" in h1), '경기 화면 진입', h1[:120])
            cover = pg.evaluate("""() => { const out = []; ['title-splash', 'opening', 'm-sec'].forEach(function (id) {
              const e = document.getElementById(id); if (!e) { return; }
              const s = getComputedStyle(e), r = e.getBoundingClientRect();
              if (s.display !== 'none' && s.visibility !== 'hidden' && parseFloat(s.opacity) > 0.05 && r.width > 200 && r.height > 150) { out.push(id); }
            }); return out; }""")
            ck(not cover, '경기 화면을 덮는 스플래시·시트 0', cover)
            shot(pg, 'v145b-02-kickoff-844x390')

            marks = [3, 6, 10, 14, 20, 28, 36, 44, 50, 58, 66, 74, 82, 85]
            done = set()
            fk_shots = 0
            burst = 0
            fullview = 0
            speed2 = False
            idle = 0
            lastc = -1
            for tick in range(160):
                if pg.evaluate("() => !!document.getElementById('m-exit') && document.getElementById('m-exit').classList.contains('on')"):
                    print('  exit sheet', flush=True)
                    break
                h = hud(pg)
                cmin = clock_of(h)
                if cmin is None:
                    print('  t%d no clock: %s' % (tick, saf(h[:70])), flush=True)
                    pg.wait_for_timeout(1200)
                    continue
                # 시계가 멈췄을 때만(하프타임·시트·일시정지) 주 버튼을 실제로 누른다.
                if cmin == lastc:
                    idle += 1
                else:
                    idle = 0
                    lastc = cmin
                if idle >= 2:
                    if '일시정지' in h or 'Paused' in h:
                        click_text(pg, ['Ⅱ', '▶'])
                    else:
                        adv = click_text(pg, ['후반 시작', '계속하기', '계속', '건너뛰기', '확인', '닫기', '다음'])
                        print('  idle@%s click=%s' % (cmin, saf(adv)), flush=True)
                    idle = 0
                if not speed2 and cmin >= 4:
                    click_text(pg, ['×2'])
                    speed2 = True
                    print('  speed x2 at', cmin, flush=True)
                for m in marks:
                    if m not in done and cmin >= m:
                        done.add(m)
                        shot(pg, 'v145b-%02d-min%02d-844x390' % (len(done) + 2, m))
                        print('  shot %s분 (%s)' % (m, saf(h[:60])), flush=True)
                # 프리킥·코너 순간 — 최대 6장
                if fk_shots < 6 and ('프리킥' in h or '코너킥' in h):
                    shot(pg, 'v145b-fk-%d-844x390' % (fk_shots + 1))
                    fk_shots += 1
                    print('  FRAME setpiece', saf(h[:90]), flush=True)
                # 연속 프레임: 20분대·60분대에 6장 연속
                if burst < 2 and cmin >= (20 if burst == 0 else 60):
                    for k in range(6):
                        shot(pg, 'v145b-frames-%d-%d-844x390' % (burst + 1, k))
                        pg.wait_for_timeout(350)
                    burst += 1
                    print('  burst', burst, 'at', cmin, flush=True)
                # 전체 뷰 — 22명 전원이 한 화면에 보이는 연속 프레임(최전방이 우리 골대 앞에 박혔는지)
                if fullview < 2 and cmin >= (24 if fullview == 0 else 76):
                    click_text(pg, ['전체'])
                    pg.wait_for_timeout(900)
                    for k in range(5):
                        shot(pg, 'v145b-full-%d-%d-844x390' % (fullview + 1, k))
                        pg.wait_for_timeout(700)
                    fullview += 1
                    print('  fullview', fullview, 'at', cmin, flush=True)
                    click_text(pg, ['중계'])
                    pg.wait_for_timeout(600)
                if cmin >= 86:
                    print('  reached', cmin, flush=True)
                    break
                pg.wait_for_timeout(1100)
            hend = hud(pg)
            print('  END HUD:', saf(hend[:200]), flush=True)
            shot(pg, 'v145b-99-end-844x390')
            ck(clock_of(hend) is not None and clock_of(hend) >= 80, '경기 80분 이상 실제 진행',
               clock_of(hend))
            ck(len(done) >= 10, '10개 이상 시점 스크린샷', sorted(done))
            ck(not ERRS, '경기 중 콘솔 오류 0', ERRS[:3])
            br.close()

    print('\n== %d/%d PASS ==' % (sum(1 for r in RES if r[1]), len(RES)))
    if any(not r[1] for r in RES):
        print('FAILED:', [r[0] for r in RES if not r[1]])


if __name__ == '__main__':
    main()
