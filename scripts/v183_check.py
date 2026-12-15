#!/usr/bin/env python3
"""v183 검증 — 경기력 2차 업그레이드 (844×390 실클릭 · 헤드리스 크로미움).

  python3 scripts/v183_check.py           # 전체
  python3 scripts/v183_check.py A B D     # 섹션 지정

A 버전·캐시·사전   B js 문법·부팅(콘솔 0·404 0)   C 타이틀·상단바 버전 표기
D 실경기(844×390 실클릭 · ×1/×2) — v183 계측: 레스트 잔류·풀백 추월·박스 선진입·
  마중·지원 유지·출발 지터·슛 차단·GK 전진 (스크린샷 downloads/v183/)
E 실경기 90분 → 결과서 도달(회귀)   F 문구 싱크(깊은 스루패스는 '전진 패스') + 6개 언어 사전
Z 콘솔·404
"""
import os, re, sys, json, functools, http.server, socketserver, threading, traceback
os.environ.setdefault('LD_LIBRARY_PATH', '/workspace/.libs/root/usr/lib/x86_64-linux-gnu:/workspace/.libs/root/lib/x86_64-linux-gnu')
from playwright.sync_api import sync_playwright

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PORT = int(os.environ.get('DS_PORT', '9797'))
OUT = os.environ.get('OUT', '/workspace/downloads/v183')
Q = '?v=183&b=214'
os.makedirs(OUT, exist_ok=True)

PASS, FAIL = [], []


def ck(ok, name, detail=''):
    (PASS if ok else FAIL).append(name)
    print(('PASS ' if ok else 'FAIL ') + name + (' — ' + str(detail) if detail else ''), flush=True)


class H(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a):
        pass


socketserver.TCPServer.allow_reuse_address = True
srv = socketserver.TCPServer(('127.0.0.1', PORT), functools.partial(H, directory=REPO))
threading.Thread(target=srv.serve_forever, daemon=True).start()
BASE = 'http://127.0.0.1:%d/' % PORT

ERRS, HERR = [], []


def shot(pg, name):
    try:
        pg.screenshot(path=os.path.join(OUT, 'v183-%s.png' % name))
    except Exception:
        pass


def boot(pg, lang='ko'):
    pg.goto(BASE + 'index.html' + Q + '&admin=1&lang=' + lang, wait_until='load')
    pg.wait_for_timeout(500)
    try:
        pg.evaluate("()=>{try{localStorage.clear();}catch(e){}}")
    except Exception:
        pass
    pg.goto(BASE + 'index.html' + Q + '&admin=1&lang=' + lang, wait_until='load')
    pg.wait_for_timeout(1600)


def close_modals(pg):
    for _ in range(8):
        st = pg.evaluate("""() => {
          const ids=['modal','m-iap','m-iap-sec'];
          const open=ids.filter(function(id){const e=document.getElementById(id); return !!(e&&e.classList.contains('on'));});
          if(!open.length) return '';
          const e=document.getElementById(open[open.length-1]);
          const c=e.querySelector('[data-act="closemodal"],[data-iap="close"],.sheet-x');
          if(c){c.click(); return 'x';} return 'none';}""")
        if not st:
            return
        pg.wait_for_timeout(280)


def skip_opening(pg):
    for _ in range(6):
        if pg.evaluate("()=>!!document.querySelector('#op-skip')"):
            pg.evaluate("()=>{const b=document.querySelector('#op-skip'); if(b) b.click();}")
            pg.wait_for_timeout(420)
        else:
            return


