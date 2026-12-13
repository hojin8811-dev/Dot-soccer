#!/usr/bin/env python3
"""v166 배포 — GitHub Git Data API 로 blob→tree→commit→ref.
origin/main 최신 base_tree 위에 병합한다(v164 이하 변경 보존). 블롭 업로드는 재개 가능(shas 캐시).
  python3 scripts/v166_push.py
"""
import base64, json, os, subprocess

REPO = 'hojin8811-dev/Dot-soccer'
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BRANCH = 'main'
CACHE = '/workspace/ds-v166-work/blobs_v166.json'
MSG = os.environ.get('MSG') or (
    "feat(v166): 선수 초상화 마지막 배치 — 남은 59장(필드 41 · GK 18) 표정·포즈 교체, 누적 700/700 전수 완료 "
    "v152(41)·v153(100)·v154(100)·v155(101)·v163(100)·v164(100)·v165(100) 교체분 641장을 빼고 남은 p638~p653·p655~p670·p672~p680(필드 41) "
    "p681~p687·p689~p699(GK 18). p654·p671·p688은 앞 배치에서 이미 교체. "
    "GK 18장은 pools.json gk 목록 대조 후 글러브 낀 전용 포즈 18종(다이빙 스트레치·펀칭·지시·가슴 캐치·골킥 준비·한 무릎·낮은 준비·높은 공 쳐내기·"
    "언더스로 롤·각 좁히기·낮은 다이빙·롱스로·수비 지목·힙에 공·하이크로스 캐치·숨 고르기·장갑 박수·공 토스), 필드 41장은 자세 풀 142종에서 "
    "v165 미사용 45종 중 위험 자세 4종(공더미·누워 다리·골대 기둥·공으로 얼굴 가림) 제외 41종 + 표정 16종 → (자세,표정) 중복 0. "
    "누끼는 v164~v165의 테두리 색 표본 + 플러드필 방식 그대로(분홍·보라 유니폼 내부 불투명 유지), 400×400(내용 높이 390·중심 200,200·하단 395) 정규화 — "
    "마젠타 잔여 0·테두리 접촉 0, 다이빙 2장(p681 264·p692 306)만 폭 제한으로 낮다. "
    "재생성 2장: p676(빈 흰 작전판만 크게 그려져 얼굴 가림 → 이마에 손 얹고 먼 곳 보는 자세), p680(옆에 알 수 없는 노란 구조물 → 두 손 입에 대고 외치는 자세). "
    "head 썸네일 59장 동시 교체(264px) — 템플릿 매칭 + 어긋난 15장(p638·p645·p650·p653·p657·p663·p674·p675·p676·p678·p684·p690·p691·p696·p699) 실루엣 머리 중심으로 재계산. "
    "검증: 59장 전신/헤드 몽타주 눈 검수, 원본↔신규 페어 20장 키트 색 확인, 로컬 844×390 실클릭 — 마이팀 head 18/18 로드·선수 상세·이적 협상실 신규 p680 전신 표시, "
    "390×844 가로 전환 안내 정상, 신규 자산 118장 HTTP 200, 콘솔 오류 0·404 0 · ?v=166&b=194 · CACHE dot-soccer-v166-20261213-1"
)

CHANGED = [int(l.strip()[1:]) for l in open('/workspace/downloads/v166/remaining_59.txt') if l.strip()]

FILES = ['index.html', 'sw.js', 'manifest.webmanifest', 'HANDOFF.md',
         'scripts/v166_check.py', 'scripts/v166_push.py']
for n in CHANGED:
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
