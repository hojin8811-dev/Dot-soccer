#!/usr/bin/env python3
"""v92 — 오프닝 4컷 검수 하네스 (로컬 http.server + Playwright Chromium).

확인 항목
  1. 타이틀(게임 시작) → 오프닝 4컷이 이어서 뜨고, 1 / 4 ~ 4 / 4 · 버튼 문구(다음 → 시작하기)가 맞다
  2. 844×390 에서 카피·점·버튼이 잘리지 않고 겹치지 않는다(rect 실측)
  3. 마지막 장 [시작하기] → 오프닝이 닫히고 localStorage 기억 · 두 번째 접속에는 안 뜬다
  4. [건너뛰기] · [? 가이드] 시트의 [▶ 오프닝 다시 보기] · __DS_OPENING_SHOW/HIDE
  5. 390×844 세로(가로 회전 안내 위)에서도 깨지지 않는다
  6. window.__DS_ERRS 비어 있음

사용법:  python3 scripts/v92_check.py            (스크린샷은 preview/v92/)
"""
import json
import os
import subprocess
import sys
import time
import urllib.request

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, "preview", "v92")
PORT = 8091
BASE = "http://127.0.0.1:%d/index.html?v=92&b=95" % PORT

from playwright.sync_api import sync_playwright  # noqa: E402


def shot(pg, name):
    os.makedirs(OUT, exist_ok=True)
    p = os.path.join(OUT, name)
    pg.screenshot(path=p)
    return p


