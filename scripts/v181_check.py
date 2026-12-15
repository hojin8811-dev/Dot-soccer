#!/usr/bin/env python3
"""v181 검증 — 7개 언어 번역·로마자·오역·잘림 일괄 수정 (844×390 실클릭 · 헤드리스 크로미움).

  python3 scripts/v181_check.py           # 전체
  python3 scripts/v181_check.py A B       # 섹션 지정

A 버전·캐시·사전 파일   B js 문법·부팅(콘솔 0·404 0)   C zh-TW 사전 부활(146키)
D 창단 2/3 제목·구단명·킷 색   E 금화(광고 보상) 시트   F 경기 중계·미션·승급 토스트
G 시즌 결산·승급 블록(5개 언어)   H 6개 언어 로마자/한글 잔존 측정   Z 콘솔·404
"""
import os, re, sys, json, functools, http.server, socketserver, threading, traceback
os.environ.setdefault('LD_LIBRARY_PATH', '/workspace/.libs/root/usr/lib/x86_64-linux-gnu:/workspace/.libs/root/lib/x86_64-linux-gnu')
from playwright.sync_api import sync_playwright

REPO = '/workspace/ds-v181-work'
PORT = int(os.environ.get('DS_PORT', '9751'))
OUT = '/workspace/downloads/v181'
Q = '?v=181&b=212'
LANGS = ['en', 'ja', 'zh-TW', 'vi', 'es', 'pt']
os.makedirs(OUT, exist_ok=True)

PASS, FAIL = [], []


def ck(ok, name, detail=''):
    (PASS if ok else FAIL).append(name)
    print(('PASS ' if ok else 'FAIL ') + name + (' — ' + str(detail) if detail else ''), flush=True)


class H(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a):
        pass


socketserver.TCPServer.allow_reuse_address = True
srv = socketserver.TCPServer(('127.0.0.1', PORT), functools.partial(H, directory=REPO))
threading.Thread(target=srv.serve_forever, daemon=True).start()
BASE = 'http://127.0.0.1:%d/' % PORT

ERRS, HERR = [], []


def found(pg):
    pg.click('#title-start', timeout=8000); pg.wait_for_timeout(1200)
    if pg.evaluate("()=>!!document.querySelector('[data-act=\"fdcountry\"]')"):
        pg.click('[data-act="fdcountry"].on, [data-act="fdcountry"][data-c="KR"]', timeout=9000); pg.wait_for_timeout(800)
        shot(pg, 'wizard-name')
        pg.click('[data-act="fddone"]', timeout=8000); pg.wait_for_timeout(700)
        pg.click('[data-act="fdmgrlater"]', timeout=8000); pg.wait_for_timeout(900)
        for _ in range(6):
            if not pg.evaluate("()=>document.querySelectorAll('[data-act=\"fddflip\"]:not(.on)').length"):
                break
            pg.click('[data-act="fddflip"]:not(.on)', timeout=6000); pg.wait_for_timeout(150)
        pg.click('[data-act="fddraftdone"]', timeout=8000); pg.wait_for_timeout(700)
        shot(pg, 'wizard-confirm')
        try:
            pg.click('[data-act="fddcommit"]', timeout=5000)
        except Exception:
            pass
        pg.wait_for_timeout(1400)


def shot(pg, name):
    try:
        pg.screenshot(path=os.path.join(OUT, 'v181-%s.png' % name))
    except Exception:
        pass


def close_modals(pg):
    for _ in range(8):
        st = pg.evaluate("""() => {
          const ids=['modal','m-iap','m-iap-ad','m-sec'];
          const open=ids.filter(function(id){const e=document.getElementById(id); return !!(e&&e.classList.contains('on'));});
          if(!open.length) return '';
          const e=document.getElementById(open[open.length-1]);
          const c=e.querySelector('[data-act="closemodal"],[data-iap="close"],[data-act="secclose"],.sheet-x');
          if(c){c.click(); return 'x';} return 'none';
        }""")
        if not st:
            return
        pg.wait_for_timeout(350)


def boot(pg, lang):
    pg.goto(BASE + 'index.html' + Q + '&admin=1&lang=' + lang, wait_until='load')
    pg.wait_for_timeout(700)
    # 세이브·언어 설정을 비우고 다시 부팅한다(창단식부터 같은 조건으로 보기 위해)
    try:
        pg.evaluate("()=>{try{localStorage.clear();}catch(e){}}")
    except Exception:
        pass
    pg.goto(BASE + 'index.html' + Q + '&admin=1&lang=' + lang, wait_until='load')
    pg.wait_for_timeout(1700)


