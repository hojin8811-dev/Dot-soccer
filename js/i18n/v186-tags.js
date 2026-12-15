/*! 꼬마일레븐 FC v186 — 결과서 표기 2개(선방 · 패스 · 태클) · 벤치 정원 표기(초과) 사전(6개 언어).

   호진님 P0 지시(2026-12-15): "상대 슈팅 2회인데 선방 6회" · "벤치 8/7".
     · 결과서의 '패스 · 태클 · 선방' 한 칸을 '패스 · 태클' 과 '선방'(우리 : 상대) 두 칸으로 나눴다.
       사전에 없던 새 라벨('선방' · '패스 · 태클' · '(우리 : 상대)' · '초과')만 채운다.
     · IA 는 ' · ' 조각을 나눠 옮기므로 조각 낱말 키만 있으면 문장이 온전히 번역된다.

   사전에 없는 언어는 영어로 폴백(기존 IA 규칙). 게임 로직·밸런스·세이브에는 영향이 없다. */
(function (global) {
  var I = (global.DS || {}).I18N;
  if (!I) { return; }

  var T = {
    en: {
      dict: {
        '선방': 'Saves',
        '패스 · 태클': 'Passes · tackles',
        '(우리 : 상대)': '(us : them)',
        '초과': 'over'
      }
    },
    ja: {
      dict: {
        '선방': 'セーブ',
        '패스 · 태클': 'パス・タックル',
        '(우리 : 상대)': '(自 : 相手)',
        '초과': '超過'
      }
    },
    'zh-TW': {
      dict: {
        '선방': '撲救',
        '패스 · 태클': '傳球 · 搶斷',
        '(우리 : 상대)': '(我方 : 對方)',
        '초과': '超出'
      }
    },
    vi: {
      dict: {
        '선방': 'Cứu thua',
        '패스 · 태클': 'Chuyền · tắc bóng',
        '(우리 : 상대)': '(ta : đối thủ)',
        '초과': 'vượt'
      }
    },
    es: {
      dict: {
        '선방': 'Paradas',
        '패스 · 태클': 'Pases · entradas',
        '(우리 : 상대)': '(nosotros : rival)',
        '초과': 'de más'
      }
    },
    pt: {
      dict: {
        '선방': 'Defesas',
        '패스 · 태클': 'Passes · desarmes',
        '(우리 : 상대)': '(nós : adversário)',
        '초과': 'acima'
      }
    }
  };

  for (var lang in T) {
    if (!T.hasOwnProperty(lang)) { continue; }
    I.merge(lang, T[lang].dict);
  }
})(window);
