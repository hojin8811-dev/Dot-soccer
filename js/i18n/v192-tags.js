/*! 꼬마일레븐 FC v192 — 사운드 설정 팝업 · 상대 스카우트 카드 · 폼 제거 뒤 다듬은 문구 (6개 언어)
   ※ index.html 에서 v191-tags.js 뒤에 로드된다. 키는 화면에 찍히는 한국어 원문 그대로. */
(function (global) {
  var I = (global.DS || {}).I18N;
  if (!I) { return; }
  var L = ['en', 'ja', 'zh-TW', 'vi', 'es', 'pt'];

  var FIX = {
    /* ── 사운드 설정 팝업 ── */
    '사운드 설정': {
      en: 'Sound settings', ja: 'サウンド設定', 'zh-TW': '音效設定',
      vi: 'Cài đặt âm thanh', es: 'Ajustes de sonido', pt: 'Configurações de som'
    },
    '전체 음소거': {
      en: 'Mute all', ja: 'すべてミュート', 'zh-TW': '全部靜音',
      vi: 'Tắt tiếng tất cả', es: 'Silenciar todo', pt: 'Silenciar tudo'
    },
    '음소거됨': {
      en: 'Muted', ja: 'ミュート中', 'zh-TW': '已靜音',
      vi: 'Đang tắt tiếng', es: 'Silenciado', pt: 'Silenciado'
    },
    '소리 켜짐': {
      en: 'Sound on', ja: 'サウンド ON', 'zh-TW': '音效開啟',
      vi: 'Đang bật âm', es: 'Sonido activado', pt: 'Som ligado'
    },
    '배경음악': {
      en: 'Background music', ja: 'BGM', 'zh-TW': '背景音樂',
      vi: 'Nhạc nền', es: 'Música de fondo', pt: 'Música de fundo'
    },
    '로비·경기 음악': {
      en: 'Lobby & match music', ja: 'ロビー・試合の音楽', 'zh-TW': '大廳與比賽音樂',
      vi: 'Nhạc sảnh & trận đấu', es: 'Música de lobby y partido', pt: 'Música do lobby e partida'
    },
    '경기 효과음': {
      en: 'Match SFX', ja: '試合効果音', 'zh-TW': '比賽音效',
      vi: 'Hiệu ứng trận đấu', es: 'Efectos del partido', pt: 'Efeitos da partida'
    },
    '휘슬·킥·골·관중': {
      en: 'Whistle · kick · goal · crowd', ja: 'ホイッスル・キック・ゴール・歓声',
      'zh-TW': '哨聲·踢球·進球·觀眾', vi: 'Còi · sút · bàn · khán giả',
      es: 'Silbato · disparo · gol · grada', pt: 'Apito · chute · gol · torcida'
    },
    '터치음': {
      en: 'Touch sounds', ja: 'タッチ音', 'zh-TW': '觸控音',
      vi: 'Âm chạm', es: 'Sonidos táctiles', pt: 'Sons de toque'
    },
    '버튼·탭·모달 클릭': {
      en: 'Button · tab · modal clicks', ja: 'ボタン・タブ・モーダル',
      'zh-TW': '按鈕·分頁·彈窗點擊', vi: 'Nhấn nút · thẻ · hộp thoại',
      es: 'Clic en botones · pestañas · ventanas', pt: 'Clique em botões · abas · modais'
    },
    '설정은 이 기기에 자동 저장됩니다': {
      en: 'Saved automatically on this device', ja: '設定はこの端末に自動保存されます',
      'zh-TW': '設定會自動儲存在此裝置', vi: 'Tự động lưu trên thiết bị này',
      es: 'Se guarda automáticamente en este dispositivo', pt: 'Salvo automaticamente neste dispositivo'
    },
    '볼륨': {
      en: 'Volume', ja: '音量', 'zh-TW': '音量', vi: 'Âm lượng', es: 'Volumen', pt: 'Volume'
    },

    /* ── 로비 상대 스카우트 카드 ── */
    '에이스': {
      en: 'Ace', ja: 'エース', 'zh-TW': '王牌', vi: 'Trụ cột', es: 'Crack', pt: 'Craque'
    },
    '약점': {
      en: 'Weakness', ja: '弱点', 'zh-TW': '弱點', vi: 'Điểm yếu', es: 'Debilidad', pt: 'Fraqueza'
    },
    '추천': {
      en: 'Tip', ja: 'おすすめ', 'zh-TW': '建議', vi: 'Gợi ý', es: 'Recomendación', pt: 'Dica'
    },
    '약점: {w} 취약': {
      en: 'Weakness: {w} vulnerable', ja: '弱点: {w}が弱い', 'zh-TW': '弱點：{w}較弱',
      vi: 'Điểm yếu: yếu ở {w}', es: 'Debilidad: {w} débil', pt: 'Fraqueza: {w} fraco'
    },
    '추천: {tip}': {
      en: 'Tip: {tip}', ja: 'おすすめ: {tip}', 'zh-TW': '建議：{tip}',
      vi: 'Gợi ý: {tip}', es: 'Recomendación: {tip}', pt: 'Dica: {tip}'
    },
    '측면': { en: 'flanks', ja: 'サイド', 'zh-TW': '邊路', vi: 'cánh', es: 'bandas', pt: 'laterais' },
    '중앙': { en: 'center', ja: '中央', 'zh-TW': '中路', vi: 'trung lộ', es: 'centro', pt: 'meio' },
    '뒷공간': { en: 'space behind', ja: '裏のスペース', 'zh-TW': '身後空間', vi: 'khoảng trống sau', es: 'espalda', pt: 'espaço nas costas' },
    '세트피스': { en: 'set pieces', ja: 'セットプレー', 'zh-TW': '定位球', vi: 'bóng chết', es: 'balón parado', pt: 'bola parada' },

    /* 전술 상성 추천 문구(로비 스카우트 카드) — 기존 자동 번역보다 짧고 또렷하게 */
    '상대 측면이 얇다 — 윙백 2대1 크로스': {
      en: 'Flanks exposed — overlap for 2v1 crosses', ja: '相手サイドが薄い — ウイングバックの2対1クロス',
      'zh-TW': '對手邊路較薄 — 翼衛2打1傳中', vi: 'Cánh đối thủ mỏng — hậu vệ biên phối hợp 2 đánh 1 tạt bóng',
      es: 'Bandas rivales expuestas — 2 contra 1 para centrar', pt: 'Laterais rivais expostos — 2 contra 1 para cruzar'
    },
    '상대 라인 뒤가 열렸다 — 뒷공간 침투': {
      en: 'Space behind the line — run into the gaps', ja: '相手ライン裏が開いている — 裏へ飛び出す',
      'zh-TW': '對手防線身後有空檔 — 插入身後空間', vi: 'Sau lưng hàng thủ đối phương có khoảng trống — xâm nhập phía sau',
      es: 'Espacio a la espalda — ataca el hueco', pt: 'Espaço nas costas — infiltre atrás'
    },
    '상대 빌드업 차단 — 두 줄 블록': {
      en: 'Stop their build-up — two-line block', ja: '相手のビルドアップを遮断 — 二列ブロック',
      'zh-TW': '切斷對手組織 — 兩線封鎖', vi: 'Chặn lối phát triển bóng — khối hai tuyến',
      es: 'Corta su salida — bloque de dos líneas', pt: 'Corte a construção — bloco de duas linhas'
    },
    '내려서다 한 방 — 역습': {
      en: 'Sit deep, hit on the break', ja: '引いて一発 — カウンター',
      'zh-TW': '退守一擊 — 反擊', vi: 'Lùi sâu rồi tung đòn — phản công',
      es: 'Aguanta y golpea al contraataque', pt: 'Recue e ataque em contra-ataque'
    },
    '중앙 하프스페이스로 침투': {
      en: 'Attack the central half-spaces', ja: '中央のハーフスペースへ侵入',
      'zh-TW': '切入中路半空間', vi: 'Xâm nhập nửa không gian trung lộ',
      es: 'Ataca los pasillos interiores', pt: 'Infiltre pelos meios-espaços centrais'
    },
    '5백 두 줄로 측면 봉쇄 후 역습': {
      en: 'Five-back double line, then counter', ja: '5バック二列でサイド封鎖後に反撃',
      'zh-TW': '五後衛兩線封鎖邊路後反擊', vi: 'Năm hậu vệ hai tuyến bịt cánh rồi phản công',
      es: 'Línea de cinco y contraataque', pt: 'Linha de cinco e contra-ataque'
    },
    '공을 내주고 세트피스·역습 승부': {
      en: 'Yield the ball, win it on set pieces or counters', ja: 'ボールを譲りセットプレー・カウンターで勝負',
      'zh-TW': '讓出球權，靠定位球·反擊決勝', vi: 'Nhường bóng, thắng bằng bóng chết hoặc phản công',
      es: 'Cede el balón y busca balón parado o contraataque', pt: 'Ceda a bola e aposte em bola parada ou contra-ataque'
    },
    '측면 대신 안쪽 컷인': {
      en: 'Cut inside instead of crossing', ja: 'サイドではなく内側へカットイン',
      'zh-TW': '不走邊路，改內切', vi: 'Cắt vào trong thay vì ra biên',
      es: 'Corta hacia dentro en vez de banda', pt: 'Corte para dentro em vez da ponta'
    },
    '중앙 대신 반대편 전환': {
      en: 'Switch sides instead of forcing the center', ja: '中央ではなく逆サイドへ展開',
      'zh-TW': '不走中路，改轉移另一側', vi: 'Đổi cánh thay vì đâm vào trung lộ',
      es: 'Cambia de banda en vez de forzar el centro', pt: 'Mude de lado em vez de forçar o meio'
    },
    '라인 내리기': { en: 'Drop the line', ja: 'ラインを下げる', 'zh-TW': '後撤防線', vi: 'Hạ thấp hàng thủ', es: 'Bajar la línea', pt: 'Recuar a linha' },
    '라인 유지': { en: 'Hold the line', ja: 'ラインを維持', 'zh-TW': '保持防線', vi: 'Giữ hàng thủ', es: 'Mantener la línea', pt: 'Manter a linha' },
    '라인 올리기': { en: 'Push the line up', ja: 'ラインを上げる', 'zh-TW': '前壓防線', vi: 'Dâng hàng thủ', es: 'Subir la línea', pt: 'Adiantar a linha' },
    '압박 낮게': { en: 'Low press', ja: '低いプレス', 'zh-TW': '低位壓迫', vi: 'Ép thấp', es: 'Presión baja', pt: 'Pressão baixa' },
    '압박 보통': { en: 'Medium press', ja: '中ぐらいのプレス', 'zh-TW': '中位壓迫', vi: 'Ép vừa', es: 'Presión media', pt: 'Pressão média' },
    '전방 압박': { en: 'High press', ja: 'ハイプレス', 'zh-TW': '高位壓迫', vi: 'Ép sân tầm cao', es: 'Presión alta', pt: 'Pressão alta' },

    /* 핵심 스탯 이름 */
    '스피드': { en: 'Speed', ja: 'スピード', 'zh-TW': '速度', vi: 'Tốc độ', es: 'Velocidad', pt: 'Velocidade' },
    '체력·몸싸움': { en: 'Stamina & strength', ja: '体力・フィジカル', 'zh-TW': '體力·對抗', vi: 'Thể lực & tranh chấp', es: 'Resistencia y fuerza', pt: 'Físico e força' },
    '결정력': { en: 'Finishing', ja: '決定力', 'zh-TW': '終結力', vi: 'Dứt điểm', es: 'Definición', pt: 'Finalização' },
    '패스·시야': { en: 'Passing & vision', ja: 'パス・視野', 'zh-TW': '傳球·視野', vi: 'Chuyền & nhãn quan', es: 'Pase y visión', pt: 'Passe e visão' },
    '드리블': { en: 'Dribbling', ja: 'ドリブル', 'zh-TW': '盤帶', vi: 'Rê bóng', es: 'Regate', pt: 'Drible' },
    '크로스': { en: 'Crossing', ja: 'クロス', 'zh-TW': '傳中', vi: 'Tạt bóng', es: 'Centros', pt: 'Cruzamento' },
    '수비·태클': { en: 'Defending & tackling', ja: '守備・タックル', 'zh-TW': '防守·攔截', vi: 'Phòng ngự & tắc bóng', es: 'Defensa y entradas', pt: 'Defesa e desarme' },

    /* 폼 제거 뒤 다듬은 문구 */
    '같은 능력치라도 팀 전력차(OVR)가 확률을 조금씩 밀고 당깁니다.': {
      en: 'Even with equal stats, the team power gap (OVR) nudges the odds.',
      ja: '同じ能力値でもチーム戦力差（OVR）が確率を少し押し引きします。',
      'zh-TW': '即使能力值相同，球隊戰力差（OVR）也會稍微影響機率。',
      vi: 'Dù chỉ số ngang nhau, chênh lệch sức mạnh đội (OVR) vẫn đẩy xác suất lên xuống.',
      es: 'Aunque las estadísticas sean iguales, la diferencia de poder (OVR) inclina un poco las probabilidades.',
      pt: 'Mesmo com atributos iguais, a diferença de força (OVR) inclina um pouco as probabilidades.'
    },
    '선발 평균이 게이트를 정한다': {
      en: 'Starter average sets the gate', ja: '先発平均がゲートを決める',
      'zh-TW': '先發平均決定門檻', vi: 'Trung bình đội hình chính định ngưỡng',
      es: 'La media titular marca el umbral', pt: 'A média dos titulares define o limite'
    },
    '팀 컨디션 = 선발 11명 평균 — 킥오프 게이트·xG가 이 값을 따릅니다. 벤치 선수를 개인 회복해도 선발 평균은 그대로입니다. 컨디션 30 미만이면 출전할 수 없고, 55 아래면 주의 · 70 이상이면 최상입니다.': {
      en: 'Team condition = average of the starting 11 — kickoff gate and xG follow it. Healing a bench player does not change the starter average. Below 30 you cannot play; below 55 is caution; 70+ is excellent.',
      ja: 'チームコンディション = 先発11人の平均 — キックオフゲートとxGがこの値に従います。ベンチ選手を個別回復しても先発平均は変わりません。30未満は出場不可、55未満は注意、70以上は絶好調です。',
      'zh-TW': '球隊體能 = 先發11人平均 — 開球門檻與xG皆依此值。個別恢復替補不影響先發平均。低於30無法出賽，低於55需注意，70以上為最佳。',
      vi: 'Thể lực đội = trung bình 11 người đá chính — ngưỡng bắt đầu và xG theo giá trị này. Hồi phục riêng cầu thủ dự bị không đổi trung bình đội chính. Dưới 30 không thể ra sân; dưới 55 cần lưu ý; từ 70 trở lên là rất tốt.',
      es: 'Condición del equipo = media de los 11 titulares — el umbral de inicio y el xG siguen este valor. Recuperar a un suplente no cambia la media titular. Menos de 30 no se puede jugar; menos de 55 es atención; 70 o más es excelente.',
      pt: 'Condição do time = média dos 11 titulares — o limite de início e o xG seguem este valor. Recuperar um reserva não muda a média titular. Abaixo de 30 não pode jogar; abaixo de 55 é atenção; 70 ou mais é excelente.'
    },
    '빠른 진행은 90분을 실제 경기 엔진으로 즉시 돌립니다 — 골·평점·결과서·승점이 정상 경기와 똑같이 남습니다.': {
      en: 'Quick sim runs 90 minutes through the real match engine — goals, ratings, report and points stay exactly as in a normal match.',
      ja: 'クイック進行は90分を実際の試合エンジンで即時計算します — ゴール・評価・結果・勝ち点は通常試合と同じです。',
      'zh-TW': '快速進行會用實際比賽引擎即時跑完90分鐘 — 進球·評分·結果·積分都和正常比賽相同。',
      vi: 'Tiến nhanh chạy 90 phút bằng engine trận đấu thật — bàn thắng, điểm số, báo cáo và điểm giải y hệt trận bình thường.',
      es: 'El avance rápido simula 90 minutos con el motor real — goles, notas, informe y puntos quedan igual que en un partido normal.',
      pt: 'O avanço rápido roda 90 minutos no motor real — gols, notas, relatório e pontos ficam iguais aos de uma partida normal.'
    },
    '승리하면 명성 +3 · 팬 +120 과 숙적전 보상을 받습니다.': {
      en: 'Win for reputation +3, fans +120 and the rivalry reward.',
      ja: '勝利で名声 +3・ファン +120と宿敵戦報酬を獲得します。',
      'zh-TW': '勝利可獲得名聲 +3·球迷 +120 與宿敵戰獎勵。',
      vi: 'Thắng nhận danh tiếng +3, CĐV +120 và thưởng đại chiến.',
      es: 'Ganar da reputación +3, aficionados +120 y la recompensa de rivalidad.',
      pt: 'Vencer dá reputação +3, torcedores +120 e a recompensa de rivalidade.'
    },
    '대표팀 활약 완료': {
      en: 'National team duty complete', ja: '代表チームでの活躍完了', 'zh-TW': '國家隊活動完成',
      vi: 'Hoàn tất nhiệm vụ đội tuyển', es: 'Actuación con la selección completada', pt: 'Atuação pela seleção concluída'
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
