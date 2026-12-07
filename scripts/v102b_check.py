#!/usr/bin/env python3
"""꼬마일레븐 FC v102b 검수 — 창단식 광고 리롤(감독 · 선수)

  ver   : ?v=102&b=115 · sw dot-soccer-v102b · manifest · DS.IAP.adWatch
  mgrad : 감독 택1 화면 [📺 광고 보고 3/3] · 5초 광고 → 새 C급 3명(이미 본 후보 제외 · 성향 3종) · 3회 상한 · 중단하면 그대로
  draft : 드래프트 화면·뒤집기 전 광고 버튼 없음 → 1장 뒤집으면 등장 → 광고 → 새 5장(뒤집힘 초기화) · 무료 1회 소진 뒤에도 · 3회 상한
  shots : preview/v102b/{844x390,740x360} 대표 3장(감독 리롤 · 선수 리롤 · 광고 카드)
  live  : 배포 뒤 라이브 md5 · 라이브 창단식 광고 리롤 · 카드 나이 · __DS_ERRS 0

사용:
  python3 scripts/v102b_check.py ver mgrad draft shots
  python3 scripts/v102b_check.py live
"""
import os, sys, json, hashlib, threading, functools, http.server, socketserver
os.environ.setdefault('PLAYWRIGHT_BROWSERS_PATH', '/workspace/.cache/ms-playwright')
os.environ.setdefault('LD_LIBRARY_PATH', '/workspace/.cache/syslibs/usr/lib/x86_64-linux-gnu')
from playwright.sync_api import sync_playwright  # noqa: E402

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(HERE)
PORT = int(os.environ.get('PORT', '9068'))
LIVE = 'live' in sys.argv[1:]
Q = '?v=102&b=116'
BASE = 'https://hojin8811-dev.github.io/Dot-soccer/' if LIVE else 'http://127.0.0.1:%d/' % PORT
if LIVE:
    MODES = ['live']
else:
    MODES = sys.argv[1:] or ['ver', 'mgrad', 'draft', 'shots']
SHOTS = os.path.join(REPO, 'preview/v102b')
RES = []
ERRS = []


def con(m):
    """콘솔 오류 수집 — 로컬 검수에서는 assets/ 가 sparse 체크아웃에서 빠져 404 가 정상이다"""
    if m.type != 'error':
        return
    t = m.text or ''
    if 'Failed to load resource' in t or 'tactics/manifest' in t:
        return
    ERRS.append(t[:180])


def chk(ok, msg, extra=''):
    RES.append((bool(ok), msg, str(extra)))
    print(('PASS ' if ok else 'FAIL ') + msg + (('  [' + str(extra)[:300] + ']') if extra != '' else ''), flush=True)


def rd(p):
    return open(os.path.join(REPO, p), encoding='utf-8').read()


def md5(rel):
    return hashlib.md5(open(os.path.join(REPO, rel), 'rb').read()).hexdigest()


def serve():
    if LIVE:
        return None
    os.chdir(REPO)

    class Q(http.server.SimpleHTTPRequestHandler):
        def log_message(self, *a):
            pass

        def end_headers(self):
            self.send_header('Cache-Control', 'no-store')
            super().end_headers()
    socketserver.ThreadingTCPServer.allow_reuse_address = True
    httpd = socketserver.ThreadingTCPServer(('127.0.0.1', PORT), functools.partial(Q, directory=REPO))
    httpd.daemon_threads = True
    threading.Thread(target=httpd.serve_forever, daemon=True).start()
    return httpd


def boot(pg, w=844, h=390, wait=1700):
    pg.set_viewport_size({'width': w, 'height': h})
    pg.goto(BASE + Q + '&notitle=1&noopening=1', wait_until='load')
    pg.wait_for_timeout(wait)


def sec_on(pg):
    return pg.evaluate("()=>{const o=document.getElementById('m-sec');return !!(o&&o.classList.contains('on'))}")


def ad_on(pg):
    return pg.evaluate("()=>{const o=document.getElementById('m-iap-rw');return !!(o&&o.classList.contains('on'))}")


