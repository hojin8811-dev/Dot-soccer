#!/usr/bin/env python3
"""v142 배포 — GitHub Git Data API 로 blob→tree→commit→ref (fast-forward).
   git push 가 HTTP 413 으로 막히는 환경이라 Data API 를 쓴다(v42~v141e 동일 방식).

사용:
  python3 scripts/v142_push.py                 # 코드 + 스크립트
  FILES='index.html,sw.js' python3 scripts/v142_push.py
  MSG='docs(v142) …' FILES='HANDOFF.md' python3 scripts/v142_push.py
"""
import base64, json, os, subprocess

REPO = 'hojin8811-dev/Dot-soccer'
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BRANCH = 'main'
MSG = os.environ.get('MSG') or (
    "feat(v142): 📬 우편함 · 공지 탭 신설 — 상단 바 [우편함] 칩 + 빨간 배지 · 오픈 선물 우편 자동 도착 · "
    "받기/모두 받기 → v135 선택 시트 · 수령 완료/중복 지급 0 · 운영 보상 DS.Mail.add · 공지 4건 · 7개 언어\n"
    "① js/v142.js + css/v142.css 새 파일 하나로 [우편함 | 공지] 2탭 모달(#modal → popstate 뒤로가기 그대로) · "
    "게임 연결은 상단 바 칩 한 줄(game.js renderHeader)만. 배지 = 받지 않은 우편 + 읽지 않은 우편·공지. "
    "오픈 선물은 S.openLegend.got 을 그대로 읽어 지급은 v135 가 하고(중복 0), 이미 받은 구단은 '✓ 수령 완료', "
    "기간(2027-01-10) 뒤에는 '구단주 응원 팩 혜택 · 기간 제한 없음'. 운영 우편은 DS.Mail.add({id,title,lines,reward:{type:'money',n}}) "
    "→ S.mail.custom/claimed/read 로 세이브에 쌓인다.\n"
    "② 마이팀 가로 전술판 '같은 줄 = 같은 x' (game.js placePitchPlayers·sqAlignRows·sqNudgeRows·sqVisibleBox) — "
    "겹침 해소 뒤에 줄 단위 재정렬, 줄 안 겹침은 세로로만, 줄끼리는 줄 전체를 ±12px, 그래도 남으면 배율 1→0.7 + DOM 재측정 반복. "
    "sqVisibleBox 는 querySelectorAll('*') 로 자식 안 배지까지 포함.\n"
    "③ zh-TW 사전 병합 오타 수정 — js/i18n/v138-zhtw.js · v141b-zhtw.js 의 merge('zhtw') → merge('zh-TW') "
    "(그동안 성향 변경권·터치라인 5단계가 번체 화면에서 로마자로 떨어졌다 — 실측 前場壓迫 · 性格變更券)\n"
    "검증 v142_check.py 51/51 · v142_squad.py 6포메이션×4해상도 같은 줄 x편차 0.0px·겹침 0·테두리밖 0 · "
    "v141e_check 50/51(버전 문자열만) · v141b gift 6/6·squad 9/9 · ?v=142&b=162 · SW dot-soccer-v142-20261210-1"
)

FILES = [
    'index.html', 'manifest.webmanifest', 'sw.js', 'HANDOFF.md',
    'js/v142.js', 'css/v142.css', 'js/game.js',
    'js/i18n/v138-zhtw.js', 'js/i18n/v141b-zhtw.js',
    'js/i18n/v142-en.js', 'js/i18n/v142-ja.js', 'js/i18n/v142-zhtw.js',
    'js/i18n/v142-vi.js', 'js/i18n/v142-es.js', 'js/i18n/v142-pt.js',
    'scripts/v142_check.py', 'scripts/v142_squad.py', 'scripts/v142_i18n.py',
    'scripts/v142_probe.py', 'scripts/v142_squad_shot2x.py', 'scripts/v142_push.py',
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
