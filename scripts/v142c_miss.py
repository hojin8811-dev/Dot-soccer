#!/usr/bin/env python3
"""v142c — 로마자 폴백(한국어 미번역) 전수 수집 (그룹별 실행).

DS.I18N.romanizeText 를 감싸 '사전·패턴·조각 어디에도 걸리지 않아 로마자로 넘어간 한국어'를
화면 순회로 모은다.  그룹으로 나눠 실행하고 마지막에 합친다(셸 300초 제한 회피).

  python3 scripts/v142c_miss.py en home squad club
  python3 scripts/v142c_miss.py en top book shop smatch match
결과: /workspace/tmp142c/miss-<lang>-<group>.json
"""
import os, re, sys, json, functools, http.server, socketserver, threading

os.environ.setdefault('PLAYWRIGHT_BROWSERS_PATH', '/workspace/.cache/ms-playwright')
os.environ.setdefault('LD_LIBRARY_PATH', '/workspace/.cache/syslibs/usr/lib/x86_64-linux-gnu')
from playwright.sync_api import sync_playwright  # noqa: E402

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = '/workspace/tmp142c'
os.makedirs(OUT, exist_ok=True)
PORT = int(os.environ.get('PORT', 9421))
UA = ('Mozilla/5.0 (Linux; Android 13; SM-S908N) AppleWebKit/537.36 (KHTML, like Gecko) '
      'Chrome/124.0.0.0 Mobile Safari/537.36')


class H(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a):
        pass

    def handle(self):
        try:
            http.server.SimpleHTTPRequestHandler.handle(self)
        except (BrokenPipeError, ConnectionResetError):
            pass


socketserver.TCPServer.allow_reuse_address = True
srv = socketserver.TCPServer(('127.0.0.1', PORT), functools.partial(H, directory=REPO))
threading.Thread(target=srv.serve_forever, daemon=True).start()
BASE = 'http://127.0.0.1:%d/index.html' % PORT

MISS = {}
LOG = []
ADMIN = False


