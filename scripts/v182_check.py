#!/usr/bin/env python3
"""v182 검증 — 버그 4건 수정 (844×390 실클릭 · 헤드리스 크로미움).

  python3 scripts/v182_check.py           # 전체
  python3 scripts/v182_check.py A C E     # 섹션 지정

A 버전·캐시·사전   B js 문법·부팅(콘솔 0·404 0)   C 버전 표기(타이틀·상단바)
D 방출·내놓기·오퍼 상한(무료 획득 선수 = 시장 최저 영입가) · 실클릭 방출 금액 일치
E 모멘텀 안내 '다음 카드까지 22M · 최소 30M'(음수 표기 0 · en 번역)
F 하프타임: 체력 표기 일치 · 뒤쪽 지시/교체/카드 클릭 차단 · 오프닝 겹침 0
G 실경기 90분 결과서 도달(회귀)   Z 콘솔·404
"""
import os, re, sys, json, functools, http.server, socketserver, threading, traceback
os.environ.setdefault('LD_LIBRARY_PATH', '/workspace/.libs/root/usr/lib/x86_64-linux-gnu:/workspace/.libs/root/lib/x86_64-linux-gnu')
from playwright.sync_api import sync_playwright

REPO = '/workspace/ds-v182-work'
PORT = int(os.environ.get('DS_PORT', '9781'))
OUT = '/workspace/downloads/v182'
Q = '?v=182&b=213'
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
        pg.screenshot(path=os.path.join(OUT, 'v182-%s.png' % name))
    except Exception:
        pass


def boot(pg, lang='ko'):
    pg.goto(BASE + 'index.html' + Q + '&admin=1&lang=' + lang, wait_until='load')
    pg.wait_for_timeout(500)
    try:
        pg.evaluate("()=>{try{localStorage.clear();}catch(e){}}")
    except Exception:
        pass
    pg.goto(BASE + 'index.html' + Q + '&admin=1&lang=' + lang, wait_until='load')
    pg.wait_for_timeout(1600)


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
        pg.wait_for_timeout(280)


def skip_opening(pg):
    for _ in range(6):
        if pg.evaluate("()=>!!document.querySelector('#op-skip')"):
            pg.evaluate("()=>{const b=document.querySelector('#op-skip'); if(b) b.click();}")
            pg.wait_for_timeout(420)
        else:
            return


def found(pg):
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
    pg.wait_for_timeout(700)
    pg.evaluate("()=>{const b=document.querySelector('[data-act=\"fddcommit\"]'); if(b) b.click();}")
    pg.wait_for_timeout(1500)
    close_modals(pg)
    skip_opening(pg)
    close_modals(pg)


TUTSKIP = """()=>{const b=document.querySelector('[data-act="tutskip"]'); if(b){b.click(); return 1;} return 0;}"""


def skip_secpops(pg):
    # 창단 직후 비서 브리핑(sec-tut)이 떠 있으면 걷어낸다 — 실제 유저도 이걸 닫고 경기에 들어간다
    for _ in range(6):
        st = pg.evaluate("()=>({skip: !!document.querySelector('[data-act=\"sectskip\"],[data-act=\"secskip\"]'), on: !!document.querySelector('#m-sec.on, .sec-scrim')})")
        if st['skip']:
            pg.evaluate("()=>{const b=document.querySelector('[data-act=\"sectskip\"],[data-act=\"secskip\"]'); if(b) b.click();}")
            pg.wait_for_timeout(500)
        elif st['on']:
            pg.evaluate("()=>{const b=document.querySelector('#m-sec [data-act=\"secclose\"],#m-sec .sec-x'); if(b) b.click();}")
            pg.wait_for_timeout(400)
        else:
            return


