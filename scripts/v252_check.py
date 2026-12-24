#!/usr/bin/env python3
"""v252 — P1(IAP 문서 최신화)·P2(공개 배포 노출 축소) 검증.

P1: docs/PLAY_IAP_SKUS.md 의 금화 수량·스킨·비서 효과가 js/iap.js·js/v107.js 와 일치.
P2: robots.txt 존재, 프로덕션 QA/테스트 훅 비활성(ADMIN_LOCKED·IAP_TEST·AD_TEST),
    부팅 pageerror 0, 구세이브(신규 필드 제거본) 로드·돈 무변화.
"""
import os, re, json, functools, http.server, socketserver, threading
from playwright.sync_api import sync_playwright
HERE = os.path.dirname(os.path.abspath(__file__)); REPO = os.path.dirname(HERE)
PORT = int(os.environ.get('DS_PORT', '9852')); BASE = 'http://127.0.0.1:%d/' % PORT
KEY = 'dot-soccer-v3-save'
class HX(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a): pass

def static_checks():
    doc = open(os.path.join(REPO, 'docs/PLAY_IAP_SKUS.md'), encoding='utf-8').read()
    iap = open(os.path.join(REPO, 'js/iap.js'), encoding='utf-8').read()
    out = {}
    packs = re.findall(r"\{ id: '(gold_\d+)', price: (\d+), gold: (\d+)", iap)
    out['goldPacks'] = packs
    for pid, price, gold in packs:
        row = '| 금화 %s | `%s` | 소모성 · 반복 | %s원 |' % (
            format(int(gold), ','), pid, format(int(price), ','))
        assert row in doc, row
    for stale in ('금화 17,500', '금화 35,000', '금화 75,000', '스킨 8종', '골 폭죽 스킨 4종'):
        assert stale not in doc, stale
    for needle in ('skin_fire_gold', '골 폭죽 스킨 5종', '스킨 9종',
                   '경기 EXP +6%', '스폰서 수입 +4%', '시즌 상금 +3%',
                   '훈련 성장 +8%', '팬 획득 +12%'):
        assert needle in doc, needle
    # 다른 상품 가격 대조 (문서 = 코드)
    for needle in ('starter_900', 'sec_bundle', 'pass_30d', 'personality_ticket',
                   'owner_pack'):
        assert needle in doc and needle in iap, needle
    assert 'slot_2' in doc and "'slot_' + n" in iap  # 슬롯 id는 코드에서 생성
    robots = open(os.path.join(REPO, 'robots.txt'), encoding='utf-8').read()
    for p in ('/HANDOFF.md', '/scripts/', '/docs/', '/preview/', '/browser/', '/workers/'):
        assert 'Disallow: ' + p in robots, p
    for f in ('index.html', 'sw.js', 'manifest.webmanifest'):
        s = open(os.path.join(REPO, f), encoding='utf-8').read()
        assert 'v=252&b=284' in s and 'v=251' not in s, f
    game = open(os.path.join(REPO, 'js/game.js'), encoding='utf-8').read()
    assert 'var ADMIN_LOCKED = true' in game
    assert 'var IAP_TEST = false' in iap and 'var AD_TEST = false' in iap
    out['static'] = 'ok'
    return out

def main():
    res = static_checks()
    socketserver.TCPServer.allow_reuse_address = True
    srv = socketserver.ThreadingTCPServer(('127.0.0.1', PORT), functools.partial(HX, directory=REPO))
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    errs = []
    with sync_playwright() as pw:
        br = pw.chromium.launch(
            executable_path='/home/hatch/.cache/ms-playwright/chromium-1260/chrome-linux64/chrome',
            args=['--no-sandbox', '--disable-dev-shm-usage'])
        ctx = br.new_context(viewport={'width': 844, 'height': 390})
        pg = ctx.new_page(); pg.on('pageerror', lambda e: errs.append(str(e)[:160]))
        pg.goto(BASE + '?notitle=1&noopening=1', wait_until='load')
        pg.wait_for_timeout(2200)
        res['boot'] = pg.evaluate("""() => ({
          gold: DS.IAP.goldPacks(),
          sku: DS.IAP.skuTable().filter(p => p.sku.indexOf('gold_') === 0 || p.sku.indexOf('skin_') === 0),
          adminOn: DS.game.admin.on(), adminSet: DS.game.admin.set(),
          iapTest: DS.IAP.TEST, money: DS.game.state().money })""")
        assert [g['gold'] for g in res['boot']['gold']] == [5000, 15000, 27500, 55000]
        assert len([p for p in res['boot']['sku'] if p['sku'].startswith('skin_')]) == 9
        assert res['boot']['adminOn'] is False and res['boot']['adminSet'] is False
        assert res['boot']['iapTest'] is False
        # 구세이브: 신규 필드 제거본 재로드, 돈 무변화
        seed = pg.evaluate("""() => { const raw = localStorage.getItem('%s');
          const s = JSON.parse(raw); delete s.fac2; delete s.phil246; delete s.matchPend250;
          return {raw: JSON.stringify(s), money: s.money}; }""" % KEY)
        ctx2 = br.new_context(viewport={'width': 390, 'height': 844})
        pg2 = ctx2.new_page(); pg2.on('pageerror', lambda e: errs.append(str(e)[:160]))
        pg2.add_init_script("try{localStorage.setItem(%s,%s)}catch(e){}"
                            % (json.dumps(KEY), json.dumps(seed['raw'])))
        pg2.goto(BASE + '?notitle=1&noopening=1', wait_until='load')
        pg2.wait_for_timeout(2200)
        res['oldSaveMoney'] = pg2.evaluate("() => DS.game.state().money")
        assert res['oldSaveMoney'] == seed['money'], (res['oldSaveMoney'], seed['money'])
        br.close()
    res['pageerrors'] = errs
    assert not errs, errs
    print(json.dumps(res, ensure_ascii=False, indent=1))
    print('v252_check PASS')

if __name__ == '__main__':
    main()
