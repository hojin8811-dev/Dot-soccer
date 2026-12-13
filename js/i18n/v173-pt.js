/*! 꼬마일레븐 FC v173 — 포르투갈어(pt) 사전(손번역).
   전술 카드 해금(잠금·해금 가격·보유 수) · 컨디션 드링크 버프(다음 1경기 체력 소모 -15%) UI 문구.
   v173 에서 새로 생긴 한국어 문구를 그대로 키로 쓴다. */
(function (global) {
  var I = (global.DS || {}).I18N;
  if (!I) { return; }
  I.merge("pt", {
    "잠금 — 해금하면 덱에 넣을 수 있습니다": "Bloqueada — desbloqueie para adicionar ao baralho",
    "해금": "Desbloquear",
    "보유 카드 {n}/{m}장": "Cartas em posse {n}/{m}",
    "다음 해금 {p}": "Próximo desbloqueio {p}",
    "전체 해금 완료": "Todas as cartas desbloqueadas",
    "잠긴 카드입니다 — 금화로 해금한 뒤 덱에 넣을 수 있습니다": "Esta carta está bloqueada — desbloqueie com ouro",
    "금화가 부족합니다 — 해금 {p}원": "Ouro insuficiente — desbloqueio {p}",
    "이미 보유한 카드입니다": "Você já possui esta carta",
    "덱에 추가": " adicionada ao baralho",
    "보유 {n}/{m}": "Em posse {n}/{m}",
    "다음 1경기 선수 체력 소모 -{p}% · 경기 후 사라집니다": "Próxima partida: custo de resistência -{p}% · some após a partida",
    "드링크 버프 · 다음 1경기 -{p}%": "Bebida · próxima partida -{p}%",
    "다음 1경기 체력 소모 -{p}%": "Próxima partida resistência -{p}%",
    "드링크 -{p}%": "Bebida -{p}%",
    "드링크 버프 적용 중": "Efeito da bebida ativo",
    "다음 1경기 -{p}%": "próxima partida -{p}%",
    "드링크 버프 -{p}% 적용": "Efeito da bebida -{p}% aplicado",
    "보급형 압박": "Pressão básica",
    "보급형 수비": "Bloqueio básico",
    "보급형 짧은 패스": "Passe curto básico",
    "전원이 한 발씩 나가 공을 몰아붙인다. 짧게 끝나는 입문용 압박이다.": "Todos sobem um passo para pressionar a bola. Pressão básica e curta.",
    "수비 라인을 내려 골문 앞을 지킨다. 짧게 끝나는 입문용 수비다.": "Recua a linha e protege a área. Bloqueio básico e curto.",
    "골키퍼부터 짧게 이어 가며 점유를 지킨다. 짧게 끝나는 입문용 전개다.": "Saia curto do goleiro e mantenha a posse. Construção básica e curta."
  });
})(typeof window !== "undefined" ? window : this);