def foot_ok(pg):
    """st-foot 버튼이 패널 안에 있고 한 줄인지 — 넘침·줄바꿈 계측"""
    return pg.evaluate("""()=>{
      const p=document.querySelector('#m-sec .sec-panel'), f=document.querySelector('#m-sec .st-foot');
      const b=document.querySelector('#m-sec .st-btns');
      if(!p||!f||!b) return {ok:false, miss:true};
      const pr=p.getBoundingClientRect(), br=b.getBoundingClientRect(), fr=f.getBoundingClientRect();
      const btns=[...b.querySelectorAll('.st-btn')].map(x=>{const r=x.getBoundingClientRect();return {t:x.textContent.trim(),w:Math.round(r.width),h:Math.round(r.height)};});
      return {ok: br.right <= pr.right-2 && fr.bottom <= pr.bottom+1 && btns.every(x=>x.h<=32),
        pr:Math.round(pr.right), br:Math.round(br.right), fb:Math.round(fr.bottom), pb:Math.round(pr.bottom), btns:btns,
        wrap: document.querySelector('#m-sec .fdw-wrap') ? {sh:document.querySelector('#m-sec .fdw-wrap').scrollHeight, ch:document.querySelector('#m-sec .fdw-wrap').clientHeight} : null};
    }""")


def to_mgr(pg):
    pg.evaluate("()=>{const b=document.querySelector('#m-sec [data-act=\\\"fddone\\\"]'); if(b)b.click();}")
    pg.wait_for_timeout(450)


def to_draft(pg):
    st = pg.evaluate("()=>DS.game.v102.state()")
    if st['step'] == 'club':
        to_mgr(pg)
        st = pg.evaluate("()=>DS.game.v102.state()")
    if st['step'] == 'mgr':
        pg.evaluate("()=>DS.game.v102.pickMgr(DS.game.v102.mgrPool()[0])")
        pg.wait_for_timeout(450)


def watch_ad(pg, wait=5600):
    """광고 카드가 열린 상태에서 5초를 채우고 [광고 완료 · 적용]을 누른다"""
    pg.wait_for_timeout(wait)
    st = pg.evaluate("""()=>{const b=document.querySelector('#m-iap-rw .rw-claim');
      return {on:!!(document.getElementById('m-iap-rw')||{}).classList && document.getElementById('m-iap-rw').classList.contains('on'),
        dis: b?b.disabled:null, lab: b?b.textContent.trim():null};}""")
    pg.evaluate("()=>{const b=document.querySelector('#m-iap-rw .rw-claim'); if(b&&!b.disabled)b.click();}")
    pg.wait_for_timeout(500)
    return st


# ───────────────────────────── ver ─────────────────────────────
def m_ver(pg):
    idx = rd('index.html')
    chk(idx.count('v=102&b=116') >= 19, 'index.html ?v=102&b=116 (19곳)', idx.count('v=102&b=116'))
    chk('v=102&b=114' not in idx and 'v=102&b=115' not in idx, 'index.html 옛 버전 문자열 0')
    chk('v102b' in idx.split('\n')[12], 'index.html 타이틀 v102b')
    sw = rd('sw.js')
    chk("'dot-soccer-v102b-20261207-2'" in sw, 'sw.js CACHE = dot-soccer-v102b-20261207-2')
    chk('v=102&b=116' in sw and 'v=102&b=115' not in sw, 'sw.js 프리캐시 쿼리 v102b')
    mf = json.loads(rd('manifest.webmanifest'))
    chk('v=102&b=116' in mf['start_url'] and 'v102b' in mf['description'], 'manifest start_url·설명 v102b', mf['start_url'])
    chk(pg.evaluate("()=>!!(DS.IAP && typeof DS.IAP.adWatch==='function')"), 'DS.IAP.adWatch 시청 확인 광고 훅')
    st = pg.evaluate("()=>DS.game.v102.state()")
    chk('mgrAdLeft' in st and 'draftAdLeft' in st, 'v102 state 에 광고 리롤 카운터', st.get('mgrAdLeft'))
    chk(pg.evaluate("()=>!!document.getElementById('m-iap-rw')"), '#m-iap-rw 광고 카드 DOM')


