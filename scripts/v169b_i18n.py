#!/usr/bin/env python3
"""v169b 사전 6개 언어 파일 생성 — 키는 코드(js/game.js)에 있는 한국어 문장 그대로.
   순서가 어긋나면 번역이 엉뚱한 키에 붙으므로, [(한국어, {언어: 번역})] 한 표로만 관리한다.
   python3 scripts/v169b_i18n.py
"""
import json, os

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SRC = open(os.path.join(ROOT, 'js/game.js'), encoding='utf-8').read()

ROWS = [
 # ── 밀당: 이긴 라운드
 ('구단이 "이 정도면 보내겠습니다" — 이적료를 깎아 줬습니다.', {
   'en': "The club says \"at this price we'd let him go\" — they cut the fee.",
   'ja': "「この額なら出します」とクラブが譲歩 — 移籍金を下げてくれました。",
   'zhtw': "球隊說「這個價錢就放人」— 轉會費降下來了。",
   'vi': "CLB nói \"với giá này chúng tôi để đi\" — họ đã giảm phí chuyển nhượng.",
   'es': "El club dice «a este precio lo dejamos ir» — bajaron el traspaso.",
   'pt': "O clube diz «por este valor nós liberamos» — baixaram a transferência."}),
 ('에이전트가 "조금만 맞춰 주시죠" — 조건을 낮춰 왔습니다.', {
   'en': "The agent says \"meet us a little\" — the terms came down.",
   'ja': "代理人が「少し合わせてください」と条件を下げてきました。",
   'zhtw': "經紀人說「請稍微配合一下」— 條件降下來了。",
   'vi': "Người đại diện nói \"hãy linh động một chút\" — điều kiện đã hạ xuống.",
   'es': "El agente dice «ajústenos un poco» — bajaron las condiciones.",
   'pt': "O agente diz «ajuste um pouco» — as condições caíram."}),
 ('다른 구단 제안을 견줘 보더니 상대가 값을 내렸습니다.', {
   'en': "After weighing another club's offer, they lowered the price.",
   'ja': "他クラブの提示と比べて、相手が値を下げました。",
   'zhtw': "比較了其他球隊的報價後，對方降價了。",
   'vi': "Sau khi so với đề nghị của CLB khác, họ đã hạ giá.",
   'es': "Tras comparar con la oferta de otro club, bajaron el precio.",
   'pt': "Depois de comparar com a proposta de outro clube, baixaram o valor."}),
 ('선수가 새 구단 비전에 끌려 이적료를 양보하게 했습니다.', {
   'en': "The player is drawn to the new club's vision and gave up part of the fee.",
   'ja': "選手が新しいクラブのビジョンに惹かれ、移籍金を譲りました。",
   'zhtw': "球員被新球隊的願景吸引，讓出了部分轉會費。",
   'vi': "Cầu thủ bị tầm nhìn của CLB mới thu hút và nhượng bộ phần phí.",
   'es': "El jugador, atraído por el proyecto, cedió parte del traspaso.",
   'pt': "O jogador, atraído pelo projeto, abriu mão de parte do valor."}),
 ('감독이 "여기서 시작하죠" — 계약금을 깎아 줬습니다.', {
   'en': "The manager says \"let's start here\" — he cut his signing fee.",
   'ja': "監督が「ここから始めましょう」と契約金を下げてくれました。",
   'zhtw': "教練說「就從這裡開始吧」— 簽約金降下來了。",
   'vi': "HLV nói \"bắt đầu từ đây nhé\" — ông ấy đã giảm phí ký hợp đồng.",
   'es': "El entrenador dice «empecemos aquí» — rebajó su prima de fichaje.",
   'pt': "O técnico diz «vamos começar por aqui» — reduziu as luvas."}),
 ('감독이 구단 계획을 듣고 조건을 낮춰 왔습니다.', {
   'en': "After hearing the club's plan, the manager lowered his terms.",
   'ja': "監督がクラブの計画を聞いて条件を下げてきました。",
   'zhtw': "教練聽完球隊計畫後，條件降下來了。",
   'vi': "Nghe kế hoạch của CLB xong, HLV đã hạ điều kiện.",
   'es': "Tras escuchar el plan del club, el entrenador bajó sus condiciones.",
   'pt': "Ouvindo o plano do clube, o técnico baixou as condições."}),
 ('다른 구단 제안을 견줘 보더니 계약금이 내려왔습니다.', {
   'en': "After weighing another club's offer, the signing fee came down.",
   'ja': "他クラブの提示と比べて、契約金が下がりました。",
   'zhtw': "比較了其他球隊的報價後，簽約金降下來了。",
   'vi': "So với đề nghị của CLB khác, phí ký hợp đồng đã giảm.",
   'es': "Tras comparar con otro club, la prima de fichaje bajó.",
   'pt': "Comparando com outro clube, as luvas caíram."}),
 # ── 밀당: 진 라운드(원가 유지)
 ('구단이 "이 금액으론 안 됩니다" — 표시가에서 못 내려왔습니다.', {
   'en': "The club says \"this fee won't do\" — they would not go below the asking price.",
   'ja': "クラブが「この額では無理です」 — 表示価格から下げられませんでした。",
   'zhtw': "球隊說「這個金額不行」— 沒能低於標價。",
   'vi': "CLB nói \"mức này không được\" — không thể xuống dưới giá niêm yết.",
   'es': "El club dice «con esta cifra no» — no bajaron del precio de salida.",
   'pt': "O clube diz «com esse valor não» — não baixaram do preço pedido."}),
 ('에이전트가 "지금은 때가 아닙니다" — 값을 그대로 유지합니다.', {
   'en': "The agent says \"now is not the time\" — the price stays as it is.",
   'ja': "代理人が「今は時期ではない」 — 値はそのままです。",
   'zhtw': "經紀人說「現在不是時候」— 價格維持不變。",
   'vi': "Người đại diện nói \"chưa phải lúc\" — giá giữ nguyên.",
   'es': "El agente dice «no es el momento» — el precio se mantiene.",
   'pt': "O agente diz «não é o momento» — o valor se mantém."}),
 ('다른 구단이 더 큰 금액을 불렀다며 버팁니다.', {
   'en': "Another club has bid higher, so they are holding firm.",
   'ja': "他クラブがより高額を提示したとして粘っています。",
   'zhtw': "以其他球隊出價更高為由堅持不讓。",
   'vi': "Họ viện cớ CLB khác trả cao hơn nên giữ giá.",
   'es': "Se mantienen firmes alegando una oferta mayor de otro club.",
   'pt': "Seguem firmes alegando proposta maior de outro clube."}),
 ('선수가 "조금 더 생각해 보겠다"며 값을 지키고 있습니다.', {
   'en': "The player says he will think it over — the price stands.",
   'ja': "選手が「もう少し考えたい」と値を守っています。",
   'zhtw': "球員說「再考慮一下」，守住價格。",
   'vi': "Cầu thủ nói \"để tôi nghĩ thêm\" — giá vẫn giữ nguyên.",
   'es': "El jugador dice que lo pensará — el precio se mantiene.",
   'pt': "O jogador diz que vai pensar — o valor se mantém."}),
 ('감독이 "계약금은 그대로여야 합니다" — 조건을 유지합니다.', {
   'en': "The manager says \"the fee has to stay\" — the terms hold.",
   'ja': "監督が「契約金はそのまま」 — 条件を維持します。",
   'zhtw': "教練說「簽約金必須維持」— 條件不變。",
   'vi': "HLV nói \"phí ký phải giữ nguyên\" — điều kiện không đổi.",
   'es': "El entrenador dice «la prima debe mantenerse» — las condiciones siguen igual.",
   'pt': "O técnico diz «as luvas têm de ficar» — as condições seguem."}),
 ('다른 구단 제안을 이유로 버팁니다.', {
   'en': "He is holding firm, citing another club's offer.",
   'ja': "他クラブの提示を理由に粘っています。",
   'zhtw': "以其他球隊的報價為由堅持不讓。",
   'vi': "Ông ấy viện cớ đề nghị của CLB khác nên giữ giá.",
   'es': "Se mantiene firme alegando la oferta de otro club.",
   'pt': "Segue firme alegando a proposta de outro clube."}),
 ('감독이 "구단 계획을 더 보고 싶다"며 값을 지키고 있습니다.', {
   'en': "The manager wants to see more of the club's plan — the price stands.",
   'ja': "監督が「クラブの計画をもっと見たい」と値を守っています。",
   'zhtw': "教練說「想再看看球隊計畫」，守住價格。",
   'vi': "HLV nói \"muốn xem thêm kế hoạch CLB\" — giá giữ nguyên.",
   'es': "El entrenador quiere ver más del plan — el precio se mantiene.",
   'pt': "O técnico quer ver mais do plano — o valor se mantém."}),
 # ── 밀당: 안내·버튼
 ('상대와 접촉합니다. 등급·OVR에 따라 {n}번까지 밀당할 수 있습니다 — 이길 때마다 이적료가 5~15% 내려가고, 지면 그 값 그대로입니다. 표시가보다 오르지는 않습니다. 마지막에 도장을 찍으면 영입이 확정됩니다.', {
   'en': "You make contact. Depending on rarity and OVR you can haggle up to {n} time(s) — each round you win cuts the fee by 5-15%, and a loss leaves it as it is. It never rises above the asking price. Stamp at the end to complete the signing.",
   'ja': "相手と接触します。レア度・OVRに応じて最大{n}回まで駆け引きできます — 勝つたびに移籍金が5~15%下がり、負けたらそのままです。表示価格より上がることはありません。最後に判を押すと獲得が確定します。",
   'zhtw': "與對方接觸。依稀有度・OVR 最多可議價 {n} 次 — 每贏一次轉會費降 5~15%，輸了就維持原價。絕不會高於標價。最後蓋章即完成簽約。",
   'vi': "Bạn liên hệ với đối phương. Tùy độ hiếm và OVR, có thể mặc cả tối đa {n} lần — mỗi lần thắng, phí chuyển nhượng giảm 5~15%, thua thì giữ nguyên. Không bao giờ cao hơn giá niêm yết. Đóng dấu ở cuối để hoàn tất chiêu mộ.",
   'es': "Contactas con la otra parte. Según rareza y OVR puedes regatear hasta {n} vez/veces — cada ronda ganada rebaja el traspaso un 5-15% y la perdida lo deja igual. Nunca sube por encima del precio de salida. Sella al final para cerrar el fichaje.",
   'pt': "Você faz contato. Conforme raridade e OVR, dá para pechinchar até {n} vez(es) — cada rodada ganha corta 5-15% do valor e a perdida mantém. Nunca sobe acima do preço pedido. Carimbe no fim para fechar a contratação."}),
 ('상대와 접촉합니다. 등급·OVR에 따라 {n}번까지 밀당할 수 있습니다 — 이길 때마다 계약금이 5~15% 내려가고, 지면 그 값 그대로입니다. 표시가보다 오르지는 않습니다. 마지막에 도장을 찍으면 선임이 확정됩니다.', {
   'en': "You make contact. Depending on rarity and OVR you can haggle up to {n} time(s) — each round you win cuts the signing fee by 5-15%, and a loss leaves it as it is. It never rises above the asking price. Stamp at the end to complete the appointment.",
   'ja': "相手と接触します。レア度・OVRに応じて最大{n}回まで駆け引きできます — 勝つたびに契約金が5~15%下がり、負けたらそのままです。表示価格より上がることはありません。最後に判を押すと就任が確定します。",
   'zhtw': "與對方接觸。依稀有度・OVR 最多可議價 {n} 次 — 每贏一次簽約金降 5~15%，輸了就維持原價。絕不會高於標價。最後蓋章即完成聘任。",
   'vi': "Bạn liên hệ với đối phương. Tùy độ hiếm và OVR, có thể mặc cả tối đa {n} lần — mỗi lần thắng, phí ký hợp đồng giảm 5~15%, thua thì giữ nguyên. Không bao giờ cao hơn giá niêm yết. Đóng dấu ở cuối để hoàn tất bổ nhiệm.",
   'es': "Contactas con la otra parte. Según rareza y OVR puedes regatear hasta {n} vez/veces — cada ronda ganada rebaja la prima un 5-15% y la perdida la deja igual. Nunca sube por encima del precio de salida. Sella al final para cerrar el nombramiento.",
   'pt': "Você faz contato. Conforme raridade e OVR, dá para pechinchar até {n} vez(es) — cada rodada ganha corta 5-15% das luvas e a perdida mantém. Nunca sobe acima do preço pedido. Carimbe no fim para fechar a nomeação."}),
 ('표시가 그대로', {
   'en': "Asking price kept", 'ja': "表示価格のまま", 'zhtw': "維持標價",
   'vi': "Giữ giá niêm yết", 'es': "Precio de salida mantenido", 'pt': "Preço pedido mantido"}),
 ('표시가', {
   'en': "Asking", 'ja': "表示価格", 'zhtw': "標價",
   'vi': "Giá niêm yết", 'es': "Precio de salida", 'pt': "Preço pedido"}),
 ('한 번 더 밀기', {
   'en': "Push once more", 'ja': "もう一度押す", 'zhtw': "再推一次",
   'vi': "Đẩy thêm một lần", 'es': "Insistir una vez más", 'pt': "Insistir mais uma vez"}),
 ('이 가격으로 도장', {
   'en': "Stamp at this price", 'ja': "この価格で判を押す", 'zhtw': "以這個價格蓋章",
   'vi': "Đóng dấu với giá này", 'es': "Sellar a este precio", 'pt': "Carimbar por este valor"}),
 # ── 하프타임 추천서
 ('컨디션 우선 · 경기 중 체력·평점·경고를 함께 봐 최대 {n}명 · 같은 자리(◎) 벤치를 먼저, 없으면 비슷한 자리(○)·인접 자리(△) 미출전 벤치를 1:1로 붙였습니다', {
   'en': "Condition first · stamina, rating and cards in play, up to {n} players · same slot (◎) bench first, otherwise a similar (○) or adjacent (△) bench player, 1:1",
   'ja': "コンディション優先 · 試合中の体力・評価・警告も見て最大{n}人 · 同じ位置(◎)のベンチを優先し、なければ近い位置(○)・隣接位置(△)の未出場ベンチと1:1で入れ替えます",
   'zhtw': "以體能為先 · 同時看比賽中的體力・評分・警告，最多 {n} 人 · 先換同位置(◎)的替補，沒有就換相近位置(○)・鄰接位置(△)的未出賽替補，1:1 替換",
   'vi': "Ưu tiên thể lực · nhìn cả thể lực・điểm・thẻ trong trận, tối đa {n} người · ưu tiên dự bị đúng vị trí (◎), nếu không có thì dự bị vị trí tương tự (○)・liền kề (△), thay 1:1",
   'es': "Condición primero · mirando también resistencia, nota y tarjetas, hasta {n} jugadores · primero el banquillo de la misma posición (◎), si no hay, uno similar (○) o adyacente (△), 1:1",
   'pt': "Condição primeiro · olhando também fôlego, nota e cartões, até {n} jogadores · primeiro o banco da mesma posição (◎), se não houver, um similar (○) ou adjacente (△), 1:1"}),
 # ── 협상 시트 제목·배너(영어 화면 로마자 표기·오역 제거)
 ('영입 협상 · 선수', {
   'en': "Transfer talks · Player", 'ja': "獲得交渉・選手", 'zhtw': "轉會談判・球員",
   'vi': "Đàm phán chiêu mộ · Cầu thủ", 'es': "Negociación · Jugador", 'pt': "Negociação · Jogador"}),
 ('영입 협상 · 감독', {
   'en': "Transfer talks · Manager", 'ja': "獲得交渉・監督", 'zhtw': "轉會談判・教練",
   'vi': "Đàm phán chiêu mộ · HLV", 'es': "Negociación · Entrenador", 'pt': "Negociação · Técnico"}),
 ('보유 자금', {
   'en': "Funds", 'ja': "保有資金", 'zhtw': "持有資金",
   'vi': "Quỹ hiện có", 'es': "Fondos", 'pt': "Fundos"}),
 ('협상 테이블 — 밀당의 시간', {
   'en': "Negotiation table — haggling time", 'ja': "交渉テーブル — 駆け引きの時間", 'zhtw': "談判桌 — 議價時間",
   'vi': "Bàn đàm phán — giờ mặc cả", 'es': "Mesa de negociación — hora de regatear", 'pt': "Mesa de negociação — hora de pechinchar"}),
]

