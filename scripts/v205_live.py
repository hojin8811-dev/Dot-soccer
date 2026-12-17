#!/usr/bin/env python3
"""v205 라이브 검증 — 실제 GitHub Pages 에서 버전 · 새 파일 · 커스텀 전술 카드 6개 언어 · 회복 시트 · md5.

  python3 scripts/v205_live.py
"""
import os, sys, re, hashlib, json, urllib.request
os.environ.setdefault('LD_LIBRARY_PATH', '/workspace/.libs/root/usr/lib/x86_64-linux-gnu:/workspace/.libs/root/lib/x86_64-linux-gnu')
from playwright.sync_api import sync_playwright

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.environ.get('OUT', '/workspace/downloads/v205-live')
STATE = os.environ.get('STATE', '/workspace/downloads/v189/state-2r.json')
os.makedirs(OUT, exist_ok=True)
BASE = 'https://hojin8811-dev.github.io/Dot-soccer/'
PASS, FAIL = [], []
HANGUL = re.compile('[\uac00-\ud7a3]')
FILES = ['index.html', 'sw.js', 'manifest.webmanifest', 'js/game.js', 'css/v205.css', 'js/i18n/v205-tags.js']
LANGS = ['en', 'ja', 'zh-TW', 'vi', 'es', 'pt']
BAD = {
    'en': ['Lateral deployment', 'defensive line height', 'blank space'],
    'ja': ['選手費逆襲', '空のカー'],
    'zh-TW': ['橫向部署比例', '匹配引擎集成'],
    'vi': ['báo chí cao', 'khoảng trống'],
    'es': ['prensa alta', 'espacio en blanco', 'Proporción de despliegue'],
    'pt': ['alta pressão', 'espaço em branco', 'Proporção de implantação']
}


def ck(ok, name, detail=''):
    (PASS if ok else FAIL).append(name)
    print(('PASS ' if ok else 'FAIL ') + name + (' — ' + str(detail) if detail != '' else ''), flush=True)


def md5_local(rel):
    return hashlib.md5(open(os.path.join(REPO, rel), 'rb').read()).hexdigest()


def md5_remote(rel):
    for _ in range(3):
        try:
            with urllib.request.urlopen(BASE + rel + '?cb=' + str(os.getpid()), timeout=25) as r:
                return hashlib.md5(r.read()).hexdigest()
        except Exception:
            pass
    return 'ERR'


def boot(pg, lang='ko'):
    pg.goto(BASE + 'index.html?v=205&b=236&noopening=1&lang=' + lang + '&admin=1&unlock=1', wait_until='load')
    pg.wait_for_timeout(2000)
    pg.evaluate("() => { const b = document.querySelector('#title-start'); if (b) b.click(); }")
    pg.wait_for_timeout(1800)
    for sel in ('.iad-skip', '#op-skip', '#op-skip2'):
        pg.evaluate("(s) => { const b = document.querySelector(s); if (b) b.click(); }", sel)
        pg.wait_for_timeout(300)
    pg.evaluate("""() => { ['#opening','#op','.op-wrap','#iad','.iad-wrap','#title','#screen-title'].forEach(s => {
        document.querySelectorAll(s).forEach(e => e.style.setProperty('display','none','important')); });
      document.querySelectorAll('#modal.on').forEach(m => m.classList.remove('on')); }""")
    pg.wait_for_timeout(300)


def open_ctac(pg):
    pg.evaluate("() => { const b = document.querySelector('[data-act=\"tab\"][data-tab=\"squad\"]') || document.querySelector('[data-tab=\"squad\"]'); if (b) b.click(); }")
    pg.wait_for_timeout(800)
    pg.evaluate("() => { const b = document.querySelector('[data-act=\"sqpane\"][data-k=\"tac\"]'); if (b) b.click(); }")
    pg.wait_for_timeout(600)


CTAC = """() => {
  const c = document.querySelector('#screen-squad .sq-ctac');
  if (!c) { return null; }
  const leaf = Array.from(c.querySelectorAll('*')).filter(e => e.children.length === 0 && (e.innerText || '').trim());
  const cut = [];
  leaf.forEach(e => { const cs = getComputedStyle(e);
    if (e.scrollWidth > e.clientWidth + 1 && e.clientWidth > 0 && cs.overflow !== 'visible') { cut.push((e.innerText || '').trim().slice(0, 30)); } });
  return { texts: leaf.map(e => (e.innerText || '').trim()), cut: cut,
           pres: Array.from(c.querySelectorAll('.ctac-pre-btn')).map(b => b.innerText.trim()),
           rows: Array.from(c.querySelectorAll('.ctac-lb span')).map(e => e.innerText.trim()) };
}"""


