/*! 꼬마일레븐 FC v173 — 스페인어(es) 사전(손번역).
   전술 카드 해금(잠금·해금 가격·보유 수) · 컨디션 드링크 버프(다음 1경기 체력 소모 -15%) UI 문구.
   v173 에서 새로 생긴 한국어 문구를 그대로 키로 쓴다. */
(function (global) {
  var I = (global.DS || {}).I18N;
  if (!I) { return; }
  I.merge("es", {
    "잠금 — 해금하면 덱에 넣을 수 있습니다": "Bloqueada — desbloquéala para añadirla al mazo",
    "해금": "Desbloquear",
    "보유 카드 {n}/{m}장": "Cartas en posesión {n}/{m}",
    "다음 해금 {p}": "Siguiente desbloqueo {p}",
    "전체 해금 완료": "Todas las cartas desbloqueadas",
    "잠긴 카드입니다 — 금화로 해금한 뒤 덱에 넣을 수 있습니다": "Esta carta está bloqueada — desbloquéala con oro",
    "금화가 부족합니다 — 해금 {p}원": "Oro insuficiente — desbloqueo {p}",
    "이미 보유한 카드입니다": "Ya tienes esta carta",
    "덱에 추가": " añadida al mazo",
    "보유 {n}/{m}": "En posesión {n}/{m}",
    "다음 1경기 선수 체력 소모 -{p}% · 경기 후 사라집니다": "Próximo partido: coste de resistencia -{p}% · desaparece tras el partido",
    "드링크 버프 · 다음 1경기 -{p}%": "Bebida · próximo partido -{p}%",
    "다음 1경기 체력 소모 -{p}%": "Próximo partido resistencia -{p}%",
    "드링크 -{p}%": "Bebida -{p}%",
    "드링크 버프 적용 중": "Efecto de bebida activo",
    "다음 1경기 -{p}%": "próximo partido -{p}%",
    "드링크 버프 -{p}% 적용": "Efecto de bebida -{p}% aplicado",
    "보급형 압박": "Presión básica",
    "보급형 수비": "Bloqueo básico",
    "보급형 짧은 패스": "Pase corto básico",
    "전원이 한 발씩 나가 공을 몰아붙인다. 짧게 끝나는 입문용 압박이다.": "Todos suben un paso para presionar el balón. Presión básica y breve.",
    "수비 라인을 내려 골문 앞을 지킨다. 짧게 끝나는 입문용 수비다.": "Baja la línea y protege el área. Bloque básico y breve.",
    "골키퍼부터 짧게 이어 가며 점유를 지킨다. 짧게 끝나는 입문용 전개다.": "Sal corto desde el portero y conserva el balón. Construcción básica y breve."
  });
})(typeof window !== "undefined" ? window : this);
