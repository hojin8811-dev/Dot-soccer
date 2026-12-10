#!/usr/bin/env python3
"""v141d 배포 — GitHub Git Data API 로 blob→tree→commit→ref (fast-forward).
   git push 가 HTTP 413 으로 막히는 환경이라 Data API 를 쓴다(v42~v141c 동일 방식).

사용:
  python3 scripts/v141d_push.py                 # 코드 + 스크립트
  FILES='index.html,sw.js' python3 scripts/v141d_push.py
  MSG='docs(v141d) …' FILES='HANDOFF.md,preview/…' python3 scripts/v141d_push.py
"""
import base64, json, os, subprocess

REPO = 'hojin8811-dev/Dot-soccer'
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BRANCH = 'main'
MSG = os.environ.get('MSG') or (
    "fix(v141d): 평면(기본) 뷰 골대 중복 제거 — 사진 골대만 남기고 골 순간에만 그물 철렁임 · "
    "터치라인 안쪽 클램프 · 마이팀 전술판 가로 전환 "
    "① 배경 stadium-pitch.png 에 이미 있는 골대 위에 v141b 가 scr() 좌표로 골대를 또 그려 두 개로 겹쳐 보였다 → 평상시 골대 드로잉 0, "
    "골 순간에만 사진 속 골대 픽셀(원본 960×540 실측)에서 그물이 철렁이는 연출(띠 변형 + 섬광 + 골문 기울기 링), 들어간 공도 사진 그물로 "
    "② 인플레이 클램프를 x 위치별 토큰 반지름으로 계산(위 4.5 · 아래 95.05)해 토큰 원이 흰 터치라인을 밟지 않음 "
    "③ 마이팀 전술판을 가로(왼쪽 우리 골문 → 오른쪽 상대 골문)로 — sqPt/sqBoardBG/sqAlignRows, 줄 맞춤을 겹침 해소보다 먼저 "
    "검증 scripts/v141d_check.py 28/28 PASS · v141b 회귀 9/9·13/13·6/6 · 7경기 1.86골 · ?v=141&b=160 · SW dot-soccer-v141d-20261210-1")

FILES = [
    'index.html', 'manifest.webmanifest', 'sw.js',
    'js/match.js', 'js/game.js',
    'scripts/v141b_check.py', 'scripts/v141d_check.py', 'scripts/v141d_shots.py',
    'scripts/v141d_probe.py', 'scripts/v141d_sizes.py', 'scripts/v141d_balance.py',
    'scripts/v141d_push.py',
]
FL = os.environ.get('FILES')
if FL:
    FILES = [x.strip() for x in FL.split(',') if x.strip()]
else:
    EXTRA = os.environ.get('EXTRA')          # 쉼표 구분 추가 파일
    if EXTRA:
        FILES += [x.strip() for x in EXTRA.split(',') if x.strip()]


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
