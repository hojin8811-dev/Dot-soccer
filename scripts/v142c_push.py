#!/usr/bin/env python3
"""v142c 배포 — GitHub Git Data API 로 blob→tree→commit→ref (fast-forward).
   git push 가 HTTP 413 으로 막히는 환경이라 Data API 를 쓴다(v42~v142 동일 방식).

사용:
  python3 scripts/v142c_push.py                  # 코드 + 스크립트 + HANDOFF
  FILES='index.html,sw.js' python3 scripts/v142c_push.py
  MSG='docs(v142c) …' FILES='HANDOFF.md' python3 scripts/v142c_push.py
"""
import base64, json, os, subprocess

REPO = 'hojin8811-dev/Dot-soccer'
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BRANCH = 'main'
MSG = os.environ.get('MSG') or (
    "feat(v142c): QA 결함 8건 수정 + 6개 외국어 로마자 폴백 전수 해결 — v142b 라이브 전수조사(클릭 300여 회) 결과 반영\n"
    "① 설명 불일치 3건 — ㉠ 백과 '비서 보유 누적 보너스' 전지 11명 +22% → secPremiumCount()·SEC_OWN_PER 로 계산한 13명 +26%(비서 수가 늘어도 자동) "
    "㉡ 백과 'S매치' 전력 60~88 → 68~96(아레나 카드 표기 SM_THEMES+AI_EFF_BONUS 8 과 일치) ㉢ 유소년 카드·명부 배지 ×1.4 → ×1.38(YOUTH_EXP_MULT.toFixed(2)).\n"
    "② UI·기능 결함 5건 — ㉠ ?admin=1 새 설치: ensureAdmin() 이 ADMIN_URL 을 직접 읽어 창단이 새 세이브를 만들어도 admin.on()·🛒 상점 칩·IAP.visible() ON "
    "㉡ 경기 '나가기' window.confirm() → 앱 안 확인 시트 #m-exit(계속하기/나가기 · 일시정지·복귀 · 하프타임 패널이 다시 그려도 유지) "
    "㉢ 감독실 '주력 포메이션' 적용 중 = disabled + '✓ 주력 포메이션 · 적용 중' + 흐림 + 이유 한 줄, MP 부족 교환 버튼에 'MP 부족' 꼬리표·툴팁 "
    "㉣ 토스트를 상단 바(54px) 아래로 내려 금화·팬·우편함 칩을 가리지 않게 + 💸 주급 % 칩 title·누르면 주급 비율 안내 시트 "
    "㉤ 관리자 모드 ON 에서 로고 3연타 문구 '일반 모드까지 N번'.\n"
    "③ 6개 외국어(en·ja·zh-TW·vi·es·pt) 로마자 폴백 — 화면 순회(romanizeText 훅) + 정적 리터럴 5,012건 + 6개 언어 실측 3겹으로 모아 "
    "js/i18n/v142c-{en,ja,zhtw,vi,es,pt}.js(각 5,089키 + 패턴 22) 생성. 엔진 보강 2건 — 자리표시자뿐인 패턴 가드 완화(1위·3명이 로마자로 떨어지던 문제), "
    "붙여 쓴 가운뎃점 분해(타겟맨·폴스 나인·메짤라). CSS content:'승점 ' (v123 ::before)도 언어별로.\n"
    "검증 v142c_check.py 31/31 · 6개 언어 실측 로마자 폴백 0(이름 제외)·한글 잔여 0·오류 0 · v142_check 55/55 · v142b_check 32/32 · ?v=142&b=164 · SW dot-soccer-v142c-20261210-1"
)

FILES = [
    'HANDOFF.md', 'index.html', 'sw.js', 'css/v142c.css',
    'js/game.js', 'js/i18n.js', 'js/i18n-dict.js',
    'js/i18n/v142c-en.js', 'js/i18n/v142c-ja.js', 'js/i18n/v142c-zhtw.js',
    'js/i18n/v142c-vi.js', 'js/i18n/v142c-es.js', 'js/i18n/v142c-pt.js',
    'scripts/v142c_miss.py', 'scripts/v142c_static.py', 'scripts/v142c_i18n.py',
    'scripts/v142c_absorb.py', 'scripts/v142c_i18n_check.py', 'scripts/v142c_check.py',
    'scripts/v142c_shots.py', 'scripts/v142c_push.py',
    'scripts/v142_check.py', 'scripts/v142b_check.py',
]
FL = os.environ.get('FILES')
if FL:
    FILES = [x.strip() for x in FL.split(',') if x.strip()]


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
