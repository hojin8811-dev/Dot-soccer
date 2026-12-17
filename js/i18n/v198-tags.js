/*! 꼬마일레븐 FC v198 — 화면 문구 다국어 보강 (en·ja·zh-TW·vi·es·pt)
   ※ index.html 에서 v197-tags.js 뒤에 로드된다. 키는 화면에 찍히는 한국어 원문 그대로(치환자 {n}).
   ※ 대상: ① 하프타임 추천서의 새 안내(나가는 선수보다 컨디션 낮은 벤치 금지)
           ② '지친' 기준 하나(45)를 화면에 적는 문구 ③ S매치 보상 표기(1:0 기준 · 이용권)
           ④ 결과서 MOM EXP 태그 ⑤ 상대 카드 '전술' 라벨 */
(function (global) {
  var I = (global.DS || {}).I18N;
  if (!I) { return; }
  var L = ['en', 'ja', 'zh-TW', 'vi', 'es', 'pt'];

  var FIX = {
    /* ── ① 하프타임 추천서 ── */
    '나가는 선수보다 컨디션이 낮은 벤치는 추천하지 않습니다': {
      en: "We don't recommend a bench player with lower condition than the one going off",
      ja: '交代する選手よりコンディションの低いベンチは推薦しません',
      'zh-TW': '不推薦狀態低於被換下球員的替補',
      vi: 'Không gợi ý cầu thủ dự bị có thể lực thấp hơn người bị thay',
      es: 'No recomendamos un suplente con menos condición que el que sale',
      pt: 'Não recomendamos um reserva com condição menor que o que sai'
    },
    '지친 선수를 바꿔도 다음 경기까지 무너집니다 · 그대로 후반을 시작하거나 직접 교체에서 다른 선수를 고르세요': {
      en: 'Swapping in a tired player hurts you until the next match · start the second half as is, or pick another player in manual subs',
      ja: '疲れた選手を入れても次の試合まで崩れます · このまま後半を始めるか、手動交代で別の選手を選んでください',
      'zh-TW': '換上疲勞球員會影響到下一場 · 請直接開始下半場，或在手動換人中選其他球員',
      vi: 'Đưa cầu thủ mệt vào sẽ ảnh hưởng tới trận sau · hãy bắt đầu hiệp hai hoặc chọn cầu thủ khác khi thay người thủ công',
      es: 'Meter a un jugador cansado te perjudica hasta el próximo partido · empieza la segunda parte o elige otro en el cambio manual',
      pt: 'Colocar um jogador cansado prejudica até a próxima partida · comece o segundo tempo ou escolha outro na substituição manual'
    },
    '지친 선수를 투입하면 다음 경기까지 무너집니다 · 그대로 후반을 시작하거나 직접 교체에서 다른 선수를 고르세요': {
      en: 'Bringing on a tired player hurts you until the next match · start the second half as is, or pick another player in manual subs',
      ja: '疲れた選手を入れると次の試合まで崩れます · このまま後半を始めるか、手動交代で別の選手を選んでください',
      'zh-TW': '換上疲勞球員會影響到下一場 · 請直接開始下半場，或在手動換人中選其他球員',
      vi: 'Đưa cầu thủ mệt vào sẽ ảnh hưởng tới trận sau · hãy bắt đầu hiệp hai hoặc chọn cầu thủ khác khi thay người thủ công',
      es: 'Meter a un jugador cansado te perjudica hasta el próximo partido · empieza la segunda parte o elige otro en el cambio manual',
      pt: 'Colocar um jogador cansado prejudica até a próxima partida · comece o segundo tempo ou escolha outro na substituição manual'
    },
    '벤치 후보 컨디션이 {n} 이하여서 넣지 않았습니다': {
      en: 'No switch — the bench options are at {n} condition or below',
      ja: 'ベンチ候補のコンディションが{n}以下なので入れていません',
      'zh-TW': '替補狀態在{n}以下，因此未安排',
      vi: 'Không thay — dự bị có thể lực từ {n} trở xuống',
      es: 'Sin cambio — los suplentes están en {n} de condición o menos',
      pt: 'Sem troca — os reservas estão em {n} de condição ou menos'
    },
    /* ── ② 지친 기준 ── */
    '컨디션 {n} 이하 선발이 있습니다 — 원클릭 최적 로테이션': {
      en: 'Starters at {n} condition or below — one-tap best rotation',
      ja: 'コンディション{n}以下の先発がいます — ワンタップ最適ローテーション',
      'zh-TW': '有狀態{n}以下的首發 — 一鍵最佳輪換',
      vi: 'Có cầu thủ đá chính từ {n} thể lực trở xuống — luân chuyển tối ưu một chạm',
      es: 'Titulares en {n} de condición o menos — rotación óptima en un toque',
      pt: 'Titulares em {n} de condição ou menos — rotação ótima em um toque'
    },
    '지친 기준 {n}': {
      en: 'Tired: {n} or below', ja: '疲労基準 {n}', 'zh-TW': '疲勞基準 {n}',
      vi: 'Ngưỡng mệt {n}', es: 'Cansado: {n} o menos', pt: 'Cansado: {n} ou menos'
    },
    /* ── ③ S매치 보상 표기 ── */
    '(1:0 승리 기준 · 득점·스폰서 보너스 별도 · 이용권 {n})': {
      en: '(1:0 win basis · goals and sponsor bonuses extra · ticket {n})',
      ja: '(1:0 勝利基準 · 得点・スポンサーは別途 · 利用券 {n})',
      'zh-TW': '(以1:0獲勝為基準 · 進球與贊助商另計 · 門票 {n})',
      vi: '(mốc thắng 1:0 · bàn thắng và nhà tài trợ tính riêng · vé {n})',
      es: '(base 1:0 · goles y patrocinador aparte · entrada {n})',
      pt: '(base 1:0 · gols e patrocinador à parte · ingresso {n})'
    },
    '전력대별 4단계 · 승리 시 기본 {n} (1:0 기준)': {
      en: '4 tiers by strength · base {n} on a win (1:0)',
      ja: '戦力帯4段階 · 勝利時基本 {n} (1:0基準)',
      'zh-TW': '依戰力4階段 · 獲勝基本 {n} (1:0基準)',
      vi: '4 bậc theo lực lượng · cơ bản {n} khi thắng (1:0)',
      es: '4 niveles por fuerza · base {n} al ganar (1:0)',
      pt: '4 níveis por força · base {n} na vitória (1:0)'
    },
    /* ── ④ 결과서 MOM ── */
    'MOM +30%': { en: 'MOM +30%', ja: 'MOM +30%', 'zh-TW': 'MOM +30%', vi: 'MOM +30%', es: 'MOM +30%', pt: 'MOM +30%' },
    /* ── ⑤ 상대 카드 전술 라벨 ── */
    '전술 스타일': { en: 'style', ja: '戦術スタイル', 'zh-TW': '戰術風格', vi: 'phong cách', es: 'estilo', pt: 'estilo' }
  };

  for (var k in FIX) {
    if (!FIX.hasOwnProperty(k)) { continue; }
    for (var i = 0; i < L.length; i++) {
      var lang = L[i];
      if (FIX[k][lang] == null) { continue; }
      var one = {};
      one[k] = FIX[k][lang];
      I.merge(lang, one);
    }
  }
})(typeof window !== 'undefined' ? window : this);
