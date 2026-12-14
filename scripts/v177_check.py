#!/usr/bin/env python3
"""v177 검수 — 2사이클 QA(v176) 버그·시각 10건 + 추가 2건. 844×390 실클릭(한국어 + en).

  A ver     — ?v=177&b=208 · sw CACHE · css/v177.css · 사전 v177 6개
  B syntax  — js new Function 문법 0 · 부팅 콘솔/404 0
  C 창단    — 3/3 [뽑기 끝내기] 1클릭 · sticky 푸터 배경 불투명(⑦⑨)
  D 컨디션  — 게이트 팝업의 회복 버튼 3종 화면 안·클릭 · [팀 휴식] 실클릭(①)
  E 오퍼    — 감독 계약 만료 카드 3장: 어두운 배경·가독·첫 화면 클릭 · 이적 수락 실클릭(②)
  F 감독실  — [감독 교체] 첫 화면 안·실클릭(⑥)
  G 유소년  — 졸업/중도 방출 문구 구분 · 액션 바 불투명(⑤⑦)
  H 홈      — '이기면 순위' 한 줄 + 실제 승점 기준 검산(④)
  I 상한    — 할인 영입 선수의 빅클럽 오퍼·내놓기·방출 ≤ 영입가(③)
  J 연대기  — 한 칸 밀린 시즌 번호 보정 표시(⑪)
  K 승부차기 — 키퍼 안내 겹침 0(⑧) · [자동 슛]/[자동 막기]로 결과서까지(⑫)
  L 영어    — 홈·결과서 번역 안 된 문장 0(⑩)
  Z        — 콘솔 오류 0 · 404 0

  python3 scripts/v177_check.py
  DS_ONLY=A,B python3 scripts/v177_check.py"""
import os, sys, json, re, time, functools, http.server, socketserver, threading
os.environ.setdefault('LD_LIBRARY_PATH', '/workspace/.libs/root/usr/lib/x86_64-linux-gnu:/workspace/.libs/root/lib/x86_64-linux-gnu')
from playwright.sync_api import sync_playwright

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PORT = int(os.environ.get('DS_PORT', '9610'))
ONLY = [s for s in os.environ.get('DS_ONLY', '').split(',') if s]
OUT = os.environ.get('OUT', '/workspace/downloads/v177')
os.makedirs(OUT, exist_ok=True)
BASE = 'http://127.0.0.1:%d/' % PORT
Q = '?v=176&b=207'
RES, ERRS, HERR = [], [], []

BOX_JS = '(sel) => { const e=document.querySelector(sel); if(!e) return null; const r=e.getBoundingClientRect(); return {x:r.left,y:r.top,w:r.width,h:r.height,b:r.bottom}; }'
HIT_JS = """(sel) => {
  const e = document.querySelector(sel);
  if (!e) return null;
  const r = e.getBoundingClientRect();
  const cx = r.left + Math.min(r.width - 2, Math.max(2, r.width / 2));
  const cy = Math.min(window.innerHeight - 2, Math.max(2, r.top + r.height / 2));
  const hit = document.elementFromPoint(cx, cy);
  let node = hit, isBtn = false;
  while (node && node !== document) { if (node.tagName === 'BUTTON' || (node.getAttribute && node.getAttribute('data-act'))) { isBtn = true; break; } node = node.parentNode; }
  return { y: Math.round(r.top), b: Math.round(r.bottom), inside: r.top >= 0 && r.bottom <= window.innerHeight + 0.5 && r.width > 4, hitBtn: isBtn,
           hit: hit ? hit.tagName + '.' + String(hit.className || '').slice(0, 34) : null };
}"""


def want(s):
    return (not ONLY) or (s in ONLY)


def ck(ok, name, detail=''):
    RES.append((name, bool(ok), str(detail)))
    print(('PASS ' if ok else 'FAIL ') + name + (('  [' + str(detail)[:300] + ']') if detail != '' else ''), flush=True)


class H(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a):
        pass


socketserver.TCPServer.allow_reuse_address = True
srv = socketserver.TCPServer(('127.0.0.1', PORT), functools.partial(H, directory=REPO))
threading.Thread(target=srv.serve_forever, daemon=True).start()


def hook(pg):
    pg.on('pageerror', lambda e: ERRS.append('pageerror: ' + str(e)[:220]))

    def _resp(r):
        try:
            if r.status >= 400 and 'favicon' not in r.url and 'mangomarket' not in r.url:
                HERR.append('%s %s' % (r.status, r.url))
        except Exception:
            pass
    pg.on('response', _resp)

    def _con(m):
        if m.type != 'error':
            return
        t = m.text[:200]
        if 'Failed to load resource' in t or 'favicon' in t or 'mangomarket' in t:
            return
        ERRS.append('console: ' + t)
    pg.on('console', _con)


def shot(pg, name):
    pg.screenshot(path=os.path.join(OUT, name + '.png'))


def box(pg, sel):
    return pg.evaluate(HIT_JS, sel)


def tap(pg, sel, dy=26):
    """요소의 보이는 윗부분을 실제 마우스로 누른다(하단 고정 바에 가린 카드도 유저처럼)."""
    bb = pg.evaluate(BOX_JS, sel)
    if not bb:
        return False
    y = bb['y'] + min(dy, max(6, bb['h'] / 2))
    pg.mouse.click(bb['x'] + bb['w'] / 2, min(389, y))
    return True


def title_up(pg, w=844, h=390):
    return pg.evaluate("() => { const t=document.getElementById('title-splash'); return !!(t && !t.classList.contains('ts-gone') && getComputedStyle(t).display!=='none' && t.getBoundingClientRect().height>40); }")


def opening_up(pg):
    return pg.evaluate("() => { const o=document.getElementById('opening'); return !!(o&&o.classList.contains('on')); }")


