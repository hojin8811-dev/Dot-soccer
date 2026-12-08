#!/usr/bin/env python3
"""v117 검수 — 감독별 고유 포메이션 3개(호진님 승인).

  python3 scripts/v117_check.py            # 로컬(127.0.0.1:9077, work/v117-test/ds)
  python3 scripts/v117_check.py live       # 라이브(hojin8811-dev.github.io/Dot-soccer)

검사 항목
  [1] 데이터 — 감독 50명 × 대형 3개(중복·누락 0), 셋 중 최소 하나는 4백 기본 대형,
      감독 3축(압박·루트)과 어울리는 대형 분포, 세이브 보정 함수(mgrFormationOf)
  [2] 구세이브 로드 — 감독 3개 밖 대형이던 세이브(4-2-3-1)가 감독 주력으로 맞춰지고,
      숙련도(formExp)는 그대로 남고, 선발 11명이 유지되는지
  [3] 마이팀 포메이션 칸 — 딱 3개 카드, 클릭 전환, 스크롤 0 · 겹침 0 (844×390 · 740×360)
  [4] 잠금 — 감독 3개 밖의 대형 요청은 거부(다른 대형으로 바뀌지 않음)
  [5] 감독 교체 — 선임하면 포메이션 3개가 통째로 바뀌고 대형이 자동 조정
  [6] 창단식 감독 카드 — 3개 배지 표시 + '이 감독님과 시작' 버튼이 화면 안
  [7] 감독실 — 히어로·보유 목록·영입 후보 카드에 3개 배지
  [8] 90분 경기 완주 — 콘솔 오류 0 · HTTP 4xx 0 · __DS_ERRS 0 · 라운드 진행
  [9] 콘솔/HTTP 전역
"""
import os, sys, json

os.environ.setdefault('PLAYWRIGHT_BROWSERS_PATH', '/workspace/.cache/pw-browsers')
os.environ.setdefault('LD_LIBRARY_PATH', '/workspace/.cache/syslibs/usr/lib/x86_64-linux-gnu')
from playwright.sync_api import sync_playwright

LIVE = (len(sys.argv) > 1 and sys.argv[1] == 'live')
BASE = 'https://hojin8811-dev.github.io/Dot-soccer' if LIVE else 'http://127.0.0.1:%d' % int(os.environ.get('DS_PORT', '9077'))
CHROME = '/workspace/.cache/pw-browsers/chromium-1255/chrome-linux64/chrome'
SHOTS = '/workspace/work/v117-test/v117shots'
os.makedirs(SHOTS, exist_ok=True)
if not LIVE:
    import functools, http.server, socketserver, threading
    ROOT = os.environ.get('DS_ROOT', '/workspace/work/v117-test/ds')
    PORT = int(os.environ.get('DS_PORT', '9077'))
    socketserver.TCPServer.allow_reuse_address = True
    _srv = socketserver.TCPServer(("127.0.0.1", PORT), functools.partial(
        http.server.SimpleHTTPRequestHandler, directory=ROOT))
    threading.Thread(target=_srv.serve_forever, daemon=True).start()
TAG = 'LIVE-' if LIVE else ''
VER = 'v=117&b=132'
SAVE = open('/workspace/work/sim/baseline/B.json').read()
R = []


def ck(name, ok, detail=''):
    R.append((name, bool(ok), detail))
    print(('PASS ' if ok else 'FAIL ') + name + ((' — ' + str(detail)) if detail != '' else ''))


OVERLAP_JS = r"""
(rootSel) => {
  const root = document.querySelector(rootSel);
  if (!root) return ['no-root'];
  const clipped = (e) => {
    let p = e.parentElement;
    while (p && p !== document.body) {
      const st = getComputedStyle(p);
      if (/(hidden|auto|scroll)/.test(st.overflowY) || /(hidden|auto|scroll)/.test(st.overflowX)) {
        const pr = p.getBoundingClientRect(), r = e.getBoundingClientRect();
        if (r.bottom > pr.bottom + 1 || r.right > pr.right + 1 || r.top < pr.top - 1 || r.left < pr.left - 1) { return true; }
      }
      p = p.parentElement;
    }
    return false;
  };
  const els = [];
  root.querySelectorAll('*').forEach(e => {
    let own = '';
    for (let n = e.firstChild; n; n = n.nextSibling) if (n.nodeType === 3) own += n.nodeValue;
    own = own.replace(/\s+/g, ' ').trim();
    if (!own) return;
    const st = getComputedStyle(e);
    if (st.visibility === 'hidden' || st.display === 'none' || parseFloat(st.opacity) < 0.1) return;
    const r = e.getBoundingClientRect();
    if (r.width < 2 || r.height < 2) return;
    if (clipped(e)) return;
    els.push({ e, own, r });
  });
  const out = [];
  for (let i = 0; i < els.length; i++) {
    for (let j = i + 1; j < els.length; j++) {
      const a = els[i], b = els[j];
      if (a.e.contains(b.e) || b.e.contains(a.e)) continue;
      const ox = Math.min(a.r.right, b.r.right) - Math.max(a.r.left, b.r.left);
      const oy = Math.min(a.r.bottom, b.r.bottom) - Math.max(a.r.top, b.r.top);
      if (ox > 2 && oy > 2) {
        const cl = x => (typeof x.className === 'string' ? x.className : '');
        out.push(cl(a.e) + ' | ' + a.own.slice(0, 18) + '  ×  ' + cl(b.e) + ' | ' + b.own.slice(0, 18));
      }
    }
  }
  return out.slice(0, 12);
}
"""

