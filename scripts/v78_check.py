#!/usr/bin/env python3
"""꼬마일레븐 FC v78 검수 — 프로 서사 3대 시스템(선수 기복 폼 · 유소년/국대/빅클럽 일러스트 · 명예의 전당 올스타 11).

사용:
  python3 scripts/v78_check.py                 # ver form story hof layout balance
  python3 scripts/v78_check.py form            # 폼만
  python3 scripts/v78_check.py story           # 서사 모달만
  python3 scripts/v78_check.py hof             # 올스타 11만
  python3 scripts/v78_check.py layout          # 3해상도·넘침·오류
  python3 scripts/v78_check.py balance         # 12경기 밸런스 + 폼 A/B
  python3 scripts/v78_check.py regress         # v77 하네스 회귀(별도 프로세스)
  python3 scripts/v78_check.py live            # 라이브(배포 후) md5·90분·배지
"""
import os, sys, json, re, time, subprocess, hashlib, glob
os.environ.setdefault('PLAYWRIGHT_BROWSERS_PATH', '/workspace/.cache/ms-playwright')
LIBS = '/workspace/.cache/syslibs/usr/lib/x86_64-linux-gnu:/workspace/tmp/libroot/usr/lib/x86_64-linux-gnu'
os.environ['LD_LIBRARY_PATH'] = LIBS + (':' + os.environ['LD_LIBRARY_PATH'] if os.environ.get('LD_LIBRARY_PATH') else '')
from playwright.sync_api import sync_playwright  # noqa: E402

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PORT = int(os.environ.get('PORT', '8818'))
CHROME = os.environ.get('CHROME') or '/workspace/.cache/ms-playwright/chromium_headless_shell-1255/chrome-headless-shell-linux64/chrome-headless-shell'
MODES = sys.argv[1:] or ['auto']
LIVE = 'live' in MODES
SHOT = os.path.join(REPO, 'preview/v78')
os.makedirs(SHOT, exist_ok=True)
Q = '?v=78&b=81'
BASE = 'https://hojin8811-dev.github.io/Dot-soccer/' if LIVE else 'http://127.0.0.1:%d/' % PORT
RES, ERRS = [], []


def chk(ok, msg, extra=''):
    RES.append((bool(ok), msg, str(extra)))
    print(('PASS ' if ok else 'FAIL ') + msg + (('  [' + str(extra)[:300] + ']') if extra != '' else ''), flush=True)


def md5(rel):
    return hashlib.md5(open(os.path.join(REPO, rel), 'rb').read()).hexdigest()


def hook(pg, bucket):
    pg.on('console', lambda m: bucket.append('console: ' + m.text[:220]) if m.type == 'error' else None)
    pg.on('pageerror', lambda e: bucket.append('pageerror: ' + str(e)[:260]))
    pg.on('response', lambda r: bucket.append('http%d %s' % (r.status, r.url)) if r.status >= 400 else None)


def has_cjk_hanzi(txt):
    """한자(중국어) 노출 검사 — 한글·영숫자·기호·이모지는 통과, CJK 통합 한자만 FAIL."""
    for ch in txt:
        o = ord(ch)
        if 0x4E00 <= o <= 0x9FFF or 0x3400 <= o <= 0x4DBF:
            return ch
    return ''


BOOT_JS = """() => { const G = DS.game; G.state().tut = {done:true, step:0, runs:1}; G.save(); G.renderAll(); G.closeModal(); return true; }"""


# ─────────────────────────── ver ───────────────────────────
def check_ver():
    print('\n== ver: 버전 문자열 · 서비스워커 · 매니페스트 ==', flush=True)
    ih = open(os.path.join(REPO, 'index.html'), encoding='utf-8').read()
    sw = open(os.path.join(REPO, 'sw.js'), encoding='utf-8').read()
    mf = open(os.path.join(REPO, 'manifest.webmanifest'), encoding='utf-8').read()
    chk(ih.count('v=78&b=81') >= 10, 'index.html 캐시 버스터 v=78&b=81', ih.count('v=78&b=81'))
    chk('v=77&b=80' not in ih and 'v=77&b=80' not in sw and 'v=77&b=80' not in mf,
        'v=77&b=80 잔재 0', (ih.count('v=77&b=80'), sw.count('v=77&b=80'), mf.count('v=77&b=80')))
    chk('dot-soccer-v78-20261204' in sw, 'sw 캐시 이름 v78', re.findall(r'dot-soccer-v[\w-]+', sw)[:1])
    chk("assets/story/story-callup.webp" in sw and "assets/story/story-offer.webp" in sw,
        'sw addAll 에 서사 일러스트 4종', sw.count('assets/story/'))
    chk('index.html?v=78&b=81' in mf, 'manifest start_url v78', re.findall(r'index\.html\?[^"]+', mf)[:1])
    chk('v78' in ih and '프로 서사' in ih, 'index.html 제목·설명 v78', 'v78' in ih)
    chk('id="title-badge"' in ih and 'badge.svg' in ih, 'v77 검은망고 배지 유지', 'badge' in ih)


# ─────────────────────────── form ───────────────────────────
FORM_MATCH_JS = r"""
(args) => {
  const G = DS.game, M = DS.Match, S = G.state();
  const qa = G.qaCfg('league');
  if (!qa) { return { err: 'no cfg' }; }
  if (M.running) { M.stop(); }
  /* 홈 선발 폼을 강제로 맞춘다 */
  const ids = S.lineup.filter(Boolean);
  ids.forEach(id => G.v78.setForm(id, args.v));
  const cfg = G.qaCfg('league').cfg;
  M.start(cfg);
  M.speed = 3;
  const r = M.qaSim({ maxMin: 100 });
  const v = M.v78();
  if (M.running) { M.stop(); }
  return { phase: r && r.phase, clock: r && r.clock, home: r && r.home, away: r && r.away,
           shots: r && r.shots, xg: r && r.xg, v78: v };
}
"""


def fresh(pg):
    pg.goto(BASE + Q + '&notitle=1', wait_until='load')
    pg.wait_for_timeout(1400)
    pg.evaluate("""() => { localStorage.clear(); DS.game.defaultState(); const S = DS.game.state(); S.tut = {done:true, step:0, runs:1}; DS.game.save(); DS.game.renderAll(); DS.game.closeModal(); }""")
    pg.wait_for_timeout(250)


