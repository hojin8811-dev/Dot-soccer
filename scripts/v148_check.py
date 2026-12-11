#!/usr/bin/env python3
"""v148 검수 — 844×390 실제 버튼 클릭으로 시상식 → 결산 → 트로피 캐비닛 → 선수 커리어 → 명예의 전당.

  python3 scripts/v148_check.py              # 로컬
  DS_ONLY=ver,flow,runner,compat python3 scripts/v148_check.py

  A ver    — index v148(b=172) · sw CACHE v148 · manifest · 옛 b=171 잔재 0 · 로드 오류 0
  B flow   — 새 설치 → 타이틀 [게임 시작] → 🌐 한국어 → 창단식 → 로비
             (상태 준비: 2부 1위 · FA컵 우승 · 대륙 우승) → 홈 [결산 보기] 실제 클릭
             ① 시즌 시상식(1단계) 트로피 3종 + 우리 구단 수상 금테 + 수상 소감
             ② [구단 결산 보기 →] 실제 클릭 → 2단계 결산(시상식 섹션 중복 없음)
             ③ [시즌 시상식 다시 보기] 실제 클릭 → 다시 1단계
             ④ 클럽 캠퍼스 → 🏆 명예의 전당 건물 → 트로피 캐비닛 6칸
             ⑤ 마이팀 → 선수 카드 실제 클릭 → 커리어 밴드
             ⑥ [새 시즌 시작] → 명예의 전당 헌액 카드에 커리어 칩
             각 화면 가로 넘침 0 · 콘솔 오류 0 · 스크린샷 downloads/v148/
  C runner — 2부 2위 + FA컵 결승 패배 → 시상식·결산 준우승 상금 줄 → 새 시즌 시작 뒤 +1,200
  D compat — 구버전 세이브(career 없음 · seasonReview runner 필드 없음) 로드 → 오류 0
"""
import os, re, sys, json, functools, http.server, socketserver, threading

os.environ.setdefault('PLAYWRIGHT_BROWSERS_PATH', '/workspace/.cache/ms-playwright')
os.environ.setdefault('LD_LIBRARY_PATH', '/workspace/.cache/syslibs/usr/lib/x86_64-linux-gnu')
from playwright.sync_api import sync_playwright  # noqa: E402

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PORT = int(os.environ.get('DS_PORT', '9494'))
VER = os.environ.get('VER', '148&b=172')
OUT = os.environ.get('OUT', '/workspace/downloads/v148')
LIVE = os.environ.get('DS_LIVE', '') == '1'
ONLY = [s for s in os.environ.get('DS_ONLY', '').split(',') if s]
os.makedirs(OUT, exist_ok=True)
RES, ERRS = [], []
BASE = 'https://hojin8811-dev.github.io/Dot-soccer/' if LIVE else 'http://127.0.0.1:%d/' % PORT
PFX = 'live-' if LIVE else ''


def want(sec):
    return (not ONLY) or (sec in ONLY)


def ck(ok, name, detail=''):
    RES.append((name, bool(ok), str(detail)))
    print(('PASS ' if ok else 'FAIL ') + name + (('  [' + str(detail)[:320] + ']') if detail != '' else ''), flush=True)


class H(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a):
        pass


if not LIVE:
    socketserver.TCPServer.allow_reuse_address = True
    srv = socketserver.TCPServer(('127.0.0.1', PORT), functools.partial(H, directory=REPO))
    threading.Thread(target=srv.serve_forever, daemon=True).start()


def hook(pg):
    pg.on('pageerror', lambda e: ERRS.append('pageerror: ' + str(e)[:200]))

    def _con(m):
        if m.type != 'error':
            return
        t = m.text[:180]
        if 'Failed to load resource' in t or 'favicon' in t:
            return
        ERRS.append('console: ' + t)
    pg.on('console', _con)


def saf(t):
    return str(t).encode('utf-8', 'replace').decode('utf-8')


def hud(pg):
    return saf(pg.evaluate("() => (document.body.innerText || '').replace(/\\s+/g, ' ')"))


def click_text(pg, words):
    for w in words:
        ok = pg.evaluate("""(w) => {
          const els = Array.from(document.querySelectorAll('button,[data-act]'))
            .filter(b => b.getClientRects().length && !b.disabled);
          const e = els.find(b => ((b.innerText || b.textContent || '')).includes(w));
          if (!e) { return false; }
          e.click(); return true; }""", w)
        if ok:
            return w
    return None


def shot(pg, name):
    p = os.path.join(OUT, PFX + name + '.png')
    pg.screenshot(path=p)
    return p


def modal_info(pg):
    return pg.evaluate("""() => {
      const m = document.getElementById('modal');
      const sh = m && m.querySelector('.sheet');
      const sb = m && m.querySelector('.sheet-body');
      return { on: !!(m && String(m.className).indexOf('on') >= 0),
        cls: sh ? sh.className : '', title: (m && m.querySelector('.sheet-head b')) ? m.querySelector('.sheet-head b').innerText : '',
        text: sb ? (sb.innerText || '') : '', sw: sb ? sb.scrollWidth : 0, cw: sb ? sb.clientWidth : 0,
        shW: sh ? Math.round(sh.getBoundingClientRect().width) : 0 }; }""")


