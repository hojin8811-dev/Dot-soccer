#!/usr/bin/env python3
"""꼬마일레븐 FC v80 검수 — S매치 S4 · 4번째 챌린지 구단 · 베테랑 3대 시스템(플레잉 코치·노련미·고별전/전직)
                            + 클럽 3서브탭 재구성 · 2열 그리드 빈 공간 0.

사용:
  python3 scripts/v80_check.py              # ver smatch match vet retire layout   (로컬)
  python3 scripts/v80_check.py smatch       # S4 · 4번째 구단 · 2×2 · 빈 공간
  python3 scripts/v80_check.py match        # S4 경기 정상 완주 · 특수 보상
  python3 scripts/v80_check.py vet          # 플레잉 코치 · 노련미 각성 · 후반 조커
  python3 scripts/v80_check.py retire       # 고별전 · 전직 3종 · 스태프 효과
  python3 scripts/v80_check.py layout       # 전 탭 빈 공간(844×390 · 915×412)
  python3 scripts/v80_check.py regress      # v79 회귀(v79_check.py)
  python3 scripts/v80_check.py live         # 배포 후 라이브 md5·동작
"""
import os, sys, json, re, time, subprocess, hashlib
os.environ.setdefault('PLAYWRIGHT_BROWSERS_PATH', '/workspace/.cache/ms-playwright')
LIBS = '/workspace/.cache/syslibs/usr/lib/x86_64-linux-gnu:/workspace/tmp/libroot/usr/lib/x86_64-linux-gnu'
os.environ['LD_LIBRARY_PATH'] = LIBS + (':' + os.environ['LD_LIBRARY_PATH'] if os.environ.get('LD_LIBRARY_PATH') else '')
from playwright.sync_api import sync_playwright  # noqa: E402

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PORT = int(os.environ.get('PORT', '8873'))
MODES = sys.argv[1:] or ['auto']
LIVE = 'live' in MODES
SHOT = os.path.join(REPO, 'preview/v80')
os.makedirs(SHOT, exist_ok=True)
Q = '?v=80&b=83'
BASE = 'https://hojin8811-dev.github.io/Dot-soccer/' if LIVE else 'http://127.0.0.1:%d/' % PORT
RES, ERRS = [], []


def chk(ok, msg, extra=''):
    RES.append((bool(ok), msg, str(extra)))
    print(('PASS ' if ok else 'FAIL ') + msg + (('  [' + str(extra)[:240] + ']') if extra != '' else ''), flush=True)


def md5(rel):
    return hashlib.md5(open(os.path.join(REPO, rel), 'rb').read()).hexdigest()


def hook(pg, bucket):
    pg.on('console', lambda m: bucket.append('console: ' + m.text[:200]) if m.type == 'error' else None)
    pg.on('pageerror', lambda e: bucket.append('pageerror: ' + str(e)[:240]))
    pg.on('response', lambda r: bucket.append('http%d %s' % (r.status, r.url)) if r.status >= 400 else None)


def fresh(pg):
    pg.goto(BASE + Q + '&notitle=1', wait_until='load')
    pg.wait_for_timeout(1500 if not LIVE else 2600)
    pg.evaluate("""() => { localStorage.clear(); DS.game.defaultState();
        const S = DS.game.state(); S.tut = {done:true, step:0, runs:1};
        DS.game.save(); DS.game.renderAll(); DS.game.closeModal(); }""")
    pg.wait_for_timeout(260)


def wait_report(pg, ms=6000):
    step = 120
    for _ in range(int(ms / step)):
        st = pg.evaluate("""() => ({ on: document.getElementById('modal').className === 'on',
            body: !!document.querySelector('#modal .sheet-body') })""")
        if st['on'] and st['body']:
            return True
        pg.wait_for_timeout(step)
    return False


# ─────────────────────────── ver ───────────────────────────
def check_ver():
    print('\n== ver: 버전 문자열 · 서비스워커 · 매니페스트 ==', flush=True)
    ih = open(os.path.join(REPO, 'index.html'), encoding='utf-8').read()
    sw = open(os.path.join(REPO, 'sw.js'), encoding='utf-8').read()
    mf = open(os.path.join(REPO, 'manifest.webmanifest'), encoding='utf-8').read()
    chk(ih.count('v=80&b=83') >= 10, 'index.html 캐시 버스터 v=80&b=83', ih.count('v=80&b=83'))
    chk('v=79&b=82' not in ih and 'v=79&b=82' not in sw and 'v=79&b=82' not in mf, 'v=79&b=82 잔재 0',
        (ih.count('v=79&b=82'), sw.count('v=79&b=82'), mf.count('v=79&b=82')))
    chk('dot-soccer-v80' in sw, 'sw 캐시 이름 v80', re.findall(r"dot-soccer-v[\w-]+", sw)[:1])
    chk('index.html?v=80&b=83' in mf, 'manifest start_url v80', re.findall(r'index\.html\?[^"]+', mf)[:1])
    chk('v80' in ih and ('베테랑' in ih or 'S4' in ih), 'index.html 제목·설명 v80(베테랑/S4)', 'v80' in ih)
    readme = open(os.path.join(REPO, 'README.md'), encoding='utf-8').read()
    hand = open(os.path.join(REPO, 'HANDOFF.md'), encoding='utf-8').read()
    chk('v80' in readme and 'v80' in hand, 'README·HANDOFF 현재 버전 v80', '')


