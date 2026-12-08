# -*- coding: utf-8 -*-
"""v112 — 비서 경기 중 제보(상대 측면 지침) 패턴을 patx-<lang>.js 끝에 덧붙인다."""
import io

RX = '^감독님, 상대 (왼쪽|오른쪽) (풀백|측면)이 이제 걸어다닙니다! (왼쪽|오른쪽) 측면 돌파로 바꿀까요\\\\?$'

T = {
 'en': 'Coach, their {0} {1} is walking now! Switch to a {2}-side breakthrough?',
 'ja': '監督、相手の{0}{1}がもう歩いています!{2}サイド突破に切り替えますか?',
 'zh-TW': '教練，對手的{0}{1}已經在走路了！要不要改成{2}邊路突破？',
 'vi': 'Huấn luyện viên, {1} {0} của đối thủ đã đi bộ rồi! Chuyển sang đánh cánh {2} chứ?',
 'es': '¡Entrenador, el {1} por la {0} ya va andando! ¿Cambiamos a atacar por la {2}?',
 'pt': 'Técnico, o {1} do lado {0} deles já está andando! Vamos mudar para explorar o lado {2}?',
}

FILE = {'en': 'en', 'ja': 'ja', 'zh-TW': 'zhtw', 'vi': 'vi', 'es': 'es', 'pt': 'pt'}
for lang, rep in T.items():
    p = 'js/i18n/patx-%s.js' % FILE[lang]
    s = io.open(p, encoding='utf-8').read()
    if 'v112' in s:
        continue
    block = ('\n/* v112 — 비서 경기 중 제보(상대 측면이 지쳤다) */\n'
             '(function(global){var I=(global.DS||{}).I18N;if(!I)return;I.PATT["%s"]=(I.PATT["%s"]||[]).concat(['
             '["%s", "%s"]]);})(window);\n') % (lang, lang, RX, rep)
    io.open(p, 'a', encoding='utf-8').write(block)
    print('patched', p)
