#!/usr/bin/env python3
"""v173 배포 — GitHub Git Data API 로 blob→tree→commit→ref.
origin/main 최신 base_tree 위에 병합한다(다른 변경 보존). 블롭 업로드는 재개 가능(shas 캐시).
  python3 scripts/v173_push.py
"""
import base64, json, os, subprocess

REPO = 'hojin8811-dev/Dot-soccer'
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BRANCH = 'main'
CACHE = os.path.join(ROOT, 'blobs_v173.json')
MSG = os.environ.get('MSG') or (
    "feat(v173): ① 시작 금화 7,200 유지 ② 전술 카드 보급형 3장 시작 + 덱 편성 화면 금화 해금(1장째 6,000 · 2장째 10,000 · 3장째부터 15,000 상한) + 기존 세이브 덱 자동 해금 ③ 컨디션 드링크(600원) '다음 1경기 체력 소모 -15%' 버프\n\n"
    "① defaultState().money = 7200 그대로(새 구단 창단 실측 7,200).\n"
    "② js/data.js — 보급형 기본 전술 카드 3장 신설(bpress 34M/14초 · bguard 32M/16초 · bpass 30M/16초).\n"
    "   같은 축 해금 카드(게겐 30/28 · 원톱 26/30 · 빌드 20/30)보다 코스트 높고 지속 짧은 입문용. 카드 27종.\n"
    "   js/game.js — 새 구단 S.deck = 보급형 3장 · S.cards = [] · S.cardBuys = 0. 덱 편성에서 잠긴 카드 [6,000 해금]\n"
    "   → 금화 차감 + S.cards 등록 + S.cardBuys+1, 덱 초안에 바로 편성. 1장째 6,000 · 2장째 10,000 · 3장째부터 15,000 상한.\n"
    "   기존 세이브는 로드 때 cardMigrate() 가 S.deck 카드를 자동 해금(자동 해금은 구매로 세지 않아 첫 해금 6,000) — 기존 편성·손패 유지.\n"
    "   applyCard 가 CARD_BY_FX 를 지금 켠 카드로 갱신(HUD·오라 이름 일치). css/v173.css · 사전 7개 언어 23키 · 백과사전 27종.\n"
    "③ 드링크(600원·쿠폰 보유분) 사용 시 S.drinkBuff=1 → v42MatchPayload 가 drinkDrainK=0.85 를 싣고\n"
    "   match.js 초당 체력 소모식이 우리 선수에 한해 ×0.85. 경기 후 컨디션 소모도 ×0.85, 결과서 '드링크 버프 -15% 적용'.\n"
    "   경기 종료 시 1회 소모(해제), 고별전은 남김. 로비 배지 🧃 -15% · 컨디션 바 · 컨디션 팝업 줄 · 드링크 버튼 문구.\n\n"
    "검증 scripts/v173_check.py 142 PASS / 0 FAIL (844×390 실클릭 창단·해금·경기·영어·390×844):\n"
    "금화 7,200 · 보유 3/27 · 잠금 24 · 6,000 해금(7,200→1,200) · 금화 부족 차감 0 · 6,000→10,000→15,000→15,000 ·\n"
    "기존 세이브 덱 6장 자동 해금(9/27)·손패 잠금 0 · 드링크 버프 엔진 drainK 0.85 · 같은 시작 체력 대조 3회 289.7 vs 340.3 = 0.851(15%) ·\n"
    "경기 후 컨디션 10→8.5 · 버프 해제·다음 경기 1.0 · v172 회귀(로테이션·토크 6종·GK 1/1)·v170 공유·v171 css 유지 · 콘솔 0 · 404 0 · NaN 0.\n"
    "버전 쿼리 ?v=173&b=204 (258곳) · CACHE dot-soccer-v173-20261214-1. 세이브 형식 변화 없음."
)

FILES = ['index.html', 'sw.js', 'manifest.webmanifest', 'HANDOFF.md',
         'js/data.js', 'js/game.js', 'js/match.js', 'css/v173.css',
         'js/i18n/v173-en.js', 'js/i18n/v173-ja.js', 'js/i18n/v173-zhtw.js',
         'js/i18n/v173-vi.js', 'js/i18n/v173-es.js', 'js/i18n/v173-pt.js',
         'scripts/v173_check.py', 'scripts/v173_push.py']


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
