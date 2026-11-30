#!/usr/bin/env python3
"""v51 검증 — 1군 포지션 변경(5,000원).

사용:
  python3 scripts/v51_check.py [출력폴더] [all|pay|gk|poor|layout|regress|live]
  URL=https://hojin8811-dev.github.io/Dot-soccer/?v=51&b=53 python3 scripts/v51_check.py [출력폴더] live

  · pay    : 1군 선수 상세 → 칩 선택 → 5,000원 차감 · p.pos · 적성(신 9 / 구 7+) · 롤·타입·스탯·이력·토스트
  · gk     : GK → 필드, 필드 → GK 전환 허용
  · poor   : 금화 5,000 미만이면 버튼 잠금 + 강제 호출도 차단(자금·포지션 불변)
  · layout : 844×390 가로 · 390×844 세로에서 칩 줄바꿈·가로 넘침 0 · 버튼 터치 크기 · 스크린샷
  · regress: 홈/마이팀/클럽/이적시장 렌더 · 1경기 완주 · 세이브 재로드(포지션·이력 유지)
  · live   : 라이브 자산 md5 · sw 캐시 이름 · 라이브에서 포지션 변경 실동작
"""
import hashlib, os, subprocess, sys, time, urllib.parse, urllib.request

os.environ.setdefault('PLAYWRIGHT_BROWSERS_PATH', '/workspace/.cache/ms-playwright')
os.environ['LD_LIBRARY_PATH'] = ('/workspace/.cache/syslibs/usr/lib/x86_64-linux-gnu:'
                                 '/workspace/.cache/syslibs/lib/x86_64-linux-gnu:'
                                 + os.environ.get('LD_LIBRARY_PATH', ''))
from playwright.sync_api import sync_playwright

ROOT = '/workspace/dot-soccer-v42'
CHROME = '/workspace/.cache/ms-playwright/chromium-1255/chrome-linux64/chrome'
PORT = int(os.environ.get('PORT') or (8300 + (os.getpid() % 500)))
OUT = sys.argv[1] if len(sys.argv) > 1 else f'{ROOT}/preview/v51'
MODE = sys.argv[2] if len(sys.argv) > 2 else 'all'
os.makedirs(OUT, exist_ok=True)
LIVE = os.environ.get('URL')
BASE = LIVE or f'http://127.0.0.1:{PORT}/index.html?v=51&b=53'
TAG = 'v51-live' if LIVE else 'v51'
PAGES = ['index.html', 'js/data.js', 'js/pvp.js', 'js/match.js', 'js/bgm.js', 'js/game.js', 'css/style.css', 'sw.js']
COST = 5000

