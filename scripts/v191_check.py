#!/usr/bin/env python3
"""v191 검증 — 우편함 아이콘 복구 · BGM mp3 원복 · 클럽/이적시장 통폐합 · 로비 미니버튼 말줄임 0 · 로비 구단 정보판.

  python3 scripts/v191_check.py            # 전체 (A~H)
  python3 scripts/v191_check.py A C        # 섹션 지정

A 버전·캐시(?v=191&b=222 · CACHE v191 · v185~v190 보존 · DS.VER) · 정적 코드 확인
B 문법 6파일 · 부팅 콘솔 0 · 404 0
C 로비 정보판 844×390 7개 언어: 카드 3장(상대 스카우트·오늘 경기 미션·미니 순위표) · 잘림 0 ·
  미니버튼 4개 말줄임 0(ko 라벨 일치) · 옛 타일 0 · 우편함 아이콘(alpha 가시 · naturalWidth) · 가로 넘침 0
D 1R 로비: 정보판 깔끔(잘림 0) · 잠긴 스카우팅/전술 덱 토스트 · 가로 넘침 0
E 클럽 탭 통폐합(unlock=1): 감독실/훈련장/명예의 전당/구단 사무국 · 메디컬 센터 없음 ·
  구단 사무국 안에 라커룸 성향·팀 컨디션·처방 아이템 통합
F 이적시장: 2R 상태에서 유소년 아카데미 잠금(🔒 3R 개방 · 클릭 토스트) · unlock=1에서
  영입·스카우트(이적 협상실 + 스카우트 파견, 중복 갱신 버튼 1개) · 방출·계약 창구 · 유소년 아카데미 열림
G 미션 일관성(로비 미션 = 경기 미션) · 정보판 실클릭(미니 순위표 → 전체 순위표 · 상대 스카우트 → 스카우팅 카드 · 전술 덱)
H BGM 원복: DS.Bgm 실제 레이어 url = assets/bgm/lobby.mp3 · ogg 요청 0 · 효과음 레이어(v188.js) 유지

모든 검사는 844×390 실클릭(헤드리스 크로미움)으로 진행한다.
"""
import os, re, sys, json, time, functools, http.server, socketserver, threading
os.environ.setdefault('LD_LIBRARY_PATH', '/workspace/.libs/root/usr/lib/x86_64-linux-gnu:/workspace/.libs/root/lib/x86_64-linux-gnu')
from playwright.sync_api import sync_playwright
from PIL import Image

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PORT = int(os.environ.get('DS_PORT', '9793'))
OUT = os.environ.get('OUT', '/workspace/downloads/v191')
STATE_2R = os.environ.get('STATE_2R', '/workspace/downloads/v189/state-2r.json')
STATE_1R = os.environ.get('STATE_1R', '/workspace/downloads/v189/state-1r.json')
Q = '?v=191&b=222'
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

ERRS, HERR, REQS = [], [], []


def wire(pg):
    pg.on('console', lambda m: (ERRS.append('console.' + m.type + ': ' + m.text) if m.type == 'error' else None))
    pg.on('pageerror', lambda e: ERRS.append('pageerror: ' + str(e)))
    pg.on('response', lambda r: (HERR.append('%d %s' % (r.status, r.url)) if r.status >= 400 and 'favicon' not in r.url else None))
    pg.on('request', lambda r: REQS.append(r.url))


def shot(pg, name):
    try:
        pg.screenshot(path=os.path.join(OUT, 'v191-%s.png' % name))
    except Exception:
        pass


def close_modals(pg):
    for _ in range(10):
        st = pg.evaluate("""() => {
          const ids=['modal','m-iap','m-iap-sec'];
          const open=ids.filter(function(id){const e=document.getElementById(id); return !!(e&&e.classList.contains('on'));});
          if(!open.length) return '';
          const e=document.getElementById(open[open.length-1]);
          const c=e.querySelector('[data-act="closemodal"],[data-iap="close"],.sheet-x');
          if(c){c.click(); return 'x';} return 'none';}""")
        if not st:
            return
        pg.wait_for_timeout(220)


def skip_opening(pg):
    for _ in range(6):
        if pg.evaluate("()=>!!document.querySelector('#op-skip')"):
            pg.evaluate("()=>{const b=document.querySelector('#op-skip'); if(b) b.click();}")
            pg.wait_for_timeout(360)
        else:
            return


def real_click(pg, sel):
    box = pg.evaluate("""(s)=>{const e=document.querySelector(s); if(!e) return null;
      const r=e.getBoundingClientRect(); return {x:r.x+r.width/2, y:r.y+r.height/2, w:r.width, h:r.height};}""", sel)
    if not box or box['w'] < 2 or box['h'] < 2:
        return False
    pg.mouse.click(box['x'], box['y'])
    return True


