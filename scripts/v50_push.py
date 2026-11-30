#!/usr/bin/env python3
"""v50 배포 — GitHub Git Data API 로 blob→tree→commit→ref (fast-forward).

git clone/push 가 HTTP 413 으로 막히는 환경이라 Data API 를 쓴다(v42~v47 과 동일 방식).

사용:
  python3 scripts/v50_push.py
  MSG='...' python3 scripts/v50_push.py
"""
import base64, json, os, subprocess

REPO = 'hojin8811-dev/Dot-soccer'
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BRANCH = 'main'
MSG = os.environ.get('MSG') or 'feat(v50): 공 움직임(물리·드리블·쿠션트래핑·스핀) 대수술 — 자석 트래핑·순간이동 제거 · 패스/슛 궤적 곡선 · 공 회전 렌더 · 그림자 원근감 (?v=50&b=52)'

FILES = [
    'index.html', 'manifest.webmanifest', 'sw.js',
    'js/match.js',
    'HANDOFF.md', 'README.md',
    'scripts/v50_check.py', 'scripts/v50_sim.py', 'scripts/v50_push.py',
    'scripts/make_v50_check.py',
]
SHOT_DIR = os.path.join(ROOT, 'preview', 'v50')
SHOTS = [f for f in sorted(os.listdir(SHOT_DIR)) if f.endswith('.png') and not f.startswith('_')]
FILES += ['preview/v50/' + f for f in SHOTS]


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
