/*! 꼬마일레븐 FC v204 — 터치라인 지시 드로어·지시 스트립 문구 (6개 언어, 손번역)
   ※ index.html 에서 마지막 사전(v203-tags.js) 뒤에 로드된다. 키는 화면에 찍히는 한국어 원문 그대로.
   v199~v203 은 드로어 라벨을 T() 로 감싸지 않아 DOM 자동번역(기계번역)에만 기대고 있었다 —
     'aggressive tendency'(공격 성향) · 'Strong'(압박 '강함') · 'box density'(박스 밀집도) ·
     zh-TW '手術'(조작) 처럼 축구 용어가 아닌 말이 그대로 나왔다.
   이 파일은 그 자리들의 손번역을 사전에 확정해 넣는다(축구 용어로 통일). */
(function (global) {
  var I = (global.DS || {}).I18N;
  if (!I) { return; }
  var L = ['en', 'ja', 'zh-TW', 'vi', 'es', 'pt'];

  var FIX = {
    /* ── 드로어 머리 ── */
    '터치라인 지시': {
      en: 'Touchline orders', ja: 'タッチライン指示', 'zh-TW': '邊線指示',
      vi: 'Chỉ đạo biên', es: 'Órdenes de banda', pt: 'Ordens da lateral'
    },
    /* ── 그룹 라벨 ── */
    '공격 성향': {
      en: 'Mentality', ja: 'メンタリティ', 'zh-TW': '進攻心態',
      vi: 'Tư duy', es: 'Mentalidad', pt: 'Mentalidade'
    },
    '압박 강도': {
      en: 'Pressing', ja: 'プレス強度', 'zh-TW': '壓迫強度',
      vi: 'Cường độ pressing', es: 'Intensidad del pressing', pt: 'Intensidade da pressão'
    },
    '수비 라인': {
      en: 'Defensive line', ja: '守備ライン', 'zh-TW': '防線',
      vi: 'Tuyến phòng ngự', es: 'Línea defensiva', pt: 'Linha defensiva'
    },
    '공격 루트': {
      en: 'Attack focus', ja: '攻撃ルート', 'zh-TW': '攻擊路線',
      vi: 'Hướng tấn công', es: 'Foco de ataque', pt: 'Foco de ataque'
    },
    /* ── 공격 성향 4단계 ── */
    '수비적': {
      en: 'Defensive', ja: '守備的', 'zh-TW': '防守',
      vi: 'Phòng ngự', es: 'Defensiva', pt: 'Defensiva'
    },
    '균형': {
      en: 'Balanced', ja: 'バランス', 'zh-TW': '均衡',
      vi: 'Cân bằng', es: 'Equilibrada', pt: 'Equilibrada'
    },
    '공격적': {
      en: 'Attacking', ja: '攻撃的', 'zh-TW': '進攻',
      vi: 'Tấn công', es: 'Ofensiva', pt: 'Ofensiva'
    },
    '총공세': {
      en: 'All-out', ja: '総攻撃', 'zh-TW': '全員進攻',
      vi: 'Toàn lực', es: 'Todo al ataque', pt: 'Tudo ao ataque'
    },
    /* ── 압박 5단계 ── */
    '소극': {
      en: 'Passive', ja: '消極的', 'zh-TW': '消極',
      vi: 'Thụ động', es: 'Pasiva', pt: 'Passiva'
    },
    '낮음': {
      en: 'Low', ja: '低い', 'zh-TW': '低',
      vi: 'Thấp', es: 'Baja', pt: 'Baixa'
    },
    '표준': {
      en: 'Standard', ja: '標準', 'zh-TW': '標準',
      vi: 'Tiêu chuẩn', es: 'Estándar', pt: 'Padrão'
    },
    '강함': {
      en: 'High', ja: '強い', 'zh-TW': '強',
      vi: 'Mạnh', es: 'Alta', pt: 'Forte'
    },
    '전방압박': {
      en: 'Full press', ja: '全員プレス', 'zh-TW': '全場壓迫',
      vi: 'Ép toàn sân', es: 'Presión total', pt: 'Pressão total'
    },
    /* ── 수비 라인 5단계 ── */
    '아주 낮게': {
      en: 'Very deep', ja: 'とても低く', 'zh-TW': '非常低',
      vi: 'Rất thấp', es: 'Muy atrás', pt: 'Muito recuada'
    },
    '낮게': {
      en: 'Deep', ja: '低く', 'zh-TW': '低',
      vi: 'Thấp', es: 'Atrás', pt: 'Recuada'
    },
    '높게': {
      en: 'High', ja: '高く', 'zh-TW': '高',
      vi: 'Cao', es: 'Adelantada', pt: 'Adiantada'
    },
    '아주 높게': {
      en: 'Very high', ja: 'とても高く', 'zh-TW': '非常高',
      vi: 'Rất cao', es: 'Muy adelantada', pt: 'Muito adiantada'
    },
    /* ── 공격 루트 4단계 ── */
    '밸런스': {
      en: 'Balanced', ja: 'バランス', 'zh-TW': '平衡',
      vi: 'Cân bằng', es: 'Equilibrado', pt: 'Equilibrado'
    },
    '좌측': {
      en: 'Left', ja: '左', 'zh-TW': '左邊',
      vi: 'Cánh trái', es: 'Izquierda', pt: 'Esquerda'
    },
    '중앙': {
      en: 'Center', ja: '中央', 'zh-TW': '中路',
      vi: 'Trung lộ', es: 'Centro', pt: 'Meio'
    },
    '우측': {
      en: 'Right', ja: '右', 'zh-TW': '右邊',
      vi: 'Cánh phải', es: 'Derecha', pt: 'Direita'
    },
    /* ── 드로어 하단 안내 ── */
    '바꾸면 침투 인원 · 슈팅 시도 · 압박 속도 · 박스 밀집도가 즉시 달라집니다': {
      en: 'Each switch changes runners in the box, shots tried, pressing speed and box numbers right away.',
      ja: '切り替えると侵入人数・シュート試行・プレス速度・ボックス内の人数がすぐ変わります。',
      'zh-TW': '切換後，禁區內插上人數、射門次數、壓迫速度與禁區人數會立即改變。',
      vi: 'Đổi là số người xâm nhập, số lần dứt điểm, tốc độ pressing và số người trong vòng cấm thay đổi ngay.',
      es: 'Cada cambio altera al instante la gente que entra al área, los remates, la velocidad de presión y la ocupación del área.',
      pt: 'Cada troca muda na hora quantos entram na área, as finalizações, a velocidade de pressão e a ocupação da área.'
    },
    /* ── 지시 스트립(경기 화면 좌측 두 줄) ── */
    '슛 100%': {
      en: 'Shot 100%', ja: 'シュート100%', 'zh-TW': '射門 100%',
      vi: 'Sút 100%', es: 'Tiro 100%', pt: 'Chute 100%'
    },
    '슛×{k}': {
      en: 'Shot ×{k}', ja: 'シュート×{k}', 'zh-TW': '射門×{k}',
      vi: 'Sút×{k}', es: 'Tiro ×{k}', pt: 'Chute ×{k}'
    },
    '접근{v}': {
      en: 'closing {v}', ja: '寄せ {v}', 'zh-TW': '逼搶 {v}',
      vi: 'áp sát {v}', es: 'presión {v}', pt: 'pressão {v}'
    },
    /* ── 경기 화면 스트립 오른쪽 [조작 ›] (zh-TW '手術'(수술) 오역 교정)
       ※ 사전은 화살표(›)를 떼고 '조작'만 찾은 뒤 화살표를 되붙인다 — 키는 '조작'이어야 먹는다. ── */
    '조작': {
      en: 'Controls', ja: '操作', 'zh-TW': '操作',
      vi: 'Điều khiển', es: 'Controles', pt: 'Controles'
    },
    /* ── 로비 은퇴/편지/라커룸 칩 (v204 ①에서 T() 로 감쌈) ── */
    '라커룸': {
      en: 'Locker room', ja: 'ロッカールーム', 'zh-TW': '更衣室',
      vi: 'Phòng thay đồ', es: 'Vestuario', pt: 'Vestiário'
    },
    '은퇴': {
      en: 'Retire', ja: '引退', 'zh-TW': '引退',
      vi: 'Giải nghệ', es: 'Retiro', pt: 'Aposentar'
    },
    '편지': {
      en: 'Letter', ja: '手紙', 'zh-TW': '信件',
      vi: 'Thư', es: 'Carta', pt: 'Carta'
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
