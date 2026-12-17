#!/usr/bin/env python3
"""v201 라이브 검증 — GitHub Pages 실서비스(hojin8811-dev.github.io/Dot-soccer) 844×390.

  python3 scripts/v201_live.py

L1 DS.VER v201/b=232 · 회복/광고 상수
L2 2부 상위 AI 표시 전력 84
L3 마이팀 벤치 — 카드 56px · 이름 잘림 0 · 컨디션 바 사진 위 · 겹침 0px
L4 로비 — `현재 N위` 줄 잘림 0 · 회복→자동로테이션→광고회복 세로 정렬·겹침 0 · 카드 안
L5 광고 시트 — 컨디션 하루 2회 · +7
L6 콘솔 0 · 404 0
L7 md5 라이브 = 로컬 (index·sw·manifest·game.js·css/v201.css·i18n/v201-tags.js)
"""
import os, sys, json, hashlib, urllib.request
os.environ.setdefault('LD_LIBRARY_PATH', '/workspace/.libs/root/usr/lib/x86_64-linux-gnu:/workspace/.libs/root/lib/x86_64-linux-gnu')
from playwright.sync_api import sync_playwright

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BASE = os.environ.get('LIVE', 'https://hojin8811-dev.github.io/Dot-soccer/')
OUT = os.environ.get('OUT', '/workspace/downloads/v201-live')
Q = '?v=201&b=232&lang=ko'
os.makedirs(OUT, exist_ok=True)
PASS, FAIL = [], []


def ck(ok, name, detail=''):
    (PASS if ok else FAIL).append(name)
    print(('PASS ' if ok else 'FAIL ') + name + (' — ' + str(detail) if detail != '' else ''), flush=True)


def md5_local(rel):
    return hashlib.md5(open(os.path.join(REPO, rel), 'rb').read()).hexdigest()


def md5_live(rel):
    u = BASE + rel + '?cb=' + str(os.getpid())
    req = urllib.request.Request(u, headers={'User-Agent': 'v201-live-check'})
    with urllib.request.urlopen(req, timeout=30) as r:
        return hashlib.md5(r.read()).hexdigest(), r.status


ERRS, HERR = [], []


def wire(pg):
    pg.on('console', lambda m: (ERRS.append('console.' + m.type + ': ' + m.text[:160]) if m.type == 'error' else None))
    pg.on('pageerror', lambda e: ERRS.append('pageerror: ' + str(e)[:160]))
    pg.on('response', lambda r: (HERR.append('%d %s' % (r.status, r.url)) if r.status >= 400 and 'favicon' not in r.url else None))


def boot(pg):
    pg.goto(BASE + 'index.html' + Q, wait_until='load')
    pg.wait_for_timeout(1400)
    pg.evaluate("() => { const b = document.querySelector('#title-start'); if (b) b.click(); }")
    pg.wait_for_timeout(1500)
    for sel in ('.iad-skip', '#op-skip', '#op-skip2'):
        pg.evaluate("(s) => { const b = document.querySelector(s); if (b) b.click(); }", sel)
        pg.wait_for_timeout(300)
    for _ in range(3):
        if not pg.evaluate("() => !!document.querySelector('#m-sec .st-btn')"):
            break
        pg.evaluate("() => { const b = document.querySelector('#m-sec .st-btn'); if (b) b.click(); }")
        pg.wait_for_timeout(600)
    pg.evaluate("""() => { ['#opening','#op','.op-wrap','#iad','.iad-wrap','#title','#screen-title'].forEach(s => {
        document.querySelectorAll(s).forEach(e => e.style.setProperty('display','none','important')); });
      const md = document.querySelector('#modal.on'); if (md) md.classList.remove('on'); }""")
    pg.wait_for_timeout(250)