LANGS = ['en', 'ja', 'zhtw', 'vi', 'es', 'pt']
HEAD = {'en': '영어(en)', 'ja': '일본어(ja)', 'zhtw': '중국어 번체(zhtw)', 'vi': '베트남어(vi)', 'es': '스페인어(es)', 'pt': '포르투갈어(pt)'}

bad = [k for k, _ in ROWS if k not in SRC]
if bad:
    raise SystemExit('코드에 없는 키: ' + json.dumps(bad, ensure_ascii=False))
for k, m in ROWS:
    for lang in LANGS:
        if lang not in m:
            raise SystemExit('%s 번역 빠짐: %s' % (lang, k[:30]))

for lang in LANGS:
    lines = ['/*! 꼬마일레븐 FC v169b — %s 사전(손번역).\n'
             '   밀당 협상이 표시가보다 깎이는 구조로 바뀌면서 새로 생긴 문장(이긴 라운드·진 라운드·안내·버튼 3종),\n'
             '   하프타임 추천서 문구(같은 자리 ◎ → 비슷한 자리 ○ · 인접 자리 △), 협상 시트 제목·배너(로마자·오역 제거)를 옮긴다. */' % HEAD[lang],
             '(function (global) {\n  var I = (global.DS || {}).I18N;\n  if (!I) { return; }\n  I.merge(%s, {' % json.dumps(lang)]
    rows = ['    %s: %s' % (json.dumps(k, ensure_ascii=False), json.dumps(m[lang], ensure_ascii=False)) for k, m in ROWS]
    lines.append(',\n'.join(rows))
    lines.append('  });\n})(typeof window !== "undefined" ? window : this);\n')
    out = os.path.join(ROOT, 'js/i18n/v169b-%s.js' % lang)
    open(out, 'w', encoding='utf-8').write('\n'.join(lines))
    print('wrote', out, len(ROWS), 'keys')
