#!/usr/bin/env python3
"""v108 — 수집한 한국어 UI 문장을 6개 언어로 기계 번역해 js/i18n/mt-<lang>.js 로 저장.
   (clients5.google.com/translate_a/t 공개 엔드포인트 · 배치 20개 · 캐시 사용)
   사람이 다듬은 핵심 문구는 js/i18n/<lang>.js 가 뒤에 로드되어 덮어쓴다."""
import json, os, sys, time, urllib.parse, urllib.request

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
SRC = os.path.join(HERE, '_ko_strings.json')
CACHE = os.path.join(HERE, '_tr_cache.json')
OUT = os.path.join(ROOT, 'js', 'i18n')
LANGS = ['en', 'ja', 'zh-TW', 'vi', 'es', 'pt']
API = 'https://clients5.google.com/translate_a/t?client=dict-chrome-ex&sl=ko&tl={tl}'

cache = json.load(open(CACHE)) if os.path.exists(CACHE) else {}

def translate(batch, tl):
    qs = '&'.join('q=' + urllib.parse.quote(s, safe='') for s in batch)
    url = API.format(tl=tl) + '&' + qs
    req = urllib.request.Request(url, headers={'User-Agent': 'Mozilla/5.0'})
    with urllib.request.urlopen(req, timeout=25) as r:
        data = json.loads(r.read().decode('utf-8'))
    if isinstance(data, list) and data and isinstance(data[0], str):
        return data
    if isinstance(data, list) and data and isinstance(data[0], list):
        return [d[0] for d in data]
    return None

def main():
    src = json.load(open(SRC))
    keys = [k for k in src if any('\uac00' <= c <= '\ud7a3' for c in k)]
    keys.sort()
    print('strings', len(keys))
    for tl in LANGS:
        out = {}
        todo = [k for k in keys if cache.get(tl, {}).get(k) is None]
        for i in range(0, len(todo), 20):
            batch = todo[i:i + 20]
            for attempt in range(3):
                try:
                    res = translate(batch, tl)
                    if res and len(res) == len(batch):
                        cache.setdefault(tl, {})
                        for a, b in zip(batch, res):
                            cache[tl][a] = b
                        break
                    else:
                        raise ValueError('bad batch len %s' % (len(res) if res else None))
                except Exception as e:
                    print('  retry', tl, i, e)
                    time.sleep(1.2)
            time.sleep(0.25)
            if i % 200 == 0:
                json.dump(cache, open(CACHE, 'w'), ensure_ascii=False)
                print(' ', tl, i, '/', len(todo), flush=True)
        for k in keys:
            v = cache.get(tl, {}).get(k)
            if v:
                out[k] = v.strip()
        os.makedirs(OUT, exist_ok=True)
        path = os.path.join(OUT, 'mt-%s.js' % tl.replace('zh-TW', 'zhtw').replace('-', ''))
        body = json.dumps(out, ensure_ascii=False, indent=0)
        js = ('/*! 꼬마일레븐 FC v108 — %s 자동 번역 사전(수집 문장). 사람이 다듬은 문구는 js/i18n/%s.js 가 덮는다. */\n'
              '(function(global){var I=(global.DS||{}).I18N;if(!I)return;I.merge(%s, %s);})(window);\n'
              % (tl, tl.replace('zh-TW', 'zhtw'), json.dumps(tl), body))
        open(path, 'w', encoding='utf-8').write(js)
        print('wrote', path, len(out))
    json.dump(cache, open(CACHE, 'w'), ensure_ascii=False)

if __name__ == '__main__':
    main()
