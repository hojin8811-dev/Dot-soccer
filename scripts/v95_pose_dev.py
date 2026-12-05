#!/usr/bin/env python3
"""v95 — 포즈 근접 확인용(개발). 표식(마젠타 사각형)으로 선수를 찾아 잘라 본다."""
import os, sys, time, subprocess
os.environ.setdefault('PLAYWRIGHT_BROWSERS_PATH', '/workspace/.cache/ms-playwright')
os.environ['LD_LIBRARY_PATH'] = '/workspace/.cache/syslibs/usr/lib/x86_64-linux-gnu'
from playwright.sync_api import sync_playwright
from PIL import Image

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PORT = int(os.environ.get('PORT', '8983'))
OUT = os.path.join(REPO, 'preview/v95')
POSES = sys.argv[1:] or ['kick', 'pass', 'tackle', 'header', 'dive', 'celebrate', 'run', 'idle']
CLEAN = """() => { const m=document.getElementById('m-sec'); if(m){while(m.firstChild)m.removeChild(m.firstChild);m.classList.remove('on');}
 const md=document.getElementById('modal'); if(md){md.classList.remove('on');md.innerHTML='';}
 document.querySelectorAll('.tut').forEach(e=>e.remove());
 const S=DS.game.state(); S.tut={done:true,step:0,runs:1}; S.secretary.tut.done=true; S.secretary.found=true;
 S.guide={done:{},open:false,hidden:true}; DS.game.save(); }"""

srv = subprocess.Popen([sys.executable, '-m', 'http.server', str(PORT), '--bind', '127.0.0.1'],
                       cwd=REPO, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
time.sleep(1)
try:
    with sync_playwright() as pw:
        b = pw.chromium.launch()
        pg = b.new_page(viewport={'width': 844, 'height': 390}, device_scale_factor=3)
        pg.goto('http://127.0.0.1:%d/?v=95&b=100&notitle=1&noopening=1' % PORT, wait_until='load')
        pg.wait_for_timeout(1500)
        pg.evaluate(CLEAN); pg.wait_for_timeout(300)
        pg.evaluate("() => DS.game.setTab('home')"); pg.wait_for_timeout(200)
        pg.evaluate("() => { const a=document.querySelector('[data-act=kickoff]'); if(a) a.click(); }")
        pg.wait_for_timeout(4500)
        pg.evaluate("() => DS.Match.setCutin(false)")
        for pose in POSES:
            r = pg.evaluate("(p) => DS.Match.qaV95Pose(p, 'home')", pose)
            pg.wait_for_timeout(140)
            pg.evaluate("() => DS.Match.qaPause(true)"); pg.wait_for_timeout(90)
            r = pg.evaluate("(p) => DS.Match.qaV95Pose(p, 'home')", pose)
            pg.evaluate("(n) => DS.Match.qaV95Mark(n)", r['name'] if r else None)
            pg.wait_for_timeout(180)
            raw = os.path.join(OUT, '_mark-%s.png' % pose)
            pg.screenshot(path=raw)
            im = Image.open(raw).convert('RGB')
            w, h = im.size
            px = im.load()
            xs, ys = [], []
            for y in range(0, h, 2):
                for x in range(0, w, 2):
                    rr, gg, bb = px[x, y]
                    if rr > 200 and gg < 90 and bb > 200:
                        xs.append(x); ys.append(y)
            if xs:
                box = (max(0, min(xs) - 6), max(0, min(ys) - 6), min(w, max(xs) + 6), min(h, max(ys) + 6))
                crop = im.crop(box)
                sc = max(1, int(360 / max(1, crop.height)))
                crop.resize((crop.width * sc, crop.height * sc), Image.LANCZOS).save(
                    os.path.join(OUT, '_zoom-%s.png' % pose))
                print('  crop', pose, box, crop.size, flush=True)
            else:
                print('  MARK NOT FOUND', pose, flush=True)
            pg.evaluate("() => DS.Match.qaV95Mark(null)")
            pg.evaluate("() => DS.Match.qaPause(false)")
        b.close()
finally:
    srv.terminate()
