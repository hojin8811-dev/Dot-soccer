#!/usr/bin/env python3
"""v198 배포 — GitHub Git Data API 로 blob→tree→commit→ref.
origin/main 최신(63602c48 · v197) 위에 v198 변경 파일만 얹는다.

  python3 scripts/v198_push.py
"""
import base64, json, os, subprocess

REPO = 'hojin8811-dev/Dot-soccer'
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BRANCH = 'main'
CACHE = os.path.join(ROOT, 'blobs_v198.json')


def default_msg():
    return (
        "fix(v198): 로테이션 정합성 · 상대 정보 단일 출처 · QA P2 4건(추천서·S매치·지친 기준·MOM)\n\n"
        "① [P1] 로테이션 인원/주급: 18→19·주급 +50 제보는 v197 코드에서 재현되지 않았다(18·17·19·유령 벤치\n"
        "   세이브로 시도 — 로테이션은 교체만). 그래도 어떤 경로로도 늘지 않게 못 박았다:\n"
        "   로테이션 직전 스냅샷(squadSnap)과 비교해 선수단 id·선발 수·선발+벤치 구성원이 달라지면\n"
        "   직전 상태로 되돌리고(squadVerify), 부팅 때 중복 id·선수단에 없는 벤치/선발 id만 정리(squadAudit).\n"
        "   실측: 원클릭·자동·함수 8회 18→18 · 주급 1,000→1,000 · 가드 발동 0.\n"
        "② [P1] 상대 정보: 로비 VS가 스타일 이름('가변 3-2-4-1')을 포메이션처럼 보여 주고 스카우트 카드/상세는\n"
        "   '3-2-4-1D'를 써 '카드마다 포메이션·에이스가 다르다'로 읽혔다 → 네 화면이 prepH.formation·\n"
        "   prepH.scout.danger[0] 한 출처만 쓰고 스타일은 '전술 스타일' 로 라벨(새로고침 3회 동일 67).\n"
        "   내 팀 컨디션 툴팁도 '내 팀 컨디션 …' 으로 바꿔 상대 카드에 붙지 않게 했다(상대 카드 0건).\n"
        "③ [P2] 하프타임 추천서: 벤치 컨디션이 나가는 선수보다 낮으면 추천하지 않는다(제보 55→46 재현 → 후보 6명 제외).\n"
        "④ [P2] 지친 기준: 35/45/55 로 흩어져 있던 판단을 TIRED_AT(DS.V106.tiredAt=45) 하나로 모았다\n"
        "   (로비 경고·자동 로테이션·벤치 로테이션·추천서 하한·결과서 지친 목록).\n"
        "⑤ [P2] S매치: 표기 702 는 낡은 식이었고 실제 지급은 (580+득점×60+득실차×40)×1.35×0.58 이었다.\n"
        "   matchBaseOf 한 곳에서 표기·지급을 내고, 배율 2.2·승리 하한 1,020(이용권 800+220)으로 적자를 없앴다.\n"
        "   카드 표기 1,030 · S4 1,551 · 실측 S1 지급 1,158 = 결과서 내역 합계 1,158.\n"
        "⑥ [P2] MOM EXP: 보너스가 없어 나이 배율이 큰 MOM 이 벤치 유망주보다 적게 받던 역전 → +30% +\n"
        "   벤치 최대치 하한(실측 MOM 220 vs 벤치 63). 결과서에 'MOM +30%' 태그.\n\n"
        "검증 scripts/v198_check.py: A~H 82 PASS / 0 FAIL(844×390 실클릭 · 7개 언어) · 콘솔 0 · 404 0.\n"
        "스크린샷 /workspace/downloads/v198-live/.\n"
    )


MSG = os.environ.get('MSG') or default_msg()

FILES = [
    'index.html',
    'sw.js',
    'manifest.webmanifest',
    'HANDOFF.md',
    'css/v198.css',
    'js/i18n/v198-tags.js',
    'js/game.js',
    'scripts/v198_check.py',
    'scripts/v198_push.py',
    'scripts/v198_live.py',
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
    want = os.environ.get('BASE_SHA', '63602c48')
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
