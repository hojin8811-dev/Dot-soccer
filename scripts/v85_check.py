#!/usr/bin/env python3
"""꼬마일레븐 FC v85 검수 — 탭 재배치.

호진님 지시: "탭에 어울리게 재배치. 전술배치나 구단유산은 다른곳으로 가야 하는거 아니야?
유저가 봤을때 어울리는 곳으로"

  ver     버전 문자열(index·sw·manifest·README·HANDOFF) + v85 구현 지점
  tabs    844×390 5개 탭: 콘솔 오류 0 · 가로 넘침 0 · 카드 0장/빈 화면 아님
  move    카드가 제자리에 있는가 (공식전에서 빠지고 S매치/마이팀/클럽에 있다)
  action  이동한 카드의 버튼 액션: 덱 편성 모달 · PvP 코드/도전 · 챌린지 매치 킥오프
  layout  844×390 · 844×340 · 780×360 · 915×412에서 탭별 가로 넘침 0 · 홈 겹침 0
  live    배포 후 라이브 md5 일치 · v85 화면 확인

사용:
  python3 scripts/v85_check.py ver tabs move action layout
  python3 scripts/v85_check.py ver live
"""
import os, sys, json, re, time, subprocess, hashlib
os.environ.setdefault('PLAYWRIGHT_BROWSERS_PATH', '/workspace/.pw-browsers')
os.environ['LD_LIBRARY_PATH'] = '/workspace/.cache/syslibs/usr/lib/x86_64-linux-gnu'
from playwright.sync_api import sync_playwright  # noqa: E402

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PORT = int(os.environ.get('PORT', '8899'))
MODES = sys.argv[1:] or ['ver', 'tabs', 'move', 'action', 'layout']
LIVE = 'live' in MODES
SHOT = os.path.join(REPO, 'preview/v85')
os.makedirs(SHOT, exist_ok=True)
Q = '?v=85&b=88'
BASE = 'https://hojin8811-dev.github.io/Dot-soccer/' if LIVE else 'http://127.0.0.1:%d/' % PORT
RES, ERRS = [], []
TABS = ['home', 'smatch', 'squad', 'club', 'shop']


def chk(ok, msg, extra=''):
    RES.append((bool(ok), msg, str(extra)))
    print(('PASS ' if ok else 'FAIL ') + msg + (('  [' + str(extra)[:300] + ']') if extra != '' else ''), flush=True)


def md5(rel):
    return hashlib.md5(open(os.path.join(REPO, rel), 'rb').read()).hexdigest()


def hook(pg):
    def _con(m):
        if m.type != 'error':
            return
        t = m.text[:200]
        if 'Failed to load resource' in t and '404' in t:
            return                      # 전신 초상화 미배포(기존) — 응답 훅에서 URL로 걸러낸다
        ERRS.append('console: ' + t)
    pg.on('console', _con)
    pg.on('pageerror', lambda e: ERRS.append('pageerror: ' + str(e)[:240]))

    def _resp(r):
        # assets/portraits/pNNN.png(전신)는 이 빌드에 배포되지 않는다(두상만). 기존 동작이므로 오류 집계에서 뺀다.
        if r.status >= 400 and not re.search(r'/assets/portraits/p\d+\.png$', r.url):
            ERRS.append('http%d %s' % (r.status, r.url))
    pg.on('response', _resp)


def boot(pg, w=844, h=390, fresh=True):
    pg.set_viewport_size({'width': w, 'height': h})
    pg.goto(BASE + Q + '&notitle=1', wait_until='load')
    pg.wait_for_timeout(1500 if not LIVE else 2800)
    if fresh:
        pg.evaluate("""() => { localStorage.clear(); DS.game.defaultState();
            const S = DS.game.state(); S.tut = {done:true, step:0, runs:1};
            DS.game.save(); DS.game.renderAll(); DS.game.closeModal(); }""")
        pg.wait_for_timeout(300)


