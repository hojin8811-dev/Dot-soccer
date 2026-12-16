#!/usr/bin/env python3
"""v196 탐침 — 고치기 전 증상을 수치로 잡는다(844×390 · 로컬 웹서버).

  python3 scripts/v196_probe.py            # 기본(ko)
  python3 scripts/v196_probe.py en ja      # 언어 지정

재는 것
  A 마이팀 팀컬러 바 잘림(.tcbar scrollWidth vs clientWidth · .tcnext)
  B 경기 하단 해설 줄 잘림(#m-comm-body .cmt-line scrollWidth/clientWidth · visible height)
  C 교체창 — 행 높이 · 한눈에 보이는 행 수 · 스크롤바 폭 · 선택 시 scrollTop 리셋
  D ×4🔒 클릭 — 시트/토스트 반응
  E 로비 순위 문구
  F 로마자 잔존(선택 화면 텍스트에서 사전 미스)
"""
import os, re, sys, json, functools, http.server, socketserver, threading
os.environ.setdefault('LD_LIBRARY_PATH', '/workspace/.libs/root/usr/lib/x86_64-linux-gnu:/workspace/.libs/root/lib/x86_64-linux-gnu')
from playwright.sync_api import sync_playwright

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PORT = int(os.environ.get('DS_PORT', '9811'))
OUT = os.environ.get('OUT', '/workspace/downloads/v196-probe')
STATE_2R = os.environ.get('STATE_2R', '/workspace/downloads/v189/state-2r.json')
Q = '?v=195&b=226'
os.makedirs(OUT, exist_ok=True)


class H(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a):
        pass


socketserver.TCPServer.allow_reuse_address = True
srv = socketserver.TCPServer(('127.0.0.1', PORT), functools.partial(H, directory=REPO))
threading.Thread(target=srv.serve_forever, daemon=True).start()
BASE = 'http://127.0.0.1:%d/' % PORT


def boot(pg, lang='ko', extra='&unlock=1'):
    pg.goto(BASE + 'index.html' + Q + '&lang=' + lang + extra, wait_until='load')
    pg.wait_for_timeout(520)
    try:
        pg.query_selector('#title-start').click(timeout=2500)
    except Exception:
        pass
    pg.wait_for_timeout(1400)


def close_modals(pg, n=4):
    for _ in range(n):
        st = pg.evaluate("""() => {
          const e = document.querySelector('#modal.on'); if (!e) { return ''; }
          const c = e.querySelector('[data-act="closemodal"], .st-next, .sheet-x');
          if (c) { c.click(); return 'x'; }
          e.classList.remove('on'); return 'n'; }""")
        if not st:
            return
        pg.wait_for_timeout(180)


def start_match(pg):
    close_modals(pg)
    for _ in range(10):
        if pg.evaluate("() => !!document.querySelector('[data-act=\"kickoff\"]')"):
            break
        pg.wait_for_timeout(300)
    pg.evaluate("() => { const b = document.querySelector('[data-act=\"kickoff\"]'); if (b) b.click(); }")
    pg.wait_for_timeout(900)
    if pg.evaluate("() => !!document.querySelector('#modal.on[data-lowxi=\"1\"]')"):
        pg.evaluate("() => { const b = document.querySelector('#modal.on [data-act=\"lowxigo\"]'); if (b) b.click(); }")
        pg.wait_for_timeout(1200)
    for _ in range(10):
        pg.wait_for_timeout(220)
        pg.evaluate("() => { const b = document.querySelector('[data-act=\"tutskip\"]'); if (b) b.click(); }")
        close_modals(pg, 1)
    return pg.evaluate("() => document.body.classList.contains('in-match')")


