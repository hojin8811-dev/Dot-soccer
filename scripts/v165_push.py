#!/usr/bin/env python3
"""v165 배포 — GitHub Git Data API 로 blob→tree→commit→ref.
origin/main 최신 base_tree 위에 병합한다(v164 이하 변경 보존). 블롭 업로드는 재개 가능(shas 캐시).
  python3 scripts/v165_push.py
"""
import base64, json, os, subprocess

REPO = 'hojin8811-dev/Dot-soccer'
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BRANCH = 'main'
CACHE = '/workspace/ds-v165-work/blobs_v165.json'
MSG = os.environ.get('MSG') or (
    "feat(v165): 선수 초상화 100장 표정·포즈 다양화 배치6(필드 100 · 누적 641/700) — "
    "v152(41)·v153(100)·v154(100)·v155(101)·v163(100)·v164(100) 교체분 541장을 빼고 p531 이후 미교체 100장"
    "(p531~p636 구간에서 이미 바뀐 p535·p552·p569·p586·p603·p620 제외). pools.json gk 목록 대조 결과 이 구간 GK 0명(전원 필드). "
    "원본을 images --edit 레퍼런스로 인물 동일성(머리·피부·유니폼) 유지, 자세 풀 142종(기존 118 + 신규 24)에서 100종 전부 다름 + 표정 16종 → (자세,표정) 중복 0. "
    "누끼는 v164의 테두리 색 표본 + 플러드필 방식 그대로(분홍·자홍 유니폼 내부 불투명 유지), 400×400(내용 높이 390·중심 200,200·하단 395) 정규화. "
    "재생성 4장: p579(코너 깃발이 알 수 없는 노란 구조물로 나옴 → 한 손 허리·공 옆에), "
    "p589(골대 그물이 오른쪽에 잘려 남음 → 주장 완장 차는 자세), p596(누운 자세로 폭 제한에 걸려 높이 304 → 한 무릎 꿇고 공 위에 두 손), "
    "p623(쌓인 공 더미에 몸이 가려짐 → 두 손 뒤로·한 발 공 위). "
    "head 썸네일 100장 동시 교체(264px) — 템플릿 매칭 + 어긋난 13장(p549·p550·p572·p574·p577·p579·p583·p587·p599·p606·p610·p612·p625) 좌표 직접 지정. "
    "검증: 100장 전신/헤드 몽타주 눈 검수(마젠타 잔여 0·테두리 접촉 0·높이 390), 로컬 844×390 실클릭 — 마이팀 head 18/18 로드 OK·선수 상세 OK·이적시장 OK, "
    "신규 자산 200장 HTTP 200, 콘솔 오류 0·404 0 · ?v=165&b=193 · CACHE dot-soccer-v165-20261213-1")

CHANGED = [int(l.strip()[1:]) for l in open('/workspace/downloads/v165/batch6_list.txt') if l.strip()]

FILES = ['index.html', 'sw.js', 'manifest.webmanifest', 'HANDOFF.md',
         'scripts/v165_check.py', 'scripts/v165_push.py']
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
