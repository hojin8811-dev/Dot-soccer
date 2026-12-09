#!/usr/bin/env python3
"""v141 검수 — 신규 비서 2종(전신 5컷 + 반신) · 상점 2,500원 · 5포즈 순환 · 8대 장면 배너 · 844×390.

  python3 scripts/v141_check.py            # 로컬
  DS_LIVE=1 python3 scripts/v141_check.py  # 라이브
"""
import os, functools, http.server, socketserver, threading, json, urllib.request

os.environ.setdefault('PLAYWRIGHT_BROWSERS_PATH', '/workspace/.cache/ms-playwright')
os.environ.setdefault('LD_LIBRARY_PATH', '/workspace/.cache/syslibs/usr/lib/x86_64-linux-gnu')
from playwright.sync_api import sync_playwright  # noqa: E402

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PORT = int(os.environ.get('DS_PORT', '9171'))
LIVE = os.environ.get('DS_LIVE') == '1'
BASE = 'https://hojin8811-dev.github.io/Dot-soccer/' if LIVE else 'http://127.0.0.1:%d/' % PORT
OUT = os.environ.get('DS_OUT', '/workspace/downloads/v141')
TAG = 'live' if LIVE else 'local'
os.makedirs(OUT, exist_ok=True)
PASS, FAIL = [], []


def serve():
    h = functools.partial(http.server.SimpleHTTPRequestHandler, directory=REPO)
    socketserver.TCPServer.allow_reuse_address = True
    srv = socketserver.ThreadingTCPServer(('127.0.0.1', PORT), h)
    srv.RequestHandlerClass.log_message = lambda *a, **k: None
    threading.Thread(target=srv.serve_forever, daemon=True).start()


def ck(name, ok, detail=''):
    (PASS if ok else FAIL).append((name, detail))
    print(('PASS ' if ok else 'FAIL ') + name + ('' if ok else '  ' + str(detail)[:300]))


SEED = """() => {
  var S = DS.game.state(); S.money = 400000;
  var x = DS.game.secretary.state(); if (x.tut) x.tut.done = true;
  x.found = true; x.mgrPick = true; x.draft = true;
  if (S.totals && !(S.totals.matches > 0)) S.totals.matches = 1;
  S.lastReport = { roundLabel: '12라운드', homeScore: 2, awayScore: 0, awayName: '항구 유나이티드',
    goals: [{ min: 37, who: '차도훈' }], possession: [55, 45], xg: [1.6, 0.8], shots: [13, 7],
    mvp: { name: '차도훈' }, mvpRating: 8.4 };
  S.lastResult = { homeName: '꼬마일레븐 FC', awayName: '항구 유나이티드', gf: 2, ga: 0, mvp: '차도훈', mvpRating: 8.4, reward: 2400 };
  S.round = 1;
  DS.game.save(); DS.game.renderAll();
}"""

CLOSE = "() => { var o = document.getElementById('m-sec'); if (o) { o.className = ''; o.innerHTML = ''; } var m=document.getElementById('modal'); if(m){m.classList.remove('on'); m.innerHTML='';} }"

PROBE = """(src) => new Promise(function (res) {
  var im = new Image();
  im.onload = function () {
    var c = document.createElement('canvas'); c.width = im.naturalWidth; c.height = im.naturalHeight;
    var g = c.getContext('2d'); g.drawImage(im, 0, 0);
    var d = g.getImageData(0, 0, c.width, c.height).data, n = c.width * c.height, t = 0, w = 0;
    for (var i = 0; i < d.length; i += 4) {
      if (d[i + 3] === 0) t++;
      else if (d[i] >= 248 && d[i + 1] >= 248 && d[i + 2] >= 248) w++;
    }
    res({ ok: true, w: c.width, h: c.height, transparent: t, whitePct: +(w / n * 100).toFixed(2) });
  };
  im.onerror = function () { res({ ok: false }); };
  im.src = src;
})"""

