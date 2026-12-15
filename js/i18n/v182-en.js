/*! 꼬마일레븐 FC v182 — 영어(en) 사전 · 문장 패턴 (v182 버그 4건)
   ① 모멘텀 안내 '다음 카드까지 22M · 최소 30M' — 숫자 앞 '-'를 없애 음수(−22M)로 읽히지 않게
   ② 무료로 데려온 선수 방출 상한 안내(시장 최저 영입가)
   ③ 빌드 버전 표기('빌드 버전')
   ※ 이 파일은 가장 마지막에 병합되므로 앞선 사전의 값을 덮어쓴다. */
(function (global) {
  var I = (global.DS || {}).I18N;
  if (!I) { return; }
  I.merge('en', {
    '빌드 버전': 'Build version'
  });
  (I.PATT['en'] = I.PATT['en'] || []).push(
    [/^다음 카드까지 (\d+)M$/, 'Until next card {0}M'],
    [/^다음 카드까지 (\d+)M · 최소 (\d+)M$/, 'Until next card {0}M · min {1}M'],
    [/^무료로 데려온 선수라 상한이 지금 시장 최저 영입가 (.+?)입니다 — 방출하고 같은 전력을 다시 사면 차익이 남지 않습니다\.$/, 'Signed for free, so the cheapest market price right now ({0}) is the cap — releasing and re-buying the same quality leaves no profit.']
  );
})(typeof window !== 'undefined' ? window : this);
