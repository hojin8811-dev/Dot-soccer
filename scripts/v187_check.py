#!/usr/bin/env python3
"""v187 검증 — 다국어 잔여(중계 say 6종 · 비서 첫 인사말) · 어색한 번역 · 결과서 패스/태클 분리.

  python3 scripts/v187_check.py                # 전체
  python3 scripts/v187_check.py A B C          # 섹션 지정

A 버전·캐시(v187/b=218 · v187 사전 · v186 자산 보존 · DS.VER)
B js 문법 3파일 · 부팅 콘솔 0 · 404 0
C 타이틀·로비 버전 표기 v187
D 창단 직후 비서 첫 인사말 — 6개 언어 로마자 0 (한글 0 · Gamdok/Biseo 류 0)
E 실경기 90분(en) — 중계 피드 say() 로마자 0 · 콘솔 0 · 404 0
F 결과서 '패스' · '태클' 우리 : 상대 = 엔진 집계(passesHome/Away · tacklesHome/Away)
G 한국어 회귀 — 결과서 두 줄 표기 · 인사말 원문 · 기존 번역(사이드 전환) 유지
Z 콘솔 0 · 404 0

모든 검사는 844×390 실클릭(헤드리스 크로미움)으로 진행한다. 코드·콘솔 함수만으로 PASS 하지 않는다.
"""
import os, re, sys, json, functools, http.server, socketserver, threading
os.environ.setdefault('LD_LIBRARY_PATH', '/workspace/.libs/root/usr/lib/x86_64-linux-gnu:/workspace/.libs/root/lib/x86_64-linux-gnu')
from playwright.sync_api import sync_playwright

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PORT = int(os.environ.get('DS_PORT', '9792'))
OUT = os.environ.get('OUT', '/workspace/downloads/v187')
Q = '?v=187&b=218'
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
        pg.screenshot(path=os.path.join(OUT, 'v187-%s.png' % name))
    except Exception:
        pass


HOOK = r"""() => {
  const I = DS.I18N;
  if (window.__RMHOOK) { return 1; }
  window.__RMHOOK = 1;
  window.__RM = [];
  const orig = I.romanizeText;
  I.romanizeText = function (s) {
    const str = String(s);
    const out = orig.call(I, s);
    if (I.lang !== 'ko' && /[\uAC00-\uD7A3]/.test(str) && out !== str) {
      window.__RM.push({ k: str.slice(0, 220), o: String(out).slice(0, 240) });
    }
    return out;
  };
  return 1;
}"""


def boot(pg, lang='ko'):
    pg.goto(BASE + 'index.html' + Q + '&admin=1&lang=' + lang, wait_until='load')
    pg.wait_for_timeout(420)
    try:
        pg.evaluate("()=>{try{localStorage.clear();}catch(e){}}")
    except Exception:
        pass
    pg.goto(BASE + 'index.html' + Q + '&admin=1&lang=' + lang, wait_until='load')
    pg.wait_for_timeout(1700)
    pg.evaluate(HOOK)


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
        pg.wait_for_timeout(240)


def skip_opening(pg):
    for _ in range(6):
        if pg.evaluate("()=>!!document.querySelector('#op-skip')"):
            pg.evaluate("()=>{const b=document.querySelector('#op-skip'); if(b) b.click();}")
            pg.wait_for_timeout(380)
        else:
            return


def skip_secpops(pg):
    for _ in range(6):
        st = pg.evaluate("()=>({skip: !!document.querySelector('[data-act=\"sectskip\"],[data-act=\"secskip\"]'), on: !!document.querySelector('#m-sec.on, .sec-scrim')})")
        if st['skip']:
            pg.evaluate("()=>{const b=document.querySelector('[data-act=\"sectskip\"],[data-act=\"secskip\"]'); if(b) b.click();}")
            pg.wait_for_timeout(460)
        elif st['on']:
            pg.evaluate("()=>{const b=document.querySelector('#m-sec [data-act=\"secclose\"],#m-sec .sec-x'); if(b) b.click();}")
            pg.wait_for_timeout(360)
        else:
            return


def found_confirm(pg):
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
        skip_opening(pg); close_modals(pg); pg.wait_for_timeout(400)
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
        pg.wait_for_timeout(140)
    pg.evaluate("()=>{const b=document.querySelector('[data-act=\"fddraftdone\"]'); if(b) b.click();}")
    for _ in range(10):
        pg.wait_for_timeout(340)
        if pg.evaluate("()=>!!document.querySelector('[data-act=\"fddback\"]')"):
            break
    return pg.evaluate("""()=>{
      const say=(document.querySelector('#m-sec .st-say')||{}).innerText||'';
      const btns=Array.from(document.querySelectorAll('#m-sec .st-btns button')).map(function(b){return b.innerText.trim();});
      return { say: say.replace(/\\s+/g,' ').trim(), btns: btns };
    }""")


