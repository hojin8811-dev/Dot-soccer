#!/usr/bin/env python3
"""v114 건물 진입형 허브 검수 — 클럽 · S매치 · 이적시장 (+ v114b 마이팀·탭 순서)
   · 세 탭이 '건물 캠퍼스' 한 화면으로 뜨고 스크롤/넘침/잘림이 0인지
   · 건물을 누르면 기존 #modal(sheet)로 열리고, 닫으면 탭·상태가 그대로인지
   · 건물 안 기능(무료 휴식 · 지금 갱신 · 선수 내놓기/철회)이 실제로 동작하는지
   · 안드로이드 뒤로가기(popstate)가 '앱 이탈' 없이 열린 건물 창만 닫는지
   · [v114b] 탭 순서 = 공식전 → 마이팀 → 클럽 → 이적시장 → S매치
   · [v114b] 마이팀 우측 패널 네 칸(포메이션·전술·지시·카드·성향·체력)이
     잘림·스크롤 없이 한 화면에 끝나고, 칩·세그먼트·버튼이 실제로 먹히는지
   · [v114b] 벤치 카드 ⓘ 배지가 선수 얼굴·이름을 덮지 않는지
   · 콘솔 오류 · __DS_ERRS 0

  python3 scripts/v114_check.py            # 로컬 844×390 (+ 740×360)
"""
import os, sys, json, threading, functools, http.server, socketserver

os.environ.setdefault('PLAYWRIGHT_BROWSERS_PATH', '/workspace/.cache/ms-playwright')
os.environ['LD_LIBRARY_PATH'] = '/workspace/work/.syslibs/root/usr/lib/x86_64-linux-gnu:/workspace/.cache/syslibs/usr/lib/x86_64-linux-gnu' + (
    ':' + os.environ['LD_LIBRARY_PATH'] if os.environ.get('LD_LIBRARY_PATH') else '')
from playwright.sync_api import sync_playwright

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
CHROME = os.environ.get('CHROME', '/workspace/.cache/ms-playwright/chromium-1255/chrome-linux64/chrome')
PORT = int(os.environ.get('PORT', '9114'))
BASE = 'http://127.0.0.1:%d' % PORT
SHOT_DIR = '/workspace/tmp/campus_prep/shots'
PASS, FAIL = [], []


def ok(name, cond, detail=''):
    (PASS if cond else FAIL).append(name)
    print(('  PASS ' if cond else '  FAIL ') + name + ((' — ' + str(detail)) if detail != '' else ''))
    return cond


class Q(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a): pass


socketserver.TCPServer.allow_reuse_address = True
srv = socketserver.TCPServer(("127.0.0.1", PORT), functools.partial(Q, directory=ROOT))
threading.Thread(target=srv.serve_forever, daemon=True).start()

SKIP_BRIEF = "()=>{var b=document.querySelector('#m-sec [data-act=\\\"sectskip\\\"]'); if(b) b.click();}"
SETUP = """()=>{var S=DS.game.state();S.tut={done:true,step:0,runs:1};S.secretary.hide=99;S.secretary.tut={done:true,step:0,runs:1};
  S.squad.forEach(p=>p.cond=100);S.condition=100;S.money=500000;DS.game.save();DS.game.renderAll();}"""


def open_page(pw, w=844, h=390):
    b = pw.chromium.launch(executable_path=CHROME)
    ctx = b.new_context(viewport={'width': w, 'height': h}, locale='ko-KR')
    pg = ctx.new_page()
    errs = []
    pg.on('pageerror', lambda e: errs.append('pageerror:' + str(e)[:300]))
    pg.on('console', lambda m: errs.append('console:' + m.text[:200])
          if (m.type == 'error' and 'Failed to load resource' not in m.text) else None)
    bad = []
    pg.on('response', lambda r: bad.append(str(r.status) + ' ' + r.url.split('127.0.0.1:%d' % PORT)[-1])
          if r.status >= 400 else None)
    pg.goto(BASE + '/index.html?notitle=1&noopening=1&lang=ko', wait_until='domcontentloaded')
    pg.wait_for_timeout(2600)
    try:
        pg.evaluate("()=>{try{DS.game.secretary.found.open();DS.game.secretary.found.skip();}catch(e){}}")
    except Exception:
        pass
    pg.wait_for_timeout(1500)
    try:
        pg.evaluate(SKIP_BRIEF)
    except Exception:
        pass
    pg.wait_for_timeout(300)
    pg.evaluate(SETUP)
    pg.wait_for_timeout(300)
    return b, pg, errs, bad


def E(pg, js, *args):
    return pg.evaluate(js, *args) if args else pg.evaluate(js)


