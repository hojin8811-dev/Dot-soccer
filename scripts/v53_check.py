#!/usr/bin/env python3
"""v53 검증 — ①클럽하우스 시설 제거·3탭 ②유소년 등급별 완숙 곡선 ③자리 적성 페널티.

사용:
  python3 scripts/v53_check.py [출력폴더] [all|club|youth|apt|regress|layout|live]
  URL='https://hojin8811-dev.github.io/Dot-soccer/?v=53&b=55' python3 scripts/v53_check.py out live
"""
import hashlib, json, os, subprocess, sys, time, urllib.parse, urllib.request

os.environ.setdefault('PLAYWRIGHT_BROWSERS_PATH', '/workspace/.cache/ms-playwright')
os.environ['LD_LIBRARY_PATH'] = ('/workspace/.cache/syslibs/usr/lib/x86_64-linux-gnu:'
                                 '/workspace/.cache/syslibs/lib/x86_64-linux-gnu:'
                                 + os.environ.get('LD_LIBRARY_PATH', ''))
from playwright.sync_api import sync_playwright

ROOT = os.environ.get('ROOT', '/workspace/ds-v53')
CHROME = '/workspace/.cache/ms-playwright/chromium-1255/chrome-linux64/chrome'
PORT = int(os.environ.get('PORT') or (8900 + (os.getpid() % 400)))
OUT = sys.argv[1] if len(sys.argv) > 1 else f'{ROOT}/preview/v53'
MODE = sys.argv[2] if len(sys.argv) > 2 else 'all'
os.makedirs(OUT, exist_ok=True)
LIVE = os.environ.get('URL')
BASE = LIVE or f'http://127.0.0.1:{PORT}/index.html?v=53&b=55'
TAG = 'v53-live' if LIVE else 'v53'
PAGES = ['index.html', 'js/data.js', 'js/pvp.js', 'js/match.js', 'js/bgm.js', 'js/game.js', 'css/style.css', 'sw.js']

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


def goto(pg, url=None):
    pg.goto(url or BASE, wait_until='networkidle')
    time.sleep(0.7)


def fresh(pg):
    goto(pg)
    pg.evaluate('localStorage.clear()')
    goto(pg)
    pg.evaluate("() => { const S = DS.game.state(); S.tut = { done: true, step: 0, runs: 1 }; DS.game.save(); }")


def kickoff(pg):
    pg.evaluate("() => { const b = document.querySelector('#screen-home [data-act=\"kickoff\"]'); if (b) { b.click(); } }")
    return wait_until(pg, '() => !!(DS.Match && DS.Match.running)', timeout=25)


def wait_until(pg, expr, timeout=60, step=0.4):
    t0 = time.time()
    while time.time() - t0 < timeout:
        v = pg.evaluate(expr)
        if v:
            return v
        time.sleep(step)
    return None


def no_overflow(pg):
    return pg.evaluate("""() => {
        const e = document.documentElement;
        return { sw: e.scrollWidth, w: window.innerWidth, over: e.scrollWidth > window.innerWidth + 1 }; }""")


def md5_local(rel):
    with open(os.path.join(ROOT, rel), 'rb') as f:
        return hashlib.md5(f.read()).hexdigest()


def md5_live(base, rel):
    # base 에는 ?v=53&b=55 가 붙어 있으므로 쿼리를 떼고 경로만 쓴다
    u = urllib.parse.urlsplit(base)
    root = u.scheme + '://' + u.netloc + u.path.rstrip('/') + '/'
    req = urllib.request.Request(root + rel, headers={'Cache-Control': 'no-cache'})
    with urllib.request.urlopen(req, timeout=25) as r:
        return hashlib.md5(r.read()).hexdigest()


