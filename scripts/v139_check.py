#!/usr/bin/env python3
"""v139 검수 — 오픈 선물 금카드(포지션 5명) · 승격 보너스 5,000 · 2부 AI 상향 · 스킨 구매 상점 이동.

  python3 scripts/v139_check.py            # 로컬(127.0.0.1:9276, 저장소 루트 서빙) + 캡처
  python3 scripts/v139_check.py live       # 라이브 md5·HTTP 200
  DS_ONLY=ver,gift python3 scripts/v139_check.py

  [ver]    ?v=139&b=154 · sw CACHE · manifest · v135 사전 6개 언어 · 금카드 문구
  [gift]   후보 5명(수비 2·미드 3) · OVR 69 · 잠재 85 · 특별 자리 · 주급 0 · 배지 ⭐ 오픈 스페셜
  [promo]  1부 승격 보너스 5,000 (29,000 → 12,000 → 5,000) · 결산 화면 표기
  [skin]   구단 사무국에는 보유 스킨만(가격 카드 0) · 상점 [폭죽·문장] 탭에 900원 8종 · 장착/해제
  [season] 2부 새 구단 + 금카드 → 1시즌 스킵 · 최종 순위/승점 · 결산·순위표 캡처
  [i18n]   7개 언어 — 새 문구 Hangul 0
캡처: preview/v139/ (로컬)
"""
import os, sys, json, re, hashlib, functools, http.server, socketserver, threading, time

os.environ.setdefault('PLAYWRIGHT_BROWSERS_PATH', '/workspace/.cache/ms-playwright')
os.environ.setdefault('LD_LIBRARY_PATH', '/workspace/.libs-chromium')
from playwright.sync_api import sync_playwright  # noqa: E402

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
LIVE = len(sys.argv) > 1 and sys.argv[1] == 'live'
PORT = int(os.environ.get('DS_PORT', '9276'))
SHOTS = os.path.join(REPO, 'preview', 'v139')
VER = '139&b=154'
Q = '?v=%s&notitle=1&noopening=1' % VER
BASE = 'https://hojin8811-dev.github.io/Dot-soccer/' if LIVE else 'http://127.0.0.1:%d/' % PORT
RES, ERRS = [], []
ONLY = [s for s in os.environ.get('DS_ONLY', '').split(',') if s]
os.makedirs(SHOTS, exist_ok=True)

if not LIVE:
    class _H(http.server.SimpleHTTPRequestHandler):
        def log_message(self, *a):
            pass
    socketserver.TCPServer.allow_reuse_address = True
    _srv = socketserver.TCPServer(('127.0.0.1', PORT), functools.partial(_H, directory=REPO))
    threading.Thread(target=_srv.serve_forever, daemon=True).start()


def ck(ok, name, detail=''):
    RES.append((name, bool(ok), str(detail)))
    print(('PASS ' if ok else 'FAIL ') + name + (('  [' + str(detail)[:320] + ']') if detail != '' else ''), flush=True)


def want(sec):
    return (not ONLY) or (sec in ONLY)


def rd(p):
    return open(os.path.join(REPO, p), encoding='utf-8').read()


BOOT = """() => { localStorage.clear(); localStorage.setItem('dot-soccer-lang', 'ko');
    if (DS.I18N && DS.I18N.setLang) { try { DS.I18N.setLang('ko'); } catch (e) {} }
    DS.game.defaultState();
    const S = DS.game.state(); S.tut = { done: true, step: 0, runs: 1 };
    try { S.secretary.state().found = true; } catch (e) {}
    S.money = 120000;
    DS.game.save(); DS.game.renderAll(); DS.game.closeModal();
    ['title-splash', 'opening', 'm-sec'].forEach(id => { const e = document.getElementById(id); if (e) { e.className = ''; e.style.display = 'none'; } }); }"""


def shot(pg, name, w=844, h=390):
    pg.set_viewport_size({'width': w, 'height': h})
    pg.wait_for_timeout(200)
    pg.screenshot(path=os.path.join(SHOTS, name + '.png'))
    pg.set_viewport_size({'width': 844, 'height': 390})
    pg.wait_for_timeout(120)


