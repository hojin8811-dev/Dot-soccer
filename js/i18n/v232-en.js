/*! 꼬마일레븐 FC v232 — 영어(en) 로마자 잔재 정리.
   v229~v231에서 새로 생긴 문구(스폰서 알림·개인정보 링크·컵 안내·주급 설명·광고 회복)가
   EN 사전에 없어 로마자로 떨어지던 것을 손번역으로 채운다. 캔버스 명패(롤·세부 스탯 약자)와
   캔버스 라벨(벽·압박·오프사이드 등)도 여기서 옮긴다 — match.js가 그릴 때 v180Txt()로 찾는다.
   이름 음역 규칙: 성은 관용 표기(Kim·Lee·Park…), 이름은 음절 단위(i18n.js SURNAME_RM/RM 표).
   ※ index.html에서 마지막 사전 뒤에 로드된다. 키는 화면에 찍히는 한국어 원문 그대로. */
(function (global) {
  var I = (global.DS || {}).I18N;
  if (!I) { return; }
  I.merge('en', {
    /* ── v229~v231 신규 문구 ── */
    '스폰서 계약 없음 — 새 계약 선택': 'No sponsor deal — pick a new one',
    '개인정보처리방침': 'Privacy Policy',
    '로그': 'Log',
    '32강은 1부 상위 16 + 2부 상위 16(우리 구단 포함)입니다.': 'The round of 32 is the top 16 of Div 1 + top 16 of Div 2 (including your club).',
    '무승부는 승부차기로 승자를 가립니다. 라운드 통과마다 상금·팬이 지급됩니다.': 'Draws are settled by penalties. Prize money and fans are paid for every round you survive.',
    '무승부는 승부차기로 승자를 가립니다. 라운드 통과마다 상금': 'Draws are settled by penalties. Prize money',
    '팬이 지급됩니다.': 'and fans are paid each round.',
    '컵 경기는 리그 라운드를 소모하지 않습니다.': 'Cup ties do not use up a league round.',
    '이번 시즌 리그 한 라운드 수입(경기 수당 + 시설 보너스 + 중계권 + 홈 매치데이 + 스폰서) 대비 1군 주급 총액의 비율입니다. 승·무·패와 홈·원정 6가지를 평균해 계산합니다. 70%부터 상단 바에 표시되고, 100%를 넘으면 라운드마다 적자입니다.':
      'Your first-team wage bill as a share of one league round of income this season (match fee + facility bonus + broadcast + home matchday + sponsor). It averages all six cases — win/draw/loss, home and away. It shows in the top bar from 70%, and above 100% you lose money every round.',
    '팀 컨디션 회복 — 광고를 끝까지 보면 팀 컨디션 +7': 'Team condition recovery — watch the ad to the end for +7 team condition',
    /* ── 부팅 가드(index.html) ── */
    '잠시 불러오지 못했어요': 'Could not load for a moment',
    '일시적인 네트워크 오류로 게임 파일 일부를 받지 못했습니다.': 'A temporary network error stopped some game files from loading.',
    '자동으로 한 번 더 시도합니다 — 그대로 안 되면 아래 버튼을 눌러 주세요.': 'We will retry once automatically — if it still fails, tap the button below.',
    '다시 불러오기': 'Reload',
    /* ── 캔버스 명패 롤 약자 ── */
    '포처': 'Poacher', '폴스9': 'False 9', '타겟맨': 'Target man', '인버티드': 'Inverted',
    '박투박': 'Box-to-box', '레지스타': 'Regista', '메짤라': 'Mezzala', '볼플레잉': 'Ball-playing',
    '인버티드FB': 'Inverted FB', '윙백': 'Wing-back', '스위퍼': 'Sweeper',
    /* ── 캔버스 라벨 ── */
    '벽': 'Wall', '압박 ×2': 'Press ×2', '터치라인': 'Touchline', '타깃': 'Target',
    '오프사이드 라인': 'Offside line', '오프사이드 트랩 · 일자 하이 라인': 'Offside trap · flat high line',
    '고립': 'Isolated',
    '파이널 서드': 'Final third', '박스 진입 노리기': 'Work it into the box'
  });
  (I.PATT['en'] = I.PATT['en'] || []).push(
    [/^(\d+)건$/, '{0} items'],
    /* 캔버스 명패 세부 스탯 약자+수치 (속72 → SPD 72) */
    [/^속(\d+)$/, 'SPD {0}'], [/^체(\d+)$/, 'PHY {0}'], [/^결(\d+)$/, 'FIN {0}'],
    [/^패(\d+)$/, 'PAS {0}'], [/^드(\d+)$/, 'DRB {0}'], [/^크(\d+)$/, 'CRO {0}'],
    [/^수(\d+)$/, 'DEF {0}'], [/^반(\d+)$/, 'REF {0}'], [/^핸(\d+)$/, 'HAN {0}'],
    [/^공(\d+)$/, 'AER {0}'], [/^위(\d+)$/, 'POS {0}'], [/^킥(\d+)$/, 'KCK {0}'],
    [/^일(\d+)$/, '1v1 {0}'],
    [/^봉쇄 대상 (.+)$/, 'Marked: {0}']
  );
})(typeof window !== 'undefined' ? window : this);
