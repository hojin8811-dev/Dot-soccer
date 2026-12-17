#!/usr/bin/env python3
"""v201 2부 AI 상향 캘리브레이션 2 — 상위권만 올리는 방식."""
import random

D2 = {'hangang': 65, 'cheongchun': 65, 'byeolbit': 66, 'baekho': 65, 'seorak': 66, 'haeundae': 64,
      'mudeung': 65, 'daegu': 66, 'taebaek': 66, 'gimpo': 63, 'paju': 61, 'wonju': 64, 'gunsan': 60,
      'mokpo': 58, 'jecheon': 62, 'sokcho': 66, 'boryeong': 59, 'tongyeong': 65, 'sancheon': 57}
AI_EFF = 8


def season(strengths, our, trials=300, seed=7):
    ids = ['me'] + list(strengths.keys())
    n = len(ids)
    rnd = random.Random(seed)
    arr = ids[:]
    sched = []
    for r in range(n - 1):
        sched.append([(arr[i], arr[n - 1 - i]) for i in range(n // 2)])
        arr = [arr[0]] + [arr[-1]] + arr[1:-1]
    rounds = sched + [[(b, a) for (a, b) in r] for r in sched]
    pw = dict(strengths); pw['me'] = our
    res = []
    for _ in range(trials):
        pts = {k: 0 for k in ids}; gf = {k: 0 for k in ids}; ga = {k: 0 for k in ids}
        for rd in rounds:
            for (a, b) in rd:
                ea = min(4.2, max(0.25, 1.35 * (pw[a] / max(35, pw[b])) ** 1.9))
                eb = min(4.2, max(0.25, 1.35 * (pw[b] / max(35, pw[a])) ** 1.9))
                g1 = sum(1 for _ in range(7) if rnd.random() < ea / 7)
                g2 = sum(1 for _ in range(7) if rnd.random() < eb / 7)
                gf[a] += g1; ga[a] += g2; gf[b] += g2; ga[b] += g1
                if g1 > g2: pts[a] += 3
                elif g2 > g1: pts[b] += 3
                else: pts[a] += 1; pts[b] += 1
        order = sorted(ids, key=lambda k: (-pts[k], -(gf[k] - ga[k]), -gf[k]))
        aip = sorted((pts[k] for k in strengths), reverse=True)
        res.append({'me': pts['me'], 'meRank': order.index('me') + 1, 'ai1': aip[0], 'ai2': aip[1], 'ai3': aip[2]})
    return res


def summ(rows, label):
    a = lambda k: sum(r[k] for r in rows) / len(rows)
    win = 100.0 * sum(1 for r in rows if r['meRank'] == 1) / len(rows)
    top = [sum(1 for r in rows if 78 <= r['ai1'] <= 84) / len(rows) * 100,
           sum(1 for r in rows if 78 <= r['ai2'] <= 84) / len(rows) * 100]
    print('%-34s 우리 %5.1f점 · AI1 %5.1f · AI2 %5.1f · AI3 %5.1f · 우리우승 %4.1f%% · AI 78~84 안(1위 %.0f%%/2위 %.0f%%)'
          % (label, a('me'), a('ai1'), a('ai2'), a('ai3'), win, top[0], top[1]))


def cfg_st(raise_map):
    """raise_map: {rank(0부터): want} · 나머지는 v200 창(62.5~71)"""
    order = sorted(D2, key=lambda x: -D2[x])
    st = {}
    for i, k in enumerate(order):
        base = max(62.5, min(71, D2[k] + 5))
        st[k] = raise_map.get(i, base)
    return st


if __name__ == '__main__':
    base_st = cfg_st({})
    print('v200 2부 표시 %d~%d' % (min(base_st.values()) + AI_EFF, max(base_st.values()) + AI_EFF))
    for our in (79, 83, 87):
        summ(season(base_st, our), 'v200(현행) 우리%d' % our)
    cands = {
        'A 상위2=74(82)': {0: 74, 1: 74},
        'B 상위2=74·3~5=72': {0: 74, 1: 74, 2: 72, 3: 72, 4: 72},
        'C 상위2=76·3~5=73': {0: 76, 1: 76, 2: 73, 3: 73, 4: 73},
        'D 상위2=78·3~5=74': {0: 78, 1: 78, 2: 74, 3: 74, 4: 74},
        'E 상위3=75·4~6=73': {0: 75, 1: 75, 2: 75, 3: 73, 4: 73, 5: 73},
    }
    for name, mp in cands.items():
        st = cfg_st(mp)
        for our in (79, 83, 87):
            summ(season(st, our), '%s 우리%d' % (name, our))
