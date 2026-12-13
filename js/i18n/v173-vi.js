/*! 꼬마일레븐 FC v173 — 베트남어(vi) 사전(손번역).
   전술 카드 해금(잠금·해금 가격·보유 수) · 컨디션 드링크 버프(다음 1경기 체력 소모 -15%) UI 문구.
   v173 에서 새로 생긴 한국어 문구를 그대로 키로 쓴다. */
(function (global) {
  var I = (global.DS || {}).I18N;
  if (!I) { return; }
  I.merge("vi", {
    "잠금 — 해금하면 덱에 넣을 수 있습니다": "Đang khóa — mở khóa để thêm vào bộ bài",
    "해금": "Mở khóa",
    "보유 카드 {n}/{m}장": "Thẻ sở hữu {n}/{m}",
    "다음 해금 {p}": "Mở khóa tiếp {p}",
    "전체 해금 완료": "Đã mở khóa tất cả",
    "잠긴 카드입니다 — 금화로 해금한 뒤 덱에 넣을 수 있습니다": "Thẻ này đang khóa — hãy mở khóa bằng vàng trước",
    "금화가 부족합니다 — 해금 {p}원": "Không đủ vàng — mở khóa {p}",
    "이미 보유한 카드입니다": "Bạn đã sở hữu thẻ này",
    "덱에 추가": " đã thêm vào bộ bài",
    "보유 {n}/{m}": "Sở hữu {n}/{m}",
    "다음 1경기 선수 체력 소모 -{p}% · 경기 후 사라집니다": "Trận tới: tiêu hao thể lực -{p}% · mất sau trận",
    "드링크 버프 · 다음 1경기 -{p}%": "Hiệu ứng nước · trận tới -{p}%",
    "다음 1경기 체력 소모 -{p}%": "Trận tới tiêu hao thể lực -{p}%",
    "드링크 -{p}%": "Nước -{p}%",
    "드링크 버프 적용 중": "Hiệu ứng nước đang bật",
    "다음 1경기 -{p}%": "trận tới -{p}%",
    "드링크 버프 -{p}% 적용": "Đã áp dụng hiệu ứng nước -{p}%",
    "보급형 압박": "Áp lực cơ bản",
    "보급형 수비": "Phòng ngự cơ bản",
    "보급형 짧은 패스": "Chuyền ngắn cơ bản",
    "전원이 한 발씩 나가 공을 몰아붙인다. 짧게 끝나는 입문용 압박이다.": "Cả đội bước lên áp sát bóng. Miếng pressing nhập môn, kết thúc nhanh.",
    "수비 라인을 내려 골문 앞을 지킨다. 짧게 끝나는 입문용 수비다.": "Hạ hàng thủ xuống giữ khung thành. Miếng phòng ngự nhập môn, kết thúc nhanh.",
    "골키퍼부터 짧게 이어 가며 점유를 지킨다. 짧게 끝나는 입문용 전개다.": "Phối hợp ngắn từ thủ môn để giữ bóng. Miếng triển khai nhập môn, kết thúc nhanh."
  });
})(typeof window !== "undefined" ? window : this);