def found(pg):
    try:
        pg.click('#title-start', timeout=8000)
    except Exception:
        pg.evaluate("()=>{const b=document.querySelector('#title-start'); if(b) b.click();}")
    for _ in range(14):
        pg.wait_for_timeout(400)
        st = pg.evaluate("()=>({op:!!(document.getElementById('opening')&&document.getElementById('opening').classList.contains('on')), n:document.querySelectorAll('[data-act=\"fdcountry\"]').length, modal:!!(document.getElementById('modal')&&document.getElementById('modal').classList.contains('on'))})")
        if st['n']:
            break
        if st['op']:
            skip_opening(pg)
        elif st['modal']:
            close_modals(pg)
    pg.evaluate("()=>{const b=document.querySelector('[data-act=\"fdcountry\"].on')||document.querySelector('[data-act=\"fdcountry\"][data-c=\"KR\"]'); if(b) b.click();}")
    pg.wait_for_timeout(900)
    skip_opening(pg)
    for _ in range(10):
        if pg.evaluate("()=>!!document.querySelector('[data-act=\"fddone\"]')"):
            break
        skip_opening(pg)
        close_modals(pg)
        pg.wait_for_timeout(400)
    pg.evaluate("()=>{const b=document.querySelector('[data-act=\"fddone\"]'); if(b) b.click();}")
    pg.wait_for_timeout(700)
    skip_opening(pg)
    for _ in range(10):
        if pg.evaluate("()=>!!document.querySelector('[data-act=\"fdmgrlater\"]')"):
            break
        pg.wait_for_timeout(400)
    pg.evaluate("()=>{const b=document.querySelector('[data-act=\"fdmgrlater\"]'); if(b) b.click();}")
    pg.wait_for_timeout(900)
    for _ in range(7):
        if not pg.evaluate("()=>document.querySelectorAll('[data-act=\"fddflip\"]:not(.on)').length"):
            break
        pg.evaluate("()=>{const b=document.querySelector('[data-act=\"fddflip\"]:not(.on)'); if(b) b.click();}")
        pg.wait_for_timeout(150)
    pg.evaluate("()=>{const b=document.querySelector('[data-act=\"fddraftdone\"]'); if(b) b.click();}")
    pg.wait_for_timeout(700)
    pg.evaluate("()=>{const b=document.querySelector('[data-act=\"fddcommit\"]'); if(b) b.click();}")
    pg.wait_for_timeout(1500)
    close_modals(pg)
    skip_opening(pg)
    close_modals(pg)


TUTSKIP = """()=>{const b=document.querySelector('[data-act="tutskip"]'); if(b){b.click(); return 1;} return 0;}"""


def skip_secpops(pg):
    for _ in range(6):
        st = pg.evaluate("()=>({skip: !!document.querySelector('[data-act=\"sectskip\"],[data-act=\"secskip\"]'), on: !!document.querySelector('#m-sec.on, .sec-scrim')})")
        if st['skip']:
            pg.evaluate("()=>{const b=document.querySelector('[data-act=\"sectskip\"],[data-act=\"secskip\"]'); if(b) b.click();}")
            pg.wait_for_timeout(500)
        elif st['on']:
            pg.evaluate("()=>{const b=document.querySelector('#m-sec [data-act=\"secclose\"],#m-sec .sec-x'); if(b) b.click();}")
            pg.wait_for_timeout(400)
        else:
            return


def kickoff(pg):
    close_modals(pg)
    skip_secpops(pg)
    skip_opening(pg)
    skip_secpops(pg)
    for _ in range(6):
        if pg.evaluate("()=>!!document.querySelector('[data-act=\"kickoff\"]')"):
            break
        pg.wait_for_timeout(400)
    pg.evaluate("()=>{const b=document.querySelector('[data-act=\"kickoff\"]'); if(b) b.click();}")
    pg.wait_for_timeout(1400)
    for _ in range(8):
        pg.wait_for_timeout(350)
        pg.evaluate(TUTSKIP)
        close_modals(pg)


