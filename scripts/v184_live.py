#!/usr/bin/env python3
"""v184 라이브 확인 — 실제 GitHub Pages(hojin8811-dev.github.io/Dot-soccer, ?v=184&b=215)에서
844×390 실클릭: 버전·창단 확인 버튼(en) · 실경기 배너/말풍선(en) · 잠긴 전술 카드 설명(en·es).
  python3 scripts/v184_live.py
"""
import os, re, json, sys
os.environ.setdefault('LD_LIBRARY_PATH', '/workspace/.libs/root/usr/lib/x86_64-linux-gnu:/workspace/.libs/root/lib/x86_64-linux-gnu')
from playwright.sync_api import sync_playwright

BASE = 'https://hojin8811-dev.github.io/Dot-soccer/'
Q = '?v=184&b=215'
OUT = '/workspace/downloads/v184'
os.makedirs(OUT, exist_ok=True)
PASS, FAIL = [], []
ERRS, HERR = [], []


def ck(ok, name, detail=''):
    (PASS if ok else FAIL).append(name)
    print(('PASS ' if ok else 'FAIL ') + name + (' — ' + str(detail) if detail else ''), flush=True)


def shot(pg, n):
    try:
        pg.screenshot(path=os.path.join(OUT, 'v184-live-%s.png' % n))
    except Exception:
        pass


def boot(pg, lang):
    pg.goto(BASE + 'index.html' + Q + '&lang=' + lang, wait_until='load', timeout=45000)
    pg.wait_for_timeout(600)
    try:
        pg.evaluate("()=>{try{localStorage.clear();}catch(e){}}")
    except Exception:
        pass
    pg.goto(BASE + 'index.html' + Q + '&lang=' + lang, wait_until='load', timeout=45000)
    pg.wait_for_timeout(2200)


def close_modals(pg):
    for _ in range(8):
        st = pg.evaluate("""() => {
          const e=document.getElementById('modal');
          if(!(e&&e.classList.contains('on'))) return '';
          const c=e.querySelector('[data-act="closemodal"],.sheet-x,.x');
          if(c){c.click(); return 'x';} return 'none';}""")
        if not st:
            return
        pg.wait_for_timeout(320)


def skip_opening(pg):
    for _ in range(6):
        if pg.evaluate("()=>!!document.querySelector('#op-skip')"):
            pg.evaluate("()=>{const b=document.querySelector('#op-skip'); if(b) b.click();}")
            pg.wait_for_timeout(450)
        else:
            return


def found_confirm(pg):
    try:
        pg.click('#title-start', timeout=9000)
    except Exception:
        pg.evaluate("()=>{const b=document.querySelector('#title-start'); if(b) b.click();}")
    for _ in range(16):
        pg.wait_for_timeout(450)
        st = pg.evaluate("()=>({op:!!(document.getElementById('opening')&&document.getElementById('opening').classList.contains('on')), n:document.querySelectorAll('[data-act=\"fdcountry\"]').length, modal:!!(document.getElementById('modal')&&document.getElementById('modal').classList.contains('on'))})")
        if st['n']:
            break
        if st['op']:
            skip_opening(pg)
        elif st['modal']:
            close_modals(pg)
    pg.evaluate("()=>{const b=document.querySelector('[data-act=\"fdcountry\"].on')||document.querySelector('[data-act=\"fdcountry\"][data-c=\"KR\"]'); if(b) b.click();}")
    pg.wait_for_timeout(1000)
    skip_opening(pg)
    for _ in range(10):
        if pg.evaluate("()=>!!document.querySelector('[data-act=\"fddone\"]')"):
            break
        close_modals(pg)
        pg.wait_for_timeout(420)
    pg.evaluate("()=>{const b=document.querySelector('[data-act=\"fddone\"]'); if(b) b.click();}")
    pg.wait_for_timeout(800)
    skip_opening(pg)
    for _ in range(10):
        if pg.evaluate("()=>!!document.querySelector('[data-act=\"fdmgrlater\"]')"):
            break
        pg.wait_for_timeout(420)
    pg.evaluate("()=>{const b=document.querySelector('[data-act=\"fdmgrlater\"]'); if(b) b.click();}")
    pg.wait_for_timeout(1000)
    for _ in range(8):
        if not pg.evaluate("()=>document.querySelectorAll('[data-act=\"fddflip\"]:not(.on)').length"):
            break
        pg.evaluate("()=>{const b=document.querySelector('[data-act=\"fddflip\"]:not(.on)'); if(b) b.click();}")
        pg.wait_for_timeout(180)
    pg.evaluate("()=>{const b=document.querySelector('[data-act=\"fddraftdone\"]'); if(b) b.click();}")
    for _ in range(12):
        pg.wait_for_timeout(400)
        if pg.evaluate("()=>!!document.querySelector('[data-act=\"fddback\"]')"):
            break
    return pg.evaluate("""()=>{const say=(document.querySelector('#m-sec .st-say')||{}).innerText||'';
      const btns=Array.from(document.querySelectorAll('#m-sec .st-btns button')).map(function(b){return b.innerText.trim();});
      return {say: say.replace(/\\s+/g,' '), btns: btns};}""")


