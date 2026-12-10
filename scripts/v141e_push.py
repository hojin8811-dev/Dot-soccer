#!/usr/bin/env python3
"""v141e 배포 — GitHub Git Data API 로 blob→tree→commit→ref (fast-forward).
   git push 가 HTTP 413 으로 막히는 환경이라 Data API 를 쓴다(v42~v141d 동일 방식).

사용:
  python3 scripts/v141e_push.py                 # 코드 + 스크립트
  FILES='index.html,sw.js' python3 scripts/v141e_push.py
  MSG='docs(v141e) …' FILES='HANDOFF.md' python3 scripts/v141e_push.py
"""
import base64, json, os, subprocess

REPO = 'hojin8811-dev/Dot-soccer'
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BRANCH = 'main'
MSG = os.environ.get('MSG') or (
    "fix(v141e): 기본(평면) 뷰 투영을 배경 사진 실측에 정밀 정합 — 골키퍼가 사진 골문 앞에 선다 · "
    "창단 첫 감독 모달 문구 · 오픈 선물은 닫아도 자동 지급 · 마이팀 가로 전술판 배지/이름표 테두리 안 "
    "① stadium-pitch.png 흰 선 실측(먼 174·가까운 466 터치라인, 좌우 골라인 y=−0.7089x+283 / y=0.7076x−395.18, "
    "센터서클 (480,262.5), 스팟 (133.5,257))로 scr() 투영을 바꿔 GK·킥오프 스팟·센터라인이 사진과 1~3px 일치(직전 18~30px 어긋남) "
    "② 창단 첫 감독 모달 '구단주님, 우리 팀을 이끌 <b>초대 감독</b>을 골라 주세요' + 7개 언어 "
    "③ 오픈 선물 닫기(×·백드롭)만 눌러도 미수령이면 자동 지급(중복 없음·토스트) "
    "④ 전술판 토큰의 ALL/CAP/★/컨디션 배지까지 겹침·클램프에 포함 "
    "검증 scripts/v141e_check.py 51/51 · v141e_squad.py 6포메이션×4해상도 0/0 · v141e_i18n.py 7개 언어 · "
    "v141e_photo.py 7/7 · v141b 회귀 9/9·13/13·6/6 · 8경기 1.62골 · ?v=141&b=161 · SW dot-soccer-v141e-20261210-1")

FILES = [
    'index.html', 'manifest.webmanifest', 'sw.js', 'HANDOFF.md',
    'js/match.js', 'js/game.js', 'js/data.js', 'js/v135.js',
    'js/i18n/v112-en.js', 'js/i18n/v112-ja.js', 'js/i18n/v112-zhtw.js',
    'js/i18n/v112-vi.js', 'js/i18n/v112-es.js', 'js/i18n/v112-pt.js',
    'js/i18n/v141e-en.js', 'js/i18n/v141e-ja.js', 'js/i18n/v141e-zhtw.js',
    'js/i18n/v141e-vi.js', 'js/i18n/v141e-es.js', 'js/i18n/v141e-pt.js',
    'scripts/v141e_photo.py', 'scripts/v141e_probe.py', 'scripts/v141e_check.py',
    'scripts/v141e_squad.py', 'scripts/v141e_shots.py', 'scripts/v141e_i18n.py',
    'scripts/v141e_push.py',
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
