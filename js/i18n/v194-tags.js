/*! 꼬마일레븐 FC v194 — ⚙ QA 마감 패스(추천서 컨디션 하한 · 인원 합계 · 수입 내역 · 배속 안내) 문구 (6개 언어)
   ※ index.html 에서 v193-tags.js 뒤에 로드된다. 키는 화면에 찍히는 한국어 원문 그대로(치환자는 {n}·{a}·{b}·{c}·{d}·{k}·{p}). */
(function (global) {
  var I = (global.DS || {}).I18N;
  if (!I) { return; }
  var L = ['en', 'ja', 'zh-TW', 'vi', 'es', 'pt'];

  var FIX = {
    /* ── 결과서 득점·경고 팀 태그 ── */
    '우리 팀': {
      en: 'Us', ja: 'うち', 'zh-TW': '我隊',
      vi: 'Đội ta', es: 'Nosotros', pt: 'Nós'
    },

    /* ── 하프타임 추천서 — 컨디션 35 이하 후보 제외 ── */
    '벤치 후보 컨디션이 {n} 이하여서 넣지 않았습니다': {
      en: 'No substitution — bench candidates are at condition {n} or below',
      ja: 'ベンチ候補のコンディションが {n} 以下のため交代しません',
      'zh-TW': '替補體力都在 {n} 以下，因此不換人',
      vi: 'Không thay — dự bị đều có thể lực {n} trở xuống',
      es: 'Sin cambios — los suplentes están en condición {n} o menos',
      pt: 'Sem substituição — os reservas estão com condição {n} ou menos'
    },
    '컨디션 {n} 이하 선수를 투입하면 다음 경기까지 무너집니다 · 그대로 후반을 시작하거나 직접 교체에서 다른 선수를 고르세요': {
      en: 'Bringing on a player at condition {n} or below breaks him for the next match — start the second half as is, or pick another player in manual substitution',
      ja: 'コンディション {n} 以下の選手を入れると次の試合まで崩れます · そのまま後半を始めるか、直接交代で別の選手を選んでください',
      'zh-TW': '換上體力 {n} 以下的球員會讓他撐不到下一場 · 請直接開始下半場，或手動換人選其他球員',
      vi: 'Đưa vào cầu thủ có thể lực {n} trở xuống sẽ hỏng cả trận sau — hãy bắt đầu hiệp hai hoặc chọn cầu thủ khác khi thay người',
      es: 'Poner a un jugador con condición {n} o menos lo rompe para el próximo partido — empieza la segunda parte o elige otro en el cambio manual',
      pt: 'Colocar um jogador com condição {n} ou menos o quebra para a próxima partida — comece o segundo tempo ou escolha outro na substituição manual'
    },

    /* ── 교체창 인원 합계(교체 아웃 포함) ── */
    '필드 {a}명 + 교체 가능 {b}명 + 교체 아웃 {c}명 = {d}명': {
      en: 'on pitch {a} + available {b} + subbed out {c} = {d}',
      ja: 'フィールド {a}人 + 交代可 {b}人 + 交代アウト {c}人 = {d}人',
      'zh-TW': '場上 {a}人 + 可換 {b}人 + 已換下 {c}人 = {d}人',
      vi: 'trên sân {a} + có thể vào {b} + đã ra {c} = {d}',
      es: 'en campo {a} + disponibles {b} + sustituidos {c} = {d}',
      pt: 'em campo {a} + disponíveis {b} + substituídos {c} = {d}'
    },

    /* ── 결과서 수입 내역(실제 입금액 기준) ── */
    '기본 수입': {
      en: 'Base income', ja: '基本収入', 'zh-TW': '基本收入',
      vi: 'Thu nhập cơ bản', es: 'Ingreso base', pt: 'Receita base'
    },
    '매치데이 수익': {
      en: 'Matchday', ja: 'マッチデー収入', 'zh-TW': '比賽日收入',
      vi: 'Doanh thu ngày thi đấu', es: 'Ingresos de partido', pt: 'Receita de jogo'
    },
    '스폰서 수당': {
      en: 'Sponsor bonus', ja: 'スポンサー手当', 'zh-TW': '贊助商獎金',
      vi: 'Thưởng nhà tài trợ', es: 'Prima de patrocinador', pt: 'Bônus de patrocínio'
    },
    '수입 합계': {
      en: 'Total income', ja: '収入合計', 'zh-TW': '收入合計',
      vi: 'Tổng thu nhập', es: 'Ingreso total', pt: 'Receita total'
    },
    '×{k} 반영': {
      en: '×{k} applied', ja: '×{k} 反映', 'zh-TW': '已套用 ×{k}',
      vi: 'đã áp dụng ×{k}', es: 'aplicado ×{k}', pt: 'aplicado ×{k}'
    },
    '팬 보너스 +{p}%': {
      en: 'fan bonus +{p}%', ja: 'ファンボーナス +{p}%', 'zh-TW': '球迷加成 +{p}%',
      vi: 'thưởng cổ động viên +{p}%', es: 'bono de afición +{p}%', pt: 'bônus de torcida +{p}%'
    },

    /* ── ×4 배속 잠금 안내(내부 테스트 문구 → 게임 문구) ── */
    '구단 상점은 정식 오픈과 함께 열립니다 — 그때까지 배속 ×1·×2로 경기를 진행해 주세요': {
      en: 'The club shop opens with the official launch — until then, play at ×1 or ×2 speed',
      ja: 'クラブショップは正式オープンとともに開きます — それまでは倍速 ×1・×2で試合を進めてください',
      'zh-TW': '俱樂部商店將隨正式開放開啟 — 在那之前請以 ×1、×2 速度進行比賽',
      vi: 'Cửa hàng câu lạc bộ sẽ mở cùng bản chính thức — đến lúc đó hãy chơi ở tốc độ ×1·×2',
      es: 'La tienda del club abre con el lanzamiento oficial — hasta entonces juega a velocidad ×1·×2',
      pt: 'A loja do clube abre com o lançamento oficial — até lá jogue em velocidade ×1·×2'
    }
  };

  for (var l = 0; l < L.length; l++) {
    var lang = L[l], d = I.DICT[lang] || (I.DICT[lang] = {});
    for (var k in FIX) {
      if (FIX.hasOwnProperty(k)) { d[k] = FIX[k][lang] || FIX[k].en; }
    }
  }
  if (I.resetIndex) { I.resetIndex(); }
})(window);
