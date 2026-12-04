#!/usr/bin/env python3
"""꼬마일레븐 FC v79 검수 — FA컵 시즌 통합 일정 · 대표팀 활약 리포트 · 관리자 모드/경기 스킵
                        + 포메이션 42종 전수(텍스트·좌표 겹침) + 적성 8 정합 + 빈 공간.

사용:
  python3 scripts/v79_check.py            # ver cup sched admin nat apt form layout  (로컬)
  python3 scripts/v79_check.py cup        # FA컵 자동 편입·복귀
  python3 scripts/v79_check.py sched      # 통합 일정표
  python3 scripts/v79_check.py admin      # 관리자 5터치 · 경기 스킵
  python3 scripts/v79_check.py nat        # 대표팀 활약·성장
  python3 scripts/v79_check.py apt        # 자리 적성 8 정합
  python3 scripts/v79_check.py form       # 포메이션 42종 전수
  python3 scripts/v79_check.py layout     # 3해상도·넘침·오류·빈 공간
  python3 scripts/v79_check.py live       # 배포 후 라이브 md5·동작
"""
import os, sys, json, re, time, subprocess, hashlib
os.environ.setdefault('PLAYWRIGHT_BROWSERS_PATH', '/workspace/.cache/ms-playwright')
LIBS = '/workspace/.cache/syslibs/usr/lib/x86_64-linux-gnu:/workspace/tmp/libroot/usr/lib/x86_64-linux-gnu'
os.environ['LD_LIBRARY_PATH'] = LIBS + (':' + os.environ['LD_LIBRARY_PATH'] if os.environ.get('LD_LIBRARY_PATH') else '')
from playwright.sync_api import sync_playwright  # noqa: E402

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PORT = int(os.environ.get('PORT', '8871'))
CHROME = os.environ.get('CHROME') or '/workspace/.cache/ms-playwright/chromium_headless_shell-1255/chrome-headless-shell-linux64/chrome-headless-shell'
MODES = sys.argv[1:] or ['auto']
LIVE = 'live' in MODES
SHOT = os.path.join(REPO, 'preview/v79')
os.makedirs(SHOT, exist_ok=True)
Q = '?v=79&b=82'
BASE = 'https://hojin8811-dev.github.io/Dot-soccer/' if LIVE else 'http://127.0.0.1:%d/' % PORT
RES, ERRS = [], []


def chk(ok, msg, extra=''):
    RES.append((bool(ok), msg, str(extra)))
    print(('PASS ' if ok else 'FAIL ') + msg + (('  [' + str(extra)[:260] + ']') if extra != '' else ''), flush=True)


def md5(rel):
    return hashlib.md5(open(os.path.join(REPO, rel), 'rb').read()).hexdigest()


def hook(pg, bucket):
    pg.on('console', lambda m: bucket.append('console: ' + m.text[:200]) if m.type == 'error' else None)
    pg.on('pageerror', lambda e: bucket.append('pageerror: ' + str(e)[:240]))
    pg.on('response', lambda r: bucket.append('http%d %s' % (r.status, r.url)) if r.status >= 400 else None)


def fresh(pg):
    pg.goto(BASE + Q + '&notitle=1', wait_until='load')
    pg.wait_for_timeout(1400 if not LIVE else 2600)
    pg.evaluate("""() => { localStorage.clear(); DS.game.defaultState();
        const S = DS.game.state(); S.tut = {done:true, step:0, runs:1};
        DS.game.save(); DS.game.renderAll(); DS.game.closeModal(); }""")
    pg.wait_for_timeout(220)



def wait_report(pg, ms=5000):
    """결과서(#modal.on .sheet-body)가 뜰 때까지 기다린다 — 스킵은 엔진 종료 뒤 420ms 후에 뜬다."""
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
    chk(ih.count('v=79&b=82') >= 10, 'index.html 캐시 버스터 v=79&b=82', ih.count('v=79&b=82'))
    chk('v=78&b=81' not in ih and 'v=78&b=81' not in sw and 'v=78&b=81' not in mf, 'v=78&b=81 잔재 0',
        (ih.count('v=78&b=81'), sw.count('v=78&b=81'), mf.count('v=78&b=81')))
    chk('dot-soccer-v79' in sw, 'sw 캐시 이름 v79', re.findall(r"dot-soccer-v[\w-]+", sw)[:1])
    chk('index.html?v=79&b=82' in mf, 'manifest start_url v79', re.findall(r'index\.html\?[^"]+', mf)[:1])
    chk('v79' in ih and 'FA컵' in ih, 'index.html 제목·설명 v79', 'v79' in ih)
    chk('<meta name="viewport"' in ih, 'viewport meta 유지', '')


