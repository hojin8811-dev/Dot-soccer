#!/usr/bin/env python3
"""v208 배포 — GitHub Git Data API 로 blob→tree→commit→ref.
origin/main 최신(v207 558d9db0) 위에 v208 변경 파일만 얹는다.

  python3 scripts/v208_push.py                 # 본체 커밋
  PUSH_DOCS=1 python3 scripts/v208_push.py     # HANDOFF 커밋
"""
import base64, json, os, subprocess

REPO = 'hojin8811-dev/Dot-soccer'
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BRANCH = 'main'
CACHE = os.path.join(ROOT, 'blobs_v208.json')


def default_msg():
    return (
        "feat(v208): 오픈 준비 — 관리자 모드 완전 잠금 · 구단 상점 공개(IAP_PUBLIC) · 결제 안전장치 · 상점 6개 언어\n\n"
        "호진님 지시(2026-12-17): \"관리자모드 없애고 상점열어서 오픈준비\".\n"
        "① 관리자 모드 잠금 — ?admin=1 · ?unlock=1 · 구단 로고 5연타 · DS.game.admin.set(true) 어느 길로도\n"
        "   켜지지 않는다(ADMIN_LOCKED). 옛 세이브 S.admin.on 은 화면이 그려질 때 회수.\n"
        "   관리자 전용 UI(🔧 관리자 칩 · ⏭ 스킵 · 전체 해금 · 테스트 상점 안내)는 마크업째 제거.\n"
        "② 상점 공개 — IAP_PUBLIC = true. 모든 유저에게 헤더 [상점] → 구단 상점 5탭. 배지 '정식 오픈'.\n"
        "③ 결제 안전장치 — 스토어 브리지(AndroidBilling · Play TWA)가 없으면 유료 상품을 절대 지급하지 않는다.\n"
        "   예전 IAP_TEST 의 0.55초 '테스트 결제 성공' 시뮬레이션이 공짜 지급 구멍이었다 → Bridge.purchase 를\n"
        "   no_bridge 로 끝내고, askBuy/doBuy/restore 이중 가드 + 안내 토스트(7개 언어).\n"
        "   실결제 경로(가짜 AndroidBilling) 는 그대로 동작 — 결제 확인 → 지급 5,000 금화 확인.\n"
        "④ 상점 다국어 — 문장 중간 <b> 를 걷어내고 문장을 통째로 번역(6개 언어 손번역).\n"
        "   비서 이름·직함·탭 이름·금화 표기까지 사전 보강 → 상점 로마자 잔재 0(선수 이름 제외).\n"
        "   비서 카드 이름·직함/구단주 팩 설명 잘림 0px(css/v208.css).\n"
        "⑤ 유저 화면 테스트·관리자 문구 0 — '테스트 광고' 문구·(테스트 결제) 토스트 제거.\n\n"
        "검증 scripts/v208_check.py: A 30 · B 11 · C 8 · D 15 · E 2(7개 언어×5탭) · F 2 · G 6 = 74 PASS / 0 FAIL\n"
        "(844×390 리그 1라운드 완주 1:0 · 콘솔 0 · 404 0).\n"
    )


MSG = os.environ.get('MSG') or default_msg()

DOCS = os.environ.get('PUSH_DOCS') == '1'
FILES = [
    'index.html',
    'sw.js',
    'manifest.webmanifest',
    'js/game.js',
    'js/iap.js',
    'css/v208.css',
    'js/i18n/v208-tags.js',
    'scripts/v208_check.py',
    'scripts/v208_live.py',
    'scripts/v208_push.py',
]
if DOCS:
    FILES = ['HANDOFF.md', 'scripts/v208_live.py', 'scripts/v208_live_match.py', 'scripts/v208_check.py', 'scripts/v208_push.py']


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
