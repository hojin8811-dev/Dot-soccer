#!/usr/bin/env python3
"""v164 배포 — GitHub Git Data API 로 blob→tree→commit→ref.
origin/main 최신 base_tree 위에 병합한다(v163 이하 변경 보존). 블롭 업로드는 재개 가능(shas 캐시).
  python3 scripts/v164_push.py
"""
import base64, json, os, re, subprocess

REPO = 'hojin8811-dev/Dot-soccer'
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BRANCH = 'main'
CACHE = '/workspace/ds-v164-work/blobs_v164.json'
MSG = os.environ.get('MSG') or (
    "feat(v164): 선수 초상화 100장 표정·포즈 다양화 배치5(필드 100 · 누적 541/700) + v163 p337·p350 배경 사각 재누끼 — "
    "v152(41)·v153(100)·v154(100)·v155(101)·v163(100) 교체분 441장을 빼고 p425~p530 중 v152분(p433·p450·p467·p484·p501·p518) 제외 100장(전원 필드). "
    "원본을 images --edit 레퍼런스로 인물 동일성(머리·피부·유니폼) 유지, 자세 풀 118종 스텝 순환 + 표정 16종으로 자세 100종 전부 다름·(자세,표정) 중복 0. "
    "크로마키를 테두리 색 표본 + 플러드필 방식으로 바꿔 분홍·자홍 유니폼 내부가 반투명해지던 v152~v163 파이프라인 결함 제거. "
    "p337·p350 은 알파에 남아 있던 적색 반투명 사각 패널(알파 41~60)을 제거하고 400×400(내용 390·중심 200,200·하단 395) 재정규화, head 동시 교체. "
    "head 썸네일은 기존 썸네일 템플릿 매칭 + 어긋난 10장(p427·p444·p445·p448·p480·p489·p497·p505·p519·p522) 수동 좌표. "
    "재생성 2장(p526 키트 색 분홍 복원, p512 골대 그물 제거). "
    "검증: 100장 전신/헤드 몽타주 눈 검수(마젠타 잔여 0·테두리 접촉 0), 로컬 844×390 실클릭 — 마이팀 head 18/18 로드 OK·선수 상세 OK·이적시장 OK, "
    "신규 자산 204장 HTTP 200, 콘솔 오류 0·404 0 · ?v=164&b=192 · CACHE dot-soccer-v164-20261213-1")

CHANGED = [int(l.strip()[1:]) for l in open('/workspace/downloads/v164/batch5_list.txt') if l.strip()]

FILES = ['index.html', 'sw.js', 'manifest.webmanifest', 'HANDOFF.md', 'scripts/v164_check.py', 'scripts/v164_push.py']
for n in CHANGED + [337, 350]:
    FILES.append('assets/portraits/p%d.png' % n)
    FILES.append('assets/portraits/head/p%d.png' % n)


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
