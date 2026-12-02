"""v73 톡-롤 드리블 파형 측정 — 844×390 모바일 가로.
엔진 프레임(1/60s)으로 공-선수 거리를 받아 0.12초 간격으로 다시 샘플링하고,
'톡' 이벤트(차기) 사이의 거리 파형(골↔마루)을 수치로 판정한다.
사용: python3 scripts/v73_tap.py [--live] [tag]
  --live  : 라이브(v72) 기준선 — 같은 방식(qaTrace)으로 거리 파형을 잰다.
"""
import os, sys, time, json, math, subprocess, statistics

os.environ.setdefault('PLAYWRIGHT_BROWSERS_PATH', os.path.expanduser('~/.cache/ms-playwright'))
os.environ['LD_LIBRARY_PATH'] = '/workspace/.libs-chromium:' + os.environ.get('LD_LIBRARY_PATH', '')
from playwright.sync_api import sync_playwright  # noqa: E402

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PORT = 8777
LIVE = '--live' in sys.argv
ARGS = [a for a in sys.argv[1:] if not a.startswith('--')]
TAG = ARGS[0] if ARGS else ('live72' if LIVE else 'v73')
Q = '?v=72&b=75' if LIVE else '?v=73&b=76'
BASE = 'https://hojin8811-dev.github.io/Dot-soccer/' if LIVE else 'http://127.0.0.1:%d/' % PORT
SHOT = os.path.join(REPO, 'preview/v73')
os.makedirs(SHOT, exist_ok=True)
errs = []


def resample(frames, step=0.12):
    out, nxt = [], None
    for f in frames:
        if nxt is None:
            nxt = f['t']
        if f['t'] + 1e-9 >= nxt:
            out.append((round(f['t'], 2), round(f['d'], 2)))
            nxt += step
    return out


def segments(frames, max_gap=0.25, min_len=14):
    segs, cur, last = [], [], None
    for f in frames:
        if f.get('mv') != 1 or not f.get('d'):
            if len(cur) > min_len:
                segs.append(cur)
            cur, last = [], None
            continue
        if last is not None and f['t'] - last > max_gap:
            if len(cur) > min_len:
                segs.append(cur)
            cur = []
        cur.append(f)
        last = f['t']
    if len(cur) > min_len:
        segs.append(cur)
    return segs


def cycles(seg, evs):
    """톡 이벤트 사이 구간: 마루(최대 거리)와 그 구간 길이."""
    out = []
    ts = [e['t'] for e in evs]
    for i in range(len(ts)):
        t0 = ts[i]
        t1 = ts[i + 1] if i + 1 < len(ts) else None
        ds = [f['d'] for f in seg if f['t'] >= t0 and (t1 is None or f['t'] < t1)]
        if len(ds) < 6:
            continue
        out.append({'d0': round(ds[0], 2), 'peak': round(max(ds), 2), 'trough': round(min(ds), 2),
                    'dur': round((t1 - t0) if t1 else 0, 2), 'n': len(ds)})
    return out