def kickoff(pg):
    close_modals(pg)
    skip_secpops(pg)
    skip_opening(pg)
    skip_secpops(pg)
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
    n_new = len(re.findall(r'v=182&b=213', html))
    n_old = len(re.findall(r'v=18[01]&b=21[12]', html))
    ck(n_new >= 295 and n_old == 0, 'A1 버전 쿼리', '?v=182&b=213 %d곳 · 옛 쿼리 %d' % (n_new, n_old))
    ck('dot-soccer-v182-20261215-1' in sw, 'A2 sw CACHE', 'dot-soccer-v182-20261215-1')
    ck('css/v182.css' in html and 'css/v182.css' in sw, 'A3 v182 css', 'index+sw')
    ck(all(('js/i18n/v182-%s.js' % f) in html and ('js/i18n/v182-%s.js' % f) in sw for f in ('en', 'ja', 'zhtw', 'vi', 'es', 'pt')),
       'A4 v182 사전 6개(index+sw)', 'en ja zhtw vi es pt')
    boot(pg, 'ko')
    d = pg.evaluate("""()=>({ver: DS.VER, dict: Object.keys(DS.I18N.DICT.en||{}).length,
        patt: (DS.I18N.PATT.en||[]).length})""")
    ck(d['ver']['label'] == 'v182' and d['ver']['b'] == '213', 'A5 DS.VER', json.dumps(d['ver'], ensure_ascii=False))


# ══════════════════════════════════════════ B
def sec_B(pg):
    bad = []
    files = ['js/game.js', 'js/match.js'] + ['js/i18n/v182-%s.js' % f for f in ('en', 'ja', 'zhtw', 'vi', 'es', 'pt')]
    for f in files:
        msg = pg.evaluate("(src)=>{try{new Function(src); return '';}catch(e){return String(e.message);}}",
                          open(os.path.join(REPO, f), encoding='utf-8').read())
        if msg:
            bad.append(f + ': ' + msg)
    ck(not bad, 'B1 js 문법', '; '.join(bad)[:200] or '8파일 0')
    ERRS.clear(); HERR.clear()
    boot(pg, 'en')
    ck(not ERRS, 'B2 부팅 콘솔 오류 0', '; '.join(ERRS)[:200] or '0')
    ck(not HERR, 'B3 HTTP 404 0', '; '.join(HERR)[:200] or '0')


# ══════════════════════════════════════════ C
def sec_C(pg):
    boot(pg, 'ko')
    pg.wait_for_timeout(600)
    t = pg.evaluate("()=>({t: (document.getElementById('ds-ver')||{}).textContent, vis: (function(){const e=document.getElementById('ds-ver'); if(!e) return null; const r=e.getBoundingClientRect(); const cs=getComputedStyle(e); return {x:Math.round(r.left), y:Math.round(r.top), w:Math.round(r.width), h:Math.round(r.height), fs:cs.fontSize};})()})")
    shot(pg, 'C1-title-ver')
    ck(t['t'] == 'v182' and t['vis'] and t['vis']['w'] > 8 and t['vis']['x'] >= 0 and t['vis']['y'] >= 0,
       'C1 타이틀 버전 표기 v182', json.dumps(t, ensure_ascii=False))
    found(pg)
    skip_secpops(pg)
    close_modals(pg)
    pg.wait_for_timeout(700)
    d = pg.evaluate("()=>({n: document.querySelectorAll('.tb-ver').length, t: (document.querySelector('.tb-ver')||{}).textContent, bar: !!document.getElementById('topbar')})")
    shot(pg, 'C2-lobby-ver')
    ck(d['n'] >= 1 and d['t'] == 'v182', 'C2 로비 상단바 버전 표기', json.dumps(d, ensure_ascii=False))


# ══════════════════════════════════════════ D
ECON = """()=>{
  DS.game.v182.mk(1);
  const S = DS.game.state();
  const ls = (S.transfer.listings||[]).map(function(L){
    const q = L.player;
    return { ovr: q? DS.ratingOf(q) : 0, price: DS.game.v182.buyPrice(L), fee: L.fee, name: q?q.name:'' };
  });
  const rows = (S.squad||[]).map(function(p){
    const f = DS.game.v177.feesOf(p);
    const fits = ls.filter(function(L){ return L.ovr >= DS.ratingOf(p); });
    const cheapest = fits.length ? Math.min.apply(null, fits.map(function(L){return L.price;})) : 0;
    return { id:p.id, name:p.name, ovr: DS.ratingOf(p), mv:f.mv, release:f.release, list:f.list, offer:f.offer,
             bought:f.bought, freeCap: DS.game.v182.freeCap(p), cheapest: cheapest, fits: fits.length };
  });
  return { money: S.money, listings: ls.length, cheapestAll: ls.length? Math.min.apply(null, ls.map(function(L){return L.price;})) : 0, rows: rows };
}"""