# ─────────────────────────── cup ───────────────────────────
def check_cup(pg):
    print('\n== cup: FA컵이 홈 다음 경기·기본 킥오프로 자동 편입 ==', flush=True)
    fresh(pg)
    base = pg.evaluate("() => ({kind: DS.game.nextMatchKind(), round: DS.game.state().round})")
    chk(base['kind'] == 'league' and base['round'] == 0, '시즌 시작 — 다음 경기는 리그', base)

    pg.evaluate("() => { const G = DS.game; for (let i = 0; i < 6; i++) { G.simRound(); } G.renderAll(); }")
    pg.wait_for_timeout(260)
    st = pg.evaluate("""() => {
        const G = DS.game, S = G.state(), cn = G.cupNext();
        const hero = document.querySelector('.lb-hero');
        return { kind: G.nextMatchKind(), open: cn && cn.open, cupRound: cn && cn.round, gate: cn && cn.gate,
                 round: S.round, heroText: hero ? hero.innerText.replace(/\\n/g, ' ') : '',
                 kick: (document.querySelector('.lb-kickbtn') || {}).innerText || '',
                 cupBadge: !!document.querySelector('.lb-kick.cup') }; }""")
    chk(st['kind'] == 'cup' and st['open'], '리그 6R 완료 → 다음 경기가 FA컵 32강으로 자동 전환', st['kind'])
    chk('FA컵' in st['heroText'] and st['cupBadge'], '홈 히어로가 FA컵 카드', st['heroText'][:80])
    chk('FA컵 32강' in st['kick'], '기본 킥오프 버튼이 FA컵', st['kick'])
    pg.screenshot(path=os.path.join(SHOT, 'v79-home-facup-hero-844x390.png'))

    # 홈 킥오프 버튼 한 번으로 FA컵 시작
    pg.click('.lb-kickbtn')
    pg.wait_for_timeout(900)
    live = pg.evaluate("() => ({running: DS.Match.running, comp: (document.querySelector('.mt-comp')||{}).innerText})")
    chk(live['running'] and 'FA컵' in (live['comp'] or ''), '킥오프 한 번으로 FA컵 경기 시작', live)
    pg.screenshot(path=os.path.join(SHOT, 'v79-facup-live-844x390.png'))
    pg.evaluate("() => DS.Match.skipToEnd()")
    pg.wait_for_timeout(900)
    rep = pg.evaluate("""() => { const S = DS.game.state(), r = S.lastReport || {}, c = r.cup || {};
        return { kind: r.kind, label: r.roundLabel, round: S.round, won: c.won, gf: c.gf, ga: c.ga,
                 modal: document.getElementById('modal').className,
                 text: (document.querySelector('#modal .sheet-body') || {}).innerText || '',
                 cupState: S.cup.r, out: !!S.cup.out }; }""")
    chk(rep['kind'] == 'cup' and rep['label'] == 'FA컵 32강', 'FA컵 32강 결과서', rep['label'])
    chk('FA컵' in rep['text'] and ('승리' in rep['text'] or '패배' in rep['text']), '결과서에 FA컵 승/패 블록', rep['text'][:60].replace('\n', ' '))
    chk(rep['round'] == 6, 'FA컵 경기는 리그 라운드를 소모하지 않는다', rep['round'])
    chk(rep['cupState'] == 1 or (rep.get('out') and rep['cupState'] == 5),
        'FA컵 라운드 진행(승리 → 16강 대기 / 패배 → 탈락 결산)', [rep['cupState'], rep.get('out')])
    pg.screenshot(path=os.path.join(SHOT, 'v79-facup-result-844x390.png'))

    pg.click('#modal .sheet-head button.x')
    pg.wait_for_timeout(500)
    back = pg.evaluate("""() => ({kind: DS.game.nextMatchKind(), cur: DS.game.state().round,
        hero: (document.querySelector('.lb-hero') || {}).innerText.replace(/\\n/g, ' ').slice(0, 60)})""")
    chk(back['kind'] == 'league' and back['cur'] == 6, '결과서 닫으면 다음 리그 라운드(7R)로 복귀', back)
    chk('다음 경기' in back['hero'], '히어로가 다시 리그 경기', back['hero'])