# ───────────────────────────── mgrad ─────────────────────────────
def m_mgrad(pg):
    to_mgr(pg)
    chk(sec_on(pg) and pg.evaluate("()=>DS.game.v102.state().step") == 'mgr', '창단식 2단계(감독 택1)')
    f0 = foot_ok(pg)
    chk(f0['ok'], '감독 화면 st-foot 한 줄 · 패널 안', f0)
    b = pg.evaluate("""()=>{const x=document.querySelector('#m-sec [data-act=fdmgrad]');
      return x?{t:x.textContent.trim(), dis:x.disabled}:null;}""")
    chk(b and not b['dis'] and '3/3' in b['t'] and '광고' in b['t'], '감독 리롤 버튼 3/3 · 활성', b)
    first = pg.evaluate("()=>DS.game.v102.mgrPool().map(id=>{const m=DS.managerOf(id);return {id,style:m.tacticStyle,f:m.formation};})")
    chk(len(first) == 3 and len(set(p['style'] for p in first)) == 3, '처음 후보 3명 · 성향 3종', [p['style'] for p in first])

    # ① 중단(5초 전 닫기) — 후보·횟수 그대로
    pg.evaluate("()=>{document.querySelector('#m-sec [data-act=fdmgrad]').click();}")
    pg.wait_for_timeout(700)
    st = pg.evaluate("""()=>{const r=document.getElementById('m-iap-rw');const c=r.querySelector('.rw-claim');const t=r.querySelector('.rw-title');
      return {on:r.classList.contains('on'), title:t?t.textContent.trim():'', dis:c?c.disabled:null, lab:c?c.textContent.trim():''};}""")
    chk(st['on'] and '감독' in st['title'], '광고 카드 열림 — 감독 리롤 문구', st)
    chk(st['dis'] is True and '(5)' in (st['lab'] or ''), '5초 전에는 적용 버튼 잠금(남은 초 표시)', st['lab'])
    pg.evaluate("()=>{const b=document.querySelector('#m-iap-rw .rw-close'); if(b)b.click();}")
    pg.wait_for_timeout(400)
    chk(not ad_on(pg), '중단하면 광고 카드 닫힘')
    same = pg.evaluate("()=>DS.game.v102.mgrPool().map(id=>id)")
    chk(same == [p['id'] for p in first] and pg.evaluate("()=>DS.game.v102.state().mgrAd") == 0, '중단 시 후보·횟수 그대로', same)

    # ② 광고 완주 → 새 3명(이미 본 후보 제외)
    pg.evaluate("()=>{document.querySelector('#m-sec [data-act=fdmgrad]').click();}")
    pg.wait_for_timeout(600)
    st = watch_ad(pg)
    chk(st['on'] and st['dis'] is False and '적용' in (st['lab'] or ''), '5초 뒤 [광고 완료 · 적용] 열림', st)
    chk(not ad_on(pg), '적용하면 광고 카드 닫힘')
    pool2 = pg.evaluate("()=>DS.game.v102.mgrPool().map(id=>{const m=DS.managerOf(id);return {id,style:m.tacticStyle,rarity:m.rarity};})")
    old = [p['id'] for p in first]
    chk(len(pool2) == 3 and not [p for p in pool2 if p['id'] in old], '새 후보 3명 — 이미 본 후보 제외', [p['id'] for p in pool2])
    chk(all(p['rarity'] == 'dong' for p in pool2), '새 후보도 전원 C급(동)', [p['rarity'] for p in pool2])
    chk(len(set(p['style'] for p in pool2)) == 3, '새 후보 성향 3종', [p['style'] for p in pool2])
    st = pg.evaluate("()=>DS.game.v102.state()")
    chk(st['mgrAd'] == 1 and st['mgrAdLeft'] == 2, '광고 리롤 1/3 사용', [st['mgrAd'], st['mgrAdLeft']])
    chk(pg.evaluate("()=>document.querySelectorAll('#m-sec .fdm-card').length") == 3, '새 카드 3장이 화면에 그려짐')
    chk(pg.evaluate("()=>{const x=document.querySelector('#m-sec [data-act=fdmgrad]');return x.textContent.trim().indexOf('2/3')>=0;}"), '버튼 카운터 2/3 갱신')
    f1 = foot_ok(pg)
    chk(f1['ok'], '감독 화면 st-foot 한 줄 유지(광고 버튼 포함)', f1['btns'])

    # ③ 두 번 더 → 0/3 잠금
    for i in range(2):
        pg.evaluate("()=>{document.querySelector('#m-sec [data-act=fdmgrad]').click();}")
        pg.wait_for_timeout(500)
        watch_ad(pg)
    st = pg.evaluate("()=>DS.game.v102.state()")
    seen = pg.evaluate("()=>DS.game.v102.state().mgrSeen")
    dis = pg.evaluate("()=>{const x=document.querySelector('#m-sec [data-act=fdmgrad]');return {t:x.textContent.trim(),dis:x.disabled};}")
    chk(st['mgrAd'] == 3 and st['mgrAdLeft'] == 0, '3회 모두 사용', [st['mgrAd'], st['mgrAdLeft']])
    chk(dis['dis'] is True and '0/3' in dis['t'], '버튼 0/3 · 잠금', dis)
    chk(seen == 12, '이미 본 감독 후보 12명(4묶음)', seen)
    pg.evaluate("()=>{document.querySelector('#m-sec [data-act=fdmgrad]').click();}")
    pg.wait_for_timeout(500)
    chk(not ad_on(pg), '잠긴 뒤에는 광고가 열리지 않는다')
    # ④ 새로고침해도 후보·횟수가 그대로
    keep = pg.evaluate("()=>DS.game.v102.mgrPool().map(id=>id)")
    pg.reload(wait_until='load')
    pg.wait_for_timeout(1900)
    st = pg.evaluate("()=>DS.game.v102.state()")
    now = pg.evaluate("()=>DS.game.v102.mgrPool().map(id=>id)")
    chk(st['mgrAd'] == 3 and now == keep and sec_on(pg), '새로고침해도 광고 리롤 횟수·후보 유지', now)
    # 취임은 그대로 동작
    pg.evaluate("()=>DS.game.v102.pickMgr(DS.game.v102.mgrPool()[0])")
    pg.wait_for_timeout(450)
    chk(pg.evaluate("()=>DS.game.v102.state().step") == 'draft', '리롤 뒤에도 감독 취임 → 드래프트')


