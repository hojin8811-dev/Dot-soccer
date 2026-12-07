"""v102c — 오프닝 4컷이 '구단 창단 뒤'에 뜨는지 실제 흐름으로 확인한다.

  ① 새 세이브: 타이틀 → 게임 시작 → 창단식 1~3단계 → [드래프트 완료] → 오프닝 4컷 → 시작하기 → 창단 완료 카드 → 비서 브리핑
  ② 이미 구단이 있는 세이브 + 오프닝 미시청: 타이틀 → 게임 시작 → 오프닝(창단 전에는 뜨지 않음)
  ③ 오프닝을 본 세이브: 다시 뜨지 않는다
"""
import os, tempfile, threading, functools, http.server, socketserver, json
from playwright.sync_api import sync_playwright

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = tempfile.mkdtemp(prefix='v102c-qa-')  # 검수 산출물은 저장소 밖 임시 폴더로
PORT = 8909
W, H = 844, 390


class Q(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a): pass


socketserver.TCPServer.allow_reuse_address = True
httpd = socketserver.TCPServer(("127.0.0.1", PORT), functools.partial(Q, directory=ROOT))
threading.Thread(target=httpd.serve_forever, daemon=True).start()

results = {}


def op_state(page):
    return page.evaluate("""() => {
      const el = document.getElementById('opening');
      return { on: !!(el && el.classList.contains('on')), cls: el ? el.className : '',
               step: (document.getElementById('op-step')||{}).textContent || '',
               title: (document.getElementById('op-title')||{}).textContent || '',
               next: (document.getElementById('op-next')||{}).textContent || '',
               seen: !!localStorage.getItem('dot-soccer-opening-v1'),
               v102c: window.DS && DS.game && DS.game.v102c ? DS.game.v102c.opening() : null,
               sec: (document.getElementById('m-sec')||{}).className || '',
               modal: (document.getElementById('modal')||{}).className || '' };
    }""")


def stage(page):
    return page.evaluate("""() => {
      const sec = document.getElementById('m-sec');
      if (!sec || !sec.classList.contains('on')) return 'none';
      const q = (a) => sec.querySelector('[data-act="'+a+'"]');
      if (q('fddone')) { q('fddone').click(); return 'club'; }
      if (q('fdmpick')) { q('fdmpick').click(); return 'mgr'; }
      const un = Array.from(sec.querySelectorAll('.fdd-card')).filter(c => !c.classList.contains('on'));
      if (un.length) { un[0].click(); return 'flip'; }
      const fd = document.getElementById('fdd-done');
      if (fd && !fd.hasAttribute('disabled')) { fd.click(); return 'draftdone'; }
      if (q('fdbrief')) return 'ready';
      return 'stuck';
    }""")


