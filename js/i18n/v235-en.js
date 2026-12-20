/*! 꼬마일레븐 FC v235 — 시설 갈래 선택형 MVP(훈련장·스카우트실) 영어 문구.
   index.html에서 마지막 사전 뒤에 로드된다. 키는 화면에 찍히는 한국어 원문 그대로. */
(function (global) {
  var I = (global.DS || {}).I18N;
  if (!I) { return; }
  I.merge('en', {
    '훈련장': 'Training Ground', '스카우트실': 'Scout Office',
    '기초': 'Basic', '확장': 'Expanded', '특화': 'Specialized',
    '피지컬 특화': 'Physical Focus', '기술 특화': 'Technique Focus', '전술 특화': 'Tactics Focus',
    '국내망': 'Domestic Network', '해외망': 'Overseas Network', '데이터 분석': 'Data Analysis',
    '기초 효과 — 특훈 +32% · 포메이션 숙련도 배율 (현행 유지)':
      'Base effect — special training +32%, formation mastery multiplier (unchanged)',
    '기초 효과 — 없음 (신설 시설이라 확장부터 선택)':
      'Base effect — none (new facility; choices start at expansion)',
    '성장 분배 스피드·파워 비중 상승 · 경기 후 컨디션 소모 -1':
      'Growth shifts to speed/power; post-match condition cost -1',
    '테크닉 성장 비중 하락': 'Technique growth share drops',
    '테크닉·통솔 성장 비중 상승 · 특훈 EXP +10%':
      'Growth shifts to technique/leadership; special-training EXP +10%',
    '경기 후 컨디션 소모 +1 (훈련 강도)': 'Post-match condition cost +1 (training intensity)',
    '포메이션 숙련도 획득 ×1.5 · 자리 적성 페널티 25% 완화':
      'Formation mastery XP x1.5; position-fit penalty eased 25%',
    '개인 경기 EXP -5%': 'Individual match EXP -5%',
    '이적 매물 8→10명 · 매물 갱신 비용 -30%':
      'Transfer listings 8 to 10; refresh cost -30%',
    '특급·레전드 매물 등장률 하락': 'Elite/legend listings appear less often',
    '특급 매물 등장 상승 · 매물 카드에 나이 프리미엄 표시':
      'More elite listings; age premium shown on listing cards',
    '매물 갱신 비용 +50%': 'Listing refresh cost +50%',
    '매물 숨은 정보(잠재·성장 여지·적성) 공개 · 오디션 후보 잠재 공개':
      'Reveals hidden listing info (potential, headroom, fit) and audition potential',
    '유지비 1.5배 · 이적 매물 8→7명': 'Upkeep x1.5; transfer listings 8 to 7',
    '시설 유지비': 'Facility upkeep',
    '갈래 선택': 'Choose a branch', '갈래 변경': 'Change branch',
    '확장하기': 'Expand', '특화하기': 'Specialize', '갈래 바꾸기': 'Change branch',
    '확장 착공': 'Start expansion', '갈래 변경 착공': 'Start branch change', '특화 착공': 'Start specialization',
    '현재': 'Current',
    '아직 갈래를 고르지 않았습니다': 'No branch chosen yet',
    '확장 공사 2라운드 동안 갈래 효과는 멈춥니다. 고른 갈래는 이번 시즌 바꿀 수 없습니다.':
      'Branch effects pause during the 2-round build. The branch cannot change this season.',
    '갈래 변경 공사 3라운드 동안 갈래 효과는 멈춥니다. 비용은 확장 비용의 50%입니다.':
      'Branch effects pause during the 3-round rebuild. Cost is 50% of expansion.',
    '갈래는 시즌 중 바꿀 수 없습니다. 시즌 개막 전(0라운드)에 변경할 수 있습니다.':
      'Branches cannot change mid-season. Change before kickoff of a new season (round 0).',
    '동시 공사는 1개 시설만 가능합니다.': 'Only one facility can be under construction at a time.'
  });
  (I.PATT['en'] = I.PATT['en'] || []).push(
    [/^유지비 시즌 ([\d,]+) · 라운드당 ([\d,]+)$/, 'Upkeep {0}/season · {1}/round'],
    [/^유지비 시즌 ([\d,]+)$/, 'Upkeep {0}/season'],
    [/^🏗 공사 중 — 남은 (\d+)라운드 \(공사 중 갈래 효과 정지\)$/, '🏗 Under construction — {0} rounds left (branch effect paused)'],
    [/^🏗 공사 중 (\d+)R$/, '🏗 Building {0}R'],
    [/^⚠ 유지비 미납 — 갈래 효과 정지 중 \(라운드 정산 때 납부되면 복구\)$/,
      '⚠ Upkeep unpaid — branch effect stopped (restores when paid at round settlement)'],
    [/^(.+) 적용 중$/, '{0} active'],
    [/^시설 유지비 ([\d,]+)원 미납 — 갈래 효과 정지$/, 'Facility upkeep {0} unpaid — branch effect stopped']
  );
})(typeof window !== 'undefined' ? window : this);
