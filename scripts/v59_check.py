#!/usr/bin/env python3
"""v59 검증 — 1군 포지션 변경 비용 등급별 차등 (동 2,500 · 은 4,000 · 금 6,000 · 레전드 9,000)

① 비용표: DS.POS_CHANGE_COSTS · DS.posChangeCostFor(p) — 등급별 값, 모르는 등급은 5,000 fallback
② 상세창: POSITION 밴드에 지금 선수 등급·금액, 등급별 비용표 4칸(내 등급 강조), 버튼 문구 `N원으로 XX 변경`
③ 실제 차감: 동 2,500 · 금 6,000 · 레전드 9,000원이 그대로 빠지는지, 금화 부족이면 버튼 비활성·차감 없음
④ 안내: 초보 도감(스쿼드 탭)에 등급별 비용 한 줄
⑤ 회귀: v58 규칙 유지 — GK 포지션 변경 잠금 · 필드 칩 12종 · 세부 능력치 7/6종
⑥ 화면: 844×390 · 915×412 넘침 0 · 390×844 회전 안내
⑦ 밸런스: 12경기 득점 대역 유지 · 콘솔 에러 0

사용:
  python3 scripts/v59_check.py [출력폴더] [all|costs|modal|charge|guide|regress|layout|balance|live]
  URL='https://hojin8811-dev.github.io/Dot-soccer/?v=59&b=61' python3 scripts/v59_check.py out live
"""
import hashlib, json, os, subprocess, sys, time, urllib.parse, urllib.request

os.environ.setdefault('PLAYWRIGHT_BROWSERS_PATH', '/workspace/.cache/ms-playwright')
os.environ['LD_LIBRARY_PATH'] = ('/workspace/.cache/syslibs/usr/lib/x86_64-linux-gnu:'
                                 '/workspace/.cache/syslibs/lib/x86_64-linux-gnu:'
                                 + os.environ.get('LD_LIBRARY_PATH', ''))
from playwright.sync_api import sync_playwright

ROOT = os.environ.get('ROOT', '/workspace/ds-v55')
PORT = int(os.environ.get('PORT') or (9500 + (os.getpid() % 300)))
OUT = sys.argv[1] if len(sys.argv) > 1 else f'{ROOT}/preview/v59'
MODE = sys.argv[2] if len(sys.argv) > 2 else 'all'
os.makedirs(OUT, exist_ok=True)
LIVE = os.environ.get('URL')
BASE = LIVE or f'http://127.0.0.1:{PORT}/index.html?v=59&b=61'
TAG = 'v59-live' if LIVE else 'v59'
PAGES = ['index.html', 'js/data.js', 'js/pvp.js', 'js/match.js', 'js/bgm.js', 'js/game.js', 'css/style.css', 'sw.js']
WANT = {'dong': 2500, 'eun': 4000, 'geum': 6000, 'legend': 9000}
FALLBACK = 5000

