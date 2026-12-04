#!/usr/bin/env python3
"""v80 배포 — GitHub Git Data API 로 blob→tree→commit→ref (fast-forward).

git push 가 HTTP 413 으로 막히는 환경이라 Data API 를 쓴다(v42~v79 동일 방식).

사용:
  python3 scripts/v82_push.py
  MSG='...' python3 scripts/v82_push.py
  ONLY=preview/v80 python3 scripts/v82_push.py      # 스크린샷만 추가 커밋
  FILES='index.html,sw.js' python3 scripts/v82_push.py
"""
import base64, json, os, subprocess

REPO = 'hojin8811-dev/Dot-soccer'
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BRANCH = 'main'
MSG = os.environ.get('MSG') or (
    "feat(v82): 진짜 축구 AI — 템포 3단계 · 포지션 앵커링 · 순환 패스/반대 전환 · 원투/풀백 오버래핑 · 세컨볼/슈팅 블록 · 코너/프리킥 박스 대형 "
    "① 템포 3단계: 공 진행도로 빌드업 0.90 / 전개 1.17 / 파이널 서드 1.46 — 판단 간격(actionTimer)·공격 팀 오프더볼 속도·패스/슛 속도·침투 주기가 함께 완급 "
    "(판단 19.4→28.9/1000프레임 · 패스 페이스 +12% · 공격수 스프린트 38%→79%) "
    "② 포지션 앵커링: chaseTarget 이 추적 목표를 앵커 반경(DF24/MF28/FW32+쫓는 선수 11) 안으로 클램프하고 movePlayer 가 초과분만 스프링(최대 5/s) 복원 — "
    "추적 목표가 반경 밖 21.2%→2.1%. 자기 골대 쪽으로 내려선 상태는 건드리지 않아 v81 수비 블록·v71 각도 차단 유지 "
    "③ 순환 패스·반대 전환: 앞이 막히면(전진·열린 동료 0) 중앙 MF/DF 백패스 +13 · 횡패스 +8, 반대편 전환 +8, 빌드업 롱볼 -8 — 전환 21~31회·순환 6~9회/경기 "
    "④ 원투·오버래핑: 주고 뛰기 확률 +0.14 · 패서 passT 1.3초 침투 · 윙어가 터치라인에서 받으면 같은 쪽 풀백이 터치라인까지 오버래핑 — 원투 6~10 · 오버래핑 5~6회/경기 "
    "⑤ 세컨볼·슈팅 블록: 슛 라인 6.8유닛(슈터 앞 3.6유닛) 수비수 몸에 맞고 굴절 → v49t.reb 세컨볼 + rebSurgeT 1.1초 공격수 쇄도(×1.14) — 블록 2.0 · 세컨볼 공방 4.0회/경기 "
    "⑥ 세트피스 대형: 코너·박스 앞 프리킥 킥 순간 슬롯 좌표로 전원 스냅 + 박스 안 가벼운 누지(separate 가 19명을 수십 유닛 밀어내던 문제) — 코너 공격 6·수비 9 / 프리킥 공격 6·수비 10·벽 3 "
    "· 첫 터치 호흡 0.263초(롱패스·전환 패스 높이 받기 55회/경기) · 62v62 12경기 1.83골·9.9슈팅·xG 1.92·0:0 1/12 "
    "· v80 회귀 31/31 · v81 수비 질서 유지 · 90분 완주 3/3 (?v=82&b=85)")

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
        'js/match.js',
        'HANDOFF.md', 'README.md',
        'scripts/v82_check.py', 'scripts/v82_push.py', 'scripts/v82_live_smoke.py',
    ]
    SHOT_DIR = os.path.join(ROOT, 'preview', 'v82')
    if os.path.isdir(SHOT_DIR):
        SHOTS = [f for f in sorted(os.listdir(SHOT_DIR)) if f.endswith('.png')]
        FILES += ['preview/v82/' + f for f in SHOTS]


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