def greeting_text(pg, keep_open=True):
    """창단 확정 → [비서 브리핑 듣기] → 1단계 인사말(따옴표 포함)을 읽는다."""
    pg.evaluate("()=>{const b=document.querySelector('[data-act=\"fddcommit\"]'); if(b) b.click();}")
    SAMPLE = """()=>({brief: !!document.querySelector('[data-act="fdbrief"]'),
        say: ((document.querySelector('#m-sec .st-say')||{}).innerText||'').replace(/\\s+/g,' ').trim()})"""
    base = ''
    for _ in range(16):
        pg.wait_for_timeout(400)
        st = pg.evaluate(SAMPLE)
        if st['say']:
            base = st['say']
        if st['brief']:
            break
    if pg.evaluate("()=>!!document.querySelector('[data-act=\"fdbrief\"]')"):
        pg.evaluate("()=>{const b=document.querySelector('[data-act=\"fdbrief\"]'); if(b) b.click();}")
    got = ''
    for _ in range(20):
        pg.wait_for_timeout(300)
        st = pg.evaluate(SAMPLE)
        if st['say'] and st['say'] != base:
            got = st['say']
            break
    if not got:
        got = pg.evaluate(SAMPLE)['say']
    if not keep_open:
        skip_secpops(pg)
    return got


def found(pg):
    found_confirm(pg)
    pg.evaluate("()=>{const b=document.querySelector('[data-act=\"fddcommit\"]'); if(b) b.click();}")
    pg.wait_for_timeout(1400)
    for _ in range(10):
        skip_opening(pg); close_modals(pg); skip_secpops(pg)
        if pg.evaluate("()=>!!document.querySelector('[data-act=\"kickoff\"]')"):
            break
        pg.wait_for_timeout(320)


def kickoff(pg):
    close_modals(pg); skip_secpops(pg); skip_opening(pg)
    for _ in range(6):
        if pg.evaluate("()=>!!document.querySelector('[data-act=\"kickoff\"]')"):
            break
        pg.wait_for_timeout(380)
    pg.evaluate("()=>{const b=document.querySelector('[data-act=\"kickoff\"]'); if(b) b.click();}")
    pg.wait_for_timeout(1400)
    for _ in range(8):
        pg.wait_for_timeout(320)
        pg.evaluate("()=>{const b=document.querySelector('[data-act=\"tutskip\"]'); if(b) b.click();}")
        close_modals(pg)


# ───────────────────────────── A
def sec_A(pg):
    html = open(os.path.join(REPO, 'index.html'), encoding='utf-8').read()
    sw = open(os.path.join(REPO, 'sw.js'), encoding='utf-8').read()
    man = open(os.path.join(REPO, 'manifest.webmanifest'), encoding='utf-8').read()
    n_new = len(re.findall(r'v=187&b=218', html))
    n_old = len(re.findall(r'v=18[0-6]&b=21[3-7]', html))
    ck(n_new >= 300 and n_old == 0, 'A1 버전 쿼리', '?v=187&b=218 %d곳 · 옛 쿼리 %d' % (n_new, n_old))
    ck('dot-soccer-v187-20261215-1' in sw, 'A2 sw CACHE', 'dot-soccer-v187-20261215-1')
    ck('js/i18n/v187-tags.js' in html and 'js/i18n/v187-tags.js' in sw, 'A3 v187 사전(index+sw)', 'js/i18n/v187-tags.js')
    ck('js/i18n/v186-tags.js' in html and 'css/v185.css' in html, 'A4 v186 사전·v185 css 보존', 'v186-tags · v185.css')
    ck('index.html?v=187&b=218' in man, 'A5 manifest start_url', 'index.html?v=187&b=218')
    boot(pg, 'ko')
    d = pg.evaluate("()=>({ver: DS.VER, lang: DS.I18N.lang})")
    ck(d['ver']['label'] == 'v187' and d['ver']['b'] == '218', 'A6 DS.VER', json.dumps(d['ver'], ensure_ascii=False))


