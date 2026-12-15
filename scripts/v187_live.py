#!/usr/bin/env python3
"""v187 라이브 확인 — 실제 GitHub Pages(https://hojin8811-dev.github.io/Dot-soccer/) 844×390 실클릭.

  python3 scripts/v187_live.py            # 전체(L)
  python3 scripts/v187_live.py L          # 버전 · 비서 인사말(en) · 실경기 90분 중계 로마자 0 · 결과서 패스/태클

LIVE=0 이면 로컬(http://127.0.0.1:DS_PORT)에서 같은 검사를 돌린다.
"""
import os, sys, re, json
os.environ.setdefault('LD_LIBRARY_PATH', '/workspace/.libs/root/usr/lib/x86_64-linux-gnu:/workspace/.libs/root/lib/x86_64-linux-gnu')
from playwright.sync_api import sync_playwright

OUT = os.environ.get('OUT', '/workspace/downloads/v187')
os.makedirs(OUT, exist_ok=True)
LIVE = os.environ.get('LIVE', '1') == '1'
BASE = os.environ.get('BASE') or ('https://hojin8811-dev.github.io/Dot-soccer/' if LIVE else 'http://127.0.0.1:%s/' % os.environ.get('DS_PORT', '9797'))
Q = '?v=187&b=218'
PASS, FAIL = [], []


def ck(ok, name, detail=''):
    (PASS if ok else FAIL).append(name)
    print(('PASS ' if ok else 'FAIL ') + name + (' — ' + str(detail) if detail else ''), flush=True)


def shot(pg, name):
    try:
        pg.screenshot(path=os.path.join(OUT, 'live-%s.png' % name))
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
    pg.wait_for_timeout(600)
    try:
        pg.evaluate("()=>{try{localStorage.clear();}catch(e){}}")
    except Exception:
        pass
    pg.goto(BASE + 'index.html' + Q + '&admin=1&lang=' + lang, wait_until='load')
    pg.wait_for_timeout(2200)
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
        pg.wait_for_timeout(260)


def skip_opening(pg):
    for _ in range(6):
        if pg.evaluate("()=>!!document.querySelector('#op-skip')"):
            pg.evaluate("()=>{const b=document.querySelector('#op-skip'); if(b) b.click();}")
            pg.wait_for_timeout(400)
        else:
            return


def skip_secpops(pg):
    for _ in range(6):
        st = pg.evaluate("()=>({skip: !!document.querySelector('[data-act=\"sectskip\"],[data-act=\"secskip\"]'), on: !!document.querySelector('#m-sec.on, .sec-scrim')})")
        if st['skip']:
            pg.evaluate("()=>{const b=document.querySelector('[data-act=\"sectskip\"],[data-act=\"secskip\"]'); if(b) b.click();}")
            pg.wait_for_timeout(480)
        elif st['on']:
            pg.evaluate("()=>{const b=document.querySelector('#m-sec [data-act=\"secclose\"],#m-sec .sec-x'); if(b) b.click();}")
            pg.wait_for_timeout(380)
        else:
            return


def found_confirm(pg):
    try:
        pg.click('#title-start', timeout=9000)
    except Exception:
        pg.evaluate("()=>{const b=document.querySelector('#title-start'); if(b) b.click();}")
    for _ in range(14):
        pg.wait_for_timeout(420)
        st = pg.evaluate("()=>({op:!!(document.getElementById('opening')&&document.getElementById('opening').classList.contains('on')), n:document.querySelectorAll('[data-act=\"fdcountry\"]').length, modal:!!(document.getElementById('modal')&&document.getElementById('modal').classList.contains('on'))})")
        if st['n']:
            break
        if st['op']:
            skip_opening(pg)
        elif st['modal']:
            close_modals(pg)
    pg.evaluate("()=>{const b=document.querySelector('[data-act=\"fdcountry\"].on')||document.querySelector('[data-act=\"fdcountry\"][data-c=\"KR\"]'); if(b) b.click();}")
    pg.wait_for_timeout(1000)
    skip_opening(pg)
    for _ in range(10):
        if pg.evaluate("()=>!!document.querySelector('[data-act=\"fddone\"]')"):
            break
        skip_opening(pg); close_modals(pg); pg.wait_for_timeout(420)
    pg.evaluate("()=>{const b=document.querySelector('[data-act=\"fddone\"]'); if(b) b.click();}")
    pg.wait_for_timeout(800)
    skip_opening(pg)
    for _ in range(10):
        if pg.evaluate("()=>!!document.querySelector('[data-act=\"fdmgrlater\"]')"):
            break
        pg.wait_for_timeout(420)
    pg.evaluate("()=>{const b=document.querySelector('[data-act=\"fdmgrlater\"]'); if(b) b.click();}")
    pg.wait_for_timeout(1000)
    for _ in range(7):
        if not pg.evaluate("()=>document.querySelectorAll('[data-act=\"fddflip\"]:not(.on)').length"):
            break
        pg.evaluate("()=>{const b=document.querySelector('[data-act=\"fddflip\"]:not(.on)'); if(b) b.click();}")
        pg.wait_for_timeout(160)
    pg.evaluate("()=>{const b=document.querySelector('[data-act=\"fddraftdone\"]'); if(b) b.click();}")
    for _ in range(10):
        pg.wait_for_timeout(360)
        if pg.evaluate("()=>!!document.querySelector('[data-act=\"fddback\"]')"):
            break


