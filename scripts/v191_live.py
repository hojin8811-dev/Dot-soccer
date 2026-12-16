#!/usr/bin/env python3
"""v191 라이브 확인 — 실제 GitHub Pages(https://hojin8811-dev.github.io/Dot-soccer/?v=191&b=222)를 844×390 실클릭으로 검사.
  python3 scripts/v191_live.py
새 구단 창단 → 1R 로비 정보판(3카드 · 잘림 0) · 미니버튼 4개 말줄임 0 · 우편함 아이콘 가시 · BGM mp3 레이어 ·
오늘 경기 미션 = 경기 미션 → ?unlock=1 로 클럽(4채 · 사무국 안 메디컬 통합) · 이적시장(3채 · 영입·스카우트 통합 · 유소년 아카데미).
"""
import os, sys, json, re
os.environ.setdefault('LD_LIBRARY_PATH', '/workspace/.libs/root/usr/lib/x86_64-linux-gnu:/workspace/.libs/root/lib/x86_64-linux-gnu')
from playwright.sync_api import sync_playwright

BASE = 'https://hojin8811-dev.github.io/Dot-soccer/'
Q = '?v=191&b=222'
OUT = os.environ.get('OUT', '/workspace/downloads/v191-live')
os.makedirs(OUT, exist_ok=True)
PASS, FAIL = [], []


def ck(ok, name, detail=''):
    (PASS if ok else FAIL).append(name)
    print(('PASS ' if ok else 'FAIL ') + name + (' — ' + str(detail) if detail else ''), flush=True)


def shot(pg, name):
    try:
        pg.screenshot(path=os.path.join(OUT, 'v191-live-%s.png' % name))
    except Exception:
        pass


def skip_opening(pg):
    for _ in range(6):
        if pg.evaluate("()=>!!(document.getElementById('opening')&&document.getElementById('opening').classList.contains('on'))"):
            pg.evaluate("()=>{const b=document.querySelector('#op-skip'); if(b) b.click();}")
            pg.wait_for_timeout(380)
        else:
            return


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
        pg.wait_for_timeout(230)


def real_click(pg, sel):
    box = pg.evaluate("""(s)=>{const e=document.querySelector(s); if(!e) return null;
      const r=e.getBoundingClientRect(); return {x:r.x+r.width/2, y:r.y+r.height/2, w:r.width, h:r.height};}""", sel)
    if not box or box['w'] < 2 or box['h'] < 2:
        return False
    pg.mouse.click(box['x'], box['y'])
    return True


def enter(pg, url):
    pg.goto(url, wait_until='load')
    pg.wait_for_timeout(2200)
    if pg.evaluate("()=>!!document.querySelector('#title-start')"):
        real_click(pg, '#title-start')
        pg.wait_for_timeout(1300)
    skip_opening(pg); close_modals(pg); pg.wait_for_timeout(320)
    skip_opening(pg); close_modals(pg); pg.wait_for_timeout(220)


def kickoff(pg):
    close_modals(pg); skip_opening(pg)
    for _ in range(8):
        if pg.evaluate("()=>!!document.querySelector('[data-act=\"kickoff\"]')"):
            break
        pg.wait_for_timeout(350)
    real_click(pg, '[data-act="kickoff"]')
    pg.wait_for_timeout(1500)
    if not pg.evaluate("()=>document.body.classList.contains('in-match')"):
        close_modals(pg)
        pg.evaluate("()=>{const b=document.querySelector('[data-act=\"kickoff\"]'); if(b) b.click();}")
        pg.wait_for_timeout(1500)
        close_modals(pg)
    for _ in range(10):
        pg.wait_for_timeout(250)
        pg.evaluate("()=>{const b=document.querySelector('[data-act=\"tutskip\"]'); if(b) b.click();}")
        close_modals(pg)
    pg.wait_for_timeout(800)
    return pg.evaluate("()=>document.body.classList.contains('in-match')")