def go_tab(pg, tab, sub=None):
    pg.evaluate("(t) => document.querySelector('[data-act=tab][data-tab=' + t + ']').click()", tab)
    pg.wait_for_timeout(420)
    if sub:
        pg.evaluate("(s) => DS.game.viewClub(s)", sub)
        pg.wait_for_timeout(380)


# ─────────────────────────── ver ───────────────────────────
def check_ver():
    print('\n== ver: 버전 문자열 ==', flush=True)
    ih = open(os.path.join(REPO, 'index.html'), encoding='utf-8').read()
    sw = open(os.path.join(REPO, 'sw.js'), encoding='utf-8').read()
    mf = open(os.path.join(REPO, 'manifest.webmanifest'), encoding='utf-8').read()
    rd = open(os.path.join(REPO, 'README.md'), encoding='utf-8').read()
    hd = open(os.path.join(REPO, 'HANDOFF.md'), encoding='utf-8').read()
    g = open(os.path.join(REPO, 'js/game.js'), encoding='utf-8').read()
    chk(ih.count('v=85&b=88') >= 10, 'index.html 캐시 버스터 v=85&b=88', ih.count('v=85&b=88'))
    chk('v=84&b=87' not in ih and 'v=84&b=87' not in sw and 'v=84&b=87' not in mf, 'v=84&b=87 잔재 0',
        (ih.count('v=84&b=87'), sw.count('v=84&b=87'), mf.count('v=84&b=87')))
    chk('dot-soccer-v85' in sw, 'sw 캐시 이름 v85', re.findall(r'dot-soccer-v[\w-]+', sw)[:1])
    chk('index.html?v=85&b=88' in mf, 'manifest start_url v85', re.findall(r'index\.html\?[^"]+', mf)[:1])
    chk('v85' in ih.split('<title>')[1].split('</title>')[0], 'index.html 제목 v85',
        ih.split('<title>')[1].split('</title>')[0][:90])
    chk('v85' in hd[:1600], 'HANDOFF 상단 기준 v85', hd.split('\n')[2][:90])
    chk('v85' in rd[:2500], 'README 최신 항목 v85', rd[:100].replace('\n', ' ')[:90])
    for k in ['deckCardHTML', 'challengeCardHTML', "n: '유산 · 기록'"]:
        chk(k in g, 'game.js v85 구현: ' + k, g.count(k))
    chk('lgCwcHTML() +' in g and 'lgCycleHTML() +' in g, 'v85 클럽 기록에 월드컵·사이클 카드 연결',
        (g.count('lgCwcHTML() +'), g.count('lgCycleHTML() +')))
    # 홈에는 다시 들어가지 않았는지(문자열 수준)
    home = g[g.index('function renderHome()'):g.index('function momentumHint()')]
    for k in ['deckHTML', 'lgCwcHTML()', 'lgRuleHTML()', 'lgCycleHTML()', 'pvpmycode', 'act="challenge"']:
        chk(k not in home, 'renderHome 에서 제거: ' + k, home.count(k))


# ─────────────────────────── tabs ───────────────────────────
def check_tabs(pg):
    print('\n== tabs: 844×390 다섯 탭 — 오류 0 · 넘침 0 ==', flush=True)
    boot(pg)
    for t in TABS:
        go_tab(pg, t)
        m = pg.evaluate("""() => {
          const sc = document.querySelector('.screen.on');
          const main = document.getElementById('main');
          const cards = sc ? sc.querySelectorAll('.card, .lm-item, .lb-tile, .lb-hero, .mgr-wrap, .sq, .club-sub').length : 0;
          const wide = [];
          if (sc) {
            sc.querySelectorAll('*').forEach(e => {
              if (e.scrollWidth > e.clientWidth + 2 && e.clientWidth > 0) {
                const cs = getComputedStyle(e);
                if (cs.overflowX === 'visible' && e.scrollWidth - e.clientWidth > 2) {
                  wide.push((e.className || e.tagName) + ':' + (e.scrollWidth - e.clientWidth));
                }
              }
            });
          }
          return { cards: cards, scrollW: main ? main.scrollWidth : -1, clientW: main ? main.clientWidth : -1,
                   wide: wide.slice(0, 4), text: (sc ? sc.innerText : '').slice(0, 60) };
        }""")
        chk(m['cards'] > 0, '%s 탭 카드가 그려진다' % t, m['cards'])
        chk(m['scrollW'] <= m['clientW'] + 1, '%s 탭 가로 넘침 0' % t, '%s/%s' % (m['scrollW'], m['clientW']))
        pg.screenshot(path=os.path.join(SHOT, 'v85-tab-%s.png' % t))
        print('  SHOT preview/v85/v85-tab-%s.png' % t, flush=True)


