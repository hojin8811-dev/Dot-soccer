#!/usr/bin/env python3
"""v179 사전 탐침 — 후보 문장을 en 으로 옮겨 보고, 로마자로 떨어지는 것만 골라낸다."""
import os, sys, json, functools, http.server, socketserver, threading
os.environ.setdefault('LD_LIBRARY_PATH', '/workspace/.libs/root/usr/lib/x86_64-linux-gnu:/workspace/.libs/root/lib/x86_64-linux-gnu')
from playwright.sync_api import sync_playwright

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PORT = int(os.environ.get('DS_PORT', '9673'))
BASE = 'http://127.0.0.1:%d/' % PORT


class H(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a):
        pass


socketserver.TCPServer.allow_reuse_address = True
srv = socketserver.TCPServer(('127.0.0.1', PORT), functools.partial(H, directory=REPO))
threading.Thread(target=srv.serve_forever, daemon=True).start()

CASES = [
    # 결산 시트 전반
    '시즌 1 결산', '2부 최종 9위', '2부 우승 대구 열매', '승격', '강등', '잔류',
    '승격 플레이오프', '3~6위', '4강 → 결승', 'PO 4강', 'PO 결승', '승격 PO 우승', '1부 승격 3팀', '2부 강등 3팀',
    '시즌 시상식', 'MVP · 득점왕 · 도움왕 · 베스트 11 · 트로피', '수상자 · 트로피', '0관왕',
    '1단계 시상식 화면에서 다시 볼 수 있습니다', 'FA컵', '1·2부 32강 · 단판', '우리 구단', '32강 진출', '우승 🏆',
    'U-18 아카데미 리그', '2군 · 시즌 순위 보상', 'U-18 리그 기록이 없습니다.', '우리 U-18', '경기 없음', '보상 없음',
    '유망주를 2군 출전으로 올리면 시즌 순위 보상을 받습니다.', '최종 순위', '순위 보상', '없음 (4위 이하)',
    '지급 완료', '새 시즌 시작 시 지급', '득점왕 보너스', 'U-18 득점왕', '다른 구단', '명성 +12', '류지후 25골',
    '보드진 목표', '달성 시 새 시즌에 지급', '달성', '미달', '시즌 보상', '새 시즌 시작 때 지급',
    '리그 상금', '2부 준우승', '2위 · 소액 상금', 'FA컵 준우승', '결승 패배 · 이미 입금',
    '중계권', '경기당', '리그', '2부 → 2부', '20팀 · 38라운드',
    '재정 결산', '결산 화면', '같은 시점 기준', '시즌 종료 잔액', '마지막 라운드 주급 차감 뒤',
    '마지막 라운드 순수익', '경기 수입 − 주급', '현재 잔액', '이벤트·후원 반영', '승격 보너스', '1부 승격 · 새 시즌 시작에 지급',
    '시상식 보너스', '수상 · 새 시즌 시작에 지급', '2위 · 소액 · 새 시즌에 지급', '새 시즌 지급 예정',
    '리그 상금 · 보드진 · U-18',
    '시즌 시상식 다시 보기', '새 시즌 시작', '결과 공유하기', '구단 결산 보기',
    # 시상식 1단계
    '평점 6.8', '내 선수 최고 순위 — 득점 —위', '베스트11 경쟁 0명. 시즌 시상식에서 수상하면 보너스를 받습니다.',
    'MVP', '득점왕', '도움왕', '베스트 11', '트로피',
    # 유소년
    '만 21세 졸업 — 시즌 시작에 2군 잔류/졸업 매각 중 하나를 직접 고릅니다. 매각하면 OVR·잠재에 비례한 이적료를 받습니다.',
    '아래 액션 줄의 [중도 방출]은 졸업과 별개 동작입니다 — 이적료 없이 명단에서 빠집니다.',
    '졸업 결정 기록', '아직 졸업 기록이 없습니다.',
    # 로테이션/컨디션
    '🔄 벤치 로테이션 {n}명 교체 · 선발 평균 {c}', '벤치 로테이션', '교체 후보 없음',
]


def main():
    with sync_playwright() as pw:
        b = pw.chromium.launch()
        ctx = b.new_context(viewport={'width': 844, 'height': 390})
        pg = ctx.new_page()
        pg.goto(BASE + 'index.html', wait_until='load')
        pg.wait_for_timeout(1500)
        pg.evaluate("()=>DS.I18N.setLang('en')")
        out = pg.evaluate("(cs)=>cs.map(s=>[s, DS.I18N.translate(s)])", CASES)
        miss = []
        for s, t in out:
            # 로마자 = 한글이 라틴 음차로 바뀐 흔적. 대충 'Gyeol|Sijeun|Wi |Boo|Sunwi|Boneoseu|Myeong|Dalseong' 등
            bad = t == s or any(k in t for k in ('Gyeol', 'Sijeun', 'Wi ', 'Boo', 'Sunwi', 'Boneoseu', 'Myeong', 'Dalseong',
                                                'Seunggyeok', 'Teuropi', 'Gwanwang', 'Jaejeong', 'Hwamyeon', 'Janaek',
                                                'Sunsuik', 'Joo Geup', 'Raundeu', 'Kang Deung', 'Jin Chul', 'Danpan', 'residual'))
            print(('MISS ' if bad else 'ok   ') + s + '  →  ' + t)
            if bad:
                miss.append(s)
        print('\n== MISS %d / %d ==' % (len(miss), len(CASES)))
        print(json.dumps(miss, ensure_ascii=False))
        b.close()


main()
