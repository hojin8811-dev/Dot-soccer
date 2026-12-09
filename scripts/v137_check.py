#!/usr/bin/env python3
"""꼬마일레븐 FC v137 검수 — 은퇴식 전용 일러스트 · 고별전 입장 수익(600/500/400) · 고별전 체력 소모 0.
로컬(http://127.0.0.1:8891)에서 844×390 으로 실측한다.
"""
import os, sys, json, re, time, subprocess, hashlib
os.environ.setdefault('PLAYWRIGHT_BROWSERS_PATH', '/workspace/.cache/ms-playwright')
LIBS = '/workspace/.libs-chromium'
os.environ['LD_LIBRARY_PATH'] = LIBS + (':' + os.environ['LD_LIBRARY_PATH'] if os.environ.get('LD_LIBRARY_PATH') else '')
from playwright.sync_api import sync_playwright  # noqa: E402

REPO = os.environ.get('DS_ROOT') or os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SITE = REPO
PORT = int(os.environ.get('PORT', '8891'))
MODES = sys.argv[1:] or ['ver', 'retire', 'farewell', 'regress', 'i18n', 'legacy', 'legend']
LIVE = 'live' in MODES
SHOT = os.path.join(REPO, 'preview', 'v137')
os.makedirs(SHOT, exist_ok=True)
Q = '?v=137&b=152'
BASE = ('https://hojin8811-dev.github.io/Dot-soccer/' if LIVE else 'http://127.0.0.1:%d/' % PORT)
RES, ERRS = [], []


def chk(ok, msg, extra=''):
    RES.append((bool(ok), msg, str(extra)))
    print(('PASS ' if ok else 'FAIL ') + msg + (('  [' + str(extra)[:300] + ']') if extra != '' else ''), flush=True)


def hook(pg, bucket):
    pg.on('console', lambda m: bucket.append('console: ' + m.text[:200]) if m.type == 'error' else None)
    pg.on('pageerror', lambda e: bucket.append('pageerror: ' + str(e)[:240]))
    pg.on('response', lambda r: bucket.append('http%d %s' % (r.status, r.url)) if r.status >= 400 else None)


def fresh(pg):
    pg.goto(BASE + Q + '&notitle=1', wait_until='load')
    pg.wait_for_timeout(1600)
    pg.evaluate("""() => { localStorage.clear(); DS.game.defaultState();
        const S = DS.game.state(); S.tut = {done:true, step:0, runs:1};
        try { DS.game.secretary.state().found = true; } catch (e) { /* 무시 */ }
        if (DS.I18N && DS.I18N.setLang) { DS.I18N.setLang('ko'); }
        DS.game.save(); DS.game.renderAll(); DS.game.closeModal();
        const sec = document.getElementById('m-sec'); if (sec) { sec.className = ''; } }""")
    pg.wait_for_timeout(300)


def wait_report(pg, ms=14000):
    step = 120
    for _ in range(int(ms / step)):
        st = pg.evaluate("""() => ({ on: document.getElementById('modal').classList.contains('on'),
            body: !!document.querySelector('#modal .sheet-body') })""")
        if st['on'] and st['body']:
            return True
        pg.wait_for_timeout(step)
    return False


def vet_player(pg, idx=3):
    return pg.evaluate("""(idx) => { const S = DS.game.state(), G = DS.game;
        const p = S.squad.filter(x => x.pos !== 'GK')[idx];
        p.age = 33; p.years = 6; p.apps = 120; p.goals = 40; p.assists = 22; p.ovrMax = DS.ratingOf(p);
        S.money = 60000; G.save(); G.renderAll();
        return { id: p.id, name: p.name, age: p.age, pos: p.pos, apps: p.apps, goals: p.goals }; }""", idx)