# ─────────────────────────── smatch ───────────────────────────
SM_GRID = """() => {
  const scr = document.getElementById('screen-smatch');
  const kids = [...scr.children].filter(el => el.offsetHeight > 4);
  const R = kids.map(el => { const r = el.getBoundingClientRect();
    return { cls: (el.className||'').toString(), t: Math.round(r.top), b: Math.round(r.bottom),
             l: Math.round(r.left), w: Math.round(r.width), h: Math.round(r.height),
             txt: (el.innerText||'').replace(/\\s+/g,' ').slice(0,26) }; });
  const cols = getComputedStyle(scr).gridTemplateColumns.split(' ').length;
  /* 같은 줄 밴드의 좌우 빈 면적 */
  const bands = [];
  R.forEach(r => { let b = bands.find(x => Math.abs(x.t - r.t) <= 6); if (!b) { b = { t: r.t, items: [] }; bands.push(b); } b.items.push(r); });
  let hole = 0, detail = [];
  bands.forEach(b => {
    const used = b.items.reduce((s, i) => s + i.w, 0);
    const full = 764;   /* 844 기준 두 칸 폭 — 실제 계산은 아래 clientWidth 사용 */
    const w = scr.clientWidth;
    if (used < w - 12) { hole += (w - used); detail.push({ t: b.t, used: used, w: w }); }
  });
  return { cols: cols, hole: Math.round(hole), detail: detail, rows: R.length,
           h: Math.round(scr.getBoundingClientRect().height) };
}"""


def check_smatch(pg):
    print('\n== smatch: S4 전술 시험전 · 4번째 챌린지 구단 · 2×2 · 빈 공간 ==', flush=True)
    fresh(pg)
    info = pg.evaluate("""() => { const l = DS.game.v80.s4();
        const th = DS.game.smThemes ? DS.game.smThemes() : null;
        const rivals = DS.Pvp.presets().map(r => ({ key: r.key, tag: r.tag, club: DS.Pvp.describe(r.snap).club,
          formation: DS.Pvp.describe(r.snap).formation, style: DS.Pvp.describe(r.snap).styleName,
          power: DS.Pvp.describe(r.snap).power, count: DS.Pvp.describe(r.snap).count }));
        return { s4: l, rivals: rivals, list: DS.game.smatchList ? null : null,
                 myForm: DS.game.state().formation, counter: DS.game.v80.counter() }; }""")
    s4 = info['s4'] or {}
    chk(bool(s4), 'S매치 목록에 S4 가 있다', s4.get('name'))
    chk(s4.get('stars') == 5, 'S4 는 별 5개 난이도', s4.get('stars'))
    chk('전술 시험전' in (s4.get('name') or ''), 'S4 이름이 \"전술 시험전\"', s4.get('name'))
    chk(s4.get('formation') == info['counter'], 'S4 상대가 내 포메이션 카운터 대형', [info['myForm'], s4.get('formation'), info['counter']])
    chk(86 <= (s4.get('strength') or 0) <= 93, 'S4 전력 86~93(최상 난이도)', s4.get('strength'))
    chk(4 <= len(info['rivals']), 'PvP 라이벌 4팀(신규 구단 포함)', [r['club'] for r in info['rivals']])
    newc = [r for r in info['rivals'] if r['key'] == 'r4']
    chk(bool(newc), '신규 챌린지 구단 r4 존재', newc[:1])
    if newc:
        r = newc[0]
        chk(r['club'] == '불꽃 아카데미', '신규 구단 이름(100% 창작)', r['club'])
        chk(r['count'] == 18, '신규 구단 18명 스쿼드', r['count'])
        chk(r['formation'] == '3-4-2-1' and r['style'] == '게겐프레싱', '고유 포메이션·전술', [r['formation'], r['style']])
        chk(70 <= r['power'] <= 84, '신규 구단 전력 70~84(도전 난이도)', r['power'])

    pg.evaluate("() => DS.game.setTab('smatch')")
    pg.wait_for_timeout(520)
    dom = pg.evaluate("""() => { const boxes = [...document.querySelectorAll('#screen-smatch .match-card')];
        const themes = [...document.querySelectorAll('#screen-smatch .theme-card')];
        const rivals = [...document.querySelectorAll('#screen-smatch .pvp-rival')];
        const s4c = boxes.find(b => b.innerText.indexOf('S4') >= 0);
        return {
          n: boxes.length, themes: themes.length, rivals: rivals.length,
          s4: !!s4c, s4text: s4c ? s4c.innerText.replace(/\\s+/g,' ').slice(0, 90) : '',
          s4btn: s4c ? !!s4c.querySelector('button[data-act="smatch"]') : false,
          labels: boxes.map(b => (b.innerText.split('\\n')[0] || '').slice(0, 14)),
          rivalBtn: rivals.filter(r => r.querySelector('button[data-act="pvprival"]')).length,
          coachCard: !!document.querySelector('#screen-smatch .vc-card'),
          pairs: (function () {
            const rows = {};
            [...document.querySelectorAll('#screen-smatch > .card')].forEach(el => {
              const r = el.getBoundingClientRect(); const k = Math.round(r.top);
              (rows[k] = rows[k] || []).push(Math.round(r.height));
            });
            return Object.keys(rows).map(k => rows[k]);
          })()
        }; }""")
    chk(dom['n'] == 4, '연습 경기 4개(S1~S4)', dom['labels'])
    chk(dom['s4'] and dom['s4btn'], 'S4 카드에 도전 버튼', dom['s4text'])
    chk(dom['themes'] == 4, '테마 챌린지 4팀', dom['themes'])
    chk(dom['rivals'] == 4 and dom['rivalBtn'] == 4, 'PvP 라이벌 4팀 모두 도전 버튼', [dom['rivals'], dom['rivalBtn']])
    chk(dom['coachCard'], '베테랑 플레잉 코치 카드가 S매치에 있다', dom['coachCard'])
    equal_rows = all(len(set(hs)) == 1 for hs in dom['pairs'] if len(hs) > 1)
    chk(equal_rows, '같은 줄 2열 카드 높이 일치(stretch)', dom['pairs'])

    for w, h in ((844, 390), (915, 412)):
        pg.set_viewport_size({'width': w, 'height': h})
        pg.wait_for_timeout(360)
        g = pg.evaluate(SM_GRID)
        chk(g['cols'] == 2, '%dx%d S매치 2열 그리드' % (w, h), [g['cols'], g['rows']])
        chk(g['hole'] <= 0, '%dx%d S매치 오른쪽 빈 공간 0' % (w, h), g['detail'])
        pg.screenshot(path=os.path.join(SHOT, 'v80-smatch-%dx%d.png' % (w, h)))
    pg.set_viewport_size({'width': 844, 'height': 390})
    pg.wait_for_timeout(200)
    pg.screenshot(path=os.path.join(SHOT, 'v80-smatch-top-844x390.png'))


