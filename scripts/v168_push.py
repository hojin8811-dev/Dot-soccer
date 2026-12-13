#!/usr/bin/env python3
"""v168 배포 — GitHub Git Data API 로 blob→tree→commit→ref.
origin/main 최신 base_tree 위에 병합한다(다른 변경 보존). 블롭 업로드는 재개 가능(shas 캐시).
  python3 scripts/v168_push.py
"""
import base64, json, os, subprocess

REPO = 'hojin8811-dev/Dot-soccer'
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BRANCH = 'main'
CACHE = '/workspace/ds-v168-work/blobs_v168.json'
MSG = os.environ.get('MSG') or (
    "fix(v168): 오픈 전 밸런스·최종 마감 — 1부 요요 완화(이적시장 OVR 82~86 즉시전력 2명 보장) · "
    "표시 전력↔경기 판정(컨디션) 일치 · 지난 지시서 누락 점검(금화 광고 600 복원) · 창단식/뽑기 문구 자연 한국어 + 회전 안내 한국어 고정 · 전 구간 실기 검증 "
    "① 1부 요요: makeMarketListings 에 div 인자(이적 창 3곳) — 1부 창은 매물 8명 중 마지막 2명을 금 등급 기본기 8~9로 OVR 82~86 즉시전력 생성"
    "(레벨 조작 없이 표시 OVR과 경기 판정 능력이 함께 오름), 나이·잠재·롤·몸값·주급은 종전 규칙 그대로, 2부 창은 손대지 않음, 매물에 elite:true 표식. "
    "② 표시 전력: DS.formOf 로 폼 곡선 일원화 + DS.condAdjPower(cond)=round((formOf-1)*12) — 엔진 powerGap 에 양 팀 컨디션 보정을 더하고 "
    "로비/전술판에 '전력 76 [실전 74]' 로 같은 값을 표시(±3 OVR). 실측 컨디션30: 표시 74, 엔진 home 74.1 / away 70.8 / gap 3.3 / 폼 0.84. "
    "③ 누락 점검: 30일 패스 3,900 · 스킵 광고 3회 · 금화 광고 600(500→600 복원) · 시상식 · 트로피 6종 · 쿠폰 4종 · MP3 BGM 2곡 — 7종 모두 연결 확인. "
    "④ 문구: 창단 선수 뽑기 — '눌러서 확인' '공짜로 다시 뽑기' '뽑기 끝내기', 5장 완료 안내 문구-동작 불일치 수정(fdDraftHintHTML), '내 구단', 국가 안내 자연 한국어, "
    "회전 안내는 영어 브라우저에서도 한국어(data-i18n-keep + i18n doText/doAttr/apply 스킵), v168 사전 6개 언어 신규. "
    "창단식 재노출 0(완료 뒤·국가 선택 직후 재로드 모두). "
    "검증: scripts/v168_check.py 47 PASS / 0 FAIL (844×390 실클릭 창단→실제 1경기 90분×2→결과서→이적센터/감독실, 1부/2부 이적시장, 컨디션 전력, 영어 브라우저, 390×844), "
    "콘솔 오류 0 · 404 0. ?v=168&b=196 · CACHE dot-soccer-v168-20261213-1"
)

FILES = ['index.html', 'sw.js', 'manifest.webmanifest', 'HANDOFF.md',
         'js/data.js', 'js/match.js', 'js/game.js', 'js/iap.js', 'js/i18n.js',
         'css/v168.css',
         'js/i18n/v168-en.js', 'js/i18n/v168-ja.js', 'js/i18n/v168-zhtw.js',
         'js/i18n/v168-vi.js', 'js/i18n/v168-es.js', 'js/i18n/v168-pt.js',
         'scripts/v168_check.py', 'scripts/v168_push.py']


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