with sync_playwright() as p:
    b = p.chromium.launch()

    # ── ① 새 세이브 전체 흐름 ──
    ctx = b.new_context(viewport={"width": W, "height": H}, device_scale_factor=2, is_mobile=True, has_touch=True)
    page = ctx.new_page()
    errs = []
    page.on("pageerror", lambda e: errs.append(str(e)))
    page.goto(f"http://127.0.0.1:{PORT}/index.html")
    page.wait_for_timeout(1800)
    s0 = page.evaluate("() => ({title: document.getElementById('title-splash').className, op: window.__DS_OPENING_STATE, v102c: DS.game.v102c.opening()})")
    results['1-title'] = s0
    print('① 타이틀:', json.dumps(s0, ensure_ascii=False))
    # 게임 시작(투명 리본 버튼)
    page.evaluate("() => { const b = document.getElementById('title-start'); b.click(); }")
    page.wait_for_timeout(2400)
    s1 = op_state(page)
    results['2-after-start'] = s1
    print('① 게임 시작 2.4초 뒤:', json.dumps(s1, ensure_ascii=False))
    page.screenshot(path=os.path.join(OUT, 'flow-01-found-club.png'))

    # 창단식 1~3단계
    seen_steps = []
    for _ in range(24):
        r = stage(page)
        seen_steps.append(r)
        page.wait_for_timeout(600)
        if r in ('ready', 'none', 'stuck'):
            break
    results['3-founding-steps'] = seen_steps
    print('① 창단 단계:', seen_steps)
    page.wait_for_timeout(400)
    s2 = op_state(page)
    results['4-right-after-draft'] = s2
    print('① 드래프트 완료 직후:', json.dumps({k: s2[k] for k in ('on', 'step', 'title', 'next', 'sec')}, ensure_ascii=False))
    page.wait_for_timeout(1200)
    s3 = op_state(page)
    results['5-opening-shown'] = s3
    print('① 1.2초 뒤(오프닝):', json.dumps({k: s3[k] for k in ('on', 'step', 'title', 'next')}, ensure_ascii=False))
    page.screenshot(path=os.path.join(OUT, 'flow-02-opening-after-founding.png'))

    # 4컷 넘기기
    cuts = []
    for _ in range(4):
        cuts.append(page.evaluate("() => ({step: (document.getElementById('op-step')||{}).textContent, title: (document.getElementById('op-title')||{}).textContent, next: (document.getElementById('op-next')||{}).textContent})"))
        page.evaluate("() => document.getElementById('op-next').click()")
        page.wait_for_timeout(450)
    print('① 4컷:', json.dumps(cuts, ensure_ascii=False))
    results['6-cuts'] = cuts
    s4 = op_state(page)
    results['7-after-finish'] = s4
    print('① [시작하기] 뒤:', json.dumps({k: s4[k] for k in ('on', 'seen', 'sec', 'modal')}, ensure_ascii=False))
    page.screenshot(path=os.path.join(OUT, 'flow-03-back-to-found-done.png'))

    # 창단 완료 카드의 [비서 브리핑 듣기] → 브리핑
    page.evaluate("() => { const b=document.querySelector('#m-sec [data-act=\"fdbrief\"]'); if (b) b.click(); }")
    page.wait_for_timeout(900)
    s5 = page.evaluate("""() => ({
      sec: document.getElementById('m-sec').className,
      txt: (document.getElementById('m-sec').innerText || '').slice(0, 80),
      opening: document.getElementById('opening').classList.contains('on')
    })""")
    results['8-briefing'] = s5
    print('① 비서 브리핑:', json.dumps(s5, ensure_ascii=False))
    page.screenshot(path=os.path.join(OUT, 'flow-04-briefing.png'))
    results['errors-fresh'] = errs[:5]

    # ③ 오프닝을 본 세이브 — 새로고침해도 다시 뜨지 않는다
    page.reload()
    page.wait_for_timeout(2000)
    page.evaluate("() => { const b = document.getElementById('title-start'); if (b) b.click(); }")
    page.wait_for_timeout(2200)
    s6 = op_state(page)
    results['9-seen-save'] = s6
    print('③ 오프닝 본 세이브:', json.dumps({k: s6[k] for k in ('on', 'seen')}, ensure_ascii=False), s6['v102c'])
    ctx.close()

    # ── ② 구단이 이미 있는 세이브 + 오프닝 미시청 → 타이틀 뒤 로비에서 ──
    ctx2 = b.new_context(viewport={"width": W, "height": H}, device_scale_factor=2, is_mobile=True, has_touch=True)
    p2 = ctx2.new_page()
    p2.goto(f"http://127.0.0.1:{PORT}/index.html?notitle=1&noopening=1")
    p2.wait_for_timeout(1800)
    # 먼저 세이브를 하나 만든다(창단식 통과)
    for _ in range(24):
        r = p2.evaluate("""() => {
          const sec = document.getElementById('m-sec');
          if (!sec || !sec.classList.contains('on')) return 'none';
          const q = (a) => sec.querySelector('[data-act="'+a+'"]');
          if (q('fddone')) { q('fddone').click(); return 'club'; }
          if (q('fdmpick')) { q('fdmpick').click(); return 'mgr'; }
          const un = Array.from(sec.querySelectorAll('.fdd-card')).filter(c => !c.classList.contains('on'));
          if (un.length) { un[0].click(); return 'flip'; }
          const fd = document.getElementById('fdd-done');
          if (fd && !fd.hasAttribute('disabled')) { fd.click(); return 'draftdone'; }
          if (q('fdbrief')) return 'ready';
          return 'stuck';
        }""")
        p2.wait_for_timeout(550)
        if r in ('ready', 'none', 'stuck'):
            break
    p2.wait_for_timeout(1200)
    # 세이브를 '창단 완료' 상태로 심고, 오프닝 기록만 지운다
    seed = p2.evaluate("""() => {
      const k = 'dot-soccer-v3-save';
      const raw = localStorage.getItem(k);
      if (!raw) return { ok: false, keys: Object.keys(localStorage) };
      const S = JSON.parse(raw);
      S.totals = S.totals || {}; S.totals.matches = 3;
      S.secretary = S.secretary || {}; S.secretary.found = true; S.secretary.mgrPick = true; S.secretary.draft = true;
      S.secretary.tut = { done: true, step: 0, runs: 1 };
      localStorage.setItem(k, JSON.stringify(S));
      localStorage.removeItem('dot-soccer-opening-v1');
      return { ok: true, key: k, matches: S.totals.matches };
    }""")
    print('② 세이브 심기:', seed)
    p2.goto(f"http://127.0.0.1:{PORT}/index.html")
    p2.wait_for_timeout(1800)
    p2.evaluate("() => { const b = document.getElementById('title-start'); if (b) b.click(); }")
    p2.wait_for_timeout(2200)
    s7 = op_state(p2)
    results['10-existing-save'] = s7
    print('② 기존 세이브(창단 완료):', json.dumps({k: s7[k] for k in ('on', 'step', 'title', 'next')}, ensure_ascii=False), s7['v102c'])
    p2.screenshot(path=os.path.join(OUT, 'flow-05-existing-save-opening.png'))
    ctx2.close()
    b.close()

httpd.shutdown()
with open(os.path.join(OUT, 'flow-report.json'), 'w', encoding='utf-8') as f:
    json.dump(results, f, ensure_ascii=False, indent=1)