SQUAD_JS = r"""
() => {
  const pane = document.querySelector('#screen-squad .sq-pane-body');
  const cards = [...document.querySelectorAll('#screen-squad .fcard')];
  const r = document.querySelector('#screen-squad .sq-right');
  const vis = (el) => { const b = el.getBoundingClientRect(); return b.width > 2 && b.height > 2; };
  return {
    n: cards.length,
    txt: cards.map(c => c.innerText.replace(/\n/g, ' | ')),
    on: cards.filter(c => c.classList.contains('on')).length,
    allOnScreen: cards.every(c => {
      const b = c.getBoundingClientRect(); const p = pane.getBoundingClientRect();
      return b.top >= p.top - 1 && b.bottom <= p.bottom + 1 && vis(c);
    }),
    pane: [pane.scrollHeight, pane.clientHeight],
    right: [r.scrollHeight, r.clientHeight],
    oldChips: document.querySelectorAll('#screen-squad .fwrap .fchip, #screen-squad .fvwrap .fchip').length,
    mgrHint: (() => { const h = document.querySelector('#screen-squad .sq-form .card-head .meta'); return h ? h.textContent : ''; })(),
    mgrBtn: !!document.querySelector('#screen-squad .sq-form .fc-mgr2')
  };
}
"""

DATA_JS = r"""
() => {
  const fam = k => (DS.FORMATIONS[k].variantOf || k);
  const practical = ['4-4-2', '4-2-3-1', '4-3-3', '4-1-4-1'];
  const bad = [], noPrac = [], mix = {}, fams = {};
  DS.MANAGERS.forEach(m => {
    const f = m.formations || [];
    const fs = f.map(fam);
    if (f.length !== 3) { bad.push([m.id, 'len', f.length]); return; }
    if (new Set(fs).size !== fs.length) { bad.push([m.id, 'dup', f]); }
    if (f.some(k => !DS.FORMATIONS[k])) { bad.push([m.id, 'missing', f]); }
    if (f[0] !== m.formation) { bad.push([m.id, 'primary', f[0], m.formation]); }
    if (!fs.some(x => practical.indexOf(x) >= 0)) { noPrac.push(m.id); }
    fs.forEach(x => { mix[x] = (mix[x] || 0) + 1; });
    fams[f.join('|')] = (fams[f.join('|')] || 0) + 1;
  });
  return {
    total: DS.MANAGERS.length, bad, noPrac, mix,
    trios: Object.keys(fams).length,
    sameTrio: Object.keys(fams).filter(k => fams[k] > 1).length,
    fmt: [DS.mgrFormationOf(DS.managerOf('m01'), '4-2-3-1'), DS.mgrFormationOf(DS.managerOf('m01'), '4-4-2'),
          DS.mgrFormationOf(DS.managerOf('m01'), '4-4-2W'), DS.mgrFormationOf(DS.managerOf('m01'), '4-1-4-1')]
  };
}
"""