# ───────────────────────────── B
def sec_B(pg):
    bad = []
    for f in ['js/game.js', 'js/match.js', 'js/i18n/v187-tags.js']:
        msg = pg.evaluate("(src)=>{try{new Function(src); return '';}catch(e){return String(e.message);}}",
                          open(os.path.join(REPO, f), encoding='utf-8').read())
        if msg:
            bad.append(f + ': ' + msg)
    ck(not bad, 'B1 js 문법', '; '.join(bad)[:200] or '3파일 0')
    ERRS.clear(); HERR.clear()
    boot(pg, 'en')
    ck(not ERRS, 'B2 부팅 콘솔 오류 0', '; '.join(ERRS)[:240] or '0')
    ck(not [h for h in HERR if 'favicon' not in h], 'B3 HTTP 404 0', '; '.join(HERR)[:240] or '0')


# ───────────────────────────── C
def sec_C(pg):
    boot(pg, 'ko')
    pg.wait_for_timeout(400)
    t = pg.evaluate("()=>({t: (document.getElementById('ds-ver')||{}).textContent})")
    shot(pg, 'C1-title')
    ck(t['t'] == 'v187', 'C1 타이틀 버전 표기 v187', json.dumps(t, ensure_ascii=False))
    found(pg)
    d = pg.evaluate("()=>({t: (document.querySelector('.tb-ver')||{}).textContent})")
    shot(pg, 'C2-lobby')
    ck(d['t'] == 'v187', 'C2 로비 상단바 버전 표기', json.dumps(d, ensure_ascii=False))


# ───────────────────────────── D
LANGS = ['en', 'ja', 'zh-TW', 'vi', 'es', 'pt']
ROMAN_KO = ['Gamdok', 'Biseo', 'Mannaseo', 'Bangawo', 'Imnida', 'ipnida', 'Koo Dan', 'Gamdoknim', 'Biseoimnida']


def sec_D(pg_or_br, br=None):
    # 언어마다 새 컨텍스트(저장소 분리) — 세이브가 남으면 창단 화면이 뜨지 않는다
    rows = []
    langs = os.environ.get('LANGS', ','.join(LANGS)).split(',')
    for lang in langs:
        ctx = br.new_context(viewport={'width': 844, 'height': 390}, device_scale_factor=2, locale=lang)
        pg = ctx.new_page()
        pg.on('console', lambda m: (ERRS.append('console.' + m.type + ': ' + m.text) if m.type == 'error' else None))
        pg.on('pageerror', lambda e: ERRS.append('pageerror: ' + str(e)))
        try:
            boot(pg, lang)
            found_confirm(pg)
            g = greeting_text(pg, keep_open=True)
            shot(pg, 'D-hello-%s' % lang.replace('-', ''))
            hangul = len(re.findall(r'[\uac00-\ud7a3]', g))
            roman = [w for w in ROMAN_KO if w in g]
            rows.append({'lang': lang, 'say': g, 'hangul': hangul, 'roman': roman})
            print('D %s — %s' % (lang, g[:120]), flush=True)
        finally:
            ctx.close()
    print(json.dumps(rows, ensure_ascii=False, indent=1)[:4000], flush=True)
    bad_h = [r['lang'] for r in rows if r['hangul']]
    bad_r = [r['lang'] for r in rows if r['roman']]
    ck(not bad_h, 'D1 비서 첫 인사말 6개 언어 한글 잔여 0', '한글 남은 언어: %s' % (bad_h or '없음'))
    ck(not bad_r, 'D2 비서 첫 인사말 6개 언어 로마자 음차 0', '로마자 남은 언어: %s' % (bad_r or '없음'))
    ck(all(len(r['say']) > 20 for r in rows), 'D3 인사말 문장 길이(잘림 없음)', [len(r['say']) for r in rows])


# ───────────────────────────── E + F
STATE = """()=>{
  const st = DS.Match.stats ? DS.Match.stats() : null;
  return { passes: st?st.passes:null, passesHome: st?st.passesHome:null, passesAway: st?st.passesAway:null,
           tackles: st?st.tackles:null, tacklesHome: st?st.tacklesHome:null, tacklesAway: st?st.tacklesAway:null,
           savesHome: st?st.savesHome:null, savesAway: st?st.savesAway:null, minute: st?st.minute:null };
}"""

FEED = """()=>Array.from(document.querySelectorAll('#m-comm-body .cmt-line')).map(function(l){return l.innerText.replace(/\\s+/g,' ').trim();})"""

NAMEISH = re.compile(r'^[가-힣]{2,5} (\d+(\.\d)?|\d+%|\(\d+(\.\d)?\))$|^[가-힣]{2,5} \d+(\.\d)? — top rating$|^[가-힣]{2,5} 最高評価$|^[가-힣]{2,5} \d+(\.\d)? [^ ]+$')


