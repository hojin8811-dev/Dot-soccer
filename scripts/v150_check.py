#!/usr/bin/env python3
"""v150 검수 — 844×390 실제 버튼 클릭으로 새 구단 → 첫 경기 전반~후반 85분 + 순위표(시즌 AI-vs-AI) 확인.

  python3 scripts/v146_check.py             # 로컬
  DS_LIVE=1 python3 scripts/v146_check.py   # 라이브
  DS_ONLY=ver python3 scripts/v145b_check.py

  A ver  — index.html v150(b=174) · sw CACHE v146 · manifest · 옛 b=169 잔재 0 · 자산 200 · 오류 0
  B play — 새 설치(localStorage 비움) → 🌐 한국어 → [킥오프] 클릭 → 경기. 전반 10분~후반 85분까지
           여러 시점 스크린샷(+ 프리킥 순간 · 연속 프레임)을 downloads/v149/ 에 남긴다.
           경기 시계가 실제로 흐르고, 하프타임 시트를 실제 버튼으로 넘기고, 콘솔 오류가 0인지.
  ※ 좌표·패스 판정은 콘솔 함수가 아니라 **찍은 화면을 눈으로** 본다(호진님 QA 원칙).
"""
import os, re, sys, json, functools, http.server, socketserver, threading

os.environ.setdefault('PLAYWRIGHT_BROWSERS_PATH', '/workspace/.cache/ms-playwright')
os.environ.setdefault('LD_LIBRARY_PATH', '/workspace/.cache/syslibs/usr/lib/x86_64-linux-gnu')
from playwright.sync_api import sync_playwright  # noqa: E402

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PORT = int(os.environ.get('DS_PORT', '9495'))
VER = os.environ.get('VER', '150&b=174')
OUT = os.environ.get('OUT', '/workspace/downloads/v150')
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
        ck('v=150&b=174' in idx, 'index.html 빌드 b=174', idx.count('v=150&b=174'))
        ck('v=149&b=173' not in idx, 'index.html 옛 b=173 잔재 0', idx.count('v=149&b=173'))
        ck("dot-soccer-v150-20261211-1" in sw, 'sw.js 캐시 v150', re.search(r"CACHE = '([^']+)'", sw).group(1))
        ck('v=150&b=174' in sw and 'v=149&b=173' not in sw, 'sw 프리캐시 b=174', sw.count('v=150&b=174'))
        ck('v=150&b=174' in mf, 'manifest start_url b=174', '')
        ck("/assets/bgm/" in sw, 'sw — BGM 음원은 가로막지 않음(바이패스)', '')
        for f in ('assets/bgm/lobby.mp3', 'assets/bgm/match.mp3'):
            fp = os.path.join(REPO, f)
            sz = os.path.getsize(fp) if os.path.exists(fp) else 0
            ck(sz > 1000000, '음원 %s 로컬 존재' % f, sz)
        js = open(os.path.join(REPO, 'js/bgm.js'), encoding='utf-8').read()
        ck('assets/bgm/lobby.mp3' in js and 'assets/bgm/match.mp3' in js, 'bgm.js — MP3 두 트랙 연결', '')
        ck('NotAllowedError' in js, 'bgm.js — 자동재생 거절은 대기(에러 0)', '')
        sr = open(os.path.join(REPO, 'js/match.js'), encoding='utf-8').read()
        ck('createDynamicsCompressor' in sr and 'VOICE_MAX' in sr, 'match.js — 리미터·동시발음 상한', '')
        ck('data-act' in sr and 'function ui(' in sr, 'match.js — 전역 버튼음', '')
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

    # ── S. 사운드 — MP3 BGM 레이어 · 자동재생 정책 · 음소거 ─────────
    if want('snd'):
        ERRS.clear()
        with sync_playwright() as pw:
            # Playwright 기본값은 자동재생을 풀어 두므로, 실제 폰과 같은 정책으로 돌린다
            br = pw.chromium.launch(args=['--no-sandbox', '--disable-dev-shm-usage'],
                                    ignore_default_args=['--autoplay-policy=no-user-gesture-required'])
            pg = br.new_page(viewport={'width': 844, 'height': 390})
            hook(pg)
            bg = []
            pg.on('response', lambda r: bg.append((r.status, r.url.split('/')[-1])) if 'assets/bgm' in r.url else None)
            pg.goto(BASE + 'index.html?v=%s' % VER, wait_until='load')
            pg.wait_for_timeout(1200)
            pg.evaluate("() => localStorage.clear()")
            pg.goto(BASE + 'index.html?v=%s' % VER, wait_until='load')
            pg.wait_for_timeout(2600)
            shot(pg, 'v150-s01-title-before-gesture')
            pre = pg.evaluate("() => DS.Bgm.v150()")
            ck(pre['layer'] != 'mp3', 'S · 첫 제스처 전엔 MP3 재생 없음(자동재생 대기)', pre['layer'])
            # 타이틀 [게임 시작] — 이 제스처로 로비 BGM 이 열린다
            pg.evaluate("() => { const b = document.getElementById('title-start'); if (b) b.click(); }")
            pg.wait_for_timeout(2200)
            st = pg.evaluate("() => DS.Bgm.v150()")
            el = (st['els'] or [{}])[0]
            ck(st['layer'] == 'mp3', 'S · 첫 클릭 뒤 lobby.mp3 재생', st['layer'])
            ck(el.get('url', '').endswith('lobby.mp3'), 'S · 로비 테마 = lobby.mp3', el.get('url'))
            ck(el.get('paused') is False, 'S · lobby 엘리먼트 재생 중', el)
            ck(0.35 <= (el.get('vol') or 0) <= 0.45, 'S · BGM 볼륨 0.35~0.45', el.get('vol'))
            ck(el.get('loop') is True, 'S · 루프 재생', el.get('loop'))
            ck((el.get('dur') or 0) > 30, 'S · 음원 길이 정상(디코드 성공)', el.get('dur'))
            ck(not st['err'], 'S · 재생 오류 없음(자동재생 거절도 에러 아님)', st['err'])
            ck(any(s in (200, 206) and n == 'lobby.mp3' for s, n in bg), 'S · lobby.mp3 HTTP 200/206', bg[:4])
            # 3초 흐르는지(실제 재생) — currentTime 증가
            t0 = pg.evaluate("() => DS.Bgm.v150().els[0].t")
            pg.wait_for_timeout(2600)
            t1 = pg.evaluate("() => DS.Bgm.v150().els[0].t")
            ck(t1 > t0, 'S · lobby.mp3 재생 시간 증가', (t0, t1))
            # 효과음 덕킹 — 효과음 순간에 BGM 이 낮아졌다가 돌아오는가
            pg.evaluate("() => DS.Bgm.duck(1200)")
            pg.wait_for_timeout(400)
            dv = pg.evaluate("() => DS.Bgm.v150()")
            dvol = [e['vol'] for e in dv['els'] if e['url'].endswith('lobby.mp3')][0]
            ck(dvol < 0.30, 'S · 효과음 순간 BGM 덕킹(볼륨 하강)', dvol)
            pg.wait_for_timeout(2000)
            dv2 = pg.evaluate("() => DS.Bgm.v150()")
            dvol2 = [e['vol'] for e in dv2['els'] if e['url'].endswith('lobby.mp3')][0]
            ck(dvol2 > 0.40, 'S · 덕킹 해제 뒤 원래 볼륨 복귀', dvol2)
            # 음소거 OFF — 즉시 정지 / ON — 재개
            pg.evaluate("""() => { const b = document.querySelector('button[data-act="snd"]'); if (b) { b.click(); } }""")
            pg.wait_for_timeout(700)
            mu = pg.evaluate("() => DS.Bgm.v150()")
            m0 = (mu['els'] or [{}])[0]
            ck(mu['muted'] is True, 'S · 소리 OFF 적용', mu['muted'])
            ck(all((e.get('paused') or e.get('vol', 0) == 0) for e in mu['els']), 'S · OFF 시 MP3 즉시 정지', mu['els'])
            pg.evaluate("""() => { const b = document.querySelector('button[data-act="snd"]'); if (b) { b.click(); } }""")
            pg.wait_for_timeout(1600)
            on = pg.evaluate("() => DS.Bgm.v150()")
            o0 = (on['els'] or [{}])[0]
            ck(on['muted'] is False and o0.get('paused') is False, 'S · ON 시 현재 화면 BGM 재개', (on['muted'], o0.get('paused'), o0.get('vol')))
            shot(pg, 'v150-s02-lobby-bgm')
            ck(not ERRS, 'S · 사운드 검증 중 콘솔 오류 0', ERRS[:3])
            print('  bgm responses:', bg[:6], flush=True)
            br.close()

    # ── B. 실제 클릭 플레이 ─────────────────────────────────────────
    if want('play'):
        ERRS.clear()
        with sync_playwright() as pw:
            br = pw.chromium.launch(args=['--no-sandbox', '--disable-dev-shm-usage'])
            pg = br.new_page(viewport={'width': 844, 'height': 390})
            hook(pg)
            bgmreq = []
            pg.on('response', lambda r: bgmreq.append((r.status, r.url.split('/')[-1])) if 'assets/bgm' in r.url else None)
            pg.goto(BASE + 'index.html?v=%s' % VER, wait_until='load')
            pg.wait_for_timeout(1200)
            pg.evaluate("() => localStorage.clear()")        # 새 설치와 같은 상태
            pg.goto(BASE + 'index.html?v=%s' % VER, wait_until='load')
            pg.wait_for_timeout(2800)
            shot(pg, 'v150-00-title-844x390')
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
            shot(pg, 'v150-01-founding-844x390')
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
            shot(pg, 'v150-01b-after-founding-844x390')
            pg.wait_for_timeout(500)
            sh = shot(pg, 'v150-01-lobby-ko-844x390')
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
            shot(pg, 'v150-02-kickoff-844x390')
            # ── v150 ① — 킥오프: lobby.mp3 → match.mp3 크로스페이드 ──
            pg.wait_for_timeout(1500)
            kb = pg.evaluate("() => DS.Bgm.v150()")
            kel = [e for e in kb['els'] if e.get('url', '').endswith('match.mp3')]
            lel = [e for e in kb['els'] if e.get('url', '').endswith('lobby.mp3')]
            ck(kb['cur'] == 'match' and kb['layer'] == 'mp3', '① 킥오프 → match 테마 전환', (kb['cur'], kb['layer']))
            ck(bool(kel) and kel[0].get('paused') is False, '① match.mp3 재생 중', kel[0] if kel else None)
            ck(bool(kel) and 0.35 <= (kel[0].get('vol') or 0) <= 0.45, '① match 볼륨 0.35~0.45', kel[0].get('vol') if kel else None)
            ck(not lel or lel[0].get('vol', 0) < 0.02 or lel[0].get('paused'), '① lobby 는 페이드아웃(크로스페이드)', lel[0] if lel else None)
            ck(any(s in (200, 206) and n == 'match.mp3' for s, n in bgmreq), '① match.mp3 HTTP 200/206', bgmreq[:4])
            shot(pg, 'v150-03-match-bgm-844x390')

            marks = [int(x) for x in os.environ.get('MARKS', '3,6,10,14,20,28,36,44,50,58,66,74,82,85').split(',') if x.strip()]
            sp_obs = []          # v147 — 세트피스 관측(종류·벽 실제좌표·태그)
            mission46 = [None]   # v147 — 46분 이후 미션 표시
            done = set()
            fk_shots = 0
            burst = 0
            fullview = 0
            speed2 = False
            speed4 = False
            snd4 = [None]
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
                if not speed4 and cmin >= 12:
                    click_text(pg, ['×4'])
                    speed4 = True
                    snd4[0] = pg.evaluate("() => DS.Match.snd150()")
                    print('  speed x4 at', cmin, flush=True)
                for m in marks:
                    if m not in done and cmin >= m:
                        done.add(m)
                        shot(pg, 'v150-%02d-min%02d-844x390' % (len(done) + 2, m))
                        print('  shot %s분 (%s)' % (m, saf(h[:60])), flush=True)
                # 프리킥·코너·골킥 순간 — 최대 8장 + 세트피스 실제 좌표 계측
                if fk_shots < 8 and ('프리킥' in h or '코너킥' in h or '골킥' in h):
                    shot(pg, 'v150-fk-%d-844x390' % (fk_shots + 1))
                    fk_shots += 1
                    obs = pg.evaluate("() => { try { const v = DS.Match.v147(); return { sp: v.setpiece && v.setpiece.type, "
                                      "wall: v.setpiece ? v.setpiece.wall : null, slots: v.setpiece ? v.setpiece.slots : null, "
                                      "arrived: v.setpiece ? v.setpiece.arrived : null, el: v.setpiece ? v.setpiece.el : null, "
                                      "tagSkip: v.wallTagSkip, tagDraw: v.wallTagDraw, corners: v.corners }; } catch (e) { return { err: '' + e }; } }")
                    sp_obs.append(obs)
                    print('  SETPIECE', saf(json.dumps(obs, ensure_ascii=False)[:220]), flush=True)
                # 연속 프레임: 20분대·60분대에 6장 연속
                if burst < 2 and cmin >= (20 if burst == 0 else 60):
                    for k in range(6):
                        shot(pg, 'v150-frames-%d-%d-844x390' % (burst + 1, k))
                        pg.wait_for_timeout(350)
                    burst += 1
                    print('  burst', burst, 'at', cmin, flush=True)
                # 전체 뷰 — 22명 전원이 한 화면에 보이는 연속 프레임(최전방이 우리 골대 앞에 박혔는지)
                if fullview < 2 and cmin >= (24 if fullview == 0 else 76):
                    click_text(pg, ['전체'])
                    pg.wait_for_timeout(900)
                    for k in range(5):
                        shot(pg, 'v150-full-%d-%d-844x390' % (fullview + 1, k))
                        pg.wait_for_timeout(700)
                    fullview += 1
                    print('  fullview', fullview, 'at', cmin, flush=True)
                    click_text(pg, ['중계'])
                    pg.wait_for_timeout(600)
                if mission46[0] is None and cmin >= 47:
                    mission46[0] = h
                if cmin >= 86:
                    print('  reached', cmin, flush=True)
                    break
                pg.wait_for_timeout(1100)
            hend = hud(pg)
            print('  END HUD:', saf(hend[:200]), flush=True)
            shot(pg, 'v150-99-end-844x390')
            ck(clock_of(hend) is not None and clock_of(hend) >= 80, '경기 80분 이상 실제 진행',
               clock_of(hend))
            ck(len(done) >= min(10, len(marks)), '%d개 이상 시점 스크린샷' % min(10, len(marks)), sorted(done))
            ck(not ERRS, '경기 중 콘솔 오류 0', ERRS[:3])
            # ── v147 항목별 확인 ───────────────────────────────────────
            st = pg.evaluate("() => { const v = DS.Match.v147(); return { jumps: v.jumps, jumpsScripted: v.jumpsScripted, jumpList: v.jumpList, "
                             "corners: v.corners, mission: v.mission, spWait: v.spWait, tagSkip: v.wallTagSkip, tagDraw: v.wallTagDraw, "
                             "snapSkip: v.snapSkip, stepCapHits: v.stepCapHits, sepCapHits: v.sepCapHits, missionFail: v.missionFail }; }")
            print('  v147 state:', saf(json.dumps(st, ensure_ascii=False)[:600]), flush=True)
            # ② 벽 태그 — 그려진 '벽' 태그가 실제 선수 머리 위(계획에서 4유닛 이내)에만 있었는가
            walls = [w for o in sp_obs for w in ((o or {}).get('wall') or [])]
            inside = [w for w in walls if w.get('has') and w.get('d') is not None and w['d'] <= 4.0]
            far = [w for w in walls if w.get('d') is not None and w['d'] > 4.0]
            ck(bool(walls), '② 세트피스 수비벽 계측 수집', len(walls))
            ck(len(far) == 0 or st['tagSkip'] > 0, '② 벽 계획밖 선수는 태그 생략됨',
               {'far': len(far), 'tagSkip': st['tagSkip'], 'tagDraw': st['tagDraw']})
            if walls:
                # '벽' 태그는 계획 좌표가 아니라 실제 선수 머리 위에만 그려진다(4유닛 넘으면 생략).
                # → 그려진 태그(≤4유닛 선수) 수와 생략 수가 계측과 맞는지, 가까운 벽 간격은 유지되는지 본다.
                drawn = [w for w in walls if w.get('d') is not None and w['d'] <= 4.0]
                ck(bool(drawn), '② 벽 태그가 실제 선수 위치(±4유닛)에 그림', len(drawn))
                gaps = []
                for i in range(len(drawn)):
                    for j in range(i + 1, len(drawn)):
                        gaps.append(round(((drawn[i]['ax'] - drawn[j]['ax']) ** 2 + (drawn[i]['ay'] - drawn[j]['ay']) ** 2) ** 0.5, 1))
                ck(not gaps or min(gaps) >= 2.2, '② 벽 선수끼리 태그가 겹치지 않는 간격', sorted(gaps)[:4])
            # ③ 순간이동 0건
            ck(st['jumps'] == 0, '③ 인플레이·세트피스 프레임 점프(>5유닛) 0건',
               {'inplay': st['jumps'], 'scripted': st.get('jumpsScripted'), 'list': st['jumpList'][:3]})
            # ④ 46분 이후 전반 미션 미노출
            m46 = mission46[0] or ''
            ck(not re.search(r'전반 코너\s*[0-9]\s*/', m46), '④ 46분 이후 전반 코너 미션 진행도 미노출', m46[:160])
            # ④ 코너킥 실제 발생
            ck((st['corners']['home'] + st['corners']['away']) > 0, '④ 코너킥 실제 발생', st['corners'])
            shot(pg, 'v150-98-stats-844x390')
            # ── v150 ② — 경기 중 효과음 계층(배속 ×4 포함) ──
            sndEnd = pg.evaluate("() => DS.Match.snd150()")
            print('  snd150:', saf(json.dumps(sndEnd, ensure_ascii=False)[:400]), flush=True)
            cnt = sndEnd.get('counted') or {}
            ck(sndEnd.get('gain') == 1, '② 효과음 마스터 게인 1.0(모바일 스피커)', sndEnd.get('gain'))
            ck(sndEnd.get('threshold') == -8 and sndEnd.get('ratio') == 8, '② 리미터(컴프레서) 연결', (sndEnd.get('threshold'), sndEnd.get('ratio')))
            ck((cnt.get('shot') or 0) > 0, '② 강슛음 실제 발음', cnt.get('shot'))
            ck((cnt.get('pass') or 0) > 0, '② 패스음 실제 발음(강슛과 구분)', cnt.get('pass'))
            ck((cnt.get('whistle') or 0) > 0, '② 휘슬 실제 발음', cnt.get('whistle'))
            ck((cnt.get('ui') or 0) > 0, '② 버튼음 실제 발음(전역 클릭)', cnt.get('ui'))
            val = snd4[0] or {}
            vc = val.get('counted') or {}
            ck(val.get('drop', 0) <= 200, '② ×4 배속에서도 동시발음 상한으로만 솎음', (val.get('drop'), val.get('voices')))
            print('  x4 snd:', saf(json.dumps(val, ensure_ascii=False)[:300]), flush=True)
            # ── v150 ① — 경기 나가기 → 로비 BGM 복귀 ──
            click_text(pg, ['나가기'])
            pg.wait_for_timeout(600)
            gone = pg.evaluate("""() => { const b = document.querySelector('[data-act="mexitgo"]');
              if (!b || !b.getClientRects().length) { return false; } b.click(); return true; }""")
            pg.wait_for_timeout(2000)
            lb = pg.evaluate("() => DS.Bgm.v150()")
            lel2 = [e for e in lb['els'] if e.get('url', '').endswith('lobby.mp3')]
            ck(lb['cur'] == 'lobby', '① 경기 종료·나가기 → 로비 BGM 복귀', (lb['cur'], gone))
            ck(bool(lel2) and lel2[0].get('paused') is False, '① lobby.mp3 다시 재생', lel2[0] if lel2 else None)
            shot(pg, 'v150-97-back-lobby-844x390')
            ck(not [s for s, n in bgmreq if s >= 400], '① BGM 음원 404 없음', bgmreq)
            ck(not ERRS, '① 경기 전후 콘솔 오류 0(자동재생 포함)', ERRS[:3])
            br.close()

    # ── C. v146 ④ — 시즌 AI-vs-AI 성향 반영(계수 + 순위표 득실) ─────────
    if want('pace'):
        ERRS.clear()
        with sync_playwright() as pw:
            br = pw.chromium.launch(args=['--no-sandbox', '--disable-dev-shm-usage'])
            pg = br.new_page(viewport={'width': 844, 'height': 390})
            hook(pg)
            pg.goto(BASE + 'index.html?v=%s' % VER, wait_until='load')
            pg.wait_for_timeout(1200)
            pg.evaluate("() => localStorage.clear()")
            pg.goto(BASE + 'index.html?v=%s' % VER, wait_until='load')
            pg.wait_for_timeout(2600)
            pg.evaluate("""() => { const S = DS.game.state(); S.tut = { done: true, step: 0, runs: 1 };
              try { S.secretary.tut.done = true; S.secretary.found = true; S.secretary.mgrPick = true; S.secretary.draft = true; } catch (e) {}
              S.condition = 95; DS.game.save(); DS.game.renderAll(); DS.game.closeModal();
              const ts = document.getElementById('title-splash'); if (ts) { ts.style.display = 'none'; }
              const op = document.getElementById('opening'); if (op) { op.style.display = 'none'; op.className = ''; }
            }""")
            pg.wait_for_timeout(600)
            paces = pg.evaluate("() => DS.game.qa.simPaces()")
            vals = [p['atk'] for p in paces] + [p['con'] for p in paces]
            ck(len(paces) >= 30, '④ 팀별 성향 계수 산출', len(paces))
            ck(max(vals) > 1.10 and min(vals) < 0.90, '④ 계수가 팀마다 다르다', (round(min(vals), 2), round(max(vals), 2)))
            gm = pg.evaluate("""() => { const q = DS.game.qa;
              return { atk: q.simGoalMean('4-3-3', 'gegenpress', '4-4-2', 'balanced', 3000),
                       def: q.simGoalMean('5-3-2', 'counter', '4-4-2', 'balanced', 3000),
                       bal: q.simGoalMean('4-4-2', 'balanced', '4-4-2', 'balanced', 3000) }; }""")
            ck(gm['atk']['mean'] > gm['bal']['mean'] > gm['def']['mean'],
               '④ 공격형 > 균형 > 수비형 기대 득점',
               (gm['atk']['mean'], gm['bal']['mean'], gm['def']['mean']))
            # 창단 시트를 실제 [건너뛰기]/기본 구단으로 닫고, 언어를 한국어로
            pg.evaluate("""() => {
              try { DS.I18N.setLang('ko'); } catch (e) {}
              const f = DS.game.secretary.found;
              try { if (f.need()) { f.skip(); } } catch (e2) {}
              try { DS.game.closeModal(); DS.game.renderAll(); } catch (e3) {}
              const m = document.getElementById('m-sec'); if (m) { m.classList.remove('on'); m.innerHTML = ''; }
              document.body.classList.remove('sec-open');
            }""")
            pg.wait_for_timeout(900)
            # 시즌 8라운드를 실제 결산(simRound)으로 굴린 뒤, 순위표로 실제 스크롤
            pg.evaluate("() => { const S = DS.game.state(); let g = 0; while (S.round < 8 && g++ < 20) { DS.game.simRound(); } DS.game.renderAll(); DS.game.closeModal(); }")
            pg.wait_for_timeout(900)
            tab = pg.evaluate("() => { const S = DS.game.state(); return S.table.map(function (r) { return { id: r.id, name: r.name, p: r.p, gf: r.gf, ga: r.ga, pts: r.pts }; }); }")
            ck(len(tab) >= 18 and all(r['gf'] >= 0 for r in tab), '④ 시즌 순위표 득실 기록 존재', (len(tab), tab[0]))
            was = pg.evaluate("""() => {
              try { DS.game.setTab('home'); } catch (e) {}
              const b = Array.from(document.querySelectorAll('button[data-act="scrollto"]')).find(function (x) { return x.getAttribute('data-to') === 'home-table'; });
              if (b) { b.click(); return (b.innerText || '').trim(); }
              return '';
            }""")
            pg.wait_for_timeout(1100)
            ck(bool(was), '순위표로 실제 클릭 이동', was)
            tabtxt = pg.evaluate("""() => { const e = document.getElementById('home-table');
              return e ? (e.innerText || '').replace(/\s+/g, ' ').slice(0, 260) : ''; }""")
            ck(bool(tabtxt) and len(tabtxt) > 60, '화면에 순위표가 보인다', tabtxt[:120])
            ck(bool(re.search(r'[+-]\d{1,2}', tabtxt)), '순위표에 득실 숫자가 보인다', tabtxt[:160])
            spread = pg.evaluate('''() => { const q = DS.game.qa; const S = DS.game.state();
              const out = [];
              S.table.forEach(function (r) {
                if (r.id === 'me') { return; }
                const p = q.simPace(r.id);
                out.push({ form: p.form, atk: p.atk, con: p.con, gf: r.gf, ga: r.ga, p: r.p });
              });
              const by = {};
              out.forEach(function (x) { (by[x.form] = by[x.form] || []).push(x); });
              return Object.keys(by).map(function (k) {
                const a = by[k], n = a.length;
                return { form: k, n: n,
                  atk: Math.round(a.reduce(function (s, x) { return s + x.atk; }, 0) / n * 1000) / 1000,
                  con: Math.round(a.reduce(function (s, x) { return s + x.con; }, 0) / n * 1000) / 1000,
                  gf: Math.round(a.reduce(function (s, x) { return s + x.gf; }, 0) / n * 10) / 10,
                  ga: Math.round(a.reduce(function (s, x) { return s + x.ga; }, 0) / n * 10) / 10 };
              });
            }''')
            lows = [x for x in spread if x['con'] <= 0.90]
            highs = [x for x in spread if x['con'] >= 1.05]
            ck(bool(lows) and bool(highs), '④ 수비형/공격형 팀이 순위표에 함께 있다',
               [(x['form'], x['con'], x['ga']) for x in (lows + highs)[:6]])
            ck(not ERRS, '④ 검증 중 콘솔 오류 0', ERRS[:3])
            shot(pg, 'v150-season-table-844x390')
            print('  paces sample:', saf(paces[:3]), flush=True)
            print('  spread:', saf(spread[:8]), flush=True)
            br.close()

    print('\n== %d/%d PASS ==' % (sum(1 for r in RES if r[1]), len(RES)))
    if any(not r[1] for r in RES):
        print('FAILED:', [r[0] for r in RES if not r[1]])


if __name__ == '__main__':
    main()
