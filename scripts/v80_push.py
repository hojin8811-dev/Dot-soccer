#!/usr/bin/env python3
"""v80 배포 — GitHub Git Data API 로 blob→tree→commit→ref (fast-forward).

git push 가 HTTP 413 으로 막히는 환경이라 Data API 를 쓴다(v42~v79 동일 방식).

사용:
  python3 scripts/v80_push.py
  MSG='...' python3 scripts/v80_push.py
  ONLY=preview/v80 python3 scripts/v80_push.py      # 스크린샷만 추가 커밋
  FILES='index.html,sw.js' python3 scripts/v80_push.py
"""
import base64, json, os, subprocess

REPO = 'hojin8811-dev/Dot-soccer'
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BRANCH = 'main'
MSG = os.environ.get('MSG') or (
    "feat(v80): S매치 S4 전술 시험전 · 4번째 챌린지 구단 · 베테랑 3대 시스템 — "
    "① S매치에 S4 '전술 시험전'(내 포메이션을 카운터하는 창작 구단 카운터 FC·별 5개·승리 시 이용권 1장 환급+명성 +2+팬 60) "
    "② 테마 챌린지 4번째 구단 '불꽃 아카데미'(3-4-2-1 게겐프레싱·18명·전력 77, 실제 구단 코드) → S1~S4·테마 4팀·라이벌 4팀이 2×2로 꽉 참 "
    "③ 베테랑 플레잉 코치(1군 등록만으로 슬럼프 방어 +3~4·유망주 EXP +15~25%·사기 안정) "
    "④ 노련미 각성(30세+ 주력·체력·피지컬은 확실히 하락, 패스·시야·자리선정은 유지·상승 + 후반 60분 '노련한 경기 조율') "
    "⑤ 고별전 스페셜 경기 + 은퇴 전직 3종(전담 코치·수석 스카우터·아카데미 감독) + 구단 스태프 누적 효과 영구 표시 "
    "⑥ 클럽 3서브탭·S매치 2열 그리드 stretch 재구성(같은 줄 카드 높이 일치, 빈 공간 0) "
    "· v80_check 96/96 + v79 회귀 56/56 (?v=80&b=83)")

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
        'js/game.js', 'js/data.js', 'js/match.js', 'js/pvp.js', 'css/style.css',
        'HANDOFF.md', 'README.md',
        'scripts/v80_check.py', 'scripts/v80_push.py', 'scripts/v80_make_preset.py',
    ]
    SHOT_DIR = os.path.join(ROOT, 'preview', 'v80')
    if os.path.isdir(SHOT_DIR):
        SHOTS = [f for f in sorted(os.listdir(SHOT_DIR)) if f.endswith('.png')]
        FILES += ['preview/v80/' + f for f in SHOTS]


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