def close_modal(pg, times=5):
    for _ in range(times):
        on = pg.evaluate("() => { const m = document.getElementById('modal'); return !!(m && String(m.className).indexOf('on') >= 0); }")
        if not on:
            break
        hit = pg.evaluate("""() => { const b = document.querySelector('#modal .sheet-head .x'); if (!b) { return false; } b.click(); return true; }""")
        if not hit:
            pg.keyboard.press('Escape')
        pg.wait_for_timeout(650)
    return not pg.evaluate("() => { const m = document.getElementById('modal'); return !!(m && String(m.className).indexOf('on') >= 0); }")


def onboard(pg):
    pg.goto(BASE + 'index.html?v=%s' % VER, wait_until='load')
    pg.wait_for_timeout(1200)
    pg.evaluate("() => localStorage.clear()")
    pg.goto(BASE + 'index.html?v=%s' % VER, wait_until='load')
    pg.wait_for_timeout(2800)
    shot(pg, 'v148-00-title-844x390')
    pg.evaluate("() => { const b = document.getElementById('title-start'); if (b) { b.click(); } }")
    pg.wait_for_timeout(1600)
    pg.evaluate("""() => { const b = Array.from(document.querySelectorAll('button')).find(x => (x.innerText||'').includes('🌐')); if (b) { b.click(); } }""")
    pg.wait_for_timeout(600)
    pg.evaluate("""() => { const els = Array.from(document.querySelectorAll('button.ia-lang, button,[data-act]')).filter(b => b.getClientRects().length);
      const e = els.find(b => /한국어|korean/i.test((b.innerText || b.textContent || '')));
      if (e) { e.click(); } }""")
    pg.wait_for_timeout(800)
    for _ in range(3):
        n = pg.evaluate("() => Array.from(document.querySelectorAll('button.ia-lang')).filter(b => b.getClientRects().length).length")
        if not n:
            break
        pg.keyboard.press('Escape')
        pg.wait_for_timeout(250)
    pg.evaluate("""() => { const els = Array.from(document.querySelectorAll('button[data-act="fdcountry"]')).filter(b => b.getClientRects().length);
      const e = els.find(b => b.getAttribute('data-c') === 'KR') || els[0];
      if (e) { e.click(); } }""")
    pg.wait_for_timeout(1600)
    pg.evaluate("""() => { const e = Array.from(document.querySelectorAll('button[data-act="fddone"]')).filter(b => b.getClientRects().length)[0];
      if (e) { e.click(); } }""")
    pg.wait_for_timeout(2000)
    for _ in range(8):
        op = pg.evaluate("""() => { const o = document.getElementById('opening');
          if (!o) { return false; }
          const s = getComputedStyle(o);
          return s.display !== 'none' && s.visibility !== 'hidden' && parseFloat(s.opacity) > 0.05; }""")
        if not op:
            break
        click_text(pg, ['건너뛰기', '다음', 'Skip', 'Next'])
        pg.wait_for_timeout(600)
    steps = []
    for _ in range(14):
        free = pg.evaluate("""() => { const b = Array.from(document.querySelectorAll('button,[data-act]')).find(x => /킥오프|Kickoff/.test(x.innerText || ''));
          if (!b) { return false; }
          const r = b.getBoundingClientRect();
          if (r.width < 4) { return false; }
          const el = document.elementFromPoint(r.left + r.width / 2, r.top + r.height / 2);
          return !!el && (el === b || b.contains(el)); }""")
        if free:
            break
        adv = click_text(pg, ['이 감독님과 시작', '비서 브리핑 듣기', '브리핑', '건너뛰기', '다음', '창단 완료', '확인', '완료', '시작하기', '닫기'])
        if not adv:
            flips = pg.evaluate("""() => { const cs = Array.from(document.querySelectorAll('button[data-act="fddflip"]')).filter(b => b.getClientRects().length && !/\\bon\\b/.test(b.className));
              let n = 0; cs.forEach(b => { b.click(); n += 1; }); return n; }""")
            if flips:
                adv = '카드 %d장' % flips
                pg.wait_for_timeout(600)
                pg.evaluate("""() => { const b = document.querySelector('button[data-act="fddraftdone"]'); if (b && !b.disabled) { b.click(); } }""")
                pg.wait_for_timeout(800)
        steps.append(saf(adv))
        pg.wait_for_timeout(800)
    for _ in range(8):
        ov = pg.evaluate("""() => { const out = []; ['title-splash', 'opening', 'm-sec'].forEach(function (id) {
          const e = document.getElementById(id); if (!e) { return; }
          const s = getComputedStyle(e), r = e.getBoundingClientRect();
          if (s.display !== 'none' && s.visibility !== 'hidden' && parseFloat(s.opacity) > 0.05 && r.width > 200 && r.height > 150) { out.push(id); }
        }); return out; }""")
        if not ov:
            break
        if not click_text(pg, ['건너뛰기', '닫기', '확인', '완료', '다음']):
            pg.keyboard.press('Escape')
        pg.wait_for_timeout(500)
    return steps


