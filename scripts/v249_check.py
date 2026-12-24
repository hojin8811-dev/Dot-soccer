#!/usr/bin/env python3
"""v249 — 명예의 전당 올스타 11 ↔ PvP 구단 코드 연결 검증."""
import os, functools, http.server, socketserver, threading
from playwright.sync_api import sync_playwright
HERE=os.path.dirname(os.path.abspath(__file__)); REPO=os.path.dirname(HERE)
PORT=int(os.environ.get('DS_PORT','9849')); BASE='http://127.0.0.1:%d/'%PORT
class HX(http.server.SimpleHTTPRequestHandler):
    def log_message(self,*a): pass
def main():
    socketserver.TCPServer.allow_reuse_address=True
    srv=socketserver.ThreadingTCPServer(('127.0.0.1',PORT),functools.partial(HX,directory=REPO))
    threading.Thread(target=srv.serve_forever,daemon=True).start()
    errs=[]
    with sync_playwright() as pw:
        br=pw.chromium.launch(executable_path='/home/hatch/.cache/ms-playwright/chromium-1260/chrome-linux64/chrome',args=['--no-sandbox','--disable-dev-shm-usage'])
        ctx=br.new_context(viewport={'width':844,'height':390}); pg=ctx.new_page()
        pg.on('pageerror',lambda e:errs.append(str(e)[:160]))
        pg.goto(BASE+'?lang=ko&notitle=1&noopening=1',wait_until='load'); pg.wait_for_timeout(2200)
        r=pg.evaluate("""() => { var out={};
          out.ex=DS.game.v249.hofCode();
          var imp=DS.Pvp.importSquadCode(out.ex.code);
          out.imp={ok:imp.ok, club:imp.snap&&imp.snap.club, power:imp.snap&&imp.snap.power,
                   players:imp.snap&&imp.snap.players.length,
                   starters:imp.snap&&imp.snap.players.slice(0,11).map(function(p){return p.name;})};
          out.hofBtn=DS.game.v249.hofHTML().indexOf('hofpvpcode')>=0;
          out.pvpBtn=DS.game.v249.pvpHTML().indexOf('hofopen')>=0;
          out.money=DS.game.state().money;
          return out; }""")
        print(r); print('pageerrors',errs)
        assert r['ex']['ok'] and r['ex']['players']==18
        assert r['imp']['ok'] and r['imp']['players']==18 and r['imp']['power']==r['ex']['power']
        assert '올스타' in r['imp']['club']
        assert r['hofBtn'] and r['pvpBtn'] and not errs
        print('PASS v249')
if __name__=='__main__': main()