def cond_measure(pg):
    # 라이브 첫 방문(세이브 없음)이면 창단 시트가 떠 있다 — 닫고 화면을 정리한 뒤 시트를 연다
    pg.evaluate("""() => { document.querySelectorAll('#modal.on').forEach(m => m.classList.remove('on'));
      ['#opening','#op','.op-wrap','#op-card','#iad','.iad-wrap','#title','#screen-title','#m-sec'].forEach(s => {
        document.querySelectorAll(s).forEach(e => e.style.setProperty('display','none','important')); }); }""")
    pg.wait_for_timeout(300)
    pg.evaluate("""() => { const S = DS.game.state(); S.squad.forEach(p => { p.cond = 25; });
      S.lineup.forEach(id => { const p = S.squad.find(q => q.id === id); if (p) { p.cond = 25; } });
      if (S.squad[0]) { S.squad[0].cond = 12; } DS.game.renderAll(); }""")
    pg.wait_for_timeout(500)
    pg.evaluate("() => { try { DS.game.act('kickoff'); } catch (e) {} }")
    pg.wait_for_timeout(1200)
    return pg.evaluate("""() => {
      const sh = document.querySelector('#modal.on .sheet.cond-gate') || document.querySelector('#modal.on .sheet');
      if (!sh) { return null; }
      const body = sh.querySelector('.sheet-body'), foot = sh.querySelector('.sheet-foot'), list = sh.querySelector('.ct-list');
      const R = (e) => { const r = e.getBoundingClientRect(); return { top: Math.round(r.top), bottom: Math.round(r.bottom), h: Math.round(r.height) }; };
      const inside = (e, a) => { const r = e.getBoundingClientRect(), b = a.getBoundingClientRect(); return r.top >= b.top - 0.6 && r.bottom <= b.bottom + 0.6; };
      const statics = Array.from(body.querySelectorAll('*')).filter(e => e.children.length === 0 && (e.innerText || '').trim())
        .filter(e => !(list && (list === e || list.contains(e))));
      const rows = list ? Array.from(list.querySelectorAll('.ct-row')) : [];
      const last = rows.length ? rows[rows.length - 1] : null;
      return { gate: sh.classList.contains('cond-gate'), body: R(body), foot: R(foot),
               bodyScroll: { st: body.scrollTop, sh: body.scrollHeight, ch: body.clientHeight },
               listScroll: list ? { st: list.scrollTop, sh: list.scrollHeight, ch: list.clientHeight } : null,
               cutStatic: statics.filter(e => !inside(e, body)).map(e => (e.innerText || '').trim().slice(0, 40)),
               lastRowInList: (list && last) ? inside(last, list) : null,
               overlapFoot: Math.max(0, Math.round(body.getBoundingClientRect().bottom - foot.getBoundingClientRect().top)),
               text: body.innerText };
    }""")


