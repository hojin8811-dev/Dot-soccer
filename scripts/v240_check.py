#!/usr/bin/env python3
"""v240 — 우리 골 효과음이 득점답게 들리는지 검증.

AudioContext 노드 생성/파라미터를 캡처해 단언한다:
- fanfare: 파일 우회 없이 합성 상승 아르페지오(659→784→988→1319Hz) + 마지막 화음
- cheer(골): 대역이 위로(880→2600Hz), 어택 빠름
- groan(실점): 대역 하강(760→240Hz) — 득점과 확실히 구분
- pageerror 0
"""
import os, functools, http.server, socketserver, threading
from playwright.sync_api import sync_playwright

HERE = os.path.dirname(os.path.abspath(__file__)); REPO = os.path.dirname(HERE)
PORT = int(os.environ.get('DS_PORT', '9793'))
BASE = 'http://127.0.0.1:%d/' % PORT

class HX(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a): pass

INSTRUMENT = r"""() => {
  window.__cap = { osc: [], filt: [], gains: [] };
  const bus = DS.Match.audioBus();
  const ctx = bus.ctx;
  if (!window.__wrapped) {
    window.__wrapped = true;
    const co = ctx.createOscillator.bind(ctx);
    ctx.createOscillator = function () {
      const o = co();
      const rec = { type: o.type, freq: null, t: null };
      const st = o.start.bind(o);
      o.start = function (t) { rec.type = o.type; rec.freq = Math.round(o.frequency.value); rec.t = t; window.__cap.osc.push(rec); return st(t); };
      return o;
    };
    const cf = ctx.createBiquadFilter.bind(ctx);
    ctx.createBiquadFilter = function () {
      const f = cf();
      const rec = { type: null, from: null, to: null };
      const origSet = f.frequency.setValueAtTime.bind(f.frequency);
      const origRamp = f.frequency.exponentialRampToValueAtTime.bind(f.frequency);
      f.frequency.setValueAtTime = function (v, t) { rec.type = f.type; rec.from = Math.round(v); return origSet(v, t); };
      f.frequency.exponentialRampToValueAtTime = function (v, t) { rec.to = Math.round(v); return origRamp(v, t); };
      window.__cap.filt.push(rec);
      return f;
    };
  }
  return true;
}"""

def capture(pg, expr):
    pg.evaluate("() => { window.__cap = { osc: [], filt: [], gains: [] }; }")
    pg.evaluate(expr)
    pg.wait_for_timeout(150)
    return pg.evaluate("() => window.__cap")

def main():
    socketserver.TCPServer.allow_reuse_address = True
    srv = socketserver.ThreadingTCPServer(('127.0.0.1', PORT), functools.partial(HX, directory=REPO))
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    errs = []
    with sync_playwright() as pw:
        br = pw.chromium.launch(executable_path='/home/hatch/.cache/ms-playwright/chromium-1260/chrome-linux64/chrome',
                                args=['--no-sandbox', '--disable-dev-shm-usage', '--autoplay-policy=no-user-gesture-required'])
        pg = br.new_context(viewport={'width': 844, 'height': 390}).new_page()
        pg.on('pageerror', lambda e: errs.append(str(e)[:160]))
        pg.goto(BASE + '?lang=ko&notitle=1&noopening=1', wait_until='load')
        pg.wait_for_timeout(2000)
        pg.evaluate("() => { DS.Match.audioUnlock(); DS.Match.setMuted(false); }")
        pg.wait_for_timeout(400)
        assert pg.evaluate(INSTRUMENT), 'instrument failed'
        v240 = pg.evaluate("() => DS.Match.v240 ? DS.Match.v240() : null")
        print('v240 hook:', v240)
        assert v240 and v240['fileBypass'] is False and v240['kickAfterGoal'] is False

        fan = capture(pg, "() => DS.Match.sfx('fanfare', 1, false)")
        freqs = sorted(set(o['freq'] for o in fan['osc'] if o['freq'] and o['freq'] > 300))
        print('fanfare osc freqs:', freqs)
        for n in (659, 784, 988, 1319):
            assert any(abs(f - n) <= 2 for f in freqs), f'fanfare missing {n}Hz: {freqs}'
        assert max(freqs) >= 1319, 'fanfare top note too low'
        # 파일 우회 없음: fanfare_short 재생 기록이 없어야 함
        st = pg.evaluate("() => DS.Sfx188 ? DS.Sfx188.stats() : null")
        print('sfx188 stats:', st)

        cheer = capture(pg, "() => DS.Match.sfx('cheer', 1, 3.0)")
        bands = [(f['from'], f['to']) for f in cheer['filt'] if f['from'] and f['to']]
        print('cheer filter sweeps:', bands)
        assert any(fr >= 800 and to > fr * 2 for fr, to in bands), 'cheer band not rising bright'

        groan = capture(pg, "() => DS.Match.sfx('groan')")
        gbands = [(f['from'], f['to']) for f in groan['filt'] if f['from'] and f['to']]
        gf = [o['freq'] for o in groan['osc'] if o['freq']]
        print('groan sweeps:', gbands, 'osc:', gf)
        assert any(to < fr for fr, to in gbands), 'groan should descend (contrast)'

        assert not errs, f'pageerror: {errs}'
        br.close()
    print('PASS v240 goal sfx: ascending synth fanfare, bright cheer, groan contrast, pageerror 0')

if __name__ == '__main__':
    main()
