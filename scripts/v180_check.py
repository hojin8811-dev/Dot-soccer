#!/usr/bin/env python3
"""v180 검수 — 경기력 체감 UP(완급·연쇄콤보·리드패스·대형변신·0.8초 태그).
844×390 모바일 가로 실클릭으로 창단 → 킥오프 → ×1/×2 관전 → 결과서까지 손으로 누른다.

  A ver   — ?v=180&b=211 · sw CACHE v180 · v180-tags.js 사전(6개 언어)
  B boot  — js 문법 0 · 부팅 콘솔/404 0
  C play  — 실경기: 태그가 피치에 뜨고(계측 marks/drew) 연쇄·리드패스가 발동한다
  D shot  — 844×390 · 390×844 스크린샷(태그·대형)
  E end   — 스킵으로 90분 → 결과서 정상 · 콘솔 0
  Z       — 콘솔 오류 0 · 404 0

  python3 scripts/v180_check.py
  DS_ONLY=C python3 scripts/v180_check.py
"""
import os, sys, re, json, functools, http.server, socketserver, threading
os.environ.setdefault('LD_LIBRARY_PATH', '/workspace/.libs/root/usr/lib/x86_64-linux-gnu:/workspace/.libs/root/lib/x86_64-linux-gnu')
from playwright.sync_api import sync_playwright

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PORT = int(os.environ.get('DS_PORT', '9671'))
ONLY = [s for s in os.environ.get('DS_ONLY', '').split(',') if s]
OUT = os.environ.get('OUT', '/workspace/downloads/v180/shots')
os.makedirs(OUT, exist_ok=True)
LIVE = bool(os.environ.get('DS_LIVE'))
BASE = ('https://hojin8811-dev.github.io/Dot-soccer/' if LIVE else 'http://127.0.0.1:%d/' % PORT)
Q = '?v=180&b=211'
RES, ERRS, HERR = [], [], []

BOX_JS = '(sel) => { const e=document.querySelector(sel); if(!e) return null; const r=e.getBoundingClientRect(); return {x:r.left,y:r.top,w:r.width,h:r.height,b:r.bottom}; }'


def want(s):
    return (not ONLY) or (s in ONLY)


def ck(ok, name, detail=''):
    RES.append((name, bool(ok), str(detail)))
    print(('PASS ' if ok else 'FAIL ') + name + (('  [' + str(detail)[:340] + ']') if detail != '' else ''), flush=True)


class H(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a):
        pass


socketserver.TCPServer.allow_reuse_address = True
srv = socketserver.TCPServer(('127.0.0.1', PORT), functools.partial(H, directory=REPO))
threading.Thread(target=srv.serve_forever, daemon=True).start()


def hook(pg):
    pg.on('pageerror', lambda e: ERRS.append('pageerror: ' + str(e)[:220]))

    def _resp(r):
        try:
            if r.status >= 400 and 'favicon' not in r.url and 'mangomarket' not in r.url:
                HERR.append('%s %s' % (r.status, r.url))
        except Exception:
            pass
    pg.on('response', _resp)

    def _con(m):
        if m.type != 'error':
            return
        t = m.text[:200]
        if 'Failed to load resource' in t or 'favicon' in t or 'mangomarket' in t:
            return
        ERRS.append('console: ' + t)
    pg.on('console', _con)


def shot(pg, name):
    pg.screenshot(path=os.path.join(OUT, name + '.png'))


def box(pg, sel):
    return pg.evaluate(BOX_JS, sel)


def tap(pg, sel, dy=18):
    bb = pg.evaluate(BOX_JS, sel)
    if not bb:
        return False
    y = min(388, bb['y'] + min(dy, max(6, bb['h'] / 2)))
    pg.mouse.click(bb['x'] + bb['w'] / 2, y)
    return True


def title_up(pg):
    return pg.evaluate("()=>{const t=document.getElementById('title-splash'); return !!(t && !t.classList.contains('ts-gone') && getComputedStyle(t).display!=='none' && t.getBoundingClientRect().height>40);}")


def opening_up(pg):
    return pg.evaluate("()=>{const o=document.getElementById('opening'); return !!(o&&o.classList.contains('on'));}")