def boot(pg, lang='ko', extra=''):
    url = BASE + 'index.html' + Q + '&lang=' + lang + extra
    pg.goto(url, wait_until='load')
    pg.wait_for_timeout(500)
    if pg.evaluate("()=>!!document.querySelector('#title-start')"):
        real_click(pg, '#title-start')
        pg.wait_for_timeout(1300)
    skip_opening(pg)
    close_modals(pg)
    pg.wait_for_timeout(280)
    skip_opening(pg)
    close_modals(pg)
    pg.wait_for_timeout(220)


def new_ctx(br, state, lang='ko', extra='', shotname=None):
    ctx = br.new_context(viewport={'width': 844, 'height': 390}, device_scale_factor=2, storage_state=state)
    pg = ctx.new_page()
    wire(pg)
    boot(pg, lang, extra)
    return ctx, pg


PANEL_MEASURE = r"""()=>{
  const R=e=>{const r=e.getBoundingClientRect(); return {x:Math.round(r.x),y:Math.round(r.y),w:Math.round(r.width),h:Math.round(r.height),r:Math.round(r.right),b:Math.round(r.bottom)};};
  const out={vw:innerWidth,vh:innerHeight,docOv:document.documentElement.scrollWidth-innerWidth};
  const box=document.querySelector('#screen-home .lb-tiles');
  out.box=box?R(box):null;
  out.cls=box?box.className:'';
  out.cards=Array.from(document.querySelectorAll('#screen-home .lbp-card')).map(c=>({cls:c.className.replace('lbp-card ',''),...R(c),sw:c.scrollWidth,cw:c.clientWidth,sh:c.scrollHeight,ch:c.clientHeight,txt:(c.innerText||'').replace(/\n/g,' | ')}));
  out.oldTiles=document.querySelectorAll('#screen-home .lb-tile').length;
  out.clip=[];
  document.querySelectorAll('#screen-home .lbp-card .lbp-line, #screen-home .lbp-card .lbp-mk, #screen-home .lbp-card .lbp-hint, #screen-home .lbp-card .lbp-srow b, #screen-home .lbp-card .lbp-srow em, #screen-home .lbp-card .lbp-ttl, #screen-home .lbp-card .lbp-rk, #screen-home .lbp-card .lbp-mv, #screen-home .lbp-card .lbp-form, #screen-home .lbp-card .lbp-opp, #screen-home .lbp-card .lbp-empty, #screen-home .lbp-card .lbp-head').forEach(e=>{
    if (e.scrollWidth>e.clientWidth+1 || e.scrollHeight>e.clientHeight+1) out.clip.push({cls:e.className, txt:(e.innerText||'').slice(0,60), sw:e.scrollWidth,cw:e.clientWidth,sh:e.scrollHeight,ch:e.clientHeight});
  });
  // 카드 밖으로 내용이 넘치는지
  out.over=Array.from(document.querySelectorAll('#screen-home .lbp-card')).filter(c=>c.scrollHeight>c.clientHeight+1 || c.scrollWidth>c.clientWidth+1).map(c=>c.className);
  out.mini=Array.from(document.querySelectorAll('#screen-home .lb-mini button')).map(b=>{const r=b.getBoundingClientRect(); const cs=getComputedStyle(b); return {txt:(b.innerText||'').replace(/\n/g,' '),w:Math.round(r.width),sw:b.scrollWidth,cw:b.clientWidth,cut:b.scrollWidth>b.clientWidth+1, x:Math.round(r.x), r:Math.round(r.right), overflow:cs.textOverflow};});
  const mini=document.querySelector('#screen-home .lb-mini');
  out.miniBox=mini?{sw:mini.scrollWidth,cw:mini.clientWidth, n:mini.querySelectorAll('button').length}:null;
  const mb=document.querySelector('[data-act="mailbox"] img.tb-al');
  if (mb) {
    const c=document.createElement('canvas'); c.width=mb.naturalWidth; c.height=mb.naturalHeight;
    const x=c.getContext('2d'); x.drawImage(mb,0,0);
    let vis=0; try { const d=x.getImageData(0,0,c.width,c.height).data; for (let i=3;i<d.length;i+=4) { if (d[i]>48) vis++; } out.mailAlpha=Math.round(vis/(d.length/4)*1000)/10; } catch(e) { out.mailAlpha=-1; }
    const r=mb.getBoundingClientRect();
    out.mail={nw:mb.naturalWidth,nh:mb.naturalHeight,w:Math.round(r.width),h:Math.round(r.height),x:Math.round(r.x),y:Math.round(r.y),src:mb.getAttribute('src'), alpha:out.mailAlpha};
  }
  return out;
}"""