def sec_squad(pg, lang):
    pg.evaluate("() => { const b=document.querySelector('[data-act=\"tab\"][data-tab=\"squad\"]'); if (b) b.click(); }")
    pg.wait_for_timeout(700)
    m = pg.evaluate("""() => {
      const bar = document.querySelector('#screen-squad .sq-tcrow .tcbar');
      if (!bar) { return null; }
      const row = document.querySelector('#screen-squad .sq-tcrow');
      const nx = bar.querySelector('.tcnext');
      const x15 = bar.querySelector('.x15');
      const out = { txt: (bar.innerText || '').replace(/\\n/g, ' '),
        sw: bar.scrollWidth, cw: bar.clientWidth, w: Math.round(bar.getBoundingClientRect().width),
        rowW: Math.round(row.getBoundingClientRect().width),
        nxSw: nx ? nx.scrollWidth : -1, nxCw: nx ? nx.clientWidth : -1,
        x15Sw: x15 ? x15.scrollWidth : -1, x15Cw: x15 ? x15.clientWidth : -1 };
      return out; }""")
    print('[%s] A tcbar' % lang, json.dumps(m, ensure_ascii=False))
    pg.screenshot(path=os.path.join(OUT, 'A-squad-%s.png' % lang))
    return m


def sec_match(pg, lang):
    ok = start_match(pg)
    print('[%s] in-match' % lang, ok)
    if not ok:
        return None
    out = {}
    # 해설 줄 — 20분 정도 진행하며 가장 긴 줄이 잘리는지
    pg.evaluate("() => { try { DS.Match.setSpeed(2); } catch (e) {} }")
    clip = []
    for i in range(26):
        pg.wait_for_timeout(350)
        pg.evaluate("() => { const t = document.querySelector('[data-act=\"tutskip\"]'); if (t) t.click(); }")
        c = pg.evaluate("""() => {
          const body = document.querySelector('#m-comm-body');
          if (!body) { return null; }
          const lines = Array.prototype.slice.call(body.querySelectorAll('.cmt-line'));
          const vis = lines.filter(e => getComputedStyle(e).display !== 'none');
          const l = vis[vis.length - 1];
          if (!l) { return null; }
          return { txt: (l.innerText || '').replace(/\\n/g, ' '), sw: l.scrollWidth, cw: l.clientWidth,
            clipped: l.scrollWidth > l.clientWidth + 1, bodyH: Math.round(body.getBoundingClientRect().height),
            lineH: Math.round(l.getBoundingClientRect().height), len: (l.innerText || '').length }; }""")
        if c and c['clipped']:
            clip.append(c)
    out['comm_clip'] = clip[:4]
    out['comm_clip_n'] = len(clip)
    print('[%s] B 해설 줄 잘림 %d건' % (lang, len(clip)), json.dumps(clip[:3], ensure_ascii=False)[:400])
    pg.screenshot(path=os.path.join(OUT, 'B-match-%s.png' % lang))

    # 교체창
    pg.evaluate("() => { const b = document.querySelector('[data-act=\"subs\"]'); if (b) b.click(); }")
    pg.wait_for_timeout(600)
    sub = pg.evaluate("""() => {
      const ov = document.querySelector('#m-overlay.on');
      if (!ov) { return null; }
      const list = ov.querySelectorAll('.sub-list');
      const rows = ov.querySelectorAll('.sub-item');
      const r0 = rows[0];
      const info = Array.prototype.map.call(list, l => ({ ch: l.clientHeight, sh: l.scrollHeight,
        ow: l.offsetWidth, cw: l.clientWidth, sbw: l.offsetWidth - l.clientWidth }));
      return { lists: info, nRows: rows.length, rowH: r0 ? Math.round(r0.getBoundingClientRect().height) : -1,
        visRows: r0 ? Math.floor(info[0].ch / r0.getBoundingClientRect().height) : -1,
        txt: (ov.innerText || '').replace(/\\n/g, ' ').slice(0, 220),
        popup: !!ov.querySelector('.sub-mood') }; }""")
    print('[%s] C 교체창' % lang, json.dumps(sub, ensure_ascii=False)[:600])
    out['sub'] = sub
    pg.screenshot(path=os.path.join(OUT, 'C-subs-%s.png' % lang))
    # 스크롤 내린 뒤 선택 → scrollTop 유지?
    scr = pg.evaluate("""() => {
      const ov = document.querySelector('#m-overlay.on'); if (!ov) { return null; }
      const l = ov.querySelectorAll('.sub-list')[0];
      l.scrollTop = 60;
      const before = l.scrollTop;
      const btns = ov.querySelectorAll('.sub-list .sub-item');
      const t = btns[Math.min(btns.length - 1, 4)];
      if (t) { t.click(); }
      return { before: before, after: (function () {
        const ov2 = document.querySelector('#m-overlay.on'); if (!ov2) { return -1; }
        const l2 = ov2.querySelectorAll('.sub-list')[0];
        return l2 ? l2.scrollTop : -1; })(), sh: l.scrollHeight, ch: l.clientHeight }; }""")
    print('[%s] C2 스크롤 유지' % lang, json.dumps(scr, ensure_ascii=False))
    out['scroll'] = scr
    pg.screenshot(path=os.path.join(OUT, 'C2-subs-scrolled-%s.png' % lang))
    # 교체창 안 텍스트(로마자 의심)
    out['sub_txt'] = pg.evaluate("() => { const ov=document.querySelector('#m-overlay.on'); return ov ? (ov.innerText||'').split('\\n').slice(0,26) : []; }")
    print('[%s] C3 교체창 텍스트' % lang, json.dumps(out['sub_txt'], ensure_ascii=False)[:700])
    pg.evaluate("() => { const b = document.querySelector('#m-overlay.on [data-act=\"subclose\"]'); if (b) b.click(); }")
    pg.wait_for_timeout(400)
    # ×4🔒
    lock = pg.evaluate("""() => {
      const b = document.querySelector('[data-act="speed"][data-v="4"]');
      if (!b) { return null; }
      return { cls: b.className, txt: b.textContent }; }""")
    print('[%s] D ×4 버튼' % lang, json.dumps(lock, ensure_ascii=False))
    if lock and 'locked' in lock['cls']:
        before = pg.evaluate("() => ({ sheet: !!document.querySelector('#modal.on'), toast: (document.querySelector('#toast.on') || {}).innerText || '' })")
        pg.evaluate("() => { const b = document.querySelector('[data-act=\"speed\"][data-v=\"4\"]'); if (b) b.click(); }")
        pg.wait_for_timeout(700)
        after = pg.evaluate("() => ({ sheet: !!document.querySelector('#modal.on'), sheetTxt: (document.querySelector('#modal.on') || {}).innerText ? String(document.querySelector('#modal.on').innerText).slice(0,60) : '', toast: (document.querySelector('#toast.on') || {}).innerText || '' })")
        print('[%s] D2 ×4 클릭' % lang, json.dumps({'before': before, 'after': after}, ensure_ascii=False))
        out['lock'] = {'before': before, 'after': after}
        pg.screenshot(path=os.path.join(OUT, 'D-x4lock-%s.png' % lang))
        close_modals(pg, 2)
    # 하프타임까지 → 팀 토크 이름 로마자 확인
    return out


