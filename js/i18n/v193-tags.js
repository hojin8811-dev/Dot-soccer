/*! 꼬마일레븐 FC v193 — 수치 정합성 패스(인원 합계 · 컨디션 로테이션 · 조직력/MP 단일 출처) 문구 (6개 언어)
   ※ index.html 에서 v192-tags.js 뒤에 로드된다. 키는 화면에 찍히는 한국어 원문 그대로(치환자는 {n}·{a}·{b}·{k}). */
(function (global) {
  var I = (global.DS || {}).I18N;
  if (!I) { return; }
  var L = ['en', 'ja', 'zh-TW', 'vi', 'es', 'pt'];

  var FIX = {
    /* ── 인원 합계(1군 장부) ── */
    '1군 {n}명': {
      en: 'Squad {n}', ja: '1軍 {n}人', 'zh-TW': '一軍 {n}人',
      vi: 'Đội 1: {n} người', es: 'Plantilla {n}', pt: 'Elenco {n}'
    },
    '일반 {a} + 특별 {b}': {
      en: 'regular {a} + special {b}', ja: '通常 {a} + 特別 {b}', 'zh-TW': '一般 {a} + 特別 {b}',
      vi: 'thường {a} + đặc biệt {b}', es: 'normal {a} + especial {b}', pt: 'normal {a} + especial {b}'
    },
    '특별 {k}': {
      en: 'special {k}', ja: '特別 {k}', 'zh-TW': '特別 {k}',
      vi: 'đặc biệt {k}', es: 'especial {k}', pt: 'especial {k}'
    },
    '초과 {k}': {
      en: 'over {k}', ja: '超過 {k}', 'zh-TW': '超出 {k}',
      vi: 'vượt {k}', es: 'exceso {k}', pt: 'excesso {k}'
    },
    '합계 {n}명': {
      en: 'total {n}', ja: '合計 {n}人', 'zh-TW': '合計 {n}人',
      vi: 'tổng {n} người', es: 'total {n}', pt: 'total {n}'
    },

    /* ── 컨디션 낮은 선발 경고 · 원클릭 최적 로테이션 ── */
    '컨디션 낮은 선발 {n}명': {
      en: '{n} tired starters', ja: 'コンディション不足の先発 {n}人', 'zh-TW': '體力偏低的先發 {n}人',
      vi: '{n} cầu thủ đá chính mệt', es: '{n} titulares cansados', pt: '{n} titulares cansados'
    },
    '컨디션 {n} 이하 선발이 있습니다 — 원클릭 최적 로테이션': {
      en: 'Starters at condition {n} or below — one-tap optimal rotation', ja: 'コンディション {n} 以下の先発がいます — ワンタップ最適ローテーション',
      'zh-TW': '有體力 {n} 以下的先發 — 一鍵最佳輪換', vi: 'Có cầu thủ đá chính dưới {n} — luân chuyển tối ưu',
      es: 'Hay titulares con condición {n} o menos — rotación óptima', pt: 'Há titulares com condição {n} ou menos — rotação ideal'
    },
    '선발 컨디션 점검': {
      en: 'Starter condition check', ja: '先発コンディション確認', 'zh-TW': '先發體力檢查',
      vi: 'Kiểm tra thể lực đội hình', es: 'Revisión de condición', pt: 'Checagem de condição'
    },
    '컨디션 {n} 이하 — 뛰면 다음 경기까지 무너집니다': {
      en: 'Condition {n} or below — playing now hurts the next game too', ja: 'コンディション {n} 以下 — 走らせると次戦まで響きます',
      'zh-TW': '體力 {n} 以下 — 上場會影響下一場', vi: 'Dưới {n} — ra sân sẽ ảnh hưởng trận sau',
      es: 'Condición {n} o menos — jugar afecta el próximo partido', pt: 'Condição {n} ou menos — jogar afeta o próximo jogo'
    },
    '같은 자리 벤치 후보 없음': {
      en: 'No bench option for this slot', ja: '同ポジションの控え候補なし', 'zh-TW': '同位置無替補人選',
      vi: 'Không có phương án dự bị cùng vị trí', es: 'Sin recambio para esa posición', pt: 'Sem opção no banco para a posição'
    },
    '선발 전원 컨디션 양호': {
      en: 'All starters are in good condition', ja: '先発全員コンディション良好', 'zh-TW': '先發全員體力良好',
      vi: 'Cả đội hình chính đều sung sức', es: 'Todos los titulares están bien', pt: 'Todos os titulares estão bem'
    },
    '컨디션 {n} 이하 선발이 없습니다.': {
      en: 'No starter is at condition {n} or below.', ja: 'コンディション {n} 以下の先発はいません。', 'zh-TW': '沒有體力 {n} 以下的先發。',
      vi: 'Không có cầu thủ đá chính dưới {n}.', es: 'No hay titulares con condición {n} o menos.', pt: 'Não há titulares com condição {n} ou menos.'
    },
    '원클릭 최적 로테이션은 같은 자리·적성·컨디션이 더 좋은 벤치와 1:1로 바꿉니다(포지션 붕괴 없음).': {
      en: 'One-tap rotation swaps each tired starter 1:1 with a better-condition bench player for the same slot (no position break-up).',
      ja: 'ワンタップ最適ローテーションは同ポジション・適性・コンディションが良い控えと1:1で入れ替えます（ポジション崩壊なし）。',
      'zh-TW': '一鍵最佳輪換會與同位置、適性、體力更好的替補一對一交換（不會破壞陣型）。',
      vi: 'Luân chuyển tối ưu đổi 1:1 với dự bị cùng vị trí, phù hợp và sung sức hơn (không phá đội hình).',
      es: 'La rotación óptima cambia 1:1 con un suplente de mejor condición para esa posición (sin romper el once).',
      pt: 'A rotação ideal troca 1:1 com um reserva de melhor condição para a posição (sem quebrar o time).'
    },
    '원클릭 최적 로테이션': {
      en: 'One-tap best rotation', ja: 'ワンタップ最適ローテーション', 'zh-TW': '一鍵最佳輪換',
      vi: 'Luân chuyển tối ưu', es: 'Rotación óptima', pt: 'Rotação ideal'
    },
    '그대로 킥오프': {
      en: 'Kick off as is', ja: 'このままキックオフ', 'zh-TW': '照這樣開球',
      vi: 'Đá như hiện tại', es: 'Iniciar así', pt: 'Começar assim'
    },
    '로테이션할 적합한 벤치 후보가 없습니다 — 직접 교체를 써 보세요.': {
      en: 'No suitable bench option to rotate with — try a manual substitution.',
      ja: 'ローテーションできる適切な控えがいません — 手動交代を使ってください。',
      'zh-TW': '沒有適合的替補可輪換 — 請使用手動換人。',
      vi: 'Không có dự bị phù hợp để luân chuyển — hãy thay người thủ công.',
      es: 'No hay suplente adecuado para rotar — usa un cambio manual.',
      pt: 'Não há reserva adequado para rotacionar — use uma substituição manual.'
    },
    '원클릭 최적 로테이션 — {n}명 교체 · 선발 평균 {a} → {b}': {
      en: 'Best rotation — {n} swapped · starter average {a} → {b}',
      ja: '最適ローテーション — {n}人交代 · 先発平均 {a} → {b}',
      'zh-TW': '最佳輪換 — 換 {n} 人 · 先發平均 {a} → {b}',
      vi: 'Luân chuyển tối ưu — đổi {n} người · TB đội hình {a} → {b}',
      es: 'Rotación óptima — {n} cambios · media titular {a} → {b}',
      pt: 'Rotação ideal — {n} trocas · média titular {a} → {b}'
    },

    '선발 {n}': {
      en: 'Starting {n}', ja: '先発 {n}', 'zh-TW': '先發 {n}',
      vi: 'Đá chính {n}', es: 'Titulares {n}', pt: 'Titulares {n}'
    },
    '벤치 {a}/{b}': {
      en: 'Bench {a}/{b}', ja: '控え {a}/{b}', 'zh-TW': '替補 {a}/{b}',
      vi: 'Dự bị {a}/{b}', es: 'Banquillo {a}/{b}', pt: 'Banco {a}/{b}'
    },
    '필드 {a}명 + 교체 가능 {b}명 = {c}명': {
      en: 'on pitch {a} + available {b} = {c}', ja: '出場 {a}人 + 交代可 {b}人 = {c}人',
      'zh-TW': '場上 {a} 人 + 可換 {b} 人 = {c} 人', vi: 'trên sân {a} + có thể thay {b} = {c}',
      es: 'en campo {a} + disponibles {b} = {c}', pt: 'em campo {a} + disponíveis {b} = {c}'
    },
    '남은 교체 {a}/{b}회 · 최대 5회': {
      en: 'Subs left {a}/{b} · max 5', ja: '交代残り {a}/{b}回 · 最大5回', 'zh-TW': '剩餘換人 {a}/{b} 次 · 最多5次',
      vi: 'Còn {a}/{b} lần thay · tối đa 5', es: 'Cambios {a}/{b} · máx. 5', pt: 'Substituições {a}/{b} · máx. 5'
    },
    '하프타임': {
      en: 'Half-time', ja: 'ハーフタイム', 'zh-TW': '半場', vi: 'Giữa hiệp', es: 'Descanso', pt: 'Intervalo'
    },
    /* ── 하프타임 추천서(마친 교체 접기) ── */
    '교체 완료 {n}명': {
      en: '{n} substitution(s) done', ja: '交代完了 {n}人', 'zh-TW': '已完成換人 {n}人',
      vi: 'Đã thay {n} người', es: '{n} cambios hechos', pt: '{n} substituições feitas'
    },

    /* ── MP · 시즌 상한 ── */
    '감독 포인트 · 이번 시즌 적립 {a}/{b}': {
      en: 'Manager points · this season {a}/{b}', ja: '監督ポイント · 今季 {a}/{b}', 'zh-TW': '教練點數 · 本季 {a}/{b}',
      vi: 'Điểm HLV · mùa này {a}/{b}', es: 'Puntos de entrenador · esta temporada {a}/{b}', pt: 'Pontos de técnico · nesta temporada {a}/{b}'
    },
    '시즌 상한': {
      en: 'season cap', ja: 'シーズン上限', 'zh-TW': '賽季上限',
      vi: 'giới hạn mùa', es: 'tope de temporada', pt: 'limite da temporada'
    },
    '시즌 상한 {n}': {
      en: 'season cap {n}', ja: 'シーズン上限 {n}', 'zh-TW': '賽季上限 {n}',
      vi: 'giới hạn mùa {n}', es: 'tope de temporada {n}', pt: 'limite da temporada {n}'
    },
    '감독 스킬트리': {
      en: 'Manager skill tree', ja: '監督スキルツリー', 'zh-TW': '教練技能樹',
      vi: 'Cây kỹ năng HLV', es: 'Árbol de habilidades', pt: 'Árvore de habilidades'
    }
  };

  for (var l = 0; l < L.length; l++) {
    var lang = L[l], d = I.DICT[lang] || (I.DICT[lang] = {});
    for (var k in FIX) {
      if (FIX.hasOwnProperty(k)) { d[k] = FIX[k][lang] || FIX[k].en; }
    }
  }
  if (I.resetIndex) { I.resetIndex(); }
})(window);
