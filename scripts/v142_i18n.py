#!/usr/bin/env python3
"""v142 — 우편함 · 공지 7개 언어 사전 생성(손번역 표).

  python3 scripts/v142_i18n.py          # js/i18n/v142-{en,ja,zhtw,vi,es,pt}.js 생성
  python3 scripts/v142_i18n.py --check  # 키 누락·한글 잔여 검사만
"""
import json, os, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
LANGS = ['en', 'ja', 'zhtw', 'vi', 'es', 'pt']
CODE = {'en': 'en', 'ja': 'ja', 'zhtw': 'zh-TW', 'vi': 'vi', 'es': 'es', 'pt': 'pt'}

# key: [en, ja, zh-TW, vi, es, pt]
T = {
    '우편함': ['Mailbox', 'メールボックス', '信箱', 'Hộp thư', 'Buzón', 'Caixa de entrada'],
    '공지': ['Notices', 'お知らせ', '公告', 'Thông báo', 'Anuncios', 'Avisos'],
    '우편함 · 공지': ['Mailbox · Notices', 'メールボックス・お知らせ', '信箱 · 公告', 'Hộp thư · Thông báo', 'Buzón · Anuncios', 'Caixa de entrada · Avisos'],
    '우편함 · 공지 열기': ['Open mailbox and notices', 'メールボックス・お知らせを開く', '開啟信箱與公告', 'Mở hộp thư và thông báo', 'Abrir buzón y anuncios', 'Abrir caixa de entrada e avisos'],
    '모두 받기': ['Claim all', 'すべて受け取る', '全部領取', 'Nhận tất cả', 'Reclamar todo', 'Resgatar tudo'],
    '받기': ['Claim', '受け取る', '領取', 'Nhận', 'Reclamar', 'Resgatar'],
    '수령 완료': ['Claimed', '受け取り済み', '已領取', 'Đã nhận', 'Reclamado', 'Resgatado'],
    '받지 않은 우편 {n}통': ['{n} mail to claim', '未受取の郵便 {n}通', '未領取信件 {n}封', '{n} thư chưa nhận', '{n} correo sin reclamar', '{n} mensagem a resgatar'],
    '받을 우편이 없습니다': ['No mail to claim', '受け取る郵便はありません', '沒有可領取的信件', 'Không có thư để nhận', 'No hay correo por reclamar', 'Não há mensagens para resgatar'],
    '공지가 없습니다': ['No notices', 'お知らせはありません', '沒有公告', 'Không có thông báo', 'No hay anuncios', 'Não há avisos'],
    '보낸이': ['From', '差出人', '寄件人', 'Người gửi', 'De', 'De'],
    '금카드 1명': ['1 gold-card player', '金カード1名', '金卡1名', '1 cầu thủ thẻ Vàng', '1 jugador de carta oro', '1 jogador de carta ouro'],
    '구단주 응원 팩 혜택 · 기간 제한 없음': ['Owner Support Pack perk · no time limit', 'オーナー応援パック特典 · 期間制限なし', '老闆應援包福利 · 無期限',
                                             'Quyền lợi Gói cổ động chủ tịch · không giới hạn thời gian', 'Ventaja del pack de apoyo · sin límite de tiempo', 'Vantagem do pacote de apoio · sem prazo'],
    '2027년 1월 10일 23:59까지': ['Until Jan 10, 2027 23:59', '2027年1月10日 23:59まで', '至2027年1月10日 23:59', 'Đến 23:59 ngày 10/01/2027', 'Hasta el 10/01/2027 23:59', 'Até 10/01/2027 23:59'],
    '선물을 열 수 없습니다': ['Could not open the gift', 'ギフトを開けませんでした', '無法開啟禮物', 'Không mở được quà', 'No se pudo abrir el regalo', 'Não foi possível abrir o presente'],
    '우편에서 {n} 금화를 받았습니다': ['Received {n} gold from mail', '郵便から金貨{n}を受け取りました', '已從信件領取金幣{n}', 'Đã nhận {n} vàng từ thư', 'Recibiste {n} de oro del correo', 'Você recebeu {n} de ouro da mensagem'],
    '우편 {n}통을 모두 받았습니다': ['Claimed all {n} mail', '郵便{n}通をすべて受け取りました', '已領取全部{n}封信件', 'Đã nhận tất cả {n} thư', 'Reclamaste todo el correo ({n})', 'Você resgatou todas as {n} mensagens'],
    '더 보기': ['Read more', '続きを読む', '查看更多', 'Xem thêm', 'Ver más', 'Ver mais'],
    '접기': ['Collapse', '閉じる', '收合', 'Thu gọn', 'Contraer', 'Recolher'],
    '금화 {n}': ['{n} gold', '金貨{n}', '金幣{n}', '{n} vàng', '{n} de oro', '{n} de ouro'],
    '선물 1개': ['1 gift', 'ギフト1個', '禮物1個', '1 món quà', '1 regalo', '1 presente'],
    '구단 사무국': ['Club Office', 'クラブ事務局', '球團辦公室', 'Văn phòng CLB', 'Oficina del club', 'Escritório do clube'],
    '운영팀': ['Operations Team', '運営チーム', '營運團隊', 'Đội vận hành', 'Equipo de operaciones', 'Equipe de operações'],
    '축하': ['Congrats', 'お祝い', '祝賀', 'Chúc mừng', 'Felicidades', 'Parabéns'],
    '이벤트': ['Event', 'イベント', '活動', 'Sự kiện', 'Evento', 'Evento'],
    '업데이트': ['Update', 'アップデート', '更新', 'Cập nhật', 'Actualización', 'Atualização'],
    '안내': ['Info', 'お知らせ', '說明', 'Thông tin', 'Info', 'Informação'],
    '보상': ['Reward', '報酬', '獎勵', 'Phần thưởng', 'Recompensa', 'Recompensa'],
    '운영 보상': ['Operations reward', '運営報酬', '營運獎勵', 'Thưởng vận hành', 'Recompensa de operaciones', 'Recompensa de operações'],
    '운영 보상이 도착했습니다.': ['An operations reward has arrived.', '運営報酬が届きました。', '營運獎勵已送達。', 'Phần thưởng vận hành đã đến.', 'Ha llegado una recompensa de operaciones.', 'Uma recompensa de operações chegou.'],
    # ── 창단 축하 우편 ──
    '새 구단 창단을 축하합니다': ['Congratulations on your new club', '新クラブ創設おめでとうございます', '恭喜成立新球團', 'Chúc mừng CLB mới của bạn', 'Felicidades por tu nuevo club', 'Parabéns pelo seu novo clube'],
    '감독님, 창단을 진심으로 축하드립니다. 이제 선물과 보상은 모두 우편함으로 도착합니다.':
        ['Coach, congratulations on founding the club. Gifts and rewards now arrive in your mailbox.',
         '監督、創設おめでとうございます。これからギフトと報酬はすべてメールボックスに届きます。',
         '教練，恭喜創隊。今後禮物與獎勵都會送到信箱。',
         'HLV, chúc mừng bạn đã thành lập CLB. Quà và phần thưởng giờ sẽ đến hộp thư.',
         'Entrenador, felicidades por fundar el club. Los regalos y recompensas llegan al buzón.',
         'Treinador, parabéns por fundar o clube. Presentes e recompensas chegam à caixa de entrada.'],
    '닫기 실수로 놓친 우편도 여기서 다시 받을 수 있어요. 상단 바 [우편함] 버튼의 빨간 배지는 새 소식입니다.':
        ['Even mail missed by closing a popup can be claimed here. The red badge on [Mailbox] means new news.',
         '閉じてしまって逃した郵便もここで受け取れます。上部の[メールボックス]の赤いバッジは新着です。',
         '即使因關閉而錯過的信件，也能在這裡重新領取。上方[信箱]按鈕的紅色徽章代表新消息。',
         'Thư lỡ mất do đóng cửa sổ vẫn nhận lại được ở đây. Huy hiệu đỏ trên [Hộp thư] là tin mới.',
         'El correo que perdiste al cerrar una ventana se puede reclamar aquí. La insignia roja de [Buzón] indica novedades.',
         'Mensagens perdidas ao fechar uma janela podem ser resgatadas aqui. O selo vermelho em [Caixa de entrada] indica novidades.'],
    # ── 오픈 기념 선물 우편 ──
    '정식 오픈 기념 · 금카드 선물': ['Launch celebration · Gold card gift', '正式オープン記念・金カードギフト', '正式開幕紀念 · 金卡禮物', 'Kỷ niệm khai trương · Quà thẻ Vàng', 'Celebración de lanzamiento · Regalo carta oro', 'Celebração de lançamento · Presente carta ouro'],
    '{name} 님 영입 완료 — 주급 0원 명예 계약으로 1군에 있습니다.':
        ['{name} joined — in the first team on an honorary zero-wage contract.',
         '{name} が加入しました — 給与0円の名誉契約で1軍にいます。',
         '{name} 已加入 — 以0薪名譽合約在一軍。',
         '{name} đã gia nhập — ở đội một với hợp đồng danh dự lương 0.',
         '{name} se unió — en el primer equipo con contrato honorífico sin sueldo.',
         '{name} entrou — no time principal com contrato honorário sem salário.'],
    '오픈 기념 선물은 구단마다 한 번입니다. 이미 받은 구단에는 다시 지급되지 않습니다.':
        ['The launch gift is once per club. Clubs that already claimed it will not receive it again.',
         'オープン記念ギフトはクラブごとに1回です。受け取り済みのクラブには再支給されません。',
         '開幕紀念禮物每個球團僅限一次，已領取的球團不會再獲得。',
         'Quà khai trương chỉ một lần cho mỗi CLB. CLB đã nhận sẽ không được cấp lại.',
         'El regalo de lanzamiento es una vez por club. Los clubes que ya lo reclamaron no lo recibirán de nuevo.',
         'O presente de lançamento é uma vez por clube. Clubes que já resgataram não o recebem de novo.'],
    '수비수·미드필더 5명 중 마음에 드는 포지션과 얼굴의 선수를 골라 1군에 영입하세요.':
        ['Pick one of the five defenders and midfielders — position and face you like — and add him to the first team.',
         '守備2・中盤3の5人から、好きなポジションと顔の選手を選んで1軍に加えましょう。',
         '從5名後衛・中場中挑選喜歡的位置與外型的球員加入一軍。',
         'Chọn 1 trong 5 hậu vệ, tiền vệ theo vị trí và gương mặt bạn thích để đưa vào đội một.',
         'Elige entre los cinco defensas y centrocampistas el que prefieras y súmalo al primer equipo.',
         'Escolha entre os cinco defensores e meio-campistas o jogador que preferir e leve-o ao time principal.'],
    '[받기]를 누르면 선수 선택 창이 열립니다. 주급 0원 명예 계약이라 구단 운영비가 늘지 않습니다.':
        ['Tap [Claim] to open the player selection. The honorary zero-wage contract adds no running cost.',
         '[受け取る]を押すと選手選択が開きます。給与0円の名誉契約なのでクラブ運営費は増えません。',
         '按下[領取]會開啟球員選擇。0薪名譽合約不會增加球團營運費。',
         'Nhấn [Nhận] để mở màn chọn cầu thủ. Hợp đồng danh dự lương 0 không làm tăng chi phí CLB.',
         'Pulsa [Reclamar] para abrir la selección. El contrato honorífico sin sueldo no aumenta los gastos.',
         'Toque [Resgatar] para abrir a seleção. O contrato honorário sem salário não aumenta as despesas.'],
    # ── v142 안내 우편 ──
    '우편함과 공지를 새로 열었습니다': ['Mailbox and notices are now open', 'メールボックスとお知らせを開きました', '全新開放信箱與公告', 'Hộp thư và thông báo đã mở', 'Abrimos el buzón y los anuncios', 'Abrimos a caixa de entrada e os avisos'],
    '선물 · 점검 보상 · 이벤트 보상을 우편함에서 한 번에 받을 수 있습니다.':
        ['Claim gifts, maintenance rewards and event rewards in one place.',
         'ギフト・メンテ報酬・イベント報酬をメールボックスでまとめて受け取れます。',
         '禮物、維護補償、活動獎勵都能在信箱一次領取。',
         'Nhận quà, bồi thường bảo trì và thưởng sự kiện ở một nơi.',
         'Reclama regalos, compensaciones de mantenimiento y recompensas de eventos en un solo lugar.',
         'Resgate presentes, compensações de manutenção e recompensas de eventos num só lugar.'],
    '공지 탭에서는 업데이트 소식과 이벤트 안내를 볼 수 있어요. 궁금한 점은 언제든 [공지]를 열어 확인해 주세요.':
        ['The Notices tab shows update news and event info. Open [Notices] anytime to check.',
         'お知らせタブでアップデート情報やイベント案内が見られます。いつでも[お知らせ]を開いて確認してください。',
         '公告分頁可查看更新消息與活動說明，隨時打開[公告]確認。',
         'Tab Thông báo có tin cập nhật và thông tin sự kiện. Mở [Thông báo] bất cứ lúc nào.',
         'La pestaña Anuncios muestra novedades y eventos. Abre [Anuncios] cuando quieras.',
         'A aba Avisos traz novidades e eventos. Abra [Avisos] quando quiser.'],
    # ── 공지 ① 우편함·공지 신설 ──
    '📬 우편함 · 공지 탭이 생겼습니다 (v142)': ['📬 Mailbox · Notices tabs added (v142)', '📬 メールボックス・お知らせタブができました (v142)', '📬 新增信箱 · 公告分頁 (v142)', '📬 Đã thêm tab Hộp thư · Thông báo (v142)', '📬 Nuevas pestañas Buzón · Anuncios (v142)', '📬 Novas abas Caixa de entrada · Avisos (v142)'],
    '선물과 보상이 이제 우편함으로 도착합니다. 닫기 실수로 놓쳐도 우편함에서 다시 받을 수 있어요.':
        ['Gifts and rewards now arrive in the mailbox. If you close a popup by mistake, claim them here again.',
         'ギフトと報酬はメールボックスに届きます。閉じて逃してもここで受け取れます。',
         '禮物與獎勵現在會送到信箱，即使誤關也能在這裡重新領取。',
         'Quà và thưởng giờ đến hộp thư. Lỡ đóng cửa sổ vẫn nhận lại được ở đây.',
         'Los regalos y recompensas llegan al buzón. Si cierras por error, reclámalos aquí.',
         'Presentes e recompensas chegam à caixa de entrada. Se fechar por engano, resgate aqui.'],
    '[받기]로 하나씩, [모두 받기]로 한 번에 받을 수 있습니다. 오픈 기념 금카드 선물도 우편함에서 영입합니다.':
        ['Claim one by one with [Claim] or all at once with [Claim all]. The launch gold-card gift is signed from the mailbox too.',
         '[受け取る]で1通ずつ、[すべて受け取る]でまとめて。オープン記念の金カードギフトもメールボックスから獲得します。',
         '用[領取]逐封領取，或用[全部領取]一次領完。開幕金卡禮物也從信箱招募。',
         'Nhận từng thư bằng [Nhận] hoặc tất cả bằng [Nhận tất cả]. Quà thẻ Vàng khai trương cũng ký từ hộp thư.',
         'Reclama una a una con [Reclamar] o todas con [Reclamar todo]. El regalo de carta oro también se ficha desde el buzón.',
         'Resgate uma a uma com [Resgatar] ou todas com [Resgatar tudo]. O presente de carta ouro também é contratado pela caixa de entrada.'],
    '공지 탭에는 업데이트 소식과 이벤트 안내를 모아 두었습니다. 상단 바 [우편함] 버튼의 빨간 배지로 새 소식을 알려 드려요.':
        ['The Notices tab collects update news and event info. The red badge on [Mailbox] tells you when something is new.',
         'お知らせタブにアップデート情報とイベント案内をまとめました。上部[メールボックス]の赤いバッジで新着が分かります。',
         '公告分頁收錄更新消息與活動說明，上方[信箱]按鈕的紅色徽章會提示新消息。',
         'Tab Thông báo tập hợp tin cập nhật và sự kiện. Huy hiệu đỏ trên [Hộp thư] báo tin mới.',
         'La pestaña Anuncios reúne novedades y eventos. La insignia roja de [Buzón] avisa de lo nuevo.',
         'A aba Avisos reúne novidades e eventos. O selo vermelho em [Caixa de entrada] avisa o que é novo.'],
    # ── 공지 ② 오픈 기념 ──
    '구단마다 한 번, 금카드 선수 1명(OVR 69 · 잠재 89 · 20세)을 영입할 수 있습니다. 주급은 0원 명예 계약입니다.':
        ['Once per club you can sign one gold-card player (OVR 69 · potential 89 · age 20) on an honorary zero-wage contract.',
         'クラブごとに1回、金カード選手1名(OVR 69・潜在89・20歳)を獲得できます。給与は0円の名誉契約です。',
         '每個球團一次，可招募1名金卡球員(OVR 69 · 潛力89 · 20歲)。薪資為0的名譽合約。',
         'Mỗi CLB một lần, ký 1 cầu thủ thẻ Vàng (OVR 69 · tiềm năng 89 · 20 tuổi) với hợp đồng danh dự lương 0.',
         'Una vez por club puedes fichar a un jugador de carta oro (OVR 69 · potencial 89 · 20 años) con contrato honorífico sin sueldo.',
         'Uma vez por clube você pode contratar um jogador de carta ouro (OVR 69 · potencial 89 · 20 anos) com contrato honorário sem salário.'],
    '수비수 2명 · 미드필더 3명 중 마음에 드는 포지션과 얼굴을 고르고 이름을 정해 주세요.':
        ['Among 2 defenders and 3 midfielders, choose the position and face you like, then set the name.',
         '守備2名・中盤3名から好きなポジションと顔を選び、名前を決めてください。',
         '從2名後衛・3名中場中挑選喜歡的位置與外型，並取個名字。',
         'Trong 2 hậu vệ và 3 tiền vệ, chọn vị trí và gương mặt bạn thích rồi đặt tên.',
         'Entre 2 defensas y 3 centrocampistas, elige la posición y el rostro que prefieras y ponle nombre.',
         'Entre 2 defensores e 3 meio-campistas, escolha a posição e o rosto que preferir e defina o nome.'],
    '2027년 1월 10일 23:59까지이며, 기간이 지나면 구단주 응원 팩을 보유한 구단이 이 혜택을 받습니다.':
        ['Available until Jan 10, 2027 23:59. Afterwards, clubs with the Owner Support Pack receive this perk.',
         '2027年1月10日23:59まで。期間後はオーナー応援パックを持つクラブがこの特典を受けられます。',
         '至2027年1月10日23:59，之後由擁有老闆應援包的球團享有此福利。',
         'Đến 23:59 ngày 10/01/2027. Sau đó, CLB có Gói cổ động chủ tịch nhận quyền lợi này.',
         'Hasta el 10/01/2027 23:59. Después, lo reciben los clubes con el pack de apoyo del propietario.',
         'Até 10/01/2027 23:59. Depois disso, clubes com o pacote de apoio do proprietário recebem o benefício.'],
    # ── 공지 ③ v141e ──
    '⚽ v141e · 경기장과 전술판을 다듬었습니다': ['⚽ v141e · Pitch and tactics board refined', '⚽ v141e・ピッチと戦術ボードを調整しました', '⚽ v141e · 調整了球場與戰術板', '⚽ v141e · Tinh chỉnh sân và bảng chiến thuật', '⚽ v141e · Campo y pizarra táctica afinados', '⚽ v141e · Campo e prancheta tática ajustados'],
    '기본(평면) 뷰에서 골키퍼가 배경 사진의 골문 앞에 정확히 섭니다. 골이 들어간 공도 사진 그물 안으로 들어갑니다.':
        ['In the default (flat) view the keeper now stands exactly in front of the goal in the background photo, and scored balls go into the photo net.',
         '基本(平面)ビューでGKが背景写真のゴール前に正確に立ち、ゴールしたボールも写真のネットに入ります。',
         '基本(平面)視圖中，門將準確站在背景照片的球門前，進球也會進入照片中的球網。',
         'Ở chế độ mặc định (phẳng), thủ môn đứng đúng trước khung thành trong ảnh nền và bóng vào lưới ảnh.',
         'En la vista básica (plana) el portero se sitúa justo ante la portería de la foto y el balón entra en la red de la imagen.',
         'Na visão padrão (plana) o goleiro fica exatamente na frente do gol da foto e a bola entra na rede da imagem.'],
    '창단 첫 감독 모달 문구를 "구단주님, 우리 팀을 이끌 초대 감독을 골라 주세요"로 다듬었습니다.':
        ['The first-coach dialog now reads "Owner, choose the inaugural head coach to lead our team".',
         '創設時の監督モーダルを「オーナー、私たちのチームを率いる初代監督を選んでください」に整えました。',
         '創隊首位教練視窗改為「老闆，請挑選帶領我們球隊的首任總教練」。',
         'Hộp thoại HLV đầu tiên đổi thành "Chủ tịch, hãy chọn HLV trưởng khai lập dẫn dắt đội."',
         'El diálogo del primer entrenador ahora dice "Propietario, elige al entrenador inaugural que lidere nuestro equipo".',
         'O diálogo do primeiro técnico agora diz "Proprietário, escolha o técnico inaugural para liderar nosso time".'],
    '마이팀 전술판은 가로로 돌아가며 ALL · CAP 배지와 이름표가 흰 선 안에 들어옵니다.':
        ['The My Team tactics board is now horizontal, and ALL · CAP badges and name tags sit inside the white lines.',
         'マイチームの戦術ボードが横向きになり、ALL・CAPバッジと名前が白線の内側に収まります。',
         '我的球隊戰術板改為橫向，ALL · CAP 徽章與名牌都在白線內。',
         'Bảng chiến thuật Đội của tôi nay nằm ngang, huy hiệu ALL · CAP và tên nằm trong vạch trắng.',
         'La pizarra de Mi equipo ahora es horizontal y las insignias ALL · CAP y los nombres quedan dentro de las líneas.',
         'A prancheta do Meu time agora é horizontal e os selos ALL · CAP e nomes ficam dentro das linhas brancas.'],
    # ── 공지 ④ v141 비서·장면 ──
    '👩‍💼 v141 · 새 비서 2명과 8대 장면 일러스트': ['👩‍💼 v141 · Two new secretaries and 8 scene illustrations', '👩‍💼 v141・新秘書2名と8つの場面イラスト', '👩‍💼 v141 · 2位新秘書與8大場景插畫', '👩‍💼 v141 · 2 thư ký mới và 8 minh họa bối cảnh', '👩‍💼 v141 · Dos nuevas secretarias y 8 ilustraciones de escenas', '👩‍💼 v141 · Duas novas secretárias e 8 ilustrações de cenas'],
    '후생·멘탈 매니저 김다정, 수석 협상 실장 차유나가 2,500원에 합류했습니다. 각 전신 5컷입니다.':
        ['Welfare & mental coach Kim Da-jeong and chief negotiator Cha Yu-na joined for 2,500 won, with five full-body cuts each.',
         '福利・メンタルマネージャーのキム・ダジョン、首席交渉室長のチャ・ユナが2,500ウォンで加入。それぞれ全身5カットです。',
         '福利・心理經理金多情、首席談判室長車由娜以2,500韓元加入，各有5張全身圖。',
         'Kim Da-jeong (phúc lợi & tinh thần) và Cha Yu-na (trưởng đàm phán) gia nhập với giá 2.500 won, mỗi người 5 ảnh toàn thân.',
         'Kim Da-jeong (bienestar y mentalidad) y Cha Yu-na (jefa de negociación) se unieron por 2.500 wones, con cinco ilustraciones de cuerpo entero cada una.',
         'Kim Da-jeong (bem-estar e mental) e Cha Yu-na (chefe de negociação) entraram por 2.500 wones, com cinco artes de corpo inteiro cada.'],
    '이적 협상 · 오피셜 입단 · 리그 우승 · 재계약 · 빅매치 · 월드컵 · 클럽 월드컵 · 감독 진급 8개 장면에 일러스트를 넣었습니다.':
        ['Illustrations added to eight scenes: transfer talks, official signing, league title, contract renewal, big match, World Cup, Club World Cup and manager promotion.',
         '移籍交渉・正式加入・リーグ優勝・再契約・ビッグマッチ・ワールドカップ・クラブW杯・監督昇進の8場面にイラストを入れました。',
         '在轉會談判・正式加盟・聯賽奪冠・續約・大賽・世界盃・俱樂部世界盃・教練晉升8個場景加入插畫。',
         'Đã thêm minh họa cho 8 cảnh: đàm phán chuyển nhượng, ký chính thức, vô địch, tái ký, đại chiến, World Cup, Club World Cup, thăng chức HLV.',
         'Se añadieron ilustraciones a 8 escenas: negociación, fichaje oficial, título de liga, renovación, partido grande, Mundial, Mundial de Clubes y ascenso de entrenador.',
         'Ilustrações adicionadas a 8 cenas: negociação, contratação oficial, título da liga, renovação, jogo grande, Copa do Mundo, Mundial de Clubes e promoção de técnico.'],
}