# ─────────────────────────── sched ───────────────────────────
def check_sched(pg):
    print('\n== sched: 시즌 통합 일정표 ==', flush=True)
    fresh(pg)
    pg.evaluate("() => { const G = DS.game; for (let i = 0; i < 6; i++) { G.simRound(); } G.renderAll(); }")
    pg.wait_for_timeout(260)
    rows = pg.evaluate("() => DS.game.scheduleRows(8)")
    kinds = [r['kind'] for r in rows]
    chk('cup' in kinds and 'league' in kinds, '일정표에 리그·FA컵이 섞여 표시', kinds)
    cupRow = [r for r in rows if r['kind'] == 'cup'][0]
    chk(cupRow['cls'] == 'open' and cupRow['st'] == '지금', 'FA컵 32강이 "지금"으로 강조', cupRow)
    chk(any(r['kind'] == 'league' and r['st'] == '다음' for r in rows), '리그 7R은 대기로 표시',
        [r['title'] + ':' + r['st'] for r in rows if r['kind'] == 'league'][:3])
    dom = pg.evaluate("""() => { const el = document.querySelector('#home-schedule');
        return { has: !!el, text: el ? el.innerText.replace(/\\n/g, ' ') : '',
                 path: document.querySelectorAll('#home-schedule .cup-ch').length }; }""")
    chk(dom['has'], '공식전 탭에 통합 일정 카드', dom['has'])
    chk('FA컵' in dom['text'] and '리그' in dom['text'], '일정 카드에 FA컵·리그 문구', dom['text'][:90])
    chk(dom['path'] == 5, 'FA컵 5라운드 스트립(32강~결승) 함께 표시', dom['path'])
    pg.evaluate("() => { const el = document.querySelector('#home-schedule'); if (el) el.scrollIntoView({block: 'center'}); }")
    pg.wait_for_timeout(260)
    pg.screenshot(path=os.path.join(SHOT, 'v79-schedule-844x390.png'))
    # 컵 결과가 일정 흐름에 남는지
    pg.evaluate("() => DS.game.cupSim()")
    pg.wait_for_timeout(160)
    pg.evaluate("() => DS.game.renderAll()")
    pg.wait_for_timeout(220)
    rows2 = pg.evaluate("() => DS.game.scheduleRows(8)")
    played = [r for r in rows2 if r['kind'] == 'cup' and r['st'] in ('승', '패')]
    chk(bool(played), '치른 FA컵 결과(승/패)가 일정에 남는다', played[:1])


# ─────────────────────────── admin ───────────────────────────
def check_admin(pg):
    print('\n== admin: 관리자 모드(로고 5터치) · 경기 스킵 ==', flush=True)
    fresh(pg)
    off = pg.evaluate("() => ({on: DS.game.admin.on(), badge: !!document.querySelector('.tb-chip.admin')})")
    chk(off['on'] is False and not off['badge'], '기본 OFF · 배지 없음', off)
    for i in range(4):
        pg.click('.tb-club')
        pg.wait_for_timeout(90)
    chk(pg.evaluate("() => DS.game.admin.on()") is False, '4번 터치로는 켜지지 않는다', '')
    pg.click('.tb-club')
    pg.wait_for_timeout(360)
    on = pg.evaluate("""() => ({on: DS.game.admin.on(), badge: !!document.querySelector('.tb-chip.admin'),
        badgeText: (document.querySelector('.tb-chip.admin') || {}).innerText || '',
        skip: !!document.querySelector('.lb-adm'),
        skipVisible: (function () { const b = document.querySelector('.lb-adm'); return b ? getComputedStyle(b).display : 'none'; })()})""")
    chk(on['on'] is True and on['badge'], '로고 5터치 → 관리자 모드 ON + 헤더 배지', on)
    chk('관리자' in on['badgeText'], '배지 문구가 한국어 "관리자"', on['badgeText'])
    chk(on['skip'] and on['skipVisible'] != 'none', '홈 다음 경기 카드에 스킵 버튼', on['skipVisible'])
    pg.screenshot(path=os.path.join(SHOT, 'v79-admin-on-844x390.png'))

    # ① 리그 스킵 (홈 버튼)
    pg.evaluate("() => { const G = DS.game; for (let i = 0; i < 2; i++) { G.simRound(); } G.renderAll(); }")
    pg.wait_for_timeout(200)
    r0 = pg.evaluate("() => DS.game.state().round")
    pg.click('.lb-adm')
    wait_report(pg)
    sk = pg.evaluate("""() => { const S = DS.game.state(), r = S.lastReport || {};
        return { round: S.round, kind: r.kind, hs: r.homeScore, as: r.awayScore, clock: DS.Match.clock,
                 modal: document.getElementById('modal').className,
                 hasReport: !!document.querySelector('#modal .sheet-body'),
                 ratings: (r.ratings || []).length, points: r.points, wage: !!r.wage }; }""")
    chk(sk['kind'] == 'league' and sk['round'] == r0 + 1, '홈 스킵 → 리그 1라운드 정상 진행', [r0, sk['round']])
    chk(sk['clock'] == 90 and sk['modal'] == 'on' and sk['hasReport'], '스킵 후 90분 종료 + 결과서 표시', [sk['clock'], sk['modal']])
    chk(sk['ratings'] >= 11 and sk['points'] is not None and sk['wage'], '평점·승점·주급 정산까지 정상 경기와 동일',
        [sk['ratings'], sk['points'], sk['wage']])
    pg.evaluate("() => DS.game.closeModal()")
    pg.wait_for_timeout(320)

    # ② FA컵 스킵
    pg.evaluate("() => { const G = DS.game; for (let i = 0; i < 4; i++) { G.simRound(); } G.renderAll(); }")
    pg.wait_for_timeout(220)
    kind = pg.evaluate("() => DS.game.nextMatchKind()")
    chk(kind == 'cup', '6R 게이트에서 다음 경기가 FA컵', kind)
    pg.evaluate("() => DS.game.admin.skip()")
    wait_report(pg)
    cp = pg.evaluate("""() => { const S = DS.game.state(), r = S.lastReport || {}, c = r.cup || {};
        return { kind: r.kind, round: S.round, round_label: r.roundLabel, won: c.won,
                 cupR: S.cup.r, modal: document.getElementById('modal').className,
                 text: (document.querySelector('#modal .sheet-body') || {}).innerText || '' }; }""")
    chk(cp['kind'] == 'cup' and cp['round_label'] == 'FA컵 32강', 'FA컵도 스킵으로 즉시 완주', cp['round_label'])
    chk(cp['modal'] == 'on' and 'FA컵' in cp['text'], 'FA컵 결과서 표시', cp['modal'])
    chk(cp['cupR'] == 1 or cp['cupR'] == 5, 'FA컵 진출 처리(32강 → 16강 또는 탈락 결산)', cp['cupR'])
    pg.screenshot(path=os.path.join(SHOT, 'v79-admin-cupskip-result-844x390.png'))
    pg.evaluate("() => DS.game.closeModal()")
    pg.wait_for_timeout(300)

    # ③ 경기 중 상단 바 스킵
    pg.evaluate("() => DS.game.state().tut.done = true")
    pg.click('.lb-kickbtn')
    pg.wait_for_timeout(900)
    hud = pg.evaluate("""() => { const b = document.getElementById('m-skip');
        return { has: !!b, vis: b ? getComputedStyle(b).display : 'none', comp: (document.querySelector('.mt-comp')||{}).innerText }; }""")
    chk(hud['has'] and hud['vis'] != 'none', '경기 화면 상단 바에 스킵 버튼', hud)
    pg.screenshot(path=os.path.join(SHOT, 'v79-match-skip-hud-844x390.png'))
    pg.click('#m-skip')
    wait_report(pg)
    hud2 = pg.evaluate("() => { const r = DS.game.state().lastReport || {}; return { modal: document.getElementById('modal').className, kind: r.kind }; }")
    chk(hud2['modal'] == 'on', '경기 중 스킵 → 결과서', hud2)
    pg.evaluate("() => DS.game.closeModal()")
    pg.wait_for_timeout(260)

    # ④ 5번 더 터치하면 OFF
    for i in range(5):
        pg.click('.tb-club')
        pg.wait_for_timeout(90)
    pg.wait_for_timeout(320)
    off2 = pg.evaluate("() => ({on: DS.game.admin.on(), badge: !!document.querySelector('.tb-chip.admin'), skip: !!document.querySelector('.lb-adm')})")
    chk(off2['on'] is False and not off2['badge'] and not off2['skip'], '5번 더 터치 → 관리자 모드 OFF', off2)