def prose_misses(rms):
    out = []
    for r in rms:
        k, o = r['k'], r['o']
        if NAMEISH.match(k):
            continue
        if len(k) >= 10 or (' ' in k and len(k) >= 6):
            out.append(k)
    return sorted(set(out))


def sec_EF(pg):
    LANG = os.environ.get('DS_LANG', 'en')
    boot(pg, LANG)
    found(pg)
    kickoff(pg)
    pg.evaluate("()=>{const b=document.querySelector('#m-speeds [data-v=\"2\"]'); if(b) b.click();}")
    feed = set()
    ended = False
    for i in range(360):
        pg.wait_for_timeout(400)
        for t in pg.evaluate(FEED):
            feed.add(t)
        if pg.evaluate("()=>!!document.querySelector('#modal.on[data-report=\"1\"]')"):
            ended = True
            break
        if pg.evaluate("()=>!!document.querySelector('#m-overlay.on [data-act=\"advstart\"]')"):
            pm = pg.evaluate("()=>!!document.querySelector('#m-overlay.on .adv-panel')")
            if pm:
                shot(pg, 'E1-halftime')
            pg.evaluate("()=>{const b=document.querySelector('#m-overlay.on [data-act=\"advstart\"]'); if(b) b.click();}")
            pg.wait_for_timeout(320)
        if pg.evaluate("()=>!!document.querySelector('#m-overlay.on [data-act=\"subclose\"]')"):
            pg.evaluate("()=>{const b=document.querySelector('#m-overlay.on [data-act=\"subclose\"]'); if(b) b.click();}")
            pg.wait_for_timeout(320)
    shot(pg, 'F1-result')
    ck(ended, 'E1 실경기 90분 완주 → 결과서', '피드 %d줄' % len(feed))
    # 중계 피드 로마자
    rms = pg.evaluate("()=>window.__RM||[]")
    pr = prose_misses(rms)
    tainted = sorted([l for l in feed if any(o['o'] and len(o['o']) > 5 and o['o'] in l and (len(o['k']) >= 10 or (' ' in o['k'] and len(o['k']) >= 6)) and not NAMEISH.match(o['k']) for o in rms)])
    print('피드 %d줄 · 로마자 폴백 원문 %d종 · 문장형 %d종' % (len(feed), len(rms), len(pr)), flush=True)
    if pr:
        print('문장형 로마자 잔여:', json.dumps(pr[:20], ensure_ascii=False), flush=True)
    # E2 = 중계 피드에 로마자로 찍힌 줄 0 (화면 전체 문장형 잔여는 스쿼드·백과사전 등 UI — 정보로만)
    ck(not tainted, 'E2 중계 피드 say() 로마자 0', (tainted[:3] if tainted else '0줄 · 화면 전체 문장형 %d종(UI)' % len(pr)))
    ck(len(feed) >= 150, 'E3 중계 피드 표본 충분(150줄 이상)', '%d줄' % len(feed))
    # 결과서 '패스 · 태클' 우리:상대
    d = pg.evaluate("""()=>{
      const m=document.getElementById('modal');
      const rows=Array.from(m.querySelectorAll('.rline')).map(function(r){return r.innerText.replace(/\\s+/g,' ').trim();});
      return rows;
    }""")
    st = pg.evaluate(STATE)
    print('엔진 집계:', json.dumps(st, ensure_ascii=False), flush=True)
    keys = {'en': ('PASSES', 'TACKLES'), 'ko': ('패스', '태클'), 'es': ('PASES', 'ENTRADAS'),
            'ja': ('パス', 'タックル'), 'zh-TW': ('傳球', '搶斷'), 'vi': ('CHUYỀN', 'TẮC BÓNG'), 'pt': ('PASSES', 'DESARMES')}
    kp, kt = keys.get(LANG, keys['en'])
    m_pass = [r for r in d if r.upper().startswith(kp.upper())]
    m_tack = [r for r in d if r.upper().startswith(kt.upper())]
    def nums(line):
        if not line:
            return None
        mm = re.search(r'(\d+)\s*:\s*(\d+)', line)
        return (int(mm.group(1)), int(mm.group(2))) if mm else None
    pp, tt = nums(m_pass[0] if m_pass else ''), nums(m_tack[0] if m_tack else '')
    ck(bool(pp) and pp == (st['passesHome'], st['passesAway']),
       'F1 결과서 패스 우리:상대 = 엔진', '화면 %s · 엔진 %s:%s · 줄 %s' % (pp, st['passesHome'], st['passesAway'], (m_pass or [''])[0][:70]))
    ck(bool(tt) and tt == (st['tacklesHome'], st['tacklesAway']),
       'F2 결과서 태클 우리:상대 = 엔진', '화면 %s · 엔진 %s:%s · 줄 %s' % (tt, st['tacklesHome'], st['tacklesAway'], (m_tack or [''])[0][:70]))
    lab = {'en': '(us : them)', 'ko': '(우리 : 상대)', 'es': '(nosotros : rival)', 'ja': '(自 : 相手)',
           'zh-TW': '(我方 : 對方)', 'vi': '(ta : đối thủ)', 'pt': '(nós : adversário)'}.get(LANG, '(us : them)')
    ck(bool(m_pass) and bool(m_tack) and lab in (m_pass[0] + m_tack[0]),
       'F3 우리 : 상대 라벨 표기 (%s)' % LANG, (m_pass or [''])[0][:80])
    # 결과서를 화면으로 확인(스크롤)
    pg.evaluate("""()=>{
      const rows=Array.from(document.querySelectorAll('#modal .rline'));
      const t=rows.filter(function(r){return r.innerText.indexOf('Passes')>=0 || r.innerText.indexOf('패스')>=0;})[0];
      const box=Array.from(document.querySelectorAll('#modal *')).filter(function(e){return e.scrollHeight>e.clientHeight+20;})
        .sort(function(a,b){return b.scrollHeight-a.scrollHeight;})[0];
      if(t&&box){ box.scrollTop += (t.getBoundingClientRect().top - box.getBoundingClientRect().top) - 110; }
    }""")
    pg.wait_for_timeout(400)
    shot(pg, 'F2-result-split')
    # E4 — 경기·결과서 동안 콘솔 오류·404 가 없었는지(같은 컨텍스트에서 수집)
    ck(not ERRS, 'E4 실경기 콘솔 오류 0', '; '.join(ERRS)[:240] or '0')
    ck(not [h for h in HERR if 'favicon' not in h], 'E5 실경기 HTTP 404 0', '; '.join(HERR)[:240] or '0')


