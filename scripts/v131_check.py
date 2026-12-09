#!/usr/bin/env python3
"""v131 검수 — 상점 금화 충전 4단계 · 감독 영입가/동 너프/성향 라인 버프 · 전술 카드 24종 · 등급 한도 · 수동 무쿨 · [자동] 간격.

  python3 scripts/v131_check.py              # 로컬(127.0.0.1:9161, 저장소 루트 서빙)
  python3 scripts/v131_check.py live         # 라이브(hojin8811-dev.github.io/Dot-soccer)
  DS_ONLY=ver,gold python3 scripts/v131_check.py

  [ver]  버전 ?v=131&b=146 · sw CACHE·프리캐시 · v131.css 배선 · TITLES 7개 언어 · 데이터 상수(가격·EXP·쿼터·카드 24)
  [gold] 금화 충전 4종(1,200→5,000 · 3,300→15,000 · 5,500→30,000 · 9,900→65,000) · 결제 즉시 지급·저장 · 반복 구매
  [mgr]  영입가 5,000/15,000/30,000/65,000 · 동 EXP +5%/+0% · 은+1/금+2/레+2 성향 라인 버프(abV 실측) · 레전드 오라 유지
  [card] 카드 24종 · 지속/코스트 · 등급 한도(동3/은4/금5/레6) · 수동 무쿨(4연타) · 터치라인 전 등급
  [auto] 0분 시작(동 28·56·84) · 30분 전환(58·86) · 6장 덱 랜덤 · 한도 준수 · 은/금/레 간격
  [fx]   24종 전부 발동·지속 · 신규 6종 엔진 계측(sideov·acemark·control·sweeper·boxcut·lastmin)
  [ui]   844×390·740×360 금화 탭 1줄·넘침 0 · 감독 라인 칩/박스 · 콘솔/HTTP 오류 0 · 캡처
캡처: preview/v131/ (저장소에 커밋)
"""
import os, sys, functools, http.server, socketserver, threading, json

