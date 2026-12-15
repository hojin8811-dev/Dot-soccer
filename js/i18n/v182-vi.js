/*! 꼬마일레븐 FC v182 — 베트남어(vi) 사전 · 문장 패턴 (v182 버그 4건)
   ① 모멘텀 안내 '다음 카드까지 22M · 최소 30M' — 숫자 앞 '-'를 없애 음수(−22M)로 읽히지 않게
   ② 무료로 데려온 선수 방출 상한 안내(시장 최저 영입가)
   ③ 빌드 버전 표기('빌드 버전')
   ※ 이 파일은 가장 마지막에 병합되므로 앞선 사전의 값을 덮어쓴다. */
(function (global) {
  var I = (global.DS || {}).I18N;
  if (!I) { return; }
  I.merge('vi', {
    '빌드 버전': 'Phiên bản'
  });
  (I.PATT['vi'] = I.PATT['vi'] || []).push(
    [/^다음 카드까지 (\d+)M$/, 'Còn {0}M tới thẻ tiếp theo'],
    [/^다음 카드까지 (\d+)M · 최소 (\d+)M$/, 'Còn {0}M tới thẻ tiếp theo · tối thiểu {1}M'],
    [/^무료로 데려온 선수라 상한이 지금 시장 최저 영입가 (.+?)입니다 — 방출하고 같은 전력을 다시 사면 차익이 남지 않습니다\.$/, 'Cầu thủ đến miễn phí nên mức trần là giá mua thấp nhất trên thị trường hiện tại ({0}) — bán rồi mua lại cùng trình độ sẽ không lãi.']
  );
})(typeof window !== 'undefined' ? window : this);
