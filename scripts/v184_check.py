#!/usr/bin/env python3
"""v184 검증 — 방출 상한 ensureMarket · 다국어 4건 · 잠긴 전술 카드 설명 (844×390 실클릭 · 헤드리스 크로미움).

  python3 scripts/v184_check.py           # 전체
  python3 scripts/v184_check.py A D F     # 섹션 지정

A 버전·캐시·사전   B js 문법·부팅(콘솔 0·404 0)   C 타이틀·상단바 v184
D 창단 직후(이적시장 미오픈) 방출 상한 — 전원 상한 적용 · 실클릭 입금 일치 · 방출→영입 순차익 0
E 다국어 ① 창단 확인 버튼-본문 일치(7개 언어) ② 캔버스 말풍선 ③ 상황 배너(en·es 실경기)
F 잠긴 전술 카드 설명 노출(7개 언어 · 844×390 스크린샷)
G 로비 라벨 잘림(ko 기준선 0 · es·vi·pt 0)
H 실경기 90분 → 결과서(회귀)   Z 콘솔·404
"""
import os, re, sys, json, functools, http.server, socketserver, threading, traceback
os.environ.setdefault('LD_LIBRARY_PATH', '/workspace/.libs/root/usr/lib/x86_64-linux-gnu:/workspace/.libs/root/lib/x86_64-linux-gnu')
from playwright.sync_api import sync_playwright

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PORT = int(os.environ.get('DS_PORT', '9791'))
OUT = os.environ.get('OUT', '/workspace/downloads/v184')
Q = '?v=184&b=215'
LANGS6 = ['en', 'ja', 'zh-TW', 'vi', 'es', 'pt']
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


def shot(pg, name):
    try:
        pg.screenshot(path=os.path.join(OUT, 'v184-%s.png' % name))
    except Exception:
        pass


def boot(pg, lang='ko'):
    pg.goto(BASE + 'index.html' + Q + '&admin=1&lang=' + lang, wait_until='load')
    pg.wait_for_timeout(450)
    try:
        pg.evaluate("()=>{try{localStorage.clear();}catch(e){}}")
    except Exception:
        pass
    pg.goto(BASE + 'index.html' + Q + '&admin=1&lang=' + lang, wait_until='load')
    pg.wait_for_timeout(1700)


def close_modals(pg):
    for _ in range(8):
        st = pg.evaluate("""() => {
          const ids=['modal','m-iap','m-iap-sec'];
          const open=ids.filter(function(id){const e=document.getElementById(id); return !!(e&&e.classList.contains('on'));});
          if(!open.length) return '';
          const e=document.getElementById(open[open.length-1]);
          const c=e.querySelector('[data-act="closemodal"],[data-iap="close"],.sheet-x');
          if(c){c.click(); return 'x';} return 'none';}""")
        if not st:
            return
        pg.wait_for_timeout(260)


def skip_opening(pg):
    for _ in range(6):
        if pg.evaluate("()=>!!document.querySelector('#op-skip')"):
            pg.evaluate("()=>{const b=document.querySelector('#op-skip'); if(b) b.click();}")
            pg.wait_for_timeout(400)
        else:
            return


def skip_secpops(pg):
    for _ in range(6):
        st = pg.evaluate("()=>({skip: !!document.querySelector('[data-act=\"sectskip\"],[data-act=\"secskip\"]'), on: !!document.querySelector('#m-sec.on, .sec-scrim')})")
        if st['skip']:
            pg.evaluate("()=>{const b=document.querySelector('[data-act=\"sectskip\"],[data-act=\"secskip\"]'); if(b) b.click();}")
            pg.wait_for_timeout(480)
        elif st['on']:
            pg.evaluate("()=>{const b=document.querySelector('#m-sec [data-act=\"secclose\"],#m-sec .sec-x'); if(b) b.click();}")
            pg.wait_for_timeout(380)
        else:
            return