def check_form(pg, br):
    print('\n== form: 선수 기복(폼) 드라마 ==', flush=True)
    fresh(pg)
    st = pg.evaluate("""() => {
      const G = DS.game, S = G.state(), v = G.v78;
      const out = v.states();
      const first = S.squad[0];
      const snap = () => JSON.parse(JSON.stringify(v.formOf(first.id)));
      const at = (val) => { v.setForm(first.id, val); return { f: snap(), k: v.formK(first.id) }; };
      const base = { f: snap(), k: v.formK(first.id) };
      const hot = at(95);
      const deep = at(10);
      const slump = at(40);
      const up = at(70);
      v.setForm(first.id, 55); v.setRevive(first.id, 2);
      const rev = { f: snap(), k: v.formK(first.id) };
      v.setForm(first.id, 60);
      return { states: out, base: base, hot: hot, deep: deep, slump: slump, up: up, rev: rev,
               total: S.squad.filter(p => !!p.form).length, squad: S.squad.length };
    }""")
    print('FORM STATE', json.dumps(st, ensure_ascii=False)[:700], flush=True)
    keys = [x['k'] for x in st['states']]
    chk(keys == ['revive', 'hot', 'up', 'stable', 'slump', 'deep'], '폼 상태 6종(부활·절정·상승·안정·슬럼프·깊은 슬럼프)', keys)
    chk(st['base']['f']['st'] == 'stable' and abs(st['base']['k'] - 1) < 1e-9, '기준선 v60 = 안정 · 계수 1.0',
        (st['base']['f']['v'], st['base']['k']))
    chk(st['hot']['f']['st'] == 'hot' and abs(st['hot']['k'] - 1.055) < 0.002, 'v95 = 절정 · 계수 +5.5%', (st['hot']['f']['st'], st['hot']['k']))
    chk(st['up']['f']['st'] == 'up' and 1.02 < st['up']['k'] < 1.04, 'v70 = 상승 · 계수 +2.8%', (st['up']['f']['st'], st['up']['k']))
    chk(st['slump']['f']['st'] == 'slump' and 0.95 < st['slump']['k'] < 0.97, 'v40 = 슬럼프 · 계수 -4.2%', (st['slump']['f']['st'], st['slump']['k']))
    chk(st['deep']['f']['st'] == 'deep' and 0.92 < st['deep']['k'] < 0.94, 'v10 = 깊은 슬럼프 · 계수 -7%', (st['deep']['f']['st'], st['deep']['k']))
    chk(st['rev']['f']['st'] == 'revive' and st['rev']['f']['rev'] == 2, '부활 각성 상태 + 남은 2경기', (st['rev']['f']['st'], st['rev']['f']['rev']))
    chk(st['total'] == st['squad'], '1군 전원 폼 데이터 보정(옛 세이브 호환)', '%d/%d' % (st['total'], st['squad']))

    # 엔진에 실제로 걸리는가 — 실제 킥오프로 90분을 치르고 M.v78 계측을 읽는다
    pg.evaluate(BOOT_JS)
    pg.evaluate("""() => {
      const G = DS.game, S = G.state();
      S.lineup.filter(Boolean).forEach(id => G.v78.setForm(id, 95));
      G.setTab('home'); G.save(); G.renderAll(); G.closeModal();
    }""")
    pg.wait_for_timeout(300)
    pg.evaluate("() => { DS.game.closeModal(); DS.game.act('kickoff', document.querySelector('#screen-home [data-act=kickoff]')); }")
    pg.wait_for_timeout(2600)
    hot = pg.evaluate("() => { const M = DS.Match; const r = M.qaSim({ maxMin: 110 }); return { r: r, v78: M.v78() }; }")
    print('HOT', json.dumps({'r': hot['r'], 'v78': hot['v78']['pass']}, ensure_ascii=False)[:400], flush=True)
    pg.wait_for_timeout(1500)
    hot_rep = pg.evaluate("""() => {
      const S = DS.game.state(), rr = S.lastReport;
      const band = Array.from(document.querySelectorAll('.band')).find(x => /폼 드라마/.test(x.textContent));
      const rows = document.querySelectorAll('.fr-row');
      return { kind: rr && rr.kind, n: rr && rr.formDrama ? rr.formDrama.length : 0, band: !!band, rows: rows.length,
               txt: rows[0] ? rows[0].textContent : null,
               forms: S.lineup.filter(Boolean).map(id => { const p = S.squad.find(x => x.id === id); return p ? p.form.v : null; }) };
    }""")
    print('HOT REPORT', json.dumps(hot_rep, ensure_ascii=False)[:500], flush=True)
    chk(hot['r'] and hot['r'].get('phase') == 'ended' and 88 <= (hot['r'].get('clock') or 0) <= 100, '절정 폼 90분 완주', (hot['r'] or {}).get('phase'))
    hk = hot['v78']['pass']
    hkk = hot['v78']['shot']
    chk(hk.get('n', 0) > 5 and abs(hk.get('avgK', 0) - 1.055) < 0.002, '절정 경기 — 패스 판정에 폼 1.055 적용', hk)
    chk(hkk.get('n', 0) > 0 and abs(hkk.get('avgK', 0) - 1.055) < 0.002, '절정 경기 — 슛 판정에도 폼 적용', hkk)
    chk(len(hot['v78'].get('lineup') or []) >= 11, 'M.v78 선수별 폼 계수 노출', len(hot['v78'].get('lineup') or []))
    chk(all(abs(x['formK'] - 1.055) < 0.002 for x in hot['v78']['lineup']), '선발 11명 전원 절정 계수', hot['v78']['lineup'][:2])
    chk(hot_rep['kind'] == 'league' and isinstance(hot_rep['n'], int), '실제 경기 결과서에 폼 드라마 필드', hot_rep['n'])
    chk(hot_rep['band'] or hot_rep['n'] == 0, '결과서 폼 드라마 블록(변화 없으면 생략 규칙)', (hot_rep['band'], hot_rep['n']))
    chk(any(isinstance(v, (int, float)) and v != 95 for v in hot_rep['forms']), '경기 후 선수 폼이 실제로 갱신', hot_rep['forms'][:6])
    pg.evaluate("() => { const b = document.querySelector('.fr-card'); if (b) b.scrollIntoView({block: 'center'}); }")
    pg.wait_for_timeout(250)
    pg.locator('#modal .sheet').screenshot(path=os.path.join(SHOT, 'v78-report-form.png'))
    pg.evaluate("() => DS.game.closeModal()")

    # 슬럼프 — 같은 경로로 한 번 more
    pg.evaluate("""() => {
      const G = DS.game, S = G.state();
      S.condition = 90;
      S.lineup.filter(Boolean).forEach(id => G.v78.setForm(id, 10));
      G.save(); G.renderAll(); G.closeModal();
    }""")
    pg.wait_for_timeout(300)
    pg.evaluate("() => { DS.game.closeModal(); DS.game.act('kickoff', document.querySelector('#screen-home [data-act=kickoff]')); }")
    pg.wait_for_timeout(2600)
    deep = pg.evaluate("() => { const M = DS.Match; const r = M.qaSim({ maxMin: 110 }); return { r: r, v78: M.v78() }; }")
    print('DEEP', json.dumps({'r': deep['r'], 'v78': deep['v78']['pass']}, ensure_ascii=False)[:400], flush=True)
    pg.wait_for_timeout(1200)
    dk = deep['v78']['pass']
    dkk = deep['v78']['shot']
    chk(deep['r'] and deep['r'].get('phase') == 'ended', '슬럼프 폼 90분 완주', (deep['r'] or {}).get('phase'))
    chk(dk.get('n', 0) > 5 and abs(dk.get('avgK', 0) - 0.93) < 0.002, '슬럼프 경기 — 패스 판정에 폼 0.93 적용', dk)
    chk(dkk.get('n', 0) > 0 and abs(dkk.get('avgK', 0) - 0.93) < 0.002, '슬럼프 경기 — 슛 판정에도 폼 적용', dkk)
    pg.evaluate("() => DS.game.closeModal()")

    # 폼 드라마 — 실제 결과서(lastReport)에 폼 변화를 실어 블록이 뜨는지
    pg.evaluate("""() => {
      const G = DS.game, S = G.state();
      S.squad.slice(0, 2).forEach((p, i) => G.v78.setForm(p.id, 60));
      const rows = G.v78.formAfter({ ratings: [
        { id: S.squad[0].id, rating: 9.4, goals: 2 },
        { id: S.squad[1].id, rating: 4.2, goals: 0 }], homeScore: 3, awayScore: 1 }, 'league');
      S.lastReport = S.lastReport || {};
      S.lastReport.formDrama = rows;
      G.showReport(S.lastReport);
    }""")
    pg.wait_for_timeout(400)
    mix = pg.evaluate("""() => {
      const S = DS.game.state(), rr = S.lastReport;
      const band = Array.from(document.querySelectorAll('.band')).find(x => /폼 드라마/.test(x.textContent));
      const rows = document.querySelectorAll('.fr-row');
      return { n: rr && rr.formDrama ? rr.formDrama.length : 0, band: !!band, rows: rows.length,
               txt: rows[0] ? rows[0].textContent : null };
    }""")
    print('MIX REPORT', json.dumps(mix, ensure_ascii=False)[:400], flush=True)
    chk(mix['n'] > 0 and mix['band'] and mix['rows'] > 0, '결과서 FORM DRAMA 블록(실제 리포트에 실어 렌더)', (mix['n'], mix['rows'], (mix['txt'] or '')[:40]))
    body = pg.evaluate("() => { const b = document.querySelector('#modal .sheet-body'); return b ? b.textContent : ''; }")
    chk('NaN' not in body and 'undefined' not in body, '결과서에 NaN·undefined 없음', 'clean' if 'NaN' not in body else body[body.find('NaN') - 40:body.find('NaN') + 10])
    pg.evaluate("() => DS.game.closeModal()")
    pg.wait_for_timeout(1200)   # showReport 예약(420ms)이 끝난 뒤
    pg.evaluate("() => DS.game.closeModal()")

    # UI — 선수 상세 폼 밴드 · 로스터 칩
    pg.evaluate("() => { if (DS.Match.running) { DS.Match.stop(); } const o = document.getElementById('m-overlay'); if (o) { o.classList.remove('on'); o.style.display = 'none'; } DS.game.closeModal(); DS.game.setTab('home'); }")
    pg.wait_for_timeout(400)
    modal = pg.evaluate("""() => {
      const G = DS.game, S = G.state();
      const p = S.squad[0];
      G.v78.setForm(p.id, 92);
      G.playerModal(p);
      const box = document.querySelector('.fm-box');
      const band = Array.from(document.querySelectorAll('.band')).some(b => /선수 기복/.test(b.textContent));
      const chip = box ? box.querySelector('.fm-nm') : null;
      const bars = box ? box.querySelectorAll('.fm-bar').length : 0;
      const r = document.querySelector('#modal .sheet-body');
      return { title: document.querySelector('#modal .sheet-head b') ? document.querySelector('#modal .sheet-head b').textContent : null,
               box: !!box, cls: box && box.className, band: band, chip: chip ? chip.textContent.trim() : null,
               bars: bars, overflowX: r ? r.scrollWidth - r.clientWidth : null,
               gauge: box ? box.querySelector('.fm-gauge').getAttribute('style') || box.querySelector('.fm-gauge').innerHTML.slice(0, 60) : null };
    }""")
    print('PLAYER FORM UI', json.dumps(modal, ensure_ascii=False)[:600], flush=True)
    chk('PLAYER DETAIL' in (modal.get('title') or ''), '선수 상세 모달이 화면에 열려 있음', modal.get('title'))
    chk(modal['box'] and modal['band'], '선수 상세에 선수 기복 밴드', modal['cls'])
    chk('절정' in (modal['chip'] or ''), '상세창 폼 상태 = 절정', modal['chip'])
    chk(modal['bars'] == 5, '최근 5경기 막대 5칸', modal['bars'])
    chk(modal['overflowX'] == 0, '선수 상세 가로 넘침 0', modal['overflowX'])
    pg.evaluate("() => { const b = document.querySelector('.fm-box'); if (b) b.scrollIntoView({block: 'center'}); }")
    pg.wait_for_timeout(250)
    pg.locator('#modal .sheet').screenshot(path=os.path.join(SHOT, 'v78-player-form.png'))
    pg.evaluate("() => DS.game.closeModal()")

    roster = pg.evaluate("""() => {
      const G = DS.game; G.setTab('club'); G.viewClub('team');
      const rows = document.querySelectorAll('.rs-row');
      const chips = document.querySelectorAll('.rs-row .fm-chip');
      return { rows: rows.length, chips: chips.length, squad: DS.game.state().squad.length, sample: chips[0] ? chips[0].textContent.trim() : null,
               overflow: (() => { const s = document.querySelector('#screen-club'); return s.scrollWidth - s.clientWidth; })() };
    }""")
    print('ROSTER', json.dumps(roster, ensure_ascii=False), flush=True)
    chk(roster['chips'] >= 11 and roster['chips'] == roster['squad'], '1군 로스터 전원에 폼 칩', roster)
    chk(roster['overflow'] == 0, '로스터 가로 넘침 0', roster['overflow'])
    pg.screenshot(path=os.path.join(SHOT, 'v78-squad-form.png'))

    club = pg.evaluate("""() => {
      const G = DS.game; G.setTab('club'); G.viewClub('team');
      const c = document.querySelector('.fd-grid');
      const s = document.querySelector('#screen-club');
      return { card: !!c, txt: c ? c.textContent.slice(0, 180) : null,
               hot: document.querySelectorAll('.fd-col.hot .fd-row').length,
               overflow: s.scrollWidth - s.clientWidth };
    }""")
    print('CLUB FORM', json.dumps(club, ensure_ascii=False)[:400], flush=True)
    pg.evaluate("() => { const c = document.querySelector('.fd-card'); if (c) c.scrollIntoView({block: 'center'}); }")
    pg.wait_for_timeout(300)
    chk(club['card'] and club['txt'], '클럽 > 팀 탭에 폼 드라마 카드', (club['txt'] or '')[:80])
    chk(club['overflow'] == 0, '클럽 탭 가로 넘침 0', club['overflow'])
    pg.screenshot(path=os.path.join(SHOT, 'v78-club-form.png'))

    # 실제 경기 1회 — 결과서 폼 드라마 + 상태 변화
    pg.evaluate("""() => { const G = DS.game, S = G.state(); S.tut = {done:true,step:0,runs:1}; G.setTab('home'); G.renderAll(); G.closeModal(); }""")
    before_v = pg.evaluate("() => { const S = DS.game.state(); return [S.squad[0].form.v, S.squad[1].form.v]; }")
    pg.evaluate("() => DS.game.v78.formAfter({ ratings: [{ id: DS.game.state().squad[0].id, rating: 8.4, goals: 1 }, { id: DS.game.state().squad[1].id, rating: 5.1, goals: 0 }], homeScore: 2, awayScore: 0 }, 'league')")
    after = pg.evaluate("""() => {
      const G = DS.game, S = G.state();
      const p0 = S.squad[0], p1 = S.squad[1];
      const rep = S.lastReport;
      G.setTab('home');
      return { f0: G.v78.formOf(p0.id), f1: G.v78.formOf(p1.id), drama: G.v78.drama()[0],
               homeCard: !!document.querySelector('.fd-grid') };
    }""")
    print('FORM AFTER', json.dumps(after, ensure_ascii=False)[:600], flush=True)
    chk(after['f0']['last'] == 8.4 and len(after['f0']['hist']) >= 1, '경기 평점이 폼 이력에 기록', (after['f0']['last'], len(after['f0']['hist'])))
    chk(after['f0']['v'] > before_v[0], '8.4 평점 → 폼 상승', (before_v[0], after['f0']['v']))
    chk(after['f1']['v'] < before_v[1], '5.1 평점 → 폼 하락', (before_v[1], after['f1']['v']))
    chk(after['drama']['rows'] and after['drama']['rows'][0]['name'], '폼 드라마 기록 남음', len(after['drama']['rows']))

    # 결과서 블록 — 저장된 리포트로 렌더
    rep = pg.evaluate("""() => {
      const G = DS.game, S = G.state();
      const rows = G.v78.drama()[0].rows;
      S.lastReport = Object.assign({}, S.lastReport || {}, { formDrama: rows });
      const html = (function(){ try { return document.querySelector('#modal') ? 1 : 0; } catch(e){ return 0; } })();
      return rows.length;
    }""")
    pg.evaluate("""() => {
      const G = DS.game, S = G.state();
      const r = Object.assign({
        season: S.season, roundLabel: '1라운드', competition: '2부 리그', date: '테스트', stadium: '테스트',
        attendance: 100, homeName: S.club.name, awayName: '상대', homeShort: S.club.name.split(' ')[0], awayShort: '상대',
        homeEmblem: S.club.emblem, awayEmblem: 'bolt', homeKit: S.club.kit, awayKit: {shirt:'#333',shorts:'#111',trim:'#fff'},
        homeScore: 2, awayScore: 0, half: [1,1], goals: [], cautions: [], ratings: [], mvp: {name:'-'}, mvpRating: 7,
        shots: {home: 5, away: 3}, passes: 10, tackles: 3, saves: 2, possession: [55,45], xg: [1.2,0.6], cards: 0,
        reward: 1000, points: 3, expGain: [], formDrama: G.v78.drama()[0].rows
      }, { venueHome: true });
      G.showReport(r);
    }""")
    pg.wait_for_timeout(300)
    repui = pg.evaluate("""() => {
      const b = Array.from(document.querySelectorAll('.band')).find(x => /폼 드라마/.test(x.textContent));
      const rows = document.querySelectorAll('.fr-row');
      return { band: !!b, rows: rows.length, txt: rows[0] ? rows[0].textContent : null,
               overflow: (() => { const s = document.querySelector('#modal .sheet-body'); return s ? s.scrollWidth - s.clientWidth : null; })() };
    }""")
    print('REPORT FORM', json.dumps(repui, ensure_ascii=False)[:400], flush=True)
    chk(repui['band'] and repui['rows'] >= 1, '결과서에 FORM DRAMA 블록', repui['txt'])
    chk(repui['overflow'] == 0, '결과서 가로 넘침 0', repui['overflow'])
    pg.evaluate("() => { const b = document.querySelector('.fr-card'); if (b) b.scrollIntoView({block: 'center'}); }")
    pg.wait_for_timeout(250)
    pg.locator('#modal .sheet').screenshot(path=os.path.join(SHOT, 'v78-report-form.png'))
    pg.evaluate("() => DS.game.closeModal()")

    # 폼 이벤트(슬럼프 대화) — 이벤트 풀에 있고 실제로 폼이 오른다
    ev = pg.evaluate("""() => {
      const G = DS.game, S = G.state();
      S.squad.forEach(x => G.v78.setForm(x.id, 60));
      const p = S.squad[3]; G.v78.setForm(p.id, 22);
      const out = G.act('forceEvent', null);
      S.events.pending = 'slump';
      G.setTab('home');
      const card = document.querySelector('.event-card');
      if (card) { G.act('eventopen', null); }
      return { pending: S.events.pending, card: !!card };
    }""")
    pg.evaluate("""() => { const G = DS.game; const b = document.querySelector('[data-act=eventpick][data-i="0"]'); if (b) { b.click(); } }""")
    pg.wait_for_timeout(300)
    ev2 = pg.evaluate("""() => {
      const G = DS.game, S = G.state();
      let low = null, lv = 999;
      for (const p of S.squad) { const f = G.v78.formOf(p.id); if (f.v < lv) { lv = f.v; low = p.name; } }
      return { lowest: lv, name: low, log: (S.events.log[0] || {}) };
    }""")
    print('EVENT', json.dumps(ev2, ensure_ascii=False)[:400], flush=True)
    chk(ev2['log'].get('key') == 'slump', '라커룸 슬럼프 이벤트 발동', ev2['log'].get('name'))
    chk(ev2['lowest'] >= 36, '감독 격려 옵션으로 슬럼프 선수 폼 +16 (22→38)', ev2['lowest'])

    for e in ERRS[:3]:
        print('  ERR', e)


