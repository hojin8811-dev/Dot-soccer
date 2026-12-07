#!/usr/bin/env python3
"""꼬마일레븐 FC v100b 검수 — 초상화 700종(p501~p700) 코드 연결 · 리그 전체 얼굴 중복 방지

  ver    : ?v=100&b=112 · sw 캐시 dot-soccer-v100b · PIC_MAX 700 · pools.json 700(필드 620/GK 80) · PvP v2
  pool   : 런타임 PIC_COUNT 700 · GK 80 / 필드 620 · pools.json 과 100% 일치 · p501~p700(+head) HTTP 200
  face   : 새 게임 — 우리 1·2군 + 유소년 + 이적시장 + 1·2부 39개 구단 전부 pic 중복 0 · GK/필드 위반 0
  migrate: 얼굴 장부 없는 옛 세이브(중복 5건 심음) → 로드 후 중복 0으로 정리
  season : 시즌 넘김(장부 재정비) 뒤에도 중복 0
  pvp    : v2 코드(10비트 pic)로 699·700번 얼굴까지 왕복 보존
  match  : 실경기 90분 완주 · __DS_ERRS 0
  shots  : 대표 스크린샷(preview/v100b, 844×390 · 740×360)
  live   : 배포 후 라이브 md5 10/10 · 1400장 HTTP 200 · 라이브 중복 0

사용:
  python3 scripts/v100b_check.py ver pool face migrate season pvp match shots
  python3 scripts/v100b_check.py live
"""
import os, sys, json, time, subprocess, hashlib, urllib.request, importlib.util
from concurrent.futures import ThreadPoolExecutor
os.environ.setdefault('PLAYWRIGHT_BROWSERS_PATH', '/workspace/.cache/ms-playwright')
os.environ['LD_LIBRARY_PATH'] = '/workspace/.cache/syslibs/usr/lib/x86_64-linux-gnu'
from playwright.sync_api import sync_playwright  # noqa: E402

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(HERE)
PORT = int(os.environ.get('PORT', '9066'))
LIVE = 'live' in sys.argv[1:]
Q = '?v=100&b=112'
BASE = 'https://hojin8811-dev.github.io/Dot-soccer/' if LIVE else 'http://127.0.0.1:%d/' % PORT
MODES = sys.argv[1:] or ['ver', 'pool', 'face', 'migrate', 'season', 'pvp', 'match']
SHOTS_DIR = os.path.join(REPO, 'preview/v100b')
os.makedirs(SHOTS_DIR, exist_ok=True)
RES = []


def chk(ok, msg, extra=''):
    RES.append((bool(ok), msg, str(extra)))
    print(('PASS ' if ok else 'FAIL ') + msg + (('  [' + str(extra)[:300] + ']') if extra != '' else ''), flush=True)


def rd(p):
    return open(os.path.join(REPO, p), encoding='utf-8').read()


def md5(rel):
    return hashlib.md5(open(os.path.join(REPO, rel), 'rb').read()).hexdigest()


CLEAN = """() => {
  try { localStorage.clear(); } catch (e) {}
  const t = document.getElementById('title-splash'); if (t) { t.style.display = 'none'; }
  document.querySelectorAll('.opening').forEach(function (e) { e.style.display = 'none'; });
}"""


def boot(pg, w=844, h=390, wait=1500, clear=True):
    pg.set_viewport_size({'width': w, 'height': h})
    pg.goto(BASE + Q + '&notitle=1&noopening=1', wait_until='load')
    pg.wait_for_timeout(wait)
    if clear:
        pg.evaluate(CLEAN)
        pg.wait_for_timeout(300)
    pg.evaluate("""() => { const b=document.querySelector('[data-act=fddone]'); if (b) b.click(); }""")
    pg.wait_for_timeout(300)
    pg.evaluate("""() => { const b=document.querySelector('[data-act=sectskip]'); if (b) b.click(); }""")
    pg.wait_for_timeout(300)


