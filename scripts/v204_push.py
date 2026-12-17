#!/usr/bin/env python3
"""v204 배포 — GitHub Git Data API 로 blob→tree→commit→ref.
origin/main 최신(v203 docs d32be5da) 위에 v204 변경 파일만 얹는다.

  python3 scripts/v204_push.py          # 본체 커밋
  PUSH_DOCS=1 python3 scripts/v204_push.py   # HANDOFF/docs 커밋
"""
import base64, json, os, subprocess

REPO = 'hojin8811-dev/Dot-soccer'
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BRANCH = 'main'
CACHE = os.path.join(ROOT, 'blobs_v204.json')


def default_msg():
    return (
        "fix(v204): 로비 순위 줄 가림·회복 팝업 (2/2)·백과사전 수입 문구·가이드 터치 보장·지시 드로어 6개 언어\n\n"
        "v201 라이브 QA 경미 3건 + v199에서 남긴 지시 드로어 번역 마감.\n"
        "① 로비: ⚠ 낮은 컨디션 띠가 CTA 그리드 1행을 따로 차지해 히어로 복사 영역이 21px 줄고 `현재 N위 · 이기면 최대 N위` 줄이 14px 잘렸다 → 띠를 은퇴/편지/라커룸 칩과 같은 행(.v201c-events)에 앉혀 CTA 높이를 v201 그대로(행 26px)로 되돌렸다. 4상태(띠+이벤트/띠만/이벤트만/둘 다 없음) 실측 모두 순위 줄 19/19px 보임·겹침 0px.\n"
        "② 회복 팝업 광고 회복 문구의 분모가 '/3' 하드코딩 → adRewardMax('cond')(=2). 로비 (2/2)·시트·팝업이 같은 값.\n"
        "③ 백과사전 구단 탭 수입 안내: 중계권 '1부 500 · 2부 240, ×0.62' → '1부 500 · 2부 215, 2부 리그 경기 ×0.92' + 합계 ×0.58 명시.\n"
        "④ 첫 공식전 가이드(1/4): 844×390 실클릭으로 [다음]/[건너뛰기] elementFromPoint 도달 확인(덮는 요소 0), 1/4→2/4→3/4→4/4→[시작] 진행·경기 재개 확인. 비서 무대(#m-sec z58)가 겹쳐 뜨는 예외에도 가이드가 위에서 눌리도록 tutOpen 에 z-index 59 보장.\n"
        "⑤ 터치라인 지시 드로어·스트립: 라벨을 T() 로 감싸 사전에서 직접 읽고, 6개 언어 손번역(v204-tags.js)으로 축구 용어 정리(aggressive tendency→Mentality, Strong→High, zh-TW '手術'→'操作'). 스트립은 좁아 6개 언어 약어표(TOUCH_ABBR) 사용 — 드로어·스트립 말줄임 0, 한글 0(6개 언어 실측).\n\n"
        "검증 scripts/v204_check.py: A~E 47 PASS / 0 FAIL (844×390 실클릭 · 가이드 4단계 · 드로어 6개 언어 · 리그 1라운드 완주 · 콘솔 0 · 404 0).\n"
    )


MSG = os.environ.get('MSG') or default_msg()

DOCS = os.environ.get('PUSH_DOCS') == '1'
FILES = [
    'index.html',
    'sw.js',
    'manifest.webmanifest',
    'js/game.js',
    'css/v204.css',
    'js/i18n/v204-tags.js',
    'scripts/v204_check.py',
    'scripts/v204_probe_lobby.py',
    'scripts/v204_probe_guide.py',
    'scripts/v204_probe_drawer.py',
    'scripts/v204_i18n_audit.py',
    'scripts/v204_live.py',
    'scripts/v204_push.py',
]
if DOCS:
    FILES = ['HANDOFF.md', 'scripts/v204_live.py']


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
