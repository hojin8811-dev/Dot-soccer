#!/usr/bin/env python3
"""v69 포메이션 평균 위치 맵 — 실측 평균 좌표(posIn/posDef)를 피치 그림으로.

  ROOT=/workspace/ds-v68 python3 scripts/v69_map.py
결과: preview/v69/v69-shape-map.png (4포메이션 × 공격/수비 평균 위치)
"""
import json, os, subprocess, sys, time

os.environ.setdefault('PLAYWRIGHT_BROWSERS_PATH', '/workspace/.cache/ms-playwright')
os.environ.setdefault('LD_LIBRARY_PATH', '/workspace/.cache/syslibs/usr/lib/x86_64-linux-gnu:'
                      '/workspace/.cache/syslibs/lib/x86_64-linux-gnu:' + os.environ.get('LD_LIBRARY_PATH', ''))
from playwright.sync_api import sync_playwright
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle, Circle, Arc
from matplotlib import font_manager as fm

for _fp in ('/usr/share/fonts/pickle-hwp/NotoSansCJKkr-Regular.otf',
            '/usr/share/fonts/pickle-hwp/NotoSansCJKkr-Bold.otf'):
    try:
        fm.fontManager.addfont(_fp)
    except Exception:
        pass
plt.rcParams['font.family'] = ['Noto Sans CJK KR', 'DejaVu Sans']
plt.rcParams['axes.unicode_minus'] = False

ROOT = os.environ.get('ROOT', '/workspace/ds-v68')
CHROME = '/workspace/.cache/ms-playwright/chromium-1255/chrome-linux64/chrome'
PORT = int(os.environ.get('PORT', str(8800 + (os.getpid() % 100))))
OUT = os.path.join(ROOT, 'preview/v69')
os.makedirs(OUT, exist_ok=True)

BUILD = open(os.path.join(ROOT, 'scripts/v69_probe.py')).read()
BUILD_JS = BUILD.split('BUILD_JS = r"""')[1].split('"""')[0]
SEED_JS = BUILD.split('SEED_JS = r"""')[1].split('"""')[0]
RUN_JS = r"""
(a) => {
  const M = DS.Match;
  if (M.running) { M.stop(); }
  M.start(Object.assign({}, window.__B));
  M.speed = 3;
  if (M.qaV69) { M.qaV69(1); }
  const r = M.qaSim();
  return r ? M.v69() : null;
}
"""

COMBOS = [
    ('4-3-3 · 점유(티키타카)', '4-3-3', 'tikitaka', '2-3-5 · DM 축 + 하프스페이스 8번 + 풀백 전진'),
    ('3-5-2 · 측면(윙백)', '3-5-2', 'wingplay', '3백 넓게 + 윙백 터치라인 + 투톱 채널'),
    ('4-4-2 · 역습(블록)', '4-4-2', 'counter', '두 줄 블록 + 투톱 짝(내려오기/뛰어들기)'),
    ('4-2-3-1 · 균형', '4-2-3-1', 'balanced', '더블 볼란치 삼각 + 10번 포켓'),
]

def mix(a, b):
    """두 경기의 posIn/posDef 평균 좌표를 합친다."""
    out = {'posIn': {'home': {}}, 'posDef': {'home': {}}}
    for bucket in ('posIn', 'posDef'):
        for k, r in b[bucket]['home'].items():
            old = a[bucket]['home'].get(k)
            if not old:
                out[bucket]['home'][k] = dict(r)
                continue
            n = old['n'] + r['n']
            out[bucket]['home'][k] = {
                'pos': r['pos'], 'base': r['base'], 'n': n,
                'x': (old['x'] * old['n'] + r['x'] * r['n']) / n,
                'y': (old['y'] * old['n'] + r['y'] * r['n']) / n
            }
    return out


