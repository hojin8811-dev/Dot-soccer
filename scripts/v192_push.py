#!/usr/bin/env python3
"""v192 배포 — GitHub Git Data API 로 blob→tree→commit→ref.
origin/main 최신(v191 eb605cd7) 위에 v192 변경 파일만 얹는다(다른 변경 보존).
  BASE_SHA=eb605cd7 python3 scripts/v192_push.py
"""
import base64, json, os, subprocess

REPO = 'hojin8811-dev/Dot-soccer'
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BRANCH = 'main'
CACHE = os.path.join(ROOT, 'blobs_v192.json')


def default_msg():
    return (
        "feat(v192): 선수 폼 컨텐츠 제거 · 로비 스카우트 역할 분리 · 사운드 설정 3종 개별 볼륨 팝업\n\n"
        "① 선수 폼(Form) 컨텐츠 제거 — DS.FEATURES.form=false. 로비·마이팀·선수 상세·구단 사무국·결과서·가이드의 폼 배지/게이지/폼 드라마/폼 이벤트/폼 안내 제거.\n"
        "   DS.formK 는 항상 1(중립), DS.formShift/teamForm 은 no-op. 옛 세이브의 p.form 필드는 그대로 읽고 보존(오류 0). 컨디션·조직력·화합/패기 성향은 유지.\n"
        "② 로비 스카우트 역할 분리 — 왼쪽 다음 경기 히어로의 중복 상대 상세 줄(.lb-scout) 제거, 오른쪽 '다음 상대 스카우트' 카드에\n"
        "   상대 에이스(포지션·이름·OVR·핵심 스탯) · 약점(예: 중앙 취약) · 추천 대응(전술 상성 + 라인/압박 팁)을 3줄로 또렷하게. 정보판 292×259 유지.\n"
        "③ 사운드 설정 팝업 — 상단바 스피커·경기 중 음소거 버튼 → 전체 음소거 + BGM·경기 효과음·터치음 3종 0~100% 슬라이더 + 개별 ON/OFF.\n"
        "   SND 카테고리 버스(sfx/bgm/touch) · mp3 BGM 목표 볼륨 실시간 · v188 UI 터치음 분리 · localStorage 'dot-soccer-audio-v1'(기존 'dot-soccer-mute' 전체 음소거 유지).\n"
        "   에메랄드+골드 2.5D 톤, 7개 언어(ko·en·ja·zh-TW·vi·es·pt).\n\n"
        "검증 scripts/v192_check.py (844×390 실클릭 · 헤드리스 크로미움): 118 PASS / 0 FAIL · 콘솔 0 · 404 0.\n"
        "A 버전·캐시(쿼리 322곳 ?v=192&b=223 · CACHE dot-soccer-v192-20261216-1 · v185~v191 보존) · B 부팅 · C 폼 제거(로비/마이팀/선수 상세/구단 사무국/가이드/결과서)\n"
        "· D 로비 스카우트 7개 언어 잘림 0 · E 사운드 3종 실시간/토글/터치 분리/저장·재접속/전체 음소거/경기 중 팝업 · F 7개 언어 팝업 잘림 0.\n"
        "스크린샷 /workspace/downloads/v192/.\n"
    )


MSG = os.environ.get('MSG') or default_msg()

FILES = [
    'index.html',
    'sw.js',
    'manifest.webmanifest',
    'HANDOFF.md',
    'css/v192.css',
    'js/i18n/v192-tags.js',
    'js/v192.js',
    'js/data.js',
    'js/game.js',
    'js/match.js',
    'js/bgm.js',
    'js/v188.js',
    'scripts/v192_check.py',
    'scripts/v192_live.py',
    'scripts/v192_push.py',
]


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
    want = os.environ.get('BASE_SHA', 'eb605cd73371773205c6b1a65c34bb10513b2a54')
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