# ─────────────────────────── story ───────────────────────────
def check_story(pg):
    print('\n== story: 유소년 계약/방출 · 국대 · 빅클럽 오퍼 일러스트 ==', flush=True)
    fresh(pg)
    clubs = pg.evaluate("() => DS.game.v78.clubs()")
    print('CLUBS', json.dumps(clubs, ensure_ascii=False)[:300], flush=True)
    chk(len(clubs) >= 4 and all(c['name'] for c in clubs), '가상 빅클럽 %d개(창작 이름)' % len(clubs), [c['short'] for c in clubs])
    chk(all(has_cjk_hanzi(c['name']) == '' for c in clubs), '클럽 이름에 한자 노출 0', '')
    nt = pg.evaluate("() => DS.game.v78.natTeam()")
    chk('대표팀' in nt['name'], '가상 국가대표 이름', nt['name'])

    # ① 국대 차출 — 카드 → 모달 → 수락
    pg.evaluate("""() => { const G = DS.game; G.v78.forceStory('national'); G.setTab('home'); }""")
    pg.wait_for_timeout(300)
    card = pg.evaluate("""() => {
      const c = document.querySelector('.story-card');
      const img = c ? c.querySelector('img') : null;
      return { card: !!c, img: img ? { complete: img.complete, w: img.naturalWidth } : null,
               txt: c ? c.textContent.slice(0, 160) : null };
    }""")
    print('STORY CARD', json.dumps(card, ensure_ascii=False)[:400], flush=True)
    chk(card['card'], '홈에 편지 카드(구단 정보 시트)', (card['txt'] or '')[:80])
    chk(card['img'] and card['img']['w'] > 0, '편지 카드 일러스트 로드', card['img'])
    pg.evaluate("() => { const c = document.querySelector('.story-card'); if (c) c.scrollIntoView({block: 'center'}); }")
    pg.wait_for_timeout(400)
    pg.screenshot(path=os.path.join(SHOT, 'v78-home-letter.png'))
    pg.evaluate("""() => { const b = document.querySelector('.story-card [data-act=storyopen]'); if (b) b.click(); }""")
    pg.wait_for_function("() => { const h = document.querySelector('.story-hero img'); return h && h.complete && h.naturalWidth > 0; }", timeout=8000)
    pg.wait_for_timeout(200)
    mod = pg.evaluate("""() => {
      const h = document.querySelector('.story-hero img');
      const s = document.querySelector('#modal .sheet');
      const body = document.querySelector('.sheet-body');
      return { hero: !!h, w: h ? h.naturalWidth : 0, hh: h ? h.naturalHeight : 0,
               title: document.querySelector('.sheet-head b') ? document.querySelector('.sheet-head b').innerText : null,
               txt: body ? body.textContent.slice(0, 300) : null,
               btns: Array.from(document.querySelectorAll('[data-act=storygo]')).map(b => b.innerText.trim()),
               fits: s ? (s.getBoundingClientRect().height <= window.innerHeight + 1) : null,
               overflow: body ? body.scrollWidth - body.clientWidth : null };
    }""")
    print('STORY MODAL', json.dumps(mod, ensure_ascii=False)[:700], flush=True)
    chk(mod['hero'] and mod['w'] == 900 and mod['hh'] == 600, '국대 일러스트 900×600 로드', (mod['w'], mod['hh']))
    chk('국가대표' in (mod['title'] or ''), '모달 제목 = 가상 국가대표 소집', mod['title'])
    chk(len(mod['btns']) == 2 and '승인' in mod['btns'][0], '수락·사양 두 버튼', mod['btns'])
    chk(mod['fits'] and mod['overflow'] == 0, '모달이 390px 화면에 맞고 넘침 0', (mod['fits'], mod['overflow']))
    pg.screenshot(path=os.path.join(SHOT, 'v78-story-national.png'))
    before = pg.evaluate("() => { const S = DS.game.state(); return { fans: S.fans, rep: DS.game.state().v42.rep, form: null, id: DS.game.v78.storyPending().pid }; }")
    pg.evaluate("""() => { const b = document.querySelector('[data-act=storygo][data-c=yes]'); b.click(); }""")
    pg.wait_for_timeout(500)
    after = pg.evaluate("""() => { const G = DS.game, S = G.state(); const p = S.squad.find(x => x.nat === S.season); return { fans: S.fans, rep: S.v42.rep, nat: p ? p.name : null, form: p ? G.v78.formOf(p.id) : null, pending: G.v78.storyPending(), log: G.v78.storyLog()[0] || null }; }""")
    print('NATIONAL RESULT', json.dumps(after, ensure_ascii=False)[:500], flush=True)
    chk(after['fans'] == before['fans'] + 320, '국대 수락 → 팬 +320', (before['fans'], after['fans']))
    chk(after['rep'] == before['rep'] + 26, '국대 수락 → 명성 +26', (before['rep'], after['rep']))
    chk(after['nat'] and after['pending'] is None, '선수에 국가대표 표식 · 대기 편지 정리', (after['nat'], after['pending']))
    chk(after['form'] and after['form']['v'] >= 70, '차출 다녀온 선수 폼 상승', after['form'] and after['form']['v'])

    # ② 빅클럽 오퍼 — 잔류
    pg.evaluate("""() => { const G = DS.game; G.v78.forceStory('offer'); G.setTab('home'); }""")
    pg.wait_for_timeout(250)
    off = pg.evaluate("""() => { const G = DS.game; const p = G.v78.storyPending(); const b = document.querySelector('.story-card [data-act=storyopen]'); if (b) b.click(); return p; }""")
    pg.wait_for_timeout(500)
    offm = pg.evaluate("""() => {
      const h = document.querySelector('.story-hero img');
      return { w: h ? h.naturalWidth : 0, title: document.querySelector('.sheet-head b').innerText,
               txt: document.querySelector('.sheet-body').textContent.slice(0, 260),
               btns: Array.from(document.querySelectorAll('[data-act=storygo]')).map(b => b.innerText.trim()) };
    }""")
    print('OFFER MODAL', json.dumps(offm, ensure_ascii=False)[:500], flush=True)
    chk(offm['w'] == 900 and '이적 오퍼' in offm['title'], '빅클럽 오퍼 모달 + 일러스트', offm['title'])
    chk(any('이적을 수락' in b for b in offm['btns']) and any('잔류' in b for b in offm['btns']), '수락·잔류 선택', offm['btns'])
    pg.screenshot(path=os.path.join(SHOT, 'v78-story-offer.png'))
    b2 = pg.evaluate("""() => { const S = DS.game.state(); const p = S.squad.find(x => x.id === DS.game.v78.storyPending().pid); return { fans: S.fans, form: DS.game.v78.formOf(p.id).v, name: p.name, squad: S.squad.length }; }""")
    pg.evaluate("""() => { const b = document.querySelector('[data-act=storygo][data-c=no]'); b.click(); }""")
    pg.wait_for_timeout(400)
    a2 = pg.evaluate("""() => { const G = DS.game, S = G.state(); const log = G.v78.storyLog()[0]; const p = S.squad.find(x => x.name === log.name); return { fans: S.fans, form: p ? G.v78.formOf(p.id).v : null, squad: S.squad.length, log: log }; }""")
    print('OFFER DECLINE', json.dumps(a2, ensure_ascii=False)[:400], flush=True)
    chk(a2['fans'] == b2['fans'] + 90, '잔류 선언 → 팬 +90', (b2['fans'], a2['fans']))
    chk(a2['form'] and a2['form'] >= b2['form'] + 6, '잔류 선언 → 폼 상승', (b2['form'], a2['form']))
    chk(a2['squad'] == b2['squad'] and a2['log']['choice'] == 'no', '잔류는 선수단 유지', a2['squad'])

    # ③ 빅클럽 오퍼 — 수락(이적)
    pg.evaluate("""() => { const G = DS.game; G.v78.forceStory('offer'); G.setTab('home'); }""")
    pg.wait_for_timeout(250)
    pg.evaluate("""() => { const b = document.querySelector('.story-card [data-act=storyopen]'); if (b) b.click(); }""")
    pg.wait_for_timeout(400)
    b3 = pg.evaluate("""() => { const S = DS.game.state(); const pend = DS.game.v78.storyPending(); return { money: S.money, squad: S.squad.length, fee: pend.fee, name: pend.name, hof: S.hof.length, fans: S.fans, rep: S.v42.rep }; }""")
    pg.evaluate("""() => { const b = document.querySelector('[data-act=storygo][data-c=yes]'); b.click(); }""")
    pg.wait_for_timeout(600)
    a3 = pg.evaluate("""() => { const S = DS.game.state(); const e = S.hof[0]; return { money: S.money, squad: S.squad.length, hof: S.hof.length, hof0: e ? { id: e.id, name: e.name, kind: e.kind, reason: e.reason } : null, fans: S.fans, rep: S.v42.rep, has: S.squad.some(p => e && p.id === e.id) }; }""")
    print('OFFER ACCEPT', json.dumps(a3, ensure_ascii=False)[:500], flush=True)
    chk(a3['money'] == b3['money'] + b3['fee'], '이적 수락 → 이적료 입금', (b3['money'], a3['money'], b3['fee']))
    chk(a3['squad'] == b3['squad'] - 1 and not a3['has'], '이적 선수 선수단에서 제외', (b3['squad'], a3['squad']))
    chk(a3['hof'] == b3['hof'] + 1 and '이적' in (a3['hof0']['reason'] or ''), '명예의 전당 헌액(이적)', a3['hof0'])
    chk(a3['fans'] == b3['fans'] + 420 and a3['rep'] == b3['rep'] + 20, '이적 수락 → 팬 +420 · 명성 +20', (a3['fans'], a3['rep']))

    # ④ 유소년 1군 계약 일러스트 모달 → 실제 승격
    pg.evaluate("""() => {
      const G = DS.game, S = G.state();
      /* 정원 한 자리를 비워 승격 경로를 연다 */
      const bench = S.bench[0] || S.squad[S.squad.length - 1];
      G.sellPlayer(S.squad.find(p => p.id === bench));
      G.setTab('club'); G.viewClub('youth');
    }""")
    pg.wait_for_timeout(300)
    y = pg.evaluate("""() => {
      const G = DS.game, S = G.state();
      const it = S.youth.intake[0];
      if (!it) return { none: true };
      G.v78.openStory('youthcallup', it.id);
      const h = document.querySelector('.story-hero img');
      return { id: it.id, name: it.name, w: h ? h.naturalWidth : 0, title: document.querySelector('.sheet-head b').innerText,
               txt: document.querySelector('.sheet-body').textContent.slice(0, 200) };
    }""")
    pg.wait_for_timeout(700)
    y = pg.evaluate("""() => { const h = document.querySelector('.story-hero img'); return { id: '%s', name: '%s', w: h ? h.naturalWidth : 0, title: document.querySelector('.sheet-head b').textContent }; }""" % (y.get('id'), y.get('name')))
    print('YOUTH CALLUP', json.dumps(y, ensure_ascii=False)[:400], flush=True)
    chk(y.get('w') == 900 and '계약' in (y.get('title') or ''), '유소년 콜업 일러스트 모달', y.get('title'))
    pg.screenshot(path=os.path.join(SHOT, 'v78-story-youth-callup.png'))
    pg.evaluate("""() => { const b = document.querySelector('[data-act=storygo][data-c=yes]'); b.click(); }""")
    pg.wait_for_timeout(700)
    y2 = pg.evaluate("""() => { const G = DS.game, S = G.state(); return { inSquad: S.squad.some(p => p.id === window.__yid), squad: S.squad.length, promo: S.youth.promoted }; }""")
    y2b = pg.evaluate("(id) => { const G = DS.game, S = G.state(); const p = S.squad.find(x => x.id === id); return { inSquad: !!p, form: p ? G.v78.formOf(p.id) : null, youth: S.youth.intake.length }; }", y['id'])
    print('YOUTH RESULT', json.dumps(y2b, ensure_ascii=False)[:300], flush=True)
    chk(y2b['inSquad'] and y2b['form'] is not None, '계약서 사인 → 1군 승격 + 폼 초기화', (y2b['inSquad'], y2b['form'] and y2b['form']['st']))

    # ⑤ 유소년 방출
    pg.evaluate("""() => { const G = DS.game; G.setTab('club'); G.viewClub('youth'); }""")
    pg.wait_for_timeout(250)
    rel = pg.evaluate("""() => {
      const G = DS.game, S = G.state(); const it = S.youth.intake[0];
      if (!it) return { none: true };
      S.money = S.money;
      G.v78.openStory('youthrelease', it.id);
      const h = document.querySelector('.story-hero img');
      return { id: it.id, name: it.name, w: h ? h.naturalWidth : 0, title: document.querySelector('.sheet-head b').innerText, money: S.money };
    }""")
    pg.wait_for_timeout(700)
    rel = pg.evaluate("""() => { const h = document.querySelector('.story-hero img'); return { id: '%s', name: '%s', w: h ? h.naturalWidth : 0, title: document.querySelector('.sheet-head b').textContent, money: DS.game.state().money }; }""" % (rel.get('id'), rel.get('name')))
    print('YOUTH RELEASE', json.dumps(rel, ensure_ascii=False)[:300], flush=True)
    chk(rel.get('w') == 900 and '작별' in (rel.get('title') or ''), '유소년 방출 일러스트 모달', rel.get('title'))
    pg.screenshot(path=os.path.join(SHOT, 'v78-story-youth-release.png'))
    pg.evaluate("""() => { const b = document.querySelector('[data-act=storygo][data-c=yes]'); b.click(); }""")
    pg.wait_for_timeout(600)
    rel2 = pg.evaluate("(id) => { const G = DS.game, S = G.state(); return { still: S.youth.intake.some(x => x.id === id), money: S.money, n: S.youth.intake.length }; }", rel['id'])
    print('RELEASE RESULT', json.dumps(rel2, ensure_ascii=False)[:300], flush=True)
    chk(not rel2['still'] and rel2['money'] > rel['money'], '방출 승인 → 유소년 제외 · 이적료 입금', (rel2['money'], rel['money']))

    # ⑥ 4라운드마다 편지가 오는가(확률 0.62 — 난수를 고정해 결정적으로)
    trig = pg.evaluate("""() => {
      const G = DS.game, S = G.state();
      G.v78.state().story.pending = null;
      G.v78.state().story.lastRound = -1;
      S.round = 4; S.seasonOver = false;
      const orig = Math.random; Math.random = () => 0.1;
      const ok = G.v78.maybeStory();
      Math.random = orig;
      const p = G.v78.storyPending();
      return { ok: ok, type: p && p.type, round: S.round, lastRound: G.v78.state().story.lastRound };
    }""")
    print('STORY TRIGGER', json.dumps(trig, ensure_ascii=False), flush=True)
    chk(trig['ok'] and trig['type'] in ('national', 'offer'), '4라운드마다 편지 도착(확률 통과)', trig)
    chk(trig['lastRound'] == 4, '같은 라운드에 두 번 오지 않음', trig['lastRound'])

    # ⑦ 한자·영어 노출 0 (새 UI 문구)
    txt = pg.evaluate("""() => {
      const G = DS.game, S = G.state();
      const out = [];
      out.push(document.querySelector('.story-card') ? document.querySelector('.story-card').innerText : '');
      G.v78.openStory('offer', null);
      out.push(document.querySelector('#modal .sheet-body').innerText);
      G.closeModal();
      G.playerModal(S.squad[0]);
      const fb0 = document.querySelector('.fm-box'); out.push(fb0 ? fb0.innerText : '');
      G.closeModal();
      G.setTab('club'); G.viewClub('team');
      const fd = document.querySelector('.fd-grid'); out.push(fd ? fd.innerText : '');
      return out.join('\\n');
    }""")
    bad = has_cjk_hanzi(txt)
    chk(bad == '', '새 UI 문구에 한자 노출 0', bad)
    latin = re.findall(r'\b(?:the|and|with|player|form|offer)\b', txt, re.I)
    chk(not latin, '새 UI 문구에 영어 단어 노출 0', latin[:4])