srv = subprocess.Popen([sys.executable, '-m', 'http.server', str(PORT), '--bind', '127.0.0.1'], cwd=ROOT,
                       stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
time.sleep(1.2)
data = []
try:
    with sync_playwright() as pw:
        b = pw.chromium.launch(executable_path=CHROME)
        pg = b.new_page(viewport={'width': 844, 'height': 390})
        pg.goto(f'http://127.0.0.1:{PORT}/index.html?v=69&b=72', wait_until='load')
        pg.evaluate("localStorage.clear()")
        pg.goto(f'http://127.0.0.1:{PORT}/index.html?v=69&b=72', wait_until='load')
        pg.wait_for_timeout(1200)
        pg.evaluate("() => { const S=DS.game.state(); S.tut={done:true,step:0,runs:1}; DS.game.save(); DS.game.renderAll(); }")
        pg.click('#screen-home [data-act="kickoff"]')
        pg.wait_for_timeout(1700)
        for name, hf, ht, note in COMBOS:
            acc = None
            for i in range(2):
                pg.evaluate(BUILD_JS, {'hovr': 66, 'aovr': 64, 'hform': hf, 'aform': '4-4-2',
                                       'htac': ht, 'atac': 'balanced'})
                pg.evaluate(SEED_JS, 9200 + i)
                v = pg.evaluate(RUN_JS)
                if not v:
                    continue
                acc = mix(acc, v) if acc else v
            data.append({'name': name, 'note': note, 'v': acc})
        b.close()
finally:
    srv.terminate()


def pitch(ax, title, note, att, dfn):
    ax.set_xlim(-4, 104)
    ax.set_ylim(124, -4)          # 위쪽이 상대 골문 
    ax.set_xticks([])
    ax.set_yticks([])
    ax.set_facecolor('#1d6b3a')
    ax.add_patch(Rectangle((0, 0), 100, 120, fill=False, lw=1.4, ec='white'))
    ax.plot([0, 100], [60, 60], color='white', lw=1.0)
    ax.add_patch(Circle((50, 60), 9.15, fill=False, lw=1.0, ec='white'))
    # 공격 방향 골문(위 y=0), 자기 골문(아래 y=120)
    ax.add_patch(Rectangle((21.1, 0), 57.8, 18.9, fill=False, lw=1.0, ec='white'))
    ax.add_patch(Rectangle((36.6, 0), 26.8, 6.3, fill=False, lw=1.0, ec='white'))
    ax.add_patch(Rectangle((21.1, 101.1), 57.8, 18.9, fill=False, lw=1.0, ec='white'))
    ax.add_patch(Rectangle((36.6, 113.7), 26.8, 6.3, fill=False, lw=1.0, ec='white'))
    ax.plot([50, 50], [0, 2], color='white', lw=2)
    ax.plot([50, 50], [118, 120], color='white', lw=2)
    for k, r in att.items():
        ax.scatter(r['x'], r['y'], s=240, c='#7fd1ff', edgecolors='white', linewidths=1.2, zorder=3)
        ax.annotate(r['pos'], (r['x'], r['y']), color='#04231a', fontsize=6.6,
                    ha='center', va='center', zorder=4, weight='bold')
    for k, r in dfn.items():
        ax.scatter(r['x'], r['y'], s=120, c='#ff9b8a', alpha=0.85, edgecolors='white', linewidths=0.6, zorder=2)
    ax.annotate('공격 시 (파랑)', (4, 6), color='#bfe8ff', fontsize=7.5)
    ax.annotate('수비 시 (주황)', (4, 116), color='#ffc7bb', fontsize=7.5)
    ax.set_title(title + '\n' + note, color='#eafff2', fontsize=9.5, pad=6)


fig, axes = plt.subplots(1, 4, figsize=(15.2, 5.4), facecolor='#08231e')
for ax, d in zip(axes, data):
    v = d['v'] or {}
    pitch(ax, d['name'], d['note'], (v.get('posIn') or {}).get('home', {}), (v.get('posDef') or {}).get('home', {}))
fig.suptitle('《꼬마일레븐 FC》 v69 — 포메이션 인 포제션 평균 위치(실측 · 2경기 평균)', color='white', fontsize=12)
fig.text(0.5, 0.015, 'world 100×120 · 위쪽이 상대 골문 · 파랑=공 소유 시 평균, 주황=수비 시 평균',
         color='#9fd8c0', ha='center', fontsize=8.5)
fig.tight_layout(rect=[0, 0.03, 1, 0.94])
fig.savefig(os.path.join(OUT, 'v69-shape-map.png'), dpi=150, facecolor='#08231e')
print('saved', os.path.join(OUT, 'v69-shape-map.png'))
for d in data:
    v = d['v'] or {}
    gi = (v.get('posIn') or {}).get('home', {})
    print(d['name'], ' '.join('%s(%.0f,%.0f)' % (r['pos'], r['x'], r['y']) for r in
                              sorted(gi.values(), key=lambda r: -r['y'])))
