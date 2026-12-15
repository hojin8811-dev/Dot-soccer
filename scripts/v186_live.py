#!/usr/bin/env python3
"""v186 라이브 확인 — 실제 GitHub Pages(https://hojin8811-dev.github.io/Dot-soccer/) 844×390 실클릭.

  python3 scripts/v186_live.py L       # 버전·벤치 표기·실경기 90분 → 결과서(선방 분리·모멘텀)
  python3 scripts/v186_live.py P       # 승부차기 실클릭(정규 + 서든데스)

LIVE=1 로 두면 실제 Pages, 없으면 로컬(http://127.0.0.1:DS_PORT)에서 같은 검사를 돌린다.
"""
import os, sys, re, json
os.environ.setdefault('LD_LIBRARY_PATH', '/workspace/.libs/root/usr/lib/x86_64-linux-gnu:/workspace/.libs/root/lib/x86_64-linux-gnu')
from playwright.sync_api import sync_playwright

OUT = os.environ.get('OUT', '/workspace/downloads/v186')
os.makedirs(OUT, exist_ok=True)
LIVE = os.environ.get('LIVE', '1') == '1'
BASE = os.environ.get('BASE') or ('https://hojin8811-dev.github.io/Dot-soccer/' if LIVE else 'http://127.0.0.1:%s/' % os.environ.get('DS_PORT', '9797'))
Q = '?v=186&b=217'
PASS, FAIL = [], []


def ck(ok, name, detail=''):
    (PASS if ok else FAIL).append(name)
    print(('PASS ' if ok else 'FAIL ') + name + (' — ' + str(detail) if detail else ''), flush=True)


def shot(pg, name):
    try:
        pg.screenshot(path=os.path.join(OUT, 'live-%s.png' % name))
    except Exception:
        pass


def boot(pg, lang='ko'):
    pg.goto(BASE + 'index.html' + Q + '&admin=1&lang=' + lang, wait_until='load')
    pg.wait_for_timeout(600)
    try:
        pg.evaluate("()=>{try{localStorage.clear();}catch(e){}}")
    except Exception:
        pass
    pg.goto(BASE + 'index.html' + Q + '&admin=1&lang=' + lang, wait_until='load')
    pg.wait_for_timeout(2200)


def close_modals(pg):
    for _ in range(8):
        st = pg.evaluate("""() => {
          const ids=['modal','m-iap','m-iap-sec'];
          const open=ids.filter(function(id){const e=document.getElementById(id); return !!(e&&e.classList.contains('on'));});
          if(!open.length) return '';
          const e=document.getElementById(open[open.length-1]);
          const c=e.querySelector('[data-act="closemodal"],[data-iap="close"],.sheet-x');
          if(c){c.click(); return 'x';} return 'none';}""")
        if not st:
            return
        pg.wait_for_timeout(260)


def skip_opening(pg):
    for _ in range(6):
        if pg.evaluate("()=>!!document.querySelector('#op-skip')"):
            pg.evaluate("()=>{const b=document.querySelector('#op-skip'); if(b) b.click();}")
            pg.wait_for_timeout(400)
        else:
            return


def skip_secpops(pg):
    for _ in range(6):
        st = pg.evaluate("()=>({skip: !!document.querySelector('[data-act=\"sectskip\"],[data-act=\"secskip\"]'), on: !!document.querySelector('#m-sec.on, .sec-scrim')})")
        if st['skip']:
            pg.evaluate("()=>{const b=document.querySelector('[data-act=\"sectskip\"],[data-act=\"secskip\"]'); if(b) b.click();}")
            pg.wait_for_timeout(480)
        elif st['on']:
            pg.evaluate("()=>{const b=document.querySelector('#m-sec [data-act=\"secclose\"],#m-sec .sec-x'); if(b) b.click();}")
            pg.wait_for_timeout(380)
        else:
            return