# ─────────────────────────── move ───────────────────────────
def check_move(pg):
    print('\n== move: 카드가 어울리는 탭에 있는가 ==', flush=True)
    boot(pg)
    # ① 공식전 — 매치데이·대회 정보만
    go_tab(pg, 'home')
    h = pg.evaluate("""() => {
      const s = document.getElementById('screen-home');
      const tx = s.innerText;
      return {
        deck: s.querySelectorAll('.deckgrid, .deckcard, .sq-deck').length,
        challenge: s.querySelectorAll('[data-act=challenge]').length,
        pvp: s.querySelectorAll('[data-act=pvpmycode], [data-act=pvpenter]').length,
        lm: (s.querySelector('.lm-head span') || {}).innerText || '',
        keep: ['다음 경기', '리그 순위', '시즌 기록', 'FA컵', '대륙 챔피언스', '상대 스카우팅', '시즌 통합 일정'].filter(k => tx.indexOf(k) < 0),
        gone: ['세계 클럽 월드컵', '구단 유산', '리그 생태계', '특수 룰 시즌', '챌린지 매치', '유저 대전'].filter(k => tx.indexOf(k) >= 0),
        tiles: s.querySelectorAll('.lb-tile').length,
        hero: s.querySelectorAll('.lb-hero').length
      };
    }""")
    chk(h['deck'] == 0, '공식전: 전술 카드 덱 카드 없음', h['deck'])
    chk(h['challenge'] == 0, '공식전: 챌린지 매치 버튼 없음', h['challenge'])
    chk(h['pvp'] == 0, '공식전: 유저 대전 버튼 없음', h['pvp'])
    chk(h['lm'] == '순위표 · 컵대회 · 일정 · 시즌 기록', '공식전 lm-head 설명이 실제 내용과 일치', h['lm'])
    chk(not h['keep'], '공식전: 매치데이·대회 카드 유지', h['keep'])
    chk(not h['gone'], '공식전: 옮긴 카드 문구 없음', h['gone'])
    chk(h['hero'] == 1 and h['tiles'] == 4, '공식전: 다음 경기 히어로 + 바로가기 타일 4', (h['hero'], h['tiles']))

    # ② S매치 — 스페셜·대전
    go_tab(pg, 'smatch')
    sm = pg.evaluate("""() => {
      const s = document.getElementById('screen-smatch'); const tx = s.innerText;
      return { challenge: s.querySelectorAll('[data-act=challenge]').length,
               pvp: s.querySelectorAll('[data-act=pvpmycode]').length,
               pvpenter: s.querySelectorAll('[data-act=pvpenter]').length,
               group: tx.indexOf('챌린지 · 유저 대전') >= 0,
               keep: ['테마 챌린지', '챌린지 타워', '연습 경기', 'S매치 스페셜'].filter(k => tx.indexOf(k) < 0) };
    }""")
    chk(sm['challenge'] == 1, 'S매치: 챌린지 매치 카드 1개', sm['challenge'])
    chk(sm['pvp'] == 1 and sm['pvpenter'] == 1, 'S매치: 유저 대전(코드 복사·도전)', (sm['pvp'], sm['pvpenter']))
    chk(sm['group'], 'S매치: 챌린지 · 유저 대전 묶음 머리', sm['group'])
    chk(not sm['keep'], 'S매치: 기존 스페셜 카드 유지', sm['keep'])

    # ③ 마이팀 — 전술 카드 덱
    go_tab(pg, 'squad')
    sq = pg.evaluate("""() => {
      const s = document.getElementById('screen-squad'); const d = s.querySelector('.sq-deck');
      return { deck: !!d, cards: d ? d.querySelectorAll('.deckcard').length : 0,
               btn: d ? !!d.querySelector('[data-act=deck]') : false,
               visible: d ? (d.getBoundingClientRect().height > 40) : false,
               aside: s.querySelectorAll('.sq-right > *').length,
               keep: ['포메이션', '커스텀 전술 지시', '라커룸 성향', '벤치'].filter(k => s.innerText.indexOf(k) < 0) };
    }""")
    chk(sq['deck'] and sq['visible'], '마이팀: 전술 카드 덱 카드 표시', (sq['deck'], sq['visible']))
    chk(sq['cards'] == 6, '마이팀: 덱 카드 6장', sq['cards'])
    chk(sq['btn'], '마이팀: 덱 편성 버튼', sq['btn'])
    chk(not sq['keep'], '마이팀: 기존 전술·라인업 카드 유지', sq['keep'])

    # ④ 클럽 — 구단 / 유소년 / 유산·기록
    go_tab(pg, 'club', 'team')
    c1 = pg.evaluate("""() => { const s = document.getElementById('screen-club'); const tx = s.innerText;
      return { subs: [...s.querySelectorAll('.club-sub button')].map(b => b.innerText.trim()),
               keep: ['라커룸 분위기', '팀 컨디션', '1군 선수단', '특훈 콤보', '롤 진화', '감독실', '스폰서', '전술 연구소'].filter(k => tx.indexOf(k) < 0) }; }""")
    chk(c1['subs'] == ['🏟 구단', '🌱 유소년', '🏆 유산 · 기록'], '클럽: 서브탭 이름 (구단·유소년·유산·기록)', c1['subs'])
    chk(not c1['keep'], '클럽>구단: 기존 육성·운영 카드 유지', c1['keep'])
    go_tab(pg, 'club', 'youth')
    c2 = pg.evaluate("""() => { const tx = document.getElementById('screen-club').innerText;
      return ['아카데미', 'U-18', '멘토링', '오디션', '2군'].filter(k => tx.indexOf(k) < 0); }""")
    chk(not c2, '클럽>유소년: 아카데미·U-18·2군·멘토링·오디션 유지', c2)
    go_tab(pg, 'club', 'record')
    c3 = pg.evaluate("""() => { const s = document.getElementById('screen-club'); const tx = s.innerText;
      return { legacy: ['구단 유산', '세계 클럽 월드컵'].filter(k => tx.indexOf(k) < 0),
               keep: ['구단 명성', '보드진', '100시즌 기록실', '통산 기록', '트로피', '명예의 전당', '구단 스태프', '세대교체', '구단 꾸미기'].filter(k => tx.indexOf(k) < 0),
               cards: s.querySelectorAll(':scope > .card').length }; }""")
    chk(not c3['legacy'], '클럽>유산·기록: 공식전에서 옮긴 구단 유산·세계 클럽 월드컵', c3['legacy'])
    chk(not c3['keep'], '클럽>유산·기록: 기존 기록 카드 유지', c3['keep'])
    print('  클럽>기록 카드 %d장' % c3['cards'], flush=True)

    # ⑤ 이적시장 — 현행 유지
    go_tab(pg, 'shop')
    sh = pg.evaluate("""() => { const s = document.getElementById('screen-shop');
      return { sign: s.querySelectorAll('[data-act=sign]').length, mk: s.querySelectorAll('.mkt').length }; }""")
    chk(sh['mk'] > 0 and sh['sign'] > 0, '이적시장: 매물·영입 버튼 유지', sh)


