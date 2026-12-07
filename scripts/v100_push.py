#!/usr/bin/env python3
"""v100 배포 — GitHub Git Data API 로 blob→tree→commit→ref (fast-forward).

git push 가 HTTP 413 으로 막히는 환경이라 Data API 를 쓴다(v42~v97 동일 방식).

사용:
  python3 scripts/v100_push.py                 # 코드 + 하네스 + 캡처
  ONLY=preview/v100 python3 scripts/v100_push.py
  FILES='index.html,sw.js' python3 scripts/v100_push.py
"""
import base64, json, os, subprocess

REPO = 'hojin8811-dev/Dot-soccer'
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BRANCH = 'main'
MSG = os.environ.get('MSG') or (
    "feat(v100): 시안 A BGM 3테마(로비·경기·빅매치 · 클라이맥스 레이어) · 왼쪽 플로팅 2.5D 독 · 2.5D 탭 아이콘 5종 · 2.5D 구단 엠블럼 9종 · 유소년 성장 완화 · 대표팀 차출 순환 · 빅클럽 오퍼 현실화 "
    "① tmp/bgm-preview/engine.js 에서 귀로 검증한 시안 A 엔진을 js/bgm.js 로 정식 이식 — 사이드체인 펌핑(pumpA 0.58 · pumpB 0.45) · LFO 비브라토(리드 5.3Hz/11센트 · 브라스 5.6/7 · 스트링 5.4/6 · 패드 0.21 코러스) · 브라스 4겹·스트링 5겹 앙상블 · 스타디움 클랩·심벌 크래시·탐 필인·팀파니·리스너 · 폰 스피커 보정 EQ(−3.5@95 · HP62 · −2.6@210 · +4~6@1.1k · +3.2@2.6k) → 컴프(3.2:1) → 리미터(20:1) — 로비 F장조 100BPM 12마디 · 경기 A단조 132BPM 16마디 · 빅매치 D단조 136BPM 16마디 "
    "② 빅매치 연동 — FA컵·대륙·월드컵 결승 · 리그 최종전 · 숙적 더비 · 올스타전 · 고별전 → 'bigmatch'(판정 bigMatchInfo() → cfg.v100 {big,why}) "
    "③ 클라이맥스 레이어 — 후반 80분 이후(또는 74분 1점차) 16분 하이햇·클랩·브라스 옥타브 겹침 자동 토글(step 16프레임마다 — qaStep·qaSim 에서도 동일) "
    "④ 플로팅 2.5D 독 — 좌측 둥근 반투명 글래스 독(left 5 · top 47 · w68) · 2.5D 탭 아이콘 5종(assets/ui/tab-*.webp 128px · 3.5~5.3KB) · 선택 탭 골드 링+글로우 · 메인 여백 84px · 844×390/740×360 겹침 0 "
    "⑤ 2.5D 구단 엠블럼 9종(assets/emblems/em-*.webp 128px · 2.4~5.1KB) — 둥근 타일 + 유니폼 색 테두리·글로우 · 벡터 방패 폴백 유지 · 로드 완료 시 열린 캔버스 전부 재도색 "
    "⑥ 유소년 DS.YOUTH_EXP_MULT 2.2 → 1.38(38경기 Lv.2 — 폭주 완화 · 문구 실제 값 일치) "
    "⑦ 대표팀 차출 시즌 1인 1회 + 포지션 그룹(FW→MF→DF→GK) 순환 선발(natAce) "
    "⑧ 빅클럽 오퍼 시장가 ×2.2 → ×1.05~1.15(백원 반올림 클램프 · 선수·시즌 고정 난수 · ×2.2 잔재 0) "
    "브리프 나머지 4건(데드락·전술바·밀당·사기)은 v99 적용분 유지 + 회귀 확인 "
    "검증 scripts/v100_check.py 60/60(BGM 실출력 RMS 3테마 · 독 겹침 0 · 엠블럼 9종 · 유소년 38경기 Lv.2 · 차출 12회 중복 0 · 오퍼 배율 · 빅매치 판정 7 · 실경기 90분 · 클라이맥스 자동 78분 · __DS_ERRS 0) · 6경기 평균 1.83골 · 캡처 preview/v100/ · ?v=100&b=111 · SW dot-soccer-v100-20261207")

FILES = [
    'index.html', 'manifest.webmanifest', 'sw.js', 'css/style.css',
    'js/data.js', 'js/pvp.js', 'js/match.js', 'js/bgm.js', 'js/game.js', 'js/iap.js',
    'assets/ui/tab-home.webp', 'assets/ui/tab-smatch.webp', 'assets/ui/tab-squad.webp',
    'assets/ui/tab-club.webp', 'assets/ui/tab-shop.webp',
    'assets/emblems/em-flame.webp', 'assets/emblems/em-star.webp', 'assets/emblems/em-bolt.webp',
    'assets/emblems/em-crown.webp', 'assets/emblems/em-ball.webp', 'assets/emblems/em-wave.webp',
    'assets/emblems/em-claw.webp', 'assets/emblems/em-moon.webp', 'assets/emblems/em-laurel.webp',
    'HANDOFF.md', 'README.md',
    'scripts/v100_check.py', 'scripts/v100_push.py', 'scripts/v100_dev.py',
]
d = 'preview/v100'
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
    print('head', head)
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
    nt = gh(['repos/%s/git/trees' % REPO, '-X', 'POST'], {'base_tree': head, 'tree': tree})
    print('tree', nt['sha'])
    commit = gh(['repos/%s/git/commits' % REPO, '-X', 'POST'], {
        'message': MSG, 'tree': nt['sha'], 'parents': [head],
    })
    print('commit', commit['sha'])
    upd = gh(['repos/%s/git/refs/heads/%s' % (REPO, BRANCH), '-X', 'PATCH'],
             {'sha': commit['sha'], 'force': False})
    print('ref', upd['object']['sha'])


main()
