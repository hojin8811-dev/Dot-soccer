#!/usr/bin/env python3
"""v78 배포 — GitHub Git Data API 로 blob→tree→commit→ref (fast-forward).

git push 가 HTTP 413 으로 막히는 환경이라 Data API 를 쓴다(v42~v78 동일 방식).

사용:
  python3 scripts/v78_push.py
  MSG='...' python3 scripts/v78_push.py
  ONLY=preview/v78 python3 scripts/v78_push.py      # 스크린샷만 추가 커밋
  FILES='index.html,sw.js' python3 scripts/v78_push.py
"""
import base64, json, os, subprocess

REPO = 'hojin8811-dev/Dot-soccer'
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BRANCH = 'main'
MSG = os.environ.get('MSG') or (
    "feat(v78): 프로 서사 3대 시스템 — ① 선수 기복(폼) 드라마: 최근 평점·연승패·출전 기회로 "
    "절정/상승/안정/슬럼프/부활 각성 6상태가 오르내리고 경기 판정(패스 오차 ÷k · 슛 acc/xG ×k · 태클 ×k, 0.93~1.09)에 "
    "걸린다(실측 절정 1.055 · 슬럼프 0.930) · 결과서 폼 드라마·상세창 밴드·로스터 칩·클럽 폼 카드·슬럼프 라커룸 이벤트 "
    "② 유소년 1군 계약/방출 + 가상 국가대표 차출 + 가상 해외 빅클럽 오퍼를 2.5등신 일러스트 모달로(assets/story 4종, "
    "100% 창작 구단·인물 · 부상 결장 없음) ③ 명예의 전당 올스타 11 친선 경기(우리 레전드 + 가상 역대 올스타, "
    "시즌 첫 승리 자금·명성·팬·기념 배지) · 결과서 NaN 표시 버그 수정 · v78_check 122/122 + balance 4/4 + v77 회귀 66/66 "
    "(?v=78&b=81)")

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
        'js/game.js', 'js/data.js', 'js/match.js', 'css/style.css',
        'assets/story/story-callup.webp', 'assets/story/story-release.webp',
        'assets/story/story-national.webp', 'assets/story/story-offer.webp',
        'HANDOFF.md', 'README.md',
        'scripts/v78_check.py', 'scripts/v78_push.py',
    ]
    SHOT_DIR = os.path.join(ROOT, 'preview', 'v78')
    if os.path.isdir(SHOT_DIR):
        SHOTS = [f for f in sorted(os.listdir(SHOT_DIR)) if f.endswith('.png') and f.startswith('v78')]
        FILES += ['preview/v78/' + f for f in SHOTS]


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
