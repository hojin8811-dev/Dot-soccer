/*! 꼬마일레븐 FC v112 — 코믹 톤 대사 표 (텍스트 전용).
     호진님 지시: "코믹 대사로 업그레이드" — 오프닝 4컷 · 창단식 비서 대사 · 감독 50명 소개 ·
     라커룸 이벤트 · 경기 중 비서 제보 · 결과서 한 줄 평의 '말투'만 바꾼다.
     ⚠ 이 파일은 문장만 담는다. 수치·밸런스·세이브 키·분기 조건은 절대 건드리지 않는다.
     결과서 한 줄 평(game.js coachOneLine)과 경기 종료 해설(match.js endMatch)이 같은 표를 쓴다.
     로드 순서: data.js → i18n.js → i18n-dict.js → i18n/* → … → js/v112.js → match.js → game.js */
(function (global) {
  'use strict';

  var DS = global.DS || (global.DS = {});
  var V = DS.V112 = {};

  /* 스코어·득점 순서만 보고 '어떤 경기였는지'를 고른다(랜덤 없음 → 같은 경기는 늘 같은 한 줄). */
  V.scenario = function (gf, ga, goals) {
    gf = Number(gf) || 0;
    ga = Number(ga) || 0;
    var list = (goals && goals.length) ? goals : [], i, d = 0, trailed = false;
    for (i = 0; i < list.length; i++) {
      d += (list[i] && list[i].side === 'away') ? -1 : 1;
      if (d < 0) { trailed = true; }
    }
    var margin = gf - ga;
    if (gf === 0 && ga === 0) { return 'nil'; }
    if (margin > 0) {
      if (trailed) { return 'comeback'; }
      if (margin >= 3) { return 'bigwin'; }
      /* v151c — 2골 차(2:0 · 3:1 …)를 1골 차와 같이 'win' 으로 묶어, 2:0 승리에도
         "한 골 차 승리" 가 찍혔다(호진 님 캡처). 1골 차와 2골 차를 따로 고른다. */
      if (margin === 2) { return 'win2'; }
      return 'win';
    }
    if (margin < 0) {
      if (-margin >= 3) { return 'bigloss'; }
      return 'loss';
    }
    return 'draw';
  };

  /* 결과별 코믹 한 줄 — 두 개씩 두어 같은 결과가 이어져도 문장이 겹치지 않게 한다. */
  V.DRIB = {
    nil: [
      '0대 0. 골대는 무사했고 관중석은 조용했습니다. 오늘의 수훈 선수는 양 팀 골키퍼입니다.',
      '0대 0. 양 팀이 사이좋게 골문을 비워 두고 돌아갔습니다. 기록지에는 “수비 성공”이라고 적겠습니다.'
    ],
    win: [
      '한 골 차 승리. 심장에는 나쁘고 승점에는 아주 좋은 경기였습니다.',
      '이긴 건 이겼는데 끝까지 손에 땀이 났습니다. 다음엔 두 골 차로 편하게 가죠.'
    ],
    /* v151c — 2골 차 승리 전용(2:0 · 3:1 …). 1골 차 문구와 섞이지 않는다. */
    win2: [
      '두 골 차 완승. 오늘은 막판까지 마음 놓고 볼 수 있었습니다.',
      '깔끔한 두 골 차 승리입니다. 다음 경기에서도 이 여유만 지킵시다.'
    ],
    bigwin: [
      '골 잔치입니다. 상대 골키퍼는 오늘 심판을 자주 쳐다봤습니다.',
      /* v151c — bigwin 은 margin >= 3 이라 '네 골 이상' 은 어긋났다(3:0 에도 붙었다) */
      '세 골 이상 벌어진 날은 인터뷰도 짧아집니다. 오늘은 웃으면서 들어가시죠.'
    ],
    comeback: [
      '역전승입니다. 하프타임에 뭘 먹였는지 궁금해질 정도의 후반이었습니다.',
      '뒤지다가 뒤집었습니다. 벤치에 있던 심장이 두 번 바뀐 경기였습니다.'
    ],
    draw: [
      '비겼습니다. “한 끗이 모자랐다”는 말, 오늘도 어김없이 나왔습니다.',
      '무승부. 이길 뻔했고 질 뻔했습니다. 승점 1점은 조용히 챙겼습니다.'
    ],
    loss: [
      '졌습니다. 오늘의 기록은 다음 주 훈련 계획서에 그대로 옮겨 적겠습니다.',
      '패배입니다. 상대가 잘한 건 인정하고, 우리가 못한 건 내일부터 고칩니다.'
    ],
    bigloss: [
      '우리 골문이 오늘은 연습장처럼 열려 있었습니다. 다음 주엔 자물쇠부터 준비하죠.',
      '큰 점수 차로 졌습니다. 이런 날은 영상 분석보다 산책이 먼저입니다.'
    ]
  };

  /* 결과서·중계가 함께 쓰는 한 줄. goals 는 {side:'home'|'away'} 배열이면 충분하다. */
  V.dribble = function (gf, ga, goals) {
    var k = V.scenario(gf, ga, goals);
    var arr = V.DRIB[k] || V.DRIB.draw;
    var i = ((Number(gf) || 0) * 3 + (Number(ga) || 0) * 5 + ((goals && goals.length) || 0)) % arr.length;
    return arr[i] || arr[0];
  };

  /* 검수용 — 7개 언어 사전에 이 표의 문장이 모두 들어 있는지 한 번에 확인한다. */
  V.lines = function () {
    var out = [], k, i;
    for (k in V.DRIB) {
      if (!V.DRIB.hasOwnProperty(k)) { continue; }
      for (i = 0; i < V.DRIB[k].length; i++) { out.push(V.DRIB[k][i]); }
    }
    return out;
  };
})(window);