PREP = r"""(o) => {
  const S = DS.game.state();
  DS.game.closeModal();
  S.season = 5; S.division = 2; S.round = 38; S.seasonOver = true; S.seasonReview = null;
  S.honorSeason = 0; S.goldGiftDone = 1;
  const mePts = o.rank === 1 ? 84 : 78;
  let other = 0;
  S.table.forEach(function (r, i) {
    r.p = 38; r.w = 22; r.d = 8; r.l = 8; r.gf = 66; r.ga = 40; r.pts = 74 - i;
    if (r.id !== 'me') {
      /* 2위 시나리오에서는 한 팀만 우리보다 위에 세운다 */
      if (o.rank !== 1 && other === 0) { r.pts = 80; r.w = 25; }
      other += 1;
    }
    if (r.id === 'me') { r.w = o.rank === 1 ? 26 : 24; r.d = 6; r.l = 6; r.gf = 78; r.ga = 39; r.pts = mePts; }
  });
  S.otherTable.forEach(function (r, i) { r.p = 38; r.w = 20; r.d = 8; r.l = 10; r.gf = 60; r.ga = 44; r.pts = 68 - i; });
  S.cup = S.cup || {};
  S.cup.season = S.season; S.cup.init = true; S.cup.r = 5; S.cup.out = !o.cupWin; S.cup.best = 5;
  S.cup.champion = o.cupWin ? 'me' : (S.table[1] ? S.table[1].id : 'me');
  S.cup.trophies = o.cupWin ? 1 : 0;
  S.cup.history = [];
  S.cup.runner = !o.cupWin; S.cup.runnerSeason = o.cupWin ? 0 : S.season;
  S.cup.rounds = [];
  S.v42 = S.v42 || {};
  S.v42.cont = S.v42.cont || {};
  S.v42.cont.season = S.season; S.v42.cont.init = true; S.v42.cont.q = true; S.v42.cont.r = 5;
  S.v42.cont.out = false; S.v42.cont.best = 5;
  S.v42.cont.champion = o.contWin ? 'me' : null;
  S.v42.cont.trophies = o.contWin ? 1 : 0;
  S.v42.cont.history = o.contWin ? [{ season: S.season, mine: true, champion: S.club.name, result: '우승' }] : [];
  const sq = S.squad;
  S.stats = { season: S.season, by: {} };
  function rec(p, g, a, rt, mom, kp) {
    S.stats.by[p.id] = { name: p.name, pos: p.pos, apps: 38, g: g, a: a, son: Math.round(g * 1.4), kp: kp,
      clr: 0, itc: 0, tk: 0, blk: 0, sv: 0, ga: 0, cs: 0, mom: mom, rt: rt * 38, n: 38 };
  }
  const st = sq.filter(function (p) { return DS.posGroup(p.pos) === 'FW'; });
  const mf = sq.filter(function (p) { return DS.posGroup(p.pos) === 'MF'; });
  const gk = sq.filter(function (p) { return DS.posGroup(p.pos) === 'GK'; });
  if (st[0]) { rec(st[0], 41, 6, 7.6, 11, 12); }
  if (mf[0]) { rec(mf[0], 8, 21, 7.4, 6, 28); }
  if (mf[1]) { rec(mf[1], 5, 14, 7.1, 3, 19); }
  if (gk[0]) { rec(gk[0], 0, 0, 7.0, 2, 0); }
  DS.game.save();
  return { season: S.season, div: S.division, squad: S.squad.length };
}"""


def open_review_via_home(pg):
    pg.evaluate("""() => { try { DS.game.setTab('home'); } catch (e) {} }""")
    pg.wait_for_timeout(800)
    ok = pg.evaluate("""() => {
      const b = Array.from(document.querySelectorAll('button[data-act="seasonreview"]'))
        .filter(x => x.getClientRects().length)[0];
      if (!b) { return false; }
      b.click(); return true; }""")
    pg.wait_for_timeout(900)
    return ok


