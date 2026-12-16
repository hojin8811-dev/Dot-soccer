#!/usr/bin/env python3
"""v195 배포 — GitHub Git Data API 로 blob→tree→commit→ref.
origin/main 최신(v194 92b7c5a7) 위에 v195 변경 파일만 얹는다(다른 변경 보존).
  python3 scripts/v195_push.py            # BASE_SHA 기본 v194
  BASE_SHA=<sha> python3 scripts/v195_push.py
"""
import base64, json, os, subprocess

REPO = 'hojin8811-dev/Dot-soccer'
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BRANCH = 'main'
CACHE = os.path.join(ROOT, 'blobs_v195.json')


def default_msg():
    return (
        "feat(v195): 경기력 3차(박스 채우기·슛 물량·득점 밸런스) + 로비 스카우트 추천 전술 원클릭\n\n"
        "① 박스 채우기: 측면 파이널 서드에서 크로스 준비가 열리면 니어·스팟·파포스트로 3명이\n"
        "   동시에 침투하고 컷백·세컨드볼 대비 늦은 주자 1명을 더한다(v183 은 2명·진행도 0.62).\n"
        "   크로스 존 폭 21→(V195)18 · 박스 앞 풀백/윙어 기준 완화.\n"
        "② 얼리 크로스: 공이 골라인 근처까지 가지 않아도 측면(폭 19+)·골문 45 이내에서\n"
        "   박스 타깃에게 한 번 올린다(경기당 크로스 0.07 → 0.47).\n"
        "③ 슛 물량: 슛을 삼키던 '치고 들어가기'를 penK 0.78→0.12(박스 앞 18.6~24m 는 penNear 0.5),\n"
        "   판단 간격 0.72배, 슛 사거리 +8 · 중거리 선택 배율 상향, 가뭄 하한 3.5/7분 · 사거리 +9/+15.\n"
        "   → 같은 시드 30경기 A/B: 슛/팀 2.72 → 6.05 (0슛 경기 3 → 0, 최소 1·최대 12).\n"
        "④ 득점 밸런스: 온타깃 0.97배 · 골 확률 xgK 1.40(박스 슛 0.92)로 합계 1.60 → 2.83골(팀당 1.42).\n"
        "   점유 49.1 → 50.4 · 승/무/패 10/12/8 → 13/6/11 · 콘솔 0.\n"
        "⑤ 전진: 중원·마무리 구간 전진 패스 가중·후진 감점·측면 가중·스루패스 배율 · 패스 오차 1.10배.\n"
        "⑥ 로비 스카우트 [전술 적용]: 추천 상성 스크립트 1순위(성향·라인·압박·루트)를 마이팀 전술\n"
        "   5단계 값으로 즉시 적용 · 토스트로 무엇이 바뀌었는지 표시 · 같은 값이면 '✓ 적용됨' +\n"
        "   '이미 적용' 안내. 감독 대형 안전장치를 먼저 돌려 적용 결과와 표시가 어긋나지 않게 했다.\n"
        "   7개 언어(ko·en·ja·zh-TW·vi·es·pt) 문구 추가 · 844×390 잘림 0.\n\n"
        "검증 scripts/v195_check.py (844×390 실클릭 · 헤드리스 크로미움): A~E 35 PASS / 0 FAIL · 콘솔 0 · 404 0.\n"
        "밸런스 scripts/v195_sim.py 30경기 A/B. 스크린샷 /workspace/downloads/v195-live/.\n"
        "남은 한계: 팀당 7~11슛 목표에 평균 6.05로 미달(밴드 43%) — 골문 28m 안 결정 수(경기당 9~17)가\n"
        "구조적 상한이라, 다음 단계는 박스 진입 자체를 늘리는 별도 버전이 필요하다.\n"
    )


MSG = os.environ.get('MSG') or default_msg()

FILES = [
    'index.html',
    'sw.js',
    'manifest.webmanifest',
    'HANDOFF.md',
    'css/v195.css',
    'js/i18n/v195-tags.js',
    'js/game.js',
    'js/match.js',
    'scripts/v195_sim.py',
    'scripts/v195_probe.py',
    'scripts/v195_check.py',
    'scripts/v195_shots.py',
    'scripts/v195_push.py',
]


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
    want = os.environ.get('BASE_SHA', '92b7c5a7')
    if want and not head.startswith(want):
        raise SystemExit('원격 main 이 %s 가 아니다(현재 %s)' % (want, head))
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