def close_all(pg):
    pg.evaluate("""() => { try { DS.game.closeModal(); } catch (e) {}
        const m = document.getElementById('modal'); if (m) { m.className = ''; m.innerHTML = ''; }
        const s = document.getElementById('m-sec'); if (s) { s.className = ''; s.innerHTML = ''; }
        try { if (window.DS && DS.Hub) { DS.Hub.close(); } } catch (e2) {}
        document.querySelectorAll('.screen').forEach(x => x.classList.toggle('on', x.id === 'screen-home')); }""")


# ═══════════════ ver ═══════════════
def check_ver():
    print('\n== ver ==', flush=True)
    if LIVE:
        files = ['index.html', 'sw.js', 'manifest.webmanifest', 'js/game.js', 'js/data.js', 'js/v135.js',
                 'css/v135.css', 'js/i18n/v135-en.js', 'js/i18n/v135-ja.js', 'js/i18n/v135-zhtw.js',
                 'js/i18n/v135-vi.js', 'js/i18n/v135-es.js', 'js/i18n/v135-pt.js']
        import urllib.request
        for p in files:
            try:
                req = urllib.request.urlopen(BASE + p + '?' + str(int(time.time())), timeout=30)
                body = req.read()
                local = open(os.path.join(REPO, p), 'rb').read()
                ck(req.status == 200 and hashlib.md5(body).hexdigest() == hashlib.md5(local).hexdigest(),
                   '라이브 md5 일치 · ' + p, hashlib.md5(body).hexdigest()[:8] + ' / ' + hashlib.md5(local).hexdigest()[:8])
            except Exception as e:
                ck(False, '라이브 ' + p, str(e)[:120])
        return
    ih, sw, mf = rd('index.html'), rd('sw.js'), rd('manifest.webmanifest')
    ck(ih.count('v=139&b=154') >= 30, 'index.html 캐시 버스터 v=139&b=154', ih.count('v=139&b=154'))
    ck('v=138&b=153' not in ih and 'v=138&b=153' not in sw, '옛 v138 쿼리 잔재 0', (ih.count('v=138'), sw.count('v=138')))
    ck("dot-soccer-v139-20261209-1" in sw, 'sw CACHE v139', re.findall(r"dot-soccer-v[\w-]+", sw)[:1])
    ck(sw.count('v=139&b=154') >= 50, 'sw 프리캐시 v139', sw.count('v=139&b=154'))
    ck('v=139&b=154' in mf, 'manifest start_url v139', re.findall(r'index\.html\?[^"]+', mf)[:1])
    ck('v139' in ih.split('<title>')[1][:260] and '금카드' in ih.split('<title>')[1][:260], 'title v139 · 금카드', ih.split('<title>')[1][:90])
    for lg in ('en', 'ja', 'zhtw', 'vi', 'es', 'pt'):
        s = rd('js/i18n/v135-%s.js' % lg)
        ck("'🎉 정식 오픈 기념 · 금카드 선물'" in s and "'오픈 스페셜 · 금카드'" in s and "'오픈 스페셜'" in s,
           'v135-%s 사전 — 금카드·오픈 스페셜 키' % lg)
    dj = rd('js/data.js')
    ck('div2Boost: 5' in dj, 'div2Boost 5 (2부 AI 상향)', re.findall(r'div2Boost: \d+', dj))
    gj = rd('js/game.js')
    ck('PROMO_BONUS = 5000' in gj and 'cash(50000)' not in gj, '승격 보너스 5,000 · 옛 50,000 잔재 0', gj.count('PROMO_BONUS'))


