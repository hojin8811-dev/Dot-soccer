#!/usr/bin/env python3
"""JS 템플릿 문자열(`...${x}...`)에서 동적 문장 패턴을 만들어 번역한다.
   결과: js/i18n/pat-mt.js  (PATT[lang] 에 정규식·치환문 추가)"""
import json, os, re, time, urllib.parse, urllib.request

HERE=os.path.dirname(os.path.abspath(__file__)); ROOT=os.path.dirname(HERE)
CACHE=os.path.join(HERE,'_tpl_cache.json')
API='https://clients5.google.com/translate_a/t?client=dict-chrome-ex&sl=ko&tl={tl}'
LANGS=['en','ja','zh-TW','vi','es','pt']
HANG=re.compile(r'[\uac00-\ud7a3]')
TPL=re.compile(r'`((?:\\.|[^`\\])*)`', re.S)

def js_unescape(s):
    return (s.replace('\\n','\n').replace('\\t','\t').replace("\\'","'").replace('\\"','"')
             .replace('\\\\','\\'))

def esc_re(s):
    return re.sub(r'([\\^$.|?*+(){}\[\]])', r'\\\\\\1', s)

def collect():
    out={}
    for f in ['js/game.js','js/match.js','js/data.js','js/v107.js','js/iap.js','js/pvp.js']:
        s=open(os.path.join(ROOT,f),encoding='utf-8').read()
        for m in TPL.finditer(s):
            raw=m.group(1)
            if not HANG.search(raw): continue
            if '<' in raw or '>' in raw: continue      # HTML 조각은 DOM 텍스트가 아니다
            if len(raw)>260: continue
            parts=[]; idx=0; n=0; ok=True
            for mm in re.finditer(r'\$\{', raw):
                pass
            # split by ${...} with brace matching
            i=0; buf=''
            while i < len(raw):
                if raw.startswith('${', i):
                    depth=1; j=i+2
                    while j < len(raw) and depth:
                        if raw[j]=='{': depth+=1
                        elif raw[j]=='}': depth-=1
                        j+=1
                    if depth: ok=False; break
                    parts.append(buf); buf=''
                    n+=1
                    i=j
                else:
                    buf+=raw[i]; i+=1
            if not ok: continue
            parts.append(buf)
            if n==0: continue
            text=''.join(p + (('⟪%d⟫'%k) if k<n else '') for k,p in enumerate(parts))
            text=js_unescape(text).strip()
            if not HANG.search(text): continue
            if text in out: continue
            out[text]=parts
    return out

def translate(q,tl):
    url=API.format(tl=tl)+'&q='+urllib.parse.quote(q,safe='')
    req=urllib.request.Request(url, headers={'User-Agent':'Mozilla/5.0'})
    d=json.loads(urllib.request.urlopen(req,timeout=25).read().decode('utf-8'))
    if isinstance(d,list) and d and isinstance(d[0],str): return d[0]
    if isinstance(d,list) and d and isinstance(d[0],list): return d[0][0]
    return None

def main():
    tpls=collect()
    print('templates',len(tpls))
    cache=json.load(open(CACHE)) if os.path.exists(CACHE) else {}
    for tl in LANGS:
        cache.setdefault(tl,{})
        todo=[t for t in tpls if cache[tl].get(t) is None]
        for i in range(0,len(todo),10):
            batch=todo[i:i+10]
            for _ in range(3):
                ok=True; res=[]
                for q in batch:
                    try:
                        r=translate(q,tl)
                        if r is None: ok=False; break
                        res.append(r)
                        time.sleep(0.12)
                    except Exception:
                        ok=False; break
                if ok:
                    for q,r in zip(batch,res): cache[tl][q]=r
                    break
                time.sleep(1.0)
        print(' ',tl,len(todo))
    json.dump(cache,open(CACHE,'w'),ensure_ascii=False)
    # build JS
    rows=[]
    for tl in LANGS:
        arr=[]
        for text,parts in tpls.items():
            hit=cache[tl].get(text)
            if not hit or '⟪' not in hit: continue
            # regex from original parts
            rx='^'+'(.+?)'.join(esc_re(p.strip() and p or '') for p in parts)+'$'
            # simpler: escape each raw part as-is (keep spaces)
            rx='^'+'(.+?)'.join(re.escape(p) for p in parts)+'$'
            rep=hit
            for k in range(len(parts)-1):
                rep=rep.replace('⟪%d⟫'%k,'{%d}'%k)
            if '⟪' in rep: continue
            arr.append([rx,rep.replace('\\','\\\\').replace('"','\\"')])
        rows.append((tl,arr))
        print('patterns',tl,len(arr))
    out=[]
    out.append('/*! 꼬마일레븐 FC v108 — 동적 문장(템플릿) 자동 번역 패턴: js/i18n/pat-mt.js */')
    out.append('(function(global){var I=(global.DS||{}).I18N;if(!I)return;var P=I.PATT;')
    for tl,arr in rows:
        out.append('P[%s]=(P[%s]||[]).concat(%s);'%(json.dumps(tl),json.dumps(tl),
            json.dumps(arr,ensure_ascii=False)))
    out.append('})(window);')
    open(os.path.join(ROOT,'js','i18n','pat-mt.js'),'w',encoding='utf-8').write('\n'.join(out))
    print('wrote js/i18n/pat-mt.js')

if __name__=='__main__':
    main()