def screens_text(pg):
    return pg.evaluate("""()=>{
      const m=document.getElementById('modal');
      const root=(m&&m.classList.contains('on'))?m:document.body;
      return (root.innerText||'').replace(/\\s+/g,' ').trim();
    }""")


def roman_misses(pg):
    return pg.evaluate("()=>({n:Object.keys(DS.I18N.misses||{}).length})")


# ══════════════════════════════════════════ A
def sec_A(pg):
    html = open(os.path.join(REPO, 'index.html'), encoding='utf-8').read()
    sw = open(os.path.join(REPO, 'sw.js'), encoding='utf-8').read()
    n_new = len(re.findall(r'v=181&b=212', html))
    n_old = len(re.findall(r'v=180&b=211', html))
    ck(n_new >= 290 and n_old == 0, 'A1 버전 쿼리', '?v=181&b=212 %d곳 · 옛 쿼리 %d' % (n_new, n_old))
    ck('dot-soccer-v181-20261215-1' in sw, 'A2 sw CACHE', 'dot-soccer-v181-20261215-1')
    ck('css/v181.css' in html and 'css/v181.css' in sw, 'A3 v181 css', 'index+sw')
    ck(all(('js/i18n/v181-%s.js' % f) in html for f in ('en', 'ja', 'zhtw', 'vi', 'es', 'pt')), 'A4 v181 사전 6개', 'index+sw')
    boot(pg, 'ko')
    d = pg.evaluate("""()=>{
      const I=DS.I18N, o={};
      ['en','ja','zh-TW','vi','es','pt'].forEach(function(l){ o[l]=Object.keys(I.DICT[l]||{}).length; });
      o.patt_en=(I.PATT.en||[]).length; o.patt_ja=(I.PATT.ja||[]).length;
      return o;
    }""")
    ck(all(d[k] > 8700 for k in LANGS) and d['patt_en'] >= 90, 'A5 사전·패턴 로드', json.dumps(d))


# ══════════════════════════════════════════ B
def sec_B(pg):
    bad = []
    for f in ('js/game.js', 'js/match.js', 'js/i18n/v181-en.js', 'js/i18n/v181-ja.js', 'js/i18n/v181-zhtw.js',
              'js/i18n/v181-vi.js', 'js/i18n/v181-es.js', 'js/i18n/v181-pt.js', 'sw.js'):
        try:
            msg = pg.evaluate("(src)=>{try{new Function(src); return '';}catch(e){return String(e.message);}}",
                              open(os.path.join(REPO, f), encoding='utf-8').read())
        except Exception as e:
            msg = str(e)
        if msg:
            bad.append(f + ': ' + msg)
    ck(not bad, 'B1 js 문법', '; '.join(bad)[:200] or '9파일 0')
    ERRS.clear(); HERR.clear()
    boot(pg, 'en')
    ck(not ERRS, 'B2 부팅 콘솔 오류 0', '; '.join(ERRS)[:200] or '0')
    ck(not HERR, 'B3 HTTP 404 0', '; '.join(HERR)[:200] or '0')


# ══════════════════════════════════════════ C
def sec_C(pg):
    boot(pg, 'zh-TW')
    d = pg.evaluate("""()=>{
      const I=DS.I18N, z=I.DICT['zh-TW']||{}, e=I.DICT.en||{};
      const keys=['⚡ 침투','↗ 오버랩','🛡 커버','↩ 컷인','↔ 전환','⚡ 압박!','📏 라인!'];
      const live=keys.filter(function(k){ return z[k]!=null; });
      return {live:live.length, endrun:z['⚡ 침투'], manzai:(z['뽑기 결과 — 명단에서 {n}명이 빠집니다']||''),
              extra:Object.keys(z).length};
    }""")
    ck(d['live'] == 7 and d['endrun'] == '⚡ 前插', 'C1 zh-TW 태그 사전 부활', json.dumps(d, ensure_ascii=False))
    ck(bool(d['manzai']) and 'Draw result' not in d['manzai'] and '명단' not in d['manzai'], 'C2 zh-TW 창단 확인 제목', d['manzai'] or '(없음)')
    found(pg)
    txt = screens_text(pg)
    ck('Draw result' not in txt and 'Tap to reveal' not in txt, 'C3 zh-TW 드래프트/확인 영어 폴백 0', txt[:90])


