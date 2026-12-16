#!/usr/bin/env python3
"""v196 라이브 검증 — 실제 GitHub Pages(hojin8811-dev.github.io/Dot-soccer) 844×390 실클릭.

  python3 scripts/v196_live.py            # 전체
  python3 scripts/v196_live.py L1 L2      # 섹션 지정

L1 버전·에셋·부팅(DS.VER 196 · v196.css · 사전 · 콘솔 0 · 404 0)
L2 로비 — 순위 문구 · 자동 로테이션 토글 · 컨디션 문구 로마자 0
L3 교체창 — 행 압축·전원 표시·스크롤 자리·스크롤 유지(강제 축소)
L4 해설 2줄 + 로그 시트 · ×4🔒 토스트
L5 자동 로테이션 ON → 킥오프 자동 교체(포지션 붕괴 0) · 새로고침 유지
L6 풀타임 → 결과서 전술→xG 블록 · 콘솔 0 · 404 0
"""
import os, re, sys, json, hashlib, urllib.request
os.environ.setdefault('LD_LIBRARY_PATH', '/workspace/.libs/root/usr/lib/x86_64-linux-gnu:/workspace/.libs/root/lib/x86_64-linux-gnu')
from playwright.sync_api import sync_playwright

LIVE = 'https://hojin8811-dev.github.io/Dot-soccer/'
REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.environ.get('OUT', '/workspace/downloads/v196-live')
Q = '?v=196&b=227'
os.makedirs(OUT, exist_ok=True)
PASS, FAIL = [], []
BAD = ['Hyun Jae', 'Bun ', 'Michuljeon', 'Tokeu', 'Hoebok', 'Cheryeok', 'Seukoeo', 'Naengjeong', 'Che ', 'Keon']


def ck(ok, name, detail=''):
    (PASS if ok else FAIL).append(name)
    print(('PASS ' if ok else 'FAIL ') + name + (' — ' + str(detail) if detail else ''), flush=True)


def safe(o):
    return json.dumps(o, ensure_ascii=True)


def shot(pg, name):
    try:
        pg.screenshot(path=os.path.join(OUT, 'v196-live-%s.png' % name))
    except Exception:
        pass


def close_modals(pg, n=4):
    for _ in range(n):
        st = pg.evaluate("""() => { const e = document.querySelector('#modal.on'); if (!e) { return ''; }
          const c = e.querySelector('[data-act="closemodal"], .st-next, .sheet-x');
          if (c) { c.click(); return 'x'; } e.classList.remove('on'); return 'n'; }""")
        if not st:
            return
        pg.wait_for_timeout(160)


def boot(pg, lang='ko', extra='&unlock=1'):
    pg.goto(LIVE + 'index.html' + Q + '&lang=' + lang + extra, wait_until='load')
    pg.wait_for_timeout(900)
    pg.evaluate("() => { const b = document.querySelector('#title-start'); if (b) b.click(); }")
    pg.wait_for_timeout(1800)
    close_modals(pg, 2)
    pg.wait_for_timeout(300)


def enter_match(pg, speed=4):
    for _ in range(12):
        if pg.evaluate("() => !!document.querySelector('[data-act=\"kickoff\"]')"):
            break
        pg.wait_for_timeout(300)
    pg.evaluate("() => { const b = document.querySelector('[data-act=\"kickoff\"]'); if (b) b.click(); }")
    pg.wait_for_timeout(1000)
    if pg.evaluate("() => !!document.querySelector('#modal.on[data-lowxi=\"1\"]')"):
        pg.evaluate("() => { const b = document.querySelector('#modal.on [data-act=\"lowxigo\"]'); if (b) b.click(); }")
        pg.wait_for_timeout(1200)
    for _ in range(10):
        pg.wait_for_timeout(240)
        pg.evaluate("() => { const b = document.querySelector('[data-act=\"tutskip\"]'); if (b) b.click(); }")
        close_modals(pg, 1)
    ok = pg.evaluate("() => document.body.classList.contains('in-match')")
    if ok and speed:
        pg.evaluate("(s) => { try { DS.Match.setSpeed(s); } catch (e) {} }", speed)
    return ok


