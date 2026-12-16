#!/usr/bin/env python3
"""v190 배포 — GitHub Git Data API 로 blob→tree→commit→ref.
origin/main 최신(v189 49896f00) 위에 v190 변경 파일만 얹는다(다른 변경 보존).
  MSG="…" BASE_SHA=49896f00 python3 scripts/v190_push.py
"""
import base64, json, os, subprocess

REPO = 'hojin8811-dev/Dot-soccer'
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BRANCH = 'main'
CACHE = os.path.join(ROOT, 'blobs_v190.json')


def default_msg():
    return (
        "fix(v190): 경기 화면 844×390 마감(상단바·지시 줄) · S매치 모달 · 교체 추천서(GK·횟수·벤치) · 해설·통계 동기화 · 컨디션 완화\n\n"
        "호진 지시: v188 최종 마감 실플레이 리포트(76/100)의 반드시 고칠 것 5건 — \"축구맛 고\"로 v190 착수.\n"
        "작업 기준 origin/main = 49896f00(v189) — v185 css · v187 사전 · v188 에셋/사운드 · v189 140초/배속기억/창단뽑기/단계해금 100% 보존.\n\n"
        "① 경기 화면 CSS 마감 (css/v190.css 신규 · 순수 CSS)\n"
        "   - 상단바: 빠른 진행 버튼이 있는 경기에서 팀명이 꼬…/한 글자로 찌그러지고 en 은 0px 로 사라지던 것 → 좁은 가로(844×390·740×360·915×412)와\n"
        "     PC 프레임에서 도구 버튼 컴팩트 · .mt-mid flex:0 0 auto(점수·시계 보호) · 팀명 내용만큼 자리. DSEG7 17px·줄높이 1.2(잘림 방지).\n"
        "   - 우측 사이드바 [지시] 줄: 한 줄에 밀려 '균형·…' 로 잘리던 것 → 두 줄 그리드(1행 지시·슛 100%·조작 › / 2행 4항목 요약 전체 폭).\n"
        "② S매치 모달 가림 — 허브 건물 시트(스타디움 S1~S4 · 아레나 테마·타워·챌린지)의 경기 시작 버튼이 startMatch 를 바로 불러 #modal 이 남던 것.\n"
        "   v190CloseOverlaysForMatch() → startMatch()(킥오프 확정) · setTab('match') 진입 시 허브·모달·#m-overlay 닫기.\n"
        "③ 교체 추천서 — advRows 상한 min(ADV.maxRows, subsLeft) · GK 추천 제외(advTagsOf/advRows/advBestBench) ·\n"
        "   M.subState()/adviceState() 벤치에서 투입(used)·선발 중복 선수 제거(벤치 잔류·중복 표시 0).\n"
        "④ 해설·통계 동기화 — hudStatEvent(hudDirty+hudEvt) 로 슛·유효·선방·골 통계를 해설과 같은 프레임에 반영(updateHud 150ms 스로틀 evt 면 통과),\n"
        "   골 세리머니·하프타임에서도 HUD push. 슈팅 블록 판정을 logShot 앞으로 옮겨 블록 슛이 유효슈팅으로 세어지던 것 수정.\n"
        "⑤ 컨디션 붕괴 완화 — REST_GAIN 4→8(라운드 무료 휴식 +8 · 광고 +10과 조화) · COND_COST.L [17,20]→[15,18] (승10~12·무13~15·벤치+16·메디컬4·게이트30 유지).\n\n"
        "검증 scripts/v190_check.py (844×390 실클릭 · 헤드리스 크로미움 · A/B/C/D/E/F/G): 77 PASS / 0 FAIL · 콘솔 0 · 404 0.\n"
        "C 레이아웃 5조합(ko·en 844×390 · 740×360) 팀명 온전·잘림 0 · D S매치 모달 닫힘 · E 추천서 GK 제외·1회 상한·벤치 중복 0 ·\n"
        "F 해설-통계 지연 0ms · 블록 유효 가산 0 · G 실경기 8라운드 컨디션 93→…→69 (38대 붕괴 0 · 100 고정 0). 스크린샷 /workspace/downloads/v190/.\n"
    )


MSG = os.environ.get('MSG') or default_msg()

FILES = [
    'index.html',
    'sw.js',
    'manifest.webmanifest',
    'HANDOFF.md',
    'css/v190.css',
    'js/game.js',
    'js/match.js',
    'scripts/v190_check.py',
    'scripts/v190_cond_sim.py',
    'scripts/v190_probe.py',
    'scripts/v190_live.py',
    'scripts/v190_push.py',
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
