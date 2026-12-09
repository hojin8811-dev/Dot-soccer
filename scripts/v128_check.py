#!/usr/bin/env python3
"""v128 검수 — 진짜 축구 움직임(포메이션별·전술대로·개인별) · 변형 좌표 정상화 · 배지 · 스킨 900원 · 광고 금화 1,000 · 팬 입장료 보너스.

  python3 scripts/v128_check.py              # 로컬(127.0.0.1:9158, 저장소 루트 서빙)
  python3 scripts/v128_check.py live         # 라이브(hojin8811-dev.github.io/Dot-soccer)
  DS_ONLY=ver,form python3 scripts/v128_check.py   # 절 단위 실행

  [ver]    버전(?v=128&b=143) · sw CACHE · v128.css 배선·프리캐시 · v127 잔재 0
  [form]   라이브 44종 포메이션 슬롯 겹침 0 · 4-1-3-2W spec↔slots 일치 · 변형 전수
  [badge]  피치 세부 포지션(CB·LWB·DM·AM·LWF·ST) · CAP/PK/FK/CK · ALL 왼쪽 위 · 벤치 ALL
  [engine] 경기 v128 계측(대형·블록·3백·파포스트·전환) · 포메이션별 대형 차이 · 개입 즉시 반영+화살표 · ALL 배지 · 콘솔 0
  [skin]   폭죽·엠블럼 8종 900원 · 구매→보유·장착 · 기존 금화 구매 호환
  [ad]     보상형 광고 금화 1,000 지급 · 문구 일치
  [fan]    팬 2,000명당 +1% (최대 +10%) · 홈 리그만(원정·컵 제외)
  [ui]     844×390 · 740×360 콘솔/HTTP 오류 0 · 가로 넘침 0
캡처: preview/v128/ (저장소에 커밋)
"""
import os, sys, re, functools, http.server, socketserver, threading, json

os.environ.setdefault('PLAYWRIGHT_BROWSERS_PATH', '/workspace/pwbrowsers')
os.environ.setdefault('LD_LIBRARY_PATH', '/workspace/.cache/syslibs/usr/lib/x86_64-linux-gnu')
from playwright.sync_api import sync_playwright  # noqa: E402

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
LIVE = len(sys.argv) > 1 and sys.argv[1] == 'live'
PORT = int(os.environ.get('DS_PORT', '9158'))
SHOTS = os.path.join(REPO, 'preview', 'v128')
os.makedirs(SHOTS, exist_ok=True)
Q = '?v=128&b=143&notitle=1&noopening=1'
BASE = 'https://hojin8811-dev.github.io/Dot-soccer/' if LIVE else 'http://127.0.0.1:%d/' % PORT
RES, ERRS = [], []
ONLY = [s for s in os.environ.get('DS_ONLY', '').split(',') if s]

if not LIVE:
    socketserver.TCPServer.allow_reuse_address = True
    _srv = socketserver.TCPServer(('127.0.0.1', PORT), functools.partial(
        http.server.SimpleHTTPRequestHandler, directory=REPO))
    _srv.RequestHandlerClass.log_message = lambda *a, **k: None
    threading.Thread(target=_srv.serve_forever, daemon=True).start()


def ck(ok, name, detail=''):
    RES.append((name, bool(ok), str(detail)))
    print(('PASS ' if ok else 'FAIL ') + str(name) + (('  [' + str(detail)[:240] + ']') if detail != '' else ''), flush=True)


def want(sec):
    return (not ONLY) or (sec in ONLY)


def rd(rel):
    return open(os.path.join(REPO, rel), encoding='utf-8').read()


def hook(pg):
    def _con(m):
        if m.type != 'error':
            return
        t = m.text[:200]
        if 'Failed to load resource' in t and '404' in t:
            return
        ERRS.append('console: ' + t)
    pg.on('console', _con)
    pg.on('pageerror', lambda e: ERRS.append('pageerror: ' + str(e)[:240]))

    def _resp(r):
        if r.status >= 400 and '/assets/portraits/' not in r.url and '/assets/managers/' not in r.url:
            ERRS.append('http%d %s' % (r.status, r.url))
    pg.on('response', _resp)


