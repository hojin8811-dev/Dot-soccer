#!/usr/bin/env python3
"""v142b — 유저 노출 문자열 후보 정적 스캔.

js/**/*.js · index.html 에서 문자열 리터럴을 뽑아, 내부/개발/계획 냄새가 나는 것만 모아 보여준다.
  · 버전 코드(v142 · v141e …)
  · 내부 계획/미구현 어휘(순차 업데이트 · 추후 오픈 · 예정 · 테스트 · 임시 · 미구현 · 준비 중 …)
  · 개발/운영 내부 어휘(브리지 · 세이브 · QA · 디버그 · 관리자 · 로컬 · 심사 · 저장소 · 커밋 …)
  · 영문 기술어(TODO · FIXME · placeholder · debug …)

  python3 scripts/v142b_scan.py            # 전체
  python3 scripts/v142b_scan.py --all      # 걸러진 것까지 전부
"""
import os
import re
import sys

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FILES = [os.path.join(REPO, 'index.html')]
for root, dirs, names in os.walk(os.path.join(REPO, 'js')):
    for n in sorted(names):
        if n.endswith('.js'):
            FILES.append(os.path.join(root, n))

VER = re.compile(r'(?<![A-Za-z0-9_])v\d{2,3}[a-z]?(?![A-Za-z0-9_])')
BAD = [
    ('계획', r'순차\s*업데이트|추후\s*(?:오픈|공개|추가|업데이트|지원)|오픈\s*예정|공개\s*예정|출시\s*예정|업데이트\s*예정|준비\s*중|개발\s*중|미구현|미완성|향후|차기\s*버전|다음\s*버전|예정입니다|예정입니다'),
    ('테스트', r'테스트|시범|베타|임시|가짜|placeholder|dummy|mock'),
    ('내부', r'브리지|세이브|QA|디버그|debug|관리자|어드민|admin|로컬|local|심사|저장소|커밋|커밋|리셋|티켓|스키마|마이그레이션'),
    ('심사/스토어', r'플레이스토어|플레이 스토어|구글\s*플레이|스토어\s*심사|검은망고|내부\s*테스트'),
]
LIT = re.compile(r"""(?:'((?:[^'\\\n]|\\.)*)'|"((?:[^"\\\n]|\\.)*)")""")
CJK = re.compile(r'[\uac00-\ud7a3]')


def literals(path):
    src = open(path, encoding='utf-8').read()
    # 주석 제거(대략) — 라인 주석·블록 주석 안의 문자열은 화면에 안 나온다
    def _blk(m):
        return re.sub(r'[^\n]', ' ', m.group(0))
    src = re.sub(r'/\*.*?\*/', _blk, src, flags=re.S)
    src = re.sub(r'(?m)^\s*//.*$', _blk, src)
    for m in LIT.finditer(src):
        s = m.group(1) if m.group(1) is not None else m.group(2)
        if not s:
            continue
        line = src.count('\n', 0, m.start()) + 1
        yield line, s


def main():
    show_all = '--all' in sys.argv
    hits = 0
    for f in FILES:
        rel = os.path.relpath(f, REPO)
        for line, s in literals(f):
            if len(s) > 400:
                continue
            why = []
            if VER.search(s):
                why.append('VER')
            for name, rx in BAD:
                if re.search(rx, s, re.I):
                    why.append(name)
            if not why:
                if not show_all:
                    continue
                why = ['-']

            hits += 1
            print('%-34s %6d  [%s]  %s' % (rel, line, ','.join(sorted(set(why))), s[:200]))
    print('\n=== %d hit(s) ===' % hits, file=sys.stderr)


if __name__ == '__main__':
    main()