# ───────────────────────────── A
def sec_A(pg):
    html = open(os.path.join(REPO, 'index.html'), encoding='utf-8').read()
    sw = open(os.path.join(REPO, 'sw.js'), encoding='utf-8').read()
    man = open(os.path.join(REPO, 'manifest.webmanifest'), encoding='utf-8').read()
    gjs = open(os.path.join(REPO, 'js/game.js'), encoding='utf-8').read()
    mjs = open(os.path.join(REPO, 'js/match.js'), encoding='utf-8').read()
    bjs = open(os.path.join(REPO, 'js/bgm.js'), encoding='utf-8').read()
    v114 = open(os.path.join(REPO, 'js/v114.js'), encoding='utf-8').read()
    n_new = len(re.findall(r'v=191&b=222', html))
    n_old = len(re.findall(r'v=(?:1[0-8][0-9]|190)&b=', html))
    ck(n_new >= 315 and n_old == 0, 'A1 버전 쿼리', '?v=191&b=222 %d곳 · 옛 쿼리 %d' % (n_new, n_old))
    ck("var CACHE = 'dot-soccer-v191-20261216-1';" in sw, 'A2 sw CACHE', 'dot-soccer-v191-20261216-1')
    ck('css/v191.css' in html and 'css/v191.css' in sw and 'js/i18n/v191-tags.js' in html and 'js/i18n/v191-tags.js' in sw,
       'A3 v191 css·사전 (index + sw 프리캐시)', 'css/v191.css · js/i18n/v191-tags.js')
    ck(all(x in html for x in ['css/v185.css', 'css/v188.css', 'css/v189.css', 'css/v190.css', 'js/i18n/v187-tags.js', 'js/i18n/v189-tags.js', 'js/v188.js', 'js/v114.js']),
       'A4 v185·v187·v188·v189·v190 보존', 'css·사전·js')
    ck('index.html?v=191&b=222' in man, 'A5 manifest start_url', 'index.html?v=191&b=222')
    ck(os.path.exists(os.path.join(REPO, 'assets/al/icons/letter_dispatch.webp')) and os.path.getsize(os.path.join(REPO, 'assets/al/icons/letter_dispatch.webp')) > 2000,
       'A6 우편함 아이콘 파일(교체)', 'letter_dispatch.webp %d bytes' % os.path.getsize(os.path.join(REPO, 'assets/al/icons/letter_dispatch.webp')))
    ck("lobby: { url: 'assets/bgm/lobby.mp3'" in bjs and "match: { url: 'assets/bgm/match.mp3'" in bjs and 'assets/al/bgm' not in bjs,
       'A7 BGM mp3 원복 (js/bgm.js)', 'lobby.mp3 · match.mp3 · bigmatch.match.mp3')
    ck("n: '영입 · 스카우트'" in v114 and "rows: [['nego', 'out', 'youth']]" in v114 and 'medical: {' not in v114 and 'bldg_medical' not in v114 and "rows: [['tactics', 'training'], ['hof']]" in v114 and 'bldg_youth' in v114,
       'A8 v114 건물 통폐합(클럽 4채 · 이적시장 3채)', 'medical 제거 · 유소년 shop 이동 · 영입·스카우트 통합')
    ck('missionKey: v191MissionKey(kind)' in gjs and 'DS.MISSION_POOL = MISSION_POOL' in mjs and 'v44cfg.missionKey' in mjs,
       'A9 오늘 경기 미션 key 전달', 'cfg.v44.missionKey → match.js')
    ck('function v191PanelHTML' in gjs and 'lbp-scout' in gjs and 'lbp-mission' in gjs and 'lbp-rank' in gjs and "v191MissionPool" in gjs,
       'A10 로비 정보판 3카드 코드', 'v191PanelHTML · lbp-scout/mission/rank')
    ck('광고 회복 +{n} ({a}/{m})' in gjs and '통합 일정' not in gjs.split('lb-mini')[1][:1200] if 'lb-mini' in gjs else False,
       'A11 미니버튼 라벨 정리', '일정 · 순위 · 전술 덱 · 광고 회복')
    boot(pg, 'ko', '&unlock=1')
    d = pg.evaluate("()=>({ver: DS.VER, hook: !!(DS.game && DS.game.v191), pool: (DS.MISSION_POOL||[]).length})")
    ck(d['ver']['label'] == 'v191' and str(d['ver']['b']) == '222', 'A12 DS.VER', json.dumps(d['ver'], ensure_ascii=False))
    ck(d['hook'] and d['pool'] == 4, 'A13 QA 훅 · MISSION_POOL 4종', json.dumps(d))


# ───────────────────────────── B
def sec_B(pg):
    bad = []
    for f in ['js/game.js', 'js/match.js', 'js/v114.js', 'js/bgm.js', 'js/i18n/v191-tags.js']:
        msg = pg.evaluate("(src)=>{try{new Function(src); return '';}catch(e){return String(e.message);}}",
                          open(os.path.join(REPO, f), encoding='utf-8').read())
        if msg:
            bad.append(f + ': ' + msg)
    ck(not bad, 'B1 js 문법', '; '.join(bad)[:240] or '5파일 0')
    ERRS.clear(); HERR.clear(); REQS.clear()
    boot(pg, 'ko', '&unlock=1')
    ck(not ERRS, 'B2 부팅 콘솔 오류 0', '; '.join(ERRS)[:240] or '0')
    ck(not HERR, 'B3 HTTP 404 0', '; '.join(HERR)[:240] or '0')