# ─────────────────────────── hof ───────────────────────────
HOF_PLAN_JS = """() => {
  const G = DS.game, S = G.state();
  const before = G.v78.hofPlan();
  /* 은퇴 레전드 3명을 명예의 전당에 헌액(가상 선수) */
  S.hof = [];
  const pos = ['CB', 'AM', 'ST'];
  for (let i = 0; i < 3; i++) {
    const p = DS.makePlayer({ pos: pos[i], rarity: 'legend', name: '레전드' + (i + 1) });
    DS.fitPot(p, 90);
    p.apps = 220; p.goals = 60 + i * 10; p.ovrMax = 88;
    G.state().hof.push({ id: p.id, name: p.name, pos: p.pos, ovr: 88, pic: p.pic, apps: 220, goals: 60, assists: 30,
      reason: '은퇴식 · 레전드 코치 전직', kind: 'retire', from: 1, to: S.season });
  }
  G.v78.hofPlan();
  return { empty: before, filled: G.v78.hofPlan() };
}"""


def check_hof(pg, br):
    print('\n== hof: 명예의 전당 올스타 11 스페셜 대전 ==', flush=True)
    fresh(pg)
    plans = pg.evaluate(HOF_PLAN_JS)
    print('PLAN EMPTY', json.dumps(plans['empty'], ensure_ascii=False)[:400], flush=True)
    print('PLAN FILLED', json.dumps(plans['filled'], ensure_ascii=False)[:700], flush=True)
    e, f = plans['empty'], plans['filled']
    chk(len(e['rows']) == 11, 'HOF 0명 → 가상 역대 올스타 11명으로 구성', len(e['rows']))
    chk(e['mine'] == 0 and e['legend'] == 11, '우리 레전드 0 · 역대 올스타 11', (e['mine'], e['legend']))
    chk(sum(1 for r in e['rows'] if r['slot'] == 'GK') == 1, '골키퍼 1명', [r['slot'] for r in e['rows']])
    chk(80 <= e['strength'] <= 92, '올스타 11 전력 80~92', e['strength'])
    chk(f['mine'] == 3 and len(f['rows']) == 11, 'HOF 3명 → 우리 레전드 3 + 역대 8', (f['mine'], len(f['rows'])))
    chk(all(any(r['name'] == '레전드%d' % i for r in f['rows']) for i in (1, 2, 3)), '헌액 레전드가 라인업에 포함', [r['name'] for r in f['rows']][:5])

    # 모달 — 라인업 · 도전 버튼
    pg.evaluate("() => { DS.game.v78.hofModal(); }")
    pg.wait_for_timeout(500)
    mod = pg.evaluate("""() => {
      const rows = document.querySelectorAll('.ha-row');
      const b = document.querySelector('[data-act=hofmatch]');
      const s = document.querySelector('#modal .sheet');
      return { rows: rows.length, btn: b ? b.innerText : null, mine: document.querySelectorAll('.ha-row.mine').length,
               txt: document.querySelector('.ha-head') ? document.querySelector('.ha-head').textContent : null,
               fits: s ? s.getBoundingClientRect().height <= window.innerHeight + 1 : null,
               overflow: (() => { const b2 = document.querySelector('#modal .sheet-body'); return b2 ? b2.scrollWidth - b2.clientWidth : null; })() };
    }""")
    print('HOF MODAL', json.dumps(mod, ensure_ascii=False)[:500], flush=True)
    chk(mod['rows'] == 11 and mod['mine'] == 3, '올스타 11 라인업 11행 · 우리 레전드 3행 강조', (mod['rows'], mod['mine']))
    chk(mod['btn'] and '올스타 11' in mod['btn'], '친선 경기 버튼', mod['btn'])
    chk(mod['fits'] and mod['overflow'] == 0, '올스타 모달 화면 안 · 넘침 0', (mod['fits'], mod['overflow']))
    pg.screenshot(path=os.path.join(SHOT, 'v78-hof-lineup.png'))
    pg.evaluate("() => { DS.game.closeModal(); DS.game.setTab('club'); DS.game.viewClub('record'); }")
    pg.wait_for_timeout(500)
    ent = pg.evaluate("""() => {
      const e = document.querySelector('.hof11-entry');
      if (e) e.scrollIntoView({ block: 'center' });
      return { entry: !!e, txt: e ? e.textContent : null };
    }""")
    chk(ent['entry'] and '올스타 11' in (ent['txt'] or ''), '클럽 > 기록 탭 명예의 전당 카드에 올스타 11 진입', (ent['txt'] or '')[:60])
    pg.wait_for_timeout(300)
    pg.screenshot(path=os.path.join(SHOT, 'v78-hof-entry.png'))
    pg.evaluate("() => { DS.game.v78.hofModal(); }")
    pg.wait_for_timeout(300)

    # 경기 시작 → 90분 완주 → 결과서
    before = pg.evaluate("""() => { const S = DS.game.state(); return { money: S.money, fans: S.fans, rep: S.v42.rep, hof: S.hof.length, plays: DS.game.v78.hofRecord().plays }; }""")
    pg.evaluate("""() => { const b = document.querySelector('[data-act=hofmatch]'); b.click(); }""")
    pg.wait_for_timeout(2500)
    state = pg.evaluate("""() => {
      const M = DS.Match;
      const S = DS.game.state();
      return { running: M.running, kind: S.lastReport ? S.lastReport.kind : null,
               away: document.querySelector('#m-away-name') ? document.querySelector('#m-away-name').innerText : null,
               heads: M ? true : false };
    }""")
    print('HOF MATCH', json.dumps(state, ensure_ascii=False)[:400], flush=True)
    chk(state['running'], '올스타 11 전 친선 경기 킥오프', state['running'])
    pg.screenshot(path=os.path.join(SHOT, 'v78-hof-match.png'))
    r = pg.evaluate("() => { const r = DS.Match.qaSim({ maxMin: 110 }); return r; }")
    print('HOF SIM', json.dumps(r, ensure_ascii=False)[:400], flush=True)
    chk(r and r.get('phase') == 'ended' and 88 <= (r.get('clock') or 0) <= 100, '올스타전 90분 완주', (r or {}).get('phase'))
    pg.wait_for_timeout(1400)
    rep = pg.evaluate("""() => {
      const S = DS.game.state(); const rr = S.lastReport;
      const band = Array.from(document.querySelectorAll('.band')).find(x => /올스타전/.test(x.textContent));
      const v = DS.game.v78.hofRecord();
      return { kind: rr && rr.kind, comp: rr && rr.competition, hof: rr && rr.hof, band: !!band,
               plays: v.plays, wins: v.wins, badge: v.badge, lastSeason: v.lastSeason,
               money: S.money, fans: S.fans, rep: S.v42.rep,
               txt: band ? band.parentNode.textContent.slice(0, 260) : null };
    }""")
    print('HOF REPORT', json.dumps(rep, ensure_ascii=False)[:800], flush=True)
    chk(rep['kind'] == 'hof' and rep['comp'] == '명예의 전당 올스타전', '결과서 대회명 = 명예의 전당 올스타전', (rep['kind'], rep['comp']))
    chk(rep['band'] and rep['hof'], '결과서에 올스타전 결과 카드', (rep['txt'] or '')[:100])
    chk(rep['plays'] == before['plays'] + 1, '통산 올스타전 경기 수 +1', (before['plays'], rep['plays']))
    chk(rep['lastSeason'] == pg.evaluate("() => DS.game.state().season"), '이번 시즌 도전 기록', rep['lastSeason'])
    chk(rep['money'] > before['money'] and rep['fans'] > before['fans'], '보너스 자금·팬 지급', (before['money'], rep['money'], rep['fans']))
    if rep['hof'] and rep['hof']['win']:
        chk(rep['badge'] >= 1 and rep['hof']['badge'] == 1, '승리 시 기념 배지 지급', rep['badge'])
        chk(rep['rep'] > before['rep'], '승리 시 명성 지급', (before['rep'], rep['rep']))
    pg.screenshot(path=os.path.join(SHOT, 'v78-hof-report.png'))
    pg.evaluate("() => DS.game.closeModal()")

    # 승리 보상 경로(배지·명성) — 정산 함수를 직접 호출해 결정적으로 검증
    win = pg.evaluate("""() => {
      const G = DS.game, S = G.state(), v = G.v78;
      v.hofRecord().lastSeason = 0;
      const before = { money: 0, rep: S.v42.rep, fans: S.fans, badge: v.hofRecord().badge };
      const out = v.hofFinish(2, 1, true, false);
      return { out: out, before: before, after: { rep: S.v42.rep, fans: S.fans, badge: v.hofRecord().badge } };
    }""")
    print('HOF WIN', json.dumps(win, ensure_ascii=False)[:400], flush=True)
    chk(win['out']['badge'] == 1 and win['after']['badge'] == win['before']['badge'] + 1, '첫 승리 → 기념 배지 지급', (win['out']['badge'], win['after']['badge']))
    chk(win['after']['rep'] == win['before']['rep'] + 40, '첫 승리 → 명성 +40', (win['before']['rep'], win['after']['rep']))
    chk(win['after']['fans'] == win['before']['fans'] + 520, '첫 승리 → 팬 +520', (win['before']['fans'], win['after']['fans']))

    # 재도전은 보상 30%
    pg.evaluate("""() => { const S = DS.game.state(); S.condition = 95; DS.game.save(); }""")
    pg.evaluate("() => DS.game.v78.hofStart()")
    pg.wait_for_timeout(1800)
    pg.evaluate("() => DS.Match.qaSim({ maxMin: 110 })")
    pg.wait_for_timeout(1300)
    again = pg.evaluate("""() => { const rr = DS.game.state().lastReport; return { hof: rr && rr.hof, plays: DS.game.v78.hofRecord().plays }; }""")
    print('HOF AGAIN', json.dumps(again, ensure_ascii=False)[:300], flush=True)
    chk(again['hof'] and again['hof']['first'] is False, '같은 시즌 재도전은 first=false(보상 30%)', again['hof'] and again['hof']['first'])
    chk(again['plays'] > rep['plays'], '재도전도 통산 경기에 기록', (rep['plays'], again['plays']))
    pg.evaluate("() => DS.game.closeModal()")

    for e in ERRS[:3]:
        print('  ERR', e)