def found_confirm(pg):
    """창단을 3/3 확인 화면(카드 다시 보기 / 이대로 시작하기)까지 진행하고 그 화면을 읽는다."""
    try:
        pg.click('#title-start', timeout=8000)
    except Exception:
        pg.evaluate("()=>{const b=document.querySelector('#title-start'); if(b) b.click();}")
    for _ in range(14):
        pg.wait_for_timeout(400)
        st = pg.evaluate("()=>({op:!!(document.getElementById('opening')&&document.getElementById('opening').classList.contains('on')), n:document.querySelectorAll('[data-act=\"fdcountry\"]').length, modal:!!(document.getElementById('modal')&&document.getElementById('modal').classList.contains('on'))})")
        if st['n']:
            break
        if st['op']:
            skip_opening(pg)
        elif st['modal']:
            close_modals(pg)
    pg.evaluate("()=>{const b=document.querySelector('[data-act=\"fdcountry\"].on')||document.querySelector('[data-act=\"fdcountry\"][data-c=\"KR\"]'); if(b) b.click();}")
    pg.wait_for_timeout(900)
    skip_opening(pg)
    for _ in range(10):
        if pg.evaluate("()=>!!document.querySelector('[data-act=\"fddone\"]')"):
            break
        skip_opening(pg)
        close_modals(pg)
        pg.wait_for_timeout(400)
    pg.evaluate("()=>{const b=document.querySelector('[data-act=\"fddone\"]'); if(b) b.click();}")
    pg.wait_for_timeout(700)
    skip_opening(pg)
    for _ in range(10):
        if pg.evaluate("()=>!!document.querySelector('[data-act=\"fdmgrlater\"]')"):
            break
        pg.wait_for_timeout(400)
    pg.evaluate("()=>{const b=document.querySelector('[data-act=\"fdmgrlater\"]'); if(b) b.click();}")
    pg.wait_for_timeout(900)
    for _ in range(7):
        if not pg.evaluate("()=>document.querySelectorAll('[data-act=\"fddflip\"]:not(.on)').length"):
            break
        pg.evaluate("()=>{const b=document.querySelector('[data-act=\"fddflip\"]:not(.on)'); if(b) b.click();}")
        pg.wait_for_timeout(150)
    pg.evaluate("()=>{const b=document.querySelector('[data-act=\"fddraftdone\"]'); if(b) b.click();}")
    for _ in range(10):
        pg.wait_for_timeout(350)
        if pg.evaluate("()=>!!document.querySelector('[data-act=\"fddback\"]')"):
            break
    return pg.evaluate("""()=>{
      const body=document.querySelector('#m-sec .st-say, #m-sec [data-act="fddback"]');
      const say=(document.querySelector('#m-sec .st-say')||{}).innerText||'';
      const btns=Array.from(document.querySelectorAll('#m-sec .st-btns button')).map(function(b){return b.innerText.trim();});
      return { say: say.replace(/\\s+/g,' '), btns: btns };
    }""")


def found(pg):
    found_confirm(pg)
    pg.evaluate("()=>{const b=document.querySelector('[data-act=\"fddcommit\"]'); if(b) b.click();}")
    pg.wait_for_timeout(1400)
    close_modals(pg)
    skip_opening(pg)
    close_modals(pg)
    skip_secpops(pg)
    close_modals(pg)


def settle_lobby(pg):
    """창단 직후 로비에 늦게 뜨는 시트(오픈 금카드 선물·비서 브리핑)까지 닫고 조용해질 때까지 기다린다."""
    quiet = 0
    for _ in range(14):
        pg.wait_for_timeout(380)
        skip_opening(pg)
        skip_secpops(pg)
        close_modals(pg)
        on = pg.evaluate("()=>!!(document.getElementById('modal')&&document.getElementById('modal').classList.contains('on'))")
        quiet = quiet + 1 if not on else 0
        if quiet >= 3 and pg.evaluate("()=>!!document.querySelector('[data-act=\"kickoff\"],[data-act=\"tab\"]')"):
            break


