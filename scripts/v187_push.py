#!/usr/bin/env python3
"""v187 배포 — GitHub Git Data API 로 blob→tree→commit→ref.
origin/main 최신 base_tree(2e19488f · v186) 위에 v187 변경 파일만 얹는다(다른 변경 보존).
블롭 업로드는 재개 가능(shas 캐시).
  MSG="…" python3 scripts/v187_push.py
"""
import base64, json, os, subprocess

REPO = 'hojin8811-dev/Dot-soccer'
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BRANCH = 'main'
CACHE = os.path.join(ROOT, 'blobs_v187.json')


def default_msg():
    return (
        "fix(v187): 다국어 잔여(중계 say 6종 · 비서 첫 인사말) + 어색한 번역 + 결과서 패스/태클 우리:상대 분리\n\n"
        "호진 지시: v187 — 다국어 잔여 2건과 결과서 패스·태클 분리. 경기 밸런스·판정(xG·골 확률·트래핑·체력)은 한 줄도 건드리지 않았다.\n"
        "작업 기준 origin/main = 2e19488f(v186).\n\n"
        "① [다국어] 중계 피드 say() 로마자 제거 — v184 에서 남은 6종('— 공을 제대로 처리하지 못합니다!'·'쳐낸 공이 골라인 뒤로 흐릅니다 — 코너킥!'·\n"
        "   '태클에 맞은 공이…'·'흐른 공을 그대로 때립니다!'·'🧱 수비가 공을 걷어내지만…' 등)은 문장 앞에 선수 이름+조사가 붙어\n"
        "   사전·패턴을 비켜갔다. 이름+조사 패턴(비캡처 (?:이|가))과 변하는 마무리 조각 사전으로 6개 언어 등록.\n"
        "   같은 원인으로 로마자로 떨어지던 골·슛·골대·선방·골킥·세컨드볼·태클·반칙·카드·세트피스 대형·프리킥·교체·미션·팁·비서 제보까지\n"
        "   함께 패턴화했다(패턴 96종 + 조각 40여 종). 화면은 문장을 “…” 로 감싸 한 노드로 그리므로 앞 기호가 떼어진 본문이\n"
        "   패턴 검사에 들어간다 — 그래서 패턴에서 이모지를 떼고, 기존 사전의 일반 패턴('^(\\\\S{1,7}) — (.+)$')보다 먼저 검사되게 앞에 둔다.\n"
        "   실측 844×390 실경기 90분: en 피드 245줄 · ko 229줄 로마자 문장형 0종(남은 것은 선수 이름 표기뿐).\n"
        "② [다국어] 창단 직후 비서 첫 인사말 — “감독님! 구단 비서 ○○○입니다. 만나서 정말 반가워요!” 가 6개 언어에서\n"
        "   로마자(Gamdoknim! Koo Dan Biseo …)로 떨어졌다. 원인은 IA.translate 가 사전 조회 실패 뒤 '접두 기호 분리'에서 앞따옴표를 떼고\n"
        "   본문만 다시 옮기는데 기존 패턴(patx-*)은 앞뒤 따옴표를 포함해 매칭되지 않은 것. 따옴표 없는(뒤따옴표 선택) 패턴을 새로 넣었다.\n"
        "   실측 6개 언어: en “Boss! I'm Junho Kang, the club secretary. Really glad to meet you!” · ja “監督! 球団秘書のカン・ジュノです…\n"
        "   · zh-TW · vi · es · pt — 한글 0 · 로마자 음차 0.\n"
        "③ [다국어] 어색한 기계번역 교정 — '전방 압박'(anterior pressure · presión anterior · 前方の出版物) → High press / ハイプレス /\n"
        "   高位壓迫 / Ép sân tầm cao / Presión alta / Pressão alta, '후방 빌드업'(rear build up · acumulación trasera) → Build from the back 등\n"
        "   지시·감독 성향·보완 문구 30여 키를 실제 축구 용어로 덮어썼다(사전 병합은 이 파일이 마지막 = 앞선 mt 값을 이긴다).\n"
        "④ [결과서] 패스 · 태클 우리 : 상대 분리 — v186 은 선방만 분리했고 '패스 · 태클'은 양 팀 합산 한 칸이었다.\n"
        "   js/match.js stats 에 passesHome/passesAway · tacklesHome/tacklesAway 를 추가(합계 passes/tackles 는 그대로 유지 — 평점·총평 계측 호환),\n"
        "   결과서는 '패스 81 : 66 (우리 : 상대)' · '태클 1 : 1 (우리 : 상대)' 두 줄로 적는다(7개 언어 라벨).\n"
        "   실측 화면 = 엔진: en 81:66 / 1:1 · ko 76:62 / 0:1 — 불일치 0.\n\n"
        "검증 scripts/v187_check.py (844×390 실클릭 · 헤드리스 크로미움 · 섹션별 실행):\n"
        "A 6 버전·캐시(쿼리 312곳 ?v=187&b=218 · CACHE dot-soccer-v187-20261215-1 · v186 자산 보존 · DS.VER v187)\n"
        "B 3 js 문법 0 · 부팅 콘솔 0 · 404 0   C 2 타이틀·상단바 v187\n"
        "D 3 창단 직후 비서 첫 인사말 6개 언어(한글 0 · 로마자 0 · 문장 길이)\n"
        "E 5 실경기 90분(en) — 피드 245줄 로마자 문장형 0 · 콘솔 0 · 404 0\n"
        "F 3 결과서 패스·태클 우리:상대 = 엔진 집계 · '(us : them)' 라벨\n"
        "G 5 한국어 회귀(인사말 원문 · 기존 번역 유지)\n"
        "섹션별 합계 33 PASS / 0 FAIL. 스크린샷 /workspace/downloads/v187/."
    )


MSG = os.environ.get('MSG') or default_msg()

FILES = ['index.html', 'sw.js', 'manifest.webmanifest', 'HANDOFF.md',
         'js/game.js', 'js/match.js', 'js/i18n/v187-tags.js',
         'scripts/v187_check.py', 'scripts/v187_probe.py', 'scripts/v187_live.py', 'scripts/v187_push.py']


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
    want = os.environ.get('BASE_SHA')
    if want and not head.startswith(want):
        raise SystemExit('원격 main 이 %s 가 아니다(현재 %s) — 최신 위에 다시 얹어야 한다' % (want, head))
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
