#!/usr/bin/env python3
"""v197 배포 — GitHub Git Data API 로 blob→tree→commit→ref.
origin/main 최신(5cfd9778 · v196) 위에 v197 변경 파일만 얹는다(다른 변경 보존).

  python3 scripts/v197_push.py               # BASE_SHA 기본 5cfd9778
  BASE_SHA=<sha> python3 scripts/v197_push.py
"""
import base64, json, os, subprocess

REPO = 'hojin8811-dev/Dot-soccer'
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BRANCH = 'main'
CACHE = os.path.join(ROOT, 'blobs_v197.json')


def default_msg():
    return (
        "feat(v197): 경기력 4차(박스 진입·크로스 존) + 마이팀 감독카드 영문 잘림·오역 마감\n\n"
        "① 감독카드 오역: en/ es/ vi/ pt/ zh-TW 사전의 \"상세\" 가 particular·cụ thể·especial·特別的 로\n"
        "   번역돼 'Manager room · particular ›' 로 보였다 → Details/Detalles/Detalhes/Chi tiết/詳細.\n"
        "② 감독카드 잘림: 카드 폭 283px 중 [감독실 · 상세 ›] 버튼이 123px 를 먹어 이름 칸이 38px 만 남았다\n"
        "   ('Director Kim Doo-sik' 필요 100px → 'Direc…', 'No additional stat buffs · Tactic card ×3' 129/87).\n"
        "   비한국어에서만 버튼을 다음 줄로 내려 이름 98/98 · 한 줄 82/82 로 잘림 0(한국어 배치 그대로).\n"
        "③ 경기력 4차(V197): 패스 성공률·1:1 돌파·스루패스 성공(중원 이후 +6~8%), 공격 지역 태클 -12%,\n"
        "   크로스 존(|x-50|>21 · 진행도 0.56 · 거리 44) 활성화, 박스 선진입 유지 5초, 얼리 크로스 축소(0.75→0.25).\n"
        "   같은 시드 30경기 A/B: 팀당 슛 5.90→6.17 · 박스 슛 0.87→0.93 · 크로스 0.57→1.07 · 득점 2.40→2.50 · 0슛 0.\n"
        "   ※ 목표(팀당 7.5~9.5) 미달: 28m 안 결정 4.6회/경기 · 파이널 서드 진입 6.9회가 병목(다음 버전 과제).\n\n"
        "검증 scripts/v197_check.py (844×390 실클릭 · 7개 언어): A~F 74 PASS / 0 FAIL · 콘솔 0 · 404 0.\n"
        "스크린샷 /workspace/downloads/v197-live/.\n"
    )


MSG = os.environ.get('MSG') or default_msg()

FILES = [
    'index.html',
    'sw.js',
    'manifest.webmanifest',
    'HANDOFF.md',
    'css/v197.css',
    'js/i18n/v197-tags.js',
    'js/game.js',
    'js/match.js',
    'scripts/v197_sim.py',
    'scripts/v197_check.py',
    'scripts/v197_ui_probe.py',
    'scripts/v197_diag.py',
    'scripts/v197_push.py',
    'scripts/v197_live.py',
]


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
    want = os.environ.get('BASE_SHA', '5cfd9778')
    if want and not head.startswith(want):
        raise SystemExit('원격 main 이 %s 가 아니다(현재 %s)' % (want, head))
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