TUTSKIP = """()=>{const b=document.querySelector('[data-act="tutskip"]'); if(b){b.click(); return 1;} return 0;}"""


def kickoff(pg):
    close_modals(pg)
    skip_secpops(pg)
    skip_opening(pg)
    for _ in range(6):
        if pg.evaluate("()=>!!document.querySelector('[data-act=\"kickoff\"]')"):
            break
        pg.wait_for_timeout(400)
    pg.evaluate("()=>{const b=document.querySelector('[data-act=\"kickoff\"]'); if(b) b.click();}")
    pg.wait_for_timeout(1400)
    for _ in range(8):
        pg.wait_for_timeout(350)
        pg.evaluate(TUTSKIP)
        close_modals(pg)


# ══════════════════════════════════════════ A
def sec_A(pg):
    html = open(os.path.join(REPO, 'index.html'), encoding='utf-8').read()
    sw = open(os.path.join(REPO, 'sw.js'), encoding='utf-8').read()
    man = open(os.path.join(REPO, 'manifest.webmanifest'), encoding='utf-8').read()
    n_new = len(re.findall(r'v=184&b=215', html))
    n_old = len(re.findall(r'v=18[0-3]&b=21[1-4]', html))
    ck(n_new >= 300 and n_old == 0, 'A1 버전 쿼리', '?v=184&b=215 %d곳 · 옛 쿼리 %d' % (n_new, n_old))
    ck('dot-soccer-v184-20261215-1' in sw, 'A2 sw CACHE', 'dot-soccer-v184-20261215-1')
    ck('css/v184.css' in html and 'css/v184.css' in sw, 'A3 v184 css(index+sw)', 'css/v184.css')
    ck('js/i18n/v184-tags.js' in html and 'js/i18n/v184-tags.js' in sw, 'A4 v184 사전(index+sw)', 'js/i18n/v184-tags.js')
    ck('v=184&b=215' in man, 'A5 manifest start_url', 'index.html?v=184&b=215')
    boot(pg, 'ko')
    d = pg.evaluate("()=>({ver: DS.VER, lang: DS.I18N.lang})")
    ck(d['ver']['label'] == 'v184' and d['ver']['b'] == '215', 'A6 DS.VER', json.dumps(d['ver'], ensure_ascii=False))


# ══════════════════════════════════════════ B
def sec_B(pg):
    bad = []
    files = ['js/game.js', 'js/match.js', 'js/i18n/v184-tags.js']
    for f in files:
        msg = pg.evaluate("(src)=>{try{new Function(src); return '';}catch(e){return String(e.message);}}",
                          open(os.path.join(REPO, f), encoding='utf-8').read())
        if msg:
            bad.append(f + ': ' + msg)
    ck(not bad, 'B1 js 문법', '; '.join(bad)[:200] or '3파일 0')
    ERRS.clear(); HERR.clear()
    boot(pg, 'en')
    ck(not ERRS, 'B2 부팅 콘솔 오류 0', '; '.join(ERRS)[:200] or '0')
    ck(not HERR, 'B3 HTTP 404 0', '; '.join(HERR)[:200] or '0')


# ══════════════════════════════════════════ C
def sec_C(pg):
    boot(pg, 'ko')
    pg.wait_for_timeout(500)
    t = pg.evaluate("()=>({t: (document.getElementById('ds-ver')||{}).textContent})")
    shot(pg, 'C1-title')
    ck(t['t'] == 'v184', 'C1 타이틀 버전 표기 v184', json.dumps(t, ensure_ascii=False))
    found(pg)
    pg.wait_for_timeout(500)
    d = pg.evaluate("()=>({t: (document.querySelector('.tb-ver')||{}).textContent})")
    shot(pg, 'C2-lobby')
    ck(d['t'] == 'v184', 'C2 로비 상단바 버전 표기', json.dumps(d, ensure_ascii=False))