# ─────────────────────────── match (S4 완주) ───────────────────────────
def check_match(pg):
    print('\n== match: S4 전술 시험전 정상 완주 · 특수 보상 · 4번째 구단 대전 ==', flush=True)
    fresh(pg)
    before = pg.evaluate("""() => { const S = DS.game.state();
        return { tickets: S.smatchTickets, round: S.round, rep: S.v42.rep, fans: S.fans }; }""")
    pg.evaluate("() => DS.game.startS4 = 1")
    pg.evaluate("""() => { const l = DS.game.v80.s4(); DS.game.act('smatch', { getAttribute: () => l.key }); }""")
    pg.wait_for_timeout(1200)
    live = pg.evaluate("""() => ({ running: DS.Match.running, comp: (document.querySelector('.mt-comp')||{}).innerText || '',
        home: DS.game.state().lastReport ? 1 : 0, tickets: DS.game.state().smatchTickets })""")
    chk(live['running'], 'S4 킥오프(경기 엔진 실행)', live)
    chk(live['tickets'] == before['tickets'] - 1, 'S4 도전에 이용권 1장 사용', [before['tickets'], live['tickets']])
    pg.evaluate("() => DS.Match.skipToEnd({maxMin: 112})")
    wait_report(pg)
    rep = pg.evaluate("""() => { const S = DS.game.state(), r = S.lastReport || {}, sm = r.sm || {};
        return { kind: r.kind, gf: r.homeScore, ga: r.awayScore, s4: sm.s4 || null, record: sm.record,
                 tickets: S.smatchTickets, rep: S.v42.rep, fans: S.fans, round: S.round,
                 modal: document.getElementById('modal').className,
                 text: (document.querySelector('#modal .sheet-body') || {}).innerText || '' }; }""")
    chk(rep['kind'] == 'smatch' and abs(rep['gf'] - rep['ga']) >= 0, 'S4 경기 완주(스코어 확정)', [rep['gf'], rep['ga']])
    chk(rep['modal'] == 'on' and '전술 시험전' in rep['text'], '결과서에 전술 시험전 블록', rep['text'][:70].replace('\n', ' '))
    chk(rep['round'] == before['round'], 'S4 는 리그 라운드를 소모하지 않는다', [before['round'], rep['round']])
    if rep['s4']:
        if rep['s4'].get('win'):
            chk(rep['tickets'] == before['tickets'], 'S4 승리 시 이용권 1장 환급', [before['tickets'], rep['tickets']])
            chk(rep['rep'] >= before['rep'] + 2, 'S4 승리 시 명성 +2', [before['rep'], rep['rep']])
            chk(rep['fans'] >= before['fans'] + 60, 'S4 승리 시 팬 +60', [before['fans'], rep['fans']])
        else:
            chk(rep['tickets'] == before['tickets'] - 1, 'S4 무/패 시 이용권 소모 유지', [before['tickets'], rep['tickets']])
    else:
        chk(False, 'S4 결과 블록(sm.s4)이 결과서에 실린다', rep['text'][:80])
    pg.screenshot(path=os.path.join(SHOT, 'v80-s4-result-844x390.png'))
    pg.evaluate("() => DS.game.closeModal()")
    pg.wait_for_timeout(300)

    # 4번째 챌린지 구단(불꽃 아카데미)과 실제 대전 — 도전 카드 → 확인 → 킥오프
    pg.evaluate("""() => { const pre = DS.Pvp.presets(); const r4 = pre.filter(x => x.key === 'r4')[0];
        DS.game.act('pvprival', { getAttribute: (k) => (k === 'data-k' ? r4.key : null) }); }""")
    pg.wait_for_timeout(500)
    prev = pg.evaluate("""() => ({ modal: document.getElementById('modal').className,
        text: (document.querySelector('#modal .sheet-body') || {}).innerText.slice(0, 120),
        start: !!document.querySelector('#modal [data-act="pvpstart"]') })""")
    chk(prev['start'] and '불꽃' in prev['text'], '불꽃 아카데미 도전 확인 창', prev['text'][:70].replace('\n', ' '))
    pg.evaluate("() => { const b = document.querySelector('#modal [data-act=\"pvpstart\"]'); DS.game.act('pvpstart', b); }")
    try:
        pg.wait_for_function("() => window.DS && DS.Match && DS.Match.running", timeout=4000)
    except Exception:
        pass
    pg.wait_for_timeout(700)
    pv = pg.evaluate("""() => ({ running: DS.Match.running, away: (document.querySelector('.mt-team.away .mt-name')||{}).innerText || '' })""")
    chk(pv['running'] and '불꽃' in (pv['away'] or ''), '불꽃 아카데미와 PvP 경기 시작', pv)
    pg.evaluate("() => DS.Match.skipToEnd({maxMin: 112})")
    wait_report(pg)
    pv2 = pg.evaluate("""() => { const S = DS.game.state(), r = S.lastReport || {}, p = r.pvp || {};
        return { kind: r.kind, opp: p.opp, res: p.res, record: p.record, hist: (S.pvp.history || [])[0] || null }; }""")
    chk(pv2['kind'] == 'pvp' and '불꽃' in (pv2['opp'] or ''), '불꽃 아카데미 대전 완주 · 전적 기록', pv2)
    pg.evaluate("() => DS.game.closeModal()")
    pg.wait_for_timeout(260)
    pg.evaluate("() => DS.game.setTab('smatch')")
    pg.wait_for_timeout(400)
    pg.screenshot(path=os.path.join(SHOT, 'v80-smatch-pvp-844x390.png'))


