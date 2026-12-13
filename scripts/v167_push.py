#!/usr/bin/env python3
"""v167 배포 — GitHub Git Data API 로 blob→tree→commit→ref.
origin/main 최신 base_tree 위에 병합한다(다른 변경 보존). 블롭 업로드는 재개 가능(shas 캐시).
  python3 scripts/v167_push.py
"""
import base64, json, os, subprocess

REPO = 'hojin8811-dev/Dot-soccer'
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BRANCH = 'main'
CACHE = '/workspace/ds-v167-work/blobs_v167.json'
MSG = os.environ.get('MSG') or (
    "feat(v167): 감독실 히어로 — 감독 50명 8등신 리얼 전신 일러스트 완성 + SD 전신/8등신 3열 상세창 "
    "v166까지 시안으로 있던 m01·m02에 이어 m03~m50 48명을 SD 원본 레퍼런스(images --edit)로 생성 — 얼굴·헤어·수염·안경·수트 색·소품 유지, "
    "문구는 50명 공통(전신 머리끝~신발·정면·순수 마젠타 배경·semi-realistic anime game art). "
    "누끼는 v164~v166과 같은 테두리 색 표본+플러드필 크로마키 → 알파 bbox 크롭 → 높이 1071 RGBA webp(q92) 50장(총 3.4MB, 장당 51~99KB), "
    "비서 전신과 같은 규격. 검수: 50명 몽타주·확대·얼굴 크롭 눈 검수 — 머리카락 흰 공백 0·잘린 컷 0·비율 이상 0, 배경 잔여 육안 0(자동 측정 50장 합계 12px). "
    "재생성 1장: m07 이젤 작전판이 화면 절반을 차지해 인물이 작아지고 발이 잘려 보여 전술 클립보드를 왼팔에 끼고 지시하는 자세로 교체. "
    "코드: js/data.js MGR_TALL 01~50 전원 등록, game.js/css 시안의 3열(왼쪽 SD 132px·가운데 정보·오른쪽 8등신 244px) 유지, "
    ".mhero-form .sync 에 white-space:nowrap 추가(긴 라인업 문구에서 '시너지 ON' 칩이 쪼개지던 문제). "
    "검증: 로컬 844×390 실클릭 — 타이틀→로비→마이팀→감독실에서 m01·m07·m13·m31·m50 표본 5명 전신 자연 크기 로드·SD/정보 겹침 0·후보 카드 4장 OK, "
    "390×844 가로 전환 안내 정상, 콘솔 오류 0·404 0, 감독 전신 50장 전수 HTTP 200. "
    "?v=167&b=195 · CACHE dot-soccer-v167-20261213-1"
)

FILES = ['index.html', 'sw.js', 'manifest.webmanifest', 'HANDOFF.md',
         'js/data.js', 'css/style.css', 'scripts/v167_check.py', 'scripts/v167_push.py']
for i in range(1, 51):
    FILES.append('assets/managers/tall/m%02d.webp' % i)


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