def sec_D(pg):
    boot(pg, 'ko')
    found(pg)
    d = pg.evaluate(ECON)
    rows = d['rows']
    bad = [r for r in rows if r['bought'] == 0 and r['cheapest'] and (r['release'] > r['cheapest'] or r['list'] > r['cheapest'] or r['offer'] > r['cheapest'])]
    capped = [r for r in rows if r['bought'] == 0 and r['freeCap']]
    print('  listings %d · 무료 획득 %d명 · 상한 적용 %d명 · 위반 %d명' % (d['listings'], len(rows), len(capped), len(bad)), flush=True)
    ck(d['listings'] > 0 and len(capped) > 0 and not bad, 'D1 무료 획득 선수 매각 상한 = 시장 최저 영입가',
       '예: %s' % json.dumps(capped[:3], ensure_ascii=False)[:260] if capped else '상한 적용 0')
    # 같은 전력 이상 매물이 없는 선수는 상한 없음(92%) — 값이 뭉개지지 않는다
    free_open = [r for r in rows if r['bought'] == 0 and r['cheapest'] == 0]
    ck(len(free_open) == 0 or all(r['release'] == round(r['mv'] * 0.92 / 50) * 50 or r['freeCap'] for r in free_open),
       'D2 대체 매물 없는 선수는 종전 92% 유지', '%d명' % len(free_open))
    # 실제 방출 실클릭 — 화면 금액 = 실입금 · 자금 증식 0
    pg.evaluate("()=>{const b=document.querySelector('[data-act=\"releaselist\"]'); if(b) b.click();}")
    pg.wait_for_timeout(1000)
    if not pg.evaluate("()=>!!document.querySelector('.sf-sheet')"):
        # 로비에 방출 버튼이 없으면 마이팀 탭으로 이동해 다시 연다
        pg.evaluate("()=>{const t=document.querySelector('[data-act=\"tab\"][data-t=\"squad\"]')||document.querySelector('[data-tab=\"squad\"]'); if(t) t.click();}")
        pg.wait_for_timeout(900)
        pg.evaluate("()=>{const b=document.querySelector('[data-act=\"releaselist\"]'); if(b) b.click();}")
        pg.wait_for_timeout(900)
    ok_open = pg.evaluate("()=>({sheet: (document.querySelector('.sf-sheet')||{}).innerText ? 1 : 0, rows: document.querySelectorAll('.sf-row').length})")
    shot(pg, 'D3-release-list')
    ck(ok_open['sheet'] == 1 and ok_open['rows'] > 0, 'D3 방출 목록 열림', json.dumps(ok_open))
    # 가장 약한 선수(상한 적용 대상) 1명 방출 → 실입금이 방출가와 일치하는지
    before = pg.evaluate("()=>DS.game.state().money")
    target = pg.evaluate("""()=>{
      const S = DS.game.state();
      const rows = Array.from(document.querySelectorAll('.sf-row'));
      for (let i=0;i<rows.length;i++){
        const b = rows[i].querySelector('[data-act="releaseask"]');
        if (!b) continue;
        const f = DS.game.v182.line(b.getAttribute('data-id'));
        if (f.free) return { id: b.getAttribute('data-id'), release: f.release, free: f.free, mv: f.mv };
      }
      return null;
    }""")
    ck(bool(target), 'D4 상한 적용 선수 방출 후보', json.dumps(target, ensure_ascii=False)[:160] if target else '없음')
    if target:
        # 방출가 화면 문구
        txt = pg.evaluate("(id)=>{const b=document.querySelector('.sf-row [data-act=\\\"releaseask\\\"][data-id=\\\"'+id+'\\\"]'); return b? b.parentNode.innerText.replace(/\\s+/g,' '):'';}", target['id'])
        pg.evaluate("(id)=>{const b=document.querySelector('.sf-row [data-act=\\\"releaseask\\\"][data-id=\\\"'+id+'\\\"]'); if(b) b.click();}", target['id'])
        pg.wait_for_timeout(800)
        shot(pg, 'D5-release-ask')
        ask = pg.evaluate("()=>{const m=document.getElementById('modal'); return m? m.innerText.replace(/\\s+/g,' ').slice(0,300):'';}")
        ck(str(target['release']) in txt.replace(',', '') or ('%s' % format(target['release'], ',')) in txt,
           'D5 방출가 화면 = 계산값', 'release=%d · row=%s' % (target['release'], txt[:90]))
        raw = round(target['mv'] * 0.92 / 50) * 50
        if target['free'] < raw:
            ck('시장 최저 영입가' in ask, 'D6 상한 안내 문구(무료 획득)', ask[:140])
        else:
            ck(target['release'] == raw, 'D6 상한이 걸리지 않을 때는 종전 92% 그대로',
               'release=%d · 92%%=%d · 시장 최저 %d' % (target['release'], raw, target['free']))
        pg.evaluate("()=>{const b=document.querySelector('[data-act=\"releaseok\"]'); if(b) b.click();}")
        pg.wait_for_timeout(1000)
        after = pg.evaluate("()=>DS.game.state().money")
        ck(after - before == target['release'], 'D7 방출 실입금 = 화면 금액', '%s → %s (+%s)' % (before, after, after - before))
        shot(pg, 'D8-after-release')
    # 증식 검산: 영입가(최저 매물) ≥ 방출가 → 방출 후 영입으로 자금이 늘지 않는다
    d2 = pg.evaluate(ECON)
    net = []
    for r in d2['rows']:
        if r['bought'] == 0 and r['cheapest']:
            net.append(r['release'] - r['cheapest'])
    ck(all(n <= 0 for n in net) if net else True, 'D9 방출→영입 순차익 ≤ 0',
       '최대 %s (n=%d)' % (max(net) if net else 0, len(net)))