# ─────────────────────────── ver ───────────────────────────
def check_ver():
    print('\n== ver: 버전 문자열 · 자산 규격 ==', flush=True)
    ih = open(os.path.join(SITE, 'index.html'), encoding='utf-8').read()
    sw = open(os.path.join(SITE, 'sw.js'), encoding='utf-8').read()
    mf = open(os.path.join(SITE, 'manifest.webmanifest'), encoding='utf-8').read()
    chk(ih.count('v=137&b=152') >= 20, 'index.html 캐시 버스터 v=137&b=152', ih.count('v=137&b=152'))
    chk('v=136&b=151' not in ih, 'index.html v136 잔재 0', ih.count('v=136&b=151'))
    chk('dot-soccer-v137-20261209-1' in sw, 'sw CACHE v137', re.findall(r"dot-soccer-v[\w-]+", sw)[:1])
    chk(sw.count('v=137&b=152') >= 50, 'sw 프리캐시 쿼리 v137', sw.count('v=137&b=152'))
    chk('v=137&b=152' in mf, 'manifest start_url v137', re.findall(r'index\.html\?[^"]+', mf)[:1])
    chk('v137' in ih and '고별전' in ih, 'index.html 제목·설명 v137(고별전)', 'v137' in ih)
    chk('css/v137.css' in ih and './css/v137.css?v=137&b=152' in sw, 'v137.css 로드·프리캐시', 'ok')
    # 이미지 규격
    from PIL import Image
    f = os.path.join(SITE, 'assets/story/story-retire.webp')
    im = Image.open(f)
    chk(im.size == (900, 600) and im.format == 'WEBP', 'story-retire.webp 900×600 webp', [im.size, im.format])
    chk(os.path.getsize(f) < 300000, 'story-retire.webp 용량 < 300KB', os.path.getsize(f))
    others = ['story-callup', 'story-release', 'story-national', 'story-offer']
    ok = all(Image.open(os.path.join(SITE, 'assets/story/%s.webp' % o)).size == (900, 600) for o in others)
    chk(ok, '기존 story-*.webp 규격 동일(900×600)', 'ok')
    js = open(os.path.join(SITE, 'js/game.js'), encoding='utf-8').read()
    chk('story-retire.webp' in js, 'game.js 가 story-retire.webp 를 참조', 'ok')
    chk(js.count('if (kind === \'farewell\') { base = 0; }') == 1, '고별전 금화 0 규칙 유지(base=0)', 'ok')


# ─────────────────────────── retire modal ───────────────────────────
def check_retire(pg):
    print('\n== retire: 은퇴식 일러스트 · 844×390 배치 ==', flush=True)
    fresh(pg)
    p = vet_player(pg)
    pg.evaluate("(id) => DS.game.v80.retireModal(id, 'coach')", p['id'])
    pg.wait_for_timeout(400)
    m = pg.evaluate("""() => {
        const sheet = document.querySelector('#modal .sheet');
        const body = document.querySelector('#modal .sheet-body');
        const art = document.querySelector('#modal .retire-art');
        const img = art ? art.querySelector('img') : null;
        const picks = [...document.querySelectorAll('#modal .staff-pick')];
        const goBtn = document.querySelector('#modal [data-act="retirego"]');
        const fwBtn = document.querySelector('#modal [data-act="farewellgo"]');
        const dedi = document.querySelector('#modal .retire-dedi');
        const br = body ? body.getBoundingClientRect() : null;
        const inBody = (el) => { if (!el) return null; const r = el.getBoundingClientRect();
            return { top: Math.round(r.top - br.top), bottom: Math.round(r.bottom - br.top), h: Math.round(r.height),
                     inside: r.top >= br.top - 1 && r.bottom <= br.bottom + 1 }; };
        return {
            sheetH: sheet ? Math.round(sheet.getBoundingClientRect().height) : 0,
            bodyH: body ? Math.round(body.clientHeight) : 0,
            scrollH: body ? Math.round(body.scrollHeight) : 0,
            scrollTop0: body ? body.scrollTop : -1,
            artBox: art ? { w: Math.round(art.getBoundingClientRect().width), h: Math.round(art.getBoundingClientRect().height) } : null,
            img: img ? { nw: img.naturalWidth, nh: img.naturalHeight, complete: img.complete, cw: Math.round(img.getBoundingClientRect().width), ch: Math.round(img.getBoundingClientRect().height), src: img.getAttribute('src') } : null,
            picks: picks.map(pp => inBody(pp)),
            go: inBody(goBtn), fw: inBody(fwBtn), dedi: dedi ? dedi.innerText : '',
            overflowX: body ? body.scrollWidth - body.clientWidth : -1
        }; }""")
    chk(m['img'] and m['img']['complete'] and m['img']['nw'] == 900, 'story-retire.webp 로드(900×600)', m['img'])
    chk(m['img'] and abs(m['img']['cw'] / max(1, m['img']['ch']) - 1.5) < 0.06, '일러스트 3:2 비율 유지(잘림 없음)', m['img'])
    chk(len(m['picks']) == 3, '전직 직책 카드 3개', len(m['picks']))
    chk(all(x and x['inside'] for x in m['picks']), '직책 카드 3개 모두 스크롤 없이 보인다(844×390)', m['picks'])
    chk(m['go'] and m['go']['inside'], '전직 실행 버튼이 잘리지 않는다', m['go'])
    chk(m['overflowX'] <= 0, '가로 넘침 없음', m['overflowX'])
    chk(m['scrollH'] <= m['bodyH'] + 4, '시트 세로 넘침 없음(스크롤 불필요)', [m['bodyH'], m['scrollH']])
    chk(m['dedi'] and '관중석' in m['dedi'], '헌정 한 줄 표시', m['dedi'])
    pg.screenshot(path=os.path.join(SHOT, 'v137-retire-844x390.png'))
    print('   retire metrics:', json.dumps({k: m[k] for k in ['sheetH', 'bodyH', 'scrollH', 'artBox']}, ensure_ascii=False), flush=True)
    pg.evaluate("() => DS.game.closeModal()")
    pg.wait_for_timeout(200)

    # 세로 390×844 에서도 잘리지 않는지
    pg.set_viewport_size({'width': 390, 'height': 844})
    pg.wait_for_timeout(300)
    pg.evaluate("(id) => DS.game.v80.retireModal(id, 'coach')", p['id'])
    pg.wait_for_timeout(300)
    v = pg.evaluate("""() => { const body = document.querySelector('#modal .sheet-body');
        const art = document.querySelector('#modal .retire-art img');
        const br = body.getBoundingClientRect(), r = art.getBoundingClientRect();
        return { ratio: +(r.width / Math.max(1, r.height)).toFixed(2), natural: art.naturalWidth,
                 overflowX: body.scrollWidth - body.clientWidth }; }""")
    chk(abs(v['ratio'] - 1.5) < 0.06 and v['overflowX'] <= 0, '세로 390×844 일러스트 비율·가로 넘침 없음', v)
    pg.screenshot(path=os.path.join(SHOT, 'v137-retire-390x844.png'))
    pg.evaluate("() => DS.game.closeModal()")
    pg.set_viewport_size({'width': 844, 'height': 390})
    pg.wait_for_timeout(250)


