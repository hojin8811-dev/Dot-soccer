#!/usr/bin/env python3
"""v79 배포 — GitHub Git Data API 로 blob→tree→commit→ref (fast-forward).

git push 가 HTTP 413 으로 막히는 환경이라 Data API 를 쓴다(v42~v79 동일 방식).

사용:
  python3 scripts/v79_push.py
  MSG='...' python3 scripts/v79_push.py
  ONLY=preview/v79 python3 scripts/v79_push.py      # 스크린샷만 추가 커밋
  FILES='index.html,sw.js' python3 scripts/v79_push.py
"""
import base64, json, os, subprocess

REPO = 'hojin8811-dev/Dot-soccer'
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BRANCH = 'main'
MSG = os.environ.get('MSG') or (
    "feat(v79): FA컵 시즌 통합 일정 — ① 리그 6·12·18·24·30R 게이트가 열리면 홈 '다음 경기' 히어로·기본 킥오프가 "
    "자동으로 FA컵(🏆 FA컵 32강 vs OO·홈/원정·상성)으로 바뀌고, 컵은 리그 라운드를 쓰지 않고 끝나면 다음 리그로 복귀 "
    "② 리그 라운드 사이로 FA컵이 섞인 시즌 통합 일정표(치른 컵 승/패·PK·남은 게이트 D-n) "
    "③ 대표팀 차출 활약 리포트 + 세부 능력치 +1~2 실제 성장(p.subB)·OVR 재계산(결정력 +1 · 폼 +14) "
    "④ 구단 로고 5터치 관리자 모드 + 실제 엔진 90분 경기 스킵(리그·FA컵·올스타, 결과서·승점·주급 동일) "
    "⑤ 포메이션 42종 전수조사 — 토큰 겹침 0(LWB/RWB x=50 버그 수정·좌표 재설계)·이름/태그/설명 슬롯 일치(4-2-3-1W 윙백·양윙) "
    "⑥ 자리 적성 8 = 페널티 0(가이드 일치, 경고는 apt≤7) ⑦ 2열 그리드 빈 공간 제거(타워 2열·선수단 2열·이적시장 전체 폭 + 자동 span2) "
    "· v79_check 72/72 + v78 story 31/31 (?v=79&b=82)")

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
        'HANDOFF.md', 'README.md',
        'scripts/v79_check.py', 'scripts/v79_push.py',
    ]
    SHOT_DIR = os.path.join(ROOT, 'preview', 'v79')
    if os.path.isdir(SHOT_DIR):
        SHOTS = [f for f in sorted(os.listdir(SHOT_DIR)) if f.endswith('.png') and f.startswith('v79')]
        FILES += ['preview/v79/' + f for f in SHOTS]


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
