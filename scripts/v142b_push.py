#!/usr/bin/env python3
"""v142b 배포 — GitHub Git Data API 로 blob→tree→commit→ref (fast-forward).
   git push 가 HTTP 413 으로 막히는 환경이라 Data API 를 쓴다(v42~v142 동일 방식).

사용:
  python3 scripts/v142b_push.py                 # 코드 + 스크립트
  FILES='index.html,sw.js' python3 scripts/v142b_push.py
  MSG='docs(v142b) …' FILES='HANDOFF.md' python3 scripts/v142b_push.py
"""
import base64, json, os, subprocess

REPO = 'hojin8811-dev/Dot-soccer'
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BRANCH = 'main'
MSG = os.environ.get('MSG') or (
    "feat(v142b): 유저용 문구 · 관리자용 문구 전수 분리 — 버전코드·테스트·내부 어휘 유저 화면에서 제거\n"
    "① 전수 조사 3겹 — v142b_scan.py(문자열 리터럴 546건 토큰 필터) · v142b_audit.py(844×390 런타임 덤프: 홈·마이팀·클럽·S매치·경기 + 백과 6탭·비서실·우편/공지·선수·감독·명전·은퇴·광고 + 관리자 상점 5탭) · "
    "v142b_crawl.py(12개 건물 시트).\n"
    "② 유저용으로 바꿈 — 문서 제목·메타 7개 언어: '꼬마일레븐 FC v141 — 신규 여성 비서 2종(…) · 8대 장면 일러스트(…) · 7개 언어' → '꼬마일레븐 FC — 축구 구단 경영 RPG' (index.html title/description 의 'DS.Mail 구조'·'zh-TW 번역 버그 수정', manifest 의 'v141b — …' 도 삭제) · "
    "공지 3건 '(v142)'·'v141e'·'v141' 삭제 · 백과사전 (v134)(v133)v128 v131 v53 v106 v141 전부 삭제, '옛 6버튼 콤보는 v106에서 정리'→'5개 코스 중에서 고릅니다', '(예전 9초 삭제)'·'판정식 구조는 그대로' 삭제, '세이브 원본'→'다음 경기에는 원래 능력치로', '경기 페이로드'→'경기 능력치', "
    "'서버 URL을 넣으면 오프라인 상대'→'온라인 서버가 연결되면 실시간 광장, 지금은 연습 상대' · 비서실 '스페셜 13명은 준비 중'→'스페셜 13명' · 상점 'Play 광고 브리지(AndroidAds.setAdsRemoved)'→'게임을 다시 열어도 광고가 나오지 않습니다', '가짜 점수가 아니라'→'실제 경기 엔진으로' · "
    "광고 시트(일반) '테스트 광고'→'광고를 끝까지 보면 보상' · 광장 '오프라인 목'→'연습 모드' · WIP 안내 '테스트 기간 개편/세이브 정리'→'업데이트 안내/구단을 새로 시작합니다' · 토스트 v53·v106 삭제 · 세이브 로그 v46/v39/v102 삭제 · '세이브가 손상되었습니다'→'저장된 구단을 불러오지 못했습니다'.\n"
    "③ 관리자용 유지 — 관리자 칩·스킵 툴팁, 상점 '테스트 기간 · 관리자 전용'(IAP_PUBLIC=false 인 동안 관리자만), Bridge.kind()==='test' 일 때만 뜨는 '테스트 결제' 안내, 테스트 광고 모달, 서버 URL 시트(관리자 전용으로 숨김 → 시트 제목 '… (관리자)'), ?admin=1, QA 훅.\n"
    "④ 7개 언어 — v142 사전 6개 재생성(공지 5문장 새 키, 55키 유지) + 신규 v142b-{en,ja,zhtw,vi,es,pt}.js 3키(비서실 요약·상점 비서 안내·' · 신규 2명 '). en '📬 Mailbox and notices are open' · zh-TW '📬 信箱與公告已開放', 바뀐 4문장 한글 잔여 0.\n"
    "검증 v142b_check.py 32/32 · v142_check.py 55/55 · v141e_check 50/51(버전 문자열만) · v141b 28/28 · ?v=142&b=163 · SW dot-soccer-v142b-20261210-1"
)

FILES = [
    'index.html', 'manifest.webmanifest', 'sw.js', 'HANDOFF.md',
    'js/game.js', 'js/v142.js', 'js/iap.js', 'js/i18n.js',
    'js/i18n/v142-en.js', 'js/i18n/v142-ja.js', 'js/i18n/v142-zhtw.js',
    'js/i18n/v142-vi.js', 'js/i18n/v142-es.js', 'js/i18n/v142-pt.js',
    'js/i18n/v142b-en.js', 'js/i18n/v142b-ja.js', 'js/i18n/v142b-zhtw.js',
    'js/i18n/v142b-vi.js', 'js/i18n/v142b-es.js', 'js/i18n/v142b-pt.js',
    'scripts/v142_i18n.py', 'scripts/v142_check.py',
    'scripts/v142b_i18n.py', 'scripts/v142b_scan.py', 'scripts/v142b_audit.py',
    'scripts/v142b_crawl.py', 'scripts/v142b_check.py', 'scripts/v142b_push.py',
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