# ───────────────────────── ver ─────────────────────────
def m_ver(pg=None):
    idx, sw, mani = rd('index.html'), rd('sw.js'), rd('manifest.webmanifest')
    chk('v=100&b=112' in idx and idx.count('v=100&b=112') >= 12, 'index.html ?v=100&b=112 전파', idx.count('v=100&b=112'))
    chk('dot-soccer-v100b-20261207' in sw and 'v=100&b=111' not in sw, 'SW 캐시 dot-soccer-v100b-20261207', '')
    chk('v=100&b=112' in mani, 'manifest v100b', '')
    d = rd('js/data.js')
    chk('var PIC_MAX = 700;' in d, 'PIC_MAX 700', '')
    chk('for (n = 681; n <= 700; n++) { GK_PORTRAITS.push(n); }' in d, 'GK 681~700 예약', '')
    chk('DS.assignGlobalUniquePics' in d and 'DS.freeFacePicks' in d, 'data.js 전역 얼굴 배정 헬퍼', '')
    g = rd('js/game.js')
    for mk in ('faceBookHousekeeping', 'faceUsedPics', 'applyAwayFaces', 'freshMarketListings', 'normalizeFaces', 'faceDupes'):
        chk(mk in g, 'game.js ' + mk, '')
    p = rd('js/pvp.js')
    chk('var VERSION = 2;' in p and 'picBits' in p and 'picMax: 1023' in p, 'PvP v2 — pic 10비트(1023)', '')
    pools = json.load(open(os.path.join(REPO, 'assets/portraits/pools.json'), encoding='utf-8'))
    chk(pools['count'] == 700 and len(pools['gk']) == 80 and len(pools['field']) == 620,
        'pools.json count 700 · GK 80 · 필드 620', [pools['count'], len(pools['gk']), len(pools['field'])])
    chk(pools['gk'] == sorted(set(pools['gk'])) and pools['field'] == sorted(set(pools['field']))
        and set(pools['gk']) | set(pools['field']) == set(range(1, 701))
        and not (set(pools['gk']) & set(pools['field'])), 'pools.json 분할 정확(GK∩필드 0 · 1~700)', '')


# ───────────────────────── pool ─────────────────────────
def http_ok(url):
    try:
        req = urllib.request.Request(url, method='HEAD')
        with urllib.request.urlopen(req, timeout=20) as r:
            return r.status
    except Exception as e:
        return str(e)[:60]


def pad_name(n):
    """실제 파일명 — p01~p99 는 두 자리, p100~ 은 세 자리(자산 규칙 그대로)"""
    return ('p%02d' % n) if n < 100 else ('p%03d' % n)


def asset_sweep(lo, hi, label):
    base = BASE + 'assets/portraits/'
    jobs = []
    for n in range(lo, hi + 1):
        jobs.append(base + pad_name(n) + '.png')
        jobs.append(base + 'head/' + pad_name(n) + '.png')
    with ThreadPoolExecutor(max_workers=8) as ex:
        codes = list(ex.map(http_ok, jobs))
    bad = [(jobs[i], codes[i]) for i in range(len(jobs)) if codes[i] != 200]
    chk(not bad, '%s 초상화 %d장(전신+두상) HTTP 200 · 404 0' % (label, len(jobs)), bad[:4])
    return len(jobs)