# ─────────────────────────── action ───────────────────────────
def check_action(pg):
    print('\n== action: 이동한 카드의 버튼이 새 탭에서 동작 ==', flush=True)
    boot(pg)
    # 공식전 바로가기 타일(lobbygo) — 탭 이동이 그대로 동작
    go_tab(pg, 'home')
    t1 = pg.evaluate("""() => { document.querySelector('#screen-home .lb-tile.t-squad').click();
      return document.querySelector('[data-act=tab].on span').innerText; }""")
    pg.wait_for_timeout(400)
    chk(t1 == '마이팀', '공식전 타일 [나의 팀 · 전술] → 마이팀 이동', t1)
    go_tab(pg, 'home')
    t2 = pg.evaluate("""() => { document.querySelector('#screen-home .lb-tile.t-record').click();
      return document.querySelector('[data-act=tab].on span').innerText; }""")
    pg.wait_for_timeout(450)
    t2sub = pg.evaluate("() => { const b = document.querySelector('.club-sub button.on'); return b ? b.innerText.trim() : ''; }")
    chk(t2 == '클럽' and t2sub.find('유산') >= 0, '공식전 타일 [명예의 전당 · 기록] → 클럽>유산·기록', (t2, t2sub))

    # 마이팀 — 덱 편성 모달
    go_tab(pg, 'squad')
    d = pg.evaluate("""() => { const b = document.querySelector('#screen-squad [data-act=deck]');
      if (!b) return { err: 'no button' }; b.click(); return { ok: true }; }""")
    pg.wait_for_timeout(350)
    dk = pg.evaluate("""() => { const m = document.getElementById('modal');
      return { txt: (m.innerText || '').slice(0, 40), on: m.className || '', cards: m.querySelectorAll('.deckrow, .deckcard').length }; }""")
    chk('전술 카드 덱' in dk['txt'], '마이팀 [전술 카드] → 덱 편성 모달', dk['txt'].replace('\n', ' '))
    pg.screenshot(path=os.path.join(SHOT, 'v85-deck-modal.png'))
    pg.evaluate("() => DS.game.closeModal()")
    pg.wait_for_timeout(250)

    # S매치 — 내 구단 코드 / 상대 코드로 도전 / 챌린지 매치
    go_tab(pg, 'smatch')
    pg.evaluate("() => document.querySelector('#screen-smatch [data-act=pvpmycode]').click()")
    pg.wait_for_timeout(400)
    p1 = pg.evaluate("""() => { const m = document.getElementById('modal'); return (m.innerText || '').slice(0, 40); }""")
    chk('내 구단 코드' in p1, 'S매치 [내 구단 코드] → 코드 모달', p1.replace('\n', ' '))
    pg.screenshot(path=os.path.join(SHOT, 'v85-pvp-code.png'))
    pg.evaluate("() => DS.game.closeModal()")
    pg.wait_for_timeout(250)
    pg.evaluate("() => document.querySelector('#screen-smatch [data-act=pvpenter]').click()")
    pg.wait_for_timeout(400)
    p2 = pg.evaluate("""() => { const m = document.getElementById('modal'); return (m.innerText || '').slice(0, 60); }""")
    chk(bool(p2.strip()), 'S매치 [상대 코드로 도전] → 도전 모달', p2.replace('\n', ' '))
    pg.evaluate("() => DS.game.closeModal()")
    pg.wait_for_timeout(250)

    before = pg.evaluate("() => ({ left: DS.game.state().challengeLeft, run: !!DS.Match.running })")
    pg.evaluate("() => document.querySelector('#screen-smatch [data-act=challenge]').click()")
    pg.wait_for_timeout(2600)
    after = pg.evaluate("""() => ({ run: !!DS.Match.running, left: DS.game.state().challengeLeft,
        screen: (document.getElementById('screen-match').className || '') })""")
    chk(after['run'], 'S매치 [챌린지 매치 도전] → 경기 시작', after)
    pg.screenshot(path=os.path.join(SHOT, 'v85-challenge-start.png'))
    pg.evaluate("() => { try { DS.Match.stop(); } catch (e) {} }")
    pg.wait_for_timeout(600)
    pg.evaluate("() => { const S = DS.game.state(); S.challengeLeft = 1; DS.game.save(); DS.game.renderAll(); }")
    pg.wait_for_timeout(300)

    # 클럽>유산·기록 — 옮긴 카드 안의 버튼 (100시즌 기록실 · 룰 보기 · 대진표)
    go_tab(pg, 'home')
    pg.evaluate("() => { document.getElementById('main').scrollTop = 0; }")
    go_tab(pg, 'club', 'record')
    lg = pg.evaluate("""() => { const s = document.getElementById('screen-club');
      const b = s.querySelector('[data-act=lgrecord]'); if (!b) return { err: 'none' };
      b.click();
      const sub = document.querySelector('.club-sub button.on');
      return { ok: true, sub: sub ? sub.innerText.trim() : '', has: document.getElementById('screen-club').innerText.indexOf('100시즌 기록실') >= 0 }; }""")
    pg.wait_for_timeout(350)
    chk(lg.get('has') and lg.get('sub', '').find('유산') >= 0,
        '클럽>유산·기록 [100시즌 기록실] 동작(기록 탭 유지)', lg)
    pg.evaluate("() => DS.game.closeModal()")
    pg.wait_for_timeout(200)


