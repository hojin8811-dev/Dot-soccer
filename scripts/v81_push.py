#!/usr/bin/env python3
"""v80 배포 — GitHub Git Data API 로 blob→tree→commit→ref (fast-forward).

git push 가 HTTP 413 으로 막히는 환경이라 Data API 를 쓴다(v42~v79 동일 방식).

사용:
  python3 scripts/v81_push.py
  MSG='...' python3 scripts/v81_push.py
  ONLY=preview/v80 python3 scripts/v81_push.py      # 스크린샷만 추가 커밋
  FILES='index.html,sw.js' python3 scripts/v81_push.py
"""
import base64, json, os, subprocess

REPO = 'hojin8811-dev/Dot-soccer'
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BRANCH = 'main'
MSG = os.environ.get('MSG') or (
    "fix(v81): 진짜 축구 같은 수비 블록 + 페널티 아크 제거 — "
    "① 골대 쪽 반쪽짜리 원(페널티 아크) 드로잉 삭제(각도 오류로 박스 안쪽까지 침범) "
    "② defendTarget: 수비 중 공이 골문 66유닛 안으로 들어오면 목표 깊이를 lineY±band에 묶지 않고 '공보다 clamp(공깊이×0.34,5~15) 골대 쪽'으로 내려선다 "
    "(박스 앞 깊이 28에서 라인 평균 24.0→13.8유닛 · 골문 앞 수비 0→4명 · 위치가 공 뒤인 비율 28.0%→15.1%) "
    "③ v71 박스 앞 각도 차단 발동을 boxD+8→boxD+18로 넓히고 거리 램프(rampB)로 부드럽게 "
    "④ 복귀 스프린트: 수비 중 목표가 골대 쪽으로 5유닛+ 떨어져 있으면 속도 ×1.18 → 되돌아가는 프레임 스프린트 66.7%→88.8%(평균 12.8→13.6) "
    "⑤ blockOf: 수비 시 DF–MF ×0.80 · MF–FW ×0.62 압축(16.8/19.9 → 14.4/15.5) — '화면상 너무 구멍이 많다' 대응 "
    "· 62v62 14경기 A/B 1.21골·8.7슈팅 → 1.43골·9.3슈팅 · v75 수비 질서(GK 뒤 0)·90분 완주 유지 "
    "· v81_check 20/20 + v80 회귀 86/86 (?v=81&b=84)")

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
        'js/match.js',
        'HANDOFF.md', 'README.md',
        'scripts/v81_check.py', 'scripts/v81_shot.py', 'scripts/v81_push.py', 'scripts/v81_measure.py',
    ]
    SHOT_DIR = os.path.join(ROOT, 'preview', 'v81')
    if os.path.isdir(SHOT_DIR):
        SHOTS = [f for f in sorted(os.listdir(SHOT_DIR)) if f.endswith('.png')]
        FILES += ['preview/v81/' + f for f in SHOTS]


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