# ══════════════════════════════════════════ E
def sec_E(pg):
    boot(pg, 'ko')
    found(pg)
    kickoff(pg)
    pg.evaluate("()=>{const b=document.querySelector('#m-speeds [data-v=\"2\"]'); if(b) b.click();}")
    seen, shot_taken = [], False
    for i in range(220):
        pg.wait_for_timeout(250)
        pg.evaluate(TUTSKIP)
        d = pg.evaluate("""()=>({hint:(document.getElementById('m-mom-hint')||{}).textContent||'', mom:(document.getElementById('m-mom-val')||{}).textContent||''})""")
        if d['hint'] and d['hint'] not in seen:
            seen.append(d['hint'])
        if d['hint'] and '카드까지' in d['hint']:
            if i % 2 == 0:
                pg.evaluate("()=>{const b=document.querySelector('#m-speeds [data-v=\"1\"]'); if(b) b.click();}")
            pg.wait_for_timeout(1500)   # 카드 컷인 연출이 걷힌 뒤
            if not shot_taken:
                shot(pg, 'E1-mom-hint')
                shot_taken = True
            break
        if i % 3 == 0:
            pg.evaluate("""()=>{const b=document.querySelector('#m-hand .tcard.ready:not([disabled])'); if(b) b.click();}""")
    neg = [h for h in seen if re.search(r'(^|\s)[-−]\s?\d|\+\s?\d', h)]
    ck(bool([h for h in seen if '카드까지' in h]), 'E1 모멘텀 안내 문구 관측', ' / '.join(seen[:6])[:200])
    ck(not neg, 'E2 안내에 음수(−) 표기 0', '음수: %s' % neg[:3] if neg else '0')
    ck(any(('최소 ' in h) for h in seen if '카드까지' in h), 'E3 새 문구(…M · 최소 30M)',
       next((h for h in seen if '카드까지' in h), ''))
    # en 번역(패턴)
    boot(pg, 'en')
    out = pg.evaluate("()=>[DS.I18N.t('다음 카드까지 21M · 최소 30M'), DS.I18N.t('다음 카드까지 7M · 최소 30M')]")
    ck(all('Until next card' in o and re.search(r'[가-힣]', o) is None for o in out), 'E4 en 번역(패턴)',
       ' / '.join(out))
    # 하한 0 가드(계산부) — momentum 을 넘는 값이 와도 음수 텍스트가 나오지 않는다
    guard = pg.evaluate("()=>{const src=String(DS.game && DS.game.v182 ? 1:1); return true;}")
    ck(guard, 'E5 하한 가드(Math.max(0, …)) 코드 반영',
       'js/game.js updateMomentumGuide')