# ══════════════════════════════════════════ D — 창단 직후 방출 상한
ECON = """()=>{
  const S = DS.game.state();
  const t = S.transfer || {};
  const before = (t.listings||[]).length;
  const rows = (S.squad||[]).map(function(p){
    const f = DS.game.v177.feesOf(p);
    return { id:p.id, name:p.name, ovr: DS.ratingOf(p), mv:f.mv, release:f.release,
             free: DS.game.v182.freeCap(p), bought:f.bought };
  });
  const ls = ((S.transfer||{}).listings||[]).map(function(L){
    const q = L.player;
    return { ovr: q? DS.ratingOf(q) : 0, price: DS.game.v182.buyPrice(L), name: q?q.name:'' };
  });
  return { money:S.money, round:S.round, season:S.season, window:(S.transfer||{}).window||null,
           listingsBeforeMeasure: before, listings: ls.length, ls: ls, rows: rows };
}"""


def sec_D(pg):
    boot(pg, 'ko')
    found(pg)
    settle_lobby(pg)
    d = pg.evaluate(ECON)
    rows = d['rows']
    free = [r for r in rows if not r['bought']]
    capped = [r for r in free if r['free']]
    print('  창단 직후: listingsBeforeMeasure=%s · window=%s · 무료획득 %d명 · 상한 적용 %d명'
          % (d['listingsBeforeMeasure'], d['window'], len(free), len(capped)), flush=True)
    ck(d['listingsBeforeMeasure'] == 0 and len(free) == 18, 'D1 창단 직후 = 이적시장 미오픈 상태',
       'listings %s · 선수단 %d명' % (d['listingsBeforeMeasure'], len(rows)))
    ck(len(capped) == len(free), 'D2 [수정] 창단 직후 첫 방출부터 상한 적용(ensureMarket)',
       '상한 적용 %d/%d명 · 예: %s' % (len(capped), len(free), json.dumps(capped[:2], ensure_ascii=False)[:200]))
    # 상한 = 지금 시장 최저 영입가(같은 전력 이상)
    def cheapest_for(ovr):
        fits = [L for L in d['ls'] if L['ovr'] >= ovr]
        return min([L['price'] for L in fits]) if fits else 0
    bad = []
    for r in free[:12]:
        ch = cheapest_for(r['ovr'])
        if ch and (r['release'] > ch):
            bad.append({'name': r['name'], 'release': r['release'], 'cheapest': ch})
    ck(not bad, 'D3 방출가 ≤ 같은 전력 최저 영입가', '위반 %d명 %s' % (len(bad), json.dumps(bad[:3], ensure_ascii=False)))
    # 실클릭: 가장 약한 선수 방출 → 화면 금액 = 실입금, 그 뒤 영입 순차익 0
    target = pg.evaluate("""()=>{
      const S=DS.game.state();
      const rows=(S.squad||[]).map(function(p){var f=DS.game.v177.feesOf(p); return {id:p.id,name:p.name,ovr:DS.ratingOf(p),release:f.release,free:DS.game.v182.freeCap(p),bought:f.bought};});
      rows.sort(function(a,b){return a.ovr-b.ovr;});
      return rows[0];
    }""")
    for _try in range(3):
        pg.evaluate("()=>{const b=document.querySelector('[data-act=\"releaselist\"]'); if(b) b.click();}")
        pg.wait_for_timeout(850)
        if pg.evaluate("()=>document.querySelectorAll('.sf-row').length"):
            break
        pg.evaluate("()=>{const t=document.querySelector('[data-act=\"lobbygo\"][data-tab=\"squad\"]'); if(t) t.click();}")
        pg.wait_for_timeout(800)
        close_modals(pg)
    shot(pg, 'D4-release-list')
    before = pg.evaluate("()=>DS.game.state().money")
    rowtxt = pg.evaluate("(id)=>{const b=document.querySelector('.sf-row [data-act=\\'releaseask\\'][data-id=\\''+id+'\\']'); return b? b.parentNode.innerText.replace(/\\s+/g,' '):'';}", target['id'])
    pg.evaluate("(id)=>{const b=document.querySelector('.sf-row [data-act=\\'releaseask\\'][data-id=\\''+id+'\\']'); if(b) b.click();}", target['id'])
    pg.wait_for_timeout(800)
    shot(pg, 'D5-release-ask')
    ask = pg.evaluate("()=>{const m=document.getElementById('modal'); return m? m.innerText.replace(/\\s+/g,' ').slice(0,300):'';}")
    ck(format(target['release'], ',') in rowtxt or str(target['release']) in rowtxt,
       'D4 화면 방출가 = 계산값', 'release=%d · row=%s' % (target['release'], rowtxt[:100]))
    ck('시장 최저 영입가' in ask, 'D5 방출 확인창 상한 안내', ask[:150])
    pg.evaluate("()=>{const b=document.querySelector('[data-act=\"releaseok\"]'); if(b) b.click();}")
    pg.wait_for_timeout(1000)
    after = pg.evaluate("()=>DS.game.state().money")
    shot(pg, 'D6-after-release')
    ck(after - before == target['release'], 'D6 실입금 = 화면 금액', '%s → %s (+%s)' % (before, after, after - before))
    # 영입 시장에서 같은 전력 최저가 → 순차익
    pg.evaluate("()=>{DS.game.v182.mk();}")
    pg.wait_for_timeout(400)
    ch = pg.evaluate("""(ovr)=>{
      const S=DS.game.state();
      const ls=(S.transfer.listings||[]).map(function(L){return {ovr: L.player? DS.ratingOf(L.player):0, price: DS.game.v182.buyPrice(L), name:L.player?L.player.name:''};});
      const fits=ls.filter(function(L){return L.ovr>=ovr;});
      return {n:ls.length, cheapest: fits.length? Math.min.apply(null,fits.map(function(L){return L.price;})) : 0};
    }""", target['ovr'])
    arb = target['release'] - ch['cheapest'] if ch['cheapest'] else 0
    ck(ch['cheapest'] > 0 and arb <= 0, 'D7 방출→영입 순차익 ≤ 0 (구멍 차단)',
       '방출 %d − 최저 영입 %d = %d · 매물 %d' % (target['release'], ch['cheapest'], arb, ch['n']))
    pg.evaluate("()=>{const t=document.querySelector('[data-act=\"lobbygo\"][data-tab=\"shop\"]'); if(t) t.click();}")
    pg.wait_for_timeout(900)
    shot(pg, 'D8-market')


