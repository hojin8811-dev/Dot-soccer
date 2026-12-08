/*! 꼬마일레븐 FC v70 — 진짜 축구 AI · 실시간 경기 엔진 (match.js · 초대형 피치 중계뷰 · 공 중심 2축 카메라 트래킹 · v69 퇴장·포메이션·전술 보존)
    v16: 전 프레임 Hard Separation(겹침 0) · 박스 타겟 슬롯 분산 · GK 보호 · 수비 복귀
    v17: TV 생중계 카메라(패닝·찬스 줌인) · 골 세레모니·Net Ripple(3초 리플레이는 v27에서 삭제) ·
         Web Audio 경기장 사운드 · 살아있는 관중석 · 캐스터/해설 2인 중계
    v18: GK 드리블 금지(숏패스 빌드업·롱킥 배급) · 수비 3줄 블록(DF–MF–FW) + 1~2인 존 압박 ·
         지속되는 일자 하이 라인 오프사이드 트랩 · 터치라인 교차점 스로인 + 패스 목표 클램프
    v19: 전술 스타일별 공격 패턴 + 탈취 후 5초 전환(Transition) 창 · 원투(월 패스) ·
         AI 감독의 실시간 맞대응(55/70/80분) · 코너·간접 프리킥 세컨볼 경합 ·
         경기 후 FM식 2D 슈팅 xG맵 + 평균 포지션/패스 연결망 계측
    v20: 라이브 터치라인 지시(공격 성향·압박 강도·수비 라인·공격 루트) ·
         포지션/현대 롤/주발이 실제 플레이에 반영(인버티드 윙어 컷인 · 전통 윙어 폭 ·
         DM 드롭 · B2B 늦은 침투 · CF 폴스나인 vs ST 뒷공간)
    v25: 실시간 전술카드 피치 오버레이(트랩 라인·압박 타겟 링·침투 화살표·티키타카 삼각선·
         중거리 조준 아크·포위 링·템포 파동·세트피스 조준) · 카드별 활성 HUD 게이지 ·
         캐릭터 연출(질주 잔상·발차기 스윙/충격파·슬라이딩 잔디/데칼·다이빙 고스트·
         세리머니 색종이·스턴 별·땀방울·에이스 링) · 확실한 킥오프 세리머니
    v29: 약측(반대편) 아이솔레이션 — 공이 한쪽에 몰려도 반대편 윙어·윙백은 터치라인 폭 유지 ·
         측면 압박 시 사이드 전환 롱패스(↔ 사이드 전환!) 판단 ·
         코너킥·공격 진영 프리킥 전용 대형(장신 CB 니어/파포스트 + 후방 커버 2 + 수비벽) ·
         크로스 곡선 궤적·낙하 지점 조준선·헤딩 경합 점프 연출 ·
         터치라인 지시 ↔ 상대 성향 전술 상성 실시간 피드백(M.matchupState) */
(function (global) {
  'use strict';

  var DS = global.DS;
  var U = DS.util;
  var rnd = U.rnd, range = U.range, chance = U.chance, clamp = U.clamp, pick = U.pick;

  var WORLD_W = 100;
  var WORLD_H = 154;          /* v97 — 실제 축구장 105m × 68m(1.544:1)에 맞춰 길이를 120 → 154로 늘렸다
                                 (폭 100 유지 = 좌우 로직 그대로, 세로만 1차원 확장). 이제 월드 1단위는
                                 가로·세로 모두 약 0.68m로 같아져 센터서클·박스가 실제 비율대로 선다. */
  var PITCH_K = WORLD_H / 120;   /* v97 — 120월드 기준으로 잡아 둔 '골라인에서의 거리'·피치 설비 값을 옮기는 배율(≈1.283) */
  var MID_Y = WORLD_H / 2;       /* v97 — 하프라인(기존 60) */
  var PACE = PITCH_K;               /* v97 — 월드가 길어진 만큼(1.283배) 선수·공의 왕복 시간이 늘어 경기 호흡이
                                    느려지지 않도록 기본 발놀림을 12% 올린다(전 구간을 그대로 1.283배 하면 v96과
                                    똑같아져 '넓어진 중원'이 사라진다). */
  var MATCH_SECONDS = 168;     /* v15 — ×1 배속에서 168초(2분 48초)에 90분 경기: 패스·침투·세트피스를 지켜보는 호흡 */
  var PER_MIN = MATCH_SECONDS / 90;   /* 경기 1분에 해당하는 시뮬레이션 초 (≈1.87초) */
  var MAX_SUBS = 5;
  var HAND_SIZE = 3;
  var CARD_LIMIT = 6;          /* 경기당 전술 카드 개입 최대 횟수 */
  /* v60 계측 — 3축이 실제 피치 움직임에 걸렸는지 하네스가 센다 */
  var v60t = { roleSyn: { home: 0, away: 0 }, cardSyn: 0, routePass: { home: {}, away: {} } };
  /* v65 계측 — 패스맵(출발·도착 좌표) · 선수별 리시브(볼 터치) · 공격 루트 분기.
     전 버전과 같은 잣대로 비교하려고 v64 에도 같은 계측만 얹은 기준본을 따로 둔다. */
  function blankV65() {
    return {
      pass: { home: [], away: [] },                            /* {f,t,x1,y1,x2,y2,k} 최대 4000 */
      touch: { home: {}, away: {} },                           /* 이름 → 리시브 횟수 */
      route: { home: { flank: 0, through: 0, arc: 0, box21: 0 }, away: { flank: 0, through: 0, arc: 0, box21: 0 } },
      lastArc: { home: -99, away: -99 },                       /* 아크 컷백 쿨타임 */
      try: { home: { box21: 0, box21Mate: 0, arc: 0, arcPass: 0 }, away: { box21: 0, box21Mate: 0, arc: 0, arcPass: 0 } },
      lastBox21: { home: -99, away: -99 },                     /* 박스 2:1 쿨타임 */
      isoBoost: { home: 0, away: 0 },                          /* 고립 보정이 실제로 걸린 횟수 */
      switchSide: { home: 0, away: 0 },                        /* 반대편(30+) 전환 패스 성사 */
      sepOver: 0, sepN: 0, sepMinPx: 999                       /* 분리 하한 실측 */
    };
  }
  var v65t = blankV65();

  /* ═════════ v65 — 공격 루트 다양화 · 전환 패스 · 스페이싱 ═════════
     호진님 작업지시서(키링 · 2026-12-02): ① 고립 선수 방지와 반대편 전환 패스
     ② 윙백·2선 오버래핑 침투 ③ 네 가지 공격 루트(측면 돌파·뒷공간 스루·아크 중거리·박스 2:1)
     ④ 선수 간 스페이싱 강화. 값은 이 표 한 곳에 모아 두었다(밸런스 조정은 여기만 만진다). */
  var V65 = {
    sideK: 8.5,            /* 반대편(|Δx| > 30) + 열린 공간(open > 8) 전환 패스 가산 */
    lateralK: 0.12,        /* 횡방향 전개 가산(패스 목표의 x 이동 × 계수) */
    fwdMid: 1.15,          /* mid 단계 종방향 편중 완화(1.35 → 1.15) */
    fwdFinal: 1.75,        /* final 단계는 v64의 직선성 유지(1.75). mid만 1.35 → 1.15로 완화한다 */
    isoK: 1.8, isoMax: 6.0,   /* 고립 보정: 팀 평균 리시브보다 적게 받은 선수에게 */
    sepK: 1.62,            /* v52 1.38 → 1.62(＋17%) 최소 중심 거리 */
    arcK: 0.34,            /* 박스 측면 → 아크 정면 컷백 시도 확률 */
    arcShotK: 0.62,        /* 아크에서 받은 첫 터치 중거리 슛 확률 */
    arcDirectK: 0.40,      /* 아크 정면에서 직접 중거리를 노릴 확률(쿨타임과 함께) */
    arcCool: 22,           /* 초 단위 쿨타임(양 팀 각각) */
    box21K: 0.34,          /* 박스 안 2:1 원투 시도 확률 */
    box21Cool: 20,
    boxSepK: 0.84,         /* 박스 안 쌍의 분리 하한 배율(좁게 서는 것이 정상) */
    box21Press: 12,        /* 박스 부근에서 2:1·아크 컷백을 볼 압박 범위(이보다 붙으면 슛 우선) */
    flankRunSide: 10       /* 측면 오버래핑 침투 판정: 가장 가까운 수비수 거리 기준 */
  };

  /* ═════════════ v66 ① — 크로스 존(사각지대): 슛 금지 · 크로스/컷백/컷인 ═════════════
     호진님: "크로스 자리에서 그냥 슛을 때려.. 정말 축구같지가 않아ㅜ"
     골라인 쪽 측면(|x−50| > 21 ≈ 14m)에서 골문까지 26 이내는 골문이 좁게만 보이는
     사각지대다. 여기서는 발 슛을 원천 차단하고 ① 골문 앞 컷백 ② 공중 크로스
     ③ 안쪽 컷인 드리블로 이어 간다. (헤더·발리 같은 공중 마무리는 그대로 살린다) */
  var V66 = {
    zoneX: 21,             /* 골문 중앙에서 이만큼 벗어나면 측면(월드 21 ≈ 14m) */
    zoneY: 26 * PITCH_K,             /* 골라인까지 이 거리 안쪽 = 사각지대 */
    zoneEdgeY: 1.1,        /* 골라인 바로 앞(문전 다툼)은 각도와 무관하게 그대로 둔다 */
    cutK: 0.72,            /* ① 골문 앞 컷백 시도 확률 */
    crossK: 0.90,          /* ② 공중 크로스 시도 확률(컷백이 안 될 때) */
    cutinK: 0.55,          /* ③ 안쪽 컷인 때 중앙 쪽으로 접는 비율(한 번에 사각지대를 벗어난다) */
    cutinCool: 2.2,        /* ③ 같은 선수가 연달아 컷인만 하지 않도록 두는 초 */
    emptyK: 0.75,          /* 빈 골문 5m — 밀어 넣는 확률 */
    oneFinXg: 0.10,        /* 컷백 원터치 마무리 보정 — 골문 앞 한 박자 슛의 질 */
    oneFinAcc: 0.02,
    emptyNetD: 5.7 * PITCH_K,        /* 예외 — 빈 골문 5m 이내(거의 골라인)는 밀어 넣는다 */
    emptyNetGk: 11 * PITCH_K,        /* 골키퍼가 골라인에서 이만큼 떨어져 있으면 '빈 골문' */
    logMax: 400            /* QA — 발 슛 위치 로그 상한 */
  };
  function blankV66() {
    return {
      zone: { home: 0, away: 0 }, cut: { home: 0, away: 0 }, cross: { home: 0, away: 0 },
      cutin: { home: 0, away: 0 }, mate: { home: 0, away: 0 }, cutinCool: 0, empty: 0, crossShot: 0, oneFin: 0,
      cutTry: { home: 0, away: 0 }, cutFail: { home: 0, away: 0 }, cutRecv: { home: 0, away: 0 }, cutGive: 0,
      cutinShot: { home: 0, away: 0 },
      crossTry: { home: 0, away: 0 }, crossFail: { home: 0, away: 0 },
      foot: { home: 0, away: 0 }, wideFoot: { home: 0, away: 0 }, log: []
    };
  }
  var v66t = blankV66();

  /* ═════════════ v67 — 수비라인 하프라인 제한 · 스페이싱 재보정 ═════════════
     호진님(90+1' 속초전 캡처): "아직도 상대편은 몰려있는게 심하고 밑에 수비라인이
     하프라인까지 올라옴"
     ① 수비라인 상한 — 어떤 전술·카드·지시가 겹쳐도 최후방 라인이 하프라인(깊이 60)까지
        올라오지 않는다. 일반·전방압박 45 · 공격 전환 46 · 총공세 50. 블록도 47(총공세 50).
     ② 스페이싱 — v66에서 토큰을 0.49로 줄이며 화면 간격이 좁아 보이던 것을 SEP_K
        1.62 → 2.08(+28%)로 되돌려 v65보다 넓게 잡는다. 박스 안 쌍은 boxSepK로 완화.
     ③ 상대 뭉침 — 공 쪽 압축·끌림·2선 간격을 완화해 공 주변에 7~8명이 몰리지 않게. */
  var V67 = {
    lineCap: 45 * PITCH_K,           /* 일반·수비·전방압박 — 수비라인 최대 깊이(월드) */
    lineCapAtk: 46 * PITCH_K,        /* 공격 전환 */
    lineCapAllout: 50 * PITCH_K,     /* 총공세 — 하프라인(MID_Y)보다 10*K 뒤 */
    blockCap: 47 * PITCH_K,          /* blockOf 3줄 블록의 DF 깊이 상한 */
    blockCapAllout: 50 * PITCH_K,
    trapCap: 49 * PITCH_K,           /* 오프사이드 트랩을 켜도 하프라인 앞에서 멈춘다 */
    sepK: 2.08,            /* v66 1.62 → 2.08(+28%) — 실제 화면 최소 간격을 v65보다 넓게 */
    carrierSepK: 1.30,     /* 공 소유자와의 쌍만 푸는 비율 — 압박·태클이 닿는 거리 유지 */
    boxSepK: 0.82,         /* 박스 안 쌍은 좁게 서는 것이 축구다(골 밸런스 보호) */
    pull: 4.6,             /* 수비 시 공 쪽으로 붙는 좌우 한계(월드) — v52 5.2 */
    atkKx: 0.80,           /* 공격 대형의 '공 쪽 압축' 계수 — v52 1.00 */
    atkKy: 0.80,
    holdSpan: 1.15,        /* 공 쪽 끌림이 사라지는 거리 계수(클수록 빨리 자기 자리로) — v52 1.00 */
    pressRadiusK: 0.135,   /* 압박 반경 계수 — v52 0.150 */
    pressRadius0: 7.2,     /* 압박 반경 기본값 — v52 7.6 */
    sampleEvery: 12        /* QA 계측 표본 간격(프레임) */
  };
  function blankV67() {
    return {
      frames: 0, samples: 0,
      lineMax: { home: 0, away: 0 }, lineSum: { home: 0, away: 0 }, lineN: { home: 0, away: 0 },
      blkMax: { home: 0, away: 0 },               /* blockOf 수비라인 최대 깊이 */
      blkArr: { home: [], away: [] }, lineYArr: { home: [], away: [] }, lineArr: { home: [], away: [] },
      overCapLine: { home: 0, away: 0 },
      lineMaxLead: { home: 0, away: 0 },          /* 지고 있는 팀의 라인 최고 깊이 */
      overCap: { home: 0, away: 0 },              /* 상한(46/50)을 넘은 표본 수 */
      alloutFrames: { home: 0, away: 0 }, attackFrames: { home: 0, away: 0 },
      crowdSum: { home: 0, away: 0 }, crowdMax: { home: 0, away: 0 },
      crowdNear: { home: 0, away: 0 },            /* 팀별 공 주변 인원 합 */
      crowdFrames: { home: 0, away: 0 },          /* 공 주변 5명+ 프레임 */
      nnSum: { home: 0, away: 0 }, nnN: { home: 0, away: 0 }, nnMin: { home: 999, away: 999 },
      pairN: 0, pairUnder: 0,                     /* 토큰 지름×1.30(화면 px) 안에 붙은 쌍 */
      carrierN: 0, carrierSum: 0, carrierInReach: 0, carrierNearReach: 0,
      dfGapSum: 0, dfGapN: 0, mfGapSum: 0, mfGapN: 0
    };
  }
  var v67t = blankV67();
  /* v67 QA 계측 — 수비라인 깊이·공 주변 뭉침·최소 간격을 한곳에서 잰다.
     화면 px 기준은 v52 와 같은 잣대(dia = 토큰 지름 × 토큰 배율 없음)를 써 v66과 직접 비교한다. */
  function v67Watch() {
    v67t.frames += 1;
    if (v67t.frames % V67.sampleEvery !== 0) { return; }
    if (play.phase !== 'play' || !players.length) { return; }
    v67t.samples += 1;
    var dia = 2 * SPR_H * TOKEN_R;
    var i, j, a, b, d, best, near, sid, depth, tac, cap;
    var lead = { home: M.homeScore - M.awayScore, away: M.awayScore - M.homeScore };
    for (var si = 0; si < 2; si++) {
      sid = si === 0 ? 'home' : 'away';
      tac = effTactic(sid);
      if (tac === 'allout') { v67t.alloutFrames[sid] += 1; }
      else if (tac === 'attack') { v67t.attackFrames[sid] += 1; }
      /* ① 엔진이 잡은 수비라인 — lineYOf(수비 라인) 와 blockOf(3줄 블록 DF) 깊이를 항상 기록.
         호진님 지적의 '하프라인(60)까지 올라옴'은 이 두 값으로 판정한다. */
      var bk = blockOf(sid);
      var bdep = sid === 'home' ? (WORLD_H - bk.dfY) : bk.dfY;
      var ldep = sid === 'home' ? (WORLD_H - lineYOf(sid)) : lineYOf(sid);
      v67t.blkArr[sid].push(Math.round(bdep * 10) / 10);
      v67t.lineYArr[sid].push(Math.round(ldep * 10) / 10);
      v67t.blkMax[sid] = Math.max(v67t.blkMax[sid], Math.round(bdep * 10) / 10);
      cap = tac === 'allout' ? V67.lineCapAllout : (tac === 'attack' ? V67.lineCapAtk : V67.lineCap);
      if (bdep > (tac === 'allout' ? V67.blockCapAllout : V67.blockCap) + 0.6) { v67t.overCap[sid] += 1; }
      if (ldep > cap + 0.6) { v67t.overCapLine[sid] = (v67t.overCapLine[sid] || 0) + 1; }
      /* ② 실제 DF 평균 y — 수비 중(상대가 공을 잡고 있고 공이 우리 진영 밖 하프라인 부근까지)
         프레임의 분포. 되돌아오는 중(recover)·공격 중은 제외. */
      var defending = (play.atkSide !== sid) && play.recoverT <= 0 && progressOf(sid, ball.y) < 0.58;
      if (defending) {
        depth = sid === 'home' ? (WORLD_H - defLineY(sid)) : defLineY(sid);
        v67t.lineArr[sid].push(Math.round(depth * 10) / 10);
        v67t.lineN[sid] += 1;
        v67t.lineSum[sid] += depth;
        if (depth > v67t.lineMax[sid]) { v67t.lineMax[sid] = Math.round(depth * 10) / 10; }
        if (lead[sid] < 0 && depth > v67t.lineMaxLead[sid]) { v67t.lineMaxLead[sid] = Math.round(depth * 10) / 10; }
      }
      /* 공 주변(토큰 지름 × 2.4) 인원 — 팀별 */
      near = 0;
      for (i = 0; i < players.length; i++) {
        b = players[i];
        if (b.off || b.side !== sid || isGK(b)) { continue; }
        if (pxDist(b.x, b.y, ball.x, ball.y) < dia * V52.ballK) { near += 1; }
      }
      v67t.crowdNear[sid] += near;
      if (near > v67t.crowdMax[sid]) { v67t.crowdMax[sid] = near; }
      if (near >= V52.crowdN) { v67t.crowdFrames[sid] += 1; }
      /* 같은 편 최근접 동료 거리 · 붙은 쌍 · 줄 간격 */
      var dsum = 0, dn = 0, msum = 0, mn = 0, fsum = 0, fn = 0;
      for (i = 0; i < players.length; i++) {
        a = players[i];
        if (a.off || a.side !== sid) { continue; }
        best = 999;
        for (j = 0; j < players.length; j++) {
          b = players[j];
          if (j === i || b.off || b.side !== sid) { continue; }
          d = pxDist(a.x, a.y, b.x, b.y);
          if (d < best) { best = d; }
        }
        if (best < 999) {
          v67t.nnSum[sid] += best; v67t.nnN[sid] += 1;
          if (best < v67t.nnMin[sid]) { v67t.nnMin[sid] = Math.round(best * 10) / 10; }
        }
        if (isGK(a)) { continue; }
        var g = groupOf(a);
        if (g === 'DF') { dsum += a.y; dn += 1; }
        else if (g === 'MF') { msum += a.y; mn += 1; }
        else { fsum += a.y; fn += 1; }
      }
      if (dn && mn) { v67t.dfGapSum += Math.abs(msum / mn - dsum / dn); v67t.dfGapN += 1; }
    }
    /* 수비수–공 소유자 접근도 — 분리(SEP_K)가 너무 세면 태클·볼 탈취가 불가능해진다 */
    if (ball.carrier) {
      var cmin = 999, cq;
      for (i = 0; i < players.length; i++) {
        cq = players[i];
        if (cq.off || cq.side === ball.carrier.side || isGK(cq)) { continue; }
        d = pxDist(cq.x, cq.y, ball.carrier.x, ball.carrier.y);
        if (d < cmin) { cmin = d; }
      }
      if (cmin < 999) {
        v67t.carrierN += 1; v67t.carrierSum += cmin;
        if (cmin < ballReach()) { v67t.carrierInReach += 1; }
        if (cmin < ballReach() * 1.25) { v67t.carrierNearReach += 1; }
      }
    }
    /* 붙은 쌍 (양 팀 전체, v52 와 같은 잣대) */
    for (i = 0; i < players.length; i++) {
      a = players[i];
      if (a.off) { continue; }
      for (j = i + 1; j < players.length; j++) {
        b = players[j];
        if (b.off) { continue; }
        v67t.pairN += 1;
        if (pxDist(a.x, a.y, b.x, b.y) < dia * V52.nearK) { v67t.pairUnder += 1; }
      }
    }
  }

  /* ═════════════ v69 — 퇴장(10 vs 11) 현실화 · 프리미어리그 강팀급 포메이션·전술 움직임 ═════════════
     호진님: "한명이 퇴장을 당했는데도 내가 압도하던데? 그리고 너가 플레이 해보고 정말 전술대로
     움직이는지 포메이션대로 움직이는지 진짜 프리미어리그 강팀의 포메이션처럼 케릭들이 움직이는지"
      ① 수적 열세(sumShort) — 남은 선수가 더 뛰어야 하므로 체력 소모가 늘고, 두 줄 블록이 좁아지며
         (4-4-1 / 4-3-2), 압박 인원·전방 침투 인원·박스 인원이 줄어 점유·슈팅이 현실적으로 밀린다.
      ② 수적 우위(sumAdv) — 마크가 없는 프리맨(여유 선수)을 패스 타깃으로 우대하고, 박스 인원을
         한 명 더 보내 점유·패스 순환·박스 진입이 확실히 살아난다.
      ③ 포메이션 인 포제션 대형 — 4-3-3 2-3-5 · 4-2-3-1 더블 볼란치+10번 포켓 · 3-5-2 윙백 폭 ·
         4-4-2 두 줄+투톱 연계를 좌표로 만든다(공 소유 시에만).
      ④ 전술별 움직임 — 티키타카(삼각 지원·리사이클) · 역습(컴팩트 블록→5초 스프린트·스루) ·
         측면(오버래핑·2대1·크로스/컷백)의 차이를 실측 가능한 수치로 벌린다.
      ⑤ 볼-사이드 슬라이딩 — 수비 블록 전체가 공 쪽으로 질서 있게 횡이동하며 중앙을 먼저 잠근다.
     값은 이 표 한 곳에 모아 둔다(V69.on = 0 이면 v68 동작 그대로 = A/B 대조군). */
  var V69 = {
    on: 1,                 /* QA A/B — 0 이면 v68(v67 엔진) 동작 그대로, 계측만 돈다 */
    /* ① 수적 열세 */
    shortDrain: 1.18,      /* 남은 선수의 체력 소모 배율(한 명이 더 뛴다) */
    shortPress: -16,       /* 압박 지표 감소 */
    shortPressN: 1,        /* 압박에 붙는 최대 인원 */
    shortBankK: 0.70,      /* 두 줄 블록 전후 간격 축소(4-4-1 컴팩트) */
    shortWidthK: 0.88,     /* 블록 폭 축소 */
    shortLineDrop: 3.5,    /* 수비 라인을 조금 내린다 */
    shortPushK: 0.55,      /* 공격 시 전진 폭 감축(전방 인원 제한) */
    shortBox: 2,           /* 박스 슬롯 수(정상 4) */
    shortClear: 0.16,      /* 압박받을 때 걷어내기 성향 가산 */
    numK: 0.13,            /* 수적 우위/열세의 경합·점유·xG·슛 계수(+1 ≈ ×1.13) */
    shortErr: 1.22,        /* 수적 열세 팀의 패스 오차 배율 */
    /* ② 수적 우위 */
    advFreeBonus: 11,      /* 마크·견제가 없는 프리맨에게 주는 패스 가산 */
    advOpenDist: 8.5 * PITCH_K,      /* 프리맨 판정 — 가장 가까운 상대가 이보다 멀면 '비어 있다' */
    advBox: 1,             /* 박스 슬롯 +1 */
    advPress: 5,           /* 압박 지표 소폭 가산 */
    /* ③ 포메이션 인 포제션 */
    shapeW: 0.68,          /* 포메이션 대형 블렌딩 비중(24경기 2.08골 기준) */
    shapeBallK: 0.12,      /* 대형 전체가 공 쪽으로 따라가는 비율(좌우) */
    /* ④ 전술 */
    tikiGapK: 0.84,        /* 티키타카 지원 삼각 거리 축소 */
    tikiThird: 1,          /* 티키타카: 세 번째 지원을 대각선 하프스페이스로 */
    counterWin: 5.2,       /* 역습: 탈취 후 전방 스프린트 창(초) */
    counterPush: 9 * PITCH_K,      /* 역습 창에서 공격 라인이 더 뛰어오르는 거리 */
    counterThrough: 14,    /* 역습 창 스루패스 가산 */
    wideTwo: 1,            /* 측면: 같은 쪽 2대1 지원 */
    wideCross: 0.10,       /* 측면 크로스 확률 가산 */
    /* ⑤ 볼-사이드 슬라이딩 */
    bsK: 0.16, bsMax: 5.0, /* 블록 전체 횡이동 (공 x − 50) × 계수, 최대 ±5 */
    bsThreat: 0.34,        /* 공이 우리 진영(threat) 이상일 때만 본격적으로 붙는다 */
    sampleEvery: 12
  };
  function blankV69() {
    return {
      frames: 0, samples: 0,
      pos: { home: {}, away: {} },                     /* 이름 → {n,x,y,x2,y2,pos,base} */
      posIn: { home: {}, away: {} },                   /* 공 소유 시 선수별 평균 좌표 */
      posDef: { home: {}, away: {} },                  /* 수비 시 선수별 평균 좌표 */
      grp: { home: {}, away: {} },                     /* 공 소유 시 그룹별 평균 좌표 */
      grpDef: { home: {}, away: {} },                  /* 수비 시 그룹별 평균 좌표 */
      pass: { home: blankPass(), away: blankPass() },
      tri: { home: { n: 0, two: 0, ok: 0 }, away: { n: 0, two: 0, ok: 0 } },
      num: { home: { frames: 0, sum: 0 }, away: { frames: 0, sum: 0 } },
      short: { home: { secs: 0, poss: 0 }, away: { secs: 0, poss: 0 } },
      red: { home: [], away: [] },
      qaRed: null,
      shape: { home: 0, away: 0 },                     /* 인 포제션 대형이 적용된 프레임 */
      freeMan: { home: 0, away: 0 }                    /* 프리맨 패스 수 */
    };
  }
  function blankPass() { return { n: 0, d: 0, short: 0, mid: 0, long: 0, through: 0, cross: 0, cut: 0, back: 0, sw: 0 }; }
  /* ═════════ v71 — 공·선수 움직임 · 박스 움직임 · 말풍선 ═════════
     호진님(2026-12-02): 포켓리그 영상 비교 — "공 움직임이 더 중요해, 여긴 뚝뚝 끊기는 느낌도 없고"
     · 공: 터치&롤 드리블(스프링 제거) · 높이 비례 그림자 · 첫 터치 흐름
     · 선수: 속도 벡터 관성(가속·턴) · 조깅/스프린트 완급
     · 박스: 문전 쇄도(공격) · 골문 앞 각도 차단(수비) · GK 각도 줄이기 */
  var V71 = { on: 1, gkNarrow: 6.4, boxRushProg: 0.68, boxBlockW: 0.74 };
  function blankV71() {
    return {
      boxBlock: { home: 0, away: 0 }, boxRush: { home: 0, away: 0 },
      gkOut: { home: 0, away: 0 }, gkOutMax: { home: 0, away: 0 },
      boxFrames: { home: 0, away: 0 }
    };
  }
  var v71t = blankV71();
  /* ═════════ v75 — 수비수 ↔ 골키퍼 전후 질서 ═════════
     호진님(2026-12-03): "공이 박스로 들어오면 골키퍼가 골라인을 떠나 앞으로 나오는데,
     수비수들이 골키퍼 등 뒤(골라인 쪽)로 내려가서 수비하는 그림" — GK보다 뒤에서
     수비하는 수비수는 실제 축구에 없다. 박스 수비 라인을 GK 전진보다 앞(골라인에서 멀게)
     세우고, 일반 인플레이에서는 수비수의 최종 목표가 GK보다 최소 dfGap 만큼 앞서도록
     안전장치를 건다. */
  var V75 = {
    on: 1,
    cbOn: 9.8 * PITCH_K, cbLat: 0.30,   /* 박스 수비 라인: 골라인에서의 거리(월드 유닛) — CB 9.8~11.0 */
    dfOn: 11.5 * PITCH_K, dfLat: 0.14,  /* 그 외 수비수(풀백·윙백) 11.5~12.5 */
    gkBase: 4.6 * PITCH_K, gkNear: 3.6 * PITCH_K, gkShot: 3.8 * PITCH_K, /* GK 기본 전진 4.6 · 공 근접 추가 3.6(최대 8.2) · 슛 순간 3.8 */
    dfGap: 2.0 * PITCH_K,                 /* 수비수는 GK보다 최소 2.0유닛 앞(골라인에서 멀게) */
    gkNormMax: 22 * PITCH_K,              /* '정상 위치'로 보는 GK 깊이 상한(코너·종료 직전 골키퍼 가담은 제외) */
    sealGap: 1.2 * PITCH_K,               /* 물리 보정: separate() 뒤에도 GK보다 최소 1.2유닛 앞 */
    sealMin: 3.0 * PITCH_K                /* GK가 이보다 더 깊으면(골라인 근처) 물리 보정은 하지 않는다 */
  };
  function blankV75() {
    return {
      on: false,
      frames: 0, pairs: 0, behind: 0, behind2: 0, tbehind: 0, tbehind2: 0,
      boxFrames: 0, boxPairs: 0, boxBehind: 0, outFrames: 0, outPairs: 0, outBehind: 0,
      deepFrames: 0, deepPairs: 0, deepBehind: 0,
      gkMax: 0, gkSum: 0, gkN: 0, gapMin: 99, gapSum: 0, gapN: 0,
      cbBehind: 0, cbPairs: 0, runMax: 0, worst: null
    };
  }
  var v75t = blankV75();
  /* ═════════ v81 — 수비 블록 복귀(공 뒤로 내려서기) · 3줄 압축 · 복귀 스프린트 ═════════
     호진님(2026-12-04): "정말 축구같은 포메이션 게임을 원하는데 화면상으론 너무 구멍이 많아",
     "공격수가 박스 앞까지 치고 들어오는데 수비수들이 하프라인 근처에 남아 골대 앞이 비어 있다".
     v80까지 defendTarget의 깊이는 lineY(라인 높이) ± band에 묶여 있었고, 골문 앞 각도 차단(v71)은
     공이 박스 8유닛 앞(boxD+8)까지 들어와야 켜졌다. 그래서 공이 25~45유닛 구간을 치고 내려오는
     동안 수비 라인이 그 자리에 머물렀다. v81은 ① 공이 우리 진영에 들어오면 수비 목표를 '공-골문
     사이'(공보다 최소 dfGap 골대 쪽)로 내리고 ② 박스 앞 각도 차단을 boxD+18부터 부드럽게 켜고
     ③ 수비 시 DF–MF–FW 세 줄 간격을 압축하며 ④ 되돌아가는 수비수에게 스프린트를 붙인다. */
  var V81 = {
    on: 1,
    dropThr: 66,        /* 공이 골문에서 이 거리 안으로 들어오면 수비 라인은 라인 높이에 묶이지 않는다 */
    dropRamp: 18,       /* 가중치 0→1 램프 폭 */
    dfGapK: 0.34, dfGapMin: 5.0, dfGapMax: 15.0,   /* 내려서는 거리 = 공 깊이의 34%(5~15유닛) 골대 쪽 */
    dmGap: 3.0, minDepth: 7.0,   /* DM은 공 바로 앞, 골키퍼 앞 7유닛보다 깊게는 가지 않는다 */
    fwLead: 13.0,                /* 최전방은 수비 시 공보다 이만큼(13유닛) 이상 올라서지 않는다 */
    boxTrig: 18, boxFull: 5,     /* v71 각도 차단: boxD+18부터 켜지고 boxD+5에서 최대 */
    mfK: 0.20, fwK: 0.38,        /* 수비 시 MF/FW 라인 간격 압축 비율 */
    retreatK: 1.18, retreatD: 5.0 /* 목표까지 5유닛 넘게 남았을 때 복귀 스프린트 1.18배 */
  };
  function blankV81() {
    return {
      on: false, frames: 0, deepFrames: 0,
      dfPairs: 0, dfTgtAhead: 0, dfTgtGapSum: 0, dfTgtGapMin: 99, dfPosAhead: 0,
      inBoxSum: 0, inMouthSum: 0, inBoxMin: 99, inBoxMax: 0,
      gapDFSum: 0, gapMFSum: 0, gapN: 0, dfN: 0, mfN: 0, fwN: 0,
      retN: 0, retSprint: 0, sprintSum: 0,
      nearFrames: 0, nearBoxSum: 0, nearMouthSum: 0,
      atkN: 0, atkGapDFSum: 0, atkGapMFSum: 0, atkDFSum: 0, atkMouthSum: 0,
      worst: null
    };
  }
  var v81t = blankV81();
  /* ═════════ v82 — 진짜 축구 AI: 템포 3단계 · 포지션 앵커링 · 순환 패스 · 원투/오버래핑 · 세컨볼/블록 · 세트피스 대형 ═════════
     호진님 설계서(2026-12-04 《진짜 축구처럼 만드는 핵심 AI 엔진 개선설계서》):
       "점수 시뮬레이션이나 공만 쫓아다니는 '동네 유치원 축구'를 벗어나, 실제 축구 중계를 보는
        듯한 공간 활용, 템포 완급 조절, 좌우 전환 빌드업". 네 가지 해결책(① 포지션 앵커링 스프링
       ② 순환 패스·반대 전환 ③ 템포 3단계 ④ 볼 물리·퍼스트 터치 딜레이) 전부 + 우리가 제안한
       3대 요소(원투·풀백 오버래핑 · 세컨볼/슈팅 블록 · 코너/프리킥 세트피스 대형)를 한 판에 넣는다.
     · 템포: 공 위치(진행도)로 빌드업 0.90 / 전개 1.17 / 파이널 서드 1.46 — 판단 간격·오프더볼 속도·
       패스 속도·침투 주기가 함께 완급을 탄다(배속 ×1/×2/×3 과는 별개 축).
     · 앵커링: 앵커에서 끌려 나간 만큼만 스프링으로 되돌린다. v81 수비 복귀(공-골문 사이)와
       v71 박스 각도 차단은 '골대 쪽으로 내려선 상태'라 손대지 않는다.
     · 순환: 앞이 막히면 백패스·횡패스·반대 전환으로 돌린다(대각 롱볼 일변도 탈피).
     · 원투/오버래핑: 패스한 선수의 주고 뛰기 + 윙어가 잡으면 같은 쪽 풀백이 터치라인을 겹쳐 올라간다.
     · 세컨볼: 슛 라인에 선 수비수의 몸 맞고 굴절(블록) · GK 펀칭/선방/골대 튕김 → 쇄도·재슈팅.
     · 세트피스: 코너·박스 앞 프리킥은 박스 대형을 킥 순간에 정확히 스냅하고 벽·존을 세운다. */
  var V82 = {
    on: 1,
    /* ① 템포 3단계 */
    zoneBuild: 0.36, zoneFinal: 0.66,      /* 진행도: <0.36 빌드업 · 0.36~0.66 전개 · >0.66 파이널 서드 */
    tBuild: 0.90, tMid: 1.17, tFinal: 1.46,
    decK: 0.75, decMin: 0.62, decMax: 1.18, /* 판단 간격 = 기본 / (1 + (템포−1)×0.75) */
    atkSpdK: 0.22,                          /* 공격 팀 오프더볼 이동 = 1 + (템포−1)×0.22 */
    passSpdK: 0.25,                         /* 패스 속도 = 1 + (템포−1)×0.25 */
    runK: 0.55,                             /* 침투 주기 = 기본 / (1 + (템포−1)×0.55) */
    buildLongPen: 8,                        /* 빌드업 구간의 무리한 롱볼 감점 */
    /* ② 포지션 앵커링 */
    anchorDF: 24 * PITCH_K, anchorMF: 28 * PITCH_K, anchorFW: 32 * PITCH_K,   /* 허용 반경(월드 유닛) */
    pressAllow: 11 * PITCH_K,                /* 공을 직접 쫓는 선수는 이만큼 더 나가도 된다 */
    tether: 1, spring: 1,                    /* 추적 목표 클램프 / 잔여 스프링 */
    springK: 1.55, springMax: 5.0 * PITCH_K, springLat: 0.85,
    /* ③ 순환 패스 · 반대 전환 */
    circK: 13, circFlatK: 8, circMidBonus: 4, swK: 8, swOpen: 10, blockFwdOpen: 7.5,
    finalSwK: 5,
    /* ④ 원투 · 오버래핑 */
    giveGoAdd: 0.14, giveGoPassT: 1.3, runGiveGo: 12, ovAdd: 0.16,
    /* ⑤ 세컨볼 · 슈팅 블록 */
    blockMinD: 8.0 * PITCH_K, blockR: 6.8 * PITCH_K, blockK: 0.85, blockCool: 2.6, blockMax: 8, blockCap: 0.55,
    surgeT: 1.1, surgeSpd: 1.14,
    /* ⑥ 세트피스 대형 */
    spSnap: 1, spAtkMin: 4, spDefMin: 3
  };
  function blankV82() {
    return {
      on: false, frames: 0,
      zone: { build: 0, mid: 0, final: 0 },
      tempoSum: { build: 0, mid: 0, final: 0 },
      dec: { build: 0, mid: 0, final: 0 },
      passN: { build: 0, mid: 0, final: 0 }, passSpd: { build: 0, mid: 0, final: 0 }, passDist: { build: 0, mid: 0, final: 0 },
      spdSum: { build: 0, mid: 0, final: 0 }, spdN: { build: 0, mid: 0, final: 0 },
      sprintN: { build: 0, mid: 0, final: 0 }, plyN: { build: 0, mid: 0, final: 0 },
      anchorN: 0, anchorSum: 0, anchorMax: 0, anchorOver: 0, springN: 0, springOverSum: 0,
      tetherN: 0, chaseN: 0, chaseOver: 0, chaseOverSum: 0, chaseMax: 0, chaseTgtOver: 0,
      fwdBlocked: 0, circ: 0, circFlat: 0, sw: 0, decN: 0,
      giveGo: 0, overlap: 0, cutOverlap: 0,
      block: { home: 0, away: 0 }, blockShot: 0, blockCand: 0, blockNoLane: 0, blockSkip: 0, rebScramble: 0, rebShot: 0, parry: 0, post: 0,
      sp: { corner: 0, fk: 0, spN: 0, atkInBox: 0, defInBox: 0, wall: 0, gkOn: 0 },
      touchN: 0, trapSum: 0, trapLong: 0,
      coolBlock: { home: 0, away: 0 },
      log: []
    };
  }
  var v82t = blankV82();
  /* ── v82 ① — 경기 템포 3단계 ── */
  function v82ZoneOf(side) {
    var prog = progressOf(side, ball.y);
    if (prog < V82.zoneBuild) { return 'build'; }
    if (prog < V82.zoneFinal) { return 'mid'; }
    return 'final';
  }
  function v82TempoOf(side) {
    if (!V82.on) { return 1; }
    var z = v82ZoneOf(side);
    return z === 'build' ? V82.tBuild : (z === 'mid' ? V82.tMid : V82.tFinal);
  }
  function v82DecK(side) {
    if (!V82.on) { return 1; }
    return clamp(1 / (1 + (v82TempoOf(side) - 1) * V82.decK), V82.decMin, V82.decMax);
  }
  function v82SpdK(side) { return V82.on ? 1 + (v82TempoOf(side) - 1) * V82.atkSpdK : 1; }
  function v82PassK(side) { return V82.on ? 1 + (v82TempoOf(side) - 1) * V82.passSpdK : 1; }
  function v82RunK(side) {
    return V82.on ? clamp(1 + (v82TempoOf(side) - 1) * V82.runK, 0.72, 1.32) : 1;
  }
  /* ── v82 ② — 포지션 앵커 반경 ── */
  function v82AnchorR(p, chase) {
    var r = isDefGroup(p) ? V82.anchorDF : (isMidGroup(p) ? V82.anchorMF : V82.anchorFW);
    return chase ? r + V82.pressAllow : r;
  }
  /* ── v82 ④ — 윙어가 공을 잡으면 같은 쪽 풀백·윙백이 터치라인으로 오버래핑 ── */
  function v82OverlapRun(p) {
    if (!p || p.off || isGK(p)) { return false; }
    var i, q, best = null, bv = -1e9, d, fwd, dir = goalDir(p.side), left = p.x < 50;
    for (i = 0; i < players.length; i++) {
      q = players[i];
      if (q === p || q.side !== p.side || q.off || isGK(q)) { continue; }
      if (!(q.pos === 'LB' || q.pos === 'RB' || q.pos === 'LWB' || q.pos === 'RWB')) { continue; }
      if ((q.x < 50) !== left) { continue; }
      fwd = (p.y - q.y) * dir;
      if (fwd < -8 || fwd > 38) { continue; }
      d = Math.hypot(q.x - p.x, q.y - p.y);
      if (d < 3 || d > 40) { continue; }
      if (isOffsidePos(q)) { continue; }
      if (26 - d > bv) { bv = 26 - d; best = q; }
    }
    if (!best) { return false; }
    best.runTo = { x: clamp(left ? 4.6 : WORLD_W - 4.6, 3, 97), y: clamp(p.y + dir * range(7, 16), 4, WORLD_H - 4) };
    best.runT = 2.0;
    best.overlapT = 2.6;
    v82t.overlap += 1;
    if (bubbleGateOK(p.side, 'v82ov', 3.2)) { bubbleUnique(best, '↗ 오버래핑!', '#c8f169', 1.2); }
    return true;
  }
  /* ── v82 ⑤ — 슈팅 블록: 슛 라인 위에 선 수비수 ── */
  function v82BlockCandidate(p, s) {
    var defSide = p.side === 'home' ? 'away' : 'home';
    var ax = (s.ox != null) ? s.ox : p.x, ay = (s.oy != null) ? s.oy : p.y;
    var gy = attackGoalY(p.side);
    var vx = 50 - ax, vy = gy - ay, vl = Math.max(0.001, Math.hypot(vx, vy));
    var ux = vx / vl, uy = vy / vl, i, q, dx, dy, t, perp, dd;
    var best = null, bd = 999;
    for (i = 0; i < players.length; i++) {
      q = players[i];
      if (q.side !== defSide || q.off || isGK(q)) { continue; }
      dx = q.x - ax; dy = q.y - ay;
      t = dx * ux + dy * uy;
      if (t < 0.6) { continue; }
      if (t > vl * 0.96) { continue; }
      perp = Math.abs(dx * -uy + dy * ux);
      dd = Math.hypot(dx, dy);
      /* v82 — 라인 위가 아니어도 슈터 바로 앞(3.6유닛)에서 다가오는 수비수는 몸으로 막는다 */
      if (perp > V82.blockR && dd > 3.6) { continue; }
      if (dd < bd) { bd = dd; best = q; }
    }
    if (!best) { v82t.blockNoLane += 1; }
    return best;
  }
  function v82TryBlock(p, s, gk) {
    if (!V82.on || !s || s.pk || s.fin) { return false; }
    var defSide = p.side === 'home' ? 'away' : 'home';
    var ox = (s.ox != null) ? s.ox : p.x, oy = (s.oy != null) ? s.oy : p.y;
    var shotD = Math.hypot(50 - ox, attackGoalY(p.side) - oy);
    if (shotD < V82.blockMinD) { return false; }
    if ((v82t.coolBlock[defSide] || 0) > simTime) { v82t.blockSkip += 1; return false; }
    if (v82t.block[defSide] >= V82.blockMax) { return false; }
    var def = v82BlockCandidate(p, s);
    if (!def) { return false; }
    v82t.blockCand += 1;
    var defK = 0.75 + (def.player.stats.def || 45) / 120;
    var pB = clamp(V82.blockK * defK * (1 - clamp(s.xg * 1.4, 0, 0.45)), 0.05, V82.blockCap);
    if (!chance(pB)) { return false; }
    var atkSide = p.side, dirA = goalDir(atkSide);
    v82t.block[defSide] += 1;
    v82t.blockShot += 1;
    if (def.rt) { def.rt.blk += 1; }
    v82t.coolBlock[defSide] = simTime + V82.blockCool;
    ball.carrier = null; ball.from = null; ball.receiver = null;
    ball.shot = null; ball.contest = null; ball.offside = null;
    ball.aim = null; ball.dur = 0; ball.flight = 0; ball.bounces = 0;
    ball.x = clamp(def.x - (50 - def.x) * 0.12, 8, 92);
    ball.y = clamp(def.y - dirA * range(1.5, 6.5), 5, WORLD_H - 5);
    v50ScriptedMove();
    ball.z = 0.5; ball.vz = 0; ball.gz = 0; ball.kind = 'idle'; ball.trail = [];
    ball.vx = (ball.x < 50 ? 1 : -1) * range(4, 11);
    ball.vy = -dirA * range(2, 8);
    play.looseT = 0.6;
    play.rebSurgeT = V82.surgeT;
    play.phase = 'play'; M.phase = 'play';
    setPose(def, 'tackle', 0.35);
    fxSparks(def.x, def.y, 8, '#bfe8ff', 8);
    fxRing(def, '#bfe8ff', 1.0);
    bubbleUnique(def, '🧱 슈팅 블록!', '#bfe8ff', 1.5);
    tacCall('🧱 블록!', '#bfe8ff');
    say('🧱 ' + U.josa(short(def.name), '이/가') + ' 몸으로 슛을 막아냅니다! 박스로 흐른 공 — 세컨드볼 싸움입니다!', 'tackle');
    kickCam(1.4, 0.18);
    crowdUp(0.24);
    if (!v49t.reb) {
      v49t.reb = { t: 1.4, atk: atkSide, gkSide: defSide, min: minute(), x: ball.x, y: ball.y, tag: 'block' };
    }
    v82t.rebScramble += 1;
    return true;
  }
  /* ── v82 ⑥ — 세트피스 대형 스냅: 킥 순간 박스 안 대형을 정확한 좌표로 앉힌다 ── */
  /* 박스 안처럼 좁은 곳에 19명이 서면 separate()(4패스 전개)가 선수를 수십 유닛 밖으로
     밀어낸다. 세트피스 대형은 슬롯 간격을 이미 설계해 두었으므로, 가벼운 누지만 건다. */
  function v82NudgeBox(list) {
    var i, j, a, b, dx, dy, px, need, ux, uy, pass;
    for (pass = 0; pass < 3; pass++) {
      for (i = 0; i < list.length; i++) {
        a = list[i];
        for (j = i + 1; j < list.length; j++) {
          b = list[j];
          dx = b.x - a.x; dy = b.y - a.y;
          px = Math.hypot(dx, dy * 2.6);
          if (px >= 4.6 || px < 0.0001) { continue; }
          need = (4.6 - px) * 0.5;
          ux = dx / px; uy = (dy * 2.6) / px;
          a.x -= ux * need; a.y -= uy * need / 2.6;
          b.x += ux * need; b.y += uy * need / 2.6;
        }
      }
    }
  }
  function v82SnapSetpiece(type) {
    var dbgSlot = [];
    if (!V82.on || !V82.spSnap || !spLayout || !spLayout.slots) {
      if (type === 'corner') { v49SnapCornerBox(); }
      return;
    }
    var i, j, s2, p, list = [];
    for (i = 0; i < spLayout.slots.length; i++) {
      s2 = spLayout.slots[i];
      p = null;
      for (j = 0; j < players.length; j++) {
        if (players[j].player && players[j].player.id === s2.id) { p = players[j]; break; }
      }
      if (!p || p.off) { continue; }
      p.x = s2.x; p.y = s2.y; p.tx = s2.x; p.ty = s2.y;
      list.push(p);
      dbgSlot.push(s2.role + ':' + Math.round(s2.x) + ',' + Math.round(s2.y));
    }
    /* 슬롯 좌표로 앉힌 뒤 가벼운 누지만 — separate() 는 좁은 박스에서 선수를 수십 유닛 밀어낸다 */
    v82NudgeBox(list);
    var atkSide = spLayout.side, gy = attackGoalY(atkSide), dA = goalDir(atkSide);
    if (type === 'corner') {
      var ylo = Math.min(gy - dA * 6.0, gy - dA * 15.8), yhi = Math.max(gy - dA * 6.0, gy - dA * 15.8);
      for (i = 0; i < list.length; i++) {
        if (Math.abs(list[i].y - gy) > 15.5) { continue; }
        list[i].x = clamp(list[i].x, 31, 69);
        list[i].y = clamp(list[i].y, ylo, yhi);
      }
    } else {
      /* 프리킥: 박스 안 슬롯(니어·파·스팟·6야드)만 박스 안으로 유지 — 골문에서 4~15유닛 */
      for (i = 0; i < list.length; i++) {
        var distA = -(list[i].y - gy) * dA;
        if (distA < 0 || distA > 19) { continue; }
        list[i].x = clamp(list[i].x, 30, WORLD_W - 30);
        list[i].y = gy - dA * clamp(distA, 4.0, 15.0);
      }
    }
    /* 계측 — 킥 순간 박스 안 공격/수비 인원과 벽 인원 */
    var cAtk = 0, cDef = 0, i2, q2, gy2 = attackGoalY(atkSide);
    var dbgPos = [];
    for (i2 = 0; i2 < list.length; i2++) {
      dbgPos.push(Math.round(list[i2].x) + ',' + Math.round(list[i2].y));
    }
    for (i2 = 0; i2 < players.length; i2++) {
      q2 = players[i2];
      if (q2.off || isGK(q2)) { continue; }
      if (Math.abs(q2.y - gy2) > 19.8 || q2.x < 21.5 || q2.x > 78.5) { continue; }
      if (q2.side === atkSide) { cAtk += 1; } else { cDef += 1; }
    }
    v82t.sp.spN += 1;
    v82t.sp.atkInBox += cAtk;
    v82t.sp.defInBox += cDef;
    v82t.sp.wall += (spLayout.wall || 0);
    v82t.sp.gkOn += 1;
    if (type === 'corner') { v82t.sp.corner += 1; } else { v82t.sp.fk += 1; }
    v82t.sp.last = { type: type, atk: cAtk, def: cDef, wall: spLayout.wall || 0, min: minute(), dbg: dbgPos, slots: dbgSlot };
    return true;
  }

  function v82Collect() {
    if (!v82t.on) { return; }
    if (play.phase !== 'play' && play.phase !== 'setpiece') { return; }
    v82t.frames += 1;
    var side = play.atkSide || (ball.carrier ? ball.carrier.side : 'home');
    var z = v82ZoneOf(side);
    v82t.zone[z] += 1;
    v82t.tempoSum[z] += v82TempoOf(side);
    var i, p, sp = 0, n = 0, an, d;
    for (i = 0; i < players.length; i++) {
      p = players[i];
      if (p.off || isGK(p)) { continue; }
      if (p.side === side) { sp += (p.speed || 0); n += 1; if (p.sprint) { v82t.sprintN[z] += 1; } }
      an = anchorOf(p);
      d = Math.hypot(p.x - an.x, p.y - an.y);
      v82t.anchorN += 1; v82t.anchorSum += d;
      if (d > v82t.anchorMax) { v82t.anchorMax = d; }
      if (d > v82AnchorR(p, !!p.pressNow || p.kind === 'chase')) { v82t.anchorOver += 1; v82t.springOverSum += d - v82AnchorR(p, !!p.pressNow || p.kind === 'chase'); }
      /* v82 ② 계측 — 공을 쫓는(압박·체이스) 선수가 앵커에서 얼마나 떨어져 있는가 */
      if (!(ball.carrier === p) && (p.pressNow || p.kind === 'chase')) {
        v82t.chaseN += 1;
        if (d > v82AnchorR(p, true)) { v82t.chaseOver += 1; v82t.chaseOverSum += d - v82AnchorR(p, true); }
        if (d > v82t.chaseMax) { v82t.chaseMax = d; }
        /* 목표 좌표가 앵커 반경 밖인가 — 테더가 실제로 목표를 당겼는지 보는 지표 */
        var dT82 = Math.hypot(p.tx - an.x, p.ty - an.y);
        if (dT82 > v82AnchorR(p, true) + 0.5) { v82t.chaseTgtOver += 1; }
      }
    }
    if (n) { v82t.spdSum[z] += sp / n; v82t.spdN[z] += 1; v82t.plyN[z] += n; }
  }
  /* ═════════ v73 — 톡-롤-따라잡기 드리블 물리 ═════════
     v72는 공을 발 앞 고정 좌표에 스프링(exD*6.4)으로 매달아 끌고 갔다 → 투명 막대기에
     매달린 공. v73은 자석을 끊고 이산적 터치(톡) + 자유 굴림(잔디 마찰) + 중력 바운스로
     '차고 → 굴러가고 → 따라가서 다시 차는' 포켓리그식 리듬을 만든다. */
  var V73 = {
    tapLead: 1.45, tapAdd: 4.2,          /* 톡 속도 = 선수 속도 × 1.45 + 4.2 */
    tapCoolMin: 0.28, tapCoolMax: 0.36,  /* 다음 터치까지 쿨다운 */
    tapLoftMin: 2.6, tapLoftMax: 3.4,    /* 톡의 미세 수직 바운스 */
    tapReach: 1.55,                      /* 이 거리 안에 공이 들어와야 발이 닿는다 */
    tapReachSide: 2.5,                   /* 옆·뒤로 흐른 공은 발을 뻗어 걷어찬다(사이드 터치) */
    tapCloseDot: 1.15,                   /* 발 앞 1.15 아래로 붙으면 쿨다운 무관하게 톡 */
    tapLooseDot: 0.35,                   /* 진행 방향에서 옆·뒤로 흘렀을 때 회수 터치 */
    grassK: 3.6,                         /* 잔디 마찰 exp(-3.6 dt) */
    passG: 62,                           /* v73 — 로프트 패스 전용 중력(포물선을 화면에 읽히는 높이로) */
    airK: 2.0,                           /* 공중 저항(지면 마찰보다 훨씬 약하다) */
    grav: 26, bounce: 0.32,              /* 중력·지면 반발 */
    idleAhead: 1.6, idleSide: 0.85,      /* 정지 시 발 앞·옆 */
    leash: 3.8                           /* 이보다 벌어지면 발 방향 속도를 보태 회수 */
  };
  var v73t = { taps: 0, minD: 99, maxD: 0, d: 0, tapT: 0, z: 0, trace: [], cap: 3000, ev: [] };
  function blankV73() { return { taps: 0, minD: 99, maxD: 0, d: 0, tapT: 0, z: 0, trace: [], cap: 3000, ev: [] }; }

  /* ═════════ v74 — 포메이션 상성 & 전술 궁합 (js/data.js DS.matchupOf / DS.tacticFit)
     상성 점수(-2~+2)를 '가상 OVR'로 바꿔 powerGap 에 더한다. 그러면 v39부터 튜닝된
     패스 오차·태클·슈팅 빈도·xG 곡선이 그대로 상성 효과를 나눠 받는다(별도 밸런스 불필요).
       edge = score × 3.0 × (0.30 + 0.70×fit)   → score 1 = OVR 3점, score 2 = OVR 6점
     fit 은 사용자의 터치라인 지시 4축(성향·라인·압박·루트)이 그 포메이션 문법에 맞는 비율. */
  var V74 = { on: 1, K: 5.4, fitFloor: 0.25, bonus: 0.5, aiK: 0.45, aiAxis: 0.55, cap: 13, capDown: 7,
    wingCross: 0.30, wingErr: 0.14, throughErr: 0.12, counterXg: 0.95, counterWin: 3.6,
    blockErr: 0.10, blockPress: 5, centerXg: 0.08 };
  var muT = { ready: false, home: null, away: null, hitAt: {} };
  var v74t = { wingCross: { home: 0, away: 0 }, notes: 0 };
  function blankV74() { return { wingCross: { home: 0, away: 0 }, notes: 0 }; }
  /* v73 — 한 번의 톡: 선수 진행 방향으로 선수보다 빠르게 찬다(좌우 발 교대 미세 흔들림). */
  function v73Tap(dirX, dirY, pspeed) {
    var side = (ball.tapSide === 1) ? -1 : 1;          /* 왼발↔오른발 교대 */
    ball.tapSide = side;
    var sp = pspeed * V73.tapLead + V73.tapAdd;
    var perpX = -dirY, perpY = dirX;
    var lat = side * 0.35 * 2.6;                        /* 좌우 ±0.35 목표의 속도 환산 */
    ball.vx = dirX * sp + perpX * lat;
    ball.vy = dirY * sp + perpY * lat;
    ball.vz = V73.tapLoftMin + Math.random() * (V73.tapLoftMax - V73.tapLoftMin);
    if (ball.z < 0.02) { ball.z = 0.02; }
    ball.bounces = 0;
    ball.tapT = V73.tapCoolMin + Math.random() * (V73.tapCoolMax - V73.tapCoolMin);
    v73t.taps += 1;
    /* v95 — 드리블 풋터치 리듬: 발끝에서 잔디 먼지가 톡 튀고, 공이 발에 붙는 느낌 */
    if (V95 && V95.on && ball.carrier) {
      var dvi;
      for (dvi = 0; dvi < 2; dvi++) {
        spawnPart({
          kind: 'dust', x: ball.x + range(-0.35, 0.35), y: ball.y + range(-0.35, 0.35), z: 0.05,
          vx: -(dirX || 0) * range(0.8, 2.4) + range(-0.9, 0.9), vy: -(dirY || 0) * range(0.8, 2.4) + range(-0.9, 0.9),
          vz: range(0.3, 1.2), g: 9, drag: 3.0, t0: 0.24 + Math.random() * 0.18,
          size: 0.8 + Math.random() * 0.7, color: 'rgba(212,228,190,0.9)', a0: 0.48
        });
      }
      v95t.tap += 1;
    }
    if (v73t.ev.length < 400 && ball.carrier) {
      v73t.ev.push({ t: Math.round(simTime * 1000) / 1000, d: Math.round(Math.hypot(ball.x - ball.carrier.x, ball.y - ball.carrier.y) * 100) / 100,
        pv: Math.round(pspeed * 10) / 10, v: Math.round(Math.hypot(ball.vx, ball.vy) * 10) / 10, side: side });
    }
  }
  var v69t = blankV69();
  var v69Count = { frame: -1, home: 0, away: 0 };
  /* v69 ④ — 선수비 후역습 팀의 탈취 직후 전방 스프린트 창 */
  var v69Counter = { t: 0, t0: 1, side: null };
  /* 지금 피치에 서 있는 인원(퇴장 제외). 같은 프레임 안에서는 한 번만 센다. */
  function activeCount(side) {
    if (v69Count.frame !== simFrame) {
      var h = 0, a = 0, i, p;
      for (i = 0; i < players.length; i++) {
        p = players[i];
        if (p.off) { continue; }
        if (p.side === 'home') { h += 1; } else { a += 1; }
      }
      v69Count.frame = simFrame; v69Count.home = h; v69Count.away = a;
    }
    return side === 'home' ? v69Count.home : v69Count.away;
  }
  function numAdvOf(side) { return activeCount(side) - activeCount(side === 'home' ? 'away' : 'home'); }
  /* 인원수 계측 — 퇴장이 생긴 뒤 그 팀이 공을 잡고 있던 시간(점유) */
  function v69NumTick(dt) {
    if (!V69.on) { return; }
    var adv = numAdvOf('home');
    if (adv === 0) { return; }
    var down = adv > 0 ? 'away' : 'home';
    v69t.short[down].secs += dt;
    v69t.num.home.frames += 1;
    if (adv > 0) { v69t.num.home.sum += adv; } else { v69t.num.away.sum += -adv; }
    if (ball.carrier) { v69t.short[ball.carrier.side].poss += dt; }
  }
  /* 표본 계측 — 평균 좌표(폭·높이) · 삼각 지원이 실제로 서 있는 비율 */
  function v69Watch() {
    if (!V69.on) { return; }
    v69t.frames += 1;
    if (v69t.frames % V69.sampleEvery !== 0) { return; }
    if (play.phase !== 'play' || !players.length) { return; }
    v69t.samples += 1;
    var i, p, rec, gr, g, d, near;
    for (i = 0; i < players.length; i++) {
      p = players[i];
      if (p.off) { continue; }
      rec = v69t.pos[p.side][p.name];
      if (!rec) { rec = v69t.pos[p.side][p.name] = { n: 0, x: 0, y: 0, x2: 0, y2: 0, pos: p.pos, base: p.baseX }; }
      rec.n += 1; rec.x += p.x; rec.y += p.y; rec.x2 += p.x * p.x; rec.y2 += p.y * p.y;
      var pb2 = (play.atkSide === p.side) ? v69t.posIn : v69t.posDef;
      var pr2 = pb2[p.side][p.name];
      if (!pr2) { pr2 = pb2[p.side][p.name] = { n: 0, x: 0, y: 0, pos: p.pos, base: p.baseX }; }
      pr2.n += 1; pr2.x += p.x; pr2.y += p.y;
      g = groupOf(p);
      var bucket = (play.atkSide === p.side) ? v69t.grp : v69t.grpDef;
      gr = bucket[p.side][g];
      if (!gr) { gr = bucket[p.side][g] = { n: 0, x: 0, y: 0, x2: 0 }; }
      gr.n += 1; gr.x += p.x; gr.y += p.y; gr.x2 += p.x * p.x;
    }
    var c = ball.carrier;
    if (c) {
      var tr = v69t.tri[c.side];
      tr.n += 1;
      near = [];
      for (i = 0; i < players.length; i++) {
        p = players[i];
        if (p === c || p.off || p.side !== c.side || isGK(p)) { continue; }
        d = Math.hypot(p.x - c.x, p.y - c.y);
        if (d < 32) { near.push({ p: p, d: d }); }
      }
      near.sort(function (x, y) { return x.d - y.d; });
      if (near.length >= 2) {
        tr.two += 1;
        var a1 = Math.atan2(near[0].p.y - c.y, near[0].p.x - c.x);
        var a2 = Math.atan2(near[1].p.y - c.y, near[1].p.x - c.x);
        var da = Math.abs(a1 - a2);
        if (da > Math.PI) { da = 2 * Math.PI - da; }
        if (da * 180 / Math.PI >= 25 && da * 180 / Math.PI <= 155) { tr.ok += 1; }
      }
    }
  }

  var M = {
    running: false,
    paused: false,
    speed: 1,
    phase: 'idle',
    clock: 0,
    homeScore: 0,
    awayScore: 0,
    subsLeft: MAX_SUBS
  };

  var canvas = null;
  var ctx = null;
  var W = 390, H = 430, dpr = 1;
  var field = { x: 6, y: 6, w: 378, h: 418 };
  var SPR_H = 28;            /* 피치 선수 스프라이트 높이(px) — v8: v7의 절반 */
  var BALL_G = 150;          /* 공 중력(월드 단위/s^2) */
  var pitchLayer = null;

  /* ═════════ v17 — TV 생중계 연출 상태 ═════════
     v30 — 기본 프레임을 1.035 → 1.15로 당기고(중계뷰), 선수 원은 13% 축소해
     화면상 얼굴 크기는 v29와 같게 두면서 선수 간 간격·피치 공간감을 넓혔다.
     전체뷰(토글)는 줌 1.0으로 전술 전체 배치를 한눈에 본다.
     v52 — 중계뷰를 1.42배로 더 당겨 '진짜 중계 카메라'처럼 경기장을 크게 보여 주고,
     선수 원은 0.62로 줄여(축소된 만큼 잔디가 넓어 보인다) 아기자기한 원경 중계 느낌을 낸다. */
  /* v70 — 초대형 피치 중계뷰: 화면이 경기장 전체가 아니라 '공 주변 3분의 1~2분의 1'만
     크게 담는다(카이로소프트 《포켓 리그 스토리》식 클로즈업 중계). v69의 1.42배는 피치
     전체가 한 화면에 들어와 선수·라인이 조막만했는데, 2.6배로 당기면 페널티박스·센터서클·
     터치라인이 화면을 꽉 채우고 선수 사이가 화면상 1.8배로 벌어진다.
     전체뷰(토글)는 그대로 1.0배 — 22명 포메이션을 한눈에 본다. */
  /* v96 — 중계 카메라를 11.5% 넓혔다(2.60 → 2.30). 호진님: "포백/미드필더 라인의 대형 이동이
     화면 밖으로 잘린다" — 공 주변만 타이트하게 잡던 프레임을, 수비·중원·공격 3줄 대형과
     역습 뒷공간이 한눈에 들어오는 TV 중계 와이드 프레임으로. 토큰 배율도 같은 비율로 조금
     키워(0.30 → 0.315) 화면상 얼굴 크기는 v95b의 93% 수준으로만 줄인다. */
  /* v97 — 구장이 실제 비율(1.54)로 길어져, 같은 줌이면 화면에 담기는 피치가 v96보다 좁아 보인다.
     중계 프레임을 10% 더 넓혀(2.30 → 2.07) 긴 구장의 종횡비와 중원 간격이 화면에서도 읽히게 한다. */
  var V96_CAM_K = 0.885 * 0.90;
  var CAM_Z0 = 2.60 * V96_CAM_K;                            /* 중계뷰 기본 프레임 (v69 1.42 → v96 2.30) */
  var CAM_Z_FULL = 1.0;                                     /* 전체뷰 — 피치 전체 */
  var CAM_Z_CHANCE = 2.80 * V96_CAM_K;                      /* 페널티 박스 25m 이내·슈팅 찬스 */
  /* 상황별 줌도 기본 프레임과 같은 계수로 함께 넓힌다(v96: 2.70~2.90 → 2.39~2.57) */
  var CAM_Z_GOAL = 2.90 * V96_CAM_K;                        /* 골 세리머니 */
  var CAM_Z_PK = 2.86 * V96_CAM_K;                          /* PK · 코너킥 */
  var CAM_Z_SHOT = 2.82 * V96_CAM_K;                        /* 슛 궤적 추적 */
  var CAM_Z_FINAL = 2.78 * V96_CAM_K;                       /* 공격 3분의 1 마무리 */
  var CAM_Z_FK = 2.74 * V96_CAM_K;                          /* 프리킥 */
  var CAM_Z_SET = 2.70 * V96_CAM_K;                         /* 그 밖의 세트피스 */
  /* v70 — 카메라가 피치 다이아몬드 안에서 움직일 수 있는 여유(1.0 = 화면 창이 정확히 피치 안).
     1.12면 화면 네 귀퉁이가 잔디 밖으로 12%만큼만 나가고, 공을 코너까지 따라가도 관중석이
     화면 절반을 덮지 않는다. */
  var CAM_PAN = 1.12;                                       /* v70 — 2축 트래킹 클램프(마름모) */
  var cam = { x: W / 2, y: H / 2, z: CAM_Z0 };              /* 방송 카메라 (줌·패닝) */
  var camLead = { x: 0, y: 0 };                             /* v52 — 공 진행 방향 리드(부드럽게 따라온다) */
  var camMode = 'broadcast';                                /* v30 — 'broadcast' | 'full' */
  var slowmo = { t: 0, t0: 0, k: 1 };                       /* v30 — 골 순간 짧은 슬로우 모션 */
  var goalCutinPend = 0, goalCutinWho = null;               /* v30 — 골 임팩트 뒤 GOAL 컷인 지연 */
  var fadeFx = { t: 0, t0: 0.5 };                           /* v30 — 세리머니 → 킥오프 암전 전환 */
  var goalStage = null, goalT = 0;                          /* 'celebrate' 세리머니 동안만 사용 */
  /* ── v91 — 골 도파민 연출 상태(모두 실제 시간 realDt 로 흐른다) ──
     goalPop  : 화면 중앙 GOAL!! 아케이드 팝업 {t, t0, ours, word, score, name}
     goalVig  : 임팩트 암전 → 팀 컬러 비네트 플래시
     goalFreeze: 0.05~0.075초 시뮬 정지(타격감)
     goalShakeQ: 2단 쉐이크 예약 [{t, mag, dur}] — 강한 첫 타격 뒤 잔진동
     goalFire : 화면 고정 폭죽 파티클(월드 좌표가 아닌 스크린 px) */
  var goalPop = { t: 0, t0: 0, ours: true, word: '', score: '', name: '', kind: 'normal' };
  var goalVig = { t: 0, t0: 0, ours: true, kind: 'normal' };
  /* v105 — 배속 미니 초상화 컷인 배너(화면 오른쪽에서 미끄러져 나왔다 사라진다) */
  var goalMini = { t: 0, t0: 0, who: null, word: '', kind: 'normal', ours: true };
  var goalFreeze = 0;
  var goalShakeQ = [];
  var goalFire = [];
  var goalFxN = { ours: 0, theirs: 0 };
  var goalCallN = 0, goalSetSim = -1;   /* v91 QA — goal() 호출 추적 */
  /* v105 QA — 특화 골·진동·스킨 계측 */
  var v105t = { impact: 0, vib: 0, special: {}, mini: 0, skin: 'gold', goalEx: 0 };
  var goalCardPend = 0, goalCardArgs = null;   /* v91 — 팝업을 먼저 보여 주고 0.62초 뒤 웹툰 카드 */
  var V91 = { cardDelay: 0.88 };
  var cel = null;                                           /* 세레모니 (득점자·코너·동료) */
  /* v84 — 골망 출렁임 상태. imp = 공이 그물을 때린 월드 좌표(좌/중/우 · 상/하가 여기서 나온다),
     amp = 타격 세기. drawGoalNets 가 이 값으로 그물 메쉬를 매 프레임 변형해 그린다. */
  var netFx = { t: 0, t0: 1.75, side: 'home', amp: 0, imp: { x: 50, y: 0, z: 1.2 }, hitN: 0 };
  var crowd = { energy: 0, acc: 0, flashes: [], wave: 0 };   /* 관중석 반짝임·깃발·파도 */
  var lastGoalXg = 0, lastGoalAssist = '';
  var cmtQ = [], cmtT = 0;                                  /* 해설 대기열 */

  var players = [];
  var cfg = null;
  var ratings = [];
  var benchState = [];
  var lastT = 0;
  var rafId = 0;
  var acc = 0;
  var simTime = 0;
  var actionTimer = 0;
  var fillerTimer = 0;
  var halftimeDone = false;
  var tactic = 'balanced';

  /* ═════════ v20 ① — 라이브 터치라인 지시 ═════════
     경기 중 감독(사용자)이 터치라인에서 네 가지 지시를 내리고, 그 값이 매 프레임
     teamShape(shapeOf) · 압박 상한/트리거 거리(pressConfig) · 수비 블록 높이(blockOf→lineYOf)
     · 공격 루트(attackTarget/passBall/assignRuns)에 바로 반영된다. */
  var TOUCH_DEF = {
    mentality: {
      key: 'mentality', label: '공격 성향', short: '성향',
      opts: [
        { v: 'defensive', label: '수비적', short: '수비' },
        { v: 'balanced', label: '균형', short: '균형' },
        { v: 'attacking', label: '공격적', short: '공격' },
        { v: 'allout', label: '총공세', short: '총공세' }
      ]
    },
    pressing: {
      key: 'pressing', label: '압박 강도', short: '압박',
      opts: [
        { v: 'low', label: '낮게', short: '낮게' },
        { v: 'normal', label: '보통', short: '보통' },
        { v: 'high', label: '전방 압박', short: '전방' }
      ]
    },
    line: {
      key: 'line', label: '수비 라인', short: '라인',
      opts: [
        { v: 'deep', label: '라인 내리기', short: '내리기' },
        { v: 'standard', label: '라인 유지', short: '유지' },
        { v: 'high', label: '라인 올리기', short: '올리기' }
      ]
    },
    focus: {
      key: 'focus', label: '공격 루트', short: '루트',
      opts: [
        { v: 'balance', label: '양쪽 루트', short: '양쪽' },
        { v: 'left', label: '좌측', short: '좌측' },
        { v: 'center', label: '중앙', short: '중앙' },
        { v: 'right', label: '우측', short: '우측' }
      ]
    }
  };
  /* 성향 → 기존 전술 형태(shape) 토큰. AI 감독 포스처와 같은 어휘를 쓴다. */
  var TOUCH_SHAPE = { defensive: 'defense', balanced: 'balanced', attacking: 'attack', allout: 'allout' };
  var TOUCH_PRESSURE = { low: -22, normal: 0, high: 24 };
  var TOUCH_LINE = { deep: -12, standard: 0, high: 12 };
  /* v45 — 터치라인 성향이 '슈팅 시도 · 걷어내기 성향 · 압박 접근 속도'에도 직접 걸린다.
     v44까지는 라인 높이·침투 인원·폭만 바뀌어, 지시를 바꿔도 슈팅 수·박스 장면이 그대로였다. */
  var TOUCH_SHOT = { defensive: 0.84, balanced: 1, attacking: 1.15, allout: 1.30 };
  var TOUCH_CLEAR = { defensive: 0.075, balanced: 0.022, attacking: 0.008, allout: 0.004 };
  var TOUCH_CHASE = { low: -8, normal: 0, high: 9 };      /* 공을 쫓는 수비의 접근 속도(%) */
  var TOUCH_FOCUS_X = { left: 24, center: 50, right: 76 };
  var touch = { mentality: 'balanced', pressing: 'normal', line: 'standard', focus: 'balance' };

  /* ═════════ v38 — 커스텀 전술 지시(라인 높이·압박 강도·측면 비중) + 라커룸 성향 ═════════
     유저가 마이팀에서 고른 0~100 값을 세이브에 두고, 경기 엔진이 계수로만 받아 쓴다.
     50 = 표준. v35 양 사이드 AI의 기본 흐름은 그대로 두고 가산 계수만 준다. */
  var ctac = { line: 50, press: 50, wide: 50 };
  var lockCount = { home: blankLockCount(), away: blankLockCount() };
  /* v107 — 성향 7종(기존 4 + 테크니션·조율자·저돌적)을 세도록 DS.LOCKER 에서 키를 만든다. */
  function blankLockCount() {
    var out = {}, i, list = DS.LOCKER || [{ key: 'fight' }, { key: 'crea' }, { key: 'dev' }, { key: 'calm' }];
    for (i = 0; i < list.length; i++) { out[list[i].key] = 0; }
    return out;
  }
  function ctacN(k) { var v = ctac ? ctac[k] : 50; return typeof v === 'number' ? clamp(v, 0, 100) : 50; }
  /* 수비 라인: ±7 (월드 y 단위) · 압박: ±9 (press 지표) · 측면: -1 ~ +1 (가중치) */
  function ctacLine() { return (ctacN('line') - 50) / 50 * 10; }
  function ctacPress() { return (ctacN('press') - 50) / 50 * 15; }
  function ctacWing() { return (ctacN('wide') - 50) / 50 * 1.15; }
  function lockKeyOf(p) { return (p && p.player && p.player.lock) || ''; }
  function lockVal(p, k) { var f = DS.LOCK_FX && DS.LOCK_FX[lockKeyOf(p)]; return f && typeof f[k] === 'number' ? f[k] : 0; }
  /* 같은 성향 3명↑ 3%, 5명↑ 6% — 가산 확률 */
  function synOf(side, key) {
    var c = (lockCount[side] || {})[key] || 0;
    return c >= 5 ? 0.06 : (c >= 3 ? 0.03 : 0);
  }
  function recountLocks() {
    var i, q, k;
    lockCount = { home: blankLockCount(), away: blankLockCount() };
    for (i = 0; i < players.length; i++) {
      q = players[i];
      k = lockKeyOf(q);
      if (k && lockCount[q.side] && typeof lockCount[q.side][k] === 'number') { lockCount[q.side][k] += 1; }
    }
    recountN++;
  }
  var recountN = 0;
  var faceDupes = 0;      /* v38 — 경기 시작 시 원정 얼굴 중복을 몇 명 바꿨는지 */
  var touchFx = { t: 0, t0: 2.6, label: '', tone: '' };   /* 피치 위 터치라인 콜아웃 */
  var touchCount = 0;
  /* v29 — 전술 상성 피드백 · 세트피스 전용 대형 상태 */
  var matchupEvalT = 0;                                       /* 상성 재판단 타이머(시뮬 초) */
  var matchupFx = { t: 0, t0: 4.4, tag: '', text: '', tone: '', key: '' };
  var spLayout = null;                                        /* 진행 중인 세트피스 대형 */
  var lastSpPass = null;                                      /* 방금 올린 크로스(낙하 지점·타깃) */
  var goalStats = { homeShots: 0, awayShots: 0 };
  var stats = { passes: 0, tackles: 0, saves: 0, interceptions: 0 };
  var spriteCache = {};
  var lastScorerSide = 'home';
  var goals = [];
  var cautions = [];
  var possession = { home: 0.001, away: 0.001 };
  var halfScore = [[0, 0], [0, 0]];
  var formFactor = 1;            /* v38b — 홈(우리 팀) 폼 계수 */
  var formFactorAway = 1;        /* v38b — 원정(AI) 폼 계수 · 같은 곡선을 대칭으로 쓴다 */

  /* ── v42 — 한계 돌파(각성)·전용 패시브 · 감독 스킬 · 포메이션 숙련도 · 타워 룰 ──
     선수별 패시브는 cfg.lineup 안의 player.pass([{k,lv},…] 최대 2칸)를 그대로 읽는다.
     계산은 M.start 에서 한 번만 하고(변경 시 재계산), 판정 지점에서는 숫자만 더한다. */
  var v42cfg = {};
  /* ═════════ v107 — 감독 트리·비서 메인 버프·폭죽 스킨 페이로드 ═════════
     cfg.v107 = { fireSkin, secMain:{form,pos[],stat,lvl}, syn:[{k,name}], aiBonus }
     · fireSkin : 이번 경기의 골 폭죽 스킨 키(V105.skin 을 덮어쓴다)
     · secMain  : 스페셜 비서의 메인 버프 — 지정 포지션 선수만 받는다(슈팅·수비·패스·압박)
     · syn      : 발동한 감독×전술×성향 시너지(결과서 표시용) — 계수는 v42cfg 에 이미 합산되어 온다 */
  var v107cfg = {};
  /* v109 — 팀컬러·7각 상성 페이로드 { home:{key,value,count}, away:{...}, edge, edgeSide, edgeOvr } */
  var v109cfg = {};
  function secMainOf(p) {
    var m = v107cfg.secMain;
    if (!m || !m.pos || !p || p.side !== 'home') { return null; }
    return m.pos.indexOf(p.pos) >= 0 ? m : null;
  }
  function secLv(p, stat) {
    var m = secMainOf(p);
    return (m && m.stat === stat) ? (m.lvl || 0) : 0;
  }
  var v42t = { captainPress: 0, captainErr: 0 };
  /* ── v61 — 패시브 24종 확장 계측 (QA/검증용). 모든 값은 0에서 시작한다. ── */
  function blankV61() {
    return {
      pkCut: { home: 0, away: 0 },       /* PK 수호신이 읽은 PK 수 */
      cmdTackle: 0,                       /* 최후방 조율로 수비진 태클 보정이 들어간 횟수 */
      counterStart: { home: 0, away: 0 }, /* 역습 시발점 선방 */
      spillCut: { home: 0, away: 0 },     /* 거미손 펀칭 감소 */
      claim: { home: 0, away: 0 },        /* 공중 장악 캐칭 */
      airWin: { home: 0, away: 0 },       /* 공중전 지배자 경합 승리 */
      pressWin: 0, intcBoost: 0, foulDraw: 0,
      markWin: 0, transPass: 0, subSup: 0, versed: 0,
      throughTry: 0, counterPass: 0,     /* v61 — 스루패스 시도 · 역습 창 패스 시도 */
      aerSit: { home: 0, away: 0 },      /* v61 — 키퍼 공중볼 캐칭 판정 상황 수 */
      /* v61 — GK 패시브가 실제로 슛 xG에 적용된 횟수·합계(검증용) */
      gkCutN: 0, gkCutSum: 0, gkHeadN: 0, gkHeadSum: 0, gkCmdN: 0, gkCmdSum: 0
    };
  }
  var v61t = blankV61();
  /* ═════════════ v62 — 결정적 순간 완급 조절 · 헤더 경합 타격감 · 스포츠 웹툰 컷인 ═════════════
     ① 완급: 박스 안 결정적 슛·1:1 칩·PK에서 0.45~0.55초 슬로우. ×2/×3 배속에서도 배속 영향을
        6분의 1로 눌러(v62EffK) '멈칫'이 실제로 느껴진다. 쿨다운 6초로 남발하지 않는다.
     ② 헤더 경합: 두 도트가 솟구치고(그림자는 잔디에 남는다) 머리 지점에 임팩트 링·스파크·미세 셰이크.
     ③ 웹툰 컷인: 골·슈퍼세이브/PK 선방·헤더/극장 슛 순간에 1.0초 와이드 카드(터치 스킵·ON/OFF).
     모든 계측은 0에서 시작하며 M.v62() 로 읽는다(하네스 전용). */
  function wcutPref() {
    try {
      var v = global.localStorage ? global.localStorage.getItem('ds62.cutin') : null;
      return (v === null || v === undefined) ? true : v === '1';
    } catch (e) { return true; }
  }
  var WCUT = {
    goal: { img: 'assets/cutin/cutin-goal-shot.webp', word: '🔥 GOAL!', tag: '결정적 한 방', color: '#ffd166' },
    /* v97c — 85분 이후 '슛이 떴다'만으로 GOAL! 카드를 깔면, 그 슛이 선방·골대 밖으로 끝났을 때
       골이 들어가지 않았는데 GOAL 표시가 뜬다. 발사 순간 카드는 '극장 슛!'으로 바꾸고,
       실제 골은 goal() 이 띄우는 cele/goal 카드로만 알린다。 */
    late: { img: 'assets/cutin/cutin-goal-shot.webp', word: '⏱ 극장 슛!', tag: '경기 끝자락', color: '#ffd166' },
    save: { img: 'assets/cutin/cutin-gk-save.webp', word: '⚡ SUPER SAVE!', tag: '골문을 닫았다', color: '#7ee0ff' },
    header: { img: 'assets/cutin/cutin-header.webp', word: '🦅 HEADER!', tag: '공중제압', color: '#ffe28a' },
    cele: { img: 'assets/cutin/cutin-celebration.webp', word: '🏆 CELEBRATION!', tag: '극장골', color: '#ffb066' }
  };
  function blankV62() {
    return {
      slow: 0, slowTag: {}, slowLast: null, slowCool: 0,      /* ① 완급 조절 */
      head: 0, lift: 0,                                       /* ② 헤더 경합 */
      wcut: 0, wcutTag: {}, wcutLast: null, wcutCool: 0, skip: 0,   /* ③ 웹툰 컷인 */
      suppress: 0, shot: null, on: wcutPref()
    };
  }
  var v62t = blankV62();
  /* ── v44 — 경기 중 미션 카드(모멘텀 챌린지) · 숙적전 ──
     기존 계측기(코너·유효슈팅·사이드 전환·실점 시각)를 그대로 재사용한다.
     미션은 킥오프에 1개 정해지고, 달성하면 즉시 모멘텀 +25 와 재료 1개를 준다. */
  var v44cfg = {};
  var mission = null;            /* {key,label,hint,target,done,doneMin,reward} */
  var missionT = { cornerFirst: 0, switch: 0 };
  var MISSION_POOL = [
    { key: 'corner3', label: '전반 코너 3개', hint: '전반 안에 코너킥 3개를 얻으세요', target: 3, reward: { book: 1 } },
    { key: 'clean60', label: '60분까지 무실점', hint: '60분까지 상대 득점을 막으세요', target: 1, reward: { book: 1 } },
    { key: 'switch6', label: '사이드 전환 6회', hint: '반대편 폭으로 전환 패스를 6번 성공하세요', target: 6, reward: { shard: 1 } },
    { key: 'sot4', label: '유효슈팅 4회', hint: '골문으로 향하는 슈팅 4개를 만드세요', target: 4, reward: { shard: 1 } }
  ];
  /* ── v47 — 초보 감독 승부처 전술 팁 ──
     초보가 '언제 전술을 건드려야 하는지'를 경기 안에서 배우게 하려고
     하프타임 1회 + 후반 68분 1회, 짧은 1줄 힌트를 띄운다(경기당 최대 2회).
     cfg.tips === false(도감에서 끔)면 아예 만들지 않는디. */
  var v47 = { half: null, late: null, panel: false, count: 0 };
  var tipTimer = 0;
  function v47Reset() { v47 = { half: null, late: null, panel: false, count: 0 }; tipTimer = 0; }
  var PB_ZERO = {    lateAcc: 0, lateXg: 0, longProb: 0, longAcc: 0, longXg: 0, def: 0, dribStop: 0,
    stam: 0, fk: 0, ck: 0, err: 0, through: 0, boxAcc: 0, boxXg: 0, teamPress: 0, teamErr: 0,
    /* v61 — 패시브 24종 확장: 필드 신규 10종 */
    wing: 0, crossK: 0, airWin: 0, headAcc: 0, headXg: 0, pressWin: 0, pressInt: 0, killPass: 0,
    intc: 0, phantom: 0, foulDraw: 0, markDef: 0, markStop: 0, transPass: 0, transXg: 0,
    vers: 0, subSpd: 0, subFin: 0,
    /* v61 — 골키퍼 전용 6종 */
    gkSave: 0, gkSpill: 0, gkSweep: 0, gkKick: 0, gkPk: 0, gkClaim: 0, gkHeadStop: 0,
    gkDist: 0, gkCounter: 0, gkCmd: 0, gkCmdXg: 0
  };
  function pbOf(p) {
    if (!p) { return PB_ZERO; }
    if (p.pbv) { return p.pbv; }
    var out = {}, k, i, s, def, lv, f;
    for (k in PB_ZERO) { if (PB_ZERO.hasOwnProperty(k)) { out[k] = 0; } }
    var pp = p && p.player;
    var pass = pp && pp.pass;
    if (!pass || !pass.length || !DS.passiveOf) { p.pbv = out; return out; }
    for (i = 0; i < pass.length; i++) {
      s = pass[i];
      if (!s || !s.k) { continue; }
      def = DS.passiveOf(s.k);
      if (!def || !def.fx) { continue; }
      lv = Math.max(1, Math.min(3, s.lv || 1));
      f = def.fx;
      for (k in f) {
        if (f.hasOwnProperty(k) && typeof out[k] === 'number' && f[k] && typeof f[k][lv - 1] === 'number') {
          out[k] += f[k][lv - 1];
        }
      }
    }
    p.pbv = out;
    return out;
  }
  function cardCostOf(def) {
    var c = (def && def.cost) ? def.cost : 0;
    return Math.max(1, c - (v42cfg.cardCost || 0));
  }
  var qaTurbo = false;             /* v33 QA — 검증 하네스에서만 참 */
  /* v99 ① — 공 보유자 데드락(제자리 정지·행동 불능) 안전장치 상태.
     호진님 제보: "공 들고 멈춰서 아무것도 안 하는 장면" — 2.6초 이상 같은 자리에 머물면
     강제로 전진 드리블·패스·클리어링으로 탈출한다. 발동 횟수와 사유를 남겨 QA에서 검증한다. */
  var stuckGuard = { t: 0, ax: 0, ay: 0, owner: null, fired: 0, strikes: 0, log: [], spFired: 0, spLog: [] };
  /* v33 — 두 팀 선발 평균 OVR 차이(홈 − 원정). 경합·차단·슛 확률과 전술 카드 무게에 반영한다. */
  var powerGap = 0;
  var teamOvr = { home: 0, away: 0 };
  /* v74 — 상성·전술 궁합이 만든 '가상 OVR'을 전력차에 더한다. 준비 전(킥오프 이전)에는 0. */
  function muEdgeOf(side) {
    if (!V74.on || !muT.ready || !muT[side]) { return 0; }
    return muT[side].edge;
  }
  function gapOf(side) {
    var g = side === 'home' ? powerGap : -powerGap;
    if (V74.on && muT.ready) { g += muEdgeOf(side) - muEdgeOf(side === 'home' ? 'away' : 'home'); }
    /* v109 — 7각 주력 성향 상성: 우위 쪽에 가상 OVR +K (약 +3~4% 조직력·결정력) */
    if (v109cfg && v109cfg.edge && v109cfg.edgeSide) {
      g += (side === v109cfg.edgeSide ? (v109cfg.edgeOvr || 2.4) : -(v109cfg.edgeOvr || 2.4));
    }
    /* 하네스 전용 — 상성 보정을 임의 값으로 고정해 gap→승률 곡선을 잰다 */
    if (muT.override != null) { g += (side === 'home' ? muT.override : -muT.override); }
    return g;
  }
  /* 내려앉는 대형(5백·로우 블록)의 골문 앞 밀도 — 상대 박스 슈팅 xG 를 깎는다 */
  function muBlockK(side) {
    if (!V74.on || !muT.ready || !muT[side]) { return 0; }
    var T = DS.muTraitsOf(muT[side].my);
    if (!T || T.sit < 1.2) { return 0; }
    return Math.min(1, T.sit / 1.6) * (muT[side].fitK >= 1 ? 1 : muT[side].fitK);
  }
  /* 상성 축의 세기(0~1) — fit 이 낮으면 같이 줄어든다. 경기 중 지시를 바꾸면 muBoot 가 다시 계산한다. */
  function muAxis(side, ax) {
    if (!V74.on || !muT.ready || !muT[side]) { return 0; }
    var o = muT[side], i;
    for (i = 0; i < o.axes.length; i++) {
      if (o.axes[i].ax === ax && o.axes[i].v > 0) { return o.axes[i].v * o.fitK; }
    }
    return 0;
  }
  /* 기본 능력치 차이를 경기력으로 옮기는 계수.
     v39 — OVR 1당 1.8% → 2.8%, 상한 ±32% → ±58%.
     (OVR +10이면 1.28, +20이면 1.56 — 경합·태클이 확실히 기운다) */
  function duelK(side) {
    var g = gapOf(side), a = Math.abs(g);
    /* v39 — 보통 격차(+10)는 약팀도 비벼 볼 수 있게 완만히, 큰 격차(+20)는 확실히 갈리게 볼록 곡선 */
    return clamp(1 + (g >= 0 ? 1 : -1) * (0.008 * a + 0.0011 * a * a), 0.62, 1.62) * numK(side);
  }
  /* ═════════════ v45 — 전술 카드 '체감' 배율 ═════════════
     사용자 지시(2026-11-30): "전술 효과가 더 강화됐으면 좋겠어. 전술을 쓰면 딱 체감되게."
     제약: 카드 지속시간(dur)은 절대 늘리지 않는다(js/data.js 8~26초 그대로).
     카드를 켠 '동안'의 영향력만 2~2.5배로 키운다.
     아래 값은 전부 buffOf(fx) > 0 일 때만 더해지므로, 카드를 쓰지 않는 경기의
     기본 밸런스(v44)는 숫자 하나 바뀌지 않는다. */
  var V45 = {
    pressPT: 0.95,      /* 태클 성공률 가산 — v44 0.45 */
    pressDef: 16,       /* 태클 판정 수비력 가산 — v44 9 */
    pressRad: 42,       /* 압박 인원·반경 지표 가산 — v44 26 */
    pressInt: 0.92,     /* 상대 패스 차단 확률 가산 — v44 0.40 */
    counterPT: 0.60,    /* 역습 카드의 탈취 가산(압박과 별도로 겹친다) */
    counterInt: 0.55,
    atkAcc: 0.19,       /* 슈팅 정확도 가산 — v44 0.09 */
    atkXg: 0.115,       /* xG 가산 — v44 0.05 */
    longAcc: 0.19,
    longXg: 0.085,      /* v44 0.035 */
    atkShot: 0.24,      /* 슈팅 시도 확률 가산 — v44 0.12 */
    longRange: 18,      /* 중거리 슈팅 사거리 — v44 12 */
    tikiSpeed: 1.28,    /* 패스 속도 — v44 1.12 */
    tikiErr: 0.90,      /* 패스 오차 반경 — v44 1.2 */
    buildErr: 1.30,     /* v44 2.0 */
    invertErr: 1.50,
    buildKeep: 0.72,    /* 빌드업 중 캐리어 탈취 저항 — v45 추가 */
    tikiKeep: 0.60,     /* 티키타카 중 캐리어가 탈취당할 확률 배율 — v44 0.75 */
    tikiInt: 0.52,      /* 상대 패스 차단 배율 — v44 0.70 */
    tempoSpd: 1.30,     /* 전원 이동 속도 — v44 1.18 */
    roarSpd: 1.24,      /* v44 1.10 */
    defXg: 0.115,       /* 원톱 고립: 상대 xG 감산 — v44 0.045 */
    busXg: 0.135,       /* 파이브백 잠그기: v44 0.06 */
    spXg: 0.11          /* 세트피스 xG 가산 — v44 0.05 */
  };
  /* v45 계측 — 하네스가 '전술이 실제로 터졌는지'를 센다 */
  var v45t = { calls: 0, pressTackle: 0, counterTackle: 0, tikiKeep: 0, throughOk: 0, longShot: 0, lockSave: 0, apexShot: 0, lastPressCall: -99 };
  /* v45 — 전술 콜아웃(피치 상단에 짧게 뜨는 문구). 같은 문구가 겹치지 않게 0.35초 간격 */
  var tacCallFx = { t: 0, t0: 1.7, text: '', color: '#c8f169' };
  function tacCall(text, color) {
    if (tacCallFx.t > 0.35) { return false; }
    tacCallFx = { t: 1.7, t0: 1.7, text: text, color: color || '#c8f169' };
    v45t.calls += 1;
    return true;
  }

  /* ═════════ v54 — 레전드 전용 필살기 (공격수·미드필더·수비수·골키퍼) ═════════
     유저 지시: "레전드들한테 뭐, 필살기라든가 뭐 이런 걸 줬으면 좋겠어."
     · rarity 'legend' 선수만 — 포지션별로 하나씩(DS.LEGEND_SKILLS).
     · 경기당 팀 2회(V54.legendMax) · 최소 24초 간격(V54.legendCool)으로 제한해 판을 뒤집지 않게 한다.
     · 발동하면 황금 컷인 배너 + 피치 링/스파크 + 전용 해설이 함께 나간다. */
  function legendSkillOf(pl) {
    return (pl && pl.player) ? DS.legendSkillOf(pl.player, pl.pos) : null;
  }
  function legendReady(pl) {
    var sk = legendSkillOf(pl);
    if (!sk || !pl.side) { return null; }
    if (v54t.legend[pl.side] >= V54.legendMax) { return null; }
    if (simTime - v54t.legendCool[pl.side] < V54.legendCool) { return null; }
    return sk;
  }
  function legendCutin(pl, sk) {
    var mySeq = ++cutinSeq;
    var host = document.getElementById('m-cutin');
    if (!host) { return; }
    host.innerHTML =
      '<div class="cutin lcutin" style="--cc:' + sk.color + '">' +
      '<div class="cutin-lines"></div>' +
      '<div class="cutin-art"><span class="lcut-icon">' + sk.icon + '</span>' +
      '<span class="cutin-face"><img src="' + DS.Art.headSrc(pl.player) + '" alt=""><b>' + pl.name + '</b></span></div>' +
      '<div class="cutin-body">' +
      '<div class="cutin-tag">LEGEND SKILL · ' + minute() + "'</div>" +
      '<div class="cutin-name">' + sk.name + '</div>' +
      '<div class="cutin-en">' + sk.fx + '</div>' +
      '<div class="cutin-desc">' + sk.desc + '</div>' +
      '</div></div>';
    host.classList.add('on');
    cutinHold = 1.05;
    global.setTimeout(function () {
      if (mySeq !== cutinSeq) { return; }
      hideCutin();
    }, 1500);
  }
  function legendFire(pl, sk, line) {
    if (!pl || !sk) { return false; }
    v54t.legend[pl.side] += 1;
    v54t.legendCool[pl.side] = simTime;
    v54t.legendLog.push({ side: pl.side, name: pl.name, key: sk.key, skill: sk.name, min: minute(), line: line ? String(line).slice(0, 40) : '' });
    legendCutin(pl, sk);
    fxRing(pl, sk.color, 2.1);
    fxSparks(pl.x, pl.y, 16, sk.color, 11);
    bubble(pl, sk.icon + ' ' + sk.name + '!', sk.color, 1.8);
    say('✨ ' + sk.icon + ' ' + sk.name + '! ' + U.josa(short(pl.name), '이/가') + ' ' + (line || sk.desc) + '!', 'shot');
    SND.cheer(0.60, 0.9);
    crowdUp(0.7);
    kickCam(2.1, 0.3);
    charge(3.0);
    return true;
  }

  /* 전술 카드·감독 보정의 무게 — 크게 열세인 팀은 카드로 판을 쉽게 뒤집지 못한다
     v45 — 가드 구간을 -10 이하로 좁혔다. ±8 이내(동급 포함) 경기는 카드 타이밍으로
     확실히 뒤집히게 하고, +20 이상 압도적 전력차만 카드 한 장으로 뒤집히지 않게 막는다. */
  function cardK(side) {
    var g = gapOf(side);
    var k = 1;
    if (g <= -14) { k = 0.62; }
    else if (g <= -10) { k = 0.78; }
    /* v42 — 전술 연구소 [전술 카드 정밀화]: 카드 효과 +12% */
    return k * (1 + (v42cfg.cardBoost || 0));
  }
  /* v44 — 전력 우위의 '점유·슈팅 체감'. duelK/qualityK 는 경합·결정력만 봐서
     +5~+10 전력차에서도 점유율이 50% 근처에 머물렀다(유저 제보: 62 vs 57 인데 점유 40%대, 슈팅 4개).
     여기서는 '공을 더 오래 갖는' 쪽을 완만하게 기울인다 — 강팀 패스 유지율·탈취 저항·탈취 성공을
     묶어서 보정한다. +5 → +5%, +10 → +10%, +20 → +18%(클램프) 로 폭주하지 않게 상한을 둔다. */
  function possK(side) {
    return clamp(1 + gapOf(side) * 0.020, 0.82, 1.20) * numK(side);
  }
  /* v69 ① — 수적 우위/열세 계수: 11명이 10명을 상대로 갖는 '한 명의 여유'를
     경합·점유·슛 빈도·xG 네 곳에 같은 방향으로 걸어 준다(각각 따로 놀지 않게).
     수적 우위 +1 ≈ 1.09 · 열세 -1 ≈ 0.91. 퇴장이 없으면 정확히 1(기존 밸런스 불변). */
  function numK(side) {
    if (!V69.on) { return 1; }
    var d = numAdvOf(side);
    if (d === 0) { return 1; }
    return clamp(1 + d * V69.numK, 0.78, 1.22);
  }
  /* 슈팅 빈도: 우위 팀만 올린다(동급 경기는 그대로라 0:0 비율을 건드리지 않는다) */
  function shotFreqK(side) {
    var g = gapOf(side);
    var k = g <= 0 ? 1 : clamp(1 + g * 0.012, 1, 1.15);
    /* v69 ① — 수적 우위 팀은 슛 시도가 늘고, 열세 팀은 줄어든다 */
    if (V69.on) { k *= numK(side); }
    return k;
  }

  /* v33 — 슛 결정력의 상대 수준: 같은 위치의 슛도 상대 수비·GK가 강하면 xG가 낮다.
     (v32는 슈터 스탯만 보고 상대 전력을 전혀 반영하지 않았다)
     v39 — OVR 1당 3% → 5%, 상한 1.45 → 2.0 (OVR +20이면 xG가 2배). */
  function qualityK(side) {
    var g = gapOf(side), a = Math.abs(g);
    /* v39c — 큰 격차에서 상위 팀 결정력 상한을 1.75 → 2.0으로 (화면 +20 차이가 실제 다득점으로) */
    return clamp(1 + (g >= 0 ? 1 : -1) * (0.018 * a + 0.0015 * a * a), 0.42, 2.00) * numK(side);
  }
  /* v39 — 마무리 기준선. 두 팀 전력이 비슷한 경기에서 골이 너무 안 나오던(0.96골·0:0 48%) 문제를
     풀기 위해 기준선을 올리고, 전력차가 벌어지면 qualityK 가 이미 차이를 만들므로 1.0 밀으로 돌아간다.
     (OVR 차 0 → ×1.46 · +10 → ×1.18 · +20 → ×0.90) */
  function finishBase(side) {
    var g = gapOf(side), a = Math.abs(g);
    /* v39c — 전력차가 벌어져도 '강한 쪽' 마무리 기준선을 깎지 않는다 (v39는 양 팀을 같이 깎아
       +20 경기에서도 1점차 접전이 났다). 약한 쪽만 내려간다. */
    if (g >= 0) { return clamp(1.46 - a * 0.012, 1.06, 1.46); }
    return clamp(1.46 - a * 0.028, 0.85, 1.46);
  }

  /* ── v15 — 추가시간 · 세트피스 · 오프사이드 계측 ── */
  var addedTime = { first: 0, second: 0 };      /* 45+N · 90+N 의 N */
  var addedDecided = { first: false, second: false };
  var deadTime = 0;                             /* 현재 하프에서 소비된 지연 시간(시뮬 초) */
  var v15 = null;
  function blankV15() {
    return {
      offside: { home: 0, away: 0 },
      setpiece: { throw: 0, goalkick: 0, corner: 0, fk: 0, pk: 0, indirect: 0 },
      reds: 0, cards: 0, added: [0, 0], timeline: []
    };
  }
  function dead(sec) { deadTime += sec; }
  function logEvt(kind, side, x, y) {
    if (!v15) { return; }
    v15.timeline.push({ t: Math.round(minute()), kind: kind, side: side || null, x: Math.round(x || 0), y: Math.round(y || 0) });
    if (v15.timeline.length > 90) { v15.timeline.shift(); }
  }
  var flagShow = { t: 0, y: 0, side: null };    /* 부심 깃발 · 오프사이드 점선 라인 */
  var bannerT = 0;
  var homeXg = 0, awayXg = 0;

  /* ── 모멘텀 · 전술 카드 ── */
  var momentum = 0;
  var hand = [];
  var drawQueue = [];
  var buffs = {};
  var mgrFx = {};          /* 감독 특기 (경기 내내 고정) */
  var homeMetrics = null;  /* 감독 전술 보정이 반영된 우리 팀 포메이션 지표 */
  /* v14 — 감독 전술 철학 계측기 (검증·QA용) */
  var tele = null;
  function blankTele() {
    return {
      pass: { home: { short: 0, long: 0, through: 0, cross: 0, switch: 0 }, away: { short: 0, long: 0, through: 0, cross: 0, switch: 0 } },
      passDist: { home: { sum: 0, n: 0 }, away: { sum: 0, n: 0 } },
      press: { home: 0, away: 0 },           /* 태클 시도(압박 접촉) 횟수 */
      pressHigh: { home: 0, away: 0 },       /* 상대 진영에서 시작한 높은 압박 */
      pressY: { home: { sum: 0, n: 0 }, away: { sum: 0, n: 0 } },   /* 압박이 일어난 평균 높이 */
      swarm: { home: 0, away: 0 },           /* 볼 상실 직후 즉시 압박(카운터프레스) 가동 */
      longwin: { home: 0, away: 0 }         /* 자기 진영 탈취 직후 전방 롱패스 */
    };
  }
  tele = blankTele();
  var cutinHold = 0;
  var cardUses = 0;
  var lastHud = 0;
  var hudDirty = true;

  /* ── 볼 ── */
  var ball = {
    x: 50, y: MID_Y, vx: 0, vy: 0, z: 0, vz: 0, px: 50, py: MID_Y, pz: 0,
    carrier: null, from: null, receiver: null,
    kind: 'idle', flight: 0, dur: 0,
    aim: null, shot: null, trail: [], assist: null,
    lastTouch: null, offside: null, exempt: false,
    rot: 0, v50skip: null, trapX0: 50, trapY0: MID_Y,     /* v50 — 회전각 · 재배치 프레임 표시 · 트래핑 시작점 */
    touchT: 0, touchVX: 0, touchVY: 0, rollD: 0        /* v71 — 첫 터치 흐름 · 드리블 굴림 누적 거리 */
  };

  /* ── 경기 상황(전개 단계 · 세트피스) ── */
  var play = {
    phase: 'kickoff',
    timer: 0.9,
    atkSide: 'home',
    stage: 'build',
    stageT: 0,
    counterSide: null,
    counterT: 0,
    recoverSide: null,
    recoverT: 0,
    markT: 0,
    sitKey: '',
    setpiece: null,
    passLine: null,
    looseT: 0,
    supT: 0,
    runT: 1.5,
    supList: null
  };

  /* ── v18 전술 엔진 상태 ── */
  var simFrame = 0;                                    /* 프레임 일련번호 — 블록 좌표 캐시 키 */
  var blockCache = { frame: -1, home: null, away: null };
  var v18t = {                                         /* v18 계측기 (검증용) */
    gkDecision: 0, gkShort: 0, gkLong: 0, gkClear: 0, gkDribble: 0,
    passOut: 0, passClamp: 0, knockOut: 0,
    throws: [],                                        /* {side, lineX, y, crossX, crossY, edge} */
    spLaunch: [],                                      /* v19b: 세트피스 실제 발사 위치 {type,x,y,ox,oy,d} */
    trapFrames: 0, trapLineY: 0, trapSdSum: 0, trapSdN: 0, trapCaught: 0, trapLive: 0, trapZone: 0,
    pressMax: { home: 0, away: 0 }
  };

  /* ── v19 상태 ──
     ① 전환(Transition) 창 · 원투 · 스타일별 공격 패턴 계측
     ② AI 감독 포스처(away)   ③ 세트피스 공중볼 경합·세컨볼   ④ 슈팅/포지션/패스 계측 */
  var TRANS_SECONDS = 5.0;                             /* 탈취 후 전환 창 길이(초) */
  var STYLE_TRANS = {
    counter: 'vertical', direct: 'vertical', tikitaka: 'triangle',
    gegenpress: 'press', wingplay: 'wide', hybrid3241: 'invert', balanced: 'normal'
  };
  var AI_CHECKS = [55, 70, 80];                        /* AI 감독이 점수를 훑는 경기 분 */
  var trans = { side: null, t: 0, t0: TRANS_SECONDS, kind: null };
  var oneTwo = null;                                   /* 진행 중인 원투(월 패스) */
  var carrierSolo = false;                             /* v84 — 이번 판단에서 '단독 찬스'인가 */
  var carrierOpen = false;                             /* v96d — 이번 판단에서 '오픈 찬스'인가 */
  var aiPosture = 'balanced';                          /* away 팀 감독의 현재 포스처 */
  var aiCheckIdx = 0;
  var shotLog = [];                                    /* {side,x,y,xg,onTarget,isGoal,min,scorer} */
  var posAcc = {};                                     /* id → {side,name,pos,x,y,n} 평균 위치 */
  var passNet = { home: {}, away: {} };                /* 'fromId|toId' → {from,to,fromId,toId,n} */
  var posT = 0;
  function blankV19() {
    return {
      trans: { home: 0, away: 0 }, transThrough: 0, transRuns: 0,
      wallTries: 0, wallPass: 0, cutback: 0,
      overlap: { home: 0, away: 0 }, invert: { home: 0, away: 0 },
      burst: { home: 0, away: 0 }, press3: 0,
      aiShifts: [],
      contest: 0, header: 0, secondBall: 0, clearance: 0
    };
  }
  var v19t = blankV19();

  /* ── v20 계측기 — 롤·주발·터치라인 지시가 실제 플레이를 바꿨는지 세는 카운터 ── */
  function blankV20() {
    return {
      touch: { changes: 0, callouts: 0, last: null },
      invertedCut: { home: 0, away: 0 }, wideHold: { home: 0, away: 0 },
      dmDrop: { home: 0, away: 0 }, lateBox: { home: 0, away: 0 },
      cfDrop: { home: 0, away: 0 }, stBehind: { home: 0, away: 0 },
      ifbIn: { home: 0, away: 0 },
      shots: { strong: 0, curl: 0, both: 0, weakLong: 0 },
      focusPass: { left: 0, center: 0, right: 0 },
      focusRun: { left: 0, center: 0, right: 0 },
      pressFrames: 0, pressSum: 0, pressMax: 0,
      roleIds: {}
    };
  }
  var v20t = blankV20();

  /* ── v35 계측기 — 양 사이드 활용도(폭·전환·측면 돌파·컷백) ── */
  function blankV35() {
    return {
      laneTicks: { home: { l: 0, c: 0, r: 0 }, away: { l: 0, c: 0, r: 0 } },
      atkLane: { l: 0, c: 0, r: 0 },
      wideFrames: 0, wideSum: 0, wideMin: 999,
      cross: { home: 0, away: 0 }, cutback: { home: 0, away: 0 }, switchPass: { home: 0, away: 0 }, diagonal: 0,
      flankEntry: { home: 0, away: 0 }, cutbackShot: { home: 0, away: 0 },
      lastLane: null
    };
  }
  var v35t = blankV35();
  /* ── v39 계측기 — 오픈 찬스 슈팅 · 공격 3분의 1 백패스 차단 · 카드별 발동 ── */
  function blankV39() {
    return {
      openChance: { home: 0, away: 0 }, openShots: { home: 0, away: 0 },
      atkThirdBlocked: 0, atkThirdPass: 0, finishK: 1, solo: 0, soloBy: { home: 0, away: 0 },
      zone: { home: [0, 0, 0, 0, 0], away: [0, 0, 0, 0, 0] },
      shotDist: { home: [0, 0, 0, 0, 0], away: [0, 0, 0, 0, 0] },
      act: { home: { shot: 0, pass: 0, drib: 0, back: 0, wide: 0, cross: 0 }, away: { shot: 0, pass: 0, drib: 0, back: 0, wide: 0, cross: 0 } },
      /* v39c 계측 — 공격 방향 기준 레인(팀별 공격 3분의 1) · 후진 패스 세분화 */
      atkLaneSide: { home: { l: 0, c: 0, r: 0 }, away: { l: 0, c: 0, r: 0 } },
      passDir: { home: { fwd: 0, flat: 0, back: 0, backHard: 0, backAtk: 0, backOwn: 0 }, away: { fwd: 0, flat: 0, back: 0, backHard: 0, backAtk: 0, backOwn: 0 } },
      backPassTry: { home: 0, away: 0 }, backPassOk: { home: 0, away: 0 },
      offsideChk: 0, offsideBehind: 0, atkHalfBlocked: 0,
      shotX: { home: { l: 0, c: 0, r: 0 }, away: { l: 0, c: 0, r: 0 } },
      cb: { home: { n: 0, lane: 0, pull: 0, tx: 0, mark: 0 }, away: { n: 0, lane: 0, pull: 0, tx: 0, mark: 0 } }
    };
  }
  /* v39 계측 — 골문까지 거리 구간 (0-8 / 8-14 / 14-22 / 22-30 / 30+) */
  function bandOf(dist) {
    if (dist < 8) { return 0; }
    if (dist < 14) { return 1; }
    if (dist < 22) { return 2; }
    if (dist < 30) { return 3; }
    return 4;
  }
  var v39t = blankV39();

  /* ═════════ v40 — 하프타임 팀 토크 · 빠른 역습 · 세트피스 키커 계측 ═════════
     talk: 하프타임에 감독이 고른 후반 한마디(1회). null 이면 완전 중립(=지금까지와 같은 경기).
       encourage(격려) : 사기·집중력 소폭 보너스 + 후반 시작 체력 소량 회복
       press(전술 다그치기) : 후반 45~65분 압박·슈팅 빈도 상승, 체력 소모 소폭 증가
       calm(침착 유지) : 패스 정확도·실수 억제 상승
     qaSim·자동 진행처럼 고르지 않은 경기는 talk=null 로 그대로 돌아간다. */
  var talk = null;
  /* v113 — 선택지·수치를 DS.V113.TALK 한 표로 옮겼다(화면 시트와 엔진이 같은 값을 쓴다).
       fire(정신 차려, 아직 안 끝났어) : 사기 +6 · 집중력 +4 → 후반 15분(45~60′) 패스 오차 ×0.96 · 마무리 ×1.04
       pace(우리 페이스 그대로 가자)   : 실수 감소 · 사기 +2 → 후반 15분(45~60′) 오차 ×0.95 · 마무리 ×1.01
       push(더 밀어붙여)             : 공격 성향 ↑ · 체력 소모 +5% → 후반 전체(45~90′) 슈팅 ×1.08 · 압박 +9 · 소모 ×1.05 */
  var TALK_KEYS = { fire: 1, pace: 1, push: 1 };
  function talkEng() {
    if (!talk) { return null; }
    var t = (DS.V113 && DS.V113.talkOf) ? DS.V113.talkOf(talk) : null;
    return (t && t.eng) ? t.eng : null;
  }
  function talkWin(e) {
    if (!e || !halftimeDone) { return false; }
    var mn = minute();
    return mn >= (e.from || 45) && mn <= (e.to || 90);
  }
  var TALK_LABEL = { fire: '🔥 정신 차려, 아직 안 끝났어', pace: '🧊 우리 페이스 그대로 가자', push: '⚡ 더 밀어붙여' };
  var v40t = {
    fastBreak: { home: 0, away: 0 },        /* 라인이 올라온 상대에게 연 빠른 역습 */
    fastBreakRuns: 0,                       /* 역습 동시 침투 인원 */
    turnovers: { home: 0, away: 0 },        /* 탈취 횟수(모집단) */
    highLine: { home: 0, away: 0 },         /* 그 중 상대 라인이 하프라인 위였던 횟수 */
    setFk: { home: 0, away: 0 },            /* 직접 프리킥 시도 */
    lastFkXg: { home: 0, away: 0 },         /* 마지막 직접 프리킥 xG (QA) */
    spQ: { home: 0, away: 0, n: 0 },        /* 세트피스 키커 품질 표본 */
    talkBanner: 0
  };
  /* v40 — 팀 토크 효과가 걸리는 구간: 후반 45~65분.
     halfNo 는 하프타임을 실제로 통과(M.resume)해야 2가 되므로, qaSim 처럼 하프타임을 건너뛰고
     돌리는 경로에서도 같은 판정이 되도록 halftimeDone 을 기준으로 삼는다. */
  function talkWindow() { var e = talkEng(); return !!e && talkWin(e); }
  function talkOn(side, key) { return side === 'home' && talk === key; }
  /* v40 — 세트피스 키커의 기본기(s/t)와 전담 능력치(fk/ck)를 −1~+1 한 값으로 모은다.
     상세창의 '기본기 s/t'와 '세트피스 FK·코너킥'이 실제 프리킥·코너 결과에 반영되게 하는 축이다. */
  function spQuality(p, kind) {
    if (!p || !p.player) { return 0; }
    var pl = p.player, st = pl.set || {};
    var key = kind === 'ck' ? 'ck' : 'fk';
    var setV = (typeof st[key] === 'number') ? st[key] : 5;
    var tV = (typeof pl.t === 'number') ? pl.t : 5;
    var sV = (typeof pl.s === 'number') ? pl.s : 5;
    var raw = setV * 0.55 + tV * 0.30 + sV * 0.15;
    return clamp((raw - 5.5) / 3.5, -1, 1);
  }
  /* v39c — 좌우 균형 지표: 최근 공격 3분의 1에서 공이 어느 쪽에 있었는지의 EMA (−1 왼쪽 … +1 오른쪽).
     한쪽으로 쏠리면 반대편 넓은 동료를 먼저 보게 해 '우측만 두드리는' 흐름을 끊는다. */
  var laneEma = { home: 0, away: 0 };
  function laneBalance(side) { return clamp(laneEma[side] || 0, -1, 1); }
  /* v39 — 마무리 계수 (튜닝 지점). 박스 안 확률·xG에 같은 계수를 건다. */
  /* v43 — 0:0 편중 완화. 4시즌 실측(v43 시뮬)에서 2부 0:0 18~24% · 경기당 1.0골이었다.
     슛 정확도 +1.3%p · 결정력 계수 1.80 → 1.90 (양 팀 대칭이라 전력차는 그대로). */
  var V39_ACC = 0.098;
  var V39_XG = 1.90;
  /* v103 — 호진님 지시 "xG 대비 골 결정력 소폭 상향": 경기당 1.87골(0:0·1:0·2:0 이 63%)로
     살짝 답답하던 구간을 +6% 만 연다. xG 자체(결과서 표기·전환율)는 그대로 두고
     골 추첨에만 거는 계수라, 슛 생성·점유 밸런스는 건드리지 않는다. */
  var V103 = { finK: 1.06 };
  /* ═════════ v105 — 골 도파민 4종 + 득점 빈도 상향 ═════════
     호진님 지시: "골 도파민 4종 업그레이드" + "총 득점 2.4~2.7골/경기로 시원하게 상향".
       · xgK : 슛의 xG 자체를 올린다. 결과서에 적히는 xG·전환율도 함께 올라가
               '표시 xG 2.2 · 실제 2.6골'처럼 숫자와 결과가 어긋나지 않는다.
               (finK 만 올리면 전환율만 100%를 넘어 결과서가 거짓말을 하게 된다)
               경기당 득점은 20~50경기 배치(qaSim)로 잡았다 — 12-07 실측 2.0 → 2.4~2.7.
       · skins: 골 폭죽 스킨. 상점에서 '황금 불꽃 / 번개' 등을 팔 수 있게 테마 키로 분리.
               V105.skin 만 바꾸면 폭죽 색·모양·비네트 색이 같이 바뀐다(추가 코드 불필요).
       · vibrate: 모바일 진동 패턴. 지원하지 않는 브라우저에서는 조용히 건너뛴다. */
  var V105 = {
    xgK: 1.40,          /* 50경기 배치(대칭 80·66): 2.0 → 2.5골/경기 */
    finK: 1.06,         /* 골 추첨 계수 — xG 대비 전환율을 100% 안쪽(90~95%)에 두는 미세 보정 */
    vibrate: [40, 30, 90],
    miniCut: 0.80,          /* 배속에서도 보이는 미니 초상화 컷인 길이(초 · 실제 시간) */
    ripK: 1.30,             /* 골망 출렁임 진폭 배율 */
    /* 루즈볼 추격은 v105에서 **양 팀 최단거리 1명 무조건 chase** 규칙이다(assignTargets loose 분기).
       아래 두 값은 추격 세기를 다시 조절할 때 쓰는 예비 게이트로, 지금 코드는 읽지 않는다. */
    looseChaseR: 34,        /* (예비) 이 거리 밖은 포기하게 만들 때 쓸 반경 */
    looseOwnZone: 0.55,     /* (예비) 자기 진영 판정 문턱(진행도 0~0.55) */
    skin: 'gold',
    skins: {
      gold: {
        key: 'gold', name: '황금 불꽃', shape: 'spark',
        cols: ['#ffe28a', '#ffd23f', '#fff3c4', '#ffb01f', '#ffffff', '#ff9f8a'],
        edge: 'rgba(255,214,112,0.95)', glow: 'rgba(255,196,64,',
        popA: '#fff9dc', popB: '#ffb01f'
      },
      ember: {
        key: 'ember', name: '불씨', shape: 'dot',
        cols: ['#ffd0a8', '#ff8a4c', '#ff5f2e', '#ffe6c4', '#ffffff'],
        edge: 'rgba(255,150,96,0.95)', glow: 'rgba(255,120,60,',
        popA: '#fff2e2', popB: '#ff6b2e'
      },
      lightning: {
        key: 'lightning', name: '번개', shape: 'bolt',
        cols: ['#eaf6ff', '#9fe8ff', '#5fc8ff', '#ffe98a', '#ffffff'],
        edge: 'rgba(150,220,255,0.95)', glow: 'rgba(90,190,255,',
        popA: '#f2fbff', popB: '#48b8ff'
      },
      /* v107 — 상점에서 파는 신규 폭죽 스킨 2종(오로라·은하). 구조는 위 3종과 완전히 같다. */
      aurora: {
        key: 'aurora', name: '오로라', shape: 'spark',
        cols: ['#c8ffe6', '#7dffc4', '#a48bff', '#ffd6f2', '#ffffff', '#6fe3ff'],
        edge: 'rgba(160,255,220,0.95)', glow: 'rgba(120,230,200,',
        popA: '#f2fff8', popB: '#7dffc4'
      },
      galaxy: {
        key: 'galaxy', name: '은하', shape: 'dot',
        cols: ['#ffffff', '#cfd8ff', '#9aa8ff', '#e8c4ff', '#ffe9a8', '#7f9bff'],
        edge: 'rgba(190,200,255,0.95)', glow: 'rgba(140,150,255,',
        popA: '#f4f6ff', popB: '#9aa8ff'
      }
    }
  };
  /* 특화 골 문구 — 역전골/극장골/해트트릭은 팝업 단어·색과 비네트가 다르다 */
  var V105_KIND = {
    normal:   { word: 'GOAL!!',        word2: '실점', ic: '',   a: '#fff9dc', b: '#ffb01f', vig: 'rgba(8,36,20,' },
    comeback: { word: '👑 역전골!!',   word2: '실점', ic: '👑', a: '#fff2c0', b: '#ff8a1f', vig: 'rgba(72,40,2,' },
    late:     { word: '🔥 극장골!!',   word2: '실점', ic: '🔥', a: '#fff0cc', b: '#ff5f2e', vig: 'rgba(80,26,6,' },
    hattrick: { word: '🎩 HAT-TRICK!!', word2: '실점', ic: '🎩', a: '#ffe9ff', b: '#c86bff', vig: 'rgba(48,10,64,' }
  };
  function v105Skin() { return V105.skins[V105.skin] || V105.skins.gold; }

  /* ═════════ v48 — 슈팅 거리 밸런스 · 인플레이 공중 크로스(헤더/발리/아크로바틱) ═════════
     v47 실측(62v62 · 30경기): 슈팅 5.2개 중 박스 안(11.5m 이내) 1.9%, 14~30m가 94%였다.
     박스 밖 중거리 확률을 대폭 낮추고, 그 자리에서는 '치고 들어가는' 선택을 먼저 준다.
     값은 이 표 한 곳에 모아 두었다(밸런스 조정은 여기만 만지면 된다). */
  var V48 = {
    shotNear: [0.34, 0.46],     /* 11.5~15.5m — 가까울수록 0.46 (v54: 박스 밖에선 한 번 더 몰고 들어간다) */
    shotMid: [0.12, 0.19],      /* 18.9~26m — v54: 박스 밖 중거리(0.12~0.19) */
    shotFar: [0.03, 0.05],      /* 22m+ — v54: 0.06~0.09 → 0.03~0.05 */
    penMin: 18.6,               /* v54: 12.5 → 18.6 (박스 경계 18.9 바로 밖) — 박스 밖이면 일단 안으로 */
    penPress: 2.2,              /* 정면 압박이 이보다 타이트하면(2.2 이내) 슛을 허용 */
    penK: 0.78,                 /* v54: 0.42 → 0.78 — 치고 들어가기 시도 확률 계수 */
    driveK: 1.06,               /* 1:1 돌파 확률 계수 */
    airCross: 0.92,             /* 인플레이 크로스 중 공중 크로스로 올리는 비율 */
    headXg: 0.55, volleyXg: 0.62, acroXg: 0.58,
    headAcc: -0.07, volleyAcc: -0.02, acroAcc: -0.05
  };
  /* ═════════════ v49 — 진짜 축구 경기 연출 4종 ═════════════
     ① 골키퍼 펀칭·골대 → 세컨드볼(리바운드) 싸움  ② 1:1 뒷공간 → 스위퍼 키퍼
     ③ 2:1 원투(월) 패스·오버래핑                ④ 88분+ 골키퍼 공격 가담 · 리드 팀 시간 끌기
     네 가지 모두 발동 조건·쿨타임·경기당 상한을 이 표 하나에 모아, 화면이 시끄러워지지 않고
     v48의 골 밸런스(합계 ~2.0)도 흔들리지 않게 한다. */
  var V49 = {
    parry: 0.24,            /* 골키퍼가 잡지 않고 쳐내는 선방 비율(근거리 유효슈팅 중) */
    parryCool: 20,          /* 같은 팀 세컨드볼 최소 간격(초) */
    parryMax: 3,            /* 경기당 팀별 세컨드볼 상한 */
    postReb: 0.45,          /* 골대 강타 후 공이 살아 세컨드볼로 이어지는 비율 */
    rebT: 1.0,              /* 쇄도 유효 시간(초) */
    rebR: 1.7,              /* 이 거리 안에 들어오면 첫 터치 */
    rebShot: 0.52,          /* 공격수가 먼저 닿았을 때 원터치 슛 확률 */
    rebXg: 0.45,            /* 세컨드볼 슛 결정력 계수 */
    sweepProg: 0.60,        /* 스루패스 리시버 진행도 기준(공격 3분의 1) */
    sweepCool: 20,          /* 스위퍼 키퍼 최소 간격(초) */
    sweepMax: 2,            /* 경기당 팀별 상한 */
    sweepR: 2.4,            /* 키퍼가 공격수에게 닿는 거리 */
    sweepHold: 4.2,         /* 전진 유지 시간(초) — 공격수가 박스까지 달려오는 시간 */
    sweepK: 0.62,           /* 스루패스가 1:1 찬스일 때 키퍼가 나올 확률 */
    chipXg: 0.48,           /* 1:1 칩슛 결정력 계수 */
    giveGo: 0.52,           /* 2:1 원투 연계 발동 비율 */
    giveGoCool: 16,         /* 원투 최소 간격(초) */
    giveGoMax: 6,           /* 경기당 팀별 원투 성공 상한 */
    returnK: 0.74,          /* 벽 리턴 성공 확률(v19 0.62) */
    gkMin: 88,              /* 골키퍼 공격 가담 최소 분 */
    gkMax: 1,               /* 경기당 팀별 상한 */
    wasteMin: 87,           /* 시간 끌기 최소 분 */
    wasteMax: 2,            /* 경기당 팀별 상한 */
    wasteCool: 24,          /* 시간 끌기 최소 간격(초) */
    wasteHold: 2.4          /* 볼 키핑 유지 시간(초) */
  };
  /* ── v50 — 공 물리·드리블·트래핑 밸런스 튜닝표 ──
     v50의 물리는 공이 '자석'처럼 붙지 않고 실제로 굴러·굴러와 더 많은 공격이 이어진다.
     그래서 받은 직후 컨트롤 터치(holdK·trapT)과 패스 차단 보정(intK)으로 예전 득점대를
     유지한다. 더 많은/적은 골이 필요하면 이 표만 만지면 된다. */
  var V50 = {
    holdK: 0.0,             /* 트래핑 여파 — 공을 받은 뒤 한 박자 컨트롤(× trapT0) */
    intK: 1.12,             /* 패스 차단 확률 배율(빠른 궤적·마중 리시버 보정) */
    finK: 0.55,             /* 결정력 계수 — 박스 안 슛이 늘어난 만큼 예전 득점대(2.1~2.3)를 지킨다 */
    meetK: 1.16,            /* 마중 나가는 리시버 속도 배율 */
    crossK: 1.0,            /* 인플레이 공중 크로스 빈도 보정(v48 설계값 유지) */
    reachK: 1.40,           /* 잡을 수 있는 화면 거리 — 토큰 지름 배수 */
    atkChaseR: 10.0,        /* 공격 팀이 루즈볼에 붙는 거리(그 밖은 대형 유지) */
    looseDamp: 0.62,        /* 몸에 닿지 않은 패스가 잔디를 구를 때 속도 유지율 */
    spinK: 1.40,            /* 공 회전량(라디안/초) 계수 */
    penK: 0.0095            /* 뜬 공 그림자 축소 계수(높이 1당) */
  };
  /* ── v52 계측기 — 화면에서 선수들이 실제로 얼마나 퍼져 있는가 ──
     1.42배 중계뷰·선수 원 축소·넓은 포메이션 간격이 '덜 뭉치게' 했는지 수치로 남긴다.
     화면 픽셀 기준(pxDist)으로 재기 때문에 줌·토큰 크기와 무관하게 체감 밀집도를 반영한다. */
  var V52 = {
    nearK: 1.30,            /* 이 배수(토큰 지름)보다 가까운 쌍 = '붙어 있다' */
    ballK: 2.40,            /* 공 반경 이 배수(토큰 지름) 안에 있는 필드 플레이어 = '공에 몰림' */
    crowdN: 5,              /* 공 주변 인원이 이 수 이상이면 '몰림 프레임'으로 센다 */
    sampleEvery: 12         /* 계측 표본 간격(프레임) — 0.2초 */
  };

  /* ═════════════ v54 — 박스 안 침투·컷백 · 전 롤 특이점 · 레전드 필살기 ═════════════
     유저 지시: "화면도 넓어진 이상, 패널티 박스 안으로 들어가서 슛을 쏘는 장면들, 뭐 이런 것도
     많아졌으면 좋겠어" + "침투형·타겟맨·패스마스터 등 전체 그런 식으로 특이점을 다 줬으면".
     박스 안 슈팅 비중 목표 30~40%(v53 실측 13.5%) · 평균 골 2.1~2.4 · 0:0 10% 안팎을 유지한다.
     값은 이 표 한 곳에 모아 두었다. */
  var V54 = {
    boxD: 18.9 * PITCH_K,   /* 페널티 박스 깊이(월드 단위 = 실제 16.5m · v97 길이 확장에 맞춰 24.26)
                               v53 은 inBox 를 11.5(=약 10m)로 잡아 \"박스 안\" 슈팅이 실제보다
                               훨씬 좁게 세어졌다. 화면에 그려지는 박스(피치 길이의 16.5%)와 맞춘다. */
    sixD: 6.3 * PITCH_K,              /* 골 에어리어(6야드 = 5.5m) */
    spotD: 12.6 * PITCH_K,            /* 페널티 스팟(11m) */
    slotNear: 8.4 * PITCH_K,          /* 공격 시 니어포스트 거리 — v53 16.5(박스 밖) → 박스 안 */
    slotSpot: 10.4 * PITCH_K,         /* 페널티스팟 */
    slotFar: 8.4 * PITCH_K,           /* 파포스트 */
    slotArc: 18.0 * PITCH_K,          /* 아크 정면(박스 바로 앞) — v53 30.5 */
    finalRW: 9.4 * PITCH_K,           /* 'final' 단계 최전방이 박스로 파고드는 깊이 — v53 13 */
    cutK: 0.50,             /* 측면에서 컷백 시도 확률 가산 — v53 deepFlank 0.18 */
    cutKDeep: 0.86,         /* 터치라인 끝(깊은 측면)에서 컷백 — v53 0.40 */
    cutShot: 0.86,          /* 컷백을 받은 박스 안 동료의 원터치 슛 확률 */
    poachRun: 1.55,         /* 포처의 오프사이드 라인 침투 빈도 계수 */
    targetHold: 0.62,       /* 타겟맨 등지기 유지 */
    f9Drop: 9.0 * PITCH_K,            /* 폴스 나인이 내려와 받는 깊이 */
    gkSweepRole: 4.0 * PITCH_K,       /* 스위퍼 키퍼 롤의 기본 전진 폭 */
    legendMax: 2,           /* 경기당 팀별 필살기 상한 */
    legendCool: 24,         /* 필살기 최소 간격(초) */
    legendShotAcc: 0.14,    /* 캐논 감아차기 — 슛 정확도 가산 */
    legendShotXg: 1.35,     /* 캐논 감아차기 — xG 배율 */
    legendSaveK: 0.55,      /* 신의 선방 — 실점 위기에서 선방할 확률 */
    legendWallK: 0.72       /* 절대 방벽 — 위기 1:1 태클 성공 확률 */
  };
  function blankV52() {
    return {
      frames: 0, samples: 0,
      nnSum: 0, nnN: 0, nnMin: 999,        /* 같은 편 최근접 동료와의 화면 거리(px) */
      pairN: 0, pairUnder: 0,              /* 토큰 지름×nearK 보다 가까운 (선수,선수) 쌍 */
      opUnder: 0,                          /* 그중 상대 선수 쌍(수비-공격 붙음) */
      ballSum: 0, ballMax: 0, crowdFrames: 0,
      wSum: 0, wN: 0, wMax: 0,             /* 필드 플레이어의 좌우 폭 |x−50| */
      ddSum: 0, mmSum: 0, ffSum: 0         /* DF/MF/FW 라인 평균 y (전후 간격) */
    };
  }
  var v52t = blankV52();
  function v52Watch() {
    v52t.frames += 1;
    if (!V52.sampleEvery || v52t.frames % V52.sampleEvery !== 0) { return; }
    if (play.phase !== 'play' || !players.length) { return; }
    v52t.samples += 1;
    var i, j, a, b, d, best, n = 0, sum = 0, near = 0, dsum = 0, dn = 0, msum = 0, mn = 0, fsum = 0, fn = 0;
    var dia = 2 * SPR_H * TOKEN_R;
    for (i = 0; i < players.length; i++) {
      a = players[i];
      if (a.off) { continue; }
      best = 999;
      for (j = 0; j < players.length; j++) {
        if (i === j) { continue; }
        b = players[j];
        if (b.off) { continue; }
        d = pxDist(a.x, a.y, b.x, b.y);
        v52t.pairN += 1;
        if (d < dia * V52.nearK) {
          v52t.pairUnder += 1;
          if (b.side !== a.side) { v52t.opUnder += 1; }
        }
        if (b.side === a.side && d < best) { best = d; }
      }
      if (best < 999) {
        sum += best; n += 1;
        if (best < v52t.nnMin) { v52t.nnMin = Math.round(best * 10) / 10; }
      }
      if (isGK(a)) { continue; }
      v52t.wSum += Math.abs(a.x - 50); v52t.wN += 1;
      if (Math.abs(a.x - 50) > v52t.wMax) { v52t.wMax = Math.abs(a.x - 50); }
      d = pxDist(a.x, a.y, ball.x, ball.y);
      if (d < dia * V52.ballK) { near += 1; }
      if (a.side !== 'home') { continue; }     /* 줄 간격은 홈팀 기준으로만(원정은 미러링) */
      var g = groupOf(a);
      if (g === 'DF') { dsum += a.y; dn += 1; }
      else if (g === 'MF') { msum += a.y; mn += 1; }
      else { fsum += a.y; fn += 1; }
    }
    v52t.nnSum += sum; v52t.nnN += n;
    v52t.ballSum += near;
    if (near > v52t.ballMax) { v52t.ballMax = near; }
    if (near >= V52.crowdN) { v52t.crowdFrames += 1; }
    if (dn) { v52t.ddSum += dsum / dn; }
    if (mn) { v52t.mmSum += msum / mn; }
    if (fn) { v52t.ffSum += fsum / fn; }
  }

  /* 공 위치의 좌/중/우 레인 비율 — '가운데만 공격'인지 한눈에 보는 계측 */
  function laneOf(x) { return x < 33.3 ? 'l' : (x > 66.6 ? 'r' : 'c'); }
  function tickLanes() {
    v35t.laneTicks.home[laneOf(ball.x)] += 1;
    v35t.laneTicks.away[laneOf(ball.x)] += 1;
    /* 공격 3분의 1에서의 레인 분포 — '공격이 한가운데로만 오는지'를 보는 지표 */
    if (progressOf('home', ball.y) > 0.62) { v35t.atkLane[laneOf(ball.x)] += 1; }
    /* v39c — 팀별 공격 3분의 1 레인: 자기 공격 방향 기준(화면 x는 그대로) */
    var as = ball.carrier ? ball.carrier.side : (play.atkSide || 'home');
    if (progressOf(as, ball.y) > 0.66) { v39t.atkLaneSide[as][laneOf(ball.x)] += 1; }
    /* v39c — 좌우 균형 EMA: 공이 오른쪽(x>50)에 있으면 +, 왼쪽이면 − */
    laneEma[as] = clamp(laneEma[as] * 0.995 + ((ball.x - 50) / 50) * 0.005, -1, 1);
  }

  /* ── v29 계측기 — 약측 폭 유지 · 사이드 전환 · 세트피스 대형 · 전술 상성 ── */
  function blankV29() {
    return {
      switchTries: 0, switchDone: 0, switchFail: 0, switches: [], lastSwitch: null,
      isoFrames: 0, isoFarSum: 0, isoFarMin: 999, isoFarMax: 0,
      sp: { corner: 0, fk: 0, near: 0, far: 0, back: 0, wall: 0, box: 0, last: null },
      matchup: { hits: [], lastKey: null, lastMin: -9, active: null },
      headerContest: 0, headerOnTarget: 0, arcCross: 0, contestLanding: null
    };
  }
  var v29t = blankV29();

  /* ── v21 계측기 — 정체 탈출 · 명확한 찬스 슈팅 · 렌더 보간 ── */
  var ownHalfT = 0;            /* 같은 팀이 자기 진영에서만 공을 돌린 시간(초) */
  var ownHalfSide = null;
  var renderAlpha = 1;         /* acc / stepDt — 60/120fps 서브프레임 보간 계수 */
  function blankV21() {
    return {
      stallWarn: 0, stallBreak: 0, stallLong: 0, forwardPass: 0,
      clearShots: 0, boxShots: 0, chancePass: 0, backPassBlocked: 0,
      frames: 0, steps: 0
    };
  }
  var v21t = blankV21();

  /* ── v48 계측기 — 박스 안 슈팅 · 치고 들어가기 · 인플레이 공중 크로스 마무리 ── */
  function blankV48() {
    return {
      penetrateTry: 0, penetrate: 0, drive: 0, boxPass: 0,
      airCross: { home: 0, away: 0 }, airWin: { home: 0, away: 0 }, airLand: { home: 0, away: 0 },
      diag: { crossBlock: 0, boxT: 0, airTry: 0, dec: 0, boxDec: 0, nearDec: 0, boxShotTry: 0 },
      finish: { header: 0, dive: 0, volley: 0, acro: 0, overhead: 0 },
      finishGoal: 0, finishShot: { home: 0, away: 0 },
      shotTry: { home: 0, away: 0 }, longKept: { home: 0, away: 0 }
    };
  }
  var v48t = blankV48();

  /* ── v49 계측기 — 세컨드볼 · 스위퍼 키퍼 · 원투 · 골키퍼 가담 · 시간 끌기 ── */
  function blankV49() {
    return {
      parry: { home: 0, away: 0 }, postReb: { home: 0, away: 0 },
      rebWin: { home: 0, away: 0 }, rebLose: { home: 0, away: 0 },
      rebShot: { home: 0, away: 0 }, rebGoal: { home: 0, away: 0 },
      rebClear: { home: 0, away: 0 }, reb: null,
      sweepTry: { home: 0, away: 0 }, sweepClear: { home: 0, away: 0 },
      sweepBeaten: { home: 0, away: 0 }, sweepDuel: 0, sweep: null, sweepEnd: {}, sweepLog: [],
      sweepWait: { home: 0, away: 0 }, oneOnOneT: -99,
      oneTwoTry: { home: 0, away: 0 }, oneTwo: { home: 0, away: 0 }, overlap: { home: 0, away: 0 },
      gkUpN: { home: 0, away: 0 }, gkUpHead: { home: 0, away: 0 }, gkUpGoal: { home: 0, away: 0 }, gkUp: null,
      waste: { home: 0, away: 0 }, cornerLanding: null, cornerBox: null,
      cool: { parry: { home: 0, away: 0 }, sweep: { home: 0, away: 0 }, giveGo: { home: 0, away: 0 }, waste: { home: 0, away: 0 } }
    };
  }
  var v49t = blankV49();

  /* ── v50 계측기 — 공 물리(프레임당 이동)·쿠션 트래핑·루즈볼 회수·스핀 ── */
  function blankV50() {
    return {
      frames: 0, jump: 0, jumpScripted: 0, maxD: 0, maxAt: null, jumps: [],
      trap: 0, trapMaxD: 0, meetPass: 0, looseRoll: 0, loosePick: 0,
      spinT: 0, spinMax: 0
    };
  }
  var v50t = blankV50();

  /* ── v53 계측기 — 자리 적성 페널티(볼 흘림·GK 실책·포지션별 패스 오차) ── */
  function blankV53() {
    return {
      spill: { home: 0, away: 0 }, gkMiss: { home: 0, away: 0 },
      tierOn: { home: 0, away: 0 }, tier: { home: [0, 0, 0, 0, 0], away: [0, 0, 0, 0, 0] },
      pass: { home: 0, away: 0 }, passBad: { home: 0, away: 0 }
    };
  }
  var v53t = blankV53();

  /* ── v54 계측기 — 박스 안 슈팅 비중·컷백·롤 특이점·레전드 필살기 ── */
  function blankV54() {
    return {
      boxShot: { home: 0, away: 0 }, shot: { home: 0, away: 0 }, boxTight: { home: 0, away: 0 },
      cutback: { home: 0, away: 0 }, cutShot: { home: 0, away: 0 }, cutRecv: { home: 0, away: 0 },
      poachRun: { home: 0, away: 0 }, poachShot: { home: 0, away: 0 },
      targetHold: { home: 0, away: 0 }, targetLay: { home: 0, away: 0 }, targetWin: { home: 0, away: 0 },
      f9Drop: { home: 0, away: 0 }, f9Burst: { home: 0, away: 0 },
      maestro: { home: 0, away: 0 }, wall: { home: 0, away: 0 }, godSave: { home: 0, away: 0 },
      roleTouch: { home: {}, away: {} },
      legend: { home: 0, away: 0 }, legendLog: [], legendCool: { home: -99, away: -99 }
    };
  }
  var v54t = blankV54();

  /* ═════════════ v58 — 골키퍼 전용 6대 능력치 계측 ═════════════
     GK 6종이 경기 판정에 정말 들어갔는지 세는 표. M.v58() 로 읽는다(하네스 전용). */
  function blankV58() {
    return {
      refN: 0, refMul: 0, posN: 0, posMul: 0,             /* 반사신경·위치선정 → xG 저감 */
      hanN: 0, hanMul: 0, hanParry: { home: 0, away: 0 },  /* 핸들링 → 쳐내기(세컨드볼) 비율 */
      aerTry: 0, aerCatch: { home: 0, away: 0 }, aerPunch: { home: 0, away: 0 },  /* 공중볼 */
      oneN: 0, oneMul: 0, oneWin: { home: 0, away: 0 },    /* 1:1 저지 */
      kckN: 0, kckMul: 0                                   /* 킥·배급 */
    };
  }
  var v58t = blankV58();

  /* v78 — 폼 계측(패스·슛에 폼 계수가 실제로 걸린 횟수와 평균 배율) */
  function blankV78() { return { passN: 0, passK: 0, shotN: 0, shotK: 0 }; }
  var v78t = blankV78();
  /* v80 — 노련한 경기 조율 계측(후반 투입 베테랑 패스 안정) */
  function blankV80() { return { vetPass: 0, vetSub: 0 }; }
  var v80t = blankV80();

  /* v50 — 공이 코드에 의해 일부러 옮겨지는 프레임 표시(킥·세트피스·골 리셋·리바운드 재배치).
     v50Watch 가 '물리만으로 튄 프레임'과 구분하는 데 쓴다. */
  var v50Why = '';
  function v50ScriptedMove(w) { ball.v50skip = simFrame; v50Why = w || 'x'; }
  function gkDiag() { return v50Why; }

  /* 전술 상황 배너 문구 */
  var SIT = {
    kickoff:   { label: '킥오프',       sub: '경기 시작',              tone: 'build' },
    build:     { label: '후방 빌드업',   sub: 'GK → CB → DM',           tone: 'build' },
    mid:       { label: '중원 전개',     sub: '패스로 간격 벌리기',      tone: 'mid' },
    wide:      { label: '측면 돌파 중',  sub: '오버래핑 · 크로스 준비',  tone: 'wide' },
    final:     { label: '슈팅 찬스!',    sub: '박스 안 1:1',            tone: 'hot' },
    counterAtk:{ label: '역습 찬스!',    sub: '빠르게 전진',            tone: 'hot' },
    counterDef:{ label: '역습 위기!',    sub: '수비 라인 즉시 복귀',     tone: 'danger' },
    corner:    { label: '코너킥',        sub: '박스로 크로스',          tone: 'set' },
    fk:        { label: '프리킥',        sub: '세트피스 기회',          tone: 'set' },
    offside:   { label: '오프사이드',     sub: '상대 간접 프리킥',       tone: 'set' },
    throw:     { label: '스로인',        sub: '터치라인에서 던집니다',   tone: 'set' },
    goalkick:  { label: '골킥',          sub: '골키퍼가 차서 재개',      tone: 'build' },
    pk:        { label: '페널티킥',       sub: '키커 vs 골키퍼',         tone: 'hot' },
    foul:      { label: '반칙',           sub: '휘슬 — 프리킥',          tone: 'danger' },
    red:       { label: '퇴장',          sub: '수적 열세',              tone: 'danger' },
    press:     { label: '전방 압박',     sub: '볼 탈취 시도',           tone: 'press' },
    save:      { label: 'GK 선방',       sub: '슛을 막아냅니다',         tone: 'save' },
    tactic:    { label: '전술 변경',     sub: '상대 감독의 지시',        tone: 'set' },
    goal:      { label: 'GOAL!',        sub: '골망을 흔듭니다',         tone: 'hot' },
    /* v91 — 실점은 'GOAL!' 대신 '실점'으로 구분(아케이드 팝업·폭죽 색과 같은 결) */
    conceded:  { label: '실점',          sub: '우리 골망이 흔들립니다',   tone: 'danger' }
  };

  /* ─────────────────────────  좌표 · 기본  ─────────────────────────
     시뮬레이션 좌표: y = 공격축(0 = 상대 골문, WORLD_H = 우리 골문), x = 폭(0 = 왼 터치라인).
     v7 화면은 가로 16:9 피치라서, 공격축을 화면 x(왼→오른쪽), 폭을 화면 y(먼쪽→가까운쪽)로 투영한다.
     → 홈팀은 화면 왼쪽 골대에서 오른쪽 골대로, 원정팀은 오른쪽에서 왼쪽으로 공격한다. */
  var PROJ = DS.Art.PROJ;  /* 먼 쪽 0.85배 ~ 가까운 쪽 1.12배 원근 스케일 포함 */
  var pitchImg = null;
  /* v10 — 몸통 제거, 원형 초상화 토큰 + 파랑/빨강 팀 링
     v14 — 원을 한 단계 더 축소(0.55 → 0.43): 잔디 공간·패스 레인이 넓게 보인다 */
  var TOKEN_R = 0.43;             /* 토큰 원 반지름 / SPR_H (지름 ≈ 0.86 × SPR_H) */
  /* v30 — 중계뷰에서 토큰 원을 13% 축소(0.87). 줌 1.15와 곱해져 화면상 얼굴 크기는
     v29와 같고, 선수 간 간격만 넓어진다. 전체뷰는 v29 크기(1.0).
     v52 — 중계뷰 줌을 1.42로 더 당기면서 토큰은 0.62로 줄였다(피치 대비 약 29% 작게).
     카메라가 가까이 들어와도 선수는 작고 잔디가 넓게 보여 '원경 중계' 느낌이 난다.
     전체뷰는 0.82(전체를 볼 때도 토큰이 크지 않게). */
  /* v70 — 초대형 중계뷰: 줌이 2.60배가 되면 같은 토큰도 화면에서 1.8배로 커진다.
     그래서 토큰 배율을 0.49 → 0.30 으로 줄여 '화면상 선수 지름 18~19px'을 유지한다
     (v69: 1.42 × 0.49 = 화면 지름 16.8px). 선수는 조막만하고 선수 사이·잔디가 넓게 보인다. */
  var TOKEN_SCALE_BROADCAST = 0.315;  /* v70: 0.49 → 0.30 · v96: 0.30 → 0.315 — 광각(2.30)만큼 얼굴을 조금 키워 화면 지름 17~18px 유지 */
  var TOKEN_SCALE_FULL = 0.66;        /* 전체뷰는 v66 그대로(줌 1.0 · 지름 15.8px) */
  function tokenScale() { return camMode === 'full' ? TOKEN_SCALE_FULL : TOKEN_SCALE_BROADCAST; }
  /* v52 — 말풍선·이름표 글자는 토큰만큼 줄이지 않는다(읽혀야 하니까).
     v70 — 줌이 커진 만큼 글자 배율도 0.84 → 0.46 으로 내려 화면상 크기를 예전처럼 유지하고,
     최소값(flooor)도 같이 낮춰 이름표가 토큰보다 거대해지지 않게 했다. */
  var TXT_SCALE_BROADCAST = 0.48;     /* v70: 0.84 → 0.46 · v96: 0.48 — 카메라 광각만큼 글자도 한 칸 키워 화면상 크기 유지 */
  var TXT_SCALE_FULL = 0.94;
  function txtScale() { return camMode === 'full' ? TXT_SCALE_FULL : TXT_SCALE_BROADCAST; }
  /* v52 — 공 반지름도 토큰에 맞춰 줄인다(공이 선수 얼굴만 해지지 않게). */
  /* v71 — 공을 조금 키우고 밝게: 2.6배 중계뷰에서 지름 5px는 '검은 점'으로 보였다.
     화면 지름 6~7px(레퍼런스 영상의 공 비율)로 올려 공이 어디 있는지 한눈에 읽히게. */
  /* v72 — 포켓리그 스토리 영상(공이 발끝에 딱 붙어 다니는 느낌)에 맞춰 축소.
     v71 2.15(선수 원의 약 55% · 화면 지름 11~12px) → 1.6(약 40% · 8~9px).
     선수 토큰(화면 18.8px)보다 확실히 작아 '큰 공을 밀고 간다'는 느낌이 사라진다. */
  function ballBaseR() { return Math.max(1.6, (W / 108) * 0.26); }    /* v72: 0.36 → 0.26 (−28%) */
  var heads = {};                 /* pic 번호 → { img, ready } — 피치 원형 토큰 초상화 */
  var headLeft = 0;               /* 아직 안 끝난 두상 로드 수 — 입장 게이트 */
  var ripples = [];               /* 액션 타격감 — 바깥으로 퍼지는 원형 파동 */
  /* ═════════ v25 — 실시간 전술카드 피치 오버레이 · 캐릭터 연출 · 킥오프 세리머니 ═════════ */
  var CARD_LIST = [];             /* data.js 12종 전술카드 (fx 1:1) */
  var CARD_BY_FX = {};            /* fx → card def */
  var cardAce = {};               /* fx → 그 카드로 지정된 에이스 선수 */
  var cardHitCount = {};          /* QA — 카드별 발동 횟수 */
  var parts = [];                 /* 통합 파티클 (먼지·불꽃·색종이·별·잔상·충격파) */
  var decals = [];                /* 지면 데칼 (슬라이딩 마크) */
  var v25t = {                    /* v25 계측기 */
    spawn: 0, peak: 0, cards: 0, overlays: 0, confetti: 0,
    dive: 0, tackle: 0, save: 0, kickSwing: 0, passWave: 0, aura: 0,
    kickoff: 0, kickoffPass: 0, chain: 0, maxParts: 0
  };
  var pressChain = { n: 0, t: 0 }; /* 압박 트리거 — 연속 압박 보장 횟수 */
  var kick = null;                 /* 킥오프 세리머니 상태 */
  var firstKickSide = 'home';      /* 전반 킥오프 팀 (후반은 반대 팀) */
  var halfNo = 1;
  var shake = { t: 0, t0: 0.3, mag: 0, rot: 0 };   /* 슛·골·선방 순간 카메라 흔들림(v91: rot=약한 화면 회전) */
  var flash = { t: 0, t0: 2.4, side: 'home', score: '0 : 0', name: '' };   /* 골 전광판 */
  var artGateOn = false;          /* 22명 초상화가 준비될 때까지 킥오프를 잠깐 미룬다 */
  var artGateT = 0;

  /* ═════════════ v63 — 사선(아이소메트릭) 경기장 · 공 추적 카메라 · 미니맵 ═════════════
     엔진(패스·슛·AI·전술·완급·헤더·컷인)은 한 줄도 건드리지 않고 **렌더 계층만** 사선 투영을 쓴다.
     월드(x = 폭 0..100, y = 공격축 0..120)를 45° 돌린 뒤 세로를 tilt(0.80)만큼 눌러
     '위에서 비스듬히 내려다본' 경기장을 만든다. 기존 그리기는 전부 scr() 을 지나므로
     토큰·공·스파크·궤적·세트피스 오버레이가 한 좌표계로 함께 따라온다.
     v63b — 세로 눌림 0.56 → 0.80: 피치 다이아몬드가 납작하게 눕지 않고 위아래로 길게 서서
     골라인 끝·코너·박스 깊이가 세로로 읽힌다(사용자 피드백 "세로가 더 길어야 할 것 같다"). */
  var ISO = {
    on: false,
    ang: Math.PI / 4,        /* 45° — 사선 대각 */
    tilt: 0.80,              /* 세로 눌림(2.5D 아이소메트릭) — v63b 0.56 → 0.80 */
    /* v113 — 전체뷰에서는 눌림을 0.58로 조금 눕혀 다이아몬드가 화면 폭을 더 쓴다.
       예전에는 세로(높이)에 맞춰 줄이다 보니 844×390에서 좌우 여백이 37%나 남았다(호진님 지적). */
    fullTilt: 0.54,
    t: 0.80,                 /* 이번 프레임에 실제로 쓰는 눌림값(뷰에 따라 tilt/fullTilt) */
    k: 4,                    /* 월드 1단위 → 화면 px (resize 때 재계산) */
    cx: 0, cy: 0,            /* 피치 중심의 화면 좌표 */
    ca: 0.7071, sa: 0.7071,
    zpx: 4,                  /* 월드 z(높이) 1단위 → 화면 px */
    extW: 1, extH: 1,        /* 사선 피치의 화면 바운딩(월드 단위) */
    fit: 0.985               /* v66: 0.96 → 0.985 — 피치가 화면 세로를 98.5%까지 쓴다(잘림 0) */
  };
  function isoCalc() {
    var ca = Math.cos(ISO.ang), sa = Math.sin(ISO.ang);
    ISO.ca = ca; ISO.sa = sa;
    ISO.t = (camMode === 'full') ? ISO.fullTilt : ISO.tilt;
    ISO.extW = WORLD_H * ca + WORLD_W * sa;
    ISO.extH = (WORLD_H * sa + WORLD_W * ca) * ISO.t;
    ISO.k = Math.min((W * 0.995) / ISO.extW, (H * ISO.fit) / ISO.extH);
    ISO.cx = W / 2;
    ISO.cy = H / 2;
    ISO.zpx = ISO.k * 1.22;
  }
  /* 월드 → 사선 화면 좌표. s(원근 크기)는 가까운 쪽(+y)일수록 조금 크다 */  /* v63 계측 — 미니맵이 실제로 그려진 프레임 수(사선 뷰에서만 증가) */
  var v63t = { mm: 0, frames: 0 };
  var qaHoleBg = false;      /* v63b QA — 스타디움 바닥을 자홍 센티넬로 칠해 '스타디움에 덮이지 않은 픽셀'을 센다 */
  function isoScreen(wx, wy) {
    var dx = wx - WORLD_W / 2, dy = wy - WORLD_H / 2;
    var u = (-dy * ISO.ca + dx * ISO.sa) * ISO.k;
    var v = (dy * ISO.sa + dx * ISO.ca) * ISO.k * ISO.t;
    var n = dy / WORLD_H;                         /* -0.5(먼쪽) ~ +0.5(가까운쪽) */
    return { x: ISO.cx + u, y: ISO.cy + v, v: clamp(0.5 + n, 0, 1), s: 1 + n * 0.16 };
  }
  /* 사선 화면 좌표 → 월드 (미니맵에 카메라 사각형을 그릴 때만 쓴다) */
  function isoUnproject(sx, sy) {
    var u = (sx - ISO.cx) / ISO.k;
    var v = (sy - ISO.cy) / (ISO.k * ISO.t);
    var dx = u * ISO.sa + v * ISO.ca;
    var dy = -u * ISO.ca + v * ISO.sa;
    return { x: dx + WORLD_W / 2, y: dy + WORLD_H / 2 };
  }

  /* 월드 좌표 → 화면 좌표 (사다리꼴 원근 투영) */
  function scr(wx, wy) {
    if (ISO.on) { return isoScreen(wx, wy); }
    var u = clamp((WORLD_H - wy) / WORLD_H, -0.03, 1.03);
    var v = clamp(wx / WORLD_W, 0, 1);
    var l = field.x + field.w * (PROJ.farL + (PROJ.nearL - PROJ.farL) * v);
    var r = field.x + field.w * (PROJ.farR + (PROJ.nearR - PROJ.farR) * v);
    var yy = field.y + field.h * (PROJ.farY + (PROJ.nearY - PROJ.farY) * (0.52 * v + 0.48 * v * v));
    return { x: l + u * (r - l), y: yy, v: v, s: PROJ.s0 + (PROJ.s1 - PROJ.s0) * v };
  }
  /* v83 — 고도 화면 배율. 포켓리그 스토리2처럼 **낮고 경쾌한 포물선**을 위해 기존 대비 0.62로 낮춘다
     (롱패스·크로스가 화면 위로 과하게 붕 뜨지 않는다). 공·그림자·잔상·조준이 모두 이 한 곳을 쓰므로
     화면에 그려지는 높이와 검증(M.ballScreen·v61Ball)이 같은 값을 본다. */
  var ZPX_K = 0.62;
  function depthPx(z) {
    var s = ISO.on ? ISO.zpx : (field.h / WORLD_H) * 1.5;
    return z * s * ZPX_K;
  }
  /* v61 — 공중볼 고도 연출 계산 한곳: 화면 그리기(draw)와 검증용 M.v61Ball()이 같은 값을 쓴다.
     · 공 반지름: 고도에 비례해 최대 +45%(원근 크기)
     · 바닥 그림자: 높을수록 넓게 퍼지고(spread↑) 옅어지며(alpha↓), 지면에 가까우면 좁고 진해진다
     · v83 — 착지 링·세로 점선(ring·band)은 더 이상 그리지 않는다. 공 본체 + 작은 타원 그림자만으로
       높이를 읽는다(포켓리그 스토리2처럼 HUD 없는 깔끔한 화면). 값은 낡은 QA 호환용으로만 남긴다. */
  function ballAirLook() {
    var zpx = depthPx(ball.z);
    var baseR = ballBaseR();
    /* v71 — 높이에 따른 분리를 더 또렷하게: 공은 조금 더 커지고(원근) 그림자는 더 넓게 퍼지며
       더 옅어진다. 땅볼(zpx≈0)은 그림자가 공 바로 아래에 작고 진하게 남는다. */
    /* v96 — 공중볼이 땅볼보다 한눈에 커 보이게 확대 상한을 조금 올리고(0.52 → 0.62),
       그림자도 더 넓게 퍼지게 했다. 아래 v96AirCue 가 바닥 고도 점선 타원을 얹는다. */
    var r = baseR * (1 + Math.min(0.62, zpx * 0.0145));
    var hiK = clamp(zpx / 16, 0, 1);
    var spread = 1 + hiK * 0.86;
    var alpha = clamp(0.47 - hiK * 0.34, 0.11, 0.48);
    return {
      z: ball.z, zpx: zpx, baseR: baseR, r: r, scale: r / baseR,
      hiK: hiK, spread: spread, alpha: alpha,
      srx: Math.max(2.2, r * 1.14 * spread), sry: Math.max(1.1, r * 0.46 * spread),
      ring: zpx > 10, band: zpx > 14
    };
  }

  /* ── 원형 토큰 초상화 (두상 PNG · 얼굴 중심 크롭) ── */
  function loadHead(p) {
    var n = (p && p.player && p.player.pic) ? p.player.pic : 1;
    var rec = heads[n];
    if (rec) { return rec; }
    rec = { img: new global.Image(), ready: false, fx: 0.5 };
    heads[n] = rec;
    headLeft++;
    rec.img.onload = function () {
      rec.ready = Math.max(rec.img.naturalWidth || 0, rec.img.width || 0) > 0;
      rec.fx = headFocusX(rec.img);
      headLeft--;
    };
    rec.img.onerror = function () { rec.ready = false; headLeft--; };
    rec.img.src = 'assets/portraits/head/p' + (n < 10 ? '0' + n : n) + '.png';
    return rec;
  }
  /* 두상 이미지의 '머리' 가로 중심을 알파로 찾는다 — 팔·몸통이 섞인 그림도 얼굴이 원 가운데 오도록.
     캔버스를 못 쓰는 환경(헤드리스 검증)에서는 0.5로 폴백한다. */
  function headFocusX(img) {
    try {
      var iw = img.naturalWidth || img.width, ih = img.naturalHeight || img.height;
      if (!iw || !ih) { return 0.5; }
      var c = global.document.createElement('canvas');
      var k = Math.min(1, 96 / iw);
      c.width = Math.max(8, Math.round(iw * k));
      c.height = Math.max(8, Math.round(ih * k));
      var g2 = c.getContext('2d');
      if (!g2) { return 0.5; }
      g2.drawImage(img, 0, 0, c.width, c.height);
      var data = g2.getImageData(0, 0, c.width, c.height).data;
      if (!data || !data.length) { return 0.5; }
      /* 위에서부터 알파가 처음 나타나는 줄 = 머리 꼭대기, 그 아래 머리카락 띠의 가로 무게중심 */
      var y, x, top = -1, sum = 0, wsum = 0, bandEnd;
      for (y = 0; y < c.height; y++) {
        for (x = 0; x < c.width; x++) {
          if (data[(y * c.width + x) * 4 + 3] > 40) { top = y; break; }
        }
        if (top >= 0) { break; }
      }
      if (top < 0) { return 0.5; }
      bandEnd = Math.min(c.height, top + Math.max(3, Math.round(c.height * 0.22)));
      for (y = top; y < bandEnd; y++) {
        for (x = 0; x < c.width; x++) {
          var a = data[(y * c.width + x) * 4 + 3];
          if (a > 40) { sum += x * a; wsum += a; }
        }
      }
      if (wsum <= 0) { return 0.5; }
      return clamp((sum / wsum) / c.width, 0.2, 0.8);
    } catch (e) { return 0.5; }
  }
  /* 액션 타격감 — 토큰 바깥으로 퍼지는 원형 파동 */
  function fxRing(p, color, size) {
    if (!p) { return; }
    ripples.push({ x: p.x, y: p.y, t: 0, t0: 0.52, color: color || '#ffffff', k: size || 1 });
    if (ripples.length > 26) { ripples.shift(); }
  }
  function fxPop(p, dur) {
    if (!p) { return; }
    p.popT = Math.max(p.popT || 0, dur || 0.3);
    p.popT0 = p.popT;
  }
  /* 카메라 흔들림 — 세기와 시간 */
  function kickCam(mag, dur, rot) {
    shake.mag = Math.max(shake.mag, mag);
    shake.t = Math.max(shake.t, dur || 0.24);
    shake.t0 = shake.t;
    if (rot) { shake.rot = 1; } else if (shake.t <= 0) { shake.rot = 0; }
  }

  /* ═════════════ v62 — 완급 조절 · 헤더 경합 타격감 ═════════════ */
  /* 배속 보정 계수: ×1이면 k 그대로, ×2는 약 0.45배, ×3도 약 0.46배로 떨어져
     고배속에서도 '불릿 타임'이 눈에 보인다. (배속 영향은 6분의 1만 남긴다) */
  function v62EffK(speed, k) { return (1 + ((speed || 1) - 1) * 0.15) * (k || 1); }

  /* 결정적 순간 슬로우 모션 — tag: 'box' | 'onone' | 'pk' | 'late' */
  function v62Slowmo(tag, sec, k) {
    if (!M.running || cutinHold > 0) { return false; }
    if (slowmo.t > 0 || v62t.slowCool > 0) { return false; }
    var t0 = sec || 0.5;
    slowmo = { t: t0, t0: t0, k: clamp(k || 0.35, 0.22, 0.6) };
    v62t.slowCool = 6.0;
    v62t.slow += 1;
    v62t.slowTag[tag || 'qa'] = (v62t.slowTag[tag || 'qa'] || 0) + 1;
    v62t.slowLast = { tag: tag || 'qa', k: slowmo.k, sec: t0, min: minute(), speed: M.speed };
    return true;
  }

  /* 헤더 공중 경합 — 두 도트가 솟구치고, 머리가 맞는 지점에 임팩트 링·스파크 + 미세한 셰이크.
     lift 값은 drawPlayer 가 hop 에 더한다(그림자는 잔디에 그대로 남는다). */
  function v62HeadClash(a, b, power) {
    if (!a) { return false; }
    var w = clamp(power || 1, 0.6, 1.7);
    setPose(a, 'jump', 0.62);
    a.v62lift = { t: 0.62, t0: 0.62, h: 1.15 * w };
    if (b) {
      setPose(b, 'jump', 0.58);
      b.v62lift = { t: 0.58, t0: 0.58, h: 0.95 * w };
    }
    var mx = b ? (a.x + b.x) / 2 : a.x, my = b ? (a.y + b.y) / 2 : a.y;
    /* 머리 높이의 임팩트 링(화면상 공중) + 잔디에 남는 충격파 링 */
    spawnPart({ kind: 'ring', x: mx, y: my, z: 1.95, size: 2.3 * w, color: '#fff2bd', a0: 0.95, t0: 0.36, front: true });
    spawnPart({ kind: 'wave', x: mx, y: my, z: 0.02, size: 2.8 * w, color: '#ffe28a', a0: 0.5, t0: 0.4, flat: 0.42 });
    fxSparks(mx, my, Math.round(8 + 4 * w), '#fff0b8', 8, 1.7);
    if (b) { kickCam(1.15 * w, 0.15 + 0.03 * w); }   /* 머리가 맞는 순간만 미세한 셰이크 */
    v62t.head += 1;
    v62t.lift += 1;
    return true;
  }

  /* ───────────── v17 방송 카메라 ─────────────
     공을 따라 부드럽게 패닝하고, 찬스(박스 진입·슈팅·코너·PK·골) 순간에는 골문 쪽으로
     1.15~1.24배 줌인했다가 상황이 끝나면 기본 프레임으로 돌아온다.
     화면 밖으로 잘리지 않도록 초점을 항상 '보이는 사각형' 안으로 클램프한다. */
  function goalMouthPt(side) {
    return scr(50, side === 'home' ? 3.5 : WORLD_H - 3.5);
  }
  function camClampToView() {
    if (!(cam.z >= CAM_Z_FULL)) { cam.z = CAM_Z_FULL; }
    var hw = W / (2 * cam.z), hh = H / (2 * cam.z);
    /* v70 — 사선 뷰 초대형 피치: 카메라는 피치 다이아몬드(관중석으로 둘러싸인 잔디)를
       벗어나지 않는다. CAM_PAN(0.62) 만큼만 다이아몬드 중심에서 벗어나므로 ⑴ 화면
       가장자리에 헛공간(관중석만 보이는 곳)이 생기지 않고 ⑵ 공은 언제나 화면 안에 남는다.
       전체뷰(1.0배)는 중앙 고정 — 예전 그대로. */
    if (ISO.on) {
      /* v84 — 골인 장면: 골문·그물 상자가 화면 안에 확실히 들어오도록만 클램프한다.
         (v70의 마름모 클램프는 '관중석만 보이는 헛공간'을 막으려고 골 코너로의 팬을 막아,
          정작 공이 골망에 꽂히는 순간 골대가 화면 위 끝에 걸쳤다. 골 연출 동안만 푼다) */
      if (ball.net && ball.kind === 'net' && ball.net.t <= 0.95 && cam.z > CAM_Z_FULL + 0.001) {
        var gTop = isoScreen(50, ball.net.side === 'home' ? -V84.netD : WORLD_H + V84.netD);
        var gBot = isoScreen(50, ball.net.side === 'home' ? 0 : WORLD_H);
        var barPx2 = goalBarWorld() * depthPx(1);
        var topY2 = Math.min(gTop.y, gBot.y) - barPx2, botY2 = Math.max(gTop.y, gBot.y);
        var mTop = 56 / cam.z, mBot = 18 / cam.z, mSide = 14 / cam.z;
        var yLo2 = botY2 - hh + mBot, yHi2 = topY2 + hh - mTop;
        cam.y = (yLo2 > yHi2) ? (topY2 + botY2) / 2 : clamp(cam.y, yLo2, yHi2);
        cam.x = clamp(cam.x, gBot.x + 10 - hw + mSide, gBot.x - 10 + hw - mSide);
        return;
      }
      if (cam.z > CAM_Z_FULL + 0.001) {
        /* v95 — 세리머니: 득점자가 코너에 모여도 화면 안에 들어오도록, 마름모 클램프 대신
           득점자를 40px 여유로 붙잡는다(관중석이 조금 보여도 환호 장면이 우선). */
        if (goalStage === 'celebrate' && cel && cel.scorer) {
          var sp2 = isoScreen(cel.scorer.x, cel.scorer.y), mg2 = 46 / cam.z;
          cam.x = clamp(cam.x, sp2.x - hw + mg2, sp2.x + hw - mg2);
          cam.y = clamp(cam.y, sp2.y - hh + mg2, sp2.y + hh - mg2);
          return;
        }
        /* v70 — 화면 창이 피치 다이아몬드(마름모) 안에 들어가는 중심 범위로 클램프.
           다이아몬드가 45°라 x·y를 따로 자르는 대신 마름모 경계(|dx|/ax + |dy|/ay ≤ 1)를 쓴다.
           이러면 화면이 거의 항상 잔디로 차고(관중석은 모서리만), 동시에 2축으로 따라간다. */
        var ex = (ISO.extW * ISO.k) / 2, ey = (ISO.extH * ISO.k) / 2;
        var ax = Math.max(6, (ex - hw) * CAM_PAN), ay = Math.max(6, (ey - hh) * CAM_PAN);
        var dx = cam.x - ISO.cx, dy = cam.y - ISO.cy;
        var t = Math.abs(dx) / ax + Math.abs(dy) / ay;
        if (t > 1) { cam.x = ISO.cx + dx / t; cam.y = ISO.cy + dy / t; }
        /* 그래도 공이 화면 밖으로 나가지 않게 최소한만 밀어 준다(코너·골라인 끝)
           v95 — 세리머니 동안만은 공(골망 속) 대신 득점자·동료가 화면에 남게 둔다. */
        if (goalStage !== 'celebrate') {
          var bp = isoScreen(ball.x, ball.y), mgn = 8;
          cam.x = clamp(cam.x, bp.x - hw + mgn, bp.x + hw - mgn);
          cam.y = clamp(cam.y, bp.y - hh + mgn, bp.y + hh - mgn);
        }
        return;
      }
      cam.x = ISO.cx; cam.y = ISO.cy;
      return;
    }
    /* v52 — 중계 뷰(기본). 세로(피치 폭)는 '잔디 구간' 안에서만 움직인다.
       1.42배로 당기면 화면 높이가 잔디보다 조금 큰 정도라, 공을 따라 위아래로 움직이면
       관중석이 화면 위쪽 절반을 덮어 버렸다. 잔디가 화면에 꽈 차도록 잠그고 가로로만 팬한다. */
    if (cam.z > CAM_Z_FULL + 0.001) {
      cam.x = clamp(cam.x, hw, W - hw);
      var band = { t: field.y + field.h * PROJ.farY - H * 0.03, b: field.y + field.h * PROJ.nearY + H * 0.03 };
      var lo = band.t + hh, hi = band.b - hh;
      cam.y = lo > hi ? (lo + hi) / 2 : clamp(cam.y, lo, hi);
    }
    cam.y = clamp(cam.y, hh, H - hh);
  }
  /* v30 — 공 추적 카메라. 화면 좌표를 Lerp(프레임당 0.08 ≈ exp(-5.0·dt))로 부드럽게 따라가고,
     찬스(박스 25m 이내·슈팅·세트피스·골)에만 1.20~1.26배로 미세 줌인한다.
     클램프로 화면 밖 빈 공간(검은 여백)은 절대 드러나지 않는다. */
  function ballChanceZoom() {
    var dGoal = Math.min(ball.y, WORLD_H - ball.y);
    if (ball.kind === 'shot' && ball.shot) { return true; }
    if (play.phase === 'goal' || play.phase === 'setpiece') { return true; }
    if (dGoal < 25) { return true; }
    if (play.stage === 'final' || play.counterT > 0) { return true; }
    return false;
  }
  function updateCamera(dt) {
    var b = scr(ball.x, ball.y);
    /* 전체뷰 — 피치 전체를 고정 프레임으로 (전술 배치 확인용) */
    if (camMode === 'full') {
      var kf = 1 - Math.exp(-Math.max(0, dt) * 6.0);
      cam.z += (CAM_Z_FULL - cam.z) * kf;
      cam.x += (W / 2 - cam.x) * kf;
      cam.y += (H / 2 - cam.y) * kf;
      camClampToView();
      return;
    }
    var fx = b.x, fy = b.y, tz = CAM_Z0, g, sh, sp;
    /* v52 — 공 진행 방향 리드. 확대 중계뷰에서는 화면이 좁아 롱패스·역습이
       프레임을 금방 벗어난다. 리드를 조금 키우되 저역통과로 부드럽게 따라가
       (역습·롱패스에 거리감·속도감) 공이 멈추면 리드도 서서히 풀린다.
       v70 — 줌이 1.8배로 커진 만큼 리드 상한을 같은 비율로 줄여, 화면상 리드가
       v69와 같아지게 했다(45px → 29px). */
    var kl = 1 - Math.exp(-Math.max(0, dt) * 3.0);
    camLead.x += (clamp((ball.vx || 0) * 1.9, -W * 0.045, W * 0.045) - camLead.x) * kl;
    camLead.y += (clamp((ball.vy || 0) * 0.55, -H * 0.022, H * 0.022) - camLead.y) * kl;
    fx += camLead.x;
    fy += camLead.y;
    /* 페널티 박스 25m 이내 · 슈팅 찬스 — 골문 쪽으로 살짝 붙으며 미세 줌인 */
    if (ballChanceZoom() && play.phase !== 'goal' && play.phase !== 'setpiece') {
      tz = CAM_Z_CHANCE;
      g = goalMouthPt(ball.y < WORLD_H / 2 ? 'home' : 'away');
      fx = g.x * 0.26 + fx * 0.74;
      fy = g.y * 0.16 + fy * 0.84;
    }
    if (play.phase === 'goal' && cel && cel.scorer) {
      /* v84 — 골인 직후(공이 그물에 꽂히고 떨어지는 동안)는 골문을 화면 가운데 두고,
         공이 잔디에 내려앉으면 세리머니(득점자)로 카메라를 넘긴다.
         (v83까지는 골과 동시에 득점자 코너로 팬해, 정작 골망에 꽂히는 장면이 화면 밖이었다) */
      var gSideV84 = (ball.net && ball.net.side) ? ball.net.side
        : (cel.scorer.side === 'home' ? 'home' : 'away');
      if (ball.kind === 'net' && ball.net && ball.net.t <= 0.95) {
        /* 골문·그물 상자를 화면 가운데보다 살짝 아래에 두어 위쪽 전광판을 피한다 */
        var gTopG = isoScreen(50, gSideV84 === 'home' ? -V84.netD : WORLD_H + V84.netD);
        var gBotG = isoScreen(50, gSideV84 === 'home' ? 0 : WORLD_H);
        var barPxG = goalBarWorld() * depthPx(1);
        var topYG = Math.min(gTopG.y, gBotG.y) - barPxG, botYG = Math.max(gTopG.y, gBotG.y);
        tz = CAM_Z_GOAL * 0.86;
        fx = gBotG.x + 8;
        fy = (topYG + botYG) / 2 - H * 0.045 / tz;
      } else {
        sp = scr(cel.scorer.x, cel.scorer.y);
        tz = CAM_Z_GOAL; fx = sp.x; fy = sp.y;
        /* v95 — 득점자와 합류한 동료가 한 프레임에 같이 들어오게 살짝 더 당긴다 */
        if (V95.on) { tz = CAM_Z_GOAL * 0.94; fy = sp.y - H * 0.03 / tz; }
      }
    } else if (play.phase === 'setpiece' && play.setpiece) {
      g = goalMouthPt(play.setpiece.side);
      if (play.setpiece.type === 'pk' || play.setpiece.type === 'corner') {
        tz = CAM_Z_PK; fx = g.x * 0.58 + b.x * 0.42; fy = g.y * 0.46 + b.y * 0.54;
      } else if (play.setpiece.type === 'fk') {
        tz = CAM_Z_FK; fx = g.x * 0.40 + b.x * 0.60; fy = g.y * 0.32 + b.y * 0.68;
      } else { tz = CAM_Z_SET; }
    } else if (ball.kind === 'shot' && ball.shot) {
      sh = ball.shot;
      g = scr(sh.tx, sh.gy);
      tz = CAM_Z_SHOT; fx = g.x * 0.60 + b.x * 0.40; fy = g.y * 0.52 + b.y * 0.48;
    } else if (play.stage === 'final') {
      g = goalMouthPt(ball.carrier ? ball.carrier.side : play.atkSide);
      tz = CAM_Z_FINAL; fx = g.x * 0.40 + b.x * 0.60; fy = g.y * 0.36 + b.y * 0.64;
    }
    var hw = W / (2 * tz), hh = H / (2 * tz);
    fx = clamp(fx, hw, W - hw); fy = clamp(fy, hh, H - hh);
    /* v52 — 화면이 좁아진 만큼 패닝을 조금 더 즉각적으로. 줌은 그대로 느리게.
       v70 — 줌이 커져 공의 화면 이동이 1.8배 빨라졌으므로 추종을 조금 더 붙인다(6.2 → 7.0). */
    var k = 1 - Math.exp(-Math.max(0, dt) * 7.0);   /* ≈ 0.11 / 프레임 */
    var kz = 1 - Math.exp(-Math.max(0, dt) * 3.4);  /* 줌은 더 느리게 */
    cam.z += (tz - cam.z) * kz;
    cam.x += (fx - cam.x) * k;
    cam.y += (fy - cam.y) * k;
    camClampToView();
  }
  function resetCamera() {
    cam.z = camMode === 'full' ? CAM_Z_FULL : CAM_Z0;
    cam.x = W / 2; cam.y = H / 2;
    camLead.x = 0; camLead.y = 0;
    camClampToView();
  }

  /* ═════════════ v91 — 골 도파민 연출 ═════════════
     호진님: "연출강화 쭉쭉 이어나가" — 844×390 · ×2/×3 배속에서도 득점이 '터진다'고 느끼게.
       ① 2단 카메라 쉐이크(강한 첫 타격 → 잔진동) + 아주 약한 화면 회전
       ② 0.05초 화이트 플래시 → 0.14초 암전 → 팀 컬러 비네트로 번지는 임팩트
       ③ 화면 중앙 GOAL!! 아케이드 팝업(광선·색수차·두꺼운 외곽선·스코어) — 실점은 '실점'
       ④ 화면 고정 폭죽 + 피치 컨페티 (우리 골은 화려하게, 실점은 색을 죽여 구분)
       ⑤ 0.05~0.075초 임팩트 정지 + 더 진한 슬로모션(배속 영향은 1/6만 남긴다)
       ⑥ 세리머니·GOAL 컷인은 실제 시간 기준 최소 1.15초 보장 — ×3에서도 묻히지 않는다
     팝업·폭죽·비네트·쉐이크 예약은 전부 realDt 로 깎여 배속과 무관하게 같은 길이로 보인다. */
  function goalTempo() {
    /* ×1 2.2초 — v95: 동료가 실제로 달려와 모이는 장면이 보이도록 1.8 → 2.2초(짧은 세리머니는 유지).
       ×2/×3 은 배속만큼 짧게 — 실제 1초 안팎으로 세리머니를 보여 준다 */
    return Math.max(2.2, 1.05 * (M.speed || 1));
  }
  function goalFireBurst(x, y, n, cols, spd, shape) {
    var i, a, s;
    for (i = 0; i < n; i++) {
      a = Math.random() * TAU;
      s = spd * (0.35 + Math.random() * 0.85);
      goalFire.push({
        x: x, y: y, vx: Math.cos(a) * s, vy: Math.sin(a) * s - spd * 0.28,
        g: 150, t: 0, t0: 0.42 + Math.random() * 0.55,
        size: 1.1 + Math.random() * 1.9, color: cols[(Math.random() * cols.length) | 0],
        shape: shape || 'dot', rot: Math.random() * TAU
      });
    }
    if (goalFire.length > 320) { goalFire.splice(0, goalFire.length - 320); }
  }

  /* 화면 폭죽 — 위쪽 하늘과 좌우에서 터진다(우리 골 5발 · 실점 2발)
     v105 — 색·모양은 V105.skins 테마를 읽는다(스킨 상점 확장 지점). */
  function goalFireworks(ours, special) {
    var sk = v105Skin();
    var cols = ours ? sk.cols
      : ['#9a5c52', '#c9b6a8', '#7a3a32'];
    var n = ours ? (special ? 7 : 5) : 2, i, x, y;
    goalFire.length = 0;
    for (i = 0; i < n; i++) {
      x = W * (0.12 + Math.random() * 0.76);
      y = H * (0.08 + Math.random() * 0.32);
      goalFireBurst(x, y, ours ? (special ? 32 : 26) : 12, cols, ours ? (special ? 165 : 140) : 90, ours ? sk.shape : 'dot');
    }
    if (ours) {
      goalFireBurst(W * 0.06, H * 0.62, 14, cols, 110, sk.shape);
      goalFireBurst(W * 0.94, H * 0.58, 14, cols, 110, sk.shape);
      if (special) { goalFireBurst(W / 2, H * 0.30, 20, cols, 190, sk.shape); }
    }
  }

  function updateGoalFire(dt) {
    var i, q;
    for (i = goalFire.length - 1; i >= 0; i--) {
      q = goalFire[i];
      q.t += dt;
      if (q.t >= q.t0) { goalFire.splice(i, 1); continue; }
      q.vy += q.g * dt;
      q.x += q.vx * dt; q.y += q.vy * dt;
      var dk = 1 - Math.min(0.85, 1.7 * dt);
      q.vx *= dk; q.vy *= dk;
    }
  }

  function drawGoalFire() {
    var i, q, t, a;
    for (i = 0; i < goalFire.length; i++) {
      q = goalFire[i];
      t = clamp(q.t / q.t0, 0, 1);
      a = (1 - t) * (0.55 + 0.45 * Math.sin(t * Math.PI * 2.2));
      if (a <= 0.02) { continue; }
      ctx.save();
      ctx.globalAlpha = a;
      ctx.fillStyle = q.color;
      if (q.shape === 'bolt') {
        /* 번개 스킨 — 짧은 지그재그 선 */
        ctx.strokeStyle = q.color;
        ctx.lineWidth = Math.max(1.1, q.size * 0.85);
        ctx.lineCap = 'round';
        ctx.save();
        ctx.translate(q.x, q.y);
        ctx.rotate(q.rot);
        var L = q.size * 3.4;
        ctx.beginPath();
        ctx.moveTo(-L * 0.5, -L * 0.18);
        ctx.lineTo(-L * 0.12, -L * 0.10);
        ctx.lineTo(-L * 0.02, L * 0.06);
        ctx.lineTo(L * 0.5, L * 0.16);
        ctx.stroke();
        ctx.restore();
      } else if (q.shape === 'spark') {
        /* 황금 불꽃 스킨 — 원 + 십자 반짝임 */
        ctx.beginPath();
        ctx.arc(q.x, q.y, q.size * (1 - t * 0.45), 0, TAU);
        ctx.fill();
        ctx.globalAlpha = a * 0.55;
        ctx.strokeStyle = q.color;
        ctx.lineWidth = Math.max(0.8, q.size * 0.5);
        ctx.beginPath();
        ctx.moveTo(q.x - q.size * 1.9, q.y); ctx.lineTo(q.x + q.size * 1.9, q.y);
        ctx.moveTo(q.x, q.y - q.size * 1.9); ctx.lineTo(q.x, q.y + q.size * 1.9);
        ctx.stroke();
      } else {
        ctx.beginPath();
        ctx.arc(q.x, q.y, q.size * (1 - t * 0.45), 0, TAU);
        ctx.fill();
      }
      /* 짧은 꼬리 — 폭죽이 '퍼지는' 느낌 */
      ctx.globalAlpha = a * 0.45;
      ctx.strokeStyle = q.color;
      ctx.lineWidth = Math.max(0.8, q.size * 0.8);
      ctx.lineCap = 'round';
      ctx.beginPath();
      ctx.moveTo(q.x, q.y);
      ctx.lineTo(q.x - q.vx * 0.022, q.y - q.vy * 0.022);
      ctx.stroke();
      ctx.restore();
    }
  }

  /* v97c — 골 연출·예약 카드를 한 번에 걷는다. 하프타임처럼 경기가 M.paused 로 멈추면
     goalCardPend(0.62초)·goalCutinPend(0.95초) 타이머가 얼어붙어, 전반 종료 직전 골의
     GOAL 카드·팝업·전광판 점멸이 후반 시작과 함께 엉뚱한 장면에서 튀어나왔다. */
  function clearGoalShow() {
    goalCutinPend = 0; goalCutinWho = null;
    goalCardPend = 0; goalCardArgs = null;
    goalPop = { t: 0, t0: 0, ours: true, word: '', score: '', name: '', kind: 'normal' };
    goalVig = { t: 0, t0: 0, ours: true, kind: 'normal' };
    goalMini = { t: 0, t0: 0, who: null, word: '', kind: 'normal', ours: true };
    goalFreeze = 0; goalShakeQ.length = 0;
    flash.t = 0;
    cutinHold = 0;
    try { hideCutin(); } catch (eC) { /* 무시 */ }
    try { hideWCut(); } catch (eW) { /* 무시 */ }
  }

  /* v105 — 특화 골 판정. 역전골(리드를 되찾은 골) · 85분+ 극장골 · 해트트릭을 구분한다.
     우선순위: 해트트릭 > 역전골 > 극장골 (가장 희귀한 장면을 보여 준다). */
  function v105GoalKind(scorer, side, mn) {
    if (side !== 'home') { return 'normal'; }
    var r = scorer ? ratingOf(scorer) : null;
    if (r && r.goals >= 3) { return 'hattrick'; }
    var diffNow = M.homeScore - M.awayScore;
    var diffBefore = (M.homeScore - 1) - M.awayScore;
    if (diffNow > 0 && diffBefore < 0) { return 'comeback'; }
    if (mn >= 85) { return 'late'; }
    return 'normal';
  }

  /* 득점 순간 한 번에 — 쉐이크·정지·슬로모션·팝업·비네트·폭죽을 건다.
     v105 — kind(역전골·극장골·해트트릭)에 따라 팝업 단어·색·비네트와 컷인이 달라진다. */
  function goalImpactFx(side, scorer, kind) {
    var ours = side === 'home';
    kind = kind || 'normal';
    var K = V105_KIND[kind] || V105_KIND.normal;
    /* ① 2단 쉐이크: 첫 타격(강) → 0.10초 뒤 잔진동(약) */
    goalShakeQ.length = 0;
    kickCam(ours ? 7.6 : 5.4, ours ? 0.20 : 0.16, true);
    goalShakeQ.push({ t: 0.10, mag: ours ? 3.6 : 2.6, dur: 0.26 });
    /* ⑤ 임팩트 정지 + 진한 슬로모션 — 배속이 높을수록 길이를 줄여 템포를 해치지 않는다 */
    var spdK = Math.sqrt(M.speed || 1);
    goalFreeze = (ours ? 0.075 : 0.05) / spdK;
    var slowDur = (ours ? 1.05 : 0.88) / spdK;
    slowmo = { t: slowDur, t0: slowDur, k: ours ? 0.24 : 0.31 };
    /* ③ 팝업 — 특화 골은 더 길고 크게 */
    var special = ours && kind !== 'normal';
    goalPop = {
      t: special ? 1.10 : (ours ? 0.86 : 0.74), t0: special ? 1.10 : (ours ? 0.86 : 0.74), ours: ours,
      word: ours ? K.word : K.word2,
      score: M.homeScore + ' : ' + M.awayScore,
      name: short(scorer.name), kind: kind
    };
    /* ② 비네트/플래시 — 골드 플래시 0.1초(특화 골은 더 길고 진하게) */
    goalVig = { t: special ? 1.10 : (ours ? 0.88 : 0.72), t0: special ? 1.10 : (ours ? 0.88 : 0.72), ours: ours, kind: kind };
    /* ④ 폭죽 — 스킨 팔레트 */
    goalFireworks(ours, special);
    goalFxN[ours ? 'ours' : 'theirs'] += 1;
    /* ⑤ 배속 미니 초상화 컷인 — ×2/×3 에서도 시뮬을 멈추지 않고 0.8초만 스쳐 간다 */
    goalMini = { t: 0, t0: V105.miniCut, who: scorer, word: ours ? K.word : '실점', kind: kind, ours: ours };
    v105t.impact += 1;
    if (special) { v105t.special[kind] = (v105t.special[kind] || 0) + 1; }
    /* ⑥ 모바일 진동 — 지원 환경에서만(아이폰 사파리 등은 조용히 건너뜀) */
    if (ours) {
      try {
        if (navigator && typeof navigator.vibrate === 'function') { navigator.vibrate(V105.vibrate); v105t.vib += 1; }
      } catch (eV) { /* 무시 */ }
    }
    /* ⑦ 사운드 3단 — 슈팅 킥(발사 때) → 그물 임팩트(netHit) → 관중 함성+금관 팡파레(여기) */
    try { SND.fanfare(ours ? 1 : 0.55, special); } catch (eS) { /* 무시 */ }
  }

  /* 골라인 통과 순간의 골드 플래시 — 임팩트 암전 → 팀 컬러 비네트. 화면 아래 HUD 는 살아 있음 */
  function drawGoalVig() {
    if (goalVig.t <= 0) { return; }
    var el = goalVig.t0 - goalVig.t, ours = !!goalVig.ours;
    var kind = goalVig.kind || 'normal';
    var special = ours && kind !== 'normal';
    var K = V105_KIND[kind] || V105_KIND.normal;
    /* v105 — 하얀 타격 → 골드 플래시 0.10초(특화 골 0.14초) */
    var flashT = special ? 0.14 : 0.10;
    var gold = Math.max(0, (special ? 0.52 : 0.40) * (1 - el / flashT));
    var dark = Math.max(0, 0.46 * (1 - el / 0.15));
    var vig = (special ? 0.78 : 0.62) * Math.pow(1 - clamp(el / goalVig.t0, 0, 1), 1.5);
    ctx.save();
    if (gold > 0.004) {
      ctx.fillStyle = 'rgba(255,214,90,' + gold.toFixed(3) + ')';
      ctx.fillRect(0, 0, W, H);
    }
    if (dark > 0.004) {
      ctx.fillStyle = 'rgba(2,10,8,' + dark.toFixed(3) + ')';
      ctx.fillRect(0, 0, W, H);
    }
    if (vig > 0.004) {
      var g = ctx.createRadialGradient(W / 2, H * 0.52, Math.min(W, H) * 0.20, W / 2, H * 0.52, Math.max(W, H) * 0.70);
      g.addColorStop(0, 'rgba(0,0,0,0)');
      g.addColorStop(0.72, ours ? 'rgba(6,32,18,0)' : 'rgba(30,8,8,0)');
      g.addColorStop(1, ours ? (K.vig + vig.toFixed(3) + ')') : ('rgba(38,8,6,' + vig.toFixed(3) + ')'));
      ctx.fillStyle = g;
      ctx.fillRect(0, 0, W, H);
    }
    /* 특화 골 — 가장자리에서 타오르는 황금 불꽃 링 */
    if (special && vig > 0.004) {
      var fl = vig * 0.85, i, a0, cx = W / 2, cy = H * 0.52;
      ctx.globalAlpha = fl;
      ctx.lineCap = 'round';
      for (i = 0; i < 26; i++) {
        a0 = (i / 26) * TAU + el * 1.4;
        var r0 = Math.max(W, H) * (0.46 + 0.03 * Math.sin(el * 9 + i));
        var r1 = r0 + 10 + 8 * Math.abs(Math.sin(el * 7 + i * 1.7));
        ctx.strokeStyle = i % 3 === 0 ? K.a : K.b;
        ctx.lineWidth = 2 + (i % 3);
        ctx.beginPath();
        ctx.moveTo(cx + Math.cos(a0) * r0, cy + Math.sin(a0) * r0 * 0.72);
        ctx.lineTo(cx + Math.cos(a0) * r1, cy + Math.sin(a0) * r1 * 0.72);
        ctx.stroke();
      }
    }
    ctx.restore();
  }

  /* 화면 중앙 GOAL!! 아케이드 팝업 — 광선·사선 판·색수차·스코어 */
  function drawGoalPop() {
    if (goalPop.t <= 0) { return; }
    var el = goalPop.t0 - goalPop.t, t0 = goalPop.t0;
    var ours = !!goalPop.ours;
    var inK = clamp(el / 0.10, 0, 1);
    var outK = clamp((t0 - el) / 0.30, 0, 1);
    var alpha = clamp(el / 0.05, 0, 1) * (0.30 + 0.70 * outK);
    var sc = 1 + (1 - inK) * 0.95 + Math.sin(inK * Math.PI) * 0.05;
    var cx = W / 2, cy = H * 0.40 - (1 - outK) * 18;
    var kind = goalPop.kind || 'normal';
    var KP = V105_KIND[kind] || V105_KIND.normal;
    var special = ours && kind !== 'normal';
    var fs = Math.round(clamp(W * (ours ? (special ? 0.074 : 0.086) : 0.060), 26, 64));
    var cA = ours ? KP.a : '#ffefea';
    var cB = ours ? KP.b : '#a0463a';
    var edge = ours ? '#2a1400' : '#200a08';
    var rimA = ours ? '#ff4d6d' : '#4d1c16';
    var rimB = ours ? '#43e6ff' : '#ff8a72';
    var i, a0, rr;

    /* 뒤 광선 — 천천히 돌며 터진다 */
    ctx.save();
    ctx.translate(cx, cy);
    ctx.globalAlpha = alpha * 0.55 * outK;
    rr = Math.max(W, H) * 0.62;
    ctx.fillStyle = ours ? 'rgba(255,208,88,0.11)' : 'rgba(150,70,58,0.10)';
    for (i = 0; i < 12; i++) {
      a0 = (i / 12) * TAU + el * 0.5;
      ctx.beginPath();
      ctx.moveTo(0, 0);
      ctx.arc(0, 0, rr, a0, a0 + 0.10);
      ctx.closePath();
      ctx.fill();
    }
    ctx.restore();

    ctx.save();
    ctx.globalAlpha = alpha;
    ctx.translate(cx, cy);
    ctx.scale(sc, sc);
    ctx.textAlign = 'center';
    ctx.textBaseline = 'middle';
    ctx.font = '900 ' + fs + 'px "Arial Black", "Malgun Gothic", system-ui, sans-serif';
    var tw = ctx.measureText(goalPop.word).width;
    /* v105 — 긴 특화 문구(👑 역전골!! · 🎩 HAT-TRICK!!)가 화면 밖으로 나가지 않게 폭을 줄인다 */
    var maxW = W * 0.90;
    if (tw + Math.max(16, fs * 0.46) * 2 > maxW) {
      fs = Math.max(18, Math.floor(fs * (maxW / (tw + Math.max(16, fs * 0.46) * 2))));
      ctx.font = '900 ' + fs + 'px "Arial Black", "Malgun Gothic", system-ui, sans-serif';
      tw = ctx.measureText(goalPop.word).width;
    }
    var padX = Math.max(16, fs * 0.46), ph = fs * 1.36, skew = fs * 0.30;

    /* 사선 판 — 아케이드 리본 */
    ctx.beginPath();
    ctx.moveTo(-tw / 2 - padX, -ph / 2);
    ctx.lineTo(tw / 2 + padX, -ph / 2);
    ctx.lineTo(tw / 2 + padX - skew, ph / 2);
    ctx.lineTo(-tw / 2 - padX - skew, ph / 2);
    ctx.closePath();
    var pg = ctx.createLinearGradient(0, -ph / 2, 0, ph / 2);
    pg.addColorStop(0, ours ? 'rgba(30,18,2,0.92)' : 'rgba(26,8,6,0.92)');
    pg.addColorStop(1, ours ? 'rgba(12,7,0,0.55)' : 'rgba(12,4,3,0.55)');
    ctx.fillStyle = pg;
    ctx.fill();
    ctx.lineWidth = Math.max(1.4, fs * 0.055);
    ctx.strokeStyle = ours ? 'rgba(255,214,112,0.75)' : 'rgba(190,110,96,0.60)';
    ctx.stroke();
    /* 위·아래 팀 컬러 띠 */
    ctx.fillStyle = ours ? 'rgba(255,196,64,0.88)' : 'rgba(140,62,50,0.82)';
    ctx.fillRect(-tw / 2 - padX + 3, -ph / 2 - Math.max(2, fs * 0.075), tw + padX * 2 - skew - 6, Math.max(2, fs * 0.075));

    /* 색수차 — 좌우로 어깃난 사본(아케이드 느낌) */
    ctx.globalAlpha = alpha * 0.55;
    ctx.fillStyle = rimA; ctx.fillText(goalPop.word, -fs * 0.075, fs * 0.045);
    ctx.fillStyle = rimB; ctx.fillText(goalPop.word, fs * 0.075, fs * 0.045);
    ctx.globalAlpha = alpha;
    /* 두꺼운 외곽선 → 그라데이션 채움 */
    ctx.lineJoin = 'round';
    ctx.lineWidth = Math.max(5, fs * 0.19);
    ctx.strokeStyle = edge;
    ctx.strokeText(goalPop.word, 0, 0);
    ctx.lineWidth = Math.max(1.4, fs * 0.05);
    ctx.strokeStyle = ours ? '#fff3c4' : '#ffc7ba';
    ctx.strokeText(goalPop.word, 0, 0);
    var tg = ctx.createLinearGradient(0, -fs * 0.55, 0, fs * 0.55);
    tg.addColorStop(0, cA);
    tg.addColorStop(0.52, cA);
    tg.addColorStop(0.53, cB);
    tg.addColorStop(1, cB);
    ctx.fillStyle = tg;
    ctx.fillText(goalPop.word, 0, 0);

    /* 스코어 · 득점자 */
    ctx.font = '900 ' + Math.round(fs * 0.36) + 'px system-ui, sans-serif';
    ctx.fillStyle = ours ? '#ffe9a8' : '#ffc9bf';
    ctx.fillText(goalPop.score + '   ·   ' + goalPop.name, 0, ph / 2 + fs * 0.40);
    ctx.restore();
  }

  /* ═════════ v105 — 배속 미니 초상화 컷인 ═════════
     ×1 에서는 피치 위 세리머니가 보이지만, ×2/×3 는 0.4초 만에 지나가 누가 넣었는지
     놓치기 쉽다. 화면 **오른쪽에서 스윽 들어와 0.8초** 머무는 작은 카드(초상화 + 이름 + 골 종류)를
     띄워, 시뮬을 멈추지 않고도 득점자 얼굴을 확인하게 한다. */
  function drawGoalMiniCut() {
    if (!goalMini.t0 || goalMini.t >= goalMini.t0) { return; }
    var t = goalMini.t, d = goalMini.t0;
    var kin = clamp(t / 0.14, 0, 1), kout = clamp((d - t) / 0.20, 0, 1);
    var ease = 1 - Math.pow(1 - kin, 3);
    var a = Math.min(1, t / 0.08) * kout;
    if (a <= 0.02) { return; }
    var ours = !!goalMini.ours;
    var K = V105_KIND[goalMini.kind] || V105_KIND.normal;
    var h = Math.round(clamp(H * 0.17, 44, 62));
    var w = Math.round(clamp(W * 0.26, 150, 220));
    /* 화면 **왼쪽 아래에서** 스윽 들어온다 — 가운데 GOAL!! 팝업·오른쪽 전술 카드와 겹치지 않는다 */
    var x = -w + (w + 10) * ease - (1 - kout) * 16;
    var y = H * 0.63 - h / 2;
    ctx.save();
    ctx.globalAlpha = a;
    /* 카드 */
    var g = ctx.createLinearGradient(x, y, x + w, y + h);
    g.addColorStop(0, ours ? 'rgba(20,44,26,0.94)' : 'rgba(40,12,10,0.94)');
    g.addColorStop(1, ours ? 'rgba(8,24,14,0.90)' : 'rgba(22,6,5,0.90)');
    roundRect(x, y, w, h, 12);
    ctx.fillStyle = g; ctx.fill();
    ctx.lineWidth = 2; ctx.strokeStyle = ours ? (V105_KIND[goalMini.kind] ? K.b : '#ffd166') : 'rgba(190,110,96,0.7)';
    ctx.stroke();
    /* 초상화 */
    var r = h - 12, cx0 = x + 6 + r / 2, cy0 = y + h / 2;
    var rec = goalMini.who ? loadHead(goalMini.who) : null;
    ctx.save();
    ctx.beginPath(); ctx.arc(cx0, cy0, r / 2, 0, TAU); ctx.closePath(); ctx.clip();
    ctx.fillStyle = 'rgba(0,0,0,0.35)'; ctx.fillRect(cx0 - r / 2, cy0 - r / 2, r, r);
    if (rec && rec.ready && rec.img) {
      var iw = rec.img.naturalWidth || rec.img.width, ih = rec.img.naturalHeight || rec.img.height;
      var s = Math.max(r / iw, r / ih), dw = iw * s, dh = ih * s;
      var fx = (rec.fx == null ? 0.5 : rec.fx);
      ctx.drawImage(rec.img, cx0 - dw * fx, cy0 - dh * 0.34, dw, dh);
    } else {
      ctx.fillStyle = 'rgba(255,255,255,.18)';
      ctx.fillRect(cx0 - r / 2, cy0 - r / 2, r, r);
    }
    ctx.restore();
    ctx.beginPath(); ctx.arc(cx0, cy0, r / 2, 0, TAU);
    ctx.lineWidth = 2; ctx.strokeStyle = ours ? 'rgba(255,214,120,0.9)' : 'rgba(190,120,100,0.8)'; ctx.stroke();
    /* 문구 */
    var tx = cx0 + r / 2 + 7;
    var availW = x + w - 8 - tx;
    ctx.textAlign = 'left'; ctx.textBaseline = 'middle';
    var fsz = Math.round(h * 0.28);
    ctx.font = '900 ' + fsz + 'px "Arial Black", "Malgun Gothic", system-ui, sans-serif';
    /* v105 — 긴 문구(🎩 HAT-TRICK!!)가 카드 밖으로 나가지 않게 폭에 맞춤 */
    var need = ctx.measureText(goalMini.word).width;
    if (need > availW && need > 1) {
      fsz = Math.max(9, Math.floor(fsz * availW / need));
      ctx.font = '900 ' + fsz + 'px "Arial Black", "Malgun Gothic", system-ui, sans-serif';
    }
    ctx.fillStyle = ours ? K.a : '#ffd8cf';
    ctx.fillText(goalMini.word, tx, y + h * 0.34);
    ctx.fillStyle = ours ? '#eaf6dd' : '#ffc9bf';
    var nsz = Math.round(h * 0.25);
    ctx.font = '800 ' + nsz + 'px system-ui, sans-serif';
    var nm = goalMini.who ? short(goalMini.who.name) : '';
    var nmTxt = nm + '  ' + (M.homeScore + ':' + M.awayScore);
    var need2 = ctx.measureText(nmTxt).width;
    if (need2 > availW && need2 > 1) {
      nsz = Math.max(8, Math.floor(nsz * availW / need2));
      ctx.font = '800 ' + nsz + 'px system-ui, sans-serif';
    }
    ctx.fillText(nmTxt, tx, y + h * 0.66);
    ctx.restore();
  }

  /* v27 — 골 세리머니가 끝나면 곧바로 킥오프로 복귀한다.
     (v17의 3초 골 리플레이/하이라이트 오버레이는 사용자 요청으로 완전히 제거했다) */
  function finishCelebration() {
    goalStage = null; cel = null;
    bannerT = 0;
    /* v30 — 세리머니 → 킥오프 사이에 짧은 암전 전환 (갑자기 끊기지 않게) */
    fadeFx = { t: 0.46, t0: 0.46 };
    var el = document.getElementById('m-banner');
    if (el) { el.classList.remove('on'); }
    resetKickoff(lastScorerSide === 'home' ? 'away' : 'home');
    acc = 0; lastT = 0;
  }

  /* ───────────── v17 관중석 (플래시 · 깃발 · 파도) ───────────── */
  function crowdUp(v) { crowd.energy = clamp(crowd.energy + v, 0, 1); }
  function spawnFlash() {
    if (crowd.flashes.length > 44) { return; }
    var top = Math.random() < 0.62;
    crowd.flashes.push({
      x: Math.random() * W,
      y: top ? 2 + Math.random() * Math.max(8, H * 0.115) : H - 2 - Math.random() * Math.max(8, H * 0.115),
      t: 0, t0: 0.30 + Math.random() * 0.34, r: 1.1 + Math.random() * 1.7
    });
  }
  function crowdTick(dt) {
    var floor = (play.stage === 'final' || ball.kind === 'shot' || play.phase === 'setpiece') ? 0.34 : 0;
    crowd.energy = Math.max(0, crowd.energy - dt * 0.32);
    if (crowd.energy < floor) { crowd.energy = Math.min(floor, crowd.energy + dt * 1.9); }
    crowd.wave += dt;
    if (crowd.energy > 0.16) {
      crowd.acc += dt * (2 + crowd.energy * 30);
      while (crowd.acc >= 1) { crowd.acc -= 1; spawnFlash(); }
    }
    var i;
    for (i = crowd.flashes.length - 1; i >= 0; i--) {
      crowd.flashes[i].t += dt;
      if (crowd.flashes[i].t >= crowd.flashes[i].t0) { crowd.flashes.splice(i, 1); }
    }
  }

  /* ═════════ v17 경기장 사운드 (Web Audio 합성) ═════════
     외부 mp3 없이 노이즈·필터·엔벨로프로 만든다. 삑삑거리는 순수 사인 대신
     대역 필터를 건 노이즈와 낮은 몸통음을 섞어 실제 경기장 울림에 가깝게 설계했다.
     모바일 자동재생 정책 때문에 AudioContext는 첫 사용자 터치(킥오프)에서 열린다. */
  var SND = (function () {
    var A = null, master = null, ready = false, muted = false;
    var ambSrc = null, ambGain = null, amb2Src = null;
    var matchOn = false;                     /* v26 — 경기 중에만 관중 앰비언스 */
    /* v26 BGM — 컷인·휘슬·골 순간에 배경음만 잠깐 낮춘다(효과음이 또렷하게) */
    function bgm(fn, a) {
      try { if (global.DS && global.DS.Bgm && global.DS.Bgm[fn]) { global.DS.Bgm[fn](a); } } catch (e) { /* 무시 */ }
    }
    var nbuf = null, lastKick = 0, lastPass = 0, lastWhistle = 0;
    try { muted = !!(global.localStorage && global.localStorage.getItem('dot-soccer-mute') === '1'); } catch (e) { muted = false; }

    function noiseBuf() {
      if (nbuf || !A) { return nbuf; }
      var n = Math.floor(A.sampleRate * 2),
        i, w, last = 0;
      nbuf = A.createBuffer(1, n, A.sampleRate);
      var d = nbuf.getChannelData(0);
      for (i = 0; i < n; i++) {
        w = Math.random() * 2 - 1;
        last = last * 0.86 + w * 0.14;          /* 한 극 저역통과 — 갈색 잡음에 가까운 관중 웅성거림 */
        d[i] = last * 2.4 + w * 0.16;
      }
      return nbuf;
    }
    function init() {
      if (A) { resume(); return A; }
      var AC = global.AudioContext || global.webkitAudioContext;
      if (!AC) { return null; }
      try { A = new AC(); } catch (e1) { A = null; return null; }
      master = A.createGain();
      master.gain.value = muted ? 0 : 0.85;
      master.connect(A.destination);
      ready = true;
      resume();
      return A;
    }
    function resume() {
      if (!A) { return; }
      if (A.state === 'suspended' && A.resume) {
        try { var pr = A.resume(); if (pr && pr['catch']) { pr['catch'](function () {}); } } catch (e) { /* 무시 */ }
      }
    }
    /* v56 — 상시 관중 함성 노이즈 제거. 호진님 "함성소리보다 BGM이 나은거 같아"
       v55까지 경기 내내 루프되던 저역 화이트노이즈(ambSrc 0.30)와 고역 쉬쉬(amb2Src 0.05)가
       BGM의 중저역을 계속 덮고 있었다. v56은 상시 루프를 **아예 만들지 않고**(ambOn 플래그만 두고),
       골 함성(cheer) · 휘슬(whistle) · 킥/패스(kick·pass) 같은 순간 효과음만 남겨 타격감을 살린다. */
    var ambOn = false;                       /* v56 — 경기 중 표시용 · 노이즈 루프는 생성하지 않는다 */
    function ambientOn() {
      if (!ready) { return; }
      ambOn = true;
      noiseBuf();                            /* 첫 휘슬·킥에서 버퍼를 만드는 지연을 미리 없앤다 */
    }
    function ambientOff() {
      ambOn = false;
      try {
        if (ambSrc) { ambSrc.stop(0); ambSrc.disconnect(); ambSrc = null; }
        if (amb2Src) { amb2Src.stop(0); amb2Src.disconnect(); amb2Src = null; }
        if (ambGain) { ambGain.disconnect(); ambGain = null; }
      } catch (e) { /* 무시 */ }
    }
    function g2(dest) { var n = A.createGain(); n.connect(dest || master); return n; }

    /* 주심 휘슬 — 두 사인 + 비브라토 + 노이즈 퍼프 */
    function whistle(kind) {
      if (!ready || muted) { return; }
      var now = A.currentTime;
      if (now - lastWhistle < 0.18) { return; }
      lastWhistle = now;
      bgm('duck', kind === 'long' ? 1700 : 750);
      var blasts = kind === 'long' ? 3 : 1;
      var dur = kind === 'long' ? 0.24 : 0.34;
      for (var n = 0; n < blasts; n++) {
        var t = now + n * (dur + 0.10);
        var out = g2(), bp = A.createBiquadFilter();
        bp.type = 'bandpass'; bp.frequency.value = 2500; bp.Q.value = 1.1;
        bp.connect(out);
        var o1 = A.createOscillator(), o2 = A.createOscillator();
        o1.type = 'sine'; o1.frequency.value = 2080;
        o2.type = 'triangle'; o2.frequency.value = 2860;
        var lfo = A.createOscillator(), lg = A.createGain();
        lfo.type = 'sine'; lfo.frequency.value = 27; lg.gain.value = 105;
        lfo.connect(lg); lg.connect(o1.frequency); lg.connect(o2.frequency);
        var ns = A.createBufferSource(); ns.buffer = noiseBuf();
        var nf = A.createBiquadFilter(); nf.type = 'bandpass'; nf.frequency.value = 3000; nf.Q.value = 0.8;
        var ng = A.createGain(); ng.gain.value = 0.10;
        ns.connect(nf); nf.connect(ng); ng.connect(out);
        out.gain.setValueAtTime(0.0001, t);
        out.gain.exponentialRampToValueAtTime(0.20, t + 0.02);
        out.gain.setValueAtTime(0.20, t + dur * 0.72);
        out.gain.exponentialRampToValueAtTime(0.0001, t + dur);
        o1.connect(bp); o2.connect(bp);
        o1.start(t); o2.start(t); lfo.start(t); ns.start(t);
        o1.stop(t + dur + 0.02); o2.stop(t + dur + 0.02); lfo.stop(t + dur + 0.02); ns.stop(t + dur + 0.02);
      }
    }
    /* 공 차기 — 낮은 몸통음 + 필터드 노이즈 (강도별) */
    function kick(strength) {
      if (!ready || muted) { return; }
      var now = A.currentTime;
      var s = clamp(strength === undefined ? 0.6 : strength, 0, 1.2);
      if (now - lastKick < 0.05) { return; }
      lastKick = now;
      var o = A.createOscillator(), g = g2();
      o.type = 'sine';
      o.frequency.setValueAtTime(118 - s * 34, now);
      o.frequency.exponentialRampToValueAtTime(58, now + 0.13);
      g.gain.setValueAtTime(0.0001, now);
      g.gain.exponentialRampToValueAtTime(0.34 + s * 0.30, now + 0.008);
      g.gain.exponentialRampToValueAtTime(0.0001, now + 0.16 + s * 0.10);
      o.connect(g); o.start(now); o.stop(now + 0.42);
      var ns = A.createBufferSource(); ns.buffer = noiseBuf();
      var nf = A.createBiquadFilter(); nf.type = 'bandpass';
      nf.frequency.value = 1150 + s * 950; nf.Q.value = 0.9;
      var ng = g2();
      ng.gain.setValueAtTime(0.0001, now);
      ng.gain.exponentialRampToValueAtTime(0.12 + s * 0.22, now + 0.004);
      ng.gain.exponentialRampToValueAtTime(0.0001, now + 0.085);
      ns.connect(nf); nf.connect(ng);
      ns.start(now); ns.stop(now + 0.13);
    }
    function pass() {
      if (!ready || muted || !A) { return; }
      var now = A.currentTime;
      if (now - lastPass < 0.10) { return; }
      lastPass = now;
      kick(0.22);
    }
    /* 골포스트·크로스바 팅 */
    function post() {
      if (!ready || muted) { return; }
      var now = A.currentTime, i, fr = [1046, 1568, 2093];
      for (i = 0; i < fr.length; i++) {
        var o = A.createOscillator(), g = g2();
        o.type = 'sine'; o.frequency.value = fr[i];
        g.gain.setValueAtTime(0.0001, now);
        g.gain.exponentialRampToValueAtTime(0.16 / (i + 1), now + 0.005);
        g.gain.exponentialRampToValueAtTime(0.0001, now + 0.55 - i * 0.12);
        o.connect(g); o.start(now); o.stop(now + 0.6);
      }
    }
    /* 관중 함성 — 대역 필터를 위로 쓸어 올리는 노이즈 */
    function cheer(level, dur) {
      if (!ready || muted) { return; }
      var now = A.currentTime;
      var s = clamp(level === undefined ? 0.6 : level, 0, 1);
      var d = dur || (0.8 + s * 1.4);
      bgm('duck', d * 1000);
      var ns = A.createBufferSource(); ns.buffer = noiseBuf();
      var bp = A.createBiquadFilter(); bp.type = 'bandpass';
      bp.frequency.setValueAtTime(380 + s * 180, now);
      bp.frequency.exponentialRampToValueAtTime(900 + s * 900, now + d * 0.55);
      bp.Q.value = 0.55;
      var g = g2();
      g.gain.setValueAtTime(0.0001, now);
      g.gain.exponentialRampToValueAtTime(0.10 + s * 0.34, now + 0.12 + s * 0.08);
      g.gain.exponentialRampToValueAtTime(0.0001, now + d);
      ns.connect(bp); bp.connect(g);
      ns.start(now); ns.stop(now + d + 0.05);
      /* 낮은 웅장한 층 */
      var ns2 = A.createBufferSource(); ns2.buffer = noiseBuf();
      var lp = A.createBiquadFilter(); lp.type = 'lowpass'; lp.frequency.value = 260;
      var g3 = g2(); g3.gain.setValueAtTime(0.0001, now);
      g3.gain.exponentialRampToValueAtTime(0.12 + s * 0.26, now + 0.14);
      g3.gain.exponentialRampToValueAtTime(0.0001, now + d * 0.95);
      ns2.connect(lp); lp.connect(g3);
      ns2.start(now, 0.3); ns2.stop(now + d + 0.05);
    }
    /* 아쉬운 탄식 — 내려가는 노이즈 + 낮은 목소리 */
    function groan() {
      if (!ready || muted) { return; }
      var now = A.currentTime;
      bgm('duck', 1100);
      var ns = A.createBufferSource(); ns.buffer = noiseBuf();
      var lp = A.createBiquadFilter(); lp.type = 'lowpass';
      lp.frequency.setValueAtTime(760, now);
      lp.frequency.exponentialRampToValueAtTime(240, now + 0.85);
      var g = g2();
      g.gain.setValueAtTime(0.0001, now);
      g.gain.exponentialRampToValueAtTime(0.20, now + 0.10);
      g.gain.exponentialRampToValueAtTime(0.0001, now + 0.95);
      ns.connect(lp); lp.connect(g);
      ns.start(now); ns.stop(now + 1.0);
      var o = A.createOscillator(), og = g2();
      o.type = 'sawtooth';
      o.frequency.setValueAtTime(168, now);
      o.frequency.exponentialRampToValueAtTime(96, now + 0.80);
      var of = A.createBiquadFilter(); of.type = 'lowpass'; of.frequency.value = 420;
      og.gain.setValueAtTime(0.0001, now);
      og.gain.exponentialRampToValueAtTime(0.055, now + 0.12);
      og.gain.exponentialRampToValueAtTime(0.0001, now + 0.90);
      o.connect(of); of.connect(og); o.start(now); o.stop(now + 0.95);
    }
    function tackle() { kick(0.34); }
    function setMuted(v) {
      muted = !!v;
      try { global.localStorage.setItem('dot-soccer-mute', muted ? '1' : '0'); } catch (e) { /* 무시 */ }
      if (master) { master.gain.value = muted ? 0 : 0.85; }
      /* v26 — 음소거 해제 시 로비에서 관중 소리가 터지지 않게, 경기 중일 때만 앰비언스를 켠다 */
      if (!muted) { init(); if (matchOn) { ambientOn(); } }
      bgm('refreshMute');
      return muted;
    }
    /* v105 — 골 팡파레: 금관 3~4음 상행 아르페지오(합성). 관중 함성(cheer) 뒤에 얹어
       '슈팅 킥 → 그물 임팩트 → 함성+팡파레' 3단 사운드를 만든다. */
    function fanfare(vol, big) {
      if (!ready || muted || !A) { return; }
      var now = A.currentTime + 0.06;
      var s = clamp(vol === undefined ? 1 : vol, 0, 1.2);
      var notes = big ? [523.25, 659.25, 783.99, 1046.5, 1318.5]
        : [523.25, 659.25, 783.99, 1046.5];
      for (var i = 0; i < notes.length; i++) {
        var t = now + i * (big ? 0.11 : 0.085);
        var o1 = A.createOscillator(), o2 = A.createOscillator();
        o1.type = 'sawtooth'; o2.type = 'sawtooth';
        o1.frequency.value = notes[i]; o2.frequency.value = notes[i] * 1.005;
        var lp = A.createBiquadFilter(); lp.type = 'lowpass';
        lp.frequency.value = 2600; lp.Q.value = 0.6;
        var gg = g2();
        var dur = big ? 0.36 : 0.28;
        gg.gain.setValueAtTime(0.0001, t);
        gg.gain.exponentialRampToValueAtTime(0.075 * s, t + 0.02);
        gg.gain.exponentialRampToValueAtTime(0.0001, t + dur);
        o1.connect(lp); o2.connect(lp); lp.connect(gg);
        o1.start(t); o2.start(t);
        o1.stop(t + dur + 0.02); o2.stop(t + dur + 0.02);
      }
    }
    /* v105 — 그물 임팩트: 낮은 '텅' + 그물이 찢어지는 노이즈 */
    function netThump(power) {
      if (!ready || muted || !A) { return; }
      var now = A.currentTime, s = clamp(power === undefined ? 0.6 : power, 0, 1.2);
      var o = A.createOscillator(), gg = g2();
      o.type = 'sine';
      o.frequency.setValueAtTime(150, now);
      o.frequency.exponentialRampToValueAtTime(48, now + 0.22);
      gg.gain.setValueAtTime(0.0001, now);
      gg.gain.exponentialRampToValueAtTime(0.26 + s * 0.30, now + 0.010);
      gg.gain.exponentialRampToValueAtTime(0.0001, now + 0.30);
      o.connect(gg); o.start(now); o.stop(now + 0.34);
      var ns = A.createBufferSource(); ns.buffer = noiseBuf();
      var bp = A.createBiquadFilter(); bp.type = 'bandpass';
      bp.frequency.value = 1600; bp.Q.value = 0.7;
      var ng = g2();
      ng.gain.setValueAtTime(0.0001, now);
      ng.gain.exponentialRampToValueAtTime(0.09 + s * 0.16, now + 0.005);
      ng.gain.exponentialRampToValueAtTime(0.0001, now + 0.18);
      ns.connect(bp); bp.connect(ng);
      ns.start(now); ns.stop(now + 0.22);
    }
    return {
      init: init, resume: resume, ambientOn: ambientOn, ambientOff: ambientOff,
      whistle: whistle, kick: kick, pass: pass, post: post, cheer: cheer, groan: groan,
      tackle: tackle, setMuted: setMuted, fanfare: fanfare, netThump: netThump,
      /* v56 — 검증용 오디오 상태(상시 앰비언스 0 확인) */
      audio: function () {
        return {
          ready: ready, muted: muted, matchOn: matchOn,
          amb: ambOn, ambSrc: !!ambSrc, amb2Src: !!amb2Src,
          ambGain: ambGain ? Math.round(ambGain.gain.value * 1000) / 1000 : 0,
          ctx: A ? A.state : 'none', master: master ? Math.round(master.gain.value * 100) / 100 : 0
        };
      },
      matchOn: function (v) { matchOn = !!v; },
      bus: function () { return (ready && A) ? { ctx: A, dest: master } : null; },
      isMuted: function () { return muted; },
      isReady: function () { return ready; }
    };
  })();

  function goalDir(side) { return side === 'home' ? -1 : 1; }        /* 공격 방향 y */
  /* v18 — 화면 좌표 헬퍼. 원정팀 슬롯은 baseX가 미러링되어 있어(원정 'LWF' = 화면 오른쪽)
     포지션 이름으로 화면 x를 지정하던 v17 코드가 원정팀만 반대편으로 꺾였다. */
  function sideX(p, x) { return p.side === 'home' ? x : WORLD_W - x; }
  function isLeftLane(p) { return p.baseX < 50; }
  function ownGoalY(side) { return side === 'home' ? WORLD_H : 0; }
  function attackGoalY(side) { return side === 'home' ? 0 : WORLD_H; }
  function progressOf(side, y) { return side === 'home' ? (WORLD_H - y) / WORLD_H : y / WORLD_H; }
  function short(n) { return n && n.length > 3 ? n.slice(1) : n; }
  /* ── 선수 모션 포즈 ── */
  function setPose(p, name, dur) {
    if (!p) { return; }
    if (p.pose === name && p.poseT > dur * 0.5) { return; }
    p.pose = name;
    p.poseT = dur;
  }
  function poseOf(p) {
    if (isGK(p) && p.diveT > 0.05) { return 'dive'; }
    if (p.poseT > 0 && p.pose) { return p.pose; }
    if (ball.carrier === p) { return p.moving ? 'dribble' : 'idle'; }
    return p.moving ? 'run' : 'idle';
  }
  function d2(a, b) { return Math.hypot(a.x - b.x, a.y - b.y); }
  function isGK(p) { return p.pos === 'GK'; }
  function groupOf(p) { return DS.posGroup(p.pos); }
  function isDefGroup(p) { return groupOf(p) === 'DF'; }
  function isMidGroup(p) { return groupOf(p) === 'MF'; }
  function isFwdGroup(p) { return groupOf(p) === 'FW'; }

  /* ─────────────────────────  v20 ② — 포지션 · 현대 롤 · 주발  ─────────────────────────
     data.js의 13개 현대 포지션 · 11종 롤 · 주발(왼발/오른발/양발)을 실제 피치 움직임으로 옮긴다.
     · 인버티드 윙어(주발이 반대 측면)는 하프스페이스로 접어 들어와 강한 발로 슈팅
     · 전통 윙어·윙백은 폭을 지키고 오버래핑 → 크로스
     · 레지스타/볼플레잉 수비수(DM)은 빌드업 때 CB 사이로 내려와 안전한 전진 패스 각
     · B2B·메짤라는 공이 최종 3분의 1에 들어오면 늦게 박스로 쇄도
     · CF(폴스나인)는 라인 사이로 내려와 연결, ST는 CB를 붙잡고 뒷공간을 노린다 */
  function footSideOf(p) {
    var f = p.foot || (p.player && p.player.foot) || '오른발';
    return f === '왼발' ? 'L' : (f === '오른발' ? 'R' : 'B');
  }
  function posSideOf(p) {
    var c = p.pos ? p.pos.charAt(0) : '';
    return c === 'L' ? 'L' : (c === 'R' ? 'R' : '');
  }
  function mroleOf(p) { return (p.player && p.player.role) || ''; }
  function isWingerPos(p) { return p.pos === 'LWF' || p.pos === 'RWF'; }
  function isWingbackPos(p) { return p.pos === 'LWB' || p.pos === 'RWB'; }
  /* 인버티드 윙어 — 롤이 '인버티드'이거나, 주발이 자기 측면의 반대 발인 윙어 */
  function isInverted(p) {
    if (!isWingerPos(p)) { return false; }
    if (mroleOf(p) === 'inverted') { return true; }
    var fs = footSideOf(p), ps = posSideOf(p);
    if (fs === 'B' || !ps) { return false; }
    return fs !== ps;
  }
  function isTraditionalWinger(p) { return isWingerPos(p) && !isInverted(p); }

  function goalkeeper(side) {
    var i;
    for (i = 0; i < players.length; i++) {
      if (players[i].side === side && isGK(players[i]) && !players[i].off) { return players[i]; }
    }
    return null;
  }
  function nearestOpponent(p, maxDist) {
    var best = null, bd = maxDist || 999, i, q, d;
    for (i = 0; i < players.length; i++) {
      q = players[i];
      if (q.side === p.side || q.off) { continue; }
      d = Math.hypot(q.x - p.x, q.y - p.y);
      if (d < bd) { bd = d; best = q; }
    }
    return { player: best, dist: bd };
  }
  function nearestToBall(side, maxD) {
    var best = null, bd = maxD || 999, i, d;
    for (i = 0; i < players.length; i++) {
      if (players[i].side !== side || players[i].off) { continue; }
      d = Math.hypot(players[i].x - ball.x, players[i].y - ball.y);
      if (d < bd) { bd = d; best = players[i]; }
    }
    return best;
  }
  /* v50 — 루즈볼을 쫓을 필드 플레이어(골키퍼 제외). 골키퍼가 최근접이면 아무도 안 뛰어가
     공이 그 자리에 굳는 일이 있어, 회수 담당은 필드 플레이어로 고른다. */
  function nearestFieldToBall(side) {
    var best = null, bd = 1e9, i, p, d;
    for (i = 0; i < players.length; i++) {
      p = players[i];
      if (p.side !== side || p.off || isGK(p)) { continue; }
      d = Math.hypot(p.x - ball.x, p.y - ball.y);
      if (d < bd) { bd = d; best = p; }
    }
    return best;
  }
  /* 화면 픽셀 기준 가장 가까운 상대 — 토큰 크기로 재야 '붙어 있다'가 맞는다 */
  function nearestOpponentPx(p, maxPx) {
    var best = null, bd = maxPx || 999, i, q, d;
    for (i = 0; i < players.length; i++) {
      q = players[i];
      if (q.side === p.side || q.off) { continue; }
      d = pxDist(q.x, q.y, p.x, p.y);
      if (d < bd) { bd = d; best = q; }
    }
    return { player: best, dist: bd };
  }
  function tacklePx() { return 2 * SPR_H * TOKEN_R * 1.30; }
  /* v50 — 공을 잡을 수 있는 '화면' 거리(토큰 지름 × 1.40). 월드 단위 hypot 은 세로가 너무 좁아
     두 선수가 공을 사이에 두고 마주 서면 둘 다 닿지 못하는 교착이 생긴다. */
  function ballReach() { return 2 * SPR_H * TOKEN_R * V50.reachK; }
  function defLineY(side) {
    var sum = 0, n = 0, i, p;
    for (i = 0; i < players.length; i++) {
      p = players[i];
      if (p.side === side && isDefGroup(p) && !p.off) { sum += p.y; n++; }
    }
    return n ? sum / n : (side === 'home' ? 100 : 20);
  }

  /* ── 전술 형태 (v10) ──
     수비 = 두 줄 수비 블록(DF·MF 간격 9~10, 폭 축소, 라인 하강)
     공격 = 라인 상승 · 풀백/윙백 오버래핑 · 2선 침투 · 침투 러닝 2명 동시 · 높은 압박
     → 같은 포메이션이라도 전술을 바꾸면 피치 위 대형이 눈에 띄게 달라진다. */
  function shapeOf(side) {
    var t = effTactic(side);
    var sh;
    if (t === 'defense') {
      sh = { name: 'defense', bank: 9.4, bankW: 0.80, width: 0.84, press: -12, runs: 1, runMin: 3.0, runMax: 5.6, fbPush: 2, secondLine: 0 };
    } else if (t === 'attack') {
      sh = { name: 'attack', bank: 16.2, bankW: 0.22, width: 1.10, press: 12, runs: 2, runMin: 1.1, runMax: 2.5, fbPush: 16, secondLine: 1 };
    } else if (t === 'allout') {
      sh = { name: 'allout', bank: 20.4, bankW: 0.14, width: 1.18, press: 22, runs: 3, runMin: 0.9, runMax: 2.1, fbPush: 24, secondLine: 1.35 };
    } else {
      sh = { name: 'balanced', bank: 12.6, bankW: 0.42, width: 1.0, press: 0, runs: 1, runMin: 2.0, runMax: 4.2, fbPush: 8, secondLine: 0.45 };
    }
    /* v97 — 대형·침투 거리도 120월드 기준값이다. 월드가 길어진 만큼 함께 옮긴다 */
    sh.bank *= PITCH_K; sh.runMin *= PITCH_K; sh.runMax *= PITCH_K; sh.fbPush *= PITCH_K;
    return v69ShapeMod(side, sh);
  }
  /* v69 ① — 수적 열세/우위가 대형 자체를 바꾼다.
     한 명이 빠지면 4-4-1 / 4-3-2 컴팩트 두 줄로 내려서고, 최전방 침투·풀백 오버래핑이 줄어든다.
     한 명이 많으면 두 줄 간격을 조금 넓혀 여유 있게 공을 돌린다. */
  function v69ShapeMod(side, sh) {
    if (!V69.on) { return sh; }
    var d = numAdvOf(side);
    if (d < 0) {
      return {
        name: 'short', bank: 8.6 * PITCH_K, bankW: 0.15, width: 0.90,
        press: -14, runs: 1, runMin: 3.4 * PITCH_K, runMax: 6.2 * PITCH_K, fbPush: 0, secondLine: 0
      };
    }
    if (d > 0) {
      return {
        name: sh.name, bank: sh.bank * 1.05, bankW: sh.bankW, width: sh.width * 1.04,
        press: sh.press + 4, runs: sh.runs, runMin: sh.runMin, runMax: sh.runMax,
        fbPush: sh.fbPush, secondLine: sh.secondLine
      };
    }
    return sh;
  }
  /* 두 줄 블록의 기준선 — 수비 라인 바로 앞에 중원 라인을 세운다 */
  function bankYOf(side, group) {
    var sh = shapeOf(side);
    var df = lineYOf(side);
    var dir = goalDir(side);            /* 공격 방향 */
    /* v14 — 감독 전술: 더블 볼란테·역습형은 두 줄 간격을 좁혀 컴팩트 블록 */
    /* v25 ② — 줄 간격을 조금 넓혀 블록이 세 줄로 또렷하게 서고, 볼 주변에 인원이 몰리는 체감을 줄인다 */
    /* v52 — 1.16 → 1.30: DF–MF–FW 세 줄 전후 간격을 넓혀 경기장 길이를 넓게 쓴다 */
    var bank = Math.max(8.2 * PITCH_K, (sh.bank + (styleOf(side).blockBank - 12.6) * PITCH_K) * 1.30);
    /* v69 ① — 수적 열세 팀은 두 줄 간격을 좁혀 4-4-1 컴팩트 블록으로 내려선다 */
    if (V69.on && numAdvOf(side) < 0) { bank *= V69.shortBankK; }
    if (group === 'MF') { return df + dir * bank; }
    if (group === 'FW') { return df + dir * (bank * 2.34 + (styleOf(side).fwStay || 0)); }
    return df;
  }

  /* ── 팀 형태: 포메이션 지표 + 전술 + 카드가 실제 라인·압박·폭을 바꾼다 ── */
  function formationOf(side) {
    return side === 'home' ? ((cfg && cfg.homeFormation) || '4-2-3-1')
      : ((cfg && cfg.awayFormation) || '4-4-2');
  }
  function metricsOf(side) {
    if (side === 'home' && homeMetrics) { return homeMetrics; }
    var f = DS.FORMATIONS[formationOf(side)];
    return (f && f.metrics) || { press: 70, line: 65, width: 70, tempo: 70 };
  }
  function buildHomeMetrics(key) {
    var f = DS.FORMATIONS[key] || DS.FORMATIONS['4-2-3-1'];
    var m = f.metrics;
    var t = DS.managerTune ? DS.managerTune(mgrFx) : { press: 0, line: 0, width: 0, tempo: 0 };
    homeMetrics = {
      press: clamp(m.press + t.press, 20, 99),
      line: clamp(m.line + t.line, 20, 99),
      width: clamp(m.width + t.width, 20, 99),
      tempo: clamp(m.tempo + t.tempo, 20, 99)
    };
    return homeMetrics;
  }
  /* ── v14 감독 전술 철학: 감독마다 피치 위 움직임이 실제로 달라진다 ── */
  function muTouchOf(side) {
    if (side === 'home') {
      return { mentality: touch.mentality, pressing: touch.pressing, line: touch.line, focus: touch.focus };
    }
    /* 원정 AI 의 지시는 경기 중 포스처다. 포메이션 문법과 대조해 fit 을 낸다. */
    var m = aiPosture === 'defense' ? 'defensive' : (aiPosture === 'attack' ? 'attacking' : (aiPosture === 'allout' ? 'allout' : 'balanced'));
    return { mentality: m, pressing: 'normal', line: 'standard', focus: 'balance' };
  }
  function muBoot() {
    muT.ready = false; muT.home = null; muT.away = null; muT.hitAt = {};
    if (!V74.on || !cfg || !DS.matchupOf) { return null; }
    var hf = formationOf('home'), af = formationOf('away');
    var mh = DS.matchupOf(hf, af), ma = DS.matchupOf(af, hf);
    var fitH = DS.tacticFit(hf, muTouchOf('home')).fit;
    var fitA = DS.tacticFit(af, muTouchOf('away')).fit;
    /* AI 감독은 자기 포메이션에 맞는 변형을 골라 데려온다 — 최소 0.75 는 갖춘 것으로 본다 */
    fitA = Math.max(0.75, fitA);
    function mk(mu, fit) {
      /* 궁합 25% 미만 = 그 포메이션 문법을 거의 안 쓴 것 → 상성 보너스 0.
         25~100% 구간에서 0~1 로 올라간다(100% = 온전한 상성 보정). */
      var fitK = Math.max(0, (fit - V74.fitFloor) / (1 - V74.fitFloor));
      var edge = mu.score * V74.K * fitK;
      if (mu.score >= 0.5 && fit >= 0.9) { edge += V74.bonus; }
      edge = Math.max(-V74.capDown, Math.min(V74.cap, edge));
      return { score: mu.score, axes: mu.axes, fit: fit, fitK: fitK,
        edge: Math.round(edge * 100) / 100, main: mu.main, my: mu.my, opp: mu.opp, label: mu.label };
    }
    muT.home = mk(mh, fitH);
    muT.away = mk(ma, fitA);
    /* AI 는 자기 포메이션을 '상대를 보고 고른' 것이 아니다 — 상성 보정을 45%만 받는다.
       그래야 플레이어가 상성을 맞췄을 때의 보상이 AI 의 우연한 유불리에 묻히지 않는다. */
    muT.away.edge = Math.round(muT.away.edge * V74.aiK * 100) / 100;
    muT.away.fitK *= V74.aiAxis;
    muT.ready = true;
    return M.matchupInfo();
  }
  function styleKeyOf(side) {
    return (side === 'home' ? (cfg && cfg.homeTacticStyle) : (cfg && cfg.awayTacticStyle)) || 'balanced';
  }
  /* ═════════ v60 — 감독 전술 3축 (수비/압박 스타일 · 주 공격 루트 · 변형 대형) ═════════
     우리 감독(cfg.homeAxes)과 상대 AI 감독(cfg.awayAxes) 모두 같은 경로로 들어온다.
     전술 철학(TACTIC_STYLES) 위에 3축을 얹은 결과를 styleOf 하나가 돌려주므로,
     라인 높이(lineYOf) · 압박 인원/반경(pressConfig) · 두 줄 블록(bankYOf) ·
     패스 선택(passBall: short/long/through/cross) · 크로스 확률 · 슈팅 성향이 전부 따라온다. */
  function axesOf(side) {
    if (!cfg) { return null; }
    return side === 'home' ? (cfg.homeAxes || null) : (cfg.awayAxes || null);
  }
  var axStyleCache = { home: null, away: null };
  function styleOf(side) {
    var base = DS.tacticStyle(styleKeyOf(side));
    var ax = axesOf(side);
    if (!ax || !DS.applyAxes) { return base; }
    var hit = axStyleCache[side];
    if (hit && hit.base === base && hit.ax === ax) { return hit.style; }
    var merged = DS.applyAxes(base, ax);
    axStyleCache[side] = { base: base, ax: ax, style: merged };
    return merged;
  }
  /* ═════════ v86 — 팀컬러 판별: 이 팀의 골킥은 '짧은 빌드업'인가 '하프라인 롱킥'인가 ═════════
     판정 근거는 새로 만든 값이 아니라, 이미 경기 엔진을 움직이고 있는 팀 정체성 그대로다.
       ① 전술 철학        styleOf(side).key            티키타카면 +3 / 직선 롱볼이면 −3
       ② 감독 3축 압박    axesOf(side).press           '점유 조르기' +2 / '직선 롱볼' −3
       ③ 패스 성향        style.shortBias·longBias     짧은 쪽·롱볼 억제에 가산
       ④ 전술 카드(덱)    cfg.deck                     후방 빌드업·티키타카·인버티드 풀백 +1 (홈만)
       ⑤ 터치라인 지시    touch / cfg.ctac             최대 압박 + 총공세, 압박 슬라이더 75+ 면 감점
     합이 V86.buildScore 이상이면 짧은 골킥, 아니면 롱 골킥. 로그를 남겨 화면·검증에서 이유를 읽는다. */
  var v86Prof = { home: null, away: null };
  function goalKickProfile(side) {
    var st = styleOf(side), ax = axesOf(side) || {};
    var score = 0, why = [], i, dk, cards = [];
    var key = st.key;
    if (key === 'tikitaka') { score += V86.wStyle; why.push('티키타카'); }
    if (ax.press === 'possession') { score += V86.wPoss; why.push('점유'); }
    if (st.shortBias >= 1.0) { score += V86.wShort; why.push('짧은패스'); }
    if (st.longBias <= -0.7) { score += V86.wNoLong; why.push('롱볼억제'); }
    if (key === 'direct' || ax.press === 'direct') { score += V86.wDirect; why.push('직선롱볼'); }
    if (st.longBias >= 1.0) { score += V86.wLong; why.push('롱볼'); }
    if (side === 'home' && cfg && cfg.deck) {
      for (i = 0; i < cfg.deck.length; i++) {
        dk = cfg.deck[i];
        if (dk === 'build' || dk === 'tikitaka' || dk === 'invert') { cards.push(dk); }
      }
      if (cards.length && st.shortBias >= V86.cardMinShort) { score += V86.wCard; why.push('카드:' + cards[0]); }
      if (touch.mentality === 'allout' && touch.pressing === 'high') { score += V86.wAllOut; why.push('총공세'); }
      if (cfg.ctac && cfg.ctac.press >= 75) { score += V86.wCtacPress; why.push('압박지시'); }
    }
    var out = {
      side: side, score: Math.round(score * 10) / 10, why: why.join(' · '),
      build: score >= V86.buildScore,
      style: key, styleName: st.name || '', press: ax.press || '', route: ax.route || '',
      shortBias: Math.round(st.shortBias * 100) / 100, longBias: Math.round(st.longBias * 100) / 100,
      cards: cards
    };
    v86Prof[side] = out;
    return out;
  }
  /* v60 — 추천 롤·전략카드 시너지: 감독 3축이 권하는 롤을 선발이 쓰면 +, 추천 카드를 덱에 넣으면 지속 +
     roleSyn[side] = 추천 롤을 쓴 선발 수 (0~11), cardSyn[key] = 추천 카드 */
  var roleSyn = { home: 0, away: 0 };
  var cardSyn = {};
  function roleSynOf(side) { return roleSyn[side] || 0; }
  function v60RoleBoot() {
    var i, p, ax, roles, n;
    roleSyn = { home: 0, away: 0 };
    for (i = 0; i < players.length; i++) {
      p = players[i];
      ax = axesOf(p.side);
      if (!ax || !ax.roles) { continue; }
      roles = ax.roles;
      var rk = mroleOf(p);
      if (rk && roles.indexOf(rk) >= 0) { roleSyn[p.side] = (roleSyn[p.side] || 0) + 1; }
    }
    cardSyn = {};
    if (cfg && cfg.deck && cfg.homeAxes && cfg.homeAxes.cards) {
      for (i = 0; i < cfg.deck.length; i++) {
        if (cfg.homeAxes.cards.indexOf(cfg.deck[i]) >= 0) { cardSyn[cfg.deck[i]] = 1; }
      }
    }
    n = 0;
    for (i in cardSyn) { if (cardSyn.hasOwnProperty(i)) { n++; } }
    v60t.roleSyn = { home: roleSyn.home, away: roleSyn.away };
    v60t.cardSyn = n;
  }
  /* v19 ② — 그 팀에 지금 적용되는 전술 버튼.
     홈은 사용자가 누르는 수비/균형/공격, 원정은 AI 감독이 경기 중에 바꾸는 포스처. */
  /* 홈팀은 터치라인 지시(성향)가 곧 전술 형태다. setTactics(수비/균형/공격)도 같은 값을 쓴다. */
  function effTactic(side) {
    return side === 'home' ? (TOUCH_SHAPE[touch.mentality] || 'balanced') : aiPosture;
  }
  function morphOf(side) {
    var f = DS.FORMATIONS[formationOf(side)];
    return (f && f.morph) || null;
  }
  function dfBaseAvg(side) {
    var sum = 0, n = 0, i, p;
    for (i = 0; i < players.length; i++) {
      p = players[i];
      if (p.side === side && isDefGroup(p) && !p.off) { sum += p.baseY; n++; }
    }
    return n ? sum / n : (side === 'home' ? 100 : 20);
  }
  /* 그 팀 수비 라인의 월드 y — 포메이션 line 지표 · 전술 · 카드에 따라 달라진다
     v25c (M3) — noTrap을 주면 오프사이드 트랩의 +6을 빼고 계산한다(공격 대형 계산용). */
  function lineYOf(side, noTrap) {
    var m = metricsOf(side);
    var stl = styleOf(side);
    var depth = 12 + m.line * 0.44 + stl.line;
    var t = effTactic(side);
    if (t === 'attack') { depth += 10; }
    else if (t === 'allout') { depth += 17; }
    else if (t === 'defense') { depth -= 12; }
    /* v20 ① — 수비 라인 지시(내리기/표준/올리기)는 홈팀 라인·블록 높이를 직접 민다 */
    if (side === 'home') { depth += TOUCH_LINE[touch.line] || 0; }
    /* v38 — 유저 커스텀 수비 라인 지시(±7) */
    if (side === 'home') { depth += ctacLine(); }
    if (side === 'home' && buffOf('offside') > 0 && !noTrap) { depth += 10; }
    if (side === 'home' && buffOf('press') > 0) { depth += 8; }
    if (side === 'home' && buffOf('counter') > 0) { depth += 5; }
    if (side === 'home' && buffOf('def') > 0) { depth -= 8; }
    if (play.counterT > 0 && play.counterSide !== side) { depth -= 6; }
    if (play.recoverT > 0 && play.recoverSide === side) { depth -= 4; }
    /* v69 ① — 퇴장으로 한 명이 빠지면 남은 선수가 뒤를 메우느라 라인을 조금 내린다 */
    if (V69.on && numAdvOf(side) < 0) { depth -= V69.shortLineDrop; }
    /* v67 ① — 수비라인이 하프라인(60)까지 올라오지 않게 깊이 상한을 전술별로 잡는다.
       호진님(90+1' 속초전): "밑에 수비라인이 하프라인까지 올라옴" — 총공세·압박 카드·
       라인 올리기·트랩이 겹쳐도 최후방은 하프라인 앞에서 멈춘다. */
    var lineCap = t === 'allout' ? V67.lineCapAllout : (t === 'attack' ? V67.lineCapAtk : V67.lineCap);
    depth = clamp(depth, 5, lineCap);
    return ownGoalY(side) + (side === 'home' ? -depth : depth);
  }
  function blockShift(side) { return lineYOf(side) - dfBaseAvg(side); }
  function anchorOf(p) {
    var w = isDefGroup(p) ? 1 : (isMidGroup(p) ? 0.86 : 0.72);
    var ax = p.baseX;
    /* v25c (M3) — 오프사이드 트랩은 '수비 라인'을 올리는 카드다.
       최전방(그리고 우리가 공을 가진 순간의 중원)까지 같이 밀면, 상대 수비 라인을
       이미 넘어선 자리에서 패스를 받아 우리 팀 오프사이드가 3~4배로 늘었다. */
    var noTrap = false;
    if (p.side === 'home' && buffOf('offside') > 0) {
      if (!isDefGroup(p) && !isMidGroup(p)) { noTrap = true; }
      else if (isMidGroup(p) && ball.carrier && ball.carrier.side === 'home') { noTrap = true; }
    }
    var ay = p.baseY + (lineYOf(p.side, noTrap) - dfBaseAvg(p.side)) * w;
    /* v14 변칙 포메이션 — 공격 중에는 기본 대형 자체가 변한다 */
    var mo = morphOf(p.side);
    if (mo && ball.carrier && ball.carrier.side === p.side) {
      var dirM = goalDir(p.side);
      if (mo.boxMid > 0 && p.pos === 'DM') {
        ax = 50 + (ax - 50) * (1 - 0.55 * mo.boxMid);
        ay -= dirM * 4.5 * mo.boxMid;
      }
      if (mo.wbUp > 0 && (p.pos === 'LWB' || p.pos === 'RWB')) {
        ay -= dirM * 10 * mo.wbUp;
      }
      if (mo.wingHigh > 0 && (p.pos === 'LWF' || p.pos === 'RWF')) {
        ay -= dirM * 4;
      }
      if (mo.fbIn > 0 && (p.pos === 'LB' || p.pos === 'RB')) {
        ax = 50 + (ax - 50) * (1 - 0.28 * mo.fbIn);
      }
    }
    return { x: ax, y: ay };
  }
  /* 압박 인원 · 반경 — press 지표와 게겐프레싱 카드로 확대 */
  function pressConfig(side) {
    var m = metricsOf(side);
    var stl = styleOf(side);
    var press = m.press + stl.press;
    press += shapeOf(side).press;
    /* v74 — 두 줄 블록 상성: 상대 빌드업 길목을 잠그면 첫 압박이 한 발 빨라진다 */
    press += V74.blockPress * muAxis(side, 'block');
    /* v38 — 라커룸 성향: 헌신형이 많을수록, 같은 성향 시너지가 켜질수록 압박이 세진다 */
    press += ((lockCount[side] || {}).dev || 0) * 1.4 + synOf(side, 'dev') * 100;
    if (side === 'home') {
      if (buffOf('press') > 0) { press += V45.pressRad; }
      /* v39 카드 — 하이프레스 역습은 압박 인원·반경을 넓히고, 인버티드 풀백은 중원 수를 더한다.
         파이브백 잠그기는 전방 압박을 줄이고 블록을 내린다. (v45에서 보정 폭 확대) */
      if (buffOf('counter') > 0) { press += 24; }
      if (buffOf('invert') > 0) { press += 10; }
      if (buffOf('parkbus') > 0) { press -= 12; }
      /* v39 — 전력차: 강팀은 압박 인원·반경이 넓다 */
      press += gapOf('home') * 0.45;
      press += mfx('press') * 1.2;
      /* v20 ① — 압박 강도 지시: 트리거 반경과 붙는 인원이 함께 달라진다 */
      press += TOUCH_PRESSURE[touch.pressing] || 0;
      /* v38 — 유저가 고른 커스텀 압박 지시 */
      press += ctacPress();
      /* v40 — 하프타임 '전술 다그치기': 후반 45~65분은 한 발 더 나가서 붙는다 */
      (function () { var e = talkEng(); if (e && e.press && talkWin(e)) { press += e.press; } })();
      /* v42 — 감독 스킬 [압박 트리거] · 주장의 품격 */
      press += (v42cfg.mgrPress || 0) + v42t.captainPress;
      /* v107 — 스페셜 비서 메인 [압박·활동량] : 지정 포메이션의 해당 포지션만 */
      if (v107cfg.secMain && v107cfg.secMain.stat === 'press') { press += (v107cfg.secMain.lvl || 0) * 2; }
    } else if (side === 'away') {
      /* v42 — 챌린지 타워 [상대 압박 극대화] */
      if (v42cfg.rule && v42cfg.rule.awayPress) { press += v42cfg.rule.awayPress; }
    }
    /* v18 ② — 존 디펜스: 공 소유자에게 붙는 인원은 최대 2명(압박 1 + 커버 1).
       v20 — 홈이 '총공세 + 전방 압박'을 직접 지시했을 때만 3명까지 허용한다. */
    var n = press >= 62 ? 2 : 1;
    if (side === 'home' && touch.mentality === 'allout' && touch.pressing === 'high') { n = 3; }
    /* v45 — 압박·역습 카드가 켜지면 공을 잃는 순간 2~3명이 즉시 달라붙는다 */
    if (side === 'home' && (buffOf('press') > 0 || buffOf('counter') > 0)) { n = Math.max(n, 3); }
    /* v69 ① — 수적 열세면 압박 지표·인원을 줄인다(한 명이 더 뛰어 메워야 하므로 압박을 아킨다).
       수적 우위면 한 발 더 나가 붙는다. */
    if (V69.on) {
      var dNum = numAdvOf(side);
      if (dNum < 0) {
        press += V69.shortPress;
        n = Math.min(n, V69.shortPressN);
      } else if (dNum > 0) {
        press += V69.advPress;
        n = Math.max(n, 2);          /* 한 명이 많으면 여유 선수가 커버에 붙는다 */
      }
    }
    var radK = (side === 'home' && buffOf('press') > 0) ? (V67.pressRadiusK + 0.02) : V67.pressRadiusK;
    return { n: Math.min(3, n), radius: (V67.pressRadius0 + press * radK) * PITCH_K, press: press };
  }

  /* ─────────────────────────  포지션 구역 · 생성  ───────────────────────── */
  function zoneFor(pos, by, side) {
    var d = side === 'home' ? -1 : 1;
    var fwd = 8, back = 8, xl = 6, xr = 94;
    if (pos === 'GK') { fwd = 5; back = 2; xl = 38; xr = 62; }
    else if (pos === 'CB') { fwd = 11; back = 8; xl = 12; xr = 88; }
    else if (pos === 'LB') { fwd = 17; back = 9; xl = 2; xr = 46; }
    else if (pos === 'RB') { fwd = 17; back = 9; xl = 54; xr = 98; }
    else if (pos === 'LWB') { fwd = 27; back = 12; xl = 2; xr = 40; }
    else if (pos === 'RWB') { fwd = 27; back = 12; xl = 60; xr = 98; }
    else if (pos === 'DM') { fwd = 15; back = 10; xl = 22; xr = 78; }
    else if (pos === 'CM') { fwd = 19; back = 13; xl = 10; xr = 90; }
    else if (pos === 'AM') { fwd = 21; back = 14; xl = 14; xr = 86; }
    else if (pos === 'LWF') { fwd = 23; back = 10; xl = 2; xr = 42; }
    else if (pos === 'RWF') { fwd = 23; back = 10; xl = 58; xr = 98; }
    else { fwd = 21; back = 11; xl = 24; xr = 76; }
    var yMin = d < 0 ? by - fwd : by - back;
    var yMax = d < 0 ? by + back : by + fwd;
    /* v18 — 존의 좌우 범위도 원정팀은 미러링한다 (원정 풀백이 중앙으로 찌그러지던 버그) */
    if (side === 'away') { var xsw = xl; xl = WORLD_W - xr; xr = WORLD_W - xsw; }
    return {
      yMin: clamp(yMin, 3, WORLD_H - 3), yMax: clamp(yMax, 3, WORLD_H - 3),
      xMin: xl, xMax: xr, fwd: fwd, back: back, dir: d
    };
  }

  /* v16 — 기본 위치(포메이션 슬롯)가 미러링으로 겹치면 두 선수가 영원히 한 점에서 싸운다.
     킥오프 직전에 기본 좌표만 한 번 떼어 놓도로 민다 (경기 중 위치는 그대로 둔다). */
  function relaxBases() {
    var i, j, a, b, dx, dy, rt, sx, sy, dpx, minPx, push, ux, uy, sa, sb, pass;
    for (pass = 0; pass < 6; pass++) {
      for (i = 0; i < players.length; i++) {
        a = players[i];
        for (j = i + 1; j < players.length; j++) {
          b = players[j];
          dx = b.baseX - a.baseX; dy = b.baseY - a.baseY;
          rt = sepRates(clamp((a.baseX + b.baseX) / 2 / WORLD_W, 0, 1));
          sx = -dy * rt.ky; sy = dx * rt.kx;
          dpx = Math.hypot(sx, sy);
          sa = PROJ.s0 + (PROJ.s1 - PROJ.s0) * clamp(a.baseX / WORLD_W, 0, 1);
          sb = PROJ.s0 + (PROJ.s1 - PROJ.s0) * clamp(b.baseX / WORLD_W, 0, 1);
          minPx = 2 * SPR_H * TOKEN_R * (sa + sb) / 2 * SEP_K;
          if (dpx < 0.0001) {
            dx = 0.45 * (i % 2 ? 1 : -1); dy = 0.7 * (j % 2 ? 1 : -1);
            sx = -dy * rt.ky; sy = dx * rt.kx; dpx = Math.hypot(sx, sy);
          }
          if (dpx < minPx) {
            push = (minPx - dpx) * 0.5;
            ux = sx / dpx; uy = sy / dpx;
            a.baseX = clamp(a.baseX - (uy * push) / rt.kx, 3, WORLD_W - 3);
            a.baseY = clamp(a.baseY + (ux * push) / rt.ky, 3, WORLD_H - 3);
            b.baseX = clamp(b.baseX + (uy * push) / rt.kx, 3, WORLD_W - 3);
            b.baseY = clamp(b.baseY - (ux * push) / rt.ky, 3, WORLD_H - 3);
          }
        }
      }
    }
    for (i = 0; i < players.length; i++) {
      players[i].homeX = players[i].baseX;
      players[i].homeY = players[i].baseY;
    }
  }

  function mkPlayer(side, player, kit, role, pos, x, y) {
    var bx = side === 'home' ? x : 100 - x;
    var by = side === 'home' ? y * (WORLD_H / 100) : WORLD_H - y * (WORLD_H / 100);
    /* v53 — 자리 적성 페널티(주 포지션 0 · 인접 · 비적성 · 완전 딴 자리)를 경기 내내 들고 다닌다 */
    var ap = (DS.aptPenalty ? DS.aptPenalty(player, pos) : { tier: 0, err: 1, acc: 0, spill: 0, def: 1, xg: 1, saveMiss: 0, label: '주 포지션', apt: 9, same: true });
    var out = {
      side: side, player: player, kit: kit, role: role, pos: pos, aptPen: ap,
      baseX: bx, baseY: by, x: bx, y: by, px: bx, py: by, tx: bx, ty: by,
      vx: 0, vy: 0, phase: Math.random() * 4, frame: 0,
      pose: null, poseT: 0, lean: 0, speed: 0,
      facing: side === 'home' ? 1 : -1, diveT: 0, diveDir: 1, stun: 0,
      goals: 0, assists: 0, yellows: 0, name: player.name, off: false,
      moving: false, glow: 0, skillT: 0, bubble: null, throughRun: null,
      popT: 0, popT0: 0.3,
      support: null, runTo: null, runT: 0, supportT: 0,
      mark: null, zone: zoneFor(pos, by, side), homeX: bx, homeY: by,
      boxSlot: null, stam: 100, kind: 'keep',
      foot: (DS.ensureFoot ? DS.ensureFoot(player) : '오른발'),
      mrole: (player && player.role) || '',
      subbedIn: null,
      /* v98 ⑦ — 포지션별 평점 기여 계수(선방·태클·차단·블록·클리어·키패스·패스·경합) */
      rt: { sv: 0, tk: 0, int: 0, blk: 0, clr: 0, kp: 0, pc: 0, dw: 0 },
      /* v78 — 선수 기복(폼) 계수. 우리 팀(home)만 실제 폼을 쓰고, 폼 데이터가 없는
         상대 AI·옛 세이브는 1.0 이라 지금 밸런스가 그대로 유지된다. */
      formK: (side === 'home' && DS.formK) ? DS.formK(player) : 1
    };
    /* v61 — 멀티 롤: 주 포지션 밖에 섰을 때의 자리 적성 페널티를 vers 만큼 되돌린다.
       (패스 오차·슛 정확도·수비·볼 흘림·슛 질이 모두 같은 비율로 완화된다) */
    var vpb = pbOf(out);
    if (vpb.vers > 0 && ap && ap.tier > 0) {
      var vk = 1 - clamp(vpb.vers, 0, 0.9);
      out.aptPen = {
        tier: ap.tier, apt: ap.apt, same: ap.same, label: ap.label, versed: true,
        err: 1 + (ap.err - 1) * vk, acc: (ap.acc || 0) * vk, spill: (ap.spill || 0) * vk,
        def: 1 + (ap.def - 1) * vk, xg: 1 + (ap.xg - 1) * vk, saveMiss: (ap.saveMiss || 0) * vk
      };
    }
    return out;
  }

  function makeHomePlayers(lineup) {
    var out = [], i;
    /* v106 — 개인 체력: 선수의 세이브 체력(p.cond)을 경기 시작 체력으로 이어받는다.
       100 을 그대로 쓰면 로테이션·휴식이 경기 안에서 아무 의미가 없고, cond 를 그대로 쓰면
       체력 30 선수가 20분 만에 쓰러진다. 그래서 45 + cond×0.55 (30→61.5 · 70→83.5 · 100→100)로
       완만하게 옮기고, [라커룸 스피커] 감독 스킬(v42.startCond)은 그 위에 더한다. */
    var sc = (v42cfg && typeof v42cfg.startCond === 'number') ? v42cfg.startCond : 0;
    for (i = 0; i < lineup.length; i++) {
      var s = lineup[i];
      var q = mkPlayer('home', s.player, cfg.homeKit, s.role, s.pos, s.x, s.y);
      var c0 = (s.player && typeof s.player.cond === 'number' && isFinite(s.player.cond)) ? s.player.cond : 100;
      q.stam = clamp(Math.round(45 + c0 * 0.55) + sc, 40, 100);
      q.cond0 = c0;
      out.push(q);
    }
    return out;
  }
  function makeAwayPlayers(list, formationKey) {
    var f = DS.FORMATIONS[formationKey] || DS.FORMATIONS['4-4-2'];
    var slots = f.slots, out = [], i, s;
    for (i = 0; i < list.length; i++) {
      s = slots[i] || { role: 'ST', pos: 'ST', x: 50, y: 40 };
      out.push(mkPlayer('away', list[i], cfg.awayKit, s.role, s.pos, s.x, s.y));
    }
    return out;
  }

  function initRatings() {
    ratings = [];
    var i;
    for (i = 0; i < players.length; i++) {
      if (players[i].side !== 'home') { continue; }
      ratings.push({
        id: players[i].player.id, name: players[i].name, role: players[i].role,
        pos: players[i].pos, goals: 0, assists: 0, rating: 6.0, mvp: false
      });
    }
  }
  function ratingOf(p) {
    var i;
    for (i = 0; i < ratings.length; i++) { if (ratings[i].id === p.player.id) { return ratings[i]; } }
    return null;
  }
  function addRating(p, delta) {
    var r = ratingOf(p);
    if (r) { r.rating = clamp(r.rating + delta, 3.5, 10); }
  }
  /* v90 [B-02][B-05] — 결과서 방어 코드의 재료(순수 함수). NaN·0 나눗셈이 화면까지 새지 않게 한다. */
  function safeNum(v, d) { return (typeof v === 'number' && isFinite(v)) ? v : d; }
  function safeXg(v) { var x = safeNum(v, 0); return Math.round(clamp(x, 0, 99) * 10) / 10; }
  function possPct(h, a) {
    var x = safeNum(h, 0), y = safeNum(a, 0), t = x + y;
    if (!(t > 0)) { return 50; }
    return clamp(Math.round(x / t * 100), 0, 100);
  }
  /* v90 [B-05] — 90분에 뭉개지던 추가시간 득점 분. HUD(clockLabel)와 같은 90+N 표기를 쓴다.
     하프타임·종료 판정은 simTime 으로 하므로 이 상한이 경기 길이를 바꾸지 않는다. */
  function matchMinuteOf(t, addedSec) {
    var m = Math.floor(safeNum(t, 0) / MATCH_SECONDS * 90);
    if (!isFinite(m) || m < 0) { m = 0; }
    var cap = 90 + Math.max(0, safeNum(addedSec, 0));
    return Math.min(cap, m);
  }
  function minute() { return matchMinuteOf(simTime, addedTime.second); }

  /* ─────────────────────────  모멘텀 · 카드  ───────────────────────── */
  function charge(v) {
    momentum = clamp(momentum + v, 0, 100);
    hudDirty = true;
  }
  function buffOf(fx) { return buffs[fx] || 0; }
  /* 감독 특기 수치 (없으면 0) */
  function mfx(k) { return mgrFx[k] || 0; }
  function anyAtkBuff() {
    return buffOf('atk') > 0 || buffOf('through') > 0 || buffOf('tiki') > 0 || buffOf('longshot') > 0 ||
      buffOf('false9') > 0 || buffOf('target') > 0 || buffOf('counter') > 0;
  }

  function setupDeck(deck) {
    hand = [];
    drawQueue = [];
    buffs = {};
    momentum = 0;
    cardUses = 0;
    var list = (deck && deck.length ? deck : DS.DEFAULT_DECK).slice();
    list = U.shuffle(list);
    var i;
    for (i = 0; i < list.length; i++) {
      if (i < HAND_SIZE) { hand.push({ key: list[i], readyAt: 0 }); }
      else { drawQueue.push(list[i]); }
    }
    while (hand.length < HAND_SIZE && drawQueue.length) { hand.push({ key: drawQueue.shift(), readyAt: 0 }); }
  }

  /* v44 — 미션 진행도. 기존 계측기(코너·유효슈팅·사이드 전환·실점 시각)를 그대로 읽는다. */
  function missionValue(key, onT) {
    if (!mission) { return 0; }
    if (key === 'corner3') { return missionT.cornerFirst; }
    if (key === 'switch6') { return missionT.switch; }
    if (key === 'sot4') { return onT ? onT[0] : 0; }
    if (key === 'clean60') {
      var mn = minute(), i2, awayBefore = 0;
      for (i2 = 0; i2 < goals.length; i2++) {
        if (goals[i2].side !== 'home' && goals[i2].min <= 60) { awayBefore += 1; }
      }
      if (mn >= 60 && awayBefore === 0) { return 1; }
      return 0;
    }
    return 0;
  }
  function missionState(onT) {
    if (!mission) { return null; }
    var onTarget = onT;
    if (!onTarget) {
      onTarget = [0, 0];
      for (var i2 = 0; i2 < shotLog.length; i2++) {
        if (shotLog[i2].onTarget) { onTarget[shotLog[i2].side === 'home' ? 0 : 1] += 1; }
      }
    }
    var v = missionValue(mission.key, onTarget);
    /* 60분 무실점은 그 전에 실점하면 실패 — 진행도만 0으로 두고 실패 표시를 따로 한다 */
    var failed = false;
    if (mission.key === 'clean60') {
      for (var i3 = 0; i3 < goals.length; i3++) {
        if (goals[i3].side !== 'home' && goals[i3].min <= 60) { failed = true; }
      }
    }
    if (!mission.done && v >= mission.target) {
      mission.done = true;
      mission.doneMin = Math.min(90, Math.floor(simTime / MATCH_SECONDS * 90));
      charge(25);
      say('🎯 미션 달성! ' + mission.label + ' — 모멘텀 +25 · 경기 후 재료 지급', 'tactic');
      banner('미션', '🎯 ' + mission.label + ' 완료 · 모멘텀 +25', 'missionnote');
      SND.cheer(0.5, 1.2);
    }
    return {
      key: mission.key, label: mission.label, hint: mission.hint, target: mission.target,
      value: Math.min(v, mission.target), done: !!mission.done, doneMin: mission.doneMin,
      failed: failed, reward: mission.reward
    };
  }
  function hudState() {
    var out = {
      momentum: Math.round(momentum), hand: [], buffs: [], uses: cardUses,
      usesLeft: Math.max(0, CARD_LIMIT - cardUses), limit: CARD_LIMIT
    };
    /* v9 — 실시간 미니 스탯 (점유율 · 슈팅 · 지친 선수) */
    var totP = possession.home + possession.away;
    var hPos = Math.round(possession.home / Math.max(0.001, totP) * 100);
    out.minute = minute();
    out.score = [M.homeScore, M.awayScore];
    out.poss = [hPos, 100 - hPos];
    out.shots = [goalStats.homeShots, goalStats.awayShots];
    /* v21 ④ — xG · 유효슈팅 · 라이브 평점 */
    out.xg = [Math.round(homeXg * 10) / 10, Math.round(awayXg * 10) / 10];
    var onT = [0, 0], sj;
    for (sj = 0; sj < shotLog.length; sj++) {
      if (shotLog[sj].onTarget) { onT[shotLog[sj].side === 'home' ? 0 : 1] += 1; }
    }
    out.onTarget = onT;
    out.mission = missionState(onT);
    out.handicap = v42cfg.handicap || 0;
    out.rival = !!v44cfg.rival;
    var rts = [], ri;
    for (ri = 0; ri < ratings.length; ri++) {
      var rr0 = ratings[ri];
      if (rr0.subbedOut) { continue; }
      rts.push({ name: short(rr0.name), pos: rr0.pos, rating: rr0.rating });
    }
    rts.sort(function (a, b) { return b.rating - a.rating; });
    out.ratings = { top: rts.slice(0, 2), low: rts.slice(-2).reverse() };
    out.tired = [];
    var j, q;
    for (j = 0; j < players.length; j++) {
      q = players[j];
      if (q.side !== 'home' || q.off) { continue; }
      if (q.stam <= 40) {
        out.tired.push({ name: short(q.name), pos: q.pos, stam: Math.round(q.stam) });
      }
    }
    out.tired.sort(function (a, b) { return a.stam - b.stam; });
    /* v21b ③ — 선발 11인 실시간 체력·평점 (높은 화면의 피치 아래 미니 바) */
    out.pitch = [];
    for (j = 0; j < players.length; j++) {
      q = players[j];
      if (q.side !== 'home' || q.off) { continue; }
      var rq = ratingOf(q);
      out.pitch.push({
        name: short(q.name), pos: q.pos, stam: Math.round(q.stam),
        rating: rq ? Math.round(rq.rating * 10) / 10 : 6.0,
        face: DS.Art.headSrc(q.player)
      });
    }
    var i, def;
    for (i = 0; i < hand.length; i++) {
      def = DS.cardOf(hand[i].key);
      if (!def) { continue; }
      var ace = aceFor(def.fx);
      out.hand.push({
        key: def.key, name: def.name, cost: def.cost, tag: def.tag, color: def.color,
        icon: def.icon, ready: hand[i].readyAt <= 0 && momentum >= cardCostOf(def) && cardUses < CARD_LIMIT,
        cooldown: Math.max(0, Math.ceil(hand[i].readyAt)),
        face: ace ? DS.Art.headSrc(ace.player) : '',
        ace: ace ? ace.name : '',
        desc: def.desc
      });
    }
    for (var k in buffs) {
      if (!buffs.hasOwnProperty(k) || !(buffs[k] > 0)) { continue; }
      var cdef = CARD_BY_FX[k];
      out.buffs.push({
        key: k, left: Math.ceil(buffs[k]),
        name: cdef ? cdef.name : k, tag: cdef ? cdef.tag : '',
        color: cdef ? cdef.color : '#c8f169', icon: cdef ? cdef.icon : 'zap',
        dur: cdef ? cdef.dur : 20,
        pct: cdef ? Math.round(clamp(buffs[k] / cdef.dur, 0, 1) * 100) : 100,
        ace: cardAce[k] ? cardAce[k].name : ''
      });
    }
    out.kick = kick ? { label: kick.label, side: kick.side, t: Math.round(kick.t * 100) / 100, t0: kick.t0 } : null;
    return out;
  }
  function pushHud() {
    hudDirty = false;
    if (cfg && cfg.onHud) { cfg.onHud(hudState()); }
  }

  function aceFor(fx) {
    var best = null, bv = -1, i, p, want, g, score;
    for (i = 0; i < players.length; i++) {
      p = players[i];
      if (p.side !== 'home' || isGK(p)) { continue; }
      g = groupOf(p);
      want = (fx === 'atk' || fx === 'setpiece' || fx === 'through' || fx === 'longshot' ||
        fx === 'false9' || fx === 'target' || fx === 'counter' || fx === 'jokersub') ? 'FW'
        : (fx === 'press' || fx === 'tempo' || fx === 'build' || fx === 'tiki' || fx === 'roar' || fx === 'offside' || fx === 'invert') ? 'MF'
        : (fx === 'def' || fx === 'trigger' || fx === 'parkbus') ? 'DF' : null;
      score = DS.ratingOf(p.player) + (want === g ? 24 : 0);
      if (score > bv) { bv = score; best = p; }
    }
    return best;
  }

  /* v26c ② — 컷인은 이제 loop()에서 실제 시간(realDt)으로만 차감되고,
     끝나는 순간 여기서 오버레이를 직접 걷는다. 늦게 도착한 예전 타이머가
     새 컷인을 지우지 않도록 발급 번호(cutinSeq)로 막는다. */
  var cutinSeq = 0;
  function hideCutin() {
    var host = document.getElementById('m-cutin');
    if (!host) { return; }
    host.classList.remove('on');
    host.innerHTML = '';
  }

  function playCutin(def, ace) {
    cutinHold = 1.7;
    var mySeq = ++cutinSeq;
    try { if (DS.Bgm) { DS.Bgm.duck(1900); } } catch (e) { /* 무시 */ }
    var host = document.getElementById('m-cutin');
    if (!host) { return; }
    var img = ace ? DS.Art.headSrc(ace.player) : '';
    var art = DS.tacticArtHTML(def.key, 'cutac');
    host.innerHTML =
      '<div class="cutin" style="--cc:' + def.color + '">' +
      '<div class="cutin-lines"></div>' +
      '<div class="cutin-art">' + art +
      (img ? '<span class="cutin-face"><img src="' + img + '" alt="">' +
        (ace ? '<b>' + ace.name + '</b>' : '') + '</span>' : '') +
      '</div>' +
      '<div class="cutin-body">' +
      '<div class="cutin-tag">LIVE TACTICS · ' + def.tag + '</div>' +
      '<div class="cutin-name">' + def.name + '</div>' +
      '<div class="cutin-en">' + def.en + '</div>' +
      (ace ? '<div class="cutin-ace">' + ace.name + ' 발동</div>' : '') +
      '<div class="cutin-desc">' + def.desc + '</div>' +
      '<div class="cutin-live"><i></i>피치에 즉시 대입 — 오라·전술선이 살아 있습니다</div>' +
      '</div></div>';
    host.classList.add('on');
    global.setTimeout(function () {
      if (mySeq !== cutinSeq) { return; }
      hideCutin();
    }, 2400);
  }

  function goalCutin(scorer) {
    var mySeq = ++cutinSeq;
    var host = document.getElementById('m-cutin');
    if (!host) { return; }
    var meta = DS.picMeta(scorer.player);
    host.innerHTML =
      '<div class="cutin gcutin" style="--cc:' + meta.color + '">' +
      '<div class="cutin-lines"></div>' +
      '<div class="cutin-art">' + DS.Art.portraitTag(scorer.player, '', 'full') + '</div>' +
      '<div class="cutin-body">' +
      '<div class="cutin-tag">GOAL · ' + minute() + "'</div>" +
      '<div class="gword">GOAL!</div>' +
      '<div class="cutin-ace">' + scorer.name + '</div>' +
      '<div class="cutin-desc">' + M.homeScore + ' : ' + M.awayScore + ' · ' + cfg.homeName + '</div>' +
      '</div></div>';
    host.classList.add('on');
    cutinHold = 1.15;
    global.setTimeout(function () {
      if (mySeq !== cutinSeq) { return; }
      hideCutin();
    }, 1600);
  }

  /* ═════════════ v62 — 스포츠 웹툰 컷인 카드 ═════════════
     골·슈퍼세이브/PK 선방·결정적 헤더·극장 슛 같은 진짜 극적인 순간에만
     0.9~1.2초 와이드 사선 카드를 띄운다. 경기 시뮬을 멈추지 않아(기존 골 컷인과 달리)
     배속을 올려 둔 유저의 흐름도 끊지 않고, 화면을 터치하면 즉시 사라진다. */
  var wcutSeq = 0;
  function wcutEl() { return global.document ? global.document.getElementById('m-wcut') : null; }
  function wcutVisible() { var h = wcutEl(); return !!(h && h.classList.contains('on')); }
  function hideWCut() {
    wcutSeq += 1;
    var h = wcutEl();
    if (!h) { return; }
    h.classList.remove('on');
    h.innerHTML = '';
  }
  function wcutHost() {
    var h = wcutEl();
    if (h && !h._v62tap) {
      h._v62tap = true;
      h.addEventListener('pointerdown', function (e) {
        if (e && e.preventDefault) { e.preventDefault(); }
        if (wcutVisible()) { v62t.skip += 1; hideWCut(); }
      }, { passive: false });
    }
    return h;
  }
  function webtoonCutin(kind, sub, opts) {
    opts = opts || {};
    var def = WCUT[kind];
    if (!def || !v62t.on) { return false; }
    if (opts.force !== true) {
      if (v62t.wcutCool > 0 || cutinHold > 0 || wcutVisible()) { return false; }
      if (v62t.wcut >= 18) { return false; }        /* 경기당 상한 — 남발 방지 */
    }
    var host = wcutHost();
    if (!host) { return false; }
    var mySeq = ++wcutSeq;
    v62t.wcut += 1;
    v62t.wcutTag[kind] = (v62t.wcutTag[kind] || 0) + 1;
    v62t.wcutCool = 5.0;
    v62t.wcutLast = { kind: kind, min: minute(), name: opts.name || '', sub: sub || '' };
    host.innerHTML =
      '<div class="wcut" style="--wc:' + def.color + '">' +
      '<div class="wcut-lines"></div>' +
      '<div class="wcut-card">' +
      '<img src="' + def.img + '" alt="">' +
      '<div class="wcut-shade"></div>' +
      '<div class="wcut-body">' +
      '<div class="wcut-tag">' + def.tag + (opts.name ? ' · ' + opts.name : '') + '</div>' +
      '<b class="wcut-word">' + def.word + '</b>' +
      '<em class="wcut-sub">' + (sub || '') + '</em>' +
      '</div></div>' +
      '<i class="wcut-tap">화면을 터치하면 넘어갑니다</i>' +
      '</div>';
    host.classList.add('on');
    global.setTimeout(function () { if (mySeq === wcutSeq) { hideWCut(); } }, opts.ms || 1000);
    return true;
  }

  /* v60 계측 — 현재 걸려 있는 카드 버프(남은 초)를 하네스가 읽는다 */
  M.buffs = function () { var o = {}, k; for (k in buffs) { if (buffs.hasOwnProperty(k)) { o[k] = Math.round(buffs[k] * 100) / 100; } } return o; };

  M.playCard = function (key) {
    if (!M.running) { return false; }
    var idx = -1, i;
    for (i = 0; i < hand.length; i++) { if (hand[i].key === key) { idx = i; } }
    if (idx < 0) { return false; }
    var def = DS.cardOf(key);
    if (!def) { return false; }
    if (cardUses >= CARD_LIMIT) { return false; }
    if (hand[idx].readyAt > 0) { return false; }
    if (momentum < cardCostOf(def)) { return false; }

    momentum = clamp(momentum - cardCostOf(def), 0, 100);
    cardUses++;
    applyCard(def);
    hand.splice(idx, 1);
    hand.push({ key: drawQueue.length ? drawQueue.shift() : key, readyAt: 9 });
    drawQueue.push(key);
    hudDirty = true;
    pushHud();
    return true;
  };

  /* v25 검증용 — 모멘텀·개수 제한 없이 카드 효과를 직접 발동한다 (헤드리스 QA · 콘솔 확인용) */
  M.qaCard = function (key) {
    var def = DS.cardOf ? DS.cardOf(key) : null;
    if (!def || !M.running) { return false; }
    applyCard(def);
    hudDirty = true;
    pushHud();
    return true;
  };

  function applyCard(def) {
    var fx = def.fx;
    /* v60 — 감독 3축이 권하는 추천 카드(예: 압박 감독의 게겐프레싱)는 지속시간 +18% */
    var synDur = cardSyn[def.key] ? Math.round(def.dur * 1.18) : def.dur;
    buffs[fx] = Math.max(buffs[fx] || 0, synDur);
    v60t.cardPlayed = (v60t.cardPlayed || 0) + (cardSyn[def.key] ? 1 : 0);
    var ace = aceFor(fx);
    if (ace) { ace.glow = 2.4; addRating(ace, 0.12); }
    cardAce[fx] = ace;
    cardHitCount[fx] = (cardHitCount[fx] || 0) + 1;
    v25t.cards++;
    playCutin(def, ace);
    cardBurst(def, ace);

    if (fx === 'setpiece') { setPieceCard(); }
    if (fx === 'trigger') { pressTrigger(); pressChain = { n: 2, t: 0.8 }; }
    if (fx === 'roar') { roar(); }
    if (fx === 'offside') { offsideTrap(); }
    if (fx === 'longshot' && ace) { bubble(ace, '🔥 중거리 각!', '#ffb066'); }
    if (fx === 'tiki' && ace) { bubble(ace, '👟 원투패스!', '#8ff0b6'); }
    if (fx === 'press' && ace) { bubble(ace, '🛡️ 압박!', '#ff9f8a'); }
    if (fx === 'atk' && ace) { bubble(ace, '🏃 하프스페이스!', '#c3a6ff'); }
    /* v39 — 신규 6종 연출 */
    if (fx === 'false9' && ace) { bubble(ace, '🎭 폴스 나인!', '#ffb0a0'); }
    if (fx === 'invert' && ace) { bubble(ace, '🔁 인버티드!', '#9fdfe8'); }
    if (fx === 'counter') { bubble(ace || (ball.carrier && ball.carrier.side === 'home' ? ball.carrier : null) || players[0], '⚡ 역습 준비!', '#ffc07a'); }
    if (fx === 'target' && ace) { bubble(ace, '💪 등지고 버틴다!', '#e5c07a'); }
    if (fx === 'parkbus' && ace) { bubble(ace, '🧱 파이브백!', '#9fc4e8'); }
    if (fx === 'jokersub' && ace) { bubble(ace, '🃏 조커 투입!', '#ffd98a'); }

    if (cfg.onCard) { cfg.onCard(def.key, ace ? ace.name : ''); }
    say('🎴 ' + def.name + ' 발동! ' + def.desc, 'tactic');
    sayExp('지금 피치 위 ' + (ace ? short(ace.name) + ' 주변' : '전체') + '에 ' + def.name + '가 걸렸습니다. 초록 오라와 전술선을 보세요.');
    hudDirty = true;
  }

  /* v25 ① — 카드 발동 순간, 피치 위로 전술이 퍼져 들어오는 연출 */
  function cardBurst(def, ace) {
    var p = ace || (ball.carrier && ball.carrier.side === 'home' ? ball.carrier : null);
    var wx = p ? p.x : 50, wy = p ? p.y : MID_Y;
    var col = def.color;
    spawnPart({ kind: 'wave', x: wx, y: wy, t0: 0.62, size: 9, color: hexA(col, 0.95), a0: 0.8, flat: 0.45 });
    spawnPart({ kind: 'wave', x: wx, y: wy, t0: 0.9, size: 16, color: hexA(col, 0.8), a0: 0.5, flat: 0.45 });
    fxSparks(wx, wy, 9, col, 7);
    if (p) { p.skillT = Math.max(p.skillT || 0, 1.4); }
  }

  /* v25 — 압박 트리거 2연속 압박: 카드 설명대로 두 번은 확실히 붙는다 */
  function firePressChain() {
    var c = ball.carrier, i, p, best = null, bd = 999;
    if ((buffs.trigger || 0) <= 0) { pressChain = { n: 0, t: 0 }; return; }
    for (i = 0; i < players.length; i++) {
      p = players[i];
      if (p.side !== 'home' || p.off || isGK(p)) { continue; }
      var dd = Math.hypot(p.x - ball.x, p.y - ball.y);
      if (dd < bd) { bd = dd; best = p; }
    }
    pressChain.n -= 1;
    pressChain.t = 1.15;
    v25t.chain++;
    if (!best) { return; }
    if (c && c.side === 'away' && bd < 26) {
      c.stun = Math.max(c.stun, 0.6);
      setPose(best, 'tackle', 0.45);
      fxGrass(best, 6);
      fxSlideMark(best, 3.0);
      fxRing(best, '#c8c23a', 0.9);
      fxPop(best, 0.24);
      addRating(best, 0.16);
      addRating(c, -0.05);
      giveBall(best);
      charge(1.3);
      bubble(best, '🛡️ 2차 압박!', '#c8c23a', 1.3);
      say('⚡ 2차 압박! ' + U.josa(short(best.name), '이/가') + ' 다시 공을 빼앗습니다!', 'tackle');
      SND.tackle();
    } else {
      best.skillT = Math.max(best.skillT || 0, 0.8);
      fxRing(best, '#c8c23a', 0.7);
      bubble(best, '🛡️ 압박 유지!', '#c8c23a', 1.1);
    }
    if (pressChain.n <= 0) { pressChain = { n: 0, t: 0 }; }
  }

  function setPieceCard() {
    var atk = play.atkSide || 'home';
    ball.carrier = null;
    ball.kind = 'idle';
    ball.vx = 0; ball.vy = 0; ball.trail = [];
    ball.x = 50 + range(-12, 12);
    ball.y = attackGoalY(atk) - goalDir(atk) * 26;
    freeKick(atk);
  }

  function pressTrigger() {
    var i, list = [], best = null, bv = -1;
    for (i = 0; i < players.length; i++) {
      if (players[i].side === 'home' && !isGK(players[i])) {
        var v = players[i].player.stats.def + players[i].player.tough * 3;
        if (v > bv) { bv = v; best = players[i]; }
      }
    }
    for (i = 0; i < players.length; i++) {
      if (players[i].side === 'away' && !isGK(players[i]) && d2(players[i], ball) < 30) {
        players[i].stun = 0.85;
        list.push(players[i]);
      }
    }
    var target = ball.carrier;
    if (target && target.side === 'away' && best) {
      giveBall(best);
      addRating(best, 0.25);
      bubble(best, '🛡️ 압박!', '#ff9f8a');
      charge(3);
    }
    say('⚡ 선제 압박! 상대 빌드업을 끊어냅니다.', 'tackle');
  }

  function offsideTrap() {
    /* v18 ③ — v17의 'p.y ±5 일회성 밀기'는 다음 프레임 targetPos(defendTarget)에 곧바로
       덮여 1프레임만 유지됐다. 이제 트랩의 지속은 blockOf()의 공통 하이 라인이 만들고
       (buffOf('offside') > 0 인 동안 매 프레임 유지), 이 함수는 발동 연출만 담당한다. */
    var i, p, shown = false;
    for (i = 0; i < players.length; i++) {
      p = players[i];
      if (p.side === 'home' && !isGK(p) && isDefGroup(p)) {
        setPose(p, 'run', 0.34);
        if (!shown && bubbleUnique(p, '🚩 라인 올린다!', '#9fd8ff', 1.3)) { shown = true; }
      }
    }
  }

  function roar() {
    momentum = clamp(momentum + 12, 0, 100);
    var i, p;
    for (i = 0; i < players.length; i++) {
      p = players[i];
      if (p.side === 'home') { p.glow = Math.max(p.glow, 1.6); }
      else { p.stun = Math.max(p.stun, 0.3); }
    }
    say('📣 감독의 일갈! 전 선수가 달아오릅니다. 모멘텀 +12', 'tactic');
    hudDirty = true;
  }

  /* ─────────────────────────  시작 · 종료  ───────────────────────── */
  /* v38b — 폼 계수 곡선(양 팀 공용). 기준선은 체력 80 · 사기 66 → 정확히 1.0 (v88 하한 0.78).
     · 체력 70~100: 완만(80 대비 ±1.6% 이내) — 보통 체력에서 페널티가 과하지 않게
     · 체력 70 미만: 1점당 -0.4%p (60 → 0.96 · 50 → 0.92 · 40 → 0.88)
     · 사기: 66 기준 ±0.12%p (40 → -3.1% · 90 → +2.9%)
     홈은 내 체력·사기, 원정은 기본값(80·66 = 1.0)이라 '무조작이면 우리만 손해'가 없다. */
  function formOf(cond, morale) {
    var c = (typeof cond === 'number' && isFinite(cond)) ? clamp(cond, 0, 100) : 80;
    var m = (typeof morale === 'number' && isFinite(morale)) ? clamp(morale, 0, 100) : 66;
    var f = 1;
    if (c >= 70) { f += (Math.min(c, 100) - 80) * 0.0008; }
    else { f -= (70 - c) * 0.004; }
    f += (m - 66) * 0.0012;
    /* v88 — 하한 0.84 → 0.78. 체력 27 이하(폼 0.82 미만)에서 관리 실패가 실제 승점으로 이어지게. */
    return clamp(f, 0.78, 1.08);
  }

  M.start = function (config) {
    cfg = config;
    /* v63 — 시점 설정(사선/기본)은 기기에 남는다. 새 경기는 저장된 시점으로 시작 */
    isoLoadPref();
    /* v44 (B1) — cfg.v42 를 스코어/핸디캡 초기화보다 **앞에서** 확정한다.
       예전에는 아래(감독 스킬 집계)에서야 v42cfg 를 채워, 타워 2·5·9·10층의 0:1 핸디캡이
       그 경기에는 적용되지 않고 **다음 경기로 새어 나갔다**(리그가 0:1로 시작). */
    v42cfg = (config && config.v42) ? config.v42 : {};
    v44cfg = (config && config.v44) ? config.v44 : {};
    canvas = document.getElementById('m-pitch');
    if (!canvas) { return; }
    ctx = canvas.getContext('2d');
    /* v17 — 첫 사용자 터치(킥오프)에서 오디오 문을 연다 (모바일 자동재생 정책) */
    SND.init();
    SND.matchOn(true);
    SND.ambientOn();
    /* v26 — 경기 테마 BGM (로비 테마에서 부드럽게 넘어온다)
       v100 — 빅매치(결승·최종전·더비·올스타전)는 'bigmatch' 오케스트라 앤섬, 일반 경기는 'match' */
    bgmHot = false;
    try {
      if (DS.Bgm) {
        DS.Bgm.setIntensity('normal');
        DS.Bgm.play((cfg && cfg.v100 && cfg.v100.big) ? 'bigmatch' : 'match', 0.4);
      }
    } catch (e0) { /* 무시 */ }
    players = makeHomePlayers(cfg.lineup).concat(makeAwayPlayers(cfg.awayPlayers, cfg.awayFormation));
    /* v53 — 자리 적성 티어 분포(계측·검증용) */
    v53t = blankV53();
    v54t = blankV54();
    v58t = blankV58();
    v78t = blankV78();
    v80t = blankV80();
    v98t = blankV98();
    (function () {
      var i3, q3, ap3;
      for (i3 = 0; i3 < players.length; i3++) {
        q3 = players[i3]; ap3 = q3.aptPen;
        if (!ap3) { continue; }
        v53t.tier[q3.side][ap3.tier] = (v53t.tier[q3.side][ap3.tier] || 0) + 1;
        if (ap3.tier > 0) { v53t.tierOn[q3.side] += 1; }
      }
    })();
    /* v33 — 팀 전력차: 선발 11명 평균 OVR */
    (function () {
      var s = { home: 0, away: 0 }, n = { home: 0, away: 0 }, i2, q2;
      for (i2 = 0; i2 < players.length; i2++) {
        q2 = players[i2];
        s[q2.side] += DS.ratingOf(q2.player); n[q2.side] += 1;
      }
      teamOvr.home = n.home ? s.home / n.home : 0;
      teamOvr.away = n.away ? s.away / n.away : 0;
      /* v39c — 전력 기준 일치: 화면에 보이는 전력(cfg.homePower = teamPower, 적성·포지션·롤 반영)과
         원정의 표시 전력(상대 팀 strength)을 그대로 경기 powerGap에 쓴다.
         (v39b까지는 여기서 보너스 없는 raw OVR만 평균 내 '화면 80 vs 60'이 실제로는 70 vs 65로 들어갔다) */
      if (typeof cfg.homePower === 'number' && isFinite(cfg.homePower)) { teamOvr.home = cfg.homePower; }
      if (typeof cfg.awayPower === 'number' && isFinite(cfg.awayPower)) { teamOvr.away = cfg.awayPower; }
      powerGap = teamOvr.home - teamOvr.away;
    })();
    /* v25 — 피치 팀 링을 유니폼 색으로 (스코어보드와 통일) */
    applyTeamColors();
    /* v38 — 홈·원정을 합쳤을 때 같은 얼굴(pic)이 겹치면 **원정 선수 얼굴만** 비켜 준다.
       v100b부터는 game.js 얼굴 장부가 원정 얼굴을 미리 고유 배정하므로 보통 0건이고,
       옛 세이브·PvP 코드처럼 장부 밖에서 들어온 스쿼드의 마지막 안전장치로 남긴다.
       (v100까지는 500장 풀에서 가끔 같은 얼굴이 나와 피치에 쌍둥이가 섰다 → 두상 캐시 21/22) */
    (function dedupeFaces() {
      var used = {}, all = [], i2, q2, pic2, np2, changed = 0;
      for (i2 = 0; i2 < players.length; i2++) { all.push(players[i2].player); }
      for (i2 = 0; i2 < players.length; i2++) {
        q2 = players[i2];
        pic2 = (q2.player && q2.player.pic) || 0;
        if (!used[pic2]) { used[pic2] = 1; continue; }
        if (q2.side !== 'away' || !q2.player) { continue; }
        np2 = DS.nextFreePic(all, q2.player.pos);
        q2.player.pic = np2;
        used[np2] = 1;
        changed += 1;
      }
      faceDupes = changed;
    })();
    /* 2.5등신 일러스트 프리로드 — 피치 위 22명 전원 */
    var pi;
    for (pi = 0; pi < players.length; pi++) {
      loadHead(players[pi]);
    }
    benchState = (cfg.bench || []).map(function (b) {
      return { player: b.player, pos: b.player.pos, rating: DS.ratingOf(b.player), used: false };
    });
    initRatings();
    M.homeScore = 0; M.awayScore = 0; M.clock = 0;
    M.subsLeft = MAX_SUBS;
    M.paused = false;
    M.halftime = false;
    M.speed = 1;                  /* v17 — 새 경기는 항상 ×1로 시작 (이전 경기 배속이 남지 않게) */
    simTime = 0; acc = 0;
    goalStats = { homeShots: 0, awayShots: 0 };
    homeXg = 0; awayXg = 0;
    stats = { passes: 0, tackles: 0, saves: 0, interceptions: 0 };
    goals = []; cautions = [];
    tele = blankTele();
    v15 = blankV15();
    /* v19 상태 초기화 */
    v19t = blankV19();
    shotLog = [];
    posAcc = {};
    passNet = { home: {}, away: {} };
    posT = 0;
    trans = { side: null, t: 0, t0: TRANS_SECONDS, kind: null };
    oneTwo = null;
    aiPosture = 'balanced';
    aiCheckIdx = 0;
    addedTime = { first: 0, second: 0 };
    addedDecided = { first: false, second: false };
    deadTime = 0;
    flagShow = { t: 0, y: 0, side: null };
    bannerT = 0;
    possession = { home: 0.001, away: 0.001 };
    halfScore = [[0, 0], [0, 0]];
    halftimeDone = false;
    /* v42 — 챌린지 타워 특수 룰: 전반 시작 핸디캡(0:1 등) */
    if (v42cfg.handicap) {
      M.awayScore = v42cfg.handicap;
      halfScore[0][1] = v42cfg.handicap;
    }
    tactic = cfg.tactics || 'balanced';
    /* v20 ① — 새 경기는 저장된 전술(S.tactics)에서 출발한다.
       v84 — 터치라인 지시(성향·압박·라인·공격 루트)도 **유저가 마지막으로 고른 값**을 그대로 이어받는다
       (cfg.touch = 세이브 S.touch). 값이 없거나 옛 세이브면 기본값으로 보정한다. */
    touch = {
      mentality: (cfg.touch && TOUCH_DEF.mentality.opts.some(function (o) { return o.v === cfg.touch.mentality; }) ? cfg.touch.mentality : (LEGACY_MENT[tactic] || 'balanced')),
      pressing: (cfg.touch && TOUCH_DEF.pressing.opts.some(function (o) { return o.v === cfg.touch.pressing; }) ? cfg.touch.pressing : 'normal'),
      line: (cfg.touch && TOUCH_DEF.line.opts.some(function (o) { return o.v === cfg.touch.line; }) ? cfg.touch.line : 'standard'),
      focus: (cfg.touch && TOUCH_DEF.focus.opts.some(function (o) { return o.v === cfg.touch.focus; }) ? cfg.touch.focus : 'balance')
    };
    /* v74 — 포메이션 상성·전술 꿍합을 이 경기의 전력차에 얹는다 */
    muBoot();
    touchFx = { t: 0, t0: 2.6, label: '', tone: '' };
    v20t = blankV20();
    touchCount = 0;
    /* v29 — 약측 폭·전환 패스·세트피스·전술 상성 계측기 */
    v29t = blankV29();
    v35t = blankV35();
    v39t = blankV39();
    /* v40 — 하프타임 팀 토크 · 빠른 역습 계측 초기화 (새 경기는 중립에서 출발) */
    talk = null;
    v40t = {
      fastBreak: { home: 0, away: 0 }, fastBreakRuns: 0,
      turnovers: { home: 0, away: 0 }, highLine: { home: 0, away: 0 },
      setFk: { home: 0, away: 0 }, spQ: { home: 0, away: 0, n: 0 }, talkBanner: 0, lastFkXg: { home: 0, away: 0 }
    };
    laneEma = { home: 0, away: 0 };              /* v39c — 좌우 균형 EMA 초기화 */    subLog = [];
    matchupEvalT = 0;
    spLayout = null;
    /* v21 — 정체 타이머·보간 계수·계측기 초기화 */
    v21t = blankV21();
    v48t = blankV48();                           /* v48 — 슈팅 거리·공중 크로스 계측 초기화 */
    v49t = blankV49();                           /* v49 — 세컨드볼·스위퍼·원투·키퍼 가담 계측 초기화 */
    v50t = blankV50();                           /* v50 — 공 물리·트래핑·루즈볼 계측 초기화 */
    ownHalfT = 0;
    ownHalfSide = null;
    renderAlpha = 1;
    mgrFx = cfg.managerFx || {};
    axStyleCache = { home: null, away: null };
    v60t.routePass = { home: {}, away: {} };
    v65t = blankV65();                           /* v65 — 패스맵·터치·루트 계측 초기화 */
    v66t = blankV66();                           /* v66 — 크로스 존(사각지대) 계측 초기화 */
    v67t = blankV67();                           /* v67 — 수비라인·스페이싱·뭉침 계측 초기화 */
    v69t = blankV69();                           /* v69 — 평균 좌표·패스·삼각·퇴장 계측 초기화 */
    v71t = blankV71();                           /* v71 — 박스·GK 계측 초기화 */
    v75t = blankV75();                           /* v75 — 수비수↔GK 질서 계측 초기화 */
    v81t = blankV81();                           /* v81 — 수비 블록 복귀·3줄 압축 계측 초기화 */
    v73t = blankV73();                           /* v73 — 톡·롤 드리블 계측 초기화 */
    v74t = blankV74();                           /* v74 — 상성·전술 궁합 계측 초기화 */
    v84t = blankV84();                           /* v84 — 골대·골인·슛 정확도 계측 초기화 */
    v96dt = blankV96D();                         /* v96d — 단독·오픈 찬스 패스·자기 진영 백패스 계측 초기화 */
    v96dEndStart = 0;                            /* v96d ⑤ — 종료 보류 타이머 초기화 */
    v86t = { n: 0, longN: 0, shortN: 0, escape: 0, mainN: 0, mixN: 0, last: null, log: [], dbg: null };  /* v86 — 골킥 팀컬러 계측 */
    v92t = { auto: 0, direct: 0, goal: 0, save: 0, miss: 0, last: null };
    pkClose(true);
    ball.net = null; ball.entryH = null;
    ball.tapT = 0; ball.tapSide = 0; ball.vz = 0;
    v69Count.frame = -1;
    v60RoleBoot();
    /* v42 — 감독 스킬·숙련도·타워 룰 · 우리 팀 주장(팀 전체 패시브) 집계 */
    v42cfg = (cfg && cfg.v42) ? cfg.v42 : {};
    /* v107 — 폭죽 스킨 · 비서 메인 버프 · 발동 시너지 */
    v107cfg = (cfg && cfg.v107) ? cfg.v107 : {};
    v109cfg = (cfg && cfg.v109) ? cfg.v109 : {};   /* v109 — 팀컬러 시너지 · 7각 상성 */
    if (v107cfg.fireSkin && V105.skins[v107cfg.fireSkin]) { V105.skin = v107cfg.fireSkin; }
    v42t = { captainPress: 0, captainErr: 0 };
    v61t = blankV61();
    v62t = blankV62();                           /* v62 — 완급·헤더 경합·웹툰 컷인 계측 초기화 */
    (function () {
      var i2, b2;
      for (i2 = 0; i2 < players.length; i2++) {
        players[i2].pbv = null;                 /* v42 — 패시브 캐시는 경기마다 새로 계산 */
        players[i2].recvN = 0;                  /* v65 — 경기마다 리시브 횟수를 새로 센다 */
        if (players[i2].side !== 'home') { continue; }
        b2 = pbOf(players[i2]);
        if (b2.teamPress > v42t.captainPress) { v42t.captainPress = b2.teamPress; }
        if (b2.teamErr > v42t.captainErr) { v42t.captainErr = b2.teamErr; }
      }
    })();
    buildHomeMetrics(cfg.homeFormation);
    /* v38b — 폼 계수는 **양 팀 대칭**이다. 예전엔 홈에만 0.94~1.12가 붙어
       체력 100이면 정확도 +5%, 체력이 바닥이면 -10%까지 벌어졌지만 AI는 항상 1.0이라
       '무조작으로 두면 우리 팀만 손해'라는 비대칭이 있었다.
       지금은 같은 곡선을 홈(내 체력·사기)과 원정(AI 기본값 = 체력 80·사기 66)에 똑같이
       적용한다. 기준선(80·66)이 정확히 1.0이고, 60~80 구간은 완만하며, 아주 낮을 때만 크게 깎인다. */
    formFactor = formOf(cfg.condition, cfg.morale);
    formFactorAway = formOf(cfg.awayCondition, cfg.awayMorale);
    /* v38 — 커스텀 전술 지시값과 라커룸 성향 분포 */
    ctac = {
      line: (cfg.ctac && typeof cfg.ctac.line === 'number') ? clamp(cfg.ctac.line, 0, 100) : 50,
      press: (cfg.ctac && typeof cfg.ctac.press === 'number') ? clamp(cfg.ctac.press, 0, 100) : 50,
      wide: (cfg.ctac && typeof cfg.ctac.wide === 'number') ? clamp(cfg.ctac.wide, 0, 100) : 50
    };
    recountLocks();
    spriteCache = {};
    ripples = [];
    /* v25 — 전술 오버레이·파티클·데칼·킥오프 상태 초기화 */
    initCards();
    parts = []; decals = []; cardAce = {}; cardHitCount = {};
    v45t = { calls: 0, pressTackle: 0, counterTackle: 0, tikiKeep: 0, throughOk: 0, longShot: 0, lockSave: 0, apexShot: 0, lastPressCall: -99 };
    tacCallFx = { t: 0, t0: 1.7, text: '', color: '#c8f169' };
    pressChain = { n: 0, t: 0 };
    /* v99 ① — 데드락 감시 상태도 경기마다 새로 시작한다(A/B 스위치는 유지) */
    (function () { var offKeep = !!(stuckGuard && stuckGuard.off);
      stuckGuard = { t: 0, ax: 0, ay: 0, owner: null, fired: 0, strikes: 0, log: [], spFired: 0, spLog: [], off: offKeep }; })();
    v25t = {
      spawn: 0, peak: 0, cards: 0, overlays: 0, confetti: 0,
      dive: 0, tackle: 0, save: 0, kickSwing: 0, passWave: 0, aura: 0,
      kickoff: 0, kickoffPass: 0, chain: 0, maxParts: 0
    };
    /* v17 연출 상태 초기화 */
    goalStage = null; goalT = 0; cel = null;
    /* v30 — 슬로모션·골 임팩트·암전 전환 초기화, 카메라는 현재 보기 모드로 */
    slowmo = { t: 0, t0: 0, k: 1 };
    goalCutinPend = 0; goalCutinWho = null;
    fadeFx = { t: 0, t0: 0.5 };
    /* v91 — 골 도파민 연출 초기화 */
    goalPop = { t: 0, t0: 0, ours: true, word: '', score: '', name: '' };
    goalVig = { t: 0, t0: 0, ours: true };
    goalFreeze = 0; goalShakeQ.length = 0; goalFire.length = 0;
    goalCardPend = 0; goalCardArgs = null; goalFxN = { ours: 0, theirs: 0 };
    /* v97c — 지난 경기의 골 전광판이 남아 새 경기 킥오프에서 '골' 표시가 뜨지 않게 초기화 */
    flash = { t: 0, t0: 2.4, side: 'home', score: '0 : 0', name: '' };
    netFx = { t: 0, t0: V84.ripT, side: 'home', amp: 0, imp: { x: 50, y: 0, z: 1.2 }, hitN: 0 };
    crowd = { energy: 0, acc: 0, flashes: [], wave: 0 };
    lastGoalXg = 0; lastGoalAssist = '';
    cmtQ = []; cmtT = 0;
    hideCutin();
    hideWCut();                                  /* v62 — 새 경기에는 남은 웹툰 카드도 없다 */
    setupDeck(cfg.deck);
    /* v44 — 초반 모멘텀 개입: 경기 시작 기본 모멘텀 18(감독 스킬 보너스와 합산).
       v43까지는 0에서 시작해 전반 60분 가까이 지나야 첫 카드가 열렸다(전반은 카드 없이 방치). */
    momentum = clamp(momentum + (typeof v44cfg.baseMomentum === 'number' ? v44cfg.baseMomentum : 18), 0, 100);
    /* v42 — 감독 스킬 [빅매치 준비]: 경기 시작 모멘텀 */
    if (v42cfg.momStart) { momentum = clamp(momentum + v42cfg.momStart, 0, 100); }
    /* v44 — 경기 중 미션 1개 배정 (cfg.v44.mission === false 면 생략) */
    mission = null;
    missionT = { cornerFirst: 0, switch: 0 };
    /* v47 — 초보 전술 팁 상태 초기화 */
    v47Reset();
    /* v106 — 비서 경기 중 제보 상태 초기화 */
    v106SecReset();
    if (v44cfg.mission !== false) {
      var mp = MISSION_POOL[Math.floor(Math.random() * MISSION_POOL.length)];
      mission = { key: mp.key, label: mp.label, hint: mp.hint, target: mp.target, done: false, doneMin: 0, reward: mp.reward };
    }
    cutinHold = 0;
    play = {
      phase: 'kickoff', timer: 1.0, atkSide: 'home',
      stage: 'build', stageT: 0, counterSide: null, counterT: 0,
      recoverSide: null, recoverT: 0, markT: 0, sitKey: '',
      setpiece: null, passLine: null, looseT: 0, supT: 0, runT: 1.5, supList: null,
      burstOn: false
    };
    ball = {
      x: 50, y: MID_Y, vx: 0, vy: 0, z: 0, vz: 0, carrier: null, from: null, receiver: null,
      kind: 'idle', flight: 0, dur: 0, aim: null, shot: null, trail: [], assist: null,
      lastTouch: null, offside: null, exempt: false, contest: null,
      tapT: 0, tapSide: 0                                        /* v73 — 톡 쿨다운·좌우발 교대 */
    };
    updateScoreboard();
    clearCommentary();
    resize();
    if (global.document && document.fonts && document.fonts.ready && document.fonts.ready.then) {
      document.fonts.ready.then(function () { if (M.running) { resize(); } });
    }
    resetCamera();
    relaxBases();
    /* v25 ③ — 경기 진입은 '확실한 킥오프'로 시작한다: 정렬 → 휘슬 → 첫 패스 */
    firstKickSide = Math.random() < 0.5 ? 'home' : 'away';
    halfNo = 1;
    resetKickoff(firstKickSide, {
      label: '전반 킥오프',
      sub: cfg.homeShort + ' vs ' + cfg.awayShort + ' · ' + (firstKickSide === 'home' ? cfg.homeShort : cfg.awayShort) + ' 킥오프',
      dur: 1.1
    });
    /* v21b — 첫 rAF가 첫 물리 스텝보다 먼저 그리면 보간 기준값(px/py)이 없어
       공 좌표가 NaN이 되고 createRadialGradient가 예외를 던졌다. 시작 시점에 기준값을 심는다. */
    var pi0;
    for (pi0 = 0; pi0 < players.length; pi0++) { players[pi0].px = players[pi0].x; players[pi0].py = players[pi0].y; }
    ball.px = ball.x; ball.py = ball.y; ball.pz = ball.z;
    M.running = true;
    M.phase = 'play';
    lastT = 0;
    say('휘슬이 울립니다! ' + cfg.homeName + ' 대 ' + cfg.awayName + ', 경기 시작!', 'big');
    if (v44cfg.rival) {
      momentum = clamp(momentum + 10, 0, 100);
      say('🔥 숙적전 — ' + (v44cfg.rivalName || cfg.awayName) + ' 과의 자존심 대결입니다. 선수들이 달아오릅니다 (모멘텀 +10).', 'tactic');
      banner('숙적전', '🔥 숙적전 · ' + (v44cfg.rivalName || cfg.awayName) + ' · 설전 승리 모멘텀 +10', 'rivalnote');
    }
    if (mission) { say('🎯 경기 미션 — ' + mission.label + ' · ' + mission.hint + ' (달성 시 모멘텀 +25)', 'tactic'); }
    say('피치 위 상황 배너를 보고 전술 카드를 타이밍에 맞춰 쓰세요.', 'normal');
    pushHud();
    /* 선수단 입장 연출 — 2.5등신 일러스트가 준비되면 킥오프 */

    artGateOn = headLeft > 0;      /* v10 — 입장 게이트는 초상화 두상만 기다린다 (전신 프리로드 제거) */
    artGateT = 0;
    if (artGateOn) { M.paused = true; }
    cancelAnimationFrame(rafId);
    rafId = requestAnimationFrame(loop);
  };

  M.setSpeed = function (n) { M.speed = clamp(n, 1, 3); };
  /* v30 — 중계뷰 / 전체뷰 토글. 전체뷰는 줌 1.0으로 피치 전체와 전술 배치를 한눈에. */
  M.setView = function (mode) {
    camMode = mode === 'full' ? 'full' : 'broadcast';
    /* v113 — 전체뷰/중계뷰에 따라 사선 피치의 눌림·배율을 다시 계산한다(폭을 더 쓰는 전체뷰) */
    if (ISO.on) { isoCalc(); }
    if (camMode === 'full') { cam.z = CAM_Z_FULL; cam.x = W / 2; cam.y = H / 2; }
    else if (!(cam.z > CAM_Z_FULL + 0.0005)) { cam.z = CAM_Z0; }
    camClampToView();
    if (cfg && cfg.onView) { cfg.onView(M.viewState()); }
    return camMode;
  };
  M.toggleView = function () { return M.setView(camMode === 'full' ? 'broadcast' : 'full'); };
  /* ═════════════ v63 ③ — 시점 전환(사선 ↔ 기본) ═════════════
     버튼 하나로 렌더 계층 전체를 바꾼다. 엔진 상태는 그대로라 경기 흐름·판정·기록에 영향이 없다.
     설정은 localStorage('ds63.view')에 남아 다음 경기·새로고침에도 유지된다. */
  var ISO_LS_KEY = 'ds63.view';
  function isoLoadPref() {
    var v = null;
    try { v = global.localStorage ? global.localStorage.getItem(ISO_LS_KEY) : null; } catch (e) { v = null; }
    ISO.on = v !== 'flat';          /* 기본값 = 사선 뷰 (바로 체감) */
    isoCalc();
    return ISO.on;
  }
  M.setIso = function (v) {
    var want = (v == null) ? !ISO.on : !!v;
    if (want === ISO.on) { return ISO.on; }
    ISO.on = want;
    try { if (global.localStorage) { global.localStorage.setItem(ISO_LS_KEY, want ? 'iso' : 'flat'); } } catch (e) { /* 저장 불가 기기 */ }
    isoCalc();
    buildPitchLayer();
    resetCamera();
    if (cfg && cfg.onIso) { cfg.onIso(M.isoState()); }
    return ISO.on;
  };
  M.toggleIso = function () { return M.setIso(!ISO.on); };
  M.isoState = function () {
    return {
      on: ISO.on, mode: ISO.on ? 'iso' : 'flat',
      angleDeg: Math.round(ISO.ang * 180 / Math.PI), tilt: ISO.t, tiltBase: ISO.tilt, tiltFull: ISO.fullTilt,
      k: Math.round(ISO.k * 1000) / 1000, view: camMode,
      zoom: Math.round(cam.z * 1000) / 1000,
      extW: Math.round(ISO.extW * 10) / 10, extH: Math.round(ISO.extH * 10) / 10
    };
  };
  M.viewState = function () {
    return {
      mode: camMode, zoom: Math.round(cam.z * 1000) / 1000, zoomBase: CAM_Z0, zoomFull: CAM_Z_FULL,
      zoomChance: CAM_Z_CHANCE, panK: CAM_PAN,
      camX: Math.round(cam.x * 10) / 10, camY: Math.round(cam.y * 10) / 10,
      tokenScale: tokenScale(), viewW: W / cam.z, viewH: H / cam.z,
      layerPL: Math.round(pitchLayerScale() * 100) / 100,
      ballR: Math.round(ballBaseR() * 100) / 100,
      uiK: Math.round(uiK() * 1000) / 1000
    };
  };
  /* v30 QA — 골 임팩트·슬로모션·침투 화살표 계측 */
  M.v30 = function () {
    var i, p, runs = [];
    for (i = 0; i < players.length; i++) {
      p = players[i];
      if (p.off || isGK(p) || ball.carrier === p) { continue; }
      if (p.runT > 0 || (p.throughRun && p.throughRun.t > 0)) {
        var tyv = p.throughRun ? p.throughRun.y : (p.runTo ? p.runTo.y : p.ty);
        runs.push({ name: p.name, side: p.side, runT: Math.round(p.runT * 100) / 100, awayFromBall: p !== ball.carrier,
          fwd: Math.round(((tyv - p.y) * goalDir(p.side)) * 10) / 10, arrow: isFinite(tyv) && (tyv - p.y) * goalDir(p.side) >= 2.2 });
      }
    }
    return {
      view: M.viewState(),
      slowmo: { t: Math.round(slowmo.t * 1000) / 1000, k: slowmo.k, active: slowmo.t > 0 },
      goalImpact: { cutinPend: Math.round(goalCutinPend * 1000) / 1000, shake: Math.round(shake.t * 100)/100, fade: Math.round(fadeFx.t * 100)/100 },
      ball: { z: Math.round(ball.z * 100) / 100, vz: Math.round(ball.vz * 10) / 10, airborne: ball.z > 0.05, netAt: ball.netAt || null },
      runs: runs
    };
  };
  /* v91 QA — 골 도파민 연출 계측(팝업·비네트·폭죽·쉐이크·정지·세리머니 길이) */
  M.v91 = function () {
    var i, conf = 0;
    for (i = 0; i < parts.length; i++) { if (parts[i].kind === 'conf') { conf++; } }
    return {
      pop: { t: Math.round(goalPop.t * 1000) / 1000, t0: goalPop.t0, word: goalPop.word, ours: !!goalPop.ours,
        score: goalPop.score, name: goalPop.name, visible: goalPop.t > 0 },
      vig: { t: Math.round(goalVig.t * 1000) / 1000, t0: goalVig.t0, ours: !!goalVig.ours },
      freeze: Math.round(goalFreeze * 1000) / 1000,
      cutinHold: Math.round(cutinHold * 1000) / 1000, paused: !!M.paused, acc: Math.round(acc * 1000) / 1000,
      phase: M.phase, playPhase: play.phase, clock: Math.round((M.clock || 0) * 10) / 10,
      calls: goalCallN, setAt: goalSetSim,
      shake: { t: Math.round(shake.t * 100) / 100, mag: shake.mag, rot: !!shake.rot, queue: goalShakeQ.length },
      slowmo: { t: Math.round(slowmo.t * 1000) / 1000, k: slowmo.k },
      fire: goalFire.length,
      confetti: conf,
      card: { pend: Math.round(goalCardPend * 1000) / 1000, args: goalCardArgs ? goalCardArgs.kind : null },
      celebrate: { stage: goalStage, t: Math.round(goalT * 1000) / 1000, tempo: Math.round(goalTempo() * 1000) / 1000 },
      speed: M.speed,
      count: { ours: goalFxN.ours, theirs: goalFxN.theirs }
    };
  };
  var LEGACY_MENT = { defense: 'defensive', defensive: 'defensive', balanced: 'balanced', attack: 'attacking', attacking: 'attacking', allout: 'allout' };
  M.setTactics = function (t) {
    tactic = t;
    /* v20 ① — 기존 3단 전술 버튼도 터치라인 성향 지시와 같은 상태를 쓴다 */
    var ment = LEGACY_MENT[t];
    if (ment && touch.mentality !== ment) {
      touch.mentality = ment;
      touchCount += 1;
      if (cfg && cfg.onTouch) { cfg.onTouch(M.touchState()); }
    }
    var line = t === 'attack' ? '전술을 공격적으로! 라인을 끌어올립니다!' :
      (t === 'defense' ? '전술을 수비적으로! 라인을 내립니다.' : '균형 전술로 안정을 찾습니다.');
    say(line, 'tactic');
  };
  M.pause = function () {
    M.paused = true;
    /* 컷인이 떠 있는 채로 일시정지하면 오버레이가 메뉴를 덮으므로 함께 걷는다 */
    if (cutinHold > 0) { cutinHold = 0; hideCutin(); }
  };
  M.resume = function (quiet) {
    var wasHalf = !!M.halftime;
    if (M.halftime) { deadTime = 0; }
    M.paused = false;
    M.halftime = false;
    lastT = 0;
    if (wasHalf) { clearGoalShow(); }   /* v97c — 후반 시작과 함께 이전 골 연출 잔상 제거 */
    /* v25 ③ — 후반 시작도 '확실한 킥오프': 반대 팀이 센터에서 시작한다 */
    if (wasHalf) {
      halfNo = 2;
      try { if (DS.Bgm) { DS.Bgm.setHalf(false); } } catch (e) { /* 무시 */ }
      var s2 = firstKickSide === 'home' ? 'away' : 'home';
      resetKickoff(s2, {
        label: '후반 킥오프',
        sub: '후반 시작 · ' + teamShort(s2) + ' 킥오프',
        dur: 1.1
      });
      /* v39 — 하프타임에 바꾼 선수를 후반 시작과 함께 다시 알린다 (패널에 가려 보지 못했을 수 있다) */
      if (subLog.length) {
        var lastSub = subLog[subLog.length - 1];
        banner('🔄 선수 교체', lastSub.out + ' 아웃 ↔ ' + lastSub.inn + ' 인' + (lastSub.pos ? ' · ' + lastSub.pos : ''), 'sub');
        subFx(lastSub, lastSub.p);
      }
      /* v40 — 하프타임 팀 토크: 고른 한마디를 후반 시작 배너·중계로 다시 알리고 효과를 건다 */
      applyTeamTalk();
      /* v47 — 하프타임 팁을 패널에서 보지 못했으면(추천서·교체창 미출력) 후반 시작과 함께 힌트 바로 */
      if (cfg && cfg.tips !== false && !v47.panel) {
        var htip = M.tipFor('half');
        if (htip) { showTipBar(htip); }
      }
      if (!quiet) { say('후반전 시작! 다시 공을 굴립니다.', 'big'); }
      return;
    }
    if (!quiet) { say('후반전 시작! 다시 공을 굴립니다.', 'big'); }
  };
  var autoCards = false;
  var autoT = 5;

  /* 자동 개입 — 모멘텀이 넉넉할 때 손패에서 가장 싼 카드를 알아서 쓴다 */
  function tryAutoCard() {
    if (!M.running || cardUses >= CARD_LIMIT) { return false; }
    if (cutinHold > 0 || play.phase === 'setpiece' || play.phase === 'goal') { return false; }
    var best = null, i, def;
    for (i = 0; i < hand.length; i++) {
      def = DS.cardOf(hand[i].key);
      if (!def || hand[i].readyAt > 0 || momentum < cardCostOf(def)) { continue; }
      if (!best || cardCostOf(def) < cardCostOf(best)) { best = def; }
    }
    if (!best) { return false; }
    return M.playCard(best.key);
  }

  M.setAuto = function (on) {
    autoCards = !!on;
    autoT = 3;
    say(autoCards ? '자동 개입 ON — 상황에 맞춰 전술 카드를 알아서 씁니다.' : '자동 개입 OFF — 직접 카드를 고르세요.', 'tactic');
    return autoCards;
  };
  M.isAuto = function () { return autoCards; };

  M.handState = hudState;
  /* 진단용: 경기 상태 스냅샷 (디버깅 · QA리포트) */
  M.diag = function () {
    var c = ball.carrier;
    return {
      clock: Math.round(M.clock), phase: play.phase, stage: play.stage, kind: ball.kind,
      carrier: c ? c.name : null, carrierSide: c ? c.side : null,
      ballX: Math.round(ball.x * 10) / 10, ballY: Math.round(ball.y * 10) / 10,
      players: players.length,
      home: players.filter(function (p) { return p.side === 'home'; }).length,
      away: players.filter(function (p) { return p.side === 'away'; }).length,
      passes: stats.passes, shots: goalStats.homeShots + goalStats.awayShots,
      counterT: Math.round(play.counterT * 10) / 10, recoverT: Math.round(play.recoverT * 10) / 10,
      setpiece: play.setpiece ? play.setpiece.type : null, timer: Math.round(play.timer * 10) / 10,
      offside: v15 ? { home: v15.offside.home, away: v15.offside.away } : null,
      added: addedTime, clockLabel: clockLabel()
    };
  };
  /* v15 계측: 오프사이드 · 세트피스 · 퇴장 · 추가시간 */
  M.v15 = function () {
    return {
      offside: v15 ? v15.offside : null,
      setpiece: v15 ? v15.setpiece : null,
      reds: v15 ? v15.reds : 0,
      cards: v15 ? v15.cards : 0,
      added: [addedTime.first, addedTime.second],
      clock: clockLabel(),
      sentOff: { home: 11 - players.filter(function (p) { return p.side === 'home'; }).length, away: 11 - players.filter(function (p) { return p.side === 'away'; }).length },
      timeline: v15 ? v15.timeline.slice(-40) : [],
      dbg: v15 ? (v15.dbg || []) : [], chk: v15 ? (v15.chk || 0) : 0, behind: v15 ? (v15.behind || 0) : 0
    };
  };
  M.stop = function () {
    M.running = false;
    cancelAnimationFrame(rafId);
    pkClose(true);                       /* v92 — PK 무대도 함께 닫는다 */
    /* v30 — 골 임팩트·슬로모션·암전 상태를 반드시 닫는다 (다음 경기로 새면 안 됨) */
    goalCutinPend = 0; goalCutinWho = null;
    slowmo = { t: 0, t0: 0, k: 1 };
    fadeFx = { t: 0, t0: 0.5 };
    /* v91 — 골 연출 상태도 닫는다(다음 경기로 새면 안 됨) */
    goalPop = { t: 0, t0: 0, ours: true, word: '', score: '', name: '' };
    goalVig = { t: 0, t0: 0, ours: true };
    goalFreeze = 0; goalShakeQ.length = 0; goalFire.length = 0;
    goalCardPend = 0; goalCardArgs = null;
    SND.ambientOff();
    SND.matchOn(false);
    try { if (DS.Bgm) { DS.Bgm.setIntensity('normal'); DS.Bgm.setHalf(false); DS.Bgm.play('lobby', 0.35); } } catch (e) { /* 무시 */ }
  };
  /* v17 — 음소거 토글 (localStorage 저장) */
  M.toggleMute = function () {
    var m = SND.setMuted(!SND.isMuted());
    return m;
  };
  M.isMuted = function () { return SND.isMuted(); };
  M.audioUnlock = function () { SND.init(); SND.resume(); };
  /* v26 — BGM(bgm.js)이 같은 AudioContext·마스터 게인을 빌려 쓴다(중복 컨텍스트 없음) */
  M.audioBus = function () { return SND.bus(); };
  M.audioState = function () { return SND.audio(); };   /* v56 — 앰비언스 0 · BGM 상태 확인용 */
  /* v56 — 검증용 순간 효과음 트리거 (관중 함성·휘슬·킥만 남겼는지 확인) */
  M.sfx = function (name, a, b) {
    switch (name) {
      case 'cheer': SND.cheer(a, b); return true;
      case 'whistle': SND.whistle(a); return true;
      case 'kick': SND.kick(a); return true;
      case 'pass': SND.pass(); return true;
      case 'groan': SND.groan(); return true;
      default: return false;
    }
  };
  /* v17 QA — 방송 연출 상태 스냅샷 */
  M.broadcast = function () {
    return {
      cam: { x: Math.round(cam.x * 10) / 10, y: Math.round(cam.y * 10) / 10, z: Math.round(cam.z * 1000) / 1000 },
      view: { w: W, h: H },
      goal: { stage: goalStage, t: Math.round(goalT * 100) / 100, cel: cel ? { scorer: cel.scorer.name, corner: cel.corner, joins: cel.joins.length } : null },
      net: Math.round(netFx.t * 100) / 100,
      crowd: { energy: Math.round(crowd.energy * 100) / 100, flashes: crowd.flashes.length },
      sound: { muted: SND.isMuted(), ready: SND.isReady() },
      cmt: { q: cmtQ.length }
    };
  };
  M.stats = function () {
    return {
      passes: stats.passes, tackles: stats.tackles, saves: stats.saves,
      interceptions: stats.interceptions,
      shots: goalStats, cautions: cautions.length, goals: goals.length, minute: minute(),
      momentum: Math.round(momentum), cards: cardUses,
      xg: [Math.round(homeXg * 100) / 100, Math.round(awayXg * 100) / 100],
      shotLog: shotLog.length, aiPosture: aiPosture, secondBalls: v19t.secondBall
    };
  };
  /* v14 검증용: 전술 철학별 실제 플레이 계측값 */
  M.tele = function () {
    return {
      styleHome: styleKeyOf('home'), styleAway: styleKeyOf('away'),
      home: { pass: tele.pass.home, press: tele.press.home, pressHigh: tele.pressHigh.home, swarm: tele.swarm.home, longwin: tele.longwin.home,
        pressProgress: tele.pressY.home.n ? Math.round(tele.pressY.home.sum / tele.pressY.home.n) : 0,
        passDist: tele.passDist.home.n ? Math.round(tele.passDist.home.sum / tele.passDist.home.n * 10) / 10 : 0,
        shots: goalStats.homeShots, tackles: Math.round(stats.tackles), line: Math.round(defLineY('home')), shape: formationOf('home') },
      away: { pass: tele.pass.away, press: tele.press.away, pressHigh: tele.pressHigh.away, swarm: tele.swarm.away, longwin: tele.longwin.away,
        pressProgress: tele.pressY.away.n ? Math.round(tele.pressY.away.sum / tele.pressY.away.n) : 0,
        passDist: tele.passDist.away.n ? Math.round(tele.passDist.away.sum / tele.passDist.away.n * 10) / 10 : 0,
        shots: goalStats.awayShots, line: Math.round(defLineY('away')), shape: formationOf('away') }
    };
  };

  M.subState = function () {
    if (!M.running) { return null; }
    var onPitch = [], bench = [], i;
    for (i = 0; i < players.length; i++) {
      if (players[i].side !== 'home') { continue; }
      onPitch.push({
        id: players[i].player.id, name: players[i].name, role: players[i].role,
        pos: players[i].pos, rating: DS.ratingOf(players[i].player), off: players[i].off
      });
    }
    for (i = 0; i < benchState.length; i++) {
      bench.push({
        id: benchState[i].player.id, name: benchState[i].player.name,
        pos: benchState[i].pos, rating: benchState[i].rating, used: benchState[i].used
      });
    }
    return {
      onPitch: onPitch, bench: bench, subsLeft: M.subsLeft, subsMax: MAX_SUBS,
      minute: minute(), score: M.homeScore + ' : ' + M.awayScore, halftime: M.paused,
      subs: subLog.map(function (s2) { return { min: s2.min, out: s2.out, inn: s2.inn, pos: s2.pos }; })
    };
  };

  /* ── v28 — 수석코치 하프타임 교체 추천서용 스냅샷 ──
     화면(game.js)이 '왜 바꿔야 하는지'를 판단할 수 있도록 전반 실측값을 그대로 넘긴다:
     경기 평점(ratings[]의 누적 평점 — OVR과 다르다) · 체력 · 경고 · 슬롯 적성 · 벤치 OVR. */
  M.adviceState = function () {
    if (!M.running) { return null; }
    var onPitch = [], bench = [], i, q, rq, bw, k, best;
    function bestApt(map) {
      var v = 0;
      for (k in map) {
        if (map.hasOwnProperty(k) && typeof map[k] === 'number' && map[k] > v) { v = map[k]; }
      }
      return v || 1;
    }
    for (i = 0; i < players.length; i++) {
      q = players[i];
      if (q.side !== 'home' || q.off) { continue; }
      rq = ratingOf(q);
      best = bestApt((q.player.apt && typeof q.player.apt === 'object') ? q.player.apt : {});
      onPitch.push({
        id: q.player.id, name: q.name, pos: q.pos, role: q.role,
        number: q.player.number || 0,
        ovr: DS.ratingOf(q.player),
        rating: rq ? Math.round(rq.rating * 10) / 10 : 6.0,
        stam: Math.round(q.stam),
        yellows: q.yellows || 0,
        apt: (q.player.apt && typeof q.player.apt === 'object') ? q.player.apt : {},
        aptSlot: (q.player.apt && typeof q.player.apt[q.pos] === 'number') ? q.player.apt[q.pos] : 5,
        aptBest: best
      });
    }
    for (i = 0; i < benchState.length; i++) {
      bw = benchState[i];
      bench.push({
        id: bw.player.id, name: bw.player.name, pos: bw.pos,
        number: bw.player.number || 0,
        ovr: DS.ratingOf(bw.player),
        apt: (bw.player.apt && typeof bw.player.apt === 'object') ? bw.player.apt : {},
        used: !!bw.used
      });
    }
    return {
      minute: minute(), score: [M.homeScore, M.awayScore],
      subsLeft: M.subsLeft, subsMax: MAX_SUBS,
      subs: subLog.map(function (s2) { return { min: s2.min, out: s2.out, inn: s2.inn, pos: s2.pos }; }),
      onPitch: onPitch, bench: bench, halftime: !!M.halftime
    };
  };

  /* ═════════ v47 — 초보 감독 승부처 전술 팁 ═════════
     M.tipFor('half'|'late') — 첫 호출에 상황을 읽어 팁을 만들고 캐시한다(패널 재렌더 안전).
     하프타임 패널(game.js renderAdvice)은 이 팁을 카드로 그리고 tipPanelMark() 로
     '이미 보여 줬다'를 남긴다 → 후반 시작 때 같은 팁을 한 번 더 띄우지 않는다. */
  function v47Tired() {
    var n = 0, i;
    for (i = 0; i < players.length; i++) {
      if (players[i].side === 'home' && !players[i].off && players[i].stam <= 50) { n++; }
    }
    return n;
  }
  function v47Pick() {
    var diff = M.homeScore - M.awayScore, tired = v47Tired();
    if (tired >= 3) {
      return { tag: '체력 경고', cls: 'tired',
        body: '선발 ' + tired + '명이 체력 50% 이하입니다 — 교체(최대 5명)로 후반을 버티세요' };
    }
    if (diff < 0) {
      /* v51 — 점수 차와 무관하게 '한 점 뒤지는 중'을 쓰던 버그 수정. 0:3 이면 '3점 뒤지는 중'. */
      var back = -diff;
      return { tag: back === 1 ? '한 점 뒤지는 중' : back + '점 뒤지는 중', cls: 'behind',
        body: '지시를 [총공세]로 올리고 게겐프레싱·하프스페이스 카드를 지금 켜세요 — 카드는 16~24초만 갑니다' };
    }
    if (diff > 0) {
      return { tag: '리드 지키는 중', cls: 'ahead',
        body: '[수비]로 내리고 파이브백 수비·오프사이드 트랩으로 잠그세요 — 역습 한 방이 더 편합니다' };
    }
    return { tag: '팽팽한 승부', cls: 'level',
      body: '카드는 16~24초 승부처용 — 70분 이후 동점일 때 아껴 쓰면 한 방이 됩니다' };
  }
  /* v47 — 하프타임과 후반 팁이 같은 상황이면 같은 문장이 두 번 나오지 않게 후반용 문구로 바꾼다 */
  var V47_LATE_SAME = {
    '팽팽한 승부': '이제 카드를 쓸 시간입니다 — 게겐프레싱이나 하프스페이스로 한 방을 노려보세요',
    '리드 지키는 중': '리드 유지 — 지금부터 압박을 낮추고 파이브백으로 라인을 내려 시간을 드세요'
  };
  /* v51 — 뒤지는 상황은 점수 차에 맞는 후반 문구를 만든다(0:3 인데 '한 점 차'가 나가던 문제) */
  function v47LateBody(tag) {
    if (tag === '한 점 뒤지는 중') {
      return '아직 한 점 차 — 지금부터 조커·세트피스로 승부를 걸 시간입니다. 70분 전에 한 번 더 밀어붙이세요';
    }
    var m = /^(\d+)점 뒤지는 중$/.exec(tag || '');
    if (m) {
      return '아직 ' + m[1] + '점 차 — 지금부터 조커·세트피스로 추격할 시간입니다. 70분 전에 한 번 더 밀어붙이세요';
    }
    return V47_LATE_SAME[tag] || '';
  }
  M.tipFor = function (when) {
    if (!M.running) { return null; }
    if (cfg && cfg.tips === false) { return null; }
    var slot = when === 'late' ? 'late' : 'half';
    if (v47[slot]) { return v47[slot]; }
    if (v47.count >= 2) { return null; }
    var tip = v47Pick();
    if (slot === 'late' && v47.half && v47.half.tag === tip.tag) {
      var late = v47LateBody(tip.tag);
      if (late) { tip = { tag: tip.tag, cls: tip.cls, body: late }; }
    }
    v47[slot] = tip;
    v47.count += 1;
    return tip;
  };
  M.tipPanelMark = function () { if (v47.half) { v47.panel = true; } };
  M.setTips = function (on) {
    if (!cfg) { return; }
    cfg.tips = !!on;
    if (!on) { hideTipBar(); }
  };
  M.hideTip = function () { hideTipBar(); };
  M.tipReset = function () { v47Reset(); hideTipBar(); };
  function showTipBar(tip) {
    var el = document.getElementById('m-tip47');
    if (!el || !tip) { return false; }
    el.className = 'm-tip47 on ' + (tip.cls || '');
    el.innerHTML = '<b>💡 ' + tip.tag + '</b><span>' + tip.body + '</span>' +
      '<button class="mt-x" data-act="tipclose" aria-label="팁 닫기">✕</button>';
    say('💡 초보 팁 — ' + tip.tag + ' · ' + tip.body, 'tactic');
    tipTimer = 14;
    return true;
  }
  function hideTipBar() {
    var el = document.getElementById('m-tip47');
    if (el) { el.className = 'm-tip47'; el.innerHTML = ''; }
    tipTimer = 0;
  }
  M.v47 = function () {
    return { count: v47.count, half: v47.half ? v47.half.tag : '', late: v47.late ? v47.late.tag : '',
      panel: v47.panel, tips: !(cfg && cfg.tips === false), bar: tipTimer > 0 };
  };

  /* ═════════════ v106 — 비서(한하늘) 경기 중 돌발 제보 ═════════════
     후반 55~75분 사이 경기당 최대 1회, 상단 배너로 짧은 제보 + [전술 적용] 원터치.
     · 무시하거나 12초가 지나면 자동으로 사라지고 배속·시뮬은 멈추지 않는다.
     · 상대 측면(좌/우)이 지쳤으면 그 쪽 돌파를, 아니면 점수 상황에 맞는 지시를 권한다.
     · [전술 적용]은 실제 터치라인 지시(M.setTouch)를 바꾼다 — 화면 지시 줄·세이브도 같이 갱신된다. */
  var v106sec = { fired: 0, min: -1, sug: null, applied: 0, at: 0, timer: 0 };
  function v106SecReset() { v106sec = { fired: 0, min: -1, sug: null, applied: 0, at: 0, timer: 0 }; hideSecReport(); }
  function hideSecReport() {
    var el = document.getElementById('m-secrep');
    if (el) { el.className = 'm-secrep'; el.innerHTML = ''; }
    v106sec.timer = 0;
  }
  function v106SecPick() {
    var i, q, worst = null, worstStam = 101, side = 'left';
    for (i = 0; i < players.length; i++) {
      q = players[i];
      if (q.side !== 'away' || q.off || isGK(q)) { continue; }
      if (q.stam < worstStam) { worstStam = q.stam; worst = q; }
    }
    if (worst && worstStam <= 62) {
      side = worst.x < WORLD_W / 2 ? 'left' : 'right';
      var sideKo = side === 'left' ? '왼쪽' : '오른쪽';
      var isFull = !!(worst.pos && /B$/.test(worst.pos));
      var who = isFull ? (sideKo + ' 풀백이') : (sideKo + ' 측면이');
      return {
        focus: side, mentality: (M.homeScore - M.awayScore < 0) ? 'attacking' : null,
        tag: '측면 돌파',
        body: '감독님, 상대 ' + who + ' 이제 걸어다닙니다! ' + sideKo + ' 측면 돌파로 바꿀까요?',
        why: '상대 ' + (worst.name || '') + ' 체력 ' + Math.round(worstStam) + '%'
      };
    }
    /* 지친 상대 수비가 없으면 점수 상황에 맞는 한 수를 권한다 */
    var diff = M.homeScore - M.awayScore;
    if (diff < 0) {
      return { focus: 'balance', mentality: 'attacking', tag: '총공세',
        body: '감독님, 시간은 아직 있습니다! [공격적]으로 올려 한 번 몰아붙일까요? 관중석도 그걸 원합니다.', why: diff + '골 뒤지는 중' };
    }
    if (diff > 0) {
      return { focus: 'balance', mentality: 'defensive', tag: '리드 지키기',
        body: '감독님, 지금 이기고 있습니다. [수비적]으로 내려서 자물쇠를 채울까요?', why: diff + '골 리드' };
    }
    return { focus: 'balance', mentality: 'attacking', tag: '한 방',
      body: '감독님, 동점입니다. 한 번만 더 밀면 이 경기는 우리 겁니다. [공격적]으로 갈까요?', why: '동점' };
  }
  function showSecReport(sug) {
    var el = document.getElementById('m-secrep');
    if (!el || !sug) { return false; }
    var nm = (cfg && cfg.secretary && cfg.secretary.name) ? cfg.secretary.name : '비서';
    el.className = 'm-secrep on';
    el.innerHTML = '<div class="msr-face"></div><div class="msr-tx"><b>🔔 ' + esc0(nm) + ' 제보 · ' + esc0(sug.tag) + '</b>' +
      '<span>' + esc0(sug.body) + '</span></div>' +
      '<button class="msr-go" data-act="secrep">전술 적용</button>' +
      '<button class="msr-x" data-act="secrepclose" aria-label="제보 닫기">✕</button>';
    if (cfg && cfg.secretary && cfg.secretary.art) {
      var f = el.querySelector('.msr-face');
      if (f) { f.style.backgroundImage = 'url("' + cfg.secretary.art + '")'; }
    }
    v106sec.timer = 12;
    say('🔔 비서 제보 — ' + sug.body, 'tactic');
    return true;
  }
  function esc0(s) {
    return String(s == null ? '' : s).replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;');
  }
  function v106SecTick(dt) {
    if (v106sec.timer > 0) {
      v106sec.timer -= dt;
      if (v106sec.timer <= 0) { hideSecReport(); }
    }
    if (!M.running || M.paused || v106sec.fired) { return; }
    if (!halftimeDone) { return; }
    var mn = minute();
    if (mn < 55 || mn > 75) { return; }
    /* 한 경기 1회 — 55분을 넘기면 8분 안에 한 번은 띄운다 */
    if (Math.random() > 0.02) { return; }
    var sug = v106SecPick();
    if (!sug) { return; }
    v106sec.fired = 1;
    v106sec.min = mn;
    v106sec.sug = sug;
    showSecReport(sug);
  }
  M.applySecReport = function () {
    var s = v106sec.sug;
    if (!s) { return false; }
    M.setTouch('focus', s.focus);
    if (s.mentality) { M.setTouch('mentality', s.mentality); }
    v106sec.applied = 1;
    hideSecReport();
    var i, q;
    for (i = 0; i < players.length; i++) {
      q = players[i];
      if (q.side === 'home' && !q.off && !isGK(q)) { bubbleUnique(q, '📣 ' + s.tag, '#c8f169', 1.4); fxRing(q, '#c8f169', 0.7); break; }
    }
    say('📣 비서 제보를 받아들였습니다 — ' + s.tag + ' 지시 적용.', 'tactic');
    return true;
  };
  M.dismissSecReport = function () { hideSecReport(); return true; };
  /* v106 QA — 비서 제보를 지금 강제로 띄운다(검수 하네스 전용) */
  M.secReportNow = function () {
    var sug = v106SecPick();
    if (!sug) { return null; }
    v106sec.fired = 1; v106sec.min = minute(); v106sec.sug = sug;
    showSecReport(sug);
    return { tag: sug.tag, body: sug.body, focus: sug.focus, mentality: sug.mentality, at: minute() };
  };
  M.v106 = function () {
    return { fired: v106sec.fired, min: v106sec.min, applied: v106sec.applied,
      sug: v106sec.sug ? { tag: v106sec.sug.tag, focus: v106sec.sug.focus, mentality: v106sec.sug.mentality } : null,
      bar: v106sec.timer > 0, startCond: (cfg && cfg.v42 && cfg.v42.startCond) || 0,
      cond: players.filter(function (q) { return q.side === 'home'; }).map(function (q) { return { id: q.player && q.player.id, cond0: q.cond0, stam0: Math.round(q.stam) }; }) };
  };

  /* ── v39 — 교체 인/아웃 연출 ──
     유저 제보: 경기 중·하프타임 교체가 피치에서 조용히 바뀌어 바꿔진 줄 몰랐다.
     이제 (①) 중계 배너 ② 컷인 카드 ③ 나가는 선수 자리의 파동·들어오는 선수의 링/말풍선
     ④ 교체 기록(subLog — 하프타임 패널에도 표시)을 남긴다. */
  var subLog = [];
  function subCutin(info) {
    var host = document.getElementById('m-cutin');
    if (!host) { return; }
    var mySeq = ++cutinSeq;
    cutinHold = 1.25;
    host.innerHTML =
      '<div class="cutin scutin" style="--cc:#4aa8e0">' +
      '<div class="cutin-lines"></div>' +
      '<div class="cutin-art"><span class="sub-badge">' +
      '<svg viewBox="0 0 120 120" width="100%" height="100%" aria-hidden="true">' +
      '<path d="M30 40h48l-12-12" fill="none" stroke="#9fe8ff" stroke-width="7" stroke-linecap="round" stroke-linejoin="round"/>' +
      '<path d="M90 80H42l12 12" fill="none" stroke="#4aa8e0" stroke-width="7" stroke-linecap="round" stroke-linejoin="round"/>' +
      '<circle cx="30" cy="40" r="9" fill="#eaf6ff"/><circle cx="90" cy="80" r="9" fill="#eaf6ff"/>' +
      '</svg></span></div>' +
      '<div class="cutin-body">' +
      '<div class="cutin-tag">SUBSTITUTION · ' + info.min + "'</div>" +
      '<div class="cutin-name"><em class="so">OUT</em> ' + info.out + '</div>' +
      '<div class="cutin-en">IN — ' + info.inn + (info.pos ? ' · ' + info.pos : '') + '</div>' +
      '<div class="cutin-live"><i></i>새 선수가 피치로 들어섭니다</div>' +
      '</div></div>';
    host.classList.add('on');
    global.setTimeout(function () {
      if (mySeq !== cutinSeq) { return; }
      hideCutin();
    }, 1900);
  }
  function subFx(info, newP) {
    /* 나가는 선수 자리에서 사라지는 파동 */
    spawnPart({ kind: 'wave', x: info.x, y: info.y, t0: 0.55, size: 8, color: 'rgba(160,214,255,.9)', a0: 0.8, flat: 0.45 });
    fxSparks(info.x, info.y, 8, '#9fd8ff', 7);
    if (!newP) { return; }
    fxRing(newP, '#4aa8e0', 1.8);
    fxSparks(newP.x, newP.y, 12, '#bfe8ff', 9);
    newP.glow = Math.max(newP.glow || 0, 2.2);
    newP.skillT = Math.max(newP.skillT || 0, 1.6);
    setPose(newP, 'run', 0.45);
    bubbleUnique(newP, '🔄 IN!', '#9fe8ff', 1.8);
  }
  function subAnnounce(info, newP) {
    banner('🔄 선수 교체', info.out + ' 아웃 ↔ ' + info.inn + ' 인' + (info.pos ? ' · ' + info.pos : ''), 'sub');
    subFx(info, newP);
    say(U.josa(info.out, '이/가') + ' 나가고 ' + U.josa(info.inn, '이/가') + ' 들어옵니다. (' + info.min + "' 교체)", 'tactic');
  }

  M.substitute = function (inId, outId) {
    if (!M.running || M.subsLeft <= 0) { return false; }
    var outP = null, inB = null, i;
    for (i = 0; i < players.length; i++) {
      if (players[i].side === 'home' && players[i].player.id === outId) { outP = players[i]; }
    }
    for (i = 0; i < benchState.length; i++) {
      if (benchState[i].player.id === inId && !benchState[i].used) { inB = benchState[i]; }
    }
    if (!outP || !inB) { return false; }
    var newP = mkPlayer('home', inB.player, cfg.homeKit, outP.role, outP.pos, outP.baseX / 1, outP.baseY * 1);
    /* v61 — 슈퍼 서브: 교체 투입 시각을 기억해 후반에 스피드·결정력 보너스를 받는다 */
    newP.subbedIn = minute();
    /* v80 — 노련한 경기 조율: 30세 이상 베테랑이 후반 60분 이후 투입되면
       부족한 체력을 메우고 경기 운영(패스·자리선정)이 안정된다. 호진님: "후반 교체 조커". */
    if ((newP.player.age || 0) >= 30) {
      newP.vetSub = true;
      if (minute() >= 60) {
        newP.stam = Math.max(newP.stam || 0, 82);
        say('🎖 노련한 경기 조율 — ' + short(inB.player.name) + ' 투입, 후반을 운영합니다.', 'tactic');
      }
    }
    if (pbOf(newP).subSpd > 0) { v61t.subSup += 1; }
    newP.baseX = outP.baseX; newP.baseY = outP.baseY;
    newP.zone = zoneFor(outP.pos, outP.baseY, 'home');
    newP.x = outP.x; newP.y = outP.y; newP.tx = outP.x; newP.ty = outP.y;
    var idx = players.indexOf(outP);
    players.splice(idx, 1, newP);
    inB.used = true;
    M.subsLeft--;
    for (i = 0; i < ratings.length; i++) {
      if (ratings[i].id === outId) {
        ratings[i].rating = clamp(ratings[i].rating - 0.3, 3.5, 10);
        ratings[i].subbedOut = true;
      }
    }
    ratings.push({
      id: inB.player.id, name: inB.player.name, role: outP.role, pos: outP.pos,
      goals: 0, assists: 0, rating: 6.0, mvp: false
    });
    if (ball.carrier === outP) { ball.carrier = null; ball.kind = 'idle'; ball.x = outP.x; ball.y = outP.y; }
    for (i = 0; i < players.length; i++) {
      if (players[i].mark === outP) { players[i].mark = null; }
    }
    charge(2);
    say('🔁 교체! ' + short(outP.name) + ' 나가고 ' + short(inB.player.name) + ' 투입됩니다. (' + minute() + "')", 'tactic');
    /* v39 — 교체 연출 (인/아웃이 눈에 띄게) */
    var subInfo = {
      out: short(outP.name), inn: short(inB.player.name), pos: outP.pos,
      min: minute(), x: outP.x, y: outP.y, p: newP
    };
    subLog.push(subInfo);
    if (subLog.length > 8) { subLog.shift(); }
    subAnnounce(subInfo, newP);
    if (!M.halftime) { subCutin(subInfo); }
    return true;
  };

  /* ─────────────────────────  레이아웃  ───────────────────────── */
  M.resize = resize;
  /* v21b ③ — 폰트·사이드바 높이가 늦게 확정되면 피치가 빈틈이나 오버플로를 남긴다.
     경기장 컬럼의 실제 크기가 바뀔 때마다 한 번 더 맞춘다. */
  var roCol = null, roTimer = 0;
  function watchColumn() {
    if (roCol || !global.ResizeObserver || !canvas) { return; }
    var col = canvas.parentNode && canvas.parentNode.parentNode;
    if (!col) { return; }
    roCol = new global.ResizeObserver(function () {
      if (roTimer) { return; }
      roTimer = global.setTimeout(function () { roTimer = 0; resize(); }, 50);
    });
    roCol.observe(col);
  }
  function resize() {
    if (!canvas) { return; }
    watchColumn();
    /* v21b ③ — 피치는 16:9를 유지하고, 높은 화면에서 남는 아래 공간은
       '선발 11인 체력·평점' 바에 넘긴다 (예전에는 캔버스가 중간 높이에 멈춰
       아래에 큰 빈 배경이 남았다). */
    var wrap = canvas.parentNode;
    var col = wrap.parentNode;
    var colW = Math.max(320, Math.round(wrap.getBoundingClientRect().width));
    var square = document.getElementById('m-squad');
    var wrapH = 0;
    if (col && col.className && String(col.className).indexOf('m-pitch-col') >= 0) {
      var stacked = false;
      try { stacked = global.getComputedStyle(col.parentNode).flexDirection === 'column'; } catch (e) { stacked = false; }
      var colH = Math.max(180, Math.round(col.getBoundingClientRect().height));
      var ratioH = Math.max(180, Math.round(colW * 9 / 16));
      var useStrip = !stacked && !!square && (colH - ratioH >= 118);
      if (square) { square.classList.toggle('off', !useStrip); }
      wrapH = stacked ? ratioH : (useStrip ? ratioH : colH);
      wrap.style.height = wrapH + 'px';
    }
    var rect = wrap.getBoundingClientRect();
    W = Math.max(320, Math.round(rect.width));
    H = Math.max(180, Math.round(rect.height));
    dpr = Math.min(2, global.devicePixelRatio || 1);
    canvas.width = Math.round(W * dpr);
    canvas.height = Math.round(H * dpr);
    canvas.style.width = W + 'px';
    canvas.style.height = H + 'px';
    ctx = canvas.getContext('2d');
    if (!ctx) { return; }
    ctx.setTransform(dpr, 0, 0, dpr, 0, 0);
    ctx.imageSmoothingEnabled = true;
    /* 가로 피치 — 스타디움 이미지가 캔버스를 꽉 채운다 */
    field = { x: 0, y: 0, w: W, h: H };
    SPR_H = Math.round(clamp(H * 0.084, 20, 42));   /* v8: v7(0.168)의 정확히 절반 크기 */
    isoCalc();                                      /* v63 — 사선 투영 배율은 캔버스 크기에 종속 */
    if (camMode === 'full') { cam.z = CAM_Z_FULL; }
    else if (!(cam.z >= CAM_Z_FULL + 0.0005)) { cam.z = CAM_Z0; }
    camClampToView();
    loadPitchImage();
    buildPitchLayer();
  }

  var pitchTries = 0;
  function loadPitchImage() {
    if (pitchImg || pitchTries >= 4) { return; }
    pitchTries++;
    var img = new global.Image();
    img.onload = function () {
      pitchImg = img;
      buildPitchLayer();
      if (M.running) { draw(); }
    };
    img.onerror = function () {
      pitchImg = null;
      if (pitchTries < 4) { global.setTimeout(loadPitchImage, 3000); }
    };
    img.src = 'assets/stadium-pitch.png';
  }
  /* 페이지가 뜨자마자 피치 이미지를 미리 받아 둔다 (경기 시작 시 대기 없음) */
  loadPitchImage();

  /* ═════════════ v84 — 골대 크기 · 골인 연출 · 그물망 출렁임 ═════════════
     호진님 지시: "골대가 선수·공에 비해 아쉽다(특히 844×390 사선 뷰). 공이 골망 안쪽까지
     들어가는 게 안 보이고, 그물이 출렁이는 느낌도 약하다."
     ① 골대: 폭 10.76 → 15.2 월드(반폭 7.6) · 높이 계수 0.40 → 0.46 · 그물 깊이 2.9 → 5.4.
        (844×390 사선 뷰 기준 골문 화면 폭 약 30 → 43px · 그물 상자 깊이 8 → 15px)
     ② 판정 = 렌더: 슛 조준(온타깃/빗나감/골포스트)·골포스트 타격·골키퍼 각도 클램프·공의
        골망 진입 경계가 모두 goalMouth()/V84 하나를 본다. 골문 밖으로 조준된 슛은 골이 되지 않는다.
     ③ 골인: 득점 순간 공은 골라인에서 멈추지 않고 그물 안쪽까지 날아가고(ball.kind='net'),
        그물에 닿으면 속도가 죽어 잔디 위로 떨어진다. 그물 메쉬는 매 프레임 변형해 그려 출렁임이
        선으로 또렷하게 보인다. */
  var V84 = {
    on: true,
    halfW: 7.6,             /* 골문 반폭(월드) — 기존 5.38. 박스(20.35~79.65) 안에 넉넉히 들어간다 */
    hK: 0.46,               /* 골대 높이 = 골문 폭 × hK (기존 0.40) */
    netD: 5.4 * PITCH_K,              /* 그물 깊이(월드) — 기존 2.9. 공 하나가 들어가 굴러도 남는 상자 */
    entrySpd: 0.80,         /* 골라인 통과 순간 속도 계승 비율 */
    netDrag: 9.6,           /* 그물에 닿은 뒤 수평 감속 */
    netFall: 132,           /* 그물에 닿은 뒤 낙하 중력 */
    ripT: 1.75,             /* 그물 출렁임 지속(초) */
    ripAmp: 2.30,           /* 그물 출렁임 최대 변형(월드) */
    soloDist: 34 * PITCH_K,           /* 단독 찬스 판정 — 골문 34 이내 */
    soloLane: 2.9 * PITCH_K, /* 골문까지 이 거리 안에 수비수가 없으면 길이 열렸다 */
    soloShot: 0.90,         /* 단독 찬스에서 슈팅을 고르는 하한 확률 */
    boxAcc: 0.085,          /* 박스 안·마크가 비었을 때 온타깃 보정 */
    soloAcc: 0.055,         /* 단독 찬스 온타깃 보정 */
    accCap: 0.93,           /* 온타깃 확률 상한(기존 0.90) */
    boxXgK: 0.90,           /* 위 보정으로 늘어난 득점을 상쇄하는 박스 슛 xG 계수 */
    postK: 0.32             /* 빗나간 슛 중 골대(포스트·크로스바)를 맞는 비율 — v83과 동일 */
  };
  /* ═════════════ v96d — 오픈 찬스·단독 찬스의 백패스·엉뚱한 패스 금지 ═════════════
     호진님: "적팀들도 우리팀과 똑같은거지? 왜 우리 수비가 없는데 슛을 안쏘고 백패스를 해?"
             "분명 볼을 잡고 오픈찬스인데 이상한곳으로 패스를 해"
             "공격을 하다가 내 진영으로 백패스를 하는것도 웃겨" ("중간에서 볼 돌릴때는 상관없는데")
     ① 단독·오픈 찬스: 뒤·옆 패스 금지. 골문 앞 더 좋은 위치(나보다 4 이상 가깝고 마크 없는)
        동료에게 찔러 주는 킬패스만 허용하고, 없으면 골문 방향 전진 드라이브.
     ② 슛 사거리: V84.soloDist(34)와 shootRange(28) 사이 28~34 구간에서도 슛을 판단한다.
        단 26 밖은 무리한 장거리 슛 대신 드라이브로 좁힌 뒤 26 안에서 확실히 때린다.
     ③ 공격 전개 깊이(진행도 > 0.62)에서 자기 진영(< 0.48)으로 크게 되돌리는 백패스 금지.
        중원(0.48~0.62)에서의 볼 돌리기는 그대로 허용한다.
     ④ v82 순환 패스의 '앞이 막혔다' 판정이 단독·오픈 찬스에서까지 백패스 가산을 주던 것을 막는다. */
  var V96D = {
    on: true,
    killFwd: 4.0,         /* 킬패스: 나보다 골문에 이만큼(4) 이상 가까운 동료만 */
    killOpen: 3.2,        /* 킬패스: 가까운 수비수가 이만큼(3.2) 떨어진 동료만 */
    soloSureD: 26,        /* 단독 찬스 — 이 거리 안이면 슛을 거의 확정 */
    soloSure: 0.97,
    soloDriveD: 26,       /* 단독 찬스 — 26 밖(26~34)은 장거리 대신 전진 드라이브 */
    soloFarShotK: 0.12,   /*  그래도 가끔은 중거리를 때린다 */
    soloFarShot: 0.30,
    openShotD: 20,        /* 오픈 찬스 — 이 거리 안에서 슈팅 라인이 열려 있으면 슛 하한 */
    openShot: 0.55,
    ownBackFrom: 0.62,    /* 공격 전개 깊이(진행도) — 이 위에서 */
    ownBackTo: 0.48,      /* 자기 진영(진행도) — 이 아래로 크게 되돌리는 패스 금지 */
    endAtkProg: 0.75,     /* ⑤ 종료 휘슬 보류 — 공격 중(공라인 30유닛 이내 = 진행도 0.75) */
    endBallD: 30,         /* ⑤ 종료 휘슬 보류 — 공이 공라인 30유닛 이내(리바운드·크로스 도착 전) */
    endHoldMax: 18        /* ⑤ 공격·세트피스로 미룬 종료의 상한(시뮬레이션 초) */
  };
  function blankV96D() {
    return { solo: 0, soloShot: 0, soloDrive: 0, soloKill: 0, soloNone: 0, soloPass: 0, soloSkip: 0,
      open: 0, openShot: 0, openDrive: 0, openKill: 0, openPass: 0, openSkip: 0,
      circBackBlocked: 0, backPickBlocked: 0, wideBlocked: 0,
      ownBackCand: 0, ownBack: 0, backPathCand: 0, backPathBlocked: 0, soloBadPass: 0, last: [],
      endHold: 0, endHoldGoal: 0, endHoldSP: 0, endHoldAtk: 0, endHoldBall: 0, endHoldMax: 0 };
  }
  var v96dt = blankV96D();
  var v96dEndStart = 0;          /* v96d ⑤ — 종료가 미뤄지기 시작한 simTime */
  var v96dHoldLast = false;      /* v96d ⑤ — 마지막 종료 판정 결과(하네스가 부작용 없이 읽는다) */
  /* ═════════════ v98 — 반칙 사유·프리킥 거리 분기 · 세부 스탯 5종 · 포지션별 평점 ═════════════
     호진님 요청·승인 7건 중 경기 엔진 쪽 5건.
       ① 반칙을 실제 축구처럼 경기당 6~12회로 올리고, 무슨 반칙인지(백태클·유니폼 잡기…)를
          상황 배너·말풍선·중계·경고/퇴장 카드에 함께 적는다.
       ② 프리킥을 거리로 둘로 나눈다 — 가까우면(≤36월드 ≈ 24.5m) 수비벽을 세우고 직접 감아차기,
          중원~공격 진영(36~70)은 박스로 띄우는 크로스(헤더·세컨볼 경합), 자기 진영 깊숙(>70)은
          짧은 재개 패스.
       ③ 세부 스탯 5종(pas·drb·cro·phy·fin)을 패스·돌파·크로스·경합·마무리에 1:1로 연결.
       ⑦ 평점을 포지션별 기여(선방·태클·차단·블록·클린시트 / 패스·키패스·탈취)로 공평하게 준다.
     V98.on 을 끄면 v97c 동작(반칙 0.20~0.34 · 직접 프리킥 30 · 골 가점 위주 평점)으로 돌아간다. */
  var V98 = {
    on: true,
    /* ① 반칙 */
    foulOn: true,
    foulBase: 0.30,        /* 태클 상황 → 반칙 기본 확률(v97c 0.20) */
    foulBox: 0.06,         /* 박스 안 가산 */
    foulTough: 0.05,       /* 거친 선수(tough<4) 가산 */
    foulMax: 0.46,
    foulGap: 0.9,           /* 몸싸움 반칙 판정 간격(같은 수비수, 초) */
    foulDuel: 0.22,         /* 압박이 붙는 순간의 반칙 확률(박스 안 1.5배) */
    pkP: 0.30,             /* 박스 안 반칙 중 PK 로 이어지는 비율 */
    cardY: 0.24,           /* 반칙 → 경고 */
    cardRbox: 0.055,       /* 박스 안 반칙 → 다이렉트 퇴장 */
    cardR3: 0.035,         /* 공격 3분의 1 반칙 → 다이렉트 퇴장 */
    cardR: 0.012,          /* 그 외(중원·자기 진영) */
    /* ② 프리킥 거리 */
    fkOn: true,
    fkDirectD: 36,         /* 직접 슛 사거리(월드) — 154월드 = 105m 이므로 약 24.5m */
    fkCrossD: 70,          /* 이보다 멀면(자기 진영 깊숙) 크로스 대신 짧은 재개 */
    /* ③ 세부 스탯 */
    subOn: true,
    /* ⑦ 평점 */
    rateOn: true
  };
  function blankV98() {
    return {
      fouls: { home: 0, away: 0 }, cards: { home: 0, away: 0 }, pk: { home: 0, away: 0 },
      reasons: {}, lastFoul: null, duelRoll: 0,
      fkDirect: { home: 0, away: 0 }, fkCross: { home: 0, away: 0 }, fkShort: { home: 0, away: 0 },
      fkDist: { home: [], away: [] }, lastFk: null,
      sub: { pas: 0, drb: 0, cro: 0, phy: 0, fin: 0 },
      ab: { passTry: { home: 0, away: 0 }, passOk: { home: 0, away: 0 },
        pass2Try: { home: 0, away: 0 }, pass2Ok: { home: 0, away: 0 },
        dribTry: { home: 0, away: 0 }, dribOk: { home: 0, away: 0 },
        crossTry: { home: 0, away: 0 }, crossOk: { home: 0, away: 0 },
        duelTry: { home: 0, away: 0 }, duelWin: { home: 0, away: 0 },
        airTry: { home: 0, away: 0 }, airWin: { home: 0, away: 0 },
        passSpill: { home: 0, away: 0 },
        shotTry: { home: 0, away: 0 }, shotOn: { home: 0, away: 0 } },
      rate: [], lastRate: null
    };
  }
  var v98t = blankV98();
  /* ═════════ v86 — 팀컬러별 골킥: 하프라인 롱 골킥 vs 짧은 후방 빌드업 ═════════
     호진님: "골킥으로 한번에 중앙선까지 가는게 없네" / "그것도 팀컬러 아냐?" /
             "티키타카, 점유율, 빌드업 아닌이상?"
     →  티키타카 · 점유율 · 후방 빌드업 팀은 CB·LB·RB·DM에게 짧게 땅볼(주력 75~78%),
        나머지 팀(균형·역습·롱볼·압박·공격적 …)은 하프라인 부근의 미드필더·공격수를 향해
        포물선 롱 골킥(주력 73~75%). 반대 선택도 상황에 따라 20~25% 섞는다(v86DecideWay).
        어느 팀인지는 코드에 실제로 있는 팀 정체성(전술 철학 · 감독 3축 · 덱의 전술 카드 ·
        터치라인 지시)으로만 판정한다 — goalKickProfile(). */
  var V86 = {
    on: true,
    /* ── 팀컬러 판정 ── */
    buildScore: 3,          /* 이 점수 이상이면 '빌드업 팀' → 짧은 골킥 */
    wStyle: 3,              /* 전술 철학이 티키타카 */
    wPoss: 2,               /* 감독 3축의 수비/압박 스타일이 '점유 조르기' */
    wShort: 1,              /* 합쳐진 짧은 패스 성향(shortBias ≥ 1.0) */
    wNoLong: 1,             /* 롱볼 성향 억제(longBias ≤ −0.7) */
    wDirect: -3,            /* 전술·3축이 '직선 롱볼' — 그러면 무조건 길게 */
    wLong: -1,              /* 롱볼 성향 강함(longBias ≥ 1.0) */
    wCard: 1,               /* 덱에 후방 빌드업·티키타카·인버티드 풀백 카드 */
    cardMinShort: 0.9,      /* 단, 카드는 이미 짧은 패스 팀일 때만 확인용 가산(기본 덱만으로 갈리지 않게) */
    wAllOut: -1,            /* 터치라인: 최대 압박 + 총공세 */
    wCtacPress: -1,         /* 커스텀 전술 지시의 압박 슬라이더 75+ */
    /* ── 롱 골킥 ── */
    longDrop: 58 * PITCH_K, /* 낙하 지점 — 자기 골라인에서 58월드(하프라인 = MID_Y) */
    longDropJit: 7 * PITCH_K,       /* 낙하 지점 앞뒤 흔들림(±) */
    longSideJit: 9,         /* 낙하 지점 좌우 흔들림(±) */
    longSpeed: 52 * PITCH_K,        /* 발끝 속도(월드/초) — 하프라인까지 약 1.0초 */
    longArriveZ: 1.6,       /* 목표 지점 도착 높이(월드) — 살짝 떠서 떨어지며 경합 */
    longMeetT: 2.4,         /* 리시버가 낙하지점으로 달려가는 시간(초) */
    contestOff: 6 * PITCH_K,        /* 낙하 지점에 상대가 붙는 간격(월드) */
    contestN: 1,            /* 낙하 지점에 붙는 상대 인원(골킥 점유율 50% 근처로) */
    airSkipZ: 2.6,          /* 이 높이 위로 뜬 롱 골킥은 지상에서 걷어차일 수 없다 */
    /* ── 혼합 비중 (v86b) — '무조건 짧게/무조건 길게'가 아니라 주력 + 반대도 섞는다 ── */
    mixMain: 0.78,          /* 주력 스타일 비중(티키타카·점유 = 짧게 / 그 외 = 길게) */
    mixBuildLong: 0.15,     /* 빌드업 팀이 잔잔할 때 롱 골킥을 섞는 비중 */
    mixBuildLongHot: 0.26,  /* 상대 압박이 거세거나 전방이 열렸을 때 빌드업 팀의 롱 비중 */
    mixLongShort: 0.18,     /* 롱 골킥 팀이 짧게 섞는 기본 비중 */
    mixLongShortOpen: 0.25, /* 수비수 주변이 완전히 비었을 때 롱 골킥 팀의 짧은 비중 */
    hotPressR: 24 * PITCH_K,        /* '거센 압박' 판정 — 공 주변 이 반경 */
    hotPressN: 2,           /* 이 인원 이상이면 압박이 거세다 */
    openShort: 9.0,         /* '수비수가 프리' 판정 — 짧은 후보의 여유 공간 */
    openFront: 13.0 * PITCH_K,      /* '전방이 열렸다' 판정 — 하프라인 후보의 여유 공간 */
    /* ── 짧은 골킥 탈출(막혔을 때) ── */
    trapR: 26 * PITCH_K,            /* 공 앞 이 거리 안에 상대가 */
    trapN: 3,               /* 이만큼 있으면 전방 압박에 갇힌 것으로 본다 */
    trapOpen: 4.2           /* 짧은 후보의 여유 공간이 이보다 좁으면 탈출 롱킥 */
  };
  var v86t = { n: 0, longN: 0, shortN: 0, escape: 0, mainN: 0, mixN: 0, last: null, log: [] };
  /* v92 — PK 직접 차기 계측(자동/직접·골/선방/실패) */
  var v92t = { auto: 0, direct: 0, goal: 0, save: 0, miss: 0, last: null };
  function goalHalfW() { return V84.halfW; }
  function goalMouthX0() { return 50 - V84.halfW; }
  function goalMouthX1() { return 50 + V84.halfW; }
  /* 크로스바 높이(월드 z) — 그리기(isoGoalGeom)와 같은 계산 */
  function goalBarWorld() {
    var f0 = isoScreen(ISO_PITCH.goalX0, 0), f1 = isoScreen(ISO_PITCH.goalX1, 0);
    var gw = Math.hypot(f1.x - f0.x, f1.y - f0.y) || 1;
    var zpxPer = depthPx(1) || 1;
    return (gw * V84.hK) / zpxPer;
  }
  /* v84 — 슛 조준 x. 골문(goalMouthX0~X1) 안쪽/바깥을 정확히 겨냥한다 */
  function shotAimX(fit, fs, onTarget, postHit) {
    var hw = V84.halfW;
    var curl = (fit === 'curl' ? (fs === 'R' ? 0.9 : -0.9) : 0);
    if (postHit) {
      if (chance(0.55)) { return 50 + (chance(0.5) ? -1 : 1) * hw; }     /* 골포스트 */
      return 50 + range(-0.9, 0.9) * hw * 0.45;                          /* 크로스바(중앙 상단) */
    }
    if (onTarget) { return clamp(50 + range(-1, 1) * (hw - 0.95) + curl, 50 - hw + 0.6, 50 + hw - 0.6); }
    return 50 + (chance(0.5) ? -1 : 1) * (hw + range(0.45, 4.9));
  }
  /* v84 QA 계측 — 슛/온타깃/골/골대 타격/단독 찬스 백패스 */
  function blankV84() {
    return { shot: 0, onT: 0, goal: 0, post: 0, boxShot: 0, boxOnT: 0, netEntry: 0, netHit: 0,
      solo: 0, soloShot: 0, soloDrib: 0, soloBackTry: 0, soloBackOk: 0, soloPassFwd: 0,
      ripMax: 0, ripFrames: 0, entryDepthMax: 0 };
  }
  var v84t = blankV84();

  /* ═════════════ v63 ① — 사선(아이소메트릭) 스타디움 ═════════════
     정적 레이어(한 번만 그린다)에 잔디 줄무늬·터치라인·박스·아크·코너 아크·
     입체 골대(포스트+크로스바)·코너 플래그·트랙·펜스·관중석을 사선으로 그린다.
     v84 — 그물 메쉬는 여기서 그리지 않는다(출렁임 때문에 매 프레임 다시 그린다).
     카메라가 코너·골라인까지 가도 화면 사각형이 온통 스타디움이라 빈 공간이 없다. */
  var ISO_PITCH = {
    boxD: 18.9 * PITCH_K, boxX0: 20.35, boxX1: 79.65,      /* 40.32m × 16.5m */
    sixD: 6.3 * PITCH_K, sixX0: 36.53, sixX1: 63.47,       /* 18.32m × 5.5m */
    spotD: 12.57 * PITCH_K,                               /* 11m */
    goalX0: 50 - V84.halfW, goalX1: 50 + V84.halfW,   /* v84 — 7.32m → 넉넉한 15.2월드 */
    netD: V84.netD,
    circX: 13.46, circY: 13.46,                  /* 9.15m 원 — v97 월드가 가로·세로 같은 축척이라 x·y 반지름이 같다 */
    cornerX: 1.47, cornerY: 1.47                 /* 1m 코너 아크 */
  };
  function isoP(x, y) { return isoScreen(x, y); }
  function isoQuad(g, x0, y0, x1, y1, fill) {
    var a = isoP(x0, y0), b = isoP(x1, y0), c = isoP(x1, y1), d = isoP(x0, y1);
    g.beginPath();
    g.moveTo(a.x, a.y); g.lineTo(b.x, b.y); g.lineTo(c.x, c.y); g.lineTo(d.x, d.y); g.closePath();
    if (fill) { g.fillStyle = fill; g.fill(); }
    return [a, b, c, d];
  }
  function isoLine(g, x0, y0, x1, y1) {
    var a = isoP(x0, y0), b = isoP(x1, y1);
    g.beginPath(); g.moveTo(a.x, a.y); g.lineTo(b.x, b.y); g.stroke();
  }
  function isoEll(g, cx, cy, rx, ry, a0, a1, steps) {
    var i, t, p, n = steps || 44;
    g.beginPath();
    for (i = 0; i <= n; i++) {
      t = a0 + (a1 - a0) * (i / n);
      p = isoP(cx + rx * Math.cos(t), cy + ry * Math.sin(t));
      if (i === 0) { g.moveTo(p.x, p.y); } else { g.lineTo(p.x, p.y); }
    }
  }

  /* 입체 골대 — 화면 좌표에 직접 그려 배율·각도가 피치와 항상 맞는다 */
  /* v84 — 골대 지오메트리 한 곳: 그리기·판정·그물 변형이 모두 이 값을 쓴다.
     top=true 는 y=0 쪽 골대(홈이 공격), false 는 y=WORLD_H 쪽(원정이 공격). */
  function isoGoalGeom(top) {
    var P = ISO_PITCH;
    var gy = top ? 0 : WORLD_H;
    var dir = top ? -1 : 1;                      /* 그물이 뻗는 방향(골라인 밖) */
    var backY = gy + dir * V84.netD;
    var f0 = isoP(P.goalX0, gy), f1 = isoP(P.goalX1, gy);
    var b0 = isoP(P.goalX0, backY), b1 = isoP(P.goalX1, backY);
    var gw = Math.hypot(f1.x - f0.x, f1.y - f0.y) || 1;     /* 골문 화면 폭 */
    var gh = gw * V84.hK;                                   /* 크로스바 화면 높이 */
    var bw = Math.hypot(b1.x - b0.x, b1.y - b0.y);
    var bh = bw * V84.hK;
    var zpxPer = depthPx(1) || 1;                           /* 월드 z 1 → 화면 px */
    var H = gh / zpxPer;                                    /* 크로스바 높이(월드 z) */
    return {
      top: top, side: top ? 'home' : 'away', gy: gy, dir: dir, backY: backY,
      x0w: P.goalX0, x1w: P.goalX1, gw: gw, gh: gh, bw: bw, bh: bh, H: H, zpxPer: zpxPer,
      f0: f0, f1: f1, b0: b0, b1: b1,
      ft0: { x: f0.x, y: f0.y - gh }, ft1: { x: f1.x, y: f1.y - gh },
      bt0: { x: b0.x, y: b0.y - bh }, bt1: { x: b1.x, y: b1.y - bh }
    };
  }
  /* 월드 (x, y, z) → 사선 화면 좌표 */
  function iso3(x, y, z) {
    var p = isoScreen(x, y);
    return { x: p.x, y: p.y - (z ? depthPx(z) : 0), s: p.s, v: p.v };
  }
  /* v84 — 그물 변형장(월드). 공이 때린 지점(imp)에서 퍼지는 파동 + 밀려 들어간 자리.
     좌/중/우는 imp.x, 상/하는 imp.z 로 자연스럽게 결정된다. */
  function netDispAt(wx, wy, wz) {
    if (netFx.t <= 0 || netFx.amp <= 0) { return 0; }
    var k = clamp(1 - netFx.t / netFx.t0, 0, 1);            /* 0 → 1 (시간) */
    var imp = netFx.imp;
    var dx = (wx - imp.x) * 0.85, dy = (wy - imp.y) * 0.95, dz = (wz - imp.z) * 1.45;
    var r = Math.sqrt(dx * dx + dy * dy + dz * dz);
    var decay = Math.pow(1 - k, 1.45);
    var bulge = Math.exp(-r * r * 0.16) * (0.75 + 0.55 * Math.cos(k * 8.5));   /* 밀렸다 돌아오며 진동 */
    var ring = Math.sin(r * 1.45 - k * 13.0) * Math.exp(-r * 0.16) * 0.85;     /* 바깥으로 퍼지는 파동 */
    return (bulge + ring) * decay * netFx.amp;
  }
  /* 골대 프레임 — 그림자·그물 판 채움·포스트·크로스바 (정적 레이어에 한 번) */
  function isoGoalFrame(g, top) {
    var G = isoGoalGeom(top);
    var f0 = G.f0, f1 = G.f1, b0 = G.b0, b1 = G.b1, ft0 = G.ft0, ft1 = G.ft1, bt0 = G.bt0, bt1 = G.bt1;
    var gw = G.gw, i;
    /* 잔디에 드리우는 골대 그림자 */
    g.save();
    g.globalAlpha = 0.26;
    g.fillStyle = '#03130e';
    g.beginPath();
    g.moveTo(f0.x, f0.y); g.lineTo(f1.x, f1.y); g.lineTo(b1.x, b1.y); g.lineTo(b0.x, b0.y);
    g.closePath(); g.fill();
    g.restore();
    /* 그물 면 — 뒤판·지붕을 옅게 채워 '입체 상자'로 읽히게 */
    g.save();
    g.fillStyle = 'rgba(14,34,28,0.24)';
    g.beginPath();
    g.moveTo(b0.x, b0.y); g.lineTo(b1.x, b1.y); g.lineTo(bt1.x, bt1.y); g.lineTo(bt0.x, bt0.y);
    g.closePath(); g.fill();
    g.fillStyle = 'rgba(14,34,28,0.15)';
    g.beginPath();
    g.moveTo(ft0.x, ft0.y); g.lineTo(ft1.x, ft1.y); g.lineTo(bt1.x, bt1.y); g.lineTo(bt0.x, bt0.y);
    g.closePath(); g.fill();
    g.restore();
    /* 포스트 2 + 크로스바 — 굵은 흰색 */
    g.save();
    g.strokeStyle = 'rgba(250,255,253,1)';
    g.lineCap = 'round';
    g.lineJoin = 'round';
    g.lineWidth = Math.max(2.0, gw * 0.085);
    g.shadowColor = 'rgba(0,0,0,0.35)';
    g.shadowBlur = 2;
    g.beginPath();
    g.moveTo(f0.x, f0.y); g.lineTo(ft0.x, ft0.y);
    g.moveTo(f1.x, f1.y); g.lineTo(ft1.x, ft1.y);
    g.moveTo(ft0.x, ft0.y); g.lineTo(ft1.x, ft1.y);
    g.stroke();
    g.strokeStyle = 'rgba(205,225,218,0.75)';        /* 뒤 포스트는 얇게 */
    g.shadowBlur = 0;
    g.lineWidth = Math.max(0.9, gw * 0.035);
    g.beginPath();
    g.moveTo(b0.x, b0.y); g.lineTo(bt0.x, bt0.y);
    g.moveTo(b1.x, b1.y); g.lineTo(bt1.x, bt1.y);
    g.moveTo(bt0.x, bt0.y); g.lineTo(bt1.x, bt1.y);
    g.stroke();
    g.restore();
  }
  /* v84 — 그물 메쉬: 매 프레임 그린다(출렁임). netFx 가 0이면 정지 상태 그대로. */
  function isoGoalNet(g, top) {
    var G = isoGoalGeom(top);
    var x0 = G.x0w, x1 = G.x1w, gy = G.gy, dir = G.dir, backY = G.backY, H = G.H;
    var NC = 13, NR = 4, ND = 3, i, j, k2, k3, d, pt, w, z, y;
    var fres = netFx.t > 0 ? 1 : 0;
    var lw = Math.max(0.4, G.gw * (fres ? 0.011 : 0.008));
    g.save();
    g.lineCap = 'butt';
    g.lineJoin = 'round';
    g.lineWidth = lw;
    /* ── 뒷그물 (가장 진하게) ── */
    g.strokeStyle = fres ? 'rgba(248,255,253,0.78)' : 'rgba(230,248,244,0.34)';
    for (i = 0; i <= NC; i++) {
      w = x0 + (x1 - x0) * i / NC;
      g.beginPath();
      for (j = 0; j <= NR; j++) {
        z = H * (0.02 + 0.98 * j / NR);
        d = netDispAt(w, backY, z);
        pt = iso3(w, backY + dir * d, z);
        if (j === 0) { g.moveTo(pt.x, pt.y); } else { g.lineTo(pt.x, pt.y); }
      }
      g.stroke();
    }
    for (j = 1; j <= NR; j++) {
      z = H * (0.02 + 0.98 * j / NR);
      g.beginPath();
      for (i = 0; i <= NC; i++) {
        w = x0 + (x1 - x0) * i / NC;
        d = netDispAt(w, backY, z);
        pt = iso3(w, backY + dir * d, z);
        if (i === 0) { g.moveTo(pt.x, pt.y); } else { g.lineTo(pt.x, pt.y); }
      }
      g.stroke();
    }
    /* ── 옆그물 2장 (중간 밝기) ── */
    g.strokeStyle = fres ? 'rgba(238,255,250,0.58)' : 'rgba(220,244,238,0.24)';
    for (i = 0; i < 2; i++) {
      var sx = i ? x1 : x0, nrm = i ? 1 : -1;
      for (j = 0; j <= ND; j++) {
        y = gy + dir * V84.netD * (j / ND);
        g.beginPath();
        for (k2 = 0; k2 <= 2; k2++) {
          z = H * (0.02 + 0.98 * k2 / 2);
          d = netDispAt(sx, y, z);
          pt = iso3(sx + nrm * d, y, z);
          if (k2 === 0) { g.moveTo(pt.x, pt.y); } else { g.lineTo(pt.x, pt.y); }
        }
        g.stroke();
      }
      for (j = 1; j <= 2; j++) {
        z = H * (0.02 + 0.98 * j / 2.6);
        g.beginPath();
        for (k3 = 0; k3 <= ND; k3++) {
          y = gy + dir * V84.netD * (k3 / ND);
          d = netDispAt(sx, y, z);
          pt = iso3(sx + nrm * d, y, z);
          if (k3 === 0) { g.moveTo(pt.x, pt.y); } else { g.lineTo(pt.x, pt.y); }
        }
        g.stroke();
      }
    }
    /* ── 지붕 (가장 옅게 — 뒷그물과 겹쳐 보이지 않게) ── */
    g.strokeStyle = fres ? 'rgba(236,255,250,0.42)' : 'rgba(214,240,234,0.16)';
    for (j = 1; j <= 2; j++) {
      y = gy + dir * V84.netD * (j / 3);
      g.beginPath();
      for (i = 0; i <= NC; i++) {
        w = x0 + (x1 - x0) * i / NC;
        d = netDispAt(w, y, H);
        pt = iso3(w, y, H + d);
        if (i === 0) { g.moveTo(pt.x, pt.y); } else { g.lineTo(pt.x, pt.y); }
      }
      g.stroke();
    }
    for (i = 0; i <= NC; i += 4) {
      w = x0 + (x1 - x0) * i / NC;
      g.beginPath();
      for (j = 0; j <= 3; j++) {
        y = gy + dir * V84.netD * (j / 3);
        d = netDispAt(w, y, H);
        pt = iso3(w, y, H + d);
        if (j === 0) { g.moveTo(pt.x, pt.y); } else { g.lineTo(pt.x, pt.y); }
      }
      g.stroke();
    }
    g.restore();
  }
  /* 골대 전체(정적 레이어용) */
  function isoGoal(g, top) {
    isoGoalFrame(g, top);
    if (netFx.t <= 0) { isoGoalNet(g, top); }
  }

  /* 코너 플래그 */
  function isoFlag(g, wx, wy, dir) {
    var p = isoP(wx, wy);
    var h = Math.max(7, ISO.k * 2.6);
    g.save();
    g.strokeStyle = 'rgba(240,248,255,0.9)';
    g.lineWidth = 1.1;
    g.beginPath(); g.moveTo(p.x, p.y); g.lineTo(p.x, p.y - h); g.stroke();
    g.fillStyle = 'rgba(255,116,86,0.95)';
    g.beginPath();
    g.moveTo(p.x, p.y - h);
    g.lineTo(p.x + h * 0.66 * dir, p.y - h + h * 0.24);
    g.lineTo(p.x, p.y - h + h * 0.46);
    g.closePath(); g.fill();
    g.restore();
  }

  function drawIsoStadium(g) {
    var k = ISO.k, i, j, o, n, t, wx, wy, pt;
    var dim = Math.max(10, Math.min(W, H));
    /* ── 1. 바닥 배경 (v63b QA — 배경 누출 측정 때는 자홍 센티넬로 칠한다) ── */
    if (qaHoleBg) {
      g.fillStyle = '#ff00ff';
      g.fillRect(0, 0, W, H);
    } else {
      var bg = g.createLinearGradient(0, 0, W * 0.6, H);
      bg.addColorStop(0, '#03100d');
      bg.addColorStop(0.5, '#08201a');
      bg.addColorStop(1, '#020c09');
      g.fillStyle = bg;
      g.fillRect(0, 0, W, H);
    }

    /* ── 2. 관중석 7겹 (바깥 → 안) — v63b: 가장 바깥 120 은 '경기장 밖 어둠'.
       사선 다이아몬드의 네 귀퉁이가 캔버스 네 모서리까지 덮이도록 넓게 깔아
       카메라를 어디로 몰아도 바탕 그라데이션이 비치지 않는다(배경 누출 0px). ── */
    var tiers = [[120, '#04140f'], [54, '#0a2018'], [46, '#0f2a20'], [38, '#143427'], [31, '#193f2e'], [25, '#1f4a36'], [19, '#25553d']];
    for (i = 0; i < tiers.length; i++) {
      isoQuad(g, -tiers[i][0], -tiers[i][0], WORLD_W + tiers[i][0], WORLD_H + tiers[i][0], tiers[i][1]);
    }
    /* 좌석 점 — 관중석 질감 (유니폼 색 점을 섞어 '사람' 느낌) */
    var seatCols = ['rgba(160,206,214,0.40)', 'rgba(112,176,140,0.40)', 'rgba(232,244,250,0.30)',
                    'rgba(72,126,146,0.46)', 'rgba(255,116,100,0.30)', 'rgba(118,178,255,0.30)',
                    'rgba(244,244,236,0.24)'];
    for (i = 0; i < 4; i++) {
      for (o = 20; o < 53; o += 2.8) {
        n = Math.max(8, Math.round(((i % 2 === 0 ? WORLD_W : WORLD_H) + 2 * o) / 1.65));
        for (j = 0; j < n; j++) {
          t = j / (n - 1);
          if (i === 0) { wx = -o + t * (WORLD_W + 2 * o); wy = -o; }
          else if (i === 1) { wx = WORLD_W + o; wy = -o + t * (WORLD_H + 2 * o); }
          else if (i === 2) { wx = WORLD_W + o - t * (WORLD_W + 2 * o); wy = WORLD_H + o; }
          else { wx = -o; wy = WORLD_H + o - t * (WORLD_H + 2 * o); }
          pt = isoP(wx, wy);
          var jh1 = (j * 73 + Math.round(o * 17)) % 97;            /* 좌석 지터 — 규칙적인 모어레 제거 */
          var jh2 = (j * 41 + Math.round(o * 29)) % 89;
          g.fillStyle = seatCols[(j * 3 + Math.round(o * 2)) % seatCols.length];
          g.fillRect(pt.x + (jh1 % 7 - 3) * 0.5, pt.y + (jh2 % 5 - 2) * 0.45,
                     2.0 + (jh1 % 4) * 0.3, 1.5 + (jh2 % 3) * 0.25);
        }
      }
    }
    /* 스탊드 계단(띄) */
    g.strokeStyle = 'rgba(0,0,0,0.18)';
    g.lineWidth = 1;
    for (o = 21; o < 53; o += 5.6) {
      isoQuad(g, -o, -o, WORLD_W + o, WORLD_H + o);
      g.stroke();
    }

    /* ── 3. 펜스 + 트랙 + 광고판 ── */
    isoQuad(g, -17.5, -17.5, WORLD_W + 17.5, WORLD_H + 17.5, '#0c1f19');    /* 펜스 틈 */
    isoQuad(g, -14, -14, WORLD_W + 14, WORLD_H + 14, '#5c3a30');            /* 트랙 바닥 */
    isoQuad(g, -13.2, -13.2, WORLD_W + 13.2, WORLD_H + 13.2, '#6b4136');
    g.strokeStyle = 'rgba(245,240,232,0.22)';
    g.lineWidth = Math.max(0.6, k * 0.08);
    for (o = 7; o <= 12.4; o += 2.8) {
      isoQuad(g, -o, -o, WORLD_W + o, WORLD_H + o);
      g.stroke();
    }
    /* 펜스 기둥 */
    g.strokeStyle = 'rgba(196,220,212,0.42)';
    g.lineWidth = 1;
    for (i = 0; i < 4; i++) {
      n = i % 2 === 0 ? 26 : 30;
      for (j = 0; j <= n; j++) {
        t = j / n;
        if (i === 0) { wx = t * WORLD_W; wy = -16.2; }
        else if (i === 1) { wx = WORLD_W + 16.2; wy = t * WORLD_H; }
        else if (i === 2) { wx = WORLD_W - t * WORLD_W; wy = WORLD_H + 16.2; }
        else { wx = -16.2; wy = WORLD_H - t * WORLD_H; }
        pt = isoP(wx, wy);
        g.beginPath(); g.moveTo(pt.x, pt.y); g.lineTo(pt.x, pt.y - Math.max(3, k * 0.9)); g.stroke();
      }
    }
    /* 피치 사이드 광고판(LED) — 잔디와 트랙 사이의 밝은 띠 */
    isoQuad(g, -5.4, -5.4, WORLD_W + 5.4, WORLD_H + 5.4, '#d6e2d9');
    isoQuad(g, -2.0, -2.0, WORLD_W + 2.0, WORLD_H + 2.0, '#2a6640');
    g.fillStyle = 'rgba(16,44,34,0.62)';
    for (i = 0; i < 4; i++) {
      n = i % 2 === 0 ? 9 : 11;
      for (j = 0; j < n; j++) {
        t = (j + 0.5) / n;
        var seg = 0.062;
        if (i === 0) { isoQuad(g, t * WORLD_W - WORLD_W * seg, -5.1, t * WORLD_W + WORLD_W * seg, -2.5); }
        else if (i === 1) { isoQuad(g, WORLD_W + 2.5, t * WORLD_H - WORLD_H * seg, WORLD_W + 5.1, t * WORLD_H + WORLD_H * seg); }
        else if (i === 2) { isoQuad(g, WORLD_W - t * WORLD_W - WORLD_W * seg, WORLD_H + 2.5, WORLD_W - t * WORLD_W + WORLD_W * seg, WORLD_H + 5.1); }
        else { isoQuad(g, -5.1, WORLD_H - t * WORLD_H - WORLD_H * seg, -2.5, WORLD_H - t * WORLD_H + WORLD_H * seg); }
        g.fill();
      }
    }

    /* ── 4. 잔디 ── */
    isoQuad(g, -2.0, -2.0, WORLD_W + 2.0, WORLD_H + 2.0, '#1f5c35');         /* 잔디 바깥 여유 */
    for (i = 0; i < 12; i++) {                                         /* 줄무늬 12단 */
      isoQuad(g, 0, i * 10, WORLD_W, (i + 1) * 10, i % 2 ? '#2f7d47' : '#36884f');
    }
    /* 잔디 위 조명 그라데이션 — 위(먼 쪽)가 밝고 아래가 어둡다 */
    var lit = g.createLinearGradient(ISO.cx - ISO.extW * k * 0.22, ISO.cy - ISO.extH * k * 0.55,
                                     ISO.cx + ISO.extW * k * 0.18, ISO.cy + ISO.extH * k * 0.62);
    lit.addColorStop(0, 'rgba(210,255,210,0.10)');
    lit.addColorStop(0.55, 'rgba(255,255,255,0.0)');
    lit.addColorStop(1, 'rgba(0,26,14,0.20)');
    isoQuad(g, 0, 0, WORLD_W, WORLD_H);
    g.fillStyle = lit;
    g.fill();

    /* ── 5. 라인 ── */
    g.save();
    g.strokeStyle = 'rgba(240,255,246,0.88)';
    g.lineWidth = Math.max(1.1, k * 0.17);
    g.lineJoin = 'round';
    g.lineCap = 'round';
    isoQuad(g, 0, 0, WORLD_W, WORLD_H); g.stroke();                     /* 터치라인·골라인 */
    isoLine(g, 0, MID_Y, WORLD_W, MID_Y);                              /* 하프라인 */
    isoEll(g, 50, MID_Y, ISO_PITCH.circX, ISO_PITCH.circY, 0, Math.PI * 2);
    g.stroke();
    isoEll(g, 50, MID_Y, 0.9, 0.7, 0, Math.PI * 2); g.fillStyle = 'rgba(240,255,246,0.9)'; g.fill();
    var P = ISO_PITCH, side, gy, dir, sgn;
    for (side = 0; side < 2; side++) {
      gy = side === 0 ? 0 : WORLD_H;
      dir = side === 0 ? 1 : -1;                                       /* 골문에서 피치 안쪽 방향 */
      /* 페널티 박스 · 골 에어리어 */
      isoQuad(g, P.boxX0, gy, P.boxX1, gy + dir * P.boxD); g.stroke();
      isoQuad(g, P.sixX0, gy, P.sixX1, gy + dir * P.sixD); g.stroke();
      /* 페널티 스팟 */
      pt = isoP(50, gy + dir * P.spotD);
      g.beginPath(); g.ellipse(pt.x, pt.y, 2.1, 1.3, 0, 0, Math.PI * 2); g.fill();
      /* v81 — 페널티 아크 제거(호진님 "골대쪽에 반쪽짜리 원은 없애고").
         박스 밖 부분만 그리려던 각도(a0)가 틀어져 박스 안쪽까지 침범해 이상한 반원으로 보였고,
         박스를 비스듬히 가로지르는 선이 '수비 구멍'처럼 읽혔다. 스팟만 남긴다. */
    }
    /* 코너 아크 */
    isoEll(g, 0, 0, P.cornerX, P.cornerY, 0, Math.PI / 2); g.stroke();
    isoEll(g, WORLD_W, 0, P.cornerX, P.cornerY, Math.PI / 2, Math.PI); g.stroke();
    isoEll(g, WORLD_W, WORLD_H, P.cornerX, P.cornerY, Math.PI, Math.PI * 1.5); g.stroke();
    isoEll(g, 0, WORLD_H, P.cornerX, P.cornerY, Math.PI * 1.5, Math.PI * 2); g.stroke();
    g.restore();

    /* ── 6. 입체 골대 · 코너 플래그 ── (v84 — 그물은 프레임에 굽지 않고 매 프레임 그린다) */
    isoGoalFrame(g, true);
    isoGoalFrame(g, false);
    isoFlag(g, 0, 0, 1);
    isoFlag(g, WORLD_W, 0, -1);
    isoFlag(g, 0, WORLD_H, 1);
    isoFlag(g, WORLD_W, WORLD_H, -1);

    /* ── 7. 조명 · 비네트 (센티넬 계측 중에는 덮지 않는다 — 자홍이 정확히 남는다) ── */
    if (!qaHoleBg) {
    for (i = 0; i < 4; i++) {
      var cxo = i % 2 ? W * 0.92 : W * 0.08, cyo = i < 2 ? H * 0.06 : H * 0.96;
      var fl = g.createRadialGradient(cxo, cyo, 0, cxo, cyo, dim * 1.15);
      fl.addColorStop(0, 'rgba(255,252,220,0.14)');
      fl.addColorStop(1, 'rgba(255,252,220,0)');
      g.fillStyle = fl;
      g.fillRect(0, 0, W, H);
    }
    var vg = g.createRadialGradient(W / 2, H / 2, Math.min(W, H) * 0.42, W / 2, H / 2, Math.max(W, H) * 0.78);
    vg.addColorStop(0, 'rgba(0,0,0,0)');
    vg.addColorStop(1, 'rgba(0,12,9,0.34)');
    g.fillStyle = vg;
    g.fillRect(0, 0, W, H);
    }
  }

  /* v70 — 정적 레이어 해상도 배율. 최대 줌(CAM_Z_GOAL 2.90)에서도 1:1 에 가깝게. */
  var PL = 1;
  function pitchLayerScale() {
    var w = Math.max(320, W) * dpr, h = Math.max(180, H) * dpr;
    var byW = 4096 / w, byPx = Math.sqrt(9.0e6 / (w * h));
    return Math.max(1, Math.min(2.8, byW, byPx));
  }
  function buildPitchLayer() {
    pitchLayer = document.createElement('canvas');
    /* v70 — 초대형 피치(2.6배)에서는 정적 스타디움 레이어도 그만큼 확대된다.
       1배로 그려 두면 잔디 줄무늬·라인·관중석이 뭉개지므로, 화면 픽셀의
       약 2.8배 해상도로 한 번만 그려 두고 확대해도 선명하게 보이게 했다.
       (기기 메모리 보호를 위해 가로 4096px · 총 9M 픽셀을 넘지 않게 제한) */
    PL = pitchLayerScale();
    pitchLayer.width = Math.round(W * dpr * PL);
    pitchLayer.height = Math.round(H * dpr * PL);
    var g = pitchLayer.getContext('2d');
    if (!g) { return; }
    g.setTransform(dpr * PL, 0, 0, dpr * PL, 0, 0);
    if (ISO.on) { drawIsoStadium(g); return; }     /* v63 — 사선 스타디움 */
    if (pitchImg && pitchImg.naturalWidth) {
      /* 16:9 스타디움 이미지를 cover 로 — 남는 쪽만 살짝 잘라낸다 */
      var iw = pitchImg.naturalWidth, ih = pitchImg.naturalHeight;
      var sc = Math.max(W / iw, H / ih);
      var dw = iw * sc, dh = ih * sc;
      g.drawImage(pitchImg, (W - dw) / 2, (H - dh) / 2, dw, dh);
      var vg = g.createRadialGradient(W / 2, H * 0.55, Math.min(W, H) * 0.22, W / 2, H * 0.55, Math.max(W, H) * 0.74);
      vg.addColorStop(0, 'rgba(0,0,0,0)');
      vg.addColorStop(1, 'rgba(3,18,14,0.40)');
      g.fillStyle = vg;
      g.fillRect(0, 0, W, H);
    } else {
      DS.Art.drawPitch(g, W, H, { landscape: true, crowd: true });
    }
  }

  /* ─────────────────────────  중계 · 상황 배너  ───────────────────────── */
  var EXP_GEN = [
    '지금 두 팀 다 라인 간격이 잘 유지되고 있습니다. 서로 물러주지 않아요.',
    '여기서 무리한 패스 한 번이 경기 흐름을 통째로 넘겨줄 수 있습니다.',
    '중원에서 첫 터치가 반박자 늦으면 곧바로 압박이 들어옵니다.',
    '풀백이 올라갈 때 반대쪽 윙어가 안쪽으로 접어주는 게 중요합니다.',
    '세컨드볼을 누가 잡느냐가 이 시간대의 관전 포인트입니다.',
    '체력이 떨어지기 시작하면 패스 길이가 길어집니다. 그때가 위험합니다.',
    '벤치에서 계속 라인을 올리라는 신호가 나오고 있습니다.',
    '골키퍼의 발밑이 좋습니다. 빌드업 첫 패스가 아주 안정적이에요.',
    '수비수들이 몸을 반쯤 돌려 서 있습니다. 배후 공간을 노려볼 만합니다.',
    '템포가 조금 처졌습니다. 한 번 크게 돌려서 숨을 고를 필요가 있습니다.',
    '지금은 소유보다 위치가 중요한 시간입니다. 서두를 필요 없어요.'
  ];
  function say(text, kind, who) {
    var body = document.getElementById('m-comm-body');
    if (!body) { return; }
    var exp = who === 'exp';
    var line = document.createElement('div');
    line.className = 'cmt-line ' + (kind || '') + (exp ? ' exp' : '');
    line.innerHTML = '<span class="cmt-who' + (exp ? ' exp' : '') + '">' + (exp ? '🎧' : '🎙') + '</span>' +
      '<span class="cmt-min">' + minute() + "'</span>" + text;
    body.appendChild(line);
    while (body.children.length > 4) { body.removeChild(body.firstChild); }
    body.scrollTop = body.scrollHeight;
    /* 2인 중계 — 지금 말하는 쪽 라벨을 밝힌다 */
    var lc = document.getElementById('m-tk-cast');
    var le = document.getElementById('m-tk-exp');
    if (lc) { lc.classList.toggle('on', !exp); }
    if (le) { le.classList.toggle('on', exp); }
  }
  /* 해설위원 한마디 — 캐스터 라인 뒤에 박자 를 두고 들어간다 */
  function sayExp(text, kind) {
    if (!text) { return; }
    cmtQ.push({ text: text, kind: kind || 'exp' });
    while (cmtQ.length > 2) { cmtQ.shift(); }
    if (cmtQ.length === 1) { cmtT = 0.95; }
  }
  function clearCommentary() {
    var body = document.getElementById('m-comm-body');
    if (body) { body.innerHTML = ''; }
  }
  function banner(text, sub, cls) {
    var el = document.getElementById('m-banner');
    if (!el) { return; }
    el.className = 'goal-banner on' + (cls ? ' ' + cls : '');
    el.innerHTML = '<div class="gb-text">' + text + '</div>' + (sub ? '<div class="gb-sub">' + sub + '</div>' : '');
    bannerT = 2.6;
  }
  function clearBanner() {
    var el = document.getElementById('m-banner');
    if (el) { el.classList.remove('on'); }
  }
  function updateScoreboard() {
    var a = document.getElementById('m-gf'), b = document.getElementById('m-ga'), c = document.getElementById('m-clock');
    if (a) { a.textContent = M.homeScore; }
    if (b) { b.textContent = M.awayScore; }
    if (c) { c.textContent = clockLabel(); }
  }

  /* v15 — 경기 시계: 45+2' · 90+4' 추가시간까지 표시 */
  function clockLabel() {
    var m = simTime / PER_MIN;
    if (!halftimeDone) {
      if (m >= 45) { return '45+' + clamp(Math.ceil(m - 45), 1, 9) + "'"; }
      var f = Math.floor(m);
      return (f < 10 ? '0' : '') + f + "'";
    }
    if (m >= 90) { return '90+' + clamp(Math.ceil(m - 90), 1, 9) + "'"; }
    var s = Math.floor(m);
    return (s < 10 ? '0' : '') + s + "'";
  }

  function setSit(key, extra, force) {
    var meta = SIT[key] || SIT.build;
    if (!force && play.sitKey === key) { return; }
    play.sitKey = key;
    var el = document.getElementById('m-sit');
    if (!el) { return; }
    var team = '';
    if (key !== 'corner' && key !== 'fk' && key !== 'kickoff' && key !== 'offside' && key !== 'throw' && key !== 'goalkick' && key !== 'pk') {
      team = (play.atkSide === 'home' ? cfg.homeShort : cfg.awayShort) + ' · ';
    }
    el.className = 'sit on tone-' + meta.tone;
    el.innerHTML = '<i></i><b>' + meta.label + '</b><span>' + team + (extra || meta.sub) + '</span>';
    /* v25 — 같은 상황 문구가 20초 넘게 붙어 있지 않게 스스로 닫힌다 */
    play.sitHold = 7.5;
  }

  function tickSit(dt) {
    if (play.sitHold > 0) {
      play.sitHold -= dt;
      if (play.sitHold <= 0) {
        var el = document.getElementById('m-sit');
        if (el) { el.className = 'sit off'; }
        /* sitKey 는 그대로 둔다 — 같은 상황이 계속되면 다시 튀어나오지 않고,
           상황이 바뀌었을 때만 새 문구로 다시 열린다. */
      }
    }
  }

  /* ─────────────────────────  포지셔닝 · AI  ───────────────────────── */
  function stagePush(p, stage) {
    var g = groupOf(p);
    var table = {
      build: { DF: 0, MF: 2, FW: 3 },
      mid: { DF: 4, MF: 6, FW: 8 },
      wide: { DF: 8, MF: 11, FW: 14 },
      final: { DF: 11, MF: 15, FW: 18 }
    };
    var row = table[stage] || table.build;
    var v = g === 'DF' ? row.DF : (g === 'MF' ? row.MF : row.FW);
    var tac = effTactic(p.side);
    if (tac === 'attack') { v += 3; }
    else if (tac === 'allout') { v += 6; }
    else if (tac === 'defense') { v -= 2; }
    return v;
  }
  function lineDrop(p) {
    var g = groupOf(p);
    if (g === 'DF') { return 9; }
    if (g === 'MF') { return 6.5; }
    return 3.5;
  }

  function assignPressers(defSide, pc) {
    var out = [], i, p, d;
    pc = pc || pressConfig(defSide);
    var cand = [], near = null, nd = 999;
    for (i = 0; i < players.length; i++) {
      p = players[i];
      if (p.side !== defSide || isGK(p) || p.off) { continue; }
      d = d2(p, ball);
      if (d < nd) { nd = d; near = { p: p, d: d }; }
      if (d <= pc.radius) { cand.push({ p: p, d: d }); }
    }
    cand.sort(function (a, b) { return a.d - b.d; });
    /* 압박 반경 밖이면 아무도 따라붙지 않고, 가장 가까운 1명만 나선다 */
    if (!cand.length && near) { cand.push(near); }
    /* v18 ② — 1~2인 압박 제한: 가장 가까운 압박자 1 + 커버 1, 나머지는 존을 지킨다.
       v20 — 지시(총공세+전방 압박)로 상한을 3까지 올렸을 때는 그만큼 나선다. */
    var maxN = pc.n || 2;
    for (i = 0; i < cand.length && i < maxN; i++) { out.push(cand[i].p); }
    return out;
  }

  function assignMarks(defSide) {
    if (play.markT > 0) { return; }
    play.markT = 0.32;
    var i, p, q, atks = [], defs = [], used = {}, best, bd, d;
    for (i = 0; i < players.length; i++) {
      p = players[i];
      p.mark = null;
      if (p.off || isGK(p)) { continue; }
      if (p.side === defSide) { defs.push(p); } else { atks.push(p); }
    }
    defs.sort(function (a, b) { return b.y - a.y; });
    var isolate = buffOf('def') > 0 && defSide === 'home';
    for (i = 0; i < defs.length; i++) {
      p = defs[i];
      best = null; bd = 26;
      if (isolate && isDefGroup(p)) {
        for (var k = 0; k < atks.length; k++) {
          if (isFwdGroup(atks[k]) && !used[atks[k].player.id]) {
            d = d2(p, atks[k]);
            if (d < bd + 14) { bd = d; best = atks[k]; }
          }
        }
      }
      if (!best) {
        for (var j = 0; j < atks.length; j++) {
          q = atks[j];
          if (used[q.player.id]) { continue; }
          d = Math.hypot(q.x - p.x, (q.y - p.y) * 1.25);
          if (d < bd) { bd = d; best = q; }
        }
      }
      if (best) { p.mark = best; used[best.player.id] = true; }
    }
    void isolate;
  }

  /* 볼 주변 삼각 지원: 볼을 준 선수 주변에 좌·우·앞 3각 패스 옵션을 만든다 (v10) */
  function assignSupport(carrier) {
    var i, p, list = [], d;
    for (i = 0; i < players.length; i++) {
      p = players[i];
      if (p.side !== carrier.side || p === carrier || p.off || isGK(p)) { continue; }
      d = Math.hypot(p.x - carrier.x, p.y - carrier.y);
      if (d < 34) { list.push({ p: p, d: d, x: p.x }); }
    }
    list.sort(function (a, b) { return a.d - b.d; });
    var dir = goalDir(carrier.side);
    /* v14 — 감독 전술: 티키타카는 삼각 거리를 좁히고, 직선 롱볼은 넓게 벌린다 */
    var gap = styleOf(carrier.side).supportGap * 1.32;   /* v25 — 지원 삼각을 조금 더 넓게 (v52 1.16 → v65 1.36) */
    /* v69 ④ — 티키타카: 지원 삼각을 더 좁히고 세 번째 지원을 대각선 하프스페이스로 세운다
       (근거리 지원 + 대각선 각도 = 막혔을 때 리사이클·원터치 각이 동시에 생긴다) */
    var tiki69 = V69.on && styleOf(carrier.side).shortBias >= 1.2;
    var wing69 = V69.on && styleOf(carrier.side).key === 'wingplay';
    if (tiki69) { gap *= V69.tikiGapK; }
    /* v69 ① — 수적 열세면 패스 옵션이 하나 줄어든다(지원 3명 → 2명) */
    var fewOpt69 = V69.on && numAdvOf(carrier.side) < 0;
    /* 좌우로 벌린 두 명 + 앞쪽 한 명 — 세 방향이 겹치지 않게 고른다 */
    var wantL = null, wantR = null, wantF = null, j, it;
    for (j = 0; j < list.length; j++) {
      it = list[j];
      if (!wantL && it.x < carrier.x - 4) { wantL = it; }
      else if (!wantR && it.x > carrier.x + 4) { wantR = it; }
      else if (!wantF) { wantF = it; }
      if (wantL && wantR && wantF) { break; }
    }
    var picks = [];
    if (fewOpt69 && wantF && !wantL) { wantL = wantF; wantF = null; }
    else if (fewOpt69 && wantF && !wantR) { wantR = wantF; wantF = null; }
    else if (fewOpt69 && wantF && wantL && wantR) { wantF = null; }
    if (wantL) {
      wantL.p.support = {
        x: clamp(carrier.x - gap * 0.85, 5, 95),
        y: clamp(carrier.y + dir * (tiki69 ? 2.5 : 4) + (wantL.p.y > carrier.y ? 3 : -3), 5, WORLD_H - 5)
      };
      wantL.p.supportT = 0.9;
      picks.push(wantL.p);
    }
    if (wantR) {
      wantR.p.support = {
        x: clamp(carrier.x + gap * 0.85, 5, 95),
        y: clamp(carrier.y - dir * (tiki69 ? 1.5 : 3), 5, WORLD_H - 5)
      };
      wantR.p.supportT = 0.9;
      picks.push(wantR.p);
    }
    if (wantF) {
      if (tiki69) {
        /* v69 ④ — 대각선 하프스페이스 지원(근거리 지원과 25~155도 각을 이룬다) */
        wantF.p.support = {
          x: clamp(carrier.x + (wantF.x < 50 ? -9 : 9), 6, 94),
          y: clamp(carrier.y + dir * gap * 1.02, 6, WORLD_H - 6)
        };
      } else {
        wantF.p.support = {
          x: clamp(carrier.x + (wantF.x < 50 ? 3 : -3), 5, 95),
          y: clamp(carrier.y + dir * gap * 1.15, 5, WORLD_H - 5)
        };
      }
      wantF.p.supportT = 0.9;
      picks.push(wantF.p);
    }
    /* v69 ④ — 측면 오버래핑 2대1: 윙어가 터치라인을 잡고 있을 때 동료가 안쪽 채널로 붙는다 */
    if (wing69 && picks.length && (carrier.x < 27 || carrier.x > 73)) {
      var inw = carrier.x < 50 ? 9 : -9;
      picks[0].support = {
        x: clamp(carrier.x + inw, 6, 94),
        y: clamp(carrier.y + dir * gap * 0.55, 6, WORLD_H - 6)
      };
      picks[0].supportT = Math.max(picks[0].supportT, 0.9);
    }
    play.supList = picks;      /* 피치에 패스 각을 얇게 그린다 */
  }

  /* 오프더볼 침투: 수비 라인 뒤 대각선 공간으로 뛰는 선수를 주기적으로 만든다.
     v10 — 공격 전술이면 두 명이 동시에 침투해 수비 라인을 흔든다. */
  function assignRuns(count) {
    var carrier = ball.carrier, i, p, tries = count || 1, t, best, bv;
    if (!carrier) { return; }
    var sh = shapeOf(carrier.side);
    /* v69 ① — 수적 열세 팀은 전방 침투 인원을 줄인다(한 명이 빠진 만큼 무리하지 않는다) */
    if (V69.on && numAdvOf(carrier.side) < 0) { tries = Math.min(tries, 1); }
    for (t = 0; t < tries; t++) {
      var defSide = carrier.side === 'home' ? 'away' : 'home';
      /* v39c — 침투 지점은 '블록 공칭 라인'이 아니라 실제 최후방 수비수(offsideLineY) 기준.
         공칭 라인과 실제 라인이 3~5 어긋나면 달리는 공격수가 그대로 오프사이드가 됐다. */
      var line = offsideLineY(defSide);
      best = null; bv = -1;
      for (i = 0; i < players.length; i++) {
        p = players[i];
        if (p.side !== carrier.side || p === carrier || p.off || isGK(p)) { continue; }
        if (!isFwdGroup(p) && !isMidGroup(p)) { continue; }
        if (p.runT > 0.2) { continue; }                     /* 이미 뛰는 선수는 제외 */
        var prog = progressOf(p.side, p.y);
        if (prog > 0.80) { continue; }
        if (Math.hypot(p.x - carrier.x, p.y - carrier.y) < 12) { continue; }
        var v = (isFwdGroup(p) ? 20 : 0) + prog * 20 + Math.random() * 10;
        /* v20 ① — 고른 공격 루트 쪽 침투를 우선한다 */
        if (carrier.side === 'home' && touch.focus !== 'balance') {
          var fdist = Math.abs(p.x - TOUCH_FOCUS_X[touch.focus]);
          v += (fdist < 16 ? 14 : (fdist < 30 ? 4 : -6));
        }
        /* v20 ② — 포처(ST)는 뒷공간 침투가 잦고, 폴스나인(CF)은 내려오는 역할이라 덜는다 */
        if (p.pos === 'ST') { v += 5; }
        else if (p.pos === 'CF') { v += 2; }
        else if (p.pos === 'LWB' || p.pos === 'RWB' || p.pos === 'LM' || p.pos === 'RM' ||
          p.pos === 'LB' || p.pos === 'RB') {
          /* v65 — 측면 자원이 비어 있으면 오버래핑 침투(sideOpen > 10이면 +8) */
          var sideOpen = nearestOpponent(p, 20).dist;
          v += (sideOpen > V65.flankRunSide ? 8 : 2) + Math.random() * 6;
        } else if (p.pos === 'AM' || p.pos === 'CM') {
          /* v65 — 2선의 박스 침투 분기 */
          v += (Math.random() > 0.5 ? 6 : 0);
        }
        if (v > bv) { bv = v; best = p; }
      }
      /* v82 ④ — 주고 뛰기: 방금 패스한 미드필더·공격수가 빈 공간으로 들어가는 런을 우선한다 */
      if (V82.on) {
        var v82g = null, v82gv = -1e9, v82i, v82p, v82prog, v82val;
        for (v82i = 0; v82i < players.length; v82i++) {
          v82p = players[v82i];
          if (v82p === carrier || v82p.side !== carrier.side || v82p.off || isGK(v82p)) { continue; }
          if (!(isMidGroup(v82p) || isFwdGroup(v82p))) { continue; }
          if (simTime - (v82p.passT || -99) > V82.giveGoPassT) { continue; }
          if (v82p.runT > 0.2 || isOffsidePos(v82p)) { continue; }
          v82prog = progressOf(v82p.side, v82p.y);
          if (v82prog > 0.82) { continue; }
          if (Math.hypot(v82p.x - carrier.x, v82p.y - carrier.y) < 9) { continue; }
          v82val = 20 + v82prog * 20 + Math.random() * 8;
          if (v82val > v82gv) { v82gv = v82val; v82g = v82p; }
        }
        if (v82g && v82gv >= bv - 4) { best = v82g; bv = v82gv; }
      }
      if (!best) { return; }
      var dir = goalDir(best.side);
      /* v82 ① — 템포: 파이널 서드에서는 침투 거리도 길고 런 지속시간도 길다 */
      var v82run = V82.on ? v82TempoOf(best.side) : 1;
      best.runTo = {
        x: clamp(best.x + (best.baseX < 50 ? 6 : -6) + range(-4, 4), 6, 94),
        y: clamp(line - dir * range(2.2, (sh.name === 'attack' ? 7 : 5.5) * clamp(v82run, 0.9, 1.25)), 4, WORLD_H - 4)
      };
      best.runT = (sh.name === 'attack' ? 1.9 : 1.5) * clamp(v82run, 0.92, 1.18);
      /* v20 ① — 지시한 루트로 침투 방향을 당긴다 */
      if (best.side === 'home' && touch.focus !== 'balance') {
        var fxRun = TOUCH_FOCUS_X[touch.focus];
        best.runTo.x = clamp(best.runTo.x * 0.45 + fxRun * 0.55, 6, 94);
        v20t.focusRun[touch.focus] += 1;
      }
      if (t === 0 && chance(0.5)) { bubbleUnique(best, '🏃 침투!', '#c3a6ff', 1.1); }
    }
  }

  function nearestNToBall(side, n) {
    var cand = [], i, p;
    for (i = 0; i < players.length; i++) {
      p = players[i];
      if (p.side !== side || p.off || isGK(p)) { continue; }
      cand.push({ p: p, d: d2(p, ball) });
    }
    cand.sort(function (a, b) { return a.d - b.d; });
    var out = [];
    for (i = 0; i < cand.length && i < n; i++) { out.push(cand[i].p); }
    return out;
  }

  function updateTargets(dt) {
    var atk = play.atkSide;
    var def = atk === 'home' ? 'away' : 'home';
    var carrier = ball.carrier;
    var pressers = carrier ? assignPressers(def, pressConfig(def)) : [];
    /* v16 — 박스 슬롯 분산 (프레임당 1회, 공격 팀 전원에게 자리 배정) */
    assignBoxSlots(atk);
    /* v14 게겐프레싱 — 볼을 잃은 직후 3명이 반경과 상관없이 즉시 달려든다
       v19 ① — 게겐프레싱 팀은 전환 창 첫 3초만 '2+1' 즉시 카운터프레스 버스트를 쓴다.
       그 뒤에는 v18의 1~2인 압박 상한으로 돌아와 3줄 블록을 다시 세운다. */
    if (carrier) {
      var stDef = styleOf(def);
      if (stDef.counterPress > 0 && play.recoverT > 0 && play.recoverSide === def) {
        var burst = (stDef.key === 'gegenpress' && trans.side && trans.side !== def && trans.t > (trans.t0 - 3));
        var swarm = nearestNToBall(def, Math.min(burst ? 3 : 2, stDef.counterPress));
        if (swarm.length > 1) {
          pressers = swarm;
          if (!play.swarmed) { play.swarmed = true; tele.swarm[def] += 1; }
          if (burst && !play.burstOn) { play.burstOn = true; v19t.burst[def] += 1; }
        }
      }
      /* v45 — 압박·역습 카드: 공을 잃은 직후 반경과 상관없이 3명이 즉시 달라든다(카운터프레스 버스트) */
      if (def === 'home' && play.recoverT > 0 && play.recoverSide === 'home' &&
          (buffOf('press') > 0 || buffOf('counter') > 0)) {
        var swarm3 = nearestNToBall('home', 3);
        if (swarm3.length > 2) {
          pressers = swarm3;
          if (!play.swarmed) { play.swarmed = true; tele.swarm.home += 1; }
        }
      }
    }
    /* v71 — 이번 틱에 실제로 공을 압박하는 선수 표시(완급·스프린트 판정용) */
    var ip0;
    for (ip0 = 0; ip0 < players.length; ip0++) { players[ip0].pressNow = false; }
    for (ip0 = 0; ip0 < pressers.length; ip0++) { if (pressers[ip0]) { pressers[ip0].pressNow = true; } }
    if (carrier) {
      assignMarks(def);
      play.supT -= dt;
      if (play.supT <= 0) { play.supT = 0.4; assignSupport(carrier); }
      /* v45 — 압박/역습 카드가 켜져 있고 2명 이상이 실제로 달라붙었을 때 콜아웃(4초에 한 번) */
      if (carrier.side !== 'home' && def === 'home' && pressers.length >= 2 &&
          (buffOf('press') > 0 || buffOf('counter') > 0) && simTime - (v45t.lastPressCall || -99) > 4) {
        v45t.lastPressCall = simTime;
        tacCall('⚡ 압박!', '#ff9f8a');
      }
    } else {
      play.supList = null;
    }
    /* v18 ② 계측: 한 프레임에 공 소유자에게 붙는 수비 인원 (목표 1~2명) */
    if (pressers.length > v18t.pressMax[def]) { v18t.pressMax[def] = pressers.length; }
    /* v20 ① 계측: 홈팀이 공 소유자에게 붙이는 압박 인원 (지시 변경의 효과) */
    if (def === 'home') {
      v20t.pressFrames += 1;
      v20t.pressSum += pressers.length;
      if (pressers.length > v20t.pressMax) { v20t.pressMax = pressers.length; }
    }
    if (pressers.length > 2) { v19t.press3 += 1; }     /* v19: 게겐프레싱 3초 버스트 프레임만 */
    var i, p;
    for (i = 0; i < players.length; i++) {
      p = players[i];
      if (p.off) { continue; }
      /* v29 ② — 세트피스 대기 동안에는 각자 배정된 전용 대형 좌표를 지킨다.
         (예전엔 sendTo 로 잡은 자리를 이 함수가 바로 덮어써서 대형이 무너졌다) */
      if (play.phase === 'setpiece' && play.setpiece && p.setPos) {
        p.tx = p.setPos.x; p.ty = p.setPos.y; p.kind = 'set';
        continue;
      }
      if (isGK(p)) { gkTarget(p); continue; }
      if (p === carrier) { carrierTarget(p); continue; }
      if (!carrier) {
        if (ball.kind === 'pass' || ball.kind === 'shot') {
          if (p === ball.receiver) {
            /* v50 ① — 리시버는 제자리에 서서 기다리지 않고 낙하 지점으로 마중 나간다 */
            var aimX = ball.aim ? ball.aim.x : ball.x, aimY = ball.aim ? ball.aim.y : ball.y;
            p.tx = clamp(aimX + (ball.vx || 0) * 0.05, 3, WORLD_W - 3);
            p.ty = clamp(aimY + (ball.vy || 0) * 0.05, 3, WORLD_H - 3);
            if (!(p.meetT > 0)) { v50t.meetPass += 1; }
            p.meetT = 0.30;
            p.kind = 'receive';
            continue;
          }
          var chase = nearestToBall(p.side, 10);
          if (chase === p) { p.tx = ball.x; p.ty = ball.y; continue; }
        } else {
          /* v50 — 굴러가는 루즈볼은 필드 플레이어가 실제로 쫓아가 잡는다.
             v105 (치명 버그) — 호진님 실플레이 제보: "볼이 애들이 없는곳으로 가면 적만가고 우리팀은 안감".
               v104까지는 **공격 팀만** V50.atkChaseR(10유닛) 안에 있을 때만 쫓아서, 공이 공격 팀
               근처가 아닌 빈 공간(코너·하프스페이스 등)으로 굴러가면 공격 팀은 아무도 달려가지 않고
               수비 팀만 공을 쓸어담았다. 이제 **양 팀 모두** 가장 가까운 필드 플레이어 1명은
               거리·play.atkSide 와 무관하게 공을 쫓는다. 대형은 v82 앵커 스프링의 압박 허용
               반경이 지켜 주고, 한 팀에서 나가는 건 최단거리 1명뿐이다. */
          var loose = nearestFieldToBall(p.side);
          if (loose === p) {
            p.tx = ball.x; p.ty = ball.y; p.kind = 'chase'; continue;
          }
        }
      }
      if (p.side === atk) { attackTarget(p); }
      else if (pressers.indexOf(p) >= 0) { chaseTarget(p); }
      else { defendTarget(p); }
    }
    /* ═════════ v75 — 인플레이 수비 질서(안전장치) ═════════
       호진님 지적: "공이 박스로 들어오면 골키퍼는 골라인을 떠나 앞으로 나오는데,
       수비수들은 골키퍼 등 뒤로 내려가 수비한다." 실제 축구에 그런 그림은 없다.
       일반 인플레이(play) · 우리 GK가 정상 위치(gkRush 아님) · 공이 GK보다 앞 — 이 세 조건이면
       수비수(DF)의 **최종 목표**가 GK의 현재/목표 위치보다 최소 dfGap 만큼 앞서게 보정한다.
       (목표만 올리고 실제 이동은 각자 속도·관성에 맡긴다) */
    if (V75.on && play.phase === 'play') {
      for (var s5 = 0; s5 < 2; s5++) {
        var sd5 = s5 ? 'away' : 'home';
        var gk5 = goalkeeper(sd5);
        if (!gk5 || gk5.off || gk5.gkRush) { continue; }
        var gy5 = ownGoalY(sd5), dr5 = goalDir(sd5);
        var dGk5 = Math.max((gk5.y - gy5) * dr5, (gk5.ty - gy5) * dr5);
        if ((ball.y - gy5) * dr5 <= dGk5) { continue; }
        if (dGk5 > V75.gkNormMax) { continue; }   /* 코너로 골키퍼가 올라간 순간은 제외 */
        var minD5 = dGk5 + V75.dfGap;
        for (var i5 = 0; i5 < players.length; i5++) {
          var p5 = players[i5];
          if (p5.side !== sd5 || p5.off || isGK(p5) || groupOf(p5) !== 'DF') { continue; }
          if ((p5.ty - gy5) * dr5 < minD5) { p5.ty = gy5 + dr5 * minD5; }
        }
      }
    }
    void dt;
  }

  function chaseTarget(p) {
    var lead = 0.12;
    var tx = clamp(ball.x + ball.vx * lead, 3, 97);
    var ty = clamp(ball.y + ball.vy * lead, 3, WORLD_H - 3);
    /* v82 ② — 앵커 테더: 공을 쫓더라도 자기 자리에서 허용 반경 밖까지 끌려나가지 않는다.
       (앵커 반경을 넘는 추적 목표는 경계선으로 잘라 대형이 붕괴하지 않게 한다.
        남은 초과분은 movePlayer 의 스프링이 부드럽게 되돌린다) */
    if (V82.on && V82.tether) {
      var an82 = anchorOf(p), r82 = v82AnchorR(p, true);
      var dx82 = tx - an82.x, dy82 = ty - an82.y, dd82 = Math.hypot(dx82, dy82);
      if (dd82 > r82) {
        tx = an82.x + dx82 / dd82 * r82;
        ty = an82.y + dy82 / dd82 * r82;
        v82t.tetherN += 1;
      }
    }
    p.tx = tx; p.ty = ty; p.kind = 'chase';
  }

  /* ────── v16 — 박스 침투 타겟 슬롯 ──────
     공격수들이 모두 같은 점을 향해 달려들어 GK·수비와 한 덩어리가 되던 문제를 없앤다.
     박스에 들어가는 무명 공격수는 니어 포스트 / 페널티 스팟 / 파 포스트 / 아크 정면
     내 자리로 나눠 서고, 공을 몬 1명만 자유롭게 슈팅 각을 잡는다. */
  function assignBoxSlots(atkSide) {
    var i, p, cand = [], yg = attackGoalY(atkSide), dir = goalDir(atkSide);
    var carrier = ball.carrier;
    for (i = 0; i < players.length; i++) { players[i].boxSlot = null; }
    if (!carrier && play.phase !== 'play' && play.phase !== 'setpiece') { return; }
    /* 니어/파 포스트는 공 쪽을 기준으로 — 터치라인 근처에서만 뒤집어 목표가 튀지 않게 */
    if (ball.x < 40) { play.boxLeft = true; }
    else if (ball.x > 60) { play.boxLeft = false; }
    if (play.boxLeft == null) { play.boxLeft = true; }
    var nearX = play.boxLeft ? 40 : 60, farX = 100 - nearX;
    var slots = [
      /* v54 — 슬롯을 **박스 안**으로 내렸다. v53은 니어/파 16.5 · 스팟 22 · 아크 30.5 로
         모두 박스 밖이라, 크로스·컷백을 받는 선수가 박스 밖에서 슈팅했다(박스 안 슈팅 13%). */
      { name: '니어포스트', x: nearX, d: V54.slotNear },
      { name: '페널티스팟', x: 50, d: V54.slotSpot },
      { name: '파포스트', x: farX, d: V54.slotFar },
      { name: '아크정면', x: 50 + (play.boxLeft ? 5 : -5), d: V54.slotArc }
    ];
    for (i = 0; i < players.length; i++) {
      p = players[i];
      if (p.side !== atkSide || p.off || isGK(p) || p === carrier) { continue; }
      if (!isFwdGroup(p) && !(isMidGroup(p) && (p.pos === 'AM' || p.pos === 'CM'))) { continue; }
      cand.push(p);
    }
    /* v69 ② — 수적 우위 팀은 여유 선수 한 명이 박스로 한 발 더 들어와 수적 우위를 마무리에 쓴다.
       수적 열세 팀은 박스 인원을 줄려 실점 위험을 관리한다. */
    if (V69.on) {
      var dBox = numAdvOf(atkSide);
      if (dBox < 0) { slots = slots.slice(0, V69.shortBox); }
      else if (dBox > 0) {
        slots = slots.concat([{ name: '세컨드', x: clamp(50 + (play.boxLeft ? -9 : 9), 14, 86), d: V54.slotArc + 4.5 }]);
      }
    }
    /* 기본 위치(x) 순으로 고정 배정 — 프레임마다 자리가 바뀌지 않는다 */
    cand.sort(function (a, b) {
      if (Math.abs(a.baseX - b.baseX) > 0.01) { return a.baseX - b.baseX; }
      return String(a.name) < String(b.name) ? -1 : 1;
    });
    /* v71 — 문전 쇄도(호진님 지적): 공이 최종 3분의 1에 들어오면 최전방 한 명이
       페널티스팟이 아니라 골 에어리어(6야드)까지 파고들어 1:1 슛 자리를 만든다. */
    var progBox = progressOf(atkSide, ball.y);
    v71t.dbg = { prog: Math.round(progBox * 100) / 100, n: cand.length };
    if (progBox > 0.68 && cand.length > 1) {
      var bestI = -1, bestV = -1e9, ci;
      for (ci = 0; ci < cand.length; ci++) {
        var cq = cand[ci];
        if (!isFwdGroup(cq)) { continue; }
        /* 결정력(fin) — 세부 스탯이 없으면 중립값. NaN 이면 비교가 전부 실패한다 */
        var finV = 50;
        if (cq.player) {
          var ssV = null;
          try { ssV = DS.subStats(cq.player); } catch (e) { ssV = null; }
          if (ssV && typeof ssV.fin === 'number') { finV = ssV.fin; }
          else if (cq.player.stats && typeof cq.player.stats.fin === 'number') { finV = cq.player.stats.fin; }
        }
        var fv = finV + ((cq.pos === 'ST' || cq.pos === 'CF') ? 8 : 0) - Math.abs(cq.baseX - 50) * 0.4;
        if (fv > bestV) { bestV = fv; bestI = ci; }
      }
      if (bestI >= 0) {
        var ghost = cand.splice(bestI, 1)[0];
        ghost.boxSlot = { name: '문전', x: clamp(50 + (ball.x < 50 ? 4.5 : -4.5), 42, 58), y: yg - dir * 5.2 };
        ghost.boxSlot.w = clamp((progBox - 0.68) / 0.16, 0.30, 1);
        v71t.boxRush[atkSide] += 1;
      }
    }
    for (i = 0; i < cand.length && i < slots.length; i++) {
      cand[i].boxSlot = { name: slots[i].name, x: slots[i].x, y: yg - dir * slots[i].d };
    }
  }

  function carrierTarget(p) {
    var dir = goalDir(p.side);
    var gy = attackGoalY(p.side);
    var opp = nearestOpponent(p, 20);
    var avoid = 0;
    if (opp.player && opp.dist < 9) {
      avoid = (p.x >= opp.player.x ? 1 : -1) * (9 - opp.dist) * 0.7;
    }
    if (p.dribbleX != null && p.dribbleT > 0) {
      p.tx = clamp(p.dribbleX, 5, 95);
      p.ty = clamp(p.dribbleY, 4, WORLD_H - 4);
      return;
    }
    var tx = p.x + (50 - p.x) * 0.10 + avoid;
    var ty = p.y + dir * 9;
    if (Math.abs(p.y - gy) < 18) { tx = p.x + (50 - p.x) * 0.3 + avoid; }
    /* v20 ② — 인버티드 윙어는 볼을 몰 때도 터치라인 대신 하프스페이스로 접어 들어온다 */
    if (isInverted(p) && Math.abs(p.x - 50) > 24) {
      tx = p.x + (50 - p.x) * 0.30 + avoid * 0.5;
      ty = p.y + dir * 8;
    }
    p.tx = clamp(tx, 6, 94);
    p.ty = clamp(ty, 4, WORLD_H - 4);
  }

  /* ═════════ v69 ③ — 포메이션 인 포제션 대형 ═════════
     같은 4-3-3이라도 공을 잡으면 DM이 원볼란치 축으로 내려서고 양쪽 8번이 하프스페이스로
     올라가며 풀백이 윙어와 한 줄을 이루는 2-3-5가 된다. 4-2-3-1은 더블 볼란치 삼각 빌드업 +
     10번이 상대 미드-수비 사이 포켓을 점유하고, 3-5-2는 3백을 넓게 벌리고 윙백이 터치라인
     최전방까지 올라가 투톱이 채널로 침투한다. 4-4-2는 정통 두 줄 뒤에 투톱이 하나 내려오고
     하나가 뒷공간으로 뛰는 짝 움직임을 만든다. (진행도 0=자기 골문, 1=상대 골문) */
  var V69_PROG = { build: 0, mid: 1, wide: 2, final: 3 };
  function stageIdxOf(st) { return V69_PROG[st] == null ? 1 : V69_PROG[st]; }
  function progY(side, prog) { return ownGoalY(side) + goalDir(side) * WORLD_H * prog; }
  function v69CountPos(side, list) {
    var n = 0, i, p;
    for (i = 0; i < players.length; i++) {
      p = players[i];
      if (p.off || p.side !== side) { continue; }
      if (list.indexOf(p.pos) >= 0) { n += 1; }
    }
    return n;
  }
  function v69ShapeTarget(p, st) {
    var side = p.side;
    var fam = DS.familyOf ? DS.familyOf(formationOf(side)) : formationOf(side);
    if (fam !== '4-3-3' && fam !== '4-2-3-1' && fam !== '3-5-2' && fam !== '3-4-2-1' && fam !== '4-4-2') { return null; }
    var s = stageIdxOf(st);
    var pos = p.pos, left = p.baseX < 50, sg = left ? -1 : 1;
    var sameSideBall = (sg === (ball.x < 50 ? -1 : 1));
    var nF = 0, nCB = 0;
    var prog = null, w = null;
    function pk(a) { return a[s > 3 ? 3 : s]; }
    if (pos === 'GK') { return null; }
    if (fam === '4-3-3') {
      if (pos === 'CB') { prog = pk([0.20, 0.26, 0.30, 0.32]); w = pk([22, 20, 19, 18]); }
      else if (pos === 'LB' || pos === 'RB') {
        prog = pk([0.36, 0.50, 0.63, 0.69]);
        w = (s === 0 && sameSideBall) ? 12 : 41;          /* 빌드업에서 볼 쪽 풀백은 중앙으로 접힌다 */
      } else if (pos === 'DM') { prog = pk([0.27, 0.36, 0.44, 0.50]); w = 6; }
      else if (pos === 'CM') { prog = pk([0.42, 0.54, 0.64, 0.72]); w = 13; }
      else if (pos === 'LWF' || pos === 'RWF') { prog = pk([0.60, 0.70, 0.80, 0.86]); w = pk([41, 41, 38, 33]); }
      else if (isFwdGroup(p)) { prog = pk([0.66, 0.74, 0.84, 0.90]); w = 0; }
    } else if (fam === '4-2-3-1') {
      if (pos === 'CB') { prog = pk([0.19, 0.24, 0.27, 0.29]); w = 20; }
      else if (pos === 'LB' || pos === 'RB') {
        prog = pk([0.36, 0.50, 0.62, 0.68]);
        w = (!sameSideBall && s >= 1) ? 17 : 41;          /* 반대쪽 풀백은 3-2 휴식처로 접힌다 */
      } else if (pos === 'DM') { prog = pk([0.25, 0.33, 0.40, 0.44]); w = 11; }
      else if (pos === 'CM') { prog = pk([0.38, 0.48, 0.58, 0.64]); w = 12; }
      else if (pos === 'AM') { prog = pk([0.50, 0.60, 0.70, 0.76]); w = 3; }
      else if (pos === 'LWF' || pos === 'RWF') { prog = pk([0.58, 0.68, 0.78, 0.85]); w = pk([41, 41, 38, 33]); }
      else if (isFwdGroup(p)) { prog = pk([0.64, 0.73, 0.84, 0.90]); w = 0; }
    } else if (fam === '3-5-2' || fam === '3-4-2-1') {
      if (pos === 'CB') {
        nCB = v69CountPos(side, ['CB']);
        prog = pk([0.17, 0.21, 0.25, 0.27]);
        w = (nCB >= 3 && Math.abs(p.baseX - 50) > 6) ? pk([24, 22, 20, 19]) : 0;
      } else if (pos === 'LWB' || pos === 'RWB') { prog = pk([0.36, 0.54, 0.70, 0.78]); w = 46; }
      else if (pos === 'DM') { prog = pk([0.28, 0.38, 0.48, 0.54]); w = 12; }
      else if (pos === 'CM') { prog = pk([0.34, 0.44, 0.54, 0.61]); w = 0; }
      else if (pos === 'AM') { prog = pk([0.50, 0.60, 0.70, 0.78]); w = 14; }
      else if (isFwdGroup(p)) {
        nF = v69CountPos(side, ['ST', 'CF']);
        prog = pk([0.66, 0.75, 0.85, 0.90]); w = nF >= 2 ? 8 : 0;
      }
    } else if (fam === '4-4-2') {
      if (pos === 'CB') { prog = pk([0.19, 0.24, 0.27, 0.29]); w = 20; }
      else if (pos === 'LB' || pos === 'RB') {
        prog = pk([0.34, 0.46, 0.58, 0.64]);
        if (sameSideBall && s >= 1) { prog += 0.04; }
        w = 41;
      } else if (pos === 'LM' || pos === 'RM' || pos === 'LWF' || pos === 'RWF') {
        prog = pk([0.48, 0.58, 0.70, 0.76]); w = 41;
      } else if (pos === 'DM' || pos === 'CM') { prog = pk([0.38, 0.48, 0.58, 0.64]); w = 11; }
      else if (isFwdGroup(p)) {
        nF = v69CountPos(side, ['ST', 'CF']);
        if (nF >= 2) {
          /* 투톱 짝 움직임 — 왼쪽(기준) 하나는 내려와 연결, 오른쪽 하나는 뒷공간으로 */
          if (left) { prog = pk([0.50, 0.56, 0.66, 0.68]); w = 5; }
          else { prog = pk([0.66, 0.74, 0.85, 0.90]); w = 6; }
        } else { prog = pk([0.58, 0.66, 0.80, 0.86]); w = 0; }
      }
    }
    if (prog == null) { return null; }
    var x = 50 + sg * w + (ball.x - 50) * V69.shapeBallK;
    return { x: clamp(x, 4, 96), y: progY(side, prog) };
  }

  function attackTarget(p) {
    var z = p.zone;
    var st = play.stage;
    var m = metricsOf(p.side);
    var sty = styleOf(p.side);
    var a = anchorOf(p);
    var push = stagePush(p, st);
    var g = groupOf(p);
    /* v25 ② — 공 쪽 압축을 더 줄여 22명이 한 구역에 뭉치는 체감을 완화한다 */
    /* v67 ③ — 공 쪽 압축을 한 단계 더 줄인다(팀이 공에 몰려 보이던 체감) */
    var kx = (g === 'DF' ? 0.09 : (g === 'MF' ? 0.10 : 0.075)) * V67.atkKx;
    var ky = (g === 'DF' ? 0.05 : (g === 'MF' ? 0.065 : 0.075)) * V67.atkKy;
    var spread = 1.06 + clamp(m.width + sty.width, 20, 99) / 100 * 0.60;   /* 폭 지표 + 감독 전술 */
    /* 공에서 먼 선수일수록 자기 구역을 지킨다 (전원이 볼로 몰리지 않게) — v25: 거리 감쇠를 더 급하게 */
    /* v67 ③ — 공에서 먼 선수는 더 빨리 자기 자리로 돌아간다(공 주변에 인원이 몰리던 체감) */
    var hold = clamp(1 - (Math.hypot(p.x - ball.x, p.y - ball.y) - 12 * PITCH_K) / (40 * V67.holdSpan * PITCH_K), 0.08, 1);
    var tx = 50 + (a.x - 50) * spread + (ball.x - 50) * kx * hold;
    var ty = a.y + (ball.y - MID_Y) * ky * hold + z.dir * push;

    /* 반대편 윙어는 폭을 유지해 전환 패스 각을 만든다 */
    var farWing = (a.x < 38 && ball.x > 62) || (a.x > 62 && ball.x < 38);
    if (farWing && !isFwdGroup(p) && st !== 'final') {
      tx = 50 + (a.x - 50) * (spread + 0.16);
    }

    /* 측면: 윙어·윙백은 전 구간에서 터치라인을 넓게 쓴다 */
    if (p.pos === 'LWF') { tx = sideX(p, st === 'build' ? 11 : 3.5); }
    else if (p.pos === 'RWF') { tx = sideX(p, st === 'build' ? 89 : 96.5); }
    else if (p.pos === 'LWB') { tx = sideX(p, st === 'build' ? 9 : 4); }
    else if (p.pos === 'RWB') { tx = sideX(p, st === 'build' ? 91 : 96); }

    /* 윙백 오버래핑: 폭 넓은 백3·백5 포메이션은 터치라인을 타고 박스 옆까지 올라간다 */
    if ((p.pos === 'LWB' || p.pos === 'RWB') && m.width >= 64) {
      tx = sideX(p, p.pos === 'LWB' ? 3 : 97);
      if (st === 'mid' || st === 'wide' || st === 'final') {
        ty = attackGoalY(p.side) - z.dir * (st === 'final' ? 13 : 21);
      }
    }

    /* 최전방: 박스 안으로 파고든다 */
    if (isFwdGroup(p) && st === 'final') {
      ty = attackGoalY(p.side) - z.dir * V54.finalRW;
      tx = 50 + (a.x - 50) * 0.72;
    }

    /* v10 — 공격 전술: 풀백·윙백이 터치라인을 타고 하프라인을 넘어 오버래핑한다 */
    var sh = shapeOf(p.side);
    if (sh.name === 'attack' && (p.pos === 'LB' || p.pos === 'RB' || p.pos === 'LWB' || p.pos === 'RWB')) {
      var leftSide = isLeftLane(p);
      tx = sideX(p, leftSide ? clamp(3.5 + (1 - progressOf(p.side, ball.y)) * 5, 3, 12) : clamp(96.5 - (1 - progressOf(p.side, ball.y)) * 5, 88, 97));
      if (st === 'mid' || st === 'wide' || st === 'final') {
        ty = Math.min(ty, attackGoalY(p.side) - z.dir * (st === 'final' ? 22 : 34));
      }
    }
    /* v10 — 2선 침투: 공격 전술이면 AM/CM이 박스 앞까지 올라와 슈팅 옵션이 된다 */
    if (sh.name === 'attack' && (p.pos === 'AM' || p.pos === 'CM') && (st === 'wide' || st === 'final') && ball.carrier) {
      var carryProg = progressOf(ball.carrier.side, ball.carrier.y);
      if (carryProg > 0.45) {
        ty -= z.dir * (st === 'final' ? 9 : 5);
        tx += (p.baseX < 50 ? 4 : -4);
      }
    } else if (sh.secondLine > 0 && (p.pos === 'AM' || p.pos === 'CM') && st === 'final') {
      ty -= z.dir * 5 * sh.secondLine;
    }

    /* ── v14 감독 전술 철학: 침투 인원 · 하이 라인 · 폭 성향 ── */
    if (sty.throughBias > 1.6 && (g === 'MF' || isFwdGroup(p)) && st !== 'build') { ty -= z.dir * 2.5; }
    if (sty.crossBias > 1.8 && (p.pos === 'LWF' || p.pos === 'RWF') && st !== 'build') {
      tx = sideX(p, p.pos === 'LWF' ? 2.6 : 97.4);
      if (st === 'wide' || st === 'final') { ty -= z.dir * 4; }
    }

    /* ── v14 변칙 포메이션 morph: 공격 시 대형이 실제로 바뀐다 ── */
    var mo = morphOf(p.side);
    if (mo) {
      if (mo.boxMid > 0 && (p.pos === 'DM' || ((p.pos === 'LB' || p.pos === 'RB') && (mo.fbIn || 0) >= 0.5))) {
        var cx2 = p.baseX < 50 ? 42.5 : 57.5;
        tx = tx * (1 - 0.72 * mo.boxMid) + cx2 * (0.72 * mo.boxMid);
        if (st !== 'build') { ty -= z.dir * 5 * mo.boxMid; }
      }
      if (mo.wbUp > 0 && (p.pos === 'LWB' || p.pos === 'RWB')) {
        if (st === 'mid' || st === 'wide' || st === 'final') {
          tx = sideX(p, p.pos === 'LWB' ? 3.6 : 96.4);
          ty -= z.dir * (st === 'final' ? 18 : 27);
        }
      }
      if (mo.diamond > 0 && (p.pos === 'LWF' || p.pos === 'RWF')) {
        if (st === 'wide' || st === 'final') {
          tx += (p.baseX < 50 ? 11 : -11);
          ty -= z.dir * 6;
        }
      }
      if (mo.fbIn > 0 && (p.pos === 'LB' || p.pos === 'RB') && st !== 'build') {
        tx += (p.baseX < 50 ? 9 : -9) * mo.fbIn;
      }
      if (mo.wingHigh > 0 && (p.pos === 'LWF' || p.pos === 'RWF')) {
        tx = sideX(p, p.pos === 'LWF' ? 3 : 97);
        if (st !== 'build') { ty -= z.dir * 5; }
      }
    }

    /* 하프스페이스 카드: AM/WF 대각선 침투 (v45 — 침투 깊이 8→13) */
    if (buffOf('atk') > 0 && (p.pos === 'AM' || p.pos === 'LWF' || p.pos === 'RWF') && st !== 'build') {
      ty += z.dir * 13;
      tx += (a.x < 50 ? 11 : -11);
    }
    /* 라인 브레이크: 중원 한 칸 전진 (v45 4→8) */
    if (buffOf('through') > 0 && g === 'MF') { ty += z.dir * 8; }
    /* 골키퍼 빌드업: 후방 라인도 함께 올라와 짧은 패스 각을 만든다 */
    if (buffOf('build') > 0 && (isGK(p) || isDefGroup(p))) { ty += z.dir * 5; }
    /* 오프사이드 트랩: 수비 라인이 동시에 전진 */
    if (p.side === 'home' && buffOf('offside') > 0 && g === 'DF' && ball.y < 70) { ty += z.dir * 5; }
    /* v45 — 가짜 9번: 최전방이 내려오고 2선이 그 자리로 파고든다 */
    if (p.side === 'home' && buffOf('false9') > 0 && st !== 'build') {
      if (p.pos === 'ST' || p.pos === 'CF') { ty -= z.dir * 7; }
      else if (p.pos === 'AM' || isMidGroup(p)) { ty += z.dir * 6; }
    }
    /* v45 — 타겟맨 포스트: 최전방이 볼을 등지고 버티며 세컨볼 자리를 만든다 */
    if (p.side === 'home' && buffOf('target') > 0 && (p.pos === 'ST' || p.pos === 'CF') && st !== 'build') {
      ty -= z.dir * 5;
      tx = 50 + (tx - 50) * 0.6;
    }

    /* ── v69 ③ — 포메이션 인 포제션 대형 (2-3-5 · 더블 볼란치+10번 포켓 · 윙백 폭 · 투톱 짝) ── */
    if (V69.on) {
      var t69 = v69ShapeTarget(p, st);
      if (t69) {
        var w69 = V69.shapeW;
        /* v69 ① — 수적 열세면 전진 폭을 줄여 두 줄을 유지한다 */
        if (numAdvOf(p.side) < 0) { w69 *= V69.shortPushK; }
        tx = tx * (1 - w69) + t69.x * w69;
        ty = ty * (1 - w69) + t69.y * w69;
        v69t.shape[p.side] += 1;
      }
    }
    /* v69 ④ — 선수비 후역습: 탈취 후 5초 동안 중원·최전방이 한꺼번에 뛰어오른다 */
    if (V69.on && v69Counter.t > 0 && v69Counter.side === p.side && p !== ball.carrier) {
      var cw69 = clamp(v69Counter.t / v69Counter.t0, 0, 1);
      if (isFwdGroup(p)) { ty -= z.dir * V69.counterPush * cw69; }
      else if (isMidGroup(p)) { ty -= z.dir * V69.counterPush * 0.55 * cw69; }
    }

    /* 삼각 지원: 볼 주변 동료가 패스 각으로 벌어진다 */
    if (p.supportT > 0 && p.support) {
      tx = tx * 0.42 + p.support.x * 0.58;
      ty = ty * 0.42 + p.support.y * 0.58;
    }
    /* 수비 뒷공간 대각선 침투 */
    if (p.runT > 0 && p.runTo) {
      tx = tx * 0.34 + p.runTo.x * 0.66;
      ty = ty * 0.34 + p.runTo.y * 0.66;
    }

    /* ── v15: 공 없는 움직임을 진짜 축구처럼 ── */
    var carrierV = ball.carrier;
    var gyv = attackGoalY(p.side);
    var oLine = offsideLineY(p.side === 'home' ? 'away' : 'home');

    /* ① 빌드업: CB가 좌우로 벌리고, DM이 내려와 삼각 패스 각을 만들고, 윙백이 전진한다 */
    if (st === 'build') {
      if (p.pos === 'CB') {
        tx = p.baseX < 50 ? 24 : 76;
        ty = a.y - z.dir * 1.5;
      } else if (p.pos === 'DM') {
        tx = 50 + (a.x - 50) * 0.7;
        ty = a.y + z.dir * 3.5;
      } else if (p.pos === 'LB' || p.pos === 'RB' || p.pos === 'LWB' || p.pos === 'RWB') {
        ty = a.y - z.dir * 8;
      }
    }

    /* ② 스트라이커: 오프사이드 라인 끝자락을 타며 좌우로 흔들다가 뒷공간으로 침투 */
    if (isFwdGroup(p) && carrierV && (st === 'build' || st === 'mid')) {
      var sLine0 = supportLineY(p.side);
      tx = 50 + (a.x - 50) * 0.75 + Math.sin(simTime * 0.85 + p.baseX * 0.11) * 7;
      ty = sLine0 - z.dir * 2.8;                      /* v39c — 라인에 붙지 않고 2.8 뒤에서 대기 */
      if (chance(0.008)) {
        p.runTo = { x: clamp(tx + range(-9, 9), 6, 94), y: clamp(sLine0 - z.dir * range(7, 15), 4, WORLD_H - 4) };
        p.runT = 1.6;
        bubbleUnique(p, '🏃 뒷공간!', '#c3a6ff', 1.1);
      }
    }

    /* ②-b v16 — 박스 안 타겟 슬롯: 니어포스트·페널티스팟·파포스트·아크정면으로 분산
       공을 몬 선수가 없어도(크로스·슛이 날아가는 중) 슬롯을 잠그한 자리를 지킨다. */
    if (p.boxSlot) {
      var carryProg2 = progressOf(p.side, ball.y);
      if (carryProg2 > 0.50) {
        var slotW = clamp((carryProg2 - 0.50) / 0.22, 0, 1) * (p.boxSlot.w != null ? p.boxSlot.w : 0.84);
        tx = tx * (1 - slotW) + p.boxSlot.x * slotW;
        ty = ty * (1 - slotW) + p.boxSlot.y * slotW;
      }
    }

    /* ═════════ v54 — 현대 롤 11종의 실제 움직임 특이점 ═════════
       v53까지 엔진에 연결돼 있던 롤은 인버티드·레지스타·b2b·메짤라·윙백·ifb·bpd·스위퍼 정도였고,
       포처·타겟맨·폴스나인은 이름만 있고 움직임이 일반 공격수와 같았다. v54는 11종 전부가
       위치 선정에서 서로 다르게 움직인다(계측 v54t.roleTouch 로 확인). */
    var mr = mroleOf(p);
    if (mr) {
      if (!v54t.roleTouch[p.side][mr]) { v54t.roleTouch[p.side][mr] = 0; }
      v54t.roleTouch[p.side][mr] += 1;
    }
    if (mr === 'poacher' && st !== 'build') {
      /* 포처 — 오프사이드 라인 끝자락에 붙어 있다가 라인이 흔들리면 뒷공간으로 튀어나간다. */
      var pLine = supportLineY(p.side);
      ty = pLine - z.dir * 0.8;
      tx = 50 + (a.x - 50) * 0.42;
      if (st === 'final') {
        ty = attackGoalY(p.side) - z.dir * 6.2;
        tx = 50 + (a.x - 50) * 0.28;
      }
      if (chance(0.022 * V54.poachRun) && !(p.poachCool > simTime)) {
        p.runTo = { x: clamp(tx + range(-7, 7), 12, 88), y: clamp(pLine - z.dir * range(3.5, 7.5), 4, WORLD_H - 4) };
        p.runT = 1.15;
        p.poachCool = simTime + 9;
        v54t.poachRun[p.side] += 1;
        bubbleUnique(p, '🏃 포처 침투!', '#ffe28a', 1.0);
      }
    } else if (mr === 'target' && st !== 'build') {
      /* 타겟맨 — 골문 앞 중앙에서 등을 지고 버티며 공중볼·세컨볼 자리를 만든다. */
      ty = attackGoalY(p.side) - z.dir * (st === 'final' ? 10.2 : 15.5);
      tx = 50 + (a.x - 50) * 0.26;
      if (ball.carrier && ball.carrier.side === p.side) { tx += (ball.x - 50) * 0.14; }
      v54t.targetHold[p.side] += 1;
    } else if (mr === 'false9' && (st === 'build' || st === 'mid')) {
      /* 폴스 나인 — 최전방이 미드필드까지 내려와 숫자를 만들고(하강), 2선이 그 뒷공간으로 들어간다. */
      ty = supportLineY(p.side) - z.dir * V54.f9Drop;
      tx = 50 + (a.x - 50) * 0.55;
      if (p.f9State !== 'drop') { p.f9State = 'drop'; v54t.f9Drop[p.side] += 1; }
    } else if (mr === 'false9' && st === 'final') {
      ty = attackGoalY(p.side) - z.dir * 7.6;
      if (p.f9State !== 'burst') { p.f9State = 'burst'; v54t.f9Burst[p.side] += 1; }
    }

    /* ③ 측면 돌파: 같은 쪽 윙백이 바깥으로 오버래핑, 반대편 윙어는 박스 먼 쪽으로 침투 */
    if (carrierV && carrierV.side === p.side && carrierV !== p && (st === 'wide' || st === 'final')) {
      var ballLeft = ball.x < 50;
      var isWB = (p.pos === 'LB' || p.pos === 'LWB' || p.pos === 'RB' || p.pos === 'RWB');
      var wbLeft = isLeftLane(p);
      if (isWB && ballLeft === wbLeft) {
        tx = ballLeft ? 2.6 : 97.4;
        ty = clamp(ball.y + z.dir * 4, 4, WORLD_H - 4);
      }
      if ((p.pos === 'LWF' || p.pos === 'RWF') && isLeftLane(p) !== ballLeft) {
        tx = 50 + (ballLeft ? 10 : -10);
        ty = gyv - z.dir * 11;
      }
    }

    /* ⑤ 오프사이드 라인 존중: 공이 라인 뒤에 있는 동안 비소유 공격수는 라인 안쪽에 머문다
       (라인을 넘는 것은 침투 러닝이 걸린 순간에만) */
    if (p !== carrierV && !isDefGroup(p)) {
      var sLine = supportLineY(p.side);
      var ballBeyond = z.dir < 0 ? (ball.y < sLine) : (ball.y > sLine);
      if (!ballBeyond && p.runT <= 0.15) {
        var lim = sLine - z.dir * 2.2;                /* v39c — 안전 마진 1.8 → 2.2 */
        if (z.dir < 0) { if (ty < lim) { ty = lim; } }
        else if (ty > lim) { ty = lim; }
      }
    }

    /* ⑤-b v16 — GK 보호: 공을 몬 1명 말고는 상대 골키퍼 코앞에 붙지 않는다 */
    if (p !== carrierV) {
      var ogk = goalkeeper(p.side === 'home' ? 'away' : 'home');
      if (ogk) {
        var guardPx = 1.6 * 2 * SPR_H * TOKEN_R;          /* GK 중심에서 1.6 지름 이상 */
        var gdx = tx - ogk.x, gdy = ty - ogk.y;
        var grt = sepRates(clamp(ogk.x / WORLD_W, 0, 1));
        var gd = Math.hypot(gdy * grt.ky, gdx * grt.kx);
        if (gd < guardPx) {
          if (gd < 0.001) { gdx = 0; gdy = 1; gd = 1; }
          tx = ogk.x + gdx * guardPx / gd;
          ty = ogk.y + gdy * guardPx / gd;
        }
      }
    }

    /* ── v19 ① — 감독 철학별 공격 패턴 ──
       wingplay : 윙어는 터치라인에 붙어 폭을 끝까지 쓰고, 풀백·윙백이 바깥으로 겹쳐 올라간다
       hybrid3241: 빌드업·중원 전개 중 풀백이 DM 옆 중앙으로 인버트(3-2-4-1)되고 윙어는 폭을 지킨다 */
    if (sty.key === 'wingplay') {
      if (p.pos === 'LWF' || p.pos === 'RWF') {
        tx = sideX(p, p.pos === 'LWF' ? 2.2 : 97.8);
        if (st === 'wide' || st === 'final') { ty -= z.dir * 3; }
      } else if ((p.pos === 'LB' || p.pos === 'LWB' || p.pos === 'RB' || p.pos === 'RWB') &&
        carrierV && carrierV.side === p.side && carrierV !== p &&
        (st === 'mid' || st === 'wide' || st === 'final')) {
        tx = sideX(p, (p.pos === 'LB' || p.pos === 'LWB') ? 3.0 : 97.0);
        ty = clamp(ball.y + z.dir * 3, 4, WORLD_H - 4);
        v19t.overlap[p.side] += 1;
      }
    } else if (sty.key === 'hybrid3241' && (st === 'build' || (st === 'mid' && progressOf(p.side, ball.y) < 0.55))) {
      if (p.pos === 'LB' || p.pos === 'RB') {
        tx = 50 + (p.baseX < 50 ? -8.5 : 8.5);
        ty = clamp(a.y + z.dir * 2.5, 6, WORLD_H - 6);
        v19t.invert[p.side] += 1;
      } else if (p.pos === 'LWF' || p.pos === 'RWF') {
        tx = sideX(p, p.pos === 'LWF' ? 5.5 : 94.5);
      }
    }

    /* ── v20 ② 롤·주발 최종 보정 — 스타일·변칙 포메이션이 덮어쓴 마지막 목표를
       선수 자신의 포지션·현대 롤·주발로 다시 잡는다. (패스·지원·침투 블렌딩 뒤에 적용) ── */
    if (isWingerPos(p) && st !== 'build') {
      if (isInverted(p)) {
        /* 반대 발 윙어: 터치라인 대신 하프스페이스 / 박스 앞으로 접어 들어온다 */
        tx = sideX(p, p.pos === 'LWF' ? (st === 'final' ? 39 : 33) : (st === 'final' ? 61 : 67));
        if (st === 'wide' || st === 'final') { ty = attackGoalY(p.side) - z.dir * (st === 'final' ? 15 : 21); }
        v20t.invertedCut[p.side] += 1;
      } else {
        /* 같은 발 윙어: 폭을 끝까지 지키고 크로스 지점으로 간다 */
        tx = sideX(p, p.pos === 'LWF' ? 3.2 : 96.8);
        v20t.wideHold[p.side] += 1;
      }
    }
    if (p.pos === 'DM' && st === 'build') {
      var deepDM = (mroleOf(p) === 'regista' || mroleOf(p) === 'bpd');
      tx = 50 + (a.x - 50) * (deepDM ? 0.55 : 0.7);
      ty = a.y - z.dir * (deepDM ? 7.5 : 4.5);
      if (deepDM) { v20t.dmDrop[p.side] += 1; }
    }
    if ((p.pos === 'LB' || p.pos === 'RB') && mroleOf(p) === 'ifb' && (st === 'build' || st === 'mid')) {
      tx = 50 + (p.baseX < 50 ? -8 : 8);
      v20t.ifbIn[p.side] += 1;
    }
    if ((p.pos === 'CM' || p.pos === 'AM') && (mroleOf(p) === 'b2b' || mroleOf(p) === 'mezzala') &&
      p !== carrierV && (st === 'final' || (st === 'wide' && progressOf(p.side, ball.y) > 0.62))) {
      tx = 50 + (p.baseX < 50 ? -7.5 : 7.5);
      ty = attackGoalY(p.side) - z.dir * 13.5;
      v20t.lateBox[p.side] += 1;
    }
    if (p.pos === 'CF') {
      if (p !== carrierV && (st === 'build' || st === 'mid')) {
        /* 폴스나인: 라인 사이로 내려와 연결 패스를 받는다 */
        tx = 50 + (a.x - 50) * 0.55;
        ty = a.y - z.dir * 7;
        v20t.cfDrop[p.side] += 1;
      }
    } else if (p.pos === 'ST') {
      if (p !== carrierV && carrierV && (st === 'mid' || st === 'wide')) {
        /* 포처·타겟: CB를 붙잡고 오프사이드 라인 끝자락에서 뒷공간을 노린다 */
        tx = 50 + (a.x - 50) * 0.8;
        ty = supportLineY(p.side) - z.dir * 1.2;
        v20t.stBehind[p.side] += 1;
      }
    }
    /* 공격형 윙백 롤: 터치라인을 타고 볼 높이까지 겹쳐 올라가 크로스 지점을 만든다 */
    if (isWingbackPos(p) && mroleOf(p) === 'wingback' && st !== 'build') {
      tx = sideX(p, p.pos === 'LWB' ? 3.4 : 96.6);
      ty = clamp(ball.y + z.dir * 2, 6, WORLD_H - 6);
      v20t.wideHold[p.side] += 1;
    }

    /* v69 ③ — 3-5-2 / 3-4-2-1 투톱은 채널(반대 하프스페이스)로 벌어진다.
       롤(포처·타겟맨)이 중앙으로 당겨도 두 공격수가 같은 점에 서지 않게 마지막에 한 번 잡아 준다. */
    if (V69.on && isFwdGroup(p) && st !== 'build' && p !== carrierV) {
      var fam69 = DS.familyOf ? DS.familyOf(formationOf(p.side)) : formationOf(p.side);
      if ((fam69 === '3-5-2' || fam69 === '3-4-2-1') && v69CountPos(p.side, ['ST', 'CF']) >= 2) {
        var chx = p.baseX < 50 ? 42 : 58;
        tx = tx * 0.45 + chx * 0.55;
      }
    }

    /* ── v29 ① 약측(반대편) 아이솔레이션 ──
       공이 한쪽 측면에 몰렸을 때 반대편 윙어·윙백·풀백이 공 쪽으로 끌려와 22명이
       한 구역에 밀집하면 전환 패스 각이 사라진다. 박스 안 마무리(final)가 아닌
       전개 단계에서는 반대편 넓은 선수가 터치라인 폭을 그대로 지킨다. */
    var ballFlank = ball.x < 34 ? -1 : (ball.x > 66 ? 1 : 0);
    if (ballFlank !== 0 && st !== 'final') {
      var wideRole = (isWingerPos(p) || isWingbackPos(p) || p.pos === 'LB' || p.pos === 'RB');
      if (wideRole && !isInverted(p) && !(p.runT > 0)) {
        var myLeft = isLeftLane(p);
        var farSide = ballFlank < 0 ? !myLeft : myLeft;
        if (farSide) {
          var holdX = myLeft ? 4.8 : 95.2;
          var holdW = st === 'wide' ? 1 : 0.9;
          tx = tx * (1 - holdW) + holdX * holdW;
          if (p._isoFrame !== simFrame) {
            p._isoFrame = simFrame;
            if (p.side === 'home') {
              var wAll = Math.abs(p.x - 50);
              v35t.wideFrames += 1; v35t.wideSum += wAll;
              if (wAll < v35t.wideMin) { v35t.wideMin = wAll; }
            }
          }
          if (p.side === 'home' && p._isoFrame === simFrame) {
            var widNow = Math.abs(p.x - 50);
            v29t.isoFrames += 1;
            v29t.isoFarSum += widNow;
            if (widNow < v29t.isoFarMin) { v29t.isoFarMin = widNow; }
            if (widNow > v29t.isoFarMax) { v29t.isoFarMax = widNow; }
          }
        }
      }
    }

    /* ── v20 ① 공격 루트 지시: 고른 레인으로 목표를 당기고 그쪽에서 한 발 더 전진한다 ── */
    if (p.side === 'home' && touch.focus !== 'balance' && p !== carrierV) {
      var fx0 = TOUCH_FOCUS_X[touch.focus];
      var wF = g === 'DF' ? 0.14 : (g === 'MF' ? 0.36 : 0.52);
      /* 고른 레인에 가까운 선수는 거의 그 자리로, 먼 쪽 선수는 절반만 당긴다 */
      if (Math.abs(tx - fx0) < 26) { wF = Math.min(0.72, wF * 1.5); }
      tx = tx * (1 - wF) + fx0 * wF;
      ty = ty - z.dir * (g === 'DF' ? 0 : (g === 'MF' ? 2.2 : 3.2));
    }

    /* ④ 전술 버튼(수비/군형/공격): 누르면 라인·폭이 눈앞에서 확 달라진다 */
    if (p.side === 'home') {
      var shpV = shapeOf('home').name;
      if (shpV === 'attack') { ty -= z.dir * 4; tx = 50 + (tx - 50) * 1.06; }
      else if (shpV === 'defense') { ty += z.dir * 3; tx = 50 + (tx - 50) * 0.93; }
    }

    p.tx = clamp(tx, z.xMin, z.xMax);
    p.ty = clamp(ty, a.y - z.fwd - 8, a.y + z.back + 8);
    p.ty = clamp(p.ty, 3, WORLD_H - 3);
    /* v16 — 비소유 공격수는 6야드 박스 안으로 빨려 들어가지 않는다 */
    if (p !== carrierV && !isDefGroup(p)) {
      var deepLim2 = attackGoalY(p.side) - z.dir * 9.5;
      if (z.dir < 0) { if (p.ty < deepLim2) { p.ty = deepLim2; } }
      else if (p.ty > deepLim2) { p.ty = deepLim2; }
    }
    p.kind = 'atk';
  }

  /* ─────────────────────────  v18 ② — 수비 3줄 블록(DF–MF–FW) · 존 디펜스  ─────────────────────────
     v17까지 수비수는 '공 좌표'와 '내가 마크하는 상대'만 보고 목표를 잡았다. 그래서 상대가
     자기 진영에서 빌드업할 때도 10명이 공 쪽으로 빨려 들어가 한쪽 터치라인에 뭉쳤다.
     v18은 수비 팀 전체가 같은 세 줄 기준선을 공유하고(blockOf), 좌우로는 자기 구역(lane)을
     지킨다. 공 쪽 이동은 라인당 몇 단위로 제한하고, 깊이는 라인에서 최대 3.5단위만 벗어난다. */
  function blockOf(side) {
    if (blockCache.frame !== simFrame) { blockCache.frame = simFrame; blockCache.home = null; blockCache.away = null; }
    if (blockCache[side]) { return blockCache[side]; }
    var dir = goalDir(side);
    var ownY = ownGoalY(side);
    var atkSide = side === 'home' ? 'away' : 'home';
    var m = metricsOf(side);
    var sty = styleOf(side);
    var sh = shapeOf(side);
    /* 수비 라인 깊이 — 포메이션 line 지표 · 감독 철학 · 전술 버튼 · 카드(lineYOf) 그대로 */
    var depth = Math.abs(lineYOf(side) - ownY);
    /* 공이 우리 골문 쪽으로 깊이 들어올수록 블록 전체가 내려서고, 멀어지면 올라선다 */
    var threat = progressOf(atkSide, ball.y);        /* 1 = 우리 골문 앞 */
    /* v67 ① — 블록 깊이도 전술별 상한(47 / 총공세 50)까지만. 공을 잡고 밀고 올라가더라도
       최후방 라인이 하프라인까지 무작정 올라오지 않는다. */
    var blkCap = effTactic(side) === 'allout' ? V67.blockCapAllout : V67.blockCap;
    depth = clamp(depth + (0.34 - threat) * 11 * PITCH_K, 6 * PITCH_K, blkCap);
    if (play.counterT > 0 && play.counterSide !== side) { depth -= 4; }      /* 역습 대비 라인 하강 */
    if (play.recoverT > 0 && play.recoverSide === side) { depth -= 3; }     /* 볼을 잃고 되돌아오는 중 */
    /* ③ 오프사이드 트랩 — 카드가 살아 있는 동안 4백을 계속 하이 라인으로 민다 (일회성 push 금지)
       v25c (M3) — 올리는 것은 DF·MF 두 줄까지. 최전방(fwY)은 트랩 전 라인에서 계산해,
       공을 되찾은 뒤 이미 상대 라인을 넘어선 채로 서 있던 문제를 없앤다. */
    var trap = (side === 'home' && buffOf('offside') > 0);
    var preTrapDepth = depth;                                   /* 트랩 전 깊이 */
    if (trap) { depth = clamp(depth + 9 * PITCH_K, 14 * PITCH_K, V67.trapCap); }
    /* v39 — 파이브백 잠그기: 블록을 내려 박스를 밀집시킨다 */
    if (side === 'home' && buffOf('parkbus') > 0) { depth = clamp(depth - 11 * PITCH_K, 6 * PITCH_K, blkCap); }
    var lineY = ownY + dir * depth;
    /* 공이 우리 진영이면 DF 라인은 '공과 골문 사이'로 (트랩 중에는 일자 하이 라인을 그대로 둔다)
       v20 ① — 다만 지시한 라인 높이만큼은 공보다 앞/뒤로 설 수 있다. 그래야 '올리기/내리기'가
       공 위치에 묻히지 않고 실제 대형을 바꾼다. */
    if (!trap && threat > 0.5) {
      var lineAdj = (side === 'home' ? (TOUCH_LINE[touch.line] || 0) : 0);
      var tacNow = effTactic(side);
      var tacAdj = tacNow === 'allout' ? 6 : (tacNow === 'attack' ? 3 : (tacNow === 'defense' ? -4 : 0));
      var capY = ball.y - dir * (2 * PITCH_K) - dir * (lineAdj + tacAdj) * PITCH_K;
      if (dir < 0) { lineY = Math.max(lineY, Math.min(capY, WORLD_H - 5 * PITCH_K)); }
      else { lineY = Math.min(lineY, Math.max(capY, 5 * PITCH_K)); }
    }
    lineY = clamp(lineY, 5, WORLD_H - 5);
    /* v67 ① — 마지막 안전장치: 어떤 분기(트랩·공 위치 보정)를 지나도 깊이는 상한을 넘지 않는다 */
    if (dir < 0) { lineY = Math.max(lineY, ownY - blkCap); } else { lineY = Math.min(lineY, ownY + blkCap); }
    var bank = Math.max(8.2, Math.abs(bankYOf(side, 'MF') - lineYOf(side)));      /* DF↔MF 간격 */
    var fwGap = Math.max(bank * 2.18, Math.abs(bankYOf(side, 'FW') - lineYOf(side)));
    /* v81 — 수비 시 3줄 압축: 공이 우리 골문 쪽으로 들어오면 DF–MF–FW 간격을 좁혀
       미드필드와 수비 사이에 생기는 큰 구멍(호진님 "화면상으론 너무 구멍이 많아")을 없앤다. */
    if (V81.on && (!ball.carrier || ball.carrier.side !== side)) {
      var cmpK = clamp((threat - 0.42) / 0.30, 0, 1);
      bank *= 1 - V81.mfK * cmpK;
      fwGap *= 1 - V81.fwK * cmpK;
    }
    var fwLineY = trap ? clamp(ownY + dir * preTrapDepth, 5, WORLD_H - 5) : lineY;
    var widthK = clamp(1.00 + (clamp(m.width + sty.width, 20, 99) - 60) / 100 * 0.36, 0.86, 1.16);
    widthK *= sh.width;                                   /* 수비 전술은 폭을 조금 좁힌다 */
    var b = {
      dir: dir, ownY: ownY, threat: threat,
      dfY: lineY,
      mfY: clamp(lineY + dir * bank, 5, WORLD_H - 5),
      fwY: clamp(fwLineY + dir * fwGap, 5, WORLD_H - 5),
      bank: bank, fwGap: fwGap,
      widthK: clamp(widthK, 0.86, 1.18),
      pull: trap ? 2.6 : V67.pull,       /* 좌우로 공 쪽에 붙을 수 있는 한계(월드 단위) — v67 4.6 */
      flat: trap,                        /* 이 줄(DF)은 일자 하이 라인으로 강제 */
      lanes: { DF: null, MF: null, FW: null }
    };
    /* ③ 계측: 트랩이 켜져 있고 '수비 중'인 프레임의 4백 평균 y와 일자성(표준편차) */
    if (trap && !(ball.carrier && ball.carrier.side === side)) {
      var ys = [], k, q2, mny = 0, acc = 0, j;
      for (k = 0; k < players.length; k++) {
        q2 = players[k];
        if (q2.side === side && !q2.off && !isGK(q2) && isDefGroup(q2) && q2.kind === 'def') { ys.push(q2.y); }
      }
      v18t.trapFrames += 1;
      v18t.trapLineY = lineY;
      if (ys.length > 1) {
        for (j = 0; j < ys.length; j++) { mny += ys[j]; }
        mny /= ys.length;
        for (j = 0; j < ys.length; j++) { acc += (ys[j] - mny) * (ys[j] - mny); }
        v18t.trapSdSum += Math.sqrt(acc / ys.length);
        v18t.trapSdN += 1;
      }
    }
    blockCache[side] = b;
    return b;
  }

  /* 같은 라인 안의 좌우 최소 간격 — 라인마다 선수가 한 점에 겹치지 않게 한다.
     유소년 축구처럼 10명이 한쪽에 뭉치는 현상을 막는 두 번째 장치(존 폭 유지). */
  function groupLanes(side, group, b) {
    if (b.lanes[group]) { return b.lanes[group]; }
    var list = [], i, p;
    for (i = 0; i < players.length; i++) {
      p = players[i];
      if (p.side !== side || p.off || isGK(p) || groupOf(p) !== group) { continue; }
      list.push(p);
    }
    list.sort(function (x, y) {
      if (Math.abs(x.baseX - y.baseX) > 0.01) { return x.baseX - y.baseX; }
      return String(x.name) < String(y.name) ? -1 : 1;
    });
    var gap = group === 'DF' ? 11.0 : 10.4;     /* v52 — 라인 안 좌우 간격 9.5/9.0 → 11.0/10.4 */
    var lanes = [], k;
    for (i = 0; i < list.length; i++) { lanes.push(clamp(50 + (list[i].baseX - 50) * b.widthK, 6, 94)); }
    for (i = 1; i < lanes.length; i++) {
      if (lanes[i] - lanes[i - 1] < gap) { lanes[i] = lanes[i - 1] + gap; }
    }
    for (i = lanes.length - 2; i >= 0; i--) {
      if (lanes[i + 1] - lanes[i] < gap) { lanes[i] = lanes[i + 1] - gap; }
    }
    /* 라인이 좌우로 넘치면 통째로 중앙으로 당겨 폭을 균등하게 유지 */
    var lo = lanes.length ? lanes[0] : 50, hi = lanes.length ? lanes[lanes.length - 1] : 50;
    if (lo < 5) { for (i = 0; i < lanes.length; i++) { lanes[i] += 5 - lo; } }
    if (hi > 95) { for (i = 0; i < lanes.length; i++) { lanes[i] -= hi - 95; } }
    var map = {};
    for (i = 0; i < list.length; i++) { map[list[i].player.id] = clamp(lanes[i], 4, 96); }
    b.lanes[group] = map;
    return map;
  }

  /* v71 — 박스 수비용 CB 순번 캐시(좌→우). 프레임마다 한 번만 만든다. */
  var cbRankCache = { frame: -1, home: null, away: null, nearH: null, nearA: null };
  function cbNearOf(side) {
    if (cbRankCache.frame !== simFrame) { cbRankCache = { frame: simFrame, home: null, away: null, nearH: null, nearA: null }; }
    var key = side === 'home' ? 'nearH' : 'nearA';
    if (cbRankCache[key]) { return cbRankCache[key]; }
    var i, p, best = null, bd = 1e9;
    for (i = 0; i < players.length; i++) {
      p = players[i];
      if (p.side !== side || p.off || p.pos !== 'CB') { continue; }
      var d = Math.hypot(p.x - ball.x, p.y - ball.y);
      if (d < bd) { bd = d; best = p; }
    }
    cbRankCache[key] = best;
    return best;
  }
  function cbRankOf(p) {
    if (cbRankCache.frame !== simFrame) { cbRankCache = { frame: simFrame, home: null, away: null, nearH: null, nearA: null }; }
    var side = p.side, arr = cbRankCache[side], i, j;
    if (!arr) {
      arr = [];
      for (i = 0; i < players.length; i++) {
        var q = players[i];
        if (q.side === side && !q.off && q.pos === 'CB') { arr.push(q); }
      }
      arr.sort(function (a, b) { return a.baseX - b.baseX; });
      cbRankCache[side] = arr;
    }
    for (j = 0; j < arr.length; j++) { if (arr[j] === p) { return { rank: j, n: arr.length }; } }
    return { rank: 0, n: Math.max(1, arr.length) };
  }

  function defendTarget(p) {
    var z = p.zone;
    var a = anchorOf(p);
    var g = groupOf(p);
    var b = blockOf(p.side);
    var lineY = g === 'DF' ? b.dfY : (g === 'MF' ? b.mfY : b.fwY);
    /* 좌우: 내 구역(lane)을 지키고, 공 쪽으로는 b.pull 만큼만 붙는다 (존 디펜스) */
    var laneMap = groupLanes(p.side, g, b);
    var lane = laneMap[p.player.id] != null ? laneMap[p.player.id] : (50 + (a.x - 50) * b.widthK);
    var laneHold = clamp(1 - (Math.hypot(p.x - ball.x, p.y - ball.y) - 26) / (40 * PITCH_K), 0.30, 1);
    var pull = clamp((ball.x - 50) * 0.22, -b.pull, b.pull) * laneHold;
    var tx = lane + pull;
    /* v69 ⑤ — 볼-사이드 슬라이딩: 수비 블록 전체가 공 방향으로 질서 있게 횡이동하며
       중앙 골문 앞 위험 지역을 먼저 잠그고, 반대편 먼 쪽은 폭을 지킨다. */
    if (V69.on) {
      var bsThr = clamp((b.threat - V69.bsThreat) / 0.35, 0, 1);
      var bsNow = clamp((ball.x - 50) * V69.bsK, -V69.bsMax, V69.bsMax) * (0.45 + 0.55 * bsThr);
      tx += bsNow;
      if (Math.abs(ball.x - 50) < 22 && g === 'MF') { tx = 50 + (tx - 50) * 0.92; }
    }
    /* 윙어·풀백·윙백은 수비 시에도 터치라인 폭을 지켜 상대 전환 패스를 막는다 */
    if (p.pos === 'LWF' || p.pos === 'LWB' || p.pos === 'LB' || p.pos === 'RWF' || p.pos === 'RWB' || p.pos === 'RB') {
      tx = isLeftLane(p) ? Math.min(tx, 12) : Math.max(tx, 88);
    }
    /* 깊이: 세 줄 기준선 + 아주 작은 공 오프셋 */
    var ballOff = clamp((ball.y - MID_Y) * 0.05, -2.6, 2.6) * (g === 'DF' ? 1 : 0.7);
    var ty = lineY + ballOff;
    /* 맨마킹: 좌우로는 조금만 따라가고(제 구역을 벗어나지 않게), 깊이는 라인에서 3.5단위까지 */
    if (p.mark && !p.mark.off) {
      var mk = p.mark;
      var w = g === 'DF' ? 0.30 : 0.20;
      tx = tx * (1 - w) + mk.x * w;
      tx = clamp(tx, lane - 4, lane + 4);
      ty = lineY + ballOff * 0.4 + clamp((mk.y - lineY) * 0.22, -3.5, 3.5);
    }
    /* ③ 트랩 중 4백은 완전히 같은 y — 일자 하이 라인 */
    if (b.flat && g === 'DF') { ty = b.dfY; }
    /* 3줄 블록: 자기 라인에서 크게 벗어나지 않게 (DF ±5 / MF·FW ±7) */
    var band = g === 'DF' ? 5 : 7;
    ty = clamp(ty, lineY - band, lineY + band);
    /* ═════════ v81 — 공이 우리 진영으로 파고들면 라인 높이에 묶이지 않고 공－골문 사이로 내려선다 ═════════
       호진님: "공격수가 박스 앞까지 치고 들어오는데 수비수들이 하프라인 근처에 남아 골대 앞이 텅 빈다".
       v80까지 깊이가 lineY ± band에 묶여 있어 공이 25~45유닛 구간을 치고 내려와도 라인 높이에 머물렀다.
       수비 중 공이 골문에서 dropThr 안으로 들어오면 목표 깊이를 '공보다 최소 dfGap 골대 쪽'으로 당기고,
       wD 램프로 부드럽게 따라 내려선다. 최전방(FW)도 공보다 lead 이상 앞에 남지 않게 해 3줄을 붙인다. */
    if (V81.on && (!ball.carrier || ball.carrier.side !== p.side) && !b.flat) {
      var gyD = ownGoalY(p.side), drD = goalDir(p.side);
      var ballD = (ball.y - gyD) * drD;                  /* 공의 골라인으로부터 거리 */
      var dz = (ty - gyD) * drD;                         /* 지금 목표의 깊이 */
      if (ballD < V81.dropThr) {
        var wD = clamp((V81.dropThr - ballD) / V81.dropRamp, 0, 1);
        var capD;
        if (g === 'DF') {
          capD = ballD - clamp(ballD * V81.dfGapK, V81.dfGapMin, V81.dfGapMax);
        } else if (g === 'MF') {
          capD = ballD - V81.dmGap;
        } else {
          capD = ballD + V81.fwLead;                     /* 최전방은 공보다 lead 이상 올라서지 않는다 */
        }
        capD = Math.max(V81.minDepth, capD);
        if (dz > capD) {
          dz += (capD - dz) * wD;
          ty = gyD + drD * dz;
        }
      }
    }
    /* ═════════ v71 — 골문 앞 각도 차단 ═════════
       호진님 지적: "박스 안으로 공격수가 들어오면 센터백들이 골문 앞 위험 각도를 질서 있게
       몸으로 가로막으며 밀집 블록을 만든다". 구역에 서 있던 CB 두 명이 공-골문 선 위로
       들어와 나란히 서고, 슈팅 각을 지운다. (압박하러 나간 CB는 그대로 공을 쫓는다) */
    if (g === 'DF' && !(p.pressNow && cbNearOf(p.side) === p) && play.phase === 'play' &&
        (!ball.carrier || ball.carrier.side !== p.side)) {
      var gyB = ownGoalY(p.side);
      var dB2 = Math.abs(ball.y - gyB);
      var inBoxB = dB2 < V54.boxD + 1.5 && ball.x > 16 && ball.x < 84;
      /* v81 — 발동 거리를 boxD+8 → boxD+18로 넓히고, 거리에 따라 가중치를 부드럽게 올린다.
         공이 박스 18유닛 앞부터 CB가 조금씩 공－골문 선으로 내려서고, 박스 앞에서 최대가 된다. */
      var trigB = V81.on ? V54.boxD + V81.boxTrig : V54.boxD + 8;
      if (inBoxB || dB2 < trigB) {
        var bvx = ball.x - 50, bvy = ball.y - gyB;
        var bl2 = Math.hypot(bvx, bvy) || 1;
        var ux3 = bvx / bl2, uy3 = bvy / bl2;
        var rk = cbRankOf(p);
        var latB = (rk.rank - (rk.n - 1) / 2) * 3.6;
        var dOn;
        if (V75.on) {
          dOn = (p.pos === 'CB' ? V75.cbOn : V75.dfOn) + Math.abs(latB) * (p.pos === 'CB' ? V75.cbLat : V75.dfLat);
        } else {
          dOn = (p.pos === 'CB' ? 4.8 : 7.4) + Math.abs(latB) * 0.22;   /* v71 값 — A/B 비교용 */
        }
        var bx3 = 50 + ux3 * dOn - uy3 * latB;
        var by3 = gyB + uy3 * dOn + ux3 * latB;
        var wB;
        if (V81.on) {
          var rampB = clamp((trigB - dB2) / Math.max(1, V81.boxTrig - V81.boxFull), 0, 1);
          wB = (p.pos === 'CB' ? 0.74 : 0.30) * rampB;
          if (inBoxB) { wB = p.pos === 'CB' ? 0.74 : 0.30; }
        } else {
          wB = inBoxB ? (p.pos === 'CB' ? 0.74 : 0.30) : (p.pos === 'CB' ? 0.34 : 0.12);
        }
        tx = tx * (1 - wB) + clamp(bx3, 26, 74) * wB;
        ty = ty * (1 - wB) + clamp(by3, 3, WORLD_H - 3) * wB;
        v71t.boxBlock[p.side] += 1;
      }
    }
    p.tx = clamp(tx, z.xMin, z.xMax);
    p.ty = clamp(ty, 3, WORLD_H - 3);
    p.kind = 'def';
    /* v39c 계측 — 가운데 CB의 좌우 목표가 어디서 오는가 */
    if (g === 'DF' && Math.abs(p.baseX - 50) < 4) {
      var cbd = v39t.cb[p.side];
      cbd.n += 1; cbd.lane += lane; cbd.pull += pull; cbd.tx += p.tx; if (p.mark) { cbd.mark += 1; }
    }
  }

  function gkTarget(p) {
    var z = p.zone;
    var gy = ownGoalY(p.side);
    var dir = goalDir(p.side);
    var depth = V75.on ? V75.gkBase : 6;
    if (ball.kind === 'shot') { depth = V75.on ? V75.gkShot : 4.2; }
    /* v54 — 스위퍼 키퍼 롤: 상대 공격이 올라오면 골문을 떠나 수비 라인 뒤를 쓸어담는 위치에 선다 */
    if (mroleOf(p) === 'sweeper') {
      var oppProg = progressOf(p.side === 'home' ? 'away' : 'home', ball.y);
      var up = clamp((oppProg - 0.42) / 0.40, 0, 1);
      depth += V54.gkSweepRole * up * 0.62;
    }
    /* v71 — 각도 줄이기(호진님 지적: "골키퍼가 가만히 서 있지 않고 골문 앞을 좁히며 전진").
       공이 박스에 가까울수록 골라인을 떠나 공-골문 사이에 선다. 슛 순간에는 나가지 않는다(로빙 위험).
       ※ v70까지 `gy - dir * depth` 였는데 부호가 반대라 목표가 골라인 밖(126)으로 잡혔고,
         존 상한(113.6)에 잘려 GK가 늘 같은 자리(골라인 6.4)에 서 있었다. */
    var dBallGk = Math.hypot(ball.x - 50, ball.y - gy);
    var nearK = clamp((V54.boxD + 12 - dBallGk) / 22, 0, 1);
    if (ball.kind === 'shot') { nearK *= 0.25; }
    depth += nearK * (V75.on ? V75.gkNear : 6.4);
    var tx = clamp(50 + (ball.x - 50) * (0.55 + nearK * 0.16), 38, 62);
    var ty = gy + dir * depth;
    /* v49 ② — 스위퍼 키퍼: 1:1 뒷공간 찬스에서는 존을 벗어나 박스 경계까지 나와 각도를 좁힌다 */
    if (p.sweepT > 0) {
      /* 공과 골문 사이로 나온다 — 최대 페널티박스 경계(19)까지, 공에는 2단위까지 붙는다 */
      var rush = clamp(Math.abs(ball.y - gy) - 2, 8, 19);
      p.tx = clamp(50 + (ball.x - 50) * 0.55, 34, 66);
      p.ty = clamp(gy + dir * rush, 4, WORLD_H - 4);
      p.kind = 'gk';
      p.gkRush = true;
      return;
    }
    p.gkRush = false;
    p.tx = clamp(tx, z.xMin, z.xMax);
    p.ty = clamp(ty, z.yMin, z.yMax);
    p.kind = 'gk';
    /* v71 계측 — 골라인에서 얼마나 나와 각도를 줄였는가 */
    var dOut = Math.abs(p.ty - gy);
    if (dOut >= 8) { v71t.gkOut[p.side] += 1; }
    if (dOut > v71t.gkOutMax[p.side]) { v71t.gkOutMax[p.side] = Math.round(dOut * 10) / 10; }
  }

  /* ─────────────────────────  이동  ───────────────────────── */
  /* v75 — 프레임 계측: 정상 인플레이에서 수비수(DF)가 자기 GK보다 골라인 쪽으로 뒤처진 프레임을 센다.
     · gkRush(1:1 스위퍼 돌출) 순간은 "정상 위치"가 아니므로 분모에서 뺀다.
     · 공이 GK보다 앞에 있을 때만 본다(공이 뒤에 있으면 GK가 나오는 게 정상). */
  /* v75 — 물리 보정: separate() 가 밀어낸 뒤에도 수비수가 자기 GK보다 골라인 쪽으로 뒤처지지 않게
     마지막으로 한 번 잡아 준다(목표는 이미 GK+2로 잡혀 있으니 여기엔 밀침·과도기만 걸린다). */
  function v75SealLines() {
    if (!V75.on || play.phase !== 'play') { return; }
    var s, i, p, side, gkP, gy0, dr0, dGk, dBall;
    for (s = 0; s < 2; s++) {
      side = s ? 'away' : 'home';
      gkP = goalkeeper(side);
      if (!gkP || gkP.off || gkP.gkRush) { continue; }
      gy0 = ownGoalY(side); dr0 = goalDir(side);
      dGk = (gkP.y - gy0) * dr0;
      if (dGk < V75.sealMin || dGk > V75.gkNormMax) { continue; }
      dBall = (ball.y - gy0) * dr0;
      if (dBall <= dGk) { continue; }
      var keep = gy0 + dr0 * (dGk + V75.sealGap);
      for (i = 0; i < players.length; i++) {
        p = players[i];
        if (p.side !== side || p.off || isGK(p) || groupOf(p) !== 'DF') { continue; }
        if ((p.y - gy0) * dr0 < dGk + V75.sealGap) {
          p.y = keep;
          if (p.svy && (p.svy * dr0) < 0) { p.svy = 0; }
        }
      }
    }
  }
  function v75Collect() {
    if (!v75t.on || play.phase !== 'play') { return; }
    var s, i, p, side, gkP, gy0, dr0, dGk, dGkNow, dBall, d, td, gap, isBox;
    for (s = 0; s < 2; s++) {
      side = s ? 'away' : 'home';
      gkP = goalkeeper(side);
      if (!gkP || gkP.off || gkP.gkRush) { continue; }
      gy0 = ownGoalY(side); dr0 = goalDir(side);
      dGkNow = (gkP.y - gy0) * dr0;
      dGk = Math.max(dGkNow, (gkP.ty - gy0) * dr0);
      /* 코너·종료 직전 골키퍼 공격 가담처럼 골문을 벗어난 GK는 '정상 위치'가 아니다 */
      if (dGk > V75.gkNormMax) { continue; }
      dBall = (ball.y - gy0) * dr0;
      if (!(dBall > dGk)) { continue; }
      isBox = (dBall < V54.boxD + 8);
      var isOut = (dGkNow >= 5.0);          /* GK가 골라인을 떠난 상태(진짜 문제 상황) */
      v75t.frames += 1;
      v75t.gkSum += dGkNow; v75t.gkN += 1;
      if (dGkNow > v75t.gkMax) { v75t.gkMax = Math.round(dGkNow * 10) / 10; }
      if (isBox) { v75t.boxFrames += 1; }
      if (isOut) { v75t.outFrames += 1; }
      if (dGkNow >= 8) { v75t.deepFrames += 1; }
      for (i = 0; i < players.length; i++) {
        p = players[i];
        if (p.side !== side || p.off || isGK(p) || groupOf(p) !== 'DF') { continue; }
        d = (p.y - gy0) * dr0; td = (p.ty - gy0) * dr0;
        gap = d - dGkNow;
        v75t.pairs += 1;
        v75t.gapSum += gap; v75t.gapN += 1;
        if (gap < v75t.gapMin) { v75t.gapMin = Math.round(gap * 10) / 10; }
        if (isBox) { v75t.boxPairs += 1; }
        if (isOut) { v75t.outPairs += 1; }
        if (dGkNow >= 8) { v75t.deepPairs += 1; }
        if (p.pos === 'CB') { v75t.cbPairs += 1; }
        if (d < dGkNow) {
          v75t.behind += 1;
          if (isBox) { v75t.boxBehind += 1; }
          if (isOut) { v75t.outBehind += 1; }
          if (dGkNow >= 8) { v75t.deepBehind += 1; }
          if (p.pos === 'CB') { v75t.cbBehind += 1; }
          p.v75behind = (isOut ? ((p.v75behind || 0) + 1) : 0);   /* 연속 프레임은 'GK가 나와 있을 때'만 센다 */
          if (p.v75behind > v75t.runMax) { v75t.runMax = p.v75behind; }
          if (!v75t.worst || gap < v75t.worst.gap) {
            v75t.worst = { side: side, name: p.name, pos: p.pos, gap: Math.round(gap * 10) / 10,
              dg: Math.round(dGkNow * 10) / 10, ball: Math.round(dBall * 10) / 10 };
          }
        } else { p.v75behind = 0; }
        if (d < dGkNow - V75.dfGap) { v75t.behind2 += 1; }
        if (td < dGkNow) { v75t.tbehind += 1; }
        if (td < dGkNow - V75.dfGap) { v75t.tbehind2 += 1; }
      }
    }
  }
  /* ═════════ v81 계측 — 수비 블록이 공 뒤로 내려서는가 · 골문 앞 인원 · 3줄 간격 ═════════
     수비팀(공을 가지지 않은 팀) · 인플레이 · 공이 우리 진영(깊이 60 이내) 프레임만 센다.
       dfTgtAhead  : 수비수 *목표*가 공보다 골대에서 먼(공 뒤에 남는) 인원
       dfTgtGap    : 공 깊이 − 수비수 목표 깊이 (양수 = 공보다 골대 쪽)
       inBox/inMouth: 자기 박스(깊이 16.5)/골문 앞(깊이 20) 안 수비 인원
       gapDF/gapMF : DF평균→MF평균, MF평균→FW평균 세로 간격 (수비 시 3줄 압축) */
  function v81Collect() {
    if (!v81t.on || play.phase !== 'play') { return; }
    var s, i, p, side, gy0, dr0, ballD, defending, defending2;
    for (s = 0; s < 2; s++) {
      side = s ? 'away' : 'home';
      gy0 = ownGoalY(side); dr0 = goalDir(side);
      ballD = (ball.y - gy0) * dr0;
      defending = !ball.carrier || ball.carrier.side !== side;
      if (!defending || ballD > MID_Y) { continue; }
      var df = [], mf = [], fw = [], gr;
      for (i = 0; i < players.length; i++) {
        p = players[i];
        if (p.side !== side || p.off || isGK(p)) { continue; }
        gr = groupOf(p);
        (gr === 'DF' ? df : (gr === 'MF' ? mf : fw)).push(p);
      }
      v81t.frames += 1;
      if (ballD < 45) { v81t.deepFrames += 1; }
      var sum = 0, n = 0, inBox = 0, inMouth = 0, j, d, td, gap;
      for (j = 0; j < df.length; j++) {
        p = df[j];
        d = (p.y - gy0) * dr0; td = (p.ty - gy0) * dr0;
        sum += d; n += 1;
        v81t.dfPairs += 1;
        if (td > ballD + 1.0) { v81t.dfTgtAhead += 1; }
        if (d > ballD + 1.0) { v81t.dfPosAhead += 1; }
        gap = ballD - td;
        v81t.dfTgtGapSum += gap;
        if (gap < v81t.dfTgtGapMin) { v81t.dfTgtGapMin = Math.round(gap * 10) / 10; }
        if (!v81t.worst || gap < v81t.worst.gap) {
          v81t.worst = { side: side, name: p.name, pos: p.pos, ball: Math.round(ballD * 10) / 10,
            d: Math.round(d * 10) / 10, td: Math.round(td * 10) / 10, gap: Math.round(gap * 10) / 10 };
        }
        if (d < V54.boxD && Math.abs(p.x - 50) < 22) { inBox += 1; }
        if (d < 20) { inMouth += 1; }
        /* 되돌아가는 수비수(목표가 지금보다 골대 쪽으로 2유닛+) — 스프린트가 붙었는가 */
        if (td < d - 2.0) {
          v81t.retN += 1;
          if (p.sprint) { v81t.retSprint += 1; }
          v81t.sprintSum += (p.speed || 0);
        }
      }
      var msum = 0, mn = 0, fsum = 0, fn = 0;
      for (j = 0; j < mf.length; j++) { msum += (mf[j].y - gy0) * dr0; mn += 1; }
      for (j = 0; j < fw.length; j++) { fsum += (fw[j].y - gy0) * dr0; fn += 1; }
      if (n) { v81t.inBoxSum += inBox; v81t.inMouthSum += inMouth; v81t.dfN += 1; }
      /* 공이 박스 앞(깊이 35 이내)까지 들어온 프레임만 따로 — 골문 앞이 비었는지의 실제 지표 */
      if (ballD < 35) {
        v81t.nearFrames += 1; v81t.nearBoxSum += inBox; v81t.nearMouthSum += inMouth;
      }
      if (inBox > v81t.inBoxMax) { v81t.inBoxMax = inBox; }
      if (n && inBox < v81t.inBoxMin) { v81t.inBoxMin = inBox; }
      if (mn) { v81t.mfN += 1; }
      if (fn) { v81t.fwN += 1; }
      if (n && mn) { v81t.gapDFSum += (msum / mn) - (sum / n); v81t.gapN += 1; }
      if (mn && fn) { v81t.gapMFSum += (fsum / fn) - (msum / mn); }
      void defending2;
    }
    /* 공격팀 3줄 간격 — 공격 중에도 DF–MF–FW가 지나치게 벌어져 피치가 비어 보이지 않는가 */
    if (ball.carrier) {
      var atkS = ball.carrier.side, agy = ownGoalY(atkS), adr = goalDir(atkS);
      var a1 = 0, n1 = 0, m1 = 0, nm = 0, f1 = 0, nf = 0, ad2, gr2;
      for (i = 0; i < players.length; i++) {
        p = players[i];
        if (p.side !== atkS || p.off || isGK(p)) { continue; }
        gr2 = groupOf(p); ad2 = (p.y - agy) * adr;
        if (gr2 === 'DF') { a1 += ad2; n1 += 1; }
        else if (gr2 === 'MF') { m1 += ad2; nm += 1; }
        else { f1 += ad2; nf += 1; }
      }
      if (n1 && nm && nf) {
        v81t.atkN += 1;
        v81t.atkGapDFSum += m1 / nm - a1 / n1;
        v81t.atkGapMFSum += f1 / nf - m1 / nm;
        v81t.atkDFSum += a1 / n1;
      }
    }
  }
  function movePlayer(p, dt) {
    var spd = (9.2 + (p.player.stats.spd / 99) * 8.2) * PACE;
    if (isGK(p)) { spd = (10.4 + p.player.stats.spd / 40) * PACE; }
    /* v49 ② — 스위퍼 키퍼가 달려 나올 때는 한 박자 빠르다 */
    if (isGK(p) && p.sweepT > 0) { spd *= 1.45; }
    if (ball.carrier === p) { spd *= 0.93; }
    /* v50 — 패스를 마중 나가는 리시버는 한 박자 빨리 붙는다 */
    if (p.meetT > 0) { p.meetT -= dt; spd *= V50.meetK; }
    /* v48 — 치고 들어가는 드라이브는 한 박자 빠르게 (박스로 파고드는 체감) */
    if (ball.carrier === p && p.driveT > 0) { spd *= 1.22; }
    /* v16 — 볼을 잃은 팀의 수비 라인은 즉시 자기 골문으로 되돌아간다 */
    if (play.recoverT > 0 && play.recoverSide === p.side && !isGK(p) && (isDefGroup(p) || p.pos === 'DM')) {
      spd *= 1.26;
    }
    if (buffOf('tempo') > 0) { spd *= V45.tempoSpd; }
    if (buffOf('roar') > 0) { spd *= V45.roarSpd; }
    /* v95 — 득점 세리머니: 득점자와 달려오는 동료는 환호하러 뛴다(모이는 장면이 1.8초 안에 보이게) */
    if (V95.on && goalStage === 'celebrate' && cel && (p === cel.scorer || cel.joins.indexOf(p) >= 0)) {
      spd *= 1.75;
    }
    /* v45 — 공을 쫓는 수비의 접근 속도: 전방 압박 지시 · 커스텀 압박 · 압박/역습 카드가 직접 걸린다 */
    if (p.side === 'home' && ball.carrier && ball.carrier.side !== 'home' && !isGK(p)) {
      spd *= 1 + ((TOUCH_CHASE[touch.pressing] || 0) + ctacPress() * 0.4) * 0.01;
      if (buffOf('press') > 0 || buffOf('counter') > 0) { spd *= 1.14; }
      if (buffOf('counter') > 0) { spd *= 1.08; }
    }
    if (p.side === 'home' && mfx('speed') > 0) { spd *= 1 + Math.min(0.12, mfx('speed') * 0.006); }
    /* v82 ① — 템포 3단계: 볼을 가진 팀은 단계에 따라 발이 다르다
       (빌드업 차분한 볼 돌리기 · 전개 빠른 전진 · 파이널 서드 폭발적인 스프린트) */
    if (V82.on && !isGK(p) && ball.carrier && ball.carrier.side === p.side) { spd *= v82SpdK(p.side); }
    /* v82 ⑤ — 세컨볼 쇄도: 슛이 막히고 흘러나온 공에 가까운 공격수는 한 박자 먼저 달려든다 */
    if (V82.on && play.rebSurgeT > 0 && ball.carrier !== p && !isGK(p) &&
        p.side === play.atkSide && Math.hypot(p.x - ball.x, p.y - ball.y) < 20) {
      spd *= V82.surgeSpd;
    }
    /* v61 — 슈퍼 서브: 후반(60분~) 교체 투입 선수는 한 박자 빠르다 */
    if (p.subbedK == null && pbOf(p).subSpd > 0) { p.subbedK = pbOf(p).subSpd; }
    if (p.subbedK > 0 && p.subbedIn != null && minute() >= 60) { spd *= 1 + p.subbedK; }
    if (p.stun > 0) { p.stun -= dt; spd *= 0.32; }
    /* v29 ② — 세트피스 대형으로 빨리 자리를 잡는다(대형이 화면에 읽히게)
       v49b — 코너는 킥 순간에 박스가 꽉 차야 하므로 4배속(하프라인에서 뛰어도 2.9초 안에 도착) */
    if (play.phase === 'setpiece' && p.setPos) { spd *= 4.0; }
    /* v71 — 완급: 자기 자리를 지키는 선수는 조깅, 공을 쫓거나 침투하는 선수는 스프린트.
       같은 속도로 22명이 움직이면 '바둑알이 미끄러지는' 느낌이 나서, 대형 유지와 달리기의
       차이를 몸에 붙인다. */
    /* v81 — 수비 복귀 스프린트: 수비 중 목표가 지금보다 골대 쪽으로 retreatD(5유닛) 넘게
       떨어져 있으면 걸어서 되돌아가지 않고 따라붙는다(호진님 "수비가 따라붙는 모습").
       목표가 멀다고 조깅으로 돌아가면 화면엔 하프라인에 얼어붙은 것처럼 보인다. */
    if (V81.on && !isGK(p) && p.ty != null && (!ball.carrier || ball.carrier.side !== p.side)) {
      var gyRt = ownGoalY(p.side), drRt = goalDir(p.side);
      var backD = (p.y - p.ty) * drRt;                 /* 양수 = 목표가 골대 쪽(뒤로 물러나야 함) */
      var needD = Math.hypot(p.tx - p.x, p.ty - p.y);
      if (backD > V81.retreatD && needD > V81.retreatD) { spd *= V81.retreatK; }
      void gyRt;
    }
    var dToBall = Math.hypot(ball.x - p.x, ball.y - p.y);
    var activeNow = (ball.carrier === p) || (p.meetT > 0) || (p.runT > 0) || (p.throughRun != null) ||
      p.pressNow || dToBall < 16 || p.sweepT > 0;
    spd *= activeNow ? 1.08 : 0.90;
    p.sprint = spd >= 13.4;
    var dx = p.tx - p.x, dy = p.ty - p.y;
    var d = Math.hypot(dx, dy);
    /* v71 — 관성 있는 이동: 원하는 속도로 한 프레임에 갈아타지 않고, 속도 벡터가
       짧은 시간에 걸쳐 돈다. 방향이 반대면 더 느리게 돌아 몸이 먼저 돌아서는 느낌. */
    if (p.svx == null) { p.svx = 0; p.svy = 0; }
    var wantVX = 0, wantVY = 0;
    if (d > 0.02) {
      var arrive = 1.1 + spd * 0.15;
      var ak = d < arrive ? clamp(d / arrive, 0.16, 1) : 1;
      wantVX = (dx / d) * spd * ak;
      wantVY = (dy / d) * spd * ak;
    }
    /* v73 — 톡-롤 드리블의 '따라잡기': 공이 발끝(1.5유닛) 밖으로 굴러가 있으면 진행 방향을
       공 쪽으로 돌린다. 거리에 따라 비중을 키우고(3.7유닛이면 완전히 공 쪽), 목표를 바꾸는 게
       아니라 속도 벡터를 돌리는 방식이라 도착 감속(어프로치)에 걸리지 않고 달리는 채로 따라붙는다. */
    if (ball.carrier === p && !isGK(p)) {
      var cbx = ball.x - p.x, cby = ball.y - p.y, cbd = Math.hypot(cbx, cby);
      if (cbd > 1.5 && cbd > 0.001) {
        var wBall = clamp((cbd - 1.5) / 2.2, 0, 1);
        var ux2 = cbx / cbd, uy2 = cby / cbd;
        /* 공이 멀어졌을 때는 한 박자 죽여 따라붙는다 — 전속력으로 돌면 공을 중심으로 선회만 한다 */
        var spdChase = spd * (cbd > 2.4 ? 0.86 : 1);
        wantVX = wantVX * (1 - wBall) + ux2 * spdChase * wBall;
        wantVY = wantVY * (1 - wBall) + uy2 * spdChase * wBall;
        p.chaseD = cbd;                  /* 이동 상한 계산이 목표(드리블 지점)에 붙어 0이 되지 않게 */
      } else { p.chaseD = 0; }
    } else { p.chaseD = 0; }
    var accel = 8.2;
    /* ═════════ v82 ② — 포지션 앵커링(스프링 복원) ═════════
       공을 쫓거나 프레싱할 때 자기 자리에서 끌려 나가 대형이 찢어지지 않게, 앵커 반경을
       넘어선 만큼만 되돌리는 힘을 원하는 속도에 얹는다(위치를 바꾸는 순간이동 없음).
       · 앞으로 끌려나간 초과분만 되돌린다 — 자기 골대 쪽으로 더 내려선 상태
         (v81 수비 블록 복귀·v71 박스 각도 차단)는 건드리지 않는다.
       · 볼 소유자·의도적 침투(runT·overlapT·throughRun·meetT)·세트피스 대형은 예외. */
    if (V82.on && V82.spring && !isGK(p) && play.phase === 'play' &&
        !(ball.carrier === p) && !(p.runT > 0) && !(p.meetT > 0) &&
        !p.throughRun && !(p.overlapT > 0) && !p.setPos && !(p.stun > 0) &&
        !(p.pos === 'GK')) {
      var an82 = anchorOf(p);
      var dr82 = goalDir(p.side), gy82 = ownGoalY(p.side);
      var dp82 = (p.y - gy82) * dr82, da82 = (an82.y - gy82) * dr82;
      var rMax82 = v82AnchorR(p, !!p.pressNow || p.kind === 'chase');
      var fwdOver82 = (dp82 - da82) - rMax82;
      var latOver82 = Math.abs(p.x - an82.x) - rMax82 * V82.springLat;
      var f82 = 0, l82 = 0;
      if (fwdOver82 > 0) { f82 = Math.min(V82.springMax, fwdOver82 * V82.springK); }
      if (latOver82 > 0) { l82 = Math.min(V82.springMax * 0.8, latOver82 * V82.springK * 0.8); }
      if (f82 || l82) {
        wantVY += -dr82 * f82;
        wantVX += (p.x >= an82.x ? -1 : 1) * l82;
        v82t.springN += 1;
      }
    }
    var sp0 = Math.hypot(p.svx, p.svy), sw0 = Math.hypot(wantVX, wantVY);
    if (sp0 > 0.6 && sw0 > 0.6) {
      var dotV = (p.svx * wantVX + p.svy * wantVY) / (sp0 * sw0);
      var turnK = 1 - clamp(dotV, -1, 1);
      accel *= (1 - turnK * 0.45);
    }
    if (play.phase === 'setpiece') { accel = 14; }
    var lerpV = 1 - Math.exp(-accel * dt);
    p.svx += (wantVX - p.svx) * lerpV;
    p.svy += (wantVY - p.svy) * lerpV;
    var vm = Math.hypot(p.svx, p.svy);
    /* 데드존 — 목표에 거의 닿았고 속도도 죽었으면 미세 떨림 없이 선다 */
    if (d < 0.30 && vm < 0.55) { p.svx = 0; p.svy = 0; vm = 0; }
    if (vm > 0.45) {
      var step = Math.min(Math.max(d, p.chaseD || 0), vm * dt);
      if (step > 0.0001) { p.x += (p.svx / vm) * step; p.y += (p.svy / vm) * step; }
      p.vx = p.svx;
      p.vy = p.svy;
      spd = vm;
      p.phase += dt * (6.4 + spd * 0.26) * Math.min(1.35, d / 3 + 0.55);
      p.frame = Math.floor(p.phase) % 4;
      if (Math.abs(dx) > 0.4) { p.facing = dx > 0 ? 1 : -1; }
      p.moving = true;
      p.speed = spd;
      /* v25 ② — 전력 질주·드리블 잔상(trail) + 발밑 잔디 먼지 */
      var ti;
      if (p.trail) {
        for (ti = p.trail.length - 1; ti >= 0; ti--) {
          p.trail[ti].t += dt;
          if (p.trail[ti].t > 0.3) { p.trail.splice(ti, 1); }
        }
      }
      if (!isGK(p) && spd > 12.2) {
        p.trailT = (p.trailT || 0) + dt;
        if (p.trailT > 0.05) {
          p.trailT = 0;
          if (!p.trail) { p.trail = []; }
          p.trail.push({ x: p.x, y: p.y, t: 0 });
          if (p.trail.length > 4) { p.trail.shift(); }
        }
      }
      p.dustT = (p.dustT || 0) + dt;
      if (spd > 12.0 && p.dustT > (p.sprint ? 0.09 : 0.14)) { p.dustT = 0; fxDust(p, p.sprint ? 2 : 1, p.sprint ? 0.95 : 0.7); }
    } else {
      p.vx = 0; p.vy = 0; p.moving = false; p.frame = 0; p.speed = 0; p.svx = 0; p.svy = 0;
    }
    p.x = clamp(p.x, 2, WORLD_W - 2);
    p.y = clamp(p.y, 2, WORLD_H - 2);

    /* 체력 소모 — 달린 양·지구력·압박 성향으로 결정. GK는 절반 */
    if (!p.off) {
      var toughS = (p.player && p.player.stamina) ? p.player.stamina : 6;
      var drain = (0.60 + (p.moving ? 0.21 : 0)) * (1.22 - toughS * 0.038) * (96 / MATCH_SECONDS);
      if (isGK(p)) { drain *= 0.55; }
      if (p.side === 'home' && buffOf('press') > 0) { drain *= 1.10; }
      /* v39 — 슈퍼 조커: 후반 교체 자원의 탄력으로 체력 소모가 줄어든다 */
      if (p.side === 'home' && buffOf('jokersub') > 0) { drain *= (minute() >= 60 ? 0.84 : 0.92); }
      /* v40 — 전술 다그치기: 후반 45~65분은 발이 더 빠져나간다(체력 소모 소폭 증가) */
      (function () { var e0 = talkEng(); if (p.side === 'home' && e0 && e0.drainK !== 1 && talkWin(e0)) { drain *= e0.drainK; } })();
      /* v38 — 헌신형·시너지는 체력 소모가 적다 */
      drain *= (1 - lockVal(p, 'stamina') - synOf(p.side, 'dev') * 0.6);
      /* v69 ① — 한 명이 퇴장하면 남은 10명이 그 자리를 메우느라 더 뛴다(체력 소모 증가) */
      if (V69.on && numAdvOf(p.side) < 0) { drain *= V69.shortDrain; }
      /* v54 — Lv.3 마일스톤(이미 롤 보유 선수): 체력·집중력 보너스 */
      if (p.player && p.player.role3) { drain *= 0.965; }
      /* v42 — 무한 체력 · 메디컬룸(경기 중 체력 소모 경감) · 타워 [체력전] + [상대 압박] */
      drain *= (1 - pbOf(p).stam);
      if (p.side === 'home') { drain *= (1 - (v42cfg.medical || 0)); }
      else if (v42cfg.rule && v42cfg.rule.awayPress) { drain *= 1.06; }
      if (v42cfg.rule && v42cfg.rule.drain) { drain *= v42cfg.rule.drain; }
      p.stam = clamp(p.stam - drain * dt, 3, 100);
    }
  }

  /* 화면 픽셀 → 월드 단위 환산비 (원근 투영 때문에 월드 단위 간격은 화면에서 왜곡된다)
     v = 폭(x) 비율 — 화면 x는 공격축(y), 화면 y는 폭(x)에 대응한다. */
  function sepRates(v) {
    var l = field.x + field.w * (PROJ.farL + (PROJ.nearL - PROJ.farL) * v);
    var r = field.x + field.w * (PROJ.farR + (PROJ.nearR - PROJ.farR) * v);
    return {
      ky: Math.max(0.5, (r - l) / WORLD_H),
      kx: Math.max(0.2, field.h * (PROJ.nearY - PROJ.farY) * (0.52 + 0.96 * v) / WORLD_W)
    };
  }
  /* 두 지점의 '화면 픽셀' 거리 — 토큰 크기와 같은 기준으로 겹침을 잰다 */
  function pxDist(ax, ay, bx, by) {
    var rt = sepRates(clamp((ax + bx) / 2 / WORLD_W, 0, 1));
    return Math.hypot((ay - by) * rt.ky, (ax - bx) * rt.kx);
  }

  /* ─────────────────────────  v16 전 프레임 Hard Separation  ─────────────────────────
     v8~v15는 화면 최소 간격을 토큰 지름의 0.70배로 두고, 공 소유자 쌍은 0.26배까지 풀어 줘서
     GK·공격수·수비수가 한 점에서 한 덩어리로 보였다. v16은 예외 없이 모든 쌍을
     '토큰 지름 × 1.18' 이상 벌리고, 3회 relaxation으로 매 틱 끝에서 강제한다. */
  var SEP_K = V67.sepK;    /* v25 ② — 최소 중심 거리 = 토큰 지름 × 1.30 (몰려 보이는 체감 완화)
                              v52 — 1.30 → 1.38: 선수 원을 작게 그리면서도 실제 대형 간격도
                              한 단계 넓혀 다닥다닥 붙어 서는 느낌을 없앴다.
                              v65 — 1.38 → 1.62(＋17%).
                              v67 — 1.62 → 2.08(＋28%): v66에서 토큰을 0.49로 줄이며 실제 화면
                              최소 간격까지 같이 좁아진 것을 되돌리고, v65보다 넓게 잡는다. */
  var sepMove = 0;         /* 계측: 이번 틱 분리로 밀린 총 거리(월드 단위) */
  function boxPairLoose(a, b) {
    var gy = attackGoalY(play.atkSide || 'home');
    return Math.abs(a.y - gy) < V54.boxD + 3 && Math.abs(b.y - gy) < V54.boxD + 3;
  }
  function separate() {
    var i, j, a, b, dx, dy, rt, sx, sy, dpx, minPx, push, ux, uy, sa, sb, pass, m;
    sepMove = 0;
    var guardOn = play.phase !== 'setpiece';
    var gkNeed = 1.6 * 2 * SPR_H * TOKEN_R;
    for (pass = 0; pass < 4; pass++) {
      /* v16 — GK 보호 반경(위치 강제): 공을 몬 1명 말고는 상대 GK 코앞에 서지 못한다 */
      if (guardOn) {
        for (j = 0; j < 2; j++) {
          var og = goalkeeper(j === 0 ? 'home' : 'away');
          if (!og) { continue; }
          var grt = sepRates(clamp(og.x / WORLD_W, 0, 1));
          for (i = 0; i < players.length; i++) {
            a = players[i];
            if (a.off || a.side === og.side || isGK(a) || a === ball.carrier) { continue; }
            var gdx = a.x - og.x, gdy = a.y - og.y;
            var gd = Math.hypot(gdy * grt.ky, gdx * grt.kx);
            if (gd < gkNeed) {
              if (gd < 0.01) { gdx = 0; gdy = 1; gd = 1; }
              a.x = clamp(og.x + gdx * gkNeed / gd, 2, WORLD_W - 2);
              a.y = clamp(og.y + gdy * gkNeed / gd, 2, WORLD_H - 2);
            }
          }
        }
      }
      for (i = 0; i < players.length; i++) {
        a = players[i];
        if (a.off) { continue; }
        for (j = i + 1; j < players.length; j++) {
          b = players[j];
          if (b.off) { continue; }
          dx = b.x - a.x; dy = b.y - a.y;
          rt = sepRates(clamp((a.x + b.x) / 2 / WORLD_W, 0, 1));
          sx = -dy * rt.ky;              /* 화면 x 차이(px) */
          sy = dx * rt.kx;               /* 화면 y 차이(px) */
          dpx = Math.hypot(sx, sy);
          sa = PROJ.s0 + (PROJ.s1 - PROJ.s0) * clamp(a.x / WORLD_W, 0, 1);
          sb = PROJ.s0 + (PROJ.s1 - PROJ.s0) * clamp(b.x / WORLD_W, 0, 1);
          /* v67 ② — 공을 몬 선수와의 쌍은 간격을 조금 풀어 준다. 그래야 수비수가 실제로
             붙어 압박·태클을 할 수 있고(공 소유자에게 닿는 거리 유지), 나머지 쌍은
             넓게 벌려 22명이 몰려 보이지 않는다. */
          var sepNow = (a === ball.carrier || b === ball.carrier) ? V67.carrierSepK : SEP_K;
          minPx = 2 * SPR_H * TOKEN_R * (sa + sb) / 2 * sepNow;
          /* v65 — 박스 안에서는 좁게 서는 것이 축구다: 두 선수 모두 공격 방향 박스 근처면
             분리 하한을 조금 풀어, 스페이싱을 넓히면서도 박스 안 공격 숫자가 줄지 않게 한다 */
          if (boxPairLoose(a, b)) { minPx *= V67.boxSepK; }
          if (dpx < 0.0001) {              /* 완전히 같은 점 — 결정적 방향으로 갈라놓는다 */
            dx = 0.4 * (i % 2 ? 1 : -1); dy = 0.4 * (j % 2 ? 1 : -1);
            sx = -dy * rt.ky; sy = dx * rt.kx; dpx = Math.hypot(sx, sy);
          }
          if (dpx < minPx) {
            push = (minPx - dpx) * 0.5;    /* 두 선수가 반씩 나눠 밀린다 */
            ux = sx / dpx; uy = sy / dpx;
            a.x -= (uy * push) / rt.kx;
            a.y += (ux * push) / rt.ky;
            b.x += (uy * push) / rt.kx;
            b.y -= (ux * push) / rt.ky;
            m = clamp((minPx - dpx) / 2 / Math.min(rt.kx, rt.ky) * 0.5, 0, 2);
            sepMove += m;
          }
        }
      }
      for (i = 0; i < players.length; i++) {
        if (players[i].off) { continue; }
        players[i].x = clamp(players[i].x, 2, WORLD_W - 2);
        players[i].y = clamp(players[i].y, 2, WORLD_H - 2);
      }
    }
  }

  /* ─────────────────────────  볼 · 패스 · 슛  ───────────────────────── */
  /* v71 — 같은 문구가 같은 팀에서 잇달아 뜨면 글자만 요란하고 뜻은 하나다.
     (스샷의 '↔ 사이드 전환!' + '↔ 전환 패스!' 동시 노출) 문구·주제 단위로 잠깐 잠근다. */
  var bubbleGate = {};
  function bubbleGateOK(side, key, sec) {
    var k = (side || 'x') + '|' + key;
    var now = simTime;
    if (now - (bubbleGate[k] == null ? -99 : bubbleGate[k]) < (sec || 2.4)) { return false; }
    bubbleGate[k] = now;
    return true;
  }

  function bubble(p, text, color, t) {
    if (!p || !text) { return; }
    /* 같은 팀 같은 문구는 1.6초에 한 번만 (중복 말풍선 방지) */
    if (!bubbleGateOK(p.side, 'txt:' + text, 1.6)) { return; }
    p.bubble = { text: text, color: color || '#d8ff8a', t: t || 1.5, t0: t || 1.5 };
    p.skillT = Math.max(p.skillT || 0, t || 1.2);
  }

  /* v16 — 같은 문구 말풍선이 여러 명에게 동시에 뜨면 글자가 겹친다. 문구당 한 번에 1명만. */
  function bubbleUnique(p, text, color, t) {
    var i, q;
    for (i = 0; i < players.length; i++) {
      q = players[i];
      if (q !== p && q.bubble && q.bubble.text === text && q.bubble.t > 0.3) { return false; }
    }
    bubble(p, text, color, t);
    return true;
  }

  function giveBall(p) {
    if (!p) { return; }
    /* v15 — 오프사이드 깃발이 올라간 선수가 공에 관여하면 그 자리에서 간접 프리킥 */
    if (ball.offside && !ball.offside.done && ball.offside.player === p && ball.offside.player.side === p.side) {
      awardOffside(p);
      return;
    }
    /* v71 — 받기 전 공의 진행 방향을 재 둔다(첫 터치가 그 방향으로 반 박자 흐른다) */
    var inVX = ball.vx || 0, inVY = ball.vy || 0;
    var inZ0 = ball.z || 0;                       /* v82 — 도착 높이(첫 터치 호흡 계측) */
    ball.offside = null;
    ball.lastTouch = p.side;
    ball.contest = null;
    var prev = ball.carrier ? ball.carrier.side : ball.from ? ball.from.side : null;
    if (ball.carrier && ball.carrier !== p) { ball.carrier.stun = Math.max(ball.carrier.stun, 0.15); }
    ball.carrier = p;
    /* v65 계측 — 이 선수가 공을 받은 횟수(볼 터치 분포) */
    v65t.touch[p.side][p.name] = (v65t.touch[p.side][p.name] || 0) + 1;
    p.recvN = (p.recvN || 0) + 1;
    ball.gz = 0;
    ball.from = null;
    ball.receiver = null;
    ball.kind = 'idle';
    ball.flight = 0;
    ball.dur = 0;
    ball.aim = null;
    ball.shot = null;
    ball.vx = 0; ball.vy = 0;
    ball.trail = [];
    ball.bounces = 0;
    ball.v86gk = false;
    /* v73 — 새로 받은 공은 바닥에서 시작하고, 첫 터치는 트래핑이 끝난 뒤 나간다 */
    ball.tapT = 0; ball.tapSide = 0; ball.vz = 0; ball.z = 0;
    p.throughRun = null;
    p.dribbleT = 0;
    play.swarmed = false;
    ball.passFlag = false;
    /* v54 — 컷백을 받은 박스 안 동료는 한 박자도 늦추지 않고 원터치 슛으로 연결한다 */
    if (p.oneShot && simTime < p.oneShot.until && Math.abs(p.y - attackGoalY(p.side)) < 13.5) {
      p.oneShot = null;
      p.oneT = simTime + 0.8;
      v54t.cutRecv[p.side] += 1;
      bubbleUnique(p, '⚡ 원터치!', '#ffe28a', 0.9);
    }
    /* v66 — 사각지대 컷백은 지정한 동료가 아니어도, 골문 앞에서 받은 선수에게
       한 박자 원터치 찬스를 준다(컷백이 그냥 패스로 끝나지 않게). */
    if (ball.v66cut) { v66t.cutGive += 1; }
    if (ball.v66cut && simTime < ball.v66cut && p.side === ball.v66cutSide && !isGK(p) &&
        Math.abs(p.y - attackGoalY(p.side)) < 15) {
      ball.v66cut = 0;
      p.oneT = simTime + 0.9;
      v66t.cutRecv[p.side] += 1;
      bubbleUnique(p, '⚡ 원터치!', '#ffe28a', 0.9);
    }
    /* v65 ④ — 박스 부근에서 공을 받았고 동료가 곁에 있으면 2:1 원투를 준비한다.
       (받자마자 벽패스 → 돌아온 공을 원터치 슛. 박스 안 2:1 장면이 경기마다 실제로 나오게) */
    if (!isGK(p) && play.phase === 'play' && v65t.route[p.side].box21 < 6) {
      var gyR = attackGoalY(p.side), dR = Math.abs(p.y - gyR);
      if (dR < V54.boxD + 9) {
        var mateR = null, bvR = -1e9, iR, qR, dQR, vR;
        for (iR = 0; iR < players.length; iR++) {
          qR = players[iR];
          if (qR === p || qR.side !== p.side || qR.off || isGK(qR)) { continue; }
          dQR = Math.hypot(qR.x - p.x, qR.y - p.y);
          if (dQR < 4 || dQR > 20) { continue; }
          if (isOffsidePos(qR)) { continue; }
          vR = 22 - dQR + (isFwdGroup(qR) ? 3 : 0) + (nearestOpponent(qR, 8).dist < 3 ? 2 : 0);
          if (vR > bvR) { bvR = vR; mateR = qR; }
        }
        if (mateR) { p.box21Mate = mateR; p.box21T = simTime + 1.3; }
      }
    }
    /* v50 ① — 쿠션 트래핑 창: 공을 받은 순간부터 0.16초 동안 '지금 공 위치 → 발 앞 목표'로
       감속 합류한다. 예전엔 받는 순간 공이 발밑으로 스냅해 자석처럼 보였다. */
    var trapD = Math.hypot(ball.x - p.x, ball.y - p.y);
    var inZ82 = inZ0;
    /* v83 — '멈칫' 제거: v50의 쿠션 트래핑 대기(0.16~0.42초)는 받은 공을 발밑에 붙잡아 두는
       시간이라, 선수가 공을 받자마자 한 박자 멈춰 서는 것처럼 보였다. 0.06~0.14초로 줄여
       발 앞에 살짝 쳐놓고 곧바로 톡-톡 밀며 달리는 리듬을 살린다. */
    p.trapT0 = clamp(0.09 * (1 + Math.max(0, trapD - 2.5) * 0.14), 0.08, 0.18);
    /* v82 ③ — 첫 터치 호흡: 높이 떠서 오는 롱패스·전환 패스는 가슴·발로 받아 내리는
       컨트롤이 조금 길다. v83은 그 폭도 함께 줄여(0.03~0.05초) 낮고 가벼운 포물선에 맞춘다. */
    if (V82.on) {
      var airAdd = clamp((inZ82 - 1.1) * 0.012, 0, 0.045) + clamp((Math.hypot(inVX, inVY) - 15) * 0.0012, 0, 0.02);
      p.trapT0 = clamp(p.trapT0 + airAdd, 0.08, 0.22);
      if (inZ82 > 1.6) { v82t.trapLong += 1; }
      v82t.touchN += 1; v82t.trapSum += p.trapT0;
    }
    p.trapT = p.trapT0;
    if (p.oneT && simTime < p.oneT) { p.trapT0 *= 0.2; p.trapT = p.trapT0; }
    ball.trapX0 = ball.x;
    ball.trapY0 = ball.y;
    /* v71 — 첫 터치 흐름: 들어온 속도의 10%를 0.42초 동안 발 앞 목표에 더한다 */
    ball.touchVX = inVX * 0.34;
    ball.touchVY = inVY * 0.34;
    /* v83 — 첫 터치가 흘러가는 시간도 0.42 → 0.26초. 짧게 톡 밀고 바로 드리블로 이어진다. */
    ball.touchT = (Math.hypot(inVX, inVY) > 1.5) ? 0.30 : 0;
    if (V82.on && inZ82 > 0.9) { ball.z = clamp(inZ82 * 0.52, 0, 2.8); ball.vz = 0; }
    if (trapD > v50t.trapMaxD) { v50t.trapMaxD = trapD; }
    v50t.trap += 1;
    /* v19 ① — 전환 창의 티키타카는 템포를 한 박자 늦춰 삼각 패스 각을 만든다 */
    var tempoHold = (trans.side === p.side && trans.kind === 'triangle') ? 0.24 : 0;
    /* v50 — 쿠션 트래핑 여파: 세게 온 공을 발로 감아 받은 뒤 한 박자 컨트롤 터치 */
    var ctrlHold = p.trapT0 * V50.holdK;
    actionTimer = 0.34 + tempoHold + ctrlHold + Math.random() * 0.26;
    /* v82 ① — 템포 3단계: 빌드업은 한 박자 늦게(차분히), 파이널 서드는 한 박자 빠르게 */
    if (V82.on) { actionTimer *= v82DecK(p.side); }
    if (p.oneT && simTime < p.oneT) { actionTimer = 0.09 + Math.random() * 0.06; }
    /* v82 ④ — 윙어·측면 자원이 터치라인에서 공을 잡으면 같은 쪽 풀백이 터치라인으로 올라간다 */
    if (V82.on && !isGK(p) && play.phase === 'play' &&
        (p.pos === 'LWF' || p.pos === 'RWF' || p.pos === 'LM' || p.pos === 'RM') &&
        (p.x < 30 || p.x > 70) && chance(V82.ovAdd + 0.52)) {
      v82OverlapRun(p);
    }
    play.atkSide = p.side;
    play.looseT = 0;
    if (prev && prev !== p.side) {
      onTurnover(prev, p);
    }
    if (p.side === 'home') { charge(0.4); }
  }

  function counterLongBall(p) {
    var dirF = p.side === 'home' ? 1 : -1;
    var best = null, bv = -1e9, i, q, fwd, open, v;
    for (i = 0; i < players.length; i++) {
      q = players[i];
      if (q.side !== p.side || q === p || q.off || isGK(q)) { continue; }
      fwd = (p.y - q.y) * dirF;
      if (fwd < 8) { continue; }
      open = nearestOpponent(q, 26).dist;
      v = fwd * 1.6 + open * 0.85 + (isFwdGroup(q) ? 14 : 0);
      if (v > bv) { bv = v; best = q; }
    }
    if (!best) { return false; }
    bubble(p, '⚡ 탈취 후 롱패스!', '#9fd8ff', 1.3);
    say('⚡ ' + U.josa(short(p.name), '이/가') + ' 탈취 직후 단번에 전방으로 롱패스!', 'normal');
    return kickPass(p, best, 'through');
  }

  /* v40 — 빠른 역습 침투: 상대 라인이 올라온 순간, 윙어·ST 가 라인 등짝으로 동시에 출발한다.
     오프사이드 라인(상대 최후방)에 붙여 달리게 해서, 패스 순간에는 온사이드로 읽힌다.
     (v19c transitionRuns 는 최대 2명·확률 침투. 여기는 라인이 높을 때 2~3명 확정 침투로 연출을 보강한다) */
  function fastBreakRun(side, oppLine) {
    var dir = goalDir(side);
    var defSide = side === 'home' ? 'away' : 'home';
    var line = offsideLineY(defSide);
    var cand = [], i, q, w, prog;
    for (i = 0; i < players.length; i++) {
      q = players[i];
      if (q.side !== side || q.off || isGK(q) || isDefGroup(q)) { continue; }
      prog = progressOf(side, q.y);
      w = (q.pos === 'ST' || q.pos === 'CF') ? 34 : (isWingerPos(q) ? 30 : (q.pos === 'AM' ? 14 : 6));
      w += prog * 20 + Math.random() * 5;
      cand.push({ p: q, w: w });
    }
    cand.sort(function (a, b) { return b.w - a.w; });
    var want = clamp(Math.round(1 + oppLine * 4), 2, 3);
    var done = 0, runner = null, sx;
    for (i = 0; i < cand.length && done < want; i++) {
      q = cand[i].p;
      if (q.runT > 0.2) { continue; }
      if (q.pos === 'ST' || q.pos === 'CF') { sx = 50 + (q.baseX - 50) * 0.35; }
      else if (isWingerPos(q)) { sx = q.baseX < 50 ? 13 : 87; }
      else { sx = 50 + (q.baseX - 50) * 0.6; }
      q.runTo = {
        x: clamp(sx + range(-3, 3), 6, WORLD_W - 6),
        /* v40 — 라인보다 살짝 뒤(안전한 쪽)에서 출발해 패스 순간의 오프사이드를 줄인다 */
        y: clamp(line - dir * range(2.8, 6.8), 4, WORLD_H - 4)
      };
      q.runT = 2.0;
      done += 1;
      if (!runner) { runner = q; }
    }
    if (!done) { return 0; }
    v40t.fastBreakRuns += done;
    v19t.transRuns += 1;
    if (runner) { bubbleUnique(runner, '🏃‍♂️ 빠른 역습!', '#9fd8ff', 1.5); }
    spawnPart({ kind: 'wave', x: runner ? runner.x : 50, y: runner ? runner.y : MID_Y, t0: 0.5, size: 6, color: '#9fd8ff', a0: 0.5, flat: 0.45 });
    banner('⚡ 빠른 역습', teamShort(side) + ' 윙어·ST 동시 침투 · ' + done + '명이 라인 뒤로', 'talk');
    bannerT = 1.9;
    say('⚡ ' + teamShort(side) + ' 빠른 역습! ' + (runner ? short(runner.name) + ' 등 ' : '') + done + '명이 한꺼번에 상대 라인 뒤로 뛰었습니다.', 'tackle');
    sayExp('상대가 라인을 올려 섰습니다. 등짝 공간은 이렇게 한 번에 노리는 겁니다.');
    return done;
  }

  function onTurnover(fromSide, toP) {
    var prog = progressOf(toP.side, toP.y);
    play.recoverSide = fromSide;
    play.recoverT = 2.1;    /* v16 — 되돌아오는 시간을 조금 더 준다 (수비 블록 재형성) */
    play.burstOn = false;
    var sty = styleOf(toP.side);
    /* v69 ④ — 선수비 후역습: 공을 빼앗은 뒤 5초 동안 전방 스프린트 창을 연다 */
    if (V69.on && sty.key === 'counter') {
      v69Counter.t = V69.counterWin; v69Counter.t0 = V69.counterWin; v69Counter.side = toP.side;
    }
    /* v19 ① — 볼을 뺏은 쪽에 5초 전환(Transition) 창을 연다. 스타일마다 전환 방식이 다르다. */
    trans.side = toP.side;
    trans.t = TRANS_SECONDS;
    trans.t0 = TRANS_SECONDS;
    trans.kind = STYLE_TRANS[styleKeyOf(toP.side)] || 'normal';
    /* v39 — 하이프레스 역습: 탈취 즉시 세로 전환으로 고정한다 */
    if (toP.side === 'home' && buffOf('counter') > 0) {
      trans.kind = 'vertical';
      trans.t = Math.max(trans.t, TRANS_SECONDS * 1.45);
      trans.t0 = trans.t;
      v39t.counterWin = (v39t.counterWin || 0) + 1;
      tacCall('⚡ 역습 전환!', '#ffc07a');
    }
    v19t.trans[toP.side] += 1;
    /* v40 — 빠른 역습 판정: 탈취 지점이 상대 진영 쪽이고,
       공을 잃은 팀의 수비 라인이 하프라인 위로 올라와 있으면 등짝 공간이 열려 있다. */
    var oppLine = progressOf(fromSide, defLineY(fromSide));
    var fastBreakHere = (prog > 0.10 && oppLine > 0.40);
    v40t.turnovers[toP.side] += 1;
    if (oppLine > 0.40) { v40t.highLine[toP.side] += 1; }
    if (fastBreakHere) {
      v40t.fastBreak[toP.side] += 1;
      trans.kind = 'vertical';
      trans.t = Math.max(trans.t, TRANS_SECONDS * 1.15);
      trans.t0 = Math.max(trans.t0, trans.t);
      play.counterSide = toP.side;
      play.counterT = Math.max(play.counterT, 6.0);
    }
    if (prog < 0.5 && sty.longBallAfterWin > 0 && chance(sty.longBallAfterWin)) {
      tele.longwin[toP.side] += 1;
      if (counterLongBall(toP)) { return; }
    }
    if (prog < 0.45) {
      play.counterSide = toP.side;
      play.counterT = Math.max(play.counterT, 5.5 + V74.counterWin * muAxis(toP.side, 'counter'));
      setSit(toP.side === 'home' ? 'counterAtk' : 'counterDef', '', true);
      /* v74 — 5백 역습 상성: 탈취 순간 최전방이 등짝으로 동시에 출발한다 */
      if (muAxis(toP.side, 'counter') > 0.3) { fastBreakRun(toP.side, oppLine); }
      say(toP.side === 'home'
        ? '⚡ 볼을 끊고 빠른 역습! 상대 수비가 흐트러졌습니다!'
        : '⚠️ 위험합니다! 상대 역습이 시작됩니다 — 수비 라인 복귀!', 'tackle');
    }
    /* v40 — 빠른 역습 연출: 윙어·ST 가 라인 등짝으로 동시에 출발한다 */
    if (fastBreakHere || (toP.side === 'home' && buffOf('counter') > 0 && prog > 0.02)) { fastBreakRun(toP.side, oppLine); }
    /* v19 ① — 역습·직선 롱볼 팀은 전환 창에서 곧바로 세로 스루패스로 한 번에 찌른다
       v40 — 상대 라인이 올라온 순간의 탈취(빠른 역습)는 확률을 더 높인다 */
    if (trans.kind === 'vertical' && prog < 0.70 && chance(fastBreakHere ? 0.64 : (toP.side === 'home' && buffOf('counter') > 0 ? 0.78 : 0.5))) {
      if (transitionThrough(toP)) { return; }
    }
    /* 전환 창에서는 공격수·미드필더가 수비 라인 뒤 공간으로 동시에 달린다 */
    transitionRuns(toP.side, trans.kind);
  }

  /* v19 ① — 전환 창의 세로 스루패스: 공보다 앞서 있고 상대가 비워 둔 공간으로 찌른다 */
  function transitionThrough(p) {
    var dirF = goalDir(p.side);
    var best = null, bv = -1e9, i, q, fwd, open, v;
    for (i = 0; i < players.length; i++) {
      q = players[i];
      if (q.side !== p.side || q === p || q.off || isGK(q)) { continue; }
      /* v96d ⑥ — 부호 버그: (p.y − q.y) × goalDir 는 '뒤'를 앞으로 읽어,
         전환 창에서 자기 진영 CB를 골라 백패스하던 원인이었다.
         (q.y − p.y) × goalDir > 0 이 골문 쪽으로 진행이다. */
      fwd = (V96D.on ? (q.y - p.y) : (p.y - q.y)) * dirF;
      if (fwd < 5) { continue; }
      if (isOffsidePos(q)) { continue; }
      open = nearestOpponent(q, 24).dist;
      v = fwd * 1.6 + open * 1.15 + (isFwdGroup(q) ? 15 : (isMidGroup(q) ? 5 : 0));
      if (v > bv) { bv = v; best = q; }
    }
    if (!best || bv < (p.side === 'home' && buffOf('counter') > 0 ? 26 : 34)) { return false; }
    bubble(p, '⚡ 전환 스루패스!', '#9fd8ff', 1.2);
    say('⚡ ' + U.josa(short(p.name), '이/가') + ' 탈취 후 망설임 없이 전방으로 — 전환 창입니다!', 'normal');
    v19t.transThrough += 1;
    return kickPass(p, best, 'through');
  }

  /* v19 ① — 전환 창의 동시 침투: 최대 2명이 수비 라인 등짝 공간으로 출발한다 */
  function transitionRuns(side, kind) {
    var want = kind === 'vertical' ? 2 : (kind === 'wide' ? 2 : (kind === 'normal' ? 1 : 1));
    var dir = goalDir(side);
    var line = supportLineY(side);
    var cand = [], i, p, done = 0, prog;
    for (i = 0; i < players.length; i++) {
      p = players[i];
      if (p.side !== side || p.off || isGK(p) || isDefGroup(p)) { continue; }
      if (p.runT > 0.25) { continue; }
      prog = progressOf(side, p.y);
      cand.push({ p: p, v: prog * 30 + (isFwdGroup(p) ? 18 : 0) + Math.random() * 6 });
    }
    cand.sort(function (a, b) { return b.v - a.v; });
    for (i = 0; i < cand.length && done < want; i++) {
      p = cand[i].p;
      p.runTo = {
        x: clamp(p.x + (isLeftLane(p) ? -2.5 : 2.5), 5, WORLD_W - 5),
        y: clamp(line - dir * range(1.5, 5), 4, WORLD_H - 4)
      };
      p.runT = 1.9;
      done += 1;
    }
    if (done && chance(0.5)) { v19t.transRuns += 1; }
    if (done && chance(0.4)) { bubbleUnique(cand[0].p, '🏃 전환 침투!', '#9fd8ff', 1.1); }
  }

  /* ───────────────────────  v19 ② — AI 감독의 실시간 맞대응  ───────────────────────
     55 · 70 · 80분에 스코어 차이를 다시 읽고, 점수 상황에 따라 원정 팀의 전술 포스처를
     바꾼다. 포스처는 effTactic()을 통해 라인 높이(blockOf) · 압박 강도(pressConfig) ·
     전진 인원(shapeOf)으로 즉시 반영되므로, 눈 앞에서 상대 대형이 달라진다. */
  function aiPostureTick() {
    if (aiCheckIdx >= AI_CHECKS.length) { return; }
    var mn = minute();
    if (mn < AI_CHECKS[aiCheckIdx]) { return; }
    var mark = AI_CHECKS[aiCheckIdx];
    aiCheckIdx += 1;
    var diff = M.awayScore - M.homeScore;            /* AI(away) 기준 득실 */
    var want = 'balanced';
    if (diff <= -2) { want = 'attack'; }                                    /* 두 골 이상 뒤지면 바로 전진 */
    else if (diff === -1) { want = mark >= 70 ? 'attack' : 'balanced'; }    /* 한 골 뒤짐 — 70분부터 총공세 */
    else if (diff >= 2) { want = mark >= 55 ? 'defense' : 'balanced'; }     /* 두 골 앞서면 잠근다 */
    else if (diff === 1) { want = mark >= 70 ? 'defense' : 'balanced'; }    /* 한 골 리드 — 마지막 20분 수비 */
    if (want === aiPosture) { return; }
    var prev = aiPosture;
    aiPosture = want;
    v19t.aiShifts.push({ min: mn, from: prev, to: want, diff: diff });
    var label = want === 'attack' ? '공격 전환' : (want === 'defense' ? '수비 전환' : '균형 복귀');
    var sub = want === 'attack' ? '라인을 끌어올린다 · 전진 인원 +1'
      : (want === 'defense' ? '3줄 블록을 내린다 · 볼 소유 우선' : '다시 균형으로');
    banner('🔄 상대 감독 전술 변경', teamShort('away') + ' · ' + label);
    bannerT = 2.6;
    setSit('tactic', teamShort('away') + ' ' + label, true);
    say('🔄 상대 벤치가 움직입니다 — ' + teamShort('away') + ' 감독이 ' + label + '을 지시합니다. ' + sub, 'tactic');
    sayExp(want === 'attack'
      ? '상대가 라인을 확 올렸습니다. 등짝 공간이 열렸으니 한 번에 뒤를 찌를 타이밍입니다.'
      : (want === 'defense'
        ? '상대가 내려앉아 블록을 세웁니다. 박스 앞 공간을 어떻게 열어야 할지가 관건입니다.'
        : '상대가 다시 균형을 잡았습니다. 서두를 필요 없습니다.'));
  }

  function kickBall(from, tx, ty, speed, kind, receiver, loft, arcH) {
    v50ScriptedMove();                      /* v50 — 킥은 코드가 공을 옮기는 프레임 */
    var dx = tx - ball.x, dy = ty - ball.y;
    var d = Math.max(1.2, Math.hypot(dx, dy));
    if (from) { ball.lastTouch = from.side; }
    if (kind === 'pass') { SND.pass(); }
    else if (kind !== 'shot') { SND.kick(0.5); }
    ball.carrier = null;
    ball.from = from || null;
    ball.receiver = receiver || null;
    ball.kind = kind;
    ball.flight = 0;
    ball.dur = d / speed;
    ball.vx = dx / ball.dur;
    ball.vy = dy / ball.dur;
    ball.aim = { x: tx, y: ty };
    /* v29 — 곡선 궤적 기준점(출발 좌표). bend 가 있으면 updateBall 이 직선 위에
       수직 오프셋을 더해 잔디 위 곡선을 그린다(종점은 aim 그대로). */
    ball.bx0 = ball.x; ball.by0 = ball.y;
    /* v33 — 곡선/종류는 킥마다 새로 정한다. v32는 이전 킥의 bend가 남아
       짧은 땅볼 패스까지 크로스처럼 휘었다. */
    ball.bend = 0;
    ball.bounces = 0;
    ball.crossKind = null;
    ball.v86gk = false;
    ball.trail = [{ x: ball.x, y: ball.y, z: 0 }];
    /* 높이: v73 — '체공 시간'으로 탄도를 정한다(중력 62 — 로프트 전용).
       예전엔 vz = g·dur·(0.48~0.70) 이라 체공 시간이 이동 시간의 0.96~1.40배였고,
       크로스가 목표에 닿고도 20유닛(화면 80px) 높이에 떠 있었다 — 포켓리그처럼
       예리하게 내려꽂히는 궤적으로 바꿨다. 땅볼 패스는 z=0 그대로. */
    if (loft) {
      /* v73 — 체공 시간배율(airK): 1.38이면 공은 목표 지점에서 이미 내려오는 중이다
         (짧은 크로스는 낮게 깔리고, 긴 전환패스·클리어링은 자연스럽게 높아진다). */
      var airK2 = (arcH == null ? 1.38 : arcH);
      var airT2 = Math.max(0.16, ball.dur * airK2);
      ball.gz = V73.passG;
      ball.vz = V73.passG * airT2 / 2;
      ball.z = 0.8;
    } else {
      ball.gz = 0;
      ball.vz = 0;
      ball.z = 0;
    }
    /* v96 — 중계 연출 세 가지를 킥 순간에 함께 건다
       ③ 패스·슛이 지나갈 궤적 줄기 시작  ④ 받는 동료 발밑 타겟 링  ⑤ 출발점 반달 아크 */
    if (V96.on) {
      if (kind === 'pass' || kind === 'contest') { v96FlightStart(); }
      if (kind === 'pass' && receiver) { v96RecvStart(receiver, receiver.x, receiver.y, '#d8ffe9'); }
      else if (kind === 'contest') { v96RecvStart(null, tx, ty, '#ffd98a'); }
      v96ArcStart(ball.x, ball.y, tx, ty, kind, kind === 'shot' ? 1.6 : 1.0);
    }
    M.phase = kind === 'shot' ? 'shot' : 'pass';
  }

  /* ─────────────────────────  v15 진짜 축구 규칙: 오프사이드  ─────────────────────────
     패스 출발 순간 ① 상대 진영 ② 공보다 앞 ③ 상대 골키퍼를 뺀 최후방 수비수보다 앞 → 오프사이드.
     부심 깃발·점선 라인을 2초 남기고, 그 선수가 공에 관여하는 순간 휫슬 → 상대 간접 프리킥. */
  function offsideLineY(defSide) {
    var line = null, i, p;
    for (i = 0; i < players.length; i++) {
      p = players[i];
      if (p.side !== defSide || p.off || isGK(p)) { continue; }
      if (line === null) { line = p.y; }
      else if (defSide === 'home') { line = Math.max(line, p.y); }
      else { line = Math.min(line, p.y); }
    }
    if (line === null) { line = defSide === 'home' ? WORLD_H : 0; }
    return line;
  }

  /* v16 — 공격수 위치 기준선: 상대 최후방 '두 번째' 선수 (GK 포함).
     GK가 가장 깊으면 그 앞 수비수가 라인이 되므로, 공격수가 GK 코앞까지 빨려 들어가지 않는다. */
  function supportLineY(atkSide) {
    var defSide = atkSide === 'home' ? 'away' : 'home';
    var ys = [], i, p;
    for (i = 0; i < players.length; i++) {
      p = players[i];
      if (p.side !== defSide || p.off) { continue; }
      ys.push(p.y);
    }
    if (!ys.length) { return defSide === 'home' ? WORLD_H : 0; }
    ys.sort(function (a, b) { return a - b; });
    if (defSide === 'away') { return ys[Math.min(1, ys.length - 1)]; }   /* away 골문 = y 0 */
    return ys[Math.max(0, ys.length - 2)];                                /* home 골문 = y 120 */
  }

  function isOffsidePos(q) {
    if (!q || q.off) { return false; }
    if (progressOf(q.side, q.y) < 0.5) { return false; }
    var line = offsideLineY(q.side === 'home' ? 'away' : 'home');
    /* v39c — 후보 필터 마진 0.8 → 1.0 (라인에 붙어 선 동료에게 패스가 새지 않게) */
    var beyond = q.side === 'home' ? (q.y < line - 1.0) : (q.y > line + 1.0);
    if (!beyond) { return false; }
    return q.side === 'home' ? (q.y < ball.y - 0.4) : (q.y > ball.y + 0.4);
  }

  function offsideCheck(target) {
    if (!target || target.off) { return null; }
    var side = target.side;
    if (progressOf(side, target.y) < 0.5) { return null; }
    var line = offsideLineY(side === 'home' ? 'away' : 'home');
    var beyond = side === 'home' ? (target.y < line - 1.8) : (target.y > line + 1.8);
    if (!beyond) { return null; }
    var ahead = side === 'home' ? (target.y < ball.y - 0.4) : (target.y > ball.y + 0.4);
    if (!ahead) { return null; }
    return { line: line, x: target.x, y: target.y };
  }

  function flagOffside(q, ofs) {
    if (v15) {
      v15.dbg = v15.dbg || [];
      v15.dbg.push([q.pos, Math.round(q.y), Math.round(ofs.line), Math.round(ball.y)]);
      if (v15.dbg.length > 60) { v15.dbg.shift(); }
    }
    ball.offside = { player: q, x: ofs.x, y: ofs.y, line: ofs.line, done: false };
    flagShow = { t: 2.8, y: ofs.line, side: q.side };
    bubble(q, '🚩', '#ffd85a', 1.8);
  }

  /* v33 — 오프사이드·파울 뒤 '반칙한 팀을 공에서 밀어낸다'.
     v32까지는 공만 반칙 지점에 놓고 키커를 그 자리로 스냅해서, 오프사이드한 공격수가
     공 위에 서 있다가 간접 프리킥을 자기 발밑에서 차는 것처럼 보였다.
     이제 반칙 팀(공격팀)은 규칙대로 공에서 minD 이상 떨어진 자리로 물러난다. */
  function retreatFromBall(side, cx, cy, minD, offender) {
    var i, q, dx, dy, d, ux, uy, backY, nx, ny, vx2, vy2, L;
    for (i = 0; i < players.length; i++) {
      q = players[i];
      if (q.off || q.side !== side) { continue; }
      dx = q.x - cx; dy = q.y - cy; d = Math.hypot(dx, dy);
      if (q !== offender && d >= minD) { continue; }
      if (d > 0.05) { ux = dx / d; uy = dy / d; }
      else { ux = (q.baseX < 50 ? -1 : 1); uy = goalDir(side); }
      /* 물러나는 방향은 '공에서 밀려나는 방향' 6 : '자기 골문 쪽' 4 */
      backY = -goalDir(side);
      vx2 = ux * 0.6; vy2 = uy * 0.6 + backY * 0.4;
      L = Math.max(0.001, Math.hypot(vx2, vy2));
      nx = cx + (vx2 / L) * minD;
      ny = cy + (vy2 / L) * minD;
      sendTo(q, clamp(nx, 3, WORLD_W - 3), clamp(ny, 3, WORLD_H - 3));
    }
  }

  function awardOffside(p) {
    v50ScriptedMove();                      /* v50 — 간접 프리킥 지점 재배치 */
    var defSide = p.side === 'home' ? 'away' : 'home';
    var line = ball.offside ? ball.offside.line : offsideLineY(defSide);
    var spotX = clamp(p.x, 8, 92), spotY = clamp(p.y, 8, WORLD_H - 8);
    if (v15) { v15.offside[p.side] += 1; }
    logEvt('offside', p.side, p.x, p.y);
    flagShow = { t: 2.4, y: line, side: p.side };
    banner('🚩 오프사이드!', teamShort(defSide) + ' 간접 프리킥');
    bannerT = 1.9;
    say('🚩 오프사이드! ' + U.josa(short(p.name), '이/가') + ' 패스 순간 수비 라인보다 앞서 있었습니다 — ' +
      teamShort(defSide) + ' 간접 프리킥.', 'tackle');
    SND.whistle();
    sayExp(pick([
      '라인이 정말 칼같았습니다. 발끝 하나 차이로 오프사이드가 됩니다.',
      '공격수의 스타트 타이밍이 조금 빨랐습니다. 반 박자만 참았어야 했어요.',
      '수비가 라인을 아주 잘 올려 잡았습니다. 훈련이 잘 된 팀입니다.'
    ]));
    ball.offside = null;
    ball.carrier = null;
    ball.kind = 'idle';
    ball.vx = 0; ball.vy = 0;
    ball.trail = [];
    ball.shot = null;
    ball.x = spotX;
    ball.y = spotY;
    /* v33 — 반칙한 팀은 공에서 9m 이상 떨어진다 (오프사이드 당사자 포함) */
    retreatFromBall(p.side, spotX, spotY, 9.4, p);
    /* 키커는 반칙 당한 수비팀에서 고른다(간접 프리킥) */
    var taker = bestTaker(defSide, 'fk');
    freeKick(defSide, spotX, spotY, true, { taker: taker });
    setSit('offside', short(p.name) + ' 오프사이드', true);
  }

  function isBehindLine(q) {
    var defSide = q.side === 'home' ? 'away' : 'home';
    var line = defLineY(defSide);
    return q.side === 'home' ? q.y < line : q.y > line;
  }

  /* v84 — 단독 찬스 판정: 공에서 골문 중앙까지 '슈팅 라인'에 수비수가 서 있는가.
     ① 1:1 돌파 ② 전방 돌파 ③ 골문 앞이 텅 빈 상황을 한 곳에서 본다.
     (GK는 골문 앞에 있는 게 정상이므로 제외한다) */
  function goalLaneClear(p, dist) {
    var gy = attackGoalY(p.side);
    var ax = p.x, ay = p.y, bx = 50, by = gy;
    var vx0 = bx - ax, vy0 = by - ay, L = Math.hypot(vx0, vy0) || 1;
    var ux0 = vx0 / L, uy0 = vy0 / L;
    var minD = 999, man = null, i, q, rx, ry, t, d;
    for (i = 0; i < players.length; i++) {
      q = players[i];
      if (q.off || q.side === p.side || isGK(q)) { continue; }
      rx = q.x - ax; ry = q.y - ay;
      t = rx * ux0 + ry * uy0;
      if (t < 1.0 || t > L - 0.8) { continue; }
      d = Math.abs(rx * (-uy0) + ry * ux0);
      if (d < minD) { minD = d; man = q; }
    }
    return { clear: minD > V84.soloLane, minD: Math.round(minD * 10) / 10, len: Math.round(L * 10) / 10, man: man };
  }

  function passBall(p) {
    var tiki = buffOf('tiki') > 0;
    var through = buffOf('through') > 0;
    var sty = styleOf(p.side);
    var wingP69 = V69.on && sty.key === 'wingplay';    /* v69 ④ — 측면 오버래핑 팀 */
    var fewOpt69 = V69.on && numAdvOf(p.side) < 0;    /* v69 ① — 수적 열세 팀의 패스 선택 */
    var dist = Math.abs(p.y - attackGoalY(p.side));   /* v39 — 골문까지 거리(공격 3분의 1 판단) */
  var distOld = dist / PITCH_K;   /* v97 — 판단 거리는 120월드 기준으로 환산해 기존 문턱값 그대로 */
    /* v96d — 이번 패스 판단에서 '단독 찬스·오픈 찬스'인가.
       decide() 밖(침투·세트피스 등)에서 불려도 같은 기준으로 막히도록 여기서 직접 다시 잰다. */
    var myProg96 = progressOf(p.side, p.y);
    var solo96 = false, open96 = false;
    if (V96D.on) {
      solo96 = V84.on && dist < V84.soloDist && myProg96 > 0.52 && goalLaneClear(p, dist).clear;
      if (!solo96) {
        var op96 = nearestOpponent(p, 40);
        open96 = distOld < 22 && Math.abs(p.x - 50) < 22 && (op96.player ? op96.dist : 40) > 2.5;
      }
    }
    var soloOpen96 = solo96 || open96;
    /* v29 ① — 측면에서 압박을 받는 볼 소유자는 반대편 넓게 열린 동료를 먼저 본다.
       수비가 공 쪽으로 몰리면 약측은 반드시 비어 있고, 그 한 번의 전환이 가장 값싼 탈압박이다. */
    var oppNear = nearestOpponent(p, 16);
    var pressed = oppNear.dist < 7.4;
    var onFlank = p.x < 32 || p.x > 68;
    /* v38 — 라커룸 성향: 창의형 캐리어는 스루패스·전환을 더 본다 */
    var lkP = lockKeyOf(p);
    var creaCarrier = lkP === 'crea';
    /* v35 — 중앙 밀집 감지: 볼 좌우 12단위 안의 상대 수가 많으면 '가운데는 막혔다'로 본다.
       이때는 압박을 받지 않아도 반대편 넓은 동료로 한 번 크게 돌리는 것이 최선이다. */
    var centralCrowd = 0, ci2, cq2;
    for (ci2 = 0; ci2 < players.length; ci2++) {
      cq2 = players[ci2];
      if (cq2.side === p.side || cq2.off) { continue; }
      if (Math.abs(cq2.x - p.x) < 13 && Math.abs(cq2.y - p.y) < 16) { centralCrowd += 1; }
    }
    var switchUrge = (pressed && onFlank && play.stage !== 'build') ||
      (centralCrowd >= 4 && play.stage !== 'build' && (p.x < 42 || p.x > 58 || p.y > 30));
    var best = null, bestScore = -1e9, i, q, d, fwd, open, score;
    /* v69 ② — 수적 우위 팀은 '마크가 없는 여유 선수(프리맨)'를 패스 타깃으로 우대한다 */
    var adv69 = V69.on ? numAdvOf(p.side) : 0;
    /* v65 — 고립 선수 보정: 우리 팀 필드 플레이어의 평균 리시브(볼 터치) 횟수를 기준으로
       훨씬 적게 공을 받은 동료(LWB·DM 등)에게 가산점을 준다. 볼이 한쪽 레일에서만 돌던
       '고립 선수' 현상을 패스 대상 선정 단계에서 구조적으로 풀어 준다. */
    var recvSum = 0, recvCnt = 0, tq, ti;
    for (ti = 0; ti < players.length; ti++) {
      tq = players[ti];
      if (tq.side !== p.side || tq.off || isGK(tq)) { continue; }
      recvSum += (tq.recvN || 0); recvCnt += 1;
    }
    var recvAvg = recvCnt ? recvSum / recvCnt : 0;
    /* v39c — 공격 진영 후진 패스는 '전진 옵션이 하나도 없을 때만' 쓰는 예비 후보로 분리한다 */
    var atkHalfNow = progressOf(p.side, p.y) > 0.50, bestBack = null, bestBackScore = -1e9, backPick;
    /* v39c — 후진 패스를 분리하는 구간: 공격 3분의 1(골문 42 앞). 중원까지 묶으면 빌드업이 죽는다
       v40 — 42 → 53. 중원(골문 42~53)에서 뒤로 돌리는 패스가 여전히 '백패스'로 느껴진다는
         제보를 받아 구간을 하프라인 근처까지 넓혔다. 정상 빌드업 리사이클은 전진 후보가 없을 때만
         쓰이므로 그대로 남고, 뒤로 빼는 체감만 줄어든다. */
    var backZoneNow = Math.abs(p.y - attackGoalY(p.side)) < 53;
    /* v82 ③ — 전방이 막혔는가: 앞으로 '열린' 패스 옵션(전진 5+ · 주변 7.5+)이 하나도 없으면
       억지 직진·롱볼 대신 순환(백패스·횡패스)과 반대 전환으로 돌린다. */
    var v82FwdOpen = 0;
    if (V82.on) {
      var vi82, vq82, vf82, vo82;
      for (vi82 = 0; vi82 < players.length; vi82++) {
        vq82 = players[vi82];
        if (vq82 === p || vq82.side !== p.side || vq82.off || isGK(vq82)) { continue; }
        vf82 = (p.y - vq82.y) * (p.side === 'home' ? 1 : -1);
        if (vf82 < 5) { continue; }
        vo82 = nearestOpponent(vq82, 26).dist;
        if (vo82 > V82.blockFwdOpen) { v82FwdOpen += 1; }
      }
      if (!v82FwdOpen) { v82t.fwdBlocked += 1; }
    }
    for (i = 0; i < players.length; i++) {
      q = players[i];
      if (q === p || q.side !== p.side || q.off) { continue; }
      d = Math.hypot(q.x - p.x, q.y - p.y);
      if (d < 5 || d > (sty.maxPass || 55)) { continue; }
      if (isGK(q)) {
        /* 골키퍼는 최후의 안전 패스만 */
        if (play.stage !== 'build' || d > 26) { continue; }
      }
      fwd = (p.y - q.y) * (p.side === 'home' ? 1 : -1);
      /* v84 — 단독 찬스에서는 뒤·옆으로 돌리는 패스를 아예 후보에서 뺀다.
         (골문까지 길이 열렸는데 백패스로 찬스를 흘리던 흐름을 끊는다 → 전진 패스·드리블·슛) */
      if (carrierSolo && fwd < 1.5) { v84t.soloBackTry += 1; continue; }
      /* v96d ③ — 공격 전개 깊이(진행도 > 0.62)에서 자기 진영(< 0.48)으로 크게 되돌리는 패스는 후보에서 뺀다.
         중원(0.48~0.62)의 볼 돌리기는 그대로 둔다(호진님: "중간에서 볼 돌릴때는 상관없는데"). */
      if (V96D.on && myProg96 > V96D.ownBackFrom && progressOf(p.side, q.y) < V96D.ownBackTo) {
        v96dt.ownBackCand += 1; continue;
      }
      open = nearestOpponent(q, 26).dist;
      /* v96d ① — 단독·오픈 찬스에서는 '골문 앞 더 좋은 위치의 동료'에게 찌르는 킬패스만 남긴다.
         (나보다 골문에 4 이상 가깝고 · 마크가 없고 · 오프사이드가 아닌 동료) */
      if (soloOpen96) {
        var qd96 = Math.abs(q.y - attackGoalY(p.side));
        var free96 = open >= V96D.killOpen || (q.runT > 0.35 && open >= 2.4);
        if (!(fwd >= V96D.killFwd && qd96 <= dist - V96D.killFwd && free96 && !isOffsidePos(q))) {
          if (solo96) { v96dt.soloSkip += 1; } else { v96dt.openSkip += 1; }
          continue;
        }
      }
      /* v65 — 반대편 전환(switch) · 횡방향 전개 · 고립 보정 */
      var isOppositeSide = Math.abs(q.x - p.x) > 30;
      var sideBonus = (isOppositeSide && open > 8) ? V65.sideK : 0;
      var lateralProg = Math.abs(q.x - p.x) * V65.lateralK;
      var isoBonus = (recvAvg >= 2) ? clamp((recvAvg - (q.recvN || 0)) * V65.isoK, 0, V65.isoMax) : 0;
      if (sideBonus > 0) { v65t.switchSide[p.side] += 1; }
      if (isoBonus > 0.5) { v65t.isoBoost[p.side] += 1; }
      if (play.stage === 'build') {
        score = -Math.abs(d - 17) * 0.55 + open * 1.35 - Math.max(0, fwd - 6) * 0.5
          + (isMidGroup(q) ? 7 : 0) + (isDefGroup(q) ? 4 : 0) + sideBonus + isoBonus * 0.6;
      } else if (play.stage === 'mid') {
        score = fwd * V65.fwdMid + lateralProg - d * 0.14 + open * 1.4 + sideBonus + isoBonus - (fwd < -7 ? 12 : 0);
      } else {
        /* v65 — 마무리 구간에서는 횡·전환 가산을 절반으로 줄인다.
           넓게 벌리는 건 빌드업·중원에서 하고, 박스 앞에서는 골문으로 향하는 패스를 먼저 본다 */
        /* v65 — 마무리(final) 구간은 v64의 직선성을 유지한다.
           전환·횡 전개 가산(sideBonus·lateralProg)은 빌드업·중원에서만 걸어,
           골문 앞에서 공이 옆으로만 돌아 슈팅이 줄던 부작용을 막는다. */
        score = fwd * V65.fwdFinal - d * 0.10 + open * 1.35 - (fwd < -10 ? 22 : 0);
      }
      if (tiki && d < 18) { score += 9; }
      if (tiki && d > 30) { score -= 6; }
      if (through && isBehindLine(q) && open > 4) { score += 26; }
      if (buffOf('build') > 0 && d < 26) { score += 12; }
      if (p.side === 'away' && buffOf('def') > 0 && isFwdGroup(q)) { score -= 16; }
      if (p.side === 'away' && buffOf('offside') > 0 && isBehindLine(q)) { score -= 12; }
      /* v15 — 이미 오프사이드 위치에 선 동료에게는 패스를 넣지 않는다 (라인을 타는 타이밍)
         v25c (M3) — 달리는 중(runT)이 아닌데 오프사이드 위치면 아예 후보에서 뺀다.
         후방에서 걷어낸 볼이 라인을 넘어선 최전방에 걸려 우리 오프사이드만 늘었다. */
      if (isOffsidePos(q)) {
        /* v39c — 라인을 넘어선 동료에게는 원칙적으로 패스하지 않는다(오프사이드 과다 제거).
           달리는 중인 침투수(runT > 0.35)에게만 큰 감점을 감수하고 노린다 — 그 한 번이 자연스러운 오프사이드가 된다. */
        if (q.runT > 0.35 && chance(0.5)) { score -= 70; }
        else { continue; }
      }
      /* 감독 조직력 업: 오프더볼 위치 선정 → 전진 옵션을 먼저 본다(작게) */
      if (p.side === 'home' && mfx('org') > 0) {
        score += Math.min(18, Math.max(0, fwd)) * mfx('org') * 0.03;
      }
      if (q.mark && q.mark === p) { score -= 4; }
      /* v69 ① — 수적 열세면 짧게 돌리기보다 앞으로·멀리 보내는 판단이 는다(압박을 피한다) */
      if (fewOpt69) {
        score += (d > 24 ? 7 : (d < 12 ? -5 : 0));
        if (fwd < -1) { score -= 8; }
      }
      /* v69 ② — 프리맨 보상: 가장 가까운 상대가 멀고 마크도 없는 동료에게 공을 준다 */
      if (adv69 > 0 && !isGK(q) && open > V69.advOpenDist && !q.mark) {
        score += V69.advFreeBonus;
        v69t.freeMan[p.side] += 1;
      }
      /* v49 ③ — 오버래핑 중인 풀백·윙백을 먼저 본다 */
      if (q.overlapT > 0) { score += 16; }
      /* v65 — 달리는 동료(침투·오버래핑·원투)에게 주는 패스 가산 */
      if (q.runT > 0.2 && fwd > -2 && !isOffsidePos(q)) { score += 5; }
      /* v29 ① — 측면 압박 탈출: 반대편 넓은 동료에게 주는 비용을 크게 낮춘다 */
      if (switchUrge) {
        var crossD = Math.abs(q.x - p.x);
        if (crossD > 30) { score += 30 + Math.min(12, open * 0.8); }
        else if (crossD > 18) { score += 8; }
        else { score -= 10; }
        if (isGK(q)) { score -= 40; }
        if (Math.abs(q.x - 50) > 30 && open > 8) { score += 8; }   /* 터치라인 폭 유지형 */
      }
      /* 반대편 전환: 볼에서 먼 쪽 윙어·풀백이 비어 있으면 적극적으로 본다 */
      if (Math.abs(q.x - p.x) > 22 && open > 6) { score += 9; }
      /* v35 — 중앙이 붐빌수록 터치라인 폭을 지킨 동료의 가치가 커진다 */
      if (centralCrowd >= 4 && !isGK(q)) {
        var wOut = Math.abs(q.x - 50);
        if (wOut > 32 && Math.abs(q.x - p.x) > 20) { score += 10 + centralCrowd * 1.6 + open * 0.7; }
        else if (wOut < 12) { score -= 5; }
      }
      /* v38 — 라커룸 성향: 창의 캐리어는 뒤공간·반대편, 냉정한 동료는 빌드업 안전 패스 */
      if (creaCarrier && isBehindLine(q) && open > 4) { score += 9; }
      if (creaCarrier && Math.abs(q.x - p.x) > 24) { score += 4; }
      if (lockKeyOf(q) === 'crea' && fwd > 2) { score += 3; }
      if (lockKeyOf(q) === 'calm' && play.stage === 'build') { score += 3; }
      if (lockKeyOf(q) === 'fight' && play.stage === 'final' && fwd > 0) { score += 2; }
      /* v38 — 커스텀 측면 비중: 측면 동료에게 주는 패스 가중 */
      if (p.side === 'home' && ctacWing() !== 0) {
        var wOf = Math.abs(q.x - 50);
        score += ctacWing() * (wOf > 30 ? 8 : (wOf < 12 ? -3 : 0));
      }
      /* v74 — 중앙 점유 상성: 하프스페이스·중앙 전진 패스를 먼저 본다 */
      if (muAxis(p.side, 'center') > 0 && Math.abs(q.x - 50) < 17 && fwd > 0) {
        score += 9 * muAxis(p.side, 'center');
      }
      /* v14 감독 전술: 짧은 패스 취향 / 직선 롱볼 / 수비 뒤 스루패스 성향 */
      score += sty.shortBias * (d < 18 ? 12 : (d > 30 ? -12 : 0));
      score += sty.longBias * (d > 28 ? 12 : 0);
      if (isBehindLine(q) && open > 4) { score += (sty.throughBias - 1) * 11 + 12 * muAxis(p.side, 'space'); }
      /* v69 ④ — 역습 창에서는 뒷공간 스루패스를 먼저 본다 */
      if (V69.on && v69Counter.t > 0 && v69Counter.side === p.side && isBehindLine(q) && open > 4) {
        score += V69.counterThrough;
      }
      /* v74 — 5백 역습 상성: 전환 창에서는 라인 뒤로 찌르는 패스를 최우선으로 본다 */
      if (play.counterSide === p.side && (play.counterT || 0) > 0 && isBehindLine(q) && open > 4) {
        score += 18 * muAxis(p.side, 'counter');
      }
      /* v19 ① — 전환 창: 세로로 찌르는 팀은 앞선 동료를 먼저 본다 */
      if (trans.side === p.side && trans.kind === 'vertical' && fwd > 0) {
        score += fwd * 0.9 + (isFwdGroup(q) ? 8 : 0);
      }
      /* v20 ② — 드롭형 DM(레지스타·볼플레잉)과 폴스나인은 빌드업의 안전한 전진 패스 각 */
      if (play.stage === 'build' && d < 28 && (mroleOf(q) === 'regista' || mroleOf(q) === 'bpd' || q.pos === 'CF')) {
        score += 7;
      }
      /* v20 ② — 인버티드 윙어를 향한 패스는 안쪽 발 앞 슈팅 각으로 */
      if (isInverted(q) && (play.stage === 'wide' || play.stage === 'final')) { score += 5; }
      /* v39 — 공격 3분의 1에서는 옆·뒤로 돌리는 패스보다 전진·박스 침투를 먼저 본다
         (v39 — 수비가 없는 오픈 찬스에서도 공을 뒤로 뺴는 흐름을 끊는다) */
      if (distOld < 24) {
        if (fwd < -2) { score -= 26; }
        else if (fwd > 0) { score += 7 + Math.min(10, fwd * 0.7); }
        if (isGK(q)) { score -= 70; }
        if (isFwdGroup(q) && progressOf(p.side, q.y) > 0.86) { score += 8; }
        /* v39 카드 — 가짜 9번(2선 침투 연결) · 타겟맨(몸으로 지켜 주는 대상) */
        if (p.side === 'home' && buffOf('false9') > 0 && (isFwdGroup(q) || q.pos === 'AM') && fwd > 2) { score += 12; }
        if (p.side === 'home' && buffOf('target') > 0 && (q.pos === 'ST' || q.pos === 'CF')) { score += 10; }
      }
      /* v39 카드 — 인버티드 풀백: 중원 짧은 패스 연결과 수적 우위를 살린다 */
      if (p.side === 'home' && buffOf('invert') > 0) {
        if (d < 20 && isMidGroup(q)) { score += 14; }
        if (d < 14) { score += 7; }
      }
      /* v20 ① — 공격 루트 지시: 고른 레인의 동료에게 가중치, 반대쪽은 감점 */
      if (p.side === 'home' && touch.focus !== 'balance') {
        var fdel = Math.abs(q.x - TOUCH_FOCUS_X[touch.focus]);
        score += (fdel < 14 ? 11 : (fdel < 28 ? 4 : -4));
      }
      /* v39c — 공격 진영에서는 전진·측면 패스에 가산 (후진은 아래 backPick으로 분리) */
      if (play.stage !== 'build' && atkHalfNow && fwd >= 0) {
        score += 6 + Math.min(10, fwd * 0.8);
      }
      /* v39c — 좌우 균형: 최근 공이 한쪽으로 쏠렸으면 반대편 넓은 동료에게 가중치 */
      if (play.stage !== 'build' && (p.side !== 'home' || touch.focus === 'balance') && Math.abs(q.x - 50) > 20) {
        score -= laneBalance(p.side) * ((q.x - 50) / 50) * 40;
      }
      score += Math.random() * 5;
      /* v82 ③ — 순환 패스 · 반대 전환: 앞이 막혔을 때 중앙 미드필더·수비수에게 내주는
         백패스와 반대편을 뒤으는 횡패스의 가중치를 올린다. */
      var v82circ = '';
      if (V82.on && !soloOpen96) {
        var v82lat = Math.abs(q.x - p.x);
        if (!v82FwdOpen && d < 32 && open > 7) {
          if (fwd < -1.5) {
            score += V82.circK + (isMidGroup(q) || isDefGroup(q) ? V82.circMidBonus : 0);
            v82circ = 'back';
          } else if (v82lat > 12 && Math.abs(fwd) < 9) {
            score += V82.circFlatK;
            v82circ = 'flat';
          }
        }
        /* v82 ③ — 반대 전환: 반대편이 넓게 열려 있으면 크게 돌리는 패스를 본다 */
        if (v82lat > 30 && open > V82.swOpen && play.stage !== 'build') {
          score += play.stage === 'final' ? V82.finalSwK : V82.swK;
          if (!v82circ) { v82circ = 'sw'; }
        }
        /* v82 ① — 빌드업에서는 무리한 롱볼 대신 차분히 돌린다(상대 압박 유도) */
        if (play.stage === 'build' && d > 30) { score -= V82.buildLongPen; }
      }
      if (ownHalfSide === p.side && ownHalfT > 2.4) {
        score += Math.max(0, fwd) * 2.4;
        if (isGK(q)) { score -= 30; }
        if (fwd < 0) { score -= 14; }
      }
      /* v39c — 공격 진영 후진 패스(fwd < -1.5)는 후보에서 분리해 두고, 전진 후보가 하나도 없을 때만 쓴다 */
      backPick = play.stage !== 'build' && backZoneNow && fwd < -1.5 && !(V82.on && !v82FwdOpen) && !soloOpen96;
      if (backPick) {
        if (score > bestBackScore) { bestBackScore = score; bestBack = { q: q, d: d, fwd: fwd, open: open, circ: v82circ }; }
        continue;
      }
      if (score > bestScore) { bestScore = score; best = { q: q, d: d, fwd: fwd, open: open, circ: v82circ }; }
    }
    if (!best) { best = bestBack; }
    if (!best) {
      /* v96d — 단독·오픈 찬스인데 골문 앞 킬패스가 없었다 → 호출한 쪽이 전진 드라이브로 넘어간다 */
      if (solo96) { v96dt.soloNone += 1; }
      return false;
    }
    /* v96d 계측 — 단독·오픈 찬스에서 실제로 내준 패스는 전부 골문 앞 킬패스다 */
    if (soloOpen96) {
      if (solo96) { v96dt.soloPass += 1; v96dt.soloKill += 1; } else { v96dt.openPass += 1; v96dt.openKill += 1; }
    }
    /* v82 ③ 계측 — 실제로 나간 순환·전환 패스 */
    if (V82.on && best.circ) {
      if (best.circ === 'back') { v82t.circ += 1; }
      else if (best.circ === 'flat') { v82t.circFlat += 1; }
      else { v82t.sw += 1; }
    }
    /* v39c 계측 — 패스 방향(전진/횡/후진) 세분화 */
    (function () {
      var pd = v39t.passDir[p.side];
      if (best.fwd < -2 && Math.abs(p.y - attackGoalY(p.side)) < 30) { pd.backThird = (pd.backThird || 0) + 1; }
      if (best.fwd < -2 && Math.abs(p.y - attackGoalY(p.side)) < 50) { pd.backMid = (pd.backMid || 0) + 1; }
      if (best.fwd > 1) { pd.fwd += 1; }
      else if (best.fwd < -1) {
        pd.back += 1;
        if (best.fwd < -2) {
          pd.backHard += 1;
          if (progressOf(p.side, p.y) > 0.5) { pd.backAtk += 1; } else { pd.backOwn += 1; }
        }
      }
      else { pd.flat += 1; }
    })();
    var type = 'short';
    (function () {   /* v60 — 주 공격 루트가 실제로 어떤 패스를 고르는지 계측 */
      var rp = v60t.routePass[p.side], axR = axesOf(p.side);
      if (axR) { rp.n = (rp.n || 0) + 1; }
    })();
    /* v29 ① — 압박 받는 측면 볼은 사이드 전환 롱패스가 우선 후보 */
    var switchPick = switchUrge && best && Math.abs(best.q.x - p.x) > 26 && best.open > 6.5;
    if (switchPick) { type = 'switchLong'; v35t.switchPass[p.side] += 1; }
    else if ((play.stage === 'final' || (wingP69 && play.stage === 'wide')) &&
      (p.x < 24 || p.x > 76) && best.fwd > -2) { type = 'cross'; v35t.cross[p.side] += 1; }
    /* v69 ④ — 측면 팀은 크로스 지점에 닿기 전에도 한 번 더 올려 본다 */
    else if (wingP69 && play.stage === 'final' && Math.abs(p.x - 50) > 16 && best.fwd > 0 &&
      chance(V69.wideCross + 0.18)) {
      type = 'cross'; v35t.cross[p.side] += 1; v69t.wideCross = (v69t.wideCross || 0) + 1;
    }
    else if (through && best.fwd > 5 && best.open > 4) { type = 'through'; }
    /* v98 ③ — 패스·시야: 스루패스(킬패스)를 보는 시야에 직접 걸린다 */
    else if (V98.on && V98.subOn && best.fwd > 5 && best.open > 4 &&
      chance(clamp(0.30 + (DS.subK(p.player, 'pas', 0.30) - 1) * 0.9, 0.20, 0.40))) {
      type = 'through'; v98t.sub.pas += 1;
    }
    else if (Math.abs(best.q.x - p.x) > 20 && chance(0.62)) { type = 'switch'; }
    else if (play.stage === 'mid' && best.fwd > 8 && best.open > 8 && chance(0.45 + pbOf(p).killPass * 2)) { type = 'through'; }
    /* v61 — 킬패스 장인: 뒤공간이 조금만 열려도 스루패스를 먼저 본다(찬스 메이킹) */
    else if (pbOf(p).killPass > 0 && best.fwd > 6 && best.open > 5 && chance(pbOf(p).killPass * 2)) { type = 'through'; }
    else if (best.fwd > 5) { type = 'progressive'; }
    /* v74 — 측면 과부하 상성: 측면 수비가 얇은 상대에게는 터치라인에서 한 번 더 올려 본다 */
    if (type !== 'cross' && type !== 'switchLong' && play.stage !== 'build' &&
        (p.x < 26 || p.x > 74) && best.fwd > 0 && chance(V74.wingCross * muAxis(p.side, 'wing'))) {
      type = 'cross'; v35t.cross[p.side] += 1; v74t.wingCross[p.side] += 1;
    }
    /* v14 — 크로스 성향이 낮은 감독(티키타카)은 박스 옆에서 올리지 않고 안으로 접어 연결한다 */
    if (type === 'cross' && !chance(clamp(0.62 * sty.crossBias * (1 + lockVal(p, 'cross')), 0.12, 0.98))) { type = 'progressive'; }
    /* v14 — 스루패스 성향이 강한 감독(역습·직선)은 중원에서도 뒤공간을 먼저 본다 */
    if (type === 'progressive' && sty.throughBias > 1.2 && best.open > 5 && chance(clamp((sty.throughBias - 1) * 0.5, 0, 0.6))) { type = 'through'; }
    (function () { var rp = v60t.routePass[p.side]; rp[type] = (rp[type] || 0) + 1; })();
    return kickPass(p, best.q, type);
  }

  function kickPass(p, q, type, origin, opt) {
    opt = opt || {};
    if (V98.on && V98.subOn && type !== 'goalkick') {
      v98t.ab.passTry[p.side] += 1;
      if (type !== 'through' && type !== 'cross' && type !== 'cutback') { v98t.ab.pass2Try[p.side] += 1; }
    }
    /* v98 — 어떤 경로로 들어와도 '공격 전개 → 자기 진영' 패스는 내지 않는다(v96d ③ 강화).
       후보 필터를 우회하는 경로(롱킥·루즈볼·세트피스 재개)가 남아 24경기에서 1건 나왔다. */
    if (V96D.on && progressOf(p.side, p.y) > V96D.ownBackFrom && progressOf(p.side, q.y) < V96D.ownBackTo) {
      v96dt.ownBackCand += 1;
      return false;
    }
    /* v53 — 팀별 패스 시도 수(자리 적성 대조 시뮬용) */
    if (v53t.pass[p.side] != null) { v53t.pass[p.side] += 1; }
    /* v69 계측 — 패스 거리·종류(숏/롱·스루·크로스·전환·후진)를 실측한다 */
    if (V69.on) {
      var pv = v69t.pass[p.side];
      var pd = Math.hypot(q.x - p.x, q.y - p.y);
      pv.n += 1; pv.d += pd;
      if (pd < 14) { pv.short += 1; } else if (pd > 28) { pv.long += 1; } else { pv.mid += 1; }
      if (type === 'through') { pv.through += 1; }
      if (type === 'cross') { pv.cross += 1; }
      if (type === 'cutback') { pv.cut += 1; }
      if (type === 'switch' || type === 'switchLong') { pv.sw += 1; }
      if ((p.y - q.y) * goalDir(p.side) < -1.5) { pv.back += 1; }
    }
    /* v35 — 측면 돌파 집계: 공격 3분의 1 지역의 터치라인 근처로 공이 들어가면 '측면 진입' */
    if ((q.x < 22 || q.x > 78) && progressOf(p.side, q.y) > 0.66) { v35t.flankEntry[p.side] += 1; }
    /* v96d ③ 계측 — 공격 전개 깊이에서 자기 진영으로 되돌린 패스(패스 경로 전체를 한 곳에서 잡는다) */
    var kpP96 = progressOf(p.side, p.y), kpQ96 = progressOf(p.side, q.y);
    if (kpP96 > V96D.ownBackFrom && kpQ96 < V96D.ownBackTo) {
      v96dt.ownBack += 1;
      if (v96dt.last.length < 40) {
        v96dt.last.push({ k: 'ownBack', side: p.side, type: type,
          p: Math.round(kpP96 * 100) / 100, q: Math.round(kpQ96 * 100) / 100,
          from: p.pos, to: q.pos, min: minute(),
          at: (function () { try { var s = (new Error()).stack.split('\n'); return s.slice(2, 5).join(' | '); } catch (e) { return ''; } })() });
      }
    }
    /* v96d ① 계측 — 단독 찬스에서 뒤·옆(골문보다 멀어지는) 패스가 나갔는가.
       (V96D 끔/켬 모두 재서 A/B 근거로 쓴다. 골문 앞 동료(박스 안)로 가는 컷백은 정상으로 본다) */
    if (V84.on && !isGK(q)) {
      var kd96 = Math.abs(p.y - attackGoalY(p.side));
      if (progressOf(p.side, p.y) > 0.52 && kd96 < V84.soloDist && goalLaneClear(p, kd96).clear) {
        var kfwd96 = (q.y - p.y) * goalDir(p.side);
        var qBox96 = Math.abs(q.y - attackGoalY(p.side)) < V54.boxD;
        if (kfwd96 < V96D.killFwd && !qBox96) {
          v96dt.soloBadPass += 1;
          if (v96dt.last.length < 40) {
            v96dt.last.push({ k: 'soloBad', side: p.side, type: type, fwd: Math.round(kfwd96 * 10) / 10,
              d: Math.round(kd96 * 10) / 10, from: p.pos, to: q.pos, min: minute(),
              at: (function () { try { var s = (new Error()).stack.split('\n'); return s.slice(2, 5).join(' | '); } catch (e) { return ''; } })() });
          }
        }
      }
    }
    var dir = goalDir(p.side);
    var tx, ty, speed;
    var err = buffOf('tiki') > 0 ? V45.tikiErr : (buffOf('build') > 0 ? V45.buildErr : 3.0);
    /* v45 — 인버티드 풀백: 중원을 거치는 짧은 패스 정확도 */
    if (buffOf('invert') > 0 && type !== 'longkick') { err = Math.min(err, V45.invertErr); }
    /* v38 — 냉정형은 패스 오차가 작다 */
    err *= (1 - lockVal(p, 'err'));
    /* v42 — 패스 마에스트로 · 주장의 품격 · 포메이션 숙련도 · 타워 [젖은 잔디] */
    err *= (1 - pbOf(p).err);
    /* v61 — 측면 돌파(크로스/컷백 정확) · 킬패스 장인(스루패스 정확) · 트랜지션(역습 전진 패스) */
    (function () {
      var ppb = pbOf(p);
      if (ppb.crossK > 0 && (type === 'cross' || type === 'cutback')) { err *= (1 - ppb.crossK); }
      if (ppb.killPass > 0 && type === 'through') { err *= (1 - ppb.killPass); v61t.transPass += 1; }
      if (play.counterSide === p.side && (play.counterT || 0) > 0) {
        v61t.counterPass += 1;
        if (ppb.transPass > 0) { err *= (1 - ppb.transPass); v61t.transPass += 1; }
      }
    })();
    if (p.side === 'home') {
      err *= (1 - v42t.captainErr);
      if (v42cfg.formLv > 1) { err *= (1 - 0.012 * (v42cfg.formLv - 1)); }
      /* v107 — 스페셜 비서 메인 [패스] : 지정 포지션의 패스 오차 */
      err *= (1 - Math.min(0.10, secLv(p, 'pass') * 0.018));
    }
    if (v42cfg.rule && v42cfg.rule.passErr) { err *= v42cfg.rule.passErr; }
    /* v40 — 하프타임 팀 토크: 침착 유지는 실수를 줄이고, 격려는 집중력을 조금 올린다 */
    if (p.side === 'home' && talk) {
      /* v113 — 선택지 표(DS.V113.TALK)의 오차 계수를 그대로 건다(효과 구간은 표의 from~to) */
      var _te1 = talkEng();
      if (_te1 && _te1.errK !== 1 && talkWin(_te1)) { err *= _te1.errK; }
    }
    /* 감독 패스율 업·조직력 업: 패스 오차를 줄인다 */
    if (p.side === 'home') { err *= (1 - clamp(mfx('pass') * 0.05 + mfx('org') * 0.015, 0, 0.55)); }
    /* v39 — 전력차: 강팀 패스는 정확해지고 약팀은 흔들린다 (OVR +20 = 오차 ×0.70 / ×1.43) */
    var gE = gapOf(p.side), aE = Math.abs(gE);
    err *= clamp(1 - (gE >= 0 ? 1 : -1) * (0.008 * aE + 0.0012 * aE * aE), 0.62, 1.45);
    /* v44 — 전력 우위 팀의 패스 유지(점유 체감) */
    err /= possK(p.side);
    /* v69 ① — 수적 열세면 받을 곳이 적고 쫓기는 시간이 길다: 패스가 더 흔들린다 */
    if (V69.on && numAdvOf(p.side) < 0) { err *= V69.shortErr; }
    /* v53 — 자리 적성: 주 포지션이 아니면 패스가 흔들린다(인접 ×1.28~1.40 · 비적성 ×1.70~2.05 · 딴 자리 ×2.40~2.80) */
    if (p.aptPen) { err *= p.aptPen.err; }
    /* v78 — 폼: 슬럼프면 패스가 흔들리고, 절정이면 발끝이 정확하다(±4~7%) */
    if (p.formK && p.formK !== 1) { err /= p.formK; v78t.passN += 1; v78t.passK += p.formK; }
    /* v80 — 노련한 경기 조율: 후반 투입 베테랑은 패스가 흔들리지 않는다 */
    if (p.vetSub && minute() >= 60) { err *= 0.93; v80t.vetPass += 1; }
    /* v54 — Lv.3 마일스톤(이미 롤 보유): 패스 집중력(실수 감소) */
    if (p.player && p.player.role3) { err *= 0.96; }
    /* v54 — 세부 스탯: 패스·시야(×0.88~1.12) — v58 골키퍼는 킥·배급(kck)을 쓴다(골킥·롱패스 정확도) */
    var passKey = (p.player && p.player.pos === 'GK') ? 'kck' : 'pas';
    err *= 2 - DS.subK(p.player, passKey, V98.on && V98.subOn ? 0.50 : 0.24);
    if (passKey === 'kck') {
      v58t.kckN += 1; v58t.kckMul += 2 - DS.subK(p.player, 'kck', 0.24);
      /* v61 — 스위퍼 키퍼(롱패스)·역습 시발점(전진 배급)은 키퍼 패스 오차를 줄인다 */
      var kpb = pbOf(p);
      if (kpb.gkKick > 0 || kpb.gkDist > 0) { err *= (1 - clamp(kpb.gkKick + kpb.gkDist, 0, 0.30)); }
    }
    /* v74 — 상성 축별 패스 정확도: 측면 과부하는 크로스, 뒷공간 상성은 스루패스가 정확해진다 */
    if (type === 'cross' || type === 'cutback') { err *= (1 - V74.wingErr * muAxis(p.side, 'wing')); }
    /* v98 ③ — 크로스: 측면 크로스·컷백·프리킥 크로스의 정확도(오차)와 헤더 연결 질에 걸린다 */
    if (V98.on && V98.subOn && (type === 'cross' || type === 'cutback')) {
      err *= 2 - DS.subK(p.player, 'cro', 0.45);
      v98t.sub.cro += 1;
    }
    if (type === 'through') { err *= (1 - V74.throughErr * muAxis(p.side, 'space')); }
    /* 역습 상성 — 전환 창에서는 앞으로 찌르는 패스가 더 정확하다 */
    if (play.counterSide === p.side && (play.counterT || 0) > 0 && type !== 'cross') {
      err *= (1 - 0.15 * muAxis(p.side, 'counter'));
    }
    /* 두 줄 블록 상성: 상대가 자기 진영에서 빌드업할 때 전진 패스가 흔들린다 */
    (function () {
      var ob = muAxis(p.side === 'home' ? 'away' : 'home', 'block');
      if (ob > 0 && progressOf(p.side, p.y) < 0.45) { err *= (1 + V74.blockErr * ob); }
    })();
    if (type === 'through') {
      v61t.throughTry += 1;
      /* v54 — 미드필더 레전드 필살기: 🎯 마에스트로 킬패스 (라인을 가르는 정확한 원샷) */
      var msk = legendReady(p);
      if (msk && msk.group === 'MF') {
        legendFire(p, msk, '수비 라인을 가르는 원샷 스루패스를 꿽습니다');
        err *= 0.14;
        v54t.maestro[p.side] += 1;
      }
      tx = clamp(q.x + (q.baseX < 50 ? 2 : -2) + range(-err, err), q.zone.xMin, q.zone.xMax);
      ty = clamp(q.y + dir * (msk ? 15 : 11), q.zone.yMin, q.zone.yMax);
      q.throughRun = { x: tx, y: ty, t: 1.8 };
      bubble(p, '⚡ 스루패스!', '#9ff0c4', 1.3);
      muNote(p.side, 'space');
    } else if (type === 'cross') {
      /* v48 — 인플레이 공중 크로스: 박스 안 타깃에게 포물선으로 올리고 도착 시 공중 경합으로 해소 */
      if (airCrossOK(p, q)) {
        launchAirCross(p, q);
        return true;
      }
      tx = clamp(50 + (q.baseX - 50) * 0.3 + range(-4, 4), 34, 66);
      ty = attackGoalY(p.side) - dir * 12;
      q.throughRun = { x: tx, y: ty, t: 1.6 };
      bubble(p, '🎯 크로스!', '#ffd98a', 1.3);
      muNote(p.side, 'wing');
      say(U.josa(short(p.name), '이/가') + ' 측면에서 크로스를 올립니다!', 'normal');
    } else if (type === 'cutback') {
      /* v19 ① — 컷백: 터치라인에서 골문 앞으로 낮게 갈라 준다 */
      tx = clamp(50 + (q.baseX - 50) * 0.22 + range(-2, 2), 40, 60);
      ty = attackGoalY(p.side) - dir * 9.5;
      q.throughRun = { x: tx, y: ty, t: 1.2 };
      bubble(p, '↘ 컷백!', '#ffd98a', 1.1);
    } else if (type === 'wall') {
      /* v19 ① — 원투 리턴: 벽을 만들고 돌아 들어온 동료의 발 앞으로 */
      tx = clamp(q.x + q.vx * 0.18, 4, 96);
      ty = clamp(q.y + q.vy * 0.18, 4, WORLD_H - 4);
      bubble(p, '↩ 원투 리턴!', '#8ff0b6', 1.0);
    } else if (type === 'longkick') {
      /* v18 ① — GK 롱킥: 전방 미드필더·공격수 머리 위로, 오차를 찍어도 피치 안쪽
         v86 — 골킥 롱킥은 낙하 지점(opt.tx/opt.ty)을 직접 지정하고, 리시버는 그 지점으로 달린다. */
      var lkx = (typeof opt.tx === 'number') ? opt.tx : q.x;
      var lky = (typeof opt.ty === 'number') ? opt.ty : (q.y + dir * 5);
      tx = clamp(lkx + range(-err * 1.2, err * 1.2), 6, 94);
      ty = clamp(lky + range(-err * 0.6, err * 0.6), 6, WORLD_H - 6);
      q.throughRun = { x: tx, y: ty, t: (opt.meetT || 1.4) };
      bubble(p, '🥾 롱킥!', '#ffd98a', 1.2);
    } else if (type === 'switchLong') {
      /* v29 ① — 사이드 전환: 압박을 벗겨 반대편 터치라인 동료에게 크게 넘긴다 */
      tx = clamp(q.x + q.vx * 0.42 + range(-err * 0.7, err * 0.7), 3.5, 96.5);
      ty = clamp(q.y + q.vy * 0.42 + range(-err, err), 4, WORLD_H - 4);
      q.throughRun = { x: tx, y: ty, t: 1.5 };
      if (bubbleGateOK(p.side, 'switch', 3.2)) { bubble(p, '↔ 사이드 전환!', '#9fd8ff', 1.5); }
      v29t.switchTries += 1;
      v29t.lastSwitch = { min: minute(), from: p.name, to: q.name, side: p.side, done: false, ok: false };
      if (v29t.switches.length < 24) { v29t.switches.push(v29t.lastSwitch); }
      say('↔ 사이드 전환! ' + U.josa(short(p.name), '이/가') + ' 압박을 벗겨 반대편 ' +
        short(q.name) + '에게 크게 돌립니다.', 'tactic');
    } else if (type === 'switch') {
      tx = clamp(q.x + q.vx * 0.4 + range(-err, err), 4, 96);
      ty = clamp(q.y + q.vy * 0.4 + range(-err, err), 4, WORLD_H - 4);
      if (bubbleGateOK(p.side, 'switch', 3.2)) { bubble(p, '↔ 반대편으로!', '#9fd8ff', 1.2); }
    } else {
      tx = clamp(q.x + q.vx * 0.22 + range(-err, err) * 0.5, 3, 97);
      ty = clamp(q.y + q.vy * 0.22 + range(-err, err) * 0.5, 3, WORLD_H - 3);
      if (buffOf('tiki') > 0 && chance(0.5)) { bubble(p, '👟 원투패스!', '#8ff0b6', 1.1); }
    }
    /* v18 ④ — 일반 패스는 오차(err)를 적용한 뒤에도 피치 안쪽 안전 영역으로 클램프한다.
       (터치라인을 넘어가 스로인이 되던 v15~v17의 7% 고의 아웃을 없앴다.
        라인 밖으로 나가는 공은 '빗나간 슛'과 '경합·태클로 튕긴 공'뿐이다) */
    var txRaw = tx, tyRaw = ty;
    tx = clamp(tx, 4, 96);
    ty = clamp(ty, 4, WORLD_H - 4);
    if (tx !== txRaw || ty !== tyRaw) { v18t.passClamp += 1; }
    var dist = Math.hypot(tx - p.x, ty - p.y);
    /* v73 — 발끝을 떠나 시원하게 미끄러지는 속도: 계수 2.15 → 2.35, 상한 66 → 74.
       리시버 발밑에서 급하게 꺾지 않고 마지막에 부드럽게 감속한다. */
    speed = clamp(dist * 2.35, 34, 74 * PITCH_K) * (buffOf('tiki') > 0 ? V45.tikiSpeed : (buffOf('build') > 0 ? 1.08 : 1));
    /* v82 ① — 패스 템포: 빌드업은 느릿하게 굴러가고, 파이널 서드는 발끝을 떠나는 순간이 빠르다 */
    if (V82.on) {
      var v82pk = v82PassK(p.side);
      speed *= v82pk;
      var z82 = v82ZoneOf(p.side);
      v82t.passN[z82] += 1; v82t.passSpd[z82] += speed; v82t.passDist[z82] += dist;
    }
    /* v86 — 골킥 롱킥은 체공 시간을 직접 정한다: 하프라인까지 약 1초, 포물선 정점은 화면에서 읽힌다 */
    if (typeof opt.speed === 'number') { speed = opt.speed; }
    /* v82 ④ — 주고 뛰기 표식: 패스한 미드필더·공격수는 1.3초 안에 침투 후보가 된다 */
    if (V82.on && !isGK(p) && (isMidGroup(p) || isFwdGroup(p))) { p.passT = simTime; }
    /* v82 ④ — 컷백이 오버래핑에서 나왔는지 계측 */
    if (V82.on && type === 'cutback' && ((p.overlapT || 0) > 0 || (q.overlapT || 0) > 0)) { v82t.cutOverlap += 1; }
    /* v14 계측: 패스 종류별 카운트 */
    var bucket = type === 'through' ? 'through' : ((type === 'cross' || type === 'cutback') ? 'cross' : (type === 'switch' ? 'switch' : (type === 'longkick' ? 'long' : (dist > 25 ? 'long' : 'short'))));
    if (tele.pass[p.side]) { tele.pass[p.side][bucket] += 1; }
    if (tele.passDist[p.side]) { tele.passDist[p.side].sum += dist; tele.passDist[p.side].n += 1; }
    /* v19 ④ — 패스 연결망(from → to) 카운트: 경기 후 평균 포지션·패스맵에 쓰인다 */
    if (q && q.player && p.player) {
      var pn = passNet[p.side];
      var pkey = p.player.id + '|' + q.player.id;
      if (pn[pkey]) { pn[pkey].n += 1; pn[pkey].from = p.name; pn[pkey].to = q.name; }
      else { pn[pkey] = { from: p.name, to: q.name, fromId: p.player.id, toId: q.player.id, n: 1 }; }
    }
    /* v65 계측 — 패스맵: 출발·도착 좌표와 패스 종류(분산·좌우 비중 계산용) */
    if (q && p) {
      var plog = v65t.pass[p.side];
      if (plog.length < 4000) {
        plog.push({ f: p.name, t: q.name, x1: Math.round(p.x * 10) / 10, y1: Math.round(p.y * 10) / 10,
          x2: Math.round(q.x * 10) / 10, y2: Math.round(q.y * 10) / 10, k: type });
      }
      if (type === 'through') { v65t.route[p.side].through += 1; }
      if (type === 'cross' || type === 'cutback') { v65t.route[p.side].flank += 1; }
    }
    /* v20 ① 계측: 공이 실제로 어느 레인으로 갔는가 */
    if (p.side === 'home' && q) {
      var laneKey = q.x < 40 ? 'left' : (q.x > 60 ? 'right' : 'center');
      v20t.focusPass[laneKey] += 1;
    }
    /* v15 — 패스 출발 순간 오프사이드 판정 (스로인·골킥·코너 재개 패스는 면제) */
    if (ball.exempt) { ball.exempt = false; }
    else {
      var ofs = offsideCheck(q);
      if (v15) { v15.chk = (v15.chk || 0) + 1; if (ofs) { v15.behind = (v15.behind || 0) + 1; } }
      if (ofs) { flagOffside(q, ofs); }
    }
    /* v19b — 세트피스 재개 패스는 '공이 놓인 자리(origin)'에서 출발한다.
       일반 패스는 지금처럼 패서 발밑에서 시작한다. */
    if (origin && typeof origin.x === 'number' && typeof origin.y === 'number') {
      ball.x = clamp(origin.x, 0, WORLD_W);
      ball.y = clamp(origin.y, 0, WORLD_H);
    } else {
      ball.x = p.x;
      ball.y = p.y + goalDir(p.side) * 0.8;
    }
    /* v33 — 땅볼 패스는 지면을 따라 직선으로(짧은·전진·벽·컷백), 띄우는 공만 포물선
       v73 — 종류별 체공 시간배율(airK, 이동 시간 대비): 크로스 1.40(예리하게 내려꽂힘) ·
       스루 1.22(낮게 깔림) · 사이드 전환 1.45~1.55(크게 띄움). */
    var lofted = !(type === 'short' || type === 'progressive' || type === 'cutback' || type === 'wall');
    var arcH = type === 'cross' ? 1.40 : (type === 'through' ? 1.22 :
      (type === 'switchLong' ? 1.55 : (type === 'switch' ? 1.45 : 1.42)));
    if (typeof opt.arcH === 'number') { arcH = opt.arcH; }
    kickBall(p, tx, ty, speed, 'pass', opt.loose ? null : q, lofted ? 1 : 0, arcH);
    /* v29 ① — 전환 롱패스·크로스는 감기는 곡선 궤적, 스루패스는 침투 보정 */
    if (type === 'switchLong') { ball.bend = range(7, 11); ball.crossKind = 'switch'; }
    else if (type === 'switch') { ball.bend = range(3, 6); ball.crossKind = 'switch'; }
    else if (type === 'cross') { ball.bend = range(4, 7); ball.crossKind = 'cross'; }
    else if (type === 'through') { ball.crossKind = 'through'; }
    setPose(p, type === 'cross' || type === 'through' ? 'kick' : 'pass', 0.28);
    fxRing(p, type === 'through' ? '#9ff0c4' : (type === 'cross' ? '#ffd98a' : '#c8f169'), 0.62);
    fxPassWave(p, tx, ty, type === 'through' ? '#9ff0c4' : (type === 'cross' ? '#ffd98a' : '#c8f169'));
    if (type === 'cross' || type === 'through') { fxKickSwing(p, 1.1, '#fff2c0'); }
    fxPop(p, 0.22);
    ball.assist = p;
    ball.passFlag = true;              /* v18 ④ 계측: 이 공은 '패스'에서 나왔다 */
    stats.passes++;
    if (p.side === 'home') { charge(0.4 + (buffOf('tiki') > 0 ? 0.28 : 0) + (buffOf('build') > 0 ? 0.24 : 0)); }
    play.passLine = {
      x1: p.x, y1: p.y, x2: tx, y2: ty, t: 0.42, t0: 0.42,
      color: type === 'through' ? '#9ff0c4' : (type === 'cross' ? '#ffd98a' : '#c8f169')
    };
    if (chance(0.28)) {
      say(pick([
        U.josa(short(p.name), '이/가') + ' 간결하게 연결합니다.',
        U.josa(short(p.name), '의') + ' 정확한 전진 패스!',
        '패스 한 번에 수비 라인이 흔들립니다!',
        type === 'through' ? '수비 뒷공간으로 날카로운 스루패스!' : '중원에서 볼이 돌아갑니다.'
      ]), 'normal');
    }
    /* v19 ① — 원투(월 패스): 공격 진영에서 미드필더·공격수가 준 패스에, 준 선수가
       앞 공간으로 뛰어 들어가 리턴 패스를 노린다. 리시버가 잡는 순간 되돌려 준다. */
    oneTwo = null;
    /* v49 ③ — 2:1 원투(월) 패스: 패스한 선수가 제자리에 서지 않고 앞 빈 공간으로 침투하고,
       받은 동료가 쿨타임이 허락하면 바로 되돌려 찔러 준다(리턴은 wallReturn). */
    if (!isGK(p) && !ball.offside && (type === 'short' || type === 'progressive') &&
      progressOf(p.side, p.y) > 0.46 && v49GiveGoReady(p, q)) {
      var gapX = clamp(p.x + (q.x - p.x) * 0.22 + (50 - p.x) * 0.10, 5, WORLD_W - 5);
      var gapY = clamp(p.y + goalDir(p.side) * range(7, 12), 5, WORLD_H - 5);
      oneTwo = { passer: p, receiver: q, x: gapX, y: gapY, t: 1.75, v49: true };
      p.runTo = { x: gapX, y: gapY };
      p.runT = 1.65;
      v19t.wallTries += 1;
      v49t.oneTwoTry[p.side] += 1;
      v49Cool('giveGo', p.side, V49.giveGoCool);
      play.oneTwoLine = { x1: p.x, y1: p.y, x2: gapX, y2: gapY, t: 1.3, t0: 1.3, side: p.side };
      bubbleUnique(p, '🔁 원투!', '#8ff0b6', 1.1);
      v49Overlap(p);
    }
    /* v49 ② — 수비 라인 뒤로 찔러 준 스루패스가 '단독 1:1'이면 상대 키퍼가 튀어나온다 */
    if (type === 'through' && q) { v49SweepStart(q); }
    return true;
  }

  /* v19 ① — 원투 리턴: 벽 역할을 한 선수가 공간으로 빠져나왔고 마크가 없으면 되돌려 준다 */
  function wallReturn(rv, wt, force) {
    var p = wt.passer;
    if (!p || p.off || p === rv || ball.carrier !== rv) { return false; }
    if (wt.t <= 0) { return false; }
    if (!force) {
      if (isOffsidePos(p)) { return false; }
      var opp = nearestOpponent(p, 10);
      if (opp.player && opp.dist < 2.2) { return false; }
      if (Math.hypot(p.x - wt.x, p.y - wt.y) > 13) { return false; }
      if (!chance(wt.v49 ? V49.returnK : 0.62)) { return false; }
    }
    v19t.wallPass += 1;
    if (wt.v49) {
      /* v49 ③ — 2:1 완성: 벽이 되어 준 동료가 공을 받자마자 다시 찔러 준다 */
      v49t.oneTwo[rv.side] += 1;
      bubbleUnique(p, '🔁 원투 패스!', '#8ff0b6', 1.4);
      tacCall('🔁 원투 패스!', '#8ff0b6');
      say('🔁 원투 패스! ' + U.josa(short(p.name), '이/가') + ' 벽을 만들고 돌아 들어 ' +
        U.josa(short(rv.name), '의') + ' 리턴을 받습니다 — 수비가 둘만 남았습니다!', 'tactic');
      play.oneTwoLine = { x1: rv.x, y1: rv.y, x2: p.x, y2: p.y, t: 1.1, t0: 1.1, side: p.side, ret: true };
      p.runT = Math.max(p.runT || 0, 1.2);
      /* v65 ④ — 박스 2:1 원투의 마무리: 돌아온 공을 원터치로 때린다 */
      if (wt.box21) {
        p.oneT = simTime + 0.85;
        bubbleUnique(p, '💥 원투 슛!', '#ffe28a', 1.0);
      }
    } else {
      say('👟 원투 패스! ' + U.josa(short(p.name), '이/가') + ' 벽을 만들고 돌아 들어갑니다!', 'normal');
    }
    return kickPass(rv, p, 'wall');
  }

  /* v39 — 개인기 돌파(1:1 제치기). 유저 제보: "개인기 돌파가 거의 없음".
     decide() 3) 패스 분기(pressure < 6 || chance(0.72))가 거의 항상 이겨 드리블이 나오지 못했다.
     이제 공격수·윙어·AM 이 수비 한 명과 마주치면 스피드·테크닉·창의 성향으로 확률을 재고,
     성공하면 수비를 스턴시킨 뒤 공을 앞으로 밀어낸다(스파크·링·말풍선). */
  function dribbleSkill(p) {
    var st = (p.player && p.player.stats) || {};
    var spd = clamp((st.spd || 45) / 100, 0.2, 1);
    var tek = clamp((p.player && p.player.t ? p.player.t : 5) / 10, 0.1, 1);
    var bonus = 0;
    if (lockKeyOf(p) === 'crea') { bonus += 0.07; }
    if (p.player && p.player.skill === '결정력') { bonus += 0.03; }
    if (p.dribbleX != null) { bonus += 0.02; }
    /* v54 — 8대 스탯: 드리블(±5%p) */
    bonus += (DS.subK(p.player, 'drb', 0.24) - 1) * 0.20;
    /* v98 ③ — 드리블·몸싸움: 1:1 제치기 확률에 직접 걸린다 */
    if (V98.on && V98.subOn) {
      bonus += (DS.subK(p.player, 'drb', 0.30) - 1) * 0.55;
      bonus += (DS.subK(p.player, 'phy', 0.20) - 1) * 0.18;
      v98t.sub.drb += 1; v98t.sub.phy += 1;
    }
    /* v61 — 팬텀 드리블(평지) · 측면 돌파(터치라인·측면 포지션)
       — 수비를 제치는 돌파 확률에 직접 들어간다 */
    var dpb2 = pbOf(p);
    if (dpb2.phantom > 0) { bonus += dpb2.phantom; }
    if (dpb2.wing > 0 && (isWingerPos(p) || isWingbackPos(p) || Math.abs(p.x - 50) > 24)) { bonus += dpb2.wing; }
    return clamp(0.20 + spd * 0.34 + tek * 0.26 + bonus, 0.14, 0.85);
  }
  function beatMan(p, def) {
    var dir = goalDir(p.side);
    var side = def ? (p.x >= def.x ? 1 : -1) : (chance(0.5) ? 1 : -1);
    var burst = 1 + clamp(((p.player.stats || {}).spd || 45) / 130, 0, 0.6);
    p.dribbleX = clamp(p.x + side * range(7, 13) * burst, 4, 96);
    p.dribbleY = clamp(p.y + dir * range(10, 17), 3, WORLD_H - 3);
    p.dribbleT = 0.85;
    p.kind = 'dribble';
    p.skillT = Math.max(p.skillT || 0, 1.3);
    if (def) {
      def.stun = Math.max(def.stun || 0, 0.45);
      setPose(def, 'tackle', 0.35);
      if (def.mark === p) { def.mark = null; }
    }
    fxSparks(p.x, p.y, 9, '#ffe28a', 8);
    fxRing(p, '#ffe28a', 1.2);
    fxDust(p, 3, 1.1);
    bubble(p, '⚡ 개인기 돌파!', '#ffe28a', 1.4);
    say(U.josa(short(p.name), '이/가') + ' ' + pick([
      '개인기로 한 명을 제칩니다!', '발재간으로 수비를 뚫습니다!', '페인트 후 가속, 수비가 흔들립니다!'
    ]), 'normal');
    v39t.solo = (v39t.solo || 0) + 1;
    v39t.soloBy[p.side] = (v39t.soloBy[p.side] || 0) + 1;
  }

  /* v65 ③ — 아크 정면 타깃: 박스 바깥(18.9~23) 중앙에서 중거리를 때릴 수 있는 동료.
     측면 컷백이 골문 앞에만 몰리지 않고 아크로 빠져 중거리로 이어지게 한다. */
  function arcFrontTarget(p) {
    var best = null, bv = -1e9, i, q, d, open, v;
    var gy = attackGoalY(p.side);
    for (i = 0; i < players.length; i++) {
      q = players[i];
      if (q === p || q.side !== p.side || q.off || isGK(q)) { continue; }
      if (Math.abs(q.x - 50) > 20) { continue; }
      var distQ = Math.abs(q.y - gy);
      if (distQ < V54.boxD - 5 || distQ > V54.boxD + 9) { continue; }
      d = Math.hypot(q.x - p.x, q.y - p.y);
      if (d < 5 || d > 26) { continue; }
      if (isOffsidePos(q)) { continue; }
      open = nearestOpponent(q, 18).dist;
      if (open < 3.5) { continue; }
      v = open * 1.2 + (isMidGroup(q) ? 6 : 0) + (pbOf(q).longProb > 0 ? 9 : 0) + Math.random() * 3;
      if (v > bv) { bv = v; best = q; }
    }
    return best;
  }

  /* v65 ④ — 박스 안 2:1 짝: 바로 옆에서 원투 벽을 서 줄 동료 */
  function boxPairTarget(p) {
    var best = null, bv = -1e9, i, q, d, open, v;
    var gy = attackGoalY(p.side);
    for (i = 0; i < players.length; i++) {
      q = players[i];
      if (q === p || q.side !== p.side || q.off || isGK(q)) { continue; }
      var inBoxZone = Math.abs(q.y - gy) <= V54.boxD + 12;
      if (!inBoxZone && !q.boxSlot && progressOf(q.side, q.y) < progressOf(p.side, p.y) + 0.02) { continue; }
      if (Math.abs(q.x - p.x) > 24) { continue; }
      d = Math.hypot(q.x - p.x, q.y - p.y);
      if (d < 5 || d > 24) { continue; }
      if (isOffsidePos(q)) { continue; }
      open = nearestOpponent(q, 12).dist;
      if (open < 1.6) { continue; }
      v = open * 1.4 + (isFwdGroup(q) ? 5 : 0) + Math.random() * 3;
      if (v > bv) { bv = v; best = q; }
    }
    return best;
  }

  function dribble(p) {
    /* v18 ① — GK는 절대 드리블하지 않는다 (안전장치: 다른 경로로 불려도 막힌다) */
    if (isGK(p)) { v18t.gkDribble += 1; return; }
    var dir = goalDir(p.side);
    var opp = nearestOpponent(p, 9);
    var side = opp.player ? (p.x >= opp.player.x ? 1 : -1) : (chance(0.5) ? 1 : -1);
    p.dribbleX = p.x + side * range(3, 8);
    p.dribbleY = p.y + dir * range(6, 12) * PITCH_K;
    p.dribbleT = 0.55;
    /* v65 ① — 측면 자원은 공간이 열려 있으면 터치라인을 따라 내려가 크로스·컷백 각을 만든다 */
    if ((isWingerPos(p) || p.pos === 'LWB' || p.pos === 'RWB' || p.pos === 'LB' || p.pos === 'RB') &&
        progressOf(p.side, p.y) > 0.28 && nearestOpponent(p, 10).dist > 3.2) {
      var hugX = p.x < 50 ? 6.5 : 93.5;
      p.dribbleX = clamp(p.x + (hugX - p.x) * 0.5, 4, 96);
      p.dribbleY = clamp(p.y + dir * range(8, 13), 4, WORLD_H - 4);
      bubbleUnique(p, '↗ 측면 전개!', '#ffe28a', 0.9);
    }
    if (chance(0.5)) { bubble(p, '💨 돌파!', '#ffe28a', 1.0); }
    p.kind = 'dribble';
  }

  /* ───────────── v48 — 치고 들어가기 (중거리 슛 대신 박스 침투) ─────────────
     골문 12.5m 밖에서 공을 잡았을 때, 중거리 슛보다 먼저
     ① 1:1 돌파 ② 박스 침투 패스 ③ 측면 전개 ④ 전진 드리블을 시도한다.
     성공하면 박스 안 1:1 슈팅으로 이어져 '박스 안 슈팅 비중'이 올라간다. */
  function boxRunTarget(p, minProg) {
    var best = null, bv = -1e9, i, q, d, opn, v;
    var gy = attackGoalY(p.side);
    var minP = (typeof minProg === 'number') ? minProg : 0.80;
    for (i = 0; i < players.length; i++) {
      q = players[i];
      if (q === p || q.side !== p.side || q.off || isGK(q)) { continue; }
      if (progressOf(p.side, q.y) < minP) { continue; }        /* 박스 근처로 들어간 동료 */
      if (isOffsidePos(q)) { continue; }
      d = Math.hypot(q.x - p.x, q.y - p.y);
      if (d < 6 || d > 38) { continue; }
      opn = nearestOpponent(q, 20).dist;
      if (opn < 1.6) { continue; }
      v = opn * 1.15 - Math.abs(q.x - 50) * 0.16 - Math.abs(q.y - gy) * 0.12 +
        (isFwdGroup(q) ? 9 : 0) + (q.pos === 'AM' ? 4 : 0);
      if (v > bv) { bv = v; best = q; }
    }
    return best;
  }

  /* v54 — 타겟맨 레이오프: 등을 지고 받은 최전방이 돌아서지 않고 2선·측면 동료에게 떨군다.
     받은 동료는 곧바로 컷백·중거리·세컨볼로 이어진다(타겟맨의 본 역할). */
  function layOffTarget(p) {
    var dir = goalDir(p.side), best = null, bv = -1e9, i, q, d, open, back, v;
    for (i = 0; i < players.length; i++) {
      q = players[i];
      if (q === p || q.side !== p.side || q.off || isGK(q)) { continue; }
      d = Math.hypot(q.x - p.x, q.y - p.y);
      if (d < 6 * PITCH_K || d > 24 * PITCH_K) { continue; }
      back = (q.y - p.y) * dir;                     /* 뒤에 있는 동료 = 음수 */
      open = nearestOpponent(q, 22).dist;
      v = open * 1.3 + Math.abs(q.x - p.x) * 0.35 - Math.abs(d - 12 * PITCH_K) * 0.4 + (back < 4 * PITCH_K ? 6 : 0);
      if (mroleOf(q) === 'false9' || q.pos === 'AM' || q.pos === 'CM') { v += 6; }
      if (isWingerPos(q)) { v += 4; }
      if (v > bv) { bv = v; best = q; }
    }
    return bv > 8 ? best : null;
  }

  function driveForward(p, dist) {
    var dir = goalDir(p.side);
    var distOld = dist / PITCH_K;   /* v97 — 판단 거리는 120월드 기준 환산 */
    /* v48 — 박스로 파고드는 드리블: 남은 거리를 보고 5~8m 앞(박스 안)을 목표로 삼는다.
       (v47의 랜덤 6~11 전진은 20m 밖에서 한 번 몰면 12~16m에 그쳐 박스 안 결정이 나오지 않았다) */
    var step = (distOld > 24 ? range(11, 16) : clamp(distOld - range(4.5, 7.5), 3.5, 15)) * PITCH_K;   /* v97 — 120월드 기준 전진 폭을 월드에 맞춰 옮긴다 */
    p.dribbleX = clamp(p.x + range(-3.4, 3.4), 6, WORLD_W - 6);
    p.dribbleY = clamp(p.y + dir * step, 4, WORLD_H - 4);
    p.dribbleT = 0.78;
    p.driveT = distOld > 19 ? 0.62 : 0.52;        /* v48 — 드라이브가 결정에 끊기지 않게 유지되는 시간 */
    p.kind = 'dribble';
    v48t.drive += 1;
    bubbleUnique(p, '⚡ 치고 들어간다!', '#c8f169', 0.9);
    return true;
  }

  function penetrate(p, dist, pressure, opp) {
    var fwdGuy = isFwdGroup(p) || isWingerPos(p) || p.pos === 'AM' || p.pos === 'CF';
    var prog = progressOf(p.side, p.y);
    /* ① 정면 수비와 1:1 — 파고들어 제치면 박스 안 슈팅 각이 열린다 */
    if (fwdGuy && opp && opp.player && pressure < 15 && prog > 0.52) {
      var sk = dribbleSkill(p) * V48.driveK * (pressure < 5.2 ? 1.0 : 0.86);
      if (buffOf('counter') > 0 && trans.side === p.side) { sk += 0.12; }
      sk *= (1 - pbOf(opp).dribStop);
      /* v61 — 대인 마크: 내게 붙은 수비수가 마크 패시브를 들고 있으면 돌파가 더 어렵다 */
      if (pbOf(opp).markStop > 0 && opp.mark === p) {
        sk *= (1 - pbOf(opp).markStop);
        v61t.markWin += 1;
      }
      var skOK98 = chance(clamp(sk, 0.10, 0.70));
      if (V98.on && V98.subOn) { v98t.ab.dribTry[p.side] += 1; if (skOK98) { v98t.ab.dribOk[p.side] += 1; } }
      if (skOK98) {
        beatMan(p, opp.player);
        v48t.penetrate += 1;
        actionTimer = 0.2;
        return true;
      }
    }
    /* ② 박스 안으로 들어가는 동료에게 침투 패스 — 리시버가 실제로 박스 앞 공간으로 달린다 */
    var bt = boxRunTarget(p, 0.62);
    if (bt && chance(0.58)) {
      var gx = clamp(bt.x + range(-4, 4), 28, 72);
      var gy3 = clamp(attackGoalY(p.side) - goalDir(p.side) * range(7, 11), 4, WORLD_H - 4);
      if (kickPass(p, bt, 'through')) {
        bt.runTo = { x: gx, y: gy3 }; bt.runT = 1.35;
        bt.throughRun = { x: gx, y: gy3, t: 1.35 };
        v48t.penetrate += 1; v48t.boxPass += 1;
        actionTimer = 0.16;
        return true;
      }
    }
    /* ③ 폭이 비어 있으면 측면 전개로 박스 앞까지 */
    var wv = wideOutlet(p);
    /* v96d — 단독·오픈 찬스에서 때우기식 측면 패스 금지(골문보다 멀어지면 버린다) */
    if (wv && V96D.on && (carrierSolo || carrierOpen) && (wv.y - p.y) * goalDir(p.side) < V96D.killFwd) {
      wv = null; v96dt.wideBlocked += 1;
    }
    if (wv && chance(0.46)) {
      if (kickPass(p, wv, 'progressive')) { v48t.penetrate += 1; v48t.boxPass += 1; actionTimer = 0.18; return true; }
    }
    /* ④ 그래도 없으면 공을 몰고 전진 */
    v48t.penetrate += 1;
    return driveForward(p, dist);
  }

  /* 압박을 받을 때 안전한 백패스/원터치 옵션 */
  function backPass(p) {
    var dir = goalDir(p.side), best = null, bv = -1, i, q, d, back, open, v;
    var myProg96b = progressOf(p.side, p.y);
    /* v84 — 단독 찬스에서는 백패스를 아예 하지 않는다 (v96d — 오픈 찬스도 같다) */
    if (carrierSolo || (V96D.on && carrierOpen)) { v84t.soloBackTry += 1; return false; }
    /* v39 — 공격 3분의 1(골문 24 앞)에서는 백패스를 아예 하지 않는다.
       오픈 찬스에서도 공을 뒤로 돌려슴 유저 제보의 직접 원인이다. */
    if (Math.abs(p.y - attackGoalY(p.side)) < 24) { v39t.atkThirdBlocked += 1; return false; }
    /* v39c — 공격 진영에서는 정면 압박(2.6 이내)을 벗어나는 경우에만 백패스를 허용한다 */
    if (progressOf(p.side, p.y) > 0.50) {
      var esc = nearestOpponent(p, 9);
      if (!(esc.player && esc.dist < 2.6)) { v39t.atkHalfBlocked += 1; return false; }
    }
    /* v21 ② — 자기 진영에 오래 묶여 있으면 백패스를 잠근다 (CB·DM·GK 사이 돌리기 방지) */
    var stall = (ownHalfSide === p.side) ? ownHalfT : 0;
    if (stall > 2.6) { v21t.backPassBlocked += 1; return false; }
    for (i = 0; i < players.length; i++) {
      q = players[i];
      if (q === p || q.side !== p.side || q.off) { continue; }
      d = Math.hypot(q.x - p.x, q.y - p.y);
      if (d < 6 * PITCH_K || d > 24 * PITCH_K) { continue; }
      back = (q.y - p.y) * dir;                 /* 뒤쪽 = 음수 */
      /* v96d ③ — 공격 전개 깊이에서 자기 진영으로 되돌리는 백패스 후보는 버린다 */
      if (V96D.on && myProg96b > V96D.ownBackFrom && progressOf(p.side, q.y) < V96D.ownBackTo) {
        v96dt.backPathCand += 1; continue;
      }
      open = nearestOpponent(q, 22).dist;
      v = open * 1.4 - Math.abs(d - 12) * 0.5 + (back < 0 ? 8 : 0) - back * 0.2;
      /* 정체 중에는 앞쪽 동료만 남긴다 */
      if (stall > 1.6 && back > 0) { continue; }
      if (v > bv) { bv = v; best = q; }
    }
    if (!best || bv < 6) { return false; }
    return kickPass(p, best, 'short');
  }

  /* ─────────────────────────  v18 ① — 골키퍼 배급  ─────────────────────────
     v17까지 GK는 필드 플레이어와 같은 decide()를 타서 패스가 막히면 28% 확률로
     💨 돌파!(dribble)를 시도했다. v18은 GK를 decide() 상단에서 분리해 드리블을 구조적으로 막고,
     ① 좌우로 벌어진 CB·풀백·DM 숏패스 빌드업 ② 압박이 있거나 각이 없으면 전방 MF/FW 롱킥으로만 배급한다. */
  function gkShortTarget(p) {
    var best = null, bv = -1e9, i, q, d, open, v, prog;
    for (i = 0; i < players.length; i++) {
      q = players[i];
      if (q === p || q.side !== p.side || q.off || isGK(q)) { continue; }
      /* 빌드업 대상은 CB · 풀백/윙백 · DM — 최전방 공격수에게는 짧게 주지 않는다 */
      if (!(q.pos === 'CB' || q.pos === 'LB' || q.pos === 'RB' || q.pos === 'LWB' ||
        q.pos === 'RWB' || q.pos === 'DM')) { continue; }
      d = Math.hypot(q.x - p.x, q.y - p.y);
      if (d < 6 || d > 34) { continue; }
      open = nearestOpponent(q, 26).dist;
      prog = progressOf(p.side, q.y);
      /* 넓게 벌어질수록(좌우 각) · 상대가 멀수록 좋은 각 */
      v = open * 1.4 - Math.abs(d - 19) * 0.5 + Math.min(14, Math.abs(q.x - p.x) * 0.7);
      if (q.pos === 'CB') { v += 4; }
      v -= Math.max(0, 0.34 - prog) * 6;                /* 너무 깊게 내려선 CB는 감점 */
      v += Math.random() * 3;
      if (v > bv) { bv = v; best = q; }
    }
    return best;
  }
  /* v21 ② — 정체 탈출용 전진 타깃: 앞에 있고 마크가 덜 붙은 동료 */
  function forwardTarget(p) {
    var best = null, bv = -1e9, i, q, prog, open, d, ownProg = progressOf(p.side, p.y);
    for (i = 0; i < players.length; i++) {
      q = players[i];
      if (q === p || q.side !== p.side || q.off || isGK(q)) { continue; }
      d = Math.hypot(q.x - p.x, q.y - p.y);
      if (d < 7 || d > 46) { continue; }
      prog = progressOf(p.side, q.y);
      if (prog < ownProg + 0.06) { continue; }
      if (isOffsidePos(q)) { continue; }
      open = nearestOpponent(q, 24).dist;
      var v = prog * 50 + open * 1.2 + (isFwdGroup(q) ? 12 : 0) - d * 0.25 + Math.random() * 4;
      if (v > bv) { bv = v; best = q; }
    }
    return best;
  }

  function gkLongTarget(p) {    var best = null, bv = -1e9, i, q, prog, open, v;
    for (i = 0; i < players.length; i++) {
      q = players[i];
      if (q === p || q.side !== p.side || q.off || isGK(q)) { continue; }
      prog = progressOf(p.side, q.y);
      if (prog < 0.30) { continue; }                    /* 전방에 서 있는 선수만 */
      /* v25c (M3) — 골키퍼 롱킥은 오프사이드 위치에 선 선수를 노리지 않는다.
         (후방에서 걷어낸 볼이 라인 밖 최전방에 걸려 우리 오프사이드가 급증했다) */
      if (isOffsidePos(q)) { continue; }
      open = nearestOpponent(q, 26).dist;
      v = prog * 42 + open * 1.1 + (isFwdGroup(q) ? 14 : (isMidGroup(q) ? 6 : 0)) + Math.random() * 4;
      if (v > bv) { bv = v; best = q; }
    }
    return best;
  }
  function gkDistribute(p) {
    var opp = nearestOpponent(p, 30);
    var press = opp.player ? opp.dist : 30;
    var shortT = gkShortTarget(p);
    var longT = gkLongTarget(p);
    var qpb = pbOf(p);
    /* v61 — 역습 시발점·스위퍼 키퍼: 압박이 없어도 전방으로 빠르게 길게 전개한다 */
    if ((qpb.gkDist > 0 || qpb.gkCounter > 0) && longT &&
      chance(clamp(0.30 + qpb.gkDist + qpb.gkCounter * 0.25, 0, 0.85))) {
      if (kickPass(p, longT, 'longkick')) {
        v18t.gkLong += 1;
        bubble(p, '🚀 빠른 전개!', '#ffc07a', 1.2);
        if (p.side === 'home') { tacCall('🚀 빠른 전개!', '#ffc07a'); }
        return true;
      }
    }
    /* ① 문전까지 압박이 들어오면 각을 재지 않고 바로 롱킥 */
    if (press < 7 || !shortT) {
      if (longT && kickPass(p, longT, 'longkick')) {
        v18t.gkLong += 1;
        bubble(p, '🥾 롱킥!', '#ffd98a', 1.1);
        return true;
      }
    }
    /* ② 좌우로 벌어진 CB·풀백·DM에게 숏패스 빌드업 */
    if (shortT && kickPass(p, shortT, 'short')) {
      v18t.gkShort += 1;
      bubble(p, '🧤 빌드업', '#bfe8ff', 1.0);
      return true;
    }
    /* ③ 각이 없으면 전방 MF/FW 방향 롱킥 */
    if (longT && kickPass(p, longT, 'longkick')) {
      v18t.gkLong += 1;
      bubble(p, '🥾 롱킥!', '#ffd98a', 1.1);
      return true;
    }
    /* ④ 둘 다 없으면(극히 드묾) 전방으로 안전하게 걷어낸다 */
    var cy = attackGoalY(p.side);
    ball.x = p.x; ball.y = p.y;
    kickBall(p, clamp(p.x + range(-20, 20), 8, 92), cy - goalDir(p.side) * range(30, 55), 58, 'pass', null, 1);
    v18t.gkClear += 1;
    bubble(p, '🥾 걷어낸다!', '#ffd98a', 1.1);
    return true;
  }

  /* v35 — 중앙 밀집 시 넓게 열린 동료(윙어·윙백·풀백)를 찾는다 */
  function centerCrowd(p) {
    var n = 0, i, q;
    for (i = 0; i < players.length; i++) {
      q = players[i];
      if (q.side === p.side || q.off) { continue; }
      if (Math.abs(q.x - p.x) < 14 && Math.abs(q.y - p.y) < 18) { n += 1; }
    }
    return n;
  }
  function wideOutlet(p) {
    var i, q, best = null, bv = 0, d, open, wOut, prog, v;
    var crowd = centerCrowd(p);
    for (i = 0; i < players.length; i++) {
      q = players[i];
      if (q === p || q.side !== p.side || q.off || isGK(q)) { continue; }
      wOut = Math.abs(q.x - 50);
      if (wOut < 29 + (p.side === 'home' && ctacWing() < 0 ? 3 : 0)) { continue; }
      d = Math.hypot(q.x - p.x, q.y - p.y);
      if (d < 13 || d > 48) { continue; }
      open = nearestOpponent(q, 24).dist;
      if (open < 6.5) { continue; }
      /* v96d ③ — 공격 전개 깊이에서 자기 진영으로 되돌리는 측면 전개는 버린다
         (호진님: "공격을 하다가 내 진영으로 백패스를 하는것도 웃겨") */
      if (V96D.on) {
        var wpP96 = progressOf(p.side, p.y), wpQ96 = progressOf(p.side, q.y);
        if (wpP96 > V96D.ownBackFrom && wpQ96 < V96D.ownBackTo) { v96dt.wideBlocked += 1; continue; }
        /* v96d ① — 단독·오픈 찬스에서는 골문보다 뒤로 빼는 측면 패스도 버린다 */
        if ((carrierSolo || carrierOpen) && (q.y - p.y) * goalDir(p.side) < -V96D.killFwd) { continue; }
      }
      prog = progressOf(p.side, q.y);
      if (prog < 0.40 || isOffsidePos(q)) { continue; }
      v = open * 1.1 + prog * 16 + (Math.abs(p.x - 50) < 17 && crowd >= 3 ? 12 : 0)
        + (d > 26 ? 5 : 0) + Math.random() * 3;
      /* v38 — 커스텀 측면 비중과 창의형 성향이 넓은 동료의 가치를 올린다 */
      if (p.side === 'home') { v += ctacWing() * 10; }
      if ((p.side !== 'home' || touch.focus === 'balance')) { v -= laneBalance(p.side) * ((q.x - 50) / 50) * 30; }
      if (lockKeyOf(p) === 'crea') { v += 4; }
      if (lockKeyOf(q) === 'crea' || lockKeyOf(q) === 'fight') { v += 2; }
      if (v > bv) { bv = v; best = q; }
    }
    return best;
  }

  /* v66 QA — 크로스 존 폭을 잠시 바꿔 A/B 비교(999 = 사실상 해제) */
  M.qaCrossX = function (v) { V66.zoneX = (typeof v === 'number') ? v : 21; return V66.zoneX; };
  /* v66 QA — 컷인 후 슛 보정을 끄고 켜서 A/B (0 = 끔) */
  M.qaCutShot = function (v) { V66.cutinShotK = (typeof v === 'number') ? v : 0.92; return V66.cutinShotK; };

  /* ═════════════ v66 ① — 크로스 존(사각지대) 판정 ═════════════
     골라인 쪽 측면에서 골문이 좁게만 보이는 자리를 '크로스 존'으로 본다.
     여기서는 발 슈팅을 막고 컷백·크로스·안쪽 컷인으로 이어 간다(호진님 지시). */
  function crossZoneOf(p, dist) {
    if (!p || isGK(p)) { return 0; }
    var wide = Math.abs(p.x - 50);
    if (wide <= V66.zoneX) { return 0; }
    var d = (typeof dist === 'number') ? dist : Math.abs(p.y - attackGoalY(p.side));
    if (d > V66.zoneY || d < V66.zoneEdgeY) { return 0; }
    return 1;
  }
  /* 빈 골문 — 상대 골키퍼가 없거나 골라인에서 크게 벗어나 있으면 골문이 비었다 */
  function emptyNetAhead(p) {
    var gk = goalkeeper(p.side === 'home' ? 'away' : 'home');
    if (!gk || gk.off) { return true; }
    if (gk.recoverT > 0) { return true; }
    return Math.abs(gk.y - ownGoalY(gk.side)) > V66.emptyNetGk;
  }
  /* 크로스 존에서 컷백·크로스를 받을 동료 — 박스 안(골문 18.9 이내)에서 가장 열린 선수 */
  function crossZoneMate(p) {
    var best = null, bv = -1e9, i, q, d, opn, qd, v;
    var gy = attackGoalY(p.side);
    for (i = 0; i < players.length; i++) {
      q = players[i];
      if (q === p || q.side !== p.side || q.off || isGK(q)) { continue; }
      qd = Math.abs(q.y - gy);
      if (qd > V54.boxD + 3.0) { continue; }
      if (Math.abs(q.x - 50) > 26) { continue; }
      d = Math.hypot(q.x - p.x, q.y - p.y);
      if (d < 4.5 || d > 34) { continue; }
      opn = nearestOpponent(q, 16).dist;
      v = opn * 1.2 - qd * 0.5 - Math.abs(q.x - 50) * 0.35 + (isFwdGroup(q) ? 8 : 0) +
        (isOffsidePos(q) ? -6 : 5) + Math.random() * 3;    /* v66 — 오프사이드 위치면 감점만 */
      if (v > bv) { bv = v; best = q; }
    }
    return best;
  }

  function decide() {
    var p = ball.carrier;
    if (!p) { return; }
    /* v96d — 이번 판단의 찬스 플래그는 매번 새로 잡는다(다른 경로에서 읽을 때 옛 값이 남지 않게) */
    carrierSolo = false; carrierOpen = false;
    /* v18 ① — GK는 이 함수의 나머지 분기를 타지 않는다 (드리블 금지) */
    if (isGK(p)) {
      v18t.gkDecision += 1;
      if (gkDistribute(p)) { actionTimer = 0.42 + Math.random() * 0.22; return; }
      v18t.gkClear += 1;
      actionTimer = 0.5;
      return;
    }
    /* v65 ④ — 박스 2:1 원투: 벽이 된 동료가 바로 돌려준다 */
    if (oneTwo && oneTwo.box21 && ball.carrier === oneTwo.receiver && oneTwo.t > 0) {
      if (wallReturn(ball.carrier, oneTwo, true)) { actionTimer = 0.10; return; }
      oneTwo = null;
    }
    /* v65 ③ — 아크 정면에서 받아 곧바로 중거리 (받은 자리가 아크 정면이면 이 한 방) */
    if (p.arcShotT && simTime < p.arcShotT) {
      p.arcShotT = 0;
      var aR = Math.abs(p.y - attackGoalY(p.side));
      if (aR > 14 && aR < 30 && !crossZoneOf(p, aR) && chance(V65.arcShotK)) {
        v65t.route[p.side].arc += 1;
        bubbleUnique(p, '💥 아크 중거리!', '#ffe28a', 1.0);
        shoot(p, aR);
        return;
      }
    }
    /* v65 ③ — 아크 정면에서 받은 첫 터치 중거리 슛 */
    if (p.oneArc && simTime < p.oneArc) {
      p.oneArc = 0;
      var aDist = Math.abs(p.y - attackGoalY(p.side));
      if (aDist > 6 && aDist < 32 && !crossZoneOf(p, aDist) && chance(p.arcShotT && simTime < p.arcShotT ? 0.88 : V65.arcShotK)) {
        v65t.route[p.side].arc += 1;
        v65t.lastArc[p.side] = simTime;
        bubbleUnique(p, '💥 아크 중거리!', '#ffe28a', 1.0);
        shoot(p, aDist);
        return;
      }
    }
    /* v54 — 컷백 원터치: 박스 안에서 받자마자 때린다 */
    if (p.oneT && simTime < p.oneT) {
      p.oneT = 0;
      var od = Math.abs(p.y - attackGoalY(p.side));
      /* v66 — 크로스 존(사각지대)에서 받은 원터치는 슛이 아니라 컷백/크로스로 이어 간다 */
      if (od < 13.5 && !crossZoneOf(p, od) && chance(V54.cutShot)) {
        v54t.cutShot[p.side] += 1;
        p.oneFinT = simTime + 0.4;            /* v66 — 컷백 원터치 마무리 표식 */
        shoot(p, od);
        return;
      }
    }
    /* v49 ④ — 리드 팀의 시간 끌기: 코너 부근에서 무리한 슛·모험 패스 대신 볼을 지키고
       안전한 짧은 패스로 시간을 태운다(태클로 공을 잃을 위험은 그대로 남는다). */
    if (p.wasteT > 0) {
      var wdir = goalDir(p.side);
      p.dribbleX = clamp(p.x < 50 ? 6.5 : 93.5, 4, 96);
      p.dribbleY = clamp(p.y + wdir * 2.4, 5, WORLD_H - 5);
      p.dribbleT = 0.7;
      p.kind = 'dribble';
      actionTimer = 0.5;
      if (p.wasteT < 1.0 && chance(0.45)) {
        var safeT = null, safeD = 999, si, sq, sd, sf;
        for (si = 0; si < players.length; si++) {
          sq = players[si];
          if (sq === p || sq.side !== p.side || sq.off || isGK(sq)) { continue; }
          sd = Math.hypot(sq.x - p.x, sq.y - p.y);
          if (sd < 4 || sd > 16) { continue; }
          if (nearestOpponent(sq, 8).dist < 2.2) { continue; }
          sf = (p.y - sq.y) * wdir;
          if (sf < -1) { continue; }
          if (sd < safeD) { safeD = sd; safeT = sq; }
        }
        if (safeT && kickPass(p, safeT, 'short')) {
          bubbleUnique(p, '⏳ 볼 키핑', '#bfe8ff', 1.0);
          actionTimer = 0.34;
          return;
        }
      }
      return;
    }
    var dist = Math.abs(p.y - attackGoalY(p.side));
  var distOld = dist / PITCH_K;   /* v97 — 판단 거리는 120월드 기준으로 환산해 기존 문턱값 그대로 */
    var opp = nearestOpponent(p, 40);
    var pressure = opp.player ? opp.dist : 40;
    /* v84 — 단독 찬스(1:1 · 전방 돌파): 골문까지 슈팅 라인이 열려 있으면 백·횡 패스를 막고
       전진 드리블·슛을 먼저 고른다. (호진님: "수비가 없는데 왜 뒤로 빼?") */
    var laneV84 = goalLaneClear(p, dist);
    var soloNow = V84.on && dist < V84.soloDist && progressOf(p.side, p.y) > 0.52 && laneV84.clear;
    carrierSolo = soloNow;
    var tac = effTactic(p.side);
    var sty = styleOf(p.side);
    /* v39 — 공격 3분의 1과 오픈 찬스. 유저 제보: 최전방이 수비 없는 오픈 찬스에서도
       백패스/원터치로 공을 돌려슴 ("슈팅을 안 하고 뒤로 뺴는" 현상).
       dist < 24 = 골문 24단위 앞(공격 3분의 1), pressure 는 가까운 수비수까지의 거리다. */
    var inAtkThird = distOld < 24;
    var openChance = distOld < 22 && Math.abs(p.x - 50) < 22 && pressure > 2.5;
    carrierOpen = openChance && V96D.on;      /* v96d — 패스 후보·백패스 금지에 함께 걸린다 */
    if (soloNow) { v84t.solo += 1; v96dt.solo += 1; }
    if (carrierOpen) { v96dt.open += 1; }
    if (openChance) { v39t.openChance[p.side] += 1; }
    v39t.zone[p.side][bandOf(distOld)] += 1;
    /* v39 — 전력차 체감: 크게 열세인 팀은 압박을 받으면 전개를 이어 가지 못하고 걷어낸다.
       (OVR +20 이면 점유율·패스 전개에서 확실히 밀린다. 강팀에는 걸지 않는다) */
    var gapNow = gapOf(p.side);
    /* v45 — 터치라인 성향의 걷어내기 성향: 수비적 지시면 자기 진영에서 압박을 받으면 안전하게 걷어내고,
       총공세는 거의 걷어내지 않고 짧게 연결한다(고위험–고보상). */
    var clearK = (p.side === 'home' && progressOf('home', p.y) < 0.46) ? (TOUCH_CLEAR[touch.mentality] || 0) : 0;
    var clearUrge = (gapNow < -12 ? clamp((-gapNow - 12) * 0.05, 0, 0.34) : 0) + clearK;
    /* v69 ① — 수적 열세면 압박을 받을 때 무리하게 돌리지 않고 걷어내는 판단이 는다 */
    if (V69.on && numAdvOf(p.side) < 0 && pressure < 10) { clearUrge += V69.shortClear; }
    if (pressure < 9 && clearUrge > 0 && chance(clearUrge)) {
      var cyC = attackGoalY(p.side);
      ball.x = p.x; ball.y = p.y;
      kickBall(p, clamp(p.x + range(-26, 26), 8, 92), cyC - goalDir(p.side) * range(34, 58), 56, 'pass', null, 1);
      if (bubbleUnique(p, '🥾 걷어낸다!', '#ffd98a', 1.0)) { v39t.weakClear = (v39t.weakClear || 0) + 1; }
      actionTimer = 0.5;
      return;
    }
    /* v20 ② — 윙어의 롤·주발: 인버티드는 안으로 접어 슛, 전통 윙어는 폭을 지켜 크로스 */
    var invW = isInverted(p);
    var tradW = isTraditionalWinger(p);
    /* v21 ② — 이 팀이 자기 진영에서 공을 돌린 시간 */
    var stallNow = (ownHalfSide === p.side) ? ownHalfT : 0;
    var shootRange = 28 + (tac === 'attack' ? 4 : 0) + (p.side === 'home' && buffOf('longshot') > 0 ? V45.longRange : 0) + (sty.shootBias - 1) * 14;
    /* v39c — 전력차가 크면 블록 앞에서도 슛을 연다 */
    if (gapOf(p.side) >= 12) { shootRange += Math.min(6, (gapOf(p.side) - 12) * 0.5); }
    if (p.side === 'home' && buffOf('atk') > 0) { shootRange += 4; }
    if (invW) { shootRange += 5; }                       /* 하프스페이스에서 바로 때릴 수 있다 */
    shootRange *= PITCH_K;                               /* v97 — 위 값들은 120월드 기준(골문까지 거리)이다 */

    var inBox = dist < V54.boxD;
    var inSix = dist < V54.sixD;
    var pbD = pbOf(p);
    v48t.diag.dec += 1;
    if (inBox) { v48t.diag.boxDec += 1; } else if (distOld < 24) { v48t.diag.nearDec += 1; }

    /* ═════════ v66 ① — 크로스 존(사각지대): 슛 금지 → 컷백 · 크로스 · 안쪽 컷인 ═════════
       골라인 쪽 측면(|x−50| > 21)에서 골문이 좁게만 보이는 자리다. 여기서 발 슛을 때리던
       v65까지의 비현실적인 장면을 없애고, 실제 축구처럼 ① 골문 앞 컷백 ② 공중 크로스
       ③ 안쪽 컷인 드리블로 이어 간다. (예외: 골키퍼가 비어 있는 5m 이내 빈 골문) */
    var cz = crossZoneOf(p, dist);
    if (cz) {
      v66t.zone[p.side] += 1;
      /* 예외 — 골키퍼가 나가 있고 골문이 비었으면 5m 앞에서 그냥 밀어 넣는다 */
      if (dist < V66.emptyNetD && emptyNetAhead(p) && chance(V66.emptyK)) {
        v66t.empty += 1; v48t.diag.boxShotTry += 1; v39t.act[p.side].shot += 1;
        p.v66empty = simTime + 0.3;              /* 계측 — 허용된 빈 골문 슛 */
        shoot(p, dist);
        return;
      }
      var czMate = crossZoneMate(p);
      if (czMate) { v66t.mate[p.side] += 1; }
      /* ① 컷백 — 골문 앞으로 낮게 깔아 준다. 받는 동료는 원터치로 마무리한다 */
      if (czMate && chance(V66.cutK)) {
        v66t.cutTry[p.side] += 1;
        if (kickPass(p, czMate, 'cutback')) {
          v66t.cut[p.side] += 1;
          v19t.cutback += 1; v35t.cutback[p.side] += 1; v54t.cutback[p.side] += 1;
          czMate.oneShot = { until: simTime + 1.6, by: p.name };
          ball.v66cut = simTime + 1.8; ball.v66cutSide = p.side;   /* v66 — 누가 받든 한 박자 원터치 */
          bubbleUnique(p, p.x < 50 ? '→ 사각지대 컷백!' : '← 사각지대 컷백!', '#ffd98a', 1.2);
          actionTimer = 0.14;
          return;
        }
        v66t.cutFail[p.side] += 1;
      }
      /* ② 공중 크로스 — 박스로 들어가는 동료에게 올려 헤더·발리로 마무리한다 */
      if (czMate && chance(V66.crossK)) {
        v66t.crossTry[p.side] += 1;
        if (kickPass(p, czMate, 'cross')) {
          v66t.cross[p.side] += 1;
          v35t.cross[p.side] += 1;
          bubbleUnique(p, '🎯 골문 앞 크로스!', '#ffd98a', 1.2);
          actionTimer = 0.16;
          return;
        }
        v66t.crossFail[p.side] += 1;
      }
      /* ③ 안쪽 컷인 — 각을 만들러 골문 중앙 쪽으로 크게 접는다(골라인으로 더 파고들지 않는다).
         같은 선수가 연달아 컷인만 하지 않도록 2.2초 쿨타임을 두고, 쿨타임 중에는
         아래의 정상 전개(패스·드리블)로 넘긴다. */
      if (!p.czCutT || simTime > p.czCutT) {
        p.czCutT = simTime + V66.cutinCool;
        v66t.cutin[p.side] += 1;
        p.dribbleX = clamp(p.x + (50 - p.x) * V66.cutinK, 7, 93);
        p.dribbleY = clamp(p.y + goalDir(p.side) * range(0.5, 3.0), 5, WORLD_H - 5);
        p.dribbleT = 0.58;
        p.kind = 'dribble';
        p.czShotT = simTime + V66.cutinShotT;      /* 접어 들어간 뒤 각이 열리면 바로 때린다 */
        bubbleUnique(p, '↩ 안쪽 컷인', '#9fd8ff', 1.0);
        actionTimer = 0.34;
        return;
      }
      v66t.cutinCool += 1;
      /* v96d ① — 컷인 쿨타임에 걸린 단독·오픈 찬스: 옆·뒤로 돌리지 않고 골문 쪽(중앙)으로 접어 들어간다 */
      if (V96D.on && (soloNow || openChance) && laneV84.clear) {
        if (soloNow) { v96dt.soloDrive += 1; } else { v96dt.openDrive += 1; }
        p.dribbleX = clamp(p.x + (50 - p.x) * 0.55, 7, 93);
        p.dribbleY = clamp(p.y + goalDir(p.side) * range(1.2, 3.4), 5, WORLD_H - 5);
        p.dribbleT = 0.55;
        p.kind = 'dribble';
        actionTimer = 0.34;
        return;
      }
    }

    /* v54 — 포처: 박스 안에서 공을 받으면 주우지 않고 원터치로 때린다(골문 앞에서만 사는 공격수) */
    if (mroleOf(p) === 'poacher' && distOld < 13.5 && !cz && chance(0.62)) {
      v54t.poachShot[p.side] += 1;
      shoot(p, dist);
      return;
    }
    /* v54 — 타겟맨: 골문을 등지고 받았으면 돌아서지 않고 2선에 떨군다(레이오프 → 컷백·세컨볼)
       v96d — 단독·오픈 찬스에서는 떨구지 않고 때린다(뒤로 떨구는 패스가 찬스를 날렸다) */
    if (mroleOf(p) === 'target' && distOld < 24 && progressOf(p.side, p.y) > 0.58 && pressure < 6.2 &&
        !(V96D.on && (soloNow || carrierOpen)) && chance(V54.targetHold)) {
      var lay = layOffTarget(p);
      if (lay && kickPass(p, lay, 'wall')) {
        v54t.targetLay[p.side] += 1;
        bubbleUnique(p, '💪 등지고 떨군다!', '#e5c07a', 1.0);
        actionTimer = 0.12;
        return;
      }
    }
    /* v48 — 중거리 예외 3가지: 롱샷 전술 카드 · 중거리 장인 패시브 · 완전히 열린 오픈 찬스 */
    var longCard = (p.side === 'home' && buffOf('longshot') > 0);
    var longMaster = pbD.longProb > 0;
    var openFree = distOld < 22 && Math.abs(p.x - 50) < 22 && pressure > 9;
    /* v48 — 공격수가 아주 넓게 비어 있을 때(수비 9 이상)만 '중거리 슛을 강제'하는 오픈 찬스로 본다.
       v47은 5.5만 넘어도 0.92로 올려, 15~30m 슈팅의 대부분이 이 예외로 나갔다. */
    /* 1.0) v48 — 치고 들어가기.
       v47까지 골문 15~30m에서 슈팅의 94%가 나갔고 박스 안 슈팅은 2%뿐었다.
       골문 12.5m 밖에서 정면 압박이 아주 타이트하지 않으면(2.2 이상) 바로 중거리 슛을
       차지 않고 ① 1:1 돌파 ② 박스 침투 패스 ③ 측면 전개 ④ 전진 드리블을 먼저 시도한다. */
    if (distOld >= V48.penMin && !inBox && dist < shootRange && pressure >= V48.penPress &&
        !longCard && !longMaster && !openFree &&
        !(V96D.on && soloNow && distOld <= V96D.soloSureD) &&   /* v96d — 단독 찬스는 치고 들어가기보다 슛 */
        chance(clamp(V48.penK * (0.85 + dribbleSkill(p) * 0.4) * (distOld < 20 ? 1.55 : 1), 0.18, 0.90))) {
      v48t.penetrateTry += 1;
      if (penetrate(p, dist, pressure, opp)) { return; }
    }
    /* v65 ④ — 받자마자 2:1: 박스 부근에서 공을 받았고 곁에 동료가 있으면 벽패스로 수비를 지운다 */
    if (p.box21Mate && simTime < (p.box21T || 0) && !(V96D.on && (soloNow || carrierOpen))) {
      var m21 = p.box21Mate;
      p.box21Mate = null;
      if (m21 && !m21.off && m21.side === p.side &&
          Math.hypot(m21.x - p.x, m21.y - p.y) < 22 &&
          simTime - v65t.lastBox21[p.side] > V65.box21Cool && chance(0.62)) {
        if (kickPass(p, m21, 'short')) {
          var gx21b = clamp(m21.x + (p.x - m21.x) * -0.1 + range(-2, 2), 36, 64);
          var gy21b = clamp(attackGoalY(p.side) - goalDir(p.side) * range(9, 13), 4, WORLD_H - 4);
          oneTwo = { passer: p, receiver: m21, x: gx21b, y: gy21b, t: 1.5, v49: true, box21: true };
          p.runTo = { x: gx21b, y: gy21b }; p.runT = 1.45;
          v65t.lastBox21[p.side] = simTime;
          v65t.route[p.side].box21 += 1;
          play.oneTwoLine = { x1: p.x, y1: p.y, x2: gx21b, y2: gy21b, t: 1.1, t0: 1.1, side: p.side };
          bubbleUnique(p, '🔁 박스 2:1!', '#8ff0b6', 1.1);
          actionTimer = 0.10;
          return;
        }
      }
    }
    /* v65 ④ — 박스 안 2:1 원투: 박스 앞에서 박스 안 동료에게 넣고, 그 동료가 벽이 되어 돌려준다.
       받은 쪽은 원터치로 때린다. (박스 안에서 공을 잡았을 때만 보던 v48~v64의 원투를
       '박스로 들어가는 마지막 패스' 구간까지 넓혀, 실제 2:1 장면이 경기마다 나오게 했다) */
    if (dist < V54.boxD + 12 && progressOf(p.side, p.y) > 0.58 && pressure < V65.box21Press &&
        simTime - v65t.lastBox21[p.side] > V65.box21Cool &&
        !(V96D.on && (soloNow || carrierOpen)) &&
        v65t.route[p.side].box21 < 6 && chance(V65.box21K)) {
      v65t.try[p.side].box21 += 1;
      var mate21 = boxPairTarget(p);
      if (mate21) { v65t.try[p.side].box21Mate += 1; }
      if (mate21 && kickPass(p, mate21, 'short')) {
        var gx21 = clamp(mate21.x + (p.x - mate21.x) * -0.15 + range(-2, 2), 36, 64);
        var gy21 = clamp(attackGoalY(p.side) - goalDir(p.side) * range(8, 12), 4, WORLD_H - 4);
        oneTwo = { passer: p, receiver: mate21, x: gx21, y: gy21, t: 1.5, v49: true, box21: true };
        p.runTo = { x: gx21, y: gy21 }; p.runT = 1.45;
        v65t.lastBox21[p.side] = simTime;
        v65t.route[p.side].box21 += 1;
        play.oneTwoLine = { x1: p.x, y1: p.y, x2: gx21, y2: gy21, t: 1.1, t0: 1.1, side: p.side };
        bubbleUnique(p, '🔁 박스 2:1!', '#8ff0b6', 1.1);
        actionTimer = 0.12;
        return;
      }
    }
    /* v65 ③ — 컷백 → 아크 정면 중거리: 박스 측면에서 골문 각이 없으면 아크로 낮게 깔아 준다 */
    if (inBox && Math.abs(p.x - 50) > 11 && dist < V54.boxD && pressure < V65.box21Press &&
        !(V96D.on && soloNow) &&
        simTime - v65t.lastArc[p.side] > V65.arcCool && chance(V65.arcK)) {
      v65t.try[p.side].arc += 1;
      var arcT = arcFrontTarget(p);
      if (arcT && kickPass(p, arcT, 'short')) {
        v65t.try[p.side].arcPass += 1;
        arcT.oneArc = simTime + 1.7;
        arcT.arcShotT = simTime + 1.5;
        arcT.runTo = { x: arcT.x, y: attackGoalY(arcT.side) - goalDir(arcT.side) * (V54.boxD + 2) };
        arcT.runT = 1.3;
        v65t.lastArc[p.side] = simTime;
        bubbleUnique(p, '↩ 컷백 패스', '#ffd98a', 1.1);
        actionTimer = 0.12;
        return;
      }
    }
    /* v65 ③ — 아크 정면 중거리: 박스 바로 앞(아크)에서 공을 잡고 앞이 열려 있으면 중거리를 노린다.
       (측면 컷백이 아크로 빠지면 이 한 방으로 이어지고, 스스로 아크까지 몰고 와서도 때린다) */
    if (dist > V54.boxD - 3.5 && distOld < 27 && Math.abs(p.x - 50) < 20 && pressure > 3.5 &&
        simTime - v65t.lastArc[p.side] > V65.arcCool && chance(V65.arcDirectK)) {
      v65t.route[p.side].arc += 1;
      v65t.lastArc[p.side] = simTime;
      v65t.try[p.side].arc = (v65t.try[p.side].arc || 0) + 1;
      bubbleUnique(p, '💥 아크 중거리!', '#ffe28a', 1.0);
      shoot(p, dist);
      return;
    }
    /* 1) 슛 — v66: 크로스 존(사각지대)에서는 발 슛을 하지 않는다
       v96d: 단독 찬스(soloNow)면 슛 사거리(기본 28) 밖 28~34 구간에서도 슛 판단을 탄다 */
    if ((dist < shootRange || (V96D.on && soloNow)) && !cz) {
      /* v21 ① — 박스 안·1:1·하프스페이스의 명확한 찬스는 주저 없이 때린다.
         (예전에는 근접 압박(pressure<2.2)이면 0.45배로 깎여 찬스가 패스로 샜다) */
      /* v48 — 중거리 기본 확률 대폭 하향 (박스 안 1.0 · 11.5~15.5 0.48~0.58 ·
         15.5~22 0.15~0.22 · 22+ 0.06~0.09). 무의미한 중거리 남발을 막는 핵심이다. */
      var pShot;
      if (inBox) {
        /* v54 — 박스 안(골문 18.9 이내): 가까울수록 1.0, 박스 경계에서 0.66 */
        pShot = 0.66 + clamp((V54.boxD - dist) / 12.5, 0, 1) * 0.34;
        if (inSix) { pShot = 1.0; }
      } else if (distOld < 26) { pShot = V48.shotMid[0] + clamp((26 - distOld) / 7.0, 0, 1) * (V48.shotMid[1] - V48.shotMid[0]); }
      else { pShot = V48.shotFar[0] + clamp((31 - dist) / 5.0, 0, 1) * (V48.shotFar[1] - V48.shotFar[0]); }
      pShot *= sty.shootBias;
      /* v39 — 전력차가 확실히 드러나게: OVR 1당 1.8% (OVR +20 = +36%, 하한 0.6/상한 1.5) */
      (function () {
        var gS = gapOf(p.side), aS = Math.abs(gS);
        pShot *= clamp(1 + (gS >= 0 ? 1 : -1) * (0.008 * aS + 0.0009 * aS * aS), 0.6, 1.7);
        /* v39c — 확실히 강한 팀은 블록 앞에서도 과감히 때린다 (찬스 물량) */
        if (gS >= 12) { pShot += Math.min(0.14, (gS - 12) * 0.012); }
        /* v44 — 전력 우위 팀의 슈팅 빈도(+5 → +6%, +10 → +12%, +20 → +24% 상한) */
        pShot *= shotFreqK(p.side);
      })();
      /* v38 — 라커룸 성향: 승부욕형은 더 과감하게 때리고, 같은 성향 시너지도 슈팅을 민다 */
      pShot *= (1 + lockVal(p, 'shoot') + synOf(p.side, 'fight'));
      /* v42 — 중거리 장인(먼 거리 슛 시도) · 후반 승부사 · 감독 [공격 전개] */
      if (distOld > 19) { pShot += pbD.longProb; }
      /* v48 — 예외: 롱샷 카드·중거리 장인은 중거리 시도를 살려 둔다 (카드 체감 유지) */
      if (longCard) { pShot = Math.max(pShot, distOld < 18 ? 0.78 : (distOld < 24 ? 0.50 : 0.34)); v48t.longKept[p.side] += 1; }
      if (longMaster) { pShot = Math.max(pShot, distOld < 19 ? 0.56 : 0.38); v48t.longKept[p.side] += 1; }
      if (minute() >= 70) { pShot += pbD.lateAcc * 0.6; }
      if (p.side === 'home') { pShot += (v42cfg.mgrShotProb || 0); }
      if (pressure < 2.2 && !inBox && distOld > 15) { pShot *= 0.7; }
      /* v74 — 상대가 두 줄로 내려앉으면 슈팅 각 자체가 없다(5백·로우 블록) */
      if (distOld < 30) { pShot *= 1 - 0.10 * muBlockK(p.side === 'home' ? 'away' : 'home'); }
      if (inBox && pressure > 3) { pShot += 0.10; }        /* 골문 앞에서 마크가 비었을 때 */
      if (p.side === 'home' && (buffOf('atk') > 0 || buffOf('longshot') > 0)) { pShot += V45.atkShot * cardK(p.side); }
      if (invW && distOld < 21) { pShot += 0.10; }           /* 컷인 후 강한 발 슈팅 */
      /* v39 — 오픈 찬스는 주저 없이 때린다 (박스 안 1.0 · 근거리 0.92).
         1.5) 원터치·백패스로 새던 찬스를 구조적으로 막는 핵심 분기다. */
      if (p.side === 'home' && buffOf('false9') > 0 && distOld < 26) { pShot += 0.13 * cardK(p.side); }
      if (p.side === 'home' && buffOf('target') > 0 && (p.pos === 'ST' || p.pos === 'CF') && pressure < 5) { pShot += 0.16 * cardK(p.side); }
      if (p.side === 'home' && buffOf('counter') > 0) { pShot += 0.10 * cardK(p.side); }
      /* v74 — 5백 역습 상성: 전환 창에서는 한 번 더 과감히 때린다 */
      if (play.counterSide === p.side && (play.counterT || 0) > 0) { pShot += 0.20 * muAxis(p.side, 'counter'); }
      if (p.side === 'home' && buffOf('roar') > 0) { pShot *= 1.08; }
      /* v40 — 하프타임 팀 토크: 격려는 집중력을, 침착은 마무리 선택을, 다그치기는 후반 초반 슈팅 물량을 민다 */
      if (p.side === 'home' && talk) {
        /* v113 — 선택지 표의 마무리 계수(사기)만 얹는다 */
        var _te2 = talkEng();
        if (_te2 && _te2.shotK !== 1 && talkWin(_te2)) { pShot *= _te2.shotK; }
      }
      /* v48 — 오픈 찬스라도 '완전히 열린'(수비 9 이상) 경우에만 중거리 슛을 강제한다 */
      if (openChance && (inBox || pressure > 9)) { pShot = Math.max(pShot, inBox ? 1.0 : 0.86); }
      /* v45 — 터치라인 성향이 슈팅 시도에도 직접 걸린다 (총공세 > 공격 > 균형 > 수비)
         v44까지는 라인 높이·침투 인원만 바뀌어 "지시를 바꿔도 슈팅 수가 그대로"였다. */
      if (p.side === 'home') {
        pShot *= TOUCH_SHOT[touch.mentality] || 1;
      }
      /* v66 — 사각지대에서 안쪽으로 접어 들어온 직후, 각이 열렸으면 주저 없이 때린다
         (사각지대 발 슛을 없앤 대신 실제 축구의 '컷인 후 슛'으로 마무리한다) */
      if (p.czShotT && simTime < p.czShotT) {
        p.czShotT = 0;
        pShot = Math.max(pShot, inBox ? V66.cutinShotK : (distOld < 22 ? 0.45 : pShot));
        v66t.cutinShot[p.side] += 1;
      }
      /* v84 — 단독 찬스는 주저 없이 때린다. (박스 안이면 사실상 100%) */
      /* v96d ② — 26 안에서는 거의 확정 슛, 26 밖(26~34)은 무리한 장거리 대신
         전진 드라이브로 거리를 좁혀 26 안에서 확실히 때린다(헛발 장거리 난사 방지). */
      if (soloNow) {
        if (V96D.on && distOld > V96D.soloDriveD && !longCard && !longMaster) {
          if (!chance(V96D.soloFarShotK)) {
            v96dt.soloDrive += 1;
            driveForward(p, dist);
            actionTimer = 0.20;
            return;
          }
          pShot = Math.max(pShot, V96D.soloFarShot);
        } else {
          pShot = Math.max(pShot, inBox ? 1 : (distOld <= V96D.soloSureD ? V96D.soloSure : V84.soloShot));
        }
      }
      /* v96d ② — 오픈 찬스: 골문 앞 20 안에서 슛 라인이 열려 있으면 한 번 더 과감히 */
      if (V96D.on && openChance && !soloNow && distOld < V96D.openShotD && laneV84.clear) {
        pShot = Math.max(pShot, V96D.openShot);
        v96dt.openShot += 1;
      }
      v48t.shotTry[p.side] += 1;
      if (inBox) { v48t.diag.boxShotTry += 1; }
      if (chance(pShot)) {
        if (soloNow) { v84t.soloShot += 1; }
        if (inBox || pressure > 3.5) { v21t.clearShots += 1; }
        if (openChance) { v39t.openShots[p.side] += 1; }
        v39t.act[p.side].shot += 1;
        shoot(p, dist);
        return;
      }
    }
    /* 1.2) v19 ① — 전환 창: 역습·직선 팀은 탈취 직후 한 번 더 세로로 찌른다
       v39 — 하이프레스 역습 카드는 전환 종류와 상관없이 이 창을 연다 */
    if (trans.side === p.side && (trans.kind === 'vertical' || (p.side === 'home' && buffOf('counter') > 0)) &&
        progressOf(p.side, p.y) > 0.28 && chance(p.side === 'home' && buffOf('counter') > 0 ? 0.75 : 0.4)) {
      if (transitionThrough(p)) { actionTimer = 0.16; return; }
    }
    /* 1.4) v39 — 개인기 돌파: 공격수·윙어·AM 이 수비 한 명과 마주치면 과감하게 제친다.
       (패스로만 공을 돌리던 흐름에 1:1 돌파를 섞어 슈팅·크로스 찬스를 연다) */
    var soloPos = isFwdGroup(p) || isWingerPos(p) || p.pos === 'AM' || p.pos === 'CF';
    if (soloPos && progressOf(p.side, p.y) > 0.30 && pressure > 1.3 && pressure < 14) {
      v39t.soloTry = (v39t.soloTry || 0) + 1;
      /* 붙어 있으면(5.2 이내) 정면 승부, 조금 떨어져 있으면(5.2~14) 파고들어 제치기 */
      var soloChance = dribbleSkill(p) * (pressure < 5.2 ? 1 : 0.72);
      if (buffOf('counter') > 0 && trans.side === p.side) { soloChance += 0.16; }
      /* v42 — 마주친 수비의 [철벽 수비] 패시브는 돌파 확률을 깎는다 */
      if (opp && opp.player) { soloChance *= (1 - pbOf(opp).dribStop); }
      var soloOK98 = chance(soloChance);
      if (V98.on && V98.subOn) {
        v98t.ab.dribTry[p.side] += 1;
        if (soloOK98) { v98t.ab.dribOk[p.side] += 1; }
      }
      if (soloOK98) { beatMan(p, opp.player); actionTimer = 0.2; return; }
    }

    /* 1.5) 원터치 — 압박이 강하면 무작정 뺏기지 않고 가까운 동료에게 넘긴다
       v21 ② — 자기 진영 정체 중에는 이 안전 패스도 막는다
       v39 — 공격 3분의 1(dist<24)에서는 백패스로 찬스를 흘리지 않는다. */
    /* v39c — 공격 진영(진행도 50% 초과)에서는 '정면 압박 탈출'(pressure < 2.4)일 때만 원터치 백패스.
       (v39는 3분의 1만 막아서 24~50 구간에서 뒤로 돌리는 패스가 계속 터졌다) */
    var atkHalfBackBlock = progressOf(p.side, p.y) > 0.50 && pressure >= 2.4;
    if (atkHalfBackBlock) { v39t.atkHalfBlocked += 1; }
    if (!soloNow && !inAtkThird && !atkHalfBackBlock && stallNow < 2.4 && pressure - (sty.shortBias > 0 ? 0.6 : 0) < 3.4 && chance(0.55 + clamp(sty.shortBias * 0.09, 0, 0.25))) {
      v39t.backPassTry[p.side] += 1;
      if (backPass(p)) { v39t.backPassOk[p.side] += 1; v39t.act[p.side].back += 1; actionTimer = 0.14; return; }
    }

    /* 1.8) v35 — 중앙이 붐비면 폭으로: 대각선·횡 전환 패스로 반대편 윙어를 살린다.
       (가운데만 두드리던 공격 흐름을 양 사이드로 벌리는 장면) */
    var stallCent = Math.abs(p.x - 50) < 17;
    if ((stallCent && centerCrowd(p) >= 3) || (p.x < 34 || p.x > 66)) {
      var wOut = wideOutlet(p);
      /* v84 — 단독 찬스에서 옆으로 벌리는 패스는 '전진'일 때만 (골문까지 열린 길을 버리지 않는다)
         v96d — 오픈 찬스까지 넓혔고, 기준도 '골문에 4 이상 가깝다'로 조인다 */
      if ((soloNow || carrierOpen) && wOut && (wOut.y - p.y) * goalDir(p.side) < (V96D.on ? V96D.killFwd : 6)) {
        wOut = null;
        if (V96D.on) { v96dt.wideBlocked += 1; }
      }
      if (wOut && chance(clamp(0.55 + ctacWing() * 0.14 + (lockKeyOf(p) === 'crea' ? 0.05 : 0), 0.3, 0.82))) {
        var farSide = Math.abs(wOut.x - p.x) > 24;
        if (kickPass(p, wOut, farSide ? 'switchLong' : 'progressive')) {
          v39t.act[p.side].wide += 1;
          v35t.diagonal += 1; v35t.switchPass[p.side] += 1;
          bubble(p, farSide ? '↔ 사이드 전환!' : '↗ 측면 전개', '#c8f169', 1.2);
          actionTimer = 0.18;
          return;
        }
      }
    }

    /* 2) 측면 크로스 · 컷백 — 크로스 성향이 강한 감독은 더 넓고 더 자주 올린다
       v20 ② — 전통 윙어는 더 자주 올리고, 인버티드 윙어는 안으로 접어 연결한다 */
    var xBias = sty.crossBias * (tradW ? 1.3 : (invW ? 0.45 : 1));
    var deepWide = (p.x < 30 + (xBias - 1) * 6 || p.x > 70 - (xBias - 1) * 6) ||
      (progressOf(p.side, p.y) > 0.74 && (p.x < 34 || p.x > 66));
    /* v48 — 박스로 들어가는 동료가 있으면 폭이 조금 덜 깊어도 공중 크로스를 올린다(인플레이 헤더의 입구) */
    var airT = boxRunTarget(p, 0.66);
    if ((play.stage === 'wide' || play.stage === 'final' ||
        (Math.abs(p.x - 50) > 26 && progressOf(p.side, p.y) > 0.62) ||
        (Math.abs(p.x - 50) > 22 && progressOf(p.side, p.y) > 0.55)) &&
        deepWide && distOld < 38 + Math.max(0, xBias - 1) * 4) {
      v48t.diag.crossBlock += 1;
      if (airT) { v48t.diag.boxT += 1; }
      if (airT && Math.abs(p.x - 50) > 20 && chance(clamp(V48.airCross * xBias, 0.20, 0.85))) {
        v48t.diag.airTry += 1;
        v65t.route[p.side].flank += 1;
        launchAirCross(p, airT);
        return;
      }
      var box = bestBoxTarget(p.side);
      /* v19 ① — 측면 오버래핑 팀의 컷백: 터치라인 끝에서 골문 앞으로 낮게 자른다
         v54 — 박스 안 슈팅을 늘리는 핵심 입구. 컷백 확률을 올리고(0.18→0.30 · 깊은 측면 0.40→0.62),
         받는 동료가 박스 안에서 **원터치 슛**으로 마무리하도록 표식을 남긴다. */
      var deepFlank = p.x < 16 || p.x > 84;
      /* v65 ③ — 컷백 → 아크 정면: 박스가 붐비면 골문 앞 대신 아크로 낮게 깔아 중거리로 잇는다 */
      if (simTime - v65t.lastArc[p.side] > V65.arcCool && chance(V65.arcK)) {
        v65t.try[p.side].arc += 1;
        var arcT2 = arcFrontTarget(p);
        if (arcT2 && kickPass(p, arcT2, 'short')) {
          v65t.try[p.side].arcPass += 1;
          arcT2.oneArc = simTime + 1.7;
          arcT2.arcShotT = simTime + 1.5;
          arcT2.runTo = { x: arcT2.x, y: attackGoalY(arcT2.side) - goalDir(arcT2.side) * (V54.boxD + 2) };
          arcT2.runT = 1.3;
          v65t.lastArc[p.side] = simTime;
          bubbleUnique(p, '↩ 컷백 패스', '#ffd98a', 1.1);
          actionTimer = 0.12;
          return;
        }
      }
      var cutF = sty.key === 'wingplay' ? 0.74 : (deepFlank ? V54.cutKDeep : V54.cutK);
      if (box && chance(cutF)) {
        if (kickPass(p, box, 'cutback')) {
          v19t.cutback += 1; v35t.cutback[p.side] += 1; v54t.cutback[p.side] += 1;
          box.oneShot = { until: simTime + 1.6, by: p.name };
          bubble(p, p.x < 50 ? '→ 컷백!' : '← 컷백!', '#ffd98a', 1.2);
          return;
        }
      }
      if (box && distOld < 36 + Math.max(0, xBias - 1) * 4 && chance(clamp(0.88 * xBias, 0.22, 0.99))) {
        if (kickPass(p, box, 'cross')) { v35t.cross[p.side] += 1; bubble(p, p.x < 22 ? '→ 크로스!' : '← 크로스!', '#ffd98a', 1.2); return; }
      }
      if (passBall(p)) { return; }
    }
    /* 2.5) v21 ② — 정체 탈출: 오래 자기 진영에서만 돌았다면 앞으로 밀어붙인다 */
    if (stallNow > 3.4) {
      var ft = forwardTarget(p);
      if (ft && kickPass(p, ft, 'longkick')) {
        v21t.stallBreak += 1;
        v21t.stallLong += 1;
        v21t.forwardPass += 1;
        bubble(p, '⚡ 전진!', '#ffd98a', 1.0);
        return;
      }
      /* 받을 곳도 없으면 앞으로 직접 돌파한다 */
      p.dribbleX = clamp(p.x + range(-4, 4), 6, WORLD_W - 6);
      p.dribbleY = p.y - goalDir(p.side) * range(9, 14) * PITCH_K;
      p.dribbleT = 0.55;
      p.kind = 'dribble';
      v21t.stallBreak += 1;
      return;
    }
    /* 3) 패스 */
    /* v96d ① — 단독·오픈 찬스: 골문 앞 킬패스를 못 찾으면 뒤·옆으로 돌리지 않고 골문으로 전진한다 */
    if (V96D.on && (soloNow || carrierOpen)) {
      if (passBall(p)) { v39t.act[p.side].pass += 1; return; }
      if (soloNow) { v96dt.soloDrive += 1; } else { v96dt.openDrive += 1; }
      driveForward(p, dist);
      actionTimer = 0.22;
      return;
    }
    if (pressure < 6 || chance(0.72)) {
      if (passBall(p)) { v39t.act[p.side].pass += 1; return; }
    }
    /* 4) 드리블 */
    v39t.act[p.side].drib += 1;
    dribble(p);
  }
  /* v19 ④ — 슛 카운트·xG 누적을 한 곳으로 (일반 슛·세트피스 헤더·PK 모두) */
  function countShot(side, xg) {
    if (side === 'home') { goalStats.homeShots++; homeXg += xg; }
    else { goalStats.awayShots++; awayXg += xg; }
  }
  function shoot(p, dist, fin) {
  var distOld = dist / PITCH_K;   /* v97 — 판단 거리는 120월드 기준으로 환산해 기존 문턱값 그대로 */
    /* v98 ⑦ — 키패스: 슛으로 이어진 패스(크로스·스루·컷백)를 준 선수에게 기여를 남긴다 */
    if (ball.assist && ball.assist !== p && ball.assist.rt) { ball.assist.rt.kp += 1; }
    var gy = attackGoalY(p.side);
    /* v66 계측 — 발 슛 위치. 크로스 존(사각지대)에서 나간 발 슛은 0 이어야 한다
       (헤더·발리·아크로바틱 같은 공중 마무리는 크로스의 결과라 제외) */
    /* v66 — 컷백·사각지대 크로스를 받은 원터치 마무리인가(사각지대 발 슛을 없앤 대신
       실제 축구의 마무리 루트로 득점을 되돌리는 보정). 한 번 읽고 지운다. */
    var v66oneFin = !!(p.oneFinT && simTime < p.oneFinT);
    if (v66oneFin) { p.oneFinT = 0; v66t.oneFin += 1; }
    if (!fin) {
      var wz = Math.abs(p.x - 50), dz = Math.abs(p.y - gy);
      v66t.foot[p.side] += 1;
      if (wz > V66.zoneX) { v66t.wideFoot[p.side] += 1; }
      if (crossZoneOf(p, dz) && !(p.v66empty && simTime < p.v66empty)) { v66t.crossShot += 1; }
      if (v66t.log.length < V66.logMax) {
        v66t.log.push({ s: p.side, x: Math.round(p.x * 10) / 10, y: Math.round(p.y * 10) / 10,
                        d: Math.round(dz * 10) / 10, w: Math.round(wz * 10) / 10 });
      }
    }
    /* v54 — 박스 안 슈팅 비중 계측(모든 슛 경로가 이 함수를 지난다). 박스 깊이는 V54.boxD(≈16.5m) */
    v54t.shot[p.side] += 1;
    if (dist < V54.boxD) { v54t.boxShot[p.side] += 1; v21t.boxShots += 1; }
    /* v53까지의 \"박스 안(11.5 이하)\" 기준도 함께 센다 — 버전 간 비교용(6야드~스팟 근접) */
    if (distOld < 11.6) { v54t.boxTight[p.side] += 1; }
    /* v54 — 공격수 레전드 필살기: ⚡ 캐논 감아차기 */
    var lsk = null, lk = legendReady(p);
    if (lk && lk.group === 'FW' && distOld < 24 && chance(0.62)) {
      lsk = lk;
      legendFire(p, lk, '황금 궤적으로 골문을 감아 찹니다');
    }
    var longshot = distOld > 19 || (p.side === 'home' && buffOf('longshot') > 0);
    var acc = 0.50 + p.player.stats.atk / 520 + ((p.side === 'home' ? formFactor : formFactorAway) - 1) * 0.9;    /* v33 — 팀 전력차가 결정력에 그대로 드러나게 (OVR 1당 0.5%p) */
    /* v54 — 8대 스탯: 결정력이 실제 마무리에 걸린다(±2%p) */
    var finK = DS.subK(p.player, 'fin', V98.on && V98.subOn ? 0.40 : 0.24);
    acc += (finK - 1) * (V98.on && V98.subOn ? 0.30 : 0.16);
    if (V98.on && V98.subOn) { v98t.sub.fin += 1; }
    if (lsk) { acc += V54.legendShotAcc; }
    /* v54 — Lv.5 마일스톤: 경기 내 활약도 소폭 상승 */
    if (p.player && p.player.lv5) { acc += 0.008; }
    /* v48 — 인플레이 헤더·발리·아크로바틱은 발 슈팅보다 정확도가 낮다(종류별 보정) */
    if (fin) { acc += (fin.acc || 0); }
    (function () {
      var gA = gapOf(p.side), aA = Math.abs(gA);
      acc += (gA >= 0 ? 1 : -1) * (0.005 * aA + 0.0004 * aA * aA);
    })();
    var qk = qualityK(p.side);
    /* v20 ② — 주발: 강발 쪽에서 치면 파워, 반대쪽에서는 감아차기(정확·약간 느림) */
    var fs = footSideOf(p);
    var sideNow = p.x >= 50 ? 'R' : 'L';
    var fit = fs === 'B' ? 'both' : (fs === sideNow ? 'strong' : 'curl');
    if (fit === 'strong') { acc += 0.05; }
    else if (fit === 'curl') { acc += 0.015 - (longshot ? 0.045 : 0); }
    else { acc += 0.025; }
    if (fit === 'curl' && longshot) { v20t.shots.weakLong += 1; }
    if (p.side === 'home' && (buffOf('atk') > 0 || buffOf('longshot') > 0)) { acc += V45.atkAcc * cardK(p.side); }
    if (p.side === 'home' && buffOf('false9') > 0 && distOld < 26) { acc += 0.10 * cardK(p.side); }
    if (p.side === 'home' && buffOf('target') > 0 && (p.pos === 'ST' || p.pos === 'CF')) { acc += 0.10 * cardK(p.side); }
    if (p.side === 'home') { acc += mfx('shoot') * 0.008 + mfx('atk') * 0.004; }
    acc -= distOld * 0.005;
    /* v42 — 전용 패시브(후반 승부사·중거리 장인·골문 앞 여우) · 감독 사격 코치 · 상대 골문 잠금 */
    var pb = pbOf(p);
    if (minute() >= 70) { acc += pb.lateAcc; }
    if (longshot) { acc += pb.longAcc; }
    if (distOld < 18) { acc += pb.boxAcc; }
    /* v61 — 공중전 지배자(헤더 정확도) · 슈퍼 서브(후반 투입 결정력) */
    if (fin && (fin.kind === 'header' || fin.kind === 'dive')) { acc += pb.headAcc; }
    if (pb.subFin > 0 && p.subbedIn != null && minute() >= 60) { acc += pb.subFin; }
    if (p.side === 'home') { acc += (v42cfg.mgrAcc || 0); }
    else { acc -= (v42cfg.oppAccCut || 0); }
    /* v107 — 스페셜 비서 메인 [슈팅] : 지정 포지션 선수의 슛 정확도 */
    acc += secLv(p, 'shoot') * 0.006;
    /* v25c (B1) — 박스 안 결정력: 가까운 슛은 골문으로 향할 확률을 조금 더 준다 */
    if (distOld < 11.5) { acc += 0.05; }
    /* v39 — 득점 상향: 경기당 0.96골 · 0:0 48.6%을 1.9~2.5골 · 0:0 15% 이하로 끌어올린다.
       (슛 자체도 늘었지만 마무리가 너무 무뎌 xG 대비 실제 득점이 모자랐다) */
    acc += V39_ACC;
    if (v66oneFin) { acc += V66.oneFinAcc; }          /* v66 — 컷백 원터치 */
    if (axesOf(p.side)) { acc += Math.min(3, roleSynOf(p.side)) * 0.008; }
    if (p.side === 'home' && buffOf('jokersub') > 0 && minute() >= 45) { acc += 0.11 * cardK(p.side); }
    if (p.side === 'home' && buffOf('jokersub') > 0 && minute() >= 60) { acc += 0.05 * cardK(p.side); }
    if (p.side === 'home' && buffOf('roar') > 0) { acc += 0.06 * cardK(p.side); }
    if (p.side === 'home' && buffOf('invert') > 0) { acc += 0.05 * cardK(p.side); }
    /* v53 — 주 포지션이 아니면 마무리 정확도가 떨어진다(인접 -4~7%p · 비적성 -12~18%p · 딴 자리 -20~26%p) */
    if (p.aptPen) { acc += p.aptPen.acc; }
    /* v78 — 폼: 슛 감각(절정 +1.8%p · 깊은 슬럼프 -2.1%p) */
    if (p.formK && p.formK !== 1) { acc += (p.formK - 1) * 0.30; v78t.shotN += 1; v78t.shotK += p.formK; }
    /* v84 — 좋은 찬스는 골문으로: 박스 안에서 마크가 비었거나 단독 찬스면 온타깃 확률을 올린다.
       (v83까지는 박스 1:1에서도 40%가량이 옆으로 벗어나 '노골' 장면이 잦았다) */
    var oppS = nearestOpponent(p, 22);
    var openS = (!oppS.player) || oppS.dist > 2.6;
    var soloS = V84.on && dist < V84.soloDist && progressOf(p.side, p.y) > 0.52 && goalLaneClear(p, dist).clear;
    if (dist < V54.boxD && openS) { acc += V84.boxAcc; }
    if (soloS) { acc += V84.soloAcc; }
    var onTarget = chance(clamp(acc, 0.2, V84.accCap));
    if (V98.on && V98.subOn) {
      v98t.ab.shotTry[p.side] += 1;
      if (onTarget) { v98t.ab.shotOn[p.side] += 1; }
    }
    if (qaShotForce && typeof qaShotForce.onTarget === 'boolean') { onTarget = qaShotForce.onTarget; }
    var xg = clamp(0.62 * Math.exp(-distOld / 11) + p.player.stats.atk / 2600, 0.02, 0.52) * qk * V39_XG;
    if (distOld < 11.5) { xg += 0.075; }
    if (fit === 'strong') { xg += 0.015; }
    else if (fit === 'curl') { xg += 0.005; }
    /* v42 — 패시브/감독 스킬/타워 룰의 결정력 보정 */
    if (minute() >= 70) { xg += pb.lateXg; }
    if (longshot) { xg += pb.longXg; }
    if (distOld < 18) { xg += pb.boxXg + (p.side === 'home' ? (v42cfg.mgrBoxXg || 0) : 0); }
    /* v107 — 스페셜 비서 메인 [슈팅] : 지정 포지션 선수의 xG */
    xg += secLv(p, 'shoot') * 0.008;
    /* v61 — 공중전 지배자(헤더 xG) · 트랜지션(역습 창 결정력) · 슈퍼 서브(후반 투입) */
    if (pb.headXg > 0 && fin && (fin.kind === 'header' || fin.kind === 'dive')) { xg += pb.headXg; }
    if (pb.transXg > 0 && play.counterSide === p.side && (play.counterT || 0) > 0) { xg *= 1 + pb.transXg; }
    /* v74 — 5백 역습 상성: 역습 창의 한 방은 결정력이 오른다 / 중앙 점유 상성: 중앙 슛 xG */
    if (play.counterSide === p.side && (play.counterT || 0) > 0 && muAxis(p.side, 'counter') > 0) {
      xg *= 1 + V74.counterXg * muAxis(p.side, 'counter');
      muNote(p.side, 'counter');
    }
    if (muAxis(p.side, 'center') > 0 && Math.abs(p.x - 50) < 20 && distOld < 26) {
      xg += V74.centerXg * muAxis(p.side, 'center');
    }
    if (pb.subFin > 0 && p.subbedIn != null && minute() >= 60) { xg *= 1 + pb.subFin * 0.8; }
    if (p.side === 'away') { xg -= (v42cfg.oppXgCut || 0) * 0.30; }
    if (p.side === 'home' && v42cfg.rule && v42cfg.rule.xg) { xg *= v42cfg.rule.xg; }
    v20t.shots[fit] += 1;
    if (p.side === 'home' && buffOf('atk') > 0) { xg += V45.atkXg * cardK(p.side); }
    if (p.side === 'home' && buffOf('longshot') > 0 && distOld > 19) { xg += V45.longXg * cardK(p.side); }
    if (p.side === 'home' && buffOf('jokersub') > 0 && minute() >= 45) { xg += 0.05 * cardK(p.side); }
    if (p.side === 'home' && buffOf('counter') > 0) { xg += 0.045 * cardK(p.side); }
    if (p.side === 'home' && buffOf('invert') > 0 && distOld < 22) { xg += 0.03 * cardK(p.side); }
    if (p.side === 'away' && buffOf('def') > 0) { xg -= V45.defXg; }
    /* v39 — 파이브백 잠그기: 홈 골문 앞 결정력을 떨어뜨린다 (v45 보정 2.2배) */
    if (p.side === 'away' && buffOf('parkbus') > 0) { xg -= V45.busXg; }
    if (p.side === 'home') { xg += mfx('shoot') * 0.004 + mfx('atk') * 0.002; }
    else { xg -= mfx('def') * 0.005 + mfx('press') * 0.001; }
    /* v60 — 추천 롤·카드 시너지: 감독이 권하는 롤로 뛰는 선발이 많을수록 마무리가 좋아진다 */
    if (axesOf(p.side)) { xg *= 1 + Math.min(3, roleSynOf(p.side)) * 0.008; }
    /* v74 — 상대가 두 줄로 내려앉아 있으면 골문 앞 슈팅 각이 좁아진다(5백·로우 블록) */
    if (distOld < 26) { xg *= 1 - 0.20 * muBlockK(p.side === 'home' ? 'away' : 'home'); }
    if (!onTarget) { xg *= 0.12; }
    /* v53 — 자리 적성: 슛 마무리 질도 함께 본다 */
    if (p.aptPen) { xg *= p.aptPen.xg; }
    /* v78 — 폼: 같은 자리에서도 절정은 더 넣고 슬럼프는 덜 넣는다(±6~7%) */
    if (p.formK && p.formK !== 1) { xg *= p.formK; }
    if (v66oneFin) { xg *= 1 + V66.oneFinXg; }
    /* v84 — 온타깃 보정으로 늘어난 득점을 박스 슛 xG 계수로 상쇄(경기당 골 수 유지) */
    if (V84.on && dist < V54.boxD) { xg *= V84.boxXgK; }
    /* v49 ④ — 골키퍼가 코너에 올라간 팀은 역습에서 빈 골문을 내준다 */
    var gkE = goalkeeper(p.side === 'home' ? 'away' : 'home');
    if (gkE && gkE.recoverT > 0 && Math.abs(gkE.y - ownGoalY(gkE.side)) > 24 * PITCH_K) { xg *= 1.32; }
    /* v49 ② — 스위퍼 키퍼가 나와 있는 순간의 슛은 골문이 비어 있다 */
    if (gkE && gkE.sweepT > 0 && Math.abs(gkE.y - ownGoalY(gkE.side)) > 9 * PITCH_K) {
      xg *= 1.03;
      if (p.side === 'home') { v49OneOnOne(p); }
    }
    /* v58 — GK 6대 능력치: 반사신경(근거리·박스 안 순간 선방) · 위치선정(중거리·각도 좁히기).
       수비팀 키퍼의 세부 능력치가 높을수록 같은 슛의 xG 가 낮아진다(최대 ±10% 수준). */
    if (gkE && gkE.player) {
      var gkRefK = DS.subK(gkE.player, 'ref', 0.26), gkPosK = DS.subK(gkE.player, 'pos', 0.26);
      var refW = dist < V54.spotD ? 1 : (dist < V54.boxD ? 0.55 : 0);
      if (refW > 0) {
        var refMul = 1 - (gkRefK - 1) * 0.85 * refW;
        xg *= refMul;
        v58t.refN += 1; v58t.refMul += refMul;
      }
      if (dist >= V54.boxD) {
        var posMul = 1 - (gkPosK - 1) * 1.0;
        xg *= posMul;
        v58t.posN += 1; v58t.posMul += posMul;
      }
    }
    /* v61 — 골키퍼 전용 패시브(6종)가 상대 슛의 질을 직접 깎는다.
       gk_spider 근거리 선방 · gk_aerial 헤더 억제 · gk_commander 수비진 조율(박스 밖 슛).
       기본값 0 이므로 패시브를 끼지 않은 경기는 숫자가 하나도 바뀌지 않는다. */
    if (gkE && gkE.player) {
      var gpb = pbOf(gkE);
      var isHeadFin = !!(fin && (fin.kind === 'header' || fin.kind === 'dive'));
      var inBox = dist < V54.boxD;
      if (gpb.gkSave > 0 && inBox) {
        xg *= (1 - gpb.gkSave);
        v61t.gkCutN += 1; v61t.gkCutSum += gpb.gkSave;
      }
      if (gpb.gkHeadStop > 0 && isHeadFin) {
        xg *= (1 - gpb.gkHeadStop);
        v61t.gkHeadN += 1; v61t.gkHeadSum += gpb.gkHeadStop;
      }
      if (gpb.gkCmdXg > 0 && !inBox) {
        xg *= (1 - gpb.gkCmdXg);
        v61t.gkCmdN += 1; v61t.gkCmdSum += gpb.gkCmdXg;
      }
    }
    xg *= finishBase(p.side);
    /* v48 — 거리별 마무리 보정. v43의 V39_XG 1.90은 슈팅이 22~30m에 몰려 있던 시절의 값이라,
       슈팅이 박스 안·15m 앞으로 내려오면 같은 xG로는 골이 폭증한다(실제 시뮬 2.67골).
       박스 안·근거리 슛의 xG를 낮추고, 중거리는 그대로 둔다. */
    if (!fin) {
      /* v54 — 박스 깊이(18.9)에 맞춰 마무리 보정을 다시 나눔: 6야드 0.62 · 스팟 0.70 · 박스 0.88 · 그 밖 1.12/1.10 */
      var nearK = dist < V54.sixD ? 0.62 : (dist < V54.spotD ? 0.70 : (dist < V54.boxD ? 0.88 : (distOld < 22 ? 1.12 : 1.10)));
      xg *= nearK;
    } else { xg *= (fin.xgK || 1); }
    /* v50 — 공이 발밑에 더 오래 남고 슛 기회가 늘어난 만큼, 예전 득점대(1.8~2.3골)를
       지키도록 결정력 계수를 한 번 더 곱한다(골키퍼 선방이 늘어난 것으로 보인다). */
    xg *= V50.finK;
    /* v54 — 8대 스탯: 결정력 스탯이 xG도 흔든다(×0.97~1.03) */
    xg *= 1 + (finK - 1) * 0.35;
    /* v54 — ⚡ 캐논 감아차기: 결정력·xG 폭증 */
    if (lsk) { xg *= V54.legendShotXg; }
    /* v97c — 골 추첨은 v97과 같은 자리·같은 순서로 뽑아 RNG 흐름을 바꾸지 않고,
       판정만 '골문 안으로 향한(onTarget) 슛'으로 묶는다. v97까지는 `if (!onTarget) xg *= 0.12`
       뒤에도 이 추첨이 그대로 쓰여, 공이 포스트 바깥(shotAimX = hw+0.45~4.9)으로 날아가는데
       GOAL!! 팝업·전광판·컷인이 뜨는 '골대 밖 골'이 가능했다. 골대 강타(post)도 골이 아니다. */
    /* v105 — 득점 빈도 상향: 마지막에 xG 자체를 올린다. 결과서에 적히는 xG·전환율도 함께 올라가고,
       골 추첨은 그 xG를 그대로 쓰므로 '표시와 실제'가 어긋나지 않는다. */
    xg *= V105.xgK;
    var goalRoll = chance(clamp(xg * V103.finK * V105.finK, 0.01, 0.66));
    /* v84 — 조준을 골문 기하(V84)에 맞춘다. 온타깃은 골포스트 안쪽, 빗나감은 포스트 바로 바깥,
       골대 타격은 포스트·크로스바 정확히. (v83까지는 온타깃이 38~62로 조준돼 골문(44.6~55.4) 밖으로
       나간 공이 '골'이 되는 판정·렌더 불일치가 있었다) */
    var postHit = V84.on && !onTarget && chance(V84.postK);
    var isGoal = onTarget && !postHit && goalRoll;
    if (qaShotForce) {
      if (typeof qaShotForce.post === 'boolean') { postHit = !!qaShotForce.post && !onTarget; }
      if (typeof qaShotForce.isGoal === 'boolean') { isGoal = !!qaShotForce.isGoal && onTarget && !postHit; }
    }
    v98t.lastShot = { by: p.name, side: p.side, onTarget: !!onTarget, isGoal: !!isGoal,
      xg: Math.round(xg * 1000) / 1000, dist: Math.round(distOld * 10) / 10, min: minute(),
      acc: Math.round(clamp(acc, 0, 1) * 100) / 100 };
    var tx = shotAimX(fit, fs, onTarget, postHit);
    /* 골라인 통과 높이(월드 z). 0.45~크로스바 사이 — 골문 위쪽 구석으로도 들어간다. */
    var barH = goalBarWorld();
    var hz = null;
    if (!longshot) {
      if (postHit) { hz = Math.abs(tx - 50) > V84.halfW * 0.6 ? range(0.5, barH * 0.72) : barH; }
      else if (onTarget) { hz = range(0.45, barH * (fin && (fin.kind === 'header' || fin.kind === 'dive') ? 0.95 : 0.82)); }
      else { hz = range(0.35, barH * 1.02); }
    }
    var travel = Math.hypot(tx - p.x, gy - p.y);
    var sdur = clamp(travel / (46 * PITCH_K), 0.34, 0.95);
    /* v82 ① — 파이널 서드 템포: 마무리 슛은 더 빠르게 날아간다 */
    if (V82.on) { sdur = clamp(sdur / v82PassK(p.side), 0.30, 0.95); }      /* v15 — 슛 궤적이 눈으로 읽히게 */
    var speed = travel / sdur;

    /* v62 ① — 결정적 순간 완급: 박스 안 결정적 슛·1:1 칩·후반 막판 슛에 0.45~0.55초 슬로우.
       아무 슛에나 걸리지 않도록 쿨다운(6초)을 두고, 박스 안 슛도 확률을 둔다. */
    v62t.suppress = 0;
    var v62pick = (fin && fin.kind === 'chip') ? 'onone'
      : (dist < V54.boxD ? 'box' : (minute() >= 85 ? 'late' : null));
    if (v62pick && (v62pick !== 'box' || xg >= 0.16 || chance(0.55))) {
      v62Slowmo(v62pick, v62pick === 'onone' ? 0.55 : 0.5, v62pick === 'onone' ? 0.32 : 0.35);
    }
    /* v62 ③④ — 결정적 헤더 찬스·85분 이후 극장 슛은 발사 순간에 웹툰 컷인을 깐다.
       컷인이 이미 떠 있으면 이 슛의 골/선방 컷인은 생략해 두 카드가 겹치지 않는다. */
    if (v62t.on && v62t.wcutCool <= 0 && cutinHold <= 0) {
      var v62wk = null, v62ws = '';
      if (fin && (fin.kind === 'header' || fin.kind === 'dive') && xg >= 0.24) {
        v62wk = 'header'; v62ws = '결정적 헤더 챈스 · ' + minute() + "'";
      } else if (minute() >= 85 && xg >= 0.18) {
        v62wk = 'late'; v62ws = '극장 슛 · ' + minute() + "'";
      }
      if (v62wk && webtoonCutin(v62wk, v62ws, { name: short(p.name) })) { v62t.suppress = 1; }
    }

    ball.x = p.x;
    ball.y = p.y;
    kickBall(p, tx, gy, speed, 'shot', null, longshot ? 1 : 0);
    ball.dur = sdur;
    if (longshot) { ball.vz = V73.passG * (ball.dur * 1.2) / 2; ball.z = 1.0; ball.gz = V73.passG; }
    ball.shot = {
      by: p, xg: xg, onTarget: onTarget, isGoal: isGoal,
      long: longshot, tx: tx, gy: gy, ox: p.x, oy: p.y, h: hz, post: !!postHit,
      fin: fin ? fin.kind : null, legend: lsk ? lsk.key : null, pk: false
    };
    /* v84 QA — 슛/온타깃/박스 슛 계측 */
    v84t.shot += 1;
    if (onTarget) { v84t.onT += 1; }
    if (dist < V54.boxD) { v84t.boxShot += 1; if (onTarget) { v84t.boxOnT += 1; } }
    M.phase = 'shot';
    countShot(p.side, xg);
    v39t.shotDist[p.side][bandOf(distOld)] += 1;
    v39t.shotX[p.side][laneOf(p.x)] += 1;
    if (p.side === 'home') { charge(1.8); }
    setPose(p, fin && fin.pose ? fin.pose : 'kick', fin && fin.poseDur ? fin.poseDur : 0.38);
    fxRing(p, fin && fin.color ? fin.color : (longshot ? '#ffb066' : '#ffe28a'), 0.95);
    fxKickSwing(p, longshot ? 2.4 : 1.2, fin && fin.color ? fin.color : (longshot ? '#ffb066' : '#fff2c0'));
    fxSparks(p.x, p.y, longshot ? 10 : 5, fin && fin.color ? fin.color : (longshot ? '#ffb066' : '#ffe28a'), longshot ? 9 : 6);
    fxDust(p, 4, 1.2);
    /* v95 — 킥 임팩트 손맛: 발끝에서 '딱' 터지는 충격 링 + 잔디 뜯긴 자국 */
    fxImpact(p.x, p.y, 0.7, longshot ? 1.6 : 1.15, fin && fin.color ? fin.color : '#fff4cf');
    fxDivot(p.x, p.y, longshot ? 2.1 : 1.4);
    kickCam(longshot ? 1.9 : 1.4, 0.18);
    fxPop(p, 0.34);
    SND.kick(1);
    SND.cheer(0.30, 0.85);
    crowdUp(0.34);
    bubble(p, fin && fin.bubble ? fin.bubble : (longshot ? '🔥 중거리 슛!' : '🎯 슛!'),
      fin && fin.color ? fin.color : (longshot ? '#ffb066' : '#ffe28a'), fin ? 1.5 : 1.3);
    if (p.side === 'home' && buffOf('longshot') > 0 && distOld > 19) {
      v45t.longShot += 1;
      tacCall('🔥 중거리 슛!', '#ffb066');
    } else if (p.side === 'home' && buffOf('atk') > 0 && distOld < 18) {
      v45t.apexShot += 1;
      tacCall('🎯 하프스페이스 슛!', '#c3a6ff');
    }
    say(fin && fin.say ? fin.say : (U.josa(short(p.name), '이/가') + ' ' + (longshot ? '중거리에서 강하게 때립니다!' : '과감하게 슛!') + ' ' +
      pick(['발끝에서 불꽃이 튑니다!', '골문을 향해 낮게 깔아 찹니다!', '수비수 머리 위로 감아 찹니다!', '있는 힘껏 때렸습니다!'])), 'shot');
    var gk = goalkeeper(p.side === 'home' ? 'away' : 'home');
    if (gk) { gk.diveT = 0.55; gk.diveDir = (tx - gk.x) >= 0 ? 1 : -1; }
  }

  function resolveShot() {
    var s = ball.shot;
    ball.shot = null;
    if (!s) { ball.kind = 'idle'; return; }
    v62t.shot = s;                       /* v62 — 이 슛의 종류(fin·xg·pk)를 컷인 판정에 넘긴다 */
    var p = s.by;
    var defSide = p.side === 'home' ? 'away' : 'home';
    var gk = goalkeeper(defSide);
    ball.kind = 'idle';
    ball.vx = 0; ball.vy = 0;
    ball.trail = [];
    /* v19 ④ — 슈팅 로그: 경기 후 2D xG 맵의 원본 데이터 */
    logShot(p, s);
    /* v82 ⑤ — 슈팅 블록: 슛 라인에 선 수비수가 있으면 몸에 맞고 굴절된다
       (골/선방으로만 끝나지 않고 박스 안 우당탕탕 세컨볼 공방으로 이어진다) */
    if (v82TryBlock(p, s, gk)) { return; }
    if (gk) { gk.diveT = 0.7; gk.diveDir = (s.tx - gk.x) >= 0 ? 1 : -1; }
    if (s.isGoal) {
      lastGoalXg = s.xg;
      /* v54 — 골키퍼 레전드 필살기: 🧤 신의 선방 (실점 위기를 한 번 지운다) */
      var gls = gk ? legendReady(gk) : null;
      if (gls && gls.group === 'GK' && chance(V54.legendSaveK)) {
        legendFire(gk, gls, '결정적 유효슈팅을 몸을 날려 쳐냅니다');
        v54t.godSave[gk.side] += 1;
        save(gk, true);
        addRating(p, -0.02);
        if (chance(0.5)) { doCorner(p.side); } else { goalKick(defSide); }
        return;
      }
      if (s.fin) { v48t.finishGoal += 1; }
      if (s.fin === 'rebound') { v49t.rebGoal[p.side] += 1; }
      /* v84 — 공이 골라인을 통과하는 높이를 넘겨 골망 진입 연출이 같은 높이에서 시작된다 */
      ball.entryH = (s.h != null) ? s.h : Math.max(0.45, ball.z);
      v84t.goal += 1;
      goal(p, p.side);
      return;
    }
    if (!s.onTarget) {
      /* v19 ③ — 세트피스 헤더가 빗나가도 박스 안에 공이 살아 있으면 세컨볼 */
      if (s.second && chance(0.5)) { secondBall(s); return; }
      /* v17 — 골대·크로스바를 맞는 순간: '팅!' 소리와 관중 탄식
         v84 — 조준 자체가 포스트/크로스바를 겨냥했는지(s.post)로 판정해, 공이 실제로
         골대 맞고 나오는 것처럼 보이게 한다(예전에는 화면과 무관한 확률 판정이었다). */
      if (s.post) {
        v84t.post += 1;
        say('😱 ' + U.josa(short(p.name), '의') + ' 슛이 골대를 강타합니다! ' + pick([
          '크로스바가 울렸습니다!', '골포스트를 맞고 나옵니다!', '몇 cm 차이였습니다!'
        ]), 'miss');
        bubble(p, '😱 골대!', '#9fe8ff', 1.4);
        SND.post();
        SND.groan();
        kickCam(2.6, 0.34);
        fxRing(p, '#c8f169', 1.2);
        /* v95 — 골대 강타: 골문 자리에 금빛 충격 링·파편 */
        fxImpact(clamp(s.tx, 40, 60), attackGoalY(p.side), 1.9, 1.5, '#eaffd2');
        fxSparks(clamp(s.tx, 40, 60), attackGoalY(p.side), 8, '#f4ffdf', 8, 1.6);
        crowdUp(0.3);
        addRating(p, -0.01);
        /* v49 ① — 골대·크로스바를 맞고 나온 공이 박스 안에 살아 세컨드볼로 이어진다 */
        if (v49PostReady(defSide)) { v49Post(p, defSide); return; }
        goalKick(defSide);
        return;
      }
      say('아쉽습니다! ' + U.josa(short(p.name), '의') + ' 슛이 골대를 벗어납니다.', 'miss');
      kickCam(0.7, 0.12);
      SND.groan();
      addRating(p, -0.04);
      sayExp(pick([
        '각도가 없었습니다. 저 위치에서는 골키퍼가 편하게 막을 수밖에 없어요.',
        '조금 힘이 들어갔습니다. 살짝 감아 칠 필요가 있었습니다.',
        '발뿐 아니라 시선까지 골대를 향해야 합니다. 아쉬워요.'
      ]));
      goalKick(defSide);
      return;
    }
    if (gk) {
      /* v53 — 자리 적성: 골키퍼 자리에 선 필드 플레이어(또는 비적성 GK)는 선방에 실패한다 */
      if (gk.aptPen && gk.aptPen.saveMiss > 0 && chance(gk.aptPen.saveMiss)) {
        v53t.gkMiss[gk.side] += 1;
        bubble(gk, '\ud83d\ude31 \ub193\uce64\ub2e4!', '#ff9d7a', 1.3);
        say('\uace8\ud0a4\ud37c \uc790\ub9ac\uc5d0 \uc120 ' + short(gk.name) + ' \u2014 \uacf5\uc744 \uc81c\ub300\ub85c \ucc98\ub9ac\ud558\uc9c0 \ubabb\ud569\ub2c8\ub2e4!', 'goal');
        lastGoalXg = s.xg;
        goal(p, p.side);
        return;
      }
      /* v49 ① — 선방 중 일부는 잡지 않고 쳐내 박스 앞 세컨드볼 싸움으로 이어진다 */
      if (v49ParryReady(gk, s)) { save(gk, true); v49Parry(gk, s); return; }
      if (pbOf(gk).gkSpill > 0) { v61t.spillCut[gk.side] += 1; }
      save(gk);
    } else { stats.saves++; }
    addRating(p, -0.02);
    /* v19 ③ — 세트피스 헤더가 막혔어도 세컨볼이 살아 있으면 후속 슛 기회를 만든다 */
    if (s.second && chance(0.62)) { secondBall(s); return; }
    if (chance(0.3)) { doCorner(p.side); } else { goalKick(defSide); }
  }

  /* v19 ④ — 슈팅 로그 한 줄 (xG 맵 원본) */
  function logShot(p, s) {
    if (!p || !s) { return; }
    shotLog.push({
      side: p.side,
      x: Math.round((s.ox != null ? s.ox : p.x) * 10) / 10,
      y: Math.round((s.oy != null ? s.oy : p.y) * 10) / 10,
      xg: Math.round(s.xg * 1000) / 1000,
      onTarget: !!s.onTarget, isGoal: !!s.isGoal,
      min: minute(), scorer: p.name,
      set: !!s.second
    });
    if (shotLog.length > 48) { shotLog.shift(); }
  }

  /* v19 ③ — 세컨볼: 막힌 공이 박스 안에서 살아 후속 슛·세컨볼 다툼으로 이어진다 */
  function secondBall(s) {
    var side = s && s.by ? s.by.side : play.atkSide;
    var dir = goalDir(side);
    var gy = attackGoalY(side);
    var bx = clamp((s && s.ox != null ? s.ox : ball.x) + range(-9, 9), 22, 78);
    var by = clamp(gy - dir * range(5, 13), 8, WORLD_H - 8);
    ball.x = bx; ball.y = by; ball.z = 0; ball.vz = 0; ball.flight = 0;
    v50ScriptedMove();                      /* v50 — 세컨볼 재배치 */
    ball.carrier = null; ball.from = null; ball.receiver = null; ball.shot = null;
    ball.kind = 'idle'; ball.trail = [];
    ball.vx = range(-10, 10);
    ball.vy = -dir * range(3, 12);              /* 골문 반대(필드) 방향으로 흐르는 세컨볼 */
    play.looseT = 0.55;
    v19t.secondBall += 1;
    kickCam(0.9, 0.14);
    if (s && s.by) { bubble(s.by, '⚡ 세컨볼!', '#9fd8ff', 1.3); }
    say('🔁 막힌 공이 박스 안에 살아 있습니다 — 세컨볼! 후속 슛 기회입니다!', 'shot');
  }

  /* ───────────────────────  v19 ③ — 코너·간접 프리킥 세컨볼 전개  ───────────────────────
     v18까지 코너·간접 프리킥은 '확률 한 번'으로 슛/선방/골이 끝났다. v19는 실제로 박스 안
     경합 지점으로 로프트 볼을 띄우고, 도착하는 순간 공중볼 경합을 해소한다.
     · 공격이 이기면 헤더 슛 → 막히면 세컨볼이 박스 안에 살아 있다 (후속 슛)
     · 수비가 이기면 헤더 클리어런스 → 그 공이 그대로 인플레이 세컨볼·역습으로 이어진다 */
  function launchContest(sp, side) {
    var dir = goalDir(side), gy = attackGoalY(side);
    var taker = (sp && sp.taker && !sp.taker.off) ? sp.taker : bestTaker(side, sp.type === 'corner' ? 'ck' : 'fk');
    var target = bestBoxTarget(side);
    var by = taker || target;
    /* v29 ② — 크로스 낙하 지점은 세트피스 대형의 타깃(니어 62% / 파 38%)으로 정해진다.
       대형과 궤적이 따로 놓는 일이 없이, 세워 둔 장신 CB에게 실제로 공이 떨어진다. */
    var nearT = spLayout && spLayout.near ? spLayout.near : null;
    var farT = spLayout && spLayout.far ? spLayout.far : null;
    var aimT = nearT ? (chance(0.62) || !farT ? nearT : farT) : null;
    var tx, ty;
    if (aimT) {
      tx = clamp(aimT.x + range(-2.6, 2.6), 34, 66);
      ty = clamp(aimT.y + range(-1.4, 1.4), 5, WORLD_H - 5);
    } else {
      tx = target ? clamp(target.x * 0.5 + 50 * 0.5 + range(-4, 4), 34, 66) : clamp(50 + range(-7, 7), 36, 64);
      ty = gy - dir * (target ? clamp(Math.abs(target.y - gy), 7, 14.5) : range(8, 13));
      ty = clamp(ty, 5, WORLD_H - 5);
    }
    var xg = (0.13 + (side === 'home' && buffOf('setpiece') > 0 ? V45.spXg : 0)) * qualityK(side);
    /* v105 — 세트피스(프리킥·코너·PK)도 같은 득점 상향 계수를 받는다.
       (열린 플레이만 올리면 결과서 xG와 실제 득점의 비율이 경기마다 달라진다) */
    xg *= V105.xgK;
    /* v49b — 코너 낙하 지점은 반드시 페널티 박스 안쪽(x 34~66 · 골문에서 6.5~15.5)으로 */
    if (sp.type === 'corner') {
      var cLo = Math.min(gy - dir * 6.5, gy - dir * 15.5), cHi = Math.max(gy - dir * 6.5, gy - dir * 15.5);
      tx = clamp(tx, 34, 66);
      ty = clamp(ty, cLo, cHi);
      v49t.cornerLanding = { x: Math.round(tx * 10) / 10, y: Math.round(ty * 10) / 10, min: minute(),
        side: side, aim: aimT ? aimT.name : null };
    }
    /* v40 — 키커의 세트피스 능력(fk/ck · t · s)을 코너·프리킥 크로스의 질로 반영한다.
       키커가 좋으면 경합 승률과 헤더 정확도가 함께 올라간다( 발사 좌표·대형은 그대로 ). */
    var spk = spQuality(by, sp.type === 'corner' ? 'ck' : 'fk');
    /* v98 ③ — 크로스: 키커의 크로스(cro)가 낙하 지점·헤더 연결 질을 함께 끌어올린다 */
    if (V98.on && V98.subOn && by) {
      spk += (DS.subK(by.player, 'cro', 0.45) - 1) * 1.6;
      v98t.sub.cro += 1;
    }
    xg += spk * 0.035;
    if (by) { v40t.spQ[side] += Math.round(spk * 100) / 100; v40t.spQ.n += 1; }
    if (side === 'home') { xg += mfx('jump') * 0.006; }
    else { xg -= mfx('def') * 0.003 + mfx('jump') * 0.003; }
    if (sp.type === 'indirect') { xg -= 0.02; }
    /* v19b 버그 수정 — 공은 세트피스 지점(코너 플래그·파울 지점)에 그대로 두고, 키커를 그 자리로
       스냅한다. 예전엔 ball.x = by.x 로 공이 키커 발밑으로 순간이동해, 2.4초(코너)·1.6초(간접) 안에
       도착하지 못한 키커가 서 있던 미드필드·반대 측면에서 코너킥이 올라갔다. */
    if (by) {
      if (sp.type === 'corner') {
        by.x = ball.x + (ball.x < 50 ? 0.9 : -0.9);      /* 플래그 바로 안쪽 */
        by.y = ball.y + (ball.y < MID_Y ? 0.9 : -0.9);
      } else {
        by.x = ball.x;
        by.y = ball.y - dir * 0.5;                       /* 파울 지점 바로 뒤 */
      }
      separate();
    }
    markLaunch(sp, ball.x, ball.y);
    ball.carrier = null;
    ball.shot = null;
    if (V98.on && V98.subOn) { v98t.ab.crossTry[side] += 1; }
    var dist = Math.hypot(tx - ball.x, ty - ball.y);
    var dur = clamp(dist / 46, 0.42, 0.78);
    kickBall(by, tx, ty, dist / dur, 'contest', null, 1, 1.45);
    ball.dur = dur;
    ball.z = 1.0;
    ball.vz = V73.passG * (dur * 1.45) / 2;              /* v73 — 코너·프리킥 크로스도 이동 시간에 맞는 탄도 */
    ball.bend = range(6, 11) * (ball.x < 50 ? 1 : -1);   /* v29 — 감기는 곡선 */
    ball.crossKind = 'contest';
    ball.contest = { side: side, type: sp.type, x: tx, y: ty, xg: xg, q: spk, taker: by ? by.name : '' };
    lastSpPass = { type: sp.type, side: side, ox: ball.bx0, oy: ball.by0, x: tx, y: ty, bend: ball.bend, dur: dur, t: 0, aim: aimT ? { x: aimT.x, y: aimT.y } : null, at: simTime };
    v29t.arcCross += 1;
    v29t.contestLanding = { x: Math.round(tx * 10) / 10, y: Math.round(ty * 10) / 10, aim: aimT ? aimT.name : null, min: minute() };
    M.phase = 'pass';
    if (by) { setPose(by, 'kick', 0.34); }
    bubble(by, sp.type === 'corner' ? '🚩 코너 크로스!' : '🎯 프리킥 크로스!', '#ffd98a', 1.3);
    say(sp.type === 'corner'
      ? '코너킥이 박스 안 경합 지점으로 향합니다 — 헤더 다툼!'
      : '간접 프리킥을 박스로 올립니다 — 공중볼 경합!', 'shot');
    v19t.contest += 1;
    dead(0.4);
  }

  /* ═════════════ v58 — 골키퍼 6대 능력치 ②: 공중볼(aer)·핸들링(han) ═════════════
     코너킥·크로스가 박스로 날아오면 키퍼가 나와 두 손으로 잡거나(캐칭) 주먹으로 쳐낸다(펀칭).
     · 공중볼(aer)이 높을수록 나올 확률이 올라간다(최대 34%).
     · 잡을지 쳐낼지는 핸들링(han)이 가른다 — 캐칭은 세컨드볼을 만들지 않고, 펀칭은 세컨볼 싸움이 된다.
     · true 를 돌려주면 이 경합은 키퍼가 정리했으니 호출부는 즉시 빠져나간다. */
  function v58GkClaim(side, defSide, corner) {
    var gkA = goalkeeper(defSide);
    if (!gkA || gkA.off || !gkA.player || v49t.reb) { return false; }
    var aerK = DS.subK(gkA.player, 'aer', 0.30);
    var hanA = DS.subK(gkA.player, 'han', 0.26);
    var boxNear = Math.abs(ball.y - attackGoalY(side)) < 15;
    var base = corner ? 0.18 : (boxNear ? 0.15 : 0.07);
    var claimP = clamp(base * (1 + (aerK - 1) * 2.6), 0.02, 0.34);
    /* v61 — 계측: 이 키퍼가 공중볼 캐칭 판정을 받은 '상황' 수(패시브 유무와 무관) */
    v61t.aerSit[defSide] += 1;
    /* v61 — 공중 장악: 코너·크로스 공중볼에 나와 잡아낼 확률 상승 */
    var aerpb = pbOf(gkA);
    if (aerpb.gkClaim > 0) {
      claimP = clamp(claimP * (1 + aerpb.gkClaim), 0.02, 0.55);
      v61t.claim[defSide] += 1;
    }
    v58t.aerTry += 1;
    if (!chance(claimP)) { return false; }
    stats.saves += 1;
    addRating(gkA, 0.3);
    setPose(gkA, 'jump', 0.5);
    fxRing(gkA, '#9fe8ff', 1.0);
    if (chance(clamp(0.55 + (hanA - 1) * 1.8, 0.25, 0.88))) {
      v58t.aerCatch[defSide] += 1;
      giveBall(gkA);
      bubbleUnique(gkA, '🧤 잡아냈다!', '#9fe8ff', 1.5);
      tacCall('🧤 골키퍼 잡기!', '#9fe8ff');
      say('🧤 ' + U.josa(short(gkA.name), '이/가') + ' 높이 오는 공을 두 손으로 잡아냅니다 — 세컨볼 없이 정리!', 'save');
      crowdUp(0.22);
      return true;
    }
    v58t.aerPunch[defSide] += 1;
    v49LiveRebound(side, defSide, clamp(ball.x, 30, 70), clamp(ball.y - goalDir(defSide) * 4, 8, WORLD_H - 8), 'punch');
    bubbleUnique(gkA, '🧤 펀칭!', '#9fe8ff', 1.5);
    tacCall('🧤 펀칭!', '#9fe8ff');
    say('🧤 ' + U.josa(short(gkA.name), '이/가') + ' 공을 주먹으로 쳐냅니다! 박스 밖으로 흐른 공 — 세컨볼 싸움입니다.', 'save');
    crowdUp(0.28);
    return true;
  }

  function resolveContest() {
    var ct = ball.contest;
    ball.contest = null;
    ball.kind = 'idle';
    ball.vx = 0; ball.vy = 0; ball.flight = 0; ball.trail = [];
    if (!ct) { play.phase = 'play'; return; }
    /* v48 — 인플레이 공중 크로스는 세트피스 대형 경합이 아니라 별도 마무리로 해소한다 */
    if (ct.inplay) { resolveAirCross(ct); return; }
    var side = ct.side, defSide = side === 'home' ? 'away' : 'home';
    var gy = attackGoalY(side);
    /* 경합 지점은 항상 피치 안쪽 — v18 아웃오브플레이 불변식 유지 */
    ball.x = clamp(ball.x, 6, WORLD_W - 6);
    ball.y = clamp(ball.y, 4, WORLD_H - 4);
    /* v58 — 코너킥·프리킥 크로스도 키퍼가 먼저 나와 잡거나 쳐낼 수 있다(공중볼·핸들링) */
    if (v58GkClaim(side, defSide, ct.type === 'corner')) { return; }
    var atkBest = null, aV = -1e9, defBest = null, dV = -1e9, i, q;
    /* v49 ④ — 공격 가담한 골키퍼도 헤더 경합에 뛰어든다 */
    var gkUpAtt = (v49t.gkUp && v49t.gkUp.side === side && v49t.gkUp.gk && !v49t.gkUp.gk.off) ? v49t.gkUp.gk : null;
    for (i = 0; i < players.length; i++) {
      q = players[i];
      if (q.off) { continue; }
      if (isGK(q) && q !== gkUpAtt) { continue; }
      var near = 26 - Math.hypot(q.x - ball.x, q.y - ball.y);
      if (q.side === side) {
        var av = near * 1.1 + (q.player.stats.atk || 40) * 0.55 +
          ((q.player.set && q.player.set.jump) ? q.player.set.jump * 1.7 : 0) + (isFwdGroup(q) ? 10 : 0);
        if (q === gkUpAtt) { av += 6; }
        if (q.side === 'home' && buffOf('setpiece') > 0) { av += 16 * cardK(side); }
        if (q.side === 'home' && buffOf('target') > 0 && (q.pos === 'ST' || q.pos === 'CF')) { av += 14 * cardK(side); }
        /* v61 — 공중전 지배자: 코너·프리킥 공중볼 후보 점수도 끌어올린다 */
        var apbC2 = pbOf(q);
        if (apbC2.airWin > 0) { av *= 1 + apbC2.airWin; v61t.airWin[q.side] += 1; }
        if (av > aV) { aV = av; atkBest = q; }
      } else {
        var dv = near * 1.1 + (q.player.stats.def || 40) * 0.62 + (isDefGroup(q) ? 8 : 0);
        if (dv > dV) { dV = dv; defBest = q; }
      }
    }
    if (!atkBest || !defBest) {
      var np = nearestToBall(play.atkSide, 999);
      if (np) { giveBall(np); }
      return;
    }
    /* v40 — 코너·프리킥 키커의 크로스 질이 헤더 경합 승률을 밀어 준다(±12) */
    var cq = (typeof ct.q === 'number') ? ct.q : 0;
    aV += cq * 12;
    /* v98 ③ — 피지컬: 세트피스 헤더 경합의 몸싸움·점프 우위 */
    if (V98.on && V98.subOn) {
      aV *= DS.subK(atkBest.player, 'phy', 0.30);
      dV *= DS.subK(defBest.player, 'phy', 0.30);
      v98t.sub.phy += 1;
    }
    var aWin = clamp(aV / (aV + Math.abs(dV) + 0.001), 0.24, 0.76);
    /* v33 — 공중볼 경합도 전력차를 따른다 */
    aV *= duelK(side); dV *= duelK(defSide);
    aWin = clamp(aV / (aV + Math.abs(dV) + 0.001), 0.18, 0.82);
    /* v49 ④ — 경합이 끝나면 공격 가담 골키퍼는 골문으로 돌아간다(그 사이 빈 골문이 역습 리스크) */
    if (gkUpAtt) { v49t.gkUp = null; gkUpAtt.recoverT = 6.0; }
    /* v29 ② — 헤딩 경합 연출: 공격·수비가 동시에 뛰어오르고 충돌 링이 터진다 */
    v29t.headerContest += 1;
    if (V98.on && V98.subOn) { v98t.ab.airTry[side] += 1; v98t.ab.airTry[defSide] += 1; }
    setPose(atkBest, 'jump', 0.6);
    setPose(defBest, 'jump', 0.6);
    fxRing(atkBest, '#ffe28a', 1.05);
    fxRing(defBest, '#bfe8ff', 1.0);
    bubbleUnique(defBest, '💪 공중볼 경합!', '#bfe8ff', 1.1);
    /* v62 ② — 둘 다 공중으로 솟구치고, 머리가 맞는 지점에 임팩트 링·스파크 + 미세 셰이크 */
    v62HeadClash(atkBest, defBest, 1.15);
    SND.kick(0.5);
    if (chance(aWin)) {
      /* 공격 승리 — 헤더 슛 */
      if (V98.on && V98.subOn) { v98t.ab.airWin[side] += 1; }
      var dist = Math.hypot(atkBest.x - 50, atkBest.y - gy);
      var xg = clamp(0.34 * Math.exp(-dist / 10) + 0.02, 0.04, 0.30) * (ct.type === 'corner' ? 1 : 0.86);
      xg = clamp((xg + ct.xg * 0.35) * qualityK(side), 0.02, 0.40) * V105.xgK;
      var onTarget = chance(clamp(0.56 + (atkBest.player.stats.atk - 60) * 0.004 + cq * 0.09, 0.24, 0.86));
      v19t.header += 1;
      if (onTarget) { v29t.headerOnTarget += 1; }
      if (onTarget && ct.type === 'corner') {
        matchupHit('setpiece-ok', '🎯 세트피스 적중!', '코너 대형에서 ' + U.josa(short(atkBest.name), '이/가') + ' 유효슈팅 헤더를 만들어냈습니다');
      }
      countShot(side, xg);
      ball.shot = {
        by: atkBest, xg: xg, onTarget: onTarget,
        isGoal: onTarget && chance(clamp(xg, 0.03, 0.5)),
        long: false, tx: clamp(50 + range(-7, 7), 40, 60), gy: gy,
        ox: atkBest.x, oy: atkBest.y, second: false
      };
      ball.x = clamp(ball.x, 6, WORLD_W - 6);
      ball.y = clamp(ball.y, 4, WORLD_H - 4);
      if (side === 'home') { charge(1.2); } else { charge(0.7); }
      bubble(atkBest, '💥 헤더!', '#ffe28a', 1.2);
      say('💥 ' + U.josa(short(atkBest.name), '이/가') + ' 박스 안에서 헤더로 돌려 놓습니다!', 'shot');
      fxRing(atkBest, '#ffe28a', 0.95);
      kickCam(1.3, 0.16);
      SND.kick(0.9);
      setPose(atkBest, 'kick', 0.34);
      var gk0 = goalkeeper(defSide);
      if (gk0) { gk0.diveT = 0.55; gk0.diveDir = (ball.shot.tx - gk0.x) >= 0 ? 1 : -1; }
      /* 헤더 슛도 세컨볼 후속을 남긴다 */
      ball.shot.second = true;
      if (atkBest === gkUpAtt) { v49t.gkUpHead[side] += 1; atkBest.__gkUp = true; }
      resolveShot();
      return;
    }
    /* 수비 승리 — 헤더 클리어런스: 공이 필드로 살아 나가 세컨볼·역습이 된다 */
    var dirD = goalDir(defSide);
    var tx2 = clamp(50 + range(-24, 24), 10, WORLD_W - 10);
    var ty2 = clamp(ball.y + dirD * range(26, 44), 8, WORLD_H - 8);
    var recv = null, rv2 = -1e9;
    for (i = 0; i < players.length; i++) {
      q = players[i];
      if (q.side !== defSide || q.off || isGK(q) || q === defBest) { continue; }
      var dd = Math.hypot(q.x - tx2, q.y - ty2);
      if (dd > 17) { continue; }
      var opn = nearestOpponent(q, 18).dist;
      if (opn - dd * 0.4 > rv2) { rv2 = opn - dd * 0.4; recv = q; }
    }
    ball.x = clamp(ball.x, 6, WORLD_W - 6);
    ball.y = clamp(ball.y, 6, WORLD_H - 6);
    kickBall(defBest, tx2, ty2, clamp(Math.hypot(tx2 - ball.x, ty2 - ball.y) / 1.05, 30, 60), 'pass', recv, 1);
    ball.passFlag = false;
    bubble(defBest, '🧱 걷어낸다!', '#bfe8ff', 1.2);
    say('🧱 수비가 공중볼을 걷어냅니다 — 세컨볼 다툼, 곧바로 역습 기회입니다!', 'tackle');
    SND.kick(0.7);
    play.counterSide = defSide;
    play.counterT = 3.4;
    v19t.clearance += 1;
    v19t.secondBall += 1;
  }

  /* ═════════ v48 — 인플레이 크로스 → 헤더 · 발리 · 아크로바틱 ═════════
     v47까지 헤더 슈팅은 코너·프리킥 세트피스에서만 나았다. 일반 인플레이의 측면 크로스는
     땅볼 패스처럼 받아서 차는 구조였다. 이제 측면에서 박스 안 타깃에게 공을 띄워 올리고,
     도착하는 순간 공중 경합 승부로 해소해 다이빙·파워 헤더 · 논스톱 발리 · 아크로바틱 슛이 나온다.
     · 공중 크로스 비율 V48.airCross · 크로스 높이로 마무리 종류가 갈린다(높으면 헤더, 낮으면 발리)
     · 수비가 이기면 헤더 클리어런스 → 세컨볼·역습 (세트피스 경합과 같은 규칙) */
  function airCrossOK(p, q) {
    if (!q || q.off || p.side !== play.atkSide) { return false; }
    if (play.phase !== 'play') { return false; }
    if (Math.abs(p.x - 50) < 20) { return false; }              /* 측면에서만 올린다 (x<30 / x>70) */
    var gy = attackGoalY(p.side);
    if (progressOf(p.side, q.y) < 0.70) { return false; }       /* 공격 최종 3분의 1의 타깃 */
    if (Math.abs(q.y - gy) > 17) { return false; }              /* 박스 근처 */
    if (Math.hypot(q.x - p.x, q.y - p.y) < 9) { return false; } /* 너무 가까우면 크로스가 아니다 */
    return chance(V48.airCross * V50.crossK);
  }

  function launchAirCross(p, q, forceH) {
    var side = p.side, gy = attackGoalY(side), dir = goalDir(side);
    var tgt = q;
    if (isOffsidePos(tgt)) { var alt = boxRunTarget(p); if (alt) { tgt = alt; } }
    /* v98 ③ — 크로스: 발이 좋을수록 낙하지점이 타깃에 붙는다(경합에서 리시버가 공에 더 가깝다) */
    var croJ = (V98.on && V98.subOn) ? clamp(2 - DS.subK(p.player, 'cro', 0.45), 0.70, 1.30) : 1;
    if (V98.on && V98.subOn) { v98t.sub.cro += 1; }
    var tx = clamp(tgt.x + (50 - tgt.x) * 0.10 + range(-3, 3) * croJ, 34, 66);
    var ty = clamp(tgt.y - dir * range(2, 5) * croJ, 4, WORLD_H - 4);
    var dist = Math.hypot(tx - ball.x, ty - ball.y);
    var dur = clamp(dist / 25, 0.78, 1.30);
    /* 크로스 높이가 마무리 종류를 가른다 — 높은 크로스(헤더) 55% · 낮은 크로스(발리) 33% · 아크로바틱 각 12% */
    var hr = Math.random();
    var h = forceH || (hr < 0.55 ? range(2.6, 3.6) : (hr < 0.88 ? range(1.1, 2.1) : range(3.7, 4.5)));
    var vz = (h - 0.8 + 0.5 * BALL_G * dur * dur) / dur;
    ball.carrier = null;
    ball.shot = null;
    ball.offside = null;
    ball.x = p.x;
    ball.y = clamp(p.y + dir * 0.8, 2, WORLD_H - 2);
    kickBall(p, tx, ty, dist / dur, 'contest', null, 1);
    ball.dur = dur;
    ball.z = 0.8;
    ball.vz = vz;
    ball.bend = range(3.5, 7) * (p.x < 50 ? 1 : -1);
    ball.crossKind = 'air';
    ball.assist = p;
    if (V98.on && V98.subOn) { v98t.ab.crossTry[side] += 1; }
    ball.contest = {
      inplay: true, side: side, type: 'cross', x: tx, y: ty, hgt: h,
      q: spQuality(p, 'ck') * 0.6 +
        ((V98.on && V98.subOn) ? (DS.subK(p.player, 'cro', 0.45) - 1) * 2.2 : 0),
      taker: p.name, target: tgt.name, tgt: tgt, min: minute()
    };
    if (V98.on && V98.subOn) { v98t.sub.cro += 1; }
    tgt.throughRun = { x: tx, y: ty, t: 1.4 };
    stats.passes++;
    v35t.cross[side] += 1;
    v48t.airCross[side] += 1;
    v29t.arcCross += 1;
    M.phase = 'pass';
    setPose(p, 'kick', 0.3);
    fxKickSwing(p, 1.2, '#ffd98a');
    fxPassWave(p, tx, ty, '#ffd98a');
    fxPop(p, 0.26);
    bubble(p, '🎯 공중 크로스!', '#ffd98a', 1.3);
    play.passLine = { x1: p.x, y1: p.y, x2: tx, y2: ty, t: 0.42, t0: 0.42, color: '#ffd98a' };
    say(U.josa(short(p.name), '이/가') + ' 측면에서 박스로 공을 띄웁니다 — ' +
      short(tgt.name) + ' 머리 위로 향합니다!', 'normal');
  }

  function resolveAirCross(ct) {
    var side = ct.side, defSide = side === 'home' ? 'away' : 'home';
    var gy = attackGoalY(side);
    ball.x = clamp(ball.x, 6, WORLD_W - 6);
    ball.y = clamp(ball.y, 4, WORLD_H - 4);
    /* v58 — 공중볼(aer): 코너·크로스에 키퍼가 나와 잡거나 쳐낸다 */
    if (v58GkClaim(side, defSide, false)) { return; }
    var atkBest = null, aV = -1e9, defBest = null, dV = -1e9, i, q, av, dv, near;
    for (i = 0; i < players.length; i++) {
      q = players[i];
      if (q.off || isGK(q)) { continue; }
      near = 18 - Math.hypot(q.x - ball.x, q.y - ball.y);
      if (q.side === side) {
        av = near * 1.15 + (q.player.stats.atk || 40) * 0.50 +
          ((q.player.set && q.player.set.jump) ? q.player.set.jump * 1.6 : 0) +
          (isFwdGroup(q) ? 8 : 0) + (q === ct.tgt ? 6 : 0);
        /* v98 ③ — 피지컬: 공중볼 경합의 몸싸움·점프 우위 */
        if (V98.on && V98.subOn) { av *= DS.subK(q.player, 'phy', 0.30); v98t.sub.phy += 1; }
        /* v61 — 공중전 지배자: 공중볼 후보 점수 자체를 끌어올린다(그 선수가 경합 승자가 될 확률↑) */
        var apbA = pbOf(q);
        if (apbA.airWin > 0) { av *= 1 + apbA.airWin; v61t.airWin[q.side] += 1; }
        if (q.side === 'home' && buffOf('target') > 0 && (q.pos === 'ST' || q.pos === 'CF')) { av += 12 * cardK(side); }
        /* v54 — 타겟맨 롤: 공중볼 경합에 강하다(등지는 플레이의 정점) */
        if (q.side === side) { av *= 1 + 0.18 * muAxis(side, 'wing'); }
        else { av *= 1 - 0.22 * muAxis(side === 'home' ? 'away' : 'home', 'flankWall'); }
        if (mroleOf(q) === 'target') { av += 14; v54t.targetWin[q.side] += 1; }
        else if (mroleOf(q) === 'poacher') { av -= 6; }
        if (av > aV) { aV = av; atkBest = q; }
      } else {
        dv = near * 1.15 + (q.player.stats.def || 40) * 0.55 + (isDefGroup(q) ? 7 : 0) +
          ((q.player.set && q.player.set.jump) ? q.player.set.jump * 1.1 : 0);
        if (V98.on && V98.subOn) { dv *= DS.subK(q.player, 'phy', 0.30); v98t.sub.phy += 1; }
        if (dv > dV) { dV = dv; defBest = q; }
      }
    }
    if (!atkBest) {
      var np = nearestToBall(side, 999);
      if (np) { giveBall(np); } else { play.phase = 'play'; }
      return;
    }
    /* v98 ③ — 크로스: 인플레이 크로스도 키커의 크로스 질이 공중볼 경합 승률을 밀어 준다 */
    if (V98.on && V98.subOn && typeof ct.q === 'number') { aV += ct.q * 10; }
    var aWin = clamp((aV * duelK(side)) / (Math.abs(dV * duelK(defSide)) + aV * duelK(side) + 0.001), 0.20, 0.80);
    v48t.airLand[side] += 1;
    v29t.headerContest += 1;
    if (V98.on && V98.subOn) {
      /* 공중볼 경합 — 양 팀 모두 참가, 이긴 쪽이 airWin */
      v98t.ab.airTry[side] += 1; v98t.ab.airTry[defSide] += 1;
    }
    if (defBest) {
      setPose(defBest, 'jump', 0.55);
      fxRing(defBest, '#bfe8ff', 0.95);
      bubbleUnique(defBest, '💪 공중볼 경합!', '#bfe8ff', 1.0);
    }
    /* v62 ② — 헤더가 맞부딪히면 솟구침 + 충돌 링/스파크 + 미세 셰이크(둘 다 가까울 때) */
    v62HeadClash(atkBest, (defBest && Math.hypot(atkBest.x - defBest.x, atkBest.y - defBest.y) < 9) ? defBest : null,
      defBest ? 1.05 : 0.9);
    SND.kick(0.45);
    if (!chance(aWin)) {
      /* 수비 승리 — 헤더 클리어런스: 공이 필드로 살아 나가 세컨볼·역습이 된다 */
      if (!defBest) { var np2 = nearestToBall(defSide, 999); if (np2) { giveBall(np2); } return; }
      var dirD = goalDir(defSide);
      var tx2 = clamp(50 + range(-24, 24), 10, WORLD_W - 10);
      var ty2 = clamp(ball.y + dirD * range(24, 42), 8, WORLD_H - 8);
      var recv = null, rv2 = -1e9, dd, opn;
      for (i = 0; i < players.length; i++) {
        q = players[i];
        if (q.side !== defSide || q.off || isGK(q) || q === defBest) { continue; }
        dd = Math.hypot(q.x - tx2, q.y - ty2);
        if (dd > 18) { continue; }
        opn = nearestOpponent(q, 18).dist;
        if (opn - dd * 0.4 > rv2) { rv2 = opn - dd * 0.4; recv = q; }
      }
      ball.x = clamp(ball.x, 6, WORLD_W - 6);
      ball.y = clamp(ball.y, 6, WORLD_H - 6);
      kickBall(defBest, tx2, ty2, clamp(Math.hypot(tx2 - ball.x, ty2 - ball.y) / 1.05, 30, 60), 'pass', recv, 1);
      ball.passFlag = false;
      bubble(defBest, '🧱 헤더 클리어!', '#bfe8ff', 1.2);
      say('🧱 수비가 공중볼을 머리로 걷어냅니다 — 세컨볼, 곧바로 역습 기회입니다!', 'tackle');
      if (V98.on && V98.subOn) { v98t.ab.duelWin[defSide] += 1; v98t.ab.airWin[defSide] += 1; }
      play.counterSide = defSide;
      play.counterT = 3.0;
      v19t.clearance += 1;
      v19t.secondBall += 1;
      if (defBest.rt) { defBest.rt.clr += 1; defBest.rt.dw += 1; }
      if (V98.on && V98.subOn) { v98t.ab.airWin[defSide] += 1; }
      return;
    }
    /* 공격 승리 — 크로스 높이로 마무리 종류 결정 */
    if (atkBest.rt) { atkBest.rt.dw += 1; }
    if (V98.on && V98.subOn) { v98t.ab.crossOk[side] += 1; v98t.ab.duelWin[side] += 1; v98t.ab.airWin[side] += 1; }
    var h = ct.hgt || 2.4;
    var tek = clamp(((atkBest.player && atkBest.player.t) || 5) / 10, 0.1, 1);
    var kind;
    if (h >= 3.5) { kind = chance(0.48) ? 'acro' : 'header'; }
    else if (h >= 2.2) { kind = chance(0.06 + tek * 0.08) ? 'acro' : 'header'; }
    else { kind = chance(0.62) ? 'volley' : 'header'; }
    var dist = Math.hypot(atkBest.x - 50, atkBest.y - gy);
    var fin, fk;
    if (kind === 'volley') {
      fk = 'volley';
      fin = { kind: 'volley', pose: 'kick', color: '#ffb066', acc: V48.volleyAcc, xgK: V48.volleyXg,
        bubble: '🔥 논스톱 발리!',
        say: U.josa(short(atkBest.name), '이/가') + ' 크로스를 논스톱 발리로 때립니다! 발을 떠난 공이 골문을 향합니다!' };
      setPose(atkBest, 'kick', 0.4);
      fxKickSwing(atkBest, 2.0, '#ffb066');
    } else if (kind === 'acro') {
      var over = h >= 4.0 || chance(0.45);
      fk = over ? 'overhead' : 'acro';
      fin = { kind: 'acro', pose: 'acro', color: '#c3a6ff', acc: V48.acroAcc, xgK: V48.acroXg,
        bubble: over ? '🌀 오버헤드 킥!' : '🤸 아크로바틱!', poseDur: 0.7,
        say: U.josa(short(atkBest.name), '이/가') + (over ? ' 몸을 젖혀 오버헤드 킥!' : ' 공중에서 아크로바틱한 발리!') + ' 상상 이상의 마무리입니다!' };
      setPose(atkBest, 'acro', 0.7);
      fxKickSwing(atkBest, 2.6, '#c3a6ff');
      fxSparks(atkBest.x, atkBest.y, 12, '#c3a6ff', 9);
      kickCam(1.9, 0.2);
    } else {
      var dive = chance(clamp(0.24 + (3.0 - Math.min(3.0, h)) * 0.10, 0.16, 0.48));
      fk = dive ? 'dive' : 'header';
      fin = { kind: 'header', pose: 'header', color: '#ffe28a', acc: V48.headAcc, xgK: V48.headXg,
        bubble: dive ? '🤯 다이빙 헤더!' : '💥 파워 헤더!', poseDur: 0.6,
        say: dive
          ? U.josa(short(atkBest.name), '이/가') + ' 몸을 던져 다이빙 헤더! 골문을 강타합니다!'
          : U.josa(short(atkBest.name), '이/가') + ' 솟아올라 파워 헤더! 공이 골문으로 꽂힙니다!' };
      setPose(atkBest, 'header', 0.6);
      fxRing(atkBest, '#ffe28a', 1.15);
      fxSparks(atkBest.x, atkBest.y, 8, '#ffe28a', 8);
      kickCam(1.5, 0.18);
    }
    v48t.finish[fk] += 1;
    v48t.finishShot[side] += 1;
    if (atkBest.side === 'home') { charge(1.3); } else { charge(0.7); }
    shoot(atkBest, dist, fin);
  }

  function save(gk, parry) {
    stats.saves++;
    if (gk.rt) { gk.rt.sv += 1; }
    /* v98 ⑦ — 선방 가점을 낮추고(0.55 → 0.18) 포지션별 보너스가 골키퍼 평점을 만든다.
       v97c는 선방 한 번에 +0.55 라, 선방 5개면 평점이 10 에 붙어 늘 GK가 MVP 였다. */
    addRating(gk, (V98.on && V98.rateOn) ? 0.18 : 0.55);
    if (gk.side === 'home') { charge(2.2); }
    /* v45 — 수비 카드가 켜진 동안 골문을 닫아낸 장면은 '잠금' 콜아웃으로 체감시킨다 */
    if (gk.side === 'home' && (buffOf('parkbus') > 0 || buffOf('def') > 0)) {
      v45t.lockSave += 1;
      tacCall('🛡️ 잠금!', '#9fc4e8');
    }
    bubble(gk, parry ? '🧤 쳐냅니다!' : '🧤 슈퍼 세이브!', '#9fe8ff', 1.6);
    fxRing(gk, '#9fe8ff', 1.15);
    /* v25 ② — 선방 성공: 방패/섬광 링 + 글러브 섬광 */
    fxShieldRing(gk);
    fxKickSwing(gk, 1.4, '#d8f6ff');
    /* v95 — 선방 손맛: 글러브 앞 충격 링 + 몸이 미끄러진 잔디 자국 */
    fxImpact(gk.x, gk.y, 1.2, 1.35, '#e6faff');
    fxSlideMark(gk, 2.2);
    fxGrass(gk, 4);
    kickCam(2.4, 0.28);
    fxPop(gk, 0.42);
    SND.groan();
    SND.cheer(0.34, 1.0);
    crowdUp(0.42);
    setSit('save', short(gk.name) + (parry ? ' 쳐내기' : ' 선방'), true);
    /* v62 ② — 슈퍼세이브·PK 선방 순간에만 웹툰 컷인(모든 선방에 띄우지 않는다) */
    if (v62t.on && v62t.suppress === 0 && (parry || (v62t.shot && (v62t.shot.pk || v62t.shot.xg >= 0.30)))) {
      webtoonCutin('save', (v62t.shot && v62t.shot.pk ? 'PK 선방' : (parry ? '쳐냈다' : '슈퍼세이브')) + ' · ' + minute() + "'",
        { name: short(gk.name) });
    }
    /* v61 — 역습 시발점: 선방 직후 곧바로 전진 배급·역습 창이 열린다 */
    var svpb = pbOf(gk);
    if (svpb.gkCounter > 0) {
      play.counterSide = gk.side;
      play.counterT = Math.max(play.counterT || 0, 1.4 + svpb.gkCounter * 2.2);
      v61t.counterStart[gk.side] += 1;
      if (gk.side === 'home') { tacCall('🚀 역습 시발점!', '#ffc07a'); }
    }
    say(parry
      ? '🧤 ' + U.josa(short(gk.name), '이/가') + ' 공을 잡지 않고 옆으로 쳐냅니다!'
      : '🧤 ' + U.josa(short(gk.name), '이/가') + ' 슈퍼 세이브! ' + pick([
        '새끼손가락으로 쳐냅니다!', '몸을 날려 막아냅니다!', '반사 신경이 미쳤습니다!', '골문을 닫아버립니다!'
      ]), 'save');
    sayExp(pick([
      '반사 신경보다 위치 선정이 좋았습니다. 미리 각을 줄여 놓았어요.',
      '손끝 하나로 골을 막았습니다. 저게 클래스입니다.',
      '몸을 던질 준비가 되어 있었습니다. 수비 조직이 도와준 장면이죠.'
    ]));
  }

  /* ═════════════════════ v49 — 진짜 축구 경기 연출 4종 ═════════════════════
     모두 '경기당 몇 번'으로 제한하는 쿨타임·상한을 V49 표에서 읽는다. */
  function v49Cool(k, side, v) { if (v49t.cool[k]) { v49t.cool[k][side] = v; } }
  function v49CoolOk(k, side) { return !v49t.cool[k] || v49t.cool[k][side] <= 0; }
  function v49ShortOf(side) { return (cfg && (side === 'home' ? cfg.homeShort : cfg.awayShort)) || (side === 'home' ? '홈' : '원정'); }

  /* ── ① 골키퍼 펀칭 · 골대 → 세컨드볼(리바운드) 싸움 ── */
  function v49ParryReady(gk, s) {
    if (!gk || !s || v49t.reb) { return false; }
    var defSide = gk.side;
    if (!v49CoolOk('parry', defSide)) { return false; }
    if (v49t.parry[defSide] >= V49.parryMax) { return false; }
    var ox = (s.ox != null) ? s.ox : 50, oy = (s.oy != null) ? s.oy : s.gy;
    var d = Math.hypot(ox - 50, oy - s.gy);
    if (d > 24) { return false; }              /* 근거리·박스 앞 슛만 쳐낸다 */
    /* v58 — 핸들링: 두 손으로 잡아낼 수 있는 공은 쳐내지 않는다(세컨드볼 발생이 줄어든다).
       핸들링이 낮은 키퍼는 위험한 자리에서도 공을 튕겨낸다. */
    var hanK = (gk.player && DS.subK) ? DS.subK(gk.player, 'han', 0.26) : 1;
    var pParry = clamp(V49.parry * (1 - (hanK - 1) * 2.2), 0.05, 0.46);
    /* v61 — 거미손: 공을 흘리지 않고 잡아내는 비율이 오른다(펀칭·세컨드볼 감소) */
    var gspb = pbOf(gk);
    if (gspb.gkSpill > 0) { pParry *= (1 - clamp(gspb.gkSpill, 0, 0.8)); }
    v58t.hanN += 1; v58t.hanMul += pParry / (V49.parry || 1);
    if (chance(pParry)) { v58t.hanParry[defSide] += 1; return true; }
    return false;
  }

  function v49LiveRebound(atkSide, gkSide, x, y, tag) {
    var dir = goalDir(atkSide);
    ball.carrier = null; ball.from = null; ball.receiver = null;
    ball.shot = null; ball.contest = null; ball.offside = null;
    ball.aim = null; ball.dur = 0; ball.flight = 0; ball.bounces = 0;
    ball.x = clamp(x, 12, WORLD_W - 12);
    ball.y = clamp(y, 5, WORLD_H - 5);
    v50ScriptedMove();                      /* v50 — 리바운드 재배치 */
    ball.z = 0.55; ball.vz = 0;
    ball.kind = 'idle'; ball.trail = [];
    ball.vx = (ball.x < 50 ? 1 : -1) * range(5, 10);
    ball.vy = -dir * range(1.5, 5.5);
    play.looseT = 0;
    play.phase = 'play';
    M.phase = 'play';
    /* v82 ⑤ — 쇄도: 흘러나온 공에 공격수들이 먼저 달려든다(재슈팅·걷어내기 공방) */
    play.rebSurgeT = V82.on ? V82.surgeT : 0;
    v82t.rebScramble += 1;
    if (tag === 'parry') { v82t.parry += 1; } else if (tag === 'post') { v82t.post += 1; }
    v49t.cool.parry[gkSide] = V49.parryCool;
    v49t.reb = { t: V49.rebT, atk: atkSide, gkSide: gkSide, min: minute(), x: ball.x, y: ball.y, tag: tag || 'parry' };
  }

  function v49Parry(gk, s) {
    var atkSide = gk.side === 'home' ? 'away' : 'home';
    var gy = attackGoalY(atkSide);            /* 키퍼가 지키는 골문 */
    var dir = goalDir(atkSide);
    var right = !(s && s.tx < 50);
    var rx = right ? range(60, 74) : range(26, 40);
    var ry = gy - dir * range(6, 12);
    v49t.parry[gk.side] += 1;
    v49LiveRebound(atkSide, gk.side, rx, ry, 'parry');
    kickCam(1.5, 0.2);
    fxRing(gk, '#9fe8ff', 1.0);
    fxSparks(gk.x, gk.y, 6, '#9fe8ff', 7);
    bubbleUnique(gk, '🧤 쳐냅니다!', '#9fe8ff', 1.4);
    tacCall('🧤 세컨드볼!', '#9fe8ff');
    say('🧤 ' + U.josa(short(gk.name), '이/가') + ' 잡지 않고 쳐냅니다! 세컨드볼!', 'save');
    say('박스 앞으로 흐른 공 — 공격수 쇄도와 수비 클리어의 싸움이 시작됩니다!', 'shot');
    crowdUp(0.3);
    v25t.save += 0;
  }

  function v49PostReady(defSide) {
    if (v49t.reb) { return false; }
    if (!v49CoolOk('parry', defSide)) { return false; }
    if (v49t.postReb[defSide] >= 2) { return false; }
    return chance(V49.postReb);
  }

  /* 골대·크로스바를 맞고 나온 공이 박스 안에 살아 세컨드볼로 이어진다 */
  function v49Post(p, defSide) {
    var atkSide = p.side;
    var gy = attackGoalY(atkSide), dir = goalDir(atkSide);
    var rx = clamp(p.x + range(-6, 6), 30, 70);
    var ry = gy - dir * range(4, 9);
    v49t.postReb[defSide] += 1;
    v49LiveRebound(atkSide, defSide, rx, ry, 'post');
    bubbleUnique(p, '😱 살아 있다!', '#9fe8ff', 1.4);
    tacCall('😱 세컨드볼!', '#9fe8ff');
    say('😱 골대를 맞고 나온 공이 살아 있습니다 — 세컨드볼! 쇄도합니다!', 'shot');
    SND.post();
    crowdUp(0.34);
  }

  /* 가장 먼저 닿은 선수가 원터치 세컨드볼 슛 또는 걷어내기로 연결한다 */
  function v49ReboundResolve(p, rb) {
    v49t.reb = null;
    if (!p) { return; }
    var atk = rb.atk, dn = short(p.name);
    if (p.side === atk) {
      v49t.rebWin[atk] += 1;
      giveBall(p);
      var dist = Math.abs(p.y - attackGoalY(atk));
      if (dist < 20 && chance(V49.rebShot)) {
        v49t.rebShot[atk] += 1;
        bubbleUnique(p, '⚡ 세컨볼!', '#ffe28a', 1.5);
        tacCall('⚡ 세컨드볼 슛!', '#ffe28a');
        say('⚡ 세컨드볼 쇄도! ' + U.josa(dn, '이/가') + ' 흐른 공을 원터치로 때립니다!', 'shot');
        fxSparks(p.x, p.y, 10, '#ffe28a', 9);
        fxRing(p, '#ffe28a', 1.15);
        kickCam(1.6, 0.2);
        shoot(p, dist, {
          kind: 'rebound', pose: 'kick', color: '#ffe28a', acc: -0.03, xgK: V49.rebXg,
          bubble: '⚡ 세컨볼 슛!',
          say: U.josa(dn, '이/가') + ' 흐른 공을 그대로 원터치 슈팅! 골문이 열려 있습니다!'
        });
      } else {
        bubbleUnique(p, '⚡ 세컨볼!', '#c8f169', 1.3);
        say('⚡ ' + U.josa(dn, '이/가') + ' 세컨드볼을 잡아냅니다 — 두 번째 공격이 이어집니다!', 'normal');
      }
    } else {
      v49t.rebClear[p.side] = (v49t.rebClear[p.side] || 0) + 1;
      var dirD = goalDir(p.side);
      ball.x = p.x; ball.y = p.y;
      kickBall(p, clamp(50 + range(-26, 26), 8, 92), clamp(p.y + dirD * range(30, 46), 6, WORLD_H - 6), 58, 'pass', null, 1);
      ball.passFlag = false;
      bubbleUnique(p, '🧱 걷어낸다!', '#bfe8ff', 1.2);
      say('🧱 ' + U.josa(dn, '이/가') + ' 세컨드볼을 걷어냅니다!', 'tackle');
      play.counterSide = p.side;
      play.counterT = 3.0;
      if (p.rt) { p.rt.clr += 1; }
      v19t.clearance += 1;
    }
  }

  /* ── ② 1:1 뒷공간 → 스위퍼 키퍼(골키퍼 튀어나오기) ── */
  function v49SweepStart(q, force) {
    if (!q || q.off || v49t.sweep || ball.offside) { return false; }
    var defSide = q.side === 'home' ? 'away' : 'home';
    var gk = goalkeeper(defSide);
    if (!gk || gk.off) { return false; }
    if (!force && (!v49CoolOk('sweep', defSide) || v49t.sweepTry[defSide] >= V49.sweepMax)) { return false; }
    /* v61 — 스위퍼 키퍼: 나올 확률이 오르고, 수비 라인이 조금 더 높아도 전진 컷을 시도한다 */
    var swpb = pbOf(gk);
    if (swpb.gkSweep > 0) {
      if (progressOf(q.side, q.y) < V49.sweepProg - swpb.gkSweep * 0.06) { return false; }
    } else if (progressOf(q.side, q.y) < V49.sweepProg) { return false; }
    if (Math.abs(q.x - 50) > 28) { return false; }
    var nd = nearestOpponent(q, 34);
    if (nd.player && nd.dist < 3.4) { return false; }       /* 수비가 붙어 있으면 단독 1:1 이 아니다 */
    if (!force) {
      var swK = swpb.gkSweep > 0 ? clamp(V49.sweepK * (1 + swpb.gkSweep), 0, 0.92) : V49.sweepK;
      if (!chance(swK)) { return false; }
    }
    v49t.sweepTry[defSide] += 1;
    v49t.cool.sweep[defSide] = V49.sweepCool;
    gk.sweepT = V49.sweepHold;
    v49t.sweep = { side: defSide, gk: gk, atk: q, t: V49.sweepHold, min: minute() };
    setPose(gk, 'run', 0.5);
    bubbleUnique(gk, '🧤 튀어나온다!', '#9fe8ff', 1.3);
    tacCall('🧤 스위퍼 키퍼!', '#9fe8ff');
    say('🧤 ' + U.josa(short(gk.name), '이/가') + ' 각도를 좁히러 페널티박스 경계까지 튀어나옵니다!', 'tactic');
    return true;
  }

  /* 단독 돌파 상황을 매 프레임 감시한다 — 패스에서 시작하지 않아도,
     공을 몰고 수비 라인을 다 지나온 공격수가 보이면 키퍼가 나온다. */
  function v49SweepWatch() {
    var car = ball.carrier;
    if (!car || isGK(car) || v49t.sweep) { return; }
    var side = car.side, defSide = side === 'home' ? 'away' : 'home';
    if (!v49CoolOk('sweep', defSide) || v49t.sweepTry[defSide] >= V49.sweepMax) { return; }
    if (progressOf(side, car.y) < V49.sweepProg) { return; }
    if (Math.abs(car.x - 50) > 26) { return; }
    var nd = nearestOpponent(car, 26);
    if (nd.player && nd.dist < 5.0) { return; }            /* 수비가 붙어 있으면 1:1 이 아니다 */
    if (v49t.sweepWait[defSide] > simTime) { return; }
    if (!chance(0.5)) { v49t.sweepWait[defSide] = simTime + 7; return; }
    v49SweepStart(car, true);
  }

  /* 1:1 찬스 콜아웃은 한 번만 (엔진에는 영향 없음) */
  function v49OneOnOne(p) {
    if (v49t.oneOnOneT > simTime - 6) { return; }
    v49t.oneOnOneT = simTime;
    bubbleUnique(p, '🎯 1:1 찬스!', '#ffe28a', 1.2);
    tacCall('🎯 1:1 찬스!', '#ffe28a');
  }

  function v49SweepEnd(reason) {
    var sw = v49t.sweep;
    if (sw) {
      if (sw.gk) { sw.gk.sweepT = 0; }
      if (reason) { v49t.sweepEnd[reason] = (v49t.sweepEnd[reason] || 0) + 1; }
      if (v49t.sweepLog && v49t.sweepLog.length < 40) {
        v49t.sweepLog.push({ min: minute(), atk: sw.atk ? sw.atk.name : '', reason: reason || '',
          car: ball.carrier ? ball.carrier.name + '/' + ball.carrier.side : '-', kind: ball.kind,
          t: Math.round((V49.sweepHold - sw.t) * 10) / 10 });
      }
    }
    v49t.sweep = null;
  }

  function v49SweepDuel(gk, car) {
    var defSide = gk.side;
    v49t.sweepDuel += 1;
    var gkP = clamp(0.30 + ((gk.player.stats.spd || 45) / 100) * 0.22 + ((gk.player.t || 5) / 10) * 0.12, 0.24, 0.64);
    gkP = clamp(gkP + (DS.subK(gk.player, 'one', 0.30) - 1) * 0.55, 0.16, 0.74);
    /* v61 — 거미손: 1:1 저지 승률 추가 상승 */
    var onepb = pbOf(gk);
    if (onepb.gkSave > 0) { gkP = clamp(gkP + onepb.gkSave * 0.55, 0.16, 0.80); }
    v58t.oneN += 1; v58t.oneMul += gkP;
    var atkP = clamp(dribbleSkill(car) * 0.95, 0.15, 0.75);
    setPose(gk, 'tackle', 0.4);
    fxSparks(gk.x, gk.y, 7, '#9fe8ff', 8);
    kickCam(1.5, 0.2);
    if (chance(gkP / (gkP + atkP))) {
      /* 키퍼 승리 — 과감한 전진 클리어 */
      v49t.sweepClear[defSide] += 1;
      v58t.oneWin[defSide] += 1;
      var dirD = goalDir(defSide);
      ball.x = car.x; ball.y = car.y;
      kickBall(gk, clamp(50 + range(-26, 26), 8, 92), clamp(car.y + dirD * range(28, 44), 6, WORLD_H - 6), 60, 'pass', null, 1);
      ball.passFlag = false;
      bubbleUnique(gk, '🧤 전진 클리어!', '#9fe8ff', 1.5);
      tacCall('🧤 키퍼 클리어!', '#9fe8ff');
      say('🧤 ' + U.josa(short(gk.name), '이/가') + ' 과감하게 나와 발로 걷어냅니다!', 'save');
      play.counterSide = defSide;
      play.counterT = 2.6;
      v49SweepEnd();
      return;
    }
    /* 공격수 승리 — 제치거나 먼저 때린다 */
    v49t.sweepBeaten[defSide] += 1;
    gk.stun = Math.max(gk.stun || 0, 0.8);
    bubbleUnique(car, '🎯 1:1 찬스!', '#ffe28a', 1.4);
    tacCall('🎯 1:1 찬스!', '#ffe28a');
    say('🎯 1:1 찬스! ' + U.josa(short(gk.name), '을') + ' 앞에 두고 ' + U.josa(short(car.name), '이/가') + ' 해법을 찾습니다!', 'shot');
    var dist = Math.abs(car.y - attackGoalY(car.side));
    v49SweepEnd();
    giveBall(car);
    if (dist < 32) {
      bubbleUnique(car, '🧊 침착한 마무리!', '#ffe98a', 1.5);
      fxRing(car, '#ffe98a', 1.1);
      shoot(car, dist, {
        kind: 'chip', pose: 'kick', color: '#ffe98a', acc: 0.02, xgK: V49.chipXg,
        bubble: '🧊 침착한 마무리!',
        say: U.josa(short(car.name), '이/가') + ' 키퍼를 제치고 빈 골문을 향해 침착하게 밀어 넣습니다!'
      });
    }
  }

  /* ── ③ 2:1 원투(월) 패스 · 오버래핑 ── */
  function v49GiveGoReady(p, q) {
    if (!q || q.off || isGK(q)) { return false; }
    if (v49t.oneTwo[p.side] >= V49.giveGoMax) { return false; }
    if (!v49CoolOk('giveGo', p.side)) { return false; }
    var d = Math.hypot(q.x - p.x, q.y - p.y);
    if (d < 6 || d > 26) { return false; }
    /* 골문 앞에서는 원투보다 슛·크로스가 먼저다 */
    if (progressOf(p.side, p.y) > 0.86 && Math.abs(p.x - 50) < 22) { return false; }
    var nd = nearestOpponent(p, 8);
    if (nd.player && nd.dist < 1.6) { return false; }
    /* v82 ④ — 주고 뛰기 강화: 패스한 선수가 제자리에 서지 않고 빈 공간으로 들어간다 */
    var v82go = V82.on ? V82.giveGoAdd : 0;
    var ok = chance(clamp(V49.giveGo + v82go, 0.05, 0.92));
    if (ok && V82.on) { v82t.giveGo += 1; }
    return ok;
  }

  /* 패스 준 선수가 제자리에 서지 않고 앞 빈 공간으로 침투 — 같은 측면 풀백은 오버래핑 */
  function v49Overlap(p) {
    var best = null, bv = -1e9, i, q, d, fwd;
    var dir = goalDir(p.side);
    for (i = 0; i < players.length; i++) {
      q = players[i];
      if (q === p || q.side !== p.side || q.off || isGK(q)) { continue; }
      if (!(q.pos === 'LB' || q.pos === 'RB' || q.pos === 'LWB' || q.pos === 'RWB')) { continue; }
      if ((q.x < 50) !== (p.x < 50)) { continue; }          /* 같은 측면만 */
      fwd = (p.y - q.y) * dir;                              /* q 가 뒤에 있으면 양수 */
      if (fwd < -3 || fwd > 22) { continue; }
      d = Math.hypot(q.x - p.x, q.y - p.y);
      if (d < 4 || d > 26) { continue; }
      if (isOffsidePos(q)) { continue; }
      if (20 - d > bv) { bv = 20 - d; best = q; }
    }
    if (!best) { return false; }
    best.runTo = { x: clamp(best.x + (best.x < 50 ? -1.5 : 1.5), 5, WORLD_W - 5), y: clamp(p.y + dir * range(8, 16), 5, WORLD_H - 5) };
    best.runT = 1.9;
    best.overlapT = 2.2;
    v49t.overlap[p.side] += 1;
    if (chance(0.6)) { bubbleUnique(best, '↗ 오버래핑!', '#c8f169', 1.2); }
    return true;
  }

  /* ── ④ 88분+ 골키퍼 공격 가담 · 리드 팀 시간 끌기 ── */
  function v49GkUpOn(side) {
    if (v49t.gkUp) { return false; }
    if (minute() < V49.gkMin) { return false; }
    if (v49t.gkUpN[side] >= V49.gkMax) { return false; }
    var mine = side === 'home' ? M.homeScore : M.awayScore;
    var opp = side === 'home' ? M.awayScore : M.homeScore;
    if (opp - mine === 1) { return true; }                  /* 1점 차로 뒤지는 팀 */
    var ko = cfg && (cfg.kind === 'cup' || cfg.kind === 'cont');
    return !!(ko && mine <= opp);                           /* 토너먼트 탈락 위기 동점/열세 */
  }

  function v49GkUp(side, left) {
    var gk = goalkeeper(side);
    if (!gk) { return false; }
    var gy = attackGoalY(side), dir = goalDir(side);
    var gx = clamp(50 + (left ? 3.5 : -3.5), 42, 58);
    var gyy = clamp(gy - dir * 10.5, 6, WORLD_H - 6);
    sendTo(gk, gx, gyy);
    /* 세트피스 대형처럼 바로 박스 안에 자리를 잡는다 — 골문에서 100단위를 달려올 시간이 없다
       (실제로도 골키퍼가 코너 때 전력으로 뛰어오는 장면을 한 번에 보여 주는 연출) */
    gk.x = gx; gk.y = gyy;
    gk.tx = gx; gk.ty = gyy;
    fxRing(gk, '#ffe98a', 1.3);
    fxDust(gk, 4, 1.3);
    bubbleUnique(gk, '🧤 올라온다!', '#ffe98a', 3.0);
    setPose(gk, 'run', 0.6);
    v49t.gkUp = { side: side, gk: gk, t: 8.0 };
    v49t.gkUpN[side] += 1;
    banner('🧤 골키퍼 공격 가담!', v49ShortOf(side) + ' · 마지막 승부수', 'goalnote');
    bannerT = 2.4;
    tacCall('🧤 키퍼까지 올라옵니다!!', '#ffe98a');
    say('🧤 골키퍼까지 올라옵니다!! ' + v49ShortOf(side) + ' — 골문을 비우고 박스 안 헤더 경합에 가담합니다!', 'tactic');
    crowdUp(0.6);
    return true;
  }

  function v49WasteTick() {
    var c = ball.carrier;
    if (!c || isGK(c) || play.phase !== 'play') { return; }
    var side = c.side;
    var mine = side === 'home' ? M.homeScore : M.awayScore;
    var opp = side === 'home' ? M.awayScore : M.homeScore;
    if (mine - opp !== 1) { return; }                       /* 1점 차 리드 팀만 */
    if (minute() < V49.wasteMin) { return; }
    if (c.wasteT > 0) { return; }
    if (v49t.waste[side] >= V49.wasteMax) { return; }
    if (!v49CoolOk('waste', side)) { return; }
    if (progressOf(side, c.y) < 0.74 || Math.abs(c.x - 50) < 24) { return; }   /* 코너 플래그 부근 */
    c.wasteT = V49.wasteHold;
    v49t.waste[side] += 1;
    v49Cool('waste', side, V49.wasteCool);
    bubbleUnique(c, '⏳ 시간 끌기', '#bfe8ff', 2.0);
    tacCall('⏳ 시간 끌기', '#bfe8ff');
    say('⏳ ' + v49ShortOf(side) + '가 코너 부근에서 시간을 끕니다 — 무리하지 않고 볼을 지킵니다.', 'tactic');
  }

  /* 매 프레임: 쿨타임 · 세컨드볼 쇄도 · 스위퍼 키퍼 경합 · 키퍼 복귀 · 시간 끌기 */
  function v49Tick(dt) {
    var k, o;
    for (k in v49t.cool) {
      if (!v49t.cool.hasOwnProperty(k)) { continue; }
      o = v49t.cool[k];
      if (o.home > 0) { o.home = Math.max(0, o.home - dt); }
      if (o.away > 0) { o.away = Math.max(0, o.away - dt); }
    }
    if (play.phase !== 'play') { return; }
    var rb = v49t.reb;
    if (rb) {
      rb.t -= dt;
      var best = null, bd = 999, i, q, d;
      for (i = 0; i < players.length; i++) {
        q = players[i];
        if (q.off || isGK(q)) { continue; }
        d = Math.hypot(q.x - ball.x, q.y - ball.y);
        if (d < bd) { bd = d; best = q; }
      }
      if (best && (bd < V49.rebR || rb.t <= 0)) { v49ReboundResolve(best, rb); return; }
    }
    var sw = v49t.sweep;
    if (!sw) { v49SweepWatch(); sw = v49t.sweep; }
    if (sw) {
      sw.t -= dt;
      var gk = sw.gk;
      if (!gk || gk.off) { v49SweepEnd('other'); }
      else {
        var atk = sw.atk, car = ball.carrier;
        /* 공이 다른 선수(수비·동료)에게 넘어갔으면 1:1 은 끝났다 */
        if (car && car !== atk) { v49SweepEnd('lost'); }
        else if (car === atk) {
          var dg = Math.hypot(gk.x - car.x, gk.y - car.y);
          var prog = progressOf(atk.side, car.y);
          if (dg < 8.5 || (prog > 0.86 && dg < 11)) { v49SweepDuel(gk, car); }
          else if (sw.t <= 0) { v49SweepEnd('timeout'); }
        } else if (sw.t <= 0) {
          /* 패스가 도달하지 못했다 → 키퍼 복귀 */
          v49SweepEnd('timeout');
        }
      }
    }
    if (v49t.gkUp) {
      v49t.gkUp.t -= dt;
      if (v49t.gkUp.t <= 0) { v49t.gkUp = null; }
    }
    v49WasteTick();
  }

  /* v84 — 그물 타격: 파동의 중심(좌/중/우 · 상/하)과 세기. 메쉬가 여기서부터 출렁인다. */
  function netHit(side, x, y, z, sp) {
    var amp = clamp(0.5 + sp / 22, 0.55, 1.8) * V84.ripAmp * V105.ripK;
    netFx = { t: V84.ripT, t0: V84.ripT, side: side, amp: amp,
      imp: { x: x, y: y, z: Math.max(0.25, z) }, hitN: (netFx.hitN || 0) + 1 };
    v84t.netHit += 1;
    if (netFx.amp > v84t.ripMax) { v84t.ripMax = Math.round(netFx.amp * 100) / 100; }
    /* v105 ③ — 사운드 3단의 2단: 묵직한 그물 임팩트(킥 + 낮은 텅 + 그물 노이즈) */
    SND.kick(0.45);
    try { SND.netThump(0.85); } catch (eNT) { /* 무시 */ }
    fxSparks(x, y, 9, '#f2fffb', 7, 1.1);
    /* v95 — 그물 타격 손맛: 맞은 자리에 작은 충격 링 + 그물 천 조각이 튀는 먼지 */
    fxImpact(x, y, Math.max(0.4, z), 1.15, '#f4fffa');
    spawnPart({ kind: 'dust', x: x, y: y, z: Math.max(0.4, z), vx: 0, vy: 0, vz: 1.2,
      g: 6, drag: 3.2, t0: 0.4, size: 1.1, color: 'rgba(236,255,248,0.85)', a0: 0.5, front: true });
  }

  /* v84 — 그물 속 공 물리. 골라인을 넘은 공이 그물 안쪽 깊이까지 진행하고,
     뒷그물·옆그물에 닿으면 속도가 죽으면서 잔디 위로 떨어진다. 그물 상자 밖으로는 나가지 않는다. */
  function updateNetBall(dt) {
    var nt = ball.net;
    if (!nt) { return; }
    nt.t += dt;
    var gy = attackGoalY(nt.side), dir = goalDir(nt.side);
    var hw = V84.halfW, depth = V84.netD, barH = goalBarWorld();
    ball.x += ball.vx * dt;
    ball.y += ball.vy * dt;
    var sIn = (ball.y - gy) * dir;
    var spNow = Math.hypot(ball.vx, ball.vy);
    if (!nt.hit) {
      var hitBack = sIn >= depth - 0.7;
      var hitSide = Math.abs(ball.x - 50) >= hw - 0.75;
      if (hitBack || hitSide) {
        if (hitBack) { ball.y = gy + dir * (depth - 0.7); }
        ball.x = clamp(ball.x, 50 - hw + 0.75, 50 + hw - 0.75);
        netHit(nt.side, ball.x, ball.y, Math.min(ball.z, barH * 0.94), spNow);
        nt.hit = true; nt.hz = ball.z;
        /* 그물이 밀려나며 공을 살짝 되민다 — 골문 밖으로 나가지 않을 만큼만 */
        ball.vx *= -0.16;
        ball.vy = -dir * Math.min(4.6, spNow * 0.15);
        ball.vz = Math.min(ball.vz, 0);
      }
    }
    var drag = nt.hit ? Math.exp(-V84.netDrag * dt) : Math.exp(-1.15 * dt);
    ball.vx *= drag; ball.vy *= drag;
    if (nt.hit) {
      /* 공중에서 그물에 닿았으면 잔디로 떨어진다 */
      ball.vz -= V84.netFall * dt;
      ball.z += ball.vz * dt;
      if (ball.z <= 0) {
        ball.z = 0;
        if (ball.vz < -1.5) { ball.vz = -ball.vz * 0.32; ball.vx *= 0.72; ball.vy *= 0.72; }
        else { ball.vz = 0; }
      }
    }
    /* 그물 상자 경계 */
    var s2 = (ball.y - gy) * dir;
    if (s2 < 0.15) { ball.y = gy + dir * 0.15; if (ball.vy * dir < 0) { ball.vy = 0; } }
    if (s2 > depth - 0.5) { ball.y = gy + dir * (depth - 0.5); if (ball.vy * dir > 0) { ball.vy = 0; } }
    ball.x = clamp(ball.x, 50 - hw + 0.5, 50 + hw - 0.5);
    ball.z = Math.min(ball.z, barH * 0.96);
    if (Math.hypot(ball.vx, ball.vy) < 0.05) { ball.vx = 0; ball.vy = 0; }
    if (s2 > v84t.entryDepthMax) { v84t.entryDepthMax = Math.round(s2 * 100) / 100; }
    if (netFx.t > 0) { v84t.ripFrames += 1; }
  }

  function goal(scorer, side) {
    var i;
    var mn = minute();
    var half = mn < 45 ? 0 : 1;
    if (side === 'home') {
      M.homeScore++;
      halfScore[half][0]++;
      addRating(scorer, 1.05);
      charge(14);
    } else {
      M.awayScore++;
      halfScore[half][1]++;
      for (i = 0; i < players.length; i++) {
        if (players[i].side === 'home' && (isGK(players[i]) || isDefGroup(players[i]))) { addRating(players[i], -0.12); }
      }
      charge(8);
    }
    lastScorerSide = side;
    if (scorer && scorer.__gkUp) { v49t.gkUpGoal[side] += 1; scorer.__gkUp = false; }
    var r = ratingOf(scorer);
    if (r) { r.goals++; }
    var assistName = '';
    var assister = ball.assist && ball.assist !== scorer ? ball.assist : null;
    if (side === 'home' && assister) {
      var ar = ratingOf(assister);
      if (ar) { ar.assists++; ar.rating = clamp(ar.rating + 0.55, 3.5, 10); assistName = assister.name; }
    }
    goals.push({ min: mn, half: half, side: side, name: scorer.name, assist: assistName });
    updateScoreboard();
    var isHome = side === 'home';
    setPose(scorer, 'celebrate', 2.4);
    fxRing(scorer, '#ffe98a', 1.35);
    kickCam(3.6, 0.36);
    flash.t = flash.t0;
    flash.side = side;
    flash.name = short(scorer.name);
    flash.score = M.homeScore + ' : ' + M.awayScore;
    fxPop(scorer, 0.5);
    bubble(scorer, '⚽ 골!', '#ffe98a', 1.8);
    /* v91 — 화면 중앙 아케이드 GOAL!! 팝업이 생겼으므로 상단 중복 배너는 내린다
       (같은 'GOAL!' 두 번 — 배너는 킥오프·하프타임 안내에 계속 쓴다) */
    clearBanner();
    bannerT = 0;
    dead(1.5);
    setSit(isHome ? 'goal' : 'conceded', short(scorer.name) + (isHome ? ' 득점' : ' 실점'), true);
    /* ── v17 골 연출: 골망 출렁임 · 관중 폭발 · 사운드 ──
       v84 — 출렁임은 공이 그물에 실제로 닿는 순간(netHit)에 시작한다. */
    crowdUp(1);
    for (i = 0; i < 26; i++) { spawnFlash(); }
    SND.cheer(1, 2.6);
    SND.kick(0.85);
    if (isHome) {
      /* v30 — 컷인은 loop()가 goalCutinPend 만료 시 띄운다 (골망·슬로모션을 먼저 보여 준다) */
    }
    say((isHome ? '⚽ GOAL!! ' : '😱 실점... ') + U.josa(short(scorer.name), '이/가') + ' 골망을 흔듭니다! ' + pick([
      '관중석이 들썩입니다!', '완벽한 마무리였습니다!', '골키퍼가 손을 쓸 수 없었습니다!', '중계석도 목이 쉬겠습니다!'
    ]), 'goal');
    say(M.homeScore + ' : ' + M.awayScore + ' — ' + pick(['경기의 흐름이 바뀝니다!', '집중력이 필요합니다!', '아직 경기는 끝나지 않았습니다!']), 'normal');
    sayExp(pick([
      '골키퍼 입장에서는 각을 다 내준 상황입니다. 니어포스트를 먼저 막았어야 했어요.',
      '패스 한 번에 수비 라인이 통째로 무너졌습니다. 전술이 만든 골입니다.',
      '볼을 받기 전에 이미 슈팅 자리를 만들어 뒀습니다. 움직임이 정말 좋았어요.',
      '수비가 볼만 보고 있습니다. 사람을 놓치면 저런 장면이 나옵니다.',
      '이 골로 벤치 분위기가 완전히 달라질 겁니다. 흐름을 잡았어요.'
    ]));
    play.phase = 'goal';
    play.timer = 0;
    ball.carrier = null;
    /* ── v84 골인: 공은 골라인에서 멈추지 않는다 ──
       골라인을 통과한 속도·방향을 이어받아 그물 안쪽(깊이)까지 실제로 날아가고,
       뒷그물·옆그물에 닿으면 속도가 죽으면서 잔디 위로 떨어진다(updateNetBall).
       v30처럼 센터서클로 순간이동시키지 않고, 킥오프에서만 중앙으로 리셋한다. */
    var gyE = attackGoalY(side), dirE = goalDir(side);
    var spdE = Math.hypot(ball.vx || 0, ball.vy || 0);
    var uxE = spdE > 0.001 ? ball.vx / spdE : 0, uyE = spdE > 0.001 ? ball.vy / spdE : dirE;
    if (uyE * dirE < 0.25) { uyE = dirE; uxE *= 0.35; }     /* 골문 안쪽으로 향하게 보정 */
    var nlE = Math.hypot(uxE, uyE) || 1; uxE /= nlE; uyE /= nlE;
    var hzE = (ball.entryH != null) ? ball.entryH : Math.max(0.45, ball.z);
    var vE = clamp(spdE * V84.entrySpd, 17, 42);
    ball.kind = 'net';
    ball.aim = null; ball.receiver = null; ball.from = null; ball.shot = null;
    ball.bend = 0; ball.trail = []; ball.bounces = 0;
    ball.x = clamp(ball.x, goalMouthX0() + 0.6, goalMouthX1() - 0.6);
    ball.y = gyE + dirE * 0.30;                            /* 라인을 막 넘은 지점부터 */
    ball.z = hzE;
    ball.vx = uxE * vE; ball.vy = uyE * vE;
    ball.vz = -1.4; ball.gz = V84.netFall;
    ball.net = { side: side, t: 0, hit: false, s: 0.3, spd: vE, hz: hzE };
    ball.entryH = null;
    v84t.netEntry += 1;
    ball.netAt = { x: ball.x, y: ball.y };
    /* v91 — 타격감: 2단 쉐이크 + 임팩트 정지 + 진한 슬로모션 + GOAL 팝업/폭죽/비네트.
       GOAL 컷인은 이 임팩트가 끝난 뒤(0.95초)에 띄워 골장면 → 팝업 → 컷인 순서가 자연스럽다.
       v105 — 역전골·극장골·해트트릭을 구분해 팝업·비네트·컷인을 차등 연출한다(골드 플래시·진동·팡파레). */
    var v105kind = v105GoalKind(scorer, side, mn);
    if (qaForceKind) { v105kind = qaForceKind; }
    goalImpactFx(side, scorer, v105kind);
    /* v91 — 초상화 GOAL 컷인은 ×1에서만(시뮬을 멈추므로). ×2/×3 은 아케이드 팝업·웹툰 카드로
       득점을 알리고 경기를 계속 굴린다 — 배속 유저의 템포를 끊지 않는다. */
    var cut1x = (M.speed || 1) < 1.5;
    /* v95 — 득점 순간엔 피치 위 세리머니 장면(득점자 환호 + 동료 3명 합류 + 불꽃)을 보여 준다.
       화면을 통째로 덮는 초상화 컷인은 그 장면을 가려서 v95에서는 띄우지 않는다
       (GOAL!! 아케이드 팝업·폐죽·비네트·쉐이크로 타격감은 그대로). */
    goalCutinPend = (isHome && cut1x && !V95.on) ? 0.95 : 0;
    goalCutinWho = (isHome && cut1x && !V95.on) ? scorer : null;
    /* ── v17 세레모니 준비: 득점자가 코너로 달려가고 동료 2~3명이 따라본다 ── */
    /* v95 — 예전엔 골과 반대편 코너(최대 90유닛)까지 달렸는데, 세리머니는 1.8초라 아무도 도착하지
       못하고 화면 밖으로 사라졌다. 이제 **득점한 자리에서 터치라인 쪽으로 3유닛만** 옮겨 서고,
       가까운 동료 3명이 그 주위로 실제로 달려와 둘러싼다. */
    var slice = scorer.x < 50 ? -1 : 1;
    var ccx = clamp(scorer.x + slice * 0.8, 14, WORLD_W - 14);
    var ccy = clamp(scorer.y - goalDir(side) * 0.8, 12, WORLD_H - 12);
    cel = { scorer: scorer, corner: { x: ccx, y: ccy }, joins: [], off: [] };
    var near = [], qi, qq;
    for (qi = 0; qi < players.length; qi++) {
      qq = players[qi];
      if (qq === scorer || qq.off || qq.side !== side || isGK(qq)) { continue; }
      near.push({ p: qq, d: d2(qq, scorer) });
    }
    near.sort(function (a, b) { return a.d - b.d; });
    for (qi = 0; qi < near.length && qi < 3; qi++) {
      cel.joins.push(near[qi].p);
      /* v105 — 동료들이 득점자 바로 옆으로 붙어 '껴안는' 대형(오프셋 4.4 → 2.6유닛) */
      cel.off.push([
        (qi === 0 ? 0 : (qi === 1 ? -2.6 : 2.6)),
        (qi === 0 ? 2.2 : -1.8)
      ]);
    }
    /* v105 — 세리머니 종류: 슬라이딩(터치라인으로 미끄러짐) / 점프(두 팔 번쩍) 중 하나 */
    cel.style = (M.speed || 1) >= 1.5 ? 'jump' : (Math.random() < 0.5 ? 'slide' : 'jump');
    cel.evt = 0;
    goalStage = 'celebrate';
    goalCallN += 1; goalSetSim = Math.round((M.clock || 0) * 10) / 10;
    goalT = goalTempo();                    /* v91 — ×2/×3 에서도 실제 1.15초 이상 세리머니 */
    /* v25 ② — 세리머니 색종이·환호 파동: 득점자와 합류 동료 위로 터진다 */
    fxConfetti(scorer.x, scorer.y, isHome ? 34 : 10);          /* v91 — 우리 골은 화려하게, 실점은 muted */
    spawnPart({ kind: 'wave', x: scorer.x, y: scorer.y, t0: 0.7, size: 16, color: isHome ? '#ffe98a' : '#c9b6a8', a0: 0.8, flat: 0.45 });
    for (i = 0; i < cel.joins.length; i++) { fxConfetti(cel.joins[i].x, cel.joins[i].y, isHome ? 8 : 3); }
    v25t.confetti++;
    /* v62 ③ — 골 순간 웹툰 컷인: 헤더 골=HEADER · 85분 이후=세리머니(극장골) · 그 밖=GOAL.
       발사 순간에 이미 컷인이 떴으면(헤더 찬스·극장 슛) 새 카드를 깔지 않고
       초상화 골 컷인도 생략해 두 카드가 겹치지 않게 한다. */
    if (v62t.on) {
      var v62fin = v62t.shot ? v62t.shot.fin : null;
      var v62isHead = v62fin === 'header' || v62fin === 'dive';
      var v62late = minute() >= 85;
      var v62card = false;
      if (v62t.suppress > 0 || wcutVisible()) {
        v62card = true;
      } else {
        var v62kind = v62isHead ? 'header' : (v62late ? 'cele' : 'goal');
        var v62sub = (v62isHead ? '머리로 꽂았다' : (v62late ? '경기 끝자락, 골망이 흔들린다' : '완벽한 마무리')) + ' · ' + minute() + "'";
        if (v62t.wcutCool > 0 || v62t.wcut >= 18) {
          v62card = false;          /* 쿨다운·경기당 상한이면 아케이드 팝업만 */
        } else {
          /* v91 — 카드를 곧바로 깔면 GOAL!! 팝업·폭죽이 통째로 가려진다.
             임팩트 → 팝업(0.62초) → 웹툰 카드 순서로 늘어놓는다. */
          goalCardPend = V95.on ? 0 : V91.cardDelay;
          goalCardArgs = V95.on ? null : { kind: v62kind, sub: v62sub, name: short(scorer.name) };
          v62card = V95.on ? false : true;
        }
      }
      if (v62card) { goalCutinPend = 0; goalCutinWho = null; }
    }
  }

  /* v17 — 세레모니 목표 좌표 (득점자 코너 · 동료 추종)
     v95 — 세리머니를 '장면'으로: 동료 3명이 실제로 달려와 둘러서고, 주기적으로
     색종이·별·불꽃이 터지며 관중 플래시가 이어진다(과하지 않게 0.5초 간격). */
  function applyCelebration(dt) {
    if (!cel) { return; }
    var i, j, sc = cel.scorer;
    if (sc && !sc.off) {
      sc.tx = cel.corner.x; sc.ty = cel.corner.y;
      if (d2(sc, cel.corner) < 9) {
        setPose(sc, 'celebrate', 1.2);
        /* v105 ① — 슬라이딩 세리머니: 골 직후 터치라인 방향으로 미끄러지듯 내려앉는다.
           (몸 렌더가 꺼진 원형 토큰에서도 읽히게 먼지·잔디 자국을 깔고, 만세 말풍선을 띄운다) */
        if (!cel.slideDone) {
          cel.slideDone = 1;
          var dirY = cel.corner.y > sc.y ? 1 : -1;
          for (var sd = 0; sd < 4; sd++) {
            fxDust(sc, 1, 1.2 + sd * 0.35);
            fxDivot(sc.x + range(-1.2, 1.2), sc.y + dirY * (0.6 + sd * 0.9), 1.4);
          }
          fxRing(sc, '#ffe98a', 1.1);
          bubble(sc, cel.style === 'slide' ? pick(['🙌 만세!', '😎 슬라이딩!', '🙌️ 와아!']) : pick(['🙌 만세!', '❤️ 사랑해요!', '🔥 최고!']), '#ffe98a', 1.6);
        }
      }
    }
    for (i = 0; i < cel.joins.length; i++) {
      j = cel.joins[i];
      if (!j || j.off) { continue; }
      j.tx = clamp(cel.corner.x + cel.off[i][0], 12, WORLD_W - 12);
      j.ty = clamp(cel.corner.y + cel.off[i][1], 10, WORLD_H - 10);
      if (d2(j, { x: j.tx, y: j.ty }) < 4.0) {
        if (poseOf(j) !== 'celebrate') {
          setPose(j, 'celebrate', 1.0);
          /* 도착한 동료 머리 위로 환호 별·반짝임 */
          fxRing(j, '#ffe98a', 0.85);
          fxSparks(j.x, j.y, 4, '#fff0b0', 5, 1.2);
          /* v105 ① — 껴안는 순간 만세/하트 말풍선 */
          cel.hugN = (cel.hugN || 0) + 1;
          bubble(j, cel.hugN % 2 === 0 ? '❤️' : '🙌', '#ffd9a0', 1.1);
        } else {
          setPose(j, 'celebrate', 0.9);
        }
      }
    }
    /* 주기적 환호 파티클 — 득점자와 동료들 위로 0.5초마다 다른 색이 터진다 */
    if (V95.on) {
      cel.fxT = (cel.fxT || 0) + (dt || 0);
      if (cel.fxT >= 0.5) {
        cel.fxT = 0;
        cel.fxN = (cel.fxN || 0) + 1;
        var cols = ['#ffe28a', '#8ff0b6', '#78f2ff', '#ffc4f0', '#ffffff'];
        var col = cols[cel.fxN % cols.length];
        if (sc && !sc.off) {
          spawnPart({ kind: 'star', x: sc.x + range(-1.2, 1.2), y: sc.y + range(-0.8, 0.8), z: 2.2,
            vx: range(-1.6, 1.6), vy: range(-1.6, 1.6), vz: range(1.6, 3.4), g: 8, drag: 1.6,
            t0: 0.9, size: 1.5, rot: Math.random() * 6, vr: range(-5, 5), color: col, a0: 0.95, front: true });
          spawnPart({ kind: 'wave', x: sc.x, y: sc.y, t0: 0.7, size: 6.5, color: col, a0: 0.45, flat: 0.5 });
        }
        for (i = 0; i < cel.joins.length; i++) {
          j = cel.joins[i];
          if (!j || j.off) { continue; }
          spawnPart({ kind: 'star', x: j.x + range(-0.8, 0.8), y: j.y + range(-0.6, 0.6), z: 1.8,
            vx: range(-1.2, 1.2), vy: range(-1.2, 1.2), vz: range(1.2, 2.6), g: 8, drag: 1.6,
            t0: 0.8, size: 1.1, rot: Math.random() * 6, vr: range(-4, 4), color: col, a0: 0.9, front: true });
        }
        crowdUp(0.16);
        spawnFlash(); spawnFlash();
        v95t.celeb += 1;
      }
    }
  }

  function goalKick(side) {
    /* v15 — 골킥은 실제 위치에서: 골키퍼가 페널티 에어리어에서 차고 수비수가 벌린다 */
    doGoalKick(side);
  }

  /* ─────────────────────────  v18 ④ — 라인 교차점 계산  ─────────────────────────
     공이 라인을 넘은 '정확한 (x, y) 교차점'을 구한다. 위치 갱신 뒤 현재 위치(nx, ny)에서
     속도 벡터 방향으로 경계(x=0/100, y=0/120)까지 연장해 교차점을 구하므로,
     감지 임계(1단위)만큼 늦게 잡혀도 실제 교차점이 정확하다. */
  function crossSpot(px, py, nx, ny) {
    var vx = nx - px, vy = ny - py;
    if (Math.abs(vx) < 1e-9 && Math.abs(vy) < 1e-9) { return null; }
    var tx = null, ty = null, ex = null, ey = null;
    if (vx < -1e-9) { tx = (0 - nx) / vx; ex = 'x'; }
    else if (vx > 1e-9) { tx = (WORLD_W - nx) / vx; ex = 'x'; }
    if (vy < -1e-9) { ty = (0 - ny) / vy; ey = 'y0'; }
    else if (vy > 1e-9) { ty = (WORLD_H - ny) / vy; ey = 'y120'; }
    if (tx === null && ty === null) { return null; }
    /* 교차점이 너무 과거면 신뢰할 수 없다 */
    if (tx !== null && tx < -8) { tx = null; }
    if (ty !== null && ty < -8) { ty = null; }
    if (tx === null && ty === null) { return null; }
    if (tx !== null && (ty === null || tx <= ty)) {
      return { edge: ex, x: vx < 0 ? 0 : WORLD_W, y: clamp(ny + vy * tx, 0, WORLD_H) };
    }
    return { edge: ey, x: clamp(nx + vx * ty, 0, WORLD_W), y: vy < 0 ? 0 : WORLD_H };
  }

  function throwIn(side) {
    doThrowIn(side || (play.atkSide === 'home' ? 'away' : 'home'));
  }

  /* v15 — 아웃 오브 플레이: 라인과 마지막 터치로 스로인·코너킥·골킥을 가른다 */
  function outOfPlay(edge, spot) {
    var last = ball.lastTouch || (ball.from ? ball.from.side : null) || play.atkSide;
    if (ball.passFlag) {
      v18t.passOut += 1;
      ball.passFlag = false;
      v18t.passOutLog = v18t.passOutLog || [];
      v18t.passOutLog.push({
        x: Math.round(ball.x * 10) / 10, y: Math.round(ball.y * 10) / 10,
        aim: ball.aim ? [Math.round(ball.aim.x * 10) / 10, Math.round(ball.aim.y * 10) / 10] : null,
        from: ball.from ? ball.from.pos + ':' + ball.from.side : null,
        kind: ball.kind, edge: edge
      });
      if (v18t.passOutLog.length > 8) { v18t.passOutLog.shift(); }
    }
    if (edge === 'x') {
      doThrowIn(last === 'home' ? 'away' : 'home', spot);
      return;
    }
    var atk = edge === 'y0' ? 'home' : 'away';          /* y0 = 0 라인의 골문을 공격하는 팀은 홈 */
    var defending = atk === 'home' ? 'away' : 'home';
    /* v18 ④ — 코너도 공이 골라인을 건넌 교차점 x를 그대로 쓴다 (좌/우 코너 결정) */
    if (spot) { ball.x = clamp(spot.x, 1, WORLD_W - 1); ball.y = spot.y; }
    if (last === atk) { doGoalKick(defending); }
    else { doCorner(atk); }
  }

  function settleBall() {
    var best = null, bd = 999, i, d;
    for (i = 0; i < players.length; i++) {
      if (players[i].off) { continue; }
      d = Math.hypot(players[i].x - ball.x, players[i].y - ball.y);
      if (d < bd) { bd = d; best = players[i]; }
    }
    /* v50 ① — 2.8 이내면 발밑에서 바로 잡고, 그보다 멀면(2.8~9) 공은 잔디를 굴러가는
       루즈볼로 남겨 가장 가까운 선수가 달려와 잡게 한다.
       (예전엔 9m 떨어진 선수에게 공이 순간이동해 '자석'처럼 보였다) */
    if (best && bd < 2.8) { giveBall(best); return; }
    /* 아무도 닿지 못한 패스 — 라인 밖이면 실제 재개(스로인·골킥·코너), 안이면 루즈볼 */
    if (ball.x < 1.5 || ball.x > WORLD_W - 1.5 || ball.y < 1.5 || ball.y > WORLD_H - 1.5) {
      var sp = crossSpot(ball.x - ball.vx * 0.02, ball.y - ball.vy * 0.02, ball.x, ball.y);
      var edg = sp ? sp.edge : (ball.x < 1.5 || ball.x > WORLD_W - 1.5 ? 'x' : (ball.y < 1.5 ? 'y0' : 'y120'));
      ball.kind = 'idle'; ball.vx = 0; ball.vy = 0; ball.flight = 0;
      outOfPlay(edg, sp);
      return;
    }
    ball.kind = 'idle';
    /* v50 — 도착 지점에서 뚝 멈추지 않고 잔디 마찰로 굴러가며, 가장 가까운 선수가 달려와 잡는다 */
    ball.vx *= V50.looseDamp; ball.vy *= V50.looseDamp;
    if (Math.abs(ball.vx) < 0.8) { ball.vx = 0; }
    if (Math.abs(ball.vy) < 0.8) { ball.vy = 0; }
    if (!ball.vx && !ball.vy) { ball.vx = range(-2.6, 2.6); ball.vy = range(-1.4, 1.4); }
    ball.flight = 0;
    play.looseT = 0.6;
    v50t.looseRoll += 1;
  }

  function tryTackle(defender, carrier, dt) {
    /* v16 — 분리 최소 간격이 1.18 지름(29px)이 되면서 예전 월드 거리 5.2는 닿지 않는 거리가 됐다.
       화면에서 '어깨를 대는' 거리(1.30 지름)까지 허용하고, 성공 확률은 세트피스가
       마라톤이 되지 않도록 낮춘다. */
    var dpx = pxDist(defender.x, defender.y, carrier.x, carrier.y);
    var dLim = 2 * SPR_H * TOKEN_R * 1.30;
    if (dpx > dLim) { return; }
    /* v54 — 수비수 레전드 필살기: 🛡️ 절대 방벽 커트 (우리 진영 1:1 위기에서 확실한 탈취) */
    var wls = legendReady(defender);
    if (wls && wls.group === 'DF' && progressOf(carrier.side, ball.y) > 0.70 &&
        Math.abs(carrier.x - 50) < 30 && chance(V54.legendWallK)) {
      legendFire(defender, wls, '위기 1:1에서 공을 확실하게 걷어냅니다');
      stats.tackles += 1;
      addRating(defender, 0.30);
      addRating(carrier, -0.10);
      carrier.stun = 0.5;
      carrier.dribbleT = 0;
      setPose(defender, 'tackle', 0.55);
      fxGrass(defender, 8);
      fxDust(defender, 5, 1.5);
      fxSlideMark(defender, 4.0);
      v25t.tackle += 1;
      v54t.wall[defender.side] += 1;
      giveBall(defender);
      return;
    }
    if (tele.press[defender.side] !== undefined) {
      /* v14 계측: 같은 수비수가 같은 소유자에게 붙은 '압박 이벤트'만 센다 */
      if (!defender.lastPressT || simTime - defender.lastPressT > 0.7) {
        tele.press[defender.side] += 1;
        if (progressOf(defender.side, ball.y) > 0.45) { tele.pressHigh[defender.side] += 1; }
        if (tele.pressY[defender.side]) {
          tele.pressY[defender.side].sum += progressOf(defender.side, ball.y) * 100;
          tele.pressY[defender.side].n += 1;
        }
        /* v98 ① — 몸싸움 반칙: 압박이 실제로 붙는 순간(수비수당 0.7초에 한 번) 확률로 휘슬이 난다.
           v97c는 '태클 성공' 프레임에서만 반칙을 굴렸기 때문에 경기당 1~3회뿐이었다.
           같은 수비수가 다시 굴리는 간격(foulGap)을 두어 한 장면이 반칙로 도배되지 않게 한다. */
        if (V98.on && V98.foulOn && dpx < dLim * 1.25 &&
            (!defender.foulRollT || simTime - defender.foulRollT > V98.foulGap)) {
          var boxR = progressOf(carrier.side, carrier.y) > 0.80 && Math.abs(carrier.x - 50) < 26;
          defender.foulRollT = simTime;
          v98t.duelRoll += 1;
          var prNow = V98.foulDuel * (boxR ? 1.5 : 1) * (dpx > dLim * 0.95 ? 0.55 : 1);
          if (chance(clamp(prNow, 0, 0.5))) { foul(defender, carrier); return; }
        }
        defender.lastPressT = simTime;
      }
    }
    /* 가까울수록 성공 확률이 높다 (화면 거리 기준) */
    var near = clamp(1.18 - (dpx - dLim * 0.75) / (dLim * 0.75) * 0.80, 0.35, 1.18);
    var defSkill = defender.player.stats.def + 8 + (defender.side === 'home' && buffOf('press') > 0 ? V45.pressDef * cardK(defender.side) : 0);
    /* v60 — 감독 3축: 압박 스타일(press/counter/possession/direct)의 태클 계수 + 추천 롤을 쓴 선발 수 시너지 */
    var axD = axesOf(defender.side);
    if (axD) { defSkill += (DS.pressStyleOf(axD.press).tackle || 0) + Math.min(3, roleSynOf(defender.side)) * 0.9; }
    /* v38 — 라커룸 성향: 헌신·승부욕·냉정형 수비수의 태클 성공률 */
    defSkill += lockVal(defender, 'tackle') * 30 + synOf(defender.side, 'dev') * 40;
    /* v42 — 철벽 수비 패시브 · 감독 [수비 조직] */
    defSkill += pbOf(defender).def + (defender.side === 'home' ? (v42cfg.mgrDef || 0) : 0);
    /* v107 — 스페셜 비서 메인 [수비·선방] : 지정 포지션 선수의 태클/선방 */
    defSkill += secLv(defender, 'def') * 1.2;
    /* v61 — 대인 마크(수비 능력) · 최후방 조율(아군 수비진 안정) */
    (function () {
      var dpb = pbOf(defender);
      if (dpb.markDef > 0) { defSkill += dpb.markDef; }
      var dgk = goalkeeper(defender.side);
      if (dgk) {
        var gcpb = pbOf(dgk);
        if (gcpb.gkCmd > 0 && (isDefGroup(defender) || defender.pos === 'DM')) {
          defSkill += gcpb.gkCmd;
          v61t.cmdTackle += 1;
        }
      }
    })();
    if (defender.side === 'home') { defSkill += mfx('def') * 1.2 + mfx('press') * 1.0; }
    var atkSkill = carrier.player.stats.spd * 0.7 + carrier.player.stats.atk * 0.3 + 12;
    /* v98 ③ — 드리블: 돌파 성공(spd*0.7 + atk*0.3)에 개인기·탈압박을 직접 곱한다 */
    if (V98.on && V98.subOn) {
      atkSkill *= DS.subK(carrier.player, 'drb', 0.30);
      atkSkill *= DS.subK(carrier.player, 'phy', 0.18);      /* 몸싸움에서 버티는 힘 */
      defSkill *= DS.subK(defender.player, 'phy', 0.26);      /* 수비수의 몸싸움 */
      v98t.sub.drb += 1; v98t.sub.phy += 1;
    }
    /* v33 — 팀 전력차: 압박·탈취 성공률에 그대로 반영 */
    defSkill *= duelK(defender.side);
    /* v53 — 자리 적성: 수비 자리가 아니면 태클·걷어내기가 약해진다 */
    if (defender.aptPen) { defSkill *= defender.aptPen.def; }
    /* v54 — 8대 스탯: 수비·태클(×0.88~1.12) */
    defSkill *= DS.subK(defender.player, 'def', 0.24);
    /* v78 — 폼: 압박 집중력(절정은 붙고, 슬럼프는 늦다) */
    if (defender.formK && defender.formK !== 1) { defSkill *= defender.formK; }
    if (carrier.aptPen && carrier.aptPen.tier >= 3) { defSkill *= 1.08; }   /* 볼 다루는 쪽도 비적성 */
    atkSkill *= duelK(carrier.side);
    var pT = clamp(0.85 * (defSkill / (defSkill + atkSkill)) * dt * 1.9 * near * 0.30, 0, 0.5);
    /* v44 — 전력 우위 팀의 탈취 성공↑ · 탈취당함↓ (점유 체감) */
    pT *= possK(defender.side) / possK(carrier.side);
    /* v38 — 승부욕·창의형 캐리어는 탈취당하지 않으려는 집념(돌파)이 강하다 */
    pT *= (1 - lockVal(carrier, 'dribble') * 0.5 - synOf(carrier.side, 'fight') * 0.4);
    if (buffOf('press') > 0 && defender.side === 'home') { pT *= 1 + V45.pressPT * cardK(defender.side); v45t.pressTackle += 1; }
    /* v61 — 게겐프레싱: 상대 진영에서 압박·볼 탈취 확률 상승 */
    (function () {
      var gpb = pbOf(defender);
      if (gpb.pressWin > 0 && progressOf(defender.side, ball.y) > 0.40) {
        pT *= 1 + gpb.pressWin;
        v61t.pressWin += 1;
      }
    })();
    if (buffOf('counter') > 0 && defender.side === 'home') { pT *= 1 + V45.counterPT * cardK(defender.side); v45t.counterTackle += 1; }
    if (buffOf('tiki') > 0 && carrier.side === 'home') { pT *= V45.tikiKeep; v45t.tikiKeep += 1; }
    if (buffOf('build') > 0 && carrier.side === 'home') { pT *= V45.buildKeep; }
    var tackleOK98 = chance(pT);
    if (!tackleOK98) { return; }
    doTackle(defender, carrier);
  }

  /* ═════════ v98 ① — 반칙 사유 ═════════
     실제 축구 중계처럼 '무슨 반칙인지'를 이름으로 남긴다. 상황(박스 안·뒤에서·공격 3분의 1·중원)에
     맞는 사유만 나오게 하고, 배너·말풍선·중계·카드가 같은 이름을 함께 쓴다. */
  var FOUL_REASONS = {
    back:   { name: '백태클',     ic: '🦵', line: '뒤에서 다리를 걸었습니다' },
    hard:   { name: '거친 태클',   ic: '💥', line: '발이 뒤늦게 들어갔습니다' },
    shirt:  { name: '유니폼 잡기', ic: '👕', line: '유니폼을 붙잡고 놓지 않았습니다' },
    hand:   { name: '핸드볼',     ic: '✋', line: '공이 팔에 맞았습니다' },
    charge: { name: '위험한 차징', ic: '🛡️', line: '몸을 앞세워 들이받았습니다' },
    push:   { name: '밀치기',     ic: '🤜', line: '두 손으로 상대를 밀어냈습니다' },
    trip:   { name: '발걸기',     ic: '🦶', line: '발목을 걸어 넘어뜨렸습니다' },
    hold:   { name: '홀딩',       ic: '🤝', line: '몸싸움에서 상대를 붙잡았습니다' }
  };
  function foulReasonOf(defender, carrier, inBox, prog, dist) {
    if (inBox) {
      /* 박스 안 — 핸드볼·밀치기·발걸기가 주로 나온다 */
      var rb = Math.random();
      if (rb < 0.28) { return FOUL_REASONS.hand; }
      if (rb < 0.50) { return FOUL_REASONS.push; }
      if (rb < 0.70) { return FOUL_REASONS.trip; }
      if (rb < 0.86) { return FOUL_REASONS.shirt; }
      return FOUL_REASONS.charge;
    }
    /* 뒤에서 들어왔는가 — 골문 방향으로 공격하는 선수보다 수비수가 골문에 가까우면 백태클 */
    var dir = goalDir(carrier.side);
    var behind = ((defender.y - carrier.y) * dir) > 1.2;
    var pbb = pbOf(defender);
    var pressing = pbb.pressWin > 0 || (defender.side === 'home' && buffOf('press') > 0);
    var r = Math.random();
    if (behind) {
      if (r < 0.45) { return FOUL_REASONS.back; }
      if (r < 0.66) { return FOUL_REASONS.shirt; }
      if (r < 0.84) { return FOUL_REASONS.trip; }
      return FOUL_REASONS.push;
    }
    if (prog > 0.68 || dist < 46) {
      /* 공격 3분의 1 — 위험한 태클이 많다 */
      if (r < 0.30) { return FOUL_REASONS.hard; }
      if (r < 0.50) { return FOUL_REASONS.shirt; }
      if (r < 0.68) { return FOUL_REASONS.charge; }
      if (r < 0.82) { return FOUL_REASONS.push; }
      return FOUL_REASONS.trip;
    }
    if (pressing) {
      if (r < 0.34) { return FOUL_REASONS.hard; }
      if (r < 0.58) { return FOUL_REASONS.charge; }
      if (r < 0.80) { return FOUL_REASONS.shirt; }
      return FOUL_REASONS.push;
    }
    if (prog > 0.5) {
      /* 중원 — 유니폼 잡기·밀치기·발걸기 */
      if (r < 0.30) { return FOUL_REASONS.shirt; }
      if (r < 0.55) { return FOUL_REASONS.push; }
      if (r < 0.78) { return FOUL_REASONS.trip; }
      if (r < 0.92) { return FOUL_REASONS.hard; }
      return FOUL_REASONS.hold;
    }
    /* 자기 진영 — 거친 견제보다 붙잡고 버티는 반칙 */
    if (r < 0.34) { return FOUL_REASONS.hold; }
    if (r < 0.62) { return FOUL_REASONS.push; }
    if (r < 0.82) { return FOUL_REASONS.shirt; }
    return FOUL_REASONS.trip;
  }

  function doTackle(defender, carrier) {
    var progT = progressOf(carrier.side, carrier.y);
    var boxy = progT > 0.80 && Math.abs(carrier.x - 50) < 26;
    /* v98 — 경합 A/B 계측: 태클 상황 = 수비수에게 시도 1, 깔끔한 태클 = 수비수 승리,
       반칙을 얻어내면 캐리어(공격수) 승리. (프레임 단위 pT 롤이 아니라 실제 경합만 센다) */
    if (V98.on && V98.subOn) {
      v98t.ab.duelTry[defender.side] += 1;
    }
    /* v98 ① — 실제 축구처럼 태클 상황의 반칙을 조금 더 자주(경기당 합계 6~12회) 준다. */
    var foulP = (V98.on && V98.foulOn)
      ? clamp(V98.foulBase + (defender.player.tough < 4 ? V98.foulTough : 0) + (boxy ? V98.foulBox : 0),
        0.08, V98.foulMax)
      : clamp(0.20 + (defender.player.tough < 4 ? 0.05 : 0) + (boxy ? 0.06 : 0), 0.05, 0.34);
    /* v61 — 팬텀 드리블: 좁은 공간에서 파울·PK를 더 잘 유도한다(박스 안은 두 배) */
    var cpb = pbOf(carrier);
    if (cpb.foulDraw > 0) {
      foulP = clamp(foulP + cpb.foulDraw * (boxy ? 2 : 1), 0.05, 0.46);
      v61t.foulDraw += 1;
    }
    if (chance(foulP)) {
      if (V98.on && V98.subOn) { v98t.ab.duelWin[carrier.side] += 1; }
      foul(defender, carrier);
      return;
    }
    stats.tackles++;
    if (V98.on && V98.subOn) { v98t.ab.duelWin[defender.side] += 1; }
    if (defender.rt) { defender.rt.tk += 1; defender.rt.dw += 1; }
    addRating(defender, 0.18);
    addRating(carrier, -0.06);
    carrier.stun = 0.4;
    carrier.dribbleT = 0;
    setPose(defender, 'tackle', 0.52);
    fxRing(defender, buffOf('press') > 0 ? '#ff9f8a' : '#ffd98a', 0.78);
    fxPop(defender, 0.26);
    /* v95 — 태클 충돌 손맛: 맞부딪는 순간의 충격 링 (강한 압박은 더 묵직하게) */
    fxImpact(ball.x, ball.y, 0.5, buffOf('press') > 0 ? 1.05 : 0.85, '#ffe6a8');
    fxSparks(defender.x, defender.y, 4, '#fff0c4', 5, 0.5);
    kickCam(buffOf('press') > 0 ? 1.2 : 0.8, 0.14);
    /* v25 ② — 슬라이딩 잔디 뜯김·흙먼지 + 지면에 남는 슬라이딩 마크 */
    fxGrass(defender, 7);
    fxDust(defender, 4, 1.4);
    fxSlideMark(defender, 3.6);
    v25t.tackle++;
    /* v18 ④ — 태클·경합에서 발끝에 맞은 공이 터치라인 밖으로 흘러 스로인이 된다 */
    if (chance(0.30)) {
      bubble(defender, '💥 튕겨 나간다!', '#ffd98a', 1.1);
      knockLoose(defender, carrier);
      if (defender.side === 'home') { charge(1.2); }
      say('💥 ' + U.josa(short(defender.name), '의') + ' 태클에 공이 발끝을 맞고 라인 밖으로 흘러나갑니다!', 'tackle');
      SND.tackle();
      return;
    }
    bubble(defender, buffOf('press') > 0 ? '🛡️ 압박!' : '🦵 태클!', buffOf('press') > 0 ? '#ff9f8a' : '#ffd98a', 1.2);
    if (defender.side === 'home' && buffOf('press') > 0) { tacCall('⚡ 압박 탈취!', '#ff9f8a'); }
    else if (defender.side === 'home' && buffOf('counter') > 0) { tacCall('⚡ 역습 탈취!', '#ffc07a'); }
    giveBall(defender);
    if (defender.side === 'home') { charge(1.7); }
    say('🦵 ' + U.josa(short(defender.name), '의') + ' 태클! ' + pick([
      '깔끔하게 공을 빼앗습니다!', '몸을 던져 길을 막습니다!', '주머니에 손 넣듯 빼앗아 갑니다!'
    ]), 'tackle');
    SND.tackle();
  }

  /* v18 ④ — 태클·경합으로 발끝에 맞은 공을 바깥으로 틀어 버린다.
     공은 직선으로 터치라인을 넘어가고, updateBall의 교차점 계산이 스로인 자리를 정한다. */
  function knockLoose(defender, carrier) {
    var outX = carrier.x < 50 ? -1 : 1;
    if (Math.abs(carrier.x - 50) < 14) { outX = chance(0.5) ? -1 : 1; }
    var ty = clamp(carrier.y + range(-18, 18), 6, WORLD_H - 6);
    var tx = outX < 0 ? -12 : WORLD_W + 12;
    v18t.knockOut += 1;
    ball.carrier = null;
    ball.kind = 'idle';
    ball.vx = 0; ball.vy = 0;
    ball.x = clamp(carrier.x, 3, WORLD_W - 3);
    ball.y = clamp(carrier.y, 3, WORLD_H - 3);
    kickBall(defender, tx, ty, 52, 'pass', null, 0);
    play.looseT = 0;
    actionTimer = Math.max(actionTimer, 0.3);
  }

  function foul(defender, carrier) {
    var atk = carrier.side;
    var prog = progressOf(atk, carrier.y);
    var gy0 = attackGoalY(atk);
    var fdist = Math.abs(carrier.y - gy0);
    /* v15 — 페널티 박스 안 반칙이면 PK */
    var inBox = prog > 0.80 && Math.abs(carrier.x - 50) < 26;
    /* v98 ① — 무슨 반칙인지 정하고, 같은 이름을 배너·말풍선·중계·카드가 함께 쓴다 */
    var rs = foulReasonOf(defender, carrier, inBox, prog, fdist);
    if (V98.on && V98.foulOn) {
      v98t.fouls[defender.side] += 1;
      v98t.reasons[rs.name] = (v98t.reasons[rs.name] || 0) + 1;
      v98t.lastFoul = { side: defender.side, by: defender.name, on: carrier.name, reason: rs.name,
        min: minute(), dist: Math.round(fdist * 10) / 10, inBox: inBox, prog: Math.round(prog * 100) / 100 };
      banner('🦵 반칙!', short(defender.name) + ' · ' + rs.name);
      bannerT = 1.6;
      setSit('foul', teamShort(atk) + ' 프리킥 · ' + rs.name, true);
      bubble(defender, rs.ic + ' ' + rs.name + '!', '#ff9f8a', 1.6);
    } else {
      bubble(defender, '🦵 파울!', '#ff9f8a', 1.2);
    }
    say('🦵 ' + U.josa(short(defender.name), '의') + ' 반칙 — ' + rs.name + '! ' + rs.line + ' 휘슬이 울립니다.', 'tackle');
    sayExp(inBox
      ? '박스 안 ' + rs.name + ' — 페널티킥입니다. 키커와 골키퍼의 1:1, 이 한 번이 경기를 바꿉니다.'
      : (fdist <= 36 ? '거리와 각도가 좋습니다 — ' + rs.name + '로 얻은 프리킥, 키커가 직접 노릴 만합니다.'
        : rs.name + '로 프리킥을 얻었습니다. 박스로 띄워 헤더 한 번을 노립니다.'));
    SND.whistle();
    /* v15 — 다이렉트 레드 · 경고 누적: 위험 지역 반칙일수록 퇴장 확률이 높다 */
    var redP = (V98.on && V98.foulOn)
      ? (inBox ? V98.cardRbox : (prog > 0.68 ? V98.cardR3 : V98.cardR))
      : (inBox ? 0.10 : (prog > 0.70 ? 0.07 : 0.03));
    var yP = (V98.on && V98.foulOn) ? V98.cardY : 0.34;
    if (chance(redP)) { redCard(defender, rs.name); v98t.cards[defender.side] += 1; }
    else if (chance(yP)) { caution(defender, rs.name); v98t.cards[defender.side] += 1; }
    v50ScriptedMove('foul');                /* v50 — 휘슬 뒤 공을 반칙 지점(선수 발밑)에 놓는 프레임 */
    ball.carrier = null;
    ball.kind = 'idle';
    ball.vx = 0; ball.vy = 0;
    ball.trail = [];
    ball.x = carrier.x;
    ball.y = carrier.y;
    carrier.stun = 0;
    /* v98 — 박스 안이면 PK. 그 밖은 어디서든 프리킥(v97c는 자기 진영 반칙을 그냥 이어갔다) */
    if (inBox && (V98.on && V98.foulOn ? chance(V98.pkP) : true)) {
      v98t.pk[atk] += 1;
      doPenalty(atk, rs.name);
      return;
    }
    freeKick(atk, carrier.x, carrier.y, false, { reason: rs.name });
  }

  function caution(p, reason) {
    p.yellows = (p.yellows || 0) + 1;
    if (v15) { v15.cards += 1; }
    if (p.yellows >= 2) {
      cautions.push({
        min: minute(), half: minute() < 45 ? 0 : 1, side: p.side, name: p.name, type: 'red',
        reason: reason || ''
      });
      say('🟨🟨 ' + U.josa(short(p.name), '이/가') + ' 경고 누적으로 퇴장! (' + (reason || '경고 누적') + ') 수적 열세입니다.', 'tackle');
      redCard(p, '경고 누적 · ' + (reason || '반칙'), true);
    } else {
      cautions.push({
        min: minute(), half: minute() < 45 ? 0 : 1, side: p.side, name: p.name, type: 'yellow',
        reason: reason || ''
      });
      say('🟨 ' + U.josa(short(p.name), '에게') + ' 경고 카드 — ' + (reason || '반칙') + '이 원인입니다.', 'tackle');
      bubble(p, '🟨 ' + (reason || '경고'), '#ffe28a', 1.4);
      addRating(p, -0.2);
      dead(0.8);
    }
  }

  /* v15 — 퇴장: 선수를 실제로 피치에서 제거해 10명 대 11명으로 경기가 이어진다 */
  function redCard(p, reason, secondYellow) {
    if (!p || p.off) { return; }
    p.off = true;
    v69Count.frame = -1;                 /* 인원 캐시 무효화 — 스냅샷의 active 가 10명으로 찍힌다 */
    if (v15) { v15.reds += 1; }
    /* v69 계측 — 퇴장 시점의 점유·슈팅·xG 스냅샷(이후 구간만 따로 비교).
       A/B 대조를 위해 V69.on 과 무관하게 항상 기록한다. */
    {
      v69t.red[p.side].push({
        min: minute(), name: p.name, pos: p.pos, reason: reason,
        poss: { home: possession.home, away: possession.away },
        shots: { home: goalStats.homeShots, away: goalStats.awayShots },
        xg: { home: homeXg, away: awayXg },
        active: { home: activeCount('home'), away: activeCount('away') }
      });
    }
    logEvt('red', p.side, p.x, p.y);
    var i = players.indexOf(p);
    if (i >= 0) { players.splice(i, 1); }
    if (ball.carrier === p) { ball.carrier = null; ball.kind = 'idle'; ball.x = p.x; ball.y = p.y; }
    var r = ratingOf(p);
    if (r) { r.rating = clamp(r.rating - 1.4, 3.5, 10); }
    for (i = 0; i < players.length; i++) { if (players[i].mark === p) { players[i].mark = null; } }
    var wasGK = isGK(p);
    if (wasGK) { coverGK(p.side); }
    banner('🟥 퇴장!', short(p.name) + ' · ' + reason);
    bannerT = 2.0;
    setSit('red', short(p.name) + ' 퇴장 · ' + (p.side === 'home' ? '우리 10명' : '상대 10명'), true);
    say('🟥 ' + U.josa(short(p.name), '이/가') + ' 퇴장! ' + reason + ' — ' +
      (p.side === 'home' ? cfg.homeShort : cfg.awayShort) + '가 10명으로 뛰어야 합니다.', 'tackle');
    SND.whistle();
    sayExp(p.side === 'home' ? '우리가 10명입니다. 이제 미드필드 간격을 좁혀야 합니다.' :
      '상대가 10명입니다. 이제 측면을 넓게 쓰면 공간이 나옵니다.');
    if (secondYellow) { say('경고 2장이 쌓였습니다.', 'normal'); }
    dead(1.6);
  }

  /* 골키퍼가 퇴장당하면 수비수 한 명이 장갑을 낀다 */
  function coverGK(side) {
    if (goalkeeper(side)) { return; }
    var best = null, bd = 1e9, i, p, d;
    for (i = 0; i < players.length; i++) {
      p = players[i];
      if (p.side !== side || p.off || isGK(p)) { continue; }
      d = Math.abs(p.y - ownGoalY(side));
      if (isDefGroup(p)) { d -= 9; }
      if (d < bd) { bd = d; best = p; }
    }
    if (!best) { return; }
    best.pos = 'GK';
    best.role = 'GK';
    best.zone = zoneFor('GK', best.baseY, side);
    say('🧤 ' + U.josa(short(best.name), '이/가') + ' 골키퍼 장갑을 낍니다!', 'tactic');
  }

  /* ─────────────────────────  세트피스  ───────────────────────── */
  function bestTaker(side, key) {
    var best = null, bv = -1, i, p, v;
    for (i = 0; i < players.length; i++) {
      p = players[i];
      if (p.side !== side || p.off || isGK(p)) { continue; }
      v = (p.player.set && p.player.set[key]) || 5;
      if (v > bv) { bv = v; best = p; }
    }
    return best;
  }
  function bestBoxTarget(side) {
    var best = null, bv = -1, onBest = null, onV = -1, i, p, v;
    for (i = 0; i < players.length; i++) {
      p = players[i];
      if (p.side !== side || p.off || isGK(p)) { continue; }
      v = p.player.stats.atk + (isFwdGroup(p) ? 20 : 0);
      if (v > bv) { bv = v; best = p; }
      /* v15 — 오프사이드 위치에 서 있지 않은 박스 타깃을 우선한다 (크로스 타이밍) */
      if (!isOffsidePos(p) && v > onV) { onV = v; onBest = p; }
    }
    return onBest || best;
  }

  /* ───────────── v15 세트피스: 실제 규칙 위치에서 재개 ───────────── */
  function teamShort(side) { return side === 'home' ? cfg.homeShort : cfg.awayShort; }

  function sendTo(p, x, y) {
    if (!p) { return; }
    p.setPos = { x: clamp(x, 2, WORLD_W - 2), y: clamp(y, 2, WORLD_H - 2) };
    p.tx = p.setPos.x; p.ty = p.setPos.y;
  }
  function clearSetPos() {
    for (var i = 0; i < players.length; i++) { players[i].setPos = null; }
  }

  function beginSetpiece(type, side, hold, taker, plan) {
    play.phase = 'setpiece';
    play.setpiece = { type: type, side: side, t: hold, ox: null, oy: null, taker: taker || null,
      plan: plan || null, reason: null };
    play.setpiece.ox = ball.x; play.setpiece.oy = ball.y;
    play.atkSide = side;
    ball.carrier = null;
    ball.kind = 'idle';
    ball.vx = 0; ball.vy = 0;
    ball.trail = [];
    ball.shot = null;
    ball.from = null;
    ball.receiver = null;
    ball.offside = null;
    ball.exempt = false;
    ball.contest = null;
    actionTimer = hold + 0.2;
    if (v15 && v15.setpiece[type] !== undefined) { v15.setpiece[type] += 1; }
    logEvt('set:' + type, side, ball.x, ball.y);
    dead(hold * 0.45);
  }

  /* v19b 계측 — 세트피스가 실제로 '어디서' 출발했는지 기록한다.
     sp.ox/sp.oy = 세트피스 성립 순간의 공 위치(터치라인 교차점·코너 플래그·파울 지점·골킥 지점),
     x/y = 실제 발사 위치. d = 둘 사이 오차(월드 단위). QA가 이 값으로 발사 위치를 검사한다. */
  function markLaunch(sp, x, y) {
    var ox = (sp && typeof sp.ox === 'number') ? sp.ox : x;
    var oy = (sp && typeof sp.oy === 'number') ? sp.oy : y;
    v18t.spLaunch.push({
      type: sp ? sp.type : null, side: sp ? sp.side : null,
      x: Math.round(x * 10) / 10, y: Math.round(y * 10) / 10,
      ox: Math.round(ox * 10) / 10, oy: Math.round(oy * 10) / 10,
      d: Math.round(Math.hypot(x - ox, y - oy) * 100) / 100
    });
    if (v18t.spLaunch.length > 80) { v18t.spLaunch.shift(); }
  }

  /* 스로인 — v18 ④: 공이 터치라인을 넘은 정확한 교차점 (x=0 또는 100, y) 에서 던진다 */
  function doThrowIn(side, spot) {
    var outX = ball.x, outY = ball.y;
    var crossY = spot && typeof spot.y === 'number' ? spot.y : clamp(ball.y, 2.5, WORLD_H - 2.5);
    var crossX = spot && typeof spot.x === 'number' ? spot.x : (outX <= 50 ? 0 : WORLD_W);
    var y = clamp(crossY, 2.5, WORLD_H - 2.5);
    var left = crossX <= 50;
    var dir = goalDir(side);
    clearSetPos();
    ball.x = left ? 1.0 : WORLD_W - 1.0;
    ball.y = y;
    v18t.throws.push({
      side: side, edge: 'x', lineX: left ? 0 : WORLD_W,
      throwY: Math.round(y * 10) / 10, crossY: Math.round(crossY * 10) / 10,
      outX: Math.round(outX * 10) / 10, outY: Math.round(outY * 10) / 10
    });
    if (v18t.throws.length > 40) { v18t.throws.shift(); }
    var taker = nearestNToBall(side, 4)[0] || nearestToBall(side, 999);
    if (taker && isGK(taker)) { taker = nearestNToBall(side, 2)[1] || taker; }
    if (taker) { sendTo(taker, left ? 1.6 : WORLD_W - 1.6, y); }
    /* 주변 동료가 라인 안쪽으로 받으러 온다 */
    var recv = nearestNToBall(side, 3), k = 0, i, p;
    for (i = 0; i < recv.length; i++) {
      p = recv[i];
      if (p === taker || isGK(p)) { continue; }
      k++;
      sendTo(p, left ? clamp(6 + k * 9, 6, 34) : clamp(94 - k * 9, 66, 94), clamp(y + dir * (k === 1 ? 5 : -4), 6, WORLD_H - 6));
    }
    beginSetpiece('throw', side, 1.1);
    play.stage = 'mid';
    setSit('throw', teamShort(side) + ' 스로인', true);
    say('🙌 터치라인 밖으로 — ' + teamShort(side) + ' 스로인으로 경기가 재개됩니다.', 'normal');
  }

  /* 골킥 — 골키퍼가 페널티 에어리어에서 차고, 수비수들이 양옆으로 벌린다.
     v86 — 팀컬러에 따라 대형이 갈린다. 짧은 빌드업 팀은 CB·LB·RB·DM이 골문 가까이 벌리고,
     롱 골킥 팀은 CM·AM·FW가 하프라인 부근까지 올라가 낙하지점 경합을 준비한다. */
  function doGoalKick(side) {
    var dir = goalDir(side), gy0 = ownGoalY(side);
    var gk = goalkeeper(side);
    var spotY = gy0 + dir * 6.2;
    var gkProf = goalKickProfile(side);
    /* v86b — 이번 골킥의 방향은 세트피스 시작 때 정한다(대형·해설·킥이 한 방향으로 맞게) */
    var gkWay = V86.on ? v86DecideWay(side, gkProf) : { long: false, mix: 'shared', p: 0, main: true };
    var longGK = V86.on && gkWay.long;
    clearSetPos();
    ball.x = 50; ball.y = spotY;
    if (gk) { sendTo(gk, 50, spotY); }
    var i, p;
    for (i = 0; i < players.length; i++) {
      p = players[i];
      if (p.off || p === gk) { continue; }
      if (p.side === side) {
        if (p.pos === 'CB') { sendTo(p, p.baseX < 50 ? 24 : 76, spotY + dir * 5); }
        else if (p.pos === 'LB' || p.pos === 'LWB') { sendTo(p, sideX(p, 8), spotY + dir * 17); }
        else if (p.pos === 'RB' || p.pos === 'RWB') { sendTo(p, sideX(p, 92), spotY + dir * 17); }
        else if (p.pos === 'DM') { sendTo(p, 50 + (p.baseX < 50 ? -7 : 7), spotY + dir * 11); }
        else if (longGK && (p.pos === 'CM' || p.pos === 'AM' || isFwdGroup(p))) {
          /* v86 — 롱 골킥: 중원·최전방이 하프라인 부근(골라인에서 50~64월드)으로 올라가
             낙하 지점을 향해 몸을 열어 둔다. 좌우로 벌려 경합 인원을 만든다. */
          var upD = p.pos === 'AM' ? 60 * PITCH_K : (isFwdGroup(p) ? 64 * PITCH_K : 52 * PITCH_K);
          sendTo(p, clamp(50 + (p.baseX - 50) * 0.86, 20, 80), gy0 + dir * upD);
        }
      } else if (isFwdGroup(p)) {
        /* 상대 최전방은 하프라인 근처까지 올라와 압박을 준비 */
        sendTo(p, clamp(50 + (p.baseX - 50) * 0.75, 22, 78), spotY + dir * 36);
      }
    }
    /* v86 — 롱 골킥 팀의 상대도 낙하 지점으로 달려들어 경합을 만든다(점유 100% 방지).
       하프라인 밴드로 올라선 미드필더 + 낙하 지점에 가장 가까운 contestN명을 경합 자리로 보낸다. */
    if (longGK) {
      var ay0 = gy0 + dir * V86.longDrop, chal = [], j, q2, dd2;
      for (i = 0; i < players.length; i++) {
        p = players[i];
        if (p.off || p.side === side || isGK(p)) { continue; }
        if (p.pos === 'CM' || p.pos === 'AM' || p.pos === 'DM') {
          var b1 = gy0 + dir * 44 * PITCH_K, b2 = gy0 + dir * 84 * PITCH_K;
          sendTo(p, p.x, clamp(p.y, Math.min(b1, b2), Math.max(b1, b2)));
        }
        chal.push({ p: p, d: Math.hypot(p.x - 50, p.y - ay0) });
      }
      chal.sort(function (a2, b3) { return a2.d - b3.d; });
      for (j = 0; j < V86.contestN && j < chal.length; j++) {
        q2 = chal[j].p; dd2 = V86.contestOff;
        sendTo(q2, clamp(50 + (q2.baseX - 50) * 0.45, 26, 74), ay0 + dir * (j === 0 ? dd2 : -dd2));
      }
    }
    beginSetpiece('goalkick', side, longGK ? 1.9 : 1.7);
    if (play.setpiece) { play.setpiece.v86 = gkWay; }   /* v86b — 킥할 때 이 결정을 그대로 쓴다 */
    play.stage = 'build';
    setSit('goalkick', teamShort(side) + ' 골킥', true);
    say(longGK
      ? '🧤 골킥 — ' + teamShort(side) + ' 골키퍼가 하프라인으로 길게 차 올립니다.'
      : '🧤 골킥 — ' + teamShort(side) + ' 골키퍼가 짧게 시작합니다.', 'normal');
  }

  /* v86 — 롱 골킥 계획: 낙하 지점(하프라인 부근)과 그 지점으로 달려갈 미드필더·공격수를 고른다.
     도착 높이는 arcH 로 맞춘다 — z(dur) = 0.8 + (g/2)·dur²·(arcH−1) 이므로
     목표 높이 V86.longArriveZ 에서 역산하면 '정점은 높고, 목표에서는 살짝 떠서 떨어지는' 궤적이 된다. */
  function v86LongGoalKick(side, passer, escape) {
    var dir = goalDir(side), gy0 = ownGoalY(side);
    var ay = gy0 + dir * clamp(V86.longDrop + range(-V86.longDropJit, V86.longDropJit), 40, 76);
    var ax = 50 + range(-V86.longSideJit, V86.longSideJit);
    var best = null, bs = -1e9, i, q, dd, open, grp, sc;
    for (i = 0; i < players.length; i++) {
      q = players[i];
      if (q.side !== side || q === passer || q.off || isGK(q)) { continue; }
      dd = Math.hypot(q.x - ax, q.y - ay);
      open = nearestOpponent(q, 22).dist;
      grp = isFwdGroup(q) ? 6 : (isMidGroup(q) ? 8 : (q.pos === 'DM' ? 3 : 0));
      sc = grp + open * 0.9 - dd * 1.15 +
        ((q.player.set && q.player.set.jump) ? q.player.set.jump * 0.6 : 0);
      if (sc > bs) { bs = sc; best = q; }
    }
    if (!best) { return null; }
    /* v86b — 리시버가 하프라인에서 멀리 떨어져 있으면(빌드업 팀이 섞어 찰 때) 그 선수 앞으로 당긴다.
       길게 차도 받을 사람이 있는 곳으로 — 혼자 멀리 걷어차는 공이 되지 않게. */
    var reachD = Math.hypot(best.x - ax, best.y - ay);
    if (reachD > 18) {
      ay = clamp(best.y + dir * 5, 40, 80);
      ax = clamp(best.x, 32, 68);
    }
    var dist = Math.max(1.2, Math.hypot(ax - ball.x, ay - ball.y));
    var dur = dist / V86.longSpeed;
    var arcH = 1 + (2 * (V86.longArriveZ - 0.8)) / (V73.passG * dur * dur);
    arcH = clamp(arcH, 1.0, 1.60);
    return { target: best, ax: ax, ay: ay, dist: dist, dur: dur, arcH: arcH, escape: !!escape };
  }
  /* v86 — 빌드업 팀이 전방 압박에 완전히 갇혔는가: 공 주변에 상대가 몰려 있고,
     짧게 받을 후보 중 여유 공간이 있는 선수가 하나도 없을 때만 '탈출 롱킥'을 허용한다. */
  function v86TrapEscape(side) {
    var i, q, n = 0, cand = 0, d;
    for (i = 0; i < players.length; i++) {
      q = players[i];
      if (q.off || q.side === side) { continue; }
      if (Math.hypot(q.x - ball.x, q.y - ball.y) < V86.trapR) { n++; }
    }
    if (n < V86.trapN) { return false; }
    for (i = 0; i < players.length; i++) {
      q = players[i];
      if (q.off || q.side !== side || isGK(q)) { continue; }
      d = Math.hypot(q.x - ball.x, q.y - ball.y);
      if (d < 3 || d > 34) { continue; }
      if (nearestOpponent(q, 18).dist >= V86.trapOpen) { cand++; }
    }
    return cand === 0;
  }

  /* v86b — 이번 골킥을 '길게' 찰지 '짧게' 찰지 고른다.
     팀컬러가 주력(mixMain)을 정하고, 경기 상황이 반대 선택을 섞는다.
       빌드업 팀  : 짧게가 주력. 상대 압박이 거세거나(pressed) 전방이 열렸으면(openFront)
                    롱을 24%까지 섞고, 잔잔하면 12%.
       롱 골킥 팀 : 길게가 주력. 수비수 주변이 완전히 비었으면(openShort) 짧게를 25%까지,
                    아니면 20% 섞는다.
     완전히 갇힌 빌드업 팀은 executeSetpiece 의 탈출 롱킥(v86TrapEscape)이 따로 처리한다. */
  function v86ShortLook(side) {
    var i, q, d, n = 0, pressN = 0, bestOpen = -1, frontOpen = -1;
    for (i = 0; i < players.length; i++) {
      q = players[i];
      if (q.off || q.side === side) { continue; }
      if (Math.hypot(q.x - ball.x, q.y - ball.y) < V86.hotPressR) { n++; }
    }
    for (i = 0; i < players.length; i++) {
      q = players[i];
      if (q.off || q.side !== side || isGK(q)) { continue; }
      d = Math.hypot(q.x - ball.x, q.y - ball.y);
      if (d < 3 || d > 40) { continue; }
      var op = nearestOpponent(q, 18).dist;
      if (op > bestOpen) { bestOpen = op; }
      if (d > 34 && op > frontOpen) { frontOpen = op; }
      if (op < V86.openShort) { pressN++; }
    }
    return { pressN: n, bestOpen: bestOpen, frontOpen: frontOpen };
  }
  function v86DecideWay(side, prof) {
    var look = v86ShortLook(side);
    var pressed = look.pressN >= V86.hotPressN;
    var openFront = look.frontOpen >= V86.openFront;
    var openShort = look.bestOpen >= V86.openShort;
    var pLong, mix;
    if (prof.build) {
      pLong = (pressed || openFront) ? V86.mixBuildLongHot : V86.mixBuildLong;
      mix = (pressed ? 'pressed' : (openFront ? 'front' : 'calm'));
    } else {
      pLong = 1 - (openShort ? V86.mixLongShortOpen : V86.mixLongShort);
      mix = openShort ? 'open' : 'normal';
    }
    var long = chance(pLong);
    return { long: long, p: Math.round(pLong * 100) / 100, mix: mix,
      pressed: pressed, openFront: openFront, openShort: openShort,
      main: prof.build ? !long : long };
  }

  /* v29 ② — 공중볼 우위 점수: 키·피지컬(수비/공격)·제공권 세트 + 포지션 보정 */
  /* v49b — 코너 대형 슬롯을 킥 직전에 정확한 좌표로 스냅(분리력에 밀려 박스 밖으로 나가는 것 방지) */
  function v49SnapCornerBox() {
    if (!spLayout || !spLayout.slots) { return; }
    var inside = { near: 1, far: 1, spot: 1, six: 1, second: 1, mark: 1, zone: 1, postcover: 1 };
    var i, j, s2, p, list = [];
    for (i = 0; i < spLayout.slots.length; i++) {
      s2 = spLayout.slots[i];
      if (!inside[s2.role]) { continue; }
      p = null;
      for (j = 0; j < players.length; j++) {
        if (players[j].player && players[j].player.id === s2.id) { p = players[j]; break; }
      }
      if (!p || p.off) { continue; }
      p.x = s2.x; p.y = s2.y;
      p.tx = s2.x; p.ty = s2.y;
      list.push(p);
    }
    separate();
    /* 분리력에 밀려 박스 밖으로 나가지 않게 한 번 더 박스 안쪽으로 클램프 */
    var gyA = attackGoalY(spLayout.side), dA = goalDir(spLayout.side);
    var ylo = Math.min(gyA - dA * 6.0, gyA - dA * 15.8), yhi = Math.max(gyA - dA * 6.0, gyA - dA * 15.8);
    for (i = 0; i < list.length; i++) {
      list[i].x = clamp(list[i].x, 31, 69);
      list[i].y = clamp(list[i].y, ylo, yhi);
    }
    /* 계측 — 킥 순간 페널티 박스 안 인원(공격/수비) */
    var atkSide = spLayout.side;
    var gy2 = attackGoalY(atkSide);
    var cnt = { n: 0, atk: 0, def: 0 };
    for (i = 0; i < players.length; i++) {
      p = players[i];
      if (p.off || isGK(p)) { continue; }
      if (Math.abs(p.y - gy2) > 19.8 || p.x < 21.5 || p.x > 78.5) { continue; }
      cnt.n += 1;
      if (p.side === atkSide) { cnt.atk += 1; } else { cnt.def += 1; }
    }
    v49t.cornerBox = cnt;
  }

  function aerialScore(p) {
    var pl = p.player || {}, stt = pl.stats || {}, sst = pl.set || {};
    return (pl.height || 175) * 0.62 + (stt.def || 40) * 0.5 + (stt.atk || 40) * 0.3 +
      (sst.cap || 5) * 1.7 + (p.pos === 'CB' ? 26 : (isFwdGroup(p) ? 16 : 0));
  }

  /* ───────────────── v29 ② — 세트피스 전용 대형 ─────────────────
     코너·공격 진영 프리킥에서 양 팀이 '무엇을 하려는지'가 화면에서 읽히게 만든다.
       공격 : 제공권 상위 2명(장신 CB)을 니어/파포스트에 세우고, 1명 페널티스팟,
              1명 아크, 1명은 짧은 옵션. 역습 대비로 2명은 후방 커버(하프라인).
       수비 : 니어/파포스트·스팟 1대1 마크 + 골문 앞 존 2명 + 파포스트 커버,
              프리킥은 수비벽 3명까지 명시적으로 배치.
     슬롯 좌표는 크로스 목표·헤딩 경합·오버레이 연출에 그대로 공유된다. */
  function setpieceBox(side, type, opt) {
    var o = opt || {};
    var gy = attackGoalY(side), dir = goalDir(side);
    var atk = side, def = side === 'home' ? 'away' : 'home';
    var nearLeft = ball.x < 50;
    var nearX = nearLeft ? 41.5 : 58.5, farX = nearLeft ? 58.5 : 41.5;
    var i, p;
    var cand = [], ment = [];
    for (i = 0; i < players.length; i++) {
      p = players[i];
      if (p.off || isGK(p)) { continue; }
      if (p.side === atk) { if (p !== o.taker) { cand.push(p); } }
      else { ment.push(p); }
    }
    cand.sort(function (a, b) { return aerialScore(b) - aerialScore(a); });
    var nearP = cand[0] || null, farP = cand[1] || null;
    var spotP = cand[2] || null, arcP = cand[3] || null, shortP = cand[4] || null;
    var extras = cand.slice(5);
    var slots = [];
    function put(pl, role, x, y, label, color) {
      if (!pl) { return; }
      x = clamp(x, 3, 97); y = clamp(y, 3, WORLD_H - 3);
      sendTo(pl, x, y);
      slots.push({ id: pl.player.id, name: pl.name, role: role, x: Math.round(x * 10) / 10, y: Math.round(y * 10) / 10 });
      if (label) { bubbleUnique(pl, label, color || '#ffd98a', 3.0); }
    }
    /* ── 공격 대형 ── */
    var deepFk = type === 'fk';
    var isCorner = type === 'corner';
    /* 박스 깊이(골문→페널티 에어리어 18.8·스팟 12.6 월드 단위)를 최대한 써서
       니어/파포스트·스팟·아크가 세로로도 분리되게 세운다 */
    var nearY = gy - dir * (deepFk ? 10.2 : 9.6), farY = gy - dir * (deepFk ? 13.4 : 12.6);
    var spotY = gy - dir * (deepFk ? 17.4 : (isCorner ? 14.2 : 16.2));
    var arcY = gy - dir * 25.0, shortY = gy - dir * 5.6;
    /* v49b — 코너는 박스 안에 공격수 5명(니어·파·스팟·6야드 혼전·세컨스팟)을 세운다.
       v48까지는 3명만 들어가 박스가 텅 비어 보였다. */
    var sixP = null, secondP = null, shortC = null;
    var sixX = 50 + (nearLeft ? -7.5 : 7.5), secondX = 50 + (nearLeft ? 10 : -10);
    var sixY = gy - dir * 7.2, secondY = gy - dir * 14.0;
    if (isCorner) {
      sixP = cand[3] || null; secondP = cand[4] || null; shortC = cand[5] || null;
    } else {
      shortC = shortP;
    }
    put(nearP, 'near', nearX, nearY, '🎯 니어포스트', '#ffd98a');
    put(farP, 'far', farX, farY, '🎯 파포스트', '#ffb066');
    put(spotP, 'spot', 50, spotY, null);
    if (isCorner) {
      put(sixP, 'six', sixX, sixY, null);
      put(secondP, 'second', secondX, secondY, null);
      put(shortC, 'short', nearLeft ? 29 : 71, shortY, null);
    } else {
      put(arcP, 'arc', 50 + (nearLeft ? -6 : 6), arcY, null);
      put(shortC, 'short', nearLeft ? 30 : 70, shortY, null);
    }
    /* 역습 대비 후방 커버 2명 (하프라인 부근) */
    var backOff = isCorner ? 6 : 5;
    if (!isCorner && V82.on && Math.abs(ball.y - gy) < 34) {
      /* v82 ⑥ — 박스 앞 프리킥도 골문 앞 6야드에 한 명 더 세워 박스 공방을 만든다 */
      put(cand[5] || null, 'six', sixX, gy - dir * 7.6, null);
      backOff = 6;
    }
    var back1 = cand[backOff] || null, back2 = cand[backOff + 1] || null;
    put(back1, 'back', nearLeft ? 34 : 66, gy - dir * 33, '🧱 후방 커버', '#9fd8ff');
    put(back2, 'back', 50, gy - dir * 40, null);
    /* 나머지는 세컨볼 자리(박스 바깥 아크 좌우) */
    var k = 0;
    for (i = backOff + 2; i < cand.length; i++) {
      put(cand[i], 'rebound', 50 + (k % 2 ? 13 : -13), gy - dir * (24 + Math.floor(k / 2) * 5), null);
      k += 1;
    }
    /* ── 수비 대형 ── */
    ment.sort(function (a, b) { return Math.abs(a.y - gy) - Math.abs(b.y - gy); });
    var wallList = [];
    if (o.wallSpot) {
      var sortW = ment.slice();
      sortW.sort(function (a, b) { return Math.abs(a.y - o.wallSpot.y) + Math.abs(a.x - o.wallSpot.x) - (Math.abs(b.y - o.wallSpot.y) + Math.abs(b.x - o.wallSpot.x)); });
      for (i = 0; i < sortW.length && i < 3; i++) {
        var off2 = (i - 1) * 5.2;
        put(sortW[i], 'wall', o.wallSpot.x + o.wallSpot.px * off2, o.wallSpot.y + o.wallSpot.py * off2, null);
        wallList.push(sortW[i]);
      }
    }
    /* 수비벽 뒤 나머지로 마크·존 구성 */
    var left = [];
    for (i = 0; i < ment.length; i++) { if (wallList.indexOf(ment[i]) < 0) { left.push(ment[i]); } }
    var nearPos = { x: nearX, y: nearY }, farPos = { x: farX, y: farY }, spotPos = { x: 50, y: spotY }, arcPos = { x: 50 + (nearLeft ? -6 : 6), y: arcY };
    function mark(pl, who, pos) {
      if (!pl || !pos) { return; }
      /* 공격수보다 골문 쪽, 그리고 터치라인 쪽으로 비껴 서 토큰이 겹치지 않게 한다 */
      var mx = pos.x + (pos.x < 50 ? -5.2 : 5.2);
      put(pl, 'mark', clamp(mx, 6, 94), pos.y + dir * 2.6, null);
      pl.mark = who || null;
    }
    var mi = 0;
    mark(left[mi++], nearP, nearPos);
    mark(left[mi++], farP, farPos);
    mark(left[mi++], spotP, spotPos);
    if (isCorner) {
      /* v49b — 6야드 혼전·세컨스팟까지 1대1 마크(박스 안 수비수 8명) */
      mark(left[mi++], sixP, { x: sixX, y: sixY });
      mark(left[mi++], secondP, { x: secondX, y: secondY });
    } else if (!o.wallSpot) {
      mark(left[mi++], arcP, arcPos);
    }
    /* 존 수비 2명 — 골문 앞 6야드 박스 */
    if (left[mi]) { put(left[mi++], 'zone', 39.0, gy - dir * 8.2, null); }
    if (left[mi]) { put(left[mi++], 'zone', 61.0, gy - dir * 8.2, null); }
    /* 니어포스트 골키퍼 앞 커버 + 짧은 옵션 견제 + 세컨볼 */
    if (left[mi]) { put(left[mi++], 'postcover', nearX, gy - dir * 3.2, null); }
    if (left[mi] && shortP) { put(left[mi++], 'shortcover', clamp((shortP ? (nearLeft ? 34 : 66) : 50), 6, 94), gy - dir * 5.6, null); }
    for (; mi < left.length; mi++) {
      put(left[mi], 'rebound', 50 + ((mi % 2) ? 15 : -15), gy - dir * (23 + (mi % 3) * 5), null);
    }
    var gkD = goalkeeper(def);
    if (gkD) { sendTo(gkD, nearLeft ? 47.5 : 52.5, gy - dir * 2.6); }
    spLayout = {
      type: type, side: side, nearX: nearX, farX: farX, nearLeft: nearLeft,
      near: nearP ? { x: nearX, y: nearY, name: nearP.name, id: nearP.player.id } : null,
      far: farP ? { x: farX, y: farY, name: farP.name, id: farP.player.id } : null,
      spot: spotP ? { x: 50, y: spotY } : null,
      slots: slots,
      back: slots.filter(function (s2) { return s2.role === 'back'; }).length,
      wall: wallList.length
    };
    v29t.sp.near = nearP ? nearP.name : null;
    v29t.sp.far = farP ? farP.name : null;
    v29t.sp.back = spLayout.back;
    v29t.sp.wall = wallList.length;
    v29t.sp.box = slots.filter(function (s2) { return s2.role === 'near' || s2.role === 'far' || s2.role === 'spot'; }).length;
    v29t.sp.last = { type: type, side: side, near: v29t.sp.near, far: v29t.sp.far, wall: wallList.length, back: spLayout.back, min: minute() };
    void o;
    return spLayout;
  }

  function doCorner(side) {
    var dir = goalDir(side);
    var gy = attackGoalY(side);
    var left = ball.x < 50;
    clearSetPos();
    /* v49b — 코너는 정확히 코너 플래그 모서리에서 올라온다(2.4/2.2는 스로인 자리처럼 안쪽이었다). */
    ball.x = left ? 0.6 : WORLD_W - 0.6;
    ball.y = side === 'home' ? 0.6 : WORLD_H - 0.6;
    var taker = bestTaker(side, 'ck');
    if (taker) { sendTo(taker, left ? 1.6 : WORLD_W - 1.6, side === 'home' ? 1.6 : WORLD_H - 1.6); }
    /* v29 ② — 코너 전용 대형: 장신 CB 니어/파포스트 + 후방 커버 2명, 수비는 1대1 + 존 */
    var ly = setpieceBox(side, 'corner', { taker: taker });
    /* v49 ④ — 후반 88분 이후 1점 차로 뒤진 팀의 코너: 골키퍼가 골문을 비우고 박스로 올라온다 */
    if (v49GkUpOn(side)) { v49GkUp(side, left); }
    v29t.sp.corner += 1;
    if (side === 'home' && minute() < 45) { missionT.cornerFirst += 1; }
    beginSetpiece('corner', side, 2.9);
    play.stage = 'final';
    setSit('corner', teamShort(side) + ' 코너킥', true);
    crowdUp(0.34);
    say('🚩 코너킥! ' + teamShort(side) + ' — 박스 안에 양 팀 선수들이 헤더 경합 대형으로 모집니다.', 'tactic');
    say('📐 ' + teamShort(side) + ' 대형: ' + (ly.near ? short(ly.near.name) + ' 니어포스트' : '니어포스트') +
      (ly.far ? ' · ' + short(ly.far.name) + ' 파포스트' : '') + ' · 후방 커버 ' + ly.back + '명 / ' +
      teamShort(side === 'home' ? 'away' : 'home') + ' 수비벽 없이 박스 1대1 + 존', 'tactic');
    bubbleUnique(taker, '🚩 코너 크로스!', '#ffd98a', 2.0);
    sayExp(pick([
      '코너는 결국 첫 번째 공이 전부입니다. 니어포스트를 누가 먼저 치고 나가느냐죠.',
      '장신 센터백을 니어와 파포스트에 세웠습니다. 이제 키 차이 싸움입니다.',
      '골키퍼가 나올지, 남을지가 이 장면의 핵심입니다.'
    ]));
  }

  function freeKick(side, spotX, spotY, indirect, opt) {
    v50ScriptedMove();                      /* v50 — 재개 지점으로 공을 옮기는 프레임 */
    opt = opt || {};
    var dir = goalDir(side);
    var gy = attackGoalY(side);
    if (typeof spotX === 'number') { ball.x = spotX; }
    if (typeof spotY === 'number') { ball.y = spotY; }
    ball.x = clamp(ball.x, 8, 92);
    ball.y = clamp(ball.y, 8, WORLD_H - 8);
    clearSetPos();
    /* v98 ② — 프리킥 거리별 이원화.
       직접 사거리(≤36월드 ≈ 24.5m) 안이면 수비벽을 세우고 직접 프리킥 슛, 중원~공격 진영(≤70)은
       박스로 띄운 크로스(헤더·세컨볼 경합), 자기 진영 깊숙(>70)은 짧은 재개 패스.
       v97c는 30월드 하나로 갈랐고, 크로스는 박스 경합 없이 골문 앞으로 굴려 보내는 척만 했다. */
    var fdist = Math.abs(ball.y - gy);
    var plan;
    if (indirect) { plan = 'pass'; }
    else if (V98.on && V98.fkOn) {
      plan = fdist <= V98.fkDirectD ? 'direct' : (fdist <= V98.fkCrossD ? 'cross' : 'short');
    } else { plan = null; }   /* v97c 동작 유지 — 실행 단계의 dist<30 판정을 쓴다 */
    if (V98.on && V98.fkOn) {
      v98t.lastFk = { side: side, dist: Math.round(fdist * 10) / 10, plan: plan,
        reason: opt.reason || '', min: minute(), indirect: !!indirect };
      if (v98t.fkDist[side].length < 80) { v98t.fkDist[side].push(Math.round(fdist * 10) / 10); }
    }
    /* v33 — 간접 프리킥(오프사이드)은 'pk'(승부차기) 능력치로 키커를 고르던 버그를 고쳐
       프리킥 능력치로 고른다. 호출자가 키커를 지정하면 그 선수를 그대로 쓴다. */
    var taker = opt.taker || bestTaker(side, 'fk');
    if (taker) { sendTo(taker, ball.x + (ball.x < 50 ? 1.5 : -1.5), ball.y - dir * 3.4); }
    /* 수비벽 — 공과 골문 사이에 3명이 벽을 세운다 */
    var dx = 50 - ball.x, dy = gy - ball.y;
    var len = Math.max(1, Math.hypot(dx, dy));
    var wx = ball.x + dx / len * 9.6, wy = ball.y + dy / len * 9.6;
    var px = -dy / len, py = dx / len;
    var wall = [], i, q;
    for (i = 0; i < players.length; i++) {
      q = players[i];
      if (q.side === side || q.off || isGK(q)) { continue; }
      wall.push(q);
    }
    wall.sort(function (a, b) { return Math.abs(a.y - wy) - Math.abs(b.y - wy); });
    /* v29 ② — 공격 진영 프리킥은 코너와 같은 박스 대형 + 명시적 수비벽을 쓴다.
       v98 — 'cross' 로 분기된 프리킥은 거리와 무관하게 박스 대형을 세운다(헤더 경합이 목적). */
    var dg = Math.abs(ball.y - gy);
    var attackingThird = indirect ? false : (plan === 'cross' || (progressOf(side, ball.y) > 0.58 && dg < 45));
    if (attackingThird) {
      setpieceBox(side, 'fk', { taker: taker, wallSpot: { x: wx, y: wy, px: px, py: py } });
      v29t.sp.fk += 1;
      beginSetpiece('fk', side, 2.7, taker, plan);
      play.setpiece.reason = opt.reason || '';
      play.setpiece.ox = ball.x; play.setpiece.oy = ball.y;
      setSit('fk', teamShort(side) + ' 프리킥' + (opt.reason ? ' · ' + opt.reason : '') +
        (plan === 'direct' ? ' · 직접 슛' : ' · 크로스'), true);
      if (plan === 'direct') {
        banner('🎯 프리킥', teamShort(side) + (opt.reason ? ' · ' + opt.reason : '') + ' · 직접 슛');
        bannerT = 1.5;
        bubble(taker || ball.carrier, '🔥 직접 슛!', '#ffb066', 1.4);
        say('🎯 ' + teamShort(side) + ' 프리킥' + (opt.reason ? ' — ' + opt.reason : '') + '! 수비벽 ' +
          (spLayout ? spLayout.wall : 3) + '명을 세우고 ' + (taker ? short(taker.name) : '키커') +
          '이 직접 골문을 감아찹니다.', 'tactic');
        sayExp('벽 위를 넘기거나 벽 옆으로 감아야 합니다. 키커의 발끝이 전부입니다.');
      } else {
        banner('🎯 프리킥 크로스', teamShort(side) + (opt.reason ? ' · ' + opt.reason : '') + ' · 박스로');
        bannerT = 1.5;
        bubble(taker || ball.carrier, '🎯 프리킥 크로스!', '#ffd98a', 1.4);
        say('🎯 ' + teamShort(side) + ' 프리킥' + (opt.reason ? ' — ' + opt.reason : '') + '! ' +
          (spLayout && spLayout.near ? short(spLayout.near.name) + ' 니어 · ' : '') +
          (spLayout && spLayout.far ? short(spLayout.far.name) + ' 파포스트 · ' : '') +
          '박스 안으로 띄워 헤더 경합을 노립니다.', 'tactic');
        sayExp('수비벽 너머 박스 안 첫 공 경합 — 헤더가 살아나면 세컨볼까지 이어집니다.');
      }
      return;
    }
    /* v98 — 자기 진영 깊숙한 프리킥: 크로스 대신 가장 안전한 동료에게 짧게 재개한다. */
    if (plan === 'short') {
      beginSetpiece('fk', side, 1.2, taker, 'short');
      play.setpiece.reason = opt.reason || '';
      play.setpiece.ox = ball.x; play.setpiece.oy = ball.y;
      setSit('fk', teamShort(side) + ' 프리킥' + (opt.reason ? ' · ' + opt.reason : '') + ' · 짧은 재개', true);
      say('🎯 ' + teamShort(side) + ' 프리킥' + (opt.reason ? ' — ' + opt.reason : '') + '. ' +
        (taker ? short(taker.name) : '키커') + '이 가까운 동료에게 짧게 내줍니다.', 'tactic');
      return;
    }
    for (i = 0; i < wall.length && i < 3; i++) {
      var off = (i - 1) * 5.4;
      sendTo(wall[i], clamp(wx + px * off, 4, 96), clamp(wy + py * off, 4, WORLD_H - 4));
    }
    var gk = goalkeeper(side === 'home' ? 'away' : 'home');
    if (gk) { sendTo(gk, clamp(50 + (ball.x - 50) * 0.18, 42, 58), gy - dir * 1.6); }
    beginSetpiece(indirect ? 'indirect' : 'fk', side, indirect ? 1.9 : 2.1, taker, plan);
    play.setpiece.reason = opt.reason || '';
    play.setpiece.ox = ball.x; play.setpiece.oy = ball.y;
    setSit('fk', teamShort(side) + (indirect ? ' 간접 프리킥' : ' 프리킥') + (opt.reason ? ' · ' + opt.reason : ''), true);
    say('🎯 ' + teamShort(side) + (indirect ? ' 간접 프리킥' : ' 프리킥') + (opt.reason ? ' — ' + opt.reason : '') + ' — ' +
      (wall.length ? '수비벽 ' + Math.min(3, wall.length) + '명이 섰습니다. ' : '') +
      (!indirect && plan === 'direct' ? '직접 슛 각도입니다!' : '박스로 크로스를 올릴 수 있습니다.'), 'tactic');
  }

  /* 페널티킥 — 키커 vs 골키퍼 1:1 */
  function doPenalty(side, reason) {
    v50ScriptedMove();                      /* v50 — 페널티 스팟 재배치 */
    var dir = goalDir(side);
    var gy = attackGoalY(side);
    clearSetPos();
    ball.x = 50;
    ball.y = gy - dir * 11;
    ball.kind = 'idle';
    ball.vx = 0; ball.vy = 0;
    ball.shot = null;
    var taker = bestTaker(side, 'pk');
    if (taker) { sendTo(taker, 50, ball.y - dir * 3.6); }
    var gk = goalkeeper(side === 'home' ? 'away' : 'home');
    if (gk) { sendTo(gk, 50, gy - dir * 1.3); }
    var i, p, k = 0;
    for (i = 0; i < players.length; i++) {
      p = players[i];
      if (p.off || p === taker || p === gk) { continue; }
      /* v16 — 줄을 서는 선수들이 같은 좌표에 겹치지 않게 두 줄로 벌린다 */
      var row = k % 2, col = Math.floor(k / 2);
      sendTo(p, clamp(20 + col * 15, 18, 82), gy - dir * (row ? 21 : 26.5));
      k++;
    }
    beginSetpiece('pk', side, 2.9);
    SND.whistle();
    crowdUp(0.5);
    setSit('pk', teamShort(side) + ' 페널티킥' + (reason ? ' · ' + reason : ''), true);
    banner('페널티킥', (taker ? short(taker.name) : '') + (gk ? ' vs ' + short(gk.name) : '') + (reason ? ' · ' + reason : ''));
    bannerT = 1.6;
    say('⚽ 페널티킥 선언! ' + (reason ? reason + ' — ' : '') + (taker ? U.josa(short(taker.name), '이/가') : '키커가') + ' 공을 세팅하고 ' +
      (gk ? short(gk.name) : '골키퍼') + ' 골키퍼와 1:1로 맞섭니다.', 'tactic');
    dead(2.0);
  }

  function executeSetpiece(sp) {
    /* v92 — 우리 팀 PK 는 '직접 차기' 무대를 먼저 연다(자동·[자동 슛]이면 종전 자동 처리) */
    if (sp && sp.type === 'pk' && !sp.pkPlan && !sp.pkAuto && pkInteractive(sp.side)) {
      sp.t = 0.20;
      if (pkBeginMatch(sp)) { return; }
    }
    play.phase = 'play';
    play.setpiece = null;
    clearSetPos();
    var side = sp.side;
    var dir = goalDir(side);
    var gy = attackGoalY(side);
    var taker = (sp.taker && !sp.taker.off) ? sp.taker : bestTaker(side, sp.type === 'corner' ? 'ck' : (sp.type === 'pk' ? 'pk' : 'fk'));
    var scorer = bestBoxTarget(side);
    var dist = Math.abs(ball.y - gy);
    var xg, tx, ty, dur, speed, by;
    /* v92 — 직접 차기 결과(조준·높이·판정)를 담는 자리 */
    var pkH = null, pkOn = null, pkGoal = null, pkPost = false, pkDive = null;

    /* 스로인 · 골킥: 던지거나 차서 동료에게 연결한다 (오프사이드 면제) */
    if (sp.type === 'throw' || sp.type === 'goalkick') {
      var passer = sp.type === 'goalkick' ? (goalkeeper(side) || taker) : taker;
      var target = null, bv = -1e9, i, q, d, open, v;
      /* ── v86 — 팀컬러별 골킥 ──
         롱 골킥 팀(또는 빌드업 팀이 전방 압박에 완전히 갇힌 예외)은 하프라인 부근으로 길게 찬다. */
      var gkProf = (sp.type === 'goalkick') ? goalKickProfile(side) : null;
      var gkEscape = !!(gkProf && gkProf.build && v86TrapEscape(side));
      /* v86b — 세트피스 시작 때 정한 방향(주력/섞음). 없으면(옛 세트피스) 지금 정한다. */
      var gkWay = (gkProf && sp.v86) ? sp.v86 : (gkProf ? v86DecideWay(side, gkProf) : null);
      var gkLong = !!(V86.on && gkProf && (gkEscape || (gkWay && gkWay.long)));
      if (gkProf) {
        v86t.dbg = { side: side, passer: !!passer, build: gkProf.build, score: gkProf.score,
          escape: gkEscape, long: gkLong, mix: gkWay ? gkWay.mix : null, p: gkWay ? gkWay.p : null, target: null };
      }
      if (gkLong) {
        var plan = v86LongGoalKick(side, passer, gkEscape);
        if (plan && plan.target && passer) {
          var lox = ball.x, loy = ball.y;
          ball.exempt = true;
          passer.x = lox; passer.y = loy - dir * 0.5;
          separate();
          /* v86b — 낙하 지점은 '경합'이다: 리시버에게 자동으로 붙지 않고 루즈볼로 떨어져
             양 팀이 달려든다(골킥으로 점유를 100% 가져가지 않게). */
          kickPass(passer, plan.target, 'longkick', { x: lox, y: loy },
            { tx: plan.ax, ty: plan.ay, speed: V86.longSpeed, arcH: plan.arcH,
              meetT: V86.longMeetT, loose: true });
          ball.v86gk = true;
          markLaunch(sp, lox, loy);
          v86t.n += 1; v86t.longN += 1;
          if (gkWay && gkWay.main) { v86t.mainN += 1; } else { v86t.mixN += 1; }
          v86t.dbg.target = plan.target.name; v86t.dbg.way = 'long';
          if (gkEscape) { v86t.escape += 1; }
          v86t.last = {
            t: Math.round(simTime * 10) / 10, side: side, build: gkProf.build, escape: !!gkEscape,
            from: passer.name, to: plan.target.name, type: 'longkick',
            fromY: Math.round(loy * 10) / 10, aimY: Math.round(plan.ay * 10) / 10,
            dist: Math.round(plan.dist * 10) / 10, dur: Math.round(plan.dur * 100) / 100,
            arcH: Math.round(plan.arcH * 1000) / 1000, score: gkProf.score, why: gkProf.why,
            mix: gkWay ? gkWay.mix : '', main: gkEscape ? false : (gkWay ? !!gkWay.main : true),
            pLong: gkWay ? gkWay.p : null
          };
          bubble(passer, gkEscape ? '🥾 골킥 — 탈출!' : '🥾 롱 골킥!', '#ffe0a0', 1.3);
          say((gkEscape ? '🧤 압박에 갇힌 골킥 — ' : '🧤 롱 골킥 — ') +
            short(passer.name) + '의 공이 하프라인 부근 ' + short(plan.target.name) +
            ' 쪽으로 크게 날아갑니다!', 'normal');
          return;
        }
      }
      for (i = 0; i < players.length; i++) {
        q = players[i];
        if (q.side !== side || q === passer || q.off || isGK(q)) { continue; }
        d = Math.hypot(q.x - ball.x, q.y - ball.y);
        if (d > (sp.type === 'goalkick' ? 46 : 30)) { continue; }
        open = nearestOpponent(q, 22).dist;
        v = open * 1.5 - d * 0.55 + (isMidGroup(q) ? 6 : 0) + (isDefGroup(q) && sp.type === 'goalkick' ? 5 : 0);
        if (v > bv) { bv = v; target = q; }
      }
      /* v19b — 반경 안에 받아 줄 동료가 없으면 '가장 가까운 동료'를 골라 그 선수에게 연결한다.
         (예전엔 giveBall로 공을 아무 데나 있는 선수 발밑으로 옮겨, 스로인·골킥이 엉뚱한
          위치에서 재개되는 두 번째 경로가 있었다) 공은 항상 세트피스 지점에서 출발한다. */
      if (!target) {
        var nd = 1e9;
        for (i = 0; i < players.length; i++) {
          q = players[i];
          if (q.side !== side || q === passer || q.off || isGK(q)) { continue; }
          d = Math.hypot(q.x - ball.x, q.y - ball.y);
          if (d < nd) { nd = d; target = q; }
        }
      }
      if (passer && target) {
        /* v86 — 짧은 골킥 계측(어느 팀이·누구에게·얼만큼 짧게) */
        if (gkProf) {
          v86t.n += 1; v86t.shortN += 1;
          if (gkWay && gkWay.main) { v86t.mainN += 1; } else { v86t.mixN += 1; }
          v86t.dbg.target = target.name; v86t.dbg.way = 'short';
          v86t.last = {
            t: Math.round(simTime * 10) / 10, side: side, build: true, escape: false,
            from: passer.name, to: target.name, type: 'progressive',
            fromY: Math.round(ball.y * 10) / 10, aimY: Math.round(target.y * 10) / 10,
            dist: Math.round(Math.hypot(target.x - ball.x, target.y - ball.y) * 10) / 10,
            dur: 0, arcH: 0, score: gkProf.score, why: gkProf.why,
            mix: gkWay ? gkWay.mix : '', main: gkWay ? !!gkWay.main : true, pLong: gkWay ? gkWay.p : null
          };
        }
        ball.exempt = true;                 /* 스로인·골킥 재개 패스는 오프사이드 없음 */
        /* v19b 버그 수정 — 공은 '세트피스 지점'에서 출발한다.
           예전엔 ball.x = passer.x 로 공을 던지는 선수 발밑으로 순간이동시켰다. 스로인은 1.1초,
           골킥은 1.7초뿐이라 터치라인·골킥 지점에 도착하지 못한 선수가 있으면 공이 피치
           한가운데에서 올라갔다. 이제 공은 그대로 두고 선수를 공 자리로 스냅한다. */
        var sox = ball.x, soy = ball.y;
        if (sp.type === 'throw') {
          passer.x = sox <= 50 ? 1.2 : WORLD_W - 1.2;   /* 터치라인 바로 안쪽 */
          passer.y = soy;
        } else {
          passer.x = sox;                                 /* 골킥: 공 뒤에 선다 */
          passer.y = soy - dir * 0.5;
        }
        separate();
        kickPass(passer, target, 'progressive', { x: sox, y: soy });
        markLaunch(sp, sox, soy);
        bubble(passer, sp.type === 'goalkick' ? '🥾 골킥!' : '🙌 스로인!', '#bfe8ff', 1.2);
        say(sp.type === 'goalkick'
          ? short(passer.name) + '의 골킥이 ' + short(target.name) + '에게 연결됩니다.'
          : U.josa(short(passer.name), '의') + ' 스로인 — ' + U.josa(short(target.name), '이/가') + ' 받습니다.', 'normal');
      } else {
        var fallback = target || nearestToBall(side, 999);
        if (fallback) { giveBall(fallback); }
      }
      return;
    }

    /* 간접 프리킥: v19 ③ — 골문 근처면 박스로 로프트 볼을 올려 경합을 만들고, 멀면 연결한다 */
    if (sp.type === 'indirect') {
      if (dist < 42 && chance(0.62)) { launchContest(sp, side); return; }
      var opt = null, ov = -1e9, j, r, dr, opn, vv;
      for (j = 0; j < players.length; j++) {
        r = players[j];
        if (r.side !== side || r === taker || r.off || isGK(r)) { continue; }
        dr = Math.hypot(r.x - ball.x, r.y - ball.y);
        if (dr < 4 || dr > 32) { continue; }
        opn = nearestOpponent(r, 20).dist;
        vv = opn * 1.6 - dr * 0.4 + (isMidGroup(r) ? 5 : 0);
        if (vv > ov) { ov = vv; opt = r; }
      }
      if (opt && taker) {
        ball.exempt = false;
        /* v19b 버그 수정 — 간접 프리킥도 파울 지점에서 시작한다 (예전엔 공이 키커 발밑으로 텔레포트) */
        var iox = ball.x, ioy = ball.y;
        taker.x = iox; taker.y = ioy - dir * 0.5;
        separate();
        kickPass(taker, opt, 'progressive', { x: iox, y: ioy });
        markLaunch(sp, iox, ioy);
        bubble(taker, '↔ 간접 프리킥', '#bfe8ff', 1.2);
        say('간접 프리킥 — ' + U.josa(short(taker.name), '이/가') + ' ' + short(opt.name) + '에게 내줍니다.', 'normal');
      } else if (opt) { giveBall(opt); }
      return;
    }

    ball.exempt = false;
    /* v82 ⑥ — 세트피스 대형을 킥 순간에 정확히 않힌다: 코너·박스 앞 프리킥 모두
       공격수·장신 CB가 박스 안 자기 자리에 서 있고, 수비수는 골문 앞을 지킨다. */
    if (V82.on && (sp.type === 'corner' || sp.type === 'fk')) { v82SnapSetpiece(sp.type); }

    if (sp.type === 'corner') {
      /* v49b — 킥 순간 박스가 휑하면 안 된다: 세트피스 슬롯에 선수를 정확히 정렬한다. */
      if (!V82.on || !V82.spSnap) { v49SnapCornerBox(); }
      launchContest(sp, side);
      return;
    } else if (sp.type === 'fk' && sp.plan === 'cross' && V98.on && V98.fkOn) {
      /* v98 ② — 먼 거리 프리킥: 박스 안 니어/파포스트로 띄우는 크로스(헤더·세컨볼 경합).
         코너와 같은 경합 엔진을 쓰되 타입은 fk 로 남겨 계측·중계가 프리킥임을 안다. */
      if (V98.on && V98.fkOn) { v98t.fkCross[side] += 1; }
      if (!V82.on || !V82.spSnap) { v49SnapCornerBox(); }
      launchContest(sp, side);
      return;
    } else if (sp.type === 'fk' && sp.plan === 'short' && V98.on && V98.fkOn) {
      /* v98 ② — 자기 진영 깊숙: 크로스 대신 가장 안전한 동료에게 짧게 재개한다. */
      if (V98.on && V98.fkOn) { v98t.fkShort[side] += 1; }
      var rq = null, rv3 = -1e9, ri3, qq3, dd3, op3;
      for (ri3 = 0; ri3 < players.length; ri3++) {
        qq3 = players[ri3];
        if (qq3.side !== side || qq3.off || qq3 === taker || isGK(qq3)) { continue; }
        dd3 = Math.hypot(qq3.x - ball.x, qq3.y - ball.y);
        if (dd3 > 26) { continue; }
        op3 = nearestOpponent(qq3, 18).dist;
        if (op3 - dd3 * 0.35 > rv3) { rv3 = op3 - dd3 * 0.35; rq = qq3; }
      }
      if (rq && taker) {
        taker.x = ball.x; taker.y = ball.y - dir * 0.5;
        separate();
        kickPass(taker, rq, 'short', { x: ball.x, y: ball.y });
        markLaunch(sp, ball.x, ball.y);
        bubble(taker, '↔ 짧은 재개', '#bfe8ff', 1.2);
        say('프리킥 — ' + U.josa(short(taker.name), '이/가') + ' ' + short(rq.name) + '에게 짧게 내주고 경기를 이어갑니다.', 'normal');
      } else if (rq) { giveBall(rq); }
      else { giveBall(taker || nearestToBall(side, 999)); }
      return;
    } else if (sp.type === 'pk') {
      var pkPlan = sp.pkPlan || null;
      if (pkPlan) {
        /* v92 — 직접 차기: 플레이어의 조준·파워로 정해진 코스/판정을 그대로 쓴다 */
        tx = pkPlan.tx;
        ty = gy;
        xg = pkPlan.xg;
        dur = pkPlan.dur;
        pkH = pkPlan.h;
        pkOn = !!pkPlan.onTarget;
        pkGoal = !!pkPlan.goal;
        pkPost = !!pkPlan.post;
        pkDive = pkPlan.keepDir;
        by = taker || scorer;
        if (pkPlan.keepRead) {
          var pkGkR = goalkeeper(side === 'home' ? 'away' : 'home');
          if (pkGkR) { v61t.pkCut[pkGkR.side] += 1; }
        }
        v92t.direct += 1;
        if (pkPlan.goal) { v92t.goal += 1; } else if (pkPlan.saved) { v92t.save += 1; } else { v92t.miss += 1; }
        v92t.last = { gx: pkPlan.gx, gy: pkPlan.gy, power: pkPlan.power, xg: pkPlan.xg,
          goal: !!pkPlan.goal, saved: !!pkPlan.saved, post: !!pkPlan.post, min: minute() };
        say(pkPlan.say, pkPlan.goal ? 'goal' : (pkPlan.saved ? 'shot' : 'miss'));
        bubble(by, pkPlan.goal ? '🎯 구석!' : (pkPlan.saved ? '🧤 선방!' : '😱 아깝다!'),
          pkPlan.goal ? '#ffe98a' : '#9fe8ff', 1.3);
      } else {
        tx = clamp(50 + range(-4, 4), 42, 58);
        ty = gy;
        xg = 0.74;
        /* v61 — PK 수호신: 상대 키퍼가 방향을 읽으면 성공률이 크게 떨어진다 */
        var pkGk = goalkeeper(side === 'home' ? 'away' : 'home');
        if (pkGk) {
          var pkpb = pbOf(pkGk);
          if (pkpb.gkPk > 0) {
            xg *= (1 - clamp(pkpb.gkPk, 0, 0.5));
            v61t.pkCut[pkGk.side] += 1;
            bubbleUnique(pkGk, '🥅 읽었다!', '#9fe8ff', 1.2);
          }
        }
        dur = 0.62;
        by = taker || scorer;
        say('⚽ 키커가 달려들어 찹니다!', 'shot');
        v92t.auto += 1;
      }
    } else {
      var direct = (sp.plan === 'direct' || sp.plan === 'cross') ? sp.plan === 'direct' : dist < 30;
      if (V98.on && V98.fkOn && sp.type === 'fk' && direct) { v98t.fkDirect[side] += 1; }
      /* v40 — 직접 프리킥은 키커의 fk·t·s 를 실제 확률로 반영한다.
         (v39까지는 fk/260 = 0.13~0.15 로 거의 차이가 없었다) */
      var fkQ = spQuality(taker, 'fk');
      var fkSet = (taker && taker.player && taker.player.set && typeof taker.player.set.fk === 'number') ? taker.player.set.fk : 5;
      var fkT = (taker && taker.player && typeof taker.player.t === 'number') ? taker.player.t : 5;
      var fkS = (taker && taker.player && typeof taker.player.s === 'number') ? taker.player.s : 5;
      xg = (direct ? (0.085 + fkSet * 0.009 + fkT * 0.005 + fkS * 0.002) : 0.09) * qualityK(side);
      /* v42 — 프리킥 스페셜리스트 · 감독 [세트피스 설계] */
      if (direct && taker) {
        xg += pbOf(taker).fk;
        if (side === 'home') { xg += (v42cfg.mgrSetpiece || 0); }
      }
      /* v61 — PK 수호신: 직접 프리킥도 읽는다(폭을 줄여 PK보다 약하게) */
      if (direct) {
        var fkGk = goalkeeper(side === 'home' ? 'away' : 'home');
        if (fkGk) {
          var fkGpb = pbOf(fkGk);
          if (fkGpb.gkPk > 0) { xg *= (1 - clamp(fkGpb.gkPk * 0.6, 0, 0.35)); }
        }
      }
      tx = direct ? clamp(50 + range(-7, 7), 38, 62) : clamp(50 + range(-6, 6), 36, 64);
      ty = direct ? gy : gy - dir * 10;
      dur = direct ? 0.7 : 1.0;
      by = taker || scorer;
      if (direct) {
        v40t.setFk[side] += 1;
        v40t.lastFkXg[side] = Math.round(xg * 1000) / 1000;
        v40t.spQ[side] += Math.round(fkQ * 100) / 100; v40t.spQ.n += 1;
      }
      bubble(taker || scorer, direct ? '🔥 직접 슛!' : '🎯 세트피스 크로스!', '#ffb066', 1.3);
      if (side === 'home' && buffOf('setpiece') > 0) { xg += V45.spXg; }
      say(direct ? '프리킥 — 직접 골문을 노립니다!' : '프리킥 크로스가 박스로 올라갑니다!', 'shot');
      if (direct && Math.abs(fkQ) > 0.35) {
        sayExp(fkQ > 0 ? '이 각도면 ' + (taker ? short(taker.name) : '키커') + ' 직접 노릴 만합니다. 발이 좋습니다.'
          : '거리는 괜찮은데 키커의 발이 아쉽습니다. 박스로 올리는 편이 나을 수 있습니다.');
      }
    }

    speed = clamp(Math.hypot(tx - ball.x, ty - ball.y) / dur, 16, 140);
    var originX = ball.x, originY = ball.y;
    ball.x = originX; ball.y = originY;
    if (by) { by.x = originX; by.y = originY + dir * 0.6; }
    if (by) { separate(); }      /* v16 — 키커를 공 위치로 순간이동시킨 뒤 인접 선수와 겹치지 않게 */
    /* v62 ① — PK는 가장 결정적인 순간: 키커의 발이 닿는 순간 0.55초 완급 조절 */
    if (sp.type === 'pk') { v62t.suppress = 0; v62Slowmo('pk', 0.55, 0.33); }
    markLaunch(sp, originX, originY);
    kickBall(by, tx, ty, speed, 'shot', null, 1);
    ball.dur = dur;
    var onT = 0.55 + (side === 'home' ? mfx('jump') * 0.01 : 0) - (side === 'away' ? mfx('def') * 0.006 : 0);
    /* v40 — 프리킥·코너 키커의 발이 좋으면 유효타율이 올라간다 (PK 는 고정) */
    onT += spQuality(by, sp.type === 'corner' ? 'ck' : 'fk') * 0.10;
    if (sp.type === 'pk') { onT = 0.90; }
    /* v98 — 프리킥·코너 슛도 v97c와 같은 규칙으로 판정한다: 골문 안(onTarget)으로 가지 않은 공은
       골이 아니다. 예전엔 onTarget 과 isGoal 을 따로 추첨해, 새로 늘어난 직접 프리킥에서
       '골대 밖 골'이 1건 생겼다. 추첨 순서·횟수는 그대로 두고 판정만 AND 로 묶는다. */
    var spOn = (pkOn != null ? !!pkOn : chance(clamp(onT, 0.2, 0.94)));
    var spGoal = (pkGoal != null ? !!pkGoal : chance(clamp(xg, 0.02, 0.8)));
    ball.shot = {
      by: by, xg: xg,
      onTarget: spOn,
      isGoal: (pkGoal != null ? spGoal : (spOn && !(pkOn != null ? pkPost : false) && spGoal)),
      long: dist > 26, tx: tx, gy: gy, ox: originX, oy: originY, pk: sp.type === 'pk',
      post: (pkOn != null ? !!pkPost : false),
      h: (pkH != null ? pkH : null)
    };
    if (sp.type === 'pk') {
      var gkPk = goalkeeper(side === 'home' ? 'away' : 'home');
      if (gkPk) { gkPk.diveT = 0.7; gkPk.diveDir = (pkDive != null ? pkDive : ((tx - gkPk.x) >= 0 ? 1 : -1)); }
      if (by) { setPose(by, 'kick', 0.42); }
    }
    countShot(side, xg);
    if (side === 'home') { charge(1.2); }
  }

  /* ─────────────────────────  리셋  ─────────────────────────
     v25 ③ — 킥오프 세리머니: 양 팀이 자기 진영에 정확히 자리 잡고(KICK-OFF 포메이션),
     0.9~1.1초 동안 휘슬·파동 링·배너를 보여 준 뒤, 센터 서클 키커가 실제 첫 패스를
     하며 경기가 출발한다. 멈춰 서서 어중간하게 시작하는 프레임을 없했다. */
  function kickoffPositions(kickSide) {
    var i, p, home, j, minB, maxB, line, kk;
    /* v96c — 킥오프에서도 '내 포메이션 그대로' (호진님: "첫 시작시 내 포메이션대로 시작 안함")
       v96b까지는 자기 진영으로 clamp 만 해서 3-3-1-3W 의 CM·AM·LWF·ST 가 전부 하프라인
       한 줄(y=61.2/69.8)에 붙어 3-7-0 처럼 보였다. 이제는 팀 대형 전체를 자기 진영 안으로
       **압축**한다 — 가장 앞선 선수가 킬오프 라인에 서고, 가장 깊은 선수(수비)는 제자리.
       줄 간격·좌우 폭의 비율이 그대로 남아 킥오프 순간에도 3-3-1-3 · 4-4-2 대형이 읽힌다. */
    var lineOf = { home: MID_Y + 1.2 * PITCH_K, away: MID_Y - 1.2 * PITCH_K };
    /* 킬오프 팀/수비 팀의 최전방 라인 — 수비 팀은 센터 서클(반지름 9.15m = 13.46월드) 밖 */
    var defLine = { home: MID_Y + 14.6, away: MID_Y - 14.6 };
    var range = { home: null, away: null };
    for (j = 0; j < 2; j++) {
      var sd = j ? 'away' : 'home';
      minB = Infinity; maxB = -Infinity;
      for (i = 0; i < players.length; i++) {
        p = players[i];
        if (p.off || p.side !== sd || isGK(p)) { continue; }
        if (p.baseY < minB) { minB = p.baseY; }
        if (p.baseY > maxB) { maxB = p.baseY; }
      }
      range[sd] = { min: minB, max: maxB };
    }
    for (i = 0; i < players.length; i++) {
      p = players[i];
      if (p.off) { continue; }
      home = p.side === 'home';
      line = (p.side === kickSide ? lineOf : defLine)[p.side];
      var rr = range[p.side];
      if (isGK(p) || !rr || !isFinite(rr.min) || !isFinite(rr.max) || rr.max - rr.min < 0.5) {
        /* GK · 측정 불가 — 자기 진영 안으로만 밀어 넣는다 */
        p.y = home ? clamp(p.baseY, MID_Y - 2.4, WORLD_H - 3) : clamp(p.baseY, 3, MID_Y + 2.4);
      } else if (home) {
        /* home — 자기 골문이 y=WORLD_H. 가장 깊은 아웃필드(rr.max)는 그대로, 최전방은 line */
        kk = clamp((rr.max - line) / (rr.max - rr.min), 0.05, 1);
        p.y = clamp(rr.max - (rr.max - p.baseY) * kk, 3, WORLD_H - 3);
      } else {
        /* away — 자기 골문이 y=0. 미러링이라 가장 깊은 아웃필드(rr.min)는 그대로, 최전방은 line */
        kk = clamp((line - rr.min) / (rr.max - rr.min), 0.05, 1);
        p.y = clamp(rr.min + (p.baseY - rr.min) * kk, 3, WORLD_H - 3);
      }
      p.x = clamp(p.baseX, 4, WORLD_W - 4);
      p.tx = p.x; p.ty = p.y;
      p.vx = 0; p.vy = 0; p.moving = false; p.speed = 0; p.frame = 0;
      p.stun = 0; p.diveT = 0; p.bubble = null; p.throughRun = null;
      p.mark = null; p.dribbleT = 0; p.setPos = null; p.pose = null; p.poseT = 0; p.v62lift = null;
      p.popT = 0; p.kind = isGK(p) ? 'gk' : 'keep';
    }
    /* 수비 팀은 센터 서클(반지름 9.15m) 밖으로 물러난다 */
    for (i = 0; i < players.length; i++) {
      p = players[i];
      if (p.off || p.side === kickSide) { continue; }
      if (p.side === 'home') { p.y = Math.max(p.y, MID_Y + 14.6); }
      else { p.y = Math.min(p.y, MID_Y - 14.6); }
      p.tx = p.x; p.ty = p.y;
    }
    /* 키커 두 명 — 공 바로 뒤와 그 옆. 화면상 자기 골문 쪽이 뒤가 된다. */
    var list = [], dir = goalDir(kickSide);
    for (i = 0; i < players.length; i++) {
      p = players[i];
      if (p.off || p.side !== kickSide || isGK(p)) { continue; }
      list.push(p);
    }
    list.sort(function (a, b) {
      var wa = (isFwdGroup(a) ? 2 : (isMidGroup(a) ? 1 : 0));
      var wb = (isFwdGroup(b) ? 2 : (isMidGroup(b) ? 1 : 0));
      if (wb !== wa) { return wb - wa; }
      return Math.hypot(a.x - 50, a.y - MID_Y) - Math.hypot(b.x - 50, b.y - MID_Y);
    });
    var k1 = list[0] || null, k2 = list[1] || null;
    if (k1) {
      k1.x = 50; k1.y = MID_Y - dir * 0.9;
      k1.tx = k1.x; k1.ty = k1.y;
      k1.facing = 1;
    }
    if (k2) {
      k2.x = 46.5; k2.y = MID_Y - dir * 3.4;
      k2.tx = k2.x; k2.ty = k2.y;
    }
    return { k1: k1, k2: k2 };
  }

  function kickoffSetup(kickSide, label, sub, dur) {
    var pair = kickoffPositions(kickSide);
    ball.x = 50; ball.y = WORLD_H / 2; ball.vx = 0; ball.vy = 0; ball.z = 0; ball.vz = 0;
    ball.carrier = null; ball.from = null; ball.receiver = null;
    ball.kind = 'idle'; ball.shot = null; ball.trail = [];
    ball.net = null; ball.entryH = null;             /* v84 — 골망 속 공 상태 해제 */
    ball.offside = null; ball.exempt = true;
    ball.px = ball.x; ball.py = ball.y; ball.pz = 0;
    play.phase = 'kickoff';
    play.stage = 'build'; play.stageT = 0;
    play.atkSide = kickSide;
    play.counterT = 0; play.recoverT = 0; play.passLine = null; play.setpiece = null;
    kick = {
      side: kickSide, t: 0, t0: dur || 1.0, label: label || '킥오프', sub: sub || '',
      k1: pair.k1, k2: pair.k2, acc: 0, rings: 0
    };
    v25t.kickoff++;
    setSit('kickoff', label + ' · ' + teamShort(kickSide), true);
    banner(label, sub, 'kick');
    bannerT = 1.5;
    SND.whistle(0.9);
    spawnPart({ kind: 'wave', x: 50, y: MID_Y, t0: 0.75, size: 8, color: '#c8f169', a0: 0.8, flat: 0.42 });
    spawnPart({ kind: 'wave', x: 50, y: MID_Y, t0: 0.95, size: 13, color: '#eaffd0', a0: 0.5, flat: 0.42 });
  }

  /* 세리머니 동안 매 프레임 — 링이 퍼지고, 끝나면 실제 첫 패스로 경기를 연다 */
  function kickoffTick(dt) {
    if (!kick) { return; }
    kick.t += dt;
    kick.acc += dt;
    if (kick.acc >= 0.28) {
      kick.acc = 0;
      kick.rings++;
      spawnPart({ kind: 'wave', x: 50, y: MID_Y, t0: 0.7, size: 7, color: '#c8f169', a0: 0.55, flat: 0.42 });
    }
    if (bannerT > 0) { bannerT -= dt; if (bannerT <= 0) { bannerT = 0; clearBanner(); } }
    if (kick.t >= kick.t0) { kickoffRelease(); }
  }

  function kickoffRelease() {
    var k = kick, i, p, starter = null, mate = null, bestD = 999, dir;
    if (!k) { return; }
    kick = null;
    if (play.phase === 'kickoff') { play.phase = 'play'; }   /* v91 — 골 세리머니 중이면 덮어쓰지 않는다 */
    v25t.kickoffPass++;
    starter = k.k1;
    if (!starter || starter.off) {
      for (i = 0; i < players.length; i++) {
        p = players[i];
        if (p.side === k.side && !p.off && !isGK(p)) { starter = p; break; }
      }
    }
    if (!starter) { return; }
    dir = goalDir(k.side);
    /* 첫 패스 상대 — 자기 골문 쪽(뒤)으로 내주는 짧은 패스. 없으면 옆 동료. */
    for (i = 0; i < players.length; i++) {
      p = players[i];
      if (p === starter || p.off || p.side !== k.side || isGK(p)) { continue; }
      var back = (p.y - starter.y) * -dir;       /* 뒤쪽일수록 + */
      var dd = Math.hypot(p.x - starter.x, p.y - starter.y) + (back > 0 ? 0 : 6);
      if (dd < bestD) { bestD = dd; mate = p; }
    }
    giveBall(starter);
    ball.exempt = true;
    setPose(starter, 'pass', 0.3);
    fxKickSwing(starter, 0.7, '#eaffd0');
    if (mate) {
      kickPass(starter, mate, 'short');
      say('🎙 ' + U.josa(short(starter.name), '이/가') + ' 킥오프 패스로 경기를 엽니다!', 'big');
    } else {
      bubble(starter, '경기 시작!', '#eaffd0', 1.2);
    }
    SND.whistle();
    if (play.phase === 'kickoff') { play.phase = 'play'; }
  }

  function resetKickoff(side, opts) {
    opts = opts || {};
    kickoffSetup(side, opts.label || '킥오프', opts.sub || '', opts.dur || 1.0);
    M.phase = 'play';
    goalStage = null;
    cel = null;
    netFx.t = 0;
    resetCamera();
  }

  /* ─────────────────────────  메인 루프  ───────────────────────── */
  /* ═════════════ v100 — BGM 클라이맥스 레이어 ═════════════
     후반 80분 이후, 또는 74분 이후 1점 차 접전이면 'climax'
     (16분 하이햇·클랩·브라스 옥타브 겹칩니다). 하프타임·종료 뒤에는 시계가 돌아가며 자동으로 꺼진다. */
  var bgmHot = false;
  function bgmClimaxTick() {
    if (!DS.Bgm || !DS.Bgm.setIntensity) { return; }
    var mn = minute(), diff = Math.abs((M.homeScore || 0) - (M.awayScore || 0));
    var late = !!M.running && (mn >= 80 || (mn >= 74 && diff <= 1));
    if (late !== bgmHot) {
      bgmHot = late;
      try { DS.Bgm.setIntensity(late ? 'climax' : 'normal'); } catch (eB) { /* 무시 */ }
    }
  }

  function loop(t) {
    if (!M.running) { return; }
    if (!lastT) { lastT = t; }
    var realDt = Math.min(0.05, (t - lastT) / 1000);
    lastT = t;
    if (artGateOn) {
      artGateT += realDt;
      if (headLeft <= 0 || artGateT > 9) {
        artGateOn = false;
        M.paused = false;
        acc = 0;
        say('선수단 입장 완료! 양 팀 22명이 피치에 섰습니다.', 'big');
      }
    }
    if (!M.paused) {
      /* v30 — 골 임팩트(골망 출렁·슬로모션) 뒤에 GOAL 컷인을 띄운다. 실제 시간으로 깎는다. */
      if (goalCutinPend > 0) {
        goalCutinPend -= realDt;
        if (goalCutinPend <= 0) {
          goalCutinPend = 0;
          if (goalCutinWho) { goalCutin(goalCutinWho); goalCutinWho = null; }
        }
      }
      /* v30 — 슬로우 모션은 실시간으로 깍는다(배속과 무관하게 0.42초) */
      if (slowmo.t > 0) { slowmo.t -= realDt; if (slowmo.t < 0) { slowmo.t = 0; } }
      /* v91 — 골 팝업·비네트·폭죽·임팩트 정지·2단 쉐이크 예약 — 모두 실제 시간으로 흐른다 */
      if (goalPop.t > 0) { goalPop.t -= realDt; if (goalPop.t < 0) { goalPop.t = 0; } }
      if (goalVig.t > 0) { goalVig.t -= realDt; if (goalVig.t < 0) { goalVig.t = 0; } }
      /* v105 — 배속 미니 초상화 컷인은 실제 시간 0.8초만 흐른다 */
      if (goalMini.t0 > 0) { goalMini.t += realDt; if (goalMini.t >= goalMini.t0) { goalMini.t0 = 0; goalMini.t = 0; } }
      if (goalFreeze > 0) { goalFreeze -= realDt; if (goalFreeze < 0) { goalFreeze = 0; } }
      /* v91 — GOAL!! 팝업(0.86초)이 끝난 뒤 웹툰 컷인 카드를 띄운다 */
      if (goalCardPend > 0) {
        goalCardPend -= realDt;
        if (goalCardPend <= 0) {
          goalCardPend = 0;
          if (goalCardArgs) {
            webtoonCutin(goalCardArgs.kind, goalCardArgs.sub, { name: goalCardArgs.name, force: true });
            goalCardArgs = null;
          }
        }
      }
      if (goalShakeQ.length) {
        for (var qsh = goalShakeQ.length - 1; qsh >= 0; qsh--) {
          goalShakeQ[qsh].t -= realDt;
          if (goalShakeQ[qsh].t <= 0) {
            kickCam(goalShakeQ[qsh].mag, goalShakeQ[qsh].dur, true);
            goalShakeQ.splice(qsh, 1);
          }
        }
      }
      updateGoalFire(realDt);
      /* v62 — 완급·컷인 쿨다운은 실제 시간으로 깎아 배속과 무관하게 유지한다 */
      if (v62t.slowCool > 0) { v62t.slowCool -= realDt; if (v62t.slowCool < 0) { v62t.slowCool = 0; } }
      if (v62t.wcutCool > 0) { v62t.wcutCool -= realDt; if (v62t.wcutCool < 0) { v62t.wcutCool = 0; } }
      if (cutinHold > 0) {
        /* v26c ② — 기술/골 컷인 정지. 배속(×1/×2/×3)과 무관하게 실제 시간으로만 깎고,
           이 동안 step()은 한 번도 돌지 않아 경기 시계·선수 이동·손패 쿨다운이 모두 멈춘다.
           ×3 배속에서 1.7초 컷인이 0.57초 만에 끝나 뒤에서 경기 시간이 흘러가던 버그 수정. */
        cutinHold -= realDt;
        if (cutinHold <= 0) { cutinHold = 0; hideCutin(); }
        acc = 0;
        renderAlpha = 1;
      } else if (goalFreeze > 0) {
        /* v91 — 골 임팩트 0.05~0.075초 정지: 화면이 '퍽' 멈칫했다가 슬로모션으로 이어진다 */
        acc = 0;
        renderAlpha = 1;
      } else {
        /* v62 — 완급 조절: 슬로우 중에는 배속 영향을 1/6만 남긴다(쿨다운 6초).
           ×3 배속에서도 실효 시간배율이 0.46배까지 떨어져 잠깐 멈칫하는 게 보인다. */
        var spdNow = M.speed;
        if (slowmo.t > 0) { spdNow = v62EffK(M.speed, slowmo.k); }
        var dt = realDt * spdNow;
        acc += dt;
        var stepDt = 1 / 60, guard = 0;
        while (acc >= stepDt && guard < 14) { step(stepDt); acc -= stepDt; guard++; }
        /* v21 ③ — 다음 스텝까지 남은 시간 비율로 렌더 좌표를 보간한다.
           60Hz 시뮬레이션을 120Hz 화면에 그려도 끊기지 않는다. */
        renderAlpha = clamp(acc / stepDt, 0, 1);
      }
    } else {
      renderAlpha = 1;
    }
    v21t.frames++;
    /* v33 QA — 대량 경기 검증(밸런스 측정)에서만 그림을 건넌다. 일반 플레이에는 영향 없음. */
    if (!qaTurbo) { draw(); }
    if (M.running) { rafId = requestAnimationFrame(loop); }
  }

  /* ═════════════ v99 ① — 공 보유자 데드락 안전장치 ═════════════
     · 대상: 오픈 플레이에서 공 보유자(또는 루즈볼)가 같은 자리에 2.6초 이상 멈춰 있는 상태.
     · 발동하지 않는 상태: 하프타임·일시정지(step 자체가 돌지 않음) · 킥오프 세리머니(kick) ·
       컷인(cutinHold) · 골 세리머니/세트피스(위에서 early return) · PK 직접 차기(PK.on).
     · 탈출 순서: ① 골키퍼면 전방 클리어 ② 앞선 동료가 있으면 전진 패스
       ③ 아니면 전진 드리블 ④ 같은 자리에서 또 막히면(3번째) 골문 방향 클리어. */
  var STUCK_LIMIT = 2.6;          /* 초 — 공·보유자가 이만큼 머물면 탈출 */
  var STUCK_MOVE = 2.4;           /* 월드 단위 — 기준점에서 이만큼 벗어나면 '정상 이동'으로 보고 리셋 */

  function stuckReset(owner) {
    stuckGuard.t = 0;
    stuckGuard.owner = owner || null;
    stuckGuard.ax = ball.x; stuckGuard.ay = ball.y;
  }

  function stuckLogPush(entry) {
    if (stuckGuard.log.length >= 40) { stuckGuard.log.shift(); }
    stuckGuard.log.push(entry);
  }

  function stuckTick(dt) {
    var c = ball.carrier, moved;
    if (stuckGuard.off) { return; }
    /* 시간 끌기(wasteT)·드라이브 중은 '일부러 버티는' 정상 상태라 건드리지 않는다 */
    if (c && (c.wasteT > 0 || c.driveT > 0)) { stuckReset(c); return; }
    if (play.phase !== 'play') { stuckReset(c); return; }
    moved = Math.hypot(ball.x - stuckGuard.ax, ball.y - stuckGuard.ay);
    if (c !== stuckGuard.owner || moved > STUCK_MOVE) {
      stuckGuard.strikes = 0;          /* 정상적으로 움직였으니 탈출 단계도 초기화 */
      stuckReset(c); return;
    }
    stuckGuard.t += dt;
    if (stuckGuard.t < STUCK_LIMIT) { return; }
    stuckGuard.strikes += 1;
    stuckGuard.fired += 1;
    stuckLogPush({ t: Math.round(simTime * 10) / 10, min: minute(),
      kind: c ? 'carrier' : 'loose', side: c ? c.side : null, name: c ? c.name : null,
      x: Math.round(ball.x), y: Math.round(ball.y), strikes: stuckGuard.strikes });
    try {
      if (global.console && global.console.warn) {
        global.console.warn('[v99] 데드락 탈출 #' + stuckGuard.fired + ' — ' +
          (c ? c.name : '루즈볼') + ' ' + Math.round(ball.x) + ',' + Math.round(ball.y));
      }
    } catch (eSL) { /* 로그는 선택 */ }
    forceStuckEscape(c);
    stuckReset(ball.carrier);
  }

  function forceStuckEscape(c) {
    var gd, mate, i, q, d;
    if (!c) {
      /* 루즈볼 정체 — 가장 가까운 선수에게 실제로 굴려 준다(누가 잡든 경기는 이어진다).
         2번째부터는 그 선수가 바로 잡는다 — 같은 자리에서 계속 멈춰 있는 상태를 풀어야 한다. */
      var nearP = null, nearD = 1e9, pi2, pq, pd2;
      for (pi2 = 0; pi2 < players.length; pi2++) {
        pq = players[pi2];
        if (pq.off) { continue; }
        pd2 = Math.hypot(pq.x - ball.x, pq.y - ball.y);
        if (pd2 < nearD) { nearD = pd2; nearP = pq; }
      }
      ball.kind = 'idle'; ball.aim = null; ball.receiver = null; ball.from = null;
      ball.z = 0; ball.vz = 0; ball.flight = 0;
      ball.shot = null;
      play.looseT = 0.2;
      if (nearP && stuckGuard.strikes >= 2) {
        ball.x = nearP.x; ball.y = nearP.y; ball.vx = 0; ball.vy = 0;
        giveBall(nearP);
        bubbleUnique(nearP, '⚡ 루즈볼 회수', '#c8f169', 1.0);
        return;
      }
      if (nearP) {
        var bx = nearP.x - ball.x, by = nearP.y - ball.y, bl = Math.hypot(bx, by) || 1;
        var sp2 = Math.min(14, Math.max(7, bl * 1.6));
        ball.vx = bx / bl * sp2; ball.vy = by / bl * sp2;
        bubbleUnique(nearP, '⚡ 루즈볼 탈출', '#9fd8ff', 0.9);
      } else {
        ball.vx = 6; ball.vy = 0;
      }
      return;
    }
    gd = goalDir(c.side);
    if (isGK(c) || stuckGuard.strikes >= 3) {
      /* 골키퍼 정지 · 같은 자리에서 3번째 → 골문 방향으로 길게 걷어낸다 */
      kickBall(c, clamp(c.x + range(-26, 26), 8, 92),
        clamp(c.y + gd * range(38, 60), 6, WORLD_H - 6), c.side === 'home' ? 58 : 54, 'pass', null, 1);
      bubbleUnique(c, '🥾 정지 탈출 · 클리어링', '#ffd98a', 1.1);
      return;
    }
    /* ② 전진 패스 — 앞선 동료가 있으면 한 번에 넘긴다 */
    mate = forwardTarget(c);
    if (mate && kickPass(c, mate, 'longkick')) {
      bubbleUnique(c, '⚡ 정지 탈출 · 전진 패스', '#9fd8ff', 1.1);
      actionTimer = 0.14;
      return;
    }
    /* ③ 두 번째까지는 전진 드리블 — 골문 방향으로 목표를 새로 잡아 준다 */
    c.dribbleX = clamp(c.x + range(-4, 4), 7, WORLD_W - 7);
    c.dribbleY = clamp(c.y + gd * range(10, 16) * PITCH_K, 6, WORLD_H - 6);
    c.dribbleT = 0.9;
    c.kind = 'dribble';
    c.driveT = 0;
    actionTimer = 0.12;
    bubbleUnique(c, '⚡ 정지 탈출 · 전진 드리블', '#c8f169', 1.1);
  }

  function step(dt) {
    if (M.phase === 'ended') { return; }
    simFrame++;
    v21t.steps++;
    /* v100 — BGM 클라이맥스 레이어(후반 80분 이후 · 막판 1점차 접전) 자동 토글.
       렌더 루프가 아니라 step 에서 봐서 QA 하네스의 qaStep·qaSim 에서도 같은 규칙이 먹는다. */
    if ((simFrame & 15) === 0) { bgmClimaxTick(); }
    /* v30 — 세리머니 → 킥오프 암전 전환 타이머 (모든 단계에서 실제 시간으로 진행) */
    if (fadeFx.t > 0) { fadeFx.t -= dt; if (fadeFx.t < 0) { fadeFx.t = 0; } }
    /* v21 ③ — 이번 스텝 전 좌표를 남겨 렌더에서 보간한다 */
    var pi;
    for (pi = 0; pi < players.length; pi++) { players[pi].px = players[pi].x; players[pi].py = players[pi].y; }
    ball.px = ball.x; ball.py = ball.y; ball.pz = ball.z;

    /* v25 ③ — 킥오프 세리머니: 이 동안은 경기 시계도 선수도 멈춰 있다.
       휘슬과 함께 키커가 첫 패스를 하면 그때 경기가 열린다. */
    if (kick) {
      kickoffTick(dt);
      updateParts(dt);
      updateDecals(dt);
      crowdTick(dt);
      updateCamera(dt);
      if (hudDirty) { hudDirty = false; pushHud(); }
      return;
    }

    /* v26c ② — 컷인 중에는 step 자체를 진행하지 않는다(차감은 loop()가 realDt로 담당). */
    if (cutinHold > 0) { return; }

    var i;
    for (i = 0; i < hand.length; i++) { if (hand[i].readyAt > 0) { hand[i].readyAt -= dt; hudDirty = true; } }
    for (var k in buffs) {
      if (buffs.hasOwnProperty(k) && buffs[k] > 0) {
        buffs[k] -= dt;
        if (buffs[k] <= 0) { buffs[k] = 0; hudDirty = true; }
      }
    }
    /* v25c (B3) — 모멘텀 수급 완화: 시간당 0.42 → 0.34, 패스당 0.5 → 0.4(약 20%).
       후반에 100/100이 계속 차 있어 카드 선택이 무의미해지던 문제를 줄인다. */
    momentum = clamp(momentum + dt * 0.34, 0, 100);
    if (autoCards) {
      autoT -= dt;
      if (autoT <= 0) { autoT = 8; tryAutoCard(); }
    }
    play.runT -= dt;
    if (play.runT <= 0) {
      var shp = shapeOf(play.atkSide);
      play.runT = shp.runMin + Math.random() * (shp.runMax - shp.runMin);
      /* v82 ① — 템포: 파이널 서드에서는 침투를 더 자주 보낸다 */
      if (V82.on) { play.runT /= v82RunK(play.atkSide); }
      /* v45 — 공격 카드가 켜진 동안에는 침투를 더 자주, 한 명 더 보낸다 (라인 뒤 공간이 실제로 열린다) */
      var atkBufOn = (play.atkSide === 'home' && (buffOf('atk') > 0 || buffOf('through') > 0 || buffOf('false9') > 0 || buffOf('target') > 0));
      if (atkBufOn) { play.runT *= 0.55; }
      assignRuns(shp.runs + (atkBufOn ? 1 : 0) +
        (V69.on && v69Counter.t > 0 && v69Counter.side === play.atkSide ? 1 : 0));
    }
    if (play.counterT > 0) { play.counterT -= dt; }
    if (play.recoverT > 0) { play.recoverT -= dt; }
    /* v82 ⑤ — 세컨볼 쇄도 창 */
    if (play.rebSurgeT > 0) { play.rebSurgeT -= dt; if (play.rebSurgeT < 0) { play.rebSurgeT = 0; } }
    if (play.markT > 0) { play.markT -= dt; }
    /* v19 — 전환 창 · 원투 유효시간 */
    if (trans.t > 0) {
      trans.t -= dt;
      if (trans.t <= 0) { trans.side = null; trans.kind = null; trans.t = 0; }
    }
    if (v69Counter.t > 0) { v69Counter.t -= dt; if (v69Counter.t <= 0) { v69Counter.side = null; } }
    if (oneTwo) {
      oneTwo.t -= dt;
      if (oneTwo.t <= 0) { oneTwo = null; }
    }
    if (play.passLine) {
      play.passLine.t -= dt;
      if (play.passLine.t <= 0) { play.passLine = null; }
    }
    /* v96 — 방향 마커/리시브 링/킥 아크/패스 줄기 수명 */
    v96Step(dt);
    /* v49 ③ — 원투 연계 궤적(점선) 수명 */
    if (play.oneTwoLine) {
      play.oneTwoLine.t -= dt;
      if (play.oneTwoLine.t <= 0) { play.oneTwoLine = null; }
    }
    for (i = ripples.length - 1; i >= 0; i--) {
      ripples[i].t += dt;
      if (ripples[i].t >= ripples[i].t0) { ripples.splice(i, 1); }
    }
    /* v25 ② — 파티클·데칼 수명 */
    updateParts(dt);
    updateDecals(dt);
    tickSit(dt);
    /* v25 — 땀방울 (피로 40% 이하) · 스턴 별 */
    for (i = 0; i < players.length; i++) {
      var ps = players[i];
      if (ps.off) { continue; }
      if (ps.stam <= 40) {
        ps.sweatT = (ps.sweatT || 0) + dt;
        if (ps.sweatT > 0.85) {
          ps.sweatT = 0;
          spawnPart({
            kind: 'sweat', x: ps.x + (ps.facing > 0 ? 0.5 : -0.5), y: ps.y, z: 1.4,
            vx: (ps.moving ? ps.vx * 0.03 : 0) + range(-0.5, 0.5), vy: range(-0.7, 0.7), vz: -0.3,
            g: 12, drag: 1.4, t0: 0.5, size: 0.9, color: 'rgba(150,224,255,0.95)', a0: 0.85, front: true
          });
        }
      }
    }
    /* v25 — 압박 트리거의 2연속 압박 (카드 설명대로 두 번은 확실히 붙는다) */
    if (pressChain.n > 0) {
      pressChain.t -= dt;
      if (pressChain.t <= 0) { firePressChain(); }
    }
    if (shake.t > 0) { shake.t -= dt; if (shake.t < 0) { shake.t = 0; shake.rot = 0; } }
    if (flash.t > 0) { flash.t -= dt; if (flash.t < 0) { flash.t = 0; } }
    if (touchFx.t > 0) { touchFx.t -= dt; if (touchFx.t < 0) { touchFx.t = 0; } }
    if (tacCallFx.t > 0) { tacCallFx.t -= dt; if (tacCallFx.t < 0) { tacCallFx.t = 0; } }
    /* v29 ③ — 전술 상성 재판단(상대 감독 포스처 변경·하프타임 포함) · 피드백 칏 수명 */
    if (matchupFx.t > 0) { matchupFx.t -= dt; if (matchupFx.t < 0) { matchupFx.t = 0; } }
    matchupEvalT -= dt;
    if (matchupEvalT <= 0) { matchupEvalT = 7; try { evalMatchup(false); } catch (eMU2) { /* noop */ } }
    if (netFx.t > 0) { netFx.t -= dt; if (netFx.t < 0) { netFx.t = 0; } }
    if (flagShow.t > 0) { flagShow.t -= dt; if (flagShow.t < 0) { flagShow.t = 0; } }
    if (bannerT > 0) { bannerT -= dt; if (bannerT <= 0) { bannerT = 0; clearBanner(); } }
    for (i = 0; i < players.length; i++) {
      var pp = players[i];
      if (pp.popT > 0) { pp.popT -= dt; if (pp.popT < 0) { pp.popT = 0; } }
      if (pp.bubble) { pp.bubble.t -= dt; if (pp.bubble.t <= 0) { pp.bubble = null; } }
      if (pp.skillT > 0) { pp.skillT -= dt; }
      if (pp.glow > 0) { pp.glow -= dt; }
      if (pp.diveT > 0) {
        pp.diveT -= dt;
        /* v95 — GK 다이빙이 실제로 잔디를 밀치며 날아간다: 발밑 먼지·잔디가 줄줄이 튄다 */
        if (V95.on && pp.diveT > 0.06) {
          pp._diveDustT = (pp._diveDustT || 0) - dt;
          if (pp._diveDustT <= 0) {
            pp._diveDustT = 0.07;
            fxDust(pp, 1, 0.85);
            if (Math.random() < 0.5) { fxSparks(pp.x, pp.y, 1, '#dff6ff', 4, 0.3); }
            v95t.dust += 1;
          }
        }
      }
      if (pp.poseT > 0) { pp.poseT -= dt; if (pp.poseT <= 0) { pp.pose = null; } }
      if (pp.v62lift) { pp.v62lift.t -= dt; if (pp.v62lift.t <= 0) { pp.v62lift = null; } }
      if (pp.dribbleT > 0) { pp.dribbleT -= dt; }
      if (pp.throughRun) { pp.throughRun.t -= dt; if (pp.throughRun.t <= 0) { pp.throughRun = null; } }
      if (pp.supportT > 0) { pp.supportT -= dt; }
      if (pp.runT > 0) { pp.runT -= dt; }
      /* v49 — 스위퍼 키퍼·시간 끌기·오버래핑·키퍼 복귀 타이머 */
      if (pp.sweepT > 0) { pp.sweepT -= dt; }
      if (pp.wasteT > 0) { pp.wasteT -= dt; }
      if (pp.overlapT > 0) { pp.overlapT -= dt; }
      if (pp.recoverT > 0) { pp.recoverT -= dt; }
    }

    /* 골 세리머니 (v27 — 리플레이 없이 끝나면 바로 킥오프) */
    if (play.phase === 'goal') {
      play.timer -= dt;
      updateNetBall(dt);              /* v84 — 골망 속 공(공이 그물에 꽂히고 떨어진다) */
      updateTargets(dt);
      if (goalStage === 'celebrate' && cel) { applyCelebration(dt); }
      for (i = 0; i < players.length; i++) { movePlayer(players[i], dt); }
      /* v95 — 세리머니 동안은 밀어내기(separate)를 쉰다. 서로 달려든 동료가 득점자를
         계속 밀어내 코너로 밀려가면 '모이는 장면'이 사라진다(허들이 허용되는 순간). */
      if (goalStage !== 'celebrate') { separate(); }
      crowdTick(dt);
      updateCamera(dt);
      if (goalStage === 'celebrate') {
        goalT -= dt;
        if (goalT <= 0) { finishCelebration(); }
      }
      return;
    }

    /* v17 — 해설(2인 중계) 대기열 */
    if (cmtQ.length) {
      cmtT -= dt;
      if (cmtT <= 0) { cmtT = 1.05; var ce = cmtQ.shift(); say(ce.text, ce.kind, 'exp'); }
    }
    crowdTick(dt);
    /* v47 — 힌트 바 14초 카운트다운 */
    if (tipTimer > 0) { tipTimer -= dt; if (tipTimer <= 0) { hideTipBar(); } }
    /* v106 — 비서(한하늘) 돌발 제보: 후반 55~75분 경기당 1회 · 12초 뒤 자동 소멸 */
    if (halftimeDone) { v106SecTick(dt); }

    simTime += dt;
    M.clock = Math.min(90, simTime / PER_MIN);

    /* v15 — 45분·90분에 그 하프에 쌓인 지연 시간으로 추가시간 결정 (45+1′~5′ · 90+2′~6′) */
    if (!addedDecided.first && simTime >= 45 * PER_MIN) {
      addedDecided.first = true;
      addedTime.first = clamp(Math.round(deadTime / (PER_MIN * 4)), 1, 3);
      if (v15) { v15.added[0] = addedTime.first; }
      say('📋 전반 추가시간 ' + addedTime.first + '분!', 'tactic');
    }
    if (halftimeDone && !addedDecided.second && simTime >= 90 * PER_MIN) {
      addedDecided.second = true;
      addedTime.second = clamp(Math.round(deadTime / (PER_MIN * 4)), 2, 4);
      if (v15) { v15.added[1] = addedTime.second; }
      say('📋 후반 추가시간 ' + addedTime.second + '분!', 'tactic');
    }
    if (Math.floor(simTime * 2) % 2 === 0) { updateScoreboard(); }
    /* v19 ② — AI 감독 포스처 재판단 (55/70/80분) */
    aiPostureTick();
    /* v47 — 후반 68분, 초보 감독 승부처 전술 팁 1회(경기당 최대 2회 중 두 번째) */
    if (halftimeDone && cfg && cfg.tips !== false && !v47.late && minute() >= 68) {
      var v47t = M.tipFor('late');
      if (v47t) { showTipBar(v47t); }
    }
    /* v19 ④ — 평균 포지션 샘플링 (오픈 플레이 0.3초 간격) */
    posT -= dt;
    if (posT <= 0) {
      posT = 0.3;
      if (play.phase === 'play' && ball.carrier) { samplePositions(); }
    }

    if (!halftimeDone && simTime >= (45 + addedTime.first) * PER_MIN && !v96dHoldEnd()) {
      halftimeDone = true;
      M.paused = true;
      M.halftime = true;
      clearGoalShow();                 /* v97c — 전반 종료 직전 골의 GOAL 카드·팝업을 후반으로 끌고 가지 않는다 */
      for (var hi = 0; hi < players.length; hi++) {
        players[hi].stam = clamp(players[hi].stam + 11, 3, 100);
      }
      hudDirty = true;
      say('전반 종료! ' + M.homeScore + ' : ' + M.awayScore, 'big');
      say('선수들이 물을 들이킵니다. 하프타임에 교체를 준비하세요.', 'normal');
      SND.whistle('long');
      /* v26 — 하프타임: BGM 톤을 살짝 낮춘다(후반 시작에 원래대로) */
      try { if (DS.Bgm) { DS.Bgm.setHalf(true); } } catch (eH) { /* 무시 */ }
      sayExp('전반 슈팅 ' + (goalStats.homeShots + goalStats.awayShots) + '개, 점유율은 ' +
        Math.round(possession.home / (possession.home + possession.away) * 100) + '대 ' +
        (100 - Math.round(possession.home / (possession.home + possession.away) * 100)) +
        '입니다. 후반에는 ' + (goalStats.homeShots < goalStats.awayShots ? '슈팅 숫자를 끌어올려야 합니다.' : '이 흐름을 유지하면 됩니다.'));
      if (cfg.onHalftime) { cfg.onHalftime(); }
      return;
    }
    /* v96d ⑤ — 날아가는 슛·골 세리머니·공격 마무리 전에는 끝내지 않는다(극장골 합산) */
    if (halftimeDone && simTime >= (90 + addedTime.second) * PER_MIN && !v96dHoldEnd()) { endMatch(); return; }

    /* 오프사이드 트랩 — v18 ③: 일자 하이 라인이 유지되는 동안에는 상대가 라인을 넘는 순간을
       실제로 잡아낸다 (v17은 라인이 1프레임 만에 풀려 이 판정도 거의 걸리지 않았다) */
    if (buffOf('offside') > 0 && ball.carrier && ball.carrier.side === 'away') {
      v18t.trapLive += 1;
      if (progressOf('away', ball.carrier.y) > 0.35) { v18t.trapZone += 1; }
      if (progressOf('away', ball.carrier.y) > 0.35 && chance(dt * 0.9)) {
        var att = ball.carrier;
        bubble(att, '🚩 오프사이드!', '#9fd8ff', 1.6);
        say('🚩 오프사이드 선언! 수비 라인의 트랩이 통했습니다.', 'tackle');
        var fk = goalkeeper('home') || nearestToBall('home');
        ball.carrier = null;
        ball.kind = 'idle';
        ball.vx = 0; ball.vy = 0;
        ball.x = att.x; ball.y = att.y;
        if (fk) { giveBall(fk); }
        setSit('fk', '오프사이드 트랩 성공', true);
        v18t.trapCaught += 1;          /* v18 ③ 계측: 일자 하이 라인이 실제로 잡아낸 횟수 */
        /* v25c (M3) — 트랩이 잡아낸 것도 상대 오프사이드로 집계해 계측·결과가 어긋나지 않게 */
        if (v15) { v15.offside.away += 1; }
        return;
      }
    }

    /* 세트피스 대기 */
    if (play.phase === 'setpiece') {
      var sp = play.setpiece;
      updateTargets(dt);
      for (i = 0; i < players.length; i++) { movePlayer(players[i], dt); }
      separate();
      updateCamera(dt);
      crowdTick(dt);
      if (sp) {
        sp.t -= dt;
        /* v92 — 직접 차기 무대가 떠 있는 동안은 세트피스 시계를 세워 둔다 */
        if (sp.t <= 0 && !PK.on) { executeSetpiece(sp); }
        /* v99 ① — 세트피스 시계가 다 지났는데도 차지 않는 상태(행동 불능)면 한 번 더 밀어 준다.
           PK 직접 차기(PK.on)는 사용자 입력을 기다리는 정상 대기라 건드리지 않는다. */
        else if (sp.t <= -1.2 && !PK.on) {
          stuckGuard.spFired += 1;
          if (stuckGuard.spLog.length < 20) {
            stuckGuard.spLog.push({ t: Math.round(simTime * 10) / 10, min: minute(), type: sp.type, side: sp.side });
          }
          executeSetpiece(sp);
        }
      } else { play.phase = 'play'; }
      lastHud += dt;
      if (hudDirty || lastHud > 0.5) { lastHud = 0; pushHud(); }
      return;
    }

    if (play.phase === 'kickoff') {
      play.phase = 'play';
    }

    /* v99 ① — 공 보유자 데드락 감시(오픈 플레이). 하프타임·일시정지·세리머니·컷인은 위에서 빠졌다. */
    stuckTick(dt);

    /* 안전장치: 공이 경기장 밖으로 크게 벗어나면 루즈볼로 회수 (공이 무한히 날아가는 정지 방지) */
    if (ball.x < -10 || ball.x > WORLD_W + 10 || ball.y < -10 || ball.y > WORLD_H + 10) {
      ball.x = clamp(ball.x, 6, WORLD_W - 6);
      ball.y = clamp(ball.y, 6, WORLD_H - 6);
      ball.kind = 'idle';
      ball.vx = 0; ball.vy = 0;
      ball.flight = 0;
      ball.shot = null;
      play.looseT = 1.2;
    }

    updateStage(dt);
    updateTargets(dt);
    for (i = 0; i < players.length; i++) { movePlayer(players[i], dt); }
    separate();
    v75SealLines();                 /* v75 — 수비수가 GK 뒤로 내려가지 않게 물리 보정 */
    v75Collect();                   /* v75 — 수비수↔GK 전후 질서 계측 */
    v81Collect();                   /* v81 — 수비 블록 복귀·3줄 압축 계측 */
    v82Collect();                   /* v82 — 템포 단계·앵커 거리 계측 */
    v52Watch();                     /* v52 — 밀집도 계측(화면 px 기준) */
    v67Watch();                     /* v67 — 수비라인 깊이·팀별 뭉침·최소 간격 */
    v69Watch();                     /* v69 — 평균 좌표·삼각 지원 계측 */
    v69NumTick(dt);                 /* v69 — 수적 열세 점유·인원 계측 */
    if (v69t.qaRed && !v69t.qaRed.done && minute() >= v69t.qaRed.min) {
      /* QA 전용 — 정해진 분에 퇴장을 강제해 10 vs 11을 같은 시드로 A/B 한다 */
      v69t.qaRed.done = true;
      var rq = null, ri;
      for (ri = 0; ri < players.length; ri++) {
        if (players[ri].side === v69t.qaRed.side && !players[ri].off && !isGK(players[ri])) { rq = players[ri]; break; }
      }
      if (rq) { redCard(rq, 'QA 퇴장 테스트'); }
    }
    /* v71 — 수비 박스 인원 계측(프레임 누적): 공이 박스에 들어올 때 CB들이 실제로 박스 안에 있는가 */
    (function () {
      var bh = 0, ba = 0, qi, qq;
      for (qi = 0; qi < players.length; qi++) {
        qq = players[qi];
        if (qq.off || isGK(qq)) { continue; }
        if (qq.side === 'home' && Math.abs(qq.y - ownGoalY('home')) < V54.boxD) { bh += 1; }
        else if (qq.side === 'away' && Math.abs(qq.y - ownGoalY('away')) < V54.boxD) { ba += 1; }
      }
      if (bh >= 2) { v71t.boxFrames.home += 1; }
      if (ba >= 2) { v71t.boxFrames.away += 1; }
    })();
    updateBall(dt);
    /* v50 — 공 회전(스핀) 누적 + 프레임당 이동 계측(텔레포트 검사) */
    advanceBallSpin(dt);
    v71Record(dt);
    v50Watch(ball.px, ball.py);
    tickLanes();
    /* v49 — 세컨드볼 쇄도 · 스위퍼 키퍼 경합 · 시간 끌기 판단 */
    v49Tick(dt);
    updateCamera(dt);

    fillerTimer -= dt;
    if (fillerTimer <= 0) {
      fillerTimer = 7 + Math.random() * 6;
      if (ball.carrier && chance(0.55)) {
        say(pick([
          '중원에서 치열한 공방전이 이어집니다.',
          '양 팀 모두 물러서지 않습니다.',
          U.josa(short(ball.carrier.name), '이/가') + ' 공을 지키고 있습니다.',
          '패스 한 번, 패스 한 번 — 호흡이 좋습니다.',
          '벤치에서도 목소리가 커집니다!',
          '관중들이 박자를 맞춥니다. 둥둥둥!'
        ]), 'normal');
      } else if (!ball.carrier && chance(0.4)) {
        say('공이 공중에 뜹니다! 모두 머리를 향해 달려갑니다!', 'normal');
      }
      /* v17 — 캐스터·해설 티키타카: 잠잠한 시간에도 해설위원이 전술을 읽어 준다 */
      if (chance(0.5) && !cmtQ.length) { sayExp(pick(EXP_GEN)); }
    }

    lastHud += dt;
    if (hudDirty || lastHud > 0.5) { lastHud = 0; pushHud(); }
  }

  function updateStage(dt) {
    var c = ball.carrier;
    if (!c) { return; }
    var prog = progressOf(c.side, c.y);
    var sideLane = (c.x < 22 || c.x > 78);
    var st;
    if (prog < 0.34) { st = 'build'; }
    else if (prog < 0.62) { st = 'mid'; }
    else if (sideLane && prog < 0.87) { st = 'wide'; }
    else { st = 'final'; }
    if (st !== play.stage) { play.stage = st; play.stageT = 0; }
    play.stageT += dt;

    /* v21 ② — 자기 진영 정체 타이머: 공을 가진 팀이 우리 진영(진행도 42% 미만)에서만
       돌리면 시간이 쌓인다. 앞으로 나가면 빨리 줄어든다. */
    if (play.phase === 'play' && c) {
      if (prog < 0.42) {
        if (ownHalfSide === c.side) { ownHalfT += dt; }
        else { ownHalfSide = c.side; ownHalfT = dt; }
        if (ownHalfT > 7 && Math.floor(ownHalfT) % 3 === 0) { v21t.stallWarn++; }
      } else {
        ownHalfT = Math.max(0, ownHalfT - dt * 1.8);
        if (ownHalfT <= 0) { ownHalfSide = null; }
      }
    } else if (play.phase !== 'play') {
      ownHalfT = Math.max(0, ownHalfT - dt * 3);
      if (ownHalfT <= 0) { ownHalfSide = null; }
    }

    if (play.phase !== 'play') { return; }
    if (play.counterT > 0) {
      setSit(play.counterSide === 'home' ? 'counterAtk' : 'counterDef');
    } else if (buffOf('press') > 0 && c.side === 'away') {
      setSit('press');
    } else {
      setSit(st);
    }
  }

  /* ── v50 — 공 회전(스핀) · 프레임당 이동 계측 ──
     drawMatchBall 은 좌표에서 유도하던 무늬 각도를 버리고 실제 회전각(ball.rot)을 쓴다.
     회전각은 이동 속도와 커브(bend)로 누적되므로 땅을 굴러가고 공중을 도는 느낌이 산다. */
  function advanceBallSpin(dt) {
    var sp = Math.hypot(ball.vx || 0, ball.vy || 0);
    if (sp < 0.05) { return; }
    var d = (ball.vx || 0) * 0.72 + (ball.vy || 0) * 0.30;
    var inc = clamp(d * dt * V50.spinK + (ball.bend || 0) * dt * 0.5, -0.55, 0.55);
    ball.rot = ((ball.rot || 0) + inc) % TAU;
    if (ball.rot < 0) { ball.rot += TAU; }
    v50t.spinT += dt;
    if (sp > v50t.spinMax) { v50t.spinMax = sp; }
  }

  /* v50 — 인플레이에서 공이 한 프레임에 3.5 유닛 넘게 '물리만으로' 튀는 횟수를 센다.
     킥·세트피스·골 리셋·리바운드 재배치처럼 코드가 일부러 옮기는 프레임은 v50ScriptedMove 로
     표시해 jumpScripted 로 따로 센다(검증: jump === 0). */
  function v50Watch(px, py) {
    if (px == null || py == null) { return; }
    var d = Math.hypot(ball.x - px, ball.y - py);
    v50t.frames += 1;
    var scripted = (ball.v50skip != null && simFrame - ball.v50skip === 0);
    if (d > v50t.maxD) {
      v50t.maxD = d;
      v50t.maxAt = { min: minute(), kind: ball.kind, phase: play.phase, scripted: scripted };
    }
    if (scripted) { if (d > 3.5) { v50t.jumpScripted += 1; } return; }
    if (play.phase !== 'play') { return; }
    if (d > 3.5) {
      v50t.jump += 1;
      if (v50t.jumps.length < 30) {
        v50t.jumps.push({
          min: minute(), kind: ball.kind, phase: play.phase,
          trapT: ball.carrier ? Math.round((ball.carrier.trapT || 0) * 1000) / 1000 : null,
          gkT: gkDiag(),
          carrier: ball.carrier ? (ball.carrier.side + '/' + ball.carrier.name) : null,
          d: Math.round(d * 100) / 100,
          from: [Math.round(px * 10) / 10, Math.round(py * 10) / 10],
          to: [Math.round(ball.x * 10) / 10, Math.round(ball.y * 10) / 10]
        });
      }
    }
  }

  function updateBall(dt) {
    var c = ball.carrier, i, q, d;
    if (c) {
      possession[c.side] += dt;
      /* ── v73 — 톡-롤-따라잡기 드리블 ──
         v72까지는 공을 '발 앞 고정 좌표(txb,tyb)'에 스프링(exD*6.4)으로 매달아 끌고 갔다.
         공이 발에 차여 굴러가는 게 아니라 투명한 막대기에 매달린 채 선수와 같은 속도로
         미끄러졌다. v73은 자석을 끊는다: 톡(임펄스) → 자유 굴림(잔디 마찰) → 따라잡으면 또 톡. */
      var gd = goalDir(c.side), mv, dirX = 0, dirY = gd, ahead, sway, txb, tyb;
      mv = Math.hypot(c.vx || 0, c.vy || 0);
      if (c.moving && mv > 1.2) { dirX = c.vx / mv; dirY = c.vy / mv; }
      /* v72 — 발끝에 닿는 거리: 이동 2.5(+최대 0.65) · 정지 1.8 · 옆 0.95
         (트래핑 합류 목표로만 쓴다 — 일반 드리블은 이제 목표를 따라가지 않는다) */
      ahead = c.moving ? (2.5 + Math.min(0.65, (c.gaitV || 0) * 0.045)) : 1.8;
      txb = c.x + dirX * ahead + (50 - c.x) * 0.008;
      tyb = c.y + dirY * ahead;
      if (c.moving) {
        sway = Math.sin(c.gait || 0) * 0.16;
        txb += -dirY * sway; tyb += dirX * sway;
      } else {
        txb += -dirY * 0.95; tyb += dirX * 0.95;
      }
      /* v71 — 첫 터치: 받은 공이 곧바로 멈추지 않고 진행 방향으로 반 박자 흘러간다 */
      if (ball.touchT > 0) {
        ball.touchT = Math.max(0, ball.touchT - dt);
        var tk = clamp(ball.touchT / 0.30, 0, 1);
        txb += (ball.touchVX || 0) * 0.055 * tk;
        tyb += (ball.touchVY || 0) * 0.055 * tk;
      }
      /* v50 ③ — 방향을 틀 때 공이 몸 뒤에서 직선으로 뚫고 오지 않게, 뒤에 있으면
         옆으로 살짝 비켜 도는 목표를 쓴다(트래핑 경로 전용). */
      var rbx = ball.x - c.x, rby = ball.y - c.y;
      var backDot = rbx * dirX + rby * dirY;
      if (backDot < -0.15) {
        var perpX = -dirY, perpY = dirX;
        var sideS = (rbx * perpX + rby * perpY) >= 0 ? 1 : -1;
        var detour = Math.min(1, -backDot / 1.7);
        txb += perpX * sideS * 0.55 * detour;
        tyb += perpY * sideS * 0.55 * detour;
      }
      /* v50 ① — 쿠션 트래핑: 받은 직후 0.16초 동안 감속하며 발 앞 목표로 합류. */
      if (c.trapT > 0) {
        c.trapT = Math.max(0, c.trapT - dt);
        var tu = 1 - c.trapT / (c.trapT0 || 0.16);
        var te = tu * tu * (3 - 2 * tu);            /* v71 — smoothstep: 시작·끝이 둘 다 부드럽다 */
        var ntx = ball.trapX0 + (txb - ball.trapX0) * te;
        var nty = ball.trapY0 + (tyb - ball.trapY0) * te;
        /* 감속 합류도 한 프레임 이동 상한은 같다(달리는 선수를 따라가다 튀지 않게) */
        var tdx = ntx - ball.x, tdy = nty - ball.y, tl = Math.hypot(tdx, tdy);
        /* v83 — 트래핑 창이 짧아진 만큼 첫 접촉에서 발 앞으로 붙는 속도를 조금 올린다(1.05 → 1.5/프레임). */
        var cap = c.trapT0 <= 0.2 ? 1.5 : 1.05;
        if (tl > cap) { ntx = ball.x + tdx * cap / tl; nty = ball.y + tdy * cap / tl; }
        ball.vx = (ntx - ball.x) / Math.max(0.001, dt);
        ball.vy = (nty - ball.y) / Math.max(0.001, dt);
        ball.x = ntx; ball.y = nty;
        ball.tapT = 0;                               /* 트래핑이 끝나면 첫 톡이 바로 나간다 */
        /* v73 — 트래핑이 끝난 첫 터치: 받은 공을 그대로 두지 않고 진행 방향으로 밀어놓는다.
           (이게 없으면 받은 공이 2.5유닛 앞에 멈춰 서서 사거리 밖에 머문다) */
        if (c.trapT <= 0 && c.moving && mv > 1.2) { v73Tap(dirX, dirY, mv); }
      } else if (c.moving) {
        /* ── v73 ① 이동 중: 톡 → 자유 굴림 → 따라잡으면 또 톡 ──
           자석(스프링) 없음. 선수가 공을 차면 공은 선수보다 빠르게 튀어나가 살짝 뜨고,
           중력으로 떨어져 잔디에 튄 뒤 마찰로 느려진다. 선수가 따라가 거리가 좁혀지면 다음 톡. */
        var pvx = c.vx || 0, pvy = c.vy || 0, pspeed = Math.hypot(pvx, pvy);
        var relX = ball.x - c.x, relY = ball.y - c.y;
        var bd = Math.hypot(relX, relY);
        var dotAhead = relX * dirX + relY * dirY;      /* 진행 방향으로 공이 얼마나 앞에 있나 */
        if (ball.tapT > 0) { ball.tapT = Math.max(0, ball.tapT - dt); }
        var coolDone = ball.tapT <= 0;                 /* 다음 터치 쿨다운 끝 */
        var tooClose = dotAhead < V73.tapCloseDot;     /* 따라잡아 발끝에 붙었다 */
        var offLine = dotAhead < V73.tapLooseDot;      /* 옆·뒤로 흘렀다 */
        var grounded = ball.z < 0.45;                  /* 공중에 뜬 공은 발이 닿지 않는다 */
        var reachOk = (bd <= V73.tapReach) || (offLine && bd <= V73.tapReachSide);
        if (pspeed > 0.8 && reachOk && grounded && (coolDone || tooClose || offLine)) {
          v73Tap(dirX, dirY, pspeed);
        } else {
          /* 터치 사이 — 아무도 잡아당기지 않는다. 지면이면 잔디 마찰, 공중이면 공기 저항만. */
          var fDamp = Math.exp(-(ball.z > 0.02 ? V73.airK : V73.grassK) * dt);
          ball.vx *= fDamp; ball.vy *= fDamp;
        }
        /* 이탈 방지 — 태클·급선회로 3.8유닛 넘게 벌어지면 발 방향 속도를 보태 회수한다.
           위치를 옮기는 게 아니라 속도만 더하므로 순간이동은 없다. */
        if (bd > V73.leash) {
          var fx = c.x + dirX * 1.8, fy = c.y + dirY * 1.8;
          var rvx = fx - ball.x, rvy = fy - ball.y, rl = Math.hypot(rvx, rvy) || 0.001;
          var gain = clamp((bd - V73.leash) / 1.4, 0, 1);
          var recS = Math.max(pspeed * 1.1, 8);
          var kL = (1 - Math.exp(-9 * dt)) * gain;
          ball.vx += ((rvx / rl) * recS - ball.vx) * kL;
          ball.vy += ((rvy / rl) * recS - ball.vy) * kL;
        }
        var mvx = ball.vx * dt, mvy = ball.vy * dt;
        var mvl = Math.hypot(mvx, mvy);
        if (mvl > 1.15) { mvx *= 1.15 / mvl; mvy *= 1.15 / mvl; }
        ball.x += mvx;
        ball.y += mvy;
      } else {
        /* ── v73 ② 정지: 잔디 마찰로 발 앞(1.6)·옆(0.85) 근처에서 부드럽게 감속해 멈춘다 ── */
        var hx = c.x + dirX * V73.idleAhead - dirY * V73.idleSide;
        var hy = c.y + dirY * V73.idleAhead + dirX * V73.idleSide;
        var hdx = hx - ball.x, hdy = hy - ball.y, hd = Math.hypot(hdx, hdy);
        ball.tapT = 0;
        var iDamp = Math.exp(-V73.grassK * dt);
        ball.vx *= iDamp; ball.vy *= iDamp;
        if (Math.hypot(ball.vx, ball.vy) < 1.0 && hd > 0.05) {
          /* 거의 멈춘 공만 발밑으로 살짝 굴린다(발등으로 굴리는 느낌) */
          var wantS = Math.min(1.5, hd * 1.6);
          var kI = 1 - Math.exp(-4.0 * dt);
          ball.vx += ((hdx / hd) * wantS - ball.vx) * kI;
          ball.vy += ((hdy / hd) * wantS - ball.vy) * kI;
        }
        ball.x += ball.vx * dt; ball.y += ball.vy * dt;
        if (hd < 0.18 && Math.hypot(ball.vx, ball.vy) < 0.30) { ball.vx = 0; ball.vy = 0; }
      }
      /* v50 — 드리블 중 공의 실제 이동 속도(스핀·연출용) */
      ball.vx = (ball.x - ball.px) / Math.max(0.001, dt);
      ball.vy = (ball.y - ball.py) / Math.max(0.001, dt);
      /* v73 — 수직 바운스: 톡 칠 때 뜬 공이 중력(26)으로 떨어져 잔디 반발(0.32)로 튄다.
         v72까지의 고정 bob 대신 실제 낙하·반발이라 공이 잔디 위에서 살아 움직인다. */
      if (ball.vz !== 0 || ball.z > 0) {
        ball.z += ball.vz * dt;
        ball.vz -= V73.grav * dt;
        if (ball.z <= 0) {
          ball.z = 0;
          if (ball.vz < -1.4) { ball.vz = -ball.vz * V73.bounce; }
          else { ball.vz = 0; }
        }
      }
      /* v73 QA — 이 프레임의 공-선수 거리(파형 검증용) */
      v73t.d = Math.hypot(ball.x - c.x, ball.y - c.y);
      if (v73t.d > v73t.maxD) { v73t.maxD = v73t.d; }
      if (v73t.d < v73t.minD) { v73t.minD = v73t.d; }
      v73t.tapT = ball.tapT || 0; v73t.z = ball.z;
      if (v73t.trace.length < v73t.cap) {
        v73t.trace.push({ t: Math.round(simTime * 1000) / 1000, d: Math.round(v73t.d * 100) / 100,
          tapT: Math.round((ball.tapT || 0) * 1000) / 1000, z: Math.round(ball.z * 100) / 100,
          bv: Math.round(Math.hypot(ball.vx, ball.vy) * 10) / 10, mv: c.moving ? 1 : 0,
          pv: Math.round(Math.hypot(c.vx || 0, c.vy || 0) * 10) / 10 });
      }
      ball.flight = 0;
      ball.trail = [];
      var near = nearestOpponentPx(c, tacklePx());
      if (near.player) { tryTackle(near.player, c, dt); }
      actionTimer -= dt;
      if (c.driveT > 0) { c.driveT -= dt; }
      if (actionTimer <= 0 && ball.carrier === c) {
        /* v48 — 치고 들어가는 드라이브는 도중에 다른 선택으로 끊기지 않게 한 박자 묵는다 */
        if (c.driveT > 0) { actionTimer = 0.10; return; }
        actionTimer = 0.36 + Math.random() * 0.22;
        /* v82 ① — 템포 3단계: 빌드업은 느리게(볼 돌리기), 파이널 서드는 빠르게(원터치·연계) */
        if (V82.on) {
          actionTimer *= v82DecK(c.side);
          var vz82 = v82ZoneOf(c.side);
          v82t.dec[vz82] += 1;
        }
        decide();
      }
      return;
    }

    var prevX = ball.x, prevY = ball.y;
    /* ── v33 — 공 궤적(지면 물리) ──
       v32는 등속으로 미끄러지다 목표 지점에서 뚝 멈추고, 이전 킥의 bend가 남아
       땅볼 패스까지 휘었다. 이제 궤적은 출발점(bx0,by0)에서 목표(aim)까지의
       파라미터 진행으로 계산하고, 땅볼 패스만 등감속(처음 빠르게 → 도착할 때 0)한다. */
    var flying = (ball.kind === 'pass' || ball.kind === 'shot' || ball.kind === 'contest');
    if (flying && ball.aim && ball.dur > 0.02) {
      ball.flight += dt;
      var u = clamp(ball.flight / ball.dur, 0, 1);
      /* v50 ② — 땅볼 패스는 도착할 때까지 탄력이 살아 있고(끝 속도 > 0),
         슈팅은 초반 임팩트가 강하고 공기 저항으로 살짝 감속한다. */
      var prog, dprog;
      if (ball.kind === 'pass') { prog = u * (1.34 - 0.34 * u); dprog = 1.34 - 0.68 * u; }
      else if (ball.kind === 'shot') { prog = u * (1.22 - 0.22 * u); dprog = 1.22 - 0.44 * u; }
      else { prog = u; dprog = 1; }
      /* v84 — 슛의 높이: 조준(골라인 통과 높이 h)까지 완만히 떠오른다.
         땅볼은 거의 눕고, 크로스바를 노린 슛은 실제로 바 높이까지 올라간다. */
      if (ball.kind === 'shot' && ball.shot && ball.shot.h != null) {
        ball.z = ball.shot.h * Math.pow(u, 1.7);
      }
      var sx0 = (ball.bx0 == null ? prevX : ball.bx0), sy0 = (ball.by0 == null ? prevY : ball.by0);
      var ax = ball.aim.x - sx0, ay = ball.aim.y - sy0;
      ball.x = sx0 + ax * prog;
      ball.y = sy0 + ay * prog;
      /* v29 — 곡선 궤적: 직선 진행 위에 sin 곡선의 수직 오프셋 (종점은 aim 유지) */
      if (ball.bend) {
        var blen = Math.max(0.001, Math.hypot(ax, ay));
        var boff = Math.sin(prog * Math.PI) * ball.bend;
        ball.x += (-ay / blen) * boff;
        ball.y += (ax / blen) * boff;
      }
      /* 남은 지면 속도(선수 AI의 리드패스·연출용) — 땅볼 패스는 도착할수록 줄어들되 끝까지 살아 있다 */
      ball.vx = (ax / ball.dur) * dprog;
      ball.vy = (ay / ball.dur) * dprog;
    } else {
      ball.x += ball.vx * dt;
      ball.y += ball.vy * dt;
      /* v33 — 루즈볼 잔디 마찰: 굴러가는 공은 서서히 멈춘다 */
      if (!ball.carrier && ball.kind === 'idle' && (ball.vx || ball.vy)) {
        var damp = Math.exp(-2.1 * dt);
        ball.vx *= damp; ball.vy *= damp;
        if (Math.abs(ball.vx) < 0.5) { ball.vx = 0; }
        if (Math.abs(ball.vy) < 0.5) { ball.vy = 0; }
      }
      ball.flight += dt;
    }
    /* v33 — 띄운 공만 포물선, 땅에 닿을 때 vz = -vz * 0.45로 1~2회 바운드
       v73 — 로프트 패스·크로스는 전용 중력(62)으로 낮고 예리한 탄도를 그리고,
       착지한 뒤에는 기본 중력(150)으로 돌아온다. */
    if (ball.kind === 'shot' && ball.shot && ball.shot.h != null) {
      /* v84 — 슛 높이는 궤적(위)이 정한다. 중력은 여기서 건드리지 않는다. */
      ball.vz = 0;
    } else if (ball.z > 0 || ball.vz > 0) {
      ball.z += ball.vz * dt;
      ball.vz -= ((ball.gz || BALL_G) * dt);
      if (ball.z <= 0) {
        ball.z = 0;
        if (ball.vz < -8 && (ball.bounces || 0) < 2) {
          ball.bounces = (ball.bounces || 0) + 1;
          ball.vz = -ball.vz * 0.45;
          ball.vx *= 0.72; ball.vy *= 0.72;
        } else {
          ball.vz = 0;
        }
        ball.gz = 0;
      }
    }
    if (ball.trail.length === 0) { ball.trail.push({ x: ball.x, y: ball.y, z: ball.z }); }
    else {
      var last = ball.trail[ball.trail.length - 1];
      /* v33 — 잔상 간격을 공 속도에 맞춘다(빠를수록 촘촘하게 → 직선이 점선으로 보인다) */
      var tGap = Math.max(0.55, Math.min(2.2, Math.hypot(ball.vx, ball.vy) * 0.03));
      if (Math.hypot(last.x - ball.x, last.y - ball.y) > tGap) {
        ball.trail.push({ x: ball.x, y: ball.y, z: ball.z });
        if (ball.trail.length > 26) { ball.trail.shift(); }
        else if (ball.trail.length > 2) { ball.trail[ball.trail.length - 2].z = ball.trail[ball.trail.length - 2].z || 0; }
      }
    }

    if (ball.kind === 'contest') {
      /* v19 ③ — 박스로 올라간 로프트 볼이 경합 지점에 도착하면 공중볼 승부를 해소한다 */
      if (ball.flight >= ball.dur) { resolveContest(); return; }
    } else if (ball.kind === 'shot') {
      if (ball.flight >= ball.dur) { resolveShot(); return; }
    } else if (ball.kind === 'pass') {
      /* 패스 차단 */
      for (i = 0; i < players.length; i++) {
        q = players[i];
        if (q.off || (ball.from && q.side === ball.from.side) || q === ball.receiver) { continue; }
        d = Math.hypot(q.x - ball.x, q.y - ball.y);
        /* v86 — 하프라인 롱 골킥은 머리 위로 지나간다. 이 높이 위에서는 발이 닿지 않는다. */
        if (d < 2.5 && !(ball.v86gk && ball.z > V86.airSkipZ)) {
          var pInt = clamp(1.0 * dt * (1 + q.player.stats.def / 110) * V50.intK, 0, 0.45);
          pInt *= duelK(q.side);
          if (buffOf('press') > 0 && q.side === 'home') { pInt *= 1 + V45.pressInt * cardK(q.side); }
          if (buffOf('counter') > 0 && q.side === 'home') { pInt *= 1 + V45.counterInt * cardK(q.side); }
          if (buffOf('tiki') > 0 && ball.from && ball.from.side === 'home') { pInt *= V45.tikiInt; }
          if (q.side === 'home') { pInt *= 1 + mfx('press') * 0.02 + mfx('def') * 0.01; }
          /* v61 — 인터셉트 달인 · 게겐프레싱(차단 확률) */
          (function () {
            var ipb = pbOf(q);
            if (ipb.intc > 0) { pInt *= 1 + ipb.intc; v61t.intcBoost += 1; }
            if (ipb.pressInt > 0 && progressOf(q.side, ball.y) > 0.40) { pInt *= 1 + ipb.pressInt; v61t.intcBoost += 1; }
          })();
          if (ball.from && ball.from.side === 'home') { pInt *= 1 - clamp(mfx('pass') * 0.02, 0, 0.16); }
          /* v98 ③ — 패스·시야: 패서의 패스가 좋으면 길목에서 읽히지 않는다(차단 저항) */
          if (V98.on && V98.subOn && ball.from && ball.from.player) {
            pInt *= 2 - DS.subK(ball.from.player, 'pas', 0.40);
            v98t.sub.pas += 1;
          }
          if (chance(pInt)) {
            stats.interceptions++;
            if (ball.crossKind === 'switch') { noteSwitchDone(null, false); }
            bubble(q, '🛡️ 차단!', '#9fd8ff', 1.2);
            if (q.side === 'home' && buffOf('press') > 0) { tacCall('🛡️ 길목 차단!', '#9fd8ff'); }
            say(U.josa(short(q.name), '이/가') + ' 패스를 읽고 차단합니다!', 'tackle');
            if (q.rt) { q.rt.int += 1; }
            giveBall(q);
            M.phase = 'play';
            return;
          }
        }
      }
      /* 리시버 트래핑 */
      if (ball.receiver && d2(ball.receiver, ball) < 2.6) {
        var rv = ball.receiver, wt = oneTwo;
        var ckRecv = ball.crossKind;
        oneTwo = null;
        /* v53 — 자리 적성: 트래핑·퍼스트터치 실수(볼 흘림). 주 포지션이 아니면 확률이 커진다 */
        if (rv.aptPen && rv.aptPen.spill > 0 && chance(rv.aptPen.spill)) {
          v53t.spill[rv.side] += 1;
          ball.kind = 'idle';
          ball.aim = null; ball.receiver = null; ball.from = null;
          ball.x = rv.x + range(-1.8, 1.8);
          ball.y = rv.y + range(-1.8, 1.8);
          ball.z = 0; ball.vz = 0; ball.flight = 0;
          ball.vx = range(-7, 7); ball.vy = range(-7, 7);
          play.looseT = 0.35;
          bubble(rv, '\ud83d\ude35 볼 흘림!', '#ffd479', 1.2);
          if (rv.side === 'home') { addRating(rv, -0.04); }
          M.phase = 'play';
          return;
        }
        var passer98 = ball.from;
        /* v98 ③ — 패스·시야: 패스가 정확하지 않으면 리시버의 첫 터치가 흘러 세컨볼이 된다.
           (오차가 작은 패스를 받으면 컨트롤 확률이 올라가 실제 '패스 성공률'이 갈린다) */
        if (V98.on && V98.subOn && passer98 && passer98.player && passer98 !== rv &&
            chance(clamp(0.06 - (DS.subK(passer98.player, 'pas', 0.50) - 1) * 1.10, 0.005, 0.16))) {
          v98t.ab.passSpill[passer98.side] += 1;
          ball.kind = 'idle';
          ball.aim = null; ball.receiver = null; ball.from = null;
          ball.x = rv.x + range(-2.0, 2.0);
          ball.y = rv.y + range(-2.0, 2.0);
          ball.z = 0; ball.vz = 0; ball.flight = 0;
          ball.vx = range(-7, 7); ball.vy = range(-7, 7);
          play.looseT = 0.35;
          bubble(rv, '\ud83d\ude35 첫 터치 흘림!', '#ffd479', 1.1);
          M.phase = 'play';
          return;
        }
        giveBall(rv);
        if (rv.rt) { rv.rt.pc += 1; }
        if (passer98 && passer98.rt && passer98 !== rv) { passer98.rt.pc += 1; }
        if (V98.on && V98.subOn && passer98 && passer98.side) {
          v98t.ab.passOk[passer98.side] += 1;
          if (!ckRecv || ckRecv === 'switch') { v98t.ab.pass2Ok[passer98.side] += 1; }
        }
        if (ckRecv === 'switch') { noteSwitchDone(rv, true); }
        else if (ckRecv === 'through') { noteThroughDone(rv); }
        addRating(rv, 0.02);
        M.phase = 'play';
        /* v19 ① — 원투: 벽 역할을 한 선수가 공간으로 빠져나왔으면 곧바로 리턴 패스 */
        if (wt && wt.receiver === rv && ball.carrier === rv) { wallReturn(rv, wt); }
        return;
      }
      /* v18 ④ — 패스는 목표 지점에서 멈춘다.
         v17은 dur+0.25초까지 같은 속도로 더 날아가, 목표가 라인 근처면 최대 16단위를
         넘어가서 그대로 아웃됐다(목표 좌표를 안쪽으로 클램프한 의미가 사라졌음). */
      /* v33 — 공중으로 띄운 패스가 목표 지점에 공중에서 도달하면, 땅에 떨어져 바운드하며
         앞으로 흐르게 둔다(공중에서 순간이동해 멈추지 않는다). */
      if (ball.flight >= ball.dur) {
        if (ball.z > 0.6) {
          ball.kind = 'idle';
          ball.aim = null;
          ball.receiver = null;
          ball.from = null;
          ball.vx *= 0.55; ball.vy *= 0.55;
          play.looseT = 0.4;
          return;
        }
        if (ball.aim) { ball.x = ball.aim.x; ball.y = ball.aim.y; }
        settleBall();
        return;
      }
    }

    if (ball.y < 1 || ball.y > WORLD_H - 1 || ball.x < 1 || ball.x > WORLD_W - 1) {
      if (ball.kind === 'shot' && ball.shot) { resolveShot(); return; }
      /* v18 ④ — 라인을 넘은 정확한 교차점을 먼저 구한다 */
      var cr = crossSpot(prevX, prevY, ball.x, ball.y);
      var ed = cr ? cr.edge : (ball.x < 1 || ball.x > WORLD_W - 1 ? 'x' : (ball.y < 1 ? 'y0' : 'y120'));
      ball.kind = 'idle';
      ball.vx = 0; ball.vy = 0;
      ball.flight = 0;
      outOfPlay(ed, cr);
      return;
    }

    if (!ball.carrier && ball.kind === 'idle') {
      play.looseT += dt;
      /* v50 ① — 루즈볼 회수: 가까이 온 선수가 실제로 잡는다.
         v49까지는 1.1초마다 가장 가까운 선수에게 거리와 무관하게 넘겨 자석처럼 보였다. */
      var pick = null, pickD = ballReach(), qi, qq, qd;
      for (qi = 0; qi < players.length; qi++) {
        qq = players[qi];
        if (qq.off) { continue; }
        qd = pxDist(qq.x, qq.y, ball.x, ball.y);
        if (qd < pickD) { pickD = qd; pick = qq; }
      }
      if (pick) {
        giveBall(pick);
        v50t.loosePick += 1;
        play.looseT = 0;
      }
    }
  }

  /* ─────────────────────────  종료  ───────────────────────── */
  /* v96d ⑤ — 종료 휘슬 보류: 실제 주심처럼 슛이 끝나고 공격이 마무리된 뒤에 끝낸다.
     호진님: "극장골 터졌는디 합산 안되고 끝남" / "축구에서도 한참 공격땐 안끝냄"
     보류 대상 — ① 슛·기둥이_공이 날아가는 중 ② 골 판정·세리머니·컷인 진행 중(끝까지 대기)
                 ③ 코너·프리킥·PK 등 세트피스 진행 중 ④ 상대 진영 공격 3분의 1(공라인 30 이내) 작업 중
                 ⑤ 공이 공라인 30 이내에 있는 오픈 플레이(리바운드·크로스 도착 전)
     안전장치 — 공격·세트피스로 미룬 경우 추가시간 종료 뒤 최대 18초(endHoldMax)만, 이후엔 종료. */
  function v96dHoldEnd() {
    v96dHoldLast = false;
    if (!V96D.on) { return false; }
    if (M.phase === 'ended') { return false; }
    var goalFlow = false, hold = false;
    if (play.phase === 'goal' || goalStage === 'celebrate' || goalCutinPend > 0 || cutinHold > 0 || ball.kind === 'net') {
      goalFlow = true; hold = true;
    }
    if (ball.kind === 'shot') { hold = true; }
    if (play.phase === 'setpiece') {
      /* 세트피스 중에서도 공격 세트피스(코너·프리킥·PK)만 보류 — 스로인·골킥은 그대로 끝낸다 */
      var spT96 = play.setpiece ? play.setpiece.type : '';
      if (spT96 === 'corner' || spT96 === 'fk' || spT96 === 'indirect' || spT96 === 'pk') {
        hold = true; v96dt.endHoldSP += 1;
      }
    }
    if (ball.carrier && progressOf(ball.carrier.side, ball.carrier.y) > V96D.endAtkProg) {
      hold = true; v96dt.endHoldAtk += 1;
    }
    if (play.phase === 'play' && Math.min(ball.y, WORLD_H - ball.y) <= V96D.endBallD) {
      hold = true; v96dt.endHoldBall += 1;
    }
    if (!hold) { v96dEndStart = 0; v96dHoldLast = false; return false; }
    if (!v96dEndStart) { v96dEndStart = simTime; }
    v96dt.endHold += 1;
    if (goalFlow) { v96dt.endHoldGoal += 1; v96dHoldLast = true; return true; }   /* 골 연출은 합산·세리머니까지 끝까지 */
    if (simTime - v96dEndStart <= V96D.endHoldMax) { v96dHoldLast = true; return true; }
    v96dt.endHoldMax += 1;
    v96dEndStart = 0;
    v96dHoldLast = false;
    return false;
  }

  /* ═════════════ v98 ⑦ — 포지션별 평점 ═════════════
     호진님: "평점이 골넣은 애한테만 가. 수비적으로도 패스나 골키퍼도 잘 넣어줘 평등하게"
     골·어시스트 가점(1.05/0.55)은 그대로 두고, 경기 기록(선방·태클·차단·블록·클리어·키패스·
     패스·경합·클린시트)을 포지션 그룹별 무게로 더해 GK·DF·MF 도 7~8점대와 MOM 후보가 되게 한다. */
  function v98RateBonus(pl, conceded, resK) {
    var t = pl.rt || {}, grp = DS.posGroup(pl.pos), det = {}, b = 0, cs = conceded === 0;
    /* v98 ⑦ — 팀 결과 보정(모든 선수 공통·작게): 이긴 경기는 +0.15, 진 경기는 -0.15 */
    det.res = (typeof resK === 'number') ? resK : 0;
    if (grp === 'GK') {
      det.sv = Math.min(0.85, t.sv * 0.12);
      det.cs = cs ? 0.72 : 0;
      det.ga = -0.14 * conceded;
    } else if (grp === 'DF') {
      det.tk = Math.min(1.35, t.tk * 0.150);
      det.int = Math.min(0.60, t.int * 0.110);
      det.blk = Math.min(0.50, t.blk * 0.190);
      det.clr = Math.min(0.40, t.clr * 0.075);
      det.pc = Math.min(0.45, t.pc * 0.013);
      det.dw = Math.min(0.35, t.dw * 0.060);
      det.cs = cs ? 0.90 : 0;
    } else if (grp === 'MF') {
      det.pc = Math.min(1.50, t.pc * 0.150);
      det.kp = Math.min(1.00, t.kp * 0.360);
      det.tk = Math.min(0.50, t.tk * 0.120);
      det.int = Math.min(0.50, t.int * 0.140);
      det.dw = Math.min(0.40, t.dw * 0.075);
    } else {
      det.pc = Math.min(0.16, t.pc * 0.002);
      det.kp = Math.min(0.28, t.kp * 0.080);
      det.dw = Math.min(0.22, t.dw * 0.030);
    }
    for (var k in det) { if (det.hasOwnProperty(k)) { b += det[k]; } }
    return { bonus: clamp(b, -0.60, 1.75), det: det, grp: grp };
  }

  function endMatch() {
    M.phase = 'ended';
    M.running = false;
    M.clock = 90;
    updateScoreboard();
    say('경기 종료! 스코어 ' + M.homeScore + ' : ' + M.awayScore, 'big');
    /* v112 — 종료 휘슬에 붙는 해설위원의 코믹 한 줄(문장만 · 수치·판정은 그대로) */
    try {
      if (DS.V112 && DS.V112.dribble) {
        var drb = DS.V112.dribble(M.homeScore, M.awayScore, goals);
        if (drb) { say(drb, 'normal', 'exp'); }
      }
    } catch (eDrb) { /* 무시 — 중계 문장 하나 때문에 경기 종료가 막히면 안 된다 */ }
    SND.whistle('long');
    SND.cheer(M.homeScore >= M.awayScore ? 0.9 : 0.45, 2.4);
    global.setTimeout(function () { SND.ambientOff(); }, 2600);
    /* v26 — 경기 종료 → 로비 테마로 (휘슬·함성이 먼저 들리게 1.3초 뒤에) */
    SND.matchOn(false);
    try { if (DS.Bgm) { DS.Bgm.setIntensity('normal'); DS.Bgm.play('lobby', 1.35); } } catch (eE) { /* 무시 */ }

    var i;
    var best = null;
    /* v98 ⑦ — 포지션별 기여를 평점에 더한 뒤에 반올림·MOM 을 뽑는다 */
    if (V98.on && V98.rateOn) {
      var byIdP = {}, pi;
      for (pi = 0; pi < players.length; pi++) {
        if (players[pi].side === 'home') { byIdP[players[pi].player.id] = players[pi]; }
      }
      v98t.rate = [];
      for (i = 0; i < ratings.length; i++) {
        var rr0 = ratings[i], pl0 = byIdP[rr0.id];
        if (!pl0) {
          /* 퇴장으로 피치에서 빠진 선수도 평점 목록에는 남긴다(11명 전원 기록) */
          v98t.rate.push({ id: rr0.id, name: rr0.name, pos: rr0.pos, grp: DS.posGroup(rr0.pos),
            base: Math.round(rr0.rating * 100) / 100, bonus: 0,
            final: Math.round(rr0.rating * 10) / 10, n: {}, det: { off: 1 } });
          continue;
        }
        var vk0 = v98RateBonus(pl0, M.awayScore,
          M.homeScore > M.awayScore ? 0.15 : (M.homeScore === M.awayScore ? 0 : -0.15));
        var base0 = Math.round(rr0.rating * 100) / 100;
        rr0.rating = clamp(rr0.rating + vk0.bonus, 3.5, 10);
        v98t.rate.push({ id: rr0.id, name: rr0.name, pos: rr0.pos, grp: vk0.grp,
          base: base0, bonus: Math.round(vk0.bonus * 100) / 100,
          final: Math.round(rr0.rating * 10) / 10,
          n: JSON.parse(JSON.stringify(pl0.rt || {})), det: vk0.det });
      }
    }
    for (i = 0; i < ratings.length; i++) {
      var r = ratings[i];
      r.rating = Math.round(r.rating * 10) / 10;
      if (!r.subbedOut && (!best || r.rating > best.rating)) { best = r; }
    }
    if (best) { best.mvp = true; }

    var homePoss = possPct(possession.home, possession.away);

    var res = {
      homeScore: M.homeScore,
      awayScore: M.awayScore,
      half: halfScore,
      goals: goals,
      cautions: cautions,
      ratings: ratings,
      mvp: best ? { name: best.name } : null,
      mvpRating: best ? best.rating : 6,
      shots: { home: goalStats.homeShots, away: goalStats.awayShots },
      passes: stats.passes,
      tackles: stats.tackles,
      saves: stats.saves,
      possession: [homePoss, 100 - homePoss],
      cards: cardUses,
      momentum: Math.round(momentum),
      xg: [safeXg(homeXg), safeXg(awayXg)],
      /* v29 — 수석코치 총평용 실측 자료 */
      touch: M.touchState(),
      v29: M.v29(),
      matchup: matchupState(),
      opponent: {
        formation: formationOf('away'), style: styleKeyOf('away'),
        styleName: styleOf('away').name, posture: aiPosture,
        manager: (cfg && cfg.awayManagerName) || ''
      },
      ours: {
        formation: formationOf('home'), style: (cfg && cfg.homeTacticStyle) || 'balanced',
        manager: (cfg && cfg.managerName) || ''
      },
      stamina: (function () {
        var o = [], k2, q2;
        for (k2 = 0; k2 < players.length; k2++) {
          q2 = players[k2];
          if (q2.side !== 'home') { continue; }
          o.push({ name: q2.name, pos: q2.pos, stam: Math.round(q2.stam) });
        }
        return o;
      })(),
      /* v19 ④ — 상세 결과서용 원자료 (슈팅 로그 · 평균 포지션 · 패스 연결망) */
      tele: reportData(),
      v19: v19Summary(),
      /* v40 — 팀 토크 · 빠른 역습 · 세트피스 키커 계측 (수석코치 한 줄 총평 재료) */
      v40: M.v40(),
      /* v44 — 경기 중 미션 결과 · 숙적전 */
      mission: mission ? missionState() : null,
      v44: { rival: !!v44cfg.rival, rivalName: v44cfg.rivalName || '', baseMomentum: typeof v44cfg.baseMomentum === 'number' ? v44cfg.baseMomentum : 18 }
    };
    if (cfg.onEnd) { cfg.onEnd(res); }
  }

  /* ───────────────  그리기 (가로 피치 · 원형 초상화 토큰)  ───────────────
     v10: 피치 위 22명의 몸통을 지우고, 고유 얼굴을 담은 원형 토큰으로 그린다.
     원 바깥 두까운 링이 팀을 나누다 — 홈 = 생생한 파랑, 원정 = 생생한 빨강. */
  /* v25b — 팀 색은 유니폼이 아니라 고정 팔레트다.
     홈(우리 팀) = 선명한 파랑 #2f8dff · 원정 = 선명한 빨강 #ff4b4b.
     v25에서는 유니폼 색으로 링을 칠했는데, 초록·검정·흰색 유니폼 구단을 만나면
     링이 잔디에 묻혀 누가 우리 선수인지 한눈에 안 보였다. 어떤 구단과 붙어도
     늘 같은 두 색으로 갈라 보이게 하고, 스코어보드·점유율 바·결과서 xG맵도
     이 두 색을 그대로 쓴다(DS.Match.teamColors). */
  var HOME_COL = '#2f8dff', AWAY_COL = '#ff4b4b';
  var TEAM_FX_DEF = {
    home: { ring: '#2f8dff', ring2: '#8ec4ff', glow: 'rgba(47,141,255,0.95)', base: 'rgba(8,30,60,0.94)', base2: 'rgba(14,58,110,0.94)', text: '#d9ecff' },
    away: { ring: '#ff4b4b', ring2: '#ff9c9c', glow: 'rgba(255,75,75,0.95)', base: 'rgba(58,10,12,0.94)', base2: 'rgba(104,20,20,0.94)', text: '#ffe2dc' }
  };
  var TEAM_FX = {
    home: { ring: '#2f8dff', ring2: '#8ec4ff', glow: 'rgba(47,141,255,0.95)', base: 'rgba(8,30,60,0.94)', base2: 'rgba(14,58,110,0.94)', text: '#d9ecff' },
    away: { ring: '#ff4b4b', ring2: '#ff9c9c', glow: 'rgba(255,75,75,0.95)', base: 'rgba(58,10,12,0.94)', base2: 'rgba(104,20,20,0.94)', text: '#ffe2dc' }
  };

  function hexRgb(h) {
    var t = String(h || '').replace('#', '');
    if (t.length === 3) { t = t.charAt(0) + t.charAt(0) + t.charAt(1) + t.charAt(1) + t.charAt(2) + t.charAt(2); }
    var n = parseInt(t, 16);
    if (!isFinite(n) || t.length < 6) { return null; }
    return [(n >> 16) & 255, (n >> 8) & 255, n & 255];
  }
  function rgbStr(rgb) { return rgb[0] + ',' + rgb[1] + ',' + rgb[2]; }
  function mixRgb(a, b, t) {
    return [Math.round(a[0] + (b[0] - a[0]) * t), Math.round(a[1] + (b[1] - a[1]) * t), Math.round(a[2] + (b[2] - a[2]) * t)];
  }
  function applyTeamColors() {
    var white = [255, 255, 255], dark = [4, 20, 15];
    function paint(side, hex, def) {
      var f = TEAM_FX[side], rgb = hexRgb(hex);
      if (!rgb) {
        f.ring = def.ring; f.ring2 = def.ring2; f.glow = def.glow;
        f.base = def.base; f.base2 = def.base2; f.text = def.text;
        return;
      }
      f.ring = 'rgb(' + rgbStr(rgb) + ')';
      f.ring2 = 'rgb(' + rgbStr(mixRgb(rgb, white, 0.42)) + ')';
      f.glow = 'rgba(' + rgbStr(rgb) + ',0.95)';
      f.base = 'rgba(' + rgbStr(mixRgb(rgb, dark, 0.74)) + ',0.94)';
      f.base2 = 'rgba(' + rgbStr(mixRgb(rgb, dark, 0.56)) + ',0.94)';
      f.text = 'rgb(' + rgbStr(mixRgb(rgb, white, 0.80)) + ')';
    }
    paint('home', HOME_COL, TEAM_FX_DEF.home);
    paint('away', AWAY_COL, TEAM_FX_DEF.away);
  }
  applyTeamColors();
  /* v25b — 피치 밖 UI(스코어보드·점유율 바·결과서 xG맵)도 같은 두 색을 쓴다 */
  M.teamColors = { home: HOME_COL, away: AWAY_COL };

  function roundRect(x, y, w, h, r) {
    ctx.beginPath(); ctx.moveTo(x + r, y);
    ctx.lineTo(x + w - r, y);
    ctx.quadraticCurveTo(x + w, y, x + w, y + r);
    ctx.lineTo(x + w, y + h - r);
    ctx.quadraticCurveTo(x + w, y + h, x + w - r, y + h);
    ctx.lineTo(x + r, y + h);
    ctx.quadraticCurveTo(x, y + h, x, y + h - r);
    ctx.lineTo(x, y + r);
    ctx.quadraticCurveTo(x, y, x + r, y);
    ctx.closePath();
  }

  /* ══════════════════════════════════════════════════════════════════════════
     v25 ① — 실시간 전술카드 피치 오버레이
     카드가 켜져 있는 동안(buffs[fx] > 0) 그 카드의 전술이 '지금' 피치에서 어떻게
     움직이는지 그린다. 수치는 이미 엔진(buffOf)이 쓰고 있으므로 여기서는 눈으로
     읽히게 만드는 일만 한다. 색은 카드 고유 색(def.color)을 그대로 쓴다.
     ══════════════════════════════════════════════════════════════════════════ */
  var TAU = Math.PI * 2;
  var PART_CAP = 300;

  function initCards() {
    var i, d;
    CARD_LIST = []; CARD_BY_FX = {};
    if (!DS.CARDS) { return; }
    for (i = 0; i < DS.CARDS.length; i++) {
      d = DS.CARDS[i];
      CARD_LIST.push(d); CARD_BY_FX[d.fx] = d;
    }
  }

  function hexA(hex, a) {
    var h = (hex || '#c8f169').replace('#', '');
    if (h.length === 3) { h = h.charAt(0) + h.charAt(0) + h.charAt(1) + h.charAt(1) + h.charAt(2) + h.charAt(2); }
    var n = parseInt(h, 16);
    if (!isFinite(n)) { n = 0xc8f169; }
    return 'rgba(' + ((n >> 16) & 255) + ',' + ((n >> 8) & 255) + ',' + (n & 255) + ',' + a + ')';
  }

  /* 월드 1단위가 화면에서 몇 px 인지 (피치 중앙 기준 근사) */
  function w2px() {
    var o = scr(50, MID_Y), ax = scr(60, MID_Y), ay = scr(50, MID_Y + 10);
    return { x: Math.hypot(ax.x - o.x, ax.y - o.y) / 10, y: Math.hypot(ay.x - o.x, ay.y - o.y) / 10 };
  }

  function groundRing(wx, wy, rWorld, color, lw, alpha, flat) {
    var g = scr(wx, wy), s = w2px();
    ctx.save();
    ctx.globalAlpha = alpha == null ? 0.85 : alpha;
    ctx.strokeStyle = color;
    ctx.lineWidth = lw || 1.4;
    ctx.beginPath();
    ctx.ellipse(g.x, g.y, Math.max(1, rWorld * s.x), Math.max(1, rWorld * s.y * (flat == null ? 0.46 : flat)), 0, 0, TAU);
    ctx.stroke();
    ctx.restore();
  }

  function arrowTo(x1, y1, x2, y2, color, lw, head, dash) {
    var ang = Math.atan2(y2 - y1, x2 - x1);
    var hd = head || 5;
    ctx.save();
    ctx.strokeStyle = color;
    ctx.lineWidth = lw || 1.4;
    ctx.lineCap = 'round';
    if (dash) { ctx.setLineDash(dash); }
    ctx.beginPath(); ctx.moveTo(x1, y1); ctx.lineTo(x2, y2); ctx.stroke();
    if (dash) { ctx.setLineDash([]); }
    ctx.beginPath();
    ctx.moveTo(x2, y2);
    ctx.lineTo(x2 - hd * Math.cos(ang - 0.44), y2 - hd * Math.sin(ang - 0.44));
    ctx.moveTo(x2, y2);
    ctx.lineTo(x2 - hd * Math.cos(ang + 0.44), y2 - hd * Math.sin(ang + 0.44));
    ctx.stroke();
    ctx.restore();
  }

  /* 카드가 켜진 정도 — 켜질 때 0.22초 페이드인, 꺼지기 전 0.4초 페이드아웃 */
  function cardLife(def) {
    var left = buffs[def.fx] || 0;
    if (left <= 0) { return 0; }
    var elapsed = def.dur - left;
    return Math.min(clamp(elapsed / 0.22, 0, 1), clamp(left / 0.4, 0, 1));
  }

  function activeCardList() {
    var out = [], i, d;
    for (i = 0; i < CARD_LIST.length; i++) {
      d = CARD_LIST[i];
      if ((buffs[d.fx] || 0) > 0) { out.push(d); }
    }
    return out;
  }

  /* 이 선수가 지금 받고 있는 전술 오라 (가장 먼저 켜진 카드 하나) */
  function auraOf(p) {
    if (!p || p.off || !p.side) { return null; }
    var i, d;
    for (i = 0; i < CARD_LIST.length; i++) {
      d = CARD_LIST[i];
      if ((buffs[d.fx] || 0) <= 0) { continue; }
      if (p.side !== 'home') { continue; }
      if (d.fx === 'def' || d.fx === 'offside' || d.fx === 'parkbus') {
        if (isDefGroup(p)) { return d; }
        continue;
      }
      if (d.fx === 'press' || d.fx === 'trigger' || d.fx === 'counter') {
        if (!isGK(p) && (isMidGroup(p) || isFwdGroup(p))) { return d; }
        continue;
      }
      if (d.fx === 'atk' || d.fx === 'through' || d.fx === 'longshot' || d.fx === 'false9' || d.fx === 'target') {
        if (isFwdGroup(p) || isWingerPos(p) || p.pos === 'AM') { return d; }
        continue;
      }
      if (d.fx === 'invert') {
        if (p.pos === 'LB' || p.pos === 'RB' || p.pos === 'LWB' || p.pos === 'RWB' || isMidGroup(p)) { return d; }
        continue;
      }
      if (isGK(p)) { continue; }
      return d;
    }
    return null;
  }

  function drawGroundAura(gx, gy, r, def) {
    var col = def.color;
    var t = simTime * 2.4 + (gx + gy) * 0.03;
    var life = cardLife(def);
    var vivid = 0.55 + 0.45 * life;
    ctx.save();
    /* v45 — 발밑 컬러 오라를 한 단계 진하게: 회전 점선 링 + 바닥 글로우 */
    ctx.globalAlpha = (0.62 + 0.16 * Math.sin(t * 1.7)) * vivid;
    ctx.strokeStyle = hexA(col, 1);
    /* v45 — 색을 살리되 canvas shadowBlur(비쌈)는 쓰지 않는다: 향긋한 띠 + 가는 선 2겸 */
    ctx.lineWidth = 3.4;
    ctx.globalAlpha *= 0.34;
    ctx.beginPath(); ctx.ellipse(gx, gy + 1.2, r * 1.56, r * 0.70, 0, 0, TAU); ctx.stroke();
    ctx.globalAlpha = (0.62 + 0.16 * Math.sin(t * 1.7)) * vivid;
    ctx.lineWidth = 1.8;
    ctx.setLineDash([5, 4]);
    ctx.lineDashOffset = -t * 11;
    ctx.beginPath(); ctx.ellipse(gx, gy + 1.2, r * 1.56, r * 0.70, 0, 0, TAU); ctx.stroke();
    ctx.setLineDash([]);
    ctx.globalAlpha = (0.30 + 0.10 * Math.sin(t * 1.7)) * vivid;
    ctx.fillStyle = hexA(col, 0.9);
    ctx.beginPath(); ctx.ellipse(gx, gy + 1.2, r * 1.56, r * 0.70, 0, 0, TAU); ctx.fill();
    /* v45 — 퍼져 나가는 펄스 링: 카드가 ‘지금 살아 있다’는 것을 한눈에 */
    var ph = (simTime * 0.85 + (gx * 0.013 + gy * 0.017)) % 1;
    ctx.globalAlpha = (1 - ph) * 0.52 * vivid;
    ctx.strokeStyle = hexA(col, 0.9);
    ctx.lineWidth = 1.3;
    ctx.beginPath();
    ctx.ellipse(gx, gy + 1.2, r * (1.56 + ph * 0.95), r * (0.70 + ph * 0.42), 0, 0, TAU);
    ctx.stroke();
    /* 앞쪽 반원만 밝게 — 오라가 '살아 있다'는 느낌 */
    ctx.globalAlpha = 0.88 * vivid;
    ctx.strokeStyle = hexA(col, 0.85);
    ctx.lineWidth = 1.9;
    ctx.beginPath();
    ctx.ellipse(gx, gy + 1.2, r * 1.56, r * 0.70, 0, -0.9 + Math.sin(t) * 0.5, 0.9 + Math.sin(t) * 0.5);
    ctx.stroke();
    ctx.restore();
  }

  /* ─────────────────────────  v25 ② — 파티클  ───────────────────────── */
  function spawnPart(o) {
    if (!o) { return null; }
    if (parts.length >= PART_CAP) { parts.shift(); }
    var q = {
      kind: o.kind || 'dot', x: o.x || 0, y: o.y || 0, z: o.z || 0,
      vx: o.vx || 0, vy: o.vy || 0, vz: o.vz || 0,
      g: o.g == null ? 30 : o.g, drag: o.drag == null ? 1.9 : o.drag,
      t: 0, t0: o.t0 || 0.5, size: o.size || 1.5, color: o.color || '#ffffff',
      a0: o.a0 == null ? 1 : o.a0, rot: o.rot || 0, vr: o.vr || 0,
      front: !!o.front, ang: o.ang || 0, span: o.span || 0, flat: o.flat
    };
    parts.push(q);
    v25t.spawn++;
    if (!v25t.kinds) { v25t.kinds = {}; }
    v25t.kinds[q.kind] = (v25t.kinds[q.kind] || 0) + 1;
    if (parts.length > v25t.maxParts) { v25t.maxParts = parts.length; }
    return q;
  }

  function updateParts(dt) {
    var i, q;
    for (i = parts.length - 1; i >= 0; i--) {
      q = parts[i];
      q.t += dt;
      if (q.t >= q.t0) { parts.splice(i, 1); continue; }
      if (q.kind === 'wave' || q.kind === 'ring' || q.kind === 'swing' || q.kind === 'passw' || q.kind === 'shield') { continue; }
      q.vz -= q.g * dt;
      q.z += q.vz * dt;
      if (q.z < 0) { q.z = 0; if (q.vz < -1) { q.vz = -q.vz * 0.28; } else { q.vz = 0; } }
      q.x += q.vx * dt;
      q.y += q.vy * dt;
      var dk = 1 - Math.min(0.9, q.drag * dt);
      q.vx *= dk; q.vy *= dk;
      q.rot += q.vr * dt;
    }
  }

  function drawParts(front) {
    var i, q, g, y, t, a, k, sz;
    for (i = 0; i < parts.length; i++) {
      q = parts[i];
      if (!!q.front !== !!front) { continue; }
      k = q.kind;
      g = scr(q.x, q.y);
      y = g.y - depthPx(q.z);
      t = clamp(q.t / q.t0, 0, 1);
      a = q.a0 * (1 - t);
      if (a <= 0.01) { continue; }
      sz = q.size;
      ctx.save();
      if (k === 'dot' || k === 'dust') {
        ctx.globalAlpha = a * 0.8;
        ctx.fillStyle = q.color;
        ctx.beginPath();
        ctx.ellipse(g.x, y, sz * (0.7 + t * 1.5), sz * (0.7 + t * 1.5) * 0.62, 0, 0, TAU);
        ctx.fill();
      } else if (k === 'grass') {
        ctx.globalAlpha = a;
        ctx.fillStyle = q.color;
        ctx.translate(g.x, y);
        ctx.rotate(q.rot);
        ctx.fillRect(-sz * 0.9, -sz * 0.24, sz * 1.8, sz * 0.48);
      } else if (k === 'spark') {
        ctx.globalAlpha = a;
        ctx.strokeStyle = q.color;
        ctx.lineWidth = Math.max(0.9, sz * 0.5);
        ctx.lineCap = 'round';
        ctx.beginPath();
        ctx.moveTo(g.x, y);
        ctx.lineTo(g.x - q.vx * 0.022, y - q.vy * 0.022 + q.vz * 0.012);
        ctx.stroke();
      } else if (k === 'conf') {
        ctx.globalAlpha = a;
        ctx.fillStyle = q.color;
        ctx.translate(g.x, y);
        ctx.rotate(q.rot);
        ctx.fillRect(-sz * 0.9, -sz * 0.45, sz * 1.8, sz * 0.9);
      } else if (k === 'star') {
        ctx.globalAlpha = a;
        ctx.fillStyle = q.color;
        ctx.translate(g.x, y);
        ctx.rotate(q.rot);
        ctx.beginPath();
        ctx.moveTo(0, -sz * 1.7); ctx.lineTo(sz * 0.45, -sz * 0.45); ctx.lineTo(sz * 1.6, 0);
        ctx.lineTo(sz * 0.45, sz * 0.45); ctx.lineTo(0, sz * 1.7); ctx.lineTo(-sz * 0.45, sz * 0.45);
        ctx.lineTo(-sz * 1.6, 0); ctx.lineTo(-sz * 0.45, -sz * 0.45);
        ctx.closePath(); ctx.fill();
      } else if (k === 'sweat') {
        ctx.globalAlpha = a * 0.9;
        ctx.fillStyle = q.color;
        ctx.beginPath();
        ctx.ellipse(g.x, y, sz * 0.55, sz * 0.95, 0, 0, TAU);
        ctx.fill();
      } else if (k === 'wave' || k === 'shield') {
        ctx.globalAlpha = a;
        ctx.strokeStyle = q.color;
        ctx.lineWidth = Math.max(0.8, 2.4 * (1 - t));
        var rr = sz * (0.35 + t * 1.9);
        ctx.beginPath();
        ctx.ellipse(g.x, g.y, rr, rr * (q.flat == null ? 0.44 : q.flat), 0, 0, TAU);
        ctx.stroke();
      } else if (k === 'ring') {
        ctx.globalAlpha = a;
        ctx.strokeStyle = q.color;
        ctx.lineWidth = Math.max(0.8, 2.6 * (1 - t));
        var rr2 = sz * (0.2 + t * 1.6);
        ctx.beginPath(); ctx.arc(g.x, y, rr2, 0, TAU); ctx.stroke();
      } else if (k === 'impact') {
        /* v95 — 타격 임팩트: 가운데가 부풀었다 꺼지는 충격 링 + 성긴 십자 섬광.
           슛·선방·태클·골대 순간에만 쓰고, 눈부시지 않게 0.3초 안에 사라진다. */
        var rrI = sz * (0.35 + t * 2.2);
        ctx.globalAlpha = a;
        ctx.strokeStyle = q.color;
        ctx.lineWidth = Math.max(0.7, 2.8 * (1 - t) * (1 - t) + 0.4);
        ctx.beginPath(); ctx.arc(g.x, y, rrI, 0, TAU); ctx.stroke();
        ctx.globalAlpha = a * 0.8;
        ctx.strokeStyle = '#ffffff';
        ctx.lineWidth = Math.max(0.6, 1.6 * (1 - t));
        var fl = sz * (0.55 + t * 2.6);
        ctx.beginPath();
        ctx.moveTo(g.x - fl, y); ctx.lineTo(g.x + fl, y);
        ctx.moveTo(g.x, y - fl * 0.72); ctx.lineTo(g.x, y + fl * 0.72);
        ctx.stroke();
      } else if (k === 'swing') {
        ctx.globalAlpha = a * 0.95;
        ctx.strokeStyle = q.color;
        ctx.lineWidth = Math.max(1.1, 3.2 * (1 - t));
        ctx.lineCap = 'round';
        var sp = q.span || 1.5;
        var a0 = q.ang - sp / 2 + sp * clamp(t * 1.6, 0, 1) - sp * 0.5;
        ctx.beginPath();
        ctx.arc(g.x, y, sz * (0.85 + t * 0.55), a0, a0 + sp * 0.85);
        ctx.stroke();
      } else if (k === 'passw') {
        ctx.globalAlpha = a * 0.9;
        ctx.strokeStyle = q.color;
        ctx.lineWidth = Math.max(1, 2.6 * (1 - t));
        var rr3 = sz * (0.18 + t * 1.15);
        ctx.beginPath();
        ctx.ellipse(g.x, g.y, rr3, rr3 * 0.5, 0, q.ang - 0.85, q.ang + 0.85);
        ctx.stroke();
      }
      ctx.restore();
    }
  }

  /* 액션별 파티클 묶음 — 모두 같은 풀을 쓰고, 겹치면 오래된 것부터 버린다 */
  function fxDust(p, n, power) {
    if (!p) { return; }
    var i, sp = power || 1;
    for (i = 0; i < n; i++) {
      spawnPart({
        kind: 'dust', x: p.x + range(-0.7, 0.7), y: p.y + range(-0.7, 0.7), z: 0.1,
        vx: -p.facing * range(1.4, 4.2) * sp + range(-1.2, 1.2),
        vy: range(-2.4, 2.4) * sp, vz: range(0.4, 1.9) * sp,
        g: 9, drag: 2.6, t0: 0.34 + Math.random() * 0.24,
        size: 0.9 + Math.random() * 0.9, color: 'rgba(206,222,182,0.9)', a0: 0.62
      });
    }
  }

  function fxGrass(p, n) {
    if (!p) { return; }
    var i;
    for (i = 0; i < n; i++) {
      spawnPart({
        kind: 'grass', x: p.x + range(-0.6, 0.6), y: p.y + range(-0.6, 0.6), z: 0.2,
        vx: range(-4.5, 4.5), vy: range(-3.2, 3.2), vz: range(1.4, 4.4),
        g: 26, drag: 1.2, t0: 0.48 + Math.random() * 0.4,
        size: 0.8 + Math.random() * 1.0, rot: Math.random() * 6, vr: range(-9, 9),
        color: Math.random() < 0.45 ? '#7fc63d' : '#4e8f2c', a0: 0.95
      });
    }
  }

  function fxSparks(x, y, n, color, spd, z0) {
    var i, s = spd || 7;
    for (i = 0; i < n; i++) {
      var a = Math.random() * TAU;
      spawnPart({
        kind: 'spark', x: x, y: y, z: (z0 == null ? range(0.2, 1.2) : z0 + range(-0.25, 0.55)),
        vx: Math.cos(a) * range(0.5, s), vy: Math.sin(a) * range(0.5, s), vz: range(0.6, 4.2),
        g: 24, drag: 2.2, t0: 0.24 + Math.random() * 0.22,
        size: 1.2 + Math.random() * 1.2, color: color || '#ffe28a', a0: 1, front: true
      });
    }
  }

  function fxConfetti(x, y, n) {
    var cols = ['#ffe28a', '#8ff0b6', '#78f2ff', '#ff9f8a', '#c3a6ff', '#ffffff', '#c8f169'];
    var i;
    for (i = 0; i < n; i++) {
      spawnPart({
        kind: 'conf', x: x + range(-2.5, 2.5), y: y + range(-1.6, 1.6), z: range(1.5, 4.5),
        vx: range(-5.5, 5.5), vy: range(-4.5, 4.5), vz: range(6, 13),
        g: 30, drag: 0.9, t0: 1.1 + Math.random() * 0.9,
        size: 1.1 + Math.random() * 1.1, rot: Math.random() * 6, vr: range(-8, 8),
        color: cols[(Math.random() * cols.length) | 0], a0: 1, front: true
      });
    }
  }

  /* 발차기 스윙 아크 — 찬 발 쪽으로 호가 그려지고 임팩트 링이 터진다 */
  function fxKickSwing(p, power, color) {
    if (!p) { return; }
    v25t.kickSwing++;
    spawnPart({
      kind: 'swing', x: p.x, y: p.y, z: 0, t0: 0.3, size: 3.2 + (power || 1) * 1.5,
      color: color || '#fff2c0', a0: 0.9, ang: p.side === 'home' ? 0 : Math.PI,
      span: 1.7, front: true
    });
    spawnPart({ kind: 'wave', x: p.x, y: p.y, t0: 0.34, size: 2.2 + (power || 1) * 1.2, color: color || '#ffe28a', a0: 0.55, flat: 0.5 });
  }

  function fxPassWave(p, tx, ty, color) {
    if (!p) { return; }
    v25t.passWave++;
    var a = Math.atan2(scr(tx, ty).y - scr(p.x, p.y).y, scr(tx, ty).x - scr(p.x, p.y).x);
    spawnPart({ kind: 'passw', x: p.x, y: p.y, t0: 0.42, size: 3.0, color: color || '#c8f169', a0: 0.85, ang: a });
  }

  function fxShieldRing(p) {
    if (!p) { return; }
    v25t.save++;
    spawnPart({ kind: 'shield', x: p.x, y: p.y, t0: 0.55, size: 4.4, color: '#9fe8ff', a0: 0.95, flat: 0.55 });
    spawnPart({ kind: 'ring', x: p.x, y: p.y, z: 1.6, t0: 0.4, size: 5.2, color: '#e8fbff', a0: 0.9, front: true });
    fxSparks(p.x, p.y, 5, '#bfeeff', 5);
  }

  /* 슬라이딩 마크 — 지면에 남았다가 서서히 사라진다 */
  function fxSlideMark(p, len) {
    if (!p) { return; }
    decals.push({ x: p.x, y: p.y, ang: p.facing > 0 ? 0.22 : -0.22, life: 0, t0: 3.4, len: len || 3.4 });
    if (decals.length > 14) { decals.shift(); }
  }

  /* v95 — 타격 임팩트 한 방: 충격 링·십자 섬광 + 짧은 파편. 손맛의 '딱' 소리 역할 */
  function fxImpact(x, y, z, power, color) {
    var w = power || 1;
    spawnPart({ kind: 'impact', x: x, y: y, z: (z == null ? 1.1 : z), t0: 0.28 + 0.04 * w,
      size: 2.4 * w, color: color || '#fff6d6', a0: 0.92, front: true });
    v95t.impact += 1;
  }

  /* v95 — 강한 슛·슬라이딩 자리에 남는 잔디 뜯김 자국(작고 짧게) */
  function fxDivot(x, y, len) {
    decals.push({ x: x, y: y, ang: Math.random() * 6.28, life: 0, t0: 2.2, len: len || 1.6 });
    if (decals.length > 14) { decals.shift(); }
  }

  function updateDecals(dt) {
    var i;
    for (i = decals.length - 1; i >= 0; i--) {
      decals[i].life += dt;
      if (decals[i].life >= decals[i].t0) { decals.splice(i, 1); }
    }
  }

  function drawDecals() {
    var i, d, g, t, s = w2px();
    for (i = 0; i < decals.length; i++) {
      d = decals[i];
      g = scr(d.x, d.y);
      t = clamp(d.life / d.t0, 0, 1);
      ctx.save();
      ctx.globalAlpha = 0.30 * (1 - t);
      ctx.fillStyle = 'rgba(38,74,30,0.95)';
      ctx.translate(g.x, g.y);
      ctx.rotate(d.ang);
      ctx.beginPath();
      ctx.ellipse(0, 0, d.len * s.x * 0.5, d.len * s.y * 0.14, 0, 0, TAU);
      ctx.fill();
      ctx.globalAlpha = 0.16 * (1 - t);
      ctx.fillStyle = 'rgba(120,90,52,0.9)';
      ctx.beginPath();
      ctx.ellipse(0, s.y * 0.05, d.len * s.x * 0.4, d.len * s.y * 0.09, 0, 0, TAU);
      ctx.fill();
      ctx.restore();
    }
  }

  /* ═════════ v30 — 오프더볼 침투 가속 연출 ═════════
     볼 소유자 시야 앞·수비 뒷공간으로 달려 들어가는 선수의 발밑에
     진행 방향 앞쪽으로 흐르는 화살표(첩자 2개)를 1~2초 가볍게 그린다. */
  function drawRunArrows() {
    var i, p, g, dir, len, a, k, head, sx, j;
    for (i = 0; i < players.length; i++) {
      p = players[i];
      if (p.off || isGK(p) || ball.carrier === p) { continue; }
      var run = p.throughRun;
      var t = p.runT > 0 ? p.runT : (run ? run.t : 0);
      if (!(t > 0)) { continue; }
      /* 전진 침투만 — 공격 방향 앞쪽으로 목표가 잡혀 있어야 한다 */
      var ty = run ? run.y : (p.runTo ? p.runTo.y : p.ty);
      dir = goalDir(p.side);
      if (!isFinite(ty) || (ty - p.y) * dir < 2.2) { continue; }
      g = scr(p.x, p.y);
      var rr = Math.max(5.6, SPR_H * g.s * TOKEN_R) * tokenScale();
      len = clamp(SPR_H * g.s * 0.62, 7, 18);
      k = clamp(t / 0.55, 0, 1);                       /* 끝날 때 부드럽게 사라짐 */
      a = (0.55 + 0.28 * Math.sin(simTime * 7.2 + i)) * k;
      if (a <= 0.04) { continue; }
      /* v63 — v30~v62 는 '공격축 = 화면 x' 를 전제로 화살표를 좌/우로 그렸다.
         사선 뷰에서는 공격 방향이 화면 대각이므로, 월드 전진 방향을 투영해 그 각도로 돌린다. */
      var fwdG = scr(p.x, p.y + dir * 6);
      sx = 1;
      var ac = p.side === 'home' ? '214,255,168' : '255,214,168';
      ctx.save();
      ctx.translate(g.x, g.y);
      ctx.rotate(Math.atan2(fwdG.y - g.y, fwdG.x - g.x));
      ctx.scale(1, 0.82);                             /* 지면에 눌린 화살표 */
      ctx.lineCap = 'round';
      ctx.lineJoin = 'round';
      ctx.shadowColor = 'rgba(' + ac + ',0.6)';
      ctx.shadowBlur = 5;
      for (j = 0; j < 2; j++) {
        var ph = ((simTime * 1.6 + j * 0.5) % 1);       /* 앞으로 흐르는 위상 */
        /* 토큰 밖에서 시작해 앞으로 흘러가야 보인다 (원 안에 가리지 않게) */
        var ox = rr * 0.95 + len * (0.15 + ph * 0.85);
        var al = a * (1 - ph * 0.45) * (j === 0 ? 1 : 0.62);
        if (al <= 0.02) { continue; }
        ctx.strokeStyle = 'rgba(' + ac + ',' + al.toFixed(3) + ')';
        ctx.lineWidth = Math.max(2.0, len * 0.24);
        ctx.beginPath();
        ctx.moveTo(ox - len * 0.42, -len * 0.40);
        ctx.lineTo(ox, 0);
        ctx.lineTo(ox - len * 0.42, len * 0.40);
        ctx.stroke();
      }
      ctx.restore();
    }
  }

  /* v25 ③ — 킥오프 센터 서클 마커: 세리머니 동안 센터 스폿이 살아 있음을 보여 준다 */
  function drawKickoffMark() {
    if (!kick) { return; }
    var g = scr(50, MID_Y), s = w2px();
    var k = clamp(kick.t / kick.t0, 0, 1);
    var pulse = 0.5 + 0.5 * Math.sin(kick.t * 11);
    ctx.save();
    ctx.globalAlpha = 0.5 + 0.4 * pulse;
    ctx.strokeStyle = 'rgba(234,255,208,0.95)';
    ctx.lineWidth = 1.8;
    ctx.beginPath(); ctx.ellipse(g.x, g.y, s.x * 9.15, s.y * 9.15 * 0.45, 0, 0, TAU); ctx.stroke();
    ctx.globalAlpha = 0.55 * (1 - k * 0.4);
    ctx.setLineDash([5, 5]);
    ctx.lineDashOffset = -kick.t * 26;
    ctx.beginPath(); ctx.ellipse(g.x, g.y, s.x * (10 + k * 7), s.y * (10 + k * 7) * 0.45, 0, 0, TAU); ctx.stroke();
    ctx.setLineDash([]);
    /* 센터 스폿 */
    ctx.globalAlpha = 0.85;
    ctx.fillStyle = 'rgba(234,255,208,0.95)';
    ctx.beginPath(); ctx.ellipse(g.x, g.y, 2.2 + pulse * 1.4, (2.2 + pulse * 1.4) * 0.5, 0, 0, TAU); ctx.fill();
    ctx.restore();
  }

  /* ─────────────────────────  전술 오버레이 (카드별)  ───────────────────────── */  function drawCardOverlays() {
    var i, d, a, shown = {};
    for (i = 0; i < CARD_LIST.length; i++) {
      d = CARD_LIST[i];
      a = cardLife(d);
      if (a <= 0.01) { continue; }
      shown[d.fx] = 1;
      v25t.overlays++;
      if (d.fx === 'press' || d.fx === 'trigger') { ovPress(d, a); }
      else if (d.fx === 'counter') { ovPress(d, a); }
      else if (d.fx === 'offside' || d.fx === 'parkbus') { ovOffside(d, a); }
      else if (d.fx === 'atk' || d.fx === 'through' || d.fx === 'false9' || d.fx === 'target') { ovRuns(d, a); }
      else if (d.fx === 'tiki' || d.fx === 'build' || d.fx === 'invert') { ovTriangle(d, a); }
      else if (d.fx === 'longshot') { ovLongshot(d, a); }
      else if (d.fx === 'def') { ovIsolate(d, a); }
      else if (d.fx === 'tempo' || d.fx === 'roar' || d.fx === 'jokersub') { ovWave(d, a); }
      else if (d.fx === 'setpiece') { ovSetpiece(d, a); }
      else { ovRuns(d, a); }
    }
  }

  /* ─────────────────────────  v29 ② 세트피스 대형 오버레이  ─────────────────────────
     세트피스 대기 중에는 키커→낙하지점 점선 궤적과 니어/파포스트 타깃 링을, 크로스가
     날아가는 동안은 실제 곡선 궤적과 낙하 예정 지점 링을 그린다. 전부 월드 좌표
     투영 위에 그려져 카메라 줌·패닝을 그대로 따라간다. */
  function drawSetpieceOverlay() {
    var sp = play.setpiece;
    var live = (play.phase === 'setpiece' && sp) || (ball.kind === 'contest' && lastSpPass);
    if (!live) { return; }
    var t = simTime;
    var pulse = 0.5 + 0.5 * Math.sin(t * 5.2);
    var nearL = spLayout ? spLayout.nearLeft : (ball.x < 50);
    var nearX = spLayout ? spLayout.nearX : (nearL ? 41.5 : 58.5);
    var farX = spLayout ? spLayout.farX : (nearL ? 58.5 : 41.5);
    var dir = sp ? goalDir(sp.side) : (lastSpPass && lastSpPass.side === 'home' ? -1 : 1);
    var gy = sp ? attackGoalY(sp.side) : (lastSpPass && lastSpPass.side === 'home' ? 0 : WORLD_H);
    var s = w2px();
    var bx = ball.x, by = ball.y;
    ctx.save();
    /* 니어/파포스트 타깃 링 */
    if (play.phase === 'setpiece') {
      var nearY2 = gy - dir * 9.6, farY2 = gy - dir * 12.6;
      var posts = [{ x: nearX, y: nearY2, c: '#ffd98a', label: '니어' },
                   { x: farX, y: farY2, c: '#ffb066', label: '파' }];
      var pi, pp, pg;
      for (pi = 0; pi < posts.length; pi++) {
        pp = posts[pi];
        pg = scr(pp.x, pp.y);
        ctx.globalAlpha = 0.30 + pulse * 0.25;
        ctx.strokeStyle = pp.c;
        ctx.lineWidth = 1.6;
        ctx.setLineDash([4, 4]);
        ctx.beginPath();
        ctx.ellipse(pg.x, pg.y, s.x * 4.2, s.y * 4.2 * 0.45, 0, 0, TAU);
        ctx.stroke();
        ctx.setLineDash([]);
      }
      /* 키커 → 낙하지점 점선 궤적(대형과 같은 목적지) */
      var tg = scr(nearX, gy - dir * 9.6);
      var kg = scr(bx, by);
      ctx.globalAlpha = 0.38;
      ctx.strokeStyle = 'rgba(255,236,168,0.95)';
      ctx.lineWidth = 1.4;
      ctx.setLineDash([5, 5]);
      ctx.lineDashOffset = -t * 22;
      ctx.beginPath();
      ctx.moveTo(kg.x, kg.y);
      ctx.quadraticCurveTo((kg.x + tg.x) / 2, Math.min(kg.y, tg.y) - field.h * 0.10, tg.x, tg.y);
      ctx.stroke();
      ctx.setLineDash([]);
      /* 수비벽 표시 */
      if (spLayout && spLayout.wall > 0) {
        var wi, wp, wg;
        for (wi = 0; wi < spLayout.slots.length; wi++) {
          wp = spLayout.slots[wi];
          if (wp.role !== 'wall') { continue; }
          wg = scr(wp.x, wp.y);
          ctx.globalAlpha = 0.55;
          ctx.strokeStyle = 'rgba(160,214,255,0.9)';
          ctx.lineWidth = 1.2;
          ctx.beginPath(); ctx.arc(wg.x, wg.y - 2, 4.2, 0, TAU); ctx.stroke();
        }
      }
      /* 짧은 옵션·후방 커버 표시 */
      var si, sq, sg;
      for (si = 0; si < (spLayout ? spLayout.slots.length : 0); si++) {
        sq = spLayout.slots[si];
        if (sq.role !== 'back') { continue; }
        sg = scr(sq.x, sq.y);
        ctx.globalAlpha = 0.42;
        ctx.strokeStyle = 'rgba(159,216,255,0.9)';
        ctx.setLineDash([3, 5]);
        ctx.beginPath(); ctx.ellipse(sg.x, sg.y, s.x * 3.2, s.y * 3.2 * 0.45, 0, 0, TAU); ctx.stroke();
        ctx.setLineDash([]);
      }
    } else if (lastSpPass) {
      /* 실제 곡선 궤적 + 낙하 예정 지점 */
      var lsp = lastSpPass;
      v29t.drawArc = (v29t.drawArc || 0) + 1;
      var st0 = scr(lsp.ox, lsp.oy);
      var en = scr(lsp.x, lsp.y);
      var ax = en.x - st0.x, ay = en.y - st0.y;
      var ln = Math.max(0.001, Math.hypot(ax, ay));
      var nx = -ay / ln, ny = ax / ln;
      var steps = 18, k2, kk2, prog2, off2, cx2, cy2;
      ctx.globalAlpha = 0.95;
      ctx.strokeStyle = '#fff3c4';
      ctx.lineWidth = 2.2;
      ctx.shadowColor = 'rgba(255,232,150,0.9)';
      ctx.shadowBlur = 6;
      ctx.setLineDash([5, 5]);
      ctx.beginPath();
      for (k2 = 0; k2 <= steps; k2++) {
        prog2 = k2 / steps;
        off2 = Math.sin(prog2 * Math.PI) * lsp.bend;
        var wx2 = lsp.ox + (lsp.x - lsp.ox) * prog2 + (lsp.bend ? (function () { return 0; })() : 0);
        /* 세계 좌표 기준 곡선 → 화면 좌표 */
        var dan = Math.max(0.001, Math.hypot(lsp.x - lsp.ox, lsp.y - lsp.oy));
        var dnx = -(lsp.y - lsp.oy) / dan, dny = (lsp.x - lsp.ox) / dan;
        wx2 = lsp.ox + (lsp.x - lsp.ox) * prog2 + dnx * off2;
        var wy2 = lsp.oy + (lsp.y - lsp.oy) * prog2 + dny * off2;
        var wp2 = scr(wx2, wy2);
        var lift = Math.sin(prog2 * Math.PI) * field.h * 0.06;
        cx2 = wp2.x; cy2 = wp2.y - lift;
        if (k2 === 0) { ctx.moveTo(cx2, cy2); } else { ctx.lineTo(cx2, cy2); }
      }
      ctx.stroke();
      ctx.shadowBlur = 0;
      ctx.setLineDash([]);
      /* 낙하 예정 지점 — 커지는 링 */
      var lg = scr(lsp.x, lsp.y);
      ctx.globalAlpha = 0.75 + pulse * 0.25;
      ctx.strokeStyle = '#ffe28a';
      ctx.lineWidth = 2.4;
      ctx.beginPath();
      ctx.ellipse(lg.x, lg.y, s.x * (2.2 + pulse * 1.4), s.y * (2.2 + pulse * 1.4) * 0.45, 0, 0, TAU);
      ctx.stroke();
      if (lsp.aim) {
        ctx.globalAlpha = 0.75;
        ctx.fillStyle = '#ffe28a';
        ctx.font = '900 ' + (9.5 * uiK()).toFixed(1) + 'px system-ui, sans-serif';
        ctx.textAlign = 'center';
        ctx.fillText(short(lsp.aim.name || '타깃'), lg.x, lg.y - s.y * 3.2);
      }
    }
    ctx.restore();
    void nearX; void farX; void k2; void kk2;
  }

  /* v29 ② — 세트피스 타깃 라벨: 선수 토큰 위에 그려야 가려지지 않는다 */
  function drawSetpieceLabels() {
    if (play.phase !== 'setpiece' || !spLayout) { return; }
    var gy = attackGoalY(spLayout.side), dir = goalDir(spLayout.side);
    var s = w2px();
    var items = [
      { x: spLayout.nearX, y: gy - dir * (spLayout.type === 'fk' ? 10.2 : 9.6), c: '#ffd98a', label: '니어' },
      { x: spLayout.farX, y: gy - dir * (spLayout.type === 'fk' ? 13.4 : 12.6), c: '#ffb066', label: '파' }
    ];
    var pulse = 0.5 + 0.5 * Math.sin(simTime * 5.2);
    ctx.save();
    var i, it, g, wpx, hpx, uk = uiK();
    ctx.font = '900 ' + (9.5 * uk).toFixed(1) + 'px system-ui, sans-serif';
    ctx.textAlign = 'center';
    ctx.textBaseline = 'middle';
    for (i = 0; i < items.length; i++) {
      it = items[i];
      g = scr(it.x, it.y);
      var ty = g.y - s.y * 2.9;
      wpx = ctx.measureText(it.label).width + 10 * uk;
      hpx = 13 * uk;
      ctx.globalAlpha = 0.86 + pulse * 0.12;
      ctx.fillStyle = 'rgba(6,24,18,0.92)';
      roundRect(g.x - wpx / 2, ty - hpx / 2, wpx, hpx, 6);
      ctx.fill();
      ctx.strokeStyle = it.c;
      ctx.lineWidth = 1.1 * uk;
      roundRect(g.x - wpx / 2, ty - hpx / 2, wpx, hpx, 6 * uk);
      ctx.stroke();
      ctx.fillStyle = it.c;
      ctx.fillText(it.label, g.x, ty + 0.5);
    }
    /* 수비벽 — 벽을 세운 3명에 '벽' 태그 (프리킥에서만) */
    if (spLayout.wall > 0) {
      var wi, wp, wg, wty;
      for (wi = 0; wi < spLayout.slots.length; wi++) {
        wp = spLayout.slots[wi];
        if (wp.role !== 'wall') { continue; }
        wg = scr(wp.x, wp.y);
        wty = wg.y - s.y * 2.7;
        wpx = ctx.measureText('벽').width + 8 * uk;
        ctx.globalAlpha = 0.9;
        ctx.fillStyle = 'rgba(6,24,34,0.92)';
        roundRect(wg.x - wpx / 2, wty - 6 * uk, wpx, 12 * uk, 5 * uk);
        ctx.fill();
        ctx.strokeStyle = 'rgba(160,214,255,0.95)';
        ctx.lineWidth = 1 * uk;
        roundRect(wg.x - wpx / 2, wty - 6 * uk, wpx, 12 * uk, 5 * uk);
        ctx.stroke();
        ctx.fillStyle = '#bfe8ff';
        ctx.fillText('벽', wg.x, wty + 0.5);
      }
    }
    ctx.restore();
    ctx.textBaseline = 'alphabetic';
  }

  /* 압박/트리거 — 볼 소유자 타겟 링 + 전방 압박 벡터선 */
  function ovPress(d, a) {
    var c = ball.carrier;
    var tx = c ? c.x : ball.x, ty = c ? c.y : ball.y;
    var g = scr(tx, ty), s = w2px();
    var col = d.color;
    var pulse = 0.5 + 0.5 * Math.sin(simTime * 6.4);
    ctx.save();
    ctx.globalAlpha = a * 0.95;
    ctx.strokeStyle = hexA(col, 0.95);
    ctx.lineWidth = 1.5;
    ctx.beginPath(); ctx.ellipse(g.x, g.y, s.x * (6.4 + pulse * 1.5), s.y * (6.4 + pulse * 1.5) * 0.45, 0, 0, TAU); ctx.stroke();
    ctx.setLineDash([4, 4]);
    ctx.lineDashOffset = -simTime * 16;
    ctx.globalAlpha = a * 0.75;
    ctx.beginPath(); ctx.ellipse(g.x, g.y, s.x * 3.4, s.y * 3.4 * 0.45, 0, 0, TAU); ctx.stroke();
    ctx.setLineDash([]);
    /* 조준선 4방향 틱 */
    ctx.globalAlpha = a * 0.9;
    var k, ang, rr = s.x * 6.4;
    for (k = 0; k < 4; k++) {
      ang = k * Math.PI / 2 + simTime * 0.9;
      ctx.beginPath();
      ctx.moveTo(g.x + Math.cos(ang) * rr * 0.94, g.y + Math.sin(ang) * rr * 0.43);
      ctx.lineTo(g.x + Math.cos(ang) * rr * 1.12, g.y + Math.sin(ang) * rr * 0.51);
      ctx.stroke();
    }
    ctx.restore();

    /* 압박 벡터 — 볼에 가까운 홈 선수 3명 */
    var list = [], i, p;
    for (i = 0; i < players.length; i++) {
      p = players[i];
      if (p.side !== 'home' || p.off || isGK(p)) { continue; }
      list.push({ p: p, dd: Math.hypot(p.x - tx, p.y - ty) });
    }
    list.sort(function (u, v) { return u.dd - v.dd; });
    for (i = 0; i < list.length && i < 3; i++) {
      var q = list[i].p, qs = scr(q.x, q.y);
      var mx = qs.x + (g.x - qs.x) * 0.78, my = qs.y + (g.y - qs.y) * 0.78;
      arrowTo(qs.x, qs.y, mx, my, hexA(col, 0.85 * a), 1.7, 5.0, [5, 4]);
      if (d.fx === 'trigger') {
        ctx.save();
        ctx.globalAlpha = a * 0.95;
        ctx.fillStyle = hexA(col, 0.95);
        ctx.beginPath(); ctx.arc(qs.x, qs.y - 1, 3.2, 0, TAU); ctx.fill();
        ctx.fillStyle = '#08160f';
        ctx.font = '900 4.6px system-ui, sans-serif';
        ctx.textAlign = 'center'; ctx.textBaseline = 'middle';
        ctx.fillText(String(i + 1), qs.x, qs.y - 0.8);
        ctx.textAlign = 'left';
        ctx.restore();
      }
    }
    /* 트리거 — 스턴 걸린 상대 머리 위 별 + '2연속 압박' 표식 */
    if (d.fx === 'trigger') {
      ctx.save();
      ctx.globalAlpha = a * 0.9;
      ctx.fillStyle = hexA(col, 0.95);
      ctx.font = '900 ' + (7 * uiK()).toFixed(1) + 'px system-ui, sans-serif';
      ctx.textAlign = 'center';
      ctx.fillText('압박 ×2', g.x, g.y - s.y * 9.5);
      ctx.textAlign = 'left';
      ctx.restore();
    }
  }

  /* 오프사이드 트랩 — 최종 수비 라인을 가로지르는 점선 + 전진 화살표 */
  function ovOffside(d, a) {
    var col = d.color, b = blockOf('home');
    var wy = clamp(b.dfY, 3, WORLD_H - 3);
    var s = w2px(), i, p, list = [], g0, g1;
    /* 라인 자체는 drawTrapLine이 그린다 — 여기서는 '전진' 지시를 올린다 */
    for (i = 0; i < players.length; i++) {
      p = players[i];
      if (p.side !== 'home' || p.off || isGK(p) || !isDefGroup(p)) { continue; }
      list.push(p);
    }
    for (i = 0; i < list.length; i++) {
      p = list[i];
      g0 = scr(p.x, p.y);
      g1 = scr(p.x, clamp(p.y - 7.5, 2, WORLD_H - 2));
      arrowTo(g0.x, g0.y, g1.x, g1.y, hexA(col, 0.62 * a), 1.35, 4.6, null);
    }
    /* 라인 위에 흐르는 셰브런 — '한꺼번에 올린다' */
    var ly = wy, yy, xx;
    ctx.save();
    ctx.globalAlpha = a * 0.72;
    ctx.strokeStyle = hexA(col, 0.95);
    ctx.lineWidth = 1.3;
    for (i = 0; i < 5; i++) {
      yy = 16 + i * (WORLD_W - 32) / 4;
      var pt = scr(yy, ly);
      var pt2 = scr(yy, clamp(ly - 3.4, 1, WORLD_H - 1));
      arrowTo(pt2.x, pt2.y, pt.x, pt.y, hexA(col, 0.8 * a), 1.2, 4.0, null);
    }
    ctx.restore();
    /* 전진 폭 표시 — 라인과 현재 수비 위치의 갭 */
    var gA = scr(50, ly), gB = scr(50, ly - 7.5);
    ctx.save();
    ctx.globalAlpha = a * 0.4;
    ctx.strokeStyle = hexA(col, 0.9);
    ctx.lineWidth = 1;
    ctx.setLineDash([2, 3]);
    ctx.beginPath(); ctx.moveTo(gA.x, gA.y); ctx.lineTo(gB.x, gB.y); ctx.stroke();
    ctx.setLineDash([]);
    ctx.restore();
  }

  /* 침투/스루패스 — 윙어·공격수의 하프스페이스·뒷공간 침투 화살표 */
  function ovRuns(d, a) {
    var col = d.color, i, p, list = [], g1, g2, inward, depth, tw2, td2, ang2;
    /* v72 — 이 레이어는 ctx.scale(cam.z) 안에서 그려지므로 월드 단위 두께는 화면에서 cam.z 배가 된다.
       선 두께·화살촉·점선을 '화면 px' 기준으로 고정해 어떤 줌에서도 가볍게 보이게 한다. */
    var zk = 1 / Math.max(1, cam.z);
    for (i = 0; i < players.length; i++) {
      p = players[i];
      if (p.side !== 'home' || p.off || isGK(p)) { continue; }
      if (!(isFwdGroup(p) || isWingerPos(p) || p.pos === 'AM')) { continue; }
      list.push(p);
    }
    for (i = 0; i < list.length && i < 3; i++) {
      p = list[i];
      inward = p.x < 50 ? 1 : -1;
      depth = d.fx === 'through' ? 15 : (d.fx === 'false9' || d.fx === 'counter' ? 12 : 8.5);
      /* v72 — 화살표가 선수 얼굴 위를 덮지 않게: 출발점을 발끝 앞(2.2 월드)으로 내리고,
         불투명도 0.88 → 0.46 · 두께는 화면 1.25px(×1/cam.z)로 가볍게. 시야를 가리지 않는다. */
      tw2 = clamp(p.x + inward * (d.fx === 'through' ? 5.5 : 4.2), 4, 96);
      td2 = clamp(p.y - depth, 3, WORLD_H - 3);
      ang2 = Math.atan2(td2 - p.y, tw2 - p.x);
      g1 = scr(p.x + Math.cos(ang2) * 2.2, p.y + Math.sin(ang2) * 2.2);
      g2 = scr(tw2, td2);
      arrowTo(g1.x, g1.y, g2.x, g2.y, hexA(col, 0.46 * a), 1.25 * zk, 5.0 * zk, d.fx === 'through' ? [5 * zk, 4 * zk] : null);
      /* 도착 지점 표적 — 실선 하나 + 점선 하나(예전의 굵은 이중 링은 얼굴을 덮었다) */
      ctx.save();
      ctx.globalAlpha = a * 0.42;
      ctx.strokeStyle = hexA(col, 0.9);
      ctx.lineWidth = 0.9 * zk;
      ctx.beginPath(); ctx.ellipse(g2.x, g2.y, 5.2 * zk, 2.4 * zk, 0, 0, TAU); ctx.stroke();
      ctx.globalAlpha = a * 0.24;
      ctx.setLineDash([2 * zk, 3 * zk]);
      ctx.beginPath(); ctx.ellipse(g2.x, g2.y, 8.4 * zk, 3.9 * zk, 0, 0, TAU); ctx.stroke();
      ctx.setLineDash([]);
      ctx.restore();
    }
    if (d.fx === 'through') {
      /* 수비 라인 뒤 공간을 가로지르는 점선 */
      var block = blockOf('away');
      var ly = clamp(block.dfY, 4, WORLD_H - 4);
      var l1 = scr(0, ly), l2 = scr(WORLD_W, ly);
      ctx.save();
      ctx.globalAlpha = a * 0.22;
      ctx.strokeStyle = hexA(col, 0.9);
      ctx.lineWidth = 1.0 * zk;
      ctx.setLineDash([5 * zk, 6 * zk]);
      ctx.beginPath(); ctx.moveTo(l1.x, l1.y); ctx.lineTo(l2.x, l2.y); ctx.stroke();
      ctx.setLineDash([]);
      ctx.restore();
    }
  }

  /* 티키타카/빌드업 — 볼 소유자와 가까운 동료 사이의 전술 삼각 패스 연결선 */
  function ovTriangle(d, a) {
    var col = d.color, c = ball.carrier, i, p, list = [];
    var cxw, cyw;
    if (c && c.side === 'home') { cxw = c.x; cyw = c.y; }
    else { cxw = ball.x; cyw = ball.y; }
    for (i = 0; i < players.length; i++) {
      p = players[i];
      if (p.side !== 'home' || p.off || isGK(p)) { continue; }
      list.push({ p: p, dd: Math.hypot(p.x - cxw, p.y - cyw) });
    }
    list.sort(function (u, v) { return u.dd - v.dd; });
    var nodes = [{ x: cxw, y: cyw }];
    for (i = 0; i < list.length && nodes.length < 3; i++) { nodes.push({ x: list[i].p.x, y: list[i].p.y }); }
    if (nodes.length < 2) { return; }
    var gs = [], k;
    for (i = 0; i < nodes.length; i++) { gs.push(scr(nodes[i].x, nodes[i].y)); }
    ctx.save();
    ctx.strokeStyle = hexA(col, 0.78 * a);
    ctx.lineWidth = 1.6;
    ctx.setLineDash([6, 5]);
    ctx.lineDashOffset = -simTime * 20;
    ctx.beginPath();
    for (i = 0; i < gs.length; i++) {
      k = (i + 1) % gs.length;
      ctx.moveTo(gs[i].x, gs[i].y);
      ctx.lineTo(gs[k].x, gs[k].y);
    }
    ctx.stroke();
    ctx.setLineDash([]);
    /* 변을 따라 흐르는 패스 점 — '공이 도는' 느낌 */
    ctx.fillStyle = hexA(col, 0.95);
    for (i = 0; i < gs.length; i++) {
      k = (i + 1) % gs.length;
      var ph = (simTime * 0.55 + i * 0.33) % 1;
      var px = gs[i].x + (gs[k].x - gs[i].x) * ph;
      var py = gs[i].y + (gs[k].y - gs[i].y) * ph;
      ctx.beginPath(); ctx.arc(px, py, 1.9, 0, TAU); ctx.fill();
    }
    /* 꼭짓점 마커 */
    ctx.globalAlpha = a * 0.9;
    for (i = 0; i < gs.length; i++) {
      ctx.beginPath(); ctx.arc(gs[i].x, gs[i].y, 2.6, 0, TAU);
      ctx.fillStyle = hexA(col, 0.9); ctx.fill();
    }
    ctx.restore();
  }

  /* 중거리 슛 — 슈터 앞 슈팅 사거리 아크 + 골문 조준선 */
  function ovLongshot(d, a) {
    var col = d.color, sh = cardAce['longshot'], i, p, best = null, bd = 999;
    if (!sh || sh.off) {
      for (i = 0; i < players.length; i++) {
        p = players[i];
        if (p.side !== 'home' || p.off || isGK(p)) { continue; }
        var dy = Math.abs(p.y - 0);
        if (dy < bd) { bd = dy; best = p; }
      }
      sh = best;
    }
    if (!sh) { return; }
    var gs = scr(sh.x, sh.y), gm = scr(50, 1.5), s = w2px();
    ctx.save();
    ctx.globalAlpha = a * 0.95;
    ctx.strokeStyle = hexA(col, 0.95);
    ctx.lineWidth = 1.9;
    ctx.beginPath();
    ctx.ellipse(gs.x, gs.y, s.x * 19, s.y * 19 * 0.5, 0, -1.15, 1.15);
    ctx.stroke();
    ctx.globalAlpha = a * 0.5;
    ctx.setLineDash([4, 5]);
    ctx.beginPath(); ctx.ellipse(gs.x, gs.y, s.x * 13, s.y * 13 * 0.5, 0, -1.05, 1.05); ctx.stroke();
    ctx.setLineDash([]);
    ctx.restore();
    /* 조준선 + 골문 크로스헤어 */
    arrowTo(gs.x, gs.y, gm.x, gm.y + s.y * 1.6, hexA(col, 0.5 * a), 1.2, 5.4, [3, 5]);
    ctx.save();
    ctx.globalAlpha = a * 0.95;
    ctx.strokeStyle = hexA('#ffe28a', 0.95);
    ctx.lineWidth = 1.3;
    ctx.beginPath(); ctx.arc(gm.x, gm.y + s.y * 1.6, 4.2 + Math.sin(simTime * 5) * 1.1, 0, TAU); ctx.stroke();
    ctx.beginPath();
    ctx.moveTo(gm.x - 7, gm.y + s.y * 1.6); ctx.lineTo(gm.x + 7, gm.y + s.y * 1.6);
    ctx.moveTo(gm.x, gm.y + s.y * 1.6 - 7); ctx.lineTo(gm.x, gm.y + s.y * 1.6 + 7);
    ctx.stroke();
    ctx.restore();
  }

  /* 원톱 고립 — 상대 최전방 공격수 주변 포위/차단 링 */
  function ovIsolate(d, a) {
    var col = d.color, tgt = null, best = -1, i, p;
    for (i = 0; i < players.length; i++) {
      p = players[i];
      if (p.side !== 'away' || p.off || isGK(p)) { continue; }
      var pr = progressOf('away', p.y);
      if (pr > best) { best = pr; tgt = p; }
    }
    if (!tgt) { return; }
    var g = scr(tgt.x, tgt.y), s = w2px(), k, ang;
    ctx.save();
    ctx.globalAlpha = a * 0.9;
    ctx.strokeStyle = hexA(col, 0.95);
    ctx.lineWidth = 1.5;
    ctx.beginPath(); ctx.ellipse(g.x, g.y, s.x * (7.5 + Math.sin(simTime * 4) * 0.7), s.y * (7.5 + Math.sin(simTime * 4) * 0.7) * 0.45, 0, 0, TAU); ctx.stroke();
    /* 4방향 차단 브래킷 */
    for (k = 0; k < 4; k++) {
      ang = k * Math.PI / 2 + Math.PI / 4;
      var bx = g.x + Math.cos(ang) * s.x * 9.2, by = g.y + Math.sin(ang) * s.y * 9.2 * 0.45;
      ctx.beginPath();
      ctx.moveTo(bx - 3.2, by - 3.2); ctx.lineTo(bx + 3.2, by + 3.2);
      ctx.moveTo(bx + 3.2, by - 3.2); ctx.lineTo(bx - 3.2, by + 3.2);
      ctx.stroke();
    }
    ctx.globalAlpha = a * 0.72;
    ctx.fillStyle = hexA(col, 0.9);
    ctx.font = '900 ' + (7 * uiK()).toFixed(1) + 'px system-ui, sans-serif';
    ctx.textAlign = 'center';
    ctx.fillText('고립', g.x, g.y - s.y * 10.5);
    ctx.textAlign = 'left';
    ctx.restore();
  }

  /* 템포/일갈 — 전원 스피드·사기 상승 파동 */
  function ovWave(d, a) {
    var col = d.color, sx = 0, sy = 0, n = 0, i, p;
    for (i = 0; i < players.length; i++) {
      p = players[i];
      if (p.side !== 'home' || p.off) { continue; }
      sx += p.x; sy += p.y; n++;
    }
    if (!n) { return; }
    sx /= n; sy /= n;
    var g = scr(sx, sy), s = w2px(), k, ph;
    ctx.save();
    for (k = 0; k < 3; k++) {
      ph = (simTime * 0.55 + k / 3) % 1;
      ctx.globalAlpha = a * 0.55 * (1 - ph);
      ctx.strokeStyle = hexA(col, 0.95);
      ctx.lineWidth = 1.6;
      ctx.beginPath();
      ctx.ellipse(g.x, g.y, s.x * (6 + ph * 30), s.y * (6 + ph * 30) * 0.5, 0, 0, TAU);
      ctx.stroke();
    }
    ctx.restore();
    /* 각 선수 위로 솟는 상승 화살표 */
    for (i = 0; i < players.length; i++) {
      p = players[i];
      if (p.side !== 'home' || p.off) { continue; }
      var gs2 = scr(p.x, p.y);
      var ph2 = (simTime * 1.4 + (i % 4) * 0.25) % 1;
      ctx.save();
      ctx.globalAlpha = a * 0.5 * (1 - ph2);
      ctx.strokeStyle = hexA(col, 0.95);
      ctx.lineWidth = 1.2;
      var ay = gs2.y - 6 - ph2 * 9;
      ctx.beginPath();
      ctx.moveTo(gs2.x - 2.6, ay + 2.4); ctx.lineTo(gs2.x, ay); ctx.lineTo(gs2.x + 2.6, ay + 2.4);
      ctx.stroke();
      ctx.restore();
    }
  }

  /* 세트피스 — 목표 지점 조준 링 */
  function ovSetpiece(d, a) {
    var col = d.color, atk = play.atkSide || 'home';
    var ty = attackGoalY(atk) - goalDir(atk) * 16;
    var g = scr(50, ty), s = w2px(), k, ang;
    ctx.save();
    ctx.globalAlpha = a * 0.9;
    ctx.strokeStyle = hexA(col, 0.95);
    ctx.lineWidth = 1.5;
    ctx.beginPath(); ctx.ellipse(g.x, g.y, s.x * 8.5, s.y * 8.5 * 0.45, 0, 0, TAU); ctx.stroke();
    ctx.setLineDash([3, 4]);
    ctx.beginPath(); ctx.ellipse(g.x, g.y, s.x * 4.2, s.y * 4.2 * 0.45, 0, 0, TAU); ctx.stroke();
    ctx.setLineDash([]);
    for (k = 0; k < 6; k++) {
      ang = k * TAU / 6 + simTime * 0.7;
      ctx.beginPath();
      ctx.moveTo(g.x + Math.cos(ang) * s.x * 9.2, g.y + Math.sin(ang) * s.y * 9.2 * 0.45);
      ctx.lineTo(g.x + Math.cos(ang) * s.x * 10.6, g.y + Math.sin(ang) * s.y * 10.6 * 0.45);
      ctx.stroke();
    }
    ctx.restore();
    arrowTo(g.x, g.y, g.x, g.y - s.y * 12, hexA(col, 0.45 * a), 1.2, 5, [4, 4]);
  }

  /* 실제 경기 공 — v38b: 픽셀 사각형 대신 **선명한 클래식 흰 축구공**.
     예전(v30)엔 지름 16px 안에 6×6 검은 사각형 4개 + 외곽선 24칸을 찍어 공이
     시커멓게 뭉개졌다. 지금은 밝은 원형 바디(위가 밝은 구(球) 그라데이션) +
     얇은 진초록 외곽선 + 반지름에 비례하는 가운데 오각형·이음새 + 입체 하이라이트로
     잔디(짙은 초록)·그림자 위에서도 또렷하게 하얗게 뜬다. 무늬는 공이 구르는
     위치에 따라 함께 돌아간다(별도 상태 없이 좌표에서 유도). */
  function ballPenta(cx, cy, rad, rot) {
    ctx.beginPath();
    for (var k = 0; k < 5; k++) {
      var an = rot - Math.PI / 2 + k * TAU / 5;
      var px2 = cx + Math.cos(an) * rad, py2 = cy + Math.sin(an) * rad;
      if (k === 0) { ctx.moveTo(px2, py2); } else { ctx.lineTo(px2, py2); }
    }
    ctx.closePath();
    ctx.fill();
  }

  /* v97b ① — 화면에 실제로 그려지는 공 반지름(최소 3.4×uiK). 이름표를 공 아래로 비켜 놓을 때
     같은 값을 써야 "그려진 공"과 "그려진 이름표"가 겹치지 않는다. */
  function ballDrawR() { return Math.max(3.4 * uiK(), ballAirLook().r); }
  /* v97b ① — 공 소유자 이름표는 공을 다 그린 뒤(공보다 위) 한 번만 그린다 */
  var carrierPlate = null;
  var v97bt = { plate: null, ball: null, moved: 0 };

  function drawMatchBall(x, y, r, groundY) {
    var hot = ball.kind === 'shot';
    var airborne = ball.z > 0.05;
    var gy = (groundY == null ? y + r * 1.02 : groundY);
    /* 바닥 그림자 — 공중에 뜨면 draw()가 고도 비례 그림자를 따로 그린다(중복 방지) */
    if (!airborne || groundY == null) {
      ctx.save();
      var gg = ctx.createRadialGradient(x, gy, 0, x, gy, Math.max(1.6, r * 1.02));
      gg.addColorStop(0, 'rgba(8,26,17,0.52)');
      gg.addColorStop(0.62, 'rgba(8,26,17,0.34)');
      gg.addColorStop(1, 'rgba(8,26,17,0)');
      ctx.fillStyle = gg;
      ctx.beginPath();
      ctx.ellipse(x, gy + r * 0.02, r * 0.98, r * 0.40, 0, 0, Math.PI * 2);
      ctx.fill();
      ctx.restore();
    }
    var R = Math.max(3.4 * uiK(), r);   /* v70 — 최소 반지름도 화면 배율에 맞춘다(중계뷰 2.1) */
    /* v50 ② — 구르는 방향·속도·커브에 따라 실제로 도는 무늬 (좌표 유도 → 회전각 누적) */
    var spin = (ball.rot || 0);
    /* v83 — 슛은 주횫색 불꽃이 아니라 흰 빛무리만 두고, 속도 잔상(drawShotTrail)이 꼬리를 만든다 */
    if (hot) {
      ctx.save();
      var hg = ctx.createRadialGradient(x, y, R * 0.35, x, y, R * 1.9);
      hg.addColorStop(0, 'rgba(255,255,255,0.34)');
      hg.addColorStop(1, 'rgba(236,250,255,0)');
      ctx.fillStyle = hg;
      ctx.beginPath(); ctx.arc(x, y, R * 1.9, 0, Math.PI * 2); ctx.fill();
      ctx.restore();
    }
    ctx.save();
    /* ① 바디 — 위·왼쪽이 밝고 아래가 살짝 가라앉는 공 */
    var bg = ctx.createRadialGradient(x - R * 0.34, y - R * 0.40, R * 0.10, x, y, R * 1.04);
    bg.addColorStop(0, '#ffffff');
    bg.addColorStop(0.52, '#f7fbf3');
    bg.addColorStop(1, '#c9d7c6');
    ctx.beginPath(); ctx.arc(x, y, R, 0, TAU);
    ctx.fillStyle = bg; ctx.fill();
    /* ② 얇은 외곽선 — 밝은 잔디·그림자 위에서도 윤곽이 선다 */
    ctx.lineWidth = Math.max(0.55, R * 0.12);
    ctx.strokeStyle = 'rgba(15,36,25,0.88)';
    ctx.stroke();
    /* ③ 무늬 — 공 안쪽만 보이게 클립해 그린다 */
    ctx.save();
    ctx.beginPath(); ctx.arc(x, y, R * 0.90, 0, TAU); ctx.clip();
    /* 가운데 오각형 (작은 공에서는 이것만) — v72: 공이 작아져 무늬가 '검은 점'처럼 보이지 않게
       크기 0.38 → 0.26 · 농도 0.90 → 0.80 으로 줄여 흰 공으로 읽히게 했다. */
    ctx.fillStyle = 'rgba(19,42,30,0.80)';
    var cr = R * (R >= 6 ? 0.32 : 0.22);
    ballPenta(x, y, cr, spin);
    if (R < 6.2) {
      /* v83 — 모바일 844×390(R ≈ 4~5px)에서 가운데 점 하나만 찍혀 눈알처럼 보이던 문제.
         중심 오각형 둘레에 **회전각(spin)을 따라 도는 작은 패널 2개**와 이음새 2줄을 더해,
         공이 작아도 구르는 게 눈에 읽히는 심플한 무늬로 그린다. */
      ctx.fillStyle = 'rgba(22,46,33,0.60)';
      for (var pk = 0; pk < 3; pk++) {
        var pak = spin + pk * TAU / 3 + 0.4;
        ctx.beginPath();
        ctx.arc(x + Math.cos(pak) * R * 0.64, y + Math.sin(pak) * R * 0.64, Math.max(0.42, R * 0.155), 0, TAU);
        ctx.fill();
      }
    }
    if (R >= 6.2) {
      /* 이음새 5줄 → 가장자리 오각형 조각 */
      ctx.strokeStyle = 'rgba(22,46,33,0.66)';
      ctx.lineWidth = Math.max(0.7, R * 0.09);
      for (var k = 0; k < 5; k++) {
        var a = spin + k * TAU / 5;
        ctx.beginPath();
        ctx.moveTo(x + Math.cos(a) * cr, y + Math.sin(a) * cr);
        ctx.lineTo(x + Math.cos(a) * R * 1.1, y + Math.sin(a) * R * 1.1);
        ctx.stroke();
      }
      ctx.fillStyle = 'rgba(19,42,30,0.86)';
      for (k = 0; k < 5; k++) {
        var a3 = spin + k * TAU / 5 + TAU / 10;
        ballPenta(x + Math.cos(a3) * R * 1.02, y + Math.sin(a3) * R * 1.02, R * 0.30, a3);
      }
    }
    ctx.restore();
    /* ④ 입체 하이라이트 — 왼쪽 위 작은 점 */
    ctx.fillStyle = 'rgba(255,255,255,0.96)';
    ctx.beginPath();
    ctx.arc(x - R * 0.36, y - R * 0.42, Math.max(0.7, R * 0.18), 0, TAU);
    ctx.fill();
    ctx.restore();
    /* v83 — 공 위에 떠 있던 ▼ 마커는 걷어냈다. 공 자체(무늬·하이라이트·그림자)가 위치를 말한다. */
  }

  /* v10 — 패스 각(삼각 지원): 볼 소유자와 좌·우·앞 지원 선수를 얇은 점선으로 연결한다 */
  function drawSupportWeb() {
    var c = ball.carrier, list = play.supList, i, s, p0, p1, a;
    if (!c || !list || !list.length) { return; }
    var tf = TEAM_FX[c.side];
    p0 = scr(c.x, c.y);
    for (i = 0; i < list.length; i++) {
      s = list[i];
      if (!s || s.off || !(s.supportT > 0)) { continue; }
      p1 = scr(s.x, s.y);
      a = clamp(s.supportT / 0.9, 0, 1);
      ctx.save();
      ctx.globalAlpha = 0.16 + a * 0.20;
      ctx.strokeStyle = tf.ring2;
      ctx.lineWidth = 1.1;
      ctx.setLineDash([3, 5]);
      ctx.beginPath();
      ctx.moveTo(p0.x, p0.y - 3);
      ctx.lineTo(p1.x, p1.y - 3);
      ctx.stroke();
      ctx.setLineDash([]);
      /* 지원 선수 발밑 작은 표식 */
      ctx.globalAlpha = 0.30 + a * 0.35;
      ctx.beginPath();
      ctx.ellipse(p1.x, p1.y + 1, SPR_H * 0.20, SPR_H * 0.08, 0, 0, Math.PI * 2);
      ctx.stroke();
      ctx.restore();
    }
  }

  function drawPressZone() {
    if (buffOf('press') <= 0) { return; }
    var pc = pressConfig('home');
    var c = scr(ball.x, ball.y);
    var _s = w2px();
    var rx = ISO.on ? pc.radius * _s.x : pc.radius * (field.w / WORLD_W) * 0.62;
    var ry = rx * (ISO.on ? ISO.tilt : 0.42);   /* v63b — 지면 원의 세로 반지름은 tilt 를 따라간다 */
    ctx.save();
    ctx.globalAlpha = 0.30;
    ctx.strokeStyle = '#ff9f8a';
    ctx.lineWidth = 1.3;
    ctx.setLineDash([5, 5]);
    ctx.beginPath();
    ctx.ellipse(c.x, c.y, rx, ry, 0, 0, Math.PI * 2);
    ctx.stroke();
    ctx.restore();
  }

  /* v15 — 부심 깃발 · 오프사이드 점선 라인 (패스 순간 2.8초 표시) */
  function drawOffsideLine() {
    if (flagShow.t <= 0) { return; }
    var a = clamp(flagShow.t / 2.8, 0, 1);
    var y = clamp(flagShow.y, 2, WORLD_H - 2);
    var l = scr(0, y), r = scr(WORLD_W, y);
    ctx.save();
    ctx.globalAlpha = 0.25 + a * 0.6;
    ctx.strokeStyle = '#ffd85a';
    ctx.lineWidth = 1.8;
    if (ctx.setLineDash) { ctx.setLineDash([7, 5]); }
    ctx.beginPath();
    ctx.moveTo(l.x, l.y);
    ctx.lineTo(r.x, r.y);
    ctx.stroke();
    if (ctx.setLineDash) { ctx.setLineDash([]); }
    ctx.globalAlpha = 0.35 + a * 0.65;
    ctx.fillStyle = 'rgba(8,20,16,0.72)';
    var lx = l.x + (r.x - l.x) * (flagShow.side === 'home' ? 0.08 : 0.92), ly = l.y - 9 * uiK();
    roundRect(lx - 30 * uiK(), ly - 9 * uiK(), 60 * uiK(), 14 * uiK(), 6 * uiK()); ctx.fill();
    ctx.fillStyle = '#ffd85a';
    ctx.font = '900 ' + (8.5 * uiK()).toFixed(1) + 'px system-ui, sans-serif';
    ctx.textAlign = 'center';
    ctx.fillText('🚩 오프사이드 라인', lx, ly + 2);
    ctx.textAlign = 'left';
    ctx.restore();
  }

  /* v18 ③ — 오프사이드 트랩이 살아 있는 동안 4백의 일자 하이 라인을 점선으로 표시한다
     (카드가 바뀜에도 라인이 유지되는 것을 눈으로 확인할 수 있게) */
  function drawTrapLine() {
    if (buffOf('offside') <= 0) { return; }
    var b = blockOf('home');
    var y = clamp(b.dfY, 2, WORLD_H - 2);
    var l = scr(0, y), r = scr(WORLD_W, y);
    ctx.save();
    ctx.globalAlpha = 0.40;
    ctx.strokeStyle = '#9fd8ff';
    ctx.lineWidth = 1.6;
    if (ctx.setLineDash) { ctx.setLineDash([9, 6]); }
    ctx.beginPath();
    ctx.moveTo(l.x, l.y);
    ctx.lineTo(r.x, r.y);
    ctx.stroke();
    if (ctx.setLineDash) { ctx.setLineDash([]); }
    ctx.globalAlpha = 0.9;
    ctx.fillStyle = '#9fd8ff';
    ctx.font = '900 ' + (8 * uiK()).toFixed(1) + 'px system-ui, sans-serif';
    ctx.textAlign = 'center';
    ctx.fillText('🚩 오프사이드 트랩 · 일자 하이 라인', l.x + (r.x - l.x) * 0.5, l.y - 5 * uiK());
    ctx.textAlign = 'left';
    ctx.restore();
  }

  /* v71 — 패스 예고선을 다듬었다. v70까지는 2.6배 줌 위에서 선폭 2.2 · 점선 7/5 · 화살촉 6px 가
     그대로 확대돼(화면 6~16px) 잔디 위에 굵은 막대처럼 얹혔다. 이제 선은 얇게, 점선은 짧고 촘촘하게,
     끝은 작은 화살촉 + 도착 지점 점 하나로 끝나 '공이 어디로 갈지'만 읽힌다. */
  function drawPassLine() {
    var pl = play.passLine;
    /* v96 — 패스 예고선은 v96의 '궤적 줄기(실제로 지나온 길) + 리시브 링'이 대신한다.
       같은 목적지로 선이 둘 그어지면 화면이 지저분해져서, v96이 켜져 있으면 그리지 않는다. */
    if (V96.on && V96.trail) { return; }
    if (!pl || pl.t <= 0) { return; }
    var a = clamp(pl.t / pl.t0, 0, 1);
    var p1 = scr(pl.x1, pl.y1), p2 = scr(pl.x2, pl.y2);
    var x1 = p1.x, y1 = p1.y, x2 = p2.x, y2 = p2.y;
    var len = Math.hypot(x2 - x1, y2 - y1);
    if (len < 9) { return; }
    var ux = (x2 - x1) / len, uy = (y2 - y1) / len;
    var s0 = Math.min(len * 0.22, 9 * uiK());
    var s1 = Math.max(s0 + 4, len - 4 * uiK());
    var ax = x1 + ux * s0, ay = y1 + uy * s0;
    var bx = x1 + ux * s1, by = y1 + uy * s1;
    var bend = Math.min(7, len * 0.045) * clamp((len - 60) / 140, 0, 1);
    var mx = (ax + bx) / 2 - uy * bend, my = (ay + by) / 2 + ux * bend;
    ctx.save();
    ctx.globalAlpha = 0.32 + a * 0.42;
    var lg = ctx.createLinearGradient(ax, ay, bx, by);
    lg.addColorStop(0, 'rgba(255,255,255,0.05)');
    lg.addColorStop(0.30, hexA(pl.color, 0.85));
    lg.addColorStop(1, hexA(pl.color, 0.55));
    ctx.strokeStyle = lg;
    ctx.lineWidth = 1.15;
    ctx.lineCap = 'round';
    ctx.setLineDash([((2.6 + len * 0.008) * uiK()).toFixed(1), (3.4 * uiK()).toFixed(1)]);
    ctx.lineDashOffset = -(simTime * 34) % 100;
    ctx.beginPath();
    ctx.moveTo(ax, ay);
    ctx.quadraticCurveTo(mx, my, bx, by);
    ctx.stroke();
    ctx.setLineDash([]);
    ctx.globalAlpha = 0.40 + a * 0.45;
    ctx.strokeStyle = pl.color;
    ctx.lineWidth = 1.0;
    ctx.beginPath();
    ctx.arc(x2, y2, 3.0 * uiK(), 0, TAU);
    ctx.stroke();
    ctx.fillStyle = hexA(pl.color, 0.9);
    ctx.beginPath();
    ctx.arc(x2, y2, 0.9 * uiK(), 0, TAU);
    ctx.fill();
    var ang = Math.atan2(by - my, bx - mx);
    var hl = 4.2 * uiK();
    ctx.globalAlpha = 0.45 + a * 0.45;
    ctx.beginPath();
    ctx.moveTo(bx, by);
    ctx.lineTo(bx - hl * Math.cos(ang - 0.40), by - hl * Math.sin(ang - 0.40));
    ctx.moveTo(bx, by);
    ctx.lineTo(bx - hl * Math.cos(ang + 0.40), by - hl * Math.sin(ang + 0.40));
    ctx.stroke();
    ctx.restore();
  }

  /* v49 ③ — 원투(2:1) 연계 궤적: 패서의 침투·리턴을 점선 화살표로 잇는다 */
  function drawOneTwoLine() {
    var ln = play.oneTwoLine;
    if (!ln || ln.t <= 0) { return; }
    var a = clamp(ln.t / (ln.t0 || 1.3), 0, 1);
    var p1 = scr(ln.x1, ln.y1), p2 = scr(ln.x2, ln.y2);
    ctx.save();
    ctx.globalAlpha = 0.35 + a * 0.55;
    ctx.strokeStyle = ln.ret ? '#ffd98a' : '#8ff0b6';
    ctx.shadowColor = ln.ret ? '#ffd98a' : '#8ff0b6';
    ctx.shadowBlur = 4;
    ctx.lineWidth = 2.0;
    ctx.setLineDash([4, 5]);
    ctx.beginPath();
    ctx.moveTo(p1.x, p1.y);
    ctx.lineTo(p2.x, p2.y);
    ctx.stroke();
    ctx.setLineDash([]);
    var ang = Math.atan2(p2.y - p1.y, p2.x - p1.x);
    ctx.beginPath();
    ctx.moveTo(p2.x, p2.y);
    ctx.lineTo(p2.x - 7 * Math.cos(ang - 0.42), p2.y - 7 * Math.sin(ang - 0.42));
    ctx.moveTo(p2.x, p2.y);
    ctx.lineTo(p2.x - 7 * Math.cos(ang + 0.42), p2.y - 7 * Math.sin(ang + 0.42));
    ctx.stroke();
    ctx.restore();
  }

  /* 슈팅·패스 궤적 — 공 발광 트레일 (v10: 슛은 더 길고 밝게)
     v33 — 잔상 좌표는 월드 (x, y, z)로 저장하고, 그릴 때마다 지금 카메라(scr)로 투영한다. */
  function drawShotTrail() {
    /* v83 — 잔상은 '슛'에만. 예전에는 패스·로빙볼에도 옅은 발광 점을 찍어, 궤적 위에
       흰 점이 여러 개 떠 '공이 여러 개'처럼 보였다(포켓리그 스토리는 슛에만 꼬리가 남는다). */
    if (ball.kind !== 'shot' || ball.trail.length < 3) { return; }
    var shooting = true;
    var i, t, pt, r;
    var longShot = ball.shot && ball.shot.long;
    /* 꼬리 길이 상한 — 슛이 화면을 가로질러도 긴 줄이 되지 않게 최근 16점만 */
    var t0 = Math.max(0, ball.trail.length - 16), tn = ball.trail.length - t0;
    /* v83 — 주황 불꽃 대신 **흰색/밝은 스피드 잔상(꼬리)**.
       포켓리그 스토리2처럼 가볍고 시원하게: 꼬리끝은 가늘고 투명하게, 공 쪽으로 갈수록 밝게.
       슛은 길고 밝은 흰 꼬리, 일반 패스·땅볼은 아주 옅은 미색 잔상만 남긴다. */
    for (i = t0; i < ball.trail.length; i++) {
      t = (i - t0 + 1) / tn;
      pt = scr(ball.trail[i].x, ball.trail[i].y);
      var y = pt.y - depthPx(ball.trail[i].z || 0);
      r = 2.6 + t * 3.6;
      ctx.beginPath();
      var gr = ctx.createRadialGradient(pt.x, y, 0, pt.x, y, r);
      gr.addColorStop(0, 'rgba(255,255,255,' + (0.66 * t * t).toFixed(3) + ')');
      gr.addColorStop(0.5, 'rgba(226,244,255,' + (0.26 * t * t).toFixed(3) + ')');
      gr.addColorStop(1, 'rgba(226,244,255,0)');
      ctx.fillStyle = gr;
      ctx.arc(pt.x, y, r, 0, Math.PI * 2);
      ctx.fill();
    }
    if (shooting) {
      /* 공 뒤로 이어지는 얇은 흰 꼬리선 — 잔상 점들을 하나로 꿴다(지그재그 없이 매끈하게) */
      ctx.save();
      ctx.strokeStyle = longShot ? 'rgba(255,255,255,0.52)' : 'rgba(255,255,255,0.38)';
      ctx.lineWidth = 1.15;
      ctx.lineCap = 'round';
      ctx.beginPath();
      for (i = t0; i < ball.trail.length; i++) {
        var pp = scr(ball.trail[i].x, ball.trail[i].y);
        var py = pp.y - depthPx(ball.trail[i].z || 0);
        if (i === t0) { ctx.moveTo(pp.x, py); } else { ctx.lineTo(pp.x, py); }
      }
      ctx.stroke();
      ctx.restore();
    }
  }

  /* ═════════════ v71 — 말풍선 기하 계산 (그리기·검증 공용) ═════════════
     v70까지는 둥근 모서리 반지름을 7px 고정으로 줬는데, 말풍선 높이는 5.7px였다.
     반지름이 높이의 절반(2.85)보다 크면 사각형 모서리 곡선이 안쪽으로 파고들어
     글자 양끝을 덮는다 — 스샷의 '↔ 사이드 전환!' · '↔ 전환 패스!' 가 양옆 [ ] 처럼
     잘려 보인 원인이다. v71은 ① 폰트를 먼저 정하고 그 폰트로 폭을 재며
     ② 좌우 패딩을 글자 크기에 비례해 넉넉히 주고 ③ 반지름을 높이의 절반 이하로 묶고
     ④ 화면보다 길면 폰트를 줄여 한 줄에 담는다. */
  var bubbleLog = [];                 /* QA — 최근 말풍선 기하 (잘림 판정 근거) */
  function bubbleFit(txt, uk) {
    var fs = clamp(SPR_H * 0.30 * txtScale(), 3.4 * uk, 8.8 * uk);
    var bh = Math.round(clamp(fs * 1.70, 6.4 * uk, 13 * uk));   /* v72: 1.78 → 1.70 (조금 더 컴팩트) */
    var padX = Math.max(8.2 * uk, fs * 1.02);
    var maxW = W - 8;
    var guard = 0;
    var tw = 0, bw = 0;
    for (guard = 0; guard < 5; guard++) {
      ctx.font = '900 ' + fs.toFixed(2) + 'px system-ui, -apple-system, sans-serif';
      tw = ctx.measureText(txt).width;
      bw = Math.max(bh * 1.85, tw + padX * 2);
      if (bw <= maxW || fs <= 2.4 * uk) { break; }
      fs *= clamp((maxW - padX * 2) / Math.max(1, tw), 0.55, 0.96);
    }
    var rad = Math.min(bh / 2, 3.0 * uk);
    /* 글자가 테두리에 닿는지 — 좌우 여백이 반지름보다 작으면 잘려 보인다 */
    var slack = (bw - tw) / 2 - rad;
    var m = { fs: fs, tw: tw, bh: bh, bw: bw, padX: padX, rad: rad, slack: slack, fits: bw <= maxW };
    if (bubbleLog.length < 60) {
      bubbleLog.push({ text: txt, fs: Math.round(fs * 100) / 100, tw: Math.round(tw * 10) / 10,
        bw: Math.round(bw * 10) / 10, padX: Math.round(padX * 10) / 10,
        rad: Math.round(rad * 10) / 10, slack: Math.round(slack * 10) / 10, fits: m.fits });
    }
    return m;
  }

  function drawBubble(p, px, py, sprH, extraUp, met) {
    var b = p.bubble;
    if (!b) { return; }
    var a = clamp(b.t / 0.35, 0, 1);
    var txt = b.text;
    ctx.save();
    ctx.globalAlpha = a;
    var uk = uiK();
    var m = met || bubbleFit(txt, uk);
    ctx.font = '900 ' + m.fs.toFixed(2) + 'px system-ui, -apple-system, sans-serif';
    ctx.textAlign = 'center';
    ctx.textBaseline = 'middle';
    var bh = m.bh, bw = m.bw, rad = m.rad;
    var rise = (1 - clamp(b.t / b.t0, 0, 1)) * 4 * uk;
    var below = false;
    /* v72 — 머리 위 여백을 6 → 11uk 로 늘려 얼굴·이름표를 가리지 않게 띄우고,
       배경을 반투명(0.92 → 0.74)하게 다듬었다. */
    var by = py - sprH - 11 * uk - rise - (extraUp || 0);
    if (by < 3) { by = py + 7 * uk + (extraUp || 0); below = true; }
    /* v71 — 화면 아래로 넘치면 위로 당긴다(하단에서 글자가 잘리던 문제) */
    if (by + bh > H - 2) { by = H - 2 - bh; }
    if (by < 2) { by = 2; }
    var bx = px - bw / 2;
    if (bx < 2) { bx = 2; }
    if (bx + bw > W - 2) { bx = W - 2 - bw; }
    ctx.fillStyle = 'rgba(5, 22, 18, 0.74)';
    roundRect(bx, by, bw, bh, rad);
    ctx.fill();
    ctx.strokeStyle = b.color;
    ctx.lineWidth = 0.9;
    roundRect(bx + 0.5, by + 0.5, bw - 1, bh - 1, Math.max(1, rad - 0.5));
    ctx.stroke();
    ctx.beginPath();
    if (below) {
      ctx.moveTo(px - 3.2, by);
      ctx.lineTo(px, by - 3.6);
      ctx.lineTo(px + 3.2, by);
    } else {
      ctx.moveTo(px - 3.2, by + bh);
      ctx.lineTo(px, by + bh + 3.6);
      ctx.lineTo(px + 3.2, by + bh);
    }
    ctx.closePath();
    ctx.fillStyle = 'rgba(5, 22, 18, 0.74)';
    ctx.fill();
    ctx.fillStyle = b.color;
    ctx.fillText(txt, bx + bw / 2, by + bh / 2 + 0.6);
    ctx.restore();
  }

  /* 선수 1명 — 원형 초상화 토큰 (팀 링 · GK 뱃지 · 피로 게이지 · 소유자 펄스 · 액션 탄) */
  /* ═════════════════════════════ v95 / v95b — 캐릭터 손맛·골 세리머니 ═════════════════════════════
     호진님: "좀 더 상용화 게임처럼 캐릭터 움직임과 손맛이 살아났으면" — 전적으로 맡김.
     **v95b (2026-12-05)** 호진님이 v95 화면을 보고 "몸 팔 다리는 지우자.. 저게 너는 더 좋아보이이냐?ㅋㅋ"
     → 몸통·어깨·반바지·양팔·양다리 렌더는 **V95.body = false** 로 끄고, 원래의 깔끔한
       원형 토큰(얼굴 + 팀 컬러 링)으로 돌아간다. v95의 **타격감(임팩트·잔디·쉐이크)과
       골 세리머니(동료 3명 합류)** 는 그대로 유지한다. 몸 코드는 지우지 않고 남겨,
       V95.body = true 한 줄(또는 DS.Match.qaV95Body(1))로 되살릴 수 있게 둔다.
     몸을 그릴 때의 설명(v95): 원형 얼굴 토큰(머리) 아래에 유니폼 몸통·어깨·양팔·양다리를 붙여,
     동그란 바둑알이 잔디를 미끄러지는 느낌을 없앤다. 몸은 머리 토큰보다 뒤에 그려져 토큰이 '얼굴'로 읽힌다.
       · 좌표계: 머리 중심 = (0,0), 단위 = 캔버스 px(카메라 줌 전). 발끝(지면) y = gy.
       · 달리기: p.phase(속도에 도는 위상)로 좌우 발을 번갈아 내딛고 팔을 반대로 흔든다.
       · 포즈: kick/pass(찬 발 앞으로) · tackle(몸을 눕혀 발 뻗기) · dive(몸통을 옆으로)
               · header/jump/acro(무릎 접기) · celebrate(두 팔 번쩍) · idle(숨쉬기)
       · 성능: 그라데이션·shadowBlur 없이 단색 6~8도형. 22명 × 매 프레임에도 가볍다. */
  var V95 = {
    on: true,
    body: false,        /* v95b — 몸·팔·다리 렌더 OFF(호진님 지시). true 면 v95 몸통 모션 */
    bodyK: 1.90,        /* 지면까지 = 0.96r(머리 아래) + 1.90r(몸통·다리) */
    hipK: 1.02,         /* 골반 높이 = 지면에서 1.02r (다리 길이) */
    shoulderK: 0.42,    /* 어깨 높이(머리 중심 기준) */
    strideK: 0.55,      /* 최대 보폭 */
    liftK: 0.45,        /* 발 들어올림 */
    armK: 0.36,         /* 팔 흔들림 */
    streakA: 0.34       /* 전력 질주 속도선 농도 */
  };
  var v95t = { body: 0, frames: 0, move: 0, sprint: 0, poses: {}, dust: 0, tap: 0, streak: 0, celeb: 0, impact: 0, dive: 0 };
  function v95PoseCount(name) { v95t.poses[name] = (v95t.poses[name] || 0) + 1; }
  /* v95b — 몸을 실제로 그리는가. 머리 토큰 위치·그림자·말풍선 높이가 전부 이 값을 따른다 */
  function v95BodyOn() { return !!(V95.on && V95.body); }

  /* 다리 한 줄 — 허벅지(피부)·정강이(양말)를 한 곡선으로, 끝에 부츠 */
  function v95Leg(hx, hy, fx, fy, sockCol, bootCol, r, face, skin, sockOn) {
    var mx = hx * 0.45 + fx * 0.55;
    var my = (hy + fy) * 0.5 - Math.abs(fx - hx) * 0.10;
    ctx.lineCap = 'round';
    ctx.strokeStyle = skin || '#f2c49b';
    ctx.lineWidth = Math.max(1.15, r * 0.235);
    ctx.beginPath();
    ctx.moveTo(hx, hy);
    ctx.quadraticCurveTo(mx, my, fx, fy);
    ctx.stroke();
    /* 양말 — 무릎 아래부터 발목까지 (거리에 따라 곡선 위 두 점을 잡는다) */
    var t0 = (sockOn == null ? 0.45 : sockOn);
    var ax = (1 - t0) * (1 - t0) * hx + 2 * (1 - t0) * t0 * mx + t0 * t0 * fx;
    var ay = (1 - t0) * (1 - t0) * hy + 2 * (1 - t0) * t0 * my + t0 * t0 * fy;
    /* 곡선을 t0 지점에서 잘라 낸 부분 곡선의 제어점 = (1-t0)·C + t0·B */
    var cx2 = (1 - t0) * mx + t0 * fx, cy2 = (1 - t0) * my + t0 * fy;
    ctx.strokeStyle = sockCol;
    ctx.lineWidth = Math.max(1.1, r * 0.225);
    ctx.beginPath();
    ctx.moveTo(ax, ay);
    ctx.quadraticCurveTo(cx2, cy2, fx, fy);
    ctx.stroke();
    ctx.fillStyle = bootCol;
    ctx.beginPath();
    ctx.ellipse(fx + face * r * 0.07, fy + r * 0.01, r * 0.155, r * 0.100, 0, 0, TAU);
    ctx.fill();
  }

  /* 팔 한 줄 — 어깨에서 팔꿈치를 거쳐 손까지, 위쪽은 소매(유니폼) */
  function v95Arm(sx, sy, hx, hy, r, skin, sleeve) {
    var ex = sx + (hx - sx) * 0.48, ey = sy + (hy - sy) * 0.52;
    ctx.lineCap = 'round';
    ctx.strokeStyle = skin;
    ctx.lineWidth = Math.max(1.0, r * 0.165);
    ctx.beginPath(); ctx.moveTo(sx, sy); ctx.quadraticCurveTo(ex, ey, hx, hy); ctx.stroke();
    ctx.strokeStyle = sleeve;
    ctx.lineWidth = Math.max(1.1, r * 0.215);
    ctx.beginPath(); ctx.moveTo(sx, sy); ctx.lineTo(sx + (hx - sx) * 0.34, sy + (hy - sy) * 0.34); ctx.stroke();
    ctx.fillStyle = skin;
    ctx.beginPath(); ctx.arc(hx, hy, Math.max(0.65, r * 0.095), 0, TAU); ctx.fill();
  }

  /* 몸통·반바지·팔·다리 — drawPlayer 의 머리 원보다 먼저(뒤에) 그린다 */
  function v95Body(p, r, pose, t, tf, gk) {
    if (!v95BodyOn() || !(r > 1.2)) { return; }
    v95t.body += 1;
    v95PoseCount(pose);
    var gy = r * 0.96 + r * V95.bodyK;
    var hipY = gy - r * V95.hipK;
    var shY = r * V95.shoulderK;
    var spd = p.speed || 0;
    var spdK = clamp(spd / 15, 0, 1.25);
    var moving = !!p.moving && spd > 0.9;
    var ph = p.phase || 0;
    var face = p.facing || 1;
    var stride = 0, lift = 0, swing = 0, bob = 0, bodyRot = 0, pivotY = hipY;
    var armsUp = 0, armsOut = 0, tuck = 0;
    var celebrate = false, divePose = false, legsPose = false;
    var kickFwd = 0, kickUp = 0;

    /* 유니폼 톤 — GK는 골드, 필드는 팀 컬러(머리 링과 같은 색) */
    var shirt = gk ? '#f6c94a' : tf.ring;
    var shirtHi = gk ? '#ffe89a' : tf.ring2;
    var shorts = gk ? '#2a3646' : '#16283f';
    var skin = '#f2c49b';
    var sock = gk ? '#232b34' : '#eef3ea';
    var boot = '#111a20';

    if (moving) {
      stride = r * V95.strideK * (0.45 + 0.55 * spdK);
      lift = r * V95.liftK * (0.35 + 0.65 * spdK);
      swing = r * V95.armK * (0.40 + 0.60 * spdK);
      bob = -Math.abs(Math.sin(ph * 1.55)) * r * (p.sprint ? 0.12 : 0.07);
      v95t.move += 1;
      if (p.sprint) { v95t.sprint += 1; }
    } else {
      stride = r * 0.09;
      lift = 0;
      swing = r * 0.05;
      bob = Math.sin(t * 2.2 + ph * 0.4) * r * 0.035;      /* 서 있을 때 가벼운 호흡 */
    }

    if (pose === 'kick') {
      legsPose = true; kickFwd = face * r * 0.95; kickUp = r * 0.66; bodyRot = -face * 0.10;
    } else if (pose === 'pass') {
      legsPose = true; kickFwd = face * r * 0.62; kickUp = r * 0.36; bodyRot = -face * 0.06;
    } else if (pose === 'tackle') {
      legsPose = true; kickFwd = face * r * 1.02; kickUp = r * 0.14; bodyRot = face * 0.30; pivotY = hipY - r * 0.30;
    } else if (pose === 'dive') {
      divePose = true;
      var dk = clamp(1 - (p.diveT || 0) / 0.7, 0, 1);
      var dd = p.diveDir || 1;
      bodyRot = dd * (0.45 + 0.95 * Math.sin(dk * Math.PI));
      pivotY = r * 1.05;
      armsOut = dd;
      v95t.dive += 1;
    } else if (pose === 'header' || pose === 'jump' || pose === 'acro') {
      tuck = r * 0.34; armsUp = 0.55;
    } else if (pose === 'celebrate') {
      celebrate = true; armsUp = 1; v95t.celeb += 1;
    } else if (pose === 'stun') {
      bodyRot = Math.sin(t * 9) * 0.10;
    }

    /* 다리 좌표 */
    var hipB = -r * 0.15, hipF = r * 0.15;
    var bfx, bfy, ffx, ffy;
    if (legsPose) {
      bfx = -face * r * 0.20; bfy = gy;
      ffx = kickFwd; ffy = gy - kickUp;
    } else if (divePose) {
      bfx = -armsOut * r * 0.80; bfy = gy - r * 0.10;
      ffx = -armsOut * r * 0.58; ffy = gy - r * 0.28;
    } else if (celebrate) {
      bfx = -r * 0.22; bfy = gy - r * 0.10;
      ffx = r * 0.22; ffy = gy - r * 0.18;
    } else {
      bfx = hipB * 0.45 + Math.sin(ph + Math.PI) * stride;
      bfy = gy - Math.max(0, Math.cos(ph + Math.PI)) * lift - tuck * 0.8;
      ffx = hipF * 0.45 + Math.sin(ph) * stride;
      ffy = gy - Math.max(0, Math.cos(ph)) * lift - tuck;
    }

    /* 팔 좌표 — 달리면 다리와 반대로 흔들린다 */
    var shXB = -r * 0.44, shXF = r * 0.44;
    var arB = -swing, arF = swing;
    var hbx, hby, hfx, hfy;
    if (armsUp >= 1) {              /* 세리머니 — 두 팔 번쩍 */
      hbx = -r * 0.92; hby = -r * 0.42;
      hfx = r * 0.92; hfy = -r * 0.42;
    } else if (armsOut) {           /* 다이빙 — 두 팔을 날아가는 쪽으로 */
      hbx = armsOut * r * 1.18; hby = r * 0.20;
      hfx = armsOut * r * 0.95; hfy = r * 0.46;
    } else if (armsUp > 0) {        /* 헤더·점프 — 팔을 들어 균형 */
      hbx = -r * 0.78; hby = -r * 0.10;
      hfx = r * 0.78; hfy = -r * 0.10;
    } else {
      hbx = shXB - r * 0.16 + arB;
      hby = shY + r * 0.86 - Math.max(0, Math.sin(ph + Math.PI)) * r * 0.14;
      hfx = shXF + r * 0.16 + arF;
      hfy = shY + r * 0.86 - Math.max(0, Math.sin(ph)) * r * 0.14;
    }

    ctx.save();
    if (bob) { ctx.translate(0, bob); }
    if (bodyRot) { ctx.translate(0, pivotY); ctx.rotate(bodyRot); ctx.translate(0, -pivotY); }

    /* 뒤쪽 팔 → 다리(뒤·앞) → 반바지 → 몸통 → 앞쪽 팔 순서로 겹친다 */
    v95Arm(shXB, shY + r * 0.20, hbx, hby, r, skin, shirt);
    v95Leg(hipB, hipY, bfx, bfy, sock, boot, r, face, skin);
    v95Leg(hipF, hipY, ffx, ffy, sock, boot, r, face, skin);

    /* 반바지 */
    ctx.fillStyle = shorts;
    roundRect(-r * 0.54, hipY - r * 0.30, r * 1.08, r * 0.56, r * 0.14);
    ctx.fill();

    /* 몸통 — 어깨가 넓고 허리로 좁아지는 유니폼. 반바지와 경계가 보이게 Jersey를 조금 짧게 */
    var sw2 = r * 0.62, hw2 = r * 0.50;
    ctx.beginPath();
    ctx.moveTo(-sw2, shY + r * 0.08);
    ctx.quadraticCurveTo(0, shY - r * 0.18, sw2, shY + r * 0.08);
    ctx.lineTo(hw2, hipY - r * 0.08);
    ctx.quadraticCurveTo(0, hipY + r * 0.02, -hw2, hipY - r * 0.08);
    ctx.closePath();
    ctx.fillStyle = shirt;
    ctx.fill();
    /* 몸통 테두리 — 잔디 위에서 몸이 또렷하게 떼어 보이게 */
    ctx.strokeStyle = 'rgba(6,20,16,0.55)';
    ctx.lineWidth = Math.max(0.55, r * 0.075);
    ctx.stroke();
    /* 어깨 하이라이트(유니폼 톤) */
    ctx.beginPath();
    ctx.moveTo(-sw2 * 0.92, shY + r * 0.14);
    ctx.quadraticCurveTo(0, shY - r * 0.08, sw2 * 0.92, shY + r * 0.14);
    ctx.strokeStyle = shirtHi;
    ctx.lineWidth = Math.max(0.7, r * 0.10);
    ctx.lineCap = 'round';
    ctx.stroke();

    v95Arm(shXF, shY + r * 0.20, hfx, hfy, r, skin, shirt);
    ctx.restore();
  }

  /* 전력 질주 속도선 — 진행 반대 방향으로 짧은 흰 선 3줄 (몸 뒤에) */
  function v95Streaks(p, r, g) {
    if (!V95.on || !p.moving || !p.sprint || isGK(p)) { return; }
    var vx = p.vx || 0, vy = p.vy || 0;
    if (Math.hypot(vx, vy) < 6) { return; }
    var g2 = scr(p.x - vx * 0.20, p.y - vy * 0.20);
    var dx = g.x - g2.x, dy = g.y - g2.y, L = Math.hypot(dx, dy);
    if (L < 0.3) { return; }
    dx /= L; dy /= L;
    var i, off, l0, l1;
    ctx.save();
    ctx.strokeStyle = 'rgba(236,255,246,0.9)';
    ctx.lineCap = 'round';
    for (i = 0; i < 3; i++) {
      off = (i - 1) * r * 0.36;
      l0 = r * (0.85 + i * 0.20);
      l1 = l0 + r * (1.15 + 0.45 * (0.5 + 0.5 * Math.sin(simTime * 22 + i * 1.7)));
      ctx.globalAlpha = V95.streakA * (0.55 + 0.45 * (i === 1 ? 1 : 0.6));
      ctx.lineWidth = Math.max(0.6, r * 0.095);
      /* v95b — 몸이 없으면 속도선도 토큰 높이(머리 중심)에 붙인다 */
      var skY = v95BodyOn() ? r * V95.bodyK * 0.55 : r * 0.80;
      ctx.beginPath();
      ctx.moveTo(g.x - dx * l0 - dy * off, g.y - dy * l0 + dx * off - skY);
      ctx.lineTo(g.x - dx * l1 - dy * off, g.y - dy * l1 + dx * off - skY);
      ctx.stroke();
    }
    ctx.restore();
    v95t.streak += 1;
  }

  /* ═════════════ v96 — 원형 토큰 그대로 'TV 중계' 연출 ═════════════
     호진님: "몸통 팔 다리보다 원형이라도 정말 축구보는 느낌이었으면 좋겠어 유저들이 눈으로 보더라도"
     — 몸은 v95b의 원형 토큰(얼굴 + 팀 컬러 링) 그대로 두고, 축구 중계가 쓰는 그래픽 언어로
     '누가 어디로 뛰고, 공이 지금 얼마나 떠서 어디로 가는지'를 눈으로 읽게 만든다.
       ① 방향 마커   : 링 바깥 작은 화살촉 — 달리면 진행 방향, 서 있으면 공(캐리어는 상대 골문) 쪽
       ② 공중볼 입체 : 공 살짝 확대 + 그림자 퍼짐/분리 + 바닥 고도 점선 타원(높을 때만, 옅게)
       ③ 패스 줄기   : 공이 실제로 지나온 궤적을 따라 은은한 점선 트레일(휘는 크로스·로빙도 그대로)
       ④ 리시브 링   : 받는 동료 발밑에 잠깐 번지는 타겟 링(도착 지점 예고)
       ⑤ 킥 아크     : 킥 순간 공 출발점에 차는 방향으로 스치는 반달 호
     모두 얇은 선·낮은 불투명도 — 22명이 뛰어도 화면이 지저분해지지 않게. */
  var V96 = {
    on: true,
    dir: true,          /* ① 방향 마커 */
    air: true,          /* ② 공중볼 고도 그래픽 */
    trail: true,        /* ③ 패스 줄기 */
    ring: true,         /* ④ 리시브 타겟 링 */
    arc: true,          /* ⑤ 킥 아크 */
    camK: V96_CAM_K,    /* ⑥ 중계 카메라 광각 계수 */
    dirGapK: 0.28,      /* 방향 마커 간격 = r × 이 값 (링 바로 바깥) */
    dirSizeK: 0.45,     /* 방향 마커 크기 = r × 이 값 */
    trailT0: 0.5,       /* 패스 줄기 잔광(초) */
    ringT0: 0.7         /* 리시브 링 지속(초) */
  };
  var v96t = {
    frames: 0, dir: 0, dirFrame: 0, dirMove: 0, dirIdle: 0,
    air: 0, airHi: 0, trail: 0, trailPts: 0, ring: 0, arc: 0,
    lastDir: [], lastArc: null, lastRing: null
  };
  var v96Flight = null;     /* {pts:[{x,y,z}], fade, kind} — 패스 궤적 줄기의 실제 이동 경로 */
  var v96Arcs = [];         /* 킥 아크(반달 호) — 짧게 스쳤다 사라진다 */
  var v96Recv = null;       /* 리시브 타겟 링 {p, x, y, t, t0, col} */

  /* ── ① 방향 마커 ──
     달리는 선수는 속도 벡터(화면 투영) 방향, 서 있는 선수는 공 쪽, 공을 몬 선수는 상대 골문 쪽.
     화면 좌표로 방향을 잡으므로 사선(아이소메트릭) 뷰에서도 링 위 정확한 위치에 붙는다. */
  function v96DirInfo(p) {
    var vx = p.vx || 0, vy = p.vy || 0;
    var sp = Math.hypot(vx, vy);
    var moving = !!(p.moving && sp > 1.6 && (p.speed || 0) > 0.9);
    var tx, ty, what;
    if (moving) { tx = p.x + vx; ty = p.y + vy; what = 'run'; }
    else if (ball.carrier === p) { tx = p.x; ty = attackGoalY(p.side); what = 'goal'; }
    else { tx = ball.x; ty = ball.y; what = 'ball'; }
    var a = scr(p.x, p.y), b = scr(tx, ty);
    var dx = b.x - a.x, dy = b.y - a.y;
    var ang = (Math.abs(dx) + Math.abs(dy) < 0.05)
      ? (p.side === 'home' ? -Math.PI / 2 : Math.PI / 2) : Math.atan2(dy, dx);
    return { ang: ang, moving: moving, speed: sp, aim: what, tx: tx, ty: ty };
  }

  function drawV96Dir(p, cx, cy, r, ringW, gk) {
    if (!V96.on || !V96.dir || !(r > 1.0)) { return; }
    var info = v96DirInfo(p);
    var carrier = ball.carrier === p;
    var rr = r + ringW + Math.max(0.7, r * V96.dirGapK);   /* 링 바로 바깥 */
    var sz = Math.max(1.25, r * V96.dirSizeK);
    ctx.save();
    ctx.translate(cx, cy);
    ctx.rotate(info.ang);
    /* 화살촉(노치형) — 가운데가 살짝 파인 삼각형이라 '어느 쪽'이 또렷하다 */
    ctx.beginPath();
    ctx.moveTo(rr + sz * 0.78, 0);
    ctx.lineTo(rr - sz * 0.34, -sz * 0.66);
    ctx.lineTo(rr - sz * 0.06, 0);
    ctx.lineTo(rr - sz * 0.34, sz * 0.66);
    ctx.closePath();
    ctx.globalAlpha = carrier ? 0.98 : 0.92;
    ctx.fillStyle = carrier ? '#ffe98a' : (gk ? '#ffe6a8' : '#f7fffb');
    ctx.fill();
    ctx.lineWidth = Math.max(0.4, sz * 0.22);
    ctx.strokeStyle = 'rgba(6,22,17,0.70)';
    ctx.stroke();
    ctx.restore();
    v96t.dir += 1;
    v96t.dirFrame += 1;
    if (info.moving) { v96t.dirMove += 1; } else { v96t.dirIdle += 1; }
    if (v96t.lastDir.length >= 6) { v96t.lastDir.shift(); }
    v96t.lastDir.push({ name: p.name, ang: Math.round(info.ang * 1000) / 1000, moving: info.moving,
      aim: info.aim, rr: Math.round(rr * 100) / 100, size: Math.round(sz * 100) / 100,
      ringOuter: Math.round((r + ringW) * 100) / 100, cx: Math.round(cx * 10) / 10, cy: Math.round(cy * 10) / 10 });
  }

  /* ── ② 공중볼 고도 그래픽 ──
     v83에서 걷어냈던 '가이드'를 되살리지 않고, 높이가 실제로 있을 때만 옅게: 바닥에 얇은
     점선 타원 + 그림자에서 공으로 올라가는 고도 점선 몇 개. 땅볼(z=0)에는 아무것도 없다. */
  function v96AirCue(bp, air) {
    if (!V96.on || !V96.air) { return; }
    var k = air.hiK;                                  /* 0 지면 · 1 높은 로빙 */
    if (k < 0.16) { return; }
    var a = clamp((k - 0.16) / 0.84, 0, 1);
    var uk = uiK();
    ctx.save();
    /* 바닥 고도 타원 — 높을수록 조금 넓고 진하다 */
    ctx.globalAlpha = 0.16 + 0.34 * a;
    ctx.strokeStyle = 'rgba(240,255,248,0.95)';
    ctx.lineWidth = Math.max(0.6, 0.9 * uk);
    ctx.setLineDash([2.1 * uk, 2.7 * uk]);
    ctx.lineDashOffset = -(simTime * 16) % 24;
    var rx = Math.max(2.2, air.srx * 0.90), ry = Math.max(1.1, air.sry * 0.90);
    ctx.beginPath();
    ctx.ellipse(bp.x, bp.y, rx, ry, 0, 0, TAU);
    ctx.stroke();
    ctx.setLineDash([]);
    /* 그림자 → 공 사이 고도 점선(위로 갈수록 옅게) */
    var zpx = air.zpx;
    if (zpx > 5.5) {
      var n = 4, i, t2, y2;
      for (i = 1; i <= n; i++) {
        t2 = i / (n + 0.55);
        y2 = bp.y - zpx * t2;
        ctx.globalAlpha = (0.50 * a) * (1 - t2 * 0.62);
        ctx.fillStyle = '#ffffff';
        ctx.beginPath();
        ctx.arc(bp.x, y2, Math.max(0.55, 0.85 * uk), 0, TAU);
        ctx.fill();
      }
    }
    ctx.restore();
    v96t.air += 1;
    if (a > 0.5) { v96t.airHi += 1; }
  }

  /* ── ③ 패스 줄기 — 공이 실제로 지나온 경로를 따라 은은한 점선 트레일 ── */
  function v96FlightStart() {
    v96Flight = { pts: [{ x: ball.x, y: ball.y, z: ball.z || 0 }], fade: 0, kind: ball.kind };
  }
  function v96FlightPush() {
    if (!v96Flight) { return; }
    if (ball.kind !== 'pass' && ball.kind !== 'contest') { return; }
    var pts = v96Flight.pts, last = pts[pts.length - 1];
    if (!last) { return; }
    if (Math.hypot(ball.x - last.x, ball.y - last.y) > 0.5) {
      pts.push({ x: ball.x, y: ball.y, z: ball.z || 0 });
      if (pts.length > 160) { pts.shift(); }
    }
    v96t.trailPts = pts.length;
  }
  function drawV96PassTrail() {
    if (!V96.on || !V96.trail) { return; }
    var f = v96Flight;
    if (!f || f.pts.length < 3) { return; }
    var a = 1 - clamp(f.fade / V96.trailT0, 0, 1);
    if (a <= 0.03) { return; }
    var i, n = f.pts.length, pt, sp, uk = uiK();
    var sc = [];
    for (i = 0; i < n; i++) {
      pt = f.pts[i];
      sp = scr(pt.x, pt.y);
      sc.push({ x: sp.x, y: sp.y - depthPx(pt.z || 0) });
    }
    var x0 = sc[0].x, y0 = sc[0].y, x1 = sc[n - 1].x, y1 = sc[n - 1].y;
    if (Math.hypot(x1 - x0, y1 - y0) < 6) { return; }
    ctx.save();
    ctx.lineCap = 'round';
    ctx.lineJoin = 'round';
    /* ① 넓고 옅은 빛줄기 — 잔디 위에 깔리는 중계 그래픽 */
    var lg = ctx.createLinearGradient(x0, y0, x1, y1);
    lg.addColorStop(0, 'rgba(226,255,240,0)');
    lg.addColorStop(0.35, 'rgba(226,255,240,' + (0.07 * a).toFixed(3) + ')');
    lg.addColorStop(1, 'rgba(236,255,246,' + (0.20 * a).toFixed(3) + ')');
    ctx.strokeStyle = lg;
    ctx.lineWidth = Math.max(1.8, 3.4 * uk);
    ctx.beginPath();
    v96Path(sc);
    ctx.stroke();
    /* ② 얇은 점선 코어 — 공 쪽으로 갈수록 밝고, 점선이 흐르며 진행 방향을 알린다 */
    var lg2 = ctx.createLinearGradient(x0, y0, x1, y1);
    lg2.addColorStop(0, 'rgba(255,255,255,0)');
    lg2.addColorStop(0.45, 'rgba(236,255,247,' + (0.30 * a).toFixed(3) + ')');
    lg2.addColorStop(1, 'rgba(255,255,255,' + (0.85 * a).toFixed(3) + ')');
    ctx.strokeStyle = lg2;
    ctx.lineWidth = Math.max(0.8, 1.10 * uk);
    ctx.setLineDash([(2.4 * uk).toFixed(2), (3.0 * uk).toFixed(2)]);
    ctx.lineDashOffset = -(simTime * 26) % 40;
    ctx.beginPath();
    v96Path(sc);
    ctx.stroke();
    ctx.setLineDash([]);
    ctx.restore();
    v96t.trail += 1;
  }
  /* 점들을 부드러운 곡선(중점 2차 베지어)으로 잇는다 — 궤적이 꺾여도 각이 지지 않는다 */
  function v96Path(sc) {
    var i, n = sc.length;
    ctx.moveTo(sc[0].x, sc[0].y);
    if (n === 1) { return; }
    for (i = 1; i < n - 1; i++) {
      ctx.quadraticCurveTo(sc[i].x, sc[i].y, (sc[i].x + sc[i + 1].x) / 2, (sc[i].y + sc[i + 1].y) / 2);
    }
    ctx.lineTo(sc[n - 1].x, sc[n - 1].y);
  }

  /* ── ④ 리시브 타겟 링 — 받는 동료 발밑(또는 크로스 낙하 지점)에 잠깐 ── */
  function v96RecvStart(p, tx, ty, col) {
    if (!V96.on || !V96.ring) { return; }
    if (!p && (tx == null || ty == null)) { return; }
    var x = (tx == null ? p.x : tx), y = (ty == null ? p.y : ty);
    v96Recv = { p: p || null, x: x, y: y,
      t: Math.max(V96.ringT0, ball.dur || 0), t0: Math.max(V96.ringT0, ball.dur || 0),
      col: col || '#d8ffe9' };
    v96t.lastRing = { name: p ? p.name : null, x: Math.round(x * 10) / 10, y: Math.round(y * 10) / 10 };
  }
  function drawV96RecvRing() {
    if (!V96.on || !V96.ring || !v96Recv) { return; }
    var rc = v96Recv;
    var p = rc.p;
    if (p && p.off) { return; }
    var gx = p ? p.x : rc.x, gy = p ? p.y : rc.y;
    var k = clamp(rc.t / rc.t0, 0, 1);          /* 1 → 0 */
    var a = Math.pow(k, 0.7);
    var g = scr(gx, gy);
    var base = Math.max(5.0, SPR_H * g.s * TOKEN_R) * tokenScale();
    var uk = uiK();
    var flat = ISO.on ? ISO.tilt : 0.46;
    var rr = base * (1.45 + (1 - k) * 0.70);
    ctx.save();
    /* 바깥 점선이 천천히 돌며 '여기로 온다'만 알린다 */
    ctx.globalAlpha = (0.20 + 0.34 * a);
    ctx.strokeStyle = rc.col;
    ctx.lineWidth = Math.max(0.7, 0.95 * uk);
    ctx.setLineDash([2.4 * uk, 2.8 * uk]);
    ctx.lineDashOffset = -(simTime * 22) % 26;
    ctx.beginPath();
    ctx.ellipse(g.x, g.y, rr * 1.22, rr * 1.22 * flat, 0, 0, TAU);
    ctx.stroke();
    ctx.setLineDash([]);
    /* 안쪽 얇은 실선 — 발밑에 붙는 조용한 링 */
    ctx.globalAlpha = (0.30 + 0.45 * a);
    ctx.lineWidth = Math.max(0.65, 0.85 * uk);
    ctx.beginPath();
    ctx.ellipse(g.x, g.y, rr, rr * flat, 0, 0, TAU);
    ctx.stroke();
    /* 중심 짧은 펄스 점 */
    ctx.globalAlpha = 0.55 * a;
    ctx.fillStyle = '#ffffff';
    ctx.beginPath();
    ctx.ellipse(g.x, g.y, Math.max(0.7, 0.85 * uk), Math.max(0.4, 0.55 * uk), 0, 0, TAU);
    ctx.fill();
    ctx.restore();
    v96t.ring += 1;
  }

  /* ── ⑤ 킥 아크 — 킥 순간 공 출발점에 차는 방향으로 스치는 반달 호 ── */
  function v96ArcStart(x0, y0, tx, ty, kind, power) {
    if (!V96.on || !V96.arc) { return; }
    var a0 = scr(x0, y0), a1 = scr(tx, ty);
    var dx = a1.x - a0.x, dy = a1.y - a0.y;
    if (Math.abs(dx) + Math.abs(dy) < 1.2) { return; }
    var col = kind === 'shot' ? '#fff2c0' : '#eafff2';
    v96Arcs.push({ x: x0, y: y0, ang: Math.atan2(dy, dx), t: 0, t0: kind === 'shot' ? 0.30 : 0.26,
      k: clamp(power || 1, 0.6, 2.2), col: col, kind: kind || 'pass' });
    if (v96Arcs.length > 8) { v96Arcs.shift(); }
    v96t.lastArc = { col: col, kind: kind || 'pass', ang: Math.round(Math.atan2(dy, dx) * 1000) / 1000 };
  }
  function drawV96Arcs() {
    if (!V96.on || !V96.arc) { return; }
    var i, j, arc, g, uk, t, a, span = 1.75, seg = 9;
    for (i = 0; i < v96Arcs.length; i++) {
      arc = v96Arcs[i];
      t = clamp(arc.t / arc.t0, 0, 1);
      a = (1 - t) * (1 - t);
      if (a <= 0.02) { continue; }
      g = scr(arc.x, arc.y);
      uk = uiK();
      var base = Math.max(5.6, SPR_H * g.s * TOKEN_R) * tokenScale();
      var R = base * (1.35 + t * 0.85 + 0.22 * arc.k);
      var a0 = arc.ang - span / 2;
      ctx.save();
      ctx.lineCap = 'round';
      /* 가운데가 두껍고 끝이 가는 반달 — '차는 방향'이 손에 잡힌다 */
      for (j = 0; j < seg; j++) {
        var u0 = j / seg, u1 = (j + 1) / seg;
        var mid = Math.abs((u0 + u1) / 2 - 0.5) * 2;
        var w = 1 - mid * 0.82;
        ctx.globalAlpha = a * (0.26 + 0.64 * w);
        ctx.strokeStyle = arc.col;
        ctx.lineWidth = Math.max(0.6, (0.75 + 1.35 * w) * uk);
        ctx.beginPath();
        ctx.arc(g.x, g.y, R, a0 + span * u0, a0 + span * u1 + 0.03);
        ctx.stroke();
      }
      /* 선두 끝점 작은 섬광 */
      ctx.globalAlpha = a * 0.85;
      ctx.fillStyle = '#ffffff';
      var tipA = a0 + span * clamp(t * 1.5, 0, 1);
      ctx.beginPath();
      ctx.arc(g.x + Math.cos(tipA) * R, g.y + Math.sin(tipA) * R, Math.max(0.55, 0.75 * uk), 0, TAU);
      ctx.fill();
      ctx.restore();
    }
    v96t.arc += 1;
  }

  /* 수명 — 시뮬레이션 dt 로 흐른다(일시정지·컷인 중에는 멈춘다) */
  function v96Step(dt) {
    if (!V96.on) { return; }
    var i;
    if (v96Recv) {
      v96Recv.t -= dt;
      if (v96Recv.t <= 0 || (v96Recv.p && (v96Recv.p.off || ball.carrier === v96Recv.p))) { v96Recv = null; }
    }
    for (i = v96Arcs.length - 1; i >= 0; i--) {
      v96Arcs[i].t += dt;
      if (v96Arcs[i].t >= v96Arcs[i].t0) { v96Arcs.splice(i, 1); }
    }
    if (v96Flight) {
      v96FlightPush();
      var flying = (ball.kind === 'pass' || ball.kind === 'contest') && !ball.carrier;
      if (flying) { v96Flight.fade = 0; }
      else {
        v96Flight.fade += dt;
        if (v96Flight.fade > V96.trailT0) { v96Flight = null; v96t.trailPts = 0; }
      }
    }
  }
  function v96ResetCounters() {
    v96t.dir = 0; v96t.dirFrame = 0; v96t.dirMove = 0; v96t.dirIdle = 0;
    v96t.air = 0; v96t.airHi = 0; v96t.trail = 0; v96t.ring = 0; v96t.arc = 0;
    v96t.lastDir = []; v96t.lastArc = null; v96t.lastRing = null;
    return true;
  }

  function drawPlayer(p) {
    var g = scr(p.x, p.y);
    var pose = poseOf(p);
    var tsc = tokenScale();
    var rBase = Math.max(5.6, SPR_H * g.s * TOKEN_R);   /* v14 기준 반지름 (축소 전) */
    var r = rBase * tsc;                                /* v30 중계뷰 0.87 — 간격·공간감 */
    var tf = TEAM_FX[p.side];
    var isCarrier = ball.carrier === p;
    var gk = isGK(p);
    var headRec = loadHead(p);
    var t = simTime;
    var hop = 0, tilt = 0, slide = 0, scale = 1;
    var PI2 = Math.PI * 2;
    var aceNow = false, afx;
    for (afx in cardAce) {
      if (cardAce.hasOwnProperty(afx) && (buffs[afx] || 0) > 0 && cardAce[afx] === p) { aceNow = true; break; }
    }

    /* ── v25 ② — 전술 오라(발밑) : 지금 이 선수를 움직이는 카드 색 ── */
    var aura = auraOf(p);
    if (aura) { drawGroundAura(g.x, g.y, r, aura); }

    /* ── v95 — 전력 질주 속도선(몸 뒤) + 발밑 잔상 ── */
    v95Streaks(p, r, g);
    /* ── v25 ② — 전력 질주·드라이브 모션 잔상 (v95: 머리 원 → 몸 전체 실루엣) ── */
    if (p.trail && p.trail.length && !gk) {
      var ti2, tr2, tg2, al2;
      var ghostY = v95BodyOn() ? r * (0.96 + V95.bodyK * 0.62) : r * 0.96;
      var ghostR = v95BodyOn() ? r * 1.02 : r;
      for (ti2 = 0; ti2 < p.trail.length; ti2++) {
        tr2 = p.trail[ti2];
        al2 = (1 - clamp(tr2.t / 0.3, 0, 1)) * 0.17;
        if (al2 <= 0.012) { continue; }
        tg2 = scr(tr2.x, tr2.y);
        ctx.save();
        ctx.globalAlpha = al2;
        ctx.fillStyle = tf.ring2;
        ctx.beginPath();
        ctx.arc(tg2.x, tg2.y - ghostY, ghostR * (0.92 - ti2 * 0.10), 0, PI2);
        ctx.fill();
        ctx.restore();
      }
    }

    /* ── v25 ② — GK 다이빙: 2~3단 고스트 잔상 + 글러브 섬광 ── */
    if (pose === 'dive') {
      if (!p._diveSeen) { p._diveSeen = 1; v25t.dive++; }
      var dk0 = clamp(1 - p.diveT / 0.7, 0.15, 1);
      var kk, off2, al3;
      for (kk = 3; kk >= 1; kk--) {
        off2 = -(p.diveDir || 1) * r * kk * (0.52 + dk0 * 0.42);
        al3 = (0.26 / kk) * dk0;
        ctx.save();
        ctx.globalAlpha = al3;
        ctx.fillStyle = '#bfeeff';
        ctx.beginPath();
        ctx.arc(g.x + off2, g.y - r * 1.04, r * (1 - kk * 0.07), 0, PI2);
        ctx.fill();
        ctx.restore();
      }
    } else if (p._diveSeen) { p._diveSeen = 0; }

    if (pose === 'dive') {                     /* GK 다이빙 — 옆으로 날아가며 기운다 */
      var dk = clamp(1 - p.diveT / 0.7, 0, 1);
      slide = (p.diveDir || 1) * r * (0.45 + Math.sin(dk * Math.PI) * 0.55);
      hop = -r * Math.sin(dk * Math.PI) * 0.55;
      tilt = (p.diveDir || 1) * 0.20;
    } else if (pose === 'tackle') {
      slide = (p.facing || 1) * r * 0.34;
      tilt = (p.facing || 1) * 0.15;
    } else if (pose === 'kick') {
      hop = -r * 0.18;
      tilt = 0.05;
    } else if (pose === 'pass') {
      hop = -r * 0.07;
    } else if (pose === 'celebrate') {
      hop = -Math.abs(Math.sin(t * 6.2)) * r * 0.85;
      tilt = Math.sin(t * 6.2) * 0.10;
    } else if (pose === 'run' || pose === 'dribble') {
      /* v71 — 스프린트는 보폭이 커 보이게 상하 탄동을 키운다(조깅과 눈으로 구분) */
      hop = -Math.abs(Math.sin(p.phase * 1.55)) * r * (p.sprint ? 0.34 : 0.20);
      tilt = 0.04 + (p.sprint ? 0.06 : 0);
    } else if (pose === 'jump') {
      /* v29 ② — 헤딩 경합: 뛰어오르며 몸을 젖힌다 */
      var jk = clamp(1 - p.poseT / 0.6, 0, 1);
      hop = -r * Math.sin(jk * Math.PI) * 1.3;
      tilt = -0.14 + Math.sin(jk * Math.PI) * 0.10;
    } else if (pose === 'header') {
      /* v48 — 인플레이 헤더: 솟아올라 머리를 골문 쪽으로 들이민다 */
      var hdk = clamp(1 - p.poseT / 0.62, 0, 1);
      hop = -r * Math.sin(hdk * Math.PI) * 1.55;
      tilt = -0.05 + Math.sin(hdk * Math.PI) * 0.24;
    } else if (pose === 'acro') {
      /* v48 — 아크로바틱(바이시클·오버헤드): 크게 떠올라 옆으로 회전한다 */
      var akk = clamp(1 - p.poseT / 0.72, 0, 1);
      hop = -r * Math.sin(akk * Math.PI) * 1.95;
      tilt = (p.facing || 1) * Math.sin(akk * Math.PI) * 0.85;
    }
    if (p.v62lift && p.v62lift.t > 0) {         /* v62 — 헤더 경합 솟구침(그림자는 잔디에 남는다) */
      var v62lk = clamp(1 - p.v62lift.t / p.v62lift.t0, 0, 1);
      hop -= r * Math.sin(v62lk * Math.PI) * (p.v62lift.h || 1);
    }
    if (p.popT > 0) {                          /* 액션 탄 — 슛·패스·태클·선방 순간 가볍게 튀어 오른다 */
      var pk = 1 - clamp(p.popT / (p.popT0 || 0.3), 0, 1);
      hop -= Math.sin(pk * Math.PI) * r * 0.7;
    }
    if (isCarrier) { scale = 1.12 + 0.018 * Math.sin(t * 5.2); }

    var cx = g.x + slide;
    /* v95 — 머리 중심을 몸통+다리 높이만큼 올린다(발끝이 지면에 닿게) · v95b는 몸이 없으니 0 */
    var bodyLift = v95BodyOn() ? r * V95.bodyK : 0;
    var cy = g.y - r * 0.96 - bodyLift + hop;   /* 원 아래가 몸통 위에 얹힌다 */
    /* v70 — 토큰은 0.30으로 작아졌지만 링·테두리·배지는 '화면에서 보이던 두께'를 유지한다.
       lk = 지금 토큰 반지름 / v69 토큰 반지름(5.9) → 절대 px 로 쓰인 선·글자를 이 배율로 줄인다. */
    var lk = r / 5.9;
    var ringW = Math.max(0.55, r * 0.22);      /* v70: rBase 기준 → r 기준으로 바꿔 화면 두께 유지 */

    /* ── 지면 그림자 (떠 있는 높이만큼 짙고 넓게) ── */
    var air = clamp(Math.abs(hop) / (r * 2.2), 0, 1);
    ctx.save();
    ctx.globalAlpha = 0.46 - air * 0.20;
    ctx.fillStyle = '#02110c';
    ctx.beginPath();
    ctx.ellipse(g.x + slide * 0.45, g.y + 1.2, r * ((v95BodyOn() ? 1.16 : 1.02) + air * 0.30), r * 0.36, 0, 0, PI2);
    ctx.fill();
    ctx.restore();

    /* ── v95 — 몸통·팔·다리 (머리 원보다 뒤) ── */
    ctx.save();
    ctx.translate(cx, cy);
    if (tilt) { ctx.rotate(tilt); }
    if (scale !== 1) { ctx.scale(scale, scale); }
    v95Body(p, r, pose, t, tf, gk);
    ctx.restore();

    ctx.save();
    ctx.translate(cx, cy);
    if (tilt) { ctx.rotate(tilt); }
    if (scale !== 1) { ctx.scale(scale, scale); }

    /* ── 공 소유자 — 밝은 시안/골드 펄스 링 ── */
    if (isCarrier) {
      var pz = 0.5 + 0.5 * Math.sin(t * 6.2);
      ctx.save();
      ctx.beginPath(); ctx.arc(0, 0, r * (1.15 + 0.05 * pz), 0, PI2);
      ctx.strokeStyle = 'rgba(120,242,255,' + (0.55 + 0.35 * pz) + ')';
      ctx.lineWidth = 1.15 * lk;
      ctx.stroke();
      ctx.beginPath(); ctx.arc(0, 0, r * (1.29 + 0.08 * pz), 0, PI2);
      ctx.strokeStyle = 'rgba(255,222,126,' + (0.35 + 0.45 * pz) + ')';
      ctx.lineWidth = 1.35 * lk;
      ctx.shadowColor = 'rgba(255,214,90,0.9)';
      ctx.shadowBlur = 6;
      ctx.stroke();
      ctx.restore();
    }
    /* 카드·특기 발동 — 금빛 이중 링 */
    if (p.skillT > 0 || p.glow > 0) {
      ctx.save();
      ctx.beginPath(); ctx.arc(0, 0, r + ringW * 1.55, 0, PI2);
      ctx.setLineDash([3, 3]);
      ctx.lineDashOffset = -t * 14;
      ctx.strokeStyle = 'rgba(255,232,150,0.9)';
      ctx.lineWidth = 1.3 * lk;
      ctx.shadowColor = 'rgba(255,214,90,0.85)';
      ctx.shadowBlur = 6;
      ctx.stroke();
      ctx.restore();
    }

    /* ── 팀 톤 바탕 원판 ── */
    var bg = ctx.createRadialGradient(-r * 0.34, -r * 0.42, r * 0.12, 0, 0, r * 1.02);
    bg.addColorStop(0, tf.base2);
    bg.addColorStop(1, tf.base);
    ctx.beginPath(); ctx.arc(0, 0, r, 0, PI2);
    ctx.fillStyle = bg;
    ctx.fill();

    /* ── 원형 클립 안에 고유 초상화 — 얼굴·헤어가 꿉 차고 또렷하게 ── */
    if (headRec.ready) {
      var iw = headRec.img.naturalWidth || headRec.img.width || 0;
      var ih = headRec.img.naturalHeight || headRec.img.height || 0;
      ctx.save();
      ctx.beginPath(); ctx.arc(0, 0, r - 0.4, 0, PI2);
      ctx.clip();
      if (iw > 0 && ih > 0) {
        var base = Math.min(iw, ih);
        var S = base * 0.86;                            /* 머리 영역 정사각 크롭 (얼굴을 크게) */
        var sx = clamp(iw * (headRec.fx || 0.5) - S / 2, 0, Math.max(0, iw - S));
        var sy = clamp(base * 0.17, 0, Math.max(0, ih - S));   /* 눈·얼굴을 원 가운데로 */
        ctx.imageSmoothingEnabled = true;
        ctx.drawImage(headRec.img, sx, sy, S, S, -r, -r, r * 2, r * 2);
      }
      /* 원 안쪽 입체 음영 */
      var sh = ctx.createLinearGradient(0, -r, 0, r);
      sh.addColorStop(0, 'rgba(255,255,255,0.12)');
      sh.addColorStop(0.58, 'rgba(0,0,0,0)');
      sh.addColorStop(1, 'rgba(0,0,0,0.24)');
      ctx.fillStyle = sh;
      ctx.beginPath(); ctx.arc(0, 0, r, 0, PI2); ctx.fill();
      ctx.restore();
    } else {
      /* 로드 전 폴백 — 팀 컬러 실루엣 */
      ctx.save();
      ctx.beginPath(); ctx.arc(0, 0, r, 0, PI2); ctx.clip();
      ctx.globalAlpha = 0.55;
      ctx.fillStyle = tf.ring;
      ctx.beginPath(); ctx.arc(0, r * 0.10, r * 0.44, 0, PI2); ctx.fill();
      ctx.beginPath(); ctx.ellipse(0, r * 0.86, r * 0.62, r * 0.52, 0, Math.PI, 0); ctx.fill();
      ctx.restore();
    }

    /* 원 안쪽 흰 하이라이트 선 */
    ctx.beginPath(); ctx.arc(0, 0, r - 0.7, 0, PI2);
    ctx.strokeStyle = 'rgba(255,255,255,0.18)';
    ctx.lineWidth = 1 * lk;
    ctx.stroke();

    /* ★ 팀 구분 두까운 링 — 홈 파랑 / 원정 빨강 (은은한 글로우) */
    var ringGrad = ctx.createLinearGradient(0, -r - ringW, 0, r + ringW);
    ringGrad.addColorStop(0, tf.ring2);
    ringGrad.addColorStop(1, tf.ring);
    ctx.save();
    ctx.beginPath(); ctx.arc(0, 0, r + ringW * 0.5 - 0.3, 0, PI2);
    ctx.lineWidth = ringW;
    ctx.strokeStyle = ringGrad;
    ctx.shadowColor = tf.glow;
    ctx.shadowBlur = isCarrier ? r * 0.55 : (p.skillT > 0 || p.glow > 0 ? r * 0.44 : r * 0.22);
    ctx.stroke();
    ctx.restore();
    /* v25b — 링 안쪽 밝은 실선: 파랑·빨강 링이 잔디 초록에 묻히지 않게 대비 한 겹 */
    ctx.beginPath(); ctx.arc(0, 0, r + ringW * 0.72, 0, PI2);
    ctx.lineWidth = Math.max(0.7, ringW * 0.18);
    ctx.strokeStyle = 'rgba(255,255,255,0.60)';
    ctx.stroke();
    /* 바깥 경계선 — 밝은 잔디·관중 위에서도 원이 또렷하게 */
    ctx.beginPath(); ctx.arc(0, 0, r + ringW - 0.15, 0, PI2);
    ctx.lineWidth = Math.max(0.8, ringW * 0.26);
    ctx.strokeStyle = 'rgba(4,14,10,0.70)';
    ctx.stroke();

    /* ── v25 ② — 에이스 링: 카드로 지정된 선수는 금빛 이중 링이 또렷하게 ── */
    if (aceNow) {
      ctx.save();
      ctx.strokeStyle = 'rgba(255,232,150,0.98)';
      ctx.lineWidth = 1.7 * lk;
      ctx.setLineDash([5, 4]);
      ctx.lineDashOffset = -t * 22;
      ctx.beginPath(); ctx.arc(0, 0, r + ringW * 2.4, 0, PI2); ctx.stroke();
      ctx.setLineDash([]);
      ctx.strokeStyle = 'rgba(255,252,230,0.72)';
      ctx.lineWidth = 0.9 * lk;
      ctx.beginPath(); ctx.arc(0, 0, r + ringW * 2.0, 0, PI2); ctx.stroke();
      ctx.restore();
    }

    /* GK — 링 안쪽 금색 이중 포인트 */
    if (gk) {
      ctx.beginPath(); ctx.arc(0, 0, r - ringW * 1.05, 0, PI2);
      ctx.strokeStyle = '#f6c945';
      ctx.lineWidth = Math.max(0.9, r * 0.11);
      ctx.globalAlpha = 0.95;
      ctx.stroke();
      ctx.globalAlpha = 1;
    }
    ctx.restore();

    /* ── v96 ① — 링 바깥 방향 마커(중계 그래픽 톤) ── */
    drawV96Dir(p, cx, cy, r, ringW, gk);

    /* ── v25 ② — 스턴: 머리 위로 도는 어지럼 별 ── */
    if (p.stun > 0) {
      var sk, sAng, sxp, syp, ssz, svi, sa;
      for (sk = 0; sk < 3; sk++) {
        sAng = t * 6.2 + sk * (PI2 / 3);
        sxp = cx + Math.cos(sAng) * r * 1.2;
        syp = cy - r * 1.5 + Math.sin(sAng) * r * 0.32;
        ssz = r * 0.26;
        ctx.save();
        ctx.globalAlpha = 0.62 + 0.3 * Math.sin(t * 9 + sk);
        ctx.fillStyle = '#ffe98a';
        ctx.beginPath();
        for (svi = 0; svi < 4; svi++) {
          sa = svi * Math.PI / 2;
          ctx.lineTo(sxp + Math.cos(sa) * ssz * 1.6, syp + Math.sin(sa) * ssz * 1.6);
          ctx.lineTo(sxp + Math.cos(sa + Math.PI / 4) * ssz * 0.5, syp + Math.sin(sa + Math.PI / 4) * ssz * 0.5);
        }
        ctx.closePath();
        ctx.fill();
        ctx.restore();
      }
    }
    /* ── v25 ② — 골 세리머니 환호 오라 ── */
    if (pose === 'celebrate') {
      ctx.save();
      ctx.globalAlpha = 0.32 + 0.22 * Math.sin(t * 7);
      ctx.strokeStyle = 'rgba(255,233,138,0.95)';
      ctx.lineWidth = 1.6 * lk;
      ctx.beginPath();
      ctx.ellipse(g.x, g.y + 1.2, r * (1.6 + 0.28 * Math.sin(t * 5)), r * (1.6 + 0.28 * Math.sin(t * 5)) * 0.5, 0, 0, PI2);
      ctx.stroke();
      ctx.restore();
    }

    /* ── 체력 경고 게이지 (40% 이하) ── */
    if (p.stam <= 40) { drawFatigue(p, cx, cy, r, ringW); }

    /* ── GK 뱃지 · 공 소유자 이름표 ──
       v97b ① — 이름표를 여기서 바로 그리면, 뒤이어 그리는 공(발 앞·발밑)이 이름 첫 글자를
       덮어 '조찬영'이 'ㅈ[⚽]영'처럼 읽혔다. 그래서 그리기를 **공 뒤로 미루고**(렌더 함수에서
       공을 다 그린 다음 drawNamePlate 호출), 공이 이름표 쪽으로 그려졌으면 그 아래로 내린다. */
    if (isCarrier) {
      var bScr = scr(ball.x, ball.y), bA2 = ballAirLook();
      var bBottom = bScr.y - bA2.zpx - bA2.r * 0.35 + ballDrawR();   /* 그려진 공의 아래 끝 */
      var py0 = g.y + 4.2 * lk;
      var py1 = Math.max(py0, bBottom + 1.2 * uiK());
      if (py1 > py0 + 0.2) { v97bt.moved += 1; }
      carrierPlate = { p: p, cx: cx, y: py1, tf: tf };
    } else if (gk) {
      var gb = clamp(r * 0.62, 1.9, 4.2 * lk);
      var gw = Math.max(6.2, gb * 3.0);
      ctx.font = '900 ' + gb.toFixed(1) + 'px system-ui, -apple-system, sans-serif';
      ctx.textAlign = 'center';
      ctx.textBaseline = 'middle';
      ctx.fillStyle = 'rgba(6,20,16,0.82)';
      roundRect(cx - gw / 2, g.y + 3.4 * lk, gw, gb * 1.9, gb * 0.7);
      ctx.fill();
      ctx.strokeStyle = 'rgba(246,201,69,0.95)';
      ctx.lineWidth = 0.9 * lk;
      roundRect(cx - gw / 2, g.y + 3.4 * lk, gw, gb * 1.9, gb * 0.7);
      ctx.stroke();
      ctx.fillStyle = '#ffdf7e';
      ctx.fillText('GK', cx, g.y + 3.4 * lk + gb * 0.95 + 0.3);
      ctx.textAlign = 'left';
    }
  }

  /* v70 — 절대 px 로 쓰는 UI(링 두께·글자·뱃지)를 화면상 같은 크기로 유지하는 배율.
     중계뷰 토큰이 v69의 0.30/0.49 로 작아진 만큼 같은 비율로 줄인다. 전체뷰는 1. */
  function uiK() { return camMode === 'full' ? 1 : (TOKEN_SCALE_BROADCAST / 0.49); }
  /* 공 소유자 이름표 */
  function drawNamePlate(p, cx, y, tf) {
    var uk = uiK();
    var lb = clamp(SPR_H * 0.24 * txtScale(), 2.9 * uk, 8.0 * uk);
    ctx.font = '800 ' + lb.toFixed(1) + 'px system-ui, -apple-system, sans-serif';
    ctx.textAlign = 'center';
    ctx.textBaseline = 'middle';
    var label = short(p.name);
    var lh = lb + 3.1 * uk;
    var tw2 = ctx.measureText(label).width + lh * 0.9;
    /* v97b ① — 잔디·그림자 위에서도 글자가 읽히게 판을 살짝 더 짙게(0.82 → 0.90) */
    ctx.fillStyle = 'rgba(6,26,22,0.90)';
    roundRect(cx - tw2 / 2, y, tw2, lh, lh / 2);
    ctx.fill();
    ctx.strokeStyle = tf.ring2;
    ctx.lineWidth = 0.9 * uk;
    roundRect(cx - tw2 / 2, y, tw2, lh, lh / 2);
    ctx.stroke();
    ctx.fillStyle = tf.text;
    ctx.fillText(label, cx, y + lh / 2 + 0.4 * uk);
    ctx.textAlign = 'left';
    /* v97b 검수용 — 이름표 사각형과 글자 크기(공 겹침 자동 측정) */
    v97bt.plate = { name: p.name, short: label, x: Math.round((cx - tw2 / 2) * 10) / 10, y: Math.round(y * 10) / 10,
      w: Math.round(tw2 * 10) / 10, h: Math.round(lh * 10) / 10, lb: Math.round(lb * 100) / 100 };
  }

  /* 체력 40% 이하 경고 — 토큰 우상단 점 + 링 바깥 게이지 (노랑 25~40% / 빨강 25% 미만) */
  function drawFatigue(p, cx, cy, r, ringW) {
    var critical = p.stam < 25;
    var col = critical ? '#ff3b30' : '#ffd23b';
    var frac = clamp(p.stam / 40, 0, 1);
    var pulse = critical ? 0.5 + 0.5 * Math.sin(simTime * 9) : 0.94;
    var rr = r + ringW + 1.6;
    ctx.save();
    ctx.globalAlpha = pulse;
    /* 링 바깥을 따라 남은 체력 아크 (정수리 방향에서 시작) */
    ctx.beginPath();
    ctx.arc(cx, cy, rr, -Math.PI * 0.68, -Math.PI * 0.68 + Math.PI * 0.52 * frac);
    ctx.strokeStyle = col;
    ctx.lineWidth = Math.max(1.3, ringW * 0.55);
    ctx.shadowColor = col;
    ctx.shadowBlur = 5;
    ctx.stroke();
    ctx.shadowBlur = 0;
    /* 우상단 경고 점 */
    var dx = cx + rr * 0.70, dy = cy - rr * 0.70;
    ctx.beginPath();
    ctx.arc(dx, dy, Math.max(1.5, r * 0.18), 0, Math.PI * 2);
    ctx.fillStyle = col;
    ctx.fill();
    ctx.strokeStyle = 'rgba(6,20,16,0.85)';
    ctx.lineWidth = 0.9;
    ctx.stroke();
    ctx.restore();
  }

  /* 액션 파동 — 토큰 발밑에서 바깥으로 퍼지는 원 (지면 원근으로 납작) */
  function drawRipples() {
    var i, rp, age, sp, rx, ry;
    for (i = 0; i < ripples.length; i++) {
      rp = ripples[i];
      age = clamp(rp.t / rp.t0, 0, 1);
      sp = scr(rp.x, rp.y);
      rx = SPR_H * sp.s * TOKEN_R * rp.k * (0.85 + age * 2.4);
      ry = rx * 0.46;
      ctx.save();
      ctx.globalAlpha = (1 - age) * 0.78;
      ctx.strokeStyle = rp.color;
      ctx.lineWidth = Math.max(0.9, 2.6 * (1 - age));
      ctx.beginPath();
      ctx.ellipse(sp.x, sp.y, rx, ry, 0, 0, Math.PI * 2);
      ctx.stroke();
      ctx.restore();
    }
  }

  /* 골 전광판 — 위에서 미끄러져 들어와 잠시 머물고 사라진다 */
  function drawScoreboard() {
    var k = flash.t / flash.t0;                 /* 1 → 0 */
    var inT = clamp((1 - k) / 0.18, 0, 1);      /* 등장 */
    var outT = clamp(k / 0.16, 0, 1);           /* 퇴장 */
    var e = inT * inT * (3 - 2 * inT);
    var a = Math.min(e, outT);
    var w = Math.min(238, W * 0.50), h = 34;
    var x = W / 2 - w / 2;
    var y = -h + (h + 10) * e;
    var home = flash.side === 'home';
    ctx.save();
    ctx.globalAlpha = clamp(a, 0, 1);
    ctx.shadowColor = home ? 'rgba(47,141,255,0.75)' : 'rgba(255,75,75,0.75)';
    ctx.shadowBlur = 18;
    ctx.fillStyle = 'rgba(5,18,14,0.94)';
    roundRect(x, y, w, h, 10);
    ctx.fill();
    ctx.shadowBlur = 0;
    ctx.lineWidth = 1.6;
    ctx.strokeStyle = home ? '#2f8dff' : '#ff4b4b';
    roundRect(x, y, w, h, 10);
    ctx.stroke();
    /* 왼쪽 골드 바 */
    ctx.fillStyle = '#f6c945';
    roundRect(x + 6, y + 7, 4, h - 14, 2);
    ctx.fill();
    ctx.textAlign = 'left';
    ctx.textBaseline = 'middle';
    ctx.fillStyle = '#ffe98a';
    ctx.font = '900 14px system-ui, -apple-system, sans-serif';
    ctx.fillText('GOAL', x + 17, y + h / 2 + 0.5);
    ctx.fillStyle = 'rgba(233,244,221,0.92)';
    ctx.font = '700 10.5px system-ui, -apple-system, sans-serif';
    ctx.fillText(home ? cfg.homeShort : cfg.awayShort, x + 60, y + h / 2 + 0.5);
    /* 오른쪽 스코어 */
    ctx.textAlign = 'right';
    ctx.fillStyle = '#ffffff';
    ctx.font = '900 19px system-ui, -apple-system, sans-serif';
    ctx.fillText(flash.score, x + w - 13, y + h / 2 + 1);
    ctx.textAlign = 'left';
    ctx.restore();
  }

  /* v84 — 골대 그물(사선 뷰). 정적 레이어에서는 뺐으므로 매 프레임 여기서 그린다. */
  function drawGoalNets() {
    if (!ISO.on) { return; }
    isoGoalNet(ctx, true);
    isoGoalNet(ctx, false);
  }

  /* v17 — 골망 출렁임: 공이 그물을 때린 순간 그물이 밀려 들어갔다 돌아온다
     v84 — 메쉬 자체의 변형은 isoGoalNet/netDispAt 이 그린다. 여기서는 타격 지점의
     섬광·충격 링만 얹어 '어디를 맞았는지'가 한눈에 보이게 한다. (평면 뷰는 예전 방식 유지) */
  function drawNetRipple() {
    if (netFx.t <= 0) { return; }
    var k = 1 - netFx.t / netFx.t0;              /* 0 → 1 */
    var a = (1 - k) * (1 - k);
    if (a <= 0.015) { return; }
    var i, j;
    if (ISO.on) {
      /* v84 — 사선 뷰: 실제 타격 지점(그물 안쪽 좌표)에 섬광·충격 링을 얹는다.
         메쉬 변형은 isoGoalNet/netDispAt 이 그리고, 여기서는 '어디를 맞았는지'만 강조. */
      var hp = iso3(netFx.imp.x, netFx.imp.y, netFx.imp.z);
      var G2 = isoGoalGeom(netFx.side === 'home');
      var rad = Math.max(4, G2.gw * 0.17) * (0.6 + 1.35 * k);
      ctx.save();
      ctx.globalAlpha = a;
      var gr = ctx.createRadialGradient(hp.x, hp.y, 1, hp.x, hp.y, rad * 1.7);
      gr.addColorStop(0, 'rgba(255,255,255,' + (0.8 * a) + ')');
      gr.addColorStop(0.45, 'rgba(206,255,240,' + (0.30 * a) + ')');
      gr.addColorStop(1, 'rgba(170,255,225,0)');
      ctx.fillStyle = gr;
      ctx.beginPath(); ctx.arc(hp.x, hp.y, rad * 1.7, 0, Math.PI * 2); ctx.fill();
      ctx.strokeStyle = 'rgba(228,255,248,' + (0.9 * a) + ')';
      ctx.lineWidth = 2.6 * a + 0.5;
      ctx.beginPath(); ctx.arc(hp.x, hp.y, rad, 0, Math.PI * 2); ctx.stroke();
      /* 튀는 짧은 선 — 그물이 '툭' 튕긴 느낌 */
      ctx.strokeStyle = 'rgba(255,255,255,' + (0.75 * a) + ')';
      ctx.lineWidth = 1.6 * a + 0.4;
      for (i = 0; i < 6; i++) {
        var ag = (i / 6) * Math.PI * 2 + k * 1.6;
        var r0 = rad * 0.9, r1 = rad * (1.5 + 0.7 * ((i % 3) / 2));
        ctx.beginPath();
        ctx.moveTo(hp.x + Math.cos(ag) * r0, hp.y + Math.sin(ag) * r0 * 0.8);
        ctx.lineTo(hp.x + Math.cos(ag) * r1, hp.y + Math.sin(ag) * r1 * 0.8);
        ctx.stroke();
      }
      ctx.restore();
      return;
    }
    var c = goalMouthPt(netFx.side);
    var dir = netFx.side === 'home' ? 1 : -1;    /* 홈은 화면 오른쪽 골대를 공격 */
    var hw = Math.min(W * 0.06, H * 0.13), hh = hw * 1.55;
    var bulge = Math.sin(k * Math.PI) * hw * 0.42 * dir;
    ctx.save();
    ctx.translate(c.x, c.y);
    ctx.globalAlpha = a;
    ctx.strokeStyle = 'rgba(244,255,250,0.72)';
    ctx.lineWidth = Math.max(0.8, W / 560);
    for (i = -3; i <= 3; i++) {
      var off = (i / 3) * hw * 0.94;
      var bl = bulge * (1 - Math.abs(i) / 4.2);
      ctx.beginPath();
      ctx.moveTo(off, -hh);
      ctx.quadraticCurveTo(off + bl * 1.7, 0, off, hh);
      ctx.stroke();
    }
    for (j = -2; j <= 2; j++) {
      var yy = (j / 2) * hh;
      ctx.beginPath();
      ctx.moveTo(-hw * 0.94, yy);
      ctx.quadraticCurveTo(bulge * 1.2, yy + bulge * 0.10, hw * 0.94, yy);
      ctx.stroke();
    }
    /* 충격 링 */
    ctx.beginPath();
    ctx.ellipse(0, 0, hw * (0.55 + 1.45 * k), hh * (0.55 + 1.15 * k), 0, 0, Math.PI * 2);
    ctx.strokeStyle = 'rgba(214,255,244,' + (0.85 * a) + ')';
    ctx.lineWidth = 2.4 * a + 0.6;
    ctx.stroke();
    var gr2 = ctx.createRadialGradient(bulge, 0, 1, bulge, 0, hw * 2.1);
    gr2.addColorStop(0, 'rgba(255,255,255,' + (0.55 * a) + ')');
    gr2.addColorStop(1, 'rgba(180,255,230,0)');
    ctx.fillStyle = gr2;
    ctx.beginPath(); ctx.arc(bulge, 0, hw * 2.1, 0, Math.PI * 2); ctx.fill();
    ctx.restore();
  }

  /* v66 ② — 우측 하단 전체 미니맵(MINIMAP)은 완전히 제거했다.
     (호진님: "미니맵은 없애고 축구장은 더 키워") 경기 화면 우하단이 트이고,
     경기장·선수가 그만큼 시원하게 보인다. 남은 화면은 잔디·선수·중계 연출뿐이다. */

  /* v17 — 살아있는 관중석: 카메라 플래시 · 응원 깃발 · 사람 파도 (화면 고정) */
  var flashSprite = null;
  function buildFlashSprite() {
    if (flashSprite) { return flashSprite; }
    var S = 48, c = global.document.createElement('canvas');
    c.width = S; c.height = S;
    var g = c.getContext('2d');
    if (!g) { return null; }
    var gr = g.createRadialGradient(S / 2, S / 2, 0, S / 2, S / 2, S / 2);
    gr.addColorStop(0, 'rgba(255,255,255,1)');
    gr.addColorStop(0.28, 'rgba(228,248,255,0.72)');
    gr.addColorStop(0.6, 'rgba(180,226,255,0.20)');
    gr.addColorStop(1, 'rgba(160,215,255,0)');
    g.fillStyle = gr;
    g.fillRect(0, 0, S, S);
    g.strokeStyle = 'rgba(255,255,255,0.85)';
    g.lineWidth = 1.2;
    g.beginPath();
    g.moveTo(2, S / 2); g.lineTo(S - 2, S / 2);
    g.moveTo(S / 2, 2); g.lineTo(S / 2, S - 2);
    g.stroke();
    flashSprite = c;
    return c;
  }
  /* v20 ① — 터치라인 지시 콜아웃: 피치 위에 짧게 뜨는 감독 지시 보드 (화면 고정) */
  function drawTouchCallout() {
    if (touchFx.t <= 0 || !touchFx.label) { return; }
    var k = clamp(touchFx.t / touchFx.t0, 0, 1);
    var w = Math.min(304, W * 0.58), h = touchFx.sub ? 39 : 30;
    var x = 9, y = H - h - 13;
    var a = clamp(k / 0.22, 0, 1);
    v20t.calloutDraw = (v20t.calloutDraw || 0) + 1;
    v20t.calloutRect = [Math.round(x), Math.round(y), Math.round(w), Math.round(H), Math.round(a * 100)];
    ctx.save();
    ctx.globalAlpha = clamp(a, 0, 1);
    ctx.shadowColor = 'rgba(0,0,0,0.55)';
    ctx.shadowBlur = 9;
    ctx.shadowOffsetY = 2;
    var g = ctx.createLinearGradient(x, y, x + w, y + h);
    g.addColorStop(0, 'rgba(4,18,14,0.97)');
    g.addColorStop(1, 'rgba(13,44,32,0.95)');
    ctx.fillStyle = g;
    roundRect(x, y, w, h, 8);
    ctx.fill();
    ctx.shadowBlur = 0;
    ctx.shadowOffsetY = 0;
    ctx.strokeStyle = 'rgba(200,241,105,0.92)';
    ctx.lineWidth = 1.4;
    roundRect(x + 0.7, y + 0.7, w - 1.4, h - 1.4, 8);
    ctx.stroke();
    ctx.fillStyle = 'rgba(200,241,105,0.9)';
    roundRect(x + 6, y + 7, 3, h - 14, 2);
    ctx.fill();
    ctx.textAlign = 'left';
    ctx.textBaseline = 'middle';
    ctx.fillStyle = 'rgba(200,241,105,0.85)';
    ctx.font = '900 7.5px system-ui, sans-serif';
    ctx.fillText('터치라인', x + 15, y + 9);
    ctx.fillStyle = '#ffffff';
    ctx.font = '900 12.5px system-ui, sans-serif';
    ctx.fillText(touchFx.label, x + 15, y + 20.5);
    if (touchFx.sub) {
      ctx.fillStyle = 'rgba(200,241,105,0.92)';
      ctx.font = '800 9.5px system-ui, sans-serif';
      ctx.fillText(touchFx.sub, x + 15, y + 31);
    }
    ctx.restore();
  }

  /* v45 — 전술 콜아웃: 전술 효과가 실제로 터진 순간(압박 탈취·침투·대포알·잠금) 피치 위에 뜨는 문구 */
  function drawTacCall() {
    if (tacCallFx.t <= 0 || !tacCallFx.text) { return; }
    var k = clamp(tacCallFx.t / tacCallFx.t0, 0, 1);
    var a = clamp(k / 0.30, 0, 1);
    var pop = clamp((1 - k) * 7, 0, 1);
    var txt = tacCallFx.text;
    ctx.save();
    ctx.textAlign = 'center';
    ctx.textBaseline = 'middle';
    ctx.font = '900 ' + Math.round(15 + pop * 3) + 'px system-ui, -apple-system, sans-serif';
    var w = ctx.measureText(txt).width + 28;
    var h = 28;
    var x = W / 2 - w / 2;
    var y = H * 0.135;
    ctx.globalAlpha = a;
    ctx.shadowColor = hexA(tacCallFx.color, 0.8);
    ctx.shadowBlur = 13;
    ctx.fillStyle = 'rgba(4,20,15,0.88)';
    roundRect(x, y, w, h, 14); ctx.fill();
    ctx.shadowBlur = 0;
    ctx.strokeStyle = hexA(tacCallFx.color, 0.95);
    ctx.lineWidth = 1.7;
    roundRect(x + 0.85, y + 0.85, w - 1.7, h - 1.7, 14); ctx.stroke();
    ctx.fillStyle = '#ffffff';
    ctx.fillText(txt, W / 2, y + h / 2 + 0.5);
    ctx.restore();
    v25t.callouts = (v25t.callouts || 0) + 1;
  }

  function drawCrowdFx() {
    var i, f, a, band = Math.max(9, H * 0.115);
    if (crowd.energy > 0.22) {
      var ea = clamp((crowd.energy - 0.2) * 1.7, 0, 0.92);
      ctx.save();
      ctx.globalAlpha = ea;
      var cols = ['#7fe3b0', '#f2d06b', '#5fa8e8', '#ef7f6b', '#c9a6f0'];
      for (i = 0; i < 16; i++) {
        var fx2 = (i + 0.5) / 16 * W + Math.sin(crowd.wave * 1.7 + i * 0.9) * 2.6;
        var top = i % 2 === 0;
        var fy = top ? band * 0.62 : H - band * 0.62;
        var sway = Math.sin(crowd.wave * 3.1 + i * 1.6) * 3.4;
        ctx.fillStyle = cols[i % cols.length];
        ctx.beginPath();
        ctx.moveTo(fx2, fy - 4.6);
        ctx.lineTo(fx2 + 1.1, fy + 4.2);
        ctx.lineTo(fx2 + sway + 4.4, fy + 1.4);
        ctx.closePath();
        ctx.fill();
      }
      ctx.restore();
    }
    var spr = crowd.flashes.length ? buildFlashSprite() : null;
    for (i = 0; i < crowd.flashes.length; i++) {
      f = crowd.flashes[i];
      a = 1 - f.t / f.t0;
      if (a <= 0) { continue; }
      var rr = f.r * (1.6 + (1 - a) * 3.4);
      ctx.save();
      ctx.globalAlpha = a * 0.85;
      if (spr) {
        ctx.drawImage(spr, f.x - rr * 2.2, f.y - rr * 2.2, rr * 4.4, rr * 4.4);
      } else {
        ctx.fillStyle = 'rgba(255,255,255,' + (a * 0.9) + ')';
        ctx.beginPath(); ctx.arc(f.x, f.y, rr * 0.6, 0, Math.PI * 2); ctx.fill();
      }
      ctx.restore();
    }
    /* 사람 파도 — 흔들리는 빛 띠가 관중석을 가로지른다 */
    if (crowd.energy > 0.42) {
      var wk = (crowd.wave * 0.42) % 1;
      var wx = wk * W;
      ctx.save();
      ctx.globalAlpha = clamp((crowd.energy - 0.4) * 1.2, 0, 0.5) * (1 - Math.abs(wk - 0.5) * 1.4);
      var wg = ctx.createLinearGradient(wx - W * 0.09, 0, wx + W * 0.09, 0);
      wg.addColorStop(0, 'rgba(200,241,105,0)');
      wg.addColorStop(0.5, 'rgba(220,255,170,0.85)');
      wg.addColorStop(1, 'rgba(200,241,105,0)');
      ctx.fillStyle = wg;
      ctx.fillRect(wx - W * 0.09, 0, W * 0.18, band);
      ctx.fillRect(wx - W * 0.09, H - band, W * 0.18, band);
      ctx.restore();
    }
  }

  function draw() {
    if (!ctx) { return; }
    v63t.frames += 1;
    v95t.frames += 1;
    v96t.frames += 1;
    v96t.dirFrame = 0;
    ctx.clearRect(0, 0, W, H);

    /* v21 ③ — 서브프레임 보간: 그리기 직전에만 좌표를 보간값으로 바꿓고 끝나면 되돌린다.
       시뮬레이션 상태는 건드리지 않으므로 물리·판정에는 영향이 없다. */
    var lerpK = (renderAlpha >= 0.999 || !(renderAlpha > 0)) ? 1 : renderAlpha;
    var swap = lerpK < 1, si, sp;
    if (swap) {
      for (si = 0; si < players.length; si++) {
        sp = players[si];
        sp._x = sp.x; sp._y = sp.y;
        var spx = isFinite(sp.px) ? sp.px : sp.x;
        var spy = isFinite(sp.py) ? sp.py : sp.y;
        sp.x = spx + (sp.x - spx) * lerpK;
        sp.y = spy + (sp.y - spy) * lerpK;
      }
      ball._x = ball.x; ball._y = ball.y; ball._z = ball.z;
      var bpx = isFinite(ball.px) ? ball.px : ball.x;
      var bpy = isFinite(ball.py) ? ball.py : ball.y;
      var bpz = isFinite(ball.pz) ? ball.pz : ball.z;
      ball.x = bpx + (ball.x - bpx) * lerpK;
      ball.y = bpy + (ball.y - bpy) * lerpK;
      ball.z = bpz + (ball.z - bpz) * lerpK;
    }

    /* 카메라 흔들림 — 슛·골·선방 순간 경기장이 짧게 울린다 */
    var shk = 0;
    if (shake.t > 0) {
      shk = clamp(shake.t / Math.max(0.01, shake.t0), 0, 1);
    }
    ctx.save();
    /* v17 방송 카메라 — 줌·패닝·흔들림을 하나의 변환으로 */
    ctx.translate(W / 2, H / 2);
    if (shk > 0) {
      var amp = shake.mag * shk;
      ctx.translate(Math.sin(simTime * 61) * amp, Math.cos(simTime * 47) * amp * 0.7);
      /* v91 — 골 임팩트는 아주 약한 화면 회전까지 더해 '퍽' 울린다(최대 0.7도) */
      if (shake.rot) { ctx.rotate(Math.sin(simTime * 53) * amp * 0.0016); }
    }
    ctx.scale(cam.z, cam.z);
    ctx.translate(-cam.x, -cam.y);
    /* 클램프로 생기는 가장자리 빈틈을 배경색으로 막는다 */
    ctx.fillStyle = '#071a13';
    ctx.fillRect(cam.x - W / (2 * cam.z) - 4, cam.y - H / (2 * cam.z) - 4, W / cam.z + 8, H / cam.z + 8);
    if (pitchLayer) { ctx.drawImage(pitchLayer, 0, 0, W, H); }
    else { DS.Art.drawPitch(ctx, W, H, { landscape: true, crowd: true }); }

    drawCardOverlays();
    drawKickoffMark();
    drawSetpieceOverlay();          /* v29 ② — 세트피스 대형·크로스 궤적 */
    drawPressZone();
    drawPassLine();
    drawOneTwoLine();               /* v49 ③ — 원투 연계 점선 궤적 */
    drawOffsideLine();
    drawTrapLine();
    drawSupportWeb();
    drawDecals();
    drawRunArrows();                /* v30 — 오프더볼 침투 방향 화살표 (발밑) */
    drawParts(false);
    drawRipples();
    /* v96 ④⑤ — 리시브 타겟 링 · 킥 아크 (지면 그래픽 — 선수 뒤에 깔린다) */
    drawV96RecvRing();
    drawV96Arcs();
    /* v96 ③ — 패스 궤적 줄기 (선수 뒤, 공 아래) */
    drawV96PassTrail();
    /* v84 — 그물 메쉬는 매 프레임(선수보다 뒤). 공이 꽂히면 여기서 선이 출렁인다. */
    drawGoalNets();

    var arr = players.slice().sort(function (a, b) {
      if (ISO.on) {                     /* v63 — 사선 뷰는 화면 깊이(먼 쪽 → 가까운 쪽) 순서로 */
        return (a.x * ISO.ca + a.y * ISO.sa) - (b.x * ISO.ca + b.y * ISO.sa);
      }
      if (Math.abs(a.x - b.x) > 0.6) { return a.x - b.x; }
      return b.y - a.y;
    });
    var i, p;

    drawShotTrail();

    carrierPlate = null; v97bt.plate = null;   /* v97b ① — 이번 프레임 공 소유자 이름표 자리 */
    for (i = 0; i < arr.length; i++) { drawPlayer(arr[i]); }
    /* v29 ② — 세트피스 니어/파포스트 라벨은 토큰 위에 */
    drawSetpieceLabels();
    /* v25 ② — 불꽃·색종이·스턴 별 등 앞 레이어 파티클 */
    drawParts(true);

    /* 말풍선 — v71: 실제 사각형으로 겹침을 재고, 겹치면 위로 한 칸씩 쌓는다.
       (v70은 선수 좌표만 보고 62×26px 안이면 올렸는데, 확대된 말풍선 폭이 그보다 넓어
        옆 선수 말풍선과 겹쳐 글자가 뭉개졌다) */
    var placed = [];
    for (i = 0; i < arr.length; i++) {
      p = arr[i];
      if (!p.bubble) { continue; }
      var g = scr(p.x, p.y);
      var ukB = uiK();
      var mB = bubbleFit(p.bubble.text, ukB);
      var sprH = (SPR_H * g.s) / 3.4;
      /* v95 — 머리 원 아래에 몸통이 붙어 선수가 그만큼 키가 커졌다. 말풍선·이름표는
         몸 전체(머리 꼭대기) 위로 올린다(발밑~머리 꼭대기 = 0.96r + 1.44r + r). */
      if (v95BodyOn()) {
        sprH = Math.max(5.6, SPR_H * g.s * TOKEN_R) * tokenScale() * (0.96 + V95.bodyK + 1.0);
      }
      var boxH = mB.bh + 3 * ukB;
      var up = 0, guard = 0, q;
      var rx = clamp(g.x - mB.bw / 2, 2, Math.max(2, W - 2 - mB.bw));
      var ry = g.y - sprH - 11 * ukB - mB.bh;
      for (guard = 0; guard < 6; guard++) {
        var hit = false;
        for (q = 0; q < placed.length; q++) {
          var pr = placed[q];
          if (rx < pr.x + pr.w + 1.5 && rx + mB.bw + 1.5 > pr.x && ry < pr.y + pr.h + 1 && ry + mB.bh + 1 > pr.y) {
            hit = true; break;
          }
        }
        if (!hit) { break; }
        up += boxH; ry -= boxH;
      }
      placed.push({ x: rx, y: ry, w: mB.bw, h: mB.bh });
      drawBubble(p, g.x, g.y, sprH, up, mB);
    }

    /* 볼 — 높이(z)에 따라 지면 그림자와 분리된다. v30 — 그림자가 고도에 비례해
       작아지고 옅어져 포물선 높이를 읽을 수 있고, 세기는 부드러운 그라데이센트로 깨끗하게. */
    var bp = scr(ball.x, ball.y);
    /* v61 — 공중볼 고도 연출: 반지름·그림자 확산·농도·착지 링을 한 계산(ballAirLook)에서 꺼내 쓴다 */
    var air = ballAirLook();
    var zpx = air.zpx;
    var r = air.r;
    if (ball.z > 0.05 || zpx > 0.6) {
      /* v61 — 바닥 그림자 역동성
         · 높을수록 잔디 위에 **넓게 퍼지고** 옅어진다(공이 떠 있다는 신호)
         · 지면에 가까울수록 공 크기에 맞게 **수축하며 진해진다**(착지 직전)
         → v50의 '작아지기'와 반대 방향. 착지 예고가 화면에서 읽힌다. */
      var hiK = air.hiK;                    /* 0 = 지면 · 1 = 높은 로빙 */
      var spread = air.spread;              /* 높을수록 퍼짐 */
      var shA = air.alpha;                  /* 높을수록 옅게 */
      var srx = air.srx, sry = air.sry;
      ctx.save();
      var shg = ctx.createRadialGradient(bp.x, bp.y, 0, bp.x, bp.y, srx);
      shg.addColorStop(0, 'rgba(4,20,15,' + shA.toFixed(3) + ')');
      shg.addColorStop(0.55, 'rgba(4,20,15,' + (shA * (1 - hiK * 0.30)).toFixed(3) + ')');
      shg.addColorStop(1, 'rgba(4,20,15,0)');
      ctx.fillStyle = shg;
      ctx.beginPath();
      ctx.ellipse(bp.x, bp.y, srx, sry, 0, 0, Math.PI * 2);
      ctx.fill();
      ctx.restore();
      /* v96 ② — 공중볼 고도 그래픽(점선 타원 + 고도 점선). 높이가 있을 때만 옅게 */
      v96AirCue(bp, air);
      /* v83 — v61의 점선 착지 링·중심점, 그림자→공을 잇는 세로 점선(band)은 걷어냈다.
         인위적인 가이드 없이 **공 본체 + 바닥의 작은 타원 그림자**만으로 높이를 읽는다
         (포켓리그 스토리2처럼 HUD가 없는 깔끔한 화면). */
    }
    if (ball.kind === 'shot') {
      /* v83 — 주황색 불꽃 원 대신 짧고 밝은 흰 잔광. 잔상 본체는 drawShotTrail 이 그린다. */
      var byy = bp.y - zpx - r;
      var gr2 = ctx.createRadialGradient(bp.x, byy, 1, bp.x, byy, r * 2.6);
      gr2.addColorStop(0, 'rgba(255,255,255,0.40)');
      gr2.addColorStop(0.55, 'rgba(232,246,255,0.15)');
      gr2.addColorStop(1, 'rgba(210,240,255,0)');
      ctx.fillStyle = gr2;
      ctx.beginPath(); ctx.arc(bp.x, byy, r * 2.6, 0, Math.PI * 2); ctx.fill();
    }
    drawMatchBall(bp.x, bp.y - zpx - r * 0.35, r, bp.y);
    /* v97b ① — 공을 다 그린 뒤에 공 소유자 이름표를 그린다(공이 이름 글자를 덮지 않게) */
    if (carrierPlate) {
      drawNamePlate(carrierPlate.p, carrierPlate.cx, carrierPlate.y, carrierPlate.tf);
      carrierPlate = null;
    }
    v97bt.ball = { x: Math.round(bp.x * 10) / 10, y: Math.round((bp.y - zpx - r * 0.35) * 10) / 10,
      r: Math.round(ballDrawR() * 100) / 100 };
    /* v71 QA — 실제로 '그려진' 공 좌표(서브프레임 보간 결과)를 남긴다 */
    v71t.drawBall = { x: Math.round(bp.x * 100) / 100, y: Math.round((bp.y - zpx) * 100) / 100,
      z: Math.round(ball.z * 1000) / 1000, a: Math.round(renderAlpha * 1000) / 1000,
      kind: ball.kind, carry: ball.carrier ? ball.carrier.name : null };
    drawNetRipple();
    drawV95Mark();
    ctx.restore();

    /* v30 — 세리머니 → 킥오프 사이 짧은 암전 전환 (피치 위에서만, HUD는 살아 있음) */
    if (fadeFx.t > 0) {
      var fk2 = 1 - clamp(fadeFx.t / fadeFx.t0, 0, 1);
      ctx.save();
      ctx.fillStyle = 'rgba(3,16,13,' + (Math.sin(fk2 * Math.PI) * 0.55).toFixed(3) + ')';
      ctx.fillRect(0, 0, W, H);
      ctx.restore();
    }

    /* v91 — 골 도파민: 비네트 → 폭죽 → GOAL!! 팝업 (HUD·스코어보드보다 아래) */
    drawGoalVig();
    drawGoalFire();
    drawGoalPop();
    drawGoalMiniCut();          /* v105 — 배속 미니 초상화 컷인 */

    /* v17 — 관중석 반짝임·깃발 (화면 고정 레이어) */
    drawCrowdFx();

    /* v20 ① — 터치라인 지시 콜아웃 (피치 위 짧은 지시 보드) */
    drawTouchCallout();
    /* v45 — 전술 효과 콜아웃 */
    drawTacCall();

    /* 골 전광판 — 짧게 슬라이드 인/아웃 */
    if (flash.t > 0) { drawScoreboard(); }

    if (artGateOn) {
      var headTotal = 0, headOk = 0, kk2;
      for (kk2 in heads) {
        if (heads.hasOwnProperty(kk2)) { headTotal++; if (heads[kk2].ready) { headOk++; } }
      }
      var ready = headOk;
      var total = headTotal || 1;
      var pct = clamp(ready / total, 0, 1);
      ctx.fillStyle = 'rgba(3,16,13,0.82)';
      ctx.fillRect(0, 0, W, H);
      ctx.textAlign = 'center';
      ctx.fillStyle = '#0d2a24';
      ctx.fillStyle = '#eaffd0';
      ctx.font = '900 17px system-ui, sans-serif';
      ctx.fillText('선수단 입장 중', W / 2, H / 2 - 16);
      ctx.font = '700 11px system-ui, sans-serif';
      ctx.fillStyle = 'rgba(233,244,221,.72)';
      ctx.fillText('원형 초상화 ' + ready + ' / ' + total + '명 준비', W / 2, H / 2 + 6);
      var bw = Math.min(240, W * 0.46), bh = 6;
      ctx.fillStyle = 'rgba(255,255,255,.14)';
      roundRect(W / 2 - bw / 2, H / 2 + 18, bw, bh, 3); ctx.fill();
      ctx.fillStyle = '#c8f169';
      roundRect(W / 2 - bw / 2, H / 2 + 18, Math.max(2, bw * pct), bh, 3); ctx.fill();
      ctx.textAlign = 'left';
    }
    if (M.halftime && M.running) {
      ctx.fillStyle = 'rgba(4,20,16,0.55)';
      ctx.fillRect(0, H / 2 - 22, W, 44);
      ctx.fillStyle = '#d6ff8a';
      ctx.font = '800 16px system-ui, sans-serif';
      ctx.textAlign = 'center';
      ctx.fillText('하프타임', W / 2, H / 2 + 6);
      ctx.textAlign = 'left';
    }
    if (M.paused && M.running && !M.halftime && !artGateOn && !qaPauseHide) {
      ctx.fillStyle = 'rgba(4,20,16,0.45)';
      ctx.fillRect(0, 0, W, H);
      ctx.fillStyle = '#eaffd0';
      ctx.font = '800 15px system-ui, sans-serif';
      ctx.textAlign = 'center';
      ctx.fillText('일시정지', W / 2, H / 2 + 5);
      ctx.textAlign = 'left';
    }
    if (swap) {
      for (si = 0; si < players.length; si++) {
        sp = players[si];
        sp.x = sp._x; sp.y = sp._y;
      }
      ball.x = ball._x; ball.y = ball._y; ball.z = ball._z;
    }
  }

  M.v21 = function () {
    return {
      stall: { t: Math.round(ownHalfT * 100) / 100, side: ownHalfSide, warn: v21t.stallWarn, break: v21t.stallBreak, long: v21t.stallLong, backPassBlocked: v21t.backPassBlocked },
      shots: { clear: v21t.clearShots, box: v21t.boxShots, forwardPass: v21t.forwardPass },
      render: { alpha: Math.round(renderAlpha * 1000) / 1000, frames: v21t.frames, steps: v21t.steps, ratio: v21t.steps ? Math.round(v21t.frames / v21t.steps * 1000) / 1000 : null },
      hud: (function () { var h = hudState(); return { poss: h.poss, xg: h.xg, shots: h.shots, onTarget: h.onTarget, top: h.ratings.top, low: h.ratings.low }; })()
    };
  };

  /* ─────────────────────────  v21 계측  ───────────────────────── */

  /* v16 계측: 프레임 단위 선수 좌표·토큰 반지름 — 겹침·GK 밀집·블록 위치를 실측한다 */
  /* ─────────────────────────  v25 검증용 상태 조회  ─────────────────────────
     활성 전술카드·오버레이·파티클·킥오프 세리머니를 한 번에 돌려준다.
     (브라우저 콘솔 `DS.Match.v25()`) */
  M.v25 = function () {
    var i, list = activeCardList(), out = [], q, aceFx = [];
    for (i = 0; i < list.length; i++) {
      q = list[i];
      out.push({
        key: q.key, fx: q.fx, name: q.name, color: q.color, tag: q.tag,
        left: Math.round((buffs[q.fx] || 0) * 10) / 10, dur: q.dur,
        life: Math.round(cardLife(q) * 100) / 100,
        ace: cardAce[q.fx] ? cardAce[q.fx].name : ''
      });
      if (cardAce[q.fx]) { aceFx.push(q.fx); }
    }
    return {
      cards: v25t.cards, cardHits: cardHitCount, active: out,
      overlayFrames: v25t.overlays, parts: parts.length, maxParts: v25t.maxParts, spawn: v25t.spawn,
      kinds: v25t.kinds || {},
      decals: decals.length, confetti: v25t.confetti, diveFrames: v25t.dive,
      tackles: v25t.tackle, saves: v25t.save, kickSwing: v25t.kickSwing, passWave: v25t.passWave,
      chain: v25t.chain, kickoff: v25t.kickoff, kickoffPass: v25t.kickoffPass,
      kick: kick ? { label: kick.label, side: kick.side, t: Math.round(kick.t * 100) / 100, t0: kick.t0 } : null,
      half: halfNo, aceFx: aceFx,
      team: { home: TEAM_FX.home.ring, away: TEAM_FX.away.ring },
      phase: play.phase, clock: Math.round(M.clock * 10) / 10,
      carrier: ball.carrier ? ball.carrier.name : null
    };
  };

  M.inspect = function () {
    var i, p, out = [];
    for (i = 0; i < players.length; i++) {
      p = players[i];
      if (p.off) { continue; }
      var g = scr(p.x, p.y);
      out.push({
        side: p.side, pos: p.pos, name: p.name, gk: isGK(p), carrier: ball.carrier === p,
        x: Math.round(p.x * 100) / 100, y: Math.round(p.y * 100) / 100,
        bx: Math.round(p.baseX * 100) / 100, by: Math.round(p.baseY * 100) / 100,
        tx: Math.round(p.tx * 100) / 100, ty: Math.round(p.ty * 100) / 100,
        sx: Math.round(g.x * 10) / 10, sy: Math.round(g.y * 10) / 10,
        r: Math.round(Math.max(5.6, SPR_H * g.s * TOKEN_R) * tokenScale() * 10) / 10,
        kind: p.kind, moving: !!p.moving,
        bubble: p.bubble ? p.bubble.text : null,
        slot: p.boxSlot ? p.boxSlot.name : null,
        stam: Math.round(p.stam)
      });
    }
    return {
      t: Math.round(simTime * 1000) / 1000, clock: Math.round(M.clock * 10) / 10,
      phase: play.phase, stage: play.stage, atk: play.atkSide,
      ball: { x: Math.round(ball.x * 10) / 10, y: Math.round(ball.y * 10) / 10, carrier: ball.carrier ? ball.carrier.name : null, kind: ball.kind },
      view: { w: W, h: H, sprH: SPR_H, tokenR: TOKEN_R, tokenScale: tokenScale(), camMode: camMode, camZ: Math.round(cam.z * 1000) / 1000, sepK: SEP_K, field: field },
      sepMove: Math.round(sepMove * 1000) / 1000,
      recoverT: Math.round(play.recoverT * 100) / 100, recoverSide: play.recoverSide,
      p: out
    };
  };

  /* ─────────────────────────  v18 검증용 상태 조회  ─────────────────────────
     GK 배급 통계 · 3줄 블록 라인/폭/몰림 · 오프사이드 트랩 일자성 · 스로인 교차점을
     한 번에 돌려준다. (브라우저 콘솔 `DS.Match.v18()`) */
  function qaMean(a) { var s = 0, i; for (i = 0; i < a.length; i++) { s += a[i]; } return a.length ? s / a.length : null; }
  function qaSd(a) {
    if (a.length < 2) { return null; }
    var m = qaMean(a), s = 0, i;
    for (i = 0; i < a.length; i++) { s += (a[i] - m) * (a[i] - m); }
    return Math.sqrt(s / a.length);
  }
  function qaMaxWin(xs, win) {
    if (!xs.length) { return 0; }
    var s = xs.slice().sort(function (a, b) { return a - b; }), best = 0, i, j;
    for (i = 0; i < s.length; i++) {
      j = i;
      while (j < s.length && s[j] - s[i] <= win) { j++; }
      if (j - i > best) { best = j - i; }
    }
    return best;
  }
  M.v18 = function () {
    var sides = ['home', 'away'], out = { block: {}, gk: null, throws: null, trap: null }, si, i, p;
    out.gk = {
      decisions: v18t.gkDecision, short: v18t.gkShort, long: v18t.gkLong,
      clear: v18t.gkClear, dribbleBlocked: v18t.gkDribble
    };
    out.passOut = v18t.passOut;
    try { out.passOutLog = v18t.passOutLog || []; } catch (e) { out.passOutLog = []; }
    out.passClamp = v18t.passClamp;
    out.knockOut = v18t.knockOut;
    out.trap = {
      on: buffOf('offside') > 0, lineY: Math.round(v18t.trapLineY * 10) / 10,
      frames: v18t.trapFrames,
      flatSd: v18t.trapSdN ? Math.round(v18t.trapSdSum / v18t.trapSdN * 100) / 100 : null,
      caught: v18t.trapCaught, liveFrames: v18t.trapLive, zoneFrames: v18t.trapZone
    };
    out.throws = v18t.throws.slice(-6);
    out.spLaunch = v18t.spLaunch.slice(-60);
    for (si = 0; si < 2; si++) {
      var side = sides[si];
      var b = blockOf(side);
      var df = [], mf = [], fw = [], xs = [];
      for (i = 0; i < players.length; i++) {
        p = players[i];
        if (p.side !== side || p.off || isGK(p)) { continue; }
        xs.push(p.x);
        var g = groupOf(p);
        if (g === 'DF') { df.push(p.y); } else if (g === 'MF') { mf.push(p.y); } else { fw.push(p.y); }
      }
      var lo = 999, hi = -999;
      for (i = 0; i < xs.length; i++) { if (xs[i] < lo) { lo = xs[i]; } if (xs[i] > hi) { hi = xs[i]; } }
      out.block[side] = {
        lineDF: Math.round(b.dfY * 10) / 10, lineMF: Math.round(b.mfY * 10) / 10, lineFW: Math.round(b.fwY * 10) / 10,
        bank: Math.round((b.mfY - b.dfY) * 10) / 10, fwGap: Math.round((b.fwY - b.mfY) * 10) / 10,
        flat: !!b.flat,
        rowDF: df.length ? Math.round(qaMean(df) * 10) / 10 : null,
        rowMF: mf.length ? Math.round(qaMean(mf) * 10) / 10 : null,
        rowFW: fw.length ? Math.round(qaMean(fw) * 10) / 10 : null,
        sdDF: df.length ? Math.round(qaSd(df) * 100) / 100 : null,
        width: xs.length ? Math.round((hi - lo) * 10) / 10 : 0,
        maxIn22: qaMaxWin(xs, 22), players: xs.length,
        pressers: pressConfig(side).n
      };
    }
    return out;
  };

  /* ───────────────────────  v19 ④ — 경기 후 FM식 리포트 계측  ───────────────────────
     · 슈팅 로그: shoot/resolveShot·세트피스 헤더가 남기는 {side,x,y,xg,onTarget,isGoal,min,scorer}
     · 평균 포지션: 오픈 플레이에서 0.3초마다 전 선수 좌표를 누적
     · 패스 연결망: kickPass의 from→to 촐을 누적
     M.report()로 한 번에 돌려주고, game.js 상세 결과서가 2D 미니피치로 그린다. */
  function v19Summary() {
    var n = 0, k;
    for (k in posAcc) { if (posAcc.hasOwnProperty(k)) { n += 1; } }
    return {
      transitions: { home: v19t.trans.home, away: v19t.trans.away },
      transThrough: v19t.transThrough, transRuns: v19t.transRuns,
      wallTries: v19t.wallTries, wallPass: v19t.wallPass, cutback: v19t.cutback,
      overlap: { home: v19t.overlap.home, away: v19t.overlap.away },
      invert: { home: v19t.invert.home, away: v19t.invert.away },
      counterPressBurst: { home: v19t.burst.home, away: v19t.burst.away },
      press3Frames: v19t.press3,
      aiPosture: aiPosture, aiShifts: v19t.aiShifts.slice(),
      contest: v19t.contest, headers: v19t.header,
      secondBalls: v19t.secondBall, clearances: v19t.clearance,
      shotsLogged: shotLog.length, avgRows: n
    };
  }

  function samplePositions() {
    var i, p, r;
    for (i = 0; i < players.length; i++) {
      p = players[i];
      if (p.off || isGK(p)) { continue; }
      r = posAcc[p.player.id];
      if (!r) { r = posAcc[p.player.id] = { side: p.side, name: p.name, pos: p.pos, x: 0, y: 0, n: 0 }; }
      r.x += p.x; r.y += p.y; r.n += 1;
      r.name = p.name; r.pos = p.pos;
    }
  }

  function reportData() {
    var out = { shots: [], avg: { home: [], away: [] }, net: { home: [], away: [] }, v19: v19Summary() };
    var i, k, r, s, sd, key, rec, fa, ta, arr, byId = {};
    for (i = 0; i < shotLog.length; i++) {
      s = shotLog[i];
      out.shots.push({
        side: s.side, x: s.x, y: s.y, xg: s.xg,
        onTarget: s.onTarget, isGoal: s.isGoal, min: s.min, scorer: s.scorer, set: !!s.set
      });
    }
    for (k in posAcc) {
      if (!posAcc.hasOwnProperty(k)) { continue; }
      r = posAcc[k];
      byId[k] = r;
      if (!r.n) { continue; }
      out.avg[r.side].push({
        id: k, name: r.name, sn: short(r.name), pos: r.pos,
        x: Math.round(r.x / r.n * 10) / 10, y: Math.round(r.y / r.n * 10) / 10, n: r.n
      });
    }
    /* 정렬: 수비→중원→공격, 같은 그룹은 폭(x) 순 — 리포트에서 라인이 흔들리지 않게 */
    var order = { CB: 1, LB: 1, RB: 1, LWB: 1, RWB: 1, DM: 2, CM: 2, AM: 2, LWF: 3, RWF: 3, ST: 4, FW: 4 };
    for (i = 0; i < 2; i++) {
      sd = i === 0 ? 'home' : 'away';
      out.avg[sd].sort(function (a, b) {
        var d = (order[a.pos] || 5) - (order[b.pos] || 5);
        return d !== 0 ? d : a.x - b.x;
      });
      arr = [];
      for (key in passNet[sd]) {
        if (!passNet[sd].hasOwnProperty(key)) { continue; }
        rec = passNet[sd][key];
        fa = byId[rec.fromId];
        ta = byId[rec.toId];
        if (!fa || !ta || !fa.n || !ta.n) { continue; }
        arr.push({
          from: short(rec.from), to: short(rec.to), n: rec.n,
          x1: Math.round(fa.x / fa.n * 10) / 10, y1: Math.round(fa.y / fa.n * 10) / 10,
          x2: Math.round(ta.x / ta.n * 10) / 10, y2: Math.round(ta.y / ta.n * 10) / 10
        });
      }
      arr.sort(function (a, b) { return b.n - a.n; });
      out.net[sd] = arr.slice(0, 10);
    }
    return out;
  }

  /* v19 검증용 상태 조회 (전환·원투·AI 포스처·세트피스 경합 계측) */
  M.v19 = function () { return v19Summary(); };
  /* 상세 결과서용 리포트 (슈팅 로그 · 평균 포지션 · 패스 연결망) */
  M.report = function () { return reportData(); };

  /* 검증용 상태 조회 (포메이션·전술·카드가 실제 좌표에 반영됐는지) */
  M.probe = function () {    var i, p, h = [], a = [];
    for (i = 0; i < players.length; i++) {
      p = players[i];
      var row = {
        pos: p.pos, name: p.name, x: Math.round(p.x), y: Math.round(p.y),
        pic: (p.player && p.player.pic) || null,
        head: (function () { var hrec = heads[(p.player && p.player.pic) || 1]; return hrec && hrec.ready ? 'loaded' : 'pending'; })(),
        tx: Math.round(p.tx), ty: Math.round(p.ty), kind: p.kind,
        pose: poseOf(p), moving: !!p.moving, support: !!(p.supportT > 0), run: !!(p.runT > 0),
        stam: Math.round(p.stam), tokenR: Math.round(SPR_H * scr(p.x, p.y).s * TOKEN_R * tokenScale() * 10) / 10,
        ring: p.side === 'home' ? TEAM_FX.home.ring : TEAM_FX.away.ring, gk: isGK(p),
        carrier: ball.carrier === p, ringColor: (p.side === 'home' ? 'blue' : 'red'),
        bodySprite: false,
        bubble: p.bubble ? p.bubble.text : null,
        screen: (function () {
          var g = scr(p.x, p.y);
          return { x: Math.round(g.x), y: Math.round(g.y), scale: Math.round(g.s * 100) / 100, sprH: Math.round(SPR_H * g.s) };
        })(),
        art: (function () { var rec = heads[(p.player && p.player.pic) || 1]; return rec && rec.ready ? 'loaded' : 'pending'; })()
      };
      if (p.side === 'home') { h.push(row); } else { a.push(row); }
    }
    var pcs = pressConfig('home');
    var ready = 0, kk;
    for (kk in heads) { if (heads.hasOwnProperty(kk) && heads[kk].ready) { ready++; } }
    return {
      clock: minute(), phase: play.phase, stage: play.stage, sit: play.sitKey, paused: M.paused, halftime: M.halftime,
      running: M.running, speed: M.speed,
      /* v29 — 세트피스 대형·전술 상성 QA용 */
      setpiece: play.setpiece ? { type: play.setpiece.type, side: play.setpiece.side, timer: Math.round(play.setpiece.t * 100) / 100 } : null,
      touch: { mentality: touch.mentality, pressing: touch.pressing, line: touch.line, focus: touch.focus },
      v38: { ctac: ctacState(), lock: { home: lockCount.home, away: lockCount.away }, formFactor: Math.round(formFactor * 1000) / 1000, formAway: Math.round(formFactorAway * 1000) / 1000 },
      view: {
        mode: 'landscape', w: W, h: H, sprH: SPR_H, field: field,
        pitchImage: !!(pitchImg && pitchImg.naturalWidth),
        loadingGate: artGateOn, loadingLeft: headLeft,
        portraitsReady: ready, portraitsTotal: (function () { var n = 0; for (kk in heads) { if (heads.hasOwnProperty(kk)) { n++; } } return n; })(),
        homeAttack: 'left→right', awayAttack: 'right→left'
      },
      ball: { x: Math.round(ball.x), y: Math.round(ball.y), z: Math.round(ball.z * 10) / 10, vz: Math.round(ball.vz), kind: ball.kind, shot: !!ball.shot },
      passLine: play.passLine ? true : false,
      formation: {
        home: formationOf('home'), away: formationOf('away'), tactic: tactic,
        styleHome: styleKeyOf('home'), styleAway: styleKeyOf('away'),
        morphHome: morphOf('home'), morphAway: morphOf('away'),
        lineHome: Math.round(lineYOf('home')), lineAway: Math.round(lineYOf('away')),
        pressHome: Math.round(pcs.press), pressers: pcs.n,
        pressAway: Math.round(pressConfig('away').press), pressersAway: pressConfig('away').n,
        shape: shapeOf('home'),
        bankMf: Math.round(bankYOf('home', 'MF')), bankFw: Math.round(bankYOf('home', 'FW')),
        mfRowY: (function () { var s = 0, n = 0, j; for (j = 0; j < players.length; j++) { if (players[j].side === 'home' && isMidGroup(players[j]) && !players[j].off) { s += players[j].y; n++; } } return n ? Math.round(s / n) : null; })(),
        dfRowY: Math.round(defLineY('home')),
        dfRowYAway: Math.round(defLineY('away')),
        mfRowYAway: (function () { var s = 0, n = 0, j; for (j = 0; j < players.length; j++) { if (players[j].side === 'away' && isMidGroup(players[j]) && !players[j].off) { s += players[j].y; n++; } } return n ? Math.round(s / n) : null; })(),
        widthAway: (function () { var lo = 999, hi = -999, j; for (j = 0; j < players.length; j++) { if (players[j].side === 'away' && !isGK(players[j]) && !players[j].off) { lo = Math.min(lo, players[j].x); hi = Math.max(hi, players[j].x); } } return hi > lo ? Math.round(hi - lo) : 0; })(),
        widthHome: (function () { var lo = 999, hi = -999, j; for (j = 0; j < players.length; j++) { if (players[j].side === 'home' && !isGK(players[j]) && !players[j].off) { lo = Math.min(lo, players[j].x); hi = Math.max(hi, players[j].x); } } return hi > lo ? Math.round(hi - lo) : 0; })()
      },
      support: {
        count: (play.supList || []).length,
        names: (play.supList || []).map(function (s) { return s.name; }),
        carriers: ball.carrier ? ball.carrier.name : null
      },
      fx: {
        ripples: ripples.length, shake: Math.round(shake.t * 100) / 100,
        flash: Math.round(flash.t * 100) / 100, passLine: play.passLine ? 1 : 0
      },
      buffs: (function () { var o = [], k; for (k in buffs) { if (buffs[k] > 0) { o.push(k); } } return o; })(),
      tele: { pass: tele.pass, press: tele.press, swarm: tele.swarm, longwin: tele.longwin },
      home: h, away: a
    };
  };

  /* ─────────────── v20 ① — 라이브 터치라인 지시 API ─────────────── */
  function touchLabel(key, val) {
    var d = TOUCH_DEF[key], i;
    if (!d) { return ''; }
    for (i = 0; i < d.opts.length; i++) { if (d.opts[i].v === val) { return d.opts[i].short; } }
    return val;
  }
  function touchExplain(key, val) {
    if (key === 'mentality') {
      return val === 'defensive' ? '블록을 내리고 안전하게.' : val === 'attacking' ? '라인을 올리고 전진 인원을 늘립니다.'
        : val === 'allout' ? '전원 전진, 마지막 승부수!' : '간격을 지키며 상황을 봅니다.';
    }
    if (key === 'pressing') {
      return val === 'low' ? '압박선을 내리고 지칠 때까지 기다립니다.' : val === 'high' ? '상대 후방 빌드업부터 물어뜯습니다.'
        : '반경과 인원을 평소대로.';
    }
    if (key === 'line') {
      return val === 'deep' ? '수비 라인을 내려 뒷공간을 지웁니다.' : val === 'high' ? '하이 라인으로 압축합니다.'
        : '표준 높이를 유지합니다.';
    }
    return val === 'left' ? '왼쪽 측면으로 수를 모읍니다.' : val === 'right' ? '오른쪽 측면으로 수를 모읍니다.'
      : '중앙 하프스페이스로 찌릅니다.';
  }

  /* ═══════════ v29 — 전술 상성 실시간 피드백 ═══════════
     "내 지시가 상대 성향의 급소를 찔렀는가"를 수치가 아니라 플레이로 알려 준다.
     스카우팅 리포트의 카운터 팁과 같은 어휘를 쓴다(게겐프레싱 → 압박선 내리기 등). */
  var MATCHUP_RULES = {
    gegenpress: [
      { key: 'gp-low', test: function () { return touch.pressing === 'low'; },
        tag: '🎯 전술 적중!', text: '게겐프레싱 상대 — 압박선을 내려 1선 압박에 말려들지 않고 곧바로 전방으로 넘깁니다' },
      { key: 'gp-deep', test: function () { return touch.line === 'deep'; },
        tag: '🚫 봉쇄!', text: '상대 하이 프레스의 등 뒤 공간을 지웠습니다' }
    ],
    tikitaka: [
      { key: 'tk-high', test: function () { return touch.pressing === 'high'; },
        tag: '🎯 전술 적중!', text: '티키타카의 짧은 빌드업을 전방 압박으로 끊습니다 — 중앙 삼각 봉쇄' }
    ],
    counter: [
      { key: 'ct-high', test: function () { return touch.line === 'high'; },
        tag: '🎯 전술 적중!', text: '두 줄 블록 위로 라인을 올려 조르고, 탈취 뒤 역습 대비는 DH 둘로 남겼습니다' }
    ],
    wingplay: [
      { key: 'wp-center', test: function () { return touch.focus === 'center'; },
        tag: '🎯 전술 적중!', text: '측면을 크게 벌린 상대 — 비어 있는 중앙 하프스페이스로 찌릅니다' },
      { key: 'wp-high', test: function () { return touch.pressing === 'high'; },
        tag: '🎯 전술 적중!', text: '겹쳐 오는 풀백의 터치라인을 전방 압박으로 먼저 지웁니다' }
    ],
    hybrid3241: [
      { key: 'hb-high', test: function () { return touch.pressing === 'high'; },
        tag: '🎯 전술 적중!', text: '가변 3-2-4-1이 변형되는 첫 패스 줄을 압박합니다' }
    ],
    direct: [
      { key: 'dc-deep', test: function () { return touch.line === 'deep'; },
        tag: '🎯 전술 적중!', text: '직선 롱볼 — 수비 라인을 내려 뒷공간을 지우고 세컨볼을 먼저 잡습니다' }
    ]
  };

  function matchupState() {
    var oppKey = styleKeyOf('away');
    var list = MATCHUP_RULES[oppKey] || [], i, rule = null;
    for (i = 0; i < list.length; i++) { if (list[i].test()) { rule = list[i]; break; } }
    return {
      oppKey: oppKey, oppName: styleOf('away').name, oppPosture: aiPosture,
      active: rule ? { key: rule.key, tag: rule.tag, text: rule.text } : null,
      hits: v29t.matchup.hits.slice(-8),
      fx: { t: Math.round(matchupFx.t * 100) / 100, tag: matchupFx.tag, text: matchupFx.text, key: matchupFx.key, tone: matchupFx.tone },
      label: rule ? (rule.tag + ' ' + rule.text) : null
    };
  }

  function matchupHit(key, tag, text, tone) {
    var mn = Math.round(simTime / PER_MIN);
    if (v29t.matchup.lastKey === key && mn - v29t.matchup.lastMin < 6) { return; }
    v29t.matchup.lastKey = key;
    v29t.matchup.lastMin = mn;
    v29t.matchup.hits.push({ min: mn, key: key, tag: tag, text: text });
    if (v29t.matchup.hits.length > 24) { v29t.matchup.hits.shift(); }
    matchupFx = { t: matchupFx.t0, t0: 4.4, tag: tag, text: text, tone: tone || 'hit', key: key };
    v29t.matchup.active = { key: key, tag: tag, text: text, min: mn };
    say(tag + ' ' + text, 'tactic');
    if (cfg && cfg.onMatchup) { try { cfg.onMatchup(matchupState()); } catch (eM) { /* noop */ } }
  }

  function evalMatchup(force) {
    var oppKey = styleKeyOf('away');
    var list = MATCHUP_RULES[oppKey] || [], i, rule = null;
    for (i = 0; i < list.length; i++) { if (list[i].test()) { rule = list[i]; break; } }
    if (!rule) { v29t.matchup.lastKey = null; return null; }
    if (!force && v29t.matchup.lastKey === rule.key) { return null; }
    matchupHit(rule.key, rule.tag, rule.text);
    return rule;
  }

  /* v29 ① — 사이드 전환 성공/실패 계측 + 피드백 */
  function noteSwitchDone(rv, ok) {
    var sw = v29t.lastSwitch;
    if (sw && !sw.done) {
      sw.done = true; sw.ok = !!ok;
      if (ok) { v29t.switchDone += 1; } else { v29t.switchFail += 1; }
    }
    if (ok && rv && rv.side === 'home') { missionT.switch += 1; }
    if (ok && rv) {
      matchupHit('switch-ok', '⚡ 사이드 전환 적중!',
        U.josa(short(rv.name), '이/가') + ' 반대편 폭에서 공을 잡았습니다 — 압박을 통째로 벗겨냈습니다');
      say('↔ 사이드 전환 성공! ' + U.josa(short(rv.name), '이/가') + ' 반대편에서 공을 잡습니다 — 수비가 흔들립니다.', 'tactic');
    }
  }
  /* v29 ①-b — 뒷공간 스루패스 성공 */
  function noteThroughDone(rv) {
    if (!rv) { return; }
    matchupHit('through-ok', '⚡ 뒷공간 침투 적중!',
      U.josa(short(rv.name), '이/가') + ' 수비 라인 뒤에서 공을 받습니다');
    /* v45 — 라인 브레이크 카드가 켜진 동안의 뒷공간 적중은 콜아웃으로 띄운다 */
    if (buffOf('through') > 0) { v45t.throughOk += 1; tacCall('🎯 침투!', '#9ff0c4'); }
  }

  /* v45 — 터치라인 지시 변경 시 '무엇이 달라지는지' 한 줄 요약 (콜아웃 두 번째 줄) */
  function touchFxLine(key, val) {
    if (key === 'mentality') {
      if (val === 'defensive') { return '침투 −1 · 슈팅 −16% · 걷어내기 ↑ · 라인 −12'; }
      if (val === 'attacking') { return '침투 +1 · 슈팅 +15% · 라인 +10 · 풀백 전진'; }
      if (val === 'allout') { return '침투 +2 · 슈팅 +30% · 압박 +22 · 뒷공간 위험'; }
      return '표준 대형 · 슈팅 100% · 라인 유지';
    }
    if (key === 'pressing') {
      if (val === 'low') { return '압박 −22 · 접근 속도 −8% · 블록 유지'; }
      if (val === 'high') { return '압박 +24 · 접근 속도 +9% · 최대 3인 압박'; }
      return '압박 표준 · 접근 속도 100%';
    }
    if (key === 'line') {
      if (val === 'deep') { return '수비 라인 −12 · 뒷공간 보호 · 블록 내림'; }
      if (val === 'high') { return '수비 라인 +12 · 오프사이드 유도 · 뒷공간 노출'; }
      return '수비 라인 표준';
    }
    return '공격 루트 · 패스·침투 방향이 바뀝니다';
  }

  M.touchDef = TOUCH_DEF;
  M.touchState = function () {
    var sh = shapeOf('home'), pc = pressConfig('home'), b = blockOf('home');
    return {
      mentality: touch.mentality, pressing: touch.pressing, line: touch.line, focus: touch.focus,
      labels: { mentality: touchLabel('mentality', touch.mentality), pressing: touchLabel('pressing', touch.pressing), line: touchLabel('line', touch.line), focus: touchLabel('focus', touch.focus) },
      shape: { name: sh.name, bank: sh.bank, bankW: sh.bankW, width: sh.width, press: sh.press, runs: sh.runs, fbPush: sh.fbPush },
      lineY: Math.round(lineYOf('home') * 10) / 10,
      block: { dfY: Math.round(b.dfY * 10) / 10, mfY: Math.round(b.mfY * 10) / 10, fwY: Math.round(b.fwY * 10) / 10, widthK: Math.round(b.widthK * 100) / 100, pull: b.pull },
      press: { n: pc.n, radius: Math.round(pc.radius * 10) / 10, value: Math.round(pc.press) },
      focusX: touch.focus === 'balance' ? 50 : TOUCH_FOCUS_X[touch.focus],
      changes: v20t.touch.changes, callout: Math.round(touchFx.t * 100) / 100,
      callouts: v20t.touch.callouts,
      draw: v20t.calloutDraw || 0, rect: v20t.calloutRect || null,
      last: v20t.touch.last
    };
  };
  M.setTouch = function (key, val) {
    var d = TOUCH_DEF[key], ok = false, i, p, cap = null;
    if (!d) { return false; }
    for (i = 0; i < d.opts.length; i++) { if (d.opts[i].v === val) { ok = true; } }
    if (!ok || touch[key] === val) { return false; }
    var from = touch[key];
    touch[key] = val;
    touchCount += 1;
    blockCache.frame = -1;                     /* 다음 프레임에 새 대형을 바로 계산 */
    v20t.touch.changes += 1;
    v20t.touch.last = { min: minute(), key: key, from: from, to: val };
    v20t.touch.callouts += 1;
    touchFx = { t: touchFx.t0, t0: 2.6, label: d.label + ' · ' + touchLabel(key, val), tone: key, sub: touchFxLine(key, val) };
    for (i = 0; i < players.length; i++) {
      p = players[i];
      if (p.side === 'home' && !isGK(p) && !p.off) { cap = p; break; }
    }
    if (cap) { bubbleUnique(cap, '📋 ' + touchLabel(key, val), '#c8f169', 1.4); fxRing(cap, '#c8f169', 0.7); }
    say('📋 터치라인 지시 — ' + d.label + ' ' + touchLabel(key, val) + '. ' + touchFxLine(key, val), 'tactic');
    /* v29 ③ — 지시가 바뀌면 상대 성향과의 상성을 바로 재판단해 피드백을 띄운다 */
    try { evalMatchup(true); } catch (eMU) { /* noop */ }
    /* v74 — 포메이션 꿍합(fit)이 바뀌었으니 상성 보정을 다시 계산한다 */
    try { muBoot(); } catch (eMU2) { /* noop */ }
    if (cfg && cfg.onTouch) { cfg.onTouch(M.touchState()); }
    return true;
  };
  M.matchupState = matchupState;
  /* v74 — 상성 한 줄 안내. 같은 축은 9분에 한 번만(과하지 않게), 우리 팀만. */
  function muNote(side, ax) {
    if (!V74.on || !muT.ready || side !== 'home') { return; }
    var k = muAxis(side, ax);
    if (k <= 0.2) { return; }
    var key = side + ':' + ax;
    var mn = Math.round(simTime / PER_MIN);
    if (muT.hitAt[key] != null && mn - muT.hitAt[key] < 9) { return; }
    muT.hitAt[key] = mn;
    var TXT = {
      wing: '측면 2대1이 살아 있습니다 — 터치라인을 끝까지 써 보세요.',
      space: '상대 라인 뒤가 열렸습니다 — 한 번 더 찔러 보세요.',
      counter: '역습 한 방이 통합니다 — 탈취 직후 곧바로 앞으로!',
      center: '중앙 하프스페이스가 비었습니다 — 2선 침투를 계속.',
      block: '두 줄 블록이 상대 빌드업 길목을 잠그고 있습니다.',
      flankWall: '5백 두 줄이 상대 측면을 받아내고 있습니다.'
    };
    if (!TXT[ax]) { return; }
    v74t.notes += 1;
    matchupHit('v74-' + ax, '⚡ 상성 적중!', TXT[ax]);
  }
  /* v74 — 검증·UI 공용: 이 경기의 상성·궁합·가상 OVR */
  M.matchupInfo = function () {
    var out = { on: !!V74.on, ready: !!muT.ready, gap: 0, notes: v74t.notes, wingCross: { home: v74t.wingCross.home, away: v74t.wingCross.away } };
    if (!muT.ready) { return out; }
    out.home = muT.home; out.away = muT.away;
    out.gap = Math.round((muEdgeOf('home') - muEdgeOf('away')) * 100) / 100;
    out.label = muT.home.label;
    out.axes = muT.home.axes;
    return out;
  };
  M.v29 = function () {
    return {
      switch: {
        tries: v29t.switchTries, done: v29t.switchDone, fail: v29t.switchFail,
        last: v29t.lastSwitch, log: v29t.switches.slice(-6)
      },
      iso: {
        frames: v29t.isoFrames,
        avgFar: v29t.isoFrames ? Math.round(v29t.isoFarSum / v29t.isoFrames * 10) / 10 : null,
        minFar: v29t.isoFarMin === 999 ? null : Math.round(v29t.isoFarMin * 10) / 10,
        maxFar: v29t.isoFarMax ? Math.round(v29t.isoFarMax * 10) / 10 : null
      },
      setpiece: {
        corner: v29t.sp.corner, fk: v29t.sp.fk, wall: v29t.sp.wall, box: v29t.sp.box,
        near: v29t.sp.near, far: v29t.sp.far, back: v29t.sp.back, last: v29t.sp.last,
        layout: spLayout ? { type: spLayout.type, side: spLayout.side, near: spLayout.near, far: spLayout.far, slots: spLayout.slots } : null
      },
      matchup: matchupState(),
      header: { contest: v29t.headerContest, onTarget: v29t.headerOnTarget },
      arcCross: v29t.arcCross, drawArc: v29t.drawArc || 0
    };
  };
  /* v20 계측 (롤·주발·터치라인) */
  M.v20 = function () {
    var i, p, prof = { inverted: 0, traditional: 0, wingers: [] };
    for (i = 0; i < players.length; i++) {
      p = players[i];
      if (!isWingerPos(p)) { continue; }
      if (isInverted(p)) { prof.inverted += 1; } else { prof.traditional += 1; }
      prof.wingers.push({ side: p.side, name: p.name, pos: p.pos, foot: p.foot, role: mroleOf(p), inverted: isInverted(p) });
    }
    return {
      touch: M.touchState(),
      roles: {
        invertedCut: v20t.invertedCut, wideHold: v20t.wideHold, dmDrop: v20t.dmDrop,
        lateBox: v20t.lateBox, cfDrop: v20t.cfDrop, stBehind: v20t.stBehind, ifbIn: v20t.ifbIn
      },
      wingers: prof,
      shots: v20t.shots,
      focusPass: v20t.focusPass, focusRun: v20t.focusRun,
      press: {
        frames: v20t.pressFrames,
        avg: v20t.pressFrames ? Math.round(v20t.pressSum / v20t.pressFrames * 100) / 100 : 0,
        max: v20t.pressMax
      }
    };
  };

  /* v33 QA — 빠른 대량 경기 검증용 터보(그리기 생략). 하네스 밖에서는 켜지지 않는다. */
  M.qaTurbo = function (on) { qaTurbo = !!on; return qaTurbo; };
  M.qaMuOverride = function (v) { muT.override = (typeof v === 'number' && isFinite(v)) ? v : null; return muT.override; };
  /* v38b QA — 공의 화면 좌표(스크린샷 클로즈업용). CSS 픽셀 기준. */
  M.ballScreen = function () {
    var bp = scr(ball.x, ball.y), zpx = depthPx(ball.z), rc = canvas.getBoundingClientRect();
    return {
      x: Math.round(rc.left + bp.x), y: Math.round(rc.top + bp.y - zpx - ballBaseR() * 0.35),
      groundY: Math.round(rc.top + bp.y), z: Math.round(ball.z * 10) / 10,
      kind: ball.kind, r: Math.round(ballBaseR() * 100) / 100
    };
  };
  /* v38b QA — 대칭 OVR 무조작 밸런스 측정용 동기 시뮬(하네스 전용).
     rAF 루프·컷인 정지·하프타임 대기를 건너뛰고 step()만 60Hz로 돌린다.
     cfg.onHalftime 은 부르지 않으므로 UI 모달이 끼어들지 않는다. 일반 플레이에는 영향 없음. */
  M.qaSim = function (opts) {
    opts = opts || {};
    if (!M.running || M.phase === 'ended') { return null; }
    var qaWas = PK.qaAuto;
    PK.qaAuto = true;                 /* v92 — 하네스 시뮬은 PK 무대를 띄우지 않는다 */
    pkClose(true);
    var stepDt = 1 / 60;
    var maxSteps = Math.round((opts.maxMin || 110) * PER_MIN / stepDt);
    var n = 0;
    /* v45 QA — 특정 카드를 '항상 켜 둔 채' 90분을 돌린다(카드별 영향력 측정용).
       게임플레이 경로가 아니라 하네스 전용이다. */
    var hold = null;
    if (opts.holdCard) {
      hold = DS.cardOf(opts.holdCard);
      if (hold) { applyCard(hold); }
    }
    while (M.phase !== 'ended' && n < maxSteps) {
      if (cutinHold > 0) { cutinHold = 0; }
      if (M.paused) { M.paused = false; M.halftime = false; }
      if (hold && (buffs[hold.fx] || 0) <= 0.05) { applyCard(hold); }
      step(stepDt);
      n += 1;
    }
    PK.qaAuto = qaWas;
    var pos = possession.home / (possession.home + possession.away) * 100;
    return {
      steps: n, clock: Math.round(M.clock * 10) / 10, phase: M.phase,
      home: M.homeScore, away: M.awayScore,
      shots: { home: goalStats.homeShots, away: goalStats.awayShots },
      xg: { home: Math.round(homeXg * 100) / 100, away: Math.round(awayXg * 100) / 100 },
      poss: Math.round(pos * 10) / 10,
      formFactor: Math.round(formFactor * 1000) / 1000,
      formAway: Math.round(formFactorAway * 1000) / 1000,
      aiShifts: v19t.aiShifts.length,
      gap: Math.round(powerGap * 10) / 10
    };
  };
  /* v79 — 관리자 모드 '경기 스킵'. 가짜 점수가 아니라 실제 판정(step)을 90분 끝까지 그대로 돌린다.
     하프타임 팀 토크·컷인 대기는 건넌다(자동 진행과 같은 방식). 끝나면 endMatch 가
     cfg.onEnd → finishMatch 를 불러 결과서·승점·폼·FA컵 진출이 정상 경기와 똑같이 처리된다. */
  /* v113 — QA 전용: 전반 종료(하프타임)까지 실제 step 으로 돌린다.
     하프타임 진입 순간 cfg.onHalftime 이 불리므로 화면 시트도 실제 경로로 뜬다. */
  M.qaToHalf = function (maxSteps) {
    if (!M.running) { return null; }
    var n = 0, lim = maxSteps || Math.round(62 * PER_MIN / (1 / 60));
    while (!M.halftime && M.phase !== 'ended' && n < lim) { step(1 / 60); n += 1; }
    return { half: !!M.halftime, min: Math.round(minute()), paused: !!M.paused, n: n, score: M.homeScore + ':' + M.awayScore };
  };
  /* v113 — QA 전용: 목표 분까지 진행(하프타임 일시정지는 건넌다). 팀 토크 효과 구간 확인용 */
  M.qaRunTo = function (targetMin, maxSteps) {
    if (!M.running) { return null; }
    var t = Math.max(0, Math.min(90, targetMin || 46));
    var n = 0, lim = maxSteps || Math.round((t + 6) * PER_MIN / (1 / 60));
    while (minute() < t && M.phase !== 'ended' && n < lim) {
      if (M.paused) { M.paused = false; M.halftime = false; }
      step(1 / 60); n += 1;
    }
    return { min: Math.round(minute()), paused: !!M.paused, half: !!M.halftime, n: n, score: M.homeScore + ':' + M.awayScore };
  };
  /* v80 — QA 전용: 시계를 옮긴 뒤 교체(후반 조커 검증). 화면·저장에는 영향 없음. */
  M.qaSubAt = function (minWanted, inId, outId) {
    if (!M.running) { return false; }
    var target = Math.max(0, Math.min(90, minWanted || 61));
    simTime = target / 90 * MATCH_SECONDS + 0.5;
    M.clock = Math.round(target * 10) / 10;
    return M.substitute(inId, outId);
  };
  M.minute = function () { return minute(); };

  M.skipToEnd = function (opts) {
    opts = opts || {};
    if (!M.running || M.phase === 'ended') { return null; }
    var qaWas2 = PK.qaAuto;
    PK.qaAuto = true;                 /* v92 — 관리자 스킵은 PK 도 자동으로 넘긴다 */
    pkClose(true);
    var stepDt = 1 / 60;
    var maxSteps = Math.round((opts.maxMin || 112) * PER_MIN / stepDt);
    var n = 0;
    while (M.phase !== 'ended' && n < maxSteps) {
      if (cutinHold > 0) { cutinHold = 0; }
      if (M.paused) { M.paused = false; M.halftime = false; }
      step(stepDt);
      n += 1;
    }
    PK.qaAuto = qaWas2;
    if (typeof hideWCut === 'function') { try { hideWCut(); } catch (eS) { /* 무시 */ } }
    if (typeof hideCutin === 'function') { try { hideCutin(); } catch (eC) { /* 무시 */ } }
    return {
      steps: n, clock: Math.round(M.clock * 10) / 10, phase: M.phase,
      home: M.homeScore, away: M.awayScore,
      xg: [Math.round(homeXg * 10) / 10, Math.round(awayXg * 10) / 10]
    };
  };
  /* v48 QA — 공중 크로스 연출 확인용 (하네스 전용): 홈 측면에서 박스로 크로스를 올린다.
     h(공 높이)를 넘기면 마무리 종류(헤더/발리/아크로바틱)를 강제할 수 있다. */
  M.qaAir = function (h) {
    if (!M.running || M.phase === 'ended') { return null; }
    var taker = null, tgt = null, i, p;
    for (i = 0; i < players.length; i++) {
      p = players[i];
      if (p.side !== 'home' || p.off || isGK(p)) { continue; }
      if (!taker && (p.pos === 'LWF' || p.pos === 'RWF' || p.pos === 'LB' || p.pos === 'RB')) { taker = p; }
      if (!tgt && (p.pos === 'ST' || p.pos === 'CF')) { tgt = p; }
    }
    if (!taker || !tgt) { return null; }
    play.phase = 'play';
    ball.carrier = null;
    ball.kind = 'idle';
    taker.x = 9; taker.y = 30; ball.x = 9; ball.y = 30;
    tgt.x = 47; tgt.y = 11;
    launchAirCross(taker, tgt, h);
    return { taker: taker.name, target: tgt.name, kind: ball.kind, z: Math.round(ball.z * 10) / 10 };
  };

  /* v35 QA — 양 사이드 활용도 계측: 레인 분포·윙 폭·전환/크로스/컷백/측면 진입 */
  /* v65 계측 — 패스맵(평균·분산) · 선수별 터치 분포 · 공격 루트 분기 (QA 전용) */
  M.v65 = function () {
    function mean(a) { var m = 0, i; for (i = 0; i < a.length; i++) { m += a[i]; } return a.length ? m / a.length : 0; }
    function sdev(a) {
      if (a.length < 2) { return 0; }
      var m = mean(a), s = 0, i;
      for (i = 0; i < a.length; i++) { s += (a[i] - m) * (a[i] - m); }
      return Math.sqrt(s / a.length);
    }
    var out = { touch: {}, pass: {}, route: { home: {}, away: {} }, secSep: v65t.secSep || null };
    var sides = ['home', 'away'], i, j, s2, p2;
    for (i = 0; i < sides.length; i++) {
      s2 = sides[i];
      var rows = [], k, tot = 0;
      for (k in v65t.touch[s2]) {
        if (!v65t.touch[s2].hasOwnProperty(k)) { continue; }
        rows.push({ name: k, n: v65t.touch[s2][k], pos: '' });
        tot += v65t.touch[s2][k];
      }
      for (j = 0; j < players.length; j++) {
        p2 = players[j];
        if (p2.side !== s2) { continue; }
        for (var r = 0; r < rows.length; r++) { if (rows[r].name === p2.name) { rows[r].pos = p2.pos; } }
      }
      rows.sort(function (a, b) { return b.n - a.n; });
      var mn = rows.length ? rows[rows.length - 1].n : 0, mx = rows.length ? rows[0].n : 0;
      var avg = rows.length ? tot / rows.length : 0;
      var cv = (avg > 0) ? Math.round(sdev(rows.map(function (x) { return x.n; })) / avg * 1000) / 1000 : 0;
      out.touch[s2] = { n: tot, players: rows, min: mn, max: mx, avg: Math.round(avg * 10) / 10, cv: cv, fieldN: rows.length };
      var log = v65t.pass[s2] || [];
      var tx = [], ty = [], fx = [], fy = [], lane = { left: 0, center: 0, right: 0 }, dir = { fwd: 0, flat: 0, back: 0 };
      var types = {};
      for (j = 0; j < log.length; j++) {
        var e = log[j];
        tx.push(e.x2); ty.push(e.y2); fx.push(e.x1); fy.push(e.y1);
        if (e.x2 < 40) { lane.left += 1; } else if (e.x2 > 60) { lane.right += 1; } else { lane.center += 1; }
        var dy = e.y2 - e.y1;
        /* 홈은 y=0 골문 쪽으로 공격한다 → 전진은 dy < 0, 원정은 dy > 0 */
        var fwdDy = (s2 === 'home') ? -dy : dy;
        if (fwdDy > 1) { dir.fwd += 1; } else if (fwdDy < -1) { dir.back += 1; } else { dir.flat += 1; }
        types[e.k] = (types[e.k] || 0) + 1;
      }
      var n2 = log.length || 1;
      out.pass[s2] = {
        n: log.length,
        tgtX: Math.round(mean(tx) * 10) / 10, tgtY: Math.round(mean(ty) * 10) / 10,
        sdX: Math.round(sdev(tx) * 10) / 10, sdY: Math.round(sdev(ty) * 10) / 10,
        sdFx: Math.round(sdev(fx) * 10) / 10,
        lane: { left: Math.round(lane.left / n2 * 1000) / 10, center: Math.round(lane.center / n2 * 1000) / 10, right: Math.round(lane.right / n2 * 1000) / 10 },
        dir: { fwd: Math.round(dir.fwd / n2 * 1000) / 10, flat: Math.round(dir.flat / n2 * 1000) / 10, back: Math.round(dir.back / n2 * 1000) / 10 },
        types: types
      };
      out.route[s2] = { flank: v65t.route[s2].flank, through: v65t.route[s2].through, arc: v65t.route[s2].arc, box21: v65t.route[s2].box21 };
      out.isoBoost = { home: v65t.isoBoost.home, away: v65t.isoBoost.away };
      out.switchSide = { home: v65t.switchSide.home, away: v65t.switchSide.away };
      out.cfg = V65;
      out.try = v65t.try;
    }
    return out;
  };

  /* v66 QA — 크로스 존(사각지대) 계측 · 토큰/경기장 크기 · 미니맵 제거
     · zoneDec : 크로스 존에서 내린 판단 횟수(팀별)
     · cut/cross/cutin : 그 자리에서 실제로 나간 컷백·크로스·안쪽 컷인
     · crossShot : 크로스 존에서 나간 **발 슛** — 0 이어야 한다(헤더·발리는 제외)
     · shotLog에서 d<26 · w>21 인 발 슛을 따로 세어도 0이어야 한다. */
  /* v67 계측 — 수비라인 깊이 상한이 실제로 지켜졌는지 · 공 주변 뭉침·최소 간격 */
  M.v67 = function () {
    var t = v67t, n = t.samples;
    function pct(arr, p) {
      if (!arr || !arr.length) { return null; }
      var s = arr.slice().sort(function (x, y) { return x - y; });
      var i = Math.min(s.length - 1, Math.max(0, Math.round((s.length - 1) * p)));
      return s[i];
    }
    function mx(arr) { return arr && arr.length ? Math.max.apply(null, arr) : null; }
    return {
      cfg: V67,
      samples: n,
      lineMax: { home: t.lineMax.home, away: t.lineMax.away },
      lineAvg: { home: t.lineN.home ? Math.round(t.lineSum.home / t.lineN.home * 10) / 10 : null,
                 away: t.lineN.away ? Math.round(t.lineSum.away / t.lineN.away * 10) / 10 : null },
      lineP90: { home: pct(t.lineArr.home, 0.90), away: pct(t.lineArr.away, 0.90) },
      lineN: { home: t.lineN.home, away: t.lineN.away },
      blkMax: { home: mx(t.blkArr.home), away: mx(t.blkArr.away) },
      blkP90: { home: pct(t.blkArr.home, 0.90), away: pct(t.blkArr.away, 0.90) },
      lineYMax: { home: mx(t.lineYArr.home), away: mx(t.lineYArr.away) },
      lineYP90: { home: pct(t.lineYArr.home, 0.90), away: pct(t.lineYArr.away, 0.90) },
      lineMaxLead: { home: t.lineMaxLead.home, away: t.lineMaxLead.away },
      overCap: { home: t.overCap.home, away: t.overCap.away },
      alloutFrames: { home: t.alloutFrames.home, away: t.alloutFrames.away },
      attackFrames: { home: t.attackFrames.home, away: t.attackFrames.away },
      ballNearAvg: { home: n ? Math.round(t.crowdNear.home / n * 100) / 100 : null,
                     away: n ? Math.round(t.crowdNear.away / n * 100) / 100 : null },
      ballNearMax: { home: t.crowdMax.home, away: t.crowdMax.away },
      crowdPct: { home: n ? Math.round(t.crowdFrames.home / n * 1000) / 10 : null,
                  away: n ? Math.round(t.crowdFrames.away / n * 1000) / 10 : null },
      nnPx: { home: t.nnN.home ? Math.round(t.nnSum.home / t.nnN.home * 10) / 10 : null,
              away: t.nnN.away ? Math.round(t.nnSum.away / t.nnN.away * 10) / 10 : null },
      nnMin: { home: t.nnMin.home === 999 ? null : t.nnMin.home, away: t.nnMin.away === 999 ? null : t.nnMin.away },
      nearPairPct: t.pairN ? Math.round(t.pairUnder / t.pairN * 1000) / 10 : null,
      carrierMin: t.carrierN ? Math.round(t.carrierSum / t.carrierN * 10) / 10 : null,
      carrierInReachPct: t.carrierN ? Math.round(t.carrierInReach / t.carrierN * 1000) / 10 : null,
      carrierNearPct: t.carrierN ? Math.round(t.carrierNearReach / t.carrierN * 1000) / 10 : null,
      ballReachPx: Math.round(ballReach() * 10) / 10,
      dfMfGap: t.dfGapN ? Math.round(t.dfGapSum / t.dfGapN * 10) / 10 : null,   /* DF↔MF 전후 간격(월드) */
      tokenDia: Math.round(2 * Math.max(5.6, SPR_H * TOKEN_R) * tokenScale() * 10) / 10,
      sepK: SEP_K
    };
  };
  /* v69 계측 — 평균 좌표·패스 거리·삼각 지원·퇴장 구간 */
  M.v69 = function () {
    var t = v69t, i, k, s, sides = ['home', 'away'], out = { cfg: V69, samples: t.samples, active: { home: activeCount('home'), away: activeCount('away') } };
    out.grp = {}; out.grpDef = {}; out.pos = {}; out.posIn = {}; out.posDef = {};
    for (s = 0; s < 2; s++) {
      var sid = sides[s];
      var gs = {}, gd = {}, ps = {};
      for (k in t.grp[sid]) { if (!t.grp[sid].hasOwnProperty(k)) { continue; }
        var r = t.grp[sid][k];
        gs[k] = { n: r.n, x: Math.round(r.x / r.n * 10) / 10, y: Math.round(r.y / r.n * 10) / 10,
                  sdX: Math.round(Math.sqrt(Math.max(0, r.x2 / r.n - (r.x / r.n) * (r.x / r.n))) * 10) / 10 };
      }
      for (k in t.grpDef[sid]) { if (!t.grpDef[sid].hasOwnProperty(k)) { continue; }
        var r2 = t.grpDef[sid][k];
        gd[k] = { n: r2.n, x: Math.round(r2.x / r2.n * 10) / 10, y: Math.round(r2.y / r2.n * 10) / 10 };
      }
      for (k in t.pos[sid]) { if (!t.pos[sid].hasOwnProperty(k)) { continue; }
        var p = t.pos[sid][k];
        ps[k] = { pos: p.pos, base: p.base, n: p.n,
          x: Math.round(p.x / p.n * 10) / 10, y: Math.round(p.y / p.n * 10) / 10 };
      }
      out.grp[sid] = gs; out.grpDef[sid] = gd; out.pos[sid] = ps;
      var pi = {}, pdd = {};
      for (k in t.posIn[sid]) { if (!t.posIn[sid].hasOwnProperty(k)) { continue; }
        var q1 = t.posIn[sid][k];
        pi[k] = { pos: q1.pos, base: q1.base, n: q1.n,
          x: Math.round(q1.x / q1.n * 10) / 10, y: Math.round(q1.y / q1.n * 10) / 10 };
      }
      for (k in t.posDef[sid]) { if (!t.posDef[sid].hasOwnProperty(k)) { continue; }
        var q2 = t.posDef[sid][k];
        pdd[k] = { pos: q2.pos, base: q2.base, n: q2.n,
          x: Math.round(q2.x / q2.n * 10) / 10, y: Math.round(q2.y / q2.n * 10) / 10 };
      }
      out.posIn[sid] = pi; out.posDef[sid] = pdd;
    }
    out.pass = {};
    for (s = 0; s < 2; s++) {
      var pv = t.pass[sides[s]], n = pv.n || 0;
      out.pass[sides[s]] = {
        n: n, avgD: n ? Math.round(pv.d / n * 10) / 10 : null,
        shortPct: n ? Math.round(pv.short / n * 1000) / 10 : null,
        midPct: n ? Math.round(pv.mid / n * 1000) / 10 : null,
        longPct: n ? Math.round(pv.long / n * 1000) / 10 : null,
        throughPct: n ? Math.round(pv.through / n * 1000) / 10 : null,
        crossPct: n ? Math.round((pv.cross + pv.cut) / n * 1000) / 10 : null,
        crossN: pv.cross + pv.cut,
        switchPct: n ? Math.round(pv.sw / n * 1000) / 10 : null,
        backPct: n ? Math.round(pv.back / n * 1000) / 10 : null
      };
    }
    out.tri = {};
    for (s = 0; s < 2; s++) {
      var tr = t.tri[sides[s]];
      out.tri[sides[s]] = { n: tr.n,
        twoPct: tr.n ? Math.round(tr.two / tr.n * 1000) / 10 : null,
        okPct: tr.n ? Math.round(tr.ok / tr.n * 1000) / 10 : null };
    }
    out.red = t.red;
    out.short = t.short;
    out.num = t.num;
    out.shapeFrames = t.shape;
    out.freeMan = t.freeMan;
    out.poss = { home: Math.round(possession.home * 100) / 100, away: Math.round(possession.away * 100) / 100 };
    out.score = { home: M.homeScore, away: M.awayScore };
    out.minute = minute();
    void i;
    return out;
  };
  /* v69 QA — A/B 토글(0 = v68 엔진 동작) · 퇴장 강제 */
  M.qaV69 = function (v) { V69.on = (v == null || v === 1) ? 1 : 0; return V69.on; };  M.qaRed = function (side, min) {
    v69t.qaRed = { side: side || 'home', min: (typeof min === 'number') ? min : 25, done: false };
    return v69t.qaRed;
  };
  M.qaV69Tune = function (o) {
    o = o || {};
    for (var k in o) { if (o.hasOwnProperty(k) && typeof V69[k] === 'number') { V69[k] = o[k]; } }
    return V69;
  };
  /* v69 QA — 현재 장면 요약(스크린샷 하네스가 '공 소유·중원 전개' 프레임을 잡을 때) */
  M.qaInfo = function () {
    return {
      min: minute(), stage: play.stage, atk: play.atkSide, phase: play.phase,
      active: { home: activeCount('home'), away: activeCount('away') },
      carrier: ball.carrier ? { side: ball.carrier.side, name: ball.carrier.name, x: Math.round(ball.carrier.x), y: Math.round(ball.carrier.y) } : null,
      ball: { x: Math.round(ball.x), y: Math.round(ball.y) },
      formation: { home: formationOf('home'), away: formationOf('away') },
      posture: { away: aiPosture, home: touch.mentality },
      v69on: V69.on
    };
  };

  /* v67 QA — 상황을 강제해 상한이 지켜지는지 본다(상대 포스처·터치라인·스코어) */
  M.qaPosture = function (v) { aiPosture = v || 'balanced'; return aiPosture; };  M.qaScore = function (h, a) { M.homeScore = h || 0; M.awayScore = a || 0; return { h: M.homeScore, a: M.awayScore }; };
  M.qaTouch = function (mentality, line, pressing) {
    if (mentality) { touch.mentality = mentality; }
    if (line) { touch.line = line; }
    if (pressing) { touch.pressing = pressing; }
    return { mentality: touch.mentality, line: touch.line, pressing: touch.pressing };
  };
  /* v67 QA — 상한을 풀어(v62 수준) 같은 시드로 A/B 대조할 때 쓴다 */
  /* v67 QA — 요소별 A/B: 어떤 변경이 밸런스를 흔드는지 따로 켜고 끈다 */
  M.qaTune = function (o) {
    o = o || {};
    if (typeof o.sepK === 'number') { SEP_K = o.sepK; }
    if (typeof o.carrierSepK === 'number') { V67.carrierSepK = o.carrierSepK; }
    if (typeof o.holdSpan === 'number') { V67.holdSpan = o.holdSpan; }
    if (typeof o.lineCap === 'number') { V67.lineCap = V67.lineCapAtk = V67.lineCapAllout = o.lineCap; V67.blockCap = V67.blockCapAllout = V67.trapCap = o.lineCap + 2; }
    if (typeof o.atkK === 'number') { V67.atkKx = V67.atkKy = o.atkK; }
    if (typeof o.pull === 'number') { V67.pull = o.pull; }
    if (typeof o.radius0 === 'number') { V67.pressRadius0 = o.radius0; }
    if (typeof o.radiusK === 'number') { V67.pressRadiusK = o.radiusK; }
    return { sepK: SEP_K, lineCap: V67.lineCap, atkK: V67.atkKx, pull: V67.pull, radius0: V67.pressRadius0, radiusK: V67.pressRadiusK };
  };
  M.qaLineCap = function (v) {
    var n = (typeof v === 'number' && v > 0) ? v : 0;
    if (!n) { return { lineCap: V67.lineCap, blockCap: V67.blockCap }; }
    V67.lineCap = V67.lineCapAtk = V67.lineCapAllout = n;
    V67.blockCap = V67.blockCapAllout = V67.trapCap = Math.min(n + 2, 62);
    return { lineCap: V67.lineCap, blockCap: V67.blockCap };
  };

  M.v66 = function () {
    var i, lg = v66t.log, inZone = 0, minW = 999, box = 0, inSix = 0, wideAny = 0, deepMax = 0;    for (i = 0; i < lg.length; i++) {
      if (lg[i].d < V66.zoneY && lg[i].w > V66.zoneX) { inZone += 1; }
      if (lg[i].d < V66.zoneY && lg[i].w > deepMax) { deepMax = lg[i].w; }
      if (lg[i].d < V54.boxD) { box += 1; }
      if (lg[i].d < V54.sixD) { inSix += 1; }
      if (lg[i].w > V66.zoneX) { wideAny += 1; }
      if (lg[i].w < minW) { minW = lg[i].w; }
    }
    var a = scr(0, 0), b = scr(WORLD_W, 0), c = scr(WORLD_W, WORLD_H), e = scr(0, WORLD_H);
    var xs = [a.x, b.x, c.x, e.x], ys = [a.y, b.y, c.y, e.y];
    var pw = Math.max.apply(null, xs) - Math.min.apply(null, xs);
    var ph = Math.max.apply(null, ys) - Math.min.apply(null, ys);
    var dia = 2 * Math.max(5.6, SPR_H * TOKEN_R) * tokenScale();
    return {
      cfg: V66,
      zoneDec: { home: v66t.zone.home, away: v66t.zone.away },
      cut: { home: v66t.cut.home, away: v66t.cut.away },
      cross: { home: v66t.cross.home, away: v66t.cross.away },
      cutin: { home: v66t.cutin.home, away: v66t.cutin.away },
      mateFound: { home: v66t.mate.home, away: v66t.mate.away },
      cutTry: { home: v66t.cutTry.home, away: v66t.cutTry.away },
      cutRecv: { home: v66t.cutRecv.home, away: v66t.cutRecv.away }, cutGive: v66t.cutGive,
      cutinShot: { home: v66t.cutinShot.home, away: v66t.cutinShot.away },
      cutFail: { home: v66t.cutFail.home, away: v66t.cutFail.away },
      crossTry: { home: v66t.crossTry.home, away: v66t.crossTry.away },
      crossFail: { home: v66t.crossFail.home, away: v66t.crossFail.away },
      cutinCool: v66t.cutinCool,
      empty: v66t.empty, oneFin: v66t.oneFin,
      crossShot: v66t.crossShot,
      foot: { home: v66t.foot.home, away: v66t.foot.away },
      logN: lg.length, zoneFootShots: inZone, boxShots: box, sixShots: inSix, wideShots: wideAny,
      minShotWide: minW === 999 ? null : minW, wideDeepMax: Math.round(deepMax * 10) / 10,
      size: {
        tokenScale: Math.round(tokenScale() * 1000) / 1000,
        tokenDia: Math.round(dia * 10) / 10,
        sprH: SPR_H,
        canvas: { w: W, h: H },
        pitch: { w: Math.round(pw * 10) / 10, h: Math.round(ph * 10) / 10,
                 pctW: Math.round(pw / W * 1000) / 10, pctH: Math.round(ph / H * 1000) / 10,
                 inside: Math.min.apply(null, xs) >= -0.5 && Math.max.apply(null, xs) <= W + 0.5 &&
                         Math.min.apply(null, ys) >= -0.5 && Math.max.apply(null, ys) <= H + 0.5 }
      },
      cam: { z: Math.round(cam.z * 1000) / 1000, z0: CAM_Z0 },
      minimap: false
    };
  };

  M.v35 = function () {
    var t = v35t.laneTicks.home, tot = t.l + t.c + t.r || 1;
    var pct = function (v) { return Math.round(v / tot * 1000) / 10; };
    return {
      lanes: { left: pct(t.l), center: pct(t.c), right: pct(t.r), n: tot },
      lanesAtk: (function () {
        var a = v35t.atkLane, s2 = a.l + a.c + a.r || 1;
        return { left: Math.round(a.l / s2 * 1000) / 10, center: Math.round(a.c / s2 * 1000) / 10, right: Math.round(a.r / s2 * 1000) / 10, n: s2 };
      })(),
      wide: {
        frames: v35t.wideFrames,
        avg: v35t.wideFrames ? Math.round(v35t.wideSum / v35t.wideFrames * 10) / 10 : null,
        min: v35t.wideMin === 999 ? null : Math.round(v35t.wideMin * 10) / 10
      },
      switchPass: v35t.switchPass, diagonal: v35t.diagonal,
      cross: v35t.cross, cutback: v35t.cutback, flankEntry: v35t.flankEntry,
      v29switch: { tries: v29t.switchTries, done: v29t.switchDone },
      draw: v35t.laneTicks.home
    };
  };
  /* v33 QA — 공 물리(직선·마찰·바운드)·오프사이드 세트피스·전력차 검증 훅 (검증 하네스 전용) */
  M.v33 = function () {
    var out = {
      gap: {
        home: Math.round(teamOvr.home * 10) / 10,
        away: Math.round(teamOvr.away * 10) / 10,
        diff: Math.round(powerGap * 10) / 10
      },
      ball: {
        x: Math.round(ball.x * 100) / 100, y: Math.round(ball.y * 100) / 100,
        z: Math.round(ball.z * 100) / 100, vz: Math.round(ball.vz * 10) / 10,
        vx: Math.round(ball.vx * 10) / 10, vy: Math.round(ball.vy * 10) / 10,
        kind: ball.kind, bend: Math.round((ball.bend || 0) * 100) / 100,
        dur: Math.round((ball.dur || 0) * 1000) / 1000, flight: Math.round((ball.flight || 0) * 1000) / 1000,
        bounces: ball.bounces || 0, trail: ball.trail.length,
        aim: ball.aim ? { x: Math.round(ball.aim.x * 10) / 10, y: Math.round(ball.aim.y * 10) / 10 } : null,
        from: ball.from ? { name: ball.from.name, side: ball.from.side } : null,
        receiver: ball.receiver ? { name: ball.receiver.name, side: ball.receiver.side } : null,
        carrier: ball.carrier ? { name: ball.carrier.name, side: ball.carrier.side } : null
      },
      setpiece: play.setpiece ? {
        type: play.setpiece.type, side: play.setpiece.side, t: Math.round(play.setpiece.t * 100) / 100,
        ox: Math.round(play.setpiece.ox * 10) / 10, oy: Math.round(play.setpiece.oy * 10) / 10,
        taker: play.setpiece.taker ? { name: play.setpiece.taker.name, side: play.setpiece.taker.side } : null
      } : null,
      offside: v15 ? { home: v15.offside.home, away: v15.offside.away } : null,
      near: (function () {
        var o = [], i, q, d;
        for (i = 0; i < players.length; i++) {
          q = players[i];
          d = Math.hypot(q.x - ball.x, q.y - ball.y);
          if (d < 12) {
            o.push({ name: q.name, side: q.side, pos: q.pos, d: Math.round(d * 10) / 10, moving: !!q.moving });
          }
        }
        return o;
      })(),
      still: (function () {
        var i, q, n = 0, bad = [];
        for (i = 0; i < players.length; i++) {
          q = players[i];
          if (q.moving) { continue; }
          n++;
          if (q.gaitV > 0.2) { bad.push({ name: q.name, gaitV: Math.round(q.gaitV * 100) / 100 }); }
        }
        return { idle: n, gaitLeak: bad };
      })()
    };
    return out;
  };
  /* v33 QA — 오프사이드 상황을 결정적으로 재현한다 (검증 하네스 전용) */
  M.debugOffside = function (side) {
    if (!M.running) { return false; }
    side = side === 'away' ? 'away' : 'home';
    var atk = side, defSide = atk === 'home' ? 'away' : 'home';
    var q = null, i, p, v, bv = -1;
    for (i = 0; i < players.length; i++) {
      p = players[i];
      if (p.side !== atk || p.off || isGK(p)) { continue; }
      v = progressOf(atk, p.y);
      if (v > bv) { bv = v; q = p; }
    }
    if (!q) { return false; }
    /* 공을 그 선수 뒤쪽에 두고 패스 순간을 흉내낸다 */
    ball.x = clamp(q.x + 2, 8, 92);
    ball.y = clamp(q.y - goalDir(atk) * 12, 8, WORLD_H - 8);
    ball.carrier = null; ball.kind = 'idle'; ball.vx = 0; ball.vy = 0; ball.trail = [];
    var ofs = { line: offsideLineY(defSide), x: q.x, y: q.y };
    flagOffside(q, ofs);
    awardOffside(q);
    var dists = [], j, r;
    for (j = 0; j < players.length; j++) {
      r = players[j];
      if (r.side !== atk || r.off) { continue; }
      dists.push({ name: r.name, d: Math.round(Math.hypot(r.x - ball.x, r.y - ball.y) * 10) / 10,
        setD: r.setPos ? Math.round(Math.hypot(r.setPos.x - ball.x, r.setPos.y - ball.y) * 10) / 10 : null });
    }
    return {
      offender: q.name, defSide: defSide,
      spot: { x: Math.round(ball.x * 10) / 10, y: Math.round(ball.y * 10) / 10 },
      setpiece: M.v33().setpiece, atkDists: dists
    };
  };

  /* v29 QA — 세트피스 대형을 결정적으로 띄워 보는 훅 (검증 하네스 전용) */
  M.debugSetpiece = function (type, side) {
    if (!M.running) { return false; }
    side = side === 'away' ? 'away' : 'home';
    if (type === 'corner') {
      ball.x = side === 'home' ? 24 : 76;
      doCorner(side);
      return true;
    }
    if (type === 'fk') {
      freeKick(side, side === 'home' ? 62 : 38, side === 'home' ? 27 : 93, false);
      return true;
    }
    /* v61 — PK 수호신 검증용: 페널티킥을 바로 하나 연다 */
    if (type === 'pk') {
      doPenalty(side);
      return true;
    }
    return false;
  };

  /* v30 QA — 공중볼 그림자·높이 점선을 결정적으로 확인하는 훅 (검증 하네스 전용) */
  /* v61 — 공중볼 연출 값 읽기(QA 전용): 그리기에 실제로 쓰이는 반지름·그림자·링 값을 돌려준다 */
  M.v61Ball = function () { return ballAirLook(); };
  /* v71 QA — 말풍선 기하·최근 로그·강제 표시 (잘림 검증 전용) */
  M.bubbleLog = function () { return bubbleLog.slice(); };
  M.bubbleMetrics = function (txt) { return bubbleFit(txt || '↔ 사이드 전환!', uiK()); };
  M.debugBubble = function (txt) {
    if (!M.running) { return false; }
    var hs = [], i, q;
    for (i = 0; i < players.length; i++) {
      q = players[i];
      if (q.side === 'home' && !isGK(q)) { hs.push(q); }
    }
    if (hs.length < 2) { return false; }
    hs[0].bubble = { text: txt || '↔ 사이드 전환!', color: '#9fd8ff', t: 9, t0: 9 };
    hs[1].bubble = { text: '↔ 전환 패스!', color: '#9fd8ff', t: 9, t0: 9 };
    hs[2].bubble = { text: '💥 아크 중거리!', color: '#ffd98a', t: 9, t0: 9 };
    return true;
  };
  M.debugBallAir = function (z) {
    if (!M.running) { return false; }
    ball.z = clamp(z == null ? 26 : z, 0, 80);
    ball.vz = 0;
    return { z: ball.z, px: depthPx(ball.z) };
  };

  /* v38 — 마이팀에서 전술 지시를 바꾸면 진행 중인 경기에도 즉시 반영된다 */
  M.setCustomTactics = function (v) {
    if (!v) { return ctacState(); }
    if (typeof v.line === 'number') { ctac.line = clamp(v.line, 0, 100); }
    if (typeof v.press === 'number') { ctac.press = clamp(v.press, 0, 100); }
    if (typeof v.wide === 'number') { ctac.wide = clamp(v.wide, 0, 100); }
    return ctacState();
  };

  /* ═════════ v40 — 하프타임 팀 토크 (v113에서 선택지·수치를 DS.V113.TALK 표로 이관) ═════════
     하프타임 패널에서 감독이 후반 한마디를 1회 고르면 후반 시작과 함께 효과가 걸린다.
     · fire / pace / push — 수치·효과 구간은 v113.js 의 표가 단일 출처.
     고르지 않으면 talk=null 로 지금까지와 완전히 같은 경기가 된다(QA·자동 진행 경로). */
  /* ═════════ v40/v113 — 하프타임 팀 토크 ═════════
     v113 — 선택지와 수치는 DS.V113.TALK 한 표에서만 온다(화면 시트·QA·엔진이 같은 값).
     · fire : 사기 +6 · 집중력 +4  → 후반 15분(45~60′) 패스 오차 ×0.96 · 마무리 ×1.04
     · pace : 실수 감소 · 사기 +2  → 후반 15분(45~60′) 패스 오차 ×0.95 · 마무리 ×1.01
     · push : 공격 성향 ↑ · 체력 −  → 후반 전제(45~90′) 슈팅 ×1.08 · 압박 +9 · 소모 ×1.05
     고르지 않으면 talk=null 로 지금까지와 완전히 같은 경기가 된다(QA·자동 진행 경로). */
  function applyTeamTalk() {
    if (!talk) { return null; }
    var sub = (DS.I18N && DS.I18N.t) ? DS.I18N.t(DS.V113 ? DS.V113.talkFx(talk) : '') : '';
    banner(TALK_LABEL[talk], sub, 'talk');
    bannerT = 2.6;
    v40t.talkBanner += 1;
    say('📣 ' + TALK_LABEL[talk] + ' — ' + sub, 'tactic');
    hudDirty = true;
    return { key: talk, sub: sub };
  }
  M.teamTalk = function (key) {
    if (key === null || key === undefined || key === 'none' || key === '') {
      talk = null;
      return M.talkState();
    }
    if (!TALK_KEYS[key]) { return M.talkState(); }
    talk = key;
    return M.talkState();
  };
  M.talkState = function () {
    var e = talkEng();
    return {
      key: talk, label: talk ? TALK_LABEL[talk] : '중립(선택 없음)', keyLabel: talk ? TALK_LABEL[talk] : '',
      name: talk ? ((DS.V113 && DS.V113.talkName(talk)) || '') : '',
      fx: talk ? ((DS.V113 && DS.V113.talkFx(talk)) || '') : '',
      eng: e ? { from: e.from, to: e.to, errK: e.errK, shotK: e.shotK, press: e.press, drainK: e.drainK } : null,
      window: talkWindow(), window15: !!(e && talkWin(e)),
      half: halftimeDone ? 2 : 1, minute: Math.round(minute())
    };
  };
  /* v113 — 검수용: 지금 이 순간 엔진에 걸린 팀 토크 계수(선수 1명 기준)과 적용 여부 */
  M.v113 = function () {
    var e = talkEng();
    return {
      talk: talk, name: talk ? ((DS.V113 && DS.V113.talkName(talk)) || TALK_LABEL[talk]) : '',
      fx: talk ? ((DS.V113 && DS.V113.talkFx(talk)) || '') : '',
      eng: e ? { from: e.from, to: e.to, errK: e.errK, shotK: e.shotK, press: e.press, drainK: e.drainK } : null,
      minute: Math.round(minute()), halfDone: !!halftimeDone, halftime: !!M.halftime,
      window: !!talkWin(e), applied: v40t.talkBanner,
      /* 지금 적용 중인 계수(구간 밖이면 1) */
      live: { errK: (e && talkWin(e)) ? e.errK : 1, shotK: (e && talkWin(e)) ? e.shotK : 1,
        press: (e && talkWin(e)) ? e.press : 0, drainK: (e && talkWin(e)) ? e.drainK : 1 }
    };
  };
  M.ctacState = ctacState;
  function ctacState() {
    return {
      line: ctacN('line'), press: ctacN('press'), wide: ctacN('wide'),
      lineOffset: Math.round(ctacLine() * 10) / 10,
      pressOffset: Math.round(ctacPress() * 10) / 10,
      wing: Math.round(ctacWing() * 100) / 100,
      lock: { home: lockCount.home, away: lockCount.away },
      formFactor: Math.round(formFactor * 1000) / 1000,
      formAway: Math.round(formFactorAway * 1000) / 1000
    };
  }
  /* v38 QA — 커스텀 전술·성향 계수가 실제 엔진에 들어갔는지 확인하는 프로브 */
  M.v38 = function () {
    return {
      ctac: ctacState(),
      press: { home: Math.round(pressConfig('home').press * 10) / 10, away: Math.round(pressConfig('away').press * 10) / 10 },
      lineY: { home: Math.round(lineYOf('home') * 10) / 10, away: Math.round(lineYOf('away') * 10) / 10 },
      syn: { home: { fight: synOf('home', 'fight'), crea: synOf('home', 'crea'), dev: synOf('home', 'dev'), calm: synOf('home', 'calm') } },
      formFactor: Math.round(formFactor * 1000) / 1000,
      formAway: Math.round(formFactorAway * 1000) / 1000,
      counts: { n: players.length, recounts: recountN, faceDupes: faceDupes, locks: (function () {
        var o = [], i2, q2; for (i2 = 0; i2 < players.length; i2++) { q2 = players[i2]; o.push(q2.side + ':' + (q2.player && q2.player.lock) + ':' + (q2.player && q2.player.pic)); } return o;
      })() }
    };
  };

  /* v39 — 검증용: 오픈 찬스 슈팅·공격 3분의 1 백패스 차단·카드 발동 계측 */
  M.v39 = function () {
    var cards = {}, k;
    for (k in cardHitCount) { if (cardHitCount.hasOwnProperty(k)) { cards[k] = cardHitCount[k]; } }
    return {
      openChance: { home: v39t.openChance.home, away: v39t.openChance.away },
      openShots: { home: v39t.openShots.home, away: v39t.openShots.away },
      zone: v39t.zone, shotDist: v39t.shotDist, act: v39t.act,
      atkThirdBackBlocked: v39t.atkThirdBlocked, atkHalfBackBlocked: v39t.atkHalfBlocked,
      counterWin: v39t.counterWin || 0,
      solo: v39t.solo || 0, soloBy: v39t.soloBy || {}, soloTry: v39t.soloTry || 0,
      atkLaneSide: v39t.atkLaneSide, passDir: v39t.passDir, shotX: v39t.shotX, cb: v39t.cb,
      backPassTry: v39t.backPassTry, backPassOk: v39t.backPassOk,
      finish: { acc: V39_ACC, xg: V39_XG },
      cards: cards,
      cardTotal: DS.CARDS ? DS.CARDS.length : 0,
      activeBuffs: (function () { var o = [], b2; for (b2 in buffs) { if (buffs.hasOwnProperty(b2) && buffs[b2] > 0) { o.push(b2 + ':' + Math.round(buffs[b2])); } } return o; })(),
      overlays: v25t.overlays
    };
  };

  /* v40 — 계측: 팀 토크 선택 · 빠른 역습 · 세트피스 키커 · 공격 레인 */
  M.v40 = function () {
    var lane = v39t.atkLaneSide;
    return {
      talk: talk, talkLabel: talk ? TALK_LABEL[talk] : null, talkBanner: v40t.talkBanner,
      fastBreak: v40t.fastBreak, fastBreakRuns: v40t.fastBreakRuns,
      turnovers: v40t.turnovers, highLine: v40t.highLine,
      setFk: v40t.setFk, lastFkXg: v40t.lastFkXg,
      spQ: v40t.spQ.n ? Math.round(v40t.spQ.home / v40t.spQ.n * 100) / 100 : 0,
      lane: { home: { l: lane.home.l, c: lane.home.c, r: lane.home.r }, away: { l: lane.away.l, c: lane.away.c, r: lane.away.r } },
      backZone: 53
    };
  };

  /* v44 — 미션 계측 (QA 전용) */
  M.v44 = function () {
    return {
      mission: mission ? missionState() : null,
      pool: MISSION_POOL.map(function (m) { return m.key; }),
      cornersFirst: missionT.cornerFirst, switches: missionT.switch,
      baseMomentum: typeof v44cfg.baseMomentum === 'number' ? v44cfg.baseMomentum : 18,
      rival: !!v44cfg.rival, handicap: v42cfg.handicap || 0
    };
  };
  M.mission = function () { return mission ? missionState() : null; };
  /* v45 — 전술 체감 계측: 지금 걸린 카드, 콜아웃, 터치라인 배율, 압박 설정 (하네스·디버깅) */
  M.v45 = function () {
    var cfgv = {}, k, act = [], b;
    for (k in V45) { if (V45.hasOwnProperty(k)) { cfgv[k] = V45[k]; } }
    for (b in buffs) { if (buffs.hasOwnProperty(b) && buffs[b] > 0) { act.push(b + ':' + Math.round(buffs[b] * 10) / 10); } }
    var pc = pressConfig('home');
    return {
      cfg: cfgv,
      active: act,
      calls: v45t.calls, pressTackle: v45t.pressTackle, counterTackle: v45t.counterTackle,
      tikiKeep: v45t.tikiKeep, throughOk: v45t.throughOk, longShot: v45t.longShot,
      lockSave: v45t.lockSave, apexShot: v45t.apexShot,
      callout: Math.round(tacCallFx.t * 100) / 100, calloutText: tacCallFx.text,
      touch: {
        mentality: touch.mentality, pressing: touch.pressing, line: touch.line,
        shotK: TOUCH_SHOT[touch.mentality] || 1, chase: TOUCH_CHASE[touch.pressing] || 0,
        clear: TOUCH_CLEAR[touch.mentality] || 0
      },
      cardK: Math.round(cardK('home') * 100) / 100,
      press: { n: pc.n, radius: Math.round(pc.radius * 10) / 10, value: Math.round(pc.press) },
      ctac: { line: Math.round(ctacLine() * 10) / 10, press: Math.round(ctacPress() * 10) / 10, wide: Math.round(ctacWing() * 100) / 100 }
    };
  };
  /* v44 — 현재 HUD 상태(모멘텀·미션) 읽기 (QA/검증용) */
  M.hudNow = function () { return hudState(); };
  /* 검증 하네스 전용 — 미션을 고정해 달성/미달 분기를 확인한다 */
  M.setMissionForQA = function (key) {
    for (var i = 0; i < MISSION_POOL.length; i++) {
      if (MISSION_POOL[i].key === key) {
        var mp = MISSION_POOL[i];
        mission = { key: mp.key, label: mp.label, hint: mp.hint, target: mp.target, done: false, doneMin: 0, reward: mp.reward };
        missionT = { cornerFirst: 0, switch: 0 };
        return M.mission();
      }
    }
    return null;
  };

  /* v42 — 각성·패시브 · 감독 스킬 · 숙련도 · 타워 룰 계측 (QA 전용) */
  M.v42 = function () {
    var i, pb = [], home = 0, away = 0;
    for (i = 0; i < players.length; i++) {
      var b = pbOf(players[i]);
      if (players[i].side === 'home') { home += 1; }
      else { away += 1; }
      if (b.lateAcc || b.stam || b.def || b.err || b.longAcc) {
        pb.push({ name: players[i].player ? players[i].player.name : '', side: players[i].side, lateAcc: b.lateAcc, stam: b.stam, def: b.def, err: b.err, longAcc: b.longAcc });
      }
    }
    return {
      cfg: v42cfg, captain: v42t, passives: pb, homeCount: home, awayCount: away,
      handicap: v42cfg.handicap || 0, rule: v42cfg.rule || null, formLv: v42cfg.formLv || 1,
      cardCostCut: v42cfg.cardCost || 0, cardBoost: v42cfg.cardBoost || 0,
      score: [M.homeScore, M.awayScore], momentum: Math.round(momentum)
    };
  };

  /* v61 — 패시브 24종 확장 계측 (QA 전용)
     · players: 경기에 뛰는 선수별로 '0이 아닌' 패시브 계수 전부
     · fx: 계산된 계수 합계(디버깅)
     · t: 어떤 판정 지점이 실제로 울렸는지 세는 카운터 */
  M.v61 = function () {
    var i, list = [], sum = {}, k;
    for (i = 0; i < players.length; i++) {
      var b = pbOf(players[i]), nz = {}, any = false;
      for (k in b) {
        if (!b.hasOwnProperty(k) || !b[k]) { continue; }
        nz[k] = Math.round(b[k] * 1000) / 1000; any = true;
        sum[k] = Math.round(((sum[k] || 0) + b[k]) * 1000) / 1000;
      }
      if (any) {
        list.push({
          id: players[i].player ? players[i].player.id : '', name: players[i].name,
          side: players[i].side, pos: players[i].pos, fx: nz,
          pass: (players[i].player && players[i].player.pass) || null
        });
      }
    }
    return { players: list, fx: sum, t: v61t, versed: (function () {
      var out = 0, j;
      for (j = 0; j < players.length; j++) { if (players[j].aptPen && players[j].aptPen.versed) { out += 1; } }
      return out;
    })() };
  };
  /* v61 — 특정 선수의 패시브 계수 (QA 전용, id 로 조회) */
  M.pbOfId = function (id) {
    var i, b, nz = {}, k;
    for (i = 0; i < players.length; i++) {
      if (players[i].player && players[i].player.id === id) {
        b = pbOf(players[i]);
        for (k in b) { if (b.hasOwnProperty(k) && b[k]) { nz[k] = Math.round(b[k] * 1000) / 1000; } }
        return { name: players[i].name, side: players[i].side, pos: players[i].pos, fx: nz };
      }
    }
    return null;
  };

  /* v48 — 슈팅 거리 · 치고 들어가기 · 인플레이 공중 크로스 마무리 계측 (QA 전용) */
  M.v48 = function () {
    var f = {}, k;
    for (k in v48t.finish) { if (v48t.finish.hasOwnProperty(k)) { f[k] = v48t.finish[k]; } }
    return {
      cfg: { shotNear: V48.shotNear, shotMid: V48.shotMid, shotFar: V48.shotFar,
        penMin: V48.penMin, penPress: V48.penPress, airCross: V48.airCross },
      penetrateTry: v48t.penetrateTry, penetrate: v48t.penetrate, drive: v48t.drive, boxPass: v48t.boxPass,
      airCross: { home: v48t.airCross.home, away: v48t.airCross.away },
      airLand: { home: v48t.airLand.home, away: v48t.airLand.away },
      diag: { crossBlock: v48t.diag.crossBlock, boxT: v48t.diag.boxT, airTry: v48t.diag.airTry,
        dec: v48t.diag.dec, boxDec: v48t.diag.boxDec, nearDec: v48t.diag.nearDec, boxShotTry: v48t.diag.boxShotTry },
      shotTry: { home: v48t.shotTry.home, away: v48t.shotTry.away },
      finish: f, finishShot: { home: v48t.finishShot.home, away: v48t.finishShot.away },
      finishGoal: v48t.finishGoal,
      longKept: { home: v48t.longKept.home, away: v48t.longKept.away }
    };
  };

  /* v49 — 진짜 축구 경기 연출 4종 계측 (QA 전용) */
  M.v49 = function () {
    var c = function (o) { return { home: o.home, away: o.away }; };
    return {
      cfg: { parry: V49.parry, postReb: V49.postReb, rebShot: V49.rebShot, sweepProg: V49.sweepProg,
        sweepMax: V49.sweepMax, giveGo: V49.giveGo, gkMin: V49.gkMin, wasteMin: V49.wasteMin },
      parry: c(v49t.parry), postReb: c(v49t.postReb),
      rebWin: c(v49t.rebWin), rebClear: c(v49t.rebClear), rebShot: c(v49t.rebShot), rebGoal: c(v49t.rebGoal),
      rebLive: v49t.reb ? { atk: v49t.reb.atk, t: Math.round(v49t.reb.t * 100) / 100, min: v49t.reb.min } : null,
      sweepTry: c(v49t.sweepTry), sweepClear: c(v49t.sweepClear), sweepBeaten: c(v49t.sweepBeaten),
      sweepDuel: v49t.sweepDuel, sweepEnd: v49t.sweepEnd, sweepLog: v49t.sweepLog, sweepLive: v49t.sweep ? { side: v49t.sweep.side, t: Math.round(v49t.sweep.t * 100) / 100 } : null,
      oneTwoTry: c(v49t.oneTwoTry), oneTwo: c(v49t.oneTwo), overlap: c(v49t.overlap),
      gkUpN: c(v49t.gkUpN), gkUpHead: c(v49t.gkUpHead), gkUpGoal: c(v49t.gkUpGoal),
      gkUpLive: v49t.gkUp ? { side: v49t.gkUp.side, t: Math.round(v49t.gkUp.t * 100) / 100 } : null,
      waste: c(v49t.waste), cornerLanding: v49t.cornerLanding, cornerBox: v49t.cornerBox,
      cool: { parry: c(v49t.cool.parry), sweep: c(v49t.cool.sweep), giveGo: c(v49t.cool.giveGo), waste: c(v49t.cool.waste) }
    };
  };

  /* v50 QA훅 — 공 물리(프레임당 이동)·텔레포트·트래핑·루즈볼·스핀 */
  /* v52 계측 — 화면 기준 밀집도(토큰 지름 배수)·좌우 폭·3줄 전후 간격 */
  M.v52 = function () {
    var t = v52t;
    return {
      samples: t.samples,
      nnPx: t.nnN ? Math.round(t.nnSum / t.nnN * 10) / 10 : null,     /* 같은 편 최근접 동료 화면 거리 평균(px) */
      nnMin: t.nnMin === 999 ? null : t.nnMin,
      nearPairPct: t.pairN ? Math.round(t.pairUnder / t.pairN * 1000) / 10 : null,  /* 붙어 있는 쌍 비율(%) */
      opPairPct: t.pairN ? Math.round(t.opUnder / t.pairN * 1000) / 10 : null,
      ballNear: t.samples ? Math.round(t.ballSum / t.samples * 100) / 100 : null,   /* 공 주변 인원 평균 */
      ballMax: t.ballMax,
      crowdPct: t.samples ? Math.round(t.crowdFrames / t.samples * 1000) / 10 : null,  /* 공에 5명+ 몰린 표본 비율(%) */
      widthAvg: t.wN ? Math.round(t.wSum / t.wN * 10) / 10 : null,     /* 필드 플레이어 |x−50| 평균 */
      widthMax: Math.round(t.wMax * 10) / 10,
      lineDF: t.samples ? Math.round(t.ddSum / t.samples * 10) / 10 : null,
      lineMF: t.samples ? Math.round(t.mmSum / t.samples * 10) / 10 : null,
      lineFW: t.samples ? Math.round(t.ffSum / t.samples * 10) / 10 : null,
      tokenScale: tokenScale(), camZ: Math.round(cam.z * 1000) / 1000
    };
  };

  /* v53 — 자리 적성 계측: 팀별 티어 분포·볼 흘림·GK 실책 */
  M.v53 = function () {    var t = v53t, out = { spill: { home: t.spill.home, away: t.spill.away },
      gkMiss: { home: t.gkMiss.home, away: t.gkMiss.away },
      pass: { home: t.pass.home, away: t.pass.away },
      tier: { home: t.tier.home.slice(), away: t.tier.away.slice() }, list: [] }, i, q;
    for (i = 0; i < players.length; i++) {
      q = players[i];
      if (!q.aptPen) { continue; }
      out.list.push({ side: q.side, name: q.name, own: q.player.pos, slot: q.pos, apt: q.aptPen.apt,
        tier: q.aptPen.tier, err: q.aptPen.err, acc: q.aptPen.acc, spill: q.aptPen.spill });
    }
    return out;
  };
  M.aptPen = function (player, slot) { return DS.aptPenalty(player, slot); };

  /* v54 계측 — 박스 안 슈팅 비중 · 컷백 · 롤 특이점 · 레전드 필살기 */
  /* v58 — 골키퍼 6대 능력치 계측: 실제 경기 판정에 얼마나·어떻게 들어갔는지 */
  M.v58 = function () {
    var t = v58t;
    return {
      ref: { n: t.refN, avgMul: t.refN ? Math.round(t.refMul / t.refN * 1000) / 1000 : 1 },
      pos: { n: t.posN, avgMul: t.posN ? Math.round(t.posMul / t.posN * 1000) / 1000 : 1 },
      han: { n: t.hanN, avgMul: t.hanN ? Math.round(t.hanMul / t.hanN * 1000) / 1000 : 1, parry: { home: t.hanParry.home, away: t.hanParry.away } },
      aer: { tryN: t.aerTry, catch: { home: t.aerCatch.home, away: t.aerCatch.away }, punch: { home: t.aerPunch.home, away: t.aerPunch.away } },
      one: { n: t.oneN, avgMul: t.oneN ? Math.round(t.oneMul / t.oneN * 1000) / 1000 : 1, win: { home: t.oneWin.home, away: t.oneWin.away } },
      kck: { n: t.kckN, avgMul: t.kckN ? Math.round(t.kckMul / t.kckN * 1000) / 1000 : 1 },
      gkSubs: (function () {
        var o = { home: null, away: null }, i, q;
        for (i = 0; i < players.length; i++) {
          q = players[i];
          if (isGK(q) && q.player) { o[q.side] = DS.subStats(q.player); }
        }
        return o;
      })()
    };
  };

  /* v78 계측 — 선수 폼 계수가 이 경기에 실제로 걸렸는지 */
  M.v78 = function () {
    var t = v78t, lu = [], i, q;
    for (i = 0; i < players.length; i++) {
      q = players[i];
      if (q.side !== 'home') { continue; }
      lu.push({
        id: q.player.id, name: q.name, formK: Math.round(q.formK * 1000) / 1000,
        st: (q.player.form && DS.formStateKey) ? DS.formStateKey(q.player.form) : 'stable'
      });
    }
    return {
      pass: { n: t.passN, avgK: t.passN ? Math.round(t.passK / t.passN * 1000) / 1000 : 1 },
      shot: { n: t.shotN, avgK: t.shotN ? Math.round(t.shotK / t.shotN * 1000) / 1000 : 1 },
      lineup: lu
    };
  };

  /* v80 계측 — 노련한 경기 조율(후반 교체 투입 베테랑)이 경기에 걸렸는지 */
  M.v80 = function () {
    var subs = [], i, q;
    for (i = 0; i < players.length; i++) {
      q = players[i];
      if (q.side !== 'home' || !q.vetSub) { continue; }
      subs.push({ id: q.player.id, name: q.name, age: q.player.age || 0, subbedIn: q.subbedIn, stam: Math.round(q.stam || 0) });
    }
    return { vetSubs: subs, vetPass: v80t.vetPass };
  };

  /* v60 계측 — 감독 3축이 피치에 실제로 걸렸는지 (라인·압박·블록·패스 취향·롤/카드 시너지) */
  M.v60 = function () {
    var out = {
      axes: { home: cfg && cfg.homeAxes ? { press: cfg.homeAxes.press, route: cfg.homeAxes.route, shape: cfg.homeAxes.shape } : null,
              away: cfg && cfg.awayAxes ? { press: cfg.awayAxes.press, route: cfg.awayAxes.route, shape: cfg.awayAxes.shape } : null },
      style: {}, line: {}, press: {}, block: { home: 0, away: 0 },
      routes: { home: v60t.routePass.home, away: v60t.routePass.away },
      roleSyn: { home: v60t.roleSyn.home, away: v60t.roleSyn.away },
      cardSyn: v60t.cardSyn, cardSynPlayed: v60t.cardPlayed || 0
    };
    var sides = ['home', 'away'], i, s2, st, pc;
    for (i = 0; i < sides.length; i++) {
      s2 = sides[i];
      st = styleOf(s2);
      out.style[s2] = { press: st.press, line: st.line, width: st.width, blockBank: Math.round(st.blockBank * 100) / 100,
        throughBias: Math.round(st.throughBias * 100) / 100, crossBias: Math.round(st.crossBias * 100) / 100,
        longBias: Math.round(st.longBias * 100) / 100, shortBias: Math.round(st.shortBias * 100) / 100,
        maxPass: st.maxPass, fwStay: st.fwStay };
      out.line[s2] = Math.round(lineYOf(s2) * 100) / 100;
      pc = pressConfig(s2);
      out.press[s2] = { n: pc.n, radius: Math.round(pc.radius * 100) / 100, press: Math.round(pc.press * 10) / 10 };
      out.block[s2] = Math.round(bankYOf(s2, 'MF') * 100) / 100;
    }
    return out;
  };

  M.v54 = function () {
    var t = v54t, out = {
      shot: { home: t.shot.home, away: t.shot.away },
      boxShot: { home: t.boxShot.home, away: t.boxShot.away },
      boxTight: { home: t.boxTight.home, away: t.boxTight.away },
      boxTightPct: { home: t.shot.home ? Math.round(t.boxTight.home / t.shot.home * 1000) / 10 : 0,
                     away: t.shot.away ? Math.round(t.boxTight.away / t.shot.away * 1000) / 10 : 0 },
      boxPct: { home: t.shot.home ? Math.round(t.boxShot.home / t.shot.home * 1000) / 10 : 0,
                away: t.shot.away ? Math.round(t.boxShot.away / t.shot.away * 1000) / 10 : 0 },
      cutback: { home: t.cutback.home, away: t.cutback.away },
      cutShot: { home: t.cutShot.home, away: t.cutShot.away },
      cutRecv: { home: t.cutRecv.home, away: t.cutRecv.away },
      poachRun: { home: t.poachRun.home, away: t.poachRun.away },
      targetHold: { home: t.targetHold.home, away: t.targetHold.away },
      targetLay: { home: t.targetLay.home, away: t.targetLay.away },
      f9Drop: { home: t.f9Drop.home, away: t.f9Drop.away },
      f9Burst: { home: t.f9Burst.home, away: t.f9Burst.away },
      maestro: { home: t.maestro.home, away: t.maestro.away },
      wall: { home: t.wall.home, away: t.wall.away },
      godSave: { home: t.godSave.home, away: t.godSave.away },
      legend: { home: t.legend.home, away: t.legend.away },
      legendLog: t.legendLog.slice(0, 8),
      roles: { home: Object.keys(t.roleTouch.home), away: Object.keys(t.roleTouch.away) },
      lineupRoles: (function () {
        var o = { home: [], away: [] }, i, q, r;
        for (i = 0; i < players.length; i++) {
          q = players[i];
          r = q.player && q.player.role;
          if (r && o[q.side].indexOf(r) < 0) { o[q.side].push(r); }
        }
        return o;
      })(),
      legends: (function () {
        var a = [], i, q, sk;
        for (i = 0; i < players.length; i++) {
          q = players[i];
          sk = legendSkillOf(q);
          if (sk) { a.push({ side: q.side, name: q.name, pos: q.pos, role: mroleOf(q), skill: sk.key, skillName: sk.name }); }
        }
        return a;
      })(),
      subs: (function () {
        var a = [], i, q, s2;
        for (i = 0; i < players.length && i < 22; i++) {
          q = players[i]; s2 = DS.subStats(q.player);
          a.push({ side: q.side, name: q.name, pos: q.pos, role: mroleOf(q), sub: s2 });
        }
        return a;
      })()
    };
    return out;
  };
  /* 하네스 전용 — 레전드 필살기를 강제로 한 번 터뜨려 컷인·이펙트를 촬영한다 */
  M.qaLegend = function (side, key) {
    var i, q, sk;
    for (i = 0; i < players.length; i++) {
      q = players[i];
      if (side && q.side !== side) { continue; }
      sk = legendSkillOf(q);
      if (!sk || (key && sk.key !== key)) { continue; }
      v54t.legend[q.side] = 0;
      v54t.legendCool[q.side] = -99;
      legendFire(q, sk, '테스트 발동');
      return { name: q.name, side: q.side, skill: sk.name };
    }
    return null;
  };

  M.v50 = function () {
    var t = v50t;
    return {
      frames: t.frames,
      jump: t.jump, jumpScripted: t.jumpScripted,
      maxD: Math.round(t.maxD * 100) / 100, maxAt: t.maxAt,
      jumps: t.jumps,
      trap: t.trap, trapMaxD: Math.round(t.trapMaxD * 100) / 100,
      meetPass: t.meetPass, looseRoll: t.looseRoll, loosePick: t.loosePick,
      spin: Math.round((ball.rot || 0) * 1000) / 1000,
      spinT: Math.round(t.spinT * 10) / 10, spinMax: Math.round(t.spinMax * 10) / 10,
      ball: {
        kind: ball.kind, z: Math.round(ball.z * 100) / 100,
        vx: Math.round((ball.vx || 0) * 10) / 10, vy: Math.round((ball.vy || 0) * 10) / 10,
        trapT: ball.carrier ? Math.round((ball.carrier.trapT || 0) * 1000) / 1000 : null
      }
    };
  };

  /* v49 QA 훅 — 연출 재현용 (하네스 전용, 실제 플레이 경로가 아니다) */
  M.qaParry = function () {
    if (!M.running || M.phase === 'ended') { return null; }
    var gk = goalkeeper('away'), st = null, i, p;
    for (i = 0; i < players.length; i++) {
      p = players[i];
      if (p.side === 'home' && !p.off && (p.pos === 'ST' || p.pos === 'CF')) { st = p; break; }
    }
    if (!gk || !st) { return null; }
    play.phase = 'play'; M.phase = 'play';
    v49t.reb = null; v49t.cool.parry.away = 0; v49t.parry.away = 0;
    ball.carrier = st; ball.shot = null;
    var s = { by: st, ox: 44, oy: 12, gy: 0, tx: 54, onTarget: true, xg: 0.2 };
    save(gk, true);
    v49Parry(gk, s);
    return { gk: gk.name, parry: v49t.parry.away, atk: v49t.reb ? v49t.reb.atk : null,
      x: v49t.reb ? Math.round(v49t.reb.x * 10) / 10 : null, y: v49t.reb ? Math.round(v49t.reb.y * 10) / 10 : null };
  };
  M.qaSweep = function () {
    if (!M.running || M.phase === 'ended') { return null; }
    var st = null, i, p;
    for (i = 0; i < players.length; i++) {
      p = players[i];
      if (p.side === 'home' && !p.off && (p.pos === 'ST' || p.pos === 'CF')) { st = p; break; }
    }
    var gk = goalkeeper('away');
    if (!st || !gk) { return null; }
    play.phase = 'play'; M.phase = 'play';
    v49t.cool.sweep.away = 0; v49t.sweepTry.away = 0; v49t.sweep = null;
    /* 수비 라인 뒤 단독 1:1 상황을 만든다 */
    for (i = 0; i < players.length; i++) {
      p = players[i];
      if (p.side === 'away' && !p.off && !isGK(p)) { p.x = p.x < 50 ? 20 : 80; p.y = 46; }
    }
    st.x = 48; st.y = 24;
    ball.carrier = st; ball.x = st.x; ball.y = st.y; ball.kind = 'idle'; ball.offside = null;
    play.atkSide = 'home';
    var ok = v49SweepStart(st, true);
    return { ok: ok, gk: gk.name, y: Math.round(gk.y * 10) / 10, sweep: v49t.sweep ? v49t.sweep.side : null };
  };
  M.qaOneTwo = function () {
    if (!M.running || M.phase === 'ended') { return null; }
    var i, p = null, q = null, x;
    for (i = 0; i < players.length; i++) {
      x = players[i];
      if (x.side !== 'home' || x.off || isGK(x)) { continue; }
      if (!p && x.pos === 'CM') { p = x; }
      if (!q && x.pos === 'AM') { q = x; }
    }
    if (!p) { for (i = 0; i < players.length && !p; i++) { x = players[i]; if (x.side === 'home' && !x.off && !isGK(x) && x !== q) { p = x; } } }
    if (!q) { for (i = 0; i < players.length && !q; i++) { x = players[i]; if (x.side === 'home' && !x.off && !isGK(x) && x !== p) { q = x; } } }
    if (!p || !q) { return null; }
    play.phase = 'play'; M.phase = 'play';
    p.x = 40; p.y = 55; q.x = 52; q.y = 42;
    ball.carrier = p; ball.x = p.x; ball.y = p.y; ball.kind = 'idle';
    var gapX = clamp(p.x + (q.x - p.x) * 0.22 + (50 - p.x) * 0.10, 5, WORLD_W - 5);
    var gapY = clamp(p.y + goalDir(p.side) * 9, 5, WORLD_H - 5);
    oneTwo = { passer: p, receiver: q, x: gapX, y: gapY, t: 1.75, v49: true };
    p.runTo = { x: gapX, y: gapY }; p.runT = 1.65;
    play.oneTwoLine = { x1: p.x, y1: p.y, x2: gapX, y2: gapY, t: 1.3, t0: 1.3, side: p.side };
    v49t.oneTwoTry.home += 1;
    v49t.qaPair = oneTwo;
    bubbleUnique(p, '🔁 원투!', '#8ff0b6', 1.2);
    return { passer: p.name, receiver: q.name, line: !!play.oneTwoLine };
  };
  M.qaOneTwoReturn = function () {
    var wt = oneTwo || v49t.qaPair;
    if (!wt) { return null; }
    oneTwo = wt;
    wt.t = 1.75;
    var rv = wt.receiver;
    ball.carrier = rv; ball.x = rv.x; ball.y = rv.y;
    var ok = wallReturn(rv, wt, true);
    return { ok: ok, oneTwo: v49t.oneTwo.home, line: play.oneTwoLine ? !!play.oneTwoLine.ret : false };
  };
  M.qaCorner = function (side) {
    side = side || 'home';
    if (!M.running || M.phase === 'ended') { return null; }
    play.phase = 'play'; M.phase = 'play';
    ball.carrier = null; ball.kind = 'idle';
    ball.x = side === 'home' ? 2.4 : WORLD_W - 2.4;
    ball.y = side === 'home' ? 2.2 : WORLD_H - 2.2;
    v49t.gkUp = null;
    v49t.cornerLanding = null;
    doCorner(side);
    return { min: minute(), setpiece: play.setpiece ? play.setpiece.type : null,
      ball: { x: Math.round(ball.x * 10) / 10, y: Math.round(ball.y * 10) / 10 },
      slots: spLayout ? spLayout.slots.length : 0 };
  };
  M.qaGkCorner = function (side) {
    side = side || 'home';
    if (!M.running || M.phase === 'ended') { return null; }
    halftimeDone = true; addedDecided.first = true; addedDecided.second = true;
    if (!addedTime.first) { addedTime.first = 2; }
    addedTime.second = 4;
    simTime = 89 * PER_MIN;
    M.clock = 89;
    if (side === 'home') { M.homeScore = 0; M.awayScore = 1; } else { M.homeScore = 1; M.awayScore = 0; }
    v49t.gkUpN[side] = 0; v49t.gkUp = null;
    play.phase = 'play'; M.phase = 'play';
    ball.carrier = null; ball.kind = 'idle';
    ball.x = side === 'home' ? 2.4 : WORLD_W - 2.4;
    ball.y = side === 'home' ? 2.2 : WORLD_H - 2.2;
    doCorner(side);
    return { min: minute(), n: v49t.gkUpN[side],
      gkUp: v49t.gkUp ? { side: v49t.gkUp.side, gk: v49t.gkUp.gk.name } : null,
      layout: play.setpiece ? play.setpiece.type : null };
  };
  M.qaWaste = function (side) {
    side = side || 'home';
    if (!M.running || M.phase === 'ended') { return null; }
    halftimeDone = true; addedDecided.first = true; addedDecided.second = true;
    addedTime.second = 4;
    simTime = 88 * PER_MIN;
    M.clock = 88;
    if (side === 'home') { M.homeScore = 1; M.awayScore = 0; } else { M.homeScore = 0; M.awayScore = 1; }
    var c = null, i, p;
    for (i = 0; i < players.length; i++) {
      p = players[i];
      if (p.side === side && !p.off && !isGK(p) && (p.pos === 'LWF' || p.pos === 'RWF')) { c = p; break; }
    }
    if (!c) { for (i = 0; i < players.length; i++) { p = players[i]; if (p.side === side && !p.off && !isGK(p)) { c = p; break; } } }
    if (!c) { return null; }
    c.x = side === 'home' ? 88 : 12;
    c.y = side === 'home' ? 12 : WORLD_H - 12;
    ball.carrier = c; ball.x = c.x; ball.y = c.y; ball.kind = 'idle'; ball.shot = null;
    play.phase = 'play'; M.phase = 'play'; play.atkSide = side;
    v49t.waste[side] = 0; v49t.cool.waste[side] = 0; c.wasteT = 0;
    v49WasteTick();
    return { waste: v49t.waste[side], carrier: c.name, t: Math.round((c.wasteT || 0) * 100) / 100 };
  };

  /* v49 QA — 하네스 전용: step()을 n프레임 돌리고 상태를 돌려준다(연출 재현용) */
  M.qaStep = function (n) {
    var i;
    for (i = 0; i < (n || 1); i++) { if (M.phase !== 'ended') { step(1 / 60); } }
    var gkA = goalkeeper('away'), gkH = goalkeeper('home'), car = ball.carrier;
    return { clock: Math.round(M.clock * 100) / 100, phase: M.phase, play: play.phase,
      ball: { x: Math.round(ball.x * 10) / 10, y: Math.round(ball.y * 10) / 10, kind: ball.kind,
        carrier: car ? car.name : null },
      prog: car ? Math.round(progressOf(car.side, car.y) * 100) / 100 : null,
      gkAway: gkA ? { y: Math.round(gkA.y * 10) / 10, sweep: Math.round((gkA.sweepT || 0) * 100) / 100 } : null,
      gkHome: gkH ? { y: Math.round(gkH.y * 10) / 10, sweep: Math.round((gkH.sweepT || 0) * 100) / 100 } : null,
      sweep: v49t.sweep ? { side: v49t.sweep.side, t: Math.round(v49t.sweep.t * 100) / 100, atk: v49t.sweep.atk.name } : null,
      reb: v49t.reb ? { t: Math.round(v49t.reb.t * 100) / 100 } : null,
      duel: v49t.sweepDuel };
  };
  /* ═════════════ v62 — 완급·헤더 경합·웹툰 컷인 검증 훅 ═════════════ */
  M.v62 = function () {
    return {
      slow: v62t.slow, slowTag: v62t.slowTag, slowLast: v62t.slowLast,
      slowCool: Math.round(v62t.slowCool * 100) / 100,
      slowNow: {
        active: slowmo.t > 0, t: Math.round(slowmo.t * 1000) / 1000, k: slowmo.k,
        speed: M.speed, eff: Math.round(v62EffK(M.speed, slowmo.t > 0 ? slowmo.k : 1) * 1000) / 1000
      },
      head: v62t.head, lift: v62t.lift,
      lifters: (function () {
        var i2, o = [];
        for (i2 = 0; i2 < players.length; i2++) {
          if (players[i2].v62lift) { o.push({ name: players[i2].name, side: players[i2].side, t: Math.round(players[i2].v62lift.t * 100) / 100, h: players[i2].v62lift.h, pose: players[i2].pose }); }
        }
        return o;
      })(),
      wcut: v62t.wcut, wcutTag: v62t.wcutTag, wcutLast: v62t.wcutLast,
      skip: v62t.skip, on: v62t.on, visible: wcutVisible(), cool: Math.round(v62t.wcutCool * 100) / 100,
      suppress: v62t.suppress, art: ['goal', 'save', 'header', 'cele'].map(function (k) { return WCUT[k].img; })
    };
  };
  /* v62 — 컷인 ON/OFF (HUD 토글·설정 공용). localStorage 에 남겨 다음 경기에도 유지 */
  M.setCutin = function (on) {
    v62t.on = (on === undefined) ? !v62t.on : !!on;
    try { if (global.localStorage) { global.localStorage.setItem('ds62.cutin', v62t.on ? '1' : '0'); } } catch (e) { /* 무시 */ }
    if (!v62t.on) { hideWCut(); }
    return v62t.on;
  };
  M.cutinState = function () { return v62t.on; };
  /* v63 QA — 사선 뷰 계측: 투영 상수 · 핵심 지점 화면좌표 · 미니맵 박스 · 카메라 */
  M.v63 = function () {
    var i, p, pts = {}, keys = [['kickoffMouth', 50, 0], ['ownMouth', 50, WORLD_H], ['center', 50, 60],
      ['cornerTL', 0, 0], ['cornerTR', WORLD_W, 0], ['cornerBL', 0, WORLD_H], ['cornerBR', WORLD_W, WORLD_H]];
    for (i = 0; i < keys.length; i++) {
      p = scr(keys[i][1], keys[i][2]);
      pts[keys[i][0]] = { x: Math.round(p.x * 10) / 10, y: Math.round(p.y * 10) / 10, s: Math.round(p.s * 1000) / 1000 };
    }
    var onPitch = 0, shown = 0;
    for (i = 0; i < players.length; i++) {
      if (players[i].off) { continue; }
      p = scr(players[i].x, players[i].y);
      if (p.x >= 0 && p.x <= W && p.y >= 0 && p.y <= H) { onPitch += 1; }
      shown += 1;
    }
    return {
      on: ISO.on, view: camMode, angleDeg: Math.round(ISO.ang * 180 / Math.PI), tilt: ISO.t, tiltBase: ISO.tilt, tiltFull: ISO.fullTilt,
      k: Math.round(ISO.k * 1000) / 1000, zpx: Math.round(ISO.zpx * 100) / 100,
      canvas: { w: W, h: H }, extW: Math.round(ISO.extW * 10) / 10, extH: Math.round(ISO.extH * 10) / 10,
      cam: { x: Math.round(cam.x * 10) / 10, y: Math.round(cam.y * 10) / 10, z: Math.round(cam.z * 1000) / 1000 },
      minimap: { x: 0, y: 0, w: 0, h: 0, removed: true },
      pts: pts, players: players.length, visible: onPitch, drawn: shown,
      span: (function () {
        var c = [pts.cornerTL, pts.cornerTR, pts.cornerBL, pts.cornerBR], xs = [], ys = [], i2;
        for (i2 = 0; i2 < 4; i2++) { xs.push(c[i2].x); ys.push(c[i2].y); }
        return { x: Math.round(Math.max.apply(null, xs) - Math.min.apply(null, xs)),
                 y: Math.round(Math.max.apply(null, ys) - Math.min.apply(null, ys)) };
      })(),
      shell: (function () {
        var t = document.querySelector('.m-top'), k2 = document.querySelector('.m-ticker');
        return { top: t ? Math.round(t.getBoundingClientRect().height) : 0,
                 ticker: k2 ? Math.round(k2.getBoundingClientRect().height) : 0 };
      })(),
      frames: v63t.frames, minimapFrames: v63t.mm,
      ball: (function () { var b = scr(ball.x, ball.y); return { x: Math.round(b.x * 10) / 10, y: Math.round(b.y * 10) / 10, z: Math.round(ball.z * 100) / 100, on: b.x >= 0 && b.x <= W && b.y >= 0 && b.y <= H }; })()
    };
  };
  /* ═════════ v71 QA — 공·선수 움직임 계측 + 프레임 추적 ═════════
     한 틱마다 공 좌표(x,y,z)·선수 속도·GK 깊이·박스 인원·드리블 발 앞 거리를 남겨
     '뚝뚝 끊김(저크)'을 수치로 잡는다. */
  var v71Trace = { on: false, frames: [], cap: 900 };
  M.qaTrace = function (on) {
    v71Trace.on = !!on;
    v71Trace.frames = [];
    return v71Trace.on;
  };
  M.qaTraceOut = function () { return v71Trace.frames.slice(); };
  function v71Record(dt) {
    if (!v71Trace.on || v71Trace.frames.length >= v71Trace.cap) { return; }
    var c = ball.carrier;
    v71Trace.frames.push({
      t: Math.round(simTime * 1000) / 1000,
      x: Math.round(ball.x * 1000) / 1000,
      y: Math.round(ball.y * 1000) / 1000,
      z: Math.round(ball.z * 1000) / 1000,
      vx: Math.round((ball.vx || 0) * 100) / 100,
      vy: Math.round((ball.vy || 0) * 100) / 100,
      kind: ball.kind,
      ck: ball.crossKind || null,
      carry: c ? (c.side + ':' + c.name) : null,
      cx: c ? Math.round(c.x * 1000) / 1000 : null,
      cy: c ? Math.round(c.y * 1000) / 1000 : null,
      cvx: c ? Math.round((c.vx || 0) * 100) / 100 : null,
      cvy: c ? Math.round((c.vy || 0) * 100) / 100 : null,
      rot: Math.round((ball.rot || 0) * 1000) / 1000,
      tapT: Math.round((ball.tapT || 0) * 1000) / 1000,
      tapSide: ball.tapSide || 0,
      bd: c ? Math.round(Math.hypot(ball.x - c.x, ball.y - c.y) * 1000) / 1000 : null,
      trap: c ? Math.round((c.trapT || 0) * 1000) / 1000 : null
    });
  }
  /* v73 QA — 톡-롤 드리블 계측: 발동 횟수·공-선수 거리 파형·프레임 추적 */
  M.qaV73 = function () {
    return { taps: v73t.taps, d: Math.round(v73t.d * 100) / 100,
      minD: Math.round(v73t.minD * 100) / 100, maxD: Math.round(v73t.maxD * 100) / 100,
      tapT: Math.round(v73t.tapT * 1000) / 1000, z: Math.round(v73t.z * 100) / 100,
      vz: Math.round((ball.vz || 0) * 100) / 100, tapSide: ball.tapSide || 0,
      carrier: ball.carrier ? ball.carrier.name : null, moving: ball.carrier ? !!ball.carrier.moving : null,
      pv: ball.carrier ? Math.round(Math.hypot(ball.carrier.vx || 0, ball.carrier.vy || 0) * 10) / 10 : null,
      trace: v73t.trace.length, ev: v73t.ev.slice(-40) };
  };
  M.qaV73Reset = function () { v73t = blankV73(); return true; };
  M.qaV73Trace = function (sinceT) {
    var out = [], i, f;
    for (i = 0; i < v73t.trace.length; i++) {
      f = v73t.trace[i];
      if (sinceT == null || f.t >= sinceT) { out.push(f); }
    }
    return out;
  };

  /* v71 QA — 드리블 장면을 결정적으로 만든다(공을 최전방에 붙이고 앞으로 몬다) */
  /* ═════════ v95 — 캐릭터 모션 검증 훅 ═════════ */
  M.v95 = function () {
    var i, p, moving = 0, sprint = 0, poses = {}, sample = [];
    for (i = 0; i < players.length; i++) {
      p = players[i];
      if (p.off) { continue; }
      if (p.moving) { moving += 1; }
      if (p.sprint) { sprint += 1; }
      var ps = poseOf(p);
      poses[ps] = (poses[ps] || 0) + 1;
      if (sample.length < 4) {
        var g = scr(p.x, p.y);
        var r = Math.max(5.6, SPR_H * g.s * TOKEN_R) * tokenScale();
        sample.push({
          name: p.name, pos: p.pos, pose: ps, speed: Math.round((p.speed || 0) * 10) / 10,
          sprint: !!p.sprint, r: Math.round(r * 100) / 100,
          ph: Math.round((p.phase || 0) * 100) / 100,
          legF: Math.round(Math.sin(p.phase || 0) * 100) / 100,
          armF: Math.round(Math.cos(p.phase || 0) * 100) / 100,
          figureHpx: Math.round(r * (0.96 + (v95BodyOn() ? V95.bodyK : 0) + 1) * cam.z * 10) / 10
        });
      }
    }
    return {
      on: V95.on, bodyOn: v95BodyOn(), body: v95t.body, frames: v95t.frames, moving: moving, sprint: sprint,
      poses: poses, parts: parts.length, partCap: PART_CAP,
      tap: v95t.tap, dust: v95t.dust, streak: v95t.streak, celeb: v95t.celeb,
      impact: v95t.impact, dive: v95t.dive, sample: sample,
      bodyK: V95.bodyK, zoom: Math.round(cam.z * 1000) / 1000
    };
  };
  M.qaV95 = function (on) { V95.on = !(on === 0 || on === false); return V95.on; };
  /* v95b — 몸·팔·다리 렌더만 끄고 켠다(타격감·세리머니는 V95.on 그대로) */
  M.qaV95Body = function (on) { V95.body = !(on === 0 || on === false); return v95BodyOn(); };
  M.qaV95Reset = function () {
    v95t = { body: 0, frames: 0, move: 0, sprint: 0, poses: {}, dust: 0, tap: 0, streak: 0, celeb: 0, impact: 0, dive: 0 };
    return true;
  };
  /* QA — 특정 포즈를 화면에 세워 캡처한다(다이빙은 GK, 나머지는 필드 선수) */
  /* QA — 세리머니 집결도: 득점자·동료가 코너 목표에 얼마나 모였는지 */
  M.v95Celeb = function () {
    if (!cel) { return null; }
    var i, j, out = { scorer: cel.scorer ? cel.scorer.name : null, corner: { x: Math.round(cel.corner.x * 10) / 10, y: Math.round(cel.corner.y * 10) / 10 },
      scD: cel.scorer ? Math.round(d2(cel.scorer, cel.corner) * 10) / 10 : null,
      sc: cel.scorer ? { x: Math.round(cel.scorer.x * 10) / 10, y: Math.round(cel.scorer.y * 10) / 10,
        tx: Math.round(cel.scorer.tx * 10) / 10, ty: Math.round(cel.scorer.ty * 10) / 10,
        sp: Math.round((cel.scorer.speed || 0) * 10) / 10 } : null,
      scPose: cel.scorer ? poseOf(cel.scorer) : null, joins: [] };
    for (i = 0; i < cel.joins.length; i++) {
      j = cel.joins[i];
      out.joins.push({ name: j.name, d: Math.round(d2(j, { x: j.tx, y: j.ty }) * 10) / 10, pose: poseOf(j), off: !!j.off,
        x: Math.round(j.x * 10) / 10, y: Math.round(j.y * 10) / 10, sp: Math.round((j.speed || 0) * 10) / 10 });
    }
    out.arrived = out.joins.filter(function (q) { return q.d < 3.5; }).length;
    out.celebrating = out.joins.filter(function (q) { return q.pose === 'celebrate'; }).length;
    return out;
  };
  /* QA — 한 선수에게 표식을 두고 캡처하면, 화면에서 정확한 위치를 찾아 잘라 볼 수 있다 */
  var v95Mark = null;
  M.qaV95Mark = function (name) { v95Mark = name || null; return v95Mark; };
  function drawV95Mark() {
    if (!v95Mark) { return; }
    var i, p = null;
    for (i = 0; i < players.length; i++) {
      if (players[i].name === v95Mark && !players[i].off) { p = players[i]; break; }
    }
    if (!p) { return; }
    var g = scr(p.x, p.y);
    var r = Math.max(5.6, SPR_H * g.s * TOKEN_R) * tokenScale();
    var h = r * (0.96 + (v95BodyOn() ? V95.bodyK : 0) + 1) + r * 0.25;
    ctx.save();
    ctx.strokeStyle = '#ff00ff';
    ctx.lineWidth = Math.max(1, 1.4 / cam.z);
    ctx.strokeRect(g.x - r * 1.55, g.y - h, r * 3.1, h + 4);
    ctx.restore();
  }
  M.qaV95Pose = function (pose, side) {
    if (!M.running) { return null; }
    side = side === 'away' ? 'away' : 'home';
    var i, p, best = null, bd = 1e9, d, g;
    for (i = 0; i < players.length; i++) {
      p = players[i];
      if (p.off || p.side !== side) { continue; }
      if (pose === 'dive') { if (!isGK(p)) { continue; } }
      else if (isGK(p)) { continue; }
      /* 화면 가운데(카메라 중심)에 가장 가까운 선수를 골라야 잘린 캡처가 안 나온다 */
      g = scr(p.x, p.y);
      d = Math.hypot(g.x - cam.x, g.y - cam.y);
      if (d < bd) { bd = d; best = p; }
    }
    if (!best) { return null; }
    var pick = best;
    if (pose === 'dive') {
      pick.diveT = 0.7; pick.diveDir = pick.facing || 1;
    } else {
      setPose(pick, pose, 3.0);
    }
    var rfig = Math.round(Math.max(5.6, SPR_H * 1 * TOKEN_R) * tokenScale() * (0.96 + (v95BodyOn() ? V95.bodyK : 0) + 1) * cam.z);
    var gg = scr(pick.x, pick.y);
    return { name: pick.name, pos: pick.pos, pose: pose,
      px: Math.round(((gg.x - cam.x) * cam.z + W / 2) * 10) / 10,
      py: Math.round(((gg.y - cam.y) * cam.z + H / 2) * 10) / 10,
      barPx: Math.round(rfig) };
  };
  /* ═════════ v96 — 원형 토큰 중계 연출 검증 훅 ═════════
     한 프레임에 실제로 '그려진' 개수(dirFrame·trail·ring·arc)와 화면 배율을 같이 돌려준다. */
  M.v96 = function () {
    var i, p, vis = 0, g, hw = W / (2 * cam.z), hh = H / (2 * cam.z);
    for (i = 0; i < players.length; i++) {
      p = players[i];
      if (p.off) { continue; }
      g = scr(p.x, p.y);
      if (g.x > cam.x - hw && g.x < cam.x + hw && g.y > cam.y - hh && g.y < cam.y + hh) { vis += 1; }
    }
    return {
      on: V96.on, frames: v96t.frames,
      dir: v96t.dir, dirFrame: v96t.dirFrame, dirMove: v96t.dirMove, dirIdle: v96t.dirIdle,
      air: v96t.air, airHi: v96t.airHi,
      trail: v96t.trail, trailPts: v96t.trailPts, trailFade: v96Flight ? Math.round(v96Flight.fade * 100) / 100 : null,
      ring: v96t.ring, ringNow: v96Recv ? { name: v96Recv.p ? v96Recv.p.name : null,
        t: Math.round(v96Recv.t * 100) / 100, t0: Math.round(v96Recv.t0 * 100) / 100 } : null,
      arc: v96t.arc, arcs: v96Arcs.length, lastArc: v96t.lastArc, lastDir: v96t.lastDir.slice(-3),
      cam: { z: Math.round(cam.z * 1000) / 1000, viewW: Math.round(W / cam.z * 10) / 10,
        viewH: Math.round(H / cam.z * 10) / 10, mode: camMode, k: V96.camK },
      tokenScale: TOKEN_SCALE_BROADCAST, uiK: Math.round(uiK() * 1000) / 1000,
      visible: vis, players: players.length,
      ball: { z: Math.round(ball.z * 100) / 100, kind: ball.kind }
    };
  };
  M.qaV96 = function (on) {
    V96.on = !(on === 0 || on === false);
    return V96.on;
  };
  /* ═════════ v99 — 데드락 탈출 계측 훅 ═════════
     호진님 제보 검증용: 발동 횟수(fired) · 세트피스 밀어주기(spFired) · 최근 로그.
     슛 원점 분포도 함께 돌려줘 xG맵·슛 몰림 검수에 바로 쓴다(골문까지 거리는 120월드 기준). */
  M.v99 = function () {
    var i, s, d, w, gd, buckets = [0, 0, 0, 0, 0], goals = 0;
    for (i = 0; i < shotLog.length; i++) {
      s = shotLog[i];
      d = Math.abs(s.y - attackGoalY(s.side)) / PITCH_K;
      if (d < 6.3) { buckets[0] += 1; }
      else if (d < 11) { buckets[1] += 1; }
      else if (d < 18.9) { buckets[2] += 1; }
      else if (d < 28) { buckets[3] += 1; }
      else { buckets[4] += 1; }
      if (s.isGoal) { goals += 1; }
    }
    return {
      stuck: { fired: stuckGuard.fired, spFired: stuckGuard.spFired,
        strikes: stuckGuard.strikes, t: Math.round(stuckGuard.t * 100) / 100,
        log: stuckGuard.log.slice(), spLog: stuckGuard.spLog.slice() },
      shots: shotLog.map(function (q) {
        var dd = Math.abs(q.y - attackGoalY(q.side)) / PITCH_K;
        return { side: q.side, x: q.x, y: q.y, d: Math.round(dd * 10) / 10,
          w: Math.round(Math.abs(q.x - 50) * 10) / 10, xg: q.xg,
          on: q.onTarget, goal: q.isGoal, min: q.min, set: q.set };
      }),
      buckets: { six: buckets[0], box: buckets[1], edge: buckets[2], long: buckets[3], deep: buckets[4] },
      goals: goals, n: shotLog.length
    };
  };
  /* v99 ① — 안전장치 A/B용 끄기(검증 하네스 전용). 0 = 끔 */
  M.qaV99Stuck = function (on) { stuckGuard.off = (on === 0 || on === false); return !stuckGuard.off; };
  M.qaV99Reset = function () {
    stuckGuard.fired = 0; stuckGuard.spFired = 0; stuckGuard.strikes = 0;
    stuckGuard.log = []; stuckGuard.spLog = []; return true;
  };
  /* v99 ⑥ — 결과서 미니맵(슈팅 xG맵)이 쓰는 실제 피치 좌표.
     v97에서 월드가 120 → 154로 길어졌는데 미니맵은 120 기준으로 남아
     상대 골문 쪽 슛(y>120)이 잘려 골라인 한 줄에 겹쳐 찍혔다. 여기서 진짜 값을 내려준다. */
  M.geom = function () {
    return { worldW: WORLD_W, worldH: WORLD_H, midY: MID_Y, pitchK: PITCH_K,
      boxD: ISO_PITCH.boxD, boxX0: ISO_PITCH.boxX0, boxX1: ISO_PITCH.boxX1,
      sixD: ISO_PITCH.sixD, sixX0: ISO_PITCH.sixX0, sixX1: ISO_PITCH.sixX1,
      spotD: ISO_PITCH.spotD, circ: ISO_PITCH.circY, corner: ISO_PITCH.cornerY,
      goalHalfW: V84.halfW };
  };
  M.qaV96Reset = function () { return v96ResetCounters(); };
  /* 방향 마커만 끄기 — 켜기/끄기 같은 프레임 픽셀 비교로 '실제로 그려지는지' 검증할 때 */
  M.qaV96DirOff = function (on) { V96.dir = !(on === 1 || on === true); return !V96.dir; };
  /* 방향 마커 한 명 검사 — 마커 각도·기하·화면 좌표(줌 적용)까지 돌려준다 */
  M.qaV96Dir = function (name) {
    var i, p = null;
    for (i = 0; i < players.length; i++) {
      if (players[i].name === name && !players[i].off) { p = players[i]; break; }
    }
    if (!p) { return null; }
    var info = v96DirInfo(p);
    var g = scr(p.x, p.y);
    var r = Math.max(5.6, SPR_H * g.s * TOKEN_R) * tokenScale();
    var ringW = Math.max(0.55, r * 0.22);
    var rr = r + ringW + Math.max(0.7, r * V96.dirGapK);
    var sz = Math.max(1.25, r * V96.dirSizeK);
    var tipW = rr + sz * 0.78;
    function toPx(q) { return { x: Math.round(((q.x - cam.x) * cam.z + W / 2) * 10) / 10, y: Math.round(((q.y - cam.y) * cam.z + H / 2) * 10) / 10 }; }
    var c = toPx({ x: g.x, y: g.y - r * 0.96 });
    return {
      name: p.name, pos: p.pos, moving: info.moving, speed: Math.round(info.speed * 10) / 10,
      aim: info.aim, ang: Math.round(info.ang * 1000) / 1000,
      r: Math.round(r * 100) / 100, ringW: Math.round(ringW * 100) / 100,
      ringOuter: Math.round((r + ringW) * 100) / 100, markerR: Math.round(rr * 100) / 100,
      size: Math.round(sz * 100) / 100, gap: Math.round((rr - (r + ringW)) * 100) / 100,
      gapPx: Math.round((rr - (r + ringW)) * cam.z * 100) / 100,
      tipPx: Math.round(tipW * cam.z * 10) / 10, centerPx: c,
      tip: toPx({ x: g.x + Math.cos(info.ang) * tipW, y: g.y - r * 0.96 + Math.sin(info.ang) * tipW }),
      aimPx: (function () { var b = scr(info.tx, info.ty); return toPx(b); }())
    };
  };
  /* 공중볼 고도 그래픽 검사 — 높이별 공 반지름·그림자 퍼짐·바닥 타원 */
  M.qaV96Air = function () {
    var look = ballAirLook();
    return { z: Math.round(look.z * 10) / 10, zpx: Math.round(look.zpx * 10) / 10,
      r: Math.round(look.r * 100) / 100, baseR: Math.round(look.baseR * 100) / 100,
      scale: Math.round(look.scale * 1000) / 1000, hiK: Math.round(look.hiK * 1000) / 1000,
      spread: Math.round(look.spread * 1000) / 1000, alpha: Math.round(look.alpha * 1000) / 1000,
      srx: Math.round(look.srx * 10) / 10, sry: Math.round(look.sry * 10) / 10,
      cueOn: !!(V96.on && V96.air && look.hiK >= 0.16), cueK: Math.round(clamp((look.hiK - 0.16) / 0.84, 0, 1) * 1000) / 1000 };
  };
  /* 방향 마커 전원 검사 — 화면 안(onScreen) 선수만 골라 쓰기 위해 좌표·규칙을 함께 돌려준다 */
  M.qaV96Dirs = function () {
    var i, p, out = [];
    for (i = 0; i < players.length; i++) {
      p = players[i];
      if (p.off) { continue; }
      var r = M.qaV96Dir(p.name);
      if (r) { out.push(r); }
    }
    return out;
  };
  /* 마커 방향 규칙 집계 — run(달리는 중) / goal(캐리어) / ball(서 있음) */
  M.qaV96Aims = function () {
    var i, p, out = { run: 0, ball: 0, goal: 0, carrier: null, carrierAim: null, names: [] };
    for (i = 0; i < players.length; i++) {
      p = players[i];
      if (p.off) { continue; }
      var info = v96DirInfo(p);
      out[info.aim] = (out[info.aim] || 0) + 1;
      if (out.names.length < 40) { out.names.push(p.name + ':' + info.aim); }
      if (ball.carrier === p) { out.carrier = p.name; out.carrierAim = info.aim; out.carrierAng = Math.round(info.ang * 1000) / 1000; }
    }
    return out;
  };
  /* 정지 상태 규칙 검증 — 잠깐 멈춰 세우고 마커가 '공' 또는 '상대 골문'을 가리키는지 본다 */
  M.qaV96AimStill = function () {
    var c = ball.carrier;
    if (!c) { return null; }
    var was = { moving: c.moving, speed: c.speed, vx: c.vx, vy: c.vy };
    c.moving = false; c.speed = 0; c.vx = 0; c.vy = 0;
    var info = v96DirInfo(c);
    var g = scr(c.x, c.y), tgt = scr(c.x, attackGoalY(c.side));
    var want = Math.atan2(tgt.y - g.y, tgt.x - g.x);
    c.moving = was.moving; c.speed = was.speed; c.vx = was.vx; c.vy = was.vy;
    var d = Math.abs(info.ang - want);
    if (d > Math.PI) { d = Math.PI * 2 - d; }
    return { name: c.name, aim: info.aim, ang: Math.round(info.ang * 1000) / 1000,
      want: Math.round(want * 1000) / 1000, diff: Math.round(d * 1000) / 1000 };
  };
  /* 공의 '화면 안 실제 위치'(캔버스 오프셋 + 카메라 줌 반영) — 공중볼 픽셀 검증용 */
  M.qaV96BallPx = function () {
    var bp = scr(ball.x, ball.y), rc = canvas.getBoundingClientRect(), air = ballAirLook(), z = cam.z;
    function px(g) {
      return { x: Math.round(rc.left + ((g.x - cam.x) * z + W / 2)),
        y: Math.round(rc.top + ((g.y - cam.y) * z + H / 2)) };
    }
    var gr = px({ x: bp.x, y: bp.y });
    var bl = px({ x: bp.x, y: bp.y - air.zpx - air.r * 0.35 });
    return { ground: gr, ball: bl, z: Math.round(ball.z * 10) / 10, zpx: Math.round(air.zpx * 10) / 10,
      rpx: Math.round(air.r * z * 100) / 100, cam: { x: Math.round(cam.x), y: Math.round(cam.y), z: Math.round(z * 1000) / 1000 } };
  };

  /* 결별 패스 — QA가 정해 놓은 자리에서 실제 kickPass 를 탄다(플레이 경로 그대로) */
  M.qaV96Pass = function (type) {
    if (!M.running || M.phase === 'ended') { return null; }
    var i, x, p = null, q = null;
    for (i = 0; i < players.length; i++) {
      x = players[i];
      if (x.side !== 'home' || x.off || isGK(x)) { continue; }
      if (!p && isMidGroup(x)) { p = x; }
      if (!q && isFwdGroup(x)) { q = x; }
    }
    if (!p) { for (i = 0; i < players.length && !p; i++) { x = players[i]; if (x.side === 'home' && !x.off && !isGK(x)) { p = x; } } }
    if (!q) { for (i = 0; i < players.length && !q; i++) { x = players[i]; if (x.side === 'home' && !x.off && !isGK(x) && x !== p) { q = x; } } }
    if (!p || !q) { return null; }
    play.phase = 'play'; M.phase = 'play';
    p.x = 46; p.y = 66;
    q.x = 56; q.y = (type === 'cross' ? 22 : 44);
    p.vx = 0; p.vy = 0; q.vx = 0; q.vy = 0;
    ball.carrier = p; ball.x = p.x; ball.y = p.y;
    ball.kind = 'idle'; ball.z = 0; ball.vz = 0; ball.receiver = null; ball.flight = 0;
    ball.exempt = true;      /* QA 패스는 오프사이드 판정을 건너뛴다(연출만 본다) */
    v96ResetCounters();
    var ok = kickPass(p, q, type || 'short');
    return { ok: !!ok, from: p.name, to: q.name, type: type || 'short', kind: ball.kind,
      recv: ball.receiver ? ball.receiver.name : null, dur: Math.round((ball.dur || 0) * 100) / 100,
      loft: Math.round((ball.vz || 0) * 10) / 10,
      ring: v96Recv ? { name: v96Recv.p.name, t0: Math.round(v96Recv.t0 * 100) / 100 } : null,
      arcs: v96Arcs.length, arcLast: v96t.lastArc, pts: v96Flight ? v96Flight.pts.length : 0 };
  };
  /* 시야 — 화면에 몇 명·및 줄(DF/MF/FW)이 같이 들어오는가('3줄 대형') */
  M.qaV96Vision = function () {
    var i, p, g, hw = W / (2 * cam.z), hh = H / (2 * cam.z);
    var out = { camZ: Math.round(cam.z * 1000) / 1000, viewW: Math.round(W / cam.z * 10) / 10,
      viewH: Math.round(H / cam.z * 10) / 10, vis: 0, home: { n: 0, DF: 0, MF: 0, FW: 0 }, away: { n: 0, DF: 0, MF: 0, FW: 0 },
      spanXWorld: 0, spanYWorld: 0, minX: null, maxX: null, minY: null, maxY: null };
    for (i = 0; i < players.length; i++) {
      p = players[i];
      if (p.off) { continue; }
      g = scr(p.x, p.y);
      if (!(g.x > cam.x - hw && g.x < cam.x + hw && g.y > cam.y - hh && g.y < cam.y + hh)) { continue; }
      out.vis += 1;
      var side = p.side === 'home' ? out.home : out.away;
      side.n += 1;
      if (isGK(p)) { continue; }
      if (isDefGroup(p)) { side.DF += 1; } else if (isMidGroup(p)) { side.MF += 1; } else { side.FW += 1; }
      if (out.minX == null || p.x < out.minX) { out.minX = p.x; }
      if (out.maxX == null || p.x > out.maxX) { out.maxX = p.x; }
      if (out.minY == null || p.y < out.minY) { out.minY = p.y; }
      if (out.maxY == null || p.y > out.maxY) { out.maxY = p.y; }
    }
    out.home.lines = (out.home.DF > 0 ? 1 : 0) + (out.home.MF > 0 ? 1 : 0) + (out.home.FW > 0 ? 1 : 0);
    out.away.lines = (out.away.DF > 0 ? 1 : 0) + (out.away.MF > 0 ? 1 : 0) + (out.away.FW > 0 ? 1 : 0);
    if (out.minX != null) {
      out.spanXWorld = Math.round((out.maxX - out.minX) * 10) / 10;
      out.spanYWorld = Math.round((out.maxY - out.minY) * 10) / 10;
    }
    return out;
  };

  M.qaDrawBall = function () { return v71t.drawBall || null; };
  M.qaAlpha = function () { return renderAlpha; };
  M.qaCarrierScreen = function () {
    var c = ball.carrier;
    if (!c) { return null; }
    var a0 = scr(ball.x, ball.y), b0 = scr(c.x, c.y);
    return { px: Math.round(Math.hypot(a0.x - b0.x, a0.y - b0.y) * 10) / 10,
      world: Math.round(Math.hypot(ball.x - c.x, ball.y - c.y) * 100) / 100,
      rot: Math.round((ball.rot || 0) * 1000) / 1000, name: c.name,
      trap: Math.round((c.trapT || 0) * 1000) / 1000 };
  };
  M.qaSpeedOf = function (name) {
    var i, p;
    for (i = 0; i < players.length; i++) {
      p = players[i];
      if (p.name === name) { return { name: name, speed: Math.round((p.speed || 0) * 100) / 100, sprint: !!p.sprint, vx: Math.round((p.vx || 0) * 100) / 100, vy: Math.round((p.vy || 0) * 100) / 100 }; }
    }
    return null;
  };

  M.qaBox = function () {
    assignBoxSlots(play.atkSide);
    var out = [], i, p;
    for (i = 0; i < players.length; i++) {
      p = players[i];
      if (p.boxSlot) { out.push({ name: p.name, side: p.side, slot: p.boxSlot.name, x: Math.round(p.boxSlot.x * 10) / 10, y: Math.round(p.boxSlot.y * 10) / 10, w: p.boxSlot.w }); }
    }
    var cd = [];
    for (i = 0; i < players.length; i++) {
      p = players[i];
      if (p.side !== play.atkSide || p.off || isGK(p) || p === ball.carrier) { continue; }
      if (isFwdGroup(p) || (isMidGroup(p) && (p.pos === 'AM' || p.pos === 'CM'))) {
        cd.push({ name: p.name, pos: p.pos, fwd: !!isFwdGroup(p) });
      }
    }
    return { atk: play.atkSide, carrier: ball.carrier ? ball.carrier.name : null,
      prog: Math.round(progressOf(play.atkSide, ball.y) * 100) / 100, slots: out, rush: v71t.boxRush, cands: cd, dbg: v71t.dbg };
  };

  M.debugDribble = function (side, atY) {
    if (!M.running) { return false; }
    side = side === 'away' ? 'away' : 'home';
    var i, q = null, p;
    for (i = 0; i < players.length; i++) {
      p = players[i];
      if (p.side === side && !p.off && !isGK(p) && isFwdGroup(p)) { q = p; break; }
    }
    if (!q) { return false; }
    if (typeof atY === 'number') {
      q.y = clamp(atY, 8, WORLD_H - 8);
      q.x = clamp(50 + (q.baseX - 50) * 0.35, 20, 80);
      q.tx = q.x; q.ty = q.y;
    }
    play.phase = 'play';
    play.atkSide = side;
    M.phase = 'play';
    cutinHold = 0; kick = null; fadeFx.t = 0;      /* v71 QA — 컷인/킥오프 대기 없이 바로 플레이 */
    ball.carrier = null; ball.kind = 'idle'; ball.aim = null; ball.receiver = null; ball.from = null;
    ball.x = q.x; ball.y = q.y; ball.z = 0; ball.vx = 0; ball.vy = 0; ball.trail = [];
    giveBall(q);
    q.driveT = 8;
    q.dribbleX = 50; q.dribbleY = goalDir(side) < 0 ? 8 : WORLD_H - 8; q.dribbleT = 8;
    return { name: q.name, x: Math.round(q.x * 10) / 10, y: Math.round(q.y * 10) / 10 };
  };

  M.v71 = function () {
    var i, p, gk = {}, ownBox = { home: 0, away: 0 }, atkBox = { home: 0, away: 0 };
    var sprint = 0, jog = 0, moving = 0, speeds = [], swarm = 0;
    for (i = 0; i < players.length; i++) {
      p = players[i];
      if (p.off) { continue; }
      if (p.moving) { moving += 1; if (p.sprint) { sprint += 1; } else { jog += 1; } }
      speeds.push(Math.round((p.speed || 0) * 10) / 10);
      if (Math.hypot(p.x - ball.x, p.y - ball.y) < 12) { swarm += 1; }
      if (isGK(p)) {
        var gy0 = ownGoalY(p.side);
        gk[p.side] = {
          x: Math.round(p.x * 10) / 10, y: Math.round(p.y * 10) / 10,
          depth: Math.round(Math.abs(p.y - gy0) * 10) / 10,
          tx: Math.round(p.tx * 10) / 10, ty: Math.round(p.ty * 10) / 10,
          zone: p.zone, dir: goalDir(p.side), gy: gy0
        };
      }
      if (Math.abs(p.y - ownGoalY(p.side)) < V54.boxD) { ownBox[p.side] += 1; }
      if (p.side === 'home' && (p.pos === 'CB') && !p.off) {
        if (!ownBox.cb) { ownBox.cb = []; }
        ownBox.cb.push({ y: Math.round(p.y * 10) / 10, ty: Math.round(p.ty * 10) / 10,
          x: Math.round(p.x * 10) / 10, tx: Math.round(p.tx * 10) / 10, sp: Math.round((p.speed || 0) * 10) / 10,
          press: !!p.pressNow });
      }
      if (Math.abs(p.y - attackGoalY(p.side)) < V54.boxD) { atkBox[p.side] += 1; }
    }
    speeds.sort(function (a, b) { return a - b; });
    var c = ball.carrier, off = null;
    if (c) {
      var a0 = scr(ball.x, ball.y), b0 = scr(c.x, c.y);
      off = { world: Math.round(Math.hypot(ball.x - c.x, ball.y - c.y) * 100) / 100,
        px: Math.round(Math.hypot(a0.x - b0.x, a0.y - b0.y) * 10) / 10 };
    }
    return {
      min: Math.round(minute()), phase: play.phase, stage: play.stage, atk: play.atkSide,
      speeds: speeds, moving: moving, sprint: sprint, jog: jog,
      gk: gk, ownBox: ownBox, atkBox: atkBox, swarm12: swarm, carrierOffset: off,
      ball: { x: Math.round(ball.x * 10) / 10, y: Math.round(ball.y * 10) / 10,
        z: Math.round(ball.z * 100) / 100, vx: Math.round((ball.vx || 0) * 10) / 10,
        vy: Math.round((ball.vy || 0) * 10) / 10, kind: ball.kind, ck: ball.crossKind || null, gz: ball.gz || 0 },
      air: ballAirLook(), bubbles: bubbleLog.slice(-8), box: v71t,
      v71: { on: V71.on, gkNarrow: V71.gkNarrow }, view: M.viewState()
    };
  };

  /* ═════════ v75 QA — 수비수 ↔ 골키퍼 전후 질서 계측 ═════════
     인플레이 중 자기 팀 GK보다 골라인 쪽(뒤)에 서 있는 수비수를 프레임/인원 단위로 센다.
     qaV75(true) 로 누적을 켜고, qaV75Out() 이 누적치를 돌려준다(끄지 않는다). */
  M.qaV75 = function (on) {
    if (!v75t.on) { v75t = blankV75(); }
    v75t.on = (on === undefined) ? true : !!on;
    return v75t.on;
  };
  /* v75 QA — 수비 질서 수정 ON/OFF (A/B 대조용). 끄면 v71의 박스 라인 4.8/7.4 · GK 전진 6+6.4로 돌아간다. */
  M.qaV75Fix = function (on) {
    V75.on = (on === undefined) ? 1 : (on ? 1 : 0);
    return !!V75.on;
  };
  M.qaV75Out = function () {
    var o = {};
    for (var k in v75t) { if (v75t.hasOwnProperty(k)) { o[k] = v75t[k]; } }
    o.gkMean = v75t.gkN ? Math.round(v75t.gkSum / v75t.gkN * 10) / 10 : null;
    o.gapMean = v75t.gapN ? Math.round(v75t.gapSum / v75t.gapN * 10) / 10 : null;
    o.behindPct = v75t.pairs ? Math.round(v75t.behind / v75t.pairs * 10000) / 100 : null;
    o.behind2Pct = v75t.pairs ? Math.round(v75t.behind2 / v75t.pairs * 10000) / 100 : null;
    o.tbehindPct = v75t.pairs ? Math.round(v75t.tbehind / v75t.pairs * 10000) / 100 : null;
    o.boxBehindPct = v75t.boxPairs ? Math.round(v75t.boxBehind / v75t.boxPairs * 10000) / 100 : null;
    o.outBehindPct = v75t.outPairs ? Math.round(v75t.outBehind / v75t.outPairs * 10000) / 100 : null;
    o.deepBehindPct = v75t.deepPairs ? Math.round(v75t.deepBehind / v75t.deepPairs * 10000) / 100 : null;
    o.cbBehindPct = v75t.cbPairs ? Math.round(v75t.cbBehind / v75t.cbPairs * 10000) / 100 : null;
    return o;
  };
  /* v75 QA — 박스 수비 장면을 결정적으로 유지한다: 상대 공격수를 지정 좌표에 세우고 그 발에 공을
     묶어 둔다(프레임마다 호출). 여러 프레임을 돌려 수비 라인이 정착한 상태를 측정하기 위한 하네스 전용 훅. */
  var qaHoldP = { p: null, side: null };
  M.qaHoldBall = function (side, x, y) {
    if (!M.running || M.phase === 'ended') { return null; }
    side = side === 'home' ? 'home' : 'away';
    var i, p = qaHoldP.p;
    if (!p || p.side !== side || p.off) {
      p = null;
      for (i = 0; i < players.length; i++) {
        var q = players[i];
        if (q.side !== side || q.off || isGK(q) || !isFwdGroup(q)) { continue; }
        if (!p) { p = q; }
        if (q.pos === 'ST' || q.pos === 'CF') { p = q; break; }
      }
      qaHoldP.p = p; qaHoldP.side = side;
    }
    if (!p) { return null; }
    play.phase = 'play'; M.phase = 'play';
    if (typeof x === 'number') { p.x = clamp(x, 4, WORLD_W - 4); }
    if (typeof y === 'number') { p.y = clamp(y, 4, WORLD_H - 4); }
    p.tx = p.x; p.ty = p.y; p.vx = 0; p.vy = 0; p.svx = 0; p.svy = 0; p.moving = false; p.speed = 0;
    ball.carrier = p; ball.kind = 'idle';
    ball.x = p.x; ball.y = p.y; ball.z = 0;
    ball.vx = 0; ball.vy = 0; ball.vz = 0; ball.aim = null; ball.receiver = null; ball.from = null;
    ball.shot = null; ball.pass = null; ball.crossKind = null;
    play.atkSide = side;
    return { name: p.name, x: Math.round(p.x * 10) / 10, y: Math.round(p.y * 10) / 10 };
  };
  /* v97b QA — 공 소유자 이름표가 공에 가리는지 도형으로 잰다(이름표 사각형 ∩ 공 원).
     overlap 0 = 안 겹침 · gap = 공 아래 끝과 이름표 위 사이 여백(px) */
  M.v97b = function () {
    var pl = v97bt.plate, b = v97bt.ball;
    var out = { plate: pl, ball: b, moved: v97bt.moved, overlap: null, gap: null, view: camMode,
      box: { w: W, h: H } };
    if (pl && b) {
      var nx = clamp(b.x, pl.x, pl.x + pl.w);
      var ny = clamp(b.y, pl.y, pl.y + pl.h);
      var d = Math.hypot(b.x - nx, b.y - ny);
      out.overlap = Math.round(Math.max(0, b.r - d) * 100) / 100;
      out.gap = Math.round((pl.y - (b.y + b.r)) * 100) / 100;
    }
    return out;
  };
  M.qaV97bReset = function () { v97bt.moved = 0; return true; };

  /* v75 QA — 수비 라인·GK 스냅샷(양 팀). 프레임 단위로 읽어 표·그래프로 쓴다. */
  M.v75 = function () {
    function one(side) {
      var gy0 = ownGoalY(side), dr0 = goalDir(side), gkP = goalkeeper(side), i, p, d, td;
      var o = { side: side, gy: gy0, dir: dr0, phase: play.phase, atk: play.atkSide,
        ballDepth: Math.round((ball.y - gy0) * dr0 * 10) / 10,
        ballY: Math.round(ball.y * 10) / 10, gk: null, df: [], behind: 0 };
      if (gkP) {
        o.gk = { name: gkP.name, x: Math.round(gkP.x * 10) / 10, y: Math.round(gkP.y * 10) / 10,
          ty: Math.round(gkP.ty * 10) / 10, depth: Math.round((gkP.y - gy0) * dr0 * 10) / 10,
          tdepth: Math.round((gkP.ty - gy0) * dr0 * 10) / 10, rush: !!gkP.gkRush };
      }
      for (i = 0; i < players.length; i++) {
        p = players[i];
        if (p.side !== side || p.off || isGK(p) || groupOf(p) !== 'DF') { continue; }
        d = (p.y - gy0) * dr0; td = (p.ty - gy0) * dr0;
        o.df.push({ name: p.name, pos: p.pos, x: Math.round(p.x * 10) / 10, y: Math.round(p.y * 10) / 10,
          ty: Math.round(p.ty * 10) / 10, depth: Math.round(d * 10) / 10, tdepth: Math.round(td * 10) / 10,
          kind: p.kind, press: !!p.pressNow, gap: o.gk ? Math.round((d - o.gk.depth) * 10) / 10 : null });
        if (o.gk && d < o.gk.depth) { o.behind += 1; }
      }
      return o;
    }
    return { min: Math.round(minute()), phase: play.phase, home: one('home'), away: one('away'),
      v75: { on: V75.on, cbOn: V75.cbOn, dfOn: V75.dfOn, gkBase: V75.gkBase, gkNear: V75.gkNear, dfGap: V75.dfGap } };
  };

  /* ═════════ v81 QA — 수비 블록 복귀·3줄 압축 계측 ═════════ */
  M.qaV81 = function (on) {
    if (!v81t.on) { v81t = blankV81(); }
    v81t.on = (on === undefined) ? true : !!on;
    return v81t.on;
  };
  /* v81 QA — 동작 ON/OFF (v80 방식 A/B 대조) */
  M.qaV81Fix = function (on) {
    V81.on = (on === undefined) ? 1 : (on ? 1 : 0);
    return !!V81.on;
  };
  M.qaV81Tune = function (o) {
    if (o) { for (var k in o) { if (V81.hasOwnProperty(k) && typeof o[k] === 'number') { V81[k] = o[k]; } } }
    return V81;
  };
  M.qaV81Out = function () {
    var o = {};
    for (var k in v81t) { if (v81t.hasOwnProperty(k)) { o[k] = v81t[k]; } }
    o.dfTgtAheadPct = v81t.dfPairs ? Math.round(v81t.dfTgtAhead / v81t.dfPairs * 1000) / 10 : null;
    o.dfPosAheadPct = v81t.dfPairs ? Math.round(v81t.dfPosAhead / v81t.dfPairs * 1000) / 10 : null;
    o.dfTgtGapMean = v81t.dfPairs ? Math.round(v81t.dfTgtGapSum / v81t.dfPairs * 10) / 10 : null;
    o.inBoxMean = v81t.dfN ? Math.round(v81t.inBoxSum / v81t.dfN * 100) / 100 : null;
    o.inMouthMean = v81t.dfN ? Math.round(v81t.inMouthSum / v81t.dfN * 100) / 100 : null;
    o.gapDFMean = v81t.gapN ? Math.round(v81t.gapDFSum / v81t.gapN * 10) / 10 : null;
    o.gapMFMean = v81t.gapN ? Math.round(v81t.gapMFSum / v81t.gapN * 10) / 10 : null;
    o.retSprintPct = v81t.retN ? Math.round(v81t.retSprint / v81t.retN * 1000) / 10 : null;
    o.retSpeedMean = v81t.retN ? Math.round(v81t.sprintSum / v81t.retN * 10) / 10 : null;
    o.nearBoxMean = v81t.nearFrames ? Math.round(v81t.nearBoxSum / v81t.nearFrames * 100) / 100 : null;
    o.nearMouthMean = v81t.nearFrames ? Math.round(v81t.nearMouthSum / v81t.nearFrames * 100) / 100 : null;
    o.atkGapDFMean = v81t.atkN ? Math.round(v81t.atkGapDFSum / v81t.atkN * 10) / 10 : null;
    o.atkGapMFMean = v81t.atkN ? Math.round(v81t.atkGapMFSum / v81t.atkN * 10) / 10 : null;
    return o;
  };
  /* v81 QA — 양 팀 3줄 스냅샷(깊이 기준). 수비 블록이 공 뒤로 내려섰는지 한 화면으로 읽는다. */
  M.v81 = function () {
    function one(side) {
      var gy0 = ownGoalY(side), dr0 = goalDir(side), i, p, gr, o;
      o = { side: side, ballDepth: Math.round((ball.y - gy0) * dr0 * 10) / 10,
        atk: !!(ball.carrier && ball.carrier.side === side), df: [], mf: [], fw: [], gk: null };
      for (i = 0; i < players.length; i++) {
        p = players[i];
        if (p.side !== side || p.off) { continue; }
        if (isGK(p)) {
          o.gk = { d: Math.round((p.y - gy0) * dr0 * 10) / 10, ty: Math.round((p.ty - gy0) * dr0 * 10) / 10 };
          continue;
        }
        gr = groupOf(p);
        var end = { name: p.name, pos: p.pos, kind: p.kind, x: Math.round(p.x * 10) / 10,
          d: Math.round((p.y - gy0) * dr0 * 10) / 10, ty: Math.round((p.ty - gy0) * dr0 * 10) / 10,
          sp: Math.round((p.speed || 0) * 10) / 10, sprint: !!p.sprint, press: !!p.pressNow };
        (gr === 'DF' ? o.df : (gr === 'MF' ? o.mf : o.fw)).push(end);
      }
      return o;
    }
    return { min: Math.round(minute()), phase: play.phase, ball: { x: Math.round(ball.x * 10) / 10, y: Math.round(ball.y * 10) / 10 },
      home: one('home'), away: one('away'), cfg: V81 };
  };
  M.qaView = function (on) { return M.setIso(on); };
  /* ═════════ v82 QA — 템포 3단계 · 앵커링 · 순환 패스 · 블록/세컨볼 · 세트피스 대형 ═════════ */
  M.qaV82 = function (on) {
    if (!v82t.on) { v82t = blankV82(); }
    v82t.on = (on === undefined) ? true : !!on;
    return v82t.on;
  };
  /* v82 QA — 동작 ON/OFF(v81 방식 A/B 대조) */
  M.qaV82Fix = function (on) {
    V82.on = (on === undefined) ? 1 : (on ? 1 : 0);
    return !!V82.on;
  };
  M.qaV82Tune = function (o) {
    if (o) { for (var k in o) { if (V82.hasOwnProperty(k) && typeof o[k] === 'number') { V82[k] = o[k]; } } }
    return V82;
  };
  M.qaV82Out = function () {
    var o = { on: !!(V82.on && v82t.on), frames: v82t.frames, cfg: {} };
    var z;
    for (z in v82t.zone) {
      if (!v82t.zone.hasOwnProperty(z)) { continue; }
      o.cfg[z] = v82t.tempoSum[z] ? Math.round(v82t.tempoSum[z] / v82t.zone[z] * 1000) / 1000 : null;
      o['zone_' + z] = v82t.zone[z];
      o['dec_' + z] = v82t.dec[z];
      o['passN_' + z] = v82t.passN[z];
      o['passSpd_' + z] = v82t.passN[z] ? Math.round(v82t.passSpd[z] / v82t.passN[z] * 10) / 10 : null;
      o['passPace_' + z] = v82t.passDist[z] ? Math.round(v82t.passSpd[z] / v82t.passDist[z] * 1000) / 1000 : null;
      o['passDist_' + z] = v82t.passN[z] ? Math.round(v82t.passDist[z] / v82t.passN[z] * 10) / 10 : null;
      o['sprintPct_' + z] = v82t.plyN[z] ? Math.round(v82t.sprintN[z] / v82t.plyN[z] * 1000) / 10 : null;
      o['spd_' + z] = v82t.spdN[z] ? Math.round(v82t.spdSum[z] / v82t.spdN[z] * 100) / 100 : null;
    }
    o.anchorMean = v82t.anchorN ? Math.round(v82t.anchorSum / v82t.anchorN * 10) / 10 : null;
    o.anchorMax = Math.round(v82t.anchorMax * 10) / 10;
    o.anchorOverPct = v82t.anchorN ? Math.round(v82t.anchorOver / v82t.anchorN * 1000) / 10 : null;
    o.springN = v82t.springN; o.tetherN = v82t.tetherN;
    o.chaseN = v82t.chaseN; o.chaseMax = Math.round(v82t.chaseMax * 10) / 10;
    o.chaseOverPct = v82t.chaseN ? Math.round(v82t.chaseOver / v82t.chaseN * 1000) / 10 : null;
    o.chaseOverMean = v82t.chaseOver ? Math.round(v82t.chaseOverSum / v82t.chaseOver * 10) / 10 : null;
    o.chaseTgtOverPct = v82t.chaseN ? Math.round(v82t.chaseTgtOver / v82t.chaseN * 1000) / 10 : null;
    o.fwdBlocked = v82t.fwdBlocked; o.circ = v82t.circ; o.circFlat = v82t.circFlat; o.sw = v82t.sw;
    o.giveGo = v82t.giveGo; o.overlap = v82t.overlap; o.cutOverlap = v82t.cutOverlap;
    o.block = v82t.block; o.blockShot = v82t.blockShot; o.blockCand = v82t.blockCand; o.blockNoLane = v82t.blockNoLane; o.blockSkip = v82t.blockSkip; o.rebScramble = v82t.rebScramble;
    o.parry = v82t.parry; o.post = v82t.post;
    o.touchN = v82t.touchN;
    o.trapMean = v82t.touchN ? Math.round(v82t.trapSum / v82t.touchN * 1000) / 1000 : null;
    o.trapLong = v82t.trapLong;
    o.sp = { corner: v82t.sp.corner, fk: v82t.sp.fk, n: v82t.sp.spN,
      atkInBox: v82t.sp.spN ? Math.round(v82t.sp.atkInBox / v82t.sp.spN * 10) / 10 : null,
      defInBox: v82t.sp.spN ? Math.round(v82t.sp.defInBox / v82t.sp.spN * 10) / 10 : null,
      wall: v82t.sp.spN ? Math.round(v82t.sp.wall / v82t.sp.spN * 10) / 10 : null,
      last: v82t.sp.last || null };
    return o;
  };
  /* v82 — 템포·앵커 상태를 양 팀 스냅샷으로 */
  M.v82 = function () {
    function one(side) {
      var i, p, an, d, mx = 0, sum = 0, n = 0;
      for (i = 0; i < players.length; i++) {
        p = players[i];
        if (p.side !== side || p.off || isGK(p)) { continue; }
        an = anchorOf(p);
        d = Math.hypot(p.x - an.x, p.y - an.y);
        sum += d; n += 1; if (d > mx) { mx = d; }
      }
      return { side: side, zone: v82ZoneOf(side), tempo: Math.round(v82TempoOf(side) * 1000) / 1000,
        decK: Math.round(v82DecK(side) * 1000) / 1000, atk: !!(ball.carrier && ball.carrier.side === side),
        anchorMean: n ? Math.round(sum / n * 10) / 10 : 0, anchorMax: Math.round(mx * 10) / 10 };
    }
    return { min: Math.round(minute()), phase: play.phase, prog: { home: Math.round(progressOf('home', ball.y) * 100) / 100 },
      home: one('home'), away: one('away'), cfg: V82 };
  };
  /* v82 QA — 세트피스 대형 재현(코너·박스 앞 프리킥) — 스크린샷·인원 계측용 */
  M.qaSetpiece = function (kind, side, x, y) {
    side = (side === 'away') ? 'away' : 'home';
    if (!M.running || M.phase === 'ended') { return null; }
    halftimeDone = true; addedDecided.first = true; addedDecided.second = true;
    addedTime.second = 4;
    simTime = 60 * PER_MIN; M.clock = 60;
    play.phase = 'play'; M.phase = 'play';
    ball.carrier = null; ball.kind = 'idle'; ball.vx = 0; ball.vy = 0; ball.shot = null;
    if (kind === 'fk') {
      ball.x = (typeof x === 'number') ? x : 50;
      ball.y = (typeof y === 'number') ? y : (side === 'home' ? 26 : WORLD_H - 26);
      freeKick(side, ball.x, ball.y, false, null);
    } else {
      ball.x = (typeof x === 'number') ? x : (side === 'home' ? 2 : WORLD_W - 2);
      ball.y = (typeof y === 'number') ? y : (side === 'home' ? 2 : WORLD_H - 2);
      doCorner(side);
    }
    return { type: play.setpiece ? play.setpiece.type : null, t: play.setpiece ? Math.round(play.setpiece.t * 10) / 10 : 0,
      slots: spLayout ? spLayout.slots.length : 0, wall: spLayout ? spLayout.wall : 0,
      box: spLayout ? spLayout.slots.filter(function (s) { return s.role === 'near' || s.role === 'far' || s.role === 'spot' || s.role === 'six' || s.role === 'second'; }).length : 0 };
  };
  /* v82 QA — 슈팅 블록 재현: 슛 라인에 수비수를 세우고 슛을 쏘게 한다 */
  M.qaBlockShot = function () {
    if (!M.running || M.phase === 'ended') { return null; }
    var i, st = null, df = null, q, d;
    for (i = 0; i < players.length; i++) {
      q = players[i];
      if (q.side === 'home' && !q.off && !isGK(q) && (q.pos === 'ST' || q.pos === 'CF')) { st = q; break; }
    }
    if (!st) {
      for (i = 0; i < players.length; i++) {
        q = players[i];
        if (q.side === 'home' && !q.off && !isGK(q)) { st = q; break; }
      }
    }
    for (i = 0; i < players.length; i++) {
      d = players[i];
      if (d.side === 'away' && !d.off && groupOf(d) === 'DF') { df = d; break; }
    }
    if (!st || !df) { return null; }
    halftimeDone = true; addedDecided.first = true; addedDecided.second = true;
    addedTime.second = 4;
    simTime = 60 * PER_MIN; M.clock = 60;
    play.phase = 'play'; M.phase = 'play';
    st.x = 50; st.y = 22; st.tx = 50; st.ty = 22; st.vx = 0; st.vy = 0; st.svx = 0; st.svy = 0;
    df.x = 50; df.y = 17.5; df.tx = 50; df.ty = 17.5; df.vx = 0; df.vy = 0; df.svx = 0; df.svy = 0;
    ball.carrier = st; ball.kind = 'idle'; ball.x = 50; ball.y = 22; ball.z = 0;
    ball.vx = 0; ball.vy = 0; ball.shot = null; v49t.reb = null;
    v82t.coolBlock.away = 0;
    shoot(st, 22);
    /* QA — 슛이 도착하는 동안 수비수가 자리를 뜨지 않도록 비행을 짧게 묶는다 */
    ball.dur = 0.12; ball.flight = 0.09;
    return { by: st.name, def: df.name, cand: !!v82BlockCandidate(st, ball.shot) };
  };
  /* v82 QA — 오버래핑 런 재현 */
  M.qaOverlap = function () {
    if (!M.running) { return null; }
    var i, p = null, q;
    for (i = 0; i < players.length; i++) {
      q = players[i];
      if (q.side === 'home' && !q.off && (q.pos === 'LWF' || q.pos === 'RWF')) { p = q; break; }
    }
    if (!p) {
      for (i = 0; i < players.length; i++) {
        q = players[i];
        if (q.side === 'home' && !q.off && !isGK(q) && (q.pos === 'LM' || q.pos === 'RM' || q.pos === 'LB' || q.pos === 'RB' || q.pos === 'LWB' || q.pos === 'RWB')) { p = q; break; }
      }
    }
    if (!p) { return null; }
    play.phase = 'play'; M.phase = 'play';
    p.x = p.x < 50 ? 14 : 86; p.y = 34;
    p.tx = p.x; p.ty = p.y;
    /* 같은 쪽 풀백을 윙어 바로 뒤 털치라인에 세운 뒤 오버래핑을 건다(재현 장면) */
    var fbTry = null, side = p.x < 50;
    for (i = 0; i < players.length; i++) {
      q = players[i];
      if (q.side !== 'home' || q.off || isGK(q) || q === p) { continue; }
      if (!(q.pos === 'LB' || q.pos === 'RB' || q.pos === 'LWB' || q.pos === 'RWB')) { continue; }
      if ((q.x < 50) !== side) { continue; }
      fbTry = q; break;
    }
    if (fbTry) {
      fbTry.x = side ? 10 : 90; fbTry.y = 52;
      fbTry.tx = fbTry.x; fbTry.ty = fbTry.y;
      fbTry.runT = 0; fbTry.overlapT = 0;
    }
    ball.carrier = p; ball.kind = 'idle'; ball.x = p.x; ball.y = p.y; ball.z = 0;
    var ok = v82OverlapRun(p);
    var fb = null;
    for (i = 0; i < players.length; i++) {
      q = players[i];
      if (q.side === 'home' && !q.off && q.overlapT > 0) { fb = q; break; }
    }
    return { wing: p.name, ok: ok, fb: fb ? fb.name : null,
      runTo: fb ? { x: Math.round(fb.runTo.x * 10) / 10, y: Math.round(fb.runTo.y * 10) / 10 } : null };
  };
  /* v82 QA — 반대 전환 패스 재현 */
  M.qaSwitchPass = function () {
    if (!M.running) { return null; }
    var i, p = null, q, best = null, bd = 0;
    for (i = 0; i < players.length; i++) {
      q = players[i];
      if (q.side === 'home' && !q.off && !isGK(q) && (q.pos === 'LB' || q.pos === 'LWB' || q.pos === 'LM')) { p = q; break; }
    }
    if (!p) { for (i = 0; i < players.length; i++) { q = players[i]; if (q.side === 'home' && !q.off && !isGK(q)) { p = q; break; } } }
    if (!p) { return null; }
    for (i = 0; i < players.length; i++) {
      q = players[i];
      if (q.side !== 'home' || q.off || isGK(q) || q === p) { continue; }
      if (Math.abs(q.x - p.x) > bd) { bd = Math.abs(q.x - p.x); best = q; }
    }
    if (!best) { return null; }
    play.phase = 'play'; M.phase = 'play';
    p.x = 12; p.y = 60; p.tx = p.x; p.ty = p.y;
    ball.carrier = p; ball.kind = 'idle'; ball.x = p.x; ball.y = p.y; ball.z = 0;
    var ok = kickPass(p, best, 'switchLong');
    v82t.sw += 1;
    return { from: p.name, to: best.name, dx: Math.round(bd * 10) / 10, ok: ok };
  };
  /* v70 QA — 공을 지정한 월드 좌표로 옮긴 뒤 카메라가 따라가는지 확인할 때.
     (시뮬레이션 좌표를 바꾸는 테스트 전용 훅 — 실경기 흐름은 건드리지 않는다) */
  M.qaBallTo = function (x, y) {
    ball.x = clamp(x, 0, WORLD_W); ball.y = clamp(y, 0, WORLD_H);
    ball.z = 0; ball.vx = 0; ball.vy = 0; ball.vz = 0;
    ball.kind = 'loose'; ball.carrier = null; ball.trail = [];
    play.passLine = null;
    updateCamera(0.5);
    if (M.running) { draw(); }
    return { x: ball.x, y: ball.y, cam: { x: cam.x, y: cam.y, z: cam.z } };
  };
  /* v63 QA — 카메라를 강제로 끝까지 몰아 빈 공간(배경 누출)이 없는지 확인할 때 */
  M.qaCam = function (x, y, z) {    if (typeof x === 'number') { cam.x = x; }
    if (typeof y === 'number') { cam.y = y; }
    if (typeof z === 'number') { cam.z = z; }
    camClampToView();
    draw();
    return { x: Math.round(cam.x * 10) / 10, y: Math.round(cam.y * 10) / 10, z: Math.round(cam.z * 1000) / 1000 };
  };
  /* v63b QA — 배경 누출(스타디움이 덮지 못한 화면 픽셀) 측정.
     바닥 그라데이션을 자홍(#ff00ff) 센티넬로 칠하고, 그 색이 남아 있는 픽셀을 센다.
     카메라를 코너·골라인 끝까지 몰았을 때 이 값이 0이면 '빈 공간 0px'. */
  M.qaHoleBg = function (on) {
    qaHoleBg = !!on;
    buildPitchLayer();
    if (M.running) { draw(); }
    return qaHoleBg;
  };
  M.qaHoleScan = function () {
    if (!canvas) { return { hole: -1, pct: -1, w: 0, h: 0 }; }
    var g2 = canvas.getContext('2d');
    var d = g2.getImageData(0, 0, canvas.width, canvas.height).data;
    var hole = 0, n = d.length / 4;
    for (var i = 0; i < d.length; i += 4) {
      var r = d[i], gg = d[i + 1], b = d[i + 2];
      if (r >= 250 && b >= 250 && gg <= 8) { hole += 1; }
    }
    return { hole: hole, pct: Math.round(hole / n * 10000) / 100, w: canvas.width, h: canvas.height };
  };
  /* v62 QA — 컷인·완급을 하네스에서 바로 띄워 보는 훅 */
  M.qaCutin = function (kind, ms) {
    if (!M.running) { return false; }
    v62t.wcutCool = 0;
    return webtoonCutin(kind || 'goal', 'QA 리허설 · ' + minute() + "'", { force: true, ms: ms || 1000, name: '테스트' });
  };
  /* v62 QA — 멈춤 화면에서 연출을 한 프레임씩 끊어 찍기 위한 하네스용 정지(PAUSE 오버레이 숨김) */
  var qaPauseHide = false;
  /* v97c QA — 슛 결과를 강제해 '골대 밖 슛/골대 강타/선방'에서 GOAL 표시가 뜨지 않는지 본다.
     {onTarget, post, isGoal} 중 지정한 값만 덮어쓴다(하네스 전용, 기본 null). */
  var qaShotForce = null;
  M.qaShotForce = function (o) { qaShotForce = o || null; return qaShotForce; };
  /* v105 — 하네스 전용: 다음 골의 종류를 강제(normal/comeback/late/hattrick) · 스킨 전환 · 득점 계수 조정 */
  var qaForceKind = null;
  M.qaV105Goal = function (kind) {
    qaForceKind = (kind && V105_KIND[kind]) ? kind : null;
    return qaForceKind;
  };
  M.qaGoalSkin = function (key) {
    if (key && V105.skins[key]) { V105.skin = key; }
    v105t.skin = V105.skin;
    return { skin: V105.skin, name: v105Skin().name, shape: v105Skin().shape };
  };
  M.qaV105Fin = function (v) {
    if (v && typeof v === 'object') {
      if (typeof v.xgK === 'number' && isFinite(v.xgK) && v.xgK > 0) { V105.xgK = v.xgK; }
      if (typeof v.finK === 'number' && isFinite(v.finK) && v.finK > 0) { V105.finK = v.finK; }
    } else if (typeof v === 'number' && isFinite(v) && v > 0) { V105.xgK = v; }
    return { xgK: V105.xgK, finK: V105.finK };
  };
  M.qaV105 = function () {
    return { xgK: V105.xgK, skin: V105.skin, shapes: Object.keys(V105.skins),
      impact: v105t.impact, vib: v105t.vib, special: JSON.parse(JSON.stringify(v105t.special)),
      mini: { t: Math.round(goalMini.t * 100) / 100, t0: goalMini.t0, on: goalMini.t0 > 0 },
      pop: { t: Math.round(goalPop.t * 100) / 100, word: goalPop.word, kind: goalPop.kind },
      vig: { t: Math.round(goalVig.t * 100) / 100, kind: goalVig.kind }, fires: goalFire.length };
  };
  /* v109 — 팀컬러 시너지·7각 상성이 경기 엔진에 실제로 들어갔는지 보는 QA 훅 */
  M.v109 = function () {
    return {
      home: v109cfg.home || null, away: v109cfg.away || null,
      edge: v109cfg.edge || 0, edgeSide: v109cfg.edgeSide || '', edgeOvr: v109cfg.edgeOvr || 0,
      gap: { home: Math.round(gapOf('home') * 100) / 100, away: Math.round(gapOf('away') * 100) / 100 }
    };
  };
  /* v107 — 비서 메인 버프·시너지·폭죽 스킨이 경기 엔진에 실제로 들어갔는지 보는 QA 훅 */
  M.v107 = function () {
    return {
      skin: V105.skin, skins: Object.keys(V105.skins),
      sec: v107cfg.secMain ? { form: v107cfg.secMain.form, pos: v107cfg.secMain.pos.slice(), stat: v107cfg.secMain.stat, lvl: v107cfg.secMain.lvl } : null,
      syn: (v107cfg.syn || []).map(function (x) { return x.k || ''; }),
      aiBonus: v107cfg.aiBonus || 0,
      homeShootBuff: (function () {
        var out = [], i, q;
        for (i = 0; i < players.length; i++) {
          q = players[i];
          if (q.side === 'home' && secLv(q, 'shoot') > 0) { out.push({ name: q.player.name, pos: q.pos, lv: secLv(q, 'shoot') }); }
        }
        return out;
      })()
    };
  };
  /* v105 — 하네스 전용: 실제 goal() 을 골라서 발동(특화 골 팝업·비네트·미니 컷인 캡처용)
     주의: M.qaGoal 은 v62 웹툰 카드 테스터가 이미 쓴다 → 이름을 qaV105Goal 로 둔다. */
  M.qaV105Goal = function (side, kind) {
    if (!M.running) { return null; }
    side = side === 'away' ? 'away' : 'home';
    var cand = [], i, q;
    for (i = 0; i < players.length; i++) {
      q = players[i];
      if (q.side === side && !q.off && !isGK(q)) { cand.push(q); }
    }
    if (!cand.length) { return null; }
    var scorer = cand[Math.floor(Math.random() * cand.length)];
    qaForceKind = (kind && V105_KIND[kind]) ? kind : null;
    goal(scorer, side);
    qaForceKind = null;
    return { home: M.homeScore, away: M.awayScore, kind: goalPop.kind, word: goalPop.word,
      name: scorer.name, mini: goalMini.t0 > 0, fires: goalFire.length };
  };
  /* v105 — 루즈볼 추격 하네스: 공을 빈 곳에 놓고 n프레임 뒤 양 팀 최단거리 선수가 실제로
     달려갔는지(거리 감소 · kind=chase) 잰다. "우리 팀은 안 감" 버그의 회귀 검사용. */
  M.qaChase = function (x, y, frames) {
    if (!M.running) { return null; }
    var i, p;
    ball.x = clamp(x, 2, WORLD_W - 2);
    ball.y = clamp(y, 2, WORLD_H - 2);
    ball.z = 0; ball.vx = 0; ball.vy = 0; ball.vz = 0;
    ball.kind = 'loose'; ball.carrier = null; ball.receiver = null; ball.from = null;
    ball.trail = []; ball.aim = null;
    play.passLine = null;
    function nearestOf(side) {
      var bi = null, bd = 1e9, k, q, dd;
      for (k = 0; k < players.length; k++) {
        q = players[k];
        if (q.side !== side || q.off || isGK(q)) { continue; }
        dd = Math.hypot(q.x - ball.x, q.y - ball.y);
        if (dd < bd) { bd = dd; bi = q; }
      }
      return bi ? { name: bi.name, x: Math.round(bi.x * 10) / 10, y: Math.round(bi.y * 10) / 10,
        d: Math.round(bd * 10) / 10, kind: bi.kind, sprint: !!bi.sprint } : null;
    }
    var before = { home: nearestOf('home'), away: nearestOf('away') };
    for (i = 0; i < (frames || 60); i++) { if (M.phase !== 'ended') { step(1 / 60); } }
    var after = { home: nearestOf('home'), away: nearestOf('away') };
    return {
      atkSide: play.atkSide,
      ball: { x: Math.round(ball.x * 10) / 10, y: Math.round(ball.y * 10) / 10,
        carrier: ball.carrier ? ball.carrier.name : null, kind: ball.kind },
      before: before, after: after,
      moved: {
        home: (before.home && after.home) ? Math.round((before.home.d - after.home.d) * 10) / 10 : null,
        away: (before.away && after.away) ? Math.round((before.away.d - after.away.d) * 10) / 10 : null
      }
    };
  };
  /* v97c QA — 지금 화면에 뜬 골 표시(팝업·전광판·상황 배너·컷인·웹툰 카드)를 한 번에 읽는다. */
  M.v97c = function () {
    var sit = global.document ? global.document.getElementById('m-sit') : null;
    var cut = global.document ? global.document.getElementById('m-cutin') : null;
    var wc = global.document ? global.document.getElementById('m-wcut') : null;
    return {
      score: [M.homeScore, M.awayScore], phase: M.phase, play: play.phase,
      clock: Math.round(M.clock * 100) / 100, speed: M.speed || 1,
      pop: goalPop.t > 0 ? { on: true, word: goalPop.word, score: goalPop.score, name: goalPop.name } : { on: false },
      flash: flash.t > 0 ? { on: true, name: flash.name, score: flash.score } : { on: false },
      vig: goalVig.t > 0, shake: goalShakeQ.length, freeze: Math.round(goalFreeze * 1000) / 1000,
      pend: { cutin: Math.round(goalCutinPend * 1000) / 1000, card: Math.round(goalCardPend * 1000) / 1000 },
      sit: sit ? { on: sit.className.indexOf(' on') >= 0, text: (sit.textContent || '').slice(0, 40) } : null,
      cutin: cut ? { on: cut.classList.contains('on'), text: (cut.textContent || '').slice(0, 60) } : null,
      wcut: wc ? { on: wc.classList.contains('on'), text: (wc.textContent || '').slice(0, 90) } : null,
      net: ball.kind === 'net', netT: ball.net ? Math.round(ball.net.t * 100) / 100 : null
    };
  };
  M.qaPause = function (on) {
    qaPauseHide = !!on;
    M.paused = !!on;
    return qaPauseHide;
  };
  M.qaSlow = function (tag) { return v62Slowmo(tag || 'qa', 0.5, 0.35); };
  /* v62 QA — 골 이벤트를 직접 일으켜 카드 매핑(일반/헤더/극장골)을 확인한다 */
  /* ═════════════ v84 QA — 골대 크기 · 골인 · 그물 출렁임 · 단독 찬스 ═════════════ */
  M.v84 = function () {
    var g = isoGoalGeom(true);
    var bw = ball.net;
    var sIn = bw ? (ball.y - attackGoalY(bw.side)) * goalDir(bw.side) : 0;
    return {
      cfg: { halfW: V84.halfW, hK: V84.hK, netD: V84.netD, mouth: [goalMouthX0(), goalMouthX1()] },
      goalPx: { w: Math.round(g.gw * 10) / 10, h: Math.round(g.gh * 10) / 10,
                barWorld: Math.round(goalBarWorld() * 100) / 100, zoom: Math.round(cam.z * 100) / 100 },
      net: bw ? { side: bw.side, t: Math.round(bw.t * 100) / 100, hit: !!bw.hit,
                  depth: Math.round(sIn * 100) / 100, hz: Math.round((bw.hz || 0) * 100) / 100 } : null,
      ball: { x: Math.round(ball.x * 10) / 10, y: Math.round(ball.y * 10) / 10,
              z: Math.round(ball.z * 100) / 100, kind: ball.kind, inNet: ball.kind === 'net' },
      fx: { t: Math.round(netFx.t * 100) / 100, amp: Math.round(netFx.amp * 100) / 100,
            u: Math.round(((netFx.imp.x - 50) / V84.halfW) * 100) / 100,
            v: Math.round((netFx.imp.z / Math.max(0.01, goalBarWorld())) * 100) / 100 },
      t: JSON.parse(JSON.stringify(v84t))
    };
  };
  /* ═════════ v96d QA — 단독·오픈 찬스 패스 금지 · 자기 진영 백패스 금지 ═════════ */
  M.v96d = function () {
    var t = JSON.parse(JSON.stringify(v96dt));
    return {
      cfg: { on: V96D.on, killFwd: V96D.killFwd, killOpen: V96D.killOpen, soloSureD: V96D.soloSureD,
        soloSure: V96D.soloSure, soloDriveD: V96D.soloDriveD, soloFarShotK: V96D.soloFarShotK,
        soloFarShot: V96D.soloFarShot, openShotD: V96D.openShotD, openShot: V96D.openShot,
        ownBackFrom: V96D.ownBackFrom, ownBackTo: V96D.ownBackTo },
      t: t,
      carrier: ball.carrier ? { name: ball.carrier.name, side: ball.carrier.side, pos: ball.carrier.pos,
        prog: Math.round(progressOf(ball.carrier.side, ball.carrier.y) * 100) / 100,
        solo: carrierSolo, open: carrierOpen } : null
    };
  };
  M.qaV96D = function (on) { V96D.on = !(on === 0 || on === false); return V96D.on; };
  /* ═════════ v98 QA — 반칙 사유·프리킥 거리 분기·세부 스탯·포지션별 평점 ═════════ */
  M.v98 = function () {
    var sp3 = play.setpiece;
    var rs = [];
    for (var i3 = 0; i3 < ratings.length; i3++) {
      rs.push({ id: ratings[i3].id, name: ratings[i3].name, pos: ratings[i3].pos,
        role: ratings[i3].role, goals: ratings[i3].goals, assists: ratings[i3].assists,
        rating: Math.round(ratings[i3].rating * 10) / 10, mvp: !!ratings[i3].mvp, subbedOut: !!ratings[i3].subbedOut });
    }
    return JSON.parse(JSON.stringify({
      cfg: { on: V98.on, foulOn: V98.foulOn, fkOn: V98.fkOn, subOn: V98.subOn, rateOn: V98.rateOn,
        foulBase: V98.foulBase, foulMax: V98.foulMax, cardY: V98.cardY, pkP: V98.pkP,
        fkDirectD: V98.fkDirectD, fkCrossD: V98.fkCrossD },
      t: v98t,
      setpiece: sp3 ? { type: sp3.type, side: sp3.side, plan: sp3.plan, reason: sp3.reason,
        t: Math.round(sp3.t * 100) / 100, ox: sp3.ox, oy: sp3.oy, taker: sp3.taker ? sp3.taker.name : '' } : null,
      play: { phase: play.phase, atkSide: play.atkSide, clock: Math.round(M.clock * 10) / 10 },
      tac: { tactic: tactic, touch: JSON.parse(JSON.stringify(touch)), ctac: JSON.parse(JSON.stringify(ctac)),
        axes: axesOf('home') || null },
      score: [M.homeScore, M.awayScore], ratings: rs,
      stats: { passes: stats.passes, tackles: stats.tackles, saves: stats.saves, interceptions: stats.interceptions }
    }));
  };
  M.qaV98 = function (on) {
    V98.on = !(on === 0 || on === false);
    V98.foulOn = V98.on; V98.fkOn = V98.on; V98.subOn = V98.on; V98.rateOn = V98.on;
    return V98.on;
  };
  M.qaV98part = function (k, on) {
    if (V98[k] === undefined) { return null; }
    V98[k] = !(on === 0 || on === false);
    return V98[k];
  };
  /* qaFreeKick — 지정 거리의 프리킥을 직접 일으켜 분기(직접/크로스/짧은 재개)를 본다 */
  M.qaFreeKick = function (side, dist, indirect) {
    if (!M.running) { return null; }
    var gy4 = attackGoalY(side);
    ball.carrier = null; ball.kind = 'idle';
    ball.x = 50; ball.y = clamp(gy4 - goalDir(side) * dist, 8, WORLD_H - 8);
    ball.shot = null; ball.contest = null;
    freeKick(side, ball.x, ball.y, !!indirect, { reason: 'QA 프리킥' });
    return M.v98().setpiece;
  };
  /* qaFoulWhy — 상황(박스 안·뒤에서·중원…)에서 나오는 반칙 사유 분포를 표본으로 본다 */
  M.qaFoulWhy = function (a) {
    a = a || {};
    var atk = a.side || 'home', def = atk === 'home' ? 'away' : 'home';
    var carrier = null, defender = null, i4, q4;
    for (i4 = 0; i4 < players.length; i4++) {
      q4 = players[i4];
      if (q4.off || isGK(q4)) { continue; }
      if (q4.side === atk && !carrier) { carrier = q4; }
      if (q4.side === def && !defender) { defender = q4; }
    }
    if (!carrier || !defender) { return null; }
    var sv4 = { x: carrier.x, y: carrier.y, dx: defender.x, dy: defender.y };
    var y4 = (typeof a.y === 'number') ? a.y : carrier.y;
    carrier.x = (typeof a.x === 'number') ? a.x : carrier.x; carrier.y = y4;
    defender.x = carrier.x + (typeof a.dx === 'number' ? a.dx : 2);
    defender.y = y4 + (typeof a.dy === 'number' ? a.dy : 0);
    var prog4 = (typeof a.prog === 'number') ? a.prog : progressOf(atk, y4);
    var d4 = Math.abs(y4 - attackGoalY(atk));
    var n4 = a.n || 200, rs4, cnt4 = {}, k4;
    for (i4 = 0; i4 < n4; i4++) {
      rs4 = foulReasonOf(defender, carrier, !!a.inBox, prog4, d4);
      cnt4[rs4.name] = (cnt4[rs4.name] || 0) + 1;
    }
    carrier.x = sv4.x; carrier.y = sv4.y; defender.x = sv4.dx; defender.y = sv4.dy;
    return cnt4;
  };
  /* qaCrossProbe — 같은 위치에서 n번 인플레이 크로스를 올려 공중볼 경합 승률을 잰다(A/B용) */
  M.qaCrossProbe = function (side, n) {
    var winger = null, target = bestBoxTarget(side), i, q, hit = 0, tried = 0;
    for (i = 0; i < players.length; i++) {
      q = players[i];
      if (q.side !== side || q.off || isGK(q)) { continue; }
      if (q.pos === 'LWF' || q.pos === 'RWF' || q.pos === 'LWB' || q.pos === 'RWB' || isWingerPos(q)) { winger = q; break; }
    }
    if (!winger || !target) { return { n: 0, win: 0 }; }
    var gy = attackGoalY(side), dir = goalDir(side);
    for (i = 0; i < (n || 0); i++) {
      M.qaPause(true);
      winger.x = 18; winger.y = clamp(gy - dir * 30, 8, WORLD_H - 8);
      target.x = 50; target.y = clamp(gy - dir * 9, 4, WORLD_H - 4);
      ball.carrier = null; ball.kind = 'idle';
      ball.x = winger.x; ball.y = winger.y;
      var w0 = v98t.ab.airWin[side];
      launchAirCross(winger, target, 2.6);
      tried += 1;
      var guard = 0;
      while (guard++ < 260 && ball.contest) { M.qaStep(1); }
      if (v98t.ab.airWin[side] > w0) { hit += 1; }
      ball.contest = null;
    }
    return { n: tried, win: hit };
  };
  /* qaFoulNow — 지정 상황에서 실제 반칙을 한 번 일으킨다(배너·말풍선·중계 문구 확인용) */
  M.qaFoulNow = function (a) {
    a = a || {};
    var atk = a.side || 'home', def = atk === 'home' ? 'away' : 'home';
    var carrier = null, defender = null, i5, q5;
    for (i5 = 0; i5 < players.length; i5++) {
      q5 = players[i5];
      if (q5.off || isGK(q5)) { continue; }
      if (q5.side === atk && !carrier) { carrier = q5; }
      if (q5.side === def && !defender) { defender = q5; }
    }
    if (!carrier || !defender) { return null; }
    var gy5 = attackGoalY(atk);
    carrier.x = (typeof a.x === 'number') ? a.x : 50;
    carrier.y = (typeof a.y === 'number') ? a.y : (gy5 - goalDir(atk) * (a.dist || 40));
    defender.x = carrier.x + 1.6; defender.y = carrier.y + 0.4;
    ball.x = carrier.x; ball.y = carrier.y;
    giveBall(carrier);
    foul(defender, carrier);
    return M.v98();
  };
  /* v96d ⑤ QA — 경기 시계를 직접 옮긴다(추가시간·종료 휘슬 검증용). 하프타임·추가시간 플래그도 맞춰 둔다. */
  M.qaClockSet = function (min, add2, atHalf) {
    if (!M.running) { return null; }
    var m = (typeof min === 'number') ? min : 0;
    simTime = m * PER_MIN;
    M.clock = Math.min(90, simTime / PER_MIN);
    addedDecided.first = true;
    if (!addedTime.first) { addedTime.first = 2; }
    if (atHalf) {
      /* 전반 종료 직전 장면 — 하프타임 플래그는 그대로 두고 추가시간만 맞춘다 */
      addedTime.first = (typeof add2 === 'number') ? add2 : (addedTime.first || 2);
      halftimeDone = false; M.halftime = false; M.paused = false;
    } else if (m >= 45.0001) { halftimeDone = true; }
    if (!atHalf && m >= 90) {
      addedDecided.second = true;
      addedTime.second = (typeof add2 === 'number') ? add2 : (addedTime.second || 2);
    }
    v96dEndStart = 0;
    return { clock: Math.round(M.clock * 100) / 100, simTime: Math.round(simTime * 100) / 100,
      half: halftimeDone, added: [addedTime.first, addedTime.second] };
  };
  /* v96d ⑤ QA — 추가시간 종료 직전에 '날아가는 슛'을 직접 만들어 놓는다(하네스 전용, 결과는 실제 골 판정 경로). */
  M.qaTheater = function (side, secs) {
    if (!M.running) { return null; }
    side = side === 'away' ? 'away' : 'home';
    var i, p = null, q;
    for (i = 0; i < players.length; i++) {
      q = players[i];
      if (q.side !== side || q.off || isGK(q)) { continue; }
      if (!p) { p = q; }
      if (q.pos === 'ST' || q.pos === 'CF') { p = q; break; }
    }
    if (!p) { return null; }
    var gy = attackGoalY(side), dir = goalDir(side);
    kick = null; play.setpiece = null; play.phase = 'play'; M.phase = 'play';
    ball.carrier = null; ball.from = null; ball.receiver = null; ball.pass = null; ball.crossKind = null;
    ball.kind = 'shot'; ball.trail = []; ball.contest = null; ball.offside = null;
    ball.x = 50; ball.y = gy - dir * 6; ball.z = 0.8;
    ball.bx0 = ball.x; ball.by0 = ball.y;
    ball.flight = 0; ball.dur = (typeof secs === 'number' && secs > 0) ? secs : 0.6;
    ball.aim = { x: 50, y: gy };
    ball.shot = { by: p, xg: 0.85, onTarget: true, isGoal: true, long: false, tx: 50, gy: gy,
      ox: ball.x, oy: ball.y, second: false, h: 0.8 };
    ball.entryH = 0.8;
    countShot(side, 0.85);
    return { by: p.name, y: Math.round(ball.y * 10) / 10, dur: ball.dur, kind: ball.kind };
  };
  /* v96d QA — 종료 보류 상태 단발 조회(종료 휘슬이 미뤄지는 조건) */
  M.qaEndWatch = function () {
    /* v97c — 예전에는 여기서 v96dHoldEnd()를 '다시' 불러, 상한(18초)이 찬 프레임에
       타이머를 되돌려 버렸다(하네스가 볼수록 휘슬이 영원히 안 남). 마지막 판정 결과를 읽기만 한다. */
    var w = v96dHoldLast;
    return { hold: w, since: Math.round(v96dEndStart * 100) / 100, t: JSON.parse(JSON.stringify(v96dt)),
      ball: { kind: ball.kind, y: Math.round(ball.y * 10) / 10 },
      phase: play.phase, clock: Math.round(M.clock * 100) / 100 };
  };
  M.qaV96DTune = function (o) {
    if (o) { for (var k in o) { if (o.hasOwnProperty(k) && V96D.hasOwnProperty(k)) { V96D[k] = o[k]; } } }
    return { on: V96D.on, killFwd: V96D.killFwd, killOpen: V96D.killOpen, soloSureD: V96D.soloSureD,
      soloDriveD: V96D.soloDriveD, openShotD: V96D.openShotD, openShot: V96D.openShot,
      ownBackFrom: V96D.ownBackFrom, ownBackTo: V96D.ownBackTo };
  };
  /* v84 QA — 단독 찬스·정확도 A/B */
  M.qaV84 = function (on) { V84.on = !(on === 0 || on === false); return V84.on; };
  M.qaV84Tune = function (o) {
    if (o) { for (var k in o) { if (o.hasOwnProperty(k) && V84.hasOwnProperty(k)) { V84[k] = o[k]; } } }
    return { halfW: V84.halfW, boxAcc: V84.boxAcc, soloAcc: V84.soloAcc, accCap: V84.accCap,
      boxXgK: V84.boxXgK, soloShot: V84.soloShot, soloDist: V84.soloDist, soloLane: V84.soloLane };
  };
  /* 그물 변형장 값(월드) — QA: 출렁임이 실제로 선을 밀고 있는지 */
  M.qaNetWarp = function (x, y, z) { return Math.round(netDispAt(x, y, z) * 1000) / 1000; };
  /* ═════════ v86 — 팀컬러별 골킥 계측·재현 ═════════ */
  M.qaV86 = function (on) { V86.on = !(on === 0 || on === false); return V86.on; };
  M.qaV86Tune = function (o) {
    if (o) { for (var k in o) { if (o.hasOwnProperty(k) && V86.hasOwnProperty(k)) { V86[k] = o[k]; } } }
    return { buildScore: V86.buildScore, longDrop: V86.longDrop, longSpeed: V86.longSpeed,
      longArriveZ: V86.longArriveZ, longMeetT: V86.longMeetT, airSkipZ: V86.airSkipZ };
  };
  /* 지금 양 팀의 골킥 팀컬러(점수·이유·짧은지 긴지) */
  M.v86 = function () {
    return {
      on: V86.on,
      home: goalKickProfile('home'),
      away: goalKickProfile('away'),
      count: { total: v86t.n, long: v86t.longN, short: v86t.shortN, escape: v86t.escape, main: v86t.mainN, mix: v86t.mixN },
      last: v86t.last, dbg: v86t.dbg || null
    };
  };
  /* 골킥 재현 — 지정한 팀의 골킥 세트피스를 즉시 연다(하네스 전용).
     이후 M.qaStep(프레임)으로 진행하며 M.qaTrace 로 궤적을 읽는다. */
  M.qaGoalKick = function (side) {
    if (!M.running || M.phase === 'ended') { return null; }
    side = (side === 'away') ? 'away' : 'home';
    halftimeDone = true; addedDecided.first = true; addedDecided.second = true;
    simTime = 60 * PER_MIN; M.clock = 60;
    play.phase = 'play'; M.phase = 'play';
    ball.carrier = null; ball.kind = 'idle'; ball.vx = 0; ball.vy = 0; ball.shot = null;
    ball.z = 0; ball.vz = 0; ball.v86gk = false;
    doGoalKick(side);
    var prof = goalKickProfile(side);
    return { side: side, build: prof.build, score: prof.score, why: prof.why, style: prof.style,
      t: play.setpiece ? Math.round(play.setpiece.t * 10) / 10 : 0,
      ball: { x: Math.round(ball.x * 10) / 10, y: Math.round(ball.y * 10) / 10 } };
  };
  /* 골인 재현: 골라인을 향해 공을 쏘고 즉시 goal() — 화면 연출·물리 확인용 */
  M.qaGoalEntry = function (side, x, h, spd) {
    if (!M.running) { return null; }
    side = side === 'away' ? 'away' : 'home';
    var gy = attackGoalY(side), dir = goalDir(side), i, p = null;
    for (i = 0; i < players.length; i++) {
      if (players[i].side === side && !players[i].off && !isGK(players[i])) { p = players[i]; break; }
    }
    if (!p) { return null; }
    var ax = (typeof x === 'number') ? x : 50;
    var hh = (typeof h === 'number') ? h : 1.0;
    var ss = (typeof spd === 'number') ? spd : 30;
    v62t.wcutCool = 0; v62t.suppress = 0;
    kick = null;                                   /* QA — 킥오프 세리머니 대기 해제 */
    play.setpiece = null;
    play.phase = 'play'; M.phase = 'play';
    ball.carrier = null;
    ball.x = ax; ball.y = gy - dir * 0.5; ball.z = hh;
    ball.vx = 0; ball.vy = dir * ss; ball.vz = 0; ball.gz = 0;
    ball.kind = 'shot'; ball.shot = null; ball.aim = null; ball.trail = [];
    ball.entryH = hh;
    goal(p, side);
    return { scorer: p.name, x: ball.x, y: Math.round(ball.y * 100) / 100, z: ball.z, v: Math.round(Math.hypot(ball.vx, ball.vy)) };
  };
  M.qaGoal = function (side, fin) {
    if (!M.running) { return null; }
    kick = null;                                   /* QA — 킥오프 세리머니 대기 해제(득점이 곧바로 먹히게) */
    var i, p = null, sd = side === 'away' ? 'away' : 'home';
    for (i = 0; i < players.length; i++) {
      if (players[i].side === sd && !players[i].off && !isGK(players[i])) { p = players[i]; break; }
    }
    if (!p) { return null; }
    v62t.wcutCool = 0;
    v62t.shot = { fin: (fin === 'header' ? 'header' : null), xg: 0.42, pk: false, late: fin === 'late' };
    if (fin === 'late') { simTime = Math.max(simTime, 86 * PER_MIN); M.clock = Math.max(M.clock, 86); }
    v62t.suppress = 0;
    goal(p, p.side);
    return { scorer: p.name, kind: (v62t.wcutLast || {}).kind, wcut: v62t.wcut, visible: wcutVisible() };
  };
  M.qaHeadClash = function () {
    var a = null, b = null, i, p;
    for (i = 0; i < players.length; i++) {
      p = players[i];
      if (p.off) { continue; }
      if (!a && p.side === 'home' && !isGK(p)) { a = p; }
      if (!b && p.side === 'away' && !isGK(p)) { b = p; }
    }
    if (!a || !b) { return null; }
    b.x = a.x + 1.6; b.y = a.y - 1.2;
    var l0 = a.v62lift ? 1 : 0;
    v62HeadClash(a, b, 1.15);
    return { a: a.name, b: b.name, lift: !!a.v62lift, was: l0, count: v62t.head, shake: Math.round(shake.t * 100) / 100 };
  };

  /* v63 — 시점 설정은 스크립트 로드 시점에 읽는다. 경기 HUD(사선/기본 버튼)가
     경기 시작(M.start) 전에 그려지므로, 여기서 한 번 반영해야 첫 렌더부터 라벨이 맞다. */
  isoLoadPref();

  /* ═════════════════ v92 — 승부처 페널티킥(PK) 직접 차기 ═════════════════
     호진님: "패널만" (직전 제안 '승부처 프리킥 · 페널티킥 직접 차기' 중 PK만).
     ① 우리 팀 PK 찬스(정규 경기) — 피치 위가 'PK 직접 차기' 무대로 바뀐다.
        골대와 골키퍼가 정면으로 보이고, 공에서 골문 쪽으로 손가락(마우스) 드래그로
        방향·높이·파워를 직접 긋는다. 점선 예보 궤적 + 파워 게이지, 골대 안을 탭해도 찬다.
        10초 카운트다운 · [자동 슛] · 자동(관전) 모드면 종전처럼 자동 처리.
     ② 슛은 엔진의 진짜 슛으로 이어진다 — 공 궤적(골라인 통과 높이)·키퍼 다이빙·골대/선방
        판정이 모두 엔진 것이고, 득점하면 v91 GOAL!! 연출이 그대로 터진다. 스코어·득점자·
        어시스트·xG·슈팅 로그·결과서까지 엔진 데이터 그대로.
     ③ 승부차기(FA컵·대륙 챔피언스·클럽 월드컵 무승부) — 우리 키커 5명 순서를 직접 차고
        상대 키커는 자동. 승부차기 스코어는 종전과 같은 [우리, 상대] 형식으로 돌려준다. */
  var PK = {
    on: false, mode: '', host: null, cv: null, ctx: null, dpr: 1, w: 0, h: 0,
    side: 'home', taker: null, gk: null, kickIdx: 0,
    aim: { x: 0.52, y: 0.36 }, power: 0.74, aiming: false, drag: null,
    time: 10, t0: 10, phase: 'aim', clock: 0, last: 0, raf: 0,
    sp: null, plan: null, so: null, oppT: 0, res: '', resT: 0, resKind: '',
    shot: null, qaAuto: false, lastOut: null,
    tally: { n: 0, goal: 0, save: 0, miss: 0 }
  };
  var PK_TIME = 10;                 /* 카운트다운(초) — 방치해도 멈추지 않는다 */
  PK.fast = 1;                      /* QA — 승부차기 연출 배속 */
  var PK_SPREAD_K = 1.0;            /* QA — 조준 오차 배율 */

  function pkRand() { return (Math.random() + Math.random() + Math.random() - 1.5) / 1.5; }
  function pkSkillOf(p) {
    var v = (p && p.player && p.player.set && typeof p.player.set.pk === 'number') ? p.player.set.pk : 5;
    return clamp(v / 10, 0, 1);
  }
  function pkReadOf(gk) {
    if (!gk) { return 0; }
    var pb = pbOf(gk);
    return clamp(pb.gkPk || 0, 0, 0.5);
  }
  function pkBarH() { return V84.halfW * 2 * V84.hK; }

  /* 조준(gx −1..1 골문 안, 0..1 높이) + 파워 → 실제 슛 계획.
     조준 오차(파워·키커 발) → 골문 안/밖 · 골대 · 키퍼 다이빙 커버리지로 골/선방을 가른다.
     xG 는 같은 모델의 기대값이라 결과서·슈팅로그와 그대로 맞는다. */
  function pkShotPlan(gx, gy, power, taker, gk) {
    var q = pkSkillOf(taker), read = pkReadOf(gk);
    var spread = (0.085 + 0.15 * power) * (1.20 - 0.55 * q) * PK_SPREAD_K;
    var ax = clamp(gx + pkRand() * spread, -1.30, 1.30);
    var ay = clamp(gy + pkRand() * spread * 0.85, -0.05, 1.26);
    var inside = Math.abs(ax) <= 1.0 && ay <= 1.0 && ay >= 0.015;
    var nearX = Math.abs(Math.abs(ax) - 1.0) <= 0.045;
    var nearY = Math.abs(ay - 1.0) <= 0.045;
    var post = !inside && (nearX || nearY) && Math.abs(ax) <= 1.07 && ay <= 1.07;
    var saved = false, keepDir = ax >= 0 ? 1 : -1, keepRead = false, keepHigh = false, keepStay = false;
    var pStay = clamp(0.30 + read * 0.30, 0.28, 0.48);
    var pRead = clamp(0.46 + read * 0.55, 0.44, 0.74);
    var reachK = 0.42 * (1 - 0.20 * power) * (1 + read * 0.45);
    var coverSide = Math.abs(Math.abs(ax) - 0.52) <= reachK;
    if (inside) {
      keepStay = Math.random() < pStay;
      keepHigh = Math.random() < 0.55;
      var right = ax >= 0;
      keepRead = Math.random() < pRead;
      var diveDir = keepRead ? (right ? 1 : -1) : (right ? -1 : 1);
      var kx = keepStay ? 0 : diveDir * 0.52;
      var reach = keepStay ? 0.34 : reachK;
      var cover = Math.abs(ax - kx) <= reach;
      var vert = keepStay ? (ay <= 0.60) : (keepHigh ? ay <= 0.95 : ay <= 0.55);
      saved = cover && vert;
      keepDir = diveDir;
    }
    var xg;
    if (inside) {
      var pStaySave = (Math.abs(ax) <= 0.34 && ay <= 0.60) ? 1 : (ay <= 0.90 ? 0.22 : 0);
      var diveVo = coverSide ? (0.55 * (ay <= 0.95 ? 1 : 0) + 0.45 * (ay <= 0.55 ? 1 : 0)) : 0;
      var pSave = pStay * pStaySave + (1 - pStay) * pRead * diveVo;
      xg = clamp(1 - pSave, 0.04, 0.93);
    } else {
      xg = post ? 0.03 : 0.01;
    }
    var goal = inside && !saved;
    var dur = clamp(0.80 - 0.36 * power, 0.42, 0.86);
    var plan = {
      gx: Math.round(ax * 1000) / 1000, gy: Math.round(ay * 1000) / 1000,
      power: Math.round(power * 100) / 100, xg: Math.round(xg * 1000) / 1000,
      goal: goal, saved: saved, post: post, inside: inside, onTarget: inside,
      keepDir: keepDir, keepRead: keepRead, keepHigh: keepHigh, keepStay: keepStay,
      tx: 50 + ax * V84.halfW, h: clamp(ay, 0, 1.05) * pkBarH(), dur: dur
    };
    plan.say = goal ? '⚽ ' + (taker ? U.josa(short(taker.name), '이/가') : '키커가') + ' 골문 구석을 찔러 넣습니다!'
      : (saved ? '🧤 ' + (gk ? short(gk.name) : '골키퍼') + '가 방향을 읽고 쳐냅니다!'
        : (post ? '😱 골대를 강타합니다!' : '아쉽습니다 — 골문을 벗어납니다.'));
    return plan;
  }

  /* 상대 키커(자동) — 승부차기에서만 쓴다 */
  function pkOppPlan(rate) {
    var r = typeof rate === 'number' ? rate : 0.72;
    var scored = Math.random() < r, miss = !scored && Math.random() < 0.22;
    var gx = (Math.random() < 0.5 ? -1 : 1) * (0.35 + Math.random() * 0.52);
    var gy = 0.12 + Math.random() * 0.62;
    if (miss) { gx = (Math.random() < 0.5 ? -1 : 1) * (1.02 + Math.random() * 0.16); }
    else if (!scored) { gx = (Math.random() < 0.5 ? -1 : 1) * 0.30; gy = 0.25 + Math.random() * 0.3; }
    return {
      gx: Math.round(gx * 1000) / 1000, gy: Math.round(gy * 1000) / 1000, power: 0.7,
      goal: scored && !miss, saved: !scored && !miss, post: false, inside: !miss,
      onTarget: !miss, keepDir: gx >= 0 ? 1 : -1, keepHigh: gy > 0.55, keepStay: false,
      xg: Math.round((scored ? 0.76 : 0.3) * 100) / 100, dur: 0.5,
      ax: gx, ay: gy
    };
  }

  /* ── 무대(오버레이) ───────────────────────────────────────── */
  /* 무대는 body 에 fixed 로 띄우고 피치 사각형에 맞춘다.
     (피치 래퍼는 border-radius + overflow:hidden 클립 레이어라, 그 안의 캔버스는 일부
      브라우저에서 합성·래스터가 어긋나 무대가 잘리거나 비쳐 보일 수 있다) */
  function pkPitchRect() {
    var doc = global.document;
    if (!doc) { return null; }
    var w = doc.querySelector('#screen-match .pitch-wrap') || doc.querySelector('.pitch-wrap');
    if (!w) { return null; }
    var r = w.getBoundingClientRect();
    if (!r.width || !r.height) { return null; }
    return { x: Math.round(r.left), y: Math.round(r.top), w: Math.round(r.width), h: Math.round(r.height) };
  }
  function pkPlace() {
    if (!PK.host) { return null; }
    var r = pkPitchRect();
    if (!r) { return null; }
    PK.host.style.left = r.x + 'px';
    PK.host.style.top = r.y + 'px';
    PK.host.style.width = r.w + 'px';
    PK.host.style.height = r.h + 'px';
    return r;
  }
  function pkEls() {
    if (PK.host && PK.host.parentNode) { return PK.host; }
    var doc = global.document;
    if (!doc) { return null; }
    var rect0 = pkPitchRect();
    if (!rect0) { return null; }
    PK.host = doc.createElement('div');
    PK.host.className = 'm-pk';
    PK.host.innerHTML =
      '<canvas class="pk-cv"></canvas>' +
      '<div class="pk-hud">' +
      '<div class="pk-who"><b>페널티킥</b><span class="pk-who-sub"></span></div>' +
      '<div class="pk-time"><i></i><b>10.0</b></div>' +
      '<button type="button" class="pk-auto" data-pk="auto">자동 슛</button>' +
      '</div>' +
      '<div class="pk-so"></div>' +
      '<div class="pk-help">공에서 골문 쪽으로 <b>드래그</b> — 골대를 <b>탭</b>해도 됩니다</div>' +
      '<div class="pk-res"></div>';
    doc.body.appendChild(PK.host);
    pkPlace();
    PK.cv = PK.host.querySelector('.pk-cv');
    PK.ctx = PK.cv.getContext('2d');
    pkBind();
    return PK.host;
  }

  function pkLocal(e) {
    var r = PK.cv.getBoundingClientRect();
    return { x: clamp(e.clientX - r.left, 0, PK.w), y: clamp(e.clientY - r.top, 0, PK.h) };
  }
  function pkAimFromPx(px, py) {
    var G = pkGeom();
    var gx = (px - G.cx) / (G.innerW / 2);
    var gy = (G.gy - py) / G.innerH;
    PK.aim.x = clamp(gx, -1.35, 1.35);
    PK.aim.y = clamp(gy, -0.08, 1.30);
  }
  function pkBind() {
    var cv = PK.cv;
    if (!cv) { return; }
    var down = function (e) {
      if (!PK.on || PK.phase !== 'aim') { return; }
      if (e.cancelable) { e.preventDefault(); }
      var p = pkLocal(e);
      PK.drag = { x0: p.x, y0: p.y, moved: 0 };
      PK.aiming = true;
      PK.power = 0.10;
      pkAimFromPx(p.x, p.y);
      try { cv.setPointerCapture(e.pointerId); } catch (e0) { /* 구형 */ }
      pkDraw();
    };
    var move = function (e) {
      if (!PK.drag || !PK.on || PK.phase !== 'aim') { return; }
      if (e.cancelable) { e.preventDefault(); }
      var p = pkLocal(e);
      var d = Math.hypot(p.x - PK.drag.x0, p.y - PK.drag.y0);
      PK.drag.moved = Math.max(PK.drag.moved, d);
      PK.power = clamp(d / Math.max(90, Math.min(PK.w, PK.h) * 0.62), 0.12, 1);
      pkAimFromPx(p.x, p.y);
      pkDraw();
    };
    var up = function (e) {
      if (!PK.on || PK.phase !== 'aim') { PK.drag = null; PK.aiming = false; return; }
      var p = pkLocal(e);
      var tap = PK.drag && PK.drag.moved < 11;
      PK.drag = null; PK.aiming = false;
      if (tap) {
        var G = pkGeom();
        var inGoal = Math.abs(p.x - G.cx) <= G.innerW / 2 + 6 && p.y <= G.gy + 2 && p.y >= G.barY - 8;
        if (!inGoal) { PK.power = 0.74; pkDraw(); return; }
        pkAimFromPx(p.x, p.y);
        PK.power = 0.78;
      }
      pkFire(PK.aim.x, PK.aim.y, PK.power);
    };
    if (global.PointerEvent) {
      cv.addEventListener('pointerdown', down);
      cv.addEventListener('pointermove', move);
      cv.addEventListener('pointerup', up);
      cv.addEventListener('pointercancel', function () { PK.drag = null; PK.aiming = false; });
    } else {
      cv.addEventListener('touchstart', function (e) { down(e.touches[0]); }, { passive: false });
      cv.addEventListener('touchmove', function (e) { move(e.touches[0]); }, { passive: false });
      cv.addEventListener('touchend', function (e) { up(e.changedTouches[0] || e.touches[0]); });
      cv.addEventListener('mousedown', down);
      cv.addEventListener('mousemove', move);
      cv.addEventListener('mouseup', up);
    }
    var bt = PK.host.querySelector('.pk-auto');
    if (bt) {
      bt.addEventListener('click', function (e) {
        if (e && e.preventDefault) { e.preventDefault(); }
        pkAutoShot();
      });
    }
  }

  function pkGeom() {
    var w = PK.w, h = PK.h;
    var gw = Math.min(w * 0.70, h * 2.05);
    var gh = gw * 0.345;
    var lw = Math.max(4, gw * 0.017);
    var cx = w / 2;
    var gy = h * 0.655;
    var top = gy - gh;
    return { w: w, h: h, cx: cx, gw: gw, gh: gh, lw: lw, gy: gy, barY: top,
      innerW: gw - lw * 2, innerH: gh - lw };
  }
  function pkPt(gx, gy, G) {
    return { x: G.cx + gx * (G.innerW / 2), y: G.gy - gy * G.innerH };
  }
  function pkBallPt(G) { return { x: G.cx, y: G.h * 0.875 }; }

  function pkOpen(mode) {
    var doc = global.document;
    if (!doc) { return false; }
    var el = pkEls();
    if (!el) { return false; }
    PK.mode = mode;
    PK.on = true;
    PK.phase = 'aim';
    PK.drag = null; PK.aiming = false;
    PK.time = PK_TIME; PK.t0 = PK_TIME;
    PK.clock = 0; PK.last = 0; PK.res = ''; PK.resT = 0; PK.shot = null;
    el.classList.add('on');
    pkResize();
    /* 레이아웃이 늦게 잡히는 경우(첫 프레임) 한 번 더 맞춘다 */
    global.setTimeout(function () { if (PK.on) { pkResize(); pkDraw(); } }, 60);
    pkHud();
    pkDraw();
    if (PK.raf) { cancelAnimationFrame(PK.raf); }
    PK.raf = global.requestAnimationFrame(pkLoop);
    return true;
  }
  function pkClose(quiet) {
    PK.on = false; PK.phase = ''; PK.aiming = false; PK.drag = null; PK.shot = null;
    if (PK.raf) { cancelAnimationFrame(PK.raf); PK.raf = 0; }
    if (PK.host && PK.host.parentNode) { PK.host.parentNode.removeChild(PK.host); }
    PK.host = null; PK.cv = null; PK.ctx = null;
    PK.sp = null;
  }
  function pkResize() {
    if (!PK.cv || !PK.host) { return; }
    pkPlace();
    var r = PK.host.getBoundingClientRect();
    PK.w = Math.max(120, Math.round(r.width));
    PK.h = Math.max(90, Math.round(r.height));
    PK.dpr = clamp(global.devicePixelRatio || 1, 1, 2.5);
    PK.cv.width = Math.round(PK.w * PK.dpr);
    PK.cv.height = Math.round(PK.h * PK.dpr);
    PK.cv.style.width = PK.w + 'px';
    PK.cv.style.height = PK.h + 'px';
    if (PK.ctx) { PK.ctx.setTransform(PK.dpr, 0, 0, PK.dpr, 0, 0); }
  }

  function pkHud() {
    if (!PK.host) { return; }
    var who = PK.host.querySelector('.pk-who');
    var sub = PK.host.querySelector('.pk-who-sub');
    var tb = PK.host.querySelector('.pk-time b');
    var so = PK.host.querySelector('.pk-so');
    var help = PK.host.querySelector('.pk-help');
    var res = PK.host.querySelector('.pk-res');
    var bt = PK.host.querySelector('.pk-auto');
    var soOn = PK.mode === 'so' && PK.so;
    if (who) { who.style.display = soOn ? 'none' : ''; }
    if (sub && !soOn) {
      sub.textContent = (PK.taker ? short(PK.taker.name) : '키커') + ' vs ' + (PK.gk ? short(PK.gk.name) : '골키퍼');
    }
    if (tb) { tb.textContent = PK.phase === 'aim' ? PK.time.toFixed(1) : (PK.phase === 'opp' ? '상대' : '—'); }
    var clock = PK.host.querySelector('.pk-time');
    if (clock) { clock.classList.toggle('off', PK.phase !== 'aim'); }
    if (bt) { bt.style.display = PK.phase === 'aim' ? '' : 'none'; }
    if (help) {
      help.style.display = PK.phase === 'aim' ? '' : 'none';
      var kickNo = soOn ? (PK.so.round + 1) : 0;
      help.innerHTML = soOn
        ? '<b>' + kickNo + '번째 키커' + (PK.taker ? ' · ' + esc_(PK.taker.name) : '') + '</b> — 드래그로 코스를 그어 차세요 · 탭도 됩니다 · ' + PK_TIME + '초'
        : '골문 쪽으로 <b>드래그</b> — 골대를 <b>탭</b>해도 됩니다 · ' + PK_TIME + '초';
    }
    if (so) {
      if (soOn) {
        var html = '<div class="pk-so-top"><b>승부차기</b><span>' + esc_(PK.so.ourShort) +
          ' <b class="o">' + PK.so.ours + '</b> : <b class="t">' + PK.so.theirs + '</b> ' + esc_(PK.so.oppShort) + '</span></div>' +
          '<div class="pk-so-rows"><div><i class="who">' + esc_(PK.so.ourShort) + '</i>' + pkSoDots(PK.so.oKicks, 5) + '</div>' +
          '<div><i class="who away">' + esc_(PK.so.oppShort) + '</i>' + pkSoDots(PK.so.tKicks, 5) + '</div></div>';
        if (PK.so.sudden) { html += '<div class="pk-so-sud">서든데스</div>'; }
        so.innerHTML = html;
        so.classList.add('on');
      } else {
        so.innerHTML = ''; so.classList.remove('on');
      }
    }
    if (res) {
      res.textContent = PK.res || '';
      res.className = 'pk-res' + (PK.resKind ? ' ' + PK.resKind : '') + (PK.res ? ' on' : '');
    }
  }
  function pkSoDots(arr, n) {
    var out = '', i;
    for (i = 0; i < Math.max(n, arr.length); i++) {
      var v = arr[i];
      out += '<u class="' + (v === 1 ? 'hit' : (v === 0 ? 'miss' : 'wait')) + '">' +
        (v === 1 ? '●' : (v === 0 ? '✕' : '·')) + '</u>';
    }
    return out;
  }
  function esc_(s) {
    return String(s == null ? '' : s).replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;');
  }

  function pkLoop(t) {
    if (!PK.on) { return; }
    if (!PK.last) { PK.last = t; }
    var dt = Math.min(0.05, (t - PK.last) / 1000);
    PK.last = t;
    PK.clock += dt;
    pkTick(dt);
    pkDraw();
    PK.raf = global.requestAnimationFrame(pkLoop);
  }
  function pkTick(dt) {
    dt *= PK.fast || 1;
    if (PK.phase === 'aim') {
      PK.time -= dt;
      var tb = PK.host && PK.host.querySelector('.pk-time b');
      if (tb) { tb.textContent = Math.max(0, PK.time).toFixed(1); }
      if (PK.time <= 0) { pkAutoShot(); return; }
    } else if (PK.phase === 'shot') {
      if (!PK.shot) { return; }
      PK.shot.t += dt;
      if (PK.shot.t >= PK.shot.dur + 0.32 && !PK.shot.done) {
        PK.shot.done = true;
        PK.phase = 'res';
        PK.resT = 1.05;
        pkApplyResult();
      }
    } else if (PK.phase === 'res') {
      PK.resT -= dt;
      if (PK.resT <= 0) { pkSoNext(); }
    } else if (PK.phase === 'opp') {
      PK.oppT -= dt;
      if (PK.oppT <= 0) { pkOppKick(); }
    }
  }
  function pkApplyResult() {
    var p = PK.plan;
    if (!p) { return; }
    PK.res = p.goal ? '골!' : (p.saved ? '선방!' : (p.post ? '골대!' : '아웃!'));
    PK.resKind = p.goal ? 'goal' : (p.saved ? 'save' : 'miss');
    PK.tally.n += 1;
    if (p.goal) { PK.tally.goal += 1; } else if (p.saved) { PK.tally.save += 1; } else { PK.tally.miss += 1; }
    if (PK.so) {
      if (PK.so.turn === 'ours') { PK.so.oKicks.push(p.goal ? 1 : 0); if (p.goal) { PK.so.ours += 1; } }
      else { PK.so.tKicks.push(p.goal ? 1 : 0); if (p.goal) { PK.so.theirs += 1; } }
      pkHud();
    }
  }

  /* ── 슛 ───────────────────────────────────────────────── */
  function pkFire(gx, gy, power) {
    if (!PK.on || PK.phase !== 'aim') { return false; }
    var plan = pkShotPlan(gx, gy, power, PK.taker, PK.gk);
    PK.plan = plan;
    if (PK.mode === 'match') {
      /* 엔진의 진짜 슛으로 넘긴다 — 오버레이는 바로 닫고 공 궤적·키퍼 다이빙·골 연출은 엔진이 맡는다 */
      var sp = PK.sp;
      PK.lastOut = plan;
      pkClose();
      if (sp) { sp.pkPlan = plan; sp.t = 0.08; }
      return true;
    }
    /* 승부차기 — 이 무대에서 직접 애니메이션 */
    pkStartShot(plan);
    return true;
  }
  function pkStartShot(plan) {
    var G = pkGeom();
    PK.shot = {
      t: 0, dur: plan.dur || 0.5,
      from: pkBallPt(G), to: pkPt(plan.gx, plan.gy, G),
      plan: plan, done: false
    };
    PK.phase = 'shot';
    PK.res = ''; PK.resKind = '';
    pkHud();
  }
  function pkAutoShot() {
    if (!PK.on || PK.phase !== 'aim') { return false; }
    if (PK.mode === 'match') {
      var sp = PK.sp;
      sp.pkAuto = true; sp.t = 0.08;
      pkClose();
      return true;
    }
    /* 승부차기 [자동 슛] — 평범한 코스로 */
    var p = pkShotPlan((Math.random() < 0.5 ? -1 : 1) * 0.62, 0.22 + Math.random() * 0.4, 0.74, PK.taker, PK.gk);
    pkStartShot(p);
    return true;
  }

  /* ── 승부차기 ─────────────────────────────────────────── */
  function pkSoDecided(so) {
    var o = so.oKicks.length, t = so.tKicks.length;
    var remO = Math.max(0, 5 - o), remT = Math.max(0, 5 - t);
    if (o <= 5 && t <= 5) {
      if (so.ours > so.theirs + remT) { return true; }
      if (so.theirs > so.ours + remO) { return true; }
      if (o === 5 && t === 5 && o === t) { return so.ours !== so.theirs; }
    }
    if (o >= 5 && t >= 5 && o === t) { return so.ours !== so.theirs; }
    return false;
  }
  function pkSoTurn() {
    var so = PK.so;
    if (!so || so.done) { return; }
    if (pkSoDecided(so)) { pkSoFinish(); return; }
    so.sudden = so.round >= 5;
    PK.res = ''; PK.resKind = ''; PK.shot = null;
    if (so.turn === 'ours') {
      PK.phase = 'aim';
      PK.time = PK_TIME; PK.t0 = PK_TIME;
      var k = so.kickers[so.round % so.kickers.length] || { name: '키커', pk: 6 };
      PK.taker = { name: k.name, player: { set: { pk: k.pk } } };
      PK.gk = goalkeeper('away');
      PK.side = 'home';
      PK.aim = { x: (Math.random() < 0.5 ? -1 : 1) * 0.55, y: 0.34 };
      PK.power = 0.74;
      pkHud();
    } else {
      PK.phase = 'opp';
      PK.oppT = 1.0;
      PK.taker = { name: so.oppKicker || '상대 키커', player: { set: { pk: 6 } } };
      PK.gk = goalkeeper('home');
      PK.res = ''; PK.resKind = '';
      pkHud();
    }
  }
  function pkOppKick() {
    var so = PK.so;
    var plan = pkOppPlan(so.oppRate);
    PK.plan = plan;
    /* 상대 키커 이름 — 우리 수비수 중 하나를 돌려쓴다(연출용) */
    var nm = null, i;
    for (i = 0; i < players.length; i++) {
      if (players[i].side === 'away' && !isGK(players[i])) { nm = players[i].name; break; }
    }
    so.oppKicker = nm || '상대 키커';
    PK.taker = { name: so.oppKicker, player: { set: { pk: 6 } } };
    pkStartShot(plan);
  }
  function pkSoNext() {
    var so = PK.so;
    if (!so || so.done) { return; }
    if (pkSoDecided(so)) { pkSoFinish(); return; }
    if (so.turn === 'ours') { so.turn = 'theirs'; }
    else { so.turn = 'ours'; so.round += 1; }
    pkSoTurn();
  }
  function pkSoFinish() {
    var so = PK.so;
    if (!so || so.done) { return; }
    so.done = true;
    var out = {
      ours: so.ours, theirs: so.theirs, won: so.ours > so.theirs,
      kicks: so.oKicks.slice(), oppKicks: so.tKicks.slice(),
      rounds: Math.max(so.oKicks.length, so.tKicks.length),
      ourShort: so.ourShort, oppShort: so.oppShort
    };
    var cb = so.onDone;
    PK.res = out.won ? '승리!' : '패배…';
    PK.resKind = out.won ? 'goal' : 'miss';
    pkHud();
    pkDraw();
    pkClose();
    if (cb) { global.setTimeout(function () { cb(out); }, 60); }
  }

  /* ── 그리기 ───────────────────────────────────────────── */
  function pkDraw() {
    var g = PK.ctx;
    if (!g) { return; }
    /* 레이아웃이 늦게 잡히거나 화면이 회전해도 무대가 찌그러지지 않게 매 프레임 크기를 맞춘다 */
    if (PK.host) {
      var pr0 = pkPitchRect();
      var hr = PK.host.getBoundingClientRect();
      if (!pr0 || Math.abs(hr.left - pr0.x) > 1 || Math.abs(hr.top - pr0.y) > 1 ||
          Math.abs(hr.width - pr0.w) > 1 || Math.abs(hr.height - pr0.h) > 1) {
        pkPlace(); pkResize(); g = PK.ctx;
      } else if (Math.abs(hr.width - PK.w) > 1 || Math.abs(hr.height - PK.h) > 1) {
        pkResize(); g = PK.ctx;
      }
    }
    var G = pkGeom(), w = G.w, h = G.h;
    /* 하늘 · 관중석 */
    var sky = g.createLinearGradient(0, 0, 0, G.barY);
    sky.addColorStop(0, '#04120e'); sky.addColorStop(0.6, '#082219'); sky.addColorStop(1, '#0d352a');
    g.fillStyle = sky; g.fillRect(0, 0, w, G.barY + 2);
    var lx = [w * 0.16, w * 0.84], li;
    for (li = 0; li < 2; li++) {
      var lg = g.createRadialGradient(lx[li], G.barY - h * 0.20, 2, lx[li], G.barY - h * 0.20, h * 0.34);
      lg.addColorStop(0, 'rgba(255,246,205,.30)'); lg.addColorStop(0.45, 'rgba(200,241,105,.10)');
      lg.addColorStop(1, 'rgba(200,241,105,0)');
      g.fillStyle = lg; g.fillRect(0, 0, w, G.barY);
      g.fillStyle = 'rgba(10,26,22,.9)'; g.fillRect(lx[li] - w * 0.02, G.barY - h * 0.30, w * 0.04, h * 0.06);
      g.fillStyle = 'rgba(255,247,210,.85)'; g.fillRect(lx[li] - w * 0.035, G.barY - h * 0.245, w * 0.07, h * 0.018);
    }
    /* 관중 */
    var crowdY = G.barY - h * 0.10;
    g.fillStyle = '#0a1c18'; g.fillRect(0, crowdY, w, G.barY - crowdY);
    var ci, cj;
    for (ci = 0; ci < 46; ci++) {
      var cxp = (ci * 37) % Math.round(w), cyp = crowdY + ((ci * 53) % Math.max(6, Math.round(G.barY - crowdY - 4)));
      g.fillStyle = ['rgba(200,241,105,.20)', 'rgba(159,216,255,.16)', 'rgba(255,217,138,.18)', 'rgba(233,244,221,.12)'][ci % 4];
      g.fillRect(cxp, cyp, 3, 3);
    }
    /* 잔디 */
    var gr = g.createLinearGradient(0, G.barY, 0, h);
    gr.addColorStop(0, '#2f7f3f'); gr.addColorStop(0.45, '#27703a'); gr.addColorStop(1, '#155029');
    g.fillStyle = gr; g.fillRect(0, G.barY, w, h - G.barY);
    var si;
    for (si = 0; si < 6; si++) {
      if (si % 2) { continue; }
      var y0 = G.barY + (h - G.barY) * (si / 6), y1 = G.barY + (h - G.barY) * ((si + 1) / 6);
      g.fillStyle = 'rgba(255,255,255,.045)';
      g.beginPath(); g.moveTo(0, y0); g.lineTo(w, y0); g.lineTo(w, y1); g.lineTo(0, y1); g.closePath(); g.fill();
    }
    /* 골라인 · 페널티 스폿 */
    g.strokeStyle = 'rgba(255,255,255,.55)'; g.lineWidth = 2;
    g.beginPath(); g.moveTo(0, G.gy + 1); g.lineTo(w, G.gy + 1); g.stroke();
    var bp = pkBallPt(G);
    g.strokeStyle = 'rgba(255,255,255,.30)'; g.lineWidth = 1.5;
    g.beginPath(); g.arc(bp.x, bp.y + 6, Math.max(7, h * 0.028), 0, Math.PI * 2); g.stroke();
    pkDrawGoal(g, G);
    pkDrawKeeper(g, G);
    pkDrawBall(g, G, bp);
    if (PK.phase === 'aim') { pkDrawPreview(g, G, bp); }
    pkDrawGauge(g, G);
  }

  function pkDrawGoal(g, G) {
    var lw = G.lw, x0 = G.cx - G.gw / 2, x1 = G.cx + G.gw / 2, top = G.barY, bot = G.gy;
    var inX0 = x0 + lw, inX1 = x1 - lw, inTop = top + lw, inBot = bot - lw * 0.4;
    var bw = inX1 - inX0, bh = inBot - inTop;
    /* 골문 안 — 뒤로 갈수록 어두운 패널 */
    var ins = g.createLinearGradient(0, inTop, 0, inBot);
    ins.addColorStop(0, 'rgba(8,26,20,.86)'); ins.addColorStop(0.55, 'rgba(5,20,15,.92)'); ins.addColorStop(1, 'rgba(3,14,11,.96)');
    g.fillStyle = ins; g.fillRect(inX0, inTop, bw, bh);
    /* 뒤판(원근) */
    var bx0 = inX0 + bw * 0.115, bx1 = inX1 - bw * 0.115;
    var by0 = inTop + bh * 0.17, by1 = inBot - bh * 0.02;
    /* 옆 그물 */
    g.fillStyle = 'rgba(200,230,215,.045)';
    g.beginPath(); g.moveTo(inX0, inTop); g.lineTo(inX0, inBot); g.lineTo(bx0, by1); g.lineTo(bx0, by0); g.closePath(); g.fill();
    g.beginPath(); g.moveTo(inX1, inTop); g.lineTo(inX1, inBot); g.lineTo(bx1, by1); g.lineTo(bx1, by0); g.closePath(); g.fill();
    /* 윗 그물 */
    g.beginPath(); g.moveTo(inX0, inTop); g.lineTo(inX1, inTop); g.lineTo(bx1, by0); g.lineTo(bx0, by0); g.closePath(); g.fill();
    var rip = 0;
    if (PK.shot && PK.shot.plan && PK.shot.plan.goal) {
      rip = clamp((PK.shot.t - PK.shot.dur * 0.9) / 0.55, 0, 1);
      rip *= Math.sin(PK.clock * 17) * 0.5 + 0.5;
    }
    /* 옆 그물 결 */
    g.strokeStyle = 'rgba(226,248,236,.16)'; g.lineWidth = 1;
    var qi;
    for (qi = 1; qi < 5; qi++) {
      var qv = qi / 5;
      g.beginPath();
      g.moveTo(inX0, inTop + bh * qv * 0.92);
      g.lineTo(bx0, by0 + (by1 - by0) * qv);
      g.stroke();
      g.beginPath();
      g.moveTo(inX1, inTop + bh * qv * 0.92);
      g.lineTo(bx1, by0 + (by1 - by0) * qv);
      g.stroke();
    }
    /* 뒤 그물 — 세로(처짐) · 가로 */
    g.strokeStyle = 'rgba(226,248,236,' + (0.30 + rip * 0.30) + ')';
    var nv = 14, u, amp;
    for (qi = 0; qi <= nv; qi++) {
      u = qi / nv;
      amp = rip * 9 * Math.sin(u * Math.PI) * (Math.sin(PK.clock * 15 + u * 7) * 0.5 + 0.5);
      g.beginPath();
      g.moveTo(bx0 + (bx1 - bx0) * u, by0);
      g.quadraticCurveTo(bx0 + (bx1 - bx0) * u, (by0 + by1) / 2 + amp, bx0 + (bx1 - bx0) * u, by1 + amp * 0.6);
      g.stroke();
    }
    var nh = 7;
    for (qi = 0; qi <= nh; qi++) {
      var v = qi / nh;
      g.beginPath(); g.moveTo(bx0, by0 + (by1 - by0) * v); g.lineTo(bx1, by0 + (by1 - by0) * v); g.stroke();
    }
    /* 기둥·크로스바 */
    var post = function (x, y, w2, h2) {
      var pg = g.createLinearGradient(x, y, x + w2, y + h2);
      pg.addColorStop(0, '#ffffff'); pg.addColorStop(0.55, '#eef6f2'); pg.addColorStop(1, '#c2d5cc');
      g.fillStyle = pg;
      g.beginPath(); g.roundRect ? g.roundRect(x, y, w2, h2, w2 * 0.42) : g.rect(x, y, w2, h2); g.fill();
    };
    post(x0, top, lw, bot - top);
    post(x1 - lw, top, lw, bot - top);
    post(x0 - lw * 0.10, top - lw * 0.62, G.gw + lw * 0.20, lw * 1.1);
    /* 그림자 */
    g.fillStyle = 'rgba(0,0,0,.22)';
    g.beginPath(); g.ellipse(G.cx, bot + 3, G.gw * 0.52, Math.max(3, G.h * 0.012), 0, 0, Math.PI * 2); g.fill();
  }

  function pkDrawKeeper(g, G) {
    var sway = Math.sin(PK.clock * 1.5) * 0.035;
    var kx = G.cx + sway * (G.innerW / 2);
    var ky = G.gy - G.innerH * 0.055;
    var dive = 0, lift = 0;
    if (PK.shot) {
      var pr = Math.min(1, PK.shot.t / 0.34);
      dive = (PK.shot.plan.keepDir || 1) * (PK.shot.plan.keepStay ? 0.12 : 0.62) * pr;
      lift = (PK.shot.plan.keepHigh ? 0.55 : 0.16) * pr;
    }
    var px = G.cx + dive * (G.innerW / 2);
    var py = ky - lift * G.innerH;
    var s = Math.max(0.7, G.innerH / 96);
    var ak = cfg && cfg.awayKit;
    var body = (ak && ak.shirt) ? ak.shirt : (typeof ak === 'string' ? ak : '#ff4b4b');
    var trim = (ak && ak.trim) ? ak.trim : '#ffffff';
    g.save();
    g.translate(px, py);
    g.rotate(dive * (PK.shot ? 0.5 : 0.05));
    /* 그림자 */
    g.fillStyle = 'rgba(0,0,0,.28)';
    g.beginPath(); g.ellipse(0, 4, 20 * s, 6 * s, 0, 0, Math.PI * 2); g.fill();
    /* 다리 */
    g.strokeStyle = '#22303a'; g.lineWidth = 5 * s; g.lineCap = 'round';
    g.beginPath(); g.moveTo(-5 * s, -14 * s); g.lineTo(-8 * s, -1 * s); g.stroke();
    g.beginPath(); g.moveTo(5 * s, -14 * s); g.lineTo(8 * s, -1 * s); g.stroke();
    /* 몸통 */
    g.fillStyle = body;
    g.beginPath(); g.roundRect ? g.roundRect(-13 * s, -42 * s, 26 * s, 30 * s, 8 * s) : g.rect(-13 * s, -42 * s, 26 * s, 30 * s); g.fill();
    g.fillStyle = trim; g.globalAlpha = 0.85;
    g.fillRect(-13 * s, -30 * s, 26 * s, 3 * s);
    g.globalAlpha = 1;
    /* 팔(장갑) — 다이빙 방향으로 뻗는다 */
    var armL = dive !== 0 ? (dive > 0 ? 0.15 : 1.0) : 0.55 + sway * 6;
    g.strokeStyle = body; g.lineWidth = 6 * s;
    g.beginPath(); g.moveTo(-12 * s, -38 * s); g.lineTo(-(16 + 10 * (1 - Math.abs(dive))) * s - 6 * s * (dive < 0 ? 1 : 0), (-30 + 12 * lift / 0.55) * s); g.stroke();
    g.beginPath(); g.moveTo(12 * s, -38 * s); g.lineTo((16 + 10 * (1 - Math.abs(dive))) * s + 6 * s * (dive > 0 ? 1 : 0), (-30 + 12 * lift / 0.55) * s); g.stroke();
    g.fillStyle = '#f4fbe9';
    g.beginPath(); g.arc(-(20 + 14 * Math.abs(dive)) * s, (-28 + 12 * lift / 0.55) * s, 5 * s, 0, Math.PI * 2); g.fill();
    g.beginPath(); g.arc((20 + 14 * Math.abs(dive)) * s, (-28 + 12 * lift / 0.55) * s, 5 * s, 0, Math.PI * 2); g.fill();
    /* 머리 */
    g.fillStyle = '#e8b98d';
    g.beginPath(); g.arc(0, -50 * s, 9 * s, 0, Math.PI * 2); g.fill();
    g.fillStyle = '#22262b';
    g.beginPath(); g.arc(0, -54 * s, 9 * s, Math.PI, Math.PI * 2); g.fill();
    g.restore();
  }

  function pkDrawBall(g, G, bp) {
    var r = clamp(G.h * 0.045, 8, 16);
    var bx = bp.x, by = bp.y, sc = 1;
    if (PK.shot) {
      var t = clamp(PK.shot.t / PK.shot.dur, 0, 1.12);
      var u = Math.min(1, t);
      var fr = PK.shot.from, to = PK.shot.to;
      var arc = Math.sin(Math.PI * u) * G.innerH * (0.10 + 0.22 * (PK.shot.plan.gy || 0.3));
      bx = fr.x + (to.x - fr.x) * u;
      by = fr.y + (to.y - fr.y) * u - arc;
      sc = 1 - 0.55 * u;
      r *= sc;
    }
    g.fillStyle = 'rgba(0,0,0,.26)';
    g.beginPath(); g.ellipse(bx, by + r * 1.05, r * 0.95, r * 0.30, 0, 0, Math.PI * 2); g.fill();
    var bg = g.createRadialGradient(bx - r * 0.35, by - r * 0.4, r * 0.15, bx, by, r);
    bg.addColorStop(0, '#ffffff'); bg.addColorStop(0.65, '#f1f6f2'); bg.addColorStop(1, '#c9d6cc');
    g.fillStyle = bg;
    g.beginPath(); g.arc(bx, by, r, 0, Math.PI * 2); g.fill();
    g.fillStyle = '#1d2a24';
    g.beginPath(); g.arc(bx, by, r * 0.30, 0, Math.PI * 2); g.fill();
    var pi;
    for (pi = 0; pi < 5; pi++) {
      var a = (Math.PI * 2 / 5) * pi - 0.5;
      g.fillStyle = 'rgba(29,42,36,.85)';
      g.beginPath(); g.arc(bx + Math.cos(a) * r * 0.66, by + Math.sin(a) * r * 0.66, r * 0.16, 0, Math.PI * 2); g.fill();
    }
  }

  function pkDrawPreview(g, G, bp) {
    var pt = pkPt(PK.aim.x, PK.aim.y, G);
    var inside = Math.abs(PK.aim.x) <= 1 && PK.aim.y <= 1 && PK.aim.y >= 0;
    var edge = inside && (Math.abs(PK.aim.x) > 0.86 || PK.aim.y > 0.86);
    var col = !inside ? '#ff8c78' : (edge ? '#ffd98a' : '#c8f169');
    var cx = (bp.x + pt.x) / 2, cy = Math.min(bp.y, pt.y) - G.innerH * (0.10 + 0.22 * PK.power);
    g.save();
    g.setLineDash([4, 5]);
    g.strokeStyle = 'rgba(255,255,255,.42)'; g.lineWidth = 1.6;
    g.beginPath(); g.moveTo(bp.x, bp.y); g.quadraticCurveTo(cx, cy, pt.x, pt.y); g.stroke();
    g.setLineDash([]);
    /* 도착 링 */
    g.strokeStyle = col; g.lineWidth = 2.4;
    g.beginPath(); g.arc(pt.x, pt.y, Math.max(9, G.innerH * 0.055), 0, Math.PI * 2); g.stroke();
    g.strokeStyle = 'rgba(255,255,255,.65)'; g.lineWidth = 1;
    g.beginPath(); g.moveTo(pt.x - 4, pt.y); g.lineTo(pt.x + 4, pt.y); g.stroke();
    g.beginPath(); g.moveTo(pt.x, pt.y - 4); g.lineTo(pt.x, pt.y + 4); g.stroke();
    /* 파워 점 */
    var n = 6, i;
    for (i = 1; i <= n; i++) {
      var u = i / (n + 1);
      var x = (1 - u) * (1 - u) * bp.x + 2 * (1 - u) * u * cx + u * u * pt.x;
      var y = (1 - u) * (1 - u) * bp.y + 2 * (1 - u) * u * cy + u * u * pt.y;
      g.fillStyle = 'rgba(' + (inside ? '200,241,105' : '255,140,120') + ',' + (0.20 + 0.5 * u) + ')';
      g.beginPath(); g.arc(x, y, 2.2 + 1.2 * u, 0, Math.PI * 2); g.fill();
    }
    g.restore();
  }

  function pkDrawGauge(g, G) {
    var w = G.w, h = G.h;
    var gw2 = Math.max(8, w * 0.014), gh2 = h * 0.26;
    var x = Math.max(14, w - gw2 - Math.max(22, w * 0.035)), y = h * 0.62;
    g.save();
    g.fillStyle = 'rgba(6,22,18,.62)';
    g.beginPath(); g.roundRect ? g.roundRect(x - 2, y - 2, gw2 + 4, gh2 + 4, (gw2 + 4) / 2) : g.rect(x - 2, y - 2, gw2 + 4, gh2 + 4); g.fill();
    var p = clamp(PK.aiming ? PK.power : PK.power, 0, 1);
    var fh = gh2 * p;
    var pg = g.createLinearGradient(x, y + gh2, x, y);
    pg.addColorStop(0, '#c8f169'); pg.addColorStop(0.55, '#ffd166'); pg.addColorStop(1, '#ff6b57');
    g.fillStyle = pg;
    g.beginPath(); g.roundRect ? g.roundRect(x, y + gh2 - fh, gw2, fh, gw2 / 2) : g.rect(x, y + gh2 - fh, gw2, fh); g.fill();
    g.fillStyle = 'rgba(233,244,221,.85)';
    g.font = '700 ' + Math.max(7, Math.round(h * 0.026)) + 'px system-ui, sans-serif';
    g.textAlign = 'center';
    g.fillText('파워', x + gw2 / 2, y - 6);
    g.restore();
  }

  /* ── 엔진 연결 ─────────────────────────────────────────── */
  function pkInteractive(side) {
    return side === 'home' && !autoCards && !PK.qaAuto;
  }
  function pkBeginMatch(sp) {
    var side = sp.side;
    var taker = (sp.taker && !sp.taker.off) ? sp.taker : bestTaker(side, 'pk');
    var gk = goalkeeper(side === 'home' ? 'away' : 'home');
    PK.sp = sp;
    PK.side = side;
    PK.taker = taker;
    PK.gk = gk;
    PK.aim = { x: (Math.random() < 0.5 ? -1 : 1) * 0.58, y: 0.32 };
    PK.power = 0.74;
    if (!pkOpen('match')) {
      /* 무대를 못 만들면(문서 없음) 자동 처리로 넘긴다 */
      sp.pkAuto = true; sp.t = 0.08;
      PK.sp = null;
      return false;
    }
    setSit('pk', teamShort(side) + ' 페널티킥 — 직접 차기', true);
    say('⚽ 페널티킥 직접 차기 — 골문 쪽으로 드래그해 코스를 그으세요! (10초 안에)', 'tactic');
    return true;
  }

  /* QA · 검수 훅 */
  M.pkState = function () {
    return {
      on: PK.on, mode: PK.mode, phase: PK.phase, time: Math.round(PK.time * 10) / 10,
      aim: { x: Math.round(PK.aim.x * 100) / 100, y: Math.round(PK.aim.y * 100) / 100 },
      power: Math.round(PK.power * 100) / 100,
      taker: PK.taker ? PK.taker.name : null, gk: PK.gk ? PK.gk.name : null,
      plan: PK.plan ? { goal: PK.plan.goal, saved: PK.plan.saved, post: PK.plan.post,
        inside: PK.plan.inside, xg: PK.plan.xg, gx: PK.plan.gx, gy: PK.plan.gy,
        keepDir: PK.plan.keepDir, tx: (typeof PK.plan.tx === 'number' ? Math.round(PK.plan.tx * 100) / 100 : null) } : null,
      so: PK.so ? { ours: PK.so.ours, theirs: PK.so.theirs, round: PK.so.round, turn: PK.so.turn,
        oKicks: PK.so.oKicks.slice(), tKicks: PK.so.tKicks.slice(), done: !!PK.so.done } : null,
      tally: { n: PK.tally.n, goal: PK.tally.goal, save: PK.tally.save, miss: PK.tally.miss },
      last: PK.lastOut ? { goal: PK.lastOut.goal, saved: PK.lastOut.saved, xg: PK.lastOut.xg } : null,
      auto: !!autoCards, dom: !!PK.host
    };
  };
  /* 무대 좌표(검수 하네스가 화면 픽셀 → 골문 좌표를 계산할 때) */
  M.pkGeom = function () {
    var G = pkGeom();
    return { w: G.w, h: G.h, cx: G.cx, gy: G.gy, innerW: G.innerW, innerH: G.innerH,
      barY: G.barY, gw: G.gw, lw: G.lw, ball: pkBallPt(G) };
  };
  /* v92 — 계측: 직접/자동 · 골/선방/실패 · 엔진 스코어·슈팅·xG·득점자와의 일치 확인용 */
  M.v92 = function () {
    var gl = [], i;
    for (i = Math.max(0, goals.length - 6); i < goals.length; i++) {
      gl.push({ min: goals[i].min, side: goals[i].side, name: goals[i].name, assist: goals[i].assist || '' });
    }
    return {
      on: PK.on, mode: PK.mode, phase: PK.phase,
      tally: { auto: v92t.auto, direct: v92t.direct, goal: v92t.goal, save: v92t.save, miss: v92t.miss },
      last: v92t.last,
      score: [M.homeScore, M.awayScore],
      shots: { home: goalStats.homeShots, away: goalStats.awayShots },
      xg: [Math.round(safeXg(homeXg) * 1000) / 1000, Math.round(safeXg(awayXg) * 1000) / 1000],
      goals: gl,
      auto: !!autoCards, speed: M.speed,
      so: PK.so ? { ours: PK.so.ours, theirs: PK.so.theirs, round: PK.so.round, turn: PK.so.turn,
        oKicks: PK.so.oKicks.slice(), tKicks: PK.so.tKicks.slice(), done: !!PK.so.done } : null
    };
  };
  M.pkAim = function (gx, gy, power) {
    if (!PK.on || PK.phase !== 'aim') { return false; }
    PK.aim = { x: gx, y: gy };
    PK.power = typeof power === 'number' ? clamp(power, 0.1, 1) : 0.74;
    return pkFire(PK.aim.x, PK.aim.y, PK.power);
  };
  M.pkAuto = function () { return pkAutoShot(); };
  M.pkClose = function () { pkClose(true); };
  M.pkQaAuto = function (on) { PK.qaAuto = !!on; return PK.qaAuto; };
  M.pkSpread = function (k) { if (typeof k === 'number') { PK_SPREAD_K = k; } return PK_SPREAD_K; };
  M.pkFast = function (k) { PK.fast = (typeof k === 'number' && k > 0) ? k : 1; return PK.fast; };
  /* QA — 같은 조준·파워로 여러 번 뽑아 기대 득점률(밸런스)을 잰다 */
  M.pkSample = function (gx, gy, power, n) {
    var taker = { name: 'QA', player: { set: { pk: 6 } } };
    var gk = { name: 'QAGK', player: { set: {}, stats: { def: 50 } }, pbv: { gkPk: 0.15 } };
    var k = 0, goal = 0, save2 = 0, miss2 = 0, xsum = 0, i;
    for (i = 0; i < (n || 200); i++) {
      var pl = pkShotPlan(gx, gy, power, taker, gk);
      xsum += pl.xg;
      if (pl.goal) { goal++; } else if (pl.saved) { save2++; } else { miss2++; }
    }
    return { n: n || 200, goal: goal, save: save2, miss: miss2,
      rate: Math.round(goal / (n || 200) * 1000) / 1000, xg: Math.round(xsum / (n || 200) * 1000) / 1000 };
  };

  /* 승부차기 — game.js 가 무승부 결산 전에 부른다. 우리 키커는 직접, 상대는 자동. */
  M.pkShootout = function (opts) {
    opts = opts || {};
    if (!M.running && !(global.document && global.document.getElementById('m-pitch'))) {
      /* 무대가 없으면 즉시 자동 결산값을 돌려준다 */
      var pa = 0, pb = 0;
      var rate = typeof opts.oppRate === 'number' ? opts.oppRate : 0.72;
      var sk = 0, i;
      var ks = opts.kickers || [];
      for (i = 0; i < ks.length; i++) { sk += clamp(0.62 + (ks[i].pk || 5) * 0.022, 0.55, 0.86); }
      var mine = ks.length ? sk / ks.length : 0.72;
      for (i = 0; i < 5; i++) { if (chance(mine)) { pa++; } if (chance(rate)) { pb++; } }
      while (pa === pb) { if (chance(mine)) { pa++; } if (chance(rate)) { pb++; } }
      if (opts.onDone) { opts.onDone({ ours: pa, theirs: pb, won: pa > pb, auto: true }); }
      return false;
    }
    PK.so = {
      kickers: (opts.kickers && opts.kickers.length) ? opts.kickers : [{ name: '키커', pk: 6 }],
      ourShort: opts.ourShort || (cfg ? cfg.homeShort : '우리'),
      oppShort: opts.oppShort || (cfg ? cfg.awayShort : '상대'),
      oppRate: typeof opts.oppRate === 'number' ? opts.oppRate : 0.72,
      round: 0, ours: 0, theirs: 0, oKicks: [], tKicks: [],
      turn: 'ours', done: false, sudden: false, onDone: opts.onDone || null
    };
    PK.side = 'home';
    if (!pkOpen('so')) {
      PK.so = null;
      return false;
    }
    pkSoTurn();
    return true;
  };

  DS.Match = M;
  /* v97 QA — 구장 비율·피치 설비 실측.
     WORLD_H/WORLD_W = 1.54(실제 105m × 68m) · 박스 16.5m · 6야드 5.5m · 스팟 11m · 센터서클 9.15m(x=y) ·
     '전체' 뷰에서 구장 4모서리가 캔버스 안에 들어오는지(inside)를 한 번에 돌려준다. */
  M.v97Pitch = function () {
    var pts = [[0, 0], [WORLD_W, 0], [0, WORLD_H], [WORLD_W, WORLD_H]].map(function (p) {
      var s = scr(p[0], p[1]);
      return { x: Math.round(s.x * 10) / 10, y: Math.round(s.y * 10) / 10 };
    });
    var inside = pts.every(function (p) {
      return p.x >= -0.5 && p.x <= W + 0.5 && p.y >= -0.5 && p.y <= H + 0.5;
    });
    return {
      world: { w: WORLD_W, h: WORLD_H }, ratio: Math.round(WORLD_H / WORLD_W * 1000) / 1000,
      boxD: Math.round(ISO_PITCH.boxD * 100) / 100, sixD: Math.round(ISO_PITCH.sixD * 100) / 100,
      spotD: Math.round(ISO_PITCH.spotD * 100) / 100,
      circle: { rx: ISO_PITCH.circX, ry: ISO_PITCH.circY },
      midfield: Math.round((MID_Y - ISO_PITCH.boxD) * 100) / 100,
      canvas: { w: W, h: H }, corners: pts, inside: inside, iso: ISO.on,
      camMode: camMode, zoom: Math.round(cam.z * 1000) / 1000, k: Math.round(ISO.k * 1000) / 1000
    };
  };
  /* v96c QA — 킥오프 대형: 선수별 포메이션 기본 좌표(baseX/baseY)와 현재 좌표(x,y).
     "첫 시작시 내 포메이션대로 시작 안함" 검증용 — 슬롯 좌표와 실제 킥오프 자리를 나란히 본다. */
  M.qaShape = function () {
    var out = [], i, p;
    for (i = 0; i < players.length; i++) {
      p = players[i];
      if (!p) { continue; }
      out.push({
        side: p.side, pos: p.pos, role: p.role, name: p.name, off: !!p.off,
        bx: Math.round(p.baseX * 10) / 10, by: Math.round(p.baseY * 10) / 10,
        x: Math.round(p.x * 10) / 10, y: Math.round(p.y * 10) / 10
      });
    }
    return {
      formation: { home: formationOf('home'), away: formationOf('away') },
      phase: play ? play.phase : '', kick: !!kick, min: minute(), players: out
    };
  };
  /* v90 — 방어 코드 QA 훅(검수 하네스 전용) */
  M.qaSafeNum = safeNum;
  M.qaXg = safeXg;
  M.qaPoss = possPct;
  M.qaMinuteOf = matchMinuteOf;
  M.qaMatchSeconds = MATCH_SECONDS;

})(window);
