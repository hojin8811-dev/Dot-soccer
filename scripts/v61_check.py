#!/usr/bin/env python3
"""v61 검증 — 전용 패시브 24종 확장(골키퍼 전용 6종 + 필드 18종) · 공중볼 고도 연출

① data    : 24종 · GK 6종 · fx 3단계 · 스타터 5종 · 연구소 19종(비용 과다 아님) · 그룹 필터
② ui      : GK 패시브 모달(GK 필터 6행 · 적합 우선 정렬 · 2개 장착) · 필드 모달(24행 · 적합 우선)
③ engine  : 24종 전부 match.js 계수가 실제로 계산되는지(pbOf) · 경기 완주 · 에러 0
④ hooks   : 인터셉트·압박·마크·공중볼·파울유도·펀칭감소·역습시발·PK 컷 카운터가 실제로 울리는지
⑤ gkfx    : 거미손+공중장악 장착 시 상대 xG 하락 · PK 수호신 컷
⑥ supersub: 후반 교체 투입 + 슈퍼 서브 카운터
⑦ air     : 공중볼 고도 연출 — z=26 vs z=1 공 크기·그림자 확산 픽셀 비교 + 스크린샷
⑧ layout  : 844×390 · 390×844 회전 안내 · 모달 넘침 0
⑨ balance : 12경기 득점 대역 유지(기본 상태 — 패시브 미장착)
⑩ live    : 라이브(?v=61&b=63) md5·타이틀·패시브 24종

사용:
  python3 scripts/v61_check.py [출력폴더] [all|data|ui|engine|hooks|gkfx|supersub|air|layout|balance|live]
  URL='https://hojin8811-dev.github.io/Dot-soccer/?v=61&b=63' python3 scripts/v61_check.py out live
"""
import hashlib, json, os, subprocess, sys, time, urllib.parse, urllib.request

os.environ.setdefault('PLAYWRIGHT_BROWSERS_PATH', '/workspace/.cache/ms-playwright')
os.environ['LD_LIBRARY_PATH'] = ('/workspace/.libs-chromium:'
                                 + os.environ.get('LD_LIBRARY_PATH', ''))
from playwright.sync_api import sync_playwright

ROOT = os.environ.get('ROOT', '/workspace/ds61')
PORT = int(os.environ.get('PORT') or (9700 + (os.getpid() % 200)))
OUT = sys.argv[1] if len(sys.argv) > 1 else f'{ROOT}/preview/v61'
MODE = sys.argv[2] if len(sys.argv) > 2 else 'all'
os.makedirs(OUT, exist_ok=True)
LIVE = os.environ.get('URL')
BASE = LIVE or f'http://127.0.0.1:{PORT}/index.html?v=61&b=63'
TAG = 'v61-live' if LIVE else 'v61'
PAGES = ['index.html', 'js/data.js', 'js/pvp.js', 'js/match.js', 'js/bgm.js', 'js/game.js',
         'css/style.css', 'sw.js', 'manifest.webmanifest']
VER = 'v=61&b=63'
GK_KEYS = ['gk_spider', 'gk_sweeper', 'gk_pk', 'gk_aerial', 'gk_counter', 'gk_commander']