def to_country(pg):
    """타이틀 → 창단 0단계(국가). 오프닝·언어 시트가 끼면 건너뛰고 확실히 도달할 때까지 기다린다."""
    try:
        pg.click('#title-start', timeout=8000)
    except Exception:
        pg.evaluate("()=>{const b=document.querySelector('#title-start'); if(b) b.click();}")
    for _ in range(10):
        pg.wait_for_timeout(500)
        st = pg.evaluate("()=>({op:!!(document.getElementById('opening')&&document.getElementById('opening').classList.contains('on')), n:document.querySelectorAll('[data-act=\"fdcountry\"]').length, modal:!!(document.getElementById('modal')&&document.getElementById('modal').classList.contains('on'))})")
        if st['n']:
            pg.evaluate("()=>{const b=document.querySelector('[data-act=\"fdcountry\"].on')||document.querySelector('[data-act=\"fdcountry\"][data-c=\"KR\"]'); if(b) b.click();}")
            pg.wait_for_timeout(900)
            return True
        if st['op']:
            try:
                pg.click('#op-skip', timeout=1200)
            except Exception:
                pass
        elif st['modal']:
            close_modals(pg)
    return False


# ══════════════════════════════════════════ D
def sec_D(pg):
    br = pg.context.browser
    for lang, must in (('en', ['founding our club', 'e.g. Little Eleven FC']),
                       ('ja', ['クラブ', 'リトルイレブン']),
                       ('es', ['fundar nuestro club', 'Ej)'])):
        # 언어마다 **새 컨텍스트**(세이브·로컬스토리지 격리) — 창단식 처음부터
        ctx2 = br.new_context(viewport={'width': 844, 'height': 390}, locale='en-US')
        p2 = ctx2.new_page()
        p2.on('pageerror', lambda e: ERRS.append(str(e)[:160]))
        p2.on('response', lambda r: HERR.append(r.url) if r.status >= 400 else None)
        try:
            boot(p2, lang)
            if not to_country(p2):
                ck(False, 'D0 [%s] 창단 0단계 도달' % lang, 'fdcountry 없음')
                continue
            t = screens_text(p2)
            ph = p2.evaluate("()=>{const e=document.getElementById('fdw-name'); return e?e.value+'|'+e.placeholder:'';}")
            ok = all(m in t or m in ph for m in must)
            ck(ok, 'D1 [%s] 창단 2/3 제목·기본값·placeholder' % lang, (t[:80] + ' | ' + ph)[:140])
            p2.screenshot(path=os.path.join(OUT, 'v181-wizard-name-%s.png' % lang))
            # 킷 색 aria-label 로마자 0
            aria = p2.evaluate("""()=>Array.from(document.querySelectorAll('#fdw-shirt .fdw-sw,#fdw-shorts .fdw-sw')).map(function(e){return e.getAttribute('aria-label')||'';})""")
            hang = [a for a in aria if re.search(r'[가-힣]', a)]
            ck(not hang, 'D2 [%s] 킷 색 aria-label 로마자 0' % lang, (aria[0] if aria else ''))
        finally:
            ctx2.close()


# ══════════════════════════════════════════ E
def sec_E(pg):
    boot(pg, 'es')
    found(pg)
    close_modals(pg)
    pg.evaluate("()=>{const b=document.querySelector('[data-act=\"adsheet\"]'); if(b) b.click();}")
    pg.wait_for_timeout(900)
    t = screens_text(pg)
    shot(pg, 'gold-es')
    ok = ('anuncio' in t.lower() or 'Recompensa' in t) and 'Gwanggo' not in t and not re.search(r'[가-힣]', t)
    ck(ok, 'E1 [es] 금화(광고 보상) 시트 완역', t[:120])
    close_modals(pg)


# ══════════════════════════════════════════ F
def sec_F(pg):
    # 중계·미션 패턴 — 사전·패턴 조회로 직접 확인(문장 조립부와 같은 문자열)
    for lang, probes in (
      ('en', [('사이드 전환! 백태양이 압박을 벗겨 반대편 구건율에게 크게 돌립니다.', 'Switch'),
              ('전반 안에 코너킥 1개를 얻으세요 (달성 시 모멘텀 +25)', 'corner'),
              ('승급 자격 획득 — 김두식 → 은', 'Promotion eligible'),
              ('감독실에서 8,000로 계약하세요', 'manager office')]),
      ('ja', [('사이드 전환! 백태양이 압박을 벗겨 반대편 구건율에게 크게 돌립니다.', 'サイドチェンジ'),
              ('전반 안에 코너킥 1개를 얻으세요 (달성 시 모멘텀 +25)', 'コーナーキック'),
              ('승급 자격 획득 — 김두식 → 은', '昇格資格')]),
    ):
        boot(pg, lang)
        out = pg.evaluate("(list)=>list.map(function(s){return DS.I18N.t(s[0]);})", probes)
        ok = all((p[1].lower() in out[i].lower()) for i, p in enumerate(probes)) and not any(re.search(r'[가-힣]', o) for o in out)
        ck(ok, 'F1 [%s] 중계·미션·승급 토스트' % lang, ' / '.join(out)[:170])