# ───────────────────────────── draft ─────────────────────────────
def m_draft(pg):
    to_draft(pg)
    st = pg.evaluate("()=>DS.game.v102.state()")
    chk(st['step'] == 'draft', '창단식 3단계(드래프트)', st['step'])
    chk(pg.evaluate("()=>!document.querySelector('#m-sec [data-act=fddad]')"), '뒤집기 전에는 광고 리롤 버튼 없음')
    chk(pg.evaluate("()=>!!document.querySelector('#m-sec [data-act=fddreroll]')"), '무료 재추첨 1/1 버튼은 그대로')
    f0 = foot_ok(pg)
    chk(f0['ok'], '드래프트 st-foot 한 줄(광고 버튼 없음)', f0)

    # 1장 뒤집으면 광고 버튼이 끼어든다(다시 그리지 않고)
    pg.evaluate("()=>DS.game.v102.flip(0)")
    pg.wait_for_timeout(600)
    chk(pg.evaluate("()=>document.querySelectorAll('#m-sec .fdd-card.on').length") == 1, '첫 카드 뒤집힘 애니메이션 유지')
    # v102b — 뒤집은 카드 앞면에 나이(19세)가 보여야 한다
    ages = pg.evaluate("()=>DS.game.v102.draftCards().map(c=>c.age)")
    front = pg.evaluate("""()=>{const f=document.querySelectorAll('#m-sec .fdd-card')[0];
      const a=f.querySelector('.fdd-front .fdd-age'); const m=f.querySelector('.fdd-meta');
      const r=a?a.getBoundingClientRect():null;
      return {txt:a?a.textContent.trim():null, meta:m?m.textContent.trim():null,
        inCard:!!(r&&f.getBoundingClientRect().right>=r.right&&r.width>6), w:r?Math.round(r.width):0};}""")
    chk(front['txt'] and front['txt'].endswith('세') and front['txt'] == '%d세' % ages[0],
        '카드 앞면에 나이 표시(%d세)' % ages[0], front)
    chk(front['inCard'] and 'ST' in (front['meta'] or ''), '나이가 포지션·OVR 옆에 카드 안에 들어감', front['meta'])
    b = pg.evaluate("""()=>{const x=document.querySelector('#m-sec [data-act=fddad]');
      return x?{t:x.textContent.trim(), dis:x.disabled}:null;}""")
    chk(b and not b['dis'] and '3/3' in b['t'], '1장 뒤집으면 [📺 광고 보고 선수 리롤 3/3] 등장', b)
    f1 = foot_ok(pg)
    chk(f1['ok'], '버튼 2+1개도 st-foot 한 줄 · 패널 안', f1['btns'])

    # 중단 → 카드·횟수 그대로
    before = pg.evaluate("()=>DS.game.v102.draftCards().map(c=>c.name)")
    pg.evaluate("()=>{document.querySelector('#m-sec [data-act=fddad]').click();}")
    pg.wait_for_timeout(600)
    t = pg.evaluate("()=>document.querySelector('#m-iap-rw .rw-title').textContent.trim()")
    chk('드래프트' in t, '광고 카드 문구 — 드래프트 리롤', t)
    pg.evaluate("()=>{const b=document.querySelector('#m-iap-rw .rw-close'); if(b)b.click();}")
    pg.wait_for_timeout(400)
    after = pg.evaluate("()=>DS.game.v102.draftCards().map(c=>c.name)")
    chk(after == before and pg.evaluate("()=>DS.game.v102.state().draftAd") == 0, '중단 시 카드·횟수 그대로')

    # 광고 완주 → 새 5장 · 뒤집힘 초기화
    pg.evaluate("()=>{document.querySelector('#m-sec [data-act=fddad]').click();}")
    pg.wait_for_timeout(500)
    watch_ad(pg)
    st = pg.evaluate("()=>DS.game.v102.state()")
    cards = pg.evaluate("()=>DS.game.v102.draftCards()")
    chk(st['draftAd'] == 1 and st['draftAdLeft'] == 2, '광고 리롤 1/3 사용', [st['draftAd'], st['draftAdLeft']])
    chk([c['pos'] for c in cards] == ['ST', 'CF', 'CM', 'CB', 'GK'], '새 카드도 ST·CF·CM·CB·GK', [c['pos'] for c in cards])
    chk(len([c for c in cards if c['name'] in before]) == 0, '카드 5장 전부 새로 뽑힘', [c['name'] for c in cards])
    chk(pg.evaluate("()=>document.querySelectorAll('#m-sec .fdd-card.on').length") == 0, '뒤집힘 초기화(다시 5장 모두 뒷면)')
    band = {'geum': (69, 76), 'eun': (63, 70), 'dong': (58, 64)}
    chk(all(band[c['rarity']][0] <= c['ovr'] <= band[c['rarity']][1] for c in cards), 'OVR 밴드 유지', [(c['rarity'], c['ovr']) for c in cards])
    chk(any(c['rarity'] != 'dong' for c in cards), '최소 1명 은급 이상 유지')

    # 무료 재추첨이 다시 열려 있으면 쓰고 → 그 뒤 광고 버튼 2/3
    free = pg.evaluate("()=>DS.game.v102.state().reroll")
    if free > 0:
        pg.evaluate("()=>{document.querySelector('#m-sec [data-act=fddreroll]').click();}")
        pg.wait_for_timeout(500)
    st = pg.evaluate("()=>DS.game.v102.state()")
    chk(st['reroll'] == 0, '무료 재추첨 소진', st['reroll'])
    b = pg.evaluate("()=>{const x=document.querySelector('#m-sec [data-act=fddad]');return x?{t:x.textContent.trim(),dis:x.disabled}:null;}")
    chk(b and '2/3' in b['t'] and not b['dis'], '무료 소진 뒤 광고 버튼 2/3', b)

    # 2회 더 → 0/3
    for i in range(2):
        pg.evaluate("()=>{document.querySelector('#m-sec [data-act=fddad]').click();}")
        pg.wait_for_timeout(500)
        watch_ad(pg)
    st = pg.evaluate("()=>DS.game.v102.state()")
    b = pg.evaluate("()=>{const x=document.querySelector('#m-sec [data-act=fddad]');return {t:x.textContent.trim(),dis:x.disabled};}")
    chk(st['draftAd'] == 3 and b['dis'] is True and '0/3' in b['t'], '3회 상한 · 0/3 잠금', b)
    chk(pg.evaluate("()=>{const x=document.querySelector('#m-sec [data-act=fddreroll]');return !x;}"), '무료 재추첨 버튼은 소진 뒤 사라짐')

    # 마지막 카드 5장 뒤집고 완료 — 18명 유지
    pg.evaluate("()=>{for(let i=0;i<5;i++)DS.game.v102.flip(i);}")
    pg.wait_for_timeout(700)
    r = pg.evaluate("()=>DS.game.v102.finishDraft()")
    pg.wait_for_timeout(600)
    s = pg.evaluate("()=>{const s=DS.game.state();return {n:s.squad.length,line:s.lineup.length,bench:s.bench.length,pics:s.squad.map(p=>p.pic),step:DS.game.v102.state().step,mini:document.querySelectorAll('#m-sec .fdd-mini').length};}")
    chk(r['added'] == 5 and s['n'] == 18 and s['line'] == 11 and s['bench'] == 7, '광고 리롤 뒤 드래프트 완료 — 18명·선발 11·벤치 7', [r, s['n'], s['line'], s['bench']])
    chk(len(set(s['pics'])) == 18, '초상화 18명 고유 유지', len(set(s['pics'])))
    chk(s['step'] == 'tut' and s['mini'] == 5, '완료 요약 5명 · 첫 브리핑으로', [s['step'], s['mini']])
    mini = pg.evaluate("()=>[...document.querySelectorAll('#m-sec .fdd-mini .fdd-age')].map(x=>x.textContent.trim())")
    chk(len(mini) == 5 and all(x.endswith('세') for x in mini), '완료 요약 카드에도 나이 5명', mini)