# ───────────────────────── ① 클럽하우스 제거 · 3탭  ─────────────────────────
def run_club(pg):
    fresh(pg)
    pg.evaluate('() => DS.game.setTab("club")')
    time.sleep(0.5)
    info = pg.evaluate("""() => {
      const b = document.getElementById('screen-club');
      const tabs = Array.from(b.querySelectorAll('.club-sub button'));
      return {
        tabNames: tabs.map(x => x.textContent.trim()),
        tabCount: tabs.length,
        hasHouse: tabs.some(x => x.textContent.indexOf('클럽하우스') >= 0),
        research: b.querySelectorAll('.rs-row').length,
        deals: b.querySelectorAll('.deal-card').length,
        basicSponsor: b.textContent.indexOf('기본 스폰서') >= 0,
        mentor: b.textContent.indexOf('1:1 멘토링') >= 0,
        facBtn: Array.from(b.querySelectorAll('button')).filter(x => /^(건설|강화|증축)/.test(x.textContent.trim())).length,
        facCard: b.textContent.indexOf('클럽하우스 시설') >= 0,
        lv10: b.textContent.indexOf('Lv.1~10') >= 0
      };
    }""")
    ok('club · 서브탭 3개(구단·유소년·기록·성장)', info['tabCount'] == 3, info['tabNames'])
    ok('club · 클럽하우스 탭 제거', not info['hasHouse'], info['tabNames'])
    ok('club · 구단 탭에 전술 연구소(26행)', info['research'] >= 20, info['research'])
    ok('club · 구단 탭에 스폰서 계약 3종 + 기본 스폰서', info['deals'] == 3 and info['basicSponsor'], info)
    ok('club · 시설 건설/강화 버튼 0', info['facBtn'] == 0, info['facBtn'])
    ok('club · 클럽하우스 시설 카드/Lv.1~10 안내 제거', (not info['facCard']) and (not info['lv10']), info)
    shot(pg, f'{TAG}-club-team')

    pg.evaluate('() => DS.game.viewClub("youth")')
    time.sleep(0.45)
    y = pg.evaluate("""() => {
      const b = document.getElementById('screen-club');
      return { mentor: b.textContent.indexOf('1:1 멘토링') >= 0,
               academy: b.textContent.indexOf('유소년 아카데미') >= 0,
               mats: Array.from(b.querySelectorAll('.yth-mat')).map(x => x.textContent) };
    }""")
    ok('club · 유소년 탭에 1:1 멘토링 이동', y['mentor'], y)
    ok('club · 유소년 카드에 완숙 목표 표시', len(y['mats']) >= 1, y['mats'])
    shot(pg, f'{TAG}-club-youth')

    pg.evaluate('() => DS.game.viewClub("record")')
    time.sleep(0.45)
    r = pg.evaluate("""() => {
      const b = document.getElementById('screen-club');
      return { rep: b.textContent.indexOf('구단 명성') >= 0,
               facilityChip: b.textContent.indexOf('시설 Lv.') >= 0,
               mentor: b.textContent.indexOf('1:1 멘토링') >= 0 };
    }""")
    ok('club · 기록·성장에 명성 카드, 시설 해금 문구 없음', r['rep'] and not r['facilityChip'], r)
    ok('club · 유소년 탭이 아닌 곳에 멘토링 없음', not r['mentor'], r)
    shot(pg, f'{TAG}-club-record')

    # 옛 세이브: house 서브탭 상태로 저장돼 있어도 구단으로 복귀
    old = pg.evaluate("""() => {
      const S = DS.game.state();
      S.v42.sub = 'house';
      S.facilities = { training: 9, medical: 9, shop: 9, fanclub: 9, cafe: 9, academy: 9 };
      DS.game.save();
      return true;
    }""")
    goto(pg)
    pg.evaluate('() => DS.game.setTab("club")')
    time.sleep(0.5)
    fb = pg.evaluate("""() => {
      const b = document.getElementById('screen-club');
      const on = b.querySelector('.club-sub button.on');
      return { sub: DS.game.state().v42.sub, on: on ? on.textContent.trim() : null,
               err: (window.__DS_ERRS || []).length };
    }""")
    ok('club · 옛 세이브 house 상태 → 구단 탭 fallback', fb['sub'] == 'team' and '구단' in (fb['on'] or ''), fb)
    ok('club · 옛 세이브(시설 Lv.9) 로드 에러 0', fb['err'] == 0, fb['err'])
    # 옛 시설 레벨은 읽지 않고 고정 기본값
    base = pg.evaluate('() => DS.game.facilityInfo ? DS.game.facilityInfo().map(f => f.key + ":" + f.lv) : []')
    ok('club · 시설 레벨은 고정 기본값(옛 세이브 Lv.9 무시)', 'training:4' in base and 'medical:2' in base, base)


