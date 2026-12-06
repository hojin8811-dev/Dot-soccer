#!/usr/bin/env python3
"""v97b 배포 — GitHub Git Data API 로 blob→tree→commit→ref (fast-forward).

git push 가 HTTP 413 으로 막히는 환경이라 Data API 를 쓴다(v42~v97 동일 방식).

사용:
  python3 scripts/v97b_push.py
"""
import base64, json, os, subprocess

REPO = 'hojin8811-dev/Dot-soccer'
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BRANCH = 'main'
MSG = os.environ.get('MSG') or (
    "feat(v97b): 실플레이 불편점 3건 폴리싱 — 이름표·하프타임 다크·지시 줄 "
    "① 공 소유자 이름표가 공에 가려 '조찬영'이 'ㅈ[⚽]영'으로 읽히던 문제: 이름표 그리기를 공을 다 그린 뒤로 미루고(carrierPlate), 공 아래 끝 + 1.2×uiK 만큼 내려 그림 · 판 0.82 → 0.90 · M.v97b() 계측(이름표∩공 overlap·gap) "
    "② 하프타임 교체 추천서만 밝은 크림(#fbf9f2)이라 경기 중 눈부시던 문제: #m-overlay 에 모달과 같은 다크 에메랄드 변수 + 그라데이션, 하드코딩 크림 부품(추천 태그·적성 배지·OVR·경고·팀 토크·교체 목록·첫 경기 코치마크) 교정 — 대비 4.5:1 미달 0 "
    "③ 우측 `지시` 줄이 `기...`로 잘리던 문제: 한 줄(137px 필요/113px 자리)을 두 줄(8px 효과 숫자 + 9.5px 4항목)로 접고 구분자 공백 제거 — 4조합 × 844×390·740×360 말줄임 0, 조작 › 온전 "
    "④ scripts/v97b_check.py(ver 12 · plate 20/20 · half 22/22 · strip 34/34) · v97_check 재정합(ver 버전 문자열 b=107, solo/open 어웨이 골문 120 → 154월드) · solo·open 29/29 · ?v=97&b=107")

FILES = [
    'index.html', 'manifest.webmanifest', 'sw.js', 'css/style.css',
    'js/match.js', 'js/game.js',
    'HANDOFF.md', 'README.md',
    'scripts/v97_check.py', 'scripts/v97b_check.py', 'scripts/v97b_push.py',
]
d = 'preview/v97b'
SHOT_DIR = os.path.join(ROOT, d)
if os.path.isdir(SHOT_DIR):
    FILES += [d + '/' + f for f in sorted(os.listdir(SHOT_DIR)) if f.endswith('.png')]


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
