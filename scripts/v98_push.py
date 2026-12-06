#!/usr/bin/env python3
"""v98 배포 — GitHub Git Data API 로 blob→tree→commit→ref (fast-forward).

git push 가 HTTP 413 으로 막히는 환경이라 Data API 를 쓴다(v42~v97 동일 방식).

사용:
  python3 scripts/v98_push.py                 # 코드 + 하네스 + 캡처
  ONLY=preview/v98 python3 scripts/v98_push.py
  FILES='index.html,sw.js' python3 scripts/v98_push.py
"""
import base64, json, os, subprocess

REPO = 'hojin8811-dev/Dot-soccer'
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BRANCH = 'main'
MSG = os.environ.get('MSG') or (
    "feat(v98): 반칙 사유·프리킥 거리 분기·세부 스탯 5종·컨디션 차등·선발 보존·전술 유지·포지션별 평점·은퇴 모아보기·경제 긴축·보상형 광고 2종 "
    "① 반칙을 경기당 6~12회로(태클 확률 + 압박 순간 판정) · 사유 8종(백태클·거친 태클·유니폼 잡기·핸드볼·위험한 차징·밀치기·발걸기·홀딩)를 상황 배너·말풍선·중계·경고/퇴장 카드에 함께 "
    "② 프리킥 거리 분기 — ≤36월드 수비벽+직접 감아차기 / 36~70 박스 크로스(헤더·세컨볼) / >70 짧은 재개 "
    "③ 세부 스탯 pas·drb·cro·phy·fin 을 패스(오차·차단 저항·첫 터치 흘림)·돌파·크로스(낙하점·경합 질)·지상·공중 경합·마무리에 1:1 연결 "
    "④ 승/무/패 컨디션 차등(-5~8 / -9~12 / -13~16) + 결과서 컨디션 줄 "
    "⑤ 방출·은퇴는 빈 슬롯만, 포메이션 변경은 선발 11명 유지(자동 배치는 버튼) "
    "⑥ 커스텀 전술 지시(터치 4항목·슬라이더 3개)가 킥오프·하프타임에 초기화되지 않음 "
    "⑦ 포지션별 평점 — GK 선방·클린시트 / DF 태클·차단·블록·클린시트 / MF 패스·키패스·탈취 (DF 7+ 0→16 · MF 0→12 · MOM GK5/DF2/MF2/FW1) "
    "⑧ 은퇴 대상 모아보기 + 원클릭/일괄 은퇴(11명 가드 · 전직 자동 배정 · 다크 대비 4.5:1) "
    "⑨ 경제 긴축 INCOME_K 0.65(경기·시즌·컵 상금) + 은퇴·고별전 금화 지급 삭제 "
    "⑩⑪ 하루 3회 보상형 광고 — 금화 1,500 / 컨디션 +20 (AndroidAds.showRewarded · 웹 5초 테스트 · 중단 미지급 · 자정 초기화, AD_ON 은 계속 꺼짐) "
    "검증 scripts/v98_check.py (140항목) · 32경기 1.41골·반칙 7.09 · __DS_ERRS 0 · 회귀 v97c/v97b/v97 · ?v=98&b=109 · SW dot-soccer-v98-20261206")

FILES = [
    'index.html', 'manifest.webmanifest', 'sw.js', 'css/style.css',
    'js/match.js', 'js/game.js', 'js/iap.js',
    'HANDOFF.md', 'README.md',
    'scripts/v98_check.py', 'scripts/v98_push.py', 'scripts/v97c_check.py',
]
d = 'preview/v98'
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
    commit = gh(['repos/%s/git/commits' % REPO, '-X', 'POST'], {
        'message': MSG, 'tree': nt['sha'], 'parents': [head],
    })
    print('commit', commit['sha'])
    upd = gh(['repos/%s/git/refs/heads/%s' % (REPO, BRANCH), '-X', 'PATCH'],
             {'sha': commit['sha'], 'force': False})
    print('ref', upd['object']['sha'])


main()