# ───────────────────────── ② 유소년 완숙 곡선  ─────────────────────────
def run_youth(pg):
    fresh(pg)
    mat = pg.evaluate("""() => {
      const out = {};
      DS.RARITY_ORDER.forEach(k => {
        const m = DS.MATURE[k];
        out[k] = { from: m.from, to: m.to, mult: m.mult, text: DS.matureText({ rarity: k, age: 18 }) };
      });
      return out;
    }""")
    ok('youth · 동 완숙 26~27세', mat['dong']['from'] == 26 and mat['dong']['to'] == 27, mat['dong'])
    ok('youth · 은 완숙 25~26세', mat['eun']['from'] == 25 and mat['eun']['to'] == 26, mat['eun'])
    ok('youth · 금 완숙 24~25세', mat['geum']['from'] == 24 and mat['geum']['to'] == 25, mat['geum'])
    ok('youth · 레전드 완숙 22~23세', mat['legend']['from'] == 22 and mat['legend']['to'] == 23, mat['legend'])
    ok('youth · 등급별 성장 속도 ×1.00/1.18/1.38/1.75',
       [mat[k]['mult'] for k in ('dong', 'eun', 'geum', 'legend')] == [1.0, 1.18, 1.38, 1.75],
       [mat[k]['mult'] for k in ('dong', 'eun', 'geum', 'legend')])

    # 선수 상세 모달의 완숙 표시 — 유소년 카드에서 연다
    pg.evaluate('() => { DS.game.setTab("club"); DS.game.viewClub("youth"); }')
    time.sleep(0.5)
    pg.evaluate("""() => { const b = document.querySelector('#screen-club .yth-wrap .pinfo'); if (b) { b.click(); } }""")
    time.sleep(0.5)
    md = pg.evaluate("""() => {
      const m = document.getElementById('modal');
      return { open: m && m.classList.contains('on'), text: m ? m.textContent.slice(0, 4000) : '' };
    }""")
    ok('youth · 선수 상세에 완숙 목표 행', '완숙 목표' in md['text'], md['text'][:80])
    ok('youth · 선수 상세에 완숙 단계(성장 중/완숙 구간/전성기)',
       any(k in md['text'] for k in ('성장 중', '완숙 구간', '전성기 유지', '유소년 성장기')), '')
    shot(pg, f'{TAG}-player-maturity')
    pg.keyboard.press('Escape')
    time.sleep(0.3)

    # 18세 4등급 성장 추이(실코드 DS.devTick) — 6회 평균 · 9시즌
    curve = pg.evaluate("""() => {
      const MGR = DS.managerOf('m01');
      function mk(rarity, pot, ovr, age) {
        let best = null, bd = 99;
        for (let v = 1; v <= 10; v += 0.02) {
          const p = DS.makePlayer({ pos: 'CM', s: v, t: v, p: v, rarity: rarity, age: age, trait: 'diligent', lock: 'fight' });
          const r = DS.ratingOf(p), d = Math.abs(r - ovr);
          if (d < bd) { bd = d; best = p; }
          if (r === ovr) { break; }
        }
        best.pot = pot; best.age = age; best.youth = true; best.originYouth = true;
        return best;
      }
      const specs = [
        { r: 'dong', pot: 73, ovr: 58 }, { r: 'eun', pot: 80, ovr: 58 },
        { r: 'geum', pot: 85, ovr: 60 }, { r: 'legend', pot: 91, ovr: 62 }
      ];
      const REPS = 6, SEASONS = 9;
      const out = [];
      for (const sp of specs) {
        const acc = [];
        for (let rep = 0; rep < REPS; rep++) {
          const p = mk(sp.r, sp.pot, sp.ovr, 18);
          const row = [];
          for (let s = 1; s <= SEASONS; s++) {
            for (let round = 1; round <= 38; round++) {
              const academy = s <= 2;
              const o = academy
                ? DS.matchExpGain(p, { rating: 6.05, goals: 0, assists: 0, base: 70, kindMult: DS.RESERVE_KIND_MULT, mgr: MGR })
                : DS.matchExpGain(p, { rating: 6.6, goals: Math.random() < 0.3 ? 1 : 0, assists: Math.random() < 0.2 ? 1 : 0, base: 70, kindMult: 1, mgr: MGR });
              DS.addExp(p, Math.round(o.exp * (academy ? 1.15 : 1)), MGR, academy ? 'reserve' : 'first');
              DS.devTick(p, { play: academy ? 0.92 : 1 });
            }
            p.age += 1;
            row.push({ age: p.age, ovr: DS.ratingOf(p), gap: Math.round((DS.potOf(p) - DS.rawRating(p)) * 10) / 10 });
          }
          acc.push(row);
        }
        const avg = [];
        for (let s = 0; s < SEASONS; s++) {
          let ovr = 0, gap = 0;
          for (let rep = 0; rep < REPS; rep++) { ovr += acc[rep][s].ovr; gap += acc[rep][s].gap; }
          avg.push({ age: 19 + s, ovr: Math.round(ovr / REPS * 10) / 10, gap: Math.round(gap / REPS * 10) / 10 });
        }
        out.push({ rarity: sp.r, pot: sp.pot, seasons: avg });
      }
      return out;
    }""")
    for row in curve:
        near = next((s for s in row['seasons'] if s['gap'] <= 2), None)
        ok(f"youth · 18세 {row['rarity']}(잠재 {row['pot']}) — 잠재-2 도달 만 {near['age'] if near else '—'}세",
           near is not None, [(s['age'], s['ovr']) for s in row['seasons']])
        if row['rarity'] == 'dong':
            ok('youth · 동은 늦게(24세 이전 완숙 아님)', bool(near) and near['age'] >= 24, near)
        if row['rarity'] == 'legend':
            ok('youth · 레전드는 23세 무렵 잠재 근처', bool(near) and near['age'] <= 24, near)

    # 완숙 후에도 32세까지 하락 없음(전성기 유지)
    hold = pg.evaluate("""() => {
      const p = DS.makePlayer({ pos: 'CM', s: 8, t: 8, p: 8, rarity: 'legend', age: 24, trait: 'diligent', lock: 'fight' });
      p.pot = 92; p.rarity = 'legend';
      const v0 = DS.ratingOf(p);
      const rows = [];
      for (let a = 24; a <= 33; a++) {
        p.age = a + 1;
        const d = DS.declinePhysical(p);
        rows.push({ age: p.age, ovr: DS.ratingOf(p), lost: d ? d.lost : null });
      }
      return { v0: v0, rows: rows, stage28: DS.ageStage(28).key, stage32: DS.ageStage(32).key };
    }""")
    ok('youth · 하락은 32세부터(22~31 전성기 유지)',
       all(r['lost'] is None for r in hold['rows'] if r['age'] <= 31) and
       any(r['lost'] for r in hold['rows'] if r['age'] >= 32), hold['rows'])


