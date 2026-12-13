#!/usr/bin/env python3
"""v168c 배포 — GitHub Git Data API 로 blob→tree→commit→ref.
origin/main 최신 base_tree 위에 병합한다(다른 변경 보존). 블롭 업로드는 재개 가능(shas 캐시).
  python3 scripts/v168c_push.py
"""
import base64, json, os, subprocess

REPO = 'hojin8811-dev/Dot-soccer'
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BRANCH = 'main'
CACHE = '/workspace/ds-v168c-work/blobs_v168c.json'
MSG = os.environ.get('MSG') or (
    "fix(v168c): 오픈 전 핫픽스 — ① 승격 시즌 유망주 방출 전 경로 차단 ② [P0] 창단 뽑기 정원 우회(합류/제외 확인 화면) "
    "③ [P2] 뽑기 카드 정보 DOM 노출 제거 ④ [P1] 결과서→비서 보고 모달 2중 동선 ⑤ [P1] 하프타임 팀 토크가 추천서를 덮던 문제 "
    "⑥ [P2] 경기 중 스킵 버튼 2개 밀착 정리 "
    "① 유망주 방출: youthSellBlocked 가드를 이적시장 내놓기·즉시 매각에만 두던 것을 모든 매각·방출 경로로 넓혔다 — "
    "정원 초과 방출 시트(openSquadFullSheet)·선수 방출 목록(openReleaseList)·선수 상세·확인 모달(openReleaseAsk)·"
    "실행 핸들러 releaseFor()·IN/OUT 교환(doScoutConfirm/scoutModal)·빅클럽 오퍼(storyAceForOffer+수락) 에서 "
    "'이번 시즌 방출 불가' 잠금 표시 + 실제 차단(정원 시트에서 92% 회수로 바로 팔리던 구멍 봉인). "
    "② 창단 뽑기: fdSignPlayer 가 18/18 에서 같은 포지션 최약체를 안내 없이 교체해 기존 5명이 무보상 소멸하던 P0 — "
    "fdDraftPlan() 으로 교체 대상을 미리 계산해 카드 앞면에 '○○ 자리' 를 표시하고, [뽑기 끝내기] 뒤 "
    "'뽑기 결과 — 명단에서 N명이 빠집니다' 확인 화면(fdDraftConfirmHTML, 합류→제외 1:1)에서 확인받은 뒤 확정. "
    "완료 화면에 '명단에서 빠진 선수' 기록(p.replacedOvr/replacedPos). 확인 단계에서는 명단 불변(18→18), 확정 뒤 18명 유지. "
    "③ 카드 DOM: 뒤집히기 전에는 앞면(이름·OVR·잠재·초상화)을 DOM 에 만들지 않는다(fdDraftCardInner, 뒤집는 순간 렌더 + 리플로우 1회로 애니메이션 유지). "
    "④ 결과서 동선: closeModal 이 결과서를 닫은 뒤 secAfterMatch 로 비서 보고를 자동으로 겹쳐 띄우던 것을 멈추고 로비로 바로 내려온다 — "
    "보고는 로비 비서 배너('보고 보기')로 안내(내용·시즌 결산 동선 그대로). "
    "⑤ 하프타임: v113 의 '팀 토크 시트 먼저 → 추천서' 순서를 뒤집어 추천서가 먼저 열리고, 팀 토크 3택이 그 안에 한 줄로(talkInlineHTML) 놓인다 "
    "— [원클릭 교체]가 1단계로 바로 눌린다(경기당 1회 규칙 유지). "
    "⑥ 스킵 버튼: 관리자 모드에서는 빠른 진행 버튼을 그리지 않고(로비 카드와 같은 규칙), 스킵권 0장이면 회색 zero 상태 + "
    "'누르면 광고로 3장' 툴팁, .m-qs 양옆 8px 간격. "
    "밸런스·경제·체력 수치 변경 0. 검증: scripts/v168c_check.py 64 PASS / 0 FAIL — 844×390 실클릭(방출 잠금 3경로+핸들러 차단 금화·명단 불변, "
    "새 게임 창단식→뽑기 DOM 누출 0→확인 화면→확정 18명 유지, 결과서 닫기 모달 0·배너 보고, 하프타임 추천서 우선·팀 토크 인라인·원클릭 교체 즉시, "
    "스킵 버튼 상태·간격), 콘솔 오류 0 · HTTP 404 0. ?v=168&b=198 · CACHE dot-soccer-v168c-20261213-1"
)

FILES = ['index.html', 'sw.js', 'manifest.webmanifest', 'HANDOFF.md',
         'js/game.js', 'css/v168.css',
         'scripts/v168c_check.py', 'scripts/v168c_push.py', 'scripts/v168_check.py']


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