def dismiss(pg, w=844, h=390, rounds=10):
    for _ in range(rounds):
        if pg.evaluate("()=>{const s=document.getElementById('m-sec'); return !!(s&&s.classList.contains('on'));}"):
            done = False
            for sel in ('#m-sec [data-act="sectskip"]', '#m-sec [data-act="secclose"]'):
                try:
                    pg.click(sel, timeout=1200); done = True; break
                except Exception:
                    continue
            if not done:
                pg.mouse.click(w - 24, h - 15)
            pg.wait_for_timeout(550); continue
        if opening_up(pg):
            try:
                pg.click('#op-skip', timeout=1600)
            except Exception:
                pass
            pg.wait_for_timeout(600); continue
        if title_up(pg):
            pg.mouse.click(w // 2, int(h * 0.45)); pg.wait_for_timeout(900); continue
        if pg.evaluate("()=>{const m=document.getElementById('modal'); return !!(m&&m.classList.contains('on'));}"):
            if pg.is_visible('#modal [data-act="closemodal"]'):
                pg.click('#modal [data-act="closemodal"]')
            else:
                pg.keyboard.press('Escape')
            pg.wait_for_timeout(500); continue
        break


def found(pg, en=False):
    pg.goto(BASE + 'index.html?admin=1', wait_until='load')
    pg.wait_for_timeout(1700)
    try:
        pg.click('.ia-btn', timeout=4000); pg.wait_for_timeout(400)
        pg.click('[data-ialang="%s"]' % ('en' if en else 'ko'), timeout=2500); pg.wait_for_timeout(900)
    except Exception:
        pass
    pg.click('#title-start', timeout=6000); pg.wait_for_timeout(1200)
    if not pg.evaluate("()=>!!document.querySelector('[data-act=\"fdcountry\"]')"):
        dismiss(pg)
        return          # 이미 창단된 구단 — 창단 흐름은 건너뛴다
    pg.click('[data-act="fdcountry"].on, [data-act="fdcountry"][data-c="KR"]', timeout=9000); pg.wait_for_timeout(950)
    pg.click('[data-act="fddone"]', timeout=9000); pg.wait_for_timeout(950)
    pg.click('[data-act="fdmgrlater"]', timeout=9000); pg.wait_for_timeout(1150)
    for _ in range(6):
        if not pg.evaluate("()=>document.querySelectorAll('[data-act=\"fddflip\"]:not(.on)').length"):
            break
        pg.click('[data-act="fddflip"]:not(.on)', timeout=6000); pg.wait_for_timeout(240)
    pg.click('[data-act="fddraftdone"]', timeout=8000); pg.wait_for_timeout(800)
    try:
        pg.click('[data-act="fddcommit"]', timeout=5000)
    except Exception:
        pass
    pg.wait_for_timeout(1600)
    dismiss(pg)


def close_modal(pg, rounds=4):
    for _ in range(rounds):
        if not pg.evaluate("()=>{const m=document.getElementById('modal'); return !!(m&&m.classList.contains('on'));}"):
            return
        done = False
        for sel in ('#modal [data-act="closemodal"]', '#modal .sheet-x'):
            try:
                pg.click(sel, timeout=800); done = True; break
            except Exception:
                continue
        if not done:
            pg.keyboard.press('Escape')
        pg.wait_for_timeout(420)


def clear_overlays(pg, rounds=10):
    """킥오프 직후 뜨는 튜토리얼 시트·웹툰 컷인·일시정지를 유저처럼 걷어낸다."""
    for _ in range(rounds):
        did = False
        if pg.evaluate("()=>{const s=document.getElementById('m-sec'); return !!(s&&s.classList.contains('on'));}"):
            for sel in ('#m-sec [data-act="sectskip"]', '#m-sec [data-act="secclose"]'):
                try:
                    pg.click(sel, timeout=900); did = True; break
                except Exception:
                    continue
            pg.wait_for_timeout(420)
        if pg.evaluate("()=>{const o=document.getElementById('m-overlay'); return !!(o&&o.classList.contains('on')&&o.querySelector('[data-act=\"tutskip\"]'));}"):
            try:
                pg.click('#m-overlay [data-act="tutskip"]', timeout=1200); did = True
            except Exception:
                pass
            pg.wait_for_timeout(420)
        if pg.evaluate("()=>{const c=document.getElementById('m-cutin'); return !!(c&&c.classList.contains('on'));}"):
            pg.mouse.click(422, 300); did = True; pg.wait_for_timeout(420)
        if pg.evaluate("()=>!!(DS.Match&&DS.Match.paused&&DS.Match.running)"):
            pg.evaluate("()=>{const b=document.getElementById('m-pause'); if(b) b.click(); else DS.Match.resume(true);}")
            did = True
            pg.wait_for_timeout(420)
        if not did:
            break
    pg.wait_for_timeout(300)


def kickoff(pg):
    close_modal(pg)
    pg.evaluate("()=>{const b=document.querySelector('[data-act=\"kickoff\"]'); if(b) b.click();}")
    pg.wait_for_timeout(2600)
    clear_overlays(pg)



def tab(pg, name):
    pg.evaluate("(t)=>{const b=document.querySelector('#tabbar [data-tab=\"'+t+'\"]'); if(b) b.click();}", name)
    pg.wait_for_timeout(800)


def end_season(pg):
    pg.evaluate("()=>{for(let i=0;i<45;i++){ if(!DS.game.state()||DS.game.state().seasonOver) break; DS.game.simRound(); }}")
    pg.wait_for_timeout(900)


def open_review(pg):
    tab(pg, 'home')
    pg.wait_for_timeout(700)
    if not pg.evaluate("()=>!!document.querySelector('#screen-home [data-act=\"seasonreview\"]')"):
        return False
    pg.evaluate("()=>{document.querySelector('#screen-home [data-act=\"seasonreview\"]').click();}")
    pg.wait_for_timeout(1500)
    if pg.evaluate("()=>!!document.querySelector('#modal [data-act=\"awtoreview\"]')"):
        pg.evaluate("()=>{document.querySelector('#modal [data-act=\"awtoreview\"]').click();}")
        pg.wait_for_timeout(1500)
    return True


def sheet_txt(pg):
    return pg.evaluate("()=>{const m=document.getElementById('modal'); return m?m.innerText.replace(/\\s+/g,' '):'';}")

# ══════════════════════════════════════════ A
def sec_A(pg):
    html = open(os.path.join(REPO, 'index.html'), encoding='utf-8').read()
    sw = open(os.path.join(REPO, 'sw.js'), encoding='utf-8').read()
    n_new = len(re.findall(r'v=180&b=211', html))
    n_old = len(re.findall(r'v=179&b=210', html))
    ck(n_new >= 290 and n_old == 0, 'A1 버전 쿼리', '?v=180&b=211 %d곳 · 옛 쿼리 %d' % (n_new, n_old))
    ck('dot-soccer-v180-20261215-1' in sw, 'A2 sw CACHE', 'dot-soccer-v180-20261215-1')
    ck('js/i18n/v180-tags.js' in html and 'js/i18n/v180-tags.js' in sw, 'A3 v180 태그 사전', 'index+sw')
    pg.goto(BASE + 'index.html' + Q, wait_until='load'); pg.wait_for_timeout(1700)
    langs = pg.evaluate("""()=>{
      const I=DS.I18N, out={};
      ['en','ja','zhtw','vi','es','pt'].forEach(function(l){
        const d=I.DICT[l]||{}; out[l]=d['⚡ 침투']||null;
      });
      out.t_en = I.t ? I.t('↗ 오버랩') : '';
      return out;
    }""")
    ck(all(langs.get(k) for k in ('en', 'ja', 'zhtw', 'vi', 'es', 'pt')), 'A4 6개 언어 태그 키', json.dumps(langs, ensure_ascii=False)[:220])


# ══════════════════════════════════════════ B
def sec_B(pg):
    bad = []
    for f in ('js/match.js', 'js/i18n/v180-tags.js', 'js/game.js', 'sw.js'):
        try:
            msg = pg.evaluate("(src)=>{try{new Function(src); return '';}catch(e){return String(e.message);}}",
                              open(os.path.join(REPO, f), encoding='utf-8').read())
        except Exception as e:
            msg = str(e)
        if msg:
            bad.append(f + ': ' + msg)
    ck(not bad, 'B1 js 문법', '; '.join(bad)[:220] or '4파일 0')
    pg.goto(BASE + 'index.html' + Q, wait_until='load'); pg.wait_for_timeout(2400)
    ck(not ERRS, 'B2 부팅 콘솔 오류 0', '; '.join(ERRS)[:220] or '0')
    ck(not HERR, 'B3 HTTP 404 0', '; '.join(HERR)[:220] or '0')
    hooks = pg.evaluate("()=>({v:typeof (DS.Match&&DS.Match.v180), q:typeof (DS.Match&&DS.Match.qaV180)})")
    ck(hooks['v'] == 'function' and hooks['q'] == 'function', 'B4 v180 훅', json.dumps(hooks))


# ══════════════════════════════════════════ C
def sec_C(pg):
    found(pg)
    ck(pg.evaluate("()=>!!document.querySelector('[data-act=\"kickoff\"]')"), 'C1 창단 후 킥오프 버튼', '실클릭 경로')
    kickoff(pg)
    ck(pg.evaluate("()=>!!(DS.Match&&DS.Match.running)"), 'C2 킥오프 → 경기 시작', '')
    pg.wait_for_timeout(1200)
    clear_overlays(pg)
    shot(pg, 'v180-844x390-kickoff')
    # ×1로 12초 관전(실제 프레임)
    pg.evaluate("()=>{const b=document.querySelector('#m-speeds [data-act=\"speed\"][data-v=\"1\"]'); if(b) b.click();}")
    pg.wait_for_timeout(12000)
    a = pg.evaluate("()=>DS.Match.v180()")
    clear_overlays(pg)
    shot(pg, 'v180-844x390-play-x1')
    # ×2로 10초
    pg.evaluate("()=>{const b=document.querySelector('#m-speeds [data-act=\"speed\"][data-v=\"2\"]'); if(b) b.click();}")
    pg.wait_for_timeout(10000)
    b = pg.evaluate("()=>DS.Match.v180()")
    clear_overlays(pg)
    shot(pg, 'v180-844x390-play-x2')
    pg.evaluate("()=>{const b=document.querySelector('#m-speeds [data-act=\"speed\"][data-v=\"1\"]'); if(b) b.click();}")
    pg.wait_for_timeout(400)
    # 태그가 실제로 떠 있는 프레임을 잡는다(엔진 상태로 확인 후 그 순간 촬영 — 연출 조작 없음)
    got = 0
    for i in range(60):
        pg.wait_for_timeout(250)
        lv = pg.evaluate("()=>DS.Match.v180().live")
        if lv:
            shot(pg, 'v180-tag-%02d_%s' % (got, lv[0]['kind']))
            got += 1
            if got >= 5:
                break
    print('   태그 프레임 %d장' % got, flush=True)
    ck(b['frames'] > 600, 'C3 실경기 프레임 진행', 'frames=%d' % b['frames'])
    ck(b['marks'] > 0, 'C4 0.8초 태그 발동', 'marks=%d skip=%d drew=%d' % (b['marks'], b['markSkip'], b['drew']))
    ck(b['lead']['n'] > 0, 'C5 리드 패스', 'n=%d avg=%s' % (b['lead']['n'], b['lead']['avg']))
    ch = b['chain']
    ck(sum(ch.values()) > 0, 'C6 역할 연쇄 콤보', json.dumps(ch, ensure_ascii=False))
    ck(b['run']['run'] + b['run']['overlap'] + b['run']['switch'] > 0, 'C7 연쇄 런/오버랩', json.dumps(dict(b['run']), ensure_ascii=False))
    ck(b['jog'] > 0 and b['sprint'] > 0, 'C8 완급 대비(조깅·스프린트 둘 다)', 'jog=%d sprint=%d' % (b['jog'], b['sprint']))
    ck(b['shape']['atkW'] > 0 and b['shape']['defW'] > 0, 'C9 공격 폭 / 수비 백라인 폭', json.dumps(b['shape'], ensure_ascii=False))
    print('   v180 metrics:', json.dumps({k: b[k] for k in ('lead', 'chain', 'run', 'open', 'openBig', 'jog', 'sprint', 'pressTri', 'paint', 'lineCall', 'marks', 'drew', 'shape')}, ensure_ascii=False), flush=True)
    return b


# ══════════════════════════════════════════ D
def sec_D(pg):
    # 세로형(390×844)에서도 태그·대형이 화면 안에 읽히는지
    pg.set_viewport_size({'width': 390, 'height': 844})
    pg.wait_for_timeout(1500)
    shot(pg, 'v180-390x844-play')
    pg.set_viewport_size({'width': 844, 'height': 390})
    pg.wait_for_timeout(1200)
    shot(pg, 'v180-844x390-back')
    n = len([f for f in os.listdir(OUT) if f.endswith('.png')])
    ck(n >= 4, 'D1 스크린샷 4장 이상', '%d장' % n)



# ══════════════════════════════════════════ L — 라이브
def sec_L(pg):
    pg.goto(BASE + 'index.html' + Q, wait_until='load'); pg.wait_for_timeout(2600)
    hooks = pg.evaluate("()=>({v:typeof (DS.Match&&DS.Match.v180), q:typeof (DS.Match&&DS.Match.qaV180), tag:(DS.I18N&&DS.I18N.DICT.en&&DS.I18N.DICT.en['⚡ 침투'])||null, promo:(DS.I18N&&DS.I18N.DICT.en&&DS.I18N.DICT.en['승급 계약'])||null})")
    ck(hooks['v'] == 'function' and hooks['q'] == 'function', 'L1 라이브 v180 훅', json.dumps(hooks, ensure_ascii=False)[:200])
    ck(hooks['tag'] and hooks['promo'], 'L2 라이브 사전(태그·승급)', json.dumps(hooks, ensure_ascii=False)[:120])
    ck(not ERRS, 'L3 라이브 콘솔 0', '; '.join(ERRS)[:200] or '0')
    ck(not HERR, 'L4 라이브 404 0', '; '.join(HERR)[:200] or '0')
    shot(pg, 'v180-live-boot')


# ══════════════════════════════════════════ F — 승급 블록 영어
def sec_F(pg):
    """1부 승격 시즌 결산 시트의 감독 승급 블록이 en 모드에서 로마자 0."""
    pg.goto(BASE + 'index.html?admin=1', wait_until='load')
    pg.wait_for_timeout(1800)
    pg.evaluate("()=>{ try { if (DS.Match && DS.Match.running) { DS.Match.stop(); } } catch(e){} }")
    dismiss(pg)
    found(pg, en=True)
    ck(pg.evaluate("()=>DS.I18N.lang") == 'en', 'F0 영어 모드', '')
    end_season(pg)
    pg.wait_for_timeout(1800)
    # 실제 시즌 결산(rv) 위에 '승격 시즌' 상태만 얹는다 — 문장은 게임이 그리는 그대로
    out = pg.evaluate("""() => {
      const S = DS.game.state();
      if (!S.seasonOver || !S.seasonReview) { return 'no-review'; }
      const rv = S.seasonReview;
      rv.awSeen = 1;
      rv.division = 2; rv.rank = 2; rv.outcome = '승격';
      rv.nextDivision = 1; rv.tvPromo = 1;
      if (!rv.promoted || !rv.promoted.length) { rv.promoted = [{ name: 'Hangang FC' }, { name: 'Jecheon Herbal' }]; }
      rv.promo = { pending: true, to: 'eun', name: 'Kim Coach', fromName: '동', toName: '은',
                   why: '2부 승격 플레이오프 승리', cost: 12000 };
      DS.I18N.misses = {};
      DS.game.closeModal(); DS.game.act('seasonreview');
      return 'ok';
    }""")
    pg.wait_for_timeout(1600)
    ck(out == 'ok', 'F1 승격 결산 시트 열림', out)
    t = sheet_txt(pg)
    shot(pg, 'v180-F1-review-promo-en')
    # 승급 블록 본문(계약 줄)까지 스크롤해 눈으로 확인
    pg.evaluate("()=>{const b=document.querySelector('#modal .sheet-body')||document.querySelector('#modal .sheet-b'); if(b) b.scrollTop=260;}")
    pg.wait_for_timeout(600)
    shot(pg, 'v180-F2-review-promo-en-scroll')
    pg.evaluate("()=>{const b=document.querySelector('#modal .sheet-body')||document.querySelector('#modal .sheet-b'); if(b) b.scrollTop=99999;}")
    pg.wait_for_timeout(500)
    shot(pg, 'v180-F3-review-bottom-en')
    # 승급 블록이 실제로 떠 있는지
    ck('Manager promotion' in t or 'promotion' in t.lower(), 'F2 승급 블록 표시', t[:160])
    # 로마자 잔재 — 승급 블록에서 실제로 나오던 조각
    roman = ['Gamdok', 'Seunggeup', 'Jagyeok', 'Seunggyeok', 'Peulreiopeu', 'Chegyeol',
             'Gamdoksileseo', 'Dong →', 'Eun', 'Boo', 'Deunggeup', 'Seungri', 'Sijeun']
    hits = [r for r in roman if r in t]
    ck(not hits, 'F3 승급 블록 로마자 0', str(hits) or '0')
    # 이 블록에서 한글이 남았는지(고유명 제외)
    ko = [w for w in ['승급', '감독실', '전용 오라', '등급', '승격 플레이오프 승리'] if w in t]
    ck(not ko, 'F4 승급 블록 한글 0', str(ko) or '0')
    want = ['Bronze → Silver', 'Promotion contract', 'Manager promotion', 'Won the promotion playoff']
    miss = [w for w in want if w not in t]
    ck(not miss, 'F5 승급 문장 실측', str(miss) or '%d문장' % len(want))
    mk = pg.evaluate("()=>Object.keys(DS.I18N.misses||{})")
    promo_miss = [k for k in mk if any(x in k for x in ['승급', '감독실', '오라', '등급', '승격 플레이오프'])]
    ck(not promo_miss, 'F6 사전 미스 0(승급 관련)', str(promo_miss)[:200] or '0')

# ══════════════════════════════════════════ E
def sec_E(pg):
    pg.evaluate("()=>{DS.game.admin.set(true);}")
    pg.wait_for_timeout(300)
    pg.evaluate("()=>{const b=document.querySelector('#m-skip'); if(b) b.click();}")
    pg.wait_for_timeout(4200)
    rep = pg.evaluate("()=>({on: !!(document.getElementById('modal')&&document.getElementById('modal').classList.contains('on')), txt: (document.getElementById('modal')||{}).innerText?document.getElementById('modal').innerText.slice(0,60):'', score: DS.Match.homeScore+':'+DS.Match.awayScore})")
    shot(pg, 'v180-844x390-report')
    ck(rep['on'], 'E1 스킵 → 결과서', json.dumps(rep, ensure_ascii=False)[:220])
    close_modal(pg)
    pg.wait_for_timeout(600)
    ck(not ERRS, 'E2 경기 후 콘솔 오류 0', '; '.join(ERRS)[:220] or '0')


def main():
    with sync_playwright() as pw:
        br = pw.chromium.launch(args=['--disable-dev-shm-usage'])
        pg = br.new_page(viewport={'width': 844, 'height': 390})
        hook(pg)
        try:
            if want('A'):
                sec_A(pg)
            if want('B'):
                sec_B(pg)
            if want('C') or want('D') or want('E'):
                sec_C(pg)
            if want('D'):
                sec_D(pg)
            if want('E'):
                sec_E(pg)
            if want('F'):
                sec_F(pg)
            if want('L'):
                sec_L(pg)
        finally:
            if not ERRS and not HERR:
                ck(True, 'Z 콘솔 오류 0 · 404 0', '0')
            else:
                ck(False, 'Z 콘솔 오류 0 · 404 0', ('; '.join(ERRS)[:200] + ' | ' + '; '.join(HERR)[:160]))
            n = len(RES)
            ok = len([r for r in RES if r[1]])
            print('\n== %d PASS / %d FAIL (총 %d)' % (ok, n - ok, n), flush=True)
            json.dump([{'n': r[0], 'ok': r[1], 'd': r[2]} for r in RES], open(os.path.join(OUT, 'result.json'), 'w'), ensure_ascii=False, indent=1)
            br.close()
    return 0 if all(r[1] for r in RES) else 1


sys.exit(main())
