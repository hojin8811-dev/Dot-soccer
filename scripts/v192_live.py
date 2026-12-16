#!/usr/bin/env python3
"""v192 라이브 확인 — 실제 GitHub Pages(https://hojin8811-dev.github.io/Dot-soccer/?v=192&b=223)를 844×390 실클릭 검사.

  python3 scripts/v192_live.py

① 새 구단 창단 → 1R 로비: 왼쪽 중복 상대 줄 0 · 오른쪽 스카우트 카드(에이스·약점·추천) · 잘림 0
② 상단바 스피커 실클릭 → 사운드 설정 팝업: 3종 슬라이더·ON/OFF · BGM 볼륨/저장/재접속 유지 · 전체 음소거
③ 7개 언어 로비 스카우트 카드 + 사운드 팝업 잘림 0 · 비한국어 한글 0
④ 폼 UI/문구 0 (로비 · 마이팀 · 선수 상세 · 구단 사무국)
"""
import os, sys, json, re
os.environ.setdefault('LD_LIBRARY_PATH', '/workspace/.libs/root/usr/lib/x86_64-linux-gnu:/workspace/.libs/root/lib/x86_64-linux-gnu')
from playwright.sync_api import sync_playwright

BASE = 'https://hojin8811-dev.github.io/Dot-soccer/'
Q = '?v=192&b=223'
OUT = os.environ.get('OUT', '/workspace/downloads/v192-live')
os.makedirs(OUT, exist_ok=True)
PASS, FAIL = [], []
LANGS = ['ko', 'en', 'ja', 'zh-TW', 'vi', 'es', 'pt']


def ck(ok, name, detail=''):
    (PASS if ok else FAIL).append(name)
    print(('PASS ' if ok else 'FAIL ') + name + (' — ' + str(detail) if detail else ''), flush=True)


def shot(pg, name):
    try:
        pg.screenshot(path=os.path.join(OUT, 'v192-live-%s.png' % name))
    except Exception:
        pass


def skip_opening(pg):
    for _ in range(8):
        if pg.evaluate("()=>!!(document.getElementById('opening')&&document.getElementById('opening').classList.contains('on'))"):
            pg.evaluate("()=>{const b=document.querySelector('#op-skip'); if(b) b.click();}")
            pg.wait_for_timeout(360)
        else:
            return


def close_modals(pg):
    for _ in range(24):
        st = pg.evaluate("""() => {
          const ids=['modal','m-iap','m-iap-sec','m-sec'];
          const open=ids.filter(function(id){const e=document.getElementById(id); return !!(e&&e.classList.contains('on'));});
          if(!open.length) return '';
          const id=open[open.length-1];
          if(id==='m-sec'){
            const c=document.querySelector('#m-sec [data-act="secclose"], #m-sec .sec-scrim');
            if(c)c.click(); else document.getElementById('m-sec').classList.remove('on');
            return 's';
          }
          const e=document.getElementById(id);
          const c=e.querySelector('[data-act="closemodal"],[data-iap="close"],.sheet-x,.st-next');
          if(c){c.click(); return 'x';} return 'none';
        }""")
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
    pg.wait_for_timeout(1800)
    if pg.evaluate("()=>!!document.querySelector('#title-start')"):
        real_click(pg, '#title-start')
        pg.wait_for_timeout(1200)
    skip_opening(pg); close_modals(pg); pg.wait_for_timeout(300)
    skip_opening(pg); close_modals(pg); pg.wait_for_timeout(200)


def drag_range(pg, kind, frac):
    rect = pg.evaluate("""(k) => { const e = document.querySelector('[data-snd-range="' + k + '"]'); if (!e) return null;
      const r = e.getBoundingClientRect(); return { x: r.x, y: r.y, w: r.width, h: r.height }; }""", kind)
    if not rect:
        return False
    y = rect['y'] + rect['h'] / 2
    pg.mouse.move(rect['x'] + rect['w'] * 0.97, y)
    pg.mouse.down()
    pg.mouse.move(rect['x'] + rect['w'] * frac, y, steps=10)
    pg.mouse.up()
    return True