# ─────────────────────────── nat ───────────────────────────
def check_nat(pg):
    print('\n== nat: 대표팀 차출 활약 리포트 · 능력치 성장 ==', flush=True)
    fresh(pg)
    info = pg.evaluate("""() => { const G = DS.game, S = G.state();
        const p = S.squad.filter(x => x.pos !== 'GK')[2];
        return { id: p.id, name: p.name, pos: p.pos, ovr: DS.ratingOf(p), subs: DS.subStats(p), base: { s: p.s, t: p.t, p: p.p } }; }""")
    pg.evaluate("(id) => DS.game.v78.forceStory('national', id)", info['id'])
    pg.evaluate("(id) => DS.game.v78.openStory('national', id)", info['id'])
    pg.wait_for_timeout(260)
    pre = pg.evaluate("() => (document.querySelector('#modal .sheet-body') || {}).innerText || ''")
    chk('대표팀' in pre and '차출' in pre, '국대 소집 편지 모달', pre[:60].replace('\n', ' '))
    pg.evaluate("() => DS.game.nat.accept('national')")
    pg.wait_for_timeout(650)
    rep = pg.evaluate("""(id) => { const p = DS.game.byId ? DS.game.byId(id) : null;
        const r = DS.game.nat.report(id);
        const S = DS.game.state();
        return { rep: r, ovr: DS.ratingOf((S.squad.filter(x => x.id === id)[0]) || {}),
                 subs: DS.game.nat.subs(id), subB: DS.game.nat.subB(id),
                 modal: document.getElementById('modal').className,
                 text: (document.querySelector('#modal .sheet-body') || {}).innerText || '' }; }""", info['id'])
    chk(rep['rep'] is not None, '차출 수락 시 복귀 리포트 생성', bool(rep['rep']))
    r = rep['rep'] or {}
    chk(len(r.get('lines') or []) >= 2, '활약 문구 2줄 이상(경기 결과·평점)', (r.get('lines') or [])[:2])
    chk(r.get('rating', 0) >= 6.8, '평점 기록', r.get('rating'))
    chk(len(r.get('gains') or []) >= 1, '세부 능력치 실제 상승 항목', r.get('gains'))
    chk(all(g['delta'] >= 1 for g in (r.get('gains') or [])), '상승 수치 +1 이상', r.get('gains'))
    chk(rep['modal'] == 'on' and '능력치 획득' in rep['text'], '복귀 리포트 모달(활약+능력치 획득)', rep['text'][:60].replace('\n', ' '))
    chk('폼' in rep['text'] and ('+14' in rep['text']), '폼 상승 표기', rep['text'][:0] or '폼 +14')
    grew = (r.get('ovrTo', 0) - r.get('ovrFrom', 0))
    chk(r.get('ovrTo', 0) >= r.get('ovrFrom', 0), 'OVR 재계산(내려가지 않음)', [r.get('ovrFrom'), r.get('ovrTo')])
    chk(sum(rep['subB'].values()) >= len(r.get('gains') or []), 'subB(세부 스탯 보너스)가 세이브에 남는다', rep['subB'])
    pg.screenshot(path=os.path.join(SHOT, 'v79-nat-report-844x390.png'))
    # 새로고침 후 유지
    pg.evaluate("() => DS.game.closeModal()")
    pg.wait_for_timeout(200)
    pg.reload(wait_until='load')
    pg.wait_for_timeout(1600)
    keep = pg.evaluate("""(id) => { const S = DS.game.state();
        const p = S.squad.filter(x => x.id === id)[0];
        return { subB: p ? (p.subB || {}) : null, nat: p ? p.nat : null, natRep: p ? !!p.natRep : false }; }""", info['id'])
    chk(keep['subB'] and sum(keep['subB'].values()) >= 1, '새로고침(세이브) 후에도 능력치 상승 유지', keep['subB'])
    chk(keep['natRep'], '선수에게 국대 활약 기록(p.natRep) 저장', keep['natRep'])


