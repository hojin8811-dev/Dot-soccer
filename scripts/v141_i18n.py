#!/usr/bin/env python3
"""v141 — 신규 비서 2명 + 8대 장면 문구의 7개 언어 사전(js/i18n/v141-*.js) 생성.

표의 각 줄: (한국어 원문, en, ja, zh-TW, vi, es, pt)
"""
import json, os

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

T = [
 # ── 신규 비서 2명 ──
 ('김다정', 'Kim Da-jeong', 'キム・ダジョン', '金多情', 'Kim Da-jeong', 'Kim Da-jeong', 'Kim Da-jeong'),
 ('차유나', 'Cha Yu-na', 'チャ・ユナ', '車由娜', 'Cha Yu-na', 'Cha Yu-na', 'Cha Yu-na'),
 ('후생·멘탈 매니저', 'Welfare & Mental Coach', '福利・メンタルコーチ', '福利・心理經理', 'Quản lý phúc lợi & tinh thần',
  'Mánager de bienestar y mentalidad', 'Gestora de bem-estar e mental'),
 ('수석 협상 실장', 'Chief Negotiator', '首席交渉官', '首席協商室長', 'Trưởng phòng đàm phán',
  'Jefe de negociación', 'Chefe de negociação'),
 ('푸근한 웃음으로 선수단 기를 살리는 후생·멘탈 매니저 — 무료 휴식 회복 +2',
  'A warm, soft-spoken welfare and mental coach who lifts the squad — free rest recovery +2',
  '柔らかな笑顔で選手たちを支える福利・メンタルコーチ — 無料休息の回復 +2',
  '以溫暖笑容提振全隊士氣的福利・心理經理 — 免費休息回復 +2',
  'Quản lý phúc lợi & tinh thần với nụ cười ấm áp, nâng đỡ toàn đội — hồi phục nghỉ miễn phí +2',
  'Mánager de bienestar y mentalidad de sonrisa cálida que levanta al equipo — recuperación de descanso gratis +2',
  'Gestora de bem-estar e mental de sorriso caloroso que levanta o elenco — recuperação do descanso grátis +2'),
 ('협상 테이블에서 한 발도 안 물러서는 수석 협상 실장 — 이적료를 먼저 깎고 들어온다',
  'A chief negotiator who never gives an inch at the table — she cuts the fee before you ask',
  '交渉の席で一歩も引かない首席交渉官 — 移籍金を先に削ってくる',
  '在協商桌上寸步不讓的首席協商室長 — 先把轉會費砍下來',
  'Trưởng phòng đàm phán không lùi một bước — cắt phí chuyển nhượng trước khi anh kịp hỏi',
  'Jefe de negociación que no cede ni un centímetro — recorta el traspaso antes de que preguntes',
  'Chefe de negociação que não cede um centímetro — corta a taxa antes de você pedir'),
 ('감독님, 오늘 선수들 표정부터 봤어요. 다들 괜찮아 보여요!',
  'Boss, I checked the players\' faces first thing today. They all look fine!',
  '監督、今日は選手たちの表情から見てきました。みんな大丈夫そうです！',
  '教練，我今天先看了球員們的表情。大家看起來都很好！',
  'Huấn luyện viên, hôm nay em xem nét mặt các cầu thủ trước. Ai cũng ổn!',
  'Jefe, hoy revisé primero las caras de los jugadores. ¡Todos están bien!',
  'Chefe, hoje olhei primeiro o rosto dos jogadores. Todos estão bem!'),
 ('감독님, 힘들 때는 제가 다독일게요. 오늘 한 번 쉬어 가시죠.',
  'Boss, when it gets hard I\'ll be the one to comfort you. Let\'s take one rest today.',
  '監督、つらいときは私がなぐさめます。今日は一度休みましょう。',
  '教練，辛苦的時候我來安慰您。今天就休息一次吧。',
  'Huấn luyện viên, khi khó khăn cứ để em an ủi. Hôm nay mình nghỉ một lần nhé.',
  'Jefe, cuando cueste yo le consuelo. Hoy tomemos un descanso.',
  'Chefe, quando ficar difícil eu consolo você. Hoje vamos descansar uma vez.'),
 ('감독님, 협상은 제가 나갑니다. 값은 제가 깎아 올게요.',
  'Boss, I\'ll take the negotiations. I\'ll come back with the price cut.',
  '監督、交渉は私が出ます。値は削ってきます。',
  '教練，協商由我出面。價格我來砍。',
  'Huấn luyện viên, đàm phán để em lo. Em sẽ cắt giá mang về.',
  'Jefe, las negociaciones las llevo yo. Volveré con el precio rebajado.',
  'Chefe, a negociação é comigo. Volto com o preço cortado.'),
 ('감독님, 상대가 먼저 지쳤습니다. 지금 밀면 값이 내려갑니다.',
  'Boss, they blinked first. Push now and the price drops.',
  '監督、相手が先に参りました。今押せば値が下がります。',
  '教練，對方先撐不住了。現在施壓價格就會降。',
  'Huấn luyện viên, đối phương xuống trước rồi. Ép ngay là giá giảm.',
  'Jefe, ellos cedieron primero. Si apretamos ahora, baja el precio.',
  'Chefe, eles cederam primeiro. Se apertarmos agora, o preço cai.'),
 ('경기 수익 +8%', 'Match income +8%', '試合収益 +8%', '比賽收益 +8%', 'Doanh thu trận +8%',
  'Ingresos por partido +8%', 'Receita de jogo +8%'),
 ('경기 후 컨디션 회복 +2', 'Post-match condition recovery +2', '試合後のコンディション回復 +2',
  '賽後體能恢復 +2', 'Hồi phục thể lực sau trận +2', 'Recuperación de forma tras el partido +2',
  'Recuperação de condição pós-jogo +2'),
 ('훈련 성장 +6%', 'Training growth +6%', '練習成長 +6%', '訓練成長 +6%', 'Tăng trưởng luyện tập +6%',
  'Crecimiento de entrenamiento +6%', 'Crescimento de treino +6%'),
 ('이적 영입 할인 8%', 'Transfer signing discount 8%', '移籍獲得の割引 8%', '轉會引進折扣 8%',
  'Giảm giá chuyển nhượng 8%', 'Descuento en fichajes 8%', 'Desconto em contratações 8%'),
 ('팬 획득 +10%', 'Fan gain +10%', 'ファン獲得 +10%', '球迷獲得 +10%', 'Tăng người hâm mộ +10%',
  'Ganancia de aficionados +10%', 'Ganho de torcedores +10%'),
 ('스페셜 비서는 누구나 경기 수익 +5%(v141 신규 2명은 +8%)가 늘 켜지고, 저마다 개성 효과가 붙습니다(신규 2명은 2줄). 포메이션과 상관없이 항상 적용됩니다. 보유한 스페셜 비서 수만큼 경기 수익·경기 EXP가 한 명당 +2%씩 더 누적됩니다(장착한 비서와 별개). 기본 비서(강준호)는 무료입니다.',
  'Every special secretary keeps match income +5% on (the two v141 additions +8%), plus their own trait effect (the new two have two lines). Always on, regardless of formation. Each special secretary you own adds a further +2% match income and +2% match EXP (separate from the equipped one). The basic secretary (Kang Jun-ho) is free.',
  'スペシャル秘書は誰でも試合収益 +5%（v141の新規2名は +8%）が常時オンになり、個性効果が付きます（新規2名は2行）。フォーメーションに関係なく常に適用。保有している人数分だけ試合収益・試合EXPが1名につき +2% ずつ加算されます（装着した秘書とは別）。基本秘書（カン・ジュノ）は無料です。',
  '所有特級秘書皆常時享有比賽收益 +5%（v141 新增 2 位為 +8%），並各有個性效果（新增 2 位為 2 行）。不受陣型影響，永遠生效。每持有一位特級秘書，額外累積比賽收益 +2%、比賽 EXP +2%（與裝備中的秘書分開計算）。基本秘書（姜俊昊）免費。',
  'Mọi thư ký đặc biệt luôn bật doanh thu trận +5% (hai người mới v141 là +8%) và có hiệu ứng riêng (hai người mới có 2 dòng). Luôn áp dụng bất kể sơ đồ. Mỗi thư ký đặc biệt sở hữu cộng thêm +2% doanh thu và +2% EXP trận (tách khỏi người đang dùng). Thư ký cơ bản (Kang Jun-ho) miễn phí.',
  'Toda secretaria especial mantiene ingresos de partido +5% (las dos nuevas de v141 +8%), más su efecto propio (las nuevas tienen dos líneas). Siempre activo, sin importar la formación. Cada secretaria especial que poseas suma +2% de ingresos y +2% de EXP de partido (aparte de la equipada). La secretaria básica (Kang Jun-ho) es gratis.',
  'Toda secretária especial mantém receita de jogo +5% (as duas novas da v141 +8%), mais o efeito próprio (as novas têm duas linhas). Sempre ativo, qualquer formação. Cada secretária especial que você possui soma +2% de receita e +2% de EXP de jogo (à parte da equipada). A secretária básica (Kang Jun-ho) é grátis.'),
 (' 스페셜 비서는 상점에서 한 명씩 해금합니다(1,900원 · v141 신규 2명 2,500원).',
  ' Special secretaries unlock one by one in the shop (₩1,900 · the two v141 additions ₩2,500).',
  ' スペシャル秘書はショップで1名ずつ解放します（1,900ウォン · v141の新規2名は2,500ウォン）。',
  ' 特級秘書可在商店逐一解鎖（1,900 韓元 · v141 新增 2 位 2,500 韓元）。',
  ' Thư ký đặc biệt mở từng người trong cửa hàng (1.900 won · hai người mới v141 2.500 won).',
  ' Las secretarias especiales se desbloquean una a una en la tienda (1.900 wones · las dos nuevas de v141, 2.500).',
  ' As secretárias especiais são liberadas uma a uma na loja (₩1.900 · as duas novas da v141, ₩2.500).'),
 ('스페셜 비서 13명', '13 special secretaries', 'スペシャル秘書13名', '特級秘書 13 位',
  '13 thư ký đặc biệt', '13 secretarias especiales', '13 secretárias especiais'),
 ('비서실 잠금 슬롯과 그대로 연결됩니다. 사면 그 자리에서 해금되고, 보고·브리핑 대사와 일러스트가 바뀝니다. 누구나 경기 수익 +5%가 늘 켜지고 저마다 개성 효과가 붙습니다(포메이션 조건 없음 · v141 신규 2명은 +8%에 개성 2줄). 인당 ',
  'Linked straight to the locked slots in the secretary room. Buying unlocks her on the spot and changes the reports, briefing lines and art. Everyone keeps match income +5% with a trait effect (no formation condition · the two v141 additions give +8% and two trait lines). Each ',
  '秘書室のロック枠とそのままつながります。買うとその場で解放され、報告・ブリーフィングの台詞とイラストが変わります。誰でも試合収益 +5%が常時オンで個性効果が付きます（フォーメーション条件なし · v141の新規2名は +8% と個性2行）。1名 ',
  '與秘書室的鎖定欄位直接連動。購買後立即解鎖，報告、簡報台詞與插畫隨之更換。所有秘書皆常時比賽收益 +5%，並有個性效果（無陣型條件 · v141 新增 2 位為 +8% 與個性 2 行）。每位 ',
  'Liên kết trực tiếp với ô khóa trong phòng thư ký. Mua là mở ngay, đổi lời báo cáo, briefing và ảnh. Ai cũng giữ doanh thu trận +5% kèm hiệu ứng riêng (không điều kiện sơ đồ · hai người mới v141 +8% và 2 dòng riêng). Mỗi người ',
  'Conectado directo a los huecos bloqueados de la sala de secretarias. Al comprar se desbloquea al momento y cambian los informes, las frases de briefing y el arte. Todas mantienen ingresos de partido +5% con un efecto propio (sin condición de formación · las dos nuevas de v141 dan +8% y dos líneas). Cada una ',
  'Ligado direto aos espaços bloqueados da sala das secretárias. Comprar libera na hora e muda os relatórios, as falas de briefing e a arte. Todas mantêm receita de jogo +5% com efeito próprio (sem condição de formação · as duas novas da v141 dão +8% e duas linhas). Cada uma '),
 (' · v141 신규 2명 ', ' · the two v141 additions ', ' · v141の新規2名 ', ' · v141 新增 2 位 ',
  ' · hai người mới v141 ', ' · las dos nuevas de v141 ', ' · as duas novas da v141 '),
 (' · 기본 비서(강준호)는 무료.', ' · the basic secretary (Kang Jun-ho) is free.',
  ' · 基本秘書（カン・ジュノ）は無料。', ' · 基本秘書（姜俊昊）免費。',
  ' · thư ký cơ bản (Kang Jun-ho) miễn phí.', ' · la secretaria básica (Kang Jun-ho) es gratis.',
  ' · a secretária básica (Kang Jun-ho) é grátis.'),
 ('기본 비서', 'Basic secretary', '基本秘書', '基本秘書', 'Thư ký cơ bản', 'Secretaria básica', 'Secretária básica'),
 ('스페셜 13명은 상점에서 1,900원~(v141 신규 2명 2,500원).',
  '13 special ones from ₩1,900 in the shop (the two v141 additions ₩2,500).',
  'スペシャル13名はショップで1,900ウォン〜（v141の新規2名は2,500ウォン）。',
  '特級 13 位在商店 1,900 韓元起（v141 新增 2 位 2,500 韓元）。',
  '13 người đặc biệt từ 1.900 won trong cửa hàng (hai người mới v141 2.500 won).',
  '13 especiales desde 1.900 wones en la tienda (las dos nuevas de v141, 2.500).',
  '13 especiais a partir de ₩1.900 na loja (as duas novas da v141, ₩2.500).'),
 # ── 8대 장면 배지·제목 ──
 ('이적 협상', 'Transfer talks', '移籍交渉', '轉會協商', 'Đàm phán chuyển nhượng', 'Negociación', 'Negociação'),
 ('협상 테이블 — 밀당의 시간', 'The negotiating table', '交渉のテーブル — 駆け引きの時間', '協商桌 — 拉鋸的時刻',
  'Bàn đàm phán — lúc mặc cả', 'La mesa de negociación', 'A mesa de negociação'),
 ('오피셜', 'OFFICIAL', 'オフィシャル', '官方', 'Chính thức', 'Oficial', 'Oficial'),
 ('영입 확정 — 유니폼을 들고', 'Signed — holding the shirt', '獲得決定 — ユニフォームを掲げて', '簽約確定 — 舉起球衣',
  'Ký hợp đồng — nâng áo đấu', 'Fichaje cerrado — con la camiseta', 'Contratado — com a camisa'),
 ('우승', 'Champions', '優勝', '冠軍', 'Vô địch', 'Campeón', 'Campeão'),
 ('트로피를 들다', 'Lifting the trophy', 'トロフィーを掲げる', '舉起獎盃', 'Nâng cúp', 'Levantar el trofeo', 'Erguer o troféu'),
 ('계약', 'Contract', '契約', '合約', 'Hợp đồng', 'Contrato', 'Contrato'),
 ('감독 계약서에 서명하다', 'Signing the manager contract', '監督契約書にサインする', '簽下總教練合約',
  'Ký hợp đồng huấn luyện viên', 'Firmar el contrato de entrenador', 'Assinar o contrato de técnico'),
 ('빅매치', 'Big match', 'ビッグマッチ', '大賽', 'Trận lớn', 'Partido grande', 'Jogo grande'),
 ('터널을 걸어 나가는 시간', 'Walking out of the tunnel', 'トンネルを抜ける時間', '走出通道的時刻',
  'Bước ra khỏi đường hầm', 'Saliendo del túnel', 'Saindo do túnel'),
 ('월드컵', 'World Cup', 'ワールドカップ', '世界盃', 'World Cup', 'Mundial', 'Copa do Mundo'),
 ('태극기 앞에 서다', 'Standing before the flag', '太極旗の前に立つ', '站在太極旗前', 'Đứng trước lá cờ',
  'Ante la bandera', 'Diante da bandeira'),
 ('클럽 월드컵', 'Club World Cup', 'クラブワールドカップ', '俱樂部世界盃', 'Club World Cup',
  'Mundial de Clubes', 'Mundial de Clubes'),
 ('세계 무대로 나가다', 'Onto the world stage', '世界の舞台へ', '走向世界舞台', 'Ra sân khấu thế giới',
  'Al escenario mundial', 'Ao palco mundial'),
 ('진급', 'Promotion', '昇進', '晉升', 'Thăng cấp', 'Ascenso', 'Promoção'),
 ('감독 등급 승급 — 시상식', 'Manager grade promotion', '監督等級の昇格 — 表彰式', '總教練等級晉升 — 頒獎',
  'Nâng hạng huấn luyện viên', 'Ascenso de categoría de entrenador', 'Promoção de categoria de técnico'),
 # ── 배너 라벨·제목 ──
 ('감독 승급', 'Manager promotion', '監督昇格', '總教練晉升', 'Nâng hạng HLV', 'Ascenso de entrenador', 'Promoção de técnico'),
 ('FA컵 결승 출정', 'FA Cup final', 'FAカップ決勝へ', 'FA 盃決賽出征', 'Chung kết FA Cup', 'Final de la FA Cup', 'Final da FA Cup'),
 ('오늘, 트로피까지 90분', '90 minutes to the trophy', '今日、トロフィーまで90分', '今天，距離獎盃 90 分鐘',
  'Hôm nay, 90 phút tới cúp', 'Hoy, 90 minutos al trofeo', 'Hoje, 90 minutos até o troféu'),
 ('월드컵 출정', 'World Cup send-off', 'ワールドカップ出陣', '世界盃出征', 'Lên đường dự World Cup',
  'Salida al Mundial', 'Embarque para a Copa'),
 ('대표팀 감독 제안', 'National team offer', '代表チーム監督の提案', '國家隊總教練邀請',
  'Lời mời dẫn dắt đội tuyển', 'Oferta de selección', 'Convite para a seleção'),
 ('감독 취임', 'New manager', '監督就任', '總教練就任', 'Nhậm chức HLV', 'Nuevo entrenador', 'Novo técnico'),
 ('재계약', 'Renewal', '再契約', '續約', 'Gia hạn', 'Renovación', 'Renovação'),
 ('계약서에 사인하는 자리', 'Putting pen to paper', '契約書にサインする席', '在合約上簽字的時刻',
  'Khoảnh khắc ký hợp đồng', 'Firmando el contrato', 'Assinando o contrato'),
 ('시즌 챔피언 — 트로피를 들다', 'Season champions — lifting the trophy', 'シーズンチャンピオン — トロフィーを掲げる',
  '賽季冠軍 — 舉起獎盃', 'Vô địch mùa giải — nâng cúp', 'Campeón de la temporada — levantando el trofeo',
  'Campeão da temporada — erguendo o troféu'),
 ('승격 — 더 높은 무대로', 'Promotion — to a higher stage', '昇格 — より高い舞台へ', '升級 — 走向更高的舞台',
  'Thăng hạng — lên sân khấu cao hơn', 'Ascenso — a un escenario mayor', 'Acesso — a um palco maior'),
 # ── 오피셜 입단 카드 ──
 ('✍️ 오피셜 — ', '✍️ OFFICIAL — ', '✍️ オフィシャル — ', '✍️ 官方 — ', '✍️ Chính thức — ', '✍️ Oficial — ', '✍️ Oficial — '),
 (' 입단', ' signs', ' 入団', ' 加盟', ' gia nhập', ' ficha', ' assina'),
 ('📜 감독 선임 — ', '📜 NEW MANAGER — ', '📜 監督就任 — ', '📜 總教練就任 — ', '📜 Bổ nhiệm HLV — ',
  '📜 NUEVO ENTRENADOR — ', '📜 NOVO TÉCNICO — '),
 (' 취임', ' takes charge', ' 就任', ' 就任', ' nhậm chức', ' asume el cargo', ' assume o cargo'),
 ('포지션 · 나이', 'Position · Age', 'ポジション・年齢', '位置・年齡', 'Vị trí · Tuổi', 'Posición · Edad', 'Posição · Idade'),
 ('OVR · 잠재', 'OVR · Potential', 'OVR・潜在', 'OVR・潛力', 'OVR · Tiềm năng', 'OVR · Potencial', 'OVR · Potencial'),
 ('이적료', 'Transfer fee', '移籍金', '轉會費', 'Phí chuyển nhượng', 'Traspaso', 'Taxa de transferência'),
 ('주급', 'Wage', '週給', '週薪', 'Lương tuần', 'Salario semanal', 'Salário semanal'),
 ('감독', 'Manager', '監督', '總教練', 'Huấn luyện viên', 'Entrenador', 'Técnico'),
 ('계약금', 'Contract fee', '契約金', '簽約金', 'Phí hợp đồng', 'Prima de contrato', 'Luvas'),
 ('지휘 대형', 'Formation', '指揮システム', '指揮陣型', 'Sơ đồ chiến thuật', 'Formación', 'Formação'),
 ('확인 — 라커룸으로', 'OK — to the dressing room', '確認 — ロッカールームへ', '確認 — 前往更衣室',
  'Xác nhận — vào phòng thay đồ', 'OK — al vestuario', 'OK — para o vestiário'),
]


