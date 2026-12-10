#!/usr/bin/env python3
"""v142c — 6개 외국어(en·ja·zh-TW·vi·es·pt) 로마자 폴백 · 한글 잔여 실측.

화면(홈·마이팀·클럽 6건물·이적시장 3건물·S매치 3건물·우편/공지·가이드·백과 6탭·비서실·상점 5탭)을
언어별로 순회하며 ① DS.I18N.romanizeText 로 넘어간 한국어(로마자 폴백) ② 화면에 남은 한글 을 모은다.
사람 이름(선수·감독·비서·구단명)의 로마자 표기는 설계상 정상이므로 이름만 따로 분류한다.

  python3 scripts/v142c_i18n_check.py en ja zh-TW      # 언어 지정
  python3 scripts/v142c_i18n_check.py all               # 6개 전부
결과: /workspace/tmp142c/i18n-<lang>.json · 콘솔에 판정
"""
import os, re, sys, json, functools, http.server, socketserver, threading

os.environ.setdefault('PLAYWRIGHT_BROWSERS_PATH', '/workspace/.cache/ms-playwright')
os.environ.setdefault('LD_LIBRARY_PATH', '/workspace/.cache/syslibs/usr/lib/x86_64-linux-gnu')
from playwright.sync_api import sync_playwright  # noqa: E402

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = '/workspace/tmp142c'
os.makedirs(OUT, exist_ok=True)
PORT = int(os.environ.get('PORT', '9441'))
LIVE = os.environ.get('DS_LIVE', '') == '1'
UA = ('Mozilla/5.0 (Linux; Android 13; SM-S908N) AppleWebKit/537.36 (KHTML, like Gecko) '
      'Chrome/124.0.0.0 Mobile Safari/537.36')
HANGUL = re.compile(r'[\uac00-\ud7a3]')
_DATA = open(os.path.join(REPO, 'js/data.js'), encoding='utf-8').read()
SUR = set(eval(re.search(r"var SURNAME = (\[[^\]]*\])", _DATA).group(1)))
GIV = set(eval(re.search(r"var GIVEN = (\[[^\]]*\])", _DATA).group(1)))


def is_name(t):
    b = re.sub(r'[^가-힣]', '', t)
    if not b:
        return False
    if re.fullmatch(r'[가-힣]{2,4}', b):
        return (b[0] in SUR and b[1:] in GIV) or (b[:2] in SUR and b[2:] in GIV)
    parts = re.findall(r'[가-힣]{2,4}', b)
    return bool(parts) and all((p[0] in SUR and p[1:] in GIV) or (p[:2] in SUR and p[2:] in GIV) for p in parts)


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
BASE = 'https://hojin8811-dev.github.io/Dot-soccer/' if LIVE else 'http://127.0.0.1:%d/' % PORT

MISS, HANG, NAMES = {}, {}, set()
STEPS = []