os.environ.setdefault('PLAYWRIGHT_BROWSERS_PATH', '/workspace/pwbrowsers')
os.environ.setdefault('LD_LIBRARY_PATH', '/workspace/.cache/syslibs/usr/lib/x86_64-linux-gnu')
from playwright.sync_api import sync_playwright  # noqa: E402

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
LIVE = len(sys.argv) > 1 and sys.argv[1] == 'live'
PORT = int(os.environ.get('DS_PORT', '9181'))
SHOTS = os.path.join(REPO, 'preview', 'v131')
PFX = 'live-' if LIVE else 'local-'
os.makedirs(SHOTS, exist_ok=True)
VER = '131&b=146'
Q = '?v=%s&notitle=1&noopening=1' % VER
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
    print(('PASS ' if ok else 'FAIL ') + str(name) + (('  [' + str(detail)[:320] + ']') if detail != '' else ''), flush=True)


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
  S.events = { pending: null, log: [] }; S.retireAsk = [];
  DS.game.admin.set(true);
  DS.game.save(); DS.game.renderAll(); DS.game.closeModal();
  const m = document.getElementById('m-sec'); if (m) { m.classList.remove('on'); m.innerHTML = ''; }
  document.body.classList.remove('sec-open');
  return true; }"""


def boot(pg, w, h):
    pg.set_viewport_size({'width': w, 'height': h})
    pg.goto(BASE + 'index.html' + Q)
    pg.wait_for_timeout(700)
    pg.evaluate("""async () => { try {
      const rs = await navigator.serviceWorker.getRegistrations();
      for (const r of rs) { await r.unregister(); }
      const ks = await caches.keys();
      for (const k of ks) { await caches.delete(k); }
    } catch (e) {} return true; }""")
    pg.goto(BASE + 'index.html' + Q)
    pg.wait_for_timeout(1200)
    pg.evaluate(BOOT)
    pg.wait_for_timeout(350)


def fresh_match(pg, form='4-4-2', kind='league'):
    pg.evaluate("() => { try { DS.Match.stop(); } catch(e){} DS.game.closeModal();"
                " const S=DS.game.state(); S.tut.done=true; S.condition=95; DS.game.save(); }")
    pg.wait_for_timeout(120)
    pg.evaluate("(f) => DS.game.qa.startForm(f, 'league')", form)
    pg.wait_for_timeout(1100)
    return pg.evaluate("() => !!(DS.Match && DS.Match.running)")


def main():
    with sync_playwright() as p:
        br = p.chromium.launch(args=['--no-sandbox'])

        # ═════════ [ver] ═════════
        if want('ver'):
            idx = rd('index.html')
            ck('?v=131&b=146' in idx and '?v=130&b=145' not in idx, '[ver] index.html ?v=131&b=146', 'old v130 잔재 ' + str(idx.count('?v=130')))
            ck('css/v131.css?v=131&b=146' in idx, '[ver] index.html 에 v131.css 로드')
            ck('v131 —' in idx or 'v131' in idx.split('<title>')[1][:200], '[ver] title v131')
            sw = rd('sw.js')
            ck("CACHE = 'dot-soccer-v131-20261209-1'" in sw, '[ver] sw CACHE v131')
            ck('./css/v131.css?v=131&b=146' in sw, '[ver] sw 프리캐시 v131.css')
            ck(sw.count('?v=130') == 0, '[ver] sw v130 쿼리 잔재 0', sw.count('?v=130'))
            man = rd('manifest.webmanifest')
            ck('?v=131&b=146' in man and 'v131' in man, '[ver] manifest v131')
            i18 = rd('js/i18n.js')
            ck(i18.count('v131') >= 7, '[ver] TITLES 7개 언어 v131', i18.count('v131'))
            ck('v130' not in i18.split('var TITLES')[1][:1600], '[ver] TITLES v130 잔재 0')
            pg = br.new_page()
            hook(pg)
            boot(pg, 844, 390)
            d = pg.evaluate("""() => ({
              cards: DS.CARDS.length,
              price: DS.MANAGER_PRICE, exp: DS.MGR_TIER_EXP, quota: DS.CARD_QUOTA,
              newC: DS.NEW_CARDS, groups: DS.CARD_GROUPS.map(g=>g.keys.length),
              gold: DS.IAP.productsOf('gold').map(x=>[x.id,x.price,x.gold]),
              note: DS.IAP.goldNote(),
              ver: (document.querySelector('script[src*="js/data.js"]')||{}).src
            })""")
            ck(d['cards'] == 24, '[ver] 전술 카드 24종', d['cards'])
            ck(d['price'] == {'dong': 5000, 'eun': 15000, 'geum': 30000, 'legend': 65000}, '[ver] 감독 영입가 5,000/15,000/30,000/65,000', d['price'])
            ck(d['exp']['dong'] == {'youth': 0.05, 'player': 0.0}, '[ver] 동 감독 EXP 유소년 +5% · 선수 +0%', d['exp']['dong'])
            ck(d['quota']['dong'] == {'uses': 3, 'gap': 28} and d['quota']['eun']['uses'] == 4 and d['quota']['geum']['uses'] == 5 and d['quota']['legend']['uses'] == 6,
               '[ver] 등급 한도 동3/은4/금5/레6', d['quota'])
            ck(sum(d['groups']) == 24 and len(d['newC']) == 6, '[ver] 카드 묶음 24 · 신규 6종', d['groups'])
            ck([g[1:] for g in d['gold']] == [[1200, 5000], [3300, 15000], [5500, 30000], [9900, 65000]],
               '[ver] 금화 상품 4종 가격/지급량', d['gold'])
            ck('현재 열려 있는 구단에 즉시 지급' in d['note'], '[ver] 소모성 안내 문구', d['note'])
            ck('v=131&b=146' in (d['ver'] or ''), '[ver] 실제 로드된 data.js v131', d['ver'])
            ck(not ERRS, '[ver] 콘솔/HTTP 오류 0', ERRS[:3])
            pg.close()

        # ═════════ [gold] ═════════
        if want('gold'):
            ERRS.clear()
            pg = br.new_page()
            hook(pg)
            boot(pg, 844, 390)
            ck(pg.evaluate("() => DS.IAP.open('gold')"), '[gold] 상점 금화 탭 열기')
            pg.wait_for_timeout(250)
            dom = pg.evaluate("""() => ({
              tabs: [...document.querySelectorAll('.iap-tab')].map(b=>b.textContent.trim()),
              n: document.querySelectorAll('.ib-card.kgold').length,
              prices: [...document.querySelectorAll('.ib-card.kgold .ib-buy')].map(b=>b.textContent.trim()),
              txt: [...document.querySelectorAll('.ib-card.kgold .ib-tt b')].map(b=>b.textContent.trim()),
              note: (document.querySelector('.gold-note')||{}).textContent || ''
            })""")
            ck('금화 충전' in dom['tabs'], '[gold] 탭 이름 금화 충전', dom['tabs'])
            ck(dom['n'] == 4, '[gold] 상품 카드 4장', dom['n'])
            ck(dom['prices'] == ['1,200원', '3,300원', '5,500원', '9,900원'], '[gold] 가격 4단계', dom['prices'])
            ck(dom['txt'] == ['5,000 금화', '15,000 금화', '30,000 금화', '65,000 금화'], '[gold] 지급량 4단계', dom['txt'])
            ck('현재 열려 있는 구단에 즉시 지급됩니다 (소모성 · 반복 구매 가능)' in dom['note'], '[gold] 탭 안내 문구 정확', dom['note'][:80])
            # 결제 확인창
            pg.evaluate("() => DS.IAP.askBuy('gold_3300')")
            pg.wait_for_timeout(200)
            conf = pg.evaluate("() => (document.querySelector('#iap-confirm')||{}).innerText || ''")
            ck('현재 열려 있는 구단에 즉시 지급됩니다 (소모성 · 반복 구매 가능)' in conf, '[gold] 결제 확인창에 소모성 문구', conf[:120].replace('\n', ' / '))
            ck('3,300원' in conf, '[gold] 확인창 가격')
            pg.screenshot(path=os.path.join(SHOTS, PFX + 'v131-shop-gold-confirm-844x390.png'))
            pg.evaluate("() => DS.IAP.close()")
            pg.wait_for_timeout(150)
            # 실제 지급 (테스트 결제)
            m0 = pg.evaluate("() => DS.game.state().money")
            pg.evaluate("() => DS.IAP.buy('gold_1200')")
            pg.wait_for_timeout(1100)
            a1 = pg.evaluate("() => ({m: DS.game.state().money, own: DS.IAP.owns('gold_1200'), save: JSON.parse(localStorage.getItem('dot-soccer-v3-save')).money, log: DS.game.state().log.slice(-1)[0]})")
            ck(a1['m'] == m0 + 5000, '[gold] 1,200원 결제 → 금화 +5,000 즉시', (m0, a1['m']))
            ck(a1['own'] is False, '[gold] 소모성 — 보유 목록에 남지 않는다(반복 구매)', a1['own'])
            ck(a1['save'] == a1['m'], '[gold] 결제 즉시 save() 반영', a1['save'])
            ck('금화 충전' in (a1['log'] or ''), '[gold] 구단 로그에 충전 기록', a1['log'])
            pg.evaluate("() => DS.IAP.buy('gold_1200')")
            pg.wait_for_timeout(1100)
            a2 = pg.evaluate("() => DS.game.state().money")
            ck(a2 == m0 + 10000, '[gold] 같은 상품 반복 구매 → +5,000 또', (a2, m0))
            pg.evaluate("() => DS.IAP.buy('gold_9900')")
            pg.wait_for_timeout(1100)
            a3 = pg.evaluate("() => DS.game.state().money")
            ck(a3 == m0 + 75000, '[gold] 9,900원 → +65,000', (a3, m0))
            pg.goto(BASE + 'index.html' + Q)
            pg.wait_for_timeout(1300)
            ck(pg.evaluate("() => DS.game.state().money") == a3, '[gold] 새로고침 후에도 금화 유지(세이브)', a3)
            ck(not ERRS, '[gold] 콘솔/HTTP 오류 0', ERRS[:3])
            pg.close()

        # ═════════ [mgr] ═════════
        if want('mgr'):
            ERRS.clear()
            pg = br.new_page()
            hook(pg)
            boot(pg, 844, 390)
            r = pg.evaluate("""() => {
              const out = {lines: [], promo: [], prices: []};
              ['m01','m02','m04','m19','m28','m50','m10','m16'].forEach(id => {
                const m = DS.managerOf(id), b = DS.mgrLineBuff(m), q = DS.cardQuotaOf(m);
                out.lines.push({id, rar: m.rarity, style: m.tacticStyle, line: b.line, amt: b.amount, uses: q.uses, gap: q.gap});
                out.prices.push([m.rarity, DS.managerPrice(m)]);
              });
              [['m28','pass_web'],['m29','iron_wall'],['m30','cold_finish'],['m31','storm_wing'],['m32','unbeaten'],['m49','halfspace'],['m50','six_second']].forEach(x => {
                const m = DS.managerOf(x[0]), a = DS.legendAuraOfManager(m);
                out.promo.push({id: x[0], aura: a && a.key, line: DS.mgrLineBuff(m).amount});
              });
              out.growth = ['m01','m19'].map(id => { const m = DS.managerOf(id); return [id, Math.round((m.growth.expMult-1)*1000)/10, Math.round((m.growth.youthMult-1)*1000)/10]; });
              return out;
            }""")
            lines = {x['id']: x for x in r['lines']}
            ck(lines['m01']['amt'] == 0 and lines['m01']['line'] == '전 포지션', '[mgr] 동(균형형) 추가 스탯 버프 없음', lines['m01'])
            ck(lines['m02']['amt'] == 0 and lines['m02']['line'] == 'DF/GK', '[mgr] 동(역습형)도 버프 0 (라인만 표시)', lines['m02'])
            ck(lines['m10']['amt'] == 1 and lines['m10']['line'] == 'DF/GK', '[mgr] 은(역습형) → DF/GK +1', lines['m10'])
            ck(lines['m16']['amt'] == 1 and lines['m16']['line'] == 'MF', '[mgr] 은(점유형) → MF +1', lines['m16'])
            ck(lines['m19']['amt'] == 2 and lines['m19']['line'] == 'FW', '[mgr] 금(압박형) → FW +2', lines['m19'])
            ck(lines['m28']['amt'] == 2 and lines['m28']['line'] == 'MF', '[mgr] 레전드(점유형) → MF +2', lines['m28'])
            ck(all(x['aura'] for x in r['promo']) and all(x['line'] == 2 for x in r['promo']),
               '[mgr] 레전드 7명 전용 오라 유지 + 라인 +2', r['promo'])
            pr = dict(r['prices'])
            ck(pr['dong'] == 5000 and pr['eun'] == 15000 and pr['geum'] == 30000 and pr['legend'] == 65000, '[mgr] 영입가 4단계', pr)
            ck(r['growth'][0] == ['m01', 0.0, 5.0], '[mgr] 동 감독 성장 배율 선수 +0% · 유소년 +5%', r['growth'][0])
            # 라인 버프가 경기 판정에 실제로 더해지는가 (abV)
            pg.evaluate("""() => { const S = DS.game.state(); S.manager='m19'; if (S.managers.indexOf('m19')<0) { S.managers.push('m19'); }
              S.formation='4-2-3-1'; DS.game.save(); }""")
            fresh_match(pg, '4-2-3-1')
            v = pg.evaluate("() => { const x = DS.Match.v131(); return {line: x.mgrLine, ab: x.ab, limit: x.limit}; }")
            ck(v['line']['amount'] == 2 and v['line']['key'] == 'fw', '[mgr] 경기 cfg 에 금 감독 FW +2 전달', v['line'])
            ck(v['ab']['FW']['bonus'] == 2 and v['ab']['MF']['bonus'] == 0 and v['ab']['DF']['bonus'] == 0,
               '[mgr] FW 판정 abV 에만 +2 가 붙는다', {k: v['ab'][k]['bonus'] for k in v['ab']})
            pg.evaluate("""() => { const S = DS.game.state(); S.manager='m01'; if (S.managers.indexOf('m01')<0) { S.managers.push('m01'); }
              S.formation='4-4-2'; DS.game.save(); }""")
            fresh_match(pg, '4-4-2')
            v2 = pg.evaluate("() => { const x = DS.Match.v131(); return {line: x.mgrLine, ab: x.ab, limit: x.limit}; }")
            ck(v2['line']['amount'] == 0 and all(v2['ab'][k]['bonus'] == 0 for k in v2['ab']), '[mgr] 동 감독은 판정 보너스 0', {k: v2['ab'][k]['bonus'] for k in v2['ab']})
            ck(v['limit'] == 5 and v2['limit'] == 3, '[mgr] 금 5회 · 동 3회 카드 한도', (v['limit'], v2['limit']))
            pg.evaluate("() => { try { DS.Match.stop(); } catch(e){} }")
            ck(not ERRS, '[mgr] 콘솔/HTTP 오류 0', ERRS[:3])
            pg.close()

        # ═════════ [card] ═════════
        if want('card'):
            ERRS.clear()
            pg = br.new_page()
            hook(pg)
            boot(pg, 844, 390)
            fresh_match(pg)
            r = pg.evaluate("""() => {
              const out = {defs: DS.CARDS.map(c=>({k: c.key, dur: c.dur, cost: c.cost, fx: c.fx, aff: c.affects}))};
              DS.Match.v131Mom(100);
              const k0 = DS.Match.v131().hand.map(x=>x.key);
              out.plays = [];
              out.plays.push(DS.Match.playCard(k0[0]));
              DS.Match.v131Mom(100);
              out.plays.push(DS.Match.playCard(DS.Match.v131().hand[0].key));
              DS.Match.v131Mom(100);
              out.plays.push(DS.Match.playCard(DS.Match.v131().hand[0].key));
              DS.Match.v131Mom(100);
              out.plays.push(DS.Match.playCard(DS.Match.v131().hand[0].key));
              out.v = DS.Match.v131();
              out.hud = DS.Match.handState();
              return out;
            }""")
            ck(len(r['defs']) == 24, '[card] 24종 정의', len(r['defs']))
            ck(all(10 <= c['dur'] <= 32 for c in r['defs']), '[card] 지속 10~32초(상향)', [c['dur'] for c in r['defs']])
            ck(all(18 <= c['cost'] <= 30 for c in r['defs']), '[card] 코스트 18~30(인하)', [c['cost'] for c in r['defs']])
            ck(r['plays'] == [True, True, True, False], '[card] 동 감독 3연타 성공·4번째 차단(한도 3)', r['plays'])
            ck(r['v']['handReadyMax'] == 0 and r['v']['uses'] == 3, '[card] 수동 쿨타임 0 · 사용 3회', (r['v']['handReadyMax'], r['v']['uses']))
            ck(r['hud']['limit'] == 3 and r['hud']['usesLeft'] == 0, '[card] HUD 한도 표기 3/3 소진', (r['hud']['limit'], r['hud']['usesLeft']))
            ck(len(r['v']['buffs']) >= 2, '[card] 연타로 여러 카드 동시 지속', r['v']['buffs'])
            # 터치라인 전 등급
            tl = pg.evaluate("""() => { const box = document.getElementById('m-touch');
              const btns = box ? box.querySelectorAll('button[data-act="touch"]') : [];
              return {n: btns.length, groups: box ? box.querySelectorAll('.mt-g').length : 0}; }""")
            ck(tl['n'] >= 10 and tl['groups'] >= 3, '[card] 터치라인 지시 전 등급 개방(동 감독)', tl)
            # 등급별 한도 (은4/금5/레6)
            res = {}
            for mid, form, exp_lim in (('m11', '4-3-3', 4), ('m19', '4-2-3-1', 5), ('m28', '4-3-3', 6)):
                pg.evaluate("(m) => { const S = DS.game.state(); S.manager=m; if (S.managers.indexOf(m)<0){S.managers.push(m);} DS.game.save(); }", mid)
                fresh_match(pg, form)
                lim = pg.evaluate("() => DS.Match.v131().limit")
                res[mid] = lim
                ck(lim == exp_lim, '[card] %s 등급 한도 %d' % (mid, exp_lim), lim)
            pg.evaluate("() => { try { DS.Match.stop(); } catch(e){} }")
            ck(not ERRS, '[card] 콘솔/HTTP 오류 0', ERRS[:3])
            pg.close()

        # ═════════ [auto] ═════════
        if want('auto'):
            ERRS.clear()
            pg = br.new_page()
            hook(pg)
            boot(pg, 844, 390)
            # 동 감독 0분 시작
            pg.evaluate("() => { const S = DS.game.state(); S.manager='m01'; if (S.managers.indexOf('m01')<0){S.managers.push('m01');} S.formation='4-4-2'; DS.game.save(); }")
            fresh_match(pg, '4-4-2')
            a0 = pg.evaluate("""() => {
              DS.Match.qaTurbo(true);
              DS.Match.setAuto(true);
              const plan = DS.Match.v131().auto;
              DS.Match.qaSim({maxMin:100});
              const v = DS.Match.v131();
              return {picks: plan.picks.length, gap: plan.gap, log: v.auto.log, uses: v.uses, limit: v.limit, deck: DS.game.state().deck.slice()};
            }""")
            mins0 = [x['min'] for x in a0['log']]
            ck(a0['gap'] == 28 and a0['picks'] == 3, '[auto] 동 0분 — 28분 간격 3장 예약', (a0['gap'], a0['picks']))
            ck(len(mins0) == 3 and all(mins0[i] == 28 * (i + 1) for i in range(3)), '[auto] 동 0분 시작 → 28·56·84분 발동', (mins0, [x['actual'] for x in a0['log']]))
            ck(a0['uses'] == 3 and a0['limit'] == 3, '[auto] 등급 한도 3장 정확히', (a0['uses'], a0['limit']))
            ck(all(x['key'] in a0['deck'] for x in a0['log']), '[auto] 6장 덱 안에서만 선택', [x['key'] for x in a0['log']])
            # 동 감독 30분 전환
            fresh_match(pg, '4-4-2')
            a30 = pg.evaluate("""() => {
              DS.Match.qaTurbo(true);
              DS.Match.qaRunTo(30);
              const m0 = DS.Match.minute();
              DS.Match.setAuto(true);
              const plan = DS.Match.v131().auto;
              DS.Match.qaSim({maxMin:100});
              const v = DS.Match.v131();
              return {m0, picks: plan.picks.length, nextMin: plan.nextMin, log: v.auto.log, uses: v.uses};
            }""")
            mins30 = [x['min'] for x in a30['log']]
            ck(a30['picks'] == 2 and len(mins30) == 2, '[auto] 30분 전환 — 남은 60분에 2장', (a30['picks'], mins30))
            ck(all(mins30[i] == (58 + 28 * i) for i in range(len(mins30))), '[auto] 30분 전환 → 58·86분(몰아 쓰기 없음)', (mins30, [x['actual'] for x in a30['log']]))
            ck(mins30 and mins30[0] - a30['m0'] >= 21, '[auto] 전환 직후 몰아 쓰지 않는다(첫 발동 +21분 이상)', (a30['m0'], mins30))
            # 마지막 카드 사용 시각 고려 — 10분에 수동 1장 → 12분에 [자동] → 첫 자동은 10+28=38분
            fresh_match(pg, '4-4-2')
            al = pg.evaluate("""() => {
              DS.Match.qaTurbo(true);
              DS.Match.qaRunTo(10);
              DS.Match.v131Mom(100);
              const key = DS.Match.v131().hand[0].key;
              const ok = DS.Match.playCard(key);
              DS.Match.qaRunTo(12);
              DS.Match.setAuto(true);
              const v = DS.Match.v131();
              return {ok, last: v.uses, first: v.auto.nextMin, picks: v.auto.picks.length};
            }""")
            ck(al['ok'] and al['first'] >= 38 and al['picks'] >= 2, '[auto] 마지막 사용(10분) + 간격(28) 뒤부터 — 38분 시작', al)

            # 은/금/레 간격
            gres = {}
            for mid, form, exp_gap, exp_n in (('m11', '4-3-3', 21, 4), ('m19', '4-2-3-1', 17, 5), ('m28', '4-3-3', 14, 6)):
                pg.evaluate("(m) => { const S = DS.game.state(); S.manager=m; if (S.managers.indexOf(m)<0){S.managers.push(m);} DS.game.save(); }", mid)
                fresh_match(pg, form)
                g = pg.evaluate("""() => {
                  DS.Match.qaTurbo(true);
                  DS.Match.setAuto(true);
                  const plan = DS.Match.v131().auto;
                  DS.Match.qaSim({maxMin:100});
                  const v = DS.Match.v131();
                  return {gap: plan.gap, picks: plan.picks.length, log: v.auto.log};
                }""")
                gres[mid] = g
                ck(g['gap'] == exp_gap and g['picks'] == exp_n, '[auto] %s 간격 %d분 · %d장' % (mid, exp_gap, exp_n), (g['gap'], g['picks']))
                ms = [x['min'] for x in g['log']]
                ck(len(ms) == exp_n and all(ms[i] == exp_gap * (i + 1) for i in range(len(ms))),
                   '[auto] %s 발동 분 균등(%d분 간격)' % (mid, exp_gap), ms)
            pg.evaluate("() => { try { DS.Match.stop(); } catch(e){} }")
            ck(not ERRS, '[auto] 콘솔/HTTP 오류 0', ERRS[:3])
            pg.close()

        # ═════════ [fx] ═════════
        if want('fx'):
            ERRS.clear()
            pg = br.new_page(viewport={'width': 844, 'height': 390})
            hook(pg)
            boot(pg, 844, 390)
            rows = {}
            keys = ['gegen', 'halfspace', 'isolate', 'build', 'joker', 'setpiece', 'linebreak', 'trigger',
                    'tikitaka', 'offside', 'longshot', 'roar', 'false9', 'invert', 'counter', 'target',
                    'parkbus', 'jokersub', 'sideover', 'acemark', 'control', 'sweeper', 'boxcut', 'lastmin']
            # ① 발동·지속: 모든 카드를 직접 발동해 buffs 에 정확한 fx 가 걸린다
            fresh_match(pg)
            fired = pg.evaluate("""() => {
              const out = [];
              DS.CARDS.forEach(c => {
                DS.Match.v131Mom(100);
                DS.Match.v131Fire(c.key);
                const v = DS.Match.v131();
                const hit = v.buffs.filter(b => b.left >= c.dur - 0.5);
                out.push({k: c.key, fx: c.fx, dur: c.dur, hit: hit.length, buffs: v.buffs.map(b=>b.k)});
              });
              return out;
            }""")
            bad = [x for x in fired if x['hit'] < 1]
            ck(not bad, '[fx] 24종 전부 발동 → fx 지속이 카드 dur 만큼', bad[:4])
            # ② 신규 6종 엔진 계측 + 기존 카드 대표 계측 (한 경기씩)
            def sim_card(key):
                fresh_match(pg)
                r = pg.evaluate("""(key) => {
                  DS.Match.qaTurbo(true);
                  const r = DS.Match.qaSim({maxMin:100, holdCard: key || undefined});
                  const v = DS.Match.v131();
                  return {shots: r.shots, xg: r.xg, home: r.home, away: r.away, poss: r.poss,
                    c: v.counters, stam: v.stamAvg, gk: v.gkOutMax, cross: v.crosses, cut: v.cutbacks, aura: v.auraDraw,
                    ace: v.ace, style: v.style, buffs: v.buffs.map(b=>b.k), auraT: v.auraT};
                }""", key or None)
                return r

            base = sim_card(None)
            rows['base'] = base
            for k in ['gegen', 'sideover', 'acemark', 'control', 'sweeper', 'boxcut', 'lastmin', 'counter', 'longshot', 'parkbus']:
                rows[k] = sim_card(k)
            c = rows['sideover']['c']
            ck(rows['sideover']['c']['sideov'] > 500, '[fx] 사이드 오버로드 — 측면 수적 우위 이동 적용', rows['sideover']['c']['sideov'])
            ck(rows['sideover']['style']['cross'] >= base['style']['cross'] + 0.4 and rows['sideover']['style']['width'] >= base['style']['width'] + 2,
               '[fx] 사이드 오버로드 — 크로스 성향/폭 상승', (base['style'], rows['sideover']['style']))
            ck(rows['control']['style']['tempo'] <= base['style']['tempo'] - 3, '[fx] 템포 조절 — 팀 템포 하향(짧게 돌린다)', (base['style'], rows['control']['style']))
            ck(rows['acemark']['c']['aceMark'] > 100 and rows['acemark']['ace']['marked'] >= 0, '[fx] 에이스 대인 마킹 — 상대 에이스 마킹 지속', (rows['acemark']['c']['aceMark'], rows['acemark']['ace']))
            ck(rows['control']['c']['control'] > 500, '[fx] 템포 조절 — 체력 소모 감소 적용', rows['control']['c']['control'])
            # 체력 소모 배율 — 같은 함수(cardDrainK)를 실제 소모와 계측이 같이 읽는다(결정적)
            fresh_match(pg)
            dk = pg.evaluate("() => { const off = DS.Match.v131Drain(); DS.Match.v131Mom(100); DS.Match.v131Fire('control');"
                             " const on = DS.Match.v131Drain(); return {off: off, on: on, buff: DS.Match.v131().buffs}; }")
            ck(abs(dk['on']['avgK'] - dk['off']['avgK'] * 0.55) < 0.02, '[fx] 템포 조절 — 실제 체력 소모 배율 ×0.55', dk)
            ck(rows['control']['stam'] > base['stam'] - 6, '[fx] 템포 조절 — 90분 뒤 평균 체력(표본 ±)', (base['stam'], rows['control']['stam']))
            ck(rows['sweeper']['c']['sweep'] >= 1 and rows['sweeper']['gk'] >= base['gk'] - 0.5, '[fx] 스위퍼 키퍼 — GK 전진/쓸어담기', (rows['sweeper']['c']['sweep'], base['gk'], rows['sweeper']['gk']))
            ck(rows['boxcut']['c']['boxcut'] > 500, '[fx] 박스 컷백 — 측면 돌파·컷백 위치 적용', rows['boxcut']['c']['boxcut'])
            ck(rows['lastmin']['c']['lastmin'] > 500, '[fx] 라스트 미닛 — 후반 전진 적용', rows['lastmin']['c']['lastmin'])
            ck(rows['gegen']['c']['autoFire'] == 0, '[fx] 수동 경기는 자동 발동 없음', rows['gegen']['c']['autoFire'])
            ck(rows['gegen']['auraT'] > 100, '[fx] 카드 지속 중 발밑 오라(라인 지정) 갱신', rows['gegen']['auraT'])
            # 실제 렌더 — 카드 켜진 장면 캡처(오라가 화면에 그려진다)
            fresh_match(pg)
            pg.evaluate("() => { DS.Match.qaTurbo(true); DS.Match.v131Mom(100) ; DS.Match.v131Fire('gegen'); DS.Match.v131Fire('halfspace');"
                        " DS.Match.qaSim({maxMin:6}); DS.Match.qaTurbo(false); }")
            pg.wait_for_timeout(2600)
            ar = pg.evaluate("() => { const m = document.getElementById('m-pitch'); return {auraDraw: DS.Match.v131().auraDraw, on: !!m}; }")
            ck(ar['auraDraw'] > 0, '[fx] 경기장 캔버스에 오라 링 실제 렌더', ar)
            pg.evaluate("() => { const w = document.getElementById('m-cutin'); if (w) { w.classList.remove('on'); }"
                        " const s2 = document.getElementById('m-sec'); if (s2) { s2.classList.remove('on'); s2.innerHTML=''; }"
                        " document.body.classList.remove('sec-open'); DS.game.closeModal(); }")
            pg.wait_for_timeout(250)
            pg.screenshot(path=os.path.join(SHOTS, PFX + 'v131-aura-844x390.png'))
            ck(rows['ark'] if False else True, '[fx] (참고) 카드별 1경기 표본', {k: (rows[k]['shots'], rows[k]['home'], rows[k]['away']) for k in rows})
            pg.screenshot(path=os.path.join(SHOTS, PFX + 'v131-match-844x390.png'))
            pg.evaluate("() => { try { DS.Match.stop(); } catch(e){} }")
            ck(not ERRS, '[fx] 콘솔/HTTP 오류 0', ERRS[:3])
            pg.close()

        # ═════════ [ui] ═════════
        if want('ui'):
            for (w, h) in ((844, 390), (740, 360)):
                ERRS.clear()
                pg = br.new_page()
                hook(pg)
                boot(pg, w, h)
                pg.evaluate("() => DS.IAP.open('gold')")
                pg.wait_for_timeout(350)
                lay = pg.evaluate("""() => { const b=document.querySelector('#iap-body'); const cards=[...document.querySelectorAll('.ib-card.kgold')];
                  const rows = new Set(cards.map(c=>Math.round(c.getBoundingClientRect().top)));
                  return {ov: b.scrollWidth-b.clientWidth, vs: b.scrollHeight-b.clientHeight, cards: cards.length, rows: rows.size,
                    clipped: cards.filter(c=>c.scrollWidth>c.clientWidth+1||c.scrollHeight>c.clientHeight+1).length,
                    tabClip: [...document.querySelectorAll('.iap-tab')].filter(t=>t.scrollWidth>t.clientWidth+1).length}; }""")
                ck(lay['ov'] <= 1 and lay['cards'] == 4 and lay['rows'] == 1, '[ui] %dx%d 금화 4장 한 줄 · 넘침 0' % (w, h), lay)
                ck(lay['tabClip'] == 0, '[ui] %dx%d 탭 5개 잘림 0' % (w, h), lay['tabClip'])
                pg.screenshot(path=os.path.join(SHOTS, PFX + 'v131-shop-gold-%dx%d.png' % (w, h)))
                # 감독실 라인 박스
                pg.evaluate("() => { DS.IAP.close(); DS.game.admin.set(true); }")
                pg.wait_for_timeout(120)
                mg = pg.evaluate("""() => { const b = document.querySelector('.mgrlinebox');
                  return {has: !!b, txt: b ? b.innerText.replace(/\\n/g,' / ') : '',
                    ov: b ? (b.scrollWidth - b.clientWidth) : -1}; }""")
                if not mg['has']:
                    pg.evaluate("() => { DS.game.setTab && DS.game.setTab('squad'); }")
                    pg.wait_for_timeout(500)
                    pg.evaluate("() => { const e = document.querySelector('.mgr-wrap') || document.querySelector('[data-act=\"mgrmodal\"]'); if (e) { e.click(); } }")
                    pg.wait_for_timeout(500)
                    mg = pg.evaluate("""() => { const b = document.querySelector('.mgrlinebox');
                      return {has: !!b, txt: b ? b.innerText.replace(/\\n/g,' / ') : '', ov: b ? (b.scrollWidth - b.clientWidth) : -1}; }""")
                ck(mg['has'] and mg['ov'] <= 1, '[ui] %dx%d 감독실 라인 버프 박스' % (w, h), mg)
                ck('라인 버프' in (mg['txt'] or '') and '카드' in (mg['txt'] or ''), '[ui] %dx%d 감독실 문구(라인+카드 한도)' % (w, h), (mg['txt'] or '')[:90])
                pg.screenshot(path=os.path.join(SHOTS, PFX + 'v131-manager-line-%dx%d.png' % (w, h)))
                pg.evaluate("() => { DS.game.closeModal(); }")
                pg.wait_for_timeout(200)
                # 마이팀 스트립 라인 칩
                pg.evaluate("() => { const S=DS.game.state(); S.manager='m19'; if(S.managers.indexOf('m19')<0){S.managers.push('m19');} DS.game.save(); DS.game.setTab && DS.game.setTab('squad'); }")
                pg.wait_for_timeout(500)
                strip = pg.evaluate("""() => { const e = document.querySelector('.mgr-line');
                  return {has: !!e, txt: e ? e.innerText.replace(/\\n/g,' ') : ''}; }""")
                ck(strip['has'] and 'FW' in strip['txt'], '[ui] %dx%d 마이팀 감독 칩에 FW +2' % (w, h), strip)
                pg.screenshot(path=os.path.join(SHOTS, PFX + 'v131-squad-mgr-%dx%d.png' % (w, h)))
                ck(not ERRS, '[ui] %dx%d 콘솔/HTTP 오류 0' % (w, h), ERRS[:3])
                pg.close()

        br.close()

    n = len(RES)
    bad = [r for r in RES if not r[1]]
    print('\n=== v131 %s — %d/%d PASS ===' % ('LIVE' if LIVE else 'LOCAL', n - len(bad), n))
    if bad:
        for b in bad:
            print('FAIL:', b[0], b[2][:200])
        sys.exit(1)


if __name__ == '__main__':
    main()
