#!/usr/bin/env python3
"""v120 배포 — GitHub Git Data API 로 blob→tree→commit→ref (fast-forward).

git push 가 HTTP 413 으로 막히는 환경이라 Data API 를 쓴다(v42~v119 동일 방식).

사용:
  python3 scripts/v120_push.py
  FILES='index.html,sw.js' python3 scripts/v120_push.py
"""
import base64, json, os, subprocess

REPO = 'hojin8811-dev/Dot-soccer'
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BRANCH = 'main'
MSG = os.environ.get('MSG') or (
    "feat(v120): 에메랄드 데이 톤 업그레이드 — 먹색 바탕을 산뜻한 에메랄드로 · 카드/건물 그림 밝기 · 저대비 보정 + 게임 초기화 버그 수정 "
    "① 바탕 body #061a16→#0a3d2d · #app 라디얼 #2b8a68→#0a402f · 상단 바·왼쪽 2.5D 독도 미드 에메랄드(앤틱 골드 정체성 유지) "
    "② 화면 카드 rgba(21,58,47)→rgba(43,128,98) · 모달 시트 #1a6249→#114a38 · 칩·버튼·입력칸 동일 톤 "
    "③ 건물 일러스트 brightness(1.24) saturate(1.12) + 카드 바탕을 그림 바탕색에 맞춰 크롭 경계 제거 + 발치 발광 "
    "④ 로비 히어로/타일 brightness(1.20) · 그늘 완화 · 구단 정보 바 톤 "
    "⑤ 가독성 — 보조 글자 152곳(#93b3a4→#c4e0d1)·반투명 흰글자 161곳 알파 상향 + 칩·상태배지·3축칩·?도움말·활성탭·mtag 개별 보정 "
    "⑥ 게임 초기화 — window.confirm 이 WebView/인앱 브라우저에서 false 를 돌려줘 버튼이 먹통이던 것 → 앱 안 확인 시트(취소/초기화)로 교체, "
    "초기화 뒤 사무국 창 닫고 홈 탭 + 창단 화면 재개(예전엔 모달이 열린 채라 창단식이 안 떴다), 취소는 사무국 복귀 "
    "검증 scripts/v120_check.py 81/81 PASS(로컬) · 5탭 평균 휘도 홈 50→76·클럽 40→65·먹색 36.6%→7.5% · 대비 4.5:1 미만 0 · 초기화 실클릭 8항목 "
    "경기 엔진·세이브 형식·인앱결제·i18n 키 무변경 · ?v=120&b=135 · SW dot-soccer-v120-20261208-1")

FILES = [
    'index.html', 'manifest.webmanifest', 'sw.js',
    'css/style.css', 'css/v114.css', 'css/v120.css',
    'js/game.js', 'js/i18n.js',
    'HANDOFF.md',
    'scripts/v120_check.py', 'scripts/v120_push.py',
]
d = 'preview/v120'
SHOT_DIR = os.path.join(ROOT, d)
if os.path.isdir(SHOT_DIR):
    FILES += [d + '/' + f for f in sorted(os.listdir(SHOT_DIR)) if f.endswith('.png') and not f.startswith('_')]

only = os.environ.get('ONLY')
if only:
    FILES = [f for f in FILES if f.startswith(only)]
fl = os.environ.get('FILES')
if fl:
    FILES = [x.strip() for x in fl.split(',') if x.strip()]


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
    cm = gh(['repos/%s/git/commits' % REPO, '-X', 'POST'], {
        'message': MSG, 'tree': nt['sha'], 'parents': [head],
    })
    print('commit', cm['sha'])
    gh(['repos/%s/git/refs/heads/%s' % (REPO, BRANCH), '-X', 'PATCH'], {'sha': cm['sha'], 'force': False})
    print('pushed', cm['sha'])


if __name__ == '__main__':
    main()
