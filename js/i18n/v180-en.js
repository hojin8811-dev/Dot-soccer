/*! 꼬마일레븐 FC v180 — 영어(en) 사전: **감독 승급 블록**.
   호진 님 제보(2026-12-15): 1부 승격 시즌 결산 시트에 붙는 감독 승급 블록이 en 모드에서 아직
   로마자로 떨어졌다 — `Gamdok Seunggeup Jagyeok` · `Dong → Eun` · `2Boo Seunggyeok Peulreiopeu
   Seungri` · `Gamdoksileseo Chegyeol` · `Gyeongidang · Seunggyeok Cheot Sijeun ×1.5` · `Deunggeup`.
   원인은 사전에 이 블록의 키가 아예 없던 것 — 결산·결과서가 문장을 조립해 그리는 구간이라
   IA 의 ' · ' 조각·이모지 접두 분해로도 각 조각이 사전에 없으면 로마자로 폴백한다.
   v180 은 승급 블록의 라벨·이유·등급 이동 표기·계약 줄을 한 파일에 모아 옮긴다.

   ※ en 사전만 채우면 ja·zhtw·vi·es·pt 는 같은 키를 못 찾을 때 IA 규칙대로 en 으로 폴백한다
      (로마자보다 영어가 낫다 — v179-en.js 와 같은 방식). */
(function (global) {
  var I = (global.DS || {}).I18N;
  if (!I) { return; }
  I.merge("en", {
    /* ── ① 승급 블록 제목·라벨 ─────────────────────────────────── */
    "감독 승급": "Manager promotion",
    "🎖 감독 승급": "🎖 Manager promotion",
    "감독 승급 자격": "Manager promotion eligible",
    "🎫 감독 승급 자격": "🎫 Manager promotion eligible",
    "🎖 감독 승급 자격": "🎖 Manager promotion eligible",
    "승급 자격": "Promotion eligible",
    "🎫 승급 자격": "🎫 Promotion eligible",
    "승급 계약": "Promotion contract",
    "감독실에서 체결": "Sign it in the manager office",
    "감독실에서 계약": "Sign it in the manager office",
    "전용 오라": "Signature aura",
    "월드컵 우승 시 추첨": "Drawn when you win the World Cup",
    "등급": "tier",
    "등급 상승": "tier up",

    /* ── ② 등급 이동 표기(동 → 은 …) ──────────────────────────────── */
    "동 → 은": "Bronze → Silver",
    "은 → 금": "Silver → Gold",
    "금 → 레전드": "Gold → Legend",
    "은 → 레전드": "Silver → Legend",
    "동 → 금": "Bronze → Gold",
    "동": "Bronze",
    "은": "Silver",
    "금": "Gold",
    "레전드": "Legend",

    /* ── ③ 승급 이유(사다리) ─────────────────────────────────────── */
    "2부 리그 우승": "Div 2 champions",
    "2부 리그 2위 승격": "Div 2 runners-up · promoted",
    "2부 승격 플레이오프 승리": "Won the promotion playoff",
    "1부 리그 우승": "Div 1 champions",
    "국가대표 월드컵 우승": "World Cup win with the national team",
    "1부 승격": "Promoted to Div 1",

    /* ── ④ 결산·결과서의 승급 줄 ─────────────────────────────────── */
    "경기당 · 승격 첫 시즌 ×1.5": "per match · first promoted season ×1.5",
    "승격 첫 시즌 ×1.5": "first promoted season ×1.5",
    "경기당": "per match",
    "2부 준우승": "Div 2 runners-up",
    "2위 · 소액 상금": "2nd · small bonus",
    "승격 계약 체결": "Promotion contract signed",
    "감독 승급 계약": "Manager promotion contract",
    "🎖 승급": "🎖 Promoted",
    "🎖 진급": "🎖 Promotion",
    "진급": "Promotion",
    "승급식": "Promotion ceremony"
  });
})(window);