# ══════════════════════════════════════════ E — 다국어
def sec_E(pg):
    # ① 창단 확인 버튼 ↔ 본문 안내 일치 (7개 언어)
    res = {}
    for lg in (os.environ.get('E_LANGS') or ','.join(['ko'] + LANGS6)).split(','):
        boot(pg, lg)
        d = found_confirm(pg)
        m = re.search(r'\[([^\]]+)\]', d['say'])
        body_ref = m.group(1).strip() if m else ''
        btn = [b for b in d['btns'] if b and b not in (d['btns'][-1],)] or d['btns']
        match = any(body_ref and body_ref == b.strip() for b in d['btns'])
        res[lg] = {'ref': body_ref, 'btns': d['btns'], 'ok': match}
        print('   [%s] ref=%r btns=%s ok=%s' % (lg, body_ref, d['btns'], match), flush=True)
        if lg == 'en':
            shot(pg, 'E1-founding-confirm-en')
        elif lg == 'ko':
            shot(pg, 'E1-founding-confirm-ko')
    bad = [k for k, v in res.items() if not v['ok']]
    ck(not bad, 'E1 창단 확인 — 본문 [버튼] 안내 = 실제 버튼 (7개 언어)',
       json.dumps(res, ensure_ascii=False)[:420])



# ══════════════════════════════════════════ F — 잠긴 전술 카드
DECK = """()=>{
  const rows = Array.from(document.querySelectorAll('#modal .deckrow'));
  const locks = rows.filter(function(r){return r.classList.contains('lock');}).map(function(r){
    const b = r.querySelector('.dtxt b');
    return {
      name: (b? b.innerText : '').replace(/\\s+/g,' ').trim(),
      desc: ((r.querySelector('.dtxt span')||{}).innerText||'').replace(/\\s+/g,' ').trim(),
      tag: ((r.querySelector('.locktag')||{}).innerText||'').trim(),
      unlock: ((r.querySelector('.dunlock')||{}).innerText||'').replace(/\\s+/g,' ').trim(),
      h: Math.round(r.getBoundingClientRect().height)
    };
  });
  const unlocked = rows.filter(function(r){return !r.classList.contains('lock');}).map(function(r){
    return ((r.querySelector('.dtxt span')||{}).innerText||'').replace(/\\s+/g,' ').trim();
  });
  return { total: rows.length, locks: locks, unlocked: unlocked,
           title: (document.querySelector('#modal .sheet-head, #modal .sh-title, #modal h3')||{}).innerText||'' };
}"""