class P:
    def __init__(self, pw, lang):
        self.lang = lang
        self.br = pw.chromium.launch()
        self.ctx = self.br.new_context(viewport={'width': 844, 'height': 390}, device_scale_factor=1,
                                       is_mobile=True, has_touch=True, user_agent=UA, locale='ko-KR')
        self.pg = self.ctx.new_page()
        self.errors = []
        self.pg.on('pageerror', lambda e: self.errors.append(str(e)[:200]))
        self.pg.goto(self.url(), wait_until='load')
        self.pg.wait_for_timeout(600)
        self.pg.evaluate("() => { try { localStorage.clear(); } catch (e) {} }")
        self.pg.goto(self.url(), wait_until='load')
        self.pg.wait_for_timeout(800)
        self.intro()
        if ADMIN:
            self.pg.goto(self.url() + '&admin=1', wait_until='load')
            self.pg.wait_for_timeout(900)
            self.settle()
        self.patch()

    def url(self):
        return BASE + '?v=142&b=164&notitle=1&noopening=1&lang=' + self.lang

    def click(self, sel):
        return self.pg.evaluate("(s) => { const b = document.querySelector(s); if (b) { b.click(); return true; } return false; }", sel)

    def intro(self):
        for _ in range(3):
            if self.click('[data-act="fdcountry"]'):
                self.pg.wait_for_timeout(420)
                self.pg.evaluate("() => { const i = document.getElementById('fdw-name'); if (i && !i.value) i.value = '꼬마일레븐'; }")
                self.click('[data-act="fddone"]')
                self.pg.wait_for_timeout(520)
            else:
                break
        if self.click('[data-act="fdmpick"]'):
            self.pg.wait_for_timeout(500)
        self.pg.evaluate("() => { [].slice.call(document.querySelectorAll('[data-act=\"fddflip\"]')).forEach(b => b.click()); }")
        self.pg.wait_for_timeout(320)
        self.click('[data-act="fddraftdone"]')
        self.pg.wait_for_timeout(520)
        if self.click('[data-act="fdbrief"]'):
            self.pg.wait_for_timeout(520)
        for _ in range(20):
            if not self.click('#m-sec [data-act="sectnext"], #m-sec [data-act="sectdone"]'):
                break
            self.pg.wait_for_timeout(280)
        for _ in range(3):
            if not self.pg.evaluate("() => !!document.querySelector('[data-act=\"olclaim\"]')"):
                break
            self.click('[data-act="olpick"]')
            self.pg.wait_for_timeout(180)
            self.click('[data-act="olclaim"]')
            self.pg.wait_for_timeout(420)
        self.settle()

    def patch(self):
        self.pg.evaluate("""() => {
            const I = DS.I18N;
            if (I.__patched) return;
            I.__m = [];
            const orig = I.romanizeText;
            I.romanizeText = function (s) {
                const out = orig.call(I, s);
                try { if (out !== s) I.__m.push(String(s)); } catch (e) {}
                return out;
            };
            I.__patched = 1;
        }""")

    def harvest(self, tag):
        got = self.pg.evaluate("() => { const m = DS.I18N.__m || []; DS.I18N.__m = []; return m; }")
        for s in got:
            s = re.sub(r'\s+', ' ', str(s)).strip()
            if s:
                MISS[s] = MISS.get(s, 0) + 1
        if got:
            LOG.append((tag, len(got)))

    def settle(self):
        for _ in range(6):
            self.dismiss_tutorial()
            if self.pg.evaluate("() => !!document.querySelector('[data-act=\"olclaim\"]')"):
                self.click('[data-act="olpick"]')
                self.pg.wait_for_timeout(180)
                self.click('[data-act="olclaim"]')
                self.pg.wait_for_timeout(380)
                continue
            if not self.modal_open():
                break
            self.close_all()

    def dismiss_tutorial(self):
        for _ in range(3):
            if not self.pg.evaluate("""() => { const b = document.querySelector('[data-act="sectskip"]');
                    if (!b) return false; const r = b.getBoundingClientRect();
                    if (r.width < 4) return false; b.click(); return true; }"""):
                return
            self.pg.wait_for_timeout(280)

    def modal_open(self):
        return self.pg.evaluate("() => { const m = document.getElementById('modal'); return !!(m && (m.className || '').indexOf('on') >= 0); }")

    def close_all(self):
        for _ in range(8):
            if not self.modal_open():
                return
            self.pg.evaluate("() => { try { DS.game.closeModal(); } catch (e) {} }")
            self.pg.wait_for_timeout(200)

    def tab(self, name):
        self.close_all()
        self.pg.evaluate("(t) => { const b = document.querySelector('.tabbar button[data-tab=\"' + t + '\"]'); if (b) b.click(); }", name)
        self.pg.wait_for_timeout(420)
        self.dismiss_tutorial()
        self.settle()
        self.pg.wait_for_timeout(180)

    def items(self, root):
        return self.pg.evaluate("""(sel) => {
            const out = []; const seen = {};
            const r = document.querySelector(sel);
            if (!r) return out;
            r.querySelectorAll('button, [data-act], [data-hub], [role="button"]').forEach((el) => {
                const b = el.getBoundingClientRect();
                if (b.width < 4 || b.height < 4) return;
                const s = getComputedStyle(el);
                if (s.visibility === 'hidden' || s.display === 'none' || +s.opacity === 0) return;
                const label = (el.innerText || el.value || el.getAttribute('aria-label') || el.title || '').trim().replace(/\\s+/g, ' ').slice(0, 48);
                const act = el.getAttribute('data-act') || '';
                const hub = el.getAttribute('data-hub') || '';
                const key = act + '|' + hub + '|' + label + '|' + (el.className || '').toString().slice(0, 24);
                seen[key] = (seen[key] || 0) + 1;
                out.push({ key: key + '#' + seen[key], act: act, hub: hub, label: label });
            });
            return out;
        }""", root)

    def click_key(self, sel, key):
        return self.pg.evaluate("""([sel, key]) => {
            const r = document.querySelector(sel);
            if (!r) return false;
            const seen = {}; let hit = false;
            r.querySelectorAll('button, [data-act], [data-hub], [role="button"]').forEach((el) => {
                if (hit) return;
                const b = el.getBoundingClientRect();
                if (b.width < 4 || b.height < 4) return;
                const s = getComputedStyle(el);
                if (s.visibility === 'hidden' || s.display === 'none' || +s.opacity === 0) return;
                const label = (el.innerText || el.value || el.getAttribute('aria-label') || el.title || '').trim().replace(/\\s+/g, ' ').slice(0, 48);
                const act = el.getAttribute('data-act') || '';
                const hub = el.getAttribute('data-hub') || '';
                const k0 = act + '|' + hub + '|' + label + '|' + (el.className || '').toString().slice(0, 24);
                seen[k0] = (seen[k0] || 0) + 1;
                if (k0 + '#' + seen[k0] === key) { el.click(); hit = true; }
            });
            return hit;
        }""", [sel, key])

    def sweep(self, open_fn, tag, depth=1, limit=40, skip=()):
        """시트를 열고 내부 버튼을 하나씩 눌러 하위 시트 문구까지 모은다."""
        open_fn()
        self.pg.wait_for_timeout(400)
        self.harvest(tag)
        for d in range(depth):
            open_fn()
            self.pg.wait_for_timeout(360)
            sel = '#modal' if self.modal_open() else '#app'
            its = self.items(sel)
            for c in its[:limit]:
                if c['act'] in ('tab', 'secclose', 'sectskip', 'sectprev', 'sectnext', 'admintap'):
                    continue
                if any(x in c['label'] for x in skip):
                    continue
                self.close_all()
                open_fn()
                self.pg.wait_for_timeout(320)
                sel2 = '#modal' if self.modal_open() else '#app'
                if not self.click_key(sel2, c['key']):
                    continue
                self.pg.wait_for_timeout(460)
                self.harvest('%s>%s' % (tag, c['label'][:20]))
                self.close_all()
        self.close_all()


