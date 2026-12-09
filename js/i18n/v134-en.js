/*! 꼬마일레븐 FC v134 — en 사전(손번역). 보유 비서 누적 보너스(1명당 경기 수익·경기 EXP +2%) · 상점/비서실 문구. */
(function (global) {
  var I = (global.DS || {}).I18N;
  if (!I) { return; }
  I.merge('en', {
    '보유': 'Owned',
    '상시': 'Always on',
    '안내': 'Note',
    '{n}/{m}명 · 경기 수익 +{a}% · 경기 EXP +{b}%': '{n}/{m} · match income +{a}% · match EXP +{b}%',
    '스페셜 비서를 한 명 보유할 때마다 경기 수익 +2% · 경기 EXP +2%가 누적됩니다 — 장착한 비서의 효과와 별개로 항상 적용': 'Each special secretary you own adds +2% match income and +2% match EXP — always on, separate from the equipped secretary.',
    '스페셜 비서는 누구나 경기 수익 +5%가 늘 켜지고, 저마다 개성 효과 1줄이 더 붙습니다. 포메이션과 상관없이 항상 적용됩니다. 보유한 스페셜 비서 수만큼 경기 수익·경기 EXP가 한 명당 +2%씩 더 누적됩니다(장착한 비서와 별개). 기본 비서(강준호)는 무료입니다.': 'Every special secretary keeps a +5% match income buff plus one personal effect, always on regardless of formation. On top of that, each special secretary you own adds +2% match income and +2% match EXP (separate from the equipped one). The basic secretary (Kang Junho) is free.',
    '스페셜 비서 11명': '11 special secretaries',
    '비서실 잠금 슬롯과 그대로 연결됩니다. 사면 그 자리에서 해금되고, 보고·브리핑 대사와 일러스트가 바뀝니다. 누구나 경기 수익 +5%가 늘 켜지고 저마다 개성 효과가 하나씩 더 붙습니다(포메이션 조건 없음). 인당 ': 'Linked one-to-one with the locked slots in the secretary room. Buying one unlocks it right there and changes the report/briefing lines and art. Everyone keeps +5% match income plus one personal effect (no formation requirement). Each: ',
    ' · 기본 비서(강준호)는 무료.': ' · the basic secretary (Kang Junho) is free.',
    '보유 누적 보너스': 'Owned stacking bonus'
  });
})(typeof window !== 'undefined' ? window : this);
