#!/usr/bin/env python3
"""v153 배포 — GitHub Git Data API 로 blob→tree→commit→ref.
블롭 업로드는 재개 가능(shas 캐시).
  python3 scripts/v153_push.py
"""
import base64, json, os, subprocess

REPO = 'hojin8811-dev/Dot-soccer'
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BRANCH = 'main'
CACHE = '/workspace/ds-v153-work/blobs_v153.json'
MSG = os.environ.get('MSG') or (
    "feat(v153): 선수 초상화 100장 표정·포즈 다양화(head 동시 교체 · 누적 141/700) — "
    "p01~p106 중 v152 교체분 6장(p05·p22·p39·p56·p73·p90) 제외 100장(필드 97·GK 3). "
    "원본을 images --edit 레퍼런스로 인물 동일성(머리·키트·피부) 유지, 자세 56종×표정 14종 조합으로 100장 전부 다른 포즈 "
    "(팔짱·지목·양말 당기기·물병·머리띠·주먹·공에 앉기 등, GK는 다이빙·지시·펀칭). "
    "마젠타 크로마키 → 400×400(내용 390·중심 200,200·하단 395) 정규화, "
    "head 썸네일은 기존 썸네일 템플릿 매칭으로 얼굴 크롭(특이 자세 15장 수동 좌표). "
    "검증: 100장 전신/헤드 몽타주 눈 검수(마젠타 잔여 0·얼굴 잘림 0), 로컬 844×390 실클릭 마이팀 head 로드 OK, "
    "콘솔 오류 0·404 0 · ?v=153&b=180 · CACHE dot-soccer-v153-20261212-1")

CHANGED = [int(x) for x in os.environ.get(
    'PORTRAIT_IDS',
    '1,2,3,4,6,7,8,9,10,11,12,13,14,15,16,17,18,19,20,21,23,24,25,26,27,28,29,30,31,32,33,34,35,36,37,38,'
    '40,41,42,43,44,45,46,47,48,49,50,51,52,53,54,55,57,58,59,60,61,62,63,64,65,66,67,68,69,70,71,72,'
    '74,75,76,77,78,79,80,81,82,83,84,85,86,87,88,89,91,92,93,94,95,96,97,98,99,100,101,102,103,104,'
    '105,106').split(',')]

FILES = ['index.html', 'sw.js', 'HANDOFF.md']
for n in CHANGED:
    nm = 'p%02d' % n if n < 10 else 'p%d' % n
    FILES.append('assets/portraits/%s.png' % nm)
    FILES.append('assets/portraits/head/%s.png' % nm)
FILES.append('scripts/v153_push.py')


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
