#!/usr/bin/env python3
"""v186 배포 2차 — HANDOFF 갱신 + 라이브 확인 스크립트 추가(본체 커밋 위)."""
import base64, json, os, subprocess

REPO = 'hojin8811-dev/Dot-soccer'
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CACHE = os.path.join(ROOT, 'blobs_v186b.json')
MSG = os.environ.get('MSG') or (
    "docs(v186): HANDOFF 배포 기록 — 커밋 136183b5 · Pages built · 라이브 md5 일치 · 라이브 844×390 14 PASS\n\n"
    "index.html 598b4cf7 · js/match.js 04565446 · js/game.js 207a612a · sw.js 2e8daef4 · js/i18n/v186-tags.js aff21e8e\n"
    "· css/v185.css 8976870c (로컬 = 라이브).\n"
    "scripts/v186_live.py 추가 — 실제 Pages 실클릭: DS.VER v186 · v185 css 적용 · 벤치 7/7 · 실경기 90분 결과서\n"
    "선방 2 : 0(우리 : 상대) = 엔진 값 · 모멘텀 40~81(고정 0/10,437) · 세트피스 코너 3회 박스 수 최대 8 · 후방 커버 0.46\n"
    "· 승부차기 정규·서든데스 순서·스코어·키커 일치 위반 0 · 콘솔 0 · 404 0."
)
FILES = ['HANDOFF.md', 'scripts/v186_live.py', 'scripts/v186_push2.py']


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


cache = json.load(open(CACHE)) if os.path.exists(CACHE) else {}
head = gh(['repos/%s/git/ref/heads/main' % REPO])['object']['sha']
print('head', head, flush=True)
for rel in FILES:
    if rel in cache:
        continue
    data = open(os.path.join(ROOT, rel), 'rb').read()
    b = gh(['repos/%s/git/blobs' % REPO, '-X', 'POST'],
           {'content': base64.b64encode(data).decode('ascii'), 'encoding': 'base64'})
    cache[rel] = b['sha']
    json.dump(cache, open(CACHE, 'w'))
    print(' blob', rel, len(data), b['sha'][:8], flush=True)
tree = [{'path': rel, 'mode': '100644', 'type': 'blob', 'sha': cache[rel]} for rel in FILES]
nt = gh(['repos/%s/git/trees' % REPO, '-X', 'POST'], {'base_tree': head, 'tree': tree})
commit = gh(['repos/%s/git/commits' % REPO, '-X', 'POST'], {'message': MSG, 'tree': nt['sha'], 'parents': [head]})
print('commit', commit['sha'], flush=True)
upd = gh(['repos/%s/git/refs/heads/main' % REPO, '-X', 'PATCH'], {'sha': commit['sha'], 'force': False})
print('ref', upd['object']['sha'], flush=True)