# ───────────────────────────── shots ─────────────────────────────
def m_shots(pg):
    br = pg.context.browser
    os.makedirs(SHOTS, exist_ok=True)
    for w, h in ((844, 390), (740, 360)):
        keep = (w == 844)
        ctx = br.new_context(viewport={'width': w, 'height': h}, device_scale_factor=2, is_mobile=True, has_touch=True)
        p2 = ctx.new_page()
        p2.on('pageerror', lambda e: ERRS.append(str(e).split('\n')[0][:180]))
        p2.on('console', con)
        p2.goto(BASE + Q + '&notitle=1&noopening=1', wait_until='load')
        p2.wait_for_timeout(1700)
        p2.evaluate("()=>{const b=document.querySelector('#m-sec [data-act=\\\"fddone\\\"]'); if(b)b.click();}")
        p2.wait_for_timeout(500)
        f = foot_ok(p2)
        chk(f['ok'], '%dx%d 감독 광고 리롤 버튼 — 한 줄·패널 안' % (w, h), f['btns'])
        if keep: p2.screenshot(path=os.path.join(SHOTS, 'v102b-1-manager-ad-%dx%d.png' % (w, h)))
        p2.evaluate("()=>{document.querySelector('#m-sec [data-act=fdmgrad]').click();}")
        p2.wait_for_timeout(1000)
        if keep: p2.screenshot(path=os.path.join(SHOTS, 'v102b-2-ad-card-%dx%d.png' % (w, h)))
        pg2 = watch_ad(p2)
        p2.wait_for_timeout(400)
        f = foot_ok(p2)
        chk(f['ok'], '%dx%d 광고 리롤 뒤 감독 화면' % (w, h), f['btns'])
        p2.evaluate("()=>DS.game.v102.pickMgr(DS.game.v102.mgrPool()[0])")
        p2.wait_for_timeout(450)
        p2.evaluate("()=>DS.game.v102.flip(0)")
        p2.wait_for_timeout(700)
        f = foot_ok(p2)
        chk(f['ok'], '%dx%d 드래프트 광고 리롤 버튼 — 한 줄·패널 안' % (w, h), f['btns'])
        if keep: p2.screenshot(path=os.path.join(SHOTS, 'v102b-3-draft-ad-%dx%d.png' % (w, h)))
        ov = p2.evaluate("()=>{const d=document.documentElement;return {sw:d.scrollWidth,cw:d.clientWidth,sh:d.scrollHeight,ch:d.clientHeight};}")
        chk(ov['sw'] == ov['cw'] and ov['sh'] == ov['ch'], '%dx%d 문서 넘침 0' % (w, h), ov)
        ctx.close()
    # Pages 1GB 한도가 가까워 캡처는 256색으로 줄여 둔다(844×390 3장 ≈ 550KB)
    try:
        from PIL import Image
        for f in sorted(os.listdir(SHOTS)):
            if not f.endswith('.png'):
                continue
            fp = os.path.join(SHOTS, f)
            im = Image.open(fp).convert('RGB')
            im.quantize(colors=256, method=Image.MEDIANCUT, dither=Image.FLOYDSTEINBERG).save(fp, optimize=True)
    except Exception as e:
        print('(캡처 압축 생략: %s)' % e, flush=True)
    chk(not ERRS, '콘솔 오류 0', ERRS[:3])