def main():
    # ── A. 버전·자산 ─────────────────────────────────────────────
    if want('ver'):
        idx = open(os.path.join(REPO, 'index.html'), encoding='utf-8').read()
        sw = open(os.path.join(REPO, 'sw.js'), encoding='utf-8').read()
        mf = open(os.path.join(REPO, 'manifest.webmanifest'), encoding='utf-8').read()
        ck('v=148&b=172' in idx, 'index.html 빌드 b=172', idx.count('v=148&b=172'))
        ck('v=147&b=171' not in idx, 'index.html 옛 b=171 잔재 0', idx.count('v=147&b=171'))
        ck("dot-soccer-v148-20261211-1" in sw, 'sw.js 캐시 v148', re.search(r"CACHE = '([^']+)'", sw).group(1))
        ck('v=148&b=172' in sw and 'v=147&b=171' not in sw, 'sw 프리캐시 b=172', sw.count('v=148&b=172'))
        ck('v=148&b=172' in mf, 'manifest start_url b=172', '')
        ck('js/i18n/v148-en.js' in idx, 'v148 사전 스크립트 포함', idx.count('js/i18n/v148-'))
        with sync_playwright() as pw:
            br = pw.chromium.launch(args=['--no-sandbox', '--disable-dev-shm-usage'])
            pg = br.new_page(viewport={'width': 844, 'height': 390})
            hook(pg)
            pg.goto(BASE + 'index.html?v=%s' % VER, wait_until='load')
            pg.wait_for_timeout(2600)
            h = hud(pg)
            ck('Kickoff' in h or '킥오프' in h, '첫 화면 로드(새 구단 로비)', h[:80])
            ck(not ERRS, '로드 콘솔 오류 0', ERRS[:3])
            br.close()

    # ── B. 시상식 → 결산 → 캐비닛 → 선수 → 명전 ───────────────────
    if want('flow'):
        ERRS.clear()
        with sync_playwright() as pw:
            br = pw.chromium.launch(args=['--no-sandbox', '--disable-dev-shm-usage'])
            pg = br.new_page(viewport={'width': 844, 'height': 390})
            hook(pg)
            steps = onboard(pg)
            print('  onboarding:', steps, flush=True)
            shot(pg, 'v148-01-lobby-ko-844x390')
            h0 = hud(pg)
            ck('킥오프' in h0 or 'Kickoff' in h0, '로비 도달 (킥오프 버튼)', h0[:90])
            prep = pg.evaluate(PREP, {'rank': 1, 'cupWin': True, 'contWin': True})
            print('  prep:', prep, flush=True)
            opened = open_review_via_home(pg)
            mi = modal_info(pg)
            ck(opened, '홈 [결산 보기] 실제 클릭', opened)
            ck('시상식' in mi['title'], '① 38R 뒤 첫 화면이 시즌 시상식(1단계)', mi['title'])
            ck('awc-sheet' in mi['cls'], '① 시상식 무대 클래스(awc-sheet)', mi['cls'])
            tx = mi['text']
            ck('2부 리그 우승' in tx and 'FA컵 우승' in tx and '대륙 챔피언스' in tx,
               '① 이번 시즌 트로피 3종 표시', [w for w in ['2부 리그 우승', 'FA컵 우승', '대륙 챔피언스'] if w in tx])
            ck('은빛 챌린저 컵' in tx, '① 등급별 연출 문구(2부=은빛)', '은빛 챌린저 컵' in tx)
            ck('개인 수상' in tx and 'MVP' in tx, '① 개인 수상 섹션', tx[:60])
            ck(tx.count('우리 구단') >= 2, '① 우리 구단 수상 하이라이트', tx.count('우리 구단'))
            ck('💬' in tx, '① 수상 소감 말풍선', tx.count('💬'))
            ck('구단 결산 보기' in tx, '① [구단 결산 보기 →] 버튼', '')
            ck(mi['sw'] <= mi['cw'] + 1, '① 시상식 가로 넘침 0', (mi['sw'], mi['cw']))
            shot(pg, 'v148-02-awards-844x390')
            clicked = pg.evaluate("""() => { const b = document.querySelector('button[data-act="awtoreview"]');
              if (!b || !b.getClientRects().length) { return false; } b.click(); return true; }""")
            pg.wait_for_timeout(900)
            mi2 = modal_info(pg)
            ck(clicked, '② [구단 결산 보기 →] 실제 클릭', clicked)
            ck('결산' in mi2['title'], '② 2단계 구단 결산 열림', mi2['title'])
            t2 = mi2['text']
            ck('재정 결산' in t2 and '보드진 목표' in t2, '② 결산 내용(재정·보드진) 표시', t2[:60])
            ck(t2.count('베스트 11') <= 1, '② 결산 안에 시상식 중복 없음', t2.count('베스트 11'))
            ck(mi2['sw'] <= mi2['cw'] + 1, '② 결산 가로 넘침 0', (mi2['sw'], mi2['cw']))
            shot(pg, 'v148-03-review-844x390')
            again = pg.evaluate("""() => { const b = document.querySelector('button[data-act="awopen"]');
              if (!b || !b.getClientRects().length) { return false; } b.click(); return true; }""")
            pg.wait_for_timeout(800)
            mi3 = modal_info(pg)
            ck(again and 'awc-sheet' in mi3['cls'], '③ 결산에서 [시즌 시상식 다시 보기] 실제 클릭', mi3['cls'])
            shot(pg, 'v148-04-awards-again-844x390')
            close_modal(pg)
            # ④ 클럽 캠퍼스 → 🏆 명예의 전당 건물 → 트로피 캐비닛
            pg.evaluate("""() => { const b = document.querySelector('button[data-act="tab"][data-tab="club"]'); if (b) { b.click(); } }""")
            pg.wait_for_timeout(900)
            hofb = pg.evaluate("""() => { const b = document.querySelector('button[data-hub="club:hof"]');
              if (!b || !b.getClientRects().length) { return false; } b.click(); return true; }""")
            pg.wait_for_timeout(1000)
            cab = pg.evaluate("""() => {
              const m = document.getElementById('modal');
              const c = (m && m.querySelector('.trophy-card')) || document.querySelector('.trophy-card');
              if (!c) { return { ok: false }; }
              const cells = Array.from(c.querySelectorAll('.tr-cell')).map(function (x) {
                return { k: x.getAttribute('data-tr'), on: /\\bon\\b/.test(x.className), txt: (x.innerText || '').replace(/\\s+/g, ' ') };
              });
              return { ok: true, cells: cells, meta: (c.querySelector('.card-head .meta') || {}).innerText || '' };
            }""")
            print('  cabinet:', saf(json.dumps(cab, ensure_ascii=False))[:520], flush=True)
            ck(hofb and cab.get('ok'), '④ 클럽 캠퍼스 → 명예의 전당 건물 실제 클릭 · 트로피 캐비닛', (hofb, cab.get('ok')))
            cells = {x['k']: x for x in cab.get('cells', [])}
            ck(len(cells) == 6, '④ 트로피 캐비닛 6종 칸', sorted(cells.keys()))
            ck(cells.get('div2', {}).get('on') and '×1' in cells.get('div2', {}).get('txt', ''), '④ 2부 리그 우승 ×1', cells.get('div2', {}).get('txt'))
            ck(cells.get('cup', {}).get('on') and '×1' in cells.get('cup', {}).get('txt', ''), '④ FA컵 우승 ×1', cells.get('cup', {}).get('txt'))
            ck(cells.get('cont', {}).get('on') and '×1' in cells.get('cont', {}).get('txt', ''), '④ 대륙 챔피언스 ×1', cells.get('cont', {}).get('txt'))
            ck(not cells.get('div1', {}).get('on') and '—' in cells.get('div1', {}).get('txt', ''), '④ 1부 우승 —(미우승)', cells.get('div1', {}).get('txt'))
            ck(not cells.get('cwc', {}).get('on') and not cells.get('wc', {}).get('on'), '④ 클럽월드컵·월드컵 미우승 표시', (cells.get('cwc', {}).get('txt'), cells.get('wc', {}).get('txt')))
            over_cab = pg.evaluate("""() => { const m = document.querySelector('#modal .sheet-body');
              return { doc: document.documentElement.scrollWidth, win: window.innerWidth,
                sw: m ? m.scrollWidth : 0, cw: m ? m.clientWidth : 0 }; }""")
            ck(over_cab['doc'] <= over_cab['win'] + 1 and over_cab['sw'] <= over_cab['cw'] + 1, '④ 캐비닛 화면 가로 넘침 0', over_cab)
            pg.evaluate("""() => { const c = document.querySelector('#modal .trophy-card');
              if (c) { c.scrollIntoView({ block: 'center' }); } }""")
            pg.wait_for_timeout(500)
            shot(pg, 'v148-05-cabinet-844x390')
            close_modal(pg)
            # ⑤ 마이팀 → 선수 카드
            closedok = close_modal(pg)
            pg.evaluate("""() => { const b = document.querySelector('button[data-act="tab"][data-tab="squad"]'); if (b) { b.click(); } }""")
            pg.wait_for_timeout(900)
            nowtab = pg.evaluate("() => { const s = document.getElementById('screen-squad'); return !!s && getComputedStyle(s).display !== 'none'; }")
            print('  modal closed:', closedok, 'squad tab:', nowtab, flush=True)
            winid = pg.evaluate("""() => {
              const S = DS.game.state();
              const vis = {};
              Array.from(document.querySelectorAll('[data-id]')).forEach(function (b) { vis[b.getAttribute('data-id')] = 1; });
              const list = (S.squad || []).filter(function (p) { return vis[p.id] && p.career && (p.career.mvp || p.career.scorer || p.career.assist || p.career.best11); });
              return list.length ? { id: list[0].id, name: list[0].name } : null; }""")
            diag = pg.evaluate("""(id) => {
              const els = Array.from(document.querySelectorAll('[data-act="player"]')).filter(b => b.getClientRects().length);
              return { n: els.length, ids: els.slice(0, 14).map(b => b.getAttribute('data-id')), want: id }; }""", winid)
            print('  squad rows:', saf(json.dumps(diag, ensure_ascii=False))[:400], flush=True)
            pcard = pg.evaluate("""(w) => {
              const acts = Array.from(document.querySelectorAll('[data-act]')).filter(b => b.getClientRects().length);
              let t = null;
              if (w && w.name) { t = acts.find(b => (b.innerText || '').indexOf(w.name) >= 0); }
              if (!t && w && w.id) {
                const e = Array.from(document.querySelectorAll('[data-id]')).filter(b => b.getClientRects().length)
                  .find(b => b.getAttribute('data-id') === w.id);
                t = e ? (e.closest('[data-act]') || e) : null;
              }
              if (!t) { t = acts.find(b => b.getAttribute('data-act') === 'player') || null; }
              if (!t) { return false; }
              t.click(); return true; }""", winid)
            pg.wait_for_timeout(900)
            pmi = modal_info(pg)
            pt = pmi['text']
            ck(pcard and '선수 상세' in pmi['title'], '⑤ 선수 카드 실제 클릭 → 선수 상세', pmi['title'])
            ck('커리어' in pt, '⑤ 선수 상세에 커리어 밴드', '커리어' in pt)
            ck(('2부 ×1' in pt) and ('FA컵 ×1' in pt), '⑤ 통산 트로피 칩(2부·FA컵)', [w for w in ['2부 ×1', 'FA컵 ×1', '대륙 ×1'] if w in pt])
            ck(('MVP ×1' in pt) or ('득점왕 ×1' in pt) or ('베스트 11 ×1' in pt), '⑤ 개인 수상 칩', [w for w in ['MVP ×1', '득점왕 ×1', '도움왕 ×1', '베스트 11 ×1'] if w in pt])
            ck(pmi['sw'] <= pmi['cw'] + 1, '⑤ 선수 상세 가로 넘침 0', (pmi['sw'], pmi['cw']))
            pg.evaluate("""() => { const c = document.querySelector('#modal .hn-wrap') || document.querySelector('#modal .hn-empty');
              if (c) { c.scrollIntoView({ block: 'center' }); } }""")
            pg.wait_for_timeout(450)
            shot(pg, 'v148-06-player-career-844x390')
            close_modal(pg)
            # ⑥ 새 시즌 시작 → 명예의 전당
            open_review_via_home(pg)
            pg.wait_for_timeout(400)
            pg.evaluate("""() => { const b = document.querySelector('button[data-act="awtoreview"]'); if (b && b.getClientRects().length) { b.click(); } }""")
            pg.wait_for_timeout(700)
            money0 = pg.evaluate("() => DS.game.state().money")
            nxt = pg.evaluate("""() => { const b = document.querySelector('button[data-act="newseason"]');
              if (!b || !b.getClientRects().length) { return false; } b.click(); return true; }""")
            pg.wait_for_timeout(1800)
            money1 = pg.evaluate("() => DS.game.state().money")
            ck(nxt, '⑥ [새 시즌 시작] 실제 클릭', (money0, money1))
            hofn = pg.evaluate("() => (DS.game.state().hof || []).length")
            print('  hof entries:', hofn, flush=True)
            ck(hofn >= 1, '⑥ 수상 선수가 명예의 전당에 헌액', hofn)
            pg.evaluate("""() => { const b = document.querySelector('button[data-act="tab"][data-tab="club"]'); if (b) { b.click(); } }""")
            pg.wait_for_timeout(800)
            pg.evaluate("""() => { const b = document.querySelector('button[data-hub="club:hof"]'); if (b) { b.click(); } }""")
            pg.wait_for_timeout(1000)
            hmi = modal_info(pg)
            has_chip = pg.evaluate("""() => document.querySelectorAll('.hof-row .hof-cr .hn-chip').length""")
            hofrow = pg.evaluate("""() => { const r = document.querySelector('.hof-row'); return r ? (r.innerText || '').replace(/\\s+/g, ' ').slice(0, 120) : ''; }""")
            print('  hof row:', saf(hofrow), flush=True)
            ck(has_chip > 0, '⑥ 헌액 카드에 통산 커리어 칩', (has_chip, hofrow))
            ck(hmi['sw'] <= hmi['cw'] + 1, '⑥ 캐비닛·명전 가로 넘침 0', (hmi['sw'], hmi['cw']))
            pg.evaluate("""() => { const c = document.querySelector('.hof-row');
              if (c) { c.scrollIntoView({ block: 'center' }); } }""")
            pg.wait_for_timeout(500)
            shot(pg, 'v148-07-hof-844x390')
            ck(not ERRS, 'B 구간 콘솔 오류 0', ERRS[:3])
            br.close()

    # ── B2. 실제 38R 경기 종료 → 결과서 닫기 → 시상식 자동 (1단계 분리) ──
    if want('e2e'):
        ERRS.clear()
        with sync_playwright() as pw:
            br = pw.chromium.launch(args=['--no-sandbox', '--disable-dev-shm-usage'])
            pg = br.new_page(viewport={'width': 844, 'height': 390})
            hook(pg)
            onboard(pg)
            pg.evaluate("""() => { const S = DS.game.state();
              S.season = 3; S.round = 37; S.seasonOver = false; S.seasonReview = null; S.goldGiftDone = 1;
              DS.game.save(); DS.game.renderAll(); }""")
            pg.evaluate("() => { try { DS.game.setTab('home'); } catch (e) {} }")
            pg.wait_for_timeout(700)
            ko = click_text(pg, ['킥오프', 'Kickoff'])
            pg.wait_for_timeout(2500)
            st0 = pg.evaluate("() => ({ run: !!(DS.Match && DS.Match.running), phase: DS.Match ? DS.Match.phase : '-', modal: document.getElementById('modal').className, txt: (document.querySelector('#modal .sheet-head b')||{}).innerText || '' })")
            print('  after kickoff:', saf(json.dumps(st0, ensure_ascii=False)), flush=True)
            ck(bool(ko), 'B2 [킥오프] 실제 클릭', ko)
            # 관리자 스킵 — 실제 판정 그대로 90분을 끝낸다(QA 훅)
            sk = pg.evaluate("() => { try { return { r: (DS.game.admin && DS.game.admin.skip) ? DS.game.admin.skip() : 'no-admin' }; } catch (e) { return { err: '' + e }; } }")
            print('  skip:', saf(json.dumps(sk, ensure_ascii=False)), flush=True)
            pg.wait_for_timeout(3000)
            over = pg.evaluate("() => { const S = DS.game.state(); return { over: !!S.seasonOver, round: S.round, modal: document.getElementById('modal').className, title: (document.querySelector('#modal .sheet-head b')||{}).innerText || '' }; }")
            print('  after skip:', saf(json.dumps(over, ensure_ascii=False)), flush=True)
            ck(over['over'] and over['round'] >= 38, 'B2 38라운드 종료 → seasonOver', over)
            ck('결과' in over['title'] or '결과서' in over['title'] or over['modal'].find('on') >= 0, 'B2 결과서 표시', over['title'])
            shot(pg, 'v148-13-e2e-result-844x390')
            # 결과서 닫기 — 실제 버튼
            closed = click_text(pg, ['확인', '로비로', '닫기'])
            pg.wait_for_timeout(1200)
            mi = modal_info(pg)
            print('  after close:', saf(mi['title']), flush=True)
            ck(bool(closed), 'B2 결과서 [확인/닫기] 실제 클릭', closed)
            ck('시상식' in mi['title'], 'B2 결과서를 닫으면 시즌 시상식(1단계)이 자동으로 열림', mi['title'])
            shot(pg, 'v148-14-e2e-awards-844x390')
            ck(not ERRS, 'B2 구간 콘솔 오류 0', ERRS[:3])
            br.close()

    # ── C. 준우승 상금 ────────────────────────────────────────────
    if want('runner'):
        ERRS.clear()
        with sync_playwright() as pw:
            br = pw.chromium.launch(args=['--no-sandbox', '--disable-dev-shm-usage'])
            pg = br.new_page(viewport={'width': 844, 'height': 390})
            hook(pg)
            onboard(pg)
            prep = pg.evaluate(PREP, {'rank': 2, 'cupWin': False, 'contWin': False})
            print('  prep:', prep, flush=True)
            opened = open_review_via_home(pg)
            mi = modal_info(pg)
            ck(opened and '시상식' in mi['title'], 'C 2부 2위 시즌 종료 → 시상식 열림', mi['title'])
            tx = mi['text']
            ck('준우승' in tx, 'C 시상식에 준우승 상금 안내', [l for l in tx.split('\n') if '준우승' in l][:2])
            ck('1부 리그 승격' in tx, 'C 승격 시즌은 시상식에 승격 카드', '1부 리그 승격' in tx)
            shot(pg, 'v148-08-awards-runner-844x390')
            pg.evaluate("""() => { const b = document.querySelector('button[data-act="awtoreview"]'); if (b) { b.click(); } }""")
            pg.wait_for_timeout(800)
            mi2 = modal_info(pg)
            t2 = mi2['text']
            ck('2부 준우승' in t2, 'C 결산에 2부 준우승 줄', [l for l in t2.split('\n') if '준우승' in l][:2])
            ck('FA컵 준우승' in t2, 'C 결산에 FA컵 준우승 줄', [l for l in t2.split('\n') if 'FA컵 준우승' in l][:2])
            ck('1,200' in t2, 'C 2부 준우승 1,200원 표시', '1,200' in t2)
            ck('3,800' in t2, 'C FA컵 준우승 3,800원 표시', '3,800' in t2)
            shot(pg, 'v148-09-review-runner-844x390')
            m0 = pg.evaluate("() => DS.game.state().money")
            pg.evaluate("""() => { const b = document.querySelector('button[data-act="newseason"]'); if (b) { b.click(); } }""")
            pg.wait_for_timeout(1800)
            m1 = pg.evaluate("() => DS.game.state().money")
            ck(m1 >= m0 + 1200, 'C 새 시즌 시작 뒤 금화가 준우승 보너스만큼 증가', (m0, m1, m1 - m0))
            ck(not ERRS, 'C 구간 콘솔 오류 0', ERRS[:3])
            br.close()

    # ── D. 구세이브 호환 ─────────────────────────────────────────
    if want('compat'):
        ERRS.clear()
        with sync_playwright() as pw:
            br = pw.chromium.launch(args=['--no-sandbox', '--disable-dev-shm-usage'])
            pg = br.new_page(viewport={'width': 844, 'height': 390})
            hook(pg)
            onboard(pg)
            old = pg.evaluate("""() => {
              const S = DS.game.state();
              S.squad.forEach(function (p) { delete p.career; });
              delete S.honorSeason;
              S.season = 4; S.round = 38; S.seasonOver = true;
              S.seasonReview = { season: 4, division: 2, nextDivision: 2, rank: 5, pts: 55, outcome: '잔류',
                playoff: [], promoted: [], relegated: [], champion1: '', champion2: '',
                prize: 4000, moneyEnd: S.money, tvFrom: 900, tvTo: 900,
                cup: { champion: null, mine: false, reached: 1, trophies: 0 },
                awards: { scorer: null, assist: null, mvp: null, best11: [], ourWins: [], bonus: { money: 0, fans: 0 }, pool: 0, mineCount: 0 },
                board: [], academy: null, seen: 1, awSeen: 1 };
              DS.game.save();
              return { career: typeof S.squad[0].career, honorSeason: S.honorSeason };
            }""")
            print('  compat state:', old, flush=True)
            pg.goto(BASE + 'index.html?v=%s' % VER, wait_until='load')
            pg.wait_for_timeout(2600)
            pg.evaluate("""() => { const b = document.getElementById('title-start'); if (b) { b.click(); } }""")
            pg.wait_for_timeout(1600)
            for _ in range(6):
                if not pg.evaluate("""() => { const o = document.getElementById('opening'); return !!o && getComputedStyle(o).display !== 'none' && parseFloat(getComputedStyle(o).opacity) > 0.05; }"""):
                    break
                click_text(pg, ['건너뛰기', '다음'])
                pg.wait_for_timeout(500)
            h = hud(pg)
            ck('킥오프' in h or '결산' in h or '새 시즌' in h, 'D 구세이브 로드 뒤 화면 정상', h[:100])
            pg.evaluate("""() => { try { DS.game.setTab('home'); } catch (e) {} }""")
            pg.wait_for_timeout(700)
            op2 = pg.evaluate("""() => { const b = document.querySelector('button[data-act="seasonreview"]');
              if (!b) { return false; } b.click(); return true; }""")
            pg.wait_for_timeout(900)
            mi = modal_info(pg)
            ck(op2 and mi['on'], 'D 구세이브 시즌 결산 열림', mi['title'])
            shot(pg, 'v148-10-compat-review-844x390')
            close_modal(pg)
            pg.evaluate("""() => { const b = document.querySelector('button[data-act="tab"][data-tab="squad"]'); if (b) { b.click(); } }""")
            pg.wait_for_timeout(800)
            pcard = pg.evaluate("""() => { const els = Array.from(document.querySelectorAll('[data-act="player"]')).filter(b => b.getClientRects().length);
              if (!els.length) { return false; } els[0].click(); return true; }""")
            pg.wait_for_timeout(800)
            pmi = modal_info(pg)
            ck(pcard and '커리어' in pmi['text'] and '아직 쌓인' in pmi['text'], 'D 구세이브 선수 상세 — 커리어 빈 상태 안내', '아직 쌓인' in pmi['text'])
            pg.evaluate("""() => { const c = document.querySelector('#modal .hn-empty'); if (c) { c.scrollIntoView({ block: 'center' }); } }""")
            pg.wait_for_timeout(450)
            shot(pg, 'v148-11-compat-player-844x390')
            close_modal(pg)
            pg.evaluate("""() => { const b = document.querySelector('button[data-act="tab"][data-tab="club"]'); if (b) { b.click(); } }""")
            pg.wait_for_timeout(800)
            pg.evaluate("""() => { const b = document.querySelector('button[data-hub="club:hof"]'); if (b) { b.click(); } }""")
            pg.wait_for_timeout(900)
            cab = pg.evaluate("""() => { const m = document.getElementById('modal');
              const c = (m && m.querySelector('.trophy-card')) || document.querySelector('.trophy-card');
              if (!c) { return null; }
              return Array.from(c.querySelectorAll('.tr-cell')).map(function (x) { return (x.innerText || '').replace(/\\s+/g, ' '); }); }""")
            ck(bool(cab) and len(cab) == 6, 'D 구세이브 트로피 캐비닛 6칸', cab)
            shot(pg, 'v148-12-compat-cabinet-844x390')
            ck(not ERRS, 'D 구간 콘솔 오류 0', ERRS[:3])
            br.close()

    print('\n== %d/%d PASS ==' % (sum(1 for r in RES if r[1]), len(RES)))
    if any(not r[1] for r in RES):
        print('FAILED:', [r[0] for r in RES if not r[1]])


if __name__ == '__main__':
    main()
