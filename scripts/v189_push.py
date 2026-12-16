#!/usr/bin/env python3
"""v189 배포 — GitHub Git Data API 로 blob→tree→commit→ref.
origin/main 최신(v188 df8822a0) 위에 v189 변경 파일만 얹는다(다른 변경 보존).
  MSG="…" BASE_SHA=df8822a0 python3 scripts/v189_push.py
"""
import base64, json, os, subprocess

REPO = 'hojin8811-dev/Dot-soccer'
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BRANCH = 'main'
CACHE = os.path.join(ROOT, 'blobs_v189.json')


def default_msg():
    return (
        "feat(v189): 140초 배속 기억 · 창단 뽑기 에이스 연출 · 해금 순간 1컷 비서 안내 · 1R→2R→3R 단계 해금\n\n"
        "호진 지시 v189 패치 4종 + 추가 지시(첫 브리핑 6단계 장문 → 1컷, 해금 순간마다 해당 기능만 1컷 안내).\n"
        "작업 기준 origin/main = df8822a0(v188) — v185 css · v187 사전 · v188 al-office 에셋/사운드 100% 보존.\n\n"
        "① 경기 시간 140초 & 배속 기억 — MATCH_SECONDS 168→140(×1 140초 · ×2 70초 · ×4 35초), 체력 소모 항은 96/MATCH_SECONDS 로\n"
        "   정규화돼 있어 경기 총 소모량은 그대로. 새 경기 시작 시 무조건 ×1 리셋하던 것을 삭제하고 직전 경기에서 고른 배속\n"
        "   (×1·×2·×4, 잠긴 ×4 제외)을 localStorage('dot-soccer-match-speed-v1')로 기억, 최초 기본값은 ×2.\n"
        "② 창단 뽑기(3/3) 긴장감 연출 — 카드 딜인·숨쉬는 뒷면·공개 밝기/팝, 금급 금빛 호흡 글로우, 에이스(최고 OVR·동점 잠재) 보랏빛 글로우 +\n"
        "   '✨ 에이스 발탁!' 배지(뒤집기 전 미노출), flip=card_flip · 에이스=fanfare · 5장 완료=victory(v188 효과음). [뽑기 끝내기] 즉시 활성 유지.\n"
        "③ 첫 브리핑 압축 — 6단계 장문 → 1컷(비서 인사 + '지금은 마이팀에서 선수 확인+바로 킥오프'). 백과사전 자동 팝업 제거,\n"
        "   [? 가이드]·비서실 재시청은 그대로. 2R/3R 해금 순간에도 비서 1컷 안내(해당 기능만).\n"
        "④ 1R→2R→3R 단계별 해금 — 1R 공식전+마이팀 / 2R 이적시장·스카우팅·전술 덱 / 3R 클럽·S매치·유소년·전체.\n"
        "   잠긴 탭·타일·미니버튼은 자물쇠+2R/3R 개방 배지, 클릭 시 안내 토스트. 기존 세이브·?admin=1·?unlock=1·[? 가이드]의 [모두 열기]는 전체 개방.\n\n"
        "검증 scripts/v189_check.py (844×390 실클릭 · 헤드리스 크로미움 · A/B/C/D1/D2/E): 66 PASS / 0 FAIL · 콘솔 0 · 404 0.\n"
        "D1: ×2 기본 시작 → ×1 저장 → ×1 90분 완주 141.7초 → 2R 해금 1컷 → 2R 로비.\n"
        "D2: ×1 기억 시작 → ×2 저장 → ×2 90분 완주 74.0초 → 3R 해금 1컷 → 3R 전체 개방. 스크린샷 /workspace/downloads/v189/."
    )


MSG = os.environ.get('MSG') or default_msg()

FILES = [
    'index.html',
    'sw.js',
    'manifest.webmanifest',
    'HANDOFF.md',
    'css/v189.css',
    'js/i18n/v189-tags.js',
    'js/game.js',
    'js/match.js',
    'js/v188.js',
    'js/bgm.js',
    'scripts/v189_check.py',
    'scripts/v189_live.py',
    'scripts/v189_push.py',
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
    want = os.environ.get('BASE_SHA')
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