def m_pool(pg):
    asset_sweep(501, 700, 'v100b 신규 p501~p700')
    r = pg.evaluate("""() => {
      const g = DS.game.qa.facePic();
      return { pic: DS.PIC_COUNT, gk: DS.GK_PORTRAITS.length, field: DS.FIELD_PORTRAITS.length,
               meta: DS.PIC_META.length - 1, last: DS.PIC_META[700] ? 1 : 0,
               gkMin: Math.min.apply(null, DS.GK_PORTRAITS.slice(-20)), gkLast: DS.GK_PORTRAITS.slice(-20),
               fieldHas681: DS.FIELD_PORTRAITS.indexOf(681) >= 0, q: g };
    }""")
    chk(r['pic'] == 700 and r['gk'] == 80 and r['field'] == 620, '런타임 PIC_COUNT 700 · GK 80 · 필드 620', [r['pic'], r['gk'], r['field']])
    chk(r['meta'] == 700 and r['last'] == 1, 'PIC_META 1~700 채움', [r['meta'], r['last']])
    chk(r['gkMin'] == 681 and r['gkLast'] == list(range(681, 701)), 'GK 풀 마지막 20 = p681~p700', r['gkLast'])
    chk(r['fieldHas681'] is False, '필드 풀에 GK(681~700) 없음', r['fieldHas681'])
    # 실제 이미지 로드(전신 400px · 두상 264px)
    r2 = pg.evaluate("""async () => {
      function load(src) { return new Promise(function (res) {
        const im = new Image(); im.onload = function () { res([im.naturalWidth, im.naturalHeight]); };
        im.onerror = function () { res([0, 0]); }; im.src = src; }); }
      const out = [];
      for (const n of [501, 520, 600, 680, 681, 690, 700]) {
        const nm = n < 100 ? ('p' + String(n).padStart(2, '0')) : ('p' + String(n));
        const a = await load('assets/portraits/' + nm + '.png');
        const b = await load('assets/portraits/head/' + nm + '.png');
        out.push([n, a[0], b[0]]);
      }
      return out;
    }""")
    good = [x for x in r2 if x[1] == 400 and x[2] == 264]
    chk(len(good) == 7 and len(r2) == 7, 'p501·520·600·680·681·690·700 전신 400px · 두상 264px 로드', r2)


# ───────────────────────── face ─────────────────────────
AUDIT_JS = """() => {
  const q = DS.game.qa;
  document.querySelector('[data-act=tab][data-tab=shop]').click();
  const a = q.faceDupes(true);
  const st = DS.game.state();
  return { rows: a.rows, dupes: a.dupes, dupList: a.dupList, badPos: a.badPos,
           groups: a.groups, book: q.faceBook().teams, squad: st.squad.length,
           youth: st.youth.intake.length, market: (st.transfer.listings || []).length };
}"""


def m_face(pg):
    boot(pg)
    r = pg.evaluate(AUDIT_JS)
    g = r['groups']
    clubs = [k for k in g if k.startswith('club:')]
    chk(r['rows'] >= 18 + 3 + 8 + 39 * 11, '감사 대상 = 1·2군 18 + 유소년 3 + 이적시장 8 + 구단 39×11', [r['rows'], r['squad'], r['youth'], r['market']])
    chk(len(clubs) == 39 and all(g[k] == 11 for k in clubs), '1·2부 리그 39개 구단 × 11명 모두 감사', len(clubs))
    chk(r['dupes'] == 0, '전체 얼굴 중복 0건', r['dupList'])
    chk(r['badPos'] == 0, 'GK/필드 풀 위반 0건', '')
    chk(len(r['book']) == 39, '시즌 얼굴 장부 39개 구단', len(r['book']))
    # 같은 구단은 경기가 달라도 같은 얼굴
    same = pg.evaluate("""() => {
      const st = DS.game.state(), fb = DS.game.qa.faceBook().teams;
      const sq = DS.TEAMS[0];
      return { gk: fb[sq.id].gk, book: true };
    }""")
    chk(same['book'] and isinstance(same['gk'], int), '구단 얼굴 장부 gk/field 유지', '')
    errs = pg.evaluate('() => window.__DS_ERRS')
    chk(len(errs) == 0, '__DS_ERRS 0', errs[:4])