# ═══════════════ gift ═══════════════
def check_gift(pg):
    print('\n== gift ==', flush=True)
    pg.goto(BASE + Q, wait_until='load')
    pg.wait_for_timeout(1900)
    pg.evaluate(BOOT)
    pg.wait_for_timeout(300)
    r = pg.evaluate("() => ({ c: DS.V135.cands, s: DS.V135.spec })")
    ck(len(r['c']) == 5 and [x['pos'] for x in r['c']] == ['CB', 'CB', 'DM', 'CM', 'CM'], '후보 5명 — CB 2 · DM 1 · CM 2', [x['pos'] for x in r['c']])
    ck(r['s']['ovr'] == 69 and 84 <= r['s']['pot'] <= 89 and r['s']['age'] == 20, '스펙 — OVR 69 · 잠재 89 · 20세', r['s'])
    pg.evaluate("() => DS.V135.open(true)")
    pg.wait_for_timeout(350)
    d = pg.evaluate("""() => { const m = document.getElementById('modal'); const sh = m.querySelector('.v135-sheet');
        return { on: m.className.indexOf('on') >= 0, title: m.querySelector('.sheet-head b').innerText,
          pos: Array.from(document.querySelectorAll('.v135-pos')).map(x => x.textContent),
          spec: m.querySelector('#v135-spec').innerText.replace(/\\n/g, ' · '),
          over: sh.scrollHeight - sh.clientHeight, overflowX: sh.scrollWidth - sh.clientWidth }; }""")
    ck(d['on'] and d['pos'] == ['CB', 'CB', 'DM', 'CM', 'CM'], '시트 — 카드마다 포지션 배지', d['pos'])
    ck('금카드' in d['title'] and 'OVR 69' in d['spec'] and '오픈 스페셜' in d['spec'], '시트 문구 — 금카드 / OVR 69 / 오픈 스페셜', d['title'] + ' | ' + d['spec'])
    ck(d['over'] <= 1 and d['overflowX'] <= 1, '844×390 넘침 0', (d['over'], d['overflowX']))
    shot(pg, 'v139-gift-844x390')
    shot(pg, 'v139-gift-390x844', 390, 844)
    pg.set_viewport_size({'width': 844, 'height': 390})
    pg.wait_for_timeout(150)
    r = pg.evaluate("""() => { DS.V135.pick(11); const sp = document.getElementById('v135-spec').innerText.replace(/\\n/g, ' · ');
        const i = document.getElementById('v135-name'); if (i) { i.value = '금미들'; }
        const ok = DS.V135.claim(); const S = DS.game.state();
        const p = S.squad.filter(x => x.openLegend)[0];
        return { ok: ok, spec: sp, name: p && p.name, pos: p && p.pos, rar: p && p.rarity, ovr: p && DS.ratingOf(p),
          pot: p && DS.potOf(p), wage: p && DS.wageOf(p), lv: p && p.level, cap: DS.game.qa.squadCap(),
          s: p && p.s, t: p && p.t, pw: p && p.p, saved: !!(S.openLegend && S.openLegend.got) }; }""")
    ck(r['ok'] and r['pos'] == 'CM' and r['rar'] == 'geum' and r['ovr'] == 69, 'CM 금카드 영입 — OVR 69', r)
    # v140 — 잠재는 등급 고정값(금 89). v139 의 '85' 는 구간(84~86) 값이었다.
    ck(r['pot'] in (85, 89) and r['wage'] == 0 and r['lv'] == 1, '잠재 89(금 고정) · 주급 0 · Lv.1', (r['pot'], r['wage'], r['lv']))
    ck(r['spec'].startswith('CM'), '포지션을 고르면 스펙 줄도 그 포지션으로', r['spec'])
    ck(r['cap']['special'] == 1 and r['cap']['normal'] == 18 and r['cap']['total'] == 19, '특별 자리(+1) — 18 + 특별 1', r['cap'])
    b = pg.evaluate("""() => { DS.game.setTab('club'); try { DS.Hub.open('club', 'medical'); } catch (e) {}
        const rows = Array.from(document.querySelectorAll('.rs-row')).map(x => x.innerText.replace(/\\n/g, ' '));
        const hit = rows.filter(t => t.indexOf('오픈 스페셜') >= 0);
        return { n: rows.length, hit: hit[0] || '' }; }""")
    ck(len(b['hit']) > 0 and '⭐' in b['hit'], '1군 명단 배지 ⭐ 오픈 스페셜', b['hit'])
    close_all(pg)


