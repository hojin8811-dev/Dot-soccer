#!/usr/bin/env python3
"""v180 배포 — GitHub Git Data API 로 blob→tree→commit→ref.
origin/main 최신 base_tree 위에 병합한다(다른 변경 보존). 블롭 업로드는 재개 가능(shas 캐시).
  python3 scripts/v180_push.py
"""
import base64, json, os, subprocess

REPO = 'hojin8811-dev/Dot-soccer'
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BRANCH = 'main'
CACHE = os.path.join(ROOT, 'blobs_v180.json')
MSG = os.environ.get('MSG') or (
    "feat(v180): 경기력 체감 UP — 완급 대비·역할 연쇄 콤보·리드 패스·대형 변신·0.8초 태그 + 감독 승급 블록 영어\n\n"
    "호진 지시: \"바둑알이지만 정말 축구를 만들고 싶어\" · \"시안은 안해도 돼\".\n"
    "스탯이 아니라 **눈에 읽히는 움직임**을 심는다. 트래핑 실수·세컨볼 판정·v82 앵커 스프링·체력 곡선·경제 수치는 그대로.\n\n"
    "① 완급 대비 + 리드 패스 — 공 30유닛 밖에서 제자리인 선수는 0.70배 조깅, 연쇄 런 선수는 1.47배 스프린트.\n"
    "   패스는 성공 판정(v130good) 그대로 두고 리시버 속도×비행시간×0.55(최대 4.4유닛) 앞공간으로 리드,\n"
    "   리시버도 0.42초 먼저 출발. 리드 지점 3.4유닛 안에 상대가 있으면 발밑 그대로(연결률 보호).\n"
    "   실측 46.6회/경기 · 평균 2.9유닛.\n"
    "② 선수 ID 고정 성향 + 역할 연쇄 콤보 — 선수 ID 해시로 선호 레인 ±3.1 · 전진 성향 ±2.6(발빠름 보정)을 고정.\n"
    "   연쇄 5종: 폴스나인→양 윙 대각선 침투 · 인버티드 컷인→같은 쪽 풀백 오버랩 · 타겟 롱볼→B2B/메짤라 셰컨볼 쇄도 ·\n"
    "   레지스타/BPD→반대편 윙 전환 로빙(6초 창, 전환 가중 +14) · 4-4-2 투톱 교차. 롤 없는 기본 선수단도 CF·CM·DM·\n"
    "   CB·공중볼 조건으로 발동. 실측/경기: 폴스나인 7.7 · 인버티드 4.6 · 타겟 2.9 · 레지스타 5.3.\n"
    "③ 패스 각 열기 — 볼 소유자 25유닛 안 동료가 차단선을 피해 반대쪽 2.9유닛/좌우 ±1.6유닛으로 계속 움직인다.\n"
    "④ 대형 변신 + 압박 군집 — 공격 시 윙 터치라인(x=2.4/97.6) · CB 폭 1.10배, 수비 시 백라인 ×0.95 · 미드 ×0.95.\n"
    "   압박은 최근접 1명만 정면, 2·3번째는 좌우 45도 3.2유닛에서 삼각형으로 에워쌈.\n"
    "   실측 공격 윙 폭 37.3(|x−50|) vs 수비 백라인 폭 68.9.\n"
    "⑤ 0.8초 태그 — 오버랩·침투·전환·커버·라인 순간 선수 옆 점선 화살표 + 태그(동시 최대 3개, 판정 무해).\n"
    "   1:1 대치(9유닛) 0.6초 좌우 페인트(목표만 ±1.05유닛). 실측 51회/경기.\n"
    "⑥ [P2] 감독 승급 블록 영어 — js/i18n/v180-en.js 신규. 결산 승급 블록이 로마자였던 것\n"
    "   (Gamdok Seunggeup Jagyeok · Dong → Eun · 2Boo Seunggyeok Peulreiopeu Seungri · Gamdoksileseo Chegyeol):\n"
    "   Manager promotion eligible · Bronze → Silver · Won the promotion playoff · Promotion contract ·\n"
    "   Sign it in the manager office · per match · first promoted season ×1.5. 6개 언어 태그 사전도 함께.\n\n"
    "검증 scripts/v180_check.py 26 PASS / 0 FAIL (844×390 실클릭 · 창단→킥오프→×1/×2→스킵→결과서→영어 결산):\n"
    "A 버전·캐시(쿼리 292곳 ?v=180&b=211 · CACHE dot-soccer-v180-20261215-1) B js 문법·콘솔·404 0\n"
    "C 실경기 2,094프레임(태그 4회·리드 16회·연쇄 2·조깅 8,264/스프린트 182) D 스크린샷 43장\n"
    "E 스킵 90분 결과서 정상 F 영어 승격 결산 로마자 0·한글 0·사전 미스 0 Z 콘솔 0·404 0.\n"
    "밸런스 scripts/v180_sim.py 같은 시드 24경기×2 페어드: 득점 1.75→1.50(−0.25±0.34) · 슈팅 6.21→5.92(−0.29±0.60) ·\n"
    "xG 2.22→2.17(−0.05±0.26) · 점유 47.9→45.3% · 이동거리 2,074→2,051(−23±44). xG 동일 — 회귀 아님(1σ 이내).\n"
    "세이브 필드 추가 없음(v179 이하 호환). 되돌리기: DS.Match.qaV180(false) 또는 V180.tempo/shape/lead/chain/press/paint 개별 off."
)

FILES = ['index.html', 'sw.js', 'manifest.webmanifest', 'HANDOFF.md',
         'js/match.js', 'js/i18n/v180-tags.js', 'js/i18n/v180-en.js',
         'scripts/v180_check.py', 'scripts/v180_sim.py', 'scripts/v180_i18n_probe.py',
         'scripts/v180_push.py']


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