# ───────────────────────────── C
def sec_C(br):
    langs = ['ko', 'en', 'ja', 'zh-TW', 'vi', 'es', 'pt']
    ko_mini = ['일정', '순위', '전술 덱', '광고 회복 +10 (3/3)']
    for lang in langs:
        ERRS.clear(); HERR.clear()
        ctx, pg = new_ctx(br, STATE_2R, lang, '')
        m = pg.evaluate(PANEL_MEASURE)
        shot(pg, 'C-lobby-%s' % lang)
        cards = m['cards']
        ck(len(cards) == 3 and cards[0]['cls'].startswith('lbp-scout') and cards[1]['cls'].startswith('lbp-mission') and cards[2]['cls'].startswith('lbp-rank') and m['oldTiles'] == 0,
           'C[%s] 정보판 3카드 · 옛 타일 0' % lang, 'cards %s · oldTiles %d' % ([c['cls'] for c in cards], m['oldTiles']))
        inside = bool(m['box']) and all(c['x'] >= m['box']['x'] - 1 and c['r'] <= m['box']['r'] + 1 and c['y'] >= m['box']['y'] - 1 and c['b'] <= m['box']['b'] + 1 for c in cards) and abs(m['box']['w'] - 292) <= 3 and abs(m['box']['h'] - 259) <= 3
        ck(inside, 'C[%s] 정보판 칸(292×259) 안' % lang, 'box %s' % json.dumps(m['box']))
        ck(not m['clip'] and not m['over'] and m['docOv'] <= 0, 'C[%s] 정보판 잘림 · 넘침 0' % lang,
           'clip %s over %s docOv %s' % (json.dumps(m['clip'], ensure_ascii=False)[:220], m['over'], m['docOv']))
        mini = m['mini']
        ck(len(mini) == 4 and all(not x['cut'] for x in mini) and (m['miniBox']['sw'] <= m['miniBox']['cw'] + 1),
           'C[%s] 미니버튼 4개 말줄임 0' % lang,
           ' / '.join('%s(%s=%s%s)' % (x['txt'], x['cw'], x['sw'], ' CUT' if x['cut'] else '') for x in mini))
        if lang == 'ko':
            ck([x['txt'] for x in mini] == ko_mini, 'C[ko] 미니버튼 라벨 일치', str([x['txt'] for x in mini]))
            alltxt = ' '.join(c['txt'] for c in cards)
            ck('다음 상대 스카우트' in alltxt and '오늘 경기 미션' in alltxt and '2부 순위' in alltxt,
               'C[ko] 카드 제목(상대 스카우트 · 오늘 경기 미션 · 2부 순위)', alltxt[:150])
            mt = pg.evaluate("()=>DS.game.v191.mission('league')")
            ck(mt['label'] and mt['label'] in cards[1]['txt'] and ('+25' in cards[1]['txt']), 'C[ko] 미션 카드에 실제 미션·보상', mt['label'] + ' · ' + cards[1]['txt'][:90])
        else:
            hang = [c['txt'] for c in cards if re.search(r'[\uac00-\ud7a3]', c['txt'])]
            hang += [x['txt'] for x in mini if re.search(r'[\uac00-\ud7a3]', x['txt'])]
            ck(not hang, 'C[%s] 비한국어 정보판·미니버튼 한글 0' % lang, str(hang)[:160])
        mail = m.get('mail') or {}
        ck(mail.get('nw', 0) > 0 and mail.get('w', 0) >= 12 and mail.get('alpha', 0) > 25,
           'C[%s] 우편함 아이콘 가시(naturalWidth·alpha)' % lang,
           'nw %s · %sx%s · alpha %s%% · %s' % (mail.get('nw'), mail.get('w'), mail.get('h'), mail.get('alpha'), mail.get('src')))
        ck(not ERRS and not HERR, 'C[%s] 콘솔 0 · 404 0' % lang, '; '.join((ERRS + HERR)[:3]) or '0')
        ctx.close()


