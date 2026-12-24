#!/usr/bin/env python3
"""v248 — index.html이 참조하는 CSS 65개를 순서 그대로 css/bundle.css 하나로 합친다.
CSS 파일을 고친 뒤에는 이 스크립트를 다시 돌려야 한다(안 돌리면 번들이 옛 스타일).
사용: python3 scripts/build_css_bundle.py  (index.html의 링크 목록이 출처)"""
import os, re
HERE = os.path.dirname(os.path.abspath(__file__)); REPO = os.path.dirname(HERE)
idx = open(os.path.join(REPO, 'index.html'), encoding='utf-8').read()
css = re.findall(r'<link rel="stylesheet" href="(css/[^"?]+)', idx)
css = [c for c in css if c != 'css/bundle.css']
if not css:  # 이미 번들로 교체된 뒤에는 기존 번들 헤더의 목록을 쓴다
    # v251 — 헤더 목록은 번들 전체에 흩어져 있어 4000자만 읽으면 첫 파일만 다시 묶인다(855KB→525KB 사고). 전체에서 수집.
    head = open(os.path.join(REPO, 'css/bundle.css'), encoding='utf-8').read()
    css = re.findall(r'/\* == (css/[^ ]+) == \*/', head)
out = ['/* v248 번들 — scripts/build_css_bundle.py 생성. 직접 고치지 말 것(원본 CSS 수정 후 재생성). */']
total = 0
for c in css:
    body = open(os.path.join(REPO, c), encoding='utf-8').read()
    out.append('/* == %s == */\n%s' % (c, body))
    total += len(body.encode())
open(os.path.join(REPO, 'css/bundle.css'), 'w', encoding='utf-8').write('\n'.join(out))
print('bundled %d files, %d bytes' % (len(css), total))
