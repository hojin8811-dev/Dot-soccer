/*! 꼬마일레븐 FC v205 — 마이팀 커스텀 전술 카드(전술·지시 칸) 문구 6개 언어 손번역
   ※ index.html 에서 마지막 사전(v204-tags.js) 뒤에 로드된다. 키는 화면에 찍히는 한국어 원문 그대로.
   v204까지 이 카드의 라벨은 T() 없이 DOM 자동번역(기계번역)에만 기대고 있어 축구 용어가 아닌 말이 나왔다:
     ja '選手費逆襲'(선수비 역습) · '空のカーン'(빈 칸) · '出版物の強さの前方出版物'(전방압박)
     vi 'báo chí cao'(하이프레스) · 'Tích hợp công cụ phù hợp'(경기 엔진 연동)
     en 'Lateral deployment proportion'(측면 전개 비중) · 'defensive line height' · 'blank space'
     es/pt 'Proporção de implantação lateral' · 'prensa alta'
   그리고 en 'Lateral deployment proportion' · es 'Proporción de despliegue lateral' ·
   pt 'Instruções táticas personalizadas' 는 62px 라벨 칸/카드 머리에서 말줄임(...)으로 잘렸다.
   → 축구 용어로 손번역하고, 라벨 칸(62px)에 들어가는 길이로 줄여 잘림 0 을 만든다.
   한국어 화면 문구는 그대로다(ko 는 사전을 읽지 않는다). */
