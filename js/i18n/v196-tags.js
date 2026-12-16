/*! 꼬마일레븐 FC v196 — 화면 문구 다국어 보강 (en·ja·zh-TW·vi·es·pt)
   ※ index.html 에서 v195-tags.js 뒤에 로드된다. 키는 화면에 찍히는 한국어 원문 그대로(치환자 {n}·{m}·{s}·{a}·{b}·{c}·{v}·{k}·{x}·{r}).
   ※ 대상: ① 교체창(현재 N분·스코어·체/컨) ② 로비 컨디션·순위 문구 ③ 하프타임 팀 토크 이름/효과
           ④ 마이팀 팀컬러 줄 ⑤ 결과서 전술→xG 블록 ⑥ 자동 로테이션 토글 ⑦ 해설 기록 ⑧ ×4 잠금 안내 */
(function (global) {
  var I = (global.DS || {}).I18N;
  if (!I) { return; }
  var L = ['en', 'ja', 'zh-TW', 'vi', 'es', 'pt'];

  var FIX = {
    /* ── ① 교체창 ── */
    '체': { en: 'Sta', ja: '体力', 'zh-TW': '體力', vi: 'Thể', es: 'Res', pt: 'Res' },
    '컨': { en: 'Cond', ja: '調子', 'zh-TW': '狀態', vi: 'T.trạng', es: 'Cond', pt: 'Cond' },
    '경기 중 체력': { en: 'stamina in play', ja: '試合中の体力', 'zh-TW': '比賽中體力', vi: 'thể lực trong trận', es: 'resistencia en juego', pt: 'resistência em jogo' },
    '컨디션': { en: 'condition', ja: 'コンディション', 'zh-TW': '狀態', vi: 'thể trạng', es: 'condición', pt: 'condição' },
    '현재 {m}분': { en: "Minute {m}'", ja: '現在 {m}分', 'zh-TW': '目前 {m}分', vi: "Phút {m}'", es: 'Minuto {m}', pt: 'Minuto {m}' },
    '스코어 {s}': { en: 'Score {s}', ja: 'スコア {s}', 'zh-TW': '比分 {s}', vi: 'Tỉ số {s}', es: 'Marcador {s}', pt: 'Placar {s}' },
    '미출전': { en: 'Bench', ja: '未出場', 'zh-TW': '未上場', vi: 'Dự bị', es: 'Suplente', pt: 'Reserva' },
    '투입': { en: 'Bring on', ja: '投入する', 'zh-TW': '換上', vi: 'Vào sân', es: 'Entrar', pt: 'Entrar' },

    /* ── ② 로비 순위·컨디션 ── */
    '현재 {a}위 · 이기면 최대 {b}위': {
      en: 'Now {a} · win to reach up to {b}', ja: '現在 {a}位 · 勝てば最大 {b}位',
      'zh-TW': '目前第 {a} · 贏球最高第 {b}', vi: 'Hiện {a} · thắng lên cao nhất {b}',
      es: 'Ahora {a}º · si ganas hasta {b}º', pt: 'Agora {a}º · se vencer até {b}º'
    },
    '현재 {a}위 · 이기면 유지 · 승점 +3': {
      en: 'Now {a} · stays with a win · +3 pts', ja: '現在 {a}位 · 勝てば維持 · 勝ち点+3',
      'zh-TW': '目前第 {a} · 贏球維持 · +3 分', vi: 'Hiện {a} · thắng giữ nguyên · +3 điểm',
      es: 'Ahora {a}º · sigue igual si ganas · +3 pts', pt: 'Agora {a}º · mantém se vencer · +3 pts'
    },
    '회복 +{n}': { en: 'Recover +{n}', ja: '回復 +{n}', 'zh-TW': '恢復 +{n}', vi: 'Hồi +{n}', es: 'Recuperar +{n}', pt: 'Recuperar +{n}' },
    '컨디션 {c} · 최상': { en: 'Condition {c} · peak', ja: 'コンディション {c} · 最高', 'zh-TW': '狀態 {c} · 最佳', vi: 'Thể trạng {c} · tốt nhất', es: 'Condición {c} · óptima', pt: 'Condição {c} · ótima' },
    '가득 참 · 회복할 필요 없음': { en: 'Full · no recovery needed', ja: '満タン · 回復不要', 'zh-TW': '全滿 · 無需恢復', vi: 'Đầy · không cần hồi', es: 'Lleno · sin recuperación', pt: 'Cheio · sem recuperação' },
    '드링크 {n}장 보유': { en: '{n} drinks held', ja: 'ドリンク {n}本所持', 'zh-TW': '持有飲料 {n} 瓶', vi: 'Có {n} bình', es: '{n} bebidas en stock', pt: '{n} bebidas em estoque' },
    '평균 컨디션 {c} · 무료 회복 1/1': { en: 'Average condition {c} · free recovery 1/1', ja: '平均コンディション {c} · 無料回復 1/1', 'zh-TW': '平均狀態 {c} · 免費恢復 1/1', vi: 'Thể trạng TB {c} · hồi miễn phí 1/1', es: 'Condición media {c} · recuperación gratis 1/1', pt: 'Condição média {c} · recuperação grátis 1/1' },
    '보유 {n}장 · 금화 없이 사용': { en: '{n} held · use without gold', ja: '{n}本所持 · 金貨なしで使用', 'zh-TW': '持有 {n} 瓶 · 不花金幣使用', vi: 'Có {n} bình · dùng không tốn vàng', es: '{n} en stock · usar sin oro', pt: '{n} em estoque · usar sem ouro' },
    '평균 컨디션 {c} · 무료 회복 사용함': { en: 'Average condition {c} · free recovery used', ja: '平均コンディション {c} · 無料回復使用済み', 'zh-TW': '平均狀態 {c} · 已用免費恢復', vi: 'Thể trạng TB {c} · đã dùng hồi miễn phí', es: 'Condición media {c} · recuperación gratis usada', pt: 'Condição média {c} · recuperação grátis usada' },
    '경기 후 컨디션 — {cost} · {g} 아래면 킥오프가 잠깁니다': {
      en: 'Post-match condition — {cost} · below {g} kick-off is locked', ja: '試合後のコンディション — {cost} · {g} 未満でキックオフ不可',
      'zh-TW': '賽後狀態 — {cost} · 低於 {g} 無法開球', vi: 'Thể trạng sau trận — {cost} · dưới {g} sẽ khoá giao bóng',
      es: 'Condición tras el partido — {cost} · bajo {g} no hay saque inicial', pt: 'Condição após o jogo — {cost} · abaixo de {g} o pontapé inicial trava'
    },

    /* ── ③ 수석코치 한 줄 칩 ── */
    '체력↓ {n}명': { en: 'Stamina ↓{n}', ja: '体力↓{n}人', 'zh-TW': '體力↓{n}人', vi: 'Thể lực ↓{n}', es: 'Resistencia ↓{n}', pt: 'Resistência ↓{n}' },
    '토크': { en: 'Talk', ja: 'トーク', 'zh-TW': '喊話', vi: 'Động viên', es: 'Charla', pt: 'Conversa' },

    /* ── ④ 하프타임 팀 토크 이름·효과 ── */
    '정신 차려! 아직 안 끝났어': { en: 'Wake up! It is not over', ja: '目を覚ませ! まだ終わっていない', 'zh-TW': '振作! 還沒結束', vi: 'Tỉnh dậy! Chưa kết thúc đâu', es: '¡Despierta! No ha terminado', pt: 'Acorde! Ainda não acabou' },
    '차분히 잠그자': { en: 'Lock it down calmly', ja: '落ち着いて固めよう', 'zh-TW': '冷靜鎖住', vi: 'Bình tĩnh khoá chặt', es: 'Cerremos con calma', pt: 'Travar com calma' },
    '우리 페이스 그대로 가자': { en: 'Keep our rhythm', ja: '自分たちのペースで', 'zh-TW': '照我們的節奏', vi: 'Giữ nhịp của mình', es: 'Mantengamos nuestro ritmo', pt: 'Manter nosso ritmo' },
    '측면으로 벌려 역습!': { en: 'Spread wide and counter!', ja: 'サイドに広げて反撃!', 'zh-TW': '拉開邊路反擊!', vi: 'Giãn biên phản công!', es: '¡Abrir y contraatacar!', pt: 'Abrir e contra-atacar!' },
    '체력 아껴가며 가자': { en: 'Save our legs', ja: '体力を温存しよう', 'zh-TW': '節省體力', vi: 'Giữ sức', es: 'Cuidemos las piernas', pt: 'Poupar as pernas' },
    '집중력 끝까지': { en: 'Focus to the end', ja: '最後まで集中', 'zh-TW': '專注到底', vi: 'Tập trung đến cuối', es: 'Concentración hasta el final', pt: 'Foco até o fim' },
    '팀 사기 +6 · 슛 의지 ↑ · 후반 15분 · 체력 소모 +3%': {
      en: 'Team morale +6 · more shots · 15 min of 2nd half · stamina cost +3%', ja: '士気+6 · シュート意欲↑ · 後半15分 · 体力消費+3%',
      'zh-TW': '士氣+6 · 射門意願↑ · 下半場15分 · 體力消耗+3%', vi: 'Tinh thần +6 · tăng sút · 15 phút hiệp 2 · tốn thể lực +3%',
      es: 'Moral +6 · más disparos · 15 min de la 2ª parte · coste físico +3%', pt: 'Moral +6 · mais chutes · 15 min do 2º tempo · custo físico +3%'
    },
    '길목 차단 +22% · 압박 −5 · 슛 자제 · 후반 30분': {
      en: 'Lanes cut +22% · press −5 · fewer shots · 30 min', ja: '進路遮断+22% · プレス−5 · シュート抑制 · 後半30分',
      'zh-TW': '封堵+22% · 壓迫−5 · 減少射門 · 下半場30分', vi: 'Chặn đường +22% · áp sát −5 · hạn chế sút · 30 phút',
      es: 'Cortes +22% · presión −5 · menos disparos · 30 min', pt: 'Cortes +22% · pressão −5 · menos chutes · 30 min'
    },
    '패스 정확도 ↑ · 균형 유지 · 후반 15분': {
      en: 'Pass accuracy ↑ · stay balanced · 15 min', ja: 'パス精度↑ · バランス維持 · 後半15分',
      'zh-TW': '傳球準確↑ · 保持平衡 · 下半場15分', vi: 'Chuyền chính xác ↑ · giữ cân bằng · 15 phút',
      es: 'Precisión de pase ↑ · equilibrio · 15 min', pt: 'Precisão de passe ↑ · equilíbrio · 15 min'
    },
    '크로스 시도 +50% · 슛 시도 ↑ · 후반 전체': {
      en: 'Crosses +50% · more shots · whole half', ja: 'クロス+50% · シュート増 · 後半全体',
      'zh-TW': '傳中+50% · 射門增加 · 整個下半場', vi: 'Tạt bóng +50% · tăng sút · cả hiệp 2',
      es: 'Centros +50% · más disparos · toda la 2ª parte', pt: 'Cruzamentos +50% · mais chutes · todo o 2º tempo'
    },
    '체력 소모 −12% · 실수 억제 · 후반 전체': {
      en: 'Stamina cost −12% · fewer mistakes · whole half', ja: '体力消費−12% · ミス抑制 · 後半全体',
      'zh-TW': '體力消耗−12% · 減少失誤 · 整個下半場', vi: 'Tốn thể lực −12% · hạn chế sai sót · cả hiệp 2',
      es: 'Coste físico −12% · menos errores · toda la 2ª parte', pt: 'Custo físico −12% · menos erros · todo o 2º tempo'
    },
    '마무리 정확도 +3%p · 슛 +3% · 후반 전체': {
      en: 'Finishing +3%p · shots +3% · whole half', ja: '決定力+3%p · シュート+3% · 後半全体',
      'zh-TW': '終結+3%p · 射門+3% · 整個下半場', vi: 'Dứt điểm +3%p · sút +3% · cả hiệp 2',
      es: 'Definición +3%p · disparos +3% · toda la 2ª parte', pt: 'Finalização +3%p · chutes +3% · todo o 2º tempo'
    },

    /* ── ⑤ 마이팀 팀컬러 줄 ── */
    '{name} 팀컬러 {c}/11': { en: '{name} team colour {c}/11', ja: '{name} チームカラー {c}/11', 'zh-TW': '{name} 球隊色彩 {c}/11', vi: 'Màu đội {name} {c}/11', es: 'Color de equipo {name} {c}/11', pt: 'Cor do time {name} {c}/11' },
    '조직력 +{v}': { en: 'Organization +{v}', ja: '組織力+{v}', 'zh-TW': '組織力+{v}', vi: 'Tổ chức +{v}', es: 'Organización +{v}', pt: 'Organização +{v}' },
    '감독 일치 ×1.5': { en: 'Manager match ×1.5', ja: '監督一致 ×1.5', 'zh-TW': '教練一致 ×1.5', vi: 'HLV khớp ×1.5', es: 'Entrenador igual ×1.5', pt: 'Treinador igual ×1.5' },
    '다음 단계 +{v}까지 {n}명': { en: '{n} more for next +{v}', ja: '次の段階+{v}まで {n}人', 'zh-TW': '下一階段+{v}還差 {n} 人', vi: '{n} người nữa để +{v}', es: '{n} más para +{v}', pt: '{n} mais para +{v}' },
    '최고 단계': { en: 'Top tier', ja: '最高段階', 'zh-TW': '最高階段', vi: 'Cấp cao nhất', es: 'Nivel máximo', pt: 'Nível máximo' },
    '같은 성향 3명부터 팀컬러 시너지가 붙습니다': {
      en: 'From 3 players with the same trait, the team colour bonus applies', ja: '同じ傾向3人からチームカラーシナジーが付きます',
      'zh-TW': '同傾向 3 人起獲得球隊色彩加成', vi: 'Từ 3 cầu thủ cùng thiên hướng sẽ có cộng hưởng màu đội',
      es: 'Con 3 jugadores del mismo rasgo se activa la sinergia de color', pt: 'Com 3 jogadores do mesmo traço ativa a sinergia de cor'
    },

    /* ── ⑥ 결과서 전술 → xG 블록 ── */
    '전술 → xG': { en: 'Tactics → xG', ja: '戦術 → xG', 'zh-TW': '戰術 → xG', vi: 'Chiến thuật → xG', es: 'Táctica → xG', pt: 'Tática → xG' },
    '카드 {n}장': { en: '{n} cards', ja: 'カード{n}枚', 'zh-TW': '卡牌 {n} 張', vi: '{n} thẻ', es: '{n} cartas', pt: '{n} cartas' },
    '팀 토크': { en: 'team talk', ja: 'チームトーク', 'zh-TW': '團隊喊話', vi: 'động viên', es: 'charla', pt: 'conversa' },
    '지시 {n}회': { en: '{n} instructions', ja: '指示{n}回', 'zh-TW': '指示 {n} 次', vi: '{n} lần chỉ đạo', es: '{n} instrucciones', pt: '{n} instruções' },
    '추천 전술 적용': { en: 'recommended tactics', ja: '推奨戦術を適用', 'zh-TW': '套用推薦戰術', vi: 'áp dụng chiến thuật gợi ý', es: 'táctica recomendada', pt: 'tática recomendada' },
    '기본 전술 유지': { en: 'Base tactics kept', ja: '基本戦術のまま', 'zh-TW': '維持基本戰術', vi: 'Giữ chiến thuật cơ bản', es: 'Táctica base sin cambios', pt: 'Tática base mantida' },
    '개입 후 xG 기여': { en: 'xG added after changes', ja: '介入後のxG貢献', 'zh-TW': '介入後 xG 貢獻', vi: 'xG đóng góp sau thay đổi', es: 'xG aportado tras los cambios', pt: 'xG somado após mudanças' },
    '개입 전 페이스 {r} xG/분 vs 개입 뒤 {w}분 창 · 경기 전체 xG {x}': {
      en: 'pre-change pace {r} xG/min vs {w} min after · match xG {x}', ja: '介入前ペース {r} xG/分 vs 介入後{w}分 · 試合xG {x}',
      'zh-TW': '介入前節奏 {r} xG/分 vs 介入後 {w} 分 · 全場 xG {x}', vi: 'nhịp trước {r} xG/phút so với {w} phút sau · xG cả trận {x}',
      es: 'ritmo previo {r} xG/min vs {w} min después · xG del partido {x}', pt: 'ritmo anterior {r} xG/min vs {w} min depois · xG do jogo {x}'
    },
    '경기 평균 페이스 {r} xG/분 기준 · 경기 전체 xG {x}': {
      en: 'vs. match-average pace {r} xG/min · match xG {x}', ja: '試合平均ペース {r} xG/分基準 · 試合xG {x}',
      'zh-TW': '以全場平均節奏 {r} xG/分為基準 · 全場 xG {x}', vi: 'so với nhịp trung bình {r} xG/phút · xG cả trận {x}',
      es: 'frente al ritmo medio {r} xG/min · xG del partido {x}', pt: 'frente ao ritmo médio {r} xG/min · xG do jogo {x}'
    },
    '이번 경기에는 개입이 없었습니다 · 경기 전체 xG {x}': {
      en: 'No tactical changes this match · match xG {x}', ja: 'この試合は介入なし · 試合xG {x}',
      'zh-TW': '本場沒有介入 · 全場 xG {x}', vi: 'Trận này không thay đổi · xG cả trận {x}',
      es: 'Sin cambios este partido · xG del partido {x}', pt: 'Sem mudanças neste jogo · xG do jogo {x}'
    },
    '킥오프 전에 적용한 전술이라 전후 비교 기준이 없습니다 · 경기 전체 xG {x}': {
      en: 'Tactics were set before kick-off, so there is no before/after baseline · match xG {x}',
      ja: 'キックオフ前に適用した戦術なので前後比較の基準がありません · 試合xG {x}',
      'zh-TW': '開球前就套用的戰術，沒有前後比較基準 · 全場 xG {x}',
      vi: 'Chiến thuật áp dụng trước giao bóng nên không có mốc so sánh · xG cả trận {x}',
      es: 'La táctica se aplicó antes del saque, sin base de comparación · xG del partido {x}',
      pt: 'A tática foi aplicada antes do pontapé inicial, sem base de comparação · xG do jogo {x}'
    },

    /* ── ⑦ 자동 로테이션 토글 ── */
    '자동 로테이션': { en: 'Auto rotate', ja: '自動ローテーション', 'zh-TW': '自動輪換', vi: 'Tự luân phiên', es: 'Rotación auto', pt: 'Rotação auto' },
    '켜 두면 킥오프 전에 컨디션 {n} 이하 선발만 같은 자리 벤치로 자동 교체합니다': {
      en: 'When on, starters with condition {n} or lower are swapped for same-slot bench players before kick-off',
      ja: 'オンにするとキックオフ前にコンディション{n}以下の先発だけ同じ位置のベンチと自動交代します',
      'zh-TW': '開啟後開球前只把狀態 {n} 以下的先發換成同位置替補', vi: 'Bật: trước giao bóng chỉ đổi cầu thủ đá chính có thể trạng ≤{n} bằng dự bị cùng vị trí',
      es: 'Si está activo, antes del saque cambia solo a los titulares con condición {n} o menos por suplentes de la misma posición',
      pt: 'Se ativo, antes do pontapé inicial troca só os titulares com condição {n} ou menos por reservas da mesma posição'
    },
    '자동 로테이션 ON — 킥오프 때 컨디션 {n} 이하 선발만 같은 자리 벤치로 바꿉니다': {
      en: 'Auto rotate ON — at kick-off only starters with condition {n} or lower go to the bench (same slot)',
      ja: '自動ローテーションON — キックオフ時にコンディション{n}以下の先発だけ同じ位置のベンチと交代します',
      'zh-TW': '自動輪換 ON — 開球時只把狀態 {n} 以下的先發換成同位置替補', vi: 'Tự luân phiên ON — khi giao bóng chỉ đổi cầu thủ đá chính có thể trạng ≤{n}',
      es: 'Rotación auto ON — al saque solo cambian los titulares con condición {n} o menos', pt: 'Rotação auto ON — no pontapé inicial só trocam os titulares com condição {n} ou menos'
    },
    '자동 로테이션 OFF — 선발은 직접 고릅니다': {
      en: 'Auto rotate OFF — you pick the XI yourself', ja: '自動ローテーションOFF — 先発は自分で選びます',
      'zh-TW': '自動輪換 OFF — 先發由您自己選', vi: 'Tự luân phiên OFF — bạn tự chọn đội hình',
      es: 'Rotación auto OFF — eliges tú el once', pt: 'Rotação auto OFF — você escolhe o time'
    },
    '자동 로테이션 — 컨디션 {n} 이하 선발 {k}명 교체 (같은 자리·적성 벤치)': {
      en: 'Auto rotate — {k} starters with condition {n} or lower swapped (same slot, fit bench)',
      ja: '自動ローテーション — コンディション{n}以下の先発{k}人を交代(同位置・適性ベンチ)',
      'zh-TW': '自動輪換 — 狀態 {n} 以下先發 {k} 人已換(同位置・適性替補)', vi: 'Tự luân phiên — đổi {k} cầu thủ đá chính có thể trạng ≤{n} (dự bị cùng vị trí)',
      es: 'Rotación auto — {k} titulares con condición {n} o menos cambiados (misma posición)', pt: 'Rotação auto — {k} titulares com condição {n} ou menos trocados (mesma posição)'
    },

    /* ── ⑧ 해설 기록 ── */
    '경기 해설 기록': { en: 'Commentary log', ja: '実況ログ', 'zh-TW': '轉播記錄', vi: 'Nhật ký bình luận', es: 'Registro de comentarios', pt: 'Registro da narração' },
    '경기 해설 기록 펼치기': { en: 'Open commentary log', ja: '実況ログを開く', 'zh-TW': '展開轉播記錄', vi: 'Mở nhật ký bình luận', es: 'Abrir registro de comentarios', pt: 'Abrir registro da narração' },
    '아직 해설이 없습니다': { en: 'No commentary yet', ja: 'まだ実況がありません', 'zh-TW': '尚無轉播內容', vi: 'Chưa có bình luận', es: 'Aún no hay comentarios', pt: 'Ainda sem narração' },
    '지금은 해설 기록을 열 수 없습니다': { en: 'The commentary log is not available now', ja: '今は実況ログを開けません', 'zh-TW': '目前無法開啟轉播記錄', vi: 'Hiện không mở được nhật ký bình luận', es: 'Ahora no se puede abrir el registro', pt: 'Agora não é possível abrir o registro' },

    /* ── ⑨ ×4 배속 잠금(경기 중 토스트 · 배속 시트 본문) ── */
    '×4 배속은 30일 감독 패스에서 열립니다 · 상점은 정식 오픈과 함께 열려요 — 지금은 ×1·×2로 진행해 주세요': {
      en: '×4 speed unlocks with the 30-day Manager Pass · the shop opens with launch — please use ×1/×2 for now',
      ja: '×4倍速は30日監督パスで解放 · ショップは正式オープン時に開きます — 今は×1・×2で進めてください',
      'zh-TW': '×4 倍速需 30 天教練通行證 · 商店隨正式上線開放 — 目前請用 ×1・×2',
      vi: 'Tốc độ ×4 mở bằng Gói HLV 30 ngày · cửa hàng mở khi ra mắt — hiện dùng ×1/×2',
      es: 'La velocidad ×4 se abre con el Pase de 30 días · la tienda abre con el lanzamiento — usa ×1/×2 por ahora',
      pt: 'A velocidade ×4 abre com o Passe de 30 dias · a loja abre no lançamento — use ×1/×2 por enquanto'
    },
    '×1·×2 는 누구나 무료입니다. ×4 배속은 30일 감독 패스(3,900원) 를 보유하면 열립니다. 패스는 30일 기간제 · 자동 갱신 없음이고, 무제한 빠른 진행 · 전면 광고 제거 · 전술 프리셋 3칸도 함께 옵니다.': {
      en: '×1 and ×2 are free for everyone. ×4 speed opens when you own the 30-day Manager Pass (₩3,900). The pass lasts 30 days with no auto-renewal and also brings unlimited quick sim, no full-screen ads and 3 tactic preset slots.',
      ja: '×1・×2は誰でも無料です。×4倍速は30日監督パス(3,900ウォン)を持っていると解放されます。パスは30日間・自動更新なしで、無制限のクイック進行・全画面広告なし・戦術プリセット3枠も付きます。',
      'zh-TW': '×1・×2 人人免費。擁有 30 天教練通行證（3,900 韓元）即可開啟 ×4 倍速。通行證為 30 天期、不自動續訂，並附無限快速進行、無全螢幕廣告、戰術預設 3 格。',
      vi: '×1・×2 miễn phí cho mọi người. Tốc độ ×4 mở khi có Gói HLV 30 ngày (3.900 KRW). Gói 30 ngày, không tự gia hạn, kèm đá nhanh không giới hạn, bỏ quảng cáo toàn màn hình và 3 ô chiến thuật sẵn.',
      es: '×1 y ×2 son gratis para todos. La velocidad ×4 se abre con el Pase de Entrenador de 30 días (3.900 KRW). El pase dura 30 días sin renovación automática e incluye simulación rápida ilimitada, sin anuncios a pantalla completa y 3 huecos de táctica.',
      pt: '×1 e ×2 são grátis para todos. A velocidade ×4 abre com o Passe de Treinador de 30 dias (₩3.900). O passe dura 30 dias sem renovação automática e inclui simulação rápida ilimitada, sem anúncios de tela cheia e 3 espaços de tática.'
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
