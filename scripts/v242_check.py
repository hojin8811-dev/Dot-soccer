#!/usr/bin/env python3
"""v242 — 국제대회 나라 맞춤 검증 (로컬 서버 + 헤드리스 Chromium 844x390).

① 월드컵 카드 표시 상대 == 실제 경기 상대 (5라운드 전부)
② CWC·월드컵 상대 스쿼드/감독 이름이 그 나라 이름 풀에서 나옴 (KR 팀은 한국 이름)
③ 감독이 내 감독과 겹치지 않음 (전 감독 순회)
④ CWC 출전권: 대륙 결승 진출(best=3)부터 열림 / 4강 탈락(best=2)은 닫힘
⑤ LA 선셋·라고스 라이언스 시즌 로테이션으로 둘 다 출전 가능, 대진 8팀 중복 없음
⑥ 카드/대진표 국기 표시 스크린샷, EN 태그에 한글 없음, pageerror 0

DS_OUT: 스크린샷 폴더 (기본 preview/v242)
"""
import os, re, functools, http.server, socketserver, threading, importlib.util
from playwright.sync_api import sync_playwright

HERE = os.path.dirname(os.path.abspath(__file__)); REPO = os.path.dirname(HERE)
PORT = int(os.environ.get('DS_PORT', '9797'))
OUT = os.environ.get('DS_OUT', os.path.join(REPO, 'preview', 'v242'))
BASE = 'http://127.0.0.1:%d/' % PORT
HANGUL = re.compile(r'[가-힣]')

