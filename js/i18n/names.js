/*! 꼬마일레븐 FC v108 — 인명·구단명 표기(모든 언어 공통).
    사람 이름(감독 78명 · 비서 11명)은 각 언어에서도 로마자로 적는다(고유명사).
    역할 이름과 한국 리그 구단명은 뜻이 있으므로 언어별로 옮긴다.
    마지막에 로드되어 기계 번역이 이름을 엉뚱한 단어로 바꾼 것을 되돌린다. */
(function (global) {
  var I = (global.DS || {}).I18N;
  if (!I) { return; }
  var LANGS = ['en', 'ja', 'zh-TW', 'vi', 'es', 'pt'];

  /* 감독·비서 이름(한글) — 로마자 표기는 엔진이 한다 */
  var NAMES = ['김두식', '나승표', '문태산', '서재원', '하동철', '고만복', '진선우', '임재욱',
    '박정호', '이만수', '최광렬', '정대현', '한상우', '오세훈', '배진석', '신동진',
    '류재현', '권혁수', '남궁민', '황보라', '조성민', '윤태호', '장세진', '임재범',
    '강성민', '안정환', '송호진', '전민수', '홍석천', '유재석', '고영민', '문선재',
    '양동근', '손영민', '백승호', '허정무', '심재원', '노상래', '하석주', '곽경근',
    '성한수', '차범근', '주영달', '우성용', '구자철', '민경훈', '류병수', '나광현',
    '진영수', '엄기훈', '채태인', '원종훈', '천석현', '방대현', '공민현', '현영민',
    '함태호', '변성환', '염기훈', '여상원', '추성훈', '도재욱', '석현준', '선동열',
    '설기현', '마철준', '길성준', '연제운', '위성곤', '표인봉', '명재현', '기성용',
    '반석호', '왕정현', '금태섭', '옥주현', '육성재', '인교진', '맹형규', '제갈성',
    '한하늘', '서예린', '나윤슬', '윤세라', '강이든', '백주아', '도하윤', '임소미',
    '유하린', '문세경', '채린'];
  var romaji = {};
  for (var i = 0; i < NAMES.length; i++) { romaji[NAMES[i]] = I.romanizeText(NAMES[i]); }
  for (var li = 0; li < LANGS.length; li++) { I.merge(LANGS[li], romaji); }

  /* 역할 이름 */
  I.merge('en', {
    '구단 비서': 'Club secretary', '수석 비서': 'Chief secretary', '응원단장': 'Cheer captain',
    '데이터 분석관': 'Data analyst', '트레이닝 코치': 'Fitness coach', '미디어 담당': 'Media officer',
    '스카우트': 'Scout', '전력 분석관': 'Performance analyst', '유소년 코치': 'Youth coach'
  });
  I.merge('ja', {
    '구단 비서': 'クラブ秘書', '수석 비서': '主席秘書', '응원단장': '応援団長',
    '데이터 분석관': 'データ分析官', '트레이닝 코치': 'トレーニングコーチ', '미디어 담당': '広報担当',
    '스카우트': 'スカウト', '전력 분석관': '戦力分析官', '유소년 코치': 'ユースコーチ'
  });
  I.merge('zh-TW', {
    '구단 비서': '俱樂部秘書', '수석 비서': '首席秘書', '응원단장': '應援團長',
    '데이터 분석관': '數據分析師', '트레이닝 코치': '體能教練', '미디어 담당': '媒體負責',
    '스카우트': '球探', '전력 분석관': '戰力分析師', '유소년 코치': '青訓教練'
  });
  I.merge('vi', {
    '구단 비서': 'Thư ký CLB', '수석 비서': 'Thư ký trưởng', '응원단장': 'Trưởng nhóm cổ vũ',
    '데이터 분석관': 'Chuyên viên phân tích', '트레이닝 코치': 'HLV thể lực', '미디어 담당': 'Phụ trách truyền thông',
    '스카우트': 'Tuyển trạch viên', '전력 분석관': 'Chuyên viên phân tích lực lượng', '유소년 코치': 'HLV trẻ'
  });
  I.merge('es', {
    '구단 비서': 'Secretario del club', '수석 비서': 'Secretario jefe', '응원단장': 'Jefe de animación',
    '데이터 분석관': 'Analista de datos', '트레이닝 코치': 'Preparador físico', '미디어 담당': 'Responsable de medios',
    '스카우트': 'Ojeador', '전력 분석관': 'Analista de rendimiento', '유소년 코치': 'Entrenador juvenil'
  });
  I.merge('pt', {
    '구단 비서': 'Secretária do clube', '수석 비서': 'Secretária-chefe', '응원단장': 'Chefe da torcida',
    '데이터 분석관': 'Analista de dados', '트레이닝 코치': 'Preparador físico', '미디어 담당': 'Responsável de mídia',
    '스카우트': 'Olheiro', '전력 분석관': 'Analista de desempenho', '유소년 코치': 'Treinador de base'
  });

  /* 한국 리그 39개 구단 + 가상 빅클럽 — 뜻이 있는 이름이라 영어 표기를 준다
     (다른 언어는 영어 표기로 떨어진다. 실존 구단과 겹치지 않는 창작명이다) */
  I.merge('en', {
    '벽산 유나이티드': 'Byeoksan United', '독도 웨일즈': 'Dokdo Whales', '철마 SC': 'Cheolma SC',
    '전주 청솔': 'Jeonju Cheongsol', '울산 강철': 'Ulsan Steel', '수원 성곽': 'Suwon Fortress',
    '인천 항로': 'Incheon Seaway', '제주 바람': 'Jeju Wind', '부산 갈매기': 'Busan Gulls',
    '한성 레전드': 'Hanseong Legends', '황토 유나이티드': 'Hwangto United', '세종 하모니': 'Sejong Harmony',
    '광주 빛고을': 'Gwangju Bitgoeul', '남해 청람': 'Namhae Bluewave', '양양 서핑': 'Yangyang Surf',
    '충주 호수': 'Chungju Lake', '안동 하회': 'Andong Hahoe', '포항 제철': 'Pohang Steelworks',
    '창원 기계': 'Changwon Machines', '일산 호수': 'Ilsan Lake',
    '한강 FC': 'Hangang FC', '청춘 FC': 'Cheongchun FC', '별빛 레인저스': 'Starlight Rangers',
    '백호 유나이티드': 'Baekho United', '설악 FC': 'Seorak FC', '해운대 웨이브': 'Haeundae Wave',
    '무등 산악': 'Mudeung Highland', '대구 열매': 'Daegu Berry', '태백 정상': 'Taebaek Summit',
    '김포 바람개비': 'Gimpo Pinwheel', '파주 헤이리': 'Paju Heyri', '원주 치악': 'Wonju Chiak',
    '군산 항구': 'Gunsan Harbor', '목포 갯바람': 'Mokpo Seabreeze', '제천 한방': 'Jecheon Herbal',
    '속초 설악': 'Sokcho Seorak', '보령 머드': 'Boryeong Mud', '통영 한산': 'Tongyeong Hansan',
    '산청 지리산': 'Sancheong Jirisan',
    '실크로드 유나이티드': 'Silkroad United', '오로라 SC': 'Aurora SC', '화이트 타이거즈': 'White Tigers',
    '사하라 스콜': 'Sahara Squall', '북방 철인단': 'Northern Irons', '남십자 유나이티드': 'Southern Cross United',
    '알파 웨이브': 'Alpha Wave', '크라운 레전즈': 'Crown Legends', '아틀라스 유나이티드': 'Atlas United',
    '노르딕 블루윙스': 'Nordic Bluewings', '베를렌제 SC': 'Berlenze SC',
    '청룡 대표팀': 'Blue Dragons', '청룡': 'Blue Dragons',
    '꼬마일레븐 FC': 'Little Eleven FC', '꼬마일레븐': 'Little Eleven',
    '마지막 한 방': 'The Last Strike', '우리 골문의 마지막 벽': 'The Last Wall'
  });
})(window);
