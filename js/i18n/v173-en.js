/*! 꼬마일레븐 FC v173 — 영어(en) 사전(손번역).
   전술 카드 해금(잠금·해금 가격·보유 수) · 컨디션 드링크 버프(다음 1경기 체력 소모 -15%) UI 문구.
   v173 에서 새로 생긴 한국어 문구를 그대로 키로 쓴다. */
(function (global) {
  var I = (global.DS || {}).I18N;
  if (!I) { return; }
  I.merge("en", {
    "잠금 — 해금하면 덱에 넣을 수 있습니다": "Locked — unlock it to add this card to your deck",
    "해금": "Unlock",
    "보유 카드 {n}/{m}장": "Cards owned {n}/{m}",
    "다음 해금 {p}": "Next unlock {p}",
    "전체 해금 완료": "All cards unlocked",
    "잠긴 카드입니다 — 금화로 해금한 뒤 덱에 넣을 수 있습니다": "This card is locked — unlock it with gold first",
    "금화가 부족합니다 — 해금 {p}원": "Not enough gold — unlock costs {p}",
    "이미 보유한 카드입니다": "You already own this card",
    "덱에 추가": " added to deck",
    "보유 {n}/{m}": "Owned {n}/{m}",
    "다음 1경기 선수 체력 소모 -{p}% · 경기 후 사라집니다": "Next match: player stamina cost -{p}% · disappears after the match",
    "드링크 버프 · 다음 1경기 -{p}%": "Drink buff · next match -{p}%",
    "다음 1경기 체력 소모 -{p}%": "Next match stamina cost -{p}%",
    "드링크 -{p}%": "Drink -{p}%",
    "드링크 버프 적용 중": "Drink buff active",
    "다음 1경기 -{p}%": "next match -{p}%",
    "드링크 버프 -{p}% 적용": "Drink buff -{p}% applied",
    "보급형 압박": "Basic Press",
    "보급형 수비": "Basic Block",
    "보급형 짧은 패스": "Basic Short Pass",
    "전원이 한 발씩 나가 공을 몰아붙인다. 짧게 끝나는 입문용 압박이다.": "Everyone steps up to close the ball down. A short starter press.",
    "수비 라인을 내려 골문 앞을 지킨다. 짧게 끝나는 입문용 수비다.": "Drop the back line and guard the box. A short starter block.",
    "골키퍼부터 짧게 이어 가며 점유를 지킨다. 짧게 끝나는 입문용 전개다.": "Build short from the keeper to keep possession. A short starter build-up."
  });
})(typeof window !== "undefined" ? window : this);
