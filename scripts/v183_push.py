#!/usr/bin/env python3
"""v183 배포 — GitHub Git Data API 로 blob→tree→commit→ref.
origin/main 최신 base_tree 위에 병합한다(다른 변경 보존). 블롭 업로드는 재개 가능(shas 캐시).
  python3 scripts/v183_push.py
"""
import base64, json, os, subprocess

REPO = 'hojin8811-dev/Dot-soccer'
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BRANCH = 'main'
CACHE = os.path.join(ROOT, 'blobs_v183.json')
MSG = os.environ.get('MSG') or (
    "feat(v183): 경기력 2차 — 레스트 디펜스 · 풀백 실제 추월 · 크로스 전 박스 선진입 · 패스 마중/지원 유지/출발 지터 · 슛 각도\n\n"
    "호진 지시: \"응 그렇게 해\" (가로 풀타임 피드백: \"선수들이 슬롯 따라 함께 이동하는 토큰처럼 보인다\" · 움직임 5.5/10).\n"
    "판정(xG·확률·트래핑·체력 곡선·경제 수치)은 그대로 — 목표 좌표·속도·문구만 손댄다.\n\n"
    "① 레스트 디펜스 — CB 2 + DM 1(없으면 가장 깊은 CM)을 하프라인 뒤로 잠근다(v183Anchors/v183RestY).\n"
    "   공 진행도 0.42부터 전진 상한 0.40/0.47/0.56, v143·v145b 뒤에서 v183LatePass 가 재적용.\n"
    "   실측 24경기: 하프라인 뒤 5.83명(v182 6.10) · 최소 0.67명(0.50) · 2명 미만 프레임 2.1%(2.4%).\n"
    "② 풀백 실제 추월 — 수비수 존 클램프를 최종 패스에서 우회해 같은 쪽 풀백/윙백이 터치라인 레인(x=3.4/96.6),\n"
    "   공보다 5~10.5유닛 앞으로 1.30배 속도로 달린다(5초 유지). 윙어는 하프스페이스로 접힌다.\n"
    "   실측: 목표 2,815회/경기 · 실제 앞선 프레임 8.2% · 최대 +12.4유닛 · 공-풀백 거리 −36.3 → −22.7.\n"
    "③ 크로스 전 박스 선진입 — 최종 3분의 1 측면 국면에 박스 슬롯 공격수 2명이 니어/파 포스트(깊이 16.7~17.2)로\n"
    "   3초 유지 침투. 실측 박스 인원 0.235명(0.108) · 최대 2.17명(1.21) · 크로스에 박스 2명 이상 9.4%(0%).\n"
    "④ 패스 마중 1.5~2.5유닛 · 패스 후 지원 유지 1.2~1.8초(6,739프레임) · 공수 전환 시 선수 ID 기반\n"
    "   0.08~0.32초 출발 지터(그동안 0.62배) — 22명 동기화 이동 제거.\n"
    "⑤ 슈팅 시 최근접 수비수 1명이 차단선 3.2~5유닛 앞으로 좁히고(1.16배, 경기당 34회), GK는 최대 7.6유닛까지\n"
    "   전진해 각도를 좁힌 뒤 복귀(경기당 400프레임). xG·골 판정 무관 — 위치만.\n"
    "⑥ 문구 싱크 — 깊은 지역(진행도<0.46) 스루패스는 '⚡ 전진 패스!'(6개 언어 사전 js/i18n/v183-tags.js 신규).\n"
    "   호진 제보: \"볼은 골키퍼 앞인데 '스루패스' 표시\".\n\n"
    "검증 scripts/v183_check.py 21 PASS / 0 FAIL (844×390 실클릭 · 헤드리스 크로미움):\n"
    "A 버전·캐시(쿼리 307곳 ?v=183&b=214 · CACHE dot-soccer-v183-20261215-1 · v183 사전 · manifest)\n"
    "B js 문법·부팅 콘솔·404 0 C 타이틀/상단바 v183 D 실경기 ×1/×2(9개 축 전부 발동) E 90분 결과서\n"
    "F 6개 언어 사전 Z 콘솔 0·404 0.\n"
    "밸런스 scripts/v183_sim.py 같은 시드 24경기 페어드: 득점 1.875→2.125(+0.25±0.26) ·\n"
    "슈팅 6.13→7.13(+1.00±0.73) · xG 2.31→2.62(+0.31±0.32) · 점유 50.2→47.5% · 체력 최저 −0.66±0.33. 전부 1σ 안.\n"
    "박스 러너 3명·최전방 상시 전진으로 올리면 득점 +1.5골까지 튀어(수비 라인이 박스를 못 따라옴) 2명·깊이 16.7로 되돌렸다.\n"
    "세이브 필드 추가 없음(v182 이하 호환). 되돌리기: DS.Match.qaV183(false) 또는 V183.rest/overlap/box/meet/hold/jitter/shot/gk/say 개별 off."
)

FILES = ['index.html', 'sw.js', 'manifest.webmanifest', 'HANDOFF.md',
         'js/match.js', 'js/i18n/v183-tags.js',
         'scripts/v183_check.py', 'scripts/v183_sim.py', 'scripts/v183_sync.py',
         'scripts/v183_diag.py', 'scripts/v183_syntax.py', 'scripts/v183_push.py']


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
