#!/usr/bin/env python3
"""v169b 배포 — GitHub Git Data API 로 blob→tree→commit→ref.
origin/main 최신 base_tree 위에 병합한다(다른 변경 보존). 블롭 업로드는 재개 가능(shas 캐시).
  python3 scripts/v169b_push.py
"""
import base64, json, os, subprocess

REPO = 'hojin8811-dev/Dot-soccer'
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BRANCH = 'main'
CACHE = os.path.join(ROOT, 'blobs_v169b.json')
MSG = os.environ.get('MSG') or (
    "fix(v169b): ① 밀당이 표시가보다 '깎이는' 협상으로(역전 제거) ② 1안 상금 — 1부 상위권·우승 보너스·FA컵·대륙·클럽 월드컵 우승 덩어리만 30~40% 삭감 ③ 하프타임 추천서 포지션 문구 "
    "① 밀당: 이적센터 안내는 \"협상으로 이적료를 깎거나\"인데 [영입] 밀당은 negoRaise 로 10~20%씩 올리기만 했다(22,250 → 26,250 +18% → 29,700 +33%). "
    "negoRaise → negoCut(한 라운드 이기면 그 시점 금액 5~15% 인하, 50원 단위·최소 200·표시가 미만 보장), 승률은 이적시장 [협상]과 같은 식(negoOdds 68%→52%), "
    "지면 그 값 그대로(NEGO_HELD). 화면: 이긴 라운드 초록 + '4,450 → 3,950 −11% · 표시가 4,450', 진 라운드 회색 + '표시가 그대로', 버튼 '한 번 더 밀기'/'이 가격으로 도장', "
    "도장 화면 '최종 2,800 · 표시가 3,000 → −7%'. 실측 844×390 실클릭 — 4,450→3,950(−11%) · 3,000→2,800(−7%) 도장, 차감액=화면 최종 금액, 선수단 16→17→18. 표시가 초과 0건. "
    "② 1안 상금(경기 수입·주급·2부 상금·원정 수입은 그대로): seasonPrize 1부 사선 인하(1위 0.62 → 20위 1.00, 단조) + 우승 보너스 3,400→2,000 → "
    "1위 12,400→7,600(−39%) · 2위 9,900→6,400 · 5위 8,500→5,900 · 10위 6,000→4,800 · 18~20위 그대로 · 2부 4,600/3,800/500 그대로, "
    "CUP_CHAMP 12,000→7,800(−35%, 준우승 3,800 유지), CONT_CHAMP 20,000→14,000(−30%), CWC_CHAMP 48,000→33,600(−30%) — 라운드 통과 상금은 그대로. "
    "백과사전 대회 위계(14,000 · 33,600)·트로피 캐비닛(FA컵 7,800) 표기 동기화. "
    "③ 하프타임 추천서: 안내를 '같은 자리(◎) 벤치를 먼저, 없으면 비슷한 자리(○)·인접 자리(△)' 로 고치고(실측 행 ◎◎○), advBestBench 에 ◎+12·○+4 가중으로 같은 자리 우선 매칭, 백과사전 문구 동기화. "
    "④ 곁들여: 844×390 에서 [이 가격으로 도장] 버튼이 화면 밖(408~442px)으로 밀리던 것 → css/v169b.css @media(max-height:420) 로 버튼 339~373px(화면 안), "
    "영어 화면 로마자·오역(협상 시트 제목 'Yeongip Hyeopsang' → Transfer talks · Player, 배너 'Bottom Time'(원문 오타 밑당) → haggling time, 보유 자금 → Funds) 정리. "
    "검증: scripts/v169b_check.py 129 PASS / 0 FAIL (A ver·nego·prize 76 + D 창단 뽑기 5세이브 35 + E 하프타임·F 영어/세로 18) — 844×390 실클릭, 콘솔 오류 0 · HTTP 404 0. "
    "?v=169&b=200 · CACHE dot-soccer-v169b-20261213-1"
)

FILES = ['index.html', 'sw.js', 'manifest.webmanifest', 'HANDOFF.md',
         'js/game.js', 'js/data.js', 'css/v169b.css',
         'js/i18n/v169b-en.js', 'js/i18n/v169b-ja.js', 'js/i18n/v169b-zhtw.js',
         'js/i18n/v169b-vi.js', 'js/i18n/v169b-es.js', 'js/i18n/v169b-pt.js',
         'scripts/v169b_check.py', 'scripts/v169b_i18n.py', 'scripts/v169b_push.py']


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