def shot(pg, name):
    os.makedirs(SHOT_DIR, exist_ok=True)
    try:
        pg.evaluate("()=>{var t=document.getElementById('toast'); if(t){t.className='';t.innerHTML='';}}")
    except Exception:
        pass
    pg.wait_for_timeout(120)
    pg.screenshot(path=os.path.join(SHOT_DIR, name + '.png'))


def clear(pg):
    E(pg, """()=>{try{DS.game.closeModal();}catch(e){}
      if(window.DS && DS.Hub) DS.Hub.close();
      document.querySelectorAll('#m-sec.on,#m-overlay.on,#modal.on,#opening.on').forEach(function(el){el.classList.remove('on'); if(el.id==='modal'){el.innerHTML='';}});}""")


def tab(pg, t):
    E(pg, "(t)=>{document.querySelector('.tabbar button[data-tab=\"'+t+'\"]').click();}", t)
    pg.wait_for_timeout(320)


def click_hub(pg, zone, key):
    E(pg, "(z)=>{var b=document.querySelector('[data-hub=\"'+z+'\"]'); if(b) b.click(); return !!b;}", zone + ':' + key)
    pg.wait_for_timeout(260)


def modal_open(pg):
    return E(pg, "()=>{var m=document.getElementById('modal');return !!(m&&m.className.indexOf('on')>=0&&m.querySelector('[data-hubbody]'));}")


def modal_text(pg):
    return (E(pg, "()=>{var m=document.querySelector('#modal .sheet-body');return m?m.innerText.replace(/\\n/g,' '):'';}") or '').strip()


def modal_title(pg):
    return (E(pg, "()=>{var m=document.querySelector('#modal .sheet-head b');return m?m.innerText.trim():'';}") or '').strip()


def cur_tab(pg):
    return E(pg, "()=>{var e=document.querySelector('.screen.on');return e?e.id:'';}")


def overflow(pg):
    """화면 밖으로 나간 요소 · 스크롤 필요 여부"""
    return E(pg, """()=>{
      var main=document.getElementById('main'), sc=document.querySelector('.screen.on');
      var out=[], i, r, vw=innerWidth, vh=innerHeight;
      var els=sc.querySelectorAll('*');
      for(i=0;i<els.length;i++){
        r=els[i].getBoundingClientRect();
        if(r.width>0&&r.height>0&&(r.right>vw+0.5||r.bottom>vh+0.5||r.left<-0.5||r.top<-0.5)){
          out.push((els[i].className||els[i].tagName)+' '+Math.round(r.left)+','+Math.round(r.top)+' '+Math.round(r.width)+'x'+Math.round(r.height));
        }
      }
      return {scroll: main.scrollHeight - main.clientHeight, docScroll: document.documentElement.scrollHeight - document.documentElement.clientHeight, out: out.slice(0,6), n: out.length};
    }""")


def stack(pg):
    return E(pg, """()=>{var c=document.querySelector('.cp-wrap'); if(!c) return null;
      var a=[].slice.call(c.querySelectorAll('.cp-b,.cp-office')).map(function(b){var r=b.getBoundingClientRect();
        return {k:b.getAttribute('data-hub'),x:Math.round(r.left),y:Math.round(r.top),w:Math.round(r.width),h:Math.round(r.height)};});
      var over=[];for(var i=0;i<a.length;i++)for(var j=i+1;j<a.length;j++){var p=a[i],q=a[j];
        if(p.x<q.x+q.w-1&&q.x<p.x+p.w-1&&p.y<q.y+q.h-1&&q.y<p.y+p.h-1) over.push(p.k+'/'+q.k);}
      return {items:a, overlap:over};}""")


CLUB = [('tactics', '전술 연구소', ['감독실', '연구']),
        ('medical', '메디컬 센터', ['팀 체력', '처방 아이템']),
        ('youth', '유소년 아카데미', ['유소년']),
        ('training', '훈련장 · 2군실', ['특훈 코스', '롤 진화', '플레잉']),
        ('hof', '명예의 전당', ['트로피', '명예의 전당'])]
SM = [('stadium', '스페셜 매치 경기장', ['S매치 시작', '이용권 충전']),
      ('arena', '주간 챌린지 아레나', ['테마 챌린지', '챌린지 타워']),
      ('hall', 'S매치 전적 · 배지관', ['통산 전적', '배지'])]
MK = [('nego', '이적 협상실', ['영입', '협상']),
      ('scout', '스카우트 사무소', ['지금 갱신', '파견']),
      ('out', '방출 · 계약 창구', ['선수 방출', '내놓기'])]

