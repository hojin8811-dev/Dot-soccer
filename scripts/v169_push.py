#!/usr/bin/env python3
"""v169 배포 — GitHub Git Data API 로 blob→tree→commit→ref.
origin/main 최신 base_tree 위에 병합한다(다른 변경 보존). 블롭 업로드는 재개 가능(shas 캐시).
  python3 scripts/v169_push.py
"""
import base64, json, os, subprocess

REPO = 'hojin8811-dev/Dot-soccer'
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BRANCH = 'main'
CACHE = '/workspace/work/v169_fixture/blobs_v169.json'
MSG = os.environ.get('MSG') or (
    "fix(v169): 지시서 6항목 — ① 금화 광고 보상 500 원복(600→500, 시트·버튼·백과사전·사전 6개 언어) "
    "② PK 반대 골문 버그 수정(박스 판정을 공격팀 기준 → 수비팀 기준, inPenaltyBox(defender.side) · 몸싸움·태클 롤 3곳) "
    "③ 수비수 걷어내기 문턱 정상화(clearPress 3.8 → 8.2 — 토큰 지름 ~8월드보다 작아 판정이 성립하지 않던 것) "
    "④ 1부 이적시장 elite OVR 82~86 상한 엄격 보장(mkEliteListing 하향 보정 break → 깎을 수 있는 스탯 탐색) "
    "⑤ 창단 뽑기 5장 겹침 교체 보완(방금 뽑은 신인이 다음 카드에 밀려나던 문제 — 제외 후보는 기존 선수만, 확정은 확인 화면의 계획 그대로) "
    "⑥ i18n 경미 결함('실전 N' 라벨 분리로 영어 Live · v168b '골키퍼는 이 소모의 1/3' 컨디션 문장 6개 언어 사전) "
    "① 실측 5초 광고 수령 +500(20,000→20,500). "
    "② 실측 home이 away 박스에서 반칙 → home PK·스팟 y=11·키커 home·GK away / away가 home 박스에서 반칙 → away PK·스팟 y=143 / 박스 밖 → 프리킥. "
    "③ 실측 압박받는 약팀 90분 ×3: 3.8 → 0회, 8.2 → 8회(아웃렛·전방 롱볼 우선, 뻥축구 아님). "
    "④ 실측 1,000시드 × 2매물 2,000건: 이전 87~90 21건(1.05%) → 0건(82~86). "
    "⑤ 실측 5장 중 FW 2장이 기존 FW 최약체를 차례로 제외, 확인 화면=실제 정리, 확정 뒤 18명 유지·신인 5명 전원 잔류(옛 규칙 28건 신인 제외 → 0건). "
    "⑥ 영어 'Live 73' · Keepers lose only 1/3 of this · Medical room +4 · Kickoff gate 30. "
    "검증: scripts/v169_check.py 61 PASS / 0 FAIL — 844×390 실클릭, 실경기 90분 완주, 콘솔 오류 0 · HTTP 404 0 · NaN 0. "
    "?v=169&b=199 · CACHE dot-soccer-v169-20261213-1"
)

FILES = ['index.html', 'sw.js', 'manifest.webmanifest', 'HANDOFF.md',
         'js/game.js', 'js/match.js', 'js/data.js', 'js/iap.js', 'css/v169.css',
         'js/i18n/v169-en.js', 'js/i18n/v169-ja.js', 'js/i18n/v169-zhtw.js',
         'js/i18n/v169-vi.js', 'js/i18n/v169-es.js', 'js/i18n/v169-pt.js',
         'scripts/v169_check.py', 'scripts/v169_push.py']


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
    os.makedirs(os.path.dirname(CACHE), exist_ok=True)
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
