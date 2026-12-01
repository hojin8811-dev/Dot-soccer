#!/usr/bin/env python3
"""v57 검증 — 롤 진화 상승 스탯·비용 표기 · 쉬운 움직임 설명 · 진화 보너스 영구 유지

① 롤 11종 쉬운 움직임 설명 (어려운 축구 용어 0 · desc/run 길이 · 11종 전부)
② 진화 모달 — 롤마다 상승치 칩(r.gain) · 진화 비용(EVO_COST) · 844×390 가로 넘침 0
③ 진화 실행 — 금화 차감 · p.roleBonus 교체 · p.stats(공격/수비) · 세부 스탯(fin 등) 상승
④ 영구 유지 — statSheet 재계산 · 레벨업 · 특훈 성장 · 저장/재로드 · 시즌 전환 후에도 그대로
⑤ 반복 진화 펌핑 없음 — A→B→A 로 돌아오면 상승치가 합이 아니라 A 값 그대로(OVR 불변)
⑥ 옛 세이브 보정 — 롤만 있고 상승치가 없는 선수는 로드 시 한 번 채움(중복 가산 없음)
⑦ 화면 회귀 — 홈·스쿼드·클럽 롤 목록·경기 · 콘솔 에러 0 · 390×844 회전 안내

사용:
  python3 scripts/v57_check.py [출력폴더] [all|roles|modal|evolve|persist|pump|oldsave|layout|balance|live]
  URL='https://hojin8811-dev.github.io/Dot-soccer/?v=57&b=59' python3 scripts/v57_check.py out live
"""
import hashlib, json, os, subprocess, sys, time, urllib.parse, urllib.request

os.environ.setdefault('PLAYWRIGHT_BROWSERS_PATH', '/workspace/.cache/ms-playwright')
os.environ['LD_LIBRARY_PATH'] = ('/workspace/.cache/syslibs/usr/lib/x86_64-linux-gnu:'
                                 '/workspace/.cache/syslibs/lib/x86_64-linux-gnu:'
                                 + os.environ.get('LD_LIBRARY_PATH', ''))
from playwright.sync_api import sync_playwright

ROOT = os.environ.get('ROOT', '/workspace/ds-v55')
PORT = int(os.environ.get('PORT') or (8900 + (os.getpid() % 400)))
OUT = sys.argv[1] if len(sys.argv) > 1 else f'{ROOT}/preview/v57'
MODE = sys.argv[2] if len(sys.argv) > 2 else 'all'
os.makedirs(OUT, exist_ok=True)
LIVE = os.environ.get('URL')
BASE = LIVE or f'http://127.0.0.1:{PORT}/index.html?v=57&b=59'
TAG = 'v57-live' if LIVE else 'v57'
PAGES = ['index.html', 'js/data.js', 'js/pvp.js', 'js/match.js', 'js/bgm.js', 'js/game.js', 'css/style.css', 'sw.js']