# ─────────────────────────── apt ───────────────────────────
def check_apt(pg):
    print('\n== apt: 자리 적성 8 = 페널티 0 (가이드와 일치) ==', flush=True)
    fresh(pg)
    res = pg.evaluate("""() => {
        const p = DS.game.state().squad[0];
        const mk = (apt) => { const q = JSON.parse(JSON.stringify(p)); q.pos = 'LB'; q.apt = Object.assign({}, q.apt, { LWB: apt, LB: apt }); return DS.aptPenalty(q, 'LWB'); };
        return { a10: mk(10), a9: mk(9), a8: mk(8), a7: mk(7), a6: mk(6) }; }""")
    a8 = res['a8']
    chk(a8['tier'] <= 1 and abs(a8['err'] - 1) < 0.001 and a8['acc'] == 0 and a8['spill'] == 0,
        'apt 8 → tier 1 · 패스오차 1.00 · 정확도 0 · 볼흘림 0', a8)
    chk(res['a7']['tier'] == 2 and res['a7']['err'] > 1.2, 'apt 7 → tier 2(인접) · 패스오차 1.28', res['a7'])
    chk(res['a6']['tier'] == 3, 'apt 6 → tier 3(비적성)', res['a6'])
    warn = pg.evaluate("""() => {
        const G = DS.game, S = G.state(), f = DS.FORMATIONS['4-2-3-1W'];
        /* LB 선수를 LWB 자리에 apt 8 로 세운다 */
        const iLWB = f.slots.findIndex(s => s.pos === 'LWB');
        const lb = S.squad.filter(p => p.pos === 'LB')[0] || S.squad[0];
        lb.apt = Object.assign({}, lb.apt, { LWB: 8 });
        S.lineup[iLWB] = lb.id;
        S.formation = '4-2-3-1W';
        G.save(); G.setTab('squad');
        const tok = document.querySelectorAll('#screen-squad .tok')[iLWB];
        return { name: lb.name, cls: tok ? tok.className : '', badge: tok ? !!tok.querySelector('.apt-w') : null,
                 warnCard: (document.querySelector('.sq-apt') || {}).innerText || '',
                 warnCount: document.querySelectorAll('.apt-line').length }; }""")
    chk(warn['badge'] is False, 'apt 8 선수는 피치 토큰 적성 경고(△) 없음', warn)
    chk(warn['warnCount'] == 0 or not re.search(r'적성 8', warn['warnCard']), '자리 적성 경고에 apt 8이 뜨지 않는다', warn['warnCard'][:80])
    guide = pg.evaluate("""() => { DS.game.guideBook && DS.game.guideBook('squad');
        return (document.querySelector('#modal') || {}).innerText || ''; }""")
    chk(guide.find('적성 8~9') >= 0, '가이드 문구(적성 8~9 = 페널티 0) 일치', guide[:60] if guide else 'n/a')


