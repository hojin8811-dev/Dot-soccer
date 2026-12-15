/*! 꼬마일레븐 FC v183 — 경기장 짧은 문구 사전(6개 언어).
   v183 은 자기 진영 깊은 곳에서 넘긴 스루패스에 '스루패스' 대신 `⚡ 전진 패스!` 를 띄운다
   (호진님 제보: 볼은 우리 골키퍼 앞인데 상단에 '스루패스'가 먼저 떴다).
   캔버스에 직접 그리는 문자열이라 DOM 번역을 거치지 않으므로, match.js 의 v180Txt() 가
   DS.I18N.t() 로 이 표를 찾는다. 사전에 없는 언어는 영어로 폴백(기존 IA 규칙)된다. */
(function (global) {
  var I = (global.DS || {}).I18N;
  if (!I) { return; }
  I.merge("en", {
    "⚡ 전진 패스!": "⚡ Forward pass!"
  });
  I.merge("ja", {
    "⚡ 전진 패스!": "⚡ 前へのパス!"
  });
  I.merge("zh-TW", {
    "⚡ 전진 패스!": "⚡ 前傳!"
  });
  I.merge("vi", {
    "⚡ 전진 패스!": "⚡ Chuyền tới!"
  });
  I.merge("es", {
    "⚡ 전진 패스!": "⚡ ¡Pase adelante!"
  });
  I.merge("pt", {
    "⚡ 전진 패스!": "⚡ Passe à frente!"
  });
})(window);
