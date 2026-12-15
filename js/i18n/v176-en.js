/*! 꼬마일레븐 FC v176 — 영어(en) 사전(손번역).
   창단식·유소년 버튼 위치(레이아웃) · 방출 회수 상한 안내 · 유저 대전 일일 보상 · 우편함 합계 · 승부차기 스킵 안내.
   v176 에서 새로 생긴 한국어 문구를 그대로 키로 쓴다. */
(function (global) {
  var I = (global.DS || {}).I18N;
  if (!I) { return; }
  I.merge("en", {
    /* ⑩ 승부차기 */
    "승부차기는 방향을 탭해 진행합니다 — 지금은 스킵할 수 없습니다.": "A shootout goes by tapping a direction — it can't be skipped.",
    /* ② 방출 회수 상한 */
    "영입 이적료 {p}의 92%가 상한입니다 — 사자마자 되팔아 차익을 남길 수 없게 막아 두었습니다.": "The refund is capped at 92% of the fee you paid ({p}) — buying a player and releasing him straight away can't turn a profit.",
    /* ③ 유저 대전 일일 보상 */
    "오늘 보상 {u}/{n}회 · {l}회 더 받을 수 있어요": "Rewards today {u}/{n} · {l} more available",
    "오늘 보상 {u}/{n}회 — 다 채웠어요. 지금은 친선전(보상 없음)": "Rewards today {u}/{n} — all used. Next matches are friendlies with no reward",
    "🤝 친선전": "🤝 Friendly",
    "오늘 보상": "Rewards today",
    "보상 0원 · 팬 0 — 오늘 {n}회를 모두 받았습니다": "0 gold · 0 fans — you've taken all {n} rewards today",
    "회": " times",
    "금화": "Gold",
    "팬": "Fans",
    /* ⑨ 우편함 */
    "📮 받을 우편 {n}통 · 안 읽은 소식 {u}건": "📮 {n} to collect · {u} unread",
    "✉️ 받을 우편이 없습니다": "✉️ No mail to collect",
    "상단 배지 = 받을 우편 + 안 읽은 소식": "Chip badge = mail to collect + unread news",
    "배지 {t}": "Badge {t}",
    /* ⑭ 영어 모드 로마자 폴백 보수 — 실측(DS.I18N.misses)에서 잡힌 주요 UI 문구 */
    "이적시장 가치 — 방출하면 이 값의 92% 회수": "Market value — releasing returns 92% of this",
    "가치 {p}": "Value {p}",
    "방출 {p}": "Release {p}",
    "{n}장 남았어요 · 뽑힌 선수는 바로 1군 명단에 들어갑니다": "{n} cards left · the players you draw join the first team right away",
    "이 감독님과 시작": "Start with this manager",
    "5초가 지나면 [건너뛰기]가 열립니다. 30일 감독 패스를 보유하면 이 화면이 나오지 않습니다.": "Skip unlocks after 5 seconds. With the 30-day manager pass this screen never appears.",
    "국기 하나만 골라 주세요. 그 나라 1·2부 리그와 선수 이름이 자동으로 만들어집니다. 나중에 새 게임을 시작할 때 다시 고를 수 있습니다.": "Pick a flag. That country's two divisions and player names are generated automatically. You can pick again when you start a new game.",
    "📺 광고 보고 감독 리롤": "📺 Watch an ad to reroll managers",
    "📺 광고 보고 선수 리롤": "📺 Watch an ad to reroll players",
    "기본 감독으로": "Use the default manager",
    "뽑기 결과 — 명단에서 {n}명이 빠집니다": "Draw result — {n} players leave the squad",
    "확인하면 명단이 정리되고 구단 창단이 끝납니다": "Confirm to tidy the squad and finish founding the club",
    "카드 다시 보기": "Back to cards",   /* v184 ② — 창단 확인 본문의 [Back to cards] 안내와 버튼 이름을 일치시킨다 */
    "이대로 시작하기": "Start with this squad",
    "환영합니다,": "Welcome,",
    "명단에서 빠진 선수": "Players dropped from the squad",
    "비서 브리핑 듣기": "Hear the secretary briefing",
    /* 성향(전술 색) */
    "🔥 게겐프레싱": "🔥 Gegenpressing",
    "🔁 티키타카": "🔁 Tiki-taka",
    "🛡 질식 역습": "🛡 Choking counter",
    "🎯 직선 롱볼": "🎯 Direct long ball",
    "⚖ 균형": "⚖ Balanced",
    /* 감독실 */
    "지금 대형": "Current formation",
    "— 감독을 바꾸면 이 3개가 통째로 바뀝니다": "— Changing the manager swaps all three",
    "전술 카드 경기당": "Tactic cards per match",
    "피지컬코치": "Fitness coach",
    "주력 포메이션 적용중": "Main formation applied",
    /* 경기 화면 */
    "90분의 전술, 한 장의 카드": "90 minutes of tactics, one card at a time",
    "모멘텀을 모아 경기를 뒤집으세요": "Build momentum and turn the match around",
    "킥오프 준비": "Ready to kick off",
    "조작 안내": "Controls",
    "— 패스": "— Pass",
    "슈팅으로 게이지를 채웁니다.": "Fill the gauge by shooting.",
    "— 경기 중 언제든 조작할 수 있습니다.": "— You can take control any time during the match.",
    /* 결과서 */
    "유소년 오디션": "Youth audition",
    "클럽 > 유소년에서 1명 지명": "Nominate one in Club > Youth",
    "터치라인 지시 변경": "Touchline instruction change",
    "선발 100%": "Starters 100%",
    "교체 투입 75%": "Substitutes 75%",
    "벤치 대기 40%": "Bench 40%",
    "벤치 40%": "Bench 40%",
    "교체 75%": "Subs 75%",
    /* 결과서 코믹 한 줄(v112 표) — 문장이 고정이라 사전으로 옮긴긴다 */
    "0대 0. 골대는 무사했고 관중석은 조용했습니다. 오늘의 수훈 선수는 양 팀 골키퍼입니다.": "0-0. Both goals survived and the stands went quiet. Today's men of the match are the two goalkeepers.",
    "0대 0. 양 팀이 사이좋게 골문을 비워 두고 돌아갔습니다. 기록지에는 “수비 성공”이라고 적겠습니다.": "0-0. Both sides politely left the net empty and went home. We'll write \"defending well\" on the sheet.",
    "한 골 차 승리. 심장에는 나쁘고 승점에는 아주 좋은 경기였습니다.": "A one-goal win — bad for the heart, great for the table.",
    "이긴 건 이겼는데 끝까지 손에 땀이 났습니다. 다음엔 두 골 차로 편하게 가죠.": "We won, but it stayed tense to the end. Next time let's make it two.",
    "두 골 차 완승. 오늘은 막판까지 마음 놓고 볼 수 있었습니다.": "A comfortable two-goal win. Today we could breathe until the final whistle.",
    "깔끔한 두 골 차 승리입니다. 다음 경기에서도 이 여유만 지킵시다.": "A clean two-goal win. Let's keep that margin next time too.",
    "골 잔치입니다. 상대 골키퍼는 오늘 심판을 자주 쳐다봤습니다.": "A goal feast. The opposing keeper kept glancing at the referee today.",
    "세 골 이상 벌어진 날은 인터뷰도 짧아집니다. 오늘은 웃으면서 들어가시죠.": "On nights with a three-goal gap the interview gets short. Let's walk in smiling.",
    "역전승입니다. 하프타임에 뭘 먹였는지 궁금해질 정도의 후반이었습니다.": "A comeback win — the second half made everyone wonder what they ate at halftime.",
    "뒤지다가 뒤집었습니다. 벤치에 있던 심장이 두 번 바뀐 경기였습니다.": "We fell behind and turned it around. The bench changed hearts twice today.",
    "비겼습니다. “한 끗이 모자랐다”는 말, 오늘도 어김없이 나왔습니다.": "A draw. \"One touch short\" was the line again today.",
    "무승부. 이길 뻔했고 질 뻔했습니다. 승점 1점은 조용히 챙겼습니다.": "A draw. We nearly won and nearly lost. One quiet point taken.",
    "졌습니다. 오늘의 기록은 다음 주 훈련 계획서에 그대로 옮겨 적겠습니다.": "We lost. Today's notes go straight into next week's training plan.",
    "패배입니다. 상대가 잘한 건 인정하고, 우리가 못한 건 내일부터 고칩니다.": "A defeat. Credit to them, and we fix what we lacked from tomorrow.",
    "우리 골문이 오늘은 연습장처럼 열려 있었습니다. 다음 주엔 자물쇠부터 준비하죠.": "Our goal stood open like a practice net today. Next week we start with the padlock.",
    "큰 점수 차로 졌습니다. 이런 날은 영상 분석보다 산책이 먼저입니다.": "A heavy loss. On days like this a walk beats video analysis.",
    /* ⑭ 결과서 한 줄 — 비한국어 화면용 수치 문장 */
    "xG {x}:{y} · 슈팅 {s}:{t} · 점유 {p}%": "xG {x}:{y} · shots {s}:{t} · possession {p}%",
    "승리 — {d}골 차": "Win by {d}",
    "무승부": "Draw",
    "패배 — {d}골 차": "Loss by {d}",
    /* ⑯⑥ 하프타임 닫기 */
    "닫기 — 그대로 후반 시작": "Close — start the second half",
    /* ⑰ 상단바 부제 */
    "🇰🇷 시즌": "🇰🇷 Season",
    /* ⑳ 계약 만료 오퍼 재진입 */
    "📝 계약 만료 — 재계약·이적 오퍼 다시 보기": "📝 Contract expired — reopen the renewal/transfer offers",
    /* ㉑ 코치진 빈 슬롯 안내 */
    "배치할 감독이 없습니다": "No manager to assign",
    "코치진에는 주 감독이 아닌 감독을 앉힙니다. 지금은 주 감독 1명뿐이라 빈 슬롯에 넣을 사람이 없습니다 — 감독실 [감독 교체]에서 감독을 영입하면 세 슬롯에 배치할 수 있습니다.": "Coach slots take managers other than your head coach. Right now you only have the head coach, so there is nobody to place — sign another manager in the manager room's [Change manager] and you can use all three slots.",
    "감독 교체 · 영입": "Change / sign manager",
    /* ㉒ 매물 상세 협상 */
    "협상 — 이적료 밀당 열기": "Negotiate — open the fee haggling",
    "이 매물과 바로 협상합니다. 표시가에서 시작해 최대 {n}번 밀당할 수 있습니다.": "Negotiate with this listing right away. You start at the asking price and can haggle up to {n} times.",
  });
})(typeof window !== 'undefined' ? window : this);
