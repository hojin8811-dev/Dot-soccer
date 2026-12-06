#!/usr/bin/env python3
"""v96d 배포 — GitHub Git Data API 로 blob→tree→commit→ref (fast-forward).

git push 가 HTTP 413 으로 막히는 환경이라 Data API 를 쓴다(v42~v96d 동일 방식).

사용:
  python3 scripts/v96d_push.py                 # 코드 + 하네스 + 캡처
  MSG='docs(v96d): ...' FILES='HANDOFF.md,README.md' python3 scripts/v96d_push.py
"""
import base64, json, os, subprocess

REPO = 'hojin8811-dev/Dot-soccer'
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BRANCH = 'main'
MSG = os.environ.get('MSG') or (
    "feat(v96d): 오픈 찬스엔 슛 · 자기 진영 백패스 금지 · 추가시간 극장골 합산 — 새 컨텐츠 없이 실기 지적 4건만 "
    "① 슛 사거리: V84.soloDist 34 인데 1) 슛 진입이 dist<shootRange(28)라 28~34 단독 찬스가 슛 판단을 못 타고 패스로 샜다 → (dist<shootRange||soloNow)&&!cz · 26 안 0.97(박스 1.0) · 26~34 는 전진 드라이브로 좁혀 26 안에서 확실히(장거리 난사 12%만) "
    "② 단독·오픈 찬스 패스: passBall 이 그 자리에서 solo/open 을 다시 재고 골문 앞 더 좋은 동료(나보다 4+ 가깝고 마크 없는)에게 찌르는 킬패스만 남김 · 없으면 전진 드라이브 · v82 순환 'back' 가산/backPick/backPass/wideOutlet/penetrate/박스2:1/타겟맨 레이오프/아크 컷백 모두 같은 기준으로 차단(soloBadPass 0) "
    "③ 자기 진영 회귀 백패스: 공을 가진 쪽 진행도>0.62 인데 받을 동료가 <0.48 이면 passBall·backPass·wideOutlet 후보에서 제거(중원 0.48~0.62 볼 돌리기는 유지) · transitionThrough() 부호 반전 버그((p.y−q.y)×goalDir → (q.y−p.y)×goalDir)로 전환 창에 CB·GK 에게 뒤로 찌르던 것 수정 "
    "④ 종료 휘슬 보류: 45+N·90+N 판정이 ball.kind==='shot'/*net*·골 연출·공격 세트피스(코너·프리킥·PK)·공을 가진 쪽 진행도 0.75·공이 공라인 30 이내를 보지 않고 endMatch 하던 것 → 공격 마무리(골 합산·세리머니) 뒤에 종료, 공격/세트피스로 미룬 경우 추가시간 뒤 최대 18초 상한 "
    "⑤ scripts/v96d_check.py 신규 92/92 PASS(ver 10 · solo 21 = 홈/원정×22·31m A/B · open 8 · back 38 = 32경기 · end 15 = 극장골 3/3·18.1초 상한·전반 종가) — 32경기 A/B 평균 골 1.16→1.47 · 슈팅 10.6→13.3 · 0:0 10/32→4/32 · 공격 전개→자기 진영 백패스 129→0건 · 단독 찬스 뒤·옆 패스 0 · 극장골 0/3→3/3 합산 · __DS_ERRS 0 "
    "⑥ 회귀 v96c 244/244 · v96b 282/282 · v96 115/115 · v95 67/67 · v94c 170/170 · v94b 58/58 · v94 147/147(레거시 rd() shim 에 ?v=96&b=105·dot-soccer-v96-20261206b·v96d 추가) "
    "⑦ ?v=96&b=105 · sw 캐시 dot-soccer-v96-20261206b · AD_ON=false · IAP_PUBLIC=false · js/game.js·css 무변경 · preview/v96d 캡처 3장")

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
        'scripts/v96d_check.py', 'scripts/v96d_push.py',
        'scripts/v96c_check.py', 'scripts/v96b_check.py', 'scripts/v96_check.py',
        'scripts/v95_check.py', 'scripts/v94c_check.py', 'scripts/v94b_check.py', 'scripts/v94_check.py',
    ]
    d = 'preview/v96d'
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
