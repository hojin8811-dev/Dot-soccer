/*! 꼬마일레븐 FC v134 — es 사전(mano). Bono acumulado por secretaria especial en posesión (+2% por cada una). */
(function (global) {
  var I = (global.DS || {}).I18N;
  if (!I) { return; }
  I.merge('es', {
    '보유': 'En posesión',
    '상시': 'Siempre activo',
    '안내': 'Aviso',
    '{n}/{m}명 · 경기 수익 +{a}% · 경기 EXP +{b}%': '{n}/{m} · ingresos de partido +{a}% · EXP de partido +{b}%',
    '스페셜 비서를 한 명 보유할 때마다 경기 수익 +2% · 경기 EXP +2%가 누적됩니다 — 장착한 비서의 효과와 별개로 항상 적용': 'Cada secretaria especial en posesión suma +2% de ingresos de partido y +2% de EXP de partido — siempre activo, aparte de la secretaria equipada.',
    '스페셜 비서는 누구나 경기 수익 +5%가 늘 켜지고, 저마다 개성 효과 1줄이 더 붙습니다. 포메이션과 상관없이 항상 적용됩니다. 보유한 스페셜 비서 수만큼 경기 수익·경기 EXP가 한 명당 +2%씩 더 누적됩니다(장착한 비서와 별개). 기본 비서(강준호)는 무료입니다.': 'Toda secretaria especial mantiene +5% de ingresos de partido y un efecto propio, siempre activo sin importar la formación. Además, cada secretaria especial en posesión suma +2% de ingresos y +2% de EXP de partido (aparte de la equipada). La secretaria básica (Kang Jun-ho) es gratis.',
    '스페셜 비서 11명': '11 secretarias especiales',
    '비서실 잠금 슬롯과 그대로 연결됩니다. 사면 그 자리에서 해금되고, 보고·브리핑 대사와 일러스트가 바뀝니다. 누구나 경기 수익 +5%가 늘 켜지고 저마다 개성 효과가 하나씩 더 붙습니다(포메이션 조건 없음). 인당 ': 'Vinculadas una a una con los huecos bloqueados de la sala de secretarias. Al comprarla se desbloquea al instante y cambian sus líneas de informe/charla y su ilustración. Todas mantienen +5% de ingresos de partido y un efecto propio (sin condición de formación). Cada una: ',
    ' · 기본 비서(강준호)는 무료.': ' · la secretaria básica (Kang Jun-ho) es gratis.',
    '보유 누적 보너스': 'Bono acumulado por posesión'
  });
})(typeof window !== 'undefined' ? window : this);
