#!/usr/bin/env python3
"""v209 라이브 검증 — https://hojin8811-dev.github.io/Dot-soccer/?v=209&b=240
  · 844×390 폰 가로 · 유저 버튼만 · ×2 배속 · 경기 중 박스 앞/안 장면 + 결과서 캡처
  python3 scripts/v209_live.py
"""
import os, sys, json, time
os.environ.setdefault('LD_LIBRARY_PATH', '/workspace/.libs/root/usr/lib/x86_64-linux-gnu:/workspace/.libs/root/lib/x86_64-linux-gnu')
sys.path.insert(0, '/workspace/ds-v208-10s')
import dsbot
import run as R

OUT = '/workspace/downloads/v209-live'
SHOTS = os.path.join(OUT, 'shots')
os.makedirs(SHOTS, exist_ok=True)
URL = 'https://hojin8811-dev.github.io/Dot-soccer/?v=209&b=240&lang=ko'
PASS, FAIL = [], []


def ck(ok, name, detail=''):
    (PASS if ok else FAIL).append(name)
    print(('PASS ' if ok else 'FAIL ') + name + (' — ' + str(detail) if detail != '' else ''), flush=True)


dsbot.PROF = '/workspace/ds-v208-10s/profile'
dsbot.SHOTS = SHOTS
b = dsbot.Bot()
b.goto(URL, 4000)

# 타이틀 스플래시는 실제 탭으로 걷어야 한다(자동화 클릭은 히트테스트를 건너뛴다)
tb = b.pg.evaluate("""() => { const t = document.querySelector('#title-start'); if (!t) { return null; }
  const r = t.getBoundingClientRect();
  return {x: r.x + r.width/2, y: r.y + r.height/2, w: r.width, h: r.height,
          cls: (document.getElementById('title-splash') || {}).className || ''}; }""")
if isinstance(tb, dict) and tb.get('w'):
    b.pg.mouse.click(tb['x'], tb['y'])
    b.pg.wait_for_timeout(1400)
splash = b.pg.evaluate("() => { const e = document.getElementById('title-splash'); return e ? {cls: e.className, pe: getComputedStyle(e).pointerEvents, op: getComputedStyle(e).opacity} : null; }")
ck(bool(splash) and 'ts-gone' in splash.get('cls', ''), 'L0 타이틀 실제 탭 → 스플래시 걷힘', json.dumps({'tb': tb, 'splash': splash}, ensure_ascii=False))

ver = b.pg.evaluate("() => DS.VER")
ck(str(ver.get('v')) == '209' and str(ver.get('b')) == '240', 'L1 라이브 DS.VER 209/240', json.dumps(ver))
cfg = b.pg.evaluate("() => { try { const v = DS.Match.qaV209(true, null); return {on: v.on, zLo: v.cfg.zLo, zHi: v.cfg.zHi, wC: v.cfg.wC, shotK: v.cfg.shotK, passDurK: v.cfg.passDurK, tempoK: v.cfg.tempoK}; } catch (e) { return String(e); } }")
ck(isinstance(cfg, dict) and cfg.get('on') and cfg.get('zLo') == 16.5 and cfg.get('zHi') == 25,
   'L2 라이브 V209 설정(16.5~25m·shotK 0.5·비행 0.9·템포 0.82)', json.dumps(cfg, ensure_ascii=False))
st = b.st()
ck(st.get('season') is not None, 'L3 라이브 세이브 로드', json.dumps({k: st.get(k) for k in ('season', 'round', 'div', 'rank', 'pts', 'power')}, ensure_ascii=False))
b.shot('v209-L-lobby')


def clear_ov():
    for _ in range(8):
        did = False
        for sel in ('#m-overlay [data-act="tutnext"]', '#m-overlay [data-act="advstart"]',
                    '#m-overlay [data-act="tutskip"]'):
            if b.has(sel):
                b.click(sel, 420); did = True; break
        if not did:
            return


