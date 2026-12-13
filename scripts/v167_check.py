"""v167 최종 검증 — 로컬 844×390 실클릭(감독실) + 감독 50명 전신 자산 전수 200 확인.

  python3 v167_check.py            # 표본 감독 UI 검수 + 50장 자산 체크
"""
import os, json, subprocess, time, sys, urllib.request
os.environ.setdefault('LD_LIBRARY_PATH', '/workspace/localdeb/root/usr/lib/x86_64-linux-gnu')
from playwright.sync_api import sync_playwright

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
REPO = os.environ.get('DS_ROOT') or ROOT
OUT = '/workspace/downloads/v167'
BASE = json.load(open(os.environ.get('DS_SAVE') or '/workspace/ds-v167-work/v167-save.json', encoding='utf-8'))
ERRS = []
SAMPLE = sys.argv[1:] or ['m01', 'm07', 'm13', 'm31', 'm50']
PORT = 8099
URL = 'http://127.0.0.1:%d/index.html?v=167&b=195' % PORT

os.makedirs(OUT, exist_ok=True)

# ── 1. 자산 전수 200 ─────────────────────────────────────────
srv = subprocess.Popen(['python3', '-m', 'http.server', str(PORT), '--bind', '127.0.0.1'], cwd=REPO,
                       stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
time.sleep(1.2)
bad = []
sizes = {}
for i in range(1, 51):
    n = 'm%02d' % i
    try:
        r = urllib.request.urlopen('http://127.0.0.1:%d/assets/managers/tall/%s.webp' % (PORT, n), timeout=10)
        data = r.read()
        sizes[n] = len(data)
        if r.status != 200 or len(data) < 20000:
            bad.append((n, r.status, len(data)))
    except Exception as e:
        bad.append((n, 'ERR', str(e)[:60]))
print('TALL_HTTP bad=', bad, 'count=', len(sizes), 'min/max KB=', min(sizes.values()) // 1024, max(sizes.values()) // 1024)

# ── 2. 실클릭 UI 검수 ────────────────────────────────────────
def open_room(pg, mid):
    save = json.loads(json.dumps(BASE))
    s = json.loads(save['dot-soccer-v3-save'])
    s['managers'] = [mid]
    s['manager'] = mid
    save['dot-soccer-v3-save'] = json.dumps(s, ensure_ascii=False)
    pg.goto(URL, wait_until='load')
    pg.wait_for_timeout(600)
    pg.evaluate("""(b)=>{localStorage.clear(); const o=JSON.parse(b); Object.keys(o).forEach(k=>localStorage.setItem(k,o[k]));}""",
                json.dumps(save, ensure_ascii=False))
    pg.goto(URL, wait_until='load')
    pg.wait_for_timeout(2600)
    try:
        pg.click('#title-start', timeout=6000)
    except Exception as e:
        print(mid, 'title-start', str(e)[:80])
    pg.wait_for_timeout(2200)
    if 'on' in pg.evaluate("document.getElementById('m-sec')?.className || ''"):
        pg.mouse.click(838, 8)
        pg.wait_for_timeout(700)
    for _ in range(6):
        if not pg.evaluate("()=>{const e=document.getElementById('modal'); return !!e&&String(e.className).indexOf('on')>=0;}"):
            break
        try:
            pg.locator('#modal [data-act="closemodal"]').first.click(timeout=2000)
            pg.wait_for_timeout(400)
        except Exception:
            break
    if mid != 'm01':
        r = pg.evaluate("(id)=>{const g=window.DS&&window.DS.game; const f=g&&g.v124&&g.v124.setManager; return f? f(id) : 'no-hook';}", mid)
        print(mid, 'setManager', r)
        if r not in ('no-hook', mid):
            # 보유 목록에도 넣어야 감독실 목록/선임 표시가 맞는다
            pg.evaluate("(id)=>{try{const g=window.DS.game; const S=g.state?g.state():null; if(S&&S.managers){if(S.managers.indexOf(id)<0)S.managers.push(id); g.v124.setManager(id);}}catch(e){}}", mid)
        pg.wait_for_timeout(500)
    pg.locator('[data-act="tab"][data-tab="squad"]').first.click(timeout=8000)
    pg.wait_for_timeout(1600)
    pg.locator('[data-act="mgrmodal"]').first.click(timeout=8000)
    pg.wait_for_timeout(1400)


with sync_playwright() as p:
    b = p.chromium.launch(args=['--no-sandbox'])
    pg = b.new_page(viewport={'width': 844, 'height': 390}, device_scale_factor=2)
    pg.on('pageerror', lambda e: ERRS.append('pageerror: ' + str(e)[:300]))
    pg.on('console', lambda m: ERRS.append('console.error: ' + m.text[:200]) if m.type == 'error' else None)
    pg.on('response', lambda r: ERRS.append('HTTP %d: %s' % (r.status, r.url)) if r.status >= 400 else None)

    for mid in SAMPLE:
        open_room(pg, mid)
        info = pg.evaluate("""()=>{
          const h=document.querySelector('.mhero'), t=document.querySelector('.mhero-tall img'), s=document.querySelector('.mhero-sd img');
          const r=e=>e?{x:Math.round(e.getBoundingClientRect().x),y:Math.round(e.getBoundingClientRect().y),w:Math.round(e.getBoundingClientRect().width),h:Math.round(e.getBoundingClientRect().height),nat:e.naturalWidth+'x'+e.naturalHeight,ok:e.complete&&e.naturalWidth>0}:null;
          const bd=document.querySelector('#modal .sheet-body');
          const nameEl=document.querySelector('.mhero-name');
          const cards=[...document.querySelectorAll('.mcard')].map(c=>{const i=c.querySelector('img');return{n:1,img:i?(i.naturalWidth+'x'+i.naturalHeight):'none',ok:!!(i&&i.complete&&i.naturalWidth>0)}});
          const rows=[...document.querySelectorAll('.mrow')].map(c=>{const i=c.querySelector('img');return{ok:!!(i&&i.complete&&i.naturalWidth>0)}});
          return {hero:r(h), tall:r(t), sd:r(s), name:nameEl?nameEl.textContent.trim():null,
                  cards:cards.length, cardsBad:cards.filter(c=>!c.ok).length,
                  rows:rows.length, rowsBad:rows.filter(c=>!c.ok).length,
                  scrollH: bd?bd.scrollHeight:0, clientH: bd?bd.clientHeight:0};
        }""")
        print(mid, json.dumps(info, ensure_ascii=False))
        pg.screenshot(path=OUT + '/v167-local-%s.png' % mid)
        pg.evaluate("()=>{const b=document.querySelector('#modal .sheet-body'); if(b) b.scrollTop=Math.min(340,b.scrollHeight);}")
        pg.wait_for_timeout(350)
        pg.screenshot(path=OUT + '/v167-local-%s-scroll.png' % mid)

    # 후보 감독 카드 (감독실 하단) — m01 세이브에서 아래로 스크롤해 캡처
    open_room(pg, 'm01')
    pg.evaluate("()=>{const b=document.querySelector('#modal .sheet-body'); if(b) b.scrollTop=b.scrollHeight;}")
    pg.wait_for_timeout(400)
    pg.screenshot(path=OUT + '/v167-local-candidates.png')

    # 세로형 390×844
    pg2 = b.new_page(viewport={'width': 390, 'height': 844}, device_scale_factor=2)
    pg2.goto(URL, wait_until='load')
    pg2.wait_for_timeout(2500)
    pg2.screenshot(path=OUT + '/v167-local-portrait.png')
    pg2.close()

    print('ERRS', json.dumps(ERRS[:14], ensure_ascii=False))
    b.close()
srv.terminate()