def main():
    errs, herr = [], []
    with sync_playwright() as pw:
        br = pw.chromium.launch(args=['--disable-dev-shm-usage'])
        ctx = br.new_context(viewport={'width': 844, 'height': 390}, device_scale_factor=2, service_workers='block',
                             storage_state=STATE if os.path.exists(STATE) else None)
        pg = ctx.new_page()
        pg.on('console', lambda m: errs.append(m.text[:160]) if m.type == 'error' else None)
        pg.on('pageerror', lambda e: errs.append('pageerror: ' + str(e)[:160]))
        pg.on('response', lambda r: herr.append('%d %s' % (r.status, r.url)) if r.status >= 400 and 'favicon' not in r.url else None)
        boot(pg)
        v = pg.evaluate("() => ({ ver: DS.VER, css: !!Array.from(document.styleSheets).find(s => (s.href || '').indexOf('v205.css') >= 0), dict: typeof DS.I18N.DICT.en['커스텀 전술 지시'] })")
        ck(str(v['ver'].get('v')) == '205' and str(v['ver'].get('b')) == '236', 'L1 라이브 DS.VER v205 / b=236', json.dumps(v['ver'], ensure_ascii=False))
        ck(v['css'] and v['dict'] == 'string', 'L2 v205.css · v205-tags.js 라이브 로드', json.dumps(v, ensure_ascii=False))
        # 커스텀 전술 카드(ko) — v204와 같은 한국어
        open_ctac(pg)
        ko = pg.evaluate(CTAC)
        ck(bool(ko) and '커스텀 전술 지시' in (ko['texts'] or []) and '선수비 역습' in (ko['pres'] or []),
           'L3 라이브 ko 커스텀 전술 카드(한국어 그대로)', json.dumps(ko['pres'] if ko else None, ensure_ascii=False))
        pg.screenshot(path=os.path.join(OUT, 'v205-L1-ctac-ko.png'))
        # 회복 시트(ko)
        d = cond_measure(pg)
        ck(bool(d) and d['gate'], 'L4 라이브 회복 시트 cond-gate', json.dumps({'gate': d['gate']} if d else None, ensure_ascii=False))
        ck(bool(d) and not d['cutStatic'] and d['bodyScroll']['sh'] <= d['bodyScroll']['ch'] + 1, 'L5 라이브 시트 글자 줄 잘림 0 · 본문 스크롤 0',
           json.dumps({'cut': d['cutStatic'][:2], 'body': d['bodyScroll'], 'list': d['listScroll']} if d else None, ensure_ascii=False))
        ck(bool(d) and d['overlapFoot'] == 0, 'L6 라이브 시트·고정 바 겹침 0', d['overlapFoot'] if d else None)
        ck(bool(d) and d['lastRowInList'] is True, 'L7 라이브 지친 선수 목록 마지막 줄 보임',
           json.dumps({'rows': d['lastRowInList'], 'list': d['listScroll']} if d else None, ensure_ascii=False))
        el = pg.query_selector('#modal.on .sheet.cond-gate')
        if el:
            el.screenshot(path=os.path.join(OUT, 'v205-L2-cond-ko.png'))
        else:
            pg.screenshot(path=os.path.join(OUT, 'v205-L2-cond-ko.png'))
        pg.evaluate("() => { try { DS.game.act('closemodal'); } catch (e) {} }")
        # 실경기 1회(관리자 스킵 = 실제 판정) — 컨디션을 정상으로 돌려 회복 시트를 피한다
        pg.evaluate("""() => { const S = DS.game.state(); S.seasonOver = false; S.round = 0; S.condition = 85;
          S.squad.forEach(p => { p.cond = 85; }); DS.game.renderAll();
          document.querySelectorAll('#modal.on').forEach(m => m.classList.remove('on')); }""")
        pg.wait_for_timeout(500)
        pg.evaluate("() => DS.game.act('adminskip')")
        rep = None
        for _ in range(16):
            pg.wait_for_timeout(1600)
            rep = pg.evaluate("""() => { const S = DS.game.state(); const r = S.lastReport, lr = S.lastResult;
              return r ? { reward: lr ? lr.reward : null, shots: r.shots, score: [r.homeScore, r.awayScore], round: r.roundLabel } : null; }""")
            if rep:
                break
        ck(bool(rep), 'L8 라이브 실경기 완주(관리자 스킵)', json.dumps(rep, ensure_ascii=False))
        pg.screenshot(path=os.path.join(OUT, 'v205-L3-match.png'))
        ck(not errs and not herr, 'L9 라이브 콘솔 0 · 404 0', '; '.join((errs + herr)[:3]) or '0')
        ctx.close()

        # 커스텀 전술 카드 6개 언어(라이브)
        for L in LANGS:
            ere, hre = [], []
            ctx = br.new_context(viewport={'width': 844, 'height': 390}, device_scale_factor=2, service_workers='block',
                                 storage_state=STATE if os.path.exists(STATE) else None)
            pg = ctx.new_page()
            pg.on('console', lambda m, e2=ere: e2.append(m.text[:160]) if m.type == 'error' else None)
            pg.on('pageerror', lambda e, e2=ere: e2.append('pageerror: ' + str(e)[:160]))
            pg.on('response', lambda r, h2=hre: h2.append('%d %s' % (r.status, r.url)) if r.status >= 400 and 'favicon' not in r.url else None)
            boot(pg, L)
            open_ctac(pg)
            d = pg.evaluate(CTAC)
            hg = [t for t in (d['texts'] if d else []) if HANGUL.search(t or '')]
            bad = [b for b in BAD[L] if any(b.lower() in (t or '').lower() for t in (d['texts'] if d else []))]
            ck(bool(d) and not hg, 'L10-%s 라이브 카드 한글 0' % L, json.dumps(hg[:3], ensure_ascii=False))
            ck(not bad, 'L11-%s 라이브 카드 기계번역 잔재 0' % L, json.dumps(bad, ensure_ascii=False))
            ck(bool(d) and not d['cut'], 'L12-%s 라이브 카드 말줄임 0' % L, json.dumps(d['cut'][:3] if d else None, ensure_ascii=False))
            pg.screenshot(path=os.path.join(OUT, 'v205-L4-ctac-%s.png' % L.replace('/', '')))
            ck(not ere and not hre, 'L13-%s 라이브 콘솔 0 · 404 0' % L, '; '.join((ere + hre)[:2]) or '0')
            print('   %s rows=%s pres=%s' % (L, json.dumps(d['rows'], ensure_ascii=False) if d else None,
                                             json.dumps(d['pres'], ensure_ascii=False) if d else None), flush=True)
            ctx.close()
        br.close()
    for rel in FILES:
        a, b = md5_local(rel), md5_remote(rel)
        ck(a == b, 'L14 md5 %s 라이브=로컬' % rel, '%s / %s' % (a[:8], b[:8]))
    print('\n===== v205 LIVE — %d PASS / %d FAIL =====' % (len(PASS), len(FAIL)), flush=True)
    return 0 if not FAIL else 1


if __name__ == '__main__':
    sys.exit(main())
