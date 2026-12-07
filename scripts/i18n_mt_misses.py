#!/usr/bin/env python3
"""수집한 '번역 누락(miss)' 문장을 6개 언어로 기계 번역해 js/i18n/mtx-<lang>.js · patx-<lang>.js 로 보탠다.
   누적 저장소(scripts/_mt_miss_store.json)에 쌓아 두고 매번 파일 전체를 다시 쓴다(이전 보탬 유지)."""
import json, os, re, time, urllib.parse, urllib.request

HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE)
MISS = os.path.join(HERE, '_miss_all.json')
CACHE = os.path.join(HERE, '_tr_cache.json')
STORE = os.path.join(HERE, '_mt_miss_store.json')
OUT = os.path.join(ROOT, 'js', 'i18n')
LANGS = ['en', 'ja', 'zh-TW', 'vi', 'es', 'pt']
API = 'https://clients5.google.com/translate_a/t?client=dict-chrome-ex&sl=ko&tl={tl}'

cache = json.load(open(CACHE)) if os.path.exists(CACHE) else {}
store = json.load(open(STORE)) if os.path.exists(STORE) else {}


def translate(batch, tl):
    qs = '&'.join('q=' + urllib.parse.quote(s, safe='') for s in batch)
    req = urllib.request.Request(API.format(tl=tl) + '&' + qs, headers={'User-Agent': 'Mozilla/5.0'})
    with urllib.request.urlopen(req, timeout=25) as r:
        data = json.loads(r.read().decode('utf-8'))
    if isinstance(data, list) and data and isinstance(data[0], str):
        return data
    if isinstance(data, list) and data and isinstance(data[0], list):
        return [d[0] for d in data]
    return None


def fname(lang, prefix):
    return '%s-%s.js' % (prefix, lang.replace('zh-TW', 'zhtw').replace('-', ''))


def main():
    keys = sorted(json.load(open(MISS)).keys())
    print('misses', len(keys))
    for tl in LANGS:
        st = store.setdefault(tl, {'dict': {}, 'pat': []})
        todo = [k for k in keys if k not in st['dict'] and k not in [p[2] for p in st['pat']]]
        for i in range(0, len(todo), 20):
            batch = todo[i:i + 20]
            for _ in range(3):
                try:
                    res = translate(batch, tl)
                    if res and len(res) == len(batch):
                        for k, v in zip(batch, res):
                            if not v:
                                continue
                            v = v.strip()
                            if '⟪' in k:
                                n = k.count('⟪0⟫')
                                if '⟪' not in v:
                                    continue
                                parts = k.split('⟪0⟫')
                                rx = '^' + '(.+?)'.join(re.escape(x).replace('\\ ', ' ') for x in parts) + '$'
                                rep = v
                                for j in range(n):
                                    rep = rep.replace('⟪%d⟫' % j, '{%d}' % j)
                                if '⟪' in rep:
                                    continue
                                if rep.replace('{%d}' % 0, '').strip(' .·:-') == '':
                                    continue
                                st['pat'].append([rx, rep, k])
                            else:
                                st['dict'][k] = v
                        break
                    raise ValueError('bad')
                except Exception:
                    time.sleep(1.0)
            time.sleep(0.2)

        body = json.dumps({k: v for k, v in st['dict'].items()}, ensure_ascii=False, indent=0)
        open(os.path.join(OUT, fname(tl, 'mtx')), 'w', encoding='utf-8').write(
            '/*! 꼬마일레븐 FC v108 — %s 보충 번역(검수 중 발견한 누락 문장). */\n'
            '(function(global){var I=(global.DS||{}).I18N;if(!I)return;I.merge(%s, %s);})(window);\n'
            % (tl, json.dumps(tl), body))
        pats = [[p[0], p[1]] for p in st['pat']]
        open(os.path.join(OUT, fname(tl, 'patx')), 'w', encoding='utf-8').write(
            '/*! 꼬마일레븐 FC v108 — %s 이름·숫자가 끼는 문장 패턴(보충). */\n'
            '(function(global){var I=(global.DS||{}).I18N;if(!I)return;I.PATT[%s]=(I.PATT[%s]||[]).concat(%s);})(window);\n'
            % (tl, json.dumps(tl), json.dumps(tl), json.dumps(pats, ensure_ascii=False)))
        print(' ', tl, 'dict', len(st['dict']), 'pat', len(pats))
    json.dump(store, open(STORE, 'w'), ensure_ascii=False)
    json.dump(cache, open(CACHE, 'w'), ensure_ascii=False)


if __name__ == '__main__':
    main()