def hub_zone(p, zone, hub):
    def f():
        p.close_all()
        p.tab(zone)
        for _ in range(3):
            if p.pg.evaluate("(h) => { const b = document.querySelector('[data-hub=\"' + h + '\"]'); if (!b) return false; b.click(); return true; }", hub):
                p.pg.wait_for_timeout(420)
                p.dismiss_tutorial()
                if p.modal_open():
                    return
                p.settle()
            else:
                break
    return f


def top_act(p, act):
    def f():
        p.close_all()
        p.pg.evaluate("(a) => { const b = document.querySelector('#app [data-act=\"' + a + '\"]'); if (b) b.click(); }", act)
        p.pg.wait_for_timeout(380)
    return f


SKIP = ('초기화', '방출', '이적', '판매', '해고', '삭제', '결제', '구매', '복원', '로그아웃', '계정')


def g_home(p):
    p.tab('home')
    p.harvest('home')
    for act in ['decksheet', 'infotoggle', 'standings', 'cupbracket', 'schedule', 'ranking', 'retire']:
        p.sweep(top_act(p, act), 'home:' + act, depth=0)
    p.sweep(lambda: p.tab('home'), 'home-sheet', depth=1, limit=30, skip=SKIP)


def g_squad(p):
    for t in ['form', 'tac', 'card', 'cond']:
        p.tab('squad')
        p.pg.evaluate("(t) => { const b = document.querySelector('#app [data-sqp=\"' + t + '\"]'); if (b) b.click(); }", t)
        p.pg.wait_for_timeout(420)
        p.harvest('squad-' + t)
    p.sweep(lambda: p.tab('squad'), 'squad-sheet', depth=1, limit=34, skip=SKIP)


def g_club(p):
    p.tab('club')
    p.harvest('club-hub')
    for h in ['tactics', 'medical', 'youth', 'training', 'hof', 'office']:
        p.sweep(hub_zone(p, 'club', 'club:' + h), 'hub:' + h, depth=1, limit=34, skip=SKIP)


def g_shop(p):
    p.tab('shop')
    p.harvest('shop-hub')
    for h in ['nego', 'scout', 'out']:
        p.sweep(hub_zone(p, 'shop', 'shop:' + h), 'hub:' + h, depth=1, limit=34, skip=SKIP)


def g_smatch(p):
    p.tab('smatch')
    p.harvest('smatch-hub')
    for h in ['stadium', 'arena', 'hall']:
        p.sweep(hub_zone(p, 'smatch', 'smatch:' + h), 'hub:' + h, depth=1, limit=34, skip=SKIP)