def found(pg):
    try:
        pg.click('#title-start', timeout=9000)
    except Exception:
        pg.evaluate("()=>{const b=document.querySelector('#title-start'); if(b) b.click();}")
    for _ in range(16):
        pg.wait_for_timeout(450)
        st = pg.evaluate("()=>({op:!!(document.getElementById('opening')&&document.getElementById('opening').classList.contains('on')), n:document.querySelectorAll('[data-act=\"fdcountry\"]').length, modal:!!(document.getElementById('modal')&&document.getElementById('modal').classList.contains('on'))})")
        if st['n']:
            break
        if st['op']:
            skip_opening(pg)
        elif st['modal']:
            close_modals(pg)
    pg.evaluate("()=>{const b=document.querySelector('[data-act=\"fdcountry\"].on')||document.querySelector('[data-act=\"fdcountry\"][data-c=\"KR\"]'); if(b) b.click();}")
    pg.wait_for_timeout(1000)
    skip_opening(pg)
    for _ in range(12):
        if pg.evaluate("()=>!!document.querySelector('[data-act=\"fddone\"]')"):
            break
        skip_opening(pg); close_modals(pg); pg.wait_for_timeout(400)
    pg.evaluate("()=>{const b=document.querySelector('[data-act=\"fddone\"]'); if(b) b.click();}")
    pg.wait_for_timeout(800)
    skip_opening(pg)
    for _ in range(10):
        if pg.evaluate("()=>!!document.querySelector('[data-act=\"fdmgrlater\"]')"):
            break
        pg.wait_for_timeout(400)
    pg.evaluate("()=>{const b=document.querySelector('[data-act=\"fdmgrlater\"]'); if(b) b.click();}")
    pg.wait_for_timeout(1000)
    for _ in range(7):
        if not pg.evaluate("()=>document.querySelectorAll('[data-act=\"fddflip\"]:not(.on)').length"):
            break
        pg.evaluate("()=>{const b=document.querySelector('[data-act=\"fddflip\"]:not(.on)'); if(b) b.click();}")
        pg.wait_for_timeout(160)
    pg.evaluate("()=>{const b=document.querySelector('[data-act=\"fddraftdone\"]'); if(b) b.click();}")
    for _ in range(10):
        pg.wait_for_timeout(360)
        if pg.evaluate("()=>!!document.querySelector('[data-act=\"fddback\"]')"):
            break
    pg.evaluate("()=>{const b=document.querySelector('[data-act=\"fddcommit\"]'); if(b) b.click();}")
    pg.wait_for_timeout(1600)
    for _ in range(12):
        skip_opening(pg); close_modals(pg); skip_secpops(pg)
        if pg.evaluate("()=>!!document.querySelector('[data-act=\"kickoff\"]')"):
            break
        pg.wait_for_timeout(340)


TUTSKIP = """()=>{const b=document.querySelector('[data-act="tutskip"]'); if(b){b.click(); return 1;} return 0;}"""


def kickoff(pg):
    close_modals(pg); skip_secpops(pg); skip_opening(pg)
    for _ in range(8):
        if pg.evaluate("()=>!!document.querySelector('[data-act=\"kickoff\"]')"):
            break
        pg.wait_for_timeout(400)
    pg.evaluate("()=>{const b=document.querySelector('[data-act=\"kickoff\"]'); if(b) b.click();}")
    pg.wait_for_timeout(1600)
    for _ in range(10):
        pg.wait_for_timeout(340)
        pg.evaluate(TUTSKIP)
        close_modals(pg)


