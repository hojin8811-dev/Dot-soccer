#!/usr/bin/env python3
"""v188 배포 — GitHub Git Data API 로 blob→tree→commit→ref.
origin/main 최신 base_tree(92a00a44 · v187) 위에 v188 변경 파일만 얹는다(다른 변경 보존).
블롭 업로드는 재개 가능(shas 캐시).
  MSG="…" python3 scripts/v188_push.py
"""
import base64, json, os, subprocess

REPO = 'hojin8811-dev/Dot-soccer'
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BRANCH = 'main'
CACHE = os.path.join(ROOT, 'blobs_v188.json')


def default_msg():
    return (
        "feat(v188): al-office 공용 에셋 3종 적용 — 2.5D 아이콘·골드 버튼 / 전광판·잔디·골 VFX / 실제 BGM·효과음\n\n"
        "호진 지시: hojin8811-dev/al-office 공용 에셋 창고(v2.5.0)의 확정 3개 영역을 적용하고 v188 배포·검증.\n"
        "선수 등급 카드 프레임(East/Silver/Gold/Legend)은 제외(호진 지정), 우측 로비 타일 레이아웃 개편은 미확정이라 구조 유지.\n"
        "경기 밸런스·판정(xG·골 확률·트래핑·체력 곡선)·경제 수치는 한 줄도 건드리지 않았다 — 그림·폰트·소리·버튼 배경만.\n"
        "작업 기준 origin/main = 92a00a44(v187) · 로컬/원격 트리 2,780블롭 해시 일치 · v185 css·v187 사전 100% 보존.\n\n"
        "① 2.5D 컬러 아이콘 + 입체 골드 버튼 — 로비 좌측 탭 5 · 우측 타일 4 모서리 · 상단바 화폐/상점/우편/쿠폰 · 작은 버튼 4.\n"
        "   킥오프(FA컵은 트로피)는 btn_gold.webp 입체 금판을 배경으로(글자 진한 갈색 + 하이라이트).\n"
        "② 경기장 — DSEG7Classic 전광판(점수·시계·승부차기) · grass_turf.webp 를 중계뷰 14개 원근 띠 / 사선뷰 픽셀 변환으로\n"
        "   soft-light 30% 타일링(줄무늬·라인·바둑알 시인성 유지) · levelup_ring.png 골 VFX(지면 평면 변환 · 1.05초 · 선수 뒤).\n"
        "③ 실제 BGM·효과음 — al-office BGM 3곡(로비/경기/빅매치 · 30초 루프)으로 교체, ogg 미지원이면 기존 mp3 → 합성 BGM 폴백.\n"
        "   효과음 18종(ogg→mp3 112k)을 js/v188.js 가 decodeAudioData 로 캐시하고 SND 마스터로만 재생 — 음소거·리미터·덕킹 그대로,\n"
        "   미디코드/미지원/음소거면 false 로 기존 합성음 폴백. 전역 UI 클릭음 신설(이벤트 위임 · 50ms 스로틀) + 구매/코인/카드/박수.\n\n"
        "검증 scripts/v188_check.py (844×390 실클릭 · 헤드리스 크로미움 · 섹션별):\n"
        "A 10 버전·캐시(쿼리 314곳 ?v=188&b=219 · CACHE dot-soccer-v188-20261215-1 · v185 css·v187 사전 보존 · DS.VER v188/b=219 · 에셋 반입)\n"
        "B 3 js 문법 0 · 부팅 콘솔 0 · 404 0   C 7 로비(탭 5 · 타일 4 · 골드 버튼 · 넘침 0px)\n"
        "D 3 실클릭 효과음(played 1 · ui 디코드 · 음소거 중 재생 0)   E 6 전광판 DSEG7 · BGM ogg 루프 · 잔디 on/off · 200 응답\n"
        "F 4 90분 실경기 완주 → 결과서 · 골 순간 VFX 3/3 · 넘침 0   G 1 영어 로비 넘침 0\n"
        "합계 34 PASS / 0 FAIL · 콘솔 0 · 404 0. 스크린샷 /workspace/downloads/v188/."
    )


MSG = os.environ.get('MSG') or default_msg()

FILES = [
    'index.html',
    'sw.js',
    'manifest.webmanifest',
    'HANDOFF.md',
    'css/v188.css',
    'js/v188.js',
    'js/game.js',
    'js/match.js',
    'js/bgm.js',
    'scripts/v188_check.py',
    'scripts/v188_probe.py',
    'scripts/v188_live.py',
    'scripts/v188_push.py',
    'assets/al/bgm/bgm_battle_tense.ogg',
    'assets/al/bgm/bgm_lobby_bright.ogg',
    'assets/al/bgm/bgm_sports_upbeat.ogg',
    'assets/al/fonts/DSEG7Classic-Bold.woff2',
    'assets/al/fonts/DSEG7Classic-Regular.woff2',
    'assets/al/fonts/OFL.txt',
    'assets/al/icons/castle_fort.webp',
    'assets/al/icons/chest_treasure.webp',
    'assets/al/icons/coins_pile.webp',
    'assets/al/icons/contract_scroll.webp',
    'assets/al/icons/crown_imperial.webp',
    'assets/al/icons/energy_drink.webp',
    'assets/al/icons/gift_box.webp',
    'assets/al/icons/hourglass_turn.webp',
    'assets/al/icons/letter_dispatch.webp',
    'assets/al/icons/magnifying_glass.webp',
    'assets/al/icons/potion_heal.webp',
    'assets/al/icons/scroll_tactic.webp',
    'assets/al/icons/shield_emblem.webp',
    'assets/al/icons/soccer_ball.webp',
    'assets/al/icons/stadium_ticket.webp',
    'assets/al/icons/star_badge.webp',
    'assets/al/icons/swords_crossed.webp',
    'assets/al/icons/tactics_board.webp',
    'assets/al/icons/trophy_gold.webp',
    'assets/al/icons/whistle_gold.webp',
    'assets/al/sfx/applause.mp3',
    'assets/al/sfx/ball_kick.mp3',
    'assets/al/sfx/card_flip.mp3',
    'assets/al/sfx/card_place.mp3',
    'assets/al/sfx/coin.mp3',
    'assets/al/sfx/coin_burst.mp3',
    'assets/al/sfx/crowd_cheer.mp3',
    'assets/al/sfx/defeat.mp3',
    'assets/al/sfx/fanfare_short.mp3',
    'assets/al/sfx/glove_catch.mp3',
    'assets/al/sfx/goal.mp3',
    'assets/al/sfx/levelup.mp3',
    'assets/al/sfx/purchase.mp3',
    'assets/al/sfx/select_soft.mp3',
    'assets/al/sfx/ui_click.mp3',
    'assets/al/sfx/ui_confirm.mp3',
    'assets/al/sfx/victory.mp3',
    'assets/al/sfx/whistle.mp3',
    'assets/al/textures/grass_turf.webp',
    'assets/al/ui/btn_gold.webp',
    'assets/al/vfx/levelup_ring.png',
    'assets/al/vfx/sparkle.png',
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
        raise SystemExit('원격 main 이 %s 가 아니다(현재 %s) — 최신 위에 다시 얹어야 한다' % (want, head))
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