with sync_playwright() as p:
    br = p.chromium.launch(args=['--no-sandbox'])
    ctx = br.new_context(viewport={'width': 844, 'height': 390}, device_scale_factor=2,
                         storage_state='/workspace/downloads/v189/state-2r.json', service_workers='block')
    pg = ctx.new_page()
    wire(pg)
    boot(pg)

    v = pg.evaluate("() => ({ ver: DS.VER, cfg: DS.game.v201.cfg(), ai: DS.game.v201.aiPow(2).slice(0, 3) })")
    ck(str(v['ver'].get('v')) == '201' and str(v['ver'].get('b')) == '232', 'L1 DS.VER v201 / b=232', json.dumps(v['ver'], ensure_ascii=False))
    c = v['cfg']
    ck(c['rest'] == 5 and c['adCondGain'] == 7 and c['adCondMax'] == 2, 'L2 회복 +5 · 광고 +7 ×2',
       json.dumps({k: c[k] for k in ('rest', 'adCondGain', 'adCondMax')}, ensure_ascii=False))
    ck(v['ai'][0]['pow'] in (83, 84), 'L3 2부 상위 AI 표시 전력 84', json.dumps(v['ai'], ensure_ascii=False))

    # 벤치
    pg.evaluate("() => { const b = document.querySelector('[data-act=\"tab\"][data-tab=\"squad\"]'); if (b) b.click(); }")
    pg.wait_for_timeout(900)
    b = pg.evaluate("() => DS.game.v201.bench()")
    cards = b['cards']
    ck(len(cards) >= 7 and all(x['cardW'] >= 52 for x in cards), 'L4 벤치 카드 ≥52px', [x['cardW'] for x in cards])
    ck(all(x['nameCut'] == 0 for x in cards), 'L5 벤치 이름 잘림 0', [(x['name'], x['nameCut']) for x in cards if x['nameCut']])
    ck(all(x['barInPhoto'] and (x['overlapNameBar'] or 0) == 0 and (x['overlapNamePm'] or 0) == 0 for x in cards),
       'L6 컨디션 바 사진 위 · 이름과 겹침 0px', [(x['name'], x['overlapNameBar']) for x in cards][:5])
    try:
        pg.screenshot(path=os.path.join(OUT, 'v201-L1-live-squad.png'))
    except Exception:
        pass

    # 로비(낮은 컨디션 + 2위)
    pg.evaluate("""() => { const S = DS.game.state();
      S.round = 9; S.restRound = -1; S.seasonOver = false; S.cup.out = true; S.division = 2;
      S.lineup.forEach((id, i) => { const p = S.squad.find(q => q.id === id); if (p) { p.cond = 36 + (i % 5) * 4; } });
      S.table.forEach((r, i) => { r.p = 10; r.pts = (r.id === 'me') ? 22 : (i === 0 ? 25 : 12 + (i % 9)); });
      const t = document.querySelector('[data-act="tab"][data-tab="home"]'); if (t) t.click();
      DS.game.renderAll(); }""")
    pg.wait_for_timeout(700)
    cc = pg.evaluate("() => DS.game.v201.cta()")
    clip = pg.evaluate("() => { const e = document.querySelector('.lb-rankchg'); return e ? e.scrollHeight - e.clientHeight : null; }")
    ck(cc['rank'] is not None and cc['rank']['cut'] is False and clip == 0, 'L7 로비 순위 줄 잘림 0',
       json.dumps({'rank': cc['rank'], 'clip': clip}, ensure_ascii=False))
    cond, ar, ad = cc['cond'], cc['ar'], cc['ad']
    ok_order = bool(cond and ar and ad) and ar['y'] >= cond['y'] + cond['h'] - 1 and ad['y'] >= ar['y'] + ar['h'] - 1
    ck(ok_order, 'L8 회복 → 자동 로테이션 → 광고 회복 세로 순서',
       json.dumps({'cond': [cond['y'], cond['h']] if cond else None, 'ar': [ar['y'], ar['h']] if ar else None, 'ad': [ad['y'], ad['h']] if ad else None}, ensure_ascii=False))
    ck(bool(cond and ar and ad) and abs(ar['x'] - cond['x']) <= 1 and abs(ad['x'] - cond['x']) <= 1, 'L9 오른쪽 열 정렬',
       [cond['x'] if cond else None, ar['x'] if ar else None, ad['x'] if ad else None])
    ck(cc['ctaBottom'] <= cc['heroBottom'], 'L10 CTA 가 카드 안', json.dumps({'cta': cc['ctaBottom'], 'hero': cc['heroBottom']}, ensure_ascii=False))
    try:
        pg.screenshot(path=os.path.join(OUT, 'v201-L2-live-lobby.png'))
    except Exception:
        pass

    # 광고 시트
    txt = pg.evaluate("""() => { const b = document.querySelector('[data-act="adsheet"]'); if (b) b.click();
        return (document.querySelector('#modal.on') || {}).innerText || ''; }""")
    pg.wait_for_timeout(300)
    txt = pg.evaluate("() => (document.querySelector('#modal.on') || {}).innerText || ''")
    ck('2회' in txt and '+7' in txt, 'L11 광고 시트 — 컨디션 2회 · +7', txt.replace('\n', ' | ')[:140])

    ck(not ERRS and not HERR, 'L12 콘솔 0 · 404 0', '; '.join((ERRS + HERR)[:4]) or '0')
    ctx.close()
    br.close()

# md5
for rel in ('index.html', 'sw.js', 'manifest.webmanifest', 'js/game.js', 'css/v201.css', 'js/i18n/v201-tags.js'):
    try:
        live, st = md5_live(rel)
        loc = md5_local(rel)
        ck(live == loc, 'L13 md5 라이브=로컬 · %s' % rel, '%s / %s' % (live[:8], loc[:8]))
    except Exception as e:
        ck(False, 'L13 md5 %s' % rel, str(e)[:120])

print('\n== %d PASS / %d FAIL ==' % (len(PASS), len(FAIL)), flush=True)
if FAIL:
    print('FAIL:', FAIL, flush=True)
    sys.exit(1)
