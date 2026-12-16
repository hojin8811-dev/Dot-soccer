#!/usr/bin/env python3
"""v194 배포 — GitHub Git Data API 로 blob→tree→commit→ref.
origin/main 최신(v193 39a95ca5) 위에 v194 변경 파일만 얹는다(다른 변경 보존).
  python3 scripts/v194_push.py            # BASE_SHA 기본 v193
  BASE_SHA=<sha> python3 scripts/v194_push.py
"""
import base64, json, os, subprocess

REPO = 'hojin8811-dev/Dot-soccer'
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BRANCH = 'main'
CACHE = os.path.join(ROOT, 'blobs_v194.json')


def default_msg():
    return (
        "feat(v194): QA 마감 패스 — 추천 컨디션 하한 · 인원 합계 · 수입 내역 · 스카우트 시드 · 잘림 · 슛 가뭄\n\n"
        "① 하프타임 추천서: 벤치 후보 컨디션 35 이하 하드 제외(로비 경고와 같은 잣대).\n"
        "   후보가 모두 낮아 추천이 비면 '왜 비었는지'를 문장으로 적는다(빈 추천 금지).\n"
        "② 상대 스카우트 '에이스' 새로고침 고정: 원정 스쿼드를 (구단 id·시즌·라운드·포메이션) 해시 시드로\n"
        "   다시 만든다. 이름도 해시로 고정해 '이미 쓴 이름' 집합 때문에 난수 흐름이 밀리던 경로를 막았다.\n"
        "   → 새로고침해도 에이스·전력·레인 비중이 그대로(실측 3회 동일).\n"
        "③ 결과서 수입 내역 = 실제 입금액: 기본·중계권·매치데이·스폰서를 실제 입금 비율로 나눠\n"
        "   '수입 합계'가 주급 정산의 경기 수입과 정확히 같다(×0.58 반영).\n"
        "   MP 는 요청값과 실제 적립값을 함께 남겨 시즌 상한에서 'MP 0 (시즌 상한 8) · 8 → 0' 으로 적는다.\n"
        "④ 교체창 인원 합계: '필드 11 + 교체 가능 6 + 교체 아웃 1 = 18명' — 교체 아웃 인원을 더해 1군과 맞춘다.\n"
        "   특별(금카드) 선수는 선발로 올라가도 '특별 1' 로 센다.\n"
        "⑤ 844×390 잘림 3건: 저컨디션 점검 시트(8명 이상) 하단 [원클릭 최적 로테이션] ·\n"
        "   로비 상단 배너 2개 + 주간 배지 3줄 찢김 · 마이팀 '팀 컨디션' 카드 하단.\n"
        "⑥ 결과서 득점·경고에 팀 태그(우리 팀 / 상대 구단명) · ×4 배속 잠금 안내의 내부 테스트 문구를 게임 문구로.\n"
        "⑦ 슛 가뭄 완화(V194): 슛이 6/11분 이상 없으면 중원 전진 푸시 · 최종 3분의 1 슛 하한(0.45/0.65 · 박스 0.90) ·\n"
        "   슛 사거리 +3/+6. 같은 시드 24경기 A/B 로 득점 밸런스 확인(scripts/v194_shots.py).\n"
        "⑧ 라떼 QA 3건: 창단식 중 주간 정산 시트 차단 · 스폰서 수당 표기=실입금(③에 포함) ·\n"
        "   금카드 첫 진입 [영입 확정] 활성(첫 후보 기본 선택).\n\n"
        "검증 scripts/v194_check.py (844×390 실클릭 · 헤드리스 크로미움): A~J 69 PASS / 0 FAIL · 콘솔 0 · 404 0.\n"
        "스크린샷 /workspace/downloads/v194-live/.\n"
    )


MSG = os.environ.get('MSG') or default_msg()

FILES = [
    'index.html',
    'sw.js',
    'manifest.webmanifest',
    'HANDOFF.md',
    'css/v194.css',
    'js/i18n/v194-tags.js',
    'js/game.js',
    'js/match.js',
    'js/data.js',
    'js/v135.js',
    'scripts/v194_check.py',
    'scripts/v194_shots.py',
    'scripts/v194_live.py',
    'scripts/v194_push.py',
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
    want = os.environ.get('BASE_SHA', '39a95ca5c176aa8dfa4f6233318f603da0c4bd84')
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