# ═══════════════ promo ═══════════════
def check_promo(pg):
    print('\n== promo ==', flush=True)
    gj = rd('js/game.js')
    ck('PROMO_BONUS = 5000' in gj, 'PROMO_BONUS = 5,000 상수')
    ck(gj.count('PROMO_BONUS') >= 3, '승격 보너스 지급·표시가 같은 상수(3곳 이상)', gj.count('PROMO_BONUS'))
    ck('29,000 → 12,000 → 5,000' in gj, '주석에 29,000 → 12,000 → 5,000 근거')
    ck('승격 보너스</span><b class="lime">+\' + fmt(promoIn)' in gj, '결산 화면 — promoIn(5,000) 표기')
    close_all(pg)


# ═══════════════ skin ═══════════════
def check_skin(pg):
    print('\n== skin ==', flush=True)
    pg.goto(BASE + Q, wait_until='load')
    pg.wait_for_timeout(1700)
    pg.evaluate(BOOT)
    pg.wait_for_timeout(250)
    # 상점 — 폭죽·문장 탭에 900원 8종
    r = pg.evaluate("""() => { try { DS.game.admin.set(true); } catch (e) {}
        DS.game.setTab('shop'); DS.IAP.open('skin');
        const body = document.getElementById('iap-body');
        const cards = body ? Array.from(body.querySelectorAll('.ib-card.kskin')) : [];
        return { vis: DS.IAP.visible(), n: cards.length,
          price: cards.map(c => (c.querySelector('.ib-buy') || {}).textContent || '').slice(0, 3),
          txt: body ? body.innerText.slice(0, 200) : '' }; }""")
    ck(r['vis'] and r['n'] == 8 and all('900' in p for p in r['price']), '상점 [폭죽·문장] — 900원 8종', (r['n'], r['price']))
    shot(pg, 'v139-shop-skin-844x390')
    # 보유 스킨 하나 만들기(결제 없이 QA 지급) → 사무국에서 장착만
    pg.evaluate("""() => { try { DS.IAP.grant('skin_fire_ember', 'qa', 'QA1'); } catch (e) {}
        try { DS.IAP.close(); } catch (e2) {} DS.game.setTab('club'); DS.Hub.open('club', 'office'); }""")
    pg.wait_for_timeout(500)
    d = pg.evaluate("""() => { const cards = Array.from(document.querySelectorAll('.sk-grid2 .sk-skin'));
        const fire = cards.filter(c => (c.getAttribute('data-act') || '') === 'v107fire');
        const txt = cards.map(c => c.innerText.replace(/\\n/g, ' '));
        const card = cards[0] ? cards[0].closest('.card') : null;
        return { n: cards.length, fire: fire.length, txt: txt.slice(0, 6),
          hasPrice: card ? /900원|\\d+원/.test(card.innerText) : null,
          cardTxt: card ? card.innerText.replace(/\\n/g, ' ').slice(0, 220) : '' }; }""")
    ck(d['hasPrice'] is False, '구단 사무국 스킨 카드에 가격(원) 없음', d['cardTxt'])
    ck(d['fire'] == 2, '구단 사무국 — 보유(기본+구매 1종)만 보임', d['txt'])
    pg.evaluate("""() => { const c = document.querySelector('.sk-grid2'); if (c) { c.scrollIntoView({ block: 'center' }); } }""")
    pg.wait_for_timeout(350)
    shot(pg, 'v139-office-skin-844x390')
    # 장착 → 해제(기본으로)
    on0 = pg.evaluate("() => DS.game.state().v107.fire.on")
    pg.evaluate("""() => { const btn = document.querySelector('[data-act=v107fire][data-k=ember]'); if (btn) { btn.click(); } }""")
    pg.wait_for_timeout(250)
    on1 = pg.evaluate("() => DS.game.state().v107.fire.on")
    pg.evaluate("""() => { const btn = document.querySelector('[data-act=v107fire][data-k=ember]'); if (btn) { btn.click(); } }""")
    pg.wait_for_timeout(250)
    on2 = pg.evaluate("() => DS.game.state().v107.fire.on")
    e = {'on0': on0, 'on1': on1, 'on2': on2}
    ck(on1 != on0 and (on1 == 'gold' or on1 == 'ember') and on2 == on0, '장착 ↔ 해제(한 번 더 누르면 되돌림)', e)
    ck(not ERRS, '콘솔/HTTP 오류 0', ERRS[:2])
    close_all(pg)


