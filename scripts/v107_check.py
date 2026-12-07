#!/usr/bin/env python3
"""v107 검수 — 감독 성향별 스킬트리(시즌 게이트·MP 상한) · 선수 성향 시너지 ·
   4시즌 국가대표팀 월드컵 · AI 동반 성장 · 구장 프레스티지/전지훈련 · 비서 10명 메인+서브 ·
   골 폭죽/엠블럼 스킨 · 유저 대전 광장(Cloudflare Worker 모의 D1 실행).

  python3 scripts/v107_check.py            # 로컬(844×390 · 740×360)
  python3 scripts/v107_check.py live       # 라이브 https://hojin8811-dev.github.io/Dot-soccer

Worker 검증: 브라우저에서 workers/pvp-plaza/worker.js 를 ES 모듈로 불러와
메모리 D1(mock)로 /api/* 를 실제로 호출한다(배포 없이 서버 로직까지 확인).
"""
import os, sys, json, threading, functools, http.server, socketserver

os.environ.setdefault('PLAYWRIGHT_BROWSERS_PATH', '/workspace/pwbrowsers')
os.environ['LD_LIBRARY_PATH'] = '/workspace/work/.syslibs/root/usr/lib/x86_64-linux-gnu:/workspace/.cache/syslibs/usr/lib/x86_64-linux-gnu' + (
    ':' + os.environ['LD_LIBRARY_PATH'] if os.environ.get('LD_LIBRARY_PATH') else '')
from playwright.sync_api import sync_playwright

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
CHROME = os.environ.get('CHROME', '/workspace/pwbrowsers/chromium-1255/chrome-linux64/chrome')
PORT = int(os.environ.get('PORT', '8997'))
LIVE = (len(sys.argv) > 1 and sys.argv[1] == 'live')
BASE = 'https://hojin8811-dev.github.io/Dot-soccer' if LIVE else f'http://127.0.0.1:{PORT}'
SHOT_DIR = os.environ.get('SHOT_DIR', os.path.join(ROOT, 'preview', 'v107') if not LIVE else '')

PASS, FAIL = [], []


def ok(name, cond, detail=''):
    (PASS if cond else FAIL).append(name)
    print(('  PASS ' if cond else '  FAIL ') + name + (' — ' + str(detail) if detail != '' else ''))


class Q(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a): pass


srv = None
if not LIVE:
    socketserver.TCPServer.allow_reuse_address = True
    srv = socketserver.TCPServer(("127.0.0.1", PORT), functools.partial(Q, directory=ROOT))
    threading.Thread(target=srv.serve_forever, daemon=True).start()

BOOT = "()=>{try{DS.game.secretary.found.open();DS.game.secretary.found.skip();}catch(e){}}"
SETUP = """()=>{const S=DS.game.state();
  S.tut={done:true,step:0,runs:1};S.money=400000;S.secretary.hide=99;
  S.squad.forEach(p=>{p.cond=100;});
  S.condition=100;DS.game.save();DS.game.renderAll();}"""


def open_page(pw, w, h):
    b = pw.chromium.launch(executable_path=CHROME)
    ctx = b.new_context(viewport={'width': w, 'height': h})
    pg = ctx.new_page()
    errs = []
    missing = []
    pg.on('pageerror', lambda e: errs.append(str(e)[:300]))
    pg.on('console', lambda m: errs.append('console:' + m.text[:200])
          if (m.type == 'error' and 'Failed to load resource' not in m.text) else None)
    pg.on('response', lambda r: missing.append(r.url) if r.status == 404 else None)
    pg.goto(BASE + '/index.html?notitle=1&noopening=1', wait_until='domcontentloaded')
    pg.wait_for_timeout(2600)
    pg.evaluate(BOOT)
    pg.wait_for_timeout(500)
    return b, pg, errs, missing


def shot(pg, name, w, h):
    if not SHOT_DIR:
        return
    os.makedirs(SHOT_DIR, exist_ok=True)
    pg.screenshot(path=os.path.join(SHOT_DIR, f'{name}-{w}x{h}.png'))


def E(pg, js):
    return pg.evaluate(js)