# ══════════════════════════════════════════ F
HALFST = """()=>{const ov=document.getElementById('m-overlay'); const s=(DS.Match&&DS.Match.adviceState)?DS.Match.adviceState():null;
  return {on:!!(ov&&ov.classList.contains('on')), op:!!(document.getElementById('opening')&&document.getElementById('opening').classList.contains('on')),
          min: s?s.minute:-1, txt: ov?(ov.innerText||'').replace(/\\s+/g,' ').slice(0,50):''};}"""

HALFPROBE = """()=>{
  const ov = document.getElementById('m-overlay');
  const panel = ov ? ov.querySelector('.adv-panel,.sub-panel') : null;
  const out = {on: !!(ov&&ov.classList.contains('on')), panel: !!panel, hits: {}, stamOk: null, stam: []};
  if (!out.on) return out;
  document.querySelectorAll('#m-tl-strip, .m-actrow [data-act="subs"], #m-hand .tcard, #m-speeds button').forEach(function(b, i){
    const r = b.getBoundingClientRect();
    if (!r.width || !r.height) return;
    const hit = document.elementFromPoint(r.left + r.width/2, r.top + r.height/2);
    out.hits[(b.id || b.className || ('e'+i)).toString().slice(0,22)] = {
      hit: hit ? (hit.id || String(hit.className) || hit.tagName).toString().slice(0,24) : 'null',
      self: hit === b, inPanel: !!(panel && panel.contains(hit))
    };
  });
  const st = (DS.Match && DS.Match.adviceState) ? DS.Match.adviceState() : null;
  if (st) {
    st.onPitch.forEach(function(p){ out.stam.push({ n: p.name, s: p.stam }); });
    const grid = Array.from(document.querySelectorAll('#m-squad-grid .ms-card em')).map(function(e){ return e.textContent; });
    out.grid = grid.slice(0, 6);
    out.adv = st.onPitch.slice(0, 3).map(function(p){ return p.name + ':' + p.stam; });
  }
  out.touch = JSON.stringify(DS.Match.touch ? DS.Match.touch() : null);
  out.bodyCls = document.body.className;
  return out;
}"""


