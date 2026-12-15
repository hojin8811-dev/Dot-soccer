#!/usr/bin/env python3
"""v179 배포 — GitHub Git Data API 로 blob→tree→commit→ref.
origin/main 최신 base_tree 위에 병합한다(다른 변경 보존). 블롭 업로드는 재개 가능(shas 캐시).
  python3 scripts/v179_push.py
"""
import base64, json, os, subprocess

REPO = 'hojin8811-dev/Dot-soccer'
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BRANCH = 'main'
CACHE = os.path.join(ROOT, 'blobs_v179.json')
MSG = os.environ.get('MSG') or (
    "fix(v179): 4사이클 QA 5건 — 협상 도장 버튼 하단 고정 · 영어 결산 시트 완역 · 유소년 졸업 문구/시점 · 벤치 로테이션 적성 · 유소년 카드 잠재줄\n\n"
    "① [P1] 정원 18/18 스왑 영입에서 [이 가격으로 도장]이 y=372~406(뷰포트 390 밖)으로 잘려 무반응.\n"
    "   v178이 넣은 '방출 예정 {이름} [바꾸기]' 줄이 본문을 41px 길게 만든 탓(빈자리 17/18은 정상).\n"
    "   negoRender()의 CTA 4종을 setSheet(..., foot)의 .sheet-foot(불투명 바탕)로 옮겼다.\n"
    "   실측 스왑 경로 제안·도장 y=337~371 · elementFromPoint=BUTTON · 도장 7,200+1,650−4,750=4,100 · 18명 유지.\n"
    "② [P2-1] 영어 모드 시즌 결산 시트가 전면 로마자(Sijeun 1 Gyeolsan · 2Boo Choi Jong 20Wi · Seunggyeok Peulreiopeu\n"
    "   3~6Wi · Sunwi Bosang · Myung Sung · Boneoseu · Teuropi · residual · not enough · attainment).\n"
    "   js/i18n/v179-en.js — 결산 문장 70여 개 + 숫자·이름 패턴 30여 개 + 기계번역 오역(잔류·승격·강등·달성·미달·트로피).\n"
    "   실측 결산 시트·시상식(1단계) 로마자 0 · 한글 0. en 사전 폴백으로 다른 6개 언어도 영어로.\n"
    "③ [P2-2] 유소년 '매각하면 OVR·잠재에 비례한 이적료' 문구(v54 흔적) vs 실제 0원 → 방출은 이적료 없이 새 유소년,\n"
    "   졸업 기록 금액 칸도 '이적료 없음'. 실측 방출 자금 7,200 → 7,200.\n"
    "④ [P2-3] 벤치 로테이션이 포지션 묶음(posFitOf)만 보고 비적성 자리에 넣어 반복 시 비적성 3명·전력 −7.\n"
    "   엔진과 같은 표(DS.aptPenalty)로 주 포지션·적성 우수·인접(7)까지만 교체, 비적성/딴 자리/GK↔필드는 생략.\n"
    "   실측 로테이션 7명 교체 · 반복 3회 내내 비적성 0.\n"
    "⑤ [P3] 유소년 카드 잠재값·특성 줄이 하단 액션 바에 가림 → 잠재 줄 한 줄화 + 카드 하단 패딩 54px\n"
    "   (잠재 301~316 · 특성 316~326 · 바 328). 21세 졸업 결정이 한 시즌 늦던 것 → 나이를 먹인 직후 판정(youthAgeGradSync).\n"
    "   실측 20세 2명 → S2 시작에 '🎓 유소년 졸업 결정 2명 · S2'.\n\n"
    "검증 scripts/v179_check.py 46 PASS / 0 FAIL (844×390 실클릭 · 한국어+en, 섹션별 실행):\n"
    "A 버전·캐시(쿼리 290곳 ?v=179&b=210 · CACHE dot-soccer-v179-20261215-1) B js 문법·부팅 콘솔·404 0\n"
    "C P1 스왑 도장 실클릭·정산 D 영어 결산/시상식 로마자 0·한글 0 E 유소년 문구=동작 F 21세 그 시즌 졸업 시트\n"
    "G 로테이션 비적성 0 H 잠재줄이 바 위·하단 패딩 Z 콘솔 0 · 404 0.\n"
    "밸런스·시스템 수치는 손대지 않았다(컨디션·주급·이적료·유소년 0원·방출 92% 그대로). 세이브 필드 추가 없음 — v178 이하 호환."
)

FILES = ['index.html', 'sw.js', 'manifest.webmanifest', 'HANDOFF.md',
         'js/game.js', 'css/v179.css', 'js/i18n/v179-en.js',
         'scripts/v179_check.py', 'scripts/v179_probe.py', 'scripts/v179_i18n_probe.py',
         'scripts/v179_push.py']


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
