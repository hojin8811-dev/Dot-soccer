/*! 꼬마일레븐 FC v108 — pt 이름·숫자가 끼는 문장 패턴(보충). */
(function(global){var I=(global.DS||{}).I18N;if(!I)return;I.PATT["pt"]=(I.PATT["pt"]||[]).concat([["^“감독님! 구단 비서 (.+?) 입니다\\. 만나서 정말 반가워요!”$", "\"Treinador! Este é o secretário do clube {0}. É um prazer conhecê-lo!\""], ["^(.+?)$", "{0}"], ["^(.+?) 구단 비서 전신$", "{0} Telégrafo do Secretário do Clube"], ["^(.+?) 선택됨$", "{0} selecionado"]]);})(window);

/* v109 — 성향/국대 동적 문구 */
(function(global){var I=(global.DS||{}).I18N;if(!I)return;I.PATT["pt"]=(I.PATT["pt"]||[]).concat([["^마감까지 (\\d+)라운드$", "Fecha em {0} rodadas"], ["^([^\\d]+) (\\d+)\\/(\\d+)$", "{0} {1}/{2}"], ["^다음 단계\\(\\+(\\d+)\\)까지 (\\d+)명$", "Mais {1} para +{0}"], ["^조별리그 (\\d+)\\/(\\d+)$", "Grupos {0}/{1}"], ["^지금 1부 (\\d+)위 — 우승까지 (\\d+)계단$", "1ª #{0} — {1} degraus ao título"], ["^지난 대회\\(S(\\d+)\\) — (.+) · 통산 우승 (\\d+)회$", "Última (S{0}) — {1} · {2} títulos"]]);})(window);

/* v112 — 비서 경기 중 제보(상대 측면이 지쳤다) */
(function(global){var I=(global.DS||{}).I18N;if(!I)return;I.PATT["pt"]=(I.PATT["pt"]||[]).concat([["^감독님, 상대 (왼쪽|오른쪽) (풀백|측면)이 이제 걸어다닙니다! (왼쪽|오른쪽) 측면 돌파로 바꿀까요\\?$", "Técnico, o {1} do lado {0} deles já está andando! Vamos mudar para explorar o lado {2}?"]]);})(window);

/* v143 — 로마자 폴백('2Boo 14Wi') 제거: 부·위·통산 N경기 조합 패턴 */
(function(global){var I=(global.DS||{}).I18N;if(!I)return;I.PATT["pt"]=(I.PATT["pt"]||[]).concat([["^(\\d+)부 (\\d+)위$", "Div {0} · #{1}"], ["^(\\d+)부$", "Div {0}"], ["^통산 (\\d+)경기$", "{0} jogos"]]);})(window);
