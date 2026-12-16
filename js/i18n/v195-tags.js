/*! 꼬마일레븐 FC v195 — 로비 스카우트 추천 전술 원클릭 문구 (ko·en·ja·zh-TW·vi·es·pt)
   ※ index.html 에서 v194-tags.js 뒤에 로드된다. 키는 화면에 찍히는 한국어 원문 그대로(치환자 {a}·{n}). */
(function (global) {
  var I = (global.DS || {}).I18N;
  if (!I) { return; }
  var L = ['en', 'ja', 'zh-TW', 'vi', 'es', 'pt'];

  var FIX = {
    /* ── 원클릭 버튼 ── */
    '전술 적용': {
      en: 'Apply', ja: '戦術適用', 'zh-TW': '套用戰術',
      vi: 'Áp dụng', es: 'Aplicar', pt: 'Aplicar'
    },
    '적용됨': {
      en: 'Applied', ja: '適用済み', 'zh-TW': '已套用',
      vi: 'Đã áp dụng', es: 'Aplicado', pt: 'Aplicado'
    },
    '추천 전술을 마이팀 전술에 바로 적용합니다': {
      en: 'Apply the recommended tactics to My Team right away',
      ja: 'おすすめ戦術をマイチーム戦術にすぐ適用します',
      'zh-TW': '立即把推薦戰術套用到我的球隊戰術',
      vi: 'Áp dụng ngay chiến thuật gợi ý vào chiến thuật đội tôi',
      es: 'Aplica la táctica recomendada a Mi equipo ahora mismo',
      pt: 'Aplica a tática recomendada ao Meu time agora'
    },
    '추천 전술 적용 · {a}': {
      en: 'Recommended tactics applied · {a}', ja: 'おすすめ戦術を適用 · {a}',
      'zh-TW': '已套用推薦戰術 · {a}', vi: 'Đã áp dụng chiến thuật gợi ý · {a}',
      es: 'Táctica recomendada aplicada · {a}', pt: 'Tática recomendada aplicada · {a}'
    },
    '이미 추천 전술이 적용되어 있습니다': {
      en: 'The recommended tactics are already applied',
      ja: 'すでにおすすめ戦術が適用されています',
      'zh-TW': '已套用推薦戰術', vi: 'Chiến thuật gợi ý đã được áp dụng',
      es: 'La táctica recomendada ya está aplicada', pt: 'A tática recomendada já está aplicada'
    },

    /* ── 성향·라인·압박·루트 라벨(스카우트 추천 값) ── */
    '수비적': { en: 'Defensive', ja: '守備的', 'zh-TW': '防守', vi: 'Phòng ngự', es: 'Defensiva', pt: 'Defensiva' },
    '균형': { en: 'Balanced', ja: 'バランス', 'zh-TW': '均衡', vi: 'Cân bằng', es: 'Equilibrada', pt: 'Equilibrada' },
    '공격적': { en: 'Attacking', ja: '攻撃的', 'zh-TW': '進攻', vi: 'Tấn công', es: 'Ofensiva', pt: 'Ofensiva' },
    '총공세': { en: 'All-out', ja: '総攻撃', 'zh-TW': '全員進攻', vi: 'Toàn lực', es: 'Todo al ataque', pt: 'Tudo ao ataque' },
    '라인 낮게': { en: 'low line', ja: 'ライン低め', 'zh-TW': '防線偏低', vi: 'hàng thủ thấp', es: 'línea baja', pt: 'linha baixa' },
    '라인 표준': { en: 'standard line', ja: 'ライン標準', 'zh-TW': '防線標準', vi: 'hàng thủ chuẩn', es: 'línea normal', pt: 'linha normal' },
    '라인 높게': { en: 'high line', ja: 'ライン高め', 'zh-TW': '防線偏高', vi: 'hàng thủ cao', es: 'línea alta', pt: 'linha alta' },
    '압박 낮게': { en: 'low press', ja: '低いプレス', 'zh-TW': '低位壓迫', vi: 'ép thấp', es: 'presión baja', pt: 'pressão baixa' },
    '압박 보통': { en: 'medium press', ja: '中ぐらいのプレス', 'zh-TW': '中位壓迫', vi: 'ép vừa', es: 'presión media', pt: 'pressão média' },
    '전방 압박': { en: 'high press', ja: 'ハイプレス', 'zh-TW': '高位壓迫', vi: 'ép sân cao', es: 'presión alta', pt: 'pressão alta' },
    '중앙 집중': { en: 'through the middle', ja: '中央集中', 'zh-TW': '集中中路', vi: 'tập trung giữa', es: 'por el centro', pt: 'pelo meio' },
    '양쪽 루트': { en: 'both flanks', ja: '両サイド', 'zh-TW': '兩邊路', vi: 'hai cánh', es: 'ambas bandas', pt: 'as duas alas' },
    '측면': { en: 'flanks', ja: 'サイド', 'zh-TW': '邊路', vi: 'cánh', es: 'bandas', pt: 'alas' },

    /* ── 경기력 3차: 크로스·박스 침투 해설 ── */
    '→ 얼리 크로스!': { en: '→ Early cross!', ja: '→ アーリークロス!', 'zh-TW': '→ 提前傳中！', vi: '→ Tạt sớm!', es: '→ ¡Centro temprano!', pt: '→ Cruzamento antecipado!' },
    '← 얼리 크로스!': { en: '← Early cross!', ja: '← アーリークロス!', 'zh-TW': '← 提前傳中！', vi: '← Tạt sớm!', es: '← ¡Centro temprano!', pt: '← Cruzamento antecipado!' }
  };

  for (var l = 0; l < L.length; l++) {
    var lang = L[l], d = I.DICT[lang] || (I.DICT[lang] = {});
    for (var k in FIX) {
      if (FIX.hasOwnProperty(k)) { d[k] = FIX[k][lang] || FIX[k].en; }
    }
  }
  if (I.resetIndex) { I.resetIndex(); }
})(window);
