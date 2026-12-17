#!/usr/bin/env python3
"""v201 2부 캘리브레이션 3 — '상위는 올리고 하위는 조금 내려' 격차를 벌리는 안."""
import random

D2 = {'hangang': 65, 'cheongchun': 65, 'byeolbit': 66, 'baekho': 65, 'seorak': 66, 'haeundae': 64,
      'mudeung': 65, 'daegu': 66, 'taebaek': 66, 'gimpo': 63, 'paju': 61, 'wonju': 64, 'gunsan': 60,
      'mokpo': 58, 'jecheon': 62, 'sokcho': 66, 'boryeong': 59, 'tongyeong': 65, 'sancheon': 57}
AI_EFF = 8
ORDER = sorted(D2, key=lambda x: -D2[x])


def season(strengths, our, trials=400, seed=7):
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
        res.append({'me': pts['me'], 'rank': order.index('me') + 1, 'ai1': aip[0], 'ai2': aip[1], 'ai3': aip[2]})
    return res


def summ(rows, label):
    a = lambda k: sum(r[k] for r in rows) / len(rows)
    win = 100.0 * sum(1 for r in rows if r['rank'] == 1) / len(rows)
    print('%-30s 우리 %5.1f점 · AI1 %5.1f · AI2 %5.1f · AI3 %5.1f · 우리우승 %4.1f%%'
          % (label, a('me'), a('ai1'), a('ai2'), a('ai3'), win))


def spread(top, second, mid, low):
    st = {}
    for i, k in enumerate(ORDER):
        if i < 2: st[k] = top
        elif i < 7: st[k] = second
        elif i < 13: st[k] = mid
        else: st[k] = low
    return st


if __name__ == '__main__':
    base = {k: max(62.5, min(71, D2[k] + 5)) for k in D2}
    for our in (79, 83, 87):
        summ(season(base, our), 'v200 현행 우리%d' % our)
    cands = {
        'a 76/73/68/62': spread(76, 73, 68, 62),
        'b 78/74/68/61': spread(78, 74, 68, 61),
        'c 80/75/68/60': spread(80, 75, 68, 60),
    }
    for name, st in cands.items():
        lo = min(st.values()) + AI_EFF; hi = max(st.values()) + AI_EFF
        for our in (79, 83, 87):
            summ(season(st, our), '%s(%d~%d) 우리%d' % (name, lo, hi, our))
