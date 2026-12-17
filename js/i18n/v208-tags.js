/*! 꼬마일레븐 FC v208 — 정식 오픈: 구단 상점 5개 탭 문장 6개 언어 손번역 + 결제 안내 문구.
   v208 에서 상점 문장 중간의 <b> 를 걷어내고 문장 하나를 통째로 tr() 에 넘기도록 바꿨다 —
   그 전에는 '30일 감독 패스의 …' 같은 안내문이 조각조각 로마자로 떨어졌다(6개 언어).
   ※ index.html 에서 마지막 사전(v207-tags.js) 뒤에 로드된다. 키는 화면에 찍히는 한국어 원문 그대로.
   한국어 화면은 그대로다(ko 는 사전을 읽지 않는다). */
(function (global) {
  var I = (global.DS || {}).I18N;
  if (!I) { return; }
  var L = ['en', 'ja', 'zh-TW', 'vi', 'es', 'pt'];

  var FIX = {
    /* ── 상점 탭 이름· 머리 (v208에 그대로 노출되는 자리) ── */
    '금화 충전': {
      en: 'Gold top-up',
      ja: '金貨チャージ',
      'zh-TW': '金幣儲值',
      vi: 'Nạp vàng',
      es: 'Recarga de oro',
      pt: 'Recarga de ouro'
    },
    '스페셜 비서': {
      en: 'Special secretaries',
      ja: 'スペシャル秘書',
      'zh-TW': '特殊秘書',
      vi: 'Thư ký đặc biệt',
      es: 'Secretarias especiales',
      pt: 'Secretárias especiais'
    },
    '편의 · 패스': {
      en: 'Perks · Pass',
      ja: '便利・パス',
      'zh-TW': '便利・通行證',
      vi: 'Tiện ích · Gói',
      es: 'Ventajas · Pase',
      pt: 'Vantagens · Passe'
    },
    '폭죽 · 문장': {
      en: 'Goal FX · Emblem',
      ja: '花火・エンブレム',
      'zh-TW': '煙火・隊徽',
      vi: 'Pháo hoa · Huy hiệu',
      es: 'Fuegos · Emblema',
      pt: 'Fogos · Emblema'
    },
    '구단 · 슬롯': {
      en: 'Club · Slots',
      ja: '球団・スロット',
      'zh-TW': '球團・欄位',
      vi: 'Câu lạc bộ · Ô lưu',
      es: 'Club · Ranuras',
      pt: 'Clube · Slots'
    },
    '보유': {
      en: 'Owned',
      ja: '保有',
      'zh-TW': '持有',
      vi: 'Sở hữu',
      es: 'En posesión',
      pt: 'Em posse'
    },
    /* ── 결제 안내·상점 머리 ── */
    '정식 오픈': {
      en: 'Live now',
      ja: '正式オープン',
      'zh-TW': '正式開放',
      vi: 'Chính thức mở cửa',
      es: 'Ya disponible',
      pt: 'Já disponível'
    },
    '스토어 앱(Google Play) 정식 결제 연동 중입니다': {
      en: 'Payments are being connected through the Google Play store app',
      ja: 'ストアアプリ(Google Play)の正式な決済連携を準備中です',
      'zh-TW': '正在與商店應用程式(Google Play)進行正式付款串接',
      vi: 'Đang kết nối thanh toán chính thức qua ứng dụng cửa hàng (Google Play)',
      es: 'Estamos conectando el pago oficial mediante la app de la tienda (Google Play)',
      pt: 'Estamos conectando o pagamento oficial pelo app da loja (Google Play)'
    },
    '스토어 결제': {
      en: 'Store payment',
      ja: 'ストア決済',
      'zh-TW': '商店付款',
      vi: 'Thanh toán cửa hàng',
      es: 'Pago de la tienda',
      pt: 'Pagamento da loja'
    },
    '실제 결제가 진행됩니다': {
      en: 'a real charge is made',
      ja: '実際に決済されます',
      'zh-TW': '將進行實際付款',
      vi: 'sẽ thanh toán thật',
      es: 'se realiza el cobro real',
      pt: 'a cobrança real é feita'
    },
    '상점을 열 수 없습니다': {
      en: 'The shop cannot be opened right now',
      ja: 'ショップを開けません',
      'zh-TW': '無法開啟商店',
      vi: 'Không mở được cửa hàng',
      es: 'No se puede abrir la tienda',
      pt: 'Não é possível abrir a loja'
    },

    /* ── 금화 충전 탭 ── */
    '지금 열려 있는 구단에 바로 들어가는 소모성 상품입니다 — 반복 구매할 수 있습니다. 결제가 끝나면 지금 구단의 금화가 늘고 세이브에 저장됩니다. 세이브 슬롯을 바꾸면 그 구단의 금화만 오갑니다. 큰 단계일수록 1원당 금화가 많습니다.': {
      en: 'A consumable item that goes straight into the club you have open — you can buy it again any time. When payment completes, that club\'s gold goes up and is saved. If you switch save slots, only that club\'s gold moves with it. Bigger packs give more gold per won.',
      ja: '今開いている球団にそのまま入る消耗性商品です — 何度でも購入できます。決済が終わると今の球団の金貨が増え、セーブに保存されます。セーブスロットを変えると、その球団の金貨だけが移ります。大きい段階ほど1ウォン当たりの金貨が多くなります。',
      'zh-TW': '直接進入目前開啟球團的消耗型商品 — 可重複購買。付款完成後，該球團的金幣會增加並存檔。切換存檔欄位時，只會帶走該球團的金幣。方案越大，每 1 韓元換得的金幣越多。',
      vi: 'Sản phẩm tiêu hao đi thẳng vào câu lạc bộ bạn đang mở — mua lại lúc nào cũng được. Khi thanh toán xong, vàng của câu lạc bộ đó tăng và được lưu. Nếu đổi ô lưu, chỉ vàng của câu lạc bộ đó đi theo. Gói càng lớn, vàng trên mỗi won càng nhiều.',
      es: 'Producto consumible que entra directo en el club que tienes abierto: puedes comprarlo las veces que quieras. Al completarse el pago, el oro de ese club aumenta y queda guardado. Si cambias de ranura de guardado, solo se mueve el oro de ese club. Cuanto mayor el paquete, más oro por won.',
      pt: 'Produto consumível que vai direto para o clube que você tem aberto — pode comprar de novo quando quiser. Quando o pagamento termina, o ouro desse clube aumenta e fica salvo. Se trocar o slot de save, só o ouro daquele clube vai junto. Quanto maior o pacote, mais ouro por won.'
    },
    '현재 보유 금화': {
      en: 'Gold in hand',
      ja: '所持金貨',
      'zh-TW': '目前持有金幣',
      vi: 'Vàng đang có',
      es: 'Oro disponible',
      pt: 'Ouro disponível'
    },
    '충전하면 이 구단에 더해집니다.': {
      en: 'Any top-up is added to this club.',
      ja: 'チャージするとこの球団に加算されます。',
      'zh-TW': '儲值後會加到這個球團。',
      vi: 'Nạp vào sẽ cộng cho câu lạc bộ này.',
      es: 'La recarga se suma a este club.',
      pt: 'A recarga é somada a este clube.'
    },
    '가볍게': {
      en: 'Light',
      ja: 'ライト',
      'zh-TW': '小額',
      vi: 'Nhẹ',
      es: 'Ligero',
      pt: 'Leve'
    },
    '인기': {
      en: 'Popular',
      ja: '人気',
      'zh-TW': '熱門',
      vi: 'Phổ biến',
      es: 'Popular',
      pt: 'Popular'
    },
    '넉넉히': {
      en: 'Large',
      ja: 'たっぷり',
      'zh-TW': '大容量',
      vi: 'Nhiều',
      es: 'Grande',
      pt: 'Grande'
    },
    '최대': {
      en: 'Max',
      ja: '最大',
      'zh-TW': '最大',
      vi: 'Tối đa',
      es: 'Máximo',
      pt: 'Máximo'
    },
    '1원당': {
      en: 'Per won',
      ja: '1ウォン当たり',
      'zh-TW': '每 1 韓元',
      vi: 'Mỗi won',
      es: 'Por won',
      pt: 'Por won'
    },
    '금화': {
      en: 'gold',
      ja: '金貨',
      'zh-TW': '金幣',
      vi: 'vàng',
      es: 'oro',
      pt: 'ouro'
    },
    '소모성': {
      en: 'Consumable',
      ja: '消耗性',
      'zh-TW': '消耗型',
      vi: 'Tiêu hao',
      es: 'Consumible',
      pt: 'Consumível'
    },
    '반복 구매': {
      en: 'repeatable',
      ja: '繰り返し購入',
      'zh-TW': '可重複購買',
      vi: 'mua lại được',
      es: 'recompra',
      pt: 'recompra'
    },
    '현재 열려 있는 구단에 즉시 지급됩니다 (소모성 · 반복 구매 가능)': {
      en: 'Delivered right away to the club you have open (consumable · repeatable)',
      ja: '今開いている球団にすぐに付与されます(消耗性 · 繰り返し購入可能)',
      'zh-TW': '立即發送到目前開啟的球團(消耗型 · 可重複購買)',
      vi: 'Giao ngay cho câu lạc bộ bạn đang mở (tiêu hao · mua lại được)',
      es: 'Se entrega al instante al club que tienes abierto (consumible · recompra)',
      pt: 'Entregue na hora ao clube que você tem aberto (consumível · recompra)'
    },

    /* ── 스페셜 비서 탭 ── */
    '비서실 잠금 슬롯과 그대로 연결됩니다. 사면 그 자리에서 해금되고, 보고·브리핑 대사와 일러스트가 바뀝니다. 누구나 경기 수익 +5%가 늘 켜지고 저마다 개성 효과 1줄이 붙습니다(포메이션 조건 없음). 인당 2,200원 · 13명 번들 19,900원 · 기본 비서(강준호)는 무료입니다.': {
      en: 'They fill the locked slots of the secretary room exactly as they are. Buy one and it unlocks on the spot, changing the report and briefing lines and the artwork. Every one of them always gives +5% match income plus one trait line (no formation condition). 2,200 won each · 19,900 won for all 13 · the basic secretary (Kang Jun-ho) is free.',
      ja: '秘書室のロックされたスロットとそのままつながります。購入するとその場で解放され、報告・ブリーフィングの台詞とイラストが変わります。どの秘書も試合収益 +5%が常時かかり、それぞれ個性効果が1行付きます(フォーメーション条件なし)。1名 2,200ウォン · 13名セット 19,900ウォン · 基本秘書(カン・ジュノ)は無料です。',
      'zh-TW': '與秘書室的鎖定欄位直接對應。購買後當場解鎖，報告・簡報台詞與插畫也會改變。每位秘書皆常時提供比賽收益 +5%，並各附一條個性效果(無陣型條件)。單人 2,200 韓元 · 13 人組合包 19,900 韓元 · 基本秘書(姜俊浩)免費。',
      vi: 'Khớp đúng các ô bị khóa trong phòng thư ký. Mua là mở khóa ngay tại chỗ, lời thoại báo cáo và hình ảnh cũng đổi theo. Mỗi thư ký luôn cho +5% thu nhập trận đấu kèm một dòng cá tính (không phụ thuộc sơ đồ). 2.200 won một người · 19.900 won trọn bộ 13 người · thư ký cơ bản (Kang Jun-ho) miễn phí.',
      es: 'Ocupan las ranuras bloqueadas de la sala de secretaría tal cual. Al comprarla se desbloquea en el acto y cambian sus líneas de informe y briefing y su ilustración. Todas dan siempre +5% de ingresos de partido más una línea de rasgo (sin condición de formación). 2.200 wones cada una · 19.900 wones las 13 · la secretaria básica (Kang Jun-ho) es gratis.',
      pt: 'Ocupam as vagas bloqueadas da sala de secretárias exatamente como estão. Ao comprar, desbloqueia na hora e mudam as falas de relatório e briefing e a ilustração. Todas dão sempre +5% de renda de partida mais uma linha de traço (sem condição de formação). 2.200 wons cada · 19.900 wons as 13 · a secretária básica (Kang Jun-ho) é grátis.'
    },

    /* ── 편의·패스 탭 ── */
    '30일 기간제 · 자동 갱신 없음': {
      en: '30-day term · no auto-renewal',
      ja: '30日間 · 自動更新なし',
      'zh-TW': '30 天期 · 不會自動續訂',
      vi: 'Thời hạn 30 ngày · không tự gia hạn',
      es: 'Periodo de 30 días · sin renovación automática',
      pt: 'Prazo de 30 dias · sem renovação automática'
    },
    '결제일부터 30일': {
      en: '30 days from purchase',
      ja: '決済日から30日',
      'zh-TW': '自付款日起 30 天',
      vi: '30 ngày kể từ ngày thanh toán',
      es: '30 días desde el pago',
      pt: '30 dias desde o pagamento'
    },
    '만료 예정': {
      en: 'expires',
      ja: '満了予定',
      'zh-TW': '到期日',
      vi: 'hết hạn',
      es: 'vence',
      pt: 'expira'
    },
    '끝나면 자동으로 잠기고 다시 구매할 수 있습니다.': {
      en: 'When it ends it locks again and you can buy it once more.',
      ja: '終わると自動でロックされ、もう一度購入できます。',
      'zh-TW': '到期後會自動恢復鎖定，可以再購買。',
      vi: 'Hết hạn sẽ tự khóa lại và có thể mua tiếp.',
      es: 'Al terminar se bloquea otra vez y puedes volver a comprarlo.',
      pt: 'Ao terminar, bloqueia de novo e você pode comprar outra vez.'
    },
    '결제일부터 30일 · 자동 갱신 없음 · 끝나면 잠금이 그대로 풀립니다.': {
      en: '30 days from the purchase date · no auto-renewal · when it ends it simply locks again.',
      ja: '決済日から30日 · 自動更新なし · 終わるとそのままロックに戻ります。',
      'zh-TW': '自付款日起 30 天 · 不會自動續訂 · 到期後即回到鎖定狀態。',
      vi: '30 ngày kể từ ngày thanh toán · không tự gia hạn · hết hạn thì khóa lại như cũ.',
      es: '30 días desde la fecha de pago · sin renovación automática · al terminar vuelve a bloquearse.',
      pt: '30 dias a partir da data de pagamento · sem renovação automática · ao terminar volta a bloquear.'
    },
    '30일 감독 패스의 [⏭ 빠른 진행]은 실제 경기 엔진으로 90분을 끝까지 진행합니다. 골·평점·폼·결과서·승점이 정상 경기와 똑같이 남습니다. 무과금이면 광고 1회로 스킵권 3장(하루 3회 · 최대 9경기)을 받아 같은 [⏭ 빠른 진행]을 씁니다.': {
      en: 'With the 30-day Manager Pass, [⏭ Quick sim] plays the full 90 minutes on the real match engine. Goals, ratings, form, match report and points stay exactly as in a normal match. Without paying, one ad gives 3 skip tickets (3 a day · up to 9 matches) for the same [⏭ Quick sim].',
      ja: '30日監督パスの[⏭ クイック進行]は実際の試合エンジンで90分を最後まで進めます。ゴール・評価・フォーム・結果シート・勝ち点が通常の試合とまったく同じに残ります。無課金なら広告1回でスキップ券3枚(1日3回 · 最大9試合)を受け取り、同じ[⏭ クイック進行]を使えます。',
      'zh-TW': '30 天總教練通行證的[⏭ 快速進行]會用真實比賽引擎跑完 90 分鐘。進球・評分・狀態・賽後報告・積分都與正常比賽完全相同。不付費的話，看一次廣告可得 3 張跳過券(每日 3 次 · 最多 9 場)，同樣能用[⏭ 快速進行]。',
      vi: 'Với Gói Huấn luyện viên 30 ngày, [⏭ Chạy nhanh] chạy trọn 90 phút bằng engine trận đấu thật. Bàn thắng, điểm số, phong độ, báo cáo và điểm giải đều giữ y như trận bình thường. Không nạp thì xem một quảng cáo được 3 vé bỏ qua (3 lần/ngày · tối đa 9 trận) để dùng cùng [⏭ Chạy nhanh].',
      es: 'Con el Pase de Entrenador de 30 días, [⏭ Avance rápido] juega los 90 minutos completos con el motor real. Goles, notas, forma, informe y puntos quedan igual que en un partido normal. Sin pagar, un anuncio da 3 pases de salto (3 al día · hasta 9 partidos) para el mismo [⏭ Avance rápido].',
      pt: 'Com o Passe de Técnico de 30 dias, [⏭ Avanço rápido] roda os 90 minutos completos no motor real. Gols, notas, forma, relatório e pontos ficam iguais aos de uma partida normal. Sem pagar, um anúncio dá 3 passes de salto (3 por dia · até 9 partidas) para o mesmo [⏭ Avanço rápido].'
    },
    '폼': {
      en: 'form',
      ja: 'フォーム',
      'zh-TW': '狀態',
      vi: 'phong độ',
      es: 'forma',
      pt: 'forma'
    },

    /* ── 폭죽·문장 탭 ── */
    '폭죽 · 엠블럼 스킨': {
      en: 'Goal fireworks · emblem skins',
      ja: '花火 · エンブレムスキン',
      'zh-TW': '煙火 · 隊徽造型',
      vi: 'Pháo hoa · skin huy hiệu',
      es: 'Fuegos artificiales · skins de emblema',
      pt: 'Fogos · skins de emblema'
    },
    '골 연출과 구단 문장을 바꾸는 꾸밈 상품입니다. 단품 900원 통일 · 한 번 사면 영구 보유(새 게임·다른 슬롯에서도 그대로). 무료는 기본 폭죽과 클래식 엠블럼뿐 — 황금 불꽃도 900원 상품입니다. 이미 보유한 스킨은 그대로 쓸 수 있습니다.': {
      en: 'Cosmetic items that change the goal celebration and the club emblem. 900 won each · buy once and keep it for good (also in a new game or another slot). Only the basic fireworks and the classic emblem are free — Golden Fireworks is a 900 won item too. Skins you already own stay usable.',
      ja: 'ゴール演出と球団の紋章を変える飾り商品です。すべて単品 900ウォン · 一度買えば永久に保有(ニューゲーム・別スロットでもそのまま)。無料は基本の花火とクラシックエンブレムのみ — 黄金の花火も900ウォンの商品です。すでに持っているスキンはそのまま使えます。',
      'zh-TW': '改變進球演出與球團紋章的裝飾商品。單品一律 900 韓元 · 買一次永久擁有(新遊戲・其他存檔欄位也一樣)。免費只有基本煙火與經典隊徽 — 黃金煙火也是 900 韓元商品。已持有的造型仍可繼續使用。',
      vi: 'Vật phẩm trang trí đổi hiệu ứng ăn mừng bàn thắng và huy hiệu câu lạc bộ. Đồng giá 900 won · mua một lần là dùng mãi (cả khi chơi mới hay đổi ô lưu). Miễn phí chỉ có pháo hoa cơ bản và huy hiệu cổ điển — Pháo hoa vàng cũng là món 900 won. Skin đã có vẫn dùng được.',
      es: 'Artículos cosméticos que cambian la celebración del gol y el emblema del club. 900 wones cada uno · se compra una vez y es para siempre (también en partida nueva u otra ranura). Gratis solo los fuegos básicos y el emblema clásico: los Fuegos dorados también son un artículo de 900 wones. Las skins que ya tienes siguen disponibles.',
      pt: 'Itens cosméticos que mudam a comemoração de gol e o emblema do clube. 900 wons cada · compra uma vez e fica para sempre (também em jogo novo ou outro slot). Grátis apenas os fogos básicos e o emblema clássico — os Fogos dourados também são um item de 900 wons. As skins que você já tem continuam valendo.'
    },

    /* ── 구단·슬롯 탭 ── */
    '세이브 슬롯': {
      en: 'Save slots',
      ja: 'セーブスロット',
      'zh-TW': '存檔欄位',
      vi: 'Ô lưu',
      es: 'Ranuras de guardado',
      pt: 'Slots de save'
    },
    '1번 무료': {
      en: 'Slot 1 free',
      ja: '1番は無料',
      'zh-TW': '第 1 格免費',
      vi: 'Ô 1 miễn phí',
      es: 'Ranura 1 gratis',
      pt: 'Slot 1 grátis'
    },
    '2~5번 1,900원 / 슬롯': {
      en: 'Slots 2–5 · 1,900 won each',
      ja: '2〜5番 1,900ウォン / スロット',
      'zh-TW': '第 2~5 格 1,900 韓元 / 格',
      vi: 'Ô 2–5 · 1.900 won mỗi ô',
      es: 'Ranuras 2–5 · 1.900 wones cada una',
      pt: 'Slots 2–5 · 1.900 wons cada'
    },
    '잠김': {
      en: 'Locked',
      ja: 'ロック中',
      'zh-TW': '未解鎖',
      vi: 'Đã khóa',
      es: 'Bloqueada',
      pt: 'Bloqueado'
    },
    '상점에서 개방': {
      en: 'unlock in the shop',
      ja: 'ショップで解放',
      'zh-TW': '在商店解鎖',
      vi: 'mở trong cửa hàng',
      es: 'se abre en la tienda',
      pt: 'abre na loja'
    },
    '지금 플레이 중인 세이브': {
      en: 'the save you are playing now',
      ja: '今プレイ中のセーブ',
      'zh-TW': '目前遊玩中的存檔',
      vi: 'bản lưu đang chơi',
      es: 'la partida que juegas ahora',
      pt: 'o save que você está jogando'
    },
    '저장': {
      en: 'Save',
      ja: '保存',
      'zh-TW': '儲存',
      vi: 'Lưu',
      es: 'Guardar',
      pt: 'Salvar'
    },
    '불러오기': {
      en: 'Load',
      ja: '読み込み',
      'zh-TW': '載入',
      vi: 'Tải',
      es: 'Cargar',
      pt: 'Carregar'
    },
    '불러오면 그 슬롯의 구단으로 바로 이동합니다 — 지금 진행은 지금 슬롯에 그대로 남습니다': {
      en: 'Loading takes you straight to that slot\'s club — your current progress stays right where it is.',
      ja: '読み込むとそのスロットの球団にすぐ移ります — 今の進行は今のスロットにそのまま残ります。',
      'zh-TW': '載入後會直接切換到該欄位的球團 — 目前的進度仍留在現在的欄位。',
      vi: 'Tải lên sẽ chuyển ngay sang câu lạc bộ của ô đó — tiến trình hiện tại vẫn nằm nguyên ở ô hiện tại.',
      es: 'Al cargar pasas directo al club de esa ranura: tu progreso actual se queda donde está.',
      pt: 'Ao carregar você vai direto para o clube daquele slot — o progresso atual fica onde está.'
    }
  };

  /* ── 스페셜 비서 이름·직함 (상점 카드·비서실 공통) ──
     v208 — 사전에 없어 en 이 그대로 나오던 이름('Han Ha Neul' · 'Baekjuah' · 'hacer hayoon' ·
     'Luna Se-kyung' · 'chaerin')과 소문자 직함을 6개 언어로 바로잡았다. */
  var NAMES = {
    '한하늘': ['Han Ha-neul', 'ハン・ハヌル', '韓天空', 'Han Ha-neul', 'Han Ha-neul', 'Han Ha-neul'],
    '서예린': ['Seo Ye-rin', 'ソ・イェリン', '徐藝琳', 'Seo Ye-rin', 'Seo Ye-rin', 'Seo Ye-rin'],
    '나윤슬': ['Na Yun-seul', 'ナ・ユンスル', '羅允瑟', 'Na Yun-seul', 'Na Yun-seul', 'Na Yun-seul'],
    '윤세라': ['Yoon Se-ra', 'ユン・セラ', '尹世羅', 'Yoon Se-ra', 'Yoon Se-ra', 'Yoon Se-ra'],
    '강이든': ['Kang I-deun', 'カン・イドゥン', '姜伊登', 'Kang I-deun', 'Kang I-deun', 'Kang I-deun'],
    '백주아': ['Baek Ju-a', 'ペク・ジュア', '白周雅', 'Baek Ju-a', 'Baek Ju-a', 'Baek Ju-a'],
    '도하윤': ['Do Ha-yoon', 'ト・ハユン', '都河潤', 'Do Ha-yoon', 'Do Ha-yoon', 'Do Ha-yoon'],
    '임소미': ['Lim So-mi', 'イム・ソミ', '林昭美', 'Lim So-mi', 'Lim So-mi', 'Lim So-mi'],
    '유하린': ['Yoo Ha-rin', 'ユ・ハリン', '柳河琳', 'Yoo Ha-rin', 'Yoo Ha-rin', 'Yoo Ha-rin'],
    '문세경': ['Moon Se-kyung', 'ムン・セギョン', '文世京', 'Moon Se-kyung', 'Moon Se-kyung', 'Moon Se-kyung'],
    '채린': ['Chae-rin', 'チェリン', '彩琳', 'Chae-rin', 'Chae-rin', 'Chae-rin'],
    '김다정': ['Kim Da-jeong', 'キム・ダジョン', '金多情', 'Kim Da-jeong', 'Kim Da-jeong', 'Kim Da-jeong'],
    '차유나': ['Cha Yu-na', 'チャ・ユナ', '車唯娜', 'Cha Yu-na', 'Cha Yu-na', 'Cha Yu-na'],
    '강준호': ['Kang Jun-ho', 'カン・ジュノ', '姜俊浩', 'Kang Jun-ho', 'Kang Jun-ho', 'Kang Jun-ho']
  };
  var ROLES = {
    '비서실 매니저': ['Secretary Room Manager', '秘書室マネージャー', '秘書室經理', 'Quản lý phòng thư ký', 'Gerente de la sala de secretaría', 'Gerente da sala de secretárias'],
    '수석 비서': ['Head Secretary', '主席秘書', '首席秘書', 'Thư ký trưởng', 'Secretaria jefe', 'Secretária-chefe'],
    '응원단장': ['Supporters Chief', '応援団長', '應援團長', 'Trưởng nhóm cổ vũ', 'Jefe de animación', 'Chefe da torcida'],
    '데이터 분석관': ['Data Analyst', 'データ分析官', '數據分析官', 'Chuyên viên phân tích', 'Analista de datos', 'Analista de dados'],
    '트레이닝 코치': ['Training Coach', 'トレーニングコーチ', '體能教練', 'HLV thể lực', 'Preparador físico', 'Preparador físico'],
    '미디어 담당': ['Media Officer', '広報担当', '媒體負責', 'Phụ trách truyền thông', 'Responsable de medios', 'Responsável de mídia'],
    '스카우트': ['Scout', 'スカウト', '球探', 'Tuyển trạch viên', 'Ojeador', 'Olheiro'],
    '전술 보조': ['Tactics Assistant', '戦術アシスタント', '戰術助理', 'Trợ lý chiến thuật', 'Ayudante táctico', 'Auxiliar tático'],
    '의전 비서': ['Protocol Secretary', '儀典秘書', '禮賓秘書', 'Thư ký lễ tân', 'Secretaria de protocolo', 'Secretária de protocolo'],
    '메디컬 트레이너': ['Medical Trainer', 'メディカルトレーナー', '醫療訓練師', 'HLV y tế', 'Entrenador médico', 'Treinador médico'],
    '명예·시상 담당': ['Honours & Awards Officer', '名誉・表彰担当', '榮譽・頒獎負責', 'Phụ trách vinh danh & giải thưởng', 'Responsable de honores y premios', 'Responsável por honrarias e prêmios'],
    '후생·멘탈 매니저': ['Welfare & Mental Manager', '福利・メンタルマネージャー', '福利・心理經理', 'Quản lý phúc lợi & tinh thần', 'Mánager de bienestar y mentalidad', 'Gestora de bem-estar e mental'],
    '수석 협상 실장': ['Head of Negotiations', '首席交渉官', '首席談判官', 'Trưởng phòng đàm phán', 'Jefe de negociación', 'Chefe de negociação'],
    '기본 비서': ['Basic Secretary', '基本秘書', '基本秘書', 'Thư ký cơ bản', 'Secretaria básica', 'Secretária básica']
  };
  for (var nk in NAMES) {
    if (NAMES.hasOwnProperty(nk)) {
      for (var ni = 0; ni < L.length; ni++) {
        var nd = I.DICT[L[ni]] || (I.DICT[L[ni]] = {});
        nd[nk] = NAMES[nk][ni];
      }
    }
  }
  for (var rk in ROLES) {
    if (ROLES.hasOwnProperty(rk)) {
      for (var ri = 0; ri < L.length; ri++) {
        var rd = I.DICT[L[ri]] || (I.DICT[L[ri]] = {});
        rd[rk] = ROLES[rk][ri];
      }
    }
  }

  for (var l = 0; l < L.length; l++) {
    var lang = L[l], d = I.DICT[lang] || (I.DICT[lang] = {});
    for (var k in FIX) {
      if (FIX.hasOwnProperty(k)) { d[k] = FIX[k][lang] || FIX[k].en; }
    }
  }

  /* 동적 표기 — '5,000 금화' 처럼 숫자가 앞에 오는 금화 표기 */
  var PAT = {
    en: ['^(\\d[\\d,]*) 금화$', '{0} gold'],
    ja: ['^(\\d[\\d,]*) 금화$', '{0} 金貨'],
    'zh-TW': ['^(\\d[\\d,]*) 금화$', '{0} 金幣'],
    vi: ['^(\\d[\\d,]*) 금화$', '{0} vàng'],
    es: ['^(\\d[\\d,]*) 금화$', '{0} de oro'],
    pt: ['^(\\d[\\d,]*) 금화$', '{0} de ouro']
  };
  for (var p in PAT) {
    if (PAT.hasOwnProperty(p)) { I.PATT[p] = (I.PATT[p] || []).concat([PAT[p]]); }
  }
  if (I.resetIndex) { I.resetIndex(); }
})(window);