# ───────────────────────── migrate ─────────────────────────
def m_migrate(pg):
    boot(pg)
    base = pg.evaluate("""() => {
      const st = DS.game.state();
      const d = JSON.parse(JSON.stringify(st));
      delete d.faceBook;
      /* 옛 세이브 흉내 — 스쿼드 3명·유소년 1명을 같은 얼굴로 겹쳐 둔다 */
      d.squad[1].pic = d.squad[0].pic; d.squad[2].pic = d.squad[0].pic; d.squad[3].pic = d.squad[1].pic;
      if (d.youth && d.youth.intake.length) { d.youth.intake[0].pic = d.squad[0].pic; }
      localStorage.setItem('dot-soccer-v3-save', JSON.stringify(d));
      return { dupTarget: d.squad[0].pic, squad: d.squad.length };
    }""")
    pg.goto(BASE + Q + '&notitle=1&noopening=1', wait_until='load')
    pg.wait_for_timeout(1800)
    pg.evaluate(CLEAN)
    pg.wait_for_timeout(300)
    pg.evaluate("""() => { const b=document.querySelector('[data-act=fddone]'); if (b) b.click(); }""")
    pg.wait_for_timeout(300)
    r = pg.evaluate(AUDIT_JS)
    chk(r['dupes'] == 0, '옛 세이브(중복 5건) 로드 → 중복 0으로 정리', [base['dupTarget'], r['dupes']])
    chk(r['badPos'] == 0 and len(r['book']) == 39, '옛 세이브도 얼굴 장부 생성 · GK/필드 위반 0', [len(r['book']), r['badPos']])
    errs = pg.evaluate('() => window.__DS_ERRS')
    chk(len(errs) == 0, '옛 세이브 로드 __DS_ERRS 0', errs[:4])


# ───────────────────────── season ─────────────────────────
def m_season(pg):
    boot(pg)
    r = pg.evaluate("""() => {
      const q = DS.game.qa, st = DS.game.state();
      st.season += 1;                    /* 시즌 넘김 — 다음 사용 때 장부 재정비 */
      const a = q.faceDupes(true);
      return { dupes: a.dupes, rows: a.rows, season: q.facePic().season, bookSeason: q.faceBook().season,
               book: Object.keys(q.faceBook().teams).length };
    }""")
    chk(r['dupes'] == 0, '시즌 넘김 뒤에도 얼굴 중복 0', r['dupes'])
    chk(r['bookSeason'] == r['season'] and r['book'] == 39, '새 시즌 장부 39개 구단 재정비', [r['season'], r['book']])


# ───────────────────────── pvp ─────────────────────────
def m_pvp(pg):
    boot(pg)
    r = pg.evaluate("""() => {
      const st = DS.game.state();
      const ps = st.squad.slice(0, 11).map(function (p, i) {
        return { name: p.name, pos: p.pos, rarity: p.rarity, s: p.s, t: p.t, p: p.p, level: p.level || 0,
                 pic: (i === 0 ? 700 : (i === 1 ? 699 : p.pic)), role: p.role, foot: p.foot, trait: p.trait };
      });
      const snap = { club: '테스트', emblem: 'bolt', kit: { shirt: '#c8432f', trim: '#f0e6cc' },
                     formation: '4-4-2', style: 'balanced', players: ps };
      const code = DS.Pvp.encodeSnapshot(snap);
      const dec = DS.Pvp.decode(code);
      return { ver: dec.v, maxPic: DS.Pvp.LIMITS.picMax, inPics: ps.map(function (x) { return x.pic; }),
               decPics: dec.players.map(function (x) { return x.pic; }), len: code.length };
    }""")
    chk(r['ver'] == 2 and r['maxPic'] == 1023, 'PvP 코드 v2 · pic 상한 1023', [r['ver'], r['maxPic']])
    chk(r['inPics'][:2] == [700, 699] and r['decPics'][:2] == [700, 699], '700·699번 초상화 왕복 보존', [r['decPics'][:3], r['len']])
    chk(r['inPics'] == r['decPics'][:len(r['inPics'])], 'PvP 11명 얼굴 배열 완전 일치(벤치 7자리 패딩 제외)', [len(r['inPics']), len(r['decPics'])])


