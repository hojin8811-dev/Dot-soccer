#!/usr/bin/env python3
"""v146 대조표 병합 — 여러 배치 JSON(rows)을 합쳐 성향별 평균을 낸다.

  python3 scripts/v146_merge.py /workspace/downloads/v146/pA.json /workspace/downloads/v146/pB.json ...
"""
import sys, json, importlib.util, os

HERE = os.path.dirname(os.path.abspath(__file__))
spec = importlib.util.spec_from_file_location('bal2', os.path.join(HERE, 'v146_bal2.py'))
bal2 = importlib.util.module_from_spec(spec)
spec.loader.exec_module(bal2)


def main():
    files = sys.argv[1:]
    allrows = {}
    for f in files:
        d = json.load(open(f, encoding='utf-8'))
        rows = d.get('rows') or {}
        for nm, rs in rows.items():
            allrows.setdefault(nm, []).extend(rs)
    names = [n for n in ('control', 'attack', 'defend', 'poss', 'wing') if n in allrows]
    table = [bal2.summ(n, allrows[n]) for n in names]
    print('%-9s %3s %6s %6s %6s %6s %6s %6s %6s %6s %6s %6s %6s' % (
        '성향', 'N', '득점', '실점', '점유', 'xG', 'xGA', '슛', '슛A', 'v49오버', '크로스', '컷백', '측면'))
    for s in table:
        if not s:
            continue
        print('%-9s %3d %6s %6s %6s %6s %6s %6s %6s %6s %6s %6s %6s' % (
            s['arch'], s['n'], s['gf'], s['ga'], s['poss'], s['xg'], s['xga'], s['shots'],
            s['shotsA'], s['overlap'], s['cross'], s['cutback'], s['flank']))
    for s in table:
        if s:
            print('  %-8s W%d D%d L%d  경기당 합계 %.2f골' % (s['arch'], s['w'], s['d'], s['l'], s['tg']))
    out = os.environ.get('OUT', '/workspace/downloads/v146/merged.json')
    with open(out, 'w', encoding='utf-8') as f:
        json.dump({'summary': table}, f, ensure_ascii=False, indent=1)
    print('saved', out)


main()