def sec_F(pg):
    allok = True
    table = {}
    for lg in (os.environ.get('F_LANGS') or ','.join(['ko'] + LANGS6)).split(','):
        boot(pg, lg)
        found(pg)
        settle_lobby(pg)
        close_modals(pg)
        ok_open = pg.evaluate("()=>{const b=document.querySelector('[data-act=\"deck\"]'); if(b){b.click(); return 1;} return 0;}")
        pg.wait_for_timeout(900)
        if not ok_open or not pg.evaluate("()=>!!document.querySelector('#modal .deckrow')"):
            # 로비 버튼이 없으면 스쿼드 탭의 [덱 편성]으로
            pg.evaluate("()=>{const t=document.querySelector('[data-act=\"lobbygo\"][data-tab=\"squad\"]'); if(t) t.click();}")
            pg.wait_for_timeout(800)
            pg.evaluate("()=>{const b=document.querySelector('[data-act=\"deck\"]'); if(b) b.click();}")
            pg.wait_for_timeout(900)
        d = pg.evaluate(DECK)
        shot(pg, 'F-deck-' + lg)
        locks = d['locks']
        placeholder = [r for r in locks if '해금하면' in r['desc'] or (lg != 'ko' and re.search('[가-힣]', r['desc']))]
        empty = [r for r in locks if len(r['desc']) < 8]
        nogadget = [r for r in locks if not r['tag']]
        same = len(locks) > 0 and all(r['desc'] in d['unlocked'] for r in locks if r['desc'])
        table[lg] = {'rows': d['total'], 'locked': len(locks), 'placeholder': len(placeholder), 'empty': len(empty),
                     'noBadge': len(nogadget), 'descSample': (locks[0]['desc'][:60] if locks else ''),
                     'nameSample': (locks[0]['name'][:40] if locks else '')}
        ok = d['total'] >= 20 and len(locks) >= 10 and not placeholder and not empty and not nogadget
        allok = allok and ok
        if not ok:
            print('   [%s] 상세 %s' % (lg, json.dumps({'locks': locks[:2], 'unlocked': d['unlocked'][:2]}, ensure_ascii=False)[:400]), flush=True)
    print('  카드 덱 7개 언어: ' + json.dumps(table, ensure_ascii=False)[:600], flush=True)
    ck(allok, 'F1 잠긴 카드도 설명(효과·지속) 노출 + 🔒 배지 + 해금 버튼 (7개 언어)',
       json.dumps({k: {'locks': v['locked'], 'desc': v['descSample'][:34]} for k, v in table.items()}, ensure_ascii=False)[:400])
    # 세로 화면도 함께(호진님 지시)
    pg.set_viewport_size({'width': 390, 'height': 844})
    pg.wait_for_timeout(1200)
    shot(pg, 'F-deck-portrait')
    pg.set_viewport_size({'width': 844, 'height': 390})
    pg.wait_for_timeout(600)