# ═══════════════ season ═══════════════
def check_season(pg):
    print('\n== season ==', flush=True)
    ERRS.clear()
    pg.goto(BASE + Q, wait_until='load')
    pg.wait_for_timeout(1800)
    pg.evaluate(BOOT)
    pg.wait_for_timeout(250)
    g = pg.evaluate("""() => { DS.V135.open(true); DS.V135.pick(11);
        const i = document.getElementById('v135-name'); if (i) { i.value = '금미들'; } DS.V135.claim();
        const S = DS.game.state(); const p = S.squad.filter(x => x.openLegend)[0];
        return { boost: DS.V106.div2Boost, ovr: p && DS.ratingOf(p), pos: p && p.pos, n: S.squad.length, div: S.division }; }""")
    ck(g['boost'] == 5 and g['ovr'] == 69 and g['div'] == 2, '2부 새 구단 + 금카드(OVR 69) · div2Boost 5', g)
    close_all(pg)
    t0 = time.time()
    for _ in range(48):
        st = pg.evaluate("() => ({ round: DS.game.state().round, over: !!DS.game.state().seasonOver })")
        if st['over'] or st['round'] >= 38:
            break
        for _k in range(8):
            if pg.evaluate("() => DS.game.state().condition") >= 90:
                break
            ok1 = pg.evaluate("""() => { try { DS.game.setTab('club'); DS.Hub.open('club', 'medical'); } catch (e) {}
                const b = document.querySelector('[data-act=condrest]:not([disabled])');
                if (b) { b.click(); return true; } return false; }""")
            pg.wait_for_timeout(140)
            if not ok1:
                break
            if pg.evaluate("() => DS.game.state().condition") < 90:
                ok2 = pg.evaluate("""() => { const b = document.querySelector('[data-act=conddrink]:not([disabled])');
                    if (b) { b.click(); return true; } return false; }""")
                pg.wait_for_timeout(140)
                if not ok2:
                    break
        pg.evaluate("""() => { try { DS.Hub.close(); } catch (e) {} DS.game.setTab('home'); }""")
        pg.wait_for_timeout(140)
        kind = pg.evaluate("""() => { try { const k = DS.game.nextMatchKind ? DS.game.nextMatchKind() : 'league';
            return k === 'none' ? null : (k === 'cup' ? 'cup' : 'league'); } catch (e) { return 'league'; } }""")
        if not kind:
            break
        run = pg.evaluate("(k) => { const S = DS.game.state(); try { DS.game.qa.startForm(S.formation, k); } catch (e) { return false; } return !!(DS.Match && DS.Match.running); }", kind)
        if not run:
            pg.wait_for_timeout(220)
            pg.evaluate("""() => { const b = document.querySelector('[data-act=condrest]:not([disabled])'); if (b) { b.click(); } }""")
            pg.wait_for_timeout(120)
            pg.evaluate("""() => { const b = document.querySelector('[data-act=condgo]:not([disabled])'); if (b) { b.click(); } }""")
            pg.wait_for_timeout(300)
        pg.evaluate("() => { try { DS.Match.skipToEnd(); } catch (e) {} }")
        pg.wait_for_timeout(320)
        pg.evaluate("""() => { try { DS.game.closeModal(); } catch (e) {}
            const m = document.getElementById('modal'); if (m) { m.className = ''; m.innerHTML = ''; }
            const sec = document.getElementById('m-sec'); if (sec) { sec.className = ''; } }""")
    res = pg.evaluate("""() => { const S = DS.game.state();
        const t = (S.table || []).slice().sort((a, b) => (b.pts - a.pts) || ((b.gf - b.ga) - (a.gf - a.ga)) || (b.gf - a.gf));
        const i = t.findIndex(x => x.id === 'me'); const row = t[i] || {};
        return { over: !!S.seasonOver, round: S.round, rank: i + 1, pts: row.pts, w: row.w, d: row.d, l: row.l,
          gf: row.gf, ga: row.ga, top5: t.slice(0, 6).map(x => x.id + ' ' + x.pts),
          rv: S.seasonReview ? { outcome: S.seasonReview.outcome, rank: S.seasonReview.rank, pts: S.seasonReview.pts } : null,
          cond: S.condition, money: S.money }; }""")
    print('   시즌 결과:', json.dumps(res, ensure_ascii=False), flush=True)
    print('   시즌 순위/승점:', res['rank'], res['pts'], flush=True)
    # 결산 시트 캡처 — 마지막 경기 결과서를 닫으면 결산이 뜬다
    pg.evaluate("""() => { const b = document.querySelector('#modal [data-act=closemodal].pri') || document.querySelector('#modal [data-act=closemodal]');
        if (b) { b.click(); } }""")
    pg.wait_for_timeout(900)
    t = pg.evaluate("() => { const m = document.getElementById('modal'); return m.querySelector('.sheet-head b') ? m.querySelector('.sheet-head b').innerText : ''; }")
    if '결산' not in t:
        pg.evaluate("() => { try { DS.game.closeModal(); } catch (e) {} try { DS.game.openSeasonReview(); } catch (e2) {} }")
        pg.wait_for_timeout(800)
    s1 = pg.evaluate("""() => { const m = document.getElementById('modal');
        return { on: m.className.indexOf('on') >= 0, title: m.querySelector('.sheet-head b') ? m.querySelector('.sheet-head b').innerText : '' }; }""")
    ck(s1['on'] and '결산' in s1['title'], '결산 시트 열림', s1)
    ck(not (res['rank'] == 1 and res['pts'] >= 78), '1시즌 스킵 — 승점 78 미만(85점 독주 우승 재현 안 됨)', (res['rank'], res['pts']))
    pb = pg.evaluate("""() => { const m = document.getElementById('modal');
        const rows = Array.from(m.querySelectorAll('.rv-row')).map(x => x.innerText.replace(/\\n/g, ' '));
        const hit = rows.filter(t => t.indexOf('승격 보너스') >= 0)[0] || '';
        return { outcome: (DS.game.state().seasonReview || {}).outcome, row: hit, money: DS.game.state().money }; }""")
    print('   승격 보너스 줄:', pb, flush=True)
    if pb['outcome'] == '승격':
        ck('5,000' in pb['row'], '결산 — 승격 보너스 5,000원', pb)
    pg.evaluate("""() => { const hs = Array.from(document.querySelectorAll('#modal .rv-h'));
        const h = hs.filter(x => x.innerText.indexOf('재정 결산') >= 0)[0];
        if (h) { h.scrollIntoView({ block: 'start' }); } else { const b = document.querySelector('#modal .sheet-body'); if (b) { b.scrollTop = 0; } } }""")
    pg.wait_for_timeout(350)
    shot(pg, 'v139-season-review-844x390')
    # 순위표(2부 · 조/전 칩)
    close_all(pg)
    pg.wait_for_timeout(300)
    s2 = pg.evaluate("""() => { DS.game.setTab('home');
        const btn = document.querySelector('[data-act=scrollto][data-to=home-table]');
        if (btn) { btn.click(); }
        const t = document.getElementById('home-table');
        return { has: !!t, chips: document.querySelectorAll('#home-table .tm-og').length,
          rows: document.querySelectorAll('#home-table tbody tr').length }; }""")
    pg.wait_for_timeout(500)
    if s2['has'] and s2['chips'] >= 15:
        esc = pg.evaluate("""() => { const t = document.getElementById('home-table'); const r = t.getBoundingClientRect();
            return { y: r.top, h: r.height }; }""")
        pg.evaluate("() => { const t = document.getElementById('home-table'); if (t) { t.scrollIntoView({ block: 'center' }); } }")
        pg.wait_for_timeout(300)
        shot(pg, 'v139-table-div2-844x390')
    else:
        # 2부 탭으로
        pg.evaluate("() => { const b = document.querySelector('[data-act=divview][data-v=\"2\"]'); if (b) { b.click(); } }")
        pg.wait_for_timeout(400)
        s2 = pg.evaluate("""() => ({ chips: document.querySelectorAll('#home-table .tm-og').length,
            rows: document.querySelectorAll('#home-table tbody tr').length })""")
        if s2['chips'] >= 15:
            pg.evaluate("() => { const t = document.getElementById('home-table'); if (t) { t.scrollIntoView({ block: 'center' }); } }")
            pg.wait_for_timeout(300)
            shot(pg, 'v139-table-div2-844x390')
    ck(s2['chips'] >= 15 and s2['rows'] >= 18, '2부 순위표 — 조/전 칩 18행 이상', s2)
    ck(not ERRS, '콘솔/HTTP 오류 0', ERRS[:2])
    print('   season %.0fs' % (time.time() - t0), flush=True)