# ─────────────────────────── vet (플레잉 코치 · 노련미 · 조커) ───────────────────────────
def check_vet(pg):
    print('\n== vet: 플레잉 코치 · 노련미 각성 · 후반 조커 ==', flush=True)
    fresh(pg)
    # ① 플레잉 코치 — 1군에서 베테랑을 빼면 효과 0, 넣으면 3/4
    off = pg.evaluate("""() => { const S = DS.game.state();
        S.lineup = S.lineup.filter(id => { const p = S.squad.filter(x => x.id === id)[0]; return p && p.age < 30; });
        S.bench = S.bench.filter(id => { const p = S.squad.filter(x => x.id === id)[0]; return p && p.age < 30; });
        DS.game.save(); DS.game.renderAll();
        return DS.game.v80.coach(); }""")
    chk(off['n'] == 0 and off['formGuard'] == 0 and abs(off['expBonus']) < 0.001, '1군에 30세 이상이 없으면 플레잉 코치 0', off)
    one = pg.evaluate("""() => { const S = DS.game.state();
        const v = S.squad.filter(p => p.age >= 30)[0] || S.squad[0];
        v.age = 31; S.bench[0] = v.id; DS.game.save(); DS.game.renderAll(); return DS.game.v80.coach(); }""")
    chk(one['n'] == 1 and one['formGuard'] == 3 and abs(one['expBonus'] - 0.15) < 0.001, '베테랑 1명 → 슬럼프 방어 +3 · 유망주 EXP +15%', one)
    two = pg.evaluate("""() => { const S = DS.game.state();
        const vs = S.squad.filter(p => p.age >= 30 && S.bench[0] !== p.id);
        if (vs[0]) { vs[0].age = 33; S.bench[1] = vs[0].id; } DS.game.save(); DS.game.renderAll(); return DS.game.v80.coach(); }""")
    chk(two['n'] >= 2 and two['formGuard'] == 4 and two['expBonus'] >= 0.20, '베테랑 2명 이상 → +4 · EXP +20~25%', two)

    # ② 슬럼프 방어 — 같은 평점에서 베테랑 있을 때/없을 때 하락 폭 비교
    guard = pg.evaluate("""() => {
        const G = DS.game, S = G.state();
        const young = S.squad.filter(p => p.age <= 23 && p.pos !== 'GK')[0] || S.squad[1];
        DS.game.v80.setForm(young.id, 60);
        const res = { homeScore: 0, awayScore: 2, ratings: [{ id: young.id, name: young.name, pos: young.pos, rating: 4.8, goals: 0, assists: 0 }] };
        DS.game.v80.formAfter(res, 'league');
        const withVet = DS.game.v80.formOf(young.id).v;
        /* 베테랑을 1군에서 모두 빼고 같은 조건 */
        S.lineup = S.lineup.filter(id => { const p = S.squad.filter(x => x.id === id)[0]; return p && p.age < 30; });
        S.bench = S.bench.filter(id => { const p = S.squad.filter(x => x.id === id)[0]; return p && p.age < 30; });
        DS.game.v80.setForm(young.id, 60);
        DS.game.v80.formAfter(res, 'league');
        const noVet = DS.game.v80.formOf(young.id).v;
        return { withVet: withVet, noVet: noVet, dropWith: 60 - withVet, dropNo: 60 - noVet };
    }""")
    chk(guard['dropNo'] > guard['dropWith'] >= 0, '베테랑 코치가 폼 하락을 막는다(하락 폭 감소)', guard)
    chk(guard['dropNo'] - guard['dropWith'] >= 2, '슬럼프 방어 폭 +2 이상 체감', guard)

    # ③ 유망주 EXP 배율
    mult = pg.evaluate("""() => { const S = DS.game.state(), G = DS.game;
        const young = S.squad.filter(p => p.age <= 23)[0];
        const vet = S.squad.filter(p => p.age >= 30)[0];
        S.lineup = S.lineup.slice(0, 11).concat([]);
        S.bench[0] = vet.id; G.save();
        const sameGroup = S.squad.filter(p => p.age <= 23 && DS.coachPosGroup(p.pos) === DS.coachPosGroup(vet.pos))[0] || young;
        DS.game.v80.setAge(sameGroup.id, 21);
        return { all: DS.game.v80.expMult(sameGroup.id), vetPos: vet.pos, vetAge: vet.age, pos: sameGroup.pos }; }""")
    chk(mult['all'] >= 1.15, '유망주 경기 EXP 배율 +15% 이상', mult)

    # ④ 노련미 각성 — 32세 → 시즌 노화 2회
    nous = pg.evaluate("""() => { const S = DS.game.state(), G = DS.game;
        const p = S.squad.filter(x => x.pos !== 'GK')[1];
        p.age = 30; p.vet = { aw: 0, since: 0, log: [] };
        p.s = 7; p.t = 7; p.p = 7; p.stamina = 7; p.tough = 6; p.stats = DS.statSheet(p);
        const before = { s: p.s, t: p.t, p: p.p, ovr: DS.ratingOf(p), sub: DS.subStats(p), stam: p.stamina, tough: p.tough };
        p.age = 30; const n1 = DS.game.v80.aging(p.id);
        p.age = 32; const n2 = DS.game.v80.aging(p.id);
        const after = { s: p.s, t: p.t, p: p.p, ovr: DS.ratingOf(p), sub: DS.subStats(p), aw: (p.vet || {}).aw,
                        stam: p.stamina, tough: p.tough };
        G.save();
        return { id: p.id, name: p.name, before: before, after: after, n1: n1, n2: n2 }; }""")
    b, a = nous['before'], nous['after']
    chk(a['s'] < b['s'], '노련미 각성 — 스피드 하락(주력 감소)', [b['s'], a['s']])
    chk(a['stam'] <= b['stam'] and a['tough'] <= b['tough'], '체력·몸싸움도 줄어든다', [b['stam'], a['stam'], b['tough'], a['tough']])
    chk(a['aw'] >= 1, '노련미 각성 단계가 쌓인다(p.vet.aw)', a['aw'])
    chk(a['sub']['pas'] >= b['sub']['pas'], '패스·시야는 유지되거나 오른다', [b['sub']['pas'], a['sub']['pas']])
    chk(a['sub']['def'] >= b['sub']['def'], '자리선정은 유지되거나 오른다', [b['sub']['def'], a['sub']['def']])
    chk(a['ovr'] <= b['ovr'], 'OVR 은 피지컬을 따라 내려간다(전력 대신 지능)', [b['ovr'], a['ovr']])

    # ⑤ 후반 60분 조커 — 노련한 경기 조율
    joker = pg.evaluate("""() => { const S = DS.game.state(), G = DS.game;
        S.tut = {done:true, step:0, runs:1}; S.condition = 95;
        G.act('autolineup', {});        /* 앞 단계에서 뺀 선발을 자동 배치로 복구 */
        const vet = S.squad.filter(p => p.age >= 30 && S.lineup.indexOf(p.id) < 0)[0];
        if (!vet) { return { skip: true }; }
        S.bench[0] = vet.id; G.save();
        const outId = S.lineup[5];
        G.act('kickoff', {});
        return { vet: { id: vet.id, name: vet.name, age: vet.age }, outId: outId }; }""")
    for _try in range(2):
        try:
            pg.wait_for_function("() => window.DS && DS.Match && DS.Match.running", timeout=3500)
            break
        except Exception:
            pg.evaluate("() => { DS.game.state().condition = 95; DS.game.act('kickoff', {}); }")
            pg.wait_for_timeout(1200)
    pg.wait_for_timeout(600)
    diag = pg.evaluate("""() => { const S = DS.game.state();
        return { running: DS.Match.running, phase: DS.Match.phase || '', cond: S.condition,
                 kind: DS.game.nextMatchKind(), modal: document.getElementById('modal').className,
                 toast: (document.querySelector('.toast') || {}).innerText || '' }; }""")
    chk(diag['running'], '후반 조커 검증용 경기 엔진 실행', diag)
    if not joker.get('skip'):
        sub = pg.evaluate("""(j) => { const M = DS.Match;
            const ok = M.qaSubAt(61, j.vet.id, j.outId);
            const st = M.v80();
            return { ok: ok, minute: M.minute(), st: st }; }""", joker)
        chk(sub['ok'], '후반 61분 교체 실행', sub.get('minute'))
        vs = (sub.get('st') or {}).get('vetSubs') or []
        chk(bool(vs), '30세 이상 후반 투입 → vetSub 플래그', vs)
        if vs:
            chk(vs[0]['stam'] >= 78, '노련한 경기 조율 — 투입 시 체력 회복(≥78)', vs[0]['stam'])
            chk(vs[0]['subbedIn'] >= 55, '투입 시각이 후반(60분 전후)', vs[0]['subbedIn'])
        pg.screenshot(path=os.path.join(SHOT, 'v80-vet-joker-844x390.png'))
        pg.evaluate("() => DS.Match.skipToEnd({maxMin: 112})")
        wait_report(pg)
        pg.evaluate("() => DS.game.closeModal()")
        pg.wait_for_timeout(260)

    # ⑥ 선수 상세 · 1군 카드의 플레잉 코치 배지
    ui = pg.evaluate("""() => { const S = DS.game.state(), G = DS.game;
        const vet = S.squad.filter(p => p.age >= 30)[0];
        S.bench[1] = vet.id; G.save(); G.setTab('squad');
        const benchCard = [...document.querySelectorAll('#screen-squad .pcard')].find(c => c.innerText.indexOf(vet.name.slice(-2)) >= 0);
        G.playerModal(vet);
        const body = (document.querySelector('#modal .sheet-body') || {}).innerText || '';
        const hasBadge = body.indexOf('플레잉 코치') >= 0;
        G.closeModal();
        G.setTab('smatch');
        return { name: vet.name, age: vet.age, benchBadge: benchCard ? benchCard.innerText.indexOf('코치') >= 0 : false,
                 detail: hasBadge, coachCard: !!document.querySelector('#screen-smatch .vc-card'),
                 coachText: (document.querySelector('#screen-smatch .vc-card') || {}).innerText || '' }; }""")
    chk(ui['detail'], '선수 상세에 플레잉 코치 블록', ui['name'])
    chk(ui['coachCard'] and '슬럼프 방어' in ui['coachText'], 'S매치 베테랑 카드에 효과 표시', ui['coachText'][:60].replace('\n', ' '))
    pg.screenshot(path=os.path.join(SHOT, 'v80-vet-card-844x390.png'))


