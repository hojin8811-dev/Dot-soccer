/*! 꼬마일레븐 FC v201 — 화면 문구 다국어 보강 (en·ja·zh-TW·vi·es·pt)
   ※ index.html 에서 v199-tags.js 뒤에 로드된다. 키는 화면에 찍히는 한국어 원문 그대로(치환자 {n}·{a}·{b}·{m}).
   ※ 대상: ① 광고 시트(금화 3회 · 컨디션 2회 · +7) ② 백과사전 컨디션 규칙의 광고 회복 줄
           ③ 마이팀 벤치 카드의 컨디션 툴팁 */
(function (global) {
  var I = (global.DS || {}).I18N;
  if (!I) { return; }
  var L = ['en', 'ja', 'zh-TW', 'vi', 'es', 'pt'];

  var FIX = {
    /* ── ① 광고 시트 ── */
    '금화 하루 {a}회 · 컨디션 하루 {b}회': {
      en: 'Coins {a}× a day · Condition {b}× a day',
      ja: '金貨は1日{a}回 · コンディションは1日{b}回',
      'zh-TW': '金幣每天{a}次 · 體能每天{b}次',
      vi: 'Xu {a} lần/ngày · Thể lực {b} lần/ngày',
      es: 'Monedas {a}× al día · Condición {b}× al día',
      pt: 'Moedas {a}× por dia · Condição {b}× por dia'
    },
    '— 하루 한도까지 쓸 수 있고 자정(0시)에 다시 충전됩니다.': {
      en: '— you can use them up to the daily limit, and they refill at midnight.',
      ja: '— 1日の上限まで使えて、0時にまた補充されます。',
      'zh-TW': '— 可用到每日上限，並於午夜（0點）重新補充。',
      vi: '— dùng đến hạn mức trong ngày, và 0 giờ sẽ nạp lại.',
      es: '— puedes usarlas hasta el límite diario y se recargan a medianoche.',
      pt: '— pode usar até o limite diário e recarrega à meia-noite.'
    },
    '오늘 {n}/{m} 사용': {
      en: 'Used {n}/{m} today',
      ja: '本日 {n}/{m} 使用',
      'zh-TW': '今日已用 {n}/{m}',
      vi: 'Hôm nay đã dùng {n}/{m}',
      es: 'Usado {n}/{m} hoy',
      pt: 'Usado {n}/{m} hoje'
    },
    '오늘 보상은 모두 받았습니다 — 내일 0시에 다시 찹니다.': {
      en: "You've claimed every reward today — it refills at midnight.",
      ja: '本日の報酬はすべて受け取りました — 0時にまた補充されます。',
      'zh-TW': '今日獎勵已全部領取 — 午夜（0點）會重新補充。',
      vi: 'Hôm nay đã nhận hết phần thưởng — 0 giờ sẽ nạp lại.',
      es: 'Ya reclamaste todas las recompensas de hoy — se recargan a medianoche.',
      pt: 'Você já resgatou todas as recompensas de hoje — recarrega à meia-noite.'
    },
    /* ── ③ 벤치 카드 컨디션 툴팁 ── */
    '컨디션 {c}': {
      en: 'Condition {c}',
      ja: 'コンディション {c}',
      'zh-TW': '體能 {c}',
      vi: 'Thể lực {c}',
      es: 'Condición {c}',
      pt: 'Condição {c}'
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
})(typeof window !== 'undefined' ? window : globalThis);