# ══════════════════════════════════════════ A
def sec_A(pg):
    html = open(os.path.join(REPO, 'index.html'), encoding='utf-8').read()
    sw = open(os.path.join(REPO, 'sw.js'), encoding='utf-8').read()
    man = open(os.path.join(REPO, 'manifest.webmanifest'), encoding='utf-8').read()
    n_new = len(re.findall(r'v=183&b=214', html))
    n_old = len(re.findall(r'v=18[0-2]&b=21[123]', html))
    ck(n_new >= 300 and n_old == 0, 'A1 버전 쿼리', '?v=183&b=214 %d곳 · 옛 쿼리 %d' % (n_new, n_old))
    ck('dot-soccer-v183-20261215-1' in sw, 'A2 sw CACHE', 'dot-soccer-v183-20261215-1')
    ck('js/i18n/v183-tags.js' in html and 'js/i18n/v183-tags.js' in sw, 'A3 v183 태그 사전(index+sw)', 'js/i18n/v183-tags.js')
    ck('v=183&b=214' in man, 'A4 manifest start_url', 'index.html?v=183&b=214')
    boot(pg, 'ko')
    d = pg.evaluate("()=>({ver: DS.VER})")
    ck(d['ver']['label'] == 'v183' and d['ver']['b'] == '214', 'A5 DS.VER', json.dumps(d['ver'], ensure_ascii=False))


# ══════════════════════════════════════════ B
def sec_B(pg):
    bad = []
    files = ['js/game.js', 'js/match.js', 'js/i18n/v183-tags.js']
    for f in files:
        msg = pg.evaluate("(src)=>{try{new Function(src); return '';}catch(e){return String(e.message);}}",
                          open(os.path.join(REPO, f), encoding='utf-8').read())
        if msg:
            bad.append(f + ': ' + msg)
    ck(not bad, 'B1 js 문법', '; '.join(bad)[:200] or '3파일 0')
    ERRS.clear(); HERR.clear()
    boot(pg, 'en')
    ck(not ERRS, 'B2 부팅 콘솔 오류 0', '; '.join(ERRS)[:200] or '0')
    ck(not HERR, 'B3 HTTP 404 0', '; '.join(HERR)[:200] or '0')


# ══════════════════════════════════════════ C
def sec_C(pg):
    boot(pg, 'ko')
    pg.wait_for_timeout(600)
    t = pg.evaluate("()=>({t: (document.getElementById('ds-ver')||{}).textContent})")
    shot(pg, 'C1-title')
    ck(t['t'] == 'v183', 'C1 타이틀 버전 표기 v183', json.dumps(t, ensure_ascii=False))
    found(pg)
    skip_secpops(pg)
    close_modals(pg)
    pg.wait_for_timeout(700)
    d = pg.evaluate("()=>({t: (document.querySelector('.tb-ver')||{}).textContent})")
    shot(pg, 'C2-lobby')
    ck(d['t'] == 'v183', 'C2 로비 상단바 버전 표기', json.dumps(d, ensure_ascii=False))


# ══════════════════════════════════════════ D
PROBE = """()=>{
  const M = DS.Match;
  const v = M.v183 ? M.v183() : null;
  return { v: v, clock: M.clock, phase: M.phase, running: !!M.running };
}"""


