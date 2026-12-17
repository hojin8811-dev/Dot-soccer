#!/usr/bin/env python3
"""v205 배포 — GitHub Git Data API 로 blob→tree→commit→ref.
origin/main 최신(v204 docs dd7cf3f1) 위에 v205 변경 파일만 얹는다.

  python3 scripts/v205_push.py                 # 본체 커밋
  PUSH_DOCS=1 python3 scripts/v205_push.py     # HANDOFF 커밋
"""
import base64, json, os, subprocess

REPO = 'hojin8811-dev/Dot-soccer'
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BRANCH = 'main'
CACHE = os.path.join(ROOT, 'blobs_v205.json')


def default_msg():
    return (
        "feat(v205): 마이팀 커스텀 전술 카드 6개 언어 손번역 + 회복 시트 하단 가림 해소\n\n"
        "v204 보고에서 남긴 두 건(커스텀 전술 기계번역·회복 시트 마지막 줄 가림)을 마감했다.\n"
        "① 커스텀 전술 카드(마이팀 → 전술·지시): 라벨이 T() 없이 DOM 자동번역에만 기대고 있어\n"
        "   ja '選手費逆襲'(선수비 역습)·'空のカーン'(빈 칸), vi 'báo chí cao'(하이프레스),\n"
        "   en 'Lateral deployment proportion'(측면 전개 비중)·'blank space', es/pt 'prensa alta' 같은\n"
        "   오역이 나왔고, 62px 라벨 칸과 카드 머리에서 'Lateral deployment proportion'(85/62),\n"
        "   'Instruções táticas personalizadas'(168/128) 가 말줄임으로 잘렸다.\n"
        "   → 카드 문구 전부를 T() 로 감싸고 js/i18n/v205-tags.js 에 축구 용어 손번역 49키를 넣었다.\n"
        "   6개 언어 실측: 한글 0 · 오역 잔재 0 · 말줄임 0. 한국어 카드는 v204와 완전 동일(283×196·26줄).\n"
        "② 회복 시트(컨디션 게이트): 844×390 실측 시트 367 · 본문 164(내용 249) · 고정 바 144 로\n"
        "   본문이 85px 넘쳐, 스크롤 경계에서 '경기에 뛴 선수만 …' 안내 줄이 가로로 반쯤 잘렸고\n"
        "   마지막 줄은 스크롤해야 보였다. → 글자 줄은 제자리에 두고 지친 선수 목록만 스크롤하는\n"
        "   flex 레이아웃(css/v205.css .cond-gate)으로 바꾸고, 시트 안내 두 줄을 정리(중복되는\n"
        "   무료 휴식·킥오프 게이트는 아래 버튼이 말하므로 시트에서만 뺌, 경기 후 값은 -10~18 범위)하고\n"
        "   목록 줄을 17px 로 줄였다. 7개 언어 실측: 본문 스크롤 0 · 글자 줄 잘림 0 · 고정 바 겹침 0 ·\n"
        "   지친 선수 3줄 전부 보임. 드링크 버프 줄이 붙는 예외에서도 글자는 잘리지 않는다.\n"
        "③ 덤: 시트 제목·[킥오프] 버튼·저컨디션 토스트·'지친 선수 18명'이 6개 언어에서 로마자로\n"
        "   새던 것('Sun Bal Pyeonggyun Keondisyeon 24 …')도 T() + 손번역으로 고쳤다.\n\n"
        "검증 scripts/v205_check.py: A~F 133 PASS / 0 FAIL (카드 6개 언어 · 카드 실클릭 ko/en ·\n"
        "회복 시트 7개 언어 초기/끝 스크롤 · 844×390 리그 1라운드 완주 3:0 슈팅 5:2 · 콘솔 0 · 404 0).\n"
    )


MSG = os.environ.get('MSG') or default_msg()

DOCS = os.environ.get('PUSH_DOCS') == '1'
FILES = [
    'index.html',
    'sw.js',
    'manifest.webmanifest',
    'js/game.js',
    'css/v205.css',
    'js/i18n/v205-tags.js',
    'scripts/v205_check.py',
    'scripts/v205_probe_ctac.py',
    'scripts/v205_probe_cond.py',
    'scripts/v205_ko_same.py',
    'scripts/v205_live.py',
    'scripts/v205_push.py',
]
if DOCS:
    FILES = ['HANDOFF.md', 'scripts/v205_live.py']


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
