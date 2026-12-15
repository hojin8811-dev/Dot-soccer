/*! 꼬마일레븐 FC v179 — 영어(en) 사전(손번역).
   4사이클 QA(`downloads/qa-cycle4/QA-report-v178.md`) P2-1: 영어 모드에서 **시즌 결산 시트가
   통째로 로마자**였다(`Sijeun 1 Gyeolsan` · `2Boo Choi Jong 20Wi` · `Seunggyeok Peulreiopeu 3~6Wi ·
   4Kang → Gyeolseung` · `Sunwi Bosang` · `Myung Sung` · `Deukjeomwang Boneoseu` · `Teuropi` · `Gwanwang` …).
   v178 ⑥ 은 QA 6장의 헤더·홈 문구만 덮었고, 결산 시트는 문장을 조립해 그리는 구간이라 사전을
   하나도 거치지 않았다. 이 파일이 결산 시트(계정·순위·플레이오프·시상식 링크·FA컵·U-18·보드진·
   시즌 보상·재정)에 실제로 찍히는 문장과 숫자 조각을 한 자리에 모아 옮긴다.

   ※ 번역은 en 사전에만 넣어도 다른 언어(ja·zh-TW·vi·es·pt)가 같은 키를 못 찾으면
      `IA.lookup` 이 en 값을 그대로 쓴다 — 로마자보다 영어가 낫다(로마자 폴백 차단).
   ※ 기계번역 사전(mtx-*)의 오역도 여기서 덮어쓴다: 잔류→residual · 달성→attainment · 미달→not enough. */