PANEL = r"""()=>{
  const R=e=>{const r=e.getBoundingClientRect(); return {x:Math.round(r.x),y:Math.round(r.y),w:Math.round(r.width),h:Math.round(r.height),r:Math.round(r.right),b:Math.round(r.bottom)};};
  const out={docOv:document.documentElement.scrollWidth-innerWidth};
  const box=document.querySelector('#screen-home .lb-tiles'); out.box=box?R(box):null;
  out.cards=Array.from(document.querySelectorAll('#screen-home .lbp-card')).map(c=>({cls:c.className.replace('lbp-card ',''),...R(c),sw:c.scrollWidth,cw:c.clientWidth,sh:c.scrollHeight,ch:c.clientHeight,txt:(c.innerText||'').replace(/\n/g,' | ')}));
  out.oldTiles=document.querySelectorAll('#screen-home .lb-tile').length;
  out.over=Array.from(document.querySelectorAll('#screen-home .lbp-card')).filter(c=>c.scrollHeight>c.clientHeight+1||c.scrollWidth>c.clientWidth+1).map(c=>c.className);
  out.clip=[];
  document.querySelectorAll('#screen-home .lbp-card .lbp-line, #screen-home .lbp-card .lbp-mk, #screen-home .lbp-card .lbp-hint, #screen-home .lbp-card .lbp-srow b, #screen-home .lbp-card .lbp-srow em, #screen-home .lbp-card .lbp-ttl, #screen-home .lbp-card .lbp-rk, #screen-home .lbp-card .lbp-mv, #screen-home .lbp-card .lbp-form, #screen-home .lbp-card .lbp-opp, #screen-home .lbp-card .lbp-empty, #screen-home .lbp-card .lbp-head').forEach(e=>{
    if (e.scrollWidth>e.clientWidth+1 || e.scrollHeight>e.clientHeight+1) out.clip.push({cls:e.className, txt:(e.innerText||'').slice(0,40)});
  });
  out.mini=Array.from(document.querySelectorAll('#screen-home .lb-mini button')).map(b=>({txt:(b.innerText||'').replace(/\n/g,' '),cw:b.clientWidth,sw:b.scrollWidth,cut:b.scrollWidth>b.clientWidth+1}));
  const mb=document.querySelector('[data-act="mailbox"] img.tb-al');
  if(mb){const c=document.createElement('canvas'); c.width=mb.naturalWidth; c.height=mb.naturalHeight; const x=c.getContext('2d'); x.drawImage(mb,0,0);
    let vis=0; try{const d=x.getImageData(0,0,c.width,c.height).data; for(let i=3;i<d.length;i+=4){if(d[i]>48)vis++;} out.mailAlpha=Math.round(vis/(d.length/4)*1000)/10;}catch(e){}
    const r=mb.getBoundingClientRect(); out.mail={nw:mb.naturalWidth,w:Math.round(r.width),h:Math.round(r.height),alpha:out.mailAlpha||0,src:mb.getAttribute('src')};}
  return out;
}"""