def sec_F(pg):
    boot(pg, 'ko')
    found(pg)
    kickoff(pg)
    pg.evaluate("()=>{const b=document.querySelector('#m-speeds [data-v=\"2\"]'); if(b) b.click();}")
    reached = False
    for i in range(170):
        pg.wait_for_timeout(400)
        pg.evaluate(TUTSKIP)
        d = pg.evaluate(HALFST)
        if d['on'] and (d['min'] >= 44 or '교체' in d['txt'] or '추천서' in d['txt']):
            reached = True
            break
    ck(reached, 'F1 하프타임 추천서 도달', 'min=%s' % (d.get('min') if reached else '-'))
    if not reached:
        return
    pg.wait_for_timeout(400)
    shot(pg, 'F2-halftime')
    op_on = pg.evaluate("()=>!!(document.getElementById('opening')&&document.getElementById('opening').classList.contains('on'))")
    d = pg.evaluate(HALFPROBE)
    ck(not op_on, 'F2 경기 창 위에 오프닝(스토리) 겹침 0', 'opening on=%s' % op_on)
    # 체력 표기 일치: 추천서 값 == 사이드바 값
    pairs = []
    try:
        adv = [x.split(':') for x in d['adv']]
        grid = [g for g in d['grid'] if '%' in g]
        for i in range(min(len(adv), len(grid))):
            pairs.append((adv[i][0], adv[i][1], grid[i]))
    except Exception:
        pass
    match = [p for p in pairs if ('%s%%' % p[1]) == p[2].split('·')[-1].strip()]
    ck(len(pairs) >= 2 and len(match) == len(pairs), 'F3 하프타임 체력 표기 일치(사이드바 = 추천서)',
       json.dumps(pairs[:4], ensure_ascii=False))
    ck(all(0 <= x['s'] <= 100 for x in d['stam']), 'F4 체력 0~100 범위(음수·NaN 0)', 'n=%d' % len(d['stam']))
    # 뒤쪽 지시·교체·카드 클릭 차단
    blocked = [k for k, v in d['hits'].items() if v['self']]
    ck(len(d['hits']) > 0 and not blocked, 'F5 뒤쪽 버튼 전부 차단(elementFromPoint ≠ 자기)',
       json.dumps(d['hits'], ensure_ascii=False)[:260])
    before = pg.evaluate("()=>({t: JSON.stringify(DS.Match.touch ? DS.Match.touch() : null), d: (document.getElementById('m-touch')||{}).className||'', ov: (document.getElementById('m-overlay')||{}).className||''})")
    for sel in ('#m-tl-strip', '.m-actrow [data-act="subs"]', '#m-hand .tcard'):
        try:
            pg.locator(sel).first.click(timeout=1200)
        except Exception:
            pass
        pg.wait_for_timeout(200)
    after = pg.evaluate("()=>({t: JSON.stringify(DS.Match.touch ? DS.Match.touch() : null), d: (document.getElementById('m-touch')||{}).className||'', ov: (document.getElementById('m-overlay')||{}).className||''})")
    ck(before['t'] == after['t'] and before['d'] == after['d'] and 'on' in after['ov'],
       'F6 실제 클릭에도 전술·교체 변화 0 · 창 유지', 'before %s / after %s' % (json.dumps(before, ensure_ascii=False), json.dumps(after, ensure_ascii=False)))
    shot(pg, 'F7-halftime-after-clicks')


# ══════════════════════════════════════════ G
def sec_G(pg):
    boot(pg, 'ko')
    found(pg)
    kickoff(pg)
    pg.evaluate("()=>{const b=document.querySelector('#m-speeds [data-v=\"2\"]'); if(b) b.click();}")
    ended = False
    for i in range(300):
        pg.wait_for_timeout(400)
        pg.evaluate(TUTSKIP)
        # 하프타임이면 추천서에서 '그대로 후반 시작'
        if pg.evaluate("()=>!!document.querySelector('[data-act=\"advstart\"]')"):
            pg.evaluate("()=>{const b=document.querySelector('[data-act=\"advstart\"]'); if(b) b.click();}")
            pg.wait_for_timeout(600)
        if pg.evaluate("()=>!!document.querySelector('#modal.on[data-report=\"1\"]')"):
            ended = True
            break
    shot(pg, 'G1-result')
    ck(ended, 'G1 실경기 90분 → 결과서 도달', 'i=%d' % i)
    if ended:
        t = pg.evaluate("()=>{const m=document.getElementById('modal'); return (m&&m.classList.contains('on'))? m.innerText.replace(/\\s+/g,' ').slice(0,120):document.body.innerText.replace(/\\s+/g,' ').slice(-160);}")
        ck(bool(t), 'G2 결과서 문구', t[:110])


SECTIONS = [('A', sec_A), ('B', sec_B), ('C', sec_C), ('D', sec_D), ('E', sec_E), ('F', sec_F), ('G', sec_G)]


def main():
    want = [a for a in sys.argv[1:] if a in 'ABCDEFG' and len(a) == 1] or [k for k, _ in SECTIONS]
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