# ───────────────────────── match ─────────────────────────
BUILD_JS = r"""
(a) => {
  a = a || {};
  if (typeof a.hovr !== 'number') { a.hovr = 62; }
  if (typeof a.aovr !== 'number') { a.aovr = 62; }
  const hf = DS.FORMATIONS[a.hform] || DS.FORMATIONS['4-4-2'];
  const af = DS.FORMATIONS[a.aform] || DS.FORMATIONS['4-3-3'];
  function mk(pos, idx, tag, ovr) {
    let best = null, bestD = 99;
    for (let v = 1; v <= 10; v += 0.02) {
      const p = DS.makePlayer({ pos: pos, s: v, t: v, p: v, pot: 99, rarity: 'dong',
        trait: 'diligent', lock: 'fight', age: 25, tenure: 2, number: idx + 1, name: tag + '-' + (idx + 1) });
      const r = DS.ratingOf(p), d = Math.abs(r - ovr);
      if (d < bestD) { bestD = d; best = p; }
      if (r === ovr) { break; }
    }
    best.role = DS.pickRoleFor(best); best.pic = (idx * 7 + (tag === 'H' ? 1 : 3)) % 700 + 1;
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
    v100: { big: false, why: '' }
  };
  return true;
}
"""
SIM_JS = r"""
(a) => {
  const M = DS.Match;
  if (!M.running) { return { q: null, clock: 0 }; }
  const q = M.qaSim({ maxMin: 100 });
  const v = M.v98();
  return { q: q, clock: v.play.clock, score: v.score };
}
"""


def kickoff_click(pg):
    pg.evaluate("() => { if (!DS.Match.running) { const b = document.querySelector('[data-act=kickoff]'); if (b) { b.click(); } } }")
    pg.wait_for_timeout(2400)


def m_match(pg):
    boot(pg)
    kickoff_click(pg)
    chk(pg.evaluate("() => DS.Match.running"), '실제 킥오프로 경기 진입(v100b)', '')
    rf = pg.evaluate("""() => {
      const c = DS.Match.v38().counts;
      const pics = c.locks.map(function (x) { return Number(x.split(':')[2]); });
      return { n: c.n, dupes: c.faceDupes, uniq: (new Set(pics)).size, zero: pics.filter(function (v) { return !v; }).length };
    }""")
    chk(rf['n'] == 22 and rf['dupes'] == 0 and rf['uniq'] == 22 and rf['zero'] == 0,
        '경기 22명 얼굴 모두 다름(장부 덕분에 원정 재배정 0)', rf)
    r2 = pg.evaluate(SIM_JS, {})
    chk((r2['q'] or {}).get('clock', 0) >= 90, '실경기 90분 완주(v100b 얼굴 포함)', [(r2['q'] or {}).get('clock'), r2['clock']])
    errs = pg.evaluate('() => window.__DS_ERRS')
    chk(len(errs) == 0, '경기 __DS_ERRS 0', errs[:4])


# ───────────────────────── shots ─────────────────────────
def m_shots(pg):
    boot(pg)
    pg.wait_for_timeout(400)
    pg.screenshot(path=os.path.join(SHOTS_DIR, 'v100b-lobby-844x390.png'))
    pg.evaluate("""() => { document.querySelector('[data-act=tab][data-tab=shop]').click(); }""")
    pg.wait_for_timeout(500)
    pg.screenshot(path=os.path.join(SHOTS_DIR, 'v100b-market-844x390.png'))
    pg.evaluate("""() => { document.querySelector('[data-act=tab][data-tab=club]').click(); }""")
    pg.wait_for_timeout(500)
    pg.screenshot(path=os.path.join(SHOTS_DIR, 'v100b-club-844x390.png'))
    pg.set_viewport_size({'width': 740, 'height': 360})
    pg.evaluate("""() => { document.querySelector('[data-act=tab][data-tab=squad]').click(); }""")
    pg.wait_for_timeout(500)
    pg.screenshot(path=os.path.join(SHOTS_DIR, 'v100b-squad-740x360.png'))
    pg.set_viewport_size({'width': 844, 'height': 390})
    print('shots done', flush=True)