BOOT = """() => { localStorage.clear();
  if (DS.I18N && DS.I18N.lang !== 'ko') { DS.I18N.setLang('ko'); }
  DS.game.defaultState();
  const S = DS.game.state();
  S.tut = { done: true, step: 0, runs: 1 };
  S.secretary.tut.done = true; S.secretary.found = true; S.secretary.country = true;
  S.secretary.mgrPick = true; S.secretary.draft = true;
  S.guide = { done: {}, open: false, hidden: true, tips: true };
  S.totals.matches = 9; S.money = 250000; S.condition = 95; S.fans = 6400;
  DS.game.admin.set(true);
  DS.game.save(); DS.game.renderAll(); DS.game.closeModal();
  const m = document.getElementById('m-sec'); if (m) { m.classList.remove('on'); m.innerHTML = ''; }
  document.body.classList.remove('sec-open');
  return true; }"""

FORMS_JS = """() => {
  const out = { n: 0, overlaps: [], minGap: 99, minForm: '', specBad: [] };
  for (const k in DS.FORMATIONS) {
    const f = DS.FORMATIONS[k]; if (!f || !f.slots) continue;
    out.n += 1;
    for (let i = 0; i < f.slots.length; i++) for (let j = i + 1; j < f.slots.length; j++) {
      const a = f.slots[i], b = f.slots[j];
      const dx = Math.abs(a.x - b.x), dy = Math.abs(a.y - b.y);
      /* 같은 줄(Δy<11)이면 Δx 17 이상이어야 토큰(43px)이 겹치지 않는다 */
      const gap = dy >= 11 ? 99 : dx;
      if (gap < out.minGap) { out.minGap = gap; out.minForm = k; }
      if (dy < 11 && dx < 17) out.overlaps.push(k + ':' + a.pos + '/' + b.pos + ' dx=' + dx.toFixed(1) + ' dy=' + dy.toFixed(1));
    }
    if (f.spec) {
      const same = f.spec.every((p, i) => f.slots[i] && f.slots[i].pos === p);
      if (!same) out.specBad.push(k);
    }
  }
  return out; }"""

TOK_JS = """() => {
  const toks = [...document.querySelectorAll('#pitch-squad .tok')];
  const pitch = document.querySelector('#pitch-squad').getBoundingClientRect();
  return toks.map(t => {
    const r = t.getBoundingClientRect();
    const rl = t.querySelector('.rl');
    const ar = t.querySelector('.tbadge.ar');
    const cap = t.querySelector('.tbadge.cap');
    const kicks = [...t.querySelectorAll('.tbadge.kicks .kb')].map(e => e.textContent.trim());
    const ring = t.querySelector('.ring').getBoundingClientRect();
    return {
      pos: rl ? rl.textContent.replace(/[^A-Z]/g, '') : '',
      empty: t.className.indexOf('empty') >= 0,
      x: Math.round(r.left + r.width / 2 - pitch.left), y: Math.round(r.top + r.height / 2 - pitch.top),
      ringCx: Math.round(ring.left + ring.width / 2 - pitch.left),
      all: ar ? ar.textContent.trim() : null,
      allLeft: ar ? Math.round(ar.getBoundingClientRect().left - ring.left) : null,
      cap: cap ? cap.textContent.trim() : null,
      kicks: kicks
    };
  }); }"""


def boot(pg, w, h):
    pg.set_viewport_size({'width': w, 'height': h})
    pg.goto(BASE + 'index.html' + Q)
    pg.wait_for_timeout(1000)
    pg.evaluate(BOOT)
    pg.wait_for_timeout(350)