# ══════════════════════════════════════════ G — 로비 잘림
TRUNC = """()=>{
  const out=[]; const vw=window.innerWidth, vh=window.innerHeight;
  for (const el of document.querySelectorAll('#screen-home *')) {
    const cs=getComputedStyle(el);
    if (cs.display==='none'||cs.visibility==='hidden'||!el.offsetWidth) continue;
    const r=el.getBoundingClientRect();
    if (r.width<2||r.height<2) continue;
    const txt=(el.innerText||'').replace(/\\s+/g,' ').trim();
    if (!txt||txt.length<3||el.children.length>0) continue;
    const clipY=el.scrollHeight>el.clientHeight+2, clipX=el.scrollWidth>el.clientWidth+2;
    const outV=r.bottom>vh-1||r.right>vw-1||r.top<0||r.left<0;
    const hidden=cs.textOverflow==='ellipsis'||cs.overflow!=='visible';
    if (((clipY||clipX)&&hidden)||outV) out.push({t:txt.slice(0,50), cls:(el.className||'').toString().slice(0,30)});
  }
  return out;
}"""


def sec_G(pg):
    res = {}
    for lg in (os.environ.get('G_LANGS') or ','.join(['ko'] + LANGS6)).split(','):
        boot(pg, lg)
        found(pg)
        settle_lobby(pg)
        pg.wait_for_timeout(400)
        items = pg.evaluate(TRUNC)
        res[lg] = items
        if lg in ('ko', 'es', 'vi', 'pt'):
            shot(pg, 'G-lobby-' + lg)
    if 'ko' in res:
        ck(len(res['ko']) == 0, 'G1 한국어 로비 잘림 0(기준선)', json.dumps(res['ko'][:3], ensure_ascii=False)[:200])
    bad = {k: v for k, v in res.items() if k != 'ko' and v}
    ck(not bad, 'G2 [수정] 비한국어 로비·홈 라벨 잘림 0 (en·ja·zh-TW·vi·es·pt)',
       json.dumps({k: [x['t'] for x in v[:3]] for k, v in bad.items()}, ensure_ascii=False)[:400] or '전 언어 0')


# ══════════════════════════════════════════ H — 실경기 회귀
def sec_H(pg):
    boot(pg, 'ko')
    found(pg)
    kickoff(pg)
    pg.evaluate("()=>{const b=document.querySelector('#m-speeds [data-v=\"2\"]'); if(b) b.click();}")
    ended = False
    for i in range(330):
        pg.wait_for_timeout(400)
        pg.evaluate(TUTSKIP)
        if pg.evaluate("()=>!!document.querySelector('[data-act=\"advstart\"]')"):
            pg.evaluate("()=>{const b=document.querySelector('[data-act=\"advstart\"]'); if(b) b.click();}")
            pg.wait_for_timeout(600)
        if pg.evaluate("()=>!!document.querySelector('#modal.on[data-report=\"1\"]')"):
            ended = True
            break
    shot(pg, 'H1-result')
    ck(ended, 'H1 실경기 90분 → 결과서 도달', 'i=%d' % i)
    v = pg.evaluate("()=>{try{return DS.Match.v183();}catch(e){return null;}}") or {}
    ck((v.get('frames') or 0) > 500, 'H2 v183 경기 엔진 계측 살아 있음(회귀 없음)', 'frames %s' % v.get('frames'))




