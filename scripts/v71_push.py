#!/usr/bin/env python3
"""v71 배포 — GitHub Git Data API 로 blob→tree→commit→ref (fast-forward).

git clone/push 가 HTTP 413 으로 막히는 환경이라 Data API 를 쓴다(v42~v68 동일 방식).

사용:
  python3 scripts/v68_push.py
  MSG='...' python3 scripts/v68_push.py
  ONLY=preview/v68 python3 scripts/v68_push.py           # 스크린샷만 추가 커밋할 때
  FILES='index.html,sw.js' python3 scripts/v68_push.py   # 특정 파일만
"""
import base64, json, os, subprocess

REPO = 'hojin8811-dev/Dot-soccer'
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BRANCH = 'main'
MSG = os.environ.get('MSG') or ('feat(v71): 퇴장 10v11 현실화 + PL 강팀급 포메이션·전술 움직임 — 수적 열세 컴팩트(체력·압박·패스 옵션·박스 인원) · '
                                '수적 우위 프리맨 · 4-3-3 2-3-5 / 4-2-3-1 더블 볼란치+10번 포켓 / 3-5-2 윙백 폭+투톱 채널 / 4-4-2 투톱 짝 · '
                                '티키타카 삼각·역습 5초 스프린트·측면 2대1 · 볼-사이드 슬라이딩 (?v=69&b=72)')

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
        'scripts/v71_check.py', 'scripts/v71_balance.py', 'scripts/v71_shot.py', 'scripts/v71_push.py',
    ]
    SHOT_DIR = os.path.join(ROOT, 'preview', 'v71')
    if os.path.isdir(SHOT_DIR):
        SHOTS = [f for f in sorted(os.listdir(SHOT_DIR)) if f.endswith('.png') and f.startswith('v71')]
        FILES += ['preview/v71/' + f for f in SHOTS]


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
