#!/usr/bin/env python3
"""v95b 배포 — GitHub Git Data API 로 blob→tree→commit→ref (fast-forward).

git push 가 HTTP 413 으로 막히는 환경이라 Data API 를 쓴다(v42~v95b 동일 방식).

사용:
  python3 scripts/v95b_push.py                 # 코드 + 하네스 + 캡처
  ONLY=preview/v95b python3 scripts/v95b_push.py
  FILES='index.html,sw.js' python3 scripts/v95b_push.py
"""
import base64, json, os, subprocess

REPO = 'hojin8811-dev/Dot-soccer'
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BRANCH = 'main'
MSG = os.environ.get('MSG') or (
    "fix(v95b): 몸·팔·다리 렌더 제거 — 원형 토큰 복귀 · 타격감·골 세리머니 유지 "
    "\"몸 팔 다리는 지우자.. 저게 너는 더 좋아보이이냐?ㅋㅋ\" "
    "① 몸 OFF: js/match.js V95.body=false + v95BodyOn() — v95가 머리 토큰 아래 붙인 유니폼 몸통·어깨·반바지·양팔·양다리를 그리지 않고 기존 원형 토큰(얼굴+팀 컬러 링)으로 복귀(머리 중심=지면−0.96r). 그림자 폭 1.16r→1.02r · 질주 잔상 · 말풍선 앵커 · QA 그림 높이도 토큰 기준으로 함께 복귀 "
    "② 코드 보존: v95Body/v95Leg/v95Arm·포즈 표·V95.bodyK/hipK/strideK/liftK 그대로 — V95.body=true 또는 DS.Match.qaV95Body(1) 한 줄로 되살림 "
    "③ 유지: impact 충격 링·십자 섬광(슛·선방·골대·골망·태클) · 잔디 뜯김 자국 · 드리블·다이빙 먼지 · 카메라 쉐이크 · 골망 출렁임 · 스프린트 속도선(토큰 높이 보정) "
    "④ 유지: 골 세리머니(득점자 환호 + 동료 3명 실제 합류 4.4유닛 · 별/파동/색종이/관중 플래시 · goalT 2.2초 · 카메라 득점자 추적 · 전면 골 컷인은 계속 생략) "
    "⑤ scripts/v95_check.py v95b 기준 개정(ver 30 · body 9 · motion 7 · feel 11 · layout 10 · regress 3 PASS — 몸통 0·그림 높이 18.5~20.3px·qaV95Body(1) 22명 복귀·픽셀 변화 27,125·골망 3.97월드·동료 3명 합류·90분 완주 __DS_ERRS 0) · v94c 170/170 · v94b 58/58 · v94 147/147 회귀 PASS(레거시 shim에 v95b 문자열 추가) · preview/v95b · ?v=95&b=101")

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
        'scripts/v95_check.py', 'scripts/v95b_push.py',
        'scripts/v94c_check.py', 'scripts/v94b_check.py', 'scripts/v94_check.py',
    ]
    d = 'preview/v95b'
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