def play_to_end(pg, loops=150):
    for i in range(loops):
        pg.wait_for_timeout(400)
        pg.evaluate("() => { const t = document.querySelector('[data-act=\"tutskip\"]'); if (t) t.click(); }")
        if pg.evaluate("() => !!document.querySelector('.pk-auto')"):
            pg.evaluate("() => { const b = document.querySelector('.pk-auto'); if (b) b.click(); }")
            continue
        if pg.evaluate("() => !!document.querySelector('#m-overlay.on')"):
            pg.evaluate("""() => { const b = document.querySelector('#m-overlay.on [data-act="advstart"]') ||
              document.querySelector('#m-overlay.on [data-act="advclose"]') ||
              document.querySelector('#m-overlay.on [data-act="subclose"]') || document.querySelector('#m-overlay.on [data-act="halfname2"]') ||
              document.querySelector('#m-overlay.on [data-act="halftime2"]'); if (b) b.click(); }""")
            pg.wait_for_timeout(450)
            pg.evaluate("() => { try { DS.Match.setSpeed(4); } catch (e) {} }")
        if pg.evaluate("() => { const m = document.querySelector('#modal.on[data-report=\"1\"]'); return !!(m && m.querySelector('.rs')); }"):
            return True
    return False


def md5_local(rel):
    return hashlib.md5(open(os.path.join(REPO, rel), 'rb').read()).hexdigest()


def md5_live(rel):
    try:
        req = urllib.request.Request(LIVE + rel + Q, headers={'User-Agent': 'v196-live-check'})
        return hashlib.md5(urllib.request.urlopen(req, timeout=30).read()).hexdigest()
    except Exception as e:
        return 'ERR ' + str(e)[:60]


def sec_L1(br):
    errs, herr = [], []
    ctx = br.new_context(viewport={'width': 844, 'height': 390}, device_scale_factor=2, service_workers='block')
    pg = ctx.new_page()
    pg.on('console', lambda m: errs.append(m.text[:160]) if m.type == 'error' else None)
    pg.on('pageerror', lambda e: errs.append(str(e)[:160]))
    pg.on('response', lambda r: herr.append('%d %s' % (r.status, r.url)) if r.status >= 400 and 'favicon' not in r.url else None)
    boot(pg, 'ko')
    ver = pg.evaluate("() => (DS.VER || {}).label")
    ck(ver == 'v196', 'L1-1 DS.VER 196', str(ver))
    css = pg.evaluate("() => Array.prototype.some.call(document.styleSheets, s => (s.href || '').indexOf('v196.css') >= 0)")
    ck(bool(css), 'L1-2 v196.css 적용', str(css))
    d = pg.evaluate("() => { const d = DS.I18N.DICT.en || {}; return !!(d['전술 → xG'] && d['자동 로테이션'] && d['미출전']); }")
    ck(bool(d), 'L1-3 v196 사전 병합', str(d))
    shot(pg, 'L1-lobby-ko')
    ck(not errs and not herr, 'L1-4 콘솔 0 · 404 0', '; '.join((errs + herr)[:3]) or '0')
    ctx.close()