class P:
    def __init__(self, pw, lang, admin=False):
        self.lang = lang
        self.br = pw.chromium.launch()
        self.ctx = self.br.new_context(viewport={'width': 844, 'height': 390}, device_scale_factor=1,
                                       is_mobile=True, has_touch=True, user_agent=UA, locale='ko-KR')
        self.pg = self.ctx.new_page()
        self.errors = []
        self.pg.on('pageerror', lambda e: self.errors.append(str(e)[:200]))
        url = self.url()
        self.pg.goto(url, wait_until='load')
        self.pg.wait_for_timeout(600)
        self.pg.evaluate("() => { try { localStorage.clear(); } catch (e) {} }")
        self.pg.goto(url, wait_until='load')
        self.pg.wait_for_timeout(800)
        # 창단은 한국어로 진행(이름·구단명 로마자 폴백을 만들지 않기 위해)
        self.pg.evaluate("() => { try { DS.I18N.setLang('ko'); } catch (e) {} }")
        self.intro()
        self.pg.evaluate("(l) => { try { DS.I18N.setLang(l); } catch (e) {} }", lang)
        self.pg.wait_for_timeout(600)
        self.patch()
        self.collect_names()

    def url(self):
        return BASE + 'index.html?v=142&b=164&notitle=1&noopening=1&lang=' + self.lang

    def click(self, sel):
        return self.pg.evaluate("(s) => { const b = document.querySelector(s); if (b) { b.click(); return true; } return false; }", sel)

    def intro(self):
        for _ in range(3):
            if self.click('[data-act="fdcountry"]'):
                self.pg.wait_for_timeout(420)
                self.pg.evaluate("() => { const i = document.getElementById('fdw-name'); if (i && !i.value) i.value = '꼬마일레븐'; }")
                self.click('[data-act="fddone"]')
                self.pg.wait_for_timeout(500)
            else:
                break
        if self.click('[data-act="fdmpick"]'):
            self.pg.wait_for_timeout(500)
        self.pg.evaluate("() => { [].slice.call(document.querySelectorAll('[data-act=\"fddflip\"]')).forEach(b => b.click()); }")
        self.pg.wait_for_timeout(320)
        self.click('[data-act="fddraftdone"]')
        self.pg.wait_for_timeout(500)
        if self.click('[data-act="fdbrief"]'):
            self.pg.wait_for_timeout(500)
        for _ in range(20):
            if not self.click('#m-sec [data-act="sectnext"], #m-sec [data-act="sectdone"]'):
                break
            self.pg.wait_for_timeout(280)
        for _ in range(3):
            if not self.pg.evaluate("() => !!document.querySelector('[data-act=\"olclaim\"]')"):
                break
            self.click('[data-act="olpick"]')
            self.pg.wait_for_timeout(160)
            self.click('[data-act="olclaim"]')
            self.pg.wait_for_timeout(400)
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

    def collect_names(self):
        got = self.pg.evaluate("""() => {
            const out = [];
            const add = (n) => { if (n && typeof n === 'string') out.push(n); };
            try { (S.squad || []).forEach(p => add(p.name)); } catch (e) {}
            try { (S.reserve || []).forEach(p => add(p.name)); } catch (e) {}
            try { (S.youth || []).forEach(p => add(p.name)); } catch (e) {}
            try { (S.managers || []).forEach(m => add(m.name)); } catch (e) {}
            try { (S.coaches || []).forEach(m => add(m.name || m)); } catch (e) {}
            try { (DS.MANAGERS || []).forEach(m => add(m.name)); } catch (e) {}
            try { (DS.SECRETARIES || []).forEach(m => add(m.name)); } catch (e) {}
            try { (S.secs || []).forEach(m => add(typeof m === 'string' ? m : m.name)); } catch (e) {}
            try { add(S.name); add(S.clubName); add(DS.game.clubName ? DS.game.clubName() : ''); } catch (e) {}
            try { (DS.LEAGUE && DS.LEAGUE.teams || []).forEach(t => { add(t.name); add(t.short); }); } catch (e) {}
            return out;
        }""")
        for n in got:
            n = re.sub(r'\s+', '', str(n))
            if n:
                NAMES.add(n)

    def settle(self):
        for _ in range(6):
            self.dismiss_tutorial()
            if self.pg.evaluate("() => !!document.querySelector('[data-act=\"olclaim\"]')"):
                self.click('[data-act="olpick"]')
                self.pg.wait_for_timeout(160)
                self.click('[data-act="olclaim"]')
                self.pg.wait_for_timeout(380)
                continue
            if not self.modal_open():
                break
            self.close_all()

    def dismiss_tutorial(self):
        for _ in range(3):
            if not self.pg.evaluate("""() => { const b = document.querySelector('[data-act="sectskip"]');
                    if (!b) return false; const r = b.getBoundingClientRect(); if (r.width < 4) return false;
                    b.click(); return true; }"""):
                return
            self.pg.wait_for_timeout(260)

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
        self.pg.wait_for_timeout(160)

    def grab(self, tag):
        got = self.pg.evaluate("() => { const m = DS.I18N.__m || []; DS.I18N.__m = []; return m; }")
        for s in got:
            s = re.sub(r'\s+', ' ', str(s)).strip()
            if s:
                MISS[s] = MISS.get(s, 0) + 1
        # 화면에 남은 한글(입력값·스크립트 제외)
        hg = self.pg.evaluate("""() => {
            const out = [];
            const walk = document.createTreeWalker(document.body, NodeFilter.SHOW_TEXT, null);
            let n;
            while ((n = walk.nextNode())) {
                const p = n.parentNode;
                if (!p || /SCRIPT|STYLE|NOSCRIPT|TEXTAREA/.test(p.nodeName)) continue;
                const t = (n.nodeValue || '').trim();
                if (t && /[\\uac00-\\ud7a3]/.test(t)) out.push(t.slice(0, 90));
                if (out.length > 120) break;
            }
            document.querySelectorAll('[title],[placeholder],[aria-label],[alt]').forEach(el => {
                ['title', 'placeholder', 'aria-label', 'alt'].forEach(a => {
                    const v = el.getAttribute(a) || '';
                    if (/[\\uac00-\\ud7a3]/.test(v)) out.push('@' + a + ':' + v.slice(0, 70));
                });
            });
            return out;
        }""")
        for t in hg:
            HANG[t] = HANG.get(t, 0) + 1
        STEPS.append((tag, len(got), len(hg)))

    def go(self, fn, tag):
        try:
            fn()
        except Exception as e:
            print('  step err', tag, type(e).__name__, str(e)[:80], flush=True)
        self.pg.wait_for_timeout(260)
        self.grab(tag)


def hub(zone, key):
    def f():
        P.tab(PC, zone)
        for _ in range(3):
            if PC.pg.evaluate("(h) => { const b = document.querySelector('[data-hub=\"' + h + '\"]'); if (!b) return false; b.click(); return true; }", zone + ':' + key):
                PC.pg.wait_for_timeout(420)
                if PC.modal_open():
                    return
                PC.settle()
    return f


