#!/usr/bin/env python3
"""v88 배포 — GitHub Git Data API 로 blob→tree→commit→ref (fast-forward).

git push 가 HTTP 413 으로 막히는 환경이라 Data API 를 쓴다(v42~v86 동일 방식).

사용:
  python3 scripts/v88_push.py
  MSG='...' python3 scripts/v88_push.py
  ONLY=preview/v88 python3 scripts/v88_push.py     # 스크린샷만 추가 커밋
  FILES='index.html,sw.js' python3 scripts/v88_push.py
"""
import base64, json, os, subprocess

REPO = 'hojin8811-dev/Dot-soccer'
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BRANCH = 'main'
MSG = os.environ.get('MSG') or (
    "feat(v88): 전체 밸런스 패치 — 전력 산정 대칭(P0) · 컨디션/30대 노화/AI 성장(P1) · 주급/상금/시상식/유소년(P2) "
    "① P0 전력 산정: buildMatchCfg awayPower = squadRawAvg → squadPower(awayPlayers, awayFormation) — 우리 teamPower()와 같은 잣대 "
    "(v87은 우리만 적성·정포지션·롤·케미·감독 보정이 들어가 매 경기 +12~13 무상 이득). PvP만 상대 스냅샷 power 유지. "
    "표시 전력도 effPowOf = strength + 8(AI_EFF_BONUS, 원정 스쿼드 실전 전력−평균 OVR 실측 39팀 7.7~8.6·평균 8.13)로 통일 — 엔진 awayPower == squadPower 39팀 오차 0 · 표시 오차 평균 0.42 "
    "② P1 컨디션: 드링크 600→1,200 · 무료 휴식 +7→+4(게이트를 자동으로 넘겨주지 않음, 자금 0+게이트 미달일 때만 소프트락 방지) · 게이트 25→40 · 폼 하한 0.84→0.78 "
    "③ P1 30대 노화: veteranSeasonAging 30~34 스피드/파워 각 -1 고정(OVR -4) · 35+ 각 -2(OVR -8, 최악 -10→-8) · 지구력/몸싸움 확률 0.35/0.15 "
    "④ P1 AI 성장: lgGrowBoost(gap, prevDiv, stars, smash) — 격차 5점 초과분 3당 +1 최대 +6(기존 5당 +1·최대 +3) · 우리 리그 상위 8팀 min(5, boost) → 총 최대 +6 "
    "⑤ P2 경제: DS.wageOf OVR 70+ ×1.5 · 1부 상금 1위 35,000→22,000(16,000+6,000)·20위 2,400 · 2부 8,800~1,300 · 시상식 전관왕 14,900→6,050 · 유소년 코칭 420→900 "
    "⑥ 유소년(호진님 확정): 잠재 79~92(은68/금27/레전드5%) 그대로 유지 · 인테이크/미육성 승격 시작 OVR 55~62(DS.capYouthStartOvr, 코칭으로 키운 성장은 인정) "
    "⑦ 시즌 시뮬(같은 세이브·같은 정책·38R+컵): 1부 81점 1위 → 70점 4위 · 득실 64:15 → 52:26 · 2부 표본 2.36 → 2.21 승점/경기 · "
    "경기 순액 +31,722 → +3,518 · 시즌 전환 +54,300 → +27,750 · 시즌 총 증감 +94,422 → +36,068 "
    "⑧ scripts/v88_check.py 전 항목 PASS(ver·power·cond·aging·aigrow·econ·youth·regress, 콘솔/페이지/HTTP 오류 0) + v87 회귀(은퇴 33세·이적시장 창·컨디션 -8~-12·실제 1경기) "
    "· 844×390 스크린샷 preview/v88 · ?v=88&b=91")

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
        'js/game.js', 'js/data.js', 'js/match.js', 'css/style.css',
        'HANDOFF.md', 'README.md',
        'scripts/v88_check.py', 'scripts/v88_push.py',
    ]
    SHOT_DIR = os.path.join(ROOT, 'preview', 'v88')
    if os.path.isdir(SHOT_DIR):
        SHOTS = [f for f in sorted(os.listdir(SHOT_DIR)) if f.endswith('.png') and not f.startswith('_')]
        FILES += ['preview/v88/' + f for f in SHOTS]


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
