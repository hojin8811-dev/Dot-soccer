#!/usr/bin/env python3
"""v181 배포 — GitHub Git Data API 로 blob→tree→commit→ref.
origin/main 최신 base_tree 위에 병합한다(다른 변경 보존). 블롭 업로드는 재개 가능(shas 캐시).
  python3 scripts/v181_push.py
"""
import base64, json, os, subprocess

REPO = 'hojin8811-dev/Dot-soccer'
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BRANCH = 'main'
CACHE = os.path.join(ROOT, 'blobs_v181.json')
MSG = os.environ.get('MSG') or (
    "fix(v181): 7개 언어 번역·로마자·오역·잘림 일괄 수정\n\n"
    "호진 지시: \"응 수정\" — v180 다국어 전수 점검(REPORT-i18n-v180.md, 7개 언어 446화면) P1 6건 + P2 8묶음.\n"
    "게임 로직·밸런스·세이브는 그대로, 다국어 사전·문구 조립부·표시 CSS만 손댔다.\n\n"
    "① [P1-1] zh-TW 사전 146키 사장 → 부활 — I.merge('zhtw') 로 병합하던 6개 파일 + v180-tags zh 블록 +\n"
    "   patx-zhtw 사본, 총 8곳을 'zh-TW' 로. 드래프트·전술카드·v180 태그가 중문으로(⚡ 침투 → ⚡ 前插).\n"
    "② [P1-2] 창단 2/3 제목 한 문장화('감독님, 우리 <b>구단</b>을 창단합니다') + 구단명 기본값·추천 칩·\n"
    "   placeholder 다국어화 + 킷 색 aria-label 패턴 + 창단 대사 감독명 로마자.\n"
    "③ [P1-3] 경기 중계 8종·코너킥 미션·원투 패스·빠른 역습 패턴을 6개 언어로.\n"
    "④ [P1-4] 승급 토스트('승급 자격 획득 — {이름} → 은' · '감독실에서 N로 계약하세요') 두 패턴.\n"
    "⑤ [P1-5] v178~v180 en 전용 210키 + T() 로 그려지던 52키를 ja·zh-TW·vi·es·pt 로 완역,\n"
    "   잔류 오역(残り/殘差/residual/dư) 교정, v179 구조 패턴 19종 확장.\n"
    "⑥ [P1-6] 금화(광고 보상) 시트를 문장 단위 키로 재조립(Ad reward — gold ×3 · condition ×3).\n"
    "⑦ [P2] 로마자 59종·기계번역 오역(문장·호각·수문장·뒷공간·강이든·PO결승)·창작 구단명 56종 영문 통일·\n"
    "   서수 1th→1st/2nd/3rd.\n"
    "⑧ [P2] css/v181.css — 비서실 역할+가격 2줄·유소년 카드 여백·감독 strip·HUD 라벨 단절 금지.\n\n"
    "검증 scripts/v181_check.py 31 PASS / 0 FAIL (844×390 실클릭): A 버전·캐시(쿼리 299곳 ?v=181&b=212 ·\n"
    "CACHE dot-soccer-v181-20261215-1) B js 문법·콘솔·404 0 C zh-TW 146키 부활 D 창단 제목 3개 언어\n"
    "E 금화 시트 es F 중계·미션·승급 토스트 en/ja G 시즌 결산 5개 언어 H 번역 누락 문장 0~1건.\n"
    "전수 재점검(6개 언어 59화면 + 시즌 결산 하네스): 로마자 잔존 문장 en 123→19 · ja 119→25 ·\n"
    "zh-TW 118→22 · vi 128→24 · es 120→16 · pt 121→25(남은 것은 선수·구단 고유명), 영어 폴백\n"
    "ja 14→2 · zh-TW 32→5 · vi 14→3 · es 14→2 · pt 14→3, 한글 노출 0.\n"
    "세이브 필드 추가 없음(v180 이하 호환). 되돌리기: index.html 의 v181 줄 7개 + css 링크 제거."
)

FILES = ['index.html', 'sw.js', 'manifest.webmanifest', 'HANDOFF.md', 'js/game.js', 'css/v181.css',
         'js/i18n/v181-en.js', 'js/i18n/v181-ja.js', 'js/i18n/v181-zhtw.js',
         'js/i18n/v181-vi.js', 'js/i18n/v181-es.js', 'js/i18n/v181-pt.js',
         'js/i18n/v168-zhtw.js', 'js/i18n/v169b-zhtw.js', 'js/i18n/v173-zhtw.js',
         'js/i18n/v174-zhtw.js', 'js/i18n/v175-zhtw.js', 'js/i18n/v176-zhtw.js',
         'js/i18n/v180-tags.js', 'js/i18n/patx-zhtw.js',
         'scripts/v181_check.py', 'scripts/v181_push.py']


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
