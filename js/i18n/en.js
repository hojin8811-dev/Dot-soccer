/*! 꼬마일레븐 FC v108 — English core dictionary (hand-checked).
    Loaded after js/i18n/mt-en.js, so these win over machine translation. */
(function (global) {
  var I = (global.DS || {}).I18N;
  if (!I) { return; }
  I.merge('en', {
    '여름': 'Summer', '겨울': 'Winter', '봄': 'Spring', '가을': 'Autumn', '현재': 'Now', '최근': 'Recent', '이동': 'Open',
    /* ── tabs / top bar ── */
    '공식전': 'League', 'S매치': 'S-Match', '마이팀': 'My Team', '클럽': 'Club', '이적시장': 'Transfer',
    '금화': 'Gold', '팬': 'Fans', '가이드': 'Guide', '비서': 'Secretary',
    '소리 끄기': 'Mute', '소리 켜기': 'Sound on', '관리자': 'Admin', '상점': 'Shop', '구단주': 'Owner',
    '언어': 'Language', '언어 바꾸기': 'Change language',
    '언제든 바꿀 수 있습니다. 선택한 언어는 이 기기에 저장됩니다.': 'You can change it anytime. Your choice is kept on this device.',
    /* ── stats / labels ── */
    '시즌': 'Season', '순위': 'Rank', '승점': 'Pts', '승': 'W', '무': 'D', '패': 'L',
    '득점': 'GF', '실점': 'GA', '득실': 'GD', '경기': 'P', '전력': 'Power', '조직력': 'Chemistry',
    '체력': 'Stamina', '컨디션': 'Condition', '사기': 'Morale', '잠재': 'Potential', '나이': 'Age',
    '포지션': 'Position', '국적': 'Nationality', '발': 'Foot', '왼발': 'Left', '오른발': 'Right', '양발': 'Both',
    '등급': 'Tier', '동': 'Bronze', '은': 'Silver', '금': 'Gold', '레전드': 'Legend',
    '감독': 'Manager', '선수': 'Player', '선수단': 'Squad', '선발': 'Starting XI', '벤치': 'Bench',
    '포메이션': 'Formation', '전술': 'Tactics', '전술 덱': 'Tactic deck', '지시': 'Orders', '선수 교체': 'Substitute',
    '킥오프': 'Kick-off', '하프타임': 'Half-time', '종료': 'Full-time', '골': 'Goal', '도움': 'Assist',
    '홈': 'Home', '원정': 'Away', '경기장': 'Stadium', '관중': 'Crowd',
    '다음 경기': 'Next match', '순위표': 'Standings', '스카우팅': 'Scouting', '기록': 'Records',
    '유소년 아카데미': 'Youth academy', '유망주': 'Prospects', '명예의 전당': 'Hall of Fame',
    '구단 정보': 'Club info', '구단 꾸미기': 'Customize club', '구단명': 'Club name',
    '유니폼': 'Kit', '반바지': 'Shorts', '엠블럼': 'Emblem', '홈 유니폼': 'Home kit', '원정 유니폼': 'Away kit',
    '이름 없음': 'No name', '준비 중': 'Coming soon',
    /* ── common buttons ── */
    '확인': 'OK', '취소': 'Cancel', '닫기': 'Close', '저장': 'Save', '삭제': 'Delete',
    '다음': 'Next', '이전': 'Prev', '완료': 'Done', '열기': 'Open', '나중에': 'Later',
    '건너뛰기': 'Skip', '시작하기': 'Start', '전체': 'All', '없음': 'None',
    /* ── founding wizard ── */
    '창단식': 'Founding', '감독님': 'Coach',
    '감독님, 우리 구단을 창단합니다': 'Coach, let’s found our club',
    '“감독님, 먼저 우리 구단 이름과 유니폼부터 정하고 시작할까요?”': '“Coach, shall we start by naming the club and picking the kit?”',
    '구단명 · 유니폼 · 엠블럼이 그대로 저장됩니다': 'Club name, kit and emblem are saved as they are.',
    '이름은 [클럽 → 구단 꾸미기]에서 언제든 바꿀 수 있어요': 'You can rename anytime in [Club → Customize club].',
    '창단 완료': 'Found club', '나중에': 'Later',
    '기본 구단으로 시작합니다 · [클럽 → 구단 꾸미기]에서 언제든 바꿀 수 있어요': 'Starting with the default club · you can change it in [Club → Customize club].',
    '구단명은 2자 이상이어야 합니다.': 'Club name must be at least 2 characters.',
    '탭해서 공개': 'Tap to reveal', '드래프트 완료': 'Finish draft',
    '창단 드래프트 — 카드 다섯 장을 뒤집어 주세요': 'Founding draft — flip five cards',
    '5장 남았어요 · 뽑힌 선수는 입단 즉시 1군 명단에 이름을 올려요': '5 cards left · picked players join the first team right away',
    '무료 재추첨': 'Free re-roll', '다시 뽑기': 'Re-roll',
    '어느 나라 리그에서 시작할까요?': 'Which country’s league will you start in?',
    '“국기를 고르면 그 나라의 1·2부 리그와 선수 이름이 새로 만들어집니다. 나중에 새 게임에서 다시 고를 수 있어요.”': '“Pick a flag and that country’s two divisions and player names are created. You can choose again in a new game later.”',
    '1·2부 리그 39팀': '2 divisions · 39 clubs',
    '구단·선수 이름은 모두 창작이라 실존 팀·선수와 관계없습니다': 'All club and player names are fictional.',
    '한국으로 시작': 'Start in Korea',
    /* ── home / club ── */
    '나의 팀 · 전술': 'My team · Tactics', '통합 일정': 'Full schedule',
    '이적시장 · 스카우트': 'Transfer · Scout', '명예의 전당 · 기록': 'Hall of Fame · Records',
    '순위표 · 컵대회 · 일정 · 시즌 기록': 'Standings · Cup · Schedule · Season records',
    '구단 정보 · 순위표 · 일정': 'Club · Standings · Schedule',
    '경기 결과': 'Match result', '시즌 기록': 'Season records', '통산 전적': 'All-time record',
    '이번 시즌': 'This season', '지난 시즌': 'Last season', '최근 경기': 'Recent matches',
    'FA컵': 'FA Cup', '32강': 'Round of 32', '16강': 'Round of 16', '8강': 'Quarter-final',
    '4강': 'Semi-final', '결승': 'Final', '예정': 'Scheduled', '남음': 'left',
    '전반': 'First half', '후반': 'Second half', '점유율': 'Possession', '슈팅': 'Shots',
    '유효슈팅': 'On target', '패스': 'Passes', '파울': 'Fouls', '오프사이드': 'Offside',
    '코너킥': 'Corners', '경고': 'Yellow', '퇴장': 'Red', '평점': 'Rating', '배지': 'Badges',
    '이용권': 'Tickets', '연승': 'Win streak', '보너스': 'Bonus', '특별 경기': 'Special match',
    '가득 참': 'Full', '최상': 'Best', '회복할 필요 없음': 'No recovery needed',
    '회복': 'Recover', '훈련': 'Training', '연구소': 'Lab', '스킬트리': 'Skill tree',
    '선수 상세': 'Player detail', '방출': 'Release', '영입': 'Sign', '매각': 'Sell',
    '이적': 'Transfer', '계약': 'Contract', '연봉': 'Wage', '자금': 'Funds', '재정': 'Finance',
    '스폰서': 'Sponsor', '시설': 'Facilities', '홈구장': 'Home stadium', '팬 수': 'Fans',
    '목표': 'Goals', '보드진 목표': 'Board goals', '명성': 'Reputation', '각성': 'Awakening',
    '전술 카드': 'Tactic card', '패시브': 'Passive', '특기': 'Trait', '성향': 'Style', '시너지': 'Synergy',
    '월드컵': 'World Cup', '국가대표팀': 'National team', '대표팀': 'National team',
    '유저 대전': 'Online match', '광장': 'Plaza', '랭킹': 'Ranking', '도전장': 'Challenge'
  });
})(window);
