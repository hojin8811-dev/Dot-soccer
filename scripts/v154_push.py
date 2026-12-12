#!/usr/bin/env python3
"""v154 배포 — GitHub Git Data API 로 blob→tree→commit→ref.
블롭 업로드는 재개 가능(shas 캐시).
  python3 scripts/v154_push.py
"""
import base64, json, os, re, subprocess

REPO = 'hojin8811-dev/Dot-soccer'
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BRANCH = 'main'
CACHE = '/workspace/ds-v154-work/blobs_v154.json'
MSG = os.environ.get('MSG') or (
    "feat(v154): 선수 초상화 100장 표정·포즈 다양화 배치2(head 동시 교체 · 누적 241/700) — "
    "v152(41장)·v153(100장) 교체분을 빼고 p108~p213 중 v152분(124·141·158·175·192·209) 제외 100장(전원 필드). "
    "원본을 images --edit 레퍼런스로 인물 동일성(머리·키트·피부) 유지, 자세 83종×표정 16종 스텝 순환으로 100장 조합 중복 0 · 자세 83종 전부 사용 "
    "(무릎 슬라이딩·백힐·코너 깃발·사이드 런지·비보 착용·등 돌려 어깨너머 등 신규 27종 포함). "
    "마젠타 크로마키 → 400×400(내용 390·중심 200,200·하단 395) 정규화, "
    "head 썸네일은 기존 썸네일 템플릿 매칭으로 얼굴 크롭(특이 자세 13장 수동 좌표). "
    "재생성 2장(p118 머리에 얹힌 공, p122 팔이 얼굴 가림). "
    "검증: 100장 전신/헤드 몽타주 눈 검수(마젠타 잔여 0·테두리 접촉 0·얼굴 잘림 0), 로컬 844×390 실클릭 — "
    "마이팀 head 18장 로드 OK·선수 상세 전신(p126 400×400) OK, 콘솔 오류 0·404 0 · ?v=154&b=181 · CACHE dot-soccer-v154-20261212-1")

CHANGED = [int(re.search(r'\d+', l).group(0))
           for l in open('/workspace/downloads/v154/batch2_list.txt') if l.strip()]

FILES = ['index.html', 'sw.js', 'HANDOFF.md']
for n in CHANGED:
    nm = 'p%02d' % n if n < 10 else 'p%d' % n
    FILES.append('assets/portraits/%s.png' % nm)
    FILES.append('assets/portraits/head/%s.png' % nm)
FILES.append('scripts/v154_push.py')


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
