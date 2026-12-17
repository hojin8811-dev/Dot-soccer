#!/usr/bin/env python3
"""v202 배포 — GitHub Git Data API 로 blob→tree→commit→ref.
origin/main 최신(f66fdbee · v201 docs) 위에 v202 변경 파일만 얹는다.

  python3 scripts/v202_push.py
"""
import base64, json, os, subprocess

REPO = 'hojin8811-dev/Dot-soccer'
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BRANCH = 'main'
CACHE = os.path.join(ROOT, 'blobs_v202.json')


def default_msg():
    return (
        "feat(v202): 수비 라인·블록 깊이·오프사이드 경계 구조 개편 + 미미 리포트 버그 4건\n\n"
        "경기 ① 수비 블록이 공 위치에 따라 자기 골문 26m ↔ 14m 를 오르내린다(blockOf depth = threat 연동).\n"
        "경기 ② 그 라인에 맞춰 오프사이드 경계가 함께 내려가 20~28m가 열리고, 최전방·2선이 라인 끝자락에 붙어 기다린다.\n"
        "경기 ③ 슛 사거리 상한 33m · 25m 밖 xG 0.55 · 구역별 슛 배율(박스 1.3 · 박스앞 2.6 · 25m+ 1.5) — 50m 짜리 장거리 남발 제거.\n"
        "30경기 A/B: 28m 진입 3.53→5.60 · 박스 진입 0.97→1.37 · 박스+박스앞 득점 40.5%→84.4% · 중거리 득점 59.5%→15.6% · 득점 2.30.\n"
        "  (슛/팀 6.48→3.78 — v201 의 6.48 은 30m 밖 슛 9.23/경기에서 나온 숫자. '28m 안 결정' 7.7/경기가 다음 병목.)\n"
        "버그 ① 주급 배지: 라운드 수입 추정을 실제 지급식 재료(시설·2부 ×0.92·팬 입장료·프레스티지)로 다시 계산 — 실경기 1,913 vs 추정 1,860(2.8%).\n"
        "버그 ② 금카드: 지급 시즌 기록 + 새 시즌 시작 이월 정리(자동 영입/이월) — 결산 재노출 0.\n"
        "버그 ③ 감독 계약 만료: 결산 화면 [계약 만료] 카드 + 모달이 닫힐 때 자동 오퍼 시트(시즌 1회) + 재시도 6회.\n"
        "버그 ④ 1부 1위 연대기: '잔류' → '우승' (결산·커리어·연대기·색).\n\n"
        "검증 scripts/v202_check.py: A~G 49 PASS / 0 FAIL (844×390 실클릭 · 리그 1라운드 실경로 완주 · 콘솔 0 · 404 0).\n"
    )


MSG = os.environ.get('MSG') or default_msg()

DOCS = os.environ.get('PUSH_DOCS') == '1'
FILES = [
    'index.html',
    'sw.js',
    'manifest.webmanifest',
    'js/game.js',
    'js/match.js',
    'scripts/v202_sim.py',
    'scripts/v202_check.py',
    'scripts/v202_probe.py',
    'scripts/v202_live.py',
    'scripts/v202_push.py',
    'scripts/v202_shots.py',
]
if DOCS:
    FILES = FILES + ['HANDOFF.md']
else:
    FILES = [f for f in FILES if f != 'HANDOFF.md']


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
    want = os.environ.get('BASE_SHA', 'f66fdbee')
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