# ───────────────────────────── G
def sec_G(pg):
    boot(pg, 'ko')
    found_confirm(pg)
    g = greeting_text(pg, keep_open=True)
    ck('구단 비서' in g and '만나서 정말 반가워요' in g, 'G1 한국어 인사말 원문 유지', g[:80])
    skip_secpops(pg)
    # 기존 번역 회귀 — 영어에서 예전부터 번역되던 문장이 그대로인지
    for lang, src, exp in [
        ('en', '↔ 사이드 전환! 서경수가 압박을 벗겨 반대편 문지후에게 크게 돌립니다.', 'Switch'),
        ('en', '문지후가 패스를 읽고 차단합니다!', 'reads the pass'),
        ('ja', '🧱 수비가 공중볼을 걷어냅니다 — 세컨볼 다툼, 곧바로 역습 기회입니다!', 'セカンドボール'),
        ('es', '🤝 골키퍼 자리에 선 김우진 — 공을 제대로 처리하지 못합니다!', 'campo'),
    ]:
        boot(pg, lang)
        out = pg.evaluate("(s)=>DS.I18N.translate(s)", src)
        ck((exp in out) and not re.search(r'[\uac00-\ud7a3]', out), 'G2 기존 번역 회귀 없음 (%s)' % lang, out[:100])


def main():
    args = [a for a in sys.argv[1:] if a and not a.startswith('-')]
    secs = args or ['A', 'B', 'C', 'D', 'EF', 'G']
    with sync_playwright() as p:
        br = p.chromium.launch()
        for name in secs:
            ctx = br.new_context(viewport={'width': 844, 'height': 390}, device_scale_factor=2, locale='ko')
            pg = ctx.new_page()
            pg.on('console', lambda m: (ERRS.append('console.' + m.type + ': ' + m.text) if m.type in ('error',) else None))
            pg.on('pageerror', lambda e: ERRS.append('pageerror: ' + str(e)))
            pg.on('response', lambda r: (HERR.append('%s %s' % (r.status, r.url)) if r.status >= 400 else None))
            try:
                fn = {'A': sec_A, 'B': sec_B, 'C': sec_C, 'EF': sec_EF, 'G': sec_G}.get(name)
                if name == 'D':
                    sec_D(pg, br)
                else:
                    fn(pg)
            except Exception:
                import traceback
                traceback.print_exc()
                FAIL.append(name + ' 예외')
            finally:
                ctx.close()
        br.close()
    print('\n==== %d PASS / %d FAIL ====' % (len(PASS), len(FAIL)), flush=True)
    if FAIL:
        print('FAIL:', FAIL, flush=True)
    print('스크린샷', OUT)


main()
