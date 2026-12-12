#!/usr/bin/env python3
"""v151b 검수 — 844×390 실제 버튼 클릭.

  A ver   — index.html v151(b=176) · sw CACHE dot-soccer-v151b · manifest · 옛 b=175 잔재 0 · 수정 코드 확인
  B tab   — 마이팀·클럽·이적시장·S매치에서 상단 우편함 [받기] → 금카드 시트가 열린다
            (v151 회귀: open(true) 가 whyF='tab' 에 막혀 \"선물을 열 수 없습니다\" 가 뜨던 것)
  C gift  — 우편함 [받기] → 후보 선택 → [영입 확정] → 18/18 방출 시트(금카드 대상 카드 포함)
            → 방출 → 금카드 입단(선수단 18 유지 · OVR 69 · 주급 0원)
  D bgm   — DS.Bgm.onHide()→onShow() 뒤 layer='mp3' · synth=false · 볼륨>0 오디오 1개만
            (호진 님 제보 \"음원이 두개로 들려\" — MP3 + 합성 BGM 2중 재생 제거 확인)
  E guards— 경기 중 강제 열기 차단 유지 · 경기 중 금카드 자동 팝업 0건 · 콘솔 오류 0

  python3 scripts/v151b_check.py            # 로컬
  DS_LIVE=1 python3 scripts/v151b_check.py  # 라이브
  DS_ONLY=ver,tab python3 scripts/v151b_check.py
"""
import os, re, sys, json, functools, http.server, socketserver, threading

os.environ.setdefault('PLAYWRIGHT_BROWSERS_PATH', '/workspace/.cache/ms-playwright')
os.environ.setdefault('LD_LIBRARY_PATH', '/workspace/.cache/syslibs/usr/lib/x86_64-linux-gnu')
from playwright.sync_api import sync_playwright  # noqa: E402

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PORT = int(os.environ.get('DS_PORT', '9514'))
VER = os.environ.get('VER', '151&b=176')
OUT = os.environ.get('OUT', '/workspace/downloads/v151b')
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
    print(('PASS ' if ok else 'FAIL ') + name + (('  [' + str(detail)[:300] + ']') if detail != '' else ''), flush=True)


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


def shot(pg, name):
    p = os.path.join(OUT, PFX + name + '.png')
    pg.screenshot(path=p)
    return p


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


def click_sel(pg, sel):
    """data-act 등 선택자로 '실제 클릭' — 요소 중심에 다른 것이 덮여 있으면 False."""
    return pg.evaluate("""(sel) => {
      const b = document.querySelector(sel);
      if (!b || !b.getClientRects().length || b.disabled) { return 'missing'; }
      const r = b.getBoundingClientRect();
      const el = document.elementFromPoint(r.left + r.width / 2, r.top + r.height / 2);
      if (!el || !(el === b || b.contains(el))) { return 'covered:' + (el ? (el.className || el.tagName) : 'none'); }
      b.click(); return 'ok'; }""", sel)


def close_overlays(pg, n=6):
    for _ in range(n):
        st = pg.evaluate("""() => {
          const out = [];
          ['modal', 'm-sec', 'opening'].forEach(function (id) {
            const e = document.getElementById(id); if (!e) { return; }
            if (String(e.className).indexOf('on') >= 0) { out.push(id); }
          });
          const s = document.getElementById('title-splash');
          if (s && String(s.className).indexOf('ts-gone') < 0) { out.push('splash'); }
          return out; }""")
        if not st:
            return True
        if 'opening' in st:
            pg.evaluate("() => { const b = document.getElementById('op-skip'); if (b) b.click(); }")
            pg.wait_for_timeout(500)
            continue
        if 'm-sec' in st:
            r = click_sel(pg, '[data-act="secclose"]')
            if r != 'ok':
                click_text(pg, ['이 감독님과 시작', '확인', '닫기'])
            pg.wait_for_timeout(600)
            continue
        if 'modal' in st:
            click_sel(pg, '#modal [data-act="closemodal"]')
            pg.wait_for_timeout(500)
            continue
        if 'splash' in st:
            pg.evaluate("() => { const b = document.getElementById('title-start'); if (b) b.click(); }")
            pg.wait_for_timeout(800)
    return False


