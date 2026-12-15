#!/usr/bin/env python3
"""v186 배포 — GitHub Git Data API 로 blob→tree→commit→ref.
origin/main 최신 base_tree(v185 `69c0a1c5`) 위에 v186 변경 파일만 얹는다(다른 변경 보존).
블롭 업로드는 재개 가능(shas 캐시).
  python3 scripts/v186_push.py
"""
import base64, json, os, subprocess

REPO = 'hojin8811-dev/Dot-soccer'
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BRANCH = 'main'
CACHE = os.path.join(ROOT, 'blobs_v186.json')
MSG = os.environ.get('MSG') or (
    "fix(v186): P0 경기 그림 2건(세트피스 박스 상한·하프라인 레스트) + 버그·수치 5건(선방 분리·승부차기·추천서 컨디션·벤치 정원·모멘텀)\n\n"
    "호진 지시: v186 P0 7건. 판정(xG·골 확률·트래핑·체력 곡선)은 손대지 않았다 — 목표 좌표·표시·카운터·모멘텀 수급만.\n"
    "작업 기준 origin/main = 69c0a1c5(v185) — v185 의 순수 CSS(css/v185.css)·쿼리·CACHE 는 100% 보존.\n\n"
    "① [세트피스] 박스 인원 상한 — 공격 박스 4(니어·파·스팟·6야드) + 세컨스팟·리바운드는 박스 밖(21~24유닛),\n"
    "   수비는 마크 3 + 존 2 + 포스트커버 1 = 6(6야드·세컨스팟 마크는 박스 앞). 같은 시드 14경기 페어드:\n"
    "   킥 순간 박스 수비 7.93 → 6.01명(최대 9 → 7) · 세트피스 슛 전환 0.57 = 0.57 · 헤더 0.21 → 0.29.\n"
    "② [레스트] 후방 커버를 하프라인 뒤로 — gy−33/40(상대 진영) → 자기 골문 진행도 0.46/0.38/0.55.\n"
    "   실측 후방 커버 평균 0.46 · 최소 0.38. 수비 목표에 공 위치 기준 슬라이드(v186Slide) 추가.\n"
    "③ [수치] 선방 홈/원정 분리 — stats.saves 합산(상대 슈팅 2회에 '선방 6회') → savesHome/savesAway,\n"
    "   공중볼 캐칭은 claims 로 분리. 결과서 '패스 · 태클' + '선방 우리 : 상대' 두 줄. 실측 1:0 = 엔진 1:0.\n"
    "④ [승부차기] pkAutoShot 이 PK.plan 을 비워 자동 슛 판정이 직전 킥(주로 상대) plan 으로 이뤄지던 것 —\n"
    "   순서·스코어·도트·해설·서든데스 표기가 한 칸씩 밀렸다. plan 설정 + pkApplyResult 가 그 샷의 plan 사용,\n"
    "   턴마다 plan 초기화, 상대 키커 이름 조기 확정, 상대 턴 '드래그' 안내 제거. 실클릭 42줄 로그 위반 0.\n"
    "⑤ [표시] 하프타임 추천서·교체창 컨디션을 id 로 세이브 현재값 재조회(v186LiveConds) — 2경기째 실측\n"
    "   선발 89 / 벤치 100 각자 표기, 불일치 0.\n"
    "⑥ [정원] benchPlayers 일반 7석 + 특별 1칸 상한 · 표기 Math.min(일반,7)/7 · 로드 시 S.bench 정리 — '벤치 8/7' 제거.\n"
    "⑦ [모멘텀] 100/100 고정 해소 — 시간 가산을 점유·점수 기반으로, 상한 76 위에서는 식고 이벤트 가산 30%만,\n"
    "   실점 +8 → −10. 실측 39~86(평균 59~75) · 100 고정 프레임 0%(v185 76.7 · 45%).\n\n"
    "검증 scripts/v186_check.py (844×390 실클릭 · 헤드리스 크로미움, 섹션별 실행):\n"
    "A 버전·캐시(쿼리 311곳 ?v=186&b=217 · CACHE dot-soccer-v186-20261215-1 · v185 css 보존 · v186 사전)\n"
    "B js 문법·부팅(콘솔 0·404 0) C 타이틀·상단바 D 실경기 90분(선방 분리·모멘텀 흐름·고정 0%)\n"
    "E 세트피스 박스 상한·후방 커버·공중볼 경합 F 추천서 컨디션 일치 G 승부차기 서든데스 실클릭 H 벤치 7/7·교체창 7명\n"
    "Z 콘솔 0·404 0 — 섹션별 합계 39 PASS / 0 FAIL.\n"
    "밸런스 회귀 scripts/v186_sim.py 같은 시드 페어드 8/10/14경기 Δ골 +0.75/+0.30/−0.50(부호 뒤집힘 = 노이즈,\n"
    "합계 32경기 +0.06/경기) · 슈팅·xG·점유 모두 1σ 안. 세이브 필드 추가 없음(v185 이하 호환)."
)

FILES = ['index.html', 'sw.js', 'manifest.webmanifest', 'HANDOFF.md',
         'js/game.js', 'js/match.js', 'js/i18n/v186-tags.js',
         'scripts/v186_check.py', 'scripts/v186_sim.py', 'scripts/v186_push.py']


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
