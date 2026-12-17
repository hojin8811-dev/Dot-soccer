/*! 꼬마일레븐 FC v199 — 화면 문구 다국어 보강 (en·ja·zh-TW·vi·es·pt)
   ※ index.html 에서 v198-tags.js 뒤에 로드된다. 키는 화면에 찍히는 한국어 원문 그대로(치환자 {n}).
   ※ 대상: ① 경기 콜아웃 `지시 ›` 칩의 접근성 이름 ② 지시 드로어 오터치 방지 토스트
           ③ 지시 적용 피드백 토스트 (2R·3R 해금 배너는 비서 1컷으로 흡수 — 문구는 v189 사전 그대로) */
(function (global) {
  var I = (global.DS || {}).I18N;
  if (!I) { return; }
  var L = ['en', 'ja', 'zh-TW', 'vi', 'es', 'pt'];

  var FIX = {
    /* ── ① 콜아웃 `지시 ›` 칩 (보이는 글자는 기존 '지시' 사전을 쓴다) ── */
    '터치라인 지시 열기': {
      en: 'Open touchline orders',
      ja: 'タッチライン指示を開く',
      'zh-TW': '開啟場邊指示',
      vi: 'Mở chỉ đạo biên',
      es: 'Abrir órdenes de banda',
      pt: 'Abrir ordens da lateral'
    },
    /* ── ② 오터치 방지 토스트 ── */
    '지시는 바로 적용됩니다 · 실수로 열었다면 ✕ 로 닫으세요': {
      en: 'Orders apply instantly · tap ✕ to close if you opened this by mistake',
      ja: '指示はすぐ反映されます · 誤って開いたら ✕ で閉じてください',
      'zh-TW': '指示會立即套用 · 誤開的話按 ✕ 關閉',
      vi: 'Chỉ đạo áp dụng ngay · nếu lỡ mở, nhấn ✕ để đóng',
      es: 'Las órdenes se aplican al instante · si lo abriste sin querer, cierra con ✕',
      pt: 'As ordens valem na hora · se abriu por engano, feche no ✕'
    },
    '지시를 닫았습니다': {
      en: 'Orders closed',
      ja: '指示を閉じました',
      'zh-TW': '已關閉指示',
      vi: 'Đã đóng chỉ đạo',
      es: 'Órdenes cerradas',
      pt: 'Ordens fechadas'
    },
    /* ── ③ 적용 피드백 토스트 ── */
    '✔ 지시 적용 — 다음 플레이부터 바로 반영됩니다': {
      en: '✔ Order applied — takes effect from the next play',
      ja: '✔ 指示を適用 — 次のプレーから反映されます',
      'zh-TW': '✔ 指示已套用 — 下一次攻防起生效',
      vi: '✔ Đã áp dụng chỉ đạo — có hiệu lực từ pha bóng tiếp theo',
      es: '✔ Orden aplicada — se aplica desde la próxima jugada',
      pt: '✔ Ordem aplicada — vale a partir da próxima jogada'
    }
  };

  for (var k in FIX) {
    if (!FIX.hasOwnProperty(k)) { continue; }
    for (var i = 0; i < L.length; i++) {
      var lang = L[i];
      if (FIX[k][lang] == null) { continue; }
      var one = {};
      one[k] = FIX[k][lang];
      I.merge(lang, one);
    }
  }
})(typeof window !== 'undefined' ? window : this);