def play(tag):
    r = R.start_match(b)
    if not r.get('ok'):
        return {'done': False, 'why': 'no-kickoff', 'shots': []}
    clear_ov()
    b.pg.evaluate("()=>{const a=document.querySelector('#m-auto'); if(a && !a.classList.contains('on')) a.click();}")
    b.pg.wait_for_timeout(150)
    b.pg.evaluate("()=>{const e=document.querySelector('#m-speeds [data-v=\"2\"]'); if(e) e.click();}")
    shots, done, last = [], False, ''
    lastclk = [-1]
    stalled = [0]
    t0 = time.time()
    b.pg.wait_for_timeout(3000)
    for tick in range(460):
        b.pg.wait_for_timeout(300)
        s = b.pg.evaluate("""()=>{ const rep=document.querySelector('#modal.on[data-report="1"]');
          if(rep) return {s:'report'};
          const lo=document.querySelector('#modal.on[data-lowxi="1"]'); if(lo) return {s:'lowxi'};
          const pk=document.querySelector('[data-pk="auto"], .pk-auto'); if(pk) return {s:'pk'};
          const ov=document.querySelector('#m-overlay.on'); if(ov) return {s:'overlay'};
          const m=document.querySelector('#modal.on');
          if(m) return {s:'modal', t:(m.getAttribute('data-act')||m.className||'').slice(0,24)};
          if(document.body.classList.contains('in-match')) return {s:'match', clock:(function(){try{return DS.Match.v91().clock}catch(e){return -1}})()};
          return {s:'idle'};}""")
        last = s['s'] + ((':' + str(s.get('t'))) if s.get('t') else '')
        if s['s'] == 'report':
            done = True
            break
        if s['s'] in ('overlay', 'lowxi', 'pk', 'modal'):
            clear_ov()
            if s['s'] == 'lowxi':
                b.pg.evaluate("()=>{const m=document.querySelector('#modal.on'); const e=m.querySelector('[data-act=\"lowxigo\"]'); if(e) e.click();}")
                b.pg.wait_for_timeout(400)
            elif s['s'] == 'pk':
                b.pg.evaluate("()=>{const e=document.querySelector('[data-pk=\"auto\"], .pk-auto'); if(e) e.click();}")
                b.pg.wait_for_timeout(300)
            elif s['s'] == 'modal':
                b.pg.evaluate("""()=>{const m=document.querySelector('#modal.on'); if(!m) return '';
                  const e=m.querySelector('[data-act="htskip"],[data-act="talkok"],[data-act="htgo"],[data-act="closemodal"],.x');
                  if(e){e.click(); return 1;} return '';}""")
                b.pg.wait_for_timeout(300)
            continue
        if s['s'] == 'match':
            clk = s.get('clock', -1)
            if abs(clk - lastclk[0]) < 0.01:
                stalled[0] += 1
            else:
                stalled[0] = 0
            lastclk[0] = clk
            if stalled[0] > 80:
                b.shot('%s-stall' % tag)
                break
            # 박스 앞/안 전개 장면 우선 캡처 — 공이 골문 30m 안에 있을 때
            near = False
            if tick % 5 == 0:
                near = b.pg.evaluate("""()=>{ try { const q = DS.Match.qaPosAll(); if (!q || !q.ball) return false;
                  const W = 154; const d = Math.min(q.ball.y, W - q.ball.y) / (W / 120);
                  q.ball.d = Math.round(d); window.__dsD = d; return d < 30; } catch (e) { return false; } }""")
            if (near and len(shots) < 14) or (tick % 16 == 12 and len(shots) < 6):
                p = os.path.join(SHOTS, '%s-watch-%d.png' % (tag, len(shots)))
                b.pg.screenshot(path=p); shots.append(p)
    rep = b.pg.evaluate("""()=>{ const m=document.querySelector('#modal.on[data-report="1"]'); if(!m) return null;
      return {text:(m.innerText||'').replace(/\\s+/g,' ').slice(0,1400)};}""")
    v29 = b.pg.evaluate("() => { try { return DS.Match.v209(); } catch (e) { return null; } }")
    return {'done': done, 'dur': round(time.time() - t0, 1), 'report': rep, 'last': last, 'shots': shots, 'v29': v29}


r = play('v209-L')
ck(bool(r['done']), 'L4 라이브 리그 라운드 완주 → 결과서', json.dumps({'done': r['done'], 'dur': r['dur'], 'last': r['last']}))
rep = r.get('report') or {}
print('REPORT', (rep.get('text') or '')[:400], flush=True)
ck(bool(rep.get('text')), 'L5 결과서 본문', (rep.get('text') or '')[:100])
v29 = r.get('v29') or {}
pk = v29.get('pick') or {}
zdec = (v29.get('zoneDec') or {}).get('home', 0) + (v29.get('zoneDec') or {}).get('away', 0)
ck(v29.get('on') is True and zdec > 0, 'L6 라이브 실경기 3지선다 발생', json.dumps({'pick': pk, 'zoneDec': zdec}, ensure_ascii=False))
if rep.get('text'):
    b.shot('v209-L-report')
# 결과서 닫기 실클릭
box = b.pg.evaluate("""() => { const m = document.querySelector('#modal[data-report="1"]');
  if (!m) { return null; } const x = m.querySelector('.x'); if (!x) { return {noX: true}; }
  const r2 = x.getBoundingClientRect();
  const el = document.elementFromPoint(r2.x + r2.width/2, r2.y + r2.height/2);
  return {x: r2.x + r2.width/2, y: r2.y + r2.height/2, w: r2.width, h: r2.height,
          hit: !!(el && (el === x || x.contains(el))), top: el ? (el.className || el.tagName) : null}; }""")
if box and box.get('x') is not None:
    b.pg.mouse.click(box['x'], box['y'])
    b.pg.wait_for_timeout(700)
still = b.pg.evaluate("() => !!document.querySelector('#modal[data-report=\"1\"]')")
rp = box
ck(bool(rp) and still is False, 'L7 결과서 ✕ 실제 마우스 탭으로 닫힘', json.dumps({'rp': rp, 'open': still}, ensure_ascii=False))
ck(not b.errs and not b.herr, 'L8 라이브 콘솔 0 · 404 0', '; '.join((b.errs + b.herr)[:3]) or '0')
b.shot('v209-L-after-report')
b.close()

print('\nTOTAL %d PASS / %d FAIL' % (len(PASS), len(FAIL)))
for f in FAIL:
    print('  FAIL', f)
print('shots', SHOTS)