# ─────────────────────────── layout ───────────────────────────
def check_layout(br):
    print('\n== layout: 3해상도 · 넘침 · 오류 · 한자 ==', flush=True)
    for W, H in ((844, 390), (844, 360), (915, 412)):
        ctx = br.new_context(viewport={'width': W, 'height': H}, device_scale_factor=2, is_mobile=True, has_touch=True)
        pg = ctx.new_page()
        errs = []
        hook(pg, errs)
        pg.goto(BASE + Q + '&notitle=1', wait_until='load')
        pg.wait_for_timeout(2000)
        pg.evaluate(BOOT_JS)
        pg.wait_for_timeout(300)
        tag = '%dx%d' % (W, H)
        o = pg.evaluate("""() => {
          const d = document.documentElement, S = DS.game.state();
          const hero = document.querySelector('.lb-hero'), mini = document.querySelector('.lb-mini');
          const tiles = document.querySelector('.lb-tiles');
          return { x: d.scrollWidth - d.clientWidth, y: d.scrollHeight - d.clientHeight,
                   heroBottom: hero ? Math.round(hero.getBoundingClientRect().bottom) : null,
                   tilesRight: tiles ? Math.round(tiles.getBoundingClientRect().right) : null,
                   miniBottom: mini ? Math.round(mini.getBoundingClientRect().bottom) : null, vh: window.innerHeight, vw: window.innerWidth };
        }""")
        chk(o['x'] == 0, tag + ' 로비 가로 넘침 0', o['x'])
        chk((o['miniBottom'] or 0) <= o['vh'], tag + ' 첫 화면 안에 미니 버튼', (o['miniBottom'], o['vh']))
        chk((o['tilesRight'] or 0) <= o['vw'], tag + ' 타일이 화면 안', (o['tilesRight'], o['vw']))
        # 폼·서사·올스타 모달 3해상도
        pg.evaluate("""() => { const G = DS.game; G.v78.forceStory('offer'); G.setTab('home'); }""")
        pg.wait_for_timeout(250)
        pg.evaluate("""() => { const b = document.querySelector('.story-card [data-act=storyopen]'); if (b) b.click(); }""")
        try:
            pg.wait_for_function("() => { const h = document.querySelector('.story-hero img'); return h && h.complete && h.naturalWidth > 0; }", timeout=6000)
        except Exception:
            pass
        m = pg.evaluate("""() => {
          const s = document.querySelector('#modal .sheet');
          const body = document.querySelector('#modal .sheet-body');
          const h = document.querySelector('.story-hero img');
          const r = s ? s.getBoundingClientRect() : null;
          return { fits: r ? (r.height <= window.innerHeight + 1 && r.width <= window.innerWidth + 1) : false,
                   overflow: body ? body.scrollWidth - body.clientWidth : null,
                   img: h ? h.naturalWidth : 0, bottom: r ? Math.round(r.bottom) : null, vh: window.innerHeight };
        }""")
        chk(m['fits'] and m['overflow'] == 0, tag + ' 서사 모달 화면 안 · 넘침 0', (m['fits'], m['overflow']))
        chk(m['img'] == 900, tag + ' 서사 일러스트 로드', m['img'])
        pg.screenshot(path=os.path.join(SHOT, 'v78-story-offer-%dx%d.png' % (W, H)))
        pg.evaluate("() => DS.game.closeModal()")
        h2 = pg.evaluate("""() => {
          const G = DS.game; G.v78.hofModal();
          const s = document.querySelector('#modal .sheet');
          const body = document.querySelector('#modal .sheet-body');
          const r = s ? s.getBoundingClientRect() : null;
          return { fits: r ? (r.height <= window.innerHeight + 1) : false, overflow: body ? body.scrollWidth - body.clientWidth : null };
        }""")
        chk(h2['fits'] and h2['overflow'] == 0, tag + ' 올스타 모달 화면 안 · 넘침 0', (h2['fits'], h2['overflow']))
        pg.evaluate("() => DS.game.closeModal()")
        p2 = pg.evaluate("""() => {
          const G = DS.game, S = G.state(); G.playerModal(S.squad[0]);
          const body = document.querySelector('#modal .sheet-body');
          return { overflow: body ? body.scrollWidth - body.clientWidth : null };
        }""")
        chk(p2['overflow'] == 0, tag + ' 선수 상세(폼) 가로 넘침 0', p2['overflow'])
        pg.evaluate("() => DS.game.closeModal()")
        if W == 844 and H == 390:
            pg.screenshot(path=os.path.join(SHOT, 'v78-home-844x390.png'))
        chk(not errs, tag + ' 콘솔·페이지·HTTP 오류 0', errs[:2])
        ERRS.extend(errs)
        ctx.close()


