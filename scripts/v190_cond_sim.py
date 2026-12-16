#!/usr/bin/env python3
"""v190 ⑤ 컨디션 밸런스 시나리오 모델 — 38라운드 시즌에서 선발 평균 컨디션 추이.

실제 규칙(js/game.js)을 그대로 옮긴다:
  · 경기 후 소모: 승 10~12 · 무 13~15 · 패 15~18 (v190) − 메디컬 4 → 뛴 선수 90분 기준
  · 벤치(안 뛴 선수) +16
  · 라운드 무료 휴식 +8 (v190, v188은 +4)
  · 로테이션: 선발이 55 미만이면 같은 포지션의 더 건강한(+8) 벤치와 스왑(rotateLineup 근사)
  · S.condition = 선발 11명 평균
v188(휴식 +4 · 패배 17~20)과 v190(휴식 +8 · 패배 15~18)을 같은 결과 시퀀스로 비교한다.
"""
import random

SQUAD = [('GK', 70), ('GK', 58), ('DF', 70), ('DF', 68), ('DF', 66), ('DF', 64), ('DF', 60), ('DF', 58),
         ('MF', 70), ('MF', 68), ('MF', 66), ('MF', 64), ('MF', 60), ('MF', 58),
         ('FW', 70), ('FW', 68), ('FW', 64), ('FW', 60)]
SLOTS = ['GK', 'DF', 'DF', 'DF', 'DF', 'MF', 'MF', 'MF', 'MF', 'FW', 'FW']
MID = ['W', 'W', 'D', 'L', 'W', 'L', 'D', 'W', 'L', 'W'] * 4       # 승 40% 무 20% 패 40%
TOP = ['W', 'W', 'W', 'D', 'W', 'W', 'L', 'W', 'W', 'W'] * 4       # 승 70%
BAD = ['L', 'L', 'D', 'L', 'L', 'L', 'D', 'L', 'W', 'L'] * 4       # 패 60%


def season(cost_w, cost_d, cost_l, rest, rotate, res, rounds=38, med=4, bench=16, seed=11, rotate_at=55):
    random.seed(seed)
    P = [{'pos': p, 'ovr': o, 'cond': 100.0} for p, o in SQUAD]
    lineup = list(range(11))
    hist = []
    for r in range(rounds):
        for p in P:
            p['cond'] = min(100.0, p['cond'] + rest)
        if rotate:
            bench_ids = [i for i in range(len(P)) if i not in lineup]
            for k, s in enumerate(SLOTS):
                i = lineup[k]
                if P[i]['cond'] >= rotate_at:
                    continue
                cand = [b for b in bench_ids if b not in lineup and P[b]['pos'] == s and P[b]['cond'] >= P[i]['cond'] + 8]
                if cand:
                    lineup[k] = max(cand, key=lambda b: 70 + P[b]['cond'] * 0.8 + P[b]['ovr'] * 0.6)
        res_r = res[r % len(res)]
        cost = random.randint(*{'W': cost_w, 'D': cost_d, 'L': cost_l}[res_r])
        for i in range(len(P)):
            if i in lineup:
                P[i]['cond'] = max(8.0, round(P[i]['cond'] - (cost - med), 1))
            else:
                P[i]['cond'] = min(100.0, P[i]['cond'] + bench)
        hist.append(round(sum(P[i]['cond'] for i in lineup) / 11, 1))
    return hist


def row(tag, h):
    print('%-46s min %5.1f  max %5.1f  end %5.1f  <30라운드 %2d  =100라운드 %2d' % (
        tag, min(h), max(h), h[-1], sum(1 for a in h if a < 30), sum(1 for a in h if a >= 99.5)))


def main():
    print('── v188 (휴식 +4 · 승10~12/무13~15/패17~20) ──')
    row('휴식만(로테이션 X) · 중위권', season((10, 12), (13, 15), (17, 20), 4, False, MID))
    row('휴식+벤치 로테이션 · 중위권', season((10, 12), (13, 15), (17, 20), 4, True, MID))
    row('휴식+벤치 로테이션 · 상위권', season((10, 12), (13, 15), (17, 20), 4, True, TOP))
    print('── v190 (휴식 +8 · 승10~12/무13~15/패15~18) ──')
    row('휴식만(로테이션 X) · 상위권', season((10, 12), (13, 15), (15, 18), 8, False, TOP))
    row('휴식만(로테이션 X) · 중위권', season((10, 12), (13, 15), (15, 18), 8, False, MID))
    row('휴식+벤치 로테이션 · 중위권', season((10, 12), (13, 15), (15, 18), 8, True, MID))
    row('휴식+벤치 로테이션 · 상위권', season((10, 12), (13, 15), (15, 18), 8, True, TOP))
    row('휴식+벤치 로테이션 · 하위권', season((10, 12), (13, 15), (15, 18), 8, True, BAD))
    row('휴식 없음·로테이션 없음 · 중위권', season((10, 12), (13, 15), (15, 18), 0, False, MID))


if __name__ == '__main__':
    main()
