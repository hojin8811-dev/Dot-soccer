/*! 꼬마일레븐 FC v138 — en 사전(손번역). 성향 변경권 · 스카우트 광고 무료 갱신 · 대표팀 차출 결장 · 순위표 조직력/전력 · MOM 배지. */
(function (global) {
  var I = (global.DS || {}).I18N;
  if (!I) { return; }
  I.merge('en', {
    /* 성향 변경권 */
    '성향 변경권': 'Trait Change Ticket',
    '1군 선수 1명의 성향을 7종 중 원하는 것으로': 'Change one first-team player\'s trait to any of the 7',
    '1군 선수 1명의 성향을 7종 중 원하는 것으로 바꿉니다. 한 장 쓰면 바로 세이브에 저장되고, 팀컬러 시너지·7각 상성도 함께 바뀝니다.': 'Changes one first-team player\'s trait to any of the seven. Using one ticket saves immediately, and the team-colour synergy and the 7-way matchup shift with it.',
    '원하는 1군 선수를 고르고 7종 성향(투지·창의·헌신·냉정·기교·화합·패기) 중 하나로 바꿉니다': 'Pick a first-team player and set one of the seven traits (Spirit, Creative, Devoted, Calm, Technical, Harmony, Bold)',
    '지금 성향은 그대로 보여 주고, 다른 성향을 고르면 변경 즉시 저장됩니다': 'Your current trait is shown as-is; choosing another one saves at once',
    '팀컬러 시너지(같은 성향 3·5·7·9·11명)와 7각 상성도 같이 바뀝니다': 'Team-colour synergy (3·5·7·9·11 of a trait) and the 7-way matchup change too',
    '보유 {n}장': '{n} owned',
    '사용하기': 'Use',
    '결제 중…': 'Paying…',
    '🎭 성향 변경권 — 사용할 선수 고르기': '🎭 Trait Change Ticket — pick a player',
    '🎭 성향 변경권 — {name} 성향 고르기': '🎭 Trait Change Ticket — {name}',
    '선수 다시 고르기': 'Pick another player',
    '지금': 'Now',
    '변경': 'Change',
    '선수를 먼저 고르세요': 'Choose a player first',
    '사용할 성향 변경권이 없습니다': 'No Trait Change Ticket to use',
    '이미 {n} 성향입니다 — 다른 성향을 고르세요': 'Already {n} — choose a different trait',
    '{name} 님 성향 {from} → {to} 변경 완료 · 남은 변경권 {n}장': '{name}: {from} → {to} done · {n} ticket(s) left',
    /* 스카우트 광고 무료 갱신 */
    '스카우트 무료 갱신': 'Free scout refresh',
    '광고 보고 무료 갱신': 'Free refresh (watch ad)',
    '광고를 끝까지 보면 이적시장 매물 8명을 무료로 새로 뽑습니다': 'Watch the ad to the end for 8 fresh transfer listings, free',
    '광고를 끝까지 보면 금화 없이 매물 8명을 새로 뽑습니다': 'Watch the ad to the end for 8 new listings without gold',
    '광고를 끝까지 보면 매물 8명을 무료로 새로 뽑습니다': 'Watch the ad to the end for 8 free new listings',
    '오늘 무료 갱신을 모두 사용했습니다': 'You have used all free refreshes today',
    '오늘 무료 갱신을 모두 사용했습니다 — 내일 0시에 다시 {n}회 충전됩니다.': 'All free refreshes used today — {n} more at midnight',
    '오늘 무료 갱신을 모두 사용했습니다 · 내일 0시에 다시 {n}회 충전됩니다.': 'All free refreshes used today · {n} more at midnight',
    '광고를 불러올 수 없습니다.': 'Cannot load the ad.',
    '광고 시청 완료 — 매물 {n}명을 무료로 새로 뽑았습니다 (오늘 {u}/{m})': 'Ad finished — {n} new listings, free (today {u}/{m})',
    '매물 {n}명 새로 뽑기': '{n} new listings',
    '스카우트 무료 갱신': 'Free scout refresh',
    /* 대표팀 차출 결장 */
    '대표팀 차출 중': 'On national duty',
    '대표팀 차출 중 · {n}경기 남음': 'On national duty · {n} match(es) left',
    '{n}경기 남음': '{n} match(es) left',
    '라운드가 끝날 때마다 하나씩 줄고, 0이 되면 자동 복귀합니다. 그동안 경기 명단에서는 같은 포지션 후보가 대신 뜁니다.': 'One is used up at the end of each round; at zero he returns automatically. Until then a same-position backup plays instead.',
    '구단 {n}경기 결장': 'Misses {n} club match(es)',
    '차출 기간에는 경기 명단에서 빠지고 같은 포지션 후보가 대신 뜁니다.': 'During the call-up he is left out of the squad and a same-position backup plays.',
    '구단 경기 1~2경기 결장 — 경기 명단에서 빠지고 같은 포지션 후보가 대신 뜁니다': 'Misses 1-2 club matches — left out of the squad, a same-position backup plays',
    '지금 상태': 'Now',
    '{name} — 대표팀 차출 중 ({n}경기 남음) · 복귀 뒤에 투입할 수 있습니다.': '{name} — on national duty ({n} match(es) left) · available after returning',
    /* 순위표 조직력·전력 */
    '조': 'O',
    '전': 'P',
    '★ MOM = 이 경기 최우수 선수': '★ MOM = player of the match',
    'MOM': 'MOM',
    "협상 1회": "Negotiate 1x",
    "광고 보고 협상 +1 (남은 광고 {n}/{m})": "Watch ad & negotiate +1 ({n}/{m} ads left)",
    "협상 소진": "No negotiations left",
    "협상 완료": "Negotiated",
    "협상 +1": "Negotiate +1",
    "광고를 끝까지 보면 이 매물과 협상 1회를 더 할 수 있습니다 (남은 광고 {n}/{m})": "Watch the ad to the end to negotiate once more with this player ({n}/{m} ads left)",
    "광고를 끝까지 봐야 협상할 수 있습니다.": "You must finish the ad to negotiate.",
    "이 매물은 협상 횟수를 모두 썼습니다.": "This player has used all negotiations.",
    "이미 협상이 끝난 매물입니다.": "This player is already negotiated.",
    "광고가 이미 열려 있습니다.": "The ad is already open."
  });
})(typeof window !== 'undefined' ? window : this);