def sec_lobby_text(pg, lang):
    pg.evaluate("() => { const b = document.querySelector('[data-act=\"tab\"][data-tab=\"home\"]'); if (b) b.click(); }")
    pg.wait_for_timeout(700)
    txt = pg.evaluate("""() => { const s = document.querySelector('#screen-home');
      return s ? (s.innerText || '') : ''; }""")
    rank = [l for l in txt.split('\n') if '위' in l or 'rank' in l.lower() or 'st' in l.lower()]
    print('[%s] E 로비 순위권 줄' % lang, json.dumps([l for l in rank if '📊' in l or '이기면' in l or 'win' in l.lower()][:4], ensure_ascii=False))
    pg.screenshot(path=os.path.join(OUT, 'E-lobby-%s.png' % lang))
    mis = pg.evaluate("() => { const m = (DS.I18N && DS.I18N.misses) || {}; return Object.keys(m).slice(0, 40); }")
    print('[%s] F IA.misses %d' % (lang, len(mis)), json.dumps(mis, ensure_ascii=False)[:900])


def run(langs):
    with sync_playwright() as pw:
        br = pw.chromium.launch(args=['--disable-dev-shm-usage'])
        for lang in langs:
            ctx = br.new_context(viewport={'width': 844, 'height': 390}, device_scale_factor=2,
                                 storage_state=STATE_2R, service_workers='block')
            pg = ctx.new_page()
            errs = []
            pg.on('console', lambda m: errs.append(m.text) if m.type == 'error' else None)
            pg.on('pageerror', lambda e: errs.append(str(e)))
            boot(pg, lang)
            sec_lobby_text(pg, lang)
            sec_squad(pg, lang)
            sec_match(pg, lang)
            print('[%s] 콘솔' % lang, errs[:4])
            ctx.close()
        br.close()


if __name__ == '__main__':
    run(sys.argv[1:] or ['ko'])
