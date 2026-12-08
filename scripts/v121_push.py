#!/usr/bin/env python3
"""v121 배포 — GitHub Git Data API 로 blob→tree→commit→ref (fast-forward).

git push 가 HTTP 413 으로 막히는 환경이라 Data API 를 쓴다(v42~v119 동일 방식).

사용:
  python3 scripts/v121_push.py
  FILES='index.html,sw.js' python3 scripts/v121_push.py
"""
import base64, json, os, subprocess

REPO = 'hojin8811-dev/Dot-soccer'
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BRANCH = 'main'
MSG = os.environ.get('MSG') or (
    "feat(v121): 전술판 선수 겹침 해소 · 선택상자(select) 가독성 · 비서 전신 브리핑(비주얼 노벨) (?v=121&b=136)\n\n"
    "호진 님 제보 3건: ① 마이팀 5-3-2W 에서 MF 가로 겹침(얼굴·MF 배지 가림) ② 훈련장 select 흰 배경+연한 글씨 ③ 경기 후 비서가 '창'이 아니라 전신으로 브리핑\n"
    "\n"
    "- 전술판 토큰 자동 배치: 얼굴+이름+배지 실제 상자를 재서 겹친 쌍만 밀어내고(완화 160회·제자리 당김), 남은 겹침은 전체 겹침 면적 최소 자리로 이동, "
    "sqPt 역변환으로 피치 안 유지, 필요하면 배율 0.95→0.86. 44개 포메이션 × 844×390·740×360 × ko/en 토큰 겹침 0(이전 103쌍)\n"
    "- 폼 컨트롤 다크 통일: select/input/textarea 배경 #0e3a2b·글씨 #f2faf6·골드 테두리 + appearance:none 골드 화살표, 훈련장 인라인 background:#fff 제거. "
    "5탭+건물 12창 흰 배경 0 · 대비 4.5:1 미만 0(tcbar 팀컬러 이름·lchip 숫자 보정)\n"
    "- 비서 전신 브리핑: 경기 후 보고를 하단 에메랄드+골드 대사창(이름표·직함·확인)으로, 인물은 화면 높이 80~100%. "
    "전신 컷 없는 스페셜 비서는 초상화를 금테 액자 대신 mask+비네트로 무대에 스며들게. data-cast 로 대사창이 인물을 비켜 잡는다\n"
    "- 토스트 한 줄(22px·9.5px·56%)로 축소 · en 초기화 시트·첫 경기 코치마크 번역(js/i18n/v121-en.js)\n"
    "검증 scripts/v121_check.py 로컬 110/110 PASS · 경기 엔진·세이브 형식·인앱결제·i18n 키 무변경 · SW dot-soccer-v121-20261208-1")

FILES = [
    'index.html', 'manifest.webmanifest', 'sw.js',
    'css/v121.css',
    'js/game.js', 'js/i18n.js', 'js/i18n/v121-en.js',
    'HANDOFF.md',
    'scripts/v121_check.py', 'scripts/v121_push.py',
]
d = 'preview/v121'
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
