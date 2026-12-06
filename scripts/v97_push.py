#!/usr/bin/env python3
"""v97 배포 — GitHub Git Data API 로 blob→tree→commit→ref (fast-forward).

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
    "feat(v97): 경기장 비율 1.54:1 확장 — WORLD_H 120 → 154(105m × 68m) · 120월드 기준 y 상한 27곳/설비/판단 거리 정합 · 다크 글자 묻힘 전수 수정 "
    "① 구장: WORLD_H 154 · PITCH_K 1.283 — 박스 24.26(16.5m) · 6야드 8.09 · 스팟 16.13 · 센터서클 원형(rx=ry=13.46=9.15m) · 중원 폭 52.75, 포메이션 baseY(y×154/100)·킥오프 라인(MID_Y)·골킥/수비 깊이/블록 상한/박스 슬롯을 같은 배율로 정합 "
    "② y 상한 하드코딩(clamp …,4,116 등 27곳)이 긴 구장 위 25%를 패스 불가로 만들어 득점이 반토막(24경기 0.67골) → WORLD_H 기준으로 교체, 1.46골 회복 "
    "③ 골문 앞 판단 거리는 distOld(dist/PITCH_K)로 환산해 기존 문턱값 유지 · xG/정확도 거리·슛 범위·드리블 전진 폭 정합 · PACE = PITCH_K(발놀림 같은 비율) "
    "④ 중계 카메라 10% 광각(2.30 → 2.07) — 긴 구장에서 3줄 대형·중원 간격이 화면에 읽히게 "
    "⑤ 다크 대비: 마이팀 포메이션 변형 활성 카드(.var.w/.d가 .fchip.on 배경을 이겨 1.4:1) 선택 상태 재선언 · 비서실 .sr-name 1.15:1/.sr-role/.sr-tag/.sec-h4/.sr-acts 흰 버튼을 다크 에메랄드로 재도색 · 빨간 CTA 2.91·MF 뱃지 4.08·동 등급 3.34·축 칩 3.29·적성 경고 2.17 교정 "
    "⑥ scripts/v97_check.py(ver · pitch 27/27 · contrast 0건 · back 24경기 1.46골 12.9슈팅 xG 1.73 자기진영 백패스 0) · scripts/v97_contrast.py · v96d_check 재정합(solo/open/end 44/44) · ?v=97&b=106")

FILES = [
    'index.html', 'manifest.webmanifest', 'sw.js', 'css/style.css',
    'js/match.js',
    'HANDOFF.md', 'README.md',
    'scripts/v97_check.py', 'scripts/v97_contrast.py', 'scripts/v97_push.py',
    'scripts/v96d_check.py',
]
d = 'preview/v97'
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
