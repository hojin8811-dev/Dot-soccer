#!/usr/bin/env python3
"""v207 배포 — GitHub Git Data API 로 blob→tree→commit→ref.
origin/main 최신(v206 4e08ff5a) 위에 v207 변경 파일만 얹는다.

  python3 scripts/v207_push.py                 # 본체 커밋
  PUSH_DOCS=1 python3 scripts/v207_push.py     # HANDOFF 커밋
"""
import base64, json, os, subprocess

REPO = 'hojin8811-dev/Dot-soccer'
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BRANCH = 'main'
CACHE = os.path.join(ROOT, 'blobs_v207.json')


def default_msg():
    return (
        "fix(v207): 로테이션 반영(P0)·결과서 닫기 가림·스카우트 전술 실연동·김다정/차유나 조정·폭죽 900원·쿠폰 정리\n\n"
        "호진님 지시 6건.\n"
        "① \"로테이션을 눌러도 결과가 반영이 안되는거 같은데?\" — condrotate 가 시트만 다시 그려\n"
        "   로비 컨디션·선발 표시가 옛 값으로 남았고, 가드가 롤백할 때 S.condition 만 바뀐 채\n"
        "   선발은 되돌아가는 모순이 있었다. renderAll() + syncTeamCond() 재계산 +\n"
        "   벤치 자리 1:1 스왑(재편성 폐기) + 가드 실패 시 교체 0 반환.\n"
        "② 결과서(경기 결과)의 [닫기 ✕]를 비서 무대(#m-sec, z58)가 덮어 터치가 막혔다 →\n"
        "   모달이 열린 동안만 body.sec-modal 로 #modal z60 · #m-sec z36 (닫으면 원복).\n"
        "③ 스카우트 ⚡ 전술 적용: 우리 포메이션 고정값만 비교해 '뒷공간 침투' 추천이 떠도\n"
        "   지시는 그대로인데 ✓ 적용됨이 켜졌다 → 상대 약점 축(DS.matchupOf main)으로 지시 4축을\n"
        "   세팅하고 그 축의 전술 카드를 보유 중이면 덱에 자동 편성(미보유면 지시만).\n"
        "④ \"김다정 차유나 가격내렸으니 능력조정\" → 공통 +5% + 개성 1줄(훈련 +8% / 팬 +12%).\n"
        "⑤ \"황금불꽃 오로라도 과금으로하고 쿠폰으로 1시즌 선물로 주자\" · \"스킨 900 원이야\" →\n"
        "   기본 폭죽 basic 1종만 무료, 황금 불꽃·오로라 각 900원, 황금 불꽃은 1시즌 체험권(시즌 전환 만료).\n"
        "⑥ \"쿠폰 다 빼놔\" → 등록 모달의 공개 카드 4종 제거(코드 직접 입력만),\n"
        "   배포용 4종 구현: GOLDFIRE1 · DRINKPACK3 · GOLDBOOST1000 · STYLECARD1 (구단당 1회).\n\n"
        "검증 scripts/v207_check.py: A 33 · B 5 · C 9 · D 5 · E 13 · F 7 · G 11 · H 5 = 92 PASS / 0 FAIL\n"
        "(844×390 리그 1라운드 완주 2:0 슈팅 8:3 · 콘솔 0 · 404 0).\n"
    )


MSG = os.environ.get('MSG') or default_msg()

DOCS = os.environ.get('PUSH_DOCS') == '1'
FILES = [
    'index.html',
    'sw.js',
    'manifest.webmanifest',
    'js/game.js',
    'js/v107.js',
    'js/data.js',
    'js/match.js',
    'js/iap.js',
    'js/i18n/v207-tags.js',
    'css/v207.css',
    'scripts/v207_check.py',
    'scripts/v207_smoke.py',
    'scripts/v207_probe.py',
    'scripts/v207_probe_cond.py',
    'scripts/v207_probe_tac.py',
    'scripts/v207_probe_i18n.py',
    'scripts/v207_probe_pass.py',
    'scripts/v207_probe_purge.py',
    'scripts/v207_live.py',
    'scripts/v207_push.py',
]
if DOCS:
    FILES = ['HANDOFF.md', 'scripts/v207_live.py']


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
