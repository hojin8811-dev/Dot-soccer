/*! 꼬마일레븐 FC v207 — 쿠폰 개편(공개 4종 폐지 · 배포용 4종) · 골 폭죽 유료화(황금 불꽃·오로라 900원) ·
    김다정·차유나 2,200원급 능력 조정 · 스카우트 추천 전술 카드 편성 문구의 6개 언어 손번역.
   ※ index.html 에서 마지막 사전(v205-tags.js) 뒤에 로드된다. 키는 화면에 찍히는 한국어 원문 그대로.
   한국어 화면은 그대로다(ko 는 사전을 읽지 않는다). */
(function (global) {
  var I = (global.DS || {}).I18N;
  if (!I) { return; }
  var L = ['en', 'ja', 'zh-TW', 'vi', 'es', 'pt'];

  var FIX = {
    /* ── 쿠폰 시트 ── */
    '배포된 쿠폰 코드를 입력하세요': {
      en: 'Enter the coupon code you received',
      ja: '配布されたクーポンコードを入力してください',
      'zh-TW': '請輸入發放的優惠券代碼',
      vi: 'Nhập mã ưu đãi được phát hành',
      es: 'Introduce el código de cupón que recibiste',
      pt: 'Digite o código de cupom distribuído'
    },
    '사용한 쿠폰 {u}장': {
      en: 'Coupons used: {u}',
      ja: '使用したクーポン {u}枚',
      'zh-TW': '已使用優惠券 {u} 張',
      vi: 'Đã dùng {u} mã',
      es: 'Cupones usados: {u}',
      pt: 'Cupons usados: {u}'
    },
    '황금 불꽃 {n}시즌 체험권': {
      en: 'Golden Fireworks — {n}-season pass',
      ja: '黄金の花火 {n}シーズン体験券',
      'zh-TW': '黃金煙火 {n} 賽季體驗券',
      vi: 'Pháo hoa vàng — vé {n} mùa',
      es: 'Fuegos artificiales dorados — pase de {n} temporada',
      pt: 'Fogos dourados — passe de {n} temporada'
    },
    '🎆 {n} 체험권이 끝나 기본 폭죽으로 돌아왔습니다': {
      en: '🎆 {n} trial ended — back to the basic fireworks',
      ja: '🎆 {n} 体験券が終了し、基本の花火に戻りました',
      'zh-TW': '🎆 {n} 體驗券已結束，已回到基本煙火',
      vi: '🎆 Vé dùng thử {n} đã hết — trở về pháo hoa cơ bản',
      es: '🎆 El pase de prueba de {n} terminó — vuelve a los fuegos básicos',
      pt: '🎆 O passe de teste de {n} terminou — volta aos fogos básicos'
    },
    /* ── 골 폭죽 스킨 ── */
    '황금 불꽃': {
      en: 'Golden Fireworks',
      ja: '黄金の花火',
      'zh-TW': '黃金煙火',
      vi: 'Pháo hoa vàng',
      es: 'Fuegos artificiales dorados',
      pt: 'Fogos dourados'
    },
    '기본 지급 — 은은한 흰 스파크': {
      en: 'Free default — soft white sparks',
      ja: '基本支給 — 淡い白のスパーク',
      'zh-TW': '基本配發 — 柔和白色火花',
      vi: 'Mặc định miễn phí — tia trắng nhẹ',
      es: 'Por defecto gratis — chispas blancas suaves',
      pt: 'Padrão grátis — faíscas brancas suaves'
    },
    '금빛 스파크가 골망을 수놓는다': {
      en: 'Golden sparks embroider the net',
      ja: '金色のスパークがゴールネットを彩る',
      'zh-TW': '金色火花點綴球網',
      vi: 'Tia vàng thêu kín lưới',
      es: 'Chispas doradas bordarán la red',
      pt: 'Faíscas douradas bordam a rede'
    },
    '체험권 · S{n} 종료까지': {
      en: 'Trial · until end of S{n}',
      ja: '体験券 · S{n} 終了まで',
      'zh-TW': '體驗券 · 到 S{n} 結束',
      vi: 'Vé dùng thử · đến hết S{n}',
      es: 'Pase de prueba · hasta el final de S{n}',
      pt: 'Passe de teste · até o fim da S{n}'
    },
    '장착 중인 스킨을 한 번 더 누르면 <b>기본(기본 폭죽 · 클래식)</b>으로 돌아갑니다. 다른 스킨은 <b>구단 상점 → 폭죽 · 문장</b> 탭에서 삽니다.': {
      en: 'Tap the equipped skin again to return to <b>default (Basic fireworks · Classic)</b>. Other skins are bought in <b>Club shop → Fireworks · Emblem</b>.',
      ja: '装備中のスキンをもう一度押すと<b>基本(基本の花火・クラシック)</b>に戻ります。他のスキンは<b>クラブショップ → 花火・エンブレム</b>タブで購入します。',
      'zh-TW': '再按一次已裝備的造型會回到<b>基本(基本煙火・經典)</b>。其他造型請在<b>球團商店 → 煙火・徽章</b>分頁購買。',
      vi: 'Nhấn lại skin đang dùng để về <b>mặc định (Pháo hoa cơ bản · Cổ điển)</b>. Skin khác mua ở tab <b>Cửa hàng CLB → Pháo hoa · Huy hiệu</b>.',
      es: 'Toca otra vez el skin equipado para volver al <b>predeterminado (Fuegos básicos · Clásico)</b>. Los demás skins se compran en <b>Tienda del club → Fuegos · Emblema</b>.',
      pt: 'Toque novamente o skin equipado para voltar ao <b>padrão (Fogos básicos · Clássico)</b>. Os outros skins são comprados em <b>Loja do clube → Fogos · Emblema</b>.'
    },
    '장착 중인 스킨을 한 번 더 누르면 <b>기본(기본 폭죽 · 클래식)</b>으로 돌아갑니다.': {
      en: 'Tap the equipped skin again to return to <b>default (Basic fireworks · Classic)</b>.',
      ja: '装備中のスキンをもう一度押すと<b>基本(基本の花火・クラシック)</b>に戻ります。',
      'zh-TW': '再按一次已裝備的造型會回到<b>基本(基本煙火・經典)</b>。',
      vi: 'Nhấn lại skin đang dùng để về <b>mặc định (Pháo hoa cơ bản · Cổ điển)</b>.',
      es: 'Toca otra vez el skin equipado para volver al <b>predeterminado (Fuegos básicos · Clásico)</b>.',
      pt: 'Toque novamente o skin equipado para voltar ao <b>padrão (Fogos básicos · Clássico)</b>.'
    },
    /* ── 스카우트 추천 전술 → 덱 편성 ── */
    '카드 {n} 덱 편성': {
      en: 'card {n} added to deck',
      ja: 'カード {n} をデッキに編成',
      'zh-TW': '卡牌 {n} 已編入牌組',
      vi: 'đã thêm thẻ {n} vào bộ',
      es: 'carta {n} añadida al mazo',
      pt: 'carta {n} adicionada ao baralho'
    },
    '덱이 가득 차 카드는 그대로': {
      en: 'deck is full — card left out',
      ja: 'デッキがいっぱいでカードはそのまま',
      'zh-TW': '牌組已滿，卡牌未加入',
      vi: 'bộ thẻ đã đầy — không thêm thẻ',
      es: 'mazo lleno — la carta quedó fuera',
      pt: 'baralho cheio — a carta ficou de fora'
    },
    '카드 미보유 — 지시만 반영': {
      en: 'card not owned — orders only',
      ja: 'カード未所持 — 指示のみ反映',
      'zh-TW': '未擁有卡牌 — 僅套用指示',
      vi: 'chưa có thẻ — chỉ áp dụng chỉ đạo',
      es: 'carta no obtenida — solo las órdenes',
      pt: 'carta não obtida — só as ordens'
    },
    /* ── 김다정 · 차유나 능력 조정(2,200원급) ── */
    '훈련 성장 +8%': {
      en: 'Training growth +8%',
      ja: 'トレーニング成長 +8%',
      'zh-TW': '訓練成長 +8%',
      vi: 'Tăng trưởng luyện tập +8%',
      es: 'Crecimiento de entrenamiento +8%',
      pt: 'Crescimento de treino +8%'
    },
    '팬 획득 +12%': {
      en: 'Fan gain +12%',
      ja: 'ファン獲得 +12%',
      'zh-TW': '球迷獲得 +12%',
      vi: 'Tăng người hâm mộ +12%',
      es: 'Ganancia de aficionados +12%',
      pt: 'Ganho de torcedores +12%'
    },
    '스페셜 비서는 누구나 경기 수익 +5%가 늘 켜지고, 저마다 개성 효과가 한 줄씩 붙습니다. 포메이션과 상관없이 항상 적용됩니다. 보유한 스페셜 비서 수만큼 경기 수익·경기 EXP가 한 명당 +2%씩 더 누적됩니다(장착한 비서와 별개). 기본 비서(강준호)는 무료입니다.': {
      en: 'Every special secretary always gives +5% match income, plus one trait line each. Always active regardless of formation. Each special secretary you own adds +2% match income and +2% match EXP (separate from the equipped one). The basic secretary (Kang Jun-ho) is free.',
      ja: 'スペシャル秘書は誰でも試合収益 +5%が常時かかり、それぞれ個性が1行ずつ付きます。フォーメーションに関係なく常に適用されます。所持しているスペシャル秘書の数だけ試合収益・試合EXPが1名あたり+2%ずつ加算されます(装着中の秘書とは別)。基本秘書(カン・ジュノ)は無料です。',
      'zh-TW': '特殊秘書皆常時提供比賽收益 +5%，各自再附一條個性效果。與陣型無關，永遠生效。每持有一名特殊秘書，比賽收益・比賽EXP 各再加 +2%(與裝備中的秘書分開計算)。基本秘書(姜俊浩)免費。',
      vi: 'Mọi thư ký đặc biệt luôn cho +5% thu nhập trận đấu và một dòng cá tính riêng. Luôn áp dụng bất kể sơ đồ. Mỗi thư ký đặc biệt sở hữu cộng thêm +2% thu nhập và +2% EXP trận đấu (riêng với thư ký đang dùng). Thư ký cơ bản (Kang Jun-ho) miễn phí.',
      es: 'Toda secretaria especial da siempre +5% de ingresos de partido y una línea de rasgo propia. Siempre activo sin importar la formación. Cada secretaria especial que tengas suma +2% de ingresos y +2% de EXP de partido (aparte de la equipada). La secretaria básica (Kang Jun-ho) es gratis.',
      pt: 'Toda secretária especial sempre dá +5% de renda de partida e uma linha de traço própria. Sempre ativo em qualquer formação. Cada secretária especial que você tem soma +2% de renda e +2% de EXP de partida (separado da equipada). A secretária básica (Kang Jun-ho) é grátis.'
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