# ───────────────────────────── live ─────────────────────────────
def m_live(pg):
    pairs = [('index.html', 'index.html'), ('css/style.css', 'css/style.css'), ('js/game.js', 'js/game.js'),
             ('js/iap.js', 'js/iap.js'), ('sw.js', 'sw.js'), ('manifest.webmanifest', 'manifest.webmanifest')]
    for rel, _ in pairs:
        h = hashlib.md5(pg.request.get(BASE + rel + '?' + Q[1:]).body()).hexdigest()
        chk(h == md5(rel), '라이브 md5 일치 — ' + rel, h[:8])
    to_mgr(pg)
    b = pg.evaluate("()=>{const x=document.querySelector('#m-sec [data-act=fdmgrad]');return x?x.textContent.trim():null;}")
    chk(b and '3/3' in b, '라이브 감독 광고 리롤 3/3', b)
    pg.evaluate("()=>{document.querySelector('#m-sec [data-act=fdmgrad]').click();}")
    pg.wait_for_timeout(600)
    chk(ad_on(pg), '라이브 광고 카드 열림')
    first = pg.evaluate("()=>DS.game.v102.mgrPool().map(id=>id)")
    watch_ad(pg)
    second = pg.evaluate("()=>DS.game.v102.mgrPool().map(id=>id)")
    chk(len(second) == 3 and not [i for i in second if i in first], '라이브 — 새 감독 3명(이전 후보 제외)', second)
    chk(pg.evaluate("()=>DS.game.v102.state().mgrAd") == 1, '라이브 — 광고 리롤 1회 기록')
    pg.evaluate("()=>DS.game.v102.pickMgr(DS.game.v102.mgrPool()[0])")
    pg.wait_for_timeout(450)
    pg.evaluate("()=>DS.game.v102.flip(0)")
    pg.wait_for_timeout(600)
    b = pg.evaluate("()=>{const x=document.querySelector('#m-sec [data-act=fddad]');return x?x.textContent.trim():null;}")
    chk(b and '3/3' in b, '라이브 선수 광고 리롤 등장', b)
    before = pg.evaluate("()=>DS.game.v102.draftCards().map(c=>c.name)")
    pg.evaluate("()=>{document.querySelector('#m-sec [data-act=fddad]').click();}")
    pg.wait_for_timeout(600)
    watch_ad(pg)
    after = pg.evaluate("()=>DS.game.v102.draftCards().map(c=>c.name)")
    chk(len([c for c in after if c in before]) == 0, '라이브 — 드래프트 카드 5장 새로', after)
    chk(pg.evaluate("()=>document.querySelectorAll('#m-sec .fdd-card.on').length") == 0, '라이브 — 뒤집힘 초기화')
    pg.evaluate("()=>{DS.game.v102.flip(0);}")
    pg.wait_for_timeout(650)
    age = pg.evaluate("""()=>{const c=document.querySelectorAll('#m-sec .fdd-card')[0];
      const a=c.querySelector('.fdd-front .fdd-age'); const w=DS.game.v102.draftCards()[0].age;
      return {txt:a?a.textContent.trim():null, want:w+'세', meta:(c.querySelector('.fdd-meta')||{}).textContent};}""")
    chk(age['txt'] == age['want'], '라이브 — 카드 앞면에 나이 %s' % age['want'], age)
    chk(pg.evaluate("()=>window.__DS_ERRS ? __DS_ERRS.length : 0") == 0, '__DS_ERRS 0')
    chk(not ERRS, '라이브 콘솔 오류 0', ERRS[:3])


MODS = {'ver': m_ver, 'mgrad': m_mgrad, 'draft': m_draft, 'shots': m_shots, 'live': m_live}


def main():
    serve()
    with sync_playwright() as p:
        br = p.chromium.launch(args=['--no-sandbox', '--disable-dev-shm-usage', '--autoplay-policy=no-user-gesture-required'])
        ctx = br.new_context(viewport={'width': 844, 'height': 390}, device_scale_factor=2, is_mobile=True, has_touch=True)
        pg = ctx.new_page()
        pg.on('pageerror', lambda e: ERRS.append(str(e).split('\n')[0][:180]))
        pg.on('console', con)
        boot(pg)
        for name in MODES:
            print('── ' + name + ' ──', flush=True)
            MODS[name](pg)
        ctx.close()
        br.close()
    ok = len([r for r in RES if r[0]])
    print('\n=== %d/%d PASS ===' % (ok, len(RES)))
    if ERRS:
        print('ERRS:', ERRS[:5])
    sys.exit(0 if ok == len(RES) else 1)


if __name__ == '__main__':
    main()