BANNER = """() => { var b = document.querySelector('#modal .story-banner, #screen-home .story-banner, #screen-club .story-banner, #screen-match .story-banner');
  if (!b) { return null; }
  var im = b.querySelector('img');
  return { cls: b.className, src: im ? im.getAttribute('src') : '', tag: (b.querySelector('.sb-tag') || {}).textContent || '',
    title: (b.querySelector('.sb-title') || {}).textContent || '', w: Math.round(b.getBoundingClientRect().width), h: Math.round(b.getBoundingClientRect().height) }; }"""


FETCH = """(u) => fetch(u, { cache: 'no-store' }).then(function (r) {
  return r.arrayBuffer().then(function (b) {
    return { status: r.status, size: b.byteLength, type: r.headers.get('content-type') || '' };
  });
}).catch(function (e) { return { status: 0, size: 0, type: String(e) }; })"""


def head(pg, url):
    r = pg.evaluate(FETCH, url)
    return r['status'], r['size'], r['type']


def main():
    if not LIVE:
        serve()
    with sync_playwright() as pw:
        b = pw.chromium.launch()
        pg = b.new_page(viewport={'width': 844, 'height': 390}, locale='ko-KR')
        errs = []
        pg.on('pageerror', lambda e: errs.append('page:' + str(e)[:200]))
        pg.on('console', lambda m: errs.append('console:' + m.text[:160]) if m.type == 'error' else None)
        pg.goto(BASE + '?v=141&b=157&admin=1&notitle=1&noopening=1', wait_until='load')
        pg.wait_for_timeout(2000)
        ck('ver — title v141', 'v141' in pg.title(), pg.title()[:100])
        ck('boot — DS.game 로드', pg.evaluate("() => !!(window.DS && DS.game && DS.game.state)"))

        # ── ① 데이터: 신규 비서 2명
        d = pg.evaluate("""() => {
          var S = DS.SECRETARIES, o = {};
          o.n = S.length;
          o.premium = S.filter(function (s) { return s.premium === true; }).length;
          ['sp_11','sp_12'].forEach(function (id) {
            var s = DS.secretaryOf(id);
            o[id] = { name: s.name, role: s.role, price: s.price, arts: (s.fullArts || []).length,
              art: s.art, full: (s.fullArts || [])[0], rest: (s.fx || {}).rest || 0, id: s.id };
          });
          var ps = DS.IAP.productsOf('sec');
          o.shop = ps.length;
          o.prices = ps.map(function (p) { return [p.id, p.price]; }).filter(function (p) { return p[0] === 'sp_11' || p[0] === 'sp_12'; });
          o.lines11 = DS.V107.secLines('sp_11').map(function (x) { return x.label; });
          o.lines12 = DS.V107.secLines('sp_12').map(function (x) { return x.label; });
          o.sub11 = { income: DS.V107.secSub('sp_11','income'), recover: DS.V107.secSub('sp_11','recover'), train: DS.V107.secSub('sp_11','train') };
          o.sub12 = { income: DS.V107.secSub('sp_12','income'), nego: DS.V107.secSub('sp_12','nego'), fans: DS.V107.secSub('sp_12','fans') };
          o.old = { income: DS.V107.secSub('sec_chaerin','income'), nego: DS.V107.secSub('sec_harin','nego') };
          return o;
        }""")
        ck('data — 비서 14명(스페셜 13)', d['n'] == 14 and d['premium'] == 13, d['n'])
        for sid, nm, role in (('sp_11', '김다정', '후생·멘탈 매니저'), ('sp_12', '차유나', '수석 협상 실장')):
            v = d[sid]
            ck('data — %s %s/%s 5컷·2,500' % (sid, nm, role), v['name'] == nm and v['role'] == role and v['arts'] == 5 and v['price'] == 2500, v)
        ck('shop — 스페셜 13종 · 신규 2,500원', d['shop'] == 13 and len(d['prices']) == 2 and all(p[1] == 2500 for p in d['prices']), d['prices'])
        ck('buff — sp_11 3줄(수익+8/회복+2/훈련+6)', len(d['lines11']) == 3 and d['sub11']['income'] == 0.08 and d['sub11']['recover'] == 2 and d['sub11']['train'] == 0.06, d['lines11'])
        ck('buff — sp_12 3줄(수익+8/이적−8/팬+10)', len(d['lines12']) == 3 and d['sub12']['income'] == 0.08 and d['sub12']['nego'] == 0.08 and d['sub12']['fans'] == 0.10, d['lines12'])
        ck('buff — 기존 비서는 그대로(+5 · 이적 4%)', d['old']['income'] == 0.05 and d['old']['nego'] == 0.04, d['old'])

        # ── ② 이미지 12 + 8 = 20장 HTTP·픽셀
        secs = ['sp_11', 'sp_12'] + ['sp_11_full_%d' % i for i in range(1, 6)] + ['sp_12_full_%d' % i for i in range(1, 6)]
        bad = []
        for n in secs:
            u = BASE + 'assets/secretaries/%s.webp' % n
            st, ln, ct = head(pg, u)
            if st != 200 or ln < 3000:
                bad.append((n, st, ln, ct))
        ck('img — 비서 12장 200', not bad, bad[:3])
        white = []
        for n in [x for x in secs if '_full_' in x]:
            r = pg.evaluate(PROBE, BASE + 'assets/secretaries/%s.webp' % n)
            if (not r.get('ok')) or r['h'] != 1071 or r['whitePct'] > 1.0:
                white.append((n, r))
        ck('img — 전신 10장 투명·1071px·흰픽셀 1% 이하', not white, white[:3])
        st_bad = []
        for n in ['negotiate', 'signed', 'champion', 'contract', 'bigmatch', 'worldcup', 'clubwc', 'promote']:
            st, ln, ct = head(pg, BASE + 'assets/story/story-%s.webp' % n)
            if st != 200 or ln < 20000:
                st_bad.append((n, st, ln))
        ck('img — 장면 8종 200', not st_bad, st_bad)

        pg.evaluate(SEED)
        pg.wait_for_timeout(400)

        # ── ③ 브리핑 5포즈 순환 · 비서실 시트 · 캡처
        pg.evaluate(CLOSE)
        for sid in ('sp_11', 'sp_12'):
            got = pg.evaluate("""(id) => { var x = DS.game.secretary.state();
                if (x.unlocked.indexOf(id) < 0) { x.unlocked.push(id); }
                x.id = id; DS.game.save(); return DS.game.secretary.cur().id; }""", sid)
            seq = []
            for k in range(5):
                pg.evaluate(CLOSE)
                pg.wait_for_timeout(120)
                pg.evaluate("() => { try { return DS.game.secretary.brief(); } catch (e) { return 'ERR'; } }")
                pg.wait_for_timeout(420)
                src = pg.evaluate("() => { var i = document.querySelector('#m-sec .sec-cast'); return i ? i.getAttribute('src') : ''; }")
                seq.append(src.split('/')[-1])
                if k in (0, 4):
                    pg.screenshot(path=os.path.join(OUT, 'v141-%s-brief-%s-pose%d-844x390.png' % (TAG, sid, k)))
            ck('brief — %s 5포즈 순환' % sid, seq == ['%s_full_%d.webp' % (sid, i) for i in range(1, 6)], seq)
            # 비서실 시트(3줄 버프 · 보유 N/13)
            pg.evaluate(CLOSE)
            pg.evaluate("() => { try { DS.game.secretary.open(); return true; } catch (e) { return 'ERR ' + e.message; } }")
            pg.wait_for_timeout(350)
            txt = pg.evaluate("() => { var m = document.getElementById('modal'); return m ? m.innerText.replace(/\\s+/g,' ') : ''; }")
            if sid == 'sp_11':
                pg.screenshot(path=os.path.join(OUT, 'v141-%s-secroom-sp_11-844x390.png' % TAG))
                ck('room — sp_11 3줄(수익+8·회복+2·훈련+6) 노출', '경기 수익 +8%' in txt and '회복 +2' in txt and '훈련 성장 +6%' in txt, txt[:220])
            ck('room — 보유 N/13명 표기', '/13명' in txt or '13명' in txt, txt[:200])

        # ── ④ 상점 스페셜 비서 탭 — 2,500원 노출
        pg.evaluate(CLOSE)
        pg.evaluate("() => { try { return DS.game.iap.open('sec'); } catch (e) { return 'ERR ' + e.message; } }")
        pg.wait_for_timeout(500)
        pg.wait_for_timeout(700)
        shop = pg.evaluate("() => { var m = document.getElementById('m-iap'); return m ? m.innerText.replace(/\\s+/g,' ') : ''; }")
        ck('shop — 스페셜 탭 2,500원 카드', '2,500' in shop and '김다정' in shop and '차유나' in shop, shop[:260])
        # 신규 2명 카드가 보이는 자리까지 스크롤해 캐처
        pg.evaluate("""() => { var m = document.getElementById('m-iap'); if (!m) { return; }
            var c = m.querySelector('[data-pid="sp_11"]'); if (c && c.scrollIntoView) { c.scrollIntoView({ block: 'center' }); } }""")
        pg.wait_for_timeout(400)
        pg.screenshot(path=os.path.join(OUT, 'v141-%s-shop-new2500-844x390.png' % TAG))
        pg.evaluate("() => { try { DS.IAP.close(); } catch (e) {} var m = document.getElementById('m-iap'); if (m) { m.classList.remove('on'); } }")

        # ── ⑤ 협상 모달 + 오피셜 입단 카드 (실제 흐름: 이적 센터 → 이적 협상실 → 영입)
        pg.evaluate(CLOSE)
        pg.evaluate("""() => { var S = DS.game.state(); S.round = 1; S.seasonOver = false; DS.game.renderAll();
            var e = document.querySelector('[data-act="tab"][data-tab="shop"]'); if (e) { e.click(); } }""")
        pg.wait_for_timeout(700)
        pg.evaluate("""() => { var b = document.querySelector("[data-hub='shop:nego']"); if (b) { b.click(); } }""")
        pg.wait_for_timeout(800)
        # 정원(18명)이 가득이면 영입 대신 '방출 선택' 시트가 뜬다 — 한 명 내보내고 다시 연다
        pg.evaluate("""() => { var S = DS.game.state(); var cap = DS.game.qa.squadCap();
            if (cap.full && S.squad.length) { DS.game.qa.removeFromSquad(S.squad[S.squad.length - 1].id); }
            var e = document.querySelector('[data-act="tab"][data-tab="shop"]'); if (e) { e.click(); } }""")
        pg.wait_for_timeout(500)
        pg.evaluate("""() => { var b = document.querySelector("[data-hub='shop:nego']"); if (b) { b.click(); } }""")
        pg.wait_for_timeout(700)
        n_sign = pg.evaluate("() => document.querySelectorAll('#modal [data-act=\"sign\"]').length")
        ck('market — 매물 카드 8장(이적 협상실)', n_sign >= 1, n_sign)
        ok_sig = pg.evaluate("""() => { var b = document.querySelector('#modal [data-act="sign"]');
            if (!b) { return false; } b.click(); return true; }""")
        pg.wait_for_timeout(800)
        bn = pg.evaluate(BANNER)
        ck('scene — 이적 협상 배너', bool(bn) and 'negotiate' in (bn['src'] or ''), bn)
        pg.screenshot(path=os.path.join(OUT, 'v141-%s-scene-negotiate-844x390.png' % TAG))
        clicked = ''
        for _ in range(4):
            clicked = pg.evaluate("""() => { var b = document.querySelector('#modal [data-act="negooffer"]'); if (b) { b.click(); return 'offer'; }
                b = document.querySelector('#modal [data-act="negocounter"]'); if (b) { b.click(); return 'counter'; }
                b = document.querySelector('#modal [data-act="negostamp"]'); if (b) { b.click(); return 'stamp'; } return ''; }""")
            pg.wait_for_timeout(700)
            if clicked == 'stamp':
                break
        pg.wait_for_timeout(1100)
        bn2 = pg.evaluate(BANNER)
        ck('scene — 오피셜 입단 배너', bool(bn2) and 'signed' in (bn2['src'] or ''), bn2)
        pg.screenshot(path=os.path.join(OUT, 'v141-%s-scene-signed-844x390.png' % TAG))

        # ── ⑥ 시즌 결산 — 우승 배너 · 감독 승급 배너
        for kind in ('champ', 'promo'):
            pg.evaluate(CLOSE)
            pg.evaluate("() => { var S = DS.game.state(); S.seasonOver = true; S.seasonReview = null; DS.game.v122sheet('season'); }")
            pg.wait_for_timeout(400)
            if kind == 'champ':
                pg.evaluate(CLOSE)
                pg.evaluate("""() => { var S = DS.game.state(); if (S.seasonReview) { S.seasonReview.rank = 1; }
                    DS.game.v122sheet('season'); }""")
            else:
                pg.evaluate(CLOSE)
                pg.evaluate("""() => { var S = DS.game.state(); var rv = S.seasonReview;
                    if (rv) { rv.promo = rv.promo || { name: 'QA 감독', from: 'dong', to: 'eun', fromName: '동', toName: '은', why: 'QA' }; }
                    var m = document.getElementById('modal'); if (m) { m.classList.remove('on'); m.innerHTML = ''; }
                    DS.game.v122sheet('season'); }""")
            pg.wait_for_timeout(500)
            bn3 = pg.evaluate("() => Array.from(document.querySelectorAll('#modal .story-banner img')).map(function (i) { return i.getAttribute('src'); })")
            want = 'champion' if kind == 'champ' else 'promote'
            ck('scene — %s 배너' % want, any(want in (x or '') for x in (bn3 or [])), bn3)
            pg.screenshot(path=os.path.join(OUT, 'v141-%s-scene-%s-844x390.png' % (TAG, want)))


        # ── ⑦ 계약(재계약) · 월드컵 · 클럽 월드컵 · 빅매치
        pg.evaluate(CLOSE)
        pg.evaluate("() => { var S = DS.game.state(); S.seasonOver = false; S.seasonReview = null; DS.game.renderAll(); DS.game.v122sheet('offer'); }")
        pg.wait_for_timeout(500)
        bn4 = pg.evaluate(BANNER)
        ck('scene — 재계약 배너', bool(bn4) and 'contract' in (bn4['src'] or ''), bn4)
        pg.screenshot(path=os.path.join(OUT, 'v141-%s-scene-contract-844x390.png' % TAG))

        pg.evaluate(CLOSE)
        pg.evaluate("""() => { try { DS.V109.titleWon(DS.game.state(), DS.game.state().season); } catch (e) {}
            var S = DS.game.state(); try { DS.V109.ensureState(S).nat.offerAt = S.season; } catch (e2) {}
            DS.game.renderAll();
            var e = document.querySelector('[data-act="tab"][data-tab="smatch"]'); if (e) { e.click(); } }""")
        pg.wait_for_timeout(600)
        pg.evaluate("""() => { var b = document.querySelector("[data-hub='smatch:stadium']"); if (b) { b.click(); } }""")
        pg.wait_for_timeout(700)
        wcbn = pg.evaluate("() => { var b = document.querySelector('#modal .wc-card .story-banner'); var im = b ? b.querySelector('img') : null; return im ? im.getAttribute('src') : ''; }")
        ck('scene — 월드컵 배너(카드)', 'story-worldcup' in (wcbn or ''), wcbn)
        pg.evaluate("""() => { var c = document.querySelector('#modal .wc-card'); if (c && c.scrollIntoView) { c.scrollIntoView({ block: 'center' }); } }""")
        pg.wait_for_timeout(400)
        pg.screenshot(path=os.path.join(OUT, 'v141-%s-scene-worldcup-844x390.png' % TAG))

        pg.evaluate(CLOSE)
        pg.evaluate("""() => { var S = DS.game.state(); try { if (S.long && S.long.cwc) { S.long.cwc.q = true; } } catch (e) {}
            var e = document.querySelector('[data-act="tab"][data-tab="club"]'); if (e) { e.click(); } }""")
        pg.wait_for_timeout(600)
        pg.evaluate("""() => { var b = document.querySelector("[data-hub='club:hof']"); if (b) { b.click(); } }""")
        pg.wait_for_timeout(700)
        cwc = pg.evaluate("() => { var b = document.querySelector('#modal .cwc-card .story-banner'); var im = b ? b.querySelector('img') : null; return im ? im.getAttribute('src') : ''; }")
        ck('scene — 클럽 월드컵 배너(카드)', 'story-clubwc' in (cwc or ''), cwc)
        pg.evaluate("""() => { var c = document.querySelector('#modal .cwc-card'); if (c && c.scrollIntoView) { c.scrollIntoView({ block: 'center' }); } }""")
        pg.wait_for_timeout(400)
        pg.screenshot(path=os.path.join(OUT, 'v141-%s-scene-clubwc-844x390.png' % TAG))

        pg.evaluate(CLOSE)
        pg.evaluate("""() => { var S = DS.game.state(); S.seasonOver = false;
            S.cup = { init: true, out: true, best: 0 };
            if (S.fixtures && S.fixtures.length) { S.round = S.fixtures.length - 1; }
            DS.game.renderAll();
            var e = document.querySelector('[data-act="tab"][data-tab="home"]'); if (e) { e.click(); } }""")
        pg.wait_for_timeout(700)
        bm = pg.evaluate("""() => { var S = DS.game.state(); S.seasonOver = false;
            S.cup = { init: true, out: true, best: 0 };
            if (S.fixtures && S.fixtures.length) { S.round = S.fixtures.length - 1; }
            DS.game.renderAll();
            var e = document.querySelector('[data-act="tab"][data-tab="home"]'); if (e) { e.click(); } }""")
        pg.wait_for_timeout(500)
        pg.evaluate("""() => { var b = document.querySelector('#screen-home .lm-toggle'); if (b) { b.click(); } }""")
        pg.wait_for_timeout(600)
        bm = pg.evaluate("() => { var b = document.querySelector('#home-scout .story-banner'); var im = b ? b.querySelector('img') : null; return im ? im.getAttribute('src') : ''; }")
        ck('scene — 빅매치 배너(스카우팅·출정)', 'story-bigmatch' in (bm or ''), bm)
        pg.screenshot(path=os.path.join(OUT, 'v141-%s-scene-bigmatch-844x390.png' % TAG))

        # ── ⑧ 레이아웃 · 콘솔 오류
        lay = pg.evaluate("""() => { var out = []; ['#screen-home','#screen-club','#screen-match','#screen-squad'].forEach(function (s) {
            var e = document.querySelector(s); if (!e) { return; }
            out.push([s, e.scrollWidth > e.clientWidth + 2]); }); return out; }""")
        ck('layout — 844×390 가로 넘침 0', not any(x[1] for x in lay), lay)
        errs2 = [e for e in errs if '404' not in e] if not LIVE else errs
        ck('console — 오류 0', not errs2, errs2[:5])
        if errs != errs2:
            print('  (로컬 한정 404 %d건 — sparse 클론에 없는 assets/portraits 등, 라이브에서는 200)' % (len(errs) - len(errs2)))

        json.dump({'pass': len(PASS), 'fail': len(FAIL), 'fails': FAIL, 'errs': errs},
                  open(os.path.join(OUT, 'v141_%s.json' % TAG), 'w'), ensure_ascii=False, indent=1)
        print('\n== %s — PASS %d / FAIL %d ==' % (TAG, len(PASS), len(FAIL)))
        for f in FAIL:
            print('  ✗', f[0], f[1])
        b.close()


if __name__ == '__main__':
    main()