def g_top(p):
    for act in ['mailbox', 'guidesheet', 'secretary', 'adsheet', 'snd', 'iap']:
        p.sweep(top_act(p, act), 'top:' + act, depth=1, limit=24, skip=SKIP)
    # 공지 탭 · 우편 펼치기
    p.sweep(top_act(p, 'mailbox'), 'mail', depth=0)
    p.pg.evaluate("() => { const b = document.querySelector('#modal [data-mtab=\"notice\"], #modal .mt-tab:nth-child(2)'); if (b) b.click(); }")
    p.pg.wait_for_timeout(350)
    p.harvest('notice')
    for i in range(4):
        p.pg.evaluate("(i) => { const b = document.querySelectorAll('#modal [data-mnt], #modal .nt-row')[i]; if (b) b.click(); }", i)
        p.pg.wait_for_timeout(300)
        p.harvest('notice-%d' % i)


def g_book(p):
    def open_book():
        p.close_all()
        p.pg.evaluate("() => { const b = document.querySelector('#app [data-act=\"guidesheet\"]'); if (b) b.click(); }")
        p.pg.wait_for_timeout(380)
        p.pg.evaluate("() => { const b = document.querySelector('#modal [data-act=\"guidebook\"]'); if (b) b.click(); }")
        p.pg.wait_for_timeout(420)

    open_book()
    p.harvest('book')
    for kk in ['grow', 'trait', 'tactic', 'club', 'tour', 'youth']:
        open_book()
        p.pg.evaluate("(k) => { const b = document.querySelector('#modal [data-act=\"gbtab\"][data-t=\"' + k + '\"]'); if (b) b.click(); }", kk)
        p.pg.wait_for_timeout(380)
        p.harvest('book-' + kk)
        for _ in range(3):
            p.pg.evaluate("() => { const r = document.querySelector('#modal .sheet-body') || document.querySelector('#modal'); if (r) r.scrollTop += 1200; }")
            p.pg.wait_for_timeout(220)
            p.harvest('book-' + kk + '-s')
    p.close_all()


def g_match(p):
    p.tab('home')
    p.pg.evaluate("() => { const b = document.querySelector('#app [data-act=\"kick\"]'); if (b) b.click(); }")
    p.pg.wait_for_timeout(1400)
    p.harvest('match-0')
    for step in range(10):
        p.pg.wait_for_timeout(600)
        p.harvest('match-%d' % (step + 1))
        if step == 2:
            p.pg.evaluate("() => { const b = document.querySelector('#app [data-act=\"touchdrawer\"]'); if (b) b.click(); }")
            p.pg.wait_for_timeout(450)
            p.harvest('match-drawer')
            p.pg.evaluate("() => { const b = document.querySelector('#app [data-act=\"touchdrawer\"]'); if (b) b.click(); }")
            p.pg.wait_for_timeout(300)


def mk_hub(zone, hub):
    def f(p):
        p.tab(zone)
        p.harvest(zone + '-hub')
        p.sweep(hub_zone(p, zone, zone + ':' + hub), 'hub:' + hub, depth=1, limit=30, skip=SKIP)
    return f


GROUPS = {'home': g_home, 'squad': g_squad, 'club': g_club, 'shop': g_shop,
          'smatch': g_smatch, 'top': g_top, 'book': g_book, 'match': g_match}
for _z, _hs in [('club', ['tactics', 'medical', 'youth', 'training', 'hof', 'office']),
                ('shop', ['nego', 'scout', 'out']), ('smatch', ['stadium', 'arena', 'hall'])]:
    for _h in _hs:
        GROUPS[_z + ':' + _h] = mk_hub(_z, _h)


def main():
    global ADMIN
    lang = sys.argv[1] if len(sys.argv) > 1 else 'en'
    groups = sys.argv[2:] or list(GROUPS)
    with sync_playwright() as pw:
        for g in groups:
            if g not in GROUPS:
                print('skip unknown group', g)
                continue
            MISS.clear()
            LOG.clear()
            ADMIN = (g.startswith('shop'))
            print('== %s / %s' % (lang, g), flush=True)
            p = P(pw, lang)
            try:
                GROUPS[g](p)
            except Exception as e:
                print('ERR', type(e).__name__, str(e)[:200], flush=True)
            p.harvest('final')
            rows = sorted(MISS.items(), key=lambda kv: (-kv[1], kv[0]))
            path = os.path.join(OUT, 'miss-%s-%s.json' % (lang.replace('-', ''), g))
            json.dump(rows, open(path, 'w'), ensure_ascii=False, indent=1)
            print('%s/%s misses %d · errors %d' % (lang, g, len(rows), len(p.errors)), flush=True)
            p.br.close()


if __name__ == '__main__':
    main()
