/*! 꼬마일레븐 FC v189 — 단계별 해금 · 해금 1컷 안내 · 뽑기 에이스 · 140초 배속 문구 (6개 언어)
   ※ index.html 에서 가장 마지막에 로드된다(v187-tags.js 뒤).
   ※ 키는 화면에 찍히는 한국어 원문 그대로. 본문 안 <b> 태그는 화면 번역기(tryMerged)가
      태그를 뗀 낱말 그대로 사전을 찾으므로 **태그 없는 원문**으로도 함께 등록한다. */
(function (global) {
  var I = (global.DS || {}).I18N;
  if (!I) { return; }
  var L = ['en', 'ja', 'zh-TW', 'vi', 'es', 'pt'];

  var FIX = {
    /* ── 잠금 배지 · 안내 토스트 ── */
    '{round} 개방': {
      en: 'Opens {round}', ja: '{round}で解放', 'zh-TW': '{round} 解鎖',
      vi: 'Mở {round}', es: 'Abre {round}', pt: 'Abre {round}'
    },
    '첫 경기를 마치면 개방': {
      en: 'Unlocks after your first match', ja: '初戦を終えると解放', 'zh-TW': '完成首場比賽後解鎖',
      vi: 'Mở sau trận đầu tiên', es: 'Se abre tras tu primer partido', pt: 'Abre após sua primeira partida'
    },
    '두 경기를 마치면 개방': {
      en: 'Unlocks after two matches', ja: '2試合を終えると解放', 'zh-TW': '完成兩場比賽後解鎖',
      vi: 'Mở sau hai trận đấu', es: 'Se abre tras dos partidos', pt: 'Abre após duas partidas'
    },
    '🔒 {name} — {round}에 열려요 ({when})': {
      en: '🔒 {name} — opens at {round} ({when})', ja: '🔒 {name} — {round}で解放 ({when})',
      'zh-TW': '🔒 {name} — {round} 解鎖（{when}）', vi: '🔒 {name} — mở ở {round} ({when})',
      es: '🔒 {name} — se abre en {round} ({when})', pt: '🔒 {name} — abre em {round} ({when})'
    },
    '{round}에 열려요 — {when}': {
      en: 'Opens at {round} — {when}', ja: '{round}で解放 — {when}', 'zh-TW': '{round} 解鎖 — {when}',
      vi: 'Mở ở {round} — {when}', es: 'Se abre en {round} — {when}', pt: 'Abre em {round} — {when}'
    },

    /* ── 해금 배너 · 토스트 · 컷 공통 ── */
    '2R 해금': {
      en: '2R Unlocked', ja: '2R解放', 'zh-TW': '2R 解鎖',
      vi: 'Mở khóa 2R', es: '2R desbloqueado', pt: '2R desbloqueado'
    },
    '3R 해금': {
      en: '3R Unlocked', ja: '3R解放', 'zh-TW': '3R 解鎖',
      vi: 'Mở khóa 3R', es: '3R desbloqueado', pt: '3R desbloqueado'
    },
    '이적시장 · 스카우팅 · 전술 덱 개방': {
      en: 'Transfer market · Scouting · Tactic deck open',
      ja: '移籍市場・スカウティング・戦術デッキ解放',
      'zh-TW': '轉會市場 · 球探 · 戰術牌組解鎖',
      vi: 'Chuyển nhượng · Tuyển trạch · Bộ bài chiến thuật',
      es: 'Mercado · Ojeo · Mazo táctico abiertos',
      pt: 'Mercado · Olheiros · Baralho tático abertos'
    },
    '클럽 · S매치 · 유소년 · 전체 기능 개방': {
      en: 'Club · S-Match · Youth · all features open',
      ja: 'クラブ・Sマッチ・ユース・全機能解放',
      'zh-TW': '俱樂部 · S對戰 · 青訓 · 全功能解鎖',
      vi: 'CLB · S-Match · Học viện · mở toàn bộ',
      es: 'Club · S-Match · Cantera · todo abierto',
      pt: 'Clube · S-Match · Base · tudo aberto'
    },
    '🎉 2R 해금 — 이적시장 · 스카우팅 · 전술 덱이 열렸습니다!': {
      en: '🎉 2R unlocked — transfer market, scouting and tactic deck are open!',
      ja: '🎉 2R解放 — 移籍市場・スカウティング・戦術デッキが開きました!',
      'zh-TW': '🎉 2R 解鎖 — 轉會市場、球探、戰術牌組已開放!',
      vi: '🎉 Mở khóa 2R — chuyển nhượng, tuyển trạch và bộ bài chiến thuật đã mở!',
      es: '🎉 2R desbloqueado: ¡mercado, ojeo y mazo táctico abiertos!',
      pt: '🎉 2R desbloqueado — mercado, olheiros e baralho tático abertos!'
    },
    '🎉 3R 해금 — 클럽 · S매치 · 유소년까지 모두 열렸습니다!': {
      en: '🎉 3R unlocked — club, S-Match and youth are all open!',
      ja: '🎉 3R解放 — クラブ・Sマッチ・ユースまで全部開きました!',
      'zh-TW': '🎉 3R 解鎖 — 俱樂部、S對戰、青訓全部開放!',
      vi: '🎉 Mở khóa 3R — CLB, S-Match và học viện đã mở hết!',
      es: '🎉 3R desbloqueado: ¡club, S-Match y cantera abiertos!',
      pt: '🎉 3R desbloqueado — clube, S-Match e base abertos!'
    },
    '🔓 모든 기능을 열었습니다': {
      en: '🔓 All features unlocked', ja: '🔓 全機能を解放しました', 'zh-TW': '🔓 已解鎖全部功能',
      vi: '🔓 Đã mở toàn bộ tính năng', es: '🔓 Todas las funciones desbloqueadas', pt: '🔓 Todos os recursos liberados'
    },
    '🔓 모두 열기 (단계 건너뛰기)': {
      en: '🔓 Unlock all (skip stages)', ja: '🔓 すべて解放（段階スキップ）', 'zh-TW': '🔓 全部解鎖（跳過階段）',
      vi: '🔓 Mở tất cả (bỏ qua giai đoạn)', es: '🔓 Abrir todo (saltar etapas)', pt: '🔓 Abrir tudo (pular etapas)'
    },
    '자세한 규칙은 [? 가이드]에서': {
      en: 'See [? Guide] for details', ja: '詳しいルールは[? ガイド]で', 'zh-TW': '詳細規則請看 [? 指南]',
      vi: 'Xem [? Hướng dẫn] để biết thêm', es: 'Más detalles en [? Guía]', pt: 'Mais detalhes em [? Guia]'
    },
    '비서 브리핑 완료 · 자세한 규칙은 [? 가이드]에서 볼 수 있어요': {
      en: 'Briefing complete · Full rules are in [? Guide]',
      ja: 'ブリーフィング完了・詳しいルールは[? ガイド]で見られます',
      'zh-TW': '簡報完成 · 詳細規則可在 [? 指南] 查看',
      vi: 'Xong phần hướng dẫn · Xem [? Hướng dẫn] để biết thêm',
      es: 'Informe completo · Más reglas en [? Guía]',
      pt: 'Briefing concluído · Regras completas em [? Guia]'
    },

    /* ── 1R 첫 브리핑 1컷 ── */
    '지금은 [마이팀]에서 선수만 확인하고, 바로 [공식전] → [킥오프]만 누르시면 됩니다! 더 자세한 규칙은 상단 [? 가이드]에 있어요.': {
      en: 'For now, just check your players in [My Team] and hit [Official Match] → [Kick Off]! More details are in [? Guide] at the top.',
      ja: '今は[マイチーム]で選手を確認して、[公式戦]→[キックオフ]を押すだけ！詳しいルールは上の[? ガイド]にあります。',
      'zh-TW': '現在只要在 [我的球隊] 確認球員，然後直接按 [官方賽] → [開球] 就好！更多規則在上方 [? 指南]。',
      vi: 'Hiện giờ chỉ cần xem cầu thủ ở [Đội của tôi] rồi bấm [Trận chính thức] → [Bắt đầu]! Quy tắc chi tiết nằm ở [? Hướng dẫn] phía trên.',
      es: 'Por ahora, revisa a tus jugadores en [Mi Equipo] y pulsa [Partido oficial] → [Saque inicial]. Más reglas en [? Guía] arriba.',
      pt: 'Por agora, confira seus jogadores em [Meu Time] e toque em [Partida oficial] → [Início]. Mais regras no [? Guia] acima.'
    },

    /* ── 2R 해금 1컷 ── */
    '🎉 2R 해금 — 이적시장 · 스카우팅 · 전술 덱': {
      en: '🎉 2R Unlocked — Transfer Market · Scouting · Tactic Deck',
      ja: '🎉 2R解放 — 移籍市場・スカウティング・戦術デッキ',
      'zh-TW': '🎉 2R 解鎖 — 轉會市場 · 球探 · 戰術牌組',
      vi: '🎉 Mở khóa 2R — Chuyển nhượng · Tuyển trạch · Bộ bài chiến thuật',
      es: '🎉 2R desbloqueado — Mercado · Ojeo · Mazo táctico',
      pt: '🎉 2R desbloqueado — Mercado · Olheiros · Baralho tático'
    },
    '감독님, 이적시장과 전술 덱이 열렸어요! 선수를 영입하거나 전술 카드를 세팅해 보세요.': {
      en: 'Boss, the transfer market and tactic deck are open! Try signing a player or setting up your tactic cards.',
      ja: '監督、移籍市場と戦術デッキが開きました！選手を獲得したり、戦術カードをセットしてみてください。',
      'zh-TW': '教練，轉會市場和戰術牌組已開放！試著簽下球員或設定戰術卡吧。',
      vi: 'Huấn luyện viên, thị trường chuyển nhượng và bộ bài chiến thuật đã mở! Hãy thử chiêu mộ cầu thủ hoặc cài thẻ chiến thuật.',
      es: '¡Entrenador, el mercado de fichajes y el mazo táctico están abiertos! Ficha a un jugador o configura tus cartas tácticas.',
      pt: 'Treinador, o mercado de transferências e o baralho tático abriram! Contrate um jogador ou monte suas cartas táticas.'
    },
    '좌측 이적시장 탭과 로비의 스카우팅 · 전술 덱 버튼이 열렸어요. 첫 경기에서 아쉬웠던 자리를 채워 보세요!': {
      en: 'The Transfer Market tab on the left and the Scouting · Tactic Deck buttons on the lobby are now open. Patch up the weak spots from your first match!',
      ja: '左の移籍市場タブとロビーのスカウティング・戦術デッキボタンが開きました。初戦で物足りなかった場所を補強しましょう！',
      'zh-TW': '左側的轉會市場分頁與大廳的球探 · 戰術牌組按鈕已開放。補強首場比賽不足的位置吧！',
      vi: 'Thẻ Chuyển nhượng bên trái và nút Tuyển trạch · Bộ bài chiến thuật ở sảnh đã mở. Hãy bù vào vị trí còn thiếu sau trận đầu!',
      es: '¡La pestaña Mercado a la izquierda y los botones Ojeo · Mazo táctico del vestíbulo ya están abiertos! Refuerza lo que faltó en tu primer partido.',
      pt: 'A aba Mercado à esquerda e os botões Olheiros · Baralho tático do lobby abriram! Reforce o que faltou na primeira partida.'
    },

    /* ── 3R 해금 1컷 ── */
    '🎉 3R 해금 — 클럽 · S매치 · 유소년 전체 개방': {
      en: '🎉 3R Unlocked — Club · S-Match · Youth all open',
      ja: '🎉 3R解放 — クラブ・Sマッチ・ユース全部解放',
      'zh-TW': '🎉 3R 解鎖 — 俱樂部 · S對戰 · 青訓全部開放',
      vi: '🎉 Mở khóa 3R — CLB · S-Match · Học viện mở toàn bộ',
      es: '🎉 3R desbloqueado — Club · S-Match · Cantera todo abierto',
      pt: '🎉 3R desbloqueado — Clube · S-Match · Base tudo aberto'
    },
    '감독님, 클럽·유소년·S매치까지 모든 구단 기능이 열렸어요!': {
      en: 'Boss, every club feature is now open — Club, Youth and S-Match too!',
      ja: '監督、クラブ・ユース・Sマッチまで、すべてのクラブ機能が開きました！',
      'zh-TW': '教練，俱樂部、青訓、S對戰等所有球團功能都已開放！',
      vi: 'Huấn luyện viên, mọi tính năng CLB — CLB, học viện và S-Match — đã mở hết!',
      es: '¡Entrenador, todas las funciones del club están abiertas: Club, Cantera y S-Match!',
      pt: 'Treinador, todos os recursos do clube abriram — Clube, Base e S-Match!'
    },
    '좌측 클럽 · S매치 탭과 로비의 유소년 아카데미 · 명예의 전당까지 모두 열렸어요. 이제 구단을 마음껏 키워 보세요!': {
      en: 'The Club · S-Match tabs on the left and the Youth Academy · Hall of Fame on the lobby are all open. Build your club your way!',
      ja: '左のクラブ・Sマッチタブとロビーのユースアカデミー・殿堂まで全部開きました。さあ、クラブを存分に育てましょう！',
      'zh-TW': '左側的俱樂部 · S對戰分頁與大廳的青訓學院 · 名人堂全部開放。現在盡情培育你的球團吧！',
      vi: 'Thẻ CLB · S-Match bên trái và Học viện trẻ · Đại sảnh danh vọng ở sảnh đều đã mở. Giờ hãy thoải mái phát triển CLB!',
      es: '¡Las pestañas Club · S-Match y la Cantera · Salón de la Fama del vestíbulo ya están abiertos! Haz crecer tu club a tu manera.',
      pt: 'As abas Clube · S-Match à esquerda e a Academia de Base · Hall da Fama do lobby abriram! Agora desenvolva seu clube do seu jeito.'
    },

    /* ── 창단 뽑기 에이스 배지 ── */
    '✨ 에이스 발탁!': {
      en: '✨ Ace selected!', ja: '✨ エース選出!', 'zh-TW': '✨ 王牌入選!',
      vi: '✨ Chọn được át chủ bài!', es: '¡✨ Elegido como crack!', pt: '✨ Escolhido como craque!'
    },

    /* ── 백과사전 — 경기 시간 140초 · 배속 기억 ── */
    '[자동]을 켜 두면 다음 경기도 켜진 채 시작합니다. 배속 ×1/×2/×4 — ×1·×2 는 무료, ×4 는 30일 감독 패스에서 열립니다(×1에서 90분 = 140초). 직전 경기에서 고른 배속은 다음 경기에 기억됩니다(최초 ×2).': {
      en: 'With [Auto] on, the next match starts with it on too. Speed ×1/×2/×4 — ×1 and ×2 are free, ×4 comes with the 30-day Manager Pass (90 minutes at ×1 = 140 seconds). Your last speed choice is remembered for the next match (×2 first).',
      ja: '[自動]をオンにすると次の試合もオンのまま始まります。倍速 ×1/×2/×4 — ×1・×2は無料、×4は30日監督パスで解放（×1で90分＝140秒）。前の試合で選んだ倍速は次の試合にも記憶されます（最初は×2）。',
      'zh-TW': '開啟 [自動] 後，下一場也會保持開啟。倍速 ×1/×2/×4 — ×1、×2 免費，×4 由 30 天總教練通行證解鎖（×1 下 90 分鐘 = 140 秒）。上一場選擇的倍速會沿用到下一場（首次為 ×2）。',
      vi: 'Bật [Tự động] thì trận sau cũng bắt đầu với chế độ này. Tốc độ ×1/×2/×4 — ×1, ×2 miễn phí, ×4 mở bằng Gói HLV 30 ngày (90 phút ở ×1 = 140 giây). Tốc độ đã chọn ở trận trước được ghi nhớ cho trận sau (mặc định ×2).',
      es: 'Con [Auto] activado, el siguiente partido también empieza así. Velocidad ×1/×2/×4 — ×1 y ×2 gratis, ×4 con el Pase de mánager de 30 días (90 minutos a ×1 = 140 segundos). Se recuerda la velocidad del último partido (×2 al principio).',
      pt: 'Com [Automático] ligado, a próxima partida já começa assim. Velocidade ×1/×2/×4 — ×1 e ×2 grátis, ×4 com o Passe de Técnico de 30 dias (90 minutos em ×1 = 140 segundos). A velocidade escolhida na última partida é lembrada (×2 no início).'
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