def sec_L2(br):
    rows, bad = [], []
    for lang in ['ko', 'en', 'ja']:
        ctx = br.new_context(viewport={'width': 844, 'height': 390}, device_scale_factor=2, service_workers='block')
        pg = ctx.new_page()
        boot(pg, lang)
        pg.wait_for_timeout(600)
        t = pg.evaluate("""() => { const r = document.querySelector('#screen-home .lb-rankchg');
          const a = document.querySelector('#screen-home .lb-autorot');
          const c = document.querySelector('#screen-home .lb-cond');
          const s = document.querySelector('#screen-home');
          return { rank: r ? r.innerText : '', tog: a ? a.innerText.replace(/\\n/g, ' ') : '', togOn: a ? a.className.indexOf(' on') >= 0 : null,
            cond: c ? c.innerText.replace(/\\n/g, ' | ') : '', txt: s ? s.innerText : '' }; }""")
        rows.append('%s %s | %s' % (lang, t['rank'], t['tog']))
        toks = [x for x in BAD if x in t['txt']]
        if toks:
            bad.append('%s 로마자 %s' % (lang, toks[:3]))
        hang = re.findall(r'[\uac00-\ud7a3]+', t['txt']) if lang != 'ko' else []
        if hang:
            bad.append('%s 한글 %s' % (lang, hang[:3]))
        if not t['rank']:
            bad.append(lang + ':순위줄 없음')
        if t['togOn'] not in (True, False):
            bad.append(lang + ':토글 없음')
        if lang == 'ko' and '현재' not in t['rank']:
            bad.append('ko 순위 문구 ' + t['rank'])
        if lang == 'en' and 'Now ' not in t['rank']:
            bad.append('en 순위 문구 ' + t['rank'])
        if lang == 'ko':
            shot(pg, 'L2-lobby-rank-ko')
        ctx.close()
    ck(not bad, 'L2-1 로비 — 순위 문구·자동 로테이션 토글·로마자 0', '; '.join(bad)[:300] or ' / '.join(rows))


def sec_L3(br):
    errs = []
    ctx = br.new_context(viewport={'width': 844, 'height': 390}, device_scale_factor=2, service_workers='block')
    pg = ctx.new_page()
    pg.on('console', lambda m: errs.append(m.text[:160]) if m.type == 'error' else None)
    boot(pg, 'en')
    ok = enter_match(pg, 1)
    ck(ok, 'L3-0 킥오프', str(ok))
    pg.evaluate("() => { const b = document.querySelector('[data-act=\"subs\"]'); if (b) b.click(); }")
    pg.wait_for_timeout(700)
    m = pg.evaluate("""() => { const ov = document.querySelector('#m-overlay.on'); if (!ov) { return null; }
      const l = ov.querySelectorAll('.sub-list')[0]; const r0 = ov.querySelector('.sub-item');
      const rowH = r0 ? Math.round(r0.getBoundingClientRect().height) : -1;
      const perRow = r0 ? Math.max(1, Math.round(l.clientWidth / Math.max(1, r0.getBoundingClientRect().width))) : 1;
      return { rowH: rowH, perRow: perRow, vis: Math.floor(l.clientHeight / rowH) * perRow,
        rows: l.querySelectorAll('.sub-item').length, sbw: l.offsetWidth - l.clientWidth,
        txt: ov.innerText.replace(/\\n/g, ' ').slice(0, 140) }; }""")
    ck(bool(m) and m['rowH'] <= 23 and m['vis'] >= m['rows'] and m['sbw'] >= 6,
       'L3-1 교체창 — 압축·전원 표시·스크롤 자리', safe(m))
    scr = pg.evaluate("""() => { const ov = document.querySelector('#m-overlay.on'); if (!ov) { return null; }
      const st = document.createElement('style'); st.id = 'force'; st.textContent = '#m-overlay .sub-list{max-height:52px !important}';
      document.head.appendChild(st);
      const l = ov.querySelectorAll('.sub-list')[0]; l.scrollTop = 40;
      const before = l.scrollTop;
      const b = ov.querySelectorAll('.sub-list .sub-item')[3]; if (b) b.click();
      const l2 = document.querySelector('#m-overlay.on .sub-list');
      const after = l2 ? l2.scrollTop : -1;
      document.getElementById('force').remove();
      return { before: before, after: after }; }""")
    ck(bool(scr) and scr['before'] > 0 and scr['after'] == scr['before'], 'L3-2 선택 뒤 스크롤 유지', safe(scr))
    toks = [x for x in BAD if x in (m or {}).get('txt', '')]
    ck(not toks, 'L3-3 교체창 로마자 0(en)', str(toks))
    shot(pg, 'L3-subs-en')
    pg.evaluate("() => { const b = document.querySelector('#m-overlay.on [data-act=\"subclose\"]'); if (b) b.click(); }")
    pg.wait_for_timeout(300)
    ck(not errs, 'L3-4 콘솔 0', '; '.join(errs[:2]) or '0')
    ctx.close()