# ───────────────────────── ③ 자리 적성 페널티  ─────────────────────────
APT_JS = """() => {
  const mk = (pos, apt) => ({ pos: pos, apt: apt, rarity: 'gold' });
  const out = {};
  out.main = DS.aptPenalty({ pos: 'ST', apt: { ST: 9, CF: 7, AM: 4, CB: 1 } }, 'ST');
  out.near8 = DS.aptPenalty({ pos: 'ST', apt: { ST: 9, CF: 8, AM: 4, CB: 1 } }, 'CF');
  out.near7 = DS.aptPenalty({ pos: 'ST', apt: { ST: 9, CF: 7, AM: 4, CB: 1 } }, 'CF');
  out.bad6 = DS.aptPenalty({ pos: 'CB', apt: { CB: 9, LB: 8, CM: 6, GK: 1 } }, 'CM');
  out.bad4 = DS.aptPenalty({ pos: 'CB', apt: { CB: 9, LB: 8, CM: 4, GK: 1 } }, 'CM');
  out.far1 = DS.aptPenalty({ pos: 'CB', apt: { CB: 9, LB: 8, CM: 4, GK: 1 } }, 'GK');
  out.far3 = DS.aptPenalty({ pos: 'GK', apt: { GK: 9, CB: 3, CM: 2, ST: 1 } }, 'CB');
  out.paid = DS.aptPenalty({ pos: 'CF', apt: { CF: 9, ST: 7 }, posLog: [{ from: 'ST', to: 'CF' }] }, 'CF');
  return out;
}"""