# ══════════════════════════════════════════ I — 실경기 배너·말풍선(다국어)
def sec_I(pg):
    # ②③ 실경기 en/es — 캔버스 말풍선 · 상황 배너
    for lg in ('en', 'es'):
        boot(pg, lg)
        found(pg)
        settle_lobby(pg)
        kickoff(pg)
        pg.evaluate("()=>{const b=document.querySelector('#m-speeds [data-v=\"2\"]'); if(b) b.click();}")
        sits, banns = [], []
        for i in range(46):
            pg.wait_for_timeout(600)
            pg.evaluate(TUTSKIP)
            s = pg.evaluate("()=>{const e=document.getElementById('m-sit'); return (e&&e.classList.contains('on'))? e.innerText.replace(/\\s+/g,' ').trim():'';}")
            b = pg.evaluate("()=>{const e=document.getElementById('m-banner'); return (e&&e.classList.contains('on'))? e.innerText.replace(/\\s+/g,' ').trim():'';}")
            if s or b:
                # 안정 표본 — 320ms 뒤에도 같은 문구면 그때의 값만 표본으로 쓴다.
                # (innerHTML 을 갈아 끼운 직후 ~ 번역이 붙기 전 한 프레임을 표본으로 잡던 경합 제거)
                pg.wait_for_timeout(320)
                s2 = pg.evaluate("()=>{const e=document.getElementById('m-sit'); return (e&&e.classList.contains('on'))? e.innerText.replace(/\\s+/g,' ').trim():'';}")
                b2 = pg.evaluate("()=>{const e=document.getElementById('m-banner'); return (e&&e.classList.contains('on'))? e.innerText.replace(/\\s+/g,' ').trim():'';}")
                if s2 != s:
                    s = s2
                if b2 != b:
                    b = b2
            if s:
                sits.append(s)
            if b:
                banns.append(b)
        if lg == 'en':
            shot(pg, 'E2-live-en')
        else:
            shot(pg, 'E2-live-es')
        bl = pg.evaluate("()=>DS.Match.bubbleLog().map(function(x){return x.text;})")
        sit_u = sorted(set(sits))
        ban_u = sorted(set(banns))
        json.dump({'sit': sit_u, 'banner': ban_u, 'bubbles': bl}, open(os.path.join(OUT, 'live-%s.json' % lg), 'w'), ensure_ascii=False, indent=1)
        hang_sit = [x for x in sit_u if re.search('[가-힣]', x)]
        hang_ban = [x for x in ban_u if re.search('[가-힣]', x)]
        hang_bub = [x for x in bl if re.search('[가-힣]', x)]
        rom = [x for x in sit_u if re.search(r'\b(Riteul|Koneokik|Deukjeom|Siljeom|Peurikik|Seuroin|Bang Eo|Sun Bang|Chyeonaegi)\b', x)]
        ck(len(sit_u) >= 4 and not hang_sit and not rom, 'E2 [%s] 상황 배너 — 한글·로마자 음차 0' % lg,
           '표본 %d종: %s' % (len(sit_u), ' | '.join(sit_u[:5])[:260]))
        ck(not hang_ban, 'E3 [%s] 상단 배너 한글 0' % lg, '표본 %d종: %s' % (len(ban_u), ' | '.join(ban_u[:4])[:200]))
        ck(len(bl) > 0 and not hang_bub, 'E4 [%s] 캔버스 말풍선 번역(한글 0)' % lg,
           '말풍선 %d종: %s' % (len(bl), ' | '.join(bl[:6])[:260]))



SECTIONS = [('A', sec_A), ('B', sec_B), ('C', sec_C), ('D', sec_D), ('E', sec_E), ('F', sec_F), ('G', sec_G), ('H', sec_H), ('I', sec_I)]


def main():
    want = [a for a in sys.argv[1:] if a in 'ABCDEFGHI' and len(a) == 1] or [k for k, _ in SECTIONS]
    with sync_playwright() as pw:
        br = pw.chromium.launch(args=['--disable-dev-shm-usage'])
        ctx = br.new_context(viewport={'width': 844, 'height': 390}, locale='ko-KR')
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
        print('\n콘솔 오류 %d · 404 %d' % (len(ERRS), len(HERR)), flush=True)
        ck(not ERRS, 'Z1 콘솔 오류 0', '; '.join(ERRS[:3])[:200] or '0')
        ck(not HERR, 'Z2 HTTP 404 0', '; '.join(HERR[:3])[:200] or '0')
        br.close()
    print('\n=== %d PASS / %d FAIL ===' % (len(PASS), len(FAIL)))
    if FAIL:
        print('FAIL:', ', '.join(FAIL))
    return 0 if not FAIL else 1


if __name__ == '__main__':
    sys.exit(main())
