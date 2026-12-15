#!/usr/bin/env python3
"""v182 배포 — GitHub Git Data API 로 blob→tree→commit→ref.
origin/main 최신 base_tree 위에 병합한다(다른 변경 보존). 블롭 업로드는 재개 가능(shas 캐시).
  python3 scripts/v182_push.py
"""
import base64, json, os, subprocess

REPO = 'hojin8811-dev/Dot-soccer'
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BRANCH = 'main'
CACHE = os.path.join(ROOT, 'blobs_v182.json')
MSG = os.environ.get('MSG') or (
    "fix(v182): 버그 4건 — 방출 차익 · 다음카드 음수표기 · 하프타임 클릭잠금/체력 · 버전표기\n\n"
    "호진 지시: \"응 그렇게 해\" — v181 라이브 실플레이에서 나온 4건만. 경기력(v180)·다국어(v181) 코드는 그대로.\n\n"
    "① [경제] 무료로 데려온 선수(창단 드래프트·유소년 콜업·아카데미 보충)의 방출·내놓기·빅클럽 오퍼를\n"
    "   '지금 이적시장에서 같은 OVR 이상을 다시 사는 최저 실구매가'로 제한(mktRebuyCapOf/freeSaleCapOf).\n"
    "   호진 제보: DM 53 방출 +4,000 → RB 61 영입 2,550 = 순차익 +1,450, 유소년 무료 콜업까지 겹치면 증식.\n"
    "   같은 전력 매물이 없으면 종전 92% 유지(비싼 선수 값이 뭉개지지 않게). v168c 유망주 잠금·v176/177\n"
    "   영입가 상한은 그대로. 방출 확인창에 상한 안내 한 줄. 실측: 18명 전원 상한 적용·방출→영입 순차익 0.\n"
    "② [표기] '다음 카드까지 -22M'은 음수가 아니라 구분자 '-'가 마이너스로 읽힌 것 →\n"
    "   '다음 카드까지 22M · 최소 30M' + Math.max(0, …) 하한. en 'Until next card 21M · min 30M'.\n"
    "③ [경기] 하프타임 창 뒤 클릭 잠금(캡처 단계 차단 + body.v182-mdlg pointer-events:none),\n"
    "   창을 열 때 사이드바 체력 즉시 갱신(64% vs 75% 불일치 해소), 체력 0~100·NaN 가드(v182Stam),\n"
    "   로비 팝업(오프닝 4컷·비서 브리핑)이 경기·하프타임 화면 위로 겹치던 것 차단\n"
    "   (예전 가드가 #app.in-match 를 봐서 한 번도 안 걸렸다 → body.in-match 로 수정, 로비 복귀 시 재시도).\n"
    "④ [표시] 타이틀 좌상단 + 로비 상단바 구단명 옆에 v182(9px/8px, 낮은 투명도).\n"
    "   index.html 의 game.js?v= 쿼리를 읽는 DS.VER 라서 버전을 올리면 자동 반영.\n\n"
    "검증 scripts/v182_check.py 33 PASS / 0 FAIL (844×390 실클릭·헤드리스 크로미움):\n"
    "A 버전·캐시(쿼리 306곳 ?v=182&b=213 · 옛 쿼리 0 · CACHE dot-soccer-v182-20261215-1)\n"
    "B js 문법·부팅 콘솔·404 0 C 타이틀/상단바 v182 D 방출 상한(18명·위반 0·실입금 일치·순차익 0)\n"
    "E 모멘텀 안내(음수 0·새 문구·en) F 하프타임(체력 일치·0~100·전 버튼 차단·실클릭 무변화·오프닝 겹침 0)\n"
    "G 실경기 90분 결과서 Z 콘솔 0·404 0.\n"
    "세이브 필드 추가 없음(v181 이하 호환)."
)

FILES = ['index.html', 'sw.js', 'manifest.webmanifest', 'HANDOFF.md',
         'js/game.js', 'js/match.js', 'css/v182.css',
         'js/i18n/v182-en.js', 'js/i18n/v182-ja.js', 'js/i18n/v182-zhtw.js',
         'js/i18n/v182-vi.js', 'js/i18n/v182-es.js', 'js/i18n/v182-pt.js',
         'scripts/v182_check.py', 'scripts/v182_push.py']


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