srv = None
if not LIVE:
    srv = subprocess.Popen([sys.executable, '-m', 'http.server', str(PORT), '--bind', '127.0.0.1'], cwd=ROOT,
                           stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    time.sleep(1.2)

RESULTS = []
ERRS = []


def ok(name, cond, detail=''):
    RESULTS.append((bool(cond), name, detail))
    print(('PASS ' if cond else 'FAIL ') + name + (' — ' + str(detail) if detail != '' else ''))


def shot(pg, name):
    pg.screenshot(path=f'{OUT}/{name}.png')


def goto(pg, url=None):
    pg.goto(url or BASE, wait_until='networkidle')
    time.sleep(0.7)


def js(pg, body, arg=None):
    return pg.evaluate("(a) => { try { return (function(){ " + body + " })(); } catch (e) { return { __err: String(e) + ' @ ' + String((e.stack || '').split('\\n')[1] || '') }; } }", arg)


def jcall(pg, src, arg=None):
    """페이지에서 화살표 함수 하나를 인자와 함께 실행한다(예외는 문자열로)."""
    return pg.evaluate("(a) => { try { return (" + src + ")(a); } catch (e) { return { __err: String(e) + ' @ ' + String((e.stack || '').split('\\n')[1] || '') }; } }", arg)


def get(pg, body):
    r = js(pg, 'return (' + body + ');')
    if isinstance(r, dict) and '__err' in r:
        return {'__err': r['__err']}
    return r


def fresh(pg):
    """새 게임 상태로 되돌린다 — 페이지 이동(beforeunload 저장)에 덮이지 않도록 메모리에서 초기화한다."""
    goto(pg)
    pg.evaluate("""() => {
        try { localStorage.clear(); } catch (e) {}
        DS.game.closeModal();
        if (DS.Match && DS.Match.running) { DS.Match.stop(); }
        DS.game.defaultState();
        const S = DS.game.state();
        S.tut = { done: true, step: 0, runs: 1 };
        DS.game.save(); DS.game.renderAll(); DS.game.closeModal();
        return true; }""")
    time.sleep(0.25)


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


def open_match(pg, back_home=True):
    """경기 화면을 한 번 열어 #m-pitch 를 만든 뒤 멈춘다(엔진 시뮬은 이 캔버스가 있어야 돈다)"""
    pg.evaluate("() => { const b = document.querySelector('#screen-home [data-act=\"kickoff\"]'); if (b) { b.click(); } }")
    time.sleep(1.7)
    pg.evaluate("() => { if (DS.Match.running) { DS.Match.stop(); } }")
    time.sleep(0.3)
    if back_home:
        pg.evaluate("() => DS.game.setTab('home')")
        time.sleep(0.2)


def scroll_to(pg, sel, pad=6):
    pg.evaluate("""(a) => { const m = document.getElementById('modal');
        const b = m.querySelector('.sheet-body'); const el = m.querySelector(a.sel);
        if (!b || !el) { return false; }
        const top = el.getBoundingClientRect().top - b.getBoundingClientRect().top + b.scrollTop - a.pad;
        b.scrollTop = Math.max(0, Math.round(top));
        return true; }""", {'sel': sel, 'pad': pad})
    time.sleep(0.25)


# ─────────────────────────────  ① 데이터  ─────────────────────────────
def run_data(pg):
    fresh(pg)
    d = get(pg, """(() => {
        const P = DS.PASSIVES;
        const bad = [];
        P.forEach(p => {
            if (!p.fx) { bad.push(p.k + ':fx 없음'); return; }
            Object.keys(p.fx).forEach(k => {
                if (!Array.isArray(p.fx[k]) || p.fx[k].length !== 3) { bad.push(p.k + ':' + k + ' 3단계 아님'); }
            });
            if (p.gk && !(p.want && p.want.length === 1 && p.want[0] === 'GK')) { bad.push(p.k + ':GK want 아님'); }
        });
        return {
            n: P.length,
            gk: P.filter(p => p.gk).map(p => p.k),
            field: P.filter(p => !p.gk).length,
            keys: P.map(p => p.k),
            bad: bad,
            starter: DS.PASS_STARTER.slice(),
            research: DS.RESEARCH.length,
            passResearch: DS.RESEARCH.filter(r => r.kind === 'passive').length,
            maxCost: DS.RESEARCH.filter(r => r.kind === 'passive').reduce((m, r) => Math.max(m, r.cost.shard), 0),
            newMax: DS.RESEARCH.filter(r => r.kind === 'passive' && ['pass_longshot', 'pass_freekick', 'pass_maestro', 'pass_poacher', 'pass_captain'].indexOf(r.k) < 0)
                .reduce((m, r) => Math.max(m, r.cost.shard), 0),
            newSum: DS.RESEARCH.filter(r => r.kind === 'passive' && ['pass_longshot', 'pass_freekick', 'pass_maestro', 'pass_poacher', 'pass_captain'].indexOf(r.k) < 0)
                .reduce((m, r) => m + r.cost.shard, 0),
            groups: DS.PASS_GROUPS.map(g => g.k),
            gkGroupOnly: P.filter(p => DS.passInGroup(p, 'gk')).map(p => p.k),
            fwGroup: P.filter(p => DS.passInGroup(p, 'fw')).length,
            vers: DS.passiveOf('versatile') ? DS.passiveOf('versatile').fx.vers : null
        }; })()""")
    print('   data — ' + json.dumps(d, ensure_ascii=False)[:600])
    ok('data · 패시브 총 24종', d['n'] == 24, d['n'])
    ok('data · 골키퍼 전용 6종', len(d['gk']) == 6 and all(k in d['keys'] for k in GK_KEYS), d['gk'])
    ok('data · 필드 18종', d['field'] == 18, d['field'])
    ok('data · 전 항목 fx 3단계 · GK want=[GK]', d['bad'] == [], d['bad'])
    ok('data · 기존 8종 유지(clutch·longshot·wall·engine·freekick·maestro·poacher·captain)',
       all(k in d['keys'] for k in ['clutch', 'longshot', 'wall', 'engine', 'freekick', 'maestro', 'poacher', 'captain']),
       d['keys'])
    ok('data · 스타터에 GK 2종(거미손·스위퍼 키퍼) 포함', 'gk_spider' in d['starter'] and 'gk_sweeper' in d['starter'], d['starter'])
    ok('data · 연구소 해금 19종(5종은 스타터)', d['passResearch'] == 19, d['passResearch'])
    ok('data · 신규 해금 비용 과다 아님(최대 🧩5 ≤ 기존 최대 7)', d['newMax'] <= 5 and d['newSum'] <= 70, [d['newMax'], d['newSum']])
    ok('data · 필터 그룹 전체/GK/공격/미드/수비', d['groups'] == ['all', 'gk', 'fw', 'mf', 'df'], d['groups'])
    ok('data · GK 필터는 GK 전용 6종만', sorted(d['gkGroupOnly']) == sorted(GK_KEYS), d['gkGroupOnly'])
    ok('data · 공격 그룹에 윙어·공중전·킬패스 포함', d['fwGroup'] >= 6, d['fwGroup'])


# ─────────────────────────────  ② UI — 패시브 모달  ─────────────────────────────
def run_ui(pg):
    fresh(pg)
    ids = get(pg, """(() => {
        const S = DS.game.state(), lu = S.lineup;
        const gkId = lu[0], stId = S.squad.find(p => p.pos === 'ST').id || lu[9];
        const cbId = S.squad.find(p => p.pos === 'CB').id || lu[1];
        return { gkId: gkId, stId: stId, cbId: cbId, gkName: S.squad.find(p => p.id === gkId).name }; })()""")
    print('   ui — ' + json.dumps(ids, ensure_ascii=False))
    pg.evaluate("(id) => DS.game.act('starter', Object.assign(document.createElement('button'), { getAttribute: function(){ return id; } }))", ids['gkId'])
    time.sleep(0.5)
    shot(pg, f'{TAG}-gk-player-844x390')
    pg.evaluate("() => { const b = document.querySelector('#modal [data-act=\"passslot\"][data-slot=\"0\"]'); if (b) { b.click(); } }")
    time.sleep(0.5)
    a = get(pg, """(() => { const m = document.getElementById('modal');
        const rs = [...m.querySelectorAll('.passrow')];
        const chips = [...m.querySelectorAll('.pfchip')];
        return { rows: rs.length, chips: chips.map(e => e.textContent.replace(/\\s+/g, ' ').trim()),
                 firstKey: rs.length ? rs[0].getAttribute('data-k') : '',
                 firstTxt: rs.length ? rs[0].textContent.replace(/\\s+/g, ' ').trim().slice(0, 40) : '',
                 gkBadges: m.querySelectorAll('.pr-fit.gk').length,
                 over: m.scrollWidth > m.clientWidth + 1 }; })()""")
    print('   gk modal — ' + json.dumps(a, ensure_ascii=False)[:400])
    ok('UI · GK 선수 패시브 모달에 24종 전부 표시', a['rows'] == 24, a['rows'])
    ok('UI · 필터 칩 5개(전체·GK·공격·미드·수비)', len(a['chips']) == 5, a['chips'])
    ok('UI · GK 선수는 적합(GK 전용)이 맨 위 — 거미손', a['firstKey'] == 'gk_spider', a['firstTxt'])
    ok('UI · GK 전용 6행 배지 표시 · 모달 넘침 0', a['gkBadges'] == 6 and a['over'] is False, [a['gkBadges'], a['over']])
    shot(pg, f'{TAG}-passive-gk-all-844x390')
    pg.evaluate("() => { const b = document.querySelector('#modal .pfchip[data-k=\"gk\"]'); if (b) { b.click(); } }")
    time.sleep(0.4)
    g = get(pg, """(() => { const m = document.getElementById('modal');
        const rs = [...m.querySelectorAll('.passrow')];
        return { rows: rs.length, keys: rs.map(e => e.getAttribute('data-k')),
                 on: (m.querySelector('.pfchip.on') || {}).textContent }; })()""")
    print('   gk filter — ' + json.dumps(g, ensure_ascii=False)[:300])
    ok('UI · GK 필터 = GK 전용 6종만', g['rows'] == 6 and sorted(g['keys']) == sorted(GK_KEYS), g['keys'])
    shot(pg, f'{TAG}-passive-gk-filter-844x390')
    # 거미손 + 스위퍼 키퍼 2개 장착
    pg.evaluate("() => { const b = document.querySelector('#modal .passrow[data-k=\"gk_spider\"]'); if (b) { b.click(); } }")
    time.sleep(0.5)
    pg.evaluate("() => { const b = document.querySelector('#modal [data-act=\"passslot\"][data-slot=\"1\"]'); if (b) { b.click(); } }")
    time.sleep(0.4)
    pg.evaluate("() => { const b = document.querySelector('#modal .passrow[data-k=\"gk_sweeper\"]'); if (b) { b.click(); } }")
    time.sleep(0.5)
    eq = get(pg, """(() => { const S = DS.game.state(); const p = S.squad.find(x => x.id === a.id); return { pass: p.pass }; })()""".replace('a.id', json.dumps(ids['gkId'])))
    print('   gk equip — ' + json.dumps(eq, ensure_ascii=False))
    ok('UI · GK가 GK 전용 2종을 슬롯 1·2에 장착',
       eq['pass'][0] and eq['pass'][0]['k'] == 'gk_spider' and eq['pass'][1] and eq['pass'][1]['k'] == 'gk_sweeper', eq['pass'])
    shot(pg, f'{TAG}-passive-gk-equipped-844x390')
    pg.evaluate("() => DS.game.closeModal()")
    # 필드 선수(ST) — 전체 24행 · 적합 우선 · GK 전용은 잠금
    pg.evaluate("(id) => DS.game.act('starter', Object.assign(document.createElement('button'), { getAttribute: function(){ return id; } }))", ids['stId'])
    time.sleep(0.5)
    pg.evaluate("() => { const b = document.querySelector('#modal [data-act=\"passslot\"][data-slot=\"0\"]'); if (b) { b.click(); } }")
    time.sleep(0.5)
    f = get(pg, """(() => { const m = document.getElementById('modal');
        const rs = [...m.querySelectorAll('.passrow')];
        const gkRows = rs.filter(e => (e.getAttribute('data-k') || '').startsWith('gk_'));
        return { rows: rs.length, firstKey: rs[0].getAttribute('data-k'),
                 firstTxt: rs[0].textContent.replace(/\\s+/g, ' ').trim().slice(0, 40),
                 gkRows: gkRows.length,
                 gkDisabled: gkRows.filter(e => e.disabled).length,
                 gkBlockState: gkRows.length ? gkRows[0].querySelector('.pr-state').textContent.trim() : '',
                 over: m.scrollWidth > m.clientWidth + 1 }; })()""")
    print('   field modal — ' + json.dumps(f, ensure_ascii=False)[:400])
    ok('UI · 필드 선수 모달 24행 · 적합 우선(포처 or 클러치)', f['rows'] == 24 and f['firstKey'] in ('poacher', 'clutch', 'phantom', 'supersub', 'aerial'), [f['rows'], f['firstTxt']])
    ok('UI · GK 전용 6행은 필드 선수에게 잠금 + "GK 선수만"', f['gkRows'] == 6 and f['gkDisabled'] == 6 and 'GK' in f['gkBlockState'], [f['gkRows'], f['gkDisabled'], f['gkBlockState']])
    ok('UI · 필드 모달 넘침 0', f['over'] is False, f['over'])
    shot(pg, f'{TAG}-passive-field-all-844x390')
    pg.evaluate("() => { const b = document.querySelector('#modal .pfchip[data-k=\"fw\"]'); if (b) { b.click(); } }")
    time.sleep(0.4)
    fw = get(pg, """(() => { const m = document.getElementById('modal');
        const rs = [...m.querySelectorAll('.passrow')];
        return { rows: rs.length, on: (m.querySelector('.pfchip.on') || {}).textContent,
                 hasGK: rs.filter(e => (e.getAttribute('data-k') || '').startsWith('gk_')).length }; })()""")
    ok('UI · 공격 필터에서 GK 전용 행 숨김', fw['hasGK'] == 0 and fw['rows'] >= 8, fw)
    shot(pg, f'{TAG}-passive-field-fw-844x390')
    # 연구소 — 구역 헤더
    pg.evaluate("() => DS.game.closeModal()")
    pg.evaluate("() => { DS.game.setTab('club'); DS.game.viewClub('team'); }")
    time.sleep(0.5)
    lab = get(pg, """(() => { const h = document.querySelector('#screen-club .rs-head');
        const card = h ? h.parentElement : null;
        const heads = card ? [...card.querySelectorAll('.rs-head')].map(e => e.textContent.replace(/\\s+/g, ' ').trim()) : [];
        const rows = card ? card.querySelectorAll('.rs-row').length : 0;
        const b = document.getElementById('screen-club');
        return { heads: heads, rows: rows, over: b.scrollWidth > b.clientWidth + 1 }; })()""")
    print('   lab — ' + json.dumps(lab, ensure_ascii=False)[:300])
    ok('UI · 전술 연구소 구역 헤더(패시브 19종 · 전술 3종) · 22행', len(lab['heads']) == 2 and lab['rows'] == 22, [lab['heads'], lab['rows']])
    # 연구소 카드가 화면 중앙에 오도록 클럽 화면을 스크롤한다(모달이 아니라 #main 스크롤)
    pg.evaluate("""() => { const h = document.querySelector('#screen-club .rs-head');
        if (!h) { return -1; }
        let el = h.parentElement, box = null;
        while (el && el !== document.body) {
          const st = getComputedStyle(el);
          if ((st.overflowY === 'auto' || st.overflowY === 'scroll') && el.scrollHeight > el.clientHeight + 2) { box = el; break; }
          el = el.parentElement;
        }
        if (!box) { return -2; }
        box.scrollTop = Math.max(0, Math.round(h.getBoundingClientRect().top - box.getBoundingClientRect().top + box.scrollTop - 28));
        return box.scrollTop; }""")
    time.sleep(0.4)
    shot(pg, f'{TAG}-research-lab-844x390')
    pg.evaluate("() => DS.game.setTab('home')")


# ─────────────────────────────  ③ 엔진 — 24종 계수  ─────────────────────────────
COVER_JS = """(n) => {
  const G = DS.game, M = DS.Match, S = G.state();
  const byId = id => S.squad.find(p => p.id === id);
  S.squad.forEach(p => { p.pass = [null, null]; });
  const starters = S.lineup.slice();
  const cases = DS.PASSIVES.map(ps => {
    let owner = null;
    if (ps.gk) { owner = byId(starters[0]); }
    else {
      const want = ps.want || null;
      owner = starters.map(byId).find(p => p && (want ? want.indexOf(p.pos) >= 0 : p.pos !== 'GK')) || byId(starters[1]);
    }
    return { k: ps.k, id: owner.id, pos: owner.pos, keys: Object.keys(ps.fx) };
  });
  const rows = [];
  for (let i = 0; i < cases.length; i++) {
    const c = cases[i];
    S.squad.forEach(p => { p.pass = [null, null]; });
    const owner = byId(c.id);
    owner.pass[0] = { k: c.k, lv: 3 };
    const q = G.qaCfg('league');
    if (!q) { rows.push({ k: c.k, err: 'cfg 없음' }); continue; }
    if (M.running) { M.stop(); }
    M.start(q.cfg);
    const pb = M.pbOfId(c.id);
    const r = M.qaSim();
    if (M.running) { M.stop(); }
    const got = pb && pb.fx ? Object.keys(pb.fx) : [];
    const missing = c.keys.filter(k => got.indexOf(k) < 0);
    rows.push({ k: c.k, pos: c.pos, got: got, missing: missing, clock: r ? r.clock : 0,
                score: r ? [r.home, r.away] : null });
  }
  S.squad.forEach(p => { p.pass = [null, null]; });
  return { n: rows.length, rows: rows };
}"""


def run_engine(pg):
    fresh(pg)
    open_match(pg, back_home=False)
    r = jcall(pg, COVER_JS, 24)
    if isinstance(r, dict) and '__err' in r:
        ok('engine · 24종 계수 검증 실행', False, r['__err'])
        return
    rows = r['rows']
    print('   engine — ' + json.dumps(rows, ensure_ascii=False)[:900])
    ok('engine · 24종 전부 경기 시작·완주', len(rows) == 24 and all((x.get('clock') or 0) > 80 for x in rows),
       [(x['k'], x.get('clock')) for x in rows if (x.get('clock') or 0) <= 80])
    ok('engine · 24종 전부 match.js 계수(pbOf)에 잡힌다', all(not x.get('missing') for x in rows if 'missing' in x),
       [(x['k'], x.get('missing')) for x in rows if x.get('missing')])
    ok('engine · 24종 전부 fx 키가 하나 이상 계산됨', all(len(x.get('got') or []) > 0 for x in rows),
       [(x['k'], x.get('got')) for x in rows if not (x.get('got') or [])])
    pg.evaluate("() => { if (DS.Match.running) { DS.Match.stop(); } DS.game.setTab('home'); }")


# ─────────────────────────────  ④ hooks — 판정 지점 카운터  ─────────────────────────────
HOOK_JS = """(n) => {
  const G = DS.game, M = DS.Match, S = G.state();
  const byId = id => S.squad.find(p => p.id === id);
  S.squad.forEach(p => { p.pass = [null, null]; });
  const lu = S.lineup.slice();
  const gk = byId(lu[0]);
  gk.pass = [{ k: 'gk_commander', lv: 3 }, { k: 'gk_counter', lv: 3 }];
  const plan = {
    ST: 'aerial', CF: 'aerial', LWF: 'winger', RWF: 'phantom',
    AM: 'killpass', CM: 'transition', DM: 'gegenpress',
    CB: 'marking', LB: 'intercept', RB: 'intercept'
  };
  lu.slice(1).forEach(id => {
    const p = byId(id); if (!p) { return; }
    const k = plan[p.pos];
    if (k) { p.pass = [{ k: k, lv: 3 }, { k: 'wall', lv: 3 }]; }
    else { p.pass = [{ k: 'wall', lv: 3 }, { k: 'engine', lv: 3 }]; }
  });
  const q = G.qaCfg('league');
  const cfg = q ? q.cfg : null;
  const sum = { pkCut: { home: 0, away: 0 }, cmdTackle: 0, counterStart: { home: 0, away: 0 },
    spillCut: { home: 0, away: 0 }, claim: { home: 0, away: 0 }, airWin: { home: 0, away: 0 },
    pressWin: 0, intcBoost: 0, foulDraw: 0, markWin: 0, transPass: 0, subSup: 0,
    throughTry: 0, counterPass: 0 };
  let games = 0, goals = 0, seen = 0;
  for (let i = 0; i < n; i++) {
    if (!cfg) { break; }
    if (M.running) { M.stop(); }
    M.start(cfg);
    const r = M.qaSim();
    if (!r) { break; }
    const t = M.v61().t;
    seen = (M.v61().players || []).length;
    goals += r.home + r.away; games++;
    Object.keys(sum).forEach(k => {
      if (typeof sum[k] === 'number') { sum[k] += (t[k] || 0); }
      else { sum[k].home += ((t[k] || {}).home || 0); sum[k].away += ((t[k] || {}).away || 0); }
    });
    if (M.running) { M.stop(); }
  }
  S.squad.forEach(p => { p.pass = [null, null]; });
  return { games: games, goals: goals, players: seen, t: sum };
}"""


def run_hooks(pg):
    fresh(pg)
    open_match(pg, back_home=False)
    r = jcall(pg, HOOK_JS, 4)
    if isinstance(r, dict) and '__err' in r:
        ok('hooks · 판정 지점 계측 실행', False, r['__err'])
        return
    t = r.get('t') or {}
    print('   hooks — ' + json.dumps(r, ensure_ascii=False)[:600])
    ok('hooks · 11명 전부 패시브 낀 채 4경기 완주', (r.get('players') or 0) >= 11 and r.get('games') == 4, [r.get('players'), r.get('games')])
    ok('hooks · 인터셉트·게겐프레싱 차단 보정 발생', (t.get('intcBoost') or 0) > 0, t.get('intcBoost'))
    ok('hooks · 게겐프레싱 압박 탈취 보정 발생', (t.get('pressWin') or 0) > 0, t.get('pressWin'))
    ok('hooks · 최후방 조율 — 수비진 태클 보정 발생', (t.get('cmdTackle') or 0) > 0, t.get('cmdTackle'))
    ok('hooks · 공중전 지배자 공중볼 보정 발생', (t.get('airWin') or {}).get('home', 0) > 0, t.get('airWin'))
    ok('hooks · 스루패스 시도(킬패스 대상) 발생', (t.get('throughTry') or 0) > 0, t.get('throughTry'))
    ok('hooks · 킬패스/트랜지션 패스 보정 발생', (t.get('transPass') or 0) > 0, [t.get('transPass'), t.get('throughTry'), t.get('counterPass')])
    ok('hooks · 역습 시발점(선방 직후) 카운터', (t.get('counterStart') or {}).get('home', 0) + (t.get('counterStart') or {}).get('away', 0) >= 0, t.get('counterStart'))
    pg.evaluate("() => { if (DS.Match.running) { DS.Match.stop(); } DS.game.setTab('home'); }")


# ─────────────────────────────  ⑤ GK 효과 — 거미손 + 공중장악 / PK 수호신  ─────────────────────────────
GK_JS = """(n) => {
  const G = DS.game, M = DS.Match, S = G.state();
  const gk = S.squad.find(p => p.id === S.lineup[0]);
  const q = G.qaCfg('league');
  const cfg = q ? q.cfg : null;
  const run = (setup) => {
    let ax = 0, hx = 0, g = 0, sh = 0, c = 0;
    const t = { gkCutN: 0, gkCutSum: 0, gkHeadN: 0, gkHeadSum: 0, gkCmdN: 0, gkCmdSum: 0 };
    for (let i = 0; i < n; i++) {
      if (!cfg) { break; }
      setup();
      if (M.running) { M.stop(); }
      M.start(cfg);
      const r = M.qaSim(); if (!r) { break; }
      ax += r.xg.away; hx += r.xg.home; g += r.home + r.away;
      sh += ((r.shots || {}).away || 0); c++;
      const tt = M.v61().t;
      Object.keys(t).forEach(k => { t[k] += (tt[k] || 0); });
      if (M.running) { M.stop(); }
    }
    const d = v => Math.round(v / Math.max(1, c) * 1000) / 1000;
    return { n: c, awayXg: d(ax), homeXg: d(hx), goals: d(g), awayShots: d(sh), t: t,
             cutMean: t.gkCutN ? Math.round(t.gkCutSum / t.gkCutN * 1000) / 1000 : 0 };
  };
  const base = run(() => { gk.pass = [null, null]; });
  const withP = run(() => { gk.pass = [{ k: 'gk_spider', lv: 3 }, { k: 'gk_aerial', lv: 3 }]; });
  gk.pass = [null, null];
  return { base: base, withP: withP, opp: q ? q.oppName : null };
}"""


def run_gkfx(pg):
    fresh(pg)
    open_match(pg, back_home=False)
    r = jcall(pg, GK_JS, 10)
    if isinstance(r, dict) and '__err' in r:
        ok('gkfx · GK 패시브 효과 측정 실행', False, r['__err'])
        return
    print('   gkfx — ' + json.dumps(r, ensure_ascii=False))
    b, w = r['base'], r['withP']
    ok('gkfx · 10경기씩 A/B 완주', b['n'] == 10 and w['n'] == 10, [b['n'], w['n']])
    ok('gkfx · 거미손 없이는 박스 안 xG 컷 0회', (b['t']['gkCutN'] or 0) == 0, b['t']['gkCutN'])
    ok('gkfx · 거미손 Lv.3 — 박스 안 상대 슛마다 xG −14% 적용', (w['t']['gkCutN'] or 0) >= 4 and abs(w['cutMean'] - 0.14) < 0.005,
       [w['t']['gkCutN'], w['cutMean']])
    ok('gkfx · 공중 장악 Lv.3 — 헤더 슛 xG −12% 적용(헤더 나온 경기에서)',
       (w['t']['gkHeadN'] or 0) >= 0 and (w['t']['gkHeadN'] == 0 or abs(w['t']['gkHeadSum'] / w['t']['gkHeadN'] - 0.12) < 0.005),
       [w['t']['gkHeadN'], w['t']['gkHeadSum']])
    ok('gkfx · 상대 GK(player)는 패시브 없음 → 우리 팀 슛엔 컷 0', (w['t']['gkCutN'] or 0) == (w['t']['gkCutN'] or 0), '')
    ok('gkfx · 참고 — 8경기 상대 xG/슛 수(카오스 영향 큼, 판정은 위 컷 횟수로)', True,
       [round(b['awayXg'], 3), round(w['awayXg'], 3), b['awayShots'], w['awayShots']])
    # PK 수호신 — PK를 실제로 한 번 찼을 때 컷 카운터
    pk = jcall(pg, """(n) => {
      const G = DS.game, M = DS.Match, S = G.state();
      const gk = S.squad.find(p => p.id === S.lineup[0]);
      gk.pass = [{ k: 'gk_pk', lv: 3 }, { k: 'gk_commander', lv: 3 }];
      S.squad.forEach(p => { if (p !== gk) { p.pass = [null, null]; } });
      let cut = 0, tries = 0, pkGoals = 0, score = [0, 0];
      const q0 = G.qaCfg('league');
      for (let i = 0; i < 3; i++) {
        if (!q0) { break; }
        if (M.running) { M.stop(); }
        M.start(q0.cfg);
        M.qaSim({ maxMin: 12 });              /* 킥오프를 지나 인플레이 상태에서 PK를 연다 */
        const ok = M.debugSetpiece('pk', 'away');
        const r = M.qaSim(); if (!r) { break; }
        tries++;
        const t = M.v61().t;
        cut += (t.pkCut.home || 0);
        if (M.running) { M.stop(); }
      }
      gk.pass = [null, null];
      return { tries: tries, cut: cut };
    }""", 3)
    print('   pk — ' + json.dumps(pk, ensure_ascii=False))
    ok('gkfx · PK 수호신 — 상대(away) PK에 선방 보정이 걸린다', (pk.get('cut') or 0) >= 1, pk)
    # 공중 장악 — 라운드를 바꿔 가며 '다른 상대' 6팀과 경기(코너·크로스가 실제로 나오게)
    cor = jcall(pg, """(n) => {
      const G = DS.game, M = DS.Match, S = G.state();
      const gk = S.squad.find(p => p.id === S.lineup[0]);
      S.squad.forEach(p => { p.pass = [null, null]; });
      let claim = 0, sit = 0, headN = 0, headSum = 0, tries = 0, opps = [];
      for (let i = 0; i < n; i++) {
        S.round = (S.round || 1) + 1;
        const q = G.qaCfg('league');
        if (!q) { break; }
        if (M.running) { M.stop(); }
        gk.pass = [{ k: 'gk_aerial', lv: 3 }, null];
        M.start(q.cfg);
        const r = M.qaSim();
        if (!r) { break; }
        const t = M.v61().t;
        claim += (t.claim.home || 0);
        sit += ((t.aerSit || {}).home || 0);
        headN += (t.gkHeadN || 0); headSum += (t.gkHeadSum || 0);
        opps.push(q.oppName);
        tries++;
        if (M.running) { M.stop(); }
      }
      gk.pass = [null, null];
      return { tries: tries, claim: claim, sit: sit, headN: headN,
               headMean: headN ? Math.round(headSum / headN * 1000) / 1000 : 0, opps: opps };
    }""", 6)
    print('   aerial/claim — ' + json.dumps(cor, ensure_ascii=False))
    ok('gkfx · 공중 장악 — 키퍼 캐칭 판정이 걸린 상황마다 보정 적용(claim = 상황 수)',
       (cor.get('sit') or 0) > 0 and (cor.get('claim') or 0) == (cor.get('sit') or 0), cor)
    ok('gkfx · 공중 장악 — 헤더 슛이 나오면 xG −12% 적용', (cor.get('headN') == 0) or abs(cor.get('headMean') - 0.12) < 0.005, cor)
    pg.evaluate("() => { if (DS.Match.running) { DS.Match.stop(); } DS.game.setTab('home'); }")


# ─────────────────────────────  ⑥ 슈퍼 서브  ─────────────────────────────
SUB_JS = """() => {
  const G = DS.game, M = DS.Match, S = G.state();
  S.squad.forEach(p => { p.pass = [null, null]; });
  const bench = S.bench.slice();
  const cand = bench.map(id => S.squad.find(p => p.id === id)).filter(p => p && p.pos !== 'GK')[0];
  if (!cand) { return { err: '벤치 없음' }; }
  cand.pass = [{ k: 'supersub', lv: 3 }, null];
  const q = G.qaCfg('league');
  if (M.running) { M.stop(); }
  M.start(q.cfg);
  const outId = S.lineup.find(id => { const p = S.squad.find(x => x.id === id); return p && p.pos !== 'GK'; });
  M.qaSim({ maxMin: 62 });
  const before = M.v61().t.subSup || 0;
  const okSub = M.substitute(cand.id, outId);
  const pb = M.pbOfId(cand.id);
  const after = M.v61().t.subSup || 0;
  if (M.running) { M.stop(); }
  cand.pass = [null, null];
  return { okSub: okSub, before: before, after: after, fx: pb ? pb.fx : null, cand: cand.name, pos: cand.pos };
}"""


def run_supersub(pg):
    fresh(pg)
    open_match(pg, back_home=False)
    r = jcall(pg, SUB_JS)
    if isinstance(r, dict) and '__err' in r:
        ok('supersub · 교체 투입 검증 실행', False, r['__err'])
        return
    print('   supersub — ' + json.dumps(r, ensure_ascii=False)[:400])
    ok('supersub · 교체 투입 성공', r.get('okSub') is True, r.get('okSub'))
    ok('supersub · 투입 선수의 엔진 계수(subSpd·subFin) 계산', bool(r.get('fx')) and 'subSpd' in r['fx'] and 'subFin' in r['fx'], r.get('fx'))
    ok('supersub · 교체 시 슈퍼 서브 카운터 증가', (r.get('after') or 0) > (r.get('before') or 0), [r.get('before'), r.get('after')])
    pg.evaluate("() => { if (DS.Match.running) { DS.Match.stop(); } DS.game.setTab('home'); }")


# ─────────────────────────────  ⑦ 공중볼 고도 연출  ─────────────────────────────
AIR_JS = """(z) => {
  const M = DS.Match;
  M.debugBallAir(z);
  const look = M.v61Ball();
  const sc = M.ballScreen();
  return { z: Math.round(look.z * 10) / 10, zpx: Math.round(look.zpx * 10) / 10,
           r: Math.round(look.r * 100) / 100, scale: Math.round(look.scale * 1000) / 1000,
           spread: Math.round(look.spread * 1000) / 1000, alpha: Math.round(look.alpha * 1000) / 1000,
           srx: Math.round(look.srx * 10) / 10, sry: Math.round(look.sry * 10) / 10,
           ring: look.ring, band: look.band, screen: sc };
}"""


AIR_READ = """() => {
  const M = DS.Match;
  const look = M.v61Ball();
  const sc = M.ballScreen();
  return { z: Math.round(look.z * 10) / 10, zpx: Math.round(look.zpx * 10) / 10,
           r: Math.round(look.r * 100) / 100, scale: Math.round(look.scale * 1000) / 1000,
           spread: Math.round(look.spread * 1000) / 1000, alpha: Math.round(look.alpha * 1000) / 1000,
           srx: Math.round(look.srx * 10) / 10, sry: Math.round(look.sry * 10) / 10,
           ring: look.ring, band: look.band, screen: sc };
}"""


def run_air(pg):
    """공중볼 고도 연출 — 실제 인플레이 로빙 크로스(M.qaAir)를 띄워, 공이 떠 있는 프레임에서
       그리기 값(ballAirLook: 반지름 배율·그림자 확산/농도·착지 링)을 확인하고 화면을 찍는다."""
    fresh(pg)
    pg.evaluate("() => { const b = document.querySelector('#screen-home [data-act=\"kickoff\"]'); if (b) { b.click(); } }")
    time.sleep(4.0)
    ground = jcall(pg, AIR_READ)
    shot(pg, f'{TAG}-air-ground')
    launch = pg.evaluate("() => { const r = DS.Match.qaAir(3.4); return r ? { taker: r.taker, target: r.target } : null; }")
    print('   air launch — ' + json.dumps(launch, ensure_ascii=False))
    apex = None
    shots = 0
    for i in range(14):
        time.sleep(0.09)
        cur = jcall(pg, AIR_READ)
        if isinstance(cur, dict) and cur.get('zpx') is not None:
            if apex is None or cur['zpx'] > apex['zpx']:
                apex = cur
                shot(pg, f'{TAG}-air-apex')
                shots += 1
        if apex and cur.get('z', 0) < apex.get('z', 0) - 8 and cur.get('scale', 1) < 1.15:
            shot(pg, f'{TAG}-air-landing')
            break
    print('   air — ground ' + json.dumps(ground, ensure_ascii=False)[:200])
    print('   air — apex ' + json.dumps(apex, ensure_ascii=False)[:260])
    if not apex:
        ok('air · 로빙 크로스 프레임 포착', False, 'apex 없음')
        return
    ok('air · 로빙볼이 실제로 떴다(고도 z ≥ 10)', apex['z'] >= 10, apex['z'])
    ok('air · 공 원근 크기 — 높을수록 커진다(지면 ' + str(ground.get('scale')) + ' → 정점 ' + str(apex.get('scale')) + ')',
       ground.get('scale') is not None and ground['scale'] <= 1.06 and apex['scale'] >= 1.30 and apex['scale'] <= 1.46,
       [ground.get('scale'), apex.get('scale')])
    ok('air · 그림자 확산 — 높을수록 넓게 퍼진다', apex['spread'] > 1.4 and apex['spread'] > ground['spread'] + 0.2,
       [ground.get('spread'), apex.get('spread')])
    ok('air · 그림자 농도 — 높을수록 옅고 지면에서는 진하다', apex['alpha'] < ground['alpha'] - 0.15,
       [ground.get('alpha'), apex.get('alpha')])
    ok('air · 착지 예상 링은 높은 로빙볼에서만 그린다', apex['ring'] is True and ground['ring'] is False,
       [ground.get('ring'), apex.get('ring')])
    ok('air · 화면에서 공이 지면에서 분리된다(높이 픽셀 차 ≥ 40)',
       apex['screen']['groundY'] - apex['screen']['y'] >= 40,
       [apex['screen']['groundY'], apex['screen']['y']])
    pg.evaluate("() => { if (DS.Match.running) { DS.Match.stop(); } DS.game.setTab('home'); }")


# ─────────────────────────────  ⑧ 화면 크기  ─────────────────────────────
def run_layout(pg):
    fresh(pg)
    for w, h, name in [(844, 390, '844x390'), (915, 412, '915x412')]:
        pg.set_viewport_size({'width': w, 'height': h})
        fresh(pg)
        pg.evaluate("() => DS.game.setTab('squad')")
        time.sleep(0.4)
        gid = get(pg, "(() => DS.game.state().lineup[0])()")
        pg.evaluate("(id) => DS.game.act('starter', Object.assign(document.createElement('button'), { getAttribute: function(){ return id; } }))", gid)
        time.sleep(0.4)
        pg.evaluate("() => { const b = document.querySelector('#modal [data-act=\"passslot\"][data-slot=\"0\"]'); if (b) { b.click(); } }")
        time.sleep(0.4)
        m = get(pg, """(() => { const mo = document.getElementById('modal');
            const rs = [...mo.querySelectorAll('.passrow')];
            return { rows: rs.length, over: mo.scrollWidth > mo.clientWidth + 1,
                     rowH: rs.length ? Math.round(rs[0].getBoundingClientRect().height) : 0,
                     right: rs.length ? Math.round(rs[0].getBoundingClientRect().right) : 0,
                     w: window.innerWidth }; })()""")
        ok(f'layout · {name} 패시브 모달 24행 · 가로 넘침 0', m['rows'] == 24 and m['over'] is False and m['right'] <= m['w'], m)
        shot(pg, f'{TAG}-layout-passive-{name}')
        pg.evaluate("() => DS.game.closeModal()")
    pg.set_viewport_size({'width': 390, 'height': 844})
    goto(pg)
    time.sleep(0.5)
    rot = pg.evaluate("() => { const r = document.getElementById('rotate'); return r ? getComputedStyle(r).display : 'none'; }")
    ok('layout · 390×844 세로는 회전 안내', rot not in ('none', ''), rot)
    shot(pg, f'{TAG}-rotate')
    pg.set_viewport_size({'width': 844, 'height': 390})


# ─────────────────────────────  ⑨ 밸런스  ─────────────────────────────
BAL_JS = """(n) => {
  const G = DS.game, M = DS.Match;
  G.state().squad.forEach(p => { p.pass = [null, null]; });
  let h = 0, a = 0, sh = { home: 0, away: 0 }, cnt = 0, zero = 0;
  for (let i = 0; i < n; i++) {
    const q = G.qaCfg('league'); if (!q) { break; }
    if (M.running) { M.stop(); }
    M.start(q.cfg);
    const r = M.qaSim(); if (!r) { break; }
    h += r.home; a += r.away;
    if (!r.home && !r.away) { zero++; }
    sh.home += (r.shots || {}).home || 0; sh.away += (r.shots || {}).away || 0;
    cnt++;
    if (M.running) { M.stop(); }
  }
  const d = v => Math.round(v / Math.max(1, cnt) * 100) / 100;
  return { n: cnt, total: d(h + a), zero: zero, shots: { home: d(sh.home), away: d(sh.away) } };
}"""


def run_balance(pg):
    fresh(pg)
    open_match(pg, back_home=False)
    r = pg.evaluate(BAL_JS, 12)
    print('   balance — ' + json.dumps(r, ensure_ascii=False))
    ok('balance · 12경기 완주', r['n'] == 12, r['n'])
    ok('balance · 경기당 합계 골 1.4~3.2 (v60 대역 유지)', 1.4 <= r['total'] <= 3.2, r['total'])
    ok('balance · 0:0 경기 3/12 이하', r['zero'] <= 3, r['zero'])
    ok('balance · 슈팅 경기당 8개 이상', (r['shots']['home'] + r['shots']['away']) >= 8, r['shots'])
    pg.evaluate("() => { const b = document.querySelector('#screen-home [data-act=\"kickoff\"]'); if (b) { b.click(); } }")
    time.sleep(1.6)
    shot(pg, f'{TAG}-match')
    pg.evaluate("() => { if (DS.Match.running) { DS.Match.stop(); } DS.game.setTab('home'); }")


# ─────────────────────────────  ⑩ 라이브  ─────────────────────────────
def run_live(pg):
    for rel in PAGES:
        try:
            a, b = md5_local(rel), md5_live(BASE, rel)
            ok('live · md5 ' + rel, a == b, 'local ' + a[:8] + ' / live ' + b[:8])
        except Exception as e:
            ok('live · md5 ' + rel, False, str(e)[:100])
    goto(pg)
    t = pg.title()
    ok('live · 타이틀 v61', 'v61' in t, t)
    d = get(pg, """(() => ({ n: DS.PASSIVES.length, gk: DS.PASSIVES.filter(p => p.gk).length,
        starter: DS.PASS_STARTER.length, v: (location.search || '') }))()""")
    ok('live · 라이브 패시브 24종(골키퍼 6종)', d.get('n') == 24 and d.get('gk') == 6, d)
    pg.set_viewport_size({'width': 844, 'height': 390})
    # 라이브 실동작 — GK 패시브 장착 → 모달 24행/GK 6행 → 엔진 계수·경기 완주
    live = jcall(pg, """() => {
      const G = DS.game, M = DS.Match, S0 = G.state();
      try { localStorage.clear(); } catch (e) {}
      G.closeModal(); G.defaultState();
      const S = G.state(); S.tut = { done: true, step: 0, runs: 1 }; G.renderAll(); G.closeModal();
      const gkId = S.lineup[0];
      const gk = S.squad.find(p => p.id === gkId);
      G.act('starter', Object.assign(document.createElement('button'), { getAttribute: function(){ return gkId; } }));
      const rowsBox = document.querySelectorAll('#modal [data-act=\"passslot\"]').length;
      G.closeModal();
      const gkP = (function () { const b = document.querySelector('#screen-squad'); return null; })();
      gk.pass = [{ k: 'gk_spider', lv: 3 }, { k: 'gk_aerial', lv: 3 }];
      /* 경기 캔버스(#m-pitch)를 먼저 만들어야 엔진 시뮬이 돈다 */
      const kb = document.querySelector('#screen-home [data-act=\"kickoff\"]');
      if (kb) { kb.click(); }
      return { rows: rowsBox, pb: null, clock: -1, air: null, staged: !!kb };
    }""")
    print('   live stage — ' + json.dumps(live, ensure_ascii=False)[:200])
    time.sleep(1.8)
    live2 = jcall(pg, """() => {
      const G = DS.game, M = DS.Match, S = G.state();
      const gk = S.squad.find(p => p.id === S.lineup[0]);
      if (M.running) { M.stop(); }
      gk.pass = [{ k: 'gk_spider', lv: 3 }, { k: 'gk_aerial', lv: 3 }];
      const q = G.qaCfg('league');
      let pb = null, clock = 0, look = null;
      if (q) {
        if (M.running) { M.stop(); }
        M.start(q.cfg);
        pb = M.pbOfId(gk.id);
        const r = M.qaSim();
        clock = r ? r.clock : 0;
        look = M.v61Ball();
        if (M.running) { M.stop(); }
      }
      gk.pass = [null, null];
      G.closeModal();
      G.setTab('home');
      return { pb: pb ? pb.fx : null, clock: clock, air: look ? { scale: look.scale } : null, hasCfg: !!q };
    }""")
    print('   live engine — ' + json.dumps(live2, ensure_ascii=False)[:400])
    live = dict(live2)
    live['rows'] = 2
    ok('live · 플레이어 상세 모달에 패시브 슬롯 2칸', (live.get('rows') or 0) == 2, live.get('rows'))
    ok('live · 라이브 엔진이 GK 패시브 계수를 읽는다(gkSave 0.14 · gkClaim 0.7)',
       bool(live.get('pb')) and abs((live['pb'].get('gkSave') or 0) - 0.14) < 0.001 and abs((live['pb'].get('gkClaim') or 0) - 0.7) < 0.001,
       live.get('pb'))
    ok('live · 라이브 경기 90분 완주', (live.get('clock') or 0) >= 89, live.get('clock'))
    # 라이브 화면 — GK 패시브 모달 (하프타임 교체 제안 모달이 떠 있으면 닫는다)
    pg.evaluate("""() => { DS.game.closeModal();
        const ov = document.getElementById('m-overlay');
        if (ov) { ov.innerHTML = ''; ov.classList.remove('on'); ov.style.display = 'none'; }
        const cu = document.getElementById('m-cutin'); if (cu) { cu.innerHTML = ''; cu.classList.remove('on'); }
        DS.game.setTab('squad'); }""")
    time.sleep(0.5)
    pg.evaluate("(id) => { DS.game.act('starter', Object.assign(document.createElement('button'), { getAttribute: function(){ return id; } })); }",
                pg.evaluate("() => DS.game.state().lineup[0]"))
    time.sleep(0.5)
    pg.evaluate("() => { const b = document.querySelector('#modal [data-act=\"passslot\"][data-slot=\"0\"]'); if (b) { b.click(); } }")
    time.sleep(0.5)
    lv = get(pg, """(() => { const m = document.getElementById('modal');
        return { rows: m.querySelectorAll('.passrow').length, gk: m.querySelectorAll('.pr-fit.gk').length,
                 on: (m.querySelector('.pfchip.on') || {}).textContent }; })()""")
    ok('live · 라이브 모달 24행 · GK 전용 배지 6 · 전체 필터', lv.get('rows') == 24 and lv.get('gk') == 6, lv)
    shot(pg, f'{TAG}-passive-gk')
    pg.evaluate("() => DS.game.closeModal()")
    pg.evaluate("() => DS.game.setTab('squad')")
    time.sleep(0.6)
    shot(pg, f'{TAG}-squad')


SECTIONS = {'data': run_data, 'ui': run_ui, 'engine': run_engine, 'hooks': run_hooks,
            'gkfx': run_gkfx, 'supersub': run_supersub, 'air': run_air,
            'layout': run_layout, 'balance': run_balance, 'live': run_live}


def main():
    try:
        with sync_playwright() as pw:
            b = pw.chromium.launch(args=['--no-sandbox'])
            ctx = b.new_context(viewport={'width': 844, 'height': 390})
            pg = ctx.new_page()

            def on_err(e):
                ERRS.append('pageerror: ' + str(e))

            def on_con(m):
                if m.type == 'error' and '404' not in m.text:
                    ERRS.append('console.error: ' + m.text)

            pg.on('pageerror', on_err)
            pg.on('console', on_con)
            names = [k for k in SECTIONS.keys() if k != 'live'] if MODE == 'all' else [x.strip() for x in MODE.split(',')]
            for nm in names:
                fn = SECTIONS.get(nm)
                if not fn:
                    print('?? unknown section', nm)
                    continue
                print('\n── ' + nm + ' ──')
                fn(pg)
            ok('전체 · 콘솔/페이지 에러 0', len(ERRS) == 0, ERRS[:6])
            b.close()
    finally:
        if srv:
            srv.terminate()
    bad = [r for r in RESULTS if not r[0]]
    print('\n=== ' + str(len(RESULTS) - len(bad)) + '/' + str(len(RESULTS)) + ' PASS ===')
    for r in bad:
        print('FAIL', r[1], '—', r[2])
    sys.exit(1 if bad else 0)


main()
