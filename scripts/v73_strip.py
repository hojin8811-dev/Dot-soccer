"""톡-롤 드리블 연속 프레임 스트립 — 톡 직후 0.10초 간격 4장을 잘라 한 장으로 붙인다.
사용: python3 scripts/v73_strip.py [tag]
"""
import os, sys, time, math, json, subprocess
os.environ.setdefault('PLAYWRIGHT_BROWSERS_PATH', os.path.expanduser('~/.cache/ms-playwright'))
os.environ['LD_LIBRARY_PATH'] = '/workspace/.libs-chromium:' + os.environ.get('LD_LIBRARY_PATH', '')
from playwright.sync_api import sync_playwright
from PIL import Image, ImageDraw

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PORT = 8786
TAG = sys.argv[1] if len(sys.argv) > 1 else 'v73'
SHOT = os.path.join(REPO, 'preview/v73')
os.makedirs(SHOT, exist_ok=True)
W, H, DSC = 844, 390, 2
srv = subprocess.Popen([sys.executable, '-m', 'http.server', str(PORT), '--bind', '127.0.0.1'], cwd=REPO,
                       stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
time.sleep(1)
shots, meta = [], []
with sync_playwright() as pw:
    br = pw.chromium.launch(args=['--no-sandbox', '--disable-dev-shm-usage'])
    ctx = br.new_context(viewport={'width': W, 'height': H}, device_scale_factor=DSC, is_mobile=True, has_touch=True)
    pg = ctx.new_page()
    pg.on('pageerror', lambda e: print('PAGEERR', e))
    pg.goto('http://127.0.0.1:%d/?v=73&b=76' % PORT, wait_until='load')
    pg.wait_for_timeout(1200)
    pg.evaluate("() => localStorage.clear()")
    pg.reload(wait_until='load'); pg.wait_for_timeout(1500)
    pg.evaluate("() => { const G = DS.game, S = G.state(); S.tut={done:true,step:0,runs:1}; G.save(); G.renderAll(); G.closeModal(); }")
    pg.click('#screen-home [data-act="kickoff"]', force=True)
    pg.wait_for_timeout(2300)
    pg.evaluate("() => DS.Match.qaV73Reset()")
    print(pg.evaluate("() => DS.Match.debugDribble('home', 110)"))
    # 톡 직후를 기다렸다가 0.10초 간격 4장
    t0 = time.time()
    while time.time() - t0 < 40:
        st = pg.evaluate("() => DS.Match.qaV73()")
        if st and st['tapT'] and st['tapT'] > 0.24 and st['d'] < 3.2:
            break
        pg.wait_for_timeout(25)
    for k in range(4):
        st = pg.evaluate("() => DS.Match.qaV73()")
        bs = pg.evaluate("() => DS.Match.ballScreen()")
        path = os.path.join(SHOT, '%s_tap_%d.png' % (TAG, k))
        pg.screenshot(path=path)
        shots.append(path)
        meta.append({'k': k, 'd': st['d'], 'z': st['z'], 'tapT': st['tapT'], 'ballX': bs['x'], 'ballY': bs['y']})
        print('frame%d d=%.2f z=%.2f tapT=%.2f ball=(%.0f,%.0f)' % (k, st['d'], st['z'], st['tapT'], bs['x'], bs['y']))
        pg.wait_for_timeout(100)
    br.close()
srv.terminate()

# 크롭해서 한 줄로 붙이기 (공 중심 기준 300×200 CSS px)
cw, ch = 320, 210
crops = []
for k, (p, m) in enumerate(zip(shots, meta)):
    im = Image.open(p)
    cx = int(m['ballX'] * DSC)
    cy = int(m['ballY'] * DSC)
    left = max(0, min(im.width - cw * DSC, cx - cw * DSC // 2))
    top = max(0, min(im.height - ch * DSC, cy - ch * DSC // 2))
    c = im.crop((left, top, left + cw * DSC, top + ch * DSC))
    d = ImageDraw.Draw(c)
    d.rectangle([0, 0, 168, 30], fill=(0, 0, 0))
    d.text((8, 7), 't=+%.2fs  d=%.2f' % (k * 0.10, m['d']), fill=(255, 255, 255))
    crops.append(c)
strip = Image.new('RGB', (cw * DSC * len(crops), ch * DSC), (10, 20, 16))
for i, c in enumerate(crops):
    strip.paste(c, (i * cw * DSC, 0))
out = os.path.join(SHOT, '%s_tap_strip.png' % TAG)
strip.save(out)
print('STRIP', out, strip.size)
print('META', json.dumps(meta, ensure_ascii=False))