def run_apt(pg):
    fresh(pg)
    a = pg.evaluate(APT_JS)
    ok('apt · 주 포지션 페널티 0', a['main']['tier'] == 0 and a['main']['err'] == 1 and a['main']['acc'] == 0, a['main'])
    ok('apt · 인접(적성 8) 패스 오차 ×1.28·슈팅 -4%p',
       abs(a['near8']['err'] - 1.28) < 1e-6 and abs(a['near8']['acc'] + 0.04) < 1e-6, a['near8'])
    ok('apt · 인접(적성 7) 패스 오차 ×1.40·슈팅 -7%p',
       abs(a['near7']['err'] - 1.40) < 1e-6 and abs(a['near7']['acc'] + 0.07) < 1e-6, a['near7'])
    ok('apt · 비적성(적성 6) 오차 ×1.70', abs(a['bad6']['err'] - 1.70) < 1e-6, a['bad6'])
    ok('apt · 비적성(적성 4) 오차 ×2.05 · 슈팅 -18%p',
       abs(a['bad4']['err'] - 2.05) < 1e-6 and abs(a['bad4']['acc'] + 0.18) < 1e-6, a['bad4'])
    ok('apt · 딴 자리/GK↔필드 치명적(×≥2.4, GK 실책)', a['far1']['tier'] == 4 and a['far1']['err'] >= 2.4 and a['far1']['saveMiss'] > 0.4, a['far1'])
    ok('apt · GK가 CB로 나가면 ×2.4 이상', a['far3']['tier'] == 4 and a['far3']['err'] >= 2.4, a['far3'])
    ok('apt · 5,000원 포지션 변경(주 포지션)은 페널티 0', a['paid']['tier'] == 0, a['paid'])

    # 새 적성표 분포: 주 8~9 · 인접 6~8 · 그 외 1~6
    dist = pg.evaluate("""() => {
      let same = [], near = [], mid = [], far = [];
      for (let i = 0; i < 300; i++) {
        const p = DS.makePlayer({ pos: 'CB', rarity: 'eun' });
        same.push(p.apt['CB']);
        near.push(p.apt['LB']);
        mid.push(p.apt['LWB']);
        far.push(p.apt['ST']);
      }
      const avg = a => Math.round(a.reduce((x, y) => x + y, 0) / a.length * 100) / 100;
      return { same: avg(same), near: avg(near), mid: avg(mid), far: avg(far),
               sameMin: Math.min.apply(null, same), nearMax: Math.max.apply(null, near) };
    }""")
    ok('apt · 적성표: 주 8~9 > 인접 6~8 > 같은 줄 4~6 > 먼 자리 1~3',
       dist['same'] >= 8 and 5.5 <= dist['near'] <= 8 and 4 <= dist['mid'] <= 6 and dist['far'] <= 3.5, dist)

    # 자리 밖 선발 → 스쿼드 경고 + 경기 엔진 티어
    pg.evaluate('() => DS.game.setTab("squad")')
    time.sleep(0.4)
    rot = pg.evaluate("""() => {
      const S = DS.game.state();
      const ids = S.lineup.slice();
      /* 앞 5명을 서로 다른 자리로 돌린다(자리 밖 배치) */
      const shifted = ids.slice(5).concat(ids.slice(0, 5));
      S.lineup = shifted;
      DS.game.save();
      DS.game.setTab('squad');
      return shifted.length;
    }""")
    time.sleep(0.5)
    rap = pg.evaluate("""() => {
      const c = document.querySelector('#screen-squad .sq-apt');
      const toks = Array.from(document.querySelectorAll('#screen-squad .tok.apt-bad, #screen-squad .tok.apt-near')).length;
      return { card: c ? c.textContent.slice(0, 120) : null, toks: toks };
    }""")
    ok('apt · 자리 밖 선발이면 스쿼드에 경고 카드', bool(rap['card']), rap['card'])
    ok('apt · 자리 밖 선발 토큰에 적성 배지', rap['toks'] >= 3, rap['toks'])
    shot(pg, f'{TAG}-squad-apt-warning')

    # 대조 시뮬: 정상 배치 vs 자리 밖 배치 (qaSim)
    def sim_match(rotate):
        pg.evaluate('() => { if (DS.Match && DS.Match.running) { DS.Match.stop(); } }')
        fresh(pg)
        # 기준 라인업으로 되돌린 뒤(자동 배치) 원하면 자리를 돌린다
        pg.evaluate("""(rot) => {
          DS.game.setTab('squad');
          const b = document.querySelector('#screen-squad [data-act=\"autolineup\"]');
          if (b) { b.click(); }
          const S = DS.game.state();
          if (rot) {
            /* 골키퍼는 그대로 두고 필드 10명을 5칸씩 돌린다(자리 밖 배치) */
            const ids = S.lineup.slice();
            S.lineup = [ids[0]].concat(ids.slice(6)).concat(ids.slice(1, 6));
            S.bench = S.bench;
          }
          S.condition = 100; S.morale = 80;
          DS.game.save();
        }""", rotate)
        goto(pg)
        if not kickoff(pg):
            return None
        pg.wait_for_timeout(1200)
        res = pg.evaluate('() => DS.Match.qaSim({ maxMin: 110 })')
        v53 = pg.evaluate('() => DS.Match.v53()')
        diag = pg.evaluate('() => DS.Match.diag()')
        return {'res': res, 'v53': v53, 'diag': diag}

    normal = sim_match(False)
    bad = sim_match(True)
    if normal and bad:
        ok('apt · 정상 배치 티어0 전원', sum(normal['v53']['tier']['home'][1:]) == 0, normal['v53']['tier']['home'])
        ok('apt · 자리 밖 배치 홈 티어 분포',
           sum(bad['v53']['tier']['home'][2:]) >= 5, bad['v53']['tier']['home'])
        ok('apt · 자리 밖 팀 볼 흘림/실점 증가',
           (bad['res']['away'] - bad['res']['home']) > (normal['res']['away'] - normal['res']['home']),
           'normal %d:%d · out-of-pos %d:%d' % (normal['res']['home'], normal['res']['away'], bad['res']['home'], bad['res']['away']))
        ok('apt · 자리 밖 팀 슈팅·xG 감소',
           bad['res']['xg']['home'] < normal['res']['xg']['home'] and bad['res']['shots']['home'] <= normal['res']['shots']['home'] + 1,
           'xg %.2f → %.2f · 슛 %d → %d' % (normal['res']['xg']['home'], bad['res']['xg']['home'],
                                            normal['res']['shots']['home'], bad['res']['shots']['home']))
        print('APT-SIM normal', json.dumps(normal['res'], ensure_ascii=False))
        print('APT-SIM bad   ', json.dumps(bad['res'], ensure_ascii=False))
        print('APT-V53 normal', json.dumps(normal['v53']['tier'], ensure_ascii=False), 'spill', normal['v53']['spill'])
        print('APT-V53 bad   ', json.dumps(bad['v53']['tier'], ensure_ascii=False), 'spill', bad['v53']['spill'])
    else:
        ok('apt · 대조 시뮬 실행', False)