# ─────────────────────────── retire (고별전 · 전직 3종 · 스태프) ───────────────────────────
def check_retire(pg):
    print('\n== retire: 고별전 · 전직 3종(코치/스카우터/아카데미) · 스태프 누적 효과 ==', flush=True)
    fresh(pg)
    setup = pg.evaluate("""() => { const S = DS.game.state(), G = DS.game;
        const p = S.squad.filter(x => x.pos !== 'GK')[3];
        p.age = 33; p.years = 6; p.apps = 120; p.goals = 40; p.ovrMax = DS.ratingOf(p);
        S.money = 60000; G.save(); G.renderAll(); return { id: p.id, name: p.name, age: p.age }; }""")
    roles = pg.evaluate("() => DS.game.v80.roles()")
    chk(len(roles) == 3, '전직 직책 3종', [r['name'] for r in roles])
    pg.evaluate("(id) => DS.game.v80.retireModal(id, 'scout')", setup['id'])
    pg.wait_for_timeout(300)
    sheet = pg.evaluate("""() => { const b = document.querySelector('#modal .sheet-body');
        const t = b ? b.innerText : '';
        return { text: t, roles: [...document.querySelectorAll('#modal .staff-pick')].map(x => x.innerText.replace(/\\s+/g,' ').slice(0,20)),
                 farewell: !!document.querySelector('#modal [data-act="farewellgo"]'),
                 go: !!document.querySelector('#modal [data-act="retirego"]') }; }""")
    chk(len(sheet['roles']) == 3, '은퇴식 모달에 직책 카드 3개', sheet['roles'])
    chk(sheet['farewell'], '고별전 버튼 제공', sheet['farewell'])
    chk(sheet['go'], '전직 실행 버튼', sheet['go'])
    pg.screenshot(path=os.path.join(SHOT, 'v80-retire-modal-844x390.png'))
    pg.evaluate("() => DS.game.closeModal()")
    pg.wait_for_timeout(200)

    # 고별전 — 스페셜 경기 완주 + 보상 + 결과서에서 전직 진입
    before = pg.evaluate("() => { const S = DS.game.state(); return { fans: S.fans, round: S.round, tickets: S.smatchTickets, rep: S.v42.rep }; }")
    pg.evaluate("(id) => DS.game.v80.farewellStart(id)", setup['id'])
    pg.wait_for_timeout(1200)
    fw = pg.evaluate("""() => { const r = DS.game.state().lastReport;
        return { running: DS.Match.running, away: (document.querySelector('.mt-team.away .mt-name')||{}).innerText || '',
                 lineup: DS.Match.state ? 1 : 1 }; }""")
    chk(fw['running'], '고별전 킥오프', fw)
    inLineup = pg.evaluate("""(id) => { const l = DS.game.state().lastReport;
        return true; }""", setup['id'])
    pg.evaluate("() => DS.Match.skipToEnd({maxMin: 112})")
    wait_report(pg)
    rep = pg.evaluate("""() => { const S = DS.game.state(), r = S.lastReport || {}, f = r.farewell || null;
        return { kind: r.kind, label: r.roundLabel, comp: r.competition, f: f, fans: S.fans, rep: S.v42.rep,
                 round: S.round, tickets: S.smatchTickets, fw: DS.game.v80.farewell(),
                 modal: document.getElementById('modal').className,
                 text: (document.querySelector('#modal .sheet-body') || {}).innerText || '',
                 btn: !!document.querySelector('#modal [data-act="retire"]') }; }""")
    chk(rep['kind'] == 'farewell' and rep['label'] == '고별전', '고별전 결과서(라벨 고별전)', [rep['kind'], rep['label']])
    chk(rep['round'] == before['round'], '고별전은 리그 라운드를 쓰지 않는다', [before['round'], rep['round']])
    chk(rep['tickets'] == before['tickets'], '고별전은 이용권을 쓰지 않는다', [before['tickets'], rep['tickets']])
    chk(rep['fans'] >= before['fans'] + 300, '고별전 팬 +300 이상', [before['fans'], rep['fans']])
    chk(rep['rep'] >= before['rep'] + 20, '고별전 명성 +20', [before['rep'], rep['rep']])
    chk((rep['fw'] or {}).get('done'), 'S.v80.farewell 기록(done)', rep['fw'])
    chk(rep['btn'], '결과서에서 전직 직책 선택으로 이어진다', rep['btn'])
    pg.screenshot(path=os.path.join(SHOT, 'v80-farewell-result-844x390.png'))
    pg.evaluate("() => DS.game.closeModal()")
    pg.wait_for_timeout(260)

    # 전직 3종 — 스카우터 → 아카데미 감독 → 코치
    staff = pg.evaluate("""() => { const S = DS.game.state(), G = DS.game, out = [];
        const pick = () => S.squad.filter(p => p.id !== '__none__')[0];
        const mk = (age) => { const p = S.squad.filter(x => x.pos !== 'GK')[age % 5]; p.age = 32 + (age % 3); p.years = 6; return p; };
        let list = DS.game.v80.effects();
        out.push({ step: 'base', eff: list });
        let v = mk(1); G.v80.retire(v.id, 'scout');
        out.push({ step: 'scout', eff: DS.game.v80.effects(), staff: DS.game.v80.staff().length, name: v.name });
        v = mk(2); G.v80.retire(v.id, 'academy');
        out.push({ step: 'academy', eff: DS.game.v80.effects(), staff: DS.game.v80.staff().length, name: v.name });
        v = mk(3); G.v80.retire(v.id, 'coach');
        out.push({ step: 'coach', eff: DS.game.v80.effects(), staff: DS.game.v80.staff().length, name: v.name,
                   coaches: (S.v42.coaches || []).length });
        return out; }""")
    base = staff[0]['eff']; sc = staff[1]; ac = staff[2]; co = staff[3]
    chk(sc['staff'] == 1 and abs(sc['eff']['scoutDiscount'] - 0.05) < 1e-6, '수석 스카우터 전직 → 이적 비용 -5%', sc['eff'])
    chk(sc['eff']['c'] < base['c'], '스카우트 영입 비용 실제 할인', [base['c'], sc['eff']['c']])
    chk(ac['staff'] == 2 and ac['eff']['academyPot'] >= 2, '아카데미 감독 전직 → 유소년 잠재 +2', ac['eff'])
    chk(ac['eff']['academyGrowth'] > 1, '아카데미 감독 → 유소년 성장 EXP 배율', ac['eff']['academyGrowth'])
    chk(co['staff'] == 3 and co['coaches'] == 1, '전담 코치는 기존 코치 슬롯에도 등록', [co['staff'], co['coaches']])
    chk(co['eff']['youthPot'] >= base['youthPot'] + 2, '유소년 잠재 보너스 누적', [base['youthPot'], co['eff']['youthPot']])

    pg.evaluate("() => { DS.game.state().v42.sub = 'record'; DS.game.setTab('club'); }")
    pg.wait_for_timeout(600)
    card = pg.evaluate("""() => { const el = document.querySelector('#screen-club .vc-card');
        const f = [...document.querySelectorAll('#screen-club .card')].find(c => c.innerText.indexOf('구단 스태프') >= 0);
        return { has: !!f, text: f ? f.innerText.replace(/\\s+/g, ' ').slice(0, 220) : '',
                 rows: document.querySelectorAll('#screen-club .staff-row').length,
                 fire: document.querySelectorAll('#screen-club [data-act="stafffire"]').length }; }""")
    chk(card['has'] and card['rows'] >= 3, '클럽 > 기록·성장에 구단 스태프 카드(3명)', [card['has'], card['rows']])
    chk('수석 스카우터' in card['text'] and '아카데미 감독' in card['text'], '직책·누적 효과 표시', card['text'][:120])
    chk(card['fire'] >= 2, '스카우터·아카데미 감독 해임 버튼', card['fire'])
    pg.screenshot(path=os.path.join(SHOT, 'v80-club-staff-844x390.png'))

    # 고별전 없이 은퇴 → 팬/명성 보상
    plain = pg.evaluate("""() => { const S = DS.game.state();
        const p = S.squad.filter(x => x.pos !== 'GK' && x.age < 40)[1]; p.age = 34; p.years = 7;
        const b = { fans: S.fans, rep: S.v42.rep };
        DS.game.v80.retire(p.id, 'scout');
        return { b: b, a: { fans: S.fans, rep: S.v42.rep } }; }""")
    chk(plain['a']['fans'] >= plain['b']['fans'] + 200, '고별전 없이 은퇴 → 팬 +200', plain)
    chk(plain['a']['rep'] >= plain['b']['rep'] + 8, '고별전 없이 은퇴 → 명성 +8', plain)

    # 스카우터 2명 → 할인 10% (누적)
    cum = pg.evaluate("""() => { const S = DS.game.state(), r = DS.game.v80.effects();
        return { discount: r['scoutDiscount'], staff: DS.game.v80.staff().filter(x => x.role === 'scout').length }; }""")
    chk(cum['discount'] >= 0.10, '스카우터 누적 → 할인 10%', cum)


