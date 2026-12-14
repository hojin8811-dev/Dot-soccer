/*! 꼬마일레븐 FC v174 — 영어(en) 사전(손번역).
   감독실 코치진 3슬롯 · 승급 자격/승급 계약 · 초반 금화 안내 · 카드 자동 덱 편성 · 결과서 라벨.
   v174 에서 새로 생긴 한국어 문구를 그대로 키로 쓴다. */
(function (global) {
  var I = (global.DS || {}).I18N;
  if (!I) { return; }
  I.merge("en", {
    /* 코치진 3슬롯 */
    "코치진": "Coaching staff",
    "1부 승격 시 해금": "Unlocks when you reach Division 1",
    "1부 해금 · {n}/3 슬롯": "Division 1 unlocked · {n}/3 slots",
    "비어 있음": "Empty",
    "배치": "Assign",
    "해제": "Remove",
    "주 감독": "Head coach",
    "이 슬롯 비우기": "Clear this slot",
    "슬롯을 비웠습니다": "slot cleared",
    "보유 감독 중 주 감독이 아닌 사람을 배치합니다 · 슬롯당 1명 · 배치·해제는 무료": "Assign any manager you own except the head coach · one per slot · assigning and removing is free",
    "지금 적용 — ": "Active now — ",
    "2부에서는 잠겨 있습니다. 1부로 승격하면 세 슬롯이 영구히 열립니다.": "Locked in Division 2. Promote to Division 1 and all three slots open for good.",
    "보유한 감독이 없습니다 — 감독을 영입하면 코치로 배치할 수 있습니다.": "You have no other managers — sign one and you can assign him as a coach.",
    "배치하면 ": "Assigning him applies ",
    " 효과가 바로 적용됩니다. 등급이 높을수록 조금 더 강합니다.": " right away. Higher tier gives a little more.",
    "주 감독은 코치로 배치할 수 없습니다 — 다른 감독을 고르세요": "The head coach cannot be assigned as a coach — pick another manager",
    "보유한 감독만 배치할 수 있습니다": "Only managers you own can be assigned",
    "패스 오차": "Pass error",
    "슛 정확도": "Shot accuracy",
    "상대 xG": "Opponent xG",
    "후보 교체비": "Candidate reroll cost",
    "경기 체력 소모": "Match stamina drain",
    "팀 휴식 회복": "Team rest recovery",
    /* 승급 자격 · 계약 */
    "승급 자격": "Promotion eligibility",
    "승급 계약": "Promotion deal",
    "승급 계약 체결 · {p}": "Sign promotion deal · {p}",
    "보유": "Owned",
    "자격은 사라지지 않습니다 — 금화를 모아 다시 누르면 됩니다": "Your eligibility never expires — save up and press again",
    "지금은 승급 자격이 없습니다 — 2부 승격 · 1부 우승 · 월드컵 우승으로 열립니다": "No promotion eligibility yet — earn it by promoting from Division 2, winning Division 1, or winning the World Cup",
    "금화가 부족합니다 — {p}": "Not enough gold — {p}",
    /* 카드 해금 → 덱 자동 편성 */
    "덱에 자동 편성 {n}/6": "added to deck {n}/6",
    "덱이 가득 참 — 넣을 자리를 비워 주세요": "deck is full — free a slot to use it",
    /* 초반 금화 안내 */
    "초반엔 선수 영입이나 카드 해금 중 하나만 먼저 진행하는 걸 추천해요 — 시작 금화 7,200원으로 둘 다 하면 잔액이 바닥납니다.": "Early on, pick just one — either signing players or unlocking cards. Doing both with the starting 7,200 gold drains your balance.",
    /* 감독실 기본 라벨 · 컨디션 드링크 */
    "감독실": "Manager room",
    "선임 · 영입 · 고유 포메이션": "Appoint · sign · own formations",
    "보유 감독": "Managers owned",
    "{n}명 / {m}명": "{n} / {m}",
    "영입 후보": "Signing candidates",
    "금화로 영입 · 즉시 선임": "Sign with gold · takes over at once",
    "후보 교체 · {p} 금화": "Reroll candidates · {p} gold",
    "스카우터": "Scout",
    "후보 교체": "Reroll",
    "영입 가능한 후보가 없습니다. 후보를 다시 뽑아보세요.": "No candidates available — reroll to see new ones.",
    "드링크 +{n}": "Drink +{n}",
    /* 협상 시트 · 드링크 버튼 */
    "영입 제안": "Make an offer",
    "(전원 +{n} · 🧃 다음 1경기 -{p}%)": "(all +{n} · 🧃 next match -{p}%)",
    "등급(동·은·금·레전드)은 <b>육성 EXP·영입가·성향 라인 버프·전술 카드 횟수</b>에 반영되고, <b>전술 3축</b>은 감독 개성입니다.": "Grade (Bronze/Silver/Gold/Legend) affects <b>growth EXP, signing price, trait line buff and tactic card uses</b>; the <b>three tactical axes</b> are the manager's own character.",
  });
})(typeof window !== 'undefined' ? window : this);
