#!/usr/bin/env python3
"""v76 배포 — GitHub Git Data API 로 blob→tree→commit→ref (fast-forward).

git clone/push 가 HTTP 413 으로 막히는 환경이라 Data API 를 쓴다(v42~v68 동일 방식).

사용:
  python3 scripts/v76_push.py
  MSG='...' python3 scripts/v76_push.py
  ONLY=preview/v68 python3 scripts/v76_push.py           # 스크린샷만 추가 커밋할 때
  FILES='index.html,sw.js' python3 scripts/v76_push.py   # 특정 파일만
"""
import base64, json, os, subprocess

REPO = 'hojin8811-dev/Dot-soccer'
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BRANCH = 'main'
MSG = os.environ.get('MSG') or ("feat(v76): 코믹 타이틀 접속 화면 — 16:9 시안을 2.16:1로 다듬은 title-splash.webp(1600×739·217KB)를 object-fit:cover로 꽉 채우고, 그림 속 금색 '게임 시작' 리본 자리에 투명 버튼만 정렬(오차 0.0px) · 누르면 0.5초 페이드 → v68 로비 + 로비 BGM · 세이브 보존 · ?notitle=1/__DS_SKIP_TITLE · v76_check title 43/43 · ver 7/7 · ui 9/9 · ball 7/7 · def 13/13 · regress 8/8 (?v=76&b=79)")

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
        'js/game.js', 'css/style.css',
        'assets/lobby/title-splash.webp',
        'HANDOFF.md', 'README.md',
        'scripts/v76_check.py', 'scripts/v76_push.py',
    ]
    SHOT_DIR = os.path.join(ROOT, 'preview', 'v76')
    if os.path.isdir(SHOT_DIR):
        SHOTS = [f for f in sorted(os.listdir(SHOT_DIR)) if f.endswith('.png') and f.startswith('v76')]
        FILES += ['preview/v76/' + f for f in SHOTS]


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