# ─────────────────────────── form (42종 전수) ───────────────────────────
FORM_RULES = [
    ('윙백', ['LWB', 'RWB'], 'spec'), ('풀백', ['LB', 'RB'], 'spec'),
    ('윙어', ['LWF', 'RWF'], 'spec'), ('투톱', ['ST', 'ST'], 'min2st'),
    ('원톱', ['ST'], 'min1st'), ('3AM', ['AM', 'AM', 'AM'], 'min3am'),
    ('2AM', ['AM', 'AM'], 'min2am'), ('스리백', ['CB', 'CB', 'CB'], 'min3cb'),
    ('더블DM', ['DM', 'DM'], 'min2dm'), ('볼란치', ['DM', 'DM'], 'min2dm'),
    ('2CM', ['CM', 'CM'], 'min2cm'), ('10번', ['AM', 'AM'], 'min2am'),
]


def check_formations(pg):
    print('\n== form: 포메이션 42종 — 텍스트·좌표 전수 ==', flush=True)
    fresh(pg)
    pg.evaluate("() => DS.game.setTab('squad')")
    pg.wait_for_timeout(500)
    keys = pg.evaluate("() => Object.keys(DS.FORMATIONS)")
    chk(len(keys) == 42, '포메이션 42종 로드', len(keys))

    texts = pg.evaluate("""() => Object.keys(DS.FORMATIONS).map(k => { const f = DS.FORMATIONS[k];
        const c = {}; f.slots.forEach(s => { c[s.pos] = (c[s.pos] || 0) + 1; });
        return { k: k, name: f.name, tag: f.tag, desc: f.desc, pos: c }; })""")
    bad = []
    for t in texts:
        blob = (t['name'] or '') + ' ' + (t['tag'] or '') + ' ' + (t['desc'] or '')
        pos = t['pos']
        # 키워드가 "X 대신"으로 부정된 자리는 검사에서 뺀다
        def claims(kw):
            i = blob.find(kw)
            while i >= 0:
                tail = blob[i + len(kw):i + len(kw) + 4]
                head = blob[max(0, i - 1):i]
                if kw == '볼란치' and head == '원':
                    i = blob.find(kw, i + 1)
                    continue
                if '대신' not in tail and '없' not in tail:
                    return True
                i = blob.find(kw, i + 1)
            return False
        rules = [('윙백', lambda p: p.get('LWB', 0) >= 1 and p.get('RWB', 0) >= 1),
                 ('풀백', lambda p: p.get('LB', 0) >= 1 and p.get('RB', 0) >= 1),
                 ('윙어', lambda p: p.get('LWF', 0) >= 1 and p.get('RWF', 0) >= 1),
                 ('투톱', lambda p: p.get('ST', 0) + p.get('CF', 0) >= 2),
                 ('원톱', lambda p: p.get('ST', 0) >= 1),
                 ('2AM', lambda p: p.get('AM', 0) >= 2),
                 ('10번', lambda p: p.get('AM', 0) >= 2),
                 ('3AM', lambda p: p.get('AM', 0) >= 3),
                 ('스리백', lambda p: p.get('CB', 0) >= 3),
                 ('더블DM', lambda p: p.get('DM', 0) >= 2),
                 ('볼란치', lambda p: p.get('DM', 0) >= 2),
                 ('2CM', lambda p: p.get('CM', 0) >= 2),
                 ('2윙', lambda p: p.get('LWF', 0) >= 1 and p.get('RWF', 0) >= 1),
                 ('양윙', lambda p: p.get('LWF', 0) >= 1 and p.get('RWF', 0) >= 1)]
        for kw, fn in rules:
            if claims(kw) and not fn(pos):
                bad.append((t['k'], kw, pos))
    chk(not bad, '이름·태그·설명이 실제 슬롯과 일치(키워드 전수 검사)', bad[:6])

    overlaps = []
    for k in keys:
        pg.evaluate("(k) => { DS.game.state().formation = k; DS.game.renderAll(); }", k)
        pg.wait_for_timeout(95)
        o = pg.evaluate("""() => {
            const toks = [...document.querySelectorAll('#screen-squad .tok')];
            const R = toks.map(t => { const rg = t.querySelector('.ring') || t; const r = rg.getBoundingClientRect();
                return { x: r.left + r.width / 2, y: r.top + r.height / 2, w: r.width,
                         pos: (t.querySelector('.rl') || {}).textContent.trim() }; });
            let worst = 999, pair = null;
            for (let i = 0; i < R.length; i++) for (let j = i + 1; j < R.length; j++) {
                const d = Math.hypot(R[i].x - R[j].x, R[i].y - R[j].y) - (R[i].w + R[j].w) / 2;
                if (d < worst) { worst = d; pair = [R[i].pos, R[j].pos]; }
            }
            return { n: R.length, gap: Math.round(worst * 10) / 10, pair }; }""")
        if o['n'] != 11 or o['gap'] < 0:
            overlaps.append((k, o['n'], o['gap'], o['pair']))
    chk(not overlaps, '42종 전부 선수 토큰 겹침 0', overlaps[:6])
    gaps = []
    for k in ['4-2-3-1W', '3-5-2D', '5-3-2']:
        pg.evaluate("(k) => { DS.game.state().formation = k; DS.game.renderAll(); }", k)
        pg.wait_for_timeout(120)
        gaps.append(pg.evaluate("(k) => k", k))
    pg.evaluate("() => { DS.game.state().formation = '4-2-3-1W'; DS.game.renderAll(); }")
    pg.wait_for_timeout(200)
    pg.screenshot(path=os.path.join(SHOT, 'v79-formation-4231w-844x390.png'))
    name = pg.evaluate("() => { const f = DS.FORMATIONS['4-2-3-1W']; return [f.name, f.tag]; }")
    chk('윙백' in name[0] and '양윙' in name[0], '4-2-3-1W 이름이 실제 구성(윙백·양윙)', name)