with sync_playwright() as pw:
    b = pw.chromium.launch(executable_path=CHROME)
    ctx = b.new_context(viewport={'width': 844, 'height': 390}, locale='ko-KR')
    pg = ctx.new_page()
    errs, bad = [], []
    pg.on('pageerror', lambda e: errs.append('pageerror: ' + str(e)[:220]))
    pg.on('console', lambda m: errs.append('console: ' + m.text[:160]) if m.type == 'error' else None)
    pg.on('response', lambda r: bad.append(f'{r.status} {r.url}') if r.status >= 400 else None)

    pg.goto(BASE + '/privacy.html', wait_until='domcontentloaded')
    pg.evaluate("()=>localStorage.clear()")
    pg.evaluate("(t)=>{localStorage.setItem('dot-soccer-v3-save',t);localStorage.setItem('dot-soccer-active-slot','1');localStorage.setItem('dot-soccer-lang','ko');}", SAVE)
    pg.goto(BASE + '/index.html?notitle=1&noopening=1&' + VER, wait_until='domcontentloaded')
    pg.wait_for_timeout(5000)
    try:
        pg.evaluate("()=>{DS.game.closeModal();}")
    except Exception:
        pass
    pg.wait_for_timeout(300)

    # ── [1] 데이터 ──
    d = pg.evaluate(DATA_JS)
    ck('[1] 감독 %d명 모두 대형 3개(중복·누락·주력 불일치 0)' % d['total'], len(d['bad']) == 0, d['bad'][:4])
    ck('[1] 모든 감독의 3개 중 최소 하나는 4백 기본 대형', len(d['noPrac']) == 0, d['noPrac'][:6])
    ck('[1] 감독마다 다른 3개 조합(고유 조합 %d개 / %d명)' % (d['trios'], d['total']), d['trios'] >= 40, d['sameTrio'])
    print('     대형 분포:', json.dumps(d['mix'], ensure_ascii=False))
    ck('[1] 세이브 보정 mgrFormationOf — 밖이면 주력 · 같은 가족 변형이면 그 변형 · 그대로면 유지',
       d['fmt'][0] == '4-4-2D' and d['fmt'][1] == '4-4-2D' and d['fmt'][2] == '4-4-2D' and d['fmt'][3] == '4-1-4-1', d['fmt'])

    # ── [2] 구세이브 로드 ──
    load = pg.evaluate("""()=>{const S=DS.game.state();
      const raw=JSON.parse(localStorage.getItem('dot-soccer-v3-save'));
      const trio=DS.mgrFormations(DS.managerOf(S.manager));
      return {form:S.formation, trio:trio, ok:trio.indexOf(S.formation)>=0,
              oldForm:raw.formationFix, formExp:Object.keys((S.v42&&S.v42.formExp)||{}),
              lineup:(S.lineup||[]).filter(Boolean).length, saved:JSON.parse(localStorage.getItem('dot-soccer-v3-save')).formation};}""")
    ck('[2] 구세이브(4-2-3-1) → 감독 3개 안의 대형으로 보정', load['ok'], load)
    ck('[2] 기존 숙련도(formExp) 보존', '4-2-3-1' in load['formExp'], load['formExp'])
    ck('[2] 선발 11명 유지', load['lineup'] == 11, load['lineup'])

    # ── [3] 마이팀 포메이션 칸 ──
    for w, h in [(844, 390), (740, 360)]:
        if (w, h) == (740, 360):
            pg.set_viewport_size({'width': w, 'height': h})
        pg.evaluate("()=>{document.querySelector('.tabbar button[data-tab=\"squad\"]').click();}")
        pg.wait_for_timeout(800)
        pg.evaluate("()=>{const p=[...document.querySelectorAll('.sq-pane-b')].find(x=>x.dataset.k==='form'); if(p) p.click();}")
        pg.wait_for_timeout(400)
        s = pg.evaluate(SQUAD_JS)
        ck('[3] %dx%d — 포메이션 카드 딱 3개(옛 칩 0)' % (w, h), s['n'] == 3 and s['oldChips'] == 0, [s['n'], s['oldChips']])
        ck('[3] %dx%d — 3개 카드 모두 스크롤 없이 화면 안' % (w, h), s['allOnScreen'] and s['pane'][0] <= s['pane'][1], [s['allOnScreen'], s['pane']])
        ov = pg.evaluate(OVERLAP_JS, '#screen-squad .sq-form')
        ck('[3] %dx%d — 카드 글자 겹침 0' % (w, h), len(ov) == 0, ov[:3])
        ck('[3] %dx%d — 선택 1개 · 감독 교체 안내 노출' % (w, h),
           s['on'] == 1 and ('감독' in s['mgrHint']) and s['mgrBtn'], [s['on'], s['mgrHint'], s['mgrBtn']])
        pg.screenshot(path=os.path.join(SHOTS, 'v117-%ssquad-form-%dx%d.png' % (TAG, w, h)))

    pg.set_viewport_size({'width': 844, 'height': 390})
    pg.wait_for_timeout(300)

    # ── [3b] 카드 클릭 전환 ──
    click = pg.evaluate("""()=>{
      const S=DS.game.state(); const before=S.formation;
      const cards=[...document.querySelectorAll('#screen-squad .fcard')];
      const target=cards.find(c=>!c.classList.contains('on'));
      target.click();
      const S2=DS.game.state();
      return {before, after:S2.formation, on:[...document.querySelectorAll('#screen-squad .fcard')].filter(c=>c.classList.contains('on')).length,
              lineup:S2.lineup.filter(Boolean).length, toast:(document.getElementById('toast')||{}).textContent};}""")
    ck('[3] 카드 클릭으로 대형 전환(선발 11명 유지)', click['before'] != click['after'] and click['lineup'] == 11 and click['on'] == 1, click)
    pg.wait_for_timeout(500)

    # ── [4] 잠금 ──
    lock = pg.evaluate("""()=>{const S=DS.game.state(); const before=S.formation;
      DS.game.qa.doFormation('3-4-2-1');
      return {before, after:DS.game.state().formation, toast:(document.getElementById('toast')||{}).textContent};}""")
    ck('[4] 감독 3개 밖의 대형은 거부', lock['before'] == lock['after'], lock)

    # ── [5] 감독 교체 ──
    pg.evaluate("""()=>{const S=DS.game.state(); if(S.managers.indexOf('m03')<0){S.managers.push('m03');} S.money=200000; DS.game.save();
      document.querySelector('#screen-squad [data-act="mgrmodal"]').click();}""")
    pg.wait_for_timeout(700)
    pg.evaluate("""()=>{const r=[...document.querySelectorAll('#modal .mrow')].find(x=>x.dataset.id==='m03'); if(r) r.click();}""")
    pg.wait_for_timeout(900)
    chg = pg.evaluate("""()=>{const S=DS.game.state(); const trio=DS.mgrFormations(DS.managerOf(S.manager));
      return {mgr:S.manager, form:S.formation, trio:trio, inTrio:trio.indexOf(S.formation)>=0,
              cards:[...document.querySelectorAll('#screen-squad .fcard b')].map(b=>b.textContent),
              toast:(document.getElementById('toast')||{}).textContent};}""")
    ck('[5] 감독 교체 → 3개가 통째로 교체', chg['mgr'] == 'm03' and len(chg['cards']) == 3 and chg['inTrio'], chg)
    pg.evaluate("()=>{try{DS.game.closeModal();}catch(e){}}")
    pg.wait_for_timeout(300)

    # ── [7] 감독실 카드 3배지 ──
    pg.evaluate("""()=>{DS.game.state().money=200000; document.querySelector('#screen-squad [data-act="mgrmodal"]').click();}""")
    pg.wait_for_timeout(700)
    pg.evaluate("""()=>{const b=document.querySelector('#modal [data-act="mgrreroll"]'); if(b) b.click();}""")
    pg.wait_for_timeout(800)
    room = pg.evaluate("""()=>{
      const sh=document.querySelector('#modal .sheet'); if(!sh) return {miss:1};
      return {hero:[...sh.querySelectorAll('.mhero-trio .f3b')].map(x=>x.textContent),
              own:[...sh.querySelectorAll('.mrow .f3b')].length,
              ownSub:[...sh.querySelectorAll('.mrow-sub')].map(x=>x.textContent).slice(0,2),
              cand:[...sh.querySelectorAll('.mcard')].map(c=>[...c.querySelectorAll('.f3b')].length),
              ov:0};
    }""")
    ck('[7] 감독실 히어로 — 3개 배지', len(room['hero']) == 3, room['hero'])
    ck('[7] 보유 감독 목록 — 3개씩 표시', room['own'] == 0 and all('/' in x and x.count('/') == 2 for x in room['ownSub']), room['ownSub'])
    ck('[7] 영입 후보 카드 — 모두 3개 배지', len(room['cand']) > 0 and all(x == 3 for x in room['cand']), room['cand'])
    ovm = pg.evaluate(OVERLAP_JS, '#modal .sheet')
    ck('[7] 감독실 글자 겹침 0', len(ovm) == 0, ovm[:3])
    pg.screenshot(path=os.path.join(SHOTS, 'v117-%smgrroom.png' % TAG))
    pg.evaluate("()=>{try{DS.game.closeModal();}catch(e){}}")

    # ── [8] 90분 경기 완주 ──
    pg.evaluate("""()=>{const S=DS.game.state(); S.round=6; S.seasonOver=false; S.seasonReview=null; S.money=200000; DS.game.save(); DS.game.admin.set(true);}""")
    pg.wait_for_timeout(300)
    before = pg.evaluate("()=>{const S=DS.game.state();return {round:S.round, form:S.formation};}")
    pg.evaluate("()=>{DS.game.admin.skip();}")
    state = None
    for _ in range(40):
        pg.wait_for_timeout(500)
        state = pg.evaluate("()=>{const S=DS.game.state();return {running:!!(DS.Match&&DS.Match.running), round:S.round, res:!!S.lastResult, errs:window.__DS_ERRS|0};}")
        if not state['running'] and state['round'] > before['round']:
            break
    res = pg.evaluate("()=>{const S=DS.game.state(); const r=S.lastResult||{};return {round:S.round, gf:r.gf, ga:r.ga, form:S.formation, errs:window.__DS_ERRS|0};}")
    ck('[8] 90분 경기 완주 — 라운드 진행', res['round'] > before['round'], [before, res])
    ck('[8] 경기 중 대형이 감독 3개 안', pg.evaluate("()=>DS.mgrFormations(DS.managerOf(DS.game.state().manager)).indexOf(DS.game.state().formation)>=0"), res['form'])
    ck('[8] __DS_ERRS 0', (res['errs'] | 0) == 0, res['errs'])
    pg.wait_for_timeout(600)
    pg.screenshot(path=os.path.join(SHOTS, 'v117-%smatch-%s.png' % (TAG, res['form'].replace('/', '-'))))
    pg.evaluate("()=>{try{DS.game.closeModal();}catch(e){}}")

    ctx.close()

    # ── [6] 창단식 감독 카드(새 게임) ──
    ctx2 = b.new_context(viewport={'width': 844, 'height': 390}, locale='ko-KR')
    p2 = ctx2.new_page()
    e2 = []
    p2.on('pageerror', lambda e: e2.append('pageerror: ' + str(e)[:200]))
    p2.on('console', lambda m: e2.append('console: ' + m.text[:160]) if m.type == 'error' else None)
    p2.goto(BASE + '/privacy.html', wait_until='domcontentloaded')
    p2.evaluate("()=>{localStorage.clear();localStorage.setItem('dot-soccer-lang','ko');localStorage.setItem('dot-soccer-active-slot','1');}")
    p2.goto(BASE + '/index.html?notitle=1&noopening=1&' + VER, wait_until='domcontentloaded')
    p2.wait_for_timeout(4500)
    p2.evaluate("()=>{try{DS.game.secretary.found.open();}catch(e){}}")
    p2.wait_for_timeout(500)
    p2.evaluate("()=>{try{DS.game.secretary.found.done();}catch(e){}}")
    p2.wait_for_timeout(900)
    fd = p2.evaluate("""()=>{
      const grid=document.querySelector('.fdm-grid'); if(!grid) return {miss:1};
      const cards=[...grid.children];
      const go=document.querySelector('.fdm-go');
      return {n:cards.length, badges:cards.map(c=>[...c.querySelectorAll('.f3b')].map(x=>x.textContent)),
              goBottom: go?Math.round(go.getBoundingClientRect().bottom):null, vh:innerHeight,
              scroll:[document.querySelector('#m-sec .fdw-wrap').scrollHeight, document.querySelector('#m-sec .fdw-wrap').clientHeight]};
    }""")
    ck('[6] 창단식 감독 3명 카드 — 각각 3개 배지', fd.get('n') == 3 and all(len(x) == 3 for x in fd.get('badges', [])), fd.get('badges'))
    ck('[6] 창단식 "이 감독님과 시작" 버튼이 화면 안', fd.get('goBottom') is not None and fd.get('goBottom') <= fd.get('vh', 0), [fd.get('goBottom'), fd.get('vh')])
    p2.screenshot(path=os.path.join(SHOTS, 'v117-%sfounding-mgr.png' % TAG))
    ck('[6] 창단식 콘솔 오류 0', len([x for x in e2 if 'Failed to load resource' not in x]) == 0,
       [x for x in e2 if 'Failed to load resource' not in x][:2])
    ctx2.close()

    # ── [9] 콘솔/HTTP ──
    hard = [e for e in errs if 'Failed to load resource' not in e]
    ck('[9] 콘솔 pageerror/오류 0', len(hard) == 0, hard[-3:])
    badf = [x for x in bad if '/icons/' not in x and 'mangomarket' not in x and 'badge.svg' not in x and 'gtm' not in x]
    ck('[9] HTTP 4xx/5xx 0(외부 배지·아이콘 제외)', len(badf) == 0, badf[-4:])
    b.close()

ok = sum(1 for x in R if x[1])
print('\n== v117 요약 %d/%d PASS ==' % (ok, len(R)))
print('shots', SHOTS)
sys.exit(0 if ok == len(R) else 1)
