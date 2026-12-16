/*! 꼬마일레븐 FC v197 — 화면 문구 다국어 보강 (en·ja·zh-TW·vi·es·pt)
   ※ index.html 에서 v196-tags.js 뒤에 로드된다. 키는 화면에 찍히는 한국어 원문 그대로(치환자 {n}).
   ※ 대상: ① 마이팀 감독 카드의 '감독실 · 상세 ›' (en particular 오역 → Details)
           ② 감독 카드 한 줄(추가 스탯 버프 없음 · 전술 카드 N회) ③ 감독 이름/등급 표기
           ④ 마이팀 상단 감독 한 줄(로마자 누출 방지) */
(function (global) {
  var I = (global.DS || {}).I18N;
  if (!I) { return; }
  var L = ['en', 'ja', 'zh-TW', 'vi', 'es', 'pt'];

  var FIX = {
    /* ── ① '상세' — en 이 'particular'(형용사)로 오역돼 'Manager room · particular ›' 가 됐다 ── */
    '상세': { en: 'Details', ja: '詳細', 'zh-TW': '詳細', vi: 'Chi tiết', es: 'Detalles', pt: 'Detalhes' },
    '감독실 · 상세 ›': {
      en: 'Manager room · Details ›', ja: '監督室 · 詳細 ›', 'zh-TW': '監督室 · 詳細 ›',
      vi: 'Phòng HLV · Chi tiết ›', es: 'Sala de entrenadores · Detalles ›', pt: 'Sala dos treinadores · Detalhes ›'
    },
    '감독실 ›': { en: 'Manager room ›', ja: '監督室 ›', 'zh-TW': '監督室 ›', vi: 'Phòng HLV ›', es: 'Sala de entrenadores ›', pt: 'Sala dos treinadores ›' },

    /* ── ② 감독 카드 한 줄 ── */
    '추가 스탯 버프 없음': {
      en: 'No stat buffs', ja: '追加ステータスなし', 'zh-TW': '無額外加成',
      vi: 'Không buff chỉ số', es: 'Sin mejoras', pt: 'Sem bônus'
    },
    '추가 스탯 버프 없음 · 전술 카드 {n}회': {
      en: 'No stat buffs · Cards ×{n}', ja: '追加ステータスなし · 戦術カード {n}回',
      'zh-TW': '無額外加成 · 戰術卡 {n}次', vi: 'Không buff chỉ số · Thẻ chiến thuật ×{n}',
      es: 'Sin mejoras · Cartas ×{n}', pt: 'Sem bônus · Cartas ×{n}'
    },
    '전술 카드 {n}회': {
      en: 'Tactic card ×{n}', ja: '戦術カード {n}回', 'zh-TW': '戰術卡 {n}次',
      vi: 'Thẻ chiến thuật ×{n}', es: 'Carta táctica ×{n}', pt: 'Carta tática ×{n}'
    },
    '라인 판정 +{n}': { en: 'line +{n}', ja: 'ライン判定 +{n}', 'zh-TW': '線判定 +{n}', vi: 'chỉ số tuyến +{n}', es: 'línea +{n}', pt: 'linha +{n}' },

    /* ── ③ 감독 이름·등급 ── */
    '{n} 감독': { en: 'Manager {n}', ja: '{n}監督', 'zh-TW': '{n}監督', vi: 'HLV {n}', es: 'Entrenador {n}', pt: 'Treinador {n}' },
    '시너지 ON': { en: 'Synergy ON', ja: 'シナジー ON', 'zh-TW': '協同 ON', vi: 'Cộng hưởng ON', es: 'Sinergia ON', pt: 'Sinergia ON' },
    '감독': { en: 'Manager', ja: '監督', 'zh-TW': '監督', vi: 'HLV', es: 'Entrenador', pt: 'Treinador' },

    /* ── ④ 전술 맞춤토스트(마이팀 화면 위에 뜨는 문장) — 로마자 대신 번역 ── */
    '{n} 감독의 {f} 으로 맞췄습니다 · 선발 유지': {
      en: "Set to {n}'s {f} · same starting XI", ja: '{n}監督の{f}に合わせました · 先発は維持',
      'zh-TW': '已改為 {n} 監督的 {f} · 先發維持', vi: 'Đã đổi sang {f} của HLV {n} · giữ nguyên đội hình',
      es: 'Ajustado al {f} de {n} · once inicial igual', pt: 'Ajustado para o {f} de {n} · time titular mantido'
    }
  };

  for (var k in FIX) {
    if (!FIX.hasOwnProperty(k)) { continue; }
    for (var i = 0; i < L.length; i++) {
      var lang = L[i];
      if (FIX[k][lang] == null) { continue; }
      var one = {};
      one[k] = FIX[k][lang];
      I.merge(lang, one);
    }
  }
})(typeof window !== 'undefined' ? window : this);
