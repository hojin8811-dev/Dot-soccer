#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""v172 사전 생성 — 벤치 로테이션 UI · 스킵 연타 안내 · 하프타임 팀 토크 6종.
   js/i18n/v172-{en,ja,zhtw,vi,es,pt}.js 를 만든다(이미 있으면 덮어쓴다)."""
import json, os

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
KEYS = [
    # ① 컨디션 게이트 — 벤치 로테이션
    '지친 선발은 컨디션 좋은 벤치 멤버와 교체하거나 회복하세요.',
    '벤치 로테이션',
    '마이팀에서 직접 교체',
    '🔄 바꿀 만큼 지친 선발이 없거나, 벤치에 더 건강한 같은 자리 선수가 없습니다.',
    '🔄 벤치 로테이션 {n}명 교체 · 선발 평균 {c}',
    ' — 이 컨디션으로 킥오프할 수 있습니다',
    # ③ 스킵 연타 방지
    '경기 결과서를 닫은 뒤에 다음 경기를 시작할 수 있습니다.',
    '열려 있는 창을 닫은 뒤에 다음 경기를 시작할 수 있습니다.',
    '스킵 연타 방지 — 잠시 뒤에 다시 누르면 다음 경기로 넘어갑니다.',
    '방금 스킵한 경기의 결과서를 확인하세요 — 연타로 다음 경기까지 넘어가지 않습니다.',
    # ④ 하프타임 팀 토크 6종 — 이름 · 효과
    '정신 차려! 아직 안 끝났어',
    '팀 사기 +6 · 슛 의지 ↑ · 후반 15분 · 체력 소모 +3%',
    '차분히 잠그자',
    '길목 차단 +22% · 압박 −5 · 슛 자제 · 후반 30분',
    '우리 페이스 그대로 가자',
    '패스 정확도 ↑ · 균형 유지 · 후반 15분',
    '측면으로 벌려 역습!',
    '크로스 시도 +50% · 슛 시도 ↑ · 후반 전체',
    '체력 아껴가며 가자',
    '체력 소모 −12% · 실수 억제 · 후반 전체',
    '집중력 끝까지',
    '마무리 정확도 +3%p · 슛 +3% · 후반 전체',
]

T = {
 'en': [
  'Swap tired starters with fit bench players, or recover them.',
  'Bench rotation',
  'Change in My Team',
  'No tired starter needs a rest, or no healthier player for that position is on the bench.',
  'Bench rotation: {n} swapped · starters average {c}',
  ' — you can kick off with this condition',
  'Close the match report before starting the next match.',
  'Close the open window before starting the next match.',
  'Skip spam blocked — tap again in a moment to move on to the next match.',
  'Check the report of the match you just skipped — a double tap will not skip the next match.',
  'Wake up! It is not over',
  'Morale +6 · shooting intent up · next 15 min · stamina cost +3%',
  'Lock it down calmly',
  'Interceptions +22% · pressing -5 · fewer shots · next 30 min',
  'Keep our rhythm',
  'Pass accuracy up · balance kept · next 15 min',
  'Spread wide and counter!',
  'Cross attempts +50% · shots up · whole second half',
  'Save our legs',
  'Stamina cost -12% · fewer mistakes · whole second half',
  'Focus to the end',
  'Finishing +3%p · shots +3% · whole second half'],
 'ja': [
  '疲れた先発はコンディションの良いベンチ選手と交代するか、回復させましょう。',
  'ベンチローテーション',
  'マイチームで直接交代',
  '交代できる疲れた先発がいないか、同じ位置にもっと元気なベンチ選手がいません。',
  'ベンチローテーション {n}人交代 · 先発平均 {c}',
  ' — このコンディションでキックオフできます',
  '試合結果を閉じてから次の試合を始められます。',
  '開いている画面を閉じてから次の試合を始められます。',
  'スキップ連打防止 — 少し後にもう一度押すと次の試合に進みます。',
  '今スキップした試合の結果を確認してください — 連打しても次の試合までは進みません。',
  '目を覚ませ！まだ終わってない',
  'チーム士気 +6 · シュート意欲 ↑ · 後半15分 · 体力消耗 +3%',
  '落ち着いて守り切ろう',
  'パスカット +22% · プレス −5 · シュート抑制 · 後半30分',
  '自分たちのペースで行こう',
  'パス精度 ↑ · バランス維持 · 後半15分',
  'サイドに広げてカウンター！',
  'クロス試行 +50% · シュート試行 ↑ · 後半全体',
  '体力を温存しよう',
  '体力消耗 −12% · ミス抑制 · 後半全体',
  '最後まで集中力を',
  '決定力 +3%p · シュート +3% · 後半全体'],
 'zh-TW': [
  '疲倦的先發請與體力充足的替補交換，或先恢復。',
  '替補輪換',
  '在球隊中直接更換',
  '沒有可替換的疲倦先發，或替補席沒有更健康的同位球員。',
  '替補輪換 {n}人 · 先發平均 {c}',
  ' — 可以用此狀態開球',
  '請先關閉比賽結果，再開始下一場比賽。',
  '請先關閉已開啟的視窗，再開始下一場比賽。',
  '已防止連按跳過 — 稍後再按即可前往下一場。',
  '請確認剛跳過的比賽結果 — 連按也不會跳到下一場。',
  '清醒點！還沒結束',
  '球隊士氣 +6 · 射門意願 ↑ · 後半15分 · 體力消耗 +3%',
  '穩住，好好收緊防守',
  '攔截 +22% · 壓迫 −5 · 減少射門 · 後半30分',
  '維持我們的節奏',
  '傳球準確度 ↑ · 保持平衡 · 後半15分',
  '拉開邊路打反擊！',
  '傳中嘗試 +50% · 射門嘗試 ↑ · 後半全場',
  '節省體力來踢',
  '體力消耗 −12% · 減少失誤 · 後半全場',
  '專注到最後',
  '終結準確度 +3%p · 射門 +3% · 後半全場'],
 'vi': [
  'Hãy đổi cầu thủ đá chính mệt mỏi với dự bị sung sức, hoặc hồi phục cho họ.',
  'Xoay tua dự bị',
  'Đổi trong Đội của tôi',
  'Không có cầu thủ đá chính mệt để đổi, hoặc dự bị không có ai khỏe hơn ở vị trí đó.',
  'Xoay tua dự bị: đổi {n} người · thể lực trung bình {c}',
  ' — có thể giao bóng với thể lực này',
  'Hãy đóng báo cáo trận đấu trước khi bắt đầu trận tiếp theo.',
  'Hãy đóng cửa sổ đang mở trước khi bắt đầu trận tiếp theo.',
  'Đã chặn bấm nhanh — bấm lại sau giây lát để sang trận tiếp theo.',
  'Hãy xem báo cáo trận vừa bỏ qua — bấm liên tục sẽ không nhảy sang trận sau.',
  'Tỉnh dậy! Chưa kết thúc đâu',
  'Tinh thần +6 · Ý muốn sút ↑ · 15 phút sau · Hao thể lực +3%',
  'Bình tĩnh khóa chặt',
  'Cắt bóng +22% · Áp sát −5 · Hạn chế sút · 30 phút sau',
  'Giữ đúng nhịp của chúng ta',
  'Độ chính xác chuyền ↑ · Giữ cân bằng · 15 phút sau',
  'Giãn biên và phản công!',
  'Số lần tạt bóng +50% · Sút ↑ · Cả hiệp hai',
  'Giữ sức mà đá',
  'Hao thể lực −12% · Hạn chế sai sót · Cả hiệp hai',
  'Tập trung đến phút cuối',
  'Độ chính xác dứt điểm +3%p · Sút +3% · Cả hiệp hai'],
 'es': [
  'Cambia a los titulares cansados por suplentes en forma, o recupéralos.',
  'Rotación del banquillo',
  'Cambiar en Mi equipo',
  'No hay titulares cansados que cambiar, o ningún suplente más sano para esa posición.',
  'Rotación: {n} cambios · media del once {c}',
  ' — puedes iniciar con esta condición',
  'Cierra el informe del partido antes de empezar el siguiente.',
  'Cierra la ventana abierta antes de empezar el siguiente partido.',
  'Toque repetido bloqueado — pulsa de nuevo en un momento para pasar al siguiente partido.',
  'Revisa el informe del partido que acabas de simular — tocar dos veces no saltará el siguiente.',
  '¡Despierta! No ha terminado',
  'Moral +6 · ganas de disparar arriba · 15 min · coste físico +3%',
  'Cerremos atrás con calma',
  'Intercepciones +22% · presión -5 · menos disparos · 30 min',
  'Mantengamos nuestro ritmo',
  'Precisión de pase arriba · equilibrio · 15 min',
  '¡Abrir bandas y contraatacar!',
  'Centros +50% · disparos arriba · toda la segunda parte',
  'Guardemos fuerzas',
  'Coste físico -12% · menos errores · toda la segunda parte',
  'Concentración hasta el final',
  'Puntería +3%p · disparos +3% · toda la segunda parte'],
 'pt': [
  'Troque titulares cansados por reservas em forma, ou recupere-os.',
  'Rotação do banco',
  'Trocar no Meu time',
  'Nenhum titular cansado para trocar, ou nenhum reserva mais saudável para a posição.',
  'Rotação do banco: {n} trocas · média dos titulares {c}',
  ' — você pode iniciar com esta condição',
  'Feche o relatório da partida antes de começar a próxima.',
  'Feche a janela aberta antes de começar a próxima partida.',
  'Toque repetido bloqueado — toque de novo em instantes para ir à próxima partida.',
  'Veja o relatório da partida que você acabou de simular — tocar duas vezes não pula a próxima.',
  'Acorda! Ainda não acabou',
  'Moral +6 · vontade de chutar sobe · 15 min · custo físico +3%',
  'Vamos fechar com calma',
  'Interceptações +22% · pressão -5 · menos chutes · 30 min',
  'Mantenham o nosso ritmo',
  'Precisão de passe sobe · equilíbrio · 15 min',
  'Abrir pelos lados e contra-atacar!',
  'Cruzamentos +50% · chutes sobem · todo o segundo tempo',
  'Economizar energia',
  'Custo físico -12% · menos erros · todo o segundo tempo',
  'Concentração até o fim',
  'Precisão na finalização +3%p · chutes +3% · todo o segundo tempo'],
}

LANG_FILE = {'en': 'v172-en.js', 'ja': 'v172-ja.js', 'zh-TW': 'v172-zhtw.js',
             'vi': 'v172-vi.js', 'es': 'v172-es.js', 'pt': 'v172-pt.js'}
LANG_MERGE = {'en': 'en', 'ja': 'ja', 'zh-TW': 'zh-TW', 'vi': 'vi', 'es': 'es', 'pt': 'pt'}
HEAD = {
 'en': '영어(en)', 'ja': '일본어(ja)', 'zh-TW': '번체중국어(zh-TW)',
 'vi': '베트남어(vi)', 'es': '스페인어(es)', 'pt': '포르투갈어(pt)'
}

for lang, vals in T.items():
    assert len(vals) == len(KEYS), (lang, len(vals), len(KEYS))
    body = ',\n'.join('    %s: %s' % (json.dumps(k, ensure_ascii=False), json.dumps(v, ensure_ascii=False))
                      for k, v in zip(KEYS, vals))
    src = ('/*! 꼬마일레븐 FC v172 — %s 사전(손번역).\n'
           '   로테이션 UI(벤치 로테이션·마이팀에서 직접 교체) · 스킵 연타 안내 · 하프타임 팀 토크 6종.\n'
           '   v172 에서 새로 생긴 한국어 문구를 그대로 키로 쓴다. */\n'
           '(function (global) {\n'
           '  var I = (global.DS || {}).I18N;\n'
           '  if (!I) { return; }\n'
           '  I.merge(%s, {\n%s\n  });\n'
           '})(typeof window !== "undefined" ? window : this);\n') % (HEAD[lang], json.dumps(LANG_MERGE[lang]), body)
    path = os.path.join(REPO, 'js', 'i18n', LANG_FILE[lang])
    open(path, 'w', encoding='utf-8').write(src)
    print('wrote', path, len(vals), 'keys')