# ───────────────────────── 회귀 · 레이아웃 · 라이브  ─────────────────────────
def run_regress(pg):
    goals, shots, zero = [], [], 0
    for i in range(3):
        pg.evaluate('() => { if (DS.Match && DS.Match.running) { DS.Match.stop(); } }')
        fresh(pg)
        pg.evaluate("""() => { DS.game.setTab('squad'); const b = document.querySelector('#screen-squad [data-act=\"autolineup\"]'); if (b) { b.click(); }
          const S = DS.game.state(); S.condition = 100; S.morale = 80; DS.game.save(); DS.game.setTab('home'); }""")
        if not kickoff(pg):
            ok('regress · 경기 시작(%d)' % (i + 1), False)
            continue
        pg.wait_for_timeout(900)
        r = pg.evaluate('() => DS.Match.qaSim({ maxMin: 110 })')
        if not r:
            continue
        goals.append(r['home'] + r['away'])
        shots.append(r['shots']['home'] + r['shots']['away'])
        if r['home'] == 0 and r['away'] == 0:
            zero += 1
        if i == 0:
            shot(pg, f'{TAG}-match-844x390')
        ok('regress · %d경기 90분 완주 · __DS_ERRS 0' % (i + 1),
           r['phase'] == 'ended' and not pg.evaluate('() => (window.__DS_ERRS || []).length'), r['phase'])
    if goals:
        avg = sum(goals) / len(goals)
        ok('regress · 평균 골 1.3~3.0 (v52 문턱 2.1~2.5과 같은 대역)', 1.3 <= avg <= 3.0,
           'avg %.2f (골 %s · 슛 %s · 0:0 %d/%d)' % (avg, goals, shots, zero, len(goals)))


