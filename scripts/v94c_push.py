#!/usr/bin/env python3
"""v94c 배포 — GitHub Git Data API 로 blob→tree→commit→ref (fast-forward).

git push 가 HTTP 413 으로 막히는 환경이라 Data API 를 쓴다(v42~v94c 동일 방식).

사용:
  python3 scripts/v94c_push.py                 # 코드 + 하네스 + 캡처
  ONLY=preview/v94c python3 scripts/v94c_push.py
  FILES='index.html,sw.js' python3 scripts/v94c_push.py
"""
import base64, json, os, subprocess

REPO = 'hojin8811-dev/Dot-soccer'
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BRANCH = 'main'
MSG = os.environ.get('MSG') or (
    "feat(v94c): 다크 에메랄드 테마 통일 · 100% 한국어 · 토스트 상단 · 로비 한 장 "
    "① 테마: 마이팀 우측·클럽 3서브탭·이적시장 매물·S매치(전적·베테랑·테마·연습)를 로비와 같은 다크 에메랄드로 — CSS 변수 스코프 재선언(#12332b·#0f2b24·#e9f2ed·#9ab8aa·rgba(218,184,108,.18)) + 하드코딩 밝은 색 보정, 흰 배경 카드 0 · 포메이션 칩 대비 9.08:1/13.38:1 "
    "② 한국어: 1ST/2ND HALF KICK-OFF → 전반/후반 킥오프 · MOMENTUM → 모멘텀 · SPECIAL MATCH·TRANSFER·REST · CONDITION·FORM·THEME CHALLENGE·CHALLENGE TOWER·ASYNC PVP·CLUB CHRONICLE·HALL OF FAME·REPUTATION·SEASON RACE·SCOUTING·CONTINENTAL·DEAL·LAB·ACADEMY·AUDITION·MENTOR·PLAYER DETAIL · 결과서 band(스코어·득점·감독·경고·선수 평점·경력·전술 맵) · 캔버스(하프타임·일시정지·터치라인·압박×2·고립) · 컷인 켬/끔 (포메이션 약어·포지션·OVR·xG·PK·GOAL! 유지) "
    "③ 토스트: 하단 → 상단 중앙(top 58px · 경기 중 46px · pointer-events none) — 킥오프·건너뛰기·다음·손패 안 가림 "
    "④ 로비: .lobby-more → 접이식 '구단 정보'(기본 접힘 = 첫 화면 한 장 · 토글까지 화면 안 · 칩은 자동 펼침+이동 · 4타일·4칩 동작 유지) "
    "⑤ scripts/v94c_check.py ver theme korean toast lobby shots PASS · scripts/v94b_check.py · scripts/v94_check.py 회귀 PASS · preview/v94c · ?v=94&b=99")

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
        'js/game.js', 'js/match.js', 'css/style.css',
        'HANDOFF.md', 'README.md',
        'scripts/v94c_check.py', 'scripts/v94c_push.py', 'scripts/v94c_cap.py', 'scripts/v94c_contrast.py',
        'scripts/v94_check.py', 'scripts/v94b_check.py',
    ]
    for d in ['preview/v94c', 'preview/v94b']:
        SHOT_DIR = os.path.join(ROOT, d)
        if os.path.isdir(SHOT_DIR):
            FILES += [d + '/' + f for f in sorted(os.listdir(SHOT_DIR)) if f.endswith('.png') and not f.startswith('_')]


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