def greeting(pg):
    pg.evaluate("()=>{const b=document.querySelector('[data-act=\"fddcommit\"]'); if(b) b.click();}")
    SAMPLE = """()=>({brief: !!document.querySelector('[data-act="fdbrief"]'),
        say: ((document.querySelector('#m-sec .st-say')||{}).innerText||'').replace(/\\s+/g,' ').trim()})"""
    base = ''
    for _ in range(16):
        pg.wait_for_timeout(420)
        st = pg.evaluate(SAMPLE)
        if st['say']:
            base = st['say']
        if st['brief']:
            break
    if pg.evaluate("()=>!!document.querySelector('[data-act=\"fdbrief\"]')"):
        pg.evaluate("()=>{const b=document.querySelector('[data-act=\"fdbrief\"]'); if(b) b.click();}")
    got = ''
    for _ in range(20):
        pg.wait_for_timeout(320)
        st = pg.evaluate(SAMPLE)
        if st['say'] and st['say'] != base:
            got = st['say']
            break
    return got or pg.evaluate(SAMPLE)['say']


def kickoff(pg):
    for _ in range(10):
        skip_secpops(pg); close_modals(pg); skip_opening(pg)
        if pg.evaluate("()=>!!document.querySelector('[data-act=\"kickoff\"]')"):
            break
        pg.wait_for_timeout(360)
    pg.evaluate("()=>{const b=document.querySelector('[data-act=\"kickoff\"]'); if(b) b.click();}")
    pg.wait_for_timeout(1500)
    for _ in range(8):
        pg.wait_for_timeout(340)
        pg.evaluate("()=>{const b=document.querySelector('[data-act=\"tutskip\"]'); if(b) b.click();}")
        close_modals(pg)


STATE = """()=>{
  const st = DS.Match.stats ? DS.Match.stats() : null;
  return { passesHome: st?st.passesHome:null, passesAway: st?st.passesAway:null,
           tacklesHome: st?st.tacklesHome:null, tacklesAway: st?st.tacklesAway:null };
}"""
FEED = """()=>Array.from(document.querySelectorAll('#m-comm-body .cmt-line')).map(function(l){return l.innerText.replace(/\\s+/g,' ').trim();})"""
NAMEISH = re.compile(r'^[가-힣]{2,5} (\d+(\.\d)?|\d+%|\(\d+(\.\d)?\))$|^[가-힣]{2,5} \d+(\.\d)? — top rating$|^[가-힣]{2,5} 最高評価$|^[가-힣]{2,5} \d+(\.\d)? [^ ]+$')