srv = None
if not LIVE:
    srv = subprocess.Popen([sys.executable, '-m', 'http.server', str(PORT), '--bind', '127.0.0.1'], cwd=ROOT,
                           stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    time.sleep(1.2)

RESULTS = []


def ok(name, cond, detail=''):
    RESULTS.append((bool(cond), name, detail))
    print(('PASS ' if cond else 'FAIL ') + name + (' — ' + str(detail) if detail != '' else ''))


def shot(pg, name):
    pg.screenshot(path=f'{OUT}/{name}.png')


def goto(pg):
    pg.goto(BASE, wait_until='networkidle')
    time.sleep(0.8)


def fresh(pg):
    goto(pg)
    pg.evaluate("localStorage.clear()")
    goto(pg)
    pg.evaluate("() => { const S = DS.game.state(); S.tut = { done: true, step: 0, runs: 1 }; DS.game.save(); }")


def wait_until(pg, expr, timeout=120, step=0.4):
    t0 = time.time()
    while time.time() - t0 < timeout:
        v = pg.evaluate(expr)
        if v:
            return v
        time.sleep(step)
    return None


def no_overflow(pg, sel='html'):
    return pg.evaluate("""(sel) => {
        const e = document.querySelector(sel) || document.documentElement;
        return { x: e.scrollWidth, w: window.innerWidth, over: e.scrollWidth > window.innerWidth + 1 }; }""", sel)


def md5_local(rel):
    with open(os.path.join(ROOT, rel), 'rb') as f:
        return hashlib.md5(f.read()).hexdigest()


def md5_live(base, rel):
    req = urllib.request.Request(f'{base.rstrip("/")}/{rel}', headers={'Cache-Control': 'no-cache'})
    with urllib.request.urlopen(req, timeout=25) as r:
        return hashlib.md5(r.read()).hexdigest()


OPEN_JS = """
(args) => {
  const S = DS.game.state();
  const want = args.want;
  let p = null;
  if (want === 'gk') { p = S.squad.filter(q => q.pos === 'GK')[args.idx || 0]; }
  else if (want === 'field') { p = S.squad.filter(q => q.pos !== 'GK')[args.idx || 0]; }
  else { p = S.squad[args.idx || 0]; }
  if (!p) { return null; }
  DS.game.playerModal(p);
  return { id: p.id, name: p.name, pos: p.pos, ovr: DS.ratingOf(p),
           apt: Object.assign({}, p.apt), role: p.role, playType: p.playType,
           money: S.money, inSquad: S.squad.indexOf(p) >= 0 };
}
"""

PC_JS = """
() => {
  const b = document.querySelector('#modal .sheet-body'), box = document.querySelector('.pc-box');
  const chips = [...document.querySelectorAll('.pc-chip')];
  const btn = document.getElementById('pc-go'), note = document.getElementById('pc-note');
  const rows = {};
  chips.forEach(c => { const t = Math.round(c.getBoundingClientRect().top); rows[t] = (rows[t] || 0) + 1; });
  const bb = box ? box.getBoundingClientRect() : null, br = btn ? btn.getBoundingClientRect() : null;
  return {
    has: !!box, n: chips.length,
    codes: chips.map(c => c.getAttribute('data-pos')),
    labels: chips.map(c => c.innerText.replace(/\\n/g, ' ').trim()),
    on: chips.filter(c => c.classList.contains('on')).map(c => c.getAttribute('data-pos')),
    cur: chips.filter(c => c.classList.contains('cur')).map(c => c.getAttribute('data-pos')),
    note: note ? note.innerText : null,
    btn: btn ? btn.innerText : null,
    disabled: btn ? btn.hasAttribute('disabled') : null,
    btnH: br ? Math.round(br.height) : 0, btnW: br ? Math.round(br.width) : 0,
    boxW: bb ? Math.round(bb.width) : 0,
    rows: Object.keys(rows).sort((a, b) => a - b).map(k => rows[k]),
    overX: box ? box.scrollWidth > box.clientWidth + 1 : null,
    bodyOverX: b ? b.scrollWidth > b.clientWidth + 1 : null,
    bodyScroll: b ? Math.round(b.scrollTop) : 0,
    clientW: b ? Math.round(b.clientWidth) : 0,
    fontOk: chips.length ? parseFloat(getComputedStyle(chips[0].querySelector('b')).fontSize) : 0
  };
}
"""


def open_player(pg, want='field', idx=0):
    return pg.evaluate(OPEN_JS, {'want': want, 'idx': idx})


def scroll_to_pc(pg, gap=62):
    return pg.evaluate("""(gap) => {
        const b = document.querySelector('#modal .sheet-body'), box = document.querySelector('.pc-box');
        if (!b || !box) { return 0; }
        b.scrollTop += (box.getBoundingClientRect().top - b.getBoundingClientRect().top) - gap;
        return Math.round(b.scrollTop);
    }""", gap)


def pick(pg, pos):
    """칩을 실제 클릭(문서 위임 리스너 → onAction)으로 고른다."""
    return pg.evaluate("""(pos) => {
        const c = [...document.querySelectorAll('.pc-chip')].find(e => e.getAttribute('data-pos') === pos);
        if (!c) { return false; }
        c.click(); return true;
    }""", pos)


def pc_info(pg):
    return pg.evaluate(PC_JS)


def state_of(pg, pid):
    return pg.evaluate("""(id) => {
        const S = DS.game.state();
        const p = S.squad.find(q => q.id === id);
        if (!p) { return null; }
        return { pos: p.pos, apt: Object.assign({}, p.apt), role: p.role, playType: p.playType,
                 stats: p.stats, money: S.money, posLog: p.posLog || [],
                 ovr: DS.ratingOf(p), statSheet: DS.statSheet(p), ptCalc: DS.playTypeFor(p),
                 roleOk: !p.role ? true : (DS.rolesFor(p.pos) || []).some(r => r.key === p.role),
                 toast: (document.getElementById('toast') || {}).textContent || '' };
    }""", pid)


def set_money(pg, v):
    return pg.evaluate("""(v) => { const S = DS.game.state(); S.money = v; DS.game.save(); return S.money; }""", v)


def run_pay(pg):
    fresh(pg)
    info = open_player(pg, 'field', 0)
    ok('pay · 1군 선수 상세 모달 진입', bool(info), info and (info['name'] + ' ' + info['pos']))
    scroll_to_pc(pg)
    pc = pc_info(pg)
    ok('pay · 포지션 변경 섹션 표시', pc['has'], '칩 %d개 / 버튼 "%s"' % (pc['n'], pc['btn']))
    ok('pay · 13종 포지션 칩', pc['n'] == 13 and pc['codes'] == ['GK', 'CB', 'LB', 'RB', 'LWB', 'RWB', 'DM', 'CM', 'AM',
                                                                'LWF', 'RWF', 'CF', 'ST'], pc['codes'])
    ok('pay · 현재 포지션 1개 표시', pc['cur'] == [info['pos']], pc['cur'])
    ok('pay · 처음엔 확인 버튼 잠금(지금 포지션)', pc['disabled'] and '지금 포지션' in (pc['btn'] or ''), pc['btn'])
    newpos = 'ST' if info['pos'] != 'ST' else 'CB'
    pick(pg, newpos)
    pc = pc_info(pg)
    ok('pay · 칩 선택 시 선택 표시', pc['on'] == [newpos], pc['on'])
    ok('pay · 예상 OVR·가중치 안내 문구', ('OVR' in (pc['note'] or '')) and ('가중치' in (pc['note'] or '')), pc['note'])
    ok('pay · 확인 버튼 활성 + 5,000원 표기', (not pc['disabled']) and ('5,000' in (pc['btn'] or '')), pc['btn'])
    shot(pg, f'{TAG}-pick-{newpos}-844x390')
    before = state_of(pg, info['id'])
    pg.evaluate("() => document.getElementById('pc-go').click()")
    time.sleep(0.5)
    after = state_of(pg, info['id'])
    ok('pay · 5,000원 차감', after['money'] == before['money'] - COST, '%d → %d' % (before['money'], after['money']))
    ok('pay · 포지션 변경', after['pos'] == newpos, '%s → %s' % (info['pos'], after['pos']))
    ok('pay · 새 포지션 적성 9', after['apt'].get(newpos) == 9, after['apt'].get(newpos))
    ok('pay · 기존 포지션 적성 7 이상 유지', (after['apt'].get(info['pos']) or 0) >= 7,
       '%s=%s (전 %s)' % (info['pos'], after['apt'].get(info['pos']), before['apt'].get(info['pos'])))
    ok('pay · 롤이 새 포지션에 맞음', after['roleOk'], 'role=%s pos=%s' % (after['role'], after['pos']))
    ok('pay · 플레이 타입 재계산', after['playType'] == after['ptCalc'], after['playType'])
    ok('pay · 세부 능력치 재계산', after['stats'] == after['statSheet'], after['stats'])
    ok('pay · 성장 이력에 포지션 변경 기록', bool(after['posLog']) and after['posLog'][0]['to'] == newpos,
       after['posLog'][:1])
    ok('pay · 토스트 안내', ('포지션 변경' in after['toast']) and ('-5,000원' in after['toast']), after['toast'])
    time.sleep(0.15)
    pc = pc_info(pg)
    ok('pay · 모달 즉시 갱신(새 포지션이 현재)', pc['cur'] == [newpos] and pc['disabled'], '현재 %s / %s' % (pc['cur'], pc['btn']))
    scroll_to_pc(pg)
    shot(pg, f'{TAG}-after-844x390')
    return info, after


def run_gk(pg):
    fresh(pg)
    set_money(pg, 20000)
    gk = open_player(pg, 'gk', 0)
    ok('gk · GK 선수 모달', gk and gk['pos'] == 'GK', gk and gk['name'])
    scroll_to_pc(pg)
    pick(pg, 'ST')
    g = pc_info(pg)
    ok('gk · GK → ST 선택 가능', g['on'] == ['ST'] and not g['disabled'], g['btn'])
    pg.evaluate("() => document.getElementById('pc-go').click()")
    time.sleep(0.45)
    a = state_of(pg, gk['id'])
    ok('gk · GK → ST 전환 완료', a['pos'] == 'ST' and a['apt'].get('ST') == 9 and (a['apt'].get('GK') or 0) >= 7,
       '%s apt.ST=%s apt.GK=%s role=%s' % (a['pos'], a['apt'].get('ST'), a['apt'].get('GK'), a['role']))
    pg.evaluate("() => DS.game.closeModal()")
    # 롤이 있는 선수를 GK 로 바꾸면 새 포지션 롤(스위퍼 키퍼)로 갈아타야 한다
    pg.evaluate("""() => { const S = DS.game.state();
        const p = S.squad.find(q => q.pos !== 'GK' && q.pos !== 'ST');
        p.pos = 'ST'; p.role = 'poacher'; DS.game.save(); return p.id; }""")
    rol = pg.evaluate("""() => { const S = DS.game.state();
        const p = S.squad.find(q => q.role === 'poacher');
        DS.game.posChange(p.id, 'GK');
        return { id: p.id, pos: p.pos, role: p.role, roleOk: (DS.rolesFor(p.pos) || []).some(r => r.key === p.role) }; }""")
    time.sleep(0.3)
    ok('gk · 롤 재할당(Poacher → GK 는 스위퍼 키퍼)', rol['role'] == 'sweeper' and rol['roleOk'], rol)
    pg.evaluate("() => DS.game.closeModal()")
    fld = open_player(pg, 'field', 0)
    scroll_to_pc(pg)
    pick(pg, 'GK')
    g2 = pc_info(pg)
    ok('gk · 필드 → GK 선택 가능', g2['on'] == ['GK'] and not g2['disabled'], g2['btn'])
    pg.evaluate("() => document.getElementById('pc-go').click()")
    time.sleep(0.45)
    b = state_of(pg, fld['id'])
    ok('gk · 필드 → GK 전환 완료', b['pos'] == 'GK' and b['apt'].get('GK') == 9 and b['roleOk'],
       '%s → %s apt.GK=%s role=%s' % (fld['pos'], b['pos'], b['apt'].get('GK'), b['role']))
    shot(pg, f'{TAG}-gk-field-to-gk-844x390')


def run_poor(pg):
    fresh(pg)
    set_money(pg, 1200)
    info = open_player(pg, 'field', 1)
    scroll_to_pc(pg)
    newpos = 'CB' if info['pos'] != 'CB' else 'DM'
    pick(pg, newpos)
    pc = pc_info(pg)
    ok('poor · 보유 < 5,000 → 버튼 잠금', pc['disabled'], pc['btn'])
    ok('poor · 금화 부족 안내', '부족' in (pc['note'] or '') and '5,000' in (pc['note'] or ''), pc['note'])
    shot(pg, f'{TAG}-poor-844x390')
    pg.evaluate("() => DS.game.posChange('%s', '%s')" % (info['id'], newpos))
    time.sleep(0.3)
    a = state_of(pg, info['id'])
    ok('poor · 강제 호출도 차단(자금 불변)', a['money'] == 1200, a['money'])
    ok('poor · 포지션 불변', a['pos'] == info['pos'], a['pos'])
    ok('poor · 토스트로 부족 안내', '금화가 부족' in (a['toast'] or ''), a['toast'])
    set_money(pg, 12000)


def run_layout(pg):
    fresh(pg)
    set_money(pg, 12000)
    # 가로 844×390
    info = open_player(pg, 'field', 2)
    scroll_to_pc(pg)
    pc = pc_info(pg)
    ok('layout · 844×390 칩 가로 넘침 0', pc['overX'] is False and pc['bodyOverX'] is False,
       'box=%s body=%s' % (pc['overX'], pc['bodyOverX']))
    ok('layout · 844×390 칩 2~3줄에 정리(행 분포)', 2 <= len(pc['rows']) <= 4, pc['rows'])
    ok('layout · 844×390 확인 버튼 터치 높이 36 이상', pc['btnH'] >= 36, '%dpx / 폭 %d' % (pc['btnH'], pc['btnW']))
    ok('layout · 844×390 칩 글자 크기 10px 이상', pc['fontOk'] >= 10, pc['fontOk'])
    ov = no_overflow(pg)
    ok('layout · 844×390 화면 가로 넘침 0', not ov['over'], ov)
    shot(pg, f'{TAG}-modal-844x390')
    pick(pg, 'AM' if info['pos'] != 'AM' else 'ST')
    shot(pg, f'{TAG}-modal-pick-844x390')
    # 세로 390×844 — 회전 안내가 우선이지만, 모달 자체도 390 폭에서 넘치지 않아야 한다
    pg.set_viewport_size({'width': 390, 'height': 844})
    time.sleep(0.5)
    rot = pg.evaluate("() => ({ rot: document.body.classList.contains('rot'), vis: getComputedStyle(document.getElementById('rotate')).display })")
    ok('layout · 390×844 회전 안내 표시', rot['rot'] and rot['vis'] != 'none', rot)
    shot(pg, f'{TAG}-rotate-390x844')
    pg.evaluate("() => { document.body.classList.remove('rot'); }")
    time.sleep(0.25)
    pg.evaluate("() => { const S = DS.game.state(); DS.game.playerModal(S.squad.find(q => q.pos !== 'GK')); }")
    scroll_to_pc(pg)
    pc = pc_info(pg)
    ok('layout · 390×844 칩 3~4줄로 접힘', 3 <= len(pc['rows']) <= 5, pc['rows'])
    ok('layout · 390×844 확인 버튼 터치 높이 36 이상', pc['btnH'] >= 36, '%dpx / 폭 %d' % (pc['btnH'], pc['btnW']))
    ok('layout · 390×844 포지션 섹션 가로 넘침 0', pc['overX'] is False, 'box=%s' % (pc['overX'],))
    shot(pg, f'{TAG}-modal-pick-390x844')
    # 세로 모달 본문에는 v50부터 있던 pd-hero·aw-box 10px 넘침이 있다(회전 전용 화면).
    # v51 섹션이 넘침을 더 만들지 않는지: 섹션을 빼고 재어 비교한다.
    add = pg.evaluate("""() => {
        const b = document.querySelector('#modal .sheet-body'), box = document.querySelector('.pc-box');
        if (!b || !box) { return null; }
        const withBox = b.scrollWidth, boxW = Math.round(box.getBoundingClientRect().width);
        box.remove();
        const without = b.scrollWidth;
        return { withBox, without, boxW, clientW: b.clientWidth };
    }""")
    ok('layout · 390×844 v51 섹션이 넘침을 늘리지 않음', add and add['withBox'] <= add['without'] and add['boxW'] <= add['clientW'],
       add)
    ov2 = no_overflow(pg)
    ok('layout · 390×844 화면 가로 넘침 0', not ov2['over'], ov2)
    shot(pg, f'{TAG}-modal-390x844')
    pg.evaluate("() => { document.body.classList.add('rot'); }")
    pg.set_viewport_size({'width': 844, 'height': 390})


def run_regress(pg):
    fresh(pg)
    set_money(pg, 20000)
    # 1) 포지션 변경 후 세이브 재로드
    info = open_player(pg, 'field', 3)
    newpos = 'LWF' if info['pos'] != 'LWF' else 'RWF'
    pg.evaluate("() => DS.game.posChange('%s', '%s')" % (info['id'], newpos))
    time.sleep(0.3)
    money = pg.evaluate("() => DS.game.state().money")
    goto(pg)
    time.sleep(0.4)
    a = state_of(pg, info['id'])
    ok('regress · 세이브 재로드 후 포지션 유지', a['pos'] == newpos, a['pos'])
    ok('regress · 세이브 재로드 후 적성·이력 유지', a['apt'].get(newpos) == 9 and bool(a['posLog']),
       'apt=%s log=%s' % (a['apt'].get(newpos), a['posLog'][:1]))
    ok('regress · 세이브 재로드 후 자금 유지', a['money'] == money, a['money'])
    # 2) 탭 렌더
    for tab in ('home', 'squad', 'club', 'shop'):
        pg.evaluate("(t) => DS.game.setTab(t)", tab)
        time.sleep(0.35)
        h = pg.evaluate("(t) => { const e = document.getElementById('screen-' + t); return e ? e.innerHTML.length : 0; }", tab)
        ov = no_overflow(pg)
        ok(f'regress · {tab} 탭 렌더·가로 넘침 0', h > 500 and not ov['over'], 'html=%d over=%s' % (h, ov['over']))
    pg.evaluate("() => DS.game.setTab('home')")
    time.sleep(0.3)
    shot(pg, f'{TAG}-home-844x390')
    # 3) 1경기 완주 (포지션이 바뀐 스쿼드로 엔진이 그대로 도는지)
    pg.evaluate("() => { const S = DS.game.state(); S.condition = 88; S.morale = 66; DS.game.save(); DS.game.setTab('home'); }")
    time.sleep(0.3)
    pg.evaluate("""() => { const b = document.querySelector('#screen-home [data-act=\\"kickoff\\"]');
        if (b) { b.click(); return true; } const c = document.getElementById('m-kick');
        if (c) { c.click(); return true; } return false; }""")
    started = wait_until(pg, "() => !!(DS.Match && DS.Match.running)", timeout=25)
    ok('regress · 경기 시작', bool(started))
    if started:
        pg.evaluate("() => { DS.Match.setSpeed(3); DS.Match.setAuto(true); }")
        time.sleep(1.0)
        ht = wait_until(pg, "() => (DS.Match && DS.Match.halftime) ? { clock: Math.round(DS.Match.clock) } : null", timeout=120, step=0.6)
        ok('regress · 하프타임 도달', ht is not None, ht)
        if ht:
            pg.evaluate("() => { const b = document.querySelector('[data-act=\"advstart\"]'); if (b) { b.click(); } else { DS.Match.resume(); } }")
            time.sleep(1.0)
        ended = wait_until(pg, "() => (DS.Match && DS.Match.phase === 'ended') ? { clock: Math.round(DS.Match.clock), score: DS.Match.homeScore + ':' + DS.Match.awayScore } : null", timeout=150, step=1.0)
        ok('regress · 90분 완주(×3)', ended is not None and ended['clock'] == 90, ended or 'timeout')
        rep = pg.evaluate("() => { const S = DS.game.state(); return { played: S.round, last: S.lastResult ? (S.lastResult.homeScore + ':' + S.lastResult.awayScore) : null }; }")
        ok('regress · 결과 기록(라운드 진행)', (rep['played'] or 0) >= 1, rep)
        shot(pg, f'{TAG}-match-report-844x390')


def run_tip(pg):
    """v51 ① — 전술 팁이 실제 점수 차를 말하는지 (0:3 인데 '한 점 차' 버그)."""
    fresh(pg)
    pg.evaluate("() => { const S = DS.game.state(); S.condition = 88; S.morale = 66; S.tut = { done: true, step: 0, runs: 1 }; DS.game.save(); DS.game.setTab('home'); }")
    time.sleep(0.4)
    pg.evaluate("""() => { const b = document.querySelector('#screen-home [data-act="kickoff"]'); if (b) { b.click(); } }""")
    started = wait_until(pg, "() => !!(DS.Match && DS.Match.running)", timeout=25)
    ok('tip · 경기 시작', bool(started))
    if not started:
        return
    pg.evaluate("() => { try { DS.Match.setSpeed(1); } catch (e) {} }")

    def tip(score):
        return pg.evaluate("""(sc) => {
            DS.Match.homeScore = sc[0]; DS.Match.awayScore = sc[1];
            DS.Match.tipReset();
            return DS.Match.tipFor('half');
        }""", score)

    t03 = tip([0, 3])
    ok('tip · 0:3 이면 "3점 뒤지는 중"', t03 and t03['tag'] == '3점 뒤지는 중', t03)
    ok('tip · 0:3 문구에 "한 점" 없음', t03 and '한 점' not in (t03['body'] or ''), t03 and t03['body'])
    late = pg.evaluate("() => DS.Match.tipFor('late')")
    ok('tip · 0:3 후반 팁 "아직 3점 차"', late and ('3점 차' in (late['body'] or '')) and ('한 점' not in (late['body'] or '')), late and late['body'])
    t01 = tip([0, 1])
    ok('tip · 0:1 은 "한 점 뒤지는 중"', t01 and t01['tag'] == '한 점 뒤지는 중', t01 and t01['tag'])
    t02 = tip([0, 2])
    ok('tip · 0:2 는 "2점 뒤지는 중"', t02 and t02['tag'] == '2점 뒤지는 중', t02 and t02['tag'])
    t41 = tip([4, 1])
    ok('tip · 4:1 은 "리드 지키는 중"', t41 and t41['tag'] == '리드 지키는 중', t41 and t41['tag'])
    t00 = tip([1, 1])
    ok('tip · 1:1 은 "팽팽한 승부"', t00 and t00['tag'] == '팽팽한 승부', t00 and t00['tag'])
    pg.evaluate("() => { try { DS.Match.stop(); } catch (e) {} DS.game.setTab('home'); }")
    time.sleep(0.4)


def run_facility(pg):
    """v51 ② — 시설 건설/증축은 확인 모달을 거쳐야 자금이 빠진다."""
    fresh(pg)
    set_money(pg, 30000)
    pg.evaluate("() => { DS.game.setTab('club'); if (DS.game.viewClub) { DS.game.viewClub('house'); } }")
    time.sleep(0.6)
    info = pg.evaluate("""() => {
        const b = [...document.querySelectorAll('#screen-club [data-act="facility"]')].find(e => !e.hasAttribute('disabled'));
        if (!b) { return null; }
        const S = DS.game.state();
        return { k: b.getAttribute('data-k'), label: b.innerText.trim(), money: S.money, lv: S.facilities[b.getAttribute('data-k')] || 0 };
    }""")
    ok('facility · 클럽하우스 시설 버튼 있음', bool(info), info and (info['k'] + ' / ' + info['label']))
    if not info:
        return
    pg.evaluate("""(k) => {
        const b = [...document.querySelectorAll('#screen-club [data-act="facility"]')].find(e => e.getAttribute('data-k') === k);
        b.click();
    }""", info['k'])
    time.sleep(0.4)
    cf = pg.evaluate("""() => {
        const m = document.getElementById('modal');
        const S = DS.game.state();
        const btn = m ? m.querySelector('[data-act="facilitygo"]') : null;
        return { open: !!m && m.className.indexOf('on') >= 0, title: m ? (m.querySelector('.sheet-head b') || {}).innerText : '',
                 text: m ? (m.querySelector('.sheet-body') || {}).innerText : '',
                 money: S.money, lv: S.facilities['__K__'] || 0, goLabel: btn ? btn.innerText.trim() : null,
                 hasCancel: !!(m && m.querySelector('[data-act="closemodal"]')) };
    }""".replace('__K__', info['k']))
    ok('facility · 버튼 클릭 시 확인 모달이 먼저 뜬다', cf['open'], cf['title'])
    ok('facility · 확인 전에는 자금이 안 빠진다', cf['money'] == info['money'] and cf['lv'] == info['lv'],
       '%d → %d / Lv.%d' % (info['money'], cf['money'], cf['lv']))
    ok('facility · 모달에 시설 이름·목표 레벨·소요 자금·효과', ('시설' in (cf['title'] or '')) and ('Lv.' in (cf['text'] or ''))
       and ('소요 자금' in (cf['text'] or '')) and ('건설 효과' in (cf['text'] or '')), (cf['text'] or '')[:120].replace('\n', ' | '))
    ok('facility · 취소 버튼 있음', cf['hasCancel'], cf['goLabel'])
    shot(pg, f'{TAG}-facility-confirm-844x390')
    # 취소 → 아무 일도 없어야 한다
    pg.evaluate("() => { const b = document.querySelector('#modal [data-act=\"closemodal\"]'); if (b) b.click(); }")
    time.sleep(0.3)
    c1 = pg.evaluate("(k) => { const S = DS.game.state(); return { money: S.money, lv: S.facilities[k] || 0, open: document.getElementById('modal').className.indexOf('on') >= 0 }; }", info['k'])
    ok('facility · 취소하면 차감·건설 없음', c1['money'] == info['money'] and c1['lv'] == info['lv'], c1)
    # 다시 열고 확인 → 차감 + 레벨업
    pg.evaluate("""(k) => {
        const b = [...document.querySelectorAll('#screen-club [data-act="facility"]')].find(e => e.getAttribute('data-k') === k);
        b.click();
    }""", info['k'])
    time.sleep(0.35)
    cost = pg.evaluate("() => { const S = DS.game.state(); return S.money; }") - 0
    pg.evaluate("() => { const b = document.querySelector('#modal [data-act=\"facilitygo\"]'); if (b) b.click(); }")
    time.sleep(0.5)
    c2 = pg.evaluate("(k) => { const S = DS.game.state(); return { money: S.money, lv: S.facilities[k] || 0, toast: (document.getElementById('toast') || {}).textContent || '' }; }", info['k'])
    ok('facility · 확인 후 레벨 +1', c2['lv'] == info['lv'] + 1, 'Lv.%d → Lv.%d' % (info['lv'], c2['lv']))
    ok('facility · 확인 후 자금 차감', c2['money'] < cost, '%d → %d' % (cost, c2['money']))
    ok('facility · 완료 토스트', '건설 완료' in (c2['toast'] or '') or '강화 완료' in (c2['toast'] or '') or '마스터' in (c2['toast'] or ''), c2['toast'])
    shot(pg, f'{TAG}-club-after-844x390')


def run_live(pg):
    u = urllib.parse.urlsplit(LIVE)
    base = f'{u.scheme}://{u.netloc}{u.path.rsplit("/", 1)[0]}'
    for rel in PAGES:
        try:
            a, b = md5_local(rel), md5_live(base, rel + '?v=51&b=53')
            ok(f'live · md5 일치 {rel}', a == b, a[:8])
        except Exception as e:
            ok(f'live · md5 일치 {rel}', False, str(e)[:80])
    try:
        sw = urllib.request.urlopen(urllib.request.Request(base + '/sw.js', headers={'Cache-Control': 'no-cache'}), timeout=25).read().decode('utf-8')
        ok('live · sw 캐시 이름 v51', 'dot-soccer-v51-' in sw, sw.splitlines()[1][:60])
    except Exception as e:
        ok('live · sw 캐시 이름 v51', False, str(e)[:80])
    html = urllib.request.urlopen(urllib.request.Request(base + '/index.html', headers={'Cache-Control': 'no-cache'}), timeout=25).read().decode('utf-8')
    ok('live · index 캐시 버스터 v=51&b=53', 'v=51&b=53' in html and 'v=50' not in html, '')
    fresh(pg)
    set_money(pg, 20000)
    info = open_player(pg, 'field', 0)
    scroll_to_pc(pg)
    newpos = 'CF' if info['pos'] != 'CF' else 'CB'
    pick(pg, newpos)
    pc = pc_info(pg)
    ok('live · 라이브 모달에 포지션 변경 섹션', pc['has'] and pc['n'] == 13, '칩 %d' % pc['n'])
    shot(pg, f'{TAG}-modal-844x390')
    pg.evaluate("() => document.getElementById('pc-go').click()")
    time.sleep(0.5)
    a = state_of(pg, info['id'])
    ok('live · 라이브 실동작(포지션·적성·자금)', a['pos'] == newpos and a['apt'].get(newpos) == 9 and a['money'] == 15000,
       '%s → %s / %s / %s' % (info['pos'], a['pos'], a['apt'].get(newpos), a['money']))
    scroll_to_pc(pg)
    shot(pg, f'{TAG}-after-844x390')


ERRS, BAD = [], []
try:
    with sync_playwright() as pw:
        # 이 환경은 다른 작업과 스레드를 나눠 써서 간헐적으로 launch 가 실패한다 → 재시도
        b = None
        for attempt in range(1, 9):
            try:
                b = pw.chromium.launch(executable_path=CHROME, args=['--no-sandbox', '--disable-gpu', '--single-process', '--no-zygote',
                                                                     '--disable-features=IsolateOrigins,site-per-process',
                                                                     '--autoplay-policy=no-user-gesture-required'])
                break
            except Exception as e:
                print('launch retry %d/8 — %s' % (attempt, str(e).splitlines()[0]))
                time.sleep(8)
        if b is None:
            raise SystemExit('chromium launch failed 8 times')
        ctx = b.new_context(viewport={'width': 844, 'height': 390}, device_scale_factor=2)
        pg = ctx.new_page()
        pg.on('pageerror', lambda e: ERRS.append(str(e)[:300]))
        # 로컬 http.server 를 내리면서 뜨는 ServiceWorker 갱신 실패는 하네스 환경 잡음이라 뺀다
        pg.on('console', lambda m: ERRS.append('console:' + m.text[:200])
              if (m.type == 'error' and 'ServiceWorker' not in m.text) else None)
        pg.on('response', lambda r: BAD.append(str(r.status) + ' ' + r.url) if r.status >= 400 else None)

        if MODE == 'tip' or (MODE == 'all' and not LIVE):
            run_tip(pg)
        if MODE == 'facility' or (MODE == 'all' and not LIVE):
            run_facility(pg)
        if MODE in ('all', 'pay') or LIVE:
            run_pay(pg)
        if MODE in ('all', 'gk') and not LIVE:
            run_gk(pg)
        if MODE in ('all', 'poor') and not LIVE:
            run_poor(pg)
        if MODE in ('all', 'layout') and not LIVE:
            run_layout(pg)
        if MODE in ('all', 'regress') and not LIVE:
            run_regress(pg)
        if MODE == 'live' or (MODE == 'all' and LIVE):
            run_live(pg)

        ok('공통 · 콘솔 에러 0', not ERRS, ERRS[:3])
        ok('공통 · pageerror 0', not [e for e in ERRS if e.startswith('pageerror')], ERRS[:3])
        ok('공통 · 4xx/5xx 응답 0', not BAD, BAD[:3])
        b.close()
finally:
    if srv:
        srv.terminate()

npass = sum(1 for r in RESULTS if r[0])
print('\n=== %s : %d/%d PASS ===' % (TAG, npass, len(RESULTS)))
for good, name, detail in RESULTS:
    if not good:
        print('FAILED:', name, '—', detail)
sys.exit(0 if npass == len(RESULTS) else 1)