# ─────────────────────────── layout ───────────────────────────
def check_layout(pg):
    print('\n== layout: 해상도별 가로 넘침·홈 겹침 0 ==', flush=True)
    for (w, h) in [(844, 390), (844, 340), (780, 360), (915, 412)]:
        boot(pg, w, h)
        tag = '%dx%d' % (w, h)
        worst = []
        for t in TABS:
            go_tab(pg, t)
            m = pg.evaluate("""() => {
              const sc = document.querySelector('.screen.on'), main = document.getElementById('main');
              return { main: main.scrollWidth - main.clientWidth,
                       screen: sc ? sc.scrollWidth - sc.clientWidth : 0,
                       tall: sc ? sc.getBoundingClientRect().height : 0 };
            }""")
            worst.append((t, m['main'], m['screen']))
            if t == 'home':
                pg.screenshot(path=os.path.join(SHOT, 'v85-home-%s.png' % tag))
        chk(all(x[1] <= 1 and x[2] <= 1 for x in worst), '%s 다섯 탭 가로 넘침 0' % tag, worst)
        go_tab(pg, 'home')
        pg.evaluate("() => { document.getElementById('main').scrollTop = 0; }")
        pg.wait_for_timeout(250)
        # 홈 '다음 경기' 카드 — 텍스트 줄 겹침/잘림 (v84 layout 검사 계승)
        lm = pg.evaluate("""() => {
          const R = e => { const b = e.getBoundingClientRect(); return { x: b.x, y: b.y, w: b.width, b: b.bottom }; };
          const copy = document.querySelector('.lb-hero-copy');
          if (!copy) return { missing: true };
          const kids = [...copy.children].filter(e => getComputedStyle(e).display !== 'none').map(e => ({ cls: e.className, r: R(e) }));
          const ov = [];
          for (let i = 0; i < kids.length; i++) for (let j = i + 1; j < kids.length; j++) {
            const a = kids[i].r, b = kids[j].r;
            if (Math.min(a.x + a.w, b.x + b.w) - Math.max(a.x, b.x) > 0.5 &&
                Math.min(a.b, b.b) - Math.max(a.y, b.y) > 0.5) ov.push([kids[i].cls, kids[j].cls]);
          }
          const cb = copy.getBoundingClientRect();
          const out = kids.filter(k => k.r.b > cb.bottom + 0.5 || k.r.y < cb.y - 0.5).map(k => k.cls);
          return { ov: ov, out: out, scrollH: copy.scrollHeight, clientH: copy.clientHeight };
        }""")
        if lm.get('missing'):
            chk(False, '%s 홈 다음 경기 카드 존재' % tag, lm)
        else:
            chk(not lm['ov'] and not lm['out'], '%s 홈 다음 경기 카드 겹침·잘림 0' % tag, (lm['ov'], lm['out']))
            chk(lm['clientH'] > 60 and lm['scrollH'] <= lm['clientH'] + 1, '%s 홈 카드 내용이 높이 안에' % tag,
                '%s/%s' % (lm['scrollH'], lm['clientH']))
    boot(pg)