# ─────────────────────────── layout ───────────────────────────
def check_layout(pg):
    print('\n== layout: 3해상도 · 넘침 · 빈 공간 · 오류 ==', flush=True)
    for (w, h) in [(844, 390), (844, 360), (915, 412)]:
        fresh(pg)
        pg.set_viewport_size({'width': w, 'height': h})
        pg.wait_for_timeout(500)
        info = pg.evaluate("""() => ({ sw: document.documentElement.scrollWidth, iw: window.innerWidth,
            sh: document.documentElement.scrollHeight, rot: getComputedStyle(document.getElementById('rotate')).display })""")
        chk(info['sw'] <= info['iw'] + 1, '%dx%d 가로 넘침 0' % (w, h), [info['sw'], info['iw']])
        chk(info['rot'] == 'none', '%dx%d 회전 안내 숨김' % (w, h), info['rot'])
        pg.screenshot(path=os.path.join(SHOT, 'v79-layout-%dx%d.png' % (w, h)))

    fresh(pg)
    pg.evaluate("() => { const G = DS.game; for (let i = 0; i < 6; i++) { G.simRound(); } G.renderAll(); }")
    views = [('home', None), ('smatch', None), ('squad', None), ('club', 'team'), ('club', 'youth'), ('club', 'record'), ('shop', None)]
    MEAS = """() => {
      const scr = document.querySelector('.screen.on'); if (!scr) { return []; }
      const kids = [...scr.children].filter(el => el.getBoundingClientRect().height > 4);
      const R = kids.map(el => { const r = el.getBoundingClientRect();
        return { c: el.className.split(' ').slice(0, 2).join('.'), t: Math.round(r.top), h: Math.round(r.height), w: Math.round(r.width) }; });
      R.sort((a, b) => a.t - b.t);
      const bands = [];
      R.forEach(r => { let b = bands.find(x => Math.abs(x.t - r.t) <= 6);
        if (!b) { b = { t: r.t, items: [] }; bands.push(b); } b.items.push(r); });
      return bands.map(b => { const maxH = Math.max(...b.items.map(i => i.h));
        return { top: b.t, hole: Math.round(b.items.reduce((s, i) => s + Math.max(0, maxH - i.h) * i.w, 0)), maxH }; })
        .filter(b => b.hole > 60000); }"""
    holes = []
    for tab, sub in views:
        pg.evaluate("(t) => DS.game.setTab(t)", tab)
        if sub:
            pg.evaluate("(s) => DS.game.viewClub(s)", sub)
        pg.wait_for_timeout(760)
        hs = pg.evaluate(MEAS)
        if hs:
            holes.append((tab + ('/' + sub if sub else ''), hs[:2]))
    chk(not holes, '전 탭 2열 그리드 큰 빈 공간(6만px² 초과) 0', holes[:3])

    # 타워·선수단 카드가 전체 폭 + 내부 2열
    pg.evaluate("() => DS.game.setTab('smatch')")
    pg.wait_for_timeout(420)
    tw = pg.evaluate("""() => { const c = document.querySelector('.tw-wrap'); const card = c ? c.closest('.card') : null;
        return { wrap: !!c, cols: c ? getComputedStyle(c).gridTemplateColumns : '', cardW: card ? Math.round(card.getBoundingClientRect().width) : 0,
                 screenW: Math.round(document.querySelector('.screen.on').clientWidth) }; }""")
    chk(tw['wrap'] and len(tw['cols'].split()) == 2, '챌린지 타워 — 내부 2열(좌 1~5 · 우 6~10)', tw['cols'])
    chk(tw['cardW'] >= tw['screenW'] * 0.95, '챌린지 타워 카드가 전체 폭', [tw['cardW'], tw['screenW']])
    pg.evaluate("() => { const el = document.querySelector('.tw-wrap'); if (el) el.scrollIntoView({block: 'center'}); }")
    pg.wait_for_timeout(240)
    pg.screenshot(path=os.path.join(SHOT, 'v79-tower-2col-844x390.png'))
    pg.evaluate("() => { DS.game.setTab('club'); DS.game.viewClub('team'); }")
    pg.wait_for_timeout(620)
    rs = pg.evaluate("""() => { const g = document.querySelector('.rs-grid.rs-2col'); const card = g ? g.closest('.card') : null;
        return { grid: !!g, cols: g ? getComputedStyle(g).gridTemplateColumns : '', rows: g ? Math.round(g.getBoundingClientRect().height) : 0,
                 cardW: card ? Math.round(card.getBoundingClientRect().width) : 0 };}""")
    chk(rs['grid'] and len(rs['cols'].split()) == 2, '1군 선수단 — 내부 2열', rs['cols'])
    pg.evaluate("() => { const el = document.querySelector('.rs-2col'); if (el) el.scrollIntoView({block: 'center'}); }")
    pg.wait_for_timeout(240)
    pg.screenshot(path=os.path.join(SHOT, 'v79-roster-2col-844x390.png'))


