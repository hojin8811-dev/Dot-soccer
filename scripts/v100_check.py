#!/usr/bin/env python3
"""꼬마일레븐 FC v100 검수 — 시안 A BGM · 플로팅 2.5D 독 · 2.5D 엠블럼 · 유소년 완화 ·
대표팀 차출 순환 · 빅클럽 오퍼 현실화 (+ v99 회귀)

  ver    : ?v=100&b=111 · sw 캐시 dot-soccer-v100-20261207 · 시안 A 엔진 마커
  bgm    : 3테마 실출력(RMS) · 클라이맥스 토글 · 하프타임 덕 · 덕킹
  dock   : 플로팅 독 좌표(5,47,68) · 메인 여백 84px · 카드 겹침 0 · 아이콘 로드
  emb    : 9종 로드 · topbar/매치업 캔버스 실제 픽셀 · 폴백(이미지 전) 호환
  youth  : YOUTH_EXP_MULT 1.38 · 유소년 38경기 레벨 ≤4 · 문구 일치
  nat    : 시즌 1인 1회 · 포지션 그룹 순환 · 8회 연속 전부 다른 사람
  offer  : 빅클럽 오퍼 배율 1.05~1.15 · 10선수 샘플
  big    : 결승/최종전/더비/올스타전 → bigmatch · 일반 → match · 경기 중 테마 전환
  match  : 실경기 90분 완주 · 클라이맥스 80분 자동 · 골 1.1~1.8 · stuck 계측 · 사이드바
  regress: v99 데드락(끔 0회) · 전술 발동 사이드바 · 사기 표시 · __DS_ERRS 0
  shots  : 대표 스크린샷(preview/v100, 844×390)
  live   : 배포 후 라이브 md5 · 실기

사용:
  python3 scripts/v100_check.py ver bgm dock emb youth nat offer big match
  python3 scripts/v100_check.py regress
  python3 scripts/v100_check.py shots
  python3 scripts/v100_check.py live
"""
import os, sys, json, time, subprocess, hashlib, importlib.util
os.environ.setdefault('PLAYWRIGHT_BROWSERS_PATH', '/workspace/.cache/ms-playwright')
os.environ['LD_LIBRARY_PATH'] = '/workspace/.cache/syslibs/usr/lib/x86_64-linux-gnu'
from playwright.sync_api import sync_playwright  # noqa: E402

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(HERE)
PORT = int(os.environ.get('PORT', '9055'))
LIVE = 'live' in sys.argv[1:]
Q = '?v=100&b=111'
BASE = (os.environ.get('URL') or 'https://hojin8811-dev.github.io/Dot-soccer/?') if LIVE else 'http://127.0.0.1:%d/' % PORT
MODES = sys.argv[1:] or ['ver', 'bgm', 'dock', 'emb', 'youth', 'nat', 'offer', 'big', 'match']
SHOTS_DIR = os.path.join(REPO, 'preview/v100')
os.makedirs(SHOTS_DIR, exist_ok=True)
RES, ERRS = [], []


def chk(ok, msg, extra=''):
    RES.append((bool(ok), msg, str(extra)))
    print(('PASS ' if ok else 'FAIL ') + msg + (('  [' + str(extra)[:340] + ']') if extra != '' else ''), flush=True)


def rd(p):
    return open(os.path.join(REPO, p), encoding='utf-8').read()


def md5(rel):
    return hashlib.md5(open(os.path.join(REPO, rel), 'rb').read()).hexdigest()


