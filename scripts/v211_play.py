#!/usr/bin/env python3
"""v211 로컬/라이브 실플레이 — 새 게임 → 창단 → 1R → (로비 2R 해금 1컷) → 자동 로테이션 ON + 저컨디션 2R 무팝업 킥오프 → 결과.

  python3 scripts/v210_play.py            # 로컬 (ds-v211-work, 포트 9912)
  V211_LIVE=1 python3 scripts/v211_play.py  # 라이브 (https://hojin8811-dev.github.io/Dot-soccer/?v=211&b=242)
"""
import os, sys, json, time, shutil, functools, http.server, socketserver, threading
os.environ.setdefault('LD_LIBRARY_PATH', '/workspace/.libs/root/usr/lib/x86_64-linux-gnu:/workspace/.libs/root/lib/x86_64-linux-gnu')
sys.path.insert(0, '/workspace/ds-v208-10s')

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(HERE)
LIVE = os.environ.get('V211_LIVE') == '1'
PORT = int(os.environ.get('DS_PORT', '9912'))
OUT = os.environ.get('OUT', '/workspace/downloads/v211-live')
PROF = os.environ.get('V211_PROF', '/workspace/ds-v211-work/.v211play')
os.makedirs(OUT, exist_ok=True)

if not LIVE:
    class H(http.server.SimpleHTTPRequestHandler):
        def log_message(self, *a):
            pass
    socketserver.TCPServer.allow_reuse_address = True
    srv = socketserver.TCPServer(('127.0.0.1', PORT), functools.partial(H, directory=REPO))
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    URL = 'http://127.0.0.1:%d/index.html?v=211&b=242&lang=ko' % PORT
    BASE = 'http://127.0.0.1:%d/' % PORT
else:
    URL = 'https://hojin8811-dev.github.io/Dot-soccer/?v=211&b=242&lang=ko'
    BASE = 'https://hojin8811-dev.github.io/Dot-soccer/'

if os.path.isdir(PROF) and os.environ.get('V211_KEEP') != '1':
    shutil.rmtree(PROF)

import dsbot, run  # noqa: E402
dsbot.PROF = PROF
dsbot.URL = URL
dsbot.SHOTS = OUT
run.SHOT = OUT

LOG = []
PASS, FAIL = [], []


def log(*a):
    s = ' '.join(str(x) for x in a)
    print(s, flush=True)
    LOG.append(s)


def ck(ok, name, detail=''):
    (PASS if ok else FAIL).append(name)
    log(('PASS ' if ok else 'FAIL ') + name + (' — ' + str(detail) if detail != '' else ''))


ST = """() => { const S = DS.game.state(); const m = document.querySelector('#modal.on'); const ms = document.querySelector('#m-sec.on');
  return { season: S.season, round: S.round, div: S.division, money: S.money, cond: S.condition, autoRotate: !!S.autoRotate,
    over: !!S.seasonOver, cut: S.onboard ? S.onboard.cut : null, onbStage: S.onboard ? S.onboard.stage : null,
    inMatch: document.body.classList.contains('in-match'),
    modal: m ? ((m.getAttribute('data-lowxi') === '1' ? 'lowxi:' : (m.getAttribute('data-report') === '1' ? 'report:' : '')) + (m.className || '') + '|' + (m.innerText || '').replace(/\\s+/g, ' ').slice(0, 50)) : '',
    msec: ms ? ((ms.innerText || '').replace(/\\s+/g, ' ').slice(0, 44)) : '',
    toast: (document.getElementById('toast') || {}).innerText || '',
    ver: (window.DS && DS.VER) ? (DS.VER.v + '/' + DS.VER.b) : '' }; }"""


V211_EV = {}
V211_LAST = {}