# ─────────────────────────── live ───────────────────────────
def check_live(pg):
    print('\n== live: 배포 확인 ==', flush=True)
    import urllib.request
    base = 'https://hojin8811-dev.github.io/Dot-soccer/'
    for rel in ['js/game.js', 'css/style.css', 'index.html', 'sw.js', 'manifest.webmanifest']:
        loc = md5(rel)
        try:
            remote = hashlib.md5(urllib.request.urlopen(base + rel + '?cb=' + str(int(time.time())), timeout=25).read()).hexdigest()
        except Exception as e:
            remote = 'ERR ' + str(e)[:60]
        chk(loc == remote, '라이브 md5 일치 ' + rel, loc[:8] + ' vs ' + str(remote)[:8])
    pg.goto(BASE + Q + '&notitle=1', wait_until='load')
    pg.wait_for_timeout(2800)
    v = pg.evaluate("""() => {
      localStorage.clear(); DS.game.defaultState();
      const S = DS.game.state(); S.tut = {done:true, step:0, runs:1};
      DS.game.save(); DS.game.renderAll(); DS.game.closeModal();
      const home = document.getElementById('screen-home').innerText;
      DS.game.viewClub('record');
      const rec = document.getElementById('screen-club').innerText;
      return { title: document.title.slice(0, 26),
               q: (document.querySelector('link[rel=stylesheet]') || {}).href || '',
               homeDeck: document.querySelectorAll('#screen-home .deckgrid').length,
               homeChallenge: document.querySelectorAll('#screen-home [data-act=challenge]').length,
               recLegacy: ['구단 유산', '세계 클럽 월드컵'].filter(k => rec.indexOf(k) < 0) };
    }""")
    chk('v=85&b=88' in v['q'], '라이브 캐시 버스터 v=85&b=88', v['q'][-30:])
    chk(v['title'].find('v85') >= 0, '라이브 제목 v85', v['title'])
    chk(v['homeDeck'] == 0 and v['homeChallenge'] == 0, '라이브 공식전에서 덱·챌린지 카드 제거', v)
    chk(not v['recLegacy'], '라이브 클럽>유산·기록에 구단 유산·월드컵', v['recLegacy'])
    pg.screenshot(path=os.path.join(SHOT, 'v85-live-home.png'))