(function (global) {
  var I = (global.DS || {}).I18N;
  if (!I) { return; }
  var L = ['en', 'ja', 'zh-TW', 'vi', 'es', 'pt'];

  var FIX = {
    /* ── 카드 머리 ── */
    '커스텀 전술 지시': {
      en: 'Custom tactics', ja: 'カスタム戦術', 'zh-TW': '自訂戰術',
      vi: 'Chiến thuật riêng', es: 'Tácticas propias', pt: 'Táticas próprias'
    },
    '경기 엔진 연동': {
      en: 'Match engine', ja: '試合エンジン連動', 'zh-TW': '比賽引擎連動',
      vi: 'Engine trận đấu', es: 'Motor de partido', pt: 'Motor da partida'
    },
    /* ── 3축 라벨 (62px 칸에 들어가는 길이) ── */
    '수비 라인 높이': {
      en: 'Line height', ja: '最終ライン', 'zh-TW': '防線高度',
      vi: 'Hàng thủ', es: 'Altura defensa', pt: 'Altura defesa'
    },
    '압박 강도': {
      en: 'Pressing', ja: 'プレス強度', 'zh-TW': '壓迫強度',
      vi: 'Pressing', es: 'Presión', pt: 'Pressão'
    },
    '측면 전개 비중': {
      en: 'Width', ja: 'サイド比重', 'zh-TW': '邊路比重',
      vi: 'Độ rộng', es: 'Amplitud', pt: 'Amplitude'
    },
    /* ── 측면 5단계 ── */
    '중앙 집중': {
      en: 'Central', ja: '中央集中', 'zh-TW': '中路集中',
      vi: 'Trung lộ', es: 'Centrado', pt: 'Centralizado'
    },
    '측면': {
      en: 'Wide', ja: 'サイド', 'zh-TW': '邊路',
      vi: 'Biên', es: 'Bandas', pt: 'Alas'
    },
    '폭 최대': {
      en: 'Max width', ja: '幅最大', 'zh-TW': '最大寬度',
      vi: 'Rộng tối đa', es: 'Ancho máx.', pt: 'Largura máx.'
    },
    /* ── 원터치 프리셋 ── */
    '원터치 프리셋': {
      en: 'Presets', ja: 'プリセット', 'zh-TW': '快速預設',
      vi: 'Cài sẵn', es: 'Preajustes', pt: 'Predefinir'
    },
    '하이프레스': {
      en: 'High press', ja: 'ハイプレス', 'zh-TW': '高位壓迫',
      vi: 'Pressing cao', es: 'Presión alta', pt: 'Pressão alta'
    },
    '선수비 역습': {
      en: 'Counter', ja: 'カウンター', 'zh-TW': '防守反擊',
      vi: 'Phản công', es: 'Contragolpe', pt: 'Contragolpe'
    },
    /* 공격 성향 4단계 중 '총공세' — 카드 안 4등분 버튼(45px)에 들어가는 길이로 */
    '총공세': {
      en: 'All-out', ja: '総攻撃', 'zh-TW': '全員進攻',
      vi: 'Toàn lực', es: 'Ataque total', pt: 'Ataque total'
    },
    '측면 공세': {
      en: 'Wing play', ja: 'サイド攻撃', 'zh-TW': '邊路進攻',
      vi: 'Đánh biên', es: 'Por bandas', pt: 'Pelas alas'
    },
    /* ── 내 전술 저장칸 ── */
    '빈 칸': {
      en: 'Empty', ja: '空き', 'zh-TW': '空位',
      vi: 'Trống', es: 'Vacío', pt: 'Vazio'
    },
    '라인 {a} · 압박 {b} · 측면 {c}': {
      en: 'Line {a} · Press {b} · Width {c}', ja: 'ライン{a} · プレス{b} · サイド{c}',
      'zh-TW': '防線{a} · 壓迫{b} · 邊路{c}', vi: 'Hàng thủ {a} · Pressing {b} · Rộng {c}',
      es: 'Línea {a} · Presión {b} · Amplitud {c}', pt: 'Linha {a} · Pressão {b} · Amplitude {c}'
    },
    '슬롯 {n}에 지금 전술 저장': {
      en: 'Save current tactics to slot {n}', ja: 'スロット{n}に今の戦術を保存',
      'zh-TW': '將目前戰術存入欄位 {n}', vi: 'Lưu chiến thuật hiện tại vào ô {n}',
      es: 'Guardar tácticas en la ranura {n}', pt: 'Salvar táticas na vaga {n}'
    },
    '슬롯 {n} 불러오기': {
      en: 'Load slot {n}', ja: 'スロット{n}を読み込む',
      'zh-TW': '載入欄位 {n}', vi: 'Tải ô {n}',
      es: 'Cargar ranura {n}', pt: 'Carregar vaga {n}'
    },
    '30일 감독 패스로 3칸': {
      en: '30-day pass · 3 slots', ja: '30日パス · 3枠',
      'zh-TW': '30日通行證 · 3格', vi: 'Gói 30 ngày · 3 ô',
      es: 'Pase 30d · 3', pt: 'Passe 30d · 3'
    },
    '30일 감독 패스로 3칸까지 늘립니다': {
      en: 'The 30-day manager pass opens up to 3 slots', ja: '30日監督パスで3枠まで増やせます',
      'zh-TW': '30日教練通行證可擴充到 3 格', vi: 'Gói HLV 30 ngày mở tối đa 3 ô',
      es: 'El pase de entrenador de 30 días amplía hasta 3 ranuras',
      pt: 'O passe de técnico de 30 dias amplia até 3 vagas'
    },
    '경기 중에 바꿔도 즉시 반영됩니다 · 세이브에 저장됩니다': {
      en: 'Changes apply at once, even mid-match · saved with your game',
      ja: '試合中に変えても即反映 · セーブに保存',
      'zh-TW': '比賽中變更也立即生效 · 隨存檔保存',
      vi: 'Đổi giữa trận vẫn áp dụng ngay · lưu vào bản lưu',
      es: 'Los cambios valen al instante, también en el partido · se guardan',
      pt: 'As mudanças valem na hora, até na partida · ficam salvas'
    },
    /* ── 토스트 ── */
    '측면 전개': {
      en: 'Width', ja: 'サイド', 'zh-TW': '邊路',
      vi: 'Độ rộng', es: 'Amplitud', pt: 'Amplitude'
    },
    '{a} 지시 저장 · 경기 엔진에 바로 반영': {
      en: '{a} saved · applied to the match engine right away',
      ja: '{a}を保存 · 試合エンジンにすぐ反映',
      'zh-TW': '{a}已儲存 · 立即套用到比賽引擎',
      vi: 'Đã lưu {a} · áp dụng ngay vào engine',
      es: '{a} guardada · se aplica ya al motor del partido',
      pt: '{a} salva · aplicada na hora ao motor da partida'
    },
    '공격 성향 · {m} 저장 · 경기 엔진에 바로 반영': {
      en: 'Mentality · {m} saved · applied to the match engine',
      ja: 'メンタリティ · {m} 保存 · 試合エンジンに反映',
      'zh-TW': '進攻心態 · {m} 已儲存 · 立即套用',
      vi: 'Tư duy · {m} đã lưu · áp dụng ngay',
      es: 'Mentalidad · {m} guardada · aplicada al motor',
      pt: 'Mentalidade · {m} salva · aplicada ao motor'
    },
    '[{n}] 프리셋 적용 · 경기 엔진에 바로 반영': {
      en: 'Preset [{n}] applied · sent to the match engine',
      ja: 'プリセット[{n}]を適用 · 試合エンジンに反映',
      'zh-TW': '已套用預設[{n}] · 立即套用到比賽引擎',
      vi: 'Đã áp dụng cài sẵn [{n}] · vào engine ngay',
      es: 'Preajuste [{n}] aplicado · al motor del partido',
      pt: 'Predefinição [{n}] aplicada · ao motor da partida'
    },
    '현재 전술을 {n}번 칸에 담았습니다': {
      en: 'Current tactics saved to slot {n}', ja: '今の戦術をスロット{n}に保存しました',
      'zh-TW': '已將目前戰術存入欄位 {n}', vi: 'Đã lưu chiến thuật vào ô {n}',
      es: 'Tácticas actuales guardadas en la ranura {n}', pt: 'Táticas atuais salvas na vaga {n}'
    },
    '저장된 전술이 없습니다': {
      en: 'No saved tactics yet', ja: '保存された戦術がありません',
      'zh-TW': '尚未儲存戰術', vi: 'Chưa có chiến thuật đã lưu',
      es: 'No hay tácticas guardadas', pt: 'Nenhuma tática salva'
    },
    '{n}번 칸 전술 불러오기 · 경기 엔진에 바로 반영': {
      en: 'Tactics from slot {n} loaded · sent to the engine',
      ja: 'スロット{n}の戦術を読み込み · 試合エンジンに反映',
      'zh-TW': '已載入欄位 {n} 的戰術 · 立即套用',
      vi: 'Đã tải chiến thuật ô {n} · vào engine ngay',
      es: 'Tácticas de la ranura {n} cargadas · al motor',
      pt: 'Táticas da vaga {n} carregadas · ao motor'
    },
    '슬롯 {n}은 30일 감독 패스가 필요합니다': {
      en: 'Slot {n} needs the 30-day manager pass', ja: 'スロット{n}は30日監督パスが必要です',
      'zh-TW': '欄位 {n} 需要 30 日教練通行證', vi: 'Ô {n} cần Gói HLV 30 ngày',
      es: 'La ranura {n} necesita el pase de 30 días', pt: 'A vaga {n} precisa do passe de 30 dias'
    },
    /* ── 회복(컨디션) 시트에서 v205에 짧게 정리한 두 줄 ── */
    '경기에 뛴 선수만 감소 · 벤치 +{n} · 경기 후 -{a}~{b} · 메디컬룸 +{m}': {
      en: 'Only players who played lose condition · bench +{n} · after the match -{a}~{b} · medical +{m}',
      ja: '出場選手だけ減少 · ベンチ +{n} · 試合後 -{a}~{b} · メディカル +{m}',
      'zh-TW': '僅上場球員下降 · 替補 +{n} · 賽後 -{a}~{b} · 醫療室 +{m}',
      vi: 'Chỉ người ra sân giảm · dự bị +{n} · sau trận -{a}~{b} · y tế +{m}',
      es: 'Solo bajan los que juegan · banca +{n} · tras el partido -{a}~{b} · médico +{m}',
      pt: 'Só desce quem joga · banco +{n} · após o jogo -{a}~{b} · médico +{m}'
    },
    '회복 수단은 아래 고정 바에서 바로 누를 수 있습니다': {
      en: 'Recovery options are right below in the fixed bar',
      ja: '回復手段は下の固定バーからすぐ押せます',
      'zh-TW': '復原方式可直接按下方固定列',
      vi: 'Cách hồi phục nằm ngay ở thanh dưới',
      es: 'Las opciones de recuperación están justo abajo',
      pt: 'As opções de recuperação estão logo abaixo'
    },
    /* 시트 머리 오른쪽 '지친 선수 N명' — v204까지 로마자(Ji Chin Sun Su 18 Myeong)로 새어 나왔다 */
    '지친 선수 {n}명': {
      en: '{n} tired', ja: '疲れ {n}人', 'zh-TW': '疲労 {n}人',
      vi: 'Mệt {n} người', es: '{n} cansados', pt: '{n} cansados'
    },
    /* ── 회복 시트 제목·킥오프 버튼·안내 토스트 (v204까지 숫자가 깨어 통째로 로마자로 나왔다:
          "Sun Bal Pyeonggyun Keondisyeon 24 — Hoebokhago Kick-off") ── */
    '선발 평균 컨디션 {n} — 회복하고 킥오프': {
      en: 'Starting condition {n} — recover and kick off',
      ja: '先発平均コンディション {n} — 回復してキックオフ',
      'zh-TW': '先發平均狀態 {n} — 恢復後開球',
      vi: 'Thể lực trung bình {n} — hồi phục và giao bóng',
      es: 'Condición media {n} — recupera y comienza',
      pt: 'Condição média {n} — recupere e comece'
    },
    '이 컨디션으로 킥오프': {
      en: 'Kick off with this condition', ja: 'このコンディションでキックオフ',
      'zh-TW': '以目前狀態開球', vi: 'Giao bóng với thể lực này',
      es: 'Comenzar con esta condición', pt: 'Começar com esta condição'
    },
    '선발 평균 {n} 이상이어야 킥오프할 수 있습니다': {
      en: 'Starting average must be {n} or more to kick off',
      ja: '先発平均 {n} 以上でキックオフできます',
      'zh-TW': '先發平均需達 {n} 才能開球',
      vi: 'Thể lực trung bình phải từ {n} mới giao bóng',
      es: 'La media debe ser {n} o más para comenzar',
      pt: 'A média precisa ser {n} ou mais para começar'
    },
    '선발 평균 컨디션 {n} — 회복이 필요합니다. 휴식이나 드링크를 고르세요.': {
      en: 'Starting condition {n} — recovery needed. Pick rest or a drink.',
      ja: '先発平均コンディション {n} — 回復が必要です。休憩かドリンクを選んでください。',
      'zh-TW': '先發平均狀態 {n} — 需要恢復。請選擇休息或飲料。',
      vi: 'Thể lực trung bình {n} — cần hồi phục. Chọn nghỉ hoặc nước tăng lực.',
      es: 'Condición media {n} — hace falta recuperar. Elige descanso o bebida.',
      pt: 'Condição média {n} — precisa recuperar. Escolha descanso ou bebida.'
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