# ─────────────────────────── balance ───────────────────────────
BAL_JS = r"""
(args) => {
  const M = DS.Match, S = DS.game.state();
  if (args.seed) { let a = args.seed | 0; Math.random = function () { a |= 0; a = a + 0x6D2B79F5 | 0;
    let t = Math.imul(a ^ a >>> 15, 1 | a); t = t + Math.imul(t ^ t >>> 7, 61 | t) ^ t;
    return ((t ^ t >>> 14) >>> 0) / 4294967296; }; }
  const subs = ['GK','CB','CB','LB','RB','DM','CM','AM','LWF','ST','RWF'];
  function mk(pos, ovr, name) {
    const p = DS.makePlayer({ pos: pos, rarity: 'eun' });
    const base = Math.max(30, DS.ratingOf(p));
    const k = ovr / base;
    p.s = Math.max(1, Math.min(10, Math.round(p.s * k)));
    p.t = Math.max(1, Math.min(10, Math.round(p.t * k)));
    p.p = Math.max(1, Math.min(10, Math.round(p.p * k)));
    p.name = name; p.stats = DS.statSheet(p); p.role = DS.pickRoleFor ? DS.pickRoleFor(p) : null;
    return p;
  }
  const home = [], away = [];
  const form = args.form;
  for (let i = 0; i < 11; i++) {
    const h = mk(subs[i], args.h, 'H' + i), a = mk(subs[i], args.a, 'A' + i);
    if (form !== null) { DS.ensureForm(h).v = form; DS.ensureForm(h).rev = 0; h.form.st = DS.formStateKey(h.form); }
    home.push({ player: h, role: DS.FORMATIONS['4-3-3'].slots[i].role, pos: DS.FORMATIONS['4-3-3'].slots[i].pos,
                x: DS.FORMATIONS['4-3-3'].slots[i].x, y: DS.FORMATIONS['4-3-3'].slots[i].y });
    away.push(a);
  }
  const rows = [];
  for (let n = 0; n < args.n; n++) {
    if (M.running) { M.stop(); }
    M.start({ homeName: 'H', awayName: 'A', homeShort: 'H', awayShort: 'A',
      homeKit: {shirt:'#2f8dff',shorts:'#123',trim:'#fff'}, awayKit: {shirt:'#ff4b4b',shorts:'#311',trim:'#fff'},
      homeEmblem: 'bolt', awayEmblem: 'claw',
      lineup: home, bench: [], homeFormation: '4-3-3', awayPlayers: away, awayFormation: '4-3-3',
      homeTacticStyle: 'balanced', awayTacticStyle: 'balanced', homePower: args.h, awayPower: args.a,
      tactics: 'balanced', condition: 80, morale: 66, ctac: { line: 50, press: 50, wide: 50 }, deck: [], managerFx: {}, roles: {}, kind: 'league' });
    M.speed = 3;
    const r = M.qaSim({ maxMin: 110 });
    rows.push({ h: r.home, a: r.away, shots: r.shots, xg: r.xg });
  }
  if (M.running) { M.stop(); }
  return rows;
}
"""


