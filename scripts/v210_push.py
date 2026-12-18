#!/usr/bin/env python3
"""v210 배포 — GitHub Git Data API 로 blob→tree→commit→ref.
origin/main 최신(v209 1d290d8e) 위에 v210 변경 파일만 얹는다.

  python3 scripts/v210_push.py                 # 본체 커밋(경제·컨디션·버그 + 버전)
  PUSH_DOCS=1 python3 scripts/v210_push.py     # HANDOFF·검수 스크립트·탐침 커밋
"""
import base64, json, os, subprocess

REPO = 'hojin8811-dev/Dot-soccer'
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BRANCH = 'main'
CACHE = os.path.join(ROOT, 'blobs_v210.json')


def default_msg():
    return (
        "feat(v210): P0 2부 경제·컨디션 완화 + v208 3시즌 QA 버그(B1~B10) + 미미 점검 2건\n\n"
        "호진님 지시(v210): v208 3시즌 QA REPORT §5 P0 2부 + §6 버그 + 미미 점검 2건.\n"
        "① P0 2부 경제 — 2부 리그 경기 수당 배율 0.92 → 1.15(V210.div2K · 1부 불변).\n"
        "   v208 실측 2부 라운드 수입−주급 0원 안팎(S1 +1 · S2 −125 · S3 −99) → 38R 실엔진 A/B\n"
        "   (scripts/v210_season.py · 같은 시드 · 실제 빠른 진행 경로): 라운드 평균 수입 1,051→1,331 ·\n"
        "   주급 1,057→1,052 · 순수익 −6.3→+279.1원(목표 +150~+350) · 시즌 말 금화 6,960→17,807.\n"
        "② P0 컨디션 — 선발 소모 COND_COST W[10,12]→[9,11] · D[13,15]→[11,13] · L[15,18]→[13,16],\n"
        "   벤치 회복 DS.V106.benchRecover 16→18. A/B: 선발 컨디션 평균 57.9→62.5 · 45 이하 라운드\n"
        "   30→26/38 · 30 이하 11→6 · 저컨디션 시트 노출 30→0(자동 로테이션 ON이면 시트 생략).\n"
        "   V210.switch(false)로 v209 값 A/B 가능. 백과사전 수입·컨디션 문구도 상수에서 읽게 함.\n"
        "③ v208 QA 버그 — B1 원클릭 로테이션이 컨디션 45(=한계) 선발을 `>= limit` 로 건너뛰어 0명\n"
        "   교체하던 경계 버그(> limit 로 수정, 로비 ⚠뱃지·시트·마이팀 모든 경로 공통) · B2 자동\n"
        "   로테이션 ON이면 startMatch 공통에서 자동 교체 후 lowxi 시트 없이 바로 킥오프(noLowXi) ·\n"
        "   B3 js/i18n.js 503 시 i18n-dict.js PATT 크래시 + DS.I18N.t 무가드 호출 → 한국어 폴백으로\n"
        "   정상 부팅(이후 renderHeader lang 가드) + 중요 스크립트 실패 시 부팅 가드([다시 불러오기]·\n"
        "   1회 자동 새로고침) · B4 시즌 종료 상태 킥오프 → 결산/시상식 열기, 공식전 화면에\n"
        "   [새 시즌 시작] 카드 · B6 정원 18/18 시트 이적료가 구단 할인(fromId)을 빼고 보이던 것 수정 ·\n"
        "   B8 하프타임 패널이 안 뜨면 교체창 → 후반 자동 시작 폴백 · B9 보상형 광고 닫기 버튼\n"
        "   [닫기 · 보상 없음] + 안내 강조 · B10 유소년 졸업 버튼 고유 id/aria-label.\n"
        "   B5는 ②의 컨디션 완화로, B7은 코드 대조 결과 게임 버그 아님(FA컵 라운드 표기 정상).\n"
        "④ 미미 점검 — 2R·3R 비서 해금 1컷(onboardCutOpen)이 경기·하프타임(in-match) 중이면 열지 않고\n"
        "   보류(ONBOARD_CUT_PENDING) → 로비 복귀(renderHome)에서 노출 · 영문 `1 players` → `1 player`\n"
        "   (i18n-dict.js [^0-9] 경계 + 복수 패턴 lazy 로 11명/12명 자릿수 경계도 교정).\n\n"
        "검증: scripts/v210_check.py A~F 54 PASS / 0 FAIL(844×390) · scripts/v210_play.py 로컬 실플레이\n"
        "13 PASS / 0 FAIL(새 게임→창단→1R→로비 2R 해금 1컷→자동 로테이션 ON·컨디션 45 2R 무팝업 킥오프\n"
        "→완주 · 콘솔 0 · 404 0) · scripts/v210_season.py 38R A/B. 세이브 필드 추가 없음.\n"
    )


MSG = os.environ.get('MSG') or default_msg()

DOCS = os.environ.get('PUSH_DOCS') == '1'
FILES = [
    'index.html',
    'sw.js',
    'manifest.webmanifest',
    'js/game.js',
    'js/data.js',
    'js/i18n-dict.js',
    'js/iap.js',
    'scripts/v210_season.py',
    'scripts/v210_check.py',
    'scripts/v210_play.py',
    'scripts/v210_push.py',
]
if DOCS:
    FILES = ['HANDOFF.md', 'scripts/v210_season.py', 'scripts/v210_check.py', 'scripts/v210_play.py', 'scripts/v210_live.py',
             'scripts/v210_push.py', 'probe210.py', 'probe210b.py', 'probe210c.py', 'probe210d.py']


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