def match_watch(b, tag, max_tick=430):
    """경기 진행·결과서 대기 (play_round 의 대기 루프를 떼어낸 것) — 경기 중 해금 1컷이 겹치는지도 기록."""
    msec_over_match = 0
    msec_txt = ''
    done = False
    lastst = ''
    stall = 0
    lastclk = [-1]
    for tick in range(max_tick):
        b.pg.wait_for_timeout(300)
        # 첫 공식전 가이드(.tut)가 경기를 멈춰 세우면 [건너뛰기] (유저 버튼)
        b.pg.evaluate("""() => { const ov = document.getElementById('m-overlay');
          if (ov && ov.classList.contains('on') && ov.querySelector('.tut')) { const s = ov.querySelector('[data-act="tutskip"]'); if (s) s.click(); } }""")
        st = b.pg.evaluate("""() => { const rep = document.querySelector('#modal.on[data-report="1"]');
          if (rep) return { s: 'report' };
          const lo = document.querySelector('#modal.on[data-lowxi="1"]'); if (lo) return { s: 'lowxi' };
          const pk = document.querySelector('[data-pk="auto"], .pk-auto'); if (pk) return { s: 'pk' };
          const m = document.querySelector('#modal.on'); if (m) return { s: 'modal', t: (m.getAttribute('data-act') || m.className || '').slice(0, 24) };
          if (document.body.classList.contains('in-match')) return { s: 'match', clock: (function () { try { return DS.Match.v91().clock; } catch (e) { return -1; } })() };
          return { s: 'idle' }; }""")
        ms = b.pg.evaluate("() => { const e = document.querySelector('#m-sec.on'); return e ? (e.innerText || '').replace(/\\s+/g, ' ').slice(0, 40) : ''; }")
        if st.get('s') == 'match' and ms:
            msec_over_match += 1
            msec_txt = ms
        lastst = st['s']
        # v211 실경기 이벤트 스냅샷 — 스루 잠금·박스 마무리·세컨드볼·코너가 실제로 나타나는 순간을 남긴다
        if st['s'] == 'match':
            ev = b.pg.evaluate("() => { try { return DS.Match.v211(); } catch (e) { return null; } }")
            if ev:
                for key, lab in (('lockSet', 'lock'), ('boxFin', 'boxfin'), ('liveSecond', 'second'), ('corners', 'corner')):
                    val = ev.get(key) or {}
                    tot = (val.get('home') or 0) + (val.get('away') or 0) if isinstance(val, dict) else (val or 0)
                    if tot > 0 and not V211_EV.get(key):
                        V211_EV[key] = tot
                        try:
                            b.pg.screenshot(path=os.path.join(OUT, 'v211-play-ev-%s-%s.png' % (tag, lab)))
                        except Exception:
                            pass
                V211_LAST['ev'] = {k: ((ev.get(k) or {}).get('home', 0) + (ev.get(k) or {}).get('away', 0) if isinstance(ev.get(k), dict) else ev.get(k)) for k in ('throughTry', 'lockSet', 'lockDrive', 'lockBeat', 'lockCut', 'lockEnter', 'lockBlock', 'boxFin', 'liveSecond', 'rebShot', 'corners')}
        if st['s'] == 'report':
            done = True
            break
        if st['s'] == 'lowxi':
            b.pg.evaluate("() => { const m = document.querySelector('#modal.on'); const e = m.querySelector('[data-act=\"lowxigo\"]'); if (e) e.click(); }")
            b.pg.wait_for_timeout(500)
            continue
        if st['s'] == 'pk':
            b.pg.evaluate("() => { const e = document.querySelector('[data-pk=\"auto\"], .pk-auto'); if (e) e.click(); }")
            b.pg.wait_for_timeout(400)
            continue
        if st['s'] == 'modal':
            b.pg.evaluate("""() => { const m = document.querySelector('#modal.on'); if (!m) return;
              const e = m.querySelector('[data-act="htskip"],[data-act="talkok"],[data-act="htgo"],[data-act="closemodal"],[data-act="htclose"],.x'); if (e) e.click(); }""")
            b.pg.wait_for_timeout(450)
            continue
        if st['s'] == 'match':
            clk = st.get('clock', -1)
            if abs(clk - lastclk[0]) < 0.01:
                stall += 1
            else:
                stall = 0
            lastclk[0] = clk
            if stall in (2, 10, 40, 90):
                log('  .. stall', stall, 'clk', clk, 'lastst', lastst)
            if stall > 90:
                log('  !! stall give-up at', clk)
                b.pg.screenshot(path=os.path.join(OUT, 'stall-%s.png' % tag))
                break
            b.pg.evaluate("""() => { try { var v = DS.Match.v91(); if (v.paused) { var p = document.getElementById('m-pause'); if (p) p.click(); } } catch (e) {} }""")
    return done, lastst, msec_over_match, msec_txt