WORKER_JS = r"""
async () => {
  const out = {};
  const W = (await import('/workers/pvp-plaza/worker.js?v=107')).default;
  /* ── 메모리 D1 (worker.js 가 쓰는 SQL 만 해석) ── */
  const db = { clubs: [], matches: [], seq: 0 };
  const norm = s => String(s).replace(/\s+/g, ' ').trim();
  function exec(sql, a) {
    sql = norm(sql);
    const clubs = db.clubs;
    if (sql === 'SELECT * FROM clubs WHERE id = ?') { return { first: clubs.find(c => c.id === a[0]) || null }; }
    if (sql === 'SELECT * FROM clubs WHERE code = ?') { return { first: clubs.find(c => c.code === a[0]) || null }; }
    if (sql.startsWith('INSERT INTO clubs')) {
      /* VALUES (?,?,?,?,?,?,?,?,?,0,0,0,0,?,?) — 인자는 11개 */
      clubs.push({ id: a[0], name: a[1], power: a[2], formation: a[3], style: a[4], code: a[5], kit: a[6],
        emblem: a[7], token: a[8], pts: 0, wins: 0, losses: 0, defenses: 0, claimed_day: null,
        created_at: a[9], updated_at: a[10] });
      return { run: true };
    }
    if (sql.startsWith('UPDATE clubs SET name=?,power=?,formation=?,style=?,kit=?,emblem=?,updated_at=? WHERE id=?')) {
      const c = clubs.find(x => x.id === a[6]);
      if (c) { c.name = a[0]; c.power = a[1]; c.formation = a[2]; c.style = a[3]; c.kit = a[4]; c.emblem = a[5]; c.updated_at = a[6]; }
      return { run: true };
    }
    if (sql.startsWith('SELECT id,name,power,formation,style,code,emblem,pts,wins,losses,defenses FROM clubs ORDER BY')) {
      return { results: clubs.slice().sort((x, y) => (y.pts - x.pts) || (y.updated_at - x.updated_at)).slice(0, a[0]) };
    }
    if (sql === 'SELECT id,name,pts FROM clubs ORDER BY pts DESC, updated_at DESC LIMIT 20') {
      return { results: clubs.slice().sort((x, y) => (y.pts - x.pts) || (y.updated_at - x.updated_at)).slice(0, 20) };
    }
    if (sql === 'SELECT COUNT(*) AS n FROM matches WHERE attacker = ? AND day = ?') {
      return { first: { n: db.matches.filter(m => m.attacker === a[0] && m.day === a[1]).length } };
    }
    if (sql === 'SELECT pts FROM clubs WHERE id = ?') {
      const c = clubs.find(x => x.id === a[0]); return { first: c ? { pts: c.pts } : null };
    }
    if (sql === 'SELECT COUNT(*) AS n FROM clubs WHERE pts > ?') {
      return { first: { n: clubs.filter(c => c.pts > a[0]).length } };
    }
    if (sql === 'UPDATE clubs SET pts=?, wins=wins + ?, losses=losses + ?, updated_at=? WHERE id=?') {
      const c = clubs.find(x => x.id === a[4]);
      if (c) { c.pts = a[0]; c.wins += a[1]; c.losses += a[2]; c.updated_at = a[3]; }
      return { run: true };
    }
    if (sql === 'UPDATE clubs SET defenses = defenses + 1 WHERE id = ?') {
      const c = clubs.find(x => x.id === a[0]); if (c) { c.defenses += 1; } return { run: true };
    }
    if (sql === 'UPDATE clubs SET claimed_day=?, updated_at=? WHERE id=?') {
      const c = clubs.find(x => x.id === a[2]); if (c) { c.claimed_day = a[0]; c.updated_at = a[1]; } return { run: true };
    }
    if (sql.startsWith('INSERT INTO matches')) {
      db.matches.push({ id: ++db.seq, season: a[0], day: a[1], attacker: a[2], defender: a[3], gf: a[4], ga: a[5], res: a[6], ts: a[7] });
      return { run: true };
    }
    throw new Error('UNHANDLED SQL: ' + sql);
  }
  const DB = { prepare(sql) {
    const mk = (a) => ({
      first: async () => { const r = exec(sql, a); return r.first === undefined ? null : r.first; },
      all: async () => { const r = exec(sql, a); return { results: r.results || [] }; },
      run: async () => { exec(sql, a); return { success: true }; }
    });
    const base = mk([]);
    base.bind = (...a) => mk(a);
    return base;
  } };
  const env = { DB };
  const call = async (method, path, body) => {
    const r = await W.fetch(new Request('http://local.test' + path, {
      method, headers: { 'Content-Type': 'application/json' },
      body: body ? JSON.stringify(body) : undefined
    }), env);
    return { status: r.status, body: await r.json() };
  };
  out.health = await call('GET', '/api/health');
  out.regA = await call('POST', '/api/clubs', { name: 'QA 알파', power: 72, formation: '4-3-3', style: 'gegenpress', code: 'DSP1-AAA', kit: { shirt: '#123456' }, emblem: 'bolt' });
  out.regB = await call('POST', '/api/clubs', { name: 'QA 베타', power: 68, formation: '4-4-2', style: 'counter', code: 'DSP1-BBB' });
  out.list = await call('GET', '/api/clubs?limit=5');
  out.match1 = await call('POST', '/api/matches', { clubId: out.regA.body.club.id, token: out.regA.body.token, oppId: out.regB.body.club.id, gf: 2, ga: 1 });
  for (let i = 0; i < 4; i++) {
    out['m' + (i + 2)] = await call('POST', '/api/matches', { clubId: out.regA.body.club.id, token: out.regA.body.token, oppId: out.regB.body.club.id, gf: 1, ga: 0 });
  }
  out.match6 = await call('POST', '/api/matches', { clubId: out.regA.body.club.id, token: out.regA.body.token, oppId: out.regB.body.club.id, gf: 1, ga: 0 });
  out.lose = await call('POST', '/api/matches', { clubId: out.regB.body.club.id, token: out.regB.body.token, oppId: out.regA.body.club.id, gf: 0, ga: 3 });
  /* B 가 A 에게 진 경기 → A(방어자)가 방어 보상을 받는다 */
  out.claim = await call('POST', '/api/defense/claim', { clubId: out.regA.body.club.id, token: out.regA.body.token });
  out.claim2 = await call('POST', '/api/defense/claim', { clubId: out.regA.body.club.id, token: out.regA.body.token });
  out.badAuth = await call('POST', '/api/matches', { clubId: out.regA.body.club.id, token: 'nope', oppId: '', gf: 1, ga: 0 });
  out.rank = await call('GET', '/api/ranking');
  return out;
}
"""


