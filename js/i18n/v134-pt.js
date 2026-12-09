/*! 꼬마일레븐 FC v134 — pt 사전(manual). Bônus acumulado por secretária especial possuída (+2% cada). */
(function (global) {
  var I = (global.DS || {}).I18N;
  if (!I) { return; }
  I.merge('pt', {
    '보유': 'Possuída',
    '상시': 'Sempre ativo',
    '안내': 'Aviso',
    '{n}/{m}명 · 경기 수익 +{a}% · 경기 EXP +{b}%': '{n}/{m} · receita de jogo +{a}% · EXP de jogo +{b}%',
    '스페셜 비서를 한 명 보유할 때마다 경기 수익 +2% · 경기 EXP +2%가 누적됩니다 — 장착한 비서의 효과와 별개로 항상 적용': 'Cada secretária especial possuída soma +2% de receita de jogo e +2% de EXP de jogo — sempre ativo, separado da secretária equipada.',
    '스페셜 비서는 누구나 경기 수익 +5%가 늘 켜지고, 저마다 개성 효과 1줄이 더 붙습니다. 포메이션과 상관없이 항상 적용됩니다. 보유한 스페셜 비서 수만큼 경기 수익·경기 EXP가 한 명당 +2%씩 더 누적됩니다(장착한 비서와 별개). 기본 비서(강준호)는 무료입니다.': 'Toda secretária especial mantém +5% de receita de jogo e um efeito próprio, sempre ativo independentemente da formação. Além disso, cada secretária especial possuída soma +2% de receita e +2% de EXP de jogo (separado da equipada). A secretária básica (Kang Jun-ho) é grátis.',
    '스페셜 비서 11명': '11 secretárias especiais',
    '비서실 잠금 슬롯과 그대로 연결됩니다. 사면 그 자리에서 해금되고, 보고·브리핑 대사와 일러스트가 바뀝니다. 누구나 경기 수익 +5%가 늘 켜지고 저마다 개성 효과가 하나씩 더 붙습니다(포메이션 조건 없음). 인당 ': 'Ligadas uma a uma aos espaços bloqueados da sala de secretárias. Ao comprar, libera na hora e mudam as falas de relatório/ briefing e a ilustração. Todas mantêm +5% de receita de jogo e um efeito próprio (sem condição de formação). Cada uma: ',
    ' · 기본 비서(강준호)는 무료.': ' · a secretária básica (Kang Jun-ho) é grátis.',
    '보유 누적 보너스': 'Bônus acumulado por posse'
  });
})(typeof window !== 'undefined' ? window : this);
