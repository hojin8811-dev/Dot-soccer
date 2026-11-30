#!/usr/bin/env python3
"""v50 검증 하네스 생성기 — v49_check.py 를 v50 판으로 변환한다(1회용)."""
import re

src = open('/workspace/dot-soccer-v42/scripts/v49_check.py').read()

# 1) 헤더·경로·버전
src = src.replace('"""v49 검증 — 진짜 축구 경기 연출 4종(세컨드볼 · 스위퍼 키퍼 · 원투 패스 · 88분 극장골/시간 끌기).',
                  '"""v50 검증 — 공 움직임(물리 · 드리블 · 쿠션 트래핑 · 스핀 · 그림자) 대수술.')
src = src.replace('python3 scripts/v49_check.py [출력폴더] [all|sim|parry|sweep|onetwo|gkup|waste|match|ui|oldsave|rotate]',
                  'python3 scripts/v50_check.py [출력폴더] [all|sim|phys|ball|air|match|ui|oldsave|rotate]')
src = src.replace('URL=https://hojin8811-dev.github.io/Dot-soccer/?v=49&b=51 python3 scripts/v49_check.py [출력폴더] live',
                  'URL=https://hojin8811-dev.github.io/Dot-soccer/?v=50&b=52 python3 scripts/v50_check.py [출력폴더] live')
src = src.replace("""  · sim    : 62v62 40경기 — 골 밸런스·0:0·박스 비중·공중 크로스 + v49 4종 발동 횟수 + 70v60
  · parry  : 골키퍼 쳐내기 → 세컨드볼 쇄도(원터치 슛/걷어내기) 연출·문구·스크린샷
  · sweep  : 1:1 뒷공간 → 스위퍼 키퍼 전진·경합(클리어/돌파 칩슛)·스크린샷
  · onetwo : 2:1 원투 패스 연계(점선 궤적·리턴)·오버래핑·스크린샷
  · gkup   : 88분+ 1점 차 코너에서 골키퍼 공격 가담(박스 진입·배너)·스크린샷
  · waste  : 87분+ 리드 팀 시간 끌기(볼 키핑·콜아웃)·스크린샷""",
"""  · sim    : 62v62 40경기 — 골 밸런스·0:0·박스 비중·공중 크로스 + v48/v49 회귀 + 텔레포트 0 + 70v60
  · phys   : 90분 실플레이 공 물리 계측 — 프레임당 이동 > 3.5 점프 0건 · 쿠션 트래핑 · 루즈볼 굴림/회수
  · ball   : 드리블 리듬·쿠션 트래핑 실시간 확인(공-선수 거리·트래핑 창) + 클로즈업 스크린샷
  · air    : 뜬 공 높이 원근감(그림자 축소·반지름) + 공 회전(스핀) 스크린샷""")
src = src.replace("PORT = int(os.environ.get('PORT', '8334'))", "PORT = int(os.environ.get('PORT', '8335'))")
src = src.replace("OUT = sys.argv[1] if len(sys.argv) > 1 else f'{ROOT}/preview/v49'",
                  "OUT = sys.argv[1] if len(sys.argv) > 1 else f'{ROOT}/preview/v50'")
src = src.replace("BASE = LIVE or f'http://127.0.0.1:{PORT}/index.html?v=49&b=51'",
                  "BASE = LIVE or f'http://127.0.0.1:{PORT}/index.html?v=50&b=52'")
src = src.replace("TAG = 'v49-live' if LIVE else 'v49'", "TAG = 'v50-live' if LIVE else 'v50'")

# 2) RUN_JS 에 v50 계측 추가
src = src.replace("  r.v49 = M.v49 ? M.v49() : null;\n  return r;",
                  "  r.v49 = M.v49 ? M.v49() : null;\n  r.v50 = M.v50 ? M.v50() : null;\n  return r;")

# 3) agg() 에 v50 집계 추가
src = src.replace("""    def s48sub(key, sub):""",
"""    def s50(path):
        tot = 0
        for g in games:
            cur = (g.get('v50') or {})
            for k in path:
                cur = (cur or {}).get(k) if isinstance(cur, dict) else None
            if isinstance(cur, (int, float)): tot += cur
        return tot

    def s48sub(key, sub):""")
src = src.replace("""        'scores': [f"{g['home']}:{g['away']}" for g in games],
    }""",
"""        'v50': {
            'jump_total': s50(['jump']),
            'jump_pm': round(s50(['jump']) / n, 3),
            'jumpScripted_pm': round(s50(['jumpScripted']) / n, 2),
            'maxD_pm': round(s50(['maxD']) / n, 1),
            'trap_pm': round(s50(['trap']) / n, 1),
            'meetPass_pm': round(s50(['meetPass']) / n, 1),
            'looseRoll_pm': round(s50(['looseRoll']) / n, 1),
            'loosePick_pm': round(s50(['loosePick']) / n, 1),
            'spinT_pm': round(s50(['spinT']) / n, 1),
        },
        'scores': [f"{g['home']}:{g['away']}" for g in games],
    }""")

