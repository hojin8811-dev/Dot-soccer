#!/usr/bin/env python3
"""v193 배포 — GitHub Git Data API 로 blob→tree→commit→ref.
origin/main 최신(v192 3fd567c4) 위에 v193 변경 파일만 얹는다(다른 변경 보존).
  python3 scripts/v193_push.py            # BASE_SHA 기본 v192
  BASE_SHA=<sha> python3 scripts/v193_push.py
"""
import base64, json, os, subprocess

REPO = 'hojin8811-dev/Dot-soccer'
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BRANCH = 'main'
CACHE = os.path.join(ROOT, 'blobs_v193.json')


def default_msg():
    return (
        "feat(v193): 수치 정합성 패스 — 인원 합계 단일 출처 · 컨디션 로테이션 어시스턴트 · 조직력/MP 단일 출처\n\n"
        "① 1군 인원 장부(squadLedger) — 마이팀·결과서·교체창이 같은 숫자를 말한다.\n"
        "   호진 님 제보: 결과서 출전+미출전 합계가 스쿼드 18명을 넘어 19명. 원인은 특별 자리(오픈 선물)를\n"
        "   화면마다 다르게 세던 것 — 이제 '뛴 N + 벤치 M · 합계 K (1군 K · 일반 A + 특별 B)'로 한 줄에 적는다.\n"
        "   benchPlayers() 는 스쿼드 밖 인원을 만들지 않고, 결과서 played/rested 는 id 로 한 번만 센다.\n"
        "② 하프타임 추천서 3→5행 — 마친 교체를 접힌 띠(✅ 교체 완료 N명)로 바꿔 추천 행이 항상 ≤3.\n"
        "   교체 아웃 선수는 추천 후보·OUT 목록에서 즉시 제외(advRows goneOut), 투입 선수 중복 0.\n"
        "③ 컨디션 id 단일 출처 — 마이팀·선수 상세·추천서·교체창·결과서가 byId 한 경로(condOfId/v186LiveConds)로\n"
        "   읽고, 세이브에 없는 선수는 목록에서 뺀다. 평점·출전 시간·컨디션 소모도 id 로만 계산.\n"
        "④ 컨디션 낮은 선발 경고 + 원클릭 최적 로테이션 — 선발 한 명이라도 컨디션 35 이하면\n"
        "   로비 킥오프 바로 위 경고 띠 + 킥오프 1회 안내 시트(원클릭 최적 로테이션/그대로/취소).\n"
        "   같은 자리·적성·컨디션이 더 좋은 벤치와 1:1 교체(포지션 붕괴 0). 빠른 진행·관리자 스킵은 건너뜀.\n"
        "⑤ 조직력·MP 단일 출처 — teamStats() 하나로 로비·마이팀·순위표·클럽·감독실·스킬트리가 같은 값을 읽는다.\n"
        "   결과서 'MP +N'은 시즌 상한에 걸린 실제 적립량만 적는다.\n\n"
        "검증 scripts/v193_check.py (844×390 실클릭 · 헤드리스 크로미움): PASS/FAIL 로그 참조.\n"
        "스크린샷 /workspace/downloads/v193/.\n"
    )


MSG = os.environ.get('MSG') or default_msg()

FILES = [
    'index.html',
    'sw.js',
    'manifest.webmanifest',
    'HANDOFF.md',
    'css/v193.css',
    'js/i18n/v193-tags.js',
    'js/game.js',
    'js/match.js',
    'scripts/v193_check.py',
    'scripts/v193_live.py',
    'scripts/v193_push.py',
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
    want = os.environ.get('BASE_SHA', '3fd567c4c4817fa5540576dd08f7abd31de47e47')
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
