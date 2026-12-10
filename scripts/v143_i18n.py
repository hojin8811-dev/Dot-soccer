# -*- coding: utf-8 -*-
"""v143 i18n 사전 생성 — 전술판 세트피스 배지/유소년 전환 확률/GK 교체 경고 7문장."""
import io, os, json

KEYS = [
    "목표 포지션 달성",
    "전환 확률 0%",
    "적성 7 이상 필요 · 1회 +2~3",
    "전환 확률 60%",
    "코칭 효과: EXP 100% · 주 능력치 70% · 세트피스 상한 35%",
    "⚠ 골키퍼를 GK가 아닌 자리에 넣었습니다 — 골문이 비어 실점 위험이 큽니다.",
    "⚠ GK 자리에 필드 선수를 넣었습니다 — 골키퍼 없이 뛰는 것과 같은 자리입니다.",
]
T = {
    "en": ["Target position reached", "Conversion chance 0%", "Needs aptitude 7+ · +2~3 per session",
           "Conversion chance 60%", "Coaching: EXP 100% · main stat 70% · set-piece cap 35%",
           "⚠ You put a goalkeeper in a non-GK slot — the goal is left open and you will concede more.",
           "⚠ You put a field player in the GK slot — that is the same as playing without a keeper."],
    "ja": ["目標ポジション達成", "転向確率 0%", "適性7以上が必要・1回+2〜3",
           "転向確率 60%", "コーチング効果：EXP 100%・主能力70%・セットプレー上限35%",
           "⚠ GK以外の位置にゴールキーパーを入れました — ゴールが空になり失点の危険が大きいです。",
           "⚠ GKの位置にフィールドプレーヤーを入れました — キーパーなしで戦うのと同じです。"],
    "zhtw": ["目標位置達成", "轉換機率 0%", "需要適性 7 以上 · 每次 +2~3",
             "轉換機率 60%", "教練效果：EXP 100% · 主能力 70% · 定位球上限 35%",
             "⚠ 你把守門員放到了非 GK 的位置 — 球門空了，失分風險很大。",
             "⚠ 你把場上球員放到了 GK 位置 — 等於沒有守門員。"],
    "vi": ["Đã đạt vị trí mục tiêu", "Tỷ lệ chuyển vị trí 0%", "Cần độ phù hợp 7 trở lên · mỗi lần +2~3",
           "Tỷ lệ chuyển vị trí 60%", "Hiệu quả huấn luyện: EXP 100% · chỉ số chính 70% · giới hạn bóng chết 35%",
           "⚠ Bạn đã đưa thủ môn vào vị trí không phải GK — khung thành trống, nguy cơ thủng lưới rất cao.",
           "⚠ Bạn đã đưa cầu thủ sân vào vị trí GK — giống như thi đấu không có thủ môn."],
    "es": ["Posición objetivo lograda", "Probabilidad de cambio 0%", "Requiere aptitud 7 o más · +2~3 por sesión",
           "Probabilidad de cambio 60%", "Entrenamiento: EXP 100% · atributo principal 70% · tope de balón parado 35%",
           "⚠ Pusiste un portero en una posición que no es GK — la portería queda vacía y encajarás más goles.",
           "⚠ Pusiste un jugador de campo en la posición de GK — es como jugar sin portero."],
    "pt": ["Posição objetivo alcançada", "Chance de conversão 0%", "Precisa de aptidão 7 ou mais · +2~3 por sessão",
           "Chance de conversão 60%", "Treino: EXP 100% · atributo principal 70% · limite de bola parada 35%",
           "⚠ Você colocou um goleiro em uma posição que não é GK — o gol fica vazio e o risco de sofrer gols é grande.",
           "⚠ Você colocou um jogador de linha na posição de GK — é o mesmo que jogar sem goleiro."],
}
NAME = {"en": "영어(en)", "ja": "일본어(ja)", "zhtw": "번체 중국어(zh-TW)",
        "vi": "베트남어(vi)", "es": "스페인어(es)", "pt": "포르투갈어(pt)"}
ROOT = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'js', 'i18n')

for lang, vals in T.items():
    body = ['/*! 꼬마일레븐 FC v143 — %s 사전. 전술판 세트피스 배지 · 유소년 전환 확률 · GK 교체 경고 7문장. */' % NAME[lang],
            '(function (global) {', '  var I = (global.DS || {}).I18N;', '  if (!I) { return; }',
            "  I.merge('%s', {" % ('zh-TW' if lang == 'zhtw' else lang)]
    lkey = 'zh-TW' if lang == 'zhtw' else lang
    body.append(',\n'.join('    %s: %s' % (json.dumps(k, ensure_ascii=False), json.dumps(v, ensure_ascii=False))
                           for k, v in zip(KEYS, vals)))
    body += ['  });', "})(typeof window !== 'undefined' ? window : this);", '']
    p = os.path.join(ROOT, 'v143-%s.js' % lang)
    io.open(p, 'w', encoding='utf-8').write('\n'.join(body))
    print('wrote', p)
