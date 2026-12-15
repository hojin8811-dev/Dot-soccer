#!/usr/bin/env python3
"""v179 탐침 — 수정 전 상태를 844×390 실클릭으로 재현하고 수치를 잰다.

  DS_ONLY=P1 python3 scripts/v179_probe.py     (P1 협상 도장 / P2EN 영어 결산 / P3 유소년 카드)
  DS_ONLY=ROT  ...  (로테이션 적성)   DS_ONLY=GRAD ... (졸업 시점)
"""
import os, sys, re, json, functools, http.server, socketserver, threading
os.environ.setdefault('LD_LIBRARY_PATH', '/workspace/.libs/root/usr/lib/x86_64-linux-gnu:/workspace/.libs/root/lib/x86_64-linux-gnu')
from playwright.sync_api import sync_playwright

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PORT = int(os.environ.get('DS_PORT', '9671'))
ONLY = [s for s in os.environ.get('DS_ONLY', '').split(',') if s]
OUT = os.environ.get('OUT', '/workspace/downloads/v179/probe')
os.makedirs(OUT, exist_ok=True)
BASE = 'http://127.0.0.1:%d/' % PORT
SAVE_KEY = 'dot-soccer-v3-save'
RES = []

BOX_JS = '(sel) => { const e=document.querySelector(sel); if(!e) return null; const r=e.getBoundingClientRect(); return {x:r.left,y:r.top,w:r.width,h:r.height,b:r.bottom}; }'


def want(s):
    return (not ONLY) or (s in ONLY)


def say(tag, v):
    RES.append((tag, v))
    print(tag + ': ' + (v if isinstance(v, str) else json.dumps(v, ensure_ascii=False))[:1500], flush=True)


class H(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a):
        pass


socketserver.TCPServer.allow_reuse_address = True
srv = socketserver.TCPServer(('127.0.0.1', PORT), functools.partial(H, directory=REPO))
threading.Thread(target=srv.serve_forever, daemon=True).start()


def title_up(pg):
    return pg.evaluate("()=>{const t=document.getElementById('title-splash'); return !!(t && !t.classList.contains('ts-gone') && getComputedStyle(t).display!=='none' && t.getBoundingClientRect().height>40);}")


def opening_up(pg):
    return pg.evaluate("()=>{const o=document.getElementById('opening'); return !!(o&&o.classList.contains('on'));}")