def act(a):
    def f():
        PC.close_all()
        PC.pg.evaluate("(a) => { const b = document.querySelector('#app [data-act=\"' + a + '\"]'); if (b) b.click(); }", a)
        PC.pg.wait_for_timeout(380)
    return f


def booktab(k):
    def f():
        PC.close_all()
        PC.pg.evaluate("() => { const b = document.querySelector('#app [data-act=\"guidesheet\"]'); if (b) b.click(); }")
        PC.pg.wait_for_timeout(360)
        PC.pg.evaluate("() => { const b = document.querySelector('#modal [data-act=\"guidebook\"]'); if (b) b.click(); }")
        PC.pg.wait_for_timeout(380)
        PC.pg.evaluate("(k) => { const b = document.querySelector('#modal [data-act=\"gbtab\"][data-t=\"' + k + '\"]'); if (b) b.click(); }", k)
        PC.pg.wait_for_timeout(380)
    return f


def iaptab(k):
    def f():
        PC.close_all()
        PC.pg.evaluate("(k) => { const b = document.querySelector('#app [data-act=\"iap\"][data-tab=\"' + k + '\"]'); if (b) b.click(); }", k)
        PC.pg.wait_for_timeout(450)
    return f


def i18n_sheet():
    PC.close_all()
    PC.pg.evaluate("() => { const b = document.querySelector('#app [data-act=\"langchip\"]'); if (b) b.click(); }")
    PC.pg.wait_for_timeout(420)


def main():
    global PC
    langs = sys.argv[1:] or ['en']
    if langs == ['all']:
        langs = ['en', 'ja', 'zh-TW', 'vi', 'es', 'pt']
    with sync_playwright() as pw:
        for lang in langs:
            MISS.clear()
            HANG.clear()
            NAMES.clear()
            STEPS.clear()
            print('== %s' % lang, flush=True)
            PC = P(pw, lang)
            pc = PC
            pc.go(lambda: pc.tab('home'), 'home')
            for t in ['form', 'tac', 'card', 'cond']:
                def f(t=t):
                    pc.tab('squad')
                    pc.pg.evaluate("(t) => { const b = document.querySelector('#app [data-sqp=\"' + t + '\"]'); if (b) b.click(); }", t)
                    pc.pg.wait_for_timeout(360)
                pc.go(f, 'squad:' + t)
            for z, hs in [('club', ['tactics', 'medical', 'youth', 'training', 'hof', 'office']),
                          ('shop', ['nego', 'scout', 'out']),
                          ('smatch', ['stadium', 'arena', 'hall'])]:
                pc.go(lambda z=z: pc.tab(z), z)
                for h in hs:
                    pc.go(hub(z, h), 'hub:%s:%s' % (z, h))
            pc.go(act('mailbox'), 'mail')
            pc.go(lambda: (pc.pg.evaluate("() => { const b = document.querySelector('#modal [data-mtab=\"notice\"], #modal .mt-tab:nth-child(2)'); if (b) b.click(); }"), pc.pg.wait_for_timeout(320)), 'notice')
            pc.go(act('guidesheet'), 'guide')
            for k in ['grow', 'trait', 'tactic', 'club', 'tour', 'youth']:
                pc.go(booktab(k), 'book:' + k)
            pc.go(act('secretary'), 'secretary')
            pc.go(act('snd'), 'snd')
            pc.go(i18n_sheet, 'langsheet')
            pc.close_all()
            # 상점(관리자) 5탭
            try:
                pc.pg.evaluate("() => { try { const a = DS.game.admin && DS.game.admin; if (a && a.set) a.set(true); } catch (e) {} }")
                pc.pg.wait_for_timeout(300)
                for k in ['sec', 'gold', 'pass', 'skin', 'club']:
                    pc.go(iaptab(k), 'iap:' + k)
            except Exception as e:
                print('  iap err', str(e)[:60], flush=True)
            rows = sorted(MISS.items(), key=lambda kv: (-kv[1], kv[0]))
            names_ok, bad = [], []
            for s, n in rows:
                if is_name(s):
                    names_ok.append((s, n))
                else:
                    bad.append((s, n))
            hb = [h for h in HANG if HANGUL.search(h)]
            print('%s · 로마자 폴백 %d(이름 %d · 문장 %d) · 한글 잔여 %d · 오류 %d'
                  % (lang, len(rows), len(names_ok), len(bad), len(hb), len(pc.errors)), flush=True)
            for s, n in bad[:40]:
                print('   ROMAN %3d %s' % (n, s[:100]))
            for h in hb[:20]:
                print('   HANG      %s' % h[:100])
            json.dump({'miss': rows, 'names': names_ok, 'bad': bad, 'hang': hb, 'errors': pc.errors,
                       'steps': STEPS}, open(os.path.join(OUT, 'i18n-%s.json' % lang.replace('-', '')), 'w'),
                      ensure_ascii=False, indent=1)
            pc.br.close()


if __name__ == '__main__':
    main()