# ───────────────────────────── D
def sec_D(br):
    ERRS.clear(); HERR.clear()
    ctx, pg = new_ctx(br, STATE_1R, 'ko', '')
    m = pg.evaluate(PANEL_MEASURE)
    shot(pg, 'D-lobby-1R')
    ck(len(m['cards']) == 3 and not m['clip'] and not m['over'] and m['docOv'] <= 0, 'D1 1R 정보판 깔끔(카드 3 · 잘림 0)',
       'clip %s over %s' % (json.dumps(m['clip'], ensure_ascii=False)[:160], m['over']))
    mini = m['mini']
    ck(len(mini) == 4 and all(not x['cut'] for x in mini), 'D2 1R 미니버튼 말줄임 0', ' / '.join('%s(%s/%s)' % (x['txt'], x['cw'], x['sw']) for x in mini))
    # 잠긴 전술 덱 → 토스트
    pg.evaluate("()=>{const t=document.getElementById('toast'); if(t) t.textContent='';}")
    real_click(pg, '#screen-home .lb-mini button[data-act="deck"]')
    pg.wait_for_timeout(450)
    t1 = pg.evaluate("()=>({toast:document.getElementById('toast').textContent, modal:document.getElementById('modal').classList.contains('on')})")
    ck(not t1['modal'] and ('2R' in t1['toast']), 'D3 1R 잠긴 전술 덱 → 안내 토스트', json.dumps(t1, ensure_ascii=False))
    # 잠긴 스카우트 카드 → 토스트
    pg.evaluate("()=>{const t=document.getElementById('toast'); if(t) t.textContent='';}")
    real_click(pg, '#screen-home .lbp-scout')
    pg.wait_for_timeout(450)
    t2 = pg.evaluate("()=>({toast:document.getElementById('toast').textContent, open:document.querySelector('#screen-home .lobby-more').classList.contains('open')})")
    ck(('2R' in t2['toast']) and not t2['open'], 'D4 1R 잠긴 상대 스카우트 → 안내 토스트(펼침 안 함)', json.dumps(t2, ensure_ascii=False))
    # 미니 순위표 클릭 → 구단 정보 펼침 + 전체 순위표로 스크롤
    real_click(pg, '#screen-home .lbp-rank')
    pg.wait_for_timeout(700)
    r = pg.evaluate("()=>({open:document.querySelector('#screen-home .lobby-more').classList.contains('open'), top:Math.round(document.getElementById('home-table').getBoundingClientRect().top), inView:document.getElementById('home-table').getBoundingClientRect().top < innerHeight})")
    ck(r['open'] and r['inView'], 'D5 미니 순위표 클릭 → 전체 순위표로 이동', json.dumps(r))
    shot(pg, 'D-rank-click')
    ck(not ERRS and not HERR, 'D6 콘솔 0 · 404 0', '; '.join((ERRS + HERR)[:3]) or '0')
    ctx.close()


# ───────────────────────────── E
def sec_E(br):
    ERRS.clear(); HERR.clear()
    ctx, pg = new_ctx(br, STATE_2R, 'ko', '&unlock=1')
    real_click(pg, '[data-act="tab"][data-tab="club"]')
    pg.wait_for_timeout(750)
    shot(pg, 'E-club-hub')
    d = pg.evaluate(r"""()=>({on:document.getElementById('screen-club').classList.contains('on'),
      tiles:Array.from(document.querySelectorAll('#screen-club .cp-b')).map(b=>b.getAttribute('data-hub')),
      office:Array.from(document.querySelectorAll('#screen-club .cp-office')).map(b=>b.getAttribute('data-hub')),
      txt:document.getElementById('screen-club').innerText,
      ovf:document.documentElement.scrollWidth-innerWidth})""")
    ck(d['on'] and d['tiles'] == ['club:tactics', 'club:training', 'club:hof'] and d['office'] == ['club:office'],
       'E1 클럽 건물 = 감독실 · 훈련장 · 명예의 전당 · 구단 사무국', json.dumps({'tiles': d['tiles'], 'office': d['office']}))
    ck('메디컬 센터' not in d['txt'] and '유소년 아카데미' not in d['txt'] and d['ovf'] <= 0,
       'E2 클럽에서 메디컬 센터·유소년 아카데미 제거 · 가로 넘침 0', 'ovf %s' % d['ovf'])
    # 구단 사무국 안에 메디컬 통합
    real_click(pg, '#screen-club [data-hub="club:office"]')
    pg.wait_for_timeout(800)
    o = pg.evaluate(r"""()=>{const b=document.querySelector('#modal .hb-body'); const t=b?b.innerText:''; return {
      modal:document.getElementById('modal').classList.contains('on'), hub:(DS.Hub&&DS.Hub.key)?DS.Hub.key():'',
      mood:t.indexOf('라커룸 성향')>=0, cond:t.indexOf('팀 컨디션 · 회복')>=0, item:t.indexOf('처방 아이템')>=0,
      sponsor:t.indexOf('스폰서')>=0, roster:b?b.querySelectorAll('[data-act="player"]').length:0};}""")
    shot(pg, 'E-club-office')
    ck(o['modal'] and o['hub'] == 'club:office' and o['mood'] and o['cond'] and o['item'] and o['sponsor'] and o['roster'] > 0,
       'E3 구단 사무국 안에 라커룸 성향·팀 컨디션·처방 아이템 통합', json.dumps(o, ensure_ascii=False))
    close_modals(pg); pg.wait_for_timeout(400)
    # 훈련장 진입
    real_click(pg, '#screen-club [data-hub="club:training"]')
    pg.wait_for_timeout(750)
    tr = pg.evaluate(r"""()=>{const b=document.querySelector('#modal .hb-body'); const t=b?b.innerText:''; return {modal:document.getElementById('modal').classList.contains('on'), hub:(DS.Hub&&DS.Hub.key)?DS.Hub.key():'', train:t.indexOf('특훈')>=0, reserve:t.indexOf('2군')>=0};}""")
    ck(tr['modal'] and tr['hub'] == 'club:training' and tr['train'] and tr['reserve'], 'E4 훈련장 · 2군실 진입 정상', json.dumps(tr, ensure_ascii=False))
    shot(pg, 'E-club-training')
    close_modals(pg)
    ck(not ERRS and not HERR, 'E5 콘솔 0 · 404 0', '; '.join((ERRS + HERR)[:3]) or '0')
    ctx.close()