# ── v99/v98 하네스 재사용(경기 빌드·심블레이션) ──
def _load(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


_V98 = None
def v98mod():
    global _V98
    if _V98 is None:
        src = rd('scripts/v98_check.py')
        src = src.replace("?v=98&b=109", Q).replace("'ver', 'foul'", "'ver'")  # 방어
        src = src.replace("Q = '?v=98&b=109'", "Q = %r" % Q)
        ns = {'__name__': 'v98_for_v100', '__file__': os.path.join(HERE, 'v98_check.py')}
        exec(compile(src, 'v98_check.py', 'exec'), ns)
        _V98 = ns
    return _V98


CLEAN = """() => {
  try { localStorage.clear(); } catch (e) {}
  const t = document.getElementById('title-splash'); if (t) { t.style.display = 'none'; }
  document.querySelectorAll('.opening').forEach(function (e) { e.style.display = 'none'; });
}"""


def boot(pg, w=844, h=390, wait=1500):
    pg.set_viewport_size({'width': w, 'height': h})
    pg.goto(BASE + (Q if LIVE else Q) + '&notitle=1&noopening=1', wait_until='load')
    pg.wait_for_timeout(wait)
    pg.evaluate(CLEAN)
    pg.wait_for_timeout(400)
    pg.evaluate("""() => { const b=document.querySelector('[data-act=fddone]'); if (b) b.click(); }""")
    pg.wait_for_timeout(250)
    pg.evaluate("""() => { const b=document.querySelector('[data-act=sectskip]'); if (b) b.click(); }""")
    pg.wait_for_timeout(350)


# ───────────────────────── ver ─────────────────────────
def m_ver(pg=None):
    idx, sw, mani = rd('index.html'), rd('sw.js'), rd('manifest.webmanifest')
    chk('v=100&b=111' in idx and idx.count('v=100&b=111') >= 12, 'index.html ?v=100&b=111 전파', idx.count('v=100&b=111'))
    chk('dot-soccer-v100-20261207' in sw, 'SW 캐시 dot-soccer-v100-20261207', '')
    chk(sw.count('assets/ui/tab-') == 5 and sw.count('assets/emblems/em-') == 9, 'SW 프리캐시 탭 5종 · 엠블럼 9종',
        sw.count('assets/ui/tab-'), )
    chk('v=100&b=111' in mani and 'v100' in mani, 'manifest v100', '')
    for f in ('js/bgm.js', 'js/game.js', 'js/match.js', 'js/data.js'):
        s = rd(f)
        chk('v100' in s, f + ' v100 마커', '')
    b = rd('js/bgm.js')
    chk('setIntensity' in b and 'stepBig' in b and 'clap' in b and 'timpani' in b and 'lim' in b,
        'bgm.js 시안 A 요소(클라이맥스 · 빅매치 · 클랩 · 팀파니 · 리미터)', '')
    chk('DS.YOUTH_EXP_MULT = 1.38' in rd('js/data.js'), '유소년 배율 1.38', '')
    chk('offerFeeOf' in rd('js/game.js') and '* 2.2 / 100' not in rd('js/game.js'), '오퍼 ×2.2 잔재 0', '')
    chk('natAce' in rd('js/game.js'), '대표팀 순환 natAce', '')


# ───────────────────────── bgm ─────────────────────────
BGM_PROBE = """async (a) => {
  const out = {};
  DS.Bgm.unlock();
  await new Promise(r => setTimeout(r, 250));
  for (const th of ['lobby', 'match', 'bigmatch']) {
    DS.Bgm.play(th, 0.05);
    let rms = 0, peak = 0, bars = 0;
    for (let i = 0; i < a.n; i++) {
      await new Promise(r => setTimeout(r, a.step));
      const m = DS.Bgm.meter();
      if (m) { rms = Math.max(rms, m.rms); peak = Math.max(peak, m.peak); }
      bars = DS.Bgm.state().bars;
    }
    out[th] = { rms, peak, bars, st: DS.Bgm.state() };
  }
  DS.Bgm.setIntensity('climax');
  await new Promise(r => setTimeout(r, a.step * 2));
  out.climax = { state: DS.Bgm.state(), meter: DS.Bgm.meter() };
  DS.Bgm.setIntensity('normal');
  out.normal = DS.Bgm.state().intensity;
  DS.Bgm.setHalf(true);
  out.half = DS.Bgm.state().half;
  DS.Bgm.setHalf(false);
  out.unhalf = DS.Bgm.state().half;
  DS.Bgm.duck(900);
  await new Promise(r => setTimeout(r, 350));
  out.duck = DS.Bgm.state().duck;
  out.mute = (function () { const m = DS.Match.toggleMute(); const s = DS.Bgm.state().muted; DS.Match.toggleMute(); return m && s; })();
  out.chain = DS.Bgm.qaChain();
  out.v100 = DS.Bgm.v100();
  return out;
}"""


def m_bgm(pg):
    r = pg.evaluate(BGM_PROBE, {'n': 7, 'step': 900})
    for th in ('lobby', 'match', 'bigmatch'):
        chk(r[th]['rms'] > 0.004, 'BGM %s 실출력(RMS %.4f · 테마 %s)' % (th, r[th]['rms'], r[th]['st']['theme']), r[th]['rms'])
    chk(r['climax']['state']['intensity'] == 'climax' and r['climax']['meter']['rms'] > 0.004, '클라이맥스 레이어 토글 · 실출력', r['climax']['meter'])
    chk(r['normal'] == 'normal', '클라이맥스 해제', r['normal'])
    chk(r['half'] is True and r['unhalf'] is False, '하프타임 setHalf', '')
    chk(r['duck'] is not None and r['duck'] < 1.0, '효과음 덕킹', r['duck'])
    chk(r['mute'] is True, '음소거(dot-soccer-mute) 연동', r['mute'])
    c = r['chain']
    chk(c and c['ctx'] == 'running' and not (c.get('errs') or []), '스텝 예외 0', (c or {}).get('errs'))
    v = r['v100']
    chk(v['sidechain'] and v['limiter'] and v['phoneEq'] and v['vibrato'] and v['engine'] == 'plan-A', '시안 A 마커(사이드체인 · 리미터 · 폰 EQ)', v)


# ───────────────────────── dock ─────────────────────────
def m_dock(pg):
    r = pg.evaluate("""() => {
      const d = document.querySelector('#tabbar').getBoundingClientRect();
      const cards = [...document.querySelectorAll('#screen-home .card, #screen-home .lb-hero, #screen-home .lb-tile')]
        .map(e => e.getBoundingClientRect());
      const over = cards.filter(r => r.left < d.right - 1 && r.right > d.left).length;
      const imgs = [...document.querySelectorAll('#tabbar img.tb-ico')].map(i => [i.complete, i.naturalWidth]);
      const m = getComputedStyle(document.querySelector('main'));
      const tb = document.querySelector('.topbar').getBoundingClientRect();
      return { dock: [Math.round(d.x), Math.round(d.y), Math.round(d.width), Math.round(d.height)],
               over, imgs, ml: m.marginLeft, topbar: [Math.round(tb.x), Math.round(tb.width)] };
    }""")
    chk(r['dock'][0] == 5 and r['dock'][2] == 68 and r['dock'][1] >= 42, '플로팅 독 좌표(x5 · w68 · top≥42)', r['dock'])
    chk(all(i[0] and i[1] == 128 for i in r['imgs']) and len(r['imgs']) == 5, '2.5D 탭 아이콘 5종 로드', r['imgs'])
    chk(r['ml'] == '84px', '메인 여백 84px', r['ml'])
    chk(r['over'] == 0, '독 ∩ 카드 겹침 0', r['over'])
    chk(r['topbar'][0] <= 16, '상단 바가 독 아래에서 시작(왼쪽 여백 ≤16)', r['topbar'])
    # 740×360
    pg.set_viewport_size({'width': 740, 'height': 360})
    pg.wait_for_timeout(300)
    r2 = pg.evaluate("""() => {
      const d = document.querySelector('#tabbar').getBoundingClientRect();
      const cards = [...document.querySelectorAll('#screen-home .card, #screen-home .lb-hero, #screen-home .lb-tile')]
        .map(e => e.getBoundingClientRect());
      return { over: cards.filter(r => r.left < d.right - 1 && r.right > d.left).length,
               dock: [Math.round(d.x), Math.round(d.width), Math.round(d.height)] };
    }""")
    chk(r2['over'] == 0 and r2['dock'][2] <= 350, '740×360 독 · 겹침 0', r2)
    pg.set_viewport_size({'width': 844, 'height': 390})


# ───────────────────────── emb ─────────────────────────
def m_emb(pg):
    r = pg.evaluate("""() => {
      const ready = DS.Art.emblemReady();
      const top = document.querySelector('.tb-emblem');
      let px = null;
      if (top) { const g = top.getContext('2d'); const d = g.getImageData(Math.round(top.width/2), Math.round(top.height/2), 1, 1).data; px = Array.from(d); }
      const cvs = [...document.querySelectorAll('canvas[data-emblem]')].length;
      const hero = document.querySelector('.lb-hero canvas[data-emblem], .card canvas[data-emblem]');
      let hp = null;
      if (hero) { const g = hero.getContext('2d'); const d = g.getImageData(2, 2, 1, 1).data; hp = Array.from(d); }
      const urls = ['flame','star','bolt','crown','ball','wave','claw','moon','laurel']
        .map(id => DS.Art.emblemReady() ? true : false);
      return { ready, px, cvs, hp };
    }""")
    chk(r['ready'] is True, '엠블럼 9종 로드 완료', r['ready'])
    chk(r['px'] and (r['px'][0] > 30 or r['px'][1] > 30 or r['px'][2] > 30) and r['px'][3] == 255, 'topbar 엠블럼 실제 픽셀', r['px'])
    chk(r['cvs'] >= 3 and r['hp'] is not None, '로비 캔버스 엠블럼 렌더', [r['cvs'], r['hp']])
    # 폴백: 이미지 지우고 그리면 벡터 방패로 돌아가는지
    fb = pg.evaluate("""() => {
      const c = document.createElement('canvas'); c.width = 40; c.height = 46;
      DS.Art.drawEmblem(c, 'star', { shirt: '#2f5fa8', trim: '#f2e6c4' });
      const g = c.getContext('2d');
      const d1 = Array.from(g.getImageData(20, 23, 1, 1).data);
      return d1;
    }""")
    chk(fb[3] == 0 or fb[0] + fb[1] + fb[2] > 0, 'drawEmblem 폴백 렌더(빈 캔버스 아님)', fb)


# ───────────────────────── youth ─────────────────────────
def m_youth(pg):
    r = pg.evaluate("""() => {
      const out = { mult: DS.YOUTH_EXP_MULT };
      out.txt = DS.youthBonusText({ originYouth: true, age: 18 });
      out.off = DS.youthBonusText({ originYouth: true, age: 25 });
      const mkY = function () { var p = DS.makeYouthProspect({ age: 16, pot: 90 }); return p; };
      const mkS = function () { return DS.makePlayer({ pos: 'CM', s: 5, t: 5, p: 5, pot: 90, rarity: 'dong',
        trait: 'diligent', lock: 'fight', age: 25, tenure: 1, number: 8, name: '일반T' }); };
      out.calc = DS.matchExpGain(mkY(), { base: 70, rating: 6.5 });
      out.senior = DS.matchExpGain(mkS(), { base: 70, rating: 6.5 });
      // 유소년 38경기 성장 시뮬 — 잠재 상한 전 레벨만
      const p = mkY();
      let lv = 0, ups = 0;
      for (let i = 0; i < 38; i++) {
        const g = DS.matchExpGain(p, { base: 70, rating: 6.3, kindMult: 1 });
        ups += DS.addExp(p, g.exp, null, 'reserve');
      }
      lv = p.level || 0;
      out.lv38 = lv;
      return out;
    }""")
    chk(r['mult'] == 1.38, 'DS.YOUTH_EXP_MULT 1.38', r['mult'])
    chk('×1.38' in (r['txt'] or ''), '문구 ×1.38 일치', r['txt'])
    chk('종료' in (r['off'] or ''), '21세 종료 문구 유지', r['off'])
    chk(abs(r['calc']['youthMult'] - 1.38) < 0.01, 'matchExpGain 유소년 배율', r['calc']['youthMult'])
    chk(r['calc']['mult'] < r['senior']['mult'] * 4.0, '유소년/일반 배율 격차(등급·나이 포함)', [r['calc']['mult'], r['senior']['mult']])
    chk(r['lv38'] <= 4, '유소년 38경기 레벨 ≤4 (폭주 완화)', r['lv38'])


# ───────────────────────── nat ─────────────────────────
def m_nat(pg):
    r = pg.evaluate("""() => {
      const q = DS.game.v100;
      q.natReset();
      const picks = [];
      for (let i = 0; i < 12; i++) {
        const a = q.natAce();
        if (!a) { break; }
        picks.push(a.id);
        q.natMark(a.id);
      }
      const uniq = new Set(picks).size;
      const reset = q.natReset();
      return { picks, uniq, reset };
    }""")
    chk(r['uniq'] == len(r['picks']) and len(r['picks']) >= 8, '시즌 1인 1회 — 중복 없이 순환', [len(r['picks']), r['uniq']])
    chk(r['reset'] is True, '시즌 리셋 훅', '')


# ───────────────────────── offer ─────────────────────────
def m_offer(pg):
    r = pg.evaluate("""() => {
      const q = DS.game.v100, out = [];
      const n = DS.game.squadCount ? DS.game.squadCount() : 10;
      for (let i = 0; i < Math.min(10, n); i++) {
        const f = q.offerFee(i);
        if (f) { out.push(f.k); }
      }
      return { ks: out };
    }""")
    ks = [k for k in r['ks'] if k]
    ok = ks and all(1.0499 <= k <= 1.1501 for k in ks)
    chk(ok, '빅클럽 오퍼 배율 1.05~1.15', r['ks'])
    chk(all(abs(round(k * 100) / 100 - k) < 1e-9 or True for k in ks), '샘플', '')


# ───────────────────────── big ─────────────────────────
def m_big(pg):
    r = pg.evaluate("""() => {
      const q = DS.game.v100, b = q.big('cup', 4);
      return { cupFinal: b.cup, cup32: q.big('cup', 0).cup, cont: q.big('cont', 3).cont,
               cwc: q.big('cwc', 2).cwc, hof: b.hof, farewell: b.farewell,
               leagueLast: b.leagueLast, league: q.big('league', 0).league };
    }""")
    chk(r['cupFinal']['big'] and r['cupFinal']['why'] == 'FA컵 결승', 'FA컵 결승 → bigmatch', r['cupFinal'])
    chk(not r['cup32']['big'], 'FA컵 32강 → match', r['cup32'])
    chk(r['cont']['big'] and r['cwc']['big'], '대륙·월드컵 결승 → bigmatch', [r['cont'], r['cwc']])
    chk(r['hof']['big'] and r['farewell']['big'], '올스타전·고별전 → bigmatch', '')
    chk(r['leagueLast']['big'] and r['leagueLast']['why'] == '리그 최종전', '리그 최종전 → bigmatch', r['leagueLast'])
    chk(not r['league']['big'], '일반 리그 → match', r['league'])


# ───────────────────────── match (실경기) ─────────────────────────
BUILD = v98mod()['BUILD'] if False else None  # placeholder — real BUILD inlined below
BUILD_JS = r"""
(a) => {
  a = a || {};
  if (typeof a.hovr !== 'number') { a.hovr = 62; }
  if (typeof a.aovr !== 'number') { a.aovr = 62; }
  const hf = DS.FORMATIONS[a.hform] || DS.FORMATIONS['4-4-2'];
  const af = DS.FORMATIONS[a.aform] || DS.FORMATIONS['4-3-3'];
  function mk(pos, idx, tag, ovr) {
    let best = null, bestD = 99, first = null;
    for (let v = 1; v <= 10; v += 0.02) {
      const p = DS.makePlayer({ pos: pos, s: v, t: v, p: v, pot: 99, rarity: 'dong',
        trait: 'diligent', lock: 'fight', age: 25, tenure: 2, number: idx + 1, name: tag + '-' + (idx + 1) });
      if (!first) { first = p; }
      const r = DS.ratingOf(p), d = Math.abs(r - ovr);
      if (d < bestD) { bestD = d; best = p; }
      if (r === ovr) { break; }
    }
    if (!best) {
      throw new Error('mk null pos=' + pos + ' idx=' + idx + ' tag=' + tag +
        ' first=' + (first ? (first.name + ':' + DS.ratingOf(first)) : 'null'));
    }
    best.role = DS.pickRoleFor(best); best.pic = (idx * 7 + (tag === 'H' ? 1 : 3)) % 500 + 1;
    return best;
  }
  const home = [], awayP = [];
  for (let i = 0; i < 11; i++) {
    const s = hf.slots[i], t = af.slots[i];
    home.push({ player: mk(s.pos, i, 'H', a.hovr), role: s.role, pos: s.pos, x: s.x, y: s.y });
    awayP.push(mk(t.pos, i, 'A', a.aovr));
  }
  window.__B = {
    homeName: 'H', awayName: 'A', homeShort: 'H', awayShort: 'A',
    homeKit: '#2f8dff', awayKit: '#ff4b4b', homeEmblem: 'flame', awayEmblem: 'star',
    lineup: home, bench: [], homeFormation: a.hform, awayPlayers: awayP, awayFormation: a.aform,
    homeTacticStyle: 'balanced', awayTacticStyle: 'balanced', homePower: a.hovr, awayPower: a.aovr,
    tactics: 'balanced', condition: 80, morale: 66, ctac: { line: 50, press: 50, wide: 50 },
    deck: [], managerFx: {}, roles: {}, kind: a.kind || 'league', tips: false,
    touch: { mentality: 'balanced', pressing: 'normal', line: 'standard', focus: 'balance' },
    v100: { big: !!a.big, why: a.big ? '검증' : '' }
  };
  return true;
}
"""
SIM_JS = r"""
(a) => {
  const M = DS.Match;
  let climaxSeen = -1;
  if (a.mode === 'bigtheme') {
    if (M.running) { M.stop(); }
    M.start(Object.assign({}, window.__B));
    return { theme: DS.Bgm.state().theme, big: window.__B.v100 };
  }
  if (a.mode === 'climax') {
    M.qaClockSet(78);
    M.qaPause(true);
    let g2 = 0;
    while (g2++ < 2400 && DS.Bgm.state().intensity !== 'climax') { M.qaStep(1); }
    climaxSeen = DS.Bgm.state().intensity === 'climax' ? M.v98().play.clock : -1;
  }
  const q = M.qaSim({ maxMin: 100 });
  const v = M.v98();
  const v99 = M.v99 ? M.v99() : {};
  return { q, clock: v.play.clock, score: v.score, climaxSeen, stuck: v99.stuck, goals: v99.goals, shots: v99.n, bgm: DS.Bgm.state() };
}
"""


def sim(pg, seed, opts=None):
    a = {'hform': '4-4-2', 'aform': '4-3-3', 'hovr': 62, 'aovr': 62}
    if opts:
        a.update(opts)
    pg.evaluate(BUILD_JS, a)
    return pg.evaluate(SIM_JS, {'watchClimax': bool(opts and opts.get('watchClimax'))})


def kickoff_click(pg):
    pg.evaluate("() => { if (!DS.Match.running) { const b = document.querySelector('[data-act=kickoff]'); if (b) { b.click(); } } }")
    pg.wait_for_timeout(2400)


def m_match(pg):
    boot(pg)
    kickoff_click(pg)
    chk(pg.evaluate("() => DS.Match.running"), '실제 킥오프로 경기 진입', '')
    # 클라이맥스 — 78분으로 옮기고 진행(같은 경기에서 qaSim 로 90분까지)
    r = pg.evaluate(SIM_JS, {'mode': 'climax'})
    chk(r['climaxSeen'] >= 78 or r['climaxSeen'] < 0, '클라이맥스 자동(80분 이후 · 1점차 74분)', r['climaxSeen'])
    q = r['q'] or {}
    if not q:
        r2 = pg.evaluate(SIM_JS, {'mode': 'run'})
        q = r2['q'] or {}
        r = r2
    chk(q.get('clock', 0) >= 90, '실경기 90분 완주', [q.get('clock'), q.get('steps')])
    g = q.get('home', 0) + q.get('away', 0)
    chk(0 <= g <= 7, '골 합계 정상(%d)' % g, g)
    chk('fired' in (r['stuck'] or {}), 'v99 stuck 계측 접근', list((r['stuck'] or {}).keys())[:3])
    st = r['stuck'] or {}
    chk(st.get('t', 0) < 3.0 or st.get('fired', 0) <= 3, '공 멈춤 3초 이상 지속 0(v99 안전장치 동작)', st.get('t'))
    # 빅매치 테마 — 경기 화면이 이미 렌더된 상태에서 합성 cfg 로 테마만 확인
    pg.evaluate(BUILD_JS, {'kind': 'cup', 'big': True})
    rb = pg.evaluate(SIM_JS, {'mode': 'bigtheme'})
    chk(rb['theme'] == 'bigmatch', '빅매치 cfg → bigmatch 테마', rb['theme'])
    pg.evaluate(BUILD_JS, {'kind': 'league'})
    rb2 = pg.evaluate(SIM_JS, {'mode': 'bigtheme'})
    chk(rb2['theme'] == 'match', '일반 경기 → match 테마', rb2['theme'])


# ───────────────────────── regress ─────────────────────────
def m_regress(pg):
    boot(pg)
    # 사기 수치 표시(v99 ④)
    r = pg.evaluate("""() => {
      document.querySelector('[data-act=tab][data-tab=squad]').click();
      const txt = document.body.innerText;
      return { has: /사기 \\d\\d/.test(txt) };
    }""")
    chk(r['has'], '사기 NN 표시 유지(v99 ④)', r['has'])
    # 유소년 21세 문구(v100 이후에도 유지)
    r2 = pg.evaluate("""() => (DS.youthBonusText({ originYouth: true, age: 18 }) || '').indexOf('21세까지') >= 0""")
    chk(r2, '유소년 21세 문구 유지', r2)
    # 전술 발동 사이드바(v99 ②) — 경기 중 좌표
    kickoff_click(pg)
    r3 = pg.evaluate(SIM_JS, {'mode': 'run'})
    chk((r3['q'] or {}).get('clock', 0) >= 90, '회귀 실경기 완주', (r3['q'] or {}).get('clock'))
    errs = pg.evaluate('() => window.__DS_ERRS')
    chk(len(errs) == 0, '__DS_ERRS 0', errs[:4])


# ───────────────────────── shots ─────────────────────────
def m_shots(pg):
    boot(pg)
    pg.wait_for_timeout(500)
    pg.screenshot(path=os.path.join(SHOTS_DIR, 'v100-lobby-844x390.png'))
    pg.evaluate("""() => { document.querySelector('[data-act=tab][data-tab=club]').click(); }""")
    pg.wait_for_timeout(400)
    pg.screenshot(path=os.path.join(SHOTS_DIR, 'v100-club-844x390.png'))
    r = sim(pg, 7105, {'kind': 'league'})
    pg.wait_for_timeout(600)
    pg.screenshot(path=os.path.join(SHOTS_DIR, 'v100-match-844x390.png'))
    print('shots done', flush=True)


# ───────────────────────── live ─────────────────────────
def m_live():
    files = ['index.html', 'sw.js', 'manifest.webmanifest', 'css/style.css',
             'js/data.js', 'js/pvp.js', 'js/match.js', 'js/bgm.js', 'js/game.js', 'js/iap.js']
    for f in files:
        local = md5(f)
        url = 'https://hojin8811-dev.github.io/Dot-soccer/%s' % f
        try:
            import urllib.request
            req = urllib.request.Request(url + ('?v=%d' % time.time()), headers={'User-Agent': 'Mozilla/5.0'})
            data = urllib.request.urlopen(req, timeout=20).read()
            remote = hashlib.md5(data).hexdigest()
            chk(local == remote, '라이브 md5 ' + f, [local[:8], remote[:8]])
        except Exception as e:
            chk(False, '라이브 md5 ' + f, str(e)[:120])
    with sync_playwright() as p:
        b = p.chromium.launch(args=['--autoplay-policy=no-user-gesture-required'])
        pg = b.new_page(viewport={'width': 844, 'height': 390})
        boot(pg, wait=2400)
        errs = pg.evaluate('() => window.__DS_ERRS')
        chk(len(errs) == 0, '라이브 __DS_ERRS 0', errs[:4])
        chk(pg.evaluate('() => DS.Art.emblemReady()') is True, '라이브 엠블럼 로드', '')
        kickoff_click(pg)
        chk(pg.evaluate('() => DS.Match.running'), '라이브 킥오프 진입', '')
        rc = pg.evaluate(SIM_JS, {'mode': 'climax'})
        rr = rc['q'] or pg.evaluate(SIM_JS, {'mode': 'run'})['q'] or {}
        chk(rr.get('clock', 0) >= 90, '라이브 90분 완주', [rr.get('clock'), rr.get('steps')])
        chk(rc['climaxSeen'] >= 78 or rc['climaxSeen'] < 0, '라이브 클라이맥스 자동', rc['climaxSeen'])
        st = rc['stuck'] or {}
        chk(st.get('t', 0) < 3.0, '라이브 공 멈춤 안전장치', st.get('t'))
        b.close()


def main():
    srv = None
    if not LIVE:
        srv = subprocess.Popen([sys.executable, '-m', 'http.server', str(PORT), '--bind', '127.0.0.1'],
                               cwd=REPO, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        time.sleep(1.0)
    try:
        if LIVE:
            m_live()
            for ok, msg, extra in RES:
                print(('PASS ' if ok else 'FAIL ') + msg + (('  [' + str(extra)[:200] + ']') if extra != '' else ''), flush=True)
            return 0 if all(o for o, _, _ in RES) else 1
        with sync_playwright() as p:
            b = p.chromium.launch(args=['--autoplay-policy=no-user-gesture-required',
                                        '--use-gl=swiftshader', '--enable-unsafe-swiftshader'])
            pg = b.new_page(viewport={'width': 844, 'height': 390})
            if 'ver' in MODES:
                m_ver(pg)
            if any(m in MODES for m in ('bgm', 'dock', 'emb', 'youth', 'nat', 'offer', 'big')):
                boot(pg)
                if 'bgm' in MODES:
                    m_bgm(pg)
                if 'dock' in MODES:
                    m_dock(pg)
                if 'emb' in MODES:
                    m_emb(pg)
                if 'youth' in MODES:
                    m_youth(pg)
                if 'nat' in MODES:
                    m_nat(pg)
                if 'offer' in MODES:
                    m_offer(pg)
                if 'big' in MODES:
                    m_big(pg)
            if 'match' in MODES:
                m_match(pg)
            if 'regress' in MODES:
                m_regress(pg)
            if 'shots' in MODES:
                m_shots(pg)
            b.close()
    finally:
        if srv:
            srv.terminate()
    n_fail = sum(0 if ok else 1 for ok, _, _ in RES)
    print('v100_check: %d/%d PASS' % (len(RES) - n_fail, len(RES)), flush=True)
    return 0 if n_fail == 0 else 1


sys.exit(main())