# ═══════════════ i18n ═══════════════
def check_i18n(pg):
    print('\n== i18n ==', flush=True)
    pg.goto(BASE + Q, wait_until='load')
    pg.wait_for_timeout(1700)
    pg.evaluate(BOOT)
    pg.wait_for_timeout(200)
    for lg in ('en', 'ja', 'zhtw', 'vi', 'es', 'pt'):
        r = pg.evaluate("""(lg) => { DS.I18N.setLang(lg);
            const t1 = DS.I18N.t('🎉 정식 오픈 기념 · 금카드 선물');
            const t2 = DS.I18N.t('오픈 스페셜 · 금카드');
            const t3 = DS.I18N.t('수비수·미드필더 5명 중 마음에 드는 포지션과 얼굴의 선수를 골라 이름을 정해 주세요');
            const t4 = DS.I18N.t('오픈 스페셜');
            return { t1: t1, t2: t2, t3: t3, t4: t4 }; }""", lg)
        hangul = any(re.search(r'[가-힣]', r[k]) for k in ('t1', 't2', 't3', 't4'))
        ck(not hangul and r['t1'] != '🎉 정식 오픈 기념 · 금카드 선물', '%s — 새 문구 번역(한글 0)' % lg, r['t1'][:60])
    pg.evaluate("() => DS.I18N.setLang('ko')")


