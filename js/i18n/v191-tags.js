/*! 꼬마일레븐 FC v191 — 로비 구단 정보판(상대 스카우트·오늘 경기 미션·미니 순위표) · 통폐합 건물 · 짧은 미니버튼 (6개 언어)
   ※ index.html 에서 v189-tags.js 뒤(match.js·game.js 앞)에 로드된다.
   ※ 키는 화면에 찍히는 한국어 원문 그대로. <b> 태그가 섞인 문장은 태그 없는 원문으로도 함께 등록한다. */
(function (global) {
  var I = (global.DS || {}).I18N;
  if (!I) { return; }
  var L = ['en', 'ja', 'zh-TW', 'vi', 'es', 'pt'];

  var FIX = {
    /* ── 통폐합 건물 (v114 허브) ── */
    '영입 · 스카우트': {
      en: 'Transfers · Scouts', ja: '獲得・スカウト', 'zh-TW': '引援 · 球探',
      vi: 'Chiêu mộ · Tuyển trạch', es: 'Fichajes · Ojeadores', pt: 'Contratações · Olheiros'
    },
    '영입 매물 · 밀당 협상 · 스카우트 파견': {
      en: 'Listings · Negotiation · Scout dispatch', ja: '獲得候補・駆け引き交渉・スカウト派遣',
      'zh-TW': '引援名單 · 議價談判 · 派遣球探', vi: 'Danh sách · Đàm phán · Cử tuyển trạch',
      es: 'Listados · Negociación · Enviar ojeadores', pt: 'Listados · Negociação · Enviar olheiros'
    },
    '라커룸 시너지 · 구단 꾸미기 · 스폰서 · 구장 프레스티지 · 보유 스킨 장착': {
      en: 'Locker synergy · Club look · Sponsors · Stadium prestige · Equip skins',
      ja: 'ロッカーシナジー・クラブ装飾・スポンサー・スタジアム威信・保有スキン装着',
      'zh-TW': '更衣室默契 · 球團裝飾 · 贊助商 · 球場威望 · 裝備已擁有造型',
      vi: 'Cộng hưởng phòng thay đồ · Trang trí CLB · Nhà tài trợ · Uy tín sân · Gắn skin đã có',
      es: 'Sinergia de vestuario · Personalizar club · Patrocinadores · Prestigio del estadio · Equipar skins',
      pt: 'Sinergia do vestiário · Personalizar clube · Patrocinadores · Prestígio do estádio · Equipar skins'
    },

    /* ── 로비 하단 미니버튼 (짧은 라벨) ── */
    '광고 회복 +{n} ({a}/{m})': {
      en: 'Ad heal +{n} ({a}/{m})', ja: '広告回復 +{n} ({a}/{m})', 'zh-TW': '廣告恢復 +{n} ({a}/{m})',
      vi: 'Hồi qua QC +{n} ({a}/{m})', es: 'Cura anuncio +{n} ({a}/{m})', pt: 'Cura anúncio +{n} ({a}/{m})'
    },

    /* ── 로비 우측 구단 정보판 ── */
    '다음 상대 스카우트': {
      en: 'Next opponent scout', ja: '次の対戦相手スカウト', 'zh-TW': '下一對手球探',
      vi: 'Trinh sát đối thủ kế', es: 'Ojeo del próximo rival', pt: 'Olheiro do próximo rival'
    },
    '오늘 경기 미션': {
      en: "Today's match mission", ja: '今日の試合ミッション', 'zh-TW': '今日比賽任務',
      vi: 'Nhiệm vụ trận hôm nay', es: 'Misión del partido de hoy', pt: 'Missão da partida de hoje'
    },
    '경계: {pos} {name} (OVR {ovr}) · 주 루트 {lane}': {
      en: 'Watch: {pos} {name} (OVR {ovr}) · Main route {lane}',
      ja: '要注意: {pos} {name} (OVR {ovr}) · 主ルート {lane}',
      'zh-TW': '警戒：{pos} {name}（OVR {ovr}）· 主路線 {lane}',
      vi: 'Cảnh giác: {pos} {name} (OVR {ovr}) · Hướng chính {lane}',
      es: 'Atención: {pos} {name} (OVR {ovr}) · Ruta principal {lane}',
      pt: 'Atenção: {pos} {name} (OVR {ovr}) · Rota principal {lane}'
    },
    '약점: {tip}': {
      en: 'Weakness: {tip}', ja: '弱点: {tip}', 'zh-TW': '弱點：{tip}',
      vi: 'Điểm yếu: {tip}', es: 'Debilidad: {tip}', pt: 'Fraqueza: {tip}'
    },
    '상대 약점({p})을 먼저 찌르세요': {
      en: 'Attack their weakness ({p}) first', ja: '相手の弱点（{p}）を先に突きましょう',
      'zh-TW': '先攻擊對手弱點（{p}）', vi: 'Hãy đánh vào điểm yếu ({p}) trước',
      es: 'Ataca primero su debilidad ({p})', pt: 'Atace primeiro a fraqueza ({p})'
    },
    '상대 포메이션 {f}': {
      en: 'Opponent formation {f}', ja: '相手フォーメーション {f}', 'zh-TW': '對手陣型 {f}',
      vi: 'Đội hình đối thủ {f}', es: 'Formación rival {f}', pt: 'Formação adversária {f}'
    },
    '상대 분석 · 전술 보기': {
      en: 'Opponent analysis · tactics', ja: '相手分析・戦術を見る', 'zh-TW': '對手分析 · 查看戰術',
      vi: 'Phân tích đối thủ · xem chiến thuật', es: 'Análisis rival · táctica', pt: 'Análise do rival · tática'
    },
    '전체 순위표 보기': {
      en: 'View full standings', ja: '全順位表を見る', 'zh-TW': '查看完整排名表',
      vi: 'Xem bảng xếp hạng đầy đủ', es: 'Ver tabla completa', pt: 'Ver tabela completa'
    },
    '{d} 순위': {
      en: '{d} standings', ja: '{d}順位', 'zh-TW': '{d} 排名',
      vi: 'BXH {d}', es: 'Clasificación {d}', pt: 'Classificação {d}'
    },
    '달성 시 모멘텀': {
      en: 'Momentum on clear', ja: '達成時モメンタム', 'zh-TW': '達成時氣勢',
      vi: 'Tinh thần khi đạt', es: 'Momentum al lograrlo', pt: 'Momentum ao cumprir'
    },
    '시즌이 끝났습니다 — 새 시즌 대진을 준비합니다': {
      en: 'Season over — preparing the new season fixtures',
      ja: 'シーズン終了 — 新シーズンの日程を準備中',
      'zh-TW': '賽季結束 — 正在準備新賽季賽程',
      vi: 'Mùa kết thúc — đang chuẩn bị lịch mùa mới',
      es: 'Temporada terminada — preparando el calendario',
      pt: 'Temporada encerrada — preparando o calendário'
    },
    '새 시즌을 시작하면 배정됩니다': {
      en: 'Assigned when the new season starts', ja: '新シーズン開始時に割り当て',
      'zh-TW': '新賽季開始時分配', vi: 'Được giao khi mùa mới bắt đầu',
      es: 'Se asigna al empezar la nueva temporada', pt: 'Definida ao iniciar a nova temporada'
    },

    /* ── 해금 1컷 문구 (v191 — 유소년 아카데미가 이적시장으로 이동) ── */
    '좌측 이적시장 탭과 로비의 상대 스카우트 · 전술 덱이 열렸어요. 첫 경기에서 아쉬웠던 자리를 채워 보세요!': {
      en: 'The Transfer Market tab and the lobby’s Next opponent scout · Tactic deck are now open. Fill the gaps from your first match!',
      ja: '左の移籍市場タブとロビーの対戦相手スカウト・戦術デッキが開きました。初戦で惜しかった穴を埋めましょう！',
      'zh-TW': '左側轉會市場分頁與大廳的下一對手球探 · 戰術牌組已開放。補強首戰不足的位置吧！',
      vi: 'Thẻ Chuyển nhượng và Trinh sát đối thủ · Bộ bài chiến thuật ở sảnh đã mở. Hãy lấp đầy chỗ yếu sau trận đầu!',
      es: 'La pestaña Mercado de fichajes y el Ojeo del próximo rival · Mazo táctico del vestíbulo ya están abiertos. ¡Refuerza lo que falló en tu primer partido!',
      pt: 'A aba Mercado de transferências e o Olheiro do próximo rival · Baralho tático do lobby abriram. Reforce o que faltou na estreia!'
    },
    '좌측 클럽 · S매치 탭과 이적시장의 유소년 아카데미까지 모두 열렸어요. 이제 구단을 마음껏 키워 보세요!': {
      en: 'The Club · S-Match tabs and the Youth Academy in the Transfer Market are all open. Build your club your way!',
      ja: '左のクラブ・Sマッチタブと移籍市場のユースアカデミーまで全部開きました。さあ、クラブを存分に育てましょう！',
      'zh-TW': '左側的俱樂部 · S對戰分頁與轉會市場的青訓學院全部開放。現在盡情培育你的球團吧！',
      vi: 'Thẻ CLB · S-Match và Học viện trẻ trong Chuyển nhượng đều đã mở. Giờ hãy thoải mái phát triển CLB!',
      es: '¡Las pestañas Club · S-Match y la Cantera en el Mercado ya están abiertos! Haz crecer tu club a tu manera.',
      pt: 'As abas Clube · S-Match e a Academia de Base no Mercado abriram! Agora desenvolva seu clube do seu jeito.'
    }
  };

  /* ── 병합 ── */
  for (var l = 0; l < L.length; l++) {
    var lang = L[l], d = I.DICT[lang] || (I.DICT[lang] = {});
    for (var k in FIX) {
      if (FIX.hasOwnProperty(k)) { d[k] = FIX[k][lang] || FIX[k].en; }
    }
  }
  if (I.resetIndex) { I.resetIndex(); }
})(window);