# ─────────────────────────── farewell ───────────────────────────
def run_farewell(pg, weaken=False):
    """고별전 1경기 — 결과·수입·체력을 실측해 돌려준다. weaken=True 면 전력을 1로 떨어뜨려 패배를 만든다."""
    fresh(pg)
    p = vet_player(pg)
    if weaken:
        pg.evaluate("""() => { const S = DS.game.state();
            S.squad.forEach(x => { x.s = 1; x.t = 1; x.p = 1; x.level = 0; x.exp = 0; x.subB = null; });
            DS.game.save(); }""")
    before = pg.evaluate("""() => { const S = DS.game.state();
        const cond = {}; S.squad.forEach(x => { cond[x.id] = (typeof x.cond === 'number' ? x.cond : null); });
        return { money: S.money, fans: S.fans, rep: S.v42.rep, round: S.round, teamCond: S.condition,
                 squad: cond, ids: S.squad.map(x => x.id) }; }""")
    pg.evaluate("(id) => DS.game.v80.farewellStart(id)", p['id'])
    pg.wait_for_timeout(1300)
    pg.evaluate("() => DS.Match.skipToEnd({maxMin: 115})")
    ok = wait_report(pg, 12000)
    if not ok:
        diag = pg.evaluate("""() => ({ running: !!(DS.Match && DS.Match.running),
            modal: document.getElementById('modal').className,
            rep: !!(DS.game.state().lastReport), kind: (DS.game.state().lastReport || {}).kind,
            ov: (document.getElementById('m-overlay') || {}).className,
            body: !!(document.querySelector('#modal .sheet-body')) })""")
        print('   diag:', diag, flush=True)
        try: pg.evaluate("() => { if (DS.Match && DS.Match.running) { DS.Match.skipToEnd({maxMin: 140}); } }")
        except Exception: pass
        ok = wait_report(pg, 12000)
    chk(ok, '고별전 결과서 표시', ok)
    pg.wait_for_timeout(300)
    r = pg.evaluate("""() => { const S = DS.game.state(), r = S.lastReport || {};
        const played = Object.keys(r.minutes || {});
        const cond = {}; S.squad.forEach(x => { cond[x.id] = (typeof x.cond === 'number' ? x.cond : null); });
        return { kind: r.kind, gf: r.homeScore, ga: r.awayScore, reward: r.reward,
                 f: r.farewell, cond: r.cond, money: S.money, fans: S.fans, rep: S.v42.rep,
                 round: S.round, teamCond: S.condition, squad: cond, played: played,
                 fw: DS.game.v80.farewell(),
                 text: (document.querySelector('#modal .sheet-body') || {}).innerText || '' }; }""")
    chk(r['kind'] == 'farewell', 'kind=farewell', r['kind'])
    win = r['gf'] > r['ga']; draw = r['gf'] == r['ga']
    gate = 600 if win else (500 if draw else 400)
    chk(r['reward'] == gate, '입장 수익 = %d원 (승600·무500·패400)' % gate, [r['gf'], r['ga'], r['reward']])
    chk(r['f'] and r['f']['money'] == gate, 'r.farewell.money 반영', r['f'])
    chk(r['money'] == before['money'] + gate, '실제 금고 증가 = 입장 수익(주급·기타 0)', [before['money'], r['money'], gate])
    chk(r['fw'] and r['fw'].get('money') == gate, 'S.v80.farewell.money 저장', r['fw'])
    chk(('입장 수익' in r['text']) and (str(gate) + '원' in r['text']), '결과서에 "입장 수익 %d원"' % gate, gate)
    chk(r['cond'] and r['cond'].get('noCost') is True and r['cond']['delta'] == 0, '결과서 cond: noCost · delta 0', r['cond'])
    chk(r['teamCond'] == before['teamCond'], '팀 컨디션 변동 0', [before['teamCond'], r['teamCond']])
    dropped = [i for i in before['ids'] if before['squad'][i] is not None and r['squad'][i] != before['squad'][i]]
    chk(len(dropped) == 0, '선수단 18명 개인 체력 변동 0', dropped[:5])
    chk('체력 소모 없음' in r['text'], '결과서 컨디션 줄 "고별전 — 체력 소모 없음"', 'ok')
    chk(r['round'] == before['round'], '리그 라운드 소모 없음', [before['round'], r['round']])
    chk(r['fans'] >= before['fans'] + 300 and r['rep'] >= before['rep'] + 20, '팬·명성 보상 유지', [before['fans'], r['fans'], r['rep']])
    pg.screenshot(path=os.path.join(SHOT, 'v137-farewell-result-844x390.png'))
    # 결과서 안의 고별전 카드(입장 수익) · 컨디션 줄을 화면에 올려 캡처
    pg.evaluate("""() => { const rows = [...document.querySelectorAll('#modal .rline')];
        const t = rows.find(r => r.innerText.indexOf('구단 헌정') >= 0);
        if (t) { t.scrollIntoView({block: 'center'}); } }""")
    pg.wait_for_timeout(250)
    pg.screenshot(path=os.path.join(SHOT, 'v137-farewell-card-844x390.png'))
    # 결과서 → 은퇴식 (고별전 완료 표시)
    pg.evaluate("() => { const b = document.querySelector('#modal [data-act=\"retire\"]'); if (b) b.click(); }")
    pg.wait_for_timeout(400)
    m2 = pg.evaluate("""() => { const t = (document.querySelector('#modal .sheet-body') || {}).innerText || '';
        return { t: t.slice(0, 400), btn: !!document.querySelector('#modal [data-act="farewellgo"]') }; }""")
    chk(('입장 수익 %d원' % gate) in m2['t'], '은퇴식 모달 "고별전 보상 · 입장 수익" 표시', m2['t'][:160])
    m3 = pg.evaluate("""() => ({ report: document.getElementById('modal').getAttribute('data-report'),
        w: Math.round(document.querySelector('#modal .sheet').getBoundingClientRect().width),
        cols: getComputedStyle(document.querySelector('#modal .sheet-body')).columnCount }) """)
    chk(m3['report'] is None and m3['w'] == 640 and m3['cols'] in ('auto', '1'),
        '결과서에서 넘어온 은퇴식은 일반 1단 시트(780px·2단 아님)', m3)
    chk(m2['btn'] is False, '고별전 완료 후 버튼 숨김', 'ok')
    pg.screenshot(path=os.path.join(SHOT, 'v137-retire-after-farewell-844x390.png'))
    pg.evaluate("() => DS.game.closeModal()")
    return r


