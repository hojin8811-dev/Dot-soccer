#!/usr/bin/env python3
"""v211 배포 — GitHub Git Data API 로 blob→tree→commit→ref.
origin/main 최신(v210 5b6976f7) 위에 v211 변경 파일만 얹는다.
  BASE_SHA=5b6976f7 python3 scripts/v211_push.py            # 본체 커밋
  PUSH_DOCS=1 python3 scripts/v211_push.py                 # HANDOFF·v211_live.py 커밋
"""
import base64, json, os, subprocess
REPO = 'hojin8811-dev/Dot-soccer'
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BRANCH = 'main'; CACHE = os.path.join(ROOT, 'blobs_v211.json')

def default_msg():
    return (
        "feat(v211): 전방 스루(25~30m·수령 즉시 슛 잠금) + 세컨드볼·코너 연속 재공격\n\n"
        "호진님 합의 방향 2축 + 필수 주의 조건 반영.\n"
        "① 전방 스루 — 중원(진행도 0.18~0.80·골문 27m 밖)에서 25~30m 구역으로 직접 찌르는 스루를 늘리고,\n"
        "   리시버가 25~30m에 공을 붙이게 비행 시간을 맞춤(도착 지점 25~30m·리드 1.5~4.5m).\n"
        "   25m 밖에서 스루를 받으면 즉시 슛 금지(하드 가드) — 박스 안(16.5m)으로 돌파하거나\n"
        "   박스 안 동료에게 컷백을 연결해야 하며, 박스 진입 뒤에만 마무리 창이 열린다.\n"
        "② 세컨드볼·코너 — 골키퍼 선방·슛 블록 뒤 공이 곧바로 골킥으로 끊기지 않고 박스 안/앞\n"
        "   라이브 세컨드볼로 떨어져 공격수가 먼저 달려들어 재슈팅(즉시 슈팅 확률 높임).\n"
        "   세트피스 헤더 세컨볼·코너 재공격(경합 가산·GK 캐칭 완화·코너 전환 확률 상향) 강화.\n"
        "③ 득점 밸런스 — 늘어난 슛·세컨드볼에 맞춰 xgK 0.18·mid25XgK 0.90·rebXgK 0.85·headGoalK 0.60.\n\n"
        "검증: scripts/v211_sim.py 30경기 동일 시드 A/B(v210↔v211): 팀당 슛 3.90→8.65 · 박스 안(<16.5m) 비중\n"
        "33.8%→83.1% · 25m+ 득점 비중 15.6%→0.0% · 양팀 합 득점 2.37→2.83 · 0슛 0건 유지 ·\n"
        "28m 진입 5.73→8.70 · 박스 진입 1.70→5.10 · 체인 7.8→7.3(세컨드볼 추격 샷 - follow 4.68/팀).\n"
        "scripts/v211_check.py 8 PASS/0 FAIL(844×390) · scripts/v211_play.py 로컬 실플레이 16 PASS/0 FAIL\n"
        "(새 게임→창단→1R 4:1 완주·결과서 닫기→2R 0:0·콘솔0·4040 · 전방 스루 11·잠금 7·박스 돌파 21/제치기 6/\n"
        "컷백 1·박스 마무리 4·라이브 세컨드볼 7·세컨드볼 슛 7·코너 4). 세이브 필드 추가 없음.\n"
    )
MSG = os.environ.get('MSG') or default_msg()
DOCS = os.environ.get('PUSH_DOCS') == '1'
FILES = ['index.html', 'sw.js', 'manifest.webmanifest', 'js/match.js',
         'scripts/v211_sim.py', 'scripts/v211_check.py', 'scripts/v211_play.py', 'scripts/v211_push.py']
if DOCS:
    FILES = ['HANDOFF.md', 'scripts/v211_live.py', 'scripts/v211_play.py', 'scripts/v211_push.py']

def gh(args, payload=None):
    cmd = ['gh', 'api'] + args
    if payload is not None:
        p = subprocess.run(cmd + ['--input', '-'], input=json.dumps(payload), capture_output=True, text=True)
    else:
        p = subprocess.run(cmd, capture_output=True, text=True)
    if p.returncode != 0: raise SystemExit('gh api failed: ' + p.stderr[:800])
    out = p.stdout.strip()
    return json.loads(out) if out else {}

def main():
    cache = json.load(open(CACHE)) if os.path.exists(CACHE) else {}
    head = gh(['repos/%s/git/ref/heads/%s' % (REPO, BRANCH)])['object']['sha']
    print('head', head, 'files', len(FILES), 'cached', len(cache), flush=True)
    want = os.environ.get('BASE_SHA', '')
    if want and not head.startswith(want): raise SystemExit('원격 main 이 %s 가 아니다(현재 %s)' % (want, head))
    if DOCS: cache = {}
    todo = [f for f in FILES if f not in cache]
    for rel in todo:
        path = os.path.join(ROOT, rel)
        if not os.path.exists(path): raise SystemExit('missing ' + rel)
        data = open(path, 'rb').read()
        b = gh(['repos/%s/git/blobs' % REPO, '-X', 'POST'], {'content': base64.b64encode(data).decode('ascii'), 'encoding': 'base64'})
        cache[rel] = b['sha']; json.dump(cache, open(CACHE, 'w'))
        print(' blob', rel, len(data), b['sha'][:8], flush=True)
    tree = [{'path': rel, 'mode': '100644', 'type': 'blob', 'sha': cache[rel]} for rel in FILES]
    nt = gh(['repos/%s/git/trees' % REPO, '-X', 'POST'], {'base_tree': head, 'tree': tree})
    print('tree', nt['sha'], flush=True)
    commit = gh(['repos/%s/git/commits' % REPO, '-X', 'POST'], {'message': MSG, 'tree': nt['sha'], 'parents': [head]})
    print('commit', commit['sha'], flush=True)
    upd = gh(['repos/%s/git/refs/heads/%s' % (REPO, BRANCH), '-X', 'PATCH'], {'sha': commit['sha'], 'force': False})
    print('ref', upd['object']['sha'], flush=True)
main()
