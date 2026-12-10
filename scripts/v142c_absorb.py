#!/usr/bin/env python3
"""v142c — i18n 검수에서 남은 문장을 사전 작업 목록(todo-en.json)에 흡수한다.

  python3 scripts/v142c_absorb.py [en|ja|…]     # 기본 en
이름(성+이름 조합)은 로마자 표기가 설계상 정상이므로 제외한다.
"""
import json, os, re, sys

TMP = '/workspace/tmp142c'
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
src = open(os.path.join(ROOT, 'js/data.js'), encoding='utf-8').read()
SUR = set(eval(re.search(r"var SURNAME = (\[[^\]]*\])", src).group(1)))
GIV = set(eval(re.search(r"var GIVEN = (\[[^\]]*\])", src).group(1)))


def is_name(t):
    b = re.sub(r'[^가-힣]', '', t)
    if not b:
        return False
    if re.fullmatch(r'[가-힣]{2,4}', b):
        return ((b[0] in SUR and b[1:] in GIV) or (b[:2] in SUR and b[2:] in GIV)
                or (b[1:] in GIV and len(b) == 3 and b[0] in SUR))
    # '▶ 이름' · '이름 6.0' 같은 꼴
    parts = re.findall(r'[가-힣]{2,4}', b)
    return bool(parts) and all(re.fullmatch(r'[가-힣]{2,4}', p) and (p[0] in SUR and p[1:] in GIV) for p in parts)


def main():
    lang = sys.argv[1] if len(sys.argv) > 1 else 'en'
    f = os.path.join(TMP, 'i18n-%s.json' % lang.replace('-', ''))
    if not os.path.exists(f):
        raise SystemExit('먼저 scripts/v142c_i18n_check.py %s 를 돌리세요' % lang)
    d = json.load(open(f))
    todo_path = os.path.join(TMP, 'todo-en.json')
    todo = dict(json.load(open(todo_path))) if os.path.exists(todo_path) else {}
    added = []
    for s, n in d['miss']:
        s = re.sub(r'\s+', ' ', s).strip()
        if not s or s in todo or is_name(s):
            continue
        todo[s] = n
        added.append(s)
    json.dump(sorted(todo.items(), key=lambda kv: (-kv[1], kv[0])), open(todo_path, 'w'), ensure_ascii=False, indent=1)
    print(lang, '흡수', len(added), '· 전체', len(todo))
    for s in sorted(added):
        print('  +', s[:100])


if __name__ == '__main__':
    main()