def dismiss(pg, w=844, h=390, rounds=8):
    for _ in range(rounds):
        if pg.evaluate("() => { const s=document.getElementById('m-sec'); return !!(s&&s.classList.contains('on')); }"):
            done = False
            for sel in ('#m-sec [data-act="sectskip"]', '#m-sec [data-act="secclose"]'):
                try:
                    pg.click(sel, timeout=1400); done = True; break
                except Exception:
                    continue
            if not done:
                pg.mouse.click(w - 24, h - 15)
            pg.wait_for_timeout(650); continue
        if opening_up(pg):
            try:
                pg.click('#op-skip', timeout=1800)
            except Exception:
                pass
            pg.wait_for_timeout(650); continue
        if title_up(pg):
            pg.mouse.click(w // 2, int(h * 0.45)); pg.wait_for_timeout(900); continue
        if pg.evaluate("() => { const m=document.getElementById('modal'); return !!(m&&m.classList.contains('on')); }"):
            if pg.is_visible('#modal [data-act="closemodal"]'):
                pg.click('#modal [data-act="closemodal"]')
            else:
                pg.keyboard.press('Escape')
            pg.wait_for_timeout(550); continue
        break


def resume(pg, w=844, h=390):
    """새로고침 뒤 — 타이틀·오프닝만 넘기고 창단 화면은 닫지 않는다."""
    for _ in range(8):
        if title_up(pg):
            pg.mouse.click(w // 2, int(h * 0.45)); pg.wait_for_timeout(1000); continue
        if opening_up(pg):
            try:
                pg.click('#op-skip', timeout=1800)
            except Exception:
                pass
            pg.wait_for_timeout(700); continue
        break


def start_to_country(pg, en=False):
    pg.goto(BASE + 'index.html?admin=1', wait_until='load')
    pg.wait_for_timeout(1700)
    if en:
        try:
            pg.click('.ia-btn', timeout=5000); pg.wait_for_timeout(500)
            pg.click('[data-ialang="en"]', timeout=3000); pg.wait_for_timeout(700)
        except Exception:
            pass
    pg.click('#title-start', timeout=5000); pg.wait_for_timeout(1200)
    pg.click('[data-act="fdcountry"][data-c="KR"]', timeout=9000); pg.wait_for_timeout(950)


def found(pg, mgr='pick'):
    pg.click('[data-act="fddone"]', timeout=9000); pg.wait_for_timeout(1000)
    if mgr == 'pick':
        tap(pg, '[data-act="fdmpick"]', 24)
    else:
        pg.click('[data-act="fdmgrlater"]', timeout=9000)
    pg.wait_for_timeout(1200)
    for _ in range(6):
        if not tap(pg, '[data-act="fddflip"]:not(.on)', 30):
            break
        pg.wait_for_timeout(260)
    pg.click('[data-act="fddraftdone"]', timeout=8000); pg.wait_for_timeout(800)
    try:
        pg.click('[data-act="fddcommit"]', timeout=5000)
    except Exception:
        pass
    pg.wait_for_timeout(1600)
    dismiss(pg)


def num(t):
    return int(re.sub(r'[^0-9-]', '', t or '0') or 0)


def money(pg):
    return pg.evaluate("() => { const e=document.querySelector('#topbar .tb-chip.gold'); const m=(e?e.textContent:'').replace(/[^0-9]/g,''); return m?parseInt(m,10):0; }")


def smoney(pg):
    return pg.evaluate("() => { const S=window.DS && DS.game && DS.game.state(); return S ? Math.round(S.money) : -1; }")


def report_up(pg):
    return pg.evaluate("() => { const m=document.getElementById('modal'); return !!(m && m.getAttribute('data-report')==='1'); }")


def back_to_lobby(pg):
    """경기 화면이 남아 있으면 나가기로 로비까지 돌아온다."""
    for _ in range(4):
        inm = pg.evaluate("() => String(document.body.className||'').indexOf('in-match') >= 0")
        if not inm:
            return True
        try:
            pg.click('[data-act="exitmatch"]', timeout=3000)
            pg.wait_for_timeout(700)
            pg.click('[data-act="mexitgo"]', timeout=3000)
        except Exception:
            pass
        pg.wait_for_timeout(1200)
    return not pg.evaluate("() => String(document.body.className||'').indexOf('in-match') >= 0")


def to_lobby(pg):
    """경기 화면·모달이 남아 있으면 새로고침으로 로비까지 되돌린다(세이브는 유지된다)."""
    if pg.evaluate("() => String(document.body.className||'').indexOf('in-match') >= 0"):
        pg.reload(wait_until='load'); pg.wait_for_timeout(1800)
        dismiss(pg)
        return True
    if pg.evaluate("() => { const m=document.getElementById('modal'); return !!(m && m.classList.contains('on')); }"):
        try:
            pg.click('#modal [data-act=\"closemodal\"]', timeout=2500)
        except Exception:
            pass
        pg.wait_for_timeout(500)
    return False


def nego_sign(pg):
    """이적 협상실에서 매물 하나 영입 — 마지막 [이 가격으로 도장] 1클릭으로 끝나는지까지."""
    pg.click('#tabbar [data-tab="shop"]', timeout=6000); pg.wait_for_timeout(900)
    pg.click('[data-hub="shop:nego"]', timeout=6000); pg.wait_for_timeout(1000)
    m0 = smoney(pg)
    pg.evaluate("() => { const b=document.querySelector('#modal .sheet-body'); if(b) b.scrollTop = 260; }")
    pg.wait_for_timeout(400)
    nb = pg.evaluate("() => { const e=[...document.querySelectorAll('#modal [data-act=\"sign\"]')].find(x=>{const r=x.getBoundingClientRect(); return r.width>10 && r.height>10 && r.top>50 && r.bottom<window.innerHeight-20;}); if(!e) return null; const r=e.getBoundingClientRect(); return {x:r.left,y:r.top,w:r.width,h:r.height}; }")
    if nb:
        pg.mouse.click(nb['x'] + nb['w'] / 2, nb['y'] + nb['h'] / 2)
    pg.wait_for_timeout(1300)
    # 정원 18/18 이면 방출 선택 시트가 먼저 뜨다 — 한 명 내보내고 협상으로 이어진다
    mrel = None
    if pg.evaluate("() => !!document.querySelector('#modal [data-act=\"releasefor\"]')"):
        b2 = pg.evaluate("() => { const e=document.querySelector('#modal [data-act=\"releasefor\"]'); const r=e.getBoundingClientRect(); return {x:r.left,y:r.top,w:r.width,h:r.height}; }")
        pg.mouse.click(b2['x'] + b2['w'] / 2, b2['y'] + b2['h'] / 2)
        pg.wait_for_timeout(1400)
        mrel = smoney(pg)
    if not pg.evaluate("() => !!document.querySelector('#modal .nego-sheet')"):
        raise RuntimeError('nego sheet not opened')
    shot(pg, 'v176-13-nego-offer')
    pg.click('#modal [data-act="negooffer"]', timeout=5000); pg.wait_for_timeout(900)
    oneclick = None
    for _ in range(6):
        st = pg.evaluate("() => { const n=document.querySelector('#modal .nego'); return n?n.getAttribute('data-stage'):null; }")
        if st != 'counter':
            break
        lbl = pg.evaluate("() => { const b=document.querySelector('#modal [data-act=\"negocounter\"]'); return b?b.innerText.trim():null; }")
        shot(pg, 'v176-13b-nego-counter')
        pg.click('#modal [data-act="negocounter"]', timeout=5000); pg.wait_for_timeout(1100)
        if lbl and '밀기' not in lbl:
            oneclick = pg.evaluate("() => { const m=document.getElementById('modal'); return !!(m && /오피셜|입단/.test(m.innerText)); }")
            break
    signed = pg.evaluate("() => { const m=document.getElementById('modal'); return !!(m && /오피셜|입단/.test(m.innerText)); }")
    return {'m0': m0, 'm1': smoney(pg), 'mrel': mrel, 'signed': signed, 'oneclick': oneclick}


SAVE_KEY = 'dot-soccer-v3-save'


def to_home(pg):
    """어느 탭에 있든 홈(공식전) 탭으로 — 살아 있는 모달을 닫고 이동."""
    for _ in range(4):
        if pg.evaluate("() => { const m=document.getElementById('modal'); return !!(m && m.classList.contains('on')); }"):
            try:
                pg.click('#modal [data-act="closemodal"]', timeout=1800)
            except Exception:
                pg.keyboard.press('Escape')
            pg.wait_for_timeout(400)
            continue
        break
    for _ in range(3):
        if pg.evaluate("() => String(document.body.className||'').indexOf('in-match') >= 0"):
            try:
                pg.click('[data-act="exitmatch"]', timeout=2500); pg.wait_for_timeout(500)
                pg.click('[data-act="mexitgo"]', timeout=2500)
            except Exception:
                pg.reload(wait_until='load'); pg.wait_for_timeout(1800); dismiss(pg)
            pg.wait_for_timeout(900)
            continue
        break
    pg.evaluate("() => { const b=document.querySelector('#tabbar [data-tab=\\\"home\\\"]'); if(b) b.click(); }")
    pg.wait_for_timeout(700)


def open_room(pg, zone, key):
    """탭 → 건물(허브 타일) 클릭."""
    tab = 'club' if zone == 'club' else 'shop'
    pg.evaluate("(t) => { const b=document.querySelector('#tabbar [data-tab=\\\"'+t+'\\\"]'); if(b) b.click(); }", tab)
    pg.wait_for_timeout(800)
    sel = '[data-hub="%s:%s"]' % (zone, key)
    for _ in range(3):
        if pg.evaluate("(s) => !!document.querySelector(s)", sel):
            break
        pg.wait_for_timeout(500)
    tap(pg, sel, 16)
    pg.wait_for_timeout(1100)
    pg.evaluate("() => { const b=document.querySelector('#modal .sheet-body'); if(b) b.scrollTop = 0; }")
    pg.wait_for_timeout(300)


def open_mgr_room(pg):
    open_room(pg, 'club', 'tactics')


def read_save(pg):
    return pg.evaluate("(k) => { const s = localStorage.getItem(k); return s ? JSON.parse(s) : null; }", SAVE_KEY)


def write_save(pg, obj):
    return pg.evaluate("([k, o]) => { localStorage.setItem(k, JSON.stringify(o)); return true; }", [SAVE_KEY, obj])


def reload_resume(pg):
    pg.reload(wait_until='load')
    pg.wait_for_timeout(1900)
    dismiss(pg)


OFFER_SEED_JS = """() => {
  const S = DS.game.state();
  S.season = 4;
  const L = S.long || (S.long = {});
  const ct = Object.assign({ start: 1, end: 3, renew: 0, chapter: 1 }, L.contract || {});
  ct.end = 3; L.contract = ct;
  const club = S.club || {};
  const clubs = [
    { id: 'off_gyeongseong', name: '경성 유나이티드', emblem: 'crown', division: 2,
      kit: { shirt: '#6b2f8c', shorts: '#22102c', trim: '#f0d8ff' }, tag: '2부 몰락 명문',
      line: '왕년 1부 우승 3회 · 지금은 2부에서 재건 중' },
    { id: 'off_seohae', name: '서해 철강', emblem: 'bolt', division: 1,
      kit: { shirt: '#2f5fa8', shorts: '#101a2c', trim: '#d8e8ff' }, tag: '1부 중위 새 도전',
      line: '전력은 있지만 우승이 없는 팀 · 새 전술로 정상 도전' }
  ];
  const list = [
    { key: 'renew', kind: 'renew', title: '재계약 · ' + (club.name || '꼬마일레븐 FC') + ' 왕조 이어가기',
      sub: '지금 구단에서 3년 더 — 선수단·기록·명성이 그대로', division: S.division,
      club: { name: club.name || '꼬마일레븐 FC', emblem: club.emblem || 'star', kit: club.kit || {} },
      tags: ['현 구단 유지', '재계약 보너스 7,092'], money: 7092 }
  ];
  clubs.forEach(c => list.push({ key: 'move:' + c.id, kind: 'move', title: '이적 오퍼 · ' + c.name,
    sub: c.tag + ' — ' + c.line, division: c.division, club: { name: c.name, emblem: c.emblem, kit: c.kit },
    tags: [c.tag, (c.division === 1 ? '1부 리그' : '2부 리그'), '새 챕터 시작'],
    money: c.division === 1 ? 9000 : 7000 }));
  L.offers = { season: 4, list: list };
  DS.game.save();
  return { season: S.season, offers: list.length, end: ct.end };
}"""

BUY_SEED_JS = """(fee) => {
  const S = DS.game.state();
  const p = S.squad[2] || S.squad[0];
  p.boughtFee = fee; p.boughtSeason = S.season;
  DS.game.save();
  return { id: p.id, name: p.name };
}"""

ALM_SEED_JS = """() => {
  const S = DS.game.state();
  S.season = 4;
  S.career = [
    { season: 1, division: 2, rank: 20, outcome: '잔류', p: 38, w: 5, d: 4, l: 29, gf: 30, ga: 70, pts: 19 },
    { season: 2, division: 2, rank: 15, outcome: '잔류', p: 38, w: 11, d: 11, l: 16, gf: 46, ga: 55, pts: 44 },
    { season: 3, division: 2, rank: 17, outcome: '잔류', p: 38, w: 10, d: 12, l: 16, gf: 44, ga: 58, pts: 42 }
  ];
  const L = S.long || (S.long = {});
  const mk = (s, rank, gf, ga, pts) => ({ s: s, div: 2, rank: rank, out: '잔류', champ: '', cup: '', cupMe: false,
    cont: '', contMe: false, cwc: '', stars: 0, gf: gf, ga: ga, pts: pts, top: null });
  L.almanac = [mk(2, 20, 30, 70, 19), mk(3, 15, 46, 55, 44), mk(4, 17, 44, 58, 42)];
  delete L.almanacFix177;
  DS.game.save();
  return { season: S.season, n: L.almanac.length };
}"""


def seed_offer(pg):
    """시즌 4 · 감독 3년 만료 오퍼 상태를 게임 상태에 심고 저장한다(오퍼 카드 레이아웃 검수용)."""
    info = pg.evaluate(OFFER_SEED_JS)
    reload_resume(pg)
    return info


def seed_bought(pg, fee):
    """선수 한 명에 '실제 지불 이적료'를 심어 차익 상한을 검수한다(시세 밖 매물을 UI로 만들 수 없어 시드)."""
    info = pg.evaluate(BUY_SEED_JS, fee)
    pg.evaluate("() => { DS.game.save(); }")
    reload_resume(pg)
    return info


def seed_almanac(pg):
    """v176까지의 '한 칸 밀린' 연대기(career 는 정확) 상태를 심어 표시 보정을 검수한다."""
    info = pg.evaluate(ALM_SEED_JS)
    reload_resume(pg)
    return info


def pk_enter(pg):
    """관리자 스킵을 반복해 승부차기 무대까지."""
    for r in range(14):
        to_home(pg)
        if not pg.evaluate("() => !!document.querySelector('[data-act=\\\"adminskip\\\"]')"):
            return False
        try:
            tap(pg, '[data-act="adminskip"]', 10)
        except Exception:
            pass
        for _ in range(24):
            pg.wait_for_timeout(1000)
            if pg.evaluate("() => !!(window.DS && DS.Match && DS.Match.pkOn && DS.Match.pkOn())"):
                return True
            if report_up(pg):
                break
        if report_up(pg):
            pg.click('#modal [data-act="closemodal"]', timeout=4000); pg.wait_for_timeout(700)
    return False


def pk_keep_box(pg):
    """키퍼 차례 — 안내(.pk-help)·[자동 막기]·남은 시간이 겹치지 않는지."""
    for _ in range(45):
        st = pg.evaluate("() => (window.DS && DS.Match && DS.Match.pkState) ? DS.Match.pkState() : null")
        if not st or not st.get('on'):
            return None
        if st.get('phase') == 'keep':
            break
        pg.wait_for_timeout(600)
    return pg.evaluate("""() => {
      const help = document.querySelector('.m-pk .pk-help');
      const btn = document.querySelector('.m-pk [data-pk="kauto"]');
      const tm = document.querySelector('.m-pk .pk-keep-foot span');
      const R = e => e ? e.getBoundingClientRect() : null;
      const h = R(help), b = R(btn), t = R(tm);
      const ov = (a, c) => a && c && !(a.bottom <= c.top + 0.5 || c.bottom <= a.top + 0.5 || a.right <= c.left + 0.5 || c.right <= a.left + 0.5);
      return { help: h ? [Math.round(h.top), Math.round(h.bottom)] : null,
               btn: b ? [Math.round(b.top), Math.round(b.bottom)] : null,
               time: t ? [Math.round(t.top), Math.round(t.bottom)] : null,
               helpBtn: ov(h, b), helpTime: ov(h, t),
               helpVisible: !!h && getComputedStyle(help).display !== 'none',
               ok: !!h && !!b && !!t && !ov(h, b) && !ov(h, t) && getComputedStyle(help).display !== 'none' };
    }""")


def pk_auto_run(pg, steps=100):
    shots = keeps = 0
    t0 = time.time()
    while time.time() - t0 < 130:
        st = pg.evaluate("() => (window.DS && DS.Match && DS.Match.pkState) ? DS.Match.pkState() : null")
        if report_up(pg):
            return {'report': True, 'shots': shots, 'keeps': keeps, 'sec': round(time.time() - t0)}
        if not st or not st.get('on'):
            pg.wait_for_timeout(800)
            if report_up(pg):
                return {'report': True, 'shots': shots, 'keeps': keeps, 'sec': round(time.time() - t0)}
            continue
        ph = st.get('phase')
        if ph == 'aim':
            if tap(pg, '.m-pk .pk-auto', 8):
                shots += 1
        elif ph == 'keep':
            if tap(pg, '.m-pk [data-pk="kauto"]', 8):
                keeps += 1
        pg.wait_for_timeout(650)
    return {'report': report_up(pg), 'shots': shots, 'keeps': keeps, 'sec': round(time.time() - t0)}


def smoney(pg):
    return pg.evaluate("() => { const S=window.DS && DS.game && DS.game.state(); return S ? Math.round(S.money) : -1; }")



def main():
    with sync_playwright() as p:
        b = p.chromium.launch()

        # ── A 버전·캐시 ───────────────────────────────────────────────
        if want('A'):
            idx = open(os.path.join(REPO, 'index.html'), encoding='utf-8').read()
            sw = open(os.path.join(REPO, 'sw.js'), encoding='utf-8').read()
            ck(idx.count('v=177&b=208') >= 270, 'A1 index 쿼리 v=177&b=208', idx.count('v=177&b=208'))
            ck('v=176&b=207' not in idx, 'A2 옛 쿼리 0', idx.count('v=176&b=207'))
            ck('dot-soccer-v177-' in sw, 'A3 sw CACHE v177')
            ck("'./css/v177.css?v=177&b=208'" in sw, 'A4 sw 프리캐시 css/v177.css')
            ck("'./js/i18n/v177-en.js?v=177&b=208'" in sw, 'A5 sw 프리캐시 사전')
            ck(os.path.exists(os.path.join(REPO, 'css/v177.css')), 'A6 css/v177.css 존재')
            for lg in ('en', 'ja', 'zhtw', 'vi', 'es', 'pt'):
                ck(os.path.exists(os.path.join(REPO, 'js/i18n/v177-%s.js' % lg)), 'A7 사전 v177-%s' % lg)
            ck('css/v177.css?v=177&b=208' in idx, 'A8 index 에 v177 css')

        # ── B 문법 ───────────────────────────────────────────────────
        if want('B'):
            ctx = b.new_context()
            pg = ctx.new_page()
            hook(pg)
            pg.goto(BASE + 'index.html' + Q, wait_until='load')
            pg.wait_for_timeout(1200)
            bad = pg.evaluate("""async () => {
              const list = [...document.querySelectorAll('script[src]')].map(s=>s.getAttribute('src')).filter(s=>/^js\\//.test(s));
              const out = [];
              for (const src of list) {
                try { const t = await (await fetch(src)).text(); new Function(t); }
                catch (e) { out.push(src + ': ' + e.message.slice(0,60)); }
              }
              return out;
            }""")
            ck(len(bad) == 0, 'B1 js 문법 오류 0', json.dumps(bad, ensure_ascii=False)[:260])
            ck(ERRS == [] and HERR == [], 'B2 부팅 콘솔/404 0', ERRS[:2] + HERR[:2])
            ctx.close()

        # ── C 창단 3/3 — [뽑기 끝내기] 1클릭 (⑨) + sticky 푸터 배경 (⑦) ──
        if want('C'):
            ctx = b.new_context(viewport={'width': 844, 'height': 390}, locale='ko-KR')
            pg = ctx.new_page(); hook(pg)
            start_to_country(pg)
            pg.click('[data-act="fddone"]', timeout=9000); pg.wait_for_timeout(1100)
            tap(pg, '[data-act="fdmpick"]', 24); pg.wait_for_timeout(1400)
            for _ in range(16):
                if pg.evaluate("() => document.querySelectorAll('.fdd-card').length >= 5"):
                    break
                pg.wait_for_timeout(400)
            for _ in range(8):
                if not tap(pg, '[data-act="fddflip"]:not(.on)', 30):
                    break
                pg.wait_for_timeout(320)
            bg = pg.evaluate("() => { const e=document.querySelector('#m-sec .st-foot'); if(!e) return null; const s=getComputedStyle(e); return { img: s.backgroundImage, col: s.backgroundColor }; }")
            ck(bool(bg) and bg['img'] != 'none' and 'rgba(' not in bg['img'], 'C1 창단 sticky 푸터 배경 불투명(투명 그라데이션 0)', bg)
            shot(pg, 'v177-01-club-sticky')
            before = pg.evaluate("() => ({conf: !!document.querySelector('[data-act=\\\"fddcommit\\\"]'), draft: !!document.querySelector('.fdd-card')})")
            tap(pg, '[data-act="fddraftdone"]', 28); pg.wait_for_timeout(1100)
            step = pg.evaluate("() => ({conf: !!document.querySelector('[data-act=\\\"fddcommit\\\"]'), draft: !!document.querySelector('.fdd-card'), hint: (document.querySelector('#m-sec .st-hint')||{}).textContent||''})")
            ck(step['conf'] or (not step['draft']), 'C2 [뽑기 끝내기] 1클릭 → 다음 단계', '%s → %s' % (before, step))
            shot(pg, 'v177-02-draft-oneclick')
            if step['conf']:
                tap(pg, '[data-act="fddcommit"]', 14); pg.wait_for_timeout(1600)
            ck(pg.evaluate("() => !!(window.DS && DS.game && DS.game.state().secretary && DS.game.state().secretary.draft)"),
               'C3 창단 완료(draft)', '')
            ctx.close()

        # ── D 컨디션 게이트 팝업 — 회복 수단 고정 바 (①) ──────────────
        if want('D'):
            ctx = b.new_context(viewport={'width': 844, 'height': 390}, locale='ko-KR')
            pg = ctx.new_page(); hook(pg)
            start_to_country(pg); found(pg)
            cond = 100
            for r in range(18):
                cond = pg.evaluate("() => window.DS.game.state().condition")
                if cond < 30:
                    break
                to_home(pg)
                try:
                    tap(pg, '[data-act="adminskip"]', 10)
                except Exception:
                    pass
                for _ in range(24):
                    pg.wait_for_timeout(1000)
                    if report_up(pg):
                        break
                if report_up(pg):
                    pg.click('#modal [data-act="closemodal"]', timeout=4000); pg.wait_for_timeout(800)
            cond = pg.evaluate("() => window.DS.game.state().condition")
            ck(cond < 30, 'D1 선발 평균 30 미만 도달(스킵 반복)', cond)
            to_home(pg)
            tap(pg, '[data-act="kickoff"]', 20); pg.wait_for_timeout(1500)
            gate = pg.evaluate("() => { const m=document.getElementById('modal'); return m && m.classList.contains('on') ? m.innerText.slice(0,60) : ''; }")
            ck('컨디션' in (gate or ''), 'D2 킥오프 → 컨디션 팝업', gate)
            boxes = {}
            for act in ('condrotate', 'condrest', 'conddrink', 'condgo'):
                boxes[act] = box(pg, '#modal [data-act="%s"]' % act)
            ck(all(bool(boxes[a]) and boxes[a]['inside'] and boxes[a]['hitBtn'] for a in ('condrotate', 'condrest', 'conddrink')),
               'D3 회복 버튼 3종 화면 안 + 클릭 가능', json.dumps(boxes, ensure_ascii=False)[:320])
            shot(pg, 'v177-03-condition-gate')
            tap(pg, '#modal [data-act="condrest"]', 12); pg.wait_for_timeout(1300)
            cond2 = pg.evaluate("() => window.DS.game.state().condition")
            ck(cond2 > cond, 'D4 [팀 휴식] 실클릭 → 컨디션 상승', '%s → %s' % (cond, cond2))
            shot(pg, 'v177-04-condition-rest')
            ctx.close()

        # ── E 감독 계약 만료 오퍼 카드 (②) ───────────────────────────
        if want('E'):
            ctx = b.new_context(viewport={'width': 844, 'height': 390}, locale='ko-KR')
            pg = ctx.new_page(); hook(pg)
            start_to_country(pg); found(pg)
            to_home(pg)
            seed_offer(pg)
            pg.wait_for_timeout(900)
            open_mgr_room(pg)
            has = pg.evaluate("() => !!document.querySelector('[data-act=\\\"lgoffer\\\"]')")
            ck(has, 'E0 감독실 계약 만료 다시 보기 버튼', '')
            if has:
                tap(pg, '[data-act="lgoffer"]', 12); pg.wait_for_timeout(1200)
                cards = pg.evaluate("""() => [...document.querySelectorAll('#modal .offer-card')].map(c => {
                    const b = c.querySelector('button'); const r = b ? b.getBoundingClientRect() : null;
                    const cs = getComputedStyle(c); const bt = getComputedStyle(c.querySelector('b'));
                    const hit = r ? (function(){ const h=document.elementFromPoint(r.left+r.width/2, Math.min(389, r.top+r.height/2)); let n=h, ok=false; while(n&&n!==document){ if(n.tagName==='BUTTON'){ok=true;break;} n=n.parentNode; } return ok; })() : false;
                    return { bg: cs.backgroundColor + ' ' + cs.backgroundImage.slice(0, 44), bcolor: bt.color,
                             y: r ? Math.round(r.top) : null, inside: r ? (r.top >= 0 && r.bottom <= window.innerHeight + .5) : false, hit: hit }; })""")
                ok = len(cards) >= 3 and all(('rgb(255, 255, 255)' not in c['bg']) and c['bcolor'] not in ('rgb(255, 255, 255)', 'rgb(234, 246, 221)') for c in cards)
                ck(ok, 'E1 오퍼 카드 3장 — 배경 어두운 에메랄드 + 라벨 밝은 글자(흰 배경 0)', json.dumps(cards, ensure_ascii=False)[:400])
                ck(len(cards) >= 3 and all(c['inside'] and c['hit'] for c in cards), 'E2 오퍼 카드 버튼 3장 전부 첫 화면 클릭 가능',
                   json.dumps([{'y': c['y'], 'in': c['inside'], 'hit': c['hit']} for c in cards], ensure_ascii=False))
                shot(pg, 'v177-05-contract-offer')
                mv = pg.evaluate("() => { const bs=[...document.querySelectorAll('#modal .offer-card button')]; const i=bs.findIndex(b=>/이적 수락/.test(b.textContent)); if(i<0) return null; const r=bs[i].getBoundingClientRect(); return {i:i, x:r.left+r.width/2, y:r.top+r.height/2}; }")
                if mv:
                    pg.mouse.click(mv['x'], min(388, mv['y'])); pg.wait_for_timeout(1600)
                    st = pg.evaluate("() => ({ offers: !!DS.game.state().long.offers, chapter: (DS.game.state().long.chapterLog||[]).length, season: DS.game.state().season })")
                    ck(st['offers'] is False, 'E3 [이적 수락 · 새 챕터] 실클릭 → 오퍼 소진·챕터 시작', st)
                    shot(pg, 'v177-06-contract-moved')
            ctx.close()

        # ── F 감독실 [감독 교체] 버튼 (⑥) ────────────────────────────
        if want('F'):
            ctx = b.new_context(viewport={'width': 844, 'height': 390}, locale='ko-KR')
            pg = ctx.new_page(); hook(pg)
            start_to_country(pg); found(pg)
            open_mgr_room(pg)
            b1 = box(pg, '#modal [data-act="mgrmodal"]')
            ck(bool(b1) and b1['inside'] and b1['hitBtn'], 'F1 감독실 [감독 교체] 첫 화면 안 + 클릭 가능', b1)
            shot(pg, 'v177-07-manager-room')
            if b1:
                r = pg.evaluate("() => { const b=document.querySelector('#modal [data-act=\\\"mgrmodal\\\"]'); const r=b.getBoundingClientRect(); return {x:r.left+r.width/2, y:r.top+r.height/2}; }")
                pg.mouse.click(r['x'], r['y']); pg.wait_for_timeout(1200)
                head = pg.evaluate("() => { const m=document.getElementById('modal'); const h=m?m.querySelector('.sheet-head b'):null; return h?h.textContent:''; }")
                ck('감독' in (head or ''), 'F2 [감독 교체] 실클릭 → 감독 시트', head)
                shot(pg, 'v177-08-manager-swap')
            ctx.close()

        # ── G 유소년 — 문구 통일(⑤) + 액션 바 불투명(⑦) ───────────────
        if want('G'):
            ctx = b.new_context(viewport={'width': 844, 'height': 390}, locale='ko-KR')
            pg = ctx.new_page(); hook(pg)
            start_to_country(pg); found(pg)
            open_room(pg, 'club', 'youth')
            txt = pg.evaluate("() => { const m=document.getElementById('modal'); return m ? m.innerText : ''; }")
            has_grad = ('졸업 매각' in txt) and ('이적료를 받습니다' in txt)
            has_early = ('중도 방출' in txt) and ('이적료 없음' in txt)
            ck(has_grad and has_early, 'G1 졸업(이적료 지급) vs 중도 방출(이적료 없음) 문구 구분', {'grad': has_grad, 'early': has_early})
            ck('아카데미 방출 (이적료 없음)' not in txt, 'G2 상충 문구 0', '')
            bg = pg.evaluate("() => { const e=document.querySelector('#modal .youth-acts'); if(!e) return null; const s=getComputedStyle(e); return { img: s.backgroundImage, col: s.backgroundColor }; }")
            ck(bool(bg) and bg['img'] != 'none' and 'rgba(' not in bg['img'], 'G3 유소년 액션 바 배경 불투명(투명 그라데이션 0)', bg)
            acts = box(pg, '.youth-acts')
            ck(bool(acts) and acts['inside'], 'G4 유소년 액션 바 첫 화면 안', acts)
            shot(pg, 'v177-09-youth')
            ctx.close()

        # ── H 다음 경기 '이기면 순위' 한 줄 (④) ──────────────────────
        if want('H'):
            ctx = b.new_context(viewport={'width': 844, 'height': 390}, locale='ko-KR')
            pg = ctx.new_page(); hook(pg)
            start_to_country(pg); found(pg)
            to_home(pg)
            line = pg.evaluate("() => { const e=document.querySelector('.lb-rankchg'); if(!e) return null; const r=e.getBoundingClientRect(); return {txt:e.textContent.trim(), y:Math.round(r.top), inside:(r.top>=0&&r.bottom<=window.innerHeight+.5)}; }")
            ck(bool(line) and ('이기면' in (line['txt'] or '')) and line['inside'], 'H1 홈 카드에 이기면 순위 한 줄', line)
            shot(pg, 'v177-10-rank-line')
            chk = pg.evaluate("""() => { const S=DS.game.state(); const me=S.table.find(r=>r.id==='me');
                const rows=S.table.slice().sort((a,b)=> (b.pts-a.pts) || ((b.gf-b.ga)-(a.gf-a.ga)) || (b.gf-a.gf));
                const cur=rows.findIndex(r=>r.id==='me')+1; const np=me.pts+3;
                const better=rows.filter(r=>r.id!=='me' && r.pts>np).length;
                return {cur:cur, best:better+1, pts:np, n:rows.length, hook: DS.game.v177.rankIfWin()}; }""")
            ck(('최대 %d위' % chk['best']) in (line['txt'] or '') or ('%d위 유지' % chk['cur']) in (line['txt'] or ''),
               'H2 순위 계산 = 실제 승점·정렬 기준', '%s / %s' % ({'cur': chk['cur'], 'best': chk['best'], 'hook': chk['hook']}, line['txt']))
            ctx.close()

        # ── I 할인 영입 차익 차단 — 내놓기·빅클럽 오퍼 (③) ─────────────
        if want('I'):
            ctx = b.new_context(viewport={'width': 844, 'height': 390}, locale='ko-KR')
            pg = ctx.new_page(); hook(pg)
            start_to_country(pg); found(pg)
            to_home(pg)
            info = seed_bought(pg, 1000)
            ck(bool(info), 'I0 영입가 1,000 선수 시드', info)
            pg.wait_for_timeout(800)
            f = pg.evaluate("() => { const S=DS.game.state(); const p=S.squad.find(x=>x.boughtFee===1000); return p ? DS.game.v177.feesOf(p.id) : null; }")
            ck(bool(f) and f['offer'] <= 1000 and f['list'] <= 1000 and f['release'] <= 1000,
               'I1 빅클럽 오퍼·내놓기·방출 회수 모두 영입가(1,000) 이하', f)
            open_room(pg, 'shop', 'out')
            sel = '#modal [data-act="list"][data-id="%s"]' % info['id']
            pg.evaluate('''(sel) => { const b=document.querySelector(sel); if(b) b.scrollIntoView({block:'center'}); }''', sel)
            pg.wait_for_timeout(400)
            tool = pg.evaluate('''(sel) => { const b=document.querySelector(sel); if(!b) return null;
                const r=b.getBoundingClientRect();
                const h=document.elementFromPoint(r.left+r.width/2, Math.min(389, r.top+r.height/2));
                let n=h, ok=false; while(n&&n!==document){ if(n.tagName==='BUTTON'){ok=true;break;} n=n.parentNode; }
                return { title: b.getAttribute('title'), y: Math.round(r.top), hit: ok }; }''', sel)
            ck(bool(tool) and (('1,000' in (tool['title'] or '')) or ('900' in (tool['title'] or ''))),
               'I2 [내놓기] 툴팁 가격 = 영입가 상한(1,000)', tool)
            ck(bool(tool) and tool['hit'], 'I3 방출·계약 창구 [내놓기] 클릭 가능', tool)
            shot(pg, 'v177-11-list-cap')
            ctx.close()

        # ── J 명예의 전당 연대기 시즌 번호 (⑪) ────────────────────────
        if want('J'):
            ctx = b.new_context(viewport={'width': 844, 'height': 390}, locale='ko-KR')
            pg = ctx.new_page(); hook(pg)
            start_to_country(pg); found(pg)
            to_home(pg)
            seed_almanac(pg)
            pg.wait_for_timeout(700)
            open_room(pg, 'club', 'hof')
            rows = pg.evaluate("() => [...document.querySelectorAll('#modal .lg-row .s')].map(e=>e.textContent.trim()).slice(0,6)")
            ck(rows[:3] == ['S3', 'S2', 'S1'], 'J1 연대기 시즌 번호 = 실제 시즌(최신 S3·S2·S1)', rows)
            ck('S4' not in rows, 'J2 한 칸 밀린 S4 표시 0', rows)
            shot(pg, 'v177-12-almanac')
            ctx.close()

        # ── K 승부차기 — [자동 슛]/[자동 막기] 완주 (⑫) + 키퍼 안내 겹침 (⑧) ──
        if want('K'):
            ctx = b.new_context(viewport={'width': 844, 'height': 390}, locale='ko-KR')
            pg = ctx.new_page(); hook(pg)
            start_to_country(pg); found(pg)
            got = pk_enter(pg)
            ck(got, 'K1 승부차기 무대 도달', '')
            if got:
                keep = pk_keep_box(pg)
                ck(bool(keep) and keep['ok'], 'K2 키퍼 차례 안내·[자동 막기]·남은 시간 겹침 0', keep)
                shot(pg, 'v177-13-pk-keep')
                res = pk_auto_run(pg)
                ck(res['report'], 'K3 [자동 슛]·[자동 막기]로 PK 완주 → 결과서', res)
                shot(pg, 'v177-14-pk-result')
            ctx.close()

        # ── L 영어 모드 — 로마자 음차 잔존 (⑩) ────────────────────────
        if want('L'):
            ctx = b.new_context(viewport={'width': 844, 'height': 390}, locale='en-US')
            pg = ctx.new_page(); hook(pg)
            start_to_country(pg, en=True); found(pg)
            pg.wait_for_timeout(700)
            miss = pg.evaluate("() => JSON.parse(JSON.stringify(DS.I18N.misses||{}))")
            bad = [k for k in miss if not re.match(r'^[가-힣]{2,4}( [\d.]+%?| \([\d.]+\))?$', k)]
            ck(len(bad) == 0, 'L1 영어 홈 — 번역 안 된 문장 0(고유명 제외)', bad[:10])
            shot(pg, 'v177-15-en-home')
            pg.evaluate("() => { DS.I18N.misses = {}; }")
            to_home(pg)
            tap(pg, '[data-act="adminskip"]', 10)
            for _ in range(25):
                pg.wait_for_timeout(1000)
                if report_up(pg):
                    break
            # 결과서만 다시 열어(로비 '상세 결과서') 그 시트 안 문구만 계측한다 —
            # 경기 중 중계 문장은 별도 영역이라 여기서 제외된다.
            pg.wait_for_timeout(600)
            try:
                pg.click('#modal [data-act="closemodal"]', timeout=3000)
            except Exception:
                pass
            pg.wait_for_timeout(900)
            to_home(pg)
            opened = pg.evaluate("() => !!document.querySelector('[data-act=\"report\"]')")
            pg.evaluate("() => { DS.I18N.misses = {}; }")
            if opened:
                pg.evaluate("() => { const b=document.querySelector('[data-act=\"report\"]'); if(b) { b.scrollIntoView({block:'center'}); b.click(); } }")
                pg.wait_for_timeout(1600)
            ck(opened and report_up(pg), 'L2a 결과서 다시 열기(상세 결과서)', opened)
            miss2 = pg.evaluate("() => JSON.parse(JSON.stringify(DS.I18N.misses||{}))")
            bad2 = [k for k in miss2 if not re.match(r'^[가-힣]{2,4}( [\d.]+%?| \([\d.]+\))?$', k)]
            ck(len(bad2) == 0, 'L2 영어 결과서 — 번역 안 된 문장 0', bad2[:10])
            shot(pg, 'v177-16-en-result')
            ctx.close()

        ck(len(ERRS) == 0 and len(HERR) == 0, 'Z 콘솔 오류 0 · 404 0', ERRS[:2] + HERR[:2])
        print('\n==== %d PASS / %d FAIL ====' % (sum(1 for r in RES if r[1]), sum(1 for r in RES if not r[1])))
        b.close()


if __name__ == '__main__':
    main()