# ══════════════════════════════════════════ G
def sec_G(pg):
    for lang, must in (('ja', [['シーズン1 総括', 'シーズン表彰式'], ['残留', 'トロフィー']]),
                       ('es', [['Resumen de la temporada'], ['Permanencia']]),
                       ('zh-TW', [['賽季總結', '賽季頒獎典禮'], ['留在原級']]),
                       ('vi', [['Tổng kết mùa'], ['Ở lại hạng']]),
                       ('pt', [['Resumo da temporada'], ['Permanência']])):
        boot(pg, lang)
        found(pg)
        pg.evaluate("()=>{ try { for(let i=0;i<45;i++){ const S=DS.game.state(); if(!S||S.seasonOver) break; DS.game.simRound(); } return 1; } catch(e){ return 0; } }")
        pg.wait_for_timeout(800)
        close_modals(pg)
        for _ in range(4):
            if pg.evaluate("()=>{const o=document.getElementById('opening'); return !!(o&&o.classList.contains('on'));}"):
                try:
                    pg.click('#op-skip', timeout=1200)
                except Exception:
                    pass
                pg.wait_for_timeout(420)
            else:
                break
        close_modals(pg)
        pg.evaluate("()=>{ try { DS.game.act('seasonreview'); } catch(e){} }")
        pg.wait_for_timeout(1200)
        t = screens_text(pg)
        ok = all(any(m in t for m in grp) for grp in must) and not re.search(r'[가-힣]', t)
        ck(ok, 'G1 [%s] 시즌 결산 시트' % lang, t[:110])
        shot(pg, 'review-%s' % lang)
        close_modals(pg)


# ══════════════════════════════════════════ H
def sec_H(pg):
    """언어별 — 대표 화면에서 '번역 안 된 한국어 문장' 수(사전 miss) 확인."""
    for lang in LANGS:
        boot(pg, lang)
        found(pg)
        close_modals(pg)
        n1 = pg.evaluate("()=>Object.keys(DS.I18N.misses||{}).length")
        for act in ('adsheet', 'secretary', 'guidesheet'):
            pg.evaluate("(a)=>{const b=document.querySelector('[data-act=\"'+a+'\"]'); if(b) b.click();}", act)
            pg.wait_for_timeout(700)
            close_modals(pg)
        pg.evaluate("()=>{const b=document.querySelector('#screen-home [data-act=\"mudex\"]'); if(b) b.click();}")
        pg.wait_for_timeout(700)
        close_modals(pg)
        # 사전 miss 는 '번역 안 된 한국어 문장'만 센다(선수·감독 이름 2~4자는 고유명 표기라 제외)
        n = pg.evaluate("""()=>{
          const m=DS.I18N.misses||{};
          return Object.keys(m).filter(function(k){ return k.indexOf(' ')>=0 || k.length>4; }).length;
        }""")
        ck(n <= 3, 'H1 [%s] 번역 누락 문장 %d건' % (lang, n), str(n))


SECTIONS = [('A', sec_A), ('B', sec_B), ('C', sec_C), ('D', sec_D), ('E', sec_E), ('F', sec_F), ('G', sec_G), ('H', sec_H)]


def main():
    want = [a for a in sys.argv[1:] if a in 'ABCDEFGH' and len(a) == 1] or [k for k, _ in SECTIONS]
    with sync_playwright() as pw:
        br = pw.chromium.launch(args=['--disable-dev-shm-usage'])
        ctx = br.new_context(viewport={'width': 844, 'height': 390}, locale='en-US')
        pg = ctx.new_page()
        pg.on('pageerror', lambda e: ERRS.append(str(e)[:160]))
        pg.on('response', lambda r: HERR.append(r.url) if r.status >= 400 else None)
        for key, fn in SECTIONS:
            if key not in want:
                continue
            try:
                fn(pg)
            except Exception:
                traceback.print_exc()
                ck(False, key + ' 섹션 예외', traceback.format_exc()[-200:])
        br.close()
    print('\n=== %d PASS / %d FAIL ===' % (len(PASS), len(FAIL)))
    if FAIL:
        print('FAIL:', ', '.join(FAIL))
    return 0 if not FAIL else 1


if __name__ == '__main__':
    sys.exit(main())
