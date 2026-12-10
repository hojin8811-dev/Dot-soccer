/*! 꼬마일레븐 FC v108 — en 이름·숫자가 끼는 문장 패턴(보충). */
(function(global){var I=(global.DS||{}).I18N;if(!I)return;I.PATT["en"]=(I.PATT["en"]||[]).concat([["^“감독님! 구단 비서 (.+?) 입니다\\. 만나서 정말 반가워요!”$", "“Coach! This is the club secretary {0}. It’s really nice to meet you!”"], ["^(.+?)$", "{0}"], ["^(.+?) 구단 비서 전신$", "{0} Club Secretary Telegraph"], ["^(.+?) 선택됨$", "{0} selected"]]);})(window);

/* v109 — 성향/국대 동적 문구 */
(function(global){var I=(global.DS||{}).I18N;if(!I)return;I.PATT["en"]=(I.PATT["en"]||[]).concat([["^마감까지 (\\d+)라운드$", "Closes in {0} rounds"], ["^([^\\d]+) (\\d+)\\/(\\d+)$", "{0} {1}/{2}"], ["^다음 단계\\(\\+(\\d+)\\)까지 (\\d+)명$", "{1} more to +{0}"], ["^조별리그 (\\d+)\\/(\\d+)$", "Group {0}/{1}"], ["^지금 1부 (\\d+)위 — 우승까지 (\\d+)계단$", "Div 1 #{0} — {1} steps to the title"], ["^지난 대회\\(S(\\d+)\\) — (.+) · 통산 우승 (\\d+)회$", "Last (S{0}) — {1} · {2} titles"]]);})(window);

/* v112 — 비서 경기 중 제보(상대 측면이 지쳤다) */
(function(global){var I=(global.DS||{}).I18N;if(!I)return;I.PATT["en"]=(I.PATT["en"]||[]).concat([["^감독님, 상대 (왼쪽|오른쪽) (풀백|측면)이 이제 걸어다닙니다! (왼쪽|오른쪽) 측면 돌파로 바꿀까요\\?$", "Coach, their {0} {1} is walking now! Switch to a {2}-side breakthrough?"]]);})(window);

/* v143 — 로마자 폴백('2Boo 14Wi') 제거: 부·위·통산 N경기 조합 패턴 */
(function(global){var I=(global.DS||{}).I18N;if(!I)return;I.PATT["en"]=(I.PATT["en"]||[]).concat([["^(\\d+)부 (\\d+)위$", "Div {0} · #{1}"], ["^(\\d+)부$", "Div {0}"], ["^통산 (\\d+)경기$", "{0} games played"]]);})(window);
/* v143 — '2부 3위 이내' 같은 목표 문장도 로마자로 떨어지지 않게 */
(function(global){var I=(global.DS||{}).I18N;if(!I)return;I.PATT["en"]=(I.PATT["en"]||[]).concat([["^(\\d+)부 (\\d+)위 이내$", "Top {1} in Div {0}"], ["^(\\d+)부 (\\d+)위 (?:이내|안)$", "Top {1} in Div {0}"]]);})(window);