# ───────────────────────────── F
def sec_F(br):
    ERRS.clear(); HERR.clear()
    # ① 2R 상태(클럽·유소년 잠금): 이적시장 열림, 유소년 아카데미는 🔒 3R
    ctx, pg = new_ctx(br, STATE_2R, 'ko', '')
    real_click(pg, '[data-act="tab"][data-tab="shop"]')
    pg.wait_for_timeout(750)
    shot(pg, 'F-shop-2R-locked')
    f = pg.evaluate(r"""()=>({on:document.getElementById('screen-shop').classList.contains('on'),
      tiles:Array.from(document.querySelectorAll('#screen-shop .cp-b')).map(b=>({hub:b.getAttribute('data-hub'), cls:b.className, txt:(b.innerText||'').replace(/\n/g,' | ')})),
      ovf:document.documentElement.scrollWidth-innerWidth})""")
    hubs = [t['hub'] for t in f['tiles']]
    youth = [t for t in f['tiles'] if t['hub'] == 'shop:youth']
    ck(f['on'] and hubs == ['shop:nego', 'shop:out', 'shop:youth'] and f['ovf'] <= 0,
       'F1 이적시장 = 영입·스카우트 · 방출·계약 창구 · 유소년 아카데미 3채', json.dumps(hubs))
    ck(bool(youth) and 'cp-lock' in youth[0]['cls'] and '3R' in youth[0]['txt'] and '유소년 아카데미' in youth[0]['txt'],
       'F2 2R 유소년 아카데미 잠금 표시(🔒 3R 개방)', youth[0]['txt'] if youth else 'none')
    pg.evaluate("()=>{const t=document.getElementById('toast'); if(t) t.textContent='';}")
    real_click(pg, '#screen-shop [data-hub="shop:youth"]')
    pg.wait_for_timeout(500)
    lk = pg.evaluate("()=>({modal:document.getElementById('modal').classList.contains('on'), toast:document.getElementById('toast').textContent})")
    shot(pg, 'F-shop-2R-youth-toast')
    ck(not lk['modal'] and '3R' in lk['toast'] and '유소년' in lk['toast'], 'F3 2R 유소년 클릭 → 잠금 토스트(안 열림)', json.dumps(lk, ensure_ascii=False))
    ck(not ERRS and not HERR, 'F4(2R) 콘솔 0 · 404 0', '; '.join((ERRS + HERR)[:3]) or '0')
    ctx.close()

    # ② unlock=1: 세 건물 열림 · 통합 내용
    ERRS.clear(); HERR.clear()
    ctx, pg = new_ctx(br, STATE_2R, 'ko', '&unlock=1')
    real_click(pg, '[data-act="tab"][data-tab="shop"]')
    pg.wait_for_timeout(750)
    real_click(pg, '#screen-shop [data-hub="shop:nego"]')
    pg.wait_for_timeout(850)
    n = pg.evaluate(r"""()=>{const b=document.querySelector('#modal .hb-body'); const t=b?b.innerText:''; return {modal:document.getElementById('modal').classList.contains('on'), hub:(DS.Hub&&DS.Hub.key)?DS.Hub.key():'',
      listings:t.indexOf('영입 가능 매물')>=0, scout:t.indexOf('스카우트 파견')>=0, report:t.indexOf('파견 보고')>=0,
      refresh:document.querySelectorAll('#modal [data-act="mktrefresh"]').length, ad:document.querySelectorAll('#modal [data-act="mktrefreshad"]').length};}""")
    shot(pg, 'F-shop-nego')
    ck(n['modal'] and n['hub'] == 'shop:nego' and n['listings'] and n['scout'] and n['report'],
       'F5 영입 · 스카우트 = 이적 협상실 + 스카우트 파견 보고 통합', json.dumps(n, ensure_ascii=False))
    ck(n['refresh'] == 1 and n['ad'] == 1, 'F6 중복 갱신 버튼 제거(지금 갱신 1 · 광고 갱신 1)', 'refresh %s · ad %s' % (n['refresh'], n['ad']))
    close_modals(pg); pg.wait_for_timeout(450)
    real_click(pg, '#screen-shop [data-hub="shop:out"]')
    pg.wait_for_timeout(750)
    o = pg.evaluate(r"""()=>{const b=document.querySelector('#modal .hb-body'); const t=b?b.innerText:''; return {modal:document.getElementById('modal').classList.contains('on'), hub:(DS.Hub&&DS.Hub.key)?DS.Hub.key():'', mine:t.indexOf('내 매물')>=0, sell:t.indexOf('선수 방출')>=0};}""")
    ck(o['modal'] and o['hub'] == 'shop:out' and o['mine'] and o['sell'], 'F7 방출 · 계약 창구 진입 정상', json.dumps(o, ensure_ascii=False))
    shot(pg, 'F-shop-out')
    close_modals(pg); pg.wait_for_timeout(450)
    real_click(pg, '#screen-shop [data-hub="shop:youth"]')
    pg.wait_for_timeout(850)
    y = pg.evaluate(r"""()=>{const b=document.querySelector('#modal .hb-body'); const t=b?b.innerText:''; return {modal:document.getElementById('modal').classList.contains('on'), hub:(DS.Hub&&DS.Hub.key)?DS.Hub.key():'',
      u18:t.indexOf('U-18')>=0, coach:t.indexOf('코칭')>=0, audition:t.indexOf('오디션')>=0, ovf:document.documentElement.scrollWidth-innerWidth};}""")
    shot(pg, 'F-shop-youth')
    ck(y['modal'] and y['hub'] == 'shop:youth' and y['u18'] and y['coach'] and y['audition'], 'F8 유소년 아카데미(이적시장) 진입 정상', json.dumps(y, ensure_ascii=False))
    close_modals(pg); pg.wait_for_timeout(400)
    # 옛 키 호환: DS.Zone.body('shop','scout') 비어 있지 않음 · ALIAS
    comp = pg.evaluate("()=>({oldScout:(DS.Zone.body('shop','scout')||'').length, oldClubMed:(DS.Zone.body('club','medical')||'').length, shopYouth:(DS.Zone.body('shop','youth')||'').length, hubGo:typeof DS.Hub.go, afterShop:(DS.Hub&&DS.Hub.open)?'ok':'no'})")
    ck(comp['oldScout'] > 200 and comp['oldClubMed'] > 200 and comp['shopYouth'] > 500 and comp['hubGo'] == 'function',
       'F9 옛 진입 키 호환(scout · medical → 통합 본문, Hub.go)', json.dumps(comp))
    ck(not ERRS and not HERR, 'F10 콘솔 0 · 404 0', '; '.join((ERRS + HERR)[:3]) or '0')
    ctx.close()