srv = None
if not LIVE:
    srv = subprocess.Popen([sys.executable, '-m', 'http.server', str(PORT), '--bind', '127.0.0.1'], cwd=ROOT,
                           stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    time.sleep(1.2)

RESULTS = []
ERRS = []
CONS = []

EXPECT_KEYS = ['poacher', 'false9', 'target', 'inverted', 'b2b', 'regista', 'mezzala', 'bpd', 'ifb', 'wingback', 'sweeper']
JARGON = ['하프스페이스', '수적 우위', '빌드업', '레이오프', '템포', '지휘', '박스 투 박스 오가는 엔진', '2선']
BASIC_KEYS = ['s', 't', 'p']     # 기본기 — 진화 gain 에 직접 들어가면 안 된다(OVR·잠재력 불변 설계)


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


# 한 선수를 진화 가능한 상태로 만든다(자금·레벨). id 를 돌려준다.
PREP = """(args) => {
  const G = DS.game, S = G.state();
  S.money = args.money == null ? 100000 : args.money;
  const p = S.squad[args.idx == null ? 9 : args.idx];
  p.level = args.level == null ? 4 : args.level;
  p.role = args.role === undefined ? p.role : args.role;
  p.roleBonus = args.roleBonus === undefined ? p.roleBonus : args.roleBonus;
  p.stats = DS.statSheet(p);
  G.save(); G.renderAll();
  return { id: p.id, name: p.name, pos: p.pos, level: p.level, role: p.role, money: S.money,
           roles: DS.rolesFor(p.pos).map(r => r.key) };
}"""


def read_player(pg, pid):
    return pg.evaluate("""(pid) => {
      const p = DS.game.state().squad.find(q => q.id === pid);
      if (!p) { return null; }
      const st = p.stats || {};
      return { id: p.id, name: p.name, pos: p.pos, level: p.level, role: p.role,
               roleBonus: p.roleBonus || null, stats: { spd: st.spd, atk: st.atk, def: st.def },
               sub: DS.subStats(p), ovr: DS.ratingOf(p), dev: p.dev || 0,
               money: DS.game.state().money };
    }""", pid)


# ─────────────────  ① 롤 11종 쉬운 설명  ─────────────────
def run_roles(pg):
    fresh(pg)
    rows = pg.evaluate("""() => DS.ROLES.map(r => ({ key: r.key, name: r.name, pos: r.pos, need: r.need,
      desc: r.desc, run: r.run || '', gain: r.gain, chips: DS.roleGainList(r) }))""")
    ok('roles · 11종 전부 있음', [r['key'] for r in rows] == EXPECT_KEYS, [r['key'] for r in rows])
    bad_jargon, short, gainbad, channels = [], [], [], []
    for r in rows:
        txt = (r['desc'] or '') + ' ' + (r['run'] or '')
        hit = [w for w in JARGON if w in txt]
        if hit:
            bad_jargon.append((r['key'], hit))
        if len(r['desc']) < 20 or len(r['run']) < 20:
            short.append((r['key'], len(r['desc']), len(r['run'])))
        g = r['gain'] or {}
        if any(k in g for k in BASIC_KEYS):
            gainbad.append((r['key'], list(g.keys())))
        if len(r['chips']) < 2 or len(r['chips']) > 3:
            channels.append((r['key'], len(r['chips'])))
    ok('roles · 어려운 축구 용어 0 (하프스페이스·수적 우위·빌드업·레이오프·템포·지휘)', not bad_jargon, bad_jargon)
    ok('roles · 전부 설명(desc)·움직임(run) 한 줄 이상', not short, short)
    ok('roles · 모든 설명이 "어디로 뛰고 무엇을 하는지" 문장 (20자 이상)', all(len(r['desc']) >= 20 and len(r['run']) >= 20 for r in rows),
       [(r['key'], len(r['desc'])) for r in rows])
    ok('roles · gain 은 기본기(s·t·p)를 건드리지 않음 (OVR·잠재력 불변 설계)', not gainbad, gainbad)
    ok('roles · 롤마다 상승치 칩 2~3개', not channels, channels)
    named = ' / '.join(f"{r['name']}: {' '.join('+' + c['label'] + str(c['v']) for c in r['chips'])}" for r in rows)
    print('   상승치 — ' + named)
    # 움직임 문장에 실제 '뛴다/올라간다/내려온다' 같은 구체 동작이 들어 있는지(초보자용)
    verbs = ['뛰', '올라', '내려', '서서', '들어가', '접어', '기다리', '쏟', '쓸', '넘', '떨어', '오르내리']
    noverb = [r['key'] for r in rows if not any(v in (r['desc'] + r['run']) for v in verbs)]
    ok('roles · 움직임에 구체 동작(뛰다/올라가다/내려오다…) 포함', not noverb, noverb)


# ─────────────────  ② 진화 모달  ─────────────────
def open_evolve(pg, pid):
    pg.evaluate("""(pid) => {
      const p = DS.game.state().squad.find(q => q.id === pid);
      DS.game.playerModal(p);
    }""", pid)
    time.sleep(0.4)
    pg.evaluate("() => { const b = document.querySelector('#modal [data-act=\"evolve\"]'); if (b) { b.click(); } }")
    time.sleep(0.5)


def run_modal(pg):
    fresh(pg)
    prep = pg.evaluate(PREP, {'idx': 9, 'level': 4, 'money': 100000})
    pg.evaluate("() => { const S = DS.game.state(); const q = S.squad[9]; q.role = null; q.roleBonus = null; q.stats = DS.statSheet(q); DS.game.save(); DS.game.renderAll(); }")
    open_evolve(pg, prep['id'])
    m = pg.evaluate("""() => {
      const m = document.getElementById('modal');
      const rows = [...m.querySelectorAll('.evo-row')];
      return { on: m.className.indexOf('on') >= 0,
        title: (m.querySelector('.sheet-head b') || {}).textContent || '',
        rows: rows.length,
        head: rows.map(r => (r.querySelector('.evo-nm') || {}).innerText || ''),
        desc: rows.map(r => ((r.querySelector('.evo-desc') || {}).textContent || '').trim()),
        run: rows.map(r => ((r.querySelector('.evo-run') || {}).textContent || '').trim()),
        chips: rows.map(r => [...r.querySelectorAll('.evo-chip')].map(c => c.textContent.trim())),
        cost: rows.map(r => ((r.querySelector('.evo-cost') || {}).textContent || '').trim()),
        btn: rows.map(r => (r.querySelector('button') || {}).textContent || ''),
        note: ((m.querySelector('.evo-note') || {}).innerText || ''),
        over: m.scrollWidth > m.clientWidth + 1,
        bodyOver: (() => { const b = m.querySelector('.sheet-body'); return b ? b.scrollWidth > b.clientWidth + 1 : null; })() };
    }""")
    roles = pg.evaluate("""(pos) => DS.rolesFor(pos).map(r => ({ key: r.key, name: r.name,
        chips: DS.roleGainList(r).map(c => '+' + c.label + ' ' + c.v) }))""", prep['pos'])
    ok('modal · 진화 모달 열림 · 제목 "롤 진화"', m['on'] and '롤 진화' in m['title'], m['title'])
    ok('modal · 이 포지션의 롤 %d개가 모두 나열' % len(roles), m['rows'] == len(roles), m['rows'])
    ok('modal · 롤마다 쉬운 설명(desc) 표시', all(len(d) >= 15 for d in m['desc']), [len(d) for d in m['desc']])
    ok('modal · 롤마다 "경기 중" 움직임 한 줄 표시', all(x.startswith('🏃') and len(x) > 12 for x in m['run']), m['run'])
    ok('modal · 롤마다 상승치 칩 = r.gain 그대로', all(m['chips'][i] == roles[i]['chips'] for i in range(len(roles))),
       list(zip(m['chips'], [r['chips'] for r in roles])))
    ok('modal · 롤마다 진화 비용(900) 칩 표시', all('900' in c for c in m['cost']), m['cost'])
    ok('modal · 가로 넘침 0 (모달 · 본문)', (m['over'] is False) and (m['bodyOver'] is False), {'over': m['over'], 'body': m['bodyOver']})
    ok('modal · 하단 안내에 유지·교체·비용·OVR 문구',
       ('유지' in m['note']) and ('새 롤' in m['note']) and ('900' in m['note']) and ('OVR' in m['note']), m['note'][:160])
    ok('modal · 버튼 문구(진화하기 / Lv. 필요 / 금화 부족 / 적용 중 중 하나)',
       all(any(k in b for k in ('진화하기', 'Lv.', '금화 부족', '적용 중')) for b in m['btn']), m['btn'])
    shot(pg, f'{TAG}-evolve-modal')

    # 진화 후 — 지금 롤 강조 + "적용 중" + 상승치 on 칩
    key = roles[0]['key']
    pg.evaluate("""(key) => {
      const b = [...document.querySelectorAll('#modal [data-act=\"evolvepick\"]')].find(x => x.getAttribute('data-k') === key);
      if (b) { b.click(); }
    }""", key)
    time.sleep(0.6)
    open_evolve(pg, prep['id'])
    m2 = pg.evaluate("""() => {
      const m = document.getElementById('modal');
      const row = m.querySelector('.evo-row.on');
      return { on: m.className.indexOf('on') >= 0, hasOn: !!row,
        tag: row ? ((row.querySelector('.evo-tag') || {}).textContent || '') : '',
        onChips: row ? [...row.querySelectorAll('.evo-chip.on')].length : 0,
        now: ((m.querySelector('.evo-now') || {}).innerText || ''),
        over: m.scrollWidth > m.clientWidth + 1 };
    }""")
    ok('modal · 적용 중인 롤 행 강조 + "지금 롤" 태그', m2['hasOn'] and '지금 롤' in m2['tag'], m2)
    ok('modal · 적용 중 상승치 칩 강조(.evo-chip.on)', m2['onChips'] >= 2, m2['onChips'])
    ok('modal · 상단에 "지금 적용 중 · 롤이름" + 유지 안내', '지금 적용 중' in m2['now'] and '남습니다' in m2['now'], m2['now'][:120])
    ok('modal · 적용 중 상태에서도 가로 넘침 0', m2['over'] is False, m2['over'])
    shot(pg, f'{TAG}-evolve-modal-active')
    # 하단 안내까지 스크롤해서 보이는지(토스트가 사라진 뒤)
    time.sleep(2.4)
    pg.evaluate("() => { const b = document.querySelector('#modal .sheet-body'); if (b) { b.scrollTop = b.scrollHeight; } }")
    time.sleep(0.3)
    shot(pg, f'{TAG}-evolve-modal-note')
    # 915×412 (다른 실기 비율) — 가로 넘침 0
    pg.set_viewport_size({'width': 915, 'height': 412})
    time.sleep(0.5)
    m3 = pg.evaluate("() => { const m = document.getElementById('modal'); return { over: m.scrollWidth > m.clientWidth + 1, rows: m.querySelectorAll('.evo-row').length }; }")
    ok('modal · 915×412 에서도 가로 넘침 0 · 롤 행 유지', m3['over'] is False and m3['rows'] >= 2, m3)
    shot(pg, f'{TAG}-evolve-modal-915x412')
    pg.set_viewport_size({'width': 844, 'height': 390})
    time.sleep(0.4)
    pg.evaluate("() => DS.game.closeModal()")


# ─────────────────  ③ 진화 실행  ─────────────────
def run_evolve(pg):
    fresh(pg)
    prep = pg.evaluate(PREP, {'idx': 9, 'level': 4, 'money': 100000})
    pg.evaluate("() => { const S = DS.game.state(); const q = S.squad[9]; q.role = null; q.roleBonus = null; q.stats = DS.statSheet(q); DS.game.save(); DS.game.renderAll(); }")
    before = read_player(pg, prep['id'])
    open_evolve(pg, prep['id'])
    key = pg.evaluate("""() => { const b = document.querySelector('#modal [data-act=\"evolvepick\"]');
        return b ? b.getAttribute('data-k') : null; }""")
    gain = pg.evaluate("""(k) => { const r = DS.roleOf(k); const l = DS.roleGainList(r);
        return { atk: (r.gain.atk || 0), def: (r.gain.def || 0), labels: l.map(c => c.k + ':' + c.v), chips: l }; }""", key)
    pg.evaluate("""(key) => {
      const b = [...document.querySelectorAll('#modal [data-act=\"evolvepick\"]')].find(x => x.getAttribute('data-k') === key);
      if (b) { b.click(); }
    }""", key)
    time.sleep(0.7)
    after = read_player(pg, prep['id'])
    rb = pg.evaluate("(k) => DS.roleGainNorm(DS.roleOf(k).gain)", key)
    ok('evolve · 금화 900 차감', before['money'] - after['money'] == 900, {'before': before['money'], 'after': after['money']})
    ok('evolve · 롤 적용 (%s)' % key, after['role'] == key, after['role'])
    ok('evolve · p.roleBonus = 새 롤 상승치', after['roleBonus'] == rb, after['roleBonus'])
    d_atk = after['stats']['atk'] - before['stats']['atk']
    ok('evolve · 공격(3종)이 gain.atk 만큼 상승', d_atk == gain['atk'] or after['stats']['atk'] == 99,
       {'gain': gain['atk'], 'before': before['stats']['atk'], 'after': after['stats']['atk']})
    if gain['def']:
        d_def = after['stats']['def'] - before['stats']['def']
        ok('evolve · 수비(3종)가 gain.def 만큼 상승', d_def == gain['def'] or after['stats']['def'] == 99,
           {'gain': gain['def'], 'before': before['stats']['def'], 'after': after['stats']['def']})
    # 세부 스탯 — gain 에 있는 키가 실제로 올랐는지
    subs = pg.evaluate("(k) => DS.roleGainList(DS.roleOf(k)).filter(c => ['fin','pas','drb','cro','phy','gk'].indexOf(c.k) >= 0)", key)
    subok = []
    for c in subs:
        b0, a0 = before['sub'][c['k']], after['sub'][c['k']]
        subok.append((c['k'], b0, a0, c['v'], (a0 - b0) == c['v'] or a0 == 99))
    ok('evolve · 세부 능력치(결정력·패스 등)도 gain 만큼 상승', all(x[4] for x in subok), subok)
    ok('evolve · OVR(기본기)은 그대로 — 잠재력·성장 곡선 불변', before['ovr'] == after['ovr'], {'before': before['ovr'], 'after': after['ovr']})
    ok('evolve · 화면 토스트에 상승치 문구', '진화 완료' in pg.evaluate("() => (document.querySelector('.toast, #toast') || {}).textContent || ''"),
       pg.evaluate("() => (document.querySelector('.toast, #toast') || {}).textContent || ''")[:90])
    shot(pg, f'{TAG}-after-evolve')


# ─────────────────  ④ 영구 유지  ─────────────────
def run_persist(pg):
    fresh(pg)
    prep = pg.evaluate(PREP, {'idx': 9, 'level': 4, 'money': 100000})
    pg.evaluate("() => { const S = DS.game.state(); const q = S.squad[9]; q.role = null; q.roleBonus = null; q.stats = DS.statSheet(q); DS.game.save(); DS.game.renderAll(); }")
    open_evolve(pg, prep['id'])
    key = pg.evaluate("() => document.querySelector('#modal [data-act=\"evolvepick\"]').getAttribute('data-k')")
    pg.evaluate("""(key) => { const b = [...document.querySelectorAll('#modal [data-act=\"evolvepick\"]')].find(x => x.getAttribute('data-k') === key); if (b) { b.click(); } }""", key)
    time.sleep(0.7)
    base = read_player(pg, prep['id'])
    gain = pg.evaluate("(k) => DS.roleGainNorm(DS.roleOf(k).gain)", key)

    # ⑴ statSheet 재계산 (v56 버그 재현 지점)
    rc = pg.evaluate("""(pid) => {
      const p = DS.game.state().squad.find(q => q.id === pid);
      const a0 = p.stats.atk, d0 = p.stats.def;
      p.stats = DS.statSheet(p);          // 재계산 — 예전에는 여기서 상승치가 사라졌다
      p._sub = null; p._subKey = null;
      return { atk: p.stats.atk, def: p.stats.def, a0: a0, d0: d0, roleBonus: p.roleBonus };
    }""", prep['id'])
    ok('persist · statSheet 재계산 후에도 공격/수비 상승치 유지', rc['atk'] == rc['a0'] and rc['def'] == rc['d0'], rc)

    # ⑵ 레벨업(레벨 리워드) · 소수 성장
    lv = pg.evaluate("""(pid) => {
      const p = DS.game.state().squad.find(q => q.id === pid);
      const atk0 = p.stats.atk;
      DS.levelBonusApply(p, (p.level || 0) + 1);
      p.level = (p.level || 0) + 1;
      DS.growSoft(p, 't', 0.62);
      p.stats = DS.statSheet(p); p._sub = null; p._subKey = null;
      return { atk: p.stats.atk, atk0: atk0, roleBonus: p.roleBonus, lvl: p.level, dev: p.dev };
    }""", prep['id'])
    ok('persist · 레벨업·특훈 성장 후에도 상승치 유지(공격 ≥ 진화 직후)', lv['atk'] >= base['stats']['atk'] and lv['roleBonus'] == gain, lv)

    # ⑶ 저장 → 새로고침(재로드)
    pg.evaluate("() => DS.game.save()")
    goto(pg)
    time.sleep(0.6)
    rl = read_player(pg, prep['id'])
    ok('persist · 새로고침(로드) 후에도 roleBonus 유지', rl and rl['roleBonus'] == gain and rl['role'] == key, rl and rl['roleBonus'])
    ok('persist · 새로고침 후 stats 에 상승치 포함', rl and rl['stats']['atk'] >= base['stats']['atk'], rl and rl['stats'])

    # ⑷ 시즌 전환
    pg.evaluate("""(pid) => {
      const G = DS.game, S = G.state();
      let guard = 0; while (!S.seasonOver && guard++ < 60) { G.simRound ? G.simRound() : null; }
      G.newSeason();
    }""", prep['id'])
    time.sleep(0.8)
    ns = pg.evaluate("""(pid) => {
      const p = DS.game.state().squad.find(q => q.id === pid);
      if (!p) { return null; }
      const st = DS.statSheet(p);
      return { role: p.role, roleBonus: p.roleBonus, atk: st.atk, season: DS.game.state().season };
    }""", prep['id'])
    ok('persist · 시즌 전환(새 시즌) 후에도 상승치 유지', ns and ns['roleBonus'] == gain and ns['atk'] >= base['stats']['atk'], ns)
    shot(pg, f'{TAG}-persist-season')


# ─────────────────  ⑤ 반복 진화 펌핑 없음  ─────────────────
def run_pump(pg):
    fresh(pg)
    prep = pg.evaluate(PREP, {'idx': 9, 'level': 4, 'money': 100000})
    pg.evaluate("() => { const S = DS.game.state(); const q = S.squad[9]; q.role = null; q.roleBonus = null; q.stats = DS.statSheet(q); DS.game.save(); DS.game.renderAll(); }")
    roles = prep['roles']
    if len(roles) < 2:
        # 다른 포지션 선수로
        prep = pg.evaluate(PREP, {'idx': 6, 'level': 4, 'money': 100000})
        roles = prep['roles']
    keys = roles[:2]
    hist = []
    for k in [keys[0], keys[1], keys[0]]:
        open_evolve(pg, prep['id'])
        pg.evaluate("""(key) => { const b = [...document.querySelectorAll('#modal [data-act=\"evolvepick\"]')].find(x => x.getAttribute('data-k') === key); if (b) { b.click(); } }""", k)
        time.sleep(0.6)
        hist.append(read_player(pg, prep['id']))
    gain0 = pg.evaluate("(k) => DS.roleGainNorm(DS.roleOf(k).gain)", keys[0])
    gain1 = pg.evaluate("(k) => DS.roleGainNorm(DS.roleOf(k).gain)", keys[1])
    ok('pump · 2번째 진화는 이전 롤 상승치를 합치지 않음(B 상승치로 교체)', hist[1]['roleBonus'] == gain1, {'B': hist[1]['roleBonus'], 'want': gain1})
    ok('pump · A→B→A 로 돌아오면 A 상승치 그대로(합 아님)', hist[2]['roleBonus'] == gain0, {'A': hist[2]['roleBonus'], 'want': gain0})
    ok('pump · 왕복 후 공격 수치도 A 단일 진화와 동일', hist[2]['stats']['atk'] == hist[0]['stats']['atk'],
       {'first': hist[0]['stats'], 'back': hist[2]['stats']})
    ok('pump · 진화를 반복해도 OVR 상승 없음(기본기 불변)', hist[0]['ovr'] == hist[2]['ovr'] == hist[1]['ovr'],
       [h['ovr'] for h in hist])
    ok('pump · 진화 3회에 금화 2,700만 차감', 100000 - hist[2]['money'] == 2700, hist[2]['money'])
    ok('pump · 세부 스탯도 A 단일 진화와 동일(누적 없음)',
       hist[2]['sub'] == hist[0]['sub'], {'first': hist[0]['sub'], 'back': hist[2]['sub']})


# ─────────────────  ⑥ 옛 세이브 보정  ─────────────────
def run_oldsave(pg):
    fresh(pg)
    r = pg.evaluate("""() => {
      const S = DS.game.state();
      const p = S.squad[9];
      p.role = 'target'; p.roleBonus = null;
      const base = DS.statSheet(p);
      DS.game.save();
      return { id: p.id, atk: base.atk, fin: DS.subStats(p).fin, phy: DS.subStats(p).phy, role: p.role };
    }""")
    goto(pg)
    time.sleep(0.6)
    a = pg.evaluate("""(pid) => {
      const p = DS.game.state().squad.find(q => q.id === pid);
      const g = DS.roleGainNorm(DS.roleOf(p.role).gain);
      return { roleBonus: p.roleBonus, atk: (p.stats || {}).atk, fin: DS.subStats(p).fin, phy: DS.subStats(p).phy, gain: g };
    }""", r['id'])
    ok('oldsave · 롤만 있고 상승치가 없는 세이브 → 로드 시 roleBonus 채움', a['roleBonus'] == a['gain'], a['roleBonus'])
    ok('oldsave · 옛 세이브 공격 수치에 gain.atk 반영', a['atk'] == r['atk'] + a['gain']['atk'], {'before': r['atk'], 'after': a['atk'], 'gain': a['gain']['atk']})
    ok('oldsave · 세부 스탯에도 반영(타겟맨 몸싸움 +10)', a['phy'] == r['phy'] + a['gain']['phy'], {'before': r['phy'], 'after': a['phy'], 'gain': a['gain']['phy']})
    # 두 번 로드해도 중복 가산 없음
    pg.evaluate("() => DS.game.save()")
    goto(pg)
    time.sleep(0.6)
    b = pg.evaluate("""(pid) => { const p = DS.game.state().squad.find(q => q.id === pid);
        return { roleBonus: p.roleBonus, atk: (p.stats || {}).atk }; }""", r['id'])
    ok('oldsave · 재로드해도 중복 가산 없음(같은 값)', b['atk'] == a['atk'] and b['roleBonus'] == a['roleBonus'], {'a': a['atk'], 'b': b['atk']})


# ─────────────────  ⑦ 화면 회귀  ─────────────────
def run_layout(pg):
    fresh(pg)
    ov = no_overflow(pg)
    ok('layout · 홈 가로 넘침 0', not ov['over'], ov)
    shot(pg, f'{TAG}-home')
    pg.evaluate("() => DS.game.setTab('squad')")
    time.sleep(0.5)
    sq = pg.evaluate("() => ({ over: document.documentElement.scrollWidth > window.innerWidth + 1, tok: document.querySelectorAll('#screen-squad .tok, #screen-squad .pcard').length })")
    ok('layout · 스쿼드 가로 넘침 0 · 선수 토큰 표시', not sq['over'] and sq['tok'] > 0, sq)
    shot(pg, f'{TAG}-squad')
    # 클럽 롤 목록 — 설명이 길어져도 레이아웃이 깨지지 않는지
    pg.evaluate("() => { DS.game.setTab('club'); }")
    time.sleep(0.7)
    cl = pg.evaluate("""() => {
      const rows = [...document.querySelectorAll('#screen-club .role-row')];
      return { rows: rows.length, h: rows.length ? Math.round(rows[0].getBoundingClientRect().height) : 0,
               over: document.documentElement.scrollWidth > window.innerWidth + 1,
               desc: rows.length ? ((rows[0].querySelector('.ds') || {}).textContent || '') : '' };
    }""")
    ok('layout · 클럽 롤 목록 렌더 · 가로 넘침 0', cl['rows'] > 0 and not cl['over'], {'rows': cl['rows'], 'over': cl['over']})
    ok('layout · 롤 목록 행 높이 80px 이하(설명이 길어져도 카드가 터지지 않음)', cl['h'] <= 80, cl['h'])
    # 롤 진화 목록 모달(선발 11명) — 역할 이름·수준만 보이는 목록
    pg.evaluate("() => { DS.game.act('evolvelist'); }")
    time.sleep(0.5)
    el = pg.evaluate("""() => { const m = document.getElementById('modal');
        return { on: m.className.indexOf('on') >= 0, rows: m.querySelectorAll('.role-row').length,
                 over: m.scrollWidth > m.clientWidth + 1 }; }""")
    ok('layout · 롤 진화 목록 모달(선발 11명) · 넘침 0', el['on'] and el['rows'] == 11 and el['over'] is False, el)
    shot(pg, f'{TAG}-evolve-list')
    pg.evaluate("() => DS.game.closeModal()")
    shot(pg, f'{TAG}-club-roles')
    # 플레이어 상세 — 롤 상승치 칩
    pg.evaluate("""() => { const S = DS.game.state(); const p = S.squad.find(q => q.role); if (p) { DS.game.playerModal(p); } }""")
    time.sleep(0.5)
    pd = pg.evaluate("""() => {
      const m = document.getElementById('modal');
      const chips = [...m.querySelectorAll('.evo-chip')].map(c => c.textContent.trim());
      return { on: m.className.indexOf('on') >= 0, chips: chips, over: m.scrollWidth > m.clientWidth + 1 };
    }""")
    ok('layout · 선수 상세창 ROLE 칸에 롤 상승치 칩 표시', pd['on'] and len(pd['chips']) >= 2, pd['chips'])
    ok('layout · 상세창 가로 넘침 0', pd['over'] is False, pd['over'])
    shot(pg, f'{TAG}-player-role')
    pg.evaluate("() => DS.game.closeModal()")
    # 390×844 세로 — 회전 안내
    pg.set_viewport_size({'width': 390, 'height': 844})
    time.sleep(0.6)
    rt = pg.evaluate("() => ({ rot: document.body.classList.contains('rot'), over: document.documentElement.scrollWidth > window.innerWidth + 1 })")
    ok('layout · 390×844 세로에서 회전 안내 표시', rt['rot'], rt)
    shot(pg, f'{TAG}-rotate')
    pg.set_viewport_size({'width': 844, 'height': 390})
    time.sleep(0.5)
    # 경기 90분 완주 — 킥오프로 피치를 만든 뒤 qaSim 으로 끝까지 돌린다
    pg.evaluate("() => DS.game.setTab('home')")
    time.sleep(0.3)
    pg.evaluate("() => { const b = document.querySelector('#screen-home [data-act=\"kickoff\"]'); if (b) { b.click(); } }")
    time.sleep(2.0)
    st0 = pg.evaluate("() => ({ running: !!DS.Match.running, phase: DS.Match.phase })")
    ok('layout · 킥오프 → 경기 시작', st0['running'] or st0['phase'] in ('play', 'kickoff'), st0)
    shot(pg, f'{TAG}-match')
    sim = pg.evaluate("""() => {
      const r = DS.Match.qaSim();
      const out = r ? { home: r.home, away: r.away, shots: r.shots, xg: r.xg, phase: DS.Match.phase } : { err: 'qaSim null' };
      if (DS.Match.running) { DS.Match.stop(); }
      return out;
    }""")
    sh = sim.get('shots') or {}
    ok('layout · 경기 90분 완주(qaSim) · 종료·슈팅 생성', sim.get('phase') == 'ended'
       and (sh.get('home', 0) + sh.get('away', 0)) >= 3, sim)
    ok('layout · 콘솔 에러 0', not ERRS, ERRS[:3])


# ─────────────────  ⑨ 밸런스 (실제 세비지 경로 12경기)  ─────────────────
BAL_JS = """(args) => {
  const G = DS.game, M = DS.Match, S = G.state();
  if (args.strip) {
    const lu = S.lineup.map(id => S.squad.find(p => p.id === id)).filter(Boolean);
    lu.forEach(p => { p.roleBonus = null; p.stats = DS.statSheet(p); p._sub = null; p._subKey = null; });
  }
  let h = 0, a = 0, sh = { home: 0, away: 0 }, xg = { home: 0, away: 0 }, n = 0, zero = 0;
  for (let i = 0; i < args.n; i++) {
    const q = G.qaCfg('league');
    if (!q) { break; }
    if (args.strip) { q.cfg.awayPlayers.forEach(p => { p.roleBonus = null; p.stats = DS.statSheet(p); }); }
    if (M.running) { M.stop(); }
    M.start(q.cfg);
    const r = M.qaSim();
    if (!r) { break; }
    h += r.home; a += r.away;
    if (!r.home && !r.away) { zero++; }
    sh.home += (r.shots || {}).home || 0; sh.away += (r.shots || {}).away || 0;
    xg.home += (r.xg || {}).home || 0; xg.away += (r.xg || {}).away || 0;
    n++;
    if (M.running) { M.stop(); }
  }
  const d = (v) => Math.round(v / Math.max(1, n) * 100) / 100;
  return { n: n, gf: d(h), ga: d(a), total: d(h + a), zero: zero,
           shots: { home: d(sh.home), away: d(sh.away) }, xg: { home: d(xg.home), away: d(xg.away) },
           power: G.teamPower() };
}"""


def run_balance(pg):
    fresh(pg)
    pg.evaluate("() => { const b = document.querySelector('#screen-home [data-act=\"kickoff\"]'); if (b) { b.click(); } }")
    time.sleep(1.6)
    pg.evaluate("() => { if (DS.Match.running) { DS.Match.stop(); } }")
    time.sleep(0.4)
    on = pg.evaluate(BAL_JS, {'n': 12, 'strip': False})
    # 두 번째 블록은 새 세이브로 — 12경기 체력 소모가 비교를 오염시키지 않게
    fresh(pg)
    pg.evaluate("() => { const b = document.querySelector('#screen-home [data-act=\"kickoff\"]'); if (b) { b.click(); } }")
    time.sleep(1.6)
    pg.evaluate("() => { if (DS.Match.running) { DS.Match.stop(); } }")
    time.sleep(0.4)
    off = pg.evaluate(BAL_JS, {'n': 12, 'strip': True})
    print('   roleBonus ON  — ' + json.dumps(on, ensure_ascii=False))
    print('   roleBonus OFF — ' + json.dumps(off, ensure_ascii=False))
    ok('balance · 12경기 모두 완주', on['n'] == 12 and off['n'] == 12, {'on': on['n'], 'off': off['n']})
    ok('balance · 경기당 합계 골 1.4~3.2 (v43~v56 대역 유지)', 1.4 <= on['total'] <= 3.2, on['total'])
    ok('balance · 슈팅 경기당 8개 이상', (on['shots']['home'] + on['shots']['away']) >= 8, on['shots'])
    ok('balance · 롤 상승치 ON/OFF 로 득점이 크게 변하지 않음(차이 0.8골 미만)', abs(on['total'] - off['total']) < 0.8,
       {'on': on['total'], 'off': off['total']})
    ok('balance · 0:0 경기 3/12 이하', on['zero'] <= 3, on['zero'])


# ─────────────────  ⑩ 라이브  ─────────────────
def run_live(pg):
    for rel in PAGES:
        try:
            a, b = md5_local(rel), md5_live(BASE, rel)
            ok('live · md5 ' + rel, a == b, a[:8] + ' / ' + b[:8])
        except Exception as e:
            ok('live · md5 ' + rel, False, str(e)[:80])
    goto(pg)
    ok('live · URL v=57&b=59', 'v=57&b=59' in pg.url, pg.url)
    pg.evaluate('localStorage.clear()')
    goto(pg)
    pg.evaluate("() => { const S = DS.game.state(); S.tut = { done: true, step: 0, runs: 1 }; DS.game.save(); DS.game.renderAll(); }")
    t = pg.evaluate("() => ({ title: document.title, roles: DS.ROLES.length, jargon: DS.ROLES.filter(r => /하프스페이스|수적 우위|빌드업|레이오프/.test((r.desc||'') + (r.run||''))).length })")
    ok('live · v57 타이틀', 'v57' in t['title'], t['title'])
    ok('live · 롤 11종 · 어려운 용어 0', t['roles'] == 11 and t['jargon'] == 0, t)
    prep = pg.evaluate(PREP, {'idx': 9, 'level': 4, 'money': 100000})
    pg.evaluate("() => { const S = DS.game.state(); const q = S.squad[9]; q.role = null; q.roleBonus = null; q.stats = DS.statSheet(q); DS.game.save(); DS.game.renderAll(); }")
    open_evolve(pg, prep['id'])
    lv = pg.evaluate("""() => { const m = document.getElementById('modal');
        const rows = [...m.querySelectorAll('.evo-row')];
        return { on: m.className.indexOf('on') >= 0, rows: rows.length,
                 chips: rows.length ? [...rows[0].querySelectorAll('.evo-chip')].map(c => c.textContent.trim()) : [],
                 cost: rows.length ? ((rows[0].querySelector('.evo-cost') || {}).textContent || '') : '',
                 over: m.scrollWidth > m.clientWidth + 1 }; }""")
    ok('live · 진화 모달 — 상승치 칩·비용·넘침 0', lv['on'] and lv['rows'] >= 2 and len(lv['chips']) >= 2 and '900' in lv['cost'] and lv['over'] is False, lv)
    shot(pg, f'{TAG}-live-modal')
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
                if MODE in ('all', 'roles'):
                    run_roles(pg)
                if MODE in ('all', 'modal'):
                    run_modal(pg)
                if MODE in ('all', 'evolve'):
                    run_evolve(pg)
                if MODE in ('all', 'persist'):
                    run_persist(pg)
                if MODE in ('all', 'pump'):
                    run_pump(pg)
                if MODE in ('all', 'oldsave'):
                    run_oldsave(pg)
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