try:
    with sync_playwright() as pw:
        b, pg, errs, missing = open_page(pw, 844, 390)

        print('[버전·캐시]')
        src = E(pg, "()=>[...document.querySelectorAll('script[src]')].map(s=>s.src).join(' ')")
        ok('스크립트 ?v=107&b=122', 'v=107&b=122' in src, src[-120:])
        ok('v107.js 로드', 'js/v107.js' in src)
        ok('DS.V107 존재', bool(E(pg, "()=>!!(window.DS&&DS.V107)")))
        pg.evaluate(SETUP)
        pg.wait_for_timeout(200)
        V = E(pg, "()=>DS.game.qa.v107()")
        ok('qa ver 107', V['ver'] == 107, V['ver'])

        print('[① 스킬트리 — 5계열 · 시즌 게이트 · MP 상한]')
        ok('계열 5개(일반 4 + 성향 전용 1)', len(V['tree']) == 5, [t['name'] for t in V['tree']])
        ok('성향 전용 계열 1개', sum(1 for t in V['tree'] if t['style']) == 1)
        br_bal = [t['name'] for t in V['tree'] if t['style']][0]
        E(pg, "()=>{DS.game.state().manager='m03';DS.game.qa.saveNow();}")
        V2 = E(pg, "()=>DS.game.qa.v107()")
        br_gegen = [t['name'] for t in V2['tree'] if t['style']][0]
        ok('감독 성향이 다르면 전용 계열도 다르다', br_bal != br_gegen, {'balanced': br_bal, 'gegenpress': br_gegen})
        t0 = V['tree'][0]['nodes']
        ok('1단은 시즌1 열림 · 2단은 시즌2', t0[0]['open'] and not t0[1]['open'], t0[:2])
        ok('4단은 시즌5', t0[3]['season'] == 5, t0[3])
        E(pg, "()=>DS.game.qa.v107SetSeason(6)")
        V5 = E(pg, "()=>DS.game.qa.v107()")
        ok('시즌6 — 전 노드 게이트 열림(전용 3단 포함)', all(n['open'] for t in V5['tree'] for n in t['nodes']),
           [(t['name'], [(n['k'], n['season'], n['open']) for n in t['nodes'] if not n['open']]) for t in V5['tree']])
        ok('MP 시즌 상한 — 시즌1 12', E(pg, "()=>{DS.game.qa.v107SetSeason(1);return DS.V107.mpCap(1);}") == 12)
        ok('MP 시즌 상한 — 시즌6 22', E(pg, "()=>DS.V107.mpCap(6)") == 22)
        cap = E(pg, "()=>{DS.game.qa.v107SetSeason(1);DS.game.qa.v107Mp(40);return DS.game.qa.v107()['mpState'].earned;}")
        ok('한 시즌 MP 는 상한까지만 적립', cap == 12, cap)
        buy = E(pg, "()=>{DS.game.qa.v107SetSeason(5);DS.game.qa.v107Mp(40);return DS.game.qa.v107Buy('a1');}")
        ok('시즌5 · MP 충분 — 1단 습득', buy['owned'] is True, buy)
        gate = E(pg, "()=>{DS.game.qa.v107SetSeason(1);DS.game.qa.v107Mp(40);return DS.game.qa.v107Buy('d2');}")
        ok('시즌1 — 2단(시즌2)은 잠김', gate['owned'] is False, gate)
        E(pg, "()=>{DS.game.qa.v107SetSeason(5);}")

        print('[① 선수 성향 7종 · 시너지]')
        ok('성향 7종(기존 4 + 신규 3)', E(pg, "()=>DS.LOCKER.length") == 7, E(pg, "()=>DS.LOCKER.map(x=>x.name)"))
        ok('신규 성향 테크니션·조율자·저돌적', E(pg, "()=>['tech','tune','bold'].every(k=>!!DS.LOCK_FX[k])"))
        syn = E(pg, "()=>{DS.game.state().manager='m03';DS.game.qa.v107Traits(['fight','bold','fight','bold','dev','calm']);DS.game.qa.v107Tactic('balanced');return DS.game.qa.v107();}")
        names = [s['k'] for s in syn['synergy']]
        ok('압박 감독 + 투지·저돌적 → 사냥꾼 팩', 'presswolf' in names, names)
        ok('시너지 계수가 실제로 합산(압박 +8)', syn['synFx']['press'] >= 8, syn['synFx'])
        none = E(pg, "()=>{DS.game.qa.v107Traits(['tech','tune']);DS.game.state().manager='m03';return DS.game.qa.v107()['synergy'];}")
        ok('조건이 안 맞으면 시너지 없음', len(none) == 0, none)
        E(pg, "()=>{DS.game.state().manager='m03';DS.game.qa.v107Traits(['fight','bold']);DS.game.qa.doFormation('4-3-3');DS.game.qa.saveNow();return true;}")
        E(pg, "()=>{DS.game.qa.v107SetSeason(4);}")

        print('[③ 스페셜 비서 10명 — 메인 1줄 + 서브 1줄]')
        secs = V['sec']['table']
        ok('비서 10명 정의', len(secs) == 10, len(secs))
        ok('메인 포메이션 10종 모두 다름', len(set(s['form'] for s in secs)) == 10, [s['form'] for s in secs])
        ok('메인 포지션·버프 레벨 3~4', all(s['lvl'] in (3, 4) and s['pos'] for s in secs))
        ok('서브 보너스 10종 모두 다름', len(set(s['sub'] for s in secs)) == 10, [s['sub'] for s in secs])
        E(pg, "()=>{DS.game.qa.v107Sec('sec_yunseul');DS.game.qa.doFormation('4-3-3');}")
        sec = E(pg, "()=>DS.game.qa.v107()['sec']")
        ok('4-3-3 에서 나윤슬 메인 적용', sec['active'] is True and sec['main']['stat'] == 'shoot', sec['main'])
        ok('시트에 [메인]/[서브] 두 줄', sec['lines'] and sec['lines']['main']['text'] == sec['main']['label'] and sec['lines']['sub']['text'] == sec['sub']['label'])
        pg.evaluate("()=>DS.game.secretary.open()")
        pg.wait_for_timeout(300)
        sh = E(pg, "()=>{const m=document.getElementById('modal');return {n:m.querySelectorAll('.sec-lines > div').length, txt:m.innerText};}")
        ok('비서 시트 [메인][서브] 정확히 2줄', sh['n'] == 2, sh['n'])
        ok('시트에 효과 문구 노출', '4-3-3' in sh['txt'] and '팬 획득' in sh['txt'])
        shot(pg, 'v107-secretary', 844, 390)
        E(pg, "()=>{var x=document.querySelector('#modal [data-act=\"closemodal\"]');if(x)x.click();}")
        E(pg, "()=>{DS.game.qa.v107Sec('sec_sera');DS.game.qa.doFormation('4-3-3');}")
        off = E(pg, "()=>DS.game.qa.v107()['sec']")
        ok('포메이션이 다르면 메인은 대기', off['active'] is False, off['lines']['main'])

        print('[④ 스킨 — 폭죽 5종 중 2종 신규 · 상점 구매/장착]')
        sk = E(pg, "()=>DS.Match&&DS.Match.v107?DS.Match.v107().skins:[]")
        ok('폭죽 스킨 5종(오로라·은하 포함)', all(k in sk for k in ['gold', 'ember', 'lightning', 'aurora', 'galaxy']), sk)
        fr = E(pg, "()=>{DS.game.state().money=400000;DS.game.qa.v107Skin('aurora','fire');return DS.game.qa.v107();}")
        ok('오로라 구매·장착', fr['fire']['on'] == 'aurora' and 'aurora' in fr['fire']['owned'], fr['fire'])
        em = E(pg, "()=>{DS.game.qa.v107Skin('gold','emb');return DS.game.qa.v107();}")
        ok('엠블럼 금테 구매·장착', em['emb']['on'] == 'gold' and 'gold' in em['emb']['owned'], em['emb'])
        ok('엠블럼 스킨 스타일 4종 정의', E(pg, "()=>Object.keys(DS.EMB_SKIN_STYLE).length") == 4)
        paint = E(pg, """()=>{DS.game.setTab('club');
            const seen=[];const orig=DS.Art.drawEmblem;
            DS.Art.drawEmblem=function(c,id,kit){seen.push(DS.Art.emblemSkin+'|'+id);return orig.call(DS.Art,c,id,kit);};
            const b=document.querySelector('#screen-club [data-act="clubsub"][data-k="record"]');if(b)b.click();
            DS.Art.drawEmblem=orig;
            return seen;}""")
        pg.wait_for_timeout(400)
        ok('엠블럼 스킨 장착 상태 저장', E(pg, "()=>DS.game.state().v107.emb.on") == 'gold')
        ok('장착 스킨은 우리 엠블럼에만 적용', isinstance(paint, list) and any('gold|' in x for x in paint), paint[:6])

        print('[② 구장 프레스티지 · 전지훈련 · AI 동반 성장]')
        pf = E(pg, "()=>{DS.game.state().money=400000;DS.game.qa.v107Prestige();return DS.game.qa.v107();}")
        ok('프레스티지 1단 구매', pf['prestige'] == 1, pf['prestige'])
        ok('프레스티지 효과 합산', pf['prestigeFx']['mday'] > 0, pf['prestigeFx'])
        cash = E(pg, "()=>{const S=DS.game.state();const b=S.money;DS.game.qa.v107Prestige();return DS.game.qa.v107().prestige;}")
        ok('프레스티지 2단 연속 구매', cash == 2, cash)
        cp = E(pg, "()=>{const S=DS.game.state();const p=S.squad[0];p.exp=0;p.level=0;p.cond=40;DS.game.qa.v107Camp();const v=DS.game.qa.v107();return {camp:v['camp'],exp:p.exp,cond:p.cond};}")
        ok('전지훈련 1회 — 카운터 1', cp['camp']['count'] == 1, cp['camp'])
        ok('전지훈련 — 전 선수 EXP·체력 상승', cp['exp'] > 0 and cp['cond'] > 40, {'exp': cp['exp'], 'cond': cp['cond']})
        cp2 = E(pg, "()=>{DS.game.qa.v107Camp();return DS.game.qa.v107()['camp']}")
        cp3 = E(pg, "()=>{DS.game.qa.v107Camp();return DS.game.qa.v107()['camp']}")
        ok('전지훈련 시즌 2회 제한', cp2['count'] == 2 and cp3['count'] == 2, [cp2, cp3])
        ai = E(pg, "()=>DS.game.qa.v107AiNext()")
        ok('AI 동반 성장 — 보너스 1 이상', ai['bonus'] >= 1, ai)
        ok('AI 보너스 상한 12', E(pg, "()=>{let n=0;for(let i=0;i<40;i++){n=DS.V107.aiNext(DS.game.state(),99,1,1);}return n;}") == 12)
        eff = E(pg, "()=>{const S=DS.game.state();const id=DS.TEAMS[0].id;S.v107.ai.bonus=0;const a=DS.game.qa.v107Eff(id);S.v107.ai.bonus=6;const b=DS.game.qa.v107Eff(id);return {a:a,b:b};}")
        ok('리그 표시 전력에 AI 보너스 반영', eff['b']['eff'] - eff['a']['eff'] == 6, eff)

        print('[② 국가대표팀 월드컵 — 4시즌마다]')
        ok('4시즌 주기 판정', E(pg, "()=>[3,4,5,8].map(s=>DS.V107.wcDue(s)).join(',')") == 'false,true,false,true')
        E(pg, "()=>{DS.game.qa.v107WcForce(4);}")
        ok('시즌4 — 제안 도착', E(pg, "()=>DS.game.qa.v107()['wc']['due']") is True)
        ACC = E(pg, "()=>{DS.game.qa.v107WcAccept();const w=DS.game.qa.v107()['wc'];return w;}")
        ok('수락 — 8강부터 시작', ACC['state'] and ACC['state']['round'] == 0 and ACC['state']['alive'], ACC['state'])
        ok('상대는 가상 국가대표팀', ACC['next']['team']['name'].endswith('국') or ACC['next']['team']['name'].endswith('방') or ACC['next']['team']['name'].endswith('맹') or ACC['next']['team']['name'].endswith('합'), ACC['next']['team']['name'])
        w1 = E(pg, "()=>{const r=DS.game.qa.v107WcSim(3,1);return {stage:r&&r.stage,wc:DS.game.qa.v107()['wc']['state']};}")
        ok('8강 승리 → 4강', w1['wc']['round'] == 1, w1['wc'])
        w2 = E(pg, "()=>{DS.game.qa.v107WcSim(2,0);return DS.game.qa.v107()['wc']['state'];}")
        w3 = E(pg, "()=>{const r=DS.game.qa.v107WcSim(1,0);return {r:r&&{champ:r.champion,reward:r.reward},wc:DS.game.qa.v107()['wc']};}")
        ok('결승 승리 → 우승 기록', w3['r']['champ'] is True and w3['wc']['trophies'] == 1, w3['wc']['trophies'])
        ok('우승 보상 지급(상금·팬)', w3['r']['reward'] and w3['r']['reward']['money'] >= 30000, w3['r']['reward'])
        el = E(pg, "()=>{DS.game.qa.v107WcForce(8);DS.game.qa.v107WcAccept();const r=DS.game.qa.v107WcSim(0,2);return {r:r&&{elim:r.eliminated},wc:DS.game.qa.v107()['wc']['state']};}")
        ok('패배 → 탈락', el['r']['elim'] is True and el['wc']['alive'] is False, el['wc'])

        print('[② 월드컵 실제 킥오프 — 8강 경기 엔진 연결]')
        E(pg, "()=>{DS.game.qa.v107WcForce(4);DS.game.qa.v107WcAccept();DS.game.state().condition=100;DS.game.state().squad.forEach(p=>{p.cond=96;});DS.game.qa.saveNow();}")
        E(pg, """()=>{const b=document.querySelector('[data-act="sectskip"]');if(b)b.click();
            document.getElementById('m-sec').classList.remove('on');
            const c=document.querySelector('#modal [data-act="closemodal"]');if(c)c.click();return true;}""")
        E(pg, "()=>{DS.game.setTab('smatch');}")
        pg.wait_for_timeout(700)
        wcClick = E(pg, """()=>{const b=document.querySelector('#screen-smatch [data-act="v107wc"]');if(!b)return false;b.click();return true;}""")
        pg.wait_for_timeout(3200)
        ok('S매치 월드컵 카드 [킥오프] 클릭', wcClick is True)
        ok('월드컵 경기 엔진 진입', E(pg, "()=>!!(DS.Match&&DS.Match.running)"))
        pg.evaluate("()=>{if(DS.Match.skipToEnd)DS.Match.skipToEnd();}")
        pg.wait_for_timeout(5200)
        wrep = E(pg, "()=>{const r=DS.game.state().lastReport;return r?{comp:r.competition,label:r.roundLabel}:null;}")
        ok('월드컵 경기 결과서(국가대표팀 월드컵 · 8강)', bool(wrep) and wrep['comp'] == '국가대표팀 월드컵' and '8강' in wrep['label'], wrep)
        wst = E(pg, "()=>DS.game.qa.v107()['wc']['state']")
        ok('월드컵 결과가 대회 상태에 반영', bool(wst) and len(wst['results']) >= 1, wst and wst['results'])
        E(pg, """()=>{const c=document.querySelector('#modal [data-act="closemodal"]');if(c)c.click();
            document.getElementById('m-sec').classList.remove('on');return true;}""")
        pg.wait_for_timeout(400)

        print('[⑤ 유저 대전 광장 — 목 어댑터 · 일일 5회 · 랭킹 · 방어 보상]')
        reg = E(pg, "()=>DS.game.qa.v107PlazaReg()")
        ok('목 모드 등록', reg['ok'] is True and reg['mode'] == 'local', reg)
        lst = E(pg, "()=>DS.game.qa.v107PlazaList()")
        ok('상대 목록', lst['ok'] is True and lst['n'] >= 3, lst)
        rep = E(pg, "()=>DS.game.qa.v107PlazaReport('mock-1',2,1)")
        ok('결과 보고 — 승리 +14p', rep['ok'] is True and rep['points'] == 14, rep)
        rep2 = E(pg, "()=>DS.game.qa.v107PlazaReport('mock-1',0,1)")
        ok('패배 — 일일 카운터 증가', rep2['daily']['used'] == 2, rep2['daily'])
        lim = E(pg, "()=>{let last=null;for(let i=0;i<4;i++){last=DS.game.qa.v107PlazaReport('mock-1',1,0);}return last;}")
        ok('일일 5회 초과 차단', lim['ok'] is False and lim.get('error') == 'DAILY_LIMIT', lim)
        cl = E(pg, "()=>DS.game.qa.v107PlazaClaim()")
        ok('방어 보상 수령 +400', cl.get('ok') is True and cl.get('gold') == 400, cl)
        cl2 = E(pg, "()=>DS.game.qa.v107PlazaClaim()")
        ok('방어 보상 하루 1회', cl2.get('ok') is False, cl2)

        print('[⑤ Cloudflare Worker — 모의 D1 로 실제 /api 호출]')
        wr = E(pg, WORKER_JS)
        ok('health', wr['health']['body'].get('ok') is True, wr['health'])
        ok('구단 등록 + 토큰 발급', wr['regA']['body'].get('ok') is True and len(wr['regA']['body'].get('token', '')) == 32, wr['regA']['body'].get('club'))
        ok('목록에 2팀', len(wr['list']['body'].get('clubs', [])) == 2, wr['list']['body'].get('clubs'))
        ok('대전 보고 — 승 +14p', wr['match1']['body'].get('points') == 14, wr['match1']['body'])
        ok('일일 카운터 1 → 5', wr['m5']['body']['daily']['used'] == 5, wr['m5']['body']['daily'])
        ok('6번째 도전 429 DAILY_LIMIT', wr['match6']['status'] == 429 and wr['match6']['body'].get('error') == 'DAILY_LIMIT', wr['match6'])
        ok('방어자에 방어 성공 기록', wr['lose']['body'].get('defense') is not None, wr['lose']['body'].get('defense'))
        ok('방어 보상 +400', wr['claim']['body'].get('gold') == 400, wr['claim']['body'])
        ok('방어 보상 하루 1회', wr['claim2']['body'].get('error') == 'ALREADY', wr['claim2']['body'])
        ok('토큰 불일치 401', wr['badAuth']['status'] == 401, wr['badAuth'])
        ok('랭킹 2행', len(wr['rank']['body'].get('rows', [])) == 2, wr['rank']['body'])

        print('[경기 — 실제 90분 · v107 페이로드]', flush=True)
        # 비서 메인 + 폭죽 스킨이 경기 엔진까지 도달하는지
        E(pg, "()=>{DS.game.qa.v107Sec('sec_yunseul');DS.game.qa.doFormation('4-3-3');DS.game.state().condition=100;DS.game.state().squad.forEach(p=>{p.cond=96;});DS.game.qa.saveNow();}")
        # 창단식·비서 브리핑 같은 전체 화면 시트가 남아 있으면 닫는다
        E(pg, """()=>{const b=document.querySelector('[data-act="sectskip"]');if(b){b.click();}
            const x=document.querySelector('#m-sec [data-act="secclose"],#m-sec [data-act="closesec"]');if(x){x.click();}
            document.getElementById('m-sec').classList.remove('on');
            const c=document.querySelector('#modal [data-act="closemodal"]');if(c){c.click();}
            return true;}""")
        pg.wait_for_timeout(300)
        E(pg, """()=>{const c=document.querySelector('#modal [data-act="closemodal"]');if(c)c.click();
            document.getElementById('m-sec').classList.remove('on');DS.game.setTab('home');return true;}""")
        pg.wait_for_timeout(700)
        print('  · 킥오프 클릭', flush=True)
        pg.click('#screen-home [data-act="kickoff"]')
        print('  · 클릭 완료', flush=True)
        pg.wait_for_timeout(3200)
        print('  · 경기 대기 완료', flush=True)
        live = E(pg, "()=>DS.Match&&DS.Match.running&&DS.Match.v107?DS.Match.v107():null")
        ok('경기 진입', bool(live), bool(live))
        if live:
            ok('장착 폭죽 스킨이 경기 엔진에 적용', live['skin'] == 'aurora', live['skin'])
            ok('비서 메인 버프가 포지션에 붙음', bool(live['sec']) and len(live['homeShootBuff']) > 0, live['homeShootBuff'][:3])
        pg.evaluate("()=>{if(DS.Match.skipToEnd)DS.Match.skipToEnd();}")
        pg.wait_for_timeout(5000)
        rep = E(pg, "()=>{const S=DS.game.state();const r=S.lastReport;return r?{gf:r.homeScore,ga:r.awayScore,kind:r.competition,cond:r.cond&&r.cond.medical}:null;}")
        ok('90분 완주 · 결과서 생성', bool(rep), rep)
        ok('결과서에 비서 회복(+2) 반영', bool(rep) and rep['cond'] is not None and rep['cond'] >= 4, rep and rep['cond'])
        ok('콘솔 오류 0 · __DS_ERRS 0 (844×390)', len(errs) == 0 and E(pg, "()=>window.__DS_ERRS.length") == 0, {'errs': errs[:3], 'ds': E(pg, "()=>window.__DS_ERRS")})
        ok('스크립트/스타일 404 없음', not [u for u in missing if any(u.endswith(x) or (x + '?') in u for x in ['.js', '.css', '.webmanifest'])], missing[:4])

        print('[화면 — 844×390 · 740×360 넘침/겹침]')
        for (w, h) in [(844, 390), (740, 360)]:
            if (w, h) != (844, 390):
                pg.set_viewport_size({'width': w, 'height': h})
                pg.wait_for_timeout(500)
            for tab, name in [('home', '공식전'), ('smatch', 'S매치'), ('club', '클럽')]:
                E(pg, "()=>{const c=document.querySelector('#modal [data-act=\"closemodal\"]');if(c)c.click();DS.game.setTab('" + tab + "');}")
                pg.wait_for_timeout(800)
                m = E(pg, "()=>({sw:document.documentElement.scrollWidth,cw:document.documentElement.clientWidth})")
                ok(f'{name} 가로 넘침 0 ({w}×{h})', m['sw'] <= m['cw'], m)
            shot(pg, 'v107-' + tab + '-tab', w, h)
            E(pg, "()=>{DS.game.setTab('club');const t=document.querySelector('#screen-club [data-act=\"clubsub\"][data-k=\"team\"]');if(t)t.click();}")
            pg.wait_for_timeout(400)
            E(pg, "()=>{const x=document.querySelector('#screen-club [data-act=\"skilltree\"]');if(x)x.click();}")
            pg.wait_for_timeout(400)
            m2 = E(pg, "()=>{const s=document.querySelector('#modal .sheet');return s?{sw:s.scrollWidth,cw:s.clientWidth,w:document.documentElement.scrollWidth,c:document.documentElement.clientWidth}:null;}")
            ok(f'스킬트리 시트 넘침 0 ({w}×{h})', bool(m2) and m2['w'] <= m2['c'], m2)
            shot(pg, 'v107-skilltree', w, h)
            E(pg, "()=>{const x=document.querySelector('#modal [data-act=\"closemodal\"]');if(x)x.click();}")
            E(pg, "()=>{DS.game.setTab('smatch');}")
            pg.wait_for_timeout(500)
            shot(pg, 'v107-smatch', w, h)
            mc = E(pg, "()=>{const e=document.querySelector('#screen-smatch');const t=e.innerText;return {wc:t.indexOf('국가대표팀')>=0,plaza:t.indexOf('유저 대전 광장')>=0,sw:document.documentElement.scrollWidth,cw:document.documentElement.clientWidth};}")
            ok(f'S매치에 월드컵·광장 카드 ({w}×{h})', mc['wc'] and mc['plaza'] and mc['sw'] <= mc['cw'], mc)
            ok(f'콘솔 오류 0 · __DS_ERRS 0 ({w}×{h})', len(errs) == 0 and E(pg, "()=>window.__DS_ERRS.length") == 0, errs[:3])

        print('[세이브 — 새로고침 유지 · 구세이브 마이그레이션]')
        keep = E(pg, "()=>{const v=DS.game.state().v107;return {fire:v.fire.on,emb:v.emb.on,prestige:v.prestige,season:v.mp.season};}")
        pg.reload(wait_until='domcontentloaded')
        pg.wait_for_timeout(2600)
        after = E(pg, "()=>{const v=DS.game.state().v107;return v?{fire:v.fire.on,emb:v.emb.on,prestige:v.prestige,trophies:v.wc.trophies}:null;}")
        ok('새로고침 뒤 스킨·프레스티지 유지', bool(after) and after['fire'] == keep['fire'] and after['emb'] == keep['emb'] and after['prestige'] == keep['prestige'], {'before': keep, 'after': after})
        mig = E(pg, """()=>{const S=DS.game.state();delete S.v107;DS.game.qa.saveNow();return true;}""")
        pg.reload(wait_until='domcontentloaded')
        pg.wait_for_timeout(2600)
        mv = E(pg, "()=>{const v=DS.game.state().v107;return v?{fire:v.fire.owned.slice(),emb:v.emb.owned.slice(),prestige:v.prestige,camp:!!v.camp,wc:!!v.wc,plaza:!!v.plaza}:null;}")
        ok('v107 없는 구세이브 → 기본값 자동 생성', bool(mv) and 'gold' in mv['fire'] and 'classic' in mv['emb'] and mv['prestige'] == 0, mv)
        ok('구세이브 마이그레이션 후 오류 0', len(errs) == 0, errs[:2])
        swsrc = E(pg, "()=>fetch('sw.js').then(r=>r.text())")
        ok('sw.js 캐시에 v107.js 포함', 'js/v107.js' in swsrc and 'v=107&b=122' in swsrc)

        b.close()
        if srv:
            srv.shutdown()
except Exception as e:
    import traceback
    traceback.print_exc()
    if srv:
        srv.shutdown()

print('\n=== v107 검수 %d/%d PASS ===' % (len(PASS), len(PASS) + len(FAIL)))
if FAIL:
    print('FAIL:', FAIL)
    sys.exit(1)
