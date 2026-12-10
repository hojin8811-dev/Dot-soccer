#!/usr/bin/env python3
"""v142b — 유저용 문구 정리로 바뀐 문장의 7개 언어 사전 생성.

v142b 에서 한국어 문구를 다듬으면서 키가 바뀐 문장만 모았다(사전 키 = 한국어 원문).
  · 비서실 시트 요약       — '(v141 신규 2명은 +8%)' → '(신규 2명은 +8%)'
  · 상점 스페셜 비서 안내   — 같은 이유
  · 상점 ' · 신규 2명 ' 조각

  python3 scripts/v142b_i18n.py           # js/i18n/v142b-{en,ja,zhtw,vi,es,pt}.js 생성
  python3 scripts/v142b_i18n.py --check   # 생성된 사전이 표와 같은지 검사
"""
import json, os, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
LANGS = ['en', 'ja', 'zhtw', 'vi', 'es', 'pt']
CODE = {'en': 'en', 'ja': 'ja', 'zhtw': 'zh-TW', 'vi': 'vi', 'es': 'es', 'pt': 'pt'}
FILES = {l: 'v142b-%s.js' % l for l in LANGS}
NAME = {'en': '영어(en)', 'ja': '일본어(ja)', 'zhtw': '중국어 번체(zh-TW)', 'vi': '베트남어(vi)', 'es': '스페인어(es)', 'pt': '포르투갈어(pt)'}