def check_farewell(pg):
    print('\n== farewell: 고별전 1경기 실측(수입·체력) ==', flush=True)
    r1 = run_farewell(pg)
    chk(r1['reward'] in (600, 500, 400), '고별전 승/무/패 값 중 하나(정상 전력)', [r1['gf'], r1['ga'], r1['reward']])
    # 전력을 1로 떨어뜨려 패배 분기(400원) 실측
    r2 = run_farewell(pg, weaken=True)
    chk(r2['gf'] < r2['ga'] or r2['gf'] == r2['ga'], '약화 전력 → 패배/무승부', [r2['gf'], r2['ga']])
    chk(r2['reward'] in (500, 400), '패배(또는 무) 입장 수익 400/500원', [r2['gf'], r2['ga'], r2['reward']])
    if r2['gf'] < r2['ga']:
        chk(r2['reward'] == 400, '패배 → 400원', r2['reward'])
    js = open(os.path.join(SITE, 'js/game.js'), encoding='utf-8').read()
    chk('(win ? 600 : (draw ? 500 : 400))' in js, '승 600 · 무 500 · 패 400 식 확인', 'ok')
    print('   results:', [(r1['gf'], r1['ga'], r1['reward']), (r2['gf'], r2['ga'], r2['reward'])], flush=True)