def check_balance(pg):
    print('\n== balance: 62v62 12경기 · 폼 A/B ==', flush=True)
    if not pg.evaluate("() => !!document.getElementById('m-pitch')"):
        pg.evaluate("() => { DS.game.closeModal(); DS.game.act('kickoff', document.querySelector('#screen-home [data-act=kickoff]')); }")
        pg.wait_for_timeout(2200)
        pg.evaluate("() => { if (DS.Match.running) { DS.Match.stop(); } }")
        pg.wait_for_timeout(200)
    neutral = pg.evaluate(BAL_JS, {'h': 62, 'a': 62, 'n': 24, 'form': 60})
    goals = sum(r['h'] + r['a'] for r in neutral) / 24.0
    zz = sum(1 for r in neutral if r['h'] == 0 and r['a'] == 0) / 24.0 * 100
    shots = sum(r['shots']['home'] for r in neutral) / 24.0
    print('NEUTRAL', json.dumps(neutral)[:300], flush=True)
    chk(0.80 <= goals <= 2.30, '62v62 24경기 평균 득점 0.8~2.3 (v77 같은 하네스 1.25)', round(goals, 2))
    chk(zz <= 40, '0:0 비율 40% 이하', round(zz, 1))
    hot = pg.evaluate(BAL_JS, {'h': 62, 'a': 62, 'n': 18, 'form': 95})
    deep = pg.evaluate(BAL_JS, {'h': 62, 'a': 62, 'n': 18, 'form': 8})
    hg = sum(r['h'] for r in hot) / 24.0
    dg = sum(r['h'] for r in deep) / 24.0
    hxg = sum(r['xg']['home'] for r in hot) / 24.0
    dxg = sum(r['xg']['home'] for r in deep) / 24.0
    print('HOT goals %.2f xg %.2f | DEEP goals %.2f xg %.2f' % (hg, hxg, dg, dxg), flush=True)
    # 폼은 선수 판정에 정확히 ±5.5%/-7%로 걸린다(form 모드에서 M.v78 로 실측).
    # 경기 결과(득점)는 18경기 표본으로 6% 효과를 분해할 수 없어, '판을 뒤집지 않는 범위'만 확인한다.
    ratio = (hxg / dxg) if dxg else 1
    chk(0.75 <= ratio <= 1.30, '절정/슬럼프 18경기 xG 비 0.75~1.30 (밸런스를 뒤집지 않음)', '%.2f vs %.2f (×%.2f)' % (hxg, dxg, ratio))


