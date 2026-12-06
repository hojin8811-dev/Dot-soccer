#!/usr/bin/env python3
"""v96c 배포 — GitHub Git Data API 로 blob→tree→commit→ref (fast-forward).

git push 가 HTTP 413 으로 막히는 환경이라 Data API 를 쓴다(v42~v96c 동일 방식).

사용:
  python3 scripts/v96c_push.py                 # 코드 + 하네스 + 캡처
  MSG='docs(v96c): ...' FILES='HANDOFF.md,README.md' python3 scripts/v96c_push.py
"""
import base64, json, os, subprocess

REPO = 'hojin8811-dev/Dot-soccer'
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BRANCH = 'main'
MSG = os.environ.get('MSG') or (
    "feat(v96c): 로비 킥오프·회복 반반 · 첫 킥오프도 내 포메이션대로 · 상단 바 한 줄 — 새 컨텐츠 없이 실기 지적 3건만 "
    "① 로비: 회복 카드가 킥오프 아래 줄이라 세로 24px 를 먹고 캐릭터 일러스트에 '드링크 +20 · 1,200' 이 묻혔다 → "
    ".lb-cta-row(grid 1fr 1fr · gap 6~7px)로 킥오프(왼쪽)·회복(오른쪽) 같은 줄·같은 높이(34px) · 회복 카드는 불투명 다크 그라디언트(상태별 초록/호박/주황)로 대비 5.78~10.06:1 · 아래 별도 줄 제거로 히어로 세로 24px 회수 · 문구 두 줄(💚 회복 +N / 컨디션 62 · 무료 회복 1/1 → 💚 드링크 +20 · 1,200 / 무료 회복 사용함 → 💚 컨디션 100 · 최상 / 가득 참) · 가득 참·금화 부족은 잠김 "
    "② 킥오프: kickoffPositions() 가 자기 진영으로 clamp 만 해 3-3-1-3W 의 CM·AM·LWF·ST 가 전부 하프라인 한 줄(3-7-0)에 붙었다 → 팀 대형 전체를 자기 진영 안으로 압축(최전방=킥오프 라인 · 가장 깊은 아웃필드 제자리 · GK 그대로 · baseY 순서 상관 0.988~1.0) · QA 훅 M.qaShape() 추가 · 포메이션 8종(3-3-1-3W·3-3-1-3·4-4-2·4-2-3-1W·3-5-2D·4-3-3D·5-3-2W·4-2-4) 검증 "
    "③ 상단 바: 컷인·자동·스킵·나가기가 두 줄로 꺾여 글자가 잘렸다(white-space 없음 + flex-shrink) → .m-top 버튼 nowrap + flex:0 0 auto, 폭이 모자라면 팀 이름만 말줄임 · ≤800px 여백/폰트 한 단계 조임 · 844×390·740×360 관리자(.m-skip)+편의 패스(.m-qs)까지 한 줄 "
    "④ scripts/v96c_check.py 신규 244/244 PASS(ver 10 · lobby 130 = 2해상도×4상태 · cond 16 · kick 66 · top 22) — 회귀 v96b 282/282 · v96 115/115 · v95 67/67 · v94c 170/170 · v94b 58/58 · v94 147/147(레거시 rd() shim에 ?v=96&b=104·dot-soccer-v96-20261206 추가) "
    "⑤ ?v=96&b=104 · sw 캐시 dot-soccer-v96-20261206 · AD_ON=false · IAP_PUBLIC=false · v96b 다크 모달·v96 원형 토큰 연출 그대로 · preview/v96c 캡처 12장")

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
        'css/style.css', 'js/game.js', 'js/match.js',
        'HANDOFF.md', 'README.md',
        'scripts/v96c_check.py', 'scripts/v96c_push.py',
        'scripts/v96b_check.py', 'scripts/v96_check.py', 'scripts/v95_check.py',
        'scripts/v94c_check.py', 'scripts/v94b_check.py', 'scripts/v94_check.py',
    ]
    d = 'preview/v96c'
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
