#!/usr/bin/env python3
"""v96b 배포 — GitHub Git Data API 로 blob→tree→commit→ref (fast-forward).

git push 가 HTTP 413 으로 막히는 환경이라 Data API 를 쓴다(v42~v96b 동일 방식).

사용:
  python3 scripts/v96b_push.py                 # 코드 + 하네스 + 캡처
  MSG='docs(v96b): ...' FILES='HANDOFF.md,README.md' python3 scripts/v96b_push.py
"""
import base64, json, os, subprocess

REPO = 'hojin8811-dev/Dot-soccer'
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BRANCH = 'main'
MSG = os.environ.get('MSG') or (
    "feat(v96b): 모달 다크 에메랄드 통일 · 닫기 터치 44px · 시즌 중복 지급 방지 — 새 컨텐츠 없이 다듬기만 "
    "① 모달 다크 통일: v94c가 결과서·선수 상세 등 .sheet 모달만 종이/크림(#fbf9f2)으로 남겨 본체와 톤이 어긋나고 흰 부품이 눈부시게 떠 보이던 것을, "
    "#modal .sheet 에 다크 에메랄드 변수 재정의(--card #102f28 · --card2 #143a31 · --card3 #1b463b · --ink #eaf6dd · --ink2 #b6cfbf · --ink3 #93b3a4 · --line rgba(200,241,105,.16)) + "
    "하드코딩 크림 부품 40여 종(.x · .btn · .chip · .kpi · .bar · .bk-tie · .sec-item · .potg · .gk-chip · .evo-chip · .st3/.growth/.set-g · .pd-story · .fm-box · .pc-box · .sl-role · .gb-tab · .axchip/.axcard/.axeq · .staff-pick · .rs-row · .dstate · .lg-kpi · .rs-vet · .ha-ph · input 등) 개별 보정으로 본체와 같은 톤 · "
    "버튼 UA 기본 검정 글자 상속 차단(#modal .sheet button) · 인라인 색 칩은 brightness 필터로 색 구분 유지 "
    "② 가독성·터치: .sheet-head .x 26→34px·min-width 44px·::after inset -6px(터치 46px, 삼국지 기준) · #modal .tiny 10→10.5px · "
    "실측 대비 점검에서 남은 저대비(포지션 잠금 안내 · 성장 보상 줄 · 특기/성향 줄 · .pd-rows 라벨 · .apt-note · .pc-lock) 보정 — 13종 모달 × 844×390/740×360에서 큰 밝은 블록 0 · 본문(9px 이상) 4.5:1 이상 · 가로 짤림 0 "
    "③ 치명 버그: newSeason() 이중 호출 — 시즌 종료가 아닌데 호출되면 시즌이 한 칸 더 넘어가고 상금·승격 보너스가 두 번 들어갔다(재현: 시즌 2→3 · 금화 28,700→30,500). "
    "S.seasonOver 가드 + 1500ms 중복 잠금(NEWSEASON_AT) + ensureSeasonReview null 가드 + newseason 핸들러 가드로 막고, 정상 시즌 전환은 그대로 "
    "④ 용어: '골드' → '금화' 2건 "
    "⑤ scripts/v96b_check.py 신규 205/205 PASS(tone 13종 모달×2해상도 173 · ver 22 · bug 6 · touch/text 27 · flows 6 · match 7 · sim 10) — "
    "회귀 v96 115/115 · v95 67/67 · v94c 170/170 · v94b 58/58 · v94 147/147 PASS(레거시 rd() shim에 ?v=96&b=103·dot-soccer-v96-20261205b 추가) "
    "⑥ ?v=96&b=103 · sw 캐시 dot-soccer-v96-20261205b · AD_ON=false · IAP_PUBLIC=false · V95.body=false · v96 중계 연출 그대로 · preview/v96b 캡처 28장")

ONLY = os.environ.get('ONLY')
EXPLICIT = os.environ.get('FILES')
if EXPLICIT:
    FILES = [x.strip() for x in EXPLICIT.split(',') if x.strip()]
elif ONLY:
    FILES = []
    SHOT_DIR = os.path.join(ROOT, ONLY)
    SHOTS = [f for f in sorted(os.listdir(SHOT_DIR)) if f.endswith('.png') and not f.startswith('_')]
    FILES += [ONLY + '/' + f for f in SHOTS]
else:
    FILES = [
        'index.html', 'manifest.webmanifest', 'sw.js',
        'css/style.css', 'js/game.js',
        'scripts/v96b_check.py', 'scripts/v96b_push.py',
        'scripts/v96_check.py', 'scripts/v95_check.py', 'scripts/v94c_check.py',
        'scripts/v94b_check.py', 'scripts/v94_check.py',
    ]
    d = 'preview/v96b'
    SHOT_DIR = os.path.join(ROOT, d)
    if os.path.isdir(SHOT_DIR):
        FILES += [d + '/' + f for f in sorted(os.listdir(SHOT_DIR)) if f.endswith('.png') and not f.startswith('_')]


def gh(args, payload=None):
    cmd = ['gh', 'api'] + args
    if payload is not None:
        p = subprocess.run(cmd + ['--input', '-'], input=json.dumps(payload),
                           capture_output=True, text=True)
    else:
        p = subprocess.run(cmd, capture_output=True, text=True)
    if p.returncode != 0:
        raise SystemExit('gh api failed: ' + p.stderr[:800])
    out = p.stdout.strip()
    return json.loads(out) if out else {}


def main():
    ref = gh(['repos/%s/git/ref/heads/%s' % (REPO, BRANCH)])
    head = ref['object']['sha']
    print('head', head)
    tree = []
    for rel in FILES:
        path = os.path.join(ROOT, rel)
        if not os.path.exists(path):
            raise SystemExit('missing ' + rel)
        with open(path, 'rb') as f:
            data = f.read()
        b = gh(['repos/%s/git/blobs' % REPO, '-X', 'POST'], {
            'content': base64.b64encode(data).decode('ascii'),
            'encoding': 'base64',
        })
        tree.append({'path': rel, 'mode': '100644', 'type': 'blob', 'sha': b['sha']})
        print(' blob', rel, len(data), b['sha'][:8])
    nt = gh(['repos/%s/git/trees' % REPO, '-X', 'POST'], {'base_tree': head, 'tree': tree})
    print('tree', nt['sha'])
    commit = gh(['repos/%s/git/commits' % REPO, '-X', 'POST'], {
        'message': MSG, 'tree': nt['sha'], 'parents': [head],
    })
    print('commit', commit['sha'])
    upd = gh(['repos/%s/git/refs/heads/%s' % (REPO, BRANCH), '-X', 'PATCH'],
             {'sha': commit['sha'], 'force': False})
    print('ref', upd['object']['sha'])


main()
