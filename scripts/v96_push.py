#!/usr/bin/env python3
"""v96 배포 — GitHub Git Data API 로 blob→tree→commit→ref (fast-forward).

git push 가 HTTP 413 으로 막히는 환경이라 Data API 를 쓴다(v42~v96 동일 방식).

사용:
  python3 scripts/v96_push.py                 # 코드 + 하네스 + 캡처
  ONLY=preview/v96 python3 scripts/v96_push.py
  FILES='index.html,sw.js' python3 scripts/v96_push.py
"""
import base64, json, os, subprocess

REPO = 'hojin8811-dev/Dot-soccer'
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BRANCH = 'main'
MSG = os.environ.get('MSG') or (
    "feat(v96): 원형 토큰 중계 연출 — 방향 마커 · 공중볼 고도 · 패스 줄기 · 리시브 링 · 킥 아크 · 광각 카메라 "
    "① 방향 마커: 링 바깥 노치형 화살촉(이동=진행 방향 · 정지=공 · 캐리어=상대 골문), 22명, 화면 3px 남짓 흰 화살촉+어두운 테두리 — v96DirInfo/drawV96Dir "
    "② 공중볼 입체감: 공 확대 상한 0.52→0.62(z=12에서 1.35배) · 그림자 퍼짐 1.86배·알파 0.13 · 높이 hiK≥0.16일 때만 바닥 점선 타원+그림자→공 고도 점선(v96AirCue) "
    "③ 패스 궤적 줄기: 공이 지나온 실제 경로를 따라 옅은 빛줄기+흰 점선 코어(휨·로빙 포함, 최대 160점, 0.5초 잔광) — v96FlightStart/Push/drawV96PassTrail, v96에서는 직선 예고선(passLine)을 그리지 않는다 "
    "④ 리시브 타겟 링: 받는 동료 발밑(공중 크로스는 낙하 지점)에 도는 점선+안쪽 실선 이중 링 — v96RecvStart/drawV96RecvRing "
    "⑤ 킥 반달 아크: 킥 순간 출발점에서 차는 방향으로 스치는 테이퍼드 반달 호(9조각+선두 섬광, 0.26초/슛 0.30초) — v96ArcStart/drawV96Arcs "
    "⑥ 중계 카메라 11.5% 광각: 기본 2.60→2.30(V96_CAM_K=0.885, 찬스·골·PK·슛·마무리·프리킥·세트피스 동일 계수) · 토큰 0.30→0.315·글자 0.46→0.48로 화면상 얼굴 17~19px 유지 "
    "⑦ v95b 보존: 원형 토큰(V95.body=false)·임팩트·잔디 뜯김·쉐이크·골망 출렁임·동료 3명 세리머니 그대로 · AD_ON=false · IAP_PUBLIC=false "
    "⑧ scripts/v96_check.py 신규 115/115 PASS(ver 40 · dir 13 · air 10 · pass 18 · cam 10 · layout 10 · feel 6 · perf 5 · regress 3) — 마커 22개·링 바깥 2.5~2.7px·끄면 픽셀 21~25개 변화 · z=12 공 1.35배 · 줄기 33점 · 시야 1.13배(278.6/246.5)·3줄 한 화면 · 60.1fps · 90분 완주 __DS_ERRS 0 "
    "⑨ 회귀: v95_check(v95b 기준 shim) · v94c 170/170 · v94b 58/58 · v94 147/147 · preview/v96 · ?v=96&b=102")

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
        'scripts/v96_check.py', 'scripts/v96_push.py',
        'scripts/v95_check.py', 'scripts/v94c_check.py', 'scripts/v94b_check.py', 'scripts/v94_check.py',
    ]
    d = 'preview/v96'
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
