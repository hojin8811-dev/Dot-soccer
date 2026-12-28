/* ============================================================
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
  var MATCH_SEC = 225;        /* 본 게임과 같은 225초 = 90분 표기 */
  var halfDone = false, ended = false, hudT = 0, skipMode = false;
  var cmds = [];              /* 후단계 번역 대상 명령 기록(카드/전술/교체) */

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
};
function matchupFor(my,opp){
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
function makeTeam(side, formName, seed){
  const defs=FORMATIONS[formName];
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
    pressRole:0, // 0 없음 1 압박 2 커버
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
  return {side, form:formName, players};
}
// 팀 좌표(x: 자기 골 기준) -> 월드 좌표(x: 0 왼쪽 골 ~100 오른쪽 골)
function toWorld(team,x,y){ return team===0?{x,y}:{x:100-x,y:-y}; }
function toTeam(team,wx,wy){ return team===0?{x:wx,y:wy}:{x:100-wx,y:-wy}; }

function reset(seed,hf,af){
  rng=mulberry32(seed>>>0||1);
  hf=FORMATIONS[hf]?hf:"4-3-3"; af=FORMATIONS[af]?af:"4-4-2";
  S={t:0, clock:0, speed:1, paused:false,
     teams:[makeTeam(0,hf,seed),makeTeam(1,af,seed)],
     mu:[matchupFor(hf,af),matchupFor(af,hf)],
     ball:{x:50,y:0,vx:0,vy:0,owner:null,flight:null},
     poss:0, phase:"build", phaseT:0, transT:0, lastPassBack:false,
     setpiece:null, trapT:0, spCount:{corner:0,throw:0},
     decideT:0, runTimer:2, longCd:0, score:[0,0],
     stats:{possT:[0,0],passes:[0,0],shots:[0,0],goals:[0,0],turnovers:[0,0],onTarget:[0,0],saves:[0,0],fouls:[0,0],corners:[0,0],xg:[0,0]},goalLog:[],halfScore:[0,0],
     msg:"킥오프", msgT:3};
  kickoff(0);
}
function kickoff(team){
  for(const tm of S.teams) for(const p of tm.players){
    const d=p.def, base = tm.side===team? d.in : d.out;
    const w=toWorld(tm.side, base[0]*0.82+8, base[1]*0.9);
    p.x=w.x;p.y=w.y;p.vx=p.vy=0;p.state="shape";p.stateT=0;
  }
  const st=S.teams[team].players.filter(p=>p.line==="FW")[0]
        || S.teams[team].players[9];
  st.x=50;st.y=2;
  S.ball.x=50;S.ball.y=0;S.ball.flight=null;S.ball.owner=st;
  S.poss=team;S.phase="build";S.phaseT=0;S.transT=0;S.decideT=0.6;S.setpiece=null;
}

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
  const trigger = S.lastPassBack || Math.abs(owner.y)>34 || ot.x<32;
  const cands=def.players.filter(p=>p.line!=="GK")
    .sort((a,b)=>(dist(a,owner)-(a.tend.type==="press"?9*a.tend.k:0)
                    +(a.tend.type==="hold"?5*a.tend.k:0))
                -(dist(b,owner)-(b.tend.type==="press"?9*b.tend.k:0)
                    +(b.tend.type==="hold"?5*b.tend.k:0)));
  const nPress = (trigger||S.mu[def.side].p>0&&ot.x<45)?2:1;
  for(let i=0;i<nPress && i<cands.length;i++) cands[i].pressRole=1;
  if(cands[nPress]) cands[nPress].pressRole=2;
  S.pressTrigger=trigger;
  // 백패스/터치라인 트리거면 라인도 같이 전진해 오프사이드 트랩 느낌
  if(trigger && ot.x>34 && ot.x<78) S.trapT=Math.max(S.trapT,1.6);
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
    score+= clamp(fwd,-14,18)*0.55;          // 전진 가치(상한 — 롱볼 남발 방지)
    score+= clamp(open,0,14)*0.9;           // 받는 선수 여유
    score+= clamp(lane,0,10)*(0.9+owner.at.pass*0.011); // 레인 열림(시야)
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

// ---------- 캐리어 판단 ----------
function decide(){
  const owner=S.ball.owner; if(!owner) return;
  const ot=toTeam(owner.team,owner.x,owner.y);
  // GK 배급: 짧게 CB/풀백으로 굴리거나, 압박이 붙었으면 전방으로 길게.
  // 대형이 벌어진 뒤에 내주는 게 포인트라 판단 간격이 길다.
  if(owner.line==="GK"){
    const opts=passOptions(owner);
    const pressed=nearestOpp(owner).d<16;
    const pool=opts.filter(o=>pressed? o.fwd>18 : o.m.line==="DF"||o.m.role==="DM");
    const pick=(pool[0]||opts[0]);
    if(pick){S.msg=pressed?"GK 롱킥":"GK 배급";S.msgT=1.1;doPass(owner,pick)}
    S.decideT=1.2; return;
  }
  const pressure=nearestOpp(owner).d;
  const goalDist=Math.hypot(100-ot.x,ot.y);

  // 슛: 파이널 서드 + 각도/거리/압박이 만들면
  if(ot.x>72 && goalDist<34){
    const angleOK=Math.abs(ot.y)<30;
    const shootScore=(34-goalDist)+(angleOK?8:-6)+clamp(pressure,0,10)*0.8;
    if(shootScore>R(18,34)-S.mu[owner.team].f*5-(owner.tend.type==="target"||owner.tend.type==="run"?4*owner.tend.k:0)){ shoot(owner); return; }
  }
  // 크로스: 측면 깊숙이 + 박스 안에 동료
  if(ot.x>76 && Math.abs(ot.y)>27){
    const inBox=S.teams[owner.team].players.filter(p=>{
      const pt=toTeam(p.team,p.x,p.y);return pt.x>78&&Math.abs(pt.y)<20&&p!==owner});
    if(inBox.length>=2 && rng()<0.75){ cross(owner,inBox); return; }
  }
  const opts=passOptions(owner);
  // 롱볼: 압박이 붙었거나 전환 국면이면 전방 타깃에게 길게 (착지 경합으로 이어짐)
  const longOpts=opts.filter(o=>o.d>30&&o.fwd>16);
  if(longOpts.length && S.longCd<=0 && (pressure<5.5||S.phase==="trans") && rng()<0.16){
    doPass(owner,longOpts[0]); S.decideT=R(0.7,1.1); return;
  }
  // 압박이 멀고 앞 공간이 있으면 드리블 전진
  const aheadOpen=laneBlock(owner,toWorld(owner.team,Math.min(ot.x+16,96),ot.y),1-owner.team);
  const wantDribble = pressure>12-owner.at.drib*0.075-(owner.tend.type==="dribble"?5*owner.tend.k:0) && aheadOpen>4.5 && ot.x<84;
  if(opts.length && (!wantDribble || rng()<(owner.tend.type==="dribble"?0.18:0.45))){
    // 상위 후보 중 가중 랜덤 (항상 최선만 고르면 기계적)
    const top=opts.slice(0,3);
    const pick=top[Math.floor(Math.pow(rng(),1.6)*top.length)]||top[0];
    doPass(owner,pick);
  }else{
    owner.state="dribble"; owner.stateT=R(0.7,1.3);
  }
  const adv=(S.mu[owner.team].c+S.mu[owner.team].w)/2;
  S.decideT=R(0.55,1.05)*(1-adv*0.16)*(owner.tend.type==="link"?1-0.3*owner.tend.k:owner.tend.type==="dribble"?1+0.25*owner.tend.k:1);
}
function doPass(owner,opt){
  const m=opt.m;
  // 리드 패스: 받는 선수의 이동 방향 앞
  const lead=clamp(opt.d*0.06,0.6,2.4);
  const tx=m.x+m.vx*lead*0.35, ty=m.y+m.vy*lead*0.35;
  const d=Math.hypot(tx-owner.x,ty-owner.y);
  const isLong=d>34&&(opt.fwd>14||d>44);
  S.ball.flight={x0:owner.x,y0:owner.y,x1:tx,y1:ty,t:0,
    dur:isLong?clamp(d/(26+owner.at.pass*0.14),0.8,1.9):clamp(d/(30+owner.at.pass*0.22),0.24,1.15),
    from:owner,to:m,kind:"pass",long:isLong,
    arcH:isLong?clamp(d*0.055,1.4,3.2):0,
    lane:opt.lane,open:opt.open,fwdPass:opt.fwd>8};
  if(isLong){S.longCd=6;if(S.msg!=="롱볼"){S.msg="롱볼";S.msgT=1.0}}
  S.ball.owner=null;
  S.lastPassBack = opt.fwd<-6;
  S.stats.passes[owner.team]++;
  // 패스 앤 무브: 패스 준 선수는 빈 공간으로 다시 열기 (3자 침투 씨앗)
  if(owner.line!=="GK" && rng()<0.55){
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
function cross(owner,inBox){
  const target=inBox[Math.floor(rng()*inBox.length)];
  const tx=target.x, ty=target.y*0.55;
  const d=Math.hypot(tx-owner.x,ty-owner.y);
  S.ball.flight={x0:owner.x,y0:owner.y,x1:tx,y1:ty,t:0,
    dur:clamp(d/30,0.6,1.5),from:owner,to:target,kind:"cross",arc:1,arcH:2.2};
  S.ball.owner=null; S.stats.passes[owner.team]++;
}
function shoot(owner){
  const ot=toTeam(owner.team,owner.x,owner.y);
  const pressD=nearestOpp(owner).d;
  const aimErr=clamp(10.5-owner.at.shoot*0.075+Math.max(0,8-pressD)*0.4,2.2,8.5);
  const goal=toWorld(owner.team,100,clamp(ot.y*0.25,-5,5)+R(-aimErr,aimErr));
  const d=dist(owner,goal);
  S.ball.flight={x0:owner.x,y0:owner.y,x1:goal.x,y1:goal.y,t:0,
    dur:clamp(d/(42+owner.at.shoot*0.42),0.2,0.8),from:owner,to:null,kind:"shot",arcH:0.7,
    quality:clamp((1.02-Math.hypot(100-ot.x,ot.y)/42)*(0.26+owner.at.shoot*0.0038),0.03,0.52)};
  S.ball.owner=null; S.stats.shots[owner.team]++; S.stats.xg[owner.team]+=S.ball.flight.quality;
  S.msg="슛!";S.msgT=1.2;
}

// ---------- 공 비행 도착 판정 ----------
function arriveBall(f){
  const team=f.from.team;
  if(f.kind==="shot"){
    const gk=S.teams[1-team].players[0];
    const gkDist=dist(gk,{x:f.x1,y:f.y1});
    const onTarget=Math.abs(toTeam(team,f.x1,f.y1).y)<6.5;
    const goalP=clamp(f.quality*0.72-(gk.at.defend-70)*0.006-(gkDist<5?0.16:gkDist>9?-0.04:0),0.03,0.55);
    if(onTarget && rng()<goalP){
      S.score[team]++;S.stats.goals[team]++;S.stats.onTarget[team]++;
      S.goalLog.push({team:team,scorer:f.from,assist:f.assist||null,min:Math.max(1,Math.round(S.clock/225*90))});
      S.msg="골! "+(f.from&&f.from.name?f.from.name+" ":"")+(team===0?"홈":"원정")+" "+S.score[0]+"-"+S.score[1];S.msgT=3;
      if(window.__labGoal)window.__labGoal(team,f.from);
      kickoff(1-team); return;
    }
    // 선방이 옆으로 튀면 코너, 정면으로 잡거나 빗나가면 GK 소유
    if(onTarget){S.stats.onTarget[team]++;S.stats.saves[1-team]++;
      if(rng()<0.32){ startCorner(team, f.y1); return; }}
    S.msg=onTarget?"GK 선방":"빗나감";S.msgT=1.5;
    gainPossession(gk); S.decideT=1.4; return;
  }
  const m=f.to;
  // 오프사이드: 트랩이 걸린 상태에서 라인 뒤로 받은 경우
  if(f.kind==="pass" && f.fwdPass){
    const mt=toTeam(team,m.x,m.y);
    const oppDF=S.teams[1-team].players.filter(q=>q.line==="DF");
    const lineX=Math.max(...oppDF.map(q=>toTeam(team,q.x,q.y).x));
    if(mt.x>lineX+3.2 && S.trapT>0 && rng()<0.75){
      S.msg="오프사이드";S.msgT=1.6;
      startFreeKick(1-team,m.x,m.y,"오프사이드"); return;
    }
  }
  // 롱볼 착지 경합: 착지점 주변 숫자와 제공권(수비/슛 능력)으로 헤더 경합
  if(f.long){
    const nearD=nearestOpp(m);
    if(nearD.d<7 && nearD.p && nearD.p.line!=="GK"){
      const myN=S.teams[team].players.filter(q=>dist(q,m)<11).length;
      const opN=S.teams[1-team].players.filter(q=>dist(q,m)<11).length;
      const winP=clamp(0.5+(myN-opN)*0.09+(m.at.shoot-nearD.p.at.defend)*0.004,0.15,0.85);
      S.msg="착지 경합";S.msgT=1.1;
      if(rng()<winP){ /* 헤더로 떨궈 소유 유지 */ }
      else { gainPossession(nearD.p); return; }
    }
  }
  // 가로채기: 레인이 막혔고, 도착 지점에 수비수가 가까우면
  const near=nearestOpp(m);
  const muA=S.mu[team];
  const zoneAdv=Math.abs(m.y)<18?muA.c:Math.abs(m.y)>26?muA.w:0;
  const defSkill=near.p?near.p.at.defend:70;
  const interceptP = f.kind==="cross"
    ? clamp(0.42-near.d*0.045-muA.w*0.06+(defSkill-70)*0.003,0.05,0.5)
    : clamp(0.34-f.lane*0.045-near.d*0.02-zoneAdv*0.07
        -(f.from.at.pass-72)*0.004+(defSkill-70)*0.003,0.02,0.48);
  if(rng()<interceptP && near.p && near.p.line!=="GK"){
    if(Math.abs(m.y)>39 && rng()<0.55){ startThrow(team,m.x,Math.sign(m.y)*46); return; }
    S.msg="가로채기";S.msgT=1.2;
    gainPossession(near.p); return;
  }
  // 퍼스트 터치: 압박이 가까우면 튕겨 나갈 수 있음
  if(near.d<3.2 && rng()<clamp(0.52-m.at.drib*0.004,0.08,0.45) && near.p){
    S.msg="터치 미스 — 경합";S.msgT=1.2;
    gainPossession(rng()<0.5?m:near.p); return;
  }
  S.ball.owner=m; S.ball.x=m.x; S.ball.y=m.y;
  m.state="shape";
  S.decideT=R(0.3,0.7);
  updatePhase();
}

// ---------- 세트피스: 흐름을 끊지 않는 최소 구현 ----------
// 대형을 갖추는 짧은 준비(1.2~2.2초) 뒤 킥. 개수를 맞추는 게 아니라 장면이 보이게.
function startSetpiece(kind,team,x,y,msg){
  S.setpiece={kind,team,t:kind==="throw"?1.2:kind==="fk"&&toTeam(team,x,y).x<62?1.1:2.0,x,y};
  S.poss=team;S.ball.owner=null;S.ball.flight=null;
  S.ball.x=x;S.ball.y=y;S.ball.arc=0;
  S.msg=msg;S.msgT=2.0;
  for(const tm of S.teams)for(const p of tm.players){p.pressRole=0;p.state="shape";p.sx=p.x;p.sy=p.y}
  const tm=S.teams[team];
  const wide=tm.players.filter(p=>p.line!=="GK")
    .sort((a,b)=>(dist(a,{x,y})-(WIDE(a.role)?7:0))-(dist(b,{x,y})-(WIDE(b.role)?7:0)))[0];
  S.setpiece.kicker=(kind==="pk")?tm.players.filter(p=>p.line==="FW")[0]:wide;
  S.setpiece.wait=0;
}
function startCorner(team,shotY){
  S.spCount.corner++;S.stats.corners[team]++;
  const gx=team===0?98.5:1.5, gy=(shotY>=0?1:-1)*45;
  startSetpiece("corner",team,gx,gy,"코너킥");
}
function startThrow(team,x,y){
  S.spCount.throw++;
  startSetpiece("throw",team,clamp(x,4,96),y,"스로인");
}
function startFreeKick(team,x,y,reason){
  const t=toTeam(team,x,y);
  if(t.x>84&&Math.abs(t.y)<22){ startSetpiece("pk",team,
    toWorld(team,89,0).x,0,"페널티킥 — "+reason); return; }
  startSetpiece("fk",team,clamp(x,3,97),clamp(y,-44,44),
    (t.x>62?"프리킥":"프리킥(빠른 재개)")+" — "+reason);
}
function setpieceTarget(p){
  const sp=S.setpiece, atk=p.team===sp.team;
  const pt=toTeam(p.team,p.x,p.y);
  if(p===sp.kicker){
    if(sp.kind==="corner"||sp.kind==="throw") return {x:sp.x,y:sp.y};
    const bt=toTeam(p.team,sp.x,sp.y);
    return toWorld(p.team,Math.max(bt.x-4,2),bt.y+(bt.y>0?-2:2)); // 공 뒤에서 준비
  }
  if(sp.kind==="corner"){
    if(atk){
      if(p.line==="GK")return shapeTarget(p);
      // 박스 6명 + 박스 앞 1명 + 레스트 디펜스 3명(전원 적진행 방지)
      const boxPool=S.teams[p.team].players.filter(q=>q!==sp.kicker&&q.line!=="GK")
        .sort((a,b)=>((b.line==="FW")-(a.line==="FW"))||((b.role==="CB")-(a.role==="CB"))||dist(a,sp)-dist(b,sp));
      const slots=[[88,-8],[90,4],[86,12],[82,-16],[84,0],[80,17]];
      const i=boxPool.indexOf(p);
      if(i>=0&&i<6)return toWorld(p.team,slots[i][0],slots[i][1]);
      if(i===6)return toWorld(p.team,74,sp.y>0===(p.team===0)?-14:14); // 박스 앞 세컨드볼
      return toWorld(p.team,57,clamp(p.def.in[1],-24,24));              // 레스트 디펜스
    }
    if(p.line==="GK")return toWorld(p.team,6,sp.y>0=== (p.team===0)?4:-4);
    // 수비 슬롯은 자기 골 기준 좌표(박스=낮은 x). v287은 88로 잡아 적진으로 달렸다.
    const defPool=S.teams[p.team].players.filter(q=>q.line!=="GK")
      .sort((a,b)=>((a.line==="FW")-(b.line==="FW"))||dist(a,sp)-dist(b,sp));
    const slots=[[12,-6],[10,6],[14,0],[16,-14],[16,14],[20,0]];
    const i=defPool.indexOf(p);
    if(i>=0&&i<6)return toWorld(p.team,slots[i][0],slots[i][1]);
    if(i>=6&&i<8)return toWorld(p.team,26,clamp(p.def.out[1],-22,22)); // 박스 앞
    return toWorld(p.team,50,p.def.out[1]);                              // 역습 출구
  }
  if(sp.kind==="throw"){
    if(!atk) return shapeTarget(p);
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
    return toWorld(p.team,atk?74:26,clamp(p.def.out[1]*1.15,-34,34)); // 박스 밖 대기(수비는 자기 박스 앞)
  }
  // 프리킥
  const bt=toTeam(sp.team,sp.x,sp.y);
  const direct=bt.x>62&&Math.abs(bt.y)<30;
  if(atk){
    if(p.line==="GK")return shapeTarget(p);
    if(direct&&(p.line==="FW"||p.role==="AM"||p.role==="CM")){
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
    const inBox=S.teams[team].players.filter(p=>p!==k&&p.line!=="GK"&&toTeam(team,p.x,p.y).x>78);
    if(inBox.length){cross(k,inBox);S.phase="final";return}
  }
  if(sp.kind==="throw"){
    const opts=passOptions(k).filter(o=>o.d<30);
    if(opts.length){doPass(k,opts[0]);S.decideT=0.8;return}
  }
  if(sp.kind==="pk"){
    const goal=toWorld(team,100,R(-4.5,4.5));
    S.ball.flight={x0:sp.x,y0:sp.y,x1:goal.x,y1:goal.y,t:0,dur:0.32,
      from:k,to:null,kind:"shot",arcH:0.5,quality:0.62+k.at.shoot*0.003};
    S.stats.shots[team]++;S.stats.xg[team]+=S.ball.flight.quality;S.msg="PK 슛!";S.msgT=1.2;return;
  }
  if(sp.kind==="fk"&&bt.x>62){
    if(Math.abs(bt.y)<30){ // 직접 슛: 벽 위로 감아 차는 궤적
      const goal=toWorld(team,100,clamp(-bt.y*0.3,-5,5)+R(-3.5,3.5));
      const d=dist(k,goal);
      S.ball.flight={x0:sp.x,y0:sp.y,x1:goal.x,y1:goal.y,t:0,
        dur:clamp(d/42,0.55,1.1),from:k,to:null,kind:"shot",arcH:3.4,
        quality:clamp(0.72-d*0.012+k.at.shoot*0.003,0.15,0.8)};
      S.stats.shots[team]++;S.stats.xg[team]+=S.ball.flight.quality;S.msg="프리킥 슛!";S.msgT=1.4;return;
    }
    const inBox=S.teams[team].players.filter(p=>p!==k&&p.line!=="GK"&&toTeam(team,p.x,p.y).x>76);
    if(inBox.length){cross(k,inBox);S.phase="final";return}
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
    S.stats.turnovers[p.team]++;
    S.transT=2.6;               // 전환 국면: 양 팀 trans 대형
    S.phase="trans";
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
  S.runTimer=R(1.4,3.0)*(1-S.mu[S.poss].f*0.25);
  if(S.phase==="build") return;
  const tm=S.teams[S.poss];
  const runners=tm.players.filter(p=>p.state==="run").length;
  if(runners>=2) return;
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
  p.runTo=toWorld(p.team,clamp(Math.min(pt.x+R(14,24)+(p.tend.type==="run"?7*p.tend.k:0),lineX+R(2,7)+(p.tend.type==="run"?2:0)),0,96),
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
    maxSpeed=(S.pressTrigger?11.8:9.6)*(p.tend.type==="press"?1+0.14*p.tend.k:1);
  }else if(p.pressRole===2 && owner){
    const gk=S.teams[p.team].players[0];
    target={x:lerp(owner.x,gk.x,0.38),y:lerp(owner.y,gk.y,0.38)};
    maxSpeed=9.8;
  }else if(S.ball.flight && S.ball.flight.to===p){
    target={x:S.ball.flight.x1,y:S.ball.flight.y1}; maxSpeed=10.5;
  }else{
    target=shapeTarget(p);
    const d=dist(p,target);
    maxSpeed=d>16?10.8:d>7?7.6:4.6;   // 멀면 전력, 가까우면 조깅/대기
    // 마킹: 자기 구역에 상대가 들어오면 대형과 상대 사이로
    if(S.poss!==p.team && p.line!=="GK"){
      let best=null,bd=15;
      for(const q of S.teams[1-p.team].players){
        if(q===owner||q.line==="GK")continue;
        const dd=dist(p,q); if(dd<bd){bd=dd;best=q}
      }
      if(best && !S.teams[p.team].players.some(q=>q!==p&&q.line!=="GK"&&dist(q,best)<dist(p,best)-0.5)){
        const gk=S.teams[p.team].players[0];
        const tight=0.34+p.at.defend*0.004; // 수비 좋을수록 상대에 붙음
        target={x:lerp(target.x,lerp(best.x,gk.x,0.22),tight),
                y:lerp(target.y,lerp(best.y,gk.y,0.22),tight)};
        maxSpeed=Math.max(maxSpeed,8.8);
      }
    }
  }
  // 개인 능력치: 속도(pace), 체력 저하(stamina — 후반일수록 느려짐)
  const stamF=1-clamp(S.clock/900,0,1)*(100-p.at.stamina)/100*0.35;
  maxSpeed*= (0.60+p.at.pace*0.0058)*stamF; // 속도 차이 과장: 빠른 선수는 장면으로 갈림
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
      S.stats.fouls[1-owner.team]++;startFreeKick(owner.team,owner.x,owner.y,"전술 파울");return;
    }
    if(rng()>=dt*(1.15+(d.tend.type==="press"?0.9*d.tend.k:0)-(d.tend.type==="hold"?0.4*d.tend.k:0)))continue;
    const shield=Math.cos(d.head-owner.head);
    const cleanP=clamp(0.52-shield*0.14+(d.at.tackle-owner.at.drib)*0.006,0.12,0.85);
    if(rng()<cleanP){
      S.msg="태클 성공";S.msgT=1.2;gainPossession(d);return;
    }
    // 실패: 늦은 태클/등 뒤 접촉이면 반칙, 아니면 제쳐짐
    const foulP=clamp(0.16+(behind?0.34:0)+(dSpeed>9.5?0.22:0)
      -(d.at.tackle-72)*0.007+(owner.at.drib-74)*0.005
      +(d.tend.type==="press"?0.10*d.tend.k:0),0.05,0.8);
    if(rng()<foulP){
      S.stats.fouls[1-owner.team]++;startFreeKick(owner.team,owner.x,owner.y,behind?"등 뒤 반칙":"늦은 태클");
      return;
    }
    d.pressRole=0;d.state="shape";
    owner.state="dribble";owner.stateT=0.8;S.decideT=Math.max(S.decideT,0.5);
  }
}

// ---------- 메인 스텝 ----------
function step(dt){
  S.t+=dt;S.clock+=dt;
  if(S.msgT>0)S.msgT-=dt;
  if(S.trapT>0)S.trapT-=dt;
  if(S.longCd>0)S.longCd-=dt;
  if(S.setpiece){
    const sp=S.setpiece; sp.t-=dt; sp.wait=(sp.wait||0)+dt;
    for(const tm of S.teams)for(const p of tm.players)movePlayer(p,dt);
    S.ball.x=sp.x;S.ball.y=sp.y;S.ball.arc=0;
    // 킥 게이트: 키커가 공에 도착하고(코너는 양 팀 박스 인원까지) 차게 한다.
    // 고정 시간에 차면 키커 없는 코너/대형 미완성 장면이 된다(v287 녹화).
    const kickerArrived=!sp.kicker||dist(sp.kicker,sp)<3.2;
    let boxReady=true;
    if(sp.kind==="corner"){
      const atkN=S.teams[sp.team].players.filter(q=>toTeam(sp.team,q.x,q.y).x>76).length;
      const defN=S.teams[1-sp.team].players.filter(q=>toTeam(sp.team,q.x,q.y).x>76).length;
      boxReady=atkN>=4&&defN>=4;
    }
    if(sp.t<=0&&((kickerArrived&&boxReady)||sp.wait>5.2))executeSetpiece();
    return;
  }
  if(S.transT>0){S.transT-=dt;if(S.transT<=0)updatePhase()}
  S.stats.possT[S.poss]+=dt;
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
function resize(){
  const r=(cv.parentElement||cv).getBoundingClientRect();
  const dpr=Math.min(devicePixelRatio||1,2);
  cv.width=r.width*dpr;cv.height=r.height*dpr;
}

const CA=Math.cos(Math.PI/4),SA=Math.sin(Math.PI/4);
function isoParams(){
  const W=cv.width,H=cv.height;
  const tilt=camMode==="full"?0.54:0.80;
  const extW=120*CA+100*SA, extH=(120*SA+100*CA)*tilt;
  let k=Math.min(W*0.995/extW,H*0.985/extH);
  if(camMode==="zoom")k*=1.68;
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
function draw(){
  // 줌 카메라: 공 추적(부드럽게), 전체 뷰는 피치 중심 고정
  if(camMode==="zoom"){
    // 코너로 가도 피치 모서리가 화면 밖으로 크게 나가지 않게 중심 클램프
    const tx=clamp(S.ball.x,24,76), ty=clamp(S.ball.y,-27,27);
    cam.x+=(tx-cam.x)*0.06; cam.y+=(ty-cam.y)*0.06;
  }else{cam.x=50;cam.y=0}
  const v=isoParams(),W=v.W,H=v.H;
  // 카메라 오프셋: 중심점을 화면 중앙으로
  const c=P(v,cam.x,cam.y); v.cx+=W/2-c.x; v.cy+=H/2-c.y;
  ctx.fillStyle="#0d2818";ctx.fillRect(0,0,W,H);
  // 잔디: 공격축 방향 줄무늬 (사선 다이아몬드)
  for(let i=0;i<10;i++)
    quad(v,i*10,-50,(i+1)*10,50,i%2?"#166534":"#15803d");
  ctx.strokeStyle="rgba(255,255,255,0.8)";ctx.lineWidth=Math.max(1.3,v.k*0.32);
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
    // 골망 상자
    quad(v,gx,-6,gx-dir*2.4,6,"rgba(255,255,255,0.28)");
    ctx.strokeStyle="#fff";ctx.lineWidth=Math.max(2,v.k*0.45);
    line(v,gx,-6,gx,6);
    ctx.strokeStyle="rgba(255,255,255,0.8)";ctx.lineWidth=Math.max(1.3,v.k*0.32);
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
    const rad=Math.max(6,v.k*2.5*q.s);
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
  ctx.fillStyle="#fff";ctx.strokeStyle="#111";ctx.lineWidth=1.2;
  ctx.beginPath();ctx.arc(bq.x,bq.y-bh,brad*(1+bh*0.006),0,7);ctx.fill();ctx.stroke();
  if(S.msgT>0){
    ctx.font=`800 ${Math.max(15,v.k*4.6)}px sans-serif`;
    const w2=ctx.measureText(S.msg).width+28,h2=Math.max(26,v.k*7);
    ctx.fillStyle="rgba(0,0,0,0.55)";
    ctx.beginPath();ctx.roundRect(W/2-w2/2,10,w2,h2,10);ctx.fill();
    ctx.fillStyle="#fff";ctx.textAlign="center";
    ctx.fillText(S.msg,W/2,10+h2*0.72);
  }
}
  /* ---- 본 게임 연결 (경계선) ---- */
  var FORM_MAP = { "4-3-3":"4-3-3","3-5-2":"3-5-2","4-4-2":"4-4-2","4-2-3-1":"4-2-3-1",
    "5-3-2":"5-3-2","4-1-4-1":"4-1-4-1","3-4-1-2":"3-4-1-2",
    "3-4-2-1":"3-4-1-2","4-2-2-2":"4-4-2","3-2-4-1":"3-4-3","4-1-3-2":"4-3-3",
    "5-2-2-1":"5-3-2","3-3-1-3":"3-4-3","4-2-4":"4-3-3" };
  function labForm(name) {
    if (!name) { return null; }
    var base = String(name).replace(/[-_][DWS]$/i, "");
    return FORM_MAP[base] || FORM_MAP[name] || null;
  }
  function attrsOf(p) {
    var s = (DS.subStats && p) ? DS.subStats(p) : null;
    if (!s) { return null; }
    if (s.ref != null) { /* GK */
      return { pace:55, drib:40, pass:s.kck||65, shoot:20, tackle:35,
               defend:Math.round(((s.ref||70)+(s.pos||70)+(s.one||70))/3),
               stamina:70, ovr:Math.round(((s.ref||70)+(s.han||70)+(s.pos||70))/3) };
    }
    var at = { pace:s.spd||70, drib:s.drb||70,
      pass:Math.round(((s.pas||70)*2+(s.vis||70))/3), shoot:s.fin||65,
      tackle:Math.round(((s.def||65)+(s.phy||65))/2), defend:s.def||65,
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
        try {
          var im = new Image();
          im.src = DS.Art && DS.Art.headSrc ? DS.Art.headSrc(src) : "";
          p.faceImg = im;
        } catch (e) { p.faceImg = null; }
      } else { p.name = p.role; p.posName = p.role; }
    }
  }
  function minute() { return clamp(S ? S.clock / MATCH_SEC * 90 : 0, 0, 90); }
  function possPct() {
    var t = S.stats.possT[0] + S.stats.possT[1] || 1;
    return Math.round(S.stats.possT[0] / t * 100);
  }
  function hudState() {
    var pp = possPct();
    return { momentum: 50, buffs: [], hand: [], uses: 0, usesMax: 0,
      minute: minute(), score: [S.score[0], S.score[1]], poss: [pp, 100 - pp],
      shots: [S.stats.shots[0], S.stats.shots[1]],
      onTarget: [S.stats.onTarget[0], S.stats.onTarget[1]],
      xg: [Math.round(S.stats.xg[0] * 10) / 10, Math.round(S.stats.xg[1] * 10) / 10],
      mission: null, ratings: { top: [], low: [] }, tired: [], pitch: [], kick: null,
      lab: true, phase: S.phase, msg: S.msg };
  }
  function paintChrome() {
    var gf = document.getElementById("m-gf"), ga = document.getElementById("m-ga");
    var ck = document.getElementById("m-clock");
    if (gf) { gf.textContent = S.score[0]; }
    if (ga) { ga.textContent = S.score[1]; }
    if (ck) { ck.textContent = Math.floor(minute()) + "'"; }
    var sit = document.getElementById("m-sit");
    if (sit && S.msgT > 0) {
      sit.innerHTML = "<i></i><b>" + S.msg + "</b><span>" +
        (cfg.homeShort || "") + " " + S.score[0] + " : " + S.score[1] + " " + (cfg.awayShort || "") + "</span>";
      sit.style.opacity = "1";
    } else if (sit) { sit.style.opacity = "0"; }
    var comm = document.getElementById("m-comm-body");
    if (comm && S.msgT > 0 && comm.__labMsg !== S.msg) {
      comm.__labMsg = S.msg;
      comm.textContent = Math.floor(minute()) + "' " + S.msg;
    }
    var hand = document.getElementById("m-hand");
    if (hand && !hand.__labNote) {
      hand.__labNote = 1;
      hand.innerHTML = '<div class="tiny" style="color:rgba(233,244,221,.55);padding:6px">' +
        '새 경기 엔진(실험장) · 개입 카드는 다음 단계에서 연결됩니다</div>';
    }
  }
  function buildResult() {
    var ratings = S.teams[0].players.map(function (p) {
      var g = S.goalLog.filter(function (x) { return x.scorer === p; }).length;
      return { id: p.id, name: p.name, role: p.role, pos: p.posName || p.role,
        goals: g, assists: 0, rating: clamp(6 + g * 1.1 + (S.score[0] > S.score[1] ? 0.4 : 0), 3.5, 10),
        mvp: false, shots: 0, shotsOn: 0, keyPasses: 0, clears: 0, intercepts: 0,
        tackles: 0, blocks: 0, saves: p.line === "GK" ? S.stats.saves[0] : 0,
        goalsAgainst: p.line === "GK" ? S.score[1] : 0,
        cleanSheet: (S.score[1] === 0 && (p.line === "GK" || p.line === "DF")) ? 1 : 0, mom: false };
    });
    var best = ratings.slice().sort(function (a, b) { return b.rating - a.rating; })[0];
    if (best) { best.mvp = true; best.mom = true; }
    var pp = possPct();
    var minutes = {}; ratings.forEach(function (r) { minutes[r.id] = 90; });
    return {
      homeScore: S.score[0], awayScore: S.score[1],
      half: S.halfScore.slice(),
      goals: S.goalLog.map(function (x) {
        return { min: x.min, half: x.min <= 45 ? 1 : 2, side: x.team === 0 ? "home" : "away",
          name: x.scorer ? x.scorer.name : "", assist: x.assist ? x.assist.name : "" };
      }),
      cautions: [], ratings: ratings,
      mvp: best ? { name: best.name } : null, mvpRating: best ? best.rating : 6,
      shots: { home: S.stats.shots[0], away: S.stats.shots[1] },
      passes: S.stats.passes[0] + S.stats.passes[1],
      tackles: 0, passesHome: S.stats.passes[0], passesAway: S.stats.passes[1],
      tacklesHome: 0, tacklesAway: 0,
      saves: S.stats.saves[0], savesAway: S.stats.saves[1],
      savesAll: S.stats.saves[0] + S.stats.saves[1], claims: 0,
      possession: [pp, 100 - pp], cards: 0, momentum: 50,
      xg: [Math.round(S.stats.xg[0] * 10) / 10, Math.round(S.stats.xg[1] * 10) / 10],
      touch: cfg.touch || {}, v29: null, matchup: null,
      opponent: { formation: cfg.awayFormation, style: cfg.awayTacticStyle || "",
        styleName: cfg.awayManagerStyle || "", posture: "", manager: cfg.awayManagerName || "" },
      ours: { formation: cfg.homeFormation, style: cfg.homeTacticStyle || "balanced",
        manager: cfg.managerName || "" },
      stamina: S.teams[0].players.map(function (p) {
        return { name: p.name, pos: p.posName || p.role, stam: 70 }; }),
      minutes: minutes, tele: null, v19: null, v40: null,
      mission: null, v44: { rival: false, rivalName: "", baseMomentum: 18 },
      v196: null, lab287: true
    };
  }
  function finish() {
    if (ended) { return; }
    ended = true; running = false; paused = false;
    cancelAnimationFrame(raf);
    if (S) { S.msg = "경기 종료 " + S.score[0] + " : " + S.score[1]; S.msgT = 3; draw(); paintChrome(); }
    var res = buildResult();
    var cb = cfg && cfg.onEnd;
    setTimeout(function () { if (cb) { cb(res); } }, 900);
  }
  function loop(ts) {
    if (!running) { return; }
    raf = requestAnimationFrame(loop);
    var dt = Math.min((ts - lastTs) / 1000 || 0.016, 0.05); lastTs = ts;
    if (!paused && !halftimeFlag) {
      var sim = dt * speedMul;
      while (sim > 0 && running && !halftimeFlag) {
        var h = Math.min(sim, 1 / 60); step(h); sim -= h;
        if (!halfDone && S.clock >= MATCH_SEC / 2) {
          halfDone = true; halftimeFlag = true; paused = true;
          S.halfScore = S.score.slice(); S.msg = "하프타임"; S.msgT = 3;
          if (cfg.onHalftime) { try { cfg.onHalftime(); } catch (e) {} }
          if (autoOn) { resumeLab(true); }
          break;
        }
        if (S.clock >= MATCH_SEC) { finish(); break; }
      }
    }
    if (S && cv) { draw(); paintChrome(); }
    hudT += dt;
    if (hudT > 0.25 && cfg && cfg.onHud) { hudT = 0; try { cfg.onHud(hudState()); } catch (e) {} }
  }
  function resumeLab(secondHalf) {
    if (halftimeFlag && secondHalf) { kickoff(1); }
    halftimeFlag = false; paused = false;
  }
  function startLab(c) {
    cfg = c || {}; ended = false; halfDone = false; halftimeFlag = false;
    paused = false; skipMode = false; cmds = [];
    cv = document.getElementById("m-pitch");
    if (!cv) { return Old.start(c); }
    ctx = cv.getContext("2d");
    global.__labDpr = Math.min(global.devicePixelRatio || 1, 2);
    var seed = (cfg.seed || (Date.now() % 100000)) >>> 0;
    reset(seed, labForm(cfg.homeFormation) || "4-3-3", labForm(cfg.awayFormation) || "4-4-2");
    bindPlayers(0, cfg.lineup);
    bindPlayers(1, cfg.awayPlayers);
    camMode = "full"; showFace = true; showShape = false; showLabel = false; showTend = false;
    speedMul = cfg.initialSpeed || 2;
    running = true; lastTs = performance.now();
    resize(); draw(); paintChrome();
    if (cfg.onHud) { try { cfg.onHud(hudState()); } catch (e) {} }
    cancelAnimationFrame(raf); raf = requestAnimationFrame(loop);
  }
  function skipLab() {
    if (!running) { return; }
    skipMode = true;
    var guard = 0;
    while (running && S.clock < MATCH_SEC && guard++ < 30000) {
      if (halftimeFlag) { resumeLab(true); }
      step(1 / 30);
      if (!halfDone && S.clock >= MATCH_SEC / 2) {
        halfDone = true; S.halfScore = S.score.slice(); kickoff(1);
      }
    }
    finish();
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
    if (running) { running = false; cancelAnimationFrame(raf); return; }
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
  M.setAuto = function (v) { autoOn = !!v; if (Old.setAuto) { Old.setAuto(v); } };
  M.isAuto = function () { return running ? autoOn : (Old.isAuto && Old.isAuto()); };
  M.resize = function () { if (running && cv) { resize(); draw(); return; } return Old.resize && Old.resize(); };
  M.toggleView = function () {
    if (running) { camMode = camMode === "full" ? "zoom" : "full"; cam.x = S.ball.x; cam.y = S.ball.y; draw(); return camMode; }
    return Old.toggleView && Old.toggleView();
  };
  M.viewState = function () { return running ? { mode: camMode } : (Old.viewState && Old.viewState()); };
  M.toggleIso = function () { if (running) { return true; } return Old.toggleIso && Old.toggleIso(); };
  M.isoState = function () { return running ? { on: true } : (Old.isoState && Old.isoState()); };
  /* 후단계 번역 대상: 명령은 기록만 하고 흐름은 끊지 않는다 */
  ["setTouch", "setCustomTactics", "setTactics", "playCard", "substitute", "teamTalk"].forEach(function (k) {
    var orig = Old[k];
    M[k] = function () {
      if (running) { cmds.push({ k: k, args: [].slice.call(arguments), min: Math.round(minute()) }); return true; }
      return orig && orig.apply(Old, arguments);
    };
  });
  M.adviceState = function () { return running ? null : (Old.adviceState && Old.adviceState()); };
  M.handState = function () { return running ? { hand: [], lab: true } : (Old.handState && Old.handState()); };
  M.subState = function () { return running ? { left: 5, lab: true } : (Old.subState && Old.subState()); };
  M.touchState = function () { return running ? (cfg.touch || {}) : (Old.touchState && Old.touchState()); };
  M.hudNow = function () { return running ? hudState() : (Old.hudNow && Old.hudNow()); };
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
      forms: [S.teams[0].form, S.teams[1].form], cmds: cmds.length };
  };
  global.__labGoal = null;
  DS.Match = M;
})(window);