def main():
    srv = None
    if not LIVE:
        srv = subprocess.Popen([sys.executable, '-m', 'http.server', str(PORT), '--bind', '127.0.0.1'],
                               cwd=REPO, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        time.sleep(1.0)
    try:
        if 'ver' in MODES:
            check_ver()
        with sync_playwright() as p:
            br = p.chromium.launch()
            pg = br.new_page(viewport={'width': 844, 'height': 390}, device_scale_factor=2,
                             is_mobile=True, has_touch=True)
            hook(pg)
            for mode, fn in (('tabs', check_tabs), ('move', check_move), ('action', check_action),
                             ('layout', check_layout), ('live', check_live)):
                if mode in MODES:
                    fn(pg)
            br.close()
    finally:
        if srv:
            srv.terminate()
    if not LIVE:
        print('\n== 오류 로그 ==', flush=True)
        chk(len(ERRS) == 0, '콘솔/페이지/HTTP 오류 0', ERRS[:5])
    fails = [r for r in RES if not r[0]]
    print('\n===== v85 CHECK: %d/%d PASS =====' % (len(RES) - len(fails), len(RES)), flush=True)
    if fails:
        for f in fails:
            print('  FAIL:', f[1], '|', f[2][:250])
        sys.exit(1)


if __name__ == '__main__':
    main()
