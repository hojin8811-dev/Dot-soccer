#!/usr/bin/env python3
"""v196 배포 — GitHub Git Data API 로 blob→tree→commit→ref.
origin/main 최신(e9d95ff9 · v195) 위에 v196 변경 파일만 얹는다(다른 변경 보존).

  python3 scripts/v196_push.py               # BASE_SHA 기본 e9d95ff9
  BASE_SHA=<sha> python3 scripts/v196_push.py
"""
import base64, json, os, subprocess

REPO = 'hojin8811-dev/Dot-soccer'
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BRANCH = 'main'
CACHE = os.path.join(ROOT, 'blobs_v196.json')


def default_msg():
    return (
        "feat(v196): UI·다국어 마감 6건 + 결과서 전술→xG 인과 블록 + 로비 자동 로테이션\n\n"
        "① 교체창(844×390): 행 26→21px·목록 104→calc(100vh-205px)로 선발 11명 전원이 한눈에,\n"
        "   우측 스크롤바 자리 상시 확보(10px), 선수를 골라 다시 그려도 scrollTop 유지.\n"
        "   문구를 '현재 {m}분 · 스코어 {s} · 체/컨' 키로 분리해 7개 언어 번역.\n"
        "② 영어 로마자 일괄 교정: Hyun Jae/21Bun·Che/Keon·Michuljeon·Tokeu·Hoebok·Cheryeok·\n"
        "   Seukoeo·Naengjeong(팀컬러) 0건. en·ja·zh-TW·vi·es·pt 실경기 확인.\n"
        "③ 로비 순위 문구: '이기면 9위 → 최대 2위' → '현재 9위 · 이기면 최대 2위'(화살표 제거).\n"
        "④ 경기 하단 해설: 티커 24→34px·2줄 클램프로 en 133자·ja 96자 잘림 0, 해설 바/[로그]를\n"
        "   누르면 최근 60줄 '경기 해설 기록' 시트.\n"
        "⑤ 창단: 뽑기 확인 5행이 하단 버튼에 가리지 않게(간격 −25 → +9px), 국가 시트는 스크림\n"
        "   터치를 막아 반드시 카드로 선택(바깥 터치로 기본 국가 진행되던 것).\n"
        "⑥ 마이팀 팀컬러 줄·로비 컨디션 바 문구 번역, 경기 중 잠긴 ×4🔒는 무반응 대신 상점 오픈 예정 토스트.\n"
        "⑦ 결과서 '전술 → xG': 카드·팀 토크·지시·전술 변경·비서 제보를 개입으로 표본화해\n"
        "   개입 전 페이스 대비 12분 창 기여 xG를 한 블록으로. 개입 없으면 '기본 전술 유지',\n"
        "   킥오프 전 개입뿐이면 '전후 비교 기준 없음'(±0.00 표기 안 함).\n"
        "⑧ 로비 [자동 로테이션 ON/OFF](기본 OFF·세이브): 켜면 킥오프 때 컨디션 35 이하 선발만\n"
        "   같은 자리·적성 벤치(컨디션 35 초과)로 자동 교체하고 인원을 토스트로 알린다(포지션 붕괴 0).\n\n"
        "검증 scripts/v196_check.py (844×390 실클릭 · 헤드리스 크로미움): A~K 79 PASS / 0 FAIL ·\n"
        "콘솔 0 · 404 0. 스크린샷 /workspace/downloads/v196-live/.\n"
        "남은 한계: 마이팀 우측 감독 카드(Direc…/No additional stat buffs)·Manager room 오역은 범위 밖.\n"
    )


MSG = os.environ.get('MSG') or default_msg()

FILES = [
    'index.html',
    'sw.js',
    'manifest.webmanifest',
    'HANDOFF.md',
    'css/v196.css',
    'js/i18n/v196-tags.js',
    'js/game.js',
    'js/match.js',
    'scripts/v196_check.py',
    'scripts/v196_probe.py',
    'scripts/v196_probe2.py',
    'scripts/v196_probe3.py',
    'scripts/v196_push.py',
    'scripts/v196_live.py',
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
    want = os.environ.get('BASE_SHA', 'e9d95ff9')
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