def dismiss(pg, w=844, h=390, rounds=10):
    for _ in range(rounds):
        if pg.evaluate("()=>{const s=document.getElementById('m-sec'); return !!(s&&s.classList.contains('on'));}"):
            done = False
            for sel in ('#m-sec [data-act="sectskip"]', '#m-sec [data-act="secclose"]'):
                try:
                    pg.click(sel, timeout=1200); done = True; break
                except Exception:
                    continue
            if not done:
                pg.mouse.click(w - 24, h - 15)
            pg.wait_for_timeout(550); continue
        if opening_up(pg):
            try:
                pg.click('#op-skip', timeout=1600)
            except Exception:
                pass
            pg.wait_for_timeout(600); continue
        if title_up(pg):
            pg.mouse.click(w // 2, int(h * 0.45)); pg.wait_for_timeout(900); continue
        if pg.evaluate("()=>{const m=document.getElementById('modal'); return !!(m&&m.classList.contains('on'));}"):
            if pg.is_visible('#modal [data-act="closemodal"]'):
                pg.click('#modal [data-act="closemodal"]')
            else:
                pg.keyboard.press('Escape')
            pg.wait_for_timeout(500); continue
        break


def found(pg, en=False):
    pg.goto(BASE + 'index.html?admin=1', wait_until='load')
    pg.wait_for_timeout(1700)
    want_lang = 'en' if en else 'ko'
    try:
        pg.click('.ia-btn', timeout=5000); pg.wait_for_timeout(450)
        pg.click('[data-ialang="%s"]' % want_lang, timeout=3000); pg.wait_for_timeout(800)
    except Exception:
        pass
    pg.click('#title-start', timeout=6000); pg.wait_for_timeout(1200)
    pg.click('[data-act="fdcountry"].on, [data-act="fdcountry"][data-c="KR"]', timeout=9000); pg.wait_for_timeout(950)
    pg.click('[data-act="fddone"]', timeout=9000); pg.wait_for_timeout(950)
    pg.click('[data-act="fdmgrlater"]', timeout=9000); pg.wait_for_timeout(1150)
    for _ in range(6):
        if not pg.evaluate("()=>document.querySelectorAll('[data-act=\"fddflip\"]:not(.on)').length"):
            break
        pg.click('[data-act="fddflip"]:not(.on)', timeout=6000); pg.wait_for_timeout(240)
    pg.click('[data-act="fddraftdone"]', timeout=8000); pg.wait_for_timeout(800)
    try:
        pg.click('[data-act="fddcommit"]', timeout=5000)
    except Exception:
        pass
    pg.wait_for_timeout(1600)
    dismiss(pg)


def tab(pg, name):
    pg.evaluate("(t)=>{const b=document.querySelector('#tabbar [data-tab=\"'+t+'\"]'); if(b) b.click();}", name)
    pg.wait_for_timeout(800)


def tap(pg, sel, dy=20):
    bb = pg.evaluate(BOX_JS, sel)
    if not bb:
        return False
    y = min(388, bb['y'] + min(dy, max(6, bb['h'] / 2)))
    pg.mouse.click(bb['x'] + bb['w'] / 2, y)
    return True


def click_vis(pg, sel):
    """화면 안에 보이는 첫 요소를 실제 마우스로 누른다(밖이면 가운데로 스크롤)."""
    xy = pg.evaluate("""(s)=>{
      const list=[...document.querySelectorAll(s)];
      for(const e of list){const r=e.getBoundingClientRect();
        if(r.width>4&&r.height>4&&r.top>=0&&r.bottom<=390){return {x:r.left+r.width/2,y:r.top+r.height/2,scrolled:false};}}
      const e=list[0]; if(!e) return null;
      e.scrollIntoView({block:'center'});
      const r=e.getBoundingClientRect();
      return {x:r.left+r.width/2,y:r.top+r.height/2,scrolled:true};
    }""", sel)
    if not xy:
        return False
    pg.wait_for_timeout(260)
    if xy['scrolled']:
        xy = pg.evaluate("""(s)=>{const e=document.querySelector(s); if(!e) return null; const r=e.getBoundingClientRect(); return {x:r.left+r.width/2,y:Math.min(388,Math.max(4,r.top+r.height/2))};}""", sel)
        if not xy:
            return False
    pg.mouse.click(xy['x'], xy['y'])
    return True


def open_hub(pg, zone, key, tabname=None):
    tab(pg, tabname or ('club' if zone == 'club' else ('smatch' if zone == 'smatch' else 'shop')))
    pg.wait_for_timeout(300)
    for _ in range(4):
        if pg.evaluate(BOX_JS, '[data-hub="%s:%s"]' % (zone, key)):
            break
        pg.wait_for_timeout(400)
    tap(pg, '[data-hub="%s:%s"]' % (zone, key), 18)
    pg.wait_for_timeout(1250)


def close_modal(pg, rounds=4):
    for _ in range(rounds):
        if not pg.evaluate("()=>{const m=document.getElementById('modal'); return !!(m&&m.classList.contains('on'));}"):
            return
        done = False
        for sel in ('#modal [data-act="closemodal"]', '#modal .sheet-x'):
            try:
                pg.click(sel, timeout=800); done = True; break
            except Exception:
                continue
        if not done:
            pg.keyboard.press('Escape')
        pg.wait_for_timeout(420)


def shot(pg, name):
    pg.screenshot(path=os.path.join(OUT, name + '.png'))


HIT_JS = """(sel) => {
  const e = document.querySelector(sel);
  if (!e) return null;
  const r = e.getBoundingClientRect();
  const cx = r.left + Math.min(r.width - 2, Math.max(2, r.width / 2));
  const cy = Math.min(389, Math.max(2, r.top + r.height / 2));
  const hit = document.elementFromPoint(cx, cy);
  let node = hit, isBtn = false;
  while (node && node !== document) { if (node.tagName === 'BUTTON' || (node.getAttribute && node.getAttribute('data-act'))) { isBtn = true; break; } node = node.parentNode; }
  return { y: Math.round(r.top), b: Math.round(r.bottom), inside: r.top >= 0 && r.bottom <= 390.5 && r.width > 4, hitBtn: isBtn,
           hit: hit ? hit.tagName + '.' + String(hit.className || '').slice(0, 30) : null };
}"""


def hit(pg, sel):
    return pg.evaluate(HIT_JS, sel)


def txt(pg):
    return pg.evaluate("()=>{const m=document.getElementById('modal'); return m?m.innerText.replace(/\\s+/g,' '):'';}")


# ── P1: 협상 시트 도장/제안 버튼 기하 ─────────────────────────────
def sec_P1(pg):
    found(pg)
    open_hub(pg, 'shop', 'nego')
    ok = click_vis(pg, '#modal [data-act="sign"]')
    say('P1.영입클릭', ok)
    pg.wait_for_timeout(1400)
    full = pg.evaluate("()=>!!document.querySelector('#modal [data-act=\"releasefor\"]')")
    say('P1.정원가득', full)
    if full:
        click_vis(pg, '#modal [data-act="releasefor"]')
        pg.wait_for_timeout(1500)
    g0 = hit(pg, '#modal [data-act="negooffer"]')
    say('P1.제안버튼', g0)
    shot(pg, 'p1-offer')
    # 밀당 끝까지
    try:
        pg.click('#modal [data-act="negooffer"]', timeout=5000)
    except Exception:
        # 화면 밖이면 스크롤로 눌러 진행(수정 전 상태 기록용)
        pg.evaluate("()=>{const b=document.querySelector('#modal [data-act=\"negooffer\"]'); if(b) b.scrollIntoView({block:'center'});}")
        pg.wait_for_timeout(300)
        try:
            pg.click('#modal [data-act="negooffer"]', timeout=4000)
        except Exception:
            pass
    pg.wait_for_timeout(1100)
    for _ in range(8):
        st = pg.evaluate("()=>{const n=document.querySelector('#modal .nego'); return n?n.getAttribute('data-stage'):null;}")
        if st != 'counter':
            break
        lbl = pg.evaluate("()=>{const b=document.querySelector('#modal [data-act=\"negocounter\"]'); return b?b.innerText.trim():null;}")
        g = hit(pg, '#modal [data-act="negocounter"]')
        say('P1.밀당버튼[%s]' % lbl, g)
        if lbl and '도장' in lbl:
            shot(pg, 'p1-stamp-cta')
            break
        try:
            pg.click('#modal [data-act="negocounter"]', timeout=4000)
        except Exception:
            pg.evaluate("()=>{const b=document.querySelector('#modal [data-act=\"negocounter\"]'); if(b) b.scrollIntoView({block:'center'});}")
            pg.wait_for_timeout(300)
            try:
                pg.click('#modal [data-act="negocounter"]', timeout=4000)
            except Exception:
                pass
        pg.wait_for_timeout(1000)
    say('P1.시트본문스크롤', pg.evaluate("()=>{const b=document.querySelector('#modal .sheet-body'); return b?Math.round(b.scrollTop):null;}"))


# ── P2EN: 영어 시즌 결산 ─────────────────────────────────────────
def end_season(pg):
    pg.evaluate("()=>{for(let i=0;i<45;i++){ if(!DS.game.state()||DS.game.state().seasonOver) break; DS.game.simRound(); }}")
    pg.wait_for_timeout(900)


def sec_P2EN(pg):
    found(pg, en=True)
    pg.wait_for_timeout(500)
    say('P2EN.lang', pg.evaluate("()=>DS.I18N.lang"))
    try:
        pg.evaluate("()=>{window.DS.I18N.misses={};}")
    except Exception:
        pass
    end_season(pg)
    pg.wait_for_timeout(2200)
    dismiss(pg)
    tab(pg, 'home')
    pg.wait_for_timeout(700)
    ok = pg.evaluate("()=>!!document.querySelector('#screen-home [data-act=\"seasonreview\"]')")
    say('P2EN.결산버튼', ok)
    if ok:
        pg.evaluate("()=>{const b=document.querySelector('#screen-home [data-act=\"seasonreview\"]'); b.click();}")
        pg.wait_for_timeout(1400)
        # 시상식 1단계가 먼저 뜨면 [구단 결산 보기]
        if pg.evaluate("()=>!!document.querySelector('#modal [data-act=\"awtoreview\"]')"):
            pg.evaluate("()=>{document.querySelector('#modal [data-act=\"awtoreview\"]').click();}")
            pg.wait_for_timeout(1500)
    t = txt(pg)
    say('P2EN.결산텍스트', t[:4000])
    say('P2EN.misses', pg.evaluate("()=>Object.keys(window.DS.I18N.misses||{})"))
    shot(pg, 'p2en-review')


# ── P3: 유소년 카드 잠재값 · 액션 바 ───────────────────────────────
def sec_P3(pg):
    found(pg)
    open_hub(pg, 'club', 'youth')
    geo = pg.evaluate("""()=>{
      const bar=document.querySelector('#modal .youth-acts');
      const card=document.querySelector('#modal .youth-card');
      const body=document.querySelector('#modal .sheet-body');
      const pots=[...document.querySelectorAll('#modal .yth .pot')].map(e=>{const r=e.getBoundingClientRect(); return {y:Math.round(r.top),b:Math.round(r.bottom)};});
      const mats=[...document.querySelectorAll('#modal .yth .yth-mat')].map(e=>{const r=e.getBoundingClientRect(); return {y:Math.round(r.top),b:Math.round(r.bottom)};});
      return {bar: bar?{y:Math.round(bar.getBoundingClientRect().top),b:Math.round(bar.getBoundingClientRect().bottom)}:null,
              card: card?{y:Math.round(card.getBoundingClientRect().top),b:Math.round(card.getBoundingClientRect().bottom),padBot:getComputedStyle(card).paddingBottom}:null,
              bodyScroll: body?{h:body.clientHeight, sh:body.scrollHeight, top:body.scrollTop}:null, pots:pots, mats:mats};
    }""")
    say('P3.첫화면', geo)
    say('P3.카드내부', pg.evaluate("""()=>{
      const box=(s)=>{const e=document.querySelector(s); if(!e) return null; const r=e.getBoundingClientRect(); const cs=getComputedStyle(e); return {y:Math.round(r.top),b:Math.round(r.bottom),h:Math.round(r.height),pad:cs.padding,gap:cs.gap,fs:cs.fontSize};};
      const o={};
      for(const s of ['#modal .youth-grid','#modal .yth','#modal .yth .ph','#modal .yth .nm','#modal .yth .mt','#modal .yth .pot','#modal .yth .yth-mat']) o[s]=box(s);
      const mx=(s)=>{const e=document.querySelector(s); if(!e) return null; const c=getComputedStyle(e); return {m:c.margin, p:c.padding, lh:c.lineHeight, disp:c.display};};
      o['.pot.style']=mx('#modal .yth .pot'); o['.pot.stars']=mx('#modal .yth .pot .stars');
      o['.mt.style']=mx('#modal .yth .mt'); o['.mt.chip']=mx('#modal .yth .mt .chip');
      o['.yth.style']=mx('#modal .yth');
      return o;
    }"""))
    shot(pg, 'p3-youth-first')
    pg.evaluate("()=>{const b=document.querySelector('#modal .sheet-body'); if(b) b.scrollTop=9999;}")
    pg.wait_for_timeout(400)
    geo2 = pg.evaluate("""()=>{
      const bar=document.querySelector('#modal .youth-acts');
      const pots=[...document.querySelectorAll('#modal .yth .pot')].map(e=>{const r=e.getBoundingClientRect(); return {y:Math.round(r.top),b:Math.round(r.bottom)};});
      const body=document.querySelector('#modal .sheet-body');
      return {bar: bar?{y:Math.round(bar.getBoundingClientRect().top),b:Math.round(bar.getBoundingClientRect().bottom)}:null,
              bodyScroll: body?{h:body.clientHeight, sh:body.scrollHeight, top:Math.round(body.scrollTop)}:null, pots:pots};
    }""")
    say('P3.끝까지스크롤', geo2)
    shot(pg, 'p3-youth-scrolled')


# ── ROT: 컨디션 게이트 벤치 로테이션 ───────────────────────────────
def apt_now(pg):
    return pg.evaluate("""()=>{
      const f=DS.FORMATIONS[DS.game.state().formation]; const S=DS.game.state();
      const out=[];
      for(let i=0;i<f.slots.length;i++){
        const id=S.lineup[i]; const p=DS.game.state().squad.find(x=>x.id===id); if(!p) continue;
        const ap=DS.aptPenalty(p, f.slots[i].pos);
        out.push({slot:f.slots[i].pos, name:p.name, pos:p.pos, apt:ap.apt, tier:ap.tier});
      }
      const bad=out.filter(o=>o.tier>=3).length, near=out.filter(o=>o.tier===2).length;
      return {bad:bad, near:near, rows:out, power:Math.round(DS.game.teamPower?DS.game.teamPower():0)};
    }""")


def save_read(pg):
    pg.goto(BASE + 'privacy.html', wait_until='load'); pg.wait_for_timeout(350)
    return pg.evaluate("(k)=>{const s=localStorage.getItem(k); return s?JSON.parse(s):null;}", SAVE_KEY)


def save_write(pg, sv):
    pg.evaluate("([k,o])=>{localStorage.setItem(k, JSON.stringify(o));}", [SAVE_KEY, sv])


def reload_game(pg):
    pg.goto(BASE + 'index.html?admin=1', wait_until='load'); pg.wait_for_timeout(2100)
    dismiss(pg)


def sec_ROT(pg):
    found(pg)
    open_hub(pg, 'club', 'youth')
    close_modal(pg)
    for r in range(3):
        sv = save_read(pg)
        ids = sv.get('lineup') or []
        for p in sv['squad']:
            if p['id'] in ids:
                p['cond'] = 12
        save_write(pg, sv)
        reload_game(pg)
        say('ROT.전%d' % r, apt_now(pg))
        tab(pg, 'home')
        pg.wait_for_timeout(500)
        pg.evaluate("()=>{const b=document.querySelector('#screen-home [data-act=\"kickoff\"]'); if(b) b.scrollIntoView({block:'center'});}")
        pg.wait_for_timeout(300)
        tap(pg, '#screen-home [data-act="kickoff"]', 14)
        pg.wait_for_timeout(1300)
        gate = pg.evaluate("()=>!!document.querySelector('#modal [data-act=\"condrotate\"]')")
        say('ROT.게이트%d' % r, gate)
        say('ROT.상태%d' % r, pg.evaluate("()=>({cond:DS.game.state().condition, body:String(document.body.className).slice(0,80), modal:(document.getElementById('modal').innerText||'').replace(/\\s+/g,' ').slice(0,140)})"))
        if not gate:
            say('ROT.시트', txt(pg)[:200])
            break
        for k in range(2):
            pg.evaluate("()=>{const b=document.querySelector('#modal [data-act=\"condrotate\"]'); if(b) b.click();}")
            pg.wait_for_timeout(900)
        say('ROT.후%d' % r, apt_now(pg))
    shot(pg, 'rot-gate')


def apt_now(pg):
    return pg.evaluate("""()=>{
      const S=DS.game.state(), f=DS.FORMATIONS[S.formation], out=[];
      for(let i=0;i<f.slots.length;i++){
        const p=S.squad.find(x=>x.id===S.lineup[i]); if(!p) continue;
        const ap=DS.aptPenalty(p, f.slots[i].pos);
        out.push({slot:f.slots[i].pos, pos:p.pos, apt:ap.apt, tier:ap.tier, cond:p.cond});
      }
      return {bad:out.filter(o=>o.tier>=3).length, near:out.filter(o=>o.tier===2).length,
              power:Math.round(DS.game.teamPower?DS.game.teamPower():0), rows:out};
    }""")


def open_review(pg):
    tab(pg, 'home')
    pg.wait_for_timeout(700)
    if not pg.evaluate("()=>!!document.querySelector('#screen-home [data-act=\"seasonreview\"]')"):
        return False
    pg.evaluate("()=>{document.querySelector('#screen-home [data-act=\"seasonreview\"]').click();}")
    pg.wait_for_timeout(1500)
    if pg.evaluate("()=>!!document.querySelector('#modal [data-act=\"awtoreview\"]')"):
        pg.evaluate("()=>{document.querySelector('#modal [data-act=\"awtoreview\"]').click();}")
        pg.wait_for_timeout(1500)
    return True


def sec_GRAD(pg):
    found(pg)
    open_hub(pg, 'club', 'youth')
    close_modal(pg)
    sv = save_read(pg)
    n = 0
    for p in sv['youth']['intake']:
        if n < 2:
            p['age'] = 20
            n += 1
    save_write(pg, sv)
    reload_game(pg)
    say('GRAD.셋업', pg.evaluate("()=>DS.game.state().youth.intake.map(p=>[p.name,p.age])"))
    end_season(pg)
    pg.wait_for_timeout(2000)
    dismiss(pg)
    ok = open_review(pg)
    say('GRAD.결산열림', ok)
    say('GRAD.결산텍스트', txt(pg)[:160])
    for _ in range(3):
        if pg.evaluate("()=>!!document.querySelector('#modal.on [data-act=\"newseason\"]')"):
            pg.evaluate("()=>{document.querySelector('#modal [data-act=\"newseason\"]').click();}")
            pg.wait_for_timeout(1800)
        else:
            break
    pg.wait_for_timeout(2200)
    say('GRAD.시즌', pg.evaluate("()=>DS.game.state().season"))
    say('GRAD.아카데미', pg.evaluate("()=>DS.game.state().youth.intake.map(p=>[p.name,p.age])"))
    say('GRAD.대기', pg.evaluate("()=>(DS.game.state().youth.gradAsk||[]).map(p=>[p.name,p.age])"))
    say('GRAD.시트', pg.evaluate("()=>{const m=document.getElementById('modal'); return m&&m.classList.contains('on')?m.innerText.replace(/\\s+/g,' ').slice(0,220):'';}"))
    shot(pg, 'grad-after-season')


SECTIONS = [('P1', sec_P1), ('P2EN', sec_P2EN), ('P3', sec_P3), ('ROT', sec_ROT), ('GRAD', sec_GRAD)]


def main():
    import contextlib
    out = open('/workspace/v179_probe.log', 'w', encoding='utf-8')
    with contextlib.redirect_stdout(out):
        with sync_playwright() as pw:
            b = pw.chromium.launch()
            for key, fn in SECTIONS:
                if not want(key):
                    continue
                ctx = b.new_context(viewport={'width': 844, 'height': 390}, device_scale_factor=2)
                pg = ctx.new_page()
                errs = []
                pg.on('pageerror', lambda e: errs.append('pageerror: ' + str(e)[:200]))
                try:
                    fn(pg)
                except Exception as e:
                    say(key + '.예외', str(e)[:300])
                say(key + '.콘솔오류', errs)
                ctx.close()
            b.close()
    out.close()


if __name__ == '__main__':
    main()
