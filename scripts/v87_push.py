#!/usr/bin/env python3
"""v87 배포 — GitHub Git Data API 로 blob→tree→commit→ref (fast-forward).

git push 가 HTTP 413 으로 막히는 환경이라 Data API 를 쓴다(v42~v86 동일 방식).

사용:
  python3 scripts/v87_push.py
  MSG='...' python3 scripts/v87_push.py
  ONLY=preview/v87 python3 scripts/v87_push.py     # 스크린샷만 추가 커밋
  FILES='index.html,sw.js' python3 scripts/v87_push.py
"""
import base64, json, os, subprocess

REPO = 'hojin8811-dev/Dot-soccer'
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BRANCH = 'main'
MSG = os.environ.get('MSG') or (
    "feat(v87): 은퇴 제시 33세(연차 무관) · 이적시장 개장 기간(1~4R·19~22R, 그 외 마감) · 컨디션 경기당 순 -8~-12 "
    "① 은퇴 제시 기준: retireCandidates()의 (p.age||0) >= 32 → >= 33. 33세 이상이면 영입·초기 배치 선수 포함 연차(years) 무관하게 은퇴식 가능, "
    "30~32세는 종전대로 우리 구단 5시즌 이상 프랜차이즈만. 안내 문구 32세 이상 → 33세 이상 3곳(9637·9684·10548행) + HANDOFF/README "
    "② 이적시장 개장 기간: MKT_WINDOWS — 여름 1~4R · 겨울 19~22R만 개장, 5~18R·23~38R은 마감(지금 치르는 라운드 = S.round+1 기준). "
    "매물은 창 단위(season_summer / season_winter)로 한 번만 생성해 4라운드 동안 유지(ensureMarket, t.window) — 매 경기 갈아치우던 동작 제거. "
    "marketRoundTick()이 개장 기간 리그 라운드마다 내 매물 55% 매각 판정. "
    "마감에는 영입·협상·내놓기·지금 갱신 잠금(doSignListing/doNegotiate/doListPlayer/mktrefresh + disabled), 즉시 방출·스쿼드 관리·유소년 훈련은 유지 "
    "③ 마감 UI: 이적시장 카드 [개장]/[마감] 칩 · mktTimerHTML 개장(여름 이적시장 1~4R · 이번 창 매물 n/8 · 마감까지 N라운드) / "
    "마감(🔒 이적시장 마감 · 겨울 이적시장 19R 개장 · D-N라운드, 시즌 막바지는 다음 시즌 여름 1R) · 로비 [이적시장] 타일 상태 문구 · 새 시즌 전환에서 여름 창 자동 개장 "
    "④ 컨디션 밸런스: 경기 소모 irange(6,10) → irange(12,16), 메디컬룸 Lv.2 회복 lv*7(14) → lv*2(4) — 경기당 순 +4~+8 상승하던 것을 순 -8~-12로(20경기 실측 평균 -10) "
    "· 안내 문구 '경기 1회당 -12~16 · 메디컬룸 회복 +4 (경기당 순 -8~-12)' "
    "· scripts/v87_check.py 72/72 (ver 15 · retire 12 · market 32 · cond 6 · smoke 6 · 오류 0) · 844×390 스크린샷 preview/v87 "
    "· ?v=87&b=90")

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
        'js/game.js', 'js/data.js', 'css/style.css',
        'HANDOFF.md', 'README.md',
        'scripts/v87_check.py', 'scripts/v87_push.py',
    ]
    SHOT_DIR = os.path.join(ROOT, 'preview', 'v87')
    if os.path.isdir(SHOT_DIR):
        SHOTS = [f for f in sorted(os.listdir(SHOT_DIR)) if f.endswith('.png') and not f.startswith('_')]
        FILES += ['preview/v87/' + f for f in SHOTS]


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