def load(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    mod = importlib.util.module_from_spec(spec); spec.loader.exec_module(mod); return mod

V97 = load('v242_v97', os.path.join(HERE, 'v97_check.py'))

class HX(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a): pass

RESULTS = []
def ok(name, cond, detail=''):
    RESULTS.append(bool(cond))
    print(('PASS ' if cond else 'FAIL ') + name + (' — ' + str(detail) if detail != '' else ''), flush=True)

SETUP_WC = """() => {
  const S = DS.game.state(); S.season = 8;
  DS.V107.ensure(S);
  const s9 = DS.V109.ensureState(S); s9.nat.titles = 1;
  const w = DS.V109.wcNew(S, 8);
  w.selDone = true; w.squad = S.squad.slice(0, 18);
  w.opinion = {score: 62, head: '', log: []};
  return {opp: w.opp, myMgr: DS.managerOf(S.manager).name};
}"""

def boot(pg, lang='ko'):
    pg.goto(BASE + '?lang=%s&notitle=1&noopening=1' % lang, wait_until='load')
    pg.wait_for_timeout(1800)
    pg.evaluate(V97.CLEAN)
    pg.wait_for_timeout(300)

def main():
    os.makedirs(OUT, exist_ok=True)
    socketserver.TCPServer.allow_reuse_address = True
    srv = socketserver.ThreadingTCPServer(('127.0.0.1', PORT), functools.partial(HX, directory=REPO))
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    errs = []
    with sync_playwright() as pw:
        br = pw.chromium.launch(
            executable_path='/home/hatch/.cache/ms-playwright/chromium-1260/chrome-linux64/chrome',
            args=['--no-sandbox', '--disable-dev-shm-usage'])
        pg = br.new_page(viewport={'width': 844, 'height': 390})
        pg.on('pageerror', lambda e: errs.append(str(e)[:160]))
        boot(pg)
        setup = pg.evaluate(SETUP_WC)
        print('WC opp indices', setup, flush=True)

        # ① 표시 상대 == 실제 상대, 5라운드
        rows = []
        for r in range(5):
            rows.append(pg.evaluate("""(r) => {
              const S = DS.game.state(); S.v107.wc.state.round = r;
              const q = DS.game.qaV242();
              return {round: r, card: q.wcCardTeam, prep: q.wcPrepTeam,
                      cardShort: q.wcCardShort, prepShort: q.wcPrepShort,
                      tag: q.wcTag, squad: q.wcSquad, mgr: q.wcMgr, mgrFlag: q.wcMgrFlag, myMgr: q.myMgr};
            }""", r))
        for row in rows:
            print(' round%(round)d card=%(card)s prep=%(prep)s tag=%(tag)s mgr=%(mgrFlag)s %(mgr)s' % row,
                  'squad=', row['squad'][:3], flush=True)
        ok('월드컵 표시 상대=실제 상대 5/5',
           all(x['card'] and x['card'] == x['prep'] for x in rows),
           [(x['card'], x['prep']) for x in rows])
        ok('월드컵 카드 국기·나라 태그', all(x['tag'] for x in rows), [x['tag'] for x in rows])
        ok('월드컵 감독이 내 감독과 다름', all(x['mgr'] != x['myMgr'] for x in rows))

        # ② 이름 풀: 전 CWC 클럽 + 전 월드컵 팀
        pools = pg.evaluate("""() => {
          const q = DS.game.qaV242(); const out = [];
          const teams = DS.CWC_CLUBS.concat(DS.V107.WC.teams).concat(DS.CONT_CLUBS);
          teams.forEach(t => {
            const pool = (DS.Country.MAP[t.country] || {});
            out.push({id: t.id, country: t.country, tag: q.cwcClubs.concat(q.wcTeams)
                        .filter(x => x.id === t.id).map(x => x.tag)[0] || '',
                      names: q.awayNames(t, t.formation), mgr: q.oppMgrOf(t),
                      surPool: pool.surnames || null});
          });
          return out;
        }""")
        bad = []
        for t in pools:
            if t['country'] == 'KR':
                if not all(HANGUL.search(n) for n in t['names']):
                    bad.append((t['id'], 'KR인데 한국 이름 아님', t['names'][:3]))
            else:
                if any(HANGUL.search(n) for n in t['names']):
                    bad.append((t['id'], '한글 이름 잔존', t['names'][:3]))
                if t['surPool']:
                    # 'de Jong'처럼 두 단어인 성이 있어 끝부분 일치로 본다
                    if not all(any(n.endswith(' ' + sn) for sn in t['surPool']) for n in t['names']):
                        bad.append((t['id'], '성 풀 밖', t['names']))
                if HANGUL.search(t['mgr']['name']) or not t['mgr']['flag']:
                    bad.append((t['id'], '감독 이름/국기', t['mgr']))
            if len(set(t['names'])) != len(t['names']):
                bad.append((t['id'], '동명 중복', t['names']))
        ok('상대 스쿼드·감독 이름이 나라 풀에서 (CWC8+WC8+대륙8)', not bad, bad)
        for t in pools[:8]:
            print('  %s %s mgr=%s %s / %s' % (t['id'], t['country'], t['mgr']['flag'],
                                               t['mgr']['name'], ', '.join(t['names'][:3])), flush=True)

        # ③ 내 감독이 누구든 상대 감독과 겹치지 않음
        overlap = pg.evaluate("""() => {
          const S = DS.game.state(); const q = DS.game.qaV242(); const bad = [];
          const teams = DS.CWC_CLUBS.concat(DS.V107.WC.teams);
          DS.MANAGERS.forEach(m => {
            S.manager = m.id;
            teams.forEach(t => { const o = q.oppMgrOf(t);
              if (o.id === m.id || o.name === m.name) bad.push([m.id, t.id, o.name]); });
          });
          return bad;
        }""")
        ok('감독 겹침 0 (전 감독 × 국제대회 16팀)', not overlap, overlap[:5])

        # ④ CWC 출전권 판정
        qual = pg.evaluate("""() => { const q = DS.game.qaV242();
          return {best2: q.cwcUnlocked(2), best3: q.cwcUnlocked(3),
                  best4: q.cwcUnlocked(4), champ: q.cwcUnlocked(0, true)}; }""")
        ok('CWC 출전권 = 우승 또는 결승 진출', qual == {'best2': False, 'best3': True, 'best4': True, 'champ': True}, qual)

        # ⑤ LA 선셋 로테이션
        rot = pg.evaluate("""() => {
          const S = DS.game.state(); const q = DS.game.qaV242(); const out = [];
          for (let season = 1; season <= 4; season++) {
            S.season = season;
            S.long = S.long || {}; S.long.cwc = {q: true, trophies: 0, history: []};
            const init = q.cwcInit();
            out.push({season: season, ids: init.ids, next: init.next && init.next.opp});
          }
          return out;
        }""")
        for x in rot:
            print('  CWC S%d ids=%s' % (x['season'], x['ids']), flush=True)
        ok('대진 8팀 중복 없음', all(len(set(x['ids'])) == 8 for x in rot))
        ok('LA 선셋 출전 가능 시즌 존재', any('cwc_na2' in x['ids'] for x in rot))
        ok('라고스 라이언스 출전 가능 시즌 존재', any('cwc_af2' in x['ids'] for x in rot))

        # ⑥ 스크린샷: WC 카드 + CWC 카드 (실제 생성 HTML을 화면에 얹어 렌더)
        pg.evaluate("""() => {
          const S = DS.game.state(); S.season = 8; S.round = 12;
          S.v107.wc.state.round = 0;
          S.long.cwc = {q: true, trophies: 0, history: []};
          DS.game.qaV242().cwcInit();
          const q = DS.game.qaV242();
          const d = document.createElement('div'); d.id = 'v242-shot';
          d.style.cssText = 'position:fixed;inset:0;z-index:99999;background:#0a3d2d;overflow:auto;padding:10px 10px 10px 96px';
          d.innerHTML = q.wcHTML + q.cwcHTML;
          (document.getElementById('screen-home') || document.body).appendChild(d);
        }""")
        pg.wait_for_timeout(400)
        pg.screenshot(path=os.path.join(OUT, 'dot-soccer-v242-cards.png'))
        txt = pg.evaluate("() => document.getElementById('v242-shot').innerText")
        print('--- cards text ---\n' + txt[:900], flush=True)
        ok('카드에 국기 표시', bool(re.search(r'[\U0001F1E6-\U0001F1FF]{2}', txt)))
        pg.evaluate("""() => { document.getElementById('v242-shot').remove();
          DS.game.qaV242().cwcBracket(); }""")
        pg.wait_for_timeout(400)
        pg.screenshot(path=os.path.join(OUT, 'dot-soccer-v242-cwc-bracket.png'))
        btxt = pg.evaluate("() => { const el = document.querySelector('#modal'); return el ? el.innerText : ''; }")
        print('--- bracket text ---\n' + btxt[:600], flush=True)
        ok('대진표에 국기 표시', bool(re.search(r'[\U0001F1E6-\U0001F1FF]{2}', btxt)))

        # 옛 세이브 중립: country 없는 팀은 기존 한국 이름·국기 없음
        neutral = pg.evaluate("""() => { const q = DS.game.qaV242();
          const t = {id: 'old_team', short: '옛팀', formation: '4-4-2'};
          return {names: q.awayNames(t), mgr: q.oppMgrOf(t)}; }""")
        ok('country 없는 상대는 기존 동작(한국 이름·국기 없음)',
           all(HANGUL.search(n) for n in neutral['names']) and neutral['mgr']['flag'] == '', neutral)

        # EN 태그
        boot(pg, 'en')
        pg.evaluate(SETUP_WC)
        en = pg.evaluate("""() => { const q = DS.game.qaV242();
          return {tag: q.wcTag, html: q.wcHTML}; }""")
        print('EN tag:', en['tag'], flush=True)
        ok('EN 화면 나라 태그 영어', bool(en['tag']) and not HANGUL.search(en['tag']), en['tag'])

        ok('pageerror 0', not errs, errs)
        br.close()
    print('RESULT %d/%d PASS' % (sum(RESULTS), len(RESULTS)), flush=True)
    raise SystemExit(0 if all(RESULTS) else 1)

if __name__ == '__main__':
    main()