(function (global) {
  var I = (global.DS || {}).I18N;
  if (!I) { return; }
  I.merge("en", {
    /* ── ① 기계번역 오역 바로잡기(결산·보드진 목표) ───────────────────── */
    "잔류": "Stayed up",
    "승격": "Promoted",
    "강등": "Relegated",
    "달성": "Achieved",
    "미달": "Missed",
    "트로피": "Trophies",
    "경기당": "per match",
    "중계권": "TV rights",
    "리그 상금": "League prize",
    "우승 🏆": "Champions 🏆",
    "32강 진출": "Reached R32",
    "결산": "Review",

    /* ── ② 시즌 결산 — 머리말·본문 ──────────────────────────────────── */
    "시즌 결산": "Season review",
    "결산 화면": "Review view",
    "같은 시점 기준": "same point in time",
    "재정 결산": "Finances",
    "시즌 종료 잔액": "Balance at season end",
    "마지막 라운드 주급 차감 뒤": "after last-round wages",
    "마지막 라운드 순수익": "Last round net",
    "경기 수입 − 주급": "match income − wages",
    "현재 잔액": "Current balance",
    "이벤트·후원 반영": "events & sponsors included",
    "새 시즌 지급 예정": "Due at the start of next season",
    "승격 보너스": "Promotion bonus",
    "1부 승격 · 새 시즌 시작에 지급": "Div 1 promotion · paid at the start of next season",
    "시상식 보너스": "Awards bonus",
    "수상 · 새 시즌 시작에 지급": "awards · paid at the start of next season",
    "2부 준우승": "Div 2 runner-up",
    "2위 · 소액 · 새 시즌에 지급": "2nd · small · paid next season",
    "리그 상금 · 보드진 · U-18": "league prize · board · U-18",

    /* 순위·플레이오프 */
    "승격 플레이오프": "Promotion playoff",
    "3~6위": "#3–6",
    "4강 → 결승": "SF → Final",
    "승격 PO 우승": "Playoff winner",
    "1부 승격 3팀": "Promoted to Div 1 · 3 teams",
    "2부 강등 3팀": "Relegated to Div 2 · 3 teams",
    "PO 4강": "PO SF",
    "PO 결승": "PO Final",
    "PO 준결승": "PO SF",
    "4강": "SF",
    "결승": "Final",
    "결승 진출": "Final",

    /* 시상식 링크 */
    "시즌 시상식": "Season awards",
    "MVP · 득점왕 · 도움왕 · 베스트 11 · 트로피": "MVP · Top scorer · Top assists · Best XI · Trophies",
    "수상자 · 트로피": "Winners · trophies",
    "1단계 시상식 화면에서 다시 볼 수 있습니다": "You can replay it from the stage 1 awards screen",

    /* FA컵 */
    "1·2부 32강 · 단판": "Div 1 & 2 · R32 · single leg",
    "내 선수 최고 순위 — 득점 —위 · 도움 —위 · 베스트11 경쟁 0명":
      "No ranking yet — scoring #— · assists #— · Best XI race 0 players",
    "우리 구단": "Our club",
    "단판": "Single leg",
    "에서 탈락": " — eliminated",

    /* U-18 아카데미 리그 */
    "2군 · 시즌 순위 보상": "Reserves · league position reward",
    "U-18 리그 기록이 없습니다.": "No U-18 league record yet.",
    "우리 U-18": "Our U-18",
    "경기 없음": "No matches",
    "보상 없음": "No reward",
    "유망주를 2군 출전으로 올리면 시즌 순위 보상을 받습니다.": "Send a prospect to the reserves to earn league position rewards.",
    "최종 순위": "Final position",
    "순위 보상": "Position reward",
    "없음 (4위 이하)": "None (4th or lower)",
    "지급 완료": "Paid",
    "새 시즌 시작 시 지급": "Paid at the start of next season",
    "새 시즌 시작 때 지급": "Paid at the start of next season",
    "득점왕 보너스": "Top scorer bonus",
    "U-18 득점왕": "U-18 top scorer",
    "다른 구단": "another club",
    "각성 코어": "Awakening core",
    "전술 조각": "Tactic shards",

    /* 보드진 목표 */
    "보드진 목표": "Board goals",
    "달성 시 새 시즌에 지급": "Paid at the start of next season when achieved",
    "보드진": "Board",

    /* 시즌 보상 */
    "시즌 보상": "Season rewards",
    "2위 · 소액 상금": "2nd · small prize",
    "FA컵 준우승": "FA Cup runner-up",
    "결승 패배 · 이미 입금": "Final loss · already paid",
    "리그": "League",
    "20팀 · 38라운드": "20 teams · 38 rounds",

    /* 시상식 1단계 — 결산에서 이어지는 화면 */
    "구단 결산 보기": "Club season review",
    "내 선수 최고 순위 — 득점": "Our best finish — scoring",
    "베스트11 경쟁 0명. 시즌 시상식에서 수상하면 보너스를 받습니다.": "No player in the Best XI race. Awards at the ceremony pay a bonus.",
    "베스트11 경쟁": "Best XI race",
    "시즌 MVP": "Season MVP",
    "우리 구단 {n}관왕": "Our club · {n} awards",
    "개인 수상": "Individual awards",
    "이번 시즌 트로피": "Trophies this season",
    "아쉽게도 이번 시즌에는 트로피를 들지 못했습니다. 다음 시즌을 노려 보세요.": "No trophy this season. Aim for the next one.",
    "수상 보너스 {m} · 팬 {f} — 새 시즌 시작에 입금": "Award bonus {m} · fans {f} — paid at the start of next season",
    "1부 리그 승격": "Promoted to Div 1",
    "더 높은 무대로": "A bigger stage",
    "다음 시즌 1부": "Div 1 next season",

    /* ── ③ 유소년 졸업 안내(문구-동작 일치, v179 P2-2) ─────────────────── */
    "졸업 결정 기록": "Graduation record",
    "아직 졸업 기록이 없습니다.": "No graduations yet.",
    "만 21세 졸업 — 시즌 시작에 2군 잔류/방출 중 하나를 직접 고릅니다. 방출은 이적료 없이 자리를 비우고 새 유소년(은 등급 이상)을 받습니다.":
      "Graduation at 21 — at the start of the season you choose to keep him in the reserves or to release him. A release frees the place with no fee and brings in a new prospect (silver or better).",
    "아래 액션 줄의 [중도 방출]은 졸업과 별개 동작입니다 — 이적료 없이 명단에서 빠집니다.":
      "[Early release] in the action row is a separate action — he leaves the squad with no fee.",
    "졸업 결정하기": "Decide graduation",

    /* ── ④ 협상 시트 CTA(고정 바로 옮긴 버튼) ─────────────────────────── */
    "도장 찍고 영입 확정": "Sign — confirm transfer",
    "도장 찍고 선임 확정": "Sign — confirm appointment",
    "이 가격으로 도장": "Sign at this price",
    "한 번 더 밀기": "Push once more",
    "영입 제안": "Make an offer",
    "이적시장으로": "Back to market",
    "방출 예정": "Releasing",
    "바꾸기": "Change"
  });

  /* 숫자·이름이 끼는 조각 — 사전만으로는 못 잡는 것들 */
  (I.PATT.en = I.PATT.en || []).push(
    /* 시즌 결산 제목·순위 */
    [/^시즌 (\d+) 결산$/, 'Season {0} Review'],
    [/^(\d+)부 최종 (\d+)위$/, 'Div {0} final · #{1}'],
    [/^(\d+)부 우승 (.+)$/, 'Div {0} champions · {1}'],
    [/^(\d+)부 (\d+)강$/, 'Div {0} · R{1}'],
    [/^(\d+)부 → (\d+)부$/, 'Div {0} → Div {1}'],
    [/^(\d+)위$/, '#{0}'],
    [/^(\d+)~(\d+)위$/, '#{0}–{1}'],
    [/^(\d+)강$/, 'R{0}'],
    [/^(\d+)강에서 탈락$/, 'Out in R{0}'],
    [/^(\d+)강 ([\d]+) ?: ?([\d]+) 승$/, 'R{0} · won {1}:{2}'],
    [/^(\d+)강 ([\d]+) ?: ?([\d]+) 패$/, 'R{0} · lost {1}:{2}'],
    [/^승점 (\d+)$/, '{0} pts'],
    [/^(\d+)관왕$/, '{0} awards'],
    [/^(\d+)위 우승 🏆$/, 'Champions 🏆'],
    [/^(\d+)위 우승$/, 'Champions'],
    [/^(\d+)위 상위권$/, '#{0} · top of the table'],
    [/^우승 (.+)$/, 'Champions · {1}'],
    [/^(.+)에서 탈락 · 우승 (.+)$/, 'Out in {0} · champions {1}'],
    /* 경기·기록 조각 */
    [/^(\d+)경기 (\d+)승 (\d+)무 (\d+)패$/, '{0}P {1}W {2}D {3}L'],
    [/^(\d+)골$/, '{0} goals'],
    [/^(\d+)도움$/, '{0} assists'],
    [/^명성 \+(\d+)$/, 'Fame +{0}'],
    [/^각성 코어 \+(\d+)$/, 'Awakening core +{0}'],
    [/^전술 조각 \+(\d+)$/, 'Tactic shards +{0}'],
    [/^평점 ([\d.]+)$/, 'Rating {0}'],
    [/^(\d+)점$/, '{0} pts'],
    [/^(.+?) (\d+)골$/, '{0} {1} goals'],
    [/^(.+?) (\d+)도움$/, '{0} {1} assists'],
    /* 시상식 링크·베스트11 경쟁 줄 */
    [/^내 선수 최고 순위 — 득점 (.+?)위 · 도움 (.+?)위 · 베스트11 경쟁 (\d+)명/, 'Our best finish — scoring #{0} · assists #{1} · Best XI race {2} players'],
    /* 리그 순위표 조각 */
    [/^(\d+)부$/, 'Div {0}']
  );
})(typeof window !== 'undefined' ? window : this);
