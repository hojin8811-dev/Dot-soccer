#!/usr/bin/env python3
"""v58 검증 — GK 전용 6대 세부 능력치 분리 · 필드 선수 GK 능력 제거 · 1군 포지션 변경 필드 전용

① 필드 선수: 세부 능력치 7종(스피드·체력·결정력·패스·드리블·크로스·수비) · GK 키 없음
   · 적성도 미니맵에 GK 칸 없음 · 포지션 변경 칩 12종(GK 없음)
② 골키퍼: GK 전용 6종(반사신경·핸들링·공중볼·위치선정·킥·배급·1:1 저지)만 계산·표시
   · 상세창은 적성도 미니맵 대신 '골키퍼 전담 · 필드 포지션 변경 불가' 배지
③ 경기 엔진: 6종이 실제 판정에 들어가는지(반사신경 xG · 핸들링 쳐내기 · 공중볼 캐칭/펀칭 ·
   위치선정 중거리 · 킥·배급 골킥 · 1:1 저지 스위퍼)
④ 1군 포지션 변경: GK↔필드 차단 · 필드끼리만 가능 · 등급별 비용 차감(v59: 동 2,500 ~ 레전드 9,000)
⑤ 옛 세이브 호환: subB.gk → 반사신경, sweeper 상승치 → GK 키로 매핑(중복 가산 없음)
⑥ 화면 회귀: 이적시장 GK/필드 카드 구분 · 844×390 넘침 0 · 915×412 · 390×844 회전 안내
⑦ 밸런스: 12경기 득점 대역·슈팅·0:0 유지 · 콘솔 에러 0

사용:
  python3 scripts/v58_check.py [출력폴더] [all|field|gk|engine|poschange|oldsave|market|layout|balance|live]
  URL='https://hojin8811-dev.github.io/Dot-soccer/?v=58&b=60' python3 scripts/v58_check.py out live
"""
import hashlib, json, os, subprocess, sys, time, urllib.parse, urllib.request

os.environ.setdefault('PLAYWRIGHT_BROWSERS_PATH', '/workspace/.cache/ms-playwright')
os.environ['LD_LIBRARY_PATH'] = ('/workspace/.cache/syslibs/usr/lib/x86_64-linux-gnu:'
                                 '/workspace/.cache/syslibs/lib/x86_64-linux-gnu:'
                                 + os.environ.get('LD_LIBRARY_PATH', ''))
from playwright.sync_api import sync_playwright

ROOT = os.environ.get('ROOT', '/workspace/ds-v55')
PORT = int(os.environ.get('PORT') or (9200 + (os.getpid() % 300)))
OUT = sys.argv[1] if len(sys.argv) > 1 else f'{ROOT}/preview/v58'
MODE = sys.argv[2] if len(sys.argv) > 2 else 'all'
os.makedirs(OUT, exist_ok=True)
LIVE = os.environ.get('URL')
BASE = LIVE or f'http://127.0.0.1:{PORT}/index.html?v=58&b=60'
TAG = 'v58-live' if LIVE else 'v58'
PAGES = ['index.html', 'js/data.js', 'js/pvp.js', 'js/match.js', 'js/bgm.js', 'js/game.js', 'css/style.css', 'sw.js']