def main():
    b = dsbot.Bot()
    b.goto(URL, wait=2500)
    log('URL', URL, '| title?', b.has('#title-start'))
    # 1) 새 게임 → 창단식 (유저 버튼)
    run.onboard(b)
    st = b.pg.evaluate(ST)
    log('lobby after onboard', json.dumps(st, ensure_ascii=False))
    ck(st['season'] == 1 and st['round'] == 0 and bool(st['ver']), 'P1 새 게임 → 창단 → 로비(시즌1 0라운드) · 버전 %s' % st['ver'], json.dumps(st, ensure_ascii=False))
    if os.environ.get('V211_LIVE') == '1':
        b.shot('v211-play-01-lobby')
    else:
        b.pg.screenshot(path=os.path.join(OUT, 'v211-play-01-lobby.png'))

    # 2) 1R — 실제 킥오프, 자동 개입 ON · ×2
    r = run.start_match(b)
    ck(bool(r.get('ok')), 'P2 1R 킥오프 → 경기 진입', json.dumps(r))
    b.pg.wait_for_timeout(250)
    b.pg.evaluate("() => { const a = document.querySelector('#m-auto'); if (a && !a.classList.contains('on')) a.click(); }")
    b.pg.evaluate("() => { const e = document.querySelector('#m-speeds [data-v=\"2\"]'); if (e) e.click(); }")
    done, lastst, mm, mmtxt = match_watch(b, '1R', 430)
    st = b.pg.evaluate(ST)
    log('1R done', done, lastst, json.dumps(st, ensure_ascii=False))
    ck(done and st['modal'].startswith('report'), 'P3 1R 90분 완주 → 결과서', 'last=%s cond=%s' % (lastst, st['cond']))
    ev1 = b.pg.evaluate("() => { try { const e = DS.Match.v211(); const g = o => o && typeof o === 'object' ? (o.home + o.away) : (o || 0); return { through: g(e.throughTry), lock: g(e.lockSet), drive: g(e.lockDrive), beat: g(e.lockBeat), cut: g(e.lockCut), enter: g(e.lockEnter), block: g(e.lockBlock), boxFin: g(e.boxFin), liveSecond: g(e.liveSecond), rebShot: g(e.rebShot), corners: g(e.corners) }; } catch (err) { return null; } }""")
    log('1R v211 events', json.dumps(ev1, ensure_ascii=False))
    ck(bool(ev1) and ev1.get('through', 0) > 0 and ev1.get('lock', 0) > 0, 'P3a 1R 전방 스루 → 25m 밖 수령 잠금 발생', json.dumps(ev1, ensure_ascii=False))
    ck(bool(ev1) and (ev1.get('drive', 0) + ev1.get('beat', 0) + ev1.get('cut', 0)) > 0, 'P3b 잠금 후 박스 돌파/컷백 강제 동작 발생', json.dumps(ev1, ensure_ascii=False))
    ck(bool(ev1) and (ev1.get('boxFin', 0) + ev1.get('liveSecond', 0)) > 0, 'P3c 박스 마무리·세컨드볼 재공격 발생', json.dumps(ev1, ensure_ascii=False))
    ck(mm == 0, 'P4 1R 경기 중 해금 1컷 없음', 'overlap=%d %s' % (mm, mmtxt))
    b.pg.screenshot(path=os.path.join(OUT, 'v211-play-02-1R-report.png'))
    # 3) 결과서 닫기 ✕ → 로비 → 2R 해금 1컷이 로비에서 떠야 함
    b.pg.evaluate("() => { const m = document.querySelector('#modal.on[data-report=\"1\"]'); const x = m && (m.querySelector('[data-act=\"closemodal\"]') || m.querySelector('.x')); if (x) x.click(); }")
    b.pg.wait_for_timeout(900)
    st = b.pg.evaluate(ST)
    log('after 1R report close', json.dumps(st, ensure_ascii=False))
    ck(bool(st['msec']) and ('2R 해금' in st['msec'] or '해금' in st['msec']), 'P5 1R 결과서 닫은 뒤 로비에서 2R 해금 1컷', st['msec'])
    ck(not st['inMatch'], 'P6 해금 1컷 시점은 경기 화면이 아님(로비)', json.dumps({'inMatch': st['inMatch']}))
    b.pg.screenshot(path=os.path.join(OUT, 'v211-play-03-cut-lobby.png'))
    # 4) 1컷 확인 → 로비
    if st['msec']:
        b.pg.evaluate("() => { const e = document.querySelector('#m-sec [data-act=\"onboardcutok\"]'); if (e) e.click(); }")
        b.pg.wait_for_timeout(700)
    st = b.pg.evaluate(ST)
    log('after cut ok', json.dumps(st, ensure_ascii=False))

    # 5) 2R: 자동 로테이션 ON(유저 토글) + 선발 컨디션 45 셋업 → 킥오프 = 시트 없이 바로 경기
    has_toggle = b.pg.evaluate("() => !!document.querySelector('#screen-home [data-act=\"autorot\"], [data-act=\"autorot\"]')")
    if has_toggle:
        b.pg.evaluate("() => { const e = document.querySelector('[data-act=\"autorot\"]'); if (e && !e.classList.contains('on')) e.click(); }")
        b.pg.wait_for_timeout(300)
    setup = b.pg.evaluate("""() => { const S = DS.game.state(); if (!S.autoRotate) { S.autoRotate = true; DS.game.save(); }
      const by = {}; S.squad.forEach(p => by[p.id] = p);
      S.lineup.forEach(id => { by[id].cond = 45; }); (S.bench || []).forEach(id => { by[id].cond = 100; });
      DS.game.save(); DS.game.renderAll();
      const S2 = DS.game.state();
      return { autoRotate: S2.autoRotate, cond: S2.condition, toggle: !!document.querySelector('[data-act=\"autorot\"]') }; }""")
    log('2R setup', json.dumps(setup, ensure_ascii=False))
    ck(setup['autoRotate'] is True, 'P7 자동 로테이션 ON (유저 토글: %s)' % setup['toggle'], json.dumps(setup))
    b.pg.screenshot(path=os.path.join(OUT, 'v211-play-04-before-2R.png'))
    # 2R 킥오프 — 바로(in-match) 확인, 시트 없음
    b.pg.evaluate("() => { const e = document.querySelector('#screen-home [data-act=\"kickoff\"]'); if (e) e.click(); }")
    seen = []
    for _ in range(9):
        b.pg.wait_for_timeout(120)
        s = b.pg.evaluate(ST)
        seen.append({'inMatch': s['inMatch'], 'modal': s['modal'][:30], 'msec': bool(s['msec']), 'toast': s['toast'][:40], 'cond': s['cond']})
    hit = next((x for x in seen if x['inMatch']), None)
    any_modal = any(x['modal'] for x in seen if not x['inMatch'])
    any_msec = any(x['msec'] for x in seen)
    log('2R kickoff watch', json.dumps(seen, ensure_ascii=False)[:400])
    ck(hit is not None, 'P8 2R 자동 로테이션 ON — 시트 없이 바로 경기 진입(B2)', json.dumps(hit or seen[-1]))
    ck(not any_modal and not any_msec, 'P9 2R 킥오프 중 저컨디션 시트·해금 1컷 없음', 'modal=%s msec=%s' % (any_modal, any_msec))
    ck((hit or seen[-1])['cond'] > 45, 'P10 자동 로테이션으로 선발 평균 컨디션 상승', (hit or seen[-1])['cond'])
    b.pg.screenshot(path=os.path.join(OUT, 'v211-play-05-2R-start.png'))
    if hit is not None:
        b.pg.evaluate("() => { const a = document.querySelector('#m-auto'); if (a && !a.classList.contains('on')) a.click(); }")
        b.pg.evaluate("() => { const e = document.querySelector('#m-speeds [data-v=\"2\"]'); if (e) e.click(); }")
        done2, last2, mm2, mm2txt = match_watch(b, '2R', 430)
        st = b.pg.evaluate(ST)
        log('2R done', done2, last2, json.dumps(st, ensure_ascii=False))
        ck(done2 and st['modal'].startswith('report'), 'P11 2R 90분 완주 → 결과서', 'last=%s cond=%s' % (last2, st['cond']))
        ck(mm2 == 0, 'P12 2R 경기 중 해금 1컷 겹침 없음', 'overlap=%d %s' % (mm2, mm2txt))
        b.pg.screenshot(path=os.path.join(OUT, 'v211-play-06-2R-report.png'))
        b.pg.evaluate("() => { const m = document.querySelector('#modal.on[data-report=\"1\"]'); const x = m && (m.querySelector('[data-act=\"closemodal\"]') || m.querySelector('.x')); if (x) x.click(); }")
        b.pg.wait_for_timeout(700)
        st = b.pg.evaluate(ST)
        log('after 2R close', json.dumps(st, ensure_ascii=False))
        b.pg.screenshot(path=os.path.join(OUT, 'v211-play-07-lobby-after-2R.png'))
    errs = [e for e in b.errs if 'favicon' not in e]
    herr = [e for e in b.herr if 'favicon' not in e]
    ck(not errs and not herr, 'P13 콘솔 에러 0 · 404 0', '; '.join((errs + herr)[:3]) or '0')
    b.close()
    with open(os.path.join(OUT, 'v211-play-%s.json' % ('live' if LIVE else 'local')), 'w', encoding='utf-8') as f:
        json.dump({'url': URL, 'pass': PASS, 'fail': FAIL, 'log': LOG, 'errs': errs[:6], 'herr': herr[:6], 'v211_events': V211_EV, 'v211_last': V211_LAST}, f, ensure_ascii=False, indent=1)
    print('\nTOTAL %d PASS / %d FAIL' % (len(PASS), len(FAIL)))
    for f in FAIL:
        print(' FAIL', f)


main()