# ─────────────────────────── live ───────────────────────────
def check_live(pg):
    print('\n== live: 배포본 md5 · 동작 ==', flush=True)
    for rel in ['index.html', 'js/game.js', 'js/match.js', 'js/data.js', 'css/style.css', 'sw.js', 'manifest.webmanifest']:
        local = md5(rel)
        r = pg.request.get(BASE + rel + Q)
        body = r.body()
        chk(r.status == 200 and hashlib.md5(body).hexdigest() == local, 'md5 일치 — ' + rel,
            [r.status, len(body)])
    pg.goto(BASE + Q + '&notitle=1', wait_until='load')
    pg.wait_for_timeout(2600)
    st = pg.evaluate("""() => { const G = DS.game; G.state().tut = {done:true, step:0, runs:1};
        for (let i = 0; i < 6; i++) { G.simRound(); } G.renderAll();
        return { kind: G.nextMatchKind(), title: document.title, hero: document.querySelector('.lb-kick.cup') ? 1 : 0,
                 sched: !!document.querySelector('#home-schedule'), admin: typeof G.admin.tap }; }""")
    chk('v79' in st['title'], '라이브 타이틀 v79', st['title'][:40])
    chk(st['kind'] == 'cup' and st['hero'] == 1, '라이브 — 6R 후 다음 경기가 FA컵', st['kind'])
    chk(st['sched'], '라이브 — 통합 일정 카드', st['sched'])
    pg.screenshot(path=os.path.join(SHOT, 'v79-live-home-facup-844x390.png'))


def run():
    print('v79 check —', 'LIVE' if LIVE else 'LOCAL', MODES, flush=True)
    srv = None
    if not LIVE:
        srv = subprocess.Popen([sys.executable, '-m', 'http.server', str(PORT), '--bind', '127.0.0.1'],
                               cwd=REPO, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        time.sleep(1.0)
    try:
        with sync_playwright() as p:
            br = p.chromium.launch(executable_path=CHROME if os.path.exists(CHROME) else None)
            pg = br.new_page(viewport={'width': 844, 'height': 390}, device_scale_factor=2, is_mobile=True, has_touch=True)
            hook(pg, ERRS)
            ms = MODES if MODES != ['auto'] else ['ver', 'cup', 'sched', 'admin', 'nat', 'apt', 'form', 'layout']
            if 'live' in ms and len(ms) == 1:
                ms = ['live']
            if 'ver' in ms: check_ver()
            if 'cup' in ms: check_cup(pg)
            if 'sched' in ms: check_sched(pg)
            if 'admin' in ms: check_admin(pg)
            if 'nat' in ms: check_nat(pg)
            if 'apt' in ms: check_apt(pg)
            if 'form' in ms: check_formations(pg)
            if 'layout' in ms: check_layout(pg)
            if 'live' in ms: check_live(pg)
            br.close()
    finally:
        if srv:
            srv.terminate()
    chk(len(ERRS) == 0, '콘솔·페이지·HTTP 오류 0', ERRS[:4])
    ok = sum(1 for r in RES if r[0])
    print('\n===== %d/%d PASS =====' % (ok, len(RES)), flush=True)
    if ok != len(RES):
        print('FAIL list:', [r[1] for r in RES if not r[0]], flush=True)
    return 0 if ok == len(RES) else 1


if __name__ == '__main__':
    sys.exit(run())