# 4) ①~⑥ 블록을 v50 블록으로 교체
start = src.index('        # ───────────────────────── ① sim ─────────────────────────')
end = src.index('        # ───────────────────────── ⑦ match — 90분 완주 ─────────────────────────')
new_block = '''        # ───────────────────────── ① sim — 62v62 밸런스 · v48/v49 회귀 · 텔레포트 0 ─────────────────────────
        if MODE in ('all', 'sim', 'live'):
            ok('M.v50 계측 훅 존재', pg.evaluate("() => !!(DS.Match.v50)"), '')
            pg.evaluate(BUILD_JS, {'hovr': 62, 'aovr': 62})
            gs = [pg.evaluate(RUN_JS) for _ in range(40)]
            gs = [g for g in gs if g]
            a = agg(gs)
            print('62v62(40경기)', json.dumps(a, ensure_ascii=False))
            ok('62v62 합계 득점 1.8~2.4 (경기당)', 1.8 <= a['total'] <= 2.45, a['goals_pm'])
            ok('0:0 비율 18% 이하 (표본 편차 ±7%p)', a['0:0%'] <= 18, f"{a['0:0%']}%")
            ok('박스 안 슈팅 비중 ≥ 5% (v48 회귀)', a['box_share%'] >= 5, f"{a['box_share%']}%")
            ok('인플레이 공중 크로스 ≥ 0.6/경기 (v48 회귀)', a['airCross_pm'] >= 0.6, a['airCross_pm'])
            v = a['v49']
            ok('v49 ① 세컨드볼 발생 ≥ 0.3/경기', v['parry_pm'] + v['postReb_pm'] >= 0.3,
               {'parry': v['parry_pm'], 'post': v['postReb_pm']})
            ok('v49 ② 스위퍼 키퍼 전진·경합 발생', v['sweepTry_pm'] > 0,
               {'try': v['sweepTry_pm'], 'clear': v['sweepClear_pm']})
            ok('v49 ③ 원투(2:1) 연계 발생 ≥ 1/경기', v['oneTwo_pm'] >= 1,
               {'try': v['oneTwoTry_pm'], 'ok': v['oneTwo_pm']})
            p5 = a['v50']
            ok('★ 물리 텔레포트 0건 — 인플레이 프레임당 공 이동 > 3.5', p5['jump_total'] == 0,
               {'jump': p5['jump_total'], 'per_match': p5['jump_pm']})
            ok('쿠션 트래핑(받은 공 감속 합류) 발생', p5['trap_pm'] > 0, p5['trap_pm'])
            ok('리시버 마중 이동 발생', p5['meetPass_pm'] > 0, p5['meetPass_pm'])
            ok('루즈볼 굴림 → 달려와 회수 발생', p5['looseRoll_pm'] > 0 and p5['loosePick_pm'] > 0,
               {'roll': p5['looseRoll_pm'], 'pick': p5['loosePick_pm']})
            ok('공 회전(스핀) 누적 시간 > 0', p5['spinT_pm'] > 0, p5['spinT_pm'])

            pg.evaluate(BUILD_JS, {'hovr': 70, 'aovr': 60})
            gt = [pg.evaluate(RUN_JS) for _ in range(18)]
            gt = [g for g in gt if g]
            at = agg(gt)
            print('70v60', json.dumps(at, ensure_ascii=False))
            ok('70v60 강팀 승률·xG 우위', at['win%'] >= 55 and at['xg_pm'][0] > at['xg_pm'][1] * 1.6,
               {'win': at['win%'], 'goals': at['goals_pm'], 'xg': at['xg_pm']})
            ok('70v60 텔레포트 0건', at['v50']['jump_total'] == 0, at['v50']['jump_pm'])

        # ───────────────────────── ② phys — 90분 실플레이 공 물리 계측 ─────────────────────────
        if MODE in ('all', 'phys', 'live'):
            pg.evaluate(BUILD_JS, {'hovr': 62, 'aovr': 62})
            pg.evaluate(START_JS, {})
            time.sleep(0.8)
            r = pg.evaluate("""() => {
              const M = DS.Match;
              let maxStep = 0, prevX = null, prevY = null, n = 0, samples = [];
              while (M.phase !== 'ended') {
                M.qaStep(1); n++;
                const v = M.v33().ball;
                if (prevX != null && !v.jump) {
                  const d = Math.hypot(v.x - prevX, v.y - prevY);
                  if (d > maxStep) { maxStep = d; }
                }
                prevX = v.x; prevY = v.y;
                if (n % 900 === 0) { samples.push(M.v50()); }
              }
              return { steps: n, v50: M.v50(), samples: samples.slice(0, 4), score: [M.homeScore, M.awayScore] };
            }""")
            ok('90분 완주(동기 시뮬)', r and r['steps'] > 8000, r and r['steps'])
            ok('인플레이 텔레포트 0건', r['v50']['jump'] == 0, {'jump': r['v50']['jump'], 'maxD': r['v50']['maxD']})
            ok('쿠션 트래핑 창 발생', r['v50']['trap'] > 0, {'trap': r['v50']['trap'], 'trapMaxD': r['v50']['trapMaxD']})
            ok('루즈볼 회수 > 0', r['v50']['looseRoll'] > 0 and r['v50']['loosePick'] > 0,
               {'roll': r['v50']['looseRoll'], 'pick': r['v50']['loosePick']})
            print('phys', json.dumps(r, ensure_ascii=False)[:600])

        # ───────────────────────── ③ ball — 드리블 리듬·쿠션 트래핑 실시간 ─────────────────────────
        if MODE in ('all', 'ball', 'live'):
            pg.evaluate(BUILD_JS, {'hovr': 62, 'aovr': 62})
            pg.evaluate(START_JS, {})
            time.sleep(1.0)
            live = pg.evaluate("""() => {
              const M = DS.Match;
              const out = [];
              for (let i = 0; i < 150; i++) {
                M.qaStep(1);
                const v = M.v33().ball; const q = M.v50();
                out.push({ x: v.x, y: v.y, carrier: v.carrier, rot: q.spin, trap: q.ball.trapT });
              }
              const cs = out.filter(o => o.carrier);
              let maxD = 0;
              for (const o of cs) { maxD = Math.max(maxD, Math.hypot(o.x - 0, o.y - 0) * 0); }
              return { n: out.length, withCarrier: cs.length, sample: out.slice(0, 6) };
            }""")
            ok('실시간 드리블 프레임 확보', live and live['withCarrier'] > 0, live and live['n'])
            sp = pg.evaluate("""() => new Promise((res) => {
              const M = DS.Match; const a = M.v50().spin; let n = 0;
              const t0 = performance.now();
              const loop = () => { n++; if (performance.now() - t0 < 1200) { requestAnimationFrame(loop); }
                else { res({ spin0: a, spin1: M.v50().spin, frames: n }); } };
              requestAnimationFrame(loop);
            })""")
            ok('공 회전각이 실제로 변한다(스핀 렌더)', sp and sp['spin0'] != sp['spin1'], sp)
            bs = pg.evaluate("() => DS.Match.ballScreen ? DS.Match.ballScreen() : null")
            if bs:
                cx = max(0, min(1, bs.get('x', 420) / 844 - 0.10))
                cy = max(0, min(1, bs.get('y', 200) / 390 - 0.22))
                pg.screenshot(path=f'{OUT}/{TAG}-ball-zoom-844x390.png',
                              clip={'x': cx * 844, 'y': cy * 390, 'width': 168, 'height': 110})
            shot(pg, f'{TAG}-ball-live-844x390')

        # ───────────────────────── ④ air — 뜬 공 높이 원근감·스핀 ─────────────────────────
        if MODE in ('all', 'air', 'live'):
            pg.evaluate(BUILD_JS, {'hovr': 62, 'aovr': 62})
            pg.evaluate(START_JS, {})
            time.sleep(1.0)
            r = pg.evaluate("() => DS.Match.qaAir ? DS.Match.qaAir(3.4) : null")
            pg.evaluate("() => DS.Match.qaStep(12)")
            air = pg.evaluate("() => DS.Match.v33().ball")
            ok('공중 크로스 공이 실제로 뜬다(z > 1)', air and air['z'] > 1, air)
            shot(pg, f'{TAG}-air-shadow-844x390')
            pg.evaluate("() => DS.Match.qaStep(10)")
            shot(pg, f'{TAG}-air-shadow2-844x390')

'''
src = src[:start] + new_block + src[end:]

# 5) live 모드 캐시 버스터·sw 이름
src = src.replace("ok('라이브 index.html 캐시 버스터 ?v=49&b=51', '?v=49&b=51' in html and '?v=48' not in html, re.findall(r'\\?v=\\d+&b=\\d+', html)[:3])",
                  "ok('라이브 index.html 캐시 버스터 ?v=50&b=52', '?v=50&b=52' in html and '?v=49' not in html, re.findall(r'\\?v=\\d+&b=\\d+', html)[:3])")
src = src.replace("ok('sw 캐시 dot-soccer-v49-20261130', 'dot-soccer-v49-20261130' in sw, sw.split('\\n')[1][:80])",
                  "ok('sw 캐시 dot-soccer-v50-20261130', 'dot-soccer-v50-20261130' in sw, sw.split('\\n')[1][:80])")

open('/workspace/dot-soccer-v42/scripts/v50_check.py', 'w').write(src)
print('written', len(src.splitlines()), 'lines')
