#!/usr/bin/env python3
"""v94 배포 — GitHub Git Data API 로 blob→tree→commit→ref (fast-forward).

git push 가 HTTP 413 으로 막히는 환경이라 Data API 를 쓴다(v42~v94 동일 방식).

사용:
  python3 scripts/v94_push.py
  MSG='...' python3 scripts/v94_push.py
  ONLY=preview/v94 python3 scripts/v94_push.py     # 스크린샷만 추가 커밋
  FILES='index.html,sw.js' python3 scripts/v94_push.py
"""
import base64, json, os, subprocess

REPO = 'hojin8811-dev/Dot-soccer'
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BRANCH = 'main'
MSG = os.environ.get('MSG') or (
    "feat(v94): 테스트용 관리자 전용 구단 상점 · 인앱결제(IAP) 구조 "
    "① 노출 제어: js/iap.js IAP_PUBLIC=false — 관리자 모드(로고 5연타 · ?admin=1)에서만 상점 버튼/모달. 일반 모드 0(비서실 버튼·가격 표기·잠긴 카드 연결 전부 없음) "
    "② 상품표(확정 상품만 · 확률형 뽑기 0): 스페셜 비서 10명 단품 1,900원(DS.SECRETARIES 1:1) · 세이브 슬롯 2~5 1,900원/슬롯(1번 무료) · 감독 편의 패스 3,900원 · 구단주 응원 팩 1,900원(1회) · 광고 제거 패스 3,900원 "
    "③ 상점 UI(#m-iap): 에메랄드 나이트 글래스 + 골드 · 탭 스페셜 비서/편의·패스/구단·슬롯 · 844×390 10명 한 화면 · 740×360·915×412 넘침 0 · 결제 확인 시트 · Esc/✕ · 구매 복원 "
    "④ 결제 브리지(Bridge): Android WebView window.AndroidBilling(purchase/restore·DS_IAP_RESULT) · TWA getDigitalGoodsService(listPurchases) · 테스트 결제(실제 청구 0) "
    "⑤ 권한은 세이브와 분리(localStorage dot-soccer-iap-v1) — 슬롯 전환·게임 초기화에도 유지, iapApply() 가 비서 해금·지원금을 세이브에 반영 "
    "⑥ 감독 편의 패스: 친선·S매치·챌린지·타워 + 전력 6 이상 약한 리그 상대 [⏭ 빠른 진행](실제 엔진 90분) · 전술 프리셋 1→3칸 "
    "⑦ 구단주 팩: 👑 구단주 뱃지 · 전용 엠블럼 laurel(월계관) · 전용 유니폼 색 2종 · 지원금 3,000(세이브당 1회) "
    "⑧ 광고 훅: 리그 3경기마다 5초 스킵 전면 광고(테스트 광고 표기 · AndroidAds 브리지) · 패스 보유 시 0 "
    "⑨ 세이브 슬롯: ACTIVE_SLOT 포인터로 갈아타 슬롯끼리 덮이지 않음(SAVE_LOCK 으로 이탈 자동 저장 차단) "
    "⑩ scripts/v94_check.py ver gate shop buy slots ad quick regress ui PASS(콘솔/페이지/HTTP 오류 0 · 90분 완주 60초) · preview/v94 · ?v=94&b=97")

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
        'js/iap.js', 'js/game.js', 'js/data.js', 'css/style.css',
        'HANDOFF.md', 'README.md',
        'scripts/v94_check.py', 'scripts/v94_push.py',
    ]
    SHOT_DIR = os.path.join(ROOT, 'preview', 'v94')
    if os.path.isdir(SHOT_DIR):
        SHOTS = [f for f in sorted(os.listdir(SHOT_DIR)) if f.endswith('.png') and not f.startswith('_')]
        FILES += ['preview/v94/' + f for f in SHOTS]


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