def sec_L(pg):
    boot(pg, 'ko')
    d = pg.evaluate("()=>({ver: DS.VER, wk: !!(window.DS && DS.Match && DS.Match.v186), v185css: Array.from(document.styleSheets).filter(function(s){return (s.href||'').indexOf('v185.css')>=0;}).length})")
    ck(d['ver']['label'] == 'v186' and d['ver']['b'] == '217', 'L1 라이브 DS.VER v186 · b=217', json.dumps(d['ver'], ensure_ascii=False))
    ck(d['wk'] is True, 'L2 엔진 v186 훅 로드(M.v186)', str(d['wk']))
    ck(d['v185css'] >= 1, 'L3 v185 css 적용(스타일시트 로드)', 'v185 css %s개' % d['v185css'])
    found(pg)
    pg.evaluate("()=>{const t=document.querySelector('[data-act=\"lobbygo\"][data-tab=\"squad\"]'); if(t) t.click();}")
    pg.wait_for_timeout(1000)
    close_modals(pg)
    hb = pg.evaluate("()=>({label: ((document.querySelector('.sqb-lbl')||{}).innerText||'').replace(/\\s+/g,' ').trim()})")
    shot(pg, 'L4-squad-bench')
    ck('7/7' in hb['label'] and '8/7' not in hb['label'], 'L4 라이브 벤치 표기 7/7', hb['label'])
    kickoff(pg)
    pg.evaluate("()=>{const b=document.querySelector('#m-speeds [data-v=\"2\"]'); if(b) b.click();}")
    ended = False
    for i in range(360):
        pg.wait_for_timeout(430)
        pg.evaluate(TUTSKIP)
        if pg.evaluate("()=>!!document.querySelector('#m-overlay.on .adv-panel')"):
            shot(pg, 'L5-halftime')
            pg.evaluate("()=>{const b=document.querySelector('#m-overlay.on [data-act=\"advstart\"]'); if(b) b.click();}")
            pg.wait_for_timeout(500)
        if pg.evaluate("()=>!!document.querySelector('#m-overlay.on [data-act=\"subclose\"]')"):
            pg.evaluate("()=>{const b=document.querySelector('#m-overlay.on [data-act=\"subclose\"]'); if(b) b.click();}")
            pg.wait_for_timeout(400)
        if pg.evaluate("()=>!!document.querySelector('#modal.on[data-report=\"1\"]')"):
            ended = True
            break
    ck(ended, 'L5 라이브 실경기 90분 → 결과서(i=%d)' % i, '')
    res = pg.evaluate("""()=>{
      const m=document.getElementById('modal');
      const q={};
      Array.from(m? m.querySelectorAll('.rline') : []).forEach(function(r){ const s=r.querySelector('span'); if(s) q[s.innerText.trim()]=r.querySelector('b')? r.querySelector('b').innerText.trim():''; });
      let st=null, v=null;
      try{st=DS.Match.stats();}catch(e){}
      try{v=DS.Match.v186();}catch(e){}
      return { lines:q, stats: st, v: v };
    }""")
    shot(pg, 'L6-result')
    m = re.match(r'^(\d+)\s*:\s*(\d+)', (res['lines'].get('선방') or '').strip())
    st = res['stats'] or {}
    ok = bool(m) and int(m.group(1)) == st.get('savesHome') and int(m.group(2)) == st.get('savesAway')
    ck(ok, 'L6 라이브 결과서 선방 = 우리 : 상대', '표시 %r · 엔진 %s : %s' % (res['lines'].get('선방'), st.get('savesHome'), st.get('savesAway')))
    v = res.get('v') or {}
    mom = v.get('mom') or {}
    ck((mom.get('frames') or 0) > 1000 and ((mom.get('max', 0) - mom.get('min', 0)) >= 12) and
       ((mom.get('pinned') or 0) / max(1, mom.get('frames') or 1)) < 0.20,
       'L7 라이브 모멘텀 흐름(100 고정 아님)', 'min %s max %s avg %s · 고정 %d/%d'
       % (mom.get('min'), mom.get('max'), mom.get('avg'), mom.get('pinned', 0), mom.get('frames', 0)))
    bk = v.get('back') or {}
    box = v.get('corner') or {}
    print('   v186: ' + json.dumps({'corner': box, 'fk': v.get('fk'), 'back': bk, 'box': v.get('box'), 'sp': v.get('sp')}, ensure_ascii=False)[:500], flush=True)
    ck(True, 'L8 라이브 세트피스 계측', json.dumps({'corners': box.get('n'), 'boxDefMax': box.get('defMax'), 'backAvg': bk.get('avg')}, ensure_ascii=False))
    json.dump(res, open(os.path.join(OUT, 'live-L.json'), 'w'), ensure_ascii=False, indent=1)


