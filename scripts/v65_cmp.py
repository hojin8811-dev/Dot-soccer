#!/usr/bin/env python3
"""v65 프로브 JSON 집계 — 기준본(v64)과 v65 를 나란히 출력한다."""
import json, sys, statistics as st


def load(p):
    return json.load(open(p))


def agg(d):
    runs = [r for r in d['runs'] if r.get('v65')]
    out = {'n': len(runs)}
    if not runs:
        return out

    def add(k, v):
        out.setdefault(k, []).append(v)

    for r in runs:
        q = r['q'] or {}
        add('goals', (q.get('home', 0) + q.get('away', 0)))
        add('shots', (q.get('shots') or {}).get('home', 0) + (q.get('shots') or {}).get('away', 0))
        add('xg', (q.get('xg') or {}).get('home', 0) + (q.get('xg') or {}).get('away', 0))
        v = r['v65']
        for side in ('home', 'away'):
            t = v['touch'][side]
            add(f'{side}_touch_min', t['min'])
            add(f'{side}_touch_max', t['max'])
            add(f'{side}_touch_cv', t['cv'])
            add(f'{side}_touch_tot', t['n'])
            add(f'{side}_touch_share_top', round(t['max'] / max(1, t['n']) * 100, 1))
            add(f'{side}_touch_zero', sum(1 for p in t['players'] if p['n'] <= 1))
            p = v['pass'][side]
            add(f'{side}_lane_left', p['lane']['left'])
            add(f'{side}_lane_center', p['lane']['center'])
            add(f'{side}_lane_right', p['lane']['right'])
            add(f'{side}_dir_fwd', p['dir']['fwd'])
            add(f'{side}_dir_back', p['dir']['back'])
            add(f'{side}_pass_n', p['n'])
            add(f'{side}_sdX', p['sdX'])
            add(f'{side}_sdY', p['sdY'])
            rt = v['route'][side]
            for k in ('flank', 'through', 'arc', 'box21'):
                add(f'{side}_route_{k}', rt[k])
        s = r.get('v52') or {}
        for k in ('nnPx', 'nearPairPct', 'opPairPct', 'crowdPct', 'widthAvg', 'lineDF', 'lineMF', 'lineFW'):
            if s.get(k) is not None:
                add('sep_' + k, s[k])
        v35 = r.get('v35') or {}
        for k in ('cross', 'cutback', 'flankEntry'):
            add('v35_' + k + '_home', (v35.get(k) or {}).get('home', 0))
        v49 = r.get('v49') or {}
        add('v49_oneTwo_home', (v49.get('oneTwo') or {}).get('home', 0))
        v54 = r.get('v54') or {}
        add('v54_boxPct_home', (v54.get('boxPct') or {}).get('home', 0))
        v48 = r.get('v48') or {}
        add('v48_penetrateTry', v48.get('penetrateTry', 0))
        rep = r.get('rep') or {}
        avg = (rep.get('avg') or {}).get('home') or []
        if avg:
            add('avgpos_width', max(a['x'] for a in avg) - min(a['x'] for a in avg))
            add('avgpos_sdY', round(st.pstdev([a['y'] for a in avg]), 1) if len(avg) > 1 else 0)
        errs = r.get('errs') or []
        out.setdefault('errs', 0)
        out['errs'] += len(errs)
    return out


def show(name, a, b):
    keys = []
    for k in list(a.keys()) + list(b.keys()):
        if k not in keys and k not in ('n', 'errs'):
            keys.append(k)
    print(f'{"metric":26} {"base":>9} {"v65":>9}  {"Δ":>9}')
    print('-' * 60)
    for k in keys:
        va = a.get(k)
        vb = b.get(k)
        if not va and not vb:
            continue
        ma = round(sum(va) / len(va), 1) if va else None
        mb = round(sum(vb) / len(vb), 1) if vb else None
        d = '' if (ma is None or mb is None) else round(mb - ma, 1)
        print(f'{k:26} {str(ma):>9} {str(mb):>9}  {str(d):>9}')


if __name__ == '__main__':
    p1, p2 = sys.argv[1], sys.argv[2]
    d1, d2 = load(p1), load(p2)
    a, b = agg(d1), agg(d2)
    print('base', d1['root'], d1['form'], 'n=', a['n'], 'errs=', a.get('errs', 0))
    print('v65 ', d2['root'], d2['form'], 'n=', b['n'], 'errs=', b.get('errs', 0))
    show('', a, b)
