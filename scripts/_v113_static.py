#!/usr/bin/env python3
"""v113 정적 검사 — 코드를 읽어 '범위를 넘은 변경'이 없는지 본다(브라우저 없이).

  python3 scripts/_v113_static.py

  ① 주간 디비전 집계는 리그 분기에서만 (onLeague 호출 지점)
  ② S.division 은 여전히 1·2부 숫자 (객체로 덮지 않음)
  ③ 결제 잠금 그대로 (iap.js IAP_PUBLIC = false · 파일 무변경)
  ④ saveFormat 을 올리지 않음 (SAVE_FORMAT = 2)
  ⑤ 하프타임 시트는 자동 진행(isAuto)에서 뜨지 않는다 (가드 존재)
  ⑥ 팀 토크 효과는 표(DS.V113.TALK) 밖에서 수치를 만들지 않는다
  ⑦ v113 이 건드린 파일 목록이 예상과 같다(git diff 기준)
"""
import os, re, sys, subprocess

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PASS, FAIL = [], []


def ok(name, cond, detail=''):
    (PASS if cond else FAIL).append(name)
    print(('  PASS ' if cond else '  FAIL ') + name + ((' — ' + str(detail)) if detail != '' else ''))
    return cond


def read(p):
    with open(os.path.join(ROOT, p), encoding='utf-8') as f:
        return f.read()


def main():
    game = read('js/game.js')
    match = read('js/match.js')
    v113 = read('js/v113.js')
    iap = read('js/iap.js')

    print('\n[1] 주간 디비전 — 리그 분기에서만 집계')
    calls = [m.start() for m in re.finditer(r'DS\.V113\.onLeague', game)]
    ok('onLeague 호출 2곳 이하(정의 확인용 주석 포함)', len(calls) <= 2, len(calls))
    # 리그 분기(= kind === 'league') 안에 있는지: 분기 시작 위치보다 뒤, 다음 else if 이전
    m = re.search(r"if \(kind === 'league'\) \{\n      playMatchRows", game)
    seg = ''
    if m:
        end = game.find('} else if (kind ===', m.end())
        seg = game[m.end():end if end > 0 else m.end() + 4000]
    ok("onLeague 가 if (kind === 'league') 분기 안에 있다", 'DS.V113.onLeague' in seg,
       'onLeague in league branch' if 'DS.V113.onLeague' in seg else 'not found in branch')
    calls2 = re.findall(r'DS\.V113\.onLeague', game)
    ok('게임 흐름의 onLeague 호출은 1곳(나머지는 QA 훅)', len(calls2) == 2 and 'league: function' in game, len(calls2))

    print('\n[2] S.division 은 1·2부 숫자 그대로')
    ok('S.division 에 객체를 넣지 않는다', not re.search(r'S\.division\s*=\s*\{', game) and not re.search(r'S\.division\s*=\s*\{', v113))
    ok('주간 디비전 상태는 S.wkdiv 하나', ("S.wkdiv" in v113) and ("S.wkdiv" in game))
    def strip_comments(src):
        src = re.sub(r'/\*[\s\S]*?\*/', '', src)
        return re.sub(r'(?m)//.*$', '', src)
    ok('v113.js 코드가 S.division 을 읽지도 쓰지도 않는다', 'S.division' not in strip_comments(v113))

    print('\n[3] 결제 잠금 그대로')
    ok('iap.js IAP_PUBLIC = false 유지', bool(re.search(r'IAP_PUBLIC\s*=\s*false', iap)),
       (re.search(r'var IAP_PUBLIC\s*=\s*(\w+)', iap) or [''])[1] if re.search(r'IAP_PUBLIC\s*=\s*(\w+)', iap) else 'not found')

    print('\n[4] 세이브 형식')
    ok('SAVE_FORMAT = 2 유지(올리지 않음)', bool(re.search(r'SAVE_FORMAT\s*=\s*2\b', game)),
       (re.search(r'SAVE_FORMAT\s*=\s*(\d+)', game) or ['', '?'])[1])
    ok('세이브 삭제(wipeCheck) 기준을 바꾸지 않았다', "d.saveFormat = SAVE_FORMAT" in game)

    print('\n[5] 하프타임 시트 가드')
    ok('자동 진행(isAuto) 가드 존재', 'isAuto' in game and 'v113TalkAuto' in game)
    ok('경기당 1회 가드(shown/key)', 'v113Talk.shown' in game and 'v113Talk.key' in game)
    ok('시트는 스킵 버튼을 가진다', 'wktalkskip' in game)

    print('\n[6] 팀 토크 수치는 표 한 곳')
    ok('v113.js 에 3개 선택지의 엔진 계수', all(k in v113 for k in ['errK', 'shotK', 'press', 'drainK']))
    ok('match.js 가 표(talkEng)를 읽는다', 'talkEng()' in match and 'DS.V113.talkOf' in match)
    ok('match.js 에 옛 고정값(0.80/1.10/1.07) 잔존 없음',
       not re.search(r"talk === 'calm'", match) and not re.search(r"talk === 'press'", match))

    print('\n[7] 바뀐 파일 목록')
    try:
        out = subprocess.run(['git', '-C', ROOT, 'status', '--porcelain', '--',
                              'index.html', 'sw.js', 'HANDOFF.md', 'css', 'js', 'scripts'],
                             capture_output=True, text=True, timeout=120).stdout
        changed = sorted([l[3:].strip() for l in out.splitlines() if l.strip()])
        print('   ', changed)
        allowed = ('index.html', 'sw.js', 'HANDOFF.md', 'js/game.js', 'js/match.js', 'js/i18n.js', 'js/v113.js',
                   'css/style.css', 'scripts/v113_check.py', 'scripts/_v113_static.py', 'scripts/_probe_contrast.py')
        bad = [c for c in changed if not (c in allowed or c.startswith('js/i18n/v113-') or c.startswith('scripts/_v113_'))]
        ok('변경 파일이 v113 범위 안', not bad, bad)
        ok('assets/·js/iap.js 는 손대지 않음', not any(c.startswith('assets/') or c == 'js/iap.js' for c in changed))
    except Exception as e:
        ok('git status 읽기', False, str(e)[:120])

    print('\n' + '=' * 60)
    print('v113 STATIC — %d PASS / %d FAIL' % (len(PASS), len(FAIL)))
    if FAIL:
        print('FAIL:', FAIL)
    return 0 if not FAIL else 1


if __name__ == '__main__':
    sys.exit(main())
