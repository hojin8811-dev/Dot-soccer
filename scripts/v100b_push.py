#!/usr/bin/env python3
"""v100b 배포 — GitHub Git Data API 로 blob→tree→commit→ref (fast-forward).

git push 가 HTTP 413 으로 막히는 환경이라 Data API 를 쓴다(v42~v100 동일 방식).

사용:
  FILES='index.html,sw.js,js/data.js' python3 scripts/v100b_push.py
  python3 scripts/v100b_push.py            # HANDOFF·README·캡처 포함
"""
import base64, json, os, subprocess

REPO = 'hojin8811-dev/Dot-soccer'
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BRANCH = 'main'
MSG = os.environ.get('MSG') or (
    "feat(v100b): 선수 초상화 700종 연결(p501~p700 · 필드 180 + GK 20) · 리그 전체 얼굴 중복 방지 "
    "① 새 초상화 200장(910fd0b) 코드 연결 — PIC_MAX 500 → 700(PIC_META 1~700 자동) · GK_PORTRAITS 80종(6·15·20 · 294~330 · 331~350 · 681~700) · FIELD_PORTRAITS 620종 · p681~p700 은 골키퍼 장갑·패딩 유니폼 확인 후 GK 풀 · assets/portraits/pools.json count 700 동기화 "
    "② DS.assignGlobalUniquePics(list, used) / DS.freeFacePicks(pos, used, n) 신설 — 목록 안 + 이미 쓰는 모든 얼굴을 피해 배정 "
    "③ game.js 얼굴 장부(S.faceBook) — 1·2부 39개 구단마다 GK 1 + 필드 10을 시즌 예약, buildAwaySquad 가 같은 번호를 그대로 사용(같은 구단 = 같은 얼굴 · 구단끼리·우리 팀과 겹침 0) "
    "④ 유소년 인테이크 · 이적시장 매물 · 스카우트 후보 · 일반 영입/승격 모두 전역 used 를 피해 배정(freshMarketListings · ensureUniquePic) "
    "⑤ 부팅·세이브 로드 normalizeFaces() — 장부 없는 옛 세이브의 중복 얼굴만 정리(겹치지 않는 얼굴은 유지) "
    "⑥ PvP 코드 v2(초상화 10비트 · 상한 1023)로 700번까지 왕복 보존, 옛 v1 코드(9비트)도 계속 읽음 "
    "검증 scripts/v100b_check.py (초상화 1,400장 HTTP 200 · 새 게임 458명 중복 0 · 39개 구단 감사 · 옛 세이브 정리 · 시즌 넘김 0 · PvP 700/699 왕복 · 실경기 90분 · __DS_ERRS 0) · ?v=100&b=112 · SW dot-soccer-v100b-20261207")

FILES = [
    'index.html', 'sw.js', 'manifest.webmanifest',
    'js/data.js', 'js/game.js', 'js/pvp.js',
    'assets/portraits/pools.json',
    'scripts/v100b_check.py', 'scripts/v100b_push.py',
    'HANDOFF.md', 'README.md',
]
d = 'preview/v100b'
SHOT_DIR = os.path.join(ROOT, d)
if os.path.isdir(SHOT_DIR):
    FILES += [d + '/' + f for f in sorted(os.listdir(SHOT_DIR)) if f.endswith('.png') and not f.startswith('_')]

only = os.environ.get('ONLY')
if only:
    FILES = [f for f in FILES if f.startswith(only)]
fl = os.environ.get('FILES')
if fl:
    FILES = [x.strip() for x in fl.split(',') if x.strip()]


def gh(args, payload=None):
    cmd = ['gh', 'api'] + args
    if payload is not None:
        p = subprocess.run(cmd + ['--input', '-'], input=json.dumps(payload),
                           capture_output=True, text=True)
    else:
        p = subprocess.run(cmd, capture_output=True, text=True)
    if p.returncode != 0:
        raise SystemExit('gh api failed: ' + p.stderr[:800])
    out = p.stdout.strip()
    return json.loads(out) if out else {}


def main():
    ref = gh(['repos/%s/git/ref/heads/%s' % (REPO, BRANCH)])
    head = ref['object']['sha']
    base_tree = gh(['repos/%s/git/commits/%s' % (REPO, head)])['tree']['sha']
    print('head', head, 'tree', base_tree)
    tree = []
    for rel in FILES:
        path = os.path.join(ROOT, rel)
        if not os.path.exists(path):
            raise SystemExit('missing ' + rel)
        with open(path, 'rb') as f:
            data = f.read()
        b = gh(['repos/%s/git/blobs' % REPO, '-X', 'POST'], {
            'content': base64.b64encode(data).decode('ascii'),
            'encoding': 'base64',
        })
        tree.append({'path': rel, 'mode': '100644', 'type': 'blob', 'sha': b['sha']})
        print(' blob', rel, len(data), b['sha'][:8])
    nt = gh(['repos/%s/git/trees' % REPO, '-X', 'POST'], {'base_tree': base_tree, 'tree': tree})
    print('tree', nt['sha'])
    commit = gh(['repos/%s/git/commits' % REPO, '-X', 'POST'], {
        'message': MSG, 'tree': nt['sha'], 'parents': [head],
    })
    print('commit', commit['sha'])
    upd = gh(['repos/%s/git/refs/heads/%s' % (REPO, BRANCH), '-X', 'PATCH'],
             {'sha': commit['sha'], 'force': False})
    print('ref', upd['object']['sha'])


main()