def sec_P(pg):
    boot(pg, 'ko')
    found(pg)
    kickoff(pg)
    pg.wait_for_timeout(1400)
    def run(tag, tie):
        opened = pg.evaluate("""(tie)=>{
          const ks = DS.game.state().squad.filter(function(p){return p.pos!=='GK';}).slice(0,5).map(function(p){return {id:p.id,name:p.name,pos:p.pos,pk:(p.set&&p.set.pk)||5};});
          window.__pkOut = null;
          try { DS.Match.pkSoTie(!!tie); } catch(e) {}
          return DS.Match.pkShootout({ ourShort:'꼬마', oppShort:'상대', kickers: ks, oppRate:0.7,
            onDone: function(out){ window.__pkOut = out; } });
        }""", tie)
        pg.wait_for_timeout(900)
        shot(pg, 'P-%s-open' % tag)
        viol, log = [], []
        for i in range(200):
            d = pg.evaluate("""()=>{
              const host=document.querySelector('.m-pk');
              const so=document.querySelector('.m-pk .pk-so');
              const help=document.querySelector('.m-pk .pk-help');
              const auto=document.querySelector('.m-pk .pk-auto');
              let ps=null; try{ps=DS.Match.pkState();}catch(e){}
              return { on: !!(host && host.style.display!=='none'), so: so? so.innerText.replace(/\\s+/g,' ').trim():'',
                       help: help? help.innerText.replace(/\\s+/g,' ').trim():'',
                       res: (document.querySelector('.m-pk .pk-res')||{}).innerText||'',
                       btnShown: !!(auto && auto.offsetParent), keep: !!(document.querySelector('.m-pk .pk-keep.on')), ps: ps };
            }""")
            o = (d['ps'] or {}).get('so') or {}
            if o.get('oKicks') is not None:
                if abs(len(o['oKicks']) - len(o['tKicks'])) > 1:
                    viol.append({'why': 'order', 'o': o['oKicks'], 't': o['tKicks']})
                if o.get('ours') != sum(o.get('oKicks') or []) or o.get('theirs') != sum(o.get('tKicks') or []):
                    viol.append({'why': 'score', 'ours': o.get('ours'), 'ok': o.get('oKicks')})
                if d['ps'].get('phase') == 'aim':
                    mm = re.search(r'(\d+)번째 키커', d['help'])
                    if mm and int(mm.group(1)) != len(o.get('oKicks') or []) + 1:
                        viol.append({'why': 'kicker', 'shown': mm.group(1), 'kicks': len(o.get('oKicks') or [])})
            log.append({'so': (d['so'] or '')[:80], 'res': d['res']})
            if not d['on']:
                break
            try:
                if d['keep']:
                    pg.click('.m-pk [data-pk="kdir"][data-d="1"]', timeout=2500); pg.wait_for_timeout(660)
                elif d['btnShown']:
                    pg.click('.m-pk .pk-auto', timeout=2500); pg.wait_for_timeout(700)
                else:
                    pg.wait_for_timeout(320)
            except Exception:
                pg.wait_for_timeout(320)
            if pg.evaluate("()=>!!window.__pkOut"):
                break
        out = pg.evaluate("()=>window.__pkOut")
        try:
            pg.evaluate("()=>{ if (DS.Match.pkSoTie) DS.Match.pkSoTie(false); }")
        except Exception:
            pass
        shot(pg, 'P-%s-end' % tag)
        return {'opened': opened, 'out': out, 'viol': viol, 'log': log,
                'sudden': any('서든데스' in (r['so'] or '') for r in log)}
    r1 = run('normal', False)
    ck(r1['opened'] is True and not r1['viol'], 'P1 라이브 승부차기 정규 — 순서·스코어·키커 일치',
       json.dumps(r1['viol'][:3], ensure_ascii=False)[:300] or json.dumps(r1['out'], ensure_ascii=False)[:160])
    r2 = run('sudden', True)
    ck(r2['opened'] is True and r2['sudden'] and not r2['viol'], 'P2 라이브 서든데스 — 표기·순서·스코어 일치',
       json.dumps(r2['viol'][:3], ensure_ascii=False)[:300] or ('sudden=%s rounds=%s' % (r2['sudden'], (r2['out'] or {}).get('rounds'))))
    json.dump({'normal': r1, 'sudden': r2}, open(os.path.join(OUT, 'live-P.json'), 'w'), ensure_ascii=False, indent=1)


def main():
    what = sys.argv[1:] or ['L', 'P']
    with sync_playwright() as pw:
        br = pw.chromium.launch(args=['--disable-dev-shm-usage'])
        ctx = br.new_context(viewport={'width': 844, 'height': 390}, locale='ko-KR')
        pg = ctx.new_page()
        ERRS, HERR = [], []
        pg.on('pageerror', lambda e: ERRS.append(str(e)[:200]))
        pg.on('response', lambda r: HERR.append(r.url) if r.status >= 400 else None)
        for key, fn in (('L', sec_L), ('P', sec_P)):
            if key not in what:
                continue
            try:
                fn(pg)
            except Exception:
                import traceback
                traceback.print_exc()
                ck(False, key + ' 섹션 예외', traceback.format_exc()[-200:])
        print('\n콘솔 오류 %d · 404 %d' % (len(ERRS), len(HERR)), flush=True)
        ck(not ERRS, 'Z1 콘솔 오류 0', '; '.join(ERRS[:3])[:200] or '0')
        ck(not HERR, 'Z2 HTTP 4xx 0', '; '.join(HERR[:3])[:200] or '0')
        br.close()
    print('\n=== %d PASS / %d FAIL ===' % (len(PASS), len(FAIL)))
    if FAIL:
        print('FAIL: ' + ', '.join(FAIL))
    return 0 if not FAIL else 1


if __name__ == '__main__':
    sys.exit(main())