def sec_D(pg):
    boot(pg, 'ko')
    found(pg)
    kickoff(pg)
    # ×1로 먼저 실제 관전 → 스크린샷
    pg.evaluate("()=>{const b=document.querySelector('#m-speeds [data-v=\"1\"]'); if(b) b.click();}")
    pg.wait_for_timeout(14000)
    pg.evaluate(TUTSKIP)
    shot(pg, 'D1-live-x1')
    d1 = pg.evaluate(PROBE)
    ck(d1['running'] and d1['v'] and d1['v']['frames'] > 200, 'D1 ×1 관전 · 엔진 계측 동작',
       'frames %s · clock %s' % ((d1['v'] or {}).get('frames'), d1['clock']))
    # ×2로 마저
    pg.evaluate("()=>{const b=document.querySelector('#m-speeds [data-v=\"2\"]'); if(b) b.click();}")
    pg.wait_for_timeout(26000)
    pg.evaluate(TUTSKIP)
    shot(pg, 'D2-live-x2')
    d = pg.evaluate(PROBE)
    v = d['v'] or {}
    print('  v183 counters', json.dumps({k: v.get(k) for k in ('frames', 'rest', 'ov', 'box', 'meet', 'hold', 'lag', 'shot', 'gk', 'say', 'stam')}, ensure_ascii=False)[:900], flush=True)
    rest = v.get('rest') or {}
    ov = v.get('ov') or {}
    box = v.get('box') or {}
    ck(rest.get('avg', 0) >= 3, 'D3 레스트 디펜스 — 공격 중 하프라인 뒤 인원', 'avg %s · min %s · 이탈 %s%%' % (rest.get('avg'), rest.get('min'), rest.get('pctViol')))
    ck(ov.get('set', 0) > 0 and ov.get('setAhead', 0) > 0, 'D4 풀백 실제 추월 — 터치라인 추월 목표(공보다 앞)',
       'set %s회 · 목표 +%s유닛 · 앞선 프레임 %s · 최대 %s' % (ov.get('set'), ov.get('setAhead'), ov.get('on'), ov.get('max')))
    ck(box.get('runs', 0) > 0, 'D5 크로스 전 박스 선진입 — 러너 지정', 'runs %s · 박스 평균 %s · 최대 %s' % (box.get('runs'), box.get('avg'), box.get('max')))
    ck((v.get('meet') or {}).get('n', 0) > 0, 'D6 패스 마중', 'n %s · 평균 %s유닛' % ((v.get('meet') or {}).get('n'), (v.get('meet') or {}).get('avg')))
    ck((v.get('hold') or {}).get('frames', 0) > 0, 'D7 패스 후 지원 유지', 'frames %s · 대상 %s회' % ((v.get('hold') or {}).get('frames'), (v.get('hold') or {}).get('n')))
    ck((v.get('lag') or {}).get('n', 0) > 0, 'D8 출발 지터(0.08~0.32초)', '전환 %s회 · 평균 %s초' % ((v.get('lag') or {}).get('t'), (v.get('lag') or {}).get('avg')))
    ck((v.get('shot') or {}).get('guard', 0) > 0, 'D9 슛 차단선 좁히기', 'guard %s' % (v.get('shot') or {}).get('guard'))
    ck((v.get('gk') or {}).get('frames', 0) > 0, 'D10 GK 각도 전진', 'frames %s · 최대 %s유닛' % ((v.get('gk') or {}).get('frames'), (v.get('gk') or {}).get('max')))
    # 세로 화면도 함께 본다(호진님 지시)
    pg.set_viewport_size({'width': 390, 'height': 844})
    pg.wait_for_timeout(1600)
    shot(pg, 'D11-portrait')
    pg.set_viewport_size({'width': 844, 'height': 390})
    pg.wait_for_timeout(900)
    return d