def main():
    with sync_playwright() as p:
        br = p.chromium.launch()
        ctx = br.new_context(viewport={'width': 844, 'height': 390}, device_scale_factor=2, locale='en')
        pg = ctx.new_page()
        ERRS, HERR = [], []
        pg.on('console', lambda m: (ERRS.append('console.' + m.type + ': ' + m.text) if m.type == 'error' else None))
        pg.on('pageerror', lambda e: ERRS.append('pageerror: ' + str(e)))
        pg.on('response', lambda r: (HERR.append('%s %s' % (r.status, r.url)) if r.status >= 400 else None))
        boot(pg, 'en')
        d = pg.evaluate("()=>({ver: DS.VER, n: (DS.I18N.PATT['en']||[]).length})")
        ck(d['ver']['label'] == 'v187' and d['ver']['b'] == '218', 'L1 라이브 DS.VER', json.dumps(d['ver'], ensure_ascii=False))
        ck(d['n'] > 400, 'L2 v187 사전 로드(PATT en)', '%d패턴' % d['n'])
        found_confirm(pg)
        g = greeting(pg)
        shot(pg, 'L3-hello-en')
        ck(len(g) > 20 and not re.search(r'[\uac00-\ud7a3]', g) and 'Gamdok' not in g and 'Biseo' not in g,
           'L3 비서 첫 인사말 en (한글 0 · 로마자 0)', g[:110])
        post = pg.evaluate("()=>document.querySelector('#m-sec .st-btns button') ? document.querySelector('#m-sec .st-btns button').innerText.trim() : ''")
        ck(bool(post), 'L4 인사말 다음 버튼 표기', post[:60])
        kickoff(pg)
        pg.evaluate("()=>{const b=document.querySelector('#m-speeds [data-v=\"2\"]'); if(b) b.click();}")
        feed = set()
        ended = False
        for i in range(380):
            pg.wait_for_timeout(400)
            for t in pg.evaluate(FEED):
                feed.add(t)
            if i == 40:
                shot(pg, 'L5-feed-en')
            if pg.evaluate("()=>!!document.querySelector('#modal.on[data-report=\"1\"]')"):
                ended = True
                break
            if pg.evaluate("()=>!!document.querySelector('#m-overlay.on [data-act=\"advstart\"]')"):
                pg.evaluate("()=>{const b=document.querySelector('#m-overlay.on [data-act=\"advstart\"]'); if(b) b.click();}")
                pg.wait_for_timeout(340)
            if pg.evaluate("()=>!!document.querySelector('#m-overlay.on [data-act=\"subclose\"]')"):
                pg.evaluate("()=>{const b=document.querySelector('#m-overlay.on [data-act=\"subclose\"]'); if(b) b.click();}")
                pg.wait_for_timeout(340)
        ck(ended, 'L6 라이브 실경기 90분 → 결과서', '피드 %d줄' % len(feed))
        rms = pg.evaluate("()=>window.__RM||[]")
        prose = sorted(set([r['k'] for r in rms if not NAMEISH.match(r['k']) and (len(r['k']) >= 10 or (' ' in r['k'] and len(r['k']) >= 6))]))
        if prose:
            print('문장형 로마자 잔여:', json.dumps(prose[:10], ensure_ascii=False), flush=True)
        ck(not prose, 'L7 라이브 중계 피드 say() 로마자 0', '문장형 %d종 · 피드 %d줄' % (len(prose), len(feed)))
        rows = pg.evaluate("()=>Array.from(document.querySelectorAll('#modal .rline')).map(function(r){return r.innerText.replace(/\\s+/g,' ').trim();})")
        st = pg.evaluate(STATE)
        def nums(pref):
            for r in rows:
                if r.upper().startswith(pref):
                    m = re.search(r'(\d+)\s*:\s*(\d+)', r)
                    return (int(m.group(1)), int(m.group(2)), r) if m else None
            return None
        pp, tt = nums('PASSES'), nums('TACKLES')
        ck(bool(pp) and pp[:2] == (st['passesHome'], st['passesAway']),
           'L8 라이브 결과서 패스 우리:상대 = 엔진', '화면 %s · 엔진 %s:%s' % (pp[:2] if pp else None, st['passesHome'], st['passesAway']))
        ck(bool(tt) and tt[:2] == (st['tacklesHome'], st['tacklesAway']),
           'L9 라이브 결과서 태클 우리:상대 = 엔진', '화면 %s · 엔진 %s:%s' % (tt[:2] if tt else None, st['tacklesHome'], st['tacklesAway']))
        pg.evaluate("""()=>{
          const rows=Array.from(document.querySelectorAll('#modal .rline'));
          const t=rows.filter(function(r){return r.innerText.indexOf('Passes')>=0;})[0];
          const box=Array.from(document.querySelectorAll('#modal *')).filter(function(e){return e.scrollHeight>e.clientHeight+20;})
            .sort(function(a,b){return b.scrollHeight-a.scrollHeight;})[0];
          if(t&&box){ box.scrollTop += (t.getBoundingClientRect().top - box.getBoundingClientRect().top) - 110; }
        }""")
        pg.wait_for_timeout(400)
        shot(pg, 'L10-result')
        ck(not ERRS, 'L11 라이브 콘솔 오류 0', '; '.join(ERRS)[:240] or '0')
        ck(not [h for h in HERR if 'favicon' not in h], 'L12 라이브 HTTP 404 0', '; '.join(HERR)[:240] or '0')
        ctx.close()
        br.close()
    print('\n==== 라이브 %d PASS / %d FAIL ====' % (len(PASS), len(FAIL)), flush=True)
    if FAIL:
        print('FAIL:', FAIL, flush=True)


main()
