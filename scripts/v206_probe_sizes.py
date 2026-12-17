#!/usr/bin/env python3
"""여러 뷰포트에서 벤치 카드 겹침을 한 번에 본다(프로브가 쓴 JSON 파일을 읽는다)."""
import os, subprocess, json, sys

SIZES = [(640, 300), (683, 318), (736, 340), (780, 360), (800, 370), (844, 390), (900, 420)]
OUT = '/workspace/downloads/v206-probe'
for w, h in SIZES:
    tag = f'ko-{w}x{h}'
    env = dict(os.environ, W=str(w), H=str(h), TAG=tag, DPR='3', PORT=str(9806 + w % 7))
    r = subprocess.run([sys.executable, 'scripts/v206_probe_bench.py'], capture_output=True, text=True, env=env, timeout=240)
    p = f'{OUT}/{tag}-bench.json'
    if not os.path.exists(p):
        print(w, h, 'FAIL', r.stdout[-300:], r.stderr[-300:])
        continue
    d = json.load(open(p))
    print(f'--- {w}x{h} cards={len(d)}')
    for c in d[:2]:
        print('   ', c['name'], 'card', c['card']['w'], c['card']['h'], 'ph', c['ph']['w'], c['ph']['h'],
              'bar y/b', c['bar']['y'], c['bar']['b'], 'name y/b', c['pn']['y'], c['pn']['b'],
              'ovNameBar', c['ovNameBar'], 'ovNameCv', c['ovNameCv'], 'pn', c['pnText'])