with sync_playwright() as pw:
    print('\n[1] 로드 · 새 파일 · 세 탭 허브')
    b, pg, errs, bad = open_page(pw)
    ok('js/v114.js 로드 (DS.Hub · DS.Zone)', E(pg, "()=>!!(window.DS&&DS.Hub&&DS.Zone&&DS.Zone.body)"))
    ok('css/v114.css 적용', E(pg, "()=>!!document.querySelector('link[href*=\"v114.css\"]')"))
    ok('건물 그림 11종 HTTP 200', len([x for x in bad if 'buildings' in x]) == 0, bad[:3])

    for zone, key, tb in (('club', 'club', 'club'), ('smatch', 'smatch', 'smatch'), ('shop', 'shop', 'shop')):
        tab(pg, tb)
        info = stack(pg)
        ok('[%s] 캠퍼스 타일 수 = %d' % (zone, 6 if zone == 'club' else 3), bool(info) and len(info['items']) == (6 if zone == 'club' else 3),
           len(info['items']) if info else None)
        ok('[%s] 타일 겹침 0' % zone, bool(info) and not info['overlap'], info and info['overlap'])
        ov = overflow(pg)
        ok('[%s] 한 화면 완결 (main 스크롤 0 · 문서 스크롤 0)' % zone, ov['scroll'] <= 0 and ov['docScroll'] <= 0, ov)
        ok('[%s] 화면 밖으로 나간 요소 0' % zone, ov['n'] == 0, ov['out'])
        ok('[%s] 탭 유지' % zone, cur_tab(pg) == 'screen-' + zone, cur_tab(pg))
        shot(pg, 'v114-%s-campus-844x390' % zone)

    print('\n[2] 클럽 5건물 + 사무국 — 열고 닫기 · 본문 확인')
    tab(pg, 'club')
    for key, nm, need in CLUB:
        click_hub(pg, 'club', key)
        t, tx = modal_title(pg), modal_text(pg)
        ok('전술' if key == 'tactics' else nm + ' 열림', modal_open(pg) and nm.split(' ')[0] in t, t)
        for w in need:
            ok('  본문에 "%s"' % w, w in tx)
        shot(pg, 'v114-club-%s-844x390' % key)
        E(pg, "()=>{document.querySelector('#modal .sheet-head .x').click();}")
        pg.wait_for_timeout(220)
        ok('  닫으면 캠퍼스로 복귀 · 클럽 탭 유지', (not modal_open(pg)) and cur_tab(pg) == 'screen-club' and bool(E(pg, "()=>!!document.querySelector('.cp-wrap')")))

    click_hub(pg, 'club', 'office')
    tx = modal_text(pg)
    ok('구단 사무국 열림', modal_open(pg) and '구단 꾸미기' in tx and '스킨' in tx, modal_title(pg))
    shot(pg, 'v114-club-office-844x390')
    clear(pg)
    pg.wait_for_timeout(200)

    print('\n[3] S매치 3건물 — 전적·배지관 · 플레잉 코치 이동 확인')
    tab(pg, 'smatch')
    for key, nm, need in SM:
        click_hub(pg, 'smatch', key)
        tx = modal_text(pg)
        ok(nm + ' 열림', modal_open(pg) and nm.split(' ')[0] in modal_title(pg), modal_title(pg))
        for w in need:
            ok('  본문에 "%s"' % w, w in tx)
        shot(pg, 'v114-smatch-%s-844x390' % key)
        clear(pg)
        pg.wait_for_timeout(160)
    click_hub(pg, 'smatch', 'stadium')
    tx = modal_text(pg)
    ok('S매치에서 베테랑 플레잉 코치 제거', '플레잉 코치' not in tx, '플레잉' if '플레잉' in tx else '')
    clear(pg)
    tab(pg, 'club')
    click_hub(pg, 'club', 'training')
    ok('클럽 > 훈련장에 플레잉 코치 이동', '플레잉' in modal_text(pg))
    clear(pg)
    pg.wait_for_timeout(160)

    print('\n[4] 이적시장 3건물')
    tab(pg, 'shop')
    for key, nm, need in MK:
        click_hub(pg, 'shop', key)
        tx = modal_text(pg)
        ok(nm + ' 열림', modal_open(pg) and nm.split(' ')[0] in modal_title(pg), modal_title(pg))
        for w in need:
            ok('  본문에 "%s"' % w, w in tx)
        shot(pg, 'v114-shop-%s-844x390' % key)
        clear(pg)
        pg.wait_for_timeout(160)

    print('\n[5] 건물 안 기능이 실제로 도는지 (메디컬 휴식 · 스카우트 갱신 · 방출 내놓기/철회)')
    tab(pg, 'club')
    E(pg, "()=>{var S=DS.game.state();S.squad.forEach(function(p){p.cond=60;});S.condition=60;S.restRound=-1;DS.game.renderAll();}")
    click_hub(pg, 'club', 'medical')
    before = E(pg, "()=>DS.game.state().condition")
    rested = E(pg, """()=>{var b=document.querySelector('#modal [data-act=\"condrest\"]'); if(!b||b.disabled) return 'no-btn'; b.click(); return 'ok';}""")
    pg.wait_for_timeout(400)
    after = E(pg, "()=>DS.game.state().condition")
    ok('무료 휴식 버튼 동작 · 창 유지 · 체력 상승', rested == 'ok' and after > before and modal_open(pg), '%s→%s %s' % (before, after, rested))
    ok('휴식 뒤 본문 자동 갱신 (사용함 표기)', '사용함' in modal_text(pg))
    shot(pg, 'v114-fn-medical-rest-844x390')
    clear(pg)

    tab(pg, 'shop')
    click_hub(pg, 'shop', 'scout')
    m0 = E(pg, "()=>DS.game.state().money")
    E(pg, """()=>{var b=document.querySelector('#modal [data-act=\"mktrefresh\"]'); if(b&&!b.disabled) b.click();}""")
    pg.wait_for_timeout(500)
    m1 = E(pg, "()=>DS.game.state().money")
    ok('스카우트 지금 갱신 = 비용 차감', isinstance(m0, int) and isinstance(m1, int) and m1 < m0, '%s→%s' % (m0, m1))
    ok('갱신 뒤 창 유지', modal_open(pg))
    clear(pg)

    click_hub(pg, 'shop', 'out')
    E(pg, """()=>{var b=document.querySelector('#modal [data-act=\"list\"]'); if(b&&!b.disabled) b.click();}""")
    pg.wait_for_timeout(450)
    listed = E(pg, "()=>{var t=DS.game.state().transfer; return t&&t.myListings?t.myListings.length:0;}")
    ok('선수 내놓기 동작 (내 매물 1명)', listed == 1, listed)
    E(pg, """()=>{var b=document.querySelector('#modal [data-act=\"unlist\"]'); if(b) b.click();}""")
    pg.wait_for_timeout(450)
    ok('내놓기 철회 동작 (내 매물 0명)', E(pg, "()=>{var t=DS.game.state().transfer; return t&&t.myListings?t.myListings.length:-1;}") == 0)
    clear(pg)

    print('\n[6] 안드로이드 뒤로가기 — 열린 건물 창만 닫히고 앱·탭은 그대로')
    tab(pg, 'club')
    click_hub(pg, 'club', 'tactics')
    url0 = pg.url
    ok('건물 창 열림', modal_open(pg))
    pg.go_back()
    pg.wait_for_timeout(500)
    ok('뒤로가기 1회 → 건물 창만 닫힘', not modal_open(pg))
    ok('  앱 이탈 없음 (같은 주소 · 게임 살아 있음)', pg.url.split('?')[0] == url0.split('?')[0] and bool(E(pg, "()=>!!(window.DS&&DS.game&&DS.game.state())")))
    ok('  클럽 탭 유지', cur_tab(pg) == 'screen-club', cur_tab(pg))
    pg.go_back()
    pg.wait_for_timeout(450)
    ok('뒤로가기 2회 → 홈 탭(기존 동작 그대로)', cur_tab(pg) == 'screen-home', cur_tab(pg))
    # 이적시장에서도 같은지
    tab(pg, 'shop')
    click_hub(pg, 'shop', 'nego')
    pg.go_back()
    pg.wait_for_timeout(450)
    ok('이적시장 건물도 뒤로가기 = 창만 닫힘', (not modal_open(pg)) and cur_tab(pg) == 'screen-shop', cur_tab(pg))

    print('\n[7] 안쪽 시트(선수 상세)를 닫으면 보던 건물로 복귀')
    tab(pg, 'shop')
    click_hub(pg, 'shop', 'nego')
    E(pg, """()=>{var b=document.querySelector('#modal [data-act=\"player\"]'); if(b) b.click();}""")
    pg.wait_for_timeout(420)
    inner = E(pg, "()=>{var m=document.getElementById('modal');return !!(m&&m.querySelector('.sheet')&&!m.querySelector('[data-hubbody]'));}")
    ok('선수 상세 시트 열림', inner)
    shot(pg, 'v114-inner-player-844x390')
    E(pg, "()=>{var x=document.querySelector('#modal .sheet-head .x'); if(x) x.click();}")
    pg.wait_for_timeout(420)
    ok('닫으면 이적 협상실로 복귀', modal_open(pg) and '이적 협상실' in modal_title(pg), modal_title(pg))
    clear(pg)

    print('\n[8] 새 동선에서 기존 콘텐츠·흐름이 그대로인지')
    ok('콘솔 오류 0 (지금까지)', len(errs) == 0, errs[:3])
    # v112 감독실(한마디·소개) → 전술 연구소 안에서 그대로 보인다
    tab(pg, 'club')
    click_hub(pg, 'club', 'tactics')
    E(pg, "()=>{var e=document.querySelector('#modal [data-act=\"mgrmodal\"]'); if(e) e.click();}")
    pg.wait_for_timeout(700)
    room = (E(pg, "()=>{var t=document.querySelector('#modal .sheet'); return t?t.innerText.replace(/\\n/g,' '):'';}") or '')
    lines = E(pg, "()=>DS.game.qa.v112.managers().map(function(m){return m.line})") or []
    ok('v112 감독실(한마디/소개) — 전술 연구소 안에서 노출', any(l[:12] in room for l in lines), room[:80])
    shot(pg, 'v114-fn-manager-room-844x390')
    clear(pg)
    # 킥오프가 그대로 돌아가는지(탭 개편이 경기 흐름을 막지 않는지)
    tab(pg, 'home')
    E(pg, "()=>{var S=DS.game.state(); S.squad.forEach(function(p){p.cond=100;}); S.condition=100; DS.game.renderAll();}")
    pg.wait_for_timeout(250)
    kick = E(pg, "()=>{var b=document.querySelector('#screen-home [data-act=\"kickoff\"]'); if(!b) return 'none'; b.click(); return 'ok';}")
    pg.wait_for_timeout(1600)
    live = E(pg, "()=>{var s=document.getElementById('screen-match'); return !!(s&&s.className.indexOf('on')>=0);}") or E(pg, "()=>{var m=document.getElementById('modal');return !!(m&&m.className.indexOf('on')>=0);}")
    ok('킥오프 → 경기 화면(또는 체력 게이트 창) 진입', kick in ('ok', 'none') and live, '%s %s' % (kick, live))
    shot(pg, 'v114-fn-kickoff-844x390')
    E(pg, "()=>{try{if(DS.Match&&DS.Match.running){DS.Match.stop();}}catch(e){} try{DS.game.closeModal();}catch(e){} DS.game.setTab('home');}")
    pg.wait_for_timeout(400)
    ok('경기 화면 이후 콘솔 오류 0', len(errs) == 0, errs[:3])
    ok('__DS_ERRS 0 (경기 포함)', E(pg, "()=>window.__DS_ERRS.length") == 0, E(pg, "()=>window.__DS_ERRS.slice(0,3)"))
    pg.close(); b.close()

    print('\n[9] 740×360 (작은 가로 화면) — 넘침·겹침 0')
    b, pg, errs2, bad2 = open_page(pw, 740, 360)
    for tb in ('club', 'smatch', 'shop'):
        tab(pg, tb)
        info = stack(pg)
        ov = overflow(pg)
        ok('[740×360] %s 겹침 0' % tb, bool(info) and not info['overlap'], info and info['overlap'])
        ok('[740×360] %s 넘침 0 · 스크롤 0' % tb, ov['n'] == 0 and ov['scroll'] <= 0, ov)
        shot(pg, 'v114-%s-campus-740x360' % tb)
    ok('[740×360] 콘솔 오류 0', len(errs2) == 0, errs2[:3])
    pg.close(); b.close()

    # ══════════════════════════════════════════════════════════════════
    # v114b — 탭 순서(공식전 → 마이팀 → 클럽 → 이적시장 → S매치)
    #        · 마이팀 우측 패널 4칸 가시성/클릭
    #        · 벤치 ⓘ 배지가 얼굴/이름을 덮지 않는지
    # ══════════════════════════════════════════════════════════════════
    ORDER = ['home', 'squad', 'club', 'shop', 'smatch']
    ORDER_KO = ['공식전', '마이팀', '클럽', '이적시장', 'S매치']

    def tablist(pg):
        return E(pg, """()=>[].slice.call(document.querySelectorAll('#tabbar button')).map(function(b){
          var r=b.getBoundingClientRect();
          return {k:b.getAttribute('data-tab'), t:(b.querySelector('span')||{}).textContent||'', y:Math.round(r.top), h:Math.round(r.height)};})""")

    def pane_metrics(pg):
        return E(pg, """()=>{
          var r=document.querySelector('#screen-squad .sq-right'), bd=document.querySelector('#screen-squad .sq-pane-body');
          if(!r||!bd) return null;
          var bb=bd.getBoundingClientRect(), over=[], i, el, q;
          var els=bd.querySelectorAll('*');
          for(i=0;i<els.length;i++){
            el=els[i]; q=el.getBoundingClientRect();
            if(q.width>0&&q.height>0&&q.bottom>bb.bottom+0.5) over.push((el.className||el.tagName)+' '+Math.round(q.bottom));
          }
          return {pane: bd.getAttribute('data-pane'),
                  bodyScroll: bd.scrollHeight-bd.clientHeight, bodyXScroll: bd.scrollWidth-bd.clientWidth,
                  rightScroll: r.scrollHeight-r.clientHeight, rightXScroll: r.scrollWidth-r.clientWidth,
                  nOver: over.length, over: over.slice(0,4)};
        }""")

    def bench_gap(pg):
        return E(pg, """()=>{
          var wraps=[].slice.call(document.querySelectorAll('#screen-squad .sq-bench .pcard-wrap'));
          function R(e){var r=e.getBoundingClientRect();return {x:r.x,y:r.y,w:r.width,h:r.height,r:r.right,b:r.bottom};}
          function hit(a,b){return a.x < b.r-0.5 && b.x < a.r-0.5 && a.y < b.b-0.5 && b.y < a.b-0.5;}
          var bad=[], n=0;
          wraps.forEach(function(w){
            var pin=w.querySelector('.pinfo'), ph=w.querySelector('.ph'), pn=w.querySelector('.pn');
            if(!pin||!ph) return;
            n++;
            var P=R(pin), H=R(ph);
            if(hit(P,H)) bad.push('얼굴 '+Math.round(P.x)+','+Math.round(P.y));
            if(pn && hit(P,R(pn))) bad.push('이름 '+Math.round(P.x)+','+Math.round(P.y));
          });
          return {n:n, bad:bad};
        }""")

    print('\n[10] 탭 순서 — 공식전 → 마이팀 → 클럽 → 이적시장 → S매치')
    b, pg, errs3, bad3 = open_page(pw)
    tl = tablist(pg)
    ok('[탭] 탭 5개 순서 = ' + ' → '.join(ORDER_KO), [x['k'] for x in tl] == ORDER, [x['k'] for x in tl])
    ok('[탭] 이름표 순서 일치', [x['t'].strip() for x in tl] == ORDER_KO, [x['t'].strip() for x in tl])
    ys = [x['y'] for x in tl]
    ok('[탭] 화면 위→아래 순서도 같다 (겹침 0)', ys == sorted(ys) and len(set(ys)) == 5, ys)
    for k, nm in (('squad', '마이팀'), ('club', '클럽'), ('shop', '이적시장'), ('smatch', 'S매치'), ('home', '공식전')):
        tab(pg, k)
        on = E(pg, "(k)=>!!document.querySelector('#tabbar button[data-tab=\"'+k+'\"].on')", k)
        ok('[탭] %s 누르면 %s 화면 · 버튼 활성' % (nm, nm), cur_tab(pg) == 'screen-' + k and on, cur_tab(pg))
    tab(pg, 'squad')
    shot(pg, 'v114-taborder-844x390')

    print('\n[11] 마이팀 우측 패널 — 네 칸 모두 한 화면에 끝나고 클릭된다')
    ok('[패널] 칸 버튼 4개 (포메이션 · 전술·지시 · 카드 · 성향·체력)',
       E(pg, """()=>{var a=[].slice.call(document.querySelectorAll('#screen-squad .sq-pane-b')).map(function(b){return b.textContent.trim();});
         return JSON.stringify(a);}""") == '["포메이션","전술·지시","카드","성향·체력"]',
       E(pg, "()=>[].slice.call(document.querySelectorAll('#screen-squad .sq-pane-b')).map(function(b){return b.textContent.trim();})"))
    base_formation = E(pg, "()=>DS.game.state().formation")
    base_ctac = E(pg, "()=>JSON.parse(JSON.stringify(DS.game.state().ctac||{}))")
    panes = ('form', 'tac', 'deck', 'team')
    for pk in panes:
        E(pg, "(k)=>{var b=document.querySelector('#screen-squad .sq-pane-b[data-k=\"'+k+'\"]'); if(b) b.click();}", pk)
        pg.wait_for_timeout(280)
        m = pane_metrics(pg)
        ok('[패널:%s] 열림 · 우측 패널 세로 스크롤 0' % pk, bool(m) and m['pane'] == pk and m['rightScroll'] <= 0, m)
        ok('[패널:%s] 칸 안 내용이 잘리지 않음 (넘친 요소 0)' % pk, bool(m) and m['nOver'] == 0, m and m['over'])
        ok('[패널:%s] 칸 자체 스크롤 0' % pk, bool(m) and m['bodyScroll'] <= 0, m and m['bodyScroll'])
        ok('[패널:%s] 가로 넘침 0' % pk, bool(m) and m['rightXScroll'] <= 0 and m['bodyXScroll'] <= 0, m)
        shot(pg, 'v114-squad-%s-844x390' % pk)

    E(pg, "()=>{var b=document.querySelector('#screen-squad .sq-pane-b[data-k=\"form\"]'); if(b) b.click();}")
    pg.wait_for_timeout(260)
    fam = E(pg, "()=>DS.game.state().formation")
    clk = E(pg, """()=>{var b=document.querySelector('#screen-squad .sq-form .fwrap .fchip.fam:not(.on)'); if(!b) return 'none';
      var f=b.getAttribute('data-f'); b.click(); return f;}""")
    pg.wait_for_timeout(320)
    newf = E(pg, "()=>DS.game.state().formation")
    ok('[패널:포메이션] 가족 칩 클릭 → 포메이션 변경', clk not in ('none',) and newf != fam and str(newf).split('-')[:2] == str(clk).split('-')[:2], '%s→%s' % (fam, newf))
    var_f = E(pg, """()=>{var b=document.querySelector('#screen-squad .sq-form .fvwrap .fchip:not(.on)'); if(!b) return 'none';
      var f=b.getAttribute('data-f'); b.click(); return f;}""")
    pg.wait_for_timeout(320)
    ok('[패널:포메이션] 변형 포메이션 칩 클릭 → 적용', var_f != 'none' and E(pg, "()=>DS.game.state().formation") == var_f, '%s → %s' % (var_f, E(pg, "()=>DS.game.state().formation")))
    ok('[패널:포메이션] 변형 칩 글자에 "원형/수비형/공격형" 표기', E(pg, """()=>[].slice.call(document.querySelectorAll('#screen-squad .sq-form .fvwrap .fchip')).every(function(b){return /원형|수비형|공격형/.test(b.textContent);})"""))
    ok('[패널:포메이션] 라인업 버튼 5개 (자동 배치·역할 지정·롤 진화·선수 방출·조작 가이드)',
       E(pg, """()=>[].slice.call(document.querySelectorAll('#screen-squad .sq-actions .btn')).map(function(b){return b.textContent.trim();}).join(',')==='자동 배치,역할 지정,롤 진화,선수 방출,조작 가이드'"""))
    op = E(pg, """()=>{var b=document.querySelector('#screen-squad .sq-actions [data-act=\"rolesheet\"]'); if(!b) return 'none'; b.click(); return 'ok';}""")
    pg.wait_for_timeout(420)
    ok('[패널:포메이션] [역할 지정] 실제로 열림', op == 'ok' and bool(E(pg, "()=>{var m=document.getElementById('modal');return !!(m&&m.className.indexOf('on')>=0);}")), op)
    clear(pg); pg.wait_for_timeout(200)
    E(pg, "()=>{var b=document.querySelector('#screen-squad .sq-pane-b[data-k=\"tac\"]'); if(b) b.click();}")
    pg.wait_for_timeout(280)
    old_press = E(pg, "()=>DS.game.state().ctac&&DS.game.state().ctac.press")
    E(pg, """()=>{var s=document.querySelector('#screen-squad .sq-ctac .ctac-seg[data-ctac=\"press\"]'); if(!s) return; var b=s.querySelectorAll('button'); if(b.length) b[b.length-1].click();}""")
    pg.wait_for_timeout(320)
    new_press = E(pg, "()=>DS.game.state().ctac&&DS.game.state().ctac.press")
    ok('[패널:전술] 압박 세그먼트 클릭 → 값 변경', old_press != new_press, '%s→%s' % (old_press, new_press))
    ok('[패널:전술] 원터치 프리셋 4종 + 저장 슬롯 보임',
       E(pg, """()=>{var p=document.querySelectorAll('#screen-squad .sq-ctac .ctac-pre-btn').length, s=document.querySelectorAll('#screen-squad .sq-ctac .ctac-slot').length; return p===4 && s>=1;}"""))
    E(pg, "()=>{var b=document.querySelector('#screen-squad .sq-pane-b[data-k=\"deck\"]'); if(b) b.click();}")
    pg.wait_for_timeout(280)
    dc = E(pg, """()=>{var b=document.querySelector('#screen-squad .sq-deck [data-act=\"deck\"]'); if(!b) return 'none'; b.click(); return 'ok';}""")
    pg.wait_for_timeout(500)
    ok('[패널:카드] [덱 편성] 실제로 열림', dc == 'ok' and bool(E(pg, "()=>{var m=document.getElementById('modal');return !!(m&&m.className.indexOf('on')>=0);}")), dc)
    clear(pg); pg.wait_for_timeout(200)
    E(pg, "()=>{var b=document.querySelector('#screen-squad .sq-pane-b[data-k=\"team\"]'); if(b) b.click();}")
    pg.wait_for_timeout(280)
    tc = E(pg, """()=>{var b=document.querySelector('#screen-squad .sq-syn [data-act=\"tc7\"]'); if(!b) return 'none'; b.click(); return 'ok';}""")
    pg.wait_for_timeout(500)
    ok('[패널:성향] [7각 상성표] 실제로 열림', tc == 'ok' and bool(E(pg, "()=>{var m=document.getElementById('modal');return !!(m&&m.className.indexOf('on')>=0);}")), tc)
    clear(pg); pg.wait_for_timeout(200)
    ok('[패널:성향] 팀 체력 카드 보임 (선발 평균)', '선발 평균' in (E(pg, "()=>{var e=document.querySelector('#screen-squad .sq-mood'); return e?e.innerText:'';}") or ''))

    print('\n[12] 벤치 ⓘ 배지 — 선수 얼굴·이름을 덮지 않는다')
    g = bench_gap(pg)
    ok('[벤치] 카드 7장 ⓘ 배지 모두 얼굴·이름과 겹침 0', bool(g) and g['n'] == 7 and not g['bad'], g)
    E(pg, "()=>{document.querySelector('#screen-squad .sq-bench .pinfo').click();}")
    pg.wait_for_timeout(450)
    ok('[벤치] ⓘ 클릭 → 선수 상세 열림', bool(E(pg, "()=>{var m=document.getElementById('modal');return !!(m&&m.className.indexOf('on')>=0);}")))
    clear(pg); pg.wait_for_timeout(200)
    # 원래 포메이션·지시로 되돌린다
    E(pg, "(f)=>{DS.game.state().formation=f; DS.game.save(); DS.game.renderAll();}", base_formation)
    E(pg, "(c)=>{var S=DS.game.state(); if(c&&c.press!==undefined){S.ctac=c;} DS.game.save(); DS.game.renderAll();}", base_ctac)
    ok('[13] 콘솔 오류 0 (마이팀 개편 포함)', len(errs3) == 0, errs3[:3])
    ok('[13] __DS_ERRS 0 (마이팀 개편 포함)', E(pg, "()=>window.__DS_ERRS.length") == 0, E(pg, "()=>window.__DS_ERRS.slice(0,3)"))
    pg.close(); b.close()

    print('\n[14] 740×360 — 탭 순서 · 마이팀 네 칸 다시 확인')
    b, pg, errs4, bad4 = open_page(pw, 740, 360)
    tl2 = tablist(pg)
    ok('[740×360] 탭 순서 동일', [x['k'] for x in tl2] == ORDER, [x['k'] for x in tl2])
    tab(pg, 'squad')
    shot(pg, 'v114-taborder-740x360')
    for pk in panes:
        E(pg, "(k)=>{var b=document.querySelector('#screen-squad .sq-pane-b[data-k=\"'+k+'\"]'); if(b) b.click();}", pk)
        pg.wait_for_timeout(280)
        m = pane_metrics(pg)
        ok('[740×360:%s] 잘림 0 · 스크롤 0' % pk, bool(m) and m['nOver'] == 0 and m['rightScroll'] <= 0 and m['bodyScroll'] <= 0, m)
        ok('[740×360:%s] 가로 넘침 0' % pk, bool(m) and m['rightXScroll'] <= 0 and m['bodyXScroll'] <= 0, m)
        shot(pg, 'v114-squad-%s-740x360' % pk)
    g2 = bench_gap(pg)
    ok('[740×360:벤치] ⓘ 배지 겹침 0', bool(g2) and g2['n'] == 7 and not g2['bad'], g2)
    ok('[740×360] 콘솔 오류 0', len(errs4) == 0, errs4[:3])
    pg.close(); b.close()

print('\n════════════════════════════════')
print('PASS %d / FAIL %d' % (len(PASS), len(FAIL)))
if FAIL:
    for f in FAIL:
        print('  FAIL ' + f)
sys.exit(1 if FAIL else 0)
