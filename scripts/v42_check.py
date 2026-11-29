#!/usr/bin/env python3
"""v42 검증 — RPG 장기 성장 5대 시스템 · 클럽하우스 확장 · 회귀.

사용:
  python3 scripts/v42_check.py [출력폴더] [all|club|awaken|skill|retire|cont|tower|match|oldsave|rotate|live]

  · club    : 클럽 서브탭 4개 · 시설 Lv.10/명성 게이트 · 연구소/스폰서/멘토링/오디션 카드
  · awaken  : 한계 돌파(각성) · 전용 패시브 2칸 · 엔진 반영(M.v42)
  · skill   : 감독 스킬트리(MP) · 포메이션 숙련도 누적
  · retire  : 은퇴식 → 레전드 코치 · 아카데미 Lv.6/8 코치 슬롯 · 멘토링
  · cont    : 대륙 챔피언스 16강 편성/게이트/승부차기/우승 명성
  · tower   : 챌린지 타워 10층 · 특수 룰(핸디캡/체력/압박) 엔진 반영 · 첫 클리어 보상
  · match   : 844×390 90분 완주 · fps · 토큰 · 오류
  · oldsave : v41 세이브(신규 필드 없음) 로드 보정
  · rotate  : 390×844 세로 회전 안내

환경: PLAYWRIGHT_BROWSERS_PATH=/workspace/.cache/ms-playwright
      LD_LIBRARY_PATH=/workspace/.cache/syslibs/usr/lib/x86_64-linux-gnu:/workspace/.cache/syslibs/lib/x86_64-linux-gnu
"""
import json, os, subprocess, sys, time

os.environ.setdefault('PLAYWRIGHT_BROWSERS_PATH', '/workspace/.cache/ms-playwright')
os.environ['LD_LIBRARY_PATH'] = ('/workspace/.cache/syslibs/usr/lib/x86_64-linux-gnu:'
                                 '/workspace/.cache/syslibs/lib/x86_64-linux-gnu:'
                                 + os.environ.get('LD_LIBRARY_PATH', ''))
from playwright.sync_api import sync_playwright

ROOT = '/workspace/dot-soccer-v42'
CHROME = '/workspace/.cache/ms-playwright/chromium-1255/chrome-linux64/chrome'
PORT = int(os.environ.get('PORT', '8262'))
OUT = sys.argv[1] if len(sys.argv) > 1 else f'{ROOT}/preview/v42'
MODE = sys.argv[2] if len(sys.argv) > 2 else 'all'
os.makedirs(OUT, exist_ok=True)
LIVE = os.environ.get('URL')
URL = LIVE or f'http://127.0.0.1:{PORT}/index.html?v=42&b=44'
TAG = 'v42-live' if LIVE else 'v42'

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
    pg.goto(URL, wait_until='networkidle')
    time.sleep(0.9)

def collect(pg):
    return {
        'dsErrs': pg.evaluate("window.__DS_ERRS || []"),
        'pyErrs': ERRS[:],
        'http4xx': BAD[:]
    }

ERRS = []
BAD = []