def main():
    os.makedirs(OUT, exist_ok=True)
    srv = subprocess.Popen([sys.executable, "-m", "http.server", str(PORT), "--bind", "127.0.0.1"],
                           cwd=ROOT, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    for _ in range(40):
        try:
            urllib.request.urlopen("http://127.0.0.1:%d/index.html" % PORT, timeout=1)
            break
        except Exception:
            time.sleep(0.15)
    ok, fail = 0, 0
    notes = []

    def check(name, cond, extra=""):
        nonlocal ok, fail
        if cond:
            ok += 1
            print("  ✓", name)
        else:
            fail += 1
            print("  ✗", name, extra)
            notes.append(name + " " + str(extra))

    try:
        with sync_playwright() as pw:
            b = pw.chromium.launch()
            pg = b.new_page(viewport={"width": 844, "height": 390}, device_scale_factor=2)
            errs = []
            pg.on("pageerror", lambda e: errs.append(str(e)))
            pg.goto(BASE, wait_until="load")
            pg.wait_for_timeout(1400)

            print("[1] 타이틀 → 오프닝")
            check("타이틀이 떠 있다", pg.evaluate("window.__DS_TITLE_STATE") == "shown")
            pg.click("#title-splash")
            pg.wait_for_timeout(1400)
            check("오프닝이 열렸다", pg.evaluate("document.getElementById('opening').classList.contains('on')"))
            check("1 / 4", pg.evaluate("document.getElementById('op-step').textContent") == "1 / 4",
                  pg.evaluate("document.getElementById('op-step').textContent"))
            check("버튼 = 다음", pg.evaluate("document.getElementById('op-next').textContent") == "다음")
            check("이전 비활성", pg.evaluate("document.getElementById('op-prev').disabled") is True)
            check("카피 2줄 이내", pg.evaluate(
                "(()=>{const p=document.getElementById('op-text');const l=parseFloat(getComputedStyle(p).lineHeight);"
                "return p.getBoundingClientRect().height<=l*2.4})()"))
            check("그림 로드", pg.evaluate(
                "(()=>{const i=document.getElementById('op-art');return i.complete&&i.naturalWidth>800})()"))
            shot(pg, "opening-1.png")

            print("[2] 844×390 레이아웃")
            box = pg.evaluate("""(()=>{
              const g=(s)=>{const r=document.querySelector(s).getBoundingClientRect();
                return {t:r.top,b:r.bottom,l:r.left,r:r.right,w:r.width,h:r.height};};
              const capEl=document.querySelector('.op-cap');
              return {stage:g('.op-stage'),cap:g('.op-cap'),bar:g('.op-bar'),head:g('.op-head'),
                next:g('#op-next'),skip:g('#op-skip'),dots:g('.op-dots'),
                vw:innerWidth,vh:innerHeight,
                capOver:capEl.scrollHeight-capEl.clientHeight};
            })()""")
            check("상단 제목이 화면 안", box["head"]["t"] >= 0 and box["head"]["b"] < box["stage"]["b"])
            check("카피가 바 위에 붙어 있다(겹침 0)", abs(box["cap"]["b"] - box["stage"]["b"]) <= 1.5,
                  (box["cap"]["b"], box["stage"]["b"]))
            check("버튼이 화면 안", box["bar"]["b"] <= box["vh"] + 0.5 and box["skip"]["l"] >= 0)
            check("버튼 높이 34px 이상", box["next"]["h"] >= 34, box["next"]["h"])
            check("카피 넘침 0", box["capOver"] <= 0, box["capOver"])
            check("점 4개", pg.evaluate("document.querySelectorAll('.op-dots i').length") == 4)

            print("[3] 다음 · 이전")
            for i in (2, 3, 4):
                pg.click("#op-next")
                pg.wait_for_timeout(700)
                check("%d / 4" % i, pg.evaluate("document.getElementById('op-step').textContent") == "%d / 4" % i,
                      pg.evaluate("document.getElementById('op-step').textContent"))
                check("그림 %d 로드" % i, pg.evaluate(
                    "(()=>{const i=document.getElementById('op-art');return i.complete&&i.naturalWidth>800})()"))
                shot(pg, "opening-%d.png" % i)
            check("마지막 버튼 = 시작하기", pg.evaluate("document.getElementById('op-next').textContent") == "시작하기")
            pg.click("#op-prev")
            pg.wait_for_timeout(500)
            check("이전 → 3 / 4", pg.evaluate("document.getElementById('op-step').textContent") == "3 / 4")
            pg.click("#op-next")
            pg.wait_for_timeout(400)

            print("[4] 시작하기 → 로비 · 기억")
            pg.click("#op-next")
            pg.wait_for_timeout(700)
            check("오프닝 닫힘", not pg.evaluate("document.getElementById('opening').classList.contains('on')"))
            check("localStorage 기억", pg.evaluate("localStorage.getItem('dot-soccer-opening-v1')") == "1")
            check("로비 탭 5개", pg.evaluate("document.querySelectorAll('.tabbar button').length") == 5)
            shot(pg, "lobby-after.png")

            pg.goto(BASE, wait_until="load")
            pg.wait_for_timeout(1200)
            pg.click("#title-splash")
            pg.wait_for_timeout(1600)
            check("두 번째 접속엔 안 뜬다", not pg.evaluate("document.getElementById('opening').classList.contains('on')"))

            print("[5] 다시 보기(가이드 시트 · API)")
            pg.evaluate("localStorage.removeItem('dot-soccer-opening-v1')")
            pg.evaluate("DS.game.v92Opening.show()")
            pg.wait_for_timeout(600)
            check("API show()", pg.evaluate("document.getElementById('opening').classList.contains('on')"))
            pg.keyboard.press("Escape")
            pg.wait_for_timeout(400)
            check("Esc 로 닫힘", not pg.evaluate("document.getElementById('opening').classList.contains('on')"))
            pg.evaluate("document.querySelector('[data-act=\"guidesheet\"]').click()")
            pg.wait_for_timeout(500)
            check("가이드 시트에 [▶ 오프닝 다시 보기]", pg.evaluate(
                "!!document.querySelector('#modal [data-act=\"opening\"]')"))
            pg.evaluate("document.querySelector('#modal [data-act=\"opening\"]').click()")
            pg.wait_for_timeout(700)
            check("시트에서 다시 보기 열림", pg.evaluate("document.getElementById('opening').classList.contains('on')"))
            shot(pg, "opening-replay.png")
            pg.click("#op-skip")
            pg.wait_for_timeout(500)
            check("건너뛰기 닫힘", not pg.evaluate("document.getElementById('opening').classList.contains('on')"))
            check("건너뛰기 토스트", pg.evaluate("document.getElementById('toast').classList.contains('on')"))

            print("[6] 세로 390×844")
            pg.set_viewport_size({"width": 390, "height": 844})
            pg.evaluate("localStorage.removeItem('dot-soccer-opening-v1')")
            pg.evaluate("DS.game.v92Opening.show()")
            pg.wait_for_timeout(700)
            check("세로에서 가로 회전 안내가 위에", pg.evaluate(
                "getComputedStyle(document.querySelector('.rotate')).display") == "flex")
            check("세로에서 오프닝 깨짐 없음", pg.evaluate(
                "(()=>{const p=document.getElementById('op-text');return p.getBoundingClientRect().width>200})()"))
            shot(pg, "opening-portrait-390x844.png")

            print("[7] 콘솔 오류")
            check("window.__DS_ERRS 비어 있음", pg.evaluate("window.__DS_ERRS.length") == 0,
                  pg.evaluate("window.__DS_ERRS"))
            check("pageerror 없음", len(errs) == 0, errs[:3])
            b.close()
    finally:
        srv.terminate()

    print("\n결과: %d 통과 / %d 실패" % (ok, fail))
    if fail:
        print("실패:", json.dumps(notes, ensure_ascii=False, indent=1))
    return 0 if fail == 0 else 1


if __name__ == "__main__":
    sys.exit(main())