# ─────────────────────────── layout (전 탭 빈 공간) ───────────────────────────
MEASURE = """() => {
  const scr = document.querySelector('.screen.on');
  if (!scr) { return { holes: [], w: 0 }; }
  const kids = [...scr.children].filter(el => el.getBoundingClientRect().height > 4);
  const R = kids.map(el => { const r = el.getBoundingClientRect();
    return { tag: (el.className || '').toString().split(' ').slice(0, 2).join('.'),
             t: Math.round(r.top), b: Math.round(r.bottom), l: Math.round(r.left), rr: Math.round(r.right),
             h: Math.round(r.height), w: Math.round(r.width) }; });
  R.sort((a, b) => a.t - b.t);
  const bands = [];
  R.forEach(r => { let band = bands.find(b => Math.abs(b.t - r.t) <= 6); if (!band) { band = { t: r.t, items: [] }; bands.push(band); } band.items.push(r); });
  const w = scr.clientWidth;
  const holes = bands.map(b => {
    const used = b.items.reduce((s, i) => s + i.w, 0);
    const maxH = Math.max.apply(null, b.items.map(i => i.h));
    const hole = b.items.reduce((s, i) => s + Math.max(0, maxH - i.h) * i.w, 0);
    return { top: b.t, n: b.items.length, used: used, w: w, gap: Math.max(0, w - used), hole: Math.round(hole),
             items: b.items.map(i => i.tag + ':' + i.h) };
  }).filter(b => b.gap > 12 || b.hole > 8000);
  return { holes: holes, w: w, rows: R.length };
}"""