HEAD = '/*! 꼬마일레븐 FC v142 — {name} 사전. 📬 우편함 · 공지 탭(받기·모두 받기·수령 완료·공지 4건) · 오픈 선물 우편 연동. */\n'
FILES = {'en': 'v142-en.js', 'ja': 'v142-ja.js', 'zhtw': 'v142-zhtw.js',
         'vi': 'v142-vi.js', 'es': 'v142-es.js', 'pt': 'v142-pt.js'}
NAME = {'en': '영어(en)', 'ja': '일본어(ja)', 'zhtw': '중국어 번체(zh-TW)', 'vi': '베트남어(vi)', 'es': '스페인어(es)', 'pt': '포르투갈어(pt)'}


def body(lang, idx):
    items = []
    for k in sorted(T):
        items.append('    ' + json.dumps(k, ensure_ascii=False) + ': ' + json.dumps(T[k][idx], ensure_ascii=False))
    return ',\n'.join(items)


def main():
    check = '--check' in sys.argv
    bad = []
    for k, v in T.items():
        if len(v) != 6:
            bad.append(k)
    if bad:
        raise SystemExit('번역 개수 오류: %s' % bad)
    if check:
        for lang in LANGS:
            p = os.path.join(ROOT, 'js/i18n', FILES[lang])
            src = open(p, encoding='utf-8').read() if os.path.exists(p) else ''
            miss = [k for k in T if json.dumps(k, ensure_ascii=False) not in src]
            print(lang, 'missing', len(miss), miss[:5])
        return
    for i, lang in enumerate(LANGS):
        src = HEAD.format(name=NAME[lang]) + (
            "(function (global) {\n  var I = (global.DS || {}).I18N;\n  if (!I) { return; }\n  I.merge('%s', {\n" % CODE[lang]
        ) + body(lang, i) + "\n  });\n})(typeof window !== 'undefined' ? window : this);\n"
        p = os.path.join(ROOT, 'js/i18n', FILES[lang])
        with open(p, 'w', encoding='utf-8') as f:
            f.write(src)
        print('wrote', FILES[lang], len(T), 'keys')


main()