# ─────────────────────────── regress ───────────────────────────
def check_regress(pg):
    print('\n== regress: 일반 리그 경기는 그대로(체력 소모·INCOME_K) ==', flush=True)
    fresh(pg)
    before = pg.evaluate("""() => { const S = DS.game.state();
        return { money: S.money, round: S.round, cond: S.condition,
                 squad: S.squad.reduce((o, x) => (o[x.id] = x.cond, o), {}) }; }""")
    pg.evaluate("() => DS.game.qa.startForm(null, 'league')")
    pg.wait_for_timeout(1300)
    pg.evaluate("() => DS.Match.skipToEnd({maxMin: 115})")
    wait_report(pg)
    pg.wait_for_timeout(300)
    r = pg.evaluate("""() => { const S = DS.game.state(), r = S.lastReport || {};
        return { kind: r.kind, reward: r.reward, cond: r.cond, money: S.money, round: S.round,
                 squad: S.squad.reduce((o, x) => (o[x.id] = x.cond, o), {}) }; }""")
    chk(r['kind'] == 'league', '리그 경기 종류 유지', r['kind'])
    chk(r['reward'] != 600 and r['reward'] != 500 and r['reward'] != 400, '리그 보상은 고별전 고정값이 아니다', r['reward'])
    chk(r['cond'] and r['cond'].get('delta', 0) < 0, '리그 경기는 체력이 줄어든다', r['cond'])
    chk(r['round'] == before['round'] + 1, '리그 라운드 +1', [before['round'], r['round']])
    changed = [i for i in r['squad'] if r['squad'][i] != before['squad'].get(i)]
    chk(len(changed) > 0, '리그 경기 선수 체력 변동 존재', len(changed))
    lg_text = pg.evaluate("() => ((document.querySelector('#modal .sheet-body') || {}).innerText || '')")
    chk('체력 소모 없음' not in lg_text and '입장 수익' not in lg_text, '리그 결과서에는 고별전 문구 없음', lg_text[:120])
    pg.evaluate("() => DS.game.closeModal()")

    # 은퇴(고별전 없이) — 기존 흐름 유지
    p = vet_player(pg)
    out = pg.evaluate("""(id) => { const S = DS.game.state(), G = DS.game;
        const n0 = S.squad.length; G.v80.retire(id, 'scout');
        return { n0: n0, n1: S.squad.length, staff: G.v80.staff().length, hall: (S.hof || []).length }; }""", p['id'])
    chk(out['n1'] == out['n0'] - 1 and out['staff'] == 1, '고별전 없이 은퇴 → 스카우터 전직', out)
    # 고별전 없는 은퇴는 팬 +200 · 명성 +8
    print('   info: 일반 은퇴/전직 정상', flush=True)


