#!/usr/bin/env python3
"""v184 사전 감사 — 말풍선(캔버스) · 상황 배너 문구가 6개 언어에서 번역되는지 실측.
  python3 scripts/v184_i18n_audit.py            # 말풍선 목록 자동 추출 + 6개 언어 t()
  python3 scripts/v184_i18n_audit.py --write    # 결과를 /workspace/downloads/v184/i18n-audit.json 로
"""
import os, re, sys, json, functools, http.server, socketserver, threading
os.environ.setdefault('LD_LIBRARY_PATH', '/workspace/.libs/root/usr/lib/x86_64-linux-gnu:/workspace/.libs/root/lib/x86_64-linux-gnu')
from playwright.sync_api import sync_playwright

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PORT = int(os.environ.get('DS_PORT', '9784'))
Q = os.environ.get('Q', '?v=184&b=215')
OUT = '/workspace/downloads/v184'
LANGS = ['en', 'ja', 'zh-TW', 'vi', 'es', 'pt']
os.makedirs(OUT, exist_ok=True)


class H(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a):
        pass


socketserver.TCPServer.allow_reuse_address = True
srv = socketserver.TCPServer(('127.0.0.1', PORT), functools.partial(H, directory=REPO))
threading.Thread(target=srv.serve_forever, daemon=True).start()
BASE = 'http://127.0.0.1:%d/' % PORT


def bubble_strings():
    src = open(os.path.join(REPO, 'js/match.js'), encoding='utf-8').read()
    out = set()
    for m in re.finditer(r"bubble(?:Unique)?\s*\(", src):
        seg = src[m.end():m.end() + 260]
        for lit in re.finditer(r"'(?:[^'\\]|\\.)*'|\"(?:[^\"\\]|\\.)*\"", seg):
            s = lit.group(0)[1:-1]
            s = re.sub(r'\\u([0-9a-fA-F]{4})', lambda mm: chr(int(mm.group(1), 16)), s)
            if re.search(r'[가-힣]', s):
                out.add(s)
        if m.end() > 0 and seg.lstrip().startswith(("p,", "p ,")):
            pass
    # 첫 인자(선수) 뒤 첫 문자열만 쓰는 게 정확하지만, 후보를 넓게 잡고 나중에 사람이 확인한다
    return sorted(out)


BANNER_PROBES = [
    # ── 상황 배너 조립(팀·선수 이름이 붙는 형태) — 로마자 음차가 나오던 자리
    '리틀 코너킥', '차도훈 득점', '차도훈 실점', '리틀 프리킥', '리틀 간접 프리킥', '리틀 스로인',
    '리틀 골킥', '리틀 페널티킥', '차도훈 오프사이드', '차도훈 선방', '차도훈 쳐내기',
    '차도훈 퇴장 · 우리 10명', '차도훈 퇴장 · 상대 10명', '리틀 프리킥 · 핸드볼',
    '리틀 프리킥 · 직접 슛', '리틀 프리킥 · 박스로', '리틀 프리킥 · 짧은 재개',
    '전반 킥오프 · 리틀', '리틀 페널티킥 — 직접 차기', '리틀 키커 — 우리 키퍼 방어',
    '차도훈 아웃 ↔ 김도형 인', '리틀 윙어·ST 동시 침투 · 3명이 라인 뒤로',
    '🎯 전반 코너 1개 완료', '오프사이드 트랩 성공',
    '리틀 · 마지막 승부수', '리틀 · 직접 슛', '리틀 · 박스로', '리틀 · 짧은 재개', '리틀 · 핸드볼',
    # ── 상황 배너 라벨·부제(SIT)
    '킥오프', '후방 빌드업', '중원 전개', '측면 돌파 중', '슈팅 찬스!', '역습 찬스!', '역습 위기!',
    '코너킥', '박스로 크로스', '프리킥', '세트피스 기회', '오프사이드', '상대 간접 프리킥', '스로인',
    '터치라인에서 던집니다', '골킥', '골키퍼가 차서 재개', '페널티킥', '키커 vs 골키퍼', '반칙',
    '휘슬 — 프리킥', '퇴장', '수적 열세', '전방 압박', '볼 탈취 시도', 'GK 선방', '슛을 막아냅니다',
    '전술 변경', '상대 감독의 지시', 'GOAL!', '골망을 흔듭니다', '실점', '우리 골망이 흔들립니다',
    '경기 시작', '빠르게 전진', '수비 라인 즉시 복귀', '패스로 간격 벌리기', '오버래핑 · 크로스 준비',
    '박스 안 1:1',
    # ── 배너 라벨·부제(상황 배너 안에서 조립되는 낱말)
    '미션', '숙적전', '선수 교체', '빠른 역습', '상대 감독 전술 변경', '오프사이드!', '골키퍼 공격 가담!',
    '반칙!', '퇴장!', '프리킥 크로스', '마지막 승부수', '직접 슛', '박스로', '짧은 재개', '간접 프리킥',
    '설전 승리 모멘텀 +10', '모멘텀 +25', '완료', '전반 킥오프', '후반 킥오프', '후반 시작',
    '우리 10명', '상대 10명', '우리 키퍼 방어', '직접 차기', '윙어·ST 동시 침투', '명이 라인 뒤로',
    '아웃', '인',
]


def main():
    with sync_playwright() as pw:
        br = pw.chromium.launch(args=['--disable-dev-shm-usage'])
        ctx = br.new_context(viewport={'width': 844, 'height': 390})
        pg = ctx.new_page()
        rows = {}
        strs = bubble_strings()
        for lang in LANGS:
            pg.goto(BASE + 'index.html' + Q + '&lang=' + lang, wait_until='load')
            pg.wait_for_timeout(1200)
            res = pg.evaluate("""(list)=>list.map(function(s){
                var o=DS.I18N.t(s), r=DS.I18N.romanizeText(s);
                return {s:s, o:o, hangul:/[가-힣]/.test(o), roman:(o===r && s!==o)}; })""",
                              strs + BANNER_PROBES)
            rows[lang] = res
        br.close()
    miss = {}
    for lang in LANGS:
        bad = [r for r in rows[lang] if r['hangul'] or r['roman']]
        miss[lang] = bad
        print('%-6s 미번역 %d / %d' % (lang, len(bad), len(rows[lang])))
        for r in bad[:6]:
            print('    %s → %s' % (r['s'], r['o']))
    if '--write' in sys.argv:
        json.dump(rows, open(os.path.join(OUT, 'i18n-audit.json'), 'w'), ensure_ascii=False, indent=1)
        print('written', os.path.join(OUT, 'i18n-audit.json'))


if __name__ == '__main__':
    main()
