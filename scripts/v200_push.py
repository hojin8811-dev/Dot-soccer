#!/usr/bin/env python3
"""v200 배포 — GitHub Git Data API 로 blob→tree→commit→ref.
origin/main 최신(cfa437fe · v199 docs) 위에 v200 변경 파일만 얹는다.

  python3 scripts/v200_push.py
"""
import base64, json, os, subprocess

REPO = 'hojin8811-dev/Dot-soccer'
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BRANCH = 'main'
CACHE = os.path.join(ROOT, 'blobs_v200.json')


def default_msg():
    return (
        "feat(v200): 중원 돌파(라인 브레이크 스루패스) · 중거리 슛 억제(박스·컷백 가중) · SUPER SAVE 컷인 모순 수정 · 컷인 0.70초\n\n"
        "① 중원 돌파 — V200.on(끄면 v199 그대로). 중원 전진 패스 가중·라인에 선 최전방에게 라인 뒤 스루패스(lineBallK)·2선 AM/CM 28m 침투 런·\n"
        "   조기 박스 침투(stageFinalAt 0.58 · boxRushProg 0.42 · boxProgK 0.9) · 박스 앞 슛 하한(floor28 1.2).\n"
        "② 중거리 슛 과다 억제 — 아크 중거리(arcShotK 0.6 · arcCutK 0.5), 19m 밖 xG 0.6(farXgK), 30m+ 슛 farShotK 1.0·26~30m midShotK 1.5,\n"
        "   박스 안 boxShotK 2.1 · 박스 앞 edgeShotK 2.0 · 컷백 cutBoostK 1.4 · 크로스 crossBoostK 1.5. xgK 1.3.\n"
        "③ SUPER SAVE 컷인 모순 수정 — 쳐내기(parry) 라이브 리바운드·세트피스 후속 세컨볼(v200SaveHold)에서는 컷인을 띄우지 않고,\n"
        "   클린 세이브 또는 코너/골킥 아웃 확인 뒤(v200SaveCutin)에만 표시. 골 순간 기존 웹툰 컷인은 자동 해제.\n"
        "④ 컷인 표시 시간 0.70초 — playCutin/legendCutin/subCutin cutinHold 0.70(구 1.7/1.05/1.25) · webtoonCutin 700ms(구 1000ms).\n"
        "   SUPER SAVE 컷인 표시 중에는 wcutPause로 시뮬·경기 시계(M.clock) 정지.\n\n"
        "검증 scripts/v200_check.py: A~D 25 PASS / 0 FAIL(844×390 실클릭 · 실경기 완주 1:0 슈팅 11:6 · 콘솔 0 · 404 0).\n"
        "같은 시드 30경기 A/B(scripts/v200_sim.py): 팀당 슛 6.42→6.50 · 박스 슛 1.27→1.37 · 득점 2.63→2.90 · xgK 1.3.\n"
    )


MSG = os.environ.get('MSG') or default_msg()

FILES = [
    'index.html',
    'sw.js',
    'manifest.webmanifest',
    'js/match.js',
    'HANDOFF.md',
    'scripts/v200_sim.py',
    'scripts/v200_probe.py',
    'scripts/v200_check.py',
    'scripts/v200_push.py',
]


def gh(args, payload=None):
    cmd = ['gh', 'api'] + args
    if payload is not None:
        p = subprocess.run(cmd + ['--input', '-'], input=json.dumps(payload), capture_output=True, text=True)
    else:
        p = subprocess.run(cmd, capture_output=True, text=True)
    if p.returncode != 0:
        raise SystemExit('gh api failed: ' + p.stderr[:800])
    out = p.stdout.strip()
    return json.loads(out) if out else {}


def main():
    cache = json.load(open(CACHE)) if os.path.exists(CACHE) else {}
    head = gh(['repos/%s/git/ref/heads/%s' % (REPO, BRANCH)])['object']['sha']
    print('head', head, 'files', len(FILES), 'cached', len(cache), flush=True)
    want = os.environ.get('BASE_SHA', 'cfa437fe')
    if want and not head.startswith(want):
        raise SystemExit('원격 main 이 %s 가 아니다(현재 %s)' % (want, head))
    todo = [f for f in FILES if f not in cache]
    for rel in todo:
        path = os.path.join(ROOT, rel)
        if not os.path.exists(path):
            raise SystemExit('missing ' + rel)
        data = open(path, 'rb').read()
        b = gh(['repos/%s/git/blobs' % REPO, '-X', 'POST'],
               {'content': base64.b64encode(data).decode('ascii'), 'encoding': 'base64'})
        cache[rel] = b['sha']
        json.dump(cache, open(CACHE, 'w'))
        print(' blob', rel, len(data), b['sha'][:8], flush=True)
    tree = [{'path': rel, 'mode': '100644', 'type': 'blob', 'sha': cache[rel]} for rel in FILES]
    nt = gh(['repos/%s/git/trees' % REPO, '-X', 'POST'], {'base_tree': head, 'tree': tree})
    print('tree', nt['sha'], flush=True)
    commit = gh(['repos/%s/git/commits' % REPO, '-X', 'POST'],
                {'message': MSG, 'tree': nt['sha'], 'parents': [head]})
    print('commit', commit['sha'], flush=True)
    upd = gh(['repos/%s/git/refs/heads/%s' % (REPO, BRANCH), '-X', 'PATCH'],
             {'sha': commit['sha'], 'force': False})
    print('ref', upd['object']['sha'], flush=True)


main()