def check_layout(pg):
    print('\n== layout: 전 탭 빈 공간 0 (844×390 · 915×412) ==', flush=True)
    views = [('home', None), ('smatch', None), ('squad', None), ('club', 'team'), ('club', 'youth'), ('club', 'record'), ('shop', None)]
    for w, h in ((844, 390), (915, 412)):
        pg.set_viewport_size({'width': w, 'height': h})
        fresh(pg)
        pg.evaluate("() => { const G = DS.game; for (let i = 0; i < 6; i++) { G.simRound(); } G.renderAll(); }")
        total = 0
        for tab, sub in views:
            pg.evaluate("(t) => DS.game.setTab(t)", tab)
            if sub:
                pg.evaluate("(s) => DS.game.viewClub(s)", sub)
            pg.wait_for_timeout(430)
            g = pg.evaluate(MEASURE)
            name = tab + (('/' + sub) if sub else '')
            chk(len(g['holes']) == 0, '%dx%d %s 빈 공간 0' % (w, h, name), g['holes'][:3])
            total += len(g['holes'])
        pg.screenshot(path=os.path.join(SHOT, 'v80-layout-%dx%d.png' % (w, h)))
        chk(total == 0, '%dx%d 전 탭 빈 공간 합계 0' % (w, h), total)
    pg.set_viewport_size({'width': 844, 'height': 390})
    # 클럽 3서브탭 대표 스크린샷
    fresh(pg)
    pg.evaluate("() => { const G = DS.game; for (let i = 0; i < 4; i++) { G.simRound(); } G.renderAll(); }")
    for sub in ('team', 'youth', 'record'):
        pg.evaluate("(s) => { DS.game.setTab('club'); DS.game.viewClub(s); }", sub)
        pg.wait_for_timeout(520)
        pg.screenshot(path=os.path.join(SHOT, 'v80-club-%s-844x390.png' % sub))