def sec_L4(br):
    errs = []
    ctx = br.new_context(viewport={'width': 844, 'height': 390}, device_scale_factor=2, service_workers='block')
    pg = ctx.new_page()
    pg.on('console', lambda m: errs.append(m.text[:160]) if m.type == 'error' else None)
    boot(pg, 'en')
    enter_match(pg, 2)
    clip = 0
    for i in range(30):
        pg.wait_for_timeout(320)
        pg.evaluate("() => { const t = document.querySelector('[data-act=\"tutskip\"]'); if (t) t.click(); }")
        c = pg.evaluate("""() => { const b = document.querySelector('#m-comm-body'); if (!b) { return null; }
          const ls = Array.prototype.slice.call(b.querySelectorAll('.cmt-line')).filter(e => getComputedStyle(e).display !== 'none');
          const l = ls[ls.length - 1]; if (!l) { return null; }
          return { sw: l.scrollWidth, cw: l.clientWidth, sh: l.scrollHeight, ch: l.clientHeight,
            clamp: getComputedStyle(l).webkitLineClamp, bodyH: Math.round(b.getBoundingClientRect().height) }; }""")
        if c and (c['sw'] > c['cw'] + 1 or c['sh'] > c['ch'] + 1):
            clip += 1
    ck(clip == 0, 'L4-1 해설 잘림 0(2줄)', 'clip %d' % clip)
    pg.evaluate("() => { const b = document.querySelector('.tk-more'); if (b) b.click(); }")
    pg.wait_for_timeout(700)
    log = pg.evaluate("""() => { const s = document.querySelector('#modal.on'); if (!s) { return null; }
      return { rows: s.querySelectorAll('.clog-row').length, ovf: document.documentElement.scrollWidth - innerWidth }; }""")
    ck(bool(log) and log['rows'] >= 3, 'L4-2 해설 기록 시트', safe(log))
    close_modals(pg, 2)
    pg.evaluate("() => { const b = document.querySelector('[data-act=\"speed\"][data-v=\"4\"]'); if (b) b.click(); }")
    pg.wait_for_timeout(600)
    t = pg.evaluate("() => ({ toast: (document.querySelector('#toast.on') || {}).innerText || '', sheet: !!document.querySelector('#modal.on'), speed: DS.Match.speed })")
    ck(bool(t['toast']) and t['speed'] != 4, 'L4-3 경기 중 ×4🔒 → 토스트(배속 불변)', safe(t))
    shot(pg, 'L4-x4-toast-en')
    ck(not errs, 'L4-4 콘솔 0', '; '.join(errs[:2]) or '0')
    ctx.close()