# ─────────────────────────── i18n ───────────────────────────
def check_i18n(pg):
    print('\n== i18n: 7개 언어에서 은퇴식·고별전 화면 깨짐 0 ==', flush=True)
    fresh(pg)
    p = vet_player(pg)
    langs = pg.evaluate("() => (DS.I18N && DS.I18N.langs) ? DS.I18N.langs() : null")
    print('   langs:', langs, flush=True)
    for lg in ['ko', 'en', 'ja', 'zh-TW', 'vi', 'es', 'pt']:
        ok = pg.evaluate("""(lg) => { try { DS.I18N.setLang(lg); DS.game.renderAll(); return DS.I18N.lang(); } catch(e) { return 'ERR:' + e.message; } }""", lg)
        pg.wait_for_timeout(120)
        pg.evaluate("(id) => DS.game.v80.retireModal(id, 'coach')", p['id'])
        pg.wait_for_timeout(220)
        m = pg.evaluate("""() => { const b = document.querySelector('#modal .sheet-body');
            const t = b ? b.innerText : '';
            const bx = document.querySelector('#modal .sheet-body');
            const go = document.querySelector('#modal [data-act="retirego"]');
            const br = bx.getBoundingClientRect(), g = go.getBoundingClientRect();
            return { len: t.length, braces: (t.match(/\\{[a-z_]+\\}/gi) || []).slice(0, 3),
                     undef: /undefined|NaN/.test(t), img: !!document.querySelector('#modal .retire-art img'),
                     bodyH: bx.clientHeight, scrollH: bx.scrollHeight, goInside: g.bottom <= br.bottom + 1,
                     imgOk: (() => { const i = document.querySelector('#modal .retire-art img'); return i ? (i.complete && i.naturalWidth === 900) : false; })() }; }""")
        chk(m['len'] > 80 and not m['undef'] and not m['braces'] and m['imgOk'] and m['goInside'] and m['scrollH'] <= m['bodyH'] + 4,
            'i18n %s — 은퇴식 문구·일러스트·배치 정상' % lg, m)
        pg.evaluate("() => DS.game.closeModal()")
    pg.evaluate("() => { DS.I18N.setLang('ko'); DS.game.renderAll(); }")



# ─────────────────────────── legacy (영구결번) ───────────────────────────
def check_legacy(pg):
    print('\n== legacy: 영구결번·동상 조건(출전 100 · 5시즌) ==', flush=True)
    fresh(pg)
    # ① 2경기만 뛰고 은퇴 → 영구결번 없음
    a = pg.evaluate("""() => { const S = DS.game.state(), G = DS.game;
        const p = S.squad.filter(x => x.pos !== 'GK')[2];
        p.age = 33; p.apps = 2; p.goals = 0; p.assists = 0;
        p.years = 1; p.from = undefined; p.to = undefined;
        G.v80.retire(p.id, 'coach'); G.v60Legacy();
        const L = G.v60().legacy || { numbers: [] };
        return { name: p.name, apps: p.apps, nums: L.numbers.map(x => x.name), hall: (S.hof || []).length }; }""")
    chk(a['hall'] >= 1, '2경기 은퇴 선수는 명예의 전당에는 남는다', a)
    chk(a['name'] not in a['nums'], '2경기 은퇴 → 영구결번·동상 없음', a['nums'])
    # ② 120경기 은퇴 → 영구결번
    b = pg.evaluate("""() => { const S = DS.game.state(), G = DS.game;
        const p = S.squad.filter(x => x.pos !== 'GK' && x.id !== '__x__')[3];
        p.age = 34; p.apps = 120; p.goals = 40;
        G.v80.retire(p.id, 'scout'); G.v60Legacy();
        const L = G.v60().legacy || { numbers: [] };
        return { name: p.name, nums: L.numbers.map(x => x.name) }; }""")
    chk(b['name'] in b['nums'], '출전 120경기 은퇴 → 영구결번·동상 등록', b['nums'])
    # ③ 5시즌 이상(출전 적음) → 영구결번
    c = pg.evaluate("""() => { const S = DS.game.state(), G = DS.game;
        const p = S.squad.filter(x => x.pos !== 'GK')[4];
        p.age = 35; p.apps = 30; p.goals = 3; S.season = 6; p.fromSeason = 2;
        G.v80.retire(p.id, 'academy'); G.v60Legacy();
        const L = G.v60().legacy || { numbers: [] };
        return { name: p.name, nums: L.numbers.map(x => x.name),
                 from: 2, to: S.season, seasons: S.season - 2 + 1 }; }""")
    chk(c['name'] in c['nums'], '5시즌 이상 은퇴 → 영구결번·동상 등록', c)
    # ④ 코드 검사 — retire 조건 제거 확인
    js = open(os.path.join(SITE, 'js/game.js'), encoding='utf-8').read()
    chk("var legend = e.kind === 'retire' ||" not in js, "lgLegacyScan 'kind===retire' 조건 제거", 'ok')
    chk("var legend = (e.apps || 0) >= 100 || seasons >= 5;" in js, 'legend = 출전100 || 5시즌', 'ok')