# ─────────────────────────── regress ───────────────────────────
def check_regress():
    print('\n== regress: v79 회귀(v79_check.py auto) ==', flush=True)
    r = subprocess.run([sys.executable, os.path.join(REPO, 'scripts/v79_check.py'),
                        'cup', 'sched', 'admin', 'nat', 'apt', 'form'],
                       cwd=REPO, capture_output=True, text=True, timeout=900,
                       env=dict(os.environ, PORT=os.environ.get('RPORT', '8874')))
    out = r.stdout
    fails = [ln for ln in out.splitlines() if ln.startswith('FAIL')]
    passes = [ln for ln in out.splitlines() if ln.startswith('PASS')]
    print('\n'.join(out.splitlines()[-12:]))
    chk(len(fails) == 0, 'v79 회귀 FAIL 0', fails[:6])
    chk(len(passes) >= 55, 'v79 회귀 PASS 55건 이상', len(passes))


# ─────────────────────────── live ───────────────────────────
def check_live(pg):
    print('\n== live: 라이브 배포 확인 ==', flush=True)
    live = 'https://hojin8811-dev.github.io/Dot-soccer/'
    import urllib.request
    ver = urllib.request.urlopen(live + 'index.html', timeout=20).read().decode('utf-8')
    chk('v=80&b=83' in ver, '라이브 index.html v=80&b=83', re.findall(r'v=80&b=83', ver)[:1])
    for f in ('js/game.js', 'js/data.js', 'js/pvp.js', 'js/match.js', 'css/style.css', 'sw.js'):
        a = urllib.request.urlopen(live + f + '?v=80&b=83', timeout=30).read()
        b = open(os.path.join(REPO, f), 'rb').read()
        chk(hashlib.md5(a).hexdigest() == hashlib.md5(b).hexdigest(), '라이브 md5 일치 — ' + f, [len(a), len(b)])
    pg.goto(live + Q + '&notitle=1', wait_until='load')
    pg.wait_for_timeout(3200)
    st = pg.evaluate("() => ({ver: (document.querySelector('title')||{}).innerText || '', ds: !!window.DS && !!DS.game})")
    chk(st['ds'] and 'v80' in st['ver'], '라이브 로드 · v80 타이틀', st)
    pg.evaluate("() => { const S = DS.game.state(); S.tut = {done:true,step:0,runs:1}; DS.game.save(); DS.game.setTab('smatch'); }")
    pg.wait_for_timeout(600)
    s4 = pg.evaluate("() => { const b = [...document.querySelectorAll('#screen-smatch .match-card')].map(x => x.innerText.split('\\n')[0]); return b; }")
    chk(any('S4' in b for b in s4), '라이브 S매치에 S4 표시', s4)
    pg.screenshot(path=os.path.join(SHOT, 'v80-live-smatch-844x390.png'))


def main():
    modes = MODES[:] if MODES != ['auto'] else ['ver', 'smatch', 'match', 'vet', 'retire', 'layout']
    srv = None
    if not LIVE:
        srv = subprocess.Popen([sys.executable, '-m', 'http.server', str(PORT), '--bind', '127.0.0.1'],
                               cwd=REPO, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        time.sleep(1.0)
    try:
        if 'ver' in modes:
            check_ver()
        if 'regress' in modes:
            check_regress()
        with sync_playwright() as p:
            br = p.chromium.launch()
            pg = br.new_page(viewport={'width': 844, 'height': 390}, device_scale_factor=1, is_mobile=True, has_touch=True)
            hook(pg, ERRS)
            if 'smatch' in modes:
                check_smatch(pg)
            if 'match' in modes:
                check_match(pg)
            if 'vet' in modes:
                check_vet(pg)
            if 'retire' in modes:
                check_retire(pg)
            if 'layout' in modes:
                check_layout(pg)
            if 'live' in modes:
                check_live(pg)
            br.close()
    finally:
        if srv:
            srv.terminate()
    print('\n== 오류 로그 ==', flush=True)
    chk(len(ERRS) == 0, '콘솔/페이지/HTTP 오류 0', ERRS[:5])
    fails = [r for r in RES if not r[0]]
    print('\n===== v80 CHECK: %d/%d PASS =====' % (len(RES) - len(fails), len(RES)), flush=True)
    if fails:
        for f in fails:
            print('  FAIL:', f[1], '|', f[2][:180])
        sys.exit(1)


if __name__ == '__main__':
    main()
