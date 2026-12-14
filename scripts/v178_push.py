#!/usr/bin/env python3
"""v178 배포 — GitHub Git Data API 로 blob→tree→commit→ref.
origin/main 최신 base_tree 위에 병합한다(다른 변경 보존). 블롭 업로드는 재개 가능(shas 캐시).
  python3 scripts/v178_push.py
"""
import base64, json, os, subprocess

REPO = 'hojin8811-dev/Dot-soccer'
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BRANCH = 'main'
CACHE = os.path.join(ROOT, 'blobs_v178.json')
MSG = os.environ.get('MSG') or (
    "fix(v178): 3사이클 QA 8건 — 무한 자금 루프(무료 보충 freePad·14명 미만 보충) · 정원 18/18 영입 방출 선확정 제거(도장 한 번에 정산) · 유소년 포지션 줄 · 감독실 스킬트리 위치 · S매치 전적 원인 규명+중단 안내 · 영어 로마자/오역 정리 · S매치 별점 · 친선전 라벨\n\n"
    "① [P1-1] 방출 → 재접속 시 padSquadTo18() 무료 보충으로 자금이 무한히 늘던 루프.\n"
    "   보충 선수에 freePad:true → releaseFeeOf/listFeeOf/offerFeeOf 가 0원(방출·내놓기·빅클럽 오퍼).\n"
    "   보충 자체는 선수단 14명 미만(경기 인원 위기)에서만 — 17명 정상 선수단을 매번 18명으로 공짜 충원하지 않는다.\n"
    "   방출 확인창에 '아카데미 무료 보충 선수 — 회수 0원' 안내. 실측 18→방출→재접속 17명 유지 · 보충 5명 전부 0원 · 방출 자금 +0.\n"
    "② [P1-2] 정원 18/18 영입에서 방출 후보 선택이 즉시 확정되던 것 → swapOutId 임시 선택만 저장,\n"
    "   [이 가격으로 도장] 순간 stampSignWithSwap() 이 방출+영입+자금 정산을 한 번에(실패 시 방출 전으로 복구).\n"
    "   협상 시트 한 줄 '방출 예정 {이름} · +회수액 [바꾸기]', 회수금을 보유 자금에 더해 자금 부족 판정.\n"
    "   실측 선택만 0 · 취소 유지 · 도장 7,200+3,000−3,550=6,650 일치 · 18명 유지 · 방출 선수 제외 · 영입 1명 합류.\n"
    "③ [P2-1] 유소년 '포지션 목표' 줄을 카드 머리 아래로(하단 고정 액션 바에 가려 클릭 불가 → y=174 실클릭).\n"
    "④ [P2-2] 감독실 [감독 스킬트리]를 카드 머리로(y=411 → y=152).\n"
    "⑤ [P2-3] S매치 전적 0경기는 버그 아님(경기 미완주 — 이용권은 킥오프 시 차감, 중단 시 기록 없음)을 실측 확인.\n"
    "   완주하면 통산 1경기·history·배지가 즉시 기록되고 재접속 뒤에도 남는다. 중단 확인창에 '이용권은 이미 사용' 한 줄 추가.\n"
    "⑥ [P2-4] js/i18n/v178-en.js — Winter window opens R19 · Pressing 99 · Auto shot/Auto dive · Season 1 final · 37 pts ·\n"
    "   Season review · Youth MVP ceremony · League table · #20(20stomach) · View report(see and see) · Away(Expedition) ·\n"
    "   Early release (no fee) · Main formation · 승부차기 안내 · 스카우팅 팁 · 한국어→Korean(사전·패턴 70여 키).\n"
    "   영어 9화면 + 경기 중계 + 결과서 로마자 0 · 한글 0.\n"
    "⑦ [P3-1] css/v178.css — S매치 카드 빈 별이 금색이던 것을 어둡게(★1/2/3/5 구분).\n"
    "⑧ [P3-2] PvP 일일 보상 5/5 소진 시 시작 버튼 '친선전 시작 · 보상 없음'.\n\n"
    "검증 scripts/v178_check.py 59 PASS / 0 FAIL (844×390 실클릭 · 한국어+en, 섹션별 실행):\n"
    "A 버전·캐시(쿼리 288곳 ?v=178&b=209 · CACHE dot-soccer-v178-20261215-1) B js 문법·부팅 콘솔·404 0 C~J 8건 · Z 콘솔 0.\n"
    "밸런스·시스템 수치는 손대지 않았다. 세이브 필드 추가 1개(freePad) — v177 이하 호환."
)

FILES = ['index.html', 'sw.js', 'manifest.webmanifest', 'HANDOFF.md',
         'js/game.js', 'css/v178.css',
         'js/i18n/v178-en.js',
         'scripts/v178_check.py', 'scripts/v178_push.py']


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