def found(pg):
    found_confirm(pg)
    pg.evaluate("()=>{const b=document.querySelector('[data-act=\"fddcommit\"]'); if(b) b.click();}")
    pg.wait_for_timeout(1600)
    quiet = 0
    for _ in range(14):
        pg.wait_for_timeout(420)
        skip_opening(pg)
        close_modals(pg)
        on = pg.evaluate("()=>!!(document.getElementById('modal')&&document.getElementById('modal').classList.contains('on'))")
        quiet = quiet + 1 if not on else 0
        if quiet >= 3:
            break


TUTSKIP = """()=>{const b=document.querySelector('[data-act="tutskip"]'); if(b){b.click(); return 1;} return 0;}"""


def main():
    with sync_playwright() as pw:
        br = pw.chromium.launch(args=['--disable-dev-shm-usage'])
        ctx = br.new_context(viewport={'width': 844, 'height': 390}, locale='en-US')
        pg = ctx.new_page()
        pg.on('pageerror', lambda e: ERRS.append(str(e)[:160]))
        pg.on('response', lambda r: HERR.append(r.url) if r.status >= 400 else None)

        # ① 버전 · 창단 확인 버튼(en)
        boot(pg, 'en')
        ver = pg.evaluate("()=>({v: DS.VER})")
        ck(ver['v']['label'] == 'v184' and ver['v']['b'] == '215', '라이브 DS.VER v184', json.dumps(ver, ensure_ascii=False))
        d = found_confirm(pg)
        m = re.search(r'\[([^\]]+)\]', d['say'])
        ref = m.group(1).strip() if m else ''
        shot(pg, 'founding-confirm-en')
        ck(bool(ref) and ref in d['btns'], '라이브 영어 창단 확인 — 본문 [버튼] = 실제 버튼', '%r / %s' % (ref, d['btns']))

        # ② 실경기(en) — 상황 배너 · 말풍선
        found(pg)
        pg.evaluate("()=>{const b=document.querySelector('[data-act=\"kickoff\"]'); if(b) b.click();}")
        pg.wait_for_timeout(1600)
        for _ in range(8):
            pg.wait_for_timeout(400)
            pg.evaluate(TUTSKIP)
            close_modals(pg)
        pg.evaluate("()=>{const b=document.querySelector('#m-speeds [data-v=\"2\"]'); if(b) b.click();}")
        sits, banns = [], []
        for i in range(30):
            pg.wait_for_timeout(600)
            pg.evaluate(TUTSKIP)
            s = pg.evaluate("()=>{const e=document.getElementById('m-sit'); return (e&&e.classList.contains('on'))? e.innerText.replace(/\\s+/g,' ').trim():'';}")
            b = pg.evaluate("()=>{const e=document.getElementById('m-banner'); return (e&&e.classList.contains('on'))? e.innerText.replace(/\\s+/g,' ').trim():'';}")
            if s or b:
                for _r in range(4):
                    pg.wait_for_timeout(240)
                    if not (re.search('[가-힣]', s or '') or re.search('[가-힣]', b or '')):
                        break
                    s = pg.evaluate("()=>{const e=document.getElementById('m-sit'); return (e&&e.classList.contains('on'))? e.innerText.replace(/\\s+/g,' ').trim():'';}")
                    b = pg.evaluate("()=>{const e=document.getElementById('m-banner'); return (e&&e.classList.contains('on'))? e.innerText.replace(/\\s+/g,' ').trim():'';}")
            if s:
                sits.append(s)
            if b:
                banns.append(b)
        shot(pg, 'match-en')
        bl = pg.evaluate("()=>DS.Match.bubbleLog().map(function(x){return x.text;})")
        sit_u = sorted(set(sits))
        ban_u = sorted(set(banns))
        json.dump({'sit': sit_u, 'banner': ban_u, 'bubbles': bl}, open(os.path.join(OUT, 'live-check-en.json'), 'w'), ensure_ascii=False, indent=1)
        hang = [x for x in sit_u + ban_u + bl if re.search('[가-힣]', x)]
        ck(len(sit_u) >= 3 and not hang, '라이브 영어 배너·말풍선 한글 0',
           '배너 %d종 · 말풍선 %d종 · %s' % (len(sit_u), len(bl), ' | '.join(sit_u[:3])[:200]))
        bad_rom = [x for x in sit_u if re.search(r'\b(Riteul|Koneokik|Deukjeom|Siljeom|Peurikik|Seuroin)\b', x)]
        ck(not bad_rom, '라이브 영어 배너 로마자 음차 0', ' | '.join(sit_u[:4])[:220])

        # ③ 잠긴 전술 카드 설명(en·es)
        for lg in ('en', 'es'):
            boot(pg, lg)
            found(pg)
            pg.evaluate("()=>{const b=document.querySelector('[data-act=\"deck\"]'); if(b) b.click();}")
            pg.wait_for_timeout(1000)
            dk = pg.evaluate("""()=>{const rows=Array.from(document.querySelectorAll('#modal .deckrow.lock'));
              return {n: rows.length, sample: rows.length? ((rows[0].querySelector('.dtxt span')||{}).innerText||'').replace(/\\s+/g,' ').trim():'',
                      badge: rows.length? ((rows[0].querySelector('.locktag')||{}).innerText||'').trim():'',
                      unlock: rows.length? ((rows[0].querySelector('.dunlock')||{}).innerText||'').replace(/\\s+/g,' ').trim():''};}""")
            shot(pg, 'deck-' + lg)
            ok = dk['n'] >= 10 and len(dk['sample']) > 10 and '/' not in dk['sample'][:1] and not re.search('[가-힣]', dk['sample']) and dk['badge'] and dk['unlock']
            ck(ok, '라이브 잠긴 전술 카드 설명 노출 [%s]' % lg,
               '잠금 %d행 · %s | 배지 %s | %s' % (dk['n'], dk['sample'][:70], dk['badge'], dk['unlock']))

        print('\n콘솔 오류 %d · 404 %d' % (len(ERRS), len(HERR)), flush=True)
        ck(not ERRS, '라이브 콘솔 오류 0', '; '.join(ERRS[:3])[:200] or '0')
        ck(not HERR, '라이브 404 0', '; '.join(HERR[:3])[:200] or '0')
        br.close()
    print('\n=== %d PASS / %d FAIL ===' % (len(PASS), len(FAIL)))
    if FAIL:
        print('FAIL:', ', '.join(FAIL))
    return 0 if not FAIL else 1


if __name__ == '__main__':
    sys.exit(main())
