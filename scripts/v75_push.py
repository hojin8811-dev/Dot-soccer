#!/usr/bin/env python3
"""v75 배포 — GitHub Git Data API 로 blob→tree→commit→ref (fast-forward).

git clone/push 가 HTTP 413 으로 막히는 환경이라 Data API 를 쓴다(v42~v68 동일 방식).

사용:
  python3 scripts/v75_push.py
  MSG='...' python3 scripts/v75_push.py
  ONLY=preview/v68 python3 scripts/v75_push.py           # 스크린샷만 추가 커밋할 때
  FILES='index.html,sw.js' python3 scripts/v75_push.py   # 특정 파일만
"""
import base64, json, os, subprocess

REPO = 'hojin8811-dev/Dot-soccer'
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BRANCH = 'main'
MSG = os.environ.get('MSG') or ('fix(v75): 수비수가 골키퍼 등 뒤에서 수비하던 위치 역전 핫픽스 — 박스 수비 라인 CB 9.8~11.0 · 그 외 DF 11.5~12.5(v71 4.8/7.4), '
                                'GK 전진 기본 4.6 · 공 근접 최대 8.2(v71 6~12.4), 인플레이 안전장치(DF 목표 ≥ GK+2.0 · separate 뒤 물리 보정 1.2) — '
                                '박스 A/B 목표뒤 11.4%→0%, 12경기 누적 수비수가 GK 뒤 0.010%(GK 나온 장면 0.000%), 62v62 1.79골 · 카운터 52.1% (?v=75&b=78)')

ONLY = os.environ.get('ONLY')
EXPLICIT = os.environ.get('FILES')
if EXPLICIT:
    FILES = [x.strip() for x in EXPLICIT.split(',') if x.strip()]
elif ONLY:
    FILES = []
    SHOT_DIR = os.path.join(ROOT, ONLY)
    SHOTS = [f for f in sorted(os.listdir(SHOT_DIR)) if f.endswith('.png') and not f.startswith('_')]
    FILES += [ONLY + '/' + f for f in SHOTS]
else:
    FILES = [
        'index.html', 'manifest.webmanifest', 'sw.js',
        'js/match.js', 'js/data.js', 'js/game.js', 'css/style.css',
        'HANDOFF.md', 'README.md',
        'scripts/v75_check.py', 'scripts/v75_probe.py', 'scripts/v75_ab.py', 'scripts/v75_box.py',
        'scripts/v75_bal_ab.py', 'scripts/v75_shot.py', 'scripts/v75_push.py',
    ]
    SHOT_DIR = os.path.join(ROOT, 'preview', 'v75')
    if os.path.isdir(SHOT_DIR):
        SHOTS = [f for f in sorted(os.listdir(SHOT_DIR)) if f.endswith('.png') and f.startswith('v75')]
        FILES += ['preview/v75/' + f for f in SHOTS]


def gh(args, payload=None):
    cmd = ['gh', 'api'] + args
    if payload is not None:
        p = subprocess.run(cmd + ['--input', '-'], input=json.dumps(payload),
                           capture_output=True, text=True)
    else:
        p = subprocess.run(cmd, capture_output=True, text=True)
    if p.returncode != 0:
        raise SystemExit('gh api failed: ' + p.stderr[:800])
    out = p.stdout.strip()
    return json.loads(out) if out else {}


def main():
    ref = gh(['repos/%s/git/ref/heads/%s' % (REPO, BRANCH)])
    head = ref['object']['sha']
    print('head', head)
    tree = []
    for rel in FILES:
        path = os.path.join(ROOT, rel)
        if not os.path.exists(path):
            raise SystemExit('missing ' + rel)
        with open(path, 'rb') as f:
            data = f.read()
        b = gh(['repos/%s/git/blobs' % REPO, '-X', 'POST'], {
            'content': base64.b64encode(data).decode('ascii'),
            'encoding': 'base64',
        })
        tree.append({'path': rel, 'mode': '100644', 'type': 'blob', 'sha': b['sha']})
        print(' blob', rel, len(data), b['sha'][:8])
    nt = gh(['repos/%s/git/trees' % REPO, '-X', 'POST'], {'base_tree': head, 'tree': tree})
    print('tree', nt['sha'])
    commit = gh(['repos/%s/git/commits' % REPO, '-X', 'POST'], {
        'message': MSG, 'tree': nt['sha'], 'parents': [head],
    })
    print('commit', commit['sha'])
    upd = gh(['repos/%s/git/refs/heads/%s' % (REPO, BRANCH), '-X', 'PATCH'],
             {'sha': commit['sha'], 'force': False})
    print('ref', upd['object']['sha'])


main()
