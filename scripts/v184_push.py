#!/usr/bin/env python3
"""v184 배포 — GitHub Git Data API 로 blob→tree→commit→ref.
origin/main 최신 base_tree 위에 병합한다(다른 변경 보존). 블롭 업로드는 재개 가능(shas 캐시).
  python3 scripts/v184_push.py
"""
import base64, json, os, subprocess

REPO = 'hojin8811-dev/Dot-soccer'
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BRANCH = 'main'
CACHE = os.path.join(ROOT, 'blobs_v184.json')
MSG = os.environ.get('MSG') or (
    "fix(v184): 창단 직후 방출 상한 구멍(ensureMarket) · 다국어 4건 · 잠긴 전술 카드 설명\n\n"
    "호진 지시: 다른 AI 실플레이 QA가 넘긴 5건(방출 상한 + 다국어 4건) + 가로 캡처 \"능력은 뭔지 보여야 열거같은데ㅋ\".\n"
    "경기력(v180/v183)·밸런스 수치는 손대지 않았다 — 상한 계산·문구·표시만.\n\n"
    "① [경제] mktRebuyCapOf 가 매물이 비어 있으면 ensureMarket() 으로 이번 창 매물을 먼저 세운 뒤 상한을 잰다.\n"
    "   창단 직후(listings 0) 18명 전원 상한 적용 · 최약체 OVR 53 방출 3,000(92% 6,100) · 실입금 7,200→10,200 · 순차익 0.\n"
    "② [다국어] 영어 창단 확인 버튼 Review the cards → Back to cards(본문 [Back to cards] 안내와 일치). 7개 언어 실측 일치.\n"
    "③ [다국어] 캔버스 말풍선 — drawBubble 이 bubbleSay()로 v180Txt() 사전 조회. 없던 9종을 6개 언어로 추가.\n"
    "   en·es 실경기 말풍선 표본 60종 한글 0.\n"
    "④ [다국어] 상황 배너 로마자 — <팀> 코너킥·<선수> 득점처럼 이름에 한국어를 붙인 조립 문구 20개 패턴을 6개 언어로.\n"
    "   Little Koneokik → Corner for …, Cha Do Hun Deukjeom → Cha Do-hoon scores. 낱말 사전 보강 + MT 오역 교정\n"
    "   (Exit!→Sent off! · cross with box→cross into the box · short resume→short restart · Corners→Corner kick).\n"
    "⑤ [표시] css/v184.css — 비한국어 로비 잘림 마무리(es 5→0 · vi 10→0 · pt 8→0 · en 2→0 · ko 기준선 0).\n"
    "⑥ [UI] 잠긴 전술 카드도 카드 설명 + 지속시간(M 30 · 28초) 노출, 잠금은 이름 옆 🔒 배지와 [6,000 해금] 버튼으로만.\n\n"
    "검증 scripts/v184_check.py (844×390 실클릭 · 헤드리스 크로미움): A 버전·캐시(쿼리 309곳 ?v=184&b=215 ·\n"
    "CACHE dot-soccer-v184-20261215-1) B 문법·부팅 C 타이틀/상단바 D 방출 상한 7건 E 창단 버튼 7개 언어\n"
    "F 카드 덱 7개 언어 G 로비 잘림 7개 언어 H 90분 결과서 I 실경기 배너·말풍선 — 섹션별 합계 44 PASS / 0 FAIL,\n"
    "콘솔 0 · 404 0. 세이브 필드 추가 없음(v183 이하 호환)."
)

FILES = ['index.html', 'sw.js', 'manifest.webmanifest', 'HANDOFF.md',
         'js/game.js', 'js/match.js', 'js/i18n/v184-tags.js', 'js/i18n/v176-en.js',
         'css/v184.css',
         'scripts/v184_check.py', 'scripts/v184_i18n_audit.py', 'scripts/v184_push.py']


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
