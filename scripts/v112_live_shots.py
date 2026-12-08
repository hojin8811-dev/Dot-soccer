#!/usr/bin/env python3
"""v112 — 라이브 실기 캡처 3장(LIVE- 접두) : 오프닝 1컷 · 결과서 코믹 한 줄 · 스페인어 창단식.
   python3 scripts/v112_live_shots.py
"""
import os, sys

os.environ.setdefault('PLAYWRIGHT_BROWSERS_PATH', '/workspace/pwbrowsers')
os.environ['LD_LIBRARY_PATH'] = '/workspace/work/.syslibs/root/usr/lib/x86_64-linux-gnu:/workspace/.cache/syslibs/usr/lib/x86_64-linux-gnu' + (
    ':' + os.environ['LD_LIBRARY_PATH'] if os.environ.get('LD_LIBRARY_PATH') else '')
from playwright.sync_api import sync_playwright

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
CHROME = os.environ.get('CHROME', '/workspace/work/bin/chrome.sh')
BASE = 'https://hojin8811-dev.github.io/Dot-soccer'
SHOT = os.path.join(ROOT, 'browser', 'v112')
SKIP = "()=>{var b=document.querySelector('#m-sec [data-act=\"sectskip\"]'); if(b) b.click();}"
SETUP = """()=>{var S=DS.game.state();S.tut={done:true,step:0,runs:1};S.secretary.hide=99;S.secretary.tut={done:true,step:0,runs:1};
  S.squad.forEach(p=>p.cond=100);S.condition=100;S.money=500000;DS.game.save();DS.game.renderAll();}"""

with sync_playwright() as pw:
    b = pw.chromium.launch(executable_path=CHROME)
    ctx = b.new_context(viewport={'width': 844, 'height': 390}, locale='ko-KR')
    pg = ctx.new_page()
    pg.goto(BASE + '/index.html?notitle=1&noopening=1&lang=ko&live=' + str(os.getpid()), wait_until='domcontentloaded')
    pg.wait_for_timeout(2600)
    pg.evaluate("()=>{try{DS.game.secretary.found.skip();}catch(e){}}")
    pg.wait_for_timeout(1500)
    pg.evaluate(SKIP)
    pg.wait_for_timeout(400)
    pg.evaluate(SETUP)
    pg.wait_for_timeout(400)
    pg.evaluate("()=>{try{DS.game.v92Opening.show();}catch(e){}}")
    pg.wait_for_timeout(900)
    pg.screenshot(path=os.path.join(SHOT, 'v112-LIVE-opening-cut1-844x390.png'))
    pg.evaluate("()=>{try{window.__DS_OPENING_HIDE();}catch(e){}}")
    pg.wait_for_timeout(300)
    pg.evaluate("()=>DS.game.setTab('home')")
    pg.wait_for_timeout(600)
    pg.evaluate("()=>{var e=document.querySelector('[data-act=\"kickoff\"]'); if(e) e.click();}")
    pg.wait_for_timeout(3000)
    pg.evaluate("()=>{try{DS.Match.skipToEnd();}catch(e){}}")
    pg.wait_for_timeout(4200)
    pg.evaluate("()=>{var S=DS.game.state(); if(S.lastReport) DS.game.showReport(S.lastReport);}")
    pg.wait_for_timeout(900)
    pg.screenshot(path=os.path.join(SHOT, 'v112-LIVE-report-844x390.png'))
    res = pg.evaluate("()=>{var e=document.querySelector('#modal .cr1-drip'); return e?e.innerText:'';}")
    print('result drip:', res)
    b.close()