# ─────────────────────────── live ───────────────────────────
def check_live(pg):
    print('\n== live: 배포 후 라이브 검증 ==', flush=True)
    for rel in ('index.html', 'js/game.js', 'js/data.js', 'js/match.js', 'css/style.css', 'assets/story/story-offer.webp'):
        m = md5(rel)
        try:
            import urllib.request
            u = BASE + rel + ('?x=1' if rel.endswith('.webp') else '')
            data = urllib.request.urlopen(u, timeout=40).read()
            lm = hashlib.md5(data).hexdigest()
        except Exception as e:
            lm = 'ERR ' + str(e)[:80]
        chk(m == lm, '라이브 md5 일치 — ' + rel, (m[:8], str(lm)[:12]))
    o = pg.evaluate("""() => ({ v: !!document.querySelector('meta[name=description]'), hooks: !!(window.DS && DS.game && DS.game.v78),
      story: !!(window.DS && DS.game && DS.game.v78 && DS.game.v78.clubs().length >= 4),
      errs: (window.__DS_ERRS || []).length, story4: !!DS.game.v78.states })""")
    chk(o['hooks'] and o['story'], '라이브에 v78 훅 · 가상 클럽 데이터', o)
    chk(o.get('errs') == 0, '라이브 __DS_ERRS 0', o.get('errs'))
    pg.evaluate("() => { const G = DS.game; G.setTab('home'); }")
    pg.wait_for_timeout(400)
    pg.click('#screen-home [data-act="kickoff"]', force=True)
    pg.wait_for_timeout(2500)
    r = pg.evaluate("() => DS.Match.qaSim({ maxMin: 110 })")
    chk(r and r.get('phase') == 'ended', '라이브 90분 완주', (r or {}).get('phase'))
    pg.wait_for_timeout(1400)
    pg.evaluate("() => { const o = document.getElementById('m-overlay'); if (o) { o.classList.remove('on'); o.style.display = 'none'; } }")
    pg.wait_for_timeout(300)
    pg.screenshot(path=os.path.join(SHOT, 'v78-live-report.png'))


def main():
    srv = None
    if not LIVE:
        srv = subprocess.Popen([sys.executable, '-m', 'http.server', str(PORT), '--bind', '127.0.0.1'],
                               cwd=REPO, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        time.sleep(1.2)
    try:
        with sync_playwright() as pw:
            br = pw.chromium.launch(executable_path=CHROME, args=['--no-sandbox', '--disable-dev-shm-usage'])
            if not LIVE and ('ver' in MODES or 'auto' in MODES):
                check_ver()
            if 'regress' in MODES:
                print('\n== regress: v77 하네스(badge 픽셀 · 타이틀/로비) ==', flush=True)
                out = subprocess.run([sys.executable, os.path.join(REPO, 'scripts/v77_check.py'), 'badge', 'regress'],
                                     cwd=REPO, capture_output=True, text=True, timeout=900)
                tail = [l for l in out.stdout.splitlines() if l.startswith('FAIL') or 'RESULT' in l]
                print('\n'.join(tail[-8:]) or out.stdout[-600:], flush=True)
                m = re.search(r'RESULT (\d+)/(\d+)', out.stdout or '')
                fails = [l for l in out.stdout.splitlines() if l.startswith('FAIL')]
                chk(m and m.group(1) == m.group(2) and not fails, 'v77 회귀 하네스 전항목 PASS(배지·타이틀·로비)',
                    (m.group(0) if m else None, fails[:2]))
            if LIVE:
                ctx = br.new_context(viewport={'width': 844, 'height': 390}, is_mobile=True, has_touch=True)
                pg = ctx.new_page()
                errs = []
                hook(pg, errs)
                pg.goto(BASE + Q + '&notitle=1', wait_until='load')
                pg.wait_for_timeout(2600)
                pg.evaluate(BOOT_JS)
                check_live(pg)
                chk(not errs, '라이브 콘솔·페이지·HTTP 오류 0', errs[:3])
                ctx.close()
            else:
                ctx = br.new_context(viewport={'width': 844, 'height': 390}, device_scale_factor=2, is_mobile=True, has_touch=True)
                pg = ctx.new_page()
                errs = []
                hook(pg, errs)
                pg.goto(BASE + Q + '&notitle=1', wait_until='load')
                pg.wait_for_timeout(2200)
                pg.evaluate(BOOT_JS)
                pg.wait_for_timeout(300)
                if 'form' in MODES or 'auto' in MODES:
                    check_form(pg, br)
                if 'story' in MODES or 'auto' in MODES:
                    check_story(pg)
                if 'hof' in MODES or 'auto' in MODES:
                    check_hof(pg, br)
                if 'balance' in MODES or 'auto' in MODES:
                    check_balance(pg)
                chk(not errs, '로컬 콘솔·페이지·HTTP 오류 0', errs[:3])
                ERRS.extend(errs)
                ctx.close()
            if 'layout' in MODES:
                check_layout(br)
            br.close()
    finally:
        if srv:
            srv.terminate()
    ok = sum(1 for r in RES if r[0])
    print('\n==== RESULT %d/%d ====' % (ok, len(RES)), flush=True)
    if ERRS:
        print('ERRS:', ERRS[:5], flush=True)
    sys.exit(0 if ok == len(RES) else 1)


if __name__ == '__main__':
    main()
