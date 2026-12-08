/*! 꼬마일레븐 FC v121 — en 사전(손번역).
    v120 에서 로마자 폴백으로 나오던 두 곳만 채운다:
      ① 구단 사무국 > 게임 초기화 확인 시트
      ② 첫 공식전 코치마크(4단계)
    문장에 <b> 태그가 들어 있는 것은 화면에 그대로 innerHTML 로 들어가는 문자열이라 키도 태그 포함이다. */
(function (global) {
  var I = (global.DS || {}).I18N;
  if (!I) { return; }
  I.merge('en', {
    /* ── ① 게임 초기화 확인 시트 ── */
    '게임 초기화': 'Reset Game',
    '정말 처음부터 다시 시작할까요?': 'Start over from the very beginning?',
    '지금 슬롯의 저장 데이터(구단·선수·시즌·금화)가 모두 사라지고 새 구단으로 시작합니다. 되돌릴 수 없습니다.':
      'Everything saved in this slot — club, players, season and gold — will be erased and you will start a brand-new club. This cannot be undone.',
    '초기화': 'Reset',

    /* ── ② 첫 공식전 코치마크 ── */
    '첫 공식전 가이드': 'First League Match Guide',
    '① 경기 흐름과 지시': '① Match flow and orders',
    '파랑 토큰이 우리 팀입니다. 점수 차에 따라 지시를 바꾸세요 — <b>리드하면 [수비]</b>, <b>비기거나 뒤지면 [총공세]</b>. 오른쪽 [지시 ›]에서 성향·압박·라인·공격 루트를 언제든 바꿀 수 있습니다.':
      'The blue tokens are your team. Change your orders as the score moves — <b>protect a lead with [Defend]</b>, <b>push when level or behind with [All-out]</b>. The [Orders ›] panel on the right changes mentality, pressing, line and attack route at any time.',
    '② 카드는 15~24초 승부처용': '② Cards are for the 15–24 second swings',
    '카드는 켜진 <b>8~26초(주로 16~24초)</b>만 폭발합니다. 그래서 <b>60분 이후 동점·열세</b>처럼 한 방이 필요한 순간에 아끼는 게 이득입니다. 리드 중이면 [파이브백 수비]로 시간을 끄세요.':
      'A card only fires during its <b>8–26 second window (mostly 16–24)</b>. So save it for the moment you need one big push — <b>level or behind after 60 minutes</b>. If you are ahead, run the clock down with [Five-back Defend].',
    '③ 체력 60% 아래면 교체': '③ Substitute below 60% stamina',
    '주전 체력이 <b>60% 아래</b>로 떨어지면 교체 후보입니다. 하프타임에는 수석코치 추천서가 체력 62%·후반 예상 55%를 기준으로 1:1 교체를 제안합니다 (최대 5명).':
      'Once a starter drops <b>below 60%</b>, he is a substitution candidate. At half-time the head coach sheet suggests one-for-one swaps using 62% stamina and a 55% second-half estimate (up to 5 players).',
    '④ 배속과 화면': '④ Speed and view',
    '×2·×3로 빠르게 돌리다가 <b>승부처에서 ×1로 내려</b> 지시·카드를 쓰세요. Ⅱ로 멈추고, [📺 중계]를 누르면 전술 전체가 보이는 전체뷰로 바뀝니다.':
      'Run at ×2 or ×3, then <b>drop to ×1 for the decisive moments</b> to use orders and cards. Ⅱ pauses, and [📺 Broadcast] switches to the full tactical view.',
    '이전': 'Back',
    '시작': 'Start'
  });
})(typeof window !== 'undefined' ? window : this);
