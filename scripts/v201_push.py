#!/usr/bin/env python3
"""v201 배포 — GitHub Git Data API 로 blob→tree→commit→ref.
origin/main 최신(6a69f2a6 · v200 docs) 위에 v201 변경 파일만 얹는다.

  python3 scripts/v201_push.py
"""
import base64, json, os, subprocess

REPO = 'hojin8811-dev/Dot-soccer'
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BRANCH = 'main'
CACHE = os.path.join(ROOT, 'blobs_v201.json')


def default_msg():
    return (
        "feat(v201): 벤치 카드 재배치(56px·컨디션 바/숫자 사진 위) · 로비 순위 줄 잘림 0 · 회복→자동로테이션→광고회복 정돈 · 2부 난이도/회복/경제 밸런스\n\n"
        "UI ① 마이팀 벤치 — 카드 45→56px, 인원 장부는 카드 줄 위 캡션으로(폭 확보), 컨디션 바(사진 아래 모서리)·숫자(사진 오른쪽 아래)로\n"
        "   이름과 완전 분리. 이름 잘림 0 · 이름/바/포지션 겹침 0px · 8장이면 가로 스크롤.\n"
        "UI ② 로비 `현재 2위 · 이기면 최대 1위` — 줄높이 1.35 · min-height 18px, 가로·세로 잘림 0px.\n"
        "UI ③ 로비 CTA 2열 그리드 — 오른쪽 열 = 회복 → 자동 로테이션 → 광고 회복(겹침 0 · x 동일), 왼쪽 열 = 킥오프 → 일정·순위·전술 덱 → 휴식.\n"
        "밸런스 ① 2부 상위 AI 상향 — 상위 2팀 want 76(표시 84) · 3~7위 73.5(표시 81.5) · 하위권은 그대로(리그가 평평해지면 1위 승점이 오히려 내려간다).\n"
        "밸런스 ② 회복 조임 — 무료 휴식 +8→+5 · 광고 회복 +10×3 → +7×2(DS.V106.adCondGain). 드링크(600원 +10)·비서 회복(+1~2)이 실제로 체감.\n"
        "밸런스 ③ 2부 경제 — 리그 수당 ×0.92 · 중계권 240→215 · 시즌 상금 6,600/800 · 준우승 1,000.\n\n"
        "검증 scripts/v201_check.py: A~F 49 PASS / 0 FAIL (844×390 실클릭 · 실경기 완주 · 콘솔 0 · 404 0).\n"
        "38R 실엔진 시즌 A/B(scripts/v201_season.py): 2위 승점 62 → 72 · 시즌 말 금화 7,411 → 316 · 평균 컨디션 66 → 51.\n"
        "리그 모델 400시즌(scripts/v201_d2cal3.py): AI 1위 68.2 → 71.8~72.8 · AI 2위 64.0 → 67.2~68.2.\n"
    )


MSG = os.environ.get('MSG') or default_msg()

FILES = [
    'index.html',
    'sw.js',
    'manifest.webmanifest',
    'js/game.js',
    'js/data.js',
    'js/iap.js',
    'css/v201.css',
    'js/i18n/v201-tags.js',
    'HANDOFF.md',
    'scripts/v201_check.py',
    'scripts/v201_season.py',
    'scripts/v201_mkstate.py',
    'scripts/v201_d2cal.py',
    'scripts/v201_d2cal2.py',
    'scripts/v201_d2cal3.py',
    'scripts/v201_live.py',
    'scripts/v201_push.py',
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
    want = os.environ.get('BASE_SHA', '6a69f2a6')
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
