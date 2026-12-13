#!/usr/bin/env python3
"""v168b 배포 — GitHub Git Data API 로 blob→tree→commit→ref.
origin/main 최신 base_tree 위에 병합한다(다른 변경 보존). 블롭 업로드는 재개 가능(shas 캐시).
  python3 scripts/v168b_push.py
"""
import base64, json, os, subprocess

REPO = 'hojin8811-dev/Dot-soccer'
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BRANCH = 'main'
CACHE = '/workspace/ds-v168b-work/blobs_v168b.json'
MSG = os.environ.get('MSG') or (
    "fix(v168b): 오픈 전 P0 핫픽스 — ① 승부차기 무한 루프(서든데스 상한 15R + 결판 추첨)와 나가기 뒤 남는 무대(pkAbort) "
    "② 유소년 승격 1군 미반영·승격식 재요구(U-18 기록 MVP 제외) ③ 정원 초과(squadGate 한 관문·특별 자리 1칸 고정·'18+1/18'→'18/18 · 특별 1') "
    "④ 로고 5연타 관리자 툴팁/카운트 노출 제거 ⑤ 방출 지급률 92% 한 함수로 통일(표시=지급) "
    "⑥ 벤치 EXP 40% · 교체 투입 75% · 선발 100%(1군 전원 대상) ⑦ GK 경기 중 체력 32%·경기 후 컨디션 33% "
    "① 승부차기: PK_SUDDEN_MAX=10 — 5라운드 뒤 10라운드까지 서든데스, 상한에도 동점이면 pkSoFinish 에서 결판 1골로 반드시 승자를 만든다"
    "(5시즌 리포트 '33번째 키커 25:26·13분' 재발 불가). M.pkAbort() 를 나가기(leaveMatchNow)·경기 오버레이 정리(closeMatchOverlays)에 연결해 "
    "오버레이·rAF·PK.so 를 함께 제거. pkOpen 실패 시 __pkSoRun 이 남아 경기가 끝나지 않던 막다른 길은 시뮬 결산(pkShootout)으로 즉시 마무리. "
    "QA 훅 M.pkSoTie(true) 추가(계속 동점 강제). "
    "② 유소년: reserveMVPCand 가 U-18 득점표에 남은 승격·방출 선수를 MVP 로 다시 뽑아 결산에 승격식을 또 띄우던 것 → youthById(intake) 필터 + "
    "youthCeremonyReady 캐시 재계산. 승격 유소년이 벤치 밖으로 밀리면 EXP 0 이던 것은 ⑥의 1군 전원 벤치 EXP 로 해소. "
    "③ 정원: squadGate(pending) 하나로 영입·승격·금카드·오픈 선물·협상 도장을 18/18 에서 방출 시트로 연결, openLegendN() 상한 1(특별 자리 1칸 고정), "
    "머리칩 '선수단 18/18 · 특별 1', 마이팀 '벤치 7/7 · 특별 1'(특별 선수는 벤치 7석을 차지하지 않고 8번째 카드). autoBench 가 special 을 벤치에서 제외. "
    "④ 관리자: 로고 title 툴팁 삭제, 3연타 카운트 토스트는 관리자 모드가 켜져 있을 때만, 관리자 칩 title 축약. ?admin=1·5연타 기능은 유지. "
    "⑤ 방출: RELEASE_RATE=0.92 · releaseFeeOf() 단일 계산으로 방출·즉시 매각·정원 시트·선수 상세 통일. 아웃 창구 목록은 '가치'(100%)와 '방출 {지급액}'을 구분 표기. "
    "⑥ EXP: ratings 에 subIn 표식(교체 투입) — 선발 100% · 교체 75% · 벤치 대기 40%(S.bench 7명 → 1군 전원). 결과서 태그 '벤치 40%'/'교체 75%', 백과사전·선수 상세 문구 동기화. "
    "⑦ GK: V168B.gkDrain=0.32(경기 중 체력) · gkMatchCond=0.33(경기 후 컨디션, finishMatch 가 M.v168b() 로 같은 값 참조). "
    "검증: scripts/v168b_check.py 34 PASS / 0 FAIL — 844×390 실클릭(승부차기 실클릭 결판·상한 결판·나가기 무대 제거, 유소년 승격→1군·재로드 유지·승격식 재요구 0, "
    "18+1/18 영입·승격 차단·표기, 로고 툴팁 0, 방출 표시액=잔액 증가액 11,350, 실제 90분 1경기 안 일시정지→교체→재개 후 EXP 100/75/40, "
    "하프타임 GK 100 vs 필드 75 · 종료 컨디션 GK -2~4 vs 필드 -9~12), 콘솔 오류 0 · 404 0. "
    "?v=168&b=197 · CACHE dot-soccer-v168b-20261213-1"
)

FILES = ['index.html', 'sw.js', 'manifest.webmanifest', 'HANDOFF.md',
         'js/match.js', 'js/game.js',
         'scripts/v168b_check.py', 'scripts/v168b_push.py']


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