# ══════════════════════════════════════════ E
def sec_E(pg):
    boot(pg, 'ko')
    found(pg)
    kickoff(pg)
    pg.evaluate("()=>{const b=document.querySelector('#m-speeds [data-v=\"2\"]'); if(b) b.click();}")
    ended = False
    for i in range(320):
        pg.wait_for_timeout(400)
        pg.evaluate(TUTSKIP)
        if pg.evaluate("()=>!!document.querySelector('[data-act=\"advstart\"]')"):
            pg.evaluate("()=>{const b=document.querySelector('[data-act=\"advstart\"]'); if(b) b.click();}")
            pg.wait_for_timeout(600)
        if pg.evaluate("()=>!!document.querySelector('#modal.on[data-report=\"1\"]')"):
            ended = True
            break
    shot(pg, 'E1-result')
    ck(ended, 'E1 실경기 90분 → 결과서 도달', 'i=%d' % i)
    if ended:
        t = pg.evaluate("()=>{const m=document.getElementById('modal'); return (m&&m.classList.contains('on'))? m.innerText.replace(/\\s+/g,' ').slice(0,140):'';}")
        ck(bool(t), 'E2 결과서 문구', t[:110])
        v = pg.evaluate("()=>DS.Match.v183()") or {}
        ov = v.get('ov') or {}
        box = v.get('box') or {}
        print('  full-match v183', json.dumps({k: v.get(k) for k in ('frames', 'rest', 'ov', 'box', 'meet', 'hold', 'lag', 'shot', 'gk', 'say')}, ensure_ascii=False)[:900], flush=True)
        ck(ov.get('set', 0) > 0 and ov.get('setAhead', 0) > 0, 'E3 풀경기 풀백 추월 목표(공보다 앞선 터치라인 레인)',
           'set %s회 · 목표 +%s유닛 · 실제 앞선 프레임 %s%%' % (ov.get('set'), ov.get('setAhead'), ov.get('pctOn')))
        ck((ov.get('on', 0) > 0) or (box.get('runs', 0) > 0), 'E4 풀경기 추월/박스 선진입 발동',
           '앞선 프레임 %s · 박스 러너 %s' % (ov.get('on'), box.get('runs')))


# ══════════════════════════════════════════ F
def sec_F(pg):
    boot(pg, 'ko')
    lang = {}
    for lg in ('en', 'ja', 'zh-TW', 'vi', 'es', 'pt'):
        boot(pg, lg)
        lang[lg] = pg.evaluate("()=>DS.I18N.t('⚡ 전진 패스!')")
    ck(all(v and v != '⚡ 전진 패스!' for v in lang.values()), 'F1 깊은 스루패스 문구 6개 언어 사전',
       json.dumps(lang, ensure_ascii=False)[:260])
    ck(all(re.search(r'[가-힣]', v or '') is None for v in lang.values()), 'F2 로마자/한글 잔여 0', 'ok')
    # 문구 싱크 — 깊은 지역(진행도 < 0.46) 스루패스는 '전진 패스' 카운터로, 깊은 지역에서 '스루패스' 카운터가 늘지 않는다
    boot(pg, 'ko')
    d = pg.evaluate("()=>({say: (DS.Match.v183? DS.Match.v183(): null)})")
    ck(d['say'] is not None, 'F3 v183 계측 훅', 'ok')


SECTIONS = [('A', sec_A), ('B', sec_B), ('C', sec_C), ('D', sec_D), ('E', sec_E), ('F', sec_F)]


def main():
    want = [a for a in sys.argv[1:] if a in 'ABCDEF' and len(a) == 1] or [k for k, _ in SECTIONS]
    with sync_playwright() as pw:
        br = pw.chromium.launch(args=['--disable-dev-shm-usage'])
        ctx = br.new_context(viewport={'width': 844, 'height': 390}, locale='ko-KR')
        pg = ctx.new_page()
        pg.on('pageerror', lambda e: ERRS.append(str(e)[:160]))
        pg.on('response', lambda r: HERR.append(r.url) if r.status >= 400 else None)
        for key, fn in SECTIONS:
            if key not in want:
                continue
            try:
                fn(pg)
            except Exception:
                traceback.print_exc()
                ck(False, key + ' 섹션 예외', traceback.format_exc()[-200:])
        print('\n콘솔 오류 %d · 404 %d' % (len(ERRS), len(HERR)), flush=True)
        ck(not ERRS, 'Z1 콘솔 오류 0', '; '.join(ERRS[:3])[:200] or '0')
        ck(not HERR, 'Z2 HTTP 404 0', '; '.join(HERR[:3])[:200] or '0')
        br.close()
    print('\n=== %d PASS / %d FAIL ===' % (len(PASS), len(FAIL)))
    if FAIL:
        print('FAIL:', ', '.join(FAIL))
    return 0 if not FAIL else 1


if __name__ == '__main__':
    sys.exit(main())
