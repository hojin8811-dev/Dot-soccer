#!/usr/bin/env python3
"""v151c 배포 — GitHub Git Data API 로 blob→tree→commit→ref (fast-forward).

  python3 scripts/v151c_push.py
  FILES='index.html,sw.js' python3 scripts/v151c_push.py
  MSG='...' python3 scripts/v151c_push.py
"""
import base64, json, os, subprocess

REPO = 'hojin8811-dev/Dot-soccer'
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BRANCH = 'main'
MSG = os.environ.get('MSG') or (
    "fix(v151c): 2골 차 승리 '한 골 차' 코멘트 · 결과서 스코어 잘림 · 창단 직후 GK 3명 "
    "① js/v112.js scenario(): margin===2 를 'win' 으로 묶어 2:0·3:1 승리에 \"한 골 차 승리\" 가 나왔다 → "
    "margin===2 는 'win2'(두 골 차 전용 2문장), bigwin 둘째 문장 '네 골 이상' → '세 골 이상'. "
    "결과서(game.js coachOneLine)·경기 종료 해설(match.js endMatch)이 같은 표를 쓴다. 7개 언어(v151c 사전 6종). "
    "② 결과서가 본문 스크롤이 내려간 채 열려 스코어(.rs)가 잘렸다 → showReport 에서 #modal·.sheet·.sheet-body "
    "scrollTop=0 을 그린 직후·rAF·60ms 세 번 보장. "
    "③ 창단 초기 18명은 GK 2명이 맞고 드래프트도 같은 그룹 교체라, 원인은 세이브 로드의 정원 보충 padSquadTo18 이 "
    "늘 'GK' 부터 채운 것 — 17명 + 새로고침이면 GK 3명(오픈 선물 열려고 1명 방출 → 재실행). "
    "보충 자리를 현재 구성에서 계산해 GK 2명이면 GK 를 넣지 않는다(+창단 직후 스카우트 GK 상한). "
    "검증 scripts/v151c_check.py 844×390 실클릭 50/50 PASS(ver 12·scen 7·i18n 9·report 11·gk 11) + "
    "v151b 회귀 36/36(tab·guards) · 콘솔 0 · ?v=151&b=177 · SW dot-soccer-v151c-20261212-1")

FILES = [
    'index.html', 'manifest.webmanifest', 'sw.js',
    'js/v112.js', 'js/game.js',
    'js/i18n/v151c-en.js', 'js/i18n/v151c-ja.js', 'js/i18n/v151c-zhtw.js',
    'js/i18n/v151c-vi.js', 'js/i18n/v151c-es.js', 'js/i18n/v151c-pt.js',
    'HANDOFF.md',
    'scripts/v151c_check.py',
]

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
        print(' blob', rel, len(data), b['sha'][:8], flush=True)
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