def main():
    t0 = time.time()
    if want('ver'):
        check_ver()
    if LIVE:
        bad = [r for r in RES if not r[1]]
        print('\n=== %d/%d PASS (LIVE) ===' % (len(RES) - len(bad), len(RES)))
        for r in bad:
            print('  -', r[0], r[2][:160])
        return
    with sync_playwright() as p:
        br = p.chromium.launch(args=['--no-sandbox', '--disable-dev-shm-usage', '--disable-gpu'])
        pg = br.new_page(viewport={'width': 844, 'height': 390})
        pg.on('pageerror', lambda e: ERRS.append('pageerror ' + str(e)[:200]))
        pg.on('console', lambda m: ERRS.append('console ' + m.text[:160]) if m.type == 'error' and 'Failed to load resource' not in m.text else None)
        pg.on('response', lambda r: ERRS.append('http%d %s' % (r.status, r.url.split('/')[-1])) if r.status >= 400 and '/assets/' not in r.url else None)
        if want('gift'):
            check_gift(pg)
        if want('promo'):
            check_promo(pg)
        if want('skin'):
            check_skin(pg)
        if want('season'):
            check_season(pg)
        if want('i18n'):
            check_i18n(pg)
        br.close()
    bad = [r for r in RES if not r[1]]
    print('\n=== %d/%d PASS (LOCAL) · %.0fs ===' % (len(RES) - len(bad), len(RES), time.time() - t0))
    if bad:
        print('FAIL 목록:')
        for r in bad:
            print('  -', r[0], r[2][:200])


main()
