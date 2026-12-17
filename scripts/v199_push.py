#!/usr/bin/env python3
"""v199 배포 — GitHub Git Data API 로 blob→tree→commit→ref.
origin/main 최신(368c6009 · v198) 위에 v199 변경 파일만 얹는다.

  python3 scripts/v199_push.py
"""
import base64, json, os, subprocess

REPO = 'hojin8811-dev/Dot-soccer'
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BRANCH = 'main'
CACHE = os.path.join(ROOT, 'blobs_v199.json')


def default_msg():
    return (
        "feat(v199): 한국어 잘림 5곳 해소 · 콜아웃 `지시 »` 칩 · 해금 배너 비서 1컷 흡수 · 지시 드로어 토스트\n\n"
        "2026-12-17 실플레이 QA(844×390) 한국어 잘림 5곳을 전부 0px 로 만들고 아이디어 3건을 넣었다.\n"
        "① 2R 해금 배너(이적시장 · 스카… 62px)·비서 배너(108px)·마이팀 .mgr-sub(46px)·\n"
        "   경기 하단 콜아웃(54px)·카드 메타(16px) — 가로(scrollWidth)와 세로클램프(scrollHeight) 둘 다 0 실측.\n"
        "② 해금 배너는 로비에서 없애고 비서 1컷(onboardCutOpen)이 안내를 맡는다(같은 순간 중복이었다).\n"
        "   결과서를 닫으면 1컷이 뜨고 로비 상단에는 배너가 남지 않는다(실경기 확인).\n"
        "③ 콜아웃 오른쪽에 `지시 »` 원터치 칩 — 탭하면 터치라인 지시 drawer 가 열린다(본문은 터치 통과).\n"
        "④ 지시 drawer 오터치 방지·적용 피드백 토스트(열기/적용/닫기) — 6개 언어 사전 추가.\n\n"
        "검증 scripts/v199_check.py: A~I 62 PASS / 0 FAIL(844×390 실클릭 · 7개 언어) · 콘솔 0 · 404 0.\n"
        "실경기 완주 4:2(슛 8:6) · 경기 화면 잘린 텍스트 전수 0. 스크린샷 /workspace/downloads/v199-live/.\n"
    )


MSG = os.environ.get('MSG') or default_msg()

FILES = [
    'index.html',
    'sw.js',
    'manifest.webmanifest',
    'HANDOFF.md',
    'css/v199.css',
    'js/i18n/v199-tags.js',
    'js/game.js',
    'scripts/v199_check.py',
    'scripts/v199_push.py',
]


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
    want = os.environ.get('BASE_SHA', '368c6009')
    if want and not head.startswith(want):
        raise SystemExit('원격 main 이 %s 가 아니다(현재 %s)' % (want, head))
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