# ─────────────────────────── legend (오픈 레전드 특별 자리) ───────────────────────────
def check_legend(pg):
    print('\n== openLegend: 정원 18명 계산에서 제외되는 특별 자리 ==', flush=True)
    fresh(pg)
    base = pg.evaluate("() => DS.game.qa.squadCap()")
    chk(base['total'] == 18 and base['normal'] == 18 and base['special'] == 0 and base['full'] is True,
        '기본 18명 = 18/18 가득', base)
    # 실제 v135 영입 플로우
    got = pg.evaluate("""() => { const G = DS.game;
        G.openLegend.open();
        const inp = document.getElementById('v135-name');
        G.openLegend.pick(2);
        if (inp) { inp.value = '오픈레전드'; }
        const ok = G.openLegend.claim();
        const S = G.state();
        const p = S.squad.filter(x => x.openLegend)[0] || null;
        return { ok: !!ok, cap: G.qa.squadCap(), name: p ? p.name : null, ovr: p ? DS.ratingOf(p) : null,
                 wage: p ? DS.wageOf(p) : null, inBench: p ? (S.bench || []).indexOf(p.id) : -1 }; }""")
    chk(got['ok'] and got['cap']['total'] == 19 and got['cap']['special'] == 1, '오픈 레전드 영입 → 1군 19명(특별 1)', got)
    chk(got['cap']['normal'] == 18 and got['cap']['full'] is True, '일반 18/18 이면 정원 가득(영입·승격 차단)', got['cap'])
    chk(got['cap']['text'] == '18/18 (+특별 1)', '정원 표기 "18/18 (+특별 1)"', got['cap']['text'])
    chk(got['wage'] == 0, '오픈 레전드 주급 0원 유지', got['wage'])
    pg.screenshot(path=os.path.join(SHOT, 'v137-legend-19.png'))

    # 정원 가득 상태 → 유소년 승격은 정원 18/18 시트로 (가드 유지)
    y1 = pg.evaluate("""() => { const ids = DS.game.qa.youthSeed(3); return ids; }""")
    full = pg.evaluate("""(id) => { const G = DS.game; const r = G.qa.youthPromote(id);
        return { r: r, sheet: !!document.querySelector('#modal .sf-sheet') }; }""", y1[0])
    chk(full['sheet'], '일반 18/18 + 특별 1 → 승격 시 정원 시트(기존 가드 유지)', full)

    # 1명 은퇴 → 17/18 (+특별 1) → 승격 가능
    pg.evaluate("() => DS.game.closeModal()")
    off = pg.evaluate("""() => { const S = DS.game.state(), G = DS.game;
        const p = S.squad.filter(x => !x.openLegend && x.pos !== 'GK')[1];
        p.age = 33; p.apps = 2; G.v80.retire(p.id, 'coach');
        return G.qa.squadCap(); }""")
    chk(off['total'] == 18 and off['normal'] == 17 and off['special'] == 1 and off['full'] is False,
        '1명 은퇴 → 일반 17/18 (+특별 1) · 정원 여유', off)
    chk(off['text'] == '17/18 (+특별 1)', '정원 표기 "17/18 (+특별 1)"', off['text'])
    up = pg.evaluate("""(id) => { const G = DS.game; const r = G.qa.youthPromote(id);
        return { r: r, sheet: !!document.querySelector('#modal .sf-sheet'),
                 toast: (document.querySelector('#toast') || {}).innerText || '' }; }""", y1[1])
    chk(up['r']['total'] == 19 and up['r']['normal'] == 18 and up['r']['full'] is True and not up['sheet'],
        '정원 여유 → 유소년 승격 성공(19명 = 18 + 특별)', up['r'])
    # 표기 — 마이팀/이적시장 화면
    txt = pg.evaluate("""() => { const G = DS.game;
        G.closeModal(); G.setTab ? G.setTab('squad') : null; G.renderAll();
        const t = (document.querySelector('#screen-squad') || {}).innerText || '';
        return { has17: t.indexOf('17/18') >= 0, has18: t.indexOf('18/18') >= 0, snip: t.slice(0, 120) }; }""")
    print('   squad 화면:', json.dumps(txt, ensure_ascii=False)[:200], flush=True)
    # 코드 검사
    js = open(os.path.join(SITE, 'js/game.js'), encoding='utf-8').read()
    chk('function squadCount() { return Math.max(0, S.squad.length - openLegendN()); }' in js, 'squadCount() = 전체 − 특별', 'ok')
    chk('function squadFull() { return squadCount() >= MAX_SQUAD; }' in js, 'squadFull() 이 squadCount 기준', 'ok')
    chk(js.count('S.squad.length >= MAX_SQUAD') == 0, 'MAX_SQUAD 직접 비교 잔재 0', 'ok')


