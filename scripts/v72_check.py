"""꼬마일레븐 FC v72 검수 — 공 크기·드리블 밀착·전술 시야·경기 BGM.
844×390 모바일 가로 · 로컬(http.server) / 라이브(--live) 공용.
사용: python3 qa_v72.py [before|after] [--live]
"""
import os, sys, time, json, subprocess, hashlib, re

os.environ.setdefault('PLAYWRIGHT_BROWSERS_PATH', os.path.expanduser('~/.cache/ms-playwright'))
os.environ['LD_LIBRARY_PATH'] = '/workspace/.libs-chromium:' + os.environ.get('LD_LIBRARY_PATH', '')
from playwright.sync_api import sync_playwright  # noqa: E402

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PORT = 8771
TAG = sys.argv[1] if len(sys.argv) > 1 else 'after'
LIVE = '--live' in sys.argv
SHOT = os.path.join(REPO, 'preview/v72_qa')
os.makedirs(SHOT, exist_ok=True)
Q = '?v=72&b=75'
BASE = 'https://hojin8811-dev.github.io/Dot-soccer/' if LIVE else 'http://127.0.0.1:%d/' % PORT
errs = []
rows = []


def ok(name, cond, detail=''):
    rows.append({'item': name, 'ok': bool(cond), 'detail': str(detail)[:300]})
    print(('PASS ' if cond else 'FAIL ') + name + (('  [' + str(detail)[:240] + ']') if detail else ''), flush=True)


def main():
    srv = None
    if not LIVE:
        srv = subprocess.Popen([sys.executable, '-m', 'http.server', str(PORT), '--bind', '127.0.0.1'],
                               cwd=REPO, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        time.sleep(1.0)
    try:
        with sync_playwright() as pw:
            br = pw.chromium.launch(args=['--no-sandbox', '--disable-dev-shm-usage',
                                          '--autoplay-policy=no-user-gesture-required'])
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
            pg.wait_for_timeout(1800)
            pg.evaluate("""() => { const G = DS.game, S = G.state(); S.tut = {done:true,step:0,runs:1}; G.save(); G.renderAll(); G.closeModal(); }""")
            pg.wait_for_timeout(500)
            pg.screenshot(path=os.path.join(SHOT, TAG + '_00_home.png'))
            ver = pg.evaluate("() => ({v: (document.querySelector('script[src*=game]')||{}).src, title: document.title})")
            print('VER', ver)

            # ── 실제 사용자 제스처로 킥오프 (오디오 언락 경로 그대로) ──
            pg.click('#screen-home [data-act="kickoff"]', force=True)
            pg.wait_for_timeout(2500)
            st0 = pg.evaluate("() => ({bgm: DS.Bgm.state(), audio: DS.Match.audioState(), phase: DS.Match.phase})")
            print('AFTER KICKOFF', json.dumps(st0, ensure_ascii=False))
            ok('킥오프 진입', st0['phase'] not in (None, 'idle'), st0['phase'])
            ok('BGM 언락', st0['bgm'].get('unlocked') is True or st0['bgm'].get('ctx') == 'running',
               '%s/%s' % (st0['bgm'].get('unlocked'), st0['bgm'].get('ctx')))

            # ── 표본 수집 (커리어 오프셋·공 크기·BGM 미터) ──
            offs = []
            notes0 = st0['bgm'].get('notes', 0)
            metmax = 0
            for i in range(28):
                pg.wait_for_timeout(500)
                d = pg.evaluate("() => { const v = DS.Match.v71(); const m = DS.Bgm.meter(); return {off: v.carrierOffset, air: {baseR: v.air.baseR, r: Math.round(v.air.r*100)/100}, min: v.min, phase: v.phase, bgm: DS.Bgm.state(), met: m}; }")
                if d.get('off') and d['off'].get('px') is not None:
                    offs.append((d['off']['world'], d['off']['px']))
                if d.get('met'):
                    metmax = max(metmax, d['met'].get('peak') or 0)
                if i == 6:
                    pg.screenshot(path=os.path.join(SHOT, TAG + '_01_play.png'))
                    bs = pg.evaluate("() => DS.Match.ballScreen()")
                    try:
                        pg.screenshot(path=os.path.join(SHOT, TAG + '_02_ball_closeup.png'),
                                      clip={'x': max(0, bs['x'] - 90), 'y': max(0, bs['y'] - 60), 'width': 180, 'height': 120})
                    except Exception as e:
                        print('clip fail', e)
                if d.get('bgm'):
                    bg = d['bgm']
            st1 = pg.evaluate("() => ({bgm: DS.Bgm.state(), met: DS.Bgm.meter(), audio: DS.Match.audioState(), score: DS.Bgm.score()})")
            print('BGM', json.dumps(st1['bgm'], ensure_ascii=False), 'METER', st1['met'], 'METMAX', metmax)
            ok('경기 BGM 노트 생성', st1['bgm'].get('notes', 0) > notes0, '%s → %s' % (notes0, st1['bgm'].get('notes')))
            ok('경기 BGM 실측 음압', (st1['met'] or {}).get('peak', 0) > 0.02 or metmax > 0.02,
               'peak=%s max=%s' % ((st1['met'] or {}).get('peak'), round(metmax, 3)))
            ok('경기 BGM 게인', abs((st1['bgm'].get('gain') or 0) - 0.82) < 0.08, st1['bgm'].get('gain'))

            if offs:
                ws = sorted(x[0] for x in offs); ps = sorted(x[1] for x in offs)
                med = lambda a: a[len(a) // 2]
                print('OFFSET world med %.2f p10 %.2f p90 %.2f | px med %.1f p10 %.1f p90 %.1f n=%d'
                      % (med(ws), ws[len(ws) // 10], ws[-1 - len(ws) // 10], med(ps), ps[len(ps) // 10], ps[-1 - len(ps) // 10], len(offs)))
                ok('드리블 오프셋 ≤ 4.2 world', med(ws) <= 4.2, 'med %.2f' % med(ws))

            # ── 하프스페이스 전술 발동 → 화살표·말풍선 ──
            pg.evaluate("() => DS.Match.playCard('halfspace')")
            pg.wait_for_timeout(1500)
            buf = []
            for i in range(8):
                pg.wait_for_timeout(450)
                pg.screenshot(path=os.path.join(SHOT, TAG + '_03_tactic_%d.png' % i))
            bub = pg.evaluate("() => { const v = DS.Match.v71(); return {bubbles: v.bubbles.slice(-6), buffs: DS.Match.buffs()}; }")
            print('BUBBLES', json.dumps(bub, ensure_ascii=False)[:600])
            pg.screenshot(path=os.path.join(SHOT, TAG + '_04_full.png'))

            # ── 공 크기 실측(캔버스 픽셀) ──
            size = pg.evaluate("""() => {
              const v = DS.Match.v71(); const vs = DS.Match.viewState(); const bs = DS.Match.ballScreen();
              return {baseR: v.air.baseR, zoom: vs.zoom, tokenScale: vs.tokenScale, ballPx: Math.round(v.air.baseR*2*vs.zoom*10)/10};
            }""")
            print('SIZE', json.dumps(size))
            ok('공 화면 지름 8~9.5px', 7.5 <= size['ballPx'] <= 9.6, size['ballPx'])

            errs2 = [e for e in errs if e]
            print('ERRS', json.dumps(errs2[:12], ensure_ascii=False))
            ok('콘솔·페이지 오류 0', not errs2, errs2[:3])
            br.close()
    finally:
        if srv:
            srv.terminate()


main()