srv = None
if not LIVE:
    srv = subprocess.Popen([sys.executable, '-m', 'http.server', str(PORT), '--bind', '127.0.0.1'], cwd=ROOT,
                           stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    time.sleep(1.2)

RESULTS = []
ERRS = []
CONS = []


def ok(name, cond, detail=''):
    RESULTS.append((bool(cond), name, detail))
    print(('PASS ' if cond else 'FAIL ') + name + (' — ' + str(detail) if detail != '' else ''))


def shot(pg, name):
    pg.screenshot(path=f'{OUT}/{name}.png')


def goto(pg, url=None):
    pg.goto(url or BASE, wait_until='networkidle')
    time.sleep(0.7)


def fresh(pg):
    goto(pg)
    pg.evaluate('localStorage.clear()')
    goto(pg)
    pg.evaluate("() => { const S = DS.game.state(); S.tut = { done: true, step: 0, runs: 1 }; DS.game.save(); DS.game.renderAll(); }")


def no_overflow(pg):
    return pg.evaluate("""() => {
        const e = document.documentElement;
        return { sw: e.scrollWidth, w: window.innerWidth, over: e.scrollWidth > window.innerWidth + 1 }; }""")


def md5_local(rel):
    with open(os.path.join(ROOT, rel), 'rb') as f:
        return hashlib.md5(f.read()).hexdigest()


def md5_live(base, rel):
    u = urllib.parse.urlsplit(base)
    root = u.scheme + '://' + u.netloc + u.path.rstrip('/') + '/'
    req = urllib.request.Request(root + rel, headers={'Cache-Control': 'no-cache'})
    with urllib.request.urlopen(req, timeout=25) as r:
        return hashlib.md5(r.read()).hexdigest()


def open_modal(pg, pid):
    pg.evaluate("""(pid) => {
      const p = DS.game.state().squad.find(q => q.id === pid);
      if (p) { DS.game.playerModal(p); }
    }""", pid)
    time.sleep(0.45)


def scroll_to(pg, sel, pad=6):
    pg.evaluate("""(a) => { const m = document.getElementById('modal');
        const b = m.querySelector('.sheet-body'); const el = m.querySelector(a.sel);
        if (!b || !el) { return false; }
        const top = el.getBoundingClientRect().top - b.getBoundingClientRect().top + b.scrollTop - a.pad;
        b.scrollTop = Math.max(0, Math.round(top));
        return true; }""", {'sel': sel, 'pad': pad})
    time.sleep(0.3)


def pos_band(pg):
    """상세창 POSITION 밴드(포지션 변경 헤더) 한 줄"""
    return pg.evaluate("""() => { const m = document.getElementById('modal');
        const bands = [...m.querySelectorAll('.band')].filter(b => (b.textContent || '').indexOf('포지션 변경') >= 0);
        return bands.length ? bands[0].textContent : ''; }""")


RAR_KO = {'dong': '동', 'eun': '은', 'geum': '금', 'legend': '레전드'}


def rar_name_ok(text, rar):
    t = (text or '').replace(' ', '')
    return (RAR_KO[rar] + '등급') in t


def is_now(v):
    return str(v).replace(' ', '').replace(',', '')


# ─────────────────  ① 비용표  ─────────────────
def run_costs(pg):
    fresh(pg)
    r = pg.evaluate("""() => ({
        table: DS.POS_CHANGE_COSTS, fallback: DS.POS_CHANGE_COST,
        byRar: Object.keys(DS.POS_CHANGE_COSTS).map(k => [k, DS.posChangeCostFor({ rarity: k })]),
        unknown: DS.posChangeCostFor({ rarity: 'zzz' }),
        nobj: DS.posChangeCostFor(null),
        noRar: DS.posChangeCostFor({}),
        hook: DS.game.posChangeCost({ rarity: 'legend' }) })""")
    ok('costs · POS_CHANGE_COSTS = {동 2,500 · 은 4,000 · 금 6,000 · 레전드 9,000}',
       r['table'] == WANT, r['table'])
    ok('costs · posChangeCostFor 등급별 값', dict(r['byRar']) == WANT, r['byRar'])
    ok('costs · 모르는 등급은 5,000 fallback', r['unknown'] == FALLBACK, r['unknown'])
    ok('costs · 선수 없음(null)·등급 없음도 5,000 fallback', r['nobj'] == FALLBACK and r['noRar'] == FALLBACK,
       {'null': r['nobj'], 'noRar': r['noRar']})
    ok('costs · DS.game.posChangeCost(레전드) 훅 = 9,000', r['hook'] == WANT['legend'], r['hook'])
    vals = [WANT[k] for k in ['dong', 'eun', 'geum', 'legend']]
    ok('costs · 등급이 높을수록 비싸다(단조 증가)', vals == sorted(vals) and len(set(vals)) == 4, vals)


# ─────────────────  ② 상세창 표시  ─────────────────
def run_modal(pg):
    fresh(pg)
    # 동·은은 초기 스쿼드에 있고, 금·레전드는 rarity 를 바꿔 화면을 확인한다(QA 전용 상태)
    rows = pg.evaluate("""() => {
        const S = DS.game.state();
        const field = S.squad.filter(x => x.pos !== 'GK');
        const out = {};
        ['dong', 'eun'].forEach(r => { const p = field.find(x => x.rarity === r); if (p) { out[r] = p.id; } });
        const spare = field.filter(p => Object.keys(out).every(k => out[k] !== p.id));
        ['geum', 'legend'].forEach((r, i) => { if (!out[r]) { out[r] = spare[i % spare.length].id; } });
        return out; }""")
    print('   modal 표본 — ' + json.dumps(rows, ensure_ascii=False))
    for rar in ['dong', 'eun', 'geum', 'legend']:
        pid = rows[rar]
        pg.evaluate("""(a) => { const S = DS.game.state(); const p = S.squad.find(x => x.id === a.id);
            if (p.rarity !== a.rar) { p.rarityRaw = p.rarity; p.rarity = a.rar; }
            DS.game.save(); }""", {'id': pid, 'rar': rar})
        open_modal(pg, pid)
        d = pg.evaluate("""() => { const m = document.getElementById('modal');
            const bands = [...m.querySelectorAll('.band')].filter(b => (b.textContent || '').indexOf('포지션 변경') >= 0);
            return { band: bands.length ? bands[0].textContent : '',
                     costs: [...m.querySelectorAll('.pc-cost')].map(e => e.textContent.trim()),
                     on: (m.querySelector('.pc-cost.on') || {}).textContent || '',
                     onN: m.querySelectorAll('.pc-cost.on').length,
                     btn: (m.querySelector('#pc-go') || {}).textContent || '',
                     chips: m.querySelectorAll('.pc-chip').length,
                     over: m.scrollWidth > m.clientWidth + 1 }; }""")
        price = WANT[rar]
        ok(f'modal · {rar} 헤더에 {price:,}원 표기',
           is_now(d['band']).find(str(price)) >= 0, d['band'])
        ok(f'modal · {rar} 등급별 비용표 4칸(동 2,500·은 4,000·금 6,000·레전드 9,000)',
           [is_now(c) for c in d['costs']] == ['동2500', '은4000', '금6000', '레전드9000'], d['costs'])
        ok(f'modal · {rar} 내 등급 강조 1칸',
           d['onN'] == 1 and is_now(d['on']) == is_now(d['costs'][['dong', 'eun', 'geum', 'legend'].index(rar)]), d['on'])
        ok(f'modal · {rar} 칩 12종(GK 제외) · 넘침 0', d['chips'] == 12 and d['over'] is False, d['chips'])
        # 다른 포지션을 고르면 그 금액으로 버튼·안내가 바뀐다
        sel = pg.evaluate("""(id) => { const S = DS.game.state(); const p = S.squad.find(x => x.id === id);
            const cur = p.pos;
            const target = ['CM', 'DM', 'ST', 'AM'].find(c => c !== cur) || 'CM';
            DS.game.act('pospick', document.querySelector('.pc-chip[data-pos="' + target + '"]'));
            const m = document.getElementById('modal');
            return { target: target, btn: (m.querySelector('#pc-go') || {}).textContent || '',
                     note: (m.querySelector('#pc-note') || {}).textContent || '',
                     dis: !!(m.querySelector('#pc-go') || {}).disabled }; }""", pid)
        money = pg.evaluate("() => DS.game.state().money")
        if money >= price:
            ok(f'modal · {rar} 버튼 "{price:,}원으로 {sel["target"]} 변경"', is_now(sel['btn']).find(str(price)) >= 0
               and sel['target'] in sel['btn'] and not sel['dis'], sel['btn'])
        else:
            ok(f'modal · {rar} 금화 부족 → 버튼 비활성 "금화 부족 · {price:,}원 필요"',
               sel['dis'] is True and '금화 부족' in sel['btn'] and is_now(sel['btn']).find(str(price)) >= 0, sel['btn'])
            ok(f'modal · {rar} 금화 부족 안내에 금액·등급',
               is_now(sel['note']).find(str(price)) >= 0 and rar_name_ok(sel['note'], rar), sel['note'][:120])
        scroll_to(pg, '.pc-box', 40)
        shot(pg, f'{TAG}-poschg-{rar}')
        pg.evaluate("() => DS.game.closeModal()")
        # rarity 를 바꿔 쓴 표본은 원래대로 되돌린다
        pg.evaluate("""(id) => { const S = DS.game.state(); const p = S.squad.find(x => x.id === id);
            if (p && p.rarityRaw) { p.rarity = p.rarityRaw; delete p.rarityRaw; }
            DS.game.save(); }""", pid)
    # GK 는 여전히 잠금
    gid = pg.evaluate("() => { const S = DS.game.state(); return S.squad.find(x => x.pos === 'GK').id; }")
    open_modal(pg, gid)
    gk = pg.evaluate("""() => { const m = document.getElementById('modal');
        const bands = [...m.querySelectorAll('.band')].filter(b => (b.textContent || '').indexOf('포지션 변경') >= 0);
        return { band: bands.length ? bands[0].textContent : '', lock: (m.querySelector('.pc-lock') || {}).textContent || '',
                 chips: m.querySelectorAll('.pc-chip').length, costs: m.querySelectorAll('.pc-cost').length }; }""")
    ok('modal · GK 헤더는 "골키퍼 전담" · 비용표 없음',
       '골키퍼 전담' in gk['band'] and gk['chips'] == 0 and gk['costs'] == 0, gk)
    ok('modal · GK 잠금 문구 유지', '골키퍼는 포지션을 변경할 수 없습니다' in gk['lock'], gk['lock'][:80])
    scroll_to(pg, '.pc-box', 40)
    shot(pg, f'{TAG}-poschg-gk-lock')
    pg.evaluate("() => DS.game.closeModal()")


# ─────────────────  ③ 실제 차감  ─────────────────
def run_charge(pg):
    fresh(pg)
    for rar in ['dong', 'eun', 'geum', 'legend']:
        r = pg.evaluate("""(rar) => {
            const S = DS.game.state();
            const p = S.squad.find(x => x.pos !== 'GK');
            const raw = p.rarity; p.rarity = rar;
            S.money = 50000;
            const before = S.money;
            const target = ['DM', 'CM', 'AM', 'ST'].find(c => c !== p.pos) || 'CM';
            DS.game.posChange(p.id, target);
            const after = S.money, now = S.squad.find(x => x.id === p.id);
            const out = { rar: rar, cost: DS.game.posChangeCost(now), before: before, after: after,
                          changed: now.pos === target, pos: now.pos, apt: now.apt[now.pos],
                          log: (DS.game.posLog(p.id)[0] || {}), toast: (document.getElementById('toast') || {}).textContent || '' };
            p.rarity = raw;
            return out; }""", rar)
        ok(f'charge · {rar} 포지션 변경 차감 {WANT[rar]:,}원', r['after'] == r['before'] - WANT[rar] and r['changed'],
           {'before': r['before'], 'after': r['after'], 'pos': r['pos'], 'cost': r['cost']})
        ok(f'charge · {rar} 새 포지션 적성 9 · 이력 기록', r['apt'] == 9 and r['log'].get('to') == r['pos'], r['log'])
        ok(f'charge · {rar} 토스트에 {WANT[rar]:,}원', is_now(r['toast']).find(str(WANT[rar])) >= 0, r['toast'][:80])
    # 금화 부족 — 동 2,500은 되고 레전드 9,000은 안 되는 금액(3,000)에서 판정
    r = pg.evaluate("""() => {
        const S = DS.game.state();
        const p = S.squad.find(x => x.pos !== 'GK');
        S.money = 3000;
        const out = {};
        p.rarity = 'legend';
        const before = S.money, pos0 = p.pos;
        DS.game.posChange(p.id, p.pos === 'DM' ? 'CM' : 'DM');
        out.legend = { money: S.money, pos: S.squad.find(x => x.id === p.id).pos, same: S.squad.find(x => x.id === p.id).pos === pos0,
                       toast: (document.getElementById('toast') || {}).textContent || '' };
        p.rarity = 'dong';
        const pos1 = S.squad.find(x => x.id === p.id).pos;
        DS.game.posChange(p.id, pos1 === 'DM' ? 'CM' : 'DM');
        out.dong = { money: S.money, pos: S.squad.find(x => x.id === p.id).pos, before: 3000 };
        const p3 = S.squad.find(x => x.id === p.id);
        p3.rarity = 'legend';
        DS.game.playerModal(p3);
        const target3 = ['CM', 'DM', 'ST', 'AM'].find(c => c !== p3.pos) || 'CM';
        DS.game.act('pospick', document.querySelector('.pc-chip[data-pos="' + target3 + '"]'));
        const m = document.getElementById('modal');
        out.btn = (m.querySelector('#pc-go') || {}).textContent || '';
        out.dis = !!(m.querySelector('#pc-go') || {}).disabled;
        out.note = (m.querySelector('#pc-note') || {}).textContent || '';
        return out; }""")
    ok('charge · 금화 3,000에서 레전드(9,000) 변경 차단 · 금화 불변',
       r['legend']['money'] == 3000 and r['legend']['same'] is True, r['legend'])
    ok('charge · 차단 토스트에 9,000원·레전드 등급', is_now(r['legend']['toast']).find('9000') >= 0 or '9,000' in r['legend']['toast'],
       r['legend']['toast'][:90])
    ok('charge · 같은 금화(3,000)로 동(2,500)은 변경된다', r['dong']['money'] == 500 and r['dong']['pos'] in ('DM', 'CM'), r['dong'])
    scroll_to(pg, '.pc-box', 40)
    shot(pg, f'{TAG}-poschg-poor-legend')
    ok('charge · 금화 부족 버튼 비활성 · 9,000원 필요 표기', r['dis'] is True and '금화 부족' in r['btn']
       and is_now(r['btn']).find('9000') >= 0, r['btn'])
    pg.evaluate("() => DS.game.closeModal()")


# ─────────────────  ④ 안내 문구  ─────────────────
def run_guide(pg):
    fresh(pg)
    pg.evaluate("() => DS.game.act('guidebook')")
    time.sleep(0.6)
    pg.evaluate("() => { const b = [...document.querySelectorAll('.gb-tab')].find(x => (x.textContent || '').indexOf('스쿼드') >= 0); if (b) b.click(); }")
    time.sleep(0.5)
    t = pg.evaluate("""() => { const m = document.getElementById('modal');
        return { text: m.innerText || '', rows: m.querySelectorAll('.gb-row').length,
                 over: m.scrollWidth > m.clientWidth + 1 }; }""")
    n = is_now(t['text'])
    ok('guide · 스쿼드 도감에 등급별 포지션 변경 비용(2,500·4,000·6,000·9,000)',
       all(x in n for x in ['2500', '4000', '6000', '9000']) and '포지션' in t['text'], t['rows'])
    ok('guide · 도감 가로 넘침 0', t['over'] is False, t['over'])
    shot(pg, f'{TAG}-guide-poscost')
    pg.evaluate("() => DS.game.closeModal()")


# ─────────────────  ⑤ v58 회귀  ─────────────────
def run_regress(pg):
    fresh(pg)
    r = pg.evaluate("""() => { const S = DS.game.state();
        const g = S.squad.find(x => x.pos === 'GK'), f = S.squad.find(x => x.pos === 'CB') || S.squad.find(x => x.pos !== 'GK');
        S.money = 50000;
        const m0 = S.money;
        DS.game.posChange(g.id, 'CM');
        const gAfter = S.squad.find(x => x.id === g.id);
        const m1 = S.money;
        DS.game.posChange(f.id, 'GK');
        const fAfter = S.squad.find(x => x.id === f.id);
        const m2 = S.money;
        return { fieldSub: DS.SUBSTATS.length, gkSub: DS.GK_SUBSTATS.length,
                 fieldKeys: Object.keys(DS.subStats(f)).sort(), gkKeys: Object.keys(DS.subStats(g)).sort(),
                 gkPos: gAfter.pos, gkMoney: m1 === m0, fPos: fAfter.pos, fMoney: m2 === m1 }; }""")
    ok('regress · 세부 능력치 필드 7종 / GK 6종 유지', r['fieldSub'] == 7 and r['gkSub'] == 6
       and len(r['fieldKeys']) == 7 and len(r['gkKeys']) == 6, {'field': r['fieldKeys'], 'gk': r['gkKeys']})
    ok('regress · GK → 필드 차단(포지션·금화 불변)', r['gkPos'] == 'GK' and r['gkMoney'] is True, r)
    ok('regress · 필드 → GK 차단', r['fPos'] != 'GK' and r['fMoney'] is True, r)


# ─────────────────  ⑥ 화면  ─────────────────
def run_layout(pg):
    fresh(pg)
    o = no_overflow(pg)
    ok('layout · 홈 가로 넘침 0', o['over'] is False, o)
    shot(pg, f'{TAG}-home')
    gid = pg.evaluate("() => { const S = DS.game.state(); return S.squad.find(x => x.pos !== 'GK').id; }")
    open_modal(pg, gid)
    d = pg.evaluate("""() => { const m = document.getElementById('modal');
        const c = m.querySelector('.pc-costs');
        return { over: m.scrollWidth > m.clientWidth + 1, doc: document.documentElement.scrollWidth > window.innerWidth + 1,
                 h: c ? Math.round(c.getBoundingClientRect().height) : 0,
                 lines: c ? [...c.querySelectorAll('.pc-cost')].map(e => Math.round(e.getBoundingClientRect().top)) : [] }; }""")
    tops = sorted(set(d['lines']))
    ok('layout · 844×390 포지션 변경 섹션 넘침 0 · 비용표 한 줄', d['over'] is False and d['doc'] is False and len(tops) == 1, d)
    pg.evaluate("() => DS.game.closeModal()")
    # 915×412
    pg.set_viewport_size({'width': 915, 'height': 412})
    time.sleep(0.5)
    open_modal(pg, gid)
    d2 = pg.evaluate("""() => { const m = document.getElementById('modal');
        return { over: m.scrollWidth > m.clientWidth + 1,
                 lines: [...m.querySelectorAll('.pc-cost')].map(e => Math.round(e.getBoundingClientRect().top)),
                 doc: document.documentElement.scrollWidth > window.innerWidth + 1 }; }""")
    ok('layout · 915×412 넘침 0 · 비용표 한 줄', d2['over'] is False and d2['doc'] is False and len(set(d2['lines'])) == 1, d2)
    scroll_to(pg, '.pc-box', 40)
    shot(pg, f'{TAG}-poschg-915x412')
    pg.evaluate("() => DS.game.closeModal()")
    pg.set_viewport_size({'width': 844, 'height': 390})
    time.sleep(0.4)
    pg.set_viewport_size({'width': 390, 'height': 844})
    time.sleep(0.7)
    rot = pg.evaluate("""() => { const r = document.getElementById('rotate');
        const st = getComputedStyle(r);
        return { shown: st.display !== 'none' && st.visibility !== 'hidden' && !r.classList.contains('off'),
                 over: document.documentElement.scrollWidth > window.innerWidth + 1 }; }""")
    ok('layout · 390×844 세로에서 회전 안내', rot['shown'] is True and rot['over'] is False, rot)
    shot(pg, f'{TAG}-rotate')
    pg.set_viewport_size({'width': 844, 'height': 390})
    time.sleep(0.5)
    pg.evaluate("() => DS.game.setTab('squad')")
    time.sleep(0.5)
    shot(pg, f'{TAG}-squad')


# ─────────────────  ⑦ 밸런스  ─────────────────
SIM_BASE = """() => { const b = document.querySelector('#screen-home [data-act=\\"kickoff\\"]'); if (b) b.click(); }"""

BAL_JS = """(args) => {
  const G = DS.game, M = DS.Match;
  let h = 0, a = 0, sh = { home: 0, away: 0 }, n = 0, zero = 0;
  for (let i = 0; i < args.n; i++) {
    const q = G.qaCfg('league'); if (!q) break;
    if (M.running) M.stop();
    M.start(q.cfg);
    const r = M.qaSim(); if (!r) break;
    h += r.home; a += r.away;
    if (!r.home && !r.away) zero++;
    sh.home += (r.shots || {}).home || 0; sh.away += (r.shots || {}).away || 0;
    n++;
    if (M.running) M.stop();
  }
  const d = v => Math.round(v / Math.max(1, n) * 100) / 100;
  return { n: n, total: d(h + a), zero: zero, shots: { home: d(sh.home), away: d(sh.away) } };
}"""


def run_balance(pg):
    fresh(pg)
    pg.evaluate(SIM_BASE)
    time.sleep(1.6)
    pg.evaluate("() => { if (DS.Match.running) { DS.Match.stop(); } }")
    time.sleep(0.4)
    r = pg.evaluate(BAL_JS, {'n': 12})
    print('   balance — ' + json.dumps(r, ensure_ascii=False))
    ok('balance · 12경기 모두 완주', r['n'] == 12, r['n'])
    ok('balance · 경기당 합계 골 1.4~3.2', 1.4 <= r['total'] <= 3.2, r['total'])
    ok('balance · 슈팅 경기당 8개 이상', (r['shots']['home'] + r['shots']['away']) >= 8, r['shots'])
    ok('balance · 0:0 경기 3/12 이하', r['zero'] <= 3, r['zero'])
    shot(pg, f'{TAG}-match')


# ─────────────────  ⑧ 라이브  ─────────────────
def run_live(pg):
    for rel in PAGES:
        try:
            a, b = md5_local(rel), md5_live(BASE, rel)
            ok('live · md5 ' + rel, a == b, a[:8] + ' / ' + b[:8])
        except Exception as e:
            ok('live · md5 ' + rel, False, str(e)[:80])
    goto(pg)
    ok('live · URL v=59&b=61', 'v=59&b=61' in pg.url, pg.url)
    pg.evaluate('localStorage.clear()')
    goto(pg)
    pg.evaluate("() => { const S = DS.game.state(); S.tut = { done: true, step: 0, runs: 1 }; DS.game.save(); DS.game.renderAll(); }")
    t = pg.evaluate("""() => { const S = DS.game.state();
        return { title: document.title, table: DS.POS_CHANGE_COSTS, money: S.money,
                 dong: DS.game.posChangeCost(S.squad.find(p => p.rarity === 'dong')),
                 eun: DS.game.posChangeCost(S.squad.find(p => p.rarity === 'eun')),
                 legend: DS.game.posChangeCost({ rarity: 'legend' }) }; }""")
    ok('live · v59 타이틀', 'v59' in t['title'], t['title'])
    ok('live · 등급별 비용표 라이브 반영', t['table'] == WANT and t['dong'] == 2500 and t['eun'] == 4000 and t['legend'] == 9000, t)
    rid = pg.evaluate("""() => { const S = DS.game.state(); const p = S.squad.find(x => x.rarity === 'legend' && x.pos !== 'GK')
        || S.squad.find(x => x.pos !== 'GK'); if (!p.rarityRaw) { p.rarityRaw = p.rarity; } p.rarity = 'legend'; return p.id; }""")
    open_modal(pg, rid)
    d = pg.evaluate("""() => { const m = document.getElementById('modal');
        const bands = [...m.querySelectorAll('.band')].filter(b => (b.textContent || '').indexOf('포지션 변경') >= 0);
        return { band: bands.length ? bands[0].textContent : '',
                 costs: [...m.querySelectorAll('.pc-cost')].map(e => e.textContent.trim()),
                 on: (m.querySelector('.pc-cost.on') || {}).textContent || '',
                 over: m.scrollWidth > m.clientWidth + 1 }; }""")
    ok('live · 레전드 상세 헤더 9,000원 · 비용표 4칸 · 내 등급 강조',
       is_now(d['band']).find('9000') >= 0 and len(d['costs']) == 4 and is_now(d['on']).find('9000') >= 0
       and d['over'] is False, d)
    scroll_to(pg, '.pc-box', 40)
    shot(pg, f'{TAG}-live-legend')
    pg.evaluate("() => DS.game.closeModal()")
    ok('live · JS 에러 0', not ERRS, ERRS[:3])


def main():
    with sync_playwright() as p:
        b = p.chromium.launch(args=['--no-sandbox'])
        pg = b.new_page(viewport={'width': 844, 'height': 390})
        pg.on('console', lambda m: (CONS.append(m.text), ERRS.append('CONSOLE ' + m.text)) if m.type == 'error' else CONS.append(m.text))
        pg.on('pageerror', lambda e: ERRS.append('PAGEERROR ' + str(e)))
        pg.on('response', lambda r: ERRS.append(f'HTTP {r.status} {r.url}') if r.status >= 400 else None)
        try:
            if LIVE or MODE == 'live':
                run_live(pg)
            else:
                if MODE in ('all', 'costs'):
                    run_costs(pg)
                if MODE in ('all', 'modal'):
                    run_modal(pg)
                if MODE in ('all', 'charge'):
                    run_charge(pg)
                if MODE in ('all', 'guide'):
                    run_guide(pg)
                if MODE in ('all', 'regress'):
                    run_regress(pg)
                if MODE in ('all', 'layout'):
                    run_layout(pg)
                if MODE in ('all', 'balance'):
                    run_balance(pg)
                ok('console · 에러 0', not ERRS, ERRS[:3])
        finally:
            b.close()
    if srv:
        srv.terminate()
    bad = [r for r in RESULTS if not r[0]]
    print(f"\n=== {len(RESULTS) - len(bad)}/{len(RESULTS)} PASS ===")
    if bad:
        print('FAILED: ' + ', '.join(r[1] for r in bad))
        sys.exit(1)


main()