def main():
    with sync_playwright() as pw:
        br = pw.chromium.launch(args=['--autoplay-policy=no-user-gesture-required'])
        errs, herr, reqs = [], [], []
        ctx = br.new_context(viewport={'width': 844, 'height': 390}, device_scale_factor=2)
        pg = ctx.new_page()
        pg.on('console', lambda m: (errs.append('console.' + m.type + ': ' + m.text) if m.type == 'error' else None))
        pg.on('pageerror', lambda e: errs.append('pageerror: ' + str(e)))
        pg.on('response', lambda r: (herr.append('%d %s' % (r.status, r.url)) if r.status >= 400 and 'favicon' not in r.url else None))
        pg.on('request', lambda r: reqs.append(r.url))
        url = BASE + 'index.html' + Q + '&lang=ko'
        pg.goto(url, wait_until='load'); pg.wait_for_timeout(800)
        pg.evaluate("()=>{try{localStorage.clear();}catch(e){}}")
        pg.goto(url, wait_until='load'); pg.wait_for_timeout(2400)
        ver = pg.evaluate("()=>DS.VER")
        ck(ver['label'] == 'v191' and str(ver['b']) == '222', 'L1 라이브 DS.VER v191/b=222', json.dumps(ver))
        # 창단 → 1R 로비
        pg.evaluate("()=>{const b=document.querySelector('#title-start'); if(b) b.click();}")
        for _ in range(18):
            pg.wait_for_timeout(400)
            st = pg.evaluate("()=>({op:!!(document.getElementById('opening')&&document.getElementById('opening').classList.contains('on')), n:document.querySelectorAll('[data-act=\"fdcountry\"]').length, modal:!!(document.getElementById('modal')&&document.getElementById('modal').classList.contains('on'))})")
            if st['n']:
                break
            if st['op']:
                skip_opening(pg)
            elif st['modal']:
                close_modals(pg)
        pg.evaluate("()=>{const b=document.querySelector('[data-act=\"fdcountry\"][data-c=\"KR\"]')||document.querySelector('[data-act=\"fdcountry\"]'); if(b) b.click();}")
        pg.wait_for_timeout(900)
        skip_opening(pg)
        for _ in range(12):
            if pg.evaluate("()=>!!document.querySelector('[data-act=\"fddone\"]')"):
                break
            skip_opening(pg); close_modals(pg); pg.wait_for_timeout(380)
        pg.evaluate("()=>{const b=document.querySelector('[data-act=\"fddone\"]'); if(b) b.click();}")
        pg.wait_for_timeout(700)
        for _ in range(10):
            if pg.evaluate("()=>!!document.querySelector('[data-act=\"fdmgrlater\"]')"):
                break
            pg.wait_for_timeout(380)
        pg.evaluate("()=>{const b=document.querySelector('[data-act=\"fdmgrlater\"]'); if(b) b.click();}")
        for _ in range(16):
            pg.wait_for_timeout(350)
            if pg.evaluate("()=>document.querySelectorAll('.fdd-card').length >= 5"):
                break
        pg.wait_for_timeout(500)
        for i in range(5):
            real_click(pg, '.fdd-card[data-i="%d"]' % i)
            pg.wait_for_timeout(420)
            if i == 4:
                pg.wait_for_timeout(650)
        real_click(pg, '[data-act="fddraftdone"]')
        for _ in range(12):
            pg.wait_for_timeout(320)
            if pg.evaluate("()=>!!document.querySelector('[data-act=\"fddback\"]') || !!document.querySelector('[data-act=\"fdbrief\"]')"):
                break
        if pg.evaluate("()=>!!document.querySelector('[data-act=\"fddback\"]')"):
            real_click(pg, '[data-act="fddcommit"]')
            pg.wait_for_timeout(1000)
        for _ in range(24):
            pg.wait_for_timeout(400)
            st = pg.evaluate("""()=>({op:!!(document.getElementById('opening')&&document.getElementById('opening').classList.contains('on')),
              modal:!!(document.getElementById('modal')&&document.getElementById('modal').classList.contains('on')),
              secOn:!!(document.getElementById('m-sec')&&document.getElementById('m-sec').classList.contains('on')),
              fb:!!document.querySelector('#m-sec [data-act="fdbrief"]'),
              nextBtn:!!document.querySelector('#m-sec [data-act="sectnext"],#m-sec [data-act="sectskip"]')})""")
            if st['op']:
                skip_opening(pg); continue
            if st['modal'] and not st['nextBtn']:
                close_modals(pg); continue
            if st['secOn'] and st['fb']:
                real_click(pg, '#m-sec [data-act="fdbrief"]'); pg.wait_for_timeout(450); continue
            if st['secOn'] and st['nextBtn']:
                break
        real_click(pg, '[data-act="sectnext"]')
        pg.wait_for_timeout(1000); close_modals(pg); pg.wait_for_timeout(250)
        state1 = ctx.storage_state()
        # L2 정보판
        m = pg.evaluate(PANEL)
        shot(pg, 'L2-lobby-1R')
        cards = m['cards']
        ck(len(cards) == 3 and cards[0]['cls'].startswith('lbp-scout') and cards[1]['cls'].startswith('lbp-mission') and cards[2]['cls'].startswith('lbp-rank') and m['oldTiles'] == 0,
           'L2 라이브 정보판 3카드 · 옛 타일 0', str([c['cls'] for c in cards]))
        ck(bool(m['box']) and abs(m['box']['w'] - 292) <= 3 and abs(m['box']['h'] - 259) <= 3 and not m['clip'] and not m['over'] and m['docOv'] <= 0,
           'L3 라이브 정보판 칸·잘림 0 · 가로 넘침 0', 'box %s clip %s over %s ovf %s' % (json.dumps(m['box']), json.dumps(m['clip'], ensure_ascii=False)[:120], m['over'], m['docOv']))
        mini = m['mini']
        ck(len(mini) == 4 and all(not x['cut'] for x in mini) and mini[0]['txt'] == '일정' and mini[1]['txt'] == '순위' and mini[2]['txt'].startswith('전술 덱') and '광고 회복 +10 (3/3)' in mini[3]['txt'],
           'L4 라이브 미니버튼 4개 말줄임 0', ' / '.join('%s(%s=%s)' % (x['txt'], x['cw'], x['sw']) for x in mini))
        mail = m.get('mail') or {}
        ck(mail.get('nw', 0) > 0 and mail.get('alpha', 0) > 25 and mail.get('w', 0) >= 12, 'L5 라이브 우편함 아이콘 가시',
           'nw %s · %sx%s · alpha %s%%' % (mail.get('nw'), mail.get('w'), mail.get('h'), mail.get('alpha')))
        b1 = pg.evaluate("()=>{const v=DS.Bgm.v150(); return {els:v.els.map(e=>e.url), cur:v.cur, layer:v.layer};}")
        ogg = [u for u in reqs if 'assets/al/bgm' in u]
        ck(any('assets/bgm/lobby.mp3' in u for u in b1['els']) and all(('assets/bgm/' in u) for u in b1['els']) and not ogg,
           'L6 라이브 BGM = assets/bgm/lobby.mp3 (ogg 요청 0)', json.dumps(b1) + ' ogg ' + str(len(ogg)))
        lkey = pg.evaluate("()=>DS.game.v191.missionKey('league')")
        ok_k = kickoff(pg)
        mg = pg.evaluate("()=>{const v=DS.Match.v44?DS.Match.v44():null; return {inMatch:document.body.classList.contains('in-match'), key:v&&v.mission?v.mission.key:null, mkey:v?v.missionKey:null};}")
        shot(pg, 'L7-match-mission')
        ck(ok_k and mg['inMatch'] and mg['key'] == lkey and mg['mkey'] == lkey, 'L7 라이브 로비 미션 = 경기 미션', '%s vs %s' % (lkey, json.dumps(mg)))
        ck(not errs and not herr, 'L8 라이브 ko 콘솔 0 · 404 0', '; '.join((errs + herr)[:3]) or '0')
        ctx.close()

        # L9~ 클럽·이적시장 (?unlock=1)
        errs.clear(); herr.clear()
        ctxB = br.new_context(viewport={'width': 844, 'height': 390}, device_scale_factor=2, storage_state=state1)
        pb = ctxB.new_page()
        pb.on('console', lambda m: (errs.append('console.' + m.type + ': ' + m.text) if m.type == 'error' else None))
        pb.on('pageerror', lambda e: errs.append('pageerror: ' + str(e)))
        pb.on('response', lambda r: (herr.append('%d %s' % (r.status, r.url)) if r.status >= 400 and 'favicon' not in r.url else None))
        enter(pb, BASE + 'index.html' + Q + '&lang=ko&unlock=1')
        real_click(pb, '[data-act="tab"][data-tab="club"]'); pb.wait_for_timeout(800)
        c = pb.evaluate("()=>({tiles:Array.from(document.querySelectorAll('#screen-club .cp-b')).map(b=>b.getAttribute('data-hub')), office:Array.from(document.querySelectorAll('#screen-club .cp-office')).map(b=>b.getAttribute('data-hub')), txt:document.getElementById('screen-club').innerText})")
        shot(pb, 'L9-club-live')
        ck(c['tiles'] == ['club:tactics', 'club:training', 'club:hof'] and c['office'] == ['club:office'] and '메디컬 센터' not in c['txt'] and '유소년 아카데미' not in c['txt'],
           'L9 라이브 클럽 4채(메디컬·유소년 없음)', json.dumps({'tiles': c['tiles'], 'office': c['office']}))
        real_click(pb, '#screen-club [data-hub="club:office"]'); pb.wait_for_timeout(850)
        o = pb.evaluate("()=>{const b=document.querySelector('#modal .hb-body'); const t=b?b.innerText:''; return {modal:document.getElementById('modal').classList.contains('on'), mood:t.indexOf('라커룸 성향')>=0, cond:t.indexOf('팀 컨디션 · 회복')>=0, item:t.indexOf('처방 아이템')>=0};}")
        shot(pb, 'L10-club-office-live')
        ck(o['modal'] and o['mood'] and o['cond'] and o['item'], 'L10 라이브 구단 사무국 안 메디컬 통합', json.dumps(o, ensure_ascii=False))
        close_modals(pb); pb.wait_for_timeout(450)
        real_click(pb, '[data-act="tab"][data-tab="shop"]'); pb.wait_for_timeout(800)
        s = pb.evaluate("()=>({tiles:Array.from(document.querySelectorAll('#screen-shop .cp-b')).map(b=>b.getAttribute('data-hub')), txt:document.getElementById('screen-shop').innerText})")
        shot(pb, 'L11-shop-live')
        ck(s['tiles'] == ['shop:nego', 'shop:out', 'shop:youth'] and '영입 · 스카우트' in s['txt'] and '유소년 아카데미' in s['txt'],
           'L11 라이브 이적시장 3채(영입·스카우트 · 방출 · 유소년)', json.dumps(s['tiles']))
        real_click(pb, '#screen-shop [data-hub="shop:nego"]'); pb.wait_for_timeout(850)
        n = pb.evaluate("()=>{const b=document.querySelector('#modal .hb-body'); const t=b?b.innerText:''; return {modal:document.getElementById('modal').classList.contains('on'), listings:t.indexOf('영입 가능 매물')>=0, scout:t.indexOf('스카우트 파견')>=0, refresh:document.querySelectorAll('#modal [data-act=\"mktrefresh\"]').length, ad:document.querySelectorAll('#modal [data-act=\"mktrefreshad\"]').length};}")
        shot(pb, 'L12-shop-nego-live')
        ck(n['modal'] and n['listings'] and n['scout'] and n['refresh'] == 1 and n['ad'] == 1, 'L12 라이브 영입·스카우트 통합(중복 버튼 0)', json.dumps(n, ensure_ascii=False))
        close_modals(pb); pb.wait_for_timeout(450)
        real_click(pb, '#screen-shop [data-hub="shop:youth"]'); pb.wait_for_timeout(850)
        y = pb.evaluate("()=>{const b=document.querySelector('#modal .hb-body'); const t=b?b.innerText:''; return {modal:document.getElementById('modal').classList.contains('on'), u18:t.indexOf('U-18')>=0, hub:(DS.Hub&&DS.Hub.key)?DS.Hub.key():''};}")
        shot(pb, 'L13-shop-youth-live')
        ck(y['modal'] and y['u18'] and y['hub'] == 'shop:youth', 'L13 라이브 유소년 아카데미(이적시장) 열림', json.dumps(y, ensure_ascii=False))
        ck(not errs and not herr, 'L14 라이브 클럽·이적시장 콘솔 0 · 404 0', '; '.join((errs + herr)[:3]) or '0')
        ctxB.close()

        # L15 en 정보판
        errs.clear(); herr.clear()
        ctxC = br.new_context(viewport={'width': 844, 'height': 390}, device_scale_factor=2, storage_state=state1)
        pc = ctxC.new_page()
        pc.on('console', lambda m: (errs.append('console.' + m.type + ': ' + m.text) if m.type == 'error' else None))
        pc.on('pageerror', lambda e: errs.append('pageerror: ' + str(e)))
        pc.on('response', lambda r: (herr.append('%d %s' % (r.status, r.url)) if r.status >= 400 and 'favicon' not in r.url else None))
        enter(pc, BASE + 'index.html' + Q + '&lang=en')
        me = pc.evaluate(PANEL)
        shot(pc, 'L15-lobby-en-live')
        hang = [c['txt'] for c in me['cards'] if re.search(r'[\uac00-\ud7a3]', c['txt'])] + [x['txt'] for x in me['mini'] if re.search(r'[\uac00-\ud7a3]', x['txt'])]
        ck(len(me['cards']) == 3 and not me['clip'] and not me['over'] and me['docOv'] <= 0 and all(not x['cut'] for x in me['mini']) and not hang,
           'L15 라이브 en 정보판·미니버튼 잘림 0 · 한글 0', 'clip %s over %s hang %s' % (json.dumps(me['clip'], ensure_ascii=False)[:120], me['over'], str(hang)[:100]))
        ck(not errs and not herr, 'L16 라이브 en 콘솔 0 · 404 0', '; '.join((errs + herr)[:3]) or '0')
        ctxC.close()
        br.close()
    print('\n=== v191 LIVE: %d PASS / %d FAIL ===' % (len(PASS), len(FAIL)), flush=True)
    for f in FAIL:
        print('FAIL', f, flush=True)
    sys.exit(1 if FAIL else 0)


main()
