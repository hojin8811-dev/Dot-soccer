/* ============================================================
   v296 — v295 녹화 후속: 개인 능력치/평점 실측 반영 + 코너 수비 재설계
   - 녹화(39'~90', 3-0): 점유 32%·패스 41:94인데 슛 7:8·xG 1.1:1.1,
     평점 양규현 9.7 외 전원 6.4. 평점은 골+승리만 더하던 고정식이라 버그.
   - 개인 기록(패스/슛/태클/가로채기/걷어내기/선방/도움/키패스)을 선수별로
     쌓아 평점·결과서에 반영. 크로스(cro)·몸싸움(phy)·키·GK 공중볼/핸들링을
     능력치 번역에 추가해 코너 경합·GK 캐칭에 실제로 쓴다.
   - 코너 수비: 고정 존 슬롯 → 공격수 대인 마킹 배정(공중볼 순) + 니어/파
     포스트 + 박스 앞 + 짧은 코너 가드. 크로스 비행 중 마커·GK가 착지점으로
     붙고, 도착은 공중 경합(걷어내기/GK 캐칭·펀칭/헤더 슛/세컨드볼)으로 판정.
     기존엔 수비수가 대형으로 흩어지고 받은 선수가 자유롭게 슛했다
     (강제 코너 40회: 슛 1.4~1.6·골 30~37.5%/코너).
   - 전술: 상성 번역의 양쪽 동시 우세(4-4-2D +0.7 / 4-2-3-1W +0.85)를
     순상성으로 정규화, 게겐프레싱 카운터프레스+압박 시 판단 압박,
     스코어/시간 상태 전술(리드 팀 컴팩트·템포↓ / 추격 팀 라인·압박↑).
   - 오프사이드 반복(녹화 구간 7회): 라인 뒤 동료 패스 회피 강화+침투 목표
     라인 어깨로 후퇴.
   ============================================================
   v294 — v293 녹화 후속: 패스 차단/오프사이드/금카 반영 + 전용 BGM·효과음·임팩트
   - 측정(동등 42경기): 패스 성공 87.2%·가로채기 9.2·오프사이드 1.9/경기,
     홈 +8 OVR이어도 성공률 87.6%로 -8(87.7%)과 차이 없음 = 능력치 반영 약함.
   - 패스 선택: 막힌 레인/받는 선수 압박/오프사이드 위치를 패스 능력만큼 피한다.
   - 오프사이드는 도착 시점이 아니라 패스 순간 위치로 판정(실제 규칙).
   - 새 엔진이 경기 BGM 테마 전환을 안 타던 것 연결(match/bigmatch·클라이맥스·
     하프·로비 복귀·덕킹), 킥/패스/태클/가로채기/선방 효과음 강약,
     골 임팩트(흔들림·플래시·컨페티·관중 점프·그물 출렁임).
   ============================================================
   v293 — 실험장 이식 5단계: 밸런스 (그림 우선, 붕괴만 잡는다)
   측정(동등 OVR70 42경기): 득실합 4.19·xG합 5.44·유효슛률 83%·
   6골+ 24%·코너 2.26 — 슛 질/전환이 붕괴 수준이라 재보정.
   개수 목표에 맞추지 않는다: 슛 선택은 오히려 다양하게(먼 슛 포함),
   질·조준·GK 판정을 현실 쪽으로, 코너/미션은 조건 쪽으로 흡수.
   ============================================================
   v292 — 실험장 이식 4단계: 포메이션 전종 확장
   - 본 게임 14가족(정통 8+변칙 6) 전부 in/out/tr 대형 정의.
     신규: 3-4-2-1·4-2-2-2·3-2-4-1·4-1-3-2·5-2-2-1·3-3-1-3·4-2-4.
   - 변형(D/W/S/C)은 가족 대형+spec 구성+오프셋 규칙으로 생성.
   - 상성은 본 게임 8축(DS.matchupOf/muTraitsOf) 단일 원본을 엔진
     파라미터(c/w/p/f)로 번역 — 실험장 자체 상성표와 이중 계산 안 함.
   - 그림 우선, 세이브 필드 없음, qaLab(0)=구 엔진 롤백.
   ============================================================
   v290 — 실험장 이식 3단계: 세트피스·연출 완성
   - 세트피스 슬롯 사전 배정(프레임마다 슬롯 교체로 교차하던 것 제거),
     코너/FK/스로인/골킥/PK 자리잡기 게이트(키커·벽·박스·박스 밖 대기).
   - 미션(본 게임 풀 4종)·경고/퇴장 대형 재편·컷인/사운드/중계 연결
     (일상 필, 골/PK/퇴장만 크게 — 본 게임 표시 규칙 유지).
   - 비서 제보를 새 엔진 상태(상대 체력·스코어)로 생성해 전술 적용 연결.
   - 부상 시스템 없음(사용자 정정) — 설계 문서의 부상 항목은 구현하지 않는다.
   - 그림 우선, 세이브 필드 없음, qaLab(0)=구 엔진 롤백.
   ============================================================
   v295 — 제안 3개: 카드 미사용 힌트 / GK 배급 다양화 / GOAL 배너 축소
   v289 — 실험장 이식 2단계: 전술·개입 카드 27종 장면 번역 + 교체 연결
   (v288 코너/롱볼/GK 수정 유지, 병행 토글)
   - 카드/작전/터치라인/커스텀/철학/팀토크를 엔진 파라미터(CMD.p)로 번역:
     라인·압박 인원·폭·템포·침투·롱볼·마킹 등이 대형/행동으로 보인다.
   - 손패/모멘텀/사용 횟수/교체(벤치·능력치·얼굴·성향)는 본 게임 계약 그대로.
   - 그림 우선: 개수 맞추기·밸런스 조정 없음. 세이브 필드 없음.
   ============================================================
   v288 — v287 녹화 후속: 코너 수비 대형 좌표·키커 도착 게이트·롱볼 남발·
   슛 전환 붕괴 수정 (실험장 이식 0~1단계, 병행 토글)
   설계: workspace/projects/match-lab-transplant-design.md
   - 0 경계선: 새 엔진은 cfg 입력 / onHud·onHalftime·onEnd 출력으로만 본 게임과 만난다.
   - 1 인플레이 코어: 실험장 대형(in/out/tr)·압박·레인 패스·롱볼 궤적·접촉 반칙·
     사선 전체/줌·얼굴 토큰(기본 켜짐)을 본 게임 선수 데이터로 구동.
   - 토글: DS.Match.qaLab(0)=구 엔진(v286 그대로) / qaLab(1)=새 엔진(기본).
   - 그림 먼저: 밸런스 수치 조정 없음. 개입 카드·세트피스 완전 번역은 후단계.
   - 세이브 필드 없음.
   ============================================================ */
