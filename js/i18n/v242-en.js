/*! 꼬마일레븐 FC v242 — 국제대회 나라 맞춤 영어 문구.
    국기·나라명 태그는 game.js intl242Tag 가 언어별로 직접 고르고,
    아래는 그 나라명이 다른 경로로 T() 를 거칠 때를 위한 최소 사전이다. */
(function (global) {
  var I = (global.DS || {}).I18N;
  if (!I) { return; }
  I.merge('en', {
    '이집트': 'Egypt',
    '나이지리아': 'Nigeria',
    '스페인': 'Spain',
    '네덜란드': 'Netherlands',
    '아르헨티나': 'Argentina',
    '브라질': 'Brazil',
    '멕시코': 'Mexico',
    '미국': 'United States',
    '일본': 'Japan',
    '독일': 'Germany',
    '포르투갈': 'Portugal',
    '프랑스': 'France',
    '잉글랜드': 'England',
    '대만': 'Taiwan'
  });
})(typeof window !== 'undefined' ? window : this);