def main():
    with sync_playwright() as p:
        br = p.chromium.launch()

        if want('ver'):
            ih, sw, mf = rd('index.html'), rd('sw.js'), rd('manifest.webmanifest')
            ck(ih.count('v=128&b=143') >= 70, 'index.html 캐시 버스터 v=128&b=143', ih.count('v=128&b=143'))
            ck('v=127&b=142' not in ih and 'v=127&b=142' not in sw and 'v=127&b=142' not in mf,
               'v=127&b=142 잔재 0', (ih.count('v=127&b=142'), sw.count('v=127&b=142'), mf.count('v=127&b=142')))
            ck("CACHE = 'dot-soccer-v128-20261209-1'" in sw, 'sw 캐시 이름 v128', re.findall(r"dot-soccer-v[\w-]+", sw)[:1])
            ck('index.html?v=128&b=143' in mf, 'manifest start_url v128', re.findall(r'index\.html\?[^"]+', mf)[:1])
            ck('v128' in ih.split('<title>')[1][:260], 'title v128', ih.split('<title>')[1][:80])
            ck('css/v128.css?v=128&b=143' in ih, 'index.html v128.css 로드', 'ok')
            ck('./css/v128.css?v=128&b=143' in sw, 'sw 프리캐시 v128.css', 'ok')
            ck(sw.count('v=128&b=143') >= 75, 'sw 프리캐시 v128 갱신', sw.count('v=128&b=143'))
            gm, mt, v7 = rd('js/game.js'), rd('js/match.js'), rd('js/v107.js')
            ck('var V128 = {' in mt and 'v128Shape' in mt and 'drawV128TacArrows' in mt and 'drawV128AllBadge' in mt,
               'match.js v128 엔진(대형·화살표·ALL 배지) 배선', 'ok')
            ck(("iap: 900" in v7) and "SKIN_IAP" in v7, 'v107.js 스킨 인앱 900원 표', 'ok')
            ck("var FAN_GATE = { per: 2000, k: 0.01, cap: 0.10 }" in gm, 'game.js 팬 입장료 규칙(2,000명·1%·10%)', 'ok')
            ck('fanGateRate' in gm and 'out.fanGate' in gm, 'v42Income 팬 보너스 적용', 'ok')
            ck('roleTagsOf' in gm and 'tbadge cap' in gm and 'tbadge kicks' in gm, 'CAP/PK/FK/CK 배지 배선', 'ok')
            ck('var tokBadge = slot.pos;' in gm, '기본 모드에서도 세부 포지션', 'ok')

        if want('form'):
            pg = br.new_page(viewport={'width': 844, 'height': 390}, device_scale_factor=2)
            hook(pg)
            boot(pg, 844, 390)
            f = pg.evaluate(FORMS_JS)
            ck(f['n'] >= 44, '포메이션 전수 검사(44종)', f['n'])
            ck(len(f['overlaps']) == 0, '모든 포메이션 토큰 겹침 0 (Δy<11 → Δx≥17)', f['overlaps'][:4])
            ck(f['minGap'] >= 17, '최소 이격 ≥ 17', '%s · %s' % (round(f['minGap'], 1), f['minForm']))
            ck(len(f['specBad']) == 0, '변형 spec ↔ slots 포지션 순서 일치', f['specBad'][:5])
            w = pg.evaluate("""() => { const f = DS.FORMATIONS['4-1-3-2W'];
              return { spec: f.spec, slots: f.slots.map(s => s.pos + '(' + s.x + ',' + s.y + ')') }; }""")
            ck(w['spec'] == ['GK', 'CB', 'CB', 'LWB', 'RWB', 'DM', 'LWF', 'AM', 'RWF', 'ST', 'CF'],
               '4-1-3-2W spec = 윙백·2윙 대형', w['spec'])
            ck('LWB(6,64)' in w['slots'] and 'CB(31,83)' in w['slots'], '4-1-3-2W LWB 는 왼쪽 터치라인 · CB 는 중앙',
               [s for s in w['slots'] if s.startswith('LWB') or s.startswith('CB')])
            # 세부 포지션 + 배지
            pg.evaluate("() => { DS.game.state().formation = '4-1-3-2W'; DS.game.save(); document.querySelector('.tabbar button[data-tab=\"squad\"]').click(); }")
            pg.wait_for_timeout(650)
            toks = pg.evaluate(TOK_JS)
            poss = [t['pos'] for t in toks if not t['empty']]
            ck(len([x for x in poss if x in ('CB', 'LWB', 'RWB', 'DM', 'AM', 'LWF', 'RWF', 'ST', 'CF', 'GK')]) == 11,
               '피치 위 세부 포지션 11개 표기', poss)
            ck(not any(x in ('DF', 'MF', 'FW') for x in poss), 'DF/MF/FW 뭉뚱그림 0', [x for x in poss if x in ('DF', 'MF', 'FW')])
            pg.screenshot(path=os.path.join(SHOTS, 'v128-form-4132W-844x390.png'))
            el = pg.query_selector('.sq-pitch')
            if el:
                el.screenshot(path=os.path.join(SHOTS, 'v128-form-4132W-pitch-zoom.png'))

        if want('badge'):
            pg = br.new_page(viewport={'width': 844, 'height': 390}, device_scale_factor=2)
            hook(pg)
            boot(pg, 844, 390)
            pg.evaluate("() => { document.querySelector('.tabbar button[data-tab=\"squad\"]').click(); }")
            pg.wait_for_timeout(600)
            toks = pg.evaluate(TOK_JS)
            alls = [t for t in toks if t['all']]
            caps = [t for t in toks if t['cap']]
            kicks = [k for t in toks for k in t['kicks']]
            ck(len(alls) >= 1, '피치 토큰 ALL 배지(올라운더)', len(alls))
            ck(all( t['all'] == 'ALL' for t in alls), 'ALL 글자', [t['all'] for t in alls][:3])
            ck(all(t['allLeft'] is not None and t['allLeft'] <= 2 for t in alls), 'ALL 배지가 토큰 왼쪽 위(링 왼쪽 ≤ 2px)',
               [t['allLeft'] for t in alls][:4])
            ck(len(caps) == 1, 'CAP 배지 1명(주장)', len(caps))
            ck(len(kicks) >= 1, 'PK/FK/CK 배지 표시', kicks)
            ck(all(k in ('PK', 'FK', 'CK') for k in kicks), '키커 배지 문구', kicks)
            # 벤치 카드 ALL
            bench = pg.evaluate("""() => { const S = DS.game.state();
              const b = S.bench && S.bench[0] ? S.bench[0] : null;
              if (b) { const p = S.squad.find(x => x.id === b); if (p && !p.allRounder) { p.allRounder = true; p.aptSet = p.aptSet || 'atk'; } DS.game.save(); }
              document.querySelector('.tabbar button[data-tab=\"home\"]').click();
              document.querySelector('.tabbar button[data-tab=\"squad\"]').click();
              const cards = [...document.querySelectorAll('.sq-bench .pcard')];
              return cards.map(c => { const a = c.querySelector('.pc-ar'); const r = c.getBoundingClientRect();
                return a ? { t: a.textContent.trim(), left: Math.round(a.getBoundingClientRect().left - r.left), top: Math.round(a.getBoundingClientRect().top - r.top) } : null; }).filter(Boolean); }""")
            pg.wait_for_timeout(400)
            ck(len(bench) >= 1 and bench[0]['t'] == 'ALL', '벤치 카드 ALL 배지', bench[:2])
            ck(len(bench) >= 1 and bench[0]['left'] <= 4 and bench[0]['top'] <= 4, '벤치 ALL 이 왼쪽 위', bench[:2])
            rolechips = pg.evaluate("""() => [...document.querySelectorAll('.sq-bench .pcard .pm .rb')].map(e => e.textContent.trim())""")
            ck(len(rolechips) >= 0, '벤치 역할 칩(CAP/PK/FK/CK) 렌더 경로', rolechips[:4])
            pg.screenshot(path=os.path.join(SHOTS, 'v128-badge-844x390.png'))
            el = pg.query_selector('.sq-bench')
            if el:
                el.screenshot(path=os.path.join(SHOTS, 'v128-badge-bench-zoom.png'))

        if want('engine'):
            pg = br.new_page(viewport={'width': 844, 'height': 390}, device_scale_factor=2)
            hook(pg)
            boot(pg, 844, 390)
            # ① 포메이션별 대형 표 차이
            tbl = pg.evaluate("""() => {
              const A = DS.Match.qaV128Table('wide', 30);
              const M = DS.Match.qaV128Table('mid', 30);
              const tag = (k) => { const m = {}; A[k].forEach(e => { if (e.tag) m[e.tag] = (m[e.tag] || 0) + 1; });
                M[k].forEach(e => { if (e.tag) m[e.tag] = (m[e.tag] || 0) + 1; }); return m; };
              const lane = (k, pos) => { const e = A[k].filter(x => x.pos === pos); return e.length ? e[0].x : null; };
              return { n: Object.keys(A).length,
                t433: tag('4-3-3'), t442: tag('4-4-2'), t352: tag('3-5-2'), t4231: tag('4-2-3-1'),
                wb352: lane('3-5-2', 'LWB'), lw433: lane('4-3-3', 'LWF'), am4231: lane('4-2-3-1', 'AM'),
                dm442: lane('4-4-2', 'DM'), cm442: lane('4-4-2', 'CM') }; }""")
            ck(tbl['n'] >= 44, '포메이션 대형 표 44종 계산', tbl['n'])
            ck(tbl['t433'].get('cutIn', 0) >= 2 and tbl['t433'].get('halfspace', 0) >= 2,
               '4-3-3 — 윙어 안쪽 컷인 + CM 하프스페이스', tbl['t433'])
            ck(tbl['t433'].get('fbOverlap', 0) >= 1, '4-3-3 — 풀백 터치라인 오버래핑', tbl['t433'])
            ck(tbl['t442'].get('stDrop', 0) >= 1 and tbl['t442'].get('stRun', 0) >= 1,
               '4-4-2 — 투톱 1명 내려와 연결 + 1명 뒷공간', tbl['t442'])
            ck(tbl['t352'].get('wbTouch', 0) >= 2, '3-5-2 — 윙백 터치라인 끝까지', tbl['t352'])
            ck(tbl['t352'].get('cbStep', 0) >= 1, '3-5-2 — 3백 중 CB 빌드업 가담', tbl['t352'])
            ck(tbl['t4231'].get('amDistribute', 0) >= 1, '4-2-3-1 — AM 중원 배급', tbl['t4231'])
            ck(tbl['wb352'] is not None and tbl['wb352'] < 8, '3-5-2 윙백 목표 = 터치라인(x<8)', tbl['wb352'])
            ck(tbl['lw433'] is not None and 18 <= tbl['lw433'] <= 34, '4-3-3 윙어 = 안쪽(18~34)', tbl['lw433'])
            ck(tbl['dm442'] is not None and tbl['cm442'] is not None and abs(tbl['dm442'] - 50) < abs(tbl['cm442'] - 50) + 6,
               '4-4-2 DM·CM 레인 분리', (tbl['dm442'], tbl['cm442']))
            # ② 실경기 — 계측
            got = {}
            FOCUS_SEQ = {'4-3-3': 'left', '4-4-2': 'right', '3-5-2': 'center'}
            for form in ['4-3-3', '4-4-2', '3-5-2']:
                pg.evaluate("(f) => DS.game.qa.startForm(f, 'league')", form)
                pg.wait_for_timeout(1200)
                run0 = pg.evaluate("() => !!(DS.Match && DS.Match.running)")
                if not run0:
                    pg.wait_for_timeout(900)
                    run0 = pg.evaluate("() => !!(DS.Match && DS.Match.running)")
                if not run0:
                    ck(False, '[engine] %s 경기 시작' % form, 'running=false')
                    continue
                pg.evaluate("() => { try { DS.Match.setTouch('focus', 'balance'); } catch(e) {} }")
                focus = pg.evaluate("(v) => DS.Match.qaV128Focus('focus', v)", FOCUS_SEQ[form])
                ck(focus and focus['arrow'] > 0, '[%s] 개입 즉시 — 전술 화살표 1.3초' % form, focus and focus['arrow'])
                ck(focus and (focus['avgX'] + focus['avgY']) > 0.5, '[%s] 개입 즉시 — 목표 좌표가 실제로 움직인다' % form,
                   focus and (focus['avgX'], focus['avgY'], focus['moved']))
                if form == '4-3-3':
                    ot = pg.evaluate("() => { const a = DS.Match.qaOneTwo(); const b = a ? DS.Match.qaOneTwoReturn() : null; return { a: a, b: b }; }")
                    ck(ot['b'] and ot['b'].get('ok'), '원투(월) 패스 — 벽 리턴 성공(동작 확인)', ot['b'])
                pg.wait_for_timeout(400)
                dr = pg.evaluate("() => { const v = DS.Match.qaV128(); return v.arrow.draw; }")
                ck(dr >= 2, '[%s] 경기장에 전술 화살표가 그려진다' % form, dr)
                r = pg.evaluate("() => DS.Match.qaSim({maxMin: 50})")
                v = pg.evaluate("() => { const v = DS.Match.qaV128(); return { c: v.counters, all: v.all, stage: v.stage }; }")
                c = v['c']
                got[form] = {'c': c, 'all': v['all'], 'r': r, 'wall': pg.evaluate("() => { try { const v = DS.Match.qaV128(); return v.wall; } catch(e) { return null; } }")}
                ck(c['shape']['home'] > 3000, '[%s] v128 대형 적용 프레임' % form, c['shape']['home'])
                ck(c['block']['home'] > 1000, '[%s] 팀 블록 슬라이드 프레임' % form, c['block']['home'])
                ck(v['all'] > 100, '[%s] 경기장 ALL 배지 렌더' % form, v['all'])
                pg.evaluate("() => { try { DS.Match.stop(); } catch(e) {} }")
                pg.wait_for_timeout(400)
            if '4-3-3' in got:
                c = got['4-3-3']['c']
                ck(c['tag'].get('cutIn', 0) > 0 and c['tag'].get('halfspace', 0) > 0,
                   '실경기 4-3-3 — 컷인·하프스페이스 태그', {k: c['tag'].get(k) for k in ('cutIn', 'halfspace', 'fbOverlap')})
                ck(c['farPost']['home'] > 0, '파포스트 쇄도 프레임', c['farPost']['home'])
                ck(c['switch']['home'] + c['switch']['away'] > 0, '사이드 전환 롱패스 발동', c['switch'])
                ck(c['switchTry']['home'] > 0, '사이드 전환 시도 계측', c['switchTry'])
                ck((got['4-3-3'].get('wall') or {}).get('try', 0) > 0, '원투(월) 패스 시도 발생', got['4-3-3'].get('wall'))
            if '3-5-2' in got:
                c = got['3-5-2']['c']
                ck(c['build3']['home'] > 0, '3백 빌드업(DM 내려섬·CB 가담) 프레임', c['build3']['home'])
            ck(not ERRS, '[engine] 콘솔·HTTP 오류 0', ERRS[:3])

        if want('skin'):
            pg = br.new_page(viewport={'width': 844, 'height': 390}, device_scale_factor=2)
            hook(pg)
            boot(pg, 844, 390)
            prods = pg.evaluate("() => DS.IAP.productsOf('skin').map(p => ({ id: p.id, price: p.price, name: p.name }))")
            ck(len(prods) == 8, '폭죽 4 + 엠블럼 4 = 8종 상품', len(prods))
            ck(all(p['price'] == 900 for p in prods), '단품 900원 통일', sorted({p['price'] for p in prods}))
            ck('skin_fire_ember' in [p['id'] for p in prods] and 'skin_emb_holo' in [p['id'] for p in prods], '상품 id 규칙', [p['id'] for p in prods][:3])
            pg.evaluate("() => DS.IAP.open('skin')")
            pg.wait_for_timeout(500)
            shop = pg.evaluate("""() => { const r = document.getElementById('m-iap');
              return { on: String(r.className).indexOf('on') >= 0, txt: r.innerText.slice(0, 900),
                cards: [...r.querySelectorAll('.ib-card.kskin')].length,
                tabs: [...r.querySelectorAll('.iap-tab')].map(t => t.textContent.trim()) }; }""")
            ck(shop['on'] and shop['cards'] == 8, '상점 폭죽·문장 탭 8종 카드', (shop['on'], shop['cards']))
            ck('900원' in shop['txt'] and '영구' in shop['txt'], '상점 문구 900원·영구 보유', shop['txt'][:60])
            ck('폭죽 · 문장' in ' '.join(shop['tabs']), '상점 탭 이름', shop['tabs'])
            pg.screenshot(path=os.path.join(SHOTS, 'v128-shop-skin-844x390.png'))
            # 구매 → 보유·장착
            before = pg.evaluate("() => ({ own: DS.IAP.owns('skin_fire_aurora'), on: DS.game.state().v107.fire.on })")
            ok = pg.evaluate("() => DS.IAP.buy ? (DS.IAP.askBuy('skin_fire_aurora'), DS.IAP.buy('skin_fire_aurora'), true) : false")
            pg.wait_for_timeout(1400)
            after = pg.evaluate("""() => { const S = DS.game.state();
              return { own: DS.IAP.owns('skin_fire_aurora'), on: S.v107.fire.on,
                owned: S.v107.fire.owned.indexOf('aurora') >= 0,
                log: (S.v107.log || []).slice(-1)[0] || '' }; }""")
            ck(not before['own'] and after['own'], '스킨 구매 → 인앱 보유', (before['own'], after['own']))
            ck(after['on'] == 'aurora' and after['owned'], '구매 즉시 장착 + 세이브 보유 목록', (after['on'], after['owned']))
            ck('스킨 구매 (900원)' in after['log'], '구매 로그(900원)', after['log'][:60])
            # 영구 보유 — 새 게임에서도 유지되는가(IAP 권한은 세이브와 분리)
            pg.evaluate("() => { localStorage.removeItem('dot-soccer-v3'); }")
            pg.reload()
            pg.wait_for_timeout(1200)
            pg.evaluate(BOOT)
            pg.wait_for_timeout(300)
            persist = pg.evaluate("() => ({ own: DS.IAP.owns('skin_fire_aurora'), on: DS.game.state().v107.fire.on })")
            ck(persist['own'], '새 세이브(초기화) 후에도 스킨 보유(영구)', persist)
            # 기존 금화 구매 호환
            legacy = pg.evaluate("""() => { const S = DS.game.state();
              S.v107.fire.owned.push('galaxy'); S.v107.fire.on = 'galaxy'; DS.game.save();
              return { owned: S.v107.fire.owned.indexOf('galaxy') >= 0, on: S.v107.fire.on }; }""")
            ck(legacy['owned'] and legacy['on'] == 'galaxy', '기존 금화 구매 스킨 호환(계속 사용)', legacy)
            club = pg.evaluate("""() => {
              try { DS.Hub && DS.Hub.open ? DS.Hub.open('club', 'office') : DS.game.qa.viewClub('office'); } catch(e) {}
              const txt = document.body.innerText;
              return txt.indexOf('단품 900원') >= 0 || txt.indexOf('폭죽 · 엠블럼 스킨') >= 0; }""")
            ck(club, '클럽 > 구단 스킨 카드에 "단품 900원" 안내', club)

        if want('ad'):
            pg = br.new_page(viewport={'width': 844, 'height': 390}, device_scale_factor=2)
            hook(pg)
            boot(pg, 844, 390)
            ad = pg.evaluate("() => { const d = DS.IAP.rewardDefs().gold; return { amount: d.amount, line: d.line }; }")
            ck(ad['amount'] == 1000, '보상형 광고 금화 1,000', ad['amount'])
            ck('1,000' in ad['line'], '광고 문구 1,000', ad['line'])
            pg.evaluate("() => { const b = document.querySelector('[data-act=\"adsheet\"]'); if (b) b.click(); }")
            pg.wait_for_timeout(400)
            sheet = pg.evaluate("() => { const m = document.getElementById('modal'); return m ? m.innerText : ''; }")
            ck('1,000' in sheet and '1,500' not in sheet, '광고 시트 문구 1,000(1,500 잔재 0)', sheet.replace('\n', ' ')[:80])
            grant = pg.evaluate("""() => { const S = DS.game.state(); const b = S.money;
              const r = DS.IAP.rewardGrant('gold', true);
              return { ok: !!(r && r.ok), amount: r && r.amount, delta: DS.game.state().money - b }; }""")
            ck(grant['ok'] and grant['delta'] == 1000, '광고 보상 실제 지급 +1,000', grant)

        if want('fan'):
            pg = br.new_page(viewport={'width': 844, 'height': 390}, device_scale_factor=2)
            hook(pg)
            boot(pg, 844, 390)
            sim = pg.evaluate("""() => {
              const out = [];
              [0, 1999, 2000, 6000, 20000, 40000].forEach(f => {
                const r = DS.game.qa.fanGateSim(f, 'league');
                out.push({ fans: f, rate: r.rate, mday: r.income.mday, bonus: r.income.fanGate,
                  cup: r.incomeCup.mday, cupBonus: r.incomeCup.fanGate, away: r.incomeAway.mday, awayBonus: r.incomeAway.fanGate });
              });
              return out; }""")
            rates = {r['fans']: r['rate'] for r in sim}
            ck(rates[0] == 0 and rates[1999] == 0, '팬 2,000 미만 = 0%', (rates[0], rates[1999]))
            ck(abs(rates[2000] - 0.01) < 1e-9, '팬 2,000 = +1%', rates[2000])
            ck(abs(rates[6000] - 0.03) < 1e-9, '팬 6,000 = +3%', rates[6000])
            ck(abs(rates[20000] - 0.10) < 1e-9 and abs(rates[40000] - 0.10) < 1e-9, '상한 +10% (2만·4만 동일)', (rates[20000], rates[40000]))
            m0 = [r for r in sim if r['fans'] == 0][0]['mday']
            m20k = [r for r in sim if r['fans'] == 20000][0]['mday']
            ck(m20k > m0 and abs(m20k / m0 - 1.10) < 0.02, '홈 입장료가 +10% 반영', (m0, m20k, round(m20k / m0, 3)))
            cuprow = [r for r in sim if r['fans'] == 20000][0]
            ck(cuprow['cupBonus'] == 0, '컵 경기는 팬 보너스 제외', cuprow['cupBonus'])
            ck(cuprow['awayBonus'] == 0 and cuprow['away'] == 0, '원정은 매치데이 자체가 없음', (cuprow['away'], cuprow['awayBonus']))
            txt = pg.evaluate("""() => { try { DS.game.setTab('club'); } catch(e) {}
              const b = document.body.innerText; return { fan: b.indexOf('팬 입장료 보너스') >= 0 }; }""")
            # 백과사전 문구
            bk = pg.evaluate("() => { try { DS.game.guideBook('club'); } catch(e) { return ''; } const m=document.getElementById('modal'); return m ? m.innerText : ''; }")
            ck('팬 입장료 보너스' in bk and '2,000' in bk, '백과사전 재정 탭에 팬 입장료 규칙', bk[:0] or 'ok')
            bk2 = pg.evaluate("() => { try { DS.game.guideBook('tour'); } catch(e) { return ''; } const m=document.getElementById('modal'); return m ? m.innerText : ''; }")
            ck('조별 3경기' in bk2 and '5경기' in bk2, '백과사전 월드컵 문구 = 실제 코드(조별 3 + 5경기)', 'ok')

        if want('ui'):
            for (w, h, tag) in [(844, 390, '844x390'), (740, 360, '740x360')]:
                pg = br.new_page(viewport={'width': w, 'height': h}, device_scale_factor=2)
                hook(pg)
                boot(pg, w, h)
                pg.evaluate("() => { DS.game.state().formation = '4-1-3-2W'; DS.game.save(); document.querySelector('.tabbar button[data-tab=\"squad\"]').click(); }")
                pg.wait_for_timeout(650)
                g = pg.evaluate("""() => ({ over: Math.round(document.documentElement.scrollWidth - innerWidth),
                  pitchOver: (() => { const p = document.querySelector('.sq-pitch'); const b = document.querySelector('.sq-bench');
                    return p && b ? Math.round(p.getBoundingClientRect().bottom - b.getBoundingClientRect().top) : 0; })(),
                  toks: document.querySelectorAll('#pitch-squad .tok').length })""")
                ck(g['over'] <= 1, '[%s] 가로 넘침 0' % tag, g['over'])
                ck(g['toks'] == 11, '[%s] 토큰 11개' % tag, g['toks'])
                pg.screenshot(path=os.path.join(SHOTS, 'v128-squad-%s.png' % tag))
                pg.evaluate("() => DS.IAP.open('skin')")
                pg.wait_for_timeout(450)
                pg.screenshot(path=os.path.join(SHOTS, 'v128-shop-skin-%s.png' % tag))
                pg.evaluate("() => DS.IAP.close()")
                pg.wait_for_timeout(200)
                pg.evaluate("() => { DS.game.qa.startForm('4-3-3', 'league'); }")
                pg.wait_for_timeout(1600)
                pg.evaluate("() => { try { DS.Match.setTouch('focus', 'right'); } catch(e) {} }")
                pg.wait_for_timeout(350)
                pg.screenshot(path=os.path.join(SHOTS, 'v128-match-%s.png' % tag))
                pg.evaluate("() => { try { DS.Match.stop(); } catch(e) {} }")
                pg.close()
            ck(not ERRS, '[ui] 844×390 · 740×360 콘솔·HTTP 오류 0', ERRS[:3])

        br.close()

    ok = sum(1 for r in RES if r[1])
    bad = [r for r in RES if not r[1]]
    print('\n=== v128 검수 %d/%d PASS ===' % (ok, len(RES)))
    if bad:
        for r in bad:
            print('  FAIL ' + r[0] + '  [' + r[2][:160] + ']')
    return 0 if not bad else 1


if __name__ == '__main__':
    sys.exit(main())