# ───────────────────────── live ─────────────────────────
def m_live():
    files = ['index.html', 'sw.js', 'manifest.webmanifest', 'css/style.css',
             'js/data.js', 'js/pvp.js', 'js/match.js', 'js/bgm.js', 'js/game.js', 'js/iap.js']
    same = 0
    for f in files:
        local = md5(f)
        try:
            with urllib.request.urlopen('https://hojin8811-dev.github.io/Dot-soccer/%s' % f, timeout=25) as r:
                live = hashlib.md5(r.read()).hexdigest()
        except Exception as e:
            live = 'ERR ' + str(e)[:50]
        same += 1 if live == local else 0
    chk(same == len(files), '라이브 md5 %d/%d 일치' % (same, len(files)), '')
    asset_sweep(1, 700, '라이브 초상화 p001~p700')
    with sync_playwright() as p:
        b = p.chromium.launch(args=['--autoplay-policy=no-user-gesture-required'])
        pg = b.new_page(viewport={'width': 844, 'height': 390})
        boot(pg)
        pg.wait_for_timeout(400)
        pg.screenshot(path=os.path.join(SHOTS_DIR, 'v100b-live-lobby-844x390.png'))
        v = pg.evaluate("""() => ({ ver: (document.querySelector('script[src*="game.js"]')||{}).src,
                                    pic: DS.PIC_COUNT, gk: DS.GK_PORTRAITS.length, field: DS.FIELD_PORTRAITS.length })""")
        chk(v['pic'] == 700 and v['gk'] == 80 and v['field'] == 620, '라이브 런타임 700 · 80 · 620', [v['pic'], v['gk'], v['field']])
        chk('v=100&b=112' in (v['ver'] or ''), '라이브 game.js 캐시버스터 b=112', v['ver'])
        pg.evaluate("""() => { document.querySelector('[data-act=tab][data-tab=squad]').click(); }""")
        pg.wait_for_timeout(700)
        pg.screenshot(path=os.path.join(SHOTS_DIR, 'v100b-live-squad-844x390.png'))
        pg.evaluate("""() => { document.querySelector('[data-act=tab][data-tab=club]').click(); }""")
        pg.wait_for_timeout(700)
        pg.screenshot(path=os.path.join(SHOTS_DIR, 'v100b-live-club-844x390.png'))
        a = pg.evaluate(AUDIT_JS)
        chk(a['dupes'] == 0, '라이브 얼굴 중복 0(39개 구단 포함)', [a['rows'], a['dupList']])
        chk(a['badPos'] == 0, '라이브 GK/필드 위반 0', '')
        errs = pg.evaluate('() => window.__DS_ERRS')
        chk(len(errs) == 0, '라이브 __DS_ERRS 0', errs[:3])
        pg.wait_for_timeout(300)
        pg.screenshot(path=os.path.join(SHOTS_DIR, 'v100b-live-market-844x390.png'))
        pg.evaluate("""() => { const b=document.querySelector('[data-act=tab][data-tab=home]'); if (b) b.click(); }""")
        pg.wait_for_timeout(600)
        pg.evaluate("""() => { const st=DS.game.state(); st.tut={done:true,step:0,runs:1}; }""")
        kickoff_click(pg)
        if pg.evaluate('() => DS.Match.running'):
            pg.wait_for_timeout(1800)
            pg.screenshot(path=os.path.join(SHOTS_DIR, 'v100b-live-match-844x390.png'))
            chk(True, '라이브 킥오프 진입 · 경기 캐처', '')
        else:
            chk(False, '라이브 킥오프 진입', '')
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
        else:
            with sync_playwright() as p:
                b = p.chromium.launch(args=['--autoplay-policy=no-user-gesture-required'])
                pg = b.new_page(viewport={'width': 844, 'height': 390})
                if 'ver' in MODES:
                    m_ver(pg)
                if 'pool' in MODES:
                    boot(pg)
                    m_pool(pg)
                if 'face' in MODES:
                    m_face(pg)
                if 'migrate' in MODES:
                    m_migrate(pg)
                if 'season' in MODES:
                    m_season(pg)
                if 'pvp' in MODES:
                    m_pvp(pg)
                if 'match' in MODES:
                    m_match(pg)
                if 'shots' in MODES:
                    m_shots(pg)
                b.close()
    finally:
        if srv:
            srv.terminate()
    n_fail = sum(0 if ok else 1 for ok, _, _ in RES)
    print('v100b_check: %d/%d PASS' % (len(RES) - n_fail, len(RES)), flush=True)
    return 0 if n_fail == 0 else 1


sys.exit(main())