try:
    with sync_playwright() as pw:
        b = pw.chromium.launch(executable_path=CHROME, args=['--no-sandbox', '--autoplay-policy=no-user-gesture-required'])
        ctx = b.new_context(viewport={'width': 844, 'height': 390}, device_scale_factor=2)
        pg = ctx.new_page()
        pg.on('pageerror', lambda e: ERRS.append(str(e)))
        pg.on('console', lambda m: ERRS.append('console:' + m.text) if m.type == 'error' else None)
        pg.on('response', lambda r: BAD.append(str(r.status) + ' ' + r.url) if r.status >= 400 else None)

        if MODE in ('all', 'club'):
            goto(pg)
            pg.evaluate("DS.game.setTab('club'); DS.game.viewClub('team')")
            time.sleep(0.5)
            st = pg.evaluate("""() => {
              const box = document.getElementById('screen-club');
              const btns=[...box.querySelectorAll('.club-sub button')];
              return {
                subs: btns.map(b=>b.textContent.trim()),
                firstBtnBg: btns.length ? getComputedStyle(btns[0]).backgroundImage.slice(0,40) : '',
                subTop: box.querySelector('.club-sub').getBoundingClientRect().top,
                cards: box.querySelectorAll('.card').length,
                overflowX: box.scrollWidth > box.clientWidth + 1
              };
            }""")
            ok('club 4 서브탭', len(st['subs']) == 4, st['subs'])
            ok('club 가로 넘침 없음', not st['overflowX'], st)
            shot(pg, f'{TAG}-club-team-844x390')
            pg.evaluate("DS.game.viewClub('house')")
            time.sleep(0.4)
            house = pg.evaluate("""() => ({
              facs: document.querySelectorAll('#screen-club canvas[data-fac]').length,
              researchRows: document.querySelectorAll('#screen-club .rs-row').length,
              dealCards: document.querySelectorAll('#screen-club .deal-card').length,
              mentor: !!document.querySelector('#screen-club [data-act=mentoropen]'),
              cards: document.querySelectorAll('#screen-club .card').length
            })""")
            ok('시설 6종 렌더(아카데미 포함)', house['facs'] == 6, house)
            ok('연구소 8행', house['researchRows'] == 8, house['researchRows'])
            ok('스폰서 계약 3종', house['dealCards'] == 3, house['dealCards'])
            shot(pg, f'{TAG}-club-house-844x390')
            # 시설 마스터 게이트: Lv.5→6 은 명성 지역 강호 필요
            gate = pg.evaluate("""() => {
              const g = DS.game.state();
              g.money = 999999; g.facilities.training = 5; g.v42.rep = 0;
              DS.game.act('facility', (()=>{const b=document.createElement('button');b.setAttribute('data-k','training');return b;})());
              const lv1 = g.facilities.training;
              g.v42.rep = 80;   // 지역 강호
              DS.game.act('facility', (()=>{const b=document.createElement('button');b.setAttribute('data-k','training');return b;})());
              return {blockedLv: lv1, afterLv: g.facilities.training, tier: DS.game.rep().tier.name};
            }""")
            ok('시설 Lv.6 명성 게이트 차단', gate['blockedLv'] == 5, gate)
            ok('명성 지역 강호에서 Lv.6 해금', gate['afterLv'] == 6, gate)
            pg.evaluate("DS.game.viewClub('record')")
            time.sleep(0.35)
            rec = pg.evaluate("""() => ({
              rep: !!document.querySelector('#screen-club .rep-lv'),
              coach: !!document.querySelector('#screen-club [data-act=retire], #screen-club .coach-row'),
              tiers: document.querySelectorAll('#screen-club .rep-tier').length
            })""")
            ok('명성 카드 5티어', rec['tiers'] == 5, rec)
            shot(pg, f'{TAG}-club-record-844x390')

        if MODE in ('all', 'awaken'):
            goto(pg)
            r = pg.evaluate("""() => {
              const g = DS.game.state();
              const p = g.squad[0];
              // 잠재 상한까지 올린 상태를 만든다: pot 을 현재 OVR 로
              p.pot = DS.ratingOf(p); p.apps = 200; p.awardList = ['S1 득점왕'];
              g.v42.items.core = 10; g.money = 99999;
              const before = DS.potOf(p);
              const info = DS.game.awakenInfo(p);
              DS.game.awaken(p.id);
              const after = DS.potOf(p);
              const capLv = DS.PASS_LV_CAP(p.awaken);
              const eq = DS.game.equipPass(p.id, 0, 'clutch');
              const eq2 = DS.game.equipPass(p.id, 1, 'engine');
              return {before, after, infoOk: info.ok, awaken: p.awaken, capLv, eq, eq2,
                      passLv: DS.game.passLv(p.id,'clutch'), name: p.name, ovr: DS.ratingOf(p)};
            }""")
            ok('각성 전 잠재', r['before'] >= 60, r['before'])
            ok('각성 → 잠재 +1', r['after'] == r['before'] + 1 and r['awaken'] == 1, r)
            ok('패시브 2칸 장착', r['eq'] and r['eq2'] and r['passLv'] == 1, r)
            # 경기 cfg에 패시브가 실려 엔진이 읽는지
            mc = pg.evaluate("""() => {
              const q = DS.game.qaCfg('league');
              const p = DS.game.state().squad[0];
              const lineup = q.cfg.lineup.map(x=>x.player.id);
              return {inLineup: lineup.indexOf(p.id)>=0, late: DS.passiveOf('clutch').fx.lateAcc[0]};
            }""")
            ok('각성 선수 선발 포함', mc['inLineup'], mc)
            pg.evaluate("DS.game.playerModal(DS.game.state().squad[0])")
            time.sleep(0.4)
            det = pg.evaluate("""() => ({
              aw: !!document.querySelector('#modal .aw-box'),
              slots: document.querySelectorAll('#modal .pslot').length,
              text: (document.querySelector('#modal .aw-head')||{}).textContent||''
            })""")
            ok('상세창 각성 블록', det['aw'] and det['slots'] == 2, det)
            pg.evaluate("document.querySelector('#modal').scrollTop = 400")
            shot(pg, f'{TAG}-detail-awaken-844x390')
            # 패시브 선택 모달
            pg.evaluate("DS.game.act('passslot', (()=>{const b=document.createElement('button');b.setAttribute('data-id',DS.game.state().squad[0].id);b.setAttribute('data-slot','1');return b;})())")
            time.sleep(0.3)
            pm = pg.evaluate("() => document.querySelectorAll('#modal .passrow').length")
            ok('패시브 선택 8종', pm == 8, pm)
            shot(pg, f'{TAG}-passive-pick-844x390')

        if MODE in ('all', 'skill'):
            goto(pg)
            r = pg.evaluate("""() => {
              const g = DS.game.state();
              g.v42.mp = 40;
              DS.game.buySkill('a1');
              const fx1 = DS.game.skillFx();
              DS.game.buySkill('d2');
              const fx2 = DS.game.skillFx();
              const mp = g.v42.mp;
              // 숙련도: 리그 경기 3회 결산
              const before = DS.game.formLv().xp;
              DS.game.simRound(); DS.game.simRound(); DS.game.simRound();
              const after = DS.game.formLv();
              return {acc: fx1.acc, def: fx1.def, press: fx2.press, mp, before, after};
            }""")
            ok('감독 스킬 습득(슛 정확도)', r['acc'] > 0, r)
            ok('감독 스킬 MP 차감', r['mp'] < 40, r['mp'])
            ok('포메이션 숙련도 누적', r['after']['xp'] > r['before'], r)
            pg.evaluate("DS.game.setTab('club'); DS.game.viewClub('team'); DS.game.act('skilltree', document.createElement('button'))")
            time.sleep(0.4)
            sk = pg.evaluate("() => ({rows: document.querySelectorAll('#modal .sk-row').length, own: document.querySelectorAll('#modal .sk-row.own').length})")
            ok('스킬트리 16노드', sk['rows'] == 16, sk)
            shot(pg, f'{TAG}-skilltree-844x390')

        if MODE in ('all', 'retire'):
            goto(pg)
            r = pg.evaluate("""() => {
              const g = DS.game.state();
              const p = g.squad.find(x=>true);
              p.age = 33; p.years = 6;
              const slots = DS.game.coaches().slots;
              DS.game.retire(p.id);
              const c1 = DS.game.coaches();
              g.facilities.academy = 6;
              const slots6 = DS.game.coaches().slots;
              g.facilities.academy = 8;
              const slots8 = DS.game.coaches().slots;
              return {slots, n: c1.list.length, name: c1.list[0] && c1.list[0].name, pos: c1.list[0] && c1.list[0].pos,
                      slots6, slots8, squad: g.squad.length, hof: DS.game.hof().length};
            }""")
            ok('은퇴식 → 코치 전직', r['n'] == 1, r)
            ok('아카데미 Lv.6/8 코치 슬롯 2/3', r['slots6'] == 2 and r['slots8'] == 3, r)
            ok('명예의 전당 헌액', r['hof'] >= 1, r['hof'])
            # 멘토링: 코치 → 유소년
            r2 = pg.evaluate("""() => {
              const g = DS.game.state();
              const coach = g.v42.coaches[0];
              const y = g.youth.intake[0];
              DS.game.setMentor('m', coach.id);
              DS.game.setMentor('p', y.id);
              const m = DS.game.mentor();
              g.round += 5;
              const done = DS.game.mentorTick();
              return {m: !!m, done, lock: y.lock, antes: m && m.transferKind};
            }""")
            ok('멘토링 시작·완료', r2['m'] and r2['done'], r2)

        if MODE in ('all', 'cont'):
            goto(pg)
            r = pg.evaluate("""() => {
              const g = DS.game.state();
              g.division = 1; g.v42.contQ = true; g.round = 0; g.seasonOver = false;
              g.v42.cont = null;
              DS.game.contInit();
              const c = DS.game.cont();
              const ties = c.rounds[0] || [];
              const me = ties.find(t=>t.h==='me'||t.a==='me');
              const nx0 = DS.game.contNext();
              g.round = 7;
              const nx1 = DS.game.contNext();
              return {q: c.q, ties: ties.length, me: !!me, nx0open: nx0 ? nx0.open : null, nx1open: nx1 ? nx1.open : null,
                      round: nx1 && nx1.round, gate: nx1 && nx1.gate, opp: nx1 && nx1.oppShort};
            }""")
            ok('대륙 16강 8경기 편성', r['ties'] == 8 and r['me'], r)
            ok('게이트 전 잠금 / 7R 개방', r['nx0open'] is False and r['nx1open'] is True, r)
            # 4라운드를 강제로 통과시켜 우승까지
            r2 = pg.evaluate("""() => {
              const g = DS.game.state();
              const log = [];
              for (let i=0;i<4;i++) {
                const nx = DS.game.contNext();
                if (!nx) break;
                g.round = nx.gate;
                const out = DS.game.contApply(9, 0);
                log.push({round: out.round, won: out.won, prize: out.prize, rep: out.rep, champ: out.champion});
              }
              const c = DS.game.cont();
              return {log, champion: c.champion, trophies: c.trophies, rep: DS.game.rep().pts, tier: DS.game.rep().tier.name, r: c.r};
            }""")
            ok('대륙 4라운드 우승', r2['champion'] == 'me' and r2['trophies'] == 1, r2)
            ok('대륙 우승 명성 상승', r2['rep'] > 100, r2)
            pg.evaluate("DS.game.setTab('club'); DS.game.act('contbracket', document.createElement('button'))")
            time.sleep(0.35)
            bk = pg.evaluate("() => ({cols: document.querySelectorAll('#modal .bk-col').length, ties: document.querySelectorAll('#modal .bk-tie').length})")
            ok('대진표 4열', bk['cols'] == 4 and bk['ties'] >= 16, bk)
            # 실제 경로(startMatch → 결과서)로 대륙 경기: cfg·라벨·S.round 불변
            r3 = pg.evaluate("""() => {
              const g = DS.game.state();
              g.division = 1; g.round = 0; g.v42.contQ = true; g.v42.cont = null;
              DS.game.contInit(); g.round = 7;
              const q = DS.game.qaCfg('cont');
              const before = g.round;
              DS.game.finishMatch({homeScore: 3, awayScore: 1, goals: [], cautions: [], ratings: [],
                shots: {home: 8, away: 5}, passes: 90, tackles: 14, saves: {home: 3, away: 5},
                possession: [55, 45], xg: [2, 1], half: [2, 0], cards: 1, mvp: {name: '한지호'}, mvpRating: 8},
                {name: '크라운 레전즈', short: '크라운', emblem: 'crown', kit: {shirt: '#6b2f8c', shorts: '#22102c', trim: '#f0d8ff'}},
                'ct_crown', 'cont', true, {venueHome: true});
              const rep = g.lastReport || {};
              return {cfgOpp: q && q.oppName, kind: rep.kind, label: rep.roundLabel, comp: rep.competition,
                      contRound: rep.cont && rep.cont.round, won: rep.cont && rep.cont.won,
                      roundSame: g.round === before};
            }""")
            ok('대륙 경기 cfg·결과서 라벨', r3['cfgOpp'] and r3['label'].startswith('대륙 챔피언스') and r3['comp'] == '대륙 챔피언스', r3)
            ok('대륙 경기는 리그 라운드 미소모', r3['roundSame'], r3)

            shot(pg, f'{TAG}-cont-bracket-844x390')

        if MODE in ('all', 'tower'):
            goto(pg)
            r = pg.evaluate("""() => {
              const g = DS.game.state();
              g.smatchTickets = 5;
              const q = DS.game.qaCfg('tower', {floor: 2});
              const t1 = DS.towerOf(2);
              return {floors: DS.TOWER.length, rule: t1.ruleText, handicap: q.cfg.v42.handicap,
                      ruleIn: q.cfg.v42.rule, opp: q.oppName, power: q.awayPower};
            }""")
            ok('타워 10층', r['floors'] == 10, r['floors'])
            ok('2층 핸디캡 룰 cfg 반영', r['handicap'] == 1 and r['ruleIn'] and r['ruleIn'].get('handicap') == 1, r)
            pg.evaluate("DS.game.setTab('smatch')")
            time.sleep(0.4)
            tw = pg.evaluate("() => ({rows: document.querySelectorAll('#screen-smatch .tw-row').length, first: (document.querySelector('#screen-smatch .tw-row')||{}).textContent})")
            ok('S매치 탭 타워 10행', tw['rows'] == 10, tw)
            shot(pg, f'{TAG}-smatch-tower-844x390')
            # 1층을 실제 경기로 완주해 첫 클리어 보상
            r2 = pg.evaluate("""() => {
              const g = DS.game.state();
              DS.TOWER[0].strength = 40;      /* 1층은 확실히 이기는 상대로 고정(검증 결정성) */
              g.condition = 95;
              const tk = g.smatchTickets;
              DS.game.towerStart(1);
              return {tickets: g.smatchTickets, ticketsBefore: tk};
            }""")
            time.sleep(0.8)
            run0 = pg.evaluate("() => ({run: !!DS.Match.running, phase: DS.Match.phase})")
            ok('타워 경기 시작(엔진 상태)', run0['run'] or run0['phase'] == 'playing', run0)
            pg.evaluate("""() => { DS.Match.qaTurbo = true; }""")
            # 90분 완주 (turbo)
            run = pg.evaluate("""() => {
              DS.Match.setSpeed(3);
              return DS.Match.qaSim({});
            }""")
            time.sleep(2.5)
            fin = pg.evaluate("""() => {
              const st = DS.game.state();
              const tower = st.v42.tower;
              return {cleared: Object.keys(tower.cleared), best: tower.best, core: st.v42.items.core, mp: st.v42.mp,
                      phase: DS.Match.phase, clock: DS.Match.clock, report: st.lastReport ? st.lastReport.kind : null,
                      towerReport: st.lastReport ? st.lastReport.tower : null, tickets: st.smatchTickets,
                      roundAfter: st.round, roundBefore: 0};
            }""")
            ok('타워 1층 클리어 기록', '1' in fin['cleared'] or fin['best'] >= 1, fin)
            ok('타워 경기 결과서 kind', fin['report'] == 'tower', fin)
            ok('타워는 이용권 1장 · 리그 라운드 미소모', fin['tickets'] == r2['ticketsBefore'] - 1 and fin['roundAfter'] == fin['roundBefore'], fin)

        if MODE in ('all', 'house'):
            goto(pg)
            r = pg.evaluate("""() => {
              const g = DS.game.state();
              g.v42.items.shard = 20; g.v42.items.book = 20;
              const p = g.squad[1];
              // 미해금 패시브는 장착 불가
              const before = DS.game.equipPass(p.id, 0, 'freekick');
              DS.game.doResearch('pass_longshot');
              DS.game.doResearch('cardboost');
              DS.game.doResearch('pass_freekick');
              const res = DS.game.research();
              const after = DS.game.equipPass(p.id, 0, 'freekick');
              return {done: res.done, items: res.items, before, after};
            }""")
            ok('연구소 해금 2건', len(r['done']) >= 2, r['done'])
            ok('미해금 패시브 장착 차단', r['before'] is False, r)
            ok('해금 후 패시브 장착', r['after'] is True, r)
            # 스폰서 계약: 관중 수익형은 명성 지역 강호 필요 → 잠금 확인 후 해금
            d = pg.evaluate("""() => {
              const g = DS.game.state();
              g.v42.rep = 0;
              DS.game.pickDeal('gate');
              const locked = g.v42.deal.key;
              g.v42.rep = 80;
              DS.game.pickDeal('gate');
              const ok1 = g.v42.deal.key;
              g.v42.deal = {season: 0, key: 'win'};
              const before = g.money;
              DS.game.finishMatch({homeScore: 3, awayScore: 0, goals: [], cautions: [], ratings: [], shots: [], passes: [], tackles: [], saves: [], possession: [50,50], xg: [1,1], half: [1,0], cards: 0},
                {name:'테스트 구단', short:'테스트', emblem:'bolt', kit:{shirt:'#333', shorts:'#111', trim:'#eee'}}, 't1', 'league', true, {venueHome: true});
              const win = {reward: (g.lastReport||{}).reward, inc: (g.lastReport||{}).v42 && g.lastReport.v42.income, mday: g.v42.mday};
              return {locked, ok1, win, before};
            }""")
            ok('관중 수익형 명성 잠금', d['locked'] is None, d['locked'])
            ok('지역 강호에서 계약 성공', d['ok1'] == 'gate', d['ok1'])
            ok('승리 수당형 경기 수익 반영', d['win']['inc'] and d['win']['inc']['sponsor'] > 0, d['win'])
            # 명성 티어 → 이적시장 특급 매물(할인) · 훈련 시설 → 각성 비용 완화
            mk = pg.evaluate("""() => {
              const g = DS.game.state();
              g.v42.rep = 0; g.transfer = null;
              DS.game.ensureMarket();
              const before = (g.transfer.listings || []).filter(L => L.special).length;
              g.v42.rep = 200;                 // 전국구
              g.transfer = null;
              DS.game.ensureMarket();
              const sp = (g.transfer.listings || []).filter(L => L.special)[0] || null;
              // 각성 비용: 훈련 시설 Lv.0 vs Lv.8
              const p2 = g.squad[2];
              p2.pot = DS.ratingOf(p2); p2.apps = 200; p2.awaken = 0;
              g.v42.items.core = 99; g.money = 999999;
              g.facilities.training = 0;
              const a0 = DS.game.awakenInfo(p2);
              g.facilities.training = 8;
              const a8 = DS.game.awakenInfo(p2);
              g.facilities.training = 0;
              return {before, has: !!sp, fee: sp && sp.fee, base: sp && sp.baseFee, disc: sp && sp.discount,
                      core0: a0.core, core8: a8.core, money0: a0.money, money8: a8.money,
                      passive: sp && sp.player.pass[0] && sp.player.pass[0].k};
            }""")
            ok('명성 전국구 → 이적시장 특급 매물', mk['before'] == 0 and mk['has'] and mk['fee'] < mk['base'], mk)
            ok('훈련 시설 → 각성 코어·비용 완화', mk['core8'] < mk['core0'] and mk['money8'] < mk['money0'], mk)
            pg.evaluate("DS.game.closeModal(); DS.game.setTab('shop');")
            time.sleep(0.5)
            time.sleep(0.5)
            shot(pg, f'{TAG}-market-special-844x390')

            # 유소년 오디션: 5라운드에 3명 → 1명 지명
            a = pg.evaluate("""() => {
              const g = DS.game.state();
              g.round = 5;
              DS.game.rollAudition(true);
              const au = DS.game.audition();
              const n = au.cands.length;
              const sel = au.cands[1];
              const pot = sel.pot, hint = sel.hintText, lock = sel.lock;
              DS.game.pickAudition(sel.id);
              const youth = g.youth.intake.map(x=>x.name);
              return {n, hint, lock, inYouth: youth.indexOf(sel.name) >= 0, picked: g.v42.audition.picked};
            }""")
            ok('오디션 3명 생성', a['n'] == 3, a)
            ok('오디션 지명 → 아카데미 입단', a['inYouth'], a)
            pg.evaluate("DS.game.setTab('club'); DS.game.viewClub('youth')")
            time.sleep(0.4)
            shot(pg, f'{TAG}-club-youth-844x390')

        if MODE in ('all', 'season'):
            goto(pg)
            r = pg.evaluate("""() => {
              const g = DS.game.state();
              g.division = 1;
              // 38라운드를 시뮬로 소화하고 마지막에 상위권으로 마무리
              for (let i=0;i<38;i++) { if (g.seasonOver) break; DS.game.simRound(); }
              // 마지막에 우리 구단을 1위로 만들어 대륙 출전권(1부 1~4위) 조건을 검증한다
              g.table.forEach(r0=>{ if (r0.id==='me') { r0.p=38; r0.w=30; r0.d=5; r0.l=3; r0.gf=90; r0.ga=30; r0.pts=95; } });
              const rv = DS.game.ensureSeasonReview();
              const award = {rep: DS.game.rep().pts, mp: DS.game.v42().mp};
              DS.game.newSeason();
              const c = DS.game.cont();
              return {rank: (rv && rv.rank) || null, season: g.season, contQ: g.v42.contQ, contInit: c.init,
                      contRounds: (c.rounds[0]||[]).length, deal: g.v42.deal, rep: DS.game.rep().pts, tier: DS.game.rep().tier.name,
                      mp: DS.game.v42().mp, audition: g.v42.audition.round, boards: g.boardGoals.length};
            }""")
            ok('시즌結산 후 새 시즌', r['season'] == 2, r)
            ok('1부 1위 → 대륙 출전권', r['contQ'] is True, r)
            ok('새 시즌 대륙 16강 편성', r['contInit'] and r['contRounds'] == 8, r)
            ok('스폰서 계약 시즌 갱신', r['deal']['key'] is None, r['deal'])
            ok('시즌 명성·MP 정산', r['rep'] >= 5 and r['mp'] >= 6, r)
            pg.evaluate("DS.game.setTab('home')")
            time.sleep(0.4)
            shot(pg, f'{TAG}-home-cont-844x390')

        if MODE in ('all', 'match'):
            goto(pg)
            pg.evaluate("DS.game.setTab('home')")
            time.sleep(0.3)
            shot(pg, f'{TAG}-home-844x390')
            home = pg.evaluate("""() => {
              const b = document.querySelector('#screen-home');
              return {cont: !!b.querySelector('[data-act=cont]') || b.textContent.indexOf('대륙 챔피언스')>=0,
                      cards: b.querySelectorAll('.card').length,
                      overflowX: b.scrollWidth > b.clientWidth + 1};
            }""")
            ok('홈 대륙 챔피언스 카드', home['cont'], home)
            # 실제 90분 경기
            pg.evaluate("DS.game.setTab('home')")
            pg.evaluate("""() => {
              const g = DS.game.state();
              g.condition = 95; g.morale = 80; g.money = 50000;
              // 각성 패시브 2명 장착해 엔진 반영을 함께 본다
              for (let i=0;i<3;i++) { const p=g.squad[i]; p.pass[0]={k:'clutch',lv:1}; p.pass[1]={k:'engine',lv:1}; }
              DS.game.save();
            }""")
            pg.evaluate("() => { window.__fps = []; window.__raf = 0; const loop=(t)=>{window.__raf++; window.__rafT=t; requestAnimationFrame(loop);}; requestAnimationFrame(loop); }")
            pg.evaluate("() => DS.game.startMatch ? null : null")
            pg.evaluate("""() => { DS.game.act('leaguekick', document.createElement('button')); }""")
            time.sleep(1.0)
            # 위 액션이 없으면 홈의 킥오프 버튼을 직접 클릭
            if not pg.evaluate("() => !!(window.DS.Match && DS.Match.running)"):
                pg.evaluate("""() => { const b=document.querySelector('[data-act=kickoff]') || document.querySelector('[data-act=start]'); if (b) b.click(); }""")
            time.sleep(2.0)
            started = pg.evaluate("() => ({run: !!(window.DS.Match&&DS.Match.running), phase: window.DS.Match&&DS.Match.phase})")
            ok('킥오프 시작', started['run'] or started['phase'] == 'playing', started)
            pg.evaluate("() => { DS.Match.setSpeed(3); DS.Match.qaSim({}); }")
            # qaSim 동기 실행 — 끝날 때까지 대기
            for _ in range(40):
                time.sleep(1.0)
                st = pg.evaluate("() => ({phase: DS.Match.phase, clock: DS.Match.clock, run: DS.Match.running})")
                if st['phase'] == 'ended':
                    break
            st = pg.evaluate("""() => ({phase: DS.Match.phase, clock: DS.Match.clock, run: DS.Match.running,
                 tokens: (()=>{const v=DS.Match.v38?DS.Match.v38():null; return v?v.counts:null;})(),
                 v42: DS.Match.v42 ? DS.Match.v42() : null})""")
            ok('90분 완주', st['phase'] == 'ended' and st['clock'] >= 89, st)
            if st.get('v42'):
                ok('엔진이 패시브 인식', len(st['v42']['passives']) > 0, st['v42']['passives'][:2])
            time.sleep(0.6)
            shot(pg, f'{TAG}-match-report-844x390')
            fin = pg.evaluate("""() => { const st=DS.game.state(); const r=st.lastReport||{};
                 return {kind:r.kind, reward:r.reward, v42:r.v42, rep:DS.game.rep().pts, mp:DS.game.v42().mp,
                         formLv:DS.game.formLv(), items:DS.game.v42().items, mday:DS.game.v42().mday}; }""")
            ok('경기 보상에 v42 정산', fin['v42'] is not None and fin['formLv']['xp'] > 0, fin)

        if MODE in ('all', 'oldsave'):
            goto(pg)
            import json as _json
            raw = pg.evaluate("() => localStorage.getItem(DS.game.saveKey)")
            d = _json.loads(raw)
            d.pop('v42', None)
            if isinstance(d.get('facilities'), dict):
                d['facilities'].pop('academy', None)
                d['facilities']['training'] = 3
            for pp in d.get('squad', []):
                pp.pop('awaken', None)
                pp.pop('pass', None)
            ctx2 = b.new_context(viewport={'width': 844, 'height': 390}, device_scale_factor=2)
            ctx2.add_init_script("localStorage.setItem('dot-soccer-v3-save', %s)" % _json.dumps(_json.dumps(d, ensure_ascii=False)))
            pg2 = ctx2.new_page()
            pg2.on('pageerror', lambda e: ERRS.append('oldsave:' + str(e)))
            pg2.goto(URL, wait_until='networkidle')
            time.sleep(1.0)
            chk = pg2.evaluate("""() => {
              const g = DS.game.state();
              const v = g.v42;
              return {v42: !!v, rep: v&&v.rep, items: v&&v.items, cont: v&&v.cont&&v.cont.init,
                      tower: v&&v.tower&&v.tower.floor, academy: g.facilities.academy,
                      training: g.facilities.training,
                      pass0: g.squad[0].pass, awaken: g.squad[0].awaken,
                      errs: (window.__DS_ERRS||[]).length};
            }""")
            ok('옛 세이브 v42 보정', chk['v42'] and chk['academy'] == 0 and chk['awaken'] == 0 and chk['pass0'] == [None, None], chk)
            ok('옛 세이브 시설 Lv.1~5 유지', chk['training'] == 3, chk['training'])
            ok('옛 세이브 오류 0', chk['errs'] == 0, chk['errs'])
            pg2.evaluate("DS.game.setTab('club'); DS.game.viewClub('house')")
            time.sleep(0.35)
            pg2.screenshot(path=f'{OUT}/{TAG}-oldsave-club-844x390.png')
            ctx2.close()

        if MODE in ('all', 'rotate'):
            # 844×360 낮은 가로에서도 넘침이 없어야 한다
            pg3 = ctx.new_page()
            pg3.set_viewport_size({'width': 844, 'height': 360})
            pg3.goto(URL, wait_until='networkidle')
            time.sleep(0.8)
            low = pg3.evaluate("""() => {
              const out = {};
              [['home',''],['club','house'],['smatch',''],['squad','']].forEach(pair => {
                const t = pair[0], sub = pair[1];
                DS.game.setTab(t);
                if (sub) DS.game.viewClub(sub);
                const el = document.getElementById('screen-' + t);
                out[t] = {overX: el.scrollWidth > el.clientWidth + 1,
                          cards: el.querySelectorAll('.card').length};
              });
              return out;
            }""")
            ok('844×360 4탭 넘침 없음', all(not v['overX'] for v in low.values()), low)
            pg3.screenshot(path=f'{OUT}/{TAG}-club-house-844x360.png')
            pg3.close()
            pg2 = ctx.new_page()

            pg2.set_viewport_size({'width': 390, 'height': 844})
            pg2.goto(URL, wait_until='networkidle')
            time.sleep(0.8)
            rot = pg2.evaluate("""() => { const r=document.getElementById('rotate');
                return {display:getComputedStyle(r).display, opacity:getComputedStyle(r).opacity}; }""")
            ok('세로 회전 안내', rot['display'] == 'flex' and float(rot['opacity']) > 0.5, rot)
            pg2.screenshot(path=f'{OUT}/{TAG}-rotate-390x844.png')
            pg2.close()

        errs = collect(pg)
        ok('페이지 오류 0', len(ERRS) == 0, ERRS[:6])
        ok('window.__DS_ERRS 0', len(errs['dsErrs']) == 0, errs['dsErrs'][:6])
        bads = [x for x in BAD if 'favicon' not in x]
        ok('HTTP 4xx/5xx 0', len(bads) == 0, bads[:5])
        b.close()
finally:
    if srv:
        srv.terminate()

print('\n==== SUMMARY ====')
bad = [r for r in RESULTS if not r[0]]
print(f'{len(RESULTS)-len(bad)}/{len(RESULTS)} passed')
for r in bad:
    print('FAILED:', r[1], r[2])
sys.exit(1 if bad else 0)
