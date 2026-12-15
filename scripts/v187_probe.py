#!/usr/bin/env python3
"""v187 탐침 — 비한국어 화면에서 **로마자로 떨어진 문장**을 찾는다(수정 전/후 비교용).

  python3 scripts/v187_probe.py            # en 전체(창단 비서 인사 + 실경기 중계 90분)
  python3 scripts/v187_probe.py ja es      # 언어 지정
  python3 scripts/v187_probe.py --quick    # 경기 30분만(빠른 확인)

IA.romanizeText 를 페이지 안에서 감싸(테스트 훅 · 코드 변경 아님) 로마자 폴백으로 넘어간
원문을 전부 모은 뒤, 중계 피드(#m-comm-body)에 실제로 찍힌 줄과 함께 보여 준다.
"""
import os, sys, json, functools, http.server, socketserver, threading
os.environ.setdefault('LD_LIBRARY_PATH', '/workspace/.libs/root/usr/lib/x86_64-linux-gnu:/workspace/.libs/root/lib/x86_64-linux-gnu')
from playwright.sync_api import sync_playwright

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PORT = int(os.environ.get('DS_PORT', '9791'))
OUT = os.environ.get('OUT', '/workspace/downloads/v187')
Q = os.environ.get('Q', '?v=187&b=218')
os.makedirs(OUT, exist_ok=True)


class H(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a):
        pass


socketserver.TCPServer.allow_reuse_address = True
srv = socketserver.TCPServer(('127.0.0.1', PORT), functools.partial(H, directory=REPO))
threading.Thread(target=srv.serve_forever, daemon=True).start()
BASE = 'http://127.0.0.1:%d/' % PORT

HOOK = r"""() => {
  const I = DS.I18N;
  if (window.__RMHOOK) { return 1; }
  window.__RMHOOK = 1;
  window.__RM = [];
  window.__RMO = [];
  const orig = I.romanizeText;
  I.romanizeText = function (s) {
    const str = String(s);
    const out = orig.call(I, s);
    if (I.lang !== 'ko' && /[\uAC00-\uD7A3]/.test(str)) {
      window.__RM.push(str.slice(0, 200));
      if (out !== str) { window.__RMO.push(String(out).slice(0, 240)); }
    }
    return out;
  };
  return 1;
}"""


def boot(pg, lang='en'):
    pg.goto(BASE + 'index.html' + Q + '&admin=1&lang=' + lang, wait_until='load')
    pg.wait_for_timeout(420)
    try:
        pg.evaluate("()=>{try{localStorage.clear();}catch(e){}}")
    except Exception:
        pass
    pg.goto(BASE + 'index.html' + Q + '&admin=1&lang=' + lang, wait_until='load')
    pg.wait_for_timeout(1600)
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


def found_confirm(pg, grab_greeting=None):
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
      return { say: say.replace(/\\s+/g,' '), btns: btns };
    }""")


def found(pg, grab_greeting=None):
    found_confirm(pg, grab_greeting)
    pg.evaluate("()=>{const b=document.querySelector('[data-act=\"fddcommit\"]'); if(b) b.click();}")
    pg.wait_for_timeout(1400)
    # 창단 직후 = 비서 첫 브리핑. 건너뛰기 전에 대사(.st-say)를 읽는다.
    for _ in range(8):
        rec = pg.evaluate("""()=>{
          const ov=document.getElementById('m-sec');
          const on=!!(ov&&ov.classList.contains('on'));
          const say=on?((ov.querySelector('.st-say')||{}).innerText||''):'';
          return { on:on, say: say.replace(/\\s+/g,' ').trim(),
                   btns: on?Array.from(ov.querySelectorAll('.st-btns button')).map(function(b){return b.innerText.trim();}):[] };
        }""")
        if rec.get('say') and grab_greeting is not None:
            grab_greeting.append(dict(rec))
        if rec.get('btns'):
            break
        pg.wait_for_timeout(300)
    skip_secpops(pg)
    pg.wait_for_timeout(400)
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


FEED = """()=>Array.from(document.querySelectorAll('#m-comm-body .cmt-line')).map(function(l){return l.innerText.replace(/\\s+/g,' ').trim();})"""


def run_lang(pg, lang, quick=False):
    greeting = []
    feed = set()
    boot(pg, lang)
    found(pg, greeting)
    kickoff(pg)
    pg.evaluate("()=>{const b=document.querySelector('#m-speeds [data-v=\"2\"]'); if(b) b.click();}")
    limit = 120 if quick else 400
    for i in range(limit):
        pg.wait_for_timeout(420)
        for t in pg.evaluate(FEED):
            feed.add(t)
        if pg.evaluate("()=>!!document.querySelector('#modal.on[data-report=\"1\"]')"):
            break
        if pg.evaluate("()=>!!document.querySelector('#m-overlay.on [data-act=\"advstart\"]')"):
            pg.evaluate("()=>{const b=document.querySelector('#m-overlay.on [data-act=\"advstart\"]'); if(b) b.click();}")
            pg.wait_for_timeout(300)
        if pg.evaluate("()=>!!document.querySelector('#m-overlay.on [data-act=\"subclose\"]')"):
            pg.evaluate("()=>{const b=document.querySelector('#m-overlay.on [data-act=\"subclose\"]'); if(b) b.click();}")
            pg.wait_for_timeout(300)
    rms = pg.evaluate("()=>Array.from(new Set(window.__RM||[]))")
    rms_o = pg.evaluate("()=>Array.from(new Set(window.__RMO||[]))")
    rep = pg.evaluate("""()=>{
      const m=document.getElementById('modal');
      if(!m||!m.classList.contains('on')) return null;
      return Array.from(m.querySelectorAll('.rline')).map(function(r){return r.innerText.replace(/\\s+/g,' ').trim();});
    }""")
    try:
        pg.screenshot(path=os.path.join(OUT, 'probe-%s.png' % lang))
    except Exception:
        pass
    return {'lang': lang, 'greeting': greeting, 'feed': sorted(feed), 'romanized': rms, 'romanized_out': rms_o, 'result': rep}


def main():
    args = [a for a in sys.argv[1:] if not a.startswith('--')]
    quick = '--quick' in sys.argv
    langs = args or ['en']
    out = {}
    with sync_playwright() as p:
        br = p.chromium.launch()
        for lang in langs:
            ctx = br.new_context(viewport={'width': 844, 'height': 390}, device_scale_factor=2, locale=lang)
            pg = ctx.new_page()
            try:
                out[lang] = run_lang(pg, lang, quick)
            finally:
                ctx.close()
        br.close()
    p_out = os.path.join(OUT, 'probe-%s.json' % '-'.join(langs))
    json.dump(out, open(p_out, 'w'), ensure_ascii=False, indent=1)
    print('saved', p_out)
    for lang, d in out.items():
        print('[%s] 로마자 폴백 원문 %d종 · 피드 %d줄' % (lang, len(d['romanized']), len(d['feed'])))


main()