def js_str(s):
    return json.dumps(s, ensure_ascii=False)


def main():
    hdr = {
        'en': 'en', 'ja': 'ja', 'zhtw': 'zh-TW', 'vi': 'vi', 'es': 'es', 'pt': 'pt'
    }
    labels = {'en': '영어(en)', 'ja': '일본어(ja)', 'zhtw': '중국어 번체(zh-TW)', 'vi': '베트남어(vi)',
              'es': '스페인어(es)', 'pt': '포르투갈어(pt)'}
    idx = {'en': 1, 'ja': 2, 'zhtw': 3, 'vi': 4, 'es': 5, 'pt': 6}
    for f, lang in hdr.items():
        rows = []
        for row in T:
            ko = row[0]
            val = row[idx[f]]
            rows.append('    %s: %s' % (js_str(ko), js_str(val)))
        body = ',\n'.join(rows)
        out = ('/*! 꼬마일레븐 FC v141 — %s 사전. 신규 스페셜 비서 2명(김다정·차유나 · 2,500원) · 8대 장면 일러스트(협상·오피셜·우승·계약·빅매치·월드컵·클럽 월드컵·진급). */\n'
               '(function (global) {\n'
               '  var I = (global.DS || {}).I18N;\n'
               '  if (!I) { return; }\n'
               '  I.merge(%s, {\n%s\n  });\n'
               '})(typeof window !== \'undefined\' ? window : this);\n') % (labels[f], js_str(lang), body)
        p = os.path.join(REPO, 'js', 'i18n', 'v141-%s.js' % f)
        open(p, 'w', encoding='utf-8').write(out)
        print('wrote', p, len(T), 'entries')


if __name__ == '__main__':
    main()