PANEL = r"""() => {
  const R = e => { const r = e.getBoundingClientRect(); return { x: Math.round(r.x), y: Math.round(r.y), w: Math.round(r.width), h: Math.round(r.height), r: Math.round(r.right), b: Math.round(r.bottom) }; };
  const out = { docOv: document.documentElement.scrollWidth - innerWidth, leftScout: document.querySelectorAll('#screen-home .lb-hero .lb-scout').length };
  const box = document.querySelector('#screen-home .lb-tiles'); out.box = box ? R(box) : null;
  out.cards = Array.from(document.querySelectorAll('#screen-home .lbp-card')).map(c => ({ cls: c.className.replace('lbp-card ', ''), ...R(c), sw: c.scrollWidth, cw: c.clientWidth, sh: c.scrollHeight, ch: c.clientHeight, txt: (c.innerText || '').replace(/\n/g, ' | ') }));
  out.rows = Array.from(document.querySelectorAll('#screen-home .lbp-scout .lbp-srow2')).map(e => ({ kind: e.getAttribute('data-srow'), txt: (e.innerText || '').replace(/\n/g, ' ').trim() }));
  out.over = Array.from(document.querySelectorAll('#screen-home .lbp-card')).filter(c => c.scrollHeight > c.clientHeight + 1 || c.scrollWidth > c.clientWidth + 1).map(c => c.className);
  out.clip = [];
  document.querySelectorAll('#screen-home .lbp-card .lbp-ttl, #screen-home .lbp-card .lbp-opp b, #screen-home .lbp-card .lbp-opp em, #screen-home .lbp-card .lbp-form, #screen-home .lbp-card .lbp-st, #screen-home .lbp-card .lbp-hint, #screen-home .lbp-card .lbp-mk, #screen-home .lbp-card .lbp-mv, #screen-home .lbp-card .lbp-rk, #screen-home .lbp-card .lbp-srow b, #screen-home .lbp-card .lbp-srow em').forEach(e => {
    if (e.scrollWidth > e.clientWidth + 1 || e.scrollHeight > e.clientHeight + 1) out.clip.push({ cls: e.className, txt: (e.innerText || '').slice(0, 40) });
  });
  out.mini = Array.from(document.querySelectorAll('#screen-home .lb-mini button')).map(b => ({ txt: (b.innerText || '').replace(/\n/g, ' '), cut: b.scrollWidth > b.clientWidth + 1 }));
  return out;
}"""


def sheet_metrics(pg):
    return pg.evaluate(r"""() => {
      const R = e => { const r = e.getBoundingClientRect(); return { x: Math.round(r.x), y: Math.round(r.y), w: Math.round(r.width), h: Math.round(r.height), r: Math.round(r.right), b: Math.round(r.bottom), sw: e.scrollWidth, cw: e.clientWidth, sh: e.scrollHeight, ch: e.clientHeight }; };
      const sheet = document.querySelector('#modal .sheet');
      if (!sheet) return null;
      const clip = [];
      sheet.querySelectorAll('.snd-info b, .snd-info em, .snd-ctl output, .snd-foot, .snd-sw span, .sheet-head b').forEach(e => {
        if (e.scrollWidth > e.clientWidth + 1 || e.scrollHeight > e.clientHeight + 1) clip.push({ cls: e.className || e.tagName, txt: (e.innerText || '').slice(0, 40) });
      });
      return { sheet: R(sheet), rows: sheet.querySelectorAll('.snd-row').length, clip, docOv: document.documentElement.scrollWidth - innerWidth,
        title: (sheet.querySelector('.sheet-head b') || {}).innerText || '', txt: (document.getElementById('modal').innerText || '') };
    }""")


def scan_form(pg):
    return pg.evaluate(r"""() => {
      const vis = e => { const r = e.getBoundingClientRect(); const s = getComputedStyle(e); return r.width > 0 && r.height > 0 && s.display !== 'none' && s.visibility !== 'hidden'; };
      const parts = [];
      for (const id of ['screen-home','screen-squad','screen-club','screen-shop','screen-match']) { const e = document.getElementById(id); if (e && vis(e)) parts.push(e.innerText || ''); }
      for (const id of ['modal','m-sec']) { const e = document.getElementById(id); if (e && e.classList.contains('on')) parts.push(e.innerText || ''); }
      return { txt: parts.join('\n'), els: document.querySelectorAll('.fm-chip,.fm-box,.fm-bars,.fdw-card,.rs-fm,.rs-formnote,.fr-card').length };
    }""")


def form_hits(txt):
    out = []
    for ln in txt.split('\n'):
        if '유니폼' in ln:
            continue
        if re.search(r'(?<![유])폼|슬럼프|부활 각성|기복|절정|상승세', ln):
            out.append(ln.strip()[:80])
    return out


