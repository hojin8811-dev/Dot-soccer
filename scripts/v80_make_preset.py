#!/usr/bin/env python3
"""v80 — 새 PvP 라이벌 '불꽃 아카데미' 구단 코드 생성(100% 창작 18명).
실행: python3 scripts/v80_make_preset.py
"""
import os, sys, subprocess, time, json
os.environ.setdefault('PLAYWRIGHT_BROWSERS_PATH', '/workspace/.cache/ms-playwright')
os.environ['LD_LIBRARY_PATH'] = '/workspace/.cache/syslibs/usr/lib/x86_64-linux-gnu:/workspace/tmp/libroot/usr/lib/x86_64-linux-gnu'
from playwright.sync_api import sync_playwright  # noqa: E402

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PORT = int(os.environ.get('PORT', '8893'))
srv = subprocess.Popen([sys.executable, '-m', 'http.server', str(PORT), '--bind', '127.0.0.1'],
                       cwd=REPO, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
time.sleep(1.0)

JS = r"""() => {
  const FORM = '3-4-2-1';
  const f = DS.FORMATIONS[FORM];
  const prof = { GK: { s: 4, t: 8, p: 7 }, DF: { s: 6, t: 6, p: 8 }, MF: { s: 7, t: 8, p: 6 }, FW: { s: 9, t: 8, p: 5 } };
  function best(pos, target, seed) {
    const g = DS.POS[pos] && DS.POS[pos].group ? DS.POS[pos].group : 'MF';
    const P = prof[g] || prof.MF;
    let bestP = null, bestD = 999;
    for (let ds = -2; ds <= 2; ds++) for (let dt = -2; dt <= 2; dt++) for (let dp = -2; dp <= 2; dp++) {
      const cand = { pos: pos, rarity: 'eun', s: Math.max(3, Math.min(9, P.s + ds)), t: Math.max(3, Math.min(9, P.t + dt)), p: Math.max(3, Math.min(9, P.p + dp)) };
      const r = DS.ratingOf(cand);
      const d = Math.abs(r - target) + Math.abs(ds) * 0.15 + Math.abs(dt) * 0.1 + Math.abs(dp) * 0.1;
      if (d < bestD) { bestD = d; bestP = cand; }
    }
    return bestP;
  }
  const out = [];
  const slots = f.slots.slice(0, 11);
  const benchPos = ['GK', 'CB', 'LB', 'CM', 'CM', 'RWF', 'ST'];
  let i = 0;
  for (const sl of slots) {
    const rec = best(sl.pos, 77, i);
    const p = DS.makePlayer({ pos: rec.pos, rarity: 'eun' });
    out.push({ name: p.name, pos: rec.pos, rarity: 'eun', s: rec.s, t: rec.t, p: rec.p, level: 0, pic: p.pic || 0, role: '', foot: p.foot || '', trait: p.trait || '' });
    i++;
  }
  for (let b = 0; b < 7; b++) {
    const pos = benchPos[b % benchPos.length];
    const rec = best(pos, 70, b);
    const p = DS.makePlayer({ pos: rec.pos, rarity: 'eun' });
    out.push({ name: p.name, pos: rec.pos, rarity: 'eun', s: rec.s, t: rec.t, p: rec.p, level: 0, pic: p.pic || 0, role: '', foot: p.foot || '', trait: p.trait || '' });
  }
  const snap = DS.Pvp.snapshot({
    club: { name: '불꽃 아카데미', emblem: 'flame', kit: { shirt: '#a8263a', trim: '#ffd76a' } },
    formation: FORM, style: 'gegenpress', players: out
  });
  const code = DS.Pvp.encodeSnapshot(snap);
  const back = DS.Pvp.importSquadCode(code);
  return {
    code: code,
    ok: back.ok,
    power: snap.power,
    backPower: back.ok ? back.snap.power : null,
    club: back.ok ? back.snap.club : null,
    formation: back.ok ? back.snap.formation : null,
    style: back.ok ? back.snap.style : null,
    players: snap.players.map(x => x.pos + ' ' + x.s + '/' + x.t + '/' + x.p),
    desc: back.ok ? DS.Pvp.describe(back.snap) : null
  };
}"""

try:
    with sync_playwright() as p:
        br = p.chromium.launch()
        pg = br.new_page(viewport={'width': 844, 'height': 390})
        errs = []
        pg.on('pageerror', lambda e: errs.append(str(e)[:300]))
        pg.goto('http://127.0.0.1:%d/?v=80&b=83&notitle=1' % PORT, wait_until='load')
        pg.wait_for_timeout(1500)
        pg.evaluate("""() => { localStorage.clear(); DS.game.defaultState(); DS.game.save(); DS.game.renderAll(); }""")
        r = pg.evaluate(JS)
        print(json.dumps({k: r[k] for k in ('ok', 'power', 'backPower', 'club', 'formation', 'style')}, ensure_ascii=False))
        print('PLAYERS', r['players'])
        d = r['desc'] or {}
        print('FORM/STYLE', d.get('formation'), d.get('styleName'), 'power', d.get('power'), 'count', d.get('count'))
        if errs:
            print('ERRS', errs)
        open(os.path.join(REPO, 'scripts', 'v80_preset_code.txt'), 'w', encoding='utf-8').write(r['code'])
        print('CODE_LEN', len(r['code']))
        print(r['code'])
        br.close()
finally:
    srv.terminate()