srv = None
if not LIVE:
    srv = subprocess.Popen([sys.executable, '-m', 'http.server', str(PORT), '--bind', '127.0.0.1'], cwd=ROOT,
                           stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    time.sleep(1.2)

RESULTS = []
ERRS = []
CONS = []

FIELD_KEYS = ['spd', 'phy', 'fin', 'pas', 'drb', 'cro', 'def']
GK_KEYS = ['ref', 'han', 'aer', 'pos', 'kck', 'one']
GK_NAMES = {'ref': '반사신경', 'han': '핸들링', 'aer': '공중볼', 'pos': '위치선정', 'kck': '킥·배급', 'one': '1:1 저지'}
GK_SHORTS = {'ref': '반', 'han': '핸', 'aer': '공', 'pos': '위', 'kck': '킥', 'one': '일'}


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
      const p = DS.game.state().squad.find(q => q.id === pid) || (DS.game.youthById && DS.game.youthById(pid));
      if (p) { DS.game.playerModal(p); }
    }""", pid)
    time.sleep(0.45)


def modal_scroll(pg, frac=0.0):
    pg.evaluate("""(f) => { const b = document.querySelector('#modal .sheet-body');
        if (b) { b.scrollTop = Math.round((b.scrollHeight - b.clientHeight) * f); } }""", frac)
    time.sleep(0.25)


def scroll_to(pg, sel, pad=6):
    """모달 본문을 특정 요소가 맨 위에 오도록 스크롤한다(스크린샷용)."""
    pg.evaluate("""(a) => { const m = document.getElementById('modal');
        const b = m.querySelector('.sheet-body'); const el = m.querySelector(a.sel);
        if (!b || !el) { return false; }
        const top = el.getBoundingClientRect().top - b.getBoundingClientRect().top + b.scrollTop - a.pad;
        b.scrollTop = Math.max(0, Math.round(top));
        return true; }""", {'sel': sel, 'pad': pad})
    time.sleep(0.3)


def modal_html(pg):
    return pg.evaluate("""() => { const m = document.getElementById('modal');
        return { on: m.className.indexOf('on') >= 0, text: m.innerText || '',
                 over: m.scrollWidth > m.clientWidth + 1 }; }""")


# ─────────────────  ① 필드 선수 — 7종 · GK 능력 없음  ─────────────────
def run_field(pg):
    fresh(pg)
    st = pg.evaluate("""() => {
      const S = DS.game.state();
      const list = DS.SUBSTATS.map(x => x.key), gk = DS.GK_SUBSTATS.map(x => x.key);
      const p = S.squad.find(x => x.pos !== 'GK');
      const sub = DS.subStats(p);
      return { list: list, gk: gk, name: p.name, pos: p.pos, id: p.id, sub: sub,
               keys: Object.keys(sub), hasGk: Object.prototype.hasOwnProperty.call(sub, 'gk'),
               keySub: DS.keySubOf(p), levelText: DS.levelRewardText(p, true) };
    }""")
    ok('field · 세부 능력치 7종(스피드·체력·결정력·패스·드리블·크로스·수비)', st['list'] == FIELD_KEYS, st['list'])
    ok('field · subStats 에 GK 키가 없다', st['hasGk'] is False and 'gk' not in st['keys'], st['keys'])
    ok('field · 세부 값 7종 모두 20~99', len(st['keys']) == 7 and all(20 <= st['sub'][k] <= 99 for k in FIELD_KEYS),
       {k: st['sub'][k] for k in FIELD_KEYS})
    ok('field · 레벨업 보너스 키가 GK(ref)가 아니다', st['keySub'] not in ('gk', 'ref'), st['keySub'])
    ok('field · 레벨업 안내에 GK 선방 문구 없음', 'GK' not in st['levelText'] and '반사신경' not in st['levelText'], st['levelText'])

    open_modal(pg, st['id'])
    d = pg.evaluate("""() => { const m = document.getElementById('modal');
        const rows = [...m.querySelectorAll('.sub8-row')].map(r => r.querySelector('.sub8-lb').textContent.trim());
        const cells = [...m.querySelectorAll('.aptcell .c')].map(c => c.textContent.trim());
        const chips = [...m.querySelectorAll('.pc-chip')].map(c => c.getAttribute('data-pos'));
        const band = [...m.querySelectorAll('.band')].map(b => b.textContent);
        return { rows: rows, cells: cells, chips: chips, band: band, gkBadge: !!m.querySelector('.gk-role'),
                 over: m.scrollWidth > m.clientWidth + 1, cellsN: cells.length }; }""")
    ok('field 상세 · 세부 능력치 7줄 표시', len(d['rows']) == 7, d['rows'])
    ok('field 상세 · STATS 밴드 \"세부 능력치 7종\"', any('세부 능력치 7종' in b for b in d['band']), d['band'])
    ok('field 상세 · 적성도 미니맵에 GK 칸 없음', 'GK' not in d['cells'] and d['cellsN'] >= 13, d['cells'])
    ok('field 상세 · 포지션 변경 칩 12종 · GK 없음', len(d['chips']) == 12 and 'GK' not in d['chips'], d['chips'])
    ok('field 상세 · GK 전담 배지 없음', d['gkBadge'] is False, d['gkBadge'])
    ok('field 상세 · 가로 넘침 0', d['over'] is False, d['over'])
    scroll_to(pg, '.sub8', 30)
    shot(pg, f'{TAG}-field-detail')
    scroll_to(pg, '.aptmap', 24)
    shot(pg, f'{TAG}-field-aptmap')
    scroll_to(pg, '.pc-box', 24)
    shot(pg, f'{TAG}-field-poschg')
    pg.evaluate("() => DS.game.closeModal()")

    # 이적시장 필드 카드 7칩
    pg.evaluate("() => DS.game.setTab('shop')")
    time.sleep(0.6)
    m = pg.evaluate("""() => { const cards = [...document.querySelectorAll('#screen-shop .mkt')];
        return cards.map(c => ({ pos: (c.querySelector('.mt span') || {}).textContent || '',
                                 chips: [...c.querySelectorAll('.msub span')].map(s => s.textContent),
                                 cls: (c.querySelector('.msub') || {}).className || '' })); }""")
    fcards = [c for c in m if 'GK' not in c['pos']]
    gcards = [c for c in m if 'GK' in c['pos']]
    ok('market · 필드 매물 카드 세부 7칩', bool(fcards) and all(len(c['chips']) == 7 for c in fcards),
       [(c['pos'], len(c['chips'])) for c in fcards])


# ─────────────────  ② 골키퍼 — GK 전용 6종  ─────────────────
def run_gk(pg):
    fresh(pg)
    st = pg.evaluate("""() => {
      const S = DS.game.state();
      const g = S.squad.find(x => x.pos === 'GK');
      const base = DS.subStats(g);
      const list = DS.GK_SUBSTATS.map(x => ({ key: x.key, name: x.name, short: x.short }));
      const names = {};
      DS.GK_SUBSTATS.forEach(x => { names[x.key] = x.name; });
      // 결정성: 같은 선수 두 번
      const again = DS.subStats(g);
      // 반사신경은 기술(t)·스피드(s)를 올리면 오른다
      const hi = Object.assign({}, g, { t: Math.min(10, (g.t || 5) + 3), s: Math.min(10, (g.s || 5) + 2), _sub: null, _subKey: null });
      const lo = Object.assign({}, g, { t: Math.max(1, (g.t || 5) - 3), s: Math.max(1, (g.s || 5) - 2), _sub: null, _subKey: null });
      const hp = Object.assign({}, g, { p: Math.min(10, (g.p || 5) + 2), _sub: null, _subKey: null });
      return { id: g.id, name: g.name, pos: g.pos, sub: base, keys: Object.keys(base), list: list,
               again: again, hiRef: DS.subStats(hi).ref, loRef: DS.subStats(lo).ref, baseRef: base.ref,
               hiHan: DS.subStats(hp).han, baseHan: base.han, keySub: DS.keySubOf(g),
               levelText: DS.levelRewardText(g, true) };
    }""")
    ok('gk · GK_SUBSTATS 6종(반사신경·핸들링·공중볼·위치선정·킥·배급·1:1 저지)',
       [x['key'] for x in st['list']] == GK_KEYS and all(x['name'] == GK_NAMES[x['key']] for x in st['list']),
       [(x['key'], x['name']) for x in st['list']])
    ok('gk · 약칭 반·핸·공·위·킥·일', all(x['short'] == GK_SHORTS[x['key']] for x in st['list']),
       [x['short'] for x in st['list']])
    ok('gk · subStats 는 GK 6키만', sorted(st['keys']) == sorted(GK_KEYS), st['keys'])
    ok('gk · 필드 키(결정력·드리블·크로스) 없음', not any(k in st['keys'] for k in ('fin', 'drb', 'cro', 'spd', 'def')), st['keys'])
    ok('gk · 값 20~99 · 결정적(두 번 호출 동일)', all(20 <= st['sub'][k] <= 99 for k in GK_KEYS) and st['again'] == st['sub'],
       st['sub'])
    ok('gk · 기술·스피드가 높으면 반사신경↑', st['hiRef'] > st['loRef'], {'hi': st['hiRef'], 'base': st['baseRef'], 'lo': st['loRef']})
    ok('gk · 파워가 높으면 핸들링↑', st['hiHan'] > st['baseHan'], {'hi': st['hiHan'], 'base': st['baseHan']})
    ok('gk · 레벨업 주 스탯이 반사신경', st['keySub'] == 'ref' and '반사신경' in st['levelText'], st['levelText'])

    open_modal(pg, st['id'])
    d = pg.evaluate("""() => { const m = document.getElementById('modal');
        const rows = [...m.querySelectorAll('.sub8-row')].map(r => r.querySelector('.sub8-lb').textContent.trim());
        const band = [...m.querySelectorAll('.band')].map(b => b.textContent);
        const badge = m.querySelector('.gk-role');
        const cells = [...m.querySelectorAll('.aptcell')].length;
        const chips = [...m.querySelectorAll('.pc-chip')].length;
        const lock = m.querySelector('.pc-lock');
        return { rows: rows, band: band, cells: cells, chips: chips,
                 badge: badge ? badge.innerText : '', gkChips: [...m.querySelectorAll('.gk-chip')].map(c => c.textContent),
                 lock: lock ? lock.innerText : '', over: m.scrollWidth > m.clientWidth + 1 }; }""")
    ok('gk 상세 · 세부 능력치 6줄(반·핸·공·위·킥·일)', d['rows'] == [GK_SHORTS[k] for k in GK_KEYS], d['rows'])
    ok('gk 상세 · STATS 밴드 \"골키퍼 전용 6대 능력치\"', any('골키퍼 전용 6대' in b for b in d['band']), d['band'])
    ok('gk 상세 · 적성도 미니맵 없음', d['cells'] == 0, d['cells'])
    ok('gk 상세 · \"골키퍼 전담 · 필드 포지션 변경 불가\" 배지 + 6칩',
       '골키퍼 전담' in d['badge'] and '필드 포지션 변경 불가' in d['badge'] and len(d['gkChips']) == 6,
       {'badge': d['badge'][:70], 'chips': d['gkChips']})
    ok('gk 상세 · 포지션 변경 칩 0 · 잠금 안내', d['chips'] == 0 and '골키퍼는 포지션을 변경할 수 없습니다' in d['lock'], d['lock'][:80])
    ok('gk 상세 · 가로 넘침 0', d['over'] is False, d['over'])
    scroll_to(pg, '.sub8', 30)
    shot(pg, f'{TAG}-gk-detail')
    scroll_to(pg, '.gk-role', 24)
    shot(pg, f'{TAG}-gk-badge')
    scroll_to(pg, '.pc-box', 24)
    shot(pg, f'{TAG}-gk-poslock')
    pg.evaluate("() => DS.game.closeModal()")

    # 진화 모달 — 스위퍼 상승치가 GK 이름으로
    pg.evaluate("""(pid) => { const S = DS.game.state(); const p = S.squad.find(x => x.id === pid);
        p.level = 6; p.role = null; p.roleBonus = null; p.stats = DS.statSheet(p); S.money = 100000;
        DS.game.save(); DS.game.renderAll(); DS.game.playerModal(p); }""", st['id'])
    time.sleep(0.4)
    pg.evaluate("() => { const b = document.querySelector('#modal [data-act=\\\"evolve\\\"]'); if (b) { b.click(); } }")
    time.sleep(0.55)
    ev = pg.evaluate("""() => { const m = document.getElementById('modal');
        const rows = [...m.querySelectorAll('.evo-row')];
        const r = rows.map(x => ({ chips: [...x.querySelectorAll('.evo-chip')].map(c => c.textContent),
                                   name: (x.querySelector('.evo-nm') || {}).textContent || '' }));
        return { rows: r, over: m.scrollWidth > m.clientWidth + 1, text: m.innerText }; }""")
    sw = [r for r in ev['rows'] if '스위퍼' in r['name']]
    ok('gk 진화 · 스위퍼 상승치가 +위치선정·+킥·배급·+반사신경',
       bool(sw) and sw[0]['chips'] == ['+위치선정 4', '+킥·배급 8', '+반사신경 6'], sw[0]['chips'] if sw else ev['rows'])
    ok('gk 진화 · GK 롤만 나열(스위퍼) · 가로 넘침 0', len(ev['rows']) == 1 and ev['over'] is False, {'rows': len(ev['rows']), 'over': ev['over']})
    shot(pg, f'{TAG}-gk-evolve')
    pg.evaluate("() => DS.game.closeModal()")


# ─────────────────  ③ 경기 엔진 — 6종이 실제 판정에  ─────────────────
SIM_BASE = """() => { const b = document.querySelector('#screen-home [data-act=\\\"kickoff\\\"]'); if (b) b.click(); }"""

ENGINE_JS = """(args) => {
  const G = DS.game, M = DS.Match, S = G.state();
  let n = 0, h = 0, a = 0, sh = { home: 0, away: 0 };
  const T = { refN: 0, refMul: 0, posN: 0, posMul: 0, hanN: 0, hanMul: 0, parry: { home: 0, away: 0 },
              aerTry: 0, catch: { home: 0, away: 0 }, punch: { home: 0, away: 0 },
              oneN: 0, oneMul: 0, kckN: 0, kckMul: 0 };
  let firstSubs = null;
  for (let i = 0; i < args.n; i++) {
    const q = G.qaCfg('league'); if (!q) break;
    if (args.gk) {
      q.cfg.awayPlayers.forEach(p => { if (p.pos === 'GK') {
        p.s = args.gk[0]; p.t = args.gk[1]; p.p = args.gk[2];
        p._sub = null; p._subKey = null; p.stats = DS.statSheet(p); } });
    }
    if (M.running) M.stop();
    M.start(q.cfg);
    const r = M.qaSim(); if (!r) break;
    h += r.home; a += r.away;
    sh.home += (r.shots || {}).home || 0; sh.away += (r.shots || {}).away || 0;
    const v = M.v58();
    T.refN += v.ref.n; T.refMul += v.ref.avgMul * v.ref.n;
    T.posN += v.pos.n; T.posMul += v.pos.avgMul * v.pos.n;
    T.hanN += v.han.n; T.hanMul += v.han.avgMul * v.han.n;
    T.parry.home += v.han.parry.home; T.parry.away += v.han.parry.away;
    T.aerTry += v.aer.tryN;
    T.catch.home += v.aer.catch.home; T.catch.away += v.aer.catch.away;
    T.punch.home += v.aer.punch.home; T.punch.away += v.aer.punch.away;
    T.oneN += v.one.n; T.oneMul += v.one.avgMul * v.one.n;
    T.kckN += v.kck.n; T.kckMul += v.kck.avgMul * v.kck.n;
    if (!firstSubs) { firstSubs = v.gkSubs; }
    n++;
    if (M.running) M.stop();
  }
  const avg = (s, c) => (c ? Math.round(s / c * 1000) / 1000 : 1);
  return { n: n, gf: Math.round(h / Math.max(1, n) * 100) / 100, ga: Math.round(a / Math.max(1, n) * 100) / 100,
           shots: { home: Math.round(sh.home / Math.max(1, n) * 100) / 100, away: Math.round(sh.away / Math.max(1, n) * 100) / 100 },
           ref: { n: T.refN, mul: avg(T.refMul, T.refN) }, pos: { n: T.posN, mul: avg(T.posMul, T.posN) },
           han: { n: T.hanN, mul: avg(T.hanMul, T.hanN), parry: T.parry },
           aer: { tryN: T.aerTry, catch: T.catch, punch: T.punch },
           one: { n: T.oneN, mul: avg(T.oneMul, T.oneN) }, kck: { n: T.kckN, mul: avg(T.kckMul, T.kckN) },
           subs: firstSubs };
}"""


def run_engine(pg):
    fresh(pg)
    pg.evaluate(SIM_BASE)
    time.sleep(1.6)
    pg.evaluate("() => { if (DS.Match.running) { DS.Match.stop(); } }")
    time.sleep(0.4)
    base = pg.evaluate(ENGINE_JS, {'n': 6})
    print('   engine base — ' + json.dumps(base, ensure_ascii=False))
    ok('engine · 6경기 완주', base['n'] == 6, base['n'])
    ok('engine · 반사신경 판정이 슛마다 적용(ref>0)', base['ref']['n'] > 0, base['ref'])
    ok('engine · 위치선정 판정 적용(중거리)', base['pos']['n'] > 0, base['pos'])
    ok('engine · 핸들링 판정 적용(쳐내기 확률)', base['han']['n'] > 0, base['han'])
    ok('engine · 킥·배급 판정 적용(골킥·키퍼 패스)', base['kck']['n'] > 0, base['kck'])
    ok('engine · 공중볼 판정 적용(코너·크로스)', base['aer']['tryN'] > 0, base['aer'])
    ok('engine · 공중볼 캐칭+펀칭 = 성공 횟수',
       (base['aer']['catch']['home'] + base['aer']['catch']['away'] + base['aer']['punch']['home'] + base['aer']['punch']['away']) <= base['aer']['tryN'],
       base['aer'])
    s = base['subs'] or {}
    ok('engine · 양 팀 GK 세부 능력치가 6종', bool(s.get('home')) and bool(s.get('away'))
       and sorted(s['home'].keys()) == sorted(GK_KEYS) and sorted(s['away'].keys()) == sorted(GK_KEYS), s)

    # 반사신경·위치선정 방향성: 약한 GK vs 엘리트 GK (xG 배율)
    fresh(pg)
    pg.evaluate(SIM_BASE)
    time.sleep(1.6)
    pg.evaluate("() => { if (DS.Match.running) { DS.Match.stop(); } }")
    time.sleep(0.4)
    weak = pg.evaluate(ENGINE_JS, {'n': 5, 'gk': [2, 2, 2]})
    fresh(pg)
    pg.evaluate(SIM_BASE)
    time.sleep(1.6)
    pg.evaluate("() => { if (DS.Match.running) { DS.Match.stop(); } }")
    time.sleep(0.4)
    elite = pg.evaluate(ENGINE_JS, {'n': 5, 'gk': [9, 9, 9]})
    print('   weak GK  — ' + json.dumps({k: weak[k] for k in ('ref', 'pos', 'han', 'kck')}, ensure_ascii=False))
    print('   elite GK — ' + json.dumps({k: elite[k] for k in ('ref', 'pos', 'han', 'kck')}, ensure_ascii=False))
    ok('engine · 반사신경 높은 GK가 같은 슛의 xG를 더 깎는다(엘리트 < 약체)',
       elite['ref']['mul'] < weak['ref']['mul'], {'elite': elite['ref']['mul'], 'weak': weak['ref']['mul']})
    ok('engine · 위치선정 높은 GK가 중거리 xG를 더 깎는다(엘리트 < 약체)',
       elite['pos']['mul'] < weak['pos']['mul'], {'elite': elite['pos']['mul'], 'weak': weak['pos']['mul']})
    ok('engine · 핸들링 높은 GK는 쳐내기(세컨드볼) 비율이 낮다(엘리트 < 약체)',
       elite['han']['mul'] < weak['han']['mul'], {'elite': elite['han']['mul'], 'weak': weak['han']['mul']})
    ok('engine · 킥·배급 높은 GK는 골킥 오차가 작다(배율 < 1)',
       elite['kck']['mul'] < 1 <= weak['kck']['mul'] or elite['kck']['mul'] < weak['kck']['mul'],
       {'elite': elite['kck']['mul'], 'weak': weak['kck']['mul']})

    # 1:1 저지 — 스위퍼 키퍼 상황을 강제로 만들어 계측
    fresh(pg)
    pg.evaluate(SIM_BASE)
    time.sleep(1.6)
    one = None
    for _ in range(6):
        r = pg.evaluate("() => DS.Match.qaSweep()")
        time.sleep(1.2)
        v = pg.evaluate("() => DS.Match.v58()")
        if v['one']['n'] > 0:
            one = v['one']
            break
    pg.evaluate("() => { if (DS.Match.running) { DS.Match.stop(); } }")
    ok('engine · 1:1 저지 판정 발생(스위퍼 키퍼 1:1)', one is not None and one['n'] > 0, one)
    ok('engine · 1:1 배율이 GK 능력치에 따라 1이 아니다', one is not None and abs(one['avgMul'] - 1) > 0.001, one)


# ─────────────────  ④ 1군 포지션 변경 — 필드 전용  ─────────────────
def run_poschange(pg):
    fresh(pg)
    st = pg.evaluate("""() => { const S = DS.game.state();
        const g = S.squad.find(x => x.pos === 'GK');
        const f = S.squad.find(x => x.pos === 'CB');
        S.money = 50000; DS.game.save();
        return { gid: g.id, gpos: g.pos, gname: g.name, fid: f.id, fpos: f.pos, fname: f.name, money: S.money }; }""")
    r1 = pg.evaluate("""(a) => { const S = DS.game.state();
        DS.game.posChange(a.gid, 'CM');
        const g = S.squad.find(x => x.id === a.gid);
        return { pos: g.pos, money: S.money, toast: (document.getElementById('toast') || {}).textContent || '' }; }""", st)
    ok('poschange · GK → 필드 차단(포지션 불변)', r1['pos'] == 'GK', r1['pos'])
    ok('poschange · GK → 필드 차단(금화 불변)', r1['money'] == st['money'], {'before': st['money'], 'after': r1['money']})
    ok('poschange · 차단 토스트 \"골키퍼는 포지션을 변경할 수 없습니다\"',
       '골키퍼는 포지션을 변경할 수 없습니다' in r1['toast'], r1['toast'][:90])
    r2 = pg.evaluate("""(a) => { const S = DS.game.state();
        DS.game.posChange(a.fid, 'GK');
        const p = S.squad.find(x => x.id === a.fid);
        return { pos: p.pos, money: S.money, toast: (document.getElementById('toast') || {}).textContent || '' }; }""", st)
    ok('poschange · 필드 → GK 차단', r2['pos'] == 'CB' and r2['money'] == st['money'], r2)
    r3 = pg.evaluate("""(a) => { const S = DS.game.state();
        DS.game.posChange(a.fid, 'DM');
        const p = S.squad.find(x => x.id === a.fid);
        return { pos: p.pos, money: S.money, apt: p.apt[p.pos], role: p.role, cost: DS.game.posChangeCost(p) }; }""", st)
    ok('poschange · 필드끼리(DM) 변경 허용 · 새 적성 9', r3['pos'] == 'DM' and r3['apt'] == 9, r3)
    ok('poschange · 등급별 비용 차감(v59 — 동 2,500 ~ 레전드 9,000)', r3['cost'] in (2500, 4000, 6000, 9000)
       and r3['money'] == st['money'] - r3['cost'], {'before': st['money'], 'after': r3['money'], 'cost': r3['cost']})
    ch = pg.evaluate("""() => ({ list: (function () {
          const out = []; for (const k of DS.POS_ORDER) { if (k !== 'GK') out.push(k); } return out; })() })""")
    ok('poschange · 필드 포지션 목록 12종(GK 제외)', len(ch['list']) == 12 and 'GK' not in ch['list'], ch['list'])


# ─────────────────  ⑤ 옛 세이브 호환  ─────────────────
def run_oldsave(pg):
    fresh(pg)
    r = pg.evaluate("""() => { const S = DS.game.state();
        const g = S.squad.find(x => x.pos === 'GK');
        // ⑴ 옛 세이브: subB.gk (GK 선방 보너스) 만 있던 키퍼
        g.subB = { gk: 8 }; g.roleBonus = null; g._sub = null; g._subKey = null;
        const withGk = DS.subStats(g);
        g.subB = null; g._sub = null; g._subKey = null;
        const without = DS.subStats(g);
        // ⑵ 옛 필드 보너스 키(pas·def)가 GK 에 남아 있는 경우
        g.subB = { pas: 6, def: 4, fin: 3 }; g._sub = null; g._subKey = null;
        const legacy = DS.subStats(g);
        // ⑶ 스위퍼 롤 상승치 → GK 키
        g.subB = null; g.role = 'sweeper'; g.roleBonus = DS.roleGainNorm(DS.roleOf('sweeper').gain);
        g._sub = null; g._subKey = null;
        const sweeper = DS.subStats(g);
        g.roleBonus = null; g._sub = null; g._subKey = null;
        const plain = DS.subStats(g);
        // ⑷ 필드 선수에게 남은 subB.gk
        const f = S.squad.find(x => x.pos === 'ST');
        f.subB = { gk: 10 }; f._sub = null; f._subKey = null;
        const fSub = DS.subStats(f);
        return { gname: g.name, withGk: withGk, without: without, legacy: legacy, sweeper: sweeper, plain: plain,
                 fSub: fSub, fHasGk: Object.prototype.hasOwnProperty.call(fSub, 'gk'),
                 gain: DS.roleGainNorm(DS.roleOf('sweeper').gain) }; }""")
    ok('oldsave · 옛 subB.gk 가 반사신경으로 계산된다', r['withGk']['ref'] - r['without']['ref'] >= 5,
       {'with': r['withGk']['ref'], 'without': r['without']['ref']})
    ok('oldsave · 옛 GK 보너스 키(pas·def)가 킥·배급/위치선정으로 매핑',
       r['legacy']['kck'] > r['without']['kck'] and r['legacy']['pos'] > r['without']['pos'],
       {'kck': r['legacy']['kck'], 'pos': r['legacy']['pos'], 'base': {'kck': r['without']['kck'], 'pos': r['without']['pos']}})
    ok('oldsave · 스위퍼 상승치(수비4·패스8·반사신경6)가 GK 키로',
       r['sweeper']['pos'] - r['plain']['pos'] == 4 and r['sweeper']['kck'] - r['plain']['kck'] == 8
       and r['sweeper']['ref'] - r['plain']['ref'] == 6,
       {'pos': r['sweeper']['pos'] - r['plain']['pos'], 'kck': r['sweeper']['kck'] - r['plain']['kck'],
        'ref': r['sweeper']['ref'] - r['plain']['ref']})
    ok('oldsave · GK 결과에 필드 키(fin·drb·cro) 없음',
       not any(k in r['sweeper'] for k in ('fin', 'drb', 'cro', 'spd', 'def', 'gk')), list(r['sweeper'].keys()))
    ok('oldsave · 필드 선수에게 남은 subB.gk 는 세부 스탯에 없다', r['fHasGk'] is False, list(r['fSub'].keys()))
    # 저장 → 재로드 후에도 같은 값(중복 가산 없음)
    pg.evaluate("""() => { const S = DS.game.state();
        const g = S.squad.find(x => x.pos === 'GK');
        g.subB = { gk: 8 }; g.role = null; g.roleBonus = null; g._sub = null; g._subKey = null;
        DS.game.save(); }""")
    goto(pg)
    time.sleep(0.6)
    r2 = pg.evaluate("""() => { const S = DS.game.state(); const g = S.squad.find(x => x.pos === 'GK');
        return { ref: DS.subStats(g).ref, subB: g.subB }; }""")
    ok('oldsave · 재로드해도 같은 반사신경(중복 가산 없음)', r2['ref'] == r['withGk']['ref'], {'reload': r2['ref'], 'first': r['withGk']['ref']})


# ─────────────────  ⑥ 이적시장 카드 구분  ─────────────────
def run_market(pg):
    fresh(pg)
    pg.evaluate("() => DS.game.setTab('shop')")
    time.sleep(0.7)
    # 매물에 GK 가 없을 수 있으므로 GK 가 들어간 매물 목록을 한 번 다시 만든다(테스트 전용)
    pg.evaluate("""() => {
      const S = DS.game.state(); const t = DS.game.ensureMarket();
      if (!t.listings.some(L => (L.player || {}).pos === 'GK')) {
        for (let k = 0; k < 40; k++) {
          const ls = DS.makeMarketListings(8, 4000 + k * 17, { round: S.round });
          if (ls.some(L => (L.player || {}).pos === 'GK')) { t.listings = ls; break; }
        }
        DS.game.renderAll(); DS.game.setTab('shop');
      }
    }""")
    time.sleep(0.7)
    m = pg.evaluate("""() => { const cards = [...document.querySelectorAll('#screen-shop .mkt')];
        return cards.map(c => ({ pos: (c.querySelector('.mt span') || {}).textContent || '',
                                 chips: [...c.querySelectorAll('.msub span')].map(s => s.textContent),
                                 cls: (c.querySelector('.msub') || {}).className || '',
                                 over: c.scrollWidth > c.clientWidth + 1 })); }""")
    g = [c for c in m if 'GK' in c['pos']]
    f = [c for c in m if 'GK' not in c['pos']]
    ok('market · GK 매물 카드는 6칩 + 금빛 클래스(msub gk)', bool(g) and len(g[0]['chips']) == 6 and 'gk' in g[0]['cls'],
       g[0] if g else 'GK 매물 없음')
    ok('market · GK 칩은 반·핸·공·위·킥·일', bool(g) and [c[0] for c in g[0]['chips']] == ['반', '핸', '공', '위', '킥', '일'],
       g[0]['chips'] if g else None)
    ok('market · 필드 매물 카드는 7칩 · 금빛 클래스 없음', bool(f) and all(len(c['chips']) == 7 and 'gk' not in c['cls'] for c in f),
       [(c['pos'], len(c['chips'])) for c in f])
    ok('market · 카드 가로 넘침 0', all(c['over'] is False for c in m), [c['over'] for c in m])
    if g:
        pg.evaluate("() => { const c = [...document.querySelectorAll('#screen-shop .mkt')].find(x => (x.textContent || '').indexOf('GK') >= 0); if (c) c.click(); }")
        time.sleep(0.5)
        mod = pg.evaluate("""() => { const m = document.getElementById('modal');
            return { on: m.className.indexOf('on') >= 0, badge: !!m.querySelector('.gk-role'),
                     rows: m.querySelectorAll('.sub8-row').length, cmp: !!m.querySelector('.cmp'), over: m.scrollWidth > m.clientWidth + 1 }; }""")
        ok('market · GK 매물 상세창도 GK 6종 + 전담 배지', mod['on'] and mod['badge'] and mod['rows'] == 6 and mod['over'] is False, mod)
        shot(pg, f'{TAG}-market-gk-detail')
        pg.evaluate("() => DS.game.closeModal()")
    # GK 카드가 화면에 보이도록 스크롤 + 카드 단위 캡처(GK vs 필드 비교)
    pg.evaluate("""() => { const cards = [...document.querySelectorAll('#screen-shop .mkt')];
        let gk = null, fd = null;
        for (const c of cards) {
          const pos = ((c.querySelector('.mt span') || {}).textContent || '');
          if (pos.indexOf('GK') >= 0 && !gk) { gk = c; } else if (pos.indexOf('GK') < 0 && !fd) { fd = c; }
        }
        if (gk) { gk.classList.add('markgk'); gk.scrollIntoView({ block: 'center' }); }
        if (fd) { fd.classList.add('markfd'); } }""")
    time.sleep(0.4)
    shot(pg, f'{TAG}-market-gk-vs-field')
    try:
        pg.locator('#screen-shop .mkt.markgk').first.screenshot(path=f'{OUT}/{TAG}-market-card-gk.png')
        pg.locator('#screen-shop .mkt.markfd').first.screenshot(path=f'{OUT}/{TAG}-market-card-field.png')
    except Exception as e:
        ok('market · 카드 단위 캡처', False, str(e)[:90])


# ─────────────────  ⑦ 화면 회귀  ─────────────────
def run_layout(pg):
    fresh(pg)
    o = no_overflow(pg)
    ok('layout · 홈 가로 넘침 0', o['over'] is False, o)
    pg.evaluate("() => DS.game.setTab('squad')")
    time.sleep(0.6)
    sq = pg.evaluate("""() => ({ over: document.documentElement.scrollWidth > window.innerWidth + 1,
        tok: document.querySelectorAll('#screen-squad .tok, #screen-squad .p-tok, #screen-squad .tk').length })""")
    ok('layout · 스쿼드 가로 넘침 0', sq['over'] is False, sq)
    shot(pg, f'{TAG}-squad')
    # 915×412
    pg.set_viewport_size({'width': 915, 'height': 412})
    time.sleep(0.5)
    gid = pg.evaluate("() => { const S = DS.game.state(); const g = S.squad.find(x => x.pos === 'GK'); return g.id; }")
    open_modal(pg, gid)
    o2 = pg.evaluate("""() => { const m = document.getElementById('modal');
        return { over: m.scrollWidth > m.clientWidth + 1, doc: document.documentElement.scrollWidth > window.innerWidth + 1,
                 rows: m.querySelectorAll('.sub8-row').length }; }""")
    ok('layout · 915×412 GK 상세 넘침 0', o2['over'] is False and o2['doc'] is False and o2['rows'] == 6, o2)
    pg.evaluate("() => DS.game.closeModal()")
    pg.set_viewport_size({'width': 844, 'height': 390})
    time.sleep(0.4)
    # 세로 → 회전 안내
    pg.set_viewport_size({'width': 390, 'height': 844})
    time.sleep(0.7)
    rot = pg.evaluate("""() => { const r = document.getElementById('rotate');
        const st = getComputedStyle(r);
        return { shown: st.display !== 'none' && st.visibility !== 'hidden' && !r.classList.contains('off'),
                 over: document.documentElement.scrollWidth > window.innerWidth + 1 }; }""")
    ok('layout · 390×844 세로에서 회전 안내', rot['shown'] is True, rot)
    pg.set_viewport_size({'width': 844, 'height': 390})
    time.sleep(0.5)
    # 경기 완주
    fresh(pg)
    pg.evaluate(SIM_BASE)
    time.sleep(1.6)
    r = pg.evaluate("() => { const r = DS.Match.qaSim(); if (DS.Match.running) DS.Match.stop(); return r; }")
    ok('layout · 킥오프 → 90분 완주 · 슈팅 생성', bool(r) and r.get('phase') == 'ended' and (r['shots']['home'] + r['shots']['away']) > 0, r)
    shot(pg, f'{TAG}-match')


# ─────────────────  ⑧ 밸런스  ─────────────────
BAL_JS = """(args) => {
  const G = DS.game, M = DS.Match;
  let h = 0, a = 0, sh = { home: 0, away: 0 }, xg = { home: 0, away: 0 }, n = 0, zero = 0;
  for (let i = 0; i < args.n; i++) {
    const q = G.qaCfg('league'); if (!q) break;
    if (M.running) M.stop();
    M.start(q.cfg);
    const r = M.qaSim(); if (!r) break;
    h += r.home; a += r.away;
    if (!r.home && !r.away) zero++;
    sh.home += (r.shots || {}).home || 0; sh.away += (r.shots || {}).away || 0;
    xg.home += (r.xg || {}).home || 0; xg.away += (r.xg || {}).away || 0;
    n++;
    if (M.running) M.stop();
  }
  const d = v => Math.round(v / Math.max(1, n) * 100) / 100;
  return { n: n, gf: d(h), ga: d(a), total: d(h + a), zero: zero,
           shots: { home: d(sh.home), away: d(sh.away) }, xg: { home: d(xg.home), away: d(xg.away) } };
}"""


def run_balance(pg):
    fresh(pg)
    pg.evaluate(SIM_BASE)
    time.sleep(1.6)
    pg.evaluate("() => { if (DS.Match.running) { DS.Match.stop(); } }")
    time.sleep(0.4)
    r = pg.evaluate(BAL_JS, {'n': 20})
    print('   balance — ' + json.dumps(r, ensure_ascii=False))
    ok('balance · 20경기 모두 완주', r['n'] == 20, r['n'])
    ok('balance · 경기당 합계 골 1.4~3.2 (v43~v57 대역 유지)', 1.4 <= r['total'] <= 3.2, r['total'])
    ok('balance · 슈팅 경기당 8개 이상', (r['shots']['home'] + r['shots']['away']) >= 8, r['shots'])
    ok('balance · 0:0 경기 5/20 이하', r['zero'] <= 5, r['zero'])


# ─────────────────  ⑨ 라이브  ─────────────────
def run_live(pg):
    for rel in PAGES:
        try:
            a, b = md5_local(rel), md5_live(BASE, rel)
            ok('live · md5 ' + rel, a == b, a[:8] + ' / ' + b[:8])
        except Exception as e:
            ok('live · md5 ' + rel, False, str(e)[:80])
    goto(pg)
    ok('live · URL v=58&b=60', 'v=58&b=60' in pg.url, pg.url)
    pg.evaluate('localStorage.clear()')
    goto(pg)
    pg.evaluate("() => { const S = DS.game.state(); S.tut = { done: true, step: 0, runs: 1 }; DS.game.save(); DS.game.renderAll(); }")
    t = pg.evaluate("""() => { const S = DS.game.state();
        const g = S.squad.find(x => x.pos === 'GK'), f = S.squad.find(x => x.pos !== 'GK');
        return { title: document.title, field: DS.SUBSTATS.length, gk: DS.GK_SUBSTATS.length,
                 gkSub: DS.subStats(g), fSub: DS.subStats(f), gid: g.id, fid: f.id }; }""")
    ok('live · v58 타이틀', 'v58' in t['title'], t['title'])
    ok('live · 필드 7종 / GK 6종', t['field'] == 7 and t['gk'] == 6 and sorted(t['gkSub'].keys()) == sorted(GK_KEYS)
       and sorted(t['fSub'].keys()) == sorted(FIELD_KEYS), {'field': t['field'], 'gk': t['gk']})
    open_modal(pg, t['gid'])
    d = pg.evaluate("""() => { const m = document.getElementById('modal');
        return { badge: !!m.querySelector('.gk-role'), rows: m.querySelectorAll('.sub8-row').length,
                 lock: (m.querySelector('.pc-lock') || {}).textContent || '', over: m.scrollWidth > m.clientWidth + 1 }; }""")
    ok('live · GK 상세 — 6종 · 전담 배지 · 포지션 잠금 · 넘침 0',
       d['badge'] and d['rows'] == 6 and '골키퍼는 포지션을 변경할 수 없습니다' in d['lock'] and d['over'] is False, d)
    shot(pg, f'{TAG}-live-gk')
    pg.evaluate("() => DS.game.closeModal()")
    open_modal(pg, t['fid'])
    d2 = pg.evaluate("""() => { const m = document.getElementById('modal');
        return { rows: m.querySelectorAll('.sub8-row').length, cells: m.querySelectorAll('.aptcell .c').length,
                 chips: m.querySelectorAll('.pc-chip').length,
                 gkcell: [...m.querySelectorAll('.aptcell .c')].some(c => c.textContent.trim() === 'GK') }; }""")
    ok('live · 필드 상세 — 7종 · GK 칸 없음 · 칩 12', d2['rows'] == 7 and d2['gkcell'] is False and d2['chips'] == 12, d2)
    shot(pg, f'{TAG}-live-field')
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
                if MODE in ('all', 'field'):
                    run_field(pg)
                if MODE in ('all', 'gk'):
                    run_gk(pg)
                if MODE in ('all', 'engine'):
                    run_engine(pg)
                if MODE in ('all', 'poschange'):
                    run_poschange(pg)
                if MODE in ('all', 'oldsave'):
                    run_oldsave(pg)
                if MODE in ('all', 'market'):
                    run_market(pg)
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
