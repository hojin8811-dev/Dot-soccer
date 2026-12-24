/*! 꼬마일레븐 FC v251 — 감사 M4: v232~v250 신규 문구 영어 보강.
   기존 최소 사전(v235~v246)은 이름 위주라 설명문·동적 조각이 로마자 폴백으로
   떨어졌다(EN 순회 misses 실측). 키는 화면에 찍히는 한국어 원문/조각 그대로.
   번역기는 ' · ' 조각을 패턴보다 먼저 나누므로 조각 단위 항목이 필요하다. */
(function (global) {
  var I = (global.DS || {}).I18N;
  if (!I) { return; }
  I.merge('en', {
    /* ── 시설 카드/시트 (v235~v237) ── */
    '훈련장 시설': 'Training Ground', '스카우트실 시설': 'Scout Office',
    '유소년 아카데미 시설': 'Youth Academy', '의료실 시설': 'Medical Room',
    '경기장·상업 시설': 'Stadium & Commerce',
    '동시 공사는 1개 시설만 가능합니다': 'Only one facility can be under construction at a time',
    '확장 공사 2라운드 동안 갈래 효과는 멈춥니다. 고른 갈래는 이번 시즌 바꿀 수 없습니다. 동시 공사는 1개 시설만 가능합니다.':
      'Branch effects pause during the 2-round build. The branch cannot change this season. Only one facility can be under construction at a time.',
    '갈래 변경 공사 3라운드 동안 갈래 효과는 멈춥니다. 비용은 확장 비용의 50%입니다. 동시 공사는 1개 시설만 가능합니다.':
      'Branch effects pause during the 3-round rebuild. Cost is 50% of expansion. Only one facility can be under construction at a time.',
    '갈래는 시즌 중 바꿀 수 없습니다. 시즌 개막 전(0라운드)에 변경할 수 있습니다. 동시 공사는 1개 시설만 가능합니다.':
      'Branches cannot change mid-season. Change before kickoff of a new season (round 0). Only one facility can be under construction at a time.',
    '다른 시설 공사 중': 'Another facility is under construction',
    '공사 중': 'Under construction',
    '유지비 미납 — 갈래 효과 정지 중 (라운드 정산 때 납부되면 복구)':
      'Upkeep unpaid — branch effect stopped (restores when paid at round settlement)',
    '명성 티어 2 이상 필요': 'Requires reputation tier 2 or higher',
    '의 이득을 심화합니다 (공사 4라운드, 공사 중 효과 정지).':
      'deepens its benefit (4-round build; effect paused while building).',
    '현재 갈래': 'Current branch',
    /* 스카우트실 정보 공개 (v235) */
    '어린 선수라 오래 쓰는 값이 붙었습니다': 'young player, so long-term value is priced in',
    '베테랑이라 몸값이 눌렸습니다': 'veteran, so the fee is discounted',
    /* ── 시즌 운영 철학 (v246) ── */
    '시즌 운영 철학 — 갈래 선택': 'Season Philosophy — Choose a branch',
    '선택형': 'Optional', '시즌 고정': 'Fixed for the season',
    '돈이 쌓이는 후반 구단을 위한 시즌제 운영 방식입니다. 갈래마다 이득과 대가가 갈립니다.':
      'A season-long operating style for late-game clubs with money piling up. Each branch has its own gain and cost.',
    '아직 고르지 않았습니다 — 고르지 않으면 지출도 효과도 없습니다':
      'Not chosen yet — no spending and no effect until you pick one',
    '이번 시즌은 미선택 — 다음 시즌 개막(0라운드)에 고를 수 있습니다':
      'Not chosen this season — you can pick at next season kickoff (round 0)',
    '다음 시즌 개막에 다시 선택': 'Choose again at next season kickoff',
    '시즌 개막에 선택 가능': 'Available at season kickoff',
    '이번 시즌 운영 방식을 고릅니다. 고른 뒤에는 시즌 중 바꿀 수 없고, 성과급·주급 가산을 못 내면 효과가 정지됩니다. 고르지 않고 닫으면 지출도 효과도 없습니다.':
      'Pick this season\u2019s operating style. It cannot change mid-season, and the effect stops if bonuses or wage top-ups go unpaid. Close without choosing and there is no spending or effect.',
    '이긴 경기 전원 EXP +10%': 'All players +10% EXP in wins',
    '컨디션 소모 +1': 'Condition cost +1',
    '컨디션 소모 -1': 'Condition cost -1',
    '23세 이하 EXP +10%': 'U23 players +10% EXP',
    '보드 목표 보상 +10%': 'Board-goal rewards +10%',
    '운영 철학은 시즌 개막(0라운드)에만 고를 수 있습니다':
      'Philosophy can only be chosen at season kickoff (round 0)',
    '운영 철학은 시즌 중 바꿀 수 없습니다 — 다음 시즌 개막에 다시 고를 수 있습니다':
      'Philosophy cannot change mid-season — choose again at next season kickoff',
    '알 수 없는 운영 철학입니다': 'Unknown philosophy',
    '🧭 운영 철학 성과급 미납 — 효과가 정지됐습니다': '🧭 Philosophy bonus unpaid — effect stopped',
    '🧭 운영 철학 효과 복구': '🧭 Philosophy effect restored',
    '운영 철학 성과급 지급 재개 — 효과 복구': 'Philosophy bonus payments resumed — effect restored',
    /* ── 명예의 전당 ↔ PvP (v249) ── */
    '⭐ 명예의 전당 올스타 11': '⭐ Hall of Fame All-Star 11',
    '명예의 전당 올스타 11': 'Hall of Fame All-Star 11',
    '올스타 11': 'All-Star 11',
    '⭐ 올스타 11 구단 코드 내보내기 (유저 대전)': '⭐ Export All-Star 11 club code (PvP)',
    '⭐ 올스타 11 구단 코드': '⭐ All-Star 11 club code',
    '우리 구단 레전드': 'Our club legend', '역대 올스타': 'All-time All-Star',
    '이번 시즌 도전 완료 — 다시 치를 수 있지만 보상은 30%만 지급됩니다.':
      'Challenge done this season — you can replay, but rewards pay only 30%.',
    '이번 시즌 첫 도전 — 승리하면 명성·기념 배지·보너스 자금이 지급됩니다.':
      'First challenge this season — win for reputation, a commemorative badge and bonus funds.',
    '올스타 11과 친선 경기': 'Friendly vs All-Star 11',
    '올스타 11과 친선 경기 (재도전)': 'Friendly vs All-Star 11 (rematch)',
    'PvP 모듈을 불러오지 못했습니다.': 'Could not load the PvP module.',
    '구단 코드를 만들지 못했습니다.': 'Could not create the club code.',
    '공유 링크': 'Share link', '짧은 코드': 'Short code',
    '링크 복사': 'Copy link', '코드 복사': 'Copy code',
    '올스타 11 공유 링크를 복사했습니다.': 'All-Star 11 share link copied.',
    '자동 복사가 막혔습니다 — 링크를 길게 눌러 복사하세요.':
      'Auto-copy was blocked — long-press the link to copy it.',
    /* ── 세이브 복구/광고/중단 복구 토스트 (v245/v247/v250) ── */
    '저장 데이터가 손상되어 직전 백업에서 복구했습니다':
      'Save data was corrupted and restored from the previous backup',
    '저장 데이터가 손상되어 새 구단으로 시작합니다 (손상 원본은 따로 보관됨)':
      'Save data was corrupted; starting a new club (the original is kept separately)',
    '광고를 불러올 수 없습니다.': 'Could not load the ad.',
    '지난 경기가 중단되어 기록되지 않았습니다 — 다시 치르면 됩니다':
      'Your last match was interrupted and not recorded — just play it again',
    'S매치 이용권 1장': '1 S-Match ticket', '광장 도전 1회': '1 plaza challenge',
    '승부처 부스트': 'Clutch boost', '스킵권 1장': '1 skip ticket',
    /* ── 경기 화면 잔여 (×4 패스 title 등) ── */
    '×4 배속 — 30일 감독 패스(3,900원 · 30일)': 'x4 speed — 30-day Director Pass (3,900 KRW · 30 days)',
    /* 번역기는 ' · ' 조각을 먼저 나누므로 title 조각도 따로 둔다 */
    '×4 배속 — 30일 감독 패스(3,900원': 'x4 speed — 30-day Director Pass (3,900 KRW',
    '30일)': '30 days)',
    '다음 +1%까지': 'To next +1%',
    '매우 좋음 — 경기에 뛴 선수만 컨디션이 줄고, 벤치에서 쉰 선수는 +20 회복합니다':
      'Excellent — only players who played lose condition; rested bench players recover +20'
  });
  (I.PATT['en'] = I.PATT['en'] || []).push(
    /* 시설 카드 조각 */
    [/^라운드당 ([\d,]+)$/, '{0}/round'],
    [/^([\d,]+) \(보유 ([\d,]+)\)$/, '{0} (have {1})'],
    [/^동시 공사는 1개만 가능합니다 — (.+) 공사 중$/, 'Only one build at a time — {0} under construction'],
    [/^홈 매치데이 -30% 남은 (\d+)경기$/, 'home matchday -30% for {0} more home games'],
    [/^유지비 시즌 ([\d,]+) → ([\d,]+)$/, 'Upkeep {0} to {1}/season'],
    [/^\(현재 (.+)\)$/, '(now {0})'],
    [/^🌍 나이 프리미엄 ×([\d.]+) — (.+)$/, '🌍 Age premium x{0} — {1}'],
    [/^🌍 나이 프리미엄 ×([\d.]+)$/, '🌍 Age premium x{0}'],
    [/^📊 잠재 (\d+) · 성장 여지 \+(\d+) · 적성 (.+)$/, '📊 Potential {0} · headroom +{1} · fit {2}'],
    [/^📊 잠재 (\d+) · 성장 여지 \+(\d+)$/, '📊 Potential {0} · headroom +{1}'],
    /* 운영 철학 동적 조각 */
    [/^승리당 ([\d,]+) 자동 지급\(시즌 상한 ([\d,]+)\)$/, 'Pays {0} per win automatically (season cap {1})'],
    [/^23세 이하 선발 출전 경기마다 ([\d,]+) 지급\(상한 ([\d,]+)\)$/,
      'Pays {0} per match with a U23 starter (cap {1})'],
    [/^베테랑\(30세\+\) 주급 \+([\d.]+)%$/, 'Veteran (30+) wages +{0}%'],
    [/^전 선수 주급 \+([\d.]+)% 고정 가산$/, 'All wages +{0}% flat'],
    [/^시즌 지출 규모 약 ([\d,]+)~([\d,]+) \(시즌이 지날수록 커짐\)$/,
      'Season spending about {0}~{1} (grows each season)'],
    [/^(.+) 운영 중$/, '{0} active'],
    [/^이번 시즌 지출 ([\d,]+) \/ 상한 ([\d,]+)$/, 'spent {0} this season / cap {1}'],
    [/^이번 시즌 지출 ([\d,]+)$/, 'spent {0} this season'],
    [/^⚠️ 미납으로 효과 정지$/, '⚠️ effect stopped (unpaid)'],
    [/^(.+)으로 이번 시즌 운영$/, 'Run this season with {0}'],
    [/^운영 철학 선택 — (.+)$/, 'Philosophy chosen — {0}'],
    [/^운영 철학 성과급 미납\(([\d,]+)\) — 효과 정지$/, 'Philosophy bonus unpaid ({0}) — effect stopped'],
    /* 명전/PvP 동적 조각 */
    [/^(\d+)명 우리 레전드 \+ (\d+)명 역대 올스타$/, '{0} of our legends + {1} all-time All-Stars'],
    [/^전력 ([\d,]+)$/, 'Power {0}'],
    [/^통산 (\d+)경기$/, '{0} matches total'],
    [/^(\d+)승$/, '{0} wins'],
    [/^기념 배지 (\d+)개$/, '{0} commemorative badges'],
    [/^명예의 전당 올스타 11\(우리 레전드 (\d+)명 포함\)을 유저 대전 코드로 내보냅니다\. 링크를 받은 친구는 이 올스타 팀과 바로 붙을 수 있습니다\.$/,
      'Exports the Hall of Fame All-Star 11 (including {0} of our legends) as a PvP code. Friends with the link can play this All-Star team right away.'],
    [/^코드 (\d+)자$/, 'code {0} chars'],
    [/^보상은 일반 유저 대전 규칙\(하루 5회\)을 따릅니다$/, 'rewards follow normal PvP rules (5/day)'],
    /* 중단 복구/스킵권 */
    [/^지난 경기가 중단되어 기록되지 않았습니다 — (.+) 반환$/,
      'Your last match was interrupted and not recorded — returned: {0}'],
    [/^스킵권 (\d+)장 — 누르면 광고로 스킵권 3장을 받는 안내가 열립니다\(하루 3회\)$/,
      '{0} skip tickets — tap for how to get 3 more via ads (3/day)'],
    [/^스킵권 (\d+)$/, 'Skip tickets {0}']
  );
})(typeof window !== 'undefined' ? window : this);