# key: [en, ja, zh-TW, vi, es, pt]
T = {
    '스페셜 비서는 누구나 경기 수익 +5%(신규 2명은 +8%)가 늘 켜지고, 저마다 개성 효과가 붙습니다(신규 2명은 2줄). 포메이션과 상관없이 항상 적용됩니다. 보유한 스페셜 비서 수만큼 경기 수익·경기 EXP가 한 명당 +2%씩 더 누적됩니다(장착한 비서와 별개). 기본 비서(강준호)는 무료입니다.':
        ['Every special secretary keeps match income +5% on (the two new additions +8%), plus their own trait effect (the new two have two lines). Always on, regardless of formation. Each special secretary you own adds a further +2% match income and +2% match EXP (separate from the equipped one). The basic secretary (Kang Jun-ho) is free.',
         'スペシャル秘書は誰でも試合収益 +5%（新規2名は +8%）が常時オンになり、個性効果が付きます（新規2名は2行）。フォーメーションに関係なく常に適用。保有している人数分だけ試合収益・試合EXPが1名につき +2% ずつ加算されます（装着した秘書とは別）。基本秘書（カン・ジュノ）は無料です。',
         '所有特級秘書皆常時享有比賽收益 +5%（新增 2 位為 +8%），並各有個性效果（新增 2 位為 2 行）。不受陣型影響，永遠生效。每持有一位特級秘書，額外累積比賽收益 +2%、比賽 EXP +2%（與裝備中的秘書分開計算）。基本秘書（姜俊昊）免費。',
         'Mọi thư ký đặc biệt luôn bật doanh thu trận +5% (hai người mới là +8%) và có hiệu ứng riêng (hai người mới có 2 dòng). Luôn áp dụng bất kể sơ đồ. Mỗi thư ký đặc biệt sở hữu cộng thêm +2% doanh thu và +2% EXP trận (tách khỏi người đang dùng). Thư ký cơ bản (Kang Jun-ho) miễn phí.',
         'Toda secretaria especial mantiene ingresos de partido +5% (las dos nuevas +8%), más su efecto propio (las nuevas tienen dos líneas). Siempre activo, sin importar la formación. Cada secretaria especial que poseas suma +2% de ingresos y +2% de EXP de partido (aparte de la equipada). La secretaria básica (Kang Jun-ho) es gratis.',
         'Toda secretária especial mantém receita de jogo +5% (as duas novas +8%), mais o efeito próprio (as novas têm duas linhas). Sempre ativo, qualquer formação. Cada secretária especial que você possui soma +2% de receita e +2% de EXP de jogo (à parte da equipada). A secretária básica (Kang Jun-ho) é grátis.'],
    '비서실 잠금 슬롯과 그대로 연결됩니다. 사면 그 자리에서 해금되고, 보고·브리핑 대사와 일러스트가 바뀝니다. 누구나 경기 수익 +5%가 늘 켜지고 저마다 개성 효과가 붙습니다(포메이션 조건 없음 · 신규 2명은 +8%에 개성 2줄). 인당 ':
        ['Linked straight to the locked slots in the secretary room. Buying unlocks her on the spot and changes the reports, briefing lines and art. Everyone keeps match income +5% with a trait effect (no formation condition · the two new ones give +8% and two trait lines). Each ',
         '秘書室のロック枠とそのままつながります。買うとその場で解放され、報告・ブリーフィングの台詞とイラストが変わります。誰でも試合収益 +5%が常時オンで個性効果が付きます（フォーメーション条件なし · 新規2名は +8% と個性2行）。1名 ',
         '與秘書室的鎖定欄位一一對應。購買後當場解鎖，報告·簡報台詞與插畫隨之更換。任誰都有比賽收入 +5% 常駐，並各有一條個性效果（無陣型條件 · 新增 2 位為 +8% 與個性 2 行）。每位 ',
         'Liên kết trực tiếp với các ô khóa trong phòng thư ký. Mua là mở ngay tại chỗ, lời thoại báo cáo · họp báo và hình minh họa thay đổi. Ai cũng có +5% thu nhập trận thường trực và hiệu ứng riêng (không điều kiện sơ đồ · hai người mới +8% và 2 dòng). Mỗi người ',
         'Conectado directo a los huecos bloqueados de la sala de secretarias. Al comprar se desbloquea al momento y cambian los informes, las frases de briefing y el arte. Todas mantienen ingresos de partido +5% con un efecto propio (sin condición de formación · las dos nuevas dan +8% y dos líneas). Cada una ',
         'Ligado direto aos espaços bloqueados da sala das secretárias. Comprar libera na hora e muda os relatórios, as falas de briefing e a arte. Todas mantêm receita de jogo +5% com efeito próprio (sem condição de formação · as duas novas dão +8% e duas linhas). Cada uma '],
    ' · 신규 2명 ': [' · the two new ', ' · 新規2名 ', ' · 新增 2 位 ', ' · hai người mới ', ' · las dos nuevas ', ' · as duas novas '],
}

HEAD = '/*! 꼬마일레븐 FC v142b — {name} 사전. 유저용 문구 정리로 키가 바뀐 문장(비서실·상점 스페셜 비서 안내)만 담는다. */\n'


def body(idx):
    return ',\n'.join('    ' + json.dumps(k, ensure_ascii=False) + ': ' + json.dumps(T[k][idx], ensure_ascii=False) for k in sorted(T))


def main():
    check = '--check' in sys.argv
    for k, v in T.items():
        if len(v) != 6:
            raise SystemExit('번역 개수 오류: %s' % k[:40])
    for i, lang in enumerate(LANGS):
        src = HEAD.format(name=NAME[lang]) + (
            "(function (global) {\n  var I = (global.DS || {}).I18N;\n  if (!I) { return; }\n  I.merge('%s', {\n" % CODE[lang]
        ) + body(i) + "\n  });\n})(typeof window !== 'undefined' ? window : this);\n"
        p = os.path.join(ROOT, 'js/i18n', FILES[lang])
        if check:
            cur = open(p, encoding='utf-8').read() if os.path.exists(p) else ''
            print(lang, 'OK' if cur == src else 'DIFF')
            continue
        with open(p, 'w', encoding='utf-8') as f:
            f.write(src)
        print('wrote', FILES[lang], len(T), 'keys')


main()