def main():
    srv = None
    if not LIVE:
        srv = subprocess.Popen([sys.executable, '-m', 'http.server', str(PORT), '--bind', '127.0.0.1'],
                               cwd=REPO, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        time.sleep(1.0)
    try:
        with sync_playwright() as pw:
            br = pw.chromium.launch(args=['--no-sandbox', '--disable-dev-shm-usage'])
            ctx = br.new_context(viewport={'width': 844, 'height': 390}, device_scale_factor=2,
                                 is_mobile=True, has_touch=True)
            pg = ctx.new_page()
            pg.on('console', lambda m: errs.append('console: ' + m.text[:200]) if m.type == 'error' else None)
            pg.on('pageerror', lambda e: errs.append('pageerror: ' + str(e)[:200]))
            pg.on('response', lambda r: errs.append('http%d %s' % (r.status, r.url)) if r.status >= 400 else None)
            pg.goto(BASE + Q, wait_until='load')
            pg.wait_for_timeout(1500)
            pg.evaluate("() => localStorage.clear()")
            pg.reload(wait_until='load')
            pg.wait_for_timeout(1700)
            pg.evaluate("""() => { const G = DS.game, S = G.state(); S.tut = {done:true,step:0,runs:1};
                           G.save(); G.renderAll(); G.closeModal(); }""")
            pg.click('#screen-home [data-act="kickoff"]', force=True)
            pg.wait_for_timeout(2300)

            allfr, allev = [], []
            if LIVE:
                pg.evaluate("() => DS.Match.qaTrace(true)")
            else:
                pg.evaluate("() => DS.Match.qaV73Reset()")
            # 1) 오픈 필드 드릴(압박이 적은 자기 진영에서 전방으로) — 파형 검증의 기준 장면
            print(pg.evaluate("() => DS.Match.debugDribble('home', 112)"))
            pg.wait_for_timeout(2600)
            for k in range(4):   # 0.15초 간격 4장
                pg.screenshot(path=os.path.join(SHOT, '%s_strip_%d.png' % (TAG, k)))
                pg.wait_for_timeout(150)
            pg.wait_for_timeout(600)
            if LIVE:
                fr = pg.evaluate("() => DS.Match.qaTraceOut()")
                for f in fr:
                    if f.get('carry') and f.get('cx') is not None:
                        f['d'] = round(math.hypot(f['x'] - f['cx'], f['y'] - f['cy']), 3)
                        f['mv'] = 1
                    else:
                        f['d'] = 0; f['mv'] = 0
                pg.evaluate("() => DS.Match.qaTrace(false)")
                ev = []
            else:
                fr = pg.evaluate("() => DS.Match.qaV73Trace()")
                ev = pg.evaluate("() => DS.Match.qaV73().ev")
            st = None if LIVE else pg.evaluate("() => DS.Match.qaV73()")
            print('DRILL taps=%s frames=%d' % ((st or {}).get('taps'), len(fr)), flush=True)

            # 2) 실경기 표본(자연스러운 드리블 포함)
            if not LIVE:
                pg.evaluate("() => DS.Match.qaV73Reset()")
            pg.wait_for_timeout(14000)
            if LIVE:
                pg.evaluate("() => DS.Match.qaTrace(true)")
                pg.wait_for_timeout(14000)
                fr2 = pg.evaluate("() => DS.Match.qaTraceOut()")
                for f in fr2:
                    if f.get('carry') and f.get('cx') is not None:
                        f['d'] = round(math.hypot(f['x'] - f['cx'], f['y'] - f['cy']), 3)
                        f['mv'] = 1
                    else:
                        f['d'] = 0; f['mv'] = 0
                ev2 = []
            else:
                fr2 = pg.evaluate("() => DS.Match.qaV73Trace()")
                ev2 = pg.evaluate("() => DS.Match.qaV73().ev")
            print('MATCH frames=%d ev=%d' % (len(fr2), len(ev2)), flush=True)

            for label, frs, evs in (('DRILL', fr, ev), ('MATCH', fr2, ev2)):
                segs = segments(frs)
                if not segs:
                    print(label, 'no segments'); continue
                # 톡 이벤트가 가장 많은 구간(파형 검증) — 없으면 가장 긴 구간
                def evn(s):
                    t0, t1 = s[0]['t'], s[-1]['t']
                    return len([e for e in evs if t0 <= e['t'] <= t1])
                s0 = max(segs, key=lambda s: (evn(s), len(s)))
                print('%s segments=%d (len %s) tap-seg=%d' % (label, len(segs), [len(s) for s in segs][:8], evn(s0)))
                ser = resample(s0)
                print('%s SERIES(0.12s) n=%d' % (label, len(ser)))
                print('  ' + ' '.join('%.2f' % d for t, d in ser[:70]), flush=True)
                cy = cycles(s0, evs) if evs else []
                if cy:
                    print('%s CYCLES n=%d' % (label, len(cy)))
                    for c in cy[:10]:
                        print('   tap→peak %.2f→%.2f (dur %.2fs)' % (c['d0'], c['peak'], c['dur']))
                    print('%s AMP(peak-trough) median %.2f  peak median %.2f  trough median %.2f  dur median %.2fs'
                          % (label,
                             statistics.median([c['peak'] - c['trough'] for c in cy]),
                             statistics.median([c['peak'] for c in cy]),
                             statistics.median([c['trough'] for c in cy]),
                             statistics.median([c['dur'] for c in cy])))
                ds = [f['d'] for f in s0]
                print('%s d min %.2f max %.2f med %.2f p10 %.2f p90 %.2f SD %.2f'
                      % (label, min(ds), max(ds), statistics.median(ds),
                         sorted(ds)[len(ds) // 10], sorted(ds)[-1 - len(ds) // 10], statistics.pstdev(ds)))
                with open(os.path.join(SHOT, '%s_%s.json' % (TAG, label)), 'w') as fp:
                    json.dump({'series': ser, 'cycles': cy}, fp, ensure_ascii=False, indent=1)
            print('ERRS', json.dumps([e for e in errs if e][:8], ensure_ascii=False))
            br.close()
    finally:
        if srv:
            srv.terminate()


main()
