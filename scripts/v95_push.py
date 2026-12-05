#!/usr/bin/env python3
"""v95 배포 — GitHub Git Data API 로 blob→tree→commit→ref (fast-forward).

git push 가 HTTP 413 으로 막히는 환경이라 Data API 를 쓴다(v42~v95 동일 방식).

사용:
  python3 scripts/v95_push.py                 # 코드 + 하네스 + 캡처
  ONLY=preview/v95 python3 scripts/v95_push.py
  FILES='index.html,sw.js' python3 scripts/v95_push.py
"""
import base64, json, os, subprocess

REPO = 'hojin8811-dev/Dot-soccer'
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BRANCH = 'main'
MSG = os.environ.get('MSG') or (
    "feat(v95): 상용급 캐릭터 모션 · 타격감 · 골 세리머니 "
    "① 몸통: 원형 얼굴 토큰 아래 유니폼 몸통·어깨·반바지·양팔·양다리(허벅지/양말/부츠) — V95 표 + v95Body/v95Leg/v95Arm, 지면까지 0.96r+1.90r(그림 높이 37~42px), GK 골드 유니폼 "
    "② 달리기: p.phase 좌우 발 교대 스텝(보폭 0.55r·들어올림 0.45r) + 반대로 흔드는 팔 + 스프린트 속도선·잔상 + 서 있을 때 숨쉬기 "
    "③ 포즈: kick/pass(찬 발 앞으로) · tackle(몸 눕혀 발 뻗기) · dive(GK 몸통 옆으로 1.4rad·두 팔 뻗기) · header/jump/acro · celebrate(두 팔 번쩍) "
    "④ 손맛: impact 파티클(충격 링·십자 섬광) — 슛·선방·태클·골대·골망 / 잔디 뜯김 자국(슛·슬라이딩) / 드리블 풋터치 먼지 / 다이빙 먼지 / 쉐이크(슛 1.4~1.9·선방 2.4·태클 0.8~1.2) "
    "⑤ 세리머니: 득점한 자리에서 환호 + 가까운 동료 3명이 실제로 달려와 4.4유닛 간격으로 둘러섬(separate 중지) + 0.5초마다 별·파동·색종이·관중 플래시 + goalT 2.2초 + 카메라 득점자 추적. 전면 골 컷인은 세리머니를 가려서 제거(GOAL!! 팝업·폐죽·비네트가 타격감 담당) "
    "⑥ 말풍선 앵커 3.40r(머리 꼭대기) · 성능 60fps(×1 60.1 · ×3 60.2 · 파티클 106~130/300) "
    "⑦ scripts/v95_check.py ver body motion feel layout regress PASS(몸통 22명·높이 37~42px·위상 변화·픽셀 변화 44,020·골망 변형 5.07월드·동료 3명 합류·90분 완주 __DS_ERRS 0) · v94c/v94b/v94 회귀 PASS(레거시 검사에 버전 호환 shim) · preview/v95 · ?v=95&b=100")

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
        'scripts/v95_check.py', 'scripts/v95_push.py', 'scripts/v95_cap.py', 'scripts/v95_pose_dev.py',
        'scripts/v94c_check.py', 'scripts/v94b_check.py', 'scripts/v94_check.py',
    ]
    d = 'preview/v95'
    SHOT_DIR = os.path.join(ROOT, d)
    if os.path.isdir(SHOT_DIR):
        FILES += [d + '/' + f for f in sorted(os.listdir(SHOT_DIR)) if f.endswith('.png') and not f.startswith('_')]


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
