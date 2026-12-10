/*! 꼬마일레븐 FC v108 — vi 이름·숫자가 끼는 문장 패턴(보충). */
(function(global){var I=(global.DS||{}).I18N;if(!I)return;I.PATT["vi"]=(I.PATT["vi"]||[]).concat([["^“감독님! 구단 비서 (.+?) 입니다\\. 만나서 정말 반가워요!”$", "\"Huấn luyện viên! Đây là thư ký câu lạc bộ {0}. Rất vui được gặp bạn!\""], ["^(.+?)$", "{0}"], ["^(.+?) 구단 비서 전신$", "{0} Thư ký Câu lạc bộ Điện báo"], ["^(.+?) 선택됨$", "{0} đã chọn"]]);})(window);

/* v109 — 성향/국대 동적 문구 */
(function(global){var I=(global.DS||{}).I18N;if(!I)return;I.PATT["vi"]=(I.PATT["vi"]||[]).concat([["^마감까지 (\\d+)라운드$", "Còn {0} vòng"], ["^([^\\d]+) (\\d+)\\/(\\d+)$", "{0} {1}/{2}"], ["^다음 단계\\(\\+(\\d+)\\)까지 (\\d+)명$", "Thêm {1} người để +{0}"], ["^조별리그 (\\d+)\\/(\\d+)$", "Vòng bảng {0}/{1}"], ["^지금 1부 (\\d+)위 — 우승까지 (\\d+)계단$", "Hạng 1 #{0} — còn {1} bậc"], ["^지난 대회\\(S(\\d+)\\) — (.+) · 통산 우승 (\\d+)회$", "Lần trước (S{0}) — {1} · {2} chức vô địch"]]);})(window);

/* v112 — 비서 경기 중 제보(상대 측면이 지쳤다) */
(function(global){var I=(global.DS||{}).I18N;if(!I)return;I.PATT["vi"]=(I.PATT["vi"]||[]).concat([["^감독님, 상대 (왼쪽|오른쪽) (풀백|측면)이 이제 걸어다닙니다! (왼쪽|오른쪽) 측면 돌파로 바꿀까요\\?$", "Huấn luyện viên, {1} {0} của đối thủ đã đi bộ rồi! Chuyển sang đánh cánh {2} chứ?"]]);})(window);

/* v143 — 로마자 폴백('2Boo 14Wi') 제거: 부·위·통산 N경기 조합 패턴 */
(function(global){var I=(global.DS||{}).I18N;if(!I)return;I.PATT["vi"]=(I.PATT["vi"]||[]).concat([["^(\\d+)부 (\\d+)위$", "Hạng {0} · #{1}"], ["^(\\d+)부$", "Hạng {0}"], ["^통산 (\\d+)경기$", "{0} trận"]]);})(window);