def to_lobby(pg, vtag):
    """새 설치 → 타이틀 [게임 시작] → 창단식 → 오프닝 → 비서 브리핑/드래프트 → 로비."""
    pg.goto(BASE + 'index.html?v=%s' % VER, wait_until='load')
    pg.wait_for_timeout(1200)
    pg.evaluate("() => { localStorage.clear(); localStorage.setItem('dot-soccer-lang','ko'); }")
    pg.goto(BASE + 'index.html?v=%s' % VER, wait_until='load')
    pg.wait_for_timeout(2800)
    shot(pg, vtag + '-00-title')
    pg.evaluate("() => { const b = document.getElementById('title-start'); if (b) { b.click(); } }")
    pg.wait_for_timeout(1800)
    nat = click_sel(pg, 'button[data-act="fdcountry"][data-c="KR"]')
    if nat != 'ok':
        nat = click_sel(pg, 'button[data-act="fdcountry"]')
    pg.wait_for_timeout(1500)
    click_sel(pg, 'button[data-act="fddone"]')
    pg.wait_for_timeout(2400)
    for _ in range(8):
        op = pg.evaluate("""() => { const o = document.getElementById('opening'); if (!o) { return false; }
          const s = getComputedStyle(o); return s.display !== 'none' && parseFloat(s.opacity) > 0.05; }""")
        if not op:
            break
        pg.evaluate("() => { const b = document.getElementById('op-skip'); if (b) { b.click(); } }")
        pg.wait_for_timeout(600)
    steps = []
    for _ in range(16):
        free = pg.evaluate("""() => { const b = Array.from(document.querySelectorAll('button,[data-act]')).find(x => /킥오프|Kickoff/.test(x.innerText || ''));
          if (!b) { return false; } const r = b.getBoundingClientRect();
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
                pg.wait_for_timeout(700)
                pg.evaluate('() => { const b = document.querySelector(\'button[data-act="fddraftdone"]\'); if (b && !b.disabled) { b.click(); } }')
                pg.wait_for_timeout(900)
        steps.append(saf(adv))
        pg.wait_for_timeout(700)
    print('  onboarding:', steps, flush=True)
    close_overlays(pg)
    pg.wait_for_timeout(600)
    return nat


def mail_claim_gift(pg):
    """상단 우편함 → 오픈 선물 [받기] 실제 클릭. (열림 여부 dict 반환)"""
    o = click_sel(pg, '#topbar .tb-mail')
    pg.wait_for_timeout(700)
    c = click_sel(pg, '.mb-claim[data-id="open-gift"]')
    pg.wait_for_timeout(900)
    st = pg.evaluate("""() => ({
      open: o = !!0, v135: !!(document.getElementById('modal') && document.getElementById('modal').getAttribute('data-v135') === '1'),
      toast: (document.querySelector('#toast') ? document.querySelector('#toast').innerText : '') || '',
      body: (document.body.innerText || '').replace(/\\s+/g, ' ').slice(0, 120) })""")
    st['mail'] = o
    st['claim'] = c
    return st


def close_sec(pg, n=5):
    """비서 오버레이(m-sec) 닫기 — 경기 시작 때 드래프트 창이 겹쳐 뜨는 경우가 있다."""
    for _ in range(n):
        st = pg.evaluate("""() => { const s = document.getElementById('m-sec'); return !!(s && String(s.className).indexOf('on') >= 0); }""")
        if not st:
            return True
        r = click_sel(pg, '[data-act="secclose"]')
        if r != 'ok':
            click_text(pg, ['닫기', '확인', '나중에', '건너뛰기'])
        pg.wait_for_timeout(600)
    return False


def leave_match(pg):
    """경기 중 → [나가기] 실제 클릭 → 로비."""
    close_sec(pg)
    r = click_sel(pg, '[data-act="exitmatch"]')
    if r != 'ok':
        click_text(pg, ['나가기'])
        r = 'text'
    pg.wait_for_timeout(800)
    if pg.evaluate("() => !!document.querySelector('[data-act=\"mexitgo\"]')"):
        click_sel(pg, '[data-act="mexitgo"]')
        pg.wait_for_timeout(1200)
    for _ in range(10):
        if not pg.evaluate("() => (document.body.className || '').indexOf('in-match') >= 0"):
            break
        click_text(pg, ['확인', '나가기'])
        pg.wait_for_timeout(700)
    close_overlays(pg)
    pg.wait_for_timeout(800)
    close_overlays(pg)
    return r


def audio_scan(pg):
    """지금 소리를 내고 있는 오디오 엘리먼트 수(볼륨>0 · 일시정지 아님) + BGM 상태."""
    return pg.evaluate("""() => {
      const v = DS.Bgm.v150();
      const loud = v.els.filter(e => !e.paused && e.vol > 0.01);
      const ctx = (function () { try { const b = DS.Match.audioBus(); return b && b.ctx ? b.ctx.state : 'none'; } catch (e) { return 'none'; } })();
      return { layer: v.layer, synth: v.synth, cur: v.cur, want: v.want, theme: v.theme,
        playing: v.playing, els: v.els.map(e => [e.theme, e.vol, e.goal, e.paused]),
        loud: loud.length, loudThemes: loud.map(e => e.theme), ctx: ctx, hidden: v.hidden,
        gain: Math.round((DS.Bgm.state().gain || 0) * 100) / 100 };
    }""")


def main():
    # ── A. 버전·수정 코드 ──────────────────────────────────────────
    if want('ver'):
        idx = open(os.path.join(REPO, 'index.html'), encoding='utf-8').read()
        sw = open(os.path.join(REPO, 'sw.js'), encoding='utf-8').read()
        mf = open(os.path.join(REPO, 'manifest.webmanifest'), encoding='utf-8').read()
        v135 = open(os.path.join(REPO, 'js/v135.js'), encoding='utf-8').read()
        bgm = open(os.path.join(REPO, 'js/bgm.js'), encoding='utf-8').read()
        ck('v=151&b=176' in idx, 'index.html 빌드 b=176', idx.count('v=151&b=176'))
        ck('b=175' not in idx, 'index.html 옛 b=175 잔재 0', idx.count('b=175'))
        ck("dot-soccer-v151b-20261211-1" in sw, 'sw.js 캐시 v151b', (re.search(r"CACHE = '([^']+)'", sw) or [None, ''])[1])
        ck('v=151&b=176' in sw and 'b=175' not in sw, 'sw 프리캐시 b=176', sw.count('v=151&b=176'))
        ck('v=151&b=176' in mf, 'manifest b=176', '')
        ck("whyF === 'match' || whyF === 'season'" in v135 and "whyF === 'tab'" not in v135,
           "v135 open(true) 게이트 — match·season 만 차단(tab 제외)", '')
        ck("if (mp3Ok(name)) { return; }" in bgm, 'bgm begin() — MP3 살아 있으면 합성 시작 안 함', '')
        ck("if (playing) { synthHalt(0.15); }" in bgm, 'bgm mp3Set() — MP3 켜질 때 합성 정지', '')
        ck('if (playing) { synthHalt(0.1); }' in bgm and 'mp3Set(mp3.want, 0.5);' in bgm,
           'bgm onShow() — MP3 복귀 시 합성으로 내려가지 않음(return)', '')
        ck('오픈 선물 · 무료 영입' in open(os.path.join(REPO, 'js/game.js'), encoding='utf-8').read(),
           'game.js — 18/18 방출 시트에 금카드 대상 카드', '')

    # ── B. 탭별 우편함 [받기] ─────────────────────────────────────
    if want('tab'):
        ERRS.clear()
        with sync_playwright() as pw:
            br = pw.chromium.launch(args=['--no-sandbox', '--disable-dev-shm-usage'])
            pg = br.new_page(viewport={'width': 844, 'height': 390})
            hook(pg)
            to_lobby(pg, 'v151b')
            close_overlays(pg)
            pg.wait_for_timeout(800)
            close_overlays(pg)
            ck('킥오프' in hud(pg), '로비 진입', hud(pg)[:60])
            for tab, label in (('squad', '마이팀'), ('club', '클럽'), ('shop', '이적시장'), ('smatch', 'S매치')):
                r = click_sel(pg, '[data-act="tab"][data-tab="%s"]' % tab)
                pg.wait_for_timeout(900)
                why = pg.evaluate("() => DS.V135.busyWhy()")
                old_gate = pg.evaluate("""() => { const w = DS.V135.busyWhy(); return (w === 'match' || w === 'tab' || w === 'season') ? 'blocked' : 'open'; }""")
                st = mail_claim_gift(pg)
                ck(r == 'ok', '[%s] 탭 이동' % label, r)
                ck(why == 'tab' and old_gate == 'blocked', '[%s] 회귀 조건 재현 — busyWhy=tab 이면 예전엔 차단' % label, (why, old_gate))
                ck(st['v135'], '[%s] 우편함 [받기] → 금카드 시트 열림' % label, st['body'][:80])
                ck('선물을 열 수 없습니다' not in st['toast'] and '선물을 열 수 없습니다' not in st['body'],
                   '[%s] \"선물을 열 수 없습니다\" 토스트 없음' % label, st['toast'][:60])
                lay = pg.evaluate("""() => {
                  const sh = document.querySelector('.v135-sheet');
                  const b = document.querySelector('.v135-claim');
                  const bd = sh ? sh.querySelector('.sheet-body') : null;
                  const r = b ? b.getBoundingClientRect() : null;
                  const at = r ? document.elementFromPoint(r.left + r.width / 2, r.top + r.height / 2) : null;
                  return { w: sh ? Math.round(sh.getBoundingClientRect().width) : 0,
                    h: sh ? Math.round(sh.getBoundingClientRect().height) : 0,
                    overX: bd ? bd.scrollWidth - bd.clientWidth : -1,
                    btn: r ? [Math.round(r.left), Math.round(r.top), Math.round(r.width), Math.round(r.height)] : null,
                    btnAt: at ? (at.className || at.tagName) : 'none',
                    cards: document.querySelectorAll('.v135-card').length }; }""")
                ck(lay['overX'] <= 0 and lay['cards'] == 5, '[%s] 시트 가로 넘침 0 · 후보 5장' % label, lay['overX'])
                ck(lay['btn'] and lay['btn'][1] + lay['btn'][3] <= 390, '[%s] [영입 확정] 버튼이 390 안' % label, lay['btn'])
                if tab == 'squad':
                    shot(pg, 'v151b-01-myteam-mail-gift')
                # 닫기(×) — 지급되지 않고 우편에 남아야 다음 탭에서 다시 [받기]
                click_sel(pg, '#modal [data-act="closemodal"]')
                pg.wait_for_timeout(600)
                left = pg.evaluate("() => { const S = DS.game.state(); return { got: !!(S.openLegend && S.openLegend.got), squad: S.squad.length }; }")
                ck(not left['got'] and left['squad'] == 18, '[%s] 닫기(×)는 지급하지 않음(선물 유지)' % label, left)
            shot(pg, 'v151b-02-smatch-after-close')
            ck(not ERRS, '탭 경로 콘솔/페이지 오류 0', ERRS[:3])
            br.close()

    # ── C. 18/18 만석 — [영입 확정] → 방출 시트 → 금카드 입단 ────
    if want('gift'):
        ERRS.clear()
        with sync_playwright() as pw:
            br = pw.chromium.launch(args=['--no-sandbox', '--disable-dev-shm-usage'])
            pg = br.new_page(viewport={'width': 844, 'height': 390})
            hook(pg)
            to_lobby(pg, 'v151bg')
            close_overlays(pg)
            pg.wait_for_timeout(700)
            close_overlays(pg)
            click_sel(pg, '[data-act="tab"][data-tab="squad"]')
            pg.wait_for_timeout(800)
            st = mail_claim_gift(pg)
            ck(st['v135'], '마이팀 → 우편함 [받기] → 금카드 시트', st['body'][:60])
            pick = click_sel(pg, '.v135-card')
            pg.wait_for_timeout(400)
            nm = pg.evaluate("() => (document.getElementById('v135-name') || {}).value || ''")
            confirm = click_sel(pg, '.v135-claim')
            pg.wait_for_timeout(900)
            sf = pg.evaluate("""() => {
              const m = document.getElementById('modal');
              const sh = m ? m.querySelector('.sheet') : null;
              const t = sh ? sh.querySelector('.sf-target') : null;
              const rows = sh ? sh.querySelectorAll('.sf-row').length : 0;
              const btn = sh ? sh.querySelector('[data-act="releasefor"]') : null;
              const r = btn ? btn.getBoundingClientRect() : null;
              const at = r ? document.elementFromPoint(r.left + r.width / 2, r.top + r.height / 2) : null;
              return { open: !!(sh && String(sh.className).indexOf('sf') >= 0),
                title: sh ? (sh.querySelector('.sheet-head') || {}).innerText || '' : '',
                target: t ? (t.innerText || '').replace(/\\s+/g, ' ') : '', rows: rows,
                foot: (() => { const f = sh ? sh.querySelector('.sf-foot') : null; if (!f) { return null; }
                  const b = f.getBoundingClientRect(); return [Math.round(b.top), Math.round(b.bottom)]; })(),
                btnAt: at ? (at.className || at.tagName) : 'none' }; }""")
            ck(pick == 'ok', '후보 카드 실제 클릭', pick)
            ck(confirm == 'ok', '[영입 확정] 실제 클릭', confirm)
            ck(sf['open'], '18/18 방출 시트 열림(정원 18/18)', sf['title'][:40])
            ck('금카드 영입 대상' in sf['target'] and nm in sf['target'], '방출 시트에 받을 금카드 정보 표시', sf['target'][:120])
            ck(sf['rows'] >= 1 and sf['btnAt'] not in ('none',), '방출 목록 · [방출] 버튼 실제 클릭 가능', (sf['rows'], sf['btnAt']))
            ck(sf['foot'] and sf['foot'][1] <= 390, '하단 바(나중에)가 390 안', sf['foot'])
            shot(pg, 'v151b-03-squadfull-gift')
            before = pg.evaluate("() => ({ money: DS.game.state().money, squad: DS.game.state().squad.length })")
            rel = click_sel(pg, '[data-act="releasefor"]')
            pg.wait_for_timeout(1400)
            after = pg.evaluate("""() => {
              const S = DS.game.state();
              const g = DS.game.state().squad.filter(p => p && p.openLegend);
              const m = document.getElementById('modal');
              return { money: S.money, squad: S.squad.length, gift: g.map(p => [p.name, p.pos, DS.ratingOf(p), DS.wageOf(p)]),
                modal: !!(m && String(m.className).indexOf('on') >= 0),
                toast: (document.querySelector('#toast') ? document.querySelector('#toast').innerText : ''),
                mailDone: (function () { try { return DS.V135.state().got; } catch (e) { return 'n/a'; } })() }; }""")
            ck(rel == 'ok', '방출 [방출] 실제 클릭', rel)
            ck(after['squad'] == 18 and len(after['gift']) == 1, '1명 방출 + 금카드 입단(선수단 18 유지)',
               (before['squad'], after['squad'], after['gift']))
            ck(bool(after['gift']) and after['gift'][0][2] == 69 and after['gift'][0][3] == 0,
               '금카드 OVR 69 · 주급 0원', after['gift'])
            ck(after['money'] > before['money'], '방출 이적료 입금', (before['money'], after['money']))
            ck(bool(after['mailDone']) and not after['modal'], '수령 완료 처리 · 시트 닫힘', (after['mailDone'], after['modal']))
            shot(pg, 'v151b-04-after-release')
            # 우편함에서 '수령 완료'로 바뀌었는지
            click_sel(pg, '#topbar .tb-mail')
            pg.wait_for_timeout(700)
            mb = hud(pg)
            ck('수령 완료' in mb or '받을 우편이 없습니다' in mb, '우편함에 수령 완료 표시', mb[:80])
            shot(pg, 'v151b-05-mail-done')
            ck(not ERRS, '18/18 경로 콘솔/페이지 오류 0', ERRS[:3])
            br.close()

    # ── D. BGM 2중 재생 ──────────────────────────────────────────
    if want('bgm'):
        ERRS.clear()
        with sync_playwright() as pw:
            br = pw.chromium.launch(args=['--no-sandbox', '--disable-dev-shm-usage'])
            pg = br.new_page(viewport={'width': 844, 'height': 390})
            hook(pg)
            mp3 = []
            pg.on('response', lambda r: mp3.append((r.status, r.url.split('/')[-1])) if 'assets/bgm' in r.url else None)
            to_lobby(pg, 'v151bb')
            close_overlays(pg)
            # 첫 제스처(탭 클릭)로 오디오 문 열기
            click_sel(pg, '[data-act="tab"][data-tab="squad"]')
            pg.wait_for_timeout(1500)
            click_sel(pg, '[data-act="tab"][data-tab="home"]')
            pg.wait_for_timeout(2500)
            a0 = audio_scan(pg)
            print('  lobby:', json.dumps(a0, ensure_ascii=False), flush=True)
            ck(a0['layer'] == 'mp3' and a0['synth'] is False, '로비 — MP3 레이어 · 합성 BGM 꺼짐', (a0['layer'], a0['synth']))
            ck(a0['loud'] == 1, '로비 — 볼륨>0 재생 중 오디오 1개', a0['loudThemes'])
            ck(bool(mp3) and all(st in (200, 206) for st, _ in mp3), 'BGM 음원 응답 200/206', mp3[:4])
            # onHide → onShow 3회
            bad = []
            for i in range(3):
                pg.evaluate("() => DS.Bgm.onHide()")
                pg.wait_for_timeout(500)
                hid = audio_scan(pg)
                pg.evaluate("() => DS.Bgm.onShow()")
                pg.wait_for_timeout(1500)
                a = audio_scan(pg)
                print('  cycle %d hidden=%s shown=%s' % (i + 1, json.dumps(hid, ensure_ascii=False), json.dumps(a, ensure_ascii=False)), flush=True)
                if not (a['layer'] == 'mp3' and a['synth'] is False and a['loud'] == 1 and a['ctx'] in ('running', 'none')):
                    bad.append((i + 1, a))
            ck(not bad, 'onHide→onShow 3회 — MP3 만 · 합성 false · 오디오 1개', bad[:2])
            shot(pg, 'v151b-06-bgm-after-show')
            # 화면 전환 — 경기로(MP3 match) → 로비로(MP3 lobby)
            click_text(pg, ['킥오프'])
            pg.wait_for_timeout(1200)
            for _ in range(3):
                click_text(pg, ['확인', '시작', '계속'])
                pg.wait_for_timeout(500)
            pg.wait_for_timeout(2000)
            am = audio_scan(pg)
            print('  match:', json.dumps(am, ensure_ascii=False), flush=True)
            ck(am['layer'] == 'mp3' and am['synth'] is False and am['loud'] == 1,
               '경기 진입 — match.mp3 만(합성 false · 1개)', (am['layer'], am['synth'], am['loudThemes']))
            shot(pg, 'v151b-07-bgm-match')
            # 경기 중 숨김·복귀도 같은 규칙
            pg.evaluate("() => DS.Bgm.onHide()")
            pg.wait_for_timeout(500)
            pg.evaluate("() => DS.Bgm.onShow()")
            pg.wait_for_timeout(1500)
            am2 = audio_scan(pg)
            ck(am2['layer'] == 'mp3' and am2['synth'] is False and am2['loud'] == 1,
               '경기 중 복귀 — MP3 만(2중 재생 없음)', (am2['layer'], am2['synth'], am2['loud']))
            # 로비 복귀
            lv = leave_match(pg)
            pg.wait_for_timeout(2500)
            al = audio_scan(pg)
            bcls = pg.evaluate("() => document.body.className")
            print('  back: exit=%s body=%s %s' % (lv, bcls, json.dumps(al, ensure_ascii=False)), flush=True)
            ck('in-match' not in bcls, '경기 [나가기] → 로비 복귀', bcls[:60])
            ck(al['cur'] == 'lobby' and al['layer'] == 'mp3' and al['synth'] is False and al['loud'] == 1,
               '로비 복귀 — lobby.mp3 만(합성 false · 1개)', (al['cur'], al['layer'], al['synth'], al['loudThemes']))
            shot(pg, 'v151b-08-bgm-back-lobby')
            # 소리 OFF/ON 도 2중으로 돌아오지 않는가
            pg.evaluate("() => DS.Bgm.refreshMute()")
            ck(not ERRS, 'BGM 검증 중 콘솔/페이지 오류 0', ERRS[:3])
            br.close()

    # ── E. 가드(경기 중 차단 · 자동 팝업) ────────────────────────
    if want('guards'):
        ERRS.clear()
        with sync_playwright() as pw:
            br = pw.chromium.launch(args=['--no-sandbox', '--disable-dev-shm-usage'])
            pg = br.new_page(viewport={'width': 844, 'height': 390})
            hook(pg)
            to_lobby(pg, 'v151bG')
            close_overlays(pg)
            pg.wait_for_timeout(700)
            close_overlays(pg)
            # 아직 안 받은 상태로 되돌리고 경기 시작
            pg.evaluate("() => { const S = DS.game.state(); S.openLegend = { seen: 1 }; DS.game.save(); DS.V135.onReset(); }")
            click_text(pg, ['킥오프'])
            pg.wait_for_timeout(1200)
            for _ in range(3):
                click_text(pg, ['확인', '시작', '계속'])
                pg.wait_for_timeout(500)
            pg.wait_for_timeout(1500)
            inm = pg.evaluate("""() => ({ running: !!(DS.Match && DS.Match.running), body: document.body.className.slice(0, 40),
              why: DS.V135.busyWhy(), forced: DS.V135.open() })""")
            ck(inm['running'] or 'in-match' in inm['body'], '경기 진행 중', inm['why'])
            ck(inm['why'] == 'match' and inm['forced'] is False, '경기 중 강제 열기 차단(그대로)', (inm['why'], inm['forced']))
            hits = []
            for i in range(8):
                pg.wait_for_timeout(1000)
                if pg.evaluate("() => !!document.querySelector('.v135-sheet')"):
                    hits.append(i + 1)
            ck(not hits, '경기 8초 — 금카드 시트 등장 0건', hits)
            lv2 = leave_match(pg)
            ck(lv2 in ('ok', 'text'), '경기 [나가기] 실제 클릭', lv2)
            pg.wait_for_timeout(4000)
            back = pg.evaluate("() => ({ v135: !!document.querySelector('.v135-sheet'), why: DS.V135.busyWhy() })")
            ck(back['v135'], '로비로 돌아오면 자동 팝업은 그대로 뜬다', back)
            shot(pg, 'v151b-09-auto-popup-lobby')
            ck(not ERRS, '가드 검증 중 콘솔/페이지 오류 0', ERRS[:3])
            br.close()

    ok = sum(1 for _, o, _ in RES if o)
    print('\n%d/%d PASS' % (ok, len(RES)))
    for n, o, d in RES:
        if not o:
            print('FAIL', n, d)
    return 0 if ok == len(RES) else 1


if __name__ == '__main__':
    sys.exit(main())
