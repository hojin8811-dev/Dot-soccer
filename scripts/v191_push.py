#!/usr/bin/env python3
"""v191 배포 — GitHub Git Data API 로 blob→tree→commit→ref.
origin/main 최신(v190 d6b3aab7) 위에 v191 변경 파일만 얹는다(다른 변경 보존).
  MSG="…" BASE_SHA=d6b3aab7 python3 scripts/v191_push.py
"""
import base64, json, os, subprocess

REPO = 'hojin8811-dev/Dot-soccer'
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BRANCH = 'main'
CACHE = os.path.join(ROOT, 'blobs_v191.json')


def default_msg():
    return (
        "feat(v191): 우편함 아이콘 복구 · BGM mp3 원복 · 클럽/이적시장 통폐합 · 로비 미니버튼 말줄임 0 · 로비 구단 정보판\n\n"
        "① 우편함 아이콘 복구 — assets/al/icons/letter_dispatch.webp 누끼가 깨져(alpha 가시 1.8%) 상단바에서 투명했던 것 → 선명한 2.5D 편지 아이콘(alpha 57.7%)으로 교체.\n"
        "② BGM 원복 — js/bgm.js MP3 레이어를 v188 ogg(al-office)에서 기존 assets/bgm/lobby.mp3 · match.mp3 로 되돌림(v188 효과음 18종 유지).\n"
        "③ 클럽·이적시장 통폐합 — 클럽: 메디컬 센터 제거(라커룸 시너지·팀 컨디션·처방 아이템 → 구단 사무국 통합), 유소년 아카데미 → 이적시장 이동.\n"
        "   클럽 4채(감독실/전술연구소 · 훈련장·2군실 · 명예의 전당 · 구단 사무국) / 이적시장 3채(영입·스카우트 · 방출·계약 창구 · 유소년 아카데미).\n"
        "   이적 협상실 + 스카우트 사무소 → '영입 · 스카우트' 한 채로 통합(중복 갱신 버튼 1개). 유소년 아카데미는 3R 해금 유지(shop:youth 🔒 3R 개방).\n"
        "④ 로비 하단 미니버튼 말줄임 0 — 중복 스카우팅 버튼 제거, 라벨 축약(일정 · 순위 · 전술 덱 · 광고 회복 +10 (3/3)), flex-shrink 0 으로 '...' 0.\n"
        "⑤ 로비 우측 정보판 — 중복 2×2 타일 4장 제거 → 다음 상대 스카우트(경계 선수·주 루트·전술 약점) · 오늘 경기 미션(실제 배정 미션과 보상) · 리그 미니 순위표(우리 팀 기준 5팀).\n"
        "   오늘 경기 미션은 시즌·라운드 시드로 고정 배정해 cfg.v44.missionKey 로 경기 미션과 일치. 7개 언어(ko·en·ja·zh-TW·vi·es·pt) 지원.\n\n"
        "검증 scripts/v191_check.py (844×390 실클릭 · 헤드리스 크로미움): 97 PASS / 0 FAIL · 콘솔 0 · 404 0.\n"
        "C 7개 언어 정보판 카드 3 · 잘림 0 · 미니버튼 말줄임 0 · 비한국어 한글 0 · 우편함 아이콘 alpha 57.7% · D 1R 정보판·잠금 토스트 ·\n"
        "E 클럽 4채+사무국 메디컬 통합 · F 이적시장 3채(2R 유소년 잠금·토스트 / 통합 영입·스카우트 중복 버튼 1) · G 로비 미션 = 경기 미션 · H BGM lobby.mp3·ogg 요청 0.\n"
        "스크린샷 /workspace/downloads/v191/.\n"
    )


MSG = os.environ.get('MSG') or default_msg()

FILES = [
    'index.html',
    'sw.js',
    'manifest.webmanifest',
    'HANDOFF.md',
    'assets/al/icons/letter_dispatch.webp',
    'css/v191.css',
    'js/i18n/v191-tags.js',
    'js/bgm.js',
    'js/v114.js',
    'js/game.js',
    'js/match.js',
    'scripts/v191_check.py',
    'scripts/v191_live.py',
    'scripts/v191_push.py',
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
