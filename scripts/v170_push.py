#!/usr/bin/env python3
"""v170 배포 — GitHub Git Data API 로 blob→tree→commit→ref.
origin/main 최신 base_tree 위에 병합한다(다른 변경 보존). 블롭 업로드는 재개 가능(shas 캐시).
  python3 scripts/v170_push.py
"""
import base64, json, os, subprocess

REPO = 'hojin8811-dev/Dot-soccer'
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BRANCH = 'main'
CACHE = os.path.join(ROOT, 'blobs_v170.json')
MSG = os.environ.get('MSG') or (
    "feat(v170): 유입 장치 2종 — ① 경기 승리·시즌 승격/우승 화면 [결과 공유하기](Web Share → 클립보드 폴백) ② 메인 타이틀 다른 작품 교차 홍보 1줄 배너 "
    "① 승리 결과서에만 [결과 공유하기](cond.result==='W') — 무승부·패배 0개. 눌렀을 때 navigator.share({title,text,url}) → 유저 취소(AbortError)는 무음, "
    "미지원·실패면 clipboard.writeText → execCommand 폴백 복사 + '공유 문구가 복사되었습니다!' 토스트. "
    "시즌은 트로피 1개 이상 또는 승격(outcome==='승격')일 때 시상식(awc-sheet)·구단 결산(rv-sheet) 두 하단 고정 바에 같은 버튼(잔류·강등 0개). "
    "문구: '꼬마일레븐 FC에서 {club} 감독으로 {opp}을 2:0으로 꺾었습니다! ⚽ 감독 도전하기: url' / '{ach}을 달성했습니다! 🏆 감독 도전하기:' — "
    "기본 구단명('꼬마일레븐 FC')이면 같은 이름이 두 번 나오지 않는 문형, 상대 이름 을/를·점수 으로/로 조사 처리, 팀·상대 이름은 영어 화면에서 로마자. "
    "② 타이틀 #title-more — '같은 개발자의 다른 작품도 해보세요 →' + ⚔️ 삼국지-꼬마영웅 난타전 + ⚾ 꼬마베이스볼(둘 다 target=_blank rel=noopener). "
    "titleLayout 이 '게임 시작' 리본 바로 아래(없으면 위)로 자리를 잡아 844×390 겹침 0, 링크는 stopPropagation 으로 시작 규칙과 분리. 7개 언어 사전(v170-*.js). "
    "검증: scripts/v170_check.py 70 PASS / 0 FAIL — 844×390 실클릭(관리자 스킵 실경기 승리 결과서 → 클립보드 문구 실측 · 무/패 0개 · Web Share 스텁 3종 · "
    "38R 시뮬 2부 우승+승격 시상식·결산 공유 · 영어 화면 한글 0 · 740×360·1280×720·390×844) 콘솔 오류 0 · HTTP 404 0. "
    "경기 물리·AI·이적시장·밸런스 수치 무변경. ?v=170&b=201 · CACHE dot-soccer-v170-20261213-1"
)

FILES = ['index.html', 'sw.js', 'manifest.webmanifest', 'HANDOFF.md',
         'js/game.js', 'css/v170.css',
         'js/i18n/v170-en.js', 'js/i18n/v170-ja.js', 'js/i18n/v170-zhtw.js',
         'js/i18n/v170-vi.js', 'js/i18n/v170-es.js', 'js/i18n/v170-pt.js',
         'scripts/v170_check.py', 'scripts/v170_push.py']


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