def run_layout(pg):
    for w, hh, tag in ((844, 390, '844x390'), (915, 412, '915x412')):
        pg.set_viewport_size({'width': w, 'height': hh})
        fresh(pg)
        ov = no_overflow(pg)
        ok(f'layout · {tag} 가로 넘침 0', not ov['over'], ov)
        for sub in ('team', 'youth', 'record'):
            pg.evaluate('(s) => { DS.game.setTab("club"); DS.game.viewClub(s); }', sub)
            time.sleep(0.4)
            ov = no_overflow(pg)
            ok(f'layout · {tag} 클럽 {sub} 넘침 0', not ov['over'], ov)
            shot(pg, f'{TAG}-club-{sub}-{tag}')
        pg.evaluate('() => DS.game.setTab("squad")')
        time.sleep(0.4)
        ok(f'layout · {tag} 마이팀 넘침 0', not no_overflow(pg)['over'], '')


def run_live(pg):
    base = LIVE
    bad = []
    for rel in PAGES:
        try:
            a, b = md5_local(rel), md5_live(base, rel)
            if a != b:
                bad.append(rel)
        except Exception as e:
            bad.append(rel + ' (' + str(e)[:40] + ')')
    ok('live · 자산 md5 ' + str(len(PAGES)) + '/' + str(len(PAGES)), not bad, bad)
    goto(pg)
    pg.evaluate('(t) => DS.game.setTab(t)', 'club')
    time.sleep(0.8)
    info = pg.evaluate("""() => {
      const b = document.getElementById('screen-club');
      return { tabs: b.querySelectorAll('.club-sub button').length,
               research: b.querySelectorAll('.rs-row').length,
               mat: DS.MATURE ? DS.MATURE.legend.from : null,
               ver: document.querySelectorAll('script[src*="js/game.js"]').length ? 'ok' : null };
    }""")
    ok('live · 클럽 3탭 · 연구소 · 완숙표', info['tabs'] == 3 and info['research'] >= 20 and info['mat'] == 22, info)
    pg.evaluate('() => DS.game.viewClub("youth")')
    time.sleep(0.5)
    ok('live · 유소년 카드 완숙 표시', pg.evaluate("() => document.querySelectorAll('#screen-club .yth-mat').length") >= 1, '')
    shot(pg, f'{TAG}-club-youth')


def main():
    with sync_playwright() as pw:
        br = pw.chromium.launch(executable_path=CHROME, args=['--no-sandbox'])
        pg = br.new_page(viewport={'width': 844, 'height': 390})
        cons, bad = [], []
        pg.on('pageerror', lambda e: cons.append('pageerror: ' + str(e)))
        pg.on('console', lambda m: cons.append('console: ' + m.text) if m.type == 'error' else None)
        pg.on('response', lambda r: bad.append((r.status, r.url)) if r.status >= 400 else None)
        try:
            if MODE in ('all', 'club'):
                run_club(pg)
            if MODE in ('all', 'youth'):
                run_youth(pg)
            if MODE in ('all', 'apt'):
                run_apt(pg)
            if MODE in ('all', 'regress'):
                run_regress(pg)
            if MODE in ('all', 'layout'):
                run_layout(pg)
            if MODE == 'live' or (MODE == 'all' and LIVE):
                run_live(pg)
            ok('전체 · 콘솔/페이지 에러 0', len(cons) == 0, cons[:4])
            ok('전체 · 4xx/5xx 응답 0', len(bad) == 0, bad[:4])
        finally:
            print('')
            passed = sum(1 for r in RESULTS if r[0])
            print('RESULT %d/%d PASS' % (passed, len(RESULTS)))
            for good, name, detail in RESULTS:
                if not good:
                    print('  FAIL', name, detail)
            br.close()


try:
    main()
finally:
    if srv:
        srv.terminate()