def found_club(pg):
    """새 구단 창단(나라 → 구단명 → 감독 → 드래프트 5장 → 첫 브리핑)."""
    pg.evaluate("()=>{const b=document.querySelector('#title-start'); if(b) b.click();}")
    for _ in range(18):
        pg.wait_for_timeout(400)
        st = pg.evaluate("""()=>({op:!!(document.getElementById('opening')&&document.getElementById('opening').classList.contains('on')),
          n:document.querySelectorAll('[data-act="fdcountry"]').length,
          modal:!!(document.getElementById('modal')&&document.getElementById('modal').classList.contains('on'))})""")
        if st['n']:
            break
        if st['op']:
            skip_opening(pg)
        elif st['modal']:
            close_modals(pg)
    pg.evaluate("()=>{const b=document.querySelector('[data-act=\"fdcountry\"][data-c=\"KR\"]')||document.querySelector('[data-act=\"fdcountry\"]'); if(b) b.click();}")
    pg.wait_for_timeout(900); skip_opening(pg)
    for _ in range(12):
        if pg.evaluate("()=>!!document.querySelector('[data-act=\"fddone\"]')"):
            break
        skip_opening(pg); close_modals(pg); pg.wait_for_timeout(360)
    pg.evaluate("()=>{const b=document.querySelector('[data-act=\"fddone\"]'); if(b) b.click();}")
    pg.wait_for_timeout(700)
    for _ in range(10):
        if pg.evaluate("()=>!!document.querySelector('[data-act=\"fdmgrlater\"]')"):
            break
        pg.wait_for_timeout(360)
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
        real_click(pg, '[data-act="fddcommit"]'); pg.wait_for_timeout(1000)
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
    pg.wait_for_timeout(900); close_modals(pg); pg.wait_for_timeout(250)


