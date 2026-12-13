/*! 꼬마일레븐 FC v169 — 영어(en) 사전(손번역). 금화 광고 500 원복 · 실전 라벨 · 골키퍼 1/3 · 컨디션 안내 조각.
   v169 ① — 금화 광고 보상 600 → 500.
   v169 ⑥ — '실전 N' 라벨을 <em> 로 분리하고, v168b 에서 추가된 '골키퍼는 이 소모의 1/3' 과
   컨디션 안내 문장을 조각내어 각각 사전 키로 받는다(영어 화면 로마자 표기 방지). */
(function (global) {
  var I = (global.DS || {}).I18N;
  if (!I) { return; }
  I.merge('en', {
    "실전": "Live",
    "광고를 끝까지 보면 금화 500을 받습니다": "Watch the ad to the end for 500 gold",
    "💰 금화 지원금 — 광고를 끝까지 보면 금화 500을 받습니다": "💰 Gold stipend — watch the ad to the end for 500 gold",

    "골키퍼는 이 소모의 1/3": "Keepers lose only 1/3 of this",
    "경기에 뛴 선수만 컨디션이 줄고, 벤치에서 쉰 선수는 다음 경기 전에 +{n} 회복합니다.": "Only players who appear lose condition; benched players recover +{n} before the next match.",
    "경기 후 {cost}": "After a match {cost}",
    "메디컬룸 +{n}": "Medical room +{n}",
    "무료 휴식 가능": "Free rest available",
    "무료 휴식 사용함": "Free rest used",
    "킥오프 게이트 {n}": "Kickoff gate {n}",
    "승 -{a}~{b}": "Win -{a}~{b}",
    "무 -{a}~{b}": "Draw -{a}~{b}",
    "패 -{a}~{b}": "Loss -{a}~{b}"
  });
})(typeof window !== "undefined" ? window : this);
