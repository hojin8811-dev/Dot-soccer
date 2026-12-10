#!/usr/bin/env python3
"""v142c — 정적 보강: data.js·game.js 의 '깨끗한' 한국어 문자열 리터럴을 뽑아 미번역을 찾는다.

화면 순회는 그 세이브에서 나온 변형만 잡는다(포메이션·롤·지시 이름은 조합이 많다).
그래서 코드에 박힌 문구를 통째로 넣어 보고, 사전에 없어 로마자로 떨어지는 것을 todo 에 흡수한다.

  python3 scripts/v142c_static.py            # en 기준
결과: /workspace/tmp142c/todo-en.json 에 추가
"""
import os, re, sys, json, functools, http.server, socketserver, threading

os.environ.setdefault('PLAYWRIGHT_BROWSERS_PATH', '/workspace/.cache/ms-playwright')
os.environ.setdefault('LD_LIBRARY_PATH', '/workspace/.cache/syslibs/usr/lib/x86_64-linux-gnu')
from playwright.sync_api import sync_playwright  # noqa: E402

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
TMP = '/workspace/tmp142c'
PORT = int(os.environ.get('PORT', '9442'))
HANGUL = re.compile(r'[\uac00-\ud7a3]')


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

DATA = open(os.path.join(REPO, 'js/data.js'), encoding='utf-8').read()
SUR = set(eval(re.search(r"var SURNAME = (\[[^\]]*\])", DATA).group(1)))
GIV = set(eval(re.search(r"var GIVEN = (\[[^\]]*\])", DATA).group(1)))
BAD = re.compile(r'[<>{}`$\\"=;]|https?://|function|=>|\.js\b|px\b|#[0-9a-f]{3,6}\b|aria-|data-|title=|class=', re.I)
OPONLY = re.compile(r'^[\s%+/·\-—×↑↓▲▼()\[\].,:!?0-9]*$')


def is_name(t):
    b = re.sub(r'[^가-힣]', '', t)
    if not b:
        return True
    if re.fullmatch(r'[가-힣]{2,4}', b):
        return (b[0] in SUR and b[1:] in GIV) or (b[:2] in SUR and b[2:] in GIV)
    return False


def literals():
    out = set()
    for name in ['data.js', 'game.js', 'match.js', 'v107.js', 'v108.js', 'v109.js', 'v112.js', 'v113.js',
                 'v135.js', 'iap.js', 'v142.js', 'pvp.js']:
        f = os.path.join(REPO, 'js', name)
        if not os.path.exists(f):
            continue
        s = open(f, encoding='utf-8').read()
        for m in re.finditer(r"'((?:[^'\\\n]|\\.)*)'|\"((?:[^\"\\\n]|\\.)*)\"", s):
            raw = m.group(1) if m.group(1) is not None else m.group(2)
            if not HANGUL.search(raw) or len(raw) > 160:
                continue
            try:
                val = raw.encode('utf-8').decode('unicode_escape').encode('latin-1').decode('utf-8')
            except Exception:
                val = raw
            val = re.sub(r'\s+', ' ', val).strip()
            if not val or BAD.search(val) or OPONLY.match(val) or is_name(val):
                continue
            if len(re.findall(r'[가-힣]', val)) < 2 or len(val) > 90:
                continue
            out.add(val)
    return sorted(out)


def main():
    lits = literals()
    print('clean korean literals', len(lits))
    with sync_playwright() as pw:
        br = pw.chromium.launch()
        pg = br.new_context(viewport={'width': 844, 'height': 390}).new_page()
        pg.goto('http://127.0.0.1:%d/index.html?v=142&b=164&notitle=1&noopening=1&lang=en' % PORT, wait_until='load')
        pg.wait_for_timeout(900)
        miss = pg.evaluate("""(arr) => {
            const I = DS.I18N, out = [];
            for (const s of arr) {
                const a = I.translate(s);
                if (a === I.romanizeText(s)) out.push(s);
            }
            return out;
        }""", lits)
        br.close()
    todo_path = os.path.join(TMP, 'todo-en.json')
    todo = dict(json.load(open(todo_path)))
    added = [s for s in miss if s not in todo]
    for s in added:
        todo[s] = 1
    json.dump(sorted(todo.items(), key=lambda kv: (-kv[1], kv[0])), open(todo_path, 'w'), ensure_ascii=False, indent=1)
    print('정적 미번역', len(miss), '· 새로 추가', len(added), '· 전체', len(todo))
    for s in added[:40]:
        print('  +', s[:100])


if __name__ == '__main__':
    main()
