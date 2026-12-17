#!/usr/bin/env python3
"""v203 배포 — GitHub Git Data API 로 blob→tree→commit→ref.
origin/main 최신(8616d293 · v202) 위에 v203 변경 파일만 얹는다.

  python3 scripts/v203_push.py
"""
import base64, json, os, subprocess

REPO = 'hojin8811-dev/Dot-soccer'
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BRANCH = 'main'
CACHE = os.path.join(ROOT, 'blobs_v203.json')


def default_msg():
    return (
        "feat(v203): 최종 3분의 1 체류·28m 진입 — 빌드업 가속·중원 캐리·재압박·박스 가담 (경기력 6차)\n\n"
        "배경(v202 30경기): 박스+박스앞 득점 84.4%·중거리 15.6% 로 구역은 잡았지만 팀당 슛 3.78 · 28m 진입 5.57 · 28m 안 결정 7.7/경기에서 막혔다.\n"
        "① 자기 진영·중원 판단을 한 박자 빠르게(tempoOwn 0.88 · tempoMid 0.90) + GK 배급 0.80 — 중원에서 공을 끌지 않고 3분의 1로 운반.\n"
        "② 중원 캐리: 앞 4.6m 안에 수비가 없으면 8~14m 몰고 간다(같이 올라가는 동료 2명 지정).\n"
        "③ 3분의 1 실책 직후 재압박 창(2.8초): 압박 태클 1.30배·길목 차단 1.15배로 곧바로 되찾아 한 번 올라간 흐름을 이어 간다.\n"
        "④ 박스 가담 3→4명 + 늦은 주자 2명 · 라인 뒤 스루 사거리 조정 · 라인 뒤/크로스 원터치 마무리 표식.\n"
        "30경기 A/B(같은 시드 8100~, 판정·연출 난수 고정, v202 ↔ v203): 팀당 슛 3.78→4.27 · 0슛 경기 2→0 · 7~11슛 밴드 8%→23% · 28m 안 결정 7.7→7.7 · 28m 진입 5.57→5.40 · 박스 진입 1.37→1.20 · 득점 2.30→2.17 · 박스+박스앞 득점 84.4%→82.0% · 중거리 15.6%→18.0%.\n"
        "  ※ 목표(팀당 7~9슛 · 28m 진입 8+)에는 못 미쳤다 — 8종 배율(템포·캐리·라인·박스·수비 강도·블록 깊이·패스 속도·밀도)을 12경기씩 스윕해도 슛 4~5 · 진입 6.3 · ent_shot 5.0 에서 평평했다(경기당 의사결정 140회라는 엔진 밀도가 상한). 다음 단계는 밀도/이벤트 설계 변경이 필요.\n\n"
        "검증 scripts/v203_check.py: A~D PASS (844×390 실클릭 실경기 완주 · 콘솔 0 · 404 0).\n"
    )


MSG = os.environ.get('MSG') or default_msg()

DOCS = os.environ.get('PUSH_DOCS') == '1'
FILES = [
    'index.html',
    'sw.js',
    'manifest.webmanifest',
    'js/match.js',
    'scripts/v203_sim.py',
    'scripts/v203_sweep.py',
    'scripts/v203_check.py',
    'scripts/v203_live.py',
    'scripts/v203_push.py',
]
if DOCS:
    FILES = FILES + ['HANDOFF.md']
else:
    FILES = [f for f in FILES if f != 'HANDOFF.md']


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
    want = os.environ.get('BASE_SHA', '8616d293')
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
