#!/usr/bin/env python3
"""v44 검증 — QA 버그 8건(B1~B8) + UX 3건 + 신규 4대 콘텐츠 + 옛 세이브 + 화면/라이브.

사용:
  python3 scripts/v44_check.py [출력폴더] [all|bug|ux|content|oldsave|rotate|live]

  bug      : B1 타워 2층 0:1 즉시 적용 & 다음 리그 0:0 · B2 감독 교체 버튼 · B3 선수 이름
             B4 이적시장 그리드 · B5 매치데이 수익 · B6 보드진 0R · B7 용어/브랜딩/협상 · B8 하프타임 체력 예상
  ux       : 초반 모멘텀 18 · 정원 18/18 원클릭 동선 · S매치 구분 헤더·최소 글자 크기
  content  : 숙적(전적·보상) · 경기 미션(모멘텀 +25·재료/MP) · U-18 리그·MVP 승격식 · 개인상 레이스
  oldsave  : v43 세이브(v44 필드 없음) 로드 보정
  rotate   : 390×844 세로 회전 안내
  live     : 라이브 URL(env URL)에서 90분 완주 · 오류 0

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
PORT = int(os.environ.get('PORT', '8264'))
OUT = sys.argv[1] if len(sys.argv) > 1 else f'{ROOT}/preview/v44'
MODE = sys.argv[2] if len(sys.argv) > 2 else 'all'
os.makedirs(OUT, exist_ok=True)
LIVE = os.environ.get('URL')
URL = LIVE or f'http://127.0.0.1:{PORT}/index.html?v=44&b=46'
TAG = 'v44-live' if LIVE else 'v44'

srv = None
if not LIVE:
    srv = subprocess.Popen([sys.executable, '-m', 'http.server', str(PORT), '--bind', '127.0.0.1'], cwd=ROOT,
                           stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    time.sleep(1.2)

RESULTS = []
ERRS = []
BAD = []


def ok(name, cond, detail=''):
    RESULTS.append((bool(cond), name, detail))
    print(('PASS ' if cond else 'FAIL ') + name + (' — ' + str(detail)[:240] if detail != '' else ''))


def shot(pg, name):
    pg.screenshot(path=f'{OUT}/{name}.png')


def goto(pg):
    pg.goto(URL, wait_until='networkidle')
    time.sleep(0.9)


def clear_modals(pg):
    pg.evaluate("""() => {
      const m = document.querySelector('#modal'); if (m) { m.className = ''; m.innerHTML = ''; m.removeAttribute('data-report'); }
      const o = document.querySelector('#m-overlay'); if (o) { o.innerHTML = ''; o.className = ''; }
    }""")


def fresh(pg):
    pg.evaluate("try { localStorage.clear(); } catch (e) {}")
    goto(pg)
    pg.evaluate("""() => {
      const s = DS.game.state();
      s.guide.hidden = true; s.guide.open = false;
      s.tut = { done: true, step: 0, runs: 1 };
      s.money = 60000; s.condition = 95; s.smatchTickets = 6;
      DS.game.renderAll();
    }""")
    time.sleep(0.3)
    # 엔진 단독 검증용 캔버스(#m-pitch)를 만들기 위해 한 번 킥오프했다가 즉시 멈춘다
    pg.evaluate("DS.game.setTab('home')")
    try:
        pg.click('#screen-home [data-act="kickoff"]', timeout=3000)
        time.sleep(1.6)
    except Exception:
        pass
    pg.evaluate("() => { if (DS.Match.running) { DS.Match.stop(); } }")
    time.sleep(0.3)
    clear_modals(pg)


def collect(pg):
    return {'dsErrs': pg.evaluate('window.__DS_ERRS || []'), 'pyErrs': ERRS[:]}


try:
    with sync_playwright() as pw:
        b = pw.chromium.launch(executable_path=CHROME, args=['--no-sandbox', '--autoplay-policy=no-user-gesture-required'])
        ctx = b.new_context(viewport={'width': 844, 'height': 390}, device_scale_factor=2)
        pg = ctx.new_page()
        pg.on('pageerror', lambda e: ERRS.append(str(e)))
        pg.on('console', lambda m: ERRS.append('console:' + m.text) if m.type == 'error' else None)
        pg.on('response', lambda r: BAD.append(str(r.status) + ' ' + r.url) if r.status >= 400 else None)

        # 라이브/단일 모드도 페이지를 먼저 연다
        if MODE not in ('all',):
            goto(pg)

        # ── 0. 버전 문자열 ─────────────────────────────────────────
        if MODE in ('all', 'bug'):
            goto(pg)
            ver = pg.evaluate("""() => ({
              scripts: [...document.querySelectorAll('script[src]')].map(s => s.getAttribute('src')),
              css: document.querySelector('link[rel=stylesheet]').getAttribute('href'),
              manifest: document.querySelector('link[rel=manifest]').getAttribute('href'),
              title: document.title
            })""")
            ok('index.html ?v=44&b=46 통일', all('v=44&b=46' in x for x in ver['scripts']) and 'v=44&b=46' in ver['css'] and 'v=44&b=46' in ver['manifest'], ver['scripts'])
            ok('title v44', 'v44' in ver['title'], ver['title'])

        # ── B1 핸디캡 즉시 적용 & 누수 없음 ────────────────────────
        if MODE in ('all', 'bug'):
            fresh(pg)
            r = pg.evaluate("""() => {
              const G = DS.game, M = DS.Match, out = {};
              const q2 = G.qaCfg('tower', { floor: 2 });
              M.start(q2.cfg);
              out.t2 = { away: M.awayScore, home: M.homeScore, hc: M.v44().handicap, name: q2.cfg.awayShort };
              M.stop();
              const ql = G.qaCfg('league');
              M.start(ql.cfg);
              out.league = { away: M.awayScore, home: M.homeScore, hc: M.v44().handicap };
              M.stop();
              const q1 = G.qaCfg('tower', { floor: 1 });
              M.start(q1.cfg);
              out.t1 = { away: M.awayScore, hc: M.v44().handicap };
              M.stop();
              return out;
            }""")
            ok('B1 타워 2층 0:1 즉시 적용', r['t2']['away'] == 1 and r['t2']['hc'] == 1, r['t2'])
            ok('B1 다음 리그 0:0 (핸디캡 누수 없음)', r['league']['away'] == 0 and r['league']['hc'] == 0, r['league'])
            ok('B1 타워 1층 핸디캡 없음', r['t1']['away'] == 0 and r['t1']['hc'] == 0, r['t1'])
            ok('B7 타워 팀명 +N 제거', '+' not in (r['t2']['name'] or ''), r['t2']['name'])

        # ── B2 · B3 클럽 구단 화면 ────────────────────────────────
        if MODE in ('all', 'bug'):
            fresh(pg)
            pg.evaluate("DS.game.setTab('club'); DS.game.viewClub('team')")
            time.sleep(0.5)
            lay = pg.evaluate("""() => {
              const btn = document.querySelector('#screen-club [data-act="mgrmodal"].btn');
              const card = btn ? btn.closest('.card') : null;
              const rb = btn ? btn.getBoundingClientRect() : null, rc = card ? card.getBoundingClientRect() : null;
              const rows = [...document.querySelectorAll('#screen-club .rs-grid .rs-row')].slice(0, 4).map(r => {
                const nm = r.querySelector('.rs-nm');
                const nb = nm.getBoundingClientRect();
                return { name: nm.innerText.trim(), w: Math.round(nb.width), sw: nm.scrollWidth, h: Math.round(r.getBoundingClientRect().height) };
              });
              const grid = document.querySelector('#screen-club .rs-grid');
              return {
                mgr: btn ? { right: Math.round(rb.right), cardRight: Math.round(rc.right), inside: rb.right <= rc.right + 0.5, h: Math.round(rb.height) } : null,
                rows, cols: grid ? getComputedStyle(grid).gridTemplateColumns : '',
                overflowX: document.querySelector('#screen-club').scrollWidth > document.querySelector('#screen-club').clientWidth + 1
              };
            }""")
            ok('B2 [감독 교체] 카드 안에 있음', lay['mgr'] and lay['mgr']['inside'] and lay['mgr']['h'] > 12, lay['mgr'])
            ok('B3 선수 이름 말줄임 없음', lay['rows'] and all(x['name'] and x['sw'] <= x['w'] + 1 and len(x['name']) > 3 for x in lay['rows']), lay['rows'])
            ok('B3 명부 1열·2행', len(lay['cols'].split(' ')) == 1 and bool(lay['rows']) and lay['rows'][0]['h'] >= 26, {'cols': lay['cols'], 'h': lay['rows'][0]['h'] if lay['rows'] else 0})
            ok('클럽 가로 넘침 없음', not lay['overflowX'], '')
            shot(pg, f'{TAG}-b2b3-club-team-844x390')

        # ── B4 이적시장 그리드 ────────────────────────────────────
        if MODE in ('all', 'bug'):
            pg.evaluate("DS.game.setTab('shop')")
            time.sleep(0.5)
            sp = pg.evaluate("""() => {
              const sc = document.querySelector('#screen-shop');
              const cs = getComputedStyle(sc);
              const cards = [...sc.children].map(c => { const r = c.getBoundingClientRect(); return { cls: c.className, x: Math.round(r.left), y: Math.round(r.top), w: Math.round(r.width), h: Math.round(r.height) }; });
              const head = cards.find(c => c.cls.includes('mkt-head'));
              const list = cards.find(c => c.cls.includes('mkt-card'));
              const mine = cards.find(c => c.cls.includes('mkt-mine'));
              return { cols: cs.gridTemplateColumns, head, list, mine, cards, overflowX: sc.scrollWidth > sc.clientWidth + 1 };
            }""")
            ok('B4 이적시장 2열 그리드', len(sp['cols'].split(' ')) == 2, sp['cols'])
            ok('B4 매물 카드가 오른쪽 세로 기둥', sp['list'] and sp['list']['w'] > 300 and sp['list']['x'] > sp['head']['x'] + 300, sp['list'])
            ok('B4 머리 카드 아래 왼쪽부터 카드 채움(514px 공백 없음)', sp['mine'] and sp['mine']['y'] <= sp['head']['y'] + sp['head']['h'] + 14 and sp['mine']['x'] <= sp['head']['x'] + 4, [sp['head'], sp['mine']])
            ok('이적시장 가로 넘침 없음', not sp['overflowX'], '')
            shot(pg, f'{TAG}-b4-market-844x390')

        # ── B5 · B6 · B7 결과서/보드진/용어 ───────────────────────
        if MODE in ('all', 'bug'):
            fresh(pg)
            rep = pg.evaluate("""() => {
              const G = DS.game, S = G.state(), M = DS.Match;
              const q = G.qaCfg('league');
              M.start(q.cfg);
              M.qaSim();
              const r = S.lastReport;
              return { hasReport: !!r, income: r && r.v42 && r.v42.income, comp: r && r.competition };
            }""")
            time.sleep(0.8)
            txt = pg.evaluate("() => document.querySelector('#modal').innerText")
            ok('B5 매치데이 수익 라벨 분리', '매치데이 수익' in txt, txt[txt.find('매치데이'):txt.find('매치데이') + 30])
            ok('B5 관중 N명 별도 행', '관중' in txt, '')
            ok('B7 결과서 브랜딩 2부 리그', ('2부 리그' in txt or '1부 리그' in txt) and '도트 리그' not in txt, rep['comp'])
            shot(pg, f'{TAG}-b5-report-844x390')
            clear_modals(pg)
            pg.evaluate("""() => {
              const S = DS.game.state();
              S.round = 0; S.seasonOver = false;
              S.table.forEach(r => { r.p = 0; r.w = 0; r.d = 0; r.l = 0; r.gf = 0; r.ga = 0; r.pts = 0; });
              DS.game.setTab('club'); DS.game.viewClub('record');
            }""")
            time.sleep(0.5)
            board = pg.evaluate("""() => {
              const c = [...document.querySelectorAll('#screen-club .card')].find(x => x.innerText.includes('보드진 시즌 목표'));
              return { rows: [...c.querySelectorAll('.bg-row')].map(r => r.innerText.replace(/\\n/g, ' | ')), text: c.innerText };
            }""")
            ok('B6 0R 보드진 순위 — 표시', '시즌 시작 전' in board['text'] and '현재 —' in board['text'], board['rows'][:2])
            ok('B6 0R 54% 잔재 없음', '54%' not in board['text'], board['text'][:100])
            shot(pg, f'{TAG}-b6-board-844x390')
            terms = pg.evaluate("""() => {
              const G = DS.game, S = G.state();
              const p = S.squad[0];
              S.money = 99999;
              G.setTab('club'); G.viewClub('team');
              const sel = document.getElementById('train-player');
              if (sel) { sel.value = p.id; sel.dispatchEvent(new Event('change', { bubbles: true })); }
              G.act('trainmenu', (() => { const bt = document.createElement('button'); bt.setAttribute('data-k', 'shoot'); return bt; })());
              G.act('trainmenu', (() => { const bt = document.createElement('button'); bt.setAttribute('data-k', 'pass'); return bt; })());
              G.act('trainrun', document.createElement('button'));
              const toastTxt = (document.getElementById('toast') || {}).innerText || '';
              const story = DS.storyFor ? DS.storyFor(p, '꼬마일레븐 FC') : '';
              return { toast: toastTxt, story: story, hasBrace: story.indexOf('{') >= 0 };
            }""")
            ok('B7 특훈 토스트 [특훈 대성공]', ('특훈 대성공' in terms['toast'] or '특훈 완료' in terms['toast']) and '각성' not in terms['toast'], terms['toast'])
            ok('B7 선수 스토리 성향 문장 연결', '성향은' in terms['story'] and not terms['hasBrace'], terms['story'][-46:])
            nego = pg.evaluate("""() => {
              const G = DS.game;
              G.setTab('shop');
              const t = G.ensureMarket();
              const L = t.listings[0];
              if (!L) { return { none: true }; }
              L.negoTries = 3;
              G.renderAll();
              const btn = [...document.querySelectorAll('#screen-shop [data-act="nego"]')].find(x => x.getAttribute('data-id') === L.id);
              const L2 = t.listings[1] || null;
              if (L2) { L2.negotiated = 1; G.renderAll(); }
              const btn2 = L2 ? [...document.querySelectorAll('#screen-shop [data-act="nego"]')].find(x => x.getAttribute('data-id') === L2.id) : null;
              return { label: btn ? btn.innerText : '', disabled: btn ? btn.disabled : null, label2: btn2 ? btn2.innerText : '' };
            }""")
            ok('B7 협상 버튼 상태 일치(소진/완료)', nego.get('none') or (nego['label'] == '협상 소진' and nego['disabled']), nego)

        # ── B8 하프타임 추천서 — 체력 76~78%도 위험군 ─────────────
        if MODE in ('all', 'bug'):
            adv = pg.evaluate("""() => {
              const G = DS.game, S = G.state();
              if (!document.getElementById('m-overlay')) {
                const d = document.createElement('div'); d.id = 'm-overlay'; document.body.appendChild(d);
              }
              const lineup = S.lineup.map((id, i) => {
                const p = S.squad.find(x => x.id === id) || S.squad[i];
                return { id: p.id, name: p.name, pos: p.pos, role: '', number: 0, ovr: DS.ratingOf(p),
                         rating: 6.2, stam: i === 3 ? 77 : 90, yellows: 0, apt: p.apt, aptSlot: 6, aptBest: 6 };
              });
              const bench = S.bench.map((id, i) => { const p = S.squad.find(x => x.id === id) || S.squad[i];
                const same = lineup.find(x => x.pos === p.pos) || lineup[3];
                return { id: p.id, name: p.name, pos: p.pos, number: 0, ovr: (same ? same.ovr : DS.ratingOf(p)) - 1, apt: p.apt, used: false }; });
              /* 76% 예상 종료 체력 = 100 - (100-77)/46*(90-46) ≈ 55% 근처 */
              G.advicePreview({ minute: 46, score: [0, 0], subsLeft: 5, subsMax: 5, subs: [], halftime: true, onPitch: lineup, bench: bench });
              const ov = document.getElementById('m-overlay');
              const rows = [...document.querySelectorAll('#m-overlay .adv-row')].map(r => String(r.innerText || '').replace(/[ ;]+/g, ' '));
              const none = document.querySelector('#m-overlay .adv-none');
              return { rows, none: none ? none.innerText : '', ovCls: ov ? ov.className : 'none', len: ov ? ov.innerHTML.length : -1,
                       nBench: bench.length, nPitch: lineup.length,
                       proj: G.projStam({ stam: 77 }, 46), proj88: G.projStam({ stam: 88 }, 46) };
            }""")
            print('B8 RAW', adv)
            ok('B8 체력 77% → 후반 위험군 추천', any('후반 체력 위험' in r for r in adv['rows']), adv)
            pg.evaluate("() => { const o = document.querySelector('#m-overlay'); if (o) { o.innerHTML = ''; o.className = ''; } }")
            ok('B8 예상 종료 체력 계산(77→55 이하)', adv['proj'] <= 55 and adv['proj88'] > 55, {'proj77': adv['proj'], 'proj88': adv['proj88']})
            shot(pg, f'{TAG}-b8-advice-844x390')
            clear_modals(pg)

        # ── UX1 초반 모멘텀 · UX2 정원 18/18 · UX3 S매치 헤더 ─────
        if MODE in ('all', 'ux'):
            fresh(pg)
            mom = pg.evaluate("""() => {
              const G = DS.game, M = DS.Match, S = G.state();
              const q = G.qaCfg('league');
              M.start(q.cfg);
              const h = M.hudNow();
              const st = { base: M.v44().baseMomentum, mom: h.momentum, mission: h.mission, cards: DS.CARDS.map(c => c.cost) };
              M.stop();
              return st;
            }""")
            ok('UX1 경기 시작 모멘텀 15~20', 15 <= mom['base'] <= 20 and mom['mom'] >= 15, mom)
            ok('UX1 킥오프에 미션 1개 배정', bool(mom.get('mission')), mom.get('mission'))
            ok('UX1 최저 코스트 카드보다 시작 모멘텀이 근접', min(mom['cards']) <= mom['base'] + 2, {'minCost': min(mom['cards']), 'base': mom['base']})
            full = pg.evaluate("""() => {
              const G = DS.game, S = G.state();
              S.money = 99999;
              const t = G.ensureMarket();
              const before = S.squad.length;
              const L = t.listings[0];
              G.act('sign', (() => { const bt = document.createElement('button'); bt.setAttribute('data-id', L.id); return bt; })());
              const sheet = document.querySelector('#modal .sheet');
              const btns = [...document.querySelectorAll('#modal [data-act="releasefor"]')];
              return { squad: before, sheet: !!sheet, title: sheet ? sheet.innerText.split('\\n')[0] : '', rows: btns.length,
                       pending: btns.length ? btns[0].getAttribute('data-pending') : '' };
            }""")
            ok('UX2 정원 18/18 → 방출 선택 화면', full['squad'] == 18 and full['sheet'] and full['rows'] >= 3, {k: full[k] for k in ('squad', 'title', 'rows', 'pending')})
            cont = pg.evaluate("""() => {
              const G = DS.game, S = G.state();
              const btn = document.querySelector('#modal [data-act="releasefor"]');
              const money0 = S.money;
              if (btn) { btn.click(); }
              return { squad: S.squad.length, moneyUp: S.money > money0, toast: (document.getElementById('toast') || {}).innerText || '' };
            }""")
            ok('UX2 방출 → 즉시 정리 후 영입까지 한 번에', cont['squad'] == 18 and '영입 완료' in cont['toast'], cont)
            shot(pg, f'{TAG}-ux2-squadfull-844x390')
            clear_modals(pg)
            pg.evaluate("DS.game.setTab('smatch')")
            time.sleep(0.5)
            sm = pg.evaluate("""() => ({
              groups: [...document.querySelectorAll('#screen-smatch .sm-group')].map(x => x.innerText.split(String.fromCharCode(10)).join(' ')),
              overflowX: document.querySelector('#screen-smatch').scrollWidth > document.querySelector('#screen-smatch').clientWidth + 1
            })""")
            ok('UX3 S매치 4구역 헤더', len(sm['groups']) == 4 and all(any(k in g for g in sm['groups']) for k in ['테마', '타워', '연습', 'PvP']), sm['groups'])
            ok('S매치 가로 넘침 없음', not sm['overflowX'], '')
            shot(pg, f'{TAG}-ux3-smatch-844x390')
            pg.evaluate("DS.game.setTab('club'); DS.game.viewClub('team')")
            time.sleep(0.4)
            fs = pg.evaluate("""() => {
              const p = document.querySelector('#screen-club .rs-grid .rs-pot');
              const l = document.querySelector('#screen-club .rs-grid .rs-lk');
              const m = document.querySelector('#screen-club .mkt .fee span');
              return { pot: p ? parseFloat(getComputedStyle(p).fontSize) : 0, lk: l ? parseFloat(getComputedStyle(l).fontSize) : 0 };
            }""")
            ok('UX3 명부 보조 글자 ≥9.5px', fs['pot'] >= 9.5 and fs['lk'] >= 9.5, fs)

        # ── 신규 4대 콘텐츠 ──────────────────────────────────────
        if MODE in ('all', 'content'):
            fresh(pg)
            rv = pg.evaluate("""() => {
              const G = DS.game, S = G.state();
              const w = G.v44();
              G.setTab('home');
              const card = [...document.querySelectorAll('#screen-home .rival-card')];
              return { rival: w.rival, hist: w.rivalHist, cards: card.length, txt: card[0] ? card[0].innerText.split(String.fromCharCode(10)).join(' ') : '',
                       teams: w.reserve.teams.length };
            }""")
            ok('C1 시즌 숙적 구단 지정', rv['rival'] and rv['rival']['name'] and rv['cards'] == 1, {'rival': (rv['rival'] or {}).get('name'), 'txt': rv['txt'][:80]})
            ok('C3 U-18 리그 8팀', rv['teams'] == 8, rv['teams'])
            shot(pg, f'{TAG}-c1-rival-844x390')
            rvw = pg.evaluate("""() => {
              const G = DS.game, S = G.state(), M = DS.Match;
              const rv = G.rival();
              /* 숙적과의 리그 경기를 실제 정산 경로로 돌린다 */
              const q0 = G.qaCfg('league');
              S.v44.rival = { id: q0.oppId, name: q0.cfg.awayName, short: q0.cfg.awayShort, strength: q0.oppStrength,
                              emblem: q0.cfg.awayEmblem, kit: q0.cfg.awayKit, season: S.season };
              const q = G.qaCfg('league');
              M.start(q.cfg);
              M.qaSim();
              const rep = S.lastReport;
              return { isRival: !!(rep && rep.v44 && rep.v44.rival), rival: rep && rep.v44 && rep.v44.rival,
                       hist: G.rivalHist(), mor: S.morale, items: G.v42().items.book, gf: rep.homeScore, ga: rep.awayScore };
            }""")
            time.sleep(0.6)
            ok('C1 숙적전 결과서·전적 반영', rvw['isRival'] and rvw['hist']['w'] + rvw['hist']['d'] + rvw['hist']['l'] == 1, rvw['rival'])
            clear_modals(pg)
            mis = pg.evaluate("""() => {
              const G = DS.game, S = G.state(), M = DS.Match;
              let out = null;
              for (let t = 0; t < 3; t++) {
                const q = G.qaCfg('league');
                M.start(q.cfg);
                const m0 = M.setMissionForQA('clean60');
                M.qaSim();
                const rep = S.lastReport;
                const mm = rep && rep.v44 && rep.v44.mission;
                out = { started: !!m0, report: mm, doneCount: S.v44.mission.done || 0, items: G.v42().items, mp: G.mp() };
                if (mm && mm.done) { break; }
              }
              return out;
            }""")
            time.sleep(0.5)
            ok('C2 경기 미션 제시·달성 판정', mis['started'] and mis['report'] is not None, mis.get('report'))
            rep_m = mis.get('report') or {}
            ok('C2 미션 판정이 결과서·보상에 반영', bool(rep_m) and ((rep_m.get('done') and rep_m.get('granted') and mis['doneCount'] >= 1) or (rep_m.get('failed') and not rep_m.get('done') and rep_m.get('value') == 0)), {'doneCount': mis['doneCount'], 'report': rep_m})
            shot(pg, f'{TAG}-c2-mission-result-844x390')
            clear_modals(pg)
            u18 = pg.evaluate("""() => {
              const G = DS.game, S = G.state();
              const y = S.youth.intake;
              /* v46 — 유망주는 새로 들어오면 자동 등록된다. 이미 켜져 있는 선수를 토글하면
                 오히려 '대기'가 되므로, 상태를 보고 필요한 경우에만 등록한다. */
              if (y[0] && !G.isReserve(y[0].id)) { G.youthReserve(y[0].id); }
              if (y[1] && !G.isReserve(y[1].id)) { G.youthReserve(y[1].id); }
              const p0 = G.reservePlayedCount();
              const e = G.playReserveRound();
              const L = G.reserveLeague();
              const me = L.teams.find(t => t.me);
              return { played: me.p, dPlayed: me.p - p0, pts: me.pts, gf: me.gf, ga: me.ga, entry: e ? { gf: e.gf, ga: e.ga, spot: e.spot } : null,
                       top: G.reserveTop(3), mvp: G.reserveMVP() };
            }""")
            ok('C3 U-18 순위표 갱신', u18['dPlayed'] == 1 and u18['entry'] and u18['entry']['spot'], {'played': u18['played'], 'd': u18['dPlayed'], 'spot': (u18['entry'] or {}).get('spot')})
            ok('C3 결과서 U-18 한 줄', bool(u18['entry'] and u18['entry']['spot']), u18['entry'])
            pg.evaluate("DS.game.setTab('club'); DS.game.viewClub('youth')")
            time.sleep(0.5)
            panel = pg.evaluate("""() => {
              const c = [...document.querySelectorAll('#screen-club .card')].find(x => x.innerText.includes('U-18 아카데미 리그'));
              return { found: !!c, rows: c ? c.querySelectorAll('tbody tr').length : 0, txt: c ? c.innerText.split(String.fromCharCode(10)).join(' ').slice(0, 200) : '' };
            }""")
            ok('C3 클럽>유소년 U-18 카드', panel['found'] and panel['rows'] == 8, panel['txt'][:120])
            shot(pg, f'{TAG}-c3-u18-844x390')
            cer = pg.evaluate("""() => {
              const G = DS.game;
              G.openYouthCeremony();
              const sheet = document.querySelector('#modal .sheet');
              const btn = document.querySelector('#modal [data-act="cerpromote"]');
              return { sheet: !!sheet, title: sheet ? sheet.innerText.split('\\n')[0] : '', btn: !!btn, cer: G.youthCeremony() };
            }""")
            ok('C3 유소년 MVP 승격식 시트', cer['sheet'] and cer['btn'], {'title': cer['title'], 'mvp': (cer['cer'] or {}).get('name')})
            shot(pg, f'{TAG}-c3-ceremony-844x390')
            promo = pg.evaluate("""() => {
              const G = DS.game, S = G.state();
              const cer = G.youthCeremony();
              if (S.squad.length >= 18) {
                const weak = S.squad.slice().sort((a, b) => DS.ratingOf(a) - DS.ratingOf(b))[0];
                G.sellPlayer(weak);
              }
              G.openYouthCeremony();
              const n0 = S.squad.length;
              const btn = document.querySelector('#modal [data-act="cerpromote"]');
              if (btn) { btn.click(); }
              return { before: n0, after: S.squad.length, done: (G.youthCeremony() || {}).done, mvp: (cer || {}).name };
            }""")
            ok('C3 승격식 → 1군 승격', promo['done'] and promo['after'] == promo['before'] + 1, promo)
            clear_modals(pg)
            race = pg.evaluate("""() => {
              const G = DS.game, S = G.state();
              G.setTab('home');
              const c = [...document.querySelectorAll('#screen-home .card')].find(x => x.innerText.includes('득점왕 · 도움왕 레이스'));
              const r = G.race();
              return { found: !!c, txt: c ? c.innerText.split(String.fromCharCode(10)).join(' ').slice(0, 220) : '', prog: r.progress,
                       myRank: r.myScorerRank, top: (r.scorers[0] || {}).name, assists: r.assists.length };
            }""")
            ok('C4 개인상 레이스 카드', race['found'] and race['prog'] > 0 and race['assists'] > 0, {'prog': race['prog'], 'top': race['top'], 'txt': race['txt'][:120]})
            shot(pg, f'{TAG}-c4-race-844x390')

        # ── v44 UI 보강: 하프타임 잘림 · 시설명 · 터치 타깃 ────────
        if MODE in ('all', 'ui44'):
            fresh(pg)
            pg.evaluate("DS.game.setTab('club'); DS.game.viewClub('house')")
            time.sleep(0.5)
            fac = pg.evaluate("""() => [...document.querySelectorAll('#screen-club .fac')].map(f => {
              const n = f.querySelector('.fac-name'); const r = n.getBoundingClientRect();
              return { name: n.innerText, ws: getComputedStyle(n).whiteSpace, h: Math.round(r.height), sw: n.scrollWidth, cw: Math.round(r.width) };
            })""")
            long_n = [x for x in fac if len(x['name']) >= 6]
            ok('UI 시설명 말줄임 없음(두 줄 허용)', all(x['ws'] == 'normal' and x['sw'] <= x['cw'] + 1 for x in fac) and any(x['h'] > 11 for x in fac), long_n[:2])
            shot(pg, f'{TAG}-ui-facility-844x390')
            pg.evaluate("DS.game.setTab('squad')")
            time.sleep(0.4)
            tt = pg.evaluate("""() => {
              const b = document.querySelector('#screen-squad .pinfo');
              const seg = document.querySelector('#screen-squad .ctac-seg button');
              const rb = b ? b.getBoundingClientRect() : null, rs = seg ? seg.getBoundingClientRect() : null;
              const af = b ? getComputedStyle(b, '::after') : null;
              return { pinfo: rb ? { w: Math.round(rb.width), h: Math.round(rb.height) } : null,
                       hit: af ? { w: parseFloat(af.width), h: parseFloat(af.height) } : null,
                       seg: rs ? { w: Math.round(rs.width), h: Math.round(rs.height) } : null };
            }""")
            ok('UI (i) 터치 타깃 ≥28px', tt['pinfo'] and tt['hit'] and tt['hit']['w'] >= 28 and tt['hit']['h'] >= 28, tt)
            ok('UI 전술 세그먼트 높이 ≥26px', tt['seg'] and tt['seg']['h'] >= 26, tt['seg'])
            pg.evaluate("DS.game.setTab('home')")
            time.sleep(0.4)
            pg.click('#screen-home [data-act="kickoff"]')
            time.sleep(1.5)
            half = pg.evaluate("""() => {
              if (!DS.Match.running) { return { no: 'match' }; }
              DS.game.openSubs(true);
              const p = document.querySelector('#m-overlay .sub-panel');
              if (!p) { return { no: 'panel' }; }
              const btns = [...p.querySelectorAll('button')].map(b => Math.round(b.getBoundingClientRect().bottom));
              return { vh: window.innerHeight, panelBottom: Math.round(p.getBoundingClientRect().bottom),
                       maxBtnBottom: Math.max.apply(null, btns), scrolls: p.scrollHeight > p.clientHeight + 1 };
            }""")
            ok('UI 하프타임 교체창 하단 버튼 잘림 없음', half.get('vh') and half['maxBtnBottom'] <= half['vh'], half)
            shot(pg, f'{TAG}-ui-halftime-844x390')
            pg.evaluate("() => { if (DS.Match.running) { DS.Match.stop(); } }")
            clear_modals(pg)

        # ── 옛 세이브(v43) 호환 ──────────────────────────────────
        if MODE in ('all', 'oldsave'):
            fresh(pg)
            old = pg.evaluate("""() => {
              const G = DS.game, S = G.state();
              S.money = 12345;
              G.save();
              const raw = JSON.parse(localStorage.getItem(G.saveKey));
              delete raw.v44;                        /* v43 세이브 = v44 필드 없음 */
              delete raw.reserve.spot;
              raw.squad.forEach(p => { delete p.pass; });   /* v41 이전 흔적도 함께 */
              localStorage.setItem(G.saveKey, JSON.stringify(raw));
              return { had: !!raw, season: raw.season, money: raw.money };
            }""")
            goto(pg)
            time.sleep(0.6)
            back = pg.evaluate("""() => {
              const G = DS.game, S = G.state();
              const w = G.v44();
              return { money: S.money, season: S.season, rival: w.rival && w.rival.name, teams: w.reserve ? w.reserve.teams.length : 0,
                       log: S.log.slice(-2) };
            }""")
            ok('옛 세이브 진행 보존', back['money'] == 12345, {'money': back['money'], 'season': back['season']})
            ok('옛 세이브 v44 보정(숙적·U-18)', bool(back['rival']) and back['teams'] == 8, {'rival': back['rival'], 'teams': back['teams']})

        # ── 세로 회전 안내 ───────────────────────────────────────
        if MODE in ('all', 'rotate'):
            pg2 = ctx.new_page()
            pg2.set_viewport_size({'width': 390, 'height': 844})
            pg2.goto(URL, wait_until='networkidle')
            time.sleep(0.8)
            rot = pg2.evaluate("""() => { const r = document.getElementById('rotate');
                return { display: getComputedStyle(r).display, opacity: getComputedStyle(r).opacity }; }""")
            ok('390×844 세로 회전 안내', rot['display'] == 'flex' and float(rot['opacity']) > 0.5, rot)
            pg2.screenshot(path=f'{OUT}/{TAG}-rotate-390x844.png')
            pg2.close()

        # ── 라이브 90분 완주 ─────────────────────────────────────
        if MODE in ('all', 'live') and LIVE:
            pg.click('#tabbar button[data-tab="home"]')
            time.sleep(0.4)
            pg.click('#screen-home [data-act="kickoff"]')
            time.sleep(2.2)
            for _ in range(8):
                el = pg.query_selector('[data-act="tutskip"]') or pg.query_selector('[data-act="tutnext"]')
                if not el:
                    break
                el.click()
                time.sleep(0.4)
            pg.click('#screen-match [data-act="speed"][data-v="3"]')
            t0 = time.time()
            ht = False
            while time.time() - t0 < 200:
                st = pg.evaluate("() => ({ run: DS.Match.running, ht: !!DS.Match.halftime, ph: DS.Match.phase, c: DS.Match.clock })")
                if st['ht'] and not ht:
                    adv = pg.query_selector('#m-overlay [data-act="advstart"]')
                    if adv:
                        adv.click()
                    else:
                        sk = pg.query_selector('#m-overlay [data-act="halftimeskip"]')
                        if sk:
                            sk.click()
                    ht = True
                    time.sleep(0.8)
                    continue
                if st['ph'] == 'ended' or not st['run']:
                    break
                time.sleep(0.8)
            time.sleep(1.5)
            fin = pg.evaluate("() => ({ ph: DS.Match.phase, c: DS.Match.clock, h: DS.Match.homeScore, a: DS.Match.awayScore, ds: window.__DS_ERRS })")
            ok('라이브 90분 완주', fin['ph'] == 'ended' and fin['c'] >= 89, fin)
            ok('라이브 경기 오류 0', len(fin['ds']) == 0, fin['ds'][:3])
            shot(pg, f'{TAG}-live-fullmatch-844x390')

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
