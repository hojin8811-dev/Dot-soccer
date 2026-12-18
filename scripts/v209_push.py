#!/usr/bin/env python3
"""v209 배포 — GitHub Git Data API 로 blob→tree→commit→ref.
origin/main 최신(v208 docs 19140fdc) 위에 v209 변경 파일만 얹는다.

  python3 scripts/v209_push.py                 # 본체 커밋(엔진 + 버전)
  PUSH_DOCS=1 python3 scripts/v209_push.py     # HANDOFF·검수 스크립트 커밋
"""
import base64, json, os, subprocess

REPO = 'hojin8811-dev/Dot-soccer'
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BRANCH = 'main'
CACHE = os.path.join(ROOT, 'blobs_v209.json')


def default_msg():
    return (
        "feat(v209): 경기력 P2 박스 앞 3지선다 + P1 체인 단축(공격 한 번을 8초로)\n\n"
        "호진님 선택(2026-12-18): v208 3시즌 120경기 진단(REPORT §4·§5)의 P1·P2만 구현.\n"
        "① P2 — 골문 16.5~25m 구역에서 공을 잡으면 0.8초 안에 셋 중 하나를 결정한다.\n"
        "   (a) 컷백/스루패스로 박스 안 동료 투입(0.20 · 박스 안에 동료가 없으면 16.5~30m 공격수를\n"
        "       컷백으로 박스에 밀어 넣는다) (b) 1v1 돌파로 박스 진입(0.50 · 붙은 수비는 제치기 판정,\n"
        "       7~13m 몰고 들어간다) (c) 슛(0.30 · 슛 선택 확률 자체를 절반 shotK 0.5, 가뭄 구간은 복원).\n"
        "   v208까지 이 구역 판단의 47%가 중거리 슛이 되어 박스 안 마무리가 30%에 머물던 것을 바꾼다.\n"
        "② P1 — 캐리어 판단 주기 0.34~0.60초 → 0.28~0.49초(파이널 서드 0.25~0.44), 패스 비행 ×0.9,\n"
        "   중원 후진 패스 감점 10·횡패스 감점 4로 체인 하나를 짧게 만든다(140초에 공격 횟수를 늘린다).\n"
        "   (0.66배·비행 0.8배로 먼저 재 보니 슛 4.55→3.65로 오히려 줄어 0.82/0.9로 다시 맞췄다.)\n\n"
        "검증 scripts/v209_sim.py 같은 시드 30경기 A/B(v208 ↔ v209): 팀당 슛 4.27→3.88 ·\n"
        "박스 안(<16.5m) 슛 비중 18.9%→33.7% · 박스 진입 1.20→1.63(1.36배) · 28m 진입 5.33→5.80 ·\n"
        "양팀 합 득점 2.17→2.23 · 25m+ 득점 비중 18.0%→13.1% · 0슛 경기 0.\n"
        "목표(팀당 7~9슛 · 박스 비중 50%)는 미달 — 18.9~25m 판단이 1.25회/팀/경기, 체인 7.9개로\n"
        "140초 안 공격 횟수 자체가 상한이다(v195~v208과 같은 결론, 실측 그대로 보고).\n"
        "scripts/v209_check.py A12·B3·C6·D5·E1 = 27 PASS / 0 FAIL (844×390 새 프로필 창단식부터\n"
        "리그 1라운드 완주 1:2 · 결과서 ✕ 실클릭 · 콘솔 0 · 404 0). 세이브 필드 추가 없음.\n"
    )


MSG = os.environ.get('MSG') or default_msg()

DOCS = os.environ.get('PUSH_DOCS') == '1'
FILES = [
    'index.html',
    'sw.js',
    'manifest.webmanifest',
    'js/match.js',
    'scripts/v209_sim.py',
    'scripts/v209_check.py',
    'scripts/v209_push.py',
]
if DOCS:
    FILES = ['HANDOFF.md', 'scripts/v209_sim.py', 'scripts/v209_check.py', 'scripts/v209_live.py', 'scripts/v209_push.py']


def gh(args, payload=None):
    cmd = ['gh', 'api'] + args
    if payload is not None:
        p = subprocess.run(cmd + ['--input', '-'], input=json.dumps(payload), capture_output=True, text=True)
    else:
        p = subprocess.run(cmd, capture_output=True, text=True)
    if p.returncode != 0:
        raise SystemExit('gh api failed: ' + p.stderr[:800])
    out = p.stdout.strip()
    return json.loads(out) if out else {}


def main():
    cache = json.load(open(CACHE)) if os.path.exists(CACHE) else {}
    head = gh(['repos/%s/git/ref/heads/%s' % (REPO, BRANCH)])['object']['sha']
    print('head', head, 'files', len(FILES), 'cached', len(cache), flush=True)
    want = os.environ.get('BASE_SHA', '')
    if want and not head.startswith(want):
        raise SystemExit('원격 main 이 %s 가 아니다(현재 %s)' % (want, head))
    if DOCS:
        cache = {}
    todo = [f for f in FILES if f not in cache]
    for rel in todo:
        path = os.path.join(ROOT, rel)
        if not os.path.exists(path):
            raise SystemExit('missing ' + rel)
        data = open(path, 'rb').read()
        b = gh(['repos/%s/git/blobs' % REPO, '-X', 'POST'],
               {'content': base64.b64encode(data).decode('ascii'), 'encoding': 'base64'})
        cache[rel] = b['sha']
        json.dump(cache, open(CACHE, 'w'))
        print(' blob', rel, len(data), b['sha'][:8], flush=True)
    tree = [{'path': rel, 'mode': '100644', 'type': 'blob', 'sha': cache[rel]} for rel in FILES]
    nt = gh(['repos/%s/git/trees' % REPO, '-X', 'POST'], {'base_tree': head, 'tree': tree})
    print('tree', nt['sha'], flush=True)
    commit = gh(['repos/%s/git/commits' % REPO, '-X', 'POST'],
                {'message': MSG, 'tree': nt['sha'], 'parents': [head]})
    print('commit', commit['sha'], flush=True)
    upd = gh(['repos/%s/git/refs/heads/%s' % (REPO, BRANCH), '-X', 'PATCH'],
             {'sha': commit['sha'], 'force': False})
    print('ref', upd['object']['sha'], flush=True)


main()
