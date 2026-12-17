#!/usr/bin/env python3
"""v201 2부 리그 AI 전력 상향 캘리브레이션 — 리그 모델(simGoals) 38R 반복.

게임의 AI-vs-AI 공식(js/game.js simGoalsPaced)을 그대로 옮겨, 2부 20팀 더블 라운드로빈
38라운드를 수천 시즌 돌려 '우리 팀 승점 / 1·2위 AI 승점' 분포를 본다.
(우리 팀도 같은 모델로 넣는다 — 실엔진 값은 v201_season.py 실측으로 따로 확인)
"""
import random, itertools

# 2부 19팀 strength (js/data.js) — v200 상태
D2 = {'hangang': 65, 'cheongchun': 65, 'byeolbit': 66, 'baekho': 65, 'seorak': 66, 'haeundae': 64,
      'mudeung': 65, 'daegu': 66, 'taebaek': 66, 'gimpo': 63, 'paju': 61, 'wonju': 64, 'gunsan': 60,
      'mokpo': 58, 'jecheon': 62, 'sokcho': 66, 'boryeong': 59, 'tongyeong': 65, 'sancheon': 57}
AI_EFF = 8
DIV2BOOST = 5
OUR_POWER = 79


def want_v200(s):
    return max(62.5, min(71, s + DIV2BOOST))


def want_v201(s, r, cfg):
    """v201 — 상위권일수록 더 올린다. cfg = (base_lo, top_hi, rank_gap)"""
    lo, hi, gap = cfg
    # strength 순위 기반: 상위 5팀을 hi 쪽으로, 나머지는 lo 쪽으로 완만히
    return max(lo, min(hi, s + DIV2BOOST + r * gap))


def season(strengths, our, trials=400, seed=7, pacer=1.0):
    """strengths: {id: want} · our: 우리 팀 모델 전력"""
    ids = ['me'] + list(strengths.keys())
    n = len(ids)
    rnd = random.Random(seed)
    # 더블 라운드로빈 38R (20팀)
    sched = []
    arr = ids[:]
    for r in range(n - 1):
        pairs = [(arr[i], arr[n - 1 - i]) for i in range(n // 2)]
        sched.append(pairs)
        arr = [arr[0]] + [arr[-1]] + arr[1:-1]
    rounds = sched + [[(b, a) for (a, b) in r] for r in sched]
    pow_of = {k: v for k, v in strengths.items()}
    pow_of['me'] = our
    out = []
    for t in range(trials):
        pts = {k: 0 for k in ids}
        gf = {k: 0 for k in ids}
        ga = {k: 0 for k in ids}
        for rd in rounds:
            for (a, b) in rd:
                ea = 1.35 * (pow_of[a] / max(35, pow_of[b])) ** 1.9 * pacer
                eb = 1.35 * (pow_of[b] / max(35, pow_of[a])) ** 1.9 * pacer
                ea = min(4.2, max(0.25, ea)); eb = min(4.2, max(0.25, eb))
                g1 = sum(1 for _ in range(7) if rnd.random() < ea / 7)
                g2 = sum(1 for _ in range(7) if rnd.random() < eb / 7)
                gf[a] += g1; ga[a] += g2; gf[b] += g2; ga[b] += g1
                if g1 > g2: pts[a] += 3
                elif g2 > g1: pts[b] += 3
                else: pts[a] += 1; pts[b] += 1
        order = sorted(ids, key=lambda k: (-pts[k], -(gf[k] - ga[k]), -gf[k]))
        out.append({'me': pts['me'], 'meRank': order.index('me') + 1,
                    'top': pts[order[0]], 'top2': pts[order[1]], 'top3': pts[order[2]] if len(order) > 2 else 0,
                    'aiTop': max(pts[k] for k in strengths)})
    return out


def summ(rows, label):
    def avg(k): return sum(r[k] for r in rows) / len(rows)
    def pct(k, f): return 100.0 * sum(1 for r in rows if f(r[k])) / len(rows)
    print('%-26s 우리 %5.1f점(%d위 평균 %.1f) · AI 1위 %5.1f · 2위 %5.1f · 3위 %5.1f · 우리1위 %4.1f%%'
          % (label, avg('me'), 0, avg('meRank'), avg('aiTop'), avg('top2'), avg('top3'), pct('me', lambda v: v == max(r['me'] for r in rows))))


if __name__ == '__main__':
    ranks = {k: i for i, k in enumerate(sorted(D2, key=lambda x: -D2[x]))}
    print('v200 2부 want(상한 71) → 표시 %d~%d' % (min(want_v200(s) for s in D2.values()) + AI_EFF,
                                              max(want_v200(s) for s in D2.values()) + AI_EFF))
    base = season({k: want_v200(s) for k, s in D2.items()}, OUR_POWER, trials=300)
    summ(base, 'v200 (상한 71)')
    for cfg in [(62.5, 71, 0), (64, 73, 0.15), (65, 74, 0.2), (66, 75, 0.25), (67, 76, 0.3), (68, 77, 0.35)]:
        st = {k: want_v201(s, ranks[k], cfg) for k, s in D2.items()}
        rows = season(st, OUR_POWER, trials=300)
        lo = min(st.values()) + AI_EFF; hi = max(st.values()) + AI_EFF
        summ(rows, 'v201 %s 표시 %d~%d' % (str(cfg), lo, hi))