def main():
    with sync_playwright() as pw:
        br = pw.chromium.launch(args=['--use-gl=swiftshader', '--enable-webgl', '--autoplay-policy=no-user-gesture-required'])
        errs, herr, reqs = [], [], []

        def wire(pg):
            pg.on('console', lambda m: (errs.append('console.' + m.type + ': ' + m.text) if m.type == 'error' else None))
            pg.on('pageerror', lambda e: errs.append('pageerror: ' + str(e)))
            pg.on('response', lambda r: (herr.append('%d %s' % (r.status, r.url)) if r.status >= 400 and 'favicon' not in r.url else None))
            pg.on('request', lambda r: reqs.append(r.url))

        # ── ① 창단 → 1R 로비 · 스카우트 카드 · 사운드 설정 실동작/저장
        ctx = br.new_context(viewport={'width': 844, 'height': 390}, device_scale_factor=2)
        pg = ctx.new_page(); wire(pg)
        url = BASE + 'index.html' + Q + '&lang=ko'
        pg.goto(url, wait_until='load'); pg.wait_for_timeout(800)
        pg.evaluate("()=>{try{localStorage.clear();}catch(e){}}")
        pg.goto(url, wait_until='load'); pg.wait_for_timeout(2200)
        ver = pg.evaluate("()=>DS.VER")
        ck(ver['label'] == 'v192' and str(ver['b']) == '223', 'L1 라이브 DS.VER v192/b=223', json.dumps(ver))
        found_club(pg)
        state1 = ctx.storage_state()
        m = pg.evaluate(PANEL)
        shot(pg, 'L2-lobby-scout')
        rows = m['rows']
        ck(len(m['cards']) == 3 and m['cards'][0]['cls'].startswith('lbp-scout') and m['leftScout'] == 0,
           'L2 라이브 로비 왼쪽 중복 줄 0 · 카드 3장', 'leftScout %s · cards %s' % (m['leftScout'], [c['cls'] for c in m['cards']]))
        ck([r['kind'] for r in rows] == ['ace', 'weak', 'tip'] and all(r['txt'] for r in rows)
           and 'OVR' in rows[0]['txt'] and '에이스' in rows[0]['txt'] and '약점:' in rows[1]['txt'] and '추천:' in rows[2]['txt'],
           'L3 라이브 스카우트 카드 = 에이스 · 약점 · 추천', json.dumps([(r['kind'], r['txt'][:34]) for r in rows], ensure_ascii=False))
        ck(bool(m['box']) and abs(m['box']['w'] - 292) <= 3 and abs(m['box']['h'] - 259) <= 3 and not m['clip'] and not m['over'] and m['docOv'] <= 0 and all(not x['cut'] for x in m['mini']),
           'L4 라이브 정보판 292×259 · 잘림 0 · 가로 넘침 0', 'clip %s over %s docOv %s' % (json.dumps(m['clip'], ensure_ascii=False)[:100], m['over'], m['docOv']))

        real_click(pg, '.tb-snd'); pg.wait_for_timeout(550)
        sm = sheet_metrics(pg)
        shot(pg, 'L5-sound-sheet')
        ck(sm and sm['title'] == '사운드 설정' and sm['rows'] == 3 and not sm['clip'] and sm['sheet']['x'] >= 0 and sm['sheet']['r'] <= 844 and sm['sheet']['b'] <= 390,
           'L5 라이브 상단바 스피커 → 사운드 설정 팝업(3종)', json.dumps({'title': sm['title'], 'rows': sm['rows'], 'sheet': sm['sheet']}) if sm else 'none')
        drag_range(pg, 'bgm', 0.35); pg.wait_for_timeout(950)
        real_click(pg, '[data-snd-toggle="sfx"]'); pg.wait_for_timeout(280)
        a1 = pg.evaluate("()=>({s:DS.AudioSettings.state(), ls:JSON.parse(localStorage.getItem('dot-soccer-audio-v1')), mix:DS.Match.audioState().mix, mp3:DS.Bgm.v150().els[0]})")
        bv = a1['s']['bgm']['vol']
        ck(20 <= bv <= 60 and a1['ls']['bgm']['vol'] == bv and abs(a1['mix']['bgm'] - bv / 100) < 0.02 and abs(a1['mp3']['goal'] - 0.42 * bv / 100) < 0.03
           and a1['s']['sfx']['on'] is False and a1['mix']['sfx'] == 0 and a1['ls']['sfx']['on'] is False,
           'L6 라이브 BGM 볼륨 실시간·SFX OFF → 버스 게인·mp3 목표·저장', 'bgm %s%% · goal %s · mix %s' % (bv, a1['mp3']['goal'], json.dumps(a1['mix'])))
        ck('rgb(242, 201, 106)' in pg.evaluate("()=>getComputedStyle(document.querySelector('[data-snd-range=bgm]')).backgroundImage"),
           'L7 라이브 슬라이더 금색 채움')
        real_click(pg, '#modal .sheet-head [data-act="closemodal"]'); pg.wait_for_timeout(350)
        pg.reload(wait_until='load'); pg.wait_for_timeout(1500)
        real_click(pg, '#title-start'); pg.wait_for_timeout(1200); skip_opening(pg); close_modals(pg); pg.wait_for_timeout(350)
        a2 = pg.evaluate("()=>({s:DS.AudioSettings.state(), mix:DS.Match.audioState().mix, mp3:DS.Bgm.v150().els[0]})")
        ck(a2['s']['bgm']['vol'] == bv and a2['s']['sfx']['on'] is False and abs(a2['mix']['bgm'] - bv / 100) < 0.02 and a2['mix']['sfx'] == 0
           and abs(a2['mp3']['goal'] - 0.42 * bv / 100) < 0.03,
           'L8 라이브 새로고침/재접속 뒤 볼륨·토글 유지', 'bgm %s%% · sfxOn %s · mix %s' % (a2['s']['bgm']['vol'], a2['s']['sfx']['on'], json.dumps(a2['mix'])))
        real_click(pg, '.tb-snd'); pg.wait_for_timeout(500)
        real_click(pg, '[data-snd-master]'); pg.wait_for_timeout(420)
        mu = pg.evaluate("()=>({s:DS.AudioSettings.state(), mute:localStorage.getItem('dot-soccer-mute'), master:DS.Match.audioState().master, icon:document.querySelector('.tb-snd').textContent})")
        ck(mu['s']['masterMuted'] is True and mu['mute'] == '1' and mu['master'] == 0 and mu['icon'] == '🔇',
           'L9 라이브 전체 음소거 → 마스터 0 · 저장 · 아이콘', json.dumps(mu, ensure_ascii=False))
        real_click(pg, '[data-snd-master]'); pg.wait_for_timeout(350)
        ck(not errs and not herr, 'L10 라이브 ko 콘솔 0 · 404 0', '; '.join((errs + herr)[:3]) or '0')
        ctx.close()

        # ── ② 폼 제거 — 로비·마이팀·선수 상세·구단 사무국
        errs.clear(); herr.clear()
        ctxB = br.new_context(viewport={'width': 844, 'height': 390}, device_scale_factor=2, storage_state=state1)
        pb = ctxB.new_page(); wire(pb)
        enter(pb, BASE + 'index.html' + Q + '&lang=ko&unlock=1')
        d0 = scan_form(pb); h0 = form_hits(d0['txt'])
        real_click(pb, '[data-act="tab"][data-tab="squad"]'); pb.wait_for_timeout(750)
        d1 = scan_form(pb); h1 = form_hits(d1['txt'])
        real_click(pb, '#screen-squad [data-act="player"]'); pb.wait_for_timeout(700)
        d2 = scan_form(pb); h2 = form_hits(d2['txt'])
        close_modals(pb); pb.wait_for_timeout(300)
        real_click(pb, '[data-act="tab"][data-tab="club"]'); pb.wait_for_timeout(750)
        real_click(pb, '#screen-club [data-hub="club:office"]'); pb.wait_for_timeout(850)
        d3 = scan_form(pb); h3 = form_hits(d3['txt'])
        shot(pb, 'L11-office-no-form')
        ck(d0['els'] + d1['els'] + d2['els'] + d3['els'] == 0 and not (h0 or h1 or h2 or h3) and '컨디션' in d2['txt'] and '라커룸 성향' in d3['txt'],
           'L11 라이브 폼 UI/문구 0 (로비·마이팀·선수 상세·구단 사무국)', 'hits %s' % (h0 + h1 + h2 + h3)[:3])
        ck(not errs and not herr, 'L12 라이브 폼 제거 콘솔 0 · 404 0', '; '.join((errs + herr)[:3]) or '0')
        ctxB.close()

        # ── ③ 7개 언어 로비 카드 + 사운드 팝업
        for lang in LANGS:
            errs.clear(); herr.clear()
            ctxC = br.new_context(viewport={'width': 844, 'height': 390}, device_scale_factor=2, storage_state=state1)
            pc = ctxC.new_page(); wire(pc)
            enter(pc, BASE + 'index.html' + Q + '&lang=' + lang + '&unlock=1')
            me = pc.evaluate(PANEL)
            hang_p = [c['txt'] for c in me['cards'] if re.search(r'[\uac00-\ud7a3]', c['txt'])] if lang != 'ko' else []
            ck(len(me['cards']) == 3 and me['leftScout'] == 0 and [r['kind'] for r in me['rows']] == ['ace', 'weak', 'tip']
               and not me['clip'] and not me['over'] and me['docOv'] <= 0 and all(not x['cut'] for x in me['mini']) and not hang_p,
               'L[%s] 라이브 로비 스카우트 카드 3줄 · 잘림 0 · 한글 0' % lang,
               'clip %s over %s hang %s' % (json.dumps(me['clip'], ensure_ascii=False)[:100], me['over'], str(hang_p)[:60]))
            real_click(pc, '.tb-snd'); pc.wait_for_timeout(500)
            sm2 = sheet_metrics(pc)
            hang_s = bool(lang != 'ko' and sm2 and re.search(r'[\uac00-\ud7a3]', sm2['txt']))
            if lang in ('ko', 'en', 'vi', 'pt'):
                shot(pc, 'L-sheet-%s' % lang)
            ck(sm2 and sm2['title'] and sm2['rows'] == 3 and not sm2['clip'] and sm2['docOv'] <= 0
               and sm2['sheet']['x'] >= 0 and sm2['sheet']['y'] >= 0 and sm2['sheet']['r'] <= 844 and sm2['sheet']['b'] <= 390 and not hang_s,
               'L[%s] 라이브 사운드 팝업 3종 · 잘림 0 · 한글 0' % lang,
               'title [%s] · rows %d · clip %s · hang %s' % (sm2['title'] if sm2 else '', sm2['rows'] if sm2 else 0, sm2['clip'][:2] if sm2 else None, hang_s))
            ck(not errs and not herr, 'L[%s] 라이브 콘솔 0 · 404 0' % lang, '; '.join((errs + herr)[:3]) or '0')
            ctxC.close()
        br.close()
    print('\n=== v192 LIVE: %d PASS / %d FAIL ===' % (len(PASS), len(FAIL)), flush=True)
    for f in FAIL:
        print('FAIL', f, flush=True)
    sys.exit(1 if FAIL else 0)


main()