def check_live_md5():
    print('\n== live: HTTP 200 · md5 일치 ==', flush=True)
    import urllib.request
    files = ['index.html', 'sw.js', 'manifest.webmanifest', 'js/game.js', 'css/v137.css',
             'assets/story/story-retire.webp', 'HANDOFF.md']
    for f in files:
        url = BASE + f + ('&' if '?' in f else '?') + 'live=1'
        try:
            req = urllib.request.Request(url, headers={'User-Agent': 'DS-qa/1.0'})
            body = urllib.request.urlopen(req, timeout=30).read()
            code = 200
        except Exception as e:
            body, code = b'', str(e)
        try:
            local = open(os.path.join(SITE, f), 'rb').read()
        except Exception:
            local = b''
        same = hashlib.md5(body).hexdigest() == hashlib.md5(local).hexdigest()
        chk(code == 200 and same, '라이브 md5 일치 · ' + f, [code, hashlib.md5(body).hexdigest()[:8], hashlib.md5(local).hexdigest()[:8]])


def main():
    print('\n== boot ==', flush=True)
    srv = None
    if not LIVE:
        srv = subprocess.Popen([sys.executable, '-m', 'http.server', str(PORT), '--bind', '127.0.0.1'],
                               cwd=REPO, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        time.sleep(1.0)
    try:
        with sync_playwright() as pw:
            br = pw.chromium.launch(args=['--no-sandbox'])
            pg = br.new_page(viewport={'width': 844, 'height': 390}, device_scale_factor=2)
            hook(pg, ERRS)
            if 'ver' in MODES: check_ver()
            if LIVE: check_live_md5()
            if 'retire' in MODES: check_retire(pg)
            if 'farewell' in MODES: check_farewell(pg)
            if 'regress' in MODES: check_regress(pg)
            if 'i18n' in MODES: check_i18n(pg)
            if 'legacy' in MODES: check_legacy(pg)
            if 'legend' in MODES: check_legend(pg)
            br.close()
    finally:
        if srv: srv.terminate()
    hard = [e for e in ERRS if 'story-retire' in e or 'pageerror' in e or 'v137' in e]
    print('\n== console/network ==', flush=True)
    if ERRS:
        for e in ERRS[:14]:
            print('  ' + e[:220], flush=True)
    chk(len([e for e in ERRS if e.startswith('pageerror')]) == 0, '콘솔 pageerror 0',
        [e for e in ERRS if e.startswith('pageerror')][:3])
    chk(len([e for e in ERRS if 'story-retire' in e or 'v137' in e]) == 0, 'v137 자산 404/오류 0',
        [e for e in ERRS if 'story-retire' in e or 'v137' in e][:3])
    ok = sum(1 for x in RES if x[0]); tot = len(RES)
    print('\n===== %d/%d PASS =====' % (ok, tot), flush=True)
    for o, msg, ex in RES:
        if not o:
            print('FAILED: ' + msg + ' [' + ex[:200] + ']', flush=True)
    sys.exit(0 if ok == tot else 1)


if __name__ == '__main__':
    main()