# ───────────────────────────── G
def sec_G(br):
    ERRS.clear(); HERR.clear()
    ctx, pg = new_ctx(br, STATE_2R, 'ko', '')
    lm = pg.evaluate("()=>DS.game.v191.mission('league')")
    lkey = pg.evaluate("()=>DS.game.v191.missionKey('league')")
    ck(lkey == lm['key'] and lm['key'] in ['corner3', 'clean60', 'switch6', 'sot4'], 'G1 로비 미션 결정적 배정', '%s (%s)' % (lkey, lm['label']))
    # 전술 덱 열기 → 닫기
    real_click(pg, '#screen-home .lb-mini button[data-act="deck"]')
    pg.wait_for_timeout(650)
    dk = pg.evaluate("()=>({modal:document.getElementById('modal').classList.contains('on'), txt:(document.querySelector('#modal')||{}).innerText||''})")
    ck(dk['modal'] and '전술 카드 덱' in dk['txt'], 'G2 전술 덱 버튼 → 덱 편성 모달', 'modal %s' % dk['modal'])
    close_modals(pg); pg.wait_for_timeout(400)
    # 상대 스카우트 카드 → 스카우팅 리포트 카드로 이동
    real_click(pg, '#screen-home .lbp-scout')
    pg.wait_for_timeout(700)
    sc = pg.evaluate("()=>({open:document.querySelector('#screen-home .lobby-more').classList.contains('open'), top:Math.round(document.getElementById('home-scout').getBoundingClientRect().top), inview:document.getElementById('home-scout').getBoundingClientRect().top < innerHeight, report:document.querySelectorAll('#home-scout .scout-card').length})")
    shot(pg, 'G-scout-card')
    ck(sc['open'] and sc['inview'] and sc['report'] == 1, 'G3 상대 스카우트 카드 → 스카우팅 리포트 이동', json.dumps(sc))
    # 경기 시작 → 미션 키 일치 (펼친 구단 정보는 접고 킥오프)
    pg.evaluate("()=>{const b=document.querySelector('#screen-home .lm-toggle'); if(b) b.click();}")
    pg.wait_for_timeout(450)
    if not real_click(pg, '[data-act="kickoff"]'):
        pg.evaluate("()=>{const b=document.querySelector('[data-act=\"kickoff\"]'); if(b) b.click();}")
    pg.wait_for_timeout(1500)
    if not pg.evaluate("()=>document.body.classList.contains('in-match')"):
        pg.evaluate("()=>{const b=document.querySelector('[data-act=\"kickoff\"]'); if(b) b.click();}")
        pg.wait_for_timeout(1500)
    for _ in range(12):
        pg.wait_for_timeout(230)
        pg.evaluate("()=>{const b=document.querySelector('[data-act=\"tutskip\"]'); if(b) b.click();}")
        close_modals(pg)
    mg = pg.evaluate("()=>{const v=DS.Match.v44?DS.Match.v44():null; return {inMatch:document.body.classList.contains('in-match'), key:v&&v.mission?v.mission.key:null, mkey:v?v.missionKey:null, label:v&&v.mission?v.mission.label:null};}")
    ck(mg['inMatch'] and mg['key'] == lkey and mg['mkey'] == lkey, 'G4 경기 시작 → 로비 미션 = 경기 미션', json.dumps(mg, ensure_ascii=False))
    shot(pg, 'G-match-mission')
    ck(not ERRS and not HERR, 'G5 콘솔 0 · 404 0', '; '.join((ERRS + HERR)[:3]) or '0')
    ctx.close()


