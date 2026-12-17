#!/usr/bin/env python3
"""v206 배포 — GitHub Git Data API 로 blob→tree→commit→ref.
origin/main 최신(v205 ebe93aa0) 위에 v206 변경 파일만 얹는다.

  python3 scripts/v206_push.py                 # 본체 커밋
  PUSH_DOCS=1 python3 scripts/v206_push.py     # HANDOFF 커밋
"""
import base64, json, os, subprocess

REPO = 'hojin8811-dev/Dot-soccer'
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BRANCH = 'main'
CACHE = os.path.join(ROOT, 'blobs_v206.json')


def default_msg():
    return (
        "fix(v206): 구단 사무국 컨디션·처방 2블록 제거 + 마이팀 벤치 체력바 위치(이름 가림 0px) + 공지 항목 제거\n\n"
        "호진님 지시 3건.\n"
        "① 구단 사무국(클럽 > 구단 사무국): \"구단사무국에 컨디션과 처방이 필요한가?\" → \"2개다 없애\".\n"
        "   '팀 컨디션 · 회복' 블록과 '처방 아이템(체력 드링크 · 회복 파티)' 블록을 없앴다.\n"
        "   로비 회복 CTA(+5)·광고 회복(+7)·킥오프 컨디션 시트의 회복 기능은 그대로다.\n"
        "② 마이팀 벤치 카드: \"내가 체력바를 옆이나 위로 올리자고 했던거 같은데\".\n"
        "   v201 은 체력바를 사진 위(아래 모서리)에 얹었는데, 실기기에서 사진 높이와 어긋나\n"
        "   초록 바가 선수 이름(하지호·하태민 …)을 가로질렀다. 초상화와 컨디션 표시를 한 상자\n"
        "   (.pc-face, 높이 36px)에 묶어 바를 초상화 왼쪽 세로(아래→위)로, 숫자 배지를 초상화\n"
        "   오른쪽 세로 가운데로 옮겼다 — 이름·포지션·OVR 줄과 구조적으로 겹칠 수 없다.\n"
        "   844×390 · 882×411 · 780×360 실측: 이름/바/숫자/포지션 겹침 0px · 이름 잘림 0 · 카드 높이 그대로(64.2).\n"
        "③ 우편함 > 공지: \"여기에서 비서 업그레이드는 빼고 싶은데ㅡㅡ\" —\n"
        "   2026.12.14 '비서 13명 가격 통일 · 입문 팩 · 13명 번들' 항목을 목록에서 뺐다(공지 4건).\n\n"
        "검증 scripts/v206_check.py: A 16 · C 27(3해상도) · D 6 · E 6 · F 3 = 58 PASS / 0 FAIL\n"
        "(844×390 리그 1라운드 완주 3:1 · 슈팅 7:2 · 콘솔 0 · 404 0).\n"
    )


MSG = os.environ.get('MSG') or default_msg()

DOCS = os.environ.get('PUSH_DOCS') == '1'
FILES = [
    'index.html',
    'sw.js',
    'manifest.webmanifest',
    'js/game.js',
    'js/v142.js',
    'css/v206.css',
    'scripts/v206_check.py',
    'scripts/v206_probe_bench.py',
    'scripts/v206_probe_sizes.py',
    'scripts/v206_probe_office.py',
    'scripts/v206_live.py',
    'scripts/v206_push.py',
]
if DOCS:
    FILES = ['HANDOFF.md', 'scripts/v206_live.py']


def gh(args, payload=None):
    cmd = ['gh', 'api'] + args
    if payload is not None:
        p = subprocess.run(cmd + ['--input', '-'], input=json.dumps(payload), capture_output=True, text=True)
    else:
        p = subprocess.run(cmd, capture_output=True, text=True)
    if p.returncode != 0:
        raise SystemExit('gh api failed: ' + p.stderr[:800])
    out = p.stdout.strip()
    return json.loads(out) if out else {}


def main():
    cache = json.load(open(CACHE)) if os.path.exists(CACHE) else {}
    head = gh(['repos/%s/git/ref/heads/%s' % (REPO, BRANCH)])['object']['sha']
    print('head', head, 'files', len(FILES), 'cached', len(cache), flush=True)
    want = os.environ.get('BASE_SHA', '')
    if want and not head.startswith(want):
        raise SystemExit('원격 main 이 %s 가 아니다(현재 %s)' % (want, head))
    if DOCS:
        cache = {}
    todo = [f for f in FILES if f not in cache]
    for rel in todo:
        path = os.path.join(ROOT, rel)
        if not os.path.exists(path):
            raise SystemExit('missing ' + rel)
        data = open(path, 'rb').read()
        b = gh(['repos/%s/git/blobs' % REPO, '-X', 'POST'],
               {'content': base64.b64encode(data).decode('ascii'), 'encoding': 'base64'})
        cache[rel] = b['sha']
        json.dump(cache, open(CACHE, 'w'))
        print(' blob', rel, len(data), b['sha'][:8], flush=True)
    tree = [{'path': rel, 'mode': '100644', 'type': 'blob', 'sha': cache[rel]} for rel in FILES]
    nt = gh(['repos/%s/git/trees' % REPO, '-X', 'POST'], {'base_tree': head, 'tree': tree})
    print('tree', nt['sha'], flush=True)
    commit = gh(['repos/%s/git/commits' % REPO, '-X', 'POST'],
                {'message': MSG, 'tree': nt['sha'], 'parents': [head]})
    print('commit', commit['sha'], flush=True)
    upd = gh(['repos/%s/git/refs/heads/%s' % (REPO, BRANCH), '-X', 'PATCH'],
             {'sha': commit['sha'], 'force': False})
    print('ref', upd['object']['sha'], flush=True)


main()