(function (global) {
  "use strict";
  var DS = global.DS = global.DS || {};
  var Old = DS.Match;
  if (!Old) { return; }
  var labOn = true;           /* 기본 새 엔진 — 그림 관문은 사용자 녹화 */
  var running = false, paused = false, halftimeFlag = false;
  var cfg = null, raf = 0, lastTs = 0, speedMul = 2, autoOn = false;
  var simAcc = 0; // v298 관전 누적기: 고정 dt 1/60 스텝만 실행, 잔여 이월 (스킵과 동일 궤적)
  var MATCH_SEC = 225;        /* 본 게임과 같은 225초 = 90분 표기 */
  var halfDone = false, ended = false, hudT = 0, skipMode = false;
  var cmds = [];              /* 명령 기록(카드/전술/교체) — 검증용 */
  var CMD = null;             /* v289 전술·카드 파라미터 상태 */
  var pres = null;            /* v290 연출(배너/중계/사운드 로그) */
  var missionLab = null;      /* v290 경기 미션 */
  var secLab = null;          /* v290 비서 제보 */

  /* ---- 실험장 코어 (match-lab/index.html 에서 이식, DOM UI 제거) ---- */
function mulberry32(a){return function(){a|=0;a=a+0x6D2B79F5|0;let t=Math.imul(a^a>>>15,1|a);t=t+Math.imul(t^t>>>7,61|t)^t;return((t^t>>>14)>>>0)/4294967296}}
let rng = mulberry32(7);
const R=(a,b)=>a+rng()*(b-a);
const clamp=(v,a,b)=>v<a?a:v>b?b:v;
const dist=(a,b)=>Math.hypot(a.x-b.x,a.y-b.y);
const lerp=(a,b,t)=>a+(b-a)*t;

// ---------- 포메이션 정의 ----------
// 각 선수: role, in(소유 시 [x,y]), out(비소유 시 [x,y]), trans(전환 시 [x,y])
// x: 자기 골 0 ~ 상대 골 100 / y: -50 왼쪽 ~ 50 오른쪽
const FORMATIONS = {
"4-3-3":[
 {r:"GK", in:[6,0],   out:[4,0],    tr:[5,0]},
 {r:"LB", in:[42,-38],out:[20,-24], tr:[28,-32]},
 {r:"CB", in:[24,-13],out:[14,-10], tr:[17,-12]},
 {r:"CB", in:[24,13], out:[14,10],  tr:[17,12]},
 {r:"RB", in:[42,38], out:[20,24],  tr:[28,32]},
 {r:"DM", in:[38,0],  out:[30,0],   tr:[33,0]},
 {r:"CM", in:[55,-16],out:[36,-13], tr:[44,-15]},
 {r:"CM", in:[55,16], out:[36,13],  tr:[44,15]},
 {r:"LW", in:[74,-40],out:[46,-30], tr:[62,-38]},
 {r:"ST", in:[82,0],  out:[52,0],   tr:[70,0]},
 {r:"RW", in:[74,40], out:[46,30],  tr:[62,38]},
],
"3-5-2":[
 {r:"GK", in:[6,0],   out:[4,0],    tr:[5,0]},
 {r:"CB", in:[26,-20],out:[15,-17], tr:[19,-19]},
 {r:"CB", in:[22,0],  out:[12,0],   tr:[15,0]},
 {r:"CB", in:[26,20], out:[15,17],  tr:[19,19]},
 {r:"LWB",in:[66,-42],out:[26,-33], tr:[48,-40]},
 {r:"DM", in:[42,-8], out:[32,-8],  tr:[36,-8]},
 {r:"CM", in:[56,6],  out:[38,5],   tr:[46,6]},
 {r:"CM", in:[52,-14],out:[36,-16], tr:[43,-15]},
 {r:"RWB",in:[66,42], out:[26,33],  tr:[48,40]},
 {r:"ST", in:[80,-13],out:[50,-10], tr:[68,-13]},
 {r:"ST", in:[84,12], out:[54,11],  tr:[72,12]},
],
"4-4-2":[
 {r:"GK", in:[6,0],   out:[4,0],    tr:[5,0]},
 {r:"LB", in:[34,-30],out:[19,-23], tr:[25,-28]},
 {r:"CB", in:[24,-11],out:[14,-9],  tr:[17,-10]},
 {r:"CB", in:[24,11], out:[14,9],   tr:[17,10]},
 {r:"RB", in:[34,30], out:[19,23],  tr:[25,28]},
 {r:"LM", in:[58,-38],out:[34,-27], tr:[46,-34]},
 {r:"CM", in:[48,-10],out:[31,-9],  tr:[39,-10]},
 {r:"CM", in:[48,10], out:[31,9],   tr:[39,10]},
 {r:"RM", in:[58,38], out:[34,27],  tr:[46,34]},
 {r:"ST", in:[78,-9], out:[48,-7],  tr:[65,-9]},
 {r:"ST", in:[84,9],  out:[52,8],   tr:[70,9]},
],
"4-2-3-1":[
 {r:"GK", in:[6,0],   out:[4,0],    tr:[5,0]},
 {r:"LB", in:[40,-36],out:[20,-24], tr:[27,-31]},
 {r:"CB", in:[24,-12],out:[14,-10], tr:[17,-11]},
 {r:"CB", in:[24,12], out:[14,10],  tr:[17,11]},
 {r:"RB", in:[40,36], out:[20,24],  tr:[27,31]},
 {r:"DM", in:[40,-11],out:[29,-10], tr:[34,-11]},
 {r:"DM", in:[40,11], out:[29,10],  tr:[34,11]},
 {r:"LW", in:[66,-38],out:[40,-28], tr:[54,-35]},
 {r:"AM", in:[62,0],  out:[38,0],   tr:[50,0]},
 {r:"RW", in:[66,38], out:[40,28],  tr:[54,35]},
 {r:"ST", in:[82,0],  out:[50,0],   tr:[68,0]},
],
"3-4-3":[
 {r:"GK", in:[6,0],   out:[4,0],    tr:[5,0]},
 {r:"CB", in:[26,-20],out:[15,-17], tr:[19,-19]},
 {r:"CB", in:[22,0],  out:[12,0],   tr:[15,0]},
 {r:"CB", in:[26,20], out:[15,17],  tr:[19,19]},
 {r:"LWB",in:[62,-42],out:[28,-33], tr:[46,-40]},
 {r:"CM", in:[50,-11],out:[34,-10], tr:[41,-11]},
 {r:"CM", in:[50,11], out:[34,10],  tr:[41,11]},
 {r:"RWB",in:[62,42], out:[28,33],  tr:[46,40]},
 {r:"LW", in:[76,-34],out:[48,-27], tr:[64,-33]},
 {r:"ST", in:[84,0],  out:[52,0],   tr:[70,0]},
 {r:"RW", in:[76,34], out:[48,27],  tr:[64,33]},
],
"5-3-2":[
 {r:"GK", in:[6,0],   out:[4,0],    tr:[5,0]},
 {r:"LWB",in:[48,-40],out:[22,-34], tr:[34,-39]},
 {r:"CB", in:[25,-19],out:[14,-16], tr:[18,-18]},
 {r:"CB", in:[21,0],  out:[11,0],   tr:[14,0]},
 {r:"CB", in:[25,19], out:[14,16],  tr:[18,18]},
 {r:"RWB",in:[48,40], out:[22,34],  tr:[34,39]},
 {r:"CM", in:[52,-15],out:[34,-14], tr:[42,-15]},
 {r:"DM", in:[44,0],  out:[30,0],   tr:[36,0]},
 {r:"CM", in:[52,15], out:[34,14],  tr:[42,15]},
 {r:"ST", in:[79,-11],out:[47,-9],  tr:[65,-11]},
 {r:"ST", in:[83,11], out:[51,10],  tr:[69,11]},
],
"4-1-4-1":[
 {r:"GK", in:[6,0],   out:[4,0],    tr:[5,0]},
 {r:"LB", in:[38,-35],out:[20,-24], tr:[26,-30]},
 {r:"CB", in:[24,-12],out:[14,-10], tr:[17,-11]},
 {r:"CB", in:[24,12], out:[14,10],  tr:[17,11]},
 {r:"RB", in:[38,35], out:[20,24],  tr:[26,30]},
 {r:"DM", in:[42,0],  out:[30,0],   tr:[35,0]},
 {r:"LM", in:[62,-38],out:[36,-28], tr:[49,-35]},
 {r:"CM", in:[58,-13],out:[36,-12], tr:[46,-13]},
 {r:"CM", in:[58,13], out:[36,12],  tr:[46,13]},
 {r:"RM", in:[62,38], out:[36,28],  tr:[49,35]},
 {r:"ST", in:[82,0],  out:[50,0],   tr:[68,0]},
],
"3-4-1-2":[
 {r:"GK", in:[6,0],   out:[4,0],    tr:[5,0]},
 {r:"CB", in:[26,-20],out:[15,-17], tr:[19,-19]},
 {r:"CB", in:[22,0],  out:[12,0],   tr:[15,0]},
 {r:"CB", in:[26,20], out:[15,17],  tr:[19,19]},
 {r:"LWB",in:[64,-42],out:[27,-33], tr:[47,-40]},
 {r:"CM", in:[50,-12],out:[34,-11], tr:[41,-12]},
 {r:"CM", in:[50,12], out:[34,11],  tr:[41,12]},
 {r:"RWB",in:[64,42], out:[27,33],  tr:[47,40]},
 {r:"AM", in:[66,0],  out:[42,0],   tr:[55,0]},
 {r:"ST", in:[80,-12],out:[50,-10], tr:[67,-12]},
 {r:"ST", in:[84,12], out:[54,11],  tr:[71,12]},
],
"3-4-2-1":[
 {r:"GK", in:[6,0],   out:[4,0],    tr:[5,0]},
 {r:"CB", in:[26,-20],out:[15,-17], tr:[19,-19]},
 {r:"CB", in:[22,0],  out:[12,0],   tr:[15,0]},
 {r:"CB", in:[26,20], out:[15,17],  tr:[19,19]},
 {r:"LWB",in:[68,-43],out:[27,-34], tr:[50,-41]},
 {r:"CM", in:[48,-11],out:[33,-10], tr:[40,-11]},
 {r:"CM", in:[48,11], out:[33,10],  tr:[40,11]},
 {r:"RWB",in:[68,43], out:[27,34],  tr:[50,41]},
 {r:"AM", in:[66,-17],out:[43,-15], tr:[56,-17]},
 {r:"AM", in:[66,17], out:[43,15],  tr:[56,17]},
 {r:"ST", in:[83,0],  out:[52,0],   tr:[70,0]},
],
"4-2-2-2":[
 {r:"GK", in:[6,0],   out:[4,0],    tr:[5,0]},
 {r:"LB", in:[42,-38],out:[20,-24], tr:[28,-32]},
 {r:"CB", in:[24,-12],out:[14,-10], tr:[17,-11]},
 {r:"CB", in:[24,12], out:[14,10],  tr:[17,11]},
 {r:"RB", in:[42,38], out:[20,24],  tr:[28,32]},
 {r:"DM", in:[42,-12],out:[29,-11], tr:[35,-12]},
 {r:"DM", in:[42,12], out:[29,11],  tr:[35,12]},
 {r:"AM", in:[64,-18],out:[40,-16], tr:[53,-18]},
 {r:"AM", in:[64,18], out:[40,16],  tr:[53,18]},
 {r:"ST", in:[82,-10],out:[50,-8],  tr:[68,-10]},
 {r:"ST", in:[78,12], out:[48,10],  tr:[65,12]},
],
"3-2-4-1":[
 {r:"GK", in:[6,0],   out:[4,0],    tr:[5,0]},
 {r:"CB", in:[27,-20],out:[15,-17], tr:[20,-19]},
 {r:"CB", in:[23,0],  out:[12,0],   tr:[16,0]},
 {r:"CB", in:[27,20], out:[15,17],  tr:[20,19]},
 {r:"DM", in:[46,-13],out:[32,-12], tr:[38,-13]},
 {r:"DM", in:[46,13], out:[32,12],  tr:[38,13]},
 {r:"LWB",in:[70,-43],out:[30,-34], tr:[52,-41]},
 {r:"AM", in:[64,-16],out:[42,-14], tr:[54,-16]},
 {r:"AM", in:[64,16], out:[42,14],  tr:[54,16]},
 {r:"RWB",in:[70,43], out:[30,34],  tr:[52,41]},
 {r:"ST", in:[84,0],  out:[53,0],   tr:[71,0]},
],
"4-1-3-2":[
 {r:"GK", in:[6,0],   out:[4,0],    tr:[5,0]},
 {r:"LB", in:[40,-37],out:[20,-24], tr:[27,-31]},
 {r:"CB", in:[24,-12],out:[14,-10], tr:[17,-11]},
 {r:"CB", in:[24,12], out:[14,10],  tr:[17,11]},
 {r:"RB", in:[40,37], out:[20,24],  tr:[27,31]},
 {r:"DM", in:[42,0],  out:[30,0],   tr:[35,0]},
 {r:"LW", in:[64,-36],out:[38,-27], tr:[52,-34]},
 {r:"AM", in:[60,0],  out:[38,0],   tr:[49,0]},
 {r:"RW", in:[64,36], out:[38,27],  tr:[52,34]},
 {r:"ST", in:[82,-10],out:[50,-8],  tr:[68,-10]},
 {r:"ST", in:[77,13], out:[47,11],  tr:[64,13]},
],
"5-2-2-1":[
 {r:"GK", in:[6,0],   out:[4,0],    tr:[5,0]},
 {r:"LWB",in:[52,-42],out:[22,-35], tr:[36,-40]},
 {r:"CB", in:[25,-19],out:[14,-16], tr:[18,-18]},
 {r:"CB", in:[21,0],  out:[11,0],   tr:[14,0]},
 {r:"CB", in:[25,19], out:[14,16],  tr:[18,18]},
 {r:"RWB",in:[52,42], out:[22,35],  tr:[36,40]},
 {r:"DM", in:[44,-12],out:[30,-11], tr:[36,-12]},
 {r:"DM", in:[44,12], out:[30,11],  tr:[36,12]},
 {r:"AM", in:[64,-17],out:[40,-15], tr:[53,-17]},
 {r:"AM", in:[64,17], out:[40,15],  tr:[53,17]},
 {r:"ST", in:[83,0],  out:[50,0],   tr:[69,0]},
],
"3-3-1-3":[
 {r:"GK", in:[6,0],   out:[4,0],    tr:[5,0]},
 {r:"CB", in:[28,-21],out:[16,-18], tr:[21,-20]},
 {r:"CB", in:[24,0],  out:[13,0],   tr:[17,0]},
 {r:"CB", in:[28,21], out:[16,18],  tr:[21,20]},
 {r:"CM", in:[50,-17],out:[34,-15], tr:[42,-16]},
 {r:"DM", in:[44,0],  out:[31,0],   tr:[37,0]},
 {r:"CM", in:[50,17], out:[34,15],  tr:[42,16]},
 {r:"AM", in:[64,0],  out:[42,0],   tr:[54,0]},
 {r:"LW", in:[78,-40],out:[50,-31], tr:[66,-38]},
 {r:"ST", in:[85,0],  out:[54,0],   tr:[72,0]},
 {r:"RW", in:[78,40], out:[50,31],  tr:[66,38]},
],
"4-2-4":[
 {r:"GK", in:[6,0],   out:[4,0],    tr:[5,0]},
 {r:"LB", in:[40,-38],out:[19,-24], tr:[27,-32]},
 {r:"CB", in:[24,-12],out:[14,-10], tr:[17,-11]},
 {r:"CB", in:[24,12], out:[14,10],  tr:[17,11]},
 {r:"RB", in:[40,38], out:[19,24],  tr:[27,32]},
 {r:"CM", in:[50,-13],out:[34,-12], tr:[41,-13]},
 {r:"CM", in:[50,13], out:[34,12],  tr:[41,13]},
 {r:"LW", in:[76,-42],out:[46,-32], tr:[63,-40]},
 {r:"ST", in:[83,-10],out:[51,-8],  tr:[70,-10]},
 {r:"ST", in:[78,12], out:[48,10],  tr:[66,12]},
 {r:"RW", in:[76,42], out:[46,32],  tr:[63,40]},
]};

// 역할군
const lineOf = r => r==="GK"?"GK":(["LB","CB","RB","LWB","RWB"].includes(r)?"DF":
  (["DM","CM","LM","RM","AM"].includes(r)?"MF":"FW"));
const WIDE = r => ["LB","RB","LWB","RWB","LW","RW","LM","RM"].includes(r);

// ---------- 포메이션 상성 ----------
// 표를 일일이 적지 않고 구조 지표에서 도출: 중앙 숫자 / 측면 위협 vs 측면 수비 /
// 전방 숫자 / 압박 성향. 8종 전체 쌍에서 같은 규칙이 적용된다.
const TRAITS={
 "4-3-3":  {mid:3,wide:3,wideDef:2,back:4,st:1,press:1},
 "3-5-2":  {mid:5,wide:2,wideDef:2,back:3,st:2,press:0},
 "4-4-2":  {mid:4,wide:2,wideDef:3,back:4,st:2,press:0},
 "4-2-3-1":{mid:5,wide:2,wideDef:2,back:4,st:1,press:1},
 "3-4-3":  {mid:4,wide:4,wideDef:2,back:3,st:3,press:1},
 "5-3-2":  {mid:3,wide:2,wideDef:4,back:5,st:2,press:0},
 "4-1-4-1":{mid:5,wide:2,wideDef:3,back:4,st:1,press:0},
 "3-4-1-2":{mid:5,wide:2,wideDef:2,back:3,st:2,press:0},
 "3-4-2-1":{mid:4,wide:2,wideDef:2,back:3,st:1,press:0},
 "4-2-2-2":{mid:4,wide:2,wideDef:2,back:4,st:2,press:1},
 "3-2-4-1":{mid:6,wide:2,wideDef:2,back:3,st:1,press:1},
 "4-1-3-2":{mid:4,wide:2,wideDef:2,back:4,st:2,press:0},
 "5-2-2-1":{mid:4,wide:2,wideDef:4,back:5,st:1,press:0},
 "3-3-1-3":{mid:4,wide:2,wideDef:1,back:3,st:3,press:1},
 "4-2-4":  {mid:2,wide:4,wideDef:2,back:4,st:4,press:1},
};
// v292 상성 단일화: 원본은 본 게임 8축(DS.matchupOf/muTraitsOf) 하나.
// 엔진 파라미터 c(중앙)/w(측면)/p(압박 트리거)/f(전방)로 번역만 한다.
// 화면 설명(상성 도감·팁)과 엔진이 같은 수치를 본다.
function matchupFor(my,opp,myKey,oppKey){
  myKey=myKey||my; oppKey=oppKey||opp;
  if(DS.matchupOf&&DS.muTraitsOf){
    const mu=DS.matchupOf(myKey,oppKey);
    const A=DS.muTraitsOf(myKey),B=DS.muTraitsOf(oppKey);
    if(myKey===oppKey) return {c:0,w:0,p:0,f:0,score:0,axes:[],t:"동일 포메이션 — 상성 없음"};
    // v296 순상성: matchupOf는 양방향 모두 양수가 나올 수 있어(4-4-2D +0.7 /
    // 4-2-3-1W +0.85) 그대로 쓰면 양 팀이 동시에 우세해진다. 차이를 쓴다.
    const net=mu.score-DS.matchupOf(oppKey,myKey).score;
    const c=clamp((A.center-B.centerDef)*0.55+net*0.22,-1,1);
    const w=clamp((A.wing-B.flankDef-0.35)*0.62+net*0.15,-1,1);
    const f=clamp(net*0.38+(A.attFwd-B.attFwd)*0.14+(A.wideFwd>=2&&B.backN===3?0.35:0),-1,1);
    const pressMetric=(DS.FORMATIONS[myKey]&&DS.FORMATIONS[myKey].metrics||{}).press||66;
    const p=(pressMetric>=78&&B.backN===3)||(A.siege>=1.2&&B.build>=1.1)?1:0;
    const bits=(mu.axes||[]).map(a=>(DS.MU_AXIS_KO&&DS.MU_AXIS_KO[a.ax])||a.ax);
    return {c,w,p,f,score:Math.round(net*100)/100,dsScore:mu.score,axes:mu.axes||[],
      t:bits.join(", ")||"뚜렷한 상성 없음"};
  }
  return matchupFallback(my,opp);
}
function matchupFallback(my,opp){
  if(my===opp) return {c:0,w:0,p:0,f:0,t:"동일 포메이션 — 상성 없음"};
  const a=TRAITS[my],b=TRAITS[opp];
  const c=clamp((a.mid-b.mid)/2,-1,1);
  const w=clamp((a.wide-b.wideDef)/2,-1,1);
  const f=clamp((a.st-b.st)*0.7+(a.mid-b.mid)*0.15,-1,1);
  const p=a.press&&b.back===3?1:0;
  const bits=[];
  if(c>=0.5)bits.push("중앙 숫자 우세"); if(c<=-0.5)bits.push("중앙 열세");
  if(w>=0.5)bits.push("측면 우세"); if(w<=-0.5)bits.push("측면 막힘");
  if(f>=0.5)bits.push("전방 숫자 우세"); if(f<=-0.5)bits.push("전방 고립");
  if(b.back===5&&a.wide<=2)bits.push("5백 블록에 막힘");
  if(a.back===3&&b.wide>=3)bits.push("윙백 뒷공간 노출");
  return {c,w,p,f,t:bits.join(", ")||"뚜렷한 상성 없음"};
}

// ---------- 상태 ----------
let S=null;
// 선수 개인 능력치: 역할 기본값 ± 개인 편차. 시드+인덱스 해시로 결정적이라
// 같은 시드면 같은 선수단 — 전력 프리셋만 바꿔 비교할 수 있다.
const ATTR_BASE={ // pace drib pass shoot tackle defend stamina
 GK:[45,40,68,20,35,78,70], LB:[78,68,72,45,74,76,82], RB:[78,68,72,45,74,76,82],
 CB:[62,52,66,48,80,84,78], LWB:[84,72,74,52,70,72,88], RWB:[84,72,74,52,70,72,88],
 DM:[66,64,78,52,80,82,84], CM:[70,74,82,62,68,70,84], AM:[74,84,84,70,48,52,78],
 LM:[82,78,76,60,56,58,86], RM:[82,78,76,60,56,58,86],
 LW:[88,86,76,72,42,46,80], RW:[88,86,76,72,42,46,80], ST:[80,76,68,84,40,44,78]};
const ATTR_KEYS=["pace","drib","pass","shoot","tackle","defend","stamina"];
function makeAttrs(seed,side,idx,role,strength,ace){
  const r=mulberry32((seed*2654435761 ^ (side*97+idx*131+7))>>>0);
  const base=ATTR_BASE[role]||ATTR_BASE.CM, at={};
  ATTR_KEYS.forEach((k,i)=>{
    let v=base[i]+(r()*16-8)+strength;
    if(ace) v+=18;
    at[k]=Math.round(clamp(v,30,99));
  });
  at.ovr=Math.round(ATTR_KEYS.reduce((a,k)=>a+at[k],0)/ATTR_KEYS.length);
  return at;
}
let preset="even";
let tendencyMode="mixed"; // mixed | vivid(홈 뚜렷/원정 무난) | plain(둘 다 무난)
// ---------- 개인 성향 ----------
// 포메이션 대형이 주인공, 성향은 그 안에서 위치·타이밍·선택을 가르는 층.
const TEND={
 run:   {ko:"침투", ch:"침", col:"#22c55e"},
 link:  {ko:"연계", ch:"연", col:"#38bdf8"},
 width: {ko:"폭유지",ch:"폭", col:"#a78bfa"},
 press: {ko:"압박", ch:"압", col:"#fb923c"},
 hold:  {ko:"자리수",ch:"고", col:"#e2e8f0"},
 dribble:{ko:"드리블",ch:"드",col:"#f472b6"},
 target:{ko:"타깃", ch:"타", col:"#facc15"},
 plain: {ko:"무난", ch:"·", col:"#94a3b8"},
};
function tendPool(role){
  if(role==="GK")return["link","hold"];
  if(role==="CB")return["hold","hold","press","target"];
  if(["LB","RB","LWB","RWB"].includes(role))return["width","width","press","run","hold"];
  if(role==="DM")return["hold","press","link","hold"];
  if(role==="CM")return["link","link","press","run","hold"];
  if(role==="AM")return["link","dribble","run","link"];
  if(["LM","RM"].includes(role))return["width","press","dribble","link"];
  if(["LW","RW"].includes(role))return["dribble","run","width","dribble"];
  if(role==="ST")return["run","target","target","link","dribble"];
  return["link","hold"];
}
function makeTendency(seed,side,idx,role){
  const vivid = tendencyMode==="vivid" ? side===0
              : tendencyMode==="plain" ? false : true;
  if(!vivid) return {type:"plain",k:0.12};
  const r=mulberry32((seed*40503 ^ (side*733+idx*197+31))>>>0);
  const pool=tendPool(role);
  const type=pool[Math.floor(r()*pool.length)];
  // 뚜렷 모드 홈은 강하게, mixed는 중간 강도
  const base=(tendencyMode==="vivid"&&side===0)?0.95:0.72;
  return {type,k:base+r()*0.25};
}
function makeTeam(side, formName, seed, defsOverride, meta){
  const defs=defsOverride||FORMATIONS[formName];
  const strength=0;
  // 에이스: 홈 최전방 한 명만 전 능력치 +18
  const aceIdx=defs.map((d,i)=>d.r==="ST"?i:-1).filter(i=>i>=0)[0];
  const players=defs.map((d,i)=>({
    team:side, idx:i, role:d.r, line:lineOf(d.r), def:d,
    x:0,y:0,vx:0,vy:0,head:side===0?0:Math.PI,
    state:"shape", stateT:0, tx:0,ty:0,
    at:makeAttrs(seed,side,i,d.r,strength,false),
    tend:makeTendency(seed,side,i,d.r),
    ace:false,
    pressRole:0, yellows:0, // 0 없음 1 압박 2 커버 / 경고 누적
    stat:null, // v296 개인 기록 (reset에서 초기화)
  }));
  // 성향 쿼터: 팀마다 침투/연계/폭/드리블/타깃/압박이 최소 1명씩 보이게.
  // 능력치가 그 성향에 맞는 선수에게 붙인다 (빠른 FW=침투, 패스 좋은 MF=연계...).
  const vividTeam = tendencyMode==="vivid" ? side===0 : tendencyMode!=="plain";
  if(vividTeam){
    const used=new Set();
    const pick=(type,filter,key)=>{
      const cands=players.filter(q=>!used.has(q.idx)&&filter(q))
        .sort((a,b)=>b.at[key]-a.at[key]);
      if(cands.length){cands[0].tend={type,k:Math.max(cands[0].tend.k,0.85)};used.add(cands[0].idx)}
    };
    pick("run",q=>q.line==="FW","pace");
    pick("link",q=>["CM","AM","DM"].includes(q.role),"pass");
    pick("width",q=>WIDE(q.role),"pace");
    pick("dribble",q=>["LW","RW","AM","LM","RM"].includes(q.role),"drib");
    pick("target",q=>q.role==="ST","shoot");
    pick("press",q=>q.line==="MF"||q.line==="DF","tackle");
  }
  return {side, form:(meta&&meta.key)||formName, family:(meta&&meta.family)||formName,
    kind:(meta&&meta.kind)||null, players};
}
// 팀 좌표(x: 자기 골 기준) -> 월드 좌표(x: 0 왼쪽 골 ~100 오른쪽 골)
function toWorld(team,x,y){ return team===0?{x,y}:{x:100-x,y:-y}; }
function toTeam(team,wx,wy){ return team===0?{x:wx,y:wy}:{x:100-wx,y:-wy}; }

function newStat(){return {passes:0,passOk:0,shots:0,onTarget:0,goals:0,assists:0,
  keyPasses:0,tackles:0,intercepts:0,clears:0,blocks:0,saves:0,fouls:0,
  turnovers:0,aerial:0,aerialWon:0};}
function stOf(p){ if(p&&!p.stat)p.stat=newStat(); return p?p.stat:newStat(); }
function reset(seed,hf,af,hMeta,aMeta){
  rng=mulberry32(seed>>>0||1);
  hf=FORMATIONS[hf]?hf:"4-3-3"; af=FORMATIONS[af]?af:"4-4-2";
  hMeta=hMeta||{key:hf,family:hf}; aMeta=aMeta||{key:af,family:af};
  S={t:0, clock:0, speed:1, paused:false,
     teams:[makeTeam(0,hf,seed,hMeta.defs,hMeta),makeTeam(1,af,seed,aMeta.defs,aMeta)],
     mu:[matchupFor(hf,af,hMeta.key,aMeta.key),matchupFor(af,hf,aMeta.key,hMeta.key)],
     ball:{x:50,y:0,vx:0,vy:0,owner:null,flight:null},
     poss:0, phase:"build", phaseT:0, transT:0, lastPassBack:false,
     setpiece:null, trapT:0, spCount:{corner:0,throw:0,fk:0,pk:0,goalkick:0},
     cautions:[], sentOff:[], missionT:{cornerFirst:0,switch:0}, events:[],
     cornerStats:[{n:0,shots:0,onTarget:0,goals:0,clear:0,gkClaim:0,second:0},
                  {n:0,shots:0,onTarget:0,goals:0,clear:0,gkClaim:0,second:0}],
     lastPass:[null,null], counterPressT:[0,0], freezeT:0, claims:[0,0],
     decideT:0, runTimer:2, longCd:0, score:[0,0],
     stats:{possT:[0,0],passes:[0,0],shots:[0,0],goals:[0,0],turnovers:[0,0],onTarget:[0,0],saves:[0,0],fouls:[0,0],corners:[0,0],xg:[0,0],intercepts:[0,0],offsides:[0,0],passOk:[0,0],tackles:[0,0]},goalLog:[],halfScore:[0,0],ballTime:{flight:0,carry:0},
     msg:"킥오프", msgT:3};
  for(const tm of S.teams)for(const p of tm.players)p.stat=newStat();
  kickoff(0);
}
function kickoff(team){
  for(const tm of S.teams) for(const p of tm.players){
    const d=p.def, base = tm.side===team? d.in : d.out;
    const w=toWorld(tm.side, Math.min(base[0]*0.82+8,49.2), base[1]*0.9);
    p.x=w.x;p.y=w.y; p.markedBy=null;p.vx=p.vy=0;p.state="shape";p.stateT=0;
  }
  const st=S.teams[team].players.filter(p=>p.line==="FW")[0]
        || S.teams[team].players[9];
  st.x=50;st.y=2;
  S.ball.x=50;S.ball.y=0;S.ball.flight=null;S.ball.owner=st;
  S.poss=team;S.phase="build";S.phaseT=0;S.transT=0;S.decideT=0.6;S.setpiece=null;
}


// ---------- v289 전술·카드 장면 번역 파라미터 ----------
// 원칙: 계수만 바꾸지 않는다. 모든 파라미터는 대형 좌표/압박 인원/패스 선택/
// 침투 빈도/마킹 대상 중 하나 이상을 실제로 바꾼다(그림 관문 2).
function baseParams(){return {line:0,press:0,pressN:0,width:1,tempo:1,run:1,long:1,
  short:0,fwd:0,cross:1,shoot:0,shootRange:0,mark:0,compact:0,speed:1,through:0,
  cutback:0,gkHigh:0,fiveBack:0,false9:0,invert:0,sideOver:0,halfSpace:0,
  targetMan:0,counter:0,control:0,trap:0,isolate:0,aceMark:0,build:0,focus:0,
  stamina:1,dribble:0};}
// 카드 27종 전부 (data.js CARDS 실측 27종 — 설계 문서의 26종 표기보다 1종 많음)
const CARD_FX={
 bpress:{press:.7,pressN:1,line:3,speed:1.03},
 bguard:{line:-6,compact:.5,mark:.4},
 bpass:{build:1,short:10,tempo:.92,width:1.06,gkHigh:.4},
 gegen:{press:1.4,pressN:1,line:6,speed:1.05,counter:.4},
 halfspace:{halfSpace:1,run:1.4,shoot:.4,through:.4},
 isolate:{isolate:1,mark:.6,compact:.3},
 build:{build:1,short:11,tempo:.9,width:1.07,gkHigh:.5},
 joker:{tempo:1.25,speed:1.07,run:1.3},
 setpiece:{shoot:.6,run:1.2,cross:1.7},
 linebreak:{through:1,run:1.6,fwd:8},
 trigger:{press:1,pressN:1,trap:1,speed:1.03},
 tikitaka:{short:14,tempo:1.06,width:.92,build:.5}, // v298 tempo .94는 판단 간격을 늘려 패스를 줄였다 — 방향 수정
 offside:{trap:1,line:5,press:.4},
 longshot:{shoot:1,shootRange:14},
 roar:{speed:1.06,press:.5,tempo:1.12},
 false9:{false9:1,run:1.3,through:.5,short:5},
 invert:{invert:1,short:8,width:.94,build:.5},
 counter:{counter:1,run:1.5,tempo:1.2,press:.6,fwd:6},
 target:{targetMan:1,long:2.2,cross:1.4,fwd:4},
 parkbus:{fiveBack:1,line:-8,compact:.8,mark:.5,press:-.4},
 jokersub:{speed:1.05,shoot:.5,stamina:.7,run:1.2},
 sideover:{sideOver:1,cross:1.6,width:1.08,run:1.2},
 acemark:{aceMark:1,mark:.8},
 control:{control:1,tempo:.78,short:10,stamina:.55,speed:.96,run:.6},
 sweeper:{gkHigh:1,long:1.6,counter:.5,line:3},
 boxcut:{cutback:1,cross:1.3,run:1.3,shoot:.4},
 lastmin:{line:7,press:1,pressN:1,run:1.5,shoot:.7,speed:1.05,fwd:6}
};
function styleDelta(style){
  switch(style){
    case "gegenpress":return{press:.8,line:3,speed:1.02};
    case "tikitaka":return{short:8,tempo:1.05,width:.95,build:.4};
    case "counter":return{line:-4,counter:.6,run:1.2,compact:.3};
    case "wingplay":return{width:1.08,cross:1.3,sideOver:.4};
    case "direct":return{long:1.45,fwd:5,targetMan:.4};
    case "hybrid3241":return{invert:.5,build:.5,short:5};
    default:return{};
  }
}
function addDelta(p,d,k){
  k=(k==null?1:k);
  for(const key in d){
    if(key==="width"||key==="tempo"||key==="run"||key==="long"||key==="cross"||key==="speed"||key==="stamina")
      p[key]*=Math.pow(d[key],k);
    else p[key]=(p[key]||0)+d[key]*k;
  }
}
function recomputeParams(){
  if(!CMD)return;
  const home=baseParams(), away=baseParams();
  addDelta(away,styleDelta(CMD.awayStyle));
  // 홈: 감독 철학 + 터치라인 4축 + 커스텀 슬라이더
  addDelta(home,styleDelta(CMD.homeStyle));
  const t=CMD.touch;
  addDelta(home,{defensive:{line:-4,press:-.3,run:.8,tempo:.95,compact:.3},
    balanced:{},attacking:{line:4,press:.4,run:1.2,fwd:1.5,shoot:.25},
    allout:{line:8,press:1,pressN:1,run:1.5,shoot:.5,width:1.05,fwd:1.5}}[t.mentality]||{}); // v298 fwd 7→1.5 (A/B 점유 -12.6→-6.5, ST 후퇴 소멸)
  addDelta(home,{passive:{press:-1,line:-2},low:{press:-.5},normal:{},
    high:{press:.7,line:2},gegen:{press:1.4,line:4,pressN:1}}[t.pressing]||{});
  addDelta(home,{very_deep:{line:-9,compact:.4},deep:{line:-5},standard:{},
    high:{line:5,trap:.4},very_high:{line:9,trap:.8,press:.3}}[t.line]||{});
  home.focus=t.focus==="left"?-1:t.focus==="right"?1:0;
  if(t.focus==="center")addDelta(home,{width:.92,short:4,halfSpace:.4});
  const c=CMD.ctac;
  home.line+=(c.line-50)/50*6; home.press+=(c.press-50)/50*.8;
  home.width*=0.88+(c.wide/100)*0.24;
  // 하프타임 팀 토크 (후반 구간)
  if(CMD.talk){
    const mn=S?S.clock/225*90:0;
    if(CMD.talk==="fire"&&mn>=45&&mn<60)addDelta(home,{speed:1.03,shoot:.3,press:.3});
    if(CMD.talk==="pace"&&mn>=45&&mn<60)addDelta(home,{short:6,tempo:.94,control:.4});
    if(CMD.talk==="push"&&mn>=45)addDelta(home,{line:3,press:.6,shoot:.4,run:1.15,stamina:1.05});
  }
  // v297 cfg 페이로드: 포메이션 숙련도·감독 스킬/오라 (산 것이 무효였던 구멍)
  if(typeof cfg!=="undefined"&&cfg&&cfg.v42){
    const v=cfg.v42;
    addDelta(home,{press:(v.mgrPress||0)*.5,compact:(v.mgrDef||0)*.4,
      shoot:(v.mgrShotProb||0)*2+(v.mgrBoxXg||0)*2,short:((v.formLv||1)-1)*1.2,
      build:((v.formLv||1)-1)*.06,cross:(v.mgrSetpiece||0)*1.5});
    addDelta(away,{shoot:-((v.oppXgCut||0)*2),press:-((v.oppAccCut||0)*.5)});
  }
  // 활성 카드
  for(const b of CMD.buffs){
    let k=1;
    if(b.key==="lastmin"){
      const mn=S?S.clock/225*90:0;
      k=(mn>=75||(S&&S.score[0]<S.score[1]))?1.5:.55;
    }
    addDelta(home,CARD_FX[b.key]||{},k);
  }
  // v296 스코어/시간 상태 전술: 리드 팀은 컴팩트+템포↓, 추격 팀은 라인·압박↑.
  // (녹화: 42' 2-0 이후 점유 27~32%로 내려앉은 그림이 엔진에 없었다)
  if(S){
    const mn=S.clock/225*90, late=clamp((mn-45)/45,0,1);
    [[home,0],[away,1]].forEach(([pp,side])=>{
      const diff=S.score[side]-S.score[1-side];
      if(diff>0)addDelta(pp,{line:-2.5*late*diff,compact:.22*late*diff,
        tempo:1-.07*late*diff,press:-.18*late*diff,control:.3*late});
      else if(diff<0)addDelta(pp,{line:2.8*late*-diff,press:.35*late*-diff,
        run:1+.12*late*-diff,fwd:2*late*-diff,tempo:1+.05*late*-diff});
    });
  }
  home.press=clamp(home.press,-1.6,3); home.line=clamp(home.line,-16,18);
  away.press=clamp(away.press,-1.6,3); away.line=clamp(away.line,-16,18);
  home.width=clamp(home.width,.8,1.22); home.tempo=clamp(home.tempo,.6,1.6);
  CMD.p=[home,away];
}
function cmdP(team){return CMD&&CMD.p?CMD.p[team]:baseParams();}
function buffOn(key){return !!(CMD&&CMD.buffs.some(b=>b.key===key));}

// ---------- 대형 목표 계산 ----------
// 소유 팀: in 대형을 공 위치에 맞춰 전진/이동. 단, 대형 자체가 주인공이라
// 공 추종은 약하게(전진 0.35, 측면 0.25) — 뭉침 방지 핵심.
function shapeTarget(p){
  const tm=S.teams[p.team];
  const hasBall = S.poss===p.team;
  const inTrans = S.transT>0;
  const d=p.def;
  let base = inTrans? d.tr : (hasBall? d.in : d.out);
  let bx=base[0], by=base[1];
  const ballT=toTeam(p.team,S.ball.x,S.ball.y);
  if(p.line!=="GK"){
    if(hasBall){
      // 공이 전진한 만큼 대형 전체가 따라 올라가되 상한
      bx += clamp((ballT.x-50)*0.38,-10,14);
      by += clamp(ballT.y*0.22,-9,9);
      // 상성: 측면 우세면 풀백/윙백이 더 전진, 열세면 묶여서 못 올라감
      if(p.line==="DF"&&WIDE(p.role)) bx+=S.mu[p.team].w*6;
      // 약측 선수는 폭 유지: 공 반대쪽 와이드는 안쪽으로 안 딸려감
      if(WIDE(p.role) && Math.sign(by)!==Math.sign(ballT.y) && Math.abs(ballT.y)>14)
        by = base[1]*1.02;
    }else{
      // 수비 블록: 공 쪽으로 슬라이드 + 공 깊이에 따라 라인 조정
      bx += clamp((ballT.x-55)*0.30,-8,10);
      by += clamp(ballT.y*0.34,-13,13);
      // 약측 와이드는 안쪽으로 접어 블록 유지 (4-4-2 측면 복귀 등)
      if(WIDE(p.role) && Math.sign(by)!==Math.sign(ballT.y) && Math.abs(ballT.y)>16)
        by*=0.72;
      // 3-5-2 윙백 뒷공간 보호: 공이 자기 쪽 깊숙이 오면 더 깊고 넓게 내려앉음.
      // (예전엔 윙백이 x26에 머물러 윙어가 그 뒤를 그대로 파고들었다)
      if((p.role==="LWB"||p.role==="RWB") && Math.sign(by)===Math.sign(ballT.y) && ballT.x>52){
        bx-=clamp((ballT.x-52)*0.22,0,7); by*=1.14;
      }
      // 측면 CB 커버: 공 쪽 와이드 CB가 윙백 뒤 공간 쪽으로 벌어짐
      if(p.role==="CB" && Math.abs(d.out[1])>=15 && Math.sign(by)===Math.sign(ballT.y) && Math.abs(ballT.y)>20){
        by+=Math.sign(by)*5; bx-=2;
      }
      // 오프사이드 트랩: 압박이 걸린 순간 수비 라인 전체가 한 걸음 전진
      if(p.line==="DF" && S.trapT>0) bx+=4.5;
    }
  }else{
    // GK: 공 각도에 맞춰 골문 앞 이동, 소유 시 높게
    bx = hasBall? clamp(ballT.x*0.16,6,16) : clamp(4+ballT.x*0.05,4,9);
    by = clamp(ballT.y*0.28,-13,13);
    const gp=cmdP(p.team);
    if(gp.gkHigh>0) bx+=gp.gkHigh*(hasBall?7:11); // 스위퍼/빌드업: GK가 라인 뒤로 나옴
    if(gp.build>0&&hasBall) by*=1.3;
  }
  // 개인 성향: 대형 안에서 위치를 가른다 (포메이션 우선, 성향은 오프셋)
  if(p.line!=="GK"){
    const k=p.tend.k, ty=p.tend.type;
    if(hasBall){
      if(ty==="run"){bx+=6.5*k; by*=1-0.18*k;}              // 라인 어깨, 골 쪽으로 좁힘
      else if(ty==="link"){bx-=7*k; by+=clamp(ballT.y-by,-1,1)*5*k;} // 내려받아 연결
      else if(ty==="width"){by=Math.sign(by||1)*Math.max(Math.abs(by),40*k+8); bx+=2.5*k;}
      else if(ty==="target"){bx+=5.5*k; by*=1-0.45*k;}      // 박스 중앙 타깃
      else if(ty==="dribble"){bx+=3.5*k; by+=Math.sign(by||1)*4*k;}
      else if(ty==="press"){bx+=3*k;}
      else if(ty==="hold"){bx=lerp(bx,base[0],0.55*k); by=lerp(by,base[1],0.55*k);}
    }else{
      if(ty==="press"){bx+=6*k; by+=clamp(ballT.y-by,-1,1)*6*k;} // 한 발 먼저 나감
      else if(ty==="hold"){bx=lerp(bx,base[0],0.6*k); by=lerp(by,base[1],0.6*k);}
      else if(ty==="run"||ty==="target"){bx+=5*k;}            // 역습 출구로 높게
      else if(ty==="width"){by*=1+0.12*k;}
      else if(ty==="link"){bx+=2*k;}
    }
  }
  // v289 전술·카드 대형 번역: 라인 높이/폭/컴팩트/포커스 + 카드별 대형 변형
  if(p.line!=="GK"){
    const cp=cmdP(p.team);
    const lineK=p.line==="DF"?1:p.line==="MF"?.62:.34;
    bx+=cp.line*lineK*(hasBall?.55:1);
    by*=cp.width;
    if(!hasBall&&cp.compact>0) by*=1-.16*Math.min(cp.compact,1.4);
    if(cp.focus!==0&&WIDE(p.role))
      by*=Math.sign(by)===cp.focus?1.1:.82; // 포커스 측면은 벌리고 반대는 접음
    if(hasBall){
      if(cp.false9>0&&p.role==="ST"){bx-=13*cp.false9;by*=.6;}       // 폴스나인 내려옴
      if(cp.false9>0&&(p.role==="AM"||p.line==="FW")&&p.role!=="ST"){bx+=6*cp.false9;by*=.8;}
      if(cp.invert>0&&(p.role==="LB"||p.role==="RB")){by=lerp(by,Math.sign(by||1)*13,cp.invert);bx+=5*cp.invert;}
      if(cp.halfSpace>0&&(p.role==="LW"||p.role==="RW"||p.role==="LM"||p.role==="RM")){
        by=lerp(by,Math.sign(by||1)*17,cp.halfSpace);bx+=5*cp.halfSpace;}
      if(cp.sideOver>0&&WIDE(p.role)){
        const ballSide=Math.sign(ballT.y)||1;
        if(Math.sign(by)===ballSide){by=Math.sign(by)*Math.max(Math.abs(by),38);bx+=7*cp.sideOver;}
        else by*=.68;}
      if(cp.build>0&&p.line==="DF"){by*=1+.16*cp.build;bx-=3*cp.build;} // CB 벌려 빌드업
      if(cp.build>0&&p.role==="DM")bx-=6*cp.build;
      if(cp.targetMan>0&&p.role==="ST"){bx+=4*cp.targetMan;by*=.45;}
      if(cp.control>0)bx=lerp(bx,base[0],.35*cp.control);          // 템포 조절: 대형 유지
    }else{
      if(cp.fiveBack>0&&(p.role==="LB"||p.role==="RB"||p.role==="LWB"||p.role==="RWB")){ // v297 6백 방지: 풀백/윙백만
        bx=lerp(bx,15,cp.fiveBack);by=lerp(by,Math.sign(by||1)*34,cp.fiveBack*.85);} // 파이브백
      if(cp.trap>0&&p.line==="DF")bx+=4.5*cp.trap;                  // 트랩 라인 전진
      if(cp.isolate>0&&p.line==="FW")bx+=3;                          // 출구 유지
    }
  }
  bx=clamp(bx,2,97); by=clamp(by,-46,46);
  return toWorld(p.team,bx,by);
}

// ---------- 압박 배정 ----------
// 트리거: 백패스 직후 / 터치라인 근처 / 빌드업 구간(상대 진영 깊숙이)
// 트리거 없으면 1명만 지연, 있으면 2명 압박 + 1명 커버
function assignPress(){
  const def=S.teams[1-S.poss];
  for(const p of def.players) p.pressRole=0;
  const owner=S.ball.owner; if(!owner) return;
  const ot=toTeam(owner.team,owner.x,owner.y);
  const dp=cmdP(def.side);
  const trigger = S.lastPassBack || Math.abs(owner.y)>34 || ot.x<32
    || dp.press>=1.1 || (dp.trap>0&&ot.x<58)
    || (S.counterPressT[def.side]>0&&dp.press>=.6); // 게겐프레싱: 잃은 직후 즉시 압박
  const cands=def.players.filter(p=>p.line!=="GK")
    .sort((a,b)=>(dist(a,owner)-(a.tend.type==="press"?9*a.tend.k:0)
                    +(a.tend.type==="hold"?5*a.tend.k:0))
                -(dist(b,owner)-(b.tend.type==="press"?9*b.tend.k:0)
                    +(b.tend.type==="hold"?5*b.tend.k:0)));
  let nPress = (trigger||S.mu[def.side].p>0&&ot.x<45)?2:1;
  if(dp.press>=.7||S.counterPressT[def.side]>0)nPress+=1; // 게겐/전방압박: 압박 인원 +1
  nPress+=Math.round(dp.pressN||0);          // v297 pressN 카드/지시 실제 반영
  if(dp.press<=-.7)nPress=1;                 // 소극 압박: 1명 지연만
  nPress=clamp(nPress,1,4);
  for(let i=0;i<nPress && i<cands.length;i++) cands[i].pressRole=1;
  if(cands[nPress]) cands[nPress].pressRole=2;
  S.pressTrigger=trigger;
  // 백패스/터치라인 트리거면 라인도 같이 전진해 오프사이드 트랩 느낌
  if(trigger && ot.x>34 && ot.x<78 && dp.press>-.7) S.trapT=Math.max(S.trapT,1.6);
  if(dp.trap>0&&ot.x>30&&ot.x<82) S.trapT=Math.max(S.trapT,1.2);
}

// ---------- 패스 평가: 공간이 결과를 만든다 ----------
function laneBlock(from,to,oppTeam){
  // 패스 레인에 가장 가까운 수비수 거리 (낮을수록 차단됨)
  let best=1e9;
  for(const d of S.teams[oppTeam].players){
    if(d.line==="GK") continue;
    const vx=to.x-from.x, vy=to.y-from.y, L2=vx*vx+vy*vy||1;
    let t=((d.x-from.x)*vx+(d.y-from.y)*vy)/L2; t=clamp(t,0,1);
    const px=from.x+vx*t, py=from.y+vy*t;
    best=Math.min(best,Math.hypot(d.x-px,d.y-py));
  }
  return best;
}
function nearestOpp(p){
  let best=1e9,bp=null;
  for(const d of S.teams[1-p.team].players){const dd=dist(d,p);if(dd<best){best=dd;bp=d}}
  return {d:best,p:bp};
}
function passOptions(owner){
  const tm=S.teams[owner.team], ot=toTeam(owner.team,owner.x,owner.y);
  const opts=[];
  for(const m of tm.players){
    if(m===owner) continue;
    const mt=toTeam(m.team,m.x,m.y);
    const d=dist(owner,m);
    if(d<7||d>58) continue;
    const lane=laneBlock(owner,m,1-owner.team);
    const open=nearestOpp(m).d;
    const fwd=mt.x-ot.x;
    let score=0;
    score+= clamp(fwd,-14,18)*0.68;          // 전진 가치(상한 — 롱볼 남발 방지)
    score+= clamp(open,0,14)*0.9;           // 받는 선수 여유
    score+= clamp(lane,0,10)*(0.9+owner.at.pass*0.011); // 레인 열림(시야)
    // v294 막힌 길은 능력만큼 피한다 — 금카는 안 보이는 게 아니라 안 던진다
    const seeK=0.55+owner.at.pass*0.009;               // pass60=1.09 / 90=1.36
    if(lane<3) score-=(3-lane)*4*seeK;
    if(open<3.5) score-=(3.5-open)*4*seeK;             // 받는 선수에 수비 붙음
    // 오프사이드 위치 동료는 패스 순간부터 위험 — 시야 좋은 선수가 더 피한다
    const oppDF=S.teams[1-owner.team].players.filter(q=>q.line==="DF");
    const lineX=oppDF.length?Math.max(...oppDF.map(q=>toTeam(owner.team,q.x,q.y).x)):90;
    if(mt.x>lineX+0.5&&mt.x>52) score-=(34+(mt.x-lineX)*3.2)*seeK; // v296 라인 뒤는 사실상 제외
    score-= Math.abs(d-20)*0.16+Math.max(0,d-24)*1.35; // 긴 패스는 명시적 롱볼일 때만
    if(m.line==="GK") score-=16;            // GK 백패스는 최후
    if(m.state==="run") score+=13;          // 침투 중인 선수 우선
    // 받는 선수 성향: 침투형은 뒷공간, 연계형은 발밑, 타깃은 롱볼/박스, 폭유지는 스위치
    if(m.tend.type==="run") score+=(fwd>6?11:-3)*m.tend.k;
    if(m.tend.type==="link") score+=(d<24?9:2)*m.tend.k;
    if(m.tend.type==="target") score+=((d>26||mt.x>72)?6:3)*m.tend.k;
    if(m.tend.type==="width"&&Math.abs(m.y)>28) score+=8*m.tend.k;
    if(m.tend.type==="dribble"&&open>8) score+=8*m.tend.k;
    if(owner.tend.type==="link"&&d<24) score+=6*owner.tend.k;   // 연계형은 짧게
    if(owner.tend.type==="run"&&fwd>10) score+=6*owner.tend.k;  // 침투형은 전방으로
    const mu=S.mu[owner.team];
    if(Math.abs(m.y)<18) score+=mu.c*7;    // 중앙 상성
    if(Math.abs(m.y)>26) score+=mu.w*7;    // 측면 상성
    if(S.phase==="build" && m.line==="DF") score+=4;
    if(S.phase==="final" && m.line==="FW") score+=7;
    // v289 전술·카드 패스 선택 번역
    const cp=cmdP(owner.team);
    if(cp.short>0) score+=clamp(24-d,-12,18)*cp.short*.09;      // 티키타카/빌드업: 짧게
    if(cp.fwd>0) score+=clamp(fwd,-6,20)*cp.fwd*.14;            // 총공세/역습: 전진
    if(cp.through>0&&m.state==="run") score+=16*cp.through;     // 뒷공간 침투
    if(cp.through>0&&fwd>12) score+=8*cp.through;
    if(cp.targetMan>0&&m.role==="ST") score+=(d>24?15:7)*cp.targetMan;
    if(cp.false9>0&&m.role==="ST"&&d<28) score+=9*cp.false9;    // 내려온 ST 발밑
    if(cp.control>0) score+=clamp(open,0,14)*.7*cp.control+(fwd<0?6*cp.control:0);
    if(cp.focus!==0&&Math.sign(m.y)===cp.focus&&Math.abs(m.y)>18) score+=9;
    if(cp.focus===0&&CMD&&CMD.touch&&owner.team===0&&CMD.touch.focus==="center"&&Math.abs(m.y)<18) score+=8;
    if(owner.team===1){ // 홈 수비 카드: 상대 최전방/에이스에게 가는 길 차단
      const hp=cmdP(0);
      if(hp.isolate>0&&m.role==="ST") score-=20*hp.isolate;
      if(hp.aceMark>0&&CMD.aceTarget===m) score-=22*hp.aceMark;
    }
    // 측면 전환(스위치): 반대쪽 와이드가 비어 있으면 보너스.
    // 공 쪽이 붐빌수록 전환 가치가 커진다 — 약측이 열리는 그림.
    if(WIDE(m.role)&&Math.sign(m.y)!==Math.sign(owner.y)&&open>10){
      const crowded=S.teams[1-owner.team].players
        .filter(q=>Math.sign(q.y)===Math.sign(owner.y)&&dist(q,owner)<26).length;
      score+=8+crowded*2.2;
    }
    opts.push({m,score,lane,open,fwd,d});
  }
  return opts.sort((a,b)=>b.score-a.score);
}


// v295 GK 배급 다양화: 짧은 빌드업 / 측면 스로 / 중거리 MF / 롱킥을 섞는다.
// 압박·스코어·시간·스위퍼 카드가 비율을 바꾼다. 매번 같은 롱킥 궤적 방지.
function gkDistribute(owner, goalkick){
  const opts=passOptions(owner);
  if(!opts.length)return false;
  const gp=cmdP(owner.team);
  const pressed=nearestOpp(owner).d<(goalkick?20:16);
  const mn=minute(), diff=S.score[owner.team]-S.score[1-owner.team];
  let wShort=pressed?0.12:0.52, wThrow=pressed?0.08:0.20, wMid=pressed?0.25:0.18, wLong=pressed?0.55:0.10;
  if(gp.gkHigh>=.8&&!pressed){wLong+=0.35;wShort-=0.25;}        // 스위퍼: 역습 롱킥
  if(mn>72&&diff<0){wLong+=0.30;wShort-=0.25;}                    // 지고 있으면 길게
  if(mn>72&&diff>0){wShort+=0.25;wLong-=0.08;}                    // 이기면 짧게 시간 끌기
  const pools={
    short:opts.filter(o=>o.m.line==="DF"||o.m.role==="DM"),
    throw:opts.filter(o=>WIDE(o.m.role)&&o.d>14&&o.d<38),
    mid:opts.filter(o=>o.m.line==="MF"&&o.fwd>6&&o.fwd<30),
    long:opts.filter(o=>o.fwd>24)};
  const kinds=[["short",wShort],["throw",wThrow],["mid",wMid],["long",wLong]]
    .filter(k=>pools[k[0]].length&&k[1]>0.01);
  if(!kinds.length)return false;
  let r=rng()*kinds.reduce((a,k)=>a+k[1],0), kind=kinds[0][0];
  for(const k of kinds){r-=k[1];if(r<=0){kind=k[0];break}}
  const pool=pools[kind].slice(0,3);
  const pick=pool[Math.floor(rng()*pool.length)]||opts[0];
  if(!S.gkDist)S.gkDist=[{short:0,throw:0,mid:0,long:0},{short:0,throw:0,mid:0,long:0}];
  S.gkDist[owner.team][kind]++;
  pick.gkKind=kind;
  S.msg=kind==="long"?"GK 롱킥":kind==="throw"?"GK 스로 배급":
        kind==="mid"?"GK 중거리 배급":(goalkick?"골킥 빌드업":"GK 배급");
  S.msgT=1.2;
  doPass(owner,pick);
  return true;
}

// ---------- 캐리어 판단 ----------
function decide(){
  const owner=S.ball.owner; if(!owner) return;
  const ot=toTeam(owner.team,owner.x,owner.y);
  // GK 배급: 짧게 CB/풀백으로 굴리거나, 압박이 붙었으면 전방으로 길게.
  // 대형이 벌어진 뒤에 내주는 게 포인트라 판단 간격이 길다.
  if(owner.line==="GK"){
    gkDistribute(owner,false);
    S.decideT=1.2; return;
  }
  const pressure=nearestOpp(owner).d;
  const goalDist=Math.hypot(100-ot.x,ot.y);

  const cp=cmdP(owner.team);
  // 슛: 파이널 서드 + 각도/거리/압박이 만들면 (중거리 카드: 사거리 확장)
  if(ot.x>70-cp.shootRange && goalDist<36+cp.shootRange){
    const angleOK=Math.abs(ot.y)<30;
    const shootScore=(34-goalDist)+(angleOK?8:-6)+clamp(pressure,0,10)*0.8;
    if(shootScore>R(13,27)-S.mu[owner.team].f*5-cp.shoot*7-(owner.cutbackT>0?10:0)
      -(owner.at.shoot-70)*0.11
      -(owner.tend.type==="target"||owner.tend.type==="run"?4*owner.tend.k:0)){ shoot(owner); return; }
  }
  // 크로스: 측면 깊숙이 + 박스 안에 동료
  if(ot.x>76 && Math.abs(ot.y)>27){
    const inBox=S.teams[owner.team].players.filter(p=>{
      const pt=toTeam(p.team,p.x,p.y);return pt.x>78&&Math.abs(pt.y)<20&&p!==owner});
    if(inBox.length>=2 && rng()<0.75*cp.cross){ cross(owner,inBox); return; }
  }
  const opts=passOptions(owner);
  // 롱볼: 압박이 붙었거나 전환 국면이면 전방 타깃에게 길게 (착지 경합으로 이어짐)
  const longOpts=opts.filter(o=>o.d>30&&o.fwd>16);
  if(longOpts.length && S.longCd<=0 && (pressure<5.5||S.phase==="trans"||cp.targetMan>0||cp.long>1.5)
      && rng()<0.16*cp.long){
    doPass(owner,longOpts[0]); S.decideT=R(0.7,1.1); return;
  }
  // 압박이 멀고 앞 공간이 있으면 드리블 전진
  const aheadOpen=laneBlock(owner,toWorld(owner.team,Math.min(ot.x+16,96),ot.y),1-owner.team);
  const wantDribble = pressure>12-owner.at.drib*0.075-cp.dribble*3-(owner.tend.type==="dribble"?5*owner.tend.k:0) && aheadOpen>4.5 && ot.x<84;
  if(opts.length && (!wantDribble || rng()<(owner.tend.type==="dribble"?0.10:0.22))){ // v298 앞 공간 있으면 드리블 그림을 더 자주
    // 상위 후보 중 가중 랜덤 (항상 최선만 고르면 기계적)
    const top=opts.slice(0,3);
    const pick=top[Math.floor(Math.pow(rng(),1.6)*top.length)]||top[0];
    doPass(owner,pick);
  }else{
    owner.state="dribble"; owner.stateT=R(0.7,1.3);
    // 빅찬스 돌파: 파이널 서드 진입 + 앞 공간 열림일 때만 당김+말풍선
    if(ot.x>=64&&aheadOpen>7&&pressure>6)
      camPullFx("break",{follow:owner,team:owner.team,zoom:1.72,dur:1.7,text:1});
  }
  const adv=(S.mu[owner.team].c+S.mu[owner.team].w)/2;
  // 압박이 붙으면 판단이 빨라지고(게겐프레싱이 점유를 끊는 경로),
  // 패스/드리블 좋은 선수는 압박에서도 한 박자 버틴다.
  const pressUrg=clamp(1-Math.max(0,7-pressure)*0.055
    +(owner.at.pass+owner.at.drib-140)*0.0012,0.55,1.15);
  S.decideT=R(0.55,1.05)*(1-adv*0.16)/cp.tempo*pressUrg
    *(owner.tend.type==="link"?1-0.3*owner.tend.k:owner.tend.type==="dribble"?1+0.25*owner.tend.k:1);
}
function doPass(owner,opt){
  const m=opt.m;
  // 리드 패스: 받는 선수의 이동 방향 앞
  const lead=clamp(opt.d*0.06,0.6,2.4);
  const tx=m.x+m.vx*lead*0.35, ty=m.y+m.vy*lead*0.35;
  const d=Math.hypot(tx-owner.x,ty-owner.y);
  const isLong=d>34&&(opt.fwd>14||d>44);
  S.ball.flight={x0:owner.x,y0:owner.y,x1:tx,y1:ty,t:0,
    dur:opt.gkKind==="long"?clamp(d/R(27,36),0.8,1.9):opt.gkKind==="throw"?clamp(d/44,0.35,0.9):isLong?clamp(d/(30+owner.at.pass*0.16),0.7,1.7):clamp(d/(44+owner.at.pass*0.30),0.18,0.85), // v298 공 비행 비중 축소: 패스 속도 상향
    from:owner,to:m,kind:"pass",long:isLong,
    arcH:opt.gkKind==="long"?clamp(d*R(0.045,0.085),1.6,4.2):opt.gkKind==="throw"?clamp(d*0.03,0.5,1.2):opt.gkKind==="mid"?clamp(d*0.04,0.7,1.8):isLong?clamp(d*0.055,1.4,3.2):0,
    lane:opt.lane,open:opt.open,fwdPass:opt.fwd>8,pressD:nearestOpp(owner).d,dist:d,
    offAtPass:(()=>{const mt=toTeam(owner.team,m.x,m.y);
      const df=S.teams[1-owner.team].players.filter(q=>q.line==="DF"||q.line==="GK")
        .map(q=>toTeam(owner.team,q.x,q.y).x).sort((a,b)=>b-a);
      const lx=df.length>1?df[1]:(df[0]||90); // 뒤에서 두 번째 (GK 포함)
      return mt.x>lx+1.2&&mt.x>52;})(),
    isSwitch:WIDE(m.role)&&Math.sign(m.y)!==Math.sign(owner.y)&&d>24};
  if(isLong){S.longCd=6;if(!opt.gkKind&&S.msg!=="롱볼"){S.msg="롱볼";S.msgT=1.0}}
  S.ball.owner=null; sfxLab(isLong?"kick":"pass");
  S.lastPassBack = opt.fwd<-6;
  S.stats.passes[owner.team]++; stOf(owner).passes++;
  S.lastPass[owner.team]={p:owner,t:S.clock};
  // 패스 앤 무브: 패스 준 선수는 빈 공간으로 다시 열기 (3자 침투 씨앗)
  if(owner.line!=="GK" && rng()<(buffOn("tikitaka")&&owner.team===0?0.85:0.55)){
    owner.state="run"; owner.stateT=R(1.2,2.0);
    const ot=toTeam(owner.team,owner.x,owner.y);
    owner.runTo=toWorld(owner.team,clamp(ot.x+R(10,18),0,95),
                        clamp(ot.y+(rng()<0.5?-1:1)*R(6,15),-44,44));
  }
  // 3자 침투: 받는 선수 너머의 동료가 동시에 뒷공간으로 출발
  if(S.phase!=="build" && rng()<0.5){
    const third=S.teams[owner.team].players.filter(p=>
      p!==owner&&p!==m&&p.line!=="GK"&&p.state==="shape"&&
      (p.line==="FW"||p.role==="CM"||WIDE(p.role)));
    if(third.length){
      const p=third[Math.floor(rng()*third.length)];
      const pt=toTeam(p.team,p.x,p.y);
      p.state="run";p.stateT=R(1.5,2.4);
      p.runTo=toWorld(p.team,clamp(pt.x+R(13,22),0,95),
                      clamp(pt.y+(pt.y>0?-1:1)*R(0,9),-44,44));
    }
  }
}
function cross(owner,inBox,fromCorner){
  const cp=cmdP(owner.team);
  // 타깃 선택도 능력치: 공중볼/몸싸움 좋은 공격수에게 더 자주 간다
  let target=inBox.slice().sort((a,b)=>
    (b.at.aerial||60)+(b.at.shoot||60)*.4+rng()*22
    -((a.at.aerial||60)+(a.at.shoot||60)*.4+rng()*22))[0]||inBox[0];
  if(cp.targetMan>0){const st=inBox.find(q=>q.role==="ST");if(st)target=st;}
  if(cp.cutback>0){ // 컷백: 페널티 스팟으로 달려드는 2선
    const late=S.teams[owner.team].players.filter(q=>q!==owner&&q.line!=="GK"
      &&(q.line==="MF"||q.role==="AM")).sort((a,b)=>dist(a,owner)-dist(b,owner))[0];
    if(late){target=late;late.cutbackT=2.2;late.state="run";late.stateT=1.6;
      late.runTo=toWorld(owner.team,84,late.y*.25);}
  }
  const tx=target.x, ty=target.y*(cp.cutback>0?0.3:0.55);
  const d=Math.hypot(tx-owner.x,ty-owner.y);
  S.ball.flight={x0:owner.x,y0:owner.y,x1:tx,y1:ty,t:0,
    dur:clamp(d/(26+(owner.at.cross||65)*0.12),0.6,1.5),from:owner,to:target,
    kind:"cross",arc:1,arcH:2.2,corner:!!fromCorner};
  S.ball.owner=null; S.stats.passes[owner.team]++; stOf(owner).passes++;
  S.lastPass[owner.team]={p:owner,t:S.clock};
}
function shoot(owner,fromCorner){
  const ot=toTeam(owner.team,owner.x,owner.y);
  const pressD=nearestOpp(owner).d;
  const aimErr=clamp(14.2-owner.at.shoot*0.08+Math.max(0,9-pressD)*0.55+Math.max(0,Math.abs(ot.y)-18)*0.12,3.2,13.5); // v297 유효율 67%→
  const goal=toWorld(owner.team,100,clamp(ot.y*0.25,-5,5)+R(-aimErr,aimErr));
  const d=dist(owner,goal);
  S.ball.flight={x0:owner.x,y0:owner.y,x1:goal.x,y1:goal.y,t:0,
    dur:clamp(d/(42+owner.at.shoot*0.42),0.2,0.8),from:owner,to:null,kind:"shot",arcH:0.7,
    quality:clamp((0.98-Math.hypot(100-ot.x,ot.y)/46)*(0.34+owner.at.shoot*0.0038)
      *(1+cmdP(owner.team).shoot*.14)*(cmdP(1-owner.team).fiveBack>0?.82:1),0.02,0.55),
    corner:!!fromCorner};
  const lp=S.lastPass[owner.team];
  if(lp&&lp.p!==owner&&S.clock-lp.t<6){S.ball.flight.assist=lp.p;stOf(lp.p).keyPasses++;}
  S.ball.owner=null; S.stats.shots[owner.team]++; stOf(owner).shots++;
  if(fromCorner)S.cornerStats[owner.team].shots++;
  S.stats.xg[owner.team]+=S.ball.flight.quality*0.58;
  S.msg="슛!";S.msgT=1.2; sfxLab("shot"); fxRing(owner.x,owner.y,"255,255,255");
  // 빅찬스 슛만 당김(질 0.34+ 또는 박스 깊숙이). 말풍선은 더 큰 찬스(0.40+)만.
  if(S.ball.flight.quality>=0.34||ot.x>86)
    camPullFx("shot",{follow:owner,team:owner.team,zoom:1.95,dur:1.5,
      text:S.ball.flight.quality>=0.40?1:0});
}

// ---------- 공 비행 도착 판정 ----------
function arriveBall(f){
  const team=f.from.team;
  if(f.kind==="shot"){
    const gk=S.teams[1-team].players[0];
    const gkDist=dist(gk,{x:f.x1,y:f.y1});
    const onTarget=Math.abs(toTeam(team,f.x1,f.y1).y)<6.5;
    const goalP=f.pk?clamp(f.quality-(gk.at.defend-70)*0.004,0.55,0.88)
      :clamp(f.quality*0.98-(gk.at.defend-70)*0.008-(gkDist<5?0.18:gkDist>9?-0.03:0),0.02,0.50);
    if(onTarget){stOf(f.from).onTarget++;if(f.corner)S.cornerStats[team].onTarget++;}
    if(onTarget && rng()<goalP){
      S.score[team]++;S.stats.goals[team]++;S.stats.onTarget[team]++;
      stOf(f.from).goals++; if(f.corner)S.cornerStats[team].goals++;
      if(f.assist&&f.assist!==f.from)stOf(f.assist).assists++;
      S.goalLog.push({team:team,scorer:f.from,scorerId:f.from?f.from.id:null,
        scorerName:f.from?f.from.name:"",assist:f.assist||null,
        assistName:f.assist?f.assist.name:"",min:Math.max(1,Math.round(S.clock/225*90))});
      S.msg="골! "+(f.from&&f.from.name?f.from.name+" ":"")+(team===0?"홈":"원정")+" "+S.score[0]+"-"+S.score[1];S.msgT=3;
      fxGoal(team,f.x1,f.y1);
      // 골 클로즈업: 킥오프로 텔레포트하기 전 득점 위치를 고정 앵커로
      camPullFx("goal",{x:f.from?f.from.x:f.x1,y:f.from?f.from.y:f.y1,
        team:team,zoom:1.9,dur:2.2,text:1});
      emitEvent("goal","GOAL! "+(f.from?f.from.name:""),
        (cfg.homeShort||"홈")+" "+S.score[0]+" : "+S.score[1]+" "+(cfg.awayShort||"원정"));
      if(window.__labGoal)window.__labGoal(team,f.from);
      kickoff(1-team); S.freezeT=1.4; return;
    }
    // 선방이 옆으로 튀면 코너, 잡으면 GK 배급, 빗나가면 골킥 장면
    if(onTarget){S.stats.onTarget[team]++;S.stats.saves[1-team]++;stOf(gk).saves++;
      emitEvent("save","GK 선방",gk.name||"");
      if(rng()<clamp(0.52-((gk.at.han||65)-65)*0.008,0.18,0.68)){ startCorner(team, f.y1); return; } // 핸들링 좋으면 잡는다
      S.msg="GK 선방";S.msgT=1.5;gainPossession(gk);S.decideT=1.4;return;}
    S.msg="빗나감 — 골킥";S.msgT=1.5;
    startGoalKick(1-team,f.y1); return;
  }
  const m=f.to;
  // 오프사이드: 패스 순간 라인 뒤였는가 (도착 시점 판정은 침투를 전부 잡았다)
  if(f.kind==="pass" && f.offAtPass){
    const trapK=team===1?cmdP(0).trap:0;
    if(rng()<0.72+trapK*.2){
      S.stats.offsides[team]++;S.msg="오프사이드";S.msgT=1.6;
      startFreeKick(1-team,m.x,m.y,"오프사이드"); return;
    }
  }
  // v296 크로스/코너 공중 경합: 기존엔 가로채기 실패 시 받는 선수가 박스에서
  // 자유롭게 소유→슛했다(코너당 슛 1.4~1.6·골 30~37.5%). 이제 마커·GK와
  // 공중볼/몸싸움/키로 경합해 걷어내기·캐칭·헤더 슛·세컨드볼로 갈린다.
  if(f.kind==="cross"){
    const land={x:f.x1,y:f.y1};
    const defs=S.teams[1-team].players.filter(q=>q.line!=="GK")
      .sort((a,b)=>dist(a,land)-dist(b,land));
    const marker=m.markedBy&&S.teams[1-team].players.includes(m.markedBy)
      ?m.markedBy:defs[0];
    const nearDefs=defs.filter(q=>dist(q,land)<9);
    const gk=S.teams[1-team].players[0];
    const gkD=dist(gk,land);
    const atkAir=(m.at.aerial||60)+(m.at.phy||60)*.35+((m.at.height||180)-180)*.5;
    const defAir=marker?((marker.at.aerial||60)+(marker.at.phy||60)*.35
      +((marker.at.height||180)-180)*.5):55;
    const crossQ=((f.from.at.cross||65)-65)*.45;
    stOf(m).aerial++; if(marker)stOf(marker).aerial++;
    // GK 캐칭/펀칭: 착지점이 가깝고 공중볼이 좋으면 나온다
    const claimP=clamp(0.34-gkD*0.028+((gk.at.aer||65)-65)*0.009-crossQ*0.006,0.02,0.62);
    if(gkD<13&&rng()<claimP){
      if(f.corner)S.cornerStats[team].gkClaim++;
      stOf(gk).saves++;S.stats.saves[1-team]++;S.claims[1-team]++;
      if(rng()<clamp(0.45+((gk.at.han||65)-65)*0.01,0.15,0.85)){
        S.msg="GK 캐칭";S.msgT=1.3;sfxLab("save");gainPossession(gk);S.decideT=1.3;
      }else{
        S.msg="GK 펀칭";S.msgT=1.3;sfxLab("save");
        const edge=defs.find(q=>q!==marker)||marker;
        if(edge)gainPossession(edge);else gainPossession(gk);
      }
      return;
    }
    const winP=clamp(0.48+(atkAir-defAir)*0.011+crossQ*0.008
      -Math.min(2,Math.max(0,nearDefs.length-1))*0.045
      -(marker&&dist(marker,land)<3.5?0.04:0),0.14,0.82);
    if(rng()<winP){
      stOf(m).aerialWon++; stOf(f.from).passOk++; S.stats.passOk[team]++;
      S.ball.owner=m;S.ball.x=m.x;S.ball.y=m.y;
      // 헤더/발리 슛으로 바로 연결 (자유 소유가 아니라 경합을 이긴 슛)
      if(rng()<0.78){ shoot(m,f.corner); return; }
      if(f.corner)S.cornerStats[team].second++;
      S.decideT=R(0.25,0.5); updatePhase(); return;
    }
    // 수비 걷어내기: 박스 밖/측면으로, 가끔 코너·스로인
    if(marker){stOf(marker).aerialWon++;stOf(marker).clears++;}
    if(f.corner)S.cornerStats[team].clear++;
    S.msg="걷어내기";S.msgT=1.2;fxRing(land.x,land.y,"148,197,255");
    const roll=rng();
    if(roll<0.16){ startCorner(team,land.y); return; }
    if(roll<0.30){ startThrow(team,land.x,Math.sign(land.y||1)*46); return; }
    const outlet=S.teams[1-team].players.filter(q=>q.line!=="GK"&&q!==marker)
      .sort((a,b)=>dist(a,land)-dist(b,land))[0]||marker;
    if(outlet)gainPossession(outlet);
    return;
  }
  // 롱볼 착지 경합: 착지점 주변 숫자와 제공권(수비/슛 능력)으로 헤더 경합
  if(f.long){
    const nearD=nearestOpp(m);
    if(nearD.d<7 && nearD.p && nearD.p.line!=="GK"){
      const myN=S.teams[team].players.filter(q=>dist(q,m)<11).length;
      const opN=S.teams[1-team].players.filter(q=>dist(q,m)<11).length;
      const winP=clamp(0.5+(myN-opN)*0.09+((m.at.aerial||60)-(nearD.p.at.aerial||60))*0.006+(m.at.shoot-nearD.p.at.defend)*0.003,0.15,0.85);
      stOf(m).aerial++;stOf(nearD.p).aerial++;
      S.msg="착지 경합";S.msgT=1.1;
      if(rng()<winP){ stOf(m).aerialWon++; }
      else { stOf(nearD.p).aerialWon++;stOf(m).turnovers++; gainPossession(nearD.p); return; }
    }
  }
  // 가로채기: 레인이 막혔고, 도착 지점에 수비수가 가까우면
  const near=nearestOpp(m);
  const muA=S.mu[team];
  const zoneAdv=Math.abs(m.y)<18?muA.c:Math.abs(m.y)>26?muA.w:0;
  const defSkill=near.p?near.p.at.defend:70;
  // 스위퍼 키퍼: 뒷공간 롱볼을 GK가 나와서 쓸어담음
  if(team===1&&cmdP(0).gkHigh>=.8&&f.long&&toTeam(0,m.x,m.y).x<30&&rng()<.4){
    S.msg="스위퍼 키퍼 처리";S.msgT=1.2;gainPossession(S.teams[0].players[0]);return;
  }
  const interceptP = f.kind==="cross"
    ? clamp(0.34-near.d*0.045-muA.w*0.06+(defSkill-70)*0.004
        -(f.from.at.pass-72)*0.003
        +(team===1?cmdP(0).fiveBack*.14:0),0.04,0.52)
    : clamp(0.29-f.lane*0.035-near.d*0.016-zoneAdv*0.07
        -(f.from.at.pass-72)*0.006+(defSkill-70)*0.004
        +Math.max(0,7-(f.pressD==null?7:f.pressD))*0.007
        +Math.max(0,(f.dist||0)-30)*0.0025,0.01,0.42); // v297 압박·긴 패스 차단 반영
  if(rng()<interceptP && near.p && near.p.line!=="GK"){
    if(Math.abs(m.y)>39 && rng()<0.55){ startThrow(team,m.x,Math.sign(m.y)*46); return; }
    S.stats.intercepts[1-team]++;stOf(near.p).intercepts++;stOf(f.from).turnovers++;S.msg="가로채기";S.msgT=1.2; sfxLab(team===0?"groan":"cheerSmall"); fxRing(near.p.x,near.p.y,team===0?"248,113,113":"96,165,250");
    gainPossession(near.p); return;
  }
  // 퍼스트 터치: 압박이 가까우면 튕겨 나갈 수 있음
  if(near.d<3.2 && rng()<clamp(0.62-m.at.drib*0.006,0.05,0.45) && near.p){
    S.msg="터치 미스 — 경합";S.msgT=1.2;stOf(m).turnovers++;
    gainPossession(rng()<0.5?m:near.p); return;
  }
  S.stats.passOk[team]++;stOf(f.from).passOk++;S.ball.owner=m; S.ball.x=m.x; S.ball.y=m.y;
  if(team===0&&f.isSwitch)S.missionT.switch++;
  m.state="shape";
  S.decideT=R(0.55,0.95); // v298 도착 후 캐리 시간 — 비행만 있고 드리블이 없던 것 보강
  updatePhase();
}

// ---------- 세트피스: 흐름을 끊지 않는 최소 구현 ----------
// 대형을 갖추는 짧은 준비(1.2~2.2초) 뒤 킥. 개수를 맞추는 게 아니라 장면이 보이게.
function startSetpiece(kind,team,x,y,msg){
  const bt0=toTeam(team,x,y);
  S.setpiece={kind,team,x,y,wait:0,slots:{},t0:kind==="throw"?1.4:kind==="goalkick"?1.8:kind==="pk"?2.4:2.2,
    t:kind==="throw"?1.4:kind==="goalkick"?1.8:
      kind==="fk"&&bt0.x<62?1.1:kind==="pk"?2.4:2.2};
  S.poss=team;S.ball.owner=null;S.ball.flight=null;
  S.ball.x=x;S.ball.y=y;S.ball.arc=0;
  S.msg=msg;S.msgT=2.0;
  for(const tm of S.teams)for(const p of tm.players){p.pressRole=0;p.state="shape";p.sx=p.x;p.sy=p.y}
  const tm=S.teams[team];
  const wide=tm.players.filter(p=>p.line!=="GK")
    .sort((a,b)=>(dist(a,{x,y})-(WIDE(a.role)?7:0))-(dist(b,{x,y})-(WIDE(b.role)?7:0)))[0];
  S.setpiece.kicker=kind==="pk"?(tm.players.filter(p=>p.line==="FW")
      .sort((a,b)=>b.at.shoot-a.at.shoot)[0]||wide)
    :kind==="goalkick"?tm.players[0]:wide;
  if(S.spCount[kind]!=null)S.spCount[kind]++;
  /* v290 슬롯 사전 배정: 매 프레임 풀을 다시 정렬하면 선수끼리 슬롯을
     바꿔 교차해 대형이 어수선해진다. 시작 순간 한 번만 정한다. */
  for(const tm2 of S.teams)for(const pl of tm2.players)
    S.setpiece.slots[pl.team+":"+pl.idx]=calcSetpieceTarget(pl);
  emitEvent(kind==="pk"?"pk":"setpiece",msg,
    kind==="corner"?"박스 대형을 갖추고 킥":kind==="pk"?"박스 밖 대기 · GK 라인":
    kind==="goalkick"?"수비 벌려 빌드업":kind==="throw"?"가까운 동료에게":
    /오프사이드/.test(msg)?"간접 프리킥 — 빠른 재개":"벽과 박스 대형");
}
function startCorner(team,shotY){
  S.stats.corners[team]++;
  const gx=team===0?98.5:1.5, gy=(shotY>=0?1:-1)*45;
  startSetpiece("corner",team,gx,gy,"코너킥");
}
function startThrow(team,x,y){
  startSetpiece("throw",team,clamp(x,4,96),Math.sign(y||1)*47.5,"스로인");
}
function startGoalKick(team,shotY){
  const w=toWorld(team,7,clamp((shotY||0)*0.35,-6,6));
  startSetpiece("goalkick",team,w.x,w.y,"골킥");
}
function startFreeKick(team,x,y,reason){
  const t=toTeam(team,x,y);
  if(reason==="오프사이드"){ startSetpiece("fk",team,clamp(x,3,97),clamp(y,-44,44),
    "오프사이드 — 간접 프리킥"); return; }
  if(t.x>84&&Math.abs(t.y)<22){ startSetpiece("pk",team,
    toWorld(team,89,0).x,0,"페널티킥 — "+reason); return; }
  startSetpiece("fk",team,clamp(x,3,97),clamp(y,-44,44),
    (t.x>62?"프리킥":"프리킥(빠른 재개)")+" — "+reason);
}
function setpieceTarget(p){
  const sp0=S.setpiece;
  const fixed=sp0&&sp0.slots?sp0.slots[p.team+":"+p.idx]:null;
  return fixed||calcSetpieceTarget(p);
}
function calcSetpieceTarget(p){
  const sp=S.setpiece, atk=p.team===sp.team;
  const pt=toTeam(p.team,p.x,p.y);
  if(p===sp.kicker){
    if(sp.kind==="corner"||sp.kind==="throw") return {x:sp.x,y:sp.y};
    const bt=toTeam(p.team,sp.x,sp.y);
    return toWorld(p.team,Math.max(bt.x-4,2),bt.y+(bt.y>0?-2:2)); // 공 뒤에서 준비
  }
  if(sp.kind==="corner"){
    const ballSide=Math.sign(toTeam(sp.team,sp.x,sp.y).y)||1; // 공격팀 좌표 기준 코너 쪽
    if(atk){
      if(p.line==="GK")return shapeTarget(p);
      // 박스 6명(니어/중앙/파/뒤) + 박스 앞 1명 + 레스트 디펜스 3명.
      // 슬롯은 코너 쪽으로 미러링 — 기존엔 코너 방향과 무관하게 고정이었다.
      const boxPool=S.teams[p.team].players.filter(q=>q!==sp.kicker&&q.line!=="GK")
        .sort((a,b)=>((b.at.aerial||60)-(a.at.aerial||60))||dist(a,sp)-dist(b,sp));
      const slots=[[89,7],[90,-3],[87,-13],[84,14],[83,1],[80,-19]]
        .map(sl=>[sl[0],sl[1]*ballSide]);
      const i=boxPool.indexOf(p);
      if(i>=0&&i<6)return toWorld(p.team,slots[i][0],slots[i][1]);
      if(i===6)return toWorld(p.team,74,-14*ballSide); // 박스 앞 세컨드볼
      return toWorld(p.team,57,clamp(p.def.in[1],-24,24));              // 레스트 디펜스
    }
    // 수비: GK는 코너 쪽으로 (기존 부호식이 원정 GK를 반대쪽으로 보냈다)
    const defBallSide=Math.sign(toTeam(p.team,sp.x,sp.y).y)||1;
    if(p.line==="GK")return toWorld(p.team,6,5*defBallSide);
    // v296 대인 마킹: 공격 박스 6명을 공중볼 순으로, 수비수도 공중볼 순으로
    // 짝지어 골 쪽(안쪽)에 붙는다. 남는 수비는 니어포스트/박스 앞/출구.
    const atkPool=S.teams[sp.team].players.filter(q=>q!==sp.kicker&&q.line!=="GK")
      .sort((a,b)=>((b.at.aerial||60)-(a.at.aerial||60))||dist(a,sp)-dist(b,sp)).slice(0,6);
    const atkSlots=[[89,7],[90,-3],[87,-13],[84,14],[83,1],[80,-19]]
      .map(sl=>[sl[0],sl[1]*ballSide]);
    const defPool=S.teams[p.team].players.filter(q=>q.line!=="GK")
      .sort((a,b)=>((b.at.aerial||60)-(a.at.aerial||60))||dist(a,sp)-dist(b,sp));
    const i=defPool.indexOf(p);
    if(i>=0&&i<atkPool.length){
      atkPool[i].markedBy=p;
      const as=atkSlots[i];
      // 공격 슬롯을 수비팀 좌표로 바꿔 골 쪽 2.6 안쪽·중앙 쪽으로 붙음
      return toWorld(p.team,100-as[0]-2.6,clamp(-as[1]*0.92,-24,24));
    }
    if(i===atkPool.length)return toWorld(p.team,9,13*defBallSide);   // 니어포스트 존
    if(i===atkPool.length+1)return toWorld(p.team,24,0);             // 박스 앞 세컨드볼
    if(i===atkPool.length+2)return toWorld(p.team,30,-18*defBallSide); // 짧은 코너/역습 출구
    return toWorld(p.team,50,p.def.out[1]);
  }
  if(sp.kind==="goalkick"){
    if(atk){
      if(p===sp.kicker)return {x:sp.x,y:sp.y};
      if(p.line==="DF")return toWorld(p.team,17,clamp(p.def.in[1]*1.55,-34,34)); // CB/풀백 벌리기
      if(p.role==="DM")return toWorld(p.team,29,p.def.in[1]*0.7);
      return toWorld(p.team,clamp(p.def.in[0]+6,0,88),p.def.in[1]);            // 전방은 출구로
    }
    if(p.line==="FW")return toWorld(p.team,70,p.def.out[1]*0.8);   // 박스 밖 압박 대기
    if(p.line==="GK")return shapeTarget(p);
    return toWorld(p.team,clamp(p.def.out[0]-4,8,80),p.def.out[1]); // 전체 후퇴
  }
  if(sp.kind==="throw"){
    if(!atk){
      const nearD=S.teams[p.team].players.filter(q=>q.line!=="GK")
        .sort((a,b)=>dist(a,sp)-dist(b,sp)).slice(0,2);
      const di=nearD.indexOf(p);
      if(di>=0)return {x:clamp(sp.x+(di?7:-7)*(sp.team===0?-1:1),3,97),
                       y:clamp(sp.y*0.82,-42,42)};                 // 받는 선수 마킹
      return shapeTarget(p);
    }
    const near=S.teams[p.team].players.filter(q=>q!==sp.kicker&&q.line!=="GK")
      .sort((a,b)=>dist(a,sp)-dist(b,sp)).slice(0,3);
    const i=near.indexOf(p);
    if(i>=0){const bt=toTeam(p.team,sp.x,sp.y);
      return toWorld(p.team,clamp(bt.x+[-6,4,10][i],2,97),clamp(bt.y*0.78, -40,40));}
    return shapeTarget(p);
  }
  if(sp.kind==="pk"){
    if(p.line==="GK"&&!atk)return toWorld(p.team,3,0);
    if(atk&&p.line==="GK")return shapeTarget(p);
    /* 박스 밖 아크 두 줄 대기 — 전원이 한 줄로 겹치지 않게 */
    const pool=S.teams[p.team].players.filter(q=>q!==sp.kicker&&q.line!=="GK");
    const i=pool.indexOf(p), row=i%2, col=Math.floor(i/2);
    return toWorld(p.team,(atk?72:28)+(atk?-row*5:row*5),
      clamp(-26+col*13+(row?6:0),-34,34));
  }
  // 프리킥
  const bt=toTeam(sp.team,sp.x,sp.y);
  const direct=bt.x>62&&Math.abs(bt.y)<30;
  if(atk){
    if(p.line==="GK")return shapeTarget(p);
    if(bt.x>62&&(p.line==="FW"||p.role==="AM"||p.role==="CM")){ // 와이드 FK도 박스 슬롯
      const slots=[[88,-7],[90,5],[85,13],[82,-15]];
      const pool=S.teams[p.team].players.filter(q=>q!==sp.kicker&&(q.line==="FW"||q.role==="AM"||q.role==="CM"));
      const i=pool.indexOf(p); if(i>=0&&slots[i])return toWorld(p.team,slots[i][0],slots[i][1]);
    }
    return shapeTarget(p);
  }
  // 수비: 벽 3~4명 (공-골문 사이), 나머지는 박스/마킹, GK 반대쪽
  if(p.line==="GK")return toWorld(p.team,5,clamp(-bt.y*0.25,-8,8));
  if(direct){
    const wall=S.teams[p.team].players.filter(q=>q.line==="MF"||q.line==="FW")
      .sort((a,b)=>dist(a,sp)-dist(b,sp)).slice(0,Math.abs(bt.y)<16?4:3);
    const i=wall.indexOf(p);
    if(i>=0){
      const gx=toWorld(sp.team,100,0);
      const dx=gx.x-sp.x,dy=gx.y-sp.y,L=Math.hypot(dx,dy)||1;
      const wx=sp.x+dx/L*10.5, wy=sp.y+dy/L*10.5;
      const px=-dy/L,py=dx/L, off=(i-(wall.length-1)/2)*3.4;
      return {x:wx+px*off,y:wy+py*off,wall:true};
    }
    if(p.line==="DF")return toWorld(p.team,14,clamp(p.def.out[1]*1.2,-26,26));
  }
  return shapeTarget(p);
}
function executeSetpiece(){
  const sp=S.setpiece;S.setpiece=null;
  const k=sp.kicker, team=sp.team, bt=toTeam(team,sp.x,sp.y);
  S.ball.x=sp.x;S.ball.y=sp.y;
  if(sp.kind==="corner"){
    S.cornerStats[team].n++;
    if(team===0&&S.clock<225/2)S.missionT.cornerFirst++;
    const inBox=S.teams[team].players.filter(p=>p!==k&&p.line!=="GK"&&toTeam(team,p.x,p.y).x>78);
    if(inBox.length){cross(k,inBox,true);S.phase="final";return}
  }
  if(sp.kind==="goalkick"){
    if(gkDistribute(k,true)){S.decideT=1.0;return}
    gainPossession(k);return;
  }
  if(sp.kind==="throw"){
    const opts=passOptions(k).filter(o=>o.d<30);
    if(opts.length){doPass(k,opts[0]);S.decideT=0.8;return}
  }
  if(sp.kind==="pk"){
    const goal=toWorld(team,100,R(-4.5,4.5));
    S.ball.flight={x0:sp.x,y0:sp.y,x1:goal.x,y1:goal.y,t:0,dur:0.32,
      from:k,to:null,kind:"shot",arcH:0.5,pk:true,quality:0.68+k.at.shoot*0.0012};
    S.stats.shots[team]++;stOf(k).shots++;S.stats.xg[team]+=S.ball.flight.quality;S.msg="PK 슛!";S.msgT=1.2;
    camPullFx("shot",{follow:k,team:team,zoom:1.95,dur:1.6,text:1});return;
  }
  if(sp.kind==="fk"&&bt.x>62){
    if(Math.abs(bt.y)<30){ // 직접 슛: 벽 위로 감아 차는 궤적
      const goal=toWorld(team,100,clamp(-bt.y*0.3,-5,5)+R(-3.5,3.5));
      const d=dist(k,goal);
      S.ball.flight={x0:sp.x,y0:sp.y,x1:goal.x,y1:goal.y,t:0,
        dur:clamp(d/42,0.55,1.1),from:k,to:null,kind:"shot",arcH:3.4,
        quality:clamp(0.34-d*0.008+k.at.shoot*0.0016,0.04,0.30)}; // v297 벽 페널티
      S.stats.shots[team]++;stOf(k).shots++;S.stats.xg[team]+=S.ball.flight.quality;S.msg="프리킥 슛!";S.msgT=1.4;return;
    }
    const inBox=S.teams[team].players.filter(p=>p!==k&&p.line!=="GK"&&toTeam(team,p.x,p.y).x>76);
    if(inBox.length){cross(k,inBox,false);S.phase="final";return}
  }
  // 빠른 재개: 가까운 동료에게
  const opts=passOptions(k);
  if(opts.length){doPass(k,opts[0]);S.decideT=0.7;return}
  gainPossession(k);
}
function gainPossession(p){
  const prev=S.poss;
  S.ball.owner=p;S.ball.flight=null;S.ball.x=p.x;S.ball.y=p.y;
  S.poss=p.team;S.decideT=R(0.35,0.8);
  if(prev!==p.team){
    S.lastPass[prev]=null; // 뺏기면 도움/키패스 소거
    S.stats.turnovers[prev]++;
    S.counterPressT[prev]=2.6; // 잃은 팀의 카운터프레스 창 (게겐프레싱)
    S.transT=2.6;               // 전환 국면: 양 팀 trans 대형
    S.phase="trans";
    const cp=cmdP(p.team);
    if(cp.counter>0){ // 압박 후 역습: 탈취 즉시 최전방이 뒷공간으로 출발
      S.decideT=Math.min(S.decideT,.3);
      const fw=S.teams[p.team].players.filter(q=>q.line==="FW"&&q!==p)
        .sort((a,b)=>b.at.pace-a.at.pace)[0];
      if(fw){fw.state="run";fw.stateT=2.2;
        const ft=toTeam(p.team,fw.x,fw.y);
        fw.runTo=toWorld(p.team,clamp(ft.x+24,0,95),clamp(ft.y*.5,-30,30));}
      if(p.team===0){S.msg="역습!";S.msgT=1.1;}
    }
  }
  updatePhase();
}
function updatePhase(){
  const o=S.ball.owner; if(!o) return;
  const ot=toTeam(o.team,o.x,o.y);
  if(S.transT>0){S.phase="trans";return}
  S.phase = ot.x<38?"build":ot.x<70?"progress":"final";
}

// ---------- 침투 런 배정 (개인 타이밍) ----------
function maybeRun(dt){
  S.runTimer-=dt; if(S.runTimer>0) return;
  const rp=cmdP(S.poss);
  S.runTimer=R(1.4,3.0)*(1-S.mu[S.poss].f*0.25)/rp.run;
  if(S.phase==="build"&&rp.run<1.4) return;
  const tm=S.teams[S.poss];
  const runners=tm.players.filter(p=>p.state==="run").length;
  if(runners>=(rp.run>=1.45?3:2)) return;
  const cands=tm.players.filter(p=>
    (p.line==="FW"||WIDE(p.role)||p.role==="CM"||p.role==="AM") && p!==S.ball.owner && p.state==="shape");
  if(!cands.length) return;
  // 성향 가중 추첨: 침투형이 훨씬 자주, 자리수형은 거의 안 뜀
  const wOf=p=>{const t=p.tend.type;
    return (t==="run"?4.2:t==="dribble"?2.2:t==="width"?1.8:t==="target"?1.6:
            t==="link"?1.1:t==="hold"?0.25:1)*(0.4+p.tend.k)};
  let tot=0; for(const c of cands)tot+=wOf(c);
  let pick=rng()*tot,p=cands[0];
  for(const c of cands){pick-=wOf(c);if(pick<=0){p=c;break}}
  // 연계형은 침투 대신 내려받아 연결하러 움직임
  if(p.tend.type==="link"&&rng()<0.65){
    const pt0=toTeam(p.team,p.x,p.y);
    p.state="run";p.stateT=R(1.2,1.9);
    p.runTo=toWorld(p.team,clamp(pt0.x-R(6,11),0,95),
                    clamp(pt0.y+(pt0.y>0?-1:1)*R(4,10),-44,44));
    return;
  }
  const pt=toTeam(p.team,p.x,p.y);
  // 오프사이드 라인 어깨: 상대 최종 수비 라인 근처까지
  const oppDF=S.teams[1-p.team].players.filter(q=>q.line==="DF");
  const lineX=Math.max(...oppDF.map(q=>toTeam(p.team,q.x,q.y).x),60);
  p.state="run"; p.stateT=R(1.6,2.6);
  p.runTo=toWorld(p.team,clamp(Math.min(pt.x+R(14,24)+(p.tend.type==="run"?7*p.tend.k:0),lineX+R(-1.2,1.4)+(p.tend.type==="run"?0.6:0)),0,96),
                  clamp(pt.y+(pt.y>0?-1:1)*R(0,10),-44,44));
}

// ---------- 선수 이동 (조향 + 분리 + 가속/방향 프로필) ----------
function movePlayer(p,dt){
  let target, maxSpeed;
  const owner=S.ball.owner;
  if(p===owner){
    // 드리블: 앞 공간으로, 압박 오면 측면/안쪽으로 꺾기
    const pt=toTeam(p.team,p.x,p.y);
    const near=nearestOpp(p);
    let ty=pt.y;
    if(near.p && near.d<10){
      const nt=toTeam(p.team,near.p.x,near.p.y);
      ty=clamp(pt.y+(pt.y>=nt.y?1:-1)*12,-42,42);
    }
    if(S.phase==="final") ty=lerp(ty,0,0.35); // 골 쪽으로 좁히기
    target=toWorld(p.team,clamp(pt.x+15,0,96),ty);
    maxSpeed=8.6;
  }else if(S.setpiece){
    target=setpieceTarget(p);
    maxSpeed=dist(p,target)>14?17:8.5;
  }else if(p.state==="run" && p.runTo){
    target=p.runTo; maxSpeed=11.5;
  }else if(p.pressRole===1 && owner){
    // 압박: 공이 아니라 캐리어의 진행 경로를 막는 각도로 접근
    const ot=toTeam(owner.team,owner.x,owner.y);
    target=toWorld(owner.team,clamp(ot.x+4.5,0,100),ot.y*0.92);
    maxSpeed=(S.pressTrigger?11.8:9.6)*(1+clamp(cmdP(p.team).press,-.5,2)*.07)
      *(p.tend.type==="press"?1+0.14*p.tend.k:1);
  }else if(p.pressRole===2 && owner){
    const gk=S.teams[p.team].players[0];
    target={x:lerp(owner.x,gk.x,0.38),y:lerp(owner.y,gk.y,0.38)};
    maxSpeed=9.8;
  }else if(S.ball.flight && S.ball.flight.to===p){
    target={x:S.ball.flight.x1,y:S.ball.flight.y1}; maxSpeed=10.5;
  }else if(S.ball.flight && S.ball.flight.kind==="cross"
      && p.team!==S.ball.flight.from.team){
    // 크로스 비행 중 수비: 마커·가까운 수비·GK가 착지점으로 붙는다.
    // 기존엔 대형 목표로 흩어져 박스가 비어 보였다.
    const land={x:S.ball.flight.x1,y:S.ball.flight.y1};
    const isMarker=S.ball.flight.to&&S.ball.flight.to.markedBy===p;
    if(p.line==="GK"){target={x:lerp(p.x,land.x,0.55),y:lerp(p.y,land.y,0.55)};maxSpeed=9.5;}
    else if(isMarker||dist(p,land)<16){
      const gk=S.teams[p.team].players[0];
      target={x:lerp(land.x,gk.x,0.14),y:lerp(land.y,gk.y,0.14)};maxSpeed=11.4;
    }else{target=shapeTarget(p);maxSpeed=8.8;}
  }else{
    target=shapeTarget(p);
    const d=dist(p,target);
    maxSpeed=d>16?10.8:d>7?7.6:4.6;   // 멀면 전력, 가까우면 조깅/대기
    // v289 대인 마킹: 원톱 봉쇄/에이스 마킹 대상을 전담 1명이 따라붙음
    if(p.team===0&&S.poss===1&&p.line!=="GK"){
      const hp=cmdP(0);
      const markT=hp.aceMark>0?CMD.aceTarget:(hp.isolate>0?CMD.isolateTarget:null);
      if(markT&&CMD.markMan===p){
        const gk=S.teams[0].players[0];
        target={x:lerp(markT.x,gk.x,.16),y:lerp(markT.y,gk.y,.16)};
        maxSpeed=11.2;
      }
    }
    // 마킹: 자기 구역에 상대가 들어오면 대형과 상대 사이로
    if(S.poss!==p.team && p.line!=="GK"){
      let best=null,bd=15;
      for(const q of S.teams[1-p.team].players){
        if(q===owner||q.line==="GK")continue;
        const dd=dist(p,q); if(dd<bd){bd=dd;best=q}
      }
      if(best && !S.teams[p.team].players.some(q=>q!==p&&q.line!=="GK"&&dist(q,best)<dist(p,best)-0.5)){
        const gk=S.teams[p.team].players[0];
        const tight=clamp(0.34+p.at.defend*0.004+cmdP(p.team).mark*.22,0,.92); // 마킹 강도
        target={x:lerp(target.x,lerp(best.x,gk.x,0.22),tight),
                y:lerp(target.y,lerp(best.y,gk.y,0.22),tight)};
        maxSpeed=Math.max(maxSpeed,8.8);
      }
    }
  }
  // 개인 능력치: 속도(pace), 체력 저하(stamina — 후반일수록 느려짐)
  const stamF=1-clamp(S.clock/225,0,1)*(100-p.at.stamina)/100*0.30
    *clamp(cmdP(p.team).stamina,.4,1.2); // v297 후반 저하 실효+카드 연결
  maxSpeed*= (0.60+p.at.pace*0.0058)*stamF*cmdP(p.team).speed
    *(p.jokerSub&&buffOn("jokersub")?1.06:1); // 템포/조커 카드 속도
  if(p===owner) maxSpeed*=0.74+p.at.drib*0.0042; // 드리블 중 감속은 기술로 상쇄
  if(p.sx===undefined){p.sx=target.x;p.sy=target.y}
  const live=p===owner||p.pressRole===1||p.state==="run";
  const sm=live||S.setpiece?1:0.055; // 대형 전환은 부드럽게, 세트피스는 목표 직행
  p.sx+=(target.x-p.sx)*sm; p.sy+=(target.y-p.sy)*sm;
  target={x:p.sx,y:p.sy};
  p.tx=target.x;p.ty=target.y;
  // 조향: 도착 감속 + 가속 한계 + 방향 전환 한계
  const dx=target.x-p.x, dy=target.y-p.y, d=Math.hypot(dx,dy);
  const want=d<0.4?0:Math.min(maxSpeed, d*1.15+1.2);
  let dvx=(d>0.01?dx/d*want:0)-p.vx, dvy=(d>0.01?dy/d*want:0)-p.vy;
  const accel=(11+p.at.pace*0.17+p.at.drib*0.08);
  const dv=Math.hypot(dvx,dvy), maxDv=accel*dt;
  if(dv>maxDv){dvx*=maxDv/dv;dvy*=maxDv/dv}
  p.vx+=dvx;p.vy+=dvy;
  // 분리(separation): 동료와 너무 가까우면 밀어냄
  for(const q of S.teams[p.team].players){
    if(q===p)continue;
    const sx=p.x-q.x, sy=p.y-q.y, sd=Math.hypot(sx,sy);
    const sepR=S.setpiece?4.2:6.2;
    if(sd>0.01&&sd<sepR){p.vx+=sx/sd*(sepR-sd)*2.6*dt;p.vy+=sy/sd*(sepR-sd)*2.6*dt}
  }
  p.x=clamp(p.x+p.vx*dt,1,99); p.y=clamp(p.y+p.vy*dt,-47,47);
  const sp=Math.hypot(p.vx,p.vy);
  if(sp>0.8){
    const wantHead=Math.atan2(p.vy,p.vx);
    let dh=wantHead-p.head;
    while(dh>Math.PI)dh-=2*Math.PI; while(dh<-Math.PI)dh+=2*Math.PI;
    const turn=1.9+p.at.drib*0.042; p.head+=clamp(dh,-turn*dt,turn*dt);
  }
  if(p.stateT>0){p.stateT-=dt;if(p.stateT<=0&&p.state!=="shape")p.state="shape"}
  if(p.cutbackT>0)p.cutbackT-=dt;
}

// ---------- v290 경고/퇴장 + 대형 재편 ----------
// 반칙 접촉 강도로만 카드가 나온다. 퇴장하면 빠진 자리를 한 명이 메워
// 수적 열세가 대형 그림으로 보인다(10명 대형). GK는 퇴장 없이 경고만.
function reshapeAfterRed(team,sent){
  const tm=S.teams[team];
  const donorLine=sent.line==="DF"?"MF":sent.line==="MF"?"FW":"MF";
  const donor=tm.players.filter(q=>q.line===donorLine&&q.line!=="GK")
    .sort((a,b)=>dist(a,sent)-dist(b,sent))[0]
    ||tm.players.filter(q=>q.line!=="GK"&&q.line!==sent.line)[0];
  if(donor){donor.def=sent.def;donor.role=sent.role;donor.line=sent.line;
    donor.state="shape";donor.sx=donor.x;donor.sy=donor.y;}
  return donor;
}
function sendOff(p,reason){
  const tm=S.teams[p.team], i=tm.players.indexOf(p);
  if(i<0)return;
  tm.players.splice(i,1);
  S.sentOff.push(p);
  S.cautions.push({min:Math.max(1,Math.round(S.clock/225*90)),
    half:S.clock<225/2?0:1,
    side:p.team===0?"home":"away",name:p.name||p.role,type:"red",reason});
  const donor=reshapeAfterRed(p.team,p);
  if(p.team===0&&CMD){
    const rec=CMD.played.filter(r=>r.id===p.id&&r.outMin==null)[0];
    if(rec){rec.outMin=Math.round(S.clock/225*90);rec.sentOff=true;
      rec.statSnap=Object.assign({},stOf(p));}
    pickMarkTargets();
  }
  S.msg="퇴장! "+(p.name||p.role);S.msgT=3;
  emitEvent("red","퇴장 — "+(p.name||p.role),
    reason+" · "+tm.players.length+"명으로 재편"+(donor?" ("+donor.name+" 자리 이동)":""));
}
function foulCard(d,reason,severity){
  if(d.line==="GK")return false;
  const straight=severity>0.85&&rng()<0.10;
  const yellowP=reason==="전술 파울"?0.55:reason==="등 뒤 반칙"?0.38:0.24;
  if(straight){sendOff(d,reason);return true;}
  if(rng()<yellowP){
    d.yellows=(d.yellows||0)+1;
    S.cautions.push({min:Math.max(1,Math.round(S.clock/225*90)),
      half:S.clock<225/2?0:1,
      side:d.team===0?"home":"away",name:d.name||d.role,
      type:d.yellows>=2?"red":"yellow",reason});
    if(d.yellows>=2){sendOff(d,"경고 누적");return true;}
    S.msg="경고 — "+(d.name||d.role);S.msgT=2;
    emitEvent("yellow","경고 — "+(d.name||d.role),reason);
  }
  return false;
}

// 태클: 압박자가 붙으면 공간/각도로 경합
// 반칙은 접촉 상황에서만: 늦은 태클(빠르게 뒤에서), 등 뒤 압박, 전술 파울(역습 저지).
// 태클 능력이 높을수록 깨끗하고, 드리블이 좋을수록 반칙을 얻어낸다.
function tackleCheck(dt){
  const owner=S.ball.owner; if(!owner||owner.line==="GK")return;
  for(const d of S.teams[1-owner.team].players){
    if(d.pressRole!==1)continue;
    const dd=dist(d,owner);
    if(dd>=2.6)continue;
    const dSpeed=Math.hypot(d.vx,d.vy);
    const behind=Math.cos(Math.atan2(owner.y-d.y,owner.x-d.x)-owner.head)<-0.25;
    const ot=toTeam(owner.team,owner.x,owner.y);
    const counter=S.transT>0&&ot.x>42&&ot.x<76;
    // 전술 파울: 역습이 열렸을 때 중원에서 끊기
    if(counter && rng()<dt*0.55){
      S.stats.fouls[1-owner.team]++;stOf(d).fouls++;
      const ox=owner.x,oy=owner.y;foulCard(d,"전술 파울",0.5);
      startFreeKick(owner.team,ox,oy,"전술 파울");return;
    }
    if(rng()>=dt*(1.15+clamp(cmdP(d.team).press,-.5,2)*.45
      +(d.tend.type==="press"?0.9*d.tend.k:0)-(d.tend.type==="hold"?0.4*d.tend.k:0)))continue;
    const shield=Math.cos(d.head-owner.head);
    const cleanP=clamp(0.59-shield*0.14+(d.at.tackle-owner.at.drib)*0.009,0.12,0.88);
    if(rng()<cleanP){
      S.stats.tackles[d.team]++;stOf(d).tackles++;S.msg="태클 성공";S.msgT=1.2; sfxLab("tackle"); fxRing(d.x,d.y,"251,191,36");gainPossession(d);return;
    }
    // 실패: 늦은 태클/등 뒤 접촉이면 반칙, 아니면 제쳐짐
    const foulP=clamp(0.20+(behind?0.34:0)+(dSpeed>9.5?0.22:0)
      -(d.at.tackle-72)*0.007+(owner.at.drib-74)*0.005
      +(d.tend.type==="press"?0.10*d.tend.k:0),0.05,0.8);
    if(rng()<foulP){
      S.stats.fouls[1-owner.team]++;stOf(d).fouls++;
      const ox=owner.x,oy=owner.y,rsn=behind?"등 뒤 반칙":"늦은 태클";
      foulCard(d,rsn,(behind?0.55:0.3)+(dSpeed>10.5?0.35:0));
      startFreeKick(owner.team,ox,oy,rsn);
      return;
    }
    d.pressRole=0;d.state="shape";
    owner.state="dribble";owner.stateT=0.8;S.decideT=Math.max(S.decideT,0.5);
  }
}

// ---------- 메인 스텝 ----------
function step(dt){
  if(S.freezeT>0){ S.freezeT-=dt; if(S.msgT>0)S.msgT-=dt; return; } // 골 세리머니: 시계 정지
  S.t+=dt;S.clock+=dt;
  if(CMD){ // v289 카드 지속/모멘텀/파라미터 갱신
    let changed=false;
    for(const b of CMD.buffs){b.left-=dt;if(b.left<=0)changed=true;}
    if(changed)CMD.buffs=CMD.buffs.filter(b=>b.left>0);
    CMD.momentum=clamp(CMD.momentum+dt*(S.poss===0?.62:.42)
      +(buffOn("tikitaka")?.35*dt:0),0,100);
    recomputeParams();
    if(typeof autoCardTick==="function")autoCardTick(dt);
    cardHintTick(dt);
  }
  if(S.msgT>0)S.msgT-=dt;
  if(S.trapT>0)S.trapT-=dt;
  if(S.longCd>0)S.longCd-=dt;
  S.counterPressT[0]=Math.max(0,S.counterPressT[0]-dt);
  S.counterPressT[1]=Math.max(0,S.counterPressT[1]-dt);
  if(S.setpiece){
    const sp=S.setpiece; sp.t-=dt; sp.wait=(sp.wait||0)+dt;
    for(const tm of S.teams)for(const p of tm.players)movePlayer(p,dt);
    S.ball.x=sp.x;S.ball.y=sp.y;S.ball.arc=0;
    // 킥 게이트: 키커가 공에 도착하고(코너는 양 팀 박스 인원까지) 차게 한다.
    // 고정 시간에 차면 키커 없는 코너/대형 미완성 장면이 된다(v287 녹화).
    const kickerArrived=!sp.kicker||dist(sp.kicker,sp)<
      (sp.kind==="corner"||sp.kind==="throw"?2.6:5.2);
    let boxReady=true;
    const atkBox=S.teams[sp.team].players.filter(q=>toTeam(sp.team,q.x,q.y).x>76).length;
    const defBox=S.teams[1-sp.team].players.filter(q=>toTeam(sp.team,q.x,q.y).x>76).length;
    if(sp.kind==="corner")boxReady=(atkBox-(toTeam(sp.team,sp.x,sp.y).x>76?1:0))>=5&&defBox>=5; // 키커 제외 5명
    else if(sp.kind==="fk"){
      const bt=toTeam(sp.team,sp.x,sp.y);
      if(bt.x>62&&Math.abs(bt.y)<30){
        const wall=S.teams[1-sp.team].players.filter(q=>{
          const sl=sp.slots[q.team+":"+q.idx];return sl&&sl.wall;});
        const wallIn=wall.filter(q=>dist(q,sp.slots[q.team+":"+q.idx])<4).length;
        boxReady=wallIn>=Math.min(3,wall.length)&&atkBox>=2;
      }else if(bt.x>62)boxReady=atkBox>=3&&defBox>=3;
    }
    else if(sp.kind==="pk"){
      const atkOut=S.teams[sp.team].players.every(q=>q===sp.kicker||q.line==="GK"
        ||toTeam(sp.team,q.x,q.y).x<83);
      const defOut=S.teams[1-sp.team].players.every(q=>q.line==="GK"
        ||toTeam(q.team,q.x,q.y).x>17);
      const gk=S.teams[1-sp.team].players[0];
      boxReady=atkOut&&defOut&&toTeam(gk.team,gk.x,gk.y).x<8;
    }
    else if(sp.kind==="throw"){
      boxReady=S.teams[sp.team].players.filter(q=>q!==sp.kicker&&dist(q,sp)<20).length>=2;
    }
    else if(sp.kind==="goalkick"){
      const spread=S.teams[sp.team].players.filter(q=>q.line==="DF"
        &&toTeam(sp.team,q.x,q.y).x<34).length;
      const intruders=S.teams[1-sp.team].players.filter(q=>
        toTeam(sp.team,q.x,q.y).x<18).length;
      boxReady=spread>=3&&intruders<=1;
    }
    sp.ready=!!(kickerArrived&&boxReady);
    if(sp.ready&&sp.readyWait==null)sp.readyWait=Math.round(sp.wait*10)/10;
    if(((kickerArrived&&boxReady)&&sp.wait>=Math.min(sp.t0||2.2,1.1))||sp.wait>5.6)executeSetpiece(); // 준비되면 조기 킥
    return;
  }
  if(S.transT>0){S.transT-=dt;if(S.transT<=0)updatePhase()}
  S.stats.possT[S.poss]+=dt;
  if(S.ball.flight)S.ballTime.flight+=dt; else if(S.ball.owner)S.ballTime.carry+=dt; // v298 계측
  assignPress();
  maybeRun(dt);
  if(S.ball.flight){
    const f=S.ball.flight; f.t+=dt/f.dur;
    const t=Math.min(f.t,1);
    S.ball.x=lerp(f.x0,f.x1,t); S.ball.y=lerp(f.y0,f.y1,t);
    S.ball.arc=Math.sin(t*Math.PI)*(f.arcH||0);
    if(f.t>=1){const ff=f;S.ball.flight=null;arriveBall(ff)}
  }else if(S.ball.owner){
    const o=S.ball.owner;
    S.ball.x=o.x+Math.cos(o.head)*1.7; S.ball.y=o.y+Math.sin(o.head)*1.7;
    S.ball.arc=0;
    S.decideT-=dt;
    if(S.decideT<=0)decide();
    tackleCheck(dt);
  }
  for(const tm of S.teams)for(const p of tm.players)movePlayer(p,dt);
  updatePhase();
}

// ---------- 지표 ----------
function teamMetrics(tm){
  const ps=tm.players.filter(p=>p.line!=="GK");
  const ys=ps.map(p=>p.y), xs=ps.map(p=>p.x);
  return {width:Math.max(...ys)-Math.min(...ys),
          depth:Math.max(...xs)-Math.min(...xs)};
}
function centralCount(){
  let n=0;
  for(const tm of S.teams)for(const p of tm.players)
    if(p.line!=="GK"&&Math.abs(p.y)<16&&p.x>32&&p.x<68)n++;
  return n;
}

// ---------- 렌더: 사선 뷰 (본 게임과 같은 방식) ----------
// 본 게임: 월드 45° 회전 + 세로 눌림(전체 0.54 / 줌 0.80), 다이아몬드 피치.
// 실험장 월드(x 공격축 0~100, y 폭 -50~50)를 본 게임 월드(wx 폭 0~100,
// wy 공격축 0~120)로 바꿔 같은 투영을 쓴다. 평면 뷰 없음. 전체/줌 두 가지만.
let cv=null,ctx=null;
let showShape=false,showLabel=false,showTend=false,showFace=true,camMode="full";
let cam={x:50,y:0}; // 줌 카메라 중심(월드), 공을 부드럽게 추적
// 카메라 당김+말풍선 (2027-01-01, cam-bubble 브랜치): 표시 레이어만.
// 빅찬스(돌파/슛/골)만 트리거, 판정·좌표·rng 불변, ×4·스킵에선 생략.
let camPull={env:0,zoom:1};
function resize(){
  const r=(cv.parentElement||cv).getBoundingClientRect();
  const dpr=Math.min(devicePixelRatio||1,2);
  cv.width=r.width*dpr;cv.height=r.height*dpr;
}

const CA=Math.cos(Math.PI/4),SA=Math.sin(Math.PI/4);
function isoParams(){
  const W=cv.width,H=cv.height;
  const baseTilt=camMode==="full"?0.54:0.80;
  const tilt=baseTilt+(0.76-baseTilt)*camPull.env; // 당길 때 살짝 세워 클로즈업 느낌
  const extW=120*CA+100*SA, extH=(120*SA+100*CA)*tilt;
  let k=Math.min(W*0.995/extW,H*0.985/extH);
  if(camMode==="zoom")k*=1.68;
  k*=camPull.zoom;
  // 본 게임 v267 가로 스트레치: 높이 제한으로 남는 좌우 여백을 피치가 쓰게
  const stretch=Math.max(1,Math.min(1.28,(W*0.995)/Math.max(1,extW*k)));
  return {W,H,tilt,k,stretch,cx:W/2,cy:H/2};
}
// 월드(x 공격 0~100, y 폭 -50~50) -> 화면. s=원근 크기 배율
function P(v,x,y){
  const wx=y+50, wy=x*1.2;               // 본 게임 월드 좌표로 변환
  const dx=wx-50, dy=wy-60;
  const u=(-dy*CA+dx*SA)*v.k*v.stretch;
  const vv=(dy*SA+dx*CA)*v.k*v.tilt;
  const n=dy/120;
  return {x:v.cx+u,y:v.cy+vv,s:1+n*0.16};
}
function quad(v,x0,y0,x1,y1,fill){
  const a=P(v,x0,y0),b=P(v,x1,y0),c=P(v,x1,y1),d=P(v,x0,y1);
  ctx.fillStyle=fill;ctx.beginPath();
  ctx.moveTo(a.x,a.y);ctx.lineTo(b.x,b.y);ctx.lineTo(c.x,c.y);ctx.lineTo(d.x,d.y);
  ctx.closePath();ctx.fill();
}
function line(v,x0,y0,x1,y1){
  const a=P(v,x0,y0),b=P(v,x1,y1);
  ctx.beginPath();ctx.moveTo(a.x,a.y);ctx.lineTo(b.x,b.y);ctx.stroke();
}

// ---------- v291 경기장: 관중석·광고판·골대·조명 ----------
// 그림판 같던 다이아몬드 피치를 구장으로. 전부 월드 좌표라 전체/줌 공통.
// 관중 점은 결정적 해시 그리드(프레임마다 흔들리지 않음), 성능 위해 간격 조절.
function hash2(a,b){let h=Math.sin(a*127.1+b*311.7)*43758.5453;return h-Math.floor(h)}
function ringQuad(v,d,fill){ // 피치 둘레 d만큼 확장한 링(4변)
  quad(v,-d,-50-d,100+d,-50); quad(v,-d,50,100+d,50+d);
  quad(v,-d,-50,0,50);      quad(v,100,-50,100+d,50);
  ctx.fillStyle=fill;
}
function drawStadium(v,W,H){
  // 밤하늘 그라데이션 + 조명 글로우
  const sky=ctx.createLinearGradient(0,0,0,H);
  sky.addColorStop(0,"#0a1628");sky.addColorStop(0.55,"#0d2136");sky.addColorStop(1,"#081410");
  ctx.fillStyle=sky;ctx.fillRect(0,0,W,H);
  for(const [gx,gy] of [[0.08,0.05],[0.92,0.05],[0.5,-0.1]]){
    const rg=ctx.createRadialGradient(W*gx,H*gy,0,W*gx,H*gy,W*0.42);
    rg.addColorStop(0,"rgba(190,220,255,0.20)");rg.addColorStop(1,"rgba(190,220,255,0)");
    ctx.fillStyle=rg;ctx.fillRect(0,0,W,H);
  }
  // 관중석 단(티어): 바깥으로 갈수록 어둡고 높게
  const tiers=[[26,"#16283f"],[20,"#1b3050"],[14.5,"#213a5e"],[9.5,"#27436b"]];
  for(const [d,col] of tiers){ctx.fillStyle=col;
    quad(v,-d,-50-d,100+d,-50,col);quad(v,-d,50,100+d,50+d,col);
    quad(v,-d,-50,0,50,col);quad(v,100,-50,100+d,50,col);}
  // 지붕 림 + 난간선
  ctx.strokeStyle="rgba(148,197,255,0.5)";ctx.lineWidth=Math.max(1.2,v.k*0.3);
  line(v,-26,-76,126,-76);line(v,126,-76,126,76);line(v,126,76,-26,76);line(v,-26,76,-26,-76);
  ctx.strokeStyle="rgba(255,255,255,0.16)";ctx.lineWidth=1;
  for(const d of [9.5,14.5,20]){line(v,-d,-50-d,100+d,-50-d);line(v,-d,50+d,100+d,50+d);
    line(v,-d,-50-d,-d,50+d);line(v,100+d,-50-d,100+d,50+d);}
  // 관중 점: 링 영역만, 홈/원정 끝단은 팀 색 비중
  const step=camMode==="zoom"?2.1:2.7, dotR=Math.max(0.9,v.k*0.30);
  const pal=["#d7dee9","#9fb4cc","#e8c39a","#7d93b2","#c7d2e0","#5f7896"];
  for(let x=-25;x<126;x+=step)for(let y=-75;y<76;y+=step){
    if(x>-8.5&&x<108.5&&y>-58.5&&y<58.5)continue;      // 피치+광고판 안쪽 제외
    const h1=hash2(x,y); if(h1<0.16)continue;            // 빈 좌석
    const q=P(v,x+(h1-0.5)*1.6,y+(hash2(y,x)-0.5)*1.6);
    if(pres&&pres.fx&&pres.fx.goalT>0)q.y-=Math.abs(Math.sin(performance.now()/95+h1*9))*3.2*Math.min(1,pres.fx.goalT);
    if(q.x<-6||q.x>W+6||q.y<-6||q.y>H+6)continue;
    let col=pal[(h1*997|0)%pal.length];
    const h2=hash2(x*3,y*3);
    if(x<-9&&h2<0.42)col="#3b82f6"; else if(x>109&&h2<0.42)col="#ef4444";
    else if(h2>0.93)col="#facc15";
    ctx.fillStyle=col;ctx.globalAlpha=0.55+h1*0.45;
    ctx.beginPath();ctx.arc(q.x,q.y,dotR*(0.8+h2*0.5),0,7);ctx.fill();
  }
  ctx.globalAlpha=1;
  // 광고판: 양 사이드 + 양 끝, 보드마다 색/문구 교대
  const boards=[["#0ea5e9","꼬마일레븐 FC"],["#f8fafc","DOT SOCCER"],["#f59e0b","감독 패스"],
    ["#22c55e","꼬마일레븐"],["#1e3a8a","LITTLE ELEVEN"],["#e2e8f0","시즌 개막"]];
  function board(x0,y0,x1,y1,i){
    const [bg,txt]=boards[i%boards.length];
    quad(v,x0,y0,x1,y1,bg);
    const a=P(v,x0,y0),b=P(v,x1,y1);
    const ang=Math.atan2(b.y-a.y,b.x-a.x);
    if(Math.abs(ang)>Math.PI/2)return; // 뒤집힌 쪽은 문구 생략(색만)
    ctx.save();ctx.translate((a.x+b.x)/2,(a.y+b.y)/2);ctx.rotate(ang);
    ctx.fillStyle=bg==="#f8fafc"||bg==="#e2e8f0"?"#0f2a4a":"#ffffff";
    ctx.font=`800 ${Math.max(7,v.k*2.0)}px sans-serif`;
    ctx.textAlign="center";ctx.textBaseline="middle";
    ctx.fillText(txt,0,0);ctx.restore();ctx.textBaseline="alphabetic";
  }
  for(let i=0;i<8;i++){const x0=i*12.5;
    board(x0,-56.5,x0+12.5,-53.2,i); board(x0,53.2,x0+12.5,56.5,i+3);}
  for(let i=0;i<6;i++){const y0=-50+i*16.7;
    board(-6.5,y0,-3.2,y0+16.7,i+1); board(103.2,y0,106.5,y0+16.7,i+4);}
  // 조명탑 4개: 기둥 + 헤드 + 글로우
  for(const [lx,ly] of [[-17,-63],[117,-63],[-17,63],[117,63]]){
    const base=P(v,lx,ly), topY=base.y-v.k*17;
    const rg=ctx.createRadialGradient(base.x,topY,0,base.x,topY,v.k*13);
    rg.addColorStop(0,"rgba(220,238,255,0.55)");rg.addColorStop(1,"rgba(220,238,255,0)");
    ctx.fillStyle=rg;ctx.beginPath();ctx.arc(base.x,topY,v.k*13,0,7);ctx.fill();
    ctx.strokeStyle="#94a3b8";ctx.lineWidth=Math.max(1.4,v.k*0.4);
    ctx.beginPath();ctx.moveTo(base.x,base.y);ctx.lineTo(base.x,topY);ctx.stroke();
    ctx.fillStyle="#e8f2ff";
    const hw=v.k*3.4,hh=v.k*1.9;
    ctx.beginPath();ctx.roundRect(base.x-hw/2,topY-hh/2,hw,hh,2);ctx.fill();
    ctx.fillStyle="#fff7cc";
    for(let r=0;r<2;r++)for(let c=0;c<4;c++){
      ctx.beginPath();ctx.arc(base.x-hw/2+hw*(c+0.5)/4,topY-hh/2+hh*(r+0.5)/2,Math.max(0.8,v.k*0.32),0,7);ctx.fill();}
  }
}
function drawGoal(v,gx){
  const dir=gx===0?1:-1, gh=v.k*5.2; // 골 높이(px)
  const p1=P(v,gx,-6),p2=P(v,gx,6);
  const bulge=(pres&&pres.fx&&pres.fx.netT>0&&pres.fx.netGx===gx)
    ?Math.sin(pres.fx.netT*Math.PI)*2.2:0;
  const b1=P(v,gx-dir*(3.2+bulge),-6),b2=P(v,gx-dir*(3.2+bulge),6); // 그물 뒷면
  // 그물 상자: 뒷면 + 윗면 + 옆면, 메시 라인
  ctx.fillStyle="rgba(226,240,255,0.13)";
  ctx.beginPath();ctx.moveTo(b1.x,b1.y);ctx.lineTo(b2.x,b2.y);
  ctx.lineTo(b2.x,b2.y-gh*0.82);ctx.lineTo(b1.x,b1.y-gh*0.82);ctx.closePath();ctx.fill();
  ctx.strokeStyle="rgba(255,255,255,0.4)";ctx.lineWidth=1;
  for(let i=0;i<=6;i++){const t=i/6;
    const bx=b1.x+(b2.x-b1.x)*t,by=b1.y+(b2.y-b1.y)*t;
    ctx.beginPath();ctx.moveTo(bx,by);ctx.lineTo(bx,by-gh*0.82);ctx.stroke();
    const fx=p1.x+(p2.x-p1.x)*t,fy=p1.y+(p2.y-p1.y)*t;
    ctx.beginPath();ctx.moveTo(fx,fy-gh);ctx.lineTo(bx,by-gh*0.82);ctx.stroke();}
  for(let i=1;i<4;i++){const t=i/4;
    ctx.beginPath();ctx.moveTo(b1.x,b1.y-gh*0.82*t);ctx.lineTo(b2.x,b2.y-gh*0.82*t);ctx.stroke();}
  // 포스트+크로스바: 그림자 후 흰색 굵게
  for(const [ox,oy,col,w] of [[1.5,1.5,"rgba(0,0,0,0.45)",Math.max(2.6,v.k*0.62)],
                              [0,0,"#ffffff",Math.max(2.2,v.k*0.5)]]){
    ctx.strokeStyle=col;ctx.lineWidth=w;ctx.lineCap="round";
    ctx.beginPath();
    ctx.moveTo(p1.x+ox,p1.y+oy);ctx.lineTo(p1.x+ox,p1.y-gh+oy);
    ctx.lineTo(p2.x+ox,p2.y-gh+oy);ctx.lineTo(p2.x+ox,p2.y+oy);ctx.stroke();
    ctx.beginPath();ctx.moveTo(p1.x+ox,p1.y-gh+oy);ctx.lineTo(b1.x+ox,b1.y-gh*0.82+oy);
    ctx.moveTo(p2.x+ox,p2.y-gh+oy);ctx.lineTo(b2.x+ox,b2.y-gh*0.82+oy);ctx.stroke();
  }
  ctx.lineCap="butt";
}
function draw(){
  // 카메라 당김 엔벨로프(실시간): 빠르게 들어오고 천천히 복귀
  const cf=(pres&&pres.fx&&pres.fx.camFx)||null;
  if(cf&&cf.t<cf.dur){
    const u=cf.t/cf.dur;
    camPull.env=u<0.22?u/0.22:u>0.68?Math.max(0,(1-u)/0.32):1;
    camPull.env=camPull.env*camPull.env*(3-2*camPull.env);
  }else camPull.env=0;
  const maxZoom=camMode==="zoom"?1.38:(cf?cf.zoom:1); // 줌 모드에선 과당김 방지
  camPull.zoom=1+(maxZoom-1)*camPull.env;
  // 줌 카메라: 공 추적(부드럽게), 전체 뷰는 피치 중심 고정. 당김 중엔 대상 추적.
  if(cf&&camPull.env>0.01){
    const tx=clamp(cf.follow?cf.follow.x:cf.tx,14,86), ty=clamp(cf.follow?cf.follow.y:cf.ty,-36,36);
    const baseX=camMode==="zoom"?clamp(S.ball.x,24,76):50;
    const baseY=camMode==="zoom"?clamp(S.ball.y,-27,27):0;
    const gx=baseX+(tx-baseX)*camPull.env, gy=baseY+(ty-baseY)*camPull.env;
    cam.x+=(gx-cam.x)*0.16; cam.y+=(gy-cam.y)*0.16;
  }else if(camMode==="zoom"){
    const tx=clamp(S.ball.x,24,76), ty=clamp(S.ball.y,-27,27);
    cam.x+=(tx-cam.x)*0.06; cam.y+=(ty-cam.y)*0.06;
  }else{cam.x+=(50-cam.x)*0.08;cam.y+=(0-cam.y)*0.08}
  const v=isoParams(),W=v.W,H=v.H;
  // 카메라 오프셋: 중심점을 화면 중앙으로
  const c=P(v,cam.x,cam.y); v.cx+=W/2-c.x; v.cy+=H/2-c.y;
  const fxD=(pres&&pres.fx)?pres.fx:null;
  ctx.save();
  if(fxD&&fxD.shake>0.2)ctx.translate((Math.random()-0.5)*fxD.shake,(Math.random()-0.5)*fxD.shake*0.7);
  drawStadium(v,W,H);
  // 잔디: 모어 스트라이프(공격축) + 체커 음영(폭) + 질감 점 + 중앙 조명
  for(let i=0;i<10;i++)
    quad(v,i*10,-50,(i+1)*10,50,i%2?"#177a3d":"#1a8a44");
  for(let i=0;i<10;i++)for(let j=0;j<8;j++)if((i+j)%2)
    quad(v,i*10,-50+j*12.5,(i+1)*10,-50+(j+1)*12.5,"rgba(255,255,255,0.045)");
  for(let i=0;i<420;i++){const gx=hash2(i,7)*100,gy=hash2(3,i)*100-50;
    const q=P(v,gx,gy);if(q.x<0||q.x>W||q.y<0||q.y>H)continue;
    ctx.fillStyle=i%3?"rgba(0,60,20,0.16)":"rgba(190,255,190,0.10)";
    ctx.fillRect(q.x,q.y,Math.max(1,v.k*0.35),Math.max(1,v.k*0.2));}
  const cc=P(v,50,0);
  const lg=ctx.createRadialGradient(cc.x,cc.y,0,cc.x,cc.y,W*0.55);
  lg.addColorStop(0,"rgba(255,255,220,0.10)");lg.addColorStop(1,"rgba(0,0,0,0.14)");
  ctx.fillStyle=lg;ctx.fillRect(0,0,W,H);
  // 라인: 그림자 한 겹 + 흰색
  ctx.strokeStyle="rgba(0,40,15,0.55)";ctx.lineWidth=Math.max(2,v.k*0.5);
  line(v,0.35,-49.6,100.35,-49.6);line(v,100.35,-49.6,100.35,50.4);
  line(v,100.35,50.4,0.35,50.4);line(v,0.35,50.4,0.35,-49.6);
  ctx.strokeStyle="rgba(255,255,255,0.92)";ctx.lineWidth=Math.max(1.4,v.k*0.34);
  line(v,0,-50,100,-50);line(v,100,-50,100,50);line(v,100,50,0,50);line(v,0,50,0,-50);
  line(v,50,-50,50,50);
  // 센터 서클 (투영된 타원 근사)
  ctx.beginPath();
  for(let i=0;i<=40;i++){const a=i/40*Math.PI*2;
    const p=P(v,50+Math.cos(a)*9.15,Math.sin(a)*13.7);
    i?ctx.lineTo(p.x,p.y):ctx.moveTo(p.x,p.y)}
  ctx.stroke();
  // 박스 + 골대
  for(const gx of [0,100]){
    const dir=gx===0?1:-1;
    line(v,gx,-30,gx+dir*16.5,-30);line(v,gx+dir*16.5,-30,gx+dir*16.5,30);
    line(v,gx+dir*16.5,30,gx,30);
    line(v,gx,-14,gx+dir*5.5,-14);line(v,gx+dir*5.5,-14,gx+dir*5.5,14);
    line(v,gx+dir*5.5,14,gx,14);
    // 페널티 스팟 + 아크
    const sp=P(v,gx+dir*11,0);
    ctx.fillStyle="#fff";ctx.beginPath();
    ctx.ellipse(sp.x,sp.y,Math.max(1.6,v.k*0.45),Math.max(1,v.k*0.26),0,0,7);ctx.fill();
    ctx.beginPath();
    for(let i=0;i<=20;i++){const a=-0.93+i/20*1.86;
      const p=P(v,gx+dir*(11+Math.cos(a)*9.15),Math.sin(a)*13.7);
      i?ctx.lineTo(p.x,p.y):ctx.moveTo(p.x,p.y)}
    ctx.stroke();
    drawGoal(v,gx);
    ctx.strokeStyle="rgba(255,255,255,0.92)";ctx.lineWidth=Math.max(1.4,v.k*0.34);
  }
  // 센터 스팟 + 코너 아크/플래그
  const cs=P(v,50,0);ctx.fillStyle="#fff";ctx.beginPath();
  ctx.ellipse(cs.x,cs.y,Math.max(1.8,v.k*0.5),Math.max(1.1,v.k*0.3),0,0,7);ctx.fill();
  for(const [fx,fy] of [[0,-50],[0,50],[100,-50],[100,50]]){
    const q=P(v,fx,fy),fh=v.k*4.6;
    ctx.strokeStyle="rgba(255,255,255,0.85)";ctx.lineWidth=1;
    ctx.beginPath();
    for(let i=0;i<=10;i++){const a=i/10*Math.PI/2;
      const p=P(v,fx+(fx===0?1:-1)*Math.cos(a)*1.6,fy+(fy<0?1:-1)*Math.sin(a)*2.4);
      i?ctx.lineTo(p.x,p.y):ctx.moveTo(p.x,p.y)}
    ctx.stroke();
    ctx.strokeStyle="#fde68a";ctx.lineWidth=Math.max(1.3,v.k*0.3);
    ctx.beginPath();ctx.moveTo(q.x,q.y);ctx.lineTo(q.x,q.y-fh);ctx.stroke();
    ctx.fillStyle=(fx===0)===(fy<0)?"#facc15":"#ef4444";
    ctx.beginPath();ctx.moveTo(q.x,q.y-fh);
    ctx.lineTo(q.x+v.k*2.1,q.y-fh+v.k*0.85);ctx.lineTo(q.x,q.y-fh+v.k*1.7);
    ctx.closePath();ctx.fill();
  }
  // 대형 오버레이: 라인 연결 + 목표 지점
  if(showShape){
    for(const tm of S.teams){
      const col=tm.side===0?"rgba(96,165,250,":"rgba(248,113,113,";
      ctx.strokeStyle=col+"0.45)";ctx.lineWidth=Math.max(1,v.k*0.22);
      for(const ln of ["DF","MF","FW"]){
        const ps=tm.players.filter(p=>p.line===ln).sort((a,b)=>a.y-b.y);
        if(ps.length>1){ctx.beginPath();
          ps.forEach((p,i)=>{const q=P(v,p.x,p.y);
            i?ctx.lineTo(q.x,q.y):ctx.moveTo(q.x,q.y)});ctx.stroke()}
      }
      for(const p of tm.players){
        const q=P(v,p.tx,p.ty);
        ctx.fillStyle=col+"0.6)";
        ctx.beginPath();ctx.arc(q.x,q.y,Math.max(2,v.k*0.5),0,7);ctx.fill();
      }
    }
  }
  // 선수 토큰: 화면 y 순(먼 쪽 먼저)으로 그려 겹침 자연스럽게
  const all=[...S.teams[0].players,...S.teams[1].players]
    .map(p=>({p,q:P(v,p.x,p.y)})).sort((a,b)=>a.q.y-b.q.y);
  for(const {p,q} of all){
    const rad=Math.max(5.6,v.k*2.32*q.s);
    // 속도감: 빠른 선수가 전력 질주할 때만 짧은 잔상선 (능력치 가시화)
    const spd=Math.hypot(p.vx,p.vy);
    if(p.at.pace>=84&&spd>8.5){
      const tp=P(v,p.x-p.vx*0.16,p.y-p.vy*0.16);
      ctx.strokeStyle=p.team===0?"rgba(147,197,253,0.55)":"rgba(252,165,165,0.55)";
      ctx.lineWidth=rad*0.5;ctx.lineCap="round";
      ctx.beginPath();ctx.moveTo(tp.x,tp.y);ctx.lineTo(q.x,q.y);ctx.stroke();
    }
    ctx.fillStyle="rgba(0,0,0,0.32)";
    ctx.beginPath();ctx.ellipse(q.x,q.y+rad*0.8,rad*0.9,rad*0.34,0,0,7);ctx.fill();
    const teamCol=p.line==="GK"?"#f59e0b":(p.team===0?"#2563eb":"#dc2626");
    const faceImg=showFace?p.faceImg:null;
    if(faceImg&&faceImg.complete&&faceImg.naturalWidth){
      const fr=rad*1.28; // 얼굴 가독성 위해 토큰 살짝 확대
      ctx.fillStyle="#fef3c7";
      ctx.beginPath();ctx.arc(q.x,q.y,fr,0,7);ctx.fill();
      ctx.save();
      ctx.beginPath();ctx.arc(q.x,q.y,fr,0,7);ctx.clip();
      const sz=fr*2.35;
      ctx.drawImage(faceImg,q.x-sz/2,q.y-sz*0.56,sz,sz*faceImg.naturalHeight/faceImg.naturalWidth);
      ctx.restore();
      ctx.strokeStyle=teamCol;ctx.lineWidth=Math.max(2.2,rad*0.34);
      ctx.beginPath();ctx.arc(q.x,q.y,fr,0,7);ctx.stroke();
      ctx.strokeStyle="rgba(255,255,255,0.9)";ctx.lineWidth=1.1;
      ctx.beginPath();ctx.arc(q.x,q.y,fr+Math.max(1.6,rad*0.2),0,7);ctx.stroke();
    }else{
      ctx.fillStyle=teamCol;
      ctx.strokeStyle="#fff";ctx.lineWidth=Math.max(1.3,rad*0.15);
      ctx.beginPath();ctx.arc(q.x,q.y,rad,0,7);ctx.fill();ctx.stroke();
    }
    // 방향 점: 월드 방향을 투영해 표시
    const hp=P(v,p.x+Math.cos(p.head)*3,p.y+Math.sin(p.head)*3);
    const hx=q.x+(hp.x-q.x)*0.42, hy=q.y+(hp.y-q.y)*0.42;
    if(showFace){
      const dx=hp.x-q.x,dy=hp.y-q.y,dl=Math.hypot(dx,dy)||1;
      ctx.fillStyle="#fff";ctx.strokeStyle="rgba(0,0,0,0.5)";ctx.lineWidth=1;
      ctx.beginPath();ctx.arc(q.x+dx/dl*rad*1.28,q.y+dy/dl*rad*1.28,rad*0.3,0,7);
      ctx.fill();ctx.stroke();
    }else{
      ctx.fillStyle="#fff";ctx.beginPath();ctx.arc(hx,hy,rad*0.27,0,7);ctx.fill();
    }
    if(p.pressRole===1){ctx.strokeStyle="#fbbf24";ctx.lineWidth=2;
      ctx.beginPath();ctx.arc(q.x,q.y,rad*1.35,0,7);ctx.stroke()}
    if(p.state==="run"){ctx.strokeStyle="rgba(74,222,128,0.9)";ctx.lineWidth=2;
      ctx.beginPath();ctx.arc(q.x,q.y,rad*1.55,0,7);ctx.stroke()}
    // v289 카드 장면 표시: 발동 카드 에이스 오라 / 마킹 대상 표식
    if(CMD&&p.team===0&&CMD.buffs.some(x=>x.ace===p)){
      ctx.strokeStyle="rgba(250,204,21,0.95)";ctx.lineWidth=2.4;
      ctx.beginPath();ctx.arc(q.x,q.y,rad*1.72,0,7);ctx.stroke()}
    if(CMD&&p.team===1&&((buffOn("acemark")&&CMD.aceTarget===p)||(buffOn("isolate")&&CMD.isolateTarget===p))){
      ctx.strokeStyle="rgba(239,68,68,0.95)";ctx.lineWidth=2.4;ctx.setLineDash([4,3]);
      ctx.beginPath();ctx.arc(q.x,q.y,rad*1.72,0,7);ctx.stroke();ctx.setLineDash([])}
    if(showTend&&p.tend.type!=="plain"){
      const td=TEND[p.tend.type];
      const ix=q.x+rad*0.95,iy=q.y-rad*0.95,ir=Math.max(6.5,rad*0.62);
      ctx.fillStyle=td.col;ctx.strokeStyle="rgba(0,0,0,0.55)";ctx.lineWidth=1.2;
      ctx.beginPath();ctx.arc(ix,iy,ir,0,7);ctx.fill();ctx.stroke();
      ctx.fillStyle="#111827";ctx.font=`800 ${ir*1.05}px sans-serif`;
      ctx.textAlign="center";ctx.textBaseline="middle";
      ctx.fillText(td.ch,ix,iy+0.5);ctx.textBaseline="alphabetic";
    }
    if(showLabel){
      ctx.fillStyle="#fff";ctx.font=`700 ${Math.max(9,rad*0.95)}px sans-serif`;
      ctx.textAlign="center";
      ctx.fillText(p.role+" "+p.at.ovr+(p.ace?"★":"")+(showTend?" "+TEND[p.tend.type].ko:""),q.x,q.y-rad*1.35);
    }
  }
  // 공
  const bq=P(v,S.ball.x,S.ball.y);
  const brad=Math.max(6.2*(window.__labDpr||1),v.k*1.05*bq.s);
  ctx.fillStyle="rgba(0,0,0,0.35)";
  const bh=(S.ball.arc||0)*v.k*3.4;
  ctx.beginPath();ctx.ellipse(bq.x,bq.y+3,brad*(1.1+bh*0.012),brad*0.45,0,0,7);ctx.fill();
  if(bh>4){ctx.strokeStyle="rgba(255,255,255,0.35)";ctx.setLineDash([3,4]);ctx.lineWidth=1.2;
    ctx.beginPath();ctx.moveTo(bq.x,bq.y);ctx.lineTo(bq.x,bq.y-bh);ctx.stroke();ctx.setLineDash([])}
  ctx.strokeStyle="rgba(255,255,255,0.55)";ctx.lineWidth=1.6;
  ctx.beginPath();ctx.arc(bq.x,bq.y-bh,brad*1.55,0,7);ctx.stroke();
  ctx.fillStyle="#fff";ctx.strokeStyle="#111";ctx.lineWidth=1.2;
  ctx.beginPath();ctx.arc(bq.x,bq.y-bh,brad*(1+bh*0.006),0,7);ctx.fill();ctx.stroke();
  ctx.fillStyle="#111";
  for(const [ox,oy] of [[0,0],[-0.55,-0.35],[0.55,-0.35],[-0.4,0.5],[0.4,0.5]]){
    ctx.beginPath();ctx.arc(bq.x+ox*brad,bq.y-bh+oy*brad,brad*0.2,0,7);ctx.fill();}
  // 말풍선: 선수 머리 위, 화면 안으로 클램프. 표시만 — 판정 무관.
  const bb=(pres&&pres.fx&&pres.fx.bubble)||null;
  if(bb&&bb.t<bb.dur){
    const anchor=bb.follow?{x:bb.follow.x,y:bb.follow.y}:{x:bb.x,y:bb.y};
    const aq=P(v,anchor.x,anchor.y);
    const pop=bb.t<0.16?bb.t/0.16:bb.t>bb.dur-0.3?Math.max(0,(bb.dur-bb.t)/0.3):1;
    const fs=Math.max(13,v.k*3.6)*(0.7+0.3*pop);
    ctx.font=`800 ${fs}px sans-serif`;
    const tw=ctx.measureText(bb.text).width, bw=tw+fs*1.1, bh2=fs*1.75;
    const bx=clamp(aq.x-bw/2,6,W-bw-6), by=Math.max(6,aq.y-v.k*7.5-bh2);
    ctx.globalAlpha=Math.min(1,pop*1.6);
    ctx.fillStyle="#ffffff";ctx.strokeStyle=bb.team===0?"#2563eb":"#dc2626";
    ctx.lineWidth=Math.max(1.6,v.k*0.42);
    ctx.beginPath();ctx.roundRect(bx,by,bw,bh2,bh2*0.42);ctx.fill();ctx.stroke();
    // 꼬리: 선수 쪽으로
    const tailX=clamp(aq.x,bx+bw*0.2,bx+bw*0.8);
    ctx.beginPath();ctx.moveTo(tailX-fs*0.32,by+bh2-1);
    ctx.lineTo(clamp(aq.x,10,W-10),Math.min(aq.y-v.k*2.6,by+bh2+fs*0.85));
    ctx.lineTo(tailX+fs*0.32,by+bh2-1);ctx.closePath();
    ctx.fillStyle="#ffffff";ctx.fill();ctx.stroke();
    ctx.fillStyle="#111827";ctx.textAlign="center";ctx.textBaseline="middle";
    ctx.fillText(bb.text,bx+bw/2,by+bh2/2+1);ctx.textBaseline="alphabetic";
    ctx.globalAlpha=1;
  }
  if(S.msgT>0){
    ctx.font=`800 ${Math.max(15,v.k*4.6)}px sans-serif`;
    const w2=ctx.measureText(S.msg).width+28,h2=Math.max(26,v.k*7);
    ctx.fillStyle="rgba(0,0,0,0.55)";
    ctx.beginPath();ctx.roundRect(W/2-w2/2,10,w2,h2,10);ctx.fill();
    ctx.fillStyle="#fff";ctx.textAlign="center";
    ctx.fillText(S.msg,W/2,10+h2*0.72);
  }
  // v294 임팩트: 충격 링 + 골 컨페티 + 플래시
  if(fxD){
    for(const r of fxD.rings){const q=P(v,r.x,r.y);
      ctx.strokeStyle=`rgba(${r.col},${0.75*(1-r.t)})`;ctx.lineWidth=2.4;
      ctx.beginPath();ctx.ellipse(q.x,q.y,v.k*(1.5+r.t*5),v.k*(0.8+r.t*2.6),0,0,7);ctx.stroke();}
    for(const q0 of fxD.parts){const q=P(v,q0.x,q0.y);
      ctx.globalAlpha=Math.max(0,1-q0.t/q0.life);ctx.fillStyle=q0.col;
      ctx.fillRect(q.x,q.y-q0.z*v.k*2.2,Math.max(2,v.k*0.55),Math.max(2,v.k*0.4));}
    ctx.globalAlpha=1;
  }
  ctx.restore();
  if(fxD&&fxD.flash>0.01){ctx.fillStyle=`rgba(255,246,200,${fxD.flash})`;
    ctx.fillRect(0,0,W,H);}
}
  /* ---- 본 게임 연결 (경계선) ---- */
  /* v292 포메이션 전종: 14가족 직접 정의 + 변형(D/W/S/C)은 spec 구성에
     오프셋 규칙을 얹어 생성한다. 근사 매핑(3-4-2-1→3-4-1-2 등) 폐기. */
  var ROLE_MAP = { LWF:"LW", RWF:"RW", CF:"ST" };
  function variantDefs(key) {
    var f = DS.FORMATIONS && DS.FORMATIONS[key];
    if (!f || !f.slots) { return null; }
    var kind = f.kind || "D";
    return f.slots.map(function (sl) {
      var role = ROLE_MAP[sl.pos] || sl.pos;
      var line = lineOf(role);
      var bx0 = 100 - sl.y;                 /* 슬롯 깊이 → 자기 골 기준 x */
      var by0 = (sl.x - 50) * 0.9;          /* 슬롯 폭 → y(-45~45) */
      var wide = WIDE(role);
      var inn = [bx0 + (wide ? 9 : 3), by0 * 1.05];
      var out = [bx0 - (line === "DF" ? 7 : line === "MF" ? 15 : 31), by0 * 0.72];
      var tr  = [bx0 - (line === "FW" ? 9 : 3), by0 * 0.96];
      if (kind === "D") {                   /* 수비형: 라인 -4, 폭 좁힘 */
        inn[0] -= line === "FW" ? 2 : 4; out[0] -= 4; tr[0] -= 3;
        inn[1] *= 0.94; out[1] *= 0.9;
      } else if (kind === "W") {            /* 공격형: 윙백/측면 +6 전진 */
        if (wide) { inn[0] += 6; tr[0] += 4; inn[1] *= 1.05; }
        if (line === "FW") { inn[0] += 2; }
        out[0] += 2;
      } else {                              /* S/C 섀도우: 처진 공격수 연결 */
        if (sl.pos === "CF") { inn[0] -= 11; tr[0] -= 7; inn[1] *= 0.6; }
        if (wide) { inn[1] *= 0.92; inn[0] += 3; }
      }
      var cl = function (a) { return [clamp(a[0], 3, 96), clamp(a[1], -45, 45)]; };
      return { r: role, in: cl(inn), out: cl(out), tr: cl(tr) };
    });
  }
  function resolveLabForm(name) {
    if (!name) { return null; }
    name = String(name);
    if (FORMATIONS[name]) { return { key: name, family: name, kind: null, defs: FORMATIONS[name] }; }
    var f = DS.FORMATIONS && DS.FORMATIONS[name];
    if (f && f.variant) {
      var defs = variantDefs(name);
      if (defs && FORMATIONS[f.variantOf]) {
        return { key: name, family: f.variantOf, kind: f.kind, defs: defs };
      }
    }
    var base = name.replace(/[-_]?[DWSC]$/i, "");
    if (FORMATIONS[base]) { return { key: name, family: base, kind: null, defs: FORMATIONS[base] }; }
    return null;
  }
  function labForm(name) {
    var r = resolveLabForm(name);
    return r ? r.family : null;
  }
  function attrsOf(p) {
    var s = (DS.subStats && p) ? DS.subStats(p) : null;
    if (!s) { return null; }
    if (s.ref != null) { /* GK — 공중볼/핸들링을 버리지 않는다 (코너 캐칭) */
      return { pace:55, drib:40, pass:s.kck||65, shoot:20, tackle:35,
               defend:Math.round(((s.ref||70)+(s.pos||70)+(s.one||70))/3),
               aer:s.aer||65, han:s.han||65, cross:s.kck||65, phy:s.aer||65,
               aerial:s.aer||65, height:p.height||188,
               stamina:70, ovr:Math.round(((s.ref||70)+(s.han||70)+(s.pos||70))/3) };
    }
    var at = { pace:s.spd||70, drib:s.drb||70,
      pass:Math.round(((s.pas||70)*2+(s.vis||70))/3), shoot:s.fin||65,
      tackle:Math.round(((s.def||65)+(s.phy||65))/2), defend:s.def||65,
      cross:s.cro||65, phy:s.phy||65, height:p.height||180,
      aerial:Math.round(((s.phy||65)*2+(s.def||65)+(s.fin||65))/4
        + ((p.height||180)-180)*0.4),
      stamina:clamp(55+((p.stamina||5)*5),40,99) };
    at.ovr = Math.round((at.pace+at.drib+at.pass+at.shoot+at.tackle+at.defend)/6);
    return at;
  }
  function bindPlayers(side, list) {
    var players = S.teams[side].players;
    for (var i = 0; i < players.length; i++) {
      var src = list && list[i] ? (list[i].player || list[i]) : null;
      var p = players[i];
      if (src) {
        p.src = src; p.id = src.id; p.name = src.name || p.role;
        p.posName = (list[i] && list[i].pos) || src.pos || p.role;
        var at = attrsOf(src); if (at) { p.at = at; }
        p.tend = tendOf(src, p); p.subbedIn = null; p.jokerSub = false;
        try {
          var im = new Image();
          im.src = DS.Art && DS.Art.headSrc ? DS.Art.headSrc(src) : "";
          p.faceImg = im;
        } catch (e) { p.faceImg = null; }
      } else { p.name = p.role; p.posName = p.role; }
    }
  }
  /* 본 게임 성향(lock 7종) → 실험장 성향 번역 (표시보다 움직임 오프셋 약하게) */
  function tendOf(src, p) {
    var map = { fight: "press", crea: "link", dev: "run", calm: "hold",
                tech: "dribble", tune: "width",
                bold: (p && p.role === "ST") ? "target" : "run" }; // v297 실질 7종
    var t = src && map[src.lock];
    return t ? { type: t, k: 0.65 } : (p ? p.tend : { type: "plain", k: 0.5 });
  }
  function minute() { return clamp(S ? S.clock / MATCH_SEC * 90 : 0, 0, 90); }
  function stamOf(p) { var played = Math.max(0, minute() - (p.subbedIn || 0));
    return Math.round(clamp(p.at.stamina - played * 0.25, 30, 100)); }
  function possPct() {
    var t = S.stats.possT[0] + S.stats.possT[1] || 1;
    return Math.round(S.stats.possT[0] / t * 100);
  }
  function aceForCard(def) {
    var want = def.affects;
    var cands = S.teams[0].players.filter(function (q) {
      return q.line !== "GK" && (want === "ALL" || q.line === want ||
        (want === "GK" && q.line === "GK"));
    });
    if (def.key === "sweeper") { return S.teams[0].players[0]; }
    cands.sort(function (a, b) { return b.at.ovr - a.at.ovr; });
    return cands[0] || S.teams[0].players[9];
  }
  /* ---- v290 연출: 일상 필, 골/PK/퇴장만 크게 (본 게임 표시 규칙) ---- */
  function escLab(t){return String(t==null?"":t).replace(/&/g,"&amp;")
    .replace(/</g,"&lt;").replace(/>/g,"&gt;");}
  function ensureFx(){
    if(!pres)pres={bannerT:0,comm:[],sfxLog:[],bannerLog:[]};
    if(!pres.fx)pres.fx={shake:0,flash:0,goalT:0,netT:0,netGx:100,parts:[],rings:[],last:{},inten:"",
      camFx:null,bubble:null,bubbleCd:0,bubbleN:0,bubbleSeq:0,camCd:0,camLog:[]};
    return pres.fx;
  }
  function fxRing(x,y,col){ if(skipMode)return; var fx=ensureFx();
    fx.rings.push({x:x,y:y,t:0,col:col||"255,255,255"}); if(fx.rings.length>6)fx.rings.shift(); }
  function fxGoal(team,x,y){ if(skipMode)return; var fx=ensureFx();
    fx.shake=team===0?7:4; fx.flash=team===0?0.35:0.18; fx.goalT=2.4;
    fx.netT=1; fx.netGx=team===0?100:0;
    var cols=team===0?["#60a5fa","#facc15","#ffffff","#34d399"]:["#f87171","#ffffff","#fca5a5"];
    for(var i=0;i<70;i++)fx.parts.push({x:x,y:y,vx:(Math.random()-0.5)*36,
      vy:(Math.random()-0.7)*30,z:Math.random()*4,vz:6+Math.random()*10,
      t:0,life:1.4+Math.random(),col:cols[i%cols.length]});
  }
  /* 카메라 당김+말풍선 트리거. rng를 쓰지 않는다(궤적 불변). ×4/스킵 생략.
     말풍선: 최소 20초(실시간) 간격, 경기당 최대 5회. 카메라는 슛/골이 돌파를 덮는다. */
  var BUBBLE_TEXT={break:["내가 간다!","뚫어낸다!","간다!"],
    shot:["구석으로!","때린다!","들어간다!"],
    goal:["들어갔다!","해냈다!","골이다!"]};
  function camPullFx(kind,opt){
    if(skipMode||speedMul>=4||!S)return false;
    var fx=ensureFx();
    if(kind!=="goal"&&fx.camCd>0)return false; // 골만 쿨다운 무시
    fx.camFx={kind:kind,t:0,dur:opt.dur||1.6,zoom:opt.zoom||1.8,
      tx:opt.x!=null?opt.x:S.ball.x,ty:opt.y!=null?opt.y:S.ball.y,
      follow:opt.follow||null};
    fx.camCd=kind==="goal"?5:kind==="shot"?8:10;
    fx.camLog.push({kind:kind,min:Math.round(minute()),zoom:fx.camFx.zoom});
    if(opt.text&&fx.bubbleCd<=0&&fx.bubbleN<5){
      var pool=BUBBLE_TEXT[kind]||[opt.text];
      fx.bubble={text:pool[fx.bubbleSeq%pool.length],t:0,dur:1.7,
        team:opt.team||0,follow:opt.follow||null,
        x:opt.x!=null?opt.x:S.ball.x,y:opt.y!=null?opt.y:S.ball.y};
      fx.bubbleSeq++;fx.bubbleN++;fx.bubbleCd=20;
    }
    return true;
  }
  function bgmLab(theme,fade){ try{ if(DS.Bgm&&DS.Bgm.play)DS.Bgm.play(theme,fade); }catch(e){} }
  function sfxLab(name){
    var fx=ensureFx();
    pres.sfxLog.push(name);
    if(skipMode)return;
    var now=performance.now();
    if((name==="pass"||name==="kick")&&now-(fx.last[name]||0)<220)return; // 패스음 도배 방지
    fx.last[name]=now;
    try{
      if(name==="goal"){ var home=S&&S.goalLog.length&&S.goalLog[S.goalLog.length-1].team===0;
        if(DS.Bgm&&DS.Bgm.duck)DS.Bgm.duck(1900);
        if(home){Old.sfx("fanfare");Old.sfx("cheer",1,2.6);}
        else{Old.sfx("groan");Old.sfx("cheer",0.45,1.4);} }
      else if(name==="pk"||name==="red"||name==="yellow"||name==="foul"
        ||name==="halftime"||name==="full"){ if(DS.Bgm&&DS.Bgm.duck)DS.Bgm.duck(900);
        Old.sfx("whistle",name==="full"?3:1); }
      else if(name==="save"){Old.sfx("glove");Old.sfx("cheer",0.5,0.9);}
      else if(name==="corner")Old.sfx("cheer",0.4,0.9);
      else if(name==="kick")Old.sfx("kick",0.8);
      else if(name==="pass")Old.sfx("pass");
      else if(name==="shot"){Old.sfx("kick",1);Old.sfx("cheer",0.3,0.7);}
      else if(name==="tackle")Old.sfx("kick",0.55);
      else if(name==="groan")Old.sfx("groan");
      else if(name==="cheerSmall")Old.sfx("cheer",0.35,0.7);
      else if(name==="card"){Old.sfx("ui",1);Old.sfx("cheer",0.3,0.6);}
    }catch(e){}
  }

// v295 카드 미사용 힌트: 에너지가 쌓였는데 안 쓰면 가끔만 살짝 알린다.
// 조건: 사용 횟수 남음 + 에너지 75+(후반 60+) + 활성 버프 없음 + 자동 아님.
// 쿨다운 30시뮬초, 경기당 최대 4회 — 과하지 않게.
var cardHint={n:0,cd:0,on:false};
function cardHintTick(dt){
  if(cardHint.cd>0)cardHint.cd-=dt;
  const mn=minute();
  const ready=CMD&&!autoOn&&!skipMode&&!halftimeFlag&&CMD.uses<CMD.limit
    &&CMD.buffs.length===0&&mn>12&&mn<88
    &&(CMD.momentum>=75||(mn>=65&&CMD.momentum>=60));
  cardHint.on=!!ready;
  if(ready&&cardHint.cd<=0&&cardHint.n<4&&S.msgT<=0){
    cardHint.n++;cardHint.cd=30;
    S.msg="🃏 카드 에너지 "+Math.round(CMD.momentum)+" — 개입 타이밍!";
    S.msgT=2.4;
    if(typeof sfxLab==="function")sfxLab("card");
  }
}
  function bannerLab(text,sub,big){
    if(!pres)pres={bannerT:0,comm:[],sfxLog:[],bannerLog:[]};
    pres.bannerLog.push({text:text,big:!!big,min:Math.round(minute())});
    pres.bannerT=big?2.2:1.5;
    if(skipMode)return;
    var el=document.getElementById("m-banner");
    if(!el)return;
    el.className="goal-banner on"+(big?" compact295":" pill265");
    el.innerHTML='<div class="gb-text">'+escLab(text)+"</div>"
      +(sub?'<div class="gb-sub">'+escLab(sub)+"</div>":"");
  }
  function commLab(text){
    if(!pres)pres={bannerT:0,comm:[],sfxLog:[],bannerLog:[]};
    var line=Math.floor(minute())+"' "+text;
    pres.comm.push(line);
    if(skipMode)return;
    var el=document.getElementById("m-comm-body");
    if(el)el.textContent=line;
  }
  function emitEvent(kind,text,sub){
    if(!S)return;
    S.events.push({kind:kind,text:text,min:Math.round(minute())});
    var big=(kind==="goal"||kind==="pk"||kind==="red");
    if(kind==="goal"||kind==="pk"||kind==="red"||kind==="yellow"||kind==="mission"
      ||(kind==="setpiece"&&/코너|페널티|프리킥/.test(text)))bannerLab(text,sub,big);
    if(kind!=="setpiece"||/코너|페널티|프리킥/.test(text))commLab(text+(sub?" — "+sub:""));
    sfxLab(kind==="setpiece"?( /코너/.test(text)?"corner":/페널티/.test(text)?"pk":"foul"):kind);
  }
  function presTick(dt){
    var fx=ensureFx();
    fx.shake=Math.max(0,fx.shake-dt*16); fx.flash=Math.max(0,fx.flash-dt*0.9);
    if(fx.camFx){fx.camFx.t+=dt;if(fx.camFx.t>=fx.camFx.dur)fx.camFx=null;}
    if(fx.bubble){fx.bubble.t+=dt;if(fx.bubble.t>=fx.bubble.dur)fx.bubble=null;}
    fx.bubbleCd=Math.max(0,(fx.bubbleCd||0)-dt);
    fx.camCd=Math.max(0,(fx.camCd||0)-dt);
    fx.goalT=Math.max(0,fx.goalT-dt); fx.netT=Math.max(0,fx.netT-dt*1.6);
    for(var i=fx.parts.length-1;i>=0;i--){var q=fx.parts[i];q.t+=dt;
      q.x+=q.vx*dt;q.y+=q.vy*dt;q.z+=q.vz*dt;q.vz-=22*dt;if(q.z<0){q.z=0;q.vz*=-0.35}
      if(q.t>q.life)fx.parts.splice(i,1);}
    for(var j=fx.rings.length-1;j>=0;j--){fx.rings[j].t+=dt*2.4;
      if(fx.rings[j].t>1)fx.rings.splice(j,1);}
    if(!pres||pres.bannerT<=0)return;
    pres.bannerT-=dt;
    if(pres.bannerT<=0&&!skipMode){
      var el=document.getElementById("m-banner");
      if(el)el.classList.remove("on");
    }
  }

  /* ---- v290 미션: 본 게임 풀(DS.MISSION_POOL) 그대로, 이벤트만 새 엔진에서 ---- */
  function initMissionLab(){
    missionLab=null;
    var v44=cfg.v44||{};
    if(v44.mission===false)return;
    var pool=DS.MISSION_POOL||[
      {key:"corner3",label:"전반 코너 1개",hint:"전반 안에 코너킥 1개를 얻으세요",target:1,reward:{book:1},half1:true},
      {key:"clean60",label:"60분까지 무실점",hint:"60분까지 상대 득점을 막으세요",target:1,reward:{book:1}},
      {key:"switch6",label:"사이드 전환 6회",hint:"반대편 폭으로 전환 패스를 6번 성공하세요",target:6,reward:{shard:1}},
      {key:"sot4",label:"유효슈팅 4회",hint:"골문으로 향하는 슈팅 4개를 만드세요",target:4,reward:{shard:1}}];
    var mp=null,i;
    if(v44.missionKey)for(i=0;i<pool.length;i++)
      if(pool[i].key===v44.missionKey){mp=pool[i];break;}
    if(!mp)mp=pool[Math.floor(rng()*pool.length)];
    missionLab={key:mp.key,label:mp.label,hint:mp.hint,target:mp.target,
      done:false,doneMin:0,reward:mp.reward,half1:!!mp.half1,announced:false};
  }
  function missionValueLab(){
    if(!missionLab)return 0;
    if(missionLab.key==="corner3")return S.missionT.cornerFirst;
    if(missionLab.key==="switch6")return S.missionT.switch;
    if(missionLab.key==="sot4")return S.stats.onTarget[0];
    if(missionLab.key==="clean60")return (minute()>=60&&S.score[1]===0)?1:0;
    return 0;
  }
  function missionStateLab(){
    if(!missionLab)return null;
    var v=missionValueLab();
    var failed=!missionLab.done&&((missionLab.half1&&minute()>=45)
      ||(missionLab.key==="clean60"&&S.score[1]>0&&minute()<60));
    return {key:missionLab.key,label:missionLab.label,hint:missionLab.hint,
      target:missionLab.target,value:Math.min(v,missionLab.target),
      done:!!missionLab.done,doneMin:missionLab.doneMin,
      failed:!!failed,reward:missionLab.reward};
  }
  function missionTickLab(){
    if(!missionLab||missionLab.done)return;
    if(!missionLab.announced){missionLab.announced=true;
      commLab("🎯 경기 미션 — "+missionLab.label+" · "+missionLab.hint);}
    if(missionValueLab()>=missionLab.target){
      missionLab.done=true;
      missionLab.doneMin=Math.min(90,Math.floor(minute()));
      if(CMD)CMD.momentum=clamp(CMD.momentum+25,0,100);
      S.msg="미션 달성!";S.msgT=2.2;
      emitEvent("mission","🎯 미션 달성 — "+missionLab.label,"카드 에너지 +25"); sfxLab("cheerSmall");
      pushHudLab();
    }
  }

  /* ---- v290 비서 제보: 새 엔진 상태로 생성, 적용은 전술 명령으로 ---- */
  function secPickLab(){
    var worst=null,worstStam=101;
    S.teams[1].players.forEach(function(q){
      if(q.line==="GK")return;
      var stam=q.at.stamina-minute()*0.25;
      if(stam<worstStam){worstStam=stam;worst=q;}
    });
    if(worst&&worstStam<=62){
      var side=worst.y<0?"left":"right";
      var sideKo=side==="left"?"왼쪽":"오른쪽";
      return {focus:side,mentality:S.score[0]<S.score[1]?"attacking":null,
        tag:"측면 돌파",
        body:"감독님, 상대 "+sideKo+" 측면이 이제 걸어다닙니다! "+sideKo+" 측면 돌파로 바꿀까요?",
        why:"상대 "+(worst.name||"")+" 체력 "+Math.round(worstStam)+"%"};
    }
    var diff=S.score[0]-S.score[1];
    if(diff<0)return {focus:"balance",mentality:"attacking",tag:"총공세",
      body:"감독님, 시간은 아직 있습니다! [공격적]으로 올려 한 번 몰아붙일까요?",
      why:(-diff)+"골 뒤지는 중"};
    if(diff>0)return {focus:"balance",mentality:"defensive",tag:"리드 지키기",
      body:"감독님, 지금 이기고 있습니다. [수비적]으로 내려서 자물쇠를 채울까요?",
      why:diff+"골 리드"};
    return {focus:"balance",mentality:"attacking",tag:"한 방",
      body:"감독님, 동점입니다. 한 번만 더 밀면 이 경기는 우리 겁니다. [공격적]으로 갈까요?",
      why:"동점"};
  }
  function secShowLab(sug){
    var el=document.getElementById("m-secrep");
    if(!el||!sug)return false;
    var nm=(cfg.secretary&&cfg.secretary.name)||"비서";
    el.className="m-secrep on";
    el.innerHTML='<span class="msr-cast"></span><div class="msr-tx"><b>🔔 '
      +escLab(nm)+" 제보 · "+escLab(sug.tag)+"</b><span>"+escLab(sug.body)
      +'</span></div><button class="msr-go" data-act="secrep">전술 적용</button>'
      +'<button class="msr-x" data-act="secrepclose" aria-label="제보 닫기">✕</button>';
    var cast=el.querySelector(".msr-cast");
    var full=(cfg.secretary&&(cfg.secretary.full||cfg.secretary.art))||"";
    if(cast&&full)cast.innerHTML='<img class="msr-img" src="'+full+'" alt="" draggable="false">';
    commLab("🔔 비서 제보 — "+sug.body);
    return true;
  }
  function secHideLab(){
    var el=document.getElementById("m-secrep");
    if(el){el.className="m-secrep";el.innerHTML="";}
    if(secLab)secLab.timer=0;
  }
  function secTickLab(dt){
    if(!secLab)return;
    if(secLab.timer>0){secLab.timer-=dt;if(secLab.timer<=0)secHideLab();}
    if(secLab.fired||halftimeFlag||paused)return;
    var mn=minute();
    if(mn<55||mn>75)return;
    secLab.fired=1;secLab.min=mn;secLab.sug=secPickLab();secLab.timer=12;
    if(!autoOn&&!skipMode)secShowLab(secLab.sug);
  }

  /* v296 평점: 개인 기록 기반. 기존엔 6+골*1.1+승리0.4라 전원 6.4였다. */
  function ratingOfLab(p, minutes) {
    var st = stOf(p), mn = minutes == null ? Math.max(1, minute()) : minutes;
    var r = 6.0;
    r += st.goals * 1.05 + st.assists * 0.65 + st.keyPasses * 0.12;
    r += Math.min(st.onTarget, 5) * 0.09 + Math.min(st.shots, 6) * 0.025;
    r += Math.min(st.tackles, 6) * 0.10 + Math.min(st.intercepts, 6) * 0.11
       + Math.min(st.clears, 8) * 0.07 + Math.min(st.aerialWon, 6) * 0.05;
    r += Math.min(st.saves, 8) * 0.14;
    if (st.passes >= 8) r += (st.passOk / st.passes - 0.86) * 1.6;
    r += Math.min(st.passOk, 40) * 0.006;
    r -= st.turnovers * 0.09 + st.fouls * 0.18;
    if (p.line === "GK" || p.line === "DF") {
      if (S.score[1 - p.team] === 0 && mn >= 60) r += 0.35;      // 무실점
      r -= S.score[1 - p.team] * 0.10;
    }
    if (S.score[p.team] > S.score[1 - p.team]) r += 0.18;
    else if (S.score[p.team] < S.score[1 - p.team]) r -= 0.12;
    if (mn < 25) r = 6.0 + (r - 6.0) * (0.45 + mn / 45);          // 짧은 출전은 6.0 쪽으로
    return Math.round(clamp(r, 3.5, 10) * 10) / 10;
  }
  function hudState() {
    var pp = possPct();
    var hand = [], buffs = [];
    if (CMD) {
      hand = CMD.hand.map(function (key) {
        var def = DS.cardOf ? DS.cardOf(key) : null;
        if (!def) { return null; }
        var ace = aceForCard(def);
        return { key: def.key, name: def.name, cost: def.cost, tag: def.tag,
          color: def.color, icon: def.icon,
          ready: CMD.momentum >= def.cost && CMD.uses < CMD.limit,
          cooldown: 0, face: ace && ace.src && DS.Art ? DS.Art.headSrc(ace.src) : "",
          ace: ace ? ace.name : "", desc: def.desc };
      }).filter(Boolean);
      buffs = CMD.buffs.map(function (b) {
        return { key: b.key, left: Math.ceil(b.left), name: b.def.name,
          tag: b.def.tag, color: b.def.color, icon: b.def.icon, dur: b.dur,
          pct: Math.round(clamp(b.left / b.dur, 0, 1) * 100), ace: b.aceName || "" };
      });
    }
    var ratings = S.teams[0].players.map(function (p) {
      return { name: p.name, pos: p.posName || p.role, rating: ratingOfLab(p) };
    }).sort(function (a, b) { return b.rating - a.rating; });
    return { momentum: CMD ? Math.round(CMD.momentum) : 50, buffs: buffs, hand: hand,
      uses: CMD ? CMD.uses : 0, usesLeft: CMD ? Math.max(0, CMD.limit - CMD.uses) : 0,
      limit: CMD ? CMD.limit : 6,
      minute: minute(), score: [S.score[0], S.score[1]], poss: [pp, 100 - pp],
      shots: [S.stats.shots[0], S.stats.shots[1]],
      onTarget: [S.stats.onTarget[0], S.stats.onTarget[1]],
      xg: [Math.round(S.stats.xg[0] * 10) / 10, Math.round(S.stats.xg[1] * 10) / 10],
      mission: missionStateLab(), ratings: { top: ratings.slice(0, 2), low: ratings.slice(-2).reverse() },
      tired: S.teams[0].players.filter(function (p) { return stamOf(p) < 62; })
        .map(function (p) { return { name: p.name, pos: p.posName || p.role, stam: stamOf(p) }; }),
      pitch: S.teams[0].players.map(function (p) {
        return { name: p.name, pos: p.posName || p.role,
          stam: stamOf(p),
          rating: ratingOfLab(p), face: p.src && DS.Art ? DS.Art.headSrc(p.src) : "" };
      }),
      kick: null, lab: true, phase: S.phase, msg: S.msg };
  }
  function paintChrome() {
    var gf = document.getElementById("m-gf"), ga = document.getElementById("m-ga");
    var ck = document.getElementById("m-clock");
    if (gf) { gf.textContent = S.score[0]; }
    if (ga) { ga.textContent = S.score[1]; }
    if (ck) { ck.textContent = Math.floor(minute()) + "'"; }
    var sit = document.getElementById("m-sit");
    if (sit && pres && pres.bannerT > 0) { sit.style.opacity = "0"; }
    else if (sit && S.msgT > 0) {
      sit.innerHTML = "<i></i><b>" + S.msg + "</b><span>" +
        (cfg.homeShort || "") + " " + S.score[0] + " : " + S.score[1] + " " + (cfg.awayShort || "") + "</span>";
      sit.style.opacity = "1";
    } else if (sit) { sit.style.opacity = "0"; }
    var handEl=document.getElementById("m-hand");
    if(handEl)handEl.classList.toggle("hint295",!!(cardHint&&cardHint.on));
    /* 중계 줄은 commLab(이벤트)이 담당 — 상황 필과 중복 표시하지 않는다 */
  }
  function buildResult() {
    var played = (CMD && CMD.played && CMD.played.length) ? CMD.played
      : S.teams[0].players.map(function (p) {
          return { id: p.id, name: p.name, role: p.role, pos: p.posName || p.role, inMin: 0, outMin: null }; });
    var ratings = played.map(function (r) {
      var g = S.goalLog.filter(function (x) { return x.scorerId === r.id; }).length;
      var cur = S.teams[0].players.filter(function (p) { return p.id === r.id; })[0];
      var st = (cur && cur.id === r.id) ? stOf(cur) : (r.statSnap || newStat());
      var mins = Math.max(1, Math.round((r.outMin == null ? 90 : r.outMin) - r.inMin));
      return { id: r.id, name: r.name, role: r.role, pos: r.pos,
        goals: g, assists: st.assists,
        rating: cur && cur.id === r.id ? ratingOfLab(cur, mins)
          : Math.round(clamp(6 + g * 1.05 + st.assists * 0.65 + st.keyPasses * 0.12
              + Math.min(st.tackles, 6) * 0.10 + Math.min(st.intercepts, 6) * 0.11
              + Math.min(st.clears, 8) * 0.07 - st.turnovers * 0.09, 3.5, 10) * 10) / 10,
        mvp: false, shots: st.shots, shotsOn: st.onTarget, keyPasses: st.keyPasses,
        clears: st.clears, intercepts: st.intercepts,
        tackles: st.tackles, blocks: st.blocks,
        passes: st.passes, passOk: st.passOk,
        saves: st.saves,
        goalsAgainst: (cur && cur.line === "GK") ? S.score[1] : 0,
        cleanSheet: (S.score[1] === 0 && cur && (cur.line === "GK" || cur.line === "DF")) ? 1 : 0,
        subIn: r.inMin > 0, subbedOut: r.outMin != null, mom: false };
    });
    var best = ratings.slice().sort(function (a, b) { return b.rating - a.rating; })[0];
    if (best) { best.mvp = true; best.mom = true; }
    var pp = possPct();
    var minutes = {};
    played.forEach(function (r) {
      minutes[r.id] = Math.max(1, Math.round((r.outMin == null ? 90 : r.outMin) - r.inMin));
    });
    return {
      homeScore: S.score[0], awayScore: S.score[1],
      half: [[S.halfScore[0], S.halfScore[1]],
             [S.score[0] - S.halfScore[0], S.score[1] - S.halfScore[1]]],
      goals: S.goalLog.map(function (x) {
        return { min: x.min, half: x.min <= 45 ? 0 : 1, side: x.team === 0 ? "home" : "away",
          name: x.scorerName || (x.scorer ? x.scorer.name : ""),
          assist: x.assistName || (x.assist ? x.assist.name : "") };
      }),
      cautions: S.cautions.slice(), ratings: ratings,
      mvp: best ? { name: best.name } : null, mvpRating: best ? best.rating : 6,
      shots: { home: S.stats.shots[0], away: S.stats.shots[1] },
      passes: S.stats.passes[0] + S.stats.passes[1],
      tackles: S.stats.tackles[0] + S.stats.tackles[1], passesHome: S.stats.passes[0], passesAway: S.stats.passes[1],
      tacklesHome: S.stats.tackles[0], tacklesAway: S.stats.tackles[1],
      saves: S.stats.saves[0], savesAway: S.stats.saves[1],
      savesAll: S.stats.saves[0] + S.stats.saves[1], claims: S.claims[0],
      possession: [pp, 100 - pp],
      cards: CMD ? CMD.uses : 0, momentum: CMD ? Math.round(CMD.momentum) : 50,
      xg: [Math.round(S.stats.xg[0] * 10) / 10, Math.round(S.stats.xg[1] * 10) / 10],
      touch: CMD ? touchStateLab() : (cfg.touch || {}), v29: null, matchup: null,
      opponent: { formation: cfg.awayFormation, style: cfg.awayTacticStyle || "",
        styleName: cfg.awayManagerStyle || "", posture: "", manager: cfg.awayManagerName || "" },
      ours: { formation: cfg.homeFormation, style: cfg.homeTacticStyle || "balanced",
        manager: cfg.managerName || "" },
      stamina: S.teams[0].players.map(function (p) {
        return { name: p.name, pos: p.posName || p.role,
          stam: stamOf(p) }; }),
      minutes: minutes, tele: null, v19: null, v40: null,
      subs: CMD ? CMD.subLog.slice() : [],
      mission: missionStateLab(),
      v44: { rival: !!(cfg.v44 && cfg.v44.rival), rivalName: (cfg.v44 && cfg.v44.rivalName) || "",
        baseMomentum: (cfg.v44 && cfg.v44.baseMomentum) || 40 },
      v196: null, lab287: true, lab290: true, lab293: true, lab296: true, lab298: true,
      cornerStats: JSON.parse(JSON.stringify(S.cornerStats))
    };
  }
  function finish() {
    if (ended) { return; }
    ended = true; running = false; paused = false;
    cancelAnimationFrame(raf);
    if (S) { S.msg = "경기 종료 " + S.score[0] + " : " + S.score[1]; S.msgT = 3;
      emitEvent("full","경기 종료",S.score[0]+" : "+S.score[1]); draw(); paintChrome(); }
    try{ if(DS.Bgm){ DS.Bgm.setIntensity("normal"); DS.Bgm.setHalf(false);
      DS.Bgm.play("lobby",1.2); } }catch(e){}
    var res = buildResult();
    var cb = cfg && cfg.onEnd;
    setTimeout(function () { if (cb) { cb(res); } }, 900);
  }
  function loop(ts) {
    if (!running) { return; }
    raf = requestAnimationFrame(loop);
    var dt = Math.min((ts - lastTs) / 1000 || 0.016, 0.05); lastTs = ts;
    if (!paused && !halftimeFlag) {
      presTick(dt); missionTickLab(); secTickLab(dt);
      simAcc += dt * speedMul;
      if (simAcc > 0.5) { simAcc = 0.5; } // 렉 스파이럴 방지 (이때만 스킵과 갈릴 수 있음)
      while (simAcc >= 1 / 60 && running && !halftimeFlag) {
        step(1 / 60); simAcc -= 1 / 60;
        if (!halfDone && S.clock >= MATCH_SEC / 2) {
          halfDone = true; halftimeFlag = true; paused = true;
          S.halfScore = S.score.slice(); S.msg = "하프타임"; S.msgT = 3;
          emitEvent("halftime","하프타임",S.score[0]+" : "+S.score[1]);
          try{ if(DS.Bgm)DS.Bgm.setHalf(true); }catch(e){}
          if (cfg.onHalftime) { try { cfg.onHalftime(); } catch (e) {} }
          if (autoOn) { resumeLab(true); }
          break;
        }
        if (S.clock >= MATCH_SEC) { finish(); break; }
      }
    }
    if (S && cv) { draw(); paintChrome(); }
    hudT += dt;
    if (hudT > 0.25 && cfg && cfg.onHud) { hudT = 0; try { cfg.onHud(hudState()); } catch (e) {}
      /* 막판 접전 클라이맥스 레이어 */
      var fx2=ensureFx(), wantI=(minute()>=78&&Math.abs(S.score[0]-S.score[1])<=1)?"climax":"normal";
      if(fx2.inten!==wantI){ fx2.inten=wantI;
        try{ if(DS.Bgm)DS.Bgm.setIntensity(wantI); }catch(e){} } }
  }
  function resumeLab(secondHalf) {
    if (halftimeFlag && secondHalf) {
      kickoff(1);
      if (CMD && CMD.talk) {
        S.msg = "팀 토크 · " + M.talkState().label; S.msgT = 2.4;
        recomputeParams();
      }
    }
    halftimeFlag = false; paused = false;
    try{ if(DS.Bgm)DS.Bgm.setHalf(false); }catch(e){}
  }
  function startLab(c) {
    cfg = c || {}; ended = false; halfDone = false; halftimeFlag = false;
    paused = false; skipMode = false; cmds = []; simAcc = 0;
    cv = document.getElementById("m-pitch");
    if (!cv) { return Old.start(c); }
    ctx = cv.getContext("2d");
    global.__labDpr = Math.min(global.devicePixelRatio || 1, 2);
    var seed = (cfg.seed || (Date.now() % 100000)) >>> 0;
    var hRes = resolveLabForm(cfg.homeFormation) || resolveLabForm("4-3-3");
    var aRes = resolveLabForm(cfg.awayFormation) || resolveLabForm("4-4-2");
    reset(seed, hRes.family, aRes.family, hRes, aRes);
    bindPlayers(0, cfg.lineup);
    bindPlayers(1, cfg.awayPlayers);
    pres = { bannerT: 0, comm: [], sfxLog: [], bannerLog: [] };
    cardHint = { n: 0, cd: 0, on: false };
    secLab = { fired: 0, min: -1, sug: null, applied: 0, timer: 0 };
    if (cfg.v42 && cfg.v42.handicap) { S.score[1] += cfg.v42.handicap; } // 타워 핸디캡
    initCmd();
    initMissionLab();
    camMode = "full"; showFace = true; showShape = false; showLabel = false; showTend = false;
    speedMul = cfg.initialSpeed || 2;
    running = true; lastTs = performance.now();
    /* v294 전용 경기 BGM: 새 엔진이 구 엔진 시작 경로를 안 타 테마 전환이 없었다 */
    try{ if(DS.Bgm){ DS.Bgm.setIntensity("normal"); DS.Bgm.setHalf(false);
      DS.Bgm.play((cfg.v100&&cfg.v100.big)?"bigmatch":"match",0.4); } }catch(e){}
    resize(); draw(); paintChrome();
    if (cfg.onHud) { try { cfg.onHud(hudState()); } catch (e) {} }
    cancelAnimationFrame(raf); raf = requestAnimationFrame(loop);
  }
  function skipLab() {
    if (!running) { return; }
    skipMode = true;
    var guard = 0;
    while (running && S.clock < MATCH_SEC && guard++ < 60000) {
      if (halftimeFlag) { resumeLab(true); }
      step(1 / 60); missionTickLab(); // v298 관전과 같은 dt — 스킵 결과가 관전과 일치
      if (!halfDone && S.clock >= MATCH_SEC / 2) {
        halfDone = true; S.halfScore = S.score.slice(); kickoff(1);
      }
    }
    finish();
  }

  /* ---- v289 명령 실구현: 카드/전술/교체/팀토크 ---- */
  var TOUCH_OPTS = {
    mentality: ["defensive", "balanced", "attacking", "allout"],
    pressing: ["passive", "low", "normal", "high", "gegen"],
    line: ["very_deep", "deep", "standard", "high", "very_high"],
    focus: ["balance", "left", "center", "right"]
  };
  var TOUCH_LABEL = {
    mentality: { defensive: "수비적", balanced: "균형", attacking: "공격적", allout: "총공세" },
    pressing: { passive: "소극", low: "낮음", normal: "표준", high: "강함", gegen: "전방압박" },
    line: { very_deep: "아주 낮게", deep: "낮게", standard: "표준", high: "높게", very_high: "아주 높게" },
    focus: { balance: "양쪽 루트", left: "좌측", center: "중앙", right: "우측" }
  };
  function initCmd() {
    var deck = (cfg.deck && cfg.deck.length ? cfg.deck.slice()
      : (DS.DEFAULT_DECK || ["bpress", "bguard", "bpass"]).slice())
      .filter(function (k) { return DS.cardOf && DS.cardOf(k); });
    if (!deck.length) { deck = ["bpress", "bguard", "bpass"]; }
    var touch = { mentality: "balanced", pressing: "normal", line: "standard", focus: "balance" };
    if (cfg.touch) {
      Object.keys(touch).forEach(function (k) {
        if (TOUCH_OPTS[k].indexOf(cfg.touch[k]) >= 0) { touch[k] = cfg.touch[k]; }
      });
    }
    var mentMap = { defense: "defensive", defensive: "defensive", balanced: "balanced",
                    attack: "attacking", attacking: "attacking", allout: "allout" };
    CMD = {
      touch: touch,
      ctac: { line: cfg.ctac && typeof cfg.ctac.line === "number" ? cfg.ctac.line : 50,
              press: cfg.ctac && typeof cfg.ctac.press === "number" ? cfg.ctac.press : 50,
              wide: cfg.ctac && typeof cfg.ctac.wide === "number" ? cfg.ctac.wide : 50 },
      tactic: cfg.tactics || "balanced",
      homeStyle: cfg.homeTacticStyle || "balanced",
      awayStyle: cfg.awayTacticStyle || "balanced",
      hand: deck.slice(0, 3), queue: deck.slice(3),
      momentum: clamp(((cfg.v44 && cfg.v44.baseMomentum) || 40)
        + ((cfg.v42 && cfg.v42.momStart) || 0), 0, 100), // v297 MP부스트/감독
      uses: 0, limit: clamp((cfg.cardQuota && cfg.cardQuota.uses) || 6, 1, 6),
      gap: (cfg.cardQuota && cfg.cardQuota.gap) || 14, autoT: 0,
      buffs: [], talk: null, changes: 0, lastTouch: null,
      bench: (cfg.bench || []).map(function (b) {
        return { player: b.player || b, pos: b.pos || (b.player && b.player.pos) || "",
                 rating: b.rating || (DS.ratingOf && b.player ? DS.ratingOf(b.player) : 0),
                 used: false };
      }),
      subsLeft: 5, subLog: [],
      played: S.teams[0].players.map(function (p) {
        return { id: p.id, name: p.name, role: p.role, pos: p.posName || p.role,
                 inMin: 0, outMin: null };
      }),
      aceTarget: null, isolateTarget: null, markMan: null, p: null
    };
    if (mentMap[CMD.tactic] && !cfg.touch) { CMD.touch.mentality = mentMap[CMD.tactic]; }
    pickMarkTargets();
    recomputeParams();
  }
  function pickMarkTargets() {
    if (!CMD || !S) { return; }
    var opp = S.teams[1].players.filter(function (q) { return q.line !== "GK"; });
    CMD.isolateTarget = opp.filter(function (q) { return q.role === "ST"; })[0] ||
      opp.slice().sort(function (a, b) { return b.at.ovr - a.at.ovr; })[0] || null;
    CMD.aceTarget = opp.slice().sort(function (a, b) {
      return (b.at.ovr + (b.line === "FW" ? 6 : 0)) - (a.at.ovr + (a.line === "FW" ? 6 : 0));
    })[0] || null;
    var target = CMD.aceTarget;
    CMD.markMan = S.teams[0].players.filter(function (q) {
      return q.line === "DF" || q.role === "DM";
    }).sort(function (a, b) { return b.at.defend - a.at.defend; })[0] || null;
    return target;
  }
  function pushHudLab() {
    if (cfg && cfg.onHud && S) { try { cfg.onHud(hudState()); } catch (e) {} }
    if (S && cv) { draw(); paintChrome(); }
  }
  function applyCardLab(def) {
    var ace = aceForCard(def);
    CMD.buffs = CMD.buffs.filter(function (b) { return b.key !== def.key; });
    var dur298 = Math.round(def.dur * 1.34); // v298 지속 ×1.34: 168초 경기 기준 비중을 225초로 복원 (증량 A/B 이득 0이라 강도는 유지)
    CMD.buffs.push({ key: def.key, def: def, left: dur298, dur: dur298,
                     aceName: ace ? ace.name : "", ace: ace });
    pickMarkTargets();
    recomputeParams();
    S.msg = def.name + " 발동"; S.msgT = 2.2;
    /* 즉시 장면이 필요한 카드 */
    if (def.key === "roar") { CMD.momentum = clamp(CMD.momentum + 12, 0, 100); }
    if ((def.key === "gegen" || def.key === "trigger" || def.key === "bpress") && S.poss === 1) {
      S.trapT = Math.max(S.trapT, 2); assignPress();
    }
    if (def.key === "setpiece" && !S.setpiece) {
      /* 연습한 세트피스 루틴 장면: 공격 코너 대형을 실제로 세운다 */
      startCorner(0, S.ball.y);
      S.msg = "세트피스 트릭 — 코너 루틴"; S.msgT = 2.2;
    }
    if (def.key === "jokersub") {
      S.teams[0].players.forEach(function (q) { if (q.subbedIn != null) { q.jokerSub = true; } });
    }
    if (cfg && cfg.onCard) { try { cfg.onCard(def.key, ace ? ace.name : ""); } catch (e) {} }
    pushHudLab();
    return true;
  }
  function playCardLab(key, qa) {
    if (!running || !CMD) { return false; }
    var def = DS.cardOf ? DS.cardOf(key) : null;
    if (!def) { return false; }
    if (!qa) {
      var idx = CMD.hand.indexOf(key);
      var cost = Math.max(1, def.cost - ((cfg.v42 && cfg.v42.cardCost) || 0));
      if (idx < 0 || CMD.uses >= CMD.limit || CMD.momentum < cost) { return false; }
      CMD.momentum = clamp(CMD.momentum - cost, 0, 100);
      CMD.uses++;
      CMD.hand.splice(idx, 1);
      CMD.hand.push(CMD.queue.length ? CMD.queue.shift() : key);
      if (CMD.queue.length || CMD.hand.length < 3) { CMD.queue.push(key); }
      /* 덱=손패 3장뿐이면 큐에 넣지 않아 중복 방지 (구 엔진 v283 규칙) */
      if (CMD.hand.length + CMD.queue.length > Math.max(3, (cfg.deck || []).length)) {
        CMD.queue.pop();
      }
    }
    cmds.push({ k: "playCard", args: [key], min: Math.round(minute()) }); sfxLab("card");
    return applyCardLab(def);
  }
  function autoCardTick(dt) {
    if (!autoOn || !CMD || halftimeFlag) { return; }
    CMD.autoT -= dt;
    if (CMD.autoT > 0 || CMD.uses >= CMD.limit) { return; }
    var mn = minute(), diff = S.score[0] - S.score[1];
    var ready = CMD.hand.map(function (k) { return DS.cardOf(k); })
      .filter(function (d) {
        if (!d || CMD.momentum < d.cost + 8 || mn < 12) { return false; }
        if (d.key === "lastmin") { return mn >= 70 && diff <= 0; }
        if (d.key === "parkbus") { return diff > 0 && mn >= 55; }
        if (d.key === "setpiece") { return mn >= 30 && diff <= 0; }
        if (d.key === "control") { return diff > 0; }
        if (d.key === "counter" || d.key === "joker") { return diff <= 0; }
        return true;
      })
      .sort(function (a, b) { return a.cost - b.cost; })[0];
    if (ready && playCardLab(ready.key)) { CMD.autoT = CMD.gap; }
  }
  function setTouchLab(key, val) {
    if (!CMD || !TOUCH_OPTS[key] || TOUCH_OPTS[key].indexOf(val) < 0) { return false; }
    if (CMD.touch[key] === val) { return false; }
    var from = CMD.touch[key];
    CMD.touch[key] = val; CMD.changes++;
    CMD.lastTouch = { min: Math.round(minute()), key: key, from: from, to: val };
    recomputeParams();
    if (S) { S.msg = "지시 · " + TOUCH_LABEL[key][val]; S.msgT = 1.8; }
    cmds.push({ k: "setTouch", args: [key, val], min: Math.round(minute()) });
    if (cfg && cfg.onTouch) { try { cfg.onTouch(touchStateLab()); } catch (e) {} }
    pushHudLab();
    return true;
  }
  function touchStateLab() {
    var p = CMD ? cmdP(0) : baseParams();
    var df = S ? S.teams[0].players.filter(function (q) { return q.line === "DF"; }) : [];
    var lineX = df.length ? df.reduce(function (a, q) { return a + q.x; }, 0) / df.length : 0;
    return {
      mentality: CMD.touch.mentality, pressing: CMD.touch.pressing,
      line: CMD.touch.line, focus: CMD.touch.focus,
      labels: { mentality: TOUCH_LABEL.mentality[CMD.touch.mentality],
                pressing: TOUCH_LABEL.pressing[CMD.touch.pressing],
                line: TOUCH_LABEL.line[CMD.touch.line],
                focus: TOUCH_LABEL.focus[CMD.touch.focus] },
      shape: { name: S ? S.teams[0].form : "", bank: 0, bankW: 0,
               width: Math.round(p.width * 100) / 100, press: Math.round(p.press * 10) / 10,
               runs: Math.round(p.run * 100) / 100, fbPush: 0 },
      lineY: Math.round(lineX * 10) / 10,
      block: { dfY: Math.round(lineX * 10) / 10, mfY: 0, fwY: 0,
               widthK: Math.round(p.width * 100) / 100, pull: 0 },
      press: { n: p.press >= .7 ? 3 : p.press <= -.7 ? 1 : 2,
               radius: 0, value: Math.round(p.press * 10) / 10 },
      focusX: CMD.touch.focus === "left" ? 22 : CMD.touch.focus === "right" ? 78 : 50,
      changes: CMD.changes, callout: 0, callouts: CMD.changes,
      draw: 0, rect: null, last: CMD.lastTouch, lab: true
    };
  }
  function subStateLab() {
    if (!running || !CMD) { return null; }
    var onPitch = S.teams[0].players.map(function (p) {
      return { id: p.id, name: p.name, role: p.role, pos: p.posName || p.role,
        rating: p.src && DS.ratingOf ? DS.ratingOf(p.src) : p.at.ovr,
        off: false, stam: stamOf(p),
        stam0: Math.round(p.at.stamina),
        cond: p.src && typeof p.src.cond === "number" ? Math.round(p.src.cond) : 100,
        allRounder: !!(p.src && p.src.allRounder) };
    });
    var onIds = {}; onPitch.forEach(function (r) { onIds[r.id] = 1; });
    var bench = CMD.bench.filter(function (b) { return !b.used && !onIds[b.player.id]; })
      .map(function (b) {
        return { id: b.player.id, name: b.player.name, pos: b.pos,
          rating: b.rating, used: false,
          cond: typeof b.player.cond === "number" ? Math.round(b.player.cond) : 100,
          allRounder: !!b.player.allRounder };
      });
    return { onPitch: onPitch, bench: bench, subsLeft: CMD.subsLeft, subsMax: 5,
      usedN: CMD.subLog.length, minute: Math.round(minute()),
      score: S.score[0] + " : " + S.score[1], halftime: halftimeFlag,
      subs: CMD.subLog.map(function (x) {
        return { min: x.min, out: x.out, inn: x.inn, pos: x.pos }; }), lab: true };
  }
  function adviceStateLab() {
    if (!running || !CMD) { return null; }
    var st = subStateLab();
    return { minute: Math.round(minute()), score: S.score.slice(),
      subsLeft: CMD.subsLeft, subsMax: 5,
      subs: st.subs,
      onPitch: st.onPitch.map(function (r) {
        var p = S.teams[0].players.filter(function (q) { return q.id === r.id; })[0];
        return { id: r.id, name: r.name, pos: r.pos, role: r.role,
          number: p && p.src ? (p.src.number || 0) : 0,
          ovr: r.rating, rating: p ? ratingOfLab(p) : 6.0, stam: r.stam, cond: r.cond,
          allRounder: r.allRounder, yellows: p ? (p.yellows || 0) : 0,
          apt: p && p.src && p.src.apt ? p.src.apt : {},
          aptSlot: 5, aptBest: 5 };
      }),
      bench: st.bench.map(function (r) {
        var b = CMD.bench.filter(function (x) { return x.player.id === r.id; })[0];
        return { id: r.id, name: r.name, pos: r.pos,
          number: b && b.player ? (b.player.number || 0) : 0,
          ovr: r.rating, apt: b && b.player && b.player.apt ? b.player.apt : {},
          cond: r.cond, allRounder: r.allRounder, used: false };
      }),
      halftime: halftimeFlag, lab: true };
  }
  function substituteLab(inId, outId) {
    if (!running || !CMD || CMD.subsLeft <= 0) { return false; }
    var slot = S.teams[0].players.filter(function (q) { return q.id === outId; })[0];
    var entry = CMD.bench.filter(function (b) {
      return b.player.id === inId && !b.used; })[0];
    if (!slot || !entry) { return false; }
    var outName = slot.name, mn = Math.round(minute());
    var rec = CMD.played.filter(function (r) { return r.id === outId && r.outMin == null; })[0];
    if (rec) { rec.outMin = mn; rec.statSnap = Object.assign({}, stOf(slot)); }
    entry.used = true; CMD.subsLeft--;
    slot.src = entry.player; slot.id = entry.player.id;
    slot.name = entry.player.name || slot.role;
    slot.posName = entry.pos || entry.player.pos || slot.role;
    var at = attrsOf(entry.player); if (at) { slot.at = at; }
    slot.at.stamina = Math.max(slot.at.stamina, 88); /* 신선한 다리 */
    slot.tend = tendOf(entry.player, slot); slot.stat = newStat(); slot.markedBy = null;
    slot.yellows = 0; // 전임자 경고 승계 방지
    slot.subbedIn = mn; slot.jokerSub = buffOn("jokersub");
    slot.state = "shape"; slot.pressRole = 0;
    try {
      var im = new Image();
      im.src = DS.Art && DS.Art.headSrc ? DS.Art.headSrc(entry.player) : "";
      slot.faceImg = im;
    } catch (e) { slot.faceImg = null; }
    CMD.played.push({ id: slot.id, name: slot.name, role: slot.role,
                      pos: slot.posName, inMin: mn, outMin: null });
    CMD.subLog.push({ min: mn, out: outName, inn: slot.name, pos: slot.role,
                      outId: outId, inId: inId });
    CMD.momentum = clamp(CMD.momentum + 2, 0, 100);
    S.msg = "교체 " + outName + " → " + slot.name; S.msgT = 2.2;
    cmds.push({ k: "substitute", args: [inId, outId], min: mn });
    pushHudLab();
    return true;
  }
  /* ---- DS.Match 래퍼: 새 엔진 실행 중에는 최소 계약만, 나머지는 구 엔진 위임 ---- */
  var M = {};
  Object.keys(Old).forEach(function (k) { M[k] = Old[k]; });
  Object.defineProperty(M, "running", { get: function () { return running || Old.running; } });
  Object.defineProperty(M, "paused", { get: function () { return running ? paused : Old.paused; } });
  Object.defineProperty(M, "halftime", { get: function () { return running ? halftimeFlag : Old.halftime; } });
  M.start = function (c) {
    if (!labOn) { return Old.start(c); }
    return startLab(c);
  };
  M.stop = function () {
    if (running) { running = false; cancelAnimationFrame(raf);
      try{ if(DS.Bgm){ DS.Bgm.setIntensity("normal"); DS.Bgm.setHalf(false);
        DS.Bgm.play("lobby",0.35); } }catch(e){}
      return; }
    return Old.stop && Old.stop();
  };
  M.pause = function () { if (running) { paused = true; return; } return Old.pause && Old.pause(); };
  M.resume = function (second) {
    if (running) { resumeLab(second !== false && halftimeFlag); return; }
    return Old.resume && Old.resume(second);
  };
  M.setSpeed = function (v) {
    if (running) { speedMul = v || 1; return; }
    return Old.setSpeed && Old.setSpeed(v);
  };
  M.skipToEnd = function () { if (running) { return skipLab(); } return Old.skipToEnd && Old.skipToEnd(); };
  M.isSkipUI = function () { return running ? skipMode : (Old.isSkipUI && Old.isSkipUI()); };
  M.setAutoState = function (v) { autoOn = !!v; if (Old.setAutoState) { Old.setAutoState(v); } };
  M.setAuto = function (v) { autoOn = !!v; if (!running && Old.setAuto) { return Old.setAuto(v); } return autoOn; };
  M.isAuto = function () { return running ? autoOn : (Old.isAuto && Old.isAuto()); };
  M.resize = function () { if (running && cv) { resize(); draw(); return; } return Old.resize && Old.resize(); };
  M.toggleView = function () {
    if (running) { camMode = camMode === "full" ? "zoom" : "full"; cam.x = S.ball.x; cam.y = S.ball.y; draw(); return camMode; }
    return Old.toggleView && Old.toggleView();
  };
  M.viewState = function () { return running ? { mode: camMode } : (Old.viewState && Old.viewState()); };
  M.toggleIso = function () { if (running) { return true; } return Old.toggleIso && Old.toggleIso(); };
  M.isoState = function () { return running ? { on: true } : (Old.isoState && Old.isoState()); };
  /* v289 명령 실구현 (구 엔진 실행 중에는 구 엔진으로 위임) */
  M.playCard = function (key) {
    return running ? playCardLab(key) : (Old.playCard && Old.playCard(key)); };
  M.qaCard = function (key) {
    return running ? playCardLab(key, true) : (Old.qaCard && Old.qaCard(key)); };
  M.v131Mom = function (v) {
    if (running && CMD) { CMD.momentum = clamp(v == null ? 100 : v, 0, 100); pushHudLab(); return CMD.momentum; }
    return Old.v131Mom && Old.v131Mom(v); };
  M.setTouch = function (key, val) {
    return running ? setTouchLab(key, val) : (Old.setTouch && Old.setTouch(key, val)); };
  M.setTactics = function (t) {
    if (!running) { return Old.setTactics && Old.setTactics(t); }
    var ment = { defense: "defensive", defensive: "defensive", balanced: "balanced",
                 attack: "attacking", attacking: "attacking", allout: "allout" }[t];
    if (!ment) { return false; }
    CMD.tactic = t;
    if (CMD.touch.mentality === ment) { recomputeParams(); return true; }
    return setTouchLab("mentality", ment);
  };
  M.setCustomTactics = function (v) {
    if (!running) { return Old.setCustomTactics && Old.setCustomTactics(v); }
    if (v) {
      ["line", "press", "wide"].forEach(function (k) {
        if (typeof v[k] === "number") { CMD.ctac[k] = clamp(v[k], 0, 100); }
      });
      recomputeParams(); pushHudLab();
    }
    return M.ctacState();
  };
  M.ctacState = function () {
    if (!running || !CMD) { return Old.ctacState && Old.ctacState(); }
    var p = cmdP(0);
    return { line: CMD.ctac.line, press: CMD.ctac.press, wide: CMD.ctac.wide,
      lineOffset: Math.round(p.line * 10) / 10,
      pressOffset: Math.round(p.press * 10) / 10,
      wing: Math.round(p.width * 100) / 100,
      lock: { home: 0, away: 0 }, formFactor: 1, formAway: 1, lab: true };
  };
  M.substitute = function (inId, outId) {
    return running ? substituteLab(inId, outId)
      : (Old.substitute && Old.substitute(inId, outId)); };
  M.teamTalk = function (key) {
    if (!running) { return Old.teamTalk && Old.teamTalk(key); }
    CMD.talk = ["fire", "pace", "push"].indexOf(key) >= 0 ? key : null;
    recomputeParams();
    cmds.push({ k: "teamTalk", args: [key], min: Math.round(minute()) });
    return M.talkState();
  };
  M.talkState = function () {
    if (!running || !CMD) { return Old.talkState && Old.talkState(); }
    var names = { fire: "정신 차려, 아직 안 끝났어", pace: "우리 페이스 그대로 가자",
                  push: "더 밀어붙여" };
    return { key: CMD.talk, label: CMD.talk ? names[CMD.talk] : "중립(선택 없음)",
      keyLabel: CMD.talk ? names[CMD.talk] : "", name: CMD.talk ? names[CMD.talk] : "",
      fx: "", eng: null, window: null, window15: false,
      half: halfDone ? 2 : 1, minute: Math.round(minute()), lab: true };
  };
  M.drawerPause269 = function (on) {
    if (!running) { return Old.drawerPause269 && Old.drawerPause269(on); }
    if (on) { if (!paused && !halftimeFlag) { paused = true; return true; } return false; }
    if (paused && !halftimeFlag) { paused = false; return true; }
    return false;
  };
  M.adviceState = function () {
    return running ? adviceStateLab() : (Old.adviceState && Old.adviceState()); };
  M.handState = function () {
    return running ? hudState() : (Old.handState && Old.handState()); };
  M.subState = function () {
    return running ? subStateLab() : (Old.subState && Old.subState()); };
  M.touchState = function () {
    return running && CMD ? touchStateLab() : (Old.touchState && Old.touchState()); };
  M.hudNow = function () { return running ? hudState() : (Old.hudNow && Old.hudNow()); };
  M.rotPause = function (on) {
    if (!running) { return Old.rotPause && Old.rotPause(on); }
    if (on) { if (!paused) { paused = true; return true; } return false; }
    if (paused && !halftimeFlag) { paused = false; return true; }
    return false;
  };
  M.tipFor = function (when) {
    return running ? null : (Old.tipFor && Old.tipFor(when)); };
  M.matchupState = function () {
    return running ? null : (Old.matchupState && Old.matchupState()); };
  M.applySecReport = function () {
    if (!running) { return Old.applySecReport && Old.applySecReport(); }
    if (!secLab || !secLab.sug) { return false; }
    var sug = secLab.sug;
    setTouchLab("focus", sug.focus);
    if (sug.mentality) { setTouchLab("mentality", sug.mentality); }
    secLab.applied = 1;
    secHideLab();
    S.msg = "비서 제보 적용 — " + sug.tag; S.msgT = 2.2;
    commLab("📣 비서 제보를 받아들였습니다 — " + sug.tag + " 지시 적용.");
    pushHudLab();
    return true;
  };
  M.dismissSecReport = function () {
    if (!running) { return Old.dismissSecReport && Old.dismissSecReport(); }
    secHideLab(); return true;
  };
  M.secReportNow = function () {
    if (!running) { return Old.secReportNow && Old.secReportNow(); }
    secLab.fired = 1; secLab.min = minute(); secLab.sug = secPickLab();
    secLab.timer = 12; secShowLab(secLab.sug);
    return { tag: secLab.sug.tag, body: secLab.sug.body, focus: secLab.sug.focus,
             mentality: secLab.sug.mentality, at: minute() };
  };
  /* v290 검증 훅: 세트피스/퇴장/미션을 강제해 장면을 확인한다 */
  M.qaSetpiece = function (kind, team) {
    if (!running || !S) { return false; }
    team = team === 1 ? 1 : 0;
    if (kind === "corner") { startCorner(team, 20); }
    else if (kind === "throw") { startThrow(team, 55, 47); }
    else if (kind === "goalkick") { startGoalKick(team, 10); }
    else if (kind === "pk") { var w = toWorld(team, 89, 0);
      startSetpiece("pk", team, w.x, 0, "페널티킥 — QA"); }
    else if (kind === "fk") { var w2 = toWorld(team, 76, 8);
      startFreeKick(team, w2.x, w2.y, "QA"); }
    else { return false; }
    draw(); paintChrome();
    return S.setpiece ? S.setpiece.kind : false;
  };
  M.qaRed = function (team) {
    if (!running || !S) { return false; }
    var p = S.teams[team === 1 ? 1 : 0].players
      .filter(function (q) { return q.line === "DF"; })[0];
    if (!p) { return false; }
    sendOff(p, "QA 퇴장"); draw(); paintChrome();
    return S.teams[p.team].players.length;
  };
  M.mission = function () {
    return running ? missionStateLab() : (Old.mission && Old.mission()); };
  M.qaCardClear = function () { /* 검증용: 활성 카드만 걷어 파라미터 전후 비교 */
    if (CMD) { CMD.buffs = []; recomputeParams(); pushHudLab(); }
    return CMD ? CMD.buffs.length : -1;
  };
  M.labCardKeys = function () { return Object.keys(CARD_FX); };
  M.qaCamBubble = function (kind) { /* 검증용: 당김+말풍선 강제 발동 */
    if (!running || !S) return false;
    var fx = ensureFx(); fx.bubbleCd = 0; fx.camCd = 0;
    var owner = S.ball.owner || S.teams[0].players[9];
    var ok = camPullFx(kind || "break",
      { follow: owner, team: owner.team, zoom: 1.85, dur: 2.4, text: 1 });
    draw(); return ok;
  };
  M.qaCorner = function (team) { /* v296 검증용: 코너 장면 강제 */
    if (!running) return false;
    S.ball.flight = null; S.ball.owner = null;
    startCorner(team === 1 ? 1 : 0, 10);
    return true;
  };
  /* v292 검증 훅: 전종 해결 여부 + 상성 번역값 */
  M.labFormations = function () {
    var keys = (DS.ALL_FORMATION_KEYS || []).slice();
    var variants = Object.keys(DS.FORMATIONS || {}).filter(function (k) {
      return DS.FORMATIONS[k].variant; });
    return { families: keys.map(function (k) {
        var r = resolveLabForm(k);
        return { key: k, family: r && r.family, n: r && r.defs.length,
          roles: r && r.defs.map(function (d) { return d.r; }).join(",") }; }),
      variants: variants.map(function (k) {
        var r = resolveLabForm(k);
        return { key: k, family: r && r.family, kind: r && r.kind,
          n: r && r.defs.length }; }) };
  };
  M.labMatchup = function (a, b) {
    var ra = resolveLabForm(a), rb = resolveLabForm(b);
    if (!ra || !rb) { return null; }
    var m = matchupFor(ra.family, rb.family, ra.key, rb.key);
    return { c: m.c, w: m.w, p: m.p, f: m.f, score: m.score, t: m.t,
      dsScore: DS.matchupOf ? DS.matchupOf(ra.key, rb.key).score : null };
  };
  M.qaLab = function (on) {
    if (typeof on === "number" || typeof on === "boolean") { labOn = !!on; }
    return { on: labOn ? 1 : 0, running: running, cmds: cmds.length };
  };
  M.labState = function () {
    if (!S) { return { on: labOn ? 1 : 0 }; }
    return { on: labOn ? 1 : 0, running: running, clock: Math.round(S.clock * 10) / 10,
      minute: Math.round(minute()), score: S.score.slice(), phase: S.phase,
      poss: possPct(), passes: S.stats.passes.slice(), shots: S.stats.shots.slice(),
      central: centralCount(), cam: camMode, face: showFace, onTarget: S.stats.onTarget.slice(), xg: S.stats.xg.map(function(v){return Math.round(v*10)/10}), corners: S.stats.corners.slice(),
      forms: [S.teams[0].form, S.teams[1].form],
      formFamily: [S.teams[0].family, S.teams[1].family],
      formKind: [S.teams[0].kind, S.teams[1].kind],
      mu: S.mu.map(function (m) { return { c: Math.round(m.c*100)/100,
        w: Math.round(m.w*100)/100, p: m.p, f: Math.round(m.f*100)/100,
        score: m.score, t: m.t }; }), cmds: cmds.length,
      params: CMD ? JSON.parse(JSON.stringify(CMD.p[0])) : null,
      buffs: CMD ? CMD.buffs.map(function (b) { return b.key; }) : [],
      hand: CMD ? CMD.hand.slice() : [], momentum: CMD ? Math.round(CMD.momentum) : null,
      uses: CMD ? CMD.uses : 0, limit: CMD ? CMD.limit : 0,
      cardHint: { n: cardHint.n, on: cardHint.on },
      gkDist: S.gkDist ? JSON.parse(JSON.stringify(S.gkDist)) : null,
      touch: CMD ? Object.assign({}, CMD.touch) : null,
      ctac: CMD ? Object.assign({}, CMD.ctac) : null, talk: CMD ? CMD.talk : null,
      subsLeft: CMD ? CMD.subsLeft : null,
      subLog: CMD ? CMD.subLog.slice() : [],
      homeXI: S.teams[0].players.map(function (q) {
        return { id: q.id, name: q.name, role: q.role, ovr: q.at.ovr,
                 tend: q.tend.type, x: Math.round(q.x * 10) / 10,
                 y: Math.round(q.y * 10) / 10 }; }),
      shapeHome: (function () {
        var ps = S.teams[0].players.filter(function (q) { return q.line !== "GK"; });
        var df = ps.filter(function (q) { return q.line === "DF"; });
        var ys = ps.map(function (q) { return q.y; });
        return { width: Math.round((Math.max.apply(null, ys) - Math.min.apply(null, ys)) * 10) / 10,
          dfX: Math.round(df.reduce(function (a, q) { return a + q.x; }, 0) / Math.max(1, df.length) * 10) / 10,
          pressN: S.teams[0].players.filter(function (q) { return q.pressRole === 1; }).length };
      })(),
      setpiece: S.setpiece ? { kind: S.setpiece.kind, team: S.setpiece.team,
        ready: !!S.setpiece.ready, wait: Math.round(S.setpiece.wait * 10) / 10,
        kickerDist: S.setpiece.kicker
          ? Math.round(Math.hypot(S.setpiece.kicker.x - S.setpiece.x,
              S.setpiece.kicker.y - S.setpiece.y) * 10) / 10 : null,
        atkBox: S.teams[S.setpiece.team].players
          .filter(function (q) { return toTeam(S.setpiece.team, q.x, q.y).x > 76; }).length,
        defBox: S.teams[1 - S.setpiece.team].players
          .filter(function (q) { return toTeam(S.setpiece.team, q.x, q.y).x > 76; }).length } : null,
      spCount: Object.assign({}, S.spCount), fouls: S.stats.fouls.slice(),
      intercepts: S.stats.intercepts.slice(), offsides: S.stats.offsides.slice(),
      cornerStats: JSON.parse(JSON.stringify(S.cornerStats)),
      playerStats: S.teams.map(function (tm) { return tm.players.map(function (q) {
        return { name: q.name, role: q.role, ovr: q.at.ovr,
          at: { pace: q.at.pace, pass: q.at.pass, shoot: q.at.shoot,
                tackle: q.at.tackle, defend: q.at.defend, cross: q.at.cross,
                aerial: q.at.aerial },
          stat: Object.assign({}, stOf(q)),
          rating: q.team === 0 ? ratingOfLab(q) : null }; }); }),
      passOk: S.stats.passOk.slice(), tackles: S.stats.tackles.slice(),
      ballTime: { flight: Math.round(S.ballTime.flight*10)/10, carry: Math.round(S.ballTime.carry*10)/10,
        flightPct: Math.round(1000*S.ballTime.flight/Math.max(1,S.ballTime.flight+S.ballTime.carry))/10 },
      mission: missionStateLab(),
      cautions: S.cautions.slice(),
      sentOff: S.sentOff.map(function (q) { return q.name || q.role; }),
      teamN: [S.teams[0].players.length, S.teams[1].players.length],
      bannerLog: pres ? pres.bannerLog.slice() : [],
      sfxLog: pres ? pres.sfxLog.slice() : [],
      fx: pres && pres.fx ? { shake: Math.round(pres.fx.shake*10)/10,
        parts: pres.fx.parts.length, inten: pres.fx.inten,
        camFx: pres.fx.camFx ? { kind: pres.fx.camFx.kind,
          t: Math.round(pres.fx.camFx.t*100)/100, zoom: pres.fx.camFx.zoom } : null,
        bubble: pres.fx.bubble ? pres.fx.bubble.text : null,
        bubbleN: pres.fx.bubbleN||0, camLog: (pres.fx.camLog||[]).slice() } : null,
      bgm: (DS.Bgm && DS.Bgm.state) ? DS.Bgm.state() : null,
      commLog: pres ? pres.comm.slice(-8) : [],
      sec: secLab ? { fired: secLab.fired, applied: secLab.applied,
        sug: secLab.sug ? { tag: secLab.sug.tag, focus: secLab.sug.focus,
          mentality: secLab.sug.mentality } : null } : null,
      markTarget: CMD && (buffOn("acemark") ? CMD.aceTarget : CMD.isolateTarget)
        ? (buffOn("acemark") ? CMD.aceTarget : CMD.isolateTarget).name : null };
  };
  global.__labGoal = null;
  DS.Match = M;
})(window);