def sec_L5(br):
    errs = []
    ctx = br.new_context(viewport={'width': 844, 'height': 390}, device_scale_factor=2, service_workers='block')
    pg = ctx.new_page()
    pg.on('console', lambda m: errs.append(m.text[:160]) if m.type == 'error' else None)
    boot(pg, 'ko')
    pg.evaluate("""() => { const S = DS.game.state(); const xi = S.lineup.slice(0, 11);
      for (const p of S.squad) { if (!p) { continue; } p.cond = xi.indexOf(p.id) >= 0 ? (p.pos === 'CB' ? 24 : 30) : 92; }
      if (DS.game.renderAll) { DS.game.renderAll(); } }""")
    pg.wait_for_timeout(500)
    pg.evaluate("() => { const b = document.querySelector('#screen-home .lb-autorot'); if (b) b.click(); }")
    pg.wait_for_timeout(600)
    on = pg.evaluate("() => !!DS.game.state().autoRotate")
    ck(on, 'L5-1 자동 로테이션 ON', str(on))
    before = pg.evaluate("() => DS.game.state().lineup.slice(0, 11)")
    pg.evaluate("() => { const b = document.querySelector('[data-act=\"kickoff\"]'); if (b) b.click(); }")
    pg.wait_for_timeout(900)
    # 로테이션으로도 자리를 못 찾은 저컨디션 선발이 남으면 점검 시트가 뜬다 → '그대로 킥오프'
    if pg.evaluate("() => !!document.querySelector('#modal.on[data-lowxi=\"1\"]')"):
        pg.evaluate("() => { const b = document.querySelector('#modal.on [data-act=\"lowxigo\"]'); if (b) b.click(); }")
        pg.wait_for_timeout(1000)
    toastTxt = ''
    for _ in range(16):
        pg.wait_for_timeout(300)
        t = pg.evaluate("() => (document.querySelector('#toast') || {}).innerText || ''")
        if '교체' in t and '자동 로테이션' in t:
            toastTxt = t
            break
    after = pg.evaluate("() => DS.game.state().lineup.slice(0, 11)")
    det = pg.evaluate("""() => { const S = DS.game.state(); const slots = (DS.FORMATIONS[S.formation] || { slots: [] }).slots;
      const bad = [], left = [], bench = S.squad.filter(p => p && S.lineup.indexOf(p.id) < 0);
      for (let i = 0; i < 11; i++) { const p = S.squad.filter(x => x && x.id === S.lineup[i])[0]; if (!p || !slots[i]) { continue; }
        const ap = DS.aptPenalty(p, slots[i].pos);
        if (ap.gkMix || ap.tier > 2) { bad.push({ i: i, pos: slots[i].pos, p: p.pos, tier: ap.tier }); }
        if (typeof p.cond === 'number' && p.cond <= 35) {
          // 이 자리에 넣을 수 있는(적성 2 이하·컨디션 +10) 벤치가 있었는데도 남았다면 실패
          const alt = bench.some(b => { const a2 = DS.aptPenalty(b, slots[i].pos);
            return !a2.gkMix && a2.tier <= 2 && (b.cond || 0) > 35 && (b.cond || 0) >= (p.cond || 0) + 10; });
          if (alt) { bad.push({ i: i, low: p.cond, alt: true }); } else { left.push({ i: i, low: p.cond, noAlt: true }); }
        } }
      return { bad: bad, left: left }; }""")
    sw = len([i for i in range(11) if before[i] != after[i]])
    shot(pg, 'L5-after-rotate-ko')
    ck(sw >= 1 and '자동 로테이션' in toastTxt, 'L5-2 킥오프 자동 교체 + 토스트', 'swapped %d · %s' % (sw, toastTxt[:70]))
    ck(not det['bad'], 'L5-3 포지션 붕괴 0 · 교체 가능한데 남은 저컨디션 선발 0', 'bad %s / 대체 없음 %s' % (safe(det['bad'])[:120], safe(det['left'])[:160]))
    pg.evaluate("() => { const b = document.querySelector('[data-act=\"exitmatch\"]'); if (b) b.click(); }")
    pg.wait_for_timeout(1000)
    close_modals(pg, 3)
    boot(pg, 'ko')
    keep = pg.evaluate("() => !!DS.game.state().autoRotate")
    ck(keep, 'L5-4 새로고침 뒤에도 토글 유지', str(keep))
    pg.evaluate("() => { const b = document.querySelector('#screen-home .lb-autorot'); if (b) b.click(); }")
    pg.wait_for_timeout(400)
    ck(not pg.evaluate("() => !!DS.game.state().autoRotate"), 'L5-5 OFF 되돌림', 'ok')
    ck(not errs, 'L5-6 콘솔 0', '; '.join(errs[:2]) or '0')
    ctx.close()