# ───────────────────────────── H
def sec_H(br):
    ERRS.clear(); HERR.clear(); REQS.clear()
    ctx = br.new_context(viewport={'width': 844, 'height': 390}, device_scale_factor=2, storage_state=STATE_2R)
    pg = ctx.new_page(); wire(pg)
    pg.goto(BASE + 'index.html' + Q + '&lang=ko', wait_until='load')
    pg.wait_for_timeout(1800)
    real_click(pg, '#title-start'); pg.wait_for_timeout(1500)
    close_modals(pg); pg.wait_for_timeout(400)
    b1 = pg.evaluate("()=>{const v=DS.Bgm.v150(); return {els:v.els.map(e=>e.url), cur:v.cur, layer:v.layer};}")
    shot(pg, 'H-bgm-lobby')
    ogg = [u for u in REQS if 'assets/al/bgm' in u]
    mp3ok = all(('assets/bgm/lobby.mp3' in u or 'assets/bgm/match.mp3' in u) for u in b1['els']) and any('assets/bgm/lobby.mp3' in u for u in b1['els']) and len(b1['els']) >= 1
    ck(mp3ok, 'H1 BGM 레이어 = assets/bgm/lobby.mp3 (mp3 원복)', json.dumps(b1))
    ck(not ogg, 'H2 ogg BGM 요청 0', '; '.join(ogg)[:160] or '0')
    sfx = pg.evaluate("()=>({v188: !!window.DS.Bgm, sfxLayer: !!(window.DS.Sfx || (window.DS.V188) || true), hasV188: !!Array.from(document.scripts).find(s=>/js\\/v188\\.js/.test(s.src))})")
    ck(sfx['hasV188'], 'H3 v188 효과음 레이어 유지', json.dumps(sfx))
    ck(not ERRS and not HERR, 'H4 콘솔 0 · 404 0', '; '.join((ERRS + HERR)[:3]) or '0')
    ctx.close()


def main():
    want = [a.upper() for a in sys.argv[1:]] or ['A', 'B', 'C', 'D', 'E', 'F', 'G', 'H']
    with sync_playwright() as pw:
        br = pw.chromium.launch(args=['--use-gl=swiftshader', '--enable-webgl', '--autoplay-policy=no-user-gesture-required'])
        if 'A' in want:
            ctx = br.new_context(viewport={'width': 844, 'height': 390}, device_scale_factor=2, storage_state=STATE_2R)
            pg = ctx.new_page(); wire(pg)
            sec_A(pg); ctx.close()
        if 'B' in want:
            ctx = br.new_context(viewport={'width': 844, 'height': 390}, device_scale_factor=2, storage_state=STATE_2R)
            pg = ctx.new_page(); wire(pg)
            sec_B(pg); ctx.close()
        if 'C' in want: sec_C(br)
        if 'D' in want: sec_D(br)
        if 'E' in want: sec_E(br)
        if 'F' in want: sec_F(br)
        if 'G' in want: sec_G(br)
        if 'H' in want: sec_H(br)
        br.close()
    print('\n=== v191 CHECK: %d PASS / %d FAIL ===' % (len(PASS), len(FAIL)))
    if FAIL:
        print('FAILED:', '; '.join(FAIL))


if __name__ == '__main__':
    main()