def sec_L6(br):
    errs, herr = [], []
    ctx = br.new_context(viewport={'width': 844, 'height': 390}, device_scale_factor=2, service_workers='block')
    pg = ctx.new_page()
    pg.on('console', lambda m: errs.append(m.text[:160]) if m.type == 'error' else None)
    pg.on('pageerror', lambda e: errs.append(str(e)[:160]))
    pg.on('response', lambda r: herr.append('%d %s' % (r.status, r.url)) if r.status >= 400 and 'favicon' not in r.url else None)
    boot(pg, 'ko')
    ok = enter_match(pg, 2)
    ck(ok, 'L6-0 킥오프', str(ok))
    # 개입 전 표본이 쌓이도록 12분까지 기다린 뒤 지시를 준다(초반 개입은 비교 기준이 없다)
    for _ in range(60):
        pg.wait_for_timeout(300)
        if pg.evaluate("() => (DS.Match.clock || 0) >= 12"):
            break
    mk = pg.evaluate("() => Math.round((DS.Match.clock || 0) * 10) / 10")
    pg.evaluate("() => { try { DS.Match.setTouch('line', 'high'); } catch (e) {} }")
    pg.wait_for_timeout(400)
    pg.evaluate("() => { try { DS.Match.setSpeed(4); } catch (e) {} }")
    print('   개입 시각', mk, flush=True)
    ended = play_to_end(pg)
    ck(ended, 'L6-1 풀타임 완주', str(ended))
    blk = pg.evaluate("""() => { const m = document.querySelector('#modal.on[data-report="1"]');
      if (!m) { return null; } const b = m.querySelector('.v196xg');
      return { has: !!b, txt: b ? b.innerText.replace(/\\n/g, ' | ') : '', ovf: document.documentElement.scrollWidth - innerWidth }; }""")
    shot(pg, 'L6-report-ko')
    ck(bool(blk) and blk['has'], 'L6-2 결과서 전술→xG 블록', safe(blk)[:220])
    v = pg.evaluate("() => (DS.game.state().lastReport || {}).v196 || null")
    ck(bool(v) and isinstance(v.get('acts'), int), 'L6-3 엔진 개입 표본', safe(v)[:200] if v else 'none')
    ck(not errs and not herr, 'L6-4 콘솔 0 · 404 0', '; '.join((errs + herr)[:3]) or '0')
    ctx.close()


def sec_MD5(br):
    rows, bad = [], []
    for rel in ['index.html', 'sw.js', 'manifest.webmanifest', 'css/v196.css', 'js/i18n/v196-tags.js',
                'js/game.js', 'js/match.js']:
        a, b = md5_local(rel), md5_live(rel)
        rows.append('%s %s' % (rel, 'ok' if a == b else 'DIFF(%s/%s)' % (a, b)))
        if a != b:
            bad.append(rel)
    ck(not bad, 'MD5 주요 7개 파일 라이브=로컬', '; '.join(rows)[:400])


SECS = {'L1': sec_L1, 'L2': sec_L2, 'L3': sec_L3, 'L4': sec_L4, 'L5': sec_L5, 'L6': sec_L6, 'MD5': sec_MD5}


def main():
    want = [a for a in sys.argv[1:] if a in SECS] or list(SECS.keys())
    with sync_playwright() as pw:
        br = pw.chromium.launch(args=['--disable-dev-shm-usage'])
        for k in want:
            print('\n=== %s ===' % k, flush=True)
            try:
                if k == 'MD5':
                    sec_MD5(br)
                else:
                    SECS[k](br)
            except Exception as e:
                ck(False, '%s 예외' % k, str(e)[:240])
        br.close()
    print('\n===== v196 라이브: PASS %d / FAIL %d =====' % (len(PASS), len(FAIL)), flush=True)
    for f in FAIL:
        print('  FAIL', f, flush=True)
    return 0 if not FAIL else 1


if __name__ == '__main__':
    sys.exit(main())
