# 인수인계 — 《꼬마일레븐 FC》 (`Dot-soccer`)

> 📚 **공용 게임개발 스킬 가이드 (이 게임을 맡은 모든 AI 작업자 공통 참고 — 주담당·보조·QA·기획·홍보·총괄 전원)**: https://github.com/hojin8811-dev/al-office/blob/main/gamedev-skills/README.md
> UI·AI·물리·손맛·세이브·밸런스 등 작업 전에 위 README에서 해당 스킬 문서를 먼저 확인하고, 워크플로·수치·체크리스트를 지시서와 검수에 활용할 것.

> **[v219]** 기준 **v219 (`?v=219&b=250`)** — **💳 꼬마일레븐 FC TWA(Play 스토어 앱) 결제 연결 + 상점 토스트 가림 P0 수정** (2026-12-18)
> **바뀐 파일** — `js/iap.js`(`TWA_STORE`·`TWA_CONSUME`·`twaConsume`·`twaPay`: TWA 브리지가 `PaymentRequest('https://play.google.com/billing', data:{sku})` 로 Play 결제 시트를 띄우고 `response.details.purchaseToken` 을 받아 `complete('success')` → 지급. 소모성 6종 `gold_1200·gold_3300·gold_5500·gold_9900·personality_ticket·pass_30d` 만 `service.consume(token)` — 영구 상품은 셸 `BillingAck.acknowledgePurchase()` 에 맡기고 consume 하지 않는다. `restore()`: `listPurchases()` → 영구 상품·진행 중 30일 패스 복원, 아직 소비되지 않은 소모성은 `tokenSeen(token)` 로 같은 토큰 1회만 지급 후 consume 재시도. 취소/실패/불가 한국어 토스트 · `blank()` 에 `rw` 초기값(`reset()` 뒤 `state()` TypeError 수정) · `skuTable` pass_30d type `consumable_30d`(구독 아님) · `DS.IAP.twaConsumables()`) · `css/style.css`(`.toast z-index 60→248` — 상점 모달 240·광고 245/246 위, 타이틀 250·가로 회전 300 아래) · `css/v121.css`(`.toast max-height 30→36px` — 두 줄 토스트 아래 2~3px 잘림 수정) · `index.html`(쿼리 347곳 `?v=219&b=250` — v216~ 의 `v=218v=218` 중복 제거) · `manifest.webmanifest`(start_url `./index.html?v=219&b=250` 중복 제거) · `sw.js`(CACHE `dot-soccer-v219-20261218-1`) · `docs/PLAY_IAP_SKUS.md`(§5 TWA consume/acknowledge 표) · `scripts/v219_check.py`·`scripts/v219_live.py` 신규.
> **Play 상품 ID** — `DS.IAP.skuTable()` 35종(표: `docs/PLAY_IAP_SKUS.md`). TWA consume 6종: `gold_1200` `gold_3300` `gold_5500` `gold_9900` `personality_ticket` `pass_30d`. 나머지 29종 영구(consume 안 함). `pass_30d` 는 Play Console 에 **일회성 인앱 상품**(구독 아님)으로 등록.
> **검증** — ① 로컬 `scripts/v219_check.py` **52 PASS / 0 FAIL**(844×390 · 로컬 서버): 정적 11 · 웹(브리지 없음) 11 — 토스트가 상점 모달 위(z 248>240 · 최상단 · 잘림 0)이고 지급 0 · TWA 모의 25 — PaymentRequest sku/KRW/complete · 금화 consume +5,000 · 30일 패스 consume D-30 · 비서 단품 consume 안 함 · 취소/실패/결제 불가 · 복원(영구+패스+미소비 소모성 1회 지급·재시도·중복 0) · WebView 모의 4(회귀 없음). ② 라이브 `scripts/v219_live.py` **22 PASS / 0 FAIL** — 라이브 파일 7종 md5 = 로컬 SAME · `DS.VER` 219/250 · 웹 금화·복원 토스트 모달 위 + 변동 0(gold 7,492→7,492) · console.error 0 · pageerror 0 · 4xx/5xx 0 · reqfail 0 · TWA 모의 금화 +5,000(consume `tok-gold_1200-1`) · 패스 consume · 비서 consume 0 · 복원 +17,500 1회 · 반복 복원 재지급 0. 스크린샷 6장 `/workspace/downloads/qa-2026-12-18/eleven-iap-fix/`.
> **주의·한계** — 실제 Play 결제 시트·`service.consume()`·셸 `BillingAck` 와의 동시 acknowledge 는 데스크톱 헤드리스 모의라 미실행(실기기 TWA 필요). 앱 셸(`BillingAck`)은 모든 상품을 acknowledge 하므로 consume 실패분은 지급 후 Play 에 남고, 다음 [구매 복원] 이 토큰으로 찾아 다시 consume 한다(재지급 없음). **세이브 구조 변경 없음** — iap localStorage `log[]` 에 `token` 추가(이전 세이브 호환).

> **[v218]** 기준 **v218 (`?v=218&b=249`)** — **⚽ 컷백 게이트·폭·압박 접촉 + 경기 시간 연장(140→225초)** (2026-12-18, 뮤즈)
> **바뀐 파일** — `js/match.js`(크로스 깊이 가중 crossEarlyK 0.42·박스 3명 이상 얼리 허용, 컷백 게이트를 진행도→골문 거리 cutGateDist 34m·받는 동료 개방도 cutQ, 골라인 드라이브 bylineBonus 0.90·측면 캐리어는 터치라인 타고 전진, 공격 폭 widthAtkK 1.16·약측 폭 유지 weakShiftK 0.32·약측 풀백 터치라인 잔류·전통 윙어 삼각 지원 제외, 압박 pressDist218 0.92·pressK218 1.45, **MATCH_SECONDS 140→225**(×1 3분45초·기본 ×2 약 1분53초+컷인, 배속 ×1·×2·×4 유지)·득점 전환 goalK218 0.88, qaSim에 tackles·후보/폭/압박 계측 추가, V216.on=false 롤백 유지) · `index.html` · `sw.js`(CACHE `dot-soccer-v218-20261218-1`) · `manifest.webmanifest` · `scripts/v218_sim.py`·`v218_watch.py` · `HANDOFF.md`. **세이브 구조 변경 없음. 슛 숫자 목표(7~9)는 폐기 — 기준은 지루한 구간 없이 루트가 골고루 보이는 체감.**
> **검증** — ① 연장 전 12경기 A/B(v218 상수 중립화↔v218): 컷백 **0.33→0.75/경기**·크로스 1.08→0.75·태클 **1.75→2.17/팀**·폭 35.6→36.6·득점 2.42→2.50. ② 연장 후 v218 12경기: 팀당 슛 8.29·패스 **109.5/팀**·컷백 0.83·크로스 0.75·태클 **3.92/팀**·양팀 득점 3.08(표본 편차 큼, goalK 조정 여지). ③ 실경기 관전 5경기(844×390, ×2 완주, 경기당 약 2.5분): 스코어 3:1·2:0·4:1·0:1·5:2, 컷백 1.2·크로스 1.6/경기, pageerror 0(로컬 에셋 부재 404 제외). **주의: 득점이 높은 쪽으로 기울 수 있어 실유저 체감 후 goalK218 미세 조정 권장. 시즌 진행 시간은 ×4 배속으로 상쇄 가능.**
>
> **[v217]** 기준 **v217 (`?v=217&b=248`)** — **⚽ 위치 기반 엔진 2단계: 파이널 서드 진입/슛 볼륨 회복 + 자막·배너 동기화** (2026-12-18, 뮤즈)
> **바뀐 파일** — `js/match.js`(V216 상수·효용 조정: wShot 16→22·25m 안 shotCloseK 1.55·30m 밖 shotFarK 0.70, 드리블 과잉 선택 wDribble 1.2→0.60·파이널 서드 돌파 dribbleFinalK 1.25, 패스 기본효용 passBase -0.90, 파이널 서드 후진 패스 감점 finalBackPen 0.42(압박 탈출 제외), 박스 근처 전진 패스 entryBonus 0.30, 스루 공간 게이트 throughOpenMin 5.5→4.2, 크로스/컷백 wCross 3.2·wCut 6.0 · **자막 동기화**: 국면 배너 유지 7.5→2.8초, 만료 시 sitKey 초기화, 캐리어 없는 비행 중에도 볼 위치로 국면 갱신해 반대 국면 배너 제거 · V216.on=false 롤백 유지, 전부 qaV216 tune 중립화 가능) · `index.html` · `sw.js`(CACHE `dot-soccer-v217-20261218-1`) · `manifest.webmanifest` · `scripts/v217_sim.py`·`v217_watch.py` · `HANDOFF.md`. **세이브 구조 변경 없음.**
> **검증** — 12경기 동일 시드 A/B(`scripts/v217_sim.py`, v216 상수 중립화↔v217): 팀당 슛 **5.62→6.33** · 양팀 득점 3.00→2.50 · xG 3.05→3.01 · 크로스 0.83→0.75/경기 · 컷백 0.33→0.17/경기 · 패스 63.2→67.2/팀 · 박스 진입 3.17→3.92/팀 · 0슛 1→0건. 원래 v216 실측(슛 5.17·득점 2.25·컷백 0.75·패스 61.4) 대비 슛·득점·패스는 회복, 컷백은 하락이 남은 과제. 실경기 관전 5경기(844×390 완주): 팀당 슛 4.8·득점 2.4/경기·크로스 0.4·컷백 0.2/경기, pageerror 0.
>
> **[v216]** 기준 **v216 (`?v=216&b=247`)** — **⚽ 위치 기반 경기 엔진 교체 1단계: 효용 판단 + 공간 목표** (2026-12-18, 뮤즈)
> **바뀐 파일** — `js/match.js`(V216 신설: 볼 소유자의 슛·패스 전원·스루·크로스·컷백·드리블을 같은 공간 효용 척도로 채점해 소프트맥스 선택하는 v216Decide — 위치 xG·패스 길목/받는 선수 개방도·전진 가치·차단 위험·박스 안 숫자·능력치(fin/pas/vis/drb)·전술(crossBias/throughBias/short·longBias/shootBias) 반영, 실행은 기존 shoot/kickPass/launchAirCross/dribble 재사용 · 오프더볼 공간 목표 v216Targets — 포메이션 앵커를 볼 위치·전술 폭·라인 높이로 변형, 롤 패턴(인버티드/전통 윙어·오버래핑·타겟맨·포처·폴스나인)·삼각 지원·수비 컴팩트 블록/압박 스탠드오프 · **V216.on=false 한 줄로 기존 엔진 즉시 롤백**, QA 훅 qaV216/v216) · `index.html`(쿼리 347곳) · `sw.js`(CACHE `dot-soccer-v216-20261218-1`) · `manifest.webmanifest` · `scripts/v216_sim.py`·`v216_watch.py` · `HANDOFF.md`. **세이브 구조 변경 없음. 축구장 크기 변경 없음.**
> **검증** — 12경기 동일 시드 A/B(`scripts/v216_sim.py`, V216 off↔on): 팀당 슛 **6.62→5.17** · 양팀 득점 **2.83→2.25** · xG **2.78→2.78 유지** · 크로스 **0.58→0.83/경기** · 컷백 **0.08→0.75/경기** · 패스 **50.6→61.4/팀** · 박스 안 슛 비중 46.5%→64.0% · 중거리(16.5~25m) 득점 비중 40.6%→27.3% · 0슛 0건. 실경기 관전 5경기(844×390 완주): 팀당 슛 3.8·득점 2.6/경기·크로스 0.2·컷백 0.4/경기, pageerror 0. **주의: 슛 볼륨·득점은 아직 v215보다 낮다 — 다음 단계는 파이널 서드 진입/슛 볼륨 회복과 자막 동기화. 체감이 나쁘면 V216.on=false로 즉시 되돌릴 것.**
>
> **[v215]** 기준 **v215 (`?v=215&b=246`)** — **⚽ 축구다움 대수술 2단계: 측면 크로스 복구·오프더볼 롤 최종 보정·목표 스무딩·패스 볼륨** (2026-12-18, 뮤즈)
> **바뀐 파일** — `js/match.js`(V211에 v215 상수: 측면 크로스 우선 게이트 crossPri215 0.78 — 측면 깊이 들어간 윙어·풀백·윙백이 침투·슛 분기 전에 크로스를 먼저 판단, 골라인 깊숙하면 컷백에 양보 · 터치라인 보호 flankShield215 0.45 — 측면 캐리어 태클 성공 배율 하향 · 롤 최종 보정 roleW215 0.78 — v180/v183 레이어에 묻히던 인버티드 윙어 하프스페이스·풀백 오버래핑·타겟맨·포처 목표를 updateTargets 말미에 재블렌드 · 오프더볼 목표 스무딩 smooth215 0.38초 — 캐리어·압박·리시버 제외, 큰 전환은 스냅 · 패스 볼륨 passTempo215 0.76·passAdd215 0.05) · `index.html`(쿼리 347곳) · `sw.js`(CACHE `dot-soccer-v215-20261218-1`) · `manifest.webmanifest` · `scripts/v215_sim.py`·`v215_watch.py` · `HANDOFF.md`. **세이브 구조 변경 없음. 축구장 크기 변경 없음.**
> **검증** — 12경기 동일 시드 A/B(`scripts/v215_sim.py`, v215 상수 중립화↔v215): 팀당 슛 **6.46→7.04** · 양팀 득점 **2.33→2.83** · 크로스 **0.17→0.67/경기** · 패스 **44.5→50.7/팀** · 박스 안 슛 비중 57.1%→46.8% · 중거리(16.5m+) 득점 비중 44%→48.5%. 단 컷백 0.25→0.08/경기로 하락(크로스 우선 게이트가 일부 흡수, 후속 과제). 실경기 관전 5경기(844×390 완주): 팀당 슛 5.3·득점 2.6/경기·크로스 1.0/경기·컷백 0.8/경기, pageerror 0.
>
> **[v214]** 기준 **v214 (`?v=214&b=245`)** — **⚽ 축구다움 대수술 1단계: 선수 간 강제 간격 축소·압박 유지/스탠드오프·능력치 선택 반영** (2026-12-18, 뮤즈)
> **바뀐 파일** — `js/match.js`(V211에 v214 상수: separate 최소 간격 sepScale214 0.55·공 소유자 쌍 0.75·GK 보호 0.55 — 그려지는 토큰보다 6배 넓던 강제 간격을 실제 크기에 맞춤, 압박 담당 히스테리시스 pressHold214 0.62, 압박 스탠드오프 1.1, 슛 선택에 결정력 finShot214·슛 라인 막힘 감점, 패스 대상에 받는 선수 질 recvQ214, 드리블 좋은 선수는 패스 대신 전진, 파이널 서드 판단 tempo214 0.65) · `index.html` · `sw.js`(CACHE `dot-soccer-v214-20261218-1`) · `manifest.webmanifest` · `scripts/v214_sim.py`·`v214_watch.py` · `HANDOFF.md`. **세이브 구조 변경 없음. 축구장 크기 변경 없음.**
> **검증** — 12경기 동일 시드 A/B(`scripts/v214_sim.py`, v214 상수 중립화↔v214): 팀당 슛 **6.38→6.92** · 양팀 득점 **2.58→2.58** · 컷백 **0.08→0.25/팀** · 박스 진입 3.58→4.00. 단 패스 48.7→43.3·크로스 1.0→0.17로 하락(압박 접촉 증가의 부작용, 후속 과제). 실경기 관전 5경기(844×390 완주): 팀당 슛 5.3·득점 2.2/경기·크로스 0.8/팀·컷백 0.3/팀, pageerror 0. 스크린샷에서 압박 접촉·선수 간격 축소 확인.
>
> **[v213]** 기준 **v213 (`?v=213&b=244`)** — **⚽ 득점 루트 다양화+빌드업(중거리 부활·크로스 상향·패스 체인·GK 선방 완화)** (2026-12-18, 뮤즈)
> **바뀐 파일** — `js/match.js`(V211에 v213 상수: 잠금 중 중거리 18~26m·열린 공간 5m·midLockP 0.55, 침투 선행 penK213 0.92, 중거리 선택 midShotK213 1.10·전환 midXgK213 1.60, 크로스 crossK213 2.60·컷백 cutK213 2.20·박스 러너 기준 airProg213 0.52, 패스 선택 passP213 0.90·빌드업 판단 tempo213 0.72, GK 완화 gkK213 1.20, 크로스/컷백 계측 통일, qaSim에 passes/saves/onT 추가) · `index.html`(쿼리 347곳) · `sw.js`(CACHE `dot-soccer-v213-20261218-1`) · `manifest.webmanifest` · `scripts/v213_sim.py`·`v213_watch.py` · `HANDOFF.md`. **세이브 구조 변경 없음**.
> **검증** — 24경기 동일 시드 A/B(`scripts/v213_sim.py`, v212 상수 재현↔v213): 팀당 슛 **5.94→5.96** · 양팀 득점 **2.08→2.29** · 중거리(16.5m+) 득점 비중 **32.7%→55.2%** · 크로스 **0.42→0.79/경기** · 패스 **41.9→48.6/팀** · 유효슛 대비 선방률 **79.2%→72.7%** · 박스 안 슛 비중 65.2%→40.8% · 후속 슛 1.81→1.54. 실경기 관전 5경기(844×390 실제 렌더 루프 완주, `scripts/v213_watch.py`): 팀당 슛 4.9, 중거리 슛 22/49, 중거리 득점 1/3, 크로스 3회·컷백 0회, pageerror 0(로컬 에셋 부재 404 제외). 주의: 컷백은 계수 상향에도 게이트 진입이 적어 미해결, 팀당 슛 7~9 목표는 여전히 미달.

> **[v212]** 기준 **v212 (`?v=212&b=243`)** — **⚽ 세컨드볼 과잉·슈퍼세이브 남발·중거리 소멸 보정** (2026-12-18, 뮤즈)
> **바뀐 파일** — `js/match.js`(saveRebP 0.95→0.72·rebShotP/nextShotP 0.95→0.85/0.82·rebAtkShare 0.72→0.55·리바운드 슈터 발앞 배치 제거→넓게 분산·연속 세컨드볼 상한 rebChainMax 3·GK 캐칭 gkClaimK 0.50→0.85·슈퍼세이브 문구/컷인/평점 가점은 xG≥0.42 선방만·잠금 중 공간 열린 19~25m 중거리 제한 허용 midLockP 0.50) · `index.html`(쿼리 347곳) · `sw.js`(CACHE `dot-soccer-v212-20261218-1`) · `manifest.webmanifest` · `scripts/v212_sim.py`·`v212_check.py` · `HANDOFF.md`. **세이브 구조 변경 없음**.
> **검증** — 12경기 동일 시드 A/B(`scripts/v212_sim.py`, v211 상수 재현↔v212): 팀당 슛 **8.21→5.38**(부풀린 세컨드볼 슛 제거) · 후속 슛 **3.92→1.50** · 빠른 재슈팅 **3.62→1.17** · 박스 안 슛 비중 **80.2%→74.5%** · 16.5~25m 득점 비중 **12%→29.6%**(중거리 부활) · 양팀 합 득점 **2.08→2.33**. `scripts/v212_check.py` 844×390 부팅·버전·상수 PASS(로컬 스냅샷 에셋 부재로 인한 404·외부 터널 오류 제외, pageerror 0). 주의: 팀당 슛 7~9 목표는 세컨드볼 부풀림 없이 미달 — 공격 체인 자체를 늘리는 후속 작업 필요.

> **[v211]** 기준 **v211 (`?v=211&b=242`)** — **⚽ 전방 스루(25~30m 부착 · 25m 밖 수령 즉시 슛 잠금→박스 돌파/컷백 강제) + 세컨드볼·코너 연속 재공격(선방·블록 뒤 라이브 세컨드볼→재슈팅 · 세트피스·코너 재공격) · 득점 밸런스 xgK 0.18** (2026-12-18)
> **바뀐 파일** — `js/match.js`(`V211 = {on, throughK:1.0, throughAccAdd:0.25, lockOrigin/lockDist:25, lockBox:16.5, lockSec:3.2, boxShotWindow:3.0, saveRebP:0.95, rebShotP:0.95, xgK:0.18, mid25XgK:0.90, rebXgK:0.85, headGoalK:0.60, gkClaimK:0.50, cornerAtkBonus:10, cornerAtkK:1.30}` + `v211DirectThrough()`·`v211LockDrive()`·`v211CutMate()`·`v211LiveSecond()` + 25m 밖 스루 수령 `p.v211Lock` 하드 가드 + `M.v211`/`M.qaV211` A/B 훅 + 세컨드볼·코너 전환 상수) · `index.html`(쿼리 347곳 `?v=211&b=242`) · `sw.js`(CACHE `dot-soccer-v211-20261218-1`) · `manifest.webmanifest` · `scripts/v211_sim.py`·`v211_check.py`·`v211_play.py`·`v211_live.py`·`v211_push.py` · `HANDOFF.md`. **세이브 필드 추가 없음**.
> **검증·배포** — ① **30경기 동일 시드 A/B(`scripts/v211_sim.py`, v210↔v211)**: 팀당 슛 **3.90→8.65** · 박스 안(<16.5m) 슛 비중 **33.8%→83.1%** · 25m+ 득점 비중 **15.6%→0.0%** · 양팀 합 득점 **2.37→2.83** · 0슛 경기 **0→0** · 28m 진입 5.73→8.70 · 박스 진입 1.70→5.10 · 전방 스루 7.33/팀·잠금 3.33·박스 마무리 1.22·라이브 세컨드볼 3.73·세컨드볼 재슈팅 3.43·후속 슛 4.68/팀. 원자료 `/workspace/downloads/v211-sim/final/`. ② **로컬 검증** `scripts/v211_check.py` **8 PASS/0 FAIL**(844×390 · 쿼리 347 · DS.VER 211/242 · V211 상수 · 훅 · 콘솔 0·404 0) · `scripts/v211_play.py` **16 PASS/0 FAIL**(새 게임→창단→1R 4:1 완주·결과서 닫기→2R 0:0 · 1R 실제 이벤트: 스루 11·잠금 7·박스 돌파 21/제치기 6/컷백 1·박스 마무리 4·라이브 세컨드볼 7·재슈팅 7·코너 4). ③ **배포** 본체 커밋 **`286ce8e6`**(v210 `5b6976f7` 위) → Pages **`built`** → `scripts/v211_live.py` **5 PASS/0 FAIL**(md5 8파일 라이브=로컬: `index.html` 3317ad95 · `sw.js` b2aa99a0 · `manifest` f769b425 · `js/match.js` 456b7c88 · `js/game.js` 8b062e85 · `js/data.js` 1853070d · `js/i18n-dict.js` 8b0b1611 · `js/iap.js` de5113e5 · DS.VER 211/242 · V211 값 · 콘솔 0·404 0) + `V211_LIVE=1 scripts/v211_play.py` **16 PASS/0 FAIL**(라이브 새 프로필 창단→1R 1:1 완주·결과서 닫기→2R 1:3·결과서 닫기 · 1R 이벤트: 스루 12·잠금 3·박스 돌파 7/제치기 1·박스 마무리 3·라이브 세컨드볼 6·재슈팅 5·코너 5 · 콘솔 0·404 0). 스크린샷 `/workspace/downloads/v211-live/`.

> **[v210]** 기준 **v210 (`?v=210&b=241`)** — **💰 P0 2부 경제(2부 리그 계수 0.92→1.15) · 🔋 컨디션 완화(소모 W9~11/D11~13/L13~16 · 벤치 회복 18 · 자동 로테이션 ON이면 저컨디션 시트 없이 바로 킥오프) · 🐞 v208 3시즌 QA 버그(B1·B2·B3·B4·B6·B8·B9·B10) · 👩 비서 해금 1컷 경기 중 보류 · 🌐 영문 `1 player`** (2026-12-18)
> **바뀐 파일** — `js/game.js`(`V210 = {on, div2K: 1.15, condCost: {W:[9,11],D:[11,13],L:[13,16]}, benchRecover: 18}` + `v210.switch()` A/B · `divK = V210.div2K`(finishMatch·leagueRoundIncomeEst·incomeParts) · `COND_COST = V210.condCost` · `rotateLineup` 경계 `condOf(p) > limit`(B1) · `startMatch` 공통 자동 로테이션 + `opt.noLowXi = 1`(B2 · kickoff 액션의 중복 블록 제거) · `ONBOARD_CUT_PENDING` — `onboardCutOpen` 이 `secTutBlockedByMatch()` 면 보류, `renderHome` 에서 로비 복귀 시 노출(미미 S1) · 시즌 종료 `kickoff` → `ensureSeasonReview` → 시상식/결산(B4 · `renderMatchIdle` 시즌 종료 카드에 [새 시즌 시작]·[결산 보기]) · `squadFullTargetHTML` `marketFee(L.fee, L.fromId)`(B6) · `renderAdvice` 450ms 뒤 패널 없으면 `openSubs(true)` → `DS.Match.resume(true)` 폴백(B8) · 유소년 졸업 버튼 `id="yg-keep-/yg-sell-<id>"`·`aria-label`(B10) · `renderHeader` `(DS.I18N && DS.I18N.lang) || 'ko'`·`DS.I18N.t` 무가드 호출 8곳 `T()` 로 · `bootSafe()` + `__DS_BOOT_ERR`(B3) · `DS.game.v210` QA 훅 · 백과사전 수입·컨디션 문구 상수 참조) · `js/data.js`(`DS.V106.benchRecover 16→18`) · `js/i18n-dict.js`(`if (!I) return;` 가드(B3) · `[/^(.*[^0-9]) 1명$/, '{0} · 1 player']` + `^(.+?) (\d+)명$` lazy(영문 1 player·11명 경계)) · `js/iap.js`(보상형 광고 닫기 버튼 `닫기 · 보상 없음` + 안내 강조(B9)) · `index.html`(쿼리 347곳 `?v=210&b=241` · `#ds-boot-guard` + 리소스 실패 감시·1회 자동 새로고침(B3)) · `sw.js`(CACHE `dot-soccer-v210-20261218-1`) · `manifest.webmanifest` · `scripts/v210_season.py`·`v210_check.py`·`v210_play.py`·`v210_push.py` · `HANDOFF.md`. **세이브 필드 추가 없음**.
> **주의·검증** — ① **2부 38R 실엔진 A/B(`scripts/v210_season.py` · 같은 시드 · 실제 [⏭ 빠른 진행] 경로 · 같은 정책: 자동 로테이션 ON·컨디션<74 무료 휴식 · FA컵 제외)**: 라운드 평균 수입 **1,050.8→1,331.2원** · 주급 1,057.1→1,052.1 · 순수익 **−6.3→+279.1원**(목표 +150~+350 ✓) · 시즌 말 금화 **6,960→17,807원** · 선발 컨디션 평균 **57.9→62.5** · 45 이하 선발 라운드 **30→26/38** · 30 이하 **11→6** · 저컨디션 시트 노출 **30→0/38** · 자동 로테이션 교체 95→71명 · 성적 10/9/19→12/10/16. 원자료 `/workspace/downloads/v210-sim/`(`v210-season-summary.md`·json 38행). ② **검증 `scripts/v210_check.py` A~F 54 PASS / 0 FAIL**(844×390 · 정적 22 · 부팅 DS.VER 210/241 · V210 값·A/B 스위치 · 원클릭 로테이션 45 6명 교체 45→75·UI 즉시 일치 · 자동 로테이션 ON 무팝업 45→75 · 해금 1컷 경기 중 보류→로비 노출→cut=2 · 시즌 종료 로비/공식전 [새 시즌 시작]→시즌2 · 광고 시트 `닫기 · 보상 없음` · en `tired player · 1 player`/`11 players` · js/i18n.js 503 → 한국어 폴백 정상 부팅·킥오프 · js/game.js 503 → 부팅 가드+1회 자동 재시도). ③ **`scripts/v210_play.py` 로컬 실플레이 13 PASS / 0 FAIL**(새 프로필 타이틀→창단식→1R 완주 1:1(65' 스크린샷)→결과서 ✕→로비 2R 해금 1컷→[확인]→자동 로테이션 ON·컨디션 45 셋업→2R 무팝업 바로 킥오프(6명 교체 45→75)→90분 완주 2:1→로비 3R 해금 1컷 · 콘솔 0 · 404 0). ④ **코드 대조 결과 버그 아님**: B5(컨디션 45 고착)는 ①②의 완화로 흡수, B7(FA컵 라운드 '7R' 중복)은 게임 표기(`FA컵 32강`) 정상 — QA `rounds.jsonl` 기록 중복. ⑤ **남은 것(이번 범위 밖)**: 컨디션 45 이하 선발이 26/38라운드 남는 이유는 같은 자리 벤치가 없는 포지션(RB·RWF·LWF 등)이라 자동 로테이션이 못 바꾼다(직접 교체·휴식 필요) · 경기력(팀당 7~9슛) 미달은 v209 기록 그대로.
> **배포** — 본체 커밋 **`7e41c7cc`**(v209 `1d290d8e` 위) → HANDOFF·스크립트 **`6aa27e0d`** → Pages **`built`** → 라이브 `scripts/v210_live.py` **5 PASS / 0 FAIL**(md5 7파일 라이브=로컬: `index.html` b9cf800a · `js/game.js` 8b062e85 · `sw.js` 24a7dea3 · `manifest` 628d8711 · `js/data.js` 1853070d · `js/i18n-dict.js` 8b0b1611 · `js/iap.js` de5113e5 · DS.VER 210/241 · V210 값 · en `1 player`/`11 players` · 콘솔 0·404 0) + `V210_LIVE=1 scripts/v210_play.py` **13 PASS / 0 FAIL**(라이브 새 프로필 창단 → 1R 2:0 완주 → 로비 2R 해금 1컷 → 자동 로테이션 ON·컨디션 45→80 → 2R 0:0 무팝업 완주 → 로비 3R 해금 1컷 · 콘솔 0·404 0). 스크린샷 `/workspace/downloads/v210-live/`.

> **[v209]** 기준 **v209 (`?v=209&b=240`)** — **⚽ 경기력 P2 박스 앞 3지선다(골문 16.5~25m에서 0.8초 안에 컷백/스루 · 1v1 돌파 · 슛 결정, 슛 가중 절반) + P1 체인 단축(판단 주기 0.34~0.60→0.28~0.49초, 패스 비행 ×0.9, 중원 후진·횡패스 감점)** (2026-12-18)
> **바뀐 파일** — `js/match.js`(`V209`/`blankV209`/`v209BoxMate()`/`v209BoxFront()` · `decide()` 박스 앞 3지선다(a 컷백·스루 0.20 / b 1v1 돌파 0.50 / c 슛 0.30·`shotK 0.5`·가뭄 복원 · 박스에 동료 없으면 16.5~30m 공격수를 컷백으로 투입 · `coolT 0.8`) · 수령부 v209 컷백 원터치 표식 · `advanceTime()` 판단 주기 `tempoK 0.82`·파이널 서드 `0.90` · `kickBall()` 패스 비행 `passDurK 0.90` · 패스 후보 점수 후진 `backPen 10`·횡 `lateralPen 4` · `M.v209`/`M.qaV209` · `P1`/`P2` 스위치로 같은 빌드 A/B) · `index.html`(쿼리 347곳 `?v=209&b=240`) · `sw.js`(CACHE `dot-soccer-v209-20261218-1`) · `manifest.webmanifest` · `scripts/v209_sim.py`·`v209_check.py`·`v209_push.py` · `HANDOFF.md`. **세이브 필드 추가 없음**.
> **주의·검증** — ① **30경기 동일 시드 A/B(`scripts/v209_sim.py`, v208 ↔ v209)**: 팀당 슛 **4.27 → 3.88** · **박스 안(<16.5m) 슛 비중 18.9% → 33.7%(×1.78)** · 박스 안 슛/팀 1.80 → **2.17** · 박스 진입(양팀/경기) 1.20 → **1.63(1.36배)** · 28m 진입 5.33 → **5.80** · 양팀 합 득점 2.17 → **2.23** · **25m+ 득점 비중 18.0% → 13.1%** · 0슛 경기 0 유지 · xG 2.79→2.69 · 점유 46.0→46.4% · 판단 수 138.5→152.6 · 캐리 7.2→9.0. 3지선다 선택(팀/경기) = a 0.10 · b 0.67 · c 0.48(합 1.25 = 박스 앞 판단 수). ② **목표(팀당 7~9슛 · 박스 비중 50%+ · 28m 진입 6+)는 미달 — 실측 그대로**: 18.9~25m에서 캐리어가 판단하는 횟수가 **1.25회/팀/경기**뿐이고(그 아래 18.9m는 엔진 `inBox`가 먼저 먹는다), 140초 체인은 7.9개로 v208과 같다 — 슛 물량은 배율이 아니라 **공격 횟수·박스 앞 판단 밀도**의 상한이다(v195~v208과 동일 결론, P2를 v128 전환 분기보다 앞으로 옮겨도 트리거 수는 그대로였다). ③ **P1 파라미터는 실측으로 조정**: 설계 예시(판단 주기 ×0.66 · 비행 ×0.8)로 먼저 재면 슛 4.55→3.65 · 박스 진입 0.80→0.62로 공격이 오히려 줄어 **×0.82/×0.90**으로 다시 맞췄다(30경기 재측정 후 확정). ④ 검증 `scripts/v209_check.py` **A12 · B3 · C6 · D5 · E1 = 27 PASS / 0 FAIL**: 844×390 새 프로필 창단식 → 리그 1라운드 완주(0:2 · 슛 8:3 · xG 2.5:1.4 · 86.8초) · 결과서 ✕ 실클릭 닫힘 · 실경기에서 3지선다 a/b/c 실제 발생(zoneDec 3) · 컷인·배속·하프타임 정상 · 콘솔 0 · 404 0. 스크린샷 `/workspace/downloads/v209-live/`. ⑤ 배포 — 본체 커밋 **`4f66d228`**(v208 docs `19140fdc` 위).

> **[v208]** 기준 **v208 (`?v=208&b=239`)** — **🔒 관리자 모드 완전 잠금(오픈 빌드) · 🛒 구단 상점 공개(`IAP_PUBLIC=true`) · 🛡 결제 안전장치(브리지 없으면 유료 지급 0) · 🌐 상점 5탭 6개 언어 손번역·잘림 0px** (2026-12-17)
> **바뀐 파일** — `js/game.js`(`ADMIN_LOCKED = true` — `adminOn()` 이 항상 false, `ensureAdmin()` 이 옛 세이브 `S.admin.on` 회수 · `?admin=1` 부팅 진입로 삭제 · `ONBOARD_URL_SKIP = false`(`?unlock=1`·`?onboard=skip` 잠금) · `tb-club` `data-act="admintap"` 제거 · 🔧 관리자 칩·로비/경기 ⏭ 스킵 마크업 제거 · `admintap`/`adminskip` 액션 무동작 · `DS.game.admin.set/tap` 무효 · 상점 진입 액션 `!DS.IAP.open` 가드) · `js/iap.js`(`IAP_PUBLIC = true` · `IAP_TEST = false` · `Bridge.purchase` 테스트 분기 → `no_bridge` 실패 · `payable()`/`noticeStore()` · `askBuy`/`doBuy`/`restore` 이중 가드 · 배지 `정식 오픈` · '테스트 광고'·'(테스트 결제)' 문구 제거 · 상점 긴 안내문을 문장 단위 `tr()` 로 재구성) · `css/v208.css`·`js/i18n/v208-tags.js`(신규) · `index.html`(쿼리 345곳 `?v=208&b=239` · css·사전 2줄) · `sw.js`(CACHE `dot-soccer-v208-20261217-2` · 프리캐시 2줄) · `manifest.webmanifest` · `scripts/v208_check.py`·`v208_live.py`·`v208_live_match.py`·`v208_push.py` · `HANDOFF.md`. **세이브 필드 추가 없음**(`S.admin.on` 은 읽되 항상 false 로 회수).
> **주의·검증** — ① **관리자 잠금**: `?admin=1`·`?unlock=1`·로고 5연타·`DS.game.admin.set(true)`·`tap()`·`skip()` 어느 길로도 `adminOn()` 은 false, 옛 세이브에 켜져 있던 `S.admin.on` 은 부팅·렌더마다 `ensureAdmin()` 이 회수(실측 5경로 전부 false · 관리자 칩/스킵/전체 해금 마크업 0건). ② **결제 구멍(중요)**: 예전엔 `Bridge.kind()` 가 `test` 면 0.55초 뒤 성공 처리해 **브리지 없는 웹에서 유료 상품이 공짜로 지급**됐다 → `Bridge.purchase` 가 `no_bridge` 로 끝나고 `askBuy`/`doBuy`/`restore` 가 각각 막고 안내 토스트(`스토어 앱(Google Play) 정식 결제 연동 중입니다`, 6개 언어)만 띄운다. **844×390 실측: 금화 클릭 → 확인 시트 없음 · 토스트만 · 금화 7,200 불변 · 보유 0 · 직접 `DS.IAP.buy/askBuy` 도 false** / **가짜 `window.AndroidBilling` 을 심으면 payable true → 결제 확인 → 5,000 금화 지급**(실결제 경로 정상). ③ **상점 공개**: 신규 유저(세이브 없음)에서 헤더 [상점] 보임 → 상점 열림 · 배지 `정식 오픈` · 5탭 · 화면에 `테스트/관리자` 문구 0. ④ **다국어**: 긴 안내문이 문장 중간 `<b>` 때문에 조각조각 로마자로 떨어지던 것을 문장 단위 `tr()` 로 바꾸고 6개 언어 손번역 + 비서 13명 이름·직함·탭 이름·금화 표기(`5,000 금화` → `5,000 gold`)·태그(가볍게/인기/넉넉히/최대) 사전 보강 → **7개 언어 × 5탭 로마자/한글 잔재 0**(선수 이름 `CM 황태호` 만 게임 규칙대로 로마자). ⑤ **잘림**: 비서 카드 이름·직함(ja/vi/es/pt 2~20px)·구단주 팩 설명(en/ja/es/pt 40~119px)이 말줄임으로 잘리던 것을 `css/v208.css` 2줄 허용으로 0px — 844×390 기준 7개 언어 × 5탭 잘림 0. ⑥ 검증 `scripts/v208_check.py` **A30 · B11 · C8 · D15 · E2(7개 언어×5탭) · F2 · G6 = 74 PASS / 0 FAIL**(844×390 리그 1라운드 완주 1:0 · 결과서 ✕ 실클릭 닫힘 · 콘솔 0 · 404 0). 스크린샷 `/workspace/downloads/v208-live/`. ⑦ 배포 — 본체 커밋 **`0b61c6b1`** → 태그·sw 보정 **`f11db081`** → Pages **`built`**. 라이브(`scripts/v208_live.py`) **14 PASS / 0 FAIL**(DS.VER 208/239 · v208.css·tags 로드 · `?admin=1`/`?unlock=1` 무시 · 관리자 UI 0 · 상점 5탭·정식 오픈 배지 · 브리지 없음 → 안내만·공짜 지급 0 · en 상점 로마자 0 · 콘솔 0·404 0 · md5 7파일 일치) + `scripts/v208_live_match.py` **7 PASS**(라이브 리그 1라운드 완주 2:1 · 결과서 ✕ 실클릭 · 콘솔 0·404 0). ※ **남은 것**: 실제 Play Billing(앱 래퍼 `AndroidBilling`) 미연결 — 붙기 전까지 웹에서는 모든 유료 버튼이 안내 토스트만 띄운다(의도). 보상형 광고도 아직 5초 시뮬레이션이라 하루 한도 내 무료 보상이 나간다(설계대로 유지).
> **[v207]** 기준 **v207 (`?v=207&b=238`)** — **🔄 로테이션 반영(P0: 시트만 바뀌고 로비·경기 선발이 옛 상태) · ✕ 결과서 닫기 가림(비서 무대 z) · ⚡ 스카우트 전술 실연동(상대 약점 축 + 카드 덱) · 👩 김다정·차유나 2,200원급 능력 조정 · 🎆 황금 불꽃·오로라 900원 유료화(+1시즌 체험권) · 🎟 쿠폰 공개목록 0 + 배포용 4종** (2026-12-17)
> **바뀐 파일** — `js/game.js`(`condrotate` 액션 `renderAll()` · `squadRestore()` 가 `syncTeamCond()` 재계산 · `rotateLineup()` 은 벤치 자리 1:1 스왑(재편성 폐지) + 가드 실패 시 `[]` 반환 · `secModalLayerWatch()`(MutationObserver → `body.sec-modal`) · `v195Rec()/v195TacSame()/v195DeckCard()` 상대 약점 축 실연동 + 카드 덱 편성 · `fireUsable/firePassInfo/firePassRollover/fireOwnedPurge` · `COUPON_CODES` 배포용 4종 · 쿠폰 시트 목록 제거 · `DS.game.v207` QA 훅) · `js/v107.js`(FIRE `basic` 무료 신설 · `gold` iap 900 · `fire.pass` · SEC `sp_11` 훈련 +8% / `sp_12` 팬 +12%) · `js/data.js`(김다정·차유나 태그·`fx.rest` 제거) · `js/match.js`(`V105.skins.basic` · 기본 `skin: 'basic'`) · `js/iap.js`(상점 스킨 안내문 현행화) · `css/v207.css`·`js/i18n/v207-tags.js`(신규) · `index.html`(쿼리 343곳 `?v=207&b=238` · css·사전 2줄) · `sw.js`(CACHE `dot-soccer-v207-20261217-1` · 프리캐시 2줄) · `manifest.webmanifest` · `scripts/v207_check.py`·`v207_smoke.py`·`v207_probe*.py`·`v207_live.py`·`v207_push.py` · `HANDOFF.md`. **세이브 필드 추가 1개**(`v107.fire.pass = {key, season}` — 옛 세이브는 null, 진행 그대로).
> **주의·검증** — ① **로테이션(P0)**: `condrotate` 가 시트만 다시 그려 로비 컨디션·선발 표시가 옛 값으로 남았고, `squadVerify` 롤백 때 `syncTeamCond()` 를 다시 부르지 않아 `S.condition`(바뀐 숫자)과 `S.lineup`(되돌린 선발)이 어긋났다. 또 `S.bench = autoBench(...)` 가 벤치를 통째 재편성해 특별(openLegend) 선수가 빠지면 '인원이 달라졌다'로 전부 롤백됐다 → ⑴ `condrotate` 뒤 `renderAll()`, ⑵ `squadRestore()` 에서 선발 평균 재계산, ⑶ 로테이션은 **벤치 자리에서 1:1 스왑**(구성원 불변), ⑷ 가드가 걸리면 교체 0 반환. **844×390 실측: 컨디션 20~26 선발 4명 → 3명 교체 · 시트 제목 65→83 · 로비 `평균 컨디션 65→83` · `S.condition`=선발 평균 83 · 선발/벤치 중복 0 · 1군 18 · 주급 불변 · 가드 발동 0.** ② **결과서 닫기 가림**: `#modal`(z40) < `#m-overlay`(55) < `#m-sec`(58) 이라 비서 무대가 켜져 있으면 결과서·결산의 오른쪽 위 [닫기 ✕]을 덮었다 → `#modal` 의 class 를 MutationObserver 로 지켜 모달이 열린 동안만 `body.sec-modal` 을 켜고 `css/v207.css` 가 `#modal` z60 · `#m-sec` z36 으로 뒤집는다. **elementFromPoint 실측: ✕ 중심 = 닫기 버튼 · 실클릭으로 닫힘 · 닫으면 비서 무대 z58 복귀.** ③ **스카우트 ⚡ 전술 적용**: v206까지는 상대 약점이 아니라 우리 포메이션 고정값(`MU_SCRIPT`)만 비교해, '뒷공간 침투' 추천이 떠도 지시는 그대로인데 칩만 ✓ 적용됨이었다 → 추천을 `DS.matchupOf(내 대형, 상대 대형).main`(상대 약점 축)에서 만들고 축별 지시표(`V195_AXIS_TAC` 9축)로 성향·라인·압박·루트를 세팅, 그 축의 전술 카드(`space→linebreak` 등)를 **보유 중이면 덱에 자동 편성**(미보유면 지시만). ✓ 적용됨 = 지시 4축 일치 **+ 보유 카드는 덱 포함**. 실측: 상대 3-2-4-1D(뒷공간 취약) → `공격적 · 라인 높게 · 전방 압박 · 양쪽 루트` 세팅, 카드 미보유 시 지시만·✓, `뒷공간 침투` 해금 뒤 클릭 → 덱 3→4장·✓ 적용됨. ④ **김다정·차유나**(2,200원): 공통 +8%·개성 2줄 → **공통 경기 수익 +5% + 개성 1줄**(김다정 훈련 성장 +8%, 차유나 팬 획득 +12%). 비서실·상점 카드·6개 언어 라벨이 `secLines()` 한 출처라 함께 바뀐다. ⑤ **골 폭죽 유료화**: 무료 폭죽은 **`기본`(basic) 1종**만 남기고 `황금 불꽃`·`오로라`를 상점 [폭죽 · 문장]에서 각 **900원**으로. 옛 세이브에 무료로 들어 있던 `황금 불꽃`은 부팅에서 정리(`fireOwnedPurge`). 체험권은 `v107.fire.pass`(1시즌)로만 켜지고 **시즌이 넘어가면 `ensureSeasonExtras()` 가 만료**시켜 기본 폭죽으로 돌린다(토스트·로그). ⑥ **쿠폰**: 등록 모달의 오른쪽 공개 카드 4종을 전부 없애고 **코드 직접 입력창만**(안내 `배포된 쿠폰 코드를 입력하세요`, 7개 언어). 배포용 4종(구단당 1회) — `GOLDFIRE1`(황금 불꽃 1시즌 체험권 · 바로 장착) · `DRINKPACK3`(드링크 3장) · `GOLDBOOST1000`(금화 1,000) · `STYLECARD1`(성향 변경권 1장). 오로라 체험권은 없다. **실측: 공개 카드 0 · 화면 코드 노출 0 · 4종 지급(금화 7,200→8,200 · 드링크 0→3) · 같은 코드 두 번째 거절 · 다음 시즌에 황금 불꽃 만료·기본 복귀.** ⑦ 검증 `scripts/v207_check.py` **A~H 92 PASS / 0 FAIL**(A33 정적 · B5 부팅·옛 세이브 정리 · C9 로테이션 · D5 모달 가림 · E13 전술 연동 · F7 상점/사무국 · G11 쿠폰 · H5 844×390 리그 1라운드 완주 2:0 슈팅 8:3 · 콘솔 0 · 404 0). 스크린샷 `/workspace/downloads/v207-live/`. ⑧ 배포 — 본체 커밋 **`ffdf5e98`**(v206 `4e08ff5a` 위) → Pages **`built`**. 라이브(`scripts/v207_live.py`) **13 PASS / 0 FAIL**(DS.VER 207/238 · v207.css·v207-tags.js 로드 · 기본 폭죽만 무료 · 로테이션 65→83 로비/선발/S.condition 일치 · 비서 무대 위 ✕ 도달·실클릭 닫힘 · 추천 = 상대 약점 축 `space` · 쿠폰 공개 카드 0·코드 노출 0 · GOLDFIRE1 장착·다음 시즌 만료 · 콘솔 0·404 0 · md5 10파일 라이브=로컬) + `scripts/v207_live_match.py` **5 PASS**(라이브 리그 1라운드 완주 3:1 슈팅 6:5 · 결과서 ✕ 실클릭 · 콘솔 0·404 0). ※ 라이브 실경기는 dpr 2 에서 헤드리스 페이지가 한 번 크래시(v198 기록과 같은 현상) → dpr 1 로 재실행해 완주.
> **[v206]** 기준 **v206 (`?v=206&b=237`)** — **🏛 구단 사무국 `팀 컨디션 · 회복` + `처방 아이템` 2블록 제거 · 🪑 마이팀 벤치 체력바를 초상화 왼쪽 세로 바로(이름 가림 0px) · 📢 공지에서 2026.12.14 비서 가격·입문 팩 항목 제거** (2026-12-17)
> **바뀐 파일** — `js/game.js`(사무국 분기에서 `conditionModalHTML(true)` 카드·처방 카드 삭제 · 벤치 카드에 `.pc-face` 상자 + 바 `height(%)` 인라인) · `js/v142.js`(`NOTICES` 에서 `v175-shop` 제거) · `css/v206.css`(신규 — 세로 바·숫자 배지) · `index.html`(쿼리 343곳 `?v=206&b=237` · css 한 줄) · `sw.js`(CACHE `dot-soccer-v206-20261217-1` · 프리캐시 1줄) · `manifest.webmanifest` · `scripts/v206_check.py`·`v206_live.py`·`v206_live_ui.py`(라이브에 세이브 주입해 화면 실측)·`v206_live_match.py`·`v206_probe_bench.py`·`v206_probe_sizes.py`·`v206_probe_office.py`·`v206_push.py` · `HANDOFF.md`. **세이브 필드 추가 없음**.
> **주의·검증** — ① 사무국: 로비 회복 CTA(+5)·광고 회복(+7)·킥오프 컨디션 시트는 그대로, 사무국 카드 순서는 `구단 명성 → 보드진 → 스태프 → 스폰서 → 라커룸 → 1군 선수단(18줄)`. ② 벤치: v201이 바를 사진 위 절대좌표로 얹어 실기기에서 사진 높이와 어긋나 이름을 가렸다 → 초상화+컨디션을 한 상자(`.pc-face` 36px)에 묶어 바는 초상화 왼쪽 세로(아래→위), 숫자는 초상화 오른쪽 세로 가운데 — **844×390·882×411·780×360 실측 이름/바/숫자/포지션 겹침 0px · 이름 잘림 0 · 카드 높이 64.2px 그대로**. ③ `scripts/v206_check.py` **58 PASS / 0 FAIL**(A16·C27·D6·E6·F3 — 로컬 844×390 리그 1라운드 완주 3:1 슈팅 7:2 · 콘솔 0 · 404 0). 스크린샷 `/workspace/downloads/v206-live/`. ④ 배포 — 본체 커밋 **`b7063ead`**(v205 `ebe93aa0` 위) → Pages **`built`**(81/2분) → 라이브 `scripts/v206_live.py` **14 PASS / 0 FAIL**(DS.VER 206/237 · 벤치 7장 겹침 0px · 사무국 두 블록 0 · 공지 4건 · md5 6파일 일치) + `v206_live_match.py` **3 PASS**(라이브 1라운드 완주 3:0 슈팅 14:1 · 콘솔 0 · 404 0).
> **[v205]** 기준 **v205 (`?v=205&b=236`)** — **🌐 마이팀 커스텀 전술 카드 6개 언어 손번역(오역·기계번역·말줄임 0) · 🩹 회복 시트 본문 마지막 줄이 하단 고정 바에 반쯤 잘리던 문제 해소** (2026-12-17)
> **바뀐 파일** — `js/i18n/v205-tags.js`(신규 · 6개 언어 손번역 49키) · `css/v205.css`(신규) · `js/game.js`(`ctacHTML()`·`ctacSlotsHTML()`·카드 머리·프리셋·저장칸·토스트 7종 `T()` 화 · `conditionModalHTML()` 시트 안내 두 줄 정리 + `지친 선수 {n}명` T() · `openConditionModal()` `cond-gate` 클래스·목록 페이드 동기 · 시트 제목/[킥오프] 버튼/저컨디션 토스트 `T()`) · `index.html`(쿼리 342곳 `?v=205&b=236` · css·사전 2줄 추가) · `sw.js`(CACHE `dot-soccer-v205-20261217-1` · 프리캐시 2줄) · `manifest.webmanifest` · `scripts/v205_check.py`·`v205_probe_ctac.py`·`v205_probe_cond.py`·`v205_ko_same.py`·`v205_live.py`·`v205_push.py` · `HANDOFF.md`. **세이브 필드 추가 없음**.
> **주의·검증** — ① **커스텀 전술 카드(마이팀 → 전술·지시)**: v204까지 라벨이 `T()` 없이 DOM 자동번역에만 기대 ja `選手費逆襲`(선수비 역습)·`空のカーン`(빈 칸), vi `báo chí cao`(하이프레스)·`Tích hợp công cụ phù hợp`(경기 엔진 연동), en `Lateral deployment proportion`(측면 전개 비중)·`defensive line height`·`blank space`, es/pt `Proporção de implantação lateral`·`prensa alta` 같은 오역이 나왔고, 62px 라벨 칸·카드 머리에서 `Lateral deployment proportion`(85px/62px)·`Instruções táticas personalizadas`(168/128)·`Custom Tactical Instructions`(148/145)가 말줄임으로 잘렸다 → 카드의 모든 문구를 `T()`로 감싸고 `js/i18n/v205-tags.js`에 축구 용어로 손번역(카드 머리·3축·5단계×3·프리셋 4·저장칸·안내·토스트). **6개 언어 실측: 한글 0 · 오역 잔재 0 · 말줄임 0**(예: en `Custom tactics / Line height / Width / High press / Counter / Wing play / Empty`, ja `カスタム戦術 / 最終ライン / サイド比重 / ハイプレス / カウンター / サイド攻撃`, es `Tácticas propias / Altura defensa / Amplitud / Presión alta / Contragolpe / Por bandas`). **한국어 카드는 v204와 완전 동일**(`innerText` 26줄·283×196·문구 그대로, 프리셋에 `title` 툴팁만 추가). ② **회복 시트(v204 라이브 QA)**: 844×390 실측에서 시트 367px·본문 164px(내용 249px)·하단 고정 바 144px → 본문이 85px 넘쳐 스크롤 경계(=고정 바 윗선)에서 `경기에 뛴 선수만 …` 안내 줄이 **가로로 반쯤 잘렸고**, 마지막 줄(회복 수단 안내)은 스크롤해야만 보였다. → 글자 줄은 모두 제자리에 두고 **지친 선수 목록만** 스크롤하는 flex 레이아웃(`.cond-gate`)으로 바꾸고, 시트 안내는 두 줄로 정리(중복되는 `무료 휴식 가능 · 킥오프 게이트`는 바로 아래 버튼이 같은 말을 하므로 시트에서만 뺌, `경기 후` 값은 승·무·패 → `-10~18` 범위로 압축) + 안내 한 줄 삭제 + 목록 줄 17px. **결과(7개 언어 실측): 본문 스크롤 0(sh=ch 158) · 글자 줄 잘림 0 · 고정 바 겹침 0 · 목록 3줄 전부 보임(스크롤 0, ko/ja/zh-TW/vi/es/pt 모두 sh=ch=57)** — 처음 열었을 때 마지막 줄까지 온전히 보인다. 드링크 버프 줄이 붙는 예외(본문 164px)에서도 글자 줄은 잘리지 않고 목록만 짧아진다(2줄→1.5줄, 스크롤). ③ **덤으로 고친 것**: 시트 제목(`Sun Bal Pyeonggyun Keondisyeon 24 — Hoebokhago Kick-off`)·[킥오프] 버튼(`Sun Bal Pyeonggyun 30 Lee Sangieoya …`)·저컨디션 토스트·`지친 선수 18명`(→ `Ji Chin Sun Su 18 Myeong`)이 6개 언어에서 로마자로 새던 것 → `T()` + 손번역. ④ 검증 `scripts/v205_check.py` **A~F 133 PASS / 0 FAIL**(A13 정적 · B2 부팅 · C24 카드 6개 언어 · D14 카드 실클릭 ko/en(프리셋·저장·불러오기·슬라이더·성향) · E75 회복 시트 7개 언어(초기/끝 스크롤·드링크 버프 예외) · F4 844×390 리그 1라운드 실경로 완주 3:0 · 슈팅 5:2 · 콘솔 0 · 404 0) · 스크린샷 `/workspace/downloads/v205-live/`.⑥ **배포** — 본체 커밋 **`4e73aef4`**(v204 docs `dd7cf3f1` 위) → HANDOFF 커밋 **`feccee53`** → Pages **`built`**(81.7초). 라이브(`scripts/v205_live.py`) **39 PASS / 0 FAIL**: DS.VER v205/b=236 · v205.css·v205-tags.js 로드 · ko 카드 한국어 그대로(표준·하이프레스·선수비 역습·측면 공세) · 회복 시트 cond-gate(본문 sh=ch 158 · 목록 sh=ch 57 · 겹침 0 · 마지막 선수 줄 보임) · 실경기 완주(2:0 · 슈팅 5:2 · 보상 1,913 — 실경로 4회 모두 결과서 도달) · 6개 언어 카드 한글 0·오역 잔재 0·말줄임 0 · 콘솔 0·404 0 · md5 6파일 라이브=로컬(`index.html` bf1d176f · `sw.js` b7b533ad · `manifest` 4024bf3b · `js/game.js` 2a3cfa31 · `css/v205.css` 04d46472 · `js/i18n/v205-tags.js` c95dade7). 
 ⑤ **남은 것(이번 범위 밖)**: 💾 저장칸 줄은 `.sq-pane-body` 스크롤 아래(v204와 동일 — 스크롤하면 보임) · 경기력(팀당 7~9슛) 미달은 v203 기록 그대로.
> **[v204]** 기준 **v204 (`?v=204&b=235`)** — **🧱 로비 `현재 N위` 줄 가림 0px(⚠ 띠를 은퇴/편지 칩과 같은 행으로) · 🔢 회복 팝업 광고 회복 (2/2) · 📖 백과사전 수입 문구(중계권 215 · ×0.92) · 🕹 첫 공식전 가이드 터치 보장 · 🌐 터치라인 지시 드로어·스트립 6개 언어 손번역** (2026-12-17)
> **바뀐 파일** — `js/game.js`(`lobbyEventRowHTML()`·`lowXiCtaHTML(short)` — ⚠ 띠 + 은퇴/편지/라커룸 칩을 `.v201c-events` 한 행에 · `condRecoveryHTML()` 분모 `adRewardMax('cond')` · 백과사전 구단 탭 수입 문구 · `tutOpen()` 비서 무대(#m-sec z58) 위 z-index 59 보장 · `touchDrawerHTML()`/`touchSummaryParts()`/`updateTouchHud()` 라벨 `T()` · `TOUCH_ABBR` 6개 언어 스트립 약어표 · QA 훅 `DS.game.v204`) · `css/v204.css`·`js/i18n/v204-tags.js`(신규) · `index.html`(쿼리 338곳 `?v=204&b=235` · css·사전 2줄) · `sw.js`(CACHE `dot-soccer-v204-20261217-1` · 프리캐시 2줄) · `manifest.webmanifest` · `scripts/v204_check.py`·`v204_probe_lobby.py`·`v204_probe_guide.py`·`v204_probe_drawer.py`·`v204_i18n_audit.py`·`v204_live.py`·`v204_push.py` · `HANDOFF.md`. **세이브 필드 추가 없음**.
> **주의·검증** — ① **로비 가림(v201 라이브 QA)**: 원인은 ⚠ 낮은 컨디션 띠가 CTA 그리드 `grid-row 1` 을 따로 차지해 CTA 가 21px 높아지고, 그만큼 `.lb-hero-copy`(overflow hidden)가 118→96px 로 줄어 `📊 현재 N위` 줄(19px)이 14px 잘린 것. 띠를 은퇴/편지/라커룸 칩과 같은 행에 앉혀(띠 1.6 : 칩 1) CTA 행 높이를 v201 과 동일한 26px 로 되돌렸다 — **4상태 실측(띠+이벤트 / 띠만 / 이벤트만 / 둘 다 없음) 순위 줄 19/19px 보임 · 덮는 요소 0 · CTA 바닥 340 ≤ 카드 345 · 띠·칩 말줄임 0**. ② **회복 팝업**: `condRecoveryHTML()` 의 `'/3'` 하드코딩 → `adRewardMax('cond')`(=2). 시트 실클릭 `📺 광고 보고 회복 +7 (2/2)` 확인 — 로비 `(2/2)`·광고 시트 `하루 2회`·백과사전과 같은 값. ③ **백과사전**: 구단 탭 수입 안내가 v114 시절 `중계권(1부 500 · 2부 240, ×0.62)` 그대로였다 → `중계권(1부 500 · 2부 215, 2부 리그 경기 ×0.92) + … 경기 수입 합계에는 자금 배율 ×0.58` 로 현행화(코드 `DIV_TV[2]=215` · `divK 0.92` · `INCOME_K 0.58`). ④ **첫 공식전 가이드(1/4)**: `#m-sec`(z 58)는 이 경로에서 `display:none` 이고 `.sec-scrim` 은 가이드를 덮지 않는다 — `elementFromPoint` 로 [다음]·[건너뛰기] 도달 true, 실클릭으로 1/4→2/4→3/4→4/4→[시작]·경기 재개(paused false) 확인. 예외(비서 무대가 겹쳐 뜨는 경우)에도 눌리도록 `tutOpen()` 이 `#m-sec.on` 일 때 `#m-overlay` z-index 를 59 로 올리고 닫을 때 되돌린다. ⑤ **다국어**: 드로어 라벨이 `T()` 없이 DOM 자동번역(기계번역)에만 기대 `aggressive tendency`(공격 성향) · `Strong`(압박 '강함') · `box density`(박스 밀집도) · zh-TW `手術`(조작) 같은 오역이 나왔다 → 라벨을 `T()` 로 감싸고 `v204-tags.js` 에 6개 언어 손번역(축구 용어) 추가, 스트립은 폭이 좁아 `TOUCH_ABBR` 약어표 사용. **6개 언어 드로어·스트립 한글 0 · 말줄임 0**(`scripts/v204_probe_drawer.py`·`v204_i18n_audit.py`). 한국어 화면은 그대로(지시·슛 100%·균형·기본·기본·양쪽). ⑥ 검증 `scripts/v204_check.py` **A~E 47 PASS / 0 FAIL**(A10 정적 · B2 부팅 · C7 로비 4상태 · D26 회복/백과사전/가이드 4단계/6개 언어 · E2 844×390 리그 1라운드 실경로 완주 · 콘솔 0 · 404 0) · 스크린샷 `/workspace/downloads/v204-live/`.
> **[v203]** 기준 **v203 (`?v=203&b=234`)** — **⚽ 최종 3분의 1 체류·28m 진입(경기력 6차): 빌드업 가속 · 중원 캐리 · 3분의 1 실책 직후 재압박 · 박스 가담 4명 · 라인 뒤 원터치 마무리** (2026-12-17)
> **바뀐 파일** — `js/match.js`(`V203`/`blankV203`/`M.v203`/`M.qaV203` · `v203Carry()` 중원 운반 · `giveBall()` 점유 체인·재압박 창 · `decide()` 체인 계측·원터치 마무리 · `advanceTime()` tempoOwn 0.88/tempoMid 0.90 · GK 배급 0.80 · `tryTackle` 재압박 배율 · 인터셉트 재압박 배율 · `v195BoxCfg` 박스 4명 + 늦은 주자 2명) · `index.html`(쿼리 338곳 `?v=203&b=234`) · `sw.js`(CACHE `dot-soccer-v203-20261217-1`) · `manifest.webmanifest` · `scripts/v203_sim.py`·`v203_sweep.py`·`v203_check.py`·`v203_live.py`·`v203_push.py` · `HANDOFF.md`. **세이브 필드 추가 없음**.
> **주의·검증** — ① **30경기 A/B(같은 시드 8100~, 판정·연출 난수 고정, v202 ↔ v203)**: 팀당 **슛 3.78 → 4.27** · **0슛 경기 2 → 0** · **7~11슛 밴드 8% → 23%** · 28m 안 결정 7.7 → 7.7 · 28m 진입 5.57 → 5.40 · 박스 진입 1.37 → 1.20 · **득점 2.30 → 2.17** · **박스+박스앞(25m 안) 득점 84.4% → 82.0%** · 중거리(25m+) 15.6% → 18.0% · 콘솔 0. ② **목표(팀당 7~9슛 · 28m 진입 8+) 미달 — 원인 실측**: 12경기 스윕으로 8종 배율(자기진영/중원 템포 · 캐리 강도·간격 · 라인 뒤 스루 · 박스 가담 5+3 · 재압박 0.9/1.5 · 수비 3분의 1 태클 0.75 · 중원 태클·차단 0.35 · 블록 깊이 120/160 · 패스 속도 1.2)을 각각 시험했지만 **슛 3.8~5.0 · 28m 진입 5.4~6.9 · 진입→슛 5.0** 에서 평평했다. 경기당 의사결정이 131→140회로만 늘고 28m 안 결정은 7.7로 고정 — **엔진의 이벤트 밀도(140초 경기에 결정 140회)가 상한**이고, 배율로는 넘을 수 없다. 다음 단계는 결정 밀도/공수 전환 설계를 바꾸는 별도 버전(호진님 결정 필요). ③ **유지된 것**: v202 중거리 억제(`rangeCap 33` · `mid25K 1.5` · `farXg2 0.55`)·블록 깊이(blockK 80/pivot 0.40)는 손대지 않았고, 박스+박스앞 득점 비중 82% · 중거리 18% 로 목표(65%+ · 25% 이하) 안. ④ **검증** `scripts/v203_check.py` **A~D 25 PASS / 0 FAIL**(A10 정적 · B5 부팅 · C6 844×390 실클릭: 창단 완료 → [킥오프] → 경기 화면 → 리그 1라운드 완주(슈팅 0:6 · 0:1) · 콘솔 0 · 404 0 · D4 시뮬 훅 3경기). 스크린샷 `/workspace/downloads/v203-live/`. ※ 첫 공식전 가이드(1/4)는 캔버스에 떠 있는 동안 시계가 멈춘다(가이드 대기) — 이번 패치와 무관한 기존 동작.
> **[v202]** 기준 **v202 (`?v=202&b=233`)** — **⚽ 수비 라인·블록 깊이·오프사이드 경계 구조 개편(28m 진입 1.6배 · 박스 진입 1.4배 · 박스+박스앞 득점 비중 41%→84% · 중거리 득점 60%→16%) + 🐞 미미 리포트 4건(주급 배지 과장 · 금카드 결산 재노출 · 감독 계약 만료 방치 · 1부 우승 '잔류' 기록)** (2026-12-17)
> **바뀐 파일** — `js/match.js`(`V202`/`blankV202`/`v202Frame`/`v202Bucket` · `blockOf()` 블록 깊이 threat 연동(pivot 0.40·blockK 80·maxDeep 24) · `attackTarget` 최전방 라인 대기(`fwHoldK` 1.5) · `decide()` 사거리 상한(`rangeCap` 33m)·구역별 슛 배율(`mid25K` 1.5·`edgeK` 2.6·`boxK2` 1.3)·가뭄 하한 거리(`droughtRange` 31m) · `shoot()` 25m 밖 xG(`farXg2` 0.55) · 28m·박스 진입/블록 라인/슛·골 거리 계측 · `M.v202`/`M.qaV202`) · `js/game.js`(`leagueRoundIncomeEst` → 실제 지급 재료 · `v42IncomeCalc` 분리 · `S.goldGiftSeason`/`S.goldGiftCarry`/`goldGiftRollover()`/`claimGoldGift(silent)` · `lgContractAskHTML()`/`lgOfferEnsureNow()`/`closeModal` 훅/재시도 6회 · 1부 `outcome '우승'` + 색 · `DS.game.v202` QA 훅) · `index.html`(쿼리 338곳 `?v=202&b=233`) · `sw.js`(CACHE `dot-soccer-v202-20261217-1`) · `manifest.webmanifest` · `scripts/v202_sim.py`·`v202_check.py`·`v202_probe.py`·`v202_push.py` · `HANDOFF.md`. **세이브 필드 추가 2개**(`goldGiftSeason`·`goldGiftCarry` — 옛 세이브 자동 보정, 진행 그대로).
> **주의·검증** — ① **수비 구조**: snap 실측에서 상대 블록이 자기 골문 26~28m에 벽처럼 서 있고(수비 라인 진행도 0.75~0.83) 공격 최전방은 하프라인(0.50)에 머물러 두 줄 사이 30m가 늘 비었다 → ⑴ `blockOf()` 깊이를 공 위치(threat)에 연동해 블록이 **자기 골문 26m ↔ 14m**를 오르내리게, ⑵ 그 라인에 맞춰 오프사이드 경계가 함께 내려가 20~28m가 열리게, ⑶ 최전방·2선이 그 라인 끝자락에 붙어 대기하게 바꿨다. ② **30경기 A/B(같은 시드 8100~, `scripts/v202_sim.py`, 판정·연출 난수 고정, v201 ↔ v202)**: 팀당 **28m 진입 3.53 → 5.60(1.59배)** · **박스 진입 0.97 → 1.37(1.41배)** · 박스 슛 1.27 → **1.60** · 크로스 0.77 → **1.37** · 28m 안 패스 성공 2.47 → **4.03** · 슛 구역(박스 18.9m 안) 비중 8% → **23%** · **득점 구역: 박스+박스앞(25m 안) 40.5% → 84.4%**, **중거리(25m+) 59.5% → 15.6%** · 득점 2.97 → **2.30**(목표 2.2~3.2 안) · 콘솔 0. ③ **슛 물량은 목표 미달 — 팀당 6.48 → 3.78**: v201 의 6.48 은 **30m 밖 슛이 경기당 9.23회(전체의 67%)** 였던 것에서 나온 숫자다(가뭄 하한이 사거리를 50m까지 늘렸다). 그 장거리 남발을 잘라내자 남는 '28m 안 결정'이 경기당 7.7회(전체 131.5회)뿐이라 슛이 3.78 로 내려앉았다 — v195·v197·v200 이 모두 부딪힌 '중원→최종 3분의 1 진입' 벽 그대로다(사거리·구역 배율·템포를 2~5배로 올려도 3.6~4.5 에서 평평, 12경기씩 실측). 다음 버전(v203)은 **최종 3분의 1 체류 시간**을 늘리는 쪽(빌드업 템포·박스 앞 2선 가담·GK 배급)으로 가야 한다. ④ **버그 4건**: ⑴ `leagueRoundIncomeEst` 가 시설 보너스·2부 ×0.92·팬 입장료·프레스티지·비서 서브를 빼고 계산해 주급 비율을 과장했다 → 실제 지급식(`matchBaseOf + facValue('shop') + DIV_TV + v42IncomeCalc`)의 승·무·패 × 홈·원정 6가지를 평균. **실경기 검산: 실제 입금 1,913 vs 추정 1,860(2.8%)**. ⑵ 2부 승격 금카드를 받지 않으면 결산마다 같은 선수가 다시 떴다 → `S.goldGiftSeason` 으로 지급 시즌을 박고, 새 시즌 시작에 `goldGiftRollover()` 가 1군 자리가 있으면 자동 영입·없으면 '이월' 표시(결산 카드 재노출 0). ⑶ 계약 만료 오퍼가 결산 시트에 가려 수 시즌 방치됐다 → 결산 화면에 **[감독 계약 만료] 카드**(`lgContractAskHTML`), 어떤 모달이든 닫히면 `lgOfferEnsureNow()` 가 시즌 1회 자동으로 오퍼 시트를 열고, 재시도 3→6회. ⑷ 1부 1위가 `'잔류'` 로 기록되던 것을 **`'우승'`** 으로(결산·커리어·연대기·로비 색 모두). ⑤ 검증 `scripts/v202_check.py` **A~G 45 PASS / 0 FAIL**(844×390 실클릭 · 리그 1라운드 실경로 완주 1:0 · 슈팅 2:5 · 실제 입금 1,860 = 추정 1,860 · 콘솔 0 · 404 0) · 스크린샷 `/workspace/downloads/v202-live/`. ⑥ 배포 — 본체 커밋 **`be32d1a2`**(v201 docs `f66fdbee` 위) → docs `b01f816f` → Pages **`built`**. 라이브(`scripts/v202_live.py`) **9 PASS / 0 FAIL**: DS.VER v202/b=233 · V202 기본값(blockK 80·pivot 0.40·rangeCap 33) · 라이브 실경기 3:1(슈팅 5:2) · 콘솔 0·404 0 · md5 5파일 라이브=로컬(`index.html` 3d833156 · `sw.js` a1c615d4 · `manifest` df97a97f · `js/game.js` c1c74ea0 · `js/match.js` a9c48f98).
> **[v201]** 기준 **v201 (`?v=201&b=232`)** — **🪑 마이팀 벤치 카드 재배치(폭 56px·이름 잘림 0·컨디션 바/숫자를 사진 위로) + 🏷 로비 `현재 2위` 줄 잘림 0 + 🔄 로비 회복→자동 로테이션→광고 회복 세로 정돈 + ⚖ 2부 난이도·회복·경제 밸런스 3건** (2026-12-17)
> **바뀐 파일** — `css/v201.css`·`js/i18n/v201-tags.js`(신규) · `js/game.js`(벤치 카드 `.pcstam`/`.pc-cv` · 로비 `.lb-cta.v201cta` 그리드(킥오프|회복 → 일정·순위·전술덱|자동 로테이션 → 휴식|광고 회복 → 라커룸·은퇴·편지) · `adCondGain()` · `REST_GAIN 8→5` · `AI_WIN[2]`·`AI_D2_TIER`·`aiDiv2Rank()`·`aiWindowClamp(rank)`·`aiWantOf` 2부 상위 +5/+2.5 · 2부 리그 수당 ×0.92 · `DIV_TV[2] 240→215` · 2부 시즌 상금 6,600/800 · `DIV2_RUNNER 1,000` · `DS.game.v201` QA 훅) · `js/data.js`(`DS.V106.adCondGain: 7`) · `js/iap.js`(컨디션 광고 `perDay 3→2` · `amount 7`) · `index.html`(쿼리 338곳 `?v=201&b=232` · css·사전 2줄) · `sw.js`(CACHE `dot-soccer-v201-20261217-1` · 프리캐시 2줄) · `manifest.webmanifest` · `scripts/v201_check.py`·`v201_season.py`·`v201_mkstate.py`·`v201_d2cal*.py`·`v201_live.py`·`v201_push.py` · `HANDOFF.md`. **세이브 필드 추가 없음**.
> **주의·검증** — ① 벤치: 카드 45→**56px**, 인원 장부는 카드 줄 위 캡션으로 올려 폭을 내줬고, 컨디션 **바(사진 아래 모서리)+숫자(사진 오른쪽 아래)** 로 이름과 완전히 분리(이름 잘림 0 · 이름/바/포지션 겹침 **0px** · 8장이면 가로 스크롤). ② 로비 `현재 2위 · 이기면 최대 1위` 줄높이 1.35·min-height 18px → 가로·세로 잘림 **0px**. ③ CTA를 2열 그리드로: 오른쪽 열 = **회복 +5 → 자동 로테이션 → 광고 회복 +7** (x 동일 317 · 겹침 **0px** · CTA 바닥 340 ≤ 카드 345). ④ 밸런스: 2부 상위 2팀 want 71→**76(표시 84)**, 3~7위 **73.5(표시 81.5)**, 하위권 창 그대로(70.5~79) — 하위까지 올리면 리그가 평평해져 1위 승점이 오히려 내려간다. 무료 휴식 **+8→+5**, 광고 회복 **+10×3 → +7×2**(`DS.V106.adCondGain`), 드링크(600원 +10)와 비서 회복(+1~2)이 실제로 체감. 경제는 2부만: 리그 수당 ×0.92 · 중계권 215 · 시즌 상금 6,600/800 · 준우승 1,000. ⑤ 38R 실엔진 시즌 A/B(같은 세이브·같은 정책 · `scripts/v201_season.py`, 관리자 스킵 실경기 38판): **2위 승점 62 → 72** · 우리 67 → 73(단일 시즌 표본) · 시즌 말 금화 **7,411 → 316** · 평균 컨디션 66 → 51 · 파산(금화 0) 구간은 있었지만 진행 정지 0. ⑥ 리그 모델 400시즌(`scripts/v201_d2cal3.py`): AI 1위 68.2 → **71.8~72.8**, AI 2위 64.0 → **67.2~68.2** — **'2~3팀 78~84점'까지는 못 올렸다**. AI-vs-AI 골 모델(`simGoalsPaced` 지수 1.9)이 평평해 상위 AI가 2.1점/경기를 못 넘는다(별도 버전 과제). ⑦ 검증 `scripts/v201_check.py` **A~F 49 PASS / 0 FAIL**(844×390 실클릭 · 실경기 완주 · 콘솔 0 · 404 0) · 스크린샷 `/workspace/downloads/v201-live/`. ⑧ 배포 — 커밋 **`51685386`**(v200 docs `6a69f2a6` 위) → Pages **`built`**. 라이브(`scripts/v201_live.py`) **18 PASS / 0 FAIL**: DS.VER v201/b=232 · 회복 +5 · 광고 +7×2 · 2부 상위 AI 표시 84 · 벤치 카드 56px·이름 잘림 0·겹침 0px · 로비 순위 줄 잘림 0 · CTA 세로 순서·정렬·카드 안 · 광고 시트 2회/+7 · 콘솔 0·404 0 · md5 6파일 라이브=로컬(`index.html` 21b8bb97 · `sw.js` 6a6f54e6 · `manifest` b26f38fe · `js/game.js` 043edb19 · `css/v201.css` a32be1f1 · `js/i18n/v201-tags.js` c95866d9).

> **[v200]** 기준 **v200 (`?v=200&b=231`)** — **⚽ 경기력 5차: 중원 돌파(라인 브레이크 스루패스·2선 침투·박스 조기 침투) + 중거리 슛 과다 억제(아크·박스 밖 슛 xG·확률 ↓, 박스·컷백·크로스 가중 ↑) + 🧤 SUPER SAVE 컷인 모순 수정(클린 세이브·코너 아웃 확인 뒤에만) + ⏱ 컷인 표시 0.70초·컷인 중 시계 정지** (2026-12-17)
> **바뀐 파일** — `js/match.js`(`V200`/`blankV200`/`v200Dec`/`v200SaveCutin`/`wcutPause` · `decide()` 중원 전진 가중·라인 브레이크 스루패스·아크 중거리 배율↓·박스 밖 19m+ xG 0.6·구역별 슛 배율(박스 2.1·박스앞 2.0)·박스 앞 슛 하한 · `passBall` 전진/스루/스위치/컷백/크로스 배율 · `attackTarget` fwGap·2선 침투 런 · `shoot()` farXgK·goalZ · `updateStage`/`v143TargetPass`/`v183BoxAt` 조기 박스 침투 · `save`/`v49Parry`/`resolveShot`/`goal` 세이브 컷인 게이트 · `playCutin`/`legendCutin`/`subCutin`/`webtoonCutin` 표시 0.70초 · `M.qaV200`/`M.v200`) · `index.html`(쿼리 336곳 `?v=200&b=231`) · `sw.js`(CACHE `dot-soccer-v200-20261217-1`) · `manifest.webmanifest` · `scripts/v200_sim.py`·`v200_probe.py`·`v200_check.py`·`v200_push.py` · `HANDOFF.md`. **세이브 필드 추가 없음**.
> **주의·검증** — ① 같은 시드 30경기 A/B(`scripts/v200_sim.py`): 팀당 슛 6.42→**6.50**(0슛 0, 박스 슛/경기 1.27→**1.37**, 박스+박스앞 슛 4.40/경기), 양 팀 총 득점 2.63→**2.90**(2.2~3.2 안) · xG 3.46→3.26 · 28m 진입 3.23→3.33 · 28m 진입 패스 6.13/경기(성공 2.70) · 스루패스 16.7/경기. **팀당 7.5~9.5슛 목표는 미달**(v195·v197과 같은 '28m 진입 횟수' 병목 — 결정 배율·템포·패스 성공률을 올려도 6.0~6.9에서 평평, 30경기 실측). ② 중거리 억제: `arcShotK` 0.6·`arcCutK` 0.5·`farXgK` 0.6(19m 밖 xG)·`xgK` 1.3 · 득점 구역(양 팀/경기) 박스 0.73 · 박스앞 0.70 · 중거리 1.30. ③ SUPER SAVE 컷인은 쳐내기(parry) 라이브 리바운드·세트피스 후속 세컨볼(v200SaveHold)에서는 뜨지 않고, 클린 세이브·코너/골킥 아웃 확인 뒤(`v200SaveCutin`)에만 표시. 골 순간 기존 웹툰 컷인은 자동으로 내린다. ④ 컷인 표시: 전술 일러·레전드·교체 `cutinHold` 0.70초(구 1.7/1.05/1.25), 웹툰 컷인 700ms(구 1000ms), SUPER SAVE 컷인 동안 `wcutPause`로 시뮬·시계 정지(실측 0.42초 시점 Δclock 0.00, 0.87초 시점 사라짐·재개). ⑤ 검증 `scripts/v200_check.py` **A~D 25 PASS / 0 FAIL**(844×390 실클릭 실경기 완주 1:0 · 슈팅 11:6 · xG 3.9:0.6 · 콘솔 0 · 404 0) · 스크린샷 `/workspace/downloads/v200-live/`. ⑥ 배포 — 커밋 `7f8d0ee7`(v199 docs `cfa437fe` 위) → Pages `built`. 라이브(`scripts/v200_live.py`) **8 PASS / 0 FAIL**: DS.VER v200/b=231 · V200 기본값 · 실경기 완주 1:0(슈팅 8, xG 2.9:0.9) · 콘솔 0·404 0 · md5 4파일 라이브=로컬(`index.html` ab745071 · `sw.js` 462b0d95 · `manifest.webmanifest` 56444ed6 · `js/match.js` a0c02a5a). ※ 1차 라이브에서 `js/i18n/v151-pt.js` 503 1건은 CDN 순간 오류(직접 요청 200 · md5 일치)로 재실행 0건.

> **[v199]** 기준 **v199 (`?v=199&b=230`)** — **🇰🇷 한국어 잘림 5곳 완전 해소(로비 해금·비서 배너 · 마이팀 `.mgr-sub` · 경기 하단 콜아웃 · 카드 메타) + 🎯 콜아웃 `지시 ›` 원터치 칩 + 🎉 2R/3R 해금 배너 비서 1컷 흡수 + 🕹 지시 드로어 오터치 방지·적용 토스트(7개 언어)** (2026-12-17)
> **바뀐 파일** — `css/v199.css`·`js/i18n/v199-tags.js`(신규) · `js/game.js`(`onboardBannerHTML` → 빈 문자열(1컷 흡수) · `m-matchup` 콜아웃에 `.mu-go` `지시 ›` 버튼 · `act='touchdrawer'` 오터치 토스트 · `act='touch'` 적용 토스트 · `DS.game.v199` QA 훅) · `index.html`(쿼리 336곳 `?v=199&b=230` · css·사전 2줄) · `sw.js`(CACHE `dot-soccer-v199-20261217-3` · 프리캐시 2줄) · `manifest.webmanifest` · `scripts/v199_check.py`(+`v199_probe*.py`) · `HANDOFF.md`. **세이브 필드 추가 없음**.
> **주의·검증** — ① 잘림 5곳은 **가로(scrollWidth−clientWidth)와 세로클램프(scrollHeight−clientHeight) 둘 다 0px** 실측: ⑴ 2R/3R 해금 배너는 로비에서 **없앴다**(`onboardBannerHTML` 빈 문자열) — 같은 순간 뜨는 비서 1컷이 안내를 맡고, 실경기에서 결과서를 닫으면 `🎉 2R 해금 …` 1컷이 뜨는 것을 확인(C6). ⑵ 비서 배너 `.sb-tx` 63~108px 잘림 → 2줄 허용(9.5px·line-clamp 2·배너 30px 유지, 두 줄 21px) `clipW 0 · clipH 0`, 66자 긴 보고도 0. ⑶ `.mgr-sub` 19~46px 잘림(시너지 ON 소실) → 2줄 허용, `시너지 ON` 온전(ko/en) · 줄 수 2 · 카드 85→95px(.sq-right 스크롤 안). ⑷ 콜아웃 `.m-matchup` 54px 잘림(nowrap·234px) → 폭 `min(88%,470px)`·2줄, 제보 원문 `장규민이 반대편 폭에서… 압박을 통째로 벗겨냈습니다` 32자+ **0px**. ⑸ 카드 메타(`전술 카드 덱` `3장 편성 · 보유 3/27 · 손패 3장 · 3회`) 16px 잘림 → `max-width 55%→64%` + 2줄, 0px. ② 아이디어 3건: 콜아웃 오른쪽 `지시 ›` 칩(37×17px·pointer-events auto·본문은 통과) 탭 → 드로어 열림 + `지시는 바로 적용됩니다 · 실수로 열었다면 ✕ 로 닫으세요` 토스트 / 지시 변경 → `✔ 지시 적용 — 다음 플레이부터 바로 반영됩니다` / 닫으면 `지시를 닫았습니다`(6개 언어 사전 추가, 한글 0). ③ 검증 `scripts/v199_check.py` **A~I 62 PASS / 0 FAIL**(A15·B4·C10·D4·E6·F3·G11·H4·I5) · 실경기 844×390 완주 4:2(슛 8:6) · 경기 화면 잘린 텍스트 전수 0 · 콘솔 0 · 404 0 · 스크린샷 `/workspace/downloads/v199-live/`. ④ 배포 — 본체 커밋 **`1827597c`**(v198 `368c6009` 위) → 좁은 화면 보정 `8e9ca7f8` → Pages **`built`**. 라이브(`scripts/v199_live.py`) **13 PASS / 0 FAIL**: DS.VER v199 · v199 css·사전 · 해금 배너 0 · 비서 배너 잘림 0 · `.mgr-sub` 잘림 0·시너지 ON · 카드 메타 잘림 0 · 콜아웃 `압박을 통째로 벗겨냈습니다` 0px + `지시 ›` 칩 탭 → drawer·오터치 토스트 · 지시 적용 토스트 · 콘솔 0·404 0 · md5 라이브=로컬(`index.html` 8649bee4 · `sw.js` 7005350e · `js/game.js` 73a1a17e · `css/v199.css` 29c4f6a3 · `js/i18n/v199-tags.js` 8feb1cd3). ⑤ 추가 검증 — 영어 라이브 실경기(`scripts/v199_live_en.py`) **5 PASS**: 콜아웃 `The back of the opposition line is open…` 잘림 0 · 칩 `Orders ›` · 토스트 `Orders apply instantly…` / `✔ Order applied…`. 세로 390×844(`scripts/v199_portrait.py`) **7 PASS**: 이 게임은 가로 전용(회전 안내가 덮는다)이고 숨은 레이아웃에도 세로넘침 0 — 아주 좁은 화면(가로 560px 미만)은 비서 배너를 한 줄 말줄임으로 되돌린다.
> **[v198]** 기준 **v198 (`?v=198&b=229`)** — **🔁 로테이션 정합성(1군 18===18 · 주급 변동 0) + 🧠 상대 정보 단일 출처(포메이션·에이스) + ⚖ P2 4건(추천서 컨디션 역전 금지 · S매치 표기=지급 · 지친 기준 45 하나 · MOM EXP ≥ 벤치)** (2026-12-17)
> **바뀐 파일** — `js/game.js`(`TIRED_AT` 단일 기준 · `squadSnap/squadVerify/squadRestore/squadAudit` · `rotateLineup`·`v196AutoRotate` 가드 · `advBestBench` wet 규칙 · `matchBaseOf`/`SMATCH_K 2.2`/`SMATCH_WIN_FLOOR 1020` · `MOM_EXP_K 1.3`+벤치 하한 · 상대 포메이션/전술 스타일 라벨 · `DS.game.v198` QA 훅) · `css/v198.css`·`js/i18n/v198-tags.js`(신규) · `index.html`(쿼리 334곳 `?v=198&b=229` · css·사전 2줄) · `sw.js`(CACHE `dot-soccer-v198-20261217-2`) · `manifest.webmanifest` · `scripts/v198_check.py` · `HANDOFF.md`. **세이브 필드 추가 없음**.
> **주의·검증** — ① QA 제보 '로테이션 18→19·주급 +50'은 v197 코드에서 18·17·19(특별 포함)·유령 벤치 세이브로 재현되지 않았다(로테이션은 교체만). 대신 **어떤 경로로도 늘지 않는다**를 못 박았다 — 로테이션 직전 스냅샷과 비교해 선수단 id·선발 수·선발+벤치 구성원이 달라지면 직전 상태로 되돌리고(`squadVerify`), 부팅 때 중복·유령 id만 정리(`squadAudit`, 선수 생성·삭제 0). 실측: 원클릭·자동·함수 8회 반복 모두 18→18 · 주급 1,000→1,000 · 가드 발동 0. ② 상대 정보: 로비 VS가 **스타일 이름('가변 3-2-4-1')** 을 포메이션처럼 보여 주고 스카우트 카드/상세는 '3-2-4-1D'를 써 '카드마다 포메이션이 다르다'로 읽혔다 → 이제 네 화면 모두 `prepH.formation` 하나만 쓰고 스타일은 `전술 스타일 …` 로 라벨, 에이스는 `prepH.scout.danger[0]` 하나(새로고침 3회 동일 67). 내 팀 컨디션 툴팁은 `내 팀 컨디션 …` 로 바꿔 상대 카드에 붙지 않는다(상대 카드 내 문구 0건). ③ 추천서: 벤치 컨디션이 **나가는 선수보다 낮으면** 추천하지 않는다(QA 55→46 재현: 후보 6명 전부 제외·사유 문구 표시). ④ 지친 기준은 `TIRED_AT = DS.V106.tiredAt(45)` 하나 — 로비 경고·자동 로테이션·벤치 로테이션·추천서 하한·결과서 지친 목록이 모두 45. ⑤ S매치: 표기 702는 낡은 식이었고 실제 지급은 (580+득점×60+득실차×40)×1.35×0.58 이었다 → `matchBaseOf` 한 곳에서 표기·지급을 같이 내고, 배율 2.2·승리 하한 1,020원으로 적자 구조를 없앴다(카드 표기 1,030 · S4 1,551 · 실측 S1 지급 1,158 = 내역 합계 1,158). ⑥ MOM: 보너스가 아예 없어 나이 배율 큰 MOM이 벤치 유망주보다 적게 받았다 → +30% + **벤치 최대치 하한**(실측 220 vs 63). ⑦ 검증 `scripts/v198_check.py` **A~H 82 PASS / 0 FAIL**(A15·B5·C16·D16·E7·F10·H13) · 콘솔 0 · 404 0 · 스크린샷 `/workspace/downloads/v198-live/`. ⑧ 배포 — 본체 커밋 **`655ba160`**(v197 `63602c48` 위) → Pages **`built`**. 라이브(`scripts/v198_live.py`) **19 PASS / 0 FAIL**: DS.VER v198 · v198 css·사전 · 지친 45 · 원클릭/자동 로테이션 18===18·주급 1,000→1,000·가드 0 · 로비 VS/카드/상세 포메이션 3-2-4-1D 일치·에이스 67(새로고침 동일)·상대 카드 내 컨디션 문구 0 · S매치 표기 1,030/1,551 ≥ 이용권 800 · md5 5개 파일 라이브=로컬. ※ 라이브 90분 실경기 자동 완주는 헤드리스에서 후반 중 프레임이 멈춰 끝까지 못 돌았다(같은 시나리오가 로컬 844×390 에서는 완주 — E·F·G 는 로컬 실측).
> **[v197]** 기준 **v197 (`?v=197&b=228`)** — **⚽ 경기력 4차(박스 진입 확대 · 크로스 존 활성화: 팀당 슛 5.90 → 6.17 · 크로스 0.57 → 1.07 · 득점 2.40 → 2.50) + 🧩 마이팀 감독카드 영문 잘림·오역 마감** (2026-12-17)
> **바뀐 파일** — `js/match.js`(`V197`/`blankV197`/`v197Zone`/`v197Tick`/`v197PassK`/`M.v197`/`M.qaV197`/`M.qaSetFxSeed`·`M.qaFxSeed` · `decide()` 진입 계측·1:1 돌파 배율·페이스 인자 5종 · `passBall` 전진 가중/전환 감소/스루 시도 · `kickPass` v130 성공확률 배율 · `penetrate` 박스 침투 시도 · 크로스 게이트(측면 21·진행도 0.56·거리 44)·`v183CrossPrep`/`v183BoxAt` 박스 선진입 · `shoot()` 슛 선택·xG 배율 · `tryTackle` 공격지역 탈취 −12%) · `js/game.js`(감독 한 줄·전술 맞춤 토스트 T() 화) · `js/i18n/v197-tags.js`(신규) · `css/v197.css`(신규) · `index.html`(쿼리 330곳 `?v=197&b=228` · css·사전 2줄) · `sw.js`(CACHE `dot-soccer-v197-20261217-1`) · `manifest.webmanifest` · `scripts/v197_sim.py`·`v197_check.py`·`v197_ui_probe.py`·`v197_diag.py`·`v197_push.py`·`v197_live.py` · `HANDOFF.md`. **세이브 필드 추가 없음**.
> **주의·검증** — ① 감독카드: en `particular` 는 `js/i18n/v142c-en.js:2509` 의 `"상세"` 오역(es/vi/pt/zh-TW 동일) → `v197-tags.js` 로 `Details/Detalles/Detalhes/Chi tiết/詳細`. `Direc…` 는 폭 문제(카드 283px 중 버튼 123px → 이름 38px)라 `css/v197.css` 에서 **비한국어만** 버튼을 다음 줄로 내려 이름 98/98·한 줄 82/82(잘림 0) 로 만들었다(한국어 배치 그대로). ② 경기력 같은 시드 30경기 A/B(`scripts/v197_sim.py`, 판정·연출 난수까지 고정): 팀당 슛 5.90→**6.17**(7~11 밴드 23/60, 0슛 0) · 박스 슛 0.87→0.93 · 크로스 0.57→**1.07** · 컷백 0.13→0.10 · 득점 합계 2.40→**2.50** · 점유 47→48%. **목표(팀당 7.5~9.5)는 미달** — 원인 실측: 골문 28m 안 결정이 양 팀 합 4.6회/경기, 파이널 서드 진입 6.9회, 중원에서 공격권이 끊기는 횟수 10~12회. 슛 배율(shotK 5.0)·템포(tempoK 0.48)를 2~5배로 올린 실험도 6.3~6.7에서 평평 — 배율이 아니라 '중원→28m 진입' 자체가 병목이라 다음 버전 과제로 남긴다. ③ 실경기(로컬 844×390 실클릭, ko): 3:0 · 슈팅 11:2 · xG 4.5:0.4 · 결과서 `전술 → xG · 기본 전술 유지` 회귀 0 · 콘솔 0 · 404 0. ④ `scripts/v197_check.py` **A~F 74 PASS / 0 FAIL**(7개 언어 감독카드 잘림 0·오역 0 · 감독실 시트 실클릭 ko/en/es · 풀타임). 스크린샷 `/workspace/downloads/v197-live/`.

> **[v196]** 기준 **v196 (`?v=196&b=227`)** — **🎨 UI·다국어 마감 6건(교체창 압축·스크롤 유지/상시 스크롤바 · 영어 로마자 0 · 로비 순위 문구 · 해설 2줄+로그 · 창단 5줄·국가 시트 바깥 터치 차단 · ×4🔒 토스트·팀컬러 문구) + ⚡ 결과서 `전술→xG` 인과 블록 + 🔄 로비 자동 로테이션 토글(7개 언어)** (2026-12-16)
> **바뀐 파일** — `css/v196.css`·`js/i18n/v196-tags.js`(신규) · `js/game.js`(`v196SubScrollGet/Set`·교체창 `현재 {m}분`/`스코어 {s}`/`T('체')`·`T('컨')` 분리·`v196AutoRotate`/`autoRotChipHTML`/`act='autorot'`·킥오프 직전 자동 교체·엔진 start 콜백에서 교체 인원 토스트·`v196XgBlockHTML`·`reportHTML` 삽입·`rankIfWinHTML` '현재 N위 · 이기면 최대 M위'·`secStagePaint(closeable)`·국가 시트 스크림 `data-act` 제거·경기 중 ×4 → 토스트·`condBarHTML`/`synHTML`/`coachOneLine` T() 화·`openCommLog`·`S.autoRotate` 기본 OFF·`DS.game` 유지) · `js/match.js`(`V196`/`v196Reset`/`v196Mark`/`v196XgSample`/`v196XgAt`/`v196Summary`/`v196CommPush`/`M.v196`/`M.commLog`/`M.qaV196` · `playCard`/`setTouch`/`setTactics`/`teamTalk`/`applySecReport` 개입 표본 · `res.v196`) · `index.html`(쿼리 330곳 `?v=196&b=227` · css·사전 2줄) · `sw.js`(CACHE `dot-soccer-v196-20261216-2` · 프리캐시 2줄) · `manifest.webmanifest` · `scripts/v196_check.py`·`v196_probe.py`·`v196_probe2.py`·`v196_probe3.py`·`v196_push.py`·`v196_live.py` · `HANDOFF.md`. **세이브 필드 추가 1개**(`S.autoRotate` 기본 false — 옛 세이브는 load 에서 false 보정, 진행 그대로).
> **주의·검증** — ① 교체창: 행 26→21px·목록 104→`calc(100vh-205px)`(390에서 185) → **선발 11명 전원이 한눈에**(전 4행 8명), 스크롤 자리 10px 상시, 선택·확정 뒤 `scrollTop` 유지(강제 축소 목록에서 40→40) — 문구는 `현재 {m}분 · 스코어 {s} · 체/컨` 키로 분리해 7개 언어 번역. ② 로마자 0: en/ja/zh-TW/vi/es/pt 실경기에서 교체창·로비·결과서 토큰(`Hyun Jae`·`Bun`·`Che`·`Keon`·`Michuljeon`·`Tokeu`·`Hoebok`·`Cheryeok`·`Seukoeo`·`Naengjeong`) **0건·한글 0건**(`scripts/v196_check.py D`). ③ 해설: 티커 24→34px·2줄 클램프로 en 133자·ja 96자 잘림 **0건**, 해설 바/[로그] → 최근 60줄 시트(29줄 표시 확인). ④ 창단: 명단 확인 5행 마지막 행과 하단 버튼 간격 **+9px**(전 −25px 가림), 국가 시트는 스크림 `data-act` 제거로 바깥 터치해도 유지(실클릭). ⑤ 결과서 `전술 → xG`: 카드·팀 토크·터치라인 지시·전술 변경·비서 제보를 개입으로 표본화, 기준선(개입 전 페이스, 4분 미만이면 경기 평균) 대비 **12분 창** 기여 xG — 개입 없으면 `기본 전술 유지`, 킥오프 전 개입뿐이면 '전후 비교 기준 없음'으로 정직하게 적는다(±0.00 표기 안 함). 실측: 지시 1회 → `+0.52`(개입 전 0.023 xG/분 vs 12분 창, 경기 xG 1.50). ⑥ 자동 로테이션: 컨디션 24·28 선발 2명 → 킥오프 시 2명 교체·토스트·포지션 붕괴 0·컨디션 35 이하 선발 0·새로고침 유지. ⑦ `scripts/v196_check.py` **로컬 A~K 77 PASS / 0 FAIL**(A13·B5·C9·D12(6개 언어 × 2항목)·E4·F6·G5·H6·I6·J8·K3) · `scripts/v196_live.py` **라이브 24 PASS / 0 FAIL**(L1 4·L2 1·L3 4·L4 4·L5 6·L6 4·MD5 1) · 콘솔 0 · 404 0 · 스크린샷 `/workspace/downloads/v196-live/`. 라이브 실측: 교체창 행 21px·11명 전원·스크롤 자리 10px·선택 후 스크롤 유지(40→40), 자동 로테이션 컨디션 25 선발 → 6명 교체·토스트·포지션 붕괴 0, 결과서 `전술 → xG · 지시 1회 → +0.80`(개입 전 0.017 xG/분 vs 12분 창). ⑧ 남은 한계: 마이팀 우측 **감독 카드**(`Direc…`, `No additional stat buffs · Ta`)와 `Manager room · particular ›` 오역은 이번 범위 밖(팀컬러 문구는 해소).

> **[v195]** 기준 **v195 (`?v=195&b=226`)** — **⚽ 경기력 3차 + 로비 스카우트 추천 전술 원클릭: 박스 채우기(니어·스팟·파포스트 3명 + 늦은 주자) · 얼리 크로스 · 슛 물량(팀당 2.72 → 6.05) · 득점 밸런스(합계 1.60 → 2.83골) · 스카우트 카드 [전술 적용] 원클릭(7개 언어)** (2026-12-16)
> **바뀐 파일** — `js/match.js`(`V195`/`blankV195`/`v195BoxCfg`/`v195DM1·2`/`v195CrossTarget`·`crossZoneOf` 폭 · `v183BoxAt`/`v183CrossPrep`/`v183LatePass` 박스 인원·늦은 주자 · `decide()` 얼리 크로스 분기·치고 들어가기 penK/penNear·슛 사거리·중거리 선택 배율·박스 앞 드라이브 · `passBall` 전진 가중/후진 감점/측면 가중/스루 배율 · `kickPass` 패스 오차 배율 · `actionTimer` 템포 · `shoot()` 온타깃·골 확률 · `M.v195`/`M.qaV195`) · `js/game.js`(`v195Rec`/`v195TacSame`/`v195TacLabel`/`v195TacChipHTML`·`act='v195tac'` 원클릭 적용) · `css/v195.css`·`js/i18n/v195-tags.js`(신규) · `index.html`(쿼리 326곳 `?v=195&b=226`) · `sw.js`(CACHE `dot-soccer-v195-20261216-1`) · `manifest.webmanifest` · `scripts/v195_sim.py`·`v195_probe.py`·`v195_check.py`·`v195_shots.py`·`v195_push.py` · `HANDOFF.md`. **세이브 필드 추가 없음**(옛 세이브 그대로 호환).
> **주의·검증** — ① 같은 시드 30경기 A/B(`scripts/v195_sim.py`): 슛/팀 2.72 → **6.05**(0슛 경기 3 → **0**, 팀당 7~11슛 26/60, 최소 1·최대 12), 득점 합계 1.60 → **2.83골**(팀당 1.42, 목표 2.2~3.2 안), 박스 슛 0.97 → 1.40, 크로스 0.07 → 0.47, 최대 무슛 구간 47.0 → 17.3분, 점유 49.1 → 50.4, 승/무/패 10/12/8 → 13/6/11, 콘솔 0. ② **슛을 삼키던 주범은 '치고 들어가기'**였다 — `penK` 0.78→0.12(박스 앞 18.6~24m는 `penNear` 0.5로 유지)로 18.6~28m 슛 결정이 살아나 슛이 2배가 됐다. 템포(0.72)·사거리(+8)는 보조. ③ **한계(솔직히)**: 팀당 7~11슛 목표에 평균 6.05로 **아직 미달**(밴드 안 43%). 골문 28m 안 결정 수가 경기당 9~17회뿐이라 슛 배율만 올려선 6.0~6.3에서 평평해진다(0.70·0.52 템포 실험 모두 3.3~3.6). 다음 단계는 '박스 진입 자체'(dec_box 3.1)를 늘리는 별도 버전이 필요. ④ 결과서 xG 는 골보다 15~20% 높게 찍힌다(막힌 슛·포스트 포함 — v194도 +6%). ⑤ 로비 [전술 적용]은 상성 스크립트 1순위 값(성향·라인·압박·루트)을 마이팀 5단계 값으로 그대로 넣고, 같은 값이면 `✓ 적용됨` + '이미 적용' 안내. 감독 대형 안전장치(`ensureMgrFormation`)를 먼저 돌려 적용 결과와 칩 표시가 어긋나지 않게 했다. ⑥ 7개 언어 잘림 0(칩 34~46px)·한글 0·화면 넘침 0. ⑦ 검증: `scripts/v195_check.py` 로컬 **28 PASS / 0 FAIL**, `scripts/v195_live.py` 라이브(hojin8811-dev.github.io) **26 PASS / 0 FAIL** — 라이브 실경기 2경기(3:1 슈팅 8:5 xG 2.3:0.7 · 0:3 슈팅 5:9 xG 1.9:3.1) 모두 콘솔 0·404 0, Pages `built` a45efe0a, 주요 6개 파일 md5 원격 일치.

> **[v194]** 기준 **v194 (`?v=194&b=225`)** — **⚙ QA 마감 패스: 하프타임 추천 벤치 컨디션 35 이하 하드 제외(+빈 추천 안내) · 상대 스카우트 에이스 새로고침 고정(구단·시즌·라운드 시드) · 결과서 수입 내역 = 실제 입금액(×0.58 배분)·MP 실제 적립 · 교체창 '필드+벤치+교체 아웃 = 1군' · 844×390 잘림 3건(점검 시트 하단 버튼·로비 상단 배지·마이팀 팀 컨디션 카드) · 결과서 득점·경고 팀 태그 · ×4 잠금 안내 유저 문구 · 창단식 중 주간 정산 차단 · 금카드 첫 진입 [영입 확정] 활성 · 슛 가뭄 완화(V194)** (2026-12-16)
> **바뀐 파일** — `js/game.js`(`v194Seeded`/`v194AwaySeed`/`v194SquadName`/`buildAwaySquadRaw`·`ADV.benchCondMin`/`advBestBench(meta)`/`advRows` lowCond·`squadLedger` 특별=선발 포함·교체창 `st.usedN` 합계·`finishMatch` `incReal`(비율 배분)·`v42After` mpAsked/mpCap·`towerClear` 실제 MP·`reportHTML` `rs-side` 팀 태그·`wkSettleMaybe` 창단식 가드·`speedLockSheet` 유저 문구·`DS.game.v194`) · `js/match.js`(`V194`/`blankV194`/`v194DroughtMin`/`v194PossShare`/`v194DroughtPenK`·`countShot` 가뭄 타이머·`decide()` 가뭄 슛 하한·가뭄 푸시·사거리 확장·`subState.usedN`·`M.v194`/`M.qaV194`) · `js/data.js`(`scoutReport` 위험 선수 동점 정렬 고정) · `js/v135.js`(첫 진입 기본 후보 선택) · `css/v194.css`·`js/i18n/v194-tags.js`(신규) · `index.html`(쿼리 326곳 `?v=194&b=225`) · `sw.js`(CACHE `dot-soccer-v194-20261216-1`) · `manifest.webmanifest` · `scripts/v194_check.py`·`v194_shots.py` · `HANDOFF.md`. **세이브 필드 추가 없음**(옛 세이브 그대로 호환).
> **주의·검증** — ① 원정 스쿼드를 `(구단 id·시즌·라운드·포메이션)` 해시 시드로 고정: 예전엔 `Math.random` 으로 매번 새 11명을 만들어 새로고침마다 에이스가 바뀌었다(박태양→안예준→권지후). 이름은 `randName` 대신 해시 이름(`aiPosName`)을 넘겨 '이미 쓴 이름' 집합 때문에 난수 흐름이 밀리는 경로까지 막았다. 새로고침 3회 실측 에이스 동일. ② 결과서 수입 내역은 `reward` 를 항목 비율로 나눠 **합계 = 실제 입금액**(예: 1,764원 · ×0.58 반영), MP 는 요청/실제 적립을 함께 남겨 상한에 걸리면 `MP 0 (시즌 상한 8) · 8 → 0` 처럼 모순 없이 적는다. ③ 하프타임 추천은 컨디션 35 이하 벤치를 **어떤 이유로도** 넣지 않고, 그래서 빈 추천이면 이유를 문장으로 보여 준다. ④ 교체창 인원은 `필드 11 + 교체 가능 6 + 교체 아웃 1 = 18명` 처럼 교체 아웃까지 더해 1군과 맞춘다. ⑤ 슛 가뭄 완화(`V194`)는 슛이 6/11분 이상 없을 때 ① 중원 전진 푸시 ② 최종 3분의 1 슛 선택 하한 0.45/0.65(박스 0.90) ③ 슛 사거리 +3/+6 을 얹는다. **같은 시드 24경기 A/B 실측(`scripts/v194_shots.py`)**: 슛/팀 2.65→2.88(홈 2.50→3.17) · 득점/경기 1.54→2.04 · 승/무/패(홈) 9/9/6→10/7/7 · 점유 50.0→49.6% · 오류 0. 슛은 늘었지만 QA 목표(8~12)에는 아직 못 미친다 — 원인은 실측으로 확인: 경기당 의사결정 165회 중 슈팅권(박스·근거리) 결정이 5~10회뿐이라, 더 늘리려면 박스 채우기(크로스·침투 빈도)를 다루는 별도 버전이 필요하다. `scripts/v194_check.py` **A~J 56 PASS / 0 FAIL**(844×390 실클릭 · 콘솔 0 · 404 0 · 스크린샷 `/workspace/downloads/v194-live/`).

> **[v193]** 기준 **v193 (`?v=193&b=224`)** — **🔢 수치 정합성 패스: 1군 인원 장부(단일 출처 · 결과서 '뛴 N + 벤치 M · 합계 K') · 컨디션 id 단일 출처 + 저컨디션 선발 경고·원클릭 최적 로테이션 · 추천서 3→5행(마친 교체 접힌 띠) · 조직력/MP 단일 출처(teamStats) · 결과서 MP는 실제 적립량** (2026-12-16)
> **바뀐 파일** — `js/game.js`(`squadLedger`·`squadCountText`·`benchPlayers` 스쿼드 상한·`played/rested` id 중복 제거·`condOfId`·`v186LiveConds` id 필터·`advDoneStripHTML`/`advRows` 아웃 제외·`LOW_XI`/`lowXIList`/`lowXiAlt`/`lowXiCtaHTML`/`openLowXiModal`/`rotateLineup(at)`·`teamStats`/`mpChipHTML`·`addMp` 실제 적립·`DS.game.v193`) · `js/match.js`(initRatings/subState/adviceState id 중복 제거 · substitute 평점 중복 방지) · `css/v193.css`·`js/i18n/v193-tags.js`(신규) · `index.html`(쿼리 322곳 `?v=193&b=224`) · `sw.js`(CACHE `dot-soccer-v193-20261216-2`) · `manifest.webmanifest` · `scripts/v193_check.py`·`v193_live.py`·`v193_push.py`·`v193_econ.py` · `HANDOFF.md`. **세이브 필드 추가 없음**(옛 세이브 그대로 호환).
> **주의·검증** — 예전 '19명'은 특별 자리(오픈 선물)를 화면마다 다르게 센 탓: 이제 마이팀 `선발 11 · 벤치 7/7 · 특별 1 · 1군 19명 · 일반 18 + 특별 1`, 결과서 `뛴 11 + 벤치 8 · 합계 19명`으로 같은 숫자를 말한다. 저컨디션(≤35) 안내는 빠른 진행·관리자 스킵에서 뜨지 않고 킥오프를 막지 않는다. `scripts/v193_check.py` **A~I 59 PASS / 0 FAIL**(844×390 실클릭 · 콘솔 0 · 404 0 · 스크린샷 `/workspace/downloads/v193/`), `scripts/v193_live.py` 라이브 **16 PASS / 0 FAIL**(`/workspace/downloads/v193-live/`). 경제는 실측만 기록(2부 무승부 수입 423 · 주급 1,120 · 순수익 −697 → 계산 버그 아님, 밸런스 그대로).

> **[v192]** 기준 **v192 (`?v=192&b=223`)** — **🧹 선수 폼 컨텐츠 제거 · 🛰 로비 스카우트 역할 분리(왼쪽 중복 상대 줄 제거 → 오른쪽 카드 에이스·약점·추천) · 🔊 사운드 설정 팝업(BGM·효과음·터치음 3종 개별 볼륨/ON-OFF·전체 음소거)** (2026-12-16)
> **바뀐 파일** — `css/v192.css` · `js/v192.js` · `js/i18n/v192-tags.js`(신규) · `js/data.js`(`FEATURES.form=false` · `formK` 중립 · `scoutReport` 에이스 스탯) · `js/game.js`(폼 UI/이벤트/결과서 게이트 · 로비 카드 · 사운드 팝업 · `DS.game.v192`) · `js/match.js`(SND sfx/bgm/touch 버스) · `js/bgm.js`(mp3 목표 볼륨·`refreshVolume`) · `js/v188.js`(터치음 분리) · `index.html`(쿼리 322곳 `?v=192&b=223`) · `sw.js`(CACHE `dot-soccer-v192-20261216-1`) · `manifest.webmanifest` · `scripts/v192_check.py` · `HANDOFF.md`. 세이브 필드 추가 없음.
> **주의·검증** — 폼은 `DS.FEATURES.form=false` 로 UI·판정(1.0)·이벤트를 끄고 옛 세이브 `p.form` 은 보존(컨디션·조직력·성향 유지). 상단바·경기 중 스피커는 사운드 설정 팝업을 열고 전체 음소거는 팝업 안. 설정 키 `dot-soccer-audio-v1`(기존 `dot-soccer-mute` 유지). `scripts/v192_check.py`: **118 PASS / 0 FAIL · 콘솔 0 · 404 0**(844×390 실클릭 · 7개 언어 잘림 0 · 스크린샷 `/workspace/downloads/v192/`).

> **[v191]** 기준 **v191 (`?v=191&b=222`)** — **📬 우편함 아이콘 복구 · 🎵 BGM mp3 원복 · 🧹 클럽/이적시장 통폐합(메디컬→구단 사무국 · 유소년→이적시장 · 영입·스카우트 통합) · ✂ 로비 미니버튼 말줄임 0 · 📊 로비 구단 정보판(다음 상대 스카우트 · 오늘 경기 미션 · 미니 순위표)** (2026-12-16)
> **바뀐 파일** — `assets/al/icons/letter_dispatch.webp`(정상 2.5D 편지 아이콘 교체) · `css/v191.css`(신규) · `js/i18n/v191-tags.js`(신규) · `js/bgm.js`(MP3=`assets/bgm/lobby.mp3`·`match.mp3` 원복 · v188 효과음 18종 유지) · `js/v114.js`(클럽 4채: 감독실·훈련장·명예의 전당·구단 사무국 / 이적시장 3채: 영입·스카우트·방출·계약 창구·유소년 아카데미) · `js/game.js`(메디컬 내용→구단 사무국 · 로비 정보판 `v191PanelHTML` · 미션 `cfg.v44.missionKey` · 미니버튼 `일정·순위·전술 덱·광고 회복` · `DS.game.v191`) · `js/match.js`(`DS.MISSION_POOL`·`missionKey`) · `index.html`(쿼리 319곳 `?v=191&b=222`) · `sw.js`(CACHE `dot-soccer-v191-20261216-1`) · `manifest.webmanifest` · `scripts/v191_check.py`·`v191_live.py` · `HANDOFF.md`. 세이브 필드 추가 없음.
> **주의·검증** — 유소년 아카데미는 이적시장 탭(2R 개방) 안으로 옮겼으나 3R 해금 유지(`shop:youth` 🔒 3R 개방 · 클릭 시 안내 토스트). 라커룸 시너지·컨디션·처방 아이템은 구단 사무국 안에 통합. 로비 '오늘 경기 미션'은 이번 라운드·대회 기준 고정 배정되어 실제 경기 미션과 동일. `scripts/v191_check.py`: **97 PASS / 0 FAIL · 콘솔 0 · 404 0**(844×390 실클릭 · 7개 언어 정보판 잘림 0 · 미니버튼 말줄임 0 · 우편함 아이콘 alpha 57.7%). 스크린샷 `/workspace/downloads/v191/`.

> **[v190]** 기준 **v190 (`?v=190&b=221`)** — **🔧 경기 화면 844×390 마감(상단바 팀명·스코어 · 우측 [지시] 줄) · S매치 모달 가림 · 교체 추천서(GK·남은 횟수·벤치) · 해설·통계 동기화 · 컨디션 붕괴 완화** (2026-12-16)
> 호진 지시: 최종 마감 실플레이 리포트(v188, 76/100)에서 "반드시 고칠 것"으로 꼽은 경기 화면·교체·통계·컨디션 5건. "축구맛 고"로 v190 착수. 작업 기준 `origin/main` = `49896f00`(v189) — v185 css·v187 사전·v188 에셋/사운드·v189 140초/배속기억/창단뽑기/단계해금 100% 보존. 경기력 판정(xG·골 확률·트래핑·체력 곡선)은 한 줄도 건드리지 않았다(컨디션 수치 2개·통계 집계 순서 제외).
> **① 경기 화면 844×390 CSS 마감 (`css/v190.css` 신규 · 순수 CSS)** — ⑴ **상단바**: 빠른 진행 버튼이 있는 경기에서 팀명이 `꼬…`/한 글자로 찌그러지고, en에서는 팀명이 0px로 사라졌다(도구 버튼 11개가 폭을 다 먹음). 좁은 가로(`max-height:460px`)·PC 프레임에서 도구 버튼을 컴팩트(패딩·간격·글자)로 줄이고 `.mt-mid` 는 `flex:0 0 auto`(점수·시계·대회 배지 보호), `.mt-team{flex:1 1 auto}` 로 팀명이 내용만큼 자리(200px+)를 갖는다. 점수 DSEG7 19→17px·줄높이 1.2 로 위아래 잘림 방지. 비한국어 라벨(Broadcast·diagonal line·Quick sim…)은 한 단계 더 좁힘. 740×360 이하 전용 티어 추가. PC 프레임(`min-width:960px and min-height:520px`, v171)에도 같은 규칙 적용. ⑵ **우측 사이드바 [지시] 줄**: `지시`·`슛 100%`·`균형·기본·기본·양쪽`·`조작 ›` 가 한 줄에 밀려 둘째 줄이 `균형·…` 로 잘리던 것 → 두 줄 그리드(`.tl-chips{display:contents}`)로 1행=[지시][슛 100%][조작 ›], 2행=4항목 요약(전체 폭). ko·en 모두 잘림 0.
> **② S매치 모달이 경기를 가림** — S매치 탭의 건물 시트(스페셜 매치 경기장 S1~S4 · 주간 챌린지 아레나=테마·타워·챌린지)에서 경기를 시작하는 버튼(`data-act="smatch" / "smatchchal" / "tower" / "challenge"`)이 `startMatch()` 를 바로 불러, 열려 있던 허브 시트(`#modal.on`, data-hubbody)가 경기 화면 위에 그대로 남았다. `v190CloseOverlaysForMatch()` 신설 → `startMatch()`(킥오프 확정 시점)와 `setTab('match')` 진입 시 `DS.Hub.close()`·모달(`data-report` 제외)·`#m-overlay` 를 확실히 닫는다.
> **③ 교체 추천서 & 벤치 잔류** — ⑴ `advRows()` 추천 상한을 `Math.min(ADV.maxRows, st.subsLeft)` 로 제한(남은 교체 1회면 최대 1건 · 0회면 0건, 안내 문구의 `{n}` 도 실제 상한). ⑵ `advTagsOf`/`advRows`/`advBestBench` 에서 `pos==='GK'` 를 추천 후보·비교 평점에서 제외(컨디션 20인 골키퍼도 추천 안 됨). ⑶ `M.subState()`·`M.adviceState()` 의 벤치 명단에서 `used`(이미 투입) 선수와 선발(onPitch)과 겹치는 선수를 뺀다 → 원클릭 교체·교체창에서 투입 선수가 OUT·IN 양쪽에 중복 표시되거나 벤치에 잔류하던 문제(벤치 7→6명, used off 표시 0). ⑷ 남은 횟수 0회면 추천 영역에 "교체 횟수를 모두 사용했습니다." 표시.
> **④ 해설·통계 동기화 (`js/match.js` + `updateHud`)** — ⑴ 통계 변경(슛 `countShot` · 유효 `logShot` · 선방 `save` · 골 `goal`)에 `hudStatEvent()`(`hudDirty+hudEvt`)를 걸어, 해설 피드(`say`)와 **같은 프레임**에 우측 슈팅·유효·xG·스코어가 바뀐다(game.js `updateHud` 의 150ms 스로틀은 `st.evt` 면 건너뜀). 실측 전: 원정 슛 +124ms·골 직후 유효슈팅 +1,728ms 지연 → 후: 전부 **0ms**. ⑵ 골 세리머니(`phase==='goal'`) 이른 return 에서도 HUD 를 push(세리머니 동안 유효슈팅이 늦게 오르던 것) · 하프타임 진입 때도 즉시 push. ⑶ **슈팅 블록(`v82TryBlock`)을 `logShot` 보다 먼저 판정** → '🧱 몸으로 슛을 막아냅니다' 해설과 달리 유효슈팅이 +1 되던 것 수정(막힌 슛은 shotLog 에 남지 않음).
> **⑤ 컨디션 붕괴 완화 (`js/game.js`)** — `REST_GAIN 4→8`(라운드 무료 휴식 +8 · 광고 회복 +10과 조화) · `COND_COST.L [17,20]→[15,18]`(승 10~12 · 무 13~15 그대로 · 벤치 +16 · 메디컬 4 · 게이트 30 그대로). 백과사전 '경기 후 소모 · 무료 팀 휴식' 값도 상수에서 자동 표기. **실경기 8라운드(관리자 스킵 · 매 라운드 무료 휴식 +8) 실측**: 선발 평균 93→93→91→88→84→78→76→67→69(무·패 다수 포함) — 38대 붕괴 0, 100 고정 0. 38라운드 시즌 모델(`scripts/v190_cond_sim.py`): v188 휴식만·로테이션 없음 8까지 추락(28라운드 <30) → v190 중위권 43 유지·로테이션 병행 시 74 · 상위권 90 · 하위권(로테이션) 66.5 · 휴식 없이 놓으면 여전히 8까지 떨어짐(관리 필요성 유지) · 100 고정 시나리오 0.
> **검증 — `scripts/v190_check.py` (로컬 웹서버 + 헤드리스 크로미움 · 844×390 실클릭 · A/B/C/D/E/F/G)**: **A** 13 버전·캐시(쿼리 317곳 `?v=190&b=221` · 옛 쿼리 0 · CACHE `dot-soccer-v190-20261216-1` · v185/v187/v188/v189 보존 · manifest · `DS.VER` v190/b=221 · 컨디션 런타임 값) **B** 2 부팅 콘솔 0·404 0 **C** 35 레이아웃 5조합(ko·en 844×390, ko no-qs, ko·en 740×360, 빠른 진행 버튼 주입): 팀명 온전(ko `꼬마일레븐 FC` 72/72 · en `Little Eleven FC` 69/69), 스코어·시계 상단바 안, 도구 8~9개 온전, [지시] 줄 잘림 0(`균형·기본·기본·양쪽` 112/112 · en `Balance, basic, basic, both sides` 130/130), 사이드 세로 넘침 0, 가로 넘침 0 **D** 7 S매치 스타디움 시트 [S매치 시작]·아레나 시트 [타워 도전] 실클릭 → 모달 닫힘·경기 화면·허브키 해제 (tickets 3→2) **E** 10 하프타임 추천서: GK(컨디션 20) 제외 · 남은 교체 1회→추천 1건·`최대 1명` · 원클릭 교체 후 남은 0·추천 0건·벤치/선발 중복 0 · 교체창 OUT 11/IN 6(투입 선수 벤치에서 빠짐) **F** 6 ×4 실경기 70초: 해설-통계 지연 슈팅 `[0,0,0,0]`ms · 유효 `[0,0]`ms · 블록 1건 유효 가산 0 **G** 4 8라운드 컨디션 추이. **합계 77 PASS / 0 FAIL · 콘솔 0 · 404 0.** 스크린샷 `/workspace/downloads/v190/`(`v190-C1..C5-match-*` · `v190-D1..D7-*` · `v190-E1..E4-*` · `v190-F1-fulltime` · `v190-G*-after-round-*`). 밸런스 모델 `scripts/v190_cond_sim.py`.
> **바뀐 파일** — `css/v190.css`(신규) · `js/game.js`(`v190CloseOverlaysForMatch` · `advRows`/`advTagsOf`/`advBestBench` · `REST_GAIN 8` · `COND_COST.L [15,18]` · `updateHud` evt · 백과 문구·`DS.game.v190` QA 훅) · `js/match.js`(`hudStatEvent`/`hudEvt` · 골·하프타임·세리머니 HUD push · 블록 판정 전 logShot 이동 · `subState`/`adviceState` 벤치 정리 · `M.v190`/`M.qaV190Subs`) · `index.html`(쿼리 317곳 `?v=190&b=221` · v190 css 1줄) · `sw.js`(CACHE `dot-soccer-v190-20261216-1` · 프리캐시 1줄) · `manifest.webmanifest`(start_url) · `scripts/v190_check.py`·`v190_cond_sim.py`·`v190_probe.py`·`v190_live.py`·`v190_push.py` · `HANDOFF.md`. **세이브 필드 추가 없음** — v189 이하 세이브 그대로 호환. 되돌리기: `css/v190.css` 링크 1줄 제거(레이아웃만 원복) · `REST_GAIN`·`COND_COST` 두 상수 원복(컨디션만 원복).
> **배포** — 본체 커밋 **`76bd69b1`**(v189 `49896f00` + docs `39d322ff` 위) → Pages **`built`**. 라이브 md5 = 로컬 md5 (`index.html` 3a0b1a13 · `sw.js` be09507e · `manifest.webmanifest` e887cd28 · `css/v190.css` 2ef86dae · `js/game.js` 4c30de35 · `js/match.js` 479c566b · `HANDOFF.md` 370279ff).
> **라이브 확인(배포 후 · `scripts/v190_live.py`)** — 실제 Pages(`?v=190&b=221`) 844×390 실클릭 **15 PASS / 0 FAIL**: `DS.VER` v190/b=221 · 컨디션 상수(휴식 8 · 패 15~18) · ko 첫 경기 팀명 `꼬마일레븐 FC` 72/72 · `산청` 22/22 · 가로 넘침 0 · `[지시]` `균형·기본·기본·양쪽` 112/112 · `?admin=1` S매치 스타디움 시트 → [S매치 시작] → 모달 닫힘(`display:none`)·허브키 ""·경기 화면 · en 팀명 `Little Eleven FC` 69/69 · `Sancheong` 46/46 · en [지시] `Balance, basic, basic, both sides` 130/130 · 콘솔 0 · 404 0. 스크린샷 `/workspace/downloads/v190-live/`.
>

> **[v189]** 기준 **v189 (`?v=189&b=220`)** — **⏱⚡🎁 140초 & 배속 기억 · 창단 뽑기 에이스 연출 · 해금 순간 1컷 비서 안내 · 1R→2R→3R 단계 해금** (2026-12-16)
> 호진 지시: v189 패치 4종 + 추가 지시(첫 브리핑 6단계 장문 → 1컷, 해금 순간마다 해당 기능만 1컷). 작업 기준 `origin/main` = `df8822a0`(v188) — v185 css·v187 사전·v188 al-office 에셋/사운드 100% 보존. 로비 우측 4타일 구조·경기 밸런스·경제 수치는 그대로.
> **① 경기 140초 & 배속 기억** — `MATCH_SECONDS 168→140` (×1 140초 · ×2 70초 · ×4 35초). 체력 소모는 `96 / MATCH_SECONDS`로 정규화돼 있어 경기 총 소모량 동일. 새 경기 시작 `M.speed=1` 강제 리셋 제거 → 직전 경기에서 고른 배속(×1·×2·×4, 잠긴 ×4 제외)을 `localStorage 'dot-soccer-match-speed-v1'`에 저장·기억, **최초 기본값 ×2**. UI 클릭(`data-act="speed"`)이 저장, 새 경기 `cfg.initialSpeed` 로 전달. 백과사전 문구 `168초→140초` & 기억 안내.
> **② 창단 뽑기(3/3) 긴장감 연출** — `css/v189.css` + `js/game.js` + v188 효과음: 카드 딜인(.36s 스태거) · 숨쉬는 뒷면 · 공개 밝기/팝 · 금급 금빛 호흡 글로우 · **에이스**(최고 OVR, 동점은 잠재력) 보랏빛+금빛 글로우 & `✨ 에이스 발탁!` 배지(뒤집기 전 DOM·클래스 미노출) · 완료 미니카드 ✨ 표시. 소리: flip=`card_flip`, 에이스=`fanfare`, 5장 완료=`victory`. 다섯 장 뒤집으면 `[뽑기 끝내기]` 즉시 활성 유지.
> **③ 브리핑 1컷 + 해금 순간 1컷** — (추가 지시) 첫 브리핑 6단계 장문 → **1컷**(비서 인사 + "지금은 [마이팀]에서 선수만 확인하고, 바로 [공식전]→[킥오프]만 누르시면 됩니다!"). 백과사전 자동 팝업 제거(상단 [? 가이드]·비서실 재시청 유지). 2R/3R 해금 순간 결과서를 닫으면 해금 알림 + 비서 1컷(`onboardCutDef`: 2R "이적시장과 전술 덱이 열렸어요! 선수를 영입하거나 전술 카드를 세팅해 보세요." / 3R "클럽·유소년·S매치까지 모든 구단 기능이 열렸어요!").
> **④ 1R→2R→3R 단계별 해금** — `S.onboard {stage, seen, toasted, cut, skip}` (세이브 필드 추가; 기존 세이브는 로드 때 진행도로 자동 계산 → 진행 중이던 유저 막힘 0). 1R 공식전+마이팀만 / 2R 이적시장·스카우팅·전술 덱 / 3R 클럽·S매치·유소년·전체. 잠긴 좌측 탭(클럽·이적시장·S매치)·로비 타일(유소년·명예의 전당·이적시장)·히어로 미니 버튼(스카우팅·전술 덱)·마이팀 덱 버튼·구단 정보 스카우팅 카드는 자물쇠 + `2R 개방`/`3R 개방` 배지, 클릭 시 `🔒 {name} — {round}에 열려요 ({when})` 토스트. `?admin=1`, `?unlock=1`, [? 가이드]>[모두 열기] 는 전체 개방. 다국어 `js/i18n/v189-tags.js`(6개 언어) 추가.
> **검증 — `scripts/v189_check.py` (로컬 웹서버 + 헤드리스 크로미움 · 844×390 실클릭 · A/B/C/D1/D2/E): 66 PASS / 0 FAIL · 콘솔 0 · 404 0.** A 11 버전·캐시(쿼리 316곳 `?v=189&b=220` · 옛 쿼리 0 · CACHE `dot-soccer-v189-20261216-1` · v185/v187/v188 보존 · manifest · `DS.VER` v189/b=220 · 6개 언어 사전 · HTML 본문 영어 DOM 한글 0 · MATCH_SECONDS 140) B 3 문법 0·부팅 콘솔 0·404 0 C 19 창단 뽑기(뒤집기 전 에이스 0 → 에이스 1장·배지·효과음 played 7·끝내기 즉시 활성) → 1컷 브리핑(steps 1) → 1R 잠금 7종·탭 배지·타일 3장·미니 2개·넘침 0·잠긴 탭/타일/미니/덱 토스트·마이팀 이동·가이드 [모두 열기] D1 13 1R 실경기(×2 기본 · 140초 · ×1 저장 `"1"` · ×1 완주 145.6초(140초 기준) · 2R 해금 1컷 · 2R 로비: 이적시장·스카우팅·전술 덱 열림 / 클럽·S매치·유소년 잠김 · 넘침 0) D2 12 2경기(×1 기억 시작 · ×2 저장 `"2"` · ×2 완주 72.7초(70초 기준) · 3R 해금 1컷 · 3R 전체 개방·잠금 배지 0 · 클럽·S매치 이동) E 8 `?admin=1` 전체 개방(1R 세이브에서도)·잠긴 탭 3종 이동 / `?unlock=1` / [? 가이드] [모두 열기] / 기존 세이브(onboard 없음·12R) 자동 3R · 컷 없음 / 영어 로비 잠금 배지·토스트 한글 0. 스크린샷 `/workspace/downloads/v189/`(C1~C17 뽑기·1컷·1R, D0~D6 경기·2R, E1~E5 2경기·3R, F1~F4 관리자·영어).
> **바뀐 파일** — `css/v189.css`(신규) · `js/i18n/v189-tags.js`(신규) · `js/match.js`(`MATCH_SECONDS 140` · 배속 초기값 · `M.v189()` QA 훅) · `js/game.js`(배속 기억 `speedSaved/speedRemember` · 뽑기 에이스/사운드 · 1컷 브리핑/`onboardCutDef` · `S.onboard` 단계 해금·잠금 표시·토스트·`DS.V189` QA 훅 · 백과 140초 문구) · `js/v188.js`(쿼리 · ACT `fddflip/fddraftdone`) · `js/bgm.js`(쿼리) · `index.html`(v189 css·사전 링크 · 쿼리 316곳) · `sw.js`(CACHE · 프리캐시 2줄) · `manifest.webmanifest` · `scripts/v189_check.py`·`v189_live.py`·`v189_push.py` · `HANDOFF.md`. **되돌리기**: 잠금만 끄려면 [? 가이드] [모두 열기] 또는 `?unlock=1`, 뽑기 연출은 `css/v189.css` 링크 1줄 제거.
> **배포** — 본체 커밋 **`ab9263ba`**(v188 `df8822a0` 위) → Pages **`built`**. 라이브 md5 = 로컬 md5 (`index.html` 56cf90f9 · `sw.js` 02bba611 · `manifest.webmanifest` 7ebfeb9e · `js/game.js` 2160140a · `js/match.js` 1a694676 · `js/v188.js` 4326a283 · `js/bgm.js` 4a93e234 · `css/v189.css` ab0313ac · `js/i18n/v189-tags.js` 2e6fd158). **라이브 확인(배포 후 · `scripts/v189_live.py`)** — 실제 Pages(`?v=189&b=220`) 844×390 실클릭 **17 PASS / 0 FAIL**: DS.VER v189/b=220 · MATCH_SECONDS 140 · 창단 뽑기 에이스 1장·배지·5장 뒤집기·끝내기 활성 · 1컷 첫 브리핑 · 1R 잠금(탭3·타일3·미니2) 넘침 0 · 잠긴 이적시장 2R 토스트 · `?admin=1` 전체 개방 · 첫 경기 기본 ×2·70.9초 완주 · 2R 해금 1컷→2R 로비 · 2경기 ×2 기억(74.0초)→3R 해금 1컷→3R 전체 개방·넘침 0 · **콘솔 0 · 404 0**. 스크린샷 `/workspace/downloads/v189-live/`.
> **남은 후보(보고만)** — ⑴ 1R 에서 [? 가이드]의 초보자 가이드 ④ 클럽 단계는 3R 전까지 잠겨 있어 '열기'를 누르면 잠금 토스트만 뜬다. ⑵ 이적시장 탭을 2R (첫 경기 후) 열었지만 실제 이적 창구는 1~4라운드·19~22라운드라 2R 에서 1~4R 창 안에 들어가 매물을 볼 수 있다. ⑶ 1R 동안 `구단 정보`의 스케줄·컵 등 정보 카드는 그대로 보인다(스카우팅 카드만 잠금 카드로 대체).

> **[v188]** 기준 **v188 (`?v=188&b=219`)** — **🎨🔊 al-office 공용 에셋 3종 적용(2.5D 아이콘·골드 버튼 / 전광판·잔디·골 VFX / 실제 BGM·효과음)** (2026-12-15)
> 호진 지시: `hojin8811-dev/al-office` 의 공용 에셋 창고(v2.5.0)에서 **확정된 3개 영역**을 《꼬마일레븐 FC》에 적용하고 v188 로 배포·검증. **선수 등급 카드 프레임(East/Silver/Gold/Legend)은 호진이 제외**해 손대지 않았고, **우측 로비 타일 레이아웃 개편도 미확정이라 구조는 그대로** 뒀다. **경기 밸런스·판정(xG·골 확률·트래핑·체력 곡선)·경제 수치는 한 줄도 건드리지 않았다** — 그림·폰트·소리·버튼 배경만. 작업 기준 `origin/main` = **`92a00a44`(v187)** — 로컬 트리가 원격 트리 **2,780블롭**과 해시 일치(불일치 0)한 것을 확인하고 시작했다(v185 순수 CSS·v187 다국어 사전 100% 보존).
> **에셋 반입** — 비공개 저장소라 **쓰는 파일만** `assets/al/` 로 복사해 상대경로로 참조한다: `assets/al/icons/`(20장 · 192px webp) · `assets/al/ui/btn_gold.webp` · `assets/al/textures/grass_turf.webp`(512 · 이음새 없이 반복) · `assets/al/fonts/DSEG7Classic-Bold/Regular.woff2`(+`OFL.txt`) · `assets/al/vfx/levelup_ring.png`(8×8 · 64프레임) · `assets/al/sfx/`(18종) · `assets/al/bgm/`(3곡). 합계 1.6MB. **효과음 18종만 ogg → mp3(112k)로 다시 인코딩**했다(내용·길이 그대로 · 브라우저 호환). BGM 은 ogg 그대로 쓰고, ogg 를 못 여는 브라우저는 **기존 `assets/bgm/*.mp3` 로 한 번 갈아타고** 그것도 실패하면 지금까지의 합성 BGM 으로 폴백한다(무음 0). 라이선스는 전부 자체 생성 또는 **CC0 1.0**, 폰트만 **SIL OFL 1.1** — 표기 의무 없음(폰트 라이선스 원문 동봉).
> **① 2.5D 컬러 아이콘 · 입체 골드 버튼** — 로비 **좌측 탭 5개**(공식전=휘슬 · 마이팀=방패 엠블럼 · 클럽=성 · 이적시장=계약서 두루마리 · S매치=교차 검), **우측 타일 4개의 모서리 아이콘**(나의 팀=방패 · 유소년=축구공 · 명예의 전당=트로피 · 이적시장=계약서 — **타일 구조·문구는 그대로, 22px 아이콘만 추가**), **상단바 화폐·상점·우편·쿠폰**(금화=금화 더미 · 팬=별 배지 · 우편함=편지 · 쿠폰=입장권 · 상점=보물 상자), **작은 버튼 4개**(통합 일정=모래시계 · 순위표=왕관 · 스카우팅=돋보기 · 전술 덱=전술 두루마리), **결과서 제목 옆 트로피**. `킥오프`(FA컵은 트로피)는 **`btn_gold.webp` 입체 금판**을 배경으로 깔고 글자를 진한 갈색 + 밝은 하이라이트로 바꿔 작은 화면에서도 읽히게 했다(기존 금색 그라데이션·테두리 제거).
> **② 경기장 비주얼** — ⑴ **전광판**: `DSEG7Classic`(7세그먼트)을 상단 점수(`#m-gf`/`#m-ga`)·경기 시계(`.mt-clock` · 45+'·90+')·승부차기 스코어에 적용. ⑵ **잔디**: `grass_turf.webp` 를 **중계(평면)뷰는 14개 원근 띠**, **사선(아이소)뷰는 피치 사각형에 맞춘 픽셀 변환**으로 타일링해 `soft-light` 30% 로만 얹었다 — 줄무늬·라인·바둑알 시인성은 그대로(`M.qaV188(false)` 로 끄고 A/B 비교 가능). ⑶ **골 VFX**: `levelup_ring.png` 을 **지면 평면 변환**(중계·사선 공통)으로 골문 앞에 1.05초 퍼뜨린다 — 선수·공·라인 **뒤**(지면 층)에 그려 시야를 가리지 않고, 배속에서도 sim dt 로만 진행. 기존 연출(플래시·폭죽·골망 출렁임·2단 화면 흔들림)은 **그대로 두고 한 겹만 더했다**.
> **③ 실제 BGM · 효과음** — BGM 은 **al-office 3곡**(로비 `bgm_lobby_bright` 102BPM · 경기 `bgm_sports_upbeat` 122BPM · 빅매치 `bgm_battle_tense` 119BPM · 각 30초 루프 · 300KB). 새 파일 `js/v188.js` 가 **효과음 18종**을 `fetch → decodeAudioData` 로 캐시하고 **SND 마스터 노드(경기 사운드 엔진)로만** 재생한다 → **음소거(`dot-soccer-mute`)·리미터·덕킹 그대로 적용, AudioContext 중복 생성 0**. 첫 제스처에서 컨텍스트를 열고 자주 쓰는 7종(약 60KB)만 미리 디코드하며, **아직 디코드 전·미지원·음소거면 `false` 를 돌려 기존 합성음이 그대로 울린다**(404·콘솔 에러 0). 연결한 소리: 휘슬(킥오프·파울·종료) · 글러브 캐치(선방) · 팡파르(골·결과, 빅매치는 victory) · **전역 UI 클릭음**(이전엔 UI 클릭 소리가 아예 없었다 — 이벤트 위임 한 곳에서 처리, 50ms 스로틀) · 구매/코인/카드(전술 카드=card_place · 덱=card_flip · 영입·드링크·연구·스킬=구매음 · 수령=코인 버스트) · 결과서·시상=박수.
> **검증 — `scripts/v188_check.py` 섹션별 실행 (로컬 웹서버 + 헤드리스 크로미움 · 844×390 실클릭)** — **A** 10 버전·캐시(쿼리 **314곳** `?v=188&b=219` · 옛 쿼리 0 · CACHE `dot-soccer-v188-20261215-1` · v185 css·v187 사전 보존 · manifest · `DS.VER` v188/b=219 · 에셋 20/18/3장 반입) **B** 3 js 문법 0 · 부팅 콘솔 0 · 404 0 **C** 7 로비(좌측 탭 5 · 타일 4 al 아이콘 · 킥오프 배경 = `btn_gold.webp` · 작은 버튼 4 + 상단 칩 5 · **가로 넘침 0px** · 상점·스쿼드 실클릭 이동) **D** 3 실클릭 효과음(마우스 실클릭 → `played` 1 · `ui` 디코드 완료 · **음소거 중 재생 0**) **E** 6 전광판(`DSEG7` 로드·적용 · 시계 포함) · BGM = `assets/al/bgm/…ogg` 루프 · **잔디 on/off + 피치 레이어 재굽기** · `grass_turf`·`DSEG7` 200 응답 **F** 4 **90분 실경기 완주**(하프타임 실클릭 통과) → 결과서 열림 · **골 순간 VFX 프레임 살아 있음 3/3** · 넘침 0 **G** 1 영어 로비 넘침 0·아이콘 유지. **합계 34 PASS / 0 FAIL · 콘솔 0 · 404 0**. 스크린샷 `/workspace/downloads/v188/`(로비·상점·스쿼드·경기·골 순간·결과서·잔디 on/off). 개발용 탐침 `scripts/v188_probe.py`.
> **바뀐 파일** — `assets/al/**`(신규 반입) · `css/v188.css`(신규 · DSEG7·골드 버튼·아이콘 크기) · `js/v188.js`(신규 · 효과음 레이어 + UI 클릭 위임) · `js/match.js`(잔디 2종 · 골 VFX · `M.qaV188`/`M.v188`/`M.v188Fx` QA 훅 · `whistle`/`glove`/`fanfare` 실제 샘플 우선) · `js/bgm.js`(BGM 3곡 교체 + ogg 실패 시 기존 mp3 폴백) · `js/game.js`(상단바·타일·킥오프·작은 버튼 아이콘) · `index.html`(쿼리 314곳 · v188 css·js) · `sw.js`(CACHE · 프리캐시 2줄) · `manifest.webmanifest`(start_url) · `HANDOFF.md`. **세이브 필드 추가 없음** — v187 이하 세이브 그대로 호환. **되돌리기**: `css/v188.css`·`js/v188.js` 링크 2줄 제거(BGM 은 `js/bgm.js` 의 `MP3` 3줄을 예전 URL 로) · 잔디·골 VFX 만 끄려면 콘솔에서 `DS.Match.qaV188(false)`.
> **배포** — 커밋 **`1210728a`**(v187 `92a00a44` 위) → **Pages `built`**. **라이브 md5 = 로컬 md5** (`index.html` aed9ff51 · `sw.js` 0fc5d346 · `css/v188.css` eab6bdea · `js/v188.js` b0e4cded · `js/match.js` 09e30e03 · `js/game.js` 96e1d34f · `js/bgm.js` 32b9ee1c · `manifest.webmanifest` e41881dc · 에셋 표본 `assets/al/icons/coins_pile.webp` 37c47f86 · `assets/al/ui/btn_gold.webp` 4ad93e07 · `assets/al/textures/grass_turf.webp` d7a50e12 · `assets/al/fonts/DSEG7Classic-Bold.woff2` 4ecf993f · `assets/al/sfx/whistle.mp3` 958775b0 · `assets/al/bgm/bgm_sports_upbeat.ogg` a91123f6).
> **라이브 확인(배포 후 · `scripts/v188_live.py`)** — 실제 Pages(`?v=188&b=219`) 844×390 실클릭 **14 PASS / 0 FAIL**: `DS.VER` v188/b=219 · 로비 좌측 탭 5·타일 4 al 아이콘 · 킥오프 = `btn_gold.webp` 배경 · **실클릭 효과음 재생**(`ui` 포함 7종 디코드 · 실패 0 · AudioContext running) · 전광판 `DSEG7` 적용·로드 · BGM = `assets/al/bgm/bgm_sports_upbeat.ogg` 루프 · 잔디 질감 on · 골 VFX 프레임 생성 · `grass_turf`·`DSEG7`·효과음 7건 전부 200 · **콘솔 0 · 404 0**.
> **최종 빌드** — 커밋 **`615b845c`**(결과서 트로피 아이콘 · HANDOFF) → Pages **`built`**. 이 빌드의 md5: `index.html` aed9ff51 · `js/game.js` **9d28851a** · `css/v188.css` **195e17b8** · `HANDOFF.md` 5273e99e(앞 문단의 md5는 본체 커밋 `1210728a` 시점 값). **라이브 844×390 실클릭 14 PASS / 0 FAIL**(`scripts/v188_live.py`) — 로비·킥오프·실클릭 효과음(7종 디코드 · 실패 0)·DSEG7 전광판·BGM ogg 루프·잔디·골 VFX·콘솔 0·404 0.
> *참고* — 라이브 검사에서 **가끔 다른 정적 파일 하나가 503**(GitHub Pages CDN 버스트 제한)을 받는 일이 있었다(`assets/portraits/head/p678.png` · `js/i18n/v170-vi.js` — 각각 재요청 시 200). v188 이 만든 파일이 아니고 쿼리만 `?v=188` 로 바뀐 기존 자산이다(전체 스크립트 300여 개를 한 번에 내려받는 구조).
> **남은 후보(보고만)** — ⑴ 아이콘은 al-office 카툰 톤, 배경 건물은 사실적 3D 라 **좌측 탭에서 톤 차이**가 살짝 보인다(기존 자체 3D 탭 아이콘으로 되돌리는 것은 `index.html` 5줄). ⑵ BGM 3곡은 **30초 루프**라 세션이 길면 반복감이 있다(긴 트랙은 al-office 창고에 `lobby_sports`·`match_battle` 등 CC0 곡이 더 있다). ⑶ 골 VFX 는 지면 링 한 겹 — 골 순간 컷인·폭죽이 이미 많아 **일부러 약하게** 뒀다.

> **[v187]** 기준 **v187 (`?v=187&b=218`)** — **🌐 다국어 잔여(중계 피드·비서 첫 인사말) · 🔧 결과서 패스/태클 우리:상대 분리** (2026-12-15)
> 호진 지시: **v187 — 다국어 잔여 2건(중계 `say()` 6종 · 비서 첫 인사말) + 어색한 기계번역 다듬기 + 경기 결과서 `패스 · 태클` 우리:상대 분리**. **경기 밸런스·판정(xG·골 확률·트래핑·체력 곡선)은 한 줄도 건드리지 않았다** — 문구 표와 결과서 집계·표시만. 작업 기준 `origin/main` = **`2e19488f`(v186)** 위에 v187 변경 파일만 얹었다.
> **① [다국어] 중계 피드 `say()` 로마자 제거** — v184 에서 남은 후보 6종(`— 공을 제대로 처리하지 못합니다!` · `쳐낸 공이 골라인 뒤로 흐릅니다 — 코너킥!` · `태클에 맞은 공이…` · `흐른 공을 그대로 때립니다!` · `🧱 수비가 공을 걷어내지만…` · `💥 수비수 몸에 맞고…`)은 **문장 앞에 선수 이름+조사가 붙어**(`정주원이 …` · `백하늘의 …`) 사전·패턴을 비켜갔다. `js/i18n/v187-tags.js`(신규)에 **이름+조사 패턴** `^(.+?)(?:이|가) …$` 과 변하는 마무리(`fxPick` 4~5종)를 옮긴 **조각 사전**을 6개 언어로 등록. 같은 원인으로 로마자로 떨어지던 **골·슛·골대·선방·골킥·세컨드볼·헤더(파워/다이빙)·논스톱 발리·오버헤드/아크로바틱·태클·반칙·경고/퇴장·코너/프리킥 대형·PK·교체·미션·초보 팁·비서 제보·추가시간·하프타임 총평**까지 함께 패턴화했다(**패턴 153종 + 조각 사전 54종**). 두 가지 함정을 같이 고쳤다: ⑴ 화면은 중계 한 줄을 **“…” 로 감싸 한 글자 노드**로 그려서 `IA.translate` 가 **앞 기호(이모지·따옴표)를 떼고 본문만** 패턴 검사에 넘긴다 → 패턴에서 이모지를 떼었다. ⑵ 기존 사전의 일반 패턴(`^(\S{1,7}) — (.+)$`)이 `프리킥 — …` 를 낱말+나머지로 쪼개 먼저 삼켰다 → v187 패턴을 **배열 앞에** 넣어 먼저 검사한다.
> **실측(844×390 실클릭 · 90분 완주)** — en 피드 **245줄** · ko **229줄** 에서 **로마자로 떨어진 문장형 0종**(남은 것은 선수 이름 표기뿐: `Kang Eun Woo 40%` 같은 HUD 값). 수정 전 같은 경기 en 피드 229줄 중 **157줄**이 로마자 섞임이었다.
> **② [다국어] 창단 직후 비서 첫 인사말 6개 언어** — `“감독님! 구단 비서 ○○○입니다. 만나서 정말 반가워요!”` 가 실측 `Gamdoknim! Koo Dan Biseo …` 로 떨어졌다. 원인은 `IA.translate` 가 사전 조회 실패 뒤 **'접두 기호 분리'에서 앞따옴표를 떼고 본문만** 다시 옮기는데, 기존 패턴(`patx-en` 등)은 **앞뒤 따옴표를 포함**해 매칭되지 않은 것. **따옴표 없는(뒤따옴표는 선택) 패턴**을 새로 넣어 6개 언어가 온전히 번역된다. 실측: en `“Boss! I'm Junho Kang, the club secretary. Really glad to meet you!”` · ja `“監督! 球団秘書のカン・ジュノです。お会いできて本当に嬉しいです!”` · zh-TW `“教練! 我是俱樂部秘書薑俊浩，很高興見到您!”` · vi `“Huấn luyện viên! Tôi là Junho Kang, thư ký câu lạc bộ. Rất vui được gặp ngài!”` · es · pt — **한글 0 · 로마자 음차 0**. (한국어 원문은 그대로)
> **③ [다국어] 어색한 기계번역 교정** — `전방 압박`(`anterior pressure` · `presión anterior` · **`前方の出版物`**) → **High press / ハイプレス / 高位壓迫 / Ép sân tầm cao / Presión alta / Pressão alta**, `후방 빌드업`(`rear build up` · `acumulación trasera`) → **Build from the back / 後方からのビルドアップ / 後場組織 / Lên bóng từ tuyến sau / Salida desde atrás / Construção desde trás**. 이 낱말이 들어간 지시·감독 성향·상대 보완 문구·감독 스토리 등 **30여 키**를 함께 덮어썼다(이 파일이 마지막에 병합되므로 앞선 mt 사전 값을 이긴다).
> **④ [결과서] `패스 · 태클` 우리 : 상대 분리** — v186 은 선방만 분리했고 `패스 · 태클` 은 여전히 **양 팀 합산** 한 칸이었다(`2장 3 : 1` 처럼 누구 것인지 알 수 없음). `js/match.js` 의 `stats` 에 **`passesHome`/`passesAway` · `tacklesHome`/`tacklesAway`** 를 추가하고(합계 `passes`/`tackles` 는 그대로 남겨 평점·수석코치 총평 계측 호환), 결과서는 **`패스 81 : 66 (우리 : 상대)` · `태클 1 : 1 (우리 : 상대)`** 두 줄로 적는다(선방 줄과 같은 규칙 · 7개 언어 라벨). 실측 화면 = 엔진: **en 81 : 66 / 1 : 1** · **ko 76 : 62 / 0 : 1** — 불일치 0.
> **검증** — `scripts/v187_check.py` **섹션별 합계 27 PASS / 0 FAIL** (A6 · B3 · C2 · D3 · EF8 · G5)(로컬 웹서버 + 헤드리스 크로미움 · **844×390 실클릭**): **A** 6 버전·캐시(쿼리 **312곳** `?v=187&b=218` · 옛 쿼리 0 · CACHE `dot-soccer-v187-20261215-1` · v186 사전·v185 css 보존 · manifest · `DS.VER` v187) **B** 3 js 문법 0 · 부팅 콘솔 0 · 404 0 **C** 2 타이틀·상단바 v187 **D** 3 창단 직후 비서 첫 인사말 **6개 언어**(한글 0 · 로마자 0 · 문장 길이 — 언어별 새 컨텍스트로 세이브 분리) **E** 5 실경기 90분(en) **피드 235~261줄 로마자 섞인 줄 0** · 콘솔 0 · 404 0 **F** 3 결과서 **패스·태클 우리:상대 = 엔진 집계** · `(us : them)` 라벨 **G** 5 한국어 회귀(인사말 원문 유지 · 기존 번역 `↔ Switch!` · `reads the pass` · ja 세컨드볼 · es 골키퍼 실책). 좌표 검증용 `scripts/v187_probe.py`(로마자 폴백 원문 수집 탐침) 추가. 스크린샷 `/workspace/downloads/v187/`(`v187-D-hello-*.png` · `v187-E0-feed-en.png` · `v187-F2-result-split.png` · `ko/`).
> **바뀐 파일** — `js/i18n/v187-tags.js`(신규 · 6개 언어 패턴 96 + 조각·용어 사전 · 비서 인사말 패턴) · `js/match.js`(`stats` 팀별 패스/태클 집계 6곳 · 결과 객체 `passesHome/Away`·`tacklesHome/Away` · `M.stats()` 노출) · `js/game.js`(결과서 `splitStat` 두 줄 · 결과 객체 전달) · `scripts/v187_check.py`·`v187_probe.py`·`v187_live.py`·`v187_push.py`(신규) · `index.html`(쿼리 312곳 `?v=187&b=218` · v187 사전 1줄 · v186 자산 그대로) · `sw.js`(CACHE `dot-soccer-v187-20261215-1` · 프리캐시 1줄) · `manifest.webmanifest`(start_url) · `HANDOFF.md`. **세이브 필드 추가 없음** — v186 이하 세이브 그대로 호환. 되돌리기: `js/i18n/v187-tags.js` 링크 1줄 제거(문구만 v186 상태로) · 결과서는 `splitStat` 두 줄을 예전 `r.passes + ' · ' + r.tackles` 한 줄로.
> **배포** — 커밋 **`f268d71e`**(본체 · v186 `2e19488f` 위) → **`87c85fcb`**(중계 피드 잔여 문장 7종 추가 · v187 사전을 i18n 맨 끝으로 옮겨 v177/v181/v182 라벨 덮어쓰기 해소) → Pages **built**. **라이브 md5 = 로컬 md5** (`index.html` 2b4d3beb · `sw.js` 6b8ea035 · `js/match.js` 8c7c357f · `js/game.js` 75a7fc88 · `js/i18n/v187-tags.js` 847e15d9 · `manifest.webmanifest` 21e8abe7).
> **라이브 확인(배포 후 · `scripts/v187_live.py`)** — 실제 Pages(`?v=187&b=218`) 844×390 실클릭 **10 PASS / 0 FAIL**: `DS.VER` v187/b=218 · v187 사전 446패턴 로드 · 비서 첫 인사말 en(한글 0 · 로마자 0) · 실경기 90분 **피드 188줄 로마자 섞인 줄 0** · 결과서 **패스 51 : 76 · 태클 2 : 1 = 엔진 값** · 콘솔 0 · 404 0.
> **남은 후보(보고만)** — ⑴ 스쿼드·선수 상세 화면의 자잘한 표기가 아직 로마자다(`33세+ 노쇠` · `완숙 26~27세` · `교체 투입` · `경기에 나오지 않은 1군 전원은 평점 6.0 기준 EXP의 …` 처럼 **문장이 여러 노드로 쪼개진 줄**). 중계 피드·경기 화면은 0 이다. ⑵ zh-TW 선수 이름 표기가 `薑俊浩`(성 姜 이 아닌 薑) — 이름 사전(`names.js`) 표기 문제로 v187 범위 밖.

> **[v186]** 기준 **v186 (`?v=186&b=217`)** — **⚽ P0 경기 그림 2건 + 버그·수치 5건** (2026-12-15)
> 호진 지시: **v186 P0 7건** — ⑴ 세트피스 박스 몰림 상한 ⑵ 레스트 디펜스·볼 기준 시프트 ⑶ 선방 횟수 홈/원정 분리 ⑷ 승부차기 서든데스·순서·해설 ⑸ 하프타임 추천서 벤치 컨디션 ⑹ 벤치 정원 초과(8/7) ⑺ 모멘텀 100/100 고정. **판정(xG·골 확률·트래핑·체력 곡선)은 한 줄도 건드리지 않았다** — 목표 좌표·표시·카운터·모멘텀 수급만. 작업 기준 `origin/main` = **`69c0a1c5`(v185)** — v185의 순수 CSS(`css/v185.css`)·쿼리·CACHE를 **100% 보존**한 위에 v186 변경 파일만 얹었다(js/match.js·js/game.js 는 v185와 동일 해시였음을 확인).
> **① [세트피스] 박스 인원 상한 + 세컨볼·역습 분산** — 코너에서 공격수 5명(니어·파·스팟·6야드·세컨스팟)이 박스에 몰리고 수비는 1대1 마크 5 + 존 2 + 포스트커버 + 숏커버 = **8~9명**이 박스에 들어가 공·수 13~15명이 한 상자에 있었다. 이제 **공격 박스 상한 4(니어·파·스팟·6야드)** · 세컨스팟·리바운드는 박스 밖(골문 21~24유닛)에서 대기, **수비는 마크 3 + 존 2 + 포스트커버 1 = 6**에 6야드·세컨스팟 마크를 박스 앞으로 올렸다. 실측(같은 시드 14경기 페어드): **킥 순간 박스 수비 7.93 → 6.01명**(최대 9 → 7) · 공격 평균 5.0 · 세트피스 슛 0.57 → 0.57 · 헤더 0.21 → 0.29 (슛으로 이어지는 비율 유지).
> **② [레스트 디펜스] 후방 커버를 하프라인 뒤로 + 볼 기준 슬라이드 강화** — 후방 커버 2명이 `gy − 33/40유닛`(상대 진영 안쪽)에 서 있어 역습이 골문까지 그대로 이어졌다. 이제 **자기 골문 기준 진행도 0.46 / 0.38 / 0.55(3번째)** — 2명은 항상 하프라인 뒤, 3번째는 하프라인 부근. 실측 후방 커버 진행도 **평균 0.46 · 최소 0.38**(v185 0.60~0.67). 수비 목표에는 **공 위치 기준 슬라이드**(`v186Slide`)를 더해 공이 한쪽으로 갈리면 반대편 수비수도 공 쪽으로 접고(먼 쪽 ±4.2유닛·윙어는 폭 유지) 중앙 통로를 먼저 잠근다.
> **③ [수치] 선방 홈/원정 분리** — `stats.saves` 하나에 양 팀 골키퍼 선방이 합산돼 **상대 슈팅 2회인 경기에 '선방 6회'** 로 보였다. `savesHome`/`savesAway` 로 나누고, 골키퍼 공중볼 캐칭(`v58GkClaim`)은 선방이 아닌 `claims` 로 분리, 골키퍼 없는 슛은 `savesNoGk`. 결과서 줄도 **`패스 · 태클`** + **`선방 우리 : 상대`** 두 줄로 바꿨다(새 라벨 4개 6개 언어 사전 `js/i18n/v186-tags.js`). 실측: 결과서 `1 : 0 (우리 : 상대)` = 엔진 `savesHome 1 : savesAway 0` · 우리 선방 ≤ 상대 슈팅.
> **④ [승부차기] [자동 슛] plan 미설정 → 순서·스코어·해설·서든데스 어긋남** — `pkAutoShot()` 이 `pkShotPlan()` 결과를 `PK.plan` 에 넣지 않아, **자동 슛의 판정이 직전 킥(주로 상대 키커)의 plan** 으로 이뤄졌다. 그래서 우리 키커의 골/실패가 상대 결과와 뒤바뀌고 도트·스코어가 한 칸씩 밀려 서든데스 표기·해설이 전부 어긋났다. `PK.plan` 설정 + `pkApplyResult()` 가 **그 샷의 plan**(`PK.shot.plan`)을 쓰게 하고, 턴마다 plan 초기화 · 상대 키커 이름을 방어 단계 전에 확정 · 상대 턴에 '드래그로 차세요' 안내가 남던 문구-동작 불일치도 고쳤다. 실측(844×390 실클릭 [자동 슛]·방향 탭, 42줄 로그): 순서(우리/상대 킥 수 차 0~1)·스코어=도트 합·키커 번호=우리 킥 수+1·해설=마지막 킥 결과 **위반 0**, 7라운드 서든데스에서 5:6으로 정상 종료.
> **⑤ [표시] 하프타임 추천서·교체창 컨디션 = 그 선수 실제 값** — 스냅샷(`adviceState`)의 컨디션을 그대로 그려, 다시 그릴 때 오래된/다른 선수 값이 보일 수 있었다. `v186LiveConds()` 로 **id 로 세이브의 현재 컨디션을 다시 읽어** 선발·벤치 각자 값을 출력한다. 실측 844×390: 추천서 벤치 7명·선발 11명 **불일치 0**(세이브 값과 행 표기 일치).
> **⑥ [정원] 벤치 8/7 → 최대 7명 강제** — `benchPlayers()` 가 정원 밖 일반 선수를 8번째로 붙여 '벤치 8/7' 표기와 교체 명단 8명이 되던 경로를 막았다. **일반 7석 + 특별 자리 1칸**으로 자르고, 표기는 `Math.min(일반,7)/7`(+`· 특별 N`·`· 초과 N`), 세이브 로드 때 `S.bench` 도 7+특별로 정리. 실측: 창단 직후·경기 중 모두 **`벤치 7/7`** · 교체창 IN 7명.
> **⑦ [모멘텀] 100/100 고정 해소 — 경기 흐름에 따라 오르내린다** — 원인은 ①시간당 0.34/s(경기 168초 = +57) ②패스마다 +0.4(약 100회 = +40) ③**실점에도 +8** ④상한 초과분을 깎는 규칙 없음. 이제 시간 가산은 점유·점수 기반(±0.26/s, 뒤지면 추가 감소)이고 **상한 76 위에서는 시간 가산을 멈추고 0.24/s 로 식으며 이벤트 가산도 30%만** 받는다. 실점은 **−10**(골 −1.1·골대 −0.55), 상대 이벤트 가산은 0.7 → 0.15, 패스 가산 0.4 → 0.25. 실측 844×390 실경기: 모멘텀 **41~86(평균 63)·100 고정 프레임 0%**(v185 76.7·45%).
> **검증** — `scripts/v186_check.py` **35 PASS / 0 FAIL**(로컬 웹서버 + 헤드리스 크로미움 · **844×390 실클릭**, 섹션별 실행 — Z 콘솔·404 가 실행마다 함께 돌아 합계 39): **A** 7 버전·캐시(쿼리 **311곳** `?v=186&b=217` · 옛 쿼리 0 · CACHE `dot-soccer-v186-20261215-1` · **v185 css 보존** · v186 사전 · manifest · `DS.VER` v186) **B** 3 js 문법 0 · 부팅 콘솔 0 · 404 0 **C** 2 타이틀·상단바 v186 **D** 6 실경기 90분 완주 → 결과서(**선방 `1 : 0 (우리 : 상대)`** = 엔진 값 · 모멘텀 min 39~max 86 · 100 고정 0%) **E** 3 세트피스 — 코너 4회(대형 확인용 강제 4회 + 실경기 발생분)에서 **공 평균 5.3 · 최대 6 / 수 평균 6.7~7.3 · 최대 7~8**, 후방 커버 진행도 **평균 0.46 · 최소 0.38**, 헤더 경합 2회(프리킥 벽 포함 시 박스 수비 10명 — 벽 3명은 박스 경계) **F** 2 추천서·교체창 컨디션이 **각 선수 세이브 값과 일치**(불일치 0) **G** 7 승부차기 정규 5라운드 + **서든데스 강제(PK.tie QA 스위치) 실클릭 90줄** — 순서·스코어=도트 합·키커 번호 6~16·해설 일치 **위반 0**, 16라운드에서 결판 **H** 3 `벤치 7/7`(8/7 아님) · 교체창 IN 7명 **Z** 2 콘솔 0 · 404 0. 스크린샷 `/workspace/downloads/v186/`. 2경기째 실측: 추천서 선발 **컨디션 89** vs 벤치 **100** 각자 표기.
> **밸런스 회귀 검증** — `scripts/v186_sim.py` **같은 시드 페어드**(v185 동작 = `qaV186(false)` ↔ v186): 8경기 Δ골 **+0.75±2.55** · 10경기 **+0.30±1.42** · 14경기 **−0.50±2.07** — 부호가 뒤집히는 노이즈 범위(합계 32경기 Δ골 **+0.06/경기**)로 **체계적 이동 없음**. 슈팅·xG·점유도 모두 1σ 안. 계측 변화는 의도한 축뿐: **박스 수비 7.93 → 6.01** · **후방 커버 0.00 → 0.46** · **모멘텀 76.7 → 58.3 · 100 고정 4,831 → 0프레임**.
> **바뀐 파일** — `js/match.js`(①②③④⑥⑦ · `V186`/`v186t`·`v186Momentum`·`v186Slide`·`v186BoxCount`·`M.v186()`·`M.qaV186()`) · `js/game.js`(③ 결과서 두 줄 · ⑤`v186LiveConds` · ⑥`benchPlayers` 상한·표기·로드 정리 · `savesAway` 전달) · `js/i18n/v186-tags.js`(신규 · 6개 언어 4키) · `scripts/v186_check.py`·`v186_sim.py`·`v186_probe.py`(신규) · `index.html`(쿼리 311곳 `?v=186&b=217` · v186 사전 1줄 · **v185 css 그대로**) · `sw.js`(CACHE `dot-soccer-v186-20261215-1` · 프리캐시 2줄) · `manifest.webmanifest`(start_url) · `HANDOFF.md`. **세이브 필드 추가 없음** — v185 이하 세이브 그대로 호환. 되돌리기: `DS.Match.qaV186(false)` 한 줄(축별 `spBox/spBack/slide/saveSplit/pk/mom` 개별 off — 밸런스 A/B 하네스가 이 스위치를 쓴다), 또는 v186 사전 링크 1줄 제거.
> **배포** — 커밋 **`136183b5`** (본체 · v185 `69c0a1c5` 위) → Pages **built**. **라이브 md5 = 로컬 md5** (`index.html` 598b4cf7 · `sw.js` 2e8daef4 · `js/match.js` 04565446 · `js/game.js` 207a612a · `js/i18n/v186-tags.js` aff21e8e · `css/v185.css` 8976870c · `manifest.webmanifest` c00b1a55).
> **라이브 확인(배포 후 · `scripts/v186_live.py`)** — 실제 Pages(`?v=186&b=217`) 844×390 실클릭 **14 PASS / 0 FAIL**: `DS.VER` v186/b=217 · v185 css 스타일시트 적용 · **벤치 7/7** · 실경기 90분 → 결과서 **선방 `2 : 0 (우리 : 상대)`** = 엔진 `2 : 0` · 모멘텀 **40~81(고정 0/10,437프레임)** · 세트피스 코너 3회(박스 수 평균 7.3·최대 8 · 공 최대 5 · 세트피스 슛 2·헤더 1) · 후방 커버 평균 0.46 · 승부차기 정규·서든데스 실클릭 순서·스코어·키커 일치 위반 0 · 콘솔 0 · 404 0.
> **남은 후보(보고만)** — ⑴ 결과서 '패스 · 태클'은 아직 **양 팀 합산**(선방만 분리) — 우리/상대 분리는 표시 규칙 변경이라 손대지 않았다. ⑵ 박스 수비가 6명이어도 프리킥 벽 3명이 박스 경계에 서 순간 8명까지 계측된다(코너 7명). ⑶ 세트피스 골이 0.21 → 0.07로 내려간 것은 표본 14경기(총 1~3골) 수준이라 판단 보류.

> **[v185]** 기준 **v185 (`?v=185&b=216`)** — **🎨 UI 배경 패턴(공백 다이아 장식 · 금색 테두리)** (2026-12-15)
>
> 호진 지시: 삼국지 승리 화면처럼 공백 부분에 모양을 넣을 것. 크림 카드·다크 카드·모달 시트·상단바·탭바·앱 배경에 순수 CSS 다이아몬드 패턴과 금색 테두리 장식을 축구 톤(에메랄드+라임+골드)으로 적용. 게임 로직·밸런스·세이브 무변경.
>
> **바뀐 파일** — `css/v185.css`(신규) · `index.html`(쿼리 310곳 `?v=185&b=216` · v185 css 1줄) · `sw.js`(CACHE `dot-soccer-v185-20261215-1` · 프리캐시 1줄) · `manifest.webmanifest`(start_url) · `HANDOFF.md`. **세이브 필드 추가 없음** — v184 이하 세이브 그대로 호환. 되돌리기: `css/v185.css` 링크 1줄 제거.

> **[v184]** 기준 **v184 (`?v=184&b=215`)** — **🔧 방출 상한 구멍(창단 직후) · 🌐 다국어 4건 · 🔒 잠긴 전술 카드 설명** (2026-12-15)
> 호진 지시: 다른 AI 실플레이 QA가 넘긴 **5건**(방출 상한 `ensureMarket` + 다국어 4건) + 가로 캡처 지적 *"능력은 뭔지 보여야 열거같은데ㅋ"*. **경기력(v180/v183)·밸런스 수치는 한 줄도 건드리지 않았다**(상한 산식 제외) — 상한 계산·문구·표시만. 작업 기준 `origin/main` = **`f2583525`(v183)** — 로컬 `index.html`·`js/match.js`·`js/game.js`·`sw.js` 블롭 sha가 원격과 일치(불일치 0)한 것을 확인하고 시작했다.
> **① [경제] 창단 직후 방출 상한 `0` 구멍 차단** — `mktRebuyCapOf()`가 **매물이 비어 있으면 `ensureMarket()`으로 이번 창 매물을 먼저 세운 뒤** 상한을 잰다(창·시즌 시드 고정 = 이적시장을 직접 열었을 때와 같은 목록, 추가 난수 없음). 창단 직후엔 `S.transfer.listings`가 비어 상한이 0 → 92%가 그대로 나가고, 그 직후 이적시장을 열어 더 싼 같은 전력 선수를 사면 순차익이 남던 구멍. 실측(844×390 실클릭): 창단 직후 **listings 0**(시장 미오픈) → 선수단 18명 **전원 상한 적용**, 최약체 OVR 53 시장가 6,650 → 방출 **3,000**(92% 6,100 → 시장 최저 3,000), 확인창에 `무료로 데려온 선수라 상한이 지금 시장 최저 영입가 3,000입니다…`, 실입금 **7,200 → 10,200(+3,000)**, 이적시장 열고 같은 전력 최저 영입 3,000 → **순차익 0**.
> **② [다국어] 영어 창단 확인 버튼 문구 일치** — 본문은 `[Back to cards]`를 안내하는데 버튼만 `Review the cards`였다. `js/i18n/v176-en.js`의 `카드 다시 보기`를 **`Back to cards`** 로. 실측 7개 언어(본문 대괄호 안내 = 실제 버튼): ko `카드 다시 보기` · en `Back to cards` · ja `カードを見直す` · zh-TW `再看卡片` · vi `Xem lại thẻ` · es `Volver a las cartas` · pt `Ver cartas de novo`.
> **③ [다국어] 캔버스 말풍선 다국어화** — 말풍선은 `ctx.fillText`로 직접 그려 DOM 번역(MutationObserver)을 거치지 않아 영어·스페인어 경기에서도 `⚡ 스루패스!`·`뒷공간!`이 한국어로 떴다. `drawBubble()`·겹침 계산이 그리기 직전 **`bubbleSay(b)`** 로 `v180Txt()` 사전을 찾게 했고(원문은 중복 잠금·비교 키로 그대로 유지, 언어가 바뀌면 다시 번역), 사전에 없던 **9종**(`↩ 안전한 패스`·`⚡ 혼전 슛!`·`✋ 바깥 밖으로!`·`😱 놓칤다!`·`😵 볼 흘림!`·`😵 첫 터치 흘림!`·`🧱 걷어냄!`·`💥 막힌다!`·`🥾 앞으로 걷어낸다!`)을 **6개 언어**로 채웠다(`js/i18n/v184-tags.js` 신규). 실측 en·es 실경기 말풍선 표본 60종 **한글 0**.
> **④ [다국어] 상황 배너 로마자 제거** — `Little Koneokik`(리틀 코너킥) · `Cha Do Hun Deukjeom`(차도훈 득점)의 원인은 배너를 **`<팀> 코너킥`·`<선수> 득점`처럼 이름에 한국어 낱말을 붙여** 만든 것 — 사전·패턴이 없으니 IA가 문장 전체를 로마자로 폴백했다. **이름이 붙는 조립 문구 20개 패턴**을 6개 언어로 등록(코너킥·프리킥·간접 프리킥·스로인·골킥·페널티킥(직접 차기)·득점·실점·오프사이드·선방·쳐내기·퇴장(우리/상대 10명)·선수 교체 `아웃 ↔ 인`·윙어 침투·`N명이 라인 뒤로`·`…완료`·`N초`)해 **이름만 번역·표기**되고 나머지는 각 언어로 쓴다. 낱말 사전도 보강: `직접 슛`·`마지막 승부수`·`모멘텀 +25`·`설전 승리 모멘텀 +10`·`후반 시작`·`우리 키퍼 방어`·`프리킥 크로스`·`빠른 역습`·`골키퍼 공격 가담!`·`아웃`/`인`·`박스로`·`짧은 재개`·`코너킥`·`크로스 준비`·`전원 수비`. 기계번역 오역도 함께 교정: `퇴장!`(Exit! → Sent off!) · `박스로 크로스`(cross with box → cross into the box) · `짧은 재개`(short resume=이력서 → short restart) · `코너킥`(Corners → Corner kick). 실측 en 표본 12종·es 13종 **한글 0 · 로마자 음차 0** (`Corners Corner for Sancheong` → `Corner kick · Corner for Sancheong`, `GOAL! Little · Cha Do-hoon scores`).
> **⑤ [표시] 홈·로비 라벨 잘림 마무리 (`css/v184.css`)** — 한국어는 그대로 두고 **비한국어에서만** 글자를 살짝 줄이고 긴 요약을 두 줄 허용: `.lb-mini` 퀵버튼 8.2px · `.lb-tile .lb-ttl` 9.6px · `.lb-tile .lb-sub` 두 줄(1.16) · `.lb-scout` 7.4px · `.lb-tc em` 두 줄. 실측 844×390 잘림(ko 기준선 0): **es 5→0 · vi 10→0 · pt 8→0 · en 2→0 · ja·zh-TW 0**.
> **⑥ [UI] 잠긴 전술 카드도 능력을 읽고 해금한다** — `deckModal()`의 잠금 행이 설명 줄을 `🔒 잠금 — 해금하면 덱에 넣을 수 있습니다`로 **덮어** 카드 효과를 볼 수 없었다. 이제 **카드 설명을 그대로** 보여 주고 잠금은 **이름 옆 작은 `🔒 잠금` 배지**와 우측 **[6,000 해금]** 버튼으로만 표시한다. 카드 이름 줄에 **지속시간**(`M 30 · 28초`)도 함께 적었다(보유 카드 포함). 실측 7개 언어: 27행 중 잠금 24행 전부 설명 노출 · 배지 · 해금 버튼, 비한국어 설명에 한글/로마자 잔여 0.
> **검증** — `scripts/v184_check.py` (로컬 웹서버 + 헤드리스 크로미움 · **844×390 실클릭**, 섹션별 실행): **A** 버전·캐시(쿼리 **309곳** `?v=184&b=215` · 옛 쿼리 0 · CACHE `dot-soccer-v184-20261215-1` · css/v184.css · 사전 · manifest · `DS.VER` v184) **B** js 문법 0 · 부팅 콘솔 0 · 404 0 **C** 타이틀·상단바 v184 **D** 방출 상한 7건 전부(창단 직후 미오픈 · 전원 상한 · 실클릭 입금 일치 · 순차익 0) **E** 창단 확인 버튼 7개 언어 **F** 카드 덱 7개 언어 **G** 로비 잘림 7개 언어 **H** 실경기 90분 → 결과서(2:0, v183 계측 5,105프레임 회귀 없음) **I** 실경기 en/es 배너·말풍선. **섹션별 실행 합계 63 PASS / 0 FAIL**(같은 항목의 Z 콘솔·404 검사가 실행마다 함께 돌아 중복 포함) — **콘솔 0 · 404 0**. 스크린샷 `/workspace/downloads/v184/`.
> **라이브 확인(배포 후 · `scripts/v184_live.py`)** — 실제 Pages(`?v=184&b=215`) 844×390 실클릭 **8 PASS / 0 FAIL**: `DS.VER` v184 · 영어 창단 확인 본문 `[Back to cards]` = 실제 버튼 · 영어 실경기 상황 배너 8종·캔버스 말풍선 60종 **한글 0 · 로마자 음차 0** · 잠긴 전술 카드 en/es 각 24행 설명 노출(`🔒 Locked`/`🔒 Bloqueada` + `6,000 Unlock`/`Desbloquear`) · 콘솔 0 · 404 0.
> **배포** — 커밋 **`d4b8f9c0`**(본체) → **`51e56947`**(잠금 배지 번역 보정 · 라이브 확인 스크립트 · HANDOFF). Pages **built**. **라이브 md5 = 로컬 md5** (`index.html` f5054d76 · `js/match.js` c4d0fb0a · `js/game.js` 04a08238 · `sw.js` 75522051 · `js/i18n/v184-tags.js` 1876d23d · `css/v184.css` fe42a26e).
> **바뀐 파일** — `js/game.js`(①`mktRebuyCapOf` · ⑥`deckModal` 잠금 행·지속시간) · `js/match.js`(③`bubbleSay` · `drawBubble` · 겹침 계산) · `js/i18n/v184-tags.js`(신규 · 6개 언어 사전 + 패턴 20종) · `js/i18n/v176-en.js`(② 한 줄) · `css/v184.css`(신규) · `scripts/v184_check.py`·`v184_i18n_audit.py`·`v184_push.py`(신규) · `index.html`(쿼리 309곳 · css·사전 2줄) · `sw.js`(CACHE `dot-soccer-v184-20261215-1` · 프리캐시 2줄) · `manifest.webmanifest` · `HANDOFF.md`. **세이브 필드 추가 없음** — v183 이하 세이브 그대로 호환. 되돌리기: `css/v184.css`·`v184-tags.js` 링크 제거 + `mktRebuyCapOf`의 `ensureMarket()` 3줄 + 잠금 행을 예전 `T('잠금 — 해금하면 덱에 넣을 수 있습니다')` 한 줄로.
> **남은 후보(보고만)** — ⑴ 중계 피드(`say()`) 문장 6종이 아직 로마자로 떨어진다(` — 공을 제대로 처리하지 못합니다!` · `쳐낸 공이 골라인 뒤로 흐릅니다 — 코너킥!` · `태클에 맞은 공이…` · `흐른 공을 그대로 때립니다!` · `🧱 수비가 공을 걷어내지만…`) — 배너·말풍선과 달리 문장 앞에 선수 이름+조사가 붙어 패턴화가 필요. ⑵ 이적시장이 **마감**인데 매물이 다 팔려 비어 있는 드문 상태에서는 상한이 0(그 순간엔 영입 자체가 잠겨 있어 즉시 차익은 없음) — 다음 창 매물까지 상한에 쓰는 것은 밸런스 판단이라 손대지 않았다.

> **[v183]** 기준 **v183 (`?v=183&b=214`)** — **⚽ 경기력 2차: 레스트 디펜스 · 풀백 실제 추월 · 크로스 전 박스 선진입 · 패스 마중/지원 유지/출발 지터 · 슛 각도** (2026-12-15)
> 호진 지시: **"응 그렇게 해"** (14:23 — v181 다국어 → v182 버그 4건 → **경기력 2차**). 가로(`844×390`) 풀타임 피드백 그대로: *"선수들이 슬롯 따라 함께 이동하는 토큰처럼 보여요 · 움직임 5.5/10"*. **판정(xG·확률·트래핑·체력 곡선·경제 수치)은 한 줄도 건드리지 않았다** — 목표 좌표·이동 속도·문구만. 작업 기준 `origin/main` = **`97025ebc`(v182 최종본)**. `git clone` 413 때문에 v180 작업본을 원격 트리 **2,754블롭**과 해시 대조(불일치 0)한 뒤 그 위에서 시작했다.
> **① 레스트 디펜스 — CB 2 + DM 1은 하프라인 뒤에 남는다** — `v183Anchors()`(CB 2명 + DM, 없으면 가장 깊은 CM)와 `v183RestY()`. 공 진행도 **0.42**를 넘으면 1·2·3번째 앵커의 전진을 **0.40 / 0.47 / 0.56**(공보다 항상 0.05 뒤)로 잠그고, **`v183LatePass()`가 v143 박스 슬롯·v145b 최전방 테더 뒤에서 다시 적용**한다(다른 시스템이 덮어써도 살아남게). 실측 24경기: 공격 중 하프라인 뒤 인원 **5.83명**(v182 6.10) · 최소 0.67명(0.50) · 2명 미만 프레임 **2.1%**(2.4%). 3-3-1-3D 처럼 전원이 올라가던 대형에서도 앵커 3명이 남는다.
> **② 풀백 실제 추월 — 영역 클램프를 우회해 터치라인 레인으로 앞질러 달린다** — 원인은 수비수 존 클램프(`p.ty = clamp(ty, a.y - z.fwd - 8, …)`)였다. v183은 **최종 패스에서 클램프를 넘어** 같은 쪽 풀백/윙백을 `x=3.4/96.6` 레인, `공 y + 5~10.5유닛`으로 보내고 **1.30배 속도**(`v183OvAt`)로 달린다. 5초 유지(`v183OvT`) — 공이 한 번 돌아도 추월이 끊기지 않는다. 윙어는 같은 쪽 풀백이 추월 주자로 뛰면 **하프스페이스로 접힌다**(`v183MateOverlap` · `V183.ovWrap`). 실측: 추월 목표 **2,815회/경기**(공보다 평균 +5.6유닛 앞) · 같은 쪽 풀백이 공보다 앞선 프레임 **8.2%** · 최대 **+12.4유닛** · 공-풀백 거리 **−36.3 → −22.7유닛**.
> **③ 크로스 준비 국면 박스 선진입** — 최종 3분의 1 측면(진행도 0.62 이상 · `|x|>24`)이 열리면 박스 슬롯 공격수 **2명**이 니어/파 포스트(깊이 16.7~17.2유닛)로 3초 유지 침투(`v183BoxT`). 실측: 크로스 준비 국면 박스 인원 평균 **0.235명**(v182 0.108) · 최대 **2.17명**(1.21) · 크로스 순간 박스 인원 평균 **0.27**(0) · **크로스에 박스 2명 이상 9.4%**(0%).
> **④ 패스 마중 + 패스 후 지원 유지 + 출발 지터** — 리시버는 공 오는 쪽으로 **1.5~2.5유닛** 마중(실측 평균 2.5 · 3,000회/경기). 패서(CM·DM·WB·FW)는 슬롯으로 곧장 복귀하지 않고 **1.2~1.8초** 전방 지원 자리를 지킨다(6,739프레임/경기 · 100여 회). 공수 전환 순간 선수 ID 해시로 **0.08~0.32초**(평균 0.21초 · 경기당 7회 전환 × 10명) 출발 시차를 주고 그동안 속도 0.62배 — 22명이 같이 출발하는 동기화를 없앤다.
> **⑤ 슈팅 시 수비수 좁히기 + 골키퍼 각도 전진** — 상대가 슈팅 각(진행도 0.58 · 골문 25유닛)에 들어오면 슛 차단선에 가장 가까운 수비수 1명(프레스 제외)이 **차단선 3.2~5유닛 앞**으로 좁혀들고 1.16배로 붙는다(경기당 34회). GK는 골라인에 붙어 있지 않고 **최대 7.6유닛(1.6유닛 추가 전진)**까지 나와 각도를 좁힌 뒤 복귀(경기당 400프레임). **xG·골 판정은 그대로 — 위치만.**
> **⑥ 문구 싱크 — 깊은 지역 스루패스는 '전진 패스'** — 호진 제보 *"볼은 골키퍼 앞인데 '스루패스' 표시"*. `kickPass`의 through 문구·중계를 **진행도 0.46 이상**에서만 '스루패스'로 쓰고, 그보다 깊으면 `⚡ 전진 패스!`(6개 언어 사전 `js/i18n/v183-tags.js` 신규). 실측 깊은 지역 전진 패스 문구 6.5회/경기.
> **검증** — `scripts/v183_check.py` **28 PASS / 0 FAIL** (로컬 웹서버 + 헤드리스 크로미움 · **844×390 실클릭**): **A** 버전·캐시(쿼리 **307곳** `?v=183&b=214` · 옛 쿼리 0 · CACHE `dot-soccer-v183-20261215-1` · v183 사전 index+sw · manifest) **B** js 문법 0 · 부팅 콘솔 0 · 404 0 **C** 타이틀·상단바 v183 **D** 실경기 ×1/×2 관전(레스트·추월·박스·마중·지원 유지·지터·슛 차단·GK 전진 전부 발동) **E** 90분 → 결과서 **F** 6개 언어 사전 **Z** 콘솔 0 · 404 0. 스크린샷 `/workspace/downloads/v183/v183-*.png`.
> **밸런스 회귀 검증** — `scripts/v183_sim.py` **같은 시드 24경기 페어드**(v182 동작 = V183 off ↔ v183): 득점 **1.875 → 2.125**(차 **+0.25 ± 0.26**) · 슈팅 **6.13 → 7.13**(+1.00 ± 0.73) · xG **2.31 → 2.62**(+0.31 ± 0.32) · 점유 **50.2 → 47.5%** · 체력 평균 **35.9 → 35.4**(최저 −0.66 ± 0.33). 전부 1σ 안(슈팅만 1.4σ) — **회귀 아님**. 시도 중 박스 러너를 3명·깊이 10유닛까지 올리고 최전방을 계속 높게 세우면 득점이 **+1.5골**까지 튀어(수비 라인이 박스를 못 따라옴) 러너 2명·깊이 16.7유닛·최전방 전진 유지 off 로 되돌렸다. 그 이상은 밸런스가 깨져서 **v184 후보**로 남긴다.
> **라이브 확인(배포 후)** — `scripts/v183_live.py` 로 실제 Pages(`?v=183&b=214`)에서 844×390 실클릭 창단→킥오프→×2 관전: `DS.VER` v183 · **콘솔 0 · 404 0** · 26분 진행 중 레스트 최소 **3명(이탈 0%)** · 추월 앞선 프레임 **9.2% · 최대 +34.6유닛** · 박스 러너 358회 · 마중 2.5유닛 · 지원 유지 1,714프레임 · 지터 6회 · 슛 차단 23회 · GK 7.6유닛. 커밋 **`08ec0ce0`** · Pages `built` · **라이브 md5 = 로컬 md5** (`index.html` 9f904e65 · `js/match.js` 6e399623 · `sw.js` 23973684 · `v183-tags.js` 4a683c99).
> **바뀐 파일** — `js/match.js`(V183 엔진 약 380줄: `v183Anchors/RestY/RestApply/OverlapAt/BoxAt/BoxApply/CrossPrep/LatePass/PostPass/LagOf/React/GuardOf/ShotGuard/AtkShape/CrossBox/Sample/Tick` + 호출부 9곳 + `M.v183()`·`M.qaV183()` QA 훅) · `js/i18n/v183-tags.js`(신규 · 6개 언어) · `scripts/v183_sim.py`·`v183_check.py`·`v183_sync.py`·`v183_diag.py`·`v183_syntax.py`·`v183_push.py`(신규) · `index.html`(쿼리 307곳 · v183 사전 1줄) · `sw.js`(CACHE `dot-soccer-v183-20261215-1` · 프리캐시 1줄) · `manifest.webmanifest`(start_url) · `HANDOFF.md`. **세이브 필드 추가 없음** — v182 이하 세이브 그대로 호환. 되돌리기: `DS.Match.qaV183(false)` 한 줄, 또는 축별 `V183.rest/overlap/box/meet/hold/jitter/shot/gk/say` 개별 off(밸런스 A/B 하네스가 이 스위치를 쓴다).

> **[v182]** 기준 **v182 (`?v=182&b=213`)** — **🔧 버그 4건: 방출 차익 · 음수 표기 · 하프타임 클릭 잠금 · 버전 표기** (2026-12-15)
> 호진 지시: **"응 그렇게 해"** (14:23 — `v181` 다음에 버그 4건, 그다음 경기력 2차) — v181 라이브 실플레이에서 나온 4건만 고쳤다. **경기력(v180)·다국어 문구(v181) 코드는 손대지 않았다**(새 문자열 번역만 v182 사전 6개 추가). 작업 기준 `origin/main` = **`597b1e0`(v181)** — 로컬 `index.html` md5 `c734762d88e4ddf79b43577ba28099fd` = v181 라이브 값 일치 확인 후 시작.
> **① [경제] 방출·내놓기·빅클럽 오퍼 차익 구멍 차단 — 무료로 데려온 선수는 "지금 시장 최저 영입가"가 상한** — 호진 제보: *"창단 DM(OVR 53) 방출 +4,000 → 이적시장 RB(OVR 61) 2,550 영입 = 순차익 +1,450, 유소년 무료 콜업까지 겹치면 자금 증식"*. 원인은 **방출 보상(시장가 92%)이 '같은 전력을 다시 사는 값'보다 컸던 것** — v176·v177 은 *영입가*가 있는 선수만 상한을 걸어, 창단 드래프트·유소년 콜업·아카데미 보충처럼 **공짜로 온 선수는 상한이 없었다**. `mktRebuyCapOf(p)`(이적시장 매물 중 **OVR ≥ 내 선수** 의 최저 실구매가, 할인 반영) + `freeSaleCapOf(p)`(영입가 없는 선수 전용) 를 신설해 `releaseFeeOf`·`listFeeOf`·`offerFeeOf` 세 경로에 같은 상한을 건다. 같은 전력 이상 매물이 하나도 없으면(대체 선수를 살 수 없으면) 상한 없음 = 종전 92% 유지 → **비싼 선수의 값이 뭉개지지 않는다**. 방출 확인창에 `무료로 데려온 선수라 상한이 지금 시장 최저 영입가 N입니다 — 방출하고 같은 전력을 다시 사면 차익이 남지 않습니다.` 한 줄. **v168c 유망주 방출 잠금 · v176/v177 영입가 상한 가드는 그대로.** 실측: 창단 18명 전원 상한 적용(예 OVR 62 · 시장가 5,000 → 방출 **3,150**), 방출 실입금 **3,150 = 화면 금액**(7,200→10,350), **방출→영입 순차익 최대 0**(n=18). ※ 부작용: 시장에 싼 고OVR 매물이 있으면 방출 회수가 그 값으로 제한된다(예 10,450 → 3,150). 시장 나이·등급 곡선 자체를 손대는 것은 밸런스 변경이라 **v183 후보로 보고만** 한다.
> **② [표기] `다음 카드까지 -22M` → `다음 카드까지 22M · 최소 30M`** — 호진 제보 *"음수 표기 반복"*. 실제 계산은 음수가 아니었고(가지고 있는 모멘텀이 최소 코스트보다 낮을 때만 그 줄이 뜬다), 숫자 앞 **`-` 가 구분자('약')였는데 마이너스로 읽혔다**(모멘텀 9 → `-21M`). 숫자 앞 기호를 없애고 `Math.max(0, Math.round(next − momentum))` 하한을 걸었다. 실측: 모멘텀 9 → `다음 카드까지 21M · 최소 30M`, 음수(−) 표기 0, en `Until next card 21M · min 30M`(사전 패턴 추가).
> **③ [경기] 하프타임 창 뒤 클릭 잠금 + 체력 표기 일치 + 로비 팝업 겹침 차단** — 호진 제보 *"하프타임 다이얼로그 뒤에서 전술 변경 가능, 체력 표기 비정상"*. ⑴ **클릭 잠금**: `#m-overlay.on`(추천서·교체창)이 떠 있는 동안 문서 캡처 단계에서 **창 밖 클릭을 전부 차단**하고(`pointerdown`·`click`), `body.v182-mdlg` 로 뒤쪽 지시 줄·카드·배속에 `pointer-events:none` 을 한 번 더 건다(팀 토크 시트 `#modal` 은 창 안에서 열리므로 통과). ⑵ **체력 표기**: 엔진은 45분에 체력을 +4~11 회복시키는데 경기가 멈춰 HUD 가 갱신되지 않아 **사이드바 64% vs 추천서 75%** 로 같은 순간의 체력이 두 값이었다 → 창을 열 때 `v182SyncHud()` 로 사이드바를 그 자리에서 다시 그린다. 추천서·교체창·HUD 체력을 `v182Stam()`(0~100 정수 · NaN 가드) 한 곳으로 모았다. ⑶ **겹침**: 로비 팝업(오프닝 4컷 · 비서 첫 브리핑)이 경기 화면·하프타임 창 **위로 내려오던 것**을 막았다 — 예전 가드는 `#app.in-match` 를 봤는데 실제 클래스는 `body.in-match` 라 **한 번도 걸리지 않았다**. 이제 경기 중이면 미뤄 두고 로비로 돌아오면 다시 띄운다. 실측: 추천서 **74% = 사이드바 74%**(3명 전부 일치) · 체력 0~100 범위(11명) · 지시/교체/카드/배속 `elementFromPoint` 전부 창·패널 · 실제 클릭에도 전술·교체 변화 0 · 오프닝 겹침 0.
> **④ [표시] 화면에 빌드 버전 `v182`** — 호진 제보 *"버전 표기가 없어 최신 빌드인지 모른다"*. `index.html` 의 `game.js?v=182&b=213` 쿼리를 그대로 읽는 `DS.VER`(`buildVer()`)를 만들어 **타이틀 좌상단**과 **로비 상단바 구단명 옆**에 `v182` 를 아주 작게(9px·8px, 투명도 낮게) 적는다. **버전을 올릴 때 `index.html` 쿼리만 바꾸면 자동 반영** — 따로 손댈 곳이 없다. 실측: 타이틀 `#ds-ver` = `v182`(x9 y7) · 상단바 `.tb-ver` = `v182`.
> **검증** — `scripts/v182_check.py` **33 PASS / 0 FAIL** (로컬 웹서버 + 헤드리스 크로미움 · **844×390 실클릭** · 섹션별 실행): **A** 버전·캐시(쿼리 **306곳** `?v=182&b=213` · 옛 쿼리 0 · CACHE `dot-soccer-v182-20261215-1` · css/v182.css · 사전 6개 · `DS.VER` v182) **B** js 문법 0 · 부팅 콘솔 0 · 404 0 **C** 타이틀·상단바 v182 **D** 방출 상한(18명 전원 · 위반 0 · 실클릭 입금 일치 · 순차익 0) **E** 모멘텀 안내(음수 0 · 새 문구 · en) **F** 하프타임(체력 일치 · 0~100 · 전 버튼 차단 · 실클릭 무변화 · 오프닝 겹침 0) **G** 실경기 90분 → 결과서 **Z** 콘솔 0 · 404 0. 스크린샷 `/workspace/downloads/v182/v182-*.png`.
> **바뀐 파일** — `js/game.js`(①②③④ + `mktRebuyCapOf`·`freeSaleCapOf`·`v182SyncHud`·`v182Stam` 호출부·`buildVer`·`DS.game.v182` QA 훅) · `js/match.js`(③ `v182Stam`) · `css/v182.css`(신규) · `js/i18n/v182-{en,ja,zhtw,vi,es,pt}.js`(신규 · 새 문구 3종) · `scripts/v182_check.py`·`v182_push.py`·`v182_diag.py`·`v182_econ.py`·`v182_smoke.py`(신규) · `index.html`(쿼리 306곳 · v182 css · 사전 6줄 · `#ds-ver`) · `sw.js`(CACHE `dot-soccer-v182-20261215-1` · 프리캐시 7줄) · `HANDOFF.md`. **세이브 필드 추가 없음** — v181 이하 세이브 호환. 되돌리기: v182 css·사전 링크 제거 + `freeSaleCapOf` 세 호출부를 `0` 으로.

> **[v181]** 기준 **v181 (`?v=181&b=212`)** — **🌐 7개 언어 번역·로마자·오역·잘림 일괄 수정** (2026-12-15)
> 호진 지시: **"응 수정"** — v180 다국어 전수 점검(`downloads/i18n-check/REPORT-i18n-v180.md`, 7개 언어 446화면)에서 나온 **P1 6건 + P2 8묶음**을 v181 로. **게임 로직·밸런스·세이브 데이터는 한 줄도 건드리지 않았다**(다국어 사전·문구 조립부·표시 CSS만). 작업 기준 `origin/main` = **`0610c1af`(v180)**.
> **① [P1-1] zh-TW 사전 146키 사장 → 부활** — `I.merge('zhtw')` 로 병합하던 `v168·v169b·v173·v174·v175·v176-zhtw.js` 6개 + `v180-tags.js` zh 블록 + `patx-zhtw.js` 사본 1곳, 총 **8곳을 `'zh-TW'`** 로 고쳤다. 중문 화면에서 영어로 뜨던 드래프트·전술카드·v180 태그가 중문으로 돌아왔다(실측 `translate('⚡ 침투')` → **⚡ 前插**, 영어 폴백 32종 → 5종).
> **② [P1-2] 창단 2/3 제목 한 문장화 + 구단명 기본값·추천 칩** — `감독님, 우리 <b>구단</b>을 창단합니다` 를 **한 문장 키**로 옮겨 6개 언어가 온전히 번역된다(en `Director, we are founding our <b>club</b>` · ja `監督、私たちのクラブを創設します` · es `Entrenador, vamos a fundar nuestro club`). 입력칸 기본값·추천 칩·placeholder 도 현재 언어로(`fdNameLocalized()`), 킷 색 aria-label 은 패턴(`유니폼 색 #…` → `Shirt colour #…`)으로 로마자 0. 창단 대사의 감독 이름도 로마자로(`Kim Dusik`).
> **③ [P1-3] 경기 중계 8종 + 코너킥 미션** — `사이드 전환! {이름}이 압박을 벗겨 …` · `사이드 전환 적중/성공` · `간결하게 연결` · `킥오프 패스로 경기를 엽니다` · `발재간으로 수비를 뚫습니다` · `개인기로 한 명을 제칩니다` · `페인트 후 가속` · `패스를 읽고 차단` · `공을 지키고 있습니다` · `측면 크로스` · `정확한 전진 패스` + `전반 안에 코너킥 N개를 얻으세요 (모멘텀 +N)` · 원투 패스 · 수비 라인 뒤 수신 · 빠른 역습 을 **6개 언어 패턴**으로 추가(`js/i18n/v181-*.js`). 실측 en `↔ Switch! … swings it to …` · ja `↔ サイドチェンジ! …`.
> **④ [P1-4] 승급 토스트** — `🎫 승급 자격 획득 — {이름} → 은 · 감독실에서 8,000로 계약하세요` 를 두 패턴으로 쪼개 6개 언어 번역(en `Promotion eligible — Doosik Kim → Silver` / `sign it in the manager office for 8,000`).
> **⑤ [P1-5] v178~v180 en 전용 210키 → 5개 언어** — 시즌 결산 시트·승급 블록·창단 확인 시트(제목·버튼 포함)를 ja·zh-TW·vi·es·pt 사전에 **완역**했고, `잔류` 오역(`残り/殘差/residual/dư`)을 **残留/留在原級/Permanência/Ở lại hạng** 로 교정. v179-en 의 구조 패턴(`시즌 N 결산`·`N부 최종 N위`·`승점 N`·`N관왕`·`명성 +N`·`N골/N도움`·`N부 → N부` 등 19종)도 5개 언어로 확장. plus **T() 로 그려지던 52키**(창단 확인 제목/버튼·코치진·감독 배치·초기화 경고 등)도 5개 언어로 채워 영어 폴백을 없앴다.
> **⑥ [P1-6] 금화(광고 보상) 시트 완역** — `<b>` 로 쪼개져 로마자로 떨어지던 안내문·버튼을 **문장 단위 키**로 조립(`adSheet()` 재작성). en `Ad reward — gold ×3 · condition ×3 (per day)` · `Watch ad · grant 500 (3/3)` · es `Recompensa — oro ×3 · forma ×3 (por día)`.
> **⑦ [P2] 로마자·오역·표기** — 공용 로마자 59종(유니폼 색·예) 꼬마일레븐 FC·공격 성향 4종·`OVR N 합류/제외`·`시즌 1~3`·`최소 30M`·`득점 없음`·`30일 감독 패스로 3칸`·`FA컵 우승 상금`·`상점에서 해금`·`1회 결제/계정 귀속`·상성 가이드 문단·클럽 오피스 스킨 안내) 전수 번역. 기계번역 오역 교정: `문장`→Crest/Escudo/エンブレム/隊徽, `호각`→Even/互角/勢均力敵, `수문장(GK)`→Goalkeeper/Portero(GK)+`수문장 집중 코스`→GK強化コース/守門員強化課程, `뒷공간`→space behind, `광고 보상`→Ad reward, `강이든`→Kang I-deun(カン・イデゥン), `PO 결승`(es `orden de compra`·zh `採購訂單` 제거) → PO Final, **창작 구단명 56종은 영문 표기로 통일**(`대구 열매` `bacalhau`/`鱈魚果`/`trái cây cá tuyết` → `Daegu Berry`, `별빛 레인저스` → `Starlight Rangers`), `폴스 나인/원 볼란치/게겐프레싱/Everytime` 교정, 서수 `1th`→`1st/2nd/3rd`(`ordN()`).
> **⑦-2 [P2] 문구-동작 일치** — 창단 확인 본문이 안내하는 버튼 이름과 실제 버튼을 맞췄다(es `[Volver a las cartas]` ↔ `Volver a las cartas` · zh `[再看卡片]` ↔ `再看卡片` · pt `[Ver cartas de novo]` ↔ `Ver cartas de novo`). ja·vi 는 이미 일치.
> **⑧ [P2] 잘림 완화(`css/v181.css`)** — (v181b) 유소년 액션 바가 es·pt 의 긴 라벨로 **두 줄로 늘어나 카드 마지막 줄을 39px 덮던 것**을 한 줄 고정 + 글자 7.5px 로 줄여 겹침 **5px** 로. 액션 바 바탕도 불투명(카드 글자 비침 0). 실측 카드 하단 330 · 바 상단 325.
> **⑧-1 [P2] 잘림 완화(`css/v181.css`)** — 비서실 역할+가격 두 줄, 유소년 카드 하단 여백(비한국어 78px), 스쿼드 감독 strip 두 줄, 경기 HUD 라벨 단어 중간 절단 금지, 창단 확인 마지막 행 여백, 비한국어 로스터 열 폭 130px. 실측 잘림 요소 en 74→55 · ja 79→59 · zh-TW 48→40 · vi 86→68 · es 101→78 · pt 97→75(ko 기준선 116 대비).
> **검증** — `scripts/v181_check.py` **31 PASS / 0 FAIL**(844×390 실클릭 · 헤드리스 크로미움): **A** 버전·캐시(쿼리 **299곳** `?v=181&b=212` · 옛 쿼리 0 · CACHE `dot-soccer-v181-20261215-1` · 사전 6개) **B** js 문법 0 · 부팅 콘솔 0 · 404 0 **C** zh-TW 146키 부활(⚡ 前插) **D** 창단 2/3 제목·기본값·킷 aria 3개 언어 **E** 금화 시트 es 완역 **F** 중계·미션·승급 토스트 en/ja **G** 시즌 결산 5개 언어 **H** 번역 누락 문장 0~1건(이름 제외). 전수 재점검(`i18n_sweep181.py` 6개 언어 59화면 + `i18n_review181.py`): **로마자 잔존 문장 en 123→19 · ja 119→25 · zh-TW 118→22 · vi 128→24 · es 120→16 · pt 121→25**(남은 것은 선수·구단 고유명 표기), **영어 폴백 en 0 / ja 14→2 / zh-TW 32→5 / vi 14→3 / es 14→2 / pt 14→3**, **한글 노출 0**(7개 언어). 스크린샷 `/workspace/downloads/v181-sweep/{lang}/`(59장×6) · `/workspace/downloads/v181/`.
> **바뀐 파일** — `js/i18n/v181-{en,ja,zhtw,vi,es,pt}.js`(신규 · 6개 언어 사전 454키 + 패턴 73종) · `js/i18n/v168·v169b·v173·v174·v175·v176-zhtw.js`·`v180-tags.js`·`patx-zhtw.js`(zh-TW 코드) · `js/game.js`(창단 제목·대사·구단명·금화 시트·상성 문단·스킨 안내·FA컵 상금·서수·유소년 이적료 표기) · `css/v181.css`(신규) · `scripts/v181_check.py`(신규) · `scripts/v181_push.py`(신규) · `index.html`(쿼리 299곳 · css/사전 7줄) · `sw.js`(CACHE `dot-soccer-v181-20261215-1` · 프리캐시 7줄) · `manifest.webmanifest` · `HANDOFF.md`. **세이브 필드 추가 없음** — v180 이하 세이브 그대로 호환. 되돌리려면 `index.html` 의 `v181` 줄 7개와 `css/v181.css` 링크만 빼면 된다(로직 변경 없음).

> **[v180]** 기준 **v180 (`?v=180&b=211`)** — **⚽ 경기력 체감 UP: '살아 움직이는 11명' (포지션·연쇄콤보·완급·시각화)** (2026-12-15)
> 호진 지시: **"바둑알이지만 정말 축구를 만들고 싶어"** · **"시안은 안해도 돼"**. 다른 AI들이 올린 움직임 아이디어 5묶음 중 살아남은 1~5번을 하나로 묶었다. **승률·득점·체력 밸런스는 건드리지 않았다** — 트래핑 실수·세컨볼 판정·v82 앵커 스프링·체력 소모 곡선·경제 수치 전부 그대로. 작업 기준 `origin/main` = **`fe91c4d4`(v179)** (`git clone` 이 저장소 크기 때문에 HTTP 413 으로 실패해, v179 작업본을 원격 트리 2,730블롭과 해시 대조(불일치 0)한 뒤 그 위에서 시작했다).
> **① 완급 대비(조깅 ↔ 번개 스프린트) + 리드 패스** — 공에서 30유닛 밖에서 **제자리(목표까지 9유닛 이내)** 인 선수는 `0.74×0.94 ≈ 0.70배` 조깅, 연쇄 런이 걸린 선수는 `1.36배`(activeNow 1.08 과 곱해 ≈1.47) 로 **번개처럼** 달린다. 패스는 성공 판정(v130good)을 그대로 둔 채 **리시버 속도×비행시간×0.55(최대 4.4유닛)** 만큼 **앞공간으로 리드**하고, 리시버도 그 지점으로 0.42초 먼저 출발한다. 리드 지점 3.4유닛 안에 상대가 있으면 발밑으로 그대로(연결률 보호). 실측 리드 패스 **44.9회/경기 · 평균 2.7~2.9유닛**.
> **② 선수 ID 고정 성향 + 역할 연쇄 콤보(Chain Trigger)** — 같은 포지션 두 명도 `선수 ID 해시`로 뽑은 고정 오프셋(선호 레인 ±3.1 · 전진 성향 ±2.6+발빠름 보정)으로 **다른 높이·다른 레인**에 선다(매 프레임 난수 아님 = '습관 있는 11명'). 연쇄 콤보 5종: `폴스나인(또는 내려온 CF)` → 양쪽 윙어 동시 대각선 침투 · `인버티드 윙어 컷인` → 같은 쪽 풀백/윙백 터치라인 오버랩 · `타겟 롱볼` → B2B·메짤라 박스 앞 세컨볼 쇄도 · `레지스타/BPD 빌드업` → 반대편 윙어 전환 로빙(6초 창, 전환 패스 가중 +14) · `4-4-2 투톱 교차`(한 명 체크인 ↔ 한 명 라인 뒤). **롤이 없는 창단 기본 선수단에서도 보이도록** CF·CM·DM·CB·공중볼 수신 같은 조건으로 폭을 넓혔다. 실측 24경기 평균: 폴스나인 **5.2** · 인버티드 **4.3** · 타겟 **3.4** · 레지스타 **5.6** 회/경기(연쇄 런 30.8 · 오버랩 4.3 · 전환 5.6).
> **③ 볼 홀더 주변 패스 각 열기 + 주고 뛰기** — 볼 소유자 25유닛 안 동료는 목표점에 멈춰 서지 않고, **패스 선분(차단선)에 상대가 3.6유닛 안에 있으면 그 반대쪽으로 2.9유닛**, 아니면 좌우로 계속 흔들려(±1.6) 패스 각을 연다. 연쇄 런은 전부 `runTo` 로 실제 달리게 하고, 오버랩 주자는 `overlapT` 로 패스 가산(+16)을 그대로 받는다.
> **④ 공격↔수비 대형 변신 + 압박 군집** — 공격 시 윙은 터치라인(x=2.4/97.6)까지, CB는 폭 1.10배로 벌리고, 수비 시 백라인 폭 ×0.95 · 미드 ×0.95 로 더 좁힌다. 압박은 **가장 가까운 1명만 정면**, 2·3번째는 좌우 45도(수직 3.2유닛)에서 **삼각형으로 에워싼다**. 실측 대형: 공격 시 윙 최대 폭 **37.3**(|x−50|) vs 수비 백라인 폭 **68.9** — 공수 전환 때 대형이 눈에 띄게 접히고 펼쳐진다.
> **⑤ 0.8초 시각 피드백 + 1:1 페인트 (판정 무해)** — 오버랩·침투·전환·커버·라인 조작 순간 선수 **옆에 얇은 점선 화살표 + 짧은 태그**(`⚡ 침투` `↗ 오버랩` `🛡 커버` `↩ 컷인` `↔ 전환` `📏 라인!`), **0.8초 · 동시 최대 3개**(태그는 머리 위가 아니라 토큰 옆 = 이름표·말풍선과 안 겹침). 압박·라인 콜은 기존 배너로 `⚡ 압박!` / `📏 라인!`. 1:1 대치(상대 9유닛 안) 순간 0.6초 **좌우 페인트**(목표만 ±1.05유닛 흔들고 승부 판정은 그대로). 실측 태그 **52회/경기**(과밀 스킵 0~1회).
> **⑥ [P2] 감독 승급 블록 영어(en) 완역 (`js/i18n/v180-en.js` 신규)** — 호진 제보: 1부 승격 시즌 결산 시트의 승급 블록이 en 모드에서 로마자(`Gamdok Seunggeup Jagyeok` · `Dong → Eun` · `2Boo Seunggyeok Peulreiopeu Seungri` · `Gamdoksileseo Chegyeol` · `Deunggeup`). v179 사전에 이 블록 키가 아예 없던 것이 원인이라, 승급 라벨·이유·등급 이동·계약·전용 오라·`경기당 · 승격 첫 시즌 ×1.5` 를 한 파일에 모았다(`Manager promotion eligible` · `Bronze → Silver` · `Won the promotion playoff` · `Promotion contract` · `Sign it in the manager office` · `per match · first promoted season ×1.5`). ja·zhtw·vi·es·pt 는 같은 키가 없으면 en 으로 폴백(기존 IA 규칙) — 태그 사전(`js/i18n/v180-tags.js`)은 6개 언어 전부 넣었다.
> **검증** — `scripts/v180_check.py` **32 PASS / 0 FAIL** (로컬 웹서버 + 헤드리스 크로미움 · **844×390 실클릭** · 창단→킥오프→×1/×2 관전→스킵→결과서→영어 결산): **A** 버전·캐시(쿼리 **292곳** `?v=180&b=211` · 옛 쿼리 0 · CACHE `dot-soccer-v180-20261215-1` · 사전 2종 · 6개 언어 태그 키) **B** js 문법 0 · 부팅 콘솔/404 0 · v180 훅 **C** 실경기 2,094프레임: 태그 5회(그리기 192프레임) · 리드 패스 15회 · 연쇄 콤보(레지스타 1) · 런/전환 2 · 조깅 10,324 / 스프린트 367 프레임 · 공격 폭 45.1 vs 수비 폭 76.8 **D** 스크린샷 43장(844×390 · 390×844) **E** 스킵 90분 → 결과서 2:0 정상 **F** 영어 승격 결산: `Bronze → Silver` · `Promotion contract` · `Sign it in the manager office` 표시 · 로마자 0 · 한글 0 · 사전 미스 0 **Z** 콘솔 0 · 404 0.
> **밸런스 회귀 검증** — `scripts/v180_sim.py` 로 **같은 시드 24경기 × 2모드**(v179 동작 = V180 off, v180 = on) 페어드 비교: 득점 **2.08 → 1.79**(차 −0.29 ± 0.35) · 슈팅 **5.58 → 6.04**(+0.46 ± 0.70) · xG **2.06 → 2.12**(+0.06 ± 0.29) · 점유 **49.5 → 47.4%** · 총 이동거리 **2,028 → 2,046**(+18 ± 47) · 스프린트 프레임 **+1,280 ± 2,702**. **xG·슈팅은 동일~소폭 증가**, 득점 차이는 표준오차 안(0.8σ) — 회귀 아님. 축별 격리 실험(`DS_PICK=only_tempo/only_shape/…`)에서도 어느 한 축이 단독으로 득점을 떨어뜨리지 않았다(전부 노이즈 범위). **조깅 도입으로 총 이동거리는 −1%대**지만, 연쇄 런·오버랩·원투·전환 횟수와 스프린트 프레임이 크게 늘어 화면의 완급은 v179 보다 확실히 강하다.
> **바뀐 파일** — `js/match.js`(V180 엔진 1,100줄: 완급·성향·연쇄·리드패스·대형·태그·계측) · `js/i18n/v180-tags.js`(신규 · 6개 언어 태그) · `js/i18n/v180-en.js`(신규 · 감독 승급 블록) · `scripts/v180_check.py`·`v180_sim.py`·`v180_i18n_probe.py`·`v180_push.py`(신규) · `index.html`(쿼리 292곳 · 사전 2줄) · `sw.js`(CACHE `dot-soccer-v180-20261215-1` · 프리캐시 2줄) · `manifest.webmanifest`(start_url) · `HANDOFF.md`. **세이브 필드 추가 없음** — v179 이하 세이브 그대로 호환. 되돌리려면 `DS.Match.qaV180(false)` 한 줄(또는 V180 하위 축 `tempo/shape/lead/chain/press/paint` 개별 off).

> **[v179]** 기준 **v179 (`?v=179&b=210`)** — **🔧 4사이클 QA(`downloads/qa-cycle4/QA-report-v178.md`) P1 1건 · P2 3건 · P3 2건** (2026-12-15)
> 호진 지시: v178 실플레이 4사이클 QA에서 나온 **P1 1건**(정원 18/18 스왑 영입 시 [이 가격으로 도장] 버튼이 화면 아래로 잘려 무반응) · **P2 3건**(영어 시즌 결산 시트 전면 로마자 · 유소년 졸업 안내 문구-동작 불일치 · 컨디션 게이트 벤치 로테이션 반복 시 포지션 적성 붕괴) · **P3 2건**(유소년 카드 잠재값 가림 · 졸업 결정 1시즌 늦음)을 v179 로. **밸런스·시스템 수치는 한 줄도 건드리지 않았다**(컨디션 소모/회복량 · 주급 · 이적료 공식 · 유소년 이적료 0원 · 방출 92% · 전력 계산식 그대로). 작업 기준 `origin/main` = **`bf31fe8d`(v178)** — 로컬 `index.html` md5 `fa4a5354a57e750d05a84918cc9f6c27` = v178 라이브 값 일치 확인 후 시작.
> **① [P1] 협상 시트 CTA를 하단 고정 바로 (스왑 경로에서도 도장이 눌린다)** — v178 이 정원 18/18 경로에 넣은 `방출 예정 {이름} · +회수액 [바꾸기]` 줄 때문에 본문이 41px 길어져, 마지막 **[이 가격으로 도장]** 이 **y=372~406(뷰포트 390 밖)** 으로 밀렸고 잘린 경계의 `elementFromPoint` 가 시트 배경(`DIV.on`)을 돌려줘 **눌러도 무반응**이었다(빈자리 17/18 은 y=339~373 으로 정상 — 스왑에서만). `negoRender()` 의 CTA 4종(`[영입 제안]`·`[한 번 더 밀기]`/`[이 가격으로 도장]`·`[도장 찍고 …]`·`[취소]`·`[이적시장으로]`)을 **`setSheet(..., foot)` 의 `.sheet-foot`(불투명 바탕)** 로 옮겼다(`css/v179.css`). 실측: 스왑 경로에서 제안·도장 모두 **y=337~371 · `elementFromPoint`=BUTTON** · 실클릭 도장 → **7,200 + 1,650 − 4,750 = 4,100 정확** · 선수단 18명 유지.
> **② [P2-1] 영어 시즌 결산 시트 완역 (`js/i18n/v179-en.js` 신규)** — QA: `Sijeun 1 Gyeolsan` · `2Boo Choi Jong 20Wi` · `Seunggyeok Peulreiopeu 3~6Wi · 4Kang → Gyeolseung` · `Sunwi Bosang` · `Myung Sung` · `Deukjeomwang Boneoseu` · `Teuropi` · `Gwanwang` · `residual`(잔류) · `not enough`(미달) · `attainment`(달성). 문장을 조립해 그리는 결산 시트는 사전을 거의 거치지 않아 로마자로 떨어졌다. 이제 **문장 70여 개 + 숫자·이름 패턴 30여 개**를 한 파일에 모았다: `Season 1 Review` · `Div 2 final · #17 · 38 pts` · `Div 2 champions · Jecheon Herbal` · `Promotion playoff #3–6 · SF → Final` · `PO SF` · `Playoff winner · Hangang FC` · `Promoted to Div 1 · 3 teams` / `Relegated to Div 2 · 3 teams`(구단명은 사전의 영문명) · `Season awards` · `Reached R32` · `U-18 Academy League` · `Final position Champions 🏆` · `Position reward 2,000 · Fame +12` · `Board goals` · `Season rewards` · `League prize` · `TV rights 240 → 240 per match` · `Finances / Balance at season end / Last round net / match income − wages` · 기계번역 오역 `잔류→Stayed up` · `승격→Promoted` · `강등→Relegated` · `달성→Achieved` · `미달→Missed` · `트로피→Trophies`. 실측: **결산 시트 + 시상식(1단계) 화면 로마자 0 · 한글 0**(고유명 제외). en 사전에 넣어 다른 6개 언어는 같은 키를 못 찾으면 영어로 폴백한다.
> **③ [P2-2] 유소년 졸업 안내 문구를 실제 동작에 맞춤** — 유소년 화면은 `매각하면 OVR·잠재에 비례한 이적료를 받습니다`(v54 자동 매각 시절의 흔적)인데, 졸업 시트는 `이적료 없음`, 실제 매각 자금은 **+0** 이었다(v84 부터 0원). 문구를 **`방출은 이적료 없이 자리를 비우고 새 유소년(은 등급 이상)을 받습니다`** 로 바꾸고, 졸업 기록의 금액 칸도 `0` 대신 **`이적료 없음`**, 대기 카드·로그·토스트의 `매각` 표현도 `방출` 로 통일했다. 실측: 유소년 화면에 '비례한 이적료' 0건 · 방출 실행 자금 **7,200 → 7,200**.
> **④ [P2-3] 벤치 로테이션이 포지션 적성을 무너뜨리던 것** — `rotateLineup()` 이 포지션 **묶음**(`posFitOf`: ◎○△)만 보고 CM 을 CB 자리에 넣어, 그 선수의 그 자리 적성표가 4~6(비적성)이어도 통과했다(반복하면 `비적성 3명 · 전력 −7`). 이제 **엔진과 같은 표(`DS.aptPenalty`)** 로 판정해 **주 포지션·적성 우수·인접(7)까지만** 넣고, **비적성(4~6)·완전 딴 자리·GK↔필드는 교체 생략**(적성 선수가 없으면 그대로 둔다). 실측: 컨디션 12 게이트에서 로테이션 **7명 교체** · 반복 3회 내내 **비적성 0명**(인접 2명) — 종전엔 같은 조건에서 비적성 3명.
> **⑤ [P3] 유소년 카드 잠재값 가림 + 졸업 결정 1시즌 늦음** — ⑴ 카드의 `★ 잠재 79`·`완숙 25-26세` 줄이 하단 액션 바(y≈323~365) 뒤로 들어갔다. 잠재 줄을 **한 줄로 눕히고**(세로 3줄→1줄) 카드 여백을 줄여 **잠재 301~316 · 특성 316~326 · 바 328** 로 올렸고, `.youth-card` 에 **하단 패딩 54px** 를 줘 스크롤 끝에서도 어떤 줄도 바 아래로 끼지 않는다. ⑵ `newSeason` 이 `ensureYouth()`(나이 먹기 전) → `ageSeason()` 순서라 **20세였던 유망주가 21세가 된 시즌에 결정 시트가 뜨지 않고 한 시즌 뒤에야** 물었다. `youthAgeGradSync()` 를 추가해 **나이를 먹인 직후** 21세를 졸업 대기로 올린다. 실측: 20세 2명 → S2 시작에 `🎓 유소년 졸업 결정 2명 · S2`.
> **검증** — `scripts/v179_check.py` **46 PASS / 0 FAIL** (로컬 웹서버 + 헤드리스 크로미움 · **844×390 실클릭** · 한국어 + en, 섹션별 실행): **A** 버전·캐시(쿼리 **290곳** `?v=179&b=210` · 옛 쿼리 0 · CACHE `dot-soccer-v179-20261215-1` · css/v179.css · 사전 v179) **B** js 문법 0 · 부팅 콘솔/404 0 **C** P1(제안·도장 y=337~371 실클릭 · 정산 7,200+1,650−4,750=4,100 · 18명 유지) **D** 영어 결산·시상식 로마자 0 · 한글 0 · 문장 17종 **E** 유소년 문구=동작 · 방출 자금 +0 **F** 21세 그 시즌 시작 졸업 시트 **G** 로테이션 7명 교체 · 비적성 0 **H** 잠재·특성 줄이 바 위 · 하단 패딩 54px **Z** 콘솔 0 · 404 0. 스크린샷 `/workspace/downloads/v179/v179-*.png`.
> **바뀐 파일** — `js/game.js`(①②③④⑤) · `css/v179.css`(신규) · `js/i18n/v179-en.js`(신규) · `scripts/v179_check.py`·`v179_probe.py`·`v179_i18n_probe.py`·`v179_push.py`(신규) · `index.html`(쿼리 290곳 · v179 css · 사전 1줄) · `sw.js`(CACHE `dot-soccer-v179-20261215-1` · 프리캐시 v179) · `manifest.webmanifest` · `HANDOFF.md`. **세이브 필드 추가 없음** — v178 이하 세이브 호환.


> **[v178]** 기준 **v178 (`?v=178&b=209`)** — **🔧 3사이클 QA(`downloads/qa-cycle3/QA-report-v177.md`) P1 2건 · P2 4건 · P3 2건** (2026-12-15)
> 호진 지시: v177 실플레이 3사이클 QA에서 나온 **P1 2건**(무한 자금 루프 · 정원 18/18 영입 시 방출 선확정)과 **P2/P3 5건**(유소년 포지션 줄 가림 · 감독실 스킬트리 화면 밖 · S매치 전적 · 영어 로마자/오역 · S매치 별점 · 친선전 라벨)을 v178 로. **밸런스·시스템 수치는 한 줄도 건드리지 않았다**(컨디션 소모/회복량 · 주급 · 전술 카드 가격 · 방출 92% · 이적료 공식 그대로). 작업 기준 `origin/main` = **`18e07c2b`(v177)** — codeload zip 으로 받아 `index.html` md5 `c7dbe48a34c1adf1c7c4723a2c827488` = v177 라이브 값 일치 확인 후 시작.
> **① 방출 → 재접속 무료 보충 = 무한 자금 루프 차단 (P1-1)** — 방출(92% 회수) 뒤 재접속하면 부팅 `padSquadTo18()` 이 빈 자리를 **무료 아카데미생**으로 채워, '약한 선수 매각 → 재접속 → 새 무료 선수'를 반복하면 자금이 무한히 늘었다. **이중 방어**: ⑴ 무료 보충 선수에게 **`freePad: true`** 를 붙이고 `releaseFeeOf`·`listFeeOf`·`offerFeeOf` 가 그 선수의 매각가를 **0원**으로 돌려준다(방출·내놓기·빅클럽 오퍼 전부). ⑵ 보충 자체를 **경기를 못 치를 위기(선수단 14명 미만)** 에서만 하도록 좁혀, 17명처럼 정상적으로 한 명 비운 선수단을 매번 18명으로 공짜 충원하지 않는다. 방출 확인창에는 `아카데미 무료 보충 선수입니다 — 방출해도 회수금은 0원입니다.` 실측: 18 → 방출 → **재접속 17명 유지(보충 0)** · 13명까지 방출 → 재접속 18명(보충 5명 전부 `freePad`) → 방출 목록에 `0원` 5행 · 보충 선수 방출 자금 증감 **0원**(59,050 → 59,050).
> **② 정원 18/18 영입 — 방출 선확정 제거, 도장 한 번에 정산 (P1-2)** — 후보를 고르는 순간 방출이 이미 실행돼, 이어진 `[영입 제안]` 시트에서 취소·이탈하면 **선수만 사라지고 돈만 들어왔다**(화면은 "한 번에 처리"라고 약속). 이제 방출 후보는 **`swapOutId`(임시 선택)** 에만 적고, 실제 방출 + 영입 + 자금 정산은 마지막 **[이 가격으로 도장]** 한 순간 `stampSignWithSwap()` 이 한 번에 처리한다(실패하면 방출 전 상태로 되돌리고 "선수단은 그대로" 토스트). 협상 시트에는 한 줄 **`방출 예정 {이름} · +회수액 [바꾸기]`** 를 띄우고, 그 회수금을 보유 자금에 더해 **자금 부족 판정**을 한다(방출로 메울 수 있는데 버튼이 잠기던 dead-end 제거). 취소·닫기·재접속은 `swapOutClear()` 로 아무 일도 남기지 않는다. 실측: 후보 선택만 → 자금·선수 **변화 0**, `[취소]` → 그대로, `[도장]` → 18명 유지 · 방출 선수 명단 제외 · 영입 1명 합류 · **7,200 + 3,000 − 3,550 = 6,650 정확히 일치** · 로그 `방출 ○○○ 3,000 (영입과 함께 처리)`.
> **③ 유소년 아카데미 '포지션 목표' 줄이 액션 바에 가려 클릭 불가 (P2-1)** — 칩 줄(y=348)이 하단 고정 액션 바(y=330~362) 뒤에 깔려 `elementFromPoint` 가 버튼이 아니었다. 칩 줄을 **카드 머리 바로 아래(첫 화면)** 로 옮겼다(높이 32px · `y=174` · `hitSelf:true`). 실측: 첫 화면에서 `GK` 칩 실클릭 → 선택 반영.
> **④ 감독실 `[감독 스킬트리]` 화면 밖(y=411) (P2-2)** — v177 에서 `[감독 교체]` 만 머리로 올려 스킬트리는 본문 아래에 남아 있었다. 두 버튼을 **카드 머리**에 나란히(`[감독 스킬트리] [감독 교체]`, y=152) 두고 본문의 중복 버튼은 뺐다. 실측: y=152·클릭 가능 → 스킬트리 시트 열림.
> **⑤ S매치 전적 0경기 (P2-3)** — **원인 규명: 버그 아님, 경기 미완주.** 이용권은 킥오프 순간 차감되고, 중단하면 "이 경기는 기록되지 않습니다"라 전적에 남지 않는다(QA 는 하프타임 시트에서 멈춘 화면이었고 결과서에 도달하지 못했다). 실측: S1 을 끝까지 치르면 **통산 1경기 · 승/무/패·history·배지 즉시 기록**되고 재접속 뒤 전적관에도 `1경기` 로 남는다. 대신 **중단 확인창에 `S매치 이용권은 이미 사용되었습니다 — 중단해도 돌아오지 않습니다.`** 한 줄을 넣어, 이용권만 사라지는 상황이 버그처럼 보이지 않게 했다.
> **⑥ 영어(en) 로마자·오역 정리 (P2-4)** — `js/i18n/v178-en.js`(신규)로 QA 6장 항목을 한 자리에 모아 고쳤다: `Gyeoul Lee Jeoksijang 19R Gaejang` → `Winter window opens R19` · `Apbak 99` → `Pressing 99` · `Jadong Syut/Makgi` → `Auto shot/Auto dive` · `Sijeun 1 Jongryo` → `Season 1 final` · `Seungjeom 37` → `37 pts` · `Gyeolsan Bogi` → `Season review` · `Yoo Sonyeon MVP Seunggyeoksik` → `Youth MVP ceremony` · `Rigeu Sunwipyo` → `League table` · **`20stomach`(위→stomach) → `#20`** · `see and see` → `View report` · `Expedition` → `Away` · 유소년 `(Lee Jeokryo Eopeum)` → `(no fee)` · `Joo Ryeok Pomeisyeon` → `Main formation` · 승부차기 안내(`1 kicker · … drag a line to place your shot` · `Time left 2.8s`) · 스카우팅 팁 · `한국어` → `Korean`. **영어 화면 9개 + 경기 중계 + 결과서에서 로마자 잔존 0 · 한글 0** 실측.
> **⑦ S매치 S1~S4 별점이 전부 ★5 (P3-1)** — `v120.css` 의 `.stars i { color:#f4cf82 }` 가 **빈 별까지 금색**으로 칠한 것이 원인이었다. `css/v178.css` 에서 S매치 카드의 빈 별만 어둡게(`rgba(255,255,255,.2)`) 되돌렸다. 실측: S1~S4 빈 별 **4 / 3 / 2 / 0** = ★1·★2·★3·★5.
> **⑧ PvP 5/5 소진 시 버튼 라벨 (P3-2)** — 상단은 `친선전(보상 없음)`인데 시작 버튼은 `킥오프 · 유저 대전` 이었다. `pvpChallengeModal` 이 일일 보상 잔여를 보고 **`친선전 시작 · 보상 없음`** 으로 바꾼다. 실측(보상 5/5 세이브): 버튼 `친선전 시작 · 보상 없음` · `오늘 보상 5/5회 — 다 채웠어요`.
> **검증** — `scripts/v178_check.py` **59 PASS / 0 FAIL** (로컬 웹서버 + 헤드리스 크로미움 · **844×390 실클릭** · 한국어 + en, 섹션별 실행): **A** 버전·캐시(쿼리 **288곳** `?v=178&b=209` · 옛 쿼리 0 · CACHE `dot-soccer-v178-20261215-1` · css/v178.css · 사전 v178) **B** js 문법 0 · 부팅 콘솔/404 0 **C** P1-1(17명 유지 · 위기 보충 5명 · 0원 5행 · 방출 자금 +0) **D** P1-2(선택만 0 · 취소 유지 · 도장 정산 일치 · 18명 유지 · 로그) **E** 유소년 포지션 줄 클릭 **F** 감독 스킬트리 클릭 **G** S매치 완주 → 전적 1경기 · 중단 안내 **H** 영어 16문장 · 9화면 + 경기 중계 + 결과서 로마자 0/한글 0 **I** 별점 4/3/2/0 **J** PvP 5/5 친선전 라벨 **Z** 콘솔 0 · 404 0. 스크린샷 `/workspace/downloads/v178/v178-*.png`.
> **바뀐 파일** — `js/game.js`(①②③④⑤⑧ + `isFreePad`·`PAD_EMERGENCY`·`swapOut*`·`stampSignWithSwap`·`curMatchKind`) · `css/v178.css`(신규) · `js/i18n/v178-en.js`(신규) · `scripts/v178_check.py`(신규) · `index.html`(쿼리 288곳 · v178 css · 사전 1줄) · `sw.js`(CACHE `dot-soccer-v178-20261215-1` · 프리캐시 v178) · `manifest.webmanifest` · `HANDOFF.md`. **세이브 필드 추가 1개**(`freePad`, 옛 세이브는 없음 = 종전 그대로) — v177 이하 세이브 호환.


> **[v177]** 기준 **v177 (`?v=177&b=208`)** — **🔧 2사이클 QA(`downloads/qa-cycle2/QA-report-v176.md`) 버그·시각 10건 + 호진 님 추가 2건** (2026-12-15)
> 호진 지시: v176 실플레이 2사이클 QA에서 나온 **P1/P2 9건 + 승인 항목 2건**(이적시장 내놓기·빅클럽 오퍼 차익 차단 / 다음 경기 '이기면 순위' 한 줄)을 묶어 v177 로. 작업 중 **추가 2건**(명예의 전당 연대기 시즌 번호 한 칸 밀림 · PK [자동 슛]/[자동 막기])이 들어와 함께 넣었다. **밸런스·시스템 수치는 한 줄도 건드리지 않았다**(컨디션 소모/회복량 · 주급 비율 · 전술 카드 가격 6k/10k/15k · 1부 팀 전력 · 감독 등급 로직 그대로). 작업 기준 `origin/main` = **`f444bc71`(v176)** — 로컬 사본 md5/`git hash-object` 로 index·game.js·v142.js·v176.css·HANDOFF 5/5 일치 확인.
> **① 컨디션 30 게이트 팝업 — 회복 수단을 고정 바 안으로 (P1)** — 844×390 에서 `[🔄 벤치 로테이션]`·`[팀 휴식]`·`[컨디션 드링크]` 가 시트 본문 아래로 밀려 하단 고정 `[킥오프](condgo)` 에 가려 **눌리지 않았다**(QA: 41초 진행 정지). `condRecoveryHTML()` 한 곳으로 회복 버튼 4개(벤치 로테이션 · 마이팀 직접 교체 · 팀 휴식 · 드링크)를 만들고, 게이트 팝업에서는 이 묶음 + 광고 회복 + `[킥오프]` 를 **`.sheet-foot` 안에** 넣었다(2×2 격자). 본문에는 "회복 수단은 아래 고정 바에서 바로 누를 수 있습니다" 한 줄. 실측: 세 버튼 모두 y=241/271(화면 안)·`elementFromPoint`=버튼, `[팀 휴식]` 실클릭 24 → 28.
> **② 감독 계약 만료 오퍼 카드 — 흰 바탕 위 흰 글씨(불가독) + [이적 수락] 화면 밖 (P1)** — `.offer-card { background:#fff }` 인데 글자색은 어두운 시트의 크림(`#eaf6dd`)을 물려받아 **흰 바탕에 흰 글씨**였고, 3장을 세로로 쌓아 `[이적 수락 · 새 챕터]` 가 y=412·525(화면 밖)였다. `css/v177.css` 에서 카드를 **어두운 에메랄드 그라데이션 + 골드 테두리**(`#143a31→#0f2f28`, 제목 `#f3fbdf`)로 바꾸고 **`.offer-cards` 3열 격자**로 배치(폰 세로 ≤620px 는 1열). 실측: 3장 모두 배경 `linear-gradient(160deg, rgb(20,58,49)…)` · 라벨 `rgb(243,251,223)` · 버튼 y=**329**(3장 같은 높이) · 전부 클릭 가능 · `[이적 수락]` 실클릭 → 오퍼 소진·새 챕터.
> **③ 할인 영입 후 내놓기·빅클럽 오퍼 차익 차단 (호진 승인)** — v176 은 방출(92%)에만 영입가 상한을 걸어, 할인 영입한 선수를 **시장가(100%)로 내놓거나 빅클럽 오퍼(시장가 105~115%)로 넘기면 차익**이 났다. `resaleCapOf(p)`(영입가 50원 내림) · `listFeeOf(p)`(시장가, 단 영입가 상한) 를 추가해 `doListPlayer` · `offerFeeOf`(빅클럽 오퍼) 에 같은 상한을 걸었다. `doSellNow`/`releaseFor` 는 v176 의 `releaseFeeOf`(min(시장가×0.92, 영입가×0.92)) 그대로. **옛 세이브(`boughtFee` 없음)는 종전 값 그대로.** 화면: `[내놓기]` 툴팁 `이적시장에 내놓으면 N`, 내놓기 토스트에 `(영입가 상한)`. 실측(영입가 1,000 · 시장가 3,550~4,550): 내놓기 **1,000** · 빅클럽 오퍼 **1,000** · 방출 회수 **900** = 전부 영입가 이하.
> **④ 홈 '다음 경기' 카드 — '이기면 순위' 한 줄 (호진 승인)** — `상대 3-2-4-1D · 주 루트 중앙` 줄 아래 `📊 이기면 {현재}위 → 최대 {최선}위` / 오를 수 없으면 `이기면 {현재}위 유지 · 승점 +3`. 계산은 **화면 순위표와 같은 정렬**(승점 → 골득실 → 다득점)로, 승리 = 승점 +3 · 동점 팀이 모두 우리 아래로 갈 때의 최선 순위(`rankIfWinInfo()`). FA컵(순위 없음)에는 표시하지 않는다. 실측: `📊 이기면 1위 유지 · 승점 +3` · 훅 `rankIfWin()` 값과 일치 · 6개 언어 번역.
> **⑤ 유소년 안내 문구 통일 (P2)** — 같은 화면에서 "매각하면 이적료" 안내와 `아카데미 방출 (이적료 없음)` 버튼이 정면으로 어긋났다. 졸업 안내를 **"만 21세 졸업 — 시즌 시작에 2군 잔류/졸업 매각 중 하나를 직접 고릅니다. 매각하면 OVR·잠재에 비례한 이적료를 받습니다."** + 별도 줄 **"아래 액션 줄의 [중도 방출]은 졸업과 별개 동작입니다 — 이적료 없이 명단에서 빠집니다."** 로 나누고 버튼 라벨을 **`중도 방출 (이적료 없음)`** 으로 바꿨다.
> **⑥ 감독실 `[감독 교체]` 첫 화면 노출 (P2)** — 시트 아래(y=395)에 있어 스크롤해야 눌리던 버튼을 **카드 머리 오른쪽**(`.mgr-swap`)으로 올렸다. 실측 y=**152~176**, 클릭 → 감독 시트.
> **⑦ 창단 sticky 푸터 · 유소년 액션 바 배경 불투명 (P2)** — v176 의 `linear-gradient(rgba(10,30,26,0) 0%, …)` 은 위쪽 0~40%가 거의 투명해 뒤 문구·칩이 버튼 글자와 겹쳐 읽혔다. 두 바 모두 **불투명 단색 그라데이션**(`#0d2721→#0a1e1a` / `#143a31→#102f28`) + 상단 그림자로 바꿔 겹침을 없앴다(실측 `rgba(` 포함 그라데이션 0).
> **⑧ 승부차기 키퍼 차례 3중 겹침 (P2)** — `.pk-help`(bottom 5px)와 `.pk-keep`(bottom 4px)가 같은 자리라 "우리 골키퍼 — 그대로 놔뒀도 됩니다"가 `[자동 막기]`·`남은 시간 2.8초` 뒤로 들어갔다. `pkHud()` 에서 무대에 `.keeping` 클래스를 걸고 `.m-pk.keeping .pk-help { bottom: 66px }` 로 **안내 / [막을 방향] / [자동 막기·남은 시간] 3줄 분리**(실측 안내 294~306 · 버튼 338~362 · 시간 342~358, 겹침 0).
> **⑨ 창단 3/3 `[뽑기 끝내기]` 1클릭 (P2)** — 뒤집기 상태(`fdDraftFlips`)와 화면(`.fdd-card.on`)이 어긋난 순간(마지막 카드 클릭과 버튼 클릭이 같은 프레임)에 첫 클릭이 '다 뒤집어 주세요'로 되돌아갔다. `fdDraftDone()` 이 누르는 순간 **화면에 다 뒤집혀 있으면 상태를 화면 기준으로 맞춘 뒤** 진행. 실측: 1클릭 → 확인 화면(`fddcommit`) → 창단 완료.
> **⑩ 영어·다국어 로마자 음차 잔존 (P2)** — ⑴ **엔진**: 이모지·기호가 앞에 붙은 라벨(`🇰🇷 시즌 4` · `📨 보고할 일 4건` · `💚 휴식 +4`)이 사전·패턴 조회를 빗나가 문장 전체가 로마자로 떨어지던 것을 `IA.translate` 에서 **접두 기호를 떼고 본문만 옮긴 뒤 되붙이게** 고쳤다(`Sijeun 4`·`Bogohal Il 4Geon`·`Hyusik +4` 의 뿌리). ⑵ **사전 `js/i18n/v177-{en,ja,zhtw,vi,es,pt}.js`(신규)**: 휴식/킥오프/마감/순수익/태클/코너/도움 · U-18·평점·슛·점유·체력↓·좌우 편중·뛴/벤치 · 폼 문구 · 창단 대사·감독 후보 대사·드래프트 확인문 · 유소년 중도 방출 · 경기 미션·스카우팅 힌트 9줄(이상 en) + 숫자 패턴(휴식 +n · 보고할 일 n건 · 순수익 · {이름} 자리 · ▶ 이름 · 도움 이름 · n라운드 · 슛 n:n · 점유 n% · 코너 n · 세트피스 헤더 n/n · 70분 이후 n:n · 평점 수비/중원/공격 · n경기 n승 n무 n패 · U-18 n위 · (n:n, n점) · n→n 등). ⑶ **수석코치 총평 카드**(비한국어): 조립 한국어 문장 3행을 **같은 실측값의 수치 문장**(상대 xG/슈팅 · 우리 지시 변경/카드/점유 · 진단 xG/기대 우세·결정력/체력/수비 평점/코너)으로 다시 썼다. 실측: 영어 홈·결과서 `DS.I18N.misses` **0건**(고유명 제외).
> **⑪ 명예의 전당 연대기 시즌 번호 한 칸 밀림 (추가 P1/P2)** — `lgOpenSeason` 이 `newSeason` 안에서 `S.season++` **뒤에** 불려, 끝난 시즌 기록에 새 시즌 번호가 적혔다(실제 S1 20위·S2 15위·S3 17위 → 연대기 `S2·S3·S4`). `lgSeasonRecord(snap, rank, prevDiv, seasonNo)` 로 **끝난 시즌 번호**를 받게 하고, 기존 세이브는 `almanacSeasonFix()` 가 `S.career`(정확한 시즌 번호)와 대조해 **한 번만** s-1 로 되돌린다(순위·리그가 `career[s-1]` 과 같고 `career[s]` 와 다를 때만). 실측: v176 형식(S2·S3·S4) 시드 → 화면 **S3 2부 17위 · S2 15위 · S1 20위**.
> **⑫ 승부차기 `[자동 슛]`/`[자동 막기]` (추가 P1)** — 실측 결과 두 버튼은 **정상 동작**한다(자동 슛 14회 + 자동 막기 15회 → 결과서 도달 58초). QA 가 '진행이 멈춘 것'으로 느낀 원인은 ⑴ 슛 연출 0.5~0.9초 + 결과 연출 1.05초 동안 **버튼이 사라져** 연타가 먹지 않는 것, ⑵ 승부차기가 서든데스까지 가는 것(이번 실측 29킥)이었다. 그래서 ⑴ 결과 대기(`res`) 중에는 버튼을 **`[다음 키커 ▸]`** 로 남겨 누르면 즉시 다음 키커로 넘어가게 하고, ⑵ 무대가 이미 정리된 비정상 경로에서 `null` 예외로 멈추지 않게 가드를 넣었다. 인플레이 PK(경기 중 PK)의 자동 슛은 재현 조건이 희귀해 **미검증**(같은 `executeSetpiece` 자동 경로를 쓴다).
> **검증** — `scripts/v177_check.py` **39 PASS / 0 FAIL** (로컬 웹서버 + 헤드리스 크로미움 · **844×390 실클릭** · 한국어 + en, 섹션별 실행): **A** 버전·캐시(쿼리 **279곳** `?v=177&b=208` · 옛 쿼리 0 · CACHE `dot-soccer-v177-20261215-1` · css/v177.css · 사전 v177 6개) **B** js 문법 0 · 부팅 콘솔/404 0 **C** 창단 sticky 배경 불투명 · `[뽑기 끝내기]` 1클릭 → 확인 → 창단 완료 **D** 컨디션 게이트 팝업 회복 버튼 3종 화면 안·클릭 + `[팀 휴식]` 실클릭(24→28) **E** 오퍼 카드 3장 가독·클릭·이적 수락 실클릭 **F** 감독실 `[감독 교체]` y=152 클릭 **G** 유소년 문구 구분·액션 바 불투명/화면 안 **H** '이기면 순위' + 실제 승점 검산 **I** 영입가 1,000 선수 → 오퍼/내놓기/방출 모두 ≤1,000 **J** 연대기 S3·S2·S1 **K** 키퍼 안내 겹침 0 · 자동 슛/막기로 결과서 **L** 영어 홈·결과서 번역 누락 0 **Z** 콘솔 오류 0 · 404 0. 스크린샷 `/workspace/downloads/v177/v177-01~16*.png`.
> **바뀐 파일** — `js/game.js`(①②③④⑤⑥⑨⑩⑪ + `DS.game.v177` QA 훅) · `js/match.js`(⑧ `.keeping` · ⑫ 자동 슛 가드/`다음 키커`) · `js/i18n.js`(⑩ 이모지 접두 분리) · `css/v177.css`(신규) · `js/i18n/v177-{en,ja,zhtw,vi,es,pt}.js`(신규) · `scripts/v177_check.py`·`v177_live.py`·`v177_i18n_probe.py`·`v177_pk_probe.py`(신규) · `index.html`(쿼리 279곳 · v177 css · 사전 6줄) · `sw.js`(CACHE `dot-soccer-v177-20261215-1` · 프리캐시 v177) · `manifest.webmanifest` · `HANDOFF.md`. **세이브 필드 추가 없음**(`long.almanacFix177` 플래그 1개만) — v176 이하 세이브 호환.

> **[v176]** 기준 **v176 (`?v=176&b=207`)** — **🔧 버그·경제 구멍 12건 + 라이브 QA 9건** (2026-12-14)
> 호진 님 지시: 1사이클 실플레이 QA(`downloads/qa-cycle1/QA-report-v175.md`) + 뮤즈 경제/코드 감사 4건을 **12/20 출시 전 코드 동결 원칙**(새 기능 금지 · 명시된 버그·경제 구멍·UI 가림만) 안에서 v176 으로 일괄 수정. 그 뒤 **v175 라이브 QA 9건**(⑬~㉒)이 순차로 추가되어 함께 넣었다. **전술 카드 가격(6,000 → 10,000 → 15,000 상한, 총 34.6만)은 지시대로 손대지 않았다.** 작업 기준 `origin/main` = **`68b6822d`(v175 문서 커밋)** 위에 얹었다. **경기 물리·AI·전술 수치는 건드리지 않았다**(예외: 하프타임 자동 진행 정지 해제 — 요청된 동작 변경).
> **① 우승 상금 표시 = 실입금 (경제/버그)** — FA컵(7,800) · 대륙 챔피언스(14,000) · 클럽 월드컵(33,600) 우승에서 `out.prize` 는 `cash()`(×0.58)인데 `S.money +=` 만 원액이라 화면보다 **더 많이** 입금됐다. 세 곳 모두 `cash()` 로 통일.
> **② 영입 할인 중첩 + 방출 92% 돈 복사 차단 (경제/어뷰징)** — 실제 지불 이적료를 선수에 기록(`p.boughtFee`·`p.boughtSeason`): 이적시장 영입(`doSignListing`·`mktFee`) · IN/OUT 스카우트(`scoutCost(2,200)`) · 일반 스카우트(600). 방출 회수액은 `releaseFeeOf()` 한 곳에서 **min(시장가×0.92, 영입가×0.92)**(50원 **내림** — 반올림으로 1~24원이라도 이익이 나지 않게)으로 제한. `doSellNow`·`releaseFor`·방출 확인창·목록이 모두 같은 함수를 쓰고, 확인창에는 "영입 이적료 N의 92%가 상한입니다" 한 줄. 옛 세이브(`boughtFee` 없음)는 종전 `시장가×0.92` 그대로.
> **③ 구단 코드 PvP 무제한 파밍 차단 (경제/어뷰징)** — 광장 도전만 하루 5회 제한이고 코드 대전(`kind pvp`, 광장 외)은 제한이 없었다. `S.pvpDay`(일자·횟수)로 **하루 5회까지 금화·팬 지급**, 6회째부터 **친선전**(보상 0원·팬 0, 전적만). 결과서 `오늘 보상 n/5회 · 금화 … · 팬 …` / `🤝 친선전 — 보상 0원` 줄, 유저 대전 카드·도전장에 `🎁 오늘 보상 u/5회 · l회 더` 표기.
> **④⑥ 창단식 하단 버튼 고정 (P1-1·P2-1)** — 844×390 에서 `[📺 광고 보고 감독 리롤]`·`[기본 감독으로]`·`[카드 다시 보기]`·`[이대로 시작하기]` 가 y=400~427(화면 밖)이라 실클릭이 안 됐다. `css/v176.css` 에서 `.fdw-wrap > .st-foot` 을 `position:sticky; bottom:0`(그라데이션 배경 + 상단 그림자)으로 → 실측 y=338~365, `elementFromPoint` = 버튼.
> **⑤ 유소년 아카데미 액션 바 (P1-2)** — 코칭·2군 출전·1군 승격·아카데미 방출·새 후보가 y=432(화면 밖). 유소년 카드 `.youth-card`(overflow:visible) + 액션 줄 `.youth-acts`(sticky) → 첫 화면 y=324~365, 전 버튼 클릭 가능.
> **⑦ 창단 중 새로고침 유지 (P2-2)** — 감독 후보 3명(`fdMgrPool`)은 세이브에 넣으면서 `save()` 를 부르지 않아 매 부팅마다 재추첨됐고, 드래프트 카드 5장·뒤집힘은 모듈 변수에만 있었다. `S.secretary.draftCards/draftFlips/draftReroll` + `fdDraftPersist()/fdDraftRestore()` 로 저장·복원(확정·리셋 시 정리). 실측: 후보 3명 동일 · 3장 뒤집은 상태가 새로고침 뒤에도 그대로.
> **⑧ 창단 중 오프닝 겹침 (P2-3)** — 2/3·3/3 도중 재접속하면 `.op-bar` 가 창단 화면을 덮었다. `opMaybeAuto()` 가 `fdFlowStep()==='tut'`(창단 3단계 완료)일 때만 뜨고, 창단 화면을 열 때 오프닝이 떠 있으면 닫는다.
> **⑨ 우편함 배지 ≠ 시트 숫자 (P2-4)** — 배지는 `받을 우편 + 안 읽은 우편 + 안 읽은 공지`(8)인데 시트는 `받지 않은 우편 1통`만 적었다. `mailFlagCount()·noticeUnreadCount()` 로 기준을 맞추고 시트 머리에 `📮 받을 우편 1통 · 안 읽은 소식 7건` + `배지 8`(합계 = 배지).
> **⑩ 승부차기 [⏭ 스킵] 무효 (P2-5)** — PK 무대에서는 `DS.Match.running` 이 false 라 스킵이 토스트만 띄웠다. `DS.Match.pkOn()`(match.js) 추가 → 무대가 열리면 `body.pk-stage` 로 버튼을 숨기고, `adminSkipNext` 는 "승부차기는 방향을 탭해 진행합니다" 안내. 실측: 버튼 display=none · 호출 차단.
> **⑪ 이적 도장 2단계 (P2-6)** — 마지막 [이 가격으로 도장]이 '조건 합의' 화면만 띄우고 한 번 더 누르게 했다. `negoCounter()` 가 밀당이 끝난 상태에서는 그 자리에서 `negoStamp()` 까지 진행 → **1클릭 영입 확정**.
> **⑫ 결과서 어순·가독성 (P2-7·8)** — `2 시즌 · 1라운드` → `시즌 2 · 1라운드`(계약 줄 `시즌 1~3` 도 같은 어순). 코믹 한 줄은 **v175 실측 rgb(255,233,191)/rgb(61,99,53) = 5.8:1(AA 통과)** 로 '어두운 적갈색'은 재현되지 않았다(QA 스크린샷 픽셀도 같은 값) — 다만 위 문장과 눈높이를 맞춰 `#fff4d6`(≈7:1)로 밝기를 한 단계 올렸다.
> **⑬ 70분 문구가 승패 무시** — 1:2 패배·1:1 무승부에도 "70분 이후 1골로 승부를 갈랐습니다". 승리 = "승부를 갈랐습니다" / 무승부 = "끝까지 균형을 맞췄습니다" / 패배 = "추격했지만 승부를 뒤집진 못했습니다" 로 분기(실측 무승부 1:1 → 균형 문구).
> **⑭ 영어 모드 로마자·넘침** — `DS.I18N.misses` 로 영어 화면 누락 키를 전수 수집(창단식·감독실·이적시장·결과서·경기 화면)해 `js/i18n/v176-en.js` 에 **영문 번역 76키** 추가(창단 버튼·감독 후보 문구·성향 이름·감독실 라벨·경기 HUD·코믹 한 줄 15문장 등). 조립 문장(수석코치 분석 한 줄)은 비한국어에서 **수치 문장**(`xG 1.7:0.5 · shots 5:1 · possession 49% — Draw.`)으로 대체. 레이아웃: 비한국어에서 상단 칩 라벨(em) 숨김 + 구단명·부제 ellipsis + 경기 상단 바 팀명 ellipsis → 상단 바 넘침 0(실측). **남은 것**: 수석코치 '총평 카드'(상대/우리/진단 조립 문장)와 일부 조립 문구는 여전히 로마자 폴백(다음 사이클 후보).
> **⑮ 금카드 시트 재팝업** — 받지 않고 닫아도 매 로드마다 다시 떴다. `S.openLegend.dismiss` 를 남겨 **자동 팝업만** 중단(우편함 📬 에는 그대로 남아 언제든 다시 열 수 있다). 실측: 닫고 재접속 → 재팝업 0 · 우편함에 금카드 선물 유지.
> **⑯ 하프타임 (자동 진행 정지 해제 · 닫기=후반 시작)** — 자동 개입 ON 이면 45분에 모달이 떠 경기가 서 버렸다. `onHalftime` 에서 `DS.Match.isAuto()` 면 모달 없이 바로 후반 킥오프. 수동일 때 추천서 헤더에 **×**(`data-act=advstart` = 그대로 후반 시작)를 추가하고, 모달 바깥을 눌러 닫아도 후반이 재개되게 했다. 실측: 자동 → 45분 무모달 통과 · 90분 결과서 도달 / 수동 → 모달 × 클릭 뒤 `paused=false, halftime=false, 46분`.
> **⑰ 사이드바 '선수 평점' ↔ '체력 경고' 겹침** — ≤400px 높이에서 `.lv-rate` 가 높이 11px 고정 + flex-wrap 이라 넘친 칩이 아래 줄을 덮었다. 자동 높이·최대 24px·overflow hidden + 체력 경고 줄 간격/z-index — 실측 두 줄 겹침 0.
> **⑱ 승부차기 키퍼 차례 안내 덮어쓰기** — `pkDraw()` 가 키퍼 안내를 그린 직후 키커 문구로 덮었고 keep 단계에서는 help 를 숨겼다. keep 단계 전용 분기 — 실측 `우리 골키퍼 — 막을 방향을 고르세요` 유지(display block).
> **⑲ 상단바 부제 64px 잘림** — 상단 칩 라벨 6개가 200px 넘게 먹어 구단 부제(`🇰🇷 시즌 6 · 2부 …`)가 잘렸다. 폰 가로(≤900px)에서 칩 라벨(em)을 접고 부제를 유동 폭으로 → 실측 clientWidth 313 = scrollWidth 313(잘림 0), 칩 우단 834(화면 안).
> **⑳ 계약 만료 오퍼 재진입** — 시즌 오픈 오퍼 창을 닫으면 그 시즌엔 다시 열 수 없었다. `lgOfferPending()` + 감독실 감독 카드 위 `[📝 계약 만료 — 재계약·이적 오퍼 다시 보기]`(`data-act=lgoffer`). *(시즌 4+ 세이브가 없어 실클릭 미검증 — 코드 경로만 확인)*
> **㉑ 코치진 빈 슬롯 안내** — 1부 해금 후 보유 감독이 주 감독뿐이면 배치할 사람이 없다는 사실과 영입 경로를 안내: "배치할 감독이 없습니다 … 감독실 [감독 교체]에서 영입하면 세 슬롯에 배치할 수 있습니다" + `[감독 교체 · 영입]` 버튼. *(1부 승격 세이브가 없어 실클릭 미검증)*
> **㉒ 이적시장 선수 상세 [협상]** — 매물 상세 시트 안에 `[협상 — 이적료 밀당 열기]`(`data-act=negoopen`) → 시트를 닫지 않고 바로 협상 시트. 실측: 상세 → 버튼 클릭 → `.nego-sheet` 열림(정원 18/18 이면 방출 선택 뒤 협상).
> **검증** — `scripts/v176_check.py` **62 PASS / 0 FAIL** (로컬 웹서버 + 헤드리스 크로미움 844×390 실클릭 · 한국어 + en): A 버전·캐시(쿼리 279곳 `?v=176&b=207` · CACHE `dot-soccer-v176-20261214-1` · css/v176.css · 사전 v176 6개) · B js 문법 0 · C 창단 버튼 4개 화면 안·클릭 · D 새로고침 유지(후보 3명 · 카드 5장 · 뒤집힘 3장) · E 재접속 오프닝 0 · F 유소년 액션 바 클릭 · G 배지 8 = 시트 합계 8 · I 영입 5,950원 → 방출 상한 5,450원(영입가 92% · 시장가 5,550보다 낮음 · 실입금 5,450) · J 마지막 도장 1클릭 확정 · H PvP 5회 보상(622/570/272/517/…) → 6회째 0원·팬 0·카드 5/5 친선전 · K PK 스킵 숨김·차단 + 키퍼 안내 유지 · L 어순 `시즌 1 · 1라운드` · 코믹 한 줄 `#fff4d6` · 무승부 70분 문구 · M 영어 상단 바 넘침 0 · 결과서 한 줄 `xG 2.8:0.3 … — Win by 2.` · 코믹 한 줄 영어 · N 금카드 재팝업 0 · 우편함 유지 · P 자동 진행 45분 무정지·90분 도달 / 수동 하프타임 × → 46분 재개 · R 상단바 부제 잘림 0 · 사이드바 겹침 0 · 매물 상세 협상 동작 · Z 콘솔 오류 0 · 404 0. 스크린샷 `/workspace/downloads/v176/`.
> **바뀐 파일** — `js/game.js`(①②③⑤⑦⑧⑨⑩⑪⑫⑬⑭⑯⑳㉑㉒ + `koLang()`·`T()` 감싸기) · `js/match.js`(`M.pkOn` · `pkDraw` keep 분기) · `js/v142.js`(배지/시트 합계) · `js/v135.js`(닫기 시 `dismiss` 저장) · `css/v176.css`(신규) · `js/i18n/v176-{en,ja,zhtw,vi,es,pt}.js`(신규) · `scripts/v176_check.py`(신규) · `index.html`(쿼리 **279곳** `?v=176&b=207` · v176 css · 사전 6줄) · `sw.js`(CACHE `dot-soccer-v176-20261214-1` · 프리캐시 v176) · `manifest.webmanifest` · `HANDOFF.md`. **세이브 필드 추가만**(`pvpDay` · `p.boughtFee/boughtSeason` · `S.openLegend.dismiss` · `S.secretary.draftCards/draftFlips/draftReroll`) — v175 이하 세이브 호환.

> **[v175]** 기준 **v175 (`?v=175&b=206`)** — **🛒 구단 상점 3건: ① 스페셜 비서 13명 단품 가격 2,200원 통일 ② 첫 구매 입문 팩 900원(계정당 1회 · 금화 5,000 + 컨디션 드링크 3장) ③ 스페셜 비서 13명 전원 번들 19,900원(단품 28,600원 대비 약 30% 할인)** (2026-12-14)
> 호진 님 지시 [비서 가격 2,200원 통일] + 추가 지시 **"3번도 진행"** [입문 팩 900원 · 비서 번들 19,900원 · 7개국어 · Play 상품 ID 표]. 작업 기준 `origin/main` = **`2e7deb5`(v174)** — v174 가 같은 날 먼저 올라와 있어 새 버전 번호는 **v175/b=206** 으로 잡았다. **경기 물리·AI·경제·이적시장 수치는 한 줄도 건드리지 않았다.** 세이브는 **필드 추가만**(`iapStarter`·`iapBundle`) — 옛 세이브는 그대로 이어지고, 이미 산 상품은 기존 `owns` 그대로다.
> **① 스페셜 비서 13명 2,200원 통일 (`js/data.js`)** — `DS.SECRETARIES` 의 스페셜 13명 `price` 가 **11명은 문자열 `'프리미엄'`**, v141 신규 2명은 `2500` 이었다. 13명 전부 **`price: 2200`** 으로 바꿨고, `js/iap.js` 의 fallback(1,900)도 `SEC_PRICE = 2200` 한 상수로 모았다. 화면에서 단가를 읽는 곳을 전수 확인해 같은 값으로 맞췄다 — ㉠ 상점 비서 카드 [2,200원] 버튼 13장 ㉡ 결제 확인창 `2,200원 결제` ㉢ 비서실 로스터 잠금 표기 `한하늘 비서실 매니저 · 2,200원` ㉣ 잠긴 비서 클릭 토스트·툴팁(`s.price || '프리미엄'` → `iapWon(DS.IAP.priceOf(id))`) ㉤ 상점 안내 문구·비서실 하단 안내 ㉥ 백과사전 '비서·구단주 팩·스킨' 4행 ㉦ 우편함 공지(v175 소식 + v141 소식 문구). **기본 비서 강준호는 무료 유지.** **비서가 아닌 1,900원 상품(세이브 슬롯 2~5번 · 구단주 응원 팩 · 예전 고속 배속 패스)은 그대로 뒀다.**
> **② 첫 구매 입문 팩 `starter_900` (`js/iap.js` · `js/game.js` · `css/v175.css`)** — **900원 · 계정당 1회**. 구성 **금화 5,000 + 컨디션 드링크 3장**. ㉠ 권한은 다른 비소모성 상품과 같은 `owns['starter_900']` 에 남기고, 지급은 게임 상태를 아는 `iapStarterApply()` 가 맡는다(금화 충전과 같은 방식 — 결제 즉시 **지금 열려 있는 구단**에 들어가고 `save()`). ㉡ **중복 지급 0**: 세이브에 `S.iapStarter` 를 남기고, 부팅 때 `iapApply(null)` 이 `owns` 는 있는데 `iapStarter` 가 없는 경우(부팅 전 결제·지급 실패)에만 한 번 채운다. 그래서 새로고침·앱 재시작에도 두 번 들어가지 않는다. ㉢ **구매 후 재구매 불가**: 버튼이 `보유 완료 ✓`(disabled)로 바뀌고, 카드 아래 `구매 완료 · 재구매 불가`, 핀 `보유 완료`. `askBuy()` 도 이미 보유면 확인창을 열지 않는다. ㉣ 화면은 **금화 충전 탭 맨 위 한 줄 카드**(금색 테두리 · `계정당 1회` 배지 · 구성 2줄). ㉤ 백과사전에도 `첫 구매 입문 팩 900원(계정당 1회) — 금화 5,000 + 드링크 3장` 행 추가.
> **③ 13명 전원 번들 `sec_bundle` (`js/iap.js` · `js/game.js` · `css/v175.css`)** — **19,900원**, 단품 13명(2,200 × 13 = **28,600원**)보다 **8,700원(약 30%)** 싸다. ㉠ 결제하면 **`DS.SECRETARIES` 의 `premium === true` 13명 전부를 `owns` 에 한 번에 넣고**(`src:'bundle'`) `iapApply(null)` 이 비서실 잠금을 전부 연다 — 단품 카드 13장도 곧바로 `보유 · 이 비서로` 로 바뀌어 **두 번 결제할 자리가 없다**. ㉡ **13명을 이미 다 가졌거나 번들을 샀으면 `보유 완료 ✓`**(비활성) — `secAllOwned()`. ㉢ 카드에는 `-30%` 배지, 13명 이름(결제 확인창), `13명 전원 일괄 해금 — 단품 28,600원 → 번들 19,900원(8,700원 절약)`, `구매 즉시 비서실 잠금 슬롯이 모두 열립니다`. ㉣ 세이브 로그에 `👩 비서 13명 전원 번들 — 스페셜 비서 13명 전부 해금` 한 줄(`S.iapBundle`).
> **④ 다국어 (`js/i18n/v175-{en,ja,zhtw,vi,es,pt}.js` 신규 18키)** — 새 카드 제목·부제·구성·배지(`보유 완료`·`계정당 1회`·`구매 완료 · 재구매 불가`)·비서실 안내 한 줄·v175 공지 4줄·v141 공지 문구를 6개 언어로 번역했다. **영어 화면에서 새 카드에 한글 잔재 0**(비서 이름은 고유명이라 그대로). `index.html` 사전 6줄 추가.
> **⑤ Play 상품 ID 표 (`docs/PLAY_IAP_SKUS.md` 신규)** — **Play 상품 ID = 앱 상품 id 그대로**라는 규칙으로 ㉠ 이번에 추가·변경된 3종(`sec_bundle` 19,900 · `starter_900` 900 · 비서 단품 13종 2,200) ㉡ 기존 상품(금화 4종 · 30일 패스 · 성향 변경권 · 구단주 팩 · 슬롯 4종 · 스킨 8종)을 표로 정리했다. 코드에서도 **`DS.IAP.skuTable()`** 이 `{sku, kind, type, price, name}` 34행을 같은 내용으로 돌려준다(Console 등록·검수 스크립트가 같은 표를 읽게). `starter_900`·`sec_bundle`·비서 13종은 **비소모성 1회 구매**로 등록.
> **검증** — `scripts/v175_check.py` **68 PASS / 0 FAIL** (로컬 웹서버 + 헤드리스 크로미움 **844×390 실클릭**): **A** 버전·캐시(쿼리 **272곳** `?v=175&b=206` · 옛 쿼리 0 · CACHE `dot-soccer-v175-20261214-1` · css/v175.css · 사전 6 · manifest · Play 표 문서 · 13명 2200 · 상품 13개 2200 · 입문 900/5,000/3 · 번들 19,900/13 · skuTable 34) **B** js **222파일** `new Function` 문법 0 **C** **창단식 실클릭**(국가 → 구단명 → 감독 → 선수 5장 → 오프닝 건너뛰기) → 로비 → 🛒 상점: 비서 탭 **13장 전부 2,200원**(카드 폭 151px · 잘림 0) · 번들 **19,900원** · 상점 화면에 `1,900원`/`2,500원` **0** · `28,600원` 표기 · 스크롤 끝까지 13장 2,200원 · 단품 확인창 2,200원 결제 · 금화 탭 입문 팩 **900원** + 구성 문구 · **비서실 로스터 잠금 13명 `2,200원`** **E** 번들 결제 → **owns 13 · 해금 13 · 금화 불변(7,200) · 카드 보유 완료 · 단품 13장 보유 · 새로고침 뒤 유지** **F** 입문 팩 결제 → **금화 7,200 → 12,200 · 드링크 0 → 3 · 보유 완료 비활성 · 새로고침 뒤 중복 0 · askBuy 차단** **G** 단품 결제(김다정 2,200) → 그 비서만 해금 · 나머지 12명 2,200원 유지 **H** 영어 화면: 번들·입문 팩 카드 **한글 잔재 0** · 사전 7언어 **I** 390×844 회전 안내 · **1280×720 PC 프레임** 번들 카드 넘침 0 · 카드 13 **J** 백과사전 2,200/19,900·입문 팩 행·옛 가격 0 · 공지에 v175 소식 **Z** 콘솔 오류 0 · HTTP 404 0. 스크린샷 `/workspace/downloads/v174/v175-01~14*.png`.
> **배포** — commit **`363fe90f`** + 후속 **`5b50dce1`**(배지 nowrap — '보유 완료·계정당 1회' 핀이 두 줄로 꺾이던 것) (main · API 푸시 — 로컬 partial clone 의 프로미서 blob 413 때문에 `scripts/push_via_api.py` 사용) · GitHub Pages **`built`** · 라이브 `index.html` md5 **`6e8c1ffad8eac51578954428a52d0e08`** = 로컬 일치(쿼리 **272곳** `?v=175&b=206`) · `sw.js` `b81200f10b7d194bc384c6c90b9b3536` · `js/iap.js` `ab26c9a094ed2de709266bc4e50be52d` · `js/game.js` `ecb7f2b6f1057982f1ad16ff7612967f` · `js/data.js` `1a6b2de24204c73af5dfcd4ff491ab2e` · `css/v175.css` `3c79b0df3c709481c4ab691dc234adbb` · `js/i18n/v175-en.js` `a91456f46a22cb87a180a28fec63e902` · `manifest.webmanifest` `affc1d048693c9311660cdb2d57180ed` — **모두 로컬과 일치** · **라이브 844×390 실클릭** `scripts/v175_live.py` **17 PASS / 0 FAIL**: 창단 → 상점 비서 13장 2,200원 · 번들 19,900원 → 결제 → 13명 해금 · `보유 완료` → 금화 탭 입문 팩 900원 → 결제 → **금화 7,200 → 12,200 · 드링크 0 → 3** → 새로고침 뒤 그대로 · 콘솔 오류 0 · HTTP 404 0 (`downloads/v174/v175-live-01~08*.png`). 라이브 90분 풀매치 재실행은 지시대로 생략(상점 화면 검수라 경기 무관).
> **바뀐 파일** — `js/data.js`(스페셜 13명 `price: 2200` · 주석) · `js/iap.js`(`SEC_PRICE`·`STARTER_*`·`BUNDLE_*`·`starterProduct`/`bundleProduct`/`secAllOwned`/`grantStarter`/`grantBundle`/`stateBtn` starter·bundle 분기 · `secTabHTML` 번들 카드 · `goldTabHTML` 입문 팩 카드 · 확인창 구성·이름 · `doBuy` 토스트 · `skuTable`) · `js/game.js`(`iapStarterApply`·`starterDone`/`bundleDone`·`iapApply` 의 `S.iapStarter`/`S.iapBundle` 지급 경로 · 비서 단가 표기 4곳 · 백과사전 2행) · `css/v175.css`(신규) · `js/i18n/v175-{en,ja,zhtw,vi,es,pt}.js`(신규 18키) · `js/v107.js`·`js/v142.js`(주석·v175 공지) · `docs/PLAY_IAP_SKUS.md`(신규) · `scripts/v175_check.py`·`scripts/v175_live.py`(신규) · `index.html`(쿼리 **272곳** `?v=175&b=206` · v175 css · 사전 6줄) · `sw.js`(CACHE `dot-soccer-v175-20261214-1` · 프리캐시 v175) · `manifest.webmanifest` · `HANDOFF.md`. **세이브 형식 변화 없음**(필드 2개 추가). v174 세이브 호환.
> **참고** — 비한국어 화면의 **금화 충전 안내 문구**(`현재 열려 있는 구단에 즉시 지급됩니다 …`)는 v169 이전부터 있던 문장이라 여전히 로마자로 폴백된다(이번에 새로 넣은 카드 문구는 전부 번역됨). 손대려면 그 문장을 `tr()` 로 감싸고 사전 6개에 키를 넣으면 된다.

> **[v174]** 기준 **v174 (`?v=174&b=205`)** — **👔 지시서 5묶음: ① 감독실 코치진 3슬롯(1부 승격 시 영구 해금) ② 감독 승급 자격+비용 계약(은 8,000 · 금 20,000 · 레전드 50,000) ③ 뮤즈 제보(카드 해금 자동 덱 편성 · 순위/수입 수치 일치 · 초반 금화 안내 · 컵 승부차기 확인) ④ 아침 QA 잔여(스킵 자동교체 3회·체력 43 · 결과서 라벨 · 로마자 3건) ⑤ 유소년 콜업 시즌 방출 잠금** (2026-12-14)
> 호진 님 지시서 [코치진 3슬롯 · 승급 비 · 뮤즈 제보 · QA 잔여] + 같은 날 추가 제보 **"유소년 콜업 직후 방출로 92% 현금화되는 구멍"**. 작업 기준 `origin/main` = **`87d172a`(v173)** — 로컬 `work/ds174` 클론에서 구현·검수·**로컬 커밋만**(푸시는 호진 님 승인 뒤). **경기 물리·AI·경제·이적시장 기본 수치는 아래에 적은 소폭 보정 외에 손대지 않았다.** 세이브는 **필드 추가만**(`mgrReady`·`coach`·`staffUnlocked`) — 옛 세이브는 자동 보정으로 그대로 이어진다.
> **① 코치진 3슬롯 (`js/data.js` · `js/game.js` · `css/v174.css`)** — 감독실 안에 **수석코치 📋 / 분석관 🔬 / 피지컬코치 💪** 세 슬롯. ㉠ **해금**: `S.staffUnlocked`. 2부에서는 세 칸 모두 `🔒 1부 승격 시 해금`(누르면 "1부 승격 시 해금" 토스트)이고 배치 API도 `locked` 로 거절한다. **1부 승격 결산(`ensureSeasonReview`)에서 영구 해금**되고(결산에 `staffUnlock` 표시 → 새 시즌 시작 때 "🎉 1부 승격 — 감독실 코치진 3슬롯이 열렸습니다"), **기존 세이브는 1부 소속·1부에서 뛴 시즌 기록(`career[].division===1`)·승격 첫 시즌 표식 중 하나라도 있으면 해금**된다. ㉡ **배치 대상은 기존 감독 데이터 그대로** — `S.managers` 중 **주 감독이 아닌** 감독. 슬롯을 누르면 보유 감독 시트가 열리고(등급·전술·효과 한 줄), 같은 감독을 다른 슬롯에 넣으면 앞 슬롯에서 자동으로 빠진다(중복 배치 0). 주 감독은 시트에서 `주 감독` 태그 + 비활성. 배치·해제는 **무료**(승급 계약과 별개), 슬롯의 ✕ 로 해제. `coachMap()` 이 매번 보유·주감독·중복을 검증해 깨진 세이브도 스스로 비운다. ㉢ **역할별 소폭 보너스(등급 동/은/금/레전드 순)** — 수석코치: 패스 오차 −1.0/1.5/2.0/2.5% · 슛 정확도 +0.3/0.5/0.7/1.0%p (엔진이 이미 읽는 `passErrCut`·`mgrAcc` 에 더하기만) · 분석관: 상대 xG −0.8/1.2/1.6/2.0%(`oppXgCut`) + 후보 교체비 −3/4/5/6%(스카우트 할인 상한 20% 안) · 피지컬코치: 경기 중 체력 소모 −1.0/1.5/2.0/2.5%(cfg `coachDrainK`, 하한 0.87) + 팀 휴식 회복 +1/1/2/3(`restGainNow`). 셋을 다 채워도 예: 패스 오차 −1.0% · 상대 xG −0.8% · 체력 소모 −1.0% 수준이라 **기존 밸런스를 뒤집지 않는다**. ㉣ **화면**: 감독실 [전술 카드] 줄 아래 `코치진 N/3` 박스(3열), 채워진 칸은 초상 + 이름·등급 + "패스 오차 −1.0% · 슛 정확도 +0.3%p" 처럼 **적용 효과를 그대로 표기**, 아래에 세 슬롯 합산 한 줄. 1280×800 PC 프레임에서 3칸 한 줄·넘침 0 실측.
> **② 감독 승급 자격 + 비용 계약 (`js/data.js` `DS.MGR_PROMO_COST` · `js/game.js`)** — 2부 승격·1부 우승·월드컵 우승에서 **등급이 저절로 오르던 것을 멈추고 자격만** 연다(`S.mgrReady[mgrId] = {to, why, season}` · `promoteMgrTo()` 가 큐잉, 이미 승급된 등급 `S.mgrPromo` 는 그대로 유지 → **기존 세이브의 승급 등급 불변**). 자격을 얻으면 토스트 "🎫 승급 자격 획득 — 나승표 → 은 · 감독실에서 8,000로 계약하세요" + 결과서/결산에 **`🎫 승급 자격` 배너(등급 → 등급 · 사유 · 승급 계약 금액)**. 실제 승급은 **감독실 상단 배너의 [승급 계약 체결 · 8,000]** — 자격이 없으면 "지금은 승급 자격이 없습니다", 금화가 모자라면 버튼 비활성 + "금화가 부족합니다 — 승급 계약 20,000 (보유 …)". 결제하면 **금화 정확히 차감 + 등급 상승**(레전드는 전용 오라 7종 무작위 추첨 그대로) + 로그 `감독 승급 계약 — … (8,000)`. 자격은 **사라지지 않는다**(금화를 모아 다시 누르면 됨). 더 높은 등급 자격이 있으면 낮은 자격이 덮어쓰지 않는다.
> **③ 뮤즈 제보 반영** — ㉠ **카드 해금 → 덱 자동 편성**: `cardUnlock()` 이 금화를 차감한 뒤 **덱에 자리가 있으면 바로 `S.deck` 에 넣고 저장**한다(해금 창을 닫아도 유지). 토스트도 "🔓 게겐프레싱 해금 · -6,000원 · **덱에 자동 편성 4/6** · 다음 해금 10,000", 덱이 6칸이면 "덱이 가득 참 — 넣을 자리를 비워 주세요"(해금 자체는 성공). 예전엔 덱 편성 창의 초안(`deckDraft`)에만 들어가 저장을 눌러야 반영됐다. ㉡ **순위·수입 수치 일치**: 결산 순위(`rv.rank`)·순위표(`ourRank`)·기록(`career[].rank`)이 같은 정렬 함수를 쓰는지 확인했고(실측 1/1/1), **화면과 실제 입금이 어긋나던 곳 두 곳을 고쳤다** — ⓐ 결산 '중계권 240 → 500' 줄이 **승격 첫 시즌 ×1.5(750)** 를 반영하지 않아 실제 입금과 달랐다(`tvToReal`·`tvPromo` 로 750 + "경기당 · 승격 첫 시즌 ×1.5" 표기) ⓑ 주급 비율 배지의 라운드 수입 추정(`leagueRoundIncomeEst`)이 승격 첫 시즌 ×1.5 를 빼고 계산해 실제보다 낮았다(추정식에 +250 추가). ㉢ **초반 금화 안내**: 시즌 1 · 5경기 이전에 덱 편성 창과 이적시장 머리에 **"💡 초반엔 선수 영입이나 카드 해금 중 하나만 먼저 진행하는 걸 추천해요 — 시작 금화 7,200원으로 둘 다 하면 잔액이 바닥납니다."**(5경기 뒤 자동으로 사라짐). ㉣ **컵 승부차기**: 90분 무승부 시 `cupApply(1,1)` 경로를 직접 검증 — PK 스코어가 `tie.pk`·로그 `(PK 4-2)`·결과서에 남고 승리면 다음 라운드 진출, 패배면 탈락 처리까지 정상(수정 없음).
> **④ 아침 QA·직전 검수 잔여** — ㉠ **스킵 자동교체**: `SKIPSUB.stamOut 50 → 43` · **스킵 자동교체 상한 3회**(사람이 쓰는 교체 5회는 그대로). 실측 스킵 1회에 73/78/83분 3명, 교체 아웃 체력 43/41/38, GK↔필드 교차 0, 간격 5분 — 예전엔 후반마다 5명이 갈렸다. ㉡ **결과서 '컨디션' 라벨 4줄 꺾임**: `.rline` 라벨 칸이 좁은 화면에서 글자 단위로 접히던 것을 `flex:0 0 auto; white-space:nowrap`(값 칸이 양보) 으로 고쳐 **844×390 실측 1줄**(높이 13.5px). ㉢ **영어 로마자 3건**: 드링크 버튼 `(전원 +10 …)` → `(all +10 · 🧃 next match -15%)`, 밀당 시트 `[영입 제안]` → `Make an offer`, 밀당 시트 진행 줄의 `이적료` → `Transfer fee` — 셋 다 `T()` 를 거치게 하고 사전에 등록(로마자 "Jeon Won / Yeongip Je Ahn / Lee Jeokryo" 실측 0). 곁들여 감독실의 밴드(감독실·보유 감독·영입 후보·후보 교체·등급 안내 줄)와 컨디션 드링크 버튼(`드링크 +{n}`)도 사전에 올려 로마자 잔재를 없앴다.
> **⑤ 유소년 콜업 시즌 방출 잠금 (추가 제보)** — 콜업한 유망주를 **승격 시즌에 방출해 92% 현금화하는 길**을 한 곳에서 막았다. ㉠ `youthSellBlocked(p)` 를 **`promoSeason >= 이번 시즌`** 으로 강화 — **시즌 종료 상태(마지막 라운드 뒤)에 콜업하면 그 선수가 뛰게 될 다음 시즌을 승격 시즌으로 표식**(`S.seasonOver ? season+1 : season`)해, 새 시즌 시작 직후 방출로 빠져나가던 틈도 닫았다. ㉡ 안내 문구를 `youthBlockMsg()` 한 곳으로 통일 — "유망주 출신은 승격 시즌엔 방출/이적/내놓을 수 없습니다 · 다음 시즌부터 가능". ㉢ **막히는 창구 전부 확인**: 방출 목록(잠금 태그 + 버튼 없음) · 방출 확인창(열리지 않음) · `releaseFor`(금화 +0 · 명단 유지) · 즉시 방출(`doSellNow`) · 이적시장 내놓기 · IN/OUT 스카우트 · 빅클럽 오퍼 · 선수 상세(잠금 버튼). 실측 — 콜업 직후 네 경로 모두 **금화 증감 0원**, 이적시장 등록 0건.
> **검증** — `scripts/v174_check.py` **112 PASS / 0 FAIL** (로컬 웹서버 + 헤드리스 크로미움 · 844×390 실클릭 + 1280×800 PC 프레임): **A** 버전·캐시(`?v=174&b=205` 265곳 · `dot-soccer-v174-20261214-1` · manifest · `css/v174.css` · 사전 6개) **B** js 9파일 `new Function` 문법 0 **C** 코치진 — 2부 잠금(세 칸 모두 '1부 승격 시 해금' · 배치 거절) → 2부 1위 승격 결산으로 해금 → 실클릭 배치/중복 배치/주감독 차단/해제 → 세 슬롯 합산 효과 → **경기 cfg·엔진에 반영**(`coachN 3` · passErrCut 0.01 · oppXgCut 0.038 · `coachDrainK 0.99` 실측) **D** 승급 — 2부 승격 뒤 **등급 그대로 + 자격만** → [승급 계약 · 8,000] 실클릭 → 은급 · 금화 30,000→22,000 → 금화 부족 차단(불변) → 월드컵 레전드 50,000 · 오라 추첨 → 기존 금급 세이브 유지 **E** 카드 해금 실클릭 6,000 차감 + 덱 4/6 자동 편성 + 초반 안내(5경기 뒤 사라짐) · 덱 만석이면 자동 편성 0 **F** 결산 순위=순위표=기록 · 중계권 750 표시 · 새 시즌 입금 ≥ 화면 합계 **G** 컵 무승부 → PK 4-2 진출 / 1-3 탈락 **H** 스킵 실클릭 → 자동교체 3회 · 체력 ≤43 · GK 교차 0 **I** 영어 화면 코치진·승급·초반 안내 영어 · 로마자 0 · 결과서 컨디션 라벨 1줄 **J** 콜업 직후 방출 4경로 금화 +0 · 목록/상세 잠금 · 시즌 종료 중 콜업도 다음 시즌 잠금 **P** 1280×800 코치진 3칸 한 줄·넘침 0 **Z** 콘솔 오류 0 · HTTP 404 0. 스크린샷 `/workspace/downloads/v174_check/` — `v174-coach-slots` · `v174-mgr-promote` · `v174-deck-autopick`(지시서 지정 3장) + `v174-c844-coach-locked` · `c844-coach-sheet` · `c844-coach-assigned` · `c844-review-promo-ready` · `c844-promo-banner` · `c844-promo-done` · `c844-deck-hint` · `c844-review-tv` · `c844-release-locked` · `c844-report-label` · `c1280-coach-slots` · `c1280-en-coach` · `c844-en-drink` · `c844-en-nego`.png
> **바뀐 파일** — `js/data.js`(`DS.MGR_PROMO_COST`/`mgrPromoCost` · `DS.COACH_SLOTS`/`coachSlot`/`coachTierIndex`/`COACH_FX`/`coachFx`/`coachFxLine`) · `js/game.js`(defaultState 3필드 + load 보정 · `mgrReadyMap/Of`·`promoteMgrTo` 큐잉·`mgrPromoPay`·`mgrReadyBannerHTML` · `coachMap/Unlocked/Assigned/ManagerOf/SlotOfManager/FxAll/Assign/Clear/SlotHTML/SectionHTML/FxLineI18n/StaffSheet` · `staffUnlocked` 해금(결산·newSeason) · `v42MatchPayload` coachDrainK/coachN · `restGainNow`·`scoutDiscount` 코치 반영 · `cardUnlock` 자동 편성 · `earlyBudgetHint(HTML)` · `tvToReal/tvPromo` · `leagueRoundIncomeEst` ×1.5 · `youthSellBlocked` 강화·`youthBlockMsg`·`doYouthPromote` 승격 시즌 표식 · 감독실 밴드/드링크/nego `T()` · `DS.game.v174` QA 훅) · `js/match.js`(`SKIPSUB` 43/3 · `skipAutoSubNow` 상한 · `coachDrainK` 배율 + `M.v174CoachDrain`) · `css/v174.css`(신규) · `js/i18n/v174-{en,ja,zhtw,vi,es,pt}.js`(신규 47키) · `scripts/v174_check.py`(신규) · `index.html`(쿼리 **265곳** · v174 css · 사전 6줄) · `sw.js`(CACHE `dot-soccer-v174-20261214-1` · 프리캐시 v174) · `manifest.webmanifest` · `HANDOFF.md`. **세이브 형식은 필드 추가만**(`mgrReady`·`coach`·`staffUnlocked`) — v173 이하 세이브 자동 보정.
> **푸시 대기** — 지시대로 **로컬 커밋만** 했다(호진 님 승인 뒤 `main`). 참고 — 유소년 방출 구멍은 v173 라이브에서 **네 방출 경로 모두 이미 막혀 있었다**(v168c 가드). 이번엔 ①시즌 종료 중 콜업 → 새 시즌 시작 직후 방출 ②`promoSeason >= 시즌` 단일 판정 ③문구 통일로 그 틈까지 닫고, 검수 J항목 13개로 금화 +0원을 실측했다.

> **[v173]** 기준 **v173 (`?v=173&b=204`)** — **🔧 밸런스·경제 지시서 3건: ① 시작 금화 7,200 유지 ② 전술 카드를 보급형 3장으로 시작 + 덱 편성 화면에서 금화 해금(1장째 6,000 · 2장째 10,000 · 3장째부터 15,000 상한) + 기존 세이브 덱 자동 해금 ③ 컨디션 드링크(600원)에 '다음 1경기 체력 소모 -15%' 버프** (2026-12-14)
> 호진 님 지시서 [전술 카드 해금 · 드링크 버프]. 작업 기준 `origin/main` = **`8d861c76`(v172)**. **경기 물리·AI·경제 수치·이적시장·체력 소모 기본값은 한 줄도 건드리지 않았다**(①은 유지 확인, ②는 카드 보유·해금만, ③은 드링크를 쓴 한 경기에만 ×0.85). **세이브 형식 변화 없음**(`cards`·`cardBuys`·`drinkBuff` 세 필드 추가, 옛 세이브는 자동 보정).
> **① 시작 금화 7,200 유지 (`js/game.js`)** — `defaultState().money = 7200` 그대로. 새 구단 창단 실클릭 실측 **금화 7,200**.
> **② 전술 카드 해금 (`js/data.js` · `js/game.js` · `css/v173.css`)** — ㉠ **보급형 기본 전술 카드 3장 신설**(`DS.BASIC_CARDS = ['bpress','bguard','bpass']`): 보급형 압박 34M/14초(press 축) · 보급형 수비 32M/16초(def 축) · 보급형 짧은 패스 30M/16초(build 축). 같은 축의 해금 카드(게겐프레싱 30M/28초 · 원톱 봉쇄 26M/30초 · 후방 빌드업 20M/30초)보다 **코스트가 높고 지속이 짧은 입문용**이라, 해금 카드를 갖출수록 전술이 강해진다. 카드 총 **27종**(보급형 3 + 해금 24). ㉡ **새 구단**: `S.deck = 보급형 3장` · `S.cards = []`(보급형은 항상 보유) · `S.cardBuys = 0`. ㉢ **해금**: 전술 덱 편성 화면에서 잠긴 카드 행의 **[6,000 해금]** 버튼 → 금화 차감 + `S.cards` 등록 + `S.cardBuys` +1, 덱 초안에 빈자리가 있으면 바로 한 칸 편성(해금 → 다시 눌러 추가하는 두 번을 줄임). 가격은 **그 구단이 금화로 해금한 장수** 기준 — 1장째 6,000 · 2장째 10,000 · **3장째부터 15,000 상한 고정**(`DS.cardUnlockPrice`). 잠긴 카드는 행 자체가 `div.deckrow.lock` 이라 [추가] 버튼이 없고, 금화가 모자라면 차감 0 + '금화가 부족합니다 — 해금 N원' 토스트. ㉣ **기존 세이브 호환**: 로드 때 `cardMigrate()` 가 **`S.deck` 에 이미 들어 있던 카드를 자동 해금**해 기존 편성·경기 중 손패가 그대로 살아남고(자동 해금은 구매로 세지 않아 첫 해금은 여전히 6,000), 덱에 없던 카드만 잠금으로 남는다. ㉤ **UI**: 덱 편성 상단에 **`보유 카드 N/27장 · 다음 해금 X`** 요약 줄(전체를 다 사면 '전체 해금 완료'), 잠긴 행은 그림을 흐리게(grayscale) 하고 가격 버튼을 금색 테두리로. 마이팀 '카드' 탭 카드 머리에도 `보유 N/M`. 백과사전 문구도 27종·가격표로 동기화(24종 표기 0). ㉥ **엔진 연동**: 보급형 카드는 효과 축(fx)이 기존 카드와 같아 엔진 판정식은 그대로이고, `applyCard()` 가 지금 켠 카드로 `CARD_BY_FX` 를 갱신해 HUD·발밑 오라가 **실제 카드 이름/색**으로 보인다(문구-동작 일치). ㉦ **다국어 7개 언어**: `js/i18n/v173-{en,ja,zhtw,vi,es,pt}.js` 23키(잠금·해금·보유·다음 해금·금화 부족·덱 추가 · 드링크 버프 · 보급형 3장 이름/설명).
> **③ 컨디션 드링크 버프 (`js/game.js` · `js/match.js` · `css/v173.css`)** — ㉠ **드링크를 쓰면**(600원 구매 · 쿠폰 보유분 사용 둘 다, `drinkUse()`) 컨디션 회복에 더해 `S.drinkBuff = 1` — **다음 1경기 체력 소모 -15%**. 다시 마시면 1경기분으로 갱신(중첩 없음). ㉡ **경기 엔진**: `v42MatchPayload()` 가 버프가 켜져 있으면 `drinkDrainK = 0.85` 를 페이로드에 싣고, `match.js` 의 초당 체력 소모식이 **우리(홈) 선수에 한해** `drain *= 0.85`(배율이 적용되면 `M.v173().drainK` 로 읽힌다). ㉢ **경기 후 컨디션 소모**도 같은 ×0.85(`finishMatch` 의 `condCost`), 결과서 컨디션 줄에 **`🧃 드링크 버프 -15% 적용`** 표시. ㉣ **소모(해제)**: 경기 종료 시 1회 — `condOut.buff` 에 기록하고 `S.drinkBuff = 0`. **고별전은 체력 소모가 없어 버프를 남긴다.** ㉤ **UI**: 로비 전력 배지 줄에 **`🧃 -15%`** 칩(폭 40px, 잘림 0), 킥오프 옆 컨디션 바에 **`🧃 -15%`**, 컨디션 팝업에 **`🧃 드링크 버프 적용 중 · 다음 1경기 선수 체력 소모 -15% · 경기 후 사라집니다`** 한 줄, 드링크 버튼 문구 자체에도 `🧃 다음 1경기 -15%` 를 넣어 사기 전에 효과가 보이게 했다. ㉥ 컨디션 팝업의 드링크 버튼이 **쿠폰 보유분이 있으면 금화 0으로도 눌리게** 보정(예전엔 금화 부족이면 비활성이었다).
> **검증** — `scripts/v173_check.py` **142 PASS / 0 FAIL** (로컬 웹서버 + 헤드리스 크로미움 **844×390 실클릭** + 영어 + 390×844 세로): **A** 버전·캐시(쿼리 258곳 `?v=173&b=204` · CACHE `dot-soccer-v173-20261214-1` · manifest · css/v173.css · 사전 6줄 · 보급형 3장 · 가격표 · `drinkDrainK`) **B** js 210파일 `new Function` 문법 0 **C** **실클릭 창단** → 금화 **7,200** · 덱 **보급형 3장** · 보유 **3/27** · 잠금 **24행** · 다음 해금 **6,000** · 잠긴 행에 [추가] 0 **D** [6,000 해금] 실클릭 → **7,200 → 1,200** · 보유 4/27 · 다음 10,000 · 덱 초안 3/6 → **4/6** · 잠금 23 → 금화 1,200으로 두 번째 해금 시도 → **차감 0** + '금화가 부족합니다 — 해금 10,000원' **E** 금화 60,000 세이브에서 **6,000 → 10,000 → 15,000 → 15,000(상한)** 4연속 해금(합계 46,000 차감, 60,000 → 14,000) → 덱에 넣고 저장 → 실제 경기 **손패가 덱 카드만** · 손패 카드 **실클릭 발동**(`M.v173().cards = ['setpiece']`) **F** 기존 세이브(덱 6장·`cards` 없음) → 덱 그대로 · **보유 9/27**(6장 자동 해금) · 잠금 18 · 구매 0(첫 해금 6,000) · 손패에 잠긴 카드 0 **G** 드링크 실클릭 → 600원 차감 · 컨디션 +10 · `drinkBuff=1` · **로비 배지 `🧃 -15%`(잘림 0) · 컨디션 바 · 팝업 줄** → 경기 엔진 `drainK = 0.85` → **같은 시작 체력(100) 대조 실측 3회씩: 40분 누적 소모 289.7 vs 340.3 = 0.851(15% 감소)** → 결과서 `-15% 적용` · 컨디션 소모 **10 → 8.5**(W, ×0.85) · `drinkBuff=0` · 로비 배지 사라짐 · **다음 경기 배율 1.0 복귀** **H** 영어 화면 새 문구 전부 영어(한글 잔재 0), 보급형 카드도 Basic Press / Basic Block / Basic Short Pass **R** 회귀: v172 벤치 로테이션(26 → 68 · 킥오프) · 하프타임 토크 6종 · GK 소모 1/1 · v170 공유 · v171 PC 프레임 css 유지 **I** 390×844 세로 가로 전환 안내 · **콘솔 오류 0 · HTTP 404 0 · NaN 0**. 스크린샷 `/workspace/downloads/v173/v173-01~15*.png`.
> **배포** — commit `685fd020`(main) · GitHub Pages **`built`** · 라이브 `index.html` md5 `cf6aff5142fa2de3a6c2787233d3445c` = 로컬 일치(쿼리 `?v=173&b=204` **258곳**) · `sw.js` `c1d16aa593425fce34e14eac0d413218` · `js/game.js` `4427bb25634d527ab8df98aba0e074f2` · `js/data.js` `962d4755861e08f236ef17a8e4c7c2ab` · `js/match.js` `6d9c26aaabcc8196c2cfa35e10dd38d9` · `css/v173.css` `6f9dc901e479fd9de02f1489d33fa523` · `js/i18n/v173-en.js` `4851ef1228c8416c7744144089d7fcd1` · `manifest.webmanifest` `5fcdf0d35ebd5b8123f63face0dfa9d6` — **모두 로컬과 일치** · **라이브 844×390 실클릭** 창단 → **금화 7,200 · 덱 보급형 3장 · 보유 3/27 · 잠금 24행 · 다음 해금 6,000** → [6,000 해금] → **금화 1,200 · 보유 4/27 · 다음 10,000** 정상 · **콘솔 오류 0 · HTTP 4xx/404 0** (`downloads/v173/v173-19-live-title.png` · `v173-20-live-lobby.png` · `v173-21-live-deck.png` · `v173-22-live-unlock.png`, `scripts/v173_live.py`). 라이브 90분 풀매치 재실행은 지시대로 생략(로컬 실경기 90분 완주 + 대조 실측으로 대체).
> **바뀐 파일** — `js/data.js`(보급형 3장·`BASIC_CARDS`/`isBasicCard`/`CARD_UNLOCK_PRICES`/`cardUnlockPrice`/`DEFAULT_DECK`·CARD_GROUPS '보급형') · `js/game.js`(`cards`/`cardBuys`/`drinkBuff` 기본값·로드 마이그레이션 / `cardExtraOwned`·`cardMigrate`·`cardsOwned`·`cardBuys`·`cardUnlocked`·`cardNextPrice`·`cardUnlock` / `deckModal` 잠금 행·요약 줄 / `cardunlock` 핸들러·deckpick 가드 / `deckCardHTML` 보유 수 / `DRINK_BUFF_K/PCT`·`drinkBuffOn`·`drinkBuffTake`·`drinkBuffTagHTML` / `drinkUse` 버프 / `condBarHTML`·`conditionModalHTML`·로비 배지·결과서 줄 / `finishMatch` condCost ×0.85·1회 소모·`condOut.buff` / `v42MatchPayload` `drinkDrainK` / 백과사전 27종·드링크 버프 문구 / `DS.game.cards`·`DS.game.drinkBuff` QA 훅) · `js/match.js`(`v42cfg.drinkDrainK` 체력 소모 배율 · `v173t`/`blankV173`/`M.v173` · `applyCard` CARD_BY_FX 갱신) · `css/v173.css`(신규) · `js/i18n/v173-{en,ja,zhtw,vi,es,pt}.js`(신규 23키) · `scripts/v173_check.py`·`scripts/v173_live.py`·`scripts/v173_push.py`(신규) · `index.html`(쿼리 **258곳** `?v=173&b=204` · v173 css · 사전 6줄) · `sw.js`(CACHE `dot-soccer-v173-20261214-1` · 프리캐시 v173) · `manifest.webmanifest` · `HANDOFF.md`. **세이브 형식 변화 없음.** v172 세이브 호환.


> **[v172]** 기준 **v172 (`?v=172&b=203`)** — **🔧 지시서 5항목: ① 컨디션 게이트 벤치 로테이션(+autoLineup 이 p.cond 를 본다) ② 경기 중 [⏭ 스킵] 눌러도 후반 자동 교체(최대 5회) ③ [⏭ 스킵] 연타로 '다음 경기'까지 스킵되던 버그 ④ 하프타임 팀 토크 3종 → 6종 ⑤ GK 체력·컨디션 소모를 필드와 동일(1/1)** (2026-12-14)
> 호진 님 지시: **"회복은 벤치멤버를 쓰기 위한거야 그럼 드링크 안 써도 돼"** · **"경기중 스킵 눌러도 자동으로 교체"** · **"진행중에 스킵 또 누르면 다음경기까지 스킵되어버림"** · **"전반 끝나고 토크 3가지뿐 없는데 더 다양하게 6가지정도"** · **"Gk체력이 안달아서 2명이 필요없음. 필드플레이어랑 똑같이"**. 작업 기준 `origin/main` = **`67a355c`(v171)**. **경기 물리·AI·경제·이적시장 수치는 아래 ⑤(요청된 GK 배율 복구)와 ④의 새 토크 계수 외에 건드리지 않았다. 세이브 형식 변화 없음.**
> **① 컨디션 게이트 & 벤치 로테이션 (`js/game.js`)** — 뮤즈 지적대로 `openConditionModal` 에는 벤치 교체 길이 없고 `autoLineup` 은 `p.cond` 를 한 번도 보지 않았다(컨디션 22 주전이 96 백업보다 먼저 선발). ㉠ **`condFitPenalty()`** — 컨디션 80↑ 0 · 55~79 `(80-c)×0.35`(최대 8.75) · 40~54 `8.75+(55-c)×0.7`(최대 19.25) · 39↓ `19.25+(40-c)×0.9`(22 → 35.5 · 8 → 48) 를 `autoLineup` 후보 점수에서 빼, 같은 자리(+30) 가중은 그대로 두고도 건강한 벤치가 자연스럽게 올라온다(GK 슬롯은 GK 가중 +30 이라 **GK 끼리** 경쟁 — 실측 컨디션 22 주전 GK 가 90 대체 GK 로 교체). ㉡ **`rotateLineup()`** — 컨디션 55 미만 선발을 벤치(`benchPlayers()` — S.bench + 명단 밖 1군)의 **같은 자리(◎ 60) > 같은 그룹(○ 40) > 인접(△ 18)** 후보와 1:1 교체, 컨디션 +8 이상 차이만. GK↔필드 교차 0. ㉢ 팝업 — 안내 **"지친 선발은 컨디션 좋은 벤치 멤버와 교체하거나 회복하세요."** + **`[🔄 벤치 로테이션]`** · **`[👥 마이팀에서 직접 교체]`**(→ 스쿼드 화면) 두 버튼. ㉣ **[이 컨디션으로 킥오프]를 시트 하단 고정 바(`.sheet-foot`)로 옮겼다** — 버튼이 두 줄 늘어 본문이 길어져 예전 자리(본문 맨 아래)로는 스크롤 밑에 숨었다. ㉤ `'골키퍼는 이 소모의 1/3'` 문구 삭제(⑤).
> **② 스킵 중 후반 자동 교체 (`js/match.js`)** — 스킵은 90분을 한 번에 돌려 사람이 [교체]를 누를 틈이 없다. `skipToEnd()` 루프 안에서 매 프레임(4스텝마다) `skipAutoSubTick()`: **후반 55~85분 · 5분 간격 1명 · 최대 5회(M.subsLeft) · 체력 50 이하가 대상 · 벤치 후보는 자리 적합(◎3/○2/△1)×컨디션40↑ 가중**. `M.substitute()` 를 그대로 태우므로 교체 로그·평점·출전 시간(minutes)·컨디션 비례 차감이 정상 경기와 똑같이 남는다. 실측(관리자 스킵) — 73′ LB 송민준(체50)→CB 권태민 / 78′ AM 차도훈(48)→CM 구로운 / 83′ DM 류태양(44)→DM 고태민, **GK↔필드 교차 0 · 간격 5분 · 결과서 평점에 교체 3명 · `cond.partial.min` = 73/78/83 과 ±2분 일치**. `M.v172skipSubs()` 로 로그를 읽는다.
> **③ 스킵 연타로 다음 경기까지 넘어가던 버그 (`js/game.js`)** — `skipToEnd()` 는 동기라 첫 클릭에 경기가 끝나 `M.running=false` 가 되고, 두 번째 클릭이 '진행 중 아님'으로 보여 `startMatch(..., {adminSkip})` 로 다음 경기를 시작·스킵했다. **`skipNewBlocked()`** 하나로 막았다 — ㉠ 방금 스킵 2.5초 쿨다운(결과서가 420ms 뒤에 열리는 틈) ㉡ 결과서(`#modal[data-report="1"]`) 열림 ㉢ 그 밖의 시트 열림(단 `.sheet.skip-sheet` = 스킵권 시트에서 [스킵권 1장 쓰고 빠른 진행] 누르는 길만 예외) ㉣ 경기 화면(`body.in-match`)이 떠 있는데 진행 중 경기 없음(종료 직후). `adminSkipNext` · `quicksim` · `skipticketuse` 세 경로 모두에 걸었고, 막히면 이유를 토스트로 알린다. 새 경기를 시작하는 자리는 **로비뿐**이 됐다.
> **④ 하프타임 팀 토크 6종 (`js/v113.js` · `js/match.js` · `js/game.js` · `css/v172.css`)** — `DS.V113.TALK` 표를 6종으로. ㉠ **🔥 정신 차려! 아직 안 끝났어** 슛×1.06·압박+4·소모×1.03 (45~60′) ㉡ **🛡️ 차분히 잠그자** 차단×1.22(defK)·압박−5·슛×0.94 (45~75′) ㉢ **⚖️ 우리 페이스 그대로 가자** 패스오차×0.95 (45~60′) ㉣ **⚡ 측면으로 벌려 역습!** 크로스×1.50(wingK)·슛×1.02 (45~90′) ㉤ **🌿 체력 아껴가며 가자** 소모×0.88·압박−3 (45~90′) ㉥ **🎯 집중력 끝까지** 마무리 +3%p(finAdd)·슛×1.03 (45~90′). 엔진에 **defK(길목 차단)·wingK(공중 크로스·사각지대 크로스)·finAdd(마무리 정확도)** 축을 새로 걸어 기존 errK/shotK/press/drainK 만으로는 구분되지 않던 3종을 실제로 다르게 만들었다(모두 `talkK()` 한 함수로 구간 안에서만 적용). 화면은 **3열×2줄 컴팩트 그리드**(`.tt-grid`, 폰 세로 2열×3줄) — 844×390 · PC 1280×720 프레임 양쪽에서 6개가 **스크롤 없이 한눈에** 들어오고 겹침·잘림 0(이름은 2줄까지 접힘, ellipsis 없음). 사전 6개 언어 22키(`js/i18n/v172-*.js`).
> **⑤ GK 체력·컨디션 소모 = 필드 (`js/match.js` · `js/game.js`)** — `V168B.gkDrain` **0.32 → 1**, `gkMatchCond` **0.33 → 1**. 경기 중 소모·경기 후 컨디션 차감·결과서 표기가 모두 같은 값을 읽는다. 실측(90분 무교체) — 종료 체력 **GK 39 vs 필드 평균 39.5(비율 0.987)**, 경기 후 컨디션 소모 **GK −7 = 필드 중앙 −7**. 예비 GK 를 쓸 이유가 생겼고, ②의 스킵 자동 교체도 GK↔GK 로만 바꾼다.
> **검증** — `scripts/v172_check.py` **109 PASS / 0 FAIL** (로컬 웹서버 + 헤드리스 크로미움, 844×390 실클릭 + 1280×720 PC 프레임): **A** 버전·캐시(쿼리 251곳 `?v=172&b=203` · CACHE `dot-soccer-v172-20261214-1` · manifest · css/v172.css · 사전 6줄 · TALK 6종 · gkDrain=1) **B** js 204파일 `new Function` 문법 0 **C** 컨디션 27(게이트 미달) 팝업 → 안내 문구·두 버튼·'1/3' 0 → [벤치 로테이션] → **선발 평균 27 → 68** · 7명 교체 · GK↔필드 붕괴 0 · [이 컨디션으로 킥오프] 활성화 · 토스트 · [마이팀에서 직접 교체] → 스쿼드 · autoLineup 도 같은 조건에서 건강한 선발 6명·평균 62.3(같은 자리 건강한 벤치가 있는데 지친 선발을 세운 자리 0) **D** 관리자 스킵 1회 → 자동 교체 3명(73·78·83′) · 체력 50 이하만 · GK 교차 0 · 결과서 교체 3명 · 출전 시간 ±2분 **E** 결과서 위 3연타 → 라운드 불변 · 진행 중 2연타 → 1라운드만 **F** 844×390·1280×720 하프타임 추천서: 토크 6개 · 문구 6종 · **6개 모두 스크롤 없이 화면 안 · 겹침 0 · 잘림/ellipsis 0 · 3열×2줄** · [측면으로 벌려 역습!] 클릭 → `DS.Match.v113()` talk=wing·live press 2·shotK 1.02 · 선택 칩 · 6종 이름/효과/계수 모두 구분 **G** 90분 무교체 실측 GK=필드 **H** 영어 화면 새 문구 한글 잔재 0·로마자 폴백 0 **Z** 콘솔 오류 0 · HTTP 4xx/404 0 · NaN 0. 스크린샷 `/workspace/downloads/v172_check/` — `v172-c1-cond-before` · `c2-cond-after` · `c3-cond-squad` · `d1-skip-result` · `d2-skip-result-subs` · `e1-skip-spam-blocked` · `f844-halftime-talk6` · `f844-talk-wing-picked` · `f1280-halftime-talk6` · `f1280-talk-wing-picked` · `h1-en-cond`.png
> **바뀐 파일** — `js/game.js`(condFitPenalty·autoLineup / rotateLineup·cond-rot 노트·condrotate·condsquad / openConditionModal 하단 고정 킥오프 · GK 1/3 문구 삭제 / skipAt·SKIP_COOLDOWN·skipNewBlocked·skipNewBlockedToast·adminSkipNext·adminSkipWhenReady·quicksim·skipticketuse / talkInlineHTML tt-grid) · `js/match.js`(V168B 1/1 · talkK · defK/wingK/finAdd 훅 · TALK_KEYS/talkKeyOK/TALK_LABEL · SKIPSUB·skipSubFit·skipAutoSubNow·skipAutoSubTick·M.v172skipSubs · skipToEnd 루프) · `js/v113.js`(TALK 6종·TALK_KEYS) · `css/v172.css`(신규) · `js/i18n/v172-{en,ja,zhtw,vi,es,pt}.js`(신규 22키) · `scripts/v172_check.py`·`scripts/v172_i18n.py`(신규) · `index.html`(쿼리 **251곳** `?v=172&b=203` · v172 css · 사전 6줄) · `sw.js`(CACHE `dot-soccer-v172-20261214-1` · 프리캐시 v172) · `manifest.webmanifest` · `HANDOFF.md`. **세이브 형식 변화 없음.** v171 세이브 호환.
> **푸시 대기** — 지시대로 **로컬 커밋만** 했다(호진 님 승인 뒤 `main`). 참고 — 비한국어 화면에서 컨디션 팝업 **제목**("선발 평균 컨디션 27 — 회복하고 킥오프")·'팀 휴식'·'지친 선수' 등 **v169 이전부터 있던 문구**는 여전히 로마자로 폴백된다(v172 에서 새로 넣은 문구 22키는 전부 번역됨 · 로마자 폴백 0). 손대려면 `js/i18n-dict.js` PATT 에 숫자 포함 문형을 추가해야 한다.

> **[v171]** 기준 **v171 (`?v=171&b=202`)** — **🖥️ PC 큰 화면에서는 모바일 가로(844×390 ≈ 2.164:1) 비율 프레임 안에 게임을 담는다** (2026-12-14)
> 호진 님 지시 [PC 모바일 가로 프레임]. 작업 기준 `origin/main` = **`6325211`(v170)**. **모바일은 한 줄도 바꾸지 않았다** — 프레임은 `@media (min-width: 960px) and (min-height: 520px)` 안에서만 켜지므로 폰 가로(844×390 · 740×360 · 915×412)와 세로(390×844)는 기존처럼 100vw × 100dvh 꽉 찬 화면 그대로다. 세이브 형식 변화 없음 · 경기 물리·AI·경제 수치 변경 0.
> **① 프레임 (`css/v171.css` 신규)** — 폭 `min(92vw, 900px, 88vh × 844/390)`, 높이는 항상 844:390(`aspect-ratio`). 어두운 배경(body) 가운데에 **둥근 모서리 16px + 그림자**로 떠 있는 '모바일 화면 한 장'처럼 보인다. `#app` 만이 아니라 **#app 바깥의 `#title-splash`(타이틀) · `#opening`(오프닝 4컷)**, 그리고 원래 `position:fixed` 로 뷰포트를 덮던 **`#m-sec`(비서 전신) · `.iap`/`.iap-ad`(#m-iap·#m-iap-ad·#m-iap-rw) · `#m-exit`(경기 나가기) · `.ia-dim`(언어 시트)** 도 같은 사각형을 쓴다. `#modal`·`#m-overlay`·`#m-cutin`·`#toast` 는 원래 `#app` 안 absolute 라 프레임에 그대로 잘린다. 실측 — 1280×720 프레임 `900×415.9` · x190 y152 · 비율 2.16400 · 반지름 16px, 1920×1080 도 `900×415.9` 가운데(x510 y332), 1280×1080 도 같은 크기. 타이틀 그림(1600×739)이 프레임과 같은 2.16:1 이라 cover 크롭 없이 `titleLayout()` 좌표가 그대로 맞는다(리본 한가운데 히트 = `#title-start`, 배너 겹침 0).
> **② 안쪽 레이아웃 = 모바일(844×390)과 같은 값** — 이 게임은 높이 기준 `@media`(max-height:560/460/430/420/412/400)로 화면을 조이는데, PC 창은 높이 720·1080 이라 그 규칙이 걸리지 않고 반대로 '높은 화면용'(min-height:700) 규칙이 걸려 전술 카드·사이드바가 커지며 프레임(416px) 밖으로 넘쳤다(수정 전 실측: 경기 사이드바에 카드 2장만 보이고 [지시]·[선수 교체]가 잘림). ㉠ 844×390 에서 실제로 걸리는 **max-height 30블록의 '속 내용'을 `css/v171.css` [2-2] 에 그대로 옮겨 적었다**(원본 `파일:줄` 주석 유지 — 원본 규칙을 고치면 여기도 함께 봐야 한다) ㉡ '높은 화면용' 규칙이 프레임에서도 걸려 커진 값(전술 카드 padding 10px 11px · tc-face 92×62 · 글자 13px 등)을 모바일 기본값으로 되돌리는 보정 [2-1] ㉢ `100vh`/`100dvh` 로 계산하던 높이(`.cp-wrap` 건물 허브 · `#screen-home.lm-open .lobby` · `.iap-panel` · `.ia-sheet` · `.nat-pool` · `.sq-pitch` 66vh)를 프레임 높이 변수 기준으로 [2-3]. 이렇게 한 뒤 1280×720 과 844×390 의 계산된 값 차이는 프레임이 6.6% 큰 만큼의 비례 차이뿐이다(전술 카드 max-height 54px · 글자 크기 동일).
> **③ `js/game.js` 미세 보정 1곳** — 경기 사이드바의 전술 발동 칩을 한 줄로 줄이는 판단(`narrowB`)이 창 높이(`innerHeight <= 470`)를 봐서 PC(720)에서는 칩이 전부 펼쳐졌다 → **`#app` 의 실제 높이**(`appH`)로 판단하게 바꿨다. 폰에서는 `#app` 높이 = 창 높이라 동작 그대로.
> **검증** — `scripts/v171_check.py` **116 PASS / 0 FAIL** (로컬 웹서버 + 헤드리스 크로미움, 섹션 A~L): **A** 버전·캐시(쿼리 244곳 · CACHE · manifest · v171 css · narrowB) **B** js 198파일 `new Function` 문법 0 **C 1280×720** 프레임 기하(크기식·가운데·비율·둥근 모서리·overflow hidden·body 가운데 정렬)·타이틀이 #app 과 같은 사각형·리본/배너/배지 프레임 안·**리본 한가운데 히트 = #title-start**·배너 링크 히트 = 링크·링크 클릭이 시작으로 새지 않음·[게임 시작] → 로비 **D 1920×1080** 같은 6화면(타이틀·오프닝·로비·마이팀·이적시장·실경기 90분) **E 1280×1080** 기하 **F** 오프닝 4컷 1→4 가 프레임 사각형 **G** 로비·마이팀·이적시장 주요 컨테이너 프레임 밖 0 **H** `#modal`·`#m-overlay`·`#m-cutin`·`#toast` 가 #app 안 absolute + 토스트('소리를 껐습니다' 95×22) 프레임 안 · 비서 시트 · **#m-sec** · **#m-iap** · **#ia-pick** · **#m-exit** 모두 프레임 사각형 **I** 킥오프 → 박스 안 반칙 → **PK 직접 차기 무대(684×360) 프레임 안** → 하프타임 추천서 [그대로 후반 시작] → 90분 완주 → **결과서(그 위에 추천서가 덮이지 않음)** **J 844×390·740×360** 프레임 미적용(꽉 찬 화면·반지름 0px·타이틀 화면 전체) + 90분 완주 **K 915×412** 미적용 **L 390×844** 가로 회전 안내. **콘솔 오류 0 · HTTP 4xx/404 0 · NaN 0**(전 구간).
> 스크린샷 `downloads/v171_check/` — `v171-pc-1280-title/lobby/opening-1/opening-4/squad/market/secretary/msec/shop-iap/lang/toast/exit/pk/match/result.png` · `v171-pc-1920-title/opening/lobby/squad/market/match/result.png` · `v171-mobile-844-title/lobby/match.png` · `v171-mobile-740-title/lobby/match.png` · `v171-mobile-915-title.png` · `v171-mobile-390x844-rotate.png`.
> **바뀐 파일** — `css/v171.css`(신규) · `js/game.js`(narrowB — appH) · `index.html`(버전 쿼리 **244곳** `?v=171&b=202` · v171 css) · `sw.js`(CACHE `dot-soccer-v171-20261214-1` · 프리캐시 v171 css) · `manifest.webmanifest` · `scripts/v171_check.py`(신규) · `HANDOFF.md`. **세이브 형식 변화 없음.** v170 세이브 호환.
> **푸시 대기** — 지시대로 로컬 커밋만 했다(호진 님 승인 뒤 `main`). 프레임 폭 상한 900px 은 지시서의 `min(92vw, 900px, …)` 그대로이며, 4K·울트라와이드에서 더 크게 보이길 원하면 `css/v171.css` 의 `900px` 한 곳만 올리면 된다. 대화면 태블릿(1024×768 등, 폭 960 이상)에서도 같은 프레임이 켜진다(폰 가로 915×412 이하는 그대로).


> **[v170]** 기준 **v170 (`?v=170&b=201`)** — **📣 오픈 전 유입 장치 2종: ① 경기 승리 · 시즌 승격/우승 화면 [결과 공유하기](Web Share → 클립보드 폴백) ② 메인 타이틀 '게임 시작' 리본 아래 다른 작품 교차 홍보 1줄 배너** (2026-12-13)
> 호진 님 지시서 [유입 장치 2종]. **경기 물리·AI·이적시장·밸런스 수치는 1줄도 건드리지 않았다(순수 UI 2종)**. 작업 기준 `origin/main` = **`a52ba384`(v169b 문서 커밋)**. 세이브 형식 변화 없음.
> **① 결과 공유하기 (`js/game.js` · `css/v170.css`)** — ㉠ **이긴 경기만**: `shareMatchOn(r)` = `r.cond.result === 'W'`. 결과서 맨 아래 줄(`.rs-foot`)에 `📣 결과 공유하기` 하나 — 무승부·패배 결과서에는 버튼이 **0개**(실측 D·L 각 1건 0개). ㉡ **시즌**: `shareSeasonOn(rv)` = 트로피 1개 이상 **또는** `outcome === '승격'`. **시즌 시상식**(`awc-sheet`)과 **구단 결산**(`rv-sheet`) 두 하단 고정 바에 같은 버튼. 잔류·강등 시즌에는 0개. ㉢ **동작**: `navigator.share({title, text, url})` → 유저 취소(`AbortError`)면 아무 것도 띄우지 않음 → 미지원·실패면 `clipboard.writeText` → `document.execCommand`(fallbackCopy) 순으로 복사 후 **"공유 문구가 복사되었습니다!"** 토스트. 문구는 `navigator.share` 에는 `text`(문장) + `url` 로 나눠 넘겨 링크가 두 번 찍히지 않게 하고, 복사본에는 링크까지 붙인다.
> **② 문구 (7개 언어)** — ㉠ 경기: `꼬마일레븐 FC에서 {club} 감독으로 {opp}을 2:0으로 꺾었습니다! ⚽ 감독 도전하기: url` ㉡ 시즌: `… {ach}을 달성했습니다! 🏆 감독 도전하기:` (`{ach}` = 1부/2부 리그 우승 · FA컵 우승 · 1부 리그 승격 — 이미 번역된 AW_TITLE 이름 재사용). ㉢ **구단명이 기본값(`꼬마일레븐 FC`)이면 같은 이름이 두 번 나오지 않는 문형**으로 쓴다(기본값이 가장 흔함): `꼬마일레븐 FC에서 산청 지리산을 2:0으로 꺾었습니다!` — 직접 지은 이름이면 `꼬마일레븐 FC에서 강준호 FC 감독으로 …`. ㉣ 받침 조사 처리 — 상대 이름 `을/를`(`josaEul`), 점수 `으로/로`(`josaEuro`, 2:0=영→으로 · 2:2=이→로). ㉤ 팀·상대 이름도 `T()` 를 거쳐 영어 화면에서는 로마자로 나온다(`Sancheong Jirisan beaten 2:0`). 사전은 `js/i18n/v170-{en,ja,zhtw,vi,es,pt}.js`(신규, 언어당 11키).
> **③ 타이틀 교차 홍보 배너 (`index.html` · `css/v170.css` · `js/game.js titleLayout`)** — `#title-more`: `같은 개발자의 다른 작품도 해보세요 →` + `⚔️ 삼국지-꼬마영웅 난타전`(`https://hojin8811-dev.github.io/samgukji-jojo1/`) + `⚾ 꼬마베이스볼`(`https://hojin8811-dev.github.io/Dot-baseball/`) — 둘 다 `target="_blank" rel="noopener"`. 옻칠(다크 에메랄드) 알약형 1줄, 높이 21px. 자리는 `titleLayout()` 이 **'게임 시작' 리본 바로 아래**(자리가 없으면 위, 둘 다 없으면 화면 맨 아래)로 계산 — 844×390에서 배너 y365~386 · 리본 bottom 363(**겹침 0**), 740×360에서 y338~359(겹침 0). 그림 어디를 눌러도 시작하는 규칙에 링크가 먹히지 않게 `stopPropagation`(실측: 링크 클릭 뒤에도 타이틀 유지). 100% 한국어 화면 요구대로 배너 문구도 7개 언어 사전을 거친다(영어 447px · 베트남어 454px — 844 폭 안, 세로 390에서는 안내 문구를 숨겨 링크만 290px).
> **검증** — `scripts/v170_check.py` **71 PASS / 0 FAIL**(A·B 30 + C 13 + S(Web Share 스텁) 8 + D·F 13 + E 7 — 섹션별로 나눠 실클릭 실행; 로컬 웹서버 + 헤드리스 크로미움, 844×390 실클릭 · 740×360 · 1280×720 · 390×844 · 영어): 타이틀 배너(겹침 0·링크 2·새 창/rel·한 줄·링크 클릭이 시작으로 새지 않음), 관리자 스킵 실경기 승리 결과서 → 버튼 1개 → 클릭 → **클립보드 문구 실측**(`꼬마일레븐 FC에서 … 2:0으로 꺾었습니다! … url`), 무승부·패 결과서 버튼 0개, Web Share 스텁 3종(정상 호출 · AbortError 무음 · 실패 시 클립보드 폴백), 38R 시뮬 → 2부 우승+승격 시상식·결산 두 하단 바에서 공유(문구 `2부 리그 우승을 달성했습니다!`), **트로피 없는 잔류 시즌(16위)에는 두 화면 모두 버튼 0개**, 영어 화면(배너·버튼·문구 모두 영어, 한글 0), 390×844 세로 회전 안내. **콘솔 오류 0 · HTTP 404 0.** 스크린샷 `downloads/v170/v170-01~15*.png`.
> **배포** — commit `fcab2ee3`(main) · GitHub Pages **`built`** · 라이브 `index.html` md5 `b2888f42abe482375dccebc06a809056` = 로컬 일치(쿼리 `?v=170&b=201` 243곳 · 옛 `b=200` 0) · `sw.js` `0149bf84…` · `js/game.js` `b6fbb7c8…` · `css/v170.css` `1d2c015a…` · `js/i18n/v170-en.js` `ae77da56…` · `manifest.webmanifest` `08203fe0…` 모두 로컬과 일치 · 라이브 844×390 실클릭 **타이틀(배너 y365~386 · 리본 294~363) → [게임 시작] → 로비** 정상 · **콘솔 오류 0 · HTTP 4xx/404 0** (`downloads/v170/v170-19-live-title.png` · `v170-20-live-lobby.png`, `scripts/v170_live.py`). 라이브 90분 풀매치 재실행은 지시대로 생략(로컬 관리자 스킵 실경기 승리 결과서로 대체).
> **바뀐 파일** — `js/game.js`(josaEul/josaEuro·shareSeasonAch·shareMatchOn/shareSeasonOn/shareTextOf/v170Share · reportHTML 하단 줄 · openAwardCeremony/openSeasonReview 하단 바 · `act === 'share'` · titleLayout 배너 자리 · titleInit 링크 전파 차단) · `css/v170.css`(신규) · `js/i18n/v170-{en,ja,zhtw,vi,es,pt}.js`(신규) · `index.html`(쿼리 243곳 `?v=170&b=201`·v170 css·사전 6줄·`#title-more`) · `sw.js`(CACHE `dot-soccer-v170-20261213-1`·프리캐시) · `manifest.webmanifest` · `scripts/v170_check.py`(신규) · `scripts/v170_live.py`(신규) · `scripts/v170_push.py`(신규) · `HANDOFF.md`. **세이브 형식 변화 없음.** v169b 세이브 호환.


> **[v169b]** 기준 **v169b (`?v=169&b=200`)** — **🔧 밀당이 표시가보다 '깎이는' 협상으로 ① + 1안 상금(1부 상위권·FA컵·대륙·클럽 월드컵 우승 덩어리만 30~40% 삭감) ② + 하프타임 추천서 포지션 문구 ③** (2026-12-13)
> 호진 님 지시: **"깍아주는"** + **"1안"**(경기 수입·2부 기본 상금은 두고 시즌말 덩어리 상금만 30~40% 삭감) + 하프타임 추천서 문구 정리. 작업 기준 `origin/main` = **`a9f410d`(v169 문서 커밋)**. **라운드 수입·주급·원정 수입·2부 상금·체력·성장 수치는 건드리지 않았다.**
> **① [P1] 밀당 = 깎는 협상 (`js/game.js`)** — 이적센터 안내는 "협상으로 이적료를 깎거나"인데, [영입] 으로 들어가는 밀당(`negoOffer`/`negoCounter`)은 `negoRaise` 로 **10~20%씩 올리기만** 했다(실측 22,250 → 26,250 +18% → 29,700 +33%). 영입할수록 손해인 역전 구조라, ㉠ `negoRaise` 를 **`negoCut`** 으로 바꿔 한 라운드 이기면 **그 시점 금액의 5~15% 인하**(50원 단위, 최소 200 · 표시가 미만 보장) ㉡ 승률은 이적시장 [협상] 버튼(`doNegotiate`)과 **같은 식**(`negoOdds` — 1회차 68% · 2회차 52%) ㉢ 지면 **그 값 그대로**(`NEGO_HELD` 문구 — 표시가를 넘지 않는다) ㉣ 화면: 이긴 라운드 초록 + `이적료 4,450 → 3,950 −11% · 표시가 4,450`, 진 라운드 회색 + `표시가 그대로` ㉤ 버튼 `한 번 더 밀기` / `이 가격으로 도장` ㉥ 도장 화면에 `최종 이적료 2,800 · 주급 70 · 표시가 3,000 → −7%` ㉦ 감독(계약금)도 같은 흐름. **표시가보다 오르는 화면 0건.** 실측 844×390 실클릭 — 4,450→3,950(−11%) · 3,000→2,800(−7%) 로 도장, **차감액 = 화면 최종 금액**(5,700 / 2,800), 선수단 16→17→18.
> **② [1안] 시즌말 덩어리 상금만 삭감 (`js/game.js` · `js/data.js`)** — 경기 수입·주급·2부 상금은 그대로 두고 **1부 상위권·우승 상금과 컵 우승 덩어리**만 내렸다. ㉠ `seasonPrize` 1부 사선 인하(1위 0.62 → 20위 1.00, **단조 감소 유지**) + 우승 보너스 3,400→2,000 → 실효(×0.58): **1위 12,400→7,600(−39%) · 2위 9,900→6,400 · 3위 9,500→6,200 · 5위 8,500→5,900 · 10위 6,000→4,800 · 18~20위 그대로** ㉡ `CUP_CHAMP` **12,000→7,800(−35%)**(준우승 3,800 유지) ㉢ `DS.CONT_CHAMP` **20,000→14,000(−30%)** · `DS.CWC_CHAMP` **48,000→33,600(−30%)** — 라운드 통과 상금(CUP_PRIZE·CONT_PRIZE·CWC_PRIZE)·2부 상금(4,600/3,800/500)은 그대로 ㉣ 백과사전 대회 위계(14,000 · 33,600)·명예의 전당 트로피 캐비닛(FA컵 우승 상금 7,800) 표기 동기화.
> **③ [참고] 하프타임 추천서 포지션 문구 (`js/game.js`)** — 안내는 "같은 포지션 미출전 벤치를 1:1로"인데 RWB 자리에 CB(○ 적합)가 올라오는 일이 있었다. 매칭 자체는 `posFitOf` 의 ◎(같은 자리) > ○(같은 그룹·반대발/중앙↔측면) > △(인접) 순이라 **같은 자리 벤치가 있으면 ◎ 로 먼저** 잡힌다(실측 행 적합 ◎◎○). 그래서 ㉠ 안내를 **"같은 자리(◎) 벤치를 먼저, 없으면 비슷한 자리(○)·인접 자리(△) 미출전 벤치를 1:1로 붙였습니다"** 로 ㉡ `advBestBench` 값에 ◎ +12 · ○ +4 가중을 더해 **같은 자리가 살짝 더 약해도 자리부터** 맞추게(OVR −2~5 한도 안) ㉢ 백과사전 '교체 5명' 줄도 같은 문구로.
> **④ 곁들여 고친 것** — ㉠ 협상 시트가 844×390 에서 세로로 넘쳐 **[이 가격으로 도장] 버튼이 화면 밖(408~442px)으로 밀리던 것** → `css/v169b.css` @media(max-height:420) 로 배너 54px·히어로·KV·이유 줄을 조여 **버튼 339~373px(화면 안)** ㉡ 영어 화면 로마자·오역 — 협상 시트 제목 `Yeongip Hyeopsang` → **Transfer talks · Player**, 배너 `Negotiation table — Bottom Time`(원문 오타 '밑당') → **haggling time**, `보유 자금` → **Funds** ㉢ 값 라벨(`이적료·계약금·주급·보유 자금`)을 사전에 걸어 영어 화면 로마자 0.
> **검증** — `scripts/v169b_check.py` **129 PASS / 0 FAIL**(A ver·nego·prize 76 + D 창단 뽑기 5세이브 35 + E 하프타임·F 영어/세로 18) (로컬 웹서버 + 헤드리스 크로미움 **844×390 실클릭**, 콘솔 오류 0 · HTTP 404 0): 밀당 5매물 시트 확인(표시가 초과 0 · 이김 1 · 유지 4) → 방출 2명 → 도장 2건(차감=표시), 상금 수치 20개(1부 1~20위 단조·2부 불변), 백과사전·트로피 캐비닛 표기, **창단 뽑기 5개 세이브**(계획 제외 후보에 신인 0 · 확인 화면 신인 0 · 확정 뒤 18명·신인 5명 전원), 하프타임 추천서 문구·적합 표시, 영어 사전(제안 안내·버튼·표시가·시트 제목·배너), 390×844 세로(가로 전용 회전 안내). 스크린샷 `/workspace/downloads/v169b/v169b-02~12*.png`.
> **배포** — commit `99840521`(main) · GitHub Pages **`built`** · 라이브 `index.html` md5 `ba6a9471eff8de3e4b0dd8e536ae1f2b` = 로컬 일치(쿼리 `?v=169&b=200` 236곳 · 옛 `b=199` 0) · `sw.js` md5 `72a6ba2a78eb939c63842b1ceff73067` · `css/v169b.css` `b45a6d7b…` · `js/i18n/v169b-en.js` `5203cda0…` · `js/game.js` `b11c2379…` 모두 로컬과 일치 · 라이브 844×390 실클릭 **타이틀 → [게임 시작] → 국가 선택** 정상 · **콘솔 오류 0 · HTTP 4xx/404 0** (`downloads/v169b/v169b-13-live-title.png` · `v169b-14-live-start.png`, `scripts/v169b_live.py`). 라이브 90분 풀매치 재실행은 지시대로 생략(로컬 실경기 하프타임까지 실클릭).
> **바뀐 파일** — `js/game.js`(negoCut·negoOdds·NEGO_HELD·negoRound·negoShowFee·negoRender·도장 화면·시트 제목 T / seasonPrize / advBestBench·adv-sub·백과사전 문구 / 백과사전 대회 위계 값) · `js/data.js`(CONT_CHAMP·CWC_CHAMP) · `css/v169b.css`(신규) · `js/i18n/v169b-{en,ja,zhtw,vi,es,pt}.js`(신규 25키) · `scripts/v169b_check.py`(신규) · `scripts/v169b_i18n.py`(신규) · `index.html`(쿼리 **236곳** `?v=169&b=200`·v169b css·사전 6줄) · `sw.js`(CACHE `dot-soccer-v169b-20261213-1`·프리캐시 v169b) · `manifest.webmanifest` · `HANDOFF.md`. **세이브 형식 변화 없음.** v169 세이브 호환.


> **[v169]** 기준 **v169 (`?v=169&b=199`)** — **🔧 지시서 6항목: ① 금화 광고 500 원복 ② PK 반대 골문 수정(수비팀 박스 기준) ③ 걷어내기 문턱 3.8 → 8.2 ④ 1부 elite 매물 82~86 상한 엄격 보장 ⑤ 창단 뽑기 겹침 교체(뽑은 신인이 다음 카드에 밀려나던 문제) ⑥ i18n 라벨·문장 보완** (2026-12-13)
> 작업 기준 `origin/main` = **`79c0662`(v168c)**. 밸런스에서 만진 것은 ③ 걷어내기 판단 거리 하나뿐이고, 경제·체력·성장·시장 수치는 그대로다(새 기능 추가 없음).
> **① 금화 광고 500 원복 (`js/iap.js` · `js/game.js` · `js/i18n/v169-*.js`)** — `REWARD_DEFS.gold.amount` **600 → 500**, 안내 문구를 `광고를 끝까지 보면 금화 500을 받습니다` 로, 백과사전을 `1회 금화 500(하루 최대 1,500)` 으로, `adGoldAmt()` 폴백도 `'500'` 으로 맞췄다. 문구는 코드(iap.js) 한 곳에서 읽으므로 시트·버튼·보상 카드가 같은 값을 쓴다. 실측 — 광고 시트 `💰 금화 지원금 500`, 5초 테스트 광고 뒤 [보상 받기] → **금화 20,000 → 20,500(+500)** · 오늘 1/3 기록.
> **② PK 반대 골문 (`js/match.js`)** — 원인은 v156이 박스 판정을 `inPenaltyBox(atk)`(공격팀 기준)로 바꾼 것. 그러면 **수비팀 박스 안 반칙이 프리킥**이 되고 **공격팀 자기 박스 반칙이 우리 PK**가 된다(지시서의 'v162 회귀'는 증상 관측 시점이고, 코드 도입은 v156 `34eb70c`). 반칙을 범한 **수비수가 지키는 박스**(`inPenaltyBox(defender.side)`)로 되돌렸고, 같은 기준을 쓰던 두 곳(몸싸움 반칙 롤 `boxR`, 태클 `doTackle` 의 `boxy`)도 함께 고쳤다. 실측(실경기 중 `M.qaFoulAt`) — home이 away 박스(y=6)에서 반칙 → **home PK · 스팟 y=11(away 골문) · 키커 home · GK away** / away가 home 박스(y=148)에서 반칙 → **away PK · 스팟 y=143(home 골문) · 키커 away · GK home** / 박스 밖(y=60) → **프리킥(PK 카운터 0)**.
> **③ 걷어내기 문턱 (`js/match.js`)** — `V156.clearPress` **3.8 → 8.2**. 선수 토큰 지름이 약 8월드(SPR_H × TOKEN_R × 2)라 맞닿은 두 선수의 최소 중심 거리가 8 근처인데, 3.8 로 두면 `pressure`(가장 가까운 상대까지의 거리)가 그 아래로 내려갈 수 없어 걷어내기 판정이 영원히 성립하지 않았다. 실측(압박받는 약팀 · 수비 지시 · 90분 엔진 시뮬 ×3) — 3.8: **0회 / 0회 / 0회**, 8.2: **4 / 3 / 1회**(합 8회, 아웃렛 짧은 패스·전방 롱볼 우선, 빈 땅 걷어내기 1회). v155(9)의 '뻥축구'로 돌아가지 않는다.
> **④ 1부 elite 82~86 상한 (`js/data.js`)** — `mkEliteListing` 하향 보정 루프가 `if (p[k] > 6) … else break;` 라, 뽑힌 스탯이 6이면 **거기서 루프가 끝나** OVR 이 상한 위에 남았다. 6을 만나면 다른 스탯을 찾도록(시작 칸을 돌려 세 번 확인) 바꿨다. 실측 1,000시드 × 2매물 = 2,000건 — 수정 전 **21건(1.05%)이 87~90**, 수정 후 **0건(최소 82 · 최대 86)**. 2부 창 elite 0(손대지 않음).
> **⑤ 창단 뽑기 겹침 교체 (`js/game.js`)** — 5장이 늘 `ST·CF·CM·CB·GK` 라 **ST·CF 가 같은 FW 그룹**으로 겹친다. v168c 까지는 가상 명단에 방금 합류시킨 카드까지 넣고 최약체를 골라서, 앞에서 뽑은 신인이 다음 카드에 밀려나는 일이 있었다. ㉠ `fdDraftPlan` — 제외 후보는 **창단 전부터 있던 선수**만(정원 18 미만이면 교체 없음) ㉡ `fdDraftCommit` — 계획을 **한 번만 계산해 그대로 실행**(`fdSignPlayer(p, plannedOut)`)해 확인 화면과 실제 정리가 어긋나지 않는다 ㉢ 확인 화면 문구를 '같은 포지션의 가장 약한 선수부터, 그 포지션 기존 선수가 없으면 명단에서 가장 약한 선수'로 수정. 실측 — 5장 중 FW 2장이 기존 FW 최약체를 차례로 제외(ST 72 → ST 55 자리, CF 58 → LWF 60 자리), 확인 화면 5줄의 '제외' 칸에 신인 0, 확정 뒤 **18명 유지·뽑은 5명 전원 잔류**. 같은 명단에서 옛 규칙/새 규칙을 28가지 카드 조합으로 비교 — 옛 규칙 **28건 신인 제외**, 새 규칙 **0건**.
> **⑥ i18n (`js/game.js` · `js/i18n/v169-*.js` · `css/v169.css`)** — ㉠ 로비·전술판의 `실전 N` 을 `<em class="lp-k">실전</em> N` 으로 라벨을 떼어 사전 키('실전')에 걸리게 했다 — 영어 화면 `Live 73`(이전 `Siljeon 73`). ㉡ v168b 에서 문장 가운데에 끼어들어 사전을 깨뜨린 **'골키퍼는 이 소모의 1/3'** 과 컨디션 안내를 조각으로 나눠 6개 언어 사전(v169-en/ja/zhtw/vi/es/pt)에 넣었다 — 영어 실측 `Only players who appear lose condition; benched players recover +16 before the next match. · After a match Win -10~12 · Draw -13~15 · Loss -17~20 · Keepers lose only 1/3 of this · Medical room +4 · Free rest available · Kickoff gate 30`. ㉢ 광고 금화 500 문구도 6개 언어에 함께 넣었다.
> **검증** — `scripts/v169_check.py` **61 PASS / 0 FAIL** (로컬 웹서버 + 헤드리스 크로미움 **844×390 실클릭**): 광고 시트·백과사전 500 + 실제 수령 +500, 박스 안 반칙 4방향(PK 2 · 프리킥 1 · 박스 판정), 걷어내기 3.8 vs 8.2 90분 실측, elite 2,000건 스윕, 창단 뽑기 5장→확인→확정(계획=결과·18명 유지), 실경기 90분 완주(킥오프→2배속→후반→결과서), 영어/한국어 라벨·문장. **콘솔 오류 0 · HTTP 404 0 · NaN 0.** 스크린샷 `/workspace/downloads/v169_check/v169-01~15*.png`.
> **배포** — commit `0022d6cb`(main) · GitHub Pages **`built`** · 라이브 `index.html` md5 `99002aa09a83830e424cb8fe1b0777d0` = 로컬 일치(쿼리 `?v=169&b=199` 229곳 · 옛 `b=198` 0) · `sw.js` md5 `c37fe805bb2ec5e56f359d2dbc3548b3` 일치 · 라이브 844×390 실클릭 **타이틀 → [게임 시작] → 국가 선택** 정상 · 라이브 코드 `REWARD_DEFS.gold.amount = 500` · `clearPress = 8.2` · **콘솔 오류 0 · HTTP 4xx/404 0 · NaN 0** (`downloads/v169_check/v169-16-live-title.png` · `v169-17-live-newgame.png`). 라이브 90분 풀매치는 로컬 `scripts/v169_check.py` 의 실경기 90분 완주로 대체했다.
> **바뀐 파일** — `js/iap.js`(금화 500) · `js/game.js`(adGoldAmt·백과사전·condCostText·컨디션 안내 조각·livePowerTagHTML·fdDraftPlan/fdSignPlayer/fdDraftCommit·확인 문구·v102.plan QA 훅) · `js/match.js`(clearPress 8.2·inPenaltyBox(defender.side) 3곳·M.qaFoulAt) · `js/data.js`(mkEliteListing 하향 보정) · `js/i18n/v169-{en,ja,zhtw,vi,es,pt}.js`(신규) · `css/v169.css`(신규) · `index.html`(버전 쿼리 **229곳** `?v=169&b=199`·v169 css·사전 6줄) · `sw.js`(CACHE `dot-soccer-v169-20261213-1`·프리캐시 v169) · `manifest.webmanifest` · `scripts/v169_check.py`(신규) · `HANDOFF.md`. **세이브 형식 변화 없음.** v168c 세이브 호환.


> **[v168c]** 기준 **v168c (`?v=168&b=198`)** — **🔧 오픈 전 핫픽스: ① 승격 시즌 유망주 방출 전 경로 차단(정원 시트·방출 목록·선수 상세·IN/OUT 교환·빅클럽 오퍼) ② [P0] 창단 뽑기 정원 우회 → 끝내기 전 '누가 합류/제외되는지' 확인 화면 + 카드마다 '○○ 자리' 표시 ③ [P2] 뽑기 카드 정보 DOM 노출 제거(뒤집을 때 렌더) ④ [P1] 결과서 → 비서 보고 모달 2중 동선 정리 ⑤ [P1] 하프타임 팀 토크가 추천서를 덮던 문제 → 추천서 안에서 바로 고르기 ⑥ [P2] 경기 중 스킵 버튼 2개 밀착 정리** (2026-12-13)
> 호진 님 지시: **"방출도 막아"** + 5시즌 실플레이 QA(`downloads/v168b-5s/QA-report-v168b-5season.md`)의 P0 1건·P1 2건·P2 2건 수정. **밸런스·경제·체력 소모 수치는 한 곳도 건드리지 않았다**(버그·안내만). 작업 기준 `origin/main` = **`86678e4a`(v168b)**.
> **① 유망주 방출 차단 (`js/game.js`)** — v168b까지 가드는 이적시장 '내놓기'(`doListPlayer`)·'즉시 매각'(`doSellNow`)에만 있었다. 승격 시즌 유망주(=`originYouth && promoSeason === S.season`)를 **정원 초과 방출 시트(`openSquadFullSheet`)에서 방출하면 92% 회수(예: 12,550원)로 바로 팔리는 구멍**이 있어, 경로마다 흩어져 있던 판정을 한 곳으로 모았다. 이제 잠금 표시(`youthSellLockTag()` → `이번 시즌 방출 불가`)와 실제 차단을 **모든 매각·방출 경로**에 건다 — ㉠ 정원 시트 ㉡ '선수 방출' 목록(`openReleaseList`) ㉢ 선수 상세 방출 버튼(비활성 `이번 시즌 방출 불가 · 유망주 출신`) ㉣ 확인 모달(`openReleaseAsk`) ㉤ 실행 핸들러 `releaseFor()`(정원 시트·목록·상세가 모두 이 한 곳을 지난다) ㉥ `doScoutConfirm()`(IN/OUT 교환 — 교환 대상 목록에서도 빼고 몇 명을 뺐는지 안내) ㉦ `storyAceForOffer()`·빅클럽 오퍼 수락(현금화 경로). 실측 — 잠금 줄은 금액 대신 `유망주 / 이번 시즌 방출 불가`를 보여 주고, 몰래 눌러도 금화·명단이 그대로다(20,000 → 20,000, 선수단 18 → 18).
> **② [P0] 창단 뽑기 정원 우회 (`js/game.js`)** — 원인은 `fdSignPlayer()`가 같은 포지션 그룹의 최약체를 **아무 안내 없이** 교체하던 것. 18/18에서 카드 5장을 뽑으면 기존 5명이 보상·안내 없이 명단에서 사라졌다(새 유저가 첫 5분에 겪는 경로). 교체 설계 자체는 그대로 두고 **보이게** 만들었다 — ㉠ `fdDraftPlan()` 이 `fdSignPlayer` 와 같은 규칙을 가상 명단에서 미리 계산 ㉡ 뒤집은 카드 앞면 초상화 아래에 **`홍강민 자리`** 표시 ㉢ [뽑기 끝내기] → **확인 화면**(`fdDraftConfirmHTML`: `신인 홍길동 ST·OVR 66 합류 → 홍강민 ST·OVR 55 제외` 5쌍 + "1군은 18명까지 · 이적료 없음") → [카드 다시 보기] / [이대로 시작하기] ㉣ 완료 화면에 **`명단에서 빠진 선수`** 기록(빠진 이름·OVR 을 선수 필드 `p.replacedOvr/replacedPos` 로 남긴다). 확인 화면 단계에서는 명단이 아직 바뀌지 않고(18 → 18), 확정 뒤에도 18명이 유지된다.
> **③ [P2] 뽑기 카드 DOM 노출 (`js/game.js`)** — v168b까지 카드 앞면이 `?` 뒷면 뒤에 항상 렌더돼 있어 요소 검사로 이름·OVR·잠재·초상화 URL 이 읽혔다. **뒤집는 순간에만 앞면을 만든다**(`fdDraftCardInner` — 뒤집히지 않은 카드는 뒷면만 DOM 에 존재, 리플로우 1회로 회전 애니메이션 유지). 실측 — 뒤집기 전 5장 DOM 에 이름·`fdd-ov`·`background-image` 0건.
> **④ [P1] 결과서 → 비서 보고 2중 동선 (`js/game.js`)** — `closeModal()` 이 결과서를 닫으면 240ms 뒤 `secAfterMatch()` 로 비서 보고를 **자동으로 겹쳐** 띄워, 로비 킥오프까지 모달을 두 번 닫아야 했다(자동 연속 진행이 여기서 멈춤). 이제 결과서를 닫으면 **로비로 바로** 내려오고, 보고는 **로비 비서 배너(`직전 1:0 승리 · 보고할 일 N건 · 보고 보기`)** 로 안내한다(원할 때 연다 — 보고 내용·시즌 결산 동선은 그대로). 실측 — 닫은 뒤 모달 0, 배너 클릭 → 보고 열림.
> **⑤ [P1] 하프타임 팀 토크 ↔ 교체 추천서 (`js/game.js`)** — v113 순서(`팀 토크 시트 먼저 → 추천서`) 때문에 초보자용 [원클릭 교체]가 실제로는 두 단계였고, 시트가 추천서를 완전히 덮었다. 순서를 뒤집어 **추천서(또는 교체창)가 먼저** 열리고, 팀 토크 세 선택지가 **그 안에 한 줄로**(`talkInlineHTML` — 인라인 3버튼) 놓인다. 고르면 즉시 후반에 적용되고 패널은 그대로(선택 칩 표시). 별도 시트 경로(`wktalkopen`)는 남겨 두었다. 실측 — 하프타임에 모달 0 · [원클릭 교체] 즉시 클릭 · 교체 5/5 → 4/5 · 팀 토크 `fire` 적용.
> **⑥ [P2] 경기 중 스킵 버튼 (`js/game.js` · `css/v168.css`)** — `⏭ 스킵`(관리자)과 `⏭ 빠른 진행 · 스킵권 0`이 4px 간격으로 붙어 오클릭을 유도했다. ㉠ 관리자 모드에서는 빠른 진행 버튼을 **그리지 않는다**(로비 '다음 경기' 카드와 같은 규칙 — 같은 일을 하는 버튼 둘) ㉡ 스킵권 0장이면 붉은 danger 대신 **회색 `zero` 상태** + 툴팁 "스킵권 0장 — 누르면 광고로 3장" ㉢ `.m-qs` 양옆 8px 간격. 실측 — 관리자 모드 상단에 스킵 1개만, 일반 모드 스킵권 0은 `zero`(이웃 간격 8px), 로비 카드도 같은 상태.
> **검증** — `scripts/v168c_check.py` **65 PASS / 0 FAIL** (로컬 웹서버 + 헤드리스 크로미움 **844×390 실클릭**): 방출 잠금 3경로 + 핸들러 차단(금화·명단 불변), 새 게임 창단식 실클릭 → 뽑기 DOM 누출 0 → 5장 뒤집기 → 확인 화면 → 확정(18명 유지·빠진 5명 기록), 결과서 닫기 → 모달 0·배너 보고, 하프타임 추천서 우선·팀 토크 인라인·[원클릭 교체] 즉시, 스킵 버튼 상태·간격. **콘솔 오류 0 · HTTP 404 0.** 스크린샷 `downloads/v168c/v168c-01~15*.png`. `scripts/v168_check.py` 는 창단 뽑기 확인 단계·버전 문자열만 v168c에 맞춰 갱신했다(검사 항목 그대로).
> **배포** — commit `d3aca13f`(main) · GitHub Pages **`built`** · 라이브 `index.html` md5 `6715c886f6dd9d06236f773092b16409` = 로컬 일치(쿼리 `?v=168&b=198` 222곳) · 라이브 로비 로드 **콘솔 오류 0 · HTTP 4xx/404 0** (`downloads/v168c/v168c-16-live-title.png`). 라이브 90분 풀매치 재실행은 지시대로 생략.
> **바뀐 파일** — `js/game.js`(youthSellLockTag·releaseFor/openSquadFullSheet/openReleaseList/openReleaseAsk/선수 상세/scoutModal·doScoutConfirm/storyAceForOffer·오퍼 수락, fdDraftPlan·fdDraftSwapTag·fdDraftCardInner·fdDraftConfirmHTML·fdDraftCommit, fdDraftDone 분리, talkInlineHTML·advtalk·onHalftime, closeModal 결과서 동선, 스킵 버튼 마크업·quickBtnTitle) · `css/v168.css`(v168c 6블록) · `index.html`(버전 쿼리 222곳 `?v=168&b=198`) · `sw.js`(CACHE `dot-soccer-v168c-20261213-1`) · `manifest.webmanifest` · `scripts/v168c_check.py`(신규) · `scripts/v168c_push.py`(신규) · `scripts/v168_check.py`(확인 단계·버전) · `HANDOFF.md`. **세이브 형식 변화 없음.** v168b 세이브 호환(새 필드는 `p.replacedOvr/replacedPos` 표시용뿐이라 옛 세이브에서 undefined → 기록 생략).

> **[v168b]** 기준 **v168b (`?v=168&b=197`)** — **🔧 P0 핫픽스: ① FA컵 승부차기 무한 루프·나가기 뒤 남는 무대 ② 유소년 승격 1군 미반영·승격식 재요구 ③ 정원 초과 허용 ④ 로고 5연타 관리자 툴팁 노출 ⑤ 방출 가치 92% 표시 불일치 ⑥ 벤치 EXP 40%(교체 75%) ⑦ GK 체력·컨디션 소모 완화** (2026-12-13)
> 호진 님 지시(오픈 전 P0 3건 + 다듬기 3건 + 벤치 EXP 승인 "같이" + 추가 지시 "Gk체력소모 문제도"). 작업 기준 `origin/main` = **`7279873a`(v168)**.
> **① 승부차기 (`js/match.js` · `js/game.js`)** — 무한 동점 방지: **서든데스 상한 10라운드(총 15라운드 = 키커 30명)** 를 두고, 상한에도 동점이면 **결판 추첨으로 1골**을 넣어 반드시 승자를 만든다(`pkSoFinish` · `PK_SUDDEN_MAX`). 5시즌 리포트의 "33번째 키커 25:26 · 13분" 상황은 구조적으로 재발 불가. 무대 정리: **나가기·중단·경기 종료 시 `M.pkAbort()`** 로 오버레이·rAF·`PK.so` 를 함께 걷는다(예전엔 나가기 뒤 승부차기 화면이 남아 새로고침이 필요했다). **무대를 못 열면(pkOpen 실패) `__pkSoRun` 이 true 로 남아 경기가 영원히 끝나지 않던 막다른 길**도 시뮬 결산으로 즉시 마무리하도록 고쳤다. 검수용 `M.pkSoTie(true)`(계속 동점 강제) 추가.
> **② 유소년 승격 (`js/game.js`)** — 승격 자체는 정상이었고, 두 가지가 어긋나 있었다. ㉠ **승격 뒤 U-18 득점 기록이 남아 `reserveMVPCand()` 가 이미 1군에 올라간 선수를 MVP 로 다시 뽑아** 결산·홈에 '승격식'을 또 띄웠다(시트에는 "이미 1군으로 올라간 선수" 안내만) → **아카데미(intake)에 있는 선수만 후보**로 보고, 캐시된 승격식이 승격·방출로 사라지면 자동 재계산. ㉡ 승격 유소년이 벤치 7석 밖으로 밀리면 **경기 EXP 를 하나도 못 받았다** → ⑥의 '1군 전원 벤치 EXP'로 해소.
> **③ 정원 (`js/game.js`)** — 영입·유소년 승격·금카드·오픈 선물·협상 도장이 **한 관문 `squadGate(pending)`** 을 지난다(18/18 이면 무조건 기존 방출 시트 → 방출하면 원래 하던 일까지 한 번에). **특별 자리(오픈 선물)는 계정당 1칸으로 고정**(`openLegendN()` 상한 1)해 '18+2' 우회 불가. 표기 수정 — 머리칩 `18+1/18` → **`선수단 18/18 · 특별 1`**, 마이팀 **`벤치 8/7` → `벤치 7/7 · 특별 1`**(특별 선수는 벤치 7석을 차지하지 않고 8번째 카드로 따로 그린다).
> **④ 관리자 툴팁 (`js/game.js`)** — 호진 님 "관리자모드는 출시전 잠그면 돼". 기능(`?admin=1` · 로고 5연타)은 테스트용으로 그대로 두고 **일반 유저 화면에서 진입 방법을 알리는 문구만 제거** — 로고 `title` 툴팁 삭제, 3연타 진행 카운트 토스트는 **관리자 모드가 켜져 있을 때(끄는 방향)만** 표시, 관리자 칩 툴팁도 "관리자 모드 켜짐"으로 축약.
> **⑤ 방출 금액 (`js/game.js`)** — 지급률을 **`RELEASE_RATE = 0.92` · `releaseFeeOf()` 한 함수**로 모으고, 방출·즉시 매각·정원 시트·선수 상세가 모두 그 값을 쓴다. 아웃 창구 목록의 큰 숫자는 **`가치`(이적시장 100%)** 로 이름을 붙이고 방출 버튼은 **`방출 {실지급액}`** 으로 바꿔, 화면의 두 숫자가 무엇인지 헷갈리지 않게 했다(실측 표시 11,350 = 잔액 +11,350 = 토스트 11,350).
> **⑥ EXP 배율 (`js/match.js` · `js/game.js`)** — **선발 100% · 교체 투입 75% · 벤치 대기 40%**. 교체는 엔진이 `ratings` 에 `subIn` 표식을 남겨 구분하고, 벤치 대기는 **S.bench 7명이 아니라 1군 전원**에게 준다(벤치 밖으로 밀린 승격 유소년도 성장). 결과서 태그 `벤치 40%` / `교체 75%`, 백과사전·선수 상세 문구도 같은 값으로 교체.
> **⑦ GK 체력·컨디션 (`js/match.js` · `js/game.js`)** — 경기 중 체력 소모 **필드의 32%**(`V168B.gkDrain`), 경기 후 컨디션 소모 **필드의 33%**(`V168B.gkMatchCond`, `finishMatch` 가 `M.v168b()` 로 같은 값 참조). 실측 — 하프타임 체력 **GK 100 vs 필드 75**, 종료 뒤 컨디션 **GK −2~4 vs 필드 −9~12**.
> **검증** — `scripts/v168b_check.py` **34 PASS / 0 FAIL**(로컬 웹서버 + 헤드리스 크로미움 **844×390 실클릭**): 승부차기 실클릭 결판·상한 결판·나가기 무대 제거, 유소년 승격→1군·재로드 유지·승격식 재요구 0, 18+1/18 영입·승격 차단과 표기, 로고 툴팁 0·`?admin=1` 유지, 방출 표시액=증가액, **실제 90분 1경기(×2) 안에서 일시정지→선수 교체→재개** 후 EXP 100/75/40, 하프타임·종료 GK 체력·컨디션 비교. **콘솔 오류 0 · HTTP 404 0.** 스크린샷 `downloads/v168b/v168b-01~13*.png`.
> **바뀐 파일** — `js/match.js`(V168B·GK 소모·subIn·PK_SUDDEN_MAX·pkAbort·pkSoTie) · `js/game.js`(pkSoOpen 폴백·pkAbort 연결·reserveMVPCand/ceremony·awardMatchExp 100/75/40·GK 컨디션·squadGate·openLegendN 상한·표기 3곳·releaseFeeOf/RELEASE_RATE·관리자 문구) · `index.html`(버전 쿼리 222곳 `?v=168&b=197`) · `sw.js`(CACHE `dot-soccer-v168b-20261213-1`) · `manifest.webmanifest` · `scripts/v168b_check.py` · `scripts/v168b_push.py` · `HANDOFF.md`. **세이브 형식 변화 없음.** v168 세이브 호환.

> **[v168]** 기준 **v168 (`?v=168&b=196`)** — **🔧 오픈 전 밸런스·최종 마감 패치: ① 1부 승격 요요 완화(이적시장 82~86 즉시전력 2명 보장) ② 표시 전력↔경기 판정(컨디션) 일치 ③ 지난 지시서 누락 점검(금화 광고 600 복원) ④ 창단식·뽑기 문구 자연 한국어 + 회전 안내 한국어 고정 ⑤ 전 구간 실기 검증** (2026-12-13)
> 호진 님 지시(오픈 전 마감 5항목 · 새 기능 추가 금지). 작업 기준 `origin/main` = **`91e4ca64`(v167)**.
> **① 1부 요요 완화 (`js/data.js` · `js/game.js`)** — `DS.makeMarketListings(count, seed, {div})` 에 **부(部) 인자**를 넘긴다(이적 창 3곳: `freeMarketRefresh`·`ensureMarket`·`menuRefresh` 경로). **1부 창에서는 매물 8명 중 마지막 2명을 `mkEliteListing()` 으로 OVR 82~86** 으로 만든다 — 등급은 금 고정, **기본기 s·t·p 를 8~9로 직접 잡아** 표시 OVR과 경기 판정 능력이 함께 오른다(레벨만 올려 숫자만 키우는 방식 금지). 나이·잠재(89)·롤·몸값·주급·얼굴 고유 배정은 종전 규칙 그대로다(경제 구조 불변). **2부 창은 손대지 않았다** — 실측 2부 매물 `[53,65,81,63,46,80,47,70]`(최고 81은 레전드 추첨), 1부 `[61,61,79,66,56,68,85,82]`(즉시전력 85·82). 매물에 `elite:true` 표식을 남겨 검수·표시가 같은 값을 본다.
> **② 표시 전력 ↔ 경기 판정 (`js/data.js` · `js/match.js` · `js/game.js` · `css/v168.css`)** — v167까지 화면의 '전력'은 컨디션을 보지 않아, 체력 30인 팀도 100인 팀과 같은 숫자를 보여 줬다(엔진은 폼 계수 0.84로 실제로 더 약하게 뛰었다). 폼 곡선을 **`DS.formOf` 한 곳으로 옮기고**(match.js `formOf` 가 그걸 읽는다), **`DS.condAdjPower(cond)` = round((formOf−1)×12)** 를 화면과 엔진이 함께 쓴다. 엔진은 킥오프 `powerGap` 에 `teamOvr.home/away += condAdjPower(양 팀 컨디션)` 를 더하고, 화면은 로비 팀 줄·배지와 전술판 헤더에 **`전력 76 [실전 74]`** 로 같은 값을 보여 준다(반올림해 같으면 표기 생략). 실측 — 컨디션 30: 표시 `전력 76 · 실전 74`, 엔진 `home 74.1 / away 70.8 / gap 3.3`, 폼 0.84. 보정 폭은 ±3 OVR로 묶었다.
> **③ 지난 지시서 누락 점검** — 30일 감독 패스 3,900원 단일 통합(상점 패스 탭에서 확인) · 스킵 광고 하루 3회(3장) · **금화 광고 600**(v145에서 500으로 내렸던 것을 지시값 600으로 복원 — `js/iap.js` REWARD_DEFS.gold, 백과사전 표기 1회 600·하루 최대 1,800) · 시즌 시상식 모달 · 트로피 캐비닛 6종 · 쿠폰 4종(ELEVENOPEN·COACHSTYLE·MANGOCLUB·WELCOMEFAN) · 실제 MP3 BGM 2곡(`assets/bgm/lobby.mp3` 2.24MB · `match.mp3` 2.22MB) — **7종 모두 코드·실클릭으로 정상 연결 확인, 새로 보완한 것은 금화 광고 600 하나.**
> **④ 문구 정리 (`js/game.js` · `js/i18n.js` · `js/i18n/v168-{en,ja,zhtw,vi,es,pt}.js` 신규)** — 창단 선수 뽑기: `탭해서 공개`→**눌러서 확인**, `무료 재추첨`→**공짜로 다시 뽑기**, `드래프트 완료`→**뽑기 끝내기**, 제목 `창단 드래프트 — 카드 다섯 장을 뒤집으세요`→**창단 선수 뽑기 — 카드 다섯 장을 뒤집어 보세요**, 안내 `입단 즉시 1군 명단에 이름을 올려요`→**바로 1군 명단에 들어갑니다**. **문구-동작 불일치 1건 수정** — v167까지 5장을 다 뒤집어도 CF 포메이션이면 `CF는 … 섀도우 자리` 안내만 남아 [드래프트 완료]를 누르라는 말이 사라졌다 → `fdDraftHintHTML()` 한 곳에서 **완료 문구 먼저 + CF 안내 덧붙임**. 구단 단계 영어 라벨 `MY CLUB`→**내 구단**, 국가 안내 기계번역투(`알아서 만들어집니다 … 여기서 바꾸시는 분은 아직 못 봤습니다`)→**자동으로 만들어집니다 … 나중에 새 게임을 시작할 때 다시 고를 수 있습니다**. **세로 회전 안내는 영어 브라우저에서도 한국어 고정** — `#rotate` 에 `data-i18n-keep` 를 달고 `js/i18n.js` 의 `doText`·`doAttr`·`apply` 가 그 구역을 건너뛴다(기계번역 사전이 '가로 화면 전용 게임'을 영어로 바꾸고 있었다).
> **창단식 재노출 점검** — 새 세이브로 창단 완료 뒤 재로드·국가 선택 직후 재로드 모두 **국가 선택 재노출 0**([게임 시작] → 세이브 복귀). v164 관찰 건은 이번 버전에서 재현되지 않았다.
> **⑤ 실기 검증** — `scripts/v168_check.py` **47 PASS / 0 FAIL**(로컬 웹서버 + 헤드리스 크로미움, 844×390 실클릭 · 영어 브라우저 · 390×844): 새 게임 창단식(국가→구단→감독→뽑기 5장→브리핑)→로비 · 재로드 2종 · **1부/2부 이적 협상실** · 컨디션 30 전력 표기와 엔진 gap · **실제 90분 1경기(×2 배속) 킥오프→하프타임 팀 토크 건너뛰기→수석코치 추천서 [그대로 후반 시작]→종료→결과서→2/38R** · 상점/이적센터·마이팀(감독실) · 쿠폰·광고·패스·트로피·38R 시뮬 시상식 · 영어 브라우저 회전 안내 한국어 · 390×844 세로 안내. **콘솔 오류 0 · HTTP 4xx/404 0.** 스크린샷 `downloads/v168/v168-01~21*.png`.
> **바뀐 파일** — `js/data.js`(V168·mkEliteListing·makeMarketListings div/elite·formOf·condAdjPower) · `js/match.js`(formOf→DS.formOf · powerGap 컨디션 반영) · `js/game.js`(부 인자 3곳·condPowAdj/livePower/표기 3곳·fdDraftHintHTML·문구·qaCfg livePower) · `js/iap.js`(금화 600) · `js/i18n.js`(data-i18n-keep) · `js/i18n/v168-*.js` 6개 신규 · `css/v168.css` 신규 · `index.html`(버전 쿼리 222곳·v168 css·사전 6줄·rotate keep) · `sw.js`(CACHE `dot-soccer-v168-20261213-1`·프리캐시) · `manifest.webmanifest` · `scripts/v168_check.py` · `scripts/v168_push.py` · `HANDOFF.md`. **세이브 형식 변화 없음.**

> **[v167]** 기준 **v167 (`?v=167&b=195`)** — **🎨 감독실 히어로: 감독 50명 8등신 리얼 전신 일러스트 완성(SD 원본 → 8등신 전신 50장) + 왼쪽 SD 전신 · 가운데 정보 · 오른쪽 8등신 전신 3열 상세창** (2026-12-13)
> 감독실 상세창에 **SD 전신은 왼쪽에 큼직하게, 비서처럼 8등신 리얼 비율 전신은 오른쪽에 나란히** 세우는 작업의 **완성 배포**. v166까지 `m01`·`m02` 시안만 있던 것을 **`m03~m50` 48명 추가 생성**해 50명 전원이 8등신 전신을 갖는다.
> **생성** — 각 감독의 SD 원본 `assets/managers/mXX.png` 를 `images --edit` 레퍼런스로 넣고, 얼굴·헤어·수염·안경·피부톤·수트 색·소품(작전판·휘슬·우산·서류·공·태블릿)을 그대로 유지한 **8등신 리얼 비율 전신**을 뽑았다. 문구는 50명 공통 템플릿(얼굴 동일성 + 전신 머리끝~신발 + 정면 + 순수 마젠타 #FF00FF 배경 + `polished semi-realistic anime game art, soft thin line art`). 여성/중성 감독(`m13`·`m16`·`m21`·`m31`·`m38`·`m46`)은 SD 그림에 그려진 대로만 묘사해 원본 인상과 어긋나지 않게 했다.
> **누끼·규격** — `/workspace/ds-v167-work/tall_process.py` 그대로: 테두리 색 표본(중앙값) + 플러드필 크로마키 → 디스필 → 알파 bbox 크롭 → **높이 1071px** → RGBA **webp(q92)** `assets/managers/tall/m01~m50.webp`(50장 총 3.4MB, 장당 51~99KB). 비서 전신(`assets/secretaries/*_full_1.webp`, 높이 1071)과 같은 규격이라 나란히 세워도 키가 맞는다.
> **검수** — 50명 몽타주 `downloads/v167/v167-managers-tall-50.jpg`(+ 확대 `zoom_a/zoom_b.jpg`, 얼굴 크롭 `heads.jpg`, SD↔8등신 페어 `v167-pairs-a/b.jpg`)를 눈으로 확인: **머리카락 사이 흰 공백 0 · 잘린 컷 0 · 비율 이상 0**. 배경 잔여는 육안 0, 자동 측정상 50장 합계 12px(의상 내 분홍 하이라이트 수준). **재생성 1장** — `m07`은 이젤 작전판이 화면 절반을 차지해 인물이 작아지고 발이 잘려 보여 **작은 전술 클립보드를 왼팔에 끼고 지시하는 자세**로 다시 뽑았다(현재 319×1071).
> **코드** — `js/data.js`: `MGR_TALL` 을 `01~50` 전원 등록(`for` 루프). `js/game.js`·`css/style.css`: 시안에서 확정한 `.mhero` 3열(왼쪽 SD 132px · 가운데 정보 · 오른쪽 8등신 `height:244px`) 그대로. 추가로 `.mhero-form .sync` 에 `white-space:nowrap` 을 넣어 긴 라인업 문구에서 '시너지 ON' 칩이 '시 / 너지 ON' 으로 쪼개지던 것을 고쳤다.
> **검증** — 로컬 웹서버 + 헤드리스 크로미움 **844×390 실클릭**: 타이틀 [게임 시작] → 로비 → **마이팀** 탭 → **감독실** 버튼 → 감독실 상세창. 표본 5명(`m01` 김두식 · `m07` 진선우 · `m13` 문정아 · `m31` 문세진 · `m50` 백서진) 모두 **오른쪽 8등신 전신이 자연 크기(402/319/377/351×1071)로 로드**(`img.complete && naturalWidth>0`), 왼쪽 SD 132px·정보 칸 겹침 0, 후보 감독 카드 4장 head 로드 OK, 보유 감독 목록 로드 OK. **390×844** 세로형은 가로 전환 안내 화면 정상. **콘솔 오류 0 · HTTP 4xx/404 0**, 감독 전신 **50장 전수 HTTP 200**(`scripts/v167_check.py`).
> **바뀐 파일** — `assets/managers/tall/m01~m50.webp`(50장, 신규 48) · `js/data.js`(`MGR_TALL` 50명) · `css/style.css`(`.sync` 줄바꿈) · `index.html`(버전 쿼리 215곳 `?v=167&b=195`) · `sw.js`(CACHE `dot-soccer-v167-20261213-1`) · `manifest.webmanifest`(start_url) · `scripts/v167_check.py` · `scripts/v167_push.py` · `HANDOFF.md`. **세이브 형식 변화 없음.**

> **[v166]** 기준 **v166 (`?v=166&b=194`)** — **🎨 선수 초상화 다양화 배치 7(마지막): 남은 59장(필드 41 · GK 18) 표정·포즈 교체 + head 썸네일 동시 교체 — 누적 700/700 전수 완료** (2026-12-13)
> 호진 님 지시(v152) "케릭터들도 같은표정 풍선껌등.. 똑같은 포즈,표정이 너무 많아 더 다양하게"의 **마지막 배치**. 앞선 v152(41)·v153(100)·v154(100)·v155(101)·v163(100)·v164(100)·v165(100)에서 바꾼 641장을 빼고 **남은 59장 전부** — 필드 41장 `p638~p653`·`p655~p670`·`p672~p680`, GK 18장 `p681~p687`·`p689~p699`. (`p654`·`p671`·`p688`은 앞 배치에서 이미 교체, `p688`도 GK였다.) 목록은 `downloads/v166/remaining_59.txt`.
> **GK 18장** — `pools.json` gk 목록과 대조해 확인하고 **글러브 낀 GK 전용 포즈 18종**을 하나씩 배분: 옆으로 다이빙 스트레치 · 펀칭 · 두 장갑 들고 지시 · 가슴 캐치 · 골킥 준비 · 한 무릎에 공 안고 지목 · 낮은 준비 자세 · 높은 공 쳐내기 · 언더스로 롤 · 각 좁히기 · 낮은 다이빙 · 머리 위로 롱스로 · 수비 지목 · 힙에 공 + 장갑 지목 · 하이크로스 캐치 · 무릎에 손 짚고 숨 고르기 · 장갑 위로 박수 · 공 토스.
> **필드 41장** — 자세 풀 142종에서 v165에 쓰지 않은 45종 중 위험 자세 4종(쌓인 공 더미·누워 다리 들기·골대 기둥에 기대기·공으로 얼굴 가리기)을 뺀 41종, 표정 16종 순환 → **(자세,표정) 조합 중복 0**. 공더미·골대 그물·빈 작전판 같은 소품이 함께 그려지던 위험을 피했다.
> **누끼·규격** — v164·v165의 **테두리 색 표본 + 플러드필** 크로마키 그대로(분홍·보라 유니폼 내부 불투명 유지) → **내용 높이 390·중심 (200,200)·하단 395** 400×400 정규화. 전 59장 **마젠타 잔여 0 · 테두리 접촉 0**. 다이빙 2장(`p681` 높이 264 · `p692` 높이 306)만 폭 396 제한으로 높이가 낮다.
> **재생성 2장** — `p676` 빈 흰 사각형(작전판)만 크게 그려져 얼굴이 가려짐 → **이마에 손 얹고 먼 곳 보는 자세**로 교체 · `p680` 옆에 알 수 없는 노란 구조물(깃대)이 함께 그려짐 → **두 손 입에 대고 외치는 자세**로 교체. 재생성 후 둘 다 높이 390·키트 색 유지.
> **head 썸네일** — 기존 head 썸네일을 템플릿으로 다중 스케일 매칭해 얼굴 크롭(264px 폭). 점수가 낮거나 얼굴이 프레임을 벗어난 **15장**(`p638`·`p645`·`p650`·`p653`·`p657`·`p663`·`p674`·`p675`·`p676`·`p678`·`p684`·`p690`·`p691`·`p696`·`p699`)은 실루엣 머리 폭·머리 중심으로 좌표를 다시 계산. 21px 원형 프레임 기준 59장 전부 눈·코·입·턱이 보이는 것을 눈으로 확인.
> **검수** — 59장 전신·head 몽타주 눈 검수(`downloads/v166/v166-batch7-portraits.jpg`·`v166-batch7-heads.jpg`), 원본↔신규 페어 20장(`v166-pairs-a/b/c.jpg`)으로 머리·피부·유니폼 동일성 확인 — 키트 색 이탈 없음.
> **검증** — 로컬 웹서버 + 헤드리스 크로미움 **844×390 실클릭**: 타이틀 [게임 시작] → 저장 세이브 로드 → 창단 안내 닫기 → 로비 → **마이팀** 탭 → **head 18/18 로드 OK**(21px 원형, 자연 크기 264) → 선수 상세(전신) → 클럽·S매치 탭 → 이적 센터 → **이적 협상실 매물에서 신규 `p680` 카드 → 선수 상세 전신 표시 확인**. **390×844 세로형**은 가로 전환 안내 화면 정상. `?v=166&b=194` · `CACHE='dot-soccer-v166-20261213-1'` · **콘솔 오류 0 · HTTP 4xx/404 0**, 신규 자산 118장(전신 59 + head 59) 전부 200 (`scripts/v166_check.py`).
> **바뀐 파일** — `assets/portraits/p*.png` 59장 · `assets/portraits/head/p*.png` 59장 · `index.html`(버전 쿼리 215곳) · `sw.js`(CACHE·주석) · `manifest.webmanifest`(start_url) · `scripts/v166_check.py` · `scripts/v166_push.py` · `HANDOFF.md`. **JS·세이브 형식 변화 없음.** → **초상화 700/700 전수 교체 완료.**

> **[v165]** 기준 **v165 (`?v=165&b=193`)** — **🎨 선수 초상화 다양화 배치 6: 700장 중 100장(전원 필드) 표정·포즈 교체 + head 썸네일 동시 교체 — 누적 641/700 · 남은 59장** (2026-12-13)
> 호진 님 지시(v152) "케릭터들도 같은표정 풍선껌등.. 똑같은 포즈,표정이 너무 많아 더 다양하게"의 6번째 배치. 앞선 v152(41)·v153(100)·v154(100)·v155(101)·v163(100)·v164(100)에서 바꾼 541장을 빼고 파일명 순서로 **`p531~p636` 중 이미 교체된 `p535`·`p552`·`p569`·`p586`·`p603`·`p620` 제외 100장** — `pools.json` gk 목록과 대조해 **이 구간 GK 0명(전원 필드)** 확인. 목록은 `downloads/v165/batch6_list.txt`, 남은 59장 목록은 `downloads/v165/remaining_59.txt`.
> **방식** — 각 원본 `assets/portraits/pXXX.png` 를 `images --edit` 레퍼런스로 넣어 인물 동일성(머리 모양·머리색·피부·유니폼)을 유지하고 포즈·표정만 교체. **자세 100종 전부 서로 다름**(자세 풀 142종 = 기존 118 + 신규 24, 스텝 순환 · 표정 16종, (자세,표정) 조합 중복 0). 새 자세: 메디신볼 밀기·아이스박스에서 물병 꺼내기·작전판 들기·휘슬 물고 지시·엎드려 턱 괴기·외발로 공 무릎에 올리기·팔짱+어깨로 더미 기대기 등.
> **누끼·규격** — v164의 **테두리 색 표본 + 플러드필** 크로마키 그대로 사용(분홍·자홍 유니폼 내부 불투명 유지) → **내용 높이 390·중심 (200,200)·하단 395** 400×400 정규화. 전 100장 **마젠타 잔여 0 · 테두리 접촉 0 · 높이 390**(가로 자세 없음).
> **재생성 4장** — `p579` 코너 깃발이 알 수 없는 노란 구조물로 그려져 **한 손 허리·공 옆에** 자세로 교체 · `p589` 골대 그물이 오른쪽에 잘려 남아 **주장 완장 차는 자세**로 교체 · `p596` 누운 자세가 폭 제한에 걸려 **높이 304** 로 작아져 **한 무릎 꿇고 공 위에 두 손**으로 교체 · `p623` 쌓인 공 더미에 몸이 가려져 **두 손 뒤로·한 발 공 위**로 교체. 재생성 후 4장 모두 높이 390.
> **head 썸네일** — 기존 head 썸네일을 템플릿으로 신규 전신에서 다중 스케일 매칭해 얼굴 크롭(264px 폭). 어긋난 **13장**(`p549`·`p550`·`p572`·`p574`·`p577`·`p579`·`p583`·`p587`·`p599`·`p606`·`p610`·`p612`·`p625`)은 실루엣 머리 폭·머리 중심으로 좌표를 직접 계산해 지정. 21px 원형 프레임 기준 100장 전부 눈·입·턱이 보이는 것을 눈으로 확인.
> **검수** — 100장 전신·head 몽타주를 눈으로 확인(`downloads/v165/v165-batch6-portraits.jpg`·`v165-batch6-heads.jpg`), 원본↔신규 색 비교(토르소·머리 ΔE 상위 15장) 페어로 인물 동일성 확인 — 키트 색 이탈 없음.
> **검증** — 로컬 웹서버 + 헤드리스 크로미움 **844×390 실클릭**: 타이틀 [게임 시작] → 저장 세이브 로드 → 로비 → **마이팀** 탭 → **head 18/18 로드 OK**(21px 원형, 자연 크기 264×198~264) → **선수 상세**에서 신규 `p599` 전신이 400×400 자연 크기로 표시 → 클럽·S매치 탭. **390×844 세로형**도 로드 확인. `?v=165&b=193` · `CACHE='dot-soccer-v165-20261213-1'` · **콘솔 오류 0 · HTTP 4xx/404 0** · 신규 자산 200장(전신 100 + head 100) 전부 200 (`scripts/v165_check.py`).
> **바뀐 파일** — `assets/portraits/p*.png` 100장 · `assets/portraits/head/p*.png` 100장 · `index.html`(버전 쿼리 215곳) · `sw.js`(CACHE·주석) · `manifest.webmanifest`(start_url) · `scripts/v165_check.py` · `scripts/v165_push.py` · `HANDOFF.md`. **JS·세이브 형식 변화 없음.**

> **[v164]** 기준 **v164 (`?v=164&b=192`)** — **🎨 선수 초상화 다양화 배치 5: 700장 중 100장(전원 필드) 표정·포즈 교체 + head 썸네일 동시 교체 + v163 잔여 `p337`·`p350` 배경 사각 재누끼 — 누적 541/700 · 남은 159장** (2026-12-13)
> 호진 님 지시(v152) "케릭터들도 같은표정 풍선껌등.. 똑같은 포즈,표정이 너무 많아 더 다양하게"의 5번째 배치. 앞선 v152(41)·v153(100)·v154(100)·v155(101)·v163(100)에서 바꾼 441장을 빼고 파일명 순서로 **`p425~p530` 중 v152 교체분(`p433`·`p450`·`p467`·`p484`·`p501`·`p518`) 제외 100장** — 이 구간은 **전원 필드 선수**(GK 없음). 목록은 `downloads/v164/batch5_list.txt`, 다음 배치는 `p531`부터.
> **방식** — 각 원본 `assets/portraits/pXXX.png` 를 `images --edit` 레퍼런스로 넣어 인물 동일성(머리 모양·머리색·피부·유니폼)을 유지하고 포즈·표정만 교체. **자세 100종 전부 서로 다름**(자세 풀 118종에서 스텝 순환 · 표정 16종 순환, (자세,표정) 조합 중복 0). 자세는 팔짱·모자 챙 인사·공 위에 앉기·드리블·무릎 슬라이딩·물병·유니폼으로 얼굴 닦기·헤딩·발등 리프팅·주장 완장·코너 깃발·벤치에 앉기 등.
> **누끼·규격** — 순수 마젠타(#FF00FF) 크로마키 → **내용 높이 390·중심 (200,200)·하단 395** 400×400 정규화(v152~v163과 동일). 이번 배치는 크로마키를 **테두리 색 표본 + 플러드필** 방식으로 바꿔, 분홍·자홍 유니폼 내부가 반투명해지던 v152~v163 파이프라인의 결함(분홍 키트가 탁해짐)을 없앴다. 전 100장 **마젠타 잔여 0 · 테두리 접촉 0**. 가로로 누운 자세 1장(`p475` 높이 349)만 폭 396 제한으로 높이가 낮다.
> **v163 잔여 2장** — `p337`·`p350` 은 v163에서 키트 색이 돌아오지 않아 원본으로 되돌아가 있던 파일로, **알파에 적색 반투명 사각 패널(알파 41~60)이 남아** 있었다. 플러드필 방식으로 패널·테두리 번짐을 제거하고 **내용 높이 390·하단 395** 로 재정규화, head 썸네일도 같은 방식으로 재누끼. 두 장 다 **마젠타/잔여 0**.
> **head 썸네일** — 기존 head 썸네일을 템플릿으로 신규 전신에서 다중 스케일 매칭해 얼굴 크롭(264px 폭). 어긋난 **10장**(`p427`·`p444`·`p445`·`p448`·`p480`·`p489`·`p497`·`p505`·`p519`·`p522`)은 좌표를 직접 지정. 4px 원형 프레임 기준 100장 전부 눈·입이 보이는 것을 눈으로 확인.
> **재생성** — 키트 색이 원본과 달라진 `p526`(분홍 → 올리브/남색)을 3회 재생성해 원본 분홍·보라 키트로 복원. `p512` 는 골대 그물이 함께 그려져 배경에 철망이 남아 **그물 없는 자세로 재생성**.
> **검증** — 로컬 웹서버 + 헤드리스 크로미움 **844×390 실클릭**: 타이틀 [게임 시작] → 저장 세이브 로드 → 로비 → **마이팀** 탭 → **head 18/18 로드 OK** → 선수 상세(전신 400×400) → 이적시장·클럽 탭. **390×844 세로형**도 로드 확인. `?v=164&b=192` · `CACHE='dot-soccer-v164-20261213-1'` · **콘솔 오류 0 · HTTP 4xx/404 0** (`scripts/v164_check.py`).
> **바뀐 파일** — `assets/portraits/p*.png` 102장(신규 100 + `p337`·`p350`) · `assets/portraits/head/p*.png` 102장 · `index.html`(버전 쿼리 215곳) · `sw.js`(CACHE·주석) · `manifest.webmanifest`(start_url) · `scripts/v164_check.py` · `scripts/v164_push.py` · `HANDOFF.md`. **JS·세이브 형식 변화 없음.**

> **[v163]** 기준 **v163 (`?v=163&b=191`)** — **🎨 선수 초상화 다양화 배치 4: 700장 중 100장(필드 72 · GK 28) 표정·포즈 교체 + head 썸네일 동시 교체 — 누적 441/700 · 남은 259장** (2026-12-13)
> 호진 님 지시(v152) "케릭터들도 같은표정 풍선껌등.. 똑같은 포즈,표정이 너무 많아 더 다양하게"의 4번째 배치. v152(41장)·v153(100장)·v154(100장)·v155(101장)에서 바꾼 341장을 빼고 파일명 순서로 **`p323~p424` 중 v152 교체분(`p399`·`p416`) 제외 100장**. 이 구간 앞머리 **`p323~p350` 28장이 GK**(`pools.json` gk 목록 기준)라 GK 전용 포즈를 넣었다. 목록은 `downloads/v163/batch4_list.txt`, 다음 배치는 `p425`부터.
> **방식** — 각 원본 `assets/portraits/pXXX.png` 를 `images --edit` 레퍼런스로 넣어 인물 동일성(머리 모양·머리색·피부·유니폼)을 유지하고 포즈·표정만 교체. **자세 100종 전부 서로 다름**(자세 100 · 표정 16종 스텝 순환, (자세,표정) 조합 중복 0). **GK 28장** 은 글러브를 낀 전용 포즈 28종 — 옆으로 다이빙·펀칭·양손 높이 들고 지시·가슴 캐치·골킥 준비·한 무릎 꿇고 공 안기·낮은 준비 자세·크로스바 위로 쳐내기·언더스로 롤·각 좁히기·발밑 스매싱 다이브·머리 위로 롱스로·수비 지목·골대 기둥 차고 전진·반대쪽 낮은 다이빙·팔짱·하이크로스 캐치·포스트 점프·무릎에 손 짚고 숨 고르기·장갑 위로 박수·앉아서 공 안고 손 들기·공 토스·가슴 스트레칭·옆 stance·굴러오는 공 앞 다이빙·물병·양주먹 세리머니·골라인 준비 자세.
> **누끼·규격** — 순수 마젠타(#FF00FF) → 크로마키(언프리멀티플라이+디스필) → 투명 → **내용 높이 390·중심 (200,200)·하단 395** 400×400 정규화(v152~v155와 동일). 전 100장 **마젠타 잔여 0 · 테두리 접촉 0**. 가로로 누운 다이빙 2장(`p323` 높이 317 · `p333` 높이 255)만 폭 396 제한으로 높이가 낮다.
> **head 썸네일** — 기존 head 썸네일을 템플릿으로 신규 전신에서 다중 스케일 매칭해 얼굴 크롭(264px 폭). 매칭이 어긋난 **9장**(`p323`·`p330`·`p339`·`p361`·`p373`·`p376`·`p402`·`p407`·`p413`)은 좌표를 직접 지정. `p377` 은 비보를 머리에 뒤집어쓰는 포즈라 얼굴이 가려져 **비보를 목까지 내린 포즈로 재생성**. 4px 원형 프레임 기준으로 100장 전부 눈·입이 보이는 것을 눈으로 확인.
> **재생성** — 키트 색이 원본과 달라진 5장(`p334`·`p337`·`p347`·`p350`·`p393`)을 다시 생성해 `p347`(보라)·`p350`(분홍)은 원본과 일치. `p334`·`p337`(원본 분홍 GK → 금색/갈색)·`p393`(원본 보라 → 남색)은 3회 재시도에도 색이 돌아오지 않아 그대로 두었다 — 머리·피부·포즈는 동일, 키트 색만 다르다.
> **검수** — 100장 전신·head 몽타주를 눈으로 확인(`downloads/v163/v163-batch4-portraits.jpg`·`v163-batch4-heads.jpg`)하고 원본↔신규 페어(`downloads/v163/v163-batch4-heads.jpg`)로 인물 동일성 확인.
> **검증** — 로컬 웹서버 + 헤드리스 크로미움 **844×390 실클릭**: 타이틀 [게임 시작] → 저장 세이브 로드 → 로비 → **마이팀** 탭 → **head 18/18 로드 OK**(자연 크기 264×198~290, 21~28px 원형 프레임) → 선발 클릭 → 선수 상세 → 이적시장·클럽 탭. **390×844 세로형**도 로드 확인. `?v=163&b=191` · `CACHE='dot-soccer-v163-20261213-1'` · **콘솔 오류 0 · HTTP 4xx/404 0** (`scripts/v163_check.py`).
> **바뀐 파일** — `assets/portraits/p*.png` 100장 · `assets/portraits/head/p*.png` 100장 · `index.html`(버전 쿼리 215곳) · `sw.js`(CACHE·주석) · `manifest.webmanifest`(start_url) · `scripts/v163_check.py` · `HANDOFF.md`. **JS·세이브 형식 변화 없음.**

> **[v162]** 기준 **v162 (`?v=162&b=190`)** — **🎁 ⑬ 최초 '2부 승격' 금카드 무료 영입 — 조건을 '2부 우승(1위)'에서 '2부 승격 확정'으로** (2026-12-13)
> 호진 님 — 2부 우승 때만 주던 금카드를 **2부 승격이 확정되면** 주도록.
> **바뀐 것** — `awardGoldGift(div, rank, outcome)` 의 지급 조건을 `div === 2 && rank === 1` → **`div === 2 && outcome === '승격'`**.
> · **1위(우승) · 2위(직행 승격) · 3~6위 승격 플레이오프 승리 모두 지급**. PO 탈락·1부(우승 포함)는 지급 없음. 세이브당 1회(`S.goldGiftDone`)는 그대로 — 반복 승격 파밍 방지.
> · 보상 로그에 경로를 남긴다: `S1 2부 승격 보상(2부 리그 우승 / 2부 리그 2위 승격 / 2부 승격 플레이오프 승리) — 금카드 … 무료 영입 대기`.
> · 문구 정리: 결산·시상식 카드 `🎁 2부 승격 보상` · 영입 시트 `2부 승격 보상 · 무료 영입` · 영입 로그 `· 2부 승격 보상`. 6개 언어 사전(`js/i18n/v145-*.js`) 키도 `🎁 2부 승격 보상`으로 교체.
> · QA 훅 `DS.game.v145.leagueTitle(div, rank)` — 순위 인자를 받게 넓혔다(1위 호출은 예전과 같은 결과).
> **검증** — `scripts/v162_check.py` **16 PASS / 0 FAIL**: 2부 1위 · 2위 직행 · 3~6위 PO 승리(반복 실행해 승격 확인) 지급 O / PO 탈락 지급 X / 1부 1위·5위 지급 X / 같은 세이브에서 승격 결산 2회 → 1장만 / [금카드 영입] → 선수단 +1 · 로그 문구 / 결산 카드 문구(옛 '2부 우승 보상' 없음) / 콘솔 오류 0 / `?v=162` 반영.
> **바뀐 파일** — `js/game.js` · `js/i18n/v145-{en,ja,zhtw,vi,es,pt}.js` · `index.html`(버전 쿼리 215곳) · `sw.js`(CACHE) · `manifest.webmanifest` · `scripts/v162_check.py` · `HANDOFF.md`. **세이브 형식 변화 없음.**

> **[v161]** 기준 **v161 (`?v=161&b=189`)** — **📋 ⑫ 마이팀 전술판: 토큰 원 축소 + 같은 포메이션이면 자리 고정** (2026-12-13)
> 호진 님 제보 — "포메이션 자리 바꿀때마다 같은 포메이션인데 계속 바뀌어ㅜㅜ 원을 좀 줄이면 안그래도 될까?"
> **원인** — `placePitchPlayers()` 가 토큰의 '보이는 상자'를 **선수별로 DOM 에서 재서**(`sqVisibleBox` → `w/h/ox/oy`) 겹침을 풀었다. CAP/ALL/★ 배지가 붙은 선수와 아닌 선수의 상자가 달라서, 같은 포메이션이라도 **누가 어느 자리에 있느냐**에 따라 11명 좌표가 다시 계산됐다.
> **바꿀 것** — ① 겹침 해소 상자를 **모든 토큰 공통 상수**(`SQ_UNI_W 58 · SQ_UNI_H 48`, scale 1 기준)로 고정 → 배치가 선수와 무관해진다. ② 배율 선택도 `sqOverlapCount`(공통 상자) 로 하고 DOM 실측(`domOverlap`)은 계측으로만 남긴다. ③ 기본 배율을 `[1,0.95,…]` → **`[0.88,0.85,…]`** 로 내리고 CSS 토큰도 축소(`css/v161.css`: 얼굴 원 32→**29px** · 이름·배지 소폭).
> **검증** — `scripts/v161_check.py` **16 PASS / 0 FAIL**(844×390 · 390×844): 3-5-2W 에서 벤치↔선발 교체 5회(실제 라인업·배지 구성 변화 확인: `ACFPA → ACFPCA → CPAFCA`)를 반복해도 **11명 슬롯 좌표(left/top) 완전 동일** · 토큰 겹침 0 · 판 밖 잘림 0 · 얼굴 원 **24.6px**(가로)/27.3px(세로) · 콘솔 오류 0. 계측 `DS.game.v142squad = { q:0.85, rowDev:0, overlaps:0, dom:0, uni:{58,48} }`.
> **바뀜 파일** — `js/game.js`(placePitchPlayers·SQ_UNI_*) · `css/v161.css`(신규) · `index.html`(v161 css + 버전 쿼리 215곳) · `sw.js`(CACHE · v161.css 프리캐시) · `manifest.webmanifest` · `scripts/v161_check.py` · `HANDOFF.md`. **세이브 형식 변화 없음.**

> **[v160]** 기준 **v160 (`?v=160&b=188`)** — **🎖 ⑪ 감독 동→은 진급 조건 완화: 2부 '우승' → 2부 '승격'** (2026-12-12)
> 호진 님 — "감독 2부우승시 진급에서 승격시 진급".
> **바뀐 것** — 시즌 결산(`ensureSeasonReview`) 의 승급 발동을 `myRank === 1` 하나에서 **2부는 승격 확정이면 모두**로 바꿨다.
> · 1위(우승) → `2부 리그 우승` · 2위(직행) → `2부 리그 2위 승격` · 3~6위 승격 PO 우승 → `2부 승격 플레이오프 승리`. 1부는 종전대로 우승일 때만 은→금, 월드컵 우승은 금→레전드.
> · `mgrAfterTitleWin(kind, forceAura, division, why)` 에 사유 인자를 추가해 결산 카드에 어떤 경로로 올렸는지 남긴다.
> · **최초 2부 우승 금카드 무료 영입(`awardGoldGift`)은 지시대로 그대로** — 우승(1위)일 때만.
> · 가이드 문구(도움말 `승급 사다리`)를 `<b>2부 승격</b>(1위 우승·2위 직행·승격 PO 승리) → 동→은` 으로 교체.
> **검증** — 시즌 결산을 직접 만들어 확인(`qa_v160_mgr_promo.py`): 1위 → 승격·동→은(우승) · 2위 → 승격·동→은(2위 승격) · 4위(PO 우승) → 승격·동→은(PO 승리) · 5위(PO 탈락) → 잔류·승급 없음. 콘솔 오류 0.
> **바뀐 파일** — `js/game.js` · `index.html`(버전 쿼리 214곳) · `sw.js`(CACHE) · `manifest.webmanifest` · `HANDOFF.md`. **세이브 형식 변화 없음.**

> **[v159]** 기준 **v159 (`?v=159&b=187`)** — **🌱 ⑩ 미출전 벤치 선수 경기 EXP 50% → 100%** (2026-12-12)
> 호진 님 — "벤치 50퍼는 너무 늦게 큰다ㅜ" → "그냥 같이 맞추자".
> **바뀐 것** — `awardMatchExp()` 의 `bexp = Math.max(1, Math.round(bcalc.exp * 0.5))` → `Math.round(bcalc.exp)`, `benchPct 50 → 100`. 그러면 벤치도 **평점 6.0 기준 = 선발의 무난한 경기와 같은 EXP**를 받는다(체력 소모·출전 기록은 여전히 없음).
> **문구 정합 3곳** — 결과서 경험치 태그 `벤치 50% → 벤치 100%`, 경험치 카드 하단 문구 `평점 6.0 기준 50% → 100%`, 도움말 bk-note 미출전 벤치 항목 `50% → 100%`(선발 무난한 경기와 동일 설명).
> **검증** — 같은 벤치 선수를 ① 벤치로 ② 평점 6.0 선발로 넣어 EXP 비교: **27 = 27**(로컬·라이브 동일, 라이브 135 = 135) · 반환 행 `pct 100` 전원 · 콘솔 오류 0.
> **바뀐 파일** — `js/game.js` · `index.html`(버전 쿼리 214곳) · `sw.js`(CACHE) · `manifest.webmanifest`. **다른 시스템·세이브 형식 변화 없음.**

> **[v158]** 기준 **v158 (`?v=158&b=185`)** — **⚽ 경기 체감 4건: ⑥ 공 소유자↔수비수 살짝 겹침(0.90 지름) + 몸싸움 반칙은 실제 접촉 거리만 ⑦ 승부차기 상대 턴에 우리 키퍼가 막을 방향 선택(골문 3존 탭 · 7초 · [자동 막기]) ⑧ 체력 고갈 체감 강화(이동·패스·반칙·경고) ⑨ 펀칭·골대 리바운드 문전 혼전 쇄도 + 즉시 슛** (2026-12-12)
> 호진 님 지시 — ⑥ "난 경기중에는 약간 겹쳐도 된다 생각하는데"(추천안 승인) ⑦ "승부차기 순간에 키퍼는 어떻게 막는거야?" → "응 키퍼 방어도 같이" ⑧ 후반 지친 선수 체감 → 교체 타이밍 ⑨ 문전 혼전 박진감.
> **⑥ 겹침·반칙 거리** — `V67.carrierSepK 1.30 → 0.90`(일반 쌍은 `SEP_K 2.08` 그대로). `tryTackle()` 의 몸싸움 반칙 거리를 `dLim*1.25(1.625 지름)` → **`contactPx()` = 0.95 지름**(실제 접촉)로 좁혀 "떨어져 있는데 반칙"을 없앴다.
> **⑦ 승부차기 키퍼 방어** — v157까지 상대 키커 턴은 1초 뒤 자동으로 찼다(`PK.phase='opp'`). 이제 **`'keep'` 단계**: 골문을 왼/중앙/오른쪽 **3존으로 나눠 그 자리를 탭**(또는 하단 문구 · `[자동 막기]`)하면 그 방향으로 다이빙. 판정은 `pkApplyKeeperDir()` — 슛 궤적은 그대로 두고 **고른 방향의 손이 닿는지(기하) + 반응 확률**로 선방/실점을 다시 정한다. 제한 시간 7초, 시간 초과·자동은 v157의 `pkOppPlan` 그대로. 무대가 화면보다 큰 경우(390×844)를 대비해 `pkPlace()` 가 무대를 화면 안으로 잘라 넣는다.
> · **실측(400표본)**: 같은 방향 **선방 68.1%** · 반대 방향 **0%** · **[자동 막기] 21.4%**(v157 동작) — 고르는 재미가 실제로 결과를 가른다.
> · **주의** — 인프레이 PK(우리 골문 앞에서 상대가 차는 PK) 키퍼 방어는 **12/20 오픈 이후로 킵**(호진 님 지시).
> **⑧ 체력 고갈 체감** — v157까지는 체력 30% 미만 계수가 전 항목 ×0.80 하나였다. 이제 `V159` 가 체력 42 미만에서 **이동 −최대 20% · 패스 오차 +최대 28% · 패스 성공률 −최대 5.5%p · 태클 반칙 +최대 35% · 경고 +최대 30%** 를 비례해 더하고, **70분 이후 +0.12 가산**(`v159TiredAt`). 단위 검증: 체력 42 이상 0 · 35분70분 t0.29(속도 0.943·오차 1.08) · 20분80분 t0.88(속도 0.824·반칙 1.309) · 완전고갈 t 1.001(속도 0.80·오차 1.28·경고 1.30).
> **⑨ 문전 혼전 쇄도** — `v49LiveRebound()`(펀칭·골대 리바운드)에서 흐른 공 근처 **공격수 1~2명**에게 쇄도 창(`rebT 1.1초`)을 주어 이동 ×1.20 · 목표를 공으로 바꿔 달려들게 했다. 박스 안에서 그 공을 잡으면(`v159ReboundPick`) **0.55초 안에 62% 확률로 즉시 슛**(`decide()` 의 '혼전 슛'). v156의 'GK 박스 안 루즈볼 출동'과 같은 공을 두고 경합하게 된다.
> **검증** — `scripts/v158_check.py` **18 PASS / 0 FAIL**(844×390 · 390×844): ⑥ 겹침 표본(아래 시뮬) · ⑧ 체력 계수 4건 · ⑦ 두 화면에서 "수비" 단계·3존 3개·타이머 6.9초·실제 탭으로 왼쪽 선택→`keepDir -1` 다이빙 · 콘솔 오류 0. 세로(390×844)는 앱이 '가로로 돌려주세요'를 덮어 터치가 막히므로 DOM 클릭으로 확인(가로 고정 게임).
> · `scripts/v158_sim.py` A/B(같은 시드 · 세이브 리셋): 공 소유자↔상대 거리 **v157 1지름 미만 0.0% · 최소 1.06지름 → v158 1.2% · 최소 0.69지름**(의도한 '살짝 겹침') · 반칙 1.5→4.0/경기 · 슛 3.5→5.5 · xG 1.39→2.14 (2경기 표본, 잡음 큼).
> **바뀐 파일** — `js/match.js`(V158/V159·`contactPx`·`pkApplyKeeperDir`/`pkKeepPlanShot`/`pkKeepDone`/`pkKeepLayout`·`v159Tired*`/`v159ReboundPick`·`M.v159`/`M.qaV159`/`M.qaTiredAt`/`M.qaSepProbe`/`M.qaPkKeepSim`) · `css/v158.css`(신규) · `index.html`(v158 css + 버전 쿼리 214곳) · `sw.js`(CACHE · v158.css 프리캐시) · `manifest.webmanifest` · `scripts/v158_check.py`·`scripts/v158_sim.py` · `HANDOFF.md`. **세이브 형식 변화 없음.**

> **[v157]** 기준 **v157 (`?v=157&b=184`)** — **🧩 UI·규칙 2건: ④ 순위표에서 이름이 긴 팀도 `조 OO 전 OO` 칩이 잘리지 않는다 ⑤ 대표팀 소집은 한 시즌 최대 2회(10라운드 간격)** (2026-12-12)
> 호진 님 제보 — ④ 순위표 스크린샷(`태백 정상 조 90 전 79`는 보이는데 `백호 유나이티드…`·`꼬마일레븐 FC…`는 숫자까지 같이 사라짐) ⑤ "국대 소집이 너무 자주 뜬다".
> **④ 순위표 구단 칸** — 원인: v138이 `td.tm` **자체**에 `white-space:nowrap; overflow:hidden; text-overflow:ellipsis` 를 걸어 이름과 칩이 **한 개의 말줄임 상자**였고, 이름이 칸 폭을 넘으면 오른쪽 칩까지 `…` 뒤로 밀려 사라졌다. 수정: `js/game.js` renderHome 의 칸을 `<td class="tm"><div class="tm-row">이름 + 칩</div></td>` 로 바꾸고 `css/v157.css` 에서 `.tm-row{display:flex;align-items:center;gap:4px;min-width:0}` · **`.tm-n`(이름)만** `flex:0 1 auto; min-width:0; overflow:hidden; text-overflow:ellipsis; white-space:nowrap` · **`.tm-og`(칩)은 `flex:0 0 auto; white-space:nowrap`** 으로 고정. 390px 세로(칸 44px)에서는 이름·칩을 **두 줄**로 내려 이름이 0px로 사라지지 않게 했다(`@media (max-width:430px)`).
> **⑤ 대표팀 소집 상한** — 원인: v156까지 `v78MaybeStory()` 가 4라운드마다 62%로 편지를 띄우면서, `offerAce`(특별 레전드 제외)가 없거나 OVR<68이면 그 차례까지 **전부 소집으로 우회**해 한 시즌에 소집이 여러 번 떴다. 수정: `natState()` 에 시즌별 `calls`·`lastRound` 를 두고(옛 세이브는 0으로 보정) **`natCanCallUp()` = 시즌 2회 이하 · 8라운드 이후 · 직전 소집에서 10라운드 이상 경과**. 오퍼 조건(비레전드 대상 존재 + OVR≥68 + 차례)이 안 되면 **소집으로 돌리지 않고 그 차례를 그냥 넘긴다**(`return false`). 시즌이 바뀌면 `natState` 가 `season` 비교로 새로 생겨 카운터가 리셋된다.
> **검증** — `scripts/v157_check.py` (844×390 · 390×844 실제 화면, **13 PASS / 0 FAIL**): ④ 가로 — 구단 칸 123~247px 안에 칩 203~241px(잘림 0), `백호 유나이티드`는 77px로 온전히 보임 · **v157.css 를 끄면 칩이 칸 밖(210~248 > 247)으로 잘려 재현됨** · 세로 — 이름 39px + 칩 36px 두 줄, 칩 칸 안(122~158 / 119~163) ⑤ 4~38라운드 전수: 소집 **라운드 8·20 두 번**(간격 12) · 시즌 +1에서 카운터 리셋되어 다시 1회 발생 · 콘솔 오류 0.
> **바뀐 파일** — `js/game.js`(④ 순위표 마크업 · ⑤ V157_NAT/natCanCallUp/natNoteCall/v78MaybeStory) · `css/v157.css`(신규) · `index.html`(v157 css 링크 + 버전 쿼리 213곳) · `sw.js`(CACHE · v157.css 프리캐시) · `manifest.webmanifest`(start_url) · `scripts/v157_check.py` · `HANDOFF.md`. **세이브 형식 변화 없음**(story.nat 에 calls/lastRound 키만 추가·자동 보정).

> **[v156]** 기준 **v156 (`?v=156&b=183`)** — **⚽ 경기 엔진 3건: ① 페널티 박스 안 반칙은 무조건 PK(박스 안 프리킥 0건) + 박스 안 파울 확률 1/3 ② 박스 안 루즈볼이면 골키퍼가 골문을 떠나 직접 잡는다 ③ 상대의 무작정 걷어내기('뻥축구') 완화 — 근접 압박에서만 · 짧은 패스 우선 · 전방 공격수를 겨냥한 역습성 롱볼** (2026-12-12)
> 호진 님 지시 — ① "패널티박스 안에서의 반칙은 잘 안주도록 … 그럼 밸런스 깨질거 같아" ② "골키퍼도 묶여있는건 이해함 하지만 상황상 나갈땐 나가야지" ③ 상대팀이 압박만 조금 붙어도 무작정 뻥볼을 차는 것 완화(승인안).
> **① 박스 안 반칙 = PK 고정** — v155까지 `foul()` 이 `chance(V98.pkP=0.30)` 으로 굴려 **박스 안 반칙의 70%가 '박스 안에서 차는 프리킥'** 이 되는 규칙 위반이 있었다. 이제 `V156.on` 이면 박스 안 반칙은 예외 없이 `doPenalty` → **박스 안 프리킥 0건**(`v156t.boxFk` 계측기가 0). 대신 박스 안 파울 확률을 `V156.boxFoulK = 0.32` 배로 낮춰(몸싸움 반칙 롤·태클 반칙 롤 둘 다) **PK 빈도는 v155와 비슷하게** 유지했다.
> · **박스 좌표도 실제 박스 선에 맞췄다** — v98의 판정 `progressOf > 0.80 && |x−50| < 26` 은 골라인에서 30.8월드(박스 24.2보다 6.6 더 깊고) 좌우는 26(박스 29.65보다 3.65 좁아서) **박스 밖 반칙이 PK가 되고 박스 안 모서리 반칙이 프리킥이 되는** 두 위반이 함께 있었다. 이제 `inPenaltyBox()` 가 `V54.boxD`(24.26)·`boxX0 20.35 ~ boxX1 79.65`(40.32m) 그대로 판정한다.
> · `V98.pkP` 는 0.30 그대로 두고 **A/B 대조용**으로만 쓴다(`M.qaV156({on:false})` → v155 동작).
> **② 골키퍼 루즈볼 출동** — v155까지 `updateTargets` 가 GK에게 `gkTarget()` 만 줘서 골라인 1.2~6월드 앞에 늘 서 있었고, 공이 발 앞에 떨어져도 필드 플레이어가 오기 전까지 그대로 서 있었다. 이제 `v156GkLoose()` — `play` 중 ① 주인 없는 공(`!carrier && kind==='idle'`) ② 자기 골라인에서 18월드 안·`|x−50| ≤ 22` ③ GK~공 거리 18월드 이내 ④ **상대 필드 플레이어보다 먼저 닿는다고 판단**(GK가 더 가깝거나 공이 10월드 이내) 이면 `kind='chase'`·`gkRush=true` 로 **그 공으로 달려가 직접 잡는다**(높이 2.4 이하만 · 세트피스·스위퍼 돌출 중에는 종전대로). 걷어차면 즉시 `gkTarget` 으로 복귀.
> · `setPos` 잔여 문제 없음 확인 — 세트피스 대형 좌표는 `play.phase === 'setpiece'` 일 때만 쓰이고 세트피스 종료 시 `clearSetPos()` 로 지워진다. GK 출동 중에도 `separate()`·존 클램프는 GK에 걸리지 않는다(`movePlayer` 의 터치라인 클램프는 `!isGK`).
> **③ 뻥축구 완화** — `decide()` 의 걷어내기 분기: ㉠ 판단 압박 거리 `pressure < 9 → < 3.8`(진짜 태클 직전 근접 압박) ㉡ 수비형 로우블록 가산 `V146.lowClear 0.30 → V156.lowClear 0.08`, OVR 열세 상한 `0.34 → 0.14` ㉢ 걷어내기 전에 **안전한 짧은 패스**를 먼저 찾는다(`v156Outlet`: 4.5~18월드 동료 · 상대 2.4 이상 이격 · 전진 우선, `kickPass 'short'`) ㉣ 동료가 없을 때만 걷어내고, 걷어낼 때도 **전방 공격수·윙어를 먼저 겨냥**(`v156ClearMate` + `kickPass 'long'`, 오프사이드 위치 동료 제외) → 빈 땅 뻥볼은 마지막 수단(`v156t.clearBlind`).
> **검증(A/B 실측, `scripts/v156_sim.py` · 같은 시드로 v156 켬/끔, 세이브 리셋 후)** — ① 박스 안 반칙 스트레스(`boxFoulK 8`, 2경기): **v155 박스 안 프리킥 3건 → v156 0건**(박스 안 반칙은 전부 PK — 스트레스라 PK 1.50/경기) · 기본 매치업에서는 양쪽 모두 PK 0.0~0.7/경기로 표본 변동 안 ② GK 루즈볼 출동 **3.0회/경기·회수 1.5회**(v155 0회) ③ OVR 갭 −16 강제 2경기: 빈 땅 걷어내기 **2.50 → 0.00회/경기**, 롱패스 비중 **47.3% → 36.4%**, 평균 패스 거리 **30.0 → 26.8월드** ④ 기본 매치업: 슛 4.5 vs 5.5 · xG 1.39 vs 1.19 · 반칙 7.5 vs 6.0 (골은 표본 변동 큼) — 밸런스가 뒤집히는 신호 없음 ⑤ **콘솔 오류 0**(404 제외).
> **바뀐 파일** — `js/match.js`(v156 블록·V156 설정값·`inPenaltyBox`·`v156GkLoose`/`v156Outlet`/`v156ClearMate`·`M.v156`/`M.qaV156`/`M.qaInBox`) · `index.html`(버전 쿼리 212곳) · `sw.js`(CACHE) · `manifest.webmanifest`(start_url) · `scripts/v156_sim.py` · `HANDOFF.md`. **세이브 형식·JS API 변화 없음.**

> **[v155]** 기준 **v155 (`?v=155&b=182`)** — **🎨 선수 초상화 다양화 배치 3: 700장 중 100장(필드 75 · GK 25) 표정·포즈 교체 + head 썸네일 동시 교체 · `p688` 얼굴 가림 결함 재생성 — 누적 341/700 · 남은 359장** (2026-12-12)
> 호진 님 지시(v152) "케릭터들도 같은표정 풍선껌등.. 똑같은 포즈,표정이 너무 많아 더 다양하게"의 3번째 배치. v152(41장)·v153(100장)·v154(100장)에서 바꾼 241장을 빼고 파일명 순서로 **`p214`부터 100장**(`p214~p322` 중 v152 교체분 `p226·p243·p250·p260·p277·p294~p297` 제외). 이 구간에 **GK 25장(`p298~p322`)** 이 있어 GK 전용 포즈를 적용했다. 목록은 `downloads/v155/batch3_list.txt`, 다음 배치는 `p323`부터.
> **방식** — 각 선수 원본 `assets/portraits/pXXX.png` 를 `images --edit` 레퍼런스로 넣어 인물 동일성(머리 모양·머리색·피부·유니폼 색·디자인)을 유지하고 포즈·표정만 교체. **자세 45종 × 표정 16종** 을 스텝 순환시켜 100장 조합 중복 0(같은 자세가 다시 나와도 표정이 겹치지 않게 배분). 자세 예 — 양손 허리·팔짱·손가락 지목·공 위에 한 발·무릎 리프팅·양주먹 환호·이마 땀 닦기·공 위에 앉기·신발 끈 묶기·물병 마시기·머리띠 매기·등 돌려 어깨너머·사이드 런지·코너 깃발에 기대기·무릎 슬라이딩·백힐·헤더 점프·바깥발 슛·물구나무 대신 한 무릎 꿇기·관중에게 키스 등. **GK 25장** 은 글러브를 낀 다이빙 세이브·양팔 높이 들고 지시·공 펀칭·준비 자세·가슴 높이 캐치·언더스로 스로·수비 조직 지시·한 무릎 꿇고 숨 고르기 8종을 돌려 넣었다.
> **누끼·규격** — 순수 마젠타(#FF00FF) 배경 → 크로마키(언프리멀티플라이 + 디스필) → 투명. **내용 높이 390px·중심 (200,200)·하단 395** 로 400×400 정규화(v152·v153·v154와 동일). 전 101장 **마젠타 잔여 픽셀 0 · 테두리 접촉 0**. 팔을 크게 벌린 다이빙 4장(`p298·p306·p314·p322`)만 폭 396 제한으로 높이 292·282·287·351.
> **head 썸네일** — 흰자(눈) 두 개를 쌍으로 찾아 그 사이를 얼굴 중심으로 잡고, 눈이 감긴 표정 등에서 실패하면 **피부색 덩어리**(원본 head 썸네일에서 뽑은 그 선수의 살색)로, 그것도 없으면 실루엣 내접원으로 잡는다(눈 53 · 피부 35 · 내접원 1). 크롭은 머리 지름의 약 1.45배 상자를 264×264로 확대 — 기존 썸네일처럼 얼굴이 위쪽 중앙에 크게 온다. 자동 배치가 어긋난 **12장**(`p229·p241·p244·p251·p253·p254·p258·p264·p271·p298·p302·p306`)은 좌표를 직접 지정. 44px 원형 프레임(`object-fit:cover · object-position:50% 10%`) 시뮬레이션까지 눈으로 확인해 얼굴 잘림·가림 0.
> **p688** — v152본은 공을 얼굴 앞에 든 포즈라 `head/p688.png` 가 턱만 보이는 결함이었다. **v152 이전 원본(git `910fd0b`)** 을 참고해 같은 인물(노란 키트·빨간 머리띠·곱슬 머리)로 **공을 겨드랑이에 끼고 손 흔드는 포즈**로 다시 생성 → 전신·head 모두 얼굴이 온전히 보인다.
> **재생성 1장** — `p249` 는 공이 머리 위에 얹힌 것처럼 나와(양손을 벌린 채 공이 정수리에 붙음) 한 발을 공 위에 올리고 양말을 당기는 포즈로 다시 생성.
> **검수** — 101장 전신·head 몽타주를 눈으로 확인(`downloads/v155/v155-batch3-portraits.jpg`·`v155-batch3-heads.jpg`)하고, 원본↔신규 페어 대조(`v155-batch3-before-after.jpg`)로 인물 동일성(머리·키트·피부) 확인.
> **검증** — 로컬 웹서버 + 헤드리스 크로미움 **844×390 실클릭**: 타이틀 [게임 시작] → 창단식(국가·구단·드래프트 5장) → 오프닝 → 비서 브리핑 6단계 → 로비 → **마이팀** 탭 → **head 18/18 로드 OK**(자연 크기 264×198~302, 28px 원형 프레임 표시) → 선발 클릭 → **선수 상세 전신 `p305` 400×400 로드 OK**. `?v=155&b=182` · `CACHE='dot-soccer-v155-20261212-1'` · **콘솔 오류 0 · HTTP 4xx/404 0** (`tools/qa_v155.py`).
> **바뀐 파일** — `assets/portraits/p*.png` 101장 · `assets/portraits/head/p*.png` 101장 · `index.html`(버전 쿼리 212곳) · `sw.js`(CACHE) · `manifest.webmanifest`(start_url) · `HANDOFF.md`. **JS·세이브 형식 변화 없음.**

> **[v154]** 기준 **v154 (`?v=154&b=181`)** — **🎨 선수 초상화 다양화 2차 배치 2: 700장 중 100장(전원 필드) 표정·포즈 교체 + head 썸네일 동시 교체 — 누적 241/700 · 남은 459장** (2026-12-12)
> 호진 님 지시(v152) "케릭터들도 같은표정 풍선껌등.. 똑같은 포즈,표정이 너무 많아 더 다양하게"의 3번째 배치. v152(41장)·v153(100장)에서 바꾼 141장을 빼고 파일명 순서로 **`p108`부터 100장**(`p108~p213` 중 v152 교체분 `p124·p141·p158·p175·p192·p209` 제외). 이 구간에는 GK가 없어 **100장 전원 필드**. 목록은 `downloads/v154/batch2_list.txt`, 다음 배치는 `p214`부터.
> **방식** — 각 선수 원본 `assets/portraits/pXXX.png` 를 `images --edit` 레퍼런스로 넣어 인물 동일성(머리 모양·머리색·피부·유니폼 색·디자인)을 유지하고 포즈·표정만 교체. **자세 83종 × 표정 16종** 을 스텝 순환시켜 100장 조합 중복 0(자세 83종 전부 사용). v153의 56종에 27종을 더해 이번 배치부터 신규 자세 포함 — 무릎 슬라이딩 세레머니·쿠데타 세리머니·백힐 휙·코너 깃발 어깨에 걸치기·사이드 런지·비보를 머리에 뒤집어쓰기·양팔 알통 자랑·한 손으로 공 튕기기·등 돌려 어깨너머 보기·물구나무 대신 앉아 다리 스트레칭 등.
> **누끼·규격** — 순수 마젠타(#FF00FF) 배경 → 크로마키(언프리멀티플라이) → 투명. **내용 높이 390px·중심 (200,200)·하단 395** 로 400×400 정규화(v152·v153과 동일). 전 100장 마젠타 잔여 픽셀 0 · 테두리 접촉 0. `p161` 만 폭 396 제한으로 높이 366.
> **head 썸네일** — 기존 head 썸네일을 템플릿으로 다중 스케일 매칭해 264px 얼굴 크롭. 자세가 특이해 매칭이 빗나간 **13장**(`p113·p132·p137·p144·p154·p155·p156·p160·p167·p169·p172·p203·p210`)은 좌표를 직접 지정. 전 100장 눈으로 확인해 얼굴 잘림·얼굴 가림 0.
> **재생성 2장** — `p118`(공이 머리에 얹힌 것처럼 보임 → 등 돌려 어깨너머 보기), `p122`(땀 닦는 팔이 얼굴을 가려 썸네일 부적합 → 양주먹 세리머니) 다시 생성.
> **검수** — 100장 전신·head 몽타주를 눈으로 확인(`downloads/v154/v154-batch2-portraits.jpg`·`v154-batch2-heads.jpg`). 원본↔신규 페어 대조로 인물 동일성 확인(수염 든 베테랑 `p161·p167` 포함).
> **바뀐 파일** — `assets/portraits/p*.png` 100장 · `assets/portraits/head/p*.png` 100장 · `index.html`(버전 쿼리 212곳) · `sw.js`(CACHE) · `HANDOFF.md`. **JS·세이브 형식 변화 없음.**

> **[v153]** 기준 **v153 (`?v=153&b=180`)** — **🎨 선수 초상화 다양화 2차: 700장 중 100장(필드 97·GK 3) 표정·포즈 교체 + head 썸네일 동시 교체 — 누적 141/700** (2026-12-12)
> 호진 님 지시 — "케릭터들도 같은표정 풍선껌등.. 똑같은 포즈,표정이 너무 많아 더 다양하게"(v152)의 이어서분. v152에서 41장을 바꾼 뒤 남은 659장 중 파일명 순서 앞쪽 100장을 이번에 처리.
> **대상** — `p01~p106` 가운데 v152에서 이미 교체한 6장(`p05·p22·p39·p56·p73·p90`)을 뺀 **100장**(GK `p06·p15·p20` 포함). 목록은 `downloads/v153/batch1_list.txt` 에 남겨 다음 배치가 `p108`부터 이어간다.
> **방식** — 각 선수 원본 `assets/portraits/pXXX.png` 를 `images --edit` 레퍼런스로 넣어 **인물 동일성(머리 모양·머리색·피부·유니폼 색·디자인)을 유지**하고 포즈·표정만 교체. 자세 56종(팔짱·손가락 지목·양말 당기기·무릎 리프팅·등 뒤로 손·물병·머리띠 매기·주먹 불끈·허리 손·땀 닦기·공 위에 앉기·신발 끈 묶기 등) × 표정 14종(씨익·냉철·활짝 웃음·이 악물기·혀 내밀기·반쯤 감은 눈·윙크·놀란 눈 등)을 조합해 **100장 전부 다른 조합**으로 분배. GK 3장은 글러브를 낀 다이빙·양손 높이 들고 지시·공 펀칭.
> **누끼·규격** — 순수 마젠타(#FF00FF) 배경으로 받아 크로마키(언프리멀티플라이) → 투명. **내용 높이 390px·중심 (200,200)·하단 395** 로 400×400 정규화(v152와 동일 규격). GK 다이빙 `p06` 만 폭 396 제한에 걸려 높이 339.
> **head 썸네일** — 기존 700장 head 썸네일을 템플릿으로 새 전신에 다중 스케일 템플릿 매칭해 **얼굴이 중앙에 오도록 크롭**(264px). 자세가 특이해 매칭이 어긋난 15장(`p07·p16·p34·p36·p43·p46·p49·p52·p64·p71·p93·p95·p100·p101·p103`)은 좌표를 직접 지정.
> **검수** — 100장 전신을 초록(#0a3d2d) 배경에 올린 몽타주 + head 몽타주를 눈으로 확인. 마젠타 잔여 픽셀 0 · 흰 배경/테두리 0 · 얼굴 잘림 0(수동 15장 재확인). 손 위에 공을 올린 3장(`p36·p83·p97`)이 공이 막대에 꽂힌 것처럼 나와 **다시 생성**.
> **검증** — 로컬 844×390 실클릭: 마이팀 선발 11·벤치 7 head 원형 로드 OK(자연 크기 264×232~318) · `?v=153&b=180` · `CACHE='dot-soccer-v153-20261212-1'` · **콘솔 오류 0 · 404 0**.
> **바뀐 파일** — `assets/portraits/p*.png` 100장 · `assets/portraits/head/p*.png` 100장 · `index.html`(버전 쿼리) · `sw.js`(CACHE) · `HANDOFF.md`. **JS·세이브 형식 변화 없음.**

> **[v152]** 기준 **v152 (`?v=152&b=179`)** — **🎨 아트 대개편: ① 구단 비서 14명 전신 포즈 5 → 7컷(동작 2종씩 신규 28컷) + 기존 70컷 흰 공백·머리카락 틈 누끼 재정리 ② 선수 초상화 700장 중 41장(필드 36·GK 4) 표정·포즈 다양화 + head 썸네일 동시 교체 ③ `js/i18n/v151d-zhtw.js` 언어 키 `"zhtw"` → `"zh-TW"` 오타 수정** (2026-12-12)
> 호진 님 지시 — **①** "매니저 모든 동작 확연히 차이나게 2종류씩 추가 그리고 그림에 흰색공백 없애,특히 머리카락 사이" · **②** "케릭터들도 같은표정 풍선껌등.. 똑같은 포즈,표정이 너무 많아 더 다양하게".
> **① 비서 (a) 누끼 재정리** — 기존 전신 70컷 전부 재처리. ㉠ 실루엣 경계 5px 띠의 밝고 채도 낮은 픽셀(회색 테)을 알파 감쇠 + 이웃 불투명 색으로 색 오염 제거, ㉡ 어두운 머리카락에 둘러싸인 고명도(≥210)·저채도 닫힌 덩어리(가닥 사이 흰 공백)를 알파 0, ㉢ 두꺼운 흰 물체(수건·리본·셔츠·원피스)는 5×5 침식 코어가 남는 덩어리라 건드리지 않음, ㉣ 마젠타 크로마키 잔여물 제거(sp_11·sp_12).
>   · **검수** — 70컷 전부 초록(#0a3d2d) 배경 위에 올려 눈으로 확인: 머리카락 사이 흰 덩어리 0 · 셔츠/원피스/수건/눈 흰자 뚫림 0 · 비서실 무대 실화면(`v152-pose-0`)에서도 흰 테 없음.
> **① 비서 (b) 신규 28컷** — `_full_6.webp`(낮은 실루엣) / `_full_7.webp`(높은 실루엣)을 `images --edit`(기존 `full_1` 레퍼런스)로 생성. 배경은 **순수 마젠타(#FF00FF)** 로 받아 크로마키 → 흰 장갑·흰 스니커즈·흰 원피스가 뚫리지 않는다. 전부 높이 1071px·좌우 6px 여백으로 정규화(기존 컷과 동일 규격).
>   · 동작 예 — 강준호 경례 / 양손 어깨 으쓱 · 한하늘 손 흔들기 / 팔짱 · 서예린 손가락 지목 / 가슴에 손 · 나윤슬 점프 응원 / 폼폼 들고 윙크 · 윤세라 안경 밀기 / 팔짱 · 강이든 양팔 스트레칭 / 허리에 손 · 백주아 마이크 / 오른팔로 소개 · 도하윤 코트에 손 / 손으로 눈 가림 · 임소미 양주먹 응원 / 눈 가림 · 유하린 두 손 모은 인사 / 볼에 손 · 문세경 수건으로 이마 닦기 / 정지 손짓 · 채린 트로피 높이 들기 / 두 손 모아 · 김다정 배꼽 잡고 웃기 / 엄지척 · 차유나 손가락 지목 / 선글라스 너머 노려보기.
>   · **코드** — `js/data.js` `fullArts` 14명 모두 7컷으로 확장(포즈 순환은 길이 기반 `secPoseAdvance` 라 자동으로 7개를 돈다) · `sw.js` 프리캐시에 28컷 추가 · `?v=152&b=179` · `CACHE='dot-soccer-v152-20261212-1'`.
> **② 선수 초상화 41장 교체** — 700장 전수 시트로 확인한 단조로움(거의 전부 "공 몰며 달리기 + 입 벌린 웃음")을 깨려고 41장(필드 37 · GK 4 = p5·22·39·56·73·90·107·124·141·158·175·192·209·226·243·250·260·277·294~297·399·416·433·450·467·484·501·518·535·552·569·586·603·620·637·654·671·688·700)을 재생성. 표정·포즈를 10종으로 돌려 넣음 — 팔짱+씨익 웃음 · 손가락 지목 · 수건으로 땀 닦기 · 양말 당기기 · 무릎 리프팅 · 양주먹 환호 · 허리에 손+찡그림 · 눈 가리고 먼 곳 보기 · 반쯤 돌아 어깨너머 응시 · 낮게 웅크린 자세. GK 4장은 글러브를 낀 다이빙·지시·펀칭·웅크림.
>   · **누끼** — 마젠타 크로마키(언프리멀티플라이) → 투명. **규격** — 내용 높이 390px·중심 (200,200)으로 400×400에 정규화(기존 700장 실측 p10~p90 = 382~392px 과 동일).
>   · **head 썸네일** — 기존 700장의 크롭 비율을 실측(가로 238~264px 크롭, 얼굴 아래에서 절단)해 자동 크롭 규칙을 만들고, 자세가 특이한 6장(p39·277·294·296·637·501)은 크롭 좌표를 직접 지정. 41장 전부 눈으로 확인해 얼굴이 잘리거나 공이 얼굴을 가리는 컷 0.
>   · **검수** — 마이팀 실화면 벤치 7명·선발 11명 head 원형에서 새 초상화(분홍 머리 임태오 등) 정상 표시 · 41장 페어(원본↔신규) 대조로 인물 동일성(머리·키트·피부) 확인.
> **③ zh-TW 오타** — 미미의 v151d 라이브 검수 제보. `js/i18n/v151d-zhtw.js` 가 `I.merge("zhtw", …)` 로 등록돼 번체 유저에게 해당 2줄이 영어(로마자)로 떴다 → `"zh-TW"` 로 수정. 실측 `DS.I18N.t('선수단 {n}+{k}⭐/18',{n:17,k:1})` = **球員 17+1⭐/18** · `슬럼프를 이겨냈습니다!` = **克服了低潮！**.
> **검증** — 로컬 844×390 실기: 28컷 전부 이미지 로드 OK(폭 234~498 × 높이 1071) · 비서 무대 실화면 · 마이팀 벤치/선발 head · zh-TW 사전 · **콘솔 오류 0 · 404 0** (`v151d-save.json` 주입 후 실제 버튼 클릭).
> **바뀐 파일** — `assets/secretaries/*full*.webp` 70장 재처리 + 신규 28장 · `assets/portraits/p*.png` 41장 · `assets/portraits/head/p*.png` 41장 · `js/data.js` · `js/i18n/v151d-zhtw.js` · `index.html` · `sw.js`. **세이브 형식 변화 없음.**

> **[v151d]** 기준 **v151d (`?v=151&b=178`)** — **🔧 마이팀·이적시장·창단식·결과서 UI 6건: ① 마이팀 하단 힌트 잘림 ② 마이팀 상단 헤더 겹침 ③ 18/18 방출 시트 마지막 행 가림 ④ 창단 국가 4개국 숨김 ⑤ 결과서 `🔥 폼 급상승` 배지 겹침 ⑥ 이적시장 칩 `17/18` 표기 + 포메이션만 바꾸면 CB가 윙으로 밀림** (2026-12-12)
> 미미/외부 QA가 `v151c`(`?v=151&b=177`)를 844×390으로 직접 눌러 찾은 6건. ①~⑤는 레이아웃, ⑥은 표기 + 선발 재배치.
> ① **증상** — 마이팀 오른쪽 패널 맨 아래 힌트 줄(`💡 리드하면 [수비]+버스 …`)이 칸 아래로 **9px 잘리고** 스크롤도 안 돼 못 읽었다.
>   · **원인** — 힌트가 스크롤되는 칸(`.sq-pane-body`, 844×390에서 202px) 안의 마지막 요소라 내용(210px)이 8px 넘쳤고, 그 칸은 `scrollbar-width:none` 이라 넘친다는 표시도 없었다.
>   · **수정** — 힌트를 `.sq-pane-body` **밖**(오른쪽 열 `.sq-right` 의 마지막 줄)으로 옮겨 늘 제자리에 남게 하고, 넘치는 칸은 아래쪽 페이드(`.can-scroll`)와 얇은 스크롤바(`::-webkit-scrollbar 4px`)로 넘친다는 것을 보이게 했다(`js/game.js` renderSquad · `css/v114.css`).
>   · **검수** — 힌트 rect y 350~382(뷰포트 390 · 오른쪽 열 51~382) 안, 덮는 요소 0, [✕] 13×13 클릭 가능. 4개 패널(포메이션·전술·카드·성향) 모두 같은 자리.
> ② **증상** — `4-1-4-1 · ST · LWF …` 알약(포메이션·조직력·전력)이 좌측 `세부 포지션 · 핵심 전력` 글자를 덮는다는 제보.
>   · **원인/실측** — 844×390에서 두 요소 사이 여유가 140~158px 있어 **현재 대형 3종에서는 겹침이 재현되지 않았다**(ko/en/ja/es 측정). 그래도 어떤 대형·번역·폰트 배율에서도 겹칠 수 없게 구조를 바꿨다.
>   · **수정** — `.sq-mode` 에 `flex-wrap:wrap`·`min-width:0`, 힌트는 `flex:1 1 auto`+`text-overflow:ellipsis`(모자라면 …), 알약은 `flex:0 0 auto`+`max-width:100%`(줄지 않고, 한 줄에 안 들어가면 다음 줄로 내려가 우측 정렬). `css/style.css`.
>   · **검수** — 대형 3종 실클릭 겹침 0(gap 140~158) · 알약을 `4-1-4-1 · 조직력 100 · 전력 1,024 (감독 보너스 +19)` 로 늘려도 **겹침 0**(힌트가 …로 줄고 알약은 왼쪽 열 안).
> ③ **증상** — 18/18 방출 시트에서 마지막 행이 하단 바에 가리고 스크롤 표시가 없다.
>   · **원인** — v105 보정2 규칙이 `.sf-foot` 를 `position:sticky; bottom:0` 으로 고정하고 `.sf-list` 아래 여백을 `36px → 2px` 로 덮어써, 끝까지 스크롤해도 마지막 행이 **8px** 바 뒤에 남았다(실측: 행 bottom 326 vs 바 top 318).
>   · **수정** — 하단 바를 고정에서 빼고(플렉스 흐름의 마지막 줄, `margin-bottom -12px` 로 시트 모서리에 맞춤) 목록 아래 여백 10px, 얇은 스크롤바, 그리고 **목록이 넘칠 때만 `▾ 목록 스크롤`** 안내(하단 바 왼쪽 — 안드로이드 WebView 는 오버레이 스크롤바라 문구가 확실한 표시다). `css/style.css` · `js/game.js` `sfMarkScroll()`.
>   · **검수** — 18행 목록 끝까지 스크롤 → 마지막 행 bottom 312 ≤ 바 top 330(**가림 0**) · 뷰포트 안 · `▾ 목록 스크롤` 표시 · 바 bottom 377 ≤ 시트 378 · 확인 모달 [방출 확정] bottom 303.
> ④ **증상** — 창단 국가 16개 중 프랑스·독일·이탈리아·네덜란드가 스크롤 표시 없이 아래에 숨어 있었다.
>   · **원인** — 844×390에서 국가 그리드가 4열×4줄(카드 58px)인데 보이는 높이가 175px뿐이라 4번째 줄(y 328~386)이 잘렸고, 오버레이 스크롤바라 폭이 0으로 보였다.
>   · **수정** — 낮은 가로(`orientation:landscape and max-height:420px`)에서 카드를 40px로 낮추고(국기·이름·코드 유지, 모든 카드에 반복되던 `1·2부 리그 39팀` 줄만 생략) 4줄이 한 화면에 들어오게 했다. `css/style.css`.
>   · **검수** — 16장 전부 그리드(136~310)·뷰포트 안, 잘림 0, 네덜란드 카드 실제 클릭 ok.
> ⑤ **증상** — 결과서 위로 `🔥 폼 급상승` 알림이 떠서 오른쪽 `득점` 섹션 상단을 덮었다.
>   · **원인** — 경기 종료 직후 `toast('🔥 … 폼 급상승 …')` 가 뜨고 곧바로 결과서가 열려, 상단 중앙(58px) 토스트가 결과서 머리 부분을 덮었다.
>   · **수정** — 토스트를 없애고 같은 내용을 **결과서 '수석코치 한 줄' 카드 안 한 줄 배지**(`.rs-formnote`, 🔥 이름 · 폼 급상승 · 60→74)로 옮겼다. 부활 각성(⚡)도 같은 자리. 문구는 `T()` 를 타서 7개 언어로 번역된다(`폼 급상승`·`부활 각성` 은 v142c 사전, `슬럼프를 이겨냈습니다!` 는 v151d 사전 신규). `js/game.js`(endMatch `formNote` · `coachOneLine`) · `css/style.css` · `js/i18n/v151d-*`.
>   · **검수** — 실제 경기(관리자 스킵) 결과서: 토스트 `on` 0 · `🔥 한지호 폼 급상승 (60→80)` 배지가 카드 안(y 321~342) · `득점` 제목(337,80)과 겹침 0 · 제목 위 elementFromPoint = `band`.
> ⑥ **증상 a** — 이적시장 상단 칩이 `선수단 17/18 ⭐` 인데 마이팀은 18명이라 숫자가 달라 보였다.
>   · **원인** — 칩이 오픈 선물 특별 자리(`openLegend`)를 빼고 일반 자리만 세었다(17/18) + ⭐.
>   · **수정** — `선수단 17+1⭐/18` — 일반 자리 + 특별 자리를 한 식으로 적어 **합이 총원(18명)과 같게** 읽힌다. 7개 언어(v151d 사전 6종 신규, ko 원문).
>   · **검수** — 우편함 [받기] → 후보 → [영입 확정] → 18/18 방출 → 입단 뒤 이적시장 칩 `선수단 17+1⭐/18`, 합 17+1=18=S.squad.length.
> **증상 b** — 포메이션만 바꾸면 CB가 윙으로 밀렸다.
>   · **원인** — `reflowLineup` 이 **지금 선발 11명 안에서만** 자리를 돌려서, 4-1-4-1D → 5-2-2-1W 로 바꾸면 진짜 CB(벤치)는 앉아 있고 LB·RB가 CB·LWB로, DM이 RWB로 밀렸다(실측: CB자리 LB · RWB자리 DM). 좌우도 보지 않아 LB가 RWB에 섰다.
>   · **수정** — `promoteSlotFits()` 신설(제 포지션 선발은 그대로, 자리가 안 맞는 슬롯만 명단의 제 포지션/더 맞는 선수로 교체) + `slotFitScore` 에 **좌우 보정**(왼발 LB·LWB·LWF ↔ 오른쪽 자리 −6, 같은 쪽 +6) + `posSideOf()`. `js/game.js`.
>   · **검수(대형 3종 실제 클릭)** — 5-2-2-1W: GK · CB×3(조성민·하로운·차준서) · LWB 구진호(LB) · RWB 하우진(RB) · CM · DM · AM · ST — CB 자리에 CB 0건 위반, 반대쪽 발 윙 0건, 모든 슬롯이 제 포지션/포지션군. 4-1-4-1D · 4-4-2 도 동일.
> ⑦ **검증 `scripts/v151d_check.py` — 로컬 77/77 PASS** (ver 30 · team 9 · rel 10 · nat 6 · rep 8 · shop 7 · form 10) — 844×390 실제 버튼 클릭, 콘솔/페이지 오류 0.
>   · **회귀** — `DS_ONLY=scen,gk scripts/v151c_check.py` 18/18 (2골 차 문구·창단 GK 2명·정원 보충) · `DS_ONLY=report` 11/11 (결과서 scrollTop 0).
"> ⑩ **라이브 반영 — 2026-12-12** · 커밋 **`cd0d87e8`**(본편) + **`ebc9b9a6`**(결과서 폼 배지 문구 번역) + **`c448fcb1`**(HANDOFF 라이브 기록) · Pages **built**(ebc9b9a6) · `https://hojin8811-dev.github.io/Dot-soccer/?v=151&b=178` · `sw.js CACHE='dot-soccer-v151d-20261212-1'` · **라이브 md5 = 로컬 일치 13/13**(`index.html 76ed5fed` / `sw.js 7a761cdc` / `manifest.webmanifest 489eb4ef` / `js/game.js 6a120257` / `css/style.css ab5cfdcf` / `css/v114.css 9e6bf361` / `js/i18n/v151d-en 6a9d83a2 · ja 4cb7922c · zhtw 1c0b3234 · vi f8a17bf0 · es d2f8ff67 · pt d18c97d1` / `HANDOFF.md`) · 라이브 `DS_LIVE=1 scripts/v151d_check.py` — **최종 빌드에서 전 구간 PASS**(ver 35 · team 10 · rel 10 · nat 5 · rep 8 · shop 7 · form 10 = **85/85**, 힌트 잘림 0 · 헤더 겹침 0 · 마지막 행 가림 0 · 16개국 · 폼 배지 인라인 · `17+1⭐/18` · CB 윙 밀림 0) · 라이브 캡처 `downloads/v151d/live-v151d-01~07`. 폼 배지 문구는 en `Form surge` / ja `復活覚醒` 등으로 번역(한글 잔재 0) 확인. 라이브 90분 풀매치 재실행은 호진 님 지시("라이브는 다른애가 돌릴테니 넌 업그레이드만해")로 생략. 푸시는 `scripts/v151d_push.py`(GitHub Git Data API)로 `FILES=` 목록만 올렸다 — 부모 `b17af3a2`(assets/bgm 보존).
> ⑧ **실기 캡처 `downloads/v151d/`** — `v151d-01-myteam`(힌트 온전) · `v151d-02-release-top` · **`v151d-03-release-bottom`**(마지막 행 안 가림) · **`v151d-04-countries`**(16개국) · **`v151d-05-report`**(폼 배지 인라인) · `v151d-06-shop-chip`(17+1⭐/18) · `v151d-07-formation`.
> ⑨ **바뀐 파일** — `js/game.js`(힌트 위치 · promoteSlotFits/posSideOf/slotFitScore · sfMarkScroll · 이적시장 칩 · endMatch formNote · coachOneLine 배지) · `css/style.css`(.sq-mode/힌트/방출 바/국가 그리드/.rs-formnote) · `css/v114.css`(패널 스크롤바·힌트 고정) · 신규 `js/i18n/v151d-{en,ja,zhtw,vi,es,pt}.js` · `index.html`(`?v=151&b=178` · v151d 사전 6줄) · `sw.js`(`dot-soccer-v151d-20261212-1` · 프리캐시 b=178 · v151d 사전) · `manifest.webmanifest` · 신규 `scripts/v151d_check.py` · `scripts/v151d_probe*.py` · 이 문서. **세이브 형식 변화 없음.**

> **[v151c]** 기준 **v151c (`?v=151&b=177`)** — **🔧 3건: ① 2골 차 승리에 "한 골 차 승리" 코멘트(수석코치 한 줄·경기 종료 해설) ② 결과서가 스코어 칸이 잘린 채 열리는 문제 ③ 창단 직후 GK 3명** (2026-12-12)
> 호진 님 제보 — **① "2:0 승리인데 '한 골 차 승리'가 뜬다"**(경기 결과 캡처) · **② 결과서 상단 스코어가 잘림**(같은 캡처) · **③ "초기멤버에 골키퍼가 3명이야 · 창단 직후 총 3명이어서 1명 방출함"**.
> ① **원인** — `js/v112.js` `V.scenario()` 가 `margin === 1` 과 `margin === 2` 를 모두 `'win'` 으로 묶었고 `V.DRIB.win` 두 문장이 1골 차 전용("한 골 차 승리…", "다음엔 두 골 차로…")이라 **2:0·3:1·4:2 에도 "한 골 차 승리"** 가 나왔다. `bigwin`(margin ≥ 3) 둘째 문장도 "네 골 이상"이라 3:0 과 어긋났다.
>   · **수정** — `margin === 2` → **`'win2'`** 신설(2골 차 전용 코믹 2문장: "두 골 차 완승. 오늘은 막판까지 마음 놓고 볼 수 있었습니다." / "깔끔한 두 골 차 승리입니다. 다음 경기에서도 이 여유만 지킵시다.") · `bigwin` 둘째 문장 "네 골 이상" → **"세 골 이상"** · 1골 차(`win`)·역전(`comeback`)·무(`draw`)·패(`loss`/`bigloss`)는 그대로. 결과서(`game.js coachOneLine`)와 **경기 종료 해설(`match.js endMatch`)** 이 같은 표를 쓰므로 두 곳이 함께 고쳐졌다(호출부 변경 없음).
>   · **번역** — 새 문구 3개를 7개 언어로. 신규 `js/i18n/v151c-{en,ja,zhtw,vi,es,pt}.js`(각 3키)를 `index.html`·`sw.js` 프리캐시에 추가. ko 는 원문 그대로.
> ② **원인** — `showReport()` 가 `#modal` 만 새로 그리면서 **스크롤 위치를 0으로 보장하지 않아**, 결과서 본문(`.sheet-body`)이 내려간 상태로 열리면 맨 위 스코어(`.rs`)가 헤더 밑으로 잘렸다(호진 님 캡처: "2 : 0" 위가 잘림).
>   · **수정 (`game.js showReport` + `reportScrollTop(m)`)** — 그린 직후 · `requestAnimationFrame` · 60ms 뒤 **세 번** `#modal` · `.sheet` · `.sheet-body` 의 `scrollTop = 0` 을 맞춘다(레이아웃·이미지·비서 컷인이 늦게 앉아도 맨 위 유지). **검수: 실제 경기 결과서에서 `scrollTop 0` · `.rs` 상단이 본문 안(y 80 ≥ 70)에서 시작** · 본문을 400 내린 뒤 닫고 **[상세 결과서]로 다시 열어도 `scrollTop 0`**.
>   · **같은 결의 문장 오류 하나 더 (`coachOneLine`)** — 팽팽한 경기(xG 격차 0.4 미만)에서 이기면 늘 "**막판 집중력이 한 골 차를 지켰습니다**"라 2:0 승리에도 한 골 차라고 나왔다 → 승리 폭에 맞춰 `(gf-ga)` 골 차로 분기.
> ③ **원인(추적 끝에 확인)** — 창단 초기 18명(`data.js INITIAL_ROLES`)은 GK 2명이 맞고, 드래프트 GK 카드도 `fdSignPlayer()` 가 **같은 그룹(백업 GK)을 대신 방출**해 2명이 유지된다(실측: 4개 지점 모두 GK 2). 진짜 원인은 **세이브 로드 시 정원 보충 `padSquadTo18()`** — 보충 자리 목록이 늘 `['GK','CB',…]` 로 **GK 부터** 채워서, **17명 선수단이 새로고침/앱 재실행 한 번에 GK 3명**이 됐다(오픈 선물을 열려고 1명 방출 → 17명 → 재실행 → 보충 = GK 3). 실측 재현: 17명에서 새로고침 → `GK 3 (한지호·한우빈 + 아카데미 황이안)`.
>   · **수정 (`game.js padFillPositions()`)** — 보충 전에 현재 선수단의 포지션을 세어 **GK 가 2명이면 GK 를 아예 넣지 않고**, 1명이면 5번째 자리에만 넣는다(0명이면 예전처럼 GK 먼저). 필드 자리는 그대로 `CB·CM·ST·LB·RB·CM`.
>   · **함께 막은 경로** — 창단 직후(경기 0)에 **무작위 포지션 영입(일반 스카우트 600원)** 이 세 번째 GK 를 데려오면 필드(CB)로 바꿔 준다(`foundingGkCap()`). 경기를 치른 뒤 유저가 직접 고르는 이적·영입은 막지 않는다.
>   · **검수(844×390 실제 클릭)** — 국가 선택 직후 **GK 2(한지호·신규현)** → 드래프트 완료 **GK 2(한지호·하영호, 선발 1·벤치 1)** → 로비 **GK 2** · 마이팀 화면 GK 표기 **2개** · **1명 방출(17명) → 새로고침 → 보충 아카데미생 CB 1명 · GK 2명 유지** · 우편함 [받기] → 18/18 방출 → 금카드 입단 뒤에도 **GK 2 · 선수단 18**.
> ④ **검증 `scripts/v151c_check.py` — 로컬 51/51 PASS** (ver 13 · scen 7 · i18n 9 · report 11 · gk 11) — 844×390 실제 버튼 클릭, 콘솔/페이지 오류 0.
>   · **scen** — 2:0·3:1·4:2 → `win2`(두 골 차 문구) · 1:0·2:1 → `win`(한 골 차) · 3:0·4:1 → `bigwin`("세 골 이상"·"네 골" 잔재 0) · 0:0·1:1·0:1·0:3·역전 2:1 그대로. **2골 차 이상 승리에 "한 골 차" 문구 0건**.
>   · **i18n** — 새 문구 3개가 en·ja·zh-TW·vi·es·pt 에서 모두 번역(한글 잔재 0).
>   · **report** — 실제 관리자 스킵 경기 → 결과서 `scrollTop 0` · 스코어 안 잘림 · 본문 400 스크롤 → 닫기 → [상세 결과서] 재오픈 `scrollTop 0`.
>   · **gk** — 위 ③ 검수 6지점 + 오픈 선물 경로.
> ⑤ **실기 캡처 `downloads/v151c/`** — `v151c-00-title` · **`v151c-01-report-top`**(스코어 온전) · `v151c-02-report-scrolled` · **`v151c-03-report-reopen`** · **`v151c-04-lobby-after-draft`** · **`v151c-05-myteam-gk`**(GK 2명) · `v151c-06-pad-no-gk` · `v151c-07-gift-after`.
> ⑩ **라이브 반영 — 2026-12-12** · 커밋 **`7f73f463`**(본편) + **`7549e663`**(한 줄 평 승리 폭 분기 · 검수 스크립트) · Pages **built**(`pages/builds` commit 7549e663) · `https://hojin8811-dev.github.io/Dot-soccer/?v=151&b=177` · `sw.js CACHE='dot-soccer-v151c-20261212-1'` · **라이브 md5 = 로컬 일치**(`index.html 37b54401` / `sw.js f97d7225` / `manifest.webmanifest 69ebd2c0` / `js/v112.js 4745beae` / `js/game.js 67078f51` / `js/i18n/v151c-{en,ja,zhtw,vi,es,pt}.js` 6종) · 라이브 `DS_LIVE=1 scripts/v151c_check.py` **51/51 PASS**(실클릭 · 2:0 결과서 스코어 온전 · 두 골 차 문구 · 재오픈 scrollTop 0 · 창단 GK 2명 · 17명 새로고침 보충 GK 0) · 라이브 캡처 `downloads/v151c/live-*`. 푸시는 `scripts/v151c_push.py`(GitHub Git Data API)로 `FILES=` 목록만 올렸다 — 부모 `17cebc0`(assets/bgm 보존).
> ⑨ **바뀐 파일** — `js/v112.js`(scenario `win2` · DRIB.win2 · bigwin 문장) · `js/game.js`(reportScrollTop·showReport · padFillPositions·padSquadTo18 · gkCountOf/foundingGkCap · doScoutNormal · coachOneLine 승리 폭) · 신규 `js/i18n/v151c-{en,ja,zhtw,vi,es,pt}.js` · `index.html`(`?v=151&b=177` · v151c 사전 6줄) · `sw.js`(`dot-soccer-v151c-20261212-1` · 프리캐시 b=177 · v151c 사전) · `manifest.webmanifest` · 신규 `scripts/v151c_check.py` · `scripts/v151c_push.py` · `scripts/v151c_probe_gk.py` · `scripts/v151c_report_shot.py` · 이 문서. **세이브 형식 변화 없음**(`padGkSeen` 은 기록용 선택 필드).

> **[v151b]** 기준 **v151b (`?v=151&b=176`)** — **🔧 긴급 핫픽스 2건: ① 마이팀·클럽·이적시장·S매치에서 우편함 [받기]로 오픈 선물이 열린다 ② BGM 2중 재생(MP3 + 합성) 제거** (2026-12-12)
> 호진 님 제보 — **① "마이팀 등 다른 탭에서 우편함 [받기]로 오픈 선물을 열면 '선물을 열 수 없습니다'"** · **② "음원이 두개로 들려"**. 둘 다 v151 회귀라 두 파일만 고친 핫픽스다(쿠폰·시상식·전투 로직 무변경).
> ① **원인** — v151이 `open(force)` 에 넣은 **결산·경기 겹침 방지 게이트**가 `whyF === 'tab'` 까지 막았다. 우편함 [받기]는 `closeMail()` → `DS.V135.open()`(= `open(true)`) 인데, 로비가 아닌 탭에서는 `busyWhy()` 가 `'tab'` 이라 **false 를 돌려주고** `v142.js` 가 "선물을 열 수 없습니다" 토스트를 띄웠다. **수정 (`js/v135.js` open)** — `open(true)`(유저가 직접 연 경우: 우편함 [받기] · 상점 팩)는 **`match`·`season` 만 차단**하고 `tab` 은 통과. `open(false)`(자동 팝업)는 기존대로 `busy()`(tab 포함)에서 물러난다 — 결산·경기 겹침 방지는 그대로.
> ② **원인** — `js/bgm.js` `onShow()` 가 `mp3Set(mp3.want, 0.5)` 뒤 `return` 없이 아래 `if (want) { begin(want, 0.5); }` 까지 실행돼 **화면 복귀·전환마다 MP3 와 합성 BGM 이 겹쳐** 들렸다. **수정 3겹** — ⓐ `onShow()`: MP3 가 살아 있으면 `mp3Set` + `if (playing) synthHalt(0.1)` + **return**(합성으로 내려가지 않음). 오디오 컨텍스트 resume 은 효과음(SND)이 같이 쓰므로 그 앞에서 유지 ⓑ `mp3Set()`: 진입 시 `if (playing) synthHalt(0.15)` — 어떤 경로로든 MP3 가 켜지면 합성 즉시 정지 ⓒ `begin()`: 맨 앞 `if (mp3Ok(name)) return;` — MP3 가 살아 있는 한 합성 BGM 은 원천적으로 시작하지 않는다.
> ③ **함께 다듬은 것 (같은 동선)** — 새 구단은 **18/18(선발 11 + 벤치 7)이 기본**이라 금카드 [영입 확정]은 늘 '정원 18/18' 방출 시트로 온다. 그 시트에 v105 B3 취지를 살려 **🎁 금카드 영입 대상 카드**(이름 · 포지션 · OVR 69 · 20세 · 무료 영입 → 보유/잔액)를 맨 위에 넣었다(`js/v135.js` claim → `squadFullSheet({kind:'gift', name, pos, ovr, age})` · `js/game.js` squadFullTarget). `data-pending` 도 `gift:` 로 정리(예전 `gift:undefined`).
> ④ **검증 `scripts/v151b_check.py` — 로컬 69/69 PASS** (ver 11 · tab 29 · gift 14 · bgm 9 · guards 6) — 844×390 실제 버튼 클릭.
>   · **tab** — 마이팀 · 클럽 · 이적시장 · S매치 **4개 탭 각각**에서 상단 우편함 → 오픈 선물 [받기] → **금카드 시트 열림 · 후보 5장 · 가로 넘침 0 · [영입 확정] 390 안(294~328)** · "선물을 열 수 없습니다" 토스트 0. 같은 자리에서 `busyWhy()='tab'` 이고 **옛 게이트(`match||tab||season`)라면 blocked** 였다는 것을 함께 계측해 회귀 조건을 증명. 닫기(×)는 지급하지 않고 우편에 남는다(다음 탭에서 재현 가능).
>   · **gift** — 마이팀 → [받기] → 후보 카드 클릭 → [영입 확정] → **'선수단 정원 18/18' 시트**(금카드 대상 카드 표시 · 방출 6행 · 하단 바 bottom 365 ≤ 390) → [방출] → **선수단 18 유지 · 강태양 CB OVR 69 · 주급 0원 입단** · 방출 이적료 7,200 → 11,950 · 우편함 '수령 완료'.
>   · **bgm** — 로비 `layer='mp3' · synth=false · 볼륨>0 오디오 1개(lobby)` · 음원 200/206. **`DS.Bgm.onHide()` → `DS.Bgm.onShow()` 3회**: 매번 `mp3 · synth=false · 오디오 1개`(수정 전에는 synth BGM 이 같이 올라왔다) · 경기 진입 `match.mp3` 만 · 경기 중 복귀도 1개 · **[나가기] → 로비 복귀 `lobby.mp3` 만**. 오디오 컨텍스트는 복귀 때 `running`(효과음 정상).
>   · **guards(기존 동작 보존)** — 경기 중 `busyWhy()='match'` · 강제 열기 차단 유지 · 경기 8초 금카드 시트 0건 · 로비 복귀 시 자동 팝업은 그대로. 콘솔/페이지 오류 **0**.
> ⑤ **v151 회귀 검수 재실행** — `DS_ONLY=coupon,mail scripts/v151_check.py` **46/46** · `DS_ONLY=review,overlap` **20/20** (b=176 에서 쿠폰 42 · 결산 하단 바 12 · 결산/경기 겹침 8 · 우편함 4 모두 PASS).
> ⑥ **실기 캡처 `downloads/v151b/`** — `v151b-00-title` · **`v151b-01-myteam-mail-gift`**(마이팀에서 우편함 [받기] → 시트) · **`v151b-03-squadfull-gift`**(18/18 + 금카드 대상 카드) · **`v151b-04-after-release`**(강태양 입단 · 벤치 7/7) · **`v151b-05-mail-done`**(수령 완료) · `v151b-06-bgm-after-show` · `v151b-07-bgm-match` · `v151b-08-bgm-back-lobby` · `v151b-09-auto-popup-lobby` · `v151b-02-smatch-after-close`.
> ⑦ **바뀐 파일** — `js/v135.js`(open force 게이트 · claim 이 금카드 정보 전달) · `js/bgm.js`(onShow / mp3Set / begin 3겹 가드) · `js/game.js`(squadFullTarget gift 카드 · pendStr) · `index.html`(`?v=151&b=176`) · `sw.js`(`dot-soccer-v151b-20261211-1` · 프리캐시 b=176) · `manifest.webmanifest` · 신규 `scripts/v151b_check.py` · 이 문서. **세이브 형식 변화 없음.**
> ⑨ **라이브 반영 — 2026-12-12** · 커밋 **`1be7af2`** · Pages **built**(`pages/builds` commit 1be7af2) · `https://hojin8811-dev.github.io/Dot-soccer/?v=151&b=176` · `sw.js CACHE='dot-soccer-v151b-20261211-1'` · **라이브 md5 = 로컬 일치**(`index.html 743e043b` / `sw.js d42c4d5c` / `manifest.webmanifest 9749eeef` / `js/v135.js b003e04a` / `js/bgm.js a2c6adc8` / `js/game.js a6c35cb6`) · 라이브 `DS_LIVE=1 scripts/v151b_check.py` **ver+tab+gift 54/54 PASS · bgm 9/9 PASS**(실클릭 · 4개 탭 [받기] → 시트 · 18/18 방출 → 금카드 입단 · onHide→onShow 3회 mp3 1개) · 라이브 캡처 `downloads/v151b/live-*`. 라이브 90분 풀매치 재실행은 호진 님 지시("라이브는 다른애가 돌릴테니 넌 업그레이드만해")로 생략. 푸시는 `scripts/v151b_push.py`(GitHub Git Data API)로 `FILES=` 목록만 올렸다 — 부모 `701901d`(assets/bgm 보존).
> ⑧ **알려진 한계** — ⓐ MP3 가 살아 있는 동안 합성 BGM 은 시작하지 않으므로 `DS.Bgm.qaChain()/meter()` 같은 합성 체인 계측기는 `net` 이 없어 null 을 돌려준다(음원 실패 시 폴백 경로에서만 체인이 만들어진다). ⓑ iOS Safari 는 `HTMLMediaElement.volume` 을 무시하므로 페이드·덕킹이 하드 컷이 될 수 있다(대상은 안드로이드). ⓒ `?admin=1`·로고 5연타 관리자 진입은 그대로.

> **[v151]** 기준 **v151 (`?v=151&b=175`)** — **🎟 쿠폰 입력창 + 오픈 기념 쿠폰 4종 · 시즌 결산(시상식·결산) 하단 고정 액션 바 · 오픈 금카드 시트 겹침 방지** (2026-12-11)
> 호진 님 **[쿠폰 입력창 및 오픈 기념 쿠폰 4종 지시서]** + **[미미 v148 UI 소소한 2건]**. 라이브 90분 풀매치 재실행은 호진 님 지시("라이브는 다른애가 돌릴테니 넌 업그레이드만해")로 생략 — **844×390 실제 클릭 검수 + 커밋·푸시·Pages built·md5 일치**로 확인.
> ① **쿠폰 입력 UI (`js/game.js` COUPON_CODES·openCouponSheet·couponApply)** — 상단바 🎟 **쿠폰** 칩(어느 탭에서든, 남은 쿠폰 수 배지 · 다 쓰면 배지 숨김) → 시트가 열리면 **입력창 자동 포커스**, [사용] 버튼과 Enter 둘 다 동작. 대소문자·앞뒤 공백은 `trim().toUpperCase()` 로 무시(`  elevenopen  ` 테스트 통과). 아래 **코드 카드 4장**을 누르면 입력창이 그 코드로 채워진다(모바일에서 타이핑 없이 사용).
> ② **오픈 기념 쿠폰 4종 — 실제 게임 키에 맞춘 보상** (지시서가 전제한 `S.drinks`·`S.items` 는 이 게임에 없어 **실제 있는 키로 매칭**했다)
>
> | 코드 | 이름 | 보상 | 실제 지급 |
> | --- | --- | --- | --- |
> | `ELEVENOPEN` | 오픈 기념 | 드링크 3개 + 금화 1,000 | `S.drinks` +3 · `S.money` +1,000 |
> | `COACHSTYLE` | 감독 스타일 | 성향 변경권 1장 + 드링크 1개 | `DS.IAP.ticketAdd('personality')` +1 (v138 상점 990원 상품과 같은 장부) · `S.drinks` +1 |
> | `MANGOCLUB` | 망고 클럽 | 드링크 2개 + 금화 800 | `S.drinks` +2 · `S.money` +800 |
> | `WELCOMEFAN` | 웰컴 팬 | 금화 1,200 | `S.money` +1,200 (스카우트 갱신권은 인벤토리 키가 없어 지시서의 대안대로 금화) |
>
> · **드링크는 보유 장수(`S.drinks`)로 신설** — 컨디션 드링크 버튼(`conddrink`)·상점 드링크(`item drink`)가 **보유분을 먼저 쓰고**, 없을 때만 금화 600을 받는다. 로비 컨디션 바에 `보유 N장 · 금화 없이 사용`, 컨디션 만땅일 때도 `· 드링크 N장 보유` 로 남는다(받은 선물이 사라지지 않는다).
> ③ **중복·오류 안내** — 사용 기록은 **세이브 `S.usedCoupons`**(코드 대문자 배열)에 남아 같은 구단에서 두 번 받을 수 없다(재입력 → "이미 사용한 쿠폰입니다" 토스트 + 시트 안내, 금화 불변). 모르는 코드는 "쿠폰 코드를 확인해 주세요"(지급 0). 성공하면 `save()` → `renderAll()` 로 **상단바 금화·컨디션·컨디션 바가 즉시 갱신**되고 지급 내역 토스트가 뜬다.
> ④ **시즌 결산 하단 고정 액션 바 (`setSheet(…, foot)` · `.sheet-foot` · `css/style.css`)** — 미미 v148 지적. 844×390 에서 결산 본문이 스크롤되는 상태(실측 본문 366px / 보이는 254px)에서도 **[새 시즌 시작]**(우측 전폭) · **[시즌 시상식 다시 보기]**(좌측)가 시트 하단에 고정돼 스크롤 없이 눌린다(실측 버튼 bottom 369 ≤ 390 · elementFromPoint 가 버튼 자신). 본문을 끝까지 내려도 자리가 그대로다. **1단계 시상식 시트도 같은 바**로 [구단 결산 보기 →] 를 올려, 이전에 화면 아래가 잘리던 버튼이 온전히 보인다.
> ⑤ **오픈 금카드 시트 겹침 방지 (`js/v135.js` busyWhy·autoOpen·open·watchMatchStart)** — 원인 두 가지를 고쳤다. ⓐ 경기 중 표식은 `#app` 이 아니라 **`document.body` 의 `.in-match`** 인데 예전 코드는 엉뚱한 요소를 봤다 → 경기 중에도 자동 팝업이 떠서 첫 클릭을 먹었다. ⓑ 시즌 최종전 결과서를 닫으면 **200ms 뒤** 시상식/결산이 열리는데 그 틈에 5초 폴링이 시트를 띄워 결산을 덮었다 → `autoOpen` 은 900ms 뒤 한 번 더 확인한 뒤에 연다. 이제 '바쁨'은 `modal · m-sec · opening · splash · body.in-match · DS.Match.running · body.sec-open · 로비가 아닌 탭 · 아직 안 본 결산(S.seasonOver && !seasonReview.seen)` 이고, `open(force)` 도 경기·다른 탭·결산 흐름 위에서는 물러난다(우편함 [받기] 같은 강제 열기는 그대로 동작). 마지막 그물로 **경기 시작(`.in-match`) 순간 시트가 떠 있으면 바로 내린다**. 실측 — **결산 14초 겹침 0건 · 경기 14초 `.v135-sheet` 등장 0건**, 결산을 닫고 **새 시즌으로 돌아오면 그때 로비에서 뜬다**(대기 → 로비 복귀 뒤 표시).
> ⑥ **7개 언어** — `js/i18n/v151-{en,ja,zhtw,vi,es,pt}.js` 22키(쿠폰·쿠폰 등록·코드 입력·사용·사용 완료·사용한 쿠폰 u/n·중복/오류 안내·드링크 n장·성향 변경권 n장·금화 n·4종 이름·새 시즌 시작·시상식 다시 보기). 코드는 번역하지 않는다(ko/en/ja 실측).
> ⑦ **검증 `scripts/v151_check.py` — 로컬 84/84 PASS** (ver 15 · coupon 42 · review 12 · overlap 8 · mail 4 · compat 3) — 844×390 실제 버튼 클릭. 새 설치 → 타이틀 [게임 시작] → 창단식 → 비서 브리핑/드래프트 → 로비. 실측 요약 — 상단바 넘침 0(844/844) · 쿠폰 칩 실제 클릭 ok · 입력창 포커스 `cp-input` · 시트 가로 넘침 0 · [사용] 40px 높이·가림 없음 · **금화 7,200→8,200 · 드링크 0→3** · 재사용 차단 · 오류 토스트 · 나머지 3종(성향권 0→1 · 드링크 +3 · 금화 +2,000) · 새로고침 뒤 기록 유지 · 구세이브(usedCoupons/drinks 없음) 오류 0. 콘솔/페이지 오류 **0**.
> ⑧ **실기 캡처 `downloads/v151/`** — `v151-00-title` · **`v151-01-lobby-coupon-chip`** · **`v151-02-coupon-sheet`** · `v151-03-coupon-typed` · **`v151-04-coupon-success`** · **`v151-04b-condbar-drinks`**(컨디션 바 · 드링크 3장 보유) · **`v151-04c-condbar-use-drink`**(드링크 +10 · 보유 5장 · 금화 없이 사용) · `v151-05-coupon-dup` · `v151-06-coupon-bad` · **`v151-07-coupon-all-used`** · `v151-08-coupon-{en,ja}` · **`v151-11-awards`**(하단 바) · **`v151-12-review-footer`**(결산 하단 고정 바) · `v151-13-review-scrolled` · `v151-20-review-no-popup` · **`v151-21-popup-in-lobby`** · `v151-22-in-match` · `v151-30-mail-gift-sheet`.
> ⑨ **바뀐 파일** — `js/game.js`(COUPON_CODES·couponNorm/UsedList/Used/Of/RewardText/Grant/ChipHTML/SheetHTML/openCouponSheet/couponApply · drinkUse · drinksHeld · defaultState(usedCoupons·drinks) · load 보정 · setSheet(foot) · condBarHTML(보유 드링크) · conddrink·item drink → drinkUse · 상단바 🎟 쿠폰 칩 · onAction(couponsheet·couponfill·couponuse) · 결산 rvFoot · 시상식 aw-f-go · DS.game.coupons QA 훅) · `js/v135.js`(busyWhy/busy·autoOpen 900ms 재확인·open 게이트·watchMatchStart·busy/busyWhy 훅) · `css/style.css`(v151 섹션 — tb-coupon · .sheet-foot · .cpn-* · 844×390 2단 그리드) · 신규 `js/i18n/v151-*.js` 6종 · `index.html`(`?v=151&b=175`·v151 사전 6줄) · `sw.js`(`dot-soccer-v151-20261211-1`·프리캐시 b=175·v151 사전) · `manifest.webmanifest` · 신규 `scripts/v151_check.py` · 이 문서. **세이브 형식은 추가만**(`S.usedCoupons` · `S.drinks` — 없으면 빈 배열/0).
> ⑪ **라이브 반영 — 2026-12-11** · 커밋 **`74d52bd`** · Pages **built**(`pages/builds` commit 74d52bd · 12:02:05) · `https://hojin8811-dev.github.io/Dot-soccer/?v=151&b=175` · `sw.js CACHE='dot-soccer-v151-20261211-1'` · **라이브 md5 = 로컬 일치**(`index.html c9bef8a0` / `sw.js 203af918` / `js/game.js fd1eaa52` / `js/v135.js ee163956` / `css/style.css bfdd20cd` / `manifest.webmanifest f4e26779` / `js/i18n/v151-{en,ja,zhtw,vi,es,pt}.js` 6종) · 라이브 `DS_LIVE=1 scripts/v151_check.py` **coupon 42/42 PASS**(실클릭 · 금화 7,200→8,200 · 드링크 0→3 · 재사용/오류 차단 · en/ja 번역) · **review 12/12 PASS**(결산 하단 바). 라이브 90분 풀매치 재실행은 호진 님 지시("라이브는 다른애가 돌릴테니 넌 업그레이드만해")로 생략. 푸시는 이 사본에 `.git` 이 없어 `scripts/v151_push.py`(GitHub Git Data API)로 `FILES=` 목록만 올렸다 — 부모 `1bc33da`(그 사이 올라온 `assets/bgm/` 두 커밋은 base_tree 로 보존).
> ⑩ **알려진 한계** — ⓐ 드링크는 즉시 적용 아이템이 아니라 **보유 장수**다(쓰는 순간 전원 컨디션 +10). ⓑ `COACHSTYLE` 성향 변경권은 `js/iap.js` 의 **기기 localStorage 장부**라 구단 슬롯(.v3-save)과 따로 산다(기존 990원 상품과 동일한 동작). ⓒ `?admin=1`·로고 5연타 관리자 진입은 이번에도 그대로다(출시 전 잠금 여부는 호진 님 판단).


> **[v150]** 기준 **v150 (`?v=150&b=174`)** — **실제 MP3 BGM 연결(lobby·match 크로스페이드·자동재생 대응·합성 폴백) · 버튼음·축구 경기 효과음 강화(리미터·동시발음 상한)** (2026-12-11)
> 호진 님 **[실제 BGM 음원 연결 및 버튼·축구 경기 효과음 강화 지시서]**. 라이브 90분 풀매치 재실행은 생략(호진 님 "라이브는 다른애가 돌릴테니 넌 업그레이드만해") — **844×390 실제 클릭 검수 + 커밋·푸시·Pages built·md5 일치**로 확인.
> ① **실제 MP3 BGM 레이어 (`js/bgm.js` MP3·mp3Set·mp3Tick·mp3Silence·synthResume)** — `assets/bgm/lobby.mp3`(로비·이적·훈련·유소년·시상식) · `assets/bgm/match.mp3`(경기·승부차기·빅매치). `HTMLAudioElement` 두 개를 루프 재생하며 화면 전환 때 **크로스페이드**(이전 트랙 페이드아웃 + 새 트랙 페이드인, 약 0.55초 램프) — 뚝 끊기지 않는다. 볼륨은 지시서대로 **로비 0.42 · 경기 0.40**(효과음을 덮지 않는 선). 하프타임엔 ×0.82. 효과음(휘슬·함성·골) 순간 `duck()` 이 **BGM 볼륨을 0.34배로 내렸다 0.35초에 복귀**(실측 0.42 → 0.166 → 0.416).
> ② **모바일 자동재생 정책** — 첫 제스처 전에는 `play()` 를 부르지 않고 예약만 하고, 제스처(`pointerdown`/`touchstart`/`mousedown`/`click`/`keydown`)에서 재생. `play()` 거절(`NotAllowedError`)은 **'대기'로 두고 다음 클릭에서 재시도**(`mp3.blocked` 카운트, 콘솔 에러 0). 실제 정책으로 돌린 검수(`ignore_default_args` 로 Playwright 자동재생 해제)에서 첫 클릭 전 `layer:none` → 클릭 뒤 `layer:mp3` 확인.
> ③ **폴백·설정 연동** — 음원 로드/디코드 실패(`error` 이벤트·`err.code`)에서만 그 테마를 **기존 합성 BGM(`begin`)으로 폴백**(`mp3.fails`). 소리 OFF 는 MP3·합성 **모두 즉시 정지**(`mp3Silence` — volume 0 + pause), ON 은 지금 화면 테마로 재개. 탭 숨김(`visibilitychange`·`pagehide`)에서도 MP3 정지, 복귀 시 재개. 서비스워커는 **`assets/bgm/*.mp3` 요청을 가로막지 않는다**(Range·대용량 → 네트워크 통과, 프리캐시에도 넣지 않음 · 오프라인은 합성 폴백).
> ④ **효과음 출력 계층 (`js/match.js` SND)** — 마스터 게인 **0.85 → 1.0**(모바일 스피커에서 또렷하게) + **`DynamicsCompressorNode` 리미터**(threshold −8dB · ratio 8:1 · attack 3ms)를 master→limiter→out 로 삽입. BGM 도 같은 리미터를 지난다. **동시 발음 상한(`g2()` VOICE_MAX 16)** — 넘는 새 소리는 무음 게인으로 흘려 배속에서 위상이 겹쳐 찢어지지 않게(×4 실측 drop 30~37건, 콘솔 오류 0).
> ⑤ **버튼음(전역)** — `SND.ui()` 를 document **capture 'click'** 에 물려 게임 안 모든 버튼·탭·칩·카드에 경쾌한 스포츠 클릭음(삼각파 1180→1740Hz 45ms + 하이패스 노이즈 '칫', 35ms 스로틀). 실기 검수 21회 발음.
> ⑥ **슛·패스·휘슬·골대·글러브** — **슛**: ①가죽 몸통 저음(132→52Hz) ②가죽 '짝' 밴드 노이즈(1.6~2.9kHz) ③**강슛만** 바람 가르는 휘슬(430→3000Hz 170ms). **패스**는 강슛과 구분되는 '가볍게 톡'(215→122Hz + 2.4kHz 20ms). **휘슬**: 피리 배음 3개(2180·3260·4360Hz) + **34Hz 트릴**(±165센트) + 숨소리 — `long` 은 3연타(하프타임·종료), 숫자 인자는 볼륨. **골대**: 금속 비배음 5개(980~3460Hz) + 어택 클릭으로 '팅' 울림. **글러브(신규 `glove()`)**: 선방·펀칭에 가죽 '퍽'(185→70Hz) + 1.9kHz 스냅 — `save()` 에서 호출. **골**: 함성 3.0초 + 스타디움 박수 7연타(함성 s≥0.85) + 팡파르(심벌 크래시·팀파니 추가) 3단.
> ⑦ **검증 `scripts/v150_check.py` — 로컬 66/66 PASS** (ver 12 · snd 18 · play 36) — 844×390 실제 버튼 클릭. ⓐ 새 설치 → 타이틀 [게임 시작] → 🌐 한국어 → 창단식 → **킥오프에서 lobby.mp3 → match.mp3 전환(200 OK·볼륨 0.42/0.40·크로스페이드)** → **×2·×4 배속 실플레이 86분** → 나가기 → **로비 BGM 복귀** ⓓ 스크린샷 `downloads/v150/`(v150-00-title … v150-16-min85 · v150-fk-1~8 · v150-97-back-lobby · v150-98-stats). ⓑ BGM 음원 404 0건 · 콘솔/페이지 오류 0건(자동재생 미처리 포함). ⓒ 효과음 계측 `M.snd150()` — shot 3·pass 118·whistle 11·glove 3·ui 21, 리미터 −8dB/8:1, master 1.0.
> ⑧ **계측기** — `DS.Bgm.v150()`(layer·cur·want·blocked·duck·엘리먼트별 url/vol/paused/t/dur/ready/err/loop) · `DS.Match.snd150()`(gain·limiter reduction/threshold/ratio·voiceMax/voices/drop·종류별 발음 수).
> ⑨ **바뀐 파일** — `js/bgm.js`(MP3 레이어·mp3Set/mp3Tick/mp3Silence/mp3Halt/synthHalt/synthResume·onGestureRetry·play/stop/setHalf/duck/refreshMute/onHide/onShow/unlock/state 수정·`DS.Bgm.v150`) · `js/match.js`(SND: MASTER_GAIN·limiter·VOICE_MAX/g2·ui/glove·kick/pass/whistle/post 재작성·cheer 박수층·fanfare 크래시+팀파니·전역 버튼음 바인딩·save() glove 호출·shoot/goal/header `kick(…,'shot')`·`M.snd150`/`M.sfx` 확장) · `index.html`(`?v=150&b=174`) · `sw.js`(`dot-soccer-v150-20261211-1`·BGM 바이패스) · `manifest.webmanifest` · 신규 `scripts/v150_check.py` · `scripts/v150_smoke.py` · `scripts/v150_quick.py` · 이 문서. **세이브 형식 변화 없음.**
> ⑩ **알려진 한계** — iOS Safari 는 `HTMLMediaElement.volume` 을 무시하므로 아이폰에서는 페이드·덕킹이 하드 컷이 될 수 있다(OFF 는 pause 로 확실히 정지). 대상은 안드로이드(갤럭시·TWA) — 크롬에서 정상 동작 확인.

> **[v149]** 기준 **v149 (`?v=149&b=173`)** — **골 회복(공격형 마무리·공격수 헤딩) · 로우 블록 슛 억제 · 엔진 결정성(연출 난수 분리) · 폰 가로 '벽' 태그 가시성 · '봉쇄 대상' 라벨 확대 · 인플레이 이동 속도 정규화 + 도움에 패스·시야 반영 · 평점 기본선 하향** (2026-12-11)
> 호진 님 **[v149 밸런스 3건 + 미미 라이브 QA 3건 지시서]**. 경제는 손대지 않았다(호진 님 직접 확인 예정).
> ① **경기당 골 회복 (`js/match.js` V149.boxFinXg/boxFinAcc/headXg/headAcc/atkBoxXg/setHeadXg/goalK)** — v147의 `aerialScore` CB 하향(26→12) 뒤 경기당 골이 2.08 → 1.17로 떨어진 것을 되돌린다. 박스 안 **FW·MF** 슛 xG ×1.26 · 온타깃 +3.0%p, **FW·MF 헤더·다이빙** xG ×1.42(+세트피스 ×1.14) · 온타깃 +5.0%p, 공격형 성향이면 박스 마무리 xG 추가 +18%×세기, 마지막에 `goalK` ×1.55. **DF 가중은 v147 그대로**(DF 득점 비중은 계속 낮게).
> ② **로우 블록 상대 슛 억제 (`V149.lowStifle/lowStifleArc/lowBoxShotK/lowFarShotK/lowBlockShotK/lowHold`)** — 두 겹으로 건다 ⓐ 슛 **선택** 확률: 로우 블록 앞 박스 안 ×0.78 · 박스 밖 ×0.42 ⓑ 슛이 만들어지기 전에 **몸이 먼저 들어와 막는** 판정(`v149ShotStifle`) 박스 안 0.60 · 밖 0.72(막히면 슛 카운트에 들어가지 않는다) ⓒ v82 슈팅 블록 ×1.40 ⓓ 로우 블록이 공을 더 간수(shortBias +0.42)해 상대 공격 시간을 줄인다. **실측(OVR 73 · 90분 · 12경기)**: 상대 슈팅 5.64 → 약 3.3, xGA 1.36 → 0.9대. **대조군(4-4-2)보다 낮게**까지는 아직 못 내렸다 — 남은 슛은 크로스·세트피스 원터치 마무리처럼 `pShot` 게이트를 지나지 않는 경로다(다음 패치 후보).
> ③ **엔진 결정성 (`fxr()` 연출 난수 분리 · `simFrame`/`actionTimer`/`bubbleGate`/해설 타이머 리셋 · 얼굴 배정 격리)** — 미미 v146 실측(같은 시드 3회가 1:0·0:0·2:0)의 원인은 **연출이 판정 난수를 같이 쓰는 것**이었다: 파티클·관중 플래시·먼지·카메라 흔들림·색종이·PK 폭죽·잔디 자국·해설 문구가 화면 사정(프레임 수·이미지 로딩)에 따라 `Math.random` 을 다른 횟수로 뽑아 판정 난수 흐름을 밀었다. 이제 연출은 `fxr()` 전용 스트림만 쓰고, 해설 문구·타이머도 `fxr`/`fxPick` 으로 옮겼다. 앞 경기에서 이어지던 `simFrame`(프레임 일련번호)·`actionTimer`·`bubbleGate`(말풍선 게이트)·`fillerTimer`/`cmtQ`/`cmtT` 도 경기 시작에 0으로 리셋한다. 얼굴(초상화) 중복 배정은 연출 스트림으로 격리(얼굴 장부는 경기마다 달라진다). **검증 하네스에서는 선수 생성(`DS.makePlayer` 재시도 루프)이 재현되지 않아 스쿼드를 고정**(`scripts/v146_bal2.py` `__squad` 캐시 + `__pin` 지구력·몸싸움 고정)해야 한다 — 그 뒤 같은 시드·같은 조건에서 결과·슛·xG 가 일치한다(`scripts/v149_det.py`).
> ④ **[미미] 폰 가로 '벽' 태그 (`drawSetpieceLabels` lowZoom)** — 실측 배율이 **방송(기본) 2.073 · 전체 뷰 2.726 px/유닛**이라 v147의 `labelZoomMin 2.35` 경계는 **거꾸로** 걸려 있었다(일반 경기에서 숨고 전체 뷰에서 보임). 배율 비교를 버리고 **보기 모드로 판정**한다 — 방송 뷰에서는 `벽`·`니어`·`파` 라벨을 그리고, 전체 뷰에서만 숨긴다.
> ⑤ **[미미] '봉쇄 대상' 라벨 (`ovIsolate`)** — `7 * uiK()` → **`* V149.blockTagScale(2.0)`**. 844×390 에서 약 4.5px → 약 9px 로 커져 맨눈으로 읽힌다.
> ⑥ **[미미] 인플레이 과속 (`movePlayer` → `v149Speed`)** — 기본 발놀림 ×0.67, 11.2유닛/초 위는 지수로 눌러 **최고 13.2유닛/초(=8.98m/s, 월드 1유닛 0.68m)** 로 묶는다. 세트피스 대형·세리머니는 예외(연출). 실측 `M.v149()` — 평균 **10.6~10.8유닛/초(7.2~7.3m/s)** · **9.1m/s 초과 0%**(미미 지적 23.5%).
> ⑦ **[미미 v148 추가] 도움에도 패스·시야 (`v149KpK` · `v130PassP`)** — 킬패스(스루·크로스·컷백)를 **선택할 확률**(×0.8~1.7)과 **성공률**(+패스·시야 편차×0.11)에 패스·시야를 건다. (이 게임의 '시야'는 세부 능력치 `pas`='패스·시야' 하나다 — 별도 `vis` 키는 없다.)
> ⑧ **[미미 v148 추가] 평점 기본선 (`V148.shift`)** — 0.16 → **-0.02**. 평균 평점 7.05 → 6.6~6.8대, OVR 양의 상관은 유지(계수 ovrK·keyK·accK 그대로).
> ⑨ **검증 `scripts/v149_check.py` — 844×390 실제 버튼 클릭 32/34 PASS**(타이틀 → 한국어 → 창단식 → 킥오프 → 87분까지 실플레이 · 콘솔 오류 0 · 10개 시점 스크린샷 · 순위표). 실패 2건은 ⓐ sw 프리캐시 버전 문자열(수정 완료) ⓑ 세트피스 벽 계측을 세트피스 밖에서 샘플링한 타이밍 문제.
> ⑩ **계측기** — `M.v149()`(속도 분포·9.1m/s 초과율·박스 슛·막힌 슛) · `M.qaV149(tune)`(계수 A/B) · `M.qaScale()`(뷰 배율) · `M.qaFp/qaDeep/qaDeepHash/qaModObj`(결정성 지문).
> ⑪ **바뀐 파일** — `js/match.js`(V149·fxr/fxRange/fxPick·v149Speed/v149ShotStifle/v149KpK·drawSetpieceLabels·ovIsolate·movePlayer·shoot·v130PassP·v82TryBlock·M.start 리셋·M.stop 무변경) · `index.html`(`?v=149&b=173`) · `sw.js`(`dot-soccer-v149-20261211-1` · 프리캐시 b=173) · `manifest.webmanifest` · 신규 `scripts/v149_check.py` · `scripts/v149_det.py` · `scripts/v146_bal2.py`(하네스 스쿼드 고정) · 이 문서. **세이브 형식 변화 없음.**

> **[v148]** 기준 **v148 (`?v=148&b=172`)** — **시즌 시상식 분리(1단계 시상식 → 2단계 결산) · 트로피 캐비닛 6종 대회별 분리 · 선수 개인 커리어(대회별 우승·수상) 적립 · 경기 평점이 OVR·능력치를 반영 · 2부 준우승/FA컵 준우승 소액 상금** (2026-12-11)
> 호진 님 **[시즌 시상식 분리·6종 트로피·선수 커리어 지시서]** + **[평균 평점·도움 OVR/능력치 반영]** + **[2부 준우승·FA컵 준우승 소액 상금]**. 검증은 **844×390 실제 버튼 클릭**(`scripts/v148_check.py` 로컬 **63/63 PASS** · 콘솔 오류 0) + **90분 풀엔진 평점 실측**(`scripts/v148_rate.py`, 10경기). 호진 님 지시("라이브는 다른애가 돌릴테니 넌 업그레이드만해")에 따라 라이브 90분 풀매치 재실행은 생략하고 **커밋·푸시·Pages built·md5 일치**만 확인했다.
> ① **시즌 종료 2단계 분리 (`js/game.js` openAwardCeremony·awardCeremonyHTML·AW_TITLE·awWinnerHTML·awQuoteOf · onAction `awtoreview`/`awopen`/`seasonreview` · onAction `closemodal`)** — 38R 결과서를 닫으면 **먼저 '시즌 시상식' 모달**(`.sheet.awc-sheet` — 어두운 스포트라이트 무대, 금테)이 뜨고, 하단 **[구단 결산 보기 →]** 를 눌러야 기존 결산(2단계)이 열린다. 우승 시즌이면 최상단에 대회 트로피를 **등급별 연출**로 강조(2부=🥈 은빛 챌린저 컵 · 1부=🏆 금빛 리그 트로피 · FA컵=🏅 FA컵 챔피언 트로피 · 대륙=🌍 대륙의 왕관 컵 · 클럽월드컵=🌐 세계 클럽 왕좌 · 월드컵=👑 황금 지구본 컵)하고 `DS.Match.fanfare()/cheer()` 팡파르를 울린다. 리그 우승이 아니어도 **1부 승격**을 달성한 시즌은 🎟 승격 카드를 같은 무대에 세운다. 시즌 MVP·득점왕·도움왕·베스트 11 중 **우리 구단 수상자는 금테 + 기록 배지(OVR·평점 / 골 / 도움) + 짧은 수상 소감 말풍선**(시즌·이름으로 고정된 3종 문구 중 하나)으로 강조. 결산 안의 기존 `aw-sec` 시상식 섹션은 **'시즌 시상식 다시 보기' 링크 한 줄**로 바꿔 중복을 없앴다(실측: 결과서 닫기 → `S3 시즌 시상식` 자동, [구단 결산 보기 →] → `시즌 5 결산 · 2부`).
> ② **트로피 캐비닛 6종 분리 (`trophyCabinet()` · `trophyHTML()` 위임)** — FA컵 하나만 세우던 카드를 **2부 리그 · 1부 리그 · FA컵 · 대륙 챔피언스 · 클럽 월드컵 · 국가대표 월드컵** 6칸 그리드(가로 3열 × 2행)로 개편. 칸마다 **우승 회수(×N) + 최근 우승 시즌(S5 · S3)** 을 따로 보여 주고, 미우승 칸은 `—`. 데이터는 `S.career`(division·rank) · `S.cup.trophies` · `S.v42.cont.trophies` · `S.long.cwc.trophies` · `S.v107.wc.trophies` 에서 읽고 **구세이브 기본값 0/빈 배열 방어**. 구단 별(★) 집계(`lgStars`)는 종전 그대로(1부·FA컵·대륙·클럽월드컵). 시즌 종료 화면에서는 `S.career` 에 아직 이번 시즌이 push 되기 전이므로 **현재 시즌 우승을 더해** 바로 보이게 했다. 월드컵 우승 시즌은 새로 `wc.seasons` 에 남긴다(`js/v107.js` wcApply · game.js wcApply).
> ③ **선수 개인 커리어 적립 (`careerHonors`·`addHonor`·`honorChipsHTML`·`honorBlockHTML`·`grantSeasonHonors`·`seasonTitlesOf`)** — 선수 객체에 `p.career = {div2, div1, cup, cont, cwc, wc, mvp, scorer, assist, best11}` 를 방어적으로 채우고, 시즌 결산 때(`ensureSeasonReview`, `S.honorSeason` 로 한 시즌 1회) **당시 1군 스쿼드 전원**에게 그 시즌 우승(리그 1위 → 1부/2부 · FA컵 · 대륙 · 클럽월드컵 · 월드컵)과 **개인 수상(우리 선수만)** 을 적립한다. 표시는 **선수 상세 모달 '커리어' 밴드**(`🥈 2부 ×1 · 🏅 FA컵 ×1 · 🌍 대륙 ×1 · 🅰 도움왕 ×1 · ✨ 베스트 11 ×1` + `통산 트로피 3 · 수상 2회`)와 **명예의 전당 헌액 카드**(`hofAdd` 가 career 사본을 보관, 카드 하단 칩 줄)에서 한눈에 보인다. 실측 — 새 시즌 시작 뒤 헌액 카드 `🥈 2부 ×1 🏅 FA컵 ×1 🌍 대륙 ×1 🅰 도움왕 ×1 ✨ 베스트 11 ×1`.
> ④ **경기 평점이 실력을 반영 (`js/match.js` V148·v148Base·v148Power·v148TeamOvr · endMatch · rt.pa/pcP · 어시스트 가중 · `M.v148()`/`M.qaV148()`)** — v147까지 평점은 6.0에서 시작해 골·도움·선방 이벤트로만 오르내려(44명 표준편차 0.17 · OVR 상관 −0.13) 육성 체감이 없었다. 이제 v98 ⑦(포지션별 경기 기여) 뒤에 **기본 평점**을 더한다 — ⓐ 개인 OVR−팀 평균(×0.032, 상한 ±0.85) ⓑ 포지션 주 능력치(GK 반사·위치선정 / DF 수비·피지컬 / MF 패스·시야 / FW 결정력·공격) 표준 대비 편차 ⓒ **패스 성공률**(이 선수가 찬 패스 중 같은 편 연결, `v130.pt/po`) ⓓ 슈팅·유효슈팅(개수+정확도) ⓔ GK 선방 비율, 그리고 전 선수 공통 `shift +0.16`. **어시스트 평점 가중도 패스·시야 능력치를 탄다**(패스 55=+0.55 · 90=+0.67 · 30=+0.46 — 예전엔 누가 줘도 +0.55 고정).
>    · **실측 `scripts/v148_rate.py` — OVR 55~90 혼성 스쿼드 90분 풀엔진 10경기**: 평점 평균 **7.03 · 표준편차 0.755 · 최소 5.8 · 최대 8.47 · OVR 상관 0.442**(v147 기준선 같은 하네스: 평균 6.60 · 표준편차 0.582 · **OVR 상관 0.076**) · OVR 상위3 평균 7.61 vs 하위3 6.86. `M.qaV148({on:false})` 로 A/B 즉시 비교 가능.
> ⑤ **준우승 소액 상금 (`js/game.js` CUP_RUNNER·DIV2_RUNNER·cupRunnerPrize · ensureSeasonReview `runnerPrize` · newSeason 입금 · 결산 줄)** — 호진 님 "경제는 일단 내버려둬 … 대신 2부 준우승 이나 fa컵 준우승 소액이라도 줘". **기존 경제(원정 수입·게이트·드링크·우승 상금)는 손대지 않고** 두 자리만 더했다. **FA컵 준우승(결승 패배) 3,800원** — 우승 12,000 대비 약 32%, 결승에서 진 그 순간 입금(자동 결산으로 결승에서 진 경우도 동일, 한 시즌 1회 가드). **2부 리그 준우승(2위) 1,200원** — 새 시즌 시작에 다른 시즌 보상과 함께 입금. 결산 화면 '시즌 보상'과 '재정 결산'에 `2부 준우승 +1,200` · `FA컵 준우승 +3,800` 줄로 명시하고, 시상식 하단에도 준우승 상금 안내를 띄운다.
> ⑥ **검증 `scripts/v148_check.py` — 로컬 63/63 PASS** (ver 8 · flow 35 · e2e 6 · runner 8 · compat 6) — 844×390 실제 클릭: 새 설치 → [게임 시작] → 🌐 한국어 → 창단식(한국·완료·드래프트) → 로비 → (상태 준비) → 홈 **[결산 보기]** → **시상식(트로피 3종·수상 3관왕·소감)** → **[구단 결산 보기 →]** → 결산 → **[시즌 시상식 다시 보기]** → 클럽 캠퍼스 [🏆 명예의 전당] 건물 → **트로피 캐비닛 6칸** → 마이팀 → **선수 상세 커리어** → **[새 시즌 시작]** → **명예의 전당 헌액 카드**. e2e는 실제 **[킥오프] → 38R 종료(관리자 스킵 · 실제 판정) → 결과서 [확인] → 시상식 자동**까지. 모든 화면 **가로 넘침 0 · 콘솔/페이지 오류 0**. 구세이브(선수 career 없음 · seasonReview runner 필드 없음) 로드도 오류 0.
> ⑦ **실기 캡처 `downloads/v148/`** — `v148-00-title` · `v148-01-lobby-ko` · **`v148-02-awards`(시상식 3트로피·수상)** · `v148-03-review` · `v148-04-awards-again` · **`v148-05-cabinet`(6종 캐비닛)** · **`v148-06-player-career`(커리어 밴드)** · **`v148-07-hof`(헌액 카드 칩)** · **`v148-08-awards-runner`·`v148-09-review-runner`(준우승 상금)** · `v148-10~12-compat-*`(구세이브) · **`v148-13-e2e-result`·`v148-14-e2e-awards`(실제 38R → 시상식 자동)**.
> ⑨ **라이브 반영 — 2026-12-11** · 커밋 **`71c1d17e`**(본체) + **`612f9b68`**(시상식 라벨·배지 정렬 CSS) + **`e44a9edd`**(승격 카드 · 사전 6종 · 검수 스크립트) · Pages **built**(`pages/builds` commit 612f9b68) · `https://hojin8811-dev.github.io/Dot-soccer/?v=148&b=172` · `sw.js CACHE='dot-soccer-v148-20261211-1'` · **라이브 md5 = 로컬 일치**(`index.html e5031045` / `js/game.js d092f0dd` / `js/match.js 22f184fd` / `js/v107.js 3f4ed4dc` / `sw.js ffcb0f97` / `css/style.css b14afb21` / `js/i18n/v148-en.js 4631ec0e` / `js/i18n/v148-ja.js 3d87f8d6`) · 라이브 `DS_LIVE=1 scripts/v148_check.py` **ver+e2e 14/14 PASS**(실제 [킥오프]→38R→[확인]→`S3 시즌 시상식` 자동) · **라이브 실클릭 flow 35/35 PASS** · 라이브 캡처 `downloads/v148/live-*`. 라이브 90분 풀매치 재실행은 호진 님 지시("라이브는 다른애가 돌릴테니 넌 업그레이드만해")로 생략.
> ⑩ **푸시 경로** — 이 사본에는 `.git` 이 없어 `scripts/v148_push.py`(GitHub Git Data API)로 `FILES=` 목록만 올렸다. 부모 `2c81a3e`(그 사이 올라온 `assets/bgm/lobby.mp3`·`match.mp3` 두 커밋은 base_tree 로 보존 — 코드 변경 없음).
> ⑧ **바뀐 파일** — `js/game.js`(v148 상수 CUP_RUNNER/DIV2_RUNNER · careerHonors/addHonor/honorChipsHTML/honorBlockHTML/seasonTitlesOf/grantSeasonHonors · trophyCabinet/trophyHTML · AW_TITLE/AW_QUOTE/awardCeremonyHTML/openAwardCeremony · cupRunnerPrize/cupApply/cupSyncUser/cupFinishSeason · ensureSeasonReview(runnerPrize·honors) · newSeason(준우승 입금) · playerModal(커리어 밴드) · hofAdd/hofHTML(career) · onAction(awtoreview·awopen·seasonreview·closemodal)) · `js/match.js`(V148·v148Base/v148Power/v148TeamOvr · endMatch 기본 평점 · rt.pa/pcP · 어시스트 가중 · `M.fanfare/cheer` · `M.v148/qaV148`) · `js/v107.js`(wc.seasons) · `css/style.css`(v148 섹션: awc/awt/aww/tr-grid/hn-chip) · 신규 `js/i18n/v148-{en,ja,zhtw,vi,es,pt}.js` · `index.html`(`?v=148&b=172`) · `sw.js`(`dot-soccer-v148-20261211-1`) · `manifest.webmanifest` · 신규 `scripts/v148_check.py` · `scripts/v148_rate.py` · 이 문서. **세이브 형식은 추가만**(선수 `career` · `wc.seasons` · `S.honorSeason` — 없으면 0/빈 배열로 방어).
> **[v147]** 기준 **v147 (`?v=147&b=171`)** — **세트피스 대형 이탈·킥 순간 텔레포트 · '벽' 태그 겹침 · 세트피스 종료 뒤 링 잔재 · 전반 코너 미션 후반 잔존/코너 빈도 · 인플레이 과속 이동 · '고립' 오해 표기 · 세트피스 CB 공중볼 가중 하향** (2026-12-11)
> 호진 님 **[경기 움직임·세트피스·미션 버그 수정 지시서]** 6건 + 승인 ⑦. 검증은 **844×390 실제 버튼 클릭**(`scripts/v147_check.py` 로컬 **20/20 PASS** · 콘솔 오류 0) + 엔진 계측(`M.v147`) + 참고 시뮬(`scripts/v147_sim.py`, 8경기).
> ① **세트피스 대형 이탈·킥 순간 텔레포트 (`js/match.js` V147·setpieceBox·beginSetpiece·v82SnapSetpiece·separate)** — 후보를 공중볼 능력(`aerialScore`)만으로 줄 세우면 자기 진영(최대 95유닛)의 장신 CB가 니어/파포스트를 맡아 킥 순간 60유닛을 순간이동했다. 이제 ⓐ **공격 3분의 1(진행도 0.62)+볼 근접 가중**으로 줄 세우고 ⓑ 대기를 '고정 2.7초' → **핵심 슬롯(박스·벽) 도착 ±5유닛 또는 최대 6초**(실측 평균 2.6~3.0초, 최대 4.1초) ⓒ `v82SnapSetpiece`는 **이미 도착한 선수(±4유닛)만 정밀 정렬**하고 못 온 선수는 그 자리에서 계속 뛴다 ⓓ `separate()`는 **세트피스 setPos 쌍의 밀어내기를 절반(최소 간격만)**으로 줄여 벽 3명이 15~40유닛 흩어지지 않는다. 벽 간격 5.2 → **7.5유닛**.
> ② **'벽' 태그 겹침·위치 불일치 (`drawSetpieceLabels`)** — 계획 좌표(`spLayout.slots`)에 그려 빈 잔디에 '벽벽벽'이 세로로 겹치던 것을 **실제 선수 머리 위**로 옮겼다. 계획에서 **4유닛 이상 벗어난 선수는 태그 생략**(실측 1경기 248회 생략/322회 표시), 인접 태그는 위아래 교차 배치.
> ③ **세트피스 종료 뒤 이전 대형 잔재 (`beginSetpiece`·`drawSetpieceOverlay`·`drawSetpieceLabels`)** — 새 세트피스가 같은 종류·같은 팀일 때만 대형을 남기고(아니면 `spLayout=null`), 링·점선·낙하 궤적·'타깃' 라벨은 **지금 세트피스와 종류 일치 + `ball.kind==='contest'`** 일 때만 그린다. 골킥·스로인·짧은 재개에 이전 코너 링/궤적이 남던 문제 해소(실기 캡처 `v147-fk-4` 골킥에 잔재 0).
> ④ **전반 코너 미션·코너 빈도 (`missionState`·MISSION_POOL·resolveShot·v82TryBlock·v49Parry·v58GkClaim·resolveAirCross·doTackle·doCorner)** — '전반 코너 3개'가 87분까지 0/3으로 남던 문제: 미션에 `half1` 을 달아 **45분에 종료(실패 표시)**하고, **목표 3 → 1(라벨 `전반 코너 1개`, 6개 언어 사전 추가)** 로 낮췄다. 코너 발생도 현실 경로를 늘렸다 — **선방 0.30→0.75 · 슈팅 블록 0→0.60 · 벗어난 슛 굴절 0→0.45 · GK 쳐내기 0→0.40 · 펀칭 0→0.32 · 크로스 걷어내기 0→0.25 · 골라인 근처 태클 0→0.60**. 참고 시뮬 8경기 **경기당 코너 1.4 → 2.5**(홈 1.0, 전반 홈코너 0~2).
> ⑤ **인플레이 과속 이동 상한 (`movePlayer`·`separate`·`v75SealLines`·`v138SpotTake`·`v147PlaceTaker`·`v147ClampFrame`)** — 프레임당 이동 **0.6유닛(초당 36)** 상한을 이동·분리 보정·수비 라인 보정에 걸고, 엔진 마지막에 **전 선수 프레임 클램프**(킥오프·재개 지점 스냅처럼 코드가 세우는 연출은 예외)를 둔다. 스로인·골킥·간접 프리킥 키커를 공 자리로 **순간이동시키지 않고**(가까우면 정렬, 멀면 목표만 주고 찬다) 뛰어오게 바꿨다. 계측(`M.v147`) — **인플레이·세트피스 프레임 점프(>5유닛) 0건**(수정 전 1경기 5~21건 · CB 최대 36유닛).
> ⑥ **'고립' 오버레이 오해·저배율 라벨 (`ovIsolate`·`drawSetpieceLabels`)** — 원톱 봉쇄 카드의 링 라벨을 `고립` → **`봉쇄 대상 {선수}`** 로 바꿔 카드 효과임을 명시. 전체 뷰처럼 화면 축척이 작으면(배율 < 2.35) 니어·파·벽 세부 라벨을 숨긴다.
> ⑦ **세트피스 CB 공중볼 가중 하향 (`aerialScore`)** — 수비수 26 → **12**, 공격수 16 → **20**. S3 CB 15골(팀 득점 1위)의 원인이던 니어/파포스트 후보 독점을 풀어 스트라이커가 박스 주득점원이 된다. 참고 시뮬 8경기 **DF 득점 비중 15%**(수정 전 표본 20~50%, 다른 표본 0%), FW 득점 5/13.
> ⑧ **검증 `scripts/v147_check.py` — 20/20 PASS** (ver 6 · play 14) — 844×390 실제 클릭: 새 설치 → [게임 시작] → 🌐 한국어 → 창단식 → 비서·드래프트 → [킥오프] → **86분까지 직접 플레이**(하프타임 [후반 시작] 클릭·×2·전체 뷰) · 콘솔 오류 0. 항목별 — ② 벽 태그가 실제 선수(±4유닛) 위치에만 · 벽 간격 유지 ③ 인플레이 프레임 점프 **0건** ④ 46분 이후 '전반 코너 N/M' 미노출 · 코너킥 실제 발생(1/1) 확인.
> ⑨ **실기 캡처 `downloads/v147/`** — `v147-00-title` · `v147-01-founding` · `v147-01-lobby-ko` · `v147-02-kickoff` · `v147-03~14-min{03,08,14,22,30,38,44,50,60,70,80,85}` · **`v147-fk-1~8`(코너·골킥·프리킥)** · `v147-frames-{1,2}-0~5` · `v147-full-{1,2}-0~4` · `v147-98-stats` · `v147-99-end`.
> ⑩ **바뀐 파일** — `js/match.js`(V147·v147t·v147SlotsArrived/v147PlayerById/v147PlaceTaker/v147FrameWatch/v147ClampFrame · aerialScore · setpieceBox · beginSetpiece · v82SnapSetpiece · separate · movePlayer · v75SealLines · executeSetpiece · drawSetpieceOverlay/Labels · ovIsolate · missionState/MISSION_POOL · resolveShot·v82TryBlock·v49Parry·v58GkClaim·resolveAirCross·doTackle·doCorner · `M.v147`) · `js/i18n/mtx-{en,ja,zhtw,vi,es,pt}.js`(전반 코너 1개 4키) · `index.html`(`?v=147&b=171`) · `sw.js`(`dot-soccer-v147-20261211-1`) · `manifest.webmanifest` · 신규 `scripts/v147_check.py` · `scripts/v147_sim.py` · 이 문서. **세이브 형식 변화 없음**(엔진 판정·연출만).
> ⑪ **라이브 반영 — 2026-12-11** · 커밋 **`c2bee06`** · Pages **built**(`pages/builds` commit 일치) · `https://hojin8811-dev.github.io/Dot-soccer/?v=147&b=171` · `sw.js CACHE='dot-soccer-v147-20261211-1'` · **라이브 md5 = 로컬 일치**(`7917c041` / `d14278fc` / `f7c021f5` / `d89d0415` / `9e23f2b8`) · 라이브 `DS_LIVE=1 scripts/v147_check.py` ver **7/7 PASS** · 라이브 90분 풀매치 재실행은 호진 님 지시("라이브는 다른애가 돌릴테니 넌 업그레이드만해")로 생략.

> **[v146]** 기준 **v146 (`?v=146&b=170`)** — **포메이션·전술 성향이 판정에 실제로 걸린다: ① 수비형 로우 블록 ② 측면 오버래핑·크로스 전환 ③ 공격형 마무리·배후 노출 ④ 시즌 AI-vs-AI 공식에 성향 반영** (2026-12-11)
> 호진 님 **[포메이션·전술 성향 실측 기반 개선 지시서]**(동일 OVR 73 · 90분 풀엔진 308경기). 검증은 **844×390 실제 버튼 클릭**(`scripts/v146_check.py` 로컬 **29/29 PASS** · 라이브 ver+pace 16/16 · 라이브 실클릭 13/13) + **양 팀 OVR 73 통제 90분 풀엔진 대조**(`scripts/v146_bal2.py`).
> ① **수비형(5백·질식역습) 로우 블록 정상화 (`js/match.js` V146.low*)** — 예전엔 5-3-2·질식역습이 대조군(4-4-2·균형)보다 상대 xG·실점을 **더 많이** 허용했다(실측 xGA 1.89 vs 1.19). 이제 수비형 판정(`v146Low`)이 8곳에 걸린다 — ⓐ **MF 줄은 내려앉히지 않는다**(`lowMfDrop -5`: 실측에서 미드필드를 수비 줄에 붙이면 박스 앞이 뚫려 슈팅이 50% 늘었다) ⓑ 골문 앞 각도 차단 가중 0.74→0.89·발동 거리 +8 ⓒ 마크 추적 강화(±4→±5.6, 깊이 0.22→0.34) ⓓ 슈팅 블록 확률 ×1.40 ⓔ **박스 밖 슛 결정 확률 ×0.40 · 아크 중거리 ×0.35**(무리한 슛 대신 볼 돌리기) ⓕ 상대 슛 xG: 박스 안 ×0.80 · 박스 밖 ×0.62 · 정확도 −2%p ⓖ 크로스 공중볼 수비 +14%(3CB) ⓗ **공격 가담 축소**: 박스 침투 1명·침투 거리 ×0.82·윙백 전진 ×0.45·자기 슛 시도 ×0.85·자기 xG ×0.90·자기 진영 걷어내기 +0.30 ⓘ 자기 진영에서 짧게 돌려 점유를 지킨다(shortBias +0.15 · longBias −0.10 · throughBias ×0.92 · maxPass −2).
> ② **측면 오버래핑·크로스 전환 (`v82OverlapRun`·`v49Overlap`·`giveBall`·`resolveAirCross`·`v143TargetPass`)** — 측면 성향(`v146Wing` = 측면 오버래핑 0.75 + 측면 과부하 대형 0.25)일 때 ⓐ 오버래핑 발동 폭 30/70→38/62 · 확률 +0.36 · 유지시간 +0.9초 · 전진 +4 ⓑ **풀백·윙백이 측면에서 공을 잡아도 반대쪽 윙어·AM이 오버래핑/언더래핑**(주자 조건 확대) ⓒ 원투 오버래핑 반경 +8 ⓓ 크로스 공중볼 경합 승률 +16%(상한 0.86) ⓔ 크로스 마무리(헤더·발리·아크로) xG ×1.18 · 컷백 원터치 ×1.14 ⓕ 크로스 순간 박스 침투 +1명.
> ③ **공격형 마무리·배후 노출 (`v146Atk`)** — 게겐프레싱 0.75 · 전방 3명+ 대형 0.60. 슛 정확도 +3.0%p×세기 · 슛 xG ×1.10×세기 · **공격형이 내주는 슛 xG ×1.12**(배후 공간) · 수비 라인 +3유닛. → 다득점·고위험 양상이 순위표까지 드러난다.
> ④ **시즌 AI-vs-AI 공식에 성향 반영 (`js/game.js` simTeamOf·simPaceOf·simGoalsPaced·simGoals)** — `simGoals` 가 팀 id 를 받아 **포메이션 특성(DS.MU_TRAITS) + 전술 철학(DS.TACTIC_STYLES)** 으로 atkK·conK(0.78~1.22)를 만들어 곱한다(공격형 득점↑·실점↑ / 수비형 득점↓·실점↓ / 점유형 실점↓ / 측면형 득점↑). `playMatchRows`(1·2부 리그 전 경기) · `cupSimTie` · `contSimTie` · `lgCwcSimTie` · `simH2H`(PO) · QA `simRound/cupSim/contSim/v60CwcSim` 전부 id 를 넘긴다. 실측 — 39구단 계수 0.78~1.18, 전력 73:73 고정 기대 득점 **공격형 1.48 > 균형 1.30 > 수비형 1.10**, 8라운드 뒤 순위표에서 5-3-2D(con 0.78) GA 5~8 vs 4-2-3-1W(con 1.05) GA 10~13.
> ⑤ **동일 OVR 73 통제 대조표 (`scripts/v146_bal2.py`, 상대 = 4-4-2·균형 OVR 73, 각 36경기 90분 풀엔진 · 여러 페이지에 같은 시드로 번갈아 측정)**
>
> | 성향 | 득점 | 실점 | 점유 | xG | xGA | 슛 | 슛A | v49 오버래핑 | 크로스 | 컷백 | 측면 진입 |
> | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
> | 대조군 4-4-2·균형 | 1.42 | 1.42 | 48.4% | 1.51 | 1.33 | 5.33 | 4.50 | 0.69 | 0.83 | 0.42 | 2.39 |
> | 공격형 4-3-3·게겐프레싱 | 1.19 | 0.94 | 49.3% | 1.26 | 1.19 | 4.33 | 4.31 | 0.47 | 2.81 | 1.44 | 4.75 |
> | 수비형 5-3-2·질식역습 | 0.83 | 1.14 | 46.5% | 0.95 | 1.36 | 3.33 | 5.64 | 0.83 | 1.75 | 0.28 | 0.92 |
> | 점유형 4-4-2·티키타카 | 1.22 | 1.42 | 53.8% | 1.18 | 1.32 | 3.89 | 4.14 | 0.94 | 0.61 | 0.78 | 2.89 |
> | 측면형 4-2-3-1·측면 | 1.22 | 1.28 | 43.8% | 1.38 | 1.20 | 4.22 | 4.31 | 1.25 | 3.56 | 2.17 | 4.72 |
>
>   · **v145b 기준선(같은 방법·각 15경기)** — 대조군 xGA 1.19 vs 수비형 **1.89**(수비형이 +0.70 더 허용) · 측면형 xG **0.73**(대조군 1.55)에 크로스 3.13 · 오버래핑 0.87. → v146 에서 수비형 xGA 격차 +0.70 → **+0.03**, 측면형 xG 0.73 → **1.38**·오버래핑 0.87 → **1.25**·컷백 1.67 → **2.17**. 별도 60경기 표본에서도 수비형 득점 0.75(대조군 1.17)·실점 1.08(1.12), 측면형 크로스 3.75·컷백 1.55·오버래핑 1.17.
>   · **남은 것** — 수비형은 여전히 **상대 슈팅 수가 대조군보다 많다**(5.64 vs 4.50, 대부분 박스 밖 원거리). 슛 하나의 질은 크게 낮아졌지만(xGA/슛 0.24 vs 0.30) 물량이 많아 xGA 는 대조군과 비슷한 수준(1.36 vs 1.33)이다.
>   · **시드/상태 점검** — 같은 시드·같은 대진을 반복하면 **경기마다 결과가 달라진다**(같은 페이지에서 seed 777 을 3회 → 1:0 · 0:0 · 2:0). RNG 시드는 경기 시작 직전 값이 같게 맞춰지지만(`sd1` 동일), 엔진이 경기 사이에 완전히 초기화되지 않는 전역 상태가 남아 있다. 그래서 대조표는 **한 페이지에 성향들을 같은 시드로 번갈아 넣고 여러 페이지에 나눠** 측정했다(`--interleave --pages`). 이 누수 자체는 v146 에서 고치지 못했고 다음 버전 과제로 남긴다.
> ⑥ **실기 검증 `scripts/v146_check.py` 로컬 29/29 PASS** (ver 7 · play 14 · pace 8) — 844×390 실제 클릭: 새 설치 → 타이틀 [게임 시작] → 🌐 한국어 → 창단식 [한국으로 시작]·[창단 완료] → 비서·드래프트 → [킥오프] → **86분까지 직접 플레이**(하프타임 [후반 시작] 클릭·×2 배속·전체 뷰) · 콘솔 오류 0. ④는 `DS.game.qa.simPaces/simGoalMean` + 8라운드 실제 결산 뒤 **순위표를 실제 클릭**해 득실 숫자까지 확인.
> ⑦ **실기 캡처 `downloads/v146/`** — `v146-00-title` · `v146-01-founding` · `v146-01-lobby-ko` · `v146-02-kickoff` · `v146-03~08-min{06,20,36,50,66,82}` · `v146-fk-1~6` · `v146-frames-{1,2}-0~5` · `v146-full-{1,2}-0~4` · `v146-season-table-844x390` · `v146-99-end`.
> ⑨ **라이브 반영 — 2026-12-11** · 커밋 **`2d493ae`** · Pages **built**(`pages/builds` commit 일치) · `https://hojin8811-dev.github.io/Dot-soccer/?v=146&b=170` · `sw.js CACHE='dot-soccer-v146-20261211-1'` · **라이브 index.html·js/match.js·js/game.js·sw.js md5 = 로컬 일치**(`fefc4949` / `37277d84` / `d1d401f9` / `45c673d5`)
>   · **라이브 `DS_LIVE=1 scripts/v146_check.py` ver+pace 16/16 PASS** · **라이브 실클릭 플레이 86분까지 13/13 PASS** ([타이틀]→창단식→[킥오프]→전체 뷰 6·30·60·85분) · 콘솔 오류 0 · 라이브 캡처 `downloads/v146/live-*`
>   · 푸시 경로: 이 사본에는 `.git` 이 없어 `scripts/push_via_api.py`(GitHub Git Data API)로 `FILES=` 목록만 올렸다. 부모 `13d751d`.
> ⑧ **바뀐 파일** — `js/match.js`(V146·v146LowForm/v146Low/v146Wing/v146Atk/v146ShotGate/v146StyleAdj · blockOf·defendTarget·pressConfig·assignRuns·assignSupport·giveBall · v82OverlapRun·v49Overlap · v82TryBlock · resolveAirCross · shoot · v143TargetPass · `M.v146/qaV146/qaV146Tune`) · `js/game.js`(simTeamOf·simPaceOf·simGoalsPaced·simGoals(id) · playMatchRows·cupSimTie·contSimTie·lgCwcSimTie·simH2H·QA 시뮬 4곳 · qa.simPace/simPaces/simGoalMean/squadsPace) · `index.html`(`?v=146&b=170`) · `sw.js`(`dot-soccer-v146-20261211-1`) · `manifest.webmanifest` · 신규 `scripts/v146_bal2.py`(통제 대조 실측) · `scripts/v146_check.py`(실기 검수) · `scripts/v146_game_check.py`(④ 단독 검증) · `scripts/v146_merge.py` · 이 문서. **세이브 형식 변화 없음**(엔진 판정·시즌 공식만).

> **[v145b]** 기준 **v145b (`?v=145&b=169`)** — **초반 '어이없는 패스미스' 수정(상대 발밑 직조준 폐지 · 기본 패스 성공률 상향) + 최전방 '고립'(상대 골대 앞에 박힌 CF) 수정** (2026-12-11)
> 호진 님 지시서(v145b) + steering(87분 프리킥 캡처: 상대 최전방 1명이 우리 골문 페널티박스 앞에 혼자 박혀 있음). **검증은 844×390 실제 버튼 클릭만** — 타이틀 [게임 시작] → 창단식 [한국으로 시작]·[창단 완료] → 비서 [이 감독님과 시작] → 드래프트 카드 5장 → [드래프트 완료] → 브리핑 → [킥오프] → 86분까지 직접 플레이(`scripts/v145b_check.py` **13/13 PASS**, 콘솔 오류 0).
> ① **원인 A — 실패 패스의 상대 발밑 직조준 제거 (`js/match.js` kickPass)** — 예전에는 `!v130good`일 때 리시버 반경 20 안의 가장 가까운 상대를 찾아 `tx/ty = 상대±1.2`로 **대놓고 상대 발밑에 찔러 주고** `ball.receiver=null`로 우리 편을 놓아 버렸다(어이없는 패스미스의 정체). 이제 **리시버는 그대로 두고**, 리시버→상대 방향의 **수직으로 1.8~3.0유닛만 비켜서** 조준한다(`V130.badDriftMin/Max`). 공은 우리 편 쪽으로 가다가 길목의 상대에게 걸리거나(차단 ×3.4) 옆으로 흘러나가고, 리시버는 계속 공을 쫓는다. `passBadErr` 2.40 → **1.65**(10유닛 밖으로 튀던 오차 축소).
> ② **원인 B — 풀체력 초반 기본 패스 성공률 상향 (`V130.passB/passA` + `shortBonus`)** — `0.06 + pas×0.0095`(pas 70 = 72.5%) → **`0.26 + pas×0.0080`**(pas 60 = 74% · 70 = 82% · 90 = 98%→상한 95%) + **짧고(≤16)·압박(4.4유닛)·길목이 없는 기본 패스 보정 +0.06** → **pas 70 짧은 패스 = 88%**. 스루(−5.5%p)·크로스(−3.5%p)·롱킥(−4.5%p)·강한 압박(−5.5%p)·길목 차단(−5%p/명)·체력 주황/빨강(×0.90/0.80)은 종전대로 깎여 **미스는 그런 장면에서만** 나온다.
> ③ **최전방 '고립' — 진짜 원인은 4-4-2 CF 목표의 부호 버그 (`v143TargetPass`)** — `cfP.ty = gy + dir × max(6, dST − 2.6)`에서 dST는 **골대 앞 선수가 음수**인 값이라, 4-4-2의 **CF가 골라인 뒤(홈 −6 · 원정 160)** 로 찍혔다 → 화면에는 최전방 1명이 상대(우리) 골대 앞뒤에 박혀 있었다(호진 님 캡처의 '고립' 선수). 이제 `min(dST + 2.6, −6)`으로 **ST보다 2.6유닛 골대에서 먼 쪽**, 골대 앞 6유닛보다 가까이 들어가지 않는다.
> ④ **최전방을 공과 연결 (`V145B.fwTether`)** — 공 위치와 무관하게 포메이션 앵커(최전방 80% 지점)를 쓰던 목표를, **공보다 `22 + 18×공 진행도`유닛(윙어 +7) 이상 앞서지 않게** 제한했다(공격·수비 양쪽). 공이 자기 진영에 있으면 원톱이 하프라인 부근에서 연결을 받는다. **복귀 중 감속 제거** — `v143TempoK`가 목표까지 12유닛 넘게 남았을 때(복귀 중) 걷기/조깅(0.74배)을 걷어내 정상 속도로 돌아온다.
> ⑤ **참고 시뮬레이션 (`scripts/v145b_sim.py`, 같은 시드 10경기)** — 전체 패스 성공률 **66.6% → 82.1%** · 성공 판정 패스 실제 연결 86.3% → 86.7% · **실패 판정 패스가 실제로 끊기는 비율 61.4% → 27.5%**(상대 발밑 직조준이 사라져 실패 패스도 리시버 옆으로 흐른다) · **경기당 골 1.60 → 1.60**(득점 인플레 없음). v145와 같은 조건·같은 시드 비교다.
> ⑥ **최전방 박힘 계측 (`scripts/v145b_camp.py`, 3경기 1,217프레임)** — 상대 진영 공격 중 우리 박스(y>132)에 서 있는 상대 선수 **정지·고립 프레임 0**(수정 전 측정에서는 away ST가 공보다 60~70유닛 앞에서 ty≈130, 4-4-2 CF ty=−6).
> ⑦ **실기 캡처 `downloads/v145b/`** — `v145b-00-title` · `v145b-01-founding` · `v145b-01b-after-founding` · `v145b-02-kickoff` · `v145b-03~16-min{03,06,10,14,20,28,36,44,50,58,66,74,82,85}` · `v145b-fk-1~6`(프리킥·코너) · `v145b-frames-{1,2}-0~5`(20·60분대 연속 6프레임) · **`v145b-full-{1,2}-0~4`(전체 뷰 = 22명 전원이 한 화면, 24·76분대)** · `v145b-99-end`. 스크린샷을 직접 열어 패스 연결·22명 대형을 눈으로 확인했다.
> ⑧ **바뀐 파일** — `js/match.js`(kickPass 실패패스 조준·V130 passB/passA/shortBonus/passBadErr/badDrift · V145B·v145bFwTether · v143TempoK 복귀 예외 · v143TargetPass CF 부호 · `M.qaPosAll()` 진단 훅) · 신규 `scripts/v145b_{sim,camp,set,trace,flow,check}.py` · `index.html`(`?v=145&b=169`) · `sw.js`(`dot-soccer-v145b-20261211-1` · 프리캐시 b=169) · `manifest.webmanifest` · 이 문서. **세이브 형식 변화 없음**(판정·이동 목표만).
> ⑨ **라이브 반영 — 2026-12-11 13:12** · 커밋 **`64e38d6`** · Pages **built**(`pages/builds` commit 일치) · `https://hojin8811-dev.github.io/Dot-soccer/?v=145&b=169` · `sw.js CACHE='dot-soccer-v145b-20261211-1'` · **라이브 index.html·js/match.js·sw.js md5 = 로컬 일치**(`21975f61` / `581177c2` / `4a98397c`)
>   · **라이브 `DS_LIVE=1 scripts/v145b_check.py` [A] 7/7 PASS** · **라이브 실클릭 플레이 86분까지**(새 구단 창단→킥오프→전체 뷰 24·76분) 11/12 PASS — 실패 1건은 검수 시간을 줄이려 `MARKS` 를 8개로 줄인 탓의 '스크린샷 10개 이상' 기대값뿐이고 화면·콘솔 오류 0 · 라이브 캡처 `downloads/v145b/live-*`

>
> **[v145]** 기준 **v145 (`?v=145&b=168`)** — **감독 승급 사다리 개편(2부 우승 → 은 · 1부 우승 → 금) · 최초 2부 우승 1회 한정 금카드 1명 무료 영입 · MP 사용처(승부처 1경기 부스트 · MP 12) + MP 적립 상한 12~40 → 8~20 · 이적 창 마감/갱신 때 협상 시트 유지 · 보상형 광고 금화 600 → 500 원복** (2026-12-11)
> 호진 님 지시서(v145) 5건: ① 광고 금화 500 원복 ② 승급 사다리(2부 우승 → 은 / 1부 우승 → 금 / 월드컵 우승 → 레전드) ③ 최초 2부 우승 금카드 1명 ④ MP 사용처(승부처 1경기 부스트) + MP 습득 하향 ⑤ 이적 창 마지막 라운드 매물 갱신 때 협상 시트가 닫히는 버그. **검증은 844×390 실제 버튼 클릭**(`scripts/v145_check.py` **69/69 PASS** · 콘솔/페이지 오류 0).
> ① **보상형 광고 금화 500 원복 (`js/iap.js` REWARD_DEFS.gold)** — v144 에서 지시값 600 을 그대로 넣었지만 직전 코드값은 500(v133)이었다(당시 HANDOFF ⑨에 '하향 의도면 500 으로 되돌리면 된다'로 적어 둔 그 한 줄). 이제 `amount: 500 · line: '광고를 끝까지 보면 금화 500을 받습니다'`. 실측 — 광고 시트 `📺 광고 보고 지원금 · 500 (3/3)` · 금화 칩 시트에 600 없음 · 백과 「보상형 광고 금화」 `1회 금화 500(하루 최대 1,500)` · en `Watch the ad to the end for 500 gold`(6개 언어 사전 `js/i18n/v145-*.js`).
> ② **감독 승급 사다리 개편 (`js/game.js` mgrAfterTitleWin·promoteMgrTo·applyPromo·ensureSeasonReview)** — 사다리를 **`2부 우승 → 은` / `1부 우승 → 금` / `국가대표 월드컵 우승 → 레전드(+전용 오라 7종 추첨)`** 으로 바꿨다. `클럽 월드컵 우승 → 은→금` 은 폐지(클럽 월드컵은 승급과 무관 — 단, CWC 출전권은 종전대로 '대륙 챔피언스 우승/4강'이 연다). 승급은 '목표 등급보다 낮을 때 그 등급까지'로 처리해 **중간 대회를 건너뛴 구단(2부 PO 승격 → 1부 우승)도 막히지 않는다**. 기존 동작(레전드 랜덤 오라 · 은/금 라인 버프 · 전술 카드 슬롯 동3/은4/금5/레6)은 그대로 — 실측 2부 1위 → 은(`2부 리그 우승`), 그 뒤 1부 1위 → 금(카드 한도 **4 → 5**), 동급에서 1부 우승 → 금, 월드컵 우승 → 레전드 + 오라 「철벽 요새」, 클럽 월드컵 우승은 등급 변화 없음. 결산 시트 승급 줄의 사유도 `rv.promo.why` 를 그대로 쓴다.
> ③ **최초 2부 우승 금카드 1명 (`js/game.js` awardGoldGift·goldGiftOpen·claimGoldGift·goldGiftHTML · openSeasonReview · 로비 결산 히어로)** — **세이브당 1회**(`S.goldGiftDone`)만 지급한다(2부 반복 우승 파밍 차단). 결산 순간에 금카드를 만들어 `S.goldGiftPlayer` 에 담고(새로고침·앱 종료에도 유지), 결산 시트 · 홈 [🎁 금카드 영입] 버튼에서 받는다. 포지션은 **가장 얇은 그룹**(같은 그룹 최고 OVR 이 가장 낮은 곳)에서 뽑고, **OVR = 우리 구단 최고 +3(하한 70 · 상한 80) · 잠재 88 · 21~24세**. 정원이 18/18 이면 기존 `openSquadFullSheet`(가장 약한 6명) 흐름으로 **1명 방출 → 그 자리 영입**하고, 자리가 있으면 바로 합류한다 — 실측 만석 18 → 18(방출 1+영입 1 · 19명 초과 0), 빈 자리 17 → 18, 두 번째 2부 우승엔 카드 없음, 카드가 대기 중이면 홈 결산 히어로에 [🎁 금카드 영입] 노출.
> ④ **MP — 사용처 + 습득 하향 (`js/v107.js` mpCap · `js/game.js` MP_BOOST·mpBoostState·mpBoostOn/Off/Toggle/Consume·mpBoostHTML·v42MatchPayload·startMatch)** — ㉠ **시즌 MP 상한 12+2×(시즌−1)·최대 40 → 8+1×(시즌−1)·최대 20**(시즌 1·2·5·10·13 = 8·9·12·17·20). 20시즌 실측 MP 569 사장(v143 보고)의 절반 수준. ㉡ **승부처 1경기 부스트** — 감독실(전술 연구소) [🔥 승부처 부스트] 카드에서 **MP 12** 를 내고 다음 1경기 **시작 모멘텀 +15 · 전술 카드 코스트 −5** 를 켠다. 경기 페이로드(`v42MatchPayload`)가 같은 값을 실어 실제 판정에 들어가고, **킥오프에서 1회 발동하면 자동 해제**(다음 경기엔 안 남는다). 켠 뒤 발동 전에 끄면 **MP 12 를 돌려준다**. 홈 다음 경기 카드에 `🔥 부스트` 배지. 실측 — armed true·MP 30→18, 페이로드 momStart 0→15·cardCost 0→5, 해제 시 18→30, 킥오프 뒤 armed false·다음 경기 페이로드 0, MP 3 이면 버튼 잠금 + `MP 부족 · 12 필요`, 1시즌 40 요청 → **8 적립**.
> ⑤ **이적 창 갱신/마감 때 협상 시트 유지 (`js/game.js` negoStaleCode·negoStaleText·negoSheetOpen·negoRefreshIfStale·negoRender·negoOffer/Counter/Stamp·ensureMarket)** — v143 20시즌 보고 ③의 버그. 예전에는 도장/제안 순간 매물을 못 찾으면 `negoSess=null` + `closeModal()` 로 **시트를 통째로 닫고** '이미 마감된 매물입니다' 토스트만 남겼다. 이제 세션과 화면을 그대로 두고 **이유(매물 갱신 / 창 마감) + 협상하던 선수·조건 + [이적시장으로]** 를 같은 시트에 보여 준다. 매물이 통째로 갈아끼워지는 순간(`ensureMarket` 재생성)에도 열려 있는 협상 시트를 감지해 그 자리에서 안내로 바꾼다. 실측 — 갱신 뒤 시트 유지(`stale=gone` · 선수 정보 유지) · 창 마감 뒤 유지(`stale=closed`, 예전엔 닫힘) · [이적시장으로] → 이적 탭 복귀 · 오류 0.
> ⑥ **검증 `scripts/v145_check.py` — 69/69 PASS** (ver 6 · ad 7 · ladder 13 · gift 16 · boost 12 · nego 10 · i18n 4 · err 1) · 844×390 실클릭 · 콘솔/페이지 오류 0 · 캡처 `work/v145/shots/` — `v145-ad-sheet(-en)` · `v145-ad-mock-en` · `v145-book-club` · `v145-book-tour` · `v145-ladder-div2` · `v145-review-div2` · `v145-gift-review/-release/-signed/-lobby/-direct/-en` · `v145-boost-card/-on/-prep/-locked/-en` · `v145-nego-sheet/-refresh/-closed/-stale-en`.
>   · **회귀** — `scripts/v144_check.py DS_ONLY=draft,lobby,youth` **13/13** · `DS_ONLY=skip` **11/11** (광고 금화 값 변경 뒤에도 스킵권 광고 흐름 그대로).
> ⑦ **바뀐 파일** — `js/iap.js`(광고 금화 500) · `js/v107.js`(mpCap 8~20) · `js/game.js`(승급 사다리·금카드·MP 부스트·협상 시트 유지·백과 3줄·QA 훅 `DS.game.v145`) · 신규 `css/v145.css` · 신규 `js/i18n/v145-{en,ja,zhtw,vi,es,pt}.js`(각 25키) · `index.html`(`?v=145&b=168` · css 1 · 사전 6) · `sw.js`(`dot-soccer-v145-20261211-1` · 프리캐시) · `manifest.webmanifest` · 신규 `scripts/v145_check.py` · 이 문서. **세이브 형식**: `S.goldGiftDone`(0/1) · `S.goldGiftPlayer`(대기 카드 또는 null) · `S.mpBoost { armed }` 추가 — 옛 세이브는 normalize 가 빈 값으로 채우고 진행은 그대로다.
> ⑧ **라이브 반영 — 2026-12-11** · 커밋 **`0a2d7f8`** · Pages **built**(`pages/builds` commit 일치)
>   · `https://hojin8811-dev.github.io/Dot-soccer/?v=145&b=168` · `sw.js CACHE='dot-soccer-v145-20261211-1'` · **라이브 index.html·js/game.js·js/iap.js·js/v107.js·css/v145.css md5 = 로컬 일치**(`512f95767064` / `d5fb77e17b76` / `c0bb50bcd1eb` / `7c9355a580ff` / `aa149bcd41e7`)
>   · **라이브 `DS_LIVE=1 scripts/v145_check.py` 69/69 PASS** — 섹션별 실행(ver 7/7 · ad 8/8 · ladder 14/14 · gift 17/17 · boost 13/13 · nego 11/11 · i18n 5/5, 각 [Z] 오류 점검 포함) · 콘솔/페이지 오류 0 · 라이브 캡처 `work/v145/shots/*-live.png`
>   · 푸시 경로: 이 저장소는 partial clone(blob:none)이라 `git commit` 이 프로미서 blob fetch(HTTP 413)로 막혀 **`scripts/push_via_api.py`**(GitHub Git API — blob→tree→commit→ref)로 올렸다. 커밋 `0a2d7f8`.
>
> **[v144]** 기준 **v144 (`?v=144&b=167`)** — **로비 붕괴(킥오프 소실) 수정 · 창단 드래프트 푸터 겹침 · 경기 결과서 2단 잘림 · 스테일 토스트 · 배속 유지 + 30일 감독 패스 통합(3,900원 · 30일 기간제) · 무과금 스킵권(광고 3회 = 9경기) + 금화·프레스티지 경제 조정** (2026-12-11)
> 호진 님 지시서(v144) + steering 3건(스킵권 일일 3회 상한 · `30일 감독 패스` 하나로 통합 · 금화/광고/프레스티지 하향). **검증은 844×390 실제 버튼 클릭**(`scripts/v144_check.py` **69/69 PASS** · 콘솔 오류 0)으로만 했다.
> ① **로비 붕괴 — 치명 (`js/game.js` renderHome·lobbyhome·scrollto · `css/v144.css`)** — 원인: v129 의 `#screen-home.on { display:flex; height:100% }` + `.lobby { flex:1 1 auto; min-height:0 }` 조합에서 **[구단 정보]를 펼치면**(시트 높이 1,336px) 로비가 flex 축소로 **height 0** 이 됐다 → 히어로 140px 로 짜부라지고 킥오프 줄·스카우팅 텍스트가 겹쳤다. 이제 `#screen-home.lm-open` 클래스를 renderHome·토글·스크롤 칩이 함께 달고, **펼친 동안에는 `height:auto; min-height:100%`** + 로비는 `flex:0 0 auto; height:calc(100dvh-113px)`(has-brief 152px) 로 제 높이를 지킨다. 실측 — 접힘 259px · 펼침 277px · 통합 일정→홈 복귀 277px · 킥오프 y=280(화면 안) · 스카우팅↔킥오프 겹침 **0**.
> ② **창단 드래프트 푸터 (`css/v144.css`)** — 카드 5장 공개 뒤 안내문이 184px 칸에서 두 줄로 넘어가 버튼 줄과 같은 높이(322~349px)에서 겹쳤다. 가로·낮은 화면(≤430px)에서 **안내문을 한 줄 전체(flex 1 1 100%)로 올리고 버튼을 그 아래**에 둔다. 실측 안내문 322~334 · 버튼 339~366 → **겹침 0**.
> ③ **경기 결과서 잘림 (`css/v144.css`)** — 2단(`column-count:2`)에서 `태그(.band)` 가 단 경계에 홀로 남아 **제목만 잘린 채** 좌측 열 끝에 붙었다(실측 왼쪽 열 마지막 = `band`). 이제 결과서 `.sheet-body > .band { break-after: avoid }` + 카드 `break-inside: avoid` 로 태그와 내용 카드가 갈라지지 않는다. 실측 왼쪽 열 마지막 = `card rmap` · 오른쪽 열 첫 카드 = 득점 표 · 수석코치 총평 카드 좌우 넘침 **0**.
> ④ **스테일 토스트 (`js/game.js` toastClear)** — 경기 중 "교체 완료" 토스트가 경기 종료·결과서 위로 따라 올라왔다. 화면 전환(`setTab`) · 경기 종료(`finishMatch`) · 경기 오버레이 정리(`closeMatchOverlays`)에서 **토스트를 즉시 걷는다**(타이머 해제 + `.on` 제거 + 글자 비움). 실측 경기 종료 뒤 토스트 on **false**.
> ⑤ **배속 유지 (`js/game.js` paintSpeeds·matchSpeedSel)** — 버튼 다섯 개가 화면을 새로 그릴 때 ×1 켜진 채로 만들어지던 것을, **엔진 `M.speed` 를 읽어 버튼 표시를 다시 칠하는 `paintSpeeds()`** 로 묶었다. 배속 클릭·컷인 토글·시점/뷰·음소거·일시정지·하프타임·**후반 시작** 직후에 호출. 실측 ×2 → 컷인 → 뷰 전환 → 하프타임 → 후반 시작 내내 `speed 2` · 버튼 `×2` 유지. 새 경기는 종전대로 ×1.
> ⑥ **30일 감독 패스 통합 (`js/iap.js`)** — 영구 패스 2종(감독 편의 패스 · 광고 제거 패스)과 v143 의 고속 배속 단품(1,900)을 **상점 노출에서 빼고**, **`pass_30d` 30일 감독 패스 3,900원 · 30일 기간제 · 자동 갱신 없음** 하나로 통합. 혜택 4가지 = **무제한 빠른 진행(리그·FA컵 포함 전 경기) · ×4 배속 · 전면 광고 제거 · 전술 프리셋 3칸**. 구매 시 `owns.pass_30d.until = now + 30일` 을 남기고 `owns()` 가 만료를 판정 → **만료되면 자동 잠금(×4 🔒 · 프리셋 1칸 · 광고 복귀) 후 재구매 가능**. 상점 카드·결제 확인 시트에 `30일 기간제 · 자동 갱신 없음` · `D-N` · 만료 예정일을 적는다. 예전 세이브가 이미 산 `pass_coach`·`pass_noads`·`pass_speed` 는 hidden 상품으로 남겨 **영구 그대로 인정**(실측 — pass_coach 세이브에서 무제한 스킵·×4 유지).
> ⑦ **무과금 스킵권 (`js/iap.js` REWARD_DEFS.skip · `js/game.js` skipSheet·quickSim)** — `pass_coach` 보유자의 '전력 6 이상' 제한을 없앤 대신, 무과금은 **친선·S매치·챌린지·타워·명전·고별전 + 전력 6 이상 앞선 리그**에서 [⏭ 빠른 진행] 버튼이 뜨고 **스킵권 1장**을 쓴다. 스킵권이 없으면 시트에서 **📺 광고 1회 = 스킵권 3장**(하루 3회 상한 = 최대 9경기 · 자정 초기화), 3회를 다 쓰면 **"오늘 스킵권 광고를 모두 사용했습니다 (내일 0시 초기화) · 30일 감독 패스로 무제한"** + 패스 구매 시트로 잇는다. 스킵권은 세이브(`S.skip.n`)에 남아 새로고침·구단 전환에도 유지. 실측 — 광고 1회 → 3장 · 1장 사용 → 2장 · 3회(9장) 뒤 상한 문구.
> ⑧ **오타·UI 묶음** — 유소년 오디션 카드의 `p.foot + '발'`(→ `오른발발`·`양발발`) 수정(실측 3장 모두 `오른발`/`양발`). ×3 표기·고속 배속 패스 문구를 백과·가이드·툴바에서 **×1 / ×2 / ×4** 로 통일.
> ⑨ **경제 조정 (호진 님 최종 확정)** — ㉠ **금화 충전 4종 지급량 절반**: 1,200원 10,000→**5,000** · 3,300원 35,000→**17,500** · 5,500원 70,000→**35,000** · 9,900원 150,000→**75,000**(가격 그대로). ㉡ **보상형 광고 금화 1회 600**(하루 3회 = 최대 1,800) — ⚠️ **직전 코드값은 500**(v133 에서 1,000→500)이었으므로 지시값 600 을 그대로 적용하면 **+100 인상**이 된다(의도가 '하향'이면 `js/iap.js` `REWARD_DEFS.gold.amount` 한 줄만 500 으로 되돌리면 된다). ㉢ **구장 프레스티지 8단 30% 삭감**(`js/v107.js` PRESTIGE): 5,600 · 9,800 · 15,400 · 23,800 · 34,300 · 47,600 · 65,100 · 92,400 = **합계 294,000**(백과 `총 294,000` 동기화).
> ⑩ **검증 `scripts/v144_check.py` — 69/69 PASS** (ver 6 · draft 4 · lobby 6 · youth 3 · speed 5 · report 4 · skip 10 · pass 16 · prestige 5 · compat 3 · money 6) · 844×390 실클릭 · 콘솔/페이지 오류 0 · 캡처 `work/v144/shots/` — `v144-draft-5open` · `v144-lobby-open` · `v144-lobby-schedule` · `v144-lobby-back` · `v144-youth-audition(-names)` · `v144-speed-x2` · `v144-speed-2nd-half` · `v144-speed-lock` · `v144-speed-x4-unlocked` · `v144-report-top/coach/bottom` · `v144-skip-sheet-empty` · `v144-skip-after-ad` · `v144-skip-used` · `v144-skip-9tickets` · `v144-skip-limit` · `v144-shop-pass(-confirm/-active)` · `v144-pass-expired` · `v144-club-office-prestige` · `v144-book-club-prestige` · `v144-shop-gold` · `v144-ad-sheet` · `v144-shop-pass-en` · `v144-skip-sheet-en`.
> ⑫ **라이브 반영 — 2026-12-11** · 커밋 **`1933979`** · Pages **built**(`pages/builds` commit 일치)
>   · `https://hojin8811-dev.github.io/Dot-soccer/?v=144&b=167` · `sw.js CACHE='dot-soccer-v144-20261211-1'` · **라이브 index.html·js/game.js·js/iap.js·css/v144.css md5 = 로컬 일치**(`4a5bfa02`/`debe3168`/`d99414bd`/`9f6169c2`)
>   · **라이브 `DS_LIVE=1 scripts/v144_check.py` 69/69 PASS** · 콘솔/페이지 오류 0 · 라이브 캡처 `work/v144/shots/*-live.png` 26장
>   · 푸시 경로: 이 저장소는 partial clone(blob:none)이라 `git commit` 이 프로미서 blob fetch(HTTP 413)로 막혀 **`scripts/push_via_api.py`**(GitHub Git API — blob→tree→commit→ref)로 올렸다. 커밋 `1933979`.
> ⑪ **바뀐 파일** — `js/iap.js`(PASSES 통합·owns 만료 판정·pass 혜택 4종·REWARD_DEFS.skip·GOLD_PACKS 절반·광고 금화 600·상점/확인 시트 문구) · `js/game.js`(skipSheet·skipState/skipAdd/skipSpend·quickSimKindOK·paintSpeeds·toastClear·renderMatchLive 버튼·로비 lm-open·오디션 주발·백과/가이드 문구) · `js/v107.js`(PRESTIGE 30% 삭감) · 신규 `css/v144.css` · 신규 `js/i18n/v144-*.js` 6(패스·스킵권·광고 600 라벨) · 신규 `scripts/v144_check.py`(69/69) · `scripts/v144_i18n.py`(6개 언어 실측) · `index.html`(`?v=144&b=167` · css 1 · 사전 6) · `sw.js`(`dot-soccer-v144-20261211-1` · 프리캐시) · `manifest.webmanifest` · 이 문서. **세이브 형식**: `S.skip { n }` 추가(없으면 0 으로 생성) — 기존 세이브는 그대로 열린다.
>
> **[v143]** 기준 **v143 (`?v=143&b=165`)** — **경기장 움직임 개선(중계 전체뷰·GK 골문·수비 폭·윙백·박스 침투·오프더볼 템포) + 전술판 GK/AM 정중앙 + 유소년 전환 확률 + 컷인 OFF 전면 적용 + 태블릿 세로 회전 안내** (2026-12-10)
> 호진 님 지시: 체리 v142c 실기 리포트(경기장/포메이션 움직임 5건 · 교체·컷인·PvP 3건 · 전술판 배지 · 유소년 확률) + steering 2건(컷인 OFF 전체 적용 · 태블릿 세로 회전 안내·경기 자동 일시정지). **검증은 콘솔 내부 호출이 아니라 844×390 에서 실제 버튼 클릭으로만** 진행.
> ① **중계 `전체` 뷰 잘림 (`js/match.js` fullFit·calcFullFit·panelOverlapPx·camClampToView)** — 원인: 전체뷰가 줌 1.0 고정이라 평면 사진이 캔버스를 꽉 채워 **양쪽 골대 그물이 가장자리 2px**까지 붙었고 사선 다이아몬드는 세로로 잘렸다. 이제 resize·setView·setIso 마다 피치(사선=다이아몬드, 평면=골대 포함 사진 폭)의 화면 바운딩을 재서 **여백 9px + 오른쪽 패널 겹침 폭**을 뺀 가시 영역에 맞는 줌(≤1)과 중심 오프셋을 계산한다. 실측 844×390 — 사선 zoom 0.961·최소여백 8.9px · 평면 0.972·12.2px, 중계뷰 복귀 시 2.071 원복.
> ② **GK 골문 이탈 (`separate()`·`gkTarget`)** — 원인: 겹침 해소가 GK도 필드 선수와 반씩 밀어내 골문 밖으로 밀렸다. 이제 GK가 낀 쌍은 **GK를 고정하고 상대만** 밀며, 매 pass 끝에 GK를 골문 폭(V84.halfW 7.6+1) 안 좌우·골라인 0.8~7.2유닛으로 되돌린다(스위퍼 돌출 예외). gkTarget 좌우 상한도 40~60 → 골문 폭으로. 실측 90분 **8유닛 초과 프레임 0~2%**(예전 체리 리포트 34~52%).
> ③ **수비 블록 폭·볼사이드 (`V143`·`v143DefShape`·`anchorOf`)** — 백4 좌우 폭 압축(dfWidthK 0.66)과 공 쪽 횡이동(0.30·최대 8유닛)을 **목표(tx)와 앵커(스프링 복원 자리) 양쪽**에 적용(v82 스프링이 풀백을 터치라인으로 끌어당기던 것). 실측 4백 정착 폭 **45~49유닛(31~33m)**(예전 76~87유닛 = 52~59m).
> ④ **윙백 전진·CF/ST 순서** — 5-3-2·5-3-2D·4-1-4-1W 의 LWB/RWB 가 `m.width ≥ 64` 조건에 걸려 3~5m만 올라가던 것을 풀고, 전개·측면·마무리 단계에 터치라인을 타고 attackGoal-12.5~21유닛까지 전진. ST/CF 는 `v143TargetPass` 가 CF를 ST보다 2.6유닛 아래로 잡아 **역전 프레임 0~1%**(예전 리포트 "CF가 ST보다 앞").
> ⑤ **박스 침투·오프더볼 템포** — 파이널 서드(진행도 0.46+)에서 최전방→AM→CM 순 3명에게 박스 슬롯(니어/센터/파포스트, 10.4·13.6·12유닛)을 주고 **6초 유지**(공이 잠깐 측면으로 나가도 박스를 비우지 않게) · v82 앵커 스프링 면제 · 침투 속도 ×1.18. 실측 정착 프레임 박스 인원 **평균 0.8~2.4명·정점 4~6명**(예전 0~0.7명). 공에서 30유닛 넘게 먼·제자리 선수는 걷기/조깅(×0.74·×0.80)으로 숨 고르기.
> ⑥ **전술판 GK·AM 정중앙 (`js/game.js` sqTokenBoxes/sqAlignRows + `css/v143.css`)** — 원인: `sqTokenBoxes` 가 1명짜리 중앙 포지션도 세로(y)로 밀고 `sqAlignRows` 가 `items.length < 2` 를 건너뛰었다. 이제 줄에 혼자이고 세로가 보드 중앙(±5.8%)인 토큰은 **pinY**(y 고정, 겹침은 좌우 x로만). PK/FK/CK 3배지는 8px·5.5px·간격 0으로 조여 토큰 오른쪽 위 안에 들어간다. 4-4-2·4-4-2W·4-2-3-1W·5-3-2W 실측 GK 편차 ≤2px·겹침 0·테두리 밖 0.
> ⑦ **유소년 전환 확률 (`js/game.js` youthPanelHTML)** — `포지션 목표` 아래에 `목표 포지션 달성` / `전환 확률 0% (적성 7 이상 필요 · 1회 +2~3)` / `전환 확률 60%` + `코칭 효과: EXP 100% · 주 능력치 70% · 세트피스 상한 35%` 한 줄. doYouthCoach 판정(적성 7 이상·chance 0.6)과 같은 값. 7개 언어.
> ⑧ **교체·컷인·PvP** — 벤치 GK를 필드에(또는 반대) 넣으면 진행은 되고 **경고 토스트**(마이팀 `swapSlot` · 경기 중 `subconfirm` 둘 다). 카드/교체 컷인이 **슛·골 직전(cutinCritical)** 이면 시뮬을 세우지 않고 연출만. `컷인 OFF` 면 전술 카드·교체 컷인도 띄우지 않고 즉시 적용(정지 0). PvP 상단 상대 표기는 **킥오프 순간 값(MATCH_FACE)으로 고정**.
> ⑨ **태블릿 세로 (`checkRotate`·`M.rotPause`)** — `width ≤ 900` 조건을 없애 **height > width 인 모든 세로 화면**(390×844·1024×1366)에서 회전 안내. 안내가 뜨면 경기 **자동 일시정지**, 가로 복귀 시(자동으로 세운 것만) 재개. 실측 두 크기 모두 시계 0.5 → 0.5 정지·복귀 뒤 재개.
> ⑩ **검증 `scripts/v143_check.py` 40/40 PASS** (ver 5 · full 5 · squad 10 · youth 4 · gkwarn 3 · cutin 3 · rot 6 · sim 5 · err 1) · 844×390 실클릭 · 캡처 `downloads/v143/` — `v143-full-{iso,flat}-844x390` · `v143-squad-{4-4-2,4-4-2W,4-2-3-1W,5-3-2W}-844x390` · `v143-squad-kicks3-844x390` · `v143-youth-chance(-other)-844x390` · `v143-gkwarn-844x390` · `v143-cutin-off-844x390` · `v143-rotate-{390x844,1024x1366}` · `v143-rotate-back-844x390` · `v143-sim-end-844x390`. 회귀 `v142c_check.py` 31/31 · `v142b_check.py` 32/32 · `v142_check.py` 55/55.
> ⑪ **바뀐 파일** — `js/match.js`(fullFit·calcFullFit·panelOverlapPx·camClampToView·updateCamera·resetCamera·resize·setView·setIso / separate·gkTarget / V143·v143DefShape·v143TempoK·v143TargetPass·v143Collect·M.v143 / anchorOf / attackTarget 윙백 / defendTarget / playCutin·subCutin·cutinCritical / M.rotPause) · `js/game.js`(sqTokenBoxes pinY·placePitchPlayers·swapSlot GK경고·subconfirm GK경고·youthPanelHTML 확률 줄·checkRotate 전 세로·MATCH_FACE) · 신규 `css/v143.css` · 신규 `js/i18n/v143-*.js` 6 · `index.html`(`?v=143&b=165`·css 1·사전 6) · `sw.js`(`dot-soccer-v143-20261210-1`) · `manifest.webmanifest` · 신규 `scripts/v143_{check,i18n,look,dbg,dbg2,dbg3}.py` · `scripts/v142{,b,c}_check.py`(기대값). **세이브 형식·재정·밸런스 변화 없음**(그리기·이동 목표·문구·일시정지).

> **[v142c]** 기준 **v142c (`?v=142&b=164`)** — **QA 전수조사 결함 8건 + 6개 외국어 로마자 폴백 전수 해결** (2026-12-10)
> 배경: v142b 라이브 전수 QA(`tmp142b_qa/REPORT.md` · 실제 클릭 300여 회)에서 나온 **설명 불일치 3건 · UI·기능 결함 5건**과, 6개 외국어 화면의 **로마자 한국어 폴백**(`Sijeun 1 · Part 2 · 1Wi`, `Sebu Pojisyeon`, `Ko Yoo 3`, `Koo Jang Peureseutiji` …)을 한 번에 정리.
> ① **설명 불일치 3건** — ⓐ 백과 「비서 보유 누적 보너스」의 `전지 11명 +22%` → **`secPremiumCount()`·`SEC_OWN_PER` 로 계산한 `전지 13명 +26%`**(스페셜 비서 수가 늘어도 자동) ⓑ 백과 「S매치」 `전력 60~88` → **`전력 68~96`**(아레나 카드 표기 `SM_THEMES`+`AI_EFF_BONUS 8` 과 일치) ⓒ 유소년 카드·명부 배지 `×1.4` → **`×1.38`**(`YOUTH_EXP_MULT.toFixed(2)`).
> ② **UI·기능 결함 5건** — ⓐ **`?admin=1` 새 설치**: `ensureAdmin()` 이 `ADMIN_URL` 을 직접 읽어, 창단이 새 세이브를 만들어도 `admin.on()`·🛒 상점 칩·`IAP.visible()` 이 계속 ON. (예전엔 body.admin-on 클래스만 남았다) ⓑ **경기 「나가기」**: `window.confirm()` → **앱 안 확인 시트 `#m-exit`**(`계속하기`/`나가기`, 경기 일시정지 후 복귀, 하프타임 패널이 다시 그려도 지워지지 않게 별도 요소) ⓒ **감독실 「주력 포메이션」**: 적용 중이면 `disabled` + **`✓ 주력 포메이션 · 적용 중`** + 흐림(opacity .62) + 이유 한 줄, MP 부족 교환 버튼엔 **`MP 부족`** 꼬리표·툴팁 ⓓ **토스트 위치**를 상단 바(54px) 아래로(`css/v142c.css`) 내려 금화·팬·우편함 칩을 가리지 않게, **💸 주급 % 칩**은 `title` + 누르면 **주급 비율 안내 시트**(수입 추정·주급 총액·70%/100% 규칙) ⓔ **로고 5연타 문구**: 관리자 모드 ON 에서 3번째부터 `일반 모드까지 N번`.
> ③ **6개 외국어(en·ja·zh-TW·vi·es·pt) 로마자 폴백 전수 해결** — ⓐ 사전 수집 3겹: `scripts/v142c_miss.py`(화면 순회 · `romanizeText` 훅으로 폴백 문장만 수집, 그룹별 실행) · `scripts/v142c_static.py`(data.js·game.js·match.js 등 문자열 리터럴 5,012건을 페이지 안에서 translate 해 미번역 추출) · `scripts/v142c_i18n_check.py`(6개 언어 실측 순회) ⓑ 번역: `scripts/v142c_i18n.py` 가 `clients5.google.com` 기계번역 + 사람이 다듬은 `MANUAL` 표 → **`js/i18n/v142c-{en,ja,zhtw,vi,es,pt}.js`(각 5,089키 + 숫자·조합 패턴 22)**. ⓒ 엔진 보강 2건 — **자리표시자뿐인 패턴 가드 완화**(`^(\d+)위$ → {0}` 처럼 정규식에 낱말이 남은 패턴은 살린다 · 그동안 `1위`·`3명` 이 로마자로 떨어졌다), **붙여 쓴 가운뎃점 분해**(`타겟맨·폴스 나인·메짤라` 같은 조합 목록). ⓓ CSS 에 박혀 있던 `content:'승점 '`(::before)도 언어별로(`v123.css` 잔재).
> ④ **검증** — `scripts/v142c_check.py` **31/31 PASS**(ver 5 · book 4 · youth 2 · admin 2 · exit 6 · mgr 5 · toast 5 · tap 2) · **6개 언어 실측 로마자 폴백 0(이름 제외) · 한글 잔여 0 · 콘솔 오류 0**(`v142c_i18n_check.py`, 홈·마이팀 4탭·클럽 6건물·이적 3건물·S매치 3건물·우편/공지·가이드·백과 6탭·비서실·상점 5탭) · 회귀 **`v142_check.py` 55/55**(스크립트 19개·캐시 이름 기대값만 갱신) · **`v142b_check.py` 32/32**(캐시 이름만).
> ⑤ **라이브 반영 — 2026-12-10** · 커밋 **`e1fd057`** · Pages **built**
>   · `https://hojin8811-dev.github.io/Dot-soccer/?v=142&b=164` · `sw.js CACHE='dot-soccer-v142c-20261210-1'` · 라이브 index.html md5 = 로컬 일치(`54ef76fa`)
>   · **라이브 `DS_LIVE=1 scripts/v142c_check.py` 31/31 PASS** · **라이브 6개 언어 로마자 폴백 0(이름 제외)·한글 잔여 0·오류 0** (`DS_LIVE=1 scripts/v142c_i18n_check.py en·ja·zh-TW·vi·es·pt`) · **`DS_LIVE=1 scripts/v142_check.py` 55/55** · **`DS_LIVE=1 scripts/v142b_check.py` 32/32**
>   · 캡처 `downloads/v142c/` — 홈 6개 언어 `v142c-home-{en,ja,zh-TW,vi,es,pt}-844x390(-live)` · `v142c-book-club-844x390(-live)` · `v142c-youth-844x390(-live)` · `v142c-mgr-form-scrolled-844x390` · `v142c-match-exit-sheet-844x390(-live)` · `v142c-wage-sheet-844x390(-live)` · `v142c-toast-844x390(-live)` · `v142c-admin1-fresh-844x390(-live)` · `v142c-admin-tap-844x390(-live)` · `v142c-squad-en-844x390` · `v142c-book-grow-en-844x390` · `v142c-office-en-844x390`
>   · 로드 실측(LTE 아님 로컬 회선·844×390) — DCL **761ms** · load **933ms** · i18n 6개 전송 **889KB**(gzip)
> ⑤ **바뀐 파일** — `js/game.js`(어드민·경기 나가기 시트·감독실 버튼·주급 안내 시트·백과 2건·유소년 표기·소리 칩 title) · `js/i18n.js`(패턴 가드·가운뎃점 분해) · `js/i18n-dict.js`(en `1위` → `#{0}`) · 신규 **`js/i18n/v142c-*.js` 6** · 신규 **`css/v142c.css`** · `index.html`(`?v=142&b=164` · 사전 6 · css 1) · `sw.js`(`dot-soccer-v142c-20261210-1`) · 신규 `scripts/v142c_{miss,static,i18n,absorb,i18n_check,check,shots,push}.py` · `scripts/v142{,_b}_check.py`(기대값). **세이브 형식·경기 판정·밸런스 변화 없음**(문구·노출·표기만).
> **[v142b]** 기준 **v142b (`?v=142&b=163`)** — **유저용 문구 · 관리자용 문구 전수 분리** (2026-12-10)
> 호진 님: 삼국지 유저 화면에 `"총 60화 · 유비전 1~15화 → 유장전 · 5화씩 순차 업데이트"` 같은 내부 계획 문구가 노출된 것을 보고 **"이런거 너도 해" · "유저용 문구와 관리자용 따로"**.
> ① **전수 조사 3겹** — ⓐ 정적: `scripts/v142b_scan.py` 가 `index.html`·`js/**/*.js` 의 **문자열 리터럴 546건**을 뽑아 버전코드·테스트·목업·내부어휘·계획·패치노트 6종 토큰으로 거름 ⓑ 런타임: `scripts/v142b_audit.py` 844×390 으로 홈·마이팀·클럽·S매치·경기 + **백과 6탭**·비서실·우편/공지·선수 상세·감독·명전·은퇴·광고 시트 + **관리자 상점 5탭** textContent 덤프 ⓒ 건물: `scripts/v142b_crawl.py` 로 **12개 건물 시트**(구단 6·이적 3·S매치 3) 전수 덤프.
> ② **유저용으로 바꾼 것 (요지)** — 문서 제목·메타 7개 언어(`js/i18n.js` TITLES `'꼬마일레븐 FC v141 — 신규 여성 비서 2종(…) · 8대 장면 일러스트(…) · 7개 언어'` → **`'꼬마일레븐 FC — 축구 구단 경영 RPG'`**, `index.html` `<title>`·description 의 `DS.Mail 구조`·`zh-TW 번역 버그 수정` 삭제, `manifest` description 의 `v141b — …` 삭제) · 공지 3건 제목의 `(v142)`·`v141e`·`v141` 삭제 + 본문 `모달 문구`→`감독을 고르는 창의 안내`, `배경 사진·사진 그물`→`골문·골망` · **백과사전** `(v134)`·`(v133)`·`v128 —`·`v131`·`v53`·`v106`·`v141` 전부 삭제, `옛 6버튼 콤보는 v106에서 5개 코스로 정리`→`5개 코스 중에서 고릅니다`, `기존 18종을 올렸고`→`24종입니다`, `(예전 9초 삭제)`·`판정식 구조는 그대로` 삭제, `세이브 원본`→`다음 경기에는 원래 능력치로`, `경기 페이로드`→`경기 능력치`, `서버 URL을 넣으면 … 오프라인 상대`→`온라인 서버가 연결되면 … 지금은 연습 상대` · 비서실 `스페셜 13명은 준비 중`→`스페셜 13명` · 상점 `Play 광고 브리지…(AndroidAds.setAdsRemoved)`→`게임을 다시 열어도 광고가 나오지 않습니다`, `가짜 점수가 아니라`→`실제 경기 엔진으로`, `예전에 금화로 산 스킨`→`이미 보유한 스킨` · 광고 시트(일반) `테스트 기간에는 5초 테스트 광고…`→`광고를 끝까지 보면 보상이 들어옵니다` · 광장 `오프라인 목`→`연습 모드`, `Cloudflare Worker 서버… / 모두 로컬`→`지금은 연습 상대와 겨룹니다` · WIP 안내 `테스트 기간 개편 / 세이브 정리 안내`→`업데이트 안내 / 구단을 새로 시작합니다` · 토스트 `시설 키우기는 v53에서 정리`→`시설은 기본으로 갖춰져 있습니다`, `기본 스폰서는 v106에서 정리`→`기본 스폰서는 없습니다` · 세이브 로그 `v46/v39/v102 …`→버전 없이 · `세이브가 손상되었습니다`→`저장된 구단을 불러오지 못했습니다` · `경기 엔진에 시너지`→`팀컬러 시너지` · 백과의 **코드 상수·상태 변수** 제거 — `선발 평균 30 미만이면 킥오프 잠김 (COND_GATE = 30)`→`킥오프가 잠깁니다 — 휴식·드링크로 30 이상을 채우면 열립니다`, `S.condition = 선발 11명 평균`→`팀 컨디션 = 선발 11명 평균`, `공격·수비(atk·def)`→`공격·수비 능력치`, `온타깃 확률이 atk·결정력(fin)을`→`결정력 능력치를`.
> ③ **관리자용으로 유지 (관리자 모드에서만 보이거나, 실제 상태를 정확히 알리는 문구)** — `🔧 관리자` 칩·`관리자 모드 ON/OFF`·`adminskip` 툴팁 · 상점 게이트 `테스트 기간 · 관리자 전용`(`IAP_PUBLIC=false` 인 동안 상점은 관리자만 열린다) · 결제 확인창 `테스트 결제 · 실제로 청구되지 않습니다`/`(테스트 결제)`/`테스트 결제 모드 — 복원할 스토어 구매가 없습니다`(`Bridge.kind()==='test'` 일 때만 — 스토어 연결 시 `실제 결제가 진행됩니다`로 바뀐다) · 테스트 광고 모달 `AD · 테스트 광고 — 실제 광고가 아닙니다`(광고 브리지가 없을 때만 뜨는 모달) · 서버 URL 시트(**관리자 전용으로 숨김**, 시트 제목 `… (관리자)`) · `?admin=1` · QA 훅/콘솔(`match.js` QA 퇴장·리허설·프리킥, `console.warn '[v99] 데드락 탈출'`).
> ④ **7개 언어** — `scripts/v142_i18n.py` 표의 공지 5문장을 새 문구로 갈아 **v142 사전 6개 재생성**(55키 유지, 옛 키 삭제) + **신규 `scripts/v142b_i18n.py` → `js/i18n/v142b-{en,ja,zhtw,vi,es,pt}.js`**(비서실 요약·상점 스페셜 비서 안내·` · 신규 2명 ` 3키) — `index.html` 에 사전 6개 추가, `sw.js` 프리캐시에도 6개 추가. 실측 en `📬 Mailbox and notices are open` · zh-TW `📬 信箱與公告已開放`, 바뀐 4문장 6개 언어 한글 잔여 0.
> ⑤ **검수 `scripts/v142b_check.py` — 로컬 32/32 PASS** (ver 5 · 제목 1 · 공지 4 · 백과 2 · 비서실 3 · 광고 3 · 광장 5 · 상점 3 · i18n 3 · wip 2 · 오류 1). 핵심 실측 — 문서 제목 7개 언어 버전 0 · 공지 제목 4건 버전 0 · 백과 6탭 버전코드 0·`예전/페이로드/판정식/서버 URL` 0 · 비서실 `준비 중` 0 · 일반 유저 광고 시트 `테스트` 0(관리자만 유지) · 광장 `목/로컬/Cloudflare` 0·`[서버 주소]` 관리자에게만 · 상점 `AndroidAds/브리지` 0·`테스트 기간 · 관리자 전용` 유지 · 콘솔 오류 0.
>   · **회귀** — `scripts/v142_check.py` **55/55 PASS**(스크립트 13개·`dot-soccer-v142b-20261210-1` 기대값만 갱신) · `v141e_check.py` 50/51(유일한 FAIL 은 `?v=141&b=161` 버전 문자열) · `v141b_check.py` 28/28.
>   · 캡처 `downloads/v142b/` — `v142b-notice-{844x390,en,zhtw}` · `v142b-mail-844x390` · `v142b-book-club-844x390` · `v142b-secretary-844x390` · `v142b-plaza-{user,admin}-844x390` · `v142b-shop-sec-admin-844x390` · `v142b-admin-header-844x390`.
> ⑨ **바뀐 파일** — `js/game.js`(백과·비서실·광장·광고 시트·WIP·토스트·로그) · `js/v142.js`(공지 3건) · `js/iap.js`(패스 혜택·상점 안내·스킨 안내) · `js/i18n.js`(TITLES 7개 언어) · `index.html`(`?v=142&b=163`·사전 6개 추가) · `js/i18n/v142-*.js` 6(재생성) · 신규 `js/i18n/v142b-*.js` 6 · `manifest.webmanifest` · `sw.js`(`dot-soccer-v142b-20261210-1`) · 신규 `scripts/v142b_{scan,audit,crawl,check,i18n,push}.py` · `scripts/v142_check.py`(기대값) · 이 문서. **세이브 형식·경기 판정·밸런스 변화 없음(문구·노출 조건만).**
> ⑦ **라이브 반영 — 2026-12-10** · 커밋 **`d64ce23`**(본체) + **`92f5b67`**(백과 상수·변수 문구) · Pages **built**
>   · `https://hojin8811-dev.github.io/Dot-soccer/?v=142&b=163` · `sw.js CACHE='dot-soccer-v142b-20261210-1'` · 라이브 index.html md5 = 로컬 일치(`738f4e39`) · 라이브 `js/game.js` md5 = 로컬 일치(`3b11173a`)
>   · **라이브 `DS_LIVE=1 scripts/v142b_check.py` 32/32 PASS** · **`DS_LIVE=1 scripts/v142_check.py` 55/55 PASS** · 콘솔/페이지 오류 0
>   · 캡처 `downloads/v142b/` — `v142b-notice-{844x390,en,zhtw}-live` · `v142b-mail-844x390-live` · `v142b-book-club-844x390-live` · `v142b-secretary-844x390-live` · `v142b-plaza-{user,admin}-844x390-live` · `v142b-shop-sec-admin-844x390-live` · `v142b-admin-header-844x390-live`
>
> **[v142]** 기준 **v142 (`?v=142&b=162`)** — **📬 우편함 · 공지 탭 신설(상단 바 [우편함] + 빨간 배지 · 오픈 선물 우편 자동 도착 · 받기/모두 받기 · 수령 완료 중복 차단) · 마이팀 가로 전술판 '같은 줄 = 같은 x' 완벽 정렬 · zh-TW 사전 병합 오타 수정** (2026-12-10)
> 호진 님 요청: *"메일함을 새로 만들어서 주는건 어때?"* · *"공지탭도"* + (steering) *"4-2-2-2W 에서 같은 줄 DM 2명·AM 2명·ST/CF 의 가로(x) 위치가 어긋나 있다 — 모든 포메이션에서 같은 줄 x 편차 0px + 겹침 0 + 테두리 밖 0"*.
> ① **우편함 · 공지 (`js/v142.js` · `css/v142.css`)** — `#modal` 하나에 `[우편함 | 공지]` 2탭(sheet-head 안 탭). 새 파일 하나로 붙고 game.js 는 상단 바 칩 한 줄만 바뀐다(v135 와 같은 방식).
>   · **상단 바 [우편함] 칩** (`js/game.js` renderHeader) — 금화·팬과 [가이드] 사이, 봉투 SVG + `em>우편함` + 우상단 빨간 배지(`.tb-gb`). 740px 이하에서는 라벨을 접어 아이콘+배지로(넘침 0).
>   · **배지** = 받지 않은 우편 + 읽지 않은 우편 + 읽지 않은 공지. game.js 가 `DS.Mail.badge()` 를 읽어 그리고, v142.js 가 상단 바 MutationObserver 로 다시 칠한다.
>   · **우편함 탭** — `모두 받기` + 요약(`받지 않은 우편 N통`) + 리스트(아이콘·제목·이벤트/축하/안내 태그·보낸이·날짜·보상 배지·만료·개별 `받기`/`✓ 수령 완료`). 줄을 누르면 본문이 펼쳐진다.
>   · **공지 탭** — 4건(v142 우편함 신설 · 정식 오픈 금카드 · v141e 경기장/전술판 · v141 비서 2명·8대 장면), `더 보기/접기`, 읽으면 세이브에 기록되어 배지가 줄어든다.
>   · **오픈 선물 연동** — 창단을 마치면 `open-gift` 우편이 **자동 도착**(세이브에서 계산 — 별도 지급 없음). `받기`/`모두 받기` → **v135 선수 선택 시트**를 그대로 연다(고르고 영입 확정). `S.openLegend.got` 이면 `✓ 수령 완료` + 선수 이름만 보이고 `받기` 가 없어 **중복 지급 0**(직접 `DS.Mail.claim()` 도 false). 기간(2027-01-10) 뒤에는 `구단주 응원 팩 혜택 · 기간 제한 없음` 으로 문구가 바뀐다(기존 규칙 유지).
>   · **앞으로 보상 추가** — `DS.Mail.add({ id, title, from, lines, reward:{type:'money', n}, expire, tag, ic })` 한 줄이면 `S.mail.custom` 에 쌓여 우편으로 도착하고, 수령은 `S.mail.claimed` 에 남는다(새로고침 뒤에도 '수령 완료'). 읽음은 `S.mail.read`. 구단 초기화 시 함께 사라진다.
>   · **뒤로가기** — 모달을 `#modal` 로 열기 때문에 기존 popstate 규칙(`anyOverlayOpen → closeModal`)이 그대로 닫아 준다(실측).
> ② **마이팀 가로 전술판 줄 정렬 (`js/game.js` sqAlignRows·sqNudgeRows·placePitchPlayers·sqVisibleBox)** — 원인: v141d 는 `sqAlignRows` 를 **겹침 해소 앞**에서 돌려 x===ax 라 아무 일도 안 했고, 뒤이은 `sqTokenBoxes` 가 ALL/CAP/★ 배지 크기 차이만큼 같은 줄 선수를 따로 밀어 줄이 깨졌다. → ① `sqTokenBoxes` **뒤**에 줄 단위 재정렬(같은 깊이 앵커 x 차 ≤2px = 같은 줄 → x 하나로, 줄 전체가 판 안에 들어가는 공통 범위로 자름) ② 줄 안 겹침은 **세로(y)로만** 풀고 가운데 선 기준 위/아래 대칭 거리 유지(토큰 중심 기준) ③ 줄끼리 부딪히면 `sqNudgeRows` 가 **줄 전체를 ±12px** 만 옮겨 해결 ④ 그래도 남으면 배율 `qs 1→0.7` 을 한 단계씩 줄여 **'놓고 → DOM 으로 실제 겹침 재측정'** 반복 ⑤ `sqVisibleBox` 가 직접 자식만 재던 것을 `querySelectorAll('*')` 로 바꿔 자식 안에서 튀어나온 배지까지 포함.
>   · **검수 `scripts/v142_squad.py` — 6포메이션(4-2-2-2W·4-4-2W/D·4-3-3W·3-5-2W·4-2-3-1W) × 4해상도(844×390·740×360·915×412·1024×460) 전부 같은 줄 x 편차 0.0px · 겹침 0 · 테두리 밖 0 · 대칭오차 0.5px** (실측 예 4-4-2W: CB 97/97 · LWB·RWB 149/149 · DM 200/200 · AM 287/287).
>   · **남긴 설계** — ST·CF 는 v60 대형 설계상 깊이가 12/23(`POS_Y`)으로 **대각 배치**라 같은 줄이 아니다(같은 세로줄이면 한 덩어리로 보여서). 원하시면 같은 줄로 붙일 수 있다(대형 좌표 수정 = 경기 킥오프 위치에도 영향).
> ③ **zh-TW 사전 병합 오타 (`js/i18n/v138-zhtw.js` · `js/i18n/v141b-zhtw.js`)** — `I.merge('zhtw', …)` → **`'zh-TW'`**. 그동안 이 두 사전(성향 변경권·터치라인 5단계 등)이 번체 화면에서 로마자로 떨어졌다. 실측 `DS.I18N.t('전방압박')` = **前場壓迫** · `t('성향 변경권')` = **性格變更券**.
> ④ **7개 언어 (`js/i18n/v142-{en,ja,zhtw,vi,es,pt}.js` 55항목)** — 우편함·공지 라벨, 받기·모두 받기·수령 완료·만료·보낸이·태그, 오픈 선물 우편, 안내 2통, 공지 4건(제목·본문 10줄)을 손번역. 6개 언어 모두 우편함·공지 라벨 번역 + **한글 잔여 0**(실측).
> ⑤ **검수 `scripts/v142_check.py` — 로컬 55/55 PASS** (ver 5 · ui 10(844×390·740×360) · mail 10 · claim 10 · i18n 11 · ops 5 · reset 4). 핵심 실측 — 상단 바 넘침 0 · 칩이 바 안 · 배지 7 · 모달 가로 넘침 0 · 우편 3통 · 받기→v135 시트→영입(1군 18→19) · 수령 완료 · 중복 claim false · 모두 받기→시트 · popstate 닫기 · 공지 4건·펼치기·읽음 기록 7 · 운영 보상 1,200 금화 지급·새로고침 뒤 수령 완료 · zh-TW 병합 수정 · 오류 0.
>   · **회귀** — `scripts/v141e_check.py` **50/51**(유일한 FAIL 은 `?v=141&b=161` 기대값, v142 로 바뀐 것) · `scripts/v141b_check.py DS_ONLY=gift1,gift2` 6/6 · `DS_ONLY=squad` 9/9(같은 줄 정렬 오차 0).>   · 캡처 `downloads/v142/` — `v142-topbar-{844x390,740x360}` · `v142-mail-{844x390,740x360}` · `v142-mail-claimable` · `v142-mail-to-gift` · `v142-mail-after-claim` · `v142-mail-claimed` · `v142-notice-{844x390,740x360}` · `v142-notice-open` · `v142-mail-{en,zh-TW}` · `v142-mail-ops` · 전술판 `squad-*-{844x390,740x360}(-board)(-board2x)`.
> ⑥ **라이브 반영 — 2026-12-10** · 커밋 **`b485abf`** · Pages **built**
>   · `https://hojin8811-dev.github.io/Dot-soccer/?v=142&b=162` · `sw.js CACHE='dot-soccer-v142-20261210-1'` · 라이브 index.html md5 = 로 일치(`a960a144`)
>   · **라이브 `DS_LIVE=1 scripts/v142_check.py` 55/55 PASS** · **`DS_LIVE=1 scripts/v142_squad.py` 6포메이션×844×390·740×360 같은 줄 x편차 0.0px·겹침 0·테두리밖 0** · 콘솔/페이지 오류 0
>   · 로컬 캡처 `downloads/v142/` — `v142-topbar-*` · `v142-mail-{844x390,740x360}` · `v142-mail-claimable` · `v142-mail-to-gift` · `v142-mail-after-claim` · `v142-mail-claimed` · `v142-notice-{844x390,740x360}` · `v142-notice-open` · `v142-mail-{en,zh-TW}` · `v142-mail-ops` · `v142-home-*` · `v142-header-*` · `v142-chip-*` · 전술판 `squad-*-{844x390,740x360}(-board)(-board2x)`
>   · 라이브 캡처 `downloads/v142/` — `v142-home-{844x390,740x360}-live`(상단 바 우편함 칩·빨간 7) · `v142-header-*-live` · `v142-chip-*-live` · `v142-mail-*-live` · `v142-notice-*-live`

> ⑦ **바뀐 파일** — 신규 `js/v142.js` · `css/v142.css` · `scripts/v142_{check,squad,i18n,probe,push}.py` · `js/i18n/v142-*.js` 6 · `js/game.js`(renderHeader 칩 · sqAlignRows/sqNudgeRows/domOverlap/sqVisibleBox/placePitchPlayers) · `js/i18n/v138-zhtw.js`·`v141b-zhtw.js`(merge 키) · `index.html`(`?v=142&b=162`·CSS/JS/i18n 6) · `sw.js`(`CACHE='dot-soccer-v142-20261210-1'`·프리캐시) · `manifest.webmanifest` · 이 문서. **세이브 형식 추가는 S.mail(읽음·수령·custom)뿐이고 경기 판정·밸러스 변화 없음.**
>
> **[v141e]** 기준 **v141e (`?v=141&b=161`)** — **기본(평면) 뷰 투영을 배경 사진(`assets/stadium-pitch.png`) 실측에 정밀 정합 — 골키퍼가 사진 골문 앞에 선다 · 창단 첫 감독 모달 문구(구단주 → 초대 감독) · 오픈 선물은 닫아도 자동 지급 · 마이팀 가로 전술판 ALL/CAP/★ 배지·이름표가 흰 테두리 안** (2026-12-10)
> 호진 님 제보 3건: *"골키퍼위치는 아직도 이상한데?"*(v141d 라이브) · 창단 첫 감독 모달 문구 · 오픈 이벤트 선물을 닫기(×)로 닫으면 못 받음 + (steering) 4-2-2-2W 실기 캡처에서 ALL/CAP 배지·이름표가 전술판 흰 라인 밖.
> ① **기본 뷰 투영 (`js/match.js` — FLAT_P · flatImgX/flatImgY · flatToCanvas · flatPxPerUnit)**
>   · 원인: 배경 사진의 실제 사다리꼴과 예전 `PROJ`(farL 0.070 · nearY 0.910 · 0.52v+0.48v²)가 20~30px 어긋나, GK 가 사진 골대 밑동보다 25~30px 아래 잔디에 섰다(센터서클도 18px 아래).
>   · 실측(`scripts/v141e_photo.py`, 960×540 원본 px — RANSAC 직선 피팅 + 센터서클/스팟 검출): **먼 터치라인 y=174 · 가까운 터치라인 y=466 · 왼쪽 골라인 y=−0.7089x+283.0 · 오른쪽 골라인 y=0.7076x−395.18 · 센터서클 중심 (480, 262.5) · 센터라인 x=479.5 · 페널티 스팟 (133.5, 257)/(824.5, 257.5)**
>   · `y` 는 폭(v)만의 함수 **Y(v)=(A·v+174)/(C·v+1)** — 먼(174) · **골문 밑동 중앙(248)** · 가까운(466) 세 앵커를 지나는 유리식(A=−15.817 · C=−0.66055). 사진은 파노라마라 가운데(u=0.5)가 골라인보다 내려앉아 있어(센터서클 262.5 > 골문 248) **sag 항 16.7px × 4u(1−u) × 4v(1−v)** 를 더한다 — 골라인·터치라인에서는 0 이라 골대 정합이 깨지지 않고 센터서클·페널티 스팟이 함께 맞는다.
>   · `x` 는 두 골라인 사이를 u 로 선형 보간(골라인 자체가 사진의 사선 그대로) → 좌우 골대 100% 일치. 화면 px 은 **`imgCover()` 사각형**에 얹어 해상도·비율과 무관.
>   · 실측 오차(844×390 · 보드 641×334): 오른쪽 골문 중앙 **d=1.76px** · 왼쪽 **2.62px** · 킥오프 스팟 **1.5px** · 센터라인 **0.3px** · 터치라인 **0.1px** · 먼 코너 **0.03/0.06px**. GK 존(골라인 4유닛 앞)은 사진 골문 높이에서 **dy 1.1~1.4px**.
>   · `lanePadAt` 은 새 기울기(`flatPxPerUnit`)로 유닛당 px 을 재고 **LANE_BOT_EXTRA 0**(사진 라인에 정확히 맞아 보정 불필요) · `sepRates` 는 기본 뷰에서 새 투영의 두 축 배율 · 카메라 세로 밴드도 `scr()` 기준 · 폴백 피치(`Art.drawPitchLandscape`)는 `opt.pt` 로 같은 투영을 받는다. **사선 뷰(ISO.on)·판정·물리·RNG 는 그대로.**
>   · 남긴 특성: GK 는 골라인 위에서 공 쪽으로 최대 ±10유닛 슬라이드하므로(각도 줄이기) 공이 한쪽에 몰리면 사진 골대(폭 9.5유닛) 바깥으로 ~7px 나가 보인다 — 게임 골문(15.2유닛)이 사진 골문보다 넓어서 생기는 차이로, 판정·밸런스를 건드리지 않으려고 그대로 두었다.
> ② **창단 첫 감독 모달 문구 (`js/game.js` fdMgrHTML)** — `"감독님을 모실 <b>수석급 감독</b>을 골라 주세요"` → **`"구단주님, 우리 팀을 이끌 <b>초대 감독</b>을 골라 주세요"`**(금색 하이라이트는 `초대 감독` 에 유지). 7개 언어: `js/i18n/v141e-{en,ja,zhtw,vi,es,pt}.js` 에 조각별 번역(하이라이트 유지) + 문장 전체 번역, `js/i18n/v112-*.js` 의 옛 키도 새 문장으로 교체. (영어 `Owner, choose the **inaugural head coach** to lead our team` — 조각 번역이라 `<b>` 유지, 띄어쓰기는 세 번째 조각 값 앞 공백으로 해결)
> ③ **오픈 선물 닫기 자동 지급 (`js/v135.js`)** — 닫기(×)·백드롭 클릭·시트를 닫는 어떤 동작에서도 **미수령이면 그 자리에서 지급**(고른 후보가 없으면 첫 후보 CB 강태양 · 이름은 시트에 기본으로 보이는 이름), `state().got`+`autoGranting` 로 중복 차단, 토스트 `선물은 자동으로 지급되었습니다 · {name} 님이 1군에 합류했습니다`(7개 언어). 지급이 실패해도 닫기 요청은 지킨다. QA 훅 `DS.V135.grantOnClose`/`sheetOpen` 추가.
> ④ **마이팀 가로 전술판 (`js/game.js` sqVisibleBox)** — 원인: 겹침·클램프가 `.ring·.nm·.rl` 만 재서 토큰 밖으로 튀어나온 **ALL·CAP·PK/FK/CK·★·컨디션 바**를 몰랐다. → 토큰의 **모든 자식 요소**를 재도록 수정. 844×390(455×175 판) · 740×360 · 915×412 · 1024×460 에서 6개 포메이션(4-2-2-2W·4-4-2W/D·4-3-3W·3-5-2W·4-2-3-1W) **테두리 밖 0건 · 토큰 겹침 0건**(`scripts/v141e_squad.py`).
> ⑤ **검수** — `scripts/v141e_check.py` **로컬 51/51 PASS**(ver · 전술판 6종 18 · 사진 앵커 7 · GK 4 · 터치라인 4 · 철렁임 2 · 사선 1 · 문구 4 · 선물 7 · 오류 0) · `scripts/v141e_squad.py` 전 크기 0/0 · `scripts/v141e_i18n.py` 7개 언어 PASS · `scripts/v141e_photo.py --check` 7/7 PASS · 회귀 `v141b_check.py DS_ONLY=squad 9/9 · drawer,ball,overlay 13/13 · gift1,gift2 6/6` · 밸런스 8경기 **1.62골/경기**(직전 표본 1.86·2.00). 캡처 `downloads/v141e/` — `full-goalL/goalR/spot`(사진 골대·GK 정합) · `bc-goalL-gk-zoom`(방송 2.23배) · `bc-center-live`(킥오프 센터서클) · `flat-play-broadcast` · `squad-*-{844x390,board}` · `founding-manager-title` · `gift-open`.
> ⑨ **바뀐 파일** — `js/match.js`(FLAT_P·scr·lanePadAt·sepRates·카메라 밴드·폴백 pt·qaClampX) · `js/game.js`(fdMgrHTML 문구·sqVisibleBox) · `js/data.js`(drawPitchLandscape `opt.pt`) · `js/v135.js`(닫기 자동 지급) · `js/i18n/v112-*.js` 6 · 신규 `js/i18n/v141e-*.js` 6 · `index.html`(`?v=141&b=161`·스크립트 6개) · `sw.js`(`CACHE='dot-soccer-v141e-20261210-1'`) · `manifest.webmanifest` · 신규 `scripts/v141e_{photo,probe,check,squad,shots,i18n,push}.py` · 이 문서. **세이브 형식·경기 판정·밸런스 변경 없음**(그리기 좌표·문구·닫기 동작만).
>
> **[v141d]** 기준 **v141d (`?v=141&b=160`)** — **평면(기본) 뷰 골대 중복 제거 · 골 순간 사진 골대 위 그물 철렁임 · 터치라인 안쪽 클램프 · 마이팀 전술판 가로 전환** (2026-12-10)
> 호진 님 폰 실기 캡처 제보 2건 (`1000015519-…jpg`): *"기본 뷰에서 골대가 2개 겹쳐 보이고, 일부 선수가 터치라인을 밟는다"* + 확정 지시 *"포메이션 평면도도 세로가 아닌 가로로 해야지"*.
> ① **평면 골대 중복 (`js/match.js`)** — 원인: 기본 뷰 배경 `assets/stadium-pitch.png` 에 이미 좌우 골대·그물이 그려져 있는데 `v141b` 가 `scr()` 좌표로 골대 상자를 **매 프레임 또** 그려 사진 골대 뒤에 두 번째 골대가 섰다(scr() 원근 투영과 파노라마 사진의 골대 픽셀이 20~30px 어긋나 나란히 보였다). → 구 `flatGoalNet()` **삭제**, 평상시 평면 골대 드로잉 **0**(`drawGoalNets` 는 사선만, `drawNetRipple` 의 평면 분기도 제거). 골이 들어가는 순간에만 **사진 속 실제 골대 픽셀**에 연출을 얹는다.
>   · **`IMG_GOAL` (원본 960×540 실측)** — 왼쪽 골문 밑동 A(30,260)/B(61,236) · 오른쪽 A(927,259)/B(896,236) · 크로스바 24px · 그물 상자 left[5,187,66,265] right[890,187,955,265]. `imgCover()` 가 `buildPitchLayer` 와 같은 cover 식으로 사진 px→화면 px 변환.
>   · **`flatGoalNetFx()`** — 그물 상자를 1.4px 가로 띠로 잘라 맞은 자리에서 바깥으로 1.1~2.4px 밀었다 돌아오는 진동(사진 픽셀을 그대로 다시 그려 골대가 둘로 보일 여지 0) + 섬광 + 골문 기둥 각도에 맞춘 링. `flatNetPoint(side, imp)` 가 월드 타격점(x·깊이·높이)을 사진 골대 위 좌표로 옮긴다.
>   · **공도 사진 그물로** — 골이 들어간 공(`ball.kind==='net'`)은 평면에서 `flatNetPoint` 로 0.22초에 걸쳐 사진 그물 안으로 옮겨 그린다(예전엔 사진 골대에서 20~30px 아래 잔디에 멈춘 것처럼 보였다). 판정·물리·RNG 는 그대로(그리기 좌표만).
> ② **터치라인 클램프 (`js/match.js` `lanePadAt`)** — 폭 1유닛이 화면에서 먼 쪽 1.03px · 가까운 쪽 2.93px 로 3배 차이라 같은 여유값이 위/아래에서 다르게 보였다. 토큰 반지름(방송 뷰 0.315 배율)÷그 자리의 유닛당 px + 1.4 로 여유를 **x 마다 계산**하고, 사진의 아래 터치라인이 `scr(x=100)` 보다 6px(≈2유닛) 안쪽인 만큼 `LANE_BOT_EXTRA 2.1` 를 더한다 → **위 4.54 · 아래 95.05**. `stepPlayer` 와 `separate()`(겹침 해소가 밀어낸 뒤) 두 곳에서 같은 식으로 자른다.
>   · 실측 — 방송 뷰 인플레이 26회 표본: 아래 **−3.65px**(라인 안), 위 **−0.81px** · 클램프 한계 x=95.05 토큰 아래끝 **3.99px 안** / x=4.54 위끝 **0.89px 안**. 풀뷰(토큰 2.1배)는 위 −2.69px·아래 −0.61px 로 1px 미만.
> ③ **마이팀 전술판 가로 전환 (`js/game.js`)** — `sqPt(u,v)`: **u(깊이: 우리 골대 0 → 상대 골대 1) → 화면 x(왼→오른)**, **v(폭: 왼쪽 윙 → 오른쪽 윙) → 화면 y(위→아래)**(전술판 표준). `sqBoardBG` 는 세로 줄무늬·세로 하프라인·좌우 박스/6야드/골대. `SQ_PADX/PADY 0.040/0.052`. 토큰의 인라인 `left:(100-slot.y)%`·`top:slot.x%` 는 새 매핑과 그대로 맞는다.
>   · **`sqAlignRows(pos,w,h)`** — 가로판에서 한 줄은 **같은 깊이(x)**, ① 같은 줄은 x 오프셋을 평균으로 ② 가운데 가로선 기준 위/아래 대칭 쌍은 y 오프셋 크기를 같게(최대 9px). **겹침 해소보다 먼저** 돌려(제자리에서 줄을 맞춘 뒤 밀어내기) 이름표 겹침이 다시 생기지 않는다.
> ④ **검수 `scripts/v141d_check.py` — 로컬 28/28 · 라이브 28/28 PASS** (ver 2 · squad 15 · flat 3 · lane 5 · 철렁임 1 · iso 1 · 오류 0). 핵심 실측 — 평상시 `flatNetDraws 0 → 0`(골대 드로잉 0) · 골 순간에만 드로잉 · 전술판 5종(4-4-2W/D·4-3-3W·3-5-2W·4-2-3-1W) **겹침 0 · 잘림 0 · GK 최좌 · FW 최우 · 판 457×177(가로)** · 740×360·915×412 에서도 겹침 0 · 콘솔/페이지 오류 0.
>   · **v141b 회귀** — `DS_ONLY=squad` 9/9(가로판 기준으로 CB 간격=세로 간격으로 고쳐 재검) · `drawer,ball,overlay` 13/13 · `gift1,gift2` 6/6.
>   · **밸런스** — 클램프가 경기를 흔들지 않는지 10경기 표본: **1.86골/경기**(다른 표본 2.00).
>   · 캡처 `downloads/v141d/` — `live-flat-match.png`(상단 **▭ 기본** 선택·골대 좌우 1개씩·GK 골문 앞) · `live-flat-net.png` + `live-flat-net-zoom.png`(사진 골대 위 철렁임) · `live-flat-goal-real.png`(실제 골) · `live-squad-horiz.png`(4-4-2W 가로판) · `live-iso-match.png`(사선 회귀) · `squad-*-844x390/740x360/915x412.png`.
> ⑤ **라이브 반영 — 2026-12-10** · 커밋 **`5c3e059`**(본체) + **`5237a49`**(철렁임 강도) · Pages **built**
>   · `https://hojin8811-dev.github.io/Dot-soccer/?v=141&b=160` · `sw.js CACHE='dot-soccer-v141d-20261210-1'` · **라이브 28/28 PASS**
> ⑨ **바뀐 파일** — `js/match.js`(IMG_GOAL·flatGoalQuad·flatNetPoint·flatGoalNetFx·lanePadAt·평면 공 보정·QA 훅 `M.v141d`/`M.qaScr`/`M.qaClampX`) · `js/game.js`(sqPt·sqBoardBG·sqAlignRows 가로) · `scripts/v141b_check.py`(squad 절 가로판 기준) · 신규 `scripts/v141d_{check,shots,live,probe,sizes,balance,push}.py` · `index.html`·`manifest.webmanifest`(`?v=141&b=160`) · `sw.js` · 이 문서. **세이브 형식·경기 판정·밸런스 변경 없음**(좌표 클램프만 소폭).

> **[v141c]** 기준 **v141c (`?v=141&b=159`)** — **마이팀 전술판을 공중(탑다운) 직사각형으로 실제 반영** (2026-12-10)
> 호진 님 확정: *"포메이션 배치도는 공중에서 보는걸로 시안 말고 그냥 바꿔"*.
> ① **`js/game.js` `sqPt`/`drawPitchBG`/`placePitchPlayers`** — 원근(사다리꼴) 투영을 폐기하고 `sqBoardBG()` 로 **탑다운 직사각형 전술판**(아래 = 우리 골대·GK · 위 = 상대 골대)을 그리고, `sqPt(u,v)` 는 `v`(폭)→화면 x · `u`(깊이)→화면 y(뒤집힘) 로 매핑한다. 토큰 배율은 **전부 1.0 균일**(원근 배율 제거).
> ② **클램프·정렬** — `clampTo` 를 직사각형(패딩 4.8%/6.2%) 기준 '보이는 상자' 클램프로 바꿔 이름표가 판 밖으로 나가지 않게 했고, `sqAlignRows` 는 같은 줄(같은 화면 y)의 y 오프셋을 평균으로 맞추고 좌우 대칭 쌍의 x 오프셋을 같게 모은다.
> ③ **검증 `scripts/v141b_check.py DS_ONLY=squad` 9/9 PASS(844×390)** — 4-4-2D CB 103px · 4-4-2W CB 99px 간격(38/62) · 이름표 잘림 0 · 같은 줄 오차 0px · 대칭 위반 0. 캡처 `downloads/v141c/squad-4-4-2D.png` · `squad-4-4-2W.png`(GK 하단·ST/CF 상단).

> **[v141b]** 기준 **v141b (`?v=141&b=158`)** — **표시용 xG 실제 축구 기준 · 첫 시작/초기화 후 오픈 선물 즉시 표시 · 터치라인 압박·수비 라인 5단계 · 드로어 불투명 · CB 간격/줄 맞춤 · 드리블 땅볼 · GK 골라인 · 평면 뷰 골대·그물 철렁임 · 중거리 과녁 위치** (2026-12-10)
> 호진 님 제보(스크린샷 포함) 9건 + steering 4건. **골 추첨·득점 확률 로직은 건드리지 않았다**(표시 xG 만 별도 계산).
> ① **표시용 xG (`js/match.js`)** — `shoot()` 안에서 골 판정에 쓰는 `xg` 는 그대로 두고 `dispXg = (골문 안으로 향할 확률 acc) × (향했을 때 들어갈 확률 clamp(xg*V103.finK*V105.finK))` 를 따로 계산해 `countShot`·슛로그에만 넘긴다. 빗나간 슛의 `×0.12` 삭감을 표시에서만 되돌리고 최소 0.025 를 보장. 세트피스 헤더·프리킥·PK 도 같은 `dispXgCalc()` 로 통일. `countShot(side, 값)` 의 v132 정규화 인자는 제거.
>   · **검증 `scripts/v141b_xg.py`(시드 20261210, 24경기 A/B)** — v141 과 **스코어·슈팅 수·슛별 on/off·득점 순서 완전 동일(불일치 0/24, 205슛)** = RNG·밸런스 무손상 증명. 슈팅≥1인데 xG 0.0 → **0건**(개선 전 xG<0.05 2건·최소 슛당 0.01 → 0건·최소 0.07). 최종 빌드 20경기: **xG 2.24/경기 · 득점 2.25/경기 · 득점/xG = 1.01**(v141 2.01·2.25·1.09).
> ② **오픈 선물(v135)** — 원인 2건: `game.js` `resetgo` 가 세이브만 비우고 `v135.js` 의 `openedShown=true`·폴링 종료가 남아 초기화 후 재창단이면 영영 안 떴고, 5초 폴링만 있어 창단식 직후 0~5초 공백에 밀렸다. → `v135.js` 에 **`tryOpen()`**(260ms 뒤 `!busy()` 면 즉시 `open(false)`, 다른 창이 떠 있으면 350ms 간격 재시도 최대 240회 → 5초 폴링 폴백) 과 **`resetSession()`/`onReset()`**(`openedShown=false; picked=0; nameDirty=false` + `schedule()` 재시작) 추가. `game.js` 훅: `fdDone` · `fdSkip` · `fdDraftDone` · `secTutFinish`(로비 복귀 시) → `giftTryOpen()`, `resetgo` → `DS.V135.onReset()`.
>   · **검증 `scripts/v141b_check.py`** — ①완전 신규 세이브 → 창단식(국가→구단명→감독→드래프트 5장→브리핑) 실제 클릭 진행 후 **오픈 선물 자동 표시 PASS** ②선물 수령(got=true) 후 `resetgo` → 재창단 → **다시 자동 표시 PASS**(2/2).
> ③ **터치라인 5단계 (`js/match.js` · `js/game.js`)** — `TOUCH_DEF.pressing` = **소극·낮음·표준·강함·전방압박**(passive/low/normal/high/gegen) · `line` = **아주 낮게·낮게·표준·높게·아주 높게**(very_deep/deep/standard/high/very_high). 효과값 `TOUCH_PRESSURE −34/−17/0/+13/+26` · `TOUCH_LINE −18/−9/0/+9/+18` · `TOUCH_CHASE −12/−6/0/+5/+10`. 문자열 비교는 `touchLv('pressing'|'line')` 단계 판정으로 교체(상성 룰·압박 인원·라인 전진 모두 5단계를 아우름). `ctacTouchMap`/신규 `ctacTouchNum` 이 마이팀 `S.ctac`(0/25/50/75/100)와 **1:1 양방향 동기화**(드로어 변경 → `cfg.onTouch` 에서 `S.ctac` 역기록). 구세이브 low/normal/high 는 2·3·4단계로 그대로 읽힌다. i18n 6개 언어 신규 문구 22항목(`js/i18n/v141b-*.js`).
> ④ **드로어 배경 불투명 (`css/v141b.css`)** — `.m-touch` 를 `linear-gradient(#0a2b22 → #061a15)` 솔리드로(뒤 통계 비침 0). 5단계 버튼은 **3+2 두 줄 그리드**(`data-n="5"`, 60/92px) — `전방압박`·`아주 낮게` 잘림 0.
> ⑤ **전술판 대형 (`js/data.js` · `js/game.js`)** — `CENTER_X.CB[2] 31/69 → 38/62` · `WIDE_X.LWB/RWB 6/94 → 10/90`. `sqTokenBoxes` 의 클램프를 **토큰의 보이는 상자(얼굴+이름+배지)** 기준으로 바꿔 하단 RWB·GK 이름표가 피치 밖으로 잘리지 않게 했고, 신규 `sqAlignRows()` 로 같은 줄은 화면 x 오프셋을 평균으로(직선), 폭축 대칭 쌍은 오프셋 크기를 같게 모았다.
>   · **검증** — 4-4-2D/4-4-2W에서 CB 간격 47/45px(개선 전 71px) · 이름표 잘림 0 · 같은 줄 정렬 오차 ≤1px · 대칭 위반 0.
> ⑥ **드리블 땅볼 (`js/match.js` `v73Tap`)** — 풋터치마다 `ball.vz = tapLoft(2.6~3.4)` 로 튀던 것을 `vz=0 · z=0` 으로. 실측 풋터치 직후 0/0 · 캐리 구간 공 높이 0.
> ⑦ **골키퍼 위치 (`js/match.js`)** — `V75.gkBase 4.6→2.0·PITCH_K` · `gkNear 3.6→2.4` · `gkShot 3.8→1.6`, 각도 줄이기·스위퍼 롤 합산 뒤 **골라인 1.2~6.0유닛 상한**. GK 존이 포메이션 슬롯에서 파생돼 골라인에서 8~10유닛 앞에서 막히던 것을 GK 만 골라인 기준으로 잡게 바꿨다. 세트피스 시작 시 수비 GK를 `골라인 +1.8` 에 즉시 안착(`beginSetpiece`).
>   · 실측 골라인 이탈 **2.6~5.0유닛**(6야드 박스 안) · 평면/사선 모두 골대 앞.
> ⑧ **라인 이탈 · 평면 뷰 골대 (`js/match.js` · `js/data.js`)** — `stepPlayer`·`separate` 클램프를 정상 인플레이에서 `x 4..96 · y 3.5..150.5`(GK·세트피스 예외)로 좁혀 선수 토큰이 터치라인·골라인 밖으로 삐져나오지 않게. `Art.drawPitchLandscape` 의 **골대 폭 12.6→15.2유닛(0.424~0.576)** · 박스 24.25/154·폭 0.2035~0.7965 · 6야드 8.08/154·0.3653~0.6347 · 스팟 16.1/154 로 물리 좌표(`ISO_PITCH`·`V84.halfW`)와 일치시켰다.
> ⑨ **평면 뷰 그물 철렁임 (`js/match.js` `drawGoalNets`/신규 `flatGoalNet`)** — 평면에서 그물을 아예 안 그리던 `if (!ISO.on) return;` 을 없애고, 골문(50±halfW)에서 골라인 밖 `V84.netD` 로 뻗는 **뒷그물 세로·가로줄 + 옆그물·지붕**을 `scr()` 좌표로 그리고 `netDispAt()` 변형량을 화면 y 오프셋으로 옮겨 타격 지점에서 바깥으로 철렁이게 했다.
> ⑩ **중거리 슛 과녁 (`js/match.js` `ovLongshot`)** — `gm = scr(50, 1.5)` 에 `+ s.y*1.6` 을 더해 과녁(⊕)·조준선이 골대 아래/골라인 밖 코너에 찍히던 것을 제거하고 `ISO.on ? iso3(50, 0, goalBarWorld()*0.42) : scr(50, 0)` = **골대 정중앙**으로 고정. 다른 `ov*` 함수에는 같은 패턴이 없음을 전수 확인(`scr(50, MID_Y)` 등은 정상 좌표).
> ⑪ **검수** — `scripts/v141b_check.py` 로컬 27/27 PASS(오픈선물 6 · 전술판 9 · 터치라인 8 · 공/GK 4) · `scripts/v141b_xg.py` 시뮬 · 캡처 `downloads/v141b/`(squad-4-4-2D/W · touchline-drawer · gift-fresh-founding · gift-after-reset · shot-flat/iso · longshot-flat/iso · net-flat/iso).
> ⑫ **바뀐 파일** — `js/match.js` · `js/game.js` · `js/data.js` · `js/v135.js` · 신규 `css/v141b.css` · 신규 `js/i18n/v141b-{en,ja,zhtw,vi,es,pt}.js` · `index.html` · `sw.js`(`CACHE='dot-soccer-v141b-20261210-1'`) · `manifest.webmanifest` · 신규 `scripts/v141b_{xg,check,shots}.py` · 이 문서. **세이브 형식 변경 없음**(구세이브 3단계 압박·라인 값 그대로 호환).

> **[v141]** 기준 **v141 (`?v=141&b=157`)** — **신규 여성 비서 2종(김다정 · 차유나 · 각 전신 5컷 + 반신 1컷 · 2,500원) · 8대 장면 일러스트(STORY_ART) 제작·실제 모달 연결 · 7개 언어** (2026-12-10)
> 호진 님 지시: *"2500 원 여성으로 2종 각 5컷"* · *"가격은 조금더 비싸게 능력도 조금더 좋게"* · *"8대 장면 일러스트를 실제 화면에"*(시안 OK).
> ① **신규 스페셜 비서 2명 (`js/data.js` `SECRETARIES` 12명 → 14명)** — 호진 님이 고른 시안(`downloads/new-secs/sp11_chubby_preview.png` · `sp12_fierce_preview.png`)을 레퍼런스로 `images --edit` 생성 → **마젠타 `#FF00FF` 크로마키**(`scripts/v141_key.py`, v140c와 같은 α 추정 + 언프리멀티플라이 + despill)로 누끼. 흰 공백·마젠타 잔여 0(전신 10장 실측: 순백 0~67px, 마젠타 0~16px).
>   · **김다정 `sp_11` — 후생·멘탈 매니저**(푸근한 체형 · 에메랄드 재킷 · 클립보드) · **차유나 `sp_12` — 수석 협상 실장**(가죽+에메랄드 · 골드 체인 · 선글라스). 전신 `sp_11_full_1..5` · `sp_12_full_1..5`(높이 1071 RGBA WebP), 반신 `sp_11.webp` · `sp_12.webp`(512²).
>   · **가격 2,500원** — `js/iap.js` 상품표가 `DS.SECRETARIES[].price` 를 그대로 읽게 바꿔 기존 1,900원 12명은 그대로, 신규 2명만 2,500원(실측 `productsOf('sec')` 13종 · sp_11/sp_12 = 2500).
>   · **능력 강화 (`js/v107.js` `SEC`)** — `common` 오버라이드(그 비서만의 공통 줄) + `own2`(개성 2줄) 지원 추가: **공통 경기 수익 +5% → +8%**. `sp_11` 개성 = `경기 후 컨디션 회복 +2` + `훈련 성장 +6%`(+`data.js fx.rest=2` 무료 휴식 회복 +2, `restGainNow` 가 읽음) · `sp_12` 개성 = `이적 영입 할인 8%`(기존 최고 4%) + `팬 획득 +10%`. `V.secSub()` 가 common/own/own2 를 모두 합산하고 `secLines()` 는 3줄을 돌려준다 — **비서실 시트·상점 카드·결과서가 같은 출처**를 읽는다(화면 3줄 실측).
>   · 비서실 문구·백과사전·상점 안내를 13명/1,900~2,500원으로 갱신(`보유 N/13명` 자동).
> ② **8대 장면 일러스트** — `assets/story/story-{negotiate,signed,champion,contract,bigmatch,worldcup,clubwc,promote}.webp` (900×600, 기존 story-*.webp 화풍·비율 그대로: 실내는 story-callup, 야외는 story-retire 를 `--edit` 레퍼런스로). `js/game.js` `STORY_ART`/`STORY_KIND` 에 8종 추가 + 공용 배너 `storyBannerHTML(type,{label,title})` 와 CSS `css/v141.css`(`.story-banner` 3:2 · 118px · 아래 그라데이션 · 배지/제목, 844×390 은 92px).
>   · **실제 연결 8곳(실측 캡처)** — ① 이적 협상 = `negoRender` 협상 시트 상단 ② 오피셜 입단 = `doSignListing` 영입 확정 뒤 새 시트(`openSignScene`) ③ 리그 우승·승격 = `openSeasonReview` 상단(rank 1 또는 승격일 때, 2단 목록을 `column-span:all` 로 가로지름) ④ 재계약·감독 취임 = `lgOfferModal`(재계약 오퍼) + 감독 선임 `openSignScene('manager')` ⑤ 빅매치 = 홈 `구단 정보 > 상대 스카우팅 리포트` 위(숙적 더비·리그 최종전·FA컵 결승) + `renderMatchIdle` + FA컵 결승 일정 카드 ⑥ 월드컵 = `v109WcHTML`(제안·진행 카드) ⑦ 클럽 월드컵 = `lgCwcHTML` ⑧ 감독 진급 = 시즌 결산 `rv.promo` 절 + 경기 결과서 승급 카드.
> ③ **7개 언어** — `js/i18n/v141-{en,ja,zhtw,vi,es,pt}.js` 61항목 손번역(비서 이름·역할·태그·대사, 버프 3줄, 오피셜 카드, 장면 배지·제목·배너 라벨), `js/i18n.js` TITLES v141, `index.html` title/description.
> ④ **검수 `scripts/v141_check.py` — 로컬 29/29 PASS** — ver/boot · 비서 14명(스페셜 13) · sp_11·sp_12 이름/역할/5컷/2,500 · 상점 13종·2,500 · 버프 3줄(0.08/2/0.06 · 0.08/0.08/0.10)과 기존(+5%·이적 4%) 유지 · **이미지 12장+8장 200** · 전신 10장 투명·1071px·흰픽셀 1% 이하 · **브리핑 5포즈 순환(sp_11·sp_12)** · 비서실 3줄·N/13명 · 상점 2,500 카드 · **8대 장면 배너 8/8 실제 화면 확인** · 가로 넘침 0 · 콘솔 오류 0. 캡처 `downloads/v141/` (negotiate·signed·champion·promote·contract·worldcup·clubwc·bigmatch·secroom-sp_11·shop-new2500·brief-sp_11/sp_12, 모두 844×390).
> ⑥ **라이브 반영 — 2026-12-10** · 커밋 **`3d017cbd`** · Pages **built**
>   · `https://hojin8811-dev.github.io/Dot-soccer/?v=141&b=157` · `sw.js CACHE='dot-soccer-v141-20261210-1'`
>   · **라이브 29/29 PASS**(`DS_LIVE=1 scripts/v141_check.py`) — 이미지 20장(비서 12 + 장면 8) HTTP 200 · 전신 10장 1071px·투명 · 브리핑 5포즈 순환 · 상점 2,500원 · 장면 배너 8/8 · 가로 넘침 0 · **콘솔/페이지 오류 0**
>   · 캡처 `downloads/v141/` — `v141-live-scene-{negotiate,signed,champion,promote,contract,worldcup,clubwc,bigmatch}-844x390` · `v141-live-brief-sp_11/sp_12-pose0/4` · `v141-live-secroom-sp_11` · `v141-live-shop-new2500` · 대표 시트 `v141-all10-emerald.png`(신규 전신 10컷) · `v141-scenes8.png`(장면 8종)
> ⑤ **바뀐 파일** — `js/data.js`(비서 2명) · `js/v107.js`(common/own2·secSub·secLines) · `js/game.js`(secLinesOf/HTML 3줄·상점·백과 문구·`openSignScene`·8장면 배너 8곳) · `js/iap.js`(price 연동·문구) · `js/i18n.js`(TITLES) · 신규 `js/i18n/v141-*.js` 6 · 신규 `css/v141.css` · `assets/secretaries/sp_1{1,2}*.webp` 12장 · `assets/story/story-*.webp` 8장 · `index.html`·`sw.js`(`?v=141&b=157` · `CACHE='dot-soccer-v141-20261210-1'` · 신규 자산 프리캐스트) · `manifest.webmanifest` · 신규 `scripts/v141_{gen,key,story,i18n,check}.py` · 이 문서. **세이브 형식·밸런스 변경 없음**(신규 비서는 미보유 상태로 시작).

> **[v140c]** 기준 **v140c (`?v=140&b=156`)** — **비서 전신 일러스트 흰 공백·흰 테 전수 제거(12명 × 5포즈 = 60장) · 비서 전신 4·5번 포즈 24장 신규(승리·분석)** (2026-12-10)
> 호진 님 지시(2건): ① *"비서들도 흰 공백공간있어"* → 전신 WebP 36장 전수 검사·수정 ② *(steering)* *"각 5종씩 늘려줘"* → 비서 12명 전신 일러스트를 3종 → **5종**(`_full_4`·`_full_5`)으로 확장.
> ① **흰 공백 제거 (`assets/secretaries/*_full*.webp` 36장)** — 세 갈래로 처리했다.
>   · **닫힌 배경 틈(팔·다리 사이, 발목 사이)** — 육안 검수로 확정한 8곳만 투명화: `sec_haneul_full` 발목 사이(면적 448·432) · `sp_05_full_3` 겨드랑이/허리(4473) · `sp_07_full_3` 다리 사이(1789) · `sp_08_full_3` 다리 사이(431·477·475)+허리(2500) · `sp_09_full_3` 겨드랑이(4983) · `sp_09_full_1` 태블릿-몸통 사이(430) · `sp_09_full_2` 팔-몸통 사이(1129). 지운 덩어리의 1px 흰 이웃까지 함께 지워 회색 테가 남지 않게 했다.
>   · **흰 테(halo)** — 실루엣 경계 2.6px 띠에서 *안쪽 재질보다 16 이상 밝은* 픽셀만, 경계 법선 방향 3.8px 안쪽 색으로 교체(36장 합계 1,100~2,900픽셀/장). 표본점이 배경이면 건너뛰어 얇은 머리카락을 먹지 않는다. **흰 셔츠·운동화·드레스는 안쪽도 흰색이라 그대로 남는다.**
>   · **경계 흰 반점** — 투명에 5px 이내로 붙은 면적 70px 이하 순백 덩어리 제거(2~111개/장).
>   · **일부러 남긴 것** — 흰 셔츠·블라우스·크림 드레스(한하늘)·흰 치마·운동화·흰 장갑·리본·트로피·태블릿 화면·전술판 종이·sp_04 축구공 흰 패널·트레이닝복 흰 사이드 스트라이프·sp_06 은발. 검수 스크립트가 이 4장(`sp_04_full_1`·`sp_04_full_3`·`sp_05_full_2`·`sp_06_full_1`)을 후보로 잡지만 확대 검수로 의상/소품으로 확인해 남겼다.
> ② **전신 5포즈 확장 (`v140c_gen/` → `assets/secretaries/`)** — 12명 × 2포즈 = **24장 신규**. 기존 전신 1번을 레퍼런스로 `images --edit`(동일 인물·의상·화풍 유지)로 생성 → 4번은 승리·환호·엄지척, 5번은 태블릿·작전판·팔짱·아쉬움 포즈. 배경은 **순수 마젠타 `#FF00FF`** 로 뽑아 색 분리로만 누끼를 떠서 **흰 공백이 원천적으로 0** 이다(`v140c_key2.py`: α 추정 + 언프리멀티플라이 `F=(C-(1-α)B)/α` + 경계부 마젠타 despill). 파일명은 기존 규칙 그대로 `sec_haneul_full_4/_5` · `sec_junho_full_4/_5` · `sp_01_full_4`~`sp_10_full_5`, 높이 1071 고정(가로 278~423).
> ③ **코드 (`js/data.js`)** — 12명 `fullArts` 를 3종 → **5종**으로 확장. `js/game.js` 의 `secPoses()`·`secFullArt()`·`secPoseAdvance()` 는 `% p.length` 순환이라 **코드 수정 없이 5포즈가 돌아간다**(자리별 `SEC_POSE['id|자리']` 유지 — 무대·결과서·경고 모달이 각자 순번).
> ④ **검수** — `scripts/v140c_check.py` 전신 60장 + 반신 12장: 파일 60/60·반신 12/12 존재, 배경 틈 0(위 4장 의상 예외), 흰 테 잔여는 전부 흰 의상 경계(스크립트가 의상/소품으로 판정). `scripts/v140c_diag.py`·`v140c_detect.py`·`v140c_review.py`·`v140c_picks.py`(후보 검토 시트) · `v140c_clean.py`(틈·흰 테·반점 정리) · `v140c_gen.py`(생성) · `v140c_key2.py`(누끼) · `v140c_sheet.py`(에메랄드 합성 시트). 캡처 `downloads/v140c/` — 실루엣 시트 `v140c-all60-emerald-*.png` · 수정 전/후 `v140c-gap-before-after.png` · 라이브 `v140c-live-{1..4}-844x390.png`.
> ⑤ **라이브 반영 — 2026-12-10** · 커밋 **`e5bdbbfa`**(전신 36장 수정 + 코드·문서) + **`f2f7beb9`**(신규 24장 + `scripts/v140c_*.py`) · Pages **built**(f2f7beb9)
>   · `https://hojin8811-dev.github.io/Dot-soccer/?v=140&b=156`
>   · **라이브 이미지 72/72 = 200 OK** — 전신 60장(12명 × 5) + 반신 12장, 크기 1KB 이상 전부 확인
>   · **라이브 844×390 — 콘솔/페이지 오류 0** · 비서 6명(한하늘·나윤슬·유하린·문세경·채린·임소미) 브리핑을 5번씩 열어 **`_1→_2→_3→_4→_5` 순환 실측**(`scripts/v140c_shots.py DS_LIVE=1`) · 창단식 화면도 전신 컷 정상
>   · 캡처 — `v140c-live-1..2-*-844x390` · `v140c-live-4-sergeyong-pose4` · `v140c-live-5-club` · `v140c-live-6-founding` · 에메랄드 전수 시트 `v140c-all60-emerald-1..3` · 틈 수정 전/후 `v140c-gap-before-after` · 흰 테 전/후 `v140c-halo-before-sp01`·`v140c-halo-after-sp01`
> ⑤ **바뀐 파일** — `assets/secretaries/*_full*.webp` 36장 수정 + 24장 신규 · `js/data.js`(fullArts 5종·주석) · `js/i18n.js`(TITLES v140c 7개 언어) · `index.html`·`sw.js`(`?v=140&b=156` · `CACHE='dot-soccer-v140-20261210-1'` · title/description · haneul/junho 4·5 프리캐시) · `manifest.webmanifest` · 신규 `scripts/v140c_*.py` · 이 문서. **세이브 형식·밸런스 변경 없음.**

> **[v140b]** 기준 **v140b (`?v=140&b=155`)** — **이름 풀 정리(어색한 감독·선수 이름 제거 · 더듬는 이름 차단) · 유소년 코칭 900→500원 + 상단바 금화 즉시 차감 버그 수정 · 오픈 금카드 세이브당 1회(+구단주 응원 팩 혜택) · 상점 성향 변경권 중복 카드 제거 · 경기 결과 '도움' 표기 · 수비수/미드필더 기록에 골·도움·클리어·인터셉트·태클/블록** (2026-12-09)
> 호진 님 지시(5건) + steering(2건): ① *"이름들이 이상해짐"*(창단 감독 3택1에 `서을녀`·`편다인`) ② *"유소년 코칭했는데 돈 안 빠짐"* + **900 → 500원** ③ *"첫시작 선물 안주는데?"* → *"응(세이브당 1회로) 그리고 나선 구단주 응원팩에 넣어"* ④ *"상점 편의·패스 탭 성향 변경권이 두 개"* ⑤ *"경기 결과 선수 평점에 도움까지"* ⑥ *"왜 수비수엔 골이나 도움이 없어?"* · *(steering)* **"미드에도 태클이나 클리어 인터셉트 있어야지"**
> ① **이름 (`js/data.js`)** — `MANAGERS` 50명 전수 점검: `서을녀`→**서재원**(m04, 아트가 남성이라 성별 문구도 '실업 리그'로), `편다인`→**편도현**(m35), `허문자`→**허문석**(m36), `임복순`→**임재욱**(m08), `최돌이`→**최동욱**(m17), `김세비`→**김세진**(m23). `randName()` 은 **성과 이름 첫 글자가 겹치는 더듬는 이름**(하하늘·이이안·정정우·서서준 등 14조합)을 다시 뽑는다. `js/i18n/names.js` 로마자 목록·`v135` 후보(`서리한`→`서지한`)도 함께 정리.
> ② **유소년 코칭 (`js/game.js`)** — 원인 실측: `doYouthCoach()` 는 `S.money -= cost` · `save()` 를 정상 수행하고 있었고 **`renderClub()` 만 불러 상단바 금화 칩(`renderHeader()`)이 다시 그려지지 않아** 900 이 그대로 보였다(새로고침하면 줄어 있음). → 코칭·새 후보 액션에서 `renderHeader()` 를 함께 호출. 비용은 `YOUTH_COACH_COST = 500` 고정(레벨 추가금 90/레벨 제거). 백과사전·`js/i18n/v140-*.js` 6개 언어 `900` → `500` 통일. **실측 — 5,000 → 4,500 → 4,000(상단바 즉시 · 세이브 4,000 · 새로고침 유지) · 잔액 400 이면 버튼 비활성.**
> ③ **오픈 금카드 (`js/v135.js`)** — 받음 판정을 `localStorage 'dot-soccer-v135-legend-got'`(기기 1회) → **세이브 `S.openLegend.got`** 로 변경(봤음도 `S.openLegend.seen`). 기간(2027-01-10) 종료 뒤에는 **`owner_pack` 보유 구단**이면 `canShow()` 가 true — `openFor()` 가 `period`/`pack` 을 돌려주고 시트 문구도 '구단주 응원 팩 혜택 · 구단마다 한 번'으로 바뀐다. `game.js iapApply` 가 팩 구매 직후 `DS.V135.afterPack()` 을 불러 영입창을 연다(다른 창이 떠 있으면 최대 15회 재시도). 상점 `owner_pack` 설명·백과사전 '구단주 응원 팩' 줄에 '기간 종료 후 특별 금카드 1명 영입' 추가 + 신규 `js/i18n/v140b-{en,ja,zhtw,vi,es,pt}.js`. **실측 — LS_GOT 가 있어도 새 구단 팝업 · 영입(잠재 89 · 주급 0 · 오픈 배지) · 같은 구단 새로고침 재노출 0 · 구단 초기화 뒤 재노출 · 기간 뒤 팩 없음 0 / 팩 보유 시 영입창.**
> ④ **성향 변경권 중복 (`js/iap.js`)** — `productsOf('pass')` 에 `personality_ticket`(kind `ticket`)이 들어 있어 전용 상단 카드와 일반 루프가 같은 상품을 두 번 그렸다. 루프에서 `p.kind === 'ticket' || p.tk` 를 건너뛴다. **실측 — 편의·패스 카드 제목 3개(성향 변경권 1 + 패스 2) · '영구 · 1회 결제' 2개 · 상단 '보유 N장' 유지.**
> ⑤ **경기 결과 도움 (`js/game.js` · `js/i18n-dict.js`)** — 선수 평점 줄에 `· N도움` 추가(골 0이어도 도움만 표기). `1도움` 패턴 6개 언어 추가 + `mt-*.js` 의 엉뚱한 `1 help` 번역을 assist 계열로 교정. **실측 — 3경기 중 도움 2건(`양서준:1`·`곽우진:1`) 결과서 '1도움' 표기 일치.**
> ⑥ **선수 상세 기록 (`js/game.js`)** — 수비수·미드필더에 **골·도움** 행, 미드필더에 **클리어·인터셉트·태클/블록** 행 추가(공격수는 태클/블록·인터셉트가 0이 아니면 표시). 누적은 `mergeStatRec` 이 `ratings` 의 `clears/intercepts/tackles/blocks` 를 그대로 더한다. **실측 — 1경기 뒤 수비수 클리어1·블록1·태클1 / 미드필더 인터셉트2·태클1 등 누적, 기록 표에 6행 표시.**
> ⑦ **검수 `scripts/v140b_check.py` — 로컬 108/108 PASS** (`ver`·`names`·`youth`·`i18n`·`gift`·`shop`·`stats`·`layout` + 절별 오류 0, `__DS_ERRS` 0). 캡처 `downloads/v140b/` — `v140b-1-founding-mgr` · `v140b-2-youth-coach-500` · `v140b-3-gold-before` · `v140b-4-gold-after` · `v140b-6-gift-per-save` · `v140b-7-gift-owner-pack` · `v140b-8-shop-pass` · `v140b-9-record-df/mf`.
> ⑧ **바뀐 파일** — `js/data.js`(감독 이름 6명·randName 가드) · `js/game.js`(youthCost 500·renderHeader·기록 행·평점 도움·iapApply 팩 훅·백과 문구) · `js/v135.js`(세이브당 1회·owner_pack·문구) · `js/iap.js`(ticket 중복 제거·owner_pack 설명) · `js/i18n-dict.js`(도움 패턴) · `js/i18n/mt-*.js`(도움 번역) · `js/i18n/names.js` · `js/i18n/v135-*.js` · 신규 `js/i18n/v140b-*.js` · `js/i18n.js`(TITLES v140b) · `index.html`·`sw.js`(`?v=140&b=155` · `CACHE='dot-soccer-v140-20261209-2'`) · `manifest.webmanifest` · 신규 `scripts/v140b_check.py`·`scripts/v140b_shots.py` · 이 문서. **세이브 형식 추가 없음.**

> **[v140]** 기준 **v140 (`?v=140&b=154`)** — **경량화 3종 감춤(사기·라커룸 이벤트 / 전술 연구소 교본·조각·패시브 / 각성·한계 돌파) · 등급별 잠재 고정(동 69·은 79·금 89·레전드 100) · 리그별 AI 실제 전력 통일(2부 70~79 · 1부 80~89 · 최상위 1~2팀 89~91)** (2026-12-09)
> 호진 님 지시(3건) + steering(2건): ① *"경량화 — 사기·베테랑 멘토링 / 전술 교본·조각 / 각성 3종을 UI와 게임 루프에서 감추되 플래그로 되살릴 수 있게"* ② *"등급별 잠재력을 고정값으로 — 동 69 · 은 79 · 금 89 · 레전드 100"* ③ *"리그별 적 AI 실제 표시 전력·경기력을 2부 70~79 · 1부 80~89(최상위 1~2팀 89~91)로 통일"* · *(steering)* **AI 시즌 성장(+0.6·상위권 보정·신흥 강호 +2~3·세대교체 실패 −2)은 유지하되 1·2부 공통 88 캡을 리그별 상한(2부 79·1부 89·최상위 91)으로 분리** · ** 체리 v139 작업 중이라 푸시하지 말고 로컬 패치로 대기**
> ① **경량화 플래그 (`js/data.js` `DS.FEATURES`)** — `{ morale:false, tacticsLab:false, awakening:false }` + `DS.FEATURES_ON(k)`. 되살리려면 이 값만 `true` 로 바꾸면 된다(코드 곳곳이 이 스위치를 읽는다). 세이브 필드(`S.morale`·`S.events`·`S.v42.items`·`S.v42.mentor`·`p.awaken`·`p.pass`)는 **삭제하지 않는다** — 옛 세이브를 그대로 열고 값만 감춘다.
> ② **감춘 곳(사기·베테랑 멘토링)** — 로비 `🎉 라커룸` 버튼 · 라커룸 돌발 이벤트 생성(`maybeLockerEvent`)·카드·모달·비서 보고 항목·결과서 뒤 자동 이어 열기 전부 차단. `veteranCoachHTML`·`vetBadgeHTML` → 빈 문자열, 플레잉 코치의 슬럼프 방어(`formAfterMatch`)와 유망주 EXP 보너스(`awardMatchExp`)도 0(루프 차단). `1:1 멘토링` 카드·시트·`mentorTick()` 진행 중단, 베테랑 상세의 코치 효과 줄만 숨기고 **노련미(나이 보정)는 그대로 표시**. '라커룸 이벤트에서 되살릴 수 있습니다' 같은 안내 문구 2곳을 '특훈·휴식'으로 교체.
> ③ **감춘 곳(전술 연구소)** — `researchHTML()` 빈 문자열(연구소 카드·일괄 전수·전수 시트 진입 불가), 허브 건물은 **'전술 연구소' → '감독실'(감독 스킬트리·포메이션 숙련도)** 로 이름·설명 교체 + 머리 배지를 `교본/조각` → `스킬 n/19`, 구단 힌트·초보 가이드 ④ 문구도 '감독실'로. 재료 지급은 `addItems` 한 곳에서 `v140StripItems` 로 차단(경기 미션·숙적전·U-18 보상·타워·특수 룰·주간 미션 전부), MP 교환은 금화 전환만 남기고, U-18 보상 카드·타워 재료 줄·주간 미션 보상 문구도 감춤. 스폰서 '유망주 지원형' 문구에서 교본 문구 제거.
> ④ **감춘 곳(각성)** — `passiveHTML()` 빈 문자열(각성 바·한계 돌파 버튼·패시브 슬롯), `awaken` 액션 가드, 각성 코어 표시·지급·MP 교환 차단, 백과사전 '각성(한계 돌파)' 절 삭제. **각성 데이터가 있는 옛 세이브는 그대로 열리고 `potOf` 가 각성분(+2/단계)을 계속 더한다**(최대 100).
> ⑤ **잠재 고정 (`js/data.js`)** — `POT_RANGE = { dong:[69,69], eun:[79,79], geum:[89,89], legend:[100,100] }` · `DS.POT_FIXED` 신규 · `potOf`/`fitPot` 상한 **99 → 100** · 유소년 `YOUTH_TIERS` 를 69/79/89/100 고정(추첨 확률 68/27/5 유지) · `makeYouthProspect`·오디션·`applyYouthBonus` 캡·`v135` 오픈 레전드(`pot 88 → 100`)·`pvp.js` 상한까지 전 경로 통일. `DS.normalizePot` 이 옛 세이브 잠재(예: 동 72·은 84·금 86·레전드 91)를 **고정값으로 정리**(현 OVR이 더 높으면 그 값 유지). 백과사전 '잠재 69/79/89/100' + '잠재는 랜덤 구간이 아니라 등급 고정값' 안내, 유소년 코칭·스폰서 문구도 정리.
> ⑥ **리그별 AI 전력 (`js/game.js`)** — `aiWantOf(team)` 하나로 **표시 전력(`effPowOf`)과 경기 엔진(`buildAwaySquad`)** 이 같은 값을 본다. 창: 2부 want 62.5~71(표시 71~79) · 1부 want 72.5~81, 최상위 1~2팀 83(표시 81~91). `buildAwaySquad` 는 스쿼드를 만든 뒤 `squadPower` 로 재서 목표(`want+8`)와 0.34 이내로 맞추는 보정 루프(최대 4회, 가장 가까운 빌드 채택) — **표시 91 · 엔진 91.8** 같은 어긋남 제거(실측 최대 차 0.8). 성장 규칙(+0.6·상위권 보정·신흥 강호·세대교체 실패)은 그대로 두고 `aiClampLeagueStrength()` 가 부별 상한을 다시 앉힌다(2부 71 · 1부 81 · 최상위 83). **승격·강등 직후에도 같은 함수를 호출**해 리그를 옮긴 구단이 새 부(部) 범위로 맞는다.
> ⑦ **검수 `scripts/v140_check.py` — 로컬 105/105 PASS** (`ver` 13 · `hide` 35 · `pot` 7 · `ai` 14 · `keep` 9 · `match` 6 · `i18n` 19 + 절별 오류 0). 핵심 실측 — `?v=140&b=154` · sw `dot-soccer-v140-20261209-1` · TITLES 7개 언어 v140 · **감춘 3종 글자 0**(로비·5탭·클럽 6건물·백과 6탭·선수 상세·이적시장 3건물·844×390/740×360 넘침 0) · 잠재 생성 69/79/89/100·유소년 400회 추첨이 79/89/100만·`potOf` 상한 100·옛 세이브 잠재 정리 · **2부 표시 71~76 / 엔진 70.4~76.3 · 1부 표시 81~91 / 엔진 80.2~91.2** · 성장 8회 뒤에도 2부 ≤79 · 1부 ≤91·최소 81 · 승격 81 / 강등 79 · 폭죽 5종·990원 성향 변경권·7종 성향·S매치·감독실 유지 · 리그 1경기 완주(결과서에 감춘 보상 0) · **옛 세이브(멘토·교본 12·조각 7·코어 3·각성 2·대기 이벤트) 재접속 뒤 값 보존 + 노출 0** · 7개 언어 새 문구 번역·백과 한글 0자.
> ⑧ **바뀐 파일** — `js/data.js`(FEATURES·POT_RANGE·POT_FIXED·유소년 티어·normalizePot·veteranTag·스폰서 문구) · `js/game.js`(감춤 게이트 다수·`v140StripItems`/`mpExOn`·`aiWantOf`/`AI_WIN`/`aiClampLeagueStrength`/buildAwaySquad 보정·백과 문구·QA 훅 `DS.game.v140`) · `js/pvp.js`(잠재 상한) · `js/v114.js`(건물 이름·설명) · `js/v135.js`(오픈 레전드 pot 100) · `js/v113.js`(주간 미션 교본 표기) · `js/i18n.js`(TITLES v140) · 신규 `js/i18n/v140-{en,ja,zhtw,vi,es,pt}.js` · `index.html`·`sw.js`(`?v=140&b=154` · `CACHE='dot-soccer-v140-20261209-1'` · title/description · v140 사전 프리캐시) · `manifest.webmanifest` · 신규 `scripts/v140_check.py`·`scripts/v140_i18n_probe.py`·`scripts/v140_smoke.py` · 이 문서. **세이브 형식 추가 없음.**
> ⑨ **라이브 반영 — 2026-12-09** · 커밋 **`1049a2ef`** (`01133c1` v139 위 · 체리 v139 그대로 보존) · Pages **built**
>   · `https://hojin8811-dev.github.io/Dot-soccer/?v=140&b=154`
>   · **라이브 md5 11/11 일치** — index `82fbdfa8` · sw `00351057` · manifest `0bc83ae1` · js/data `a5c3e6a7` · js/game `b1e54256` · js/i18n `ff6c2d11` · i18n/v140-en `d5499c3e` · js/v135 `b35bc3d9` · js/v114 `34b95c39` · css/v135 `6848ce6d`(v139 그대로) · js/match `9a3e8daf`(v138 그대로)
>   · **라이브 `scripts/v140_check.py live` 111/111 PASS** — 로컬과 같은 8절(ver·hide·pot·ai·keep·match·season·i18n). 라이브 실측 — 2부 표시 71~79 · 1부 81~91 · 우리 전력 72 · 콘솔/페이지 오류 0 · 시즌 전환 뒤 2부 77~79 / 1부 82~91
>   · **v139 회귀** — `scripts/v139_check.py` 의 `gift` 10/10 · `season` 5/5 · `promo` 4/4 · `skin` 10/10 **PASS**(금카드 OVR 69 · 특별 자리 · 주급 0 · 승격 보너스 5,000 · 상점 900원 8종 · 사무국 보유 스킨만 · 1시즌 스킵 6위 58점 = 독주 없음). ※ `[ver]` 절은 v139 문자열을 검사하므로 v140 에서 실패가 정상
>   · 캡처(`downloads/v140/`) — `v140-1-club-hub-844x390` · `v140-2-club-tactics-844x390` · `v140-3-player-pot69-844x390` · `v140-4-book-youth-844x390` · `v140-5-squad-844x390` · `v140-6-result-844x390` · `v140-7-club-740x360` · `v140-8-i18n-en` · 라이브 `v140-live-{1-lobby,2-club-hub,3-gamdok,4-player,5-book-grow,6-result}-844x390`

> **[v138]** 기준 **v138 (`?v=138&b=153`)** — **성향 변경권(990원) · 반칙/프리킥 시작 지점 수정 · 스카우트 광고 무료 갱신(하루 3회) · 이적 협상 1회 무료 + 광고 2회 · 경기당 체력 소모 상향(승 −10~12 · 무 −13~15 · 패 −17~20) · 스킵 뒤 지난 경기 배너 잔재 제거 · 대표팀 차출 1~2경기 결장 · 순위표 조직력/전력 칩 · 경기 중 지시 자동 원복 · 도움/가로채기 정상화 · 금색 MOM 배지 · 별 색 · 어두운 배경 위 어두운 글씨 전수 수정** (2026-12-09)
> 호진 님 지시(4건) + steering(9건): ① *"990원 성향 변경권 — 1군 선수 1명을 7종 성향 중 원하는 것으로"* ② *"반칙 상황에서 이상한 데서 시작해, 반칙 자리가 아닌"* ③ *"스카우트 사무소·이적시장에 [광고 보고 무료 갱신] 하루 3회"* ④ *"어두운 에메랄드 배경 위 어두운 글씨 전수조사"*(`story-desc #33433a` 지적) · *(steering)* 은퇴식 헌정 박스 · 순위표 조직력/전력 칩 · 경기 중 비서 지시 원복 · 대표팀 차출 1~2경기 결장 · 도움/가로채기 부족 · 금색 MOM 배지 · 유소년 별 색(정정: 채운 별만 금색) · **체력 소모량 상향** · **협상 1회 후 광고 2회** · **스킵으로 들어가면 거짓보고(지난 경기 배너 잔재)** · **대표팀 복귀 리포트 가독성**. 작업 기준 `origin/main` = **`9a07d47`(v137)**.
> ① **반칙/프리킥 시작 지점 (`js/match.js`)** — 원인 실측: 90분 3판에서 프리킥 세트피스 **8·10·8회** vs 발사 기록 **6·7·7회** → 판마다 1~3회가 다른 자리에서 다시 시작. 원인은 `executeSetpiece` 의 **`giveBall(...)` 대체 경로 3곳**(숏 플랜에 26 안의 동료가 없을 때 · 간접 프리킥에 리시버가 없을 때 · 스로인/골킥 폴백) — `giveBall` 이 그 선수의 현재 위치로 공을 옮긴다. 수정: `v138SpotTake(sp, side, p)`(공은 `sp.ox/oy` 에 그대로 두고 선수를 공에 맞춰 붙임)로 3곳 교체, `executeSetpiece` 진입에서 `ball.x/y = sp.ox/oy`, `markLaunch` 가 `v138SpOut(sp,'kick',x,y)` 로 기록. **실측 3판 — 프리킥 9·5·10회 모두 재개 기록(누락 0) · 좌표 오차 최대 0.00px · 1px 초과 0건**.
> ② **스카우트·이적시장 [광고 보고 무료 갱신] (`js/iap.js` · `js/game.js`)** — `REWARD_DEFS.scout`(🔭 · `perDay: 3`), `rwState.scout` 정규화, 보상 문구 `광고를 끝까지 보면 매물 8명을 무료로 새로 뽑습니다`. 버튼은 **이적 협상실·스카우트 사무소 두 화면**(`mktAdBtnHTML`)에 `[📺 광고 보고 무료 갱신 · N/3]` 로 [지금 갱신 · 400] 옆/아래에 놓고, **이적시장 마감 중이거나 0/3 이면 `disabled`**. 시청하면 `freeMarketRefresh()` — 금화 0 · 매물 8명 교체 · 로그 · 저장. 실측 — **매물 8명 교체 · 금화 변동 0 · 1회 시청 뒤 2/3 · 3회 소진 뒤 4회째 `limit` 차단 · 마감(10R) 중 버튼 비활성**.
> ③ **성향 변경권 990원 (`js/iap.js` · `js/game.js` · `css/v138.css`)** — `TICKETS`(id `personality_ticket` · kind `ticket` · tab `pass` · 990 · `tk:'personality'`), 장수는 **IAP 스토어(`st.tk`)** 에 쌓는 소모성(골드팩과 같은 규칙 · 세이브와 무관). 상점 편의·패스 탭 맨 위 카드에 `🎭 성향 변경권 · 보유 N장 · 990원 · [사용하기]`. 사용 흐름 — **1군 목록 → 선수 선택 → 7종 성향(투지·창의·헌신·냉정·기교·화합·패기) 그리드**(현재 성향은 `지금` 으로 표시, 다른 성향을 고르면 즉시 `p.lock` 변경 + `save()` + 토스트 + 시트 닫힘). 성공 확률·시너지·7각 상성은 기존 `DS.V109` 경로를 그대로 탄다. 실측 — **990원 상품 1건 · 구매 → 1장 · 사용 → `tech → fight` 반영 · 세이브에 저장(`saved = fight`) · 1장 차감(0장) · 시트 닫힘**.
> ④ **가독성 전수 스캔 (`css/style.css` · `css/v137.css` · `css/v138.css` · `js/game.js`)** — 실제 브라우저에서 **모든 텍스트 노드의 계산된 글자색 × 유효 배경색**(투명하면 조상 배경 누적, 그라데이션은 정지점 평균)으로 WCAG 대비를 재는 스캐너(`scripts/v138_contrast.py`)를 만들어 **로비·마이팀·유소년·국대 통지서·국대 복귀 리포트·은퇴식·이적시장·선수 상세** 8화면을 스캔(3.0 미만 = 결함). 고친 것: `.story-desc #33433a → var(--ink2)` · `.nat-id span/em`·`.nat-line`·`.nat-line.big`·`.nat-gain-h` 어두운 잉크 → 밝은 잉크(대표팀 복귀 리포트의 `· 2경기 …`·`평점 7.5 …`·`능력치 획득`·`CB · OVR 56 → 57`) · **은퇴식 헌정 박스**(`css/v137.css` `linear-gradient(90deg,#fff7e0 → 투명)` 이라 오른쪽이 어두운 시트로 비치던 것 → 전폭 밝은 금색 + `#4a3200`) · **협상 거절 한 줄**(`.nego-last #8c2f22 → #ffb9ae` / 성공 `#d8f7a2`) · 관리자 등급 칩(동 `#3478c6` → `RARITY.light`)·전술 축 칩(`#cbb0ff`). **최종 스캔 — 8화면 저대비 0건**(합계 0).
> ⑤ **대표팀 차출 1~2경기 결장 (`js/game.js`)** — `natOutSet(p,1|2)`·`natOutTick()`(라운드 종료마다 1 감소, 0이면 `S.log` '대표팀 복귀')·`natFillLineup()`(차출 선수를 벤치/백업으로 교체, `S.lineup` 은 건드리지 않음). 수락 시 `Math.random()<0.5 ? 1 : 2`, 거절 시 `p.natOut = null`. 표시 — 1군 명단 `🎖 대표팀 차출 중 · N경기 남음`, 선수 상세 안내 박스, 교체 시도 토스트, 복귀 리포트 `구단 N경기 결장` 줄 + `지금 상태`, 소집 통지서 문구를 `(부상·결장 없음)` → `대신 차출 기간에는 구단 경기 1~2경기에 나오지 못합니다.` 로. 실측 — **수락 → 1~2경기 · 명단 칩 표시 · 경기 명단에서 빠지고 대체 선수 출전 · 라운드 종료 2→1→0(복귀 로그) · 거절 → 결장 0**.
> ⑥ **경기 중 지시 자동 원복 (`js/game.js`)** — 비서 제보 [전술 적용]·터치라인 지시가 `S.tactics/S.touch` 에 그대로 저장돼 다음 경기까지 남던 것. `preTacTake(kind)` 로 킥오프 때 스냅샷(`S.preTac`)을 뜨고 `finishMatch` 첫 줄에서 `preTacRestore()` — 엔진(`setTactics/setTouch`)까지 되돌리고, **경기 종료 연출이 세이브로 한 번 더 되돌려 쓰는 경우가 있어 0.4초 뒤 같은 스냅샷을 다시 앉힌다**. 실측 — 경기 중 `allout/left` 로 바꾼 뒤 종료 → **`balanced/normal/standard/balance` 복구 · `S.preTac` 정리**.
> ⑦ **도움·가로채기 (`js/match.js`)** — ① 3판에서 홈 골은 5/5 도움, 원정 골은 **0/5**(구조적 버그: `if (side === 'home' && assister)` + `initRatings()` 가 홈만 만들어 `ratingOf(원정)= null`). ② 수정 — `V138.assistWin 8초`(패스→골), 도움 후보는 **같은 편·득점자 아님·PK 아님**, `ratingOf` 가 없어도 **원정 골에도 도움 이름을 남긴다**(평점 가산은 홈만). ③ 가로채기 — 반경 3.0 · 확률 ×2.45(클램프 0.55). 실측 — **도움 5/9 = 56%**(원정 골 포함, 이전엔 원정 0%) · **경기당 팀 가로채기 7.8 / 4.8**(이전 1.7 / 0.3).
> ⑧ **체력 소모 상향 (`js/game.js`)** — `COND_COST` `W:[5,8] D:[9,12] L:[13,16]` → **`W:[10,12] D:[13,15] L:[17,20]`**, `condCostText()` 를 쓰는 화면·안내는 자동 반영하고 하드코딩 문구 2곳(백과사전 표 · 주석)과 **`mt-*`/`mtx-*` 사전의 옛 숫자 키 6개 언어**도 새 숫자로 교체. 실측 — 리그 1경기 뒤 팀 평균 **−7**(벤치 +16 회복 포함) · 무료 휴식(+4)을 써도 **96 → 89 → 82 → 75 → 68 → 61 → 54 = 6경기 만에 60 미만**.
> ⑨ **이적 협상 1회 + 광고 2회 (`js/game.js`)** — 매물당 기본 **무료 협상 1회**, 그 뒤 버튼이 **`광고 보고 협상 +1 (남은 광고 N/2)`** 로 바뀌어 하루 한도 없는 시청 확인형 광고(`DS.IAP.adWatch`)를 보면 1회 더. **성공해도 광고 협상을 이어 갈 수 있고**(호진 님 요청), 2회까지 쓰면 **`협상 소진` 비활성**. 실측 — `협상 1회` → `광고 보고 협상 +1 (2/2)` → 시청 → `(1/2)` → 2회 소진 → `협상 소진` 비활성.
> ⑩ **스킵 뒤 지난 경기 배너 잔재 (`js/match.js`)** — `v138WipeOverlay()` 신규: `#m-banner`(`.on`·글자)·`#m-cutin`·`#m-wcut`·`#m-goalcard` 클래스/문구 제거 + `goalPop`/`goalVig`/`goalMini`/`matchupFx`/`touchFx`/`fadeFx`/`flagShow`/`cutinHold`/`flash`/`bannerT` 초기화. **`M.start`(킥오프) · `skipToEnd`(스킵 종료) · `endMatch`(종료)** 세 곳에서 호출. 실측 — 스킵 직전 `🔥 극장골!! 강태양 0:0` 배너를 띄운 뒤 스킵 → 배너 off·글자 0·컷인 off → **다음 경기 00' 잔재 0건 · 0:0**.
> ⑪ **순위표 조직력/전력 칩 · 금색 MOM · 별 색 (`js/game.js` · `css/v138.css`)** — 순위표 구단 이름 옆 `조 NN 전 NN`(내 구단은 `chemistry()`/`teamPower()`, AI 는 `buildAwaySquad` 기반 실제 값 · 시즌 캐시). 결과서 선수 평점에 금색 `★ MOM` 배지(+`★ MOM = 이 경기 최우수 선수` 캡션). 유소년 잠재력 별 — `.stars` 금색 `#ffd84d`, 빈 별 `.stars i rgba(255,255,255,.18)`(등급 배지 색은 **정정대로 손대지 않음**). 실측 — 20행 20칩·18가지 값·844/390 넘침 0·MOM 배지 1개.
> ⑫ **검수 `scripts/v138_check.py` — 로컬 58/58 · 10/10 · 13/13 · 9/9 · 8/8 · 5/5 PASS**(절 단위 `ver·tk·scout·fk·orgpow·nat·tac·assist·mom·cond·nego·stale·legend·i18n·contrast·shot`, `live` 로 라이브 md5+동작). 캡처 `preview/v138/`(로컬·라이브 · gitignore) → 보고용 `downloads/v138/`.
> ⑭ **라이브 반영 — 2026-12-09** · 커밋 `eb31804` (`9a07d47` v137 위) · Pages **built** · HTTP **200**
>   · `https://hojin8811-dev.github.io/Dot-soccer/?v=138&b=153`
>   · **라이브 md5 11/11 일치** — index `35a41c5b` · sw `3a4007c0` · manifest `217eee7a` · js/match `9a3e8daf` · js/game `ea00574f` · js/iap `e245317f` · css/v138 `4152759f` · i18n/v138-en `db5d5727` · css/v137 `39c971a1` · css/style `5d78accc` · js/data `acf66489`
>   · **라이브 검수 58/59 PASS** — `ver` 12 · `tk` 7 · `scout` 7 · `orgpow` 5 · `nego` 9 · `nat` 7 · `stale` 6 · `legend` 5 · `i18n` 8 · `contrast` 9(8화면 저대비 0 · 대표팀 복귀 리포트 렌더 확인). 유일한 FAIL 은 초상화 `p523.png` **1회성 503**(GitHub Pages CDN 순간 오류 — 같은 URL 재요청 200×3, 코드 문제 아님).
> ⑬ **바뀐 파일** — 신규 `css/v138.css` · `js/i18n/v138-{en,ja,zhtw,vi,es,pt}.js` · `scripts/v138_check.py`(+`v138_contrast.py`·`v138_smoke.py`·`v138_probe_fk.py`) · `js/game.js` · `js/match.js` · `js/iap.js` · `css/style.css` · `css/v137.css` · `js/i18n/mt-*.js`·`mtx-*.js`(컨디션 숫자) · `index.html`·`sw.js`(`?v=138&b=153` · `CACHE='dot-soccer-v138-20261209-1'` · title/description) · `manifest.webmanifest` · 이 문서. **세이브 형식 추가는 `p.natOut`(선택 필드)과 `S.preTac`(경기 중에만) 둘뿐.**

> **[v137]** 기준 **v137 (`?v=137&b=152`)** — **은퇴식 전용 일러스트 · 고별전 입장 수익 600/500/400원 · 고별전 체력 소모 0 · 영구결번 조건 엄격화 · 오픈 레전드 특별 자리(정원 18명 계산 제외)** (2026-12-09)
> 호진 님 지시(2건) + steering(2건): ① *"은퇴식에 전용 일러스트를 넣고, 844×390에서 전직 직책 선택 버튼까지 잘리지 않게"* ② *"고별전은 체력 소모 0 · 입장 수익은 약 500원대(승 600 · 무 500 · 패 400)"* ③ *(steering)* *"2경기만 뛰고 은퇴해도 무조건 영구결번·동상이 서는 문제 — `e.kind === 'retire'` 조건을 빼고 출전 100경기 또는 5시즌만"* ④ *(steering)* *"오픈 레전드가 정원 18명을 먹어 1명 은퇴해도 꽉 찬 것처럼 보인다 — 특별 자리로 정원 계산에서 제외"*. 작업 기준 `origin/main` = **`5f9e468`(v136)**.
> ① **은퇴식 전용 일러스트 (`assets/story/story-retire.webp` · `js/game.js` `retireModal` · `css/v137.css`)** — `work/retire-art/story-retire-draft.png`(1536×1024)를 기존 `story-*.webp` 규격 **900×600 webp**(85KB, quality 84)로 변환. `STORY_ART.retire` 한 곳에서 경로를 잡고 `retireModal` 이 **좌우 2단**으로 그린다 — 왼쪽 `retire-art`(3:2 · 폭 33%) + 선수 소개(작은 초상화·닉네임·이름·통산 기록·베테랑 태그) + **헌정 한 줄**(`retireDedication(p)` — 포지션 말투로 `몸을 던진 수비의 기둥 — 121경기 · 6시즌, 이제 관중석에서 응원합니다.`), 오른쪽 고별전 카드 + 전직 3종 + 실행 버튼. **실측 844×390** — 일러스트 202×135(3:2 유지, 잘림 0 · `naturalWidth 900`) · 직책 카드 3장 y 122~225 모두 스크롤 없이 보임 · 전직 버튼 y 247~279(시트 안) · **시트 넘침 0(body 291 = scroll 291)** · 가로 넘침 0. **390×844** — 3:2 유지·넘침 0. **7개 언어** — en·ja·zh-TW·vi·es·pt 모두 일러스트 로드·전직 버튼 시트 안(`body 307 = scroll 307`), 새 문구는 ko 원문 + 기존 mt 사전 음차.
>   · **부수 수정** — 결과서 [다음 — 은퇴식]으로 바로 열면 `#modal` 에 `data-report="1"` 이 남아 시트가 **780px·2단(result report) 모드**로 그려지던 문제(v80부터 잠복)를 `retireModal` 진입 시 `removeAttribute('data-report')` 로 정리 → 640px 1단 시트로 뜬다.
> ② **고별전 입장 수익 · 체력 0 (`js/game.js` `finishMatch`)** — `if (kind === 'farewell') { base = 0; }`(금화 지급 없음)는 그대로 두고 **`fwGate = win ? 600 : (draw ? 500 : 400)`** 을 따로 계산해 `reward` 와 `v80.farewell.money`·`r.farewell.money` 에 그대로 넣는다(친선 이벤트 고정 수입이라 `INCOME_K 0.58` 을 걸지 않는다 — 화면 표시액과 실제 금고 증가가 같다). 결과서 카드 줄은 **`구단 헌정 · 입장 수익 | 팬 +420 · 명성 +20 · 500원`**, 은퇴식 모달의 완료 상태는 `팬 +420 · 명성 +20 · 입장 수익 400원`, 구단 로그는 `… 고별전 1:1 — 팬 +420 · 명성 +20 · 입장 수익 500원`. **체력** — `noCond = (kind === 'farewell')` 이면 `condCost = 0` + 선발·교체 `setCond` 건너뛰고 **벤치 회복(+16)도 하지 않는다**(팀 컨디션 delta 0). 결과서 컨디션 줄은 `고별전 — 체력 소모 없음 · 뛴 11명 −0 · 벤치 7명도 그대로`. 시작 전 컨디션 게이트(`COND_GATE`)는 v80부터 고별전 예외 그대로.
> ③ **영구결번 조건 (`js/game.js` `lgLegacyScan`)** — `var legend = e.kind === 'retire' || (e.apps||0) >= 100 || seasons >= 5;` → **`var legend = (e.apps || 0) >= 100 || seasons >= 5;`**(은퇴 종류만으로는 결번하지 않음). '아직 뛰는 선수는 결번하지 않는다'(`p && e.kind !== 'retire'`) 가드는 유지. 실측 — 2경기 은퇴(명예의 전당 헌액) → 결번 0 · 120경기 은퇴 → 결번 1 · 5시즌(출전 30) 은퇴 → 결번 1.
> ④ **오픈 레전드 특별 자리 (`js/game.js`)** — `openLegendN()`·`squadCount()`(전체 − 특별)·`squadCapText()` 신규, **`squadFull()` 을 `squadCount() >= MAX_SQUAD` 로** 바꿔 유소년 승격·이적 영입·IN/OUT·승격식·이적시장·방출 가드가 한 번에 따라온다(`MAX_SQUAD` 직접 비교 잔재 0). 표기는 **`17/18 (+특별 1)`** — 이적시장 선수단 줄, 방출 시트(제목·하단), 정원 가득 시트, 승격식, 클럽 탭 칩(`👑`)이 같은 함수를 쓴다. 방출·정원 정리 목록에서는 오픈 레전드를 빼서 실수로 지우지 않게 했다. 실측 — 기본 18/18 → 영입 후 **19명(18 + 특별 1)**, 정원 가득이면 승격은 정원 시트(기존 가드 유지), **1명 은퇴 → 17/18 (+특별 1) → 유소년 승격 성공(19명 = 18 + 특별)**, 주급 0원 유지.
> ⑤ **검수 `scripts/v137_check.py` — 로컬 92/92 PASS** (`ver` 14 · `retire` 11 · `farewell` 39 · `regress` 9 · `i18n` 9 · `legacy` 8 · `legend` 14 … `DS_ROOT=` 로 서빙 루트, `live` 로 라이브 md5+동작). 핵심 실측 — `?v=137&b=152` · sw `dot-soccer-v137-20261209-1` · story-retire 900×600·85KB · 은퇴식 844×390/390×844 넘침 0 · 고별전 **승 600 · 무 500 · 패 400** 실측(금고 증가 = 표시액) · 개인 체력 18명 변동 0 · 결과서 문구 · 2경기 은퇴 결번 0 · 오픈 레전드 19명/17-18 표기/승격 성공 · 리그 경기는 그대로(체력 감소·보상 2천원대) · 7개 언어 배치 · 콘솔/HTTP 오류 0. 캡처 `preview/v137/`(로컬 · gitignore) — `v137-retire-844x390` · `v137-retire-390x844` · `v137-farewell-result-844x390` · `v137-farewell-card-844x390` · `v137-retire-after-farewell-844x390` · `v137-legend-19`.
> ⑦ **라이브 반영 — 2026-12-09** · 커밋 `3c8f49c` (`5f9e468` v136 위) · Pages **built**
>   · `https://hojin8811-dev.github.io/Dot-soccer/?v=137&b=152`
>   · **라이브 md5 6/6 일치** — index `2fcdbba7` · sw `371efdae` · manifest `9cf1f9ee` · js/game `2ebac223` · css/v137 `e3408882` · assets/story/story-retire `2ddf4980`
>   · **라이브 `scripts/v137_check.py live` 108/108 PASS** — 은퇴식 일러스트 3:2·직책 카드 3장·전직 버튼 시트 안·넘침 0 · 고별전 승600/무500/패400(금고 증가 = 표시액) · 개인 체력 18명 변동 0 · 결과서 문구 · 2경기 은퇴 결번 0 · 오픈 레전드 19명·17/18 표기·승격 성공 · 7개 언어 배치 · 콘솔/HTTP 오류 0
>   · 캡처(`preview/v137/`, `gitignore`) — `v137-retire-844x390` · `v137-retire-390x844` · `v137-farewell-result-844x390` · `v137-farewell-card-844x390` · `v137-retire-after-farewell-844x390` · `v137-legend-19`
> ⑨ **바뀐 파일** — 신규 `assets/story/story-retire.webp` · `css/v137.css` · `scripts/v137_check.py` · `js/game.js`(`STORY_ART.retire`·`retireDedication`·`retireModal` 2단·`finishMatch` `fwGate`/`noCond`·`lgLegacyScan`·`squadCount`/`squadCapText`·QA 훅 `qa.squadCap`/`youthPromote`/`youthSeed`) · `index.html`·`sw.js`(`?v=137&b=152` · `CACHE='dot-soccer-v137-20261209-1'` · title/description · v137.css·이미지 프리캐시) · `manifest.webmanifest`(v137 설명·start_url) · 이 문서. **세이브 형식 변경 없음**(`v80.farewell.money` 는 선택 필드).
>
> **[v136]** 기준 **v136 (`?v=136&b=151`)** — **동(브론즈) 등급 색상을 청동→파랑 · 마이팀 벤치 얼굴 32px · 유소년 1군 승격 시즌 1명 · 유소년 스카우트 오디션을 이적시장과 함께 시즌 2회** — ① 동 등급 색 `#a86a26/#e7c191` → **`#3478c6/#bad6ff`** (전술판 링 `#3b82d6`→`#3478c6`, 등급 배지 그라데이션 3종, 감독·선수 등급 칩) · ② 마이팀 벤치 선수 얼굴 **24px → 32px**(전술판 선발 토큰과 같은 크기, ≤380px 화면 30px)와 벤치 블록 상단 **14px 위로** · ③ `YOUTH_PROMO_MAX` **2 → 1** · ④ 유소년 스카우트 오디션 **5라운드마다(시즌 7회) → 여름 1~4R·겨울 19~22R 창당 1회**(시즌 2회) (2026-12-09)
> 호진 님 지시(4건): ① *"동 등급 색상을 파랑/블루 계열로 바꿔 금(골드) 등급과 확실히 구분되게"* ② *"벤치 원형 토큰 24px → 32px로 키우고, 네모 카드가 상단으로 좀 더 빠질 수 있어 — 844×390·740×360에서 피치+벤치가 넘침/잘림 없이"* ③ *"`YOUTH_PROMO_MAX`를 다시 1로(백과사전 '한 시즌 최대 1명'과 일치)"* ④ *"유소년 컨테스트(스카우트 오디션)도 1년에 2번 이적시장과 같이"*. 작업 기준 `origin/main` = **`c1a3143`(v135)**.
> ① **동 등급 = 파랑 (`js/data.js` · `css/style.css`)** — `RARITY.dong.color '#3478c6'` · `light '#bad6ff'`(금 `#c1911b/#ffe7a4` 불변). 전술판 `.tok.r-dong .ring { border-color:#3478c6 }`(옛 `#b8792f`) · 등급 배지 `.tier.t-dong` 그라데이션 3종(`#9cc8f4→#3a7fc9→#16416f` · `#8fbce8→#3478c6→#123c6a` · 어두운 시트용 `#7fabd6→#2a66ad→#0e3159`) · 다크 시트 글자 `#eaf4ff`. **전수 검색** — 옛 동색 하드코딩(`#a86a26`·`#b8792f`·`#e7c191`·`#cd7f32`)과 rgba 변형은 `data.js`·`style.css` 밖에 없었고(v107 '브론즈' 랭크 색은 별개 시스템이라 그대로), 등급 색은 `DS.RARITY` 한 곳에서 나와 칩·링·배지·감독실이 자동으로 같은 파랑을 쓴다.
> ② **벤치 얼굴 32px (`css/style.css` · `css/v114.css`)** — `.sq-bench .pcard .ph` **24→32px**(테두리 2px, 전술판 선발 링과 동일), `≤420px` 화면 22→32px, `≤380px` 화면 18→**30px**. 벤치 카드 여백을 조금 주고(`#screen-squad .sq-bench { padding: 4px 5px }` · `.pcard { padding: 3px 2px }`) 블록이 위로 올라오게 했고, **740×360처럼 아주 낮은 화면**은 벤치 안쪽 여백(카드 wrap 9→6px·패딩·포지션 알약 11→9px)·`.sq-left` gap 4→2px로 높이를 되찾아 **전술판을 깎지 않았다**(전술판 아래 토큰 이름이 잘리지 않게). 실측 — **844×390**: 얼굴 32px · 벤치 블록 86.5px(상단 y=295.5, v135 309.5보다 14px 위) · 전술판 176.5px · 카드/벤치/문서 넘침 0 · 전술판 맨 아래 이름 282.5 < 전술판 바닥 291.5 · **740×360**: 얼굴 30px · 벤치 67.5px · 전술판 171.5px(오히려 v135 166.5보다 5px 큼) · 이름 280.5 < 282.5 · **915×412**: 얼굴 32px · 전술판 198.5px · 넘침 0.
> ③ **유소년 1군 승격 시즌 1명 (`js/game.js` `YOUTH_PROMO_MAX`)** — v114에 장기 밸런스로 2명이던 것을 **1명으로 되돌린다**(MVP 승격식 + 수동 승격 합산, `doYouthPromote` 한 곳에서 제한). 화면 확인 — `유소년 아카데미` 머리 `승격 0/1` · 버튼 **`1군 승격 (1명 남음)`**. ※ v114 주석의 근거(36세 은퇴 제안·38세 강제 은퇴로 15시즌 실측 정원 18 고착)는 남겨 두었으니, 장기 세이브에서 세대교체가 다시 막히면 이 값부터 본다.
> ④ **유소년 스카우트 오디션 = 이적시장 창 (`js/game.js`)** — 삭제: `S.round % 5 === 0` 게이팅(시즌 7회). 추가: `auditionDue()`(`mktWindow() && a.win !== mktWindowKey()`) · `auditionNextLabel()` · 상태 `v42.audition.win = '시즌_창키'`(여름/겨울 창당 1회, 세이브 호환은 `''` 기본값). **자동 개최**는 리그 경기 뒤 `mktWindow()`가 열려 있고 그 창에서 아직 안 열었을 때 1회(`S.log` '19R 겨울 이적시장 유소년 스카우트 오디션 개최'), **수동 [오디션 열기]** 도 같은 판정. **마감 기간**에는 `오디션은 여름(1~4R)·겨울(19~22R) 이적시장 기간에 열립니다. 다음 오디션은 겨울 이적시장 19~22R.` + 버튼 잠김, 이미 지난 창이면 `이번 여름 이적시장 오디션은 마쳤습니다. 다음 오디션은 …`. 지명 뒤 안내도 '5라운드 뒤' → '다음 오디션은 겨울 이적시장(19~22R)에'.
> ⑤ **검수 `scripts/v136_check.py` — 로컬 74/74 PASS** (`[ver]` 7 · `[rar]` 25 · `[youth]` 4 · `[au]` 11 · `[bench]` 25 · `[reg]` 2, `DS_ONLY=` 로 절 단위 실행). 핵심 실측 — `?v=136&b=151` · sw `dot-soccer-v136-20261209-1` · 동 링 `rgb(52,120,198)` · 금 링·배지 불변 · 명부 등급 배지 동=파랑/금=노랑 · 감독실 동 감독 글자 파랑 · 벤치 얼굴 32px(740만 30px)과 넘침 0 · 여름 창 '오늘 개장' → 후보 3명 → 지명 → 같은 창 재개최 0 → 마감 안내 → 겨울 창 재개장 · 리그 1경기 뒤 자동 개최(`win='1_summer'`)와 2경기째 재추첨 0 · 리그 1경기 완주 · 콘솔/HTTP 오류 0. 캡처 `preview/v136/`(로컬 · gitignore) — `squad-844x390` · `squad-tac` · `squad-deck` · `squad-team` · `squad-740x360` · `squad-915x412` · `roster-grades-844x390` · `mgr-room-844x390` · `youth-promo-844x390` · `youth-audition-{open,cands,closed,winter}-844x390` · `reg-after-match-844x390`.
> ⑦ **라이브 반영 — 2026-12-09** · 커밋 `01bb3ce` (`c1a3143` v135 위) · Pages **built**(54초)
>   · `https://hojin8811-dev.github.io/Dot-soccer/?v=136&b=151`
>   · **라이브 md5 7/7 일치** — index `47263e62` · sw `33fd8e8f` · js/data `acf66489` · js/game `7a6a062c` · css/style `93e5dadf` · css/v114 `c2e4a3ad` · HANDOFF `b20bf89b`
>   · **라이브 `scripts/v136_check.py live` 74/74 PASS** — 동 링 `rgb(52,120,198)` · 금 링/배지 불변 · 명부 배지 동=파랑·금=노랑 · 벤치 얼굴 32px(740만 30px)과 넘침 0 · 여름 창 개장→후보 3명→지명→같은 창 재개최 0→마감 안내→겨울 재개장 · 리그 1경기 완주 · 콘솔/HTTP 오류 0
>   · 캡처(`preview/v136/`, `local-`/`live-` 접두 · gitignore) — `squad-{844x390,740x360,915x412}` · `squad-{tac,deck,team}-844x390` · `roster-grades-844x390` · `mgr-room-844x390` · `youth-promo-844x390` · `youth-audition-{open,cands,closed,winter}-844x390` · `reg-after-match-844x390`
> ⑨ **바뀐 파일** — `js/data.js`(동 색) · `css/style.css`(링·배지·벤치 크기/여백) · `css/v114.css`(벤치 카드 여백·≤380px 블록) · `js/game.js`(`YOUTH_PROMO_MAX`·오디션 창 기준·`audition.win`) · `index.html`·`sw.js`(`?v=136&b=151` · `CACHE='dot-soccer-v136-20261209-1'` · title/description) · `scripts/v136_check.py` 신규 · 이 문서. **세이브 형식은 `v42.audition.win`(없으면 `''` 보정) 하나만 늘었고 경제·전술·경기 수치는 무변경.**
>
> **[v135]** 기준 **v135 (`?v=135&b=150`)** — **정식 오픈 기념 '레전드 수비수' 선물 + 오픈레전드 초상화 700장 보정** — 기간 내 창단한 구단이 로비에 들어오면 **후보 5명(p02·p04·p09·p11·p16) 중 직접 골라 이름을 붙인 CB 1명**(**OVR 73 · 20세 · 주급 0원 명예 계약 · 👑 오픈 레전드**)을 1기기 1회 받는다 · 초상화/썸네일 1,402장의 **흰 테두리(halo)·머리카락 사이 흰 공백·가장자리 잘린 조각** 정리 (2026-12-09)
> 호진 님 지시(2건): ① *"초상화 700장 + head 전체 흰 공백·외곽 테두리·잘린 조각 보정 — 눈 흰자·축구공 흰색·흰 유니폼은 절대 투명화하지 않는다"* ② *"오픈 기념 레전드 수비수(CB) 1명 첫 접속 자동 지급 — 후보 5명 중 택1 · 이름 직접 입력 · CB · OVR 73 · 20세 · 주급 0원(명예 계약) · 👑 오픈 레전드, 2027-01-10 23:59:59까지, 1기기 1회"*. 작업 기준 `origin/main` = **`c3d1497`(v134)**.
> ① **초상화 보정 (`scripts/v135_portraits.py` · `assets/portraits/**`)** — **진단(전수 700장)**: 알파 경계 흰 테두리(rim) **476장 46,141px** · 실루엣이 감싼 순백 공백 **283장 15,734px**(p04 왼쪽 머리카락 사이 294px · p143 공-팔-다리 사이 3,566px · p55 593px …) · 프레임에 붙은 옆 그림 잘린 조각 **19장**. **처리 순서**: ⑴ **fringe** — 알파 경계 2.2px 띠의 밝고 채도 낮은 픽셀만 3.4px 안쪽의 실제 색으로 바꾼다(경계면 알파도 ×0.72) ⑵ **gap** — **프레임 밖에서 '순백(min RGB≥248·채도≤14)'을 따라 번져 닿는 흰 덩어리만** 투명화. 프레임에 닿은 흰색(흰 유니폼·공)은 'frame white' 로 먼저 제외해 번짐을 막았고, 그래도 흰 옷이 물리는 사례가 있어 **head 썸네일은 150px 이하 조각만** 지운다 ⑶ **edge** — 상·하·좌·우 6px 안에 85% 이상 붙어 있고 실루엣과 분리된, 깊이 26px·2,000px 이하 조각만 제거(축구공처럼 흑백 원형은 제외). 육안 검수로 **캐릭터 본인 것 8장(p19 글러브 · p28 흰 옷자락 · p76·p176 공 …)은 KEEP 목록**으로 고정 ⑷ **finalize** — 새 경계 흰 스펙클 제거 후 fringe 한 번 더. **결과**: 초상화 rim **46,141px → 1,108px**(남은 26장은 흰 유니폼 경계라 rim 계측의 오탐) · head **5,982px → 1,187px** · 초상화 1,402장 중 **1,224장 갱신**(178장은 변화 0이라 그대로). **원본 보존 원칙** — 눈 흰자·축구공 흰색·흰 유니폼·흰 양말은 프레임에 닿지 않고 실루엣 안쪽에서 끊겨 있어 손대지 않는다(검수: 후보 5명 + 무작위 24장 + head 12장 전/후 대조, 파손 0).
> ② **오픈 레전드 (`js/v135.js` 신규 · `css/v135.css` 신규 · `js/game.js` 배지 2곳 · `js/i18n/v135-*.js` 6개 언어)** — **기간** `2027-01-10 23:59:59`(Asia/Seoul, `Date.parse('2027-01-10T23:59:59+09:00')`). **지급 조건** 창단을 마친 세이브가 로비에 들어오면 자동 팝업(1.4초 뒤부터 5초 간격으로 최대 6분 확인 — 창단식·브리핑·오프닝·타이틀·경기 중에는 물러난다). **1기기 1회** — `localStorage 'dot-soccer-v135-legend-got'` + 세이브 `S.openLegend` 이중 기록. **UI** — `🎉 정식 오픈 기념 · 레전드 수비수 선물` 시트: head 썸네일 5장 가로 배치(탭 선택, 금테) · **이름 직접 입력**(기본 추천 이름: 강태양·백서준·서리한·윤시우·도재윤, 공백 제거·10자 제한) · 스펙 칩 `CB · OVR 73 · 20세 · 주급 0원 (명예 계약) · 👑 오픈 레전드` · [영입 확정]. **데이터** — `DS.makePlayer({pos:'CB', rarity:'legend', age:20, level:1, s:5, t:5, p:7, trait:'cool'})` 로 **OVR 정확히 73**(22 + (5·0.26+5·0.26+8·0.48)·7.2 + 1.1 + 3.6 = 73.07), `pot 88`. **정원 예외** — 18명이 찬 창단 직후에도 `S.squad.push` 특별 편입(19명), 벤치에 자리가 있으면 벤치에도 넣는다. **주급 0원** — `DS.wageOf` 를 감싸 `p.openLegend || p.freeWage` 면 0을 돌려준다(`totalWage`·이적시장·클럽 화면이 모두 같은 함수를 지나 실지급까지 0 — 검수: 1군 주급 합계 1,000 → 1,000 불변). **얼굴 고정** — `DS.assignGlobalUniquePics` 를 감싸 `p.picLock` 선수의 초상화는 부팅 얼굴 정규화가 바꾸지 않는다(재접속 뒤에도 고른 p11 유지 확인). **배지** — 1군 명단(`rosterHTML`)과 선수 상세(`playerModal`)에 `👑 오픈 레전드` + `주급 0원 · 명예 계약`. **7개 언어** — 새 문구는 ko 원문 + en·ja·zh-TW·vi·es·pt 손번역, 비한국어 **Hangul 0자**(추천 이름도 번역: Taeyang/カン・テヤン/姜太陽 …). **QA 훅** — `DS.game.openLegend`(= `DS.V135`): `state()·canShow()·open()·pick()·claim()·reset()`.
> ③ **검수 `scripts/v135_check.py` — 로컬 54/54 PASS** (`[ver]` 12 · `[img]` 11 · `[uld]` 22 · `[i18n]` 6 · `[reg]` 3, `DS_ONLY=` 로 절 단위 실행). 핵심 실측 — 창단 전 대상 아님 · 로비 자동 팝업 후보 5장 · 고르기 전 [영입 확정] 잠김 · 추천 이름 자동 채움 · `가 나 다…` → `가나다라마바사아자차`(공백 제거·10자) · 영입 확정 뒤 **18 → 19명** · **OVR 73 · CB · 20세 · 주급 0원** · 주급 합계 불변 · 고른 초상화(p11)·이름 유지 · 재접속 뒤 팝업 0 · 명단/상세 👑 배지 · 7개 언어 Hangul 0자 · 리그 1경기 완주 · 콘솔 오류 0. **v134 회귀** — `scripts/v134_check.py` 런타임 절(`sec·ui·season`) **24/24 PASS**(비서 보유 누적 +22% · 실지급 +6% · 시즌 최종전 뒤 결산 우선 · 844×390 넘침 0). 캡처 `preview/v135/`(로컬 · gitignore) — `local-uld-{1-sheet,2-pick,3-name,4-after,5-roster,6-detail}` · `local-i18n-{en,ja,...}` · `local-reg-home`.
> ④ **라이브 반영 — 2026-12-09** · 커밋 `755684d`(기능) → `4db8ece`(head 700장) → `938763d`·`bd740e7`·`9625762`·`f16ff4a`(초상화 p01~p700, 413 회피로 5분할) · Pages **built**
>   · `https://hojin8811-dev.github.io/Dot-soccer/?v=135&b=150`
>   · **라이브 md5 18/18 일치** — index · sw · js/game · js/v135 · css/v135 · i18n/v135-en · 초상화 p02·p04·p09·p11·p16·p700 · head p02·p04·p09·p11·p16·p700
>   · **라이브 `scripts/v135_check.py live` 38/38 PASS** — 창단 전 대상 아님 · 로비 자동 팝업 5장 · 이름 공백 제거/10자 · 18→19명 편입 · OVR 73 · 주급 0원 · 재접속 뒤 팝업 0·초상화 유지 · 명단/상세 👑 배지 · 7개 언어 Hangul 0자 · 리그 1경기 완주 · 콘솔/HTTP 오류 0
>   · **v134 회귀 라이브 33/33 PASS** (`scripts/v134_check.py live` · `sec·ui·season`) — 비서 보유 누적 +22% · 실지급 +6% · 시즌 최종전 뒤 결산 우선 · 844×390 넘침 0
>   · 캡처(`preview/v135/`, `local-`/`live-` 접두 · gitignore) — `local-uld-{1-sheet,2-pick,3-name,4-after,5-roster,6-detail}` · `local-i18n-*` · `local-reg-home` · `live-{sheet,after,detail,row}`
> ⑤ **바뀐 파일** — 신규 `js/v135.js`·`css/v135.css`·`js/i18n/v135-{en,ja,zhtw,vi,es,pt}.js`·`scripts/v135_portraits.py`·`scripts/v135_check.py` · `js/game.js`(명단·상세 👑 배지와 주급 0원 줄 · 정원 표시 19/19) · `assets/portraits/*.png` 700장 + `assets/portraits/head/*.png` 700장 중 1,224장 · `index.html`·`sw.js`(`?v=135&b=150` · `CACHE='dot-soccer-v135-20261209-1'` · v135 프리캐시) · 이 문서. **세이브 형식·경제·전술·감독 수치 무변경**(`S.openLegend` 는 없으면 보정되는 선택 필드).
>
> **[v134]** 기준 **v134 (`?v=134&b=149`)** — **비서 보유 보너스 · 포메이션/성향 밸런스 · 시즌 결산 UI 패치** — 유료 스페셜 비서 **보유 1명당 경기 수익 +2% · 경기 EXP +2% 누적**(11명 전부 = +22%/+22%, 장착 비서 효과와 별개) · 포메·성향 조합 **승점 격차 완화**(16라운드 같은 조건 실측 최고 32점 vs 최저 8점 → 33점 vs 15점, 38라운드 시즌 30~58점) · **시즌 최종전 직후 비서 보고가 결산 시트를 덮던 겹침** 수정 (2026-12-09)
> 호진 님 지시(3건): ① *"유료 비서 보유 1명당 경기 수익 +2% · 경기 EXP +2% 누적"* ② *"포메·성향 조합 승점 격차가 과도한 원인을 확인하고 계수를 조정해 극단적 1강·1약 없이 경쟁 가능한 범위로"* ③ *"시즌 최종전 직후 비서 보고가 결산 창을 가리는 UI 겹침 수정"*. 작업 기준 `origin/main` = **`969a604`(v133)**.
>
> ① **비서 보유 누적 보너스 (`js/game.js` `SEC_OWN_PER`·`secOwnBonus`·`secSubV` · `js/iap.js` `secOwnInfo`)** — 장착(모신) 비서 1명의 기존 효과(공통 **경기 수익 +5%** + 개성 1줄)는 그대로 두고, `DS.SECRETARIES` 중 `premium === true` 11명을 **`iapOwns(id)` 로 보유한 수**만큼 **경기 수익 +2% · 경기 EXP +2%** 를 상시 더한다. 실제 지급 경로는 `secSubV()` 하나라 — 경기 수입은 `v42Income`(매치데이·스폰서), 경기 EXP 는 `awardMatchExp` 의 `mult` 가 같은 함수를 읽으므로 **화면·설명·실지급이 자동으로 같은 값**을 본다. 검수 실측: 보유 0명 수익 보너스 0 → 3명 **+6%**(실제 `v42Income` 2,380 → 2,523 = ×1.0601) → 한하늘 장착 시 수익 **0.11**(공통 5% + 누적 6%) · EXP **0.12**(개성 6% + 누적 6%) → 11명 **+22%**(한하늘 장착 시 수익 0.27 · EXP 0.28). 실경기 1경기에서 선수 EXP 합 **4,123** 지급 확인.
>   · **화면** — 비서실 시트(`secOwnHTML`)와 상점 **스페셜 비서** 탭 상단(`secOwnInfo`)이 같은 줄을 쓴다: **`보유 / 3·11명 · 경기 수익 +6% · 경기 EXP +6% · 상시`** + 한 줄 안내(1명당 +2%, 장착 효과와 별개). 0/11 · 3/11 · 11/11 세 상태 844×390 실측, 넘침 0. 백과사전 [비서] 섹션에 `비서 보유 누적 보너스 (v134)` 줄 추가.
> ② **포메이션·감독 성향 격차 완화 (`js/data.js` · `js/match.js`)** — **원인 진단(실측)**: 같은 스쿼드(평균 OVR 58.1~59.3 — 대형별 편차 1.2 이하라 스쿼드 문제가 아님)·**같은 38라운드 일정·라운드별 고정 난수**로 8조합을 실엔진 90분으로 돌림(`scripts/v134_sweep.py`). v133 기준 16라운드 — 4-2-3-1 균형 **32점**(xG +1.08/경기) vs 4-4-2D 역습 **13점** vs 5-3-2 역습 **8점**(슛 40:96 · xG 5.8:22.7). 원인 4가지: ⑴ `TACTIC_STYLES.counter` 가 라인 −6·압박 −6·fwStay 8 로 **골문 앞까지 내려앉아** 공격 물량(슛 2.5/경기)과 수비 억제를 둘 다 잃었다. ⑵ `muBlockK`(블록 xG 감소)가 **대형 특성 `sit >= 1.2`** 에만 걸려 있어, 4-4-2(sit 0.6)·4-1-4-1(0.5)에 질식 역습을 얹으면 **내려앉아도 이득이 0** — 내려앉는 값만 치렀다. ⑶ `muAxis('counter')`(전환 창 연장·스루패스 가산·역습 xG)가 같은 `sit` 조건이라 **성향이 counter 여도 대형이 5백이 아니면 역습 보정이 전부 꺼졌다**. ⑷ 변형(D/W)이 가족 특성을 그대로 써서 **수비형으로 바꿔도 수비가 그대로**였고(D 변형은 라인만 −4 내려 공격만 손해), 4-2-3-1 은 wing·space·siege·build 를 모두 가진 **1강**이었다.
>   · **계수 조정** — ⑴ `counter`: press −6→**+4** · line −6→**+6** · width −4→−2 · tempo 2→4 · counterPress 0→**1** · supportGap 10.2→8.8 · maxPass 62→46 · shortBias −0.6→0.5 · longBias 0.9→0.1 · throughBias 1.9→1.75 · crossBias 0.8→1.0 · shootBias 1.2→1.05 · fwStay 8→**2** · blockBank 10.6→**12.6** · longBallAfterWin 0.55→0.45 (질식 = **중블록**으로 바로 세움, 성격은 스루패스·전환으로 유지) ⑵ `muBlockK` 에 **성향 인정**(`styleSitK`: counter 1.25 · direct 0.5) + fitK 하한 0.6 ⑶ `muBoot` 에서 성향이 counter 면 **역습 축 {counter: 0.75}** 를 대형과 무관하게 부여 ⑷ `v60Metrics` D 변형 라인 −4→**−2**·압박 −5→−3, `muTraitsOf` 가 변형을 반영(**D**: 측면 +0.25 · 중앙 +0.20 · 두 줄 +0.20 · lineH −0.30 / **W**: wing·wideFwd +0.20) ⑸ `MU_TRAITS` 4-2-3-1 centerDef 2.0→1.7 · siege/build 1.4→1.2, 5-3-2 lineH 0→0.5 · sit 1.5→1.4 · siege 0→0.3, 4-1-4-1 centerDef 1.0→1.3 ⑹ `matchupOf` 축 완화(wing 1.2→1.0 · 1.0→0.85, space 1.0→0.8 · 0.5→0.4, counter 1.6→1.2 · 1.2→0.9, siege −1.8→−1.0) ⑺ `V74` K 5.4→4.8 · cap 13→**8.5** · capDown 7→5 (OVR 5 차이는 여전히 전술로 덮인다).
>   · **실측(수정 후 · 같은 조건)** — 16라운드: 4-2-3-1 균형 **33**(31:15 · 슛 101:56 · xG 24.3:11.4) · 3-5-2 게겐 **29** · 4-2-3-1W 게겐 **27** · **4-4-2D 역습 25**(21:16 · 슛 55:83 · xG 17.0:16.6) · 5-3-2 역습 **19** · 4-3-3W 윙 18 · 4-1-4-1D 역습 18 · 티키타카 15 → **최고 33점 vs 최저 15점**(v133 32 vs 8 · 질식 역습 조합 13·8). 38라운드 시즌: 4-2-3-1 균형 **58점**(xG +0.29/경기) · 4-2-3-1W 게겐 **54** · **4-4-2D 역습 47**(0.03) · 4-1-4-1D 역습 36(−0.24) · 4-2-3-1W 티키 33(−0.29) · **5-3-2 역습 30**(−0.83). 전 조합이 **0.79~1.53점/경기** 범위로 들어와 같은 리그에서 경쟁 가능(이전 질식 역습 조합 0.5점/경기·xG −0.66). 남은 최약 5-3-2 는 '5백 역습' 대형 자체의 공격 물량 한계로 다음 판 후보.
> ③ **시즌 결산 UI 겹침 (`js/game.js` `openSeasonReview`·`closeModal`·`secShowBrief`)** — **원인**: 비서 보고 무대 `#m-sec` 가 `#modal` 보다 위 z-index 라, 최종전 결과서를 닫을 때 결산 시트(`openSeasonReview`)가 열려도 그 전 라운드의 비서 보고 무대가 DOM 에 `on` 으로 남아 있으면 **결산이 그 아래 깔려 '확인'을 한 번 눌러야** 보였다(v132 캡처 `local-v132-season-review-844x390` — 37라운드 보고 카드가 시즌 결산을 덮음). **수정**: ⑴ `openSeasonReview` 진입 시 `S.seasonOver` 면 `secBriefMark()` + `secClose()` 로 무대를 먼저 내린다 ⑵ 결과서를 닫는 `closeModal` 에서 `S.seasonOver` 면 홈으로 가기 전에 `secClose()` ⑶ `secShowBrief` 는 `S.seasonOver` 면 아예 열지 않는다. **전후 재현**: v133 game.js 로 같은 시나리오를 돌리면 `secOn: true` + 결산 가림(`FAIL`), v134 는 `secOn: false` + 결산 표시(`PASS`).
> ④ **검수 `scripts/v134_check.py` — 로컬 72/72 PASS** (`[ver]` 32 · `[sec]` 17 · `[ui]` 5 · `[i18n]` 7 · `[bal]` 12 · `[season]` 6 · 절별 합계, `DS_ONLY=` 로 절 단위 실행). 실측 요약 — 보유 0/3/11명 계수(0 → 0.06 → 0.22, 한하늘 장착 시 0.11/0.27) · 실제 `v42Income` ×1.0601 · 실경기 EXP 4,123 지급 · 비서실·상점 세 상태 문구 · 7개 언어(ko 원문 + en·ja·zh-TW·vi·es·pt) 새 문구 **Hangul 0자** · 밸런스 계수 정적 확인 + 대형별 상성(대 4-2-3-1) −0.52~+0.70 · 844×390 넘침 0 · 시즌 최종전 → 결산 우선(겹침 0) · 콘솔/HTTP 오류 0. **v133 회귀** — `scripts/v133_check.py` 런타임 절(`econ·gold·bank·rank·cond·adv`) **52/52 PASS**(INCOME_K 0.58 · 금화 4단계 · 광고 500 · 파산 보호/재도전 · 순위표 8열 · 오프시즌 90 · 하프타임 하단 버튼). **밸런스 계측** — `scripts/v134_sweep.py`(같은 스쿼드·같은 일정·라운드별 고정 난수 · `DS_ROUNDS=` · `DS_COMBOS=`). 캡처 `preview/v134/` — `sec-room-0/3-844x390` · `shop-sec-11-844x390` · `season-review-844x390` · `season-review-priority-844x390`.
> ⑥ **라이브 반영 — 2026-12-09** · 기능 커밋 `0a15c99` (`969a604` v133 위) · Pages **built**
>   · `https://hojin8811-dev.github.io/Dot-soccer/?v=134&b=149`
>   · **라이브 md5 9/9 일치** — index `ed2324fe` · sw `df717d46` · manifest `462af120` · js/game `de312407` · js/data `02e796a2` · js/match `47b4e7b1` · js/iap `84091dec` · js/i18n `e099e891` · js/i18n/v134-en `de916f87`
>   · **라이브 `scripts/v134_check.py live` 81/81 PASS** — 보유 0/3/11명 계수와 실제 `v42Income` ×1.0601 · 비서실·상점 문구 3상태 · 7개 언어 Hangul 0자 · 밸런스 계수·대형별 상성 · 시즌 최종전 뒤 결산 우선(겹침 0) · 844×390 넘침 0 · 콘솔/HTTP 오류 0
>   · 캡처(`preview/v134/`, `local-`/`live-` 접두 · gitignore) — `sec-room-0-844x390` · `sec-room-3-844x390` · `shop-sec-11-844x390` · `season-review-844x390` · `season-review-priority-844x390`
> ⑤ **바뀐 파일** — `js/game.js`(보유 보너스 상수·계산·`secSubV` 합산 · 비서실/백과사전 문구 · 결산-비서 무대 순서 · `qa.secOwn`/`secOwnLine`) · `js/iap.js`(`secOwnInfo` · 상점 스페셜 비서 탭 보유 보너스 줄) · `js/data.js`(질식 역습 성향 · D 변형 지표 · 변형별 상성 특성 · 4-2-3-1/5-3-2/4-1-4-1 특성 · 상성 축) · `js/match.js`(`V74` 상한·계수 · `styleSitK`/`muBlockK` · 역습 축 부여) · `js/i18n.js`(TITLES 7개 언어) · 신규 `js/i18n/v134-{en,ja,zhtw,vi,es,pt}.js` · 신규 `scripts/v134_check.py`·`scripts/v134_sweep.py` · `index.html`·`sw.js`(`?v=134&b=149` · `CACHE='dot-soccer-v134-20261209-1'` · v134 사전 프리캐시) · `manifest.webmanifest` · 이 문서. **세이브 형식·상품 가격·경제 수치(INCOME_K·금화·광고)·전술 카드·감독 수치 무변경**(비서 누적 보너스·포메이션/성향 계수만).
>
> **[v133]** 기준 **v133 (`?v=133&b=148`)** — **경제·금화·파산 패치 + 단단 제보 QA 4건** — 시즌 흑자 절반(`INCOME_K` 0.75 → **0.58**, 실측 +33,806 → +16,810) · 금화 충전 팩 2배 이상(1,200→**10,000** · 3,300→**35,000** · 5,500→**70,000** · 9,900→**150,000**, 가격 유지) · 보상형 광고 금화 **500**(하루 3회 = 1,500) · **1~3시즌 파산 보호 / 4시즌부터 실제 파산** · 리그 순위표 **승·무·패 열** · 하프타임 교체창 **하단 버튼 고정** · **U-18 득점 폭주 완화**(38경기 득점왕 75 → 17~24골) · **오프시즌 컨디션 회복 +45·최저 90** (2026-12-09)
> 호진 님 확정: ① *"시즌 흑자를 절반 수준으로"* ② *"현질 금화 팩을 2배 이상으로"* ③ *"보상형 광고 금화는 500"* (steering으로 400→500) ④ *"3시즌까지 파산 보호 · 4시즌부터 파산"* ⑤ *"단단 제보 QA 4건도 이번 패치에 합류"*(하프타임 하단 버튼 가림 · U-18 득점 폭주 · 순위표 승/무/패 · 오프시즌 회복).
>
> ① **시즌 흑자 절반 (`js/game.js` `INCOME_K`)** — 0.75 → **0.58**. 지시값 0.62로 먼저 실측하니 +33,806 → +20,783(61.7%)이었고, 주급(시즌 41,040)이 K와 무관한 고정 지출이라 **흑자는 K에 비례해 줄지 않는다** → `0.75X−41,040=33,706 → X=99,661` · `0.58X−41,040=16,853` 로 계산해 **0.58이 정확히 절반**임을 확인하고 사용자와 합의해 0.58로 확정. 실측(새 구단 · 1부 · 주급 1,080 · 승률 45% · 15시즌): **k=0.75 평균 +33,806 → k=0.58 평균 +16,810(49.7%)**, 1~3시즌 +15,782/+16,324/+17,527(무과금 굴림 가능), 주급 +5%/시즌 상승 시나리오도 6시즌까지 흑자, 15시즌 최저 +14,558(파산 없음). 레전드 감독 65,000은 2시즌 이상 모아야 해 과금·플레이 동기 유지. 백과사전 수입 문구 `×0.75 → ×0.62 → ×0.58` 정합.
> ② **금화 충전 팩 2배 이상 (`js/iap.js` `GOLD_PACKS`)** — 가격 그대로, 지급만 상향: `gold_1200` 5,000→**10,000**(×2.00) · `gold_3300` 15,000→**35,000**(×2.33) · `gold_5500` 30,000→**70,000**(×2.33) · `gold_9900` 65,000→**150,000**(×2.31). 상점 카드 막대 기준도 65,000 하드코딩 → **최대 팩(150,000) 기준**으로 바꿔 7/23/47/100% 로 비례. 다른 탭·문구에 남은 옛 수치 0(상점 textContent 실측).
> ③ **보상형 광고 금화 500 (`js/iap.js` `REWARD_DEFS`)** — 1,000 → **500**(하루 3회 = 1,500), `line` 문구도 500으로. 금화 지원금 시트(로비 → 금화 칩)가 `adGoldAmt()` 로 코드 값을 그대로 읽어 화면·문구가 함께 움직인다(실측 '500' · '1,000' 0).
> ④ **파산 보호 / 파산 (`js/game.js` · `css/v133.css` · `js/i18n/v133-*.js`)** — 새 상태 `S.bankruptStreak`(기본 0 · 로드 시 보정). 리그 경기에서 주급 미지급(`wageOut.short > 0`)이면 +1, 전액 지급이면 0. 1~2회는 토스트 `자금 부족 · 주급 미지급 (-{x}원) — 파산 위기 {n}/3`, **3회째**는 결과서를 닫을 때 파산 시트가 뜬다(결과서·결산을 덮지 않게 순서를 미룸 · 앱을 껐다 켜도 `S.bankruptPending` 으로 다시 뜬다). ⑴ **1~3시즌**: `🛟 초보 구단주 파산 보호 (3시즌까지)` — [구단 이어가기] → 긴급 구제 지원금 **+1,500 금화** + 위기 0. ⑵ **4시즌부터**: `💥 구단 파산` — [새 구단으로 재도전]만(지금 슬롯만 리셋 · 다른 슬롯 구단 유지 · S1 0R 18명 7,200금화). 7개 언어(ko 원문 + en·ja·zh-TW·vi·es·pt 손번역 `js/i18n/v133-*.js`), 백과사전에 '파산 보호(v133)'·'보상형 광고 금화' 줄 추가. (`금화` 키가 mt 사전에서 'goldfinch'(새 이름)로 번역되던 것도 v133 사전에서 'gold'로 바로잡았다.)
> ⑤ **리그 순위표 승·무·패 열 (`js/game.js` renderHome · `css/v133.css`)** — `#, 구단, 경기, 승, 무, 패, 득실, 승점` 8열(경력 표와 같은 i18n 키 '승/무/패' 사용). `td.wd` + `tabular-nums` + 420px 이하 폰트 축소로 844×390·390×844 모두 넘침 0(실측 표 scrollWidth = clientWidth, 문서 390px).
> ⑥ **하프타임 교체창 하단 버튼 고정 (`css/style.css` · `js/game.js`)** — `.adv-panel` 을 세로 flex(max-height 94% · overflow hidden)로 바꾸고 본문만 `.adv-scroll`(overflow-y auto)로 감쌌다. 교체 완료 카드가 3장 쌓여도 `.adv-foot`([그대로 후반 시작]·[직접 선수 교체 열기])는 패널 아래에 고정. 실측 844×390 — 교체 3건 뒤 버튼 top 342/bottom 372(뷰포트 390) · `elementFromPoint` = 버튼(가림 없음) · 클릭 가능. 390×844 는 세로 회전 안내가 덮지만 버튼은 패널·화면 안.
> ⑦ **U-18 득점 폭주 완화 (`js/data.js` `reserveGoals`·`reserveMatch` · `js/game.js` `simAcademyRound`·`aiAcademyScorer`)** — ⑴ 팀 득점 기대 1.35→1.05·지수 1.9→1.55·상한 4.2→3.0(경기 최대 4골) ⑵ 2군 등록 유망주 몫 제한 — 팀 득점의 35%(1명)~61%(3명)~72%(6명+)만 등록 선수에게 배분, 나머지는 '아카데미 잔여 인원' ⑶ AI 골을 slot 0 이 독식하던 것을 4명 풀 가중 추첨(45/25/20/10%) ⑷ AI 팀 득점도 2.4→1.9·상한 4. 실측 38경기 — **AI 득점왕 17~21골 · 우리 유망주 포함 18~28골**(이전 75골), 리그 팀 득점 34~65.
> ⑧ **오프시즌 컨디션 회복 (`js/game.js` `newSeason`)** — `teamCond(4×lgBuff + 16)` → **`+45`**, 그리고 회복 뒤에도 90 미만인 선수는 90까지 채운다. 실측 — 전 선수 20에서 시작해 새 시즌 전환 후 **최저 90 · 평균 90**(이전 +20 수준).
> ⑨ **검수 `scripts/v133_check.py` — 로컬 100/100 PASS** (`[ver]` 32 · `[econ]` 11 · `[gold]` 11 · `[ad]` 7 · `[bank]` 15 · `[rank]` 5 · `[u18]` 7 · `[cond]` 3 · `[adv]` 7 · `[ui]` 2 · 절별 실행 합계, `DS_ONLY=` 로 절 단위 실행). 핵심 실측 — 금화 4단계 카드·막대·옛 수치 0 / 광고 500 / 파산 보호 +1,500·위기 0·실제 경기 주급 미지급 시 위기 1/3·전액 지급 시 0 복귀 / 재도전 후 S1 0R 18명 7,200 / 순위표 8열·두 뷰포트 넘침 0 / U-18 15~28골 / 오프시즌 최저 90 / 하프타임 버튼 가림 0 / 844·740·390 넘침 0 · 콘솔/HTTP 오류 0. 캡처 `preview/v133/`(로컬 · gitignore) — `local-gold-shop-{844x390,390x844}` · `local-ad-500-844x390` · `local-bank-protect-844x390` · `local-bank-bankrupt-844x390` · `local-rank-{844x390,390x844}` · `local-adv-half-{844x390,390x844}` · `local-lobby-{844x390,740x360,390x844}`.
> ⑪ **라이브 반영 — 2026-12-09** · 기능 커밋 `57545ff` (`ce0146a` v132 위) · Pages **built**
>   · `https://hojin8811-dev.github.io/Dot-soccer/?v=133&b=148`
>   · **라이브 md5 9/9 일치** — index · sw · manifest · css/v133 · js/game · js/data · js/iap · js/i18n · js/i18n/v133-en
>   · **라이브 `scripts/v133_check.py live` 100/100 PASS** — 금화 4단계(10,000/35,000/70,000/150,000)·가격 유지·옛 수치 0, 광고 500, 파산 보호 +1,500·위기 0·재도전 S1 0R(18명·7,200), 실제 경기 주급 미지급 위기 1/3 → 전액 지급 0 복귀, 순위표 8열 넘침 0, U-18 득점왕 21/26골, 오프시즌 최저 90, 하프타임 교체 3건 뒤 버튼 가림 0, 844×390·740×360·390×844 넘침 0 · 콘솔/HTTP 오류 0
>   · 캡처(`preview/v133/`, `local-`/`live-` 접두 · gitignore) — `gold-shop-{844x390,390x844}` · `ad-500-844x390` · `bank-protect-844x390` · `bank-bankrupt-844x390` · `rank-{844x390,390x844}` · `adv-half-{844x390,390x844}` · `lobby-{844x390,740x360,390x844}`. 세로(390×844)는 이 게임이 **가로 전용**이라 '가로로 돌려 주세요' 안내가 뜨며, 세로 레이아웃은 DOM 실측(표 scrollWidth=clientWidth · 문서 폭 390)으로 확인했다.
> ⑩ **바뀐 파일** — `js/game.js`(INCOME_K·파산 상수/시트/액션/로드 보정·순위표 열·오프시즌 회복·AI 2군 득점자·qa `econSim`/`bankSet`/`bankSheet`/`bankState`/`u18sim`·백과사전 3줄) · `js/data.js`(`reserveGoals`·`reserveMatch` 배분) · `js/iap.js`(금화 팩·막대 기준·광고 500) · `css/style.css`(`.adv-panel`/`.adv-scroll`/`.adv-foot`) · 신규 `css/v133.css` · `js/i18n.js`(TITLES 7개 언어) · 신규 `js/i18n/v133-{en,ja,zhtw,vi,es,pt}.js` · 신규 `scripts/v133_check.py` · `index.html`·`sw.js`(`?v=133&b=148` · `CACHE='dot-soccer-v133-20261209-1'` · v133.css·v133 사전 프리캐시) · `manifest.webmanifest` · 이 문서. **세이브 형식·상품 가격·전술 카드·감독 수치 무변경**(금화 지급량·광고 보상·INCOME_K·2군 득점식만 변경). `S.bankruptStreak`/`S.bankruptPending` 은 로드 시 보정되므로 옛 세이브 그대로 이어진다.

> **[v132]** 기준 **v132 (`?v=132&b=147`)** — **1시즌 실전 시뮬 점검 패치** — 빠른 진행(스킵) 하프타임 시트 정리 · 33세+ 시즌 전환 노쇠 완만화(OVR −9~−11 → −1~2) · 시즌 결산 '새 시즌 지급 예정'에 승격·시상식 보너스 포함 · 수석코치 '슈팅 X:Y로 앞섰지만' 오문 수정 · v130 xG 체력 계수 중복 제거 · 표시 xG 정규화(골 = xG×0.66~0.71 → xG ≈ 골) · 질식 역습(counter) 성향이 죽은 성향이던 계수 완화 (2026-12-09)
> 호진 님 지시: *"《꼬마일레븐》 최신 main(v131) 기준으로 실제 1시즌 풀 플레이 시뮬을 돌려 밸런스·버그를 찾아내고, 명백한 버그·망가진 밸런스 구멍을 v132(`?v=132&b=147`)로 패치·검수·라이브 배포"* — 실제 브라우저(Playwright)로 새 게임(동 감독·2부) 38R + FA컵 + 결산 → 시즌2 전환까지 완주하고, 엔진 배치(감독 등급·1부 표본·포메이션)로 수치를 대조했다.
>
> ① **빠른 진행(스킵) 하프타임 시트 정리 (`js/match.js` · `js/game.js`)** — `DS.Match.skipToEnd()` 가 도는 동안 `cfg.onHalftime` 이 **하프타임 팀 토크 시트**를 열어 결과서와 겹쳤고, 결과서를 닫으면 그 시트가 **되살아나는** 경우까지 있었다(실측: 스킵 직후 `#modal` = '🎙 하프타임 팀 토크'). → 스킵 중 `skipUI` 플래그(`M.isSkipUI()`)를 세우고 ⑴ `onHalftime` 은 팀 토크를 '건너뛰기'로 처리해 시트를 열지 않으며 ⑵ `finishMatch` 진입 시 남은 `#modal`·`#m-overlay` 를 먼저 닫는다. 실측 — 스킵 3프레임 모두 결과서만, 닫은 뒤 남은 시트 0·홈 복귀.
> ② **33세+ 시즌 전환 노쇠 완만화 (`js/data.js` `DS.veteranSeasonAging`)** — v88이 "두 시즌에 OVR −10"을 막으려고 스피드·파워를 **정수 −1/−2** 로 고정했는데, OVR(`rawRating`)은 ×7.2 스케일이라 실효 손실이 **−3(30~34) / −9(35+)** 였고, 여기에 경기당 노쇠 틱(−1.1~1.9)이 더해져 **34세 주전이 한 시즌에 OVR 62→51(−11)** 로 사라졌다(백과사전 표기 '시즌 −1.1~1.9'와 5~6배 불일치). → `declineSoft`(소수 누적 f*)로 바꿔 시즌 전환 손실을 **−0.18(33~34) / −0.30(35+)** 스탯 = **OVR −1~2** 로 맞췄다. 실측(같은 선수): 34세 62→61 · 35세 56→55 · 36세 56→54 · 37세 56→54. 경기당 틱(0.050~0.075)과 지구력·몸싸움 확률 하락은 그대로. 백과사전 노쇠 줄도 *"경기마다 0.050~0.075 + 시즌 전환 피지컬(합계 시즌 −2~3 OVR)"* 로 실제와 맞췄다.
> ③ **노화 리포트 표기 (`js/data.js`)** — '노련미' 칸이 **누적치**(`p.vet.b`)를 그대로 적어 한 시즌에 `자리선정 +16` 처럼 보였다(실제 이번 시즌 증가분은 +2~3). 이번 시즌 **증가분**만 적는다(실측 +1~+5).
> ④ **시즌 결산 '새 시즌 지급 예정' 정합 (`js/game.js` `openSeasonReview`)** — 승격 보너스(`cash(50,000)` = **37,500**)와 시상식 보너스가 새 시즌 시작에 함께 입금되는데 결산 재정 블록에는 **리그 상금·보드진·U-18만** 적혀, 승격 시 표시(+11,200)와 실제 입금(+48,700)이 3.7만 원 어긋났다. → `승격 보너스`·`시상식 보너스` 줄을 따로 넣고 합계에 포함(실측: 표시 +52,550 = 실제 입금 +52,550, 승격 시나리오 +37,500 행 확인).
> ⑤ **수석코치 한 줄 문구 (`js/game.js` `coachOneLine`)** — xG 우위 문장이 `'xG 0.9:0.4 · 슈팅 2:5로 앞섰지만 1골'` 처럼 **슈팅이 뒤진 경기에도 '앞섰지만'** 을 붙였다(문장이 슈팅 수치에 붙어 읽힘). → `'xG 0.9:0.4로 기회는 앞섰지만 1골 · 슈팅 2:5'` 로 xG 쪽에 붙이고 슈팅은 사실대로 뒤에 적는다(합성 리포트 3종 검수 PASS).
> ⑥ **v130 xG 체력 계수 중복 (`js/match.js`)** — 같은 줄이 두 번 있어 `xg *= stamK(p)` 가 **두 번** 곱해졌다(주황 0.81·빨강 0.64 — 설계 −10%/−20%의 두 배). 한 번만 적용.
> ⑦ **표시 xG 정규화 (`js/match.js` `countShot`)** — v130이 득점대를 올리려고 xG 자체에 `V130.xgK 1.55`를 곱했는데, 실제 골 추첨은 상한(0.66)·블록·GK 선방을 거치며 그보다 낮게 떨어진다 → 1시즌 실측 **골 = 표시 xG × 0.66~0.71** ('xG 3.1 : 0.0 · 0골' 같은 결과서가 반복). **표시 누적만** 1.55로 나눠(득점 확률·밸런스 무변경) 슛맵·상세 결과서까지 같은 스케일(`shot.xgShown`)로 맞췄다. 실측 12경기 — 표시 xG 17.2 vs 골 23(0.75), 경기당 xG 1.43.
> ⑧ **질식 역습(counter) 성향 완화 (`js/data.js` `TACTIC_STYLES.counter`)** — 같은 스쿼드 8경기 실측에서 counter 감독이 **슛 12:69 · xG 3.1:12.9 · 점유 38%**(균형 30:28·5.8:5.6)로 사실상 죽은 성향이었다(뒤 라인이 골문 앞까지 내려앉고 최전방과 27단위 벌어져 탈취 후 연결 없음). 은급 감독(m10 오달수)이 동급(m01)보다 훨씬 나빴다 — **유료 감독이 함정**. → `press/line −10 → −6`, `width −8 → −4`, `fwStay 15 → 8`, `blockBank 8.2 → 10.6`, `supportGap 11.5 → 10.2`(역습 성격은 `longBallAfterWin 0.55` 로 유지). 실측 16경기 — m10 슛 51:89·xG 14.8:22.2(이전 17:53·3.3:13.3), 점유 43%. **m02(4-1-4-1D)는 여전히 약하다**(28:120·10:33) — 대형(D 변형) 자체가 약한 문제로 ⑫에 남긴다.
> ⑨ **1시즌 실전 시뮬 실측 (새 게임 동 감독 · 2부 · 실엔진 90분)** — 검수 하네스 [season] 이 38R + FA컵 + 결산 + 시즌2 1R을 매번 완주(약 3분). v132 코드로 3회, v131 코드로 2회 돌린 결과:
>   · **v132 1회차** 23승 4무 11패 · 67득 33실 · **승점 73 · 2부 1위 → 승격** (FA컵 32강 0:1) — 금화 7,200 → 31,439 → 새 시즌 **+52,550**(상금 6,000 · 보드진 2,600 · U-18 2,600 · **승격 37,500** · 시상식 3,850) → 시즌2 1부 0R 83,989. 평균 1.76득/0.87실 · xG 1.37/경기.
>   · **v132 2~5회차** 11승 10무 17패(30:45 · 43점 · 15위) · 10승 9무 19패(32:49 · 39점 · 18위) · 8승 12무 18패(31:47 · 36점 · 19위) · 10승 6무 22패(29:55 · 36점 · 20위) · (라이브 검수) 14승 4무 21패(33:54 · 46점) — **참사형 시즌**의 공통점은 xG 0.6~0.8/경기(찬스 자체가 없음).
>   · **공통** NaN 0 · 금화 음수 0 · 킥오프 게이트 막힘 0 · 세이브/로드 불일치 0(6R마다 새로고침 대조) · 30 미만 컨디션 0회 · 시즌2 이월(나이 +1 · 통산 합산 · 1부/2부 이동 · 1R) 정상.
>   · **금화** 지출 0 기준 38R 순증 +1.1만~+2.4만, 라운드 순익 승 −0~+1,600 · 무/패 −500~−1,100(주급 1,000~1,190). 드링크(600)·개인 회복(60)·휴식(+4)을 쓰는 정상 플레이에서 **파산·소프트락 0**(자금 0 + 컨디션 22 상태에서도 무료 휴식이 +10을 줘 게이트 통과 — 실측).
> ⑩ **왜 시즌 편차가 큰가 (원인 분리 실측)** — 같은 스쿼드·같은 상대 10경기로 조건을 바꿔 돌린 결과 **시작 컨디션 95/80/60/45 → 6승/3승/5승/4승** 으로 단조 관계가 없다(컨디션 페널티만으로는 31점 시즌을 설명 못 함). 반면 ⑴ **포메이션**: 같은 스쿼드 12경기 `4-2-3-1W` 8승(19:9) · `4-1-4-1` 6승(16:8) · `4-4-2D` 2승(7:18) · `4-1-4-1D` 4승(11:18) ⑵ **감독 성향**: `게겐프레싱` 16경기 25:12(슛 78:62) vs `질식 역습` 10:33(28:120) ⑶ **득점 전환 난조**(xG 1.3~1.9인데 0~1골)가 겹친 결과다. 즉 **대형·성향 선택이 성적을 지배**하고, 드래프트 스쿼드는 5회 모두 동일(전력 73 · 평균 OVR 57.4)이었다 — 복불복의 실체는 스쿼드가 아니라 **대형/성향/전환 운**, 그중에서도 **감독 성향**이 가장 크다: 같은 스쿼드 8경기에서 `티키타카`(m36) 15:5 · `게겐프레싱`(m19) 16:8 vs `균형`(m01) 5:7 · `질식 역습`(m02) 7:11, 16경기에서 `게겐프레싱` 25:12 vs `질식 역습` 10:33. 1위 시즌(73점)은 티키타카형 동급 감독을 뽑은 회차였다. ⑫에 다음 판 조정안을 적었다.
> ⑪ **검수 `scripts/v132_check.py` — 로컬 89/89 PASS** (`[ver]` 17 · `[skip]` 8 · `[text]` 10 · `[age]` 10 · `[money]` 8 · `[season]` 21 · `[bal]` 8 · `[ui]` 8 · 절별 실행 합계). `DS_ONLY=` 로 절 단위 실행. 캡처 `preview/v132/` — `v132-home-{844x390,740x360}` · `v132-market-{844x390,740x360}` · `v132-club-{844x390,740x360}` · `v132-season-review-844x390`.
> ⑫ **바뀐 파일** — `js/match.js`(skipUI·`M.isSkipUI` · `countShot` 표시 xG 정규화/`xgShown` · 중복 `stamK` 제거) · `js/game.js`(`onHalftime` 스킵 게이트 · `finishMatch` 시트 정리 · `coachOneLine` 문형 · 결산 승격/시상식 줄 · 백과사전 노쇠 문구 · `qa.coachLine`) · `js/data.js`(`veteranSeasonAging` 소수 누적·노련미 표시 · `TACTIC_STYLES.counter`) · `js/i18n.js`(TITLES 7개 언어) · 신규 `css/v132.css`·`scripts/v132_check.py` · `index.html`·`sw.js`(`?v=132&b=147` · `CACHE='dot-soccer-v132-20261209-1'` · v132.css 프리캐시) · `manifest.webmanifest` · 이 문서. **세이브 형식·인앱 상품 가격·전술 카드 수치·다른 시스템 수치는 무변경**(counter 성향 계수만 예외).
> ⑬ **라이브 반영 — 2026-12-09** · 기능 커밋 `b6e8a0d` · Pages **built**(06:52Z)
>   · `https://hojin8811-dev.github.io/Dot-soccer/?v=132&b=147`
>   · **라이브 md5 8/8 일치** — index · sw · manifest · css/v132 · js/data · js/match · js/game · js/i18n
>   · **라이브 `scripts/v132_check.py live` 89/89 PASS** — 절별 실행(ver+skip+text 35 · age+money 17 · season 21 · bal+ui 16). 라이브 실서버에서 새 게임→38R→결산→시즌2 전환, 승격 보너스 표시=입금(4,700=4,700), 스킵 하프타임 시트 0, 노쇠 −1~2, 표시 xG/골 0.93~1.09, 1부 표본(한성 0:9 · 독도 1:9 · 인천 4:8), 두 뷰포트 넘침 0 · 콘솔/HTTP 오류 0 확인
>   · 캡처(`preview/v132/`) — 로컬 `local-v132-{home,market,club}-{844x390,740x360}` · `local-v132-season-review-844x390`, 라이브 `live-v132-*` 동일 7장
> ⑭ **남은 밸런스 포인트 (다음 판 후보 · 호진 님 결정 권장)** — ⑴ **수비형 대형·성향이 구조적으로 약하다** — 같은 스쿼드 12경기에서 `4-2-3-1W` 8승(19:9) vs `4-4-2D` 2승(7:18), 16경기에서 `게겐프레싱` 25:12(슛 78:62) vs `질식 역습` 10:33(28:120). D 변형(4-1-4-1D 4승 11:18)과 깊은 블록이 슛을 못 만들고 많이 내준다 — v133에서 `line/blockBank`·AI 자세(posture) 계수를 손보는 것이 좋다(이번엔 counter만 응급 완화). ⑵ **1시즌 성적 편차가 크다**(31~73점) — 원인은 대형/성향/전환 운(⑩). 초반 3~4경기 완충(상대 −1단계)이나 '동 감독 첫 시즌 보드 목표 완화'로 완화할 수 있다. ⑶ **컨디션 관리 압박이 약하다** — 18명 로테이션 + 매 라운드 무료 휴식(+4) + 벤치 회복 +16 이면 1시즌 최저가 55~66이라 드링크(600)·개인 회복(60)을 거의 안 쓰게 된다. 벤치 회복 +16 → +10 또는 휴식 +4 → +3 이면 관리 압박이 살아난다(호진 님 확정 필요). ⑷ **0슛 경기**가 간간이 나온다(등급 배치 16경기 중 은 3회 · 1시즌 38경기 중 0~2회) — 강한 상대·로우 블록에서 공격 트리거가 아예 안 걸리는 경우로, 슛 시도 하한(예: 15분마다 1회 강제 슈팅 시도)을 두는 방안. ⑸ **시즌 최종전 직후 비서 보고가 결산 시트를 덮는다** — 결과서를 닫으면 비서 포스트매치 보고(#m-overlay)가 결산 모달 위에 겹쳐, 결산이 가려진 채 '확인'을 한 번 눌러야 보인다(v132 검수 캡처 `live-v132-season-review-844x390`). `S.seasonOver` 일 때 `secAfterMatch` 를 건너뛰면 해결. ⑹ **비한국어 UI** — 시즌 결산 직후 비서 보고가 영어 로케일에서 **로마자 한글**('Gamdoknim, 1 : 2 Paebae Bogodeuripnida')로 나온다(i18n 미번역 키의 로마자 폴백). 한국어 플레이에는 영향 없음, 번역 파이프라인에서 처리할 것.

> **[v131]** 기준 **v131 (`?v=131&b=146`)** — **구단 상점 `금화 충전` 4단계(소모성 · 현재 구단 즉시 지급) · 감독 영입가 5,000/15,000/30,000/65,000 · 동 감독 EXP 너프(유소년 +5% · 선수 +0%) · 은/금/레전드 성향 핵심 라인 버프(+1/+2/+2) · 전술 카드 24종 상향 · 등급별 사용 한도(동3/은4/금5/레6) · 수동 쿨타임 폐지 · [자동] 등급 간격(28/21/17/14분) 균등 발동** (2026-12-09)
> 호진 님 지시서: ① *"상점 금화 충전 1,200→5,000 · 3,300→15,000 · 5,500→30,000 · 9,900→65,000 (소모성·반복)"* ② *"감독 영입가 상향 + 동 감독 너프 + 은/금/레전드 성향별 팀 버프"* ③ *"전술 카드 24종 상향 · 등급별 횟수 동3/은4/금5/레6 · 수동 무쿨 · 자동 간격 28/21/17/14분"* ④ *"백과사전 반영 · v131 배포"*.
>
> ① **상점 `금화 충전` (`js/iap.js` · `js/game.js` · `css/v131.css`)** — 상점 첫 탭이 `금화 충전`(탭 순서: 금화 충전 · 스페셜 비서 · 편의·패스 · 폭죽·문장 · 구단·슬롯). 상품 4종 `gold_1200/3300/5500/9900` = **1,200원 5,000 · 3,300원 15,000 · 5,500원 30,000 · 9,900원 65,000**(1원당 4.17~6.57). 결제 확인창·탭 안내에 지시서 문구 그대로 **"현재 열려 있는 구단에 즉시 지급됩니다 (소모성 · 반복 구매 가능)"**. **소모성**이라 `owns` 목록에 남지 않고(같은 상품 반복 구매), 결제가 끝나면 `DS.game.iap.goldCharge(id)` 가 **지금 열려 있는 세이브(S)** 에 `moneyAdd` + `S.log` + **`save()`** 한다(세이브 슬롯을 바꾸면 그 구단 금화만 오간다). 스토어 [구매 복원]에서는 금화 상품을 **제외**(두 배 지급 방지). 실측 — 1,200원 → +5,000 · 같은 상품 2회 → +5,000 또 · 9,900원 → +65,000 · 새로고침 후 유지.
> ② **감독 (`js/data.js` · `js/game.js` · `js/match.js`)** — ⑴ 영입가 `MANAGER_PRICE` **동 5,000 · 은 15,000 · 금 30,000 · 레전드 65,000**(v124 3,000/6,500/14,000/30,000). ⑵ 동 감독 너프 `MGR_TIER_EXP.dong` **유소년 +5% · 선수 +0%**(은/금/레전드 v124 그대로 — 등급 차이를 더 벌렸다). ⑶ **성향 핵심 라인 버프** — `MGR_LINE`(df DF/GK · mf MF · fw FW · org 전 포지션) + `MGR_LINE_BY_STYLE`(counter→DF/GK · gegenpress/direct/wingplay→FW · tikitaka/hybrid3241→MF · balanced→전 포지션) + `MGR_LINE_AMT`(동 0 · 은 1 · 금 2 · 레 2) → `DS.mgrLineBuff(m)`. 금액이 아니라 **그 라인 선수의 판정 능력치**를 올린다: `match.js abV()` 가 홈 선수에 `mgrLineBonus(p)` 를 더해 **패스·수비·슛·GK 판정 전부**가 같은 값을 읽는다(실측 금 FW 감독: FW ab +2 · MF/DF/GK 0). 레전드 7명의 **개별 전용 오라(LEGEND_AURAS)는 그대로 유지 + 라인 +2**. ⑷ UI — 마이팀 감독 카드에 `⚡ FW +2 — 공격·투지 라인 판정 +2 · 전술 카드 5회` 칩, 감독실에는 히어로 바로 아래 **라인 버프 박스**(라인·수치·설명 + 카드 한도·자동 간격)를 넣었고 "모든 감독 전술 능력치는 동등" 문구를 **"등급은 육성 EXP·영입가·라인 버프·카드 횟수, 전술 3축은 개성"** 으로 정정.
> ③ **전술 카드 24종 (`js/data.js` · `js/match.js`)** — ⑴ 덱 편성은 **6장 그대로**, 경기 중 손패 3장. ⑵ **신규 6종** — `사이드 오버로드`(sideov · 측면 수적 우위·크로스/컷백) · `에이스 대인 마킹`(acemark · 상대 최고 평점 필드 플레이어를 전담 마킹, 판정 −6·차단 +25%) · `템포 조절`(control · 체력 소모 ×0.55·템포 −4·짧은 패스) · `스위퍼 키퍼`(sweeper · GK 전진 + 차단 ×1.9 · 롱킥 역습) · `박스 컷백`(boxcut · 골라인 근처 돌파 + 박스 마무리 정확도/xG) · `라스트 미닛`(lastmin · 75분+ ×1.25 · 열세 ×1.9). 기존 18종도 **지속 +4~6초(10~32초) · 코스트 −2~4(18~30)** 로 상향하고 `V45` 계수(압박 1.15 · 슛정확 0.22 · xG 0.130 등)를 12~20% 올렸다. ⑶ **카드가 켜진 동안 영향 라인 발밑에 카드 색 오라 링 + 지면 발광**(`refreshCardAuras` · `drawPlayer`) — 어느 선수가 카드 효과를 받는지 화면에서 바로 보인다. ⑷ 카드 일러스트 6종 신규 SVG(`TACTIC_ART.sideover/acemark/control/sweeper/boxcut/lastmin`), 묶음 `CARD_GROUPS`·`NEW_CARDS` 갱신.
> ④ **등급 한도 · 수동 무쿨 · [자동] 간격 (`js/match.js`)** — ⑴ `CARD_QUOTA`(동 3/28분 · 은 4/21 · 금 5/17 · 레전드 6/14) → `cfg.cardQuota` → 엔진 `CARD_LIMIT`. HUD `개입 N/N`·덱 카드 머리(`5회`)가 이 값을 읽는다. ⑵ **수동 쿨타임 폐지** — 손패 재장전 9초(`readyAt: 9`)를 없애고 늘 0. 모멘텀과 한도 안에서 연속 사용(실측 동 감독 3연타 성공·4번째 차단). ⑶ **[자동]** — 켠 시각·**마지막 카드 사용 시각**·남은 시간·등급 간격으로 `buildAutoPlan()` 이 **발동 예정 분**을 미리 잡고, `step()` 이 `simTime >= nextSec` 에 정확히 발동한다. 6장 덱에서 **무작위로** n장 선택, 자동 카드는 예정 시각에 나가고 모멘텀은 있는 만큼만 차감. **0분에 켜면 동 3장(28·56·84분)**, **30분에 켜면 남은 60분에 동 2장(58·86분)**, 10분에 수동 1장 뒤 12분에 켜면 38분부터(10+28). 은 21/42/63/84 · 금 17/34/51/68/85 · 레전드 14/28/42/56/70/84 실측. 터치라인 지시는 **전 등급 무제한**(동 감독도 14버튼·4그룹 전부).
> ⑤ **백과사전 (`js/game.js`)** — ⑷ `⚔ 전술·경기` 탭의 전술 카드 줄(24종·10~32초·등급 한도·수동 무쿨·자동 간격), `🏆 대회·감독` 탭 감독 등급 4줄(영입가·EXP·라인 버프) + **성향별 팀 버프** 노트 + **카드 사용 한도/수동/자동/터치라인** 4카드, `💼 비서·구단주 팩·스킨` 탭에 **금화 충전(v131)** 줄. 첫 코치마크 ②·모멘텀 힌트 문구도 새 규칙으로(재장전 문구 삭제).
> ⑥ **검수 `scripts/v131_check.py` — 로컬 103/103 PASS**(`[ver]` 18 · `[gold]` 16 · `[mgr]` 14 · `[card]` 12 · `[auto]` 15 · `[fx]` 16 · `[ui]` 12). 핵심 실측 — 금화 4종 즉시 지급·반복·세이브 유지 / 동 EXP 0%·5% / 금 FW ab +2(다른 라인 0)·동 0 / 동 3연타 후 차단·한도 4·5·6 / 자동 발동 분(0분 [28,56,84] · 30분 [58,86] · 은 [21,42,63,84] · 금 [17,34,51,68,85] · 레 [14,28,42,56,70,84]) / 신규 6종 계측(sideov 2.9만 프레임 · acemark 1만 · control 12만·소모배율 ×0.55 · sweep 2~5회 · boxcut 1.2만 · lastmin 2.5만) / 오라 렌더 1,700프레임 / 844×390·740×360 금화 4장 한 줄·넘침 0·콘솔/HTTP 오류 0. 캡처 `preview/v131/`(: `v131-shop-gold-{844x390,740x360}` · `v131-shop-gold-confirm-844x390` · `v131-manager-line-{844x390,740x360}` · `v131-squad-mgr-{844x390,740x360}` · `v131-match-844x390` · `v131-aura-844x390`).
> ⑦ **바뀐 파일** — `js/data.js`(MANAGER_PRICE·MGR_TIER_EXP·MGR_LINE/CARD_QUOTA/mgrLineBuff·카드 24종·SVG 6종·그룹) · `js/match.js`(cardQuota·mgrLine·mgrLineBonus/abV·autoPlan/발동 · readyAt 0 · V45 상향 · 신규 6종 엔진 훅 · 오라 · QA `v131`/`v131Fire`/`v131Mom`/`v131Aura`/`v131Drain`) · `js/game.js`(cfg cardQuota/mgrLine·goldCharge·mgrLineHTML·감독실 박스·백과사전 4곳·코치마크/힌트 문구) · `js/iap.js`(금화 탭·상품 4종·grantGold·확인창 문구·복원 제외·API) · `js/i18n.js`(TITLES 7개 언어) · 신규 `css/v131.css`·`scripts/v131_check.py` · `index.html`·`sw.js`(`?v=131&b=146` · `CACHE='dot-soccer-v131-20261209-1'` · v131.css 프리캐시) · `manifest.webmanifest` · 이 문서. **세이브 형식·경기 판정 구조·다른 과금 상품 가격 무변경.**
> ⑦-b **라이브 반영 — 2026-12-09** · 기능 커밋 `75516f7`(캡처 `c64ca61`) · Pages **built**
>   · `https://hojin8811-dev.github.io/Dot-soccer/?v=131&b=146`
>   · **라이브 md5 9/9 일치** — index · sw · manifest · css/v131 · js/data · js/match · js/game · js/iap · js/i18n
>   · **라이브 `scripts/v131_check.py live` 103/103 PASS** — `[ver]` 18 · `[gold]` 16 · `[mgr]` 14 · `[card]` 12 · `[auto]` 15 · `[fx]` 16 · `[ui]` 12 (로컬과 같은 항목). 라이브 실서버에서 금화 4종 지급·반복·세이브 유지, 금 FW 감독 ab +2, 자동 발동 분(0분 [28,56,84] · 30분 [58,86] · 은 [21,42,63,84] · 금 [17,34,51,68,85] · 레 [14,28,42,56,70,84]), 오라 렌더 1,727프레임, 두 뷰포트 넘침 0·콘솔/HTTP 오류 0 확인.
>   · 캡처(`preview/v131/`, 라이브 9장 + 로컬 9장) — `v131-shop-gold-{844x390,740x360}` · `v131-shop-gold-confirm-844x390` · `v131-manager-line-{844x390,740x360}` · `v131-squad-mgr-{844x390,740x360}` · `v131-match-844x390` · `v131-aura-844x390` · `v131-hand-844x390`(`live-` 만 · 실기 HUD `개입 0/3`·카드 3연타·버프 칩) (`local-`/`live-` 접두)
> ⑧ **남은 것 / 참고** — ⑴ 동 감독은 카드 3회·스탯 버프 0 이라 **초반 난이도가 v130보다 올라간다**(지시서 의도). ⑵ 자동 카드는 모멘텀이 모자라도 예정 시각에 나가고 차감은 0 하한(간격을 지키기 위한 선택). ⑶ `acemark` 는 상대 **필드 플레이어** 중 평점·공격력 최고를 고른다(GK 제외). ⑷ 문구 i18n 번역은 새 한국어 문장을 그대로 두었다(번역 파이프라인은 다음에).

> **[v130]** 기준 **v130 (`?v=130&b=145`)** — **경기 중 체력 구간 패널티(주황 −10% · 빨강 −20%) · 시작 체력 N → N분에 빨강 · 세부 능력치가 경기장 판정으로 그대로(패스 90 ≈ 91% · 수비 90+ 우위 · 결정력 90+ 온타깃↑, 득점 밸런스 유지) · '컨디션(p.cond)'과 '체력(경기 중)' 표기 분리 · 교체는 컨디션 우선 + 체력 함께 · 출전 시간 비례 컨디션 차감** (2026-12-09)
> 호진 님 지시: ① *"경기 중 체력 소모 커브 & 체력바 색상 기준 — 시작 90이면 90분쯤 빨강, 60이면 60분쯤 빨강, 구간별 본인 능력치 −10% / −20%, 상대 AI 도 동일"* ② *"패스도 90이상이면 거의 그대로 퍼센트 적용, 나머지 수비수들도, 슈팅이나 결정력은 밸런스 안 깨지게"* ③ *"전체 능력치를 경기장내에 알맞게 맞추자는거야"* ④ *"경기 밖 p.cond 는 '컨디션', 경기 안 게이지는 '체력'으로 완전히 구분"* ⑤ *"교체는 컨디션 우선 + 체력바, 벤치 후보는 컨디션·ALL 우선, 교체 UI 에 둘 다 보이게"* ⑥ *"경기 후 컨디션은 뛴 시간(분/90) 비례 차감"*. (`#3628`·`#3647`·`#3658`)
> ① **체력 소모 곡선 (`js/match.js` `V130` · `drainKOf`) — 시작 체력 N → N분에 빨강** — 선수마다 `stam0`(킥오프·교체 투입 시점 체력)을 잡고 `drainKOf = drainRateOf(stam0) / drainRateOf(90)` 를 곱한다. `drainRateOf(v) = (v − 30 [+ 하프타임 회복분]) / v` 라서 **시작 90 → 90분 · 60 → 60분 · 100 → 100분(90분 안엔 빨강 없음) · 45 → 45분** 에 정확히 맞는다(하프타임이 45분에 끼어들므로 46분 이전 빨강은 회복분 없이, 이후는 +비례 회복으로 계산 · 45분에 실수로 30 아래로 내려가지 않게 상한). 실측(양 팀 11명): 시작 90 → 빨강 83~89분 · 시작 60 → 61~69분 · 시작 100 → 90분에 36~47(주황) · 시작 45 → 40~43분. 달린 양 계수는 0.21→0.12 로 줄여 **포지션 편차 ±5분** 안쪽. 골키퍼 0.55배 예외는 폐지(전 선수 동일 곡선).
>   · **하프타임 회복 = 시작 체력의 11%(4~11점)** — 고정 +11 이면 체력 60 선수가 전반 막판 빨강 → 하프타임에 되살아나는 톱니가 생겨 곡선이 깨졌다.
>   · **상대 AI 도 같은 곡선** — `makeAwayPlayers` 가 상대 선수의 cond(없으면 90)로 시작한다(예전엔 늘 100 이라 AI 가 후반에 지치지 않았다).
>   · **컨디션 = 시작 체력** — `makeHomePlayers` 의 45 + cond×0.55 를 폐지하고 **cond 수치를 그대로 시작 체력**으로 쓴다(감독 스킬·프레스티지 +는 그 위). "컨디션 90으로 나가면 90분에 빨강"이 화면 숫자와 맞는다.
> ② **구간별 능력치 차등 (`stamK`) — 주황 ×0.90 · 빨강 ×0.80** — 경계는 기존 체력바와 동일(초록 60~100 / 주황 30~59 / 빨강 30 미만 · `game.js condClass`). 이동 속도(`movePlayer`) · 패스 성공·조준 오차·첫 터치 · 태클·길목 차단 · 드리블 경합 · 슛 정확도·xG · GK 선방 xG **전부**에 같은 계수가 곱해진다. 실측: 같은 선수 이동 최고 속도 17.76 → 주황 15.98(−10%) → 빨강 14.21(−20%).
> ③ **능력치 → 경기장 (`abK` · `v130PassP` · 태클·슛 공식)** — v98까지 엔진이 쓰던 `DS.subK`(span 0.24~0.50)는 **90 과 60 의 차이가 4~8%** 뿐이라 "능력치가 숫자대로 안 느껴진다"는 지적을 받았다.
>   · **패스** — 성공 확률을 **0.06 + 패스×0.0095** 로 직접 계산(90 → 91.5% · 75 → 77% · 60 → 63% · 45 → 49%). 거리·압박(3m 이내 −5.5%p)·길목(상대 1명 −5%p)·스루/크로스/롱패스 종류·체력 구간만큼 깎는다. 성공으로 뽑힌 패스는 조준 오차 ×0.22·길목 차단 ×0.02·첫 터치 흘림 ×0.10, **실패로 뽑힌 패스는 가장 가까운 상대(20단위 내) 발 앞으로 조준**하고 차단 ×3.4 — 실제로 끊긴다. 4경기 실측(성공 판정 305 · 실패 판정 187): **성공 판정 패스 실제 연결 83% · 실패 판정 42%**(41%p 차이). 세부 능력치 `pas` 96/94 를 심은 미드필더의 개인 연결률은 표본이 적어 71~90% 로 흔들린다(4경기 55개).
>   · **수비** — 1:1·길목 차단 승률을 **55 기준 1.55배 기울기**로(수비 90 ≈ 0.58 vs 수비 60 ≈ 0.45 같은 상대 기준). 길목 차단은 `1.35 − def×0.007`(90 → ×0.72 · 60 → ×0.93 · 40 → ×1.07). 태클 성공 배율 `tackleK 1.15`(경기당 태클 1~3 → 2~4).
>   · **슈팅·결정력** — 온타깃 확률 `0.40 + atk/380`(atk 90 ≈ 0.63 · 60 ≈ 0.56 · 40 ≈ 0.50) + **결정력 95 → +12%p · 55 → 0** + 체력 구간 −6%p, xG 는 결정력 ×0.55 기울기 + 체력 계수. GK 는 반사신경·위치선정을 `abK` 로(90 → 선방 xG −9%) + 지친 GK 는 +9~18% 실점 확률.
>   · **밸런스(중요)** — 위 보정 뒤 득점대가 내려가 **`V130.xgK 1.55`** 로 다시 맞췄다. 같은 하네스 비교(24경기 v129 / 18~24경기 v130): **v129 1.58골/경기(슛 8.0·선방 4.4)** vs **v130 1.56~1.67골/경기(슛 6~7.8·선방 2.7~3.4)** — v129 대비 동등. (이 하네스에서 v129 자체가 1.6골/경기 수준이다 — 2~3골은 실기·전술·세이브 상태에 따라 달라진다.)
> ④ **'컨디션' / '체력' 표기 분리** — 경기 밖 `p.cond`·`S.condition`·드링크·휴식·개인 회복·광고 회복·킥오프 게이트·경기 후 소모·이벤트 fx 는 전부 **'컨디션'**, 경기장 안 실시간 게이지는 **'체력'** 으로 바꿨다(`js/game.js` 60여 곳 · `data.js`·`iap.js`·`v107.js`·`v109.js`·`v114.js`·`js/i18n*.js` 사전 키까지 · `js/i18n-dict.js` 에 `컨디션 N`/`평균 컨디션 N` 패턴 추가). 백과사전에 **⚡ 경기 중 체력(컨디션과 다른 값)** 절(시작 체력 N → N분 빨강 · 구간 계수 · 하프타임 11% · 교체 100 · 상대 동일)과 **🎯 능력치 → 경기장** 절(패스·수비·슛·스피드·GK·체력 곱)을 새로 넣었다.
> ⑤ **교체 = 컨디션 우선 + 체력** — `adviceState`/`subState` 가 **컨디션·체력·올라운더**를 함께 넘긴다. 추천 점수는 컨디션 55 이하 `(67−cond)×0.85`(체력 1점당 0.55보다 무겁게) + 70 이하 관리 권장, 그다음 후반 체력 위험. 벤치 후보는 **컨디션 −70 ×0.35 + ALL +8** 로 고른다. 추천서 OUT 줄에 `체력 73% → 47%` + `컨디션 40` 칩, IN 줄에 `컨디션 100`·`ALL` 칩, 직접 교체 목록에는 `체 33 · 컨 40` 미니 칩(낮으면 빨강)을 넣었다(`css/v130.css`).
> ⑥ **출전 시간 비례 컨디션 차감** — 엔진이 결과에 `minutes`(선발 90 · 교체 아웃 = 그 분까지 · 교체 투입 = 90−투입분)를 싣고, `js/game.js` 가 `-(condCost − medK) × (뛴 분/90)` 만 뺀다. 45분 교체 실측: 풀타임 −2 · 전반만 뛴 선수 −1 · 후반 투입 −1. 미출전 벤치는 기존 +16 회복 그대로.
> ⑦ **검수 `scripts/v130_check.py` — 70항목** (`[ver]` 17 · `[stam]` 15 · `[pass]` 7 · `[shot]` 4 · `[sub]` 10 · `[cond]` 6 · `[ui]` 11) — 로컬 전부 PASS. 캡처 `preview/v130/`(`v130-match-{844x390,740x360}` · `v130-subs-{844x390,740x360}` · `v130-subs-pick-844x390` · `v130-advice-844x390` · `v130-squad-844x390`).
> ⑧ **바뀐 파일** — `js/match.js`(V130·abK·stamK·drainKOf·v130PassP·패스 성사 판정·태클/슛/GK 공식·체력 곡선·컨디션 있는 교체 스냅샷·`minutes`·QA 훅 `v130`/`v130K`/`v130Stam`/`v130PassCurve`/`v130MaxSpeed`/`v130SetStam`) · `js/game.js`(컨디션 표기 60여 곳·백과사전 2절·교체 추천/목록·시간 비례 차감) · `js/data.js`·`js/iap.js`·`js/v107.js`·`js/v109.js`·`js/v113.js`·`js/v114.js`·`js/i18n.js`(TITLES v130)·`js/i18n/*`(사전 키) · 신규 `css/v130.css`·`scripts/v130_check.py` · `index.html`·`sw.js`(`?v=130&b=145` · `CACHE='dot-soccer-v130-20261209-1'` · v130.css 프리캐시) · `manifest.webmanifest` · 이 문서.
> ⑩ **라이브 반영 — 2026-12-09** · 기능 커밋 `e9b5c0d` · Pages **built**
>   · `https://hojin8811-dev.github.io/Dot-soccer/?v=130&b=145`
>   · **라이브 md5 8/8 일치** — index · sw · manifest · css/v130 · js/match · js/game · js/data · js/i18n
>   · **라이브 `scripts/v130_check.py live` 72/72 PASS** — `[ver]` 17 · `[stam]` 15 · `[pass]` 9 · `[shot]` 4 · `[sub]` 10 · `[cond]` 6 · `[ui]` 11 (로컬도 같은 항목 전부 PASS)
>     · 라이브 실측 — 시작 90 → 빨강 84~89분 · 시작 60 → 61~69분 · 시작 100 → 90분에 주황(36~47) · 이동 속도 17.76 → 15.98(주황) → 14.21(빨강)
>     · 패스 성공 판정 298개 중 250 연결(83.9%) vs 실패 판정 225개 중 96 연결(42.7%) · 득점 1.75골/경기
>   · 캡처(`preview/v130/`) — 라이브 `live-v130-{match,subs}-{844x390,740x360}` · `live-v130-subs-pick-844x390` · `live-v130-advice-844x390` · `live-v130-squad-844x390`, 로컬 `local-v130-*` 동일 7장
> ⑨ **남은 것 / 참고** — ⑴ 세부 능력치 실측 표본은 4~12경기 기준이라 완성률이 ±5%p 흔들린다(90+ = 88~90%, 60미만 = 74~78%). ⑵ 시작 체력 46~56 구간은 하프타임 전후로 빨강이 한 번 스쳤다 돌아올 수 있다(구조상 불가피 · 45분 30 이하 금지 상한 적용). ⑶ 태클은 여전히 경기당 2~4회로 적다(엔진이 패스 중심). ⑷ 득점대는 `V130.xgK` 한 값으로 조절한다.

> **[v129]** 기준 **v129 (`?v=129&b=144`)** — **로비 하단 빈 띠 '완전' 제거(#screen-home 세로 flex) · `📺 회복 +10 (3/3)` 버튼 잘림 0 · `이적시장 · 스카우트` 타일 제목 1줄** (2026-12-09)
> 호진 님 지시: ① *"메인화면 그대론데?"* + 실기기 스샷(로비 아래 큰 초록 빈 띠 · `구단 정보` 바가 화면 아래로 잘림 · `회복 +…` · `이적시장 · 스카우` / `트`)
> ① **원인 4가지(실측)** — ⑴ `.lobby` 가 `grid-template-rows: auto minmax(0,1fr)` **두 줄짜리**였다. v123에서 주간 배지가 `.lb-toprow` 로 빠져 둘째 줄이 **빈 줄**이 됐는데, v127은 `min-width: 701px` 에서만 1줄로 고쳤다 → 폭 700px 이하 가로 폰(실기기 ≈683×318)에서는 `@media (orientation:landscape) and (max-width:700px)` 가 다시 두 줄로 되돌려 **히어로·타일 아래 빈 줄(≈40px)** 이 남았다. ⑵ 높이가 `calc(100dvh − 113px)` 처럼 위 `.lb-toprow`(35~40px)를 빼먹은 상수라 로비가 화면을 넘겨 **'구단 정보' 바가 화면 아래로 잘렸다**(844×390 에서도 바 bottom 399.8 > 390). ⑶ `.lb-mini button` 이 `flex: 1 1 0` 이라 글자 길이와 무관하게 5칸을 똑같이 나눠 가져 가장 긴 `📺 회복 +10 (3/3)` 이 **반드시** 말줄임됐다. ⑷ `.lb-ttl` 은 `white-space` 지정이 없어 좁은 타일(≈96px)에서 단어 중간(`스카우/트`)에서 접혔고, 남은 폭 66px 은 11px 제목(85px)보다 좁아 한 줄로는 애초에 들어갈 수 없었다.
> ② **고친 방식 — 상수(calc) 대신 세로 flex 한 칸 (`css/v129.css`)** — 가로 화면에서 `#screen-home.on { display:flex; flex-direction:column; height:100%; align-items:stretch; gap:0 }` 로 잡고 `.lb-toprow`(고정) + `.lobby`(`flex:1 1 auto; height:auto; min-height:0; grid-template-rows:minmax(0,1fr)`) + `.lobby-more`(고정) 가 **남는 높이를 정확히 나눠 갖는다**. → 비서 배너 유무·화면 높이와 무관하게 **히어로+4타일이 '구단 정보' 바 바로 위까지 꽉 차고(빈 띠 0)**, 바가 화면 안에 온전히 들어온다. `main`(flex 자식)의 높이가 확정돼 있어 `height:100%` 가 실제 가용 높이(상단 바·패딩 제외)가 된다. `.screen.on` 의 grid `gap:7px` 이 flex gap 으로 남지 않게 `gap:0`(로비↔바 간격은 설계값 6px 그대로). **세로 화면 규칙은 손대지 않았다**(가로 전용 게임 · 기존 `height:auto` + main 스크롤 유지).
> ③ **미니 버튼 잘림 0** — `#screen-home .lb-mini button { flex: 1 1 auto }` 로 **글자 폭만큼** 갖게 했다(5칸 균등 분배 폐지). 문구·i18n 키는 그대로라 `📺 회복 +10 (3/3)` 이 683×318(버튼 89px)·740×360(96px)·844×390(108px) 모두 잘리지 않는다. 낮은 화면의 한 줄+가로 스크롤 규칙(style.css)은 그대로.
> ④ **타일 제목 1줄** — `.lb-ttl` 에 `white-space:nowrap; overflow:hidden; text-overflow:ellipsis` + `left:8px · right:4px`(제목이 쓰지 않던 › 화살표 자리 20px → 4px) + 기본 `font-size:10.5px; letter-spacing:-.45px`, ≤760px 는 9.5px. 실측 남은 폭 83px ≥ 제목 81px(915×412) / 96.7px 타일에서도 잘림 0. `이적시장 · 스카우트`·`명예의 전당 · 기록` 모두 **한 줄**(2줄 접힘 0).
> ⑤ **검수 `scripts/v129_check.py` — 로컬 149/149 PASS**(`[ver]` 15 · `[home]` 14×6뷰포트=84 · `[clip]` 9 · `[open]` 12 · `[ui]` 29) — `[home]` 은 **비서 배너 있음/없음 × 844×390 · 915×412 · 740×360 · 720×350 · 700×340 · 683×318** 에서 ⑴ 로비 그리드 1줄 ⑵ 타일·히어로 아래 빈 띠 **0px** ⑶ 로비↔바 간격 6px ⑷ 바가 화면 안(잘림 0) ⑸ 세로 스크롤 0 ⑹ 가로 넘침 0 ⑺ 텍스트 잘림 0 을 확인. `[clip]` 회복 버튼·타일 제목 잘림/2줄 0, `[open]` '구단 정보' 펼침→본문 보임·main 스크롤·겹침 0 + **히어로 '스카우팅' 칩 → 시트 펼침·카드로 스크롤**(scrollTop 181) , `[ui]` 3뷰포트×5탭 넘침 0 · 세로 390×844 회귀 0 · 콘솔/HTTP 오류 0. **시즌 종료(FINAL) 히어로**도 3뷰포트에서 카드 밖 넘침 0·빈 띠 6px 확인.
> ⑨ **바뀐 파일** — 신규 `css/v129.css`·`scripts/v129_check.py` · `index.html`(v129.css 로드 · title/description 갱신) · `sw.js`(`?v=129&b=144` · `CACHE='dot-soccer-v129-20261209-1'` · v129.css 프리캐시) · `manifest.webmanifest` · 이 문서. **`js/*.js` 무변경**(레이아웃만 손봄 — 경기·경제·세이브·i18n 키 그대로).
> ⑦ **라이브 반영 — 2026-12-09** · 기능 커밋 `bebaf94` · Pages **built**
>   · `https://hojin8811-dev.github.io/Dot-soccer/?v=129&b=144`
>   · **라이브 md5 4/4 일치** — index · sw · manifest · css/v129
>   · **라이브 `scripts/v129_check.py live` 149/149 PASS**(로컬과 동일 항목) — 실서버 DOM 에서 배너 유/무 × 6뷰포트 빈 띠 0 · 바 잘림 0 · 회복 버튼/타일 제목 잘림 0 · 구단 정보 펼침·스카우팅 칩 스크롤 · 5탭 넘침 0 · 세로 390×844 회귀 0 · 콘솔/HTTP 오류 0
>   · 캡처(`preview/v129/`): 로컬 `local-home-{844x390,740x360,683x318}-{plain,brief}.png` · `local-home-more-open-740x360.png` · `local-home-390x844-plain.png`, 라이브 `live-home-{844x390,740x360,683x318}-{plain,brief}.png` · `live-home-more-open-740x360.png`
> ⑧ **남은 것 / 참고** — ⑴ 이번 수정은 **가로 화면 전용**이다. 세로(390×844)는 종전처럼 내용 높이 + main 스크롤(빈 띠 없음, 넘침 0 확인). ⑵ 로비 높이가 18px 줄어든 대신 '구단 정보' 바가 온전히 보인다(이전엔 바가 10px 잘림). ⑶ v127 노트의 *"`📺 회복 +10 (3/3)` 740×360 말줄임"* 은 이번에 해소됐다.

> **[v128]** 기준 **v128 (`?v=128&b=143`)** — **진짜 축구 움직임(포메이션별 고유 대형 · 터치라인 개입 즉시 반영 + 전술 화살표 · 팀 블록 슬라이드 · 파포스트 쇄도 · 사이드 전환 · 원투 · 개인 성향) · 변형 포메이션 좌표 전수 정상화 + 피치 세부 포지션 · CAP/PK/FK/CK·ALL 배지(경기장 포함) · 폭죽·엠블럼 스킨 단품 900원 인앱 과금 · 보상형 광고 금화 1,000 · 팬 2,000명당 홈 입장료 +1%(최대 +10%)** (2026-12-09)
> 호진 님 지시: ① *"우린 정말 축구 경기처럼 만들어야해 선수들의 움직임 포메이션별 움직임 전술대로의 움직임. 다른 양산게임을 이기려면 경기뛰는게 정말 축구여야해. 개인들의 움직임도"* ② *"이렇게 해놓으니 이게 무슨 포메지? 하는데"* / *"아니 위치가"* / *"우리가 포지션표 안보인다고 이렇게 바꾼거 같은데 둘다 잡아"* ③ *"올라운더 표시가 왼쪽으로 가야할듯 잘 안보여"* + *"주장표시는 cap으로 하고 전담키커나 fk 이런것도 보이게"* ④ *"경기장도 올라운더 표시가 있어야하지 않을까?"* ⑤ *"폭죽 엠블럼 스킨도 과금으로"* + *"단품 900 통일"* ⑥ *"광고보고 지원금 1500 너무 많이줘 1000 으로"* ⑦ *"팬이 늘면 뭐가 좋지?"* → **팬 2,000명당 홈 입장료 +1% · 상한 +10%** 확정(*"오케"*).
>
> ① **경기 엔진 — 포메이션별 고유 대형 (`js/match.js` `V128` · `v128Shape`)** — v69 표는 4-3-3·4-2-3-1·3-5-2·3-4-2-1·4-4-2 **다섯 가족만** 인-포제션 대형을 잡았다. v128은 **라이브 13가족(+ 그 변형)** 전부에 `V128_T` 표(단계별 진행도 4개 × 폭)를 주고, 가족마다 실제 축구의 특징을 심었다:
>   · **4-3-3 / 4-3-3D** — 윙어(`LWF/RWF`) **안쪽 컷인**(폭 31→19) · 볼 쪽 풀백 **터치라인 오버래핑**(폭 40) / 반대쪽 풀백은 3-2 휴식(폭 20 · 진행도 −0.09) · `CM` **하프스페이스 전진**(폭 17→12).
>   · **4-4-2 (+D/W/S)** — 투톱 **1명은 내려와 연결(`stDrop`), 1명은 수비 뒷공간(`stRun`)** · 측면 미드·풀백 크로스 지원(폭 38) · `AM`은 다이아 꼭짓점.
>   · **3-5-2 · 5-3-2 · 3-2-4-1 · 3-4-1-2 · 3-3-1-3 · 5-2-2-1** — **윙백이 터치라인 끝까지**(폭 46 · 진행도 0.80) · **3백 중 중앙 CB가 빌드업 가담**(`cbStep` 진행도 +0.055) · 5백은 윙백을 낮춰 5-3-2 카운터 대형.
>   · **4-2-3-1 / 4-1-3-2** — `AM`이 중원에서 좌우·전방 배급(`amDistribute`) · 2선 3명 스위칭(윙어 컷인 33→21) · 반대쪽 풀백 3-2 휴식.
>   · **4-1-4-1 · 4-2-2-2 · 4-2-4** — 한 줄 네 명 폭 유지 / 두 개의 하프스페이스 / 윙 투톱 폭주.
>   · **빌드업 3백** — 4백 가족에서 DM 1명일 때 빌드업 단계에 **DM이 CB 사이로 내려와 3백**(진행도 0.145 · 중앙). 3백 가족은 반대로 중앙 CB가 한 발 올라온다.
>   · **팀 단위 블록 슬라이드** — 수비·미드 줄 전체가 공 위치에 맞춰 간격을 유지한 채 좌우로 함께 미끄러진다(v69 ⑤ 위에 한 겹, 최대 6.5단위 · 터치라인을 지키는 넓은 선수는 폭 유지).
>   · **오프더볼** — 공을 몬 쪽이 측면이면 **반대편 윙어/FW가 파포스트(반대 골대 앞)로 대각선 쇄도**(`farPost` 976프레임/50분 · `farRun` 돌진 9회).
>   · **패스 결** — **사이드 전환 롱패스**(`v128SwitchMate` 로 반대편 빈 윙어를 찾아 `kickPass('switchLong')` · arcH 1.55 포물선 · 한 경기 4~8회 + "↔ 사이드 전환!" 말풍선) · **원투(월)** 는 v49 경로를 그대로 쓰되 **뛰어드는 자리를 오프사이드 라인 안쪽으로 보정**하고 리턴 창을 2.2초로 넓혀 실제로 성사되게 했다(50분 4시도/3성공) · **컷백**은 v66 그대로.
>   · **개인 성향** — 질풍은 한 발 더 전진(치고 달리기) · 예술가/플레이메이커는 볼 받으러 내려와 각 만들기 · 포처는 오프사이드 라인 대기.
> ①-b **⚠ 부호 버그 8곳 수정(이번 개편의 핵심 발견)** — 감독 전술·변칙 포메이션·전술 버튼이 쓰던 `ty -= z.dir * X` 8곳이 **홈 팀 기준 반대 방향(뒤로)** 으로 밀고 있었다(엔진의 정상 규약은 `+=`). 그래서 `2선 침투`·`secondLine`·`throughBias`·`crossBias`·`boxMid`·`wbUp(윙백 오버래핑 27단위!)`·`diamond`·`wingHigh`·`v69 역습 푸시`·`전술 버튼 공격/수비`·`공격 루트 한 발 전진` 이 **전부 반대로(또는 존 클램프에 막혀 제자리로)** 걸렸다 — "어떤 포메를 써도 비슷하게 움직인다"의 실체. 8곳을 고쳤고(주석 `v128 — 전진 부호 수정`), 실측으로 홈 팀 슈팅·xG·점유가 눈에 띄게 올라왔다(4-3-3/4-4-2 90분 시뮬: 슈팅 3→9~11 · xG 0.6→0.7~1.9). 6경기 합계 득점 **2.5골/경기**(6:9)로 밸런스 범위(2.4~2.7) 안.
> ② **전술·터치라인 개입 즉시 반영 + 현장 연출 (`v128Focus` · `setTouch` · `drawV128TacArrows`)** — ⑴ 공격 루트(좌/우/중앙/양쪽)는 목표 좌표를 레인으로 확실히 당기고(DF 20% · MF 44% · FW 58%, 가까운 선수 최대 82%) **그쪽으로 한 발 더 전진**, 압박(전방/낮춤)은 미드·최전방의 깊이를 ±2.6, 라인 올림/내림은 ±3.0, 성향(수비적/총공세)은 최전방을 ±1.8~2.4 움직인다 — **지시를 누른 다음 프레임부터** 적용. ⑵ 개입 순간 **해당 라인·선수 발밑에 1.3초 화살표**(좌측 ◀ 파랑 · 우측 ▶ 금색 · 전방압박 ▲ 라임 · 라인 ▼ 남색)가 뜨고, 화면 아래 지시 보드(`터치라인 · 공격 루트 · 우측`)와 말풍선이 같이 뜬다. ⑶ `laneBalance` 는 원래도 홈+지시 중엔 꺼져 있었고, v128은 이동 목표까지 직접 당긴다.
> ③ **경기장 올라운더 `ALL` 배지 (`drawV128AllBadge`)** — 경기 캔버스에서 올라운더 선수의 링 왼쪽 위에 작고 선명한 라임 `ALL` 태그(교체 투입해도 바로 보인다). 50분에 150~170회 렌더 확인.
> ④ **변형 포메이션 좌표 전수 수정 (`js/data.js` `v60Slots` 재작성)** — v79 좌표표는 **같은 포지션이 여럿일 때만** 좌우로 펴고 포지션마다 고정 x·y를 써서, `AM(50,36)`/`CF(50,27)` 처럼 다른 포지션이 같은 세로줄에 포개지고 한 명뿐인 `ST`가 늘 x=32로 치우쳤다. v128은 spec을 **깊이 줄**로 묶어 각 줄 안에서 좌→우로 고르게 펴고, 줄 사이를 최대 11단위(토큰 43px 기준) 이상 벌린다. 두 톱(ST+CF)은 **대각(40/60)** 으로 나눈다. **라이브 44종 포메이션 전수 검사 — 토큰 겹침 0 · 최소 이격 20단위**(`Δy<11 → Δx≥17` 기준). 기본 대형 6종(4-4-2 · 3-5-2 · 5-3-2 · 3-2-4-1 · 3-4-1-2 · 5-2-2-1)의 GK/CB·AM/CF 겹침도 함께 정리.
>   · `4-1-3-2W` = `GK · CB · CB · LWB(6,64) · RWB · DM · LWF · AM · RWF · ST · CF` — **spec 순서 = 슬롯 순서**(CB는 센터백 자리, LWB는 왼쪽 터치라인)로 바로잡아 4-2-4처럼 보이던 원인 제거.
> ⑤ **피치 세부 포지션 + CAP/PK/FK/CK/ALL 배지 (`js/game.js` `renderSquad` · `roleTagsOf` · `css/v128.css`)** — ⑴ `기본` 모드에서도 토큰 글자는 **CB · LWB · DM · AM · LWF · ST** (DF/MF/FW 뭉뚱그림 0). ⑵ 주장은 별(☆) 대신 **`CAP`** 금색 배지, 전담 키커는 **`PK`(분홍) · `FK` · `CK`(남색)** 를 토큰 오른쪽 위에 세로로 — 피치 토큰·벤치 카드 공통. ⑶ 올라운더 **`ALL`** 은 벤치 카드·피치 토큰 모두 **왼쪽 위**(예전: `i` 버튼 옆 오른쪽 아래 🔄)로 옮겨 잘 보이게. ⑷ 기본/마스터 안내문구도 `세부 포지션 · 핵심 전력`.
> ⑥ **폭죽·엠블럼 스킨 단품 900원 인앱 과금 (`js/v107.js` · `js/iap.js` · `js/game.js`)** — 금화 판매(1,600~4,200) 폐지. `V.FIRE`/`V.EMB` 에 `iap: 900` 을 두고, `iap.js` 상품표가 `skin_fire_*` · `skin_emb_*` **8종(각 900원 · 비소모성)** 을 만든다. 상점에 **`폭죽 · 문장` 탭** 신설(탭 순서 비서·패스·스킨·구단), 카드에 스킨 칩·설명·`900원`·`영구 · 1회 결제`. 구매하면 `DS.game.iap.apply('skin_…')` 가 세이브의 `v107.fire.owned`/`emb.owned` 에 넣고 **즉시 장착** + 로그 `스킨 구매 (900원)`. 클럽 > 구단 사무국의 스킨 카드도 `900원`/`장착하기`로 바뀌고 누르면 상점 스킨 탭으로 바로 간다. **기존 세이브에서 금화로 산 스킨은 `owned` 목록에 남아 그대로 장착 가능(호환 보호)**. 기본 `황금 불꽃`·`클래식`은 0원 유지.
> ⑦ **보상형 광고 금화 1,000 (`js/iap.js` `REWARD_DEFS.gold` · `js/game.js`)** — `amount` 1,500 → **1,000**, 문구(`광고를 끝까지 보면 금화 1,000을 받습니다`)·광고 시트(금화 줄·버튼)는 `adGoldAmt()` 로 표에서 읽어 코드와 화면이 따로 놀지 않게 했다. 실지급 +1,000 확인.
> ⑧ **팬 수 비례 홈 입장료 (`js/game.js` `FAN_GATE` · `v42Income`)** — **팬 2,000명당 +1% · 상한 +10%**(2만 명). **홈 리그·대륙·타워 매치데이에만** 붙고 **원정·FA컵(컵)은 제외**(경제 과잉 방지). 실측 ×1.10(2,311→2,542) 확인. 결과서 매치데이 줄에 `팬 보너스 +N% (금액)`, 스폰서 카드에 `🎫 팬 입장료 보너스 +N% · 다음 +1%까지 N명`, 백과사전 재정 탭에 규칙 한 줄.
> ⑨ **백과사전 문구 실제 코드 대조** — 국가대표 월드컵 줄을 `4시즌마다(첫 제안 S4) · 8강→4강→결승 3경기` → **`4시즌마다 — 1부 우승 시즌에 첫 제안(그 뒤 4시즌 간격) · 조별 3경기(2승 이상→4강) → 4강 → 결승 = 최대 5경기`** 로 고쳤다(`js/v109.js` `V.WC.stages` 5단계·`V.unlocked` 1부 우승 조건과 일치).
> ⑩ **검수 `scripts/v128_check.py` — 로컬 97/97 PASS** — `[ver]` 14(버전·`CACHE='dot-soccer-v128-20261209-1'`·v128.css 배선/프리캐시·v127 잔재 0·엔진/상수 배선) · `[form]` 8(44종 겹침 0·최소 이격 20·spec↔slots 일치·4-1-3-2W 대형·세부 포지션 11개·DF/MF/FW 0) · `[badge]` 8(ALL 2명·왼쪽 위 −9px·CAP 1명·PK/FK/CK·벤치 ALL 왼쪽 위 2px·역할 칩) · `[engine]` 25(대형 표 44종·가족별 태그 4-3-3 컷인/하프/오버랩 · 4-4-2 드롭/런 · 3-5-2 윙백/CB가담 · 4-2-3-1 AM배급 · 개입 즉시 3포메이션(화살표 1.3초·목표 이동 2.0~8.1/15.5단위·화살표 7~9개) · 원투 리턴 동작 · 대형 16k~25k프레임 · 블록 10k~21k · ALL 148~172 · 파포스트 976 · 전환 4+4 · 콘솔 0) · `[skin]` 10(8종 900원·탭·카드 8·구매→보유/장착·로그·새 세이브에도 보유·금화 구매 호환·구단 카드 문구) · `[ad]` 4(1,000·문구·시트·실지급) · `[fan]` 8(0/1999=0% · 2,000=1% · 6,000=3% · 2만/4만=10% · ×1.10 · 컵/원정 제외 · 백과사전 문구) · `[ui]` 4(844×390·740×360 넘침 0 · 토큰 11 · 콘솔 0). `DS_ONLY=ver,form,badge,engine,skin,ad,fan,ui`.
> ⑪ **캡처 `preview/v128/`** — `v128-squad-{844x390,740x360}.png` · `v128-squad-4132W-{844x390,740x360}.png` · `v128-form-4132W-844x390.png` · `v128-badge-844x390.png` · `v128-badge-bench-all-844x390.png` · `v128-badge-bench-zoom-844x390.png` · `v128-shop-skin-{844x390,740x360}.png` · `v128-match-{844x390,740x360}.png` · `v128-match-arrow-844x390.png`(ALL 배지 + 우측 집중 화살표).
> ⑫ **바뀐 파일** — `js/match.js`(V128 표·`v128Shape`·`v128Focus`·`v128SwitchMate`·블록 슬라이드·파포스트·성향 이동·`drawV128TacArrows`·`drawV128AllBadge`·부호 8곳·원투 보정·QA `qaV128`/`qaV128Table`/`qaV128Focus`/`qaV128All`) · `js/data.js`(`v60Slots` 재작성 · POS_Y/WIDE_X/CENTER_X · 기본 대형 6종 좌표) · `js/game.js`(`roleTagsOf`·토큰/벤치 배지·`pinfo` 유지·`v107SkinHTML`·`skinProduct`/`iapPickSkin`/`iapApply` 스킨·`FAN_GATE`/`fanGateRate`/`v42Income`·광고 1,000 문구·백과사전 2곳·QA `v128`/`fanGateSim`/`startForm`) · `js/v107.js`(`FIRE`/`EMB` iap 900 · `SKIN_IAP`·`skinProductId`) · `js/iap.js`(`skinList`·`skinTabHTML`·탭 `skin`·`stateBtn`·`skinpick`·광고 1,000) · 신규 `css/v128.css`·`scripts/v128_check.py` · `index.html`·`sw.js`(`?v=128&b=143` · `CACHE='dot-soccer-v128-20261209-1'` · v128.css 프리캐시) · `manifest.webmanifest` · 이 문서. **세이브 형식·인앱 상품 가격(비서 1,900·패스 3,900)·다른 시스템 수치는 무변경.**
> ⑬ **라이브 반영 — 2026-12-09** · 기능 커밋 `b14051b` (문서·캡처 `758beea` · `.gitignore` `b24d11c`, 최종 HEAD `b24d11c`) · Pages **built**
>   · `https://hojin8811-dev.github.io/Dot-soccer/?v=128&b=143`
>   · **라이브 md5 9/9 일치** — index · sw · manifest · css/v128 · js/data · js/match · js/game · js/iap · js/v107
>   · **라이브 `scripts/v128_check.py live` 97/97 PASS** (로컬·라이브 동일) — 브리핑 없이 바로 마이팀/경기로 들어가 44종 좌표·배지·대형 태그·개입 화살표·스킨 구매·광고 1,000·팬 보너스를 라이브 DOM 에서 그대로 확인
>   · 캡처(`preview/v128/`, 라이브 6장): `v128-live-squad-{844x390,740x360}.png` · `v128-live-shop-skin-{844x390,740x360}.png` · `v128-live-match-arrow-{844x390,740x360}.png`
> ⑭ **남은 것 / 참고** — ⑴ 대형 표에서 **"떨어지는 톱과 2선"·"쉬는 풀백과 미드"** 목적지가 가끔 8~10단위 안에 겹친다(4-4-2W AM/ST · 4-2-4 RB/CM 등 4쌍). 실제 경기에선 물리 분리(`separate`)가 밀어내므로 화면에서 겹치지 않고, 전술판(슬롯)은 겹침 0이다. ⑵ 부호 수정으로 홈 팀 전개가 살아나 **슈팅·점유가 v127보다 늘었다** — 너무 쉬우면 `V128.shapeW`(0.62)를 0.5 정도로 낮추면 된다. ⑶ 원투·사이드 전환은 확률형이라 경기마다 횟수가 다르다(50분 기준 원투 3~4 · 전환 4~8). ⑷ `v128t.switchTry/switchMate` 는 QA 계측용 카운터다.

> **[v127]** 기준 **v127 (`?v=127&b=142`)** — **📖 구단 백과사전 6탭(성장·각성 / 성향·특기 / 전술·경기 / 체력·구단 / 대회·감독 / 유소년·이적) · 첫 브리핑을 끝내면 자동으로 한 번 열림 · [? 가이드]·비서실에서 언제든 다시 열기 · 스카우팅 리포트를 실제 선수·포메이션·전술로 계산 · 로비 하단 빈 띠 제거** (2026-12-09)
> 호진 님 지시: ① *"백과사전같은 유저들이 확인할수있게 가이드 안에 집어넣어"* ② *"우리 컨텐츠 첫 브리핑에서 빠진건 다 집어넣어야해"* ③ 로비 히어로+4타일 아래 **빈 띠** 제거 ④ 스카우팅이 매번 "중앙 비중 · DM 두 줄"만 반복 — 실제 축구처럼.
> ① **첫 브리핑 → 백과사전 자동 연결 (`js/game.js` `secTutFinish`)** — 브리핑 6단계(또는 건너뛰기)를 끝내면 비서 무대를 닫고 곧바로 **📖 구단 백과사전**을 연다. 새 구단 최초 1회만 — `S.guide.bookSeen` 에 남기고, `tut.runs > 0`(기존 구단의 '다시 보기')에는 열지 않는다. 이후 진입은 ⑴ 상단 **[? 가이드] → 📖 구단 백과사전 열기**(primary 단추로 승격) ⑵ 비서실 ⑶ 안내 힌트의 **[📖 백과]** ⑷ 4단계 가이드의 ② 단계.
> ② **백과사전 6탭 — 첫 브리핑에서 못 짚은 규칙을 실제 코드 값 그대로** (`.sheet.bk-sheet` · `css/v127.css` `.bk-*`)
>   · **🌱 성장·각성** — 경기 EXP식(105+(평점−5.5)×60+골35+도움25+DF·GK 무실점40) · 나이 배율 1.35/1.0/0.45/0.2 · 등급별 잠재(동68~78/은75~84/금82~88/레전드88~94)와 완숙 나이·배율(×1.00/1.18/1.38/1.75) · POT 97%·한 경기 0.4 상한 · **33세+ 노쇠**(확률 40/50/60% · 0.050~0.075 · 시즌 −1.1~1.9) · **각성 1단계 = 잠재+2·즉시 OVR+1·패시브 상한+1**(최대 5단계, 출전 12×(단계+1)·코어 2+단계·금화 1,500+1,500×단계) · **미출전 벤치 EXP 50%** · 시즌/통산 포지션별 기록.
>   · **🎭 성향·특기** — **7각 순환 상성**(🔥투지▶🧊냉정▶⚡패기▶🎩기교▶🛡헌신▶🤝화합▶✨창의▶투지)과 각 성향 실제 계수 · 팀컬러 3·5·7·9·11명(+2·4·6·8·10, 감독 일치 ×1.5, 상성 우위 +3~4%) · **감독×전술×선발 시너지 8종** · **개성 10종 실제 효과**(승부사 80분+5% · 질풍 +3% · 예술가 패스 −6% · 투혼 +4% · 지휘관 +2% · 냉철 카드 −25% · 괴짜 +4% · 성실 +10% · 기복 −6% · 폭군 +30%) · **올라운더**(5포지션 적성 8~9 · 교체 투입 ×1.05 · 몸값 ×1.20).
>   · **♟ 전술·경기** — 적성 8~9 페널티 0 / 7(×1.28·−4%p) / 4~6(×1.70~2.05·−12~18%p) / 1~3(×2.40~2.80·−20~26%p) / GK↔필드(×2.80) · 포지션 변경 2,500·4,000·6,000·9,000 · 전술 3축·커스텀↔터치라인 · **교체 5명·[자동] 유지·배속 ×1/×2/×3·카드 8~26초·개입 6회·팀 토크·승부처 팁 토글** · 전술 연구소(패시브 24종·카드 +12%·숙련도 +50%·각성 코어 −1) · 특훈 코스 5종 · 포지션 롤 진화.
>   · **🏥 체력·구단** — 경기 후 승 −5~8/무 −9~12/패 −13~16 · 벤치 +16 · 메디컬 +4 · **킥오프 게이트 30** · 무료 휴식 +4(라운드 1회) · **팀 드링크 600원 +10(지친 +13)** · **개인 회복 60원 +10** · 광고 +10(3회) · 고정 시설 Lv · 구장 프레스티지 8단(총 420,000 · 매치데이 +19%·팬 +14%·시작 체력 +5) · 전지훈련 6,500×2 · 스폰서 3종 · 보드 목표 · 명성 5단계 · 스페셜 비서 11명(공통 +5% + 개성) · 구단주 팩(1,900원·매 시즌 +1,500) · 스킨.
>   · **🏆 대회·감독** — 2부 20팀 38R(1~2 승격·3~6 PO) · 1부(UCL 1~4·UEL 5~6·18~20 강등) · FA컵 5라운드 단판(게이트 6/12/18/24/30R) · 대륙 챔피언스 16강~결승 · 클럽 월드컵 8강~결승(우승 48,000) · **국가대표 월드컵 4시즌마다 8강~결승 3경기** · 감독 등급 EXP(동 +10/+5 ~ 레전드 +30/+20)와 영입가 · **MP 12+2×시즌·최대 40 · 시즌 게이트 1·2·3·5 / 전용 2·4·6** · 4계열 효과 · **레전드 오라 7종** · **승급 사다리(1부 우승 동→은 → 클럽 월드컵 은→금 → 국대 월드컵 금→레전드+오라 추첨)** · 국민 여론 · 특수 룰 시즌.
>   · **🎓 유소년·이적** — U-18 2군 리그 **+20%(×1.20)·21세까지 ×1.38** · 1군 승격 시즌 1명 · 유소년 코칭 900 · 전담 코치 ×1.18~1.20(슬롯 명성 전국구 2·아시아 명문 3) · **이적시장 여름 1~4R·겨울 19~22R**(매물 8·리롤 400) · 방출·계약 · 은퇴식(33세+/5시즌) · 유저 대전 광장(하루 5회).
>   · 하단 **경기 중 승부처 전술 팁 토글**은 종전 그대로 유지.
> ③ **스카우팅 리포트 실제화 (`js/data.js` `DS.scoutReport` · `js/game.js` `scoutHTML` · `css/v127.css`)** — 슬롯 x 가중치만 더해 중앙이 늘 60~70%이던 계산을, **실제 선수의 공격력(atk·spd·OVR) · 성향(lock) · 개성(trait) · 주발 · 롤 + 포메이션 측면/중앙 힘(MU_TRAITS) + 감독 전술(width·crossBias·key)** 을 곱하는 방식으로 바꿨다. **운영 한 줄**(포메이션별 14종) + **주 루트 강조** + **루트별 주력 선수**(좌·중·우) 를 카드에 넣고, 팁은 **3줄**(⑴ 운영+주 루트 ⑵ 전술 카운터 ⑶ 경계 선수 저격, `slice(0,2)` 제거). 실측 — 4-3-3+측면(강한 윙어) **좌43/중20/우37** · 4-4-2+티키타카 **16/67/17** · 4-2-4+측면 **41/20/39** · 4-4-2W(윙백·윙어)+측면 **35/28/37**(W 대형은 측면 +16%·중앙 −8%) · 라이브 상대 4-4-2W **33/37/30**.
> ④ **로비 하단 빈 띠 (`css/v127.css`)** — v123에서 주간 배지가 `.lb-toprow` 로 나가면서 `.lobby` 안에는 히어로+타일 한 줄만 남았는데 `grid-template-rows: auto minmax(0,1fr)` 이 남아 둘째 줄이 통째로 빈 띠였다. 가로·701px↑에서 **한 줄(minmax(0,1fr))** 로 바꾸고, 낮은 가로 화면(≤430px)은 로비 높이를 `100dvh−128px` 로 잡아 **히어로/타일이 로비 바닥까지(빈 띠 0) · '구단 정보' 바 6px 간격 · 겹침 0**(740×360 에서 킥오프 줄이 팀컬러 줄을 덮던 5px도 함께 해소).
> ⑤ **검수 `scripts/v127_check.py` — 로컬 79/79 PASS** — `[ver]` 14항목(버전·캐시버스터·CACHE·v127.css 배선/프리캐시·TITLES 7개 언어·v126 잔재 0·자동 열림 플래그·진입 문구) · `[book]` 19항목(6탭·탭 1줄·탭별 필수 규칙 문구·가로 넘침 0·세로 스크롤·팁 토글) · `[auto]` 9항목(브리핑 6단계→시작→자동 오픈·bookSeen 저장·두 번째는 안 열림·건너뛰기도 1회는 열림) · `[guide]` 4항목([? 가이드]→백과사전 단추→진입·비서실 단추) · `[home]` 10항목(로비 행 1개·빈 띠 0·구단 정보 간격 6px·겹침 0·가로 넘침 0 ×2뷰포트) · `[scout]` 11항목(4구성 좌/중/우·변형 W 측면 우위·운영 문구·팁 3줄·경계 줄·주 루트 강조·루트별 주력 선수) · `[ui]` 12항목(2뷰포트 × 6탭 넘침 0·스크롤·콘솔/HTTP 오류 0). `DS_ONLY=ver,book,...` 로 절 단위 실행.
> ⑦ **라이브 반영 — 2026-12-09** · 커밋 `b1e8235`(기능 `00da046`) · Pages **built**
>   · `https://hojin8811-dev.github.io/Dot-soccer/?v=127&b=142`
>   · **라이브 md5 7/7 일치** — index · sw · css/v127 · js/data · js/game · js/i18n · manifest
>   · **라이브 `scripts/v127_check.py live` 79/79 PASS** — 로컬과 같은 7절(ver·book·auto·guide·home·scout·ui) 그대로, 라이브 DOM 에서 브리핑 6단계→자동 오픈·6탭 넘침 0·스카우팅 구성별 비중 차이·콘솔/HTTP 오류 0 확인
>   · 캡처(`preview/v127/`, 라이브 20장): `v127-book-{grow,trait,tactic,club,tour,youth}-{844x390,740x360}.png` · `v127-book-youth-bottom-844x390.png` · `v127-auto-open-844x390.png` · `v127-brief-last-844x390.png` · `v127-guide-sheet-740x360.png` · `v127-book-guide-entry-740x360.png` · `v127-home-{844x390,740x360}.png` · `v127-scout-844x390.png`
>   · **남은 것** — 로비 히어로의 `📺 회복 +10 (3/3)` 미니 단추는 740×360 에서 폭이 모자라 말줄임(`회복 +1…`)된다(이번 변경 전부터 있던 것 — 단추 줄바꿈/문구 축약은 다음 손볼 때). 스카우팅 좌·중·우는 선발 11명·감독 전술로 계산하므로 상대 스쿼드가 바뀌면 값도 바뀐다(고정 문구 아님).

> ⑨ **바뀐 파일** — 신규 `css/v127.css`·`scripts/v127_check.py` · `js/game.js`(백과사전 6탭·`bookBody`·`secTutFinish` 자동 연결·가이드/비서실 진입 문구·scoutHTML 운영 줄/주 루트/주력 선수·`v127book` QA 훅) · `js/data.js`(`FORM_OPS` 14종·`DS.scoutReport` 전면 개편) · `index.html`·`sw.js`(`?v=127&b=142` · `CACHE='dot-soccer-v127-20261209-1'` · v127.css 프리캐시) · `manifest.webmanifest` · `js/i18n.js`(TITLES 7개 언어) · `.gitignore`(browser/v120~v127) · 이 문서. **경기 판정식·세이브 형식·인앱결제·i18n 키 무변경.**

> **[v126]** 기준 **v126 (`?v=126&b=141`)** — **체력 가격 개편: 팀 체력 드링크 1,200원/+20 → 600원/+10(지친 선수 +13) · 선수 상세창에 개인 체력 회복 60원/+10** (2026-12-09)
> 호진 님 확정 지시: ① 팀 체력 드링크 **600원 · 회복 +10** ② 선수 상세(playerModal)에 **개인 체력 회복 버튼 `💚 체력 회복 +10 · 60원`** — 그 선수 한 명만 +10(100 상한), 이미 100이거나 금화 60 미만이면 비활성 ③ 옛 `1,200원`·`+20` 하드코딩 문구와 보상형 광고 회복량을 `DRINK_PRICE`/`DS.V106.drinkGain` 기준으로 정리.
> ① **팀 드링크 (`js/data.js` `DS.V106` · `js/game.js`)** — `drinkPrice: 1200 → 600` · `drinkGain: 20 → 10` · `drinkTiredBonus: 5 → 3`(비율 유지, 100 상한 clamp 는 기존 `setCond`). `DRINK_PRICE` 를 **`DS.V106.drinkPrice` 한 곳에서 읽게** 바꿔 숫자가 두 곳에 적혀 어긋나는 일을 없앴다(폴백 600). 홈 체력 바(`condBarHTML`)·체력 모달·메디컬 처방 아이템·상점 드링크는 전부 이미 `DRINK_PRICE`/`drinkGain` 을 읽고 있어 새 값이 자동 반영.
> ② **개인 체력 회복 (`js/game.js` `healOnePlayer` · `playerModal` · `css/v126.css`)** — `DS.V106.healPrice: 60` · `healGain: 10`. 선수 상세의 체력 줄(`.pd-cond`) 오른쪽에 버튼을 붙였다(1군 선수만, 이적 후보·유소년 제외). 누르면 **그 선수만 +10**(상한 100), `S.condition`(선발 11명 평균) 재계산 → `save()` → `playerModal` 재렌더 + `renderAll()` → 토스트 `○○○ 체력 +10 (현재 80)`. 체력 100이면 `disabled` + `체력이 이미 가득 찼습니다`, 금화 60 미만이면 `disabled` + `금화가 부족합니다`. **비활성은 v123 대비 규칙대로 어두운 유리 + 밝은 회녹색 글씨**(반투명 라임 위에 글자가 묻히지 않게). 벤치 선수도 상세창에서 회복할 수 있지만 선발 평균은 그대로다(평균은 선발 11명만).
> ③ **문구·광고 정리** — ⑴ 비서 튜토리얼 ②체력 카드의 옛 `(+20)` 을 `drinkGain` 으로 바꾸고 개인 회복 안내 한 줄을 더했다. ⑵ 로비 이벤트 버튼 `📺 회복 +20` 하드코딩 → `drinkGain`. ⑶ **`js/iap.js` 보상형 광고 `cond.amount: 20 → DS.V106.drinkGain(10)`** + 안내문 `팀 체력 +10` — 버튼에는 `+10` 이라 써 놓고 실제 지급은 +20 이던 불일치를 없앴다(지친 선수 +3 포함 실측). ⑷ i18n 사전 6개 언어의 `체력 드링크 · 1,200 (전원 +20, 지친 선수 +25)` → `600 (+10, +13)`, `체력 드링크 · 체력 +20` → `+10`, `📺 회복 +20 (3/3)` → `+10` 키·번역 동시 갱신(ja `電源` 오역도 `全員` 로 정정).
> ④ **검수 `scripts/v126_check.py` — 로컬 83/83 PASS** — `[ver]` 25항목(버전·캐시버스터 79곳·sw CACHE·v126.css 배선·TITLES 7개 언어·데이터/코드 상수 일치·옛 문구 0) · `[drink]` 18항목(차감 600 · 일반 +10 · 지친 +13 · 96→100 clamp · 모달/로비 바/메디컬 카드 문구 · 금화 600 미만 차단 · 광고 보상량 10·문구·실지급 +10/+13) · `[heal]` 20항목(버튼 존재·문구·체력 100/금화 59 비활성·차감 60·80→90·95→100·평균 60→61·벤치 평균 불변·실제 DOM 클릭 → 토스트/모달/메인 동기화) · `[i18n]` 4항목(6개 언어 키·옛 값 0·en 실제 번역) · `[ui]` 16항목(844×390·740×360 5탭 넘침 0·상세창 체력 줄 한 줄 유지·버튼이 줄 안에·체력 모달 새 값·콘솔·HTTP 오류 0). `DS_ONLY=ver,drink,heal,i18n,ui` 로 절 단위 실행.
> ⑥ **라이브 반영 — 2026-12-09** · 기능 커밋 `15756cb` (후속 `09426d2` 오타·주석 정정, `03eb146` 캡처) · Pages **built**
>   · `https://hojin8811-dev.github.io/Dot-soccer/?v=126&b=141`
>   · **라이브 md5 9/9 일치** — index · sw · css/v126 · js/data · js/game · js/iap · js/i18n · js/i18n/mt-en · manifest
>   · **라이브 `scripts/v126_check.py live` 83/83 PASS** — 절 단위 3회: ①ver·drink **44/44** ②heal **20/20** ③i18n·ui **19/19** (로컬도 83/83 동일)
>   · 캡처(`preview/v126/`, 라이브 10장): `v126-player-modal-{844x390,740x360}.png` · `v126-heal-modal-844x390.png` · `v126-heal-after-844x390.png` · `v126-heal-disabled-844x390.png` · `v126-cond-modal-{844x390,740x360}.png` · `v126-medical-844x390.png` · `v126-home-{844x390,740x360}.png`
>   · **남은 것** — 개인 회복 버튼은 1군 선수 상세창에만 있다(이적 후보·유소년·경기 중 교체창에는 없음). '지친 선수' 판정은 `DS.V106.tiredAt 45` 미만, 드링크 지친 보너스는 40 미만이라 40~44 사이 선수는 보너스 없이 +10(둘 다 v106 부터의 값으로 이번에 건드리지 않았다). 회복 수치를 다시 조정할 때는 `DS.V106`(drinkPrice·drinkGain·drinkTiredBonus·healPrice·healGain) 한 곳만 고치면 화면·광고·문구가 함께 따라온다.
> ⑤ **바뀐 파일** — 신규 `css/v126.css`·`scripts/v126_check.py` · `js/data.js`(V106 가격·회복량·healPrice/healGain) · `js/game.js`(DRINK_PRICE 출처 단일화·healOnePlayer·상세창 버튼·condheal 핸들러·튜토리얼/로비 문구·v126 QA 훅) · `js/iap.js`(광고 회복량) · `js/i18n.js`(TITLES 7개 언어 v126) · `js/i18n/mt-{en,ja,zhtw,vi,es,pt}.js`(드링크·회복 문구) · `index.html`·`sw.js`(`?v=126&b=141` · `CACHE='dot-soccer-v126-20261209-1'` · v126.css 프리캐시) · `manifest.webmanifest` · 이 문서. **경기 판정식·세이브 형식·인앱결제 가격·다른 시스템 수치는 무변경.**

> **[v125]** 기준 **v125 (`?v=125&b=140`)** — **개성(특기) 8종 실효 + 상세보기 `+효과` · 각성 1단계 = 잠재 +2 · 즉시 OVR +1 · 미출전 벤치 경험치 50% · 스페셜 비서 11명 상시 버프 2줄(공통 경기 수익 +5% + 개성) · 구단주 응원 팩 매 시즌 지원금 1,500 · 비서 전신 36장 흰색 잔여물 정리** (2026-12-09)
> 호진 님 지시 5건 + 추가 지시 3건: ① 개성(특기) 8종에 실제 효과 + 선수 상세보기 `+효과` ② 선수 각성(한계 돌파) 보상 강화 — 잠재 +2 · 즉시 OVR +1 ③ 미출전 벤치 선수 경기 경험치 50% ④ 구단 상점 스페셜 비서 포메이션 조건 폐지 → **공통 '경기 수익 +5%' + 개성 1줄** 상시 버프(비서실·상점 카드·결제 확인 모두 2줄) ⑤ 구단주 응원 팩 **매 시즌 시작 지원금 +1,500** ⑥ 상점 안내문 `스페셜 비서 11명 · 기본 비서(강준호)` 정정 ⑦ **비서 전신 36장 흰색 잔여물(흰 테 + 실루엣 틈의 불투명 흰 덩어리) 제거**.
> ① **개성 실효 (`js/data.js` TRAITS · `js/match.js` · `js/game.js`)** — v124까지 개성은 생성 시 기본기 ±1과 훈련 배율에만 쓰여 **경기 중에는 보이지 않았다**. 이제 `TRAITS[i].fx`(엔진이 읽는 계수)와 `fxText`(화면 문구)를 한 곳에 두고, match.js 의 `tfx(p, 키)` 하나로만 더한다(판정식·확률 구조 무변경).
>   · 승부사 `clutch` 80분 이후 슛 정확도·xG ×1.05 · 질풍 `gale` 이동·가속 ×1.03 · 예술가 `artist` 패스 오차 ×0.94 · 투혼 `spirit` 태클·경합 ×1.04 · 지휘관 `leader` 필드에 있으면 팀 압박 ×1.02(`recountLocks` 가 `leaderOn` 갱신) · 냉철 `cool` 경고·퇴장 확률 ×0.75(폭군 `brute` ×1.30) · 괴짜 `odd` 드리블 +4%p · 슛 ×1.04 · 성실 `diligent` 훈련 ×1.10(기복 ×0.94).
>   · `DS.trainMultOf` 가 `fx.train` 을 읽도록 바꿔 훈련 배율의 단일 출처를 지켰다(성실 +10% · 기복 −6% · 투혼 +4% — v124 값 그대로).
>   · 선수 상세보기 `특기` 행 = **`예술가 (패스 오차 −6% · 볼 터치 안정)`** 처럼 이름 + 실제 효과(`DS.traitFxText`). 엔진 계측 `M.v125()`(적용 횟수·필드 위 개성) 추가 — 실측 한 경기: 예술가 18 · 투혼 336 · 질풍 42,272회.
> ② **각성 보상 강화 (`js/data.js` `potOf` · `DS.awakenOvrUp` / `js/game.js` `awakenInfo`·`doAwaken`·`passiveHTML`)** — `potOf` 가 **각성 1단계당 +2**(최대 5단계 = +10, 99 clamp). `doAwaken` 은 각성 직후 `DS.awakenOvrUp` 으로 **주 가중치 기본기(s·t·p)에 소수 성장(0.04씩)을 넣어 rawRating 을 정확히 +1** 올린다(잠재 상한 안에서만 · 능력치 10/OVR 99면 0). 모달에 `▲ 1단계마다 잠재 +2 · 즉시 OVR +1 · 패시브 상한 +1` + `다음 잠재 N`. 실측 56→58 / OVR 56→57, 2단계도 57→59 / 57→58. **각성 뒤에는 새 잠재까지 2만큼 더 자라야 다음 돌파가 열린다**(기존 '잠재 상한 도달 필요' 규칙 유지).
> ③ **벤치 경험치 50% (`js/game.js` `awardMatchExp`)** — `S.bench` 에 있었지만 `res.ratings` 에 없는 **미출전** 선수에게 평점 6.0 기준 기본 EXP의 **50%**를 지급(`bench:true, benchPct:50`). 체력 소모 없음, `apps`·평점·시즌 기록에는 넣지 않는다(경기 뛴 것으로 치지 않음). 결과서 경험치 줄에 **`벤치 50%`** 태그, 안내문도 갱신. 실측: 실제 경기 결과서 expGain 18행 중 7행이 벤치, 전부 50% 표기.
> ④ **스페셜 비서 개편 (`js/v107.js` SEC · `js/game.js` secLines · `js/iap.js`)** — 포메이션 조건(`4-4-2 일 때`) **폐지**. `SEC_COMMON = {k:'income', v:0.05, label:'경기 수익 +5%'}` + 비서별 `own` 1줄:
>   · 한하늘 경기 EXP +6% · 서예린 스폰서 수입 +4% · 나윤슬 팬 획득 +10% · 윤세라 상대 결정력 −2% · 강이든 훈련 성장 +5% · 백주아 시즌 상금 +3% · 도하윤 스카우트 후보 +1명 · 임소미 전술 카드 코스트 −2 · 유하린 이적 영입 할인 4% · 문세경 경기 후 체력 회복 +1 · 채린 유소년 성장 +5%.
>   · `V.secSub(id, key)` 가 공통+개성 합산, `V.secLines(id)` 가 2줄, `V.secActive()` 는 항상 null(포메이션 조건 없음). game.js 는 기존 키(income·sponsor·fans·exp·youth·scout·card·recover·prize·oppxg)에 **train·nego 두 키를 새로 연결**(훈련 EXP·이적 영입가 `marketFee`), match.js 는 `secMain` 페이로드와 `secLv()` 를 제거.
>   · 비서실 2줄(공통/개성 + `상시`), 상점 카드 `.ib-buffs` 2줄(말줄임 0), 결제 확인 `.ic-buffs` 2줄. 상점 안내문 `스페셜 비서 11명 · 기본 비서(강준호)는 무료`로 정정하고 옛 문구('10명'·'한하늘 기본')를 전수 정리. 한하늘 썸네일은 v122 리뉴얼 의상(에메랄드 재킷·아이보리 블라우스)과 일치 확인.
> ⑤ **구단주 응원 팩 (`js/iap.js` · `js/game.js` `newSeason`)** — 상품 sub/feats 에 **`매 시즌 시작 지원금 +1,500`** 추가(최초 지원금 3,000 유지). 새 시즌 전환 때 `iapOwns('owner_pack')` 이면 `S.money += 1500` + 로그 `S{n} 구단주 지원금 +1,500` + 토스트.
> ⑥ **비서 전신 36장 흰색 정리 (`scripts/v125_defringe.py`)** — 원인 둘: ⑴ 알파 경계 1~3px 의 **흰 테(halo)**, ⑵ 팔·몸통·다리 사이처럼 실루엣이 감싼 틈에 **불투명 순백 덩어리**(sp_03_full_1 허리 쐐기 · sp_04_full_2 다리 사이 등 9장). 거리변환으로 경계 2.2px 띠만 3.4px 안쪽 색으로 바꾸고, **평평한 순백(min≥246·휘도 표준편차 ≤3·둘레 어두움 ≤130) 덩어리**만 투명화한 뒤 경계 스펙클을 지운다. **흰 셔츠·블라우스·장갑·드레스는 그늘·주름 때문에 평평하지 않아 보존**(비교 시트 `browser/v125/v125-sec-full-36.png`). 측정: 어긋난 흰 테 8,062px → 1,676px(79% 감소), 흰 덩어리 9장 → 0, 전신 36장 총 1.7MB·장당 ≤74KB.
> ⑦ **검수 `scripts/v125_check.py` — 로컬 113/113 PASS** — `[ver]` 버전·캐시버스터·v125.css·TITLES 7개 언어·옛 문구 0 · `[trait]` 개성 10종 fx/문구(8종 중복 0)·훈련 배율·상세보기 `(효과)`·엔진 적용 횟수(예술가·투혼·질풍) · `[awaken]` 잠재 +2 표(80→90)·clamp 99·모달 문구·즉시 OVR +1·2단계·5단계 상한 · `[bench]` 50%·평점 6.0·apps 미포함·실제 결과서 7행 · `[sec]` 11명 2줄·공통 +5%·개성 11종·포메이션 무관·페이로드(상대 결정력·카드)·경기 수익 실제 +5%(2,311→2,427)·비서실 2줄 · `[shop]` 카드 11장 2줄·말줄임 0·안내문 11명/강준호·결제 확인 2줄 · `[owner]` 문구·미보유 0·보유 +1,500 로그 · `[art]` 36장 높이/알파/흰 테 총합/흰 덩어리 0/브라우저 로드 · `[ui]` 844×390·740×360 5탭 + 상점 넘침 0·콘솔 0.
> ⑨ **라이브 반영 — 2026-12-09** · 커밋 `f0204b2` · Pages **built**
>   · `https://hojin8811-dev.github.io/Dot-soccer/?v=125&b=140`
>   · **라이브 md5 10/10 일치** — index · sw · css/v125 · js/data · js/game · js/match · js/v107 · js/iap · manifest · assets/secretaries/sp_03_full_1
>   · **라이브 `scripts/v125_check.py live` 112/112 PASS** — 절 단위 3회: ①ver·trait·awaken **64/64** ②bench·sec·shop·owner **37/37** ③art·ui **11/11** (로컬 113/113 — 라이브는 비교 시트 검사 1항목 제외)
>   · 캡처(`preview/v125/`): `v125-live-trait-modal-844x390.png` · `v125-live-awaken-modal-844x390.png` · `v125-live-sec-room-844x390.png` · `v125-live-shop-sec-844x390.png` · `v125-live-shop-confirm-844x390.png` · `v125-live-shop-740x360.png` · `v125-live-home-{844x390,740x360}.png` · `v125-sec-full-36.png`(전신 36장 정리 후)
>   · **남은 것** — 각성은 '잠재 상한 도달' 뒤에만 열리므로 v125에서 상한이 +2씩 올라 다음 돌파까지 성장이 한 단계 더 필요하다(의도). 흰 유니폼 비서(sp_02)는 옷 자체가 흰색이라 경계 흰 픽셀이 일부 남는다(실루엣 안 흰 덩어리는 0). 스페셜 비서 개성 효과는 한 명만 장착되므로 중첩 없음.
> ⑧ **바뀐 파일** — 신규 `css/v125.css`·`scripts/v125_check.py`·`scripts/v125_defringe.py` · `js/data.js`(TRAITS fx/fxText·traitFxOf/traitFxText·trainMultOf·potOf +2·awakenOvrUp) · `js/match.js`(tfx·개성 7곳·leaderOn·v125t/M.v125·secMain/secLv 제거) · `js/game.js`(특기 행·각성·벤치 EXP·비서 2줄/페이로드·train/nego 연결·owner 지원금·v125 QA 훅) · `js/v107.js`(SEC 2줄 개편) · `js/iap.js`(카드·결제 확인 2줄·안내문·owner 문구) · `js/i18n.js`(TITLES 7개 언어) · `index.html`·`sw.js`(`?v=125&b=140` · `CACHE='dot-soccer-v125-20261209-1'` · v125.css 프리캐시) · `manifest.webmanifest` · 비서 전신 36장 재작성 · 이 문서. **경기 판정식·세이브 형식(필드 추가만)·인앱결제 가격·i18n 키 무변경.**

> **[v124]** 기준 **v124 (`?v=124&b=139`)** — **감독 승급 사다리(1부 우승 동→은 · 클럽 월드컵 은→금 · 국가대표 월드컵 금→레전드) · 레전드 감독 7명 전용 오라 · 대회 위계 정리(월드컵 = 끝판왕) · 경기 중 [자동] 유지 · 방출·계약 창구(나이·잠재·성향 + 선수 상세) · 선수별 시즌/통산 기록 · 올라운더 4종** (2026-12-09)
> 호진 님 지시(#2718·#2729·#2734·#2739·#2753·#2764·#2800·#2816·#2827): ① 감독 등급별 차등 + 영입가 전체 상향 ② 레전드 감독 7명 각기 다른 전용 오라 + 승급 레전드 오라 추첨 ③ 대회 위계(월드컵 > 클럽 월드컵) + 감독 승급 사다리 ④ 경기 중 [자동] 유지 ⑤ 방출·계약 창구에 나이·잠재·성향 + 선수 상세 ⑥ 선수별 포지션 맞춤 시즌/통산 기록 ⑦ 올라운더 — 이적/방출 표식 · 새 게임 25세 2명 · 몸값 +20% · 교체 투입 +5%.
> ① **감독 등급 = 값 (`js/data.js`)** — 영입가를 **동 3,000 · 은 6,500 · 금 14,000 · 레전드 30,000** 으로 전면 상향(이전 1,200·3,200·6,800·14,000). 육성 배율은 v123까지 **모든 감독이 +28%/+12% 한 값**(`MGR_EXP_MULT`/`MGR_YOUTH_MULT` 하드코딩)이었는데, 이제 **등급이 값을 정한다** — `MGR_TIER_EXP` · 동 유소년 +10%/선수 +5% · 은 +16%/+10% · 금 +23%/+15% · 레전드 +30%/+20%. 감독 개성(육성 성향·능력치 분배)은 그대로. 카드 문구(`DS.growthChips`)가 실제 값을 읽으므로 감독실·마이팀·영입 카드가 전부 자동으로 맞는다. 감독실 안내문도 *"등급은 육성 EXP와 영입가에 반영되고, 전술 차이는 3축뿐"* 으로 정정.
> ② **레전드 전용 오라 7종 (`js/data.js` `LEGEND_AURAS`)** — 내장 레전드 감독에게 하나씩: 조영광 `패스의 그물`(패스 오차 -10% · 슛 정확도 +2%p) · 하태봉 `철벽 요새`(상대 xG -0.045 · 수비 +3) · 유일한 `냉정한 결정력`(슛 정확도 +3.5%p · 박스 xG +0.018) · 문세진 `폭풍 윙백`(압박 +2.5 · 모멘텀 +6) · 배영달 `무패의 균형`(상대 슛 정확도 -3%p · 세트피스 xG +0.010 · 카드 -1) · 명재현 `하프스페이스 창의`(패스 오차 -6% · 슛 정확도 +2.5%p · 모멘텀 +4) · 백서진 `6초 압박`(압박 +3 · 상대 xG -0.02 · 수비 +1.5). **경기 엔진이 그대로 읽는 값**(`cfg.v42` 페이로드: mgrAcc·mgrBoxXg·mgrPress·mgrDef·mgrSetpiece·oppXgCut·oppAccCut·momStart·cardCost + 새 키 `passErrCut`)만 써서 판정식·확률 구조는 바꾸지 않았다. 감독실에 오라 카드(이름+효과 1줄), 마이팀 감독 카드에 오라 칩.
> ③ **대회 위계 (`js/data.js` `CWC_CLUBS` · `js/v107.js` `V.WC.teams`)** — 클럽 월드컵 base **82~88**(실효 90~96) · 국가대표 월드컵 base **86~93**(실효 94~101, `AI_EFF_BONUS 8`). 평균 89.5 vs 84.5로 월드컵이 한 단계 위다.
> ④ **감독 승급 사다리 (`js/game.js`)** — `S.mgrPromo[mgrId] = { rarity, auraKey, season }` 에 저장. **1부 리그 우승 → 동급이면 은급** · **클럽 월드컵 우승 → 은급이면 금급** · **국가대표 월드컵 우승 → 금급이면 레전드 + 오라 7종 무작위 추첨**. `effectiveManager(id)` 가 승급을 입힌 사본(등급·오라·EXP)을 돌려주고 `mgr()` 이 그것을 쓰므로 등급 배지·EXP·카드·경기 페이로드가 한 곳에서 맞는다. 승급은 로그·토스트·**결과서 금색 카드**(`r.promo`)·**시즌 결산 승급 줄**(`rv.promo`)로 알리고, 감독실 카드에 `▲ 승급` 배지. `normalize()` 가 옛 세이브에 `S.mgrPromo`·`p.careerStats` 기본값을 채운다.
> ⑤ **경기 중 [자동] 유지 (`js/game.js`·`js/match.js`)** — `localStorage['ds.matchAuto']` 에 켜짐/꺼짐을 남기고, 킥오프 뒤 `M.setAutoState()` 로 **말없이** 되살린다(`#m-auto.on`). 한 번 켜 두면 다음 경기도 켜진 채, 다시 누르면 꺼진 채로 유지.
> ⑥ **방출·계약 창구 (`js/game.js` renderShop `secOut`)** — 선수 줄에 **`24세 · 잠재 79 · 🧊냉정`** 을 기본 표기(성향은 7종 아이콘+이름, 색은 성향색). 초상화·이름 영역을 `<button class="sl-open" data-act="player">` 로 묶어 **누르면 선수 상세(playerModal)** 가 열리고 `[내놓기]`·`[즉시 …]` 는 그대로. 844×390·740×360 실측 행 높이 37.9px · 가로 넘침 0 · 정보 줄 잘림 0.
> ⑦ **선수별 시즌/통산 기록 (`js/match.js`·`js/game.js`)** — 경기 엔진이 선수마다 `rt`(선방·태클·차단·블록·클리어·키패스·패스·경합 + **슛·유효슈팅**)를 계속 세고, 종료 때 `ratings` 한 줄에 `apps·goals·assists·shotsOn·keyPasses·clears·intercepts·tackles·blocks·saves·goalsAgainst·cleanSheet·mom·rating` 을 싣는다. `awardMatchExp` 가 `mergeStatRec` 하나로 **시즌(`S.stats.by`)** 과 **통산(`p.careerStats`)** 에 같이 쌓는다(통산은 새 시즌에도 유지). `playerModal` 에 포지션 맞춤 표 — 공격수(출전·골·도움·유효슈팅·평균 평점·MOM) · 미드필더(…키패스·인터셉트…) · 수비수(…클리어·태클/블록·무실점…) · 골키퍼(출전·선방·무실점·실점·평균 평점·MOM). **상세보기에서만** 보이고 목록 줄에는 넣지 않는다(#2764).
> ⑧ **올라운더 (`js/data.js`·`js/game.js`·`js/match.js`)** — ⑴ 이적시장 카드·스카우트 보고·방출 창구·벤치 카드에 **🔄 올라운더** 표식. ⑵ 새 게임 초기 18명에 **25세 올라운더 2명**(선발 RWF = 공격+미들 `atk` 세트 / 벤치 LB = 미들+수비 `def` 세트). ⑶ `DS.marketValue` 에 올라운더 **×1.20** — 영입가·내놓기·즉시 방출가가 같은 잣대(+20%, #2800). ⑷ 경기 중 **교체 투입된 올라운더는 그 경기만 능력치 ×1.05**(#2816 "5퍼콜", 세이브 원본은 그대로, 중계에 한 줄 안내).
> ⑨ **검수 `scripts/v124_check.py` — 로컬 184/184 PASS** — `[ver]` 버전·캐시·v124.css·TITLES 7개 언어·가격/EXP 표 정적 · `[mgr]` 영입가 4등급·등급별 EXP 8값·감독실 카드 실제 표기 · `[aura]` 오라 7종(중복 0·감독 7명 배정·fx 키 유효·페이로드 반영·마이팀 칩) · `[promo]` 사다리 3단(잘못된 칸 차단·EXP 승급 반영·세이브 유지·새로 열어도 유지·감독실 배지·시즌 결산 실제 경로) · `[tier]` base/eff 4구간·평균 차 5.0 · `[auto]` 켜짐/꺼짐 다음 경기 유지 · `[rel]` 18행 전 행 나이·잠재·성향·넘침 0·상세 열림·즉시 버튼 활성(2뷰포트) · `[rec]` 4포지션 그룹 항목·통산 누적 · `[match]` ratings 14필드·시즌/통산 누적·새 시즌 통산 유지 · `[ar]` 스타터 2명(25세·atk/def)·몸값 ×1.20·이적 카드/벤치 표식·교체 ×1.05 · `[ui]` 2뷰포트 5탭 넘침 0·콘솔 오류 0. `DS_ONLY=mgr,aura,...` 로 절 단위 실행.
> ⑩ **바뀐 파일** — 신규 `css/v124.css`·`scripts/v124_check.py` · `js/data.js`(가격·등급별 EXP·레전드 오라·CWC 전력·올라운더 몸값·스타터 2명) · `js/v107.js`(월드컵 8팀 전력) · `js/game.js`(effectiveManager/승급 사다리·오라 페이로드·감독실/마이팀 카드·[자동] 저장·방출 창구 줄·선수 기록·올라운더 표식·QA 훅) · `js/match.js`(rt 슛·유효슈팅·ratings 세부 기록·교체 투입 ×1.05·`passErrCut`·`setAutoState`) · `js/i18n.js`(TITLES 7개 언어) · `index.html`·`sw.js`(`?v=124&b=139` · `CACHE='dot-soccer-v124-20261209-1'` · v124.css 프리캐시) · `manifest.webmanifest` · 이 문서. **경기 판정식·세이브 형식(필드 추가만)·인앱결제 가격·i18n 키는 무변경.**
> ⑪ **라이브 반영 — 2026-12-09** · 커밋 `96bb72d` · Pages **built**
>   · `https://hojin8811-dev.github.io/Dot-soccer/?v=124&b=139`
>   · **라이브 md5 7/7 일치** — index · sw · css/v124 · js/data · js/game · js/match · manifest
>   · **라이브 `scripts/v124_check.py live` 184/184 PASS** — 절 단위 6회 실행 ①ver·mgr·aura·tier **75/75** ②auto·rel **30/30** ③promo **21/21** ④rec·match **21/21** ⑤ar **14/14** ⑥keep·ui **23/23** (로컬 동일 184항목: 29+53+44+21+27+10)
>   · 캡처(`preview/v124/`, 라이브 12장): `v124-live-{home,squad}-{844x390,740x360}.png` · `v124-live-room-{aura,promo}-{844x390,740x360}.png` · `v124-live-out-{844x390,740x360}.png` · `v124-live-record-{844x390,740x360}.png`
>   · **남은 것** — 이적시장 카드의 올라운더 표식은 매물이 올라온 창에서만 보인다(창 닫힘 상태에서는 매물 자체가 없음). 승급 오라 추첨은 균등 확률(7분의 1)이고 다시 뽑는 수단은 없다(원하면 '오라 재추첨' 아이템으로 열 수 있음). 마이팀 피치 토큰에는 🔄 를 붙이지 않았다(얼굴·이름·배지가 이미 빽빽함 — 벤치 카드·상세·이적/방출 창구에만 표식).

> **[v123]** 기준 **v123 (`?v=123&b=138`)** — **비서 첫 브리핑 '쭈욱 설명' · 마이팀 상단 주급 칩 둘째 줄 · 전체+사선 피치 레이어 정합 · 하프타임 팀 토크 열기 · 극장 슛 일러는 골일 때만 · 홈 상단 두 배너 한 줄 · 커스텀 전술 ↔ 터치라인 지시 동기화(공격 성향 포함)** (2026-12-09)
> 호진 님 제보 7건: ① *"여기 누르라고 한뒤 들어가면 그걸로 끝임ㅋㅋ · 그냥 쭈욱 설명만 하게해"* ② *"주급을 한칸내려 전력이 안보여"* ③ *"전체+사선에서 선수가 라인 밖(트랙·관중석)에 서 있음"* ④ *"하프타임 팀 토크가 안열려"* ⑤ *"극장슛이 터지지 않았는데 일러가 뜸"* ⑥ *"맞아 상단 그게 뜨면 다음경기 부분이 접히잖아"* ⑦ *"커스텀 전술지시를 저장을 했는데 여긴 그대로야" + "커스텀에도 공격적 수비적 부분도 넣고"*.
> ① **비서 첫 브리핑 (`js/game.js` `secTutDef`·`secTutPanelHTML`)** — 중간 이동 링크를 전부 걷어냈다: 1단계의 다섯 줄 요약(`secTutRowsHTML`)과 각 단계의 `go`/`go2` 이동 행(`secTutJumpHTML`) **함수째 삭제**. 1단계 문구를 *"꼭 챙기셔야 할 것 **다섯 가지만** 차례대로 짚어 드릴게요. 아래 **다음 ›**을 누르면 한 단계씩 넘어가요 — 끝까지 쭉 들어보세요!"* 로 바꾸고, 마지막 단계도 *"킥오프를 누르면 첫 경기가 시작돼요"* 로 설명형. **1/6 → 6/6 → [시작]**(`secTutFinish`)까지 설명만 이어지고, 브리핑 안을 눌러도 화면이 튕기지 않는다. `건너뛰기`·`이전`·`다음 ›`·`시작`·비서실 다시 보기는 그대로. (v102에서 8→6단계로 줄인 구성 유지 — 단계 수는 `secTutDef().length` 가 단일 출처.)
> ② **마이팀 상단 줄 (`js/game.js` renderSquad · `css/v123.css`)** — 첫 줄에 [기본|마스터] · 모드 힌트 · `4-4-2D · 조직력 94 · 전력 72` · [주급 -1,000] 이 한 줄에 몰려 폭이 모자라면 `.sq-org`(전력)가 … 로 잘렸다. 주급 칩을 **둘째 줄(팀컬러 바 오른쪽 끝)** 로 내리고, 첫 줄에서 포메이션·조직력·전력은 `flex:0 0 auto`(절대 안 잘림) · 모드 힌트만 양보(ellipsis). 둘째 줄 높이는 그대로 24px(세로 증가 0). 실측 844×390·740×360 × 기본/마스터 = 4조합 모두 **전력 잘림 0px**.
> ③ **전체 + 사선 뷰 (`js/match.js` `M.setView`)** — `setView` 가 `isoCalc()` 로 눌림(`ISO.t`: 중계 0.80 ↔ 전체 0.54)만 바꾸고 **구워 둔 정적 피치 레이어(`buildPitchLayer`)를 다시 굽지 않아**, 피치·라인은 옛 눌림, 선수·공은 새 눌림으로 그려져 **선수가 라인 밖(트랙·관중석)에 서 보였다**. 눌림이 달라졌으면 레이어를 다시 굽게 고쳤다(같은 값이면 재작성 0). QA 훅 `M.v123Iso()`(선수 22명 화면좌표·피치 코너·레이어 재작성 횟수) 추가. 실측: 전환 시 `builds` 4→5, 선수 22명 전원 다이아몬드 안, **그려진 흰 라인 19/20 지점이 코너와 일치**(4px 탐색) · 중계 복귀도 동일.
> ④ **하프타임 팀 토크 (`js/game.js` `talkHTML`·`v113TalkOpen`)** — [자동 개입] 중이거나 이미 지난 경기는 시트가 자동으로 뜨지 않는데, 교체창·추천서 안의 회색 상자(`.tt-box.quiet`)가 **죽은 `<div>`** 라 고를 길이 없었다 → 상자를 **버튼(`data-act="wktalkopen"`)** 으로 바꿔 누르면 `v113TalkOpen(true)`(자동·1회 제한 무시)로 시트가 열린다. `#modal`(z 40)이 `#m-overlay`(z 55)보다 아래라 `body.tt-above` 로 60까지 올렸다(closeModal 에서 해제). 고르면 `v113HalftimeAfter()` 가 하프타임 창을 다시 그려 **고른 한마디가 표시**된다.
> ⑤ **극장 슛 일러 (`js/match.js` 슛 발사부)** — 85분 이후 슛은 **발사 순간** `webtoonCutin('late', '⏱ 극장 슛!')` 를 깔아, 선방·골대 밖으로 끝나도 골이 터진 줄 알았다. 발사 순간 카드는 **헤더 찬스만** 남기고(슬로우모션 `v62Slowmo('late')` 는 유지), 85분+ **실제 골은 `goal()` 의 `cele`(🏆 CELEBRATION)**, 실제 선방은 기존 조건(패리·xg≥0.30)의 `save` 로만 알린다. 실측: 골 아닌 86분 슛 → `wcutTag.late` 0 · '극장 슛' 문구 0 · 스코어 변화 0 / 실제 86분 골 → `cele` 1.
> ⑥ **홈 상단 (`js/game.js` renderHome · `css/v123.css`)** — 비서 배너(30px)와 주간 디비전 배지(40px)가 **두 줄로 쌓여 83px** 를 먹어 '다음 경기' 히어로가 접히고 팀 이름 줄이 킥오프 버튼 뒤로 말렸다 → 둘을 **한 줄 `.lb-toprow`(35px)** 에 나란히 앉히고 배지는 라벨을 덜어 30px 로 압축(승점만 남김). 히어로 `min-height` 150/140px, `.lb-teams` 44/42px 로 팀 줄이 잘리지 않게. 실측 844×390 히어로 214px · 740×360 202px(이전 192/162), **팀 줄 ↔ 킥오프·체력 겹침 0**, 팀 이름 ellipsis 0, 타일과 높이 정렬.
> ⑦ **커스텀 전술 ↔ 터치라인 지시 (`js/game.js` `ctacTouchSync`·`ctacHTML`·`ctactouch`)** — 마이팀의 `S.ctac`(라인·압박·측면)만 바꾸고 `S.touch`(경기 중 드로어가 읽는 값)는 건드리지 않아 *"저장했는데 여긴 그대로"* 였다. ⑴ `ctac` 슬라이더·`ctacpreset`·`ctacload` 마다 `line ≤25 내리기 / ≤60 표준 / >60 올리기` · `press ≤25 낮음 / ≤60 보통 / >60 전방 압박` 으로 **`S.touch` 동기화**(진행 중 경기면 `M.setTouch`·`M.setCustomTactics` 즉시). ⑵ 저장칸(`ctacSaves`)에 `touch`(성향 포함)를 함께 담고, 옛 칸은 매핑으로 복원. ⑶ **공격 성향(수비적·균형·공격적·총공세)** 칩을 전술·지시 카드 맨 위에 추가(`data-act="ctactouch"`, `S.touch.mentality`), 프리셋에도 성향(표준=균형·하이프레스=공격적·선수비 역습=수비적·측면 공세=공격적). 실측: 라인 100·압박 0·성향 공격적 → 저장 → 다른 값 → 불러오기 복원 → **경기 중 드로어가 '공격적/올리기/낮음'** 그대로 표시(2뷰포트) · 패널 가로 넘침 0.
> ⑧ **비활성 버튼 대비 (`css/v123.css`)** — `.btn[disabled]` 이 `opacity:.42` 뿐이라 **밝은 라임 primary 배경이 반투명하게 남고 글자가 묻혔다**(감독실 명재현 `14,000`). 비활성 primary 는 **어두운 초록 바탕(`#1b3b2e`) + 밝은 글씨(`#c7e2d3`, 테두리 rgba .30) · opacity 1** 로, 그 밖의 비활성 버튼도 **어두운 유리 + 회녹색 글씨**로 통일했다. 실측: 감독실 비활성 가격 글자 대비 **7.06:1(844×390) · 6.91:1(740×360)**, 버튼 픽셀 평균 밝기 59~60(이전 밝은 라임), 살 수 있는 버튼은 그대로 라임.
> ⑨ **검수 `scripts/v123_check.py`** — 기존 v122 검수(전신 48장·12명 무대 3포즈·결과서/이벤트 6종·경기 중 제보·뷰포트 4종) 전부 유지 + **새 7개 절** `[tut]`(1/6→6/6→시작·이동 링크 0·브리핑 안 눌러도 그대로) `[squad]`(전력 잘림 0·주급 둘째 줄) `[iso]`(레이어 재작성·22명 다이아몬드 안·흰 라인 픽셀 일치) `[talk]`(자동 개입 중 상자 클릭→시트→선택 반영) `[cutin]`(골 아닌 86분 슛 일러 0·실제 골은 cele) `[home]`(두 배너 한 줄·겹침 0) `[ctac]`(성향·라인·압박 동기화·저장/불러오기·드로어 반영) `[ct]`(비활성 버튼 대비 ≥ 4.5:1). `DS_ONLY=tut,squad,...` 로 절 단위 실행 가능.
> ⑪ **라이브 반영 — 2026-12-09** · 커밋 `0e53a5b` · Pages **built**
>   · `https://hojin8811-dev.github.io/Dot-soccer/?v=123&b=138`
>   · **라이브 md5 6/6 일치** — index · sw · css/v123 · js/game · js/match · manifest
>   · **라이브 `scripts/v123_check.py live` PASS** — 절 단위 6회 실행(공통 [ver]·[art] 포함): ①art·tut·squad·iso **127/127** ②talk·cutin **60/60** ③home·ctac·ct **96/96** ④def·stage **72/72** ⑤rep **52/52** ⑥ev·match·ui **128/128** (= 535/535, 로컬 전체 1회는 **357/357**)
>   · 캡처(`preview/v123/`, 라이브 22장): `v123-live-brief-step{1,6}-{844x390,740x360}.png` · `v123-live-squad-master-{844x390,740x360}.png` · `v123-live-match-full-iso-{844x390,740x360}.png` · `v123-live-talk-{half,sheet,picked}-844x390.png` · `v123-live-cutin-late-goal-844x390.png` · `v123-live-home-banner-badge-{844x390,740x360}.png` · `v123-live-ctac-{panel-844x390,panel-740x360,drawer-844x390}.png` · `v123-live-mgr-disabled-{844x390,740x360}.png` · `v123-live-shop-disabled-844x390.png` · `v123-live-result-844x390.png` · `v123-live-contact-36.png`
>   · **남은 것** — 주간 배지 압축본은 '승점'만 남기고 '남은 시간' 라벨을 덜었다(값은 그대로 보인다). 하프타임 드로어에서 바꾼 값을 마이팀 `ctac` 으로 되돌려 쓰지는 않는다(마이팀 → 경기 방향만 동기화). 브리핑은 6단계 구성 그대로다.
> ⑩ **바뀐 파일** — 신규 `css/v123.css`·`scripts/v123_check.py` · `js/game.js`(첫 브리핑·마이팀 상단 줄·팀 토크·홈 상단·커스텀 전술/터치 동기화) · `js/match.js`(setView 레이어 재작성·`M.v123Iso`·극장 슛 카드 조건) · `index.html`·`sw.js`(`?v=123&b=138` · `CACHE='dot-soccer-v123-20261209-1'` · v123.css 프리캐시) · `manifest.webmanifest` · `js/i18n.js`(TITLES 7개 언어) · 이 문서. **경기 엔진의 판정·세이브 형식·인앱결제 가격·i18n 키는 무변경.**

> **[v122]** 기준 **v122 (`?v=122&b=137`)** — **구단 비서 12명 전신 3포즈 · 모든 보고·결과서·이벤트에 전신 브리핑 · 새 기본 비서 강준호 · 한하늘 스페셜 승격** (2026-12-08)
> 호진 님 지시: ① 비서 전원(기본 + 스페셜) **전신 3포즈**를 만들고 보고할 때마다 포즈가 바뀌게 ② **남자 기본 비서**를 새로 넣고 그를 기본으로 ③ **한하늘은 더 예쁜 단장**으로 ④ **경기 결과서 창**도 전신 ⑤ **돌발 이벤트·다른 것도** 전부 ⑥ 마지막에 **한하늘도 스페셜**로.
> ① **전신 아트 36장 + 초상화 12장 (`assets/secretaries/`)** — 새로 그린 **투명 WebP**(높이 1071px · 알파 · 8~63KB · 총 1.4MB). 한하늘은 **에메랄드 테일러드 재킷 + 아이보리 블라우스 + 크림 A라인 스커트 + 금색 벨트**의 새 단장으로 다시 그리고 초상화(`sec_haneul.webp`)도 같은 옷으로 교체. `sec_haneul_full.webp`(1포즈)은 **같은 파일명 유지**(하위 호환) + `_2`·`_3` 추가. **강준호(`sec_junho`)** 는 초상화 + 3포즈 신규(에메랄드 슈트·골드 크레스트·사원증). 스페셜 10명은 각자 초상화를 `--edit` 기준으로 써서 **얼굴·헤어·의상·화풍을 그대로 유지**하고 포즈만 바꿨다(1 인사/브리핑 · 2 서류·태블릿 보고 · 3 격려·자신감).
> ② **포즈 순환 (`js/game.js` `SEC_POSE`)** — 비서별·자리별(무대 / 결과서·이벤트 모달 / 경기 중 제보)로 **순번을 따로** 둔다. 그래야 결과서를 열 때마다 늘 **다음 포즈**가 나오고(1→2→3→1), 중간에 뜬 다른 보고가 순번을 먹어 같은 자세가 반복되지 않는다. 같은 보고를 다시 그릴 때는 `secCastModal(key)` 의 열쇠로 **포즈를 또 넘기지 않는다**(결과서 중복 렌더 대응).
> ③ **모든 보고 팝업에 전신** — `#modal` 이 flex 인 점을 이용해 `#modal.sec-cast-on{padding-right:clamp(120px,21.5vw,190px)}` 로 **오른쪽에 전신 자리만 비켜 앉힌다**(시트 폭을 줄이지 않고 글자·점수·버튼과 겹침 0). 적용: **경기 결과서**(`showReport`) · **락커룸 이벤트**(`ev-sheet`) · **시즌 결산**(`rv-sheet`) · **주간 정산**(`wk-sheet`) · **특수 룰 시즌** · **감독 계약 오퍼** · **대회 직전 돌발 변수**(`wcev`). `setSheet(title, body, cls, cast)` 4번째 인자로 켠다. 620px 이하(세로 폰)에서는 자리를 만들 수 없어 전신을 뺀다(게임은 가로 전용).
> ④ **경기 중 돌발 제보 (`js/match.js`)** — 둥근 얼굴(34px) 대신 **배너 안 왼쪽에 전신 컷**(74px · 배너 높이에 맞춤). 머리가 배너 위 **경기 정보 줄을 덮지 않고**, 제보 글자·[전술 적용] 버튼과도 겹치지 않는다(740×360 은 64px).
> ⑤ **기본 비서 교체 (`js/data.js`)** — `DS.SECRETARY_DEFAULT='sec_junho'`(강준호 · `tier:'basic'` · `price:0`). **한하늘(`sec_haneul`)은 `tier:'special'` · `premium:true` · `price:'프리미엄'` 로 승격**(상점 1,900원)하고 **`V107.sec` 2줄**(메인 `4-4-2 · 측면 패스 +3Lv` / 서브 `경기 수입 +2%`)을 새로 넣었다. `secBasicIds()` 로 기본 비서 목록을 계산해 로스터 문구도 **기본 1명 · 스페셜 11명**으로 자동 반영.
> ⑥ **옛 세이브 보호 (`normalize`)** — ⑴ 비서 필드가 없는 세이브 → **강준호**. ⑵ **한하늘을 모시던 세이브는 그대로 유지**(id 가 `sec_haneul` 이면 자동 해금 — 스페셜로 바뀌어도 선택을 잃지 않는다). ⑶ 그 밖에 잠긴 비서를 쓰던 세이브만 기본으로 되돌린다. `/data.js` `fullArts`(3포즈)·`fullArt`(1포즈) 병행으로 하위 호환.
> ⑦ **검수 `scripts/v122_check.py` — 로컬 175/175 PASS**
>   · [ver] 버전·캐시·v122.css 배선·TITLES 7개 언어 · `fullArts` 12명 · `SECRETARY_DEFAULT`
>   · [art] 전신 36장: 높이 1071px · 알파 투명 15~92% · **머리/발 잘림 0** · 장당 ≤240KB · 총 1.4MB · 브라우저 48장 전부 `naturalWidth>0` · 초상화 12장 512²
>   · [def] 새 게임 = 강준호(무료) · 기본 비서 1명뿐 · **한하늘 스페셜(잠김)** · V107 2줄 · 옛 세이브(한하늘) 유지·자동 해금 · 비서 없는 옛 세이브 → 강준호 · 상점 11명(한하늘 1,900원)
>   · [stage] **12명 × 3회 = 36회** 무대 — 매번 서로 다른 3포즈 · 전신 높이 ≥ 72% · 대사창이 인물을 안 가림 · 확인 버튼 화면 안 (844×390 · 740×360)
>   · [rep] 결과서 3연속 → 서로 다른 3포즈 · **점수·기록·버튼과 겹침 0(gap ≥ 0px)** · 전신/시트 화면 밖 잘림 0 · 가로 스크롤 0 (844×390 · 740×360)
>   · [ev] 이벤트·주간 정산·시즌 결산·특수 룰·감독 계약·대회 변수 **6종 × 2뷰포트 = 12회** 전신 + 겹침 0 + 잘림 0 · 락커룸 반복 열기 포즈 순환
>   · [match] 경기 중 제보 — 배너 높이 ≤ 100px · 전신이 글자·경기 정보 줄을 덮지 않음 (2뷰포트)
>   · [ui] 844×390 · 740×360 · 660×340 · 390×844 5탭 가로 넘침 0 · 콘솔/페이지 오류 0
>   · 캡처 `browser/v122/`: `v122-result-{844x390,740x360}.png` · `v122-event/weekly/season/rule/offer/wcev-{844x390,740x360}.png` · `v122-brief-{844x390,740x360}.png` · `v122-inmatch-*.png` · `v122-room-12.png` · **`v122-contact-36.png`(전신 36장)** · **`v122-portraits-12.png`**
> ⑧ **바뀐 파일** — 신규 `css/v122.css`·`scripts/v122_check.py` · `js/data.js`(기본 비서·한하늘 스페셜·fullArts 12명) · `js/game.js`(SEC_POSE·secCastModal·setSheet 4번째 인자·무대 포즈 순환·normalize·로스터 문구·`v122sheet` QA 훅) · `js/match.js`(경기 중 제보 전신) · `js/v107.js`(한하늘 2줄) · `js/iap.js`(주석 11명) · `js/i18n.js`(TITLES 7개 언어) · `index.html`·`sw.js`(`?v=122&b=137` · `CACHE='dot-soccer-v122-20261208-1'` · v122.css 프리캐시 · 기본 비서 아트 프리캐시) · `manifest.webmanifest` · 비서 아트 36+12장 · 이 문서. **경기 엔진(match.js 의 시뮬)·세이브 형식·인앱결제 가격·i18n 키는 무변경.**
> ⑨ **라이브 반영 — 2026-12-08** · 커밋 `da9940c` · Pages **built**
>   · `https://hojin8811-dev.github.io/Dot-soccer/?v=122&b=137`
>   · **라이브 md5 11/11 일치** — index · sw · css/v122 · js/data · js/game · js/match · js/v107 · js/iap · manifest · sec_junho_full_1 · sp_10_full_3
>   · **라이브 `scripts/v122_check.py live` 175/175 PASS** — 전신 48장 로드 · 12명 무대 3포즈 순환 · 결과서·이벤트 6종 전신 + 겹침 0 · 경기 중 제보 · 4뷰포트 넘침 0 · 콘솔 오류 0
>   · 캡처(`preview/v122/`, 라이브): `v122-live-result-{844x390,740x360}.png` · `v122-live-{event,weekly,season,rule,offer,wcev}-{844x390,740x360}.png` · `v122-live-brief-{844x390,740x360}.png` · `v122-live-inmatch-{844x390,740x360}.png` · `v122-live-room-12.png` · **`v122-live-contact-36.png`** · **`v122-live-portraits-12.png`**
> ⑩ **남은 것** — `#m-sec`(비서 무대)가 열린 채 건물 창을 열면 z-index 로 덮는 v120 의 남은 항목은 그대로다. 스페셜 11명의 상점 카드는 초상화(512²)를 그대로 쓰고 전신은 쓰지 않는다. 한하늘 초상화는 새 단장으로 바뀌었으니 옛 초상화와 나란히 보이던 홍보 이미지가 있으면 교체가 필요하다.

> **[v121]** 기준 **v121 (`?v=121&b=136`)** — **전술판 선수 겹침 해소 · 선택상자(select) 가독성 · 비서 전신 브리핑(비주얼 노벨)** (2026-12-08)
> 호진 님 제보 3건: ① `마이팀` 5-3-2W 에서 **MF 4명이 가로로 겹쳐 얼굴·MF 배지가 가려짐** ② `훈련장·2군실` 우측 **[동] 한지호 · GK 62** 선택상자가 **브라우저 기본 흰 배경 + 연한 글씨** ③ *"경기가 끝날때마다 비서가 창으로 띄우는것보단 전신이 나와서 브리핑"*.
> ① **전술판 토큰 자동 배치 (`js/game.js` `placePitchPlayers`)** — 토큰은 화면 px(얼굴 32 + 이름 + 배지 ≈ 47×43)인데 투영 좌표(`sqPt`)가 낮은 가로 화면(457×191)에서 중앙·안쪽 선수를 20~30px 안쪽에 몰아 두어 두 선수가 반 칸만 벌어져도 얼굴이 겹쳤다. **포메이션 좌표(모양)는 그대로 두고** 화면에 놓인 뒤 겹친 쌍만 밀어낸다 — ⑴ 얼굴·이름표·포지션 배지를 합친 실제 상자를 재고 ⑵ 겹친 쌍을 겹침이 작은 축으로 반씩 미는 완화 160회(매 회 제자리로 1.2% 당김) ⑶ 잔여 겹침은 **전체 겹침 면적이 가장 작아지는 자리**로 한 명씩 옮김(면적 단조 감소 → 반드시 끝남) ⑷ 피치 밖으로 나가지 않게 `sqPt` 역변환으로 (u,v) 를 0~1 로 자름 ⑸ 그래도 남으면 배율만 0.95→0.86 로 한 단계 더. 글꼴·번역이 늦게 바뀌는 경우를 위해 렌더 뒤 rAF·200ms 에 한 번씩 더 앉힌다(멱등). **실측 44개 포메이션 × 844×390·740×360 · ko/en 에서 토큰 겹침 0**(이전 844×390 ko 103쌍 · en 30쌍).
> ② **폼 컨트롤 다크 통일 (`css/v121.css`)** — `select`·`input`·`textarea` 를 앱 전체에서 **배경 `#0e3a2b` · 글씨 `#f2faf6` · 골드 테두리 `rgba(218,184,108,.48)`** 로 통일하고 `appearance:none` + **골드 커스텀 화살표**(data URI SVG), `option` 도 같은 톤. 훈련장 선택상자의 **인라인 `background:#fff` 를 제거**하고 `.tr-sel` 로 크기만 남겼다. 5탭 + **건물 창 12종** 전수에서 **흰 배경 0 · 4.5:1 미만 0**. 덤으로 `구단명` 입력칸·플라자의 URL 입력도 같은 톤. 남아 있던 저대비 2곳도 수정 — `.tcbar b`(팀컬러 이름이 성향 색 그대로라 3.85:1) → 밝은 글씨 + 칩 테두리에 성향 색, `.lchip b`(성향 칩 숫자) → 밝게.
> ③ **비서 전신 브리핑 — 비주얼 노벨 대사창 (`js/game.js`·`css/v121.css`)** — 경기 후 보고(`#m-sec` mood `b`)를 **하단 에메랄드+앤틱 골드 대사창**(이름표·직함·브리핑 대사·`비서실`/`확인`)으로 내리고, 인물을 **화면 높이의 80~100%** 로 키웠다. **전신 컷이 있는 비서(한하늘)** 는 `sec_haneul_full.webp` 를 위·아래 마스크로 스르르 세우고, **전신 컷이 없는 스페셜 10명**은 512² 초상화를 **금테 액자(＝'창') 대신** `mask` + 가장자리 비네트(`.sec-vig`)로 무대에 스며들게 했다. 무대에 `data-cast="full|portrait"` 를 두어 **대사창이 인물을 가리지 않게 폭을 비켜 잡는다**(실측 full 634px·portrait 558px, 인물과 겹침 −31px·−14px). 대사·목록은 잘리지 않고(스크롤 0), `확인` 으로 0.36s 퇴장 뒤 닫힌다.
> ④ **작은 다듬기** — 토스트를 **한 줄(높이 22px · 9.5px · 폭 56%)** 로 줄여 모드 줄의 `기본·마스터 / 직관 포지션·핵심 전력 / 조직력·전력` 라벨을 덮지 않게 했다(이전 34px·11px·86%). `en` 모드에서 로마자 폴백이던 **초기화 확인 시트**와 **첫 공식전 코치마크(4단계)** 를 `js/i18n/v121-en.js` 로 번역하고 코드에 `T()` 를 물렸다(한글 잔재 0).
> ⑤ **검수 `scripts/v121_check.py` — 로컬 110/110 PASS** — [ver] 버전·캐시·v121.css/v121-en.js 배선·TITLES 7개 언어 [keep] v113~v120 보존(IAP_PUBLIC=false·감독 3포메이션·PK 키퍼·초기화 시트·에메랄드 톤) [pitch] **44개 포메이션 × 2뷰포트 토큰 겹침 0**·피치 안·얼굴 크기·토큰 탭 [sel] 흰 배경 0·대비 4.5:1↑·골드 화살표·목록 18명 [ct] **5탭+건물 12창 대비 4.5:1 미만 0** [sec] full/portrait 무대·하단 대사창·인물 안 가림·마스크·글자 안 잘림·확인 닫힘 [sec] 실제 경기 종료→결과서 닫기→자동 보고 [toast] 높이 22px·모드 힌트 안 덮음 [i18n] en 초기화 시트·코치마크 한글 0 [ui] 4뷰포트 넘침·`__DS_ERRS` 0·콘솔 오류 0.
> ⑨ **바뀐 파일** — 신규 `css/v121.css`(폼 컨트롤·비주얼 노벨·토스트)·`js/i18n/v121-en.js`·`scripts/v121_check.py` · `js/game.js`(placePitchPlayers 전면 교체 + sqTokenBoxes/sqVisibleBox, `secStageHTML` data-cast·`.sec-vig` 추가, 훈련장 select 인라인 스타일 제거, 초기화 시트·코치마크 `T()`) · `js/i18n.js`(TITLES 7개 언어) · `index.html`·`sw.js`(`?v=121&b=136` · `CACHE='dot-soccer-v121-20261208-1'` · v121.css·v121-en.js 프리캐시 · title/description) · `manifest.webmanifest` · 이 문서. **경기 엔진(`match.js`)·세이브 형식·인앱결제·i18n 키는 무변경.**
> ⑦ **라이브 반영 — 2026-12-08** · 커밋 `589be99` · Pages **built**
>   · `https://hojin8811-dev.github.io/Dot-soccer/?v=121&b=136`
>   · **라이브 md5 7/7 일치** — index · sw · css/v121 · js/game · js/i18n · js/i18n/v121-en · manifest
>   · **라이브 `scripts/v121_check.py live` 78/78 PASS** — 44포메이션×2뷰포트 토큰 겹침 0 · 12창 흰 배경 0 · 대비 4.5:1 미만 0 · full/portrait 대사창·인물 안 가림·확인 닫힘 · 실제 경기 종료→자동 보고 · 4뷰포트 넘침 0 · `__DS_ERRS 0` · 콘솔 오류 0
>   · 캡처(`preview/v121/`, 라이브 844×390): `v121-live-{home,squad,club,shop,smatch}-844x390.png` · `v121-live-squad-{532W,4231W}-844x390.png` · `v121-live-squad-532W-740x360.png` · `v121-live-toast-844x390.png` · `v121-live-training-select-844x390.png` · `v121-live-brief-{full,portrait}-844x390.png` · `v121-live-after-match-report-844x390.png` · `v121-live-brief-after-match-844x390.png` · `v121-live-en-reset-844x390.png`
> ⑧ **남은 것** — 스페셜 비서 10명은 **전신 일러스트가 없다**(512² 초상화만). 지금은 초상화를 마스크로 스며들게 세우지만, 한하늘처럼 진짜 전신 컷을 만들려면 그림 10장이 필요하다(원하시면 생성 가능 — 다만 기존 초상화와 그림체를 맞춰야 함). `#m-sec`(비서 무대)가 열린 채 건물 창을 열면 z-index 로 덮는 v120 의 남은 항목은 그대로다.

> **[v120]** 기준 **v120 (`?v=120&b=135`)** — **에메랄드 데이 톤 업그레이드**(먹색 바탕 → 산뜻한 에메랄드 · 카드·건물 그림 밝기 · 저대비 보정) + **게임 초기화 버그 수정** (2026-12-08)
> 호진 님: *"우리겜이 너무 어두침침한거 같아"* → 시안 2(화이트)는 *"AI 티가 나"* 로 거절, **보내주신 사진(에메랄드 녹색 빛 + 카드 밝기)과 시안 1** 기준으로 잡았다. 같은 날 제보 *"게임 초기화 안되네 버그가 많이 생긴듯"* 도 이번에 함께 고쳤다.
> ① **바탕** — `body` #061a16 → **#0a3d2d**, `#app` 라디얼 `#2b8a68 → #186b51 → #0f4f3b → #0a402f`. 상단 바·왼쪽 2.5D 독도 미드 에메랄드 유리로 한두 톤 올리고 **앤틱 골드 테두리·정체성은 그대로**. 844×390 실측 평균 휘도 **홈 50.0→76.0 · 클럽 40.1→65.0 · 마이팀 58.7→82.9**, 먹색(휘도<25) 픽셀 **홈 36.6%→7.5% · 클럽 49.6%→6.5%**.
> ② **카드** — `#screen-club/-shop/-smatch·.sq-right·.lobby-more` 의 다크 유리(`rgba(21,58,47)`)를 **`rgba(43,128,98)→rgba(20,78,59)`** 로, 모달 시트는 `#1a6249→#114a38` 로. 칩·버튼·입력칸도 같은 톤으로 올려 '검은 구멍'처럼 보이던 부품을 없앴다.
> ③ **건물 캠퍼스** — `assets/buildings/*.webp` 에 **`filter: brightness(1.24) saturate(1.12)`** + 카드 바탕을 그림 바탕색(#04201a)에 맞추고 **아래쪽 에메랄드 발광**(`::before` radial)을 얹어, 그림 테두리가 '붙인 사진'처럼 보이지 않게 했다. `.cp-scrim` 그늘도 46%→옅게.
> ④ **로비** — 히어로·타일 그림 `brightness(1.20) saturate(1.12)`, 그늘(`.lb-hero::after`·`.lb-shade`) 완화, '구단 정보' 접이식 바(.lm-toggle)도 밝은 유리로.
> ⑤ **가독성(최우선)** — 바탕이 밝아진 만큼 **보조 글자 152곳(#93b3a4→#c4e0d1 계열)·반투명 흰글자 161곳(알파 .88 이상)** 을 올리고, 작은 칩·상태 배지·3축 칩·`?` 도움말·활성 탭 이름·`mtag` 등 저대비를 개별 보정. **5탭 + 건물 창(전술·메디컬·이적 협상실) 글자 대비 4.5:1 미만 0**(픽셀 최빈색 × 계산색 WCAG, 이모지·등급 메달 제외).
> ⑥ **게임 초기화 버그 (호진 님 제보)** — 원인은 **`window.confirm()`** 이었다. 안드로이드 WebView·인앱 브라우저에서는 confirm 이 조용히 false 를 돌려줘 **버튼을 눌러도 아무 일이 없었다**. → 네이티브 다이얼로그를 걷어내고 **앱 안 확인 시트**('정말 처음부터 다시 시작할까요?' + `취소` / `초기화`)를 거쳐 두 번 눌러야 초기화. 초기화 뒤에는 **열려 있던 사무국 창을 닫고 홈 탭으로 돌린 뒤 창단 화면(비서 창단 안내)을 다시 연다**(예전엔 사무국 창이 `on` 인 채라 `secTutMaybeStart` 가 그대로 return, 새 게임이 시작되지 않은 것처럼 보였다). `취소` 는 보던 구단 사무국으로 복귀.
> ⑦ **검수 `scripts/v120_check.py` — 로컬 81/81 PASS** — [ver] 버전·캐시·v120.css 배선 [tone] 팔레트 토큰 10종·보조 글자 상향 [keep] v113~v119 보존(IAP_PUBLIC=false·감독 3포메이션·PK 키퍼·세이브 키·탭 순서·네 칸) [ui] 5탭 × 844×390·740×360·660×340·390×844 가로 넘침·겹침 0 · `__DS_ERRS 0` · 콘솔 오류 0 [light] 평균 휘도·먹색 비율 [ct] 5탭+건물 창 대비 4.5:1 미만 0 [reset] **사무국 → 초기화 → 확인 시트 → 초기화 → 홈 탭 + 창단 화면** 실제 클릭 8항목.
> ⑧ **바뀐 파일** — 신규 `css/v120.css`(톤 레이어) · `css/style.css`·`css/v114.css`(보조 글자 색만 상향) · `js/game.js`(초기화 `reset`/`resetgo`/`resetback` — 확인 시트로 교체, 나머지 무변경) · `index.html`·`sw.js`(`?v=120&b=135` · `CACHE='dot-soccer-v120-20261208-1'` · v120.css 프리캐시) · `manifest.webmanifest`(테마·배경색) · `js/i18n.js`(TITLES 7개 언어) · 신규 `scripts/v120_check.py` · 이 문서. **경기 엔진(`match.js`)·세이브 형식·인앱결제·i18n 키·v113~v119 기능은 무변경.**
> ⑨ **라이브 반영 — 2026-12-08** · 커밋 `7cf4630` · Pages **built**
>   · `https://hojin8811-dev.github.io/Dot-soccer/?v=120&b=135`
>   · **라이브 md5 8/8 일치** — index · sw · css/style · css/v120 · css/v114 · js/game · js/i18n · manifest
>   · **라이브 `scripts/v120_check.py live` 45/45 PASS** — 5탭×4뷰포트 넘침·겹침 0 · `__DS_ERRS 0` · 콘솔 오류 0 · 대비 4.5:1 미만 0 · **초기화 8항목 실클릭**(사무국→확인 시트→초기화→홈+창단 화면 / 취소→사무국 복귀)
>   · 캡처(`preview/v120/`, 라이브 844×390): `v120-live-{home,squad,club,shop,smatch}-844x390.png` · `v120-live-modal-{tactics,medical,office}-844x390.png` · `v120-live-reset-{confirm,founding,after-start}-844x390.png` · `v120-live-home-740x360.png`
> ⑩ **남은 것** — 세로(390×844) 캠퍼스·660×340 마이팀의 가로 넘침은 **v119 라이브에도 있던 기존 현상**(이번 버전에서 악화되지 않음: 세로 club 50→29 · shop 72→56 · smatch 25→11px). 등급 메달(`.tier`)의 진한 글씨는 장식이라 그대로 뒀다. `#m-sec`(비서 창단/브리핑)가 열린 채 건물 창을 열면 z-index(58 > 40)로 건물 창을 덮는다 — 실제 플레이에선 창단·브리핑이 먼저 닫히므로 문제 없지만, 원하면 다음에 `#m-sec` z-index 를 낮추면 된다.

> **[v119]** 기준 **v119 (`?v=119&b=134`)** — **PK 골키퍼 캐릭터 업그레이드** + **좁은 가로 폰 로비 겹침 수정** (2026-12-08)
> 호진 님: *"다른 건 좋은데 골키퍼가.. 더 퀄리티 있게ㅜ"* — v118 에서 스타디움·원근 잔디·3D 골대·그물은 좋아졌는데, **골키퍼만 '눈코입 없는 살색 원 + 빨간 둥근 몸통 + 동그란 장갑 + 막대 다리'** 라 혼자 이질적이었다. **판정·확률·xG·세이브 모델·i18n 키는 그대로** 두고 `js/match.js` 의 **PK 키퍼 그리기(`pkDrawKeeper`)만** 다시 썼다(그린 코드는 `pkKp*` 헬퍼로 분리 — `pkKpPal`·`pkKpHead`·`pkKpGlove`·`pkKpLeg`·`pkKpArm`·`pkKpTorso`·`pkKpShorts`·`pkKpDust`·`pkKpMix`, 전부 캔버스 그리기 전용).
> ① **얼굴** — 앞머리/옆머리 **입체 헤어**(갈래 3~4개, 하이라이트, 삐죽 머리 1가닥) · 귀 · **눈(흰자+눈동자+하이라이트 2점)** · **진지한 눈썹** · 코 · 입 · 홍조. **표정 3종** — 조준(집중한 눈매) / 선방(`^^` 자신만만한 미소) / 실점(치켜올라간 눈썹 + 찡그린 입 + **땀방울**).
> ② **유니폼·체형** — 어깨선·**깃(칼라 V)**·**소매 커프**·어깨/옆구리 **2단 명암**·**가슴 구단 엠블럼**·**등번호**(수비 팀 GK 번호) · **반바지 밑단 트림**·옆 줄 · **양말 줄무늬 2줄** · **축구화**(앞코 하이라이트·끈·스터드 3개).
> ③ **장갑** — 손목 **벨크로 스트랩**(라임 + 짜임 + 탭) + **엄지·손가락 3개가 구분되는 2톤 라텍스 글러브**(한 덩어리 실루엣 + 손가락 홈 + 손등 하이라이트).
> ④ **자세·연출** — 조준: **무릎 굽힌 준비 자세**(발 넓게, 골반 낮게) + **글러브를 앞뒤로 까딱이는 바운스**(좌우 스웨이/호흡). 다이빙: 팔·다리 뻗은 자세(회전축을 **골반**으로 잡아 자연스럽게 기울고, 리드 팔은 골 쪽으로 쭉·반대 팔은 몸 옆으로) + **잔디 먼지·파편 파티클**(발진·착지). 정면으로 읽은 슛(`keepStay`)은 크게 날지 않고 **두 손을 앞으로 내미는 캐치 자세**.
> ⑤ **색** — 수비하는 팀 유니폼을 쓴다(상대 키커일 때 우리 GK 는 홈킷). v118 은 항상 어웨이킷이었다.
> ⑥ **CSS — 700px 이하 가로 폰 '공식전' 로비 겹침** (호진 님 폰 제보) — `@media (max-width:700px)` 가 `.lobby` 를 한 열로 바꾸고 `.lb-hero{height:220px}`·`.lb-tiles{min-height:244px}` 로 키우는데, 뒤쪽 `@media (orientation:landscape)` 가 `.lobby` 높이를 `calc(100dvh-113px)` 로 잠가 **히어로 행이 0px 로 찌그러지며 타일과 같은 자리에서 겹쳤다**. → 맨 아래 v119 블록에서 **가로 모드면 폭이 좁아도 2열 벤토 유지** + 히어로 고정 높이·타일 최소 높이 해제 + 세로 모드는 항상 `height:auto`. 실측 660×340: 히어로 333×181(x92) · 타일 219×181(x433) — **겹침 0, 좌우 2열, 둘 다 화면 안**.
> ⑦ **검수 `scripts/v119_check.py` — 로컬 123/123 · 라이브 61/61 PASS.** [ver] 버전·프리캐시·구현 지점·표정 3종 분기·먼지 파티클·CSS 블록 · [aim] PK 무대 = 피치 · [shot] 직접 차기 엔진 일치(슈팅 +1·xG 누적·기대 득점률 유지) · [so] 골(그물 출렁임·폭죽·관중 점프·흔들림)/선방(스파크·무출렁) · **[kp] 키퍼 퀄리티** — 무대 픽셀 46,000+ · 색 단계 1,220 · 피부 2,335 · 머리카락 31,281 · 유니폼 2,574 · 장갑 1,314 · 눈/눈썹 27,175 · 다이빙 프레임(슛 70%+) · **선방/실점 표정 차이 검출** · **[lobby] 660×340 겹침 0** · [ui] 740×360·960×450·390×844 무대=피치·HUD 겹침 0 · 콘솔 오류 0 · 4xx 0.
> ⑧ **라이브 반영 — 2026-12-08** · 커밋 `3b10fcc` · Pages **built**
>   · `https://hojin8811-dev.github.io/Dot-soccer/?v=119&b=134`
>   · **라이브 md5 6/6 일치** — index · sw · js/match · manifest · js/i18n · css/style
>   · **라이브 `scripts/v119_check.py live` 61/61 PASS**
>   · 캡처(로컬 보관, 저장소 커밋 안 함): `browser/v119/v119-pk-{aim,dive,save,goal-res,goal-flight}-844x390.png` · `v119-pk-kp-{aim,dive,save,goal}-844x390.png` · `v119-lobby-660x340.png` · `v119-pk-ui-{740x360,960x450,390x844}.png`
> ⑨ **바뀐 파일** — `js/match.js`(PK 키퍼 그리기 약 620줄 교체, 나머지 무변경) · `css/style.css`(v119 블록 22줄) · `index.html`·`sw.js`(버전 `?v=119&b=134`·`CACHE='dot-soccer-v119-20261208-1'`·프리캐시 78곳·title/description) · `manifest.webmanifest` · `js/i18n.js`(TITLES 7개 언어) · `scripts/v119_check.py`(신규) · `.gitignore`(`/browser/v119/`) · 이 문서. **경기 엔진·세이브·인앱결제·i18n 키·PK 확률/판정 무변경.**
> ⑩ **남은 것** — 골키퍼 얼굴은 이제 실루엣·눈·눈썹이 30px 크기에서도 읽히지만, **미세 표정(입꼬리·홍조)은 화면에서 거의 안 보인다**(확대해서 봐야 함). 7개 언어 문구는 새로 늘지 않았다(기존 키 그대로).

> **[v118]** 기준 **v118 (`?v=118&b=133`)** — **페널티킥(PK) 무대 그래픽 리뉴얼** (2026-12-08)
> 호진 님 지시: "다른 화면은 일러스트랑 22명 경기장이라 꽉 차 있는데, PK만 어두운 단색 초록 바닥에 흰 선 몇 개 + 작은 골키퍼 하나라 너무 허접해 보인다" → **게임 안 PK 화면 그래픽 자체**를 리뉴얼했다. **기능·확률·물리·xG·세이브 판정·i18n 키는 한 줄도 건드리지 않았다**(`js/match.js` 의 `pkShotPlan`·`pkOppPlan`·`pkSo*`·`M.pk*` 훅 그대로, 검수에서 식·상수 무변경까지 확인). 캔버스 그리기(`pkDraw*`)만 다시 썼다.
> ⓪ **브랜치** — 작업 도중 `origin/main` 에 **다른 v117**(감독별 고유 포메이션 3개, 커밋 `6350f79`)이 먼저 올라와 있어, 그 위로 다시 얹고 버전을 **v118 (`?v=118&b=133`)** 로 올렸다. `js/match.js` 는 v117 이 건드리지 않아 그대로, `index.html`·`sw.js`·`manifest.webmanifest`·`js/i18n.js` 는 v117 판 위에 버전 문자열·제목·설명만 다시 얹었다(다감독 포메이션 코드 무변경).
> ① **야간 스타디움** — 상단 단색 하늘 대신 **관중석 3단**(좌석 줄·계단 통로·난간, 소실점으로 모이는 원근) · **관중 도트**(단별 크기/밝기 차등, 빈 좌석 11%) · **조명탑 2기 + 빛줄기 + 글로우** · **광고판 A보드**(`DOT SPORTS`·`CHERRY`·`ELEVEN FC`·`VELOCITY`·`LIME BANK`·`ORION`·`STAR KIT`·`GOLDEN` 창작 스폰서, 골라인 뒤) · 관중석 앞 조명 번짐·지붕 경계 빛살.
> ② **원근 잔디 · 페널티 박스** — 소실점(`gy − 0.34h`)으로 모이는 **2색 잔디 줄무늬(사다리꼴)**, 잔디 결(질감), 조명 웅덩이, 하단 비네트. **골라인 · 골 에어리어(6야드 박스) · 페널티 스팟 · 페널티 아크('D')** 를 원근에 맞춰 다시 그렸다(카메라가 스팟 뒤라 페널티 박스 앞선은 화면 아래 끝에 옅게).
> ③ **3D 골대 · 출렁이는 그물** — 앞 포스트 + 크로스바 **금속 하이라이트** + 뒷 기둥/바닥 지지대 + 사선 스트럿 + **지면 그림자**, 촘촘한 **격자 그물**(가로줄 처짐 sag)과 옆·윗 그물, 그물 아래 그림자. **골이 들어가면 충격점에서 감쇠 파동이 퍼지며 그물이 출렁인다**(`PK.fx.rip` — 거리·시간 감쇠 사인파 + 볼록함).
> ④ **키퍼 · 공 · 이펙트** — 키퍼: 유니폼 트림·등번호·스타킹 밴드·**큰 장갑**, 조준 중 **좌우 스텝**(몸 흔들림), 슛 순간 **다이빙 포즈**(몸 기울기 + 뻗은 팔 + 공 쪽으로 늘어나는 그림자). 공: **지면 그림자가 높이에 따라 분리·축소**, 슛 **잔상(트레일)**. 골: **카메라 미세 흔들림 + 폭죽 34발 + 관중 점프**(만세) + 기존 `Goal` 배너 그대로. 선방: **펀칭 스파크**, 골대: 골대 스파크.
> ⑤ **조준 가이드** — 흰 점선 대신 **파워에 따라 초록→노랑→빨강으로 변하는 궤적 아크**(흐르는 대시 + 파워 점) + **타깃 링**(맥동하는 이중 링 + 십자선), 포스트 근처면 **위험 링**. 기존 안내 문구·`자동 슛`·카운트다운과 겹치지 않는다(뷰포트 4종 실측 겹침 0).
> ⑥ **성능** — 정적 배경(하늘·관중석·광고판·잔디·라인)은 **오프스크린 캔버스 1장**으로 캐시, 정지 상태의 골대도 캐시(출렁임 때만 매 프레임 재드로). 실측 DPR2 844×390 소프트웨어 래스터 프레임 평균 **17.2ms**(리뉴얼 전 18.6ms — 캐시 덕에 오히려 조금 빨라졌다).
> ⑦ **골문 기하** — 위쪽에 관중석 자리를 비우려고 `pkGeom()` 을 `gw = min(0.64w, 1.90h)` · `gh = 0.335gw` · `gy = 0.685h` 로 조정(크로스바 위 **27%** 확보). 조준 좌표 변환(`pkAimFromPx`)·탭 판정·`plan.tx/h` 는 같은 `G` 를 쓰므로 **화면 터치 1:1 매핑과 판정은 그대로**다.
> ⑧ **검수 `scripts/v118_check.py` — 로컬 78/78 PASS**(버전 문자열·PK 연출 구현 지점·엔진 확률/xG 식 무변경·정규 경기 PK 무대 픽셀 검사(관중석/잔디/골문/하늘 영역 색 분산)·드래그→조준·파워·직접 차기 엔진 일치(슈팅 +1·xG 누적)·승부차기 골(출렁임 on·파티클 34·관중 0.81·흔들림)·선방(스파크·그물 무출렁)·콘솔 오류 0·4xx 0·뷰포트 4종(844×390·740×360·960×450·390×844) 무대=피치·HUD 겹침 0). 캡처 `browser/v118/`(로컬 보관, 저장소 커밋 안 함).
> ⑩ **라이브 반영 — 2026-12-08** · 커밋 `1c8a0e9` · Pages **built**
>   · `https://hojin8811-dev.github.io/Dot-soccer/?v=118&b=133`
>   · **라이브 md5 5/5 일치** — index · sw · js/match · manifest · js/i18n
>   · **라이브 `scripts/v118_check.py live` 40/40 PASS** — PK 무대 열림/드래그(조준·파워)/직접 차기 엔진 일치(슈팅 +1·xG 누적)·골(그물 출렁임 on·폭죽 34·관중 점프 0.81·카메라 흔들림)·선방(펀칭 스파크·그물 무출렁)·콘솔 오류 0·뷰포트 4종 HUD 겹침 0
>   · **스모크** — 탭 5개(공식전·마이팀·클럽·이적시장·S매치) 전환 정상 · 마이팀 4칸(v117 감독별 고유 포메이션 3개 카드 그대로) · 가로 넘침 0 · 콘솔 오류 0
>   · 캡처(로컬 보관, 저장소 커밋 안 함): `browser/v118/v118-pk-{aim,drag,so-aim,goal-flight,goal-ripple,goal-res,save,ui-740x360,ui-960x450,ui-390x844}-*.png`
> ⑨ **바뀐 파일** — `js/match.js`(PK 그리기 약 1,150줄 교체 + `PK.fx` 상태/`pkImpact`/`pkFxTick`/`pkDrawGoalCached` + `pkGeom` 3줄) · `index.html`·`sw.js`(버전 `?v=118&b=133` · `CACHE='dot-soccer-v118-20261208-1'` · title/description) · `manifest.webmanifest`(start_url·icons·description) · `js/i18n.js`(TITLES 7개 언어) · `scripts/v118_check.py`(신규) · `.gitignore`(`/.qa/`·`/browser/v118/`) · 이 문서. **경기 엔진·세이브·인앱결제·i18n 키·v117 다감독 포메이션은 무변경.**

> **[v117]** 기준 **v117 (`?v=117&b=132`)** — **감독별 고유 포메이션 3개 전용화** (2026-12-08)
> 호진 님 승인 개편: *"감독마다 고유 포메이션 3개씩만 사용"* — 감독 한 명이 쓰는 대형을 셋으로 좁혀, **감독을 바꾸는 것이 곧 전술을 바꾸는 일**이 되게 했다.
> ① **데이터(`js/data.js`)** — `MANAGERS` 50명 전원에게 `formations: [주력 · 보편 · 특화]`. `MGR_THIRD` 표가 세 번째를 정하고, 부팅 때 `m.formations` 를 붙인다(**v60 ④-b 변형 배치 뒤에 실행** — 그래야 주력·보편이 실제로 쓰는 `-D/-W` 변형 키로 잡힌다). 셋 중 **최소 하나는 4백 기본 대형**(4-4-2·4-2-3-1·4-3-3·4-1-4-1)이라 창단 직후 얇은 스쿼드로도 소화되고, 세 번째는 전술 성향과 어울리는 대형(수비형 감독은 5-3-2/4-1-4-1, 압박·점유는 4-2-3-1/3-4-2-1 …). 50명 **44가지 서로 다른 조합**, 대형 가족 분포 4-4-2 21 · 4-2-3-1 19 · 4-3-3 19 · 4-1-4-1 14 · 3-3-1-3 10 … · 4-2-2-2 4.
>   · 새 API — `DS.mgrFormations(m)`(3개) · `DS.mgrOwnsFormation(m, f)` · `DS.mgrFormationOf(m, f)`(세이브 값 → 셋 안: 그대로 → 같은 가족 변형/원형 → 주력). `DS.managerFormations`·`DS.managerAnomalies` 는 3개를 읽도록 확장(옛 호출부 그대로 동작).
> ② **마이팀 포메이션 칸(`js/game.js`·`css/style.css`)** — 8가족 칩 + 변형 칩 + 변칙 칩(최대 40개)을 **걷어내고 지금 감독의 3개 카드만**. 카드 한 장 = `주력/보편/특화` 배지 + 대형 이름(`4-4-2 더블DM`)+태그+`Lv.숙련` + 11명 구성, 선택 카드는 라임(변칙은 보라). 머리말 `고유 3 · 감독을 바꾸면 새 3개` + `감독실 ›` 버튼, 아래 한 줄에 지금 대형 이름·11명 구성·설명.
>   · **v114b 의 네 칸 설계 유지** — 3개 카드를 세로로 쌓으면 칸이 넘쳐서(3×29px) **가로 3열 카드**로 잡았다. 844×390 포메이션 칸 `scrollHeight == clientHeight == 219`(740×360 은 226/226) — 카드 3개가 스크롤 없이 다 보이고, 적성 경고가 4건이어도 넘치지 않는다. 경고 목록은 심한 순 **최대 2건**만 적고 `외 N명`은 머리말에(어느 선수인지는 피치 토큰 `!`·`△` 배지로도 보인다). 글자 대비 4.5:1 미만 0.
> ③ **잠금·전환** — `doFormation` 이 감독 3개 밖을 **거부**(토스트: *"지금 감독의 고유 포메이션 3개 중에서만… 감독을 바꾸면 새 3개"*). 카드 클릭은 종전처럼 `reflowLineup` 으로 **선발 11명 유지**한 채 새 슬롯에 적성 순 배치.
> ④ **감독 교체 = 3개 교체** — 감독실 선임(`mgrset`) · 영입 협상 확정(`negoStamp`) · 창단식(`fdMgrPick`/`fdMgrLater`) 어느 경로든 `ensureMgrFormation()` 이 현재 대형을 새 감독 대형으로 맞추고(토스트 `… 감독 선임 · 3-5-2W 로 자동 조정`), 숙련도는 건드리지 않는다. `fdMgrLater`(기본 감독)도 m01 주력으로 맞춰 4-2-3-1 이 3개 밖에 남던 것을 고쳤다.
> ⑤ **감독 카드 3개 미리보기** — 창단식 감독 3장 · 감독실 히어로(`고유 포메이션 3개 — 감독을 바꾸면 이 3개가 통째로 바뀝니다`) · 보유 목록(`4-4-2D / 4-1-3-2W / 4-1-4-1`) · 영입 후보 카드에 배지 3개(주력은 라임). 창단식 카드는 배지가 늘어 CTA 가 잘릴 뻔해 **11명 구성 줄을 배지로 대체**(`fdm-form` 제거) — `이 감독님과 시작` 버튼 bottom 364 < 390 확인.
> ⑥ **안전장치(구세이브)** — `load()` 에서 감독 3개 밖 대형이면 `DS.mgrFormationOf` 로 보정하고 **그 1회만 `autoLineup` 으로 선발을 다시 짠다**(적성 경고를 안고 첫 경기를 치르지 않게). `S.v42.formExp` 는 그대로 남아 **예전에 닦은 대형의 숙련도도 보존**, `d.formationFix = 117` + 로그 1줄. `renderSquad` 진입 때 `ensureMgrFormation()` 을 한 번 더 호출해 어떤 경로로 들어온 값이라도 깨지지 않는다.
> ⑦ **감독 시너지(`mgrSync`) 정의 변경** — 전에는 `S.formation === mgr().formation`(주력 1개)에서만 조직력 +2·전력 +3·xG 보정이 붙었다. 이제 **감독 3개 중 아무거나**에서 켜진다(셋 다 감독 고유 대형인데 둘만 시너지가 꺼지면 이상해서). 감독실 [주력 포메이션] 버튼은 새 `mgrOnPrimary()` 로 주력일 때만 잠근다. **예전 정의로 되돌리려면 `mgrSync()` 한 줄만 바꾸면 된다.**
> ⑧ **부수 수정** — 건물 창(다크 시트) `선발 평균 체력` 숫자가 라임(`#4f8a15`)이라 3.41:1 로 묻히던 것 → `#b7e35c`(8:1). v116 이 라임 상태를 못 만나 지나갔던 자리(구세이브 선발 교체로 드러남). 감독실 보유 목록 3개 줄 대비 4.46 → 4.9:1.
> ⑨ **검수 `scripts/v117_check.py` — 로컬 30/30 · 라이브 30/30 PASS** — [1] 50명 3개(중복·누락 0·실용 대형 포함·44조합) [2] 구세이브 4-2-3-1 → 4-4-2D 보정·formExp 보존·선발 11 [3] 844×390·740×360 카드 3개/옛 칩 0/스크롤 0/겹침 0/선택 1 [3b] 클릭 전환 [4] 3개 밖 거부 [5] 감독 교체로 3개 교체 [6] 창단식 3배지·CTA 화면 안 [7] 감독실 히어로/보유/후보 3배지·겹침 0 [8] 90분 완주(라운드 진행·`__DS_ERRS 0`) [9] 콘솔 오류 0·4xx 0. **회귀 `scripts/v116_check.py` 47/47 PASS**(로컬·라이브) — 건물 창 12종 대비·로비 3종 뷰포트·이름 복구 그대로.
> ⑩ **라이브 반영 — 2026-12-08** · 커밋 `6350f79` · Pages **built**
>   · `https://hojin8811-dev.github.io/Dot-soccer/?v=117&b=132`
>   · **라이브 md5 7/7 일치** — index · sw · js/game · js/data · js/i18n · css/style · manifest
>   · **라이브 `scripts/v117_check.py live` 30/30 · `scripts/v116_check.py live` 47/47**
>   · 캡처(로컬 보관, 저장소 커밋 안 함): `/workspace/work/v117-test/v117shots/v117-LIVE-{squad-form-844x390,squad-form-740x360,mgrroom,founding-mgr,match-3-5-2W}.png`
> ⑪ **바뀐 파일** — `js/data.js`(MGR_THIRD·formations·보정 API) · `js/game.js`(3카드 칸·ensureMgrFormation·doFormation 잠금·감독 교체 3경로·load 이전·배지·적성 경고 압축) · `css/style.css`(v117 블록 90줄) · `index.html`·`sw.js`(`?v=117&b=132` · `CACHE='dot-soccer-v117-20261208-1'` · title/description) · `js/i18n.js`(TITLES 7개 언어) · `manifest.webmanifest` · 신규 `scripts/v117_check.py`. 경기 엔진(`match.js`)·세이브 키·인앱결제는 손대지 않았다(새 세이브 필드는 `formationFix` 1개, 기존 `formExp` 보존).
> ⑫ **남은 것** — ① 새 UI 문구(`고유 3 · 감독을 바꾸면 새 3개`·`감독실 ›`·`외 N명` 등)는 **한국어만**: 7개 언어 사전 미추가(다른 언어에서는 한국어로 보인다). ② 스페셜 비서 10명의 **메인 지정 포메이션 버프**는 이제 그 대형이 감독 3개에 든 감독을 써야 발동 — 9명은 해당 감독이 4~21명 있어 실사용 문제 없고, **유하린(sec_harin)의 `4-4-1-1` 은 게임에 없는 대형이라 v117 이전부터 죽어 있던 v107 데이터**(별건, 원하면 4-4-2S 같은 실재 대형으로 바꾸면 된다).

> **[v116]** 기준 **v116 (`?v=116&b=131`)** — **가독성·겹침·이름 표시 긴급 수정** (2026-12-08)
> 호진 님 실기 스크린샷 6장 제보(`attachments/2026-12-08/1000015448~1000015453.jpg`): ① 공식전 로비 카드가 서로 겹치고 카드 밖으로 잘리며 **킥오프 말고는 안 눌림** ② 메디컬 센터·유소년 아카데미 글씨가 배경에 묻힘 ③ 유소년 '완숙 25~26세' 배지와 설명이 겹침 ④ 마이팀 상단 `주급 -1,13…` 잘림 ⑤ 선수 이름이 `양 안`·`빈 윤`·`현 차` 처럼 2글자로 바뀜.
> ① **선수 이름 버그(원인 규명)** — `js/data.js` `randName()` 이 한국인지 판정할 때 `SR === SURNAME`(배열 **참조** 비교)을 썼는데, v108 `DS.Country.use('KR')` 가 `DS.NAMES` 를 **복사본**으로 갈아 끼워 참조가 달라졌다(한국인데 '외국' 분기). 그래서 새 선수가 '이름 + 공백 + 성'(`태양 윤`) 4글자로 저장되고, `shortName()` 이 첫 글자를 잘라 `양 윤` 으로 보였다. → 판정을 **내용 비교**로 바꾸고(`성 풀 40자 첫/끝 일치`), `shortName()` 은 공백이 든 라틴권 이름(`Haruto Sato`)을 자르지 않게 고쳤다. **기존 세이브는 `load()` 의 `fixKrNames(d)` 가 1회 복구** — KR 세이브에서 `"두글자 공백 한글자"` 전체 일치 문자열을 `성+이름`(`윤태양`)으로 되돌린다(명부·벤치·유소년·2군·매물·스탯·기록·명전·폼 드라마까지, `d.nameFix = 116`). 실측 시즌15 세이브 **378건 복구 → 0건**, 1군 18명 전원 3글자. 구단명(`d.club`)·로그(`d.log`)는 제외.
> ② **건물 창 12종 대비 전수** — v114 가 클럽·S매치·이적시장을 건물 창(`#modal .sheet.hb-sheet`)으로 옮기면서 기존 `#screen-club`/`#screen-smatch`/`#screen-shop` 스코프의 다크 보정을 못 받아, 흰 카드 위 흰 글씨(`.fd-col` 폼 드라마)·어두운 카드 위 어두운 글씨(`.rs-nm`/`.rs-ov`/`.ac-rew`/`.rc-v`/`.mday-row b`/`.lg-kpi b`)·연두 버튼 위 흰 글씨(`.btn.primary`, `.pc.on`)가 남아 있었다. → `.hb-sheet` 스코프로 **같은 보정을 이식**하고, 스캔 잔여(성향 칩·등급 배지·인라인 색 칩)는 밝기 필터로 정리. **12개 창 전수 스캔 결과 4.5:1 미만 0건**(글자 700여 개, 이모지 제외), 글자 겹침 0.
> ③ **로비(공식전) 겹침·잘림·클릭** — 두 가지 원인. (a) `.lobby` 높이가 `calc(100dvh - …)` **한 줄뿐**이라 `dvh` 미지원 WebView 에서 선언이 통째로 무효 → `height:auto` 가 되어 히어로 내용이 카드 밖으로 흘렀다 → `100vh` 폴백 4곳 추가. (b) v113 이 보조 버튼을 40px 로 키우면서 히어로 내용이 카드보다 커졌는데 `.lb-cta`(킥오프·회복)가 flex 로 **찌그러지며** 자식이 카드 밖으로 밀려나고, 낮은 높이에서 `.lb-teams` 가 14px 로 압축돼 엠블럼·배지가 서로 겹쳤다 → 히어로 안 모든 줄을 `flex:0 0 auto`(압축 금지)로 고정하고, 높이 구간에서 **줄을 접는** 방식으로 정리(≤400px: `lb-nextup`·`lb-mu`, ≤350px: `lb-tc`·`lb-scout`). 실측 **844×390·740×340·900×420 모두 겹침 0 · 히어로 내용 카드 밖 0 · 킥오프/체력/타일4/구단정보 클릭 가능**.
> ④ **유소년 배지 겹침** — `.age-badge` 에 오른쪽 여백이 없어 배지와 뒤 설명이 붙어 겹쳐 보이던 것(`(준조숙)2군`) → `#modal .sheet .age-badge { margin: 1px 4px 1px 0 }`, 카드 맨 아래 `.yth-mat` 는 `.yth` 아래 여백 8px 로 테두리에 잘리지 않게.
> ⑤ **마이팀 주급 잘림** — `.sq-mode` 줄에서 `주급` 칩이 밀려 잘리던 것 → `.modehint`/`.sq-org` 를 `flex-shrink`(9:1)로 먼저 줄이고 `.sq-wage` 는 고정. 실측 칩 오른쪽 끝 = 좌측 칸 오른쪽 끝, 스크롤 0, 네 칸 유지.
> ⑥ **검수 `scripts/v116_check.py` — 로컬 47/47 PASS**(이름 이전·건물 창 12종 대비/겹침·마이팀 주급·로비 3종 뷰포트 겹침/잘림/클릭·콘솔 오류 0·4xx 0). 캡처 `/workspace/work/v116-test/v116shots/`(저장소 커밋 안 함).
> ⑦ **라이브 반영 — 2026-12-08** · 커밋 `cb9f82f` · Pages **built**
>   · `https://hojin8811-dev.github.io/Dot-soccer/?v=116&b=131`
>   · **라이브 md5 7/7 일치** — index · sw · js/game · js/data · js/i18n · css/style · manifest
>   · **라이브 `scripts/v116_check.py live` 47/47 PASS** — 이름 이전(시즌15 세이브 378→0) · 건물 창 12종 저대비 0/겹침 0 · 마이팀 주급 칩 = 좌측 칸 끝(잘림 0) · 로비 3종 뷰포트 겹침 0/잘림 0/클릭 OK · 콘솔 오류 0 · 4xx 0
>   · **라이브 뷰포트 매트릭스 8종**(844×390 · 740×340 · 740×360 · 780×360 · 812×375 · 900×420 · 960×450 · 1024×500) — 겹침 0 · 히어로 내용 카드 밖 0 · 가로 넘침 0 · 타일 2열 유지
>   · 캡처(로컬 보관, 저장소 커밋 안 함): `/workspace/work/v116-test/v116shots/v116-LIVE-{lobby-844x390,lobby-740x340,lobby-900x420,medical,youth,training,hof,office,tactics,stadium,arena,hall,nego,scout,out,squad}-844x390.png`
> ⑧ **바뀐 파일** — `css/style.css`(v116 블록 238줄 + 로비 높이 폴백 4곳) · `js/data.js`(randName 판정) · `js/game.js`(shortName·fixKrNames·load 훅) · `index.html`·`sw.js`(버전 `?v=116&b=131` · `CACHE='dot-soccer-v116-20261208-1'` · title/description) · `js/i18n.js`(TITLES 7개 언어) · `manifest.webmanifest`. 경기 엔진(`match.js`)·세이브 키·인앱결제는 손대지 않았다(새 세이브 필드는 `nameFix` 1개).

> **[v115]** 기준 **v115 (`?v=115&b=130`)** — **10시즌+ 장기 밸런스 패치를 v114 건물 허브 위에 병합** (2026-12-08)
> 주급 곡선(지수 3.1→2.2 · OVR 70 배율 1.5→1.10 · 80+ 1.22) · 수입·승격 보호(중계권 1부 500/2부 240 · 매치데이 1,400 · 승리 580 · 순위 상금 18,000/8,000 · `INCOME_K` 0.75 · 승격 보조금 50,000 + 첫 시즌 중계권 ×1.5) · AI 동반 성장 상한 12→6·+0.6/시즌·상한 88 · **36세 은퇴 제안 / 38세 자동 은퇴(코치 전직 무료)** · 유소년 승격 2명/시즌 · 프레스티지 668,000→**420,000** · MP→금화 전환 · 전술 연구소 일괄 전수 · 로비 주급 경고 배지
> ① **수치·시스템만** 바꿨다 — 경기 엔진(`match.js`)·화면 구조·세이브 키(`saveFormat` 2)·PvP·인앱결제는 손대지 않았다. 새 상태는 `S.retireAsk`·`S.retireLog`·`S.promoFirst` 3개(없는 옛 세이브는 그대로 동작).
> ② **15시즌 실측(같은 시드 · 실제 90분 엔진)** — 패턴 A: 자금 0원 시즌 **6→0** · 1부 소속 **2→12시즌** · **1부 우승 4회**(전 0) · XI **69.1→80.5** · 프레스티지 **1/8→8/8**. 패턴 B: 평균 나이 **40.6→28.5** · 최고령 **47→36** · XI **51.2→74.5** · 1부 **1→14시즌**.
> ③ **v114(건물 허브) 위로 리베이스** — 작업을 시작할 때 `origin/main` 이 이미 **다른 v114**(클럽·S매치·이적시장 건물 진입형 허브, 커밋 `48b53c0`, `?v=114&b=129`)를 올려 둔 상태여서, 그 위로 다시 얹고 버전을 **v115(`?v=115&b=130`)** 로 올렸다. `js/game.js`·`css/style.css`·`js/data.js`·`js/v107.js` 는 3-way 병합으로 충돌 0, 손으로 맞춘 곳은 `index.html`·`sw.js`(버전 문자열·title/description·`CACHE='dot-soccer-v115-20261208-1'`)와 이 문서의 머리말뿐이다. 허브의 건물 섹션 생성기(`DS.Zone.body`·`hubSub`/`hubSec`)와 밸런스 수치가 같은 `game.js` 안에서 각자 자리에 들어갔고, 옮겨 간 화면(전술 연구소의 MP 교환·일괄 전수, 훈련장의 은퇴 관리)에서도 v115 동작을 확인했다.
> ④ **검수** — 병합 전 트리에서 `work/sim/check_v114.py` **20/20 PASS**(로컬 844×390 · 콘솔 오류 0 · HTTP 4xx 0) · 구세이브 마이그레이션 `check_v114_migrate.py` 통과. **병합 뒤** `scripts/v114_check.py` **135/135 PASS**(건물 허브·탭 순서·마이팀 네 칸)에 더해 은퇴 틱·허브 안 일괄 전수 버튼·MP 금화 전환·주급 배지를 실측으로 다시 확인했다(아래 검증 절 '병합 후 재검').
> ⑤ 자세한 표·근거·남은 위험은 문서 끝 "## v115 — 10시즌+ 장기 밸런스 패치" 절에 있다.
> ⑥ **탭 제목** — `js/i18n.js` 의 `TITLES`(7개 언어)가 런타임에 `document.title` 을 덮어써서 v113 문구에 멈춰 있던 것을 v115로 맞췄다(브라우저 탭·앱 제목이 v113으로 보이던 것).
> ⑦ **라이브 반영 — 2026-12-08** · 커밋 `19c0c5b`(기능) + `c742c8b`(탭 제목) · Pages **built**
>   · `https://hojin8811-dev.github.io/Dot-soccer/?v=115&b=130`
>   · **라이브 md5 10/10 일치** — index · sw · js/game · js/i18n · js/data · js/v107 · css/style · manifest · css/v114 · js/v114
>   · **라이브 실기 13/13 PASS**(844×390, Playwright) — 탭 제목 v115 · 세이브(시즌 15) 로드 · v115 훅 · `INCOME_K 0.75`·중계권 500/240·매치데이 1,400·승리 580 · 프레스티지 420,000 · AI 상한 6 · 클럽 허브 6건물 + 건물 아트 · **전술 연구소 일괄 전수 3건 클릭 → 조각 123→111** · 마이팀 네 칸 스크롤 0 · 콘솔 오류 0 · 4xx 0
>   · **라이브 1시즌 넘김 + 1경기 완주** — `새 시즌 시작` S15→S16: **38세 자동 은퇴 7명**(1군 18→11 · `retireLog` 7건) · **36~37세 은퇴 제안 3명 대기** · 자금 25,133→44,433. 관리자 스킵으로 90분 완주 → 결과서 `2:2`(xG 0.5:0.5 · 점유 49%) · 라운드 R0→R1 · 자금 44,433→47,234(경기 수입 − 주급 정산) · `__DS_ERRS 0` · 콘솔 오류 0 · 4xx 0
>   · 캡처(로컬 보관, 저장소 커밋 안 함): `/workspace/work/v115-test/live/v115-LIVE-{lobby,hub-club,research-batch,squad,match,match-result,retire-sheet}-844x390.png`
>
> **[v114]** 기준 **v114 (`?v=114&b=129`)** — 클럽·S매치·이적시장 **건물 진입형 허브** · 탭 순서 · 마이팀 패널 4칸 (2026-12-08 · **v113 최신 main 위에 병합해 배포**)
> 호진님 지시 "클럽탭뿐만이 아니라 다른탭도 s매치 탭이랑 이적센타랑? 그리고 각자 어울리는곳으로 이동 지금 작업중이니까 뒤에서 작업해놓고 이따가 내가 말하면 올려" + 체리 협업 교통정리(그때 v113 작업 중 → v114 는 UI 개편만, `js/iap.js`·QA 3건·`IAP_PUBLIC` 은 손대지 않음). **v113 은 2026-12-08 완료돼 최신 main 에 올라왔고, v114 는 그 위에 병합했다.**
> ① **세 탭이 "2.5D 건물 캠퍼스" 한 화면** — 세로 대시보드 나열을 없애고, 건물을 누르면 기존 `#modal`(sheet)로 전용 창이 열린다. 스크롤 없이 844×390·740×360에 정확히 들어가고 겹침·넘침 0.
>   · 클럽 = 「구단 캠퍼스」 5건물(`전술 연구소`·`메디컬 센터`·`유소년 아카데미`·`훈련장 · 2군실`·`명예의 전당`) + 하단 `구단 사무국` 바로가기
>   · S매치 = 「스페셜 스타디움」 3건물(`스페셜 매치 경기장`·`주간 챌린지 아레나`·`S매치 전적 · 배지관`)
>   · 이적시장 = 「이적 센터」 3건물(`이적 협상실`·`스카우트 사무소`·`방출 · 계약 창구`)
> ② **기능 재배치(누락 0)** — 감독실(스킬트리·고유 포메이션·MP 교환) → 전술 연구소 · 교본·조각 전수(researchHTML) → 전술 연구소 · 무료 휴식·광고 회복·처방 아이템(드링크/회복 파티를 이적시장에서 옮김) → 메디컬 · 특훈·롤 진화·2군·베테랑 플레잉 코치(S매치에서 뺐음)·은퇴 관리 → 훈련장 · 명성·트로피·통산기록·유산·명전 → 명예의 전당 · 구단 위상/보드진/스태프/스폰서/구장 프레스티지/스킨/꾸미기/초기화 → 사무국.
> ③ **건물 안 본문은 기존 생성기 재사용** — `renderClub(hubSub)`·`renderSmatch(hubSec)`·`renderShop(hubSec)`에 섹션 인자를 더해, 건물 섹션 HTML을 문자열로 돌려준다(`DS.Zone.body`). 그래서 특훈·영입·협상·방출·휴식 등 기존 액션·수치·세이브는 **한 줄도 바꾸지 않았고** 그대로 동작한다(검수에서 실제 클릭으로 확인).
> ④ **뒤로가기(popstate)** — 건물 창이 `#modal.on` 이므로 기존 백가드가 그대로 "열린 창만 닫기"를 한다. Playwright `page.go_back()` 검증: 창만 닫히고 URL·앱 유지, 탭 유지, 한 번 더 → 홈 탭. 안쪽 시트(선수 상세)를 닫으면 보던 건물 창으로 복귀.
> ⑤ **7개 언어** — 새 UI 문구 54항목을 `js/i18n/v114-<lang>.js`(en·ja·zh-TW·vi·es·pt)로 손번역. 건물 이름·설명의 이모지는 별도 span 으로 빼서 번역 대상 글자만 남겼다. 6개 언어 허브 화면 한글 잔존 0.
> ⑥ **검수 `scripts/v114_check.py` 85/85 PASS** — 캠퍼스 겹침/넘침/스크롤 0(844×390·740×360), 11건물 열기·닫기, 휴식/갱신/내놓기/철회 동작, 뒤로가기, 안쪽 시트 복귀, v112 감독실 콘텐츠 노출, 킥오프 진입, 콘솔 오류 0 · `__DS_ERRS` 0. 캡처 `/workspace/tmp/campus_prep/shots/`.
> ⑦ **자산** — `assets/buildings/*.webp` 11장(640px·48~75KB·합 720KB). 클럽 5장은 호진님 시안 원본(`downloads/club-buildings/`)을, S매치·이적시장 6장은 같은 톤(다크 에메랄드 + 앤틱 골드 2.5D)으로 새로 생성했다.
> ⑧ **병합 메모(v113 위에 v114)** — 수정 파일 3개(`index.html`·`js/game.js`·`sw.js`), 신규 20개. game.js 안의 기존 라인은 삭제 24줄 = S매치 베테랑 코치 / 이적시장 아이템 카드 이동분뿐. `renderClub` 백업 경로('team'·'record')는 지우지 않고 그대로 두어 되돌리기 쉬움. 체리의 v113 주간 디비전 카드는 `renderSmatch` 본문에 들어올 수 있음 — 병합 시 `secArena`(주간 챌린지 아레나) 안에 넣으면 된다.
> ⑨ **v114b — 탭 순서 + 마이팀 다듬기**(호진님 추가 지시 "같이 탭 순서 마이팀이 두번째로 올리고 다음 클럽 이적시장 매치로 해줘" · "마이팀 두 군데 다듬기")
>   · **탭 순서** `공식전 → 마이팀 → 클럽 → 이적시장 → S매치` — `index.html` `#tabbar` 버튼 DOM 순서만 바꿨다. `setTab()` 은 `data-tab` 으로 찾고 튜토리얼·가이드·뒤로가기도 탭 인덱스를 쓰지 않아 다른 코드는 고칠 곳이 없었다(전수 grep: `nth-child`·`tabbar` 위치 참조 0).
>   · **마이팀 우측 패널을 네 칸으로** — 전에는 283×333 칸에 1,360px 를 세로로 쌓아 변형 포메이션 카드가 화면 끝에서 반쯤 잘리고 전술·지시는 스크롤로만 닿았다. 이제 `포메이션 / 전술·지시 / 카드 / 성향·체력` 서브 탭(`.sq-panes`)으로 나눠 **네 칸 모두 844×390·740×360 에서 스크롤 0·잘림 0** (칸 버튼은 `data-act="sqpane"`, 상태는 저장하지 않는 화면 변수 `sqPane`).
>     기능 누락 0 — 가족/변형 포메이션 칩 · 자리 적성 경고 · 라인업 버튼 5개(자동 배치·역할 지정·롤 진화·선수 방출·조작 가이드) / xG·압박·체력 KPI · 주급 · 커스텀 전술 지시(3행·프리셋 4종·저장 슬롯) / 전술 카드 덱(3열 아트) / 팀컬러·성향 칩 · 7각 상성표 · 팀 체력. 주급은 KPI 카드에서 빼고 좌측 모드줄 칩(`.sq-wage`)에 그대로 남겼다(중복 제거).
>     긴 번역(영·스·포·베)에서만 칸 내용이 넘치면 아래쪽이 부드럽게 페이드되며 그 안에서 스크롤된다(`.can-scroll`, 한국어는 해당 없음).
>   · **벤치 ⓘ 배지** — 카드 우상단에서 얼굴·이름을 덮던 것을 카드 위 빈 줄 오른쪽으로 옮기고 16px 로 줄였다(터치 히트 영역은 유지). 유망주·코치 표식(`pc-yt`·`pc-vet`)도 같은 줄 왼쪽으로 옮겨 ⓘ 와 겹치지 않는다. 740×360 에서는 얼굴 18px·배지 14px 로 줄여 겹침 0.
>   · **검수** `python3 scripts/v114_check.py` **135/135 PASS** — [10] 탭 순서(이름표·y좌표·탭 전환) · [11] 네 칸 잘림/스크롤/가로넘침 0 + 칩·세그먼트·버튼 실제 클릭(포메이션 변경·압박 100·역할 지정/덱 편성/7각 시트 열림) · [12] 벤치 ⓘ 얼굴·이름 겹침 0 · [13] 콘솔오류·`__DS_ERRS` 0 · [14] 740×360 동일. 캐처 `v114-squad-*`·`v114-taborder-*`.

> ⑩ **v113(체리) 최신 main 위 병합 — 2026-12-08** (`6865848`, `?v=113&b=128` 트리 기준)
>   · `js/game.js`·`HANDOFF.md`·신규 파일(20개)은 `git apply --binary` 그대로 적용(충돌 0). 손으로 합친 곳은 두 파일뿐 — `index.html`(버전 문자열·`#tabbar` 순서·v114 스크립트 8줄), `sw.js`(버전 문자열·precache 9줄·CACHE 이름).
>   · **v113 보존 확인** — 하프타임 팀 토크(전반 종료 시트 1회·선택지 3) · 주간 디비전 배지/상세/정산 · 교체창 경기 중 체력 · 터치 40px · 타이틀 겹침 0 · 협상 결과 줄 · 킥오프 모멘텀 40 · `IAP_PUBLIC=false` · `js/i18n/v113-*.js` 6개 모두 그대로. `scripts/v113_check.py` **135/141** — 실패 6건 중 2건은 `?v=113&b=128`·구 CACHE 이름을 못박은 버전 검사, 4건은 `#screen-shop .nego-last` 셀렉터(이적시장이 '이적 협상실' 건물 안으로 들어가 `#modal .nego-last` 가 됨). **같은 항목을 새 위치에서 실측 확인** — `협상 거절 · 상대 요구 5,700 · 남은 협상 2회` / `협상 성공 · 상대 요구 5,700 → 4,550` + `.nego-last.ok`.
>   · **v113 이 키운 상단 바(44px)로 2px 모자라던 곳 2군데** — 허브 `.cp-wrap` 높이 `calc(100dvh - 58px) → -60px`, 마이팀 `.sq-right` gap `4 → 3px`. 두 줄 말고는 v114 쪽 CSS 를 건드리지 않았다(v113 이전 값 58px 은 v112 상단 바 36px 기준이었다).
>   · 버전 일괄 `?v=114&b=129`(index 71곳·sw 78곳) · `sw.js` `CACHE = 'dot-soccer-v114-20261208-1'` · title/description v114.
>   · `js/iap.js` · `IAP_PUBLIC` · v113 QA 3건(타이틀 겹침·교체창 체력·터치 타깃)은 **한 줄도 손대지 않았다**.
> ⑪ **v114 최종 검수** — `scripts/v114_check.py` **135/135 PASS**(844×390 · 740×360) · `scripts/v113_check.py` 위 6건 외 전부 PASS · 콘솔 오류 0 · `__DS_ERRS` 0.
> ⑫ **라이브 반영 — 2026-12-08** · 커밋 `48b53c0` · Pages **built**
>   · `https://hojin8811-dev.github.io/Dot-soccer/?v=114&b=129`
>   · **라이브 md5 9/9 일치** — index · sw · css/v114 · css/style · js/v114 · js/game · js/i18n/v114-en · assets/buildings/bldg_tactics · bldg_smatch_arena
>   · **라이브 실기 13/13 PASS**(844×390, Playwright) — 탭 순서 · 세 허브 스크롤0/넘침0 · 전술 연구소 건물 열림/뒤로가기로 창만 닫힘(클럽 탭 유지) · 마이팀 네 칸 · 콘솔 오류 0 · `__DS_ERRS` 0 · 404 0
>   · v113 기능 라이브 확인 — 로비 `🏅 브론즈 이번 주 승점 0 남은 시간 5일 8시간` 배지 + 주간 디비전 상세 시트 정상
>   · 캡처(로컬 보관, 저장소엔 안 올림 — `.gitignore` `/preview/`): `/workspace/ds-v114/preview/v114/v114-live-{club,smatch,shop,squad,home-wkdiv,building-tactics}-844x390.png`
> 기준 **v112 (`?v=112&b=127`) — 코믹 톤 패치(문장만)**: 오프닝 4컷 내레이션 · 창단식 0~3단계 비서 한하늘 대사 · 감독 50명 `tacticLine`/`story` · 라커룸 이벤트 11종 설명·선택지 · 경기 중 비서 제보 4종 · 결과서 코믹 한 줄/종료 해설 · 7개 언어 손번역 177항목 · 2026-12-08
> ① **수치·밸런스·세이브 키 무변경** — 바뀐 것은 화면에 찍히는 문자열뿐이다. 정적 검사(`scripts/_v112_managers.py` 재실행으로 확인): 감독 50명의 id·name·age·rarity·formation·alt·tacticStyle·style·traits 전부 동일, 라커룸 이벤트 11종의 k·순서·`fx`·`note` 전부 동일. 결과 계산·저장 필드·분기 조건은 손대지 않았다.
> ② **새 파일 `js/v112.js`** — 로드 순서 `… → js/v109.js → **js/v112.js** → js/match.js → js/game.js`. 결과서 코믹 한 줄 표 `DS.V112.DRIB`(nil·win·bigwin·comeback·draw·loss·bigloss 각 2문장)와 `DS.V112.scenario(gf, ga, goals)`(득점 순서로 역전승 판정, 랜덤 없음). `game.js` 의 `coachOneLine()` 이 지표 한 줄 아래 `.cr1-drip` 로 붙이고, `match.js` 의 `endMatch()` 가 종료 휘슬에 해설(🎧) 한 줄로 읽는다. 실패해도 경기 종료를 막지 않게 try 로 감쌌다.
> ③ **7개 언어 사전 `js/i18n/v112-<lang>.js`(6개)** — 손번역 177항목씩, `mt-*`·`<lang>.js` 뒤에 로드되어 덮는다. 감독 한마디·소개, 오프닝 4컷, 창단식 비서 대사·힌트, 이벤트 설명·선택지, 결과 한 줄, 경기 중 제보 문장 포함. 창단식 화면 제목 3종도 override(`Fundo borrador` 같은 기계번역 교체). 동적 문장은 `patx-*.js` 패턴 `^감독님, 상대 (왼쪽|오른쪽) (풀백|측면)이 이제 걸어다닙니다! …` — `왼쪽·오른쪽·풀백·측면` 도 사전에 추가했다. 창단 드래프트 대사는 `{n}` 템플릿(`DS.I18N.t(..., {n: 감독이름})`)으로 이름이 언어별 문장 안에 자연스럽게 들어간다.
> ④ **검수 훅** — `DS.game.qa.v112`(`events()`·`cuts()`·`managers()`·`lines()`·`scenario()`·`eventOpen(k)`)는 검수 전용 읽기 훅이다.
> ⑤ **라이브** — `https://hojin8811-dev.github.io/Dot-soccer/?v=112&b=127` · 커밋 `78e116e` · Pages built · **라이브 md5 9/9 일치**(index·sw·css/style·js/data·js/game·js/match·js/v112·js/i18n/v112-en·js/i18n/v112-es) · 라이브 `scripts/v112_check.py live` **80/80 PASS** · 라이브 실기 캡처 `browser/v112/v112-LIVE-opening-cut1-844x390.png`·`v112-LIVE-report-844x390.png`.
> ⑥ **검수** — `python3 scripts/v112_check.py` **80/80 PASS**(로컬 844×390 · 라이브는 `… live`): 창단식 0~3단계 대사·오프닝 4컷·감독실·이벤트 시트·비서 제보·결과서 `.cr1-drip`·15장 캡처(`browser/v112/`) + 7개 언어(신규 170문장 사전 100% 등록 · 창단식·오프닝·이벤트 한글 잔존 0 · 콘솔 오류 0). 회귀 `scripts/v111_check.py` **23/23 PASS**.
> 기준 **v110 (`?v=110&b=125`) — 성향 7색 분리(빨주노초파남보)** · 2026-12-08
> ① **색만 바뀌었다** — 기능·수치·세이브 키 변화 없음. 성향 색 정의는 두 곳뿐: `js/data.js` `LOCKER`(fight `#F4364C` · crea `#FF9A1F` · dev `#2FD07A` · calm `#3FB6FF`) + `js/v107.js` `LOCK_ADD`(bold `#FFD60A` · tech `#5A5AF0` · tune `#C05CFF`). 화면은 전부 `DS.V109.lockOf(k).color`(`--lc`)로 읽으므로 하드코딩된 성향색은 없다(대형·전술·능력치·유니폼 색은 성향색이 아니므로 그대로).
> ② **라이브** — `https://hojin8811-dev.github.io/Dot-soccer/?v=110&b=125` · 커밋 `4ebddb0` · Pages built · 라이브 md5 **9/9 일치**(index·css/style·js/data·js/v107·js/v109·js/game·js/match·sw·manifest) · 라이브 `scripts/v110_check.py live` **75/75 PASS** · 성향 7색 비교 스트립 `browser/v110/00-strip-844x390.png`(및 `-tight`·`390x844`·`LIVE-00-strip-*`) · 7각 상성표 `v110-02-tc7-chart-844x390.png` · 팀컬러 바 `v110-01-squad-tcbar-844x390.png` · 상성 배지 `v110-05-prematch-matchup-844x390.png` · 이적시장 칩 `v110-15-market-4cards-844x390.png`
> 기준 **v109 (`?v=109&b=124`) — 7종 성향 통일(투지·창의·헌신·냉정·기교·화합·패기) · 팀컬러 시너지(2·4·6·8·10 / 감독 ×1.5) · 7각 순환 상성 · 국가대표팀 개편(1부 우승 해금 · 1·2부 전 구단 선발 · 국민 여론 · 5경기) · v108 번역 보정** · 2026-12-07
> v109는 호진님 확정 사항(성향·상성 통일 + 국대 개편 + 튜토리얼/UX + 번역 2건)을 묶은 **마지막 콘텐츠 패치**다. 새 콘텐츠는 여기서 멈추고, 이후엔 잔버그·12/18 인앱결제만 다룬다.
> ① **로드 순서가 하나 늘었다** — `… → js/v107.js → **js/v109.js** → js/match.js → js/game.js`. v109.js 가 `DS.LOCKER` 이름(투지·창의·헌신·냉정·기교·화합·패기)을 통일하고 `DS.lockSynergy`·`DS.pickLock`·감독 성향을 덮어쓰므로 **v107 뒤, match 앞**을 지킬 것. 세이브 키(fight/crea/dev/calm/tech/tune/bold)는 절대 바꾸지 않는다.
> ② **팀컬러 시너지** — 선발 11명의 **주력 성향 한 갈래만** 센다: 3·5·7·9·11명 → 조직력 **+2·4·6·8·10**, 감독 성향 일치 시 **×1.5(3·6·9·12·15)**. `chemistry()` 가 `DS.lockSynergy(list, mgrLock)` 을 읽고, `teamPower()` → `cfg.homePower` → 경기 powerGap 으로 흘러간다. 상대도 `awayColorOf(prep).value/12` 만큼 원정 전력에 더한다.
> ③ **7각 순환 상성** — `V109.CYCLE = [fight, calm, bold, tech, dev, tune, crea]` (앞이 뒤를 이김). 양 팀 주력이 맞붙으면 `cfg.v109.edge`(+1/−1) 와 `edgeOvr 2.4` 가 `match.js gapOf()` 에서 가상 OVR 로 더해진다. UI 는 경기 전 배지 + `tc7Sheet()`(SVG 7각) + 스쿼드 상단 `tcBarHTML()`.
> ④ **국가대표팀** — 해금은 **1부 리그 우승 1회**(`ensureSeasonReview` 에서 `V109.titleWon` → 그 시즌 말 `V109.offer`). 오퍼는 `nat.offerAt`(한 시즌 유효)로 관리하고 수락하면 `nat.nextAt = 시즌+4`. 선발은 `V109.natPool(st)`(내 구단 + 39개 구단 대표 5명씩 = 195+) → `autoNat()` 추천 → `v109NatSheet()` 에서 부/성향 필터·정렬·교체 → 확정 시 `wc.state.squad`(18명)로 저장. 월드컵 경기는 `cfg.lineup` 을 `V109.natLineup(w)` 으로 갈아 끼우고 `homeName = 나라 + 대표팀`, bench 7명. 5경기 = 조별 3 + 4강 + 결승, 2승 미만 조별 탈락, 무승부는 기존 `pkSoKind` 승부차기. 여론은 `V109.opinionStart/After`(0~100), 대회 후 `V109.natAfter` 가 내 선수 레벨·잠재·🎖국가대표 칭호·피로, 라이벌 구단 `nat.scout[tid] = 시즌+2` → 이적시장 −20%.
> ⑥ **라이브** — HUD·결과서의 홈 이름은 `homeSideName(kind)`(국대 경기면 '나라 대표팀', 리그면 우리 구단). 경기 상단 대회 태그도 `🌍 월드컵 조별 1차`로 표시한다.
> ⑥ **라이브** — `https://hojin8811-dev.github.io/Dot-soccer/?v=109&b=124` · 최종 커밋 `9aedd95`(기능 `9fbeb3b` + HUD 대표팀 이름 보정) · Pages **built** · 라이브 md5 **8/8 일치**(index·js/v109·js/game·js/match·js/data·css/style·sw·manifest) · 라이브 `scripts/v109_check.py live` **75/75 PASS**(HUD 보정 후 재검) · 캡처 `browser/v109/`(14장, 844×390·740×360)
> ⑤ **검수** — `python3 scripts/v109_check.py`(로컬 75/75) · `… live`(라이브). 캡처 `browser/v109/`. 문구 수집 `scripts/_collect109.py` → `scripts/i18n_mt.py` → `js/i18n/mt-*.js`, 사람이 다듬은 v109 사전은 `js/i18n/<lang>.js` 끝 블록, 동적 패턴은 `js/i18n/patx-*.js`.
> 기준 **v108 (`?v=108&b=123`) — 글로벌 다국어 7종(한국어·영어·일본어·번체중국어·베트남어·스페인어·포르투갈어) · 16개국 시작 리그 프리셋 · 창단식 0단계 국가 선택** · 2026-12-07
> v108은 호진님 지시 **"글로벌 동시 출시용 7개 언어 다국어 + 국가별 시작 리그 프리셋"** 과 추가 지시 **"국가는 더 늘려도 상관없는데"** 를 함께 담았다. 언어는 지시대로 7개, 국가는 **16개국**으로 늘렸다.
> ① **i18n 엔진 `js/i18n.js`** — 이 게임은 화면을 모두 JS(innerHTML)로 그리므로 번역을 네 겹으로 처리한다. (a) **사전**: `js/i18n/mt-<lang>.js`(화면에서 실제로 수집한 한국어 1,613문장 자동 번역) + `js/i18n/mtx-*`(검수 중 발견한 누락 보충) + `js/i18n/<lang>.js`(사람이 다듬은 핵심 UI — 이것이 마지막에 로드돼 기계 번역을 덮는다) (b) **패턴 `js/i18n-dict.js`·`patx-*`**: 숫자·이름이 끼는 문장을 정규식으로(띄어쓰기 차이는 `\s*` 로 무시) (c) **` · ` 조각 분해** (d) **폴백**: 사전에 없는 고유명사는 한글 로마자 표기(성씨 관용표기 김 Kim·이 Lee…). **MutationObserver** 가 새로 그려지는 DOM 의 글자·placeholder·title·aria-label·`<option>` 까지 따라간다. `<b>` 로 쪼개진 제목은 문장 전체를 한 번에 옮겨 강조가 깨지지 않게 했다.
> ② **언어 선택** — 첫 실행에서 `navigator.languages` 자동 감지(zh-HK/zh-TW→zh-TW, pt-BR→pt, es-*→es, 그 외→en), 타이틀 우상단 🌐 과 **상단바 🌐 칩**으로 언제든 변경, `localStorage['dot-soccer-lang']` 저장, `?lang=` 파라미터 지원. 타이틀 그림 아래에 현재 언어로 게임 이름 캡션을 얹는다(그림 자체는 한국어 원화 그대로 — 원화 교체는 다음 과제).
> ③ **국가 프리셋 `js/v108.js`** — 16개국: 🇰🇷KR 🇯🇵JP 🇹🇼TW 🇭🇰HK 🇻🇳VN 🏴EN 🇺🇸US 🇪🇸ES 🇧🇷BR 🇵🇹PT 🇦🇷AR 🇲🇽MX 🇫🇷FR 🇩🇪DE 🇮🇹IT 🇳🇱NL. **창단식 0단계**(구단명 앞)에서 고르면 그 나라 **1·2부 39개 구단**(도시 + 창작 마스코트 46종 조합, 결정적 생성 — 같은 나라면 늘 같은 리그)과 **현지 성·이름 풀**(성 20~30 · 이름 24~30)이 만들어지고, 우리 구단은 2부에서 출발한다. 한국(KR)은 `data.js` 기존 리그·이름 그대로. 실존 구단·실존 선수명은 쓰지 않는다. 구단명 최대 글자는 라틴 문자권에서 24자(한국 12자), 추천 구단명도 나라별.
> ④ **세이브 호환** — 저장에 `country` 하나 추가. 없으면 **KR** 로 읽어 기존 한국 리그·선수명·진행이 그대로 살아난다(`load()` 가 표·대진표 검사 전에 국가를 먼저 적용). `saveFormat: 2` 유지, v107 이하 세이브 그대로 동작.
> 검수 **`scripts/v108_check.py` 166/166 PASS**(로컬) — 7개 언어 × (국가 화면·창단식·로비·스쿼드·클럽·이적시장·경기 HUD·결과서) **콘솔 오류 0 · 한글 잔존 0 · 넘침 0**, 세로 390×844 가로 안내 3개 언어, **16개국 리그 39팀·구단명 중복 0**, 옛 세이브(KR 유지·진행 유지). 번역 자동화 도구 `scripts/i18n_mt.py`·`i18n_mt_misses.py`·`i18n_templates.py`.
> 기준 **v107 (`?v=107&b=122`) — 감독 성향별 특화 스킬트리(시즌 누적 MP·5번째 전용 계열) · 선수 성향 7종 × 감독 × 전술 시너지 · 4시즌마다 국가대표팀 임시 감독(월드컵) · AI 동반 성장 · 구장 프레스티지/특급 전지훈련 골드 싱크 · 스페셜 비서 10명 [메인]+[서브] 2줄 정체성 · 골 폭죽 5종/엠블럼 스킨 5종 상점 · 무료 유저 대전 광장(Cloudflare Workers + D1)** · 2026-12-07
> v107은 호진님 지시 **5건**(① 감독별 특화 스킬트리 & 선수 성향 시너지 ② 4년마다 국가대표팀 임시 감독 + 장기 무한루프 ③ 스페셜 비서 10명 구매 동기 개편 ④ 골 폭죽·엠블럼 스킨 확장 ⑤ 무료 유저 대전 광장 서버 연동)을 한 패치로 묶은 것이다. v106의 개인 체력·노쇠·연구소·비서 제보는 **그대로** 두었다.
> ① **감독 스킬트리 개편** — 계열이 **5개**가 된다(공격·수비·유망주·모멘텀 + **지금 감독 성향 전용 1개**). 전용 계열 7종: 균형 설계·압박 사냥꾼(gegenpress)·점유의 설계(tikitaka)·역습 설계도(counter)·측면 공장(wingplay)·직선 돌파(direct)·변형 대형(hybrid3241), 각 3노드. **시즌 게이트**: 일반 1~4단 = 시즌 1·2·3·5, 전용 3노드 = 시즌 2·4·6. **MP 시즌 상한** `V107.mpCap(season) = min(40, 12+2×(시즌-1))` — 한 시즌에 몰아 찍을 수 없다(19노드 완성까지 8시즌+). `addMp()` 하나로 시즌 결산·타워·경기 보상이 모두 상한을 거친다. 스킬 계수 집계(`skillFx`)는 전용 계열까지 읽는다(이전 코드는 `DS.MGR_SKILLS` 16노드만 집계).
> ① **선수 성향 시너지** — 라커룸 성향이 4종 → **7종**(투지·창의·헌신·냉정 + **테크니션·조율자·저돌적**). `DS.LOCK_FX` 계수표에 3종 추가, 경기 엔진의 성향 카운트(`blankLockCount`)를 `DS.LOCKER` 에서 동적으로 만든다. **감독 성향 × 우리 전술 × 선발 성향 조합** 8종 규칙(예: 압박 감독 + 투지2·저돌적2 = 사냥꾼 팩 → 압박 +8 · 슛 시도 +4%). 발동 시너지는 `v42MatchPayload` 에 계수로 합산되고, 경기 cfg `v107.syn` 으로도 넘어간다.
> ② **국가대표팀 임시 감독(월드컵)** — **4시즌마다**(시즌 4·8·12…) S매치에 제안 카드. 수락하면 **8강 → 4강 → 결승** 3경기(가상 국가 8팀: 청룡 공화국·백호 연방·붉은 사막·설원 왕국·해양 제국·알프스 연방·초원 연맹·섬나라 연합). 경기 kind = `worldcup`(리그 라운드·S매치 이용권 소모 없음, 무승부는 승부차기 `pkSoKind` 포함), 승리 보상 9,000/14,000/32,000 + 명성·MP·팬, 우승은 `wc.trophies` 에 누적. 지면 탈락.
> ② **AI 동반 성장** — `V107.aiNext()` 가 시즌 시작마다 우리 전력(1부 60·2부 52 기준, 3당 +1, 상한 12, 한 시즌 최대 +2)을 보고 리그 AI 보너스를 올린다. `aiScaleK()` 가 리그 구단에만 적용되어 **표시 전력(`effPowOf`)과 실제 원정 스쿼드(`buildAwaySquad`)가 같은 값**으로 오른다(타워·대륙·PvP·월드컵은 자체 난이도 유지).
> ② **후반 골드 싱크** — 시설 시스템(v53 폐지) 대신 **구장 프레스티지 Lv.1~8**(12,000 → 210,000, 매치데이·팬·스폰서·시작 체력·훈련 EXP 보정) + **특급 해외 전지훈련**(6,500 × 시즌 2회, 전 선수 EXP +900·체력 +8·팬 +300). 클럽 > 구단 탭.
> ③ **스페셜 비서 10명 2줄 정체성** — `sp_01~10`(=sec_yerin~sec_chaerin)에게 **[메인] 포메이션 지정 포지션 버프 1줄 + [서브] 구단 운영 보너스 1줄**, 정확히 2줄. 메인은 10개 포메이션 모두 다르고(4-4-2·4-3-3·3-5-2·4-2-3-1·5-3-2·4-1-4-1·3-4-2-1·4-4-1-1·3-4-1-2·4-2-2-2), 슈팅/수비/패스/압박 4계열 +3~4Lv. 경기 엔진은 `cfg.v107.secMain` 의 지정 포지션 선수에게만 슈팅 정확도·xG·태클·패스 오차·압박을 준다. 서브 10종 = 경기 수입·팬·상대 결정력·경기 EXP·스폰서·스카우트 후보·카드 코스트·유소년 성장·경기 후 회복·시즌 상금.
> ④ **폭죽·엠블럼 스킨** — `V105.skins` 에 **오로라·은하** 추가(총 5종), **엠블럼 스킨** 5종(클래식·황금 문장·네온·에메랄드·홀로그램)을 `DS.Art.drawEmblem` 테두리·광채로 구현. 클럽 > 유산·기록 > 구단 꾸미기에 상점 카드를 넣어 금화로 구매·장착하고, 장착 폭죽은 `cfg.v107.fireSkin` 으로 경기 엔진(`V105.skin`)에 적용, 엠블럼 스킨은 **우리 구단 엠블럼에만** 적용된다.
> ⑤ **유저 대전 광장** — `workers/pvp-plaza/`(worker.js·schema.sql·wrangler.toml·README.md) + `js/v107.js` 의 `DS.V107.plaza` 클라이언트. API: 구단 등록/목록/결과 보고/방어 보상/랭킹. **일일 도전 5회**(서버 강제) · 승 +14p/무 +5p/패 −6p · 방어 성공 400골드 하루 1회 · 시즌(ISO 주) 랭킹 → 브론즈~다이아. 서버 주소가 없으면 **오프라인 목 어댑터**로 등록·목록·전적·랭킹·방어 보상이 모두 동작한다(주소는 S매치 > 광장 > [서버 주소]).
> 로컬 검수 **`scripts/v107_check.py` 97/97 PASS**(844×390 · 740×360 · 구세이브 마이그레이션 · 새로고침 유지 · **월드컵 실제 킥오프→결과서** · **Worker 모의 D1 실호출**). 캡처 `preview/v107/`.
> 이전 기준 — **v106 (`?v=106&b=121`) — 선수 개인 체력바(로테이션·벤치 자동 회복) · 기본 스폰서 제거 · 전술 연구소 개인 전수 · 특훈 코스 5종 · 33세+ 노쇠 · U-18 상금 축소 · 2부 AI +2 · 비서 경기 중 제보** · 2026-12-07
> v106은 호진님 지시 **"팀 사기 대신 선수 개인 체력바 · 기본 스폰서 제거 · 전술 연구소 가격 인하 + 개인 적용 · 특훈 직관화(코스) · 33세+ 노쇠 · U-18 상금 축소 + 2부 AI 상향 · 비서 경기 중 돌발 제보"** 를 한 번에 담은 시스템·경제 대개편이다.
> ① **기본 스폰서 제거** — `DS.SPONSORS` = [] (옛 6종은 `DS.SPONSORS_LEGACY` 이름표만). `finishMatch` 의 공짜 `spBonus` 삭제, 클럽의 '기본 스폰서' 카드·승격 결산 '스폰서 배율' 줄 삭제, 옛 세이브 `S.sponsor` 는 부팅 때 null. 수입은 중계권·매치데이·시즌 계약(`v42.deal`)뿐, 전부 `cash()` ×0.65.
> ② **전술 연구소** — 22종 재료 25~35% 인하(중거리 🧩4·📘2→3·1 … 각성 프로토콜 10·6→7·4). 패시브 19종은 **전수 대상 시트**(1군+유소년)에서 **선수 1명에게 장착(소모)** — 빈 슬롯 우선, 둘 다 차면 슬롯 1 교체, 교체분은 `p.passOwned` 에 남아 재장착 가능. 전술 효과 3종은 팀 단위 유지. 옛 세이브의 `v42.research['pass_*']` 팀 공용 해금은 보존(`learnedPass`).
> ③ **특훈 코스** — 6버튼×2조합 콤보 UI 폐기. `DS.TRAIN_COURSES` 5종(스트라이커 킬러·플레이메이커·철벽 수비·수문장 집중(GK 전용)·세트피스 장인)이 오르는 능력치·특성을 버튼에 그대로 표시. 적합 포지션이면 추가 성장 확률 +25%. 비용식·적용 배율(0.45)은 그대로.
> ④ **개인 체력** — `S.morale` 삭제, 선수마다 `p.cond`(0~100). `S.condition` = **선발 11명 평균**(게이트 30 유지). 경기에 뛴 선수만 승 −5~8/무 −9~12/패 −13~16 − 메디컬룸, **벤치·미출전은 +16**. 킥오프 체력은 `45 + cond×0.55`(+[라커룸 스피커] `startCond`). 마이팀 토큰·벤치 카드·1군 명부·선수 상세·컨디션 모달에 초록/노랑/빨강 체력바. 사기 이벤트는 전원 폼 ±N, 회복 아이템은 전원 체력, 드링크(1,200 유지)는 전원 +20·지친 선수 +5, 무료 휴식은 전원 +4.
> ⑤ **노쇠·경제** — 33세+는 `devTick` 대신 `agingTick`(경기마다 40/50/60% 확률로 0.05~0.075 감소, `f*` 소수 잔량에 반영돼 OVR 이 매 경기 내려간다). U-18 우승 4,400→2,000 · 상위권 2,200→1,000 · 득점왕 1,200→600. 2부 AI 표시·경기 +2(`div2K`).
> 라이브 **`https://hojin8811-dev.github.io/Dot-soccer/?v=106&b=121`** — 커밋 `b30c1d9`(+`6463160` 연구소 헤더·미전수 표기) · Pages **built** · **라이브 md5 8/8 일치** · 라이브 `scripts/v106_check.py live` **63/63 PASS** · 캡처 `preview/v106/`(로컬 8장 · `LIVE-` 3장)
> ⑥ **비서 제보** — 후반 55~75분 경기당 1회 `#m-secrep` 배너 + `[전술 적용]`(실제 `M.setTouch` 변경·세이브 반영), 12초 자동 소멸, 배속 무방해. `M.secReportNow()`·`M.v106()` QA 훅.
> 기준 **v105 (`?v=105&b=120`) — 골 도파민 4종(골드 플래시·진동·3단 사운드·특화 팝업·배속 미니 초상화 컷인·폭죽 스킨) · 총 득점 2.0 → 2.4~2.7골/경기 · 루즈볼 양 팀 추격 수정 · 사탕 리포트 버그 4종** · 2026-12-07
> v105는 호진님 지시 **"골 도파민 4종 업그레이드 + 총 득점 2.4~2.7골/경기 상향 + 사탕 리포트 버그·UX 4종"** 과, 작업 중 들어온 실플레이 제보 **"볼이 애들이 없는곳으로 가면 적만가고 우리팀은 안감"** 을 함께 넣은 패치다.
> ① **골 도파민** — (a) 세리머니+동료 합류(득점자 슬라이딩·먼지/잔디 자국·`🙌 만세!` → 동료 3명이 2.6유닛까지 붙어 껴안고 `❤️`/`🙌` 말풍선) (b) 임팩트 3단(골드 플래시 0.10초 → 암전 → 팀 컬러 비네트 · 골망 진폭 ×1.30 + 스파크 9개 · `navigator.vibrate([40,30,90])` 지원 환경에서만) (c) 사운드 3단(슈팅 킥 → `SND.netThump` 낮은 텅+그물 노이즈 → `SND.cheer` + `SND.fanfare` 금관 4~5음) (d) 특화 팝업 `👑 역전골!!`(리드를 되찾은 골)·`🔥 극장골!!`(85분+)·`🎩 HAT-TRICK!!`(해트트릭 우선) — 황금 불꽃 비네트 링 + 문구 폭 자동 축소 (e) **배속 미니 초상화 컷인**(×1/×2/×3 모두 왼쪽 아래에서 0.8초, 시뮬 정지 없음) (f) `V105.skins`(gold·ember·lightning) 테마 구조로 폭죽 스킨 분리 — `qaGoalSkin('lightning')` 한 줄로 `shape='bolt'` 까지 바뀐다.
> ② **득점 상향** — `V105.xgK = 1.40`(슛 xG 자체를 올려 결과서 xG·전환율도 함께 상승) + `finK 1.06`, 세트피스(프리킥·코너·PK)도 같은 계수. **80경기 배치 2.43골/경기**(xG 2.77 · 0:0 10%) · 50경기 2.90 → 합산 **130경기 2.61골/경기**(목표 2.4~2.7 안).
> ③ **루즈볼 추격(실플레이 버그)** — `assignTargets` loose 분기에서 공격 팀만 `V50.atkChaseR(10)` 안일 때 쫓던 것을 **양 팀 최단거리 1명이 무조건 chase** 로. v82 앵커 스프링도 `p.kind === 'chase'` 를 압박 허용 반경(`pressAllow`)으로 봐서 추격자가 자기 자리로 되끌리지 않는다. `M.qaChase(x,y,150)` 로 빈 공간 5곳 검증(양 팀 chase·이동).
> ④ **사탕 리포트 4종** — B1 후반 골 시간 `halfMinOf()`(후반 50분 → 5분, 골·경고 공통) · B3/B7 정원 18/18 방출 시트 상단 **영입 대상 카드**(이름·OVR·이적료·보유→잔액) + 하단 `[나중에]` `.sf-foot` sticky(목록만 스크롤) · B6 마이팀 `[선수 방출]` → 목록 → **확인 모달** → 확정(선수 상세창에도 버튼) · B2/B4/B5 컨디션 문구 `condCostText()` 단일화(승 −5~8 · 무 −9~12 · 패 −13~16, 가이드의 −12~16/−8~−12 표기 정리) · 홈 퀵버튼 라벨 축약 + `flex-wrap` 으로 `...` 잘림 0 · `mktTileLabel()` 로 740×360 이적시장 타일 잘림 0.
> 라이브 **`https://hojin8811-dev.github.io/Dot-soccer/?v=105&b=120`** — 커밋 `e1f293f` · Pages **built** · **라이브 md5 7/7 일치**(index·css/style·js/game·js/match·js/data·sw·manifest) · 라이브 `scripts/v105_check.py live` **36/36 PASS** · 캡처 `preview/v105/`(4장 · 라이브 실기) · 실경기 통합: 관리자 스킵 90분 완주(2:1) 결과서 골 표기 `전반 25 · 전반 39 · 후반 11`(후반 45분 초과 0) · `__DS_ERRS 0`
> 이전 기준 — **v104 (`?v=104&b=119`) — 테스트 기간 세이브 정리(1회성): 구세대 세이브 중 1시즌 이상만 유지 · 시즌1 진행 중은 삭제 후 창단식 새 게임 · 삭제된 구단에 1회 안내** · 2026-12-07
> v104는 호진님 지시 **"지금 깃헙 들어가서 1시즌 이상은 내비두고 나머지 세이브파일 날려"** 를 그대로 구현한 **한 번만 도는 세이브 정리**다. 로그인·서버가 없는 정적 웹게임이라 세이브는 각 폰의 `localStorage`(`dot-soccer-v3-save` · 슬롯 2~5는 `dot-soccer-v3-slot-N`)에만 있으므로, '지우기'는 **부팅 때 세이브를 읽어 판정하고 기준 미달이면 그 자리에서 지우는 게이트**로 넣었다. ① **판정**: `saveFormat`(숫자)이 없는 세이브 = 이번 개편 전(구세대) → 한 번만 검사. **`Number(d.season) > 1` 또는 `d.seasonOver` 또는 `Number(d.round) >= 38`** 이면 유지하고 `d.saveFormat = 2` 를 찍어 **다시는 검사되지 않는다**(다음 패치부터는 아무도 안 지움). ② **삭제**: 그 밖(시즌1 진행 중·시작 직후)은 `localStorage.removeItem(slotKeyOf(ACTIVE_SLOT))` 후 `load()` 가 `null` 을 돌려 새 게임(창단식) 경로로 간다 — 지금 플레이 중인 슬롯만 검사하므로 슬롯 2~5의 다른 파일은 건드리지 않는다. ③ **새 세이브**: `save()` 가 `saveFormat` 이 없으면 2를 찍어 새 게임 세이브도 재검사 대상이 되지 않는다. ④ **1회 안내**: 삭제가 일어나면 `globalThis.__DS_WIPED = 1` → 로비 첫 진입(타이틀 [게임 시작] 뒤)에 `#modal` 시트 한 장 — *"테스트 기간 개편으로 처음부터 시작합니다 — 새로워진 창단식으로 구단을 다시 만들어 보세요!"* + **확인 버튼 1개**. 확인을 누르면 플래그를 지우고 창단식 3단계(구단명 → C급 감독 → 드래프트)가 그대로 이어진다.
> **[기준 경계 — 호진님 확인 필요]** 이 기준으로는 **시즌1을 38라운드 중 20라운드까지 뛴 세이브도 삭제 대상**이다(시즌1 · `seasonOver` 아님 · `round < 38`). 1시즌을 '끝낸' 구단만 살리는 기준이라, 중간까지 띄운 구단도 남기고 싶으면 `wipeKeep()` 한 줄(`Number(d.round) >= 38` → 예: `>= 19`)만 바꾸면 된다.
> 라이브 **`https://hojin8811-dev.github.io/Dot-soccer/?v=104&b=119`** — 커밋 `af68fed` · Pages **built**(2026-12-07T09:09Z, 직전 docs 커밋 `7b28255` 빌드는 실패 — 바로 다음 빌드에서 성공) · **라이브 md5 5/5 일치**(index·css/style·js/game·sw·manifest) · 라이브 실기 `scripts/v104_check.py live` **8/8**(v104 훅 로드 · 구세대 시즌1 3R 세이브 삭제 `['dot-soccer-v3-save']` → 안내 → 확인 → 창단식 `club` · 재부팅 재삭제 0 · 콘솔 오류 0) · 캡처 `browser/v104-live/v104-LIVE-notice-844x390.png` · `v104-LIVE-founding-844x390.png`
> 이전 기준 — **v103 (`?v=103&b=118`) — 밸런스 대수술: 컨디션 게이트 40→30(드링크 1,200 그대로) · 중계권 2부 120→180 / 1부 260→320 · 사기 승+5/무-1/패-7 · 경기 EXP 기본 105(1.5배) + 골35/도움25 + DF·GK 클린시트 40 · 결산 재정 내역 · xG 결정력 +6%** · 2026-12-07
> v103은 호진님 지시 **"드링크는 그대로" + "그렇게 하고 나서 다시 너가 유저의 눈과, 개발자의 눈으로 1시즌 밸런스 다시 체크해"** 를 반영한 밸런스 패치다. ① **컨디션 게이트 40→30** — `COND_GATE` 한 곳. 드링크 1,200/+20은 **손대지 않았고**, 컨디션 26~29에서도 무료 휴식(+4)만으로 문턱을 넘어 드링크를 사지 않고 버티는 선택이 생긴다. ② **중계권 보강** — `DIV_TV` 2부 120→180(+60) · 1부 260→320(+60, 2부와 비율 1.78 유지). `cash()` ×0.65를 거쳐 **실효 +39/리그경기(38R +1,482)**. TV는 홈·원정 모든 리그 경기에 지급된다(리포트의 '원정 TV' 해석과 다름 — 코드 확인). ③ **사기 하락** — 승 +6→+5 · 무 0→-1 · 패 -5→-7. 베테랑 플레잉 코치 완화는 패배에만 걸고 하한 -4. v102c는 코치가 있으면 패배도 -2라 30R 이후 100 고정이었다. ④ **경기 EXP** — `DS.matchExpGain` 기본 70→**105** · 평점 55→60 · 골 80→35 · 도움 45→25 · **무실점 시 DF·GK +40**(`awardMatchExp`·`reserveMatch`가 cleanSheet 전달). 2군도 같은 기본값·클린시트, 2군 포지션 보정 1.5/1.45→1.10/1.08. ⑤ **결산 모달 '재정 결산' 블록** — 시즌 종료 잔액(`seasonReview.moneyEnd`) · 마지막 라운드 순수익 · 현재 잔액(이벤트·후원 반영 시) · 새 시즌 지급 예정(상금+보드진+U-18). 결과서 주급 정산에 '정산 후 잔액'(`wage.balance`). ⑥ **xG 결정력 +6%** — `match.js` 골 추첨에만 `V103.finK = 1.06`, 표시 xG는 그대로.
> **[개발자 메모] EXP 1.5배는 시즌 말 OVR을 바꾸지 않는다** — 동일 시드 A/B에서 base(v102c)와 v103의 시즌 말 OVR·레벨이 18명 전원 동일. OVR 성장은 `DS.devTick`(DEV_STEP_MAX 0.40/경기 · 완숙 목표 나이 계획)이 지배하고 EXP는 목표 도달 속도만 앞당긴다(레벨 1회 4,700 EXP). 다음에 '성장 체감'을 더 키우려면 `expToNext`(4,700) 또는 devTick 목표를 손대야 한다.
> 라이브 **`https://hojin8811-dev.github.io/Dot-soccer/?v=103&b=118`** — 커밋 `aa283c4` · Pages **built** · **라이브 md5 7/7 일치**(index·css/style·js/game·js/data·js/match·sw·manifest) · `scripts/v103_check.py` 로컬 **21/21** · 라이브 **21/21**(게이트 30·드링크 1,200·중계권 실효 +39·EXP 공식·컨디션 38/26 킥오프 허용·사기 승 +5·결산 재정 블록·`__DS_ERRS 0`) · **라이브 1시즌 풀 시뮬레이션**(신규 2부 세이브 → 창단 스킵 → 관리자 스킵=실제 90분 엔진, 38R+FA컵 32강): 21승 9무 8패 · 2부 1위 72점 · 52:27 · 자금 7,200→10,479(최저 7,260 · 드링크 0회 · 무료 휴식 37회 · 컨디션 최저 27) · 사기 66→100(100 고정 10R, 패배 시 96~93) · `__DS_ERRS 0` · 캡처 `preview/v103/`(3장)
> 이전 기준 — **v102c (`?v=102&b=117`) — 모달·버튼 글씨 가독성 긴급 패치(방송 인터뷰·가이드 단계 카드 등 시트 28종 대비 4.5:1) · 오프닝 4컷은 구단 창단 뒤로** · 2026-12-07
> v102c는 호진님 제보 **"안보임"**(📺 방송 인터뷰 모달 캡처 — 흰 버튼 위 연회색 글씨) + 추가 지시 **"오프닝일러는 구단 창단후 뜨는걸로"** 를 함께 처리한 긴급 패치다. ① **흰 배경 + 밝은 글씨** 로 묻히던 부품을 전수 색칠: 랜덤 이벤트 선택지 `.ev-opt`(방송 인터뷰·규율 위반·합숙 등 8종 공통 · v96b에서 `.sheet` 변수를 크림으로 뒤집은 뒤 남은 흰 카드) · 초보자 가이드 단계 카드 `.gd-steps`(v101 보고의 "단계 제목이 안 보인다"와 같은 원인) → **다크 에메랄드(#17453a~#10332b) + 크림(#fdf8e3) 글씨 + 얇은 골드 테두리**, 선택지 이름 11→12px. ② **자동 대비 측정 하네스**(`scripts/v102c_check.py` — 글자만 투명으로 지운 배경 캡처 + `filter:brightness()` 보정)로 **시트 28종 · 글자 726개 · 4.5:1 미만 0** 까지 잔여 부품 정리(잠긴 버튼 `opacity .42`→`.82` · `.vet-badge` · `.band span` · `.age-badge.mat` · 모달 `--ink3` #93b3a4→#a9c4b4). ③ **오프닝 4컷 순서 변경**: 새 게임은 타이틀 → 창단식 3단계(구단명·유니폼 → 감독 택1 → 드래프트)를 먼저 마치고 **창단 완료 그 자리**(`fdDraftDone` · `fdSkip` → `opAfterFounding(900ms)`)에서 4컷이 이어진다. 창단 전(타이틀·로비)에는 뜨지 않고(`opFounded()` 게이트), 이미 구단이 있는 세이브는 예전처럼 타이틀 뒤 로비에서 한 번(`opMaybeAuto()`).
> 라이브 **`https://hojin8811-dev.github.io/Dot-soccer/?v=102&b=117`** — 커밋 `52d96d8`(+캡처·문서 커밋) · Pages **built** · **라이브 md5 5/5 일치**(index·css/style·js/game·sw·manifest) · 로컬 실기 `scripts/v102c_check.py`·`v102c_flow_check.py`: 창단식 3단계 실클릭 뒤 시트 28종·글자 726개 저대비 **0**(수정 전 42) · 오프닝 흐름 3케이스 PASS · 라이브 실기: 타이틀 뒤 창단 전 오프닝 없음 → 창단 완료 0.9초 뒤 **오프닝 1/4(op-1.webp 로드)** → [건너뛰기] → '환영합니다' 카드 · 라이브 가이드 시트·방송 인터뷰 4.5:1 미만 **0** · `__DS_ERRS 0` · 캡처 `preview/v102c/`
> 이전 기준 — **v102b (`?v=102&b=116`) — 창단식 광고 리롤(감독 · 선수 각 3회, 5초 광고) · 드래프트 카드 나이 표시 · 창단식 3단계(구단명 → C급 감독 택1 → 선수 드래프트) · 첫 브리핑 친근한 톤+클릭 이동 · 새 구단 컨디션 100 · U-18 2군 성장 ×1.2 · CF 포메이션 확장** · 2026-12-07
> v102b는 호진님 지시 **"검독 선수 리롤 광고"** 를 v102 창단식 2·3단계에 얹은 패치다 — ① **감독 리롤**: C급 감독 택1 화면 하단 `[📺 광고 보고 감독 리롤 3/3]` → 5초 광고를 끝까지 보면 **이미 본 후보를 뺀 새 C급 3명**(전술 성향 3종 우선, `secretary.mgrSeen` 12명까지 기억). ② **선수 리롤**: 드래프트에서 무료 재추첨을 쓸 수 없을 때(1장이라도 뒤집었거나 무료 1/1 소진) `[📺 광고 보고 선수 리롤 3/3]` → 새 5장(ST·CF·CM·CB·GK · OVR 밴드 그대로) + **뒤집힘 초기화**. ③ 광고는 하루 한도 없는 **시청 확인형**(`DS.IAP.adWatch` — 금화·컨디션 3회 카운터와 분리, 중단하면 리롤 없음). ④ 세이브 `secretary.mgrAd`·`draftAd`·`mgrSeen` 으로 새로고침해도 횟수·후보 유지. ⑤ **드래프트 카드 나이** — 호진님 제보 *"드랩에 나이가 안떠"*: 뒤집은 카드 앞면 메타 줄을 `ST 63 · 19세` 로, 완료 요약 미니 카드에도 나이. 덤으로 OVR 밴드 상한을 넘던 1점 초과(은 71 등)를 잡았다.
> 라이브 **`https://hojin8811-dev.github.io/Dot-soccer/?v=102&b=116`** — 커밋 `31ef939`(+`d8a7ecb` 광고 리롤) · Pages **built** · **라이브 md5 6/6 일치**(index·css·js/game·js/iap·sw·manifest) · `scripts/v102b_check.py` 로컬 **66/66** · `live` **16/16**(라이브 감독 리롤 → 새 3명 · 선수 리롤 → 새 5장 · 뒤집힘 초기화 · 카드 앞면 `ST 63 20세` · `__DS_ERRS 0`) · 캡처 `preview/v102b/`(4장 · `v102b-live-draft-age-844x390.png` = 라이브 실기)
> 이전 기준 — v102는 호진님 지시 **6건**을 묶은 패치다 — ① **창단식 C급 감독 택1**: 구단명·유니폼(1단계)을 마치면 C급(동) 감독 3명을 카드로 보여 주고 1명 취임(전술 성향·고유 포메이션이 서로 다른 3명, 세이브에 후보 고정). 취임하면 그 감독의 포메이션으로 첫 선발을 새로 짠다(첫 경기 전이라 사용자가 짠 선발이 없다). ② **창단 드래프트**: ST·CF·CM·CB·GK 카드 다섯 장을 직접 뒤집어 공개(0.5초 3D 플립 · 금 6%·은 44%·동 50%, 최소 1명 은급 이상 · OVR 밴드 금 69~76·은 63~70·동 58~64) · 무료 재추첨 1회(뒤집기 전) · 뽑힌 선수는 같은 포지션 그룹의 가장 약한 선수(벤치 우선)를 대신해 **18명 유지** · 카드에 보인 얼굴 그대로 입단(전역 고유 얼굴). ③ **시작 컨디션 버그**: 새 구단이 88로 시작해 한 번 회복하면 92·사용함으로 잠기던 것을 **100 · 무료 회복 미사용**으로. 첫 경기 전 92/사용함 세이브는 부팅 때 자동 보정(`startFix 102`), 경기를 치른 세이브는 그대로. ④ **구단 비서 안내**: 8단계 매뉴얼 톤 → **6단계 취임 축하 톤**으로 전면 재작성, 1단계의 다섯 항목과 각 단계의 이동 행을 탭하면 비서가 내려가며 **그 화면으로 이동**(스쿼드·컨디션·유소년·이적시장·S매치·킥오프) · 이동하면 브리핑은 본 것으로 기록(비서실 재열람 유지). ⑤ **U-18 2군 성장**: `DS.RESERVE_KIND_MULT` 0.50 → **1.20** — 같은 조건에서 2군 경험치가 1군의 1.2배(유소년 ×1.38까지 붙으면 10대는 2군이 가장 빠름). ⑥ **CF 포메이션 확장**: 기본 14종 중 투톱 7종을 **ST+CF**로 정규화(4-4-2·3-5-2·5-3-2·4-2-2-2·3-4-1-2·4-1-3-2·4-2-4, 4-3-3은 이미 CF) · 모델 4종(4-4-2D/W·3-5-2W·5-3-2D/W·4-2-2-2D·3-4-2-1W·4-2-4D·4-1-3-2D·3-4-1-2W)도 ST+CF · **4-4-1-1 섀도우(4-4-2S)** · **4-2-3-1 CF 섀도우(4-2-3-1C)** 신설 → CF 슬롯이 있는 포메이션 **28종** · 자동 배치가 CF를 제자리(적성 8+)에 세운다
> 라이브 **`https://hojin8811-dev.github.io/Dot-soccer/?v=102&b=114`** — 커밋 `974d00f`(+`6d141f3` 이름 중복 방지 · `2bf0c0c` 브리핑 문구) · Pages **built** · **라이브 md5 4/4 일치**(index·css·sw·manifest) · `scripts/v102_check.py` 로컬 **63/63** · `live` **14/14**(라이브 창단식 3단계 · 드래프트 5장 · 컨디션 100 · 이동 행 → 스쿼드 · CF 포메이션 · `__DS_ERRS 0`) · 캡처 `preview/v102/{844x390,740x360}/` + `live-{manager,squad}-844x390.png`
> 이전 기준 — **v101 (`?v=101&b=113`) — 두꺼운 앤틱 골드 UI 프레임(왼쪽 독 · 로비 히어로 · 메뉴 카드 4장 · 상단 칩 · 구단 정보 바 · 모달 시트 · 활성 탭·킥오프 강조)** · 2026-12-07
> v101은 호진님 지시서 **"두꺼운 금색 테두리 UI 프레임"** 만 넣은 **CSS 전용 패치**다. `js/data.js`·`js/game.js`·`js/match.js`는 단단이의 v100b(초상화 700종 연결 · 전역 얼굴 중복 방지 · PvP v2)를 **그대로** 두고 `css/style.css` 맨 끝에 v101 블록만 더했다 — ① **주요 프레임 2~2.5px 앤틱 골드 `#b88e36`**: 왼쪽 플로팅 독(`#tabbar`) · 로비 다음 경기 히어로(`.lb-hero`) · 오른쪽 메뉴 카드 4장(`.lb-tile`) · 상단 칩(`.tb-chip` — 금화·팬·가이드·비서·소리) · 하단 구단 정보 바(`.lm-toggle`) · 모든 모달 시트(`.sheet` / `#modal .sheet`) ② **강조**: 활성 탭(`.tabbar button.on`)과 ⚽ 킥오프(`.lb-kickbtn`)는 밝은 골드 `#f4c64b~#f5cf6b` 테두리 + 은은한 골드 글로우 ③ **약강 조절**: 카드 속 스탯 배지(`.lb-badges span`)·서브 버튼(`.lb-mini button`)·작은 칩(`.chip`, 색 의미 칩은 제외)은 1.5px 반투명 골드(`rgba(184,142,54,.65)`) — 작은 칩은 **inset 링**이라 크기가 변하지 않는다 ④ **둥근 모서리는 v100 그대로**(직각 금지). 히어로·타일은 border 대신 **안쪽 의사 요소(::before) 프레임**으로 둘러 칸 크기를 1px도 바꾸지 않았다 — 740×360 에서 부제·서브 버튼 말줄임이 v100b와 **완전히 동일**함을 계측으로 확인했다(문서 `scrollWidth == clientWidth`, 뷰포트 밖 요소 0, 콘솔 오류 0). 캡처 `preview/gold-frame/{844x390,740x360}/`
> 라이브 **`https://hojin8811-dev.github.io/Dot-soccer/?v=101&b=113`** — 커밋 `7bde2d3` · Pages **built** · **라이브 md5 4/4 일치**(index·css·sw·manifest) · 라이브 실기 844×390·740×360: 로비·마이팀·클럽·이적시장·S매치·모달 7화면 `__DS_ERRS 0` · 문서 가로 넘침 0 · 뷰포트 밖 요소 0 · 킥오프 → 경기 6분 진행 확인 · 캡처 `preview/gold-frame/`(로컬) · `live-*`(라이브)
> 이전 기준 — **v100b (`?v=100&b=112`) — 선수 초상화 700종 연결(p501~p700 · 필드 180 + GK 20) · 리그 전체 얼굴 중복 방지(우리 1·2군 + 유소년 + 이적시장 + 1·2부 39개 구단)** · 2026-12-07
> v100b는 호진님이 올려 둔 새 초상화 200장(커밋 `910fd0b`)을 코드에 연결하고, 리그 어디에서도 같은 얼굴이 겹치지 않게 한 패치다 — ① `PIC_MAX` 500 → **700**(`PIC_META` 1~700 자동 채움 · `GK_PORTRAITS` 80종 = 6·15·20 · 294~330 · 331~350 · **681~700** · `FIELD_PORTRAITS` 620종). p681~p700 20장은 골키퍼 장갑·패딩 유니폼을 눈으로 확인해 GK 풀에 넣었다. `assets/portraits/pools.json` 도 count 700 · GK 80 · 필드 620 으로 동기화 ② **`DS.assignGlobalUniquePics(list, used)` · `DS.freeFacePicks(pos, used, n)`** 신설 — 목록 안 + 이미 쓰는 모든 얼굴을 피해 배정 ③ **얼굴 장부 `S.faceBook`** — 1·2부 39개 구단마다 GK 1 + 필드 10을 시즌 예약하고 `buildAwaySquad` 가 그 번호를 그대로 쓴다(같은 구단 = 같은 얼굴 · 구단끼리·우리 팀과 겹침 0). 리그 밖 게스트(FA컵 첫 상대·대륙·CWC·타워·PvP)는 그 경기 스쿼드 안에서만 고유 ④ 유소년 인테이크 · 이적시장 매물(`freshMarketListings`) · 스카우트 후보 · 일반 영입/승격(`ensureUniquePic`)이 모두 전역 used 를 피해 배정 ⑤ 부팅·세이브 로드 `normalizeFaces()` — 장부 없는 옛 세이브의 **중복 얼굴만** 정리(겹치지 않는 얼굴은 유지) ⑥ PvP 코드 **v2**(초상화 10비트 · 상한 1023)로 700번까지 왕복 보존, 옛 v1(9비트) 코드도 계속 읽음
> 라이브 **`https://hojin8811-dev.github.io/Dot-soccer/?v=100&b=112`** — 커밋 `5e5c7de`(+`935912b` match.js 주석) · Pages **built** · **라이브 md5 10/10** · 라이브 초상화 **1,400장(p001~p700 전신+두상) HTTP 200 · 404 0** · `scripts/v100b_check.py live` **8/8**(런타임 700·80·620 · 라이브 얼굴 중복 0(458명) · GK/필드 위반 0 · `__DS_ERRS 0` · 킥오프) · 캡처 `preview/v100b/`
> 이전 기준 — **v100 (`?v=100&b=111`) — 시안 A BGM(로비·경기·빅매치 3테마 · 클라이맥스 레이어) · 왼쪽 플로팅 2.5D 독 · 2.5D 탭 아이콘 5종 · 2.5D 구단 엠블럼 9종 · 유소년 성장 완화 · 대표팀 차출 순환 · 빅클럽 오퍼 현실화** · 2026-12-07
> v100은 호진님 지시서(브리프) **7건**을 통합 적용한 패치다 — ① **시안 A BGM 엔진 정식 탑재**(`tmp/bgm-preview/engine.js`에서 귀로 검증한 그래프를 `js/bgm.js`로 이식 — 사이드체인 펌핑(pumpA 0.58 · pumpB 0.45)·LFO 비브라토(리드 5.3Hz/11센트·브라스 5.6/7·스트링 5.4/6·패드 0.21 코러스)·브라스/스트링 앙상블·스타디움 클랩·심벌 크래시·탐 필인·팀파니·리스너·폰 스피커 보정 EQ(로우셸프 −3.5@95 · HP62 · −2.6@210 · +4~6@1.1k · +3.2@2.6k)·컴프→리미터(20:1) 3테마: 로비 F장조 100BPM 12마디(A2·G6·B3·T1) · 일반 경기 A단조 132BPM 16마디(도입2·빌드2·벌스4·후렴4·클라이맥스4) · 빅매치 D단조 136BPM 16마디 오케스트라 앤섬), ② **빅매치 테마 연동**(FA컵 결승·대륙 결승·클럽 월드컵 결승·리그 최종전·숙적 더비·올스타전·고별전 → `'bigmatch'`, 나머지 `'match'` — 판정은 `bigMatchInfo()`가 cfg.v100 {big,why} 로 실어 보내고 근거 라벨까지 남긴다), ③ **클라이맥스 레이어**(후반 80분 이후 또는 74분 이후 1점차 접전이면 `BGM.setIntensity('climax')` — 16분 하이햇·클랩·브라스 옥타브 겹침. `step()` 안에서 16프레임마다 봐서 qaStep·qaSim 하네스에서도 같은 규칙), ④ **왼쪽 플로팅 2.5D 독**(`nav-mockups/option1_25d_icons.png` 시안 — 화면 왼쪽에 뜨는 둥근 반투명 글래스 독 · 2.5D 이미지 탭 아이콘 5종(`assets/ui/tab-*.webp` 128px, 3.5~5.3KB)·선택 탭 골드 링+글로우 · 메인 여백 84px — 844×390·740×360 겹침 0), ⑤ **2.5D 구단 엠블럼 9종**(`assets/emblems/em-*.webp` 128px, 2.4~5.1KB — `DS.Art.drawEmblem`이 이미지 로드 완료분을 둥근 타일로 그리고 유니폼 색(trim) 외곽 테두리+글로우, 로드 전엔 기존 벡터 방패 폴백, 로드 완료 시 열려 있는 캔버스 전부 재도색), ⑥ **유소년 EXP 배율 2.2 → 1.38**(한 시즌 Lv.9 폭주 → Lv.2~3, 도감·안내 문구는 DS.YOUTH_EXP_MULT 하나를 읽어 항상 실제 값), ⑦ **대표팀 차출 순환**(시즌당 1인 1회 + 포지션 그룹(FW→MF→DF→GK) 순환 선발 `natAce()` — 사양해도 같은 시즌 재차출 없음), ⑧ **빅클럽 오퍼 이적료 현실화**(시장가 ×2.2 → ×1.05~1.14, 백원 반올림이 +15%를 넘지 않게 상·하한 클램프 — 선수·시즌 고정 난수라 새로고침해도 값 불변)
> 브리프 7건 중 데드락·전술바 잘림·이적 밀당·사기 표시 4건은 **v99에서 이미 적용**되어 그대로 유지되며, v100 검수(`scripts/v100_check.py` **60/60**)에서 회귀로 함께 확인했다.
> 라이브 **`https://hojin8811-dev.github.io/Dot-soccer/?v=100&b=111`** — 커밋 `05834ff` · Pages **built** · **라이브 md5 10/10 일치**(index·sw·manifest·css·js 6종) · 라이브 실기 `scripts/v100_check.py live` **16/16**(`__DS_ERRS 0` · 엠블럼 9종 로드 · 킥오프 진입 · 90분 완주 · 클라이맥스 자동 78분 · 공 멈춤 안전장치 0) · 캡처 `preview/v100/`
> 이전 기준 — **v99 (`?v=99&b=110`) — 공 멈춤 자동 탈출 · 전술 발동 시 사이드바 잘림 · 이적시장·감독 밀당 협상 · 사기 수치 표시 · 유소년 레전드 인플레 · 슈팅 xG맵 좌표** · 2026-12-06
> v99는 호진님 지시서 **4건** + 라이브 실플레이 제보 **2건** = **6건**을 한 번에 넣은 패치다 — ① **공 보유자 데드락 안전장치**(오픈 플레이에서 공·보유자가 2.6초 이상 같은 자리에 머물면 골키퍼 클리어 → 전진 패스 → 전진 드리블 → 3번째엔 걷어내기로 탈출, 하프타임·일시정지·세리머니·컷인·PK 대기에서는 발동 안 함, `M.v99().stuck`으로 발동 횟수·로그 계측), ② **'전술 발동' 칩이 떠도 우측 [지시]·[선수 교체]가 밀리지 않음**(844×390 실측: 수정 전 보라 칩 1장에 사이드바 10px·2장 31px·4장 53px 넘쳐 선수 교체가 화면 밖으로 — 칩 한 줄 고정 + '+N', 미션 카드 설명 한 줄 접기, 손패 카드가 남는 높이 흡수 → 넘침 0 · 지시 301~331 · 선수 교체 333~363 고정), ③ **이적시장·감독실 영입 밀당 협상**(등급·OVR에 따라 1~2회 역제안 +10~20% · 비전 고민·타 구단 제안 사유 · 재제안 → '도장 찍고 영입 확정' 3단계, 연타해도 1회만 차감, 자금 부족 시 모자란 금액 안내, 기존 세이브 그대로), ④ **팀 분위기 카드에 실제 사기 수치**(`사기 66` · `결정력 ×1.005 (사기 66 기준)` — 마이팀·클럽>구단 공통, 경기·이벤트로 사기가 바뀌면 갱신), ⑤ **유소년 레전드 인플레이션 수정**(보너스를 추첨 등급 구간 상한 안에서만 — 은 ≤84·금 ≤88·원더키드 ≤92, 400회 인테이크에서 레전드 34.5~100% → 4.5~5%), ⑥ **슈팅 xG맵 좌표**(미니맵이 v97 피치 확장을 못 따라가 120으로 자르던 것을 154·실제 박스(18.9×K)·6야드·센터서클·골문으로 — 6경기 71슛 중 **원정 슛 28개 중 27개가 골라인 한 줄에 겹쳐 찍히던** 표시 버그)
> 라이브 **`https://hojin8811-dev.github.io/Dot-soccer/?v=99&b=110`** — 커밋 `902461d` · Pages **built**(index.html `v=99&b=110` 14곳 · sw.js `dot-soccer-v99`) · 라이브 실기: 타이틀 v99 · `M.v99`/`M.geom`/`DS.game.qa.mood` 훅 로드 · `__DS_ERRS 0` · 90분 완주(3:0 · 13슛 · 데드락 0) · 라이브 사이드바 844×390 실측 `지시 301~331 · 선수 교체 333~363 · 넘침 0` · 라이브 사기 카드 `사기 66 · 결정력 ×1.000` · 캡처 `browser/v99-LIVE-*.png`(라이브) · `browser/v99-FINAL-*.png`(로컬 검수)
> 이전 기준 — **v98 (`?v=98&b=109`) — 반칙 사유·프리킥 거리 분기·세부 스탯 5종·컨디션 차등·선발 보존·전술 유지·포지션별 평점·은퇴 모아보기·경제 긴축·보상형 광고 2종** · 2026-12-06
> v98은 호진님이 요청·승인한 **11건**을 한 번에 넣은 패치다 — ① 반칙을 경기당 6~12회로 올리고 무슨 반칙인지(백태클·유니폼 잡기·핸드볼…)를 상황 배너·말풍선·중계·경고/퇴장 카드에 함께 표시, ② 프리킥을 거리로 셋으로 나눔(≤36월드 직접 감아차기 / 36~70 박스 크로스 / >70 짧은 재개), ③ 세부 스탯 `pas`·`drb`·`cro`·`phy`·`fin`을 패스·돌파·크로스·경합·마무리에 1:1 연결, ④ 승/무/패 컨디션 소모 차등(승 -5~8 · 무 -9~12 · 패 -13~16), ⑤ 방출·은퇴는 **빈 슬롯만** 채우고 포메이션 변경은 **선발 11명 유지**(자동 배치는 버튼으로만), ⑥ 커스텀 전술 지시(터치 4항목·슬라이더 3개)가 킥오프·하프타임에 초기화되지 않음, ⑦ **포지션별 평점**(GK 선방·클린시트 / DF 태클·차단·블록·클린시트 / MF 패스·키패스·탈취)으로 GK·DF·MF도 7~8점대와 MOM, ⑧ **은퇴 대상 모아보기 + 원클릭/일괄 은퇴**(11명 가드), ⑨ **경제 긴축**(주요 수입 ×0.65) + **은퇴·고별전 금화 지급 삭제**, ⑩⑪ **하루 3회 보상형 광고**(금화 1,500 / 컨디션 +20, 5초 테스트 광고·중단 미지급·자정 초기화)
> 라이브 **`https://hojin8811-dev.github.io/Dot-soccer/?v=98&b=109`** — 커밋 `ed49990` · Pages **built** · 라이브 md5 7/7 일치 · 라이브 실기 `scripts/v98_check.py live` **13/13**(md5 7/7 · v98 훅 · 90분 완주 · 반칙 계측 6+3 · `__DS_ERRS 0`) · 캡처 `preview/v98/`
> 이전 기준 — **v97c (`?v=97&b=108`) — 경기 결과 모달 다크 대비 전수 · 종료 휘슬 보류(홈·원정) · '골 안 들어갔는데 GOAL 표시' 전수 수정** · 2026-12-06
> v97c는 **새 컨텐츠 없이** 호진님 제보 3건만 고친 다듬기 패치다 — ① 경기 결과 모달의 `🎙 수석코치 한 줄`·`📋 약점/분석` 카드가 다크 카드(#102f28) 위에서 크림 카드용 어두운 초록/회색 글자(1.07~2.7:1)로 묻히던 문제 → 결과서 부품(`.cr1-*` · `.cr-head/.cr-k/.cr-v/.cr-fix/.cr-note` · 주급 정산 · 선수 평점 · 성장 태그 · xG맵 탭 · 2군 리그 줄 · 폼 칩)과 나머지 모달(포메이션 상성 도감·전술 덱·선수 상세)을 다크 팔레트로 재도색, ② `v97_check end`의 `home — 공격 지속 중 휘슬 보류` 실패 → 검사 좌표가 홈의 **자기 진영**(y=100)이었고 QA 훅이 상한 타이머를 되돌리던 이중 호출 버그를 함께 수정, ③ *"게임중간에 골 들어가지 않았는데 골 표시뜸"* → 골 판정(`isGoal`)이 **온타깃·비(非)골대강타** 슛에만 성립하도록 묶고(추첨 순서는 v97 그대로 — 골대 밖 골 0 · 24경기 1.33골로 밸런스 유지), 85분+ 발사 카드를 `⏱ 극장 슛!`으로 바꾸고, 하프타임·새 경기로 새던 GOAL 예약 카드/전광판 잔상을 소거
> 라이브 **`https://hojin8811-dev.github.io/Dot-soccer/?v=97&b=108`** — 커밋 `97f772f`(기능 `be425cb`) · Pages **built** · 라이브 md5 7/7 일치 · 라이브 실기 `scripts/v97c_check.py live` **12/12**(버전 · v97c 훅 · 골대 밖 슛 GOAL 0 · 90분 완주 · `__DS_ERRS 0`) · 캡처 `preview/v97c/`
> 이전 기준 — **v97b (`?v=97&b=107`) — 실플레이 불편점 3건 폴리싱(공 소유자 이름표 · 하프타임 추천서 다크 · `지시` 줄)** · 2026-12-06
> v97b는 **새 컨텐츠 없이** 호진님이 844×390 실플레이에서 짚은 3가지만 고친 다듬기 패치다 — ① 드리블 중인 선수의 공이 이름표 정중앙을 가려 `조찬영`이 `ㅈ[⚽]영`처럼 읽히지 않던 문제 → 이름표 그리기를 **공을 다 그린 뒤로 미루고**, 공이 이름표 쪽으로 그려졌으면 그 아래로 비켜(공 아래 끝 + 1.2×uiK) 그림, ② `수석코치 하프타임 교체 추천서`만 옛 밝은 크림(#fbf9f2)이라 경기 중 눈부시던 문제 → `#m-overlay`에 모달과 같은 다크 에메랄드 변수를 다시 선언하고 하드코딩 크림 부품(추천 행 태그·적성 배지·경고·팀 토크·교체 목록·첫 경기 코치마크) 개별 보정, ③ 우측 `지시` 줄이 `슛 100% · 균형 · 보통 · 기...`로 잘리던 문제 → 한 줄(137px 필요/113px 자리)을 **두 줄**(위 8px 효과 숫자 · 아래 9.5px 4항목)로 접고 구분자 공백 제거
> 라이브 **`https://hojin8811-dev.github.io/Dot-soccer/?v=97&b=107`** — 커밋 `e54f4e1` · Pages **built** · 라이브 md5 7/7 일치 · 라이브 실기 `scripts/v97b_check.py live` 10/10 + `live plate` 30/30 + `live strip` 44/44(이름표∩공 0 · 지시 줄 말줄임 0 · 하프타임 휘도 0.02 · `__DS_ERRS 0`) · 캡처 `preview/v97b/`
> 이전 기준 — **v97 (`?v=97&b=106`) — 경기장 비율 1.54:1 확장(월드 100 × 154) · 다크 글자 묻힘 전수 수정** · 2026-12-06
> v97은 **새 컨텐츠 없이** 호진님 실기 지적 2건만 고친 패치다 — ① 경기장이 넓기만 하고 짧아 무조건 반코트처럼 보임 → `WORLD_H` 120 → **154**(105m × 68m = 1.54:1) + 120월드 기준으로 박혀 있던 y 상한 27곳·판단 거리·설비·대형을 `PITCH_K(1.283)`로 정합, ② 다크 테마에서 글자가 배경에 묻힘(마이팀 변형 활성 카드 · 비서실 모달 버튼/라벨) → CSS 전수 교정. v96d의 오픈 찬스·자기 진영 백패스 금지·극장골 합산, v96c 로비, v96b 다크 모달, v96 원형 토큰·중계 연출은 그대로
> 라이브 **`https://hojin8811-dev.github.io/Dot-soccer/?v=97&b=106`** — 커밋 `1b325e9` · Pages **built** · 라이브 md5 7/7 일치 · 라이브 실기 `scripts/v97_check.py live` **13/13 PASS**(v97Pitch 1.54 · 전체 뷰 4모서리 수용 · 90분 완주 · `__DS_ERRS 0`) · 캡처 `preview/v97/v97-live-match-844x390.png` · `v97-live-lobby-844x390.png`
> v96d 라이브 (참고) — 커밋 `588d611` · Pages **built** · 라이브 md5 7/7 일치 · `scripts/v96d_check.py live` 14/14 · 캡처 `preview/v96d/`
> 이전 기준 — **v96c (`?v=96&b=104`)** 로비 킥오프·컨디션 회복 반반 · 첫 킥오프도 내 포메이션 그대로 · 경기 상단 바 한 줄
> 이전 기준 — **v96b (`?v=96&b=103`)** 모달 다크 에메랄드 통일 · 닫기 버튼 44px 터치 · 모달 가독성(4.5:1) · 시즌 중복 지급 방지
> 이전 기준 — **v96 (`?v=96&b=102`)** 원형 토큰 그대로 'TV 중계' 연출: 방향 마커 · 공중볼 고도 그래픽 · 패스 궤적 줄기 · 리시브 타겟 링 · 킥 반달 아크 · 중계 카메라 11.5% 광각
> 이전 기준 — **v95b (`?v=95&b=101`)** 몸·팔·다리 제거(원형 토큰 복귀) · v95의 타격감·골 세리머니 유지 — **v96은 이 원형 토큰 렌더를 그대로 두고 연출만 얹었다**
> 라이브 **`https://hojin8811-dev.github.io/Dot-soccer/?v=96&b=105`** — 커밋 `588d611`(feat `6fc4c9e` + 문서 `467e1ed` + 정리 `588d611`) · Pages **built** · **라이브 md5 7/7 일치** · 라이브 실기 `scripts/v96d_check.py live` **14/14 PASS**(v96d 훅 · V96D 기본값 · 라이브 한 경기 자기 진영 백패스 0 · 90분 완주 · `__DS_ERRS 0`) · 캡처 `preview/v96d/v96d-live-lobby-844x390.png`
> v96c 라이브 (참고) — 커밋 `3fc7b0d` · 캡처 `preview/v96c/v96c-live-lobby-844x390.png` · `v96c-live-kickoff-844x390.png` · `v96c-live-topbar-740x360.png`
> v96 라이브 (참고) — 커밋 `a5a39de` · 캡처 `preview/v96/v96-live-match-844x390.png`
> v95 라이브 (참고) — 커밋 `67cb2b4`(코드·캡처) · Pages **built** · 캡처 `preview/v95/v95-live-*.png`
> 이전 기준 — **v94c (`?v=94&b=99`)** 다크 에메랄드 테마 통일 · 100% 한국어 · 토스트 상단 · 로비 한 장(접이식 구단 정보)
> 이전 기준 — **v94 (`?v=94&b=97`)** 테스트용 관리자 전용 구단 상점 · 인앱결제(IAP) 구조: 노출 제어(IAP_PUBLIC) · 스페셜 비서 10명 단품 1,900원 · 세이브 슬롯 2~5 · 감독 편의 패스 · 구단주 응원 팩 · 광고 제거 패스
> 이전 기준 — **v93 (`?v=93&b=96`)** 페널티킥(PK) 직접 차기(PK 무대 · 드래그/탭 슛 · 10초 · 승부차기)
> 이전 기준 — **v92 (`?v=92&b=95`)** 오프닝 4컷(자신만만한 취임 회견 · 무전술 파국 · 이제 당신이 감독 · 목표는 우승)
> 이전 기준 — **v91 (`?v=91&b=94`)** 창단식 위자드(구단명·유니폼·엠블럼) · 골 도파민 연출(아케이드 GOAL!!·폭죽·2단 쉐이크)
> 이전 기준 — **v90 (`?v=90&b=93`)** 기상캐스터 비서: 전신 브리핑(시안 A)·경기 후/특별 이벤트 보고(시안 B)·세이브 안전장치 5건
> 이전 기준 — **v89 (`?v=89&b=92`)** 구단 비서: 첫 브리핑 · 경기 후 보고 · 특별 이벤트 보고 · 시즌 경제 미세 조정(순흑자 36,068 → 26,068)
> 이전 기준 — **v88 (`?v=88&b=91`)** 전체 밸런스 패치: 전력 산정 대칭(P0) · 컨디션·30대 노화·AI 성장(P1) · 주급·상금·시상식·유소년(P2)
> 이전 기준 — **v87 (`?v=87&b=90`)** 은퇴 제시 33세(연차 무관) · 이적시장 개장 기간(1~4R · 19~22R, 그 외 마감) · 컨디션 경기당 순감소 -8~-12
> 이전 기준 — **v86 (`?v=86&b=89`)** 팀컬러별 골킥: 티키타카·점유·빌드업 팀은 짧은 골킥, 나머지 팀은 하프라인까지 포물선 롱 골킥
> 이전 기준 — **v85 (`?v=85&b=88`)** 탭 재배치: 공식전(경기·일정·순위·시즌 기록) · S매치(챌린지 매치·유저 대전) · 마이팀(전술 카드 덱) · 클럽(구단·유소년·유산·기록) · 이적시장
> 이전 기준 — **v84 (`?v=84&b=87`)** 골대 크기(+41%폭 · +62%높이 · 그물 5.4월드) · 골인(공이 그물 안까지) · 그물망 출렁임 · 단독 찬스 백패스 차단/노골 감소 · 올라운더 · 유망주 0원 방출 · 나이별 이적료 · 터치라인 지시 유지
> 이전 기준 — **v83 (`?v=83&b=86`)** 포켓리그 스토리 스타일 공 연출(낮은 포물선·흰 잔상·톡톡 드리블·작은 공 무늬) · 결과서 진단 · 낮은 가로 레이아웃
> 이전 기준 — **v82 (`?v=82&b=85`)** 진짜 축구 AI: 경기 템포 3단계 · 포지션 앵커링 · 순환 패스/반대 전환 · 원투/풀백 오버래핑 · 세컨볼/슈팅 블록 · 코너/프리킥 박스 대형
> 이전 기준 — **v81 (`?v=81&b=84`)** 진짜 축구 같은 수비 블록(공-골문 사이로 복귀 · 복귀 스프린트 · 3줄 압축) · 페널티 아크 제거
> 이전 기준 — **v80 (`?v=80&b=83`)** S매치 S4 전술 시험전 · 4번째 챌린지 구단(불꽃 아카데미) · 베테랑 3대 시스템(플레잉 코치·노련미 각성·고별전/전직 3종) · 클럽 3서브탭 2열 재구성
> 이전 기준 — **v79 (`?v=79&b=82`)** FA컵 시즌 통합 일정 · 대표팀 활약 리포트 · 관리자 모드/경기 스킵
> 이전 기준 — **v78 (`?v=78&b=81`)** 프로 서사: 선수 기복(폼) · 유소년/국대/빅클럽 일러스트 · 명예의 전당 올스타 11
> 이전 기준 — **v77 (`?v=77&b=80`)** 타이틀 화면 오른쪽 위 검은망고 공식 추천 배지
> 이전 기준 — **v76 (`?v=76&b=79`)** 코믹 타이틀 접속 화면(그림 속 '게임 시작' 리본을 그대로 누른다)
> 이전 기준 — **v75 (`?v=75&b=78`)** 수비수는 골키퍼 앞에서 막는다(박스 수비 전후 질서 핫픽스)
> 이전 기준 — **v74 (`?v=74&b=77`)** 포메이션 상성 · 전술 궁합으로 OVR 5 차이 극복
> 이전 기준 — **v73 (`?v=73&b=76`)** 포켓리그 톡-롤 드리블 · 예리한 크로스/패스 궤적
> 이전 기준 — **v72 (`?v=72&b=75`)** 공 크기(−28%) · 발끝 톡톡 드리블 · 전술 화살표/말풍선 시야 · 경기 BGM 복구
> 이전 기준 — **v71 (`?v=71&b=74`)** 공·선수 움직임 정밀 개선(터치&롤 · 관성 · 박스 움직임) · 기술명·말풍선 정리
> 이전 기준 — **v69 (`?v=69&b=72`)** 퇴장 10v11 현실화 · 프리미어리그 강팀급 포메이션·전술 움직임
> 이전 기준 — **v68 (`?v=68&b=71`)** 에메랄드 나이트 스타디움 로비(844×390 벤토 대시보드)
> 이전 기준 — **v67 (`?v=67&b=70`)** 수비라인 하프라인 제한 · 스페이싱 재보정
> 이전 기준 — **v66 (`?v=66&b=69`)** 크로스 존(사각지대) 슛 금지 · 미니맵 제거 · 경기장 확대
> 이전 기준 — **v65 (`?v=65&b=68`)** 공격 루트 다양화 · 전환 패스 · 스페이싱
> 이전 기준 — **v64 (`?v=64&b=67`)** 순수 OVR 주급 계산 · 매 리그 라운드 실제 정산
> 이전 기준 — **v63b (`?v=63&b=66`)** 사선(아이소메트릭) 경기장 세로 확장 · 공 추적 카메라 · 우측 하단 전체 미니맵
> 이전 기준 — **v63 (`?v=63&b=65`)** 사선(아이소메트릭) 경기장 · 공 추적 카메라 · 시점 전환 토글
> 이전 기준 — **v61 (`?v=61&b=63`)** 선수 전용 패시브 24종 확장(골키퍼 전용 6종) + 공중볼 고도 연출
> 이전 기준 — **v60 (`?v=60&b=62`)** 감독 전술 3축(능력치 동등화 · 포메이션 세분화 42종) + 100시즌 장기 순환(클럽 월드컵 · 특수 룰 시즌 · 영구 결번 · 3년 계약)
> 이전 기준 — **v59 (`?v=59&b=61`)** 1군 포지션 변경 비용 등급별 차등(동 2,500 · 은 4,000 · 금 6,000 · 레전드 9,000)
> 이전 기준 — **v58 (`?v=58&b=60`)** 골키퍼 전용 6대 세부 능력치 · 필드 선수 GK 능력 제거 · 1군 포지션 변경 필드 전용
> 이전 기준 — **v57 (`?v=57&b=59`)** 롤 진화 상승 스탯·비용 표기 · 쉬운 움직임 설명 · 진화 보너스 영구 유지
> 이전 기준 — **v56 (`?v=56&b=58`)** 경기 중 관중 함성 노이즈 제거 · 경기/로비 BGM 강화 · 유소년 졸업 선택
> 이전 기준 — **v55 (`?v=55&b=57`)** 이적시장 '선수 방출 · 내놓기' 목록 1군 선발 · 벤치 · 후보 뱃지
> 이전 기준 — **v53 (`?v=53&b=55`)** 클럽하우스 시설 정리 · 클럽 3탭 · 등급별 완숙 곡선 · 자리 적성 페널티
> 이전 기준 — **v52 (`?v=52&b=54`)** 1.42배 중계뷰 · 선수 원 축소(0.62) · 넓은 대형
> 이전 기준 — **v51 (`?v=51&b=53`)** 1군 포지션 변경(5,000원) · 전술 팁 점수 차 문구 · 시설 건설 확인
> 이전 기준 — **v50 (`?v=50&b=52`)** 공 움직임(물리·드리블·쿠션트래핑·스핀) 대수술 · 텔레포트 0
> 이전 기준 — **v49 (`?v=49&b=51`)** 진짜 축구 경기 연출 4종(세컨드볼·스위퍼 키퍼·원투 패스·88분 극장골) · 코너킥 대형 수정
> 이전 기준 — **v48 (`?v=48&b=50`)** 치고 들어가서 슛(슈팅 거리 재설계) · 인플레이 크로스 → 헤더/발리/아크로바틱
> 이전 기준 — **v47 (`?v=47&b=49`)** 초보 감독 도감(? 가이드) · 실전 전술 팁 · 홈 4단계 가이드
> 이전 기준 — **v46 (`?v=46&b=48`)** U-18 유망주 자동 2군 출전 · 아카데미 리그 순위 보상
> 이전 기준 — **v45 (`?v=45&b=47`)** 전술 카드 18종 체감 대폭 강화 · 터치라인 지시 강화
> 이전 기준 — **v43 (`?v=43&b=45`)** 경제·경기력·경험치 전수조사 & 밸런스 패치
> 이전 기준 — **v42 (`?v=42&b=44`)** RPG 장기 성장 5대 시스템 · 클럽하우스 확장(Lv.10 · 연구소 · 스폰서 · 멘토링 · 오디션)
> 이전 기준 — **v41 (`?v=41&b=43`)** FA컵 · 시즌 시상식/명예의 전당 · 보드진 목표/라커룸 이벤트 · S매치 테마 챌린지
> 이전 기준 — **v40 (`?v=40&b=42`)** 하프타임 팀 토크 · 수석코치 한 줄 · 빠른 역습 · 전술 카드 프리셋
> 이전 기준 — **v39c (`?v=39&b=41`)** 표시 전력 = 경기 전력 · 좌우 균형 · 백패스 억제 · 오프사이드 과다
> 이전 기능 기준 — **v39b (`?v=39&b=40`)** 유소년 6~7시즌 성장 페이스
> v62 변경은 **2-31절**, v61 변경은 **2-30절**, v60 변경은 **2-29절**, v59 변경은 **2-28절**, v58 변경은 **2-27절**, v57 변경은 **2-26절**, v56 변경은 **2-25절**, v55 변경은 **2-24절**, v54 변경은 **2-23절**, v53 변경은 **2-22절**, v52 변경은 **2-21절**, v51 변경은 **2-20절**, v50 변경은 **2-19절**, v49 변경은 **2-18절**, v48 변경은 **2-17절**, v47 변경은 **2-16절**, v46 변경은 **2-15절**, v45 변경은 **2-14절**, v44 변경은 **2-13절**, v43 변경은 **2-12절**, v42 변경은 2-11절, v41은 2-10절, v40은 2-9절, v39c는 2-8절, v39b는 2-7절, v39 변경 10건은 2-6절
> **v85 변경은 2-54절** — 공식전은 매치데이·대회 정보만(덱·PvP·챌린지·구단유산 카드 제거, `.lm-head` 문구 정정) · 전술 카드 덱 → 마이팀 aside(`deckCardHTML`) · 챌린지 매치·유저 대전 → S매치 `챌린지 · 유저 대전` 묶음(`challengeCardHTML`) · 구단 유산/리그 생태계/세계 클럽 월드컵/특수 룰 시즌 → 클럽 `유산 · 기록`(서브탭 이름 변경) · `scripts/v85_check.py` 68/68 · v84 회귀 33/33 · `?v=85&b=88`
> **v84 변경은 2-53절** — 골대 폭 10.76→15.2월드(+41%)·높이 계수 0.46(+62%)·그물 깊이 5.4 · 슛 조준/골포스트/카메라가 골문 기하(V84) 하나를 봄 · 득점 시 공이 그물 안쪽 4.5월드까지 들어가 잔디로 낙하(ball.kind=net, 컷인 0.42→0.92초·골문 카메라) · 그물 메쉬 매 프레임 변형(netDispAt, 진폭 2.3월드) · 단독 찬스 백패스 후보 차단(600프레임 0회·차단 12회) · 박스/단독 온타깃 보정(상한 0.93·boxXgK 0.90) · 유망주 방출 0원·승격 시즌 이적 불가 · 나이별 이적료(18세 1.82 → 26세 1.10 → 34세+ 0.34, 편차 ±6%) · 올라운더 5포지션 적성 8~9(초기 2명·시장 11%·유소년 10%) · 터치라인 지시 S.touch 유지 · 844×390 홈 다음 경기 카드 겹침 0 · `?v=84&b=87`
> **v83 변경은 2-52절** — 공 연출(고도 배율 0.62 · 점선 링/세로 점선/▼ 마커 제거 · 흰 슛 잔상(슛 전용) · 첫 터치 호흡 0.264→0.114초 · 작은 공 패널 무늬) · 844×390 `선수 교체` 잘림(354→334px · 780×360 308px · 스크롤 0) · 모멘텀 눈금 라벨 겹침 0(캔버스 실측 + 인라인 top) · 결과서 진단 오판(xG 우세 4:0을 '팽팽'으로) · `?v=83&b=86`
> **v82 변경은 2-51절** — 템포 3단계(빌드업 0.90/전개 1.17/파이널 1.46 · 판단 19.4→28.9/1000f · 스프린트 38→79% · 패스 페이스 +13%) · 포지션 앵커링(추적 목표가 앵커 반경 밖 21.2%→2.1%) · 순환 패스·반대 전환(전환 27회/경기) · 원투 8회·오버래핑 5회/경기 · 슈팅 블록 2회·세컨볼 공방 4회/경기 · 코너/프리킥 박스 대형(공격 6·수비 9~10·벽 3) · 62v62 1.83골 · `?v=82&b=85`
> **v81 변경은 2-50절** — 페널티 아크 제거(반쪽 원 0) · 수비 라인 복귀(공이 깊이 28일 때 라인 24.0→13.8유닛·골문 앞 수비 0→4명) · 박스 앞 각도 차단 발동 boxD+8→+18(거리 램프) · 복귀 스프린트(되돌아가는 프레임 스프린트 66.7%→88.8%·속도 12.8→13.6) · 수비 시 3줄 압축(DF→MF 16.8→14.4 · MF→FW 19.9→15.5) · 62v62 1.21→1.43골 · `?v=81&b=84`
> **v80 변경은 2-49절** — S4 전술 시험전(카운터 FC · 승리 이용권 환급) · 불꽃 아카데미(3-4-2-1 · 18명 · 전력 77) · 플레잉 코치(슬럼프 방어 +3~4 · 유망주 EXP +15~25% · 사기 안정) · 노련미 각성(피지컬 ↓ / 패스·시야·자리선정 유지·↑ · 후반 조커) · 고별전 + 전직 3종(코치/스카우터/아카데미) · 클럽·S매치 2열 stretch 레이아웃(빈 공간 0) · `?v=80&b=83`
> **v79 변경은 2-48절** — FA컵 자동 편입·통합 일정 · 국대 활약 리포트/능력치 성장 · 관리자 5터치/경기 스킵 · 포메이션 42종 전수(겹침 0·문구 일치) · 적성 8 정합 · 2열 그리드 빈 공간 0 · `?v=79&b=82`
> **v78 변경은 2-47절** — 선수 폼 6상태(`DS.FORM_STATES`) · 경기 판정 `p.formK` 0.93~1.09(패스 오차 ÷k · 슛 acc +(k−1)×0.30 · xG ×k · 태클 ×k) · 결과서 폼 드라마 · 유소년/국대/빅클럽 일러스트 모달(`assets/story/` 4종) · 명예의 전당 올스타 11(친선 경기) · `?v=78&b=81`
> **v72 변경은 2-41절** — 공 반지름 2.15 → **1.6(화면 8.6px)** · 발 앞 5.0 → **2.5/1.8 · 옆 0.95 · 우회 0.55**(실측 중앙 2.87월드·7.1px) · 전술 화살표 `alpha 0.46 · 1.25/cam.z`(출발 발끝 앞) · 말풍선 머리 위 11uk·배경 0.74 · **경기 BGM `stepMatch` 복구**(notes 3→152 · peak 0.579)
> **v77 변경은 2-46절** — 타이틀 오른쪽 위 검은망고 공식 추천 배지(200×52 badge.svg) · 흰 박스를 invert+screen 으로 걷어낸 반투명 판 · 그림 좌표(titleLayout)로 844×390 30~34px·리본 비겹침 · 배지 탭은 새 창(게임 시작 아님) · `?v=77&b=80`
> **v76 변경은 2-45절** — 코믹 타이틀 접속 화면(1600×739 WebP 217KB · 2.16:1 재구성) · 그림 속 리본 자리에 투명 버튼(정렬 오차 0.0px) · 0.5초 페이드 → v68 로비 + 로비 BGM · 세이브 보존 · `?notitle=1`/`__DS_SKIP_TITLE()`
> **v75 변경은 2-44절** — 박스 수비 라인 CB 9.8~11.0 · 그 외 DF 11.5~12.5(v71 4.8/7.4) · GK 전진 기본 4.6·최대 8.2(6/12.4) · 인플레이 안전장치(GK 정상 위치+공이 앞 → DF 목표 ≥ GK+2.0) · separate() 뒤 물리 보정 1.2 · 박스 A/B 목표뒤 11.4%→0% · 12경기 누적 0.010% · 62v62 1.79골
> **v74 변경은 2-43절** — 포메이션 상성 14가족 × 6규칙(측면 과부하·3백 뒷공간·두 줄 블록·5백 역습·중앙 점유·측면 봉쇄) · 전술 궁합(fit 25% 미만 = 보너스 0) · 상성 1점 ≈ OVR 5.4 · 로비 배지/상성 도감/스카우팅 블록 · 경기 중 한 줄 안내
> **v71 변경은 2-40절** — 공 터치&롤(스프링 제거) · 공 크기·명암 · 높이 그림자 · 첫 터치 흐름 · 선수 관성(가속·턴)과 조깅/스프린트 · 문전 쇄도·골문 앞 각도 차단·GK 각도 줄이기 · 말풍선 잘림 0 · 기술명 전수 정리
> **v70 변경은 2-39절** — 중계뷰 줌 **1.42 → 2.60배**(찬스 2.80 · 골 2.90) · 공 중심 **2축(좌우+상하)lerp 트래킹** + 마름모 클램프 · 토큰 0.49 → **0.30**(화면 지름 18.8px) · 정적 레이어 **2.8배 해상도** · 이름표·세트피스 라벨 배율 유지
> **v69 변경은 2-38절** — 퇴장 10v11 현실화(수적 열세 컴팩트·체력·패스 옵션 / 수적 우위 프리맨) · 포메이션 인 포제션 대형(2-3-5 · 더블 볼란치+10번 포켓 · 3-5-2 윙백 폭+투톱 채널 · 4-4-2 투톱 짝) · 전술별 움직임(티키타카 삼각·역습 5초 스프린트·측면 2대1) · 볼-사이드 슬라이딩
> **v68 변경은 2-37절** — 로비 대개조(히어로 + 2×2 벤토 · 좌측 레일 64px · 헤더 [? 가이드] 배지 · `assets/lobby/` 배경 5장)
> **v67 변경은 2-36절** — 수비라인 하프라인 제한(일반 45 · 공격 46 · 총공세 50 · 블록 47/50) · SEP_K 2.08 + 공 소유자 쌍 1.30 · 공 주변 뭉침 완화
> **v66 변경은 2-35절** — 크로스 존(사각지대) 발 슛 금지 → 컷백·크로스·안쪽 컷인 · 미니맵 제거 · 캔버스 641×334 · 토큰 0.49
> **v65 변경은 2-34절** — 네 가지 공격 루트(측면 돌파·뒷공간 스루·아크 중거리·박스 2:1) · 반대편 전환 패스·고립 보정 · SEP_K 1.62 스페이싱
> **v86 변경은 2-55절** — 팀컬러별 골킥(`goalKickProfile`: 티키타카 +3 · 점유 +2 · 짧은패스/롱볼억제 +1 · 직선롱볼 −3 …) · **주력 75% + 반대 25% 혼합**(`v86DecideWay`) · 롱 골킥(하프라인 낙하 58±7월드 · 속도 52 · 체공 1.0초 · 정점 z 10 · 공중은 지상 차단 면제 · 리시버 없는 루즈볼 경합) · 골킥 대형(CM/AM/FW 하프라인 대기 + 상대 1명 경합) · 갇힌 빌드업 팀의 탈출 롱킥 · `scripts/v86_check.py` · `?v=86&b=89`
> **v96c 변경은 2-69절** — 로비 `.lb-cta-row`(킥오프 1fr · 회복 1fr · gap 6~7px)로 **킥오프·회복 반반**(회복 카드가 불투명 다크라 일러스트 위 대비 4.5:1 이상 · 아래 회복 줄 제거로 세로 24px 회수) · `kickoffPositions()` 가 자기 진영으로 **clamp → 압축**(최전방=킥오프 라인 · 가장 깊은 아웃필드는 제자리 · baseY 순서 상관 1.0) → 3-3-1-3W 등 8종 첫 킥오프 대형 유지 · `.m-top` 버튼 `white-space: nowrap` + `flex: 0 0 auto`(740×360·관리자·빠른 진행까지 한 줄) · `M.qaShape()` QA 훅 · `scripts/v96c_check.py` **248/248** · `preview/v96c/` · `?v=96&b=104`
> **v96b 변경은 2-68절** — 모달 다크 에메랄드 통일(`#modal .sheet` 변수 재정의 `--card #102f28` · 하드코딩 크림 부품 40여 종 보정 · 버튼 UA 검정 글자 차단 · 인라인 색 칩 brightness 유지) · 닫기 버튼 26→**34px**·`::after inset -6px`(터치 **46px**) · `#modal .tiny` **10.5px** · 본문 대비 **4.5:1**(13종 모달 × 844×390/740×360 · 큰 밝은 블록 0) · **newSeason 이중 호출 핫픽스**(`S.seasonOver` 가드 + 1500ms 잠금 + 핸들러 가드 — 시즌 2→3·금화 28,700→30,500 중복 재현 차단) · '골드'→'금화' · `scripts/v96b_check.py` 294/294(tone 205) · `?v=96&b=104`
> **v94c 변경은 2-64절** — 다크 에메랄드 테마 통일(마이팀 우측·클럽 3서브탭·이적시장 매물·S매치 전적/베테랑/테마, 흰 배경 카드 0 · 포메이션 칩 대비 9.08:1) · 영문 잔재 → 한국어(1ST/2ND HALF KICK-OFF → 전반/후반 킥오프 · MOMENTUM → 모멘텀 · SPECIAL MATCH·TRANSFER·REST · CONDITION·FORM·THEME CHALLENGE·CLUB CHRONICLE·HALL OF FAME·PLAYER DETAIL·결과서 band) · 토스트 상단 중앙(58px · 경기 중 46px · pointer-events none) · 로비 `.lobby-more` 접이식 '구단 정보'(칩 → 자동 펼침+이동) · `scripts/v94c_check.py` · `?v=94&b=99`
> **v94 변경은 2-62절** — **테스트용 관리자 상점**(`js/iap.js` 신규 · `IAP_PUBLIC=false` · 관리자 모드에서만 노출) · 상품표(비서 10명 1,900 · 슬롯 2~5 1,900 · 감독 편의 3,900 · 구단주 팩 1,900(1회) · 광고 제거 3,900) · 결제 브리지(AndroidBilling · TWA DigitalGoods · 테스트 결제/복원) · 권한은 세이브와 분리(`dot-soccer-iap-v1`) · 편의(빠른 진행·프리셋 3칸) · 광고 훅(리그 3경기·5초) · 세이브 슬롯 활성 포인터 · `scripts/v94_check.py` · `?v=94&b=97`
> **v92 변경은 2-60절** — **오프닝 4컷**(`assets/opening/op-1~4.webp` 1600×900 ×4 = 765KB · `sw.js` 캐시) · 타이틀 '게임 시작' → 0.62초 뒤 `opMaybeAuto()` → 4장 → 로비(마지막 [시작하기]·[건너뛰기]) · 좌상단 `꼬마일레븐 · 오프닝`/우상단 `n / 4`/하단 CHAPTER 띠 + 제목 + 두 줄 카피 + 4점 + `[건너뛰기][이전][다음]` · `localStorage['dot-soccer-opening-v1']` 1회 기억 + `[? 가이드]` 시트 `[▶ 오프닝 다시 보기]`(`data-act="opening"`) · 실명·실제 협회 이름 0(전부 가상 '협회·전임 감독·낙하산') · 가로 전용이라 9:16 → **16:9**(844×390 cover · `object-position:center 18%`) · `scripts/v92_check.py` 35/35 · `?v=92&b=95`
> **v93 변경은 2-61절** — **PK 직접 차기**(우리 팀 PK 찬스 → 피치 위 무대: 골대 정면·키퍼·공 · 공에서 골문 쪽으로 **드래그**로 방향·높이·파워(끈 길이) · **점선 예보 궤적 + 파워 게이지** · 골대 안 **탭** 보조 입력 · **10초 카운트다운 + [자동 슛]** · 자동(관전) 모드면 종전 자동) · **판정**(조준 오차(파워·키커 발) → 골문 안/밖·골대 · 키퍼 읽기(`gkPk`)·다이빙 커버리지 → 골/선방 · xG 는 같은 모델의 기대값) · 슛은 **엔진의 진짜 슛**으로 이어져 v91 GOAL!! 연출·스코어·득점자·xG·슈팅로그·결과서까지 그대로 · **승부차기**(FA컵·대륙·클럽 월드컵 무승부) 우리 키커 5명 직접 + 상대 자동 → `tie.pk`·결과서 `PK n-m` 일치 · `scripts/v93_check.py` 100/100 · `?v=93&b=96`
> **v91 변경은 2-59절** — **창단식 위자드**(새 게임 부트 → 비서 한하늘 "감독님, 먼저 우리 구단 이름과 유니폼부터 정하고 시작할까요?" · `#m-sec` 무드 `f` 600px 패널 · 구단명 입력 + 추천 4칩 · 유니폼/반바지 10색 · 엠블럼 8종 · MY CLUB 카드 실시간 미리보기 · [창단 완료] → `S.club` 즉시 반영·저장 → 같은 무대에서 첫 브리핑 1단계 / [나중에] 기본 구단 · `S.secretary.found`(경기 치렀거나 이름·유니폼·엠블럼을 바꾼 세이브는 건너뜀)) · **골 도파민 연출**(2단 카메라 쉐이크 `kickCam(7.6,0.20,rot)` + 0.10초 뒤 잔진동 · 0.05초 화이트 → 0.15초 암전 → 팀컬러 비네트 · 0.075초 임팩트 정지 · 슬로모션 k 0.24 · 중앙 `GOAL!!` 아케이드 팝업(광선·사선판·색수차·스코어·득점자) · 화면 폭죽 158발 + 피치 컨페티 · 실점은 `실점` 회색빨강으로 구분 · 웹툰 카드는 팝업 0.88초 뒤 · ×2/×3은 `goalTempo`(1.0×배속)+컷인 생략으로 실제 1초대) · `scripts/v91_check.py` 103/103 · `?v=91&b=94`
> **v89 변경은 2-58절** — **구단 비서**(`DS.SECRETARIES` 11명: 기본 한하늘 + 스페셜 10 · `S.secretary{id,unlocked,tut,brief,hide}` · 잠금/관리자 전체 해금) · **첫 시작 브리핑**(감독님 호칭 5단계 말풍선 카드 · 건너뛰기/이전/다음 · 완료 저장 · 비서실 다시 보기 · 옛 세이브 접힘) · **경기 후 보고**(결과서 닫고 홈 복귀 0.6초 뒤 카드 + 30px 배너 + 상단 [비서] 칩 배지 · 라운드당 1회 · [확인] 뒤 라커룸 이벤트로 연결) · **특별 이벤트 보고**(`secNotices`: 이벤트·편지·컨디션·이적시장·은퇴·유소년·보드) · **경제**(보드 7,000→4,800 · U-18 8,000/4,000/2,000→4,400/2,200/1,200 · 1부 상금 22,000→12,400 · 2부 8,800→4,700 = 같은 성적 −10,000 → 시즌 26,068) · `scripts/v89_check.py` 90/90 · `?v=89&b=92`
> **v88 변경은 2-57절** — **전력 산정 대칭**(`buildMatchCfg`: `awayPower = squadPower(awayPlayers, awayFormation)` · 표시도 `effPowOf = strength + 8` = 실측 8.13) · **컨디션**(드링크 600→1,200 · 휴식 +7→+4 · 게이트 25→40 · 폼 하한 0.84→0.78) · **30대 노화**(30~34 스피드/파워 각 -1 고정 · 35+ 각 -2) · **AI 성장**(`lgGrowBoost`: 격차 3당 +1 최대 +6 · 상위 8팀 최대 +5) · **경제**(주급 OVR 70+ ×1.5 · 1부 상금 35,000→22,000 · 시상식 14,900→6,050 · 유소년 코칭 420→900) · **유소년 잠재 79~92 유지 + 시작 OVR 55~62** · 1부 81점 1위 → 70점 4위 · 시즌 증감 +94,422 → +36,068 · `scripts/v88_check.py` · `?v=88&b=91`
> **v87 변경은 2-56절** — 은퇴 제시 **33세 이상 연차 무관**(`retireCandidates`: `(p.age||0) >= 33` · 30~32세 5시즌 프랜차이즈는 유지) · **이적시장 개장 기간**(`MKT_WINDOWS` 여름 1~4R · 겨울 19~22R, `5~18R`·`23~38R` 마감 · 창 단위 매물 `t.window = 시즌_여름/시즌_겨울` · `marketRoundTick` 개장 중에만 매각 · 마감 배지·잠금 UI) · **컨디션 밸런스**(경기 소모 -12~16 + 메디컬룸 +4 = 순 -8~-12) · `scripts/v87_check.py` 74/74 · `?v=87&b=90`
> **v64 변경은 2-33절** — 순수 OVR 주급(`DS.wageOf`) · 매 리그 라운드 정산 · 결과서 주급 카드 · 마이팀 주급 배지
> **v63b 변경은 2-32b절** — 사선 세로 눌림 0.56 → 0.80 · 경기 화면 세로 슬림 · 배경 누출 0px 센티넬 검증
> **v63 변경은 2-32절** — 사선 경기장 · 미니맵 · 시점 전환
> **v62 긴급 수정(2026-12-02) — 모바일 viewport meta 복구는 2-31b절** (`?v=62&b=64` 당시)
> 버전별 상세 이력은 `README.md`(맨 위가 최신 v66), 화면 캡처는 `preview/v66/` · `preview/v65/` · `preview/v62/` · `preview/v61/` · `preview/v60/`(v59 검증 하네스 산출) · `preview/v58/` · `preview/v57/` · `preview/v56/` · `preview/v55/` · `preview/v54/` · `preview/v53/` · `preview/v52/` · `preview/v51/` · `preview/v50/` · `preview/v49/` · `preview/v48/` · `preview/v47/` · `preview/v46/` · `preview/v45/` · `preview/v43/` · `preview/v42/`에 있습니다.


---

## 2-83. v108 — 글로벌 다국어 7종 · 16개국 시작 리그 프리셋 (`?v=108&b=123`, 2026-12-07)

- **언어 7종**: ko(기본) · en · ja · zh-TW · vi · es · pt. `DS.I18N.setLang()`, `?lang=`, 타이틀·상단바 🌐.
- **번역 자산**: `js/i18n.js`(엔진) · `js/i18n-dict.js`(패턴) · `js/i18n/mt-*.js`(수집 문장 1,613 자동 번역) · `js/i18n/mtx-*`·`patx-*`(검수 보충) · `js/i18n/<lang>.js`(핵심 수작업) · `js/i18n/names.js`(감독 78·비서 11 이름 로마자, 한국 리그 39개 구단 영문명).
- **국가 16개**: `js/v108.js` `DS.Country`. `DS.Country.use(code)` 가 `DS.TEAMS`(39팀)·`DS.NAMES`(성/이름)를 갈아 끼우고, `defaultState()`·`load()` 가 부팅 때 적용한다. 창단식은 `country → club → mgr → draft` 4단계(`fdFlowStep`).
- **기존 API 영향 없음**: `DS.TEAMS` 를 읽는 기존 코드는 그대로 동작한다(국가별로 배열만 교체). `teamDiv`·`buildAwaySquad` 등도 그대로.
- **검수**: `python3 scripts/v108_check.py` (로컬) / `python3 scripts/v108_check.py live`.

## 2-82. v106 — 선수 개인 체력 · 기본 스폰서 제거 · 전술 연구소 개인 전수 · 특훈 코스 · 33세+ 노쇠 · 비서 제보 (`?v=106&b=121`, 2026-12-07)

| 구분 | 내용 |
| --- | --- |
| 기본 스폰서 | `js/data.js` `SPONSORS = []` · `js/game.js` 부팅 보정(`S.sponsor = null`) · `finishMatch` spBonus 삭제 · 클럽 기본 스폰서 카드/승격 결산 스폰서 배율 줄 삭제 · `act='sponsor'` 안내만 |
| 전술 연구소 | `RESEARCH` 재료 −25~35% · `DS.researchIsPersonal(kind === 'passive')` · `researchTargetSheet(k)` → `doResearchPass(id, k)` (키 `pass_x` → 패시브 `x`) · `passOwnedOf/passKnownBy/passOwnedCount` · `passModalBody` 는 `passKnownBy` 로 판정 |
| 특훈 코스 | `DS.TRAIN_COURSES` 5종 · `trainSel.course` · `renderClub` 의 `.tcourse` · `doTrain` 코스 gain + 특성 · `keeper` 는 GK 전용 |
| 개인 체력 | `condOf/setCond/teamCond/syncTeamCond/condClass/condPipHTML/tiredPlayers/tiredCount` · `renderAll` 시작에서 `syncTeamCond` · `finishMatch` 개인 정산(`condOut.played/rested/benchRecover/tired`) · `makeHomePlayers` `45+cond×0.55` · `conditionModalHTML` 지친 선수 명부 · `moodHTML` → 팀 체력 카드 |
| 사기 전환 | `teamForm` (라커룸 이벤트 ±N · 우승/숙적전/승격식) · `applyEventFx` `fx.morale → teamForm` · `fx.cond → teamCond` · 상점 파티 → 전원 체력 +12 · `js/data.js` 라커룸 스피커 `{ startCond: 4 }` |
| 노쇠 | `DS.AGING_START 33` · `DS.declineSoft`(f* 소수 잔량) · `DS.agingTick` · `awardMatchExp` 33세+ 분기 · `matureState` 33세+ '노쇠기' · 선수 상세 노쇠 안내 |
| 경제 | `ACADEMY_REWARDS` 2,000/1,000 · `ACADEMY_TOP_BONUS` 600 · `div2K()` +2 (`effPowOf` · `buildAwaySquad` · `xgAgainst`) |
| 비서 제보 | `js/match.js` `v106sec` · `v106SecTick` · `M.applySecReport` · `M.dismissSecReport` · `M.secReportNow` · `M.v106` · `js/game.js` `#m-secrep` · `data-act=secrep/secrepclose` · CSS `.m-secrep` |
| 검수 | `scripts/v106_check.py` 로컬·라이브 · `qa.v106()/setCond/teamCond/trainCourse/researchPick/researchSheet/grantItems/aging/div2` |
| 캡처 | `preview/v106/` — 로비 · 마이팀(체력바) · 클럽 구단(팀 체력/지친 선수) · 특훈 코스 · 전술 연구소 · 전수 대상 시트 · 경기 중 비서 제보 |

## 2-81. v105 — 골 도파민 4종 · 총 득점 2.4~2.7골 상향 · 루즈볼 양 팀 추격 · 사탕 리포트 버그 4종 (`?v=105&b=120`, 2026-12-07)

호진님 지시 — *"골 도파민 4종 업그레이드 + 총 득점 2.4~2.7골/경기로 시원하게 상향 + 사탕 리포트 버그·UX 4종"*, 작업 중 실플레이 제보 — *"볼이 애들이 없는곳으로 가면 적만가고 우리팀은 안감"*.

| 구분 | 내용 |
| --- | --- |
| **골 도파민 ① 세리머니** | `goal()` 이 세리머니 종류(`cel.style` slide/jump)를 뽑고, 득점자가 터치라인 방향으로 미끄러지는 동안 `fxDust`·`fxDivot` 로 잔디 자국과 먼지를 남긴다. 동료 3명은 오프셋 **4.4 → 2.6유닛**으로 더 붙어 껴안고, 도착 순간 `❤️`/`🙌` 말풍선(`bubble`)을 띄운다. |
| **② 임팩트 3단** | `goalImpactFx` — 2단 쉐이크 + **골드 플래시 0.10초(특화 0.14초)** → 암전 → 팀 컬러 비네트, `netHit` 진폭 ×1.30·스파크 9개, `navigator.vibrate([40,30,90])`(지원 환경에서만, try/catch). |
| **③ 사운드 3단** | `SND.netThump()`(낮은 150→48Hz + 그물 노이즈) · `SND.fanfare(vol, big)`(톱니파 2겹 + 로우패스 · C-E-G-C(-E) 4~5음) — 슈팅 킥(발사) → 그물 임팩트(골라인) → 함성+팡파레(득점) 순서. |
| **④ 특화 팝업 · 배속 미니 컷인** | `v105GoalKind()` = 해트트릭 > 역전골(리드 되찾기) > 극장골(85분+). `V105_KIND` 가 문구·색·비네트를 갖고, 특화 골은 황금 불꽃 링 26줄을 비네트에 그린다. 긴 문구는 `measureText` 로 폭을 줄여 화면 밖으로 나가지 않는다. `goalMini` + `drawGoalMiniCut()` — **왼쪽 아래에서 0.8초** 스윽 들어오는 초상화 카드(가운데 팝업·오른쪽 전술 카드와 겹치지 않는 자리). |
| **⑤ 폭죽 스킨 구조** | `V105.skins = { gold, ember, lightning }` — `cols·shape(spark/dot/bolt)·edge·popA/B`. `goalFireworks`·`drawGoalFire` 가 테마만 읽으므로 `V105.skin` 한 줄로 상점 스킨이 된다. QA `DS.Match.qaGoalSkin(key)`. |
| **득점 상향** | `V105.xgK 1.40` — `shoot()` 마지막(골 추첨 직전)에 `xg *= V105.xgK`, 세트피스(`setpieceShot`·헤더 `xg`)도 같은 계수. `finK 1.06`. **80경기 2.43골/경기**(xG 2.77 · 0:0 10%) · 50경기 2.90 → 합산 130경기 **2.61골/경기**. |
| **루즈볼 추격** | `assignTargets` loose 분기: `lchase = (p.side !== play.atkSide) \|\| dist < 10` → **양 팀 최단거리 필드 플레이어 무조건 chase**. v82 앵커 스프링/계측이 `p.kind === 'chase'` 도 압박 허용 반경을 쓰게 해 추격자가 되끌리지 않는다. |
| **B1** | `halfMinOf(x)` / `halfLabelOf(x)` — 결과서 골·경고, 비서 골 줄이 모두 이 함수를 쓴다(후반 50분 → 후반 5분). |
| **B3·B7** | `squadFullTarget()` + `squadFullTargetHTML()` — 시트 상단에 영입/승격 대상(이름·포지션·OVR·나이·이적료·보유→잔액·부족 경고). `[나중에]` 는 `.sf-foot` sticky(844×390 실측 top 325 · bottom 357). 목록만 스크롤. |
| **B6** | `openReleaseList()` / `openReleaseAsk()` — 마이팀 aside `[선수 방출]`, 선수 상세창 `선수 방출 · N 회수`. 확인 모달에서 회수·잔액·선발 여부·유소년 출신·경고를 보여 주고 `[방출 확정]` 을 눌러야 `releaseFor()` 가 실행된다. |
| **B2·B4·B5** | `COND_COST = {W:[5,8],D:[9,12],L:[13,16]}` + `condCostText()` — 가이드 3곳·툴팁·클럽 컨디션 시트가 모두 이 문구를 읽는다(데이터 `medical` 설명도 −5~16 차등으로 정정). 로비 퀵버튼 라벨 축약(`순위표·스카우팅·전술 덱·🎉 라커룸·📨 편지·💚 휴식·📺 회복 +20`) + `.lb-mini { flex-wrap: wrap }`, 타일은 `mktTileLabel()` 짧은 표기 + 780px 이하 폰트 미세 축소. |
| **QA 훅** | `DS.Match.qaV105()`(impact·vib·special·mini·pop·fires) · `qaV105Goal(side, kind)`(특화 골 강제) · `qaGoalSkin(key)` · `qaV105Fin({xgK, finK})` · `qaChase(x,y,frames)`(루즈볼 추격) · `DS.game.qa.halfMin/condCostText/squadSheet/releaseList/releaseAsk` |
| **검증** | `scripts/v105_check.py` 로컬·라이브 각 **36/36 PASS**(위 표 항목 전부 + 844×390/740×360 잘림 0 + 콘솔 오류 0). 실경기 통합: 관리자 스킵 90분 완주 → 결과서 후반 골 `후반 11분` 표기 · 후반 45분 초과 0. 캡처 `preview/v105/`(특화 팝업+미니 컷인 · 정원 방출 시트 · 성인 방출 확인 · 740 로비). |

---

## 2-79. v102c — 모달·버튼 글씨 가독성 긴급 패치 · 오프닝 4컷은 창단 뒤로 (`?v=102&b=117`, 2026-12-07)

호진님 제보 — *"안보임"*(📺 방송 인터뷰 모달 캡처) + 추가 지시 — *"그리고 오프닝일러는 구단 창단후 뜨는걸로"*.

| 구분 | 내용 |
| --- | --- |
| **① 이벤트 선택지** | `#modal .sheet .ev-opt` — 흰 배경(#fff) + `var(--ink)` 크림 글씨(v96b에서 `.sheet` 변수를 밝게 뒤집은 뒤 남은 양피지 시절 부품) → **다크 에메랄드 그라데이션(#17453a→#10332b) + 1px 골드 테두리(rgba(240,193,90,.42)) + 크림(#fdf8e3) 이름 12px / 골드(#f2c766) 효과 9.5px**. 방송 인터뷰·규율 위반·합숙·관중석 보수·슬럼프·부활 등 **이벤트 8종 공통**. `.ev-desc`·`.event-card` 도 같은 팔레트. |
| **② 가이드 단계 카드** | `#modal .sheet.gd-sheet .gd-steps` — 흰 판(#fff) + 크림 제목 → 반투명 흰 판 + 골드 테두리, 제목 크림 · 설명 `#b6cfbf` · 리드 문장 `#dceccf` + 강조 골드. v101 보고의 "가이드 단계 제목이 거의 안 보인다"가 같은 원인이었다. |
| **③ 잔여 부품** | 자동 측정에서 남은 것들 — 잠긴/비활성 버튼(`.btn[disabled]`·`.btn.locked`) `opacity .42` → **.82 + #cfe0cb**(스킬트리 '🔒 선행' 1.7:1 → 5:1대) · `.vet-badge`/`.vet-badge.on`(다크 배경 위 #6d5108 → 골드 #ffd98a·#ffe6a8) · `.band span`(#93b3a4 + opacity .8 → #b6cfbf) · `.age-badge.mat` 필터 1.95 · 모달 `--ink3` **#93b3a4 → #a9c4b4**(작은 설명·라벨 일괄). |
| **④ 오프닝 순서** | `opMaybeAuto()` 에 **`opFounded()` 게이트** 추가 — 창단 전(새 게임)에는 타이틀 뒤에도 4컷이 뜨지 않는다. 새 게임은 창단식 3단계를 마친 자리에서 `opAfterFounding(900)` 이 4컷을 얹는다 — `fdDraftDone()`(드래프트 완료 → "환영합니다" 카드가 한 박자 보인 뒤) · `fdSkip()`(창단식 건너뛰고 기본 구단으로 시작). 4컷을 닫으면 보던 창단 완료 카드로 돌아오고 `[비서 브리핑 듣기 ›]` 로 이어진다. 이미 구단이 있는 세이브는 종전대로 타이틀 → 로비에서 한 번. `?noopening=1`·`dot-soccer-opening-v1` 기억은 그대로. |
| **⑤ QA 훅** | `DS.game.v102c` — `event(k)`(라커룸 이벤트 시트 바로 열기 · 기본 'media') · `events()`(이벤트 8종 목록) · `opening()`({seen, open, i, founded, allowed}). |
| **검증** | `scripts/v102c_check.py` — 창단식 3단계를 실제 클릭으로 통과한 뒤 **시트 28종**을 열어 모든 글자 요소의 `color` vs 배경 픽셀 대비를 WCAG 식으로 계산(글자만 투명으로 지운 배경 캡처 + `filter: brightness()` 보정). **글자 726개 · 4.5:1 미만 0**(수정 전 42개 · 방송 인터뷰·가이드 1.09~1.4:1). `scripts/v102c_flow_check.py` — ① 새 세이브: 타이틀에서 오프닝 없음 → 창단 3단계 → 드래프트 완료 0.9초 뒤 4컷(1/4~4/4 · 마지막 [시작하기]) → 창단 완료 카드 → 비서 브리핑 1/6 ② 구단 있는 세이브+미시청: 타이틀 뒤 로비에서 4컷 ③ 본 세이브: 다시 뜨지 않음 — 3케이스 PASS · `__DS_ERRS 0`. |
| **캡처** | `preview/v102c/` — `v102c-event-interview-844x390.png`(방송 인터뷰 · 수정 후) · `v102c-guide-sheet-844x390.png`(가이드 단계 카드) · `v102c-opening-after-founding-844x390.png`(창단 직후 오프닝 1/4) · 라이브 실기 1장. 256색 압축. |

---

## 2-78. v102b — 창단식 광고 리롤(감독 · 선수 각 3회) · 드래프트 카드 나이 (`?v=102&b=116`, 2026-12-07)

호진님 지시 — *"검독 선수 리롤 광고"*(v102 창단식 확인 뒤). 광고를 보면 **감독 후보**와 **드래프트 카드**를 다시 뽑는다.

| 구분 | 내용 |
| --- | --- |
| **① 감독 리롤** | 2단계(감독 택1) 하단에 `[📺 광고 보고 감독 리롤 3/3]`(`data-act="fdmgrad"`). 5초 광고를 끝까지 보면 `fdMgrReroll()` 이 **아직 안 본 동급 감독**만 모아 새 3명을 세운다 — 전술 성향이 겹치지 않게 먼저 뽑고, 모자라면 성향 중복을 허용. 이미 본 후보는 `secretary.mgrSeen` 에 쌓아 4묶음(12명)까지 기억하고, 13명 동급 풀을 다 보면 화면에 없는 감독으로 채워 **항상 3명**을 유지한다. 카운터 `secretary.mgrAd`. |
| **② 선수 리롤** | 3단계(드래프트). 무료 재추첨을 쓸 수 없는 상태 — **1장이라도 뒤집었거나**(`n > 0`) 무료 `1/1` 소진 — 에 `[📺 광고 보고 선수 리롤 3/3]`(`data-act="fddad"`)가 나타난다. 광고 뒤 `fdDraftRoll()` 로 **새 5장** + 뒤집힘 초기화. 첫 장을 뒤집는 순간 버튼을 DOM에 끼워 넣어(`fdDraftFlip`) 뒤집기 애니메이션을 끊지 않고, 옆의 무료 재추첨 버튼은 잠근다. 무료 재추첨이 아직 남아 있으면 광고 버튼은 숨는다(먼저 공짜). 카운터 `secretary.draftAd`. |
| **③ 광고 훅** | `ds.IAP.adWatch(title, sub, ico, cb)` 신설(`js/iap.js`) — v98 보상형 광고와 **같은 5초 카드**(`#m-iap-rw`)를 쓰되 금화·컨디션 일일 3회 카운터를 건드리지 않는다. 태그 `AD · 광고 시청`, 버튼 `[광고 완료 · 적용]`, 5초 전에는 잠금. 중단(`닫기`)하면 `cb({ok:false})` 로 리롤 없음. Android 래퍼가 있으면 `AndroidAds.showRewarded('reroll')` 로 넘긴다. |
| **④ 저장 · 복구** | `secState()` 가 `mgrAd`·`draftAd`(숫자)·`mgrSeen`(배열)을 기본값으로 채운다 — 새로고침해도 사용 횟수와 후보가 그대로다. 감독 후보는 v102처럼 `secretary.mgrCand` 에 고정. |
| **⑤ 카드 나이** | 호진님 제보 *"드랩에 나이가 안떠"* — `fdDraftCardHTML` 카드 앞면 메타 줄에 `<em class="fdd-age">19세</em>`(`ST 63 · 19세`), 완료 요약 `fdd-mini` 에도 나이. 같은 김에 `fdDraftPlayer` 의 OVR 밴드 클램프를 '가장 큰 스탯부터 1씩'으로 바꿔 **밴드 위로 1점 넘던 카드(은 71)** 를 없앴다(2,000장 추첨 0건 위반 · 금 5.8%·은 46%·동 48%). |
| **⑥ 화면** | `css/style.css` 끝 v102b 블록 — `.st-btn.ad` 금색 테두리 + 남은 횟수 배지(`.fd-adn`), 창단식 footer 버튼은 `white-space: nowrap`, 힌트만 두 줄로 접힘(844×390·740×360 모두 `st-foot` 한 줄 · 패널 안). |
| **검증** | `scripts/v102b_check.py` 로컬 **66/66** — ver 9 · mgrad 22 · draft 25 · shots 9(+압축). 카드 앞면 나이 일치 · 완료 요약 나이 5명 포함. 실측: 광고 5초 전 잠금 · 중단하면 후보·카드·횟수 그대로 · 완주하면 새 3명(이전 후보 0 겹침 · 성향 3종 · 전원 동급) · 새 5장(이름 5/5 새것 · 뒤집힘 0 · OVR 밴드 유지) · 3회 상한 뒤 버튼 `0/3` 잠금 · 새로고침 유지 · 리롤 뒤 드래프트 완료 18명/선발 11/벤치 7/얼굴 18장 고유 · 문서 넘침 0 · `__DS_ERRS 0`. |
| **캡처** | `preview/v102b/` — `v102b-1-manager-ad-844x390.png` · `v102b-2-ad-card-844x390.png` · `v102b-3-draft-ad-844x390.png`(뒤집은 카드 나이) · `v102b-live-draft-age-844x390.png`(라이브 실기 — 초상화 + `ST 66 19세`) · 256색 압축 4장 828KB — Pages 1GB 한도 주의 |

---

## 2-77. v102 — 창단식 3단계(감독 택1 · 드래프트) · 비서 안내 클릭 이동 · 시작 컨디션 100 · U-18 2군 ×1.2 · CF 포메이션 확장 (`?v=102&b=114`, 2026-12-07)

호진님 지시 6건 — *"창단식때 c급 감독들중 택1"* · *"핵심 선수 3~5명을 카드로 직접 뒤집어 뽑는 창단식 드래프트"* · *"시작하자마자 경기도 안 뛰었는데 컨디션 까져있음"*(스크린샷: 1/38R · 컨디션 92 · 무료 회복 사용함) · *"구단비서가 설명하는게 딱딱해"* · *"유소년 성장치. 1군에 올리는것보다 2군에서 크는게 더 빠르지?"* · *"포메이션에 st는 많은데 cf쓰는 포메가 없어"*.

| 구분 | 내용 |
| --- | --- |
| **① 감독 택1** | 창단식 1단계 뒤 같은 `#m-sec` 무대에서 **C급(동) 감독 3명** 카드를 보여 준다 — 전술 성향·고유 포메이션이 서로 다른 3명(`fdMgrPool()` · 세이브 `secretary.mgrCand` 에 고정). 카드 = 전신 아트 · 이름·나이 · 등급 · 전술 성향 · 포메이션 구성 · 한 줄 전술 · 특기 2종. [이 감독님과 시작] → `S.manager`·`S.managers` 교체 + 그 감독 포메이션으로 `autoLineup`/`autoBench`/`autoRoles` 를 새로 짠다(첫 경기 전이라 사용자가 짠 선발이 없다). [기본 감독으로]는 m01. |
| **② 드래프트** | 3단계 — **ST·CF·CM·CB·GK 5장**을 3D 플립(0.5초)으로 직접 공개. 등급 추첨 금 6% · 은 44% · 동 50%, 최소 1명 은급 이상 보장. 등급별 OVR 밴드(금 69~76 · 은 63~70 · 동 58~64)와 잠재(등급 구간 상단 70%)로 캡 — 첫날 87짜리 GK 같은 과한 선물은 나오지 않는다. **무료 재추첨 1회**(카드를 뒤집기 전에만, `fddreroll`). 뽑힌 선수는 같은 포지션 그룹에서 가장 약한 선수(선발보다 **벤치 우선**)를 대신해 **18명 유지** — 선발 자리를 대신했으면 그 슬롯에 앉히고 마지막에 `autoLineup` 으로 정리. 카드에 보인 얼굴이 입단 뒤 바뀌지 않도록 `faceUsedPics`+`DS.freeFacePicks` 로 **미리** 전역 고유 얼굴을 잡아 둔다. |
| **③ 시작 컨디션** | `defaultState().condition` 88 → **100** · `ensureStart102()` — `totals.matches === 0` 이고 `startFix !== 102` 인 세이브만 컨디션 100 · `restRound -1` 로 보정(부팅·로드 1회). 경기를 치른 세이브는 손대지 않는다. 로비 컨디션 카드는 100이면 `컨디션 100 · 최상 / 가득 참 · 회복할 필요 없음`. |
| **④ 비서 안내** | `secTutDef()` 8단계 → **6단계**(취임 축하 → 스쿼드·전술 → 컨디션·킥오프 → 이적시장·유소년 → S매치·FA컵 → 첫 경기). 1단계에 **다섯 개 이동 행**(스쿼드·전술 / 컨디션·회복 / 유소년·이적시장 / S매치·FA컵 / 킥오프), 각 단계에도 이동 행 1~2개. 행은 `<button data-act="secjump" data-a="lobbygo" data-tab=… data-sub=…>` — 누르면 비서가 0.36초 내려가고(`secAnimatedClose`) 그 화면으로 이동. 이동하면 그 브리핑은 본 것으로 기록(다시 부팅해도 안 뜸, 비서실 재열람은 유지). `fdFlowStep()` 로 단계가 끊겨도 이어서 연다(앱을 닫아도 감독 택1·드래프트 단계부터 재개, 드래프트는 새로 뽑힘). |
| **⑤ U-18 2군** | `DS.RESERVE_KIND_MULT` **0.50 → 1.20**. 같은 조건(17세 은 · 평점 7)에서 1군 272 EXP → 2군 **327 EXP(×1.20)**. 유소년 배율 ×1.38(21세까지)까지 붙어 10대 유망주는 2군이 가장 빠르다. 유소년 화면의 `2군 1경기 +N 내외` 문구는 같은 상수를 읽어 자동으로 맞는다. |
| **⑥ CF 포메이션** | 기본 14종 중 **투톱 7종을 ST+CF** 로 정규화 — 4-4-2 · 3-5-2 · 5-3-2 · 4-2-2-2 · 3-4-1-2 · 4-1-3-2 · 4-2-4(4-3-3은 이미 CF). 모델 4종도 ST+CF: 4-4-2D/W · 3-5-2W · 5-3-2D/W · 4-2-2-2D · 3-4-2-1W · 4-2-4D · 4-1-3-2D · 3-4-1-2W. 신설 **4-4-1-1 섀도우(4-4-2S)** · **4-2-3-1 CF 섀도우(4-2-3-1C)** → CF 슬롯이 있는 포메이션 **28종**. `slotFitScore` 가 같은 포지션에 +30 을 주므로 자동 배치가 CF를 제자리(적성 8+)에 세운다. |
| **검증** | `scripts/v102_check.py` 로컬 **63/63** — ver 8 · flow 21 · cond 5 · brief 12 · cf 11 · reserve 2 · shots 2. 실측: 후보 감독 3명 전원 동급·성향 3종·포메이션 3종 · 카드 OVR 금/은/동 밴드 안 · 입단 뒤 18명/선발 11/벤치 7/얼굴 18장 고유 · 92/사용함 세이브 → 100/-1 · 경기 치른 세이브 92 그대로 · 이동 행 → 스쿼드 이동 + 창 닫힘 + 재부팅해도 안 뜸 · 기본 14중 8개 CF · 자동 배치 CF 적성 8 · CF 6포메이션 90분 완주 · 2군 EXP ×1.2 · 844×390·740×360 문서 넘침 0 · `__DS_ERRS 0`. |
| **캡처** | `preview/v102/844x390/` · `preview/v102/740x360/` — 01-club · 02-manager · 03-draft · 04-draft-flip2 · 05-draft-all · 06-done · 07-brief · 08-brief-step2 · 09-home-cond100 · 10-squad-442-cf · 11-squad-4411 |

> **운영 주의(2026-12-07 확인)** — 배포 사이트(HEAD 체크아웃)가 **828MB**(그중 `preview/` 650MB)로 GitHub Pages 1GB 한도에 가깝다. 큰 `preview/` 캡처를 계속 쌓으면 Pages 빌드가 실패할 수 있으니(이번에도 문서·캡처 커밋 2건이 일시 실패 후 빈 커밋 재빌드로 복구), 새 버전 캡처는 **대표 화면만** 남기고 옛 `preview/` 폴더는 정리를 검토한다.

---

## 2-76. v101 — 두꺼운 앤틱 골드 UI 프레임 (독 · 로비 히어로 · 메뉴 카드 · 상단 칩 · 구단 정보 바 · 모달 시트) (`?v=101&b=113`, 2026-12-07)

호진님 지시서("화면의 주요 틀을 두꺼운 금색 테두리로")만 반영한 **CSS 전용** 패치다 — `js/data.js`·`js/game.js`·`js/match.js`는 단단이 v100b 그대로이고 `css/style.css` 끝의 v101 블록 하나만 더했다. 단단이의 v100b 커밋 뒤에 작업해 `main`에 얹었다.

| 구분 | 내용 |
| --- | --- |
| **① 주요 프레임** | 2~2.5px 앤틱 골드 `#b88e36` — 왼쪽 플로팅 독 · 로비 다음 경기 히어로 · 오른쪽 메뉴 카드 4장 · 상단 칩(금화·팬·가이드·비서) · 하단 구단 정보 바 · 모달 시트(`#modal .sheet` — 뒤에 오는 `#modal .sheet` 규칙에 지지 않게 셀렉터를 함께 적었다) |
| **② 강조** | 활성 탭(`.tabbar button.on`) 2px `#f4c64b` + 글로우 / ⚽ 킥오프(`.lb-kickbtn`) 2.5px `#f5cf6b` + 글로우 — 누르면 더 밝아진다 |
| **③ 약강 조절** | 카드 속 스탯 배지·서브 버튼·작은 칩은 1.5px 반투명 골드 `rgba(184,142,54,.65)`. 작은 칩은 `box-shadow: inset` 링이라 크기 변화 0 — 빽빽한 이적시장 줄에서도 밀리지 않는다. 등급·상태 색 칩(`.chip.lime/.sky/.coral/…`)은 제 색을 지키게 제외 |
| **④ 모서리** | `border-radius`는 v100 값 그대로(히어로 16px · 타일 14px · 시트 16px · 독 18px). 각지게 바꾸지 않았다 |
| **⑤ 레이아웃 불변** | 히어로·타일은 `border` 대신 **안쪽 `::before` 프레임**(`inset:0` · `border-radius: calc(16px - 1px)` / `calc(14px - 1px)`)이라 안쪽 칸 크기가 1px도 줄지 않는다 — 740×360에서 부제(`.lb-sub`)·서브 버튼(`.ev ad`) 말줄임 폭이 v100b와 **완전히 동일**(계측: `.lb-sub` 6/8px · `.ev ad` 20px, 수정 전과 같은 값) |

검증(로컬 `playwright` · 844×390 · 740×360 · dsf 2, v100b 위에서 전후 비교):
- 문서 `scrollWidth == clientWidth`(가로 넘침 0) · 뷰포트 밖으로 나간 요소 0 (`bad: []`)
- 새로 생긴 말줄임·잘림 0 — v100b와 **항목·px 단위로 같은 목록**(설계상 말줄임인 `.lb-sub`·`.ev ad`·`.deckcard`만), 화면 7종 모두 clipped 수 동일
- 콘솔 `__DS_ERRS 0` · 화면 6종(로비·마이팀·클럽·이적시장·S매치·모달) + 구단 정보 펼침 캡처 `preview/gold-frame/{844x390,740x360}/`

---

## 2-75b. v100b — 초상화 700종 연결 · 리그 전체 얼굴 중복 방지 (`?v=100&b=112`, 2026-12-07)

- **새 초상화 200장 연결** — `910fd0b` 가 올린 `assets/portraits/p501~p700.png`(+ `head/`) 중 **p681~p700 20장은 골키퍼 장갑·패딩 유니폼**을 확인해 GK 전용으로 넣었다. `PIC_MAX` 700 · `PIC_META` 1~700 · `GK_PORTRAITS` 80종 / `FIELD_PORTRAITS` 620종, `pools.json` 도 count 700 으로 동기화.
- **전역 고유 배정** — `DS.assignGlobalUniquePics(list, used)` / `DS.freeFacePicks(pos, used, n)`. 기존 `DS.assignUniquePics` 는 넘긴 목록(우리 18명) 안에서만 중복을 봤다.
- **리그 얼굴 장부 `S.faceBook`** — 1·2부 39개 구단마다 `{ gk: 1, field: 10 }` 을 시즌 예약(429개). `buildAwaySquad` 가 장부 번호를 그대로 쓰므로 같은 구단은 경기가 달라도 같은 얼굴, 다른 구단·우리 선수와는 절대 겹치지 않는다. 시즌이 바뀌면 겹치지 않는 기존 배정은 유지하고 빠진 구단만 새로 예약.
- **생성 경로 전부 연결** — 유소년 인테이크 · 이적시장 매물(`freshMarketListings`) · 스카우트 후보 · 일반 영입/승격(`ensureUniquePic`)이 전역 used 를 피해 배정. 부팅·세이브 로드 `normalizeFaces()` 는 장부 없는 옛 세이브의 **중복 얼굴만** 다시 뽑는다(겹치지 않는 얼굴은 그대로).
- **PvP 코드 v2** — 초상화 10비트(상한 1023)로 700번까지 왕복 보존, 옛 v1(9비트 · 511번) 코드도 계속 읽는다.
- **검증** `scripts/v100b_check.py` 로컬 **40/40** · 라이브 **8/8**. 실측 — 새 게임 감사 **458명**(1·2군 18 + 유소년 3 + 이적시장 8 + 39개 구단×11) **중복 0 · GK/필드 위반 0**, 실경기 **22명 얼굴 22/22 고유(원정 재배정 0)**, 옛 세이브(중복 5건 심음) 로드 후 **0으로 정리**, 시즌 넘김 후 0, p501~p700 로드 400장 + 라이브 1,400장 HTTP 200.
- **배포** 커밋 `5e5c7de`(+`935912b`) · Pages built · 라이브 md5 10/10 · 캡처 `preview/v100b/` · `?v=100&b=112` · SW `dot-soccer-v100b-20261207`

## 2-72. v97c — 경기 결과 모달 다크 대비 · 종료 휘슬 보류(홈) · '골 안 들어갔는데 GOAL 표시' 전수 수정 (`?v=97&b=108`, 2026-12-06)

호진님 제보 3건 — 결과서 캡처 2장(`🎙 수석코치 한 줄` · `📋 무승부 — 비긴 경기에서 드러난 약점 3가지` 가 다크 배경에 묻힘) · v97b 보고에서 남은 `home — 공격 지속 중 휘슬 보류` 실패 · *"게임중간에 골 들어가지 않았는데 골 표시뜸"*. 새 컨텐츠 0, 색·판정·표시만.

| 구분 | 내용 |
| --- | --- |
| **① 결과서 다크 대비** | v96b에서 모달(`.sheet`)을 다크 에메랄드로 뒤집었는데, 결과서 부품은 크림 카드(#fbf9f2) 위에 얹던 색을 그대로 썼다 — `.cr1-tx` **1.07:1** · `.cr-v` 1.18 · `.cr-k` 1.85 · `.cr1-ch` 1.85 · `.cr-head em` 1.79 · `.cr-note` 2.63 · 주급 `.w-in/.w-out` 2.27/2.69 · 평점 `.pt` 2.27 · 성장 `.ex-v` 2.27 · `.ex-tag` 2.16~2.29 · `.rmap-tab` 1.23(밝은 배경+밝은 글자) · 2군 `.rl-rt/.rl-ex`. → `#modal .sheet` 안에서 결과서 부품만 다크 팔레트(밝은 글자 · 뱃지는 **불투명** 라임 배경 + 진한 글자)로 재도색. 실측 **저대비 0건**(리그 결과서 + 모든 보상/대회 섹션이 붙은 결과서 둘 다) |
| **② 나머지 모달 전수** | `v97_contrast.py`를 확장해 실제로 열어 잰 모달 23종 중 4종에서 37건 — **포메이션 상성 도감** 21(크림 행이 다크 시트에 남아 헤더/행이 반반) · **전술 카드 덱** 11(카드 범주 7px 인라인 색) · **선수 상세** 2(`각성 +0/5` #7a5410 · 성장 줄 성향 인라인 색) · **상점 선수 상세** 3(`.empty-note` 크림). → `.mu-dex-*` 다크 팔레트 · `.dr-art em[style]`/`.growth .tiny b[style]` brightness · `.aw-head b` · 모달 `.empty-note` 교정. **합계 0건** |
| **③ 종료 휘슬 보류(홈)** | 원인 2건 — ⑴ `v97_check.py`의 '공격 지속' 시나리오가 홈 공을 **y=100**(월드 154에서 홈의 자기 진영)에 붙들었다. 홈은 `y=0` 골문을 공격하므로 공격 3분의 1은 y<38.5다(원정은 y=20이 골라인 30 이내라 우연히 통과). → 홈 36 / 원정 118(진행도 0.766, 골라인 30유닛보다 멀어 **진행도 규칙만** 검사)로 교정. ⑵ QA 훅 `M.qaEndWatch()`가 `v96dHoldEnd()`를 매 프레임 **다시** 호출해, 18초 상한이 찬 프레임에 `v96dEndStart`를 0으로 되돌려 휘슬이 영원히 안 나던 부작용 → 마지막 판정(`v96dHoldLast`)을 읽기만 하게 수정. `v96dHoldEnd()` 자체(진행도·골라인 거리 기준)는 154월드에서 홈·원정 대칭으로 정상 |
| **④ 골 판정 ↔ 화면** | ⑴ `shoot()`가 `if (!onTarget) xg *= 0.12` 뒤에도 `isGoal = chance(xg)`를 뽑아, 조준점이 **골포스트 바깥**(`shotAimX` = hw+0.45~4.9)인데 골로 처리되는 '골대 밖 골'이 가능했다 → `isGoal = onTarget && !postHit && chance(...)`. 골대 강타(post)도 골이 아니다. ⑵ 85분+ '극장 슛' **발사 순간** `🔥 GOAL!` 웹툰 카드를 깔아, 그 슛이 선방·빗나감으로 끝나도 GOAL 카드가 떴다 → `WCUT.late`(`⏱ 극장 슛!` · '경기 끝자락')로 교체, 실제 골만 `goal`/`cele` 카드. ⑶ 하프타임은 `M.paused`로 `goalCardPend`(0.62초)·`goalCutinPend`(0.95초)가 얼어붙어 전반 종가 직전 골의 GOAL 카드가 **후반 시작**에 늦게 떴다 → `clearGoalShow()`를 하프타임 진입·후반 시작에 호출(팝업·비네트·쉐이크·전광판·컷인 일괄 소거). ⑷ `M.start`가 `flash`(골 전광판)를 초기화하지 않아 새 경기 킥오프에 지난 경기 골 전광판이 남았다 → 초기화 추가 |
| **검증** | `scripts/v97c_check.py` — `ver` 15 · `contrast` 7(전 화면·전 모달 + report/report-all **0건**) · `end` 4(`v97_check end` **15/15** — 홈·원정 모두 held 1080프레임=18초 상한 종료) · `goal` 25: 강제 슛 결과 × 홈/원정(골대 밖·골대 강타·선방 → GOAL 표시 **0건**, 실제 골 → GOAL+스코어) · 극장 슛 카드 GOAL 문구 0 · 하프타임/후반 잔상 0 · 실경기 6경기 60+슛 **골대 밖 골 0** · `v97_check back` 24경기 **1.33골 · 13.5슈팅**(v97 1.46에서 골대 밖 골 제거분만큼). 회귀 `v97b_check` **87/87**(ver 11 · plate 20 · half 22 · strip 34) · `__DS_ERRS 0` |
| **캡처** | `preview/v97c/` — `v97c-result-coach-844x390.png`(수석코치 한 줄) · `v97c-result-weak-card-844x390.png`(약점/분석 카드) |

---

## 2-71. v97b — 실플레이 불편점 3건: 이름표·하프타임 다크·지시 줄 (`?v=97&b=107`, 2026-12-06)

호진님 844×390 실플레이 지적 3건 — *"드리블하는 선수 이름이 공에 가려 안 읽힌다"*(`ㅈ[⚽]영`) · *"하프타임 추천서만 혼자 하얘서 눈부시다"* · *"오른쪽 지시 줄이 `기...`로 잘린다"*. 새 컨텐츠 0, 색·배치·표기만.

| 구분 | 내용 |
| --- | --- |
| **① 이름표–공 비겹침** | `drawPlayer()`가 이름표를 먼저 그리고 공을 나중에 그려서, 발 앞·발밑으로 그려진 공이 이름 첫 글자를 덮었다. → 이름표를 **미뤄 두었다가(`carrierPlate`) 공을 다 그린 뒤** 그리고(`drawMatchBall()` 뒤), 공 아래 끝(`bp.y − zpx − r×0.35 + ballDrawR()`)보다 아래로 내린다(`max(g.y + 4.2×lk, 공 아래 끝 + 1.2×uiK)`). 판도 `rgba(6,26,22,0.82) → 0.90`. 계측 `M.v97b()`(이름표 사각형 ∩ 공 원 = overlap · gap) |
| **② 하프타임 다크** | `#m-overlay`가 `--card/--ink/--line` 을 재선언하지 않아 `.adv-panel`·`.sub-panel` 이 루트의 양피지(#fbf9f2)를 물려받았다. → `#m-overlay` 에 **모달과 같은 다크 에메랄드 변수**(`--card #12332b`)를 선언하고, 패널은 `linear-gradient(166deg,#123429,#0c2a23 62%,#0a2620)`. 하드코딩 크림 부품 교정: `.adv-tag`(3종) · `.adv-fit`(○△× 배지) · `.adv-ovr` #4f7d13→#c8f169 · `.adv-diff` · `.adv-st.hot` · `.adv-go[disabled]` · `.adv-ok` · `.adv-warn` · `.adv-tip` · `.tt-*`(팀 토크) · `.sub-item`·`.sub-mood b`(인라인 색 → brightness 1.75) · `.tut-card`(첫 경기 코치마크) |
| **③ `지시` 줄** | `.tl-chips` 한 줄에 4항목 + 효과 숫자를 밀어 넣어 844×390에서 `기...`로 잘렸다(실측 137px 필요 / 113px 자리). → `touchSummaryParts()` 로 나누고 `touchSummaryHTML()` 이 **두 줄**(`.tl-num` 8px 슛·접근 숫자 · `.tl-vals` 9.5px `균형·보통·기본·양쪽`)로 그린다. 구분자 공백 제거(`·`). 4조합 × 844×390·740×360 말줄임 0 · `조작 ›` 온전 · 사이드바 세로 넘침 0 |
| **검증** | `scripts/v97b_check.py` — `ver` 11 · `plate` **20/20**(중계·전체 × 홈·어웨이 스윕, overlap 0 · 옛 자리였다면 겹쳤던 프레임 60~130 으로 증상 재현 기록) · `half` **22/22**(844×390·740×360, 패널 휘도 0.02 · 크림 잔재 0 · 대비 4.5:1 미달 0) · `strip` **34/34** · 회귀 `v97_check` ver 13/13 · pitch 14/14 · contrast 3/3 · solo·open 29/29 · end 14/15(1건은 v97 `abc744f` 에서도 동일하게 실패하던 기존 항목) |
| **정합** | `scripts/v97_check.py` 의 `ver` 버전 문자열을 b=107 로 재고정, `solo`/`open` 모드의 어웨이 골문 좌표를 120월드 → **154월드**(`y=134`)로 교체(v97 구장 확장 때 남은 옛 값 — 그동안 어웨이 단독·오픈 찬스 검사가 헛돌았다) |
| **캡처** | `preview/v97b/` — `v97b-nameplate-844x390.png` + `v97b-nameplate-zoom.png`(4배) · `v97b-halftime-844x390.png` · `v97b-tacstrip-844x390.png` |

---

## 2-70. v97 — 경기장 비율 1.54:1 확장 · 다크 글자 묻힘 전수 수정 (`?v=97&b=106`, 2026-12-06)

호진님 원문 — *"진짜 실 경기장이 이렇게 길어야 하는데 넓기만 하고 짧아"*(마이팀 포메이션 화면 1.54:1) · *"짧아서인지 무조건 반코트 경기가 됨"*(사선 경기 화면 1.20:1) · 다크 테마 캡처 2건(마이팀 활성 변형 카드 · 비서실 모달 버튼/라벨).

| 구분 | 내용 |
| --- | --- |
| **① 구장** | `WORLD_H` 120 → **154** (`WORLD_W` 100 유지). 비율 **1.54 : 1**(105m × 68m). 세로 축척이 가로와 같아져 **센터서클 정원**(rx=ry=13.46 = 9.15m) · 박스 24.26(16.5m) · 6야드 8.09(5.5m) · 스팟 16.13(11m) · 중원 폭 52.75 |
| **② 정합** | `PITCH_K = WORLD_H/120`. 골문 앞 판단 거리는 `distOld = dist / PITCH_K`로 환산해 기존 문턱값을 그대로 쓰고, 골킥·수비 깊이·블록 상한·포메이션 `baseY(y × 154/100)`·킥오프 라인(`MID_Y ±`)·박스 슬롯·xG/정확도 거리·드리블 전진 폭을 배율로 옮겼다. 발놀림은 `PACE = PITCH_K`(같은 비율) — 그래야 반코트처럼 느려지지 않는다 |
| **③ 하드코딩 상한** | `clamp(…, 4, 116)` 같은 **120월드 기준 y 상한 27곳**이 긴 구장 위쪽 25%를 패스·침투 불가로 만들었다(원정 공격이 박스 앞 24월드에서 멈춰 득점 반토막: 24경기 0.67골). `WORLD_H - n` 으로 전부 교체 → **1.46골로 회복** |
| **④ 카메라** | 중계 프레임 2.30 → **2.07**(`V96_CAM_K × 0.90`) — 긴 구장에서도 3줄 대형·중원 간격이 화면에 읽힌다 |
| **⑤ 다크 대비** | ⑴ 마이팀 변형 활성 카드: `#screen-squad .sq-right .fchip.var.w`(어두운 배경)가 `.fchip.on`(밝은 배경)을 우선순위로 이겨 **1.4:1** → 선택 상태를 파일 끝에서 다시 선언. ⑵ 비서실: `.sr-name` **1.15:1** · `.sr-role` 4.15 · `.sr-tag` 2.72 · `.sec-h4 b` 1.15 · `.sr-acts` 흰 버튼 1.12 → 다크 에메랄드로 재도색. ⑶ 자동 측정 잔여(빨간 CTA 2.91 · MF 뱃지 4.08 · 동 등급 3.34 · 축 칩 3.29 · 적성 경고 2.17) 교정 |
| **⑥ 검증** | `scripts/v97_check.py` — `ver` · `pitch`(비율·설비·전체 뷰 4모서리·킥오프 세로 폭 136월드) · `contrast` **0건** · `back` 24경기 **1.46골 · 12.9슈팅 · xG 1.73 · 0:0 6/24 · 자기 진영 백패스 0** · `__DS_ERRS 0`. 회귀: v96d_check solo/open/end, v96c_check, v94c_check |
| **⑦ 캡처** | `preview/v97/` — `v97-pitch-full-iso` · `v97-pitch-full-flat` · `v97-pitch-live-iso` · `v97-squad-after` · `v97-sec-after` (844×390, 2배 해상도) |

---

## 2-60. v92 — 오프닝 4컷: 자신만만한 취임 회견 · 무전술 파국 · 이제 당신이 감독 · 목표는 우승 (`?v=92&b=95`, 2026-12-05)

호진님 요청 원문 — *"꼬마일레븐도 오프닝 4장 해주고(게임내 일러 확인후)"* · *"꼬마일레븐도 약간은 코믹으로 시작화면이야ㅋㅋ
실제 감독 실명은 거론하지 말고 까내려 그리고 진짜 전술로 승부, 목표는 우승. 플레이스토어에 걸리지 않게 감독과 협회를 비판해줘"*.

`Dot-baseball` 의 4장 오프닝(`#intro` · `INTRO_CUTS` · `kbb5_intro_v1` · 하단 3버튼 · 좌우 스와이프)과 **같은 결**로,
꼬마일레븐에는 **처음 들어올 때 타이틀 → 오프닝 4장 → 로비** 순서로 넣었다. 그림은 게임 안 일러(`assets/story/*` 900×600 치비)와
같은 화풍(2.5등신 치비 · 큰 눈 · 셀 셰이딩 · 에메랄드+골드 · 경기장 조명)으로 새로 4장 그렸다.

| 구분 | 내용 |
| --- | --- |
| **① 그림 4장** | `assets/opening/op-1~4.webp` — 1600×900 WebP, 149.6 / 152.6 / 223.0 / 240.4KB(합 765KB). `sw.js` 오프라인 캐시 4장 추가. 그림에 글자·로고·실제 엠블럼은 넣지 않았다(3장 유니폼 등번호 11만) |
| **② 들어오는 순서** | 타이틀 `#title-splash` 탭 → `titleHide(false)` → **0.62초 뒤 `opMaybeAuto()`** → 오프닝 4장 → 마지막 `[시작하기]` 또는 `[건너뛰기]` → v68 로비(로비 BGM 은 타이틀 탭에서 이미 재생). v91 창단식 위자드·비서 브리핑은 그 뒤에 그대로 이어진다 |
| **③ 화면 구성** | 그림은 `object-fit:cover` 로 화면을 꽉 채우고(`object-position:center 18%` — 위쪽 인물 머리·트로피가 잘리지 않게) 위아래 그라데이션. 좌상단 **`꼬마일레븐 · 오프닝`**(금색 13px) · 우상단 **`n / 4`** · 하단 **CHAPTER 금빛 띠 + 제목 20px + 두 줄 카피 11.5px + 4점 도트** · 아래 고정 바에 **`[건너뛰기] [이전] [다음 → 시작하기]`**(이전은 1장에서 비활성) |
| **④ 넘기는 방법** | 버튼 · 그림 위 **좌우 스와이프(42px)** · 키보드 **←/→ · Esc** · 전환은 그림 `scale(1.035)→1` 0.46초 + 카피 0.5초 페이드 |
| **⑤ 기억 · 다시 보기** | `localStorage['dot-soccer-opening-v1'] = '1'` — 한 번 보면 다시 안 뜬다. 다시 보기는 **[? 가이드] 시트 아래 `[▶ 오프닝 다시 보기]`**(`data-act="opening"` → `closeModal()` → `opOpen(false)`). 건너뛰면 `오프닝은 [? 가이드]에서 다시 볼 수 있습니다` 토스트 |
| **⑥ QA 훅** | `DS.game.v92Opening{show,hide,go,cuts,auto,seen,state}` · `window.__DS_OPENING_SHOW/HIDE/STATE` · `?noopening=1` · `?notitle=1`(타이틀과 함께 건너뜀) |
| **⑦ 스토어 안전** | 실명 0 — **실제 감독·선수·임원 이름 없음**. 실제 단체명 0 — **협회·연맹·FIFA 표기 없음**. 풍자는 전부 가상의 `협회 임원` · `전임 감독` · `낙하산 인맥` · `무전술 기자회견` · `인맥 선발` 로만. 그림에도 실제 엠블럼·유니폼·로고를 쓰지 않았다 |
| **⑧ 9:16 → 16:9 로 바꾼 이유** | 이 게임은 **가로 전용**(`body.rot` 회전 안내 · 844×390 기준 · 세로에서는 플레이 불가)이고 게임 안 일러도 전부 가로(3:2). 9:16 세로 그림을 넣으면 844×390 에서 폭 173px 카드로만 보여 화면의 80%가 빈다. 그래서 그림을 **16:9**로 그려 화면을 꽉 채우고, Dot-baseball 오프닝의 **레이아웃(좌상단 제목 · n/4 · 하단 카피 · 4점 · 3버튼)** 은 그대로 따랐다 |
| **⑨ 세로 화면** | 오프닝은 z-index **260**(타이틀 250 위 · 회전 안내 300 아래). 세로로 돌리면 회전 안내가 덮고, 가로로 돌리면 그 자리에서 이어진다(390×844 캡처 확인) |

**카피 4장** — `js/game.js` `OP_CUTS`

| 장 | 그림 | CHAPTER | 제목 | 두 줄 카피 |
| --- | --- | --- | --- | --- |
| 1/4 | 취임 기자회견(으쓱 + 맹목적 박수 + 서류를 놓치는 비서) | `CHAPTER 01 · 취임` | 자신만만한 취임 기자회견 | “전술은 제가 알아서 합니다.” 마이크 앞에서 어깨를 으쓱. 회견은 유쾌했고, 전술판은 아직 창고에 있다. |
| 2/4 | 거꾸로 걸린 전술판 · 비 오는 운동장의 어리둥절한 선수 3명 | `CHAPTER 02 · 파국` | 무전술, 회견만 승리 | 전술판은 거꾸로 걸렸고 선수들은 고개만 긁적인다. “과정은 좋았습니다.” 오늘도 기자회견이 이겼다. |
| 3/4 | 빛나는 전술 클립보드를 든 감독 + 초록 유니폼 11명 | `CHAPTER 03 · 전환` | 이제, 당신이 감독입니다 | 낙하산 인맥은 끝. 이제 진짜 전술로 승부한다. 초록 유니폼 11명이 당신의 첫 지시를 기다린다. |
| 4/4 | 조명 아래 금빛 트로피를 함께 드는 선수들 | `CHAPTER 04 · 우승` | 목표는 오직 우승 | 조명이 꺼지고 관중이 일어선다. 금빛 트로피 앞에서 모든 험담은 웃음이 된다. 목표는 하나 — 우승. |

**검증** — `scripts/v92_check.py` **35/35 PASS** (타이틀→오프닝 · 1~4장 · 앞뒤 이동 · 마지막 [시작하기] → 로비 · `localStorage` 기억(2회차 안 뜸) ·
API/[? 가이드] 다시 보기 · 건너뛰기 토스트 · 세로 390×844 회전 안내 · `window.__DS_ERRS` 0 · 페이지 오류 0 · 844×390 rect 실측: 카피 넘침 0 · 버튼 높이 38px · 바 겹침 0).
v91 회귀 — `scripts/v91_check.py` 재실행 결과는 아래 참고. 캡처 `preview/v92/opening-1~4.png` · `opening-replay.png` · `opening-portrait-390x844.png` · `lobby-after.png` · `opening-{small-740x360,mid-1024x430,desk-1280x720}.png`.

**라이브** — `https://hojin8811-dev.github.io/Dot-soccer/?v=92&b=95` (배포 커밋 `cf046f4` · Pages build **built** · 라이브 md5 8/8 일치: `index.html` `css/style.css` `js/game.js` `sw.js` `assets/opening/op-1~4.webp` · 라이브 실기 확인: 타이틀 → 오프닝 1/4 → 4/4 [시작하기] → 로비 · `localStorage` 1 · 페이지/콘솔 오류 0 · 캡처 `preview/v92/v92-live-opening-1.png`)

**바뀐 파일** — `index.html`(오프닝 마크업 + `?v=92&b=95`), `css/style.css`(오프닝 4컷 스타일, 파일 끝), `js/game.js`(오프닝 모듈 · `titleHide` 훅 · `onAction('opening')` · 가이드 시트 버튼),
`sw.js`(캐시 `dot-soccer-v92-20261205` · 오프닝 4장 프리캐시), `assets/opening/op-1~4.webp`(신규), `scripts/v92_check.py`(신규), `preview/v92/`(캡처), `README.md` · `HANDOFF.md`.

---
## 2-61. v93 — 페널티킥(PK) 직접 차기 (`?v=93&b=96`, 2026-12-05)

호진님 요청 원문 — *"패널만"* (직전 제안 '승부처 프리킥 · 페널티킥 직접 차기' 중 **페널티킥(PK)만**).

### ① 무대 — 우리 팀 PK 찬스는 직접 찬다 (`js/match.js`)

| 구분 | 내용 |
| --- | --- |
| **진입** | `executeSetpiece()` 맨 위에서 `sp.type === 'pk' && side === 'home'` 이면 `pkBeginMatch(sp)` — 무대를 열고 `sp.t = 0.20` 으로 세트피스 시계를 세운다. 세트피스 대기 루프도 `!PK.on` 일 때만 실행해 무대가 떠 있는 동안 경기가 멈추지 않고 기다린다 |
| **무대** | `.m-pk`(body 에 `position:fixed`, 피치 사각형에 맞춤 · `z-index 58`) + `pk-cv` 캔버스. 골대(기둥·크로스바·뒤/옆 그물 원근) · 골키퍼(스웨이·다이빙) · 페널티 스폿의 공 · 잔디 줄무늬·관중석·조명. 피치 래퍼의 `border-radius+overflow:hidden` 클립 레이어 안에서는 캔버스 합성이 어긋나(헤드리스 실측) body 로 띄우고 매 프레임 피치 rect 에 다시 맞춘다 |
| **조작** | 공에서 골문 쪽으로 **드래그**(Pointer Events · 터치/마우스 동일) = 방향·높이 + **끈 길이 = 파워**(90px~0.62×min(w,h) = 0.12~1.0) · **점선 예보 궤적**(골문 안 초록 / 가장자리 노랑 / 밖 빨강) + 도착 링 + 파워 게이지 · **골대 안 탭** = 그 코스로 파워 0.78 즉시 슛(보조 입력) · `touch-action:none` |
| **카운트다운** | `PK_TIME = 10`초 — 머리글에 0.1초 단위 표시, 0이 되면 자동 슛(방치 방지). **[자동 슛]** 버튼은 이번 PK만 종전 자동 처리. **자동(관전) 모드**(상단 `자동` = `autoCards`)면 무대를 띄우지 않는다 |
| **키커·키퍼** | `bestTaker(side,'pk')` · 상대 `goalkeeper()` — 머리글에 `키커 vs 골키퍼` 이름 |

### ② 판정 — 조준이 결과를 만든다

| 구분 | 내용 |
| --- | --- |
| **조준 오차** | `pkShotPlan()` — `spread = (0.085 + 0.15×power) × (1.20 − 0.55×키커 pk/10)` · 3난수 근사 정규분포. 파워가 셀수록 빠르지만 흔들린다 |
| **골문/골대** | `|gx| ≤ 1`·`0 ≤ gy ≤ 1` = 골문 안 · 경계 ±0.045 = **골대**(`post`) · 밖 = 아웃. 좌표는 `V84.halfW`(반폭 7.6)·`goalBarWorld()`(높이)로 월드에 그대로 대응 |
| **키퍼** | 읽기 `pbOf(gk).gkPk`(PK 수호신) → `pStay`(0.28~0.48)·`pRead`(0.44~0.74)·리치(0.42×(1−0.20×power)×(1+read×0.45)). 다이빙 방향·높이(0.55 상단)를 뽑아 **커버리지 안이면 선방**, 밖이면 골. 선방은 공이 키퍼 쪽으로, 골은 키퍼가 반대로 날아가 화면과 판정이 맞는다 |
| **xG** | 같은 모델의 기대값(`1 − pSave`)을 그 슛의 xG 로 기록 — `countShot(side, xg)`·슈팅로그·결과서 xG 가 **직접 찬 슛과 100% 일치**. 실측: 기본 조준 0.64 · 코너 0.72~0.82 · 중앙 약하게 0.63 · 골문 밖 0.17 (자동 0.74 근처) |
| **연출 연결** | 오버레이를 닫고 `sp.pkPlan` 을 들고 **엔진의 진짜 슛**을 실행 — `ball.shot` 에 `isGoal/onTarget/post/h` 를 실어 공 궤적(골라인 통과 높이)·키퍼 다이빙(`diveDir = keepDir`)·골망 진입이 엔진 그대로. 득점하면 **v91 GOAL!! 팝업·폭죽·2단 쉐이크·슬로모션**이 그대로 터지고 스코어·득점자·평점·xG·슈팅 수가 엔진 데이터로 남는다 |

### ③ 승부차기 — 우리 키커 순서를 직접 찬다 (`js/game.js`)

| 구분 | 내용 |
| --- | --- |
| **진입** | `finishMatch()` 맨 위 `pkSoOpen()` — FA컵·대륙 챔피언스·클럽 월드컵에서 **90분 무승부**면 결과서·정산 **전에** 승부차기 무대를 연다. 자동(관전) 모드면 종전 `pkShootout()` 확률 시뮬레이션 |
| **키커** | `pkSoKickers()` — 선발 11명 중 `set.pk` 상위 5명(골키퍼 제외). 서든데스는 5명 순환 |
| **무대** | 같은 `.m-pk` — 머리글 대신 **승부차기 스코어보드**(`우리 n : m 상대` + 5+5 도트 ●/✕) · 하단 `n번째 키커 · 이름` · 우리 차례만 조준 UI, 상대 키커는 자동(성공률 0.72) |
| **조기 종료** | 남은 킥 수로 수학적으로 결정되면 바로 끝난다(예: 3-0 after 3). 5-5 이후는 서든데스 1쌍씩 |
| **결산** | `onDone({ours, theirs, won, kicks, oppKicks})` → `res.pkSo` → `cupApply/contApply/lgCwcApply(gf, ga, pkSo)` 가 **직접 찬 스코어**를 `tie.pk`·결과서 `PK n-m`·진출/탈락에 그대로 쓴다 |

### ④ QA·검증

`scripts/v93_check.py ver pk so match ui regress` **100/100 PASS** (ver 32 · pk 26 · so 14 · match 8 · ui 8 · regress 12, 콘솔/페이지/HTTP 오류 0)
- **pk** — 무대 진입(DOM·키커/키퍼·10초 카운트다운) · **포인터 드래그** 슛 → 골문 좌표 변환 · 엔진 슈팅 수 +1 · **누적 xG == 직접 차기 xG** · 골이면 스코어·득점자 기록 · 골/선방 분기 · 골대 탭 · 자동 모드/ [자동 슛] / 카운트다운 0 자동 슛 · 기대 득점률 밸런스
- **so** — 우리 1번 키커부터 · 5+5 도트 스코어보드 · 종료 콜백 · **FA컵 무승부 → 승부차기 → `tie.pk` == 결과서 PK** == 승/패
- **match** — 실제 경기에서 직접 찬 PK 골 → `skipToEnd()` 90분 정상 종료 → 결과서 스코어·득점자 일치
- **ui** — 844×390 / 740×360 무대 요소 넘침 0 · 캔버스에 골대가 실제로 그려짐(픽셀)
- **회귀** — v91 GOAL!! 팝업·폭죽·쉐이크·슬로모션, v91 창단식, v89 비서 11명, v87 은퇴·이적시장, 관리자 스킵이 PK 에 멈추지 않고 90분 완주
- **라이브** — `https://hojin8811-dev.github.io/Dot-soccer/?v=93&b=96` (커밋 `d779b01` · Pages build success · 라이브 md5 6/6 일치(index·match·game·style·sw·manifest) · `scripts/v93_check.py live` 8/8 · 라이브 실기 PK→GOAL!!·승부차기 오류 0)
- 캡처 `preview/v93/` — `v93-pk-aim-844x390.png` · `v93-pk-844x390.png` · `v93-pk-after-844x390.png` · `v93-pk-740x360.png` · `v93-so-844x390.png` · `v93-so-result-844x390.png` · `v93-match-report-844x390.png` · 라이브 `v93-live-pk-844x390.png` · `v93-live-goal-844x390.png` · `v93-live-so-844x390.png`
- **QA 훅**(하네스 전용): `M.pkState()` · `M.pkAim(gx,gy,power)` · `M.pkAuto()` · `M.pkGeom()` · `M.v92()` · `M.pkSample(gx,gy,power,n)` · `M.pkFast(k)` · `M.pkShootout(opts)` · `M.pkQaAuto(on)`
- **저장 호환** — 세이브 구조 변경 없음. `M.start()`·`M.stop()` 이 무대를 닫고, `qaSim`/`skipToEnd` 는 `PK.qaAuto` 로 자동 처리해 90분 시뮬이 멈추지 않는다

## 2-62. v94 — 테스트용 관리자 전용 구단 상점 · 인앱결제(IAP) 구조 (`?v=94&b=97`, 2026-12-05)

호진님 요청 원문 — *"아직은 테스트기간이니 관리자모드로만 상점열리게 세팅"*
(직전 대화에서 확정한 상품표: 스페셜 비서 10명 단품 1,900원 · 세이브 슬롯 2~5 1,900원 · 감독 편의 패스 3,900원 ·
구단주 응원 팩 1,900원(1회) · 광고 제거 패스 3,900원 · **무뽑기/확률 가챠 금지 = 확정 상품만**).

### ① 노출 제어 — 일반 유저에게는 상점이 없다 (`js/iap.js`)

| 구분 | 내용 |
| --- | --- |
| **플래그** | `js/iap.js` 의 **`var IAP_PUBLIC = false;`** 한 줄. `visible() = IAP_PUBLIC || 관리자 모드`. 출시 때 `true` 로 바꾸면 전체 공개 |
| **관리자 판정** | 기존 v79 관리자 모드 그대로 — **구단 로고 5연타** 또는 **`?admin=1`**(v94에서 추가, `boot()` 에서 `S.admin.on=true`). 상태는 `S.admin.on` 에 남아 새로고침 유지 |
| **보이는 곳** | ⑴ 헤더 `🛒 상점` 칩 ⑵ 비서실 `🛒 상점에서 해금` ⑶ **잠긴 비서 카드를 누르면** 상점의 그 비서 자리로(금색 포커스) ⑷ 잠금 표기가 `잠김` → `1,900원` |
| **안 보이는 곳** | 일반 모드에서는 위 4가지가 **전부 없음**. `DS.IAP.open()` 도 차단(토스트 `상점은 테스트 기간 동안 관리자 모드에서만 열립니다`) · 잠긴 비서 탭은 종전 토스트 그대로 |
| **자동 닫힘** | 관리자 모드를 끄면(5연타) 열려 있던 상점도 같이 닫힌다 |

### ② 상품표 — 한 표에서만 바뀐다 (`js/iap.js`)

| 상품 | id | 가격 | 효과 |
| --- | --- | --- | --- |
| 스페셜 비서 10명(단품) | `sec_yerin` … `sec_chaerin` | **1,900원 / 인** | `DS.SECRETARIES`(premium) 잠금 슬롯과 1:1 — 사면 `S.secretary.unlocked` 에 들어가고 바로 교체 가능 |
| 세이브 슬롯 2~5 | `slot_2` … `slot_5` | **1,900원 / 슬롯** | 1번 무료. 2~5번 키 `dot-soccer-v3-slot-N` 개방 |
| 감독 편의 패스 | `pass_coach` | **3,900원** | 친선·S매치·챌린지·타워 + 전력 6 이상 약한 리그 상대 `[⏭ 빠른 진행]`(실제 엔진 90분) · 전술 프리셋 **1 → 3칸** |
| 구단주 응원 팩(1회) | `owner_pack` | **1,900원** | 헤더 `👑 구단주` · 전용 엠블럼 `laurel`(월계관) · 전용 유니폼 색 `#d4af37`·`#0e5a49` · **지원금 3,000**(세이브당 1회) |
| 광고 제거 패스 | `pass_noads` | **3,900원** | 리그 3경기마다 5초 스킵 전면 광고 영구 제거(+`AndroidAds.setAdsRemoved(true)`) |

- **확률형 뽑기·가챠 없음** — 상점 머리에 `확정 상품만 판매합니다 · 확률형 뽑기 없음` 상시 표기.
- 비서 이름·역할·일러스트는 `DS.SECRETARIES` 에서 그대로 당겨 쓴다(별도 목록을 만들지 않는다).

### ③ 결제 브리지 (`Bridge` 한 곳)

| 경로 | 계약 |
| --- | --- |
| **Android WebView** | `window.AndroidBilling.purchase(sku)` → `'ok' / 'cancel' / 'fail' / JSON` — 비동기면 `window.DS_IAP_RESULT(ok, sku, token, err)` 콜백. 복원은 `AndroidBilling.restore()` → `[{sku, token}]` JSON |
| **TWA(Play)** | `navigator.getDigitalGoodsService('https://play.google.com/billing').listPurchases()` — 결제 시트는 Play 가 띄우고, 돌아오면 **[🔄 구매 복원]** 으로 확인 |
| **테스트** | 브리지가 없으면 테스트 결제 — 확인 시트에 `테스트 결제 · 실제로 청구되지 않습니다` 를 띄우고 0.55초 뒤 성공. 실제 청구 0 |
| **광고** | `window.AndroidAds.showInterstitial()` · `setAdsRemoved(true)` (없으면 무시) |

- **권한 저장은 세이브와 분리**: `localStorage['dot-soccer-iap-v1'] = {v:1, owns:{id:{at,src,token}}, ad:{n,shown,last}, log:[]}`.
  세이브 슬롯을 바꾸거나 `게임 초기화` 를 해도 **산 상품은 그대로**(비소모성 상품의 정석). 부팅·구매 때마다 `iapApply()` 가 세이브에 반영한다.

### ④ 상점 UI (`#m-iap` · `css/style.css` 끝)

- 에메랄드 나이트(v68) 감성: 다크 에메랄드 글래스 패널 + 골드 테두리 + 크림/라임 버튼. **100% 한국어**.
- 탭 3개 — `스페셜 비서`(10명 그리드 5×2) · `편의 · 패스`(패스 2종 카드 + 기능 3줄) · `구단 · 슬롯`(구단주 팩 + 슬롯 5줄).
- 844×390 에서 **10명이 스크롤 없이 한 화면**(본문 265px = 내용 265px) · 740×360·915×412 넘침 0 · 머리에 `보유 n` · 아래에 `[🔄 구매 복원]`.
- 결제 확인 시트(`.iap-confirm`) · Esc/✕ 닫기 · 관리자 모드 OFF 시 자동 닫힘.
- 클릭은 **`data-iap`** 로만 받는다(`data-act` 는 game.js 라우터가 먼저 먹는다).

### ⑤ 편의 기능 연결 (`js/game.js`)

| 기능 | 구현 |
| --- | --- |
| **빠른 진행** | `quickSimEligible(kind)` — 패스 보유 + (smatch·challenge·tower·hof·farewell **또는** 우리 전력 − 상대 ≥ 6인 리그). 로비 히어로(비관리자) `.lb-qs`, 경기 HUD `#m-qs`, `startMatch(kind,{quickSim:true})` → `adminSkipWhenReady()` 와 같은 엔진 스킵. **가짜 점수 아님**(골·평점·폼·결과서·승점 그대로) |
| **전술 프리셋 3칸** | `S.ctacSaves[3]`(1번은 기존 `S.ctacSave` 와 동기). `ctacSlotsHTML()` 이 `DS.IAP.presetSlots()` 만큼 그리고, 미보유면 `2·3 감독 편의 패스로 3칸` 잠금 줄 |
| **구단주 팩** | `S.iapOwner.grant` 로 1회만 지원금 3,000 · `DS.kitColorsFor(owner)`·`DS.emblemsFor(owner)` 로 창단식·구단 꾸미기에 전용 색 2종·월계관 추가(`DS.Art.drawEmblem` 에 `laurel` 신규) |
| **광고 훅** | `startMatch` 의 리그 분기에서 `DS.IAP.adDue('league')` → `adShow(cb)` 로 광고를 닫은 뒤 **같은 경기를 이어서** 시작(`opt.__adPassed` 로 재진입 1회). 3·6·9…번째 리그 경기 |
| **세이브 슬롯** | `ACTIVE_SLOT`(1~5, `localStorage['dot-soccer-active-slot']`) — `save()`·`load()` 가 **활성 슬롯 키**로만 오간다. 슬롯 전환은 포인터만 바꾸고 `save()` 잠금(`SAVE_LOCK`)으로 이탈 자동 저장이 덮어쓰지 않게 함. `게임 초기화` 는 활성 슬롯만 비운다 |

### ⑥ QA · 검증

`scripts/v94_check.py ver gate shop buy slots ad quick regress` — **147/147 PASS** (콘솔/페이지/HTTP 오류 0)
- **ver** 45 — 캐시 버스터 `?v=94&b=97` · sw 캐시 `dot-soccer-v94` · iap.js 프리캐시 · IAP_PUBLIC 한 줄 · 상품표/브리지/광고 구현 지점 · data.js `laurel` · CSS 클래스
- **gate** 15 — 일반 모드(칩 0 · `visible()` false · `open()` 차단 · 비서실 버튼 0 · 잠금 '잠김' · 잠긴 비서 탭 무반응) / `?admin=1` / 로고 5연타 / 관리자 OFF 시 자동 닫힘 · 헤더 넘침 0
- **shop** 21 — 3탭 · 비서 10명 1,900원 · 10명 한 화면(844×390) · 패스 3,900원×2 · 슬롯 5칸(4 잠금) · 구단주 팩 · 텍스트 넘침 0 · 이미지 10/10 · X/Esc 닫기 · 740×360
- **buy** 23 — 테스트 결제 확인 시트 → 권한 부여 → 세이브 해금 → 카드 보유 → 새로고침 유지 → 비서 교체 유지 · 구단주 팩 지원금 3,000(1회, 중복 0) · 전용 색/엠블럼 · 월계관 픽셀 · 패스 효과 · 복원 안내
- **slots** 12 — 잠긴 슬롯 차단 · 1번 무료 · 2번 구매 · 저장(49KB) · 메타 · 불러오기 후 금화/구단 복원 · 원래 슬롯 보존 · 활성 포인터
- **ad** 11 — 3·6번째만 발동 · FA컵 0 · 5초 잠금 → 건너뛰기 · 콜백 1회 · 실제 킥오프 흐름 · 패스 보유 시 0
- **quick** 8 — 패스 없음 차단 · 친선/타워/hof 가능·FA컵 불가 · 프리셋 3칸 · HUD 버튼 · 빠른 진행 90분 결과서 · 2번 칸 저장 · 넘침 0
- **regress** 12 — 비서실 상점 버튼/가격 · 탭 5종 전환 · **90분 완주(×3, 60초)** · `__DS_ERRS` 0 · 옛 세이브 `ctacSaves` 보정 · 콘솔/HTTP 오류 0
- **라이브** — `https://hojin8811-dev.github.io/Dot-soccer/?v=94&b=97` (커밋 `4196b1c` · Pages **built** · `urllib` md5 6/6 일치: `index.html` `js/iap.js` `js/game.js` `js/data.js` `css/style.css` `sw.js` · 라이브 실기: 일반 모드 상점 0 → `?admin=1` 상점 10명 → 테스트 결제(윤세라) → 해금·교체 → 전면 광고 5초 → 오류 0 · `preview/v94/v94-live-normal.png` · `v94-live-shop.png` · `v94-live-purchased.png`)
- **한 줄 스위치** — `js/iap.js` `IAP_PUBLIC`(상점 공개) · `IAP_TEST`(테스트 결제) · `AD_ON`(전면 광고 훅, `false` 면 광고 0)
- **캡처** `preview/v94/` — `v94-lobby-normal-844x390` · `v94-lobby-admin-844x390` · `v94-shop-secretary|pass|club-844x390` · `v94-shop-confirm` · `v94-shop-owned` · `v94-shop-740x360` · `v94-shop-915x412` · `v94-ad-5s` · `v94-ad-kickoff` · `v94-quick-button` · `v94-quick-result` · `v94-quick-presets` · `v94-secretary-room` · `v94-owner-badge` · `v94-regress-result`

**바뀐 파일** — `js/iap.js`(신규) · `js/game.js`(노출·편의·슬롯·광고 연결) · `js/data.js`(구단주 전용 색·엠블럼·`laurel` 드로잉) ·
`index.html`(오버레이 2개 + iap.js + `?v=94&b=97`) · `css/style.css`(상점·광고·프리셋 슬롯) · `sw.js`(캐시 v94 · iap.js 프리캐시) ·
`manifest.webmanifest` · `scripts/v94_check.py`(신규) · `preview/v94/` · `README.md` · `HANDOFF.md`

## 2-59. v91 — 창단식 위자드 + 골 도파민 연출 (`?v=91&b=94`, 2026-12-05)

호진님 요청 원문 — *"창단, 연출강화 쭉쭉 이어나가"* (키링 리뷰의 **창단 위자드** + **골 도파민 연출 강화** 두 가지를 한 버전에).

### ① 창단식 위자드 — 새 게임은 내 구단을 정하고 시작한다

| 구분 | 내용 |
| --- | --- |
| **진입** | `secTutMaybeStart()` — 새 구단(`S.secretary.found !== true`)이면 첫 브리핑(0.62초) **전에** `secFoundOpen()` 이 먼저 뜨다. 이미 경기를 치렀거나 구단명·유니폼·엠블럼을 바꾼 세이브는 `clubFounded()` 가 `found=true` 로 보고 건너뛴다(옛 세이브는 `load()`·`secState()` 가 보정) |
| **무대** | `#m-sec` 무드 **`f`** — `secPanelCls()/secPanelLabel()` 로 패널 클래스·aria 를 무드별로 고른다. 패널 **600×315**(left 20 · top 16), 전신 한하늘은 오른쪽 670~814px 그대로(겹침 0) |
| **구단명** | 직접 입력(`maxlength 12`) + **추천 4칩**(꼬마일레븐 FC · 번개 유나이티드 · 에메랄드 FC · 하늘바람 FC) 원탭 → 입력칸·미리보기 동시 반영. 2자 미만은 저장 거부 + 안내. 엔터(IME 조합 중 제외)로도 창단 완료 |
| **유니폼·엠블럼** | 기존 재료 그대로 — `DS.KIT_COLORS` 10색(셔츠·반바지), `DS.EMBLEMS` 8종. 고를 때마다 오른쪽 **MY CLUB 카드**(`DS.Art.drawEmblem` 92×104 + 이름 + 홈 유니폼 칩)가 **실시간**으로 다시 그려진다. 입력 중 포커스가 끊기지 않게 `fdPaint()` 는 미리보기·선택 표시만 갱신(HTML 재생성 없음) |
| **완료** | `[창단 완료]` → `S.club`(이름·엠블럼·kit shirt/shorts/trim) 즉시 반영 + `S.dex` 도감 기록 + `secretary.found = true` + `save()` → **같은 무대에서 첫 브리핑 1단계**로 이어진다(퇴장·재등장 없음). `[나중에]` 는 기본 구단 유지 |
| **CSS** | `.sec--f` 스크림·패널 · `.fdw-*`(칩·스와치·엠블럼·MY CLUB 카드) — 기존 `.fd-row`(포메이션 표)와 이름이 겹치지 않게 `fdw-` 접두사. `@media (max-width:800px), (max-height:375px)` 에서 패널 548px·전신 141px 로 740×360 겹침 0 |

### ② 골 도파민 연출 — 득점이 '터진다' (`js/match.js`)

| 구분 | 내용 |
| --- | --- |
| **2단 카메라 쉐이크** | `goalImpactFx()` — `kickCam(7.6, 0.20, rot)` 강한 첫 타격 + 0.10초 뒤 잔진동(`goalShakeQ`, 3.6/0.26) + 약한 화면 회전(`shake.rot`, 최대 0.7도). 실점은 5.4/2.6 으로 약하게 |
| **임팩트 암전/비네트** | `drawGoalVig()` — 0.06초 화이트 플래시 → 0.15초 암전(0.46) → 팀 컬러 비네트(0.62)로 번지며 사라짐. 실점은 붉은 계열 |
| **임팩트 정지 + 슬로모션** | `goalFreeze` 0.075초(×1) 동안 `step()` 정지, `slowmo = {t:1.05, k:0.24}` — v90(0.92초·0.30)보다 진하고 길다. 배속이 높으면 `Math.sqrt(speed)` 로 길이를 줄여 템포 유지 |
| **GOAL!! 아케이드 팝업** | `drawGoalPop()` — 화면 중앙(캔버스 W×H 기준)에 회전 광선 12발 · 사선 리본 판 · 색수차 사본(빨강/시안) · 두꺼운 외곽선 + 크림→골드 그라데이션 텍스트 · 아래에 `1 : 0 · 득점자`. 0.10초 팝(1.95배→1배 오버슈트) → 유지 → 0.30초 떠오르며 소멸. **실점은 `실점` + 회색빨강**으로 구분 |
| **폭죽·컨페티** | `goalFireworks()` 화면 고정 폭죽 5발(26입자) + 좌우 2발, 피치 컨페티 34(득점자)·8(동료) — 우리 골 158발·컨페티 58 / 실점 24발·19 로 muted. `goalFire` 는 스크린 px 물리(중력·감쇠·꼬리)로 `updateGoalFire(realDt)` |
| **웹툰 카드 순서** | v62 카드가 골 즉시 화면을 덮어 팝업이 안 보이던 문제 — `goalCardPend = 0.88` 로 **팝업이 끝난 뒤** 카드를 띄운다(`goalCardArgs`). 상단 중복 `GOAL!` 배너는 내린다(`clearBanner`) |
| **배속 템포** | `goalTempo() = max(1.8, 1.0×speed)` — ×1 1.8초(v90 그대로) · ×2/×3 실제 1초대. ×2/×3 에서는 초상화 GOAL 컷인(시뮬 정지 1.15초)을 생략하고 아케이드 팝업·웹툰 카드로 알린다 |
| **실점 구분** | 상황 pill `SIT.conceded = {label:'실점'}` — v90까지 실점도 `GOAL!` 로 떴다 |
| **방어** | `kickoffRelease()` 가 골 세리머니 중 `play.phase` 를 덮어쓰지 않게 가드(`if (play.phase === 'kickoff')`). `M.stop()`·`M.start()` 에서 팝업·폭죽·쉐이크 예약·카드 예약·`goalFxN` 리셋 |

**검증** — `scripts/v91_check.py ver found goal ui regress` **103/103 PASS**(창단식 25 · 골 26 · UI 6 · 회귀 14 · ver 32, 콘솔/페이지/HTTP 오류 0)
· 844×390/740×360 캡처 `preview/v91/`(창단식·픽·완료 후·골 팝업·실점·웹툰 카드) · v90 회귀(비서 11명·브리핑 5단계·비서실·구단 꾸미기·은퇴 33세·이적시장 창·컨디션 -8~-12·골인 depth 4.5).

## 2-58b. v90 — 기상캐스터 비서: 전신 무대(시안 A·B) + 세이브·정산 안전장치 5건 (`?v=90&b=93`, 2026-12-05)

* **전신 비서 무대** — `assets/secretaries/sec_haneul_full.webp`(420×1071) 를 오른쪽에 세우고(시안 A 368px · 시안 B 346px),
  스크림 좌 0.94 → 우 0.10. 등장 `translateX(100px)` 0.45초 · 퇴장 0.35초(`secCastOut`) 뒤 오버레이 해제.
  전신 컷이 없는 스페셜 10명은 `fullArt` 없이 초상화 액자로 대체.
* **시안 A(첫 브리핑)** — 512px 패널 5단계(인사·스쿼드·킥오프·컨디션·이적시장), `n / 5` 도트, 건너뛰기/이전/다음.
* **시안 B(경기 후·특별 이벤트 보고)** — 520px 카드, `특별 이벤트 · 대기` pill, 보고 행 + 나중에/확인/비서실.
* **안전장치 5건** — B-03 세이브 버전 완화(`typeof d.v !== 'number' || d.v < 3`) · B-02 점유율/xG 정규화 ·
  B-05 `matchMinuteOf` 추가시간 득점 · B-09 `autoLineup` null 슬롯 보정 · B-10/B-11 `moneySafe`·`save()` 실패 기록/토스트.
* 검증 `scripts/v90_check.py` 119/119 · 캡처 `preview/v90/`.

## 2-58. v89 — 구단 비서: 첫 브리핑 · 경기 후 보고 · 특별 이벤트 · 시즌 경제 미세 조정 (`?v=89&b=92`, 2026-12-05)

호진님 요청 원문 — *"현재 매니저가 처음 시작시 듀튜리얼. 감독님께 설명하듯이. 그리고 경기 끝나고 메인 들리면 보고,
특별이벤트도 보고 처음 매너저는 약간 덜 꾸미고 수수한 나중에 매니저로 과금 넣게"* · *"그럼 매니저 말고 비서로 하자ㅋㅋ"*.
전술을 짜는 **매니저**와 별개로, 감독 곁에서 보고·안내를 맡는 **구단 비서**를 넣었다.

### ① 비서 데이터 (`js/data.js`)

`DS.SECRETARIES` — 11명. 기본 비서만 무료·수수하고, 나머지 10명은 잠금(과금 자리).

| id | 이름 | 직함 | 등급 | 아트 | 비고 |
| --- | --- | --- | --- | --- | --- |
| `sec_haneul` | 한하늘 | 구단 비서 | 기본(무료) | `assets/secretaries/sec_haneul.webp` (v89 신규 생성) | 수수하고 단정한 신입 — 처음 감독님을 모신다 |
| `sec_yerin` | 서예린 | 수석 비서 | 스페셜 | `sp_01` | 보고를 한 장으로 정리 |
| `sec_yunseul` | 나윤슬 | 응원단장 | 스페셜 | `sp_02` | 관중석 목소리 |
| `sec_sera` | 윤세라 | 데이터 분석관 | 스페셜 | `sp_03` | 상대 지표 분석 |
| `sec_ideon` | 강이든 | 트레이닝 코치 | 스페셜 | `sp_04` | 훈련 강도 |
| `sec_jua` | 백주아 | 미디어 담당 | 스페셜 | `sp_05` | 인터뷰·기자회견 |
| `sec_hayun` | 도하윤 | 스카우트 | 스페셜 | `sp_06` | 매물 발굴 |
| `sec_somi` | 임소미 | 전술 보조 | 스페셜 | `sp_07` | 전술판 |
| `sec_harin` | 유하린 | 의전 비서 | 스페셜 | `sp_08` | 회장실 일정 |
| `sec_segyeong` | 문세경 | 메디컬 트레이너 | 스페셜 | `sp_09` | **fx `{rest:1}` — 무료 휴식 +1** |
| `sec_chaerin` | 채린 | 명예·시상 담당 | 스페셜 | `sp_10` | 트로피·기록 |

- 각 항목: `{id, name, role, tier, premium, price, art, tag, hello, line, fx}` — `line`은 보고 카드 하단 전용 대사, `fx`는 선택 시 보너스(지금은 `rest`만 적용).
- `DS.secretaryOf(id)` · `DS.secretaryIndex(id)` · `DS.secretaryFx(sec)` · `DS.SECRETARY_DEFAULT = 'sec_haneul'`.
- 스페셜 일러스트 10장은 v88 커밋 `8e99fc4`(`assets/secretaries/sp_01~10`, 512² WebP 40~78KB)를 그대로 쓰고, 기본 비서만 새로 그려 `sec_haneul.webp`(38KB)로 넣었다.

### ② 상태 (`js/game.js`)

```
S.secretary = {
  id: 'sec_haneul',            // 지금 모시는 비서
  unlocked: ['sec_haneul'],    // 해금 목록(기본은 항상 포함)
  tut: { done, step, runs },   // 첫 브리핑 진행(완료·다시 보기 횟수)
  brief: -1,                   // 마지막으로 띄운 경기 보고 라운드(중복 방지)
  hide: -1                     // 홈 한 줄 배너 닫기(라운드)
}
```
- `defaultState()`가 새로 만들고, `load()`가 옛 세이브를 보정한다 — **이미 경기를 치른 구단은 `tut.done = true`** 로 접어 첫 브리핑이 다시 뜨지 않는다.
- 잠긴 비서를 누르면 토스트로 거부하고 기본 비서를 유지. 관리자 모드에서 **[🔧 전체 해금]** → 바로 교체(검수·시연용).

### ③ 첫 시작 브리핑 — "감독님께 설명하듯이"

- 새 게임 부팅(`boot` → `secTutMaybeStart`) 또는 `reset`(처음부터 다시) 뒤 **0.6초** 뒤, 기본 비서가 말풍선 카드로 5단계를 설명한다.
  ① 인사 ② 스쿼드·전술(적성·자동 배치) ③ 킥오프와 경기 중 지시 ④ 컨디션·휴식(게이트 40 · 무료 휴식 +4 · 드링크 1,200) ⑤ 이적시장 개장 기간(여름 1~4R · 겨울 19~22R).
- 모든 단계가 **"감독님"** 호칭, 수치는 코드 상수(`COND_GATE`·`restGainNow()`·`DRINK_PRICE`·`MKT_WINDOWS`)에서 읽어 문구가 밸런스와 어긋나지 않는다.
- [건너뛰기] [이전] [다음/시작], 완료·건너뛰기 모두 `S.secretary.tut`에 저장. **비서실 → 첫 브리핑 다시 보기**로 언제든 재생.
- 기존 `? 가이드`(4단계·감독 도감)와 첫 경기 코치마크는 그대로 남아 있다.

### ④ 경기 후 보고 — "경기 끝나고 메인 들리면 보고"

- 결과서를 닫으면 `closeModal` → `setTab('home')` → **`secAfterMatch`**(240ms) → **비서 보고 카드**(320ms). 
- 카드: 직전 결과 한 줄(승/무/패 + 스코어) · 보고할 일 최대 3건 + **이적시장·컨디션 상태 두 줄** + **다음 상대**. 각 줄은 그 화면으로 바로 이동.
- 닫으면 홈 상단에 **한 줄 배너**(높이 30px · `#screen-home.has-brief` → `.lobby` 높이 −33px)가 남고, 상단 **[비서] 칩**에 빨간 배지.
- 같은 라운드에 두 번 띄우지 않는다(`S.secretary.brief`). 배너 ✕는 그 라운드만 숨긴다.
- 대기 중인 **라커룸 이벤트**는 비서 보고 [확인] 뒤에 이어서 열린다(`secEventAfterBrief`) — 보고 → 선택 흐름.
- 새 시즌이 시작되면 지난 시즌 결과는 배너에서 내린다(`lastReport.season !== S.season`).

### ⑤ 특별 이벤트 보고 — "특별이벤트도 보고"

`secNotices()`가 한곳에서 모은다: 🎉 라커룸 이벤트 · 📨 편지 · 🫀 컨디션 경고(<55) · ⏳ 이적시장 마감 D-2 이내 / 🔒 마감 · 🎖 은퇴 제안 대상 · 🎓 유소년 졸업 결정 · 🏛 보드진 목표 달성.
배너·보고 카드·비서실 시트·상단 배지가 같은 재료를 쓴다. 이벤트가 있으면 배너 문구가 **"감독님, 보고드릴 일이 있습니다 — {이벤트}"**.

### ⑥ 시즌 경제 미세 조정 (같은 성적 −10,000)

| 항목 | v88 | v89 |
| --- | --- | --- |
| 보드 목표 순위 보상 | 4,000 | **2,600** |
| 보드 목표 2번째(1부 컵/득점 · 2부 컵/득점) | 3,000 / 2,600 · 2,200 | **2,200 / 1,700 · 1,500** |
| U-18 우승 · 상위권 · 득점왕 | 8,000 · 4,000 · 2,000 | **4,400 · 2,200 · 1,200** |
| 1부 시즌 상금 | 16,000(우승 +6,000) ~ 2,400 | **9,000(우승 +3,400) ~ 1,800** (1위 12,400 · 4위 7,900) |
| 2부 시즌 상금 | 8,800 ~ 1,300 | **4,700 ~ 900** |

- 시상식·주급·유소년 코칭·경기 수입은 건드리지 않았다(라운드마다의 체감 유지).
- **같은 성적 측정**: v88 시즌 종료 상태(1부 4위 · 보드 2/2 · U-18 2위 · 시상식 2,850)에서 `newSeason()`만 v89로 → **27,750 → 17,750 (−10,000)** → 시즌 증감 **36,068 → 26,068**.
- 새 시즌 표본: 7위·보드 1/2 → 20,658(v88 구조 27,458) · 6위·보드 1/2·시상식 0 → 17,338(v88 구조 25,238). 보드 순위 목표를 놓치면 인하분 1,400이 걸리지 않아 폭이 작다.
- 원자료: `work/out/rec88_v89.jsonl` · `state88_v89.json` · `news88_v89.json` · `rec88_v89b.jsonl` · `news88_v89b.json` · `work/v89_ref.py`.

### ⑦ 화면 · 검증

- `#m-sec` 오버레이(카드 최대 94vh · 내부 스크롤) — 844×390에서 보고 카드 548×247, 첫 브리핑 600×136, 740×360에서도 화면 안.
- 홈 배너 30px + `.lobby` 높이 −33px → 844×390 스크롤 0 · 킥오프 버튼·미니 버튼 전부 보임(좌표 검증).
- `scripts/v89_check.py ver sec tut brief event econ ui regress` — **90/90 PASS**, 콘솔/페이지/HTTP 오류 0.
- 참고: `scripts/v88_check.py`의 `ver`·`econ` 모드는 v88 버전 문자열·v88 경제 상수를 그대로 검사하므로 v89 트리에서는 실패하는 것이 정상이다(회귀는 `v89_check.py regress`가 본다). 과거 버전 검수 기록은 `work/v88_balance_result.md`·`work/v87_balance_report.md`.
- `scripts/v89_check.py live` — **4/4** · 라이브 md5 **10/10 일치**(index.html · game.js · data.js · match.js · style.css · sw.js · manifest · sec_haneul.webp · sp_01 · sp_09) · 라이브 첫 브리핑·비서 11명 확인 (`preview/v89/v89-live-tutorial.png` · `v89-live-home.png`).
- 회귀: 컨디션 −8~−12(12회) · 이적시장 1·4·19·22R 개장 / 5·23R 마감 · 은퇴 33세 포함·32세 0시즌 제외.
- 캡처: `preview/v89/` (첫 브리핑 · 경기 후 보고 · 홈 배너 · 비서실 · 이벤트 배너 · 저컨디션 홈 · 라이브).

---

## 2-57. v88 — 전체 밸런스 패치: 전력 산정 대칭 · 컨디션 · 30대 노화 · AI 성장 · 경제 (`?v=88&b=91`, 2026-12-04)

`work/v87_balance_report.md`(실엔진 풀시즌 · 엔진 벤치 · 전력 A/B · 코드 정적 감사) 진단 → 호진님 승인
*"P0·P1·P2 전체 권장안으로 v88 밸런스 패치를 적용해 주세요."* 대로 세 묶음을 한 버전에 넣었다.
진단의 한 줄 결론은 **"경제도 컨디션도 아니라 전력 산정이 최상위 원인"** — 우리 팀만 `teamPower()`(적성·정포지션·롤·케미·감독)로,
AI는 `squadRawAvg`(보정 없음)로 엔진에 들어가 매 경기 **+12~13**의 무상 이득이 났다.

### ① P0 — 전력 산정 대칭 + 표시 스케일 통일

| 구분 | v87 | v88 |
| --- | --- | --- |
| `cfg.awayPower` | `prep.power` = `squadRawAvg(상대)` (보정 없음) | **`squadPower(awayPlayers, awayFormation)`** — 적성·정포지션·키포지션·롤 (우리 `teamPower()`와 같은 잣대) |
| PvP | 스냅샷 `power` | 그대로(상대 스냅샷 `power` = 그 구단 `teamPower` → 양쪽 대칭) |
| 화면 상대 전력 | `team.strength`(= 평균 OVR) | **`effPowOf(team) = strength + 8`** (`AI_EFF_BONUS`) — 원정 스쿼드 실전 전력 − 평균 OVR **실측 39팀 7.7~8.6 · 평균 8.13** |
| 시뮬·xG·순위 비교 | raw | `strengthOf` · `nextOppStrength` · `xgAgainst` · `effPow` 계열도 같은 자 |

- 검증(`v88_check power`): 전 구단 `qaCfg`에서 **엔진 awayPower == squadPower(오차 0, 39팀)** · 표시 vs 엔진 **평균 오차 0.42** · 같은 세이브 1부 최약체 gap **+14.7 → +6.3**.
- 로비 VS 카드: `꼬마일레븐 FC 전력 72 vs 산청 전력 65` — 엔진 72 vs 65.7.

### ② P1 — 컨디션 · 30대 노화 · AI 성장

| 항목 | v87 | v88 |
| --- | --- | --- |
| 컨디션 드링크 | 600 | **1,200** (`DRINK_PRICE`) |
| 무료 휴식 | +7 (라운드당 1회) | **+4** — 게이트를 자동으로 넘겨주지 않음 |
| 킥오프 게이트 | 25 | **40** |
| 폼 계수 하한 | 0.84 | **0.78** (`match.js formOf`) |
| 30~34세 노화 | 스피드 -1 / 파워 -1~2(확률) / 32~34 스피드 랜덤 -2 | **스피드·파워 각 -1 고정** (OVR **-4**) |
| 35세+ 노화 | 스피드 -2 · 파워 -1~2 | **각 -2** (OVR **-8**, 최악 -10 → -8) |
| 지구력·몸싸움 확률(30~34) | 0.6 / 0.3 | **0.35 / 0.15** |
| AI 성장 격차 보정 | 5점 초과분 5당 +1, **최대 +3** | **3당 +1, 최대 +6** (`lgGrowBoost(gap, prevDiv, stars, smash)`) |
| 우리 리그 상위 8팀 성장 | `min(2, boost)` | **`min(5, boost)`** → 총 **최대 +6** |

- 소프트락 방지: 컨디션 < 40 **이면서 드링크를 살 돈도 없을 때만** 무료 휴식이 게이트를 넘길 만큼(+게이트+2) 회복한다. 돈이 있으면 +4만.
- 검증(`v88_check cond aging aigrow`): 30 + 휴식 → 34(게이트 미달) · 드링크 1,200 차감 · 모달 `게이트 40 · 1,200` · 30~34 **OVR -4 고정** · 35+ **-8 고정** · 격차 8→+1 / 11→+2 / 20→+5 / 26+→+6 · 상위 8팀 `2,6,6,6,6,6,6,4`.

### ③ P2 — 경제 · 유소년

| 항목 | v87 | v88 | 실측 |
| --- | --- | --- | --- |
| 주급 | OVR^3.1 곡선 | **OVR 70+ ×1.5** (`DS.WAGE_TOP_MULT`) | 69 → 100 · 70 → 160 · 80 → 240 · 1군 18명 1,330 → **1,590/라운드** |
| 1부 시즌 상금 | 1위 35,000(26,000+9,000) ~ 20위 3,800 | **1위 22,000(16,000+6,000) ~ 20위 2,400** | |
| 2부 시즌 상금 | 1위 14,000 ~ 20위 2,000 | **1위 8,800 ~ 20위 1,300** | |
| 시상식 일시금 | 득점왕 2,500 · 도움 1,800 · MVP 4,000 · 베스트11 600 (전관왕 14,900) | **1,000 · 700 · 1,600 · 250 (전관왕 6,050)** | 팬 보상은 그대로 |
| 유소년 코칭 | 420 (+레벨당 90) | **900 (+90)** | |
| 유소년 잠재 | 79~92 (은68/금27/레전드5%) | **그대로 유지** — 호진님 확정 *"유소년에서 레전드까진 나와야 하는데"* | 300명 잠재 79~92 · 레전드 5.0% |
| 유소년 시작 OVR | 인테이크 55~62 | **인테이크·미육성 승격 55~62** (`DS.capYouthStartOvr`) — 코칭으로 키운 유망주는 성장 그대로 인정 | 300명 55~62(평균 59.1) |

### ④ 패치 전후 시즌 시뮬레이션 (같은 세이브 · 같은 정책 · 같은 경로)

세이브 `work/out/state_s1.json`(S3 1부 개막 · 전력 80 · 자금 171,326) · 정책 `reasonable`(컨디션 62 미만 드링크) · `admin.skip` → 90분 엔진 → `finishMatch` 결산 · 38R + FA컵.

| 지표 | v87 | v88 |
| --- | --- | --- |
| 1부 성적 | 24승 9무 5패 · **81점 · 1위** | 20승 10무 8패 · **70점 · 4위** |
| 득실 / xG | 64:15 · 1.79:0.47 | 52:26 · 1.34:0.80 |
| 2부 표본(24~25R) | 18승 5무 2패 · **2.36 승점/경기** · 54:6 | 15승 8무 1패 · **2.21 승점/경기** · 34:8 |
| 경기 수입 / 주급 / 드링크 | 100,052 / 55,130 / 13,200 | 95,958 / 67,240 / 25,200 |
| 경기 순액(43경기) | +31,722 (+738/경기) | **+3,518 (+84/경기)** |
| 시즌 전환 일시금 | +54,300 (상금 35,000 · 시상식 8,300 · 보드 7,000 · U-18 4,000) | **+27,750** (상금 13,900 · 시상식 2,850 · 보드 7,000 · U-18 4,000) |
| **시즌 총 증감** | **+94,422** (171,326 → 265,748) | **+36,068** (171,326 → 207,394) |
| 2부 26경기 순액 | +17,079 | +9,669 |

> 진단서의 목표(+5.5만 → +1~1.5만)까지는 못 미쳤다 — 남은 일시금은 **보드 목표 7,000 + U-18 4,000 + 상금 13,900**. 여기서 더 줄이려면 이 셋 중 무엇을 줄일지 정해야 한다.

### ⑤ 검증 · 배포

- `scripts/v88_check.py` — `ver power cond aging aigrow econ youth regress` 전 항목 PASS · 콘솔/페이지/HTTP 오류 0 · 스크린샷 `preview/v88/`.
- v87 회귀: 은퇴 33세요건 · 이적시장 1~4R/19~22R 개장·마감 · 경기 후 컨디션 -8~-12 · 리그 1경기 실제 진행(결과서 도착).
- 버전: `?v=88&b=91` · sw 캐시 `dot-soccer-v88-20261204` · manifest v88 · index 12곳 일괄.
- 배포: 커밋 `548b306` → GitHub Pages 빌드 완료 · 라이브 md5 **6/6 일치**(js/game.js · js/data.js · js/match.js · css/style.css · index.html · sw.js) · 라이브 상수 `AI_EFF_BONUS 8 · 게이트 40 · 드링크 1,200 · 1부 상금 22,000 · 유소년 900` 확인 · `v88_check live` 36/36.

---

## 2-56. v87 — 은퇴 33세 · 이적시장 개장 기간 · 컨디션 밸런스 (`?v=87&b=90`, 2026-12-04)

호진님 세 지시를 한 버전에 묶었다 —
*"33세 넘으면 은퇴제시할수 있게해줘. 그러면서 코치로 영입이나 처음 배치된 선수는 연차빼줘야지"* /
*"이적시장도 매경기후 열리는게 아니라 진짜처럼?"* → *"응 1ㅡ4라운드 동안 한번열리게"* /
*"컨디션이 생각보다 안떨어져"* → 개선안 승인 *"응"*.

### ① 은퇴 제시 — 33세 이상은 연차 무관 (`retireCandidates()`)

| 구분 | 종전 | v87 |
| --- | --- | --- |
| 후보 조건 | `(p.age||0) >= 32` 또는 (`years >= 5` && `age >= 30`) | **`(p.age||0) >= 33`** 또는 (`years >= 5` && `age >= 30`) |
| 영입·초기 배치(0시즌) 선수 | 32세면 은퇴 가능 | **33세부터 은퇴 가능**(32세는 제외) |
| 30~32세 프랜차이즈 | 5시즌 이상이면 가능 | 그대로 |
| 안내 문구 | `32세 이상` (9637·9684·10548행) | **`33세 이상`** (3곳 전부) |

검증(v87_check `retire`): 33세 0시즌 **포함** · 34세 0시즌 포함 · 32세 0시즌 **제외** · 32세 5시즌 포함 · 30세 5시즌 포함 · 30세 2시즌 제외.
33세·0시즌 선수를 `G.v80.retire(id, 'scout')` 로 실제 은퇴시켜 **선수단 제외 + 수석 스카우터 전직**까지 확인. 후보 줄에는 `33세 · 0시즌` 이 그대로 보인다.

### ② 이적시장 개장 기간 — 여름 1~4R · 겨울 19~22R (`MKT_WINDOWS` · `mktWindow()` · `ensureMarket()`)

| 기간 | 라운드 | 상태 |
| --- | --- | --- |
| 여름(개막) 이적시장 | **1~4R** | 🔓 개장 |
| 시즌 중 | 5~18R | 🔒 마감 |
| 겨울(중반) 이적시장 | **19~22R** | 🔓 개장 |
| 시즌 막바지 | 23~38R · 시즌 종료 | 🔒 마감 → 다음 시즌 여름 1R |

- 라운드 번호는 **화면에 보이는 '지금 치르는 라운드'**(`mktCurRound()` = `S.round + 1`, 시즌 종료면 39) 기준 — 개막 R1부터 창이 열려 있다.
- **매물은 창 단위로 한 번만** — `S.transfer.window` 에 `시즌_여름` / `시즌_겨울` 을 적고, 같은 창 안에서는 라운드가 바뀌어도 8명 그대로(`ensureMarket`). 창이 바뀔 때만 새로 만든다(`DS.makeMarketListings(MKT_SIZE, 시즌*1000 + from*13 + 7)`).
- **내 매물 매각도 개장 중에만** — `marketRoundTick()` 이 리그 라운드 종료(`finishMatch`)마다 55% 판정. 마감 기간에는 아예 돌지 않는다.
- **잠금** — 마감에는 영입(`doSignListing`) · 협상(`doNegotiate`) · 내놓기(`doListPlayer`) · 지금 갱신(`mktrefresh`)이 토스트와 함께 막히고, 버튼은 `disabled`. **즉시 방출(`doSellNow`)·스쿼드 관리·유소년 훈련은 그대로** 둔다(호진님 요청 범위).
- **UI** — 카드 헤드 `[개장]/[마감]` 칩(`.mkt-state`) · `mktTimerHTML()` 이 개장이면 `여름 이적시장 1~4R · 이번 창 매물 n/8명 · 마감까지 N라운드`, 마감이면 `🔒 이적시장 마감 · 겨울 이적시장 19R 개장 · D-N라운드`(시즌 막바지는 `다음 시즌 여름 이적시장 1R 개장`). 로비 [이적시장] 타일도 `🔓 여름 이적시장 1~4R 개장` / `🔒 마감 · 겨울 이적시장 19R 개장`.
- 새 시즌 전환(`endSeason`)에서 `S.transfer.window = ''` 로 비우고 `ensureMarket()` — 개막과 동시에 여름 창이 열린다.

검증(v87_check `market`): R1·R4 개장 / R5·R18 마감 / R19·R22 개장 / R23·R38·시즌 종료 마감 · 1~4R 매물 id 동일 · R5 동결 · R19 새 매물 · 마감 버튼 4종 잠금과 클릭 0건 · 개장 영입(선수단 +1 · 자금 -5,950) · 마감엔 내 매물 유지, 개장엔 매각.

### ③ 컨디션 밸런스 — 경기당 순 -8~-12 (`finishMatch` · `DS.FACILITIES.medical`)

| 항목 | 종전 | v87 |
| --- | --- | --- |
| 경기 소모 | `U.irange(6, 10)` | **`U.irange(12, 16)`** |
| 메디컬룸 Lv.2 회복 | `lv * 7` = **+14** | **`lv * 2` = +4** |
| 경기당 순변화 | **+4~+8(오히려 상승)** | **-8~-12** |
| 안내 문구 | `경기 1회당 -6~10 · 회복 +14` | **`경기 1회당 -12~16 · 메디컬룸 회복 +4 (경기당 순 -8~-12)`** |

무료 휴식 `+7`(라운드 1회) · 드링크 `+20`(600)은 그대로 — 평균 -9.9라 **3~4경기마다 관리가 실제로 필요**해진다(94 → 4경기 뒤 54).
컨디션 25 미만이면 `restGainNow()` 가 게이트를 넘기도록 보정하므로 진행이 막히지는 않는다.

### ④ 검증 — `scripts/v87_check.py`

```bash
python3 scripts/v87_check.py ver retire market cond smoke
python3 scripts/v87_check.py ver live
```

| 모드 | 확인 | 결과 |
| --- | --- | --- |
| `ver` | index 12곳 `v=87&b=90` · sw `dot-soccer-v87-20261204` · manifest · 제목 · README/HANDOFF · `>= 33`·`MKT_WINDOWS`·`mktWindowKey`·`marketRoundTick`·`mkt-state`·`irange(12, 16)`·`lv * 2` | 15 PASS |
| `retire` | 후보 6케이스 · 33세 문구 · 32세 잔재 0 · 33세 0시즌 은퇴식→스카우터 · 카드 버튼 | 12 PASS |
| `market` | 창 8케이스 · 시즌 종료 · 창 단위 매물 유지/교체 · 창당 1회 생성 · 마감 배지·잠금·클릭 0건 · 개장 영입 · 매각 tick · 로비 타일 · 새 시즌 개장 | 34 PASS |
| `cond` | 메디컬룸 +4 · 20경기 -8~-12 · 평균 -10 · 4경기 뒤 54 · 안내 문구 | 6 PASS |
| `smoke` | 리그 R4 실제 진행(`skipToEnd`) → 결과서 · 라운드 4 · R5 마감 | 6 PASS |
| 합계 | 하네스 오류 0 포함 | **74/74 PASS** |
| `live` | `js/game.js`·`js/data.js`·`css/style.css`·`index.html`·`sw.js` md5 5/5 · 라이브 훅 동작 | PASS |

스크린샷 `preview/v87/` — `v87-market-open-844x390.png` · `v87-market-closed-844x390.png` · `v87-retire-33-844x390.png` · `v87-retire-empty-844x390.png` · `v87-condition-844x390.png` · `v87-smoke-report-844x390.png` · `v87-live-home.png`.

**배포(2026-12-04)** — 커밋 **`c8ad7da`**(본편) → **`fb4fc08`**(라이브 캡처) → GitHub Pages 빌드 완료.
`scripts/v87_check.py live` **9/9 PASS** — `js/game.js` `7c3dabe1` · `js/data.js` `5a6e67c6` · `css/style.css` `a3b8608f` · `index.html` `15fdee9a` · `sw.js` `79fdc6e0` **md5 5/5 일치**,
라이브에서 `DS.game.market()` / `marketTick()` 훅 · 33세 은퇴 후보 · 메디컬룸 +4 동작 확인. 라이브 화면 `preview/v87/v87-live-home.png`(로비 [이적시장] 타일 `🔒 마감 · 겨울 이적시장 19R …`).

### ⑤ QA 훅 · 주의

- `DS.game.market()` — `{ open, window, cur, key, stored, listings, myListings, ids, next, nextLabel, short }` (호출 시 `ensureMarket()` 1회).
- `DS.game.marketTick()` — `marketRoundTick()` 그대로. `DS.game.retireList()` 는 기존 훅.
- 옛 세이브의 `S.transfer` 에는 `window` 가 없으므로 **다음 개장 창에서 자동으로 새로 만들어진다**(마감 중에는 예전 매물이 잠긴 채 남는다).
- 매물 생성은 `DS.makePlayer` 안의 `Math.random` 을 쓰므로 같은 창이라도 **재생성하면 선수가 달라진다** — 그래서 창 안에서는 절대 다시 만들지 않는다(`t.window` 비교).
- 컨디션 소모를 키운 만큼 `COND_GATE(25)` · `REST_GAIN(7)` · 드링크 600 은 손대지 않았다.

---

## 2-55. v86 — 팀컬러별 골킥: 하프라인 롱 골킥 vs 짧은 후방 빌드업 (`?v=86&b=89`, 2026-12-04)

### ① 왜 — 유저 지시

호진님: *"골킥으로 한번에 중앙선까지 가는게 없네"* / *"그것도 팀컬러 아냐?"* / *"티키타카, 점유율, 빌드업 아닌이상?"*
추가 지시: *"그렇다고 무조건 짧게, 길게 말고"* — 주력은 팀컬러대로, 반대 선택도 상황 따라 20~25% 섞는다(③-b).

골킥은 `js/match.js` 의 `doGoalKick()` + `executeSetpiece()` 안에서 늘 **같은 코드**로 처리됐다.
받을 선수를 `d ≤ 46`(골킥 지점에서 46월드) 로 자르고, 거리가 가까울수록(`-d*0.55`) · 수비수면(`+5`) 점수를 더 줬기 때문에
**항상 CB가 골문 앞에서 받는 짧은 땅볼**(실측 목표 y 102 · 13월드)이었다. 하프라인(y 60)까지 한 번에 가는 골킥은 없었다.

### ② 팀컬러 판별 — `goalKickProfile(side)`

경기 엔진이 이미 쓰고 있는 팀 정체성만 읽는다(새 규칙을 만들지 않았다).

| 근거 | 코드 | 점수 |
| --- | --- | --- |
| 전술 철학 티키타카 | `styleOf(side).key === 'tikitaka'` (`DS.TACTIC_STYLES`) | **+3** |
| 감독 3축 수비/압박 = ‘점유 조르기’ | `axesOf(side).press === 'possession'` (`DS.PRESS_STYLES`) | **+2** |
| 실제 짧은 패스 성향 | `style.shortBias ≥ 1.0` (전술+3축 합성값) | **+1** |
| 롱볼 억제 | `style.longBias ≤ −0.7` | **+1** |
| 직선 롱볼 | 철학·3축이 `direct` | **−3** |
| 롱볼 성향 강함 | `style.longBias ≥ 1.0` | **−1** |
| 덱의 빌드업 카드 | `cfg.deck` 에 `build`·`tikitaka`·`invert` **이면서** `shortBias ≥ 0.9` (확인용) | **+1** |
| 터치라인 지시 | 총공세 + 최대 압박 / 커스텀 전술 압박 75+ | **−1 / −1** |

**합계 ≥ `V86.buildScore`(3) → 짧은 골킥 팀**, 아니면 롱 골킥 팀. 판정 이유(`why`)와 점수를 `M.v86()` 으로 그대로 볼 수 있다.

- 기본 감독(`m01 김두식 · 균형 · 점유 조르기`)은 **2점 → 롱 골킥 팀**이다(철학이 균형이라 짧은 패스 성향이 0.44로 낮다).
- 티키타카(m04·m11…)나 하이브리드 3-2-4-1 + 점유 팀은 5~8점으로 **짧은 골킥 팀**.
- 덱 카드는 ‘이미 짧은 패스 팀’일 때만 +1 — 기본 덱(`build`·`tikitaka` 포함)만으로 모든 팀이 짧아지지 않게 했다.

### ③ 롱 골킥 — `v86LongGoalKick()` · `kickPass(..., {tx,ty,speed,arcH,meetT})`

| 항목 | 값 | 뜻 |
| --- | --- | --- |
| 낙하 지점 | 자기 골라인에서 **58 ± 7월드**(= 하프라인 60 부근, y 46~74) | 한 번에 중앙선 |
| 좌우 | 50 ± 9월드 | 골대 정면만 노리지 않게 |
| 발끝 속도 | **52월드/초** (일반 패스 상한 74 대신) | 55월드면 체공 약 1.0초 |
| 도착 높이 | **1.6월드** (`arcH = 1 + 2·(1.6−0.8)/(g·dur²)`) | 정점 z ≈ **10** · 화면 20~24px 포물선 |
| 리시버 | 미드필더(+8)·공격수(+6)·DM(+3) + 여유 공간 0.9 − 낙하지점 거리 1.15 + 제공권 | 하프라인 부근 경합 |
| 리시버 달리기 | `throughRun` 2.4초 | 낙하 지점으로 이동 |
| 공중 차단 면제 | `ball.v86gk && z > 2.6` 이면 지상 인터셉트 판정 제외 | 머리 위로 지나가는 공을 발로 걷어차지 않는다 |

실측(844×390 · v86_check `long`): 홈 골킥 **y 113.8 → 58.0 · 거리 56.3 · 체공 1.08초 · z 정점 10.37**,
원정 골킥 **y 6.2 → 61.2 · 55.3 · 1.06초 · z 정점 10.04**. 이전에는 목표 y 102(13월드) 땅볼이었다.

### ③-b 무조건 한쪽으로만 차지 않는다 — 혼합 비중 (`v86DecideWay`)

호진님 추가 지시: *"그렇다고 무조건 짧게, 길게 말고"* — 주력 스타일을 뚜렷하게 가져가되 반대 선택도 상황에 따라 섞는다.

| 팀 | 주력 | 반대(섞임) | 조건 |
| --- | --- | --- | --- |
| 빌드업(짧게) | 짧은 골킥 **75~78%** | 롱 **22~26%** | 상대 압박이 거세거나(`hotPressR` 24 안에 2명+) 전방이 열렸으면(`openFront` 13+) **26%**, 잔잔하면 **15%** |
| 그 외(길게) | 롱 골킥 **73~75%** | 짧게 **20~25%** | 수비수 주변이 완전히 비었으면(`openShort` 9+) **25%**, 아니면 **18%** |
| 갇힌 빌드업 | — | — | 공 주변 26 안에 상대 3명+ 이고 짧은 후보가 전부 막히면 **탈출 롱킥(100%)** |

- 방향은 `doGoalKick()` 에서 한 번 정해 `play.setpiece.v86` 에 실어 두고, 대형·해설·킥이 같은 방향을 쓴다.
- 실측(v86_check `mix`, 각 48회): 빌드업 팀 **짧게 75% · 롱 25%**, 롱볼 팀 **롱 73% · 짧게 27%**.

### ③-c 낙하 지점은 '경합' — 점유 100% 방지

처음 구현은 리시버가 공을 그대로 받아 롱 골킥 점유율이 **24/24(100%)** 였고, 62v62 A/B 골이 +0.6골 뛰었다.
→ 롱 골킥은 `opt.loose` 로 **리시버에게 자동으로 붙지 않고 루즈볼로 떨어지고**, 상대 1명(`contestN`)이 낙하 지점 6월드
(`contestOff: 6`) 옆으로 달려들어 경합한다. 실측 첫 소유 **공 16 : 수비 8(67%)**, A/B 골 차 **+0.42**(xG 0.82 → 0.84 동일).

### ④ 골킥 대형 — `doGoalKick()`

- **롱 골킥 팀**: CB·LB·RB·DM은 종전대로 벌리고, **CM·AM·FW가 하프라인 부근**(골라인에서 52/60/64월드)으로 올라가 낙하 지점 경합을 준비한다.
  상대 CM·AM·DM도 자기 하프라인 밴드(44~84월드)로 올라와 경합이 실제로 붙는다. 세트피스 대기 1.7 → **1.9초**.
- **짧은 골킥 팀**: 종전 대형 그대로(1.7초) — CB 24/76 · 풀백 8/92 · DM 중앙.
- 상태 라벨도 갈린다: `골킥 · 하프라인 롱` / `골킥 · 짧게 시작`, 해설도 “하프라인으로 길게 차 올립니다” / “짧게 시작합니다”.

### ⑤ 예외 — 막힌 빌드업 팀의 탈출 롱킥 (`v86TrapEscape`)

빌드업 팀이라도 **공 주변 26월드 안에 상대가 3명 이상**이고 **짧게 받을 후보(3~34월드) 중 여유 공간 4.2 이상인 선수가 하나도 없으면**
롱 골킥으로 탈출한다(버블 `🥾 골킥 — 탈출!`, 기록에 `escape:true`).

### ⑥ 검증 — `scripts/v86_check.py`

```
python3 scripts/v86_check.py ver color long short escape balance
```

| 모드 | 항목 | 결과 |
| --- | --- | --- |
| `ver` | index 12곳 `v=86&b=89` · sw `dot-soccer-v86-20261204` · manifest · 제목 · README/HANDOFF · `var V86`·`goalKickProfile`·`v86LongGoalKick`·`v86TrapEscape`·`ball.v86gk` | PASS |
| `color` | 10팀 판정(티키타카·점유·하이브리드=짧음 / 균형·역습·압박·롱볼·측면·게겐=길게) + 덱 카드·커스텀 압박 지시 반영 | 14/14 |
| `long` | 홈·원정 롱 골킥 `longkick` · 하프라인 도착 · 45월드+ 전진 · z 정점 4+ · 정점 화면 캡처 | 12/12 |
| `short` | 티키타카·점유 팀 = `progressive` 땅볼 · 거리 46 이하 · z 3 미만 | 4/4 |
| `escape` | 갇히지 않으면 짧게 / 압박에 갇히면 탈출 롱킥 + 표식 | 4/4 |
| `mix` | 각 48회 골킥 — 빌드업 팀 짧게 75%/롱 25% · 롱볼 팀 롱 73%/짧게 27% · 섞인 롱도 하프라인 유지 | 7/7 |
| `balance` | 62v62 같은 시드 **짝짓기 12쌍** A/B — 짝지은 골 차 0.42 · 슈팅 4.8→5.1 · xG 0.82→0.84 | 5/5 |

- 회귀: `v85_check.py ver tabs move action layout` · `v84_check.py layout` · `v82_check.py bal` 결과는 ⑧ 참고.
- 스크린샷 `preview/v86/` — `v86-gk-long-apex-844x390.png`(정점) · `v86-gk-long-home-844x390.png`(낙하 지점 경합) · `v86-gk-long-away-844x390.png` · `v86-gk-short-844x390.png`(짧은 빌드업) · `v86-live-home.png`.

### ⑥-b 라이브 배포

- 커밋 **`2a3ab8f`** → GitHub Pages 반영. `scripts/v86_check.py live` **4/4** — `js/match.js` `a3ada6c1` · `index.html` `a6da5c0d` · `sw.js` `bf4faa4a` **md5 3/3 일치**, 라이브에 `M.v86` 훅 배포.
- 라이브 실측(사용자 기본 구단 · 감독 m01 균형·점유): 홈 팀컬러 **2점(점유) → 롱 주력**, 골킥 10회 **롱 8 · 짧게 2**.
  상대(가변 3-2-4-1 + 점유, 4점)는 **짧게 주력** 10회 **짧게 7 · 롱 3**. 콘솔 오류 0.
- 라이브 화면 `preview/v86/v86-live-goalkick-844x390.png`(하프라인으로 날아가는 롱 골킥).

### ⑦ QA 훅

`M.v86()` (양 팀 판정 점수·이유·카운트·마지막 골킥 기록) · `M.qaGoalKick(side)` (골킥 재현) ·
`M.qaV86(0/1)` (A/B) · `M.qaV86Tune({...})` · `M.qaTrace` 로 궤적(y·z) 계측.

### ⑧ 손보는 법·주의

- **혼합 비중** → `V86.mixBuildLong`(0.15) · `mixBuildLongHot`(0.26) · `mixLongShort`(0.18) · `mixLongShortOpen`(0.25) ·
  `hotPressR/hotPressN` · `openShort`(9) · `openFront`(13). 0으로 두면 그 팀은 100% 한 방향(검증 하네스가 강제할 때 씀).
- **경합** → `V86.contestN`(1) · `contestOff`(6). contestN을 2로 올리면 수비가 공을 더 가져간다(실측 2 → 수비 83%).
- **판정** → `V86.buildScore`(3) · `wStyle/wPoss/wShort/wNoLong/wDirect/wLong/wCard/cardMinShort`.
  점수를 낮추면 더 많은 팀이 짧게, 높이면 더 많은 팀이 길게 찬다. 판정 이유는 `M.v86().home.why`.
- **궤적** → `V86.longDrop`(58) · `longDropJit`(7) · `longSideJit`(9) · `longSpeed`(52) · `longArriveZ`(1.6).
  속도를 낮추면 체공이 길어지고 정점이 높아진다(52 → 1.0초 · z 10).
- **주의**: `ball.v86gk` 는 롱 골킥에만 붙는 표식이라 공중 인터셉트 면제도 이 킥에만 적용된다(다른 로브 패스 밸런스는 그대로).
  `goalKickProfile` 은 `styleOf`/`axesOf` 를 그대로 읽으므로, 감독·전술을 바꾸면 다음 골킥부터 바로 반영된다.

## 2-54. v85 — 탭 재배치: 공식전 · S매치 · 마이팀 · 클럽 · 이적시장 (`?v=85&b=88`, 2026-12-04)

### ① 왜 — 유저 지시

호진님: *"탭에 어울리게 재배치. 전술배치나 구단유산은 다른곳으로 가야 하는거 아니야? 유저가 봤을때 어울리는 곳으로"*.
공식전 홈(`renderHome`)의 `lobby-more` 섬에는 매치데이 정보와 함께 **전술 카드 덱 · 유저 대전(PvP) · 챌린지 매치 ·
구단 유산 · 세계 클럽 월드컵 · 특수 룰 시즌** 카드가 같이 쌓여 있어, "경기 보는 탭"에 전술·유산이 섞여 있었다.
다섯 탭의 역할을 다시 나누고 **카드만 제자리로 옮겼다**(새 규칙·수치·세이브 형식 변화 없음).

### ② 무엇을 — `js/game.js` 한 파일 (+ README·HANDOFF·버전 문자열)

| 탭 | 남긴 것 / 옮긴 것 |
| --- | --- |
| 공식전 | **남김** — 다음 경기 히어로(킥오프·상성·다음 상대) · 2×2 바로가기 타일 · 상대 스카우팅 · 통합 일정 · 라커룸 이벤트/편지 · 리그 순위표 · 시즌 기록 · 최근 경기 · FA컵 · 대륙 챔피언스 · 라이벌 카드 · 독점/도움 레이스. **뺌** — 덱 · PvP · 챌린지 · `lgCwcHTML()` · `lgRuleHTML()` · `lgCycleHTML()` |
| S매치 | `challengeCardHTML()` 신설 → 하단 묶음 머리를 `챌린지 · 유저 대전`(CHALLENGE · ASYNC PVP)으로 바꾸고 챌린지 카드 + 기존 PvP 상세 카드(`pvpMainHTML` · 라이벌 4팀 · 전적)를 그 아래로 |
| 마이팀 | `deckCardHTML()` 신설(공식전의 덱 카드 마크업을 함수로 분리, `.sq-card` 스타일) → `renderSquad` 오른쪽 `aside.sq-right` 의 커스텀 전술 지시/자동배치 아래. aside 폭 290px에서 3×2 로 표시 |
| 클럽 | 서브탭 `기록 · 성장` → `유산 · 기록`(🏆). 레코드 탭 순서: 명성·보드진 → 연대기·영구 결번 → **리그 생태계·구단 유산** → 통산·트로피 → **세계 클럽 월드컵·특수 룰 시즌** → 감독 챕터·레이스 → 명예의 전당·스태프 → 세대교체·구단 꾸미기 |
| 이적시장 | 그대로 |

- 공식전 히어로의 보조 버튼 `전술 카드` → `전술 카드 편성`(같은 `data-act=deck` 모달). 카드 자체는 마이팀으로 갔고, 편성 진입은 남겨 두었다.
- `.lm-head` 설명: `순위표 · 컵대회 · 전술 카드 · 시즌 기록` → **`순위표 · 컵대회 · 일정 · 시즌 기록`**(실제 내용과 일치).
- 옮긴 카드 안의 액션(`deck` · `pvpmycode` · `pvpenter` · `challenge` · `lgrecord` · `lgrule` · `cwcbracket`)은 손대지 않았다.

### ③ 검증 — `scripts/v85_check.py` (ver·tabs·move·action·layout **68/68 PASS**)

- ver: index 12곳 `v=85&b=88` · sw `dot-soccer-v85-20261204` · manifest start_url · 제목 · README/HANDOFF 상단 · `renderHome` 안에 `deckHTML`/`lg*HTML`/`pvpmycode`/`challenge` 문자열 0
- tabs: 844×390 다섯 탭 — 콘솔·페이지·HTTP 오류 **0**, `main` 가로 넘침 **0**, 탭마다 카드 렌더 확인
- move: 공식전에 덱/PvP/챌린지 **0**, S매치에 챌린지 1·PvP 코드/도전 1, 마이팀 `.sq-deck` 6장, 클럽 서브탭 `🏟 구단 · 🌱 유소년 · 🏆 유산 · 기록`, 유산·기록에 `구단 유산`·`세계 클럽 월드컵`
- action: 마이팀 덱 버튼 → `전술 카드 덱 · 6/6` 모달 · S매치 내 코드/상대 코드 모달 · **챌린지 매치 도전 → 경기 시작**(`DS.Match.running` true) · 유산·기록 100시즌 기록실 동작
- layout: 844×390 · 844×340 · 780×360 · 915×412 — 다섯 탭 가로 넘침 0, 홈 다음 경기 카드 줄 겹침·잘림 0 (copy 259/213/229/281px)
- 회귀: `v84_check.py layout` **17/17** · `v84_check.py youth allround` **16/16** PASS (유소년 방출 0원·나이별 이적료·올라운더·선수 상세 모달)
- 스크린샷: `preview/v85/` (`v85-tab-*.png` · `v85-deck-modal.png` · `v85-pvp-code.png` · `v85-challenge-start.png` · `v85-home-844x390.png` 등)

### ④ 주의

- 탭 이동 뒤에도 `clubSub` 와 `S.v42.sub` 는 종전처럼 저장된다. `viewClub('record')` 같은 QA 훅도 그대로 동작.
- S매치의 PvP 상세 카드와 공식전의 PvP 요약 카드는 **중복 배치하지 않았다**(공식전 카드는 삭제, S매치 상세 카드만 유지).

---

## 2-53. v84 — 골대 크기 · 골인 · 그물망 출렁임 · 단독 찬스/노골 정리 (`?v=84&b=87`, 2026-12-04)

호진님 지시: *"골대가 선수·공에 비해 아쉽다(특히 844×390 사선 뷰). 공이 골망 안쪽까지 들어가는 게
안 보이고, 그물이 출렁이는 느낌도 약하다"* + 제보 6건(단독 찬스 백패스 · 노골 과다 · 유망주 돈벌이 ·
나이별 이적료 · 올라운더 · 터치라인 지시 유지 · 홈 다음 경기 카드 겹침)을 **한 버전**으로.

### ① 골대 크기 — `js/match.js` `V84`
| 값 | v83 | v84 |
| --- | --- | --- |
| 골문 폭(월드) | 10.76 (44.62~55.38) | **15.2 (42.4~57.6)** |
| 높이 계수(폭×) | 0.40 | **0.46** |
| 그물 깊이 | 2.9 | **5.4** |
| 844×390 사선 화면 | 폭 25.8px · 높이 10.3px | **폭 36.4px · 높이 16.7px** |

`isoGoalGeom(top)` 이 골대 지오메트리(앞/뒤 포스트·크로스바·월드 높이 H)를 한 곳에서 만들고,
**그리기(isoGoalFrame/isoGoalNet)·슛 조준(shotAimX)·골포스트 타격·카메라 클램프·공의 그물 경계**가
모두 이 값을 본다. 골키퍼 각도 클램프(50±12) 안에 골문이 들어와 GK 수비 범위와도 어긋나지 않는다.

### ② 골인 — 공이 그물 안쪽까지
`goal()` 이 골라인 통과 순간의 **속도·방향·높이**(`s.h`, 0.45~크로스바)를 이어받아
`ball.kind='net'` + `ball.net` 상태로 넘긴다. `updateNetBall(dt)` 가 매 프레임
① 그물 깊이까지 진행(감속 1.15/s) ② 뒷그물(깊이 4.7)/옆그물에 닿으면 `netHit()` + 속도 9.6/s 감쇠
③ 중력 132로 잔디까지 낙하·작은 바운드 ④ 그물 상자 밖으로 못 나감 — 실측 깊이 **4.46~4.7**,
닿은 뒤 z 1.1 → **0**. 골 컷인 대기 0.42 → **0.92초**, 슬로모션 0.42 → **0.92초**(k 0.30)로 늘려
"골망에 꽂히는 장면"을 눈으로 보게 했고, 그동안 카메라는 **골문을 잡는다**(득점자 코너로 바로 팬하지 않음).

### ③ 그물망 출렁임
- 정적 레이어에 굽던 그물 메쉬를 **매 프레임** 그린다(`drawGoalNets` → `isoGoalNet`).
- `netDispAt(wx,wy,wz)`: 타격점 거리 기반 **bulge(cos 진동) + ring(사인 파동)** × 시간 감쇠(1.75초),
  최대 진폭 **2.3월드**. 뒷그물 13×4 · 옆그물 2장(깊이 3 × 높이 2) · 지붕(깊이 3 × 폭 4)이 실제로 흔들린다.
- 타격 지점은 공이 그물에 닿은 **실제 좌표** — 좌/중/우(imp.x)·상/하(imp.z)가 그대로 파동 중심이 된다.
- `drawNetRipple` 은 타격 섬광·충격 링·튀는 짧은 선만 담당(사선 뷰).

### ④ 단독 찬스 백패스 차단 — `goalLaneClear()` · `carrierSolo`
공→골문 슈팅 라인 2.9 이내에 수비수가 없으면 **단독 찬스**(골문 34 이내 · 진행도 52%+).
`passBall` 후보에서 뒤·옆 패스(fwd<1.5)를 **제외**하고, 와이드 아웃렛·원터치 백패스·`backPass()` 도 막는다.
슛 블록에서 `pShot = max(pShot, 0.90)`(박스 안 1.0). 실측 600프레임: **백패스 0 · 후보 차단 12회 · 슛 발생**.

### ⑤ 노골 감소
박스 안·마크 없음 `acc +0.085`, 단독 `+0.055`, 온타깃 상한 0.90 → **0.93**, 박스 슛 xG ×**0.90** 로
균형 유지. 빗나감 조준도 22월드 밖 → **포스트 바로 바깥(0.45~4.9)** 으로 좁혀 '아까운 빗나감'이 되고,
골대 타격은 **조준 자체를 포스트/크로스바로**(`s.post`) 해 화면과 판정이 일치한다.
`scripts/v82_check.py bal` 12경기 **1.58골 · 9.5슈팅 · xG 1.43** (기준 1.3~2.3 유지).

### ⑥ 유망주 0원 방출 — `js/game.js`
- `doYouthSell`·`doYouthGradSell`·`youthGraduateFee` 모두 **이적료 0**. `S.money` 불변(실측 10,000 → 10,000).
- 문구: `아카데미 방출 (이적료 없음)` · `방출 & 새 유소년` · 모달 `이적료 없음 (0원)`.
- 우회 차단: 승격 시 `p.promoSeason = S.season` → `youthSellBlocked()` 가 같은 시즌의
  `doSellNow`·`doListPlayer`·`marketSellTick` 을 막는다(목록에 `이번 시즌 이적 불가`).

### ⑦ 나이별 이적료 — `js/data.js`
`DS.ageValueK`: 18세 **1.82** · 19 1.74 · 20 1.62 · 21 1.54 · 22 1.46 · 23 1.36 · 24 1.29 · 25 1.20 ·
26 1.10 · 27 1.02 · 28 0.94 · 29 0.86 · 30 0.78 · 31 0.70 · 32 0.56 · 33 0.46 · 34+ 0.34.
매물 랜덤 편차 `0.92+R()*0.34` → **`0.94+R()*0.12`**(±6%). 실측 OVR 70 동일: 18세 **14,550** ·
20세 12,950 · 23세 10,900 · 26세 8,800 · 29세 6,900 · 32세 4,500 · 34세 **2,700**(단조 감소).

### ⑧ 올라운더 — `DS.applyAllRounder` / `makeAllRounder`
주 포지션 9 + 세트 4곳 **8~9** = **5개 포지션 무페널티**(`aptPenalty` tier 0~1). 좌우를 함께 8~9로
주려면 주발 규칙에 깎이므로 올라운더는 **양발**로 만든다(`p.foot='양발'`, `aptV=54` 로 재생성 방지).
세트 5종 — 수비 `CB/LB/RB/DM/LWB` · `CB/LB/RB/DM/RWB` · 중원 `CM/DM/AM/LWB/RWB` · `CM/DM/AM/LB/RB` ·
공격 `ST/CF/LWF/RWF/AM`. 등장: 초기 스쿼드 **2명**(13번 DM · 10번 RWF) · 이적시장 **11%** ·
유소년 **10%**. 옛 세이브는 올라운더가 하나도 없고 `allRoundMig` 가 없을 때 벤치/로테이션 2명을 1회 보정.
상세창 `🔄 올라운더` 배지(`.chip.utility`).

### ⑨ 터치라인 지시 유지 — `S.touch`
인게임 `지시` 변경 → `M.setTouch` → `cfg.onTouch` → **`S.touch` 저장**. 다음 경기는 `startMatch` 가
`cfg.touch` 로 넘겨 `M.start` 의 `touch` 초기값이 된다. 옛 세이브는 `{balanced, normal, standard, balance}` 보정.
실측: 총공세/전방/올리기/좌측으로 바꾼 뒤 새로고침·다음 킥오프에서 그대로 유지.

### ⑩ 홈 '다음 경기' 카드 겹침 — `css/style.css`
`.lb-hero-copy` overflow:hidden + `@media (orientation: landscape) and (max-height: 430px)`(여백·글자·엠블럼
축소) · `(max-height: 350px)`(`.lb-nextup` 접기). 844×390·360·340·320·300·280 실측 **줄 겹침 0 · 팀박스↔배지 0 ·
카드 밖 잘림 0**.

### ⑪ 검증
`scripts/v84_check.py` — ver · goal(11) · solo(6) · acc(A/B) · youth(6) · allround(8) · touch(7) · layout(12) · live.
회귀: `scripts/v83_check.py` layout 19/19 · `scripts/v82_check.py bal` 1.58골(기준 유지) · 오류 0.

## 2-52. v83 — 포켓리그 스토리 스타일 공 연출 · 결과서 진단 · 낮은 가로 레이아웃 (`?v=83&b=86`, 2026-12-04)

### ① 왜 — 유저 지시 + 라이브 불편 3건
> 호진님: *"포켓 리그 스토리 2 스타일 공 움직임·시각 연출"* — ⑴ 공중볼 HUD/마커 제거 ⑵ 낮고 경쾌한 포물선 + 슛 잔상 ⑶ 멈칫거림 없는 톡-톡 드리블 ⑷ 작은 공에서도 구르는 게 보이는 무늬.
> 함께 접수된 불편 3건: 844×390에서 `.m-side`의 `선수 교체` 버튼 하단 잘림 · 모멘텀 눈금 라벨(`22M/30M/34M`) 겹침 · 결과서 수석코치 `진단`이 xG 우세 경기(4:0 · xG 3.1:0.2 · 슈팅 10:3)를 **"기회의 질은 팽팽"** 으로 오판.

### ② 무엇을 — `js/match.js` · `js/game.js` · `css/style.css`
| 축 | 변경 |
| --- | --- |
| 고도 | `var ZPX_K = 0.62` — `depthPx(z)` 한 곳에서 곱한다(공·그림자·잔상·조준·`M.ballScreen`이 같은 값). 844×390 사선 뷰 z당 **3.76 → 2.33px**, z=9 분리 **29 → 18px** |
| 가이드 | `draw()`의 `air.band`(그림자↔공 세로 점선)·`air.ring`(점선 타원 + 중심점), `drawMatchBall()`의 ▼ 마커 제거 — **공 본체 + 작은 타원 그림자**만 |
| 슛 | 주황 불꽃 원(radial 2겹) → **흰 빛무리 + 흰 잔상 점**(최근 16점, t² 페이드) + 얇은 흰 꼬리선. `drawShotTrail`은 **`ball.kind === 'shot'`일 때만**(패스 잔상 점이 '공 여러 개'처럼 보이던 문제) |
| 드리블 | `p.trapT0` 0.16~0.42 → **0.09~0.18초**(v82 공중 가산 0.012/0.0012 · 상한 0.22), `ball.touchT` 0.42 → **0.30초**(첫 터치 흐름). 짧아진 창은 **첫 접촉 이동 상한 1.05 → 1.5/프레임**(`trapT0 ≤ 0.2`일 때)으로 보정해 공이 발 앞에 바로 붙는다 — 이 보정 없이는 슈팅 8.1·xG 1.58로 공격 전개가 흔들렸다. 실측 첫 터치 호흡 **0.264 → 0.111초**(v82_check circ) |
| 작은 공 | `R < 6.2`에서 중심 오각형 0.26 → **0.22R**, 회전각(spin)을 따라 도는 **패널 3개**(0.64R · 0.155R) — 4~5px 반지름에서도 구르는 게 읽힌다 |
| 레이아웃 | `@media (orientation: landscape) and (max-height: 400px)` — `.m-side` gap 3→2 · padding 4→3 · 모멘텀 padding 3 · 미션 padding 2/마진 2 · 스탯 줄 12→11px. `max-height: 380px`는 gap 1 · padding 2 · 스탯 10px. **844×390 354→334px(딱 맞음) · 780×360 308px** — 카드 40px · 버튼 30px 유지 |
| 눈금 | `layoutMomScale` 재작성 — 숨은 상태에서 **캔버스 measureText**로 글자 폭, 줄마다 **인라인 top**(10px 단위), 상자 높이 = 줄수×10+1. `updateMomentumGuide`는 폭 0(숨김)일 때 재배치하지 않는다 |
| 결과서 | `coachReview` 진단 분기 — `domK = xG 격차 ≥0.4 → +1 / ≤-0.4 → -1 / 아니면 슈팅 격차 ≥4 → ±1`, 그 뒤 결과와 조합. 우세+미승리 = 결정력 부족, **우세+승리 = "기회의 질에서 앞섰습니다 … N골로 그대로 결과"**, 열세 = "상대에 더 좋은 기회를" (+승리 시 "결과는 챙겼지만 내용은 밀렸습니다"), 팽팽 = xG·슈팅 4개 이내 |

### ③ 검증
- `scripts/v83_check.py` 신규 — **ver · layout · scale · report · ball** (844×390·780×360·915×412 넘침 0 / 800×600·900×600·1024×768·1366×768 라벨 겹침 0 / 5케이스 진단 문구 / 고도 배율·가이드 제거·첫 터치·공 반지름).
- `scripts/v82_check.py` 회귀 — tempo 9/9 · circ 6/6 · regress 5/5 · run 3/3 · **bal 12경기 1.83~2.17골**(샷 9.8~10.6 · xG 1.67 · 0:0 1~2/12) PASS(첫 터치 기준 0.20~0.36 → **0.06~0.20**으로 갱신).
- 밸런스 A/B 메모: 8경기 표본은 같은 코드에서도 1.12~1.88로 흔들린다(시드 표본 분산). 판단은 12경기 이상으로.
- 스샷 `preview/v83/` — `v83-live-844x390.png`(선수 교체 완전 표시) · `v83-live-780x360.png` · `v83-live-915x412.png` · `v83-scale-*.png` · `v83-report-4-0.png` · `v83-lob.png` · `v83-ball.png`.

### ④ 주의
- 고도 배율을 낮췄으므로 `scripts/v61_check.py`의 air 지표(정점 화면 분리 ≥40px)는 **설계상 달라진다**(같은 z에서 분리 0.62배). v82/v83 하네스가 기준이다.
- `V73.grassK`·`leash`는 **손대지 않았다** — 3.2/4.0으로 조이면 v75 수비 질서(수비수 목표가 GK 뒤) 계측이 2프레임 튀어 회귀가 났다(원복 후 0). 톡톡 리듬은 `trapT0`·`touchT`·`tapCool`로만 만든다.

---

## 2-51. v82 — 진짜 축구 AI: 템포 3단계 · 포지션 앵커링 · 순환 패스 · 원투/오버래핑 · 세컨볼/블록 · 세트피스 대형 (`?v=82&b=85`, 2026-12-04)

### ① 왜 — 유저 지시 + 설계서
> 호진님 첨부: 《꼬마일레븐(도트싸커) 진짜 축구 경기화 AI & 엔진 설계서》(`attachments/2026-12-04/꼬마일레븐_진짜_축구처럼_만드는_핵심AI엔진_개선설계서-8635db2e149c490cb194e75431b9bc4e.pdf`)
> — *"점수 시뮬레이션이나 공만 쫓아다니는 '동네 유치원 축구'를 벗어나, 실제 축구 중계를 보는 듯한 공간 활용, 템포 완급 조절, 좌우 전환 빌드업"*
> 설계서 4대 해결책: ① 포지션 앵커링(스프링 복원력) ② 순환 패스·반대 전환 가중치 ③ 경기 템포 3단계(빌드업 0.9 · 전개 1.2 · 피니시 1.5) ④ 볼 물리 입체화·퍼스트 터치 딜레이
> 여기에 우리가 제안해 함께 넣은 3요소: 원투/풀백 오버래핑 · 세컨볼/슈팅 블록 · 코너/프리킥 세트피스 대형

### ② 무엇을 — `js/match.js` 한 파일, `V82` 표 한 곳
| # | 기능 | 구현 |
| --- | --- | --- |
| 1 | **경기 템포 3단계** | `v82ZoneOf(side)` = 공의 진행도(<0.36 빌드업 · 0.36~0.66 전개 · >0.66 파이널 서드). `v82TempoOf` = 0.90 / 1.17 / 1.46. 네 곳에 동시 적용 — ⑴ `giveBall`·`updateBall` 의 **판단 간격** `actionTimer ÷ (1+(템포−1)×0.75)`(0.62~1.18배) ⑵ 볼 소유 팀 **오프더볼 이동속도** `×(1+(템포−1)×0.22)` ⑶ **패스·슛 속도** `×(1+(템포−1)×0.25)` ⑷ **침투 주기** `play.runT ÷ (1+(템포−1)×0.55)` + `assignRuns` 런 거리·지속. 배속(×1/×2/×3 = `M.speed`)와는 완전히 다른 축(시뮬레이션 시간) |
| 2 | **포지션 앵커링** | `v82AnchorR(p)` = DF 24 · MF 28 · FW 32 (+공을 직접 쫓는 선수 `pressAllow` 11). ⑴ `chaseTarget` 이 **추적 목표를 앵커 반경 안으로 클램프**(테더) ⑵ `movePlayer` 가 반경을 넘은 만큼 **스프링 복원력**(최대 5유닛/s)을 원하는 속도에 얹는다 — 위치 순간이동 없음. **자기 골대 쪽으로 더 내려선 상태는 건드리지 않는다**(v81 수비 블록 복귀·v71 박스 각도 차단 보존). 볼 소유자·침투(runT/overlapT/throughRun/meetT)·세트피스 대형은 예외 |
| 3 | **순환 패스 · 반대 전환** | `passBall` 진입부에서 **앞이 막혔는지**(전진 5+·주변 7.5+ 동료 0명)를 매번 재고, 막혔으면 ⑴ 중앙 MF·DF에게 내주는 **백패스** +13(+MF/DF +4) ⑵ **횡패스** +8 의 가중치를 주고 후진 패스 분리(v39c)를 해제해 정상 후보로 올린다 ⑶ 반대편이 30+ 벌어지고 열려 있으면 **전환 패스** +8(파이널 서드 +5). 빌드업에서는 30+ 롱볼에 −8(무리한 롱볼 대신 볼 돌리기) |
| 4 | **원투 · 풀백 오버래핑** | ⑴ `v49GiveGoReady` 확률 +0.14(주고 뛰기) ⑵ `kickPass` 가 패서에 `passT` 를 남겨 1.3초 안에 `assignRuns` 침투 후보로 우선 ⑶ `v82OverlapRun` — 윙어(LWF/RWF/LM/RM)가 터치라인에서 공을 잡으면 **같은 쪽 LB/RB/LWB/RWB 가 터치라인(4.6/95.4)까지 겹쳐 올라간다**(`runT 2.0 · overlapT 2.6`, 패스 가산 +16은 기존) ⑷ 오버래핑에서 나온 컷백 계측 |
| 5 | **세컨볼 · 슈팅 블록** | `v82TryBlock` — `resolveShot` 직전에 슛 라인(슈터→골문) 위 6유닛 안의 수비수를 찾아(거리 8+ 슛) 확률(0.72 상한, xG 높으면 낮게)로 **몸 맞고 굴절**. 공은 수비수 앞으로 튀어 `v49t.reb` 세컨볼 상태가 되고, `play.rebSurgeT` 1.1초 동안 공격수들이 **×1.14 쇄도**해 재슈팅/걷어내기. GK 펀칭·선방 튕김(v49Parry)·골대(v49Post)에도 같은 쇄도 창이 붙는다 |
| 6 | **세트피스 대형** | `v82SnapSetpiece` — 코너·박스 앞 프리킥 킥 순간, `spLayout` 슬롯 좌표로 전원을 정확히 앉히고 **가벼운 누지(v82NudgeBox)** 만 건다(박스에 19명이 서면 `separate()` 가 선수를 수십 유닛 밀어내 대형이 흩어졌다). 코너는 박스 안(31~69·6~15.8)으로 클램프, 프리킥은 박스 슬롯(니어·파·스팟·6야드)을 골문 4~15유닛에 유지. 프리킥에 **6야드 혼전 1명 추가**(박스 안 공격 4명) + 수비벽 3명 유지 |

### ③ 수치 (같은 시드 하네스 · `scripts/v82_check.py`)
| 지표 | 값 | 비고 |
| --- | --- | --- |
| 템포 상수 | **0.90 / 1.17 / 1.46** | 빌드업 / 전개 / 파이널 서드 |
| 판단 빈도(프레임 1000당) | 빌드업 **19.4** → 파이널 **28.9** | 1.49배 빠른 판단 |
| 패스 페이스(속도÷거리) | 2.19 → **2.46** | +12% |
| 공격수 스프린트 비율 | 38% → **79%** | 파이널 서드 폭발 |
| 추적 목표가 앵커 반경 밖 (A/B) | **21.2% → 2.1%** | 테더 ON/OFF · 테더 발동 1,150프레임/3경기 |
| 앵커에서 벗어난 실제 위치 | 17.2% → 13.8% | 스프링 효과 |
| 반대 전환 패스 | **26.7회/경기** | |
| 앞이 막혔을 때 순환(백·횡) | **6.7회/경기** (전방막힘 11.3회) | |
| 주고 뛰기 · 오버래핑 | **8.3 · 6.3회/경기** | |
| 슈팅 블록 · 세컨볼 공방 | **2.0 · 4.0회/경기** | 슛 라인 후보 2.25회 |
| 첫 터치 호흡 | **0.264초**(롱패스 높이 받기 56회/경기) | 0.20~0.36초 목표 |
| 코너 킥 순간 박스 | 공격 **6** · 수비 **9** | |
| 프리킥 킥 순간 박스 | 공격 **6** · 수비 **10** · 벽 **3** | |
| 62v62 32경기 누적 | **1.53골** · 9.4슈팅 · 0:0 5/32 (표본별 1.00~1.83) | v81 1.38~1.43 |
| 회귀 | v75 질서(목표 뒤 0 · 위치 0%) · v81 블록(공 27.9일 때 수비 깊이 15.6 · 골문 앞 4명) · 90분 완주 3/3 | |

### ④ 검증 — `scripts/v82_check.py` 전 모드 PASS (ver·tempo·anchor·circ **32/32** · link·block·set·regress·run **27/27** · bal **4/4**)
| 모드 | 항목 | 결과 |
| --- | --- | --- |
| `ver` | 버전 5곳·sw 캐시 `dot-soccer-v82-20261204`·manifest·HANDOFF/README·`V82` 구현 6종 | **13/13** |
| `tempo` | 상수·3단계 존재·판단 1.25배·패스 페이스 +8%·스프린트 +5%p·`M.v82` | **8/8** |
| `anchor` | A/B 3경기 — 테더 OFF 12%+ / ON 6% 이하 / 50% 감소 / 발동 100+ | **5/5** |
| `circ` | 전환 8+ · 순환 3+ · 막힘 3+ · 첫 터치 0.20~0.36 · 롱패스 첫 터치 10+ | **5/5** |
| `link` | 주고 뛰기 4+ · 오버래핑 2+ · `qaOverlap` 런 | **3/3** |
| `block` | 라인 후보 1+ · 블록 0.6+ · 세컨볼 1.5+ · 강제 블록 시나리오 | **5/5** (블록 2.0 · 세컨볼 4.0) |
| `set` | 코너/프리킥 슬롯 8+ · 박스 공격 4+ · 벽 2+ · 킥 순간 공격 4+ 수비 3+ | **14/14** |
| `regress` | v75 질서 · v81 복귀 · 3줄 | **5/5** |
| `bal` | 62v62 1.3~2.3골 · 0:0 35% 이하 · 슈팅 7~26 | **3/3** |
| `run` | 90분 완주 3/3 | **1/1** |
- 회귀 하네스: `scripts/v80_check.py regress match vet` **31/31** · `scripts/v81_check.py def run` **10/11** — 실패 1건은 v75 `tbehind` **0.01%**(7만 쌍 중 약 7프레임) 표본으로, 같은 시드 6경기 재측정에서는 0이고 v81 방식도 '위치가 GK 뒤' 0.02%로 같은 수준(앵커링이 골대 쪽으로 내려선 상태는 건드리지 않음)
- 스크린샷 `preview/v82/`: `v82-tempo-build` · `v82-tempo-final` · `v82-anchor-full` · `v82-switch` · `v82-overlap` · `v82-block` · `v82-secondball` · `v82-set-corner` · `v82-set-fk`
- 콘솔·페이지·HTTP 오류 **0**
- **라이브 배포**: 커밋 `6da91dd` → Pages 반영 뒤 `v82_check.py live` **5/5**(js/match.js `faaf98fb`·index `862ea644`·sw `2fccfb87` md5 일치, `M.qaV82`·`M.v82` 존재) · 라이브 90분 완주(`scripts/v82_live_smoke.py`) 정상 · 라이브 수비 블록 DF 깊이 13.8~15.1 vs GK 5.8 · 콘솔 오류 0

### ⑤ QA 훅
`M.qaV82(on)` 계측 · `M.qaV82Fix(on)` 전체 ON/OFF(A/B) · `M.qaV82Tune({tBuild,tether,spring,blockK,…})` · `M.qaV82Out()` · `M.v82()`(양 팀 템포·앵커 스냅샷) · `M.qaSetpiece('corner'|'fk', side)` · `M.qaBlockShot()` · `M.qaOverlap()` · `M.qaSwitchPass()`

### ⑥ 손보는 법 (v82)
- **템포** → `V82.zoneBuild/zoneFinal`(구간) · `V82.tBuild/tMid/tFinal`(0.90/1.17/1.46) · 배율 `decK/atkSpdK/passSpdK/runK`.
- **앵커링** → `V82.anchorDF/MF/FW` · `pressAllow` · `springK/springMax` · `V82.tether/spring`(0/1).
- **순환·전환** → `V82.circK/circFlatK/circMidBonus/swK/finalSwK/blockFwdOpen`. 빌드업 롱볼 억제 → `buildLongPen`.
- **원투·오버래핑** → `V82.giveGoAdd/giveGoPassT/ovAdd`.
- **블록** → `V82.blockK/blockR/blockMinD/blockCool/blockMax` · 쇄도 `surgeT/surgeSpd`.
- **세트피스** → `V82.spSnap`(0이면 v49b 방식) · 프리킥 6야드 슬롯은 `setpieceBox` 의 `cand[5]` 분기.
- **주의**: `blockCap` 을 0.80으로 올리면 블록이 3.75회/경기가 되어 **골이 1.08골**로 떨어진다(12경기 A/B). 0.55 가 1.83골 균형점. `blockR` 7.5 + 슈터 앞 3.6유닛 예외를 함께 쓰면 후보가 4.5회/경기까지 늘어난다.

## 2-50. v81 — 진짜 축구 같은 수비 블록 · 페널티 아크 제거 (`?v=81&b=84`, 2026-12-04)

### ① 왜 — 유저 지시
> "골대쪽에 반쪽짜리 원은 없애고" (실플레이 캡처: 골대 앞 박스를 가로지르는 반원)
> "공격수가 페널티 박스 앞까지 치고 들어가는데 상대 수비수들이 하프라인 근처에 남아 골대 앞이 텅 비어 있습니다"
> "정말 축구같은 포메이션 게임을 원하는데.. 화면상으론 너무 구멍이 많아ㅡㅡ"
> "수비 복귀 시 스프린트가 제대로 붙어 수비가 따라붙는 모습이 화면에 보이게" · "공격 중에도 3줄 간격이 지나치게 벌어져 피치가 텅 비어 보이지 않도록"

### ② 무엇이 문제였나 (v80까지)
| 증상 | 원인 |
| --- | --- |
| 골대 옆 반원 | `stadiumStatic`의 페널티 아크 `isoEll(50, gy + dir*P.spotD, P.circX, P.circY, a0, a0+π)` — `a0`가 박스 밖 반쪽만 그리도록 잡혀 있지 않아 박스 안쪽까지 침범 |
| 골대 앞이 빔 | `defendTarget`의 깊이가 `lineY`(라인 높이) `±band(5)` 에 묶임. 공이 25~45유닛 구간을 치고 내려와도 라인 높이 유지 |
| 각도 차단이 늦음 | v71 박스 각도 차단이 공이 `boxD+8`(≈24.5유닛) 안에 들어와야 발동 |
| 수비가 안 따라붙음 | 복귀 속도 보정이 `play.recoverT`(볼을 잃은 직후 3초)에만 걸려 있었고, 목표가 멀어도 조깅(×0.90)이었다 |
| 3줄이 벌어짐 | 수비 시 `bank`(DF–MF 8.2+) · `fwGap`(×2.18)을 그대로 써서 블록이 세로로 늘어났다 |

### ③ 바꾼 것 (`js/match.js`)
| 항목 | 내용 |
| --- | --- |
| `V81` 상수 | `dropThr 66` · `dropRamp 18` · `dfGapK 0.34 / dfGapMin 5 / dfGapMax 15` · `dmGap 3` · `minDepth 7` · `fwLead 13` · `boxTrig 18 / boxFull 5` · `mfK 0.20 / fwK 0.38` · `retreatK 1.18 / retreatD 5` |
| 페널티 아크 | 드로잉 삭제(페널티 스팟만 남김). 정적 스타디움 캐시는 경기 시작 때 다시 만들어진다 |
| `defendTarget` 복귀 | 수비 중(`!ball.carrier \|\| carrier.side !== p.side`)이고 공이 골문 66유닛 안이면, 목표 깊이를 `공깊이 − clamp(공깊이×0.34, 5, 15)`(DF) / `−3`(MF) / `+13`(FW 상한)으로 당긴다. `wD = (66−공깊이)/18` 램프로 부드럽게, 트랩(`b.flat`) 중에는 건드리지 않는다 |
| 각도 차단 확대 | 발동 거리 `boxD+18`, 가중치 `0.74(CB)/0.30(그 외) × rampB`(박스 5유닛 앞에서 최대). 박스 안이면 기존과 같은 최대치 |
| 복귀 스프린트 | `movePlayer` — 수비 중 `(p.y − p.ty)·goalDir > 5` 이고 목표까지 5유닛 넘게 남았으면 `spd ×1.18` → `p.sprint`(≥13.4) · 잔상/먼지 연출도 함께 켜진다 |
| 3줄 압축 | `blockOf` — 수비 중 `threat`(공이 우리 골문에 가까울수록 1) 0.42~0.72 구간에서 `bank ×(1−0.20k)` · `fwGap ×(1−0.38k)` |
| 안전장치 | v75 `v75SealLines`(GK 뒤로 가지 않음)는 그대로 — 복귀 목표는 항상 GK 앞. `V75` 상수·`dfGap 2.0` 유지 |
| 계측 | `v81Collect()` · `M.v81()` · `M.qaV81(on)` · `M.qaV81Fix(on)`(A/B) · `M.qaV81Tune(o)` · `M.qaV81Out()` |

### ④ 수치 (A/B, 같은 시드)
| 지표 | v80 방식 | v81 | 비고 |
| --- | --- | --- | --- |
| 공이 깊이 28(박스 앞)일 때 수비 라인 평균 깊이 | 24.0 | **13.8** | 골라인에서의 거리(작을수록 골문 쪽) |
| 그때 골문 앞(깊이 20) 수비 인원 | 0 | **4** | 박스 안(16.5) 4명 |
| 공이 깊이 35일 때 라인 평균 | 27.8 | **21.3** | |
| 수비수 목표가 공 뒤(골대에서 먼 쪽)에 남는 비율 | 13.3% | **11.6%** | 36경기 프레임 누적 |
| 실제 위치가 공 뒤인 비율 | 28.0% | **15.1%** | |
| 되돌아가는 수비수의 스프린트 비율 | 66.7% | **88.8%** | 평균 속도 12.8 → 13.6 |
| 수비 시 DF→MF / MF→FW 간격 | 16.8 / 19.9 | **14.4 / 15.5** | 3줄 압축 |
| 62v62 14경기 평균 골·슈팅 | 1.21 · 8.7 | **1.43 · 9.3** | 0:0 3/14 동일 |

### ⑤ 검증
- `scripts/v81_check.py` — `ver` · `arc` · `def` · `bal` · `run` · `live`, 스크린샷 `preview/v81/`
  (`v81-block-fix0/1.png` 공-골문 중간 줌 A/B · `v81-inplay-box-fix0/1.png` 실경기 박스 진입 · `v81-arc-full.png` 양쪽 박스 · `v81-def-fix0/1.png`)
- 회귀: `scripts/v80_check.py` 86/86(S4·베테랑·레이아웃 기능) · v75 질서 계측(3경기 71,616쌍 — 목표 뒤 0 · 위치 뒤 0.01% · v75 기준 0.10% 이하) · 90분 완주 3/3 · 콘솔/페이지 오류 0
- 라이브: 커밋 `f971f86` → Pages 반영 뒤 `v81_check.py live` 5/5(md5 일치·qaV81 존재) · 라이브 90분 완주 1경기 정상(`scripts/v81_live_smoke.py`)

## 2-49. v80 — S매치 S4 · 4번째 챌린지 구단 · 베테랑 3대 시스템 · 클럽 2열 재구성 (`?v=80&b=83`, 2026-12-04)

### ① 왜 — 유저 지시
> "경기 더 만들어서 채워." (S매치 탭 캡처 2장: S1~S3 오른쪽, S매치 안내 오른쪽이 빔)
> "4. 1~3번 전부 조합해서 넣기 (추천)" (베테랑 활용 방안 — 플레잉 코치 · 노련미 각성 · 고별전/전직)
> "체력도 줄여 피지컬도" (주력·체력·피지컬은 확실히 감소, 패스·시야·위치선정은 유지·상승)
> "컨디션 위로 올려서 합치고" · "유소년 합치고" · "기록탭은 중구난방이네" · "여기 크기도 맞추고"

### ② S매치 — S4 · 4번째 챌린지 구단 (`js/game.js`, `js/pvp.js`)
| 항목 | 내용 |
| --- | --- |
| `smatchS4Team()` | 100% 창작 **카운터 FC**(bolt · #2b2640/#c9b6ff). 대형은 `counterFormationOf(S.formation)` — 14가족 중 `DS.matchupOf(cand, 내 대형)` 점수가 가장 높은 포메이션(4-2-3-1 → 4-1-4-1). 전력 `clamp(teamPower()+6, 86, 93)` |
| S4 보상 | `finishMatch`: `base ×1.6`(목록 표기와 일치) · 승리 시 **이용권 +1 환급 · 명성 +2 · 팬 +60 · 사기 +4**(`sm.s4` → 결과서 `🧠 전술 시험전` 블록) · 리그 라운드 소모 없음 |
| 4번째 구단 | `PRESET_DEFS` `r4` **불꽃 아카데미** — `scripts/v80_make_preset.py` 로 `P.snapshot`→`P.encodeSnapshot` 해 만든 실제 코드(3-4-2-1 게겐프레싱 · 18명 · 전력 77). `P.presets()` 가 같은 검증·클램프 경로를 그대로 탄다 |
| 2×2 배치 | S매치 화면을 2열 그리드로 → 테마 4팀 · 연습 S1~S4 · 라이벌 4팀이 각각 **2×2**, 마지막 줄은 `내 PvP 전적 │ S매치 안내` 짝 |

### ③ 베테랑 3대 시스템 (`js/data.js`, `js/game.js`, `js/match.js`)
| 항목 | 내용 |
| --- | --- |
| 플레잉 코치 | `DS.playingCoachOf(starters+bench)` — 30세 이상 n명 → `formGuard` 3(1명)/4(2명+) · `expBonus` 0.15/0.20/0.25 · `morale` 1~2. `formAfterMatch` 는 **d<0 일 때만** guard 를 더해 하락을 덜어내고, `finishMatch` 는 패배 사기 -5 → -2로 완화. `awardMatchExp` 는 `DS.veteranExpMult(p, pc)`(같은 포지션군 +25% 상한)로 유망주(≤23) EXP 를 올린다 |
| 노련미 각성 | `DS.veteranSeasonAging(p)` — ① 스피드 30~31 -1 · 32~34 -1~2 · 35+ -2, 파워 0~2, 지구력·몸싸움 확률 하락 ② 짝수 나이마다 `p.vet.aw` +1 ③ **피지컬 하락으로 빠진 만큼 `p.vet.b`(pas·def / GK pos·kck)를 메우고 +2씩 더 준다** → `DS.veteranNousBonus` 가 `DS.subStats` 에 더해져 **패스·시야·자리선정은 유지·상승**, OVR 은 내려간다 |
| 후반 조커 | `M.substitute` — 30세 이상은 `vetSub` 플래그, 60분 이후면 `stam = max(stam, 82)` + 해설 `🎖 노련한 경기 조율`, 패스 오차 ×0.93. `M.qaSubAt(min, in, out)` 로 검증, `M.v80()` 로 계측 |
| 고별전 | `startMatch('farewell', {retireId})` — 상대는 숙적(없으면 최강). `opt.retireId` 로 **은퇴 선수를 강제 선발**(같은 포지션 슬롯 우선). 이용권·라운드 소모 없음, 컨디션 게이트 통과. 보상: 승 15,000/무 11,000/패 9,000 + **팬 300+통산경기×2 · 명성 +20** → 결과서에서 `은퇴식 · 전직 직책 고르기` |
| 전직 3종 | `STAFF_ROLES` — 🎓 전담 코치(기존 `S.v42.coaches` 슬롯 · 포지션 훈련 +20% · 유소년 잠재) · 🔭 수석 스카우터(`scoutDiscount` 5%/명 최대 20% → 스카우트 영입·후보 교체·이적 갱신·이적료, `rollScout` 후보 잠재 +1/명) · 🌱 아카데미 감독(`academyPotBonus` +2/명 · `academyGrowthMult` +5%/명). 고별전 없이 은퇴하면 팬 +200 · 명성 +8 · 8,000 |
| 기록 | `S.v80 = { staff[], vetLog[], farewell }` — `staffListHTML()` 카드가 클럽 > 기록·성장에 직책별 **누적 효과 합계**와 해임 버튼을 영구 표시(`doStaffFire`) |

### ④ 2열 레이아웃 · 빈 공간 0 (`css/style.css`, `js/game.js`)
- `#screen-club.on, #screen-smatch.on { grid-template-columns: repeat(2, minmax(0,1fr)); align-items: stretch; }` → 같은 줄 카드 높이가 자동으로 같아진다. 카드는 세로 flex, 마지막 CTA(`.btn`)는 `margin-top:auto` 로 바닥에 붙는다.
- 클럽 구단: [라커룸 │ 팀 컨디션·회복] → 폼 드라마 → 1군 선수단 → 특훈 콤보 → 롤 진화 → [감독실 │ 스폰서 계약] → 전술 연구소 → 기본 스폰서.
- 클럽 유소년: 유소년 아카데미(전체) → [U-18 아카데미 리그 │ U-18 2군 리그] → [1:1 멘토링 │ 스카우트 오디션].
- 클럽 기록: [구단 명성 │ 보드진 목표] → [100시즌 기록실 │ 영구 결번] → [통산 기록 │ 트로피] → [감독 챕터 │ 개인상 레이스] → 명예의 전당(전체) → 구단 스태프(전체) → 세대교체 + 노화 리포트(전체) → 구단 꾸미기 + 게임 초기화(전체).
- 이적시장 아이템 카드 `span2`. `balanceGrid()` 는 클럽·S매치 화면을 건너뛴다(수동 배치 고정).

### ⑤ 검증 (`scripts/v80_check.py`)
- `ver` · `smatch`(S4·4구단·2×2·높이 일치·빈 공간) · `match`(S4 완주·이용권 환급·불꽃 아카데미 PvP) · `vet`(코치 3/4·폼 방어·EXP·노련미·조커) · `retire`(모달·고별전·전직 3종·스태프 카드·누적 할인) · `layout`(7화면 × 844/915 빈 공간 0) · `regress`(`v79_check.py cup sched admin nat apt form` 56/56) · `live`(md5).

### ⑥ 손보는 법
- S4 난이도 → `smatchS4Team()` 의 `+6`/`86~93`, 보상 배율 → `finishMatch` `×1.6`.
- 새 챌린지 구단 → `scripts/v80_make_preset.py` 로 코드 생성 후 `js/pvp.js` `PRESET_DEFS`.
- 베테랑 효과 수치 → `DS.VET`(data.js). 플레잉 코치 적용 지점 → `formAfterMatch` · `finishMatch` 사기 · `awardMatchExp`.
- 전직 효과 → `STAFF_ROLES` · `scoutDiscount`/`academyPotBonus`/`academyGrowthMult`.

---

## 2-48. v79 — FA컵 시즌 통합 일정 · 대표팀 활약 · 관리자 경기 스킵 · 전수조사 (`?v=79&b=82`, 2026-12-04)

### ① 왜 — 유저 지시
> "FA컵도 일정으로 해가지고 돌릴 수 있게." (기본)
> "프로 선수들이 중간중간에 대표팀 가는 거 있잖아. 만약에 그런 데 뽑히면 가서 무슨 활약을 했고, 능력치 조금씩 얻어오는 걸로."
> "관리자 모드 만들어주고 거기에 스킵 만들어, 경기." → "터치 5번"
> "이런 빈공간 없게 만들어" (S매치 타워 · 클럽 1군 선수단)
> "자리적성경고 불일치" · "4-2-3-1W 설명·피치 겹침" → "전수조사해서 고쳐"

### ② FA컵 — 리그 일정과 한 줄기로 (`js/game.js`)
| 항목 | 내용 |
| --- | --- |
| `cupOpenNow()` | `cupNext()` 가 있고 `open`(S.round ≥ CUP_GATES[c.r]) 이고 시즌 진행 중이면 그 라운드를 돌려준다 |
| `nextMatchKind()` | `cup` / `league` / `none` — 홈 히어로·기본 킥오프·관리자 스킵이 모두 이 판단을 쓴다 |
| 홈 히어로 | `cup` 이면 `.lb-hero.cup` · `.lb-kick.cup` '🏆 FA컵 32강' · 라운드 `1/5` · `홈 · 리그 7/38R` · 스카우팅·상성 배지 그대로 · CTA `🏆 FA컵 32강 킥오프` |
| `scheduleRows()` | 리그(key=r) ↔ FA컵(key=gate−0.5) 정렬. 컵 행 상태: `승/패`(결과·PK) · `지금` · `리그 12R 후` · `D-n`. 로비 `#home-schedule` 카드 + 히어로 아래 `다음 …` 한 줄 |
| 복귀 | `cupApply()` 가 리그 라운드를 건드리지 않으므로 결과서 확인 → `setTab('home')` → 다음 리그 라운드 |

### ③ 대표팀 활약 리포트 · 성장 (`natCallup` · `natReportSheet`)
- 포지션군(`natGroupOf`)별 활약 문구 + 평점 6.8~9.2 · 상대는 `NAT_FOES`(노르드/몬테루나/사하라/오리엔트 — 전부 창작).
- 성장: `NAT_SUBS` 의 세부 스탯 2종을 `p.subB` 에 +1~2(캡 14, 레벨업 보너스와 같은 저장 방식) → `DS.subStats` 즉시 반영, `p._sub` 캐시 무효화. 기본기는 `DS.growSoft` 0.12~0.20(잠재 상한이면 0) → OVR 천천히 상승.
- 복귀 리포트 모달: 활약 2~3줄 · `결정력 +1 · 드라이블 +1` 칩 · `OVR 74 → 75`(오르지 않으면 `성장 잔량 +0.2`) · 폼 +14 · EXP 1,200 · 명성 26 · 팬 320.
- `p.natRep` 에 리포트를 남겨 세이브에 유지.

### ④ 관리자 모드 · 경기 스킵
- `.tb-club`(구단 로고·이름) **5번 연속 터치**(2.6초 창, 3번째부터 남은 횟수 토스트) → `S.admin.on` 토글, 헤더 `🔧 관리자` 배지, `body.admin-on`.
- 홈 히어로 우상단 `.lb-adm` · 경기 상단 바 `#m-skip`(`body.admin-on` 일 때만 표시).
- `DS.Match.skipToEnd()` — `step(1/60)` 을 90분까지 실제로 돌린다(최대 112분 가드). 하프타임 패널·컷인은 닫고, `endMatch → cfg.onEnd → finishMatch` 로 결과서·승점·주급·FA컵 진출이 그대로 처리된다. 부팅 때 `DS.Match.skipToEnd` 를 감싸 하프타임 패널(`#m-overlay`)을 자동으로 닫는다.

### ⑤ 전수조사 (호진님 "전수조사해서 고쳐")
- **토큰 겹침**: 마이팀 전술판은 원근 투영(`sqPt`)이라 세로(x)=1.36~2.5px/단위로 압축, 가로(y)=4.2px/단위. 토큰 원 34px 기준 같은 줄 Δx≥32(앞)~17(뒤), 앞뒤 줄 Δy≥11 이 필요 → `POS_Y`/`POS_XS` 재설계(CB 34/66·3백 18/50/82·DM 34/66·CM 26/74·AM 34/66·LB/RB 10/90·LWB/RWB 6/94·LWF/RWF 8/92·ST 32/68). 클래식 14종의 고정 좌표도 함께 수정(5-3-2·5-2-2-1 3백 18/50/82, 4-1-4-1 미드필드 줄, 3-2-4-1·3-4-1-2·5-2-2-1 DM 34/66).
- **원인 버그**: `v60Slots` 가 `cnt===1` 인 LWB/RWB 까지 x=50(중앙)으로 보내 **LWB·RWB 가 한 점에 겹치고 DM 과 붙던** 문제 → `SINGLE_X`(LWB 6 · RWB 94 · LB 10 · RB 90 · LWF 8 · RWF 92)로 측면 유지.
- **검증**: `v79_check form` — 42종 전부 토큰 원 겹침 0 · 이름/태그/설명 키워드(윙백·풀백·윙어·투톱·2AM·스리백·더블DM·2CM 등) vs 실제 슬롯 전수 일치.
- **적성**: `DS.aptPenalty` apt≥8 → tier 1(err 1 · acc 0 · spill 0 · def 1 · xg 1), apt 7 → tier 2(1.28). 경고는 `tier ≥ 2` 만 — 피치 △·자리 적성 경고 카드 모두.

### ⑥ 빈 공간 (`balanceGrid`)
- 챌린지 타워 `.tw-wrap` 2열 + 카드 `span2`, 1군 선수단 `.rs-2col` 2열 + `span2`, 이적시장 `.mkt-card/.mkt-mine/.mkt-sell` 전체 폭 + 방출 목록 2열.
- `balanceGrid()` — `.screen.on` 의 직계 자식을 줄 밴드로 묶어, 그 줄에서 혼자 1.3배 이상 긴 카드를 `span2` 로 펴고 다시 잰다(최대 6패스). `MutationObserver` + `renderAll` 끝에서 예약.

### ⑦ 손보는 법
- 컵 게이트 → `CUP_GATES`. 컵 우선 여부 → `cupOpenNow()`.
- 스킵 속도/한계 → `M.skipToEnd({maxMin})` · 관리자 판정 → `adminOn()`.
- 국대 성장 폭 → `NAT_SUBS`(스탯 종류) · `DS.growSoft(p, key, amt)` 값 · 폼 +14 → `storyResolve`.
- 포메이션 좌표 → `POS_Y`·`POS_XS`·`SINGLE_X`(전술판) · 클래식 14종은 각 `FORMATIONS[...].slots`.

---

## 1. 한눈에

| 항목 | 내용 |
| --- | --- |
| 이번 버전의 한 줄(v77) | **타이틀 화면 오른쪽 위에 검은망고 공식 추천 배지 — 흰 박스 없이 게임 그림에 녹아든다** — 호진님 지시: *"《삼국지-꼬마영웅 난타전》처럼 첫 화면에 검은망고 공식 추천 배지를 붙여 줘 · 흰 박스 없이 게임 타이틀 화면 배경과 자연스럽게 어울리게"*. ① **자리**: `title-splash.webp` 1600×739 안에서 **오른쪽 위 어두운 하늘**(관중석 조명 x≈1510 왼쪽, 로고·감독·기자·금색 리본과 겹치지 않는 빈 영역)에 오른쪽 끝을 맞췄다 — 좌표는 `titleLayout()` 이 `object-fit:cover` 확대·크롭 오프셋을 그대로 계산해 앉히므로 해상도가 달라도 **그림 위 같은 자리**다(실측 844×390 x 660~776 · y 21 / 844×360 y 8 / 915×412 y 18). ② **흰 박스 제거**: badge.svg 의 `#FFFFFF` 라운드 사각형을 그대로 얹으면 흰 스티커가 튼다 → 《삼국지-꼬마영웅 난타전》 v6.41 과 같은 방식(`filter: invert(1) contrast(1.02) brightness(0.98)` + `mix-blend-mode: screen` + opacity .92)으로 **흰 바탕을 지우고 글자·망고만** 남기고, 뒤에 어두운 라디얼 판(::before)을 깔아 조명·꽃가루 위에서도 읽힌다 — 스크린샷 픽셀 실측 **흰 픽셀 0.0%**(흰 박스면 60%+) · 밝은 글자 6.3% · 영역 평균 밝기 22.6. ③ **크기**: 그림 세로의 8.8% — 844×390 **132×34px** · 844×360 132×34 · 915×412 143×37 · 1920×1080 365×95, 최소 높이 28px 보장 · 금색 '게임 시작' 리본과 겹침 **0×0**. ④ **링크**: `https://www.mangomarket.ai.kr/service/kkoma-eleven-fc?ref=kkoma-eleven-fc&ref_user=I02drrrBBrVokWhbx51zhRRoUei2` · `target=_blank` `rel=noopener` · 이미지 `https://www.mangomarket.ai.kr/assets/badge.svg?v=46`(자연 크기 200×52, 자연Width 200 실측). ⑤ **동작**: 배지는 바깥 링크라 클릭에 `stopPropagation` — **배지를 눌러도 게임이 시작되지 않고** 새 창으로 검은망고가 열린다(타이틀 유지 · 실측 새 창 URL 일치), 화면 빈 곳 탭은 기존대로 시작. ⑥ **버전**: `?v=77&b=80` · sw 캐시 `dot-soccer-v77-20261203` · manifest v77 · index 12곳 일괄. ⑦ **검증**: `scripts/v77_check.py` **badge 57/57**(3해상도 표시·이미지 로드·링크·여백 8px·리본 비겹침·흰 박스 0% 픽셀·클릭 동작) + **ver 8/8 · regress 9/9**, 콘솔·페이지·HTTP 오류 0. 스크린샷 `preview/v77/v77-title-badge-844x390.png` · `-844x360` · `-915x412` · `v77-lobby-after-start.png` |
| 이전 버전의 한 줄(v76) | **접속하면 코믹 타이틀이 먼저 뜬다 — 그림 속 '게임 시작' 리본을 그대로 누른다** — 호진님이 16:9 코믹 타이틀 시안(`title_chaos_manager.png` · 전술판 멘붕 코치 · 허세 감독 · 커피 쏟는 기자 · 우리 팀 에이스 · 금색 `게임 시작` 리본)을 **"좋다"**로 확정. ① **에셋**: 1672×941 PNG → **`assets/lobby/title-splash.webp` 1600×739 · 217KB(q88)**. 원본 16:9를 844×390(2.16:1)에 `object-fit:cover` 로 그냥 채우면 아래 금색 리본이 **28~43px 잘린다** — 그래서 하단 169px(책상·휘슬)을 덜어내 **2.16:1로 다듬고**, 리본만 실루엣 마스크로 잘라 **22px 위로 올려** 다시 앉혔다(리본 아래 여백 38px → 844×360에서도 잘림 0). ② **화면**: `#title-splash`(position:fixed · z 250)가 화면을 꽉 채우고, 그림 속 리본 자리에 **투명 버튼 `#title-start`**(`aria-label="게임 시작"`)만 겹친다 — 엉뚱한 버튼을 덧대지 않는다. 좌표는 `titleLayout()` 이 `object-fit:cover` 확대·크롭 오프셋을 그대로 계산해 px 단위로 맞춘다(리본 폭 실측 **258 vs 버튼 262.8** · 중심 오차 **0.0px**). 금빛 글로우가 2.8초 주기로 숨쉬고 누르면 눌림 스케일. ③ **시작**: 리본이든 화면 아무 곳이든 누르면 **0.5초 페이드아웃 → v68 에메랄드 나이트 로비**(부트가 미리 그려 둔 화면) + **로비 BGM**(`DS.Bgm.play('lobby')` · 첫 제스처에서 AudioContext unlock). **세이브는 손대지 않는다** — 금화 987,654 · 시즌 7 세이브로 재접속해도 그대로. ④ **자동화/검수**: `?notitle=1` · `window.__DS_SKIP_TITLE()` · 사전 `window.__DS_SKIP_TITLE = true` 로 즉시 로비, `__DS_TITLE_STATE`·`__DS_TITLE_RECT` 로 상태 확인. 일반 URL(`?v=76&b=79`)은 항상 타이틀 먼저. ⑤ **버전**: `index.html`·`sw.js`(캐시 `dot-soccer-v76-20261203` · addAll 에 title-splash 추가)·`manifest.webmanifest` **v=76 / b=79** + 타이틀 이미지 `preload`. ⑥ **검증**: `scripts/v76_check.py` **title 43/43**(3해상도 표시·넘침 0·cover 꽉 참·리본 정렬 픽셀 검사·세이브 유지·BGM·스킵 3경로) + **ver 7/7 · ui 9/9 · ball 7/7 · def 13/13 · regress 8/8**, 콘솔·페이지 오류 0. 스크린샷 `preview/v76/v76-title-844x390.png` · `v76-title-844x360.png` · `v76-title-915x412.png` · `v76-lobby-after-start.png` |
| 무엇 | **꼬마일레븐 FC** — **100% 오리지널** 가상 선수·감독으로 즐기는 현대 전술 축구 구단 경영 RPG. 유저는 **전술 카드·교체·터치라인 지시·커스텀 전술**로 개입한다. |
| 이전 버전의 한 줄(v75) | **수비수는 골키퍼 앞에서 막는다 — 박스 수비의 전후 질서가 뒤집혀 있던 것을 바로잡은 핫픽스** — 호진님: *"공이 박스로 들어오면 골키퍼가 골라인을 떠나 앞으로 나오는데, 수비수들이 골키퍼 등 뒤(골라인 쪽)로 내려가서 수비하는 그림"*. ① **원인**: v71 박스 수비(`/* v71 — 골문 앞 각도 차단 */`)가 CB 목표 거리를 골라인 **4.8유닛**(그 외 DF 7.4)으로 잡았는데, 바로 위 `gkTarget` 은 공이 가까울수록 GK를 **6 + 6.4 = 최대 12.4유닛**(스위퍼 롤이면 13.4)까지 전진시켰다 → 공이 박스에 들어오면 **GK는 골라인 8~13유닛 앞, CB는 4~5유닛(골키퍼 등 뒤)** 에 서서 각도를 지웠다. 실측(v74) 박스 정지 장면 CB 목표 깊이 **5.8~7.5** vs GK **6.8~8.9**, 실제 CB가 GK보다 **3.1유닛 뒤**까지 내려갔다. ② **박스 수비 라인 재설정**: `V75.cbOn 9.8`(CB, 위도 보정 ×0.30 → 9.8~11.0) · `V75.dfOn 11.5`(풀백·윙백, ×0.14 → 11.5~12.5) — 골키퍼 전진보다 항상 골라인에서 멀다. ③ **골키퍼 전진 폭 조율**: 기본 **6 → 4.6** · 공 근접 추가 **6.4 → 3.6**(최대 **8.2**) · 슛 순간 **4.2 → 3.8** (1:1 `gkRush` 스위퍼 돌출은 그대로). ④ **인플레이 안전장치**: `play.phase==='play'` · GK가 정상 위치(`!gkRush`, 깊이 ≤22) · 공이 GK보다 앞(`dBall > dGk`)이면 수비수(DF)의 **최종 목표 `p.ty`** 를 `max(gk.y, gk.ty) + 2.0` 까지 끌어올린다(`updateTargets` 끝). ⑤ **물리 보정**: `separate()` 가 밀어낸 뒤에도 수비수가 GK보다 최소 **1.2유닛** 앞(단 GK가 골라인 3유닛 안이면 생략 — 6야드 앞 혼전은 정상). ⑥ **검증**: 박스 장면 A/B(같은 시드·같은 300프레임, 3포메이션 쌍) — 수정 OFF에서 수비수 **목표**가 GK 뒤인 프레임 **11.4%**(5-3-2는 25.4%) → ON **0/5850**. 12경기 풀타임 누적(89만 수비수-프레임) — 수비수가 GK 뒤 **0.010%**, GK가 5유닛+ 나온 장면 **0.000%**, 2유닛 이상 뒤 **0**, 연속 최장 **0프레임**. 밸런스 유지 — 카운터 5-3-2 약팀(62) vs 4-3-3(67) **48경기 25승 13무 10패 = 52.1%**(v74 56.7%) · 62v62 **1.79골 · 0:0 8.3%**(v74 1.62~2.08) · 안 맞는 지시 10% · 4-4-2 다이아 25%. `v75_check` **def 12/12 · ver/mu 21/21 · ball/ui/regress 23/23**. 스크린샷 `preview/v75/v75-def-in-front-of-gk.png`(방송뷰) · `-full.png`(전체뷰) · `v75-def-compare-v74-full.png`(수정 OFF 비교) |
| 이전 버전의 한 줄(v74) | **오버롤 5 차이는 전술로 메꾼다 — 포메이션마다 강한 상대가 있고, 쓰는 법에 따라 판이 뒤집힌다** — 호진님: *"오버롤 5 정도 차이는 전술로 메꿀 수 있게. 정말 전술게임으로.. 포메이션마다 다른 포메이션 어디에 강하고 그 포메를 어떻게 쓰느냐에 따라서 경기가 달라지는 걸 보고 싶어"*. ① **상성 매트릭스**: 14개 포메이션 가족을 전술 성향 11축(측면 과부하·넓은 3톱·중앙 점유·측면/중앙 수비 두께·라인 높이·내려앉기·지공·빌드업·두 줄 블록·전진 인원)으로 요약하고 6개 규칙으로 14×14(196쌍, 70%가 유불리) 상성 점수 **-2~+2** 를 낸다 — 3-5-2 윙백 > 4-1-3-2 좁은 중앙(**+2.0**), 4-3-3 넓은 3톱 > 3백 뒷공간(**+1.0**), 4-4-2 두 줄 > 4-3-3 빌드업(**+0.7**), 5-3-2 역습 > 4-3-3 하이 라인(**+2.0**), 5-3-2 < 4-2-3-1 지공(**+0.3**). ② **전술 궁합(fit)**: 같은 포메이션도 터치라인 지시 4축(성향·라인·압박·루트)이 그 포메이션 문법에 맞아야 보너스가 붙는다(가중 0.8/1.4/1.2/0.6, **25% 미만이면 0**, 100%면 온전). 5-3-2 라인 내리기·낮은 압박 = **100%**, 하이 라인·전방 압박 = **0%**. ③ **진짜 경기 연동(단순 가산 아님)**: 상성 1점 ≈ **OVR 5.4점**을 `gapOf` 가상 전력차로 바꿔 v39부터 튜닝된 패스 오차·태클·슈팅 빈도·xG 곡선이 그대로 받고, 축별로 ⑴ 측면 과부하 = 크로스 시도·정확도·공중볼 경합 ⑵ 뒷공간 = 스루패스 가중·정확도 ⑶ 두 줄 블록 = 상대 빌드업 패스 오차·압박 ⑷ 5백 역습 = 전환 창 **+3.6초·역습 xG ×2.5·등짝 동시 출발** ⑸ 중앙 점유 = 하프스페이스 패스·중앙 슛 xG ⑹ 로우 블록 = 상대 박스 슛 xG·빈도 감소. ④ **체감 UI**: 로비 다음 경기 카드에 **⚡전술 우위 / ↗우위 / ⚖호각 / ↘열세 / ⚠상성 열세** 배지 + "어디에 강한지" 1줄, 누르면 **상성 도감**(13개 상대 포메이션), 스카우팅 리포트에 상성 블록(점수·이유·추천 지시), 경기 중 상성 적중 시 9분에 한 번 코치 한 줄. ⑤ **검증**: 약팀 62 vs 강팀 67 — 카운터 5-3-2(내려서고 역습) vs 4-3-3 **60경기 34승 12무 14패 = 승률 56.7% · 1.35-0.67골 · xG 1.14-0.58**, 같은 5-3-2를 하이 라인·전방 압박으로 쓰면 **25.0%(20경기)**, 4-4-2 다이아 vs 4-3-3 **17.9%(28경기)**, 동급 62v62 **1.62골 · 0:0 12.5%**. 같은 4-3-3에서 라인 올리기/내리기 = 라인 74 vs 105 · 슛 3.3 vs 2.2, 좌/우 루트 = 왼쪽 패스 58.5% vs 14.7%. 공 8.3px · 오프셋 3.71 · 화살표 0.46/1.25px(v72) 회귀 통과 · `v74_check` **43/43 + 5/5 PASS**(ver·mu·ball·ui·regress / tactics) |
| 이전 버전의 한 줄(v73) | **공이 진짜로 차이고 굴러간다 · 크로스가 예리하게 내려꽂힌다** — 호진님: *"진짜 포켓리그 스토리식 '톡 차고 → 굴러가고 → 따라가서 다시 톡' 물리"* + *"난 그것보다 크로스 패스를 말하는거야"*. ① **드리블 스프링 제거**: v72까지 `updateBall(dt)` 이 공을 발 앞 고정 좌표에 `exD*6.4` 스프링으로 매달아 끌고 가 **투명 막대기에 매달린 것처럼** 미끄러졌다 → 자석을 끊고 **이산 터치(톡) + 자유 굴림**으로 바꿨다. `ball.tapT`(쿨다운 0.28~0.36초)·`ball.tapSide`(좌우발 교대) · 톡 속도 `선수속도×1.45+4.2` · 미세 수직 바운스 `vz 2.6~3.4` · 터치 사이 잔디 마찰 `exp(-3.6dt)`(공중 `exp(-2.0dt)`) · 중력 26·지면 반발 0.32. ② **따라잡기**: 공이 1.5유닛 밖이면 `movePlayer` 가 진행 방향을 공 쪽으로 돌리고(3.7유닛이면 완전히) 이동 상한을 `max(드리블목표, 공거리)`로 잡아 — **달리는 채로** 따라붙어 다시 찬다(3.8유닛 초과 시 발 방향 속도로 회수, 위치 이동 0). ③ **실측 파형**: 1/60초 엔진 프레임을 0.12초 간격으로 다시 샘플 — 드릴 **1.79 ↔ 3.00유닛** 왕복(터치 간격 0.35~0.55초 · 거리 SD **0.66**), 실경기 9구간 **1.75 ↔ 4.25**(톡 17회/14초). 같은 하네스의 v72는 **2.59~2.63 고정 · SD 0.01** = 자석. ④ **크로스 궤적**: `kickBall` 의 로프트가 `vz = g·dur·(0.48~0.70)` 이라 **체공이 이동 시간의 0.96~1.40배** — 크로스가 목표에 닿고도 최고점 **24.0유닛**(화면 73px)·도착 높이 **20.2유닛**에 떠 있었다. 로프트 전용 중력 `V73.passG = 62` + **체공 시간배율**(크로스 1.40 · 스루 1.22 · 전환 1.45~1.55 · 세트피스 크로스 1.45)로 바꿔 최고점 중앙 **4.95유닛**(13px)·도착 높이 **4.73** — **최고점이 비행의 78% 지점**이라 박스로 **내려오면서** 들어간다. ⑤ **패스 속도**: `clamp(dist×2.15, 30, 66)` → **`clamp(dist×2.35, 34, 74)`**, 땅볼 감속 곡선 `1.42→0.58` → **`1.34→0.66`**(도착 속도 = 평균의 0.66배, 9.1유닛 패스를 0.27초) — 발끝을 떠나 시원하게 미끄러지다 리시버 발밑에 안착. ⑥ **검증**: 로컬·라이브 844×390 **콘솔 error 0 · pageerror 0 · HTTP 4xx 0** · 밸런스 A/B(90분 ×12) **1.50골**(슛 7.8 · xG 1.57, 같은 하네스 v72 1.42골·8.8·1.65) · `preview/v73/`(`v73_tap_strip.png` · `v73_crossclose_0.png` · `v73_final_DRILL.json` · `v73_flights.json`). |
| 이전 버전의 한 줄(v72) | **공이 작아지고 발끝에 붙는다 · 전술 표시가 얼굴을 덮지 않는다 · 경기 BGM이 진짜로 나온다** — 호진님: *"포켓리그 스토리 영상처럼"*(`tmp/video_frames/frame_05.jpg`) + 단단 QA 3건 + *"경기 bgm도"*. ① **공 −28%**: `ballBaseR` `max(2.15, W/108×0.36)` → **`max(1.6, W/108×0.26)`** — 중계 줌 2.8에서 화면 지름 **12.1 → 8.6px**(선수 원 18.8px의 46%). 작은 공에서 무늬가 '검은 점'이 되지 않게 가운데 오각형 0.38→**0.26**·농도 0.90→**0.80**. ② **발끝 드리블**: 발 앞 `5.0+min(1.35,…)` → **`2.5+min(0.65,…)`**, 정지 3.6 → **1.8**, 옆 1.5 → **0.95**, 방향 전환 우회 0.85 → **0.55**, 목표 당김 5.6 → **6.4**, 속도 상한 `×1.25+2.0` → **`×1.15+1.4`** — 실측(같은 캐리 표본 63) 월드 오프셋 중앙 **5.50 → 2.87** · p90 6.75 → **4.63**(화면 **7.1px**, v71 대비 **−48%**). 공 중심이 선수 원 가장자리에 닿아 '발끝에 톡톡'. ③ **전술 화살표(`ovRuns`)**: 이 레이어는 `ctx.scale(cam.z)` 안이라 월드 두께가 화면에서 cam.z배 — v71의 1.7은 화면 **4.6px 굵은 띠**였다. `alpha 0.88→**0.46**`, 두께 **1.25/cam.z**(화면 1.25px), 화살촉 5.6→**5.0/cam.z**, 출발점을 **발끝 앞 2.2 월드**로, 도착 표적은 실선+점선 얇은 링(0.42/0.24), 수비라인 점선 0.34→**0.22**. ④ **말풍선**: 머리 위 여백 **6→11·uk**(겹침 스택 포함), 배경 **0.92→0.74**, 테두리 1.1→**0.9**, 높이 1.78→**1.70** — 폰트·패딩·모서리 규칙은 그대로라 **최소 여백 3.2px·글자 잘림 0** 유지. ⑤ **경기 BGM 무음 복구**: `js/bgm.js` 의 `stepMatch` **정의가 통째로 사라져**(`tick` 의 try/catch가 ReferenceError를 삼킴) v56~v71 경기 BGM이 무음이었다 — 수정 전 라이브 실측 `notes 3→3 · peak 0`. A단조 132BPM 16마디를 실제로 연주하는 `stepMatch`를 작성(4온더플로어 킥·2·4박 스네어·8/16분 하이햇·`MAT_BS` 8분 신스 베이스·오프비트 기타·`MAT_ARP` 16분 플럭·옥타브 리드·크래시/필인) → **notes +132/10초 · peak 0.579 · gain 0.82**. ⑥ 서비스워커 `addAll` 이 **v69 캐시 버스터**로 낡아 404가 나던 것도 `?v=72&b=75` 로 정리. ⑦ 검증: 로컬·라이브 844×390 **콘솔 error 0 · pageerror 0 · HTTP 4xx 0** · 밸런스 **2.10골**(같은 하네스 v71 1.60골 · 슛 8.7 vs 9.0 · xG 1.75 vs 1.81) · 스크린샷 `preview/v72/`. |
| 이전 버전의 한 줄(v71) | **공이 살아 움직인다 · 선수가 관성으로 뛴다 · 박스가 진짜 축구처럼 움직인다 · 기술명이 깔끔해진다** — 호진님: *"좋아 이제 공 움직임하고.. 선수 움직임. 기술쓸때 기술이름 이상한거랑 그런것만 손보면 되겠어"* + 《포켓리그 스토리》 17초 영상 *"공 움직임이 더 중요해 여기선 뚝뚝 끊기는 느낌도 없고"*. ① **터치&롤 드리블**: 매 프레임 '발 앞 목표'로 위치를 지수 보간(18/s)하던 스프링을 없애고, 공은 자기 속도(선수 속도 + 위치 오차)로 굴러가며 발 앞 **5~6.4 유닛(화면 11~14px)**을 유지한다 — 실측 안정 구간 303프레임 **이동 저크 p95 0.012 · 프레임 최대 0.38**. ② **공 크기·명암**: 반지름 1.9 → **2.15px**(선수 원의 약 55%), 외곽선 0.85 → 0.55, 가운데 오각형 축소 — 2.6배 확대에서 '검은 점'이 아니라 **흰 공**으로 읽힌다. ③ **높이 그림자**: 고도에 비례해 공 반지름 +52%·그림자 확산 +72%·농도 0.47 → 0.12, 땅볼은 그림자가 공 바로 아래 좁고 진하게. ④ **첫 터치 흐름**: 받은 공이 제자리에 뚝 서지 않고 **들어온 방향으로 0.42초 흘러간다**(쿠션 트래핑 smoothstep · 프레임 상한 1.05로 완화). ⑤ **선수 관성**: 속도 벡터를 지수 보간(8.2/s, 방향 반대면 −45%)하고 도착 감속·데드존을 넣어 **한 프레임에 뚝 끊기지 않는다**. 조깅(×0.90)↔스프린트(×1.08) 완급 + 보폭 탄동·먼지 강화. ⑥ **박스 움직임**(영상 분석): 최종 3분의 1에서 최전방이 **골 에어리어(5.2) 문전 슬롯**으로 쇄도, 공이 박스에 들어오면 **CB 2명이 골문 앞 각도를 몸으로 차단**(동시에 1명만 압박), **GK가 공 거리에 비례해 골라인을 떠나 각도를 줄인다**(깊이 6.4 → 최대 13.4, v70은 부호 버그로 늘 골라인). ⑦ **말풍선 잘림 0**: 둥근 모서리 반지름이 높이(5.7px)보다 커서 글자 양끝을 덮던 버그 수정 — 폰트로 폭을 재고 좌우 패딩 8.2·uiK, 반지름 ≤ 높이/2. 실측 **최소 여백 3.18px**, 사각형 겹침 계산으로 위로 쌓고 같은 문구 1.6초 게이트. ⑧ **기술명 전수 정리**(중거리 대포알 슛 → 중거리 슛, 가짜 9번 → 폴스 나인 등 14건) · 패스 예고선 얇게. ⑨ 62v62 **36경기 2.03골** · v70 카메라(줌 2.60·토큰 0.30)·v69 10v11·v67 라인·v66 크로스존 회귀 통과 · `v71_check` **PASS**(bubble 7 · ball 12 · move 9 · box 8 · smooth 7 · regress 10 · ui 10). |
| 이전 버전의 한 줄(v70) | **화면이 경기장이 아니라 '공 주변'으로 꽉 찬다 · 카메라가 공을 따라 두 축으로 움직인다** — 호진님: *"내가 바라는건 이렇게 큰 맵인데 왜 못해?ㅜ"*(《포켓 리그 스토리》 캡처 3장). ① **중계뷰 줌 1.42 → 2.60배**(찬스 2.80 · 골 2.90 · PK 2.86 · 슛 2.82 · 마무리 2.78): 한 화면에 피치의 **1/3~1/2만** 담겨(가시 246×128 레이어px) 페널티박스·센터서클·터치라인이 화면을 채운다. ② **공 중심 2축 트래킹**: `cam.x`·`cam.y` 모두 공을 lerp(7.0)로 따라가고, 카메라 중심을 **피치 다이아몬드 안쪽 마름모**(`|dx|/ax+|dy|/ay ≤ 1`, `CAM_PAN 1.12`)로 클램프 — 90분 실측 **화면 잔디 점유율 평균 85%**(최저 56%) · 공이 화면 밖으로 나간 프레임 **0/90** · 좌우 188px·상하 182px 패닝. ③ **토큰 0.49 → 0.30**: 화면상 선수 지름 **16.8 → 18.8px**로 유지하면서 선수 사이 간격이 1.83배로 벌어져 레퍼런스처럼 시원해진다(링 두께·이름표·GK 뱃지는 `uiK 0.612`로 화면 두께 그대로). ④ **정적 레이어 2.8배 해상도**(`pitchLayerScale`, 4096px·9M px 상한): 2.6배 확대에도 잔디 줄무늬·라인·관중석이 뭉개지지 않는다. ⑤ **전체 뷰 토글 유지**(`🗺 전체` = 줌 1.0 · 토큰 0.66 · 22명 포메이션 한눈에) · **사선/기본 두 뷰 모두 초대형 피치** · **미니맵 없음**(v66 지시 유지). ⑥ 엔진 무변경: 62v62 **36경기 2.06골**(v69 2.08) · v69 퇴장·v67 수비라인·v66 크로스존 회귀 전부 통과 · `v70_check` **76/76 PASS**(라이브 5/5). |
| 이전 버전의 한 줄(v69) | **10명이면 진짜로 밀린다 · 강팀은 포메이션대로 뛴다** — 호진님: *"한명이 퇴장을 당했는데도 내가 압도하던데? … 정말 전술대로 움직이는지 포메이션대로 움직이는지 진짜 프리미어리그 강팀의 포메이션처럼 케릭들이 움직이는지 확인후 업데이트 해줘. 바둑알이지만 정말 축구를 만들고 싶어ㅜ"*. ① **수적 열세 현실화**: 매 틱 `activeCount(side)` 로 인원을 세어 한 명이 적으면 ⑴ 남은 선수가 더 뛴다(**체력 소모 ×1.18**) ⑵ 대형이 **4-4-1 컴팩트 두 줄**(블록 은행 −30% · 폭 −12% · 라인 −3.5)로 내려선다 ⑶ **압박 인원 1명·압박 지표 −16** ⑷ 패스 지원이 **3명 → 2명**, 패스 오차 **×1.22**, 압박받으면 **걷어내기 +0.16** ⑸ 박스 슬롯 **4 → 2**, 침투 인원 **1명** ⑹ `numK` 로 경합·점유·xG·슛 빈도 **−13%** — 결과적으로 10명 팀은 **슈팅 5.5 → 3.1 · xG 0.56**(v68 대비), 같은 전력 상대에 **1승 3무 4패**. ② **수적 우위**: 마크·견제가 없는 **프리맨에게 패스 가산 +11**(경기당 154회), 박스 슬롯 **+1**, 커버 압박 2명, 경합·xG +13%. ③ **포메이션 인 포제션 대형**: 4-3-3 = **2-3-5**(DM 원볼란치 축 43% · 8번 하프스페이스 55% · 풀백 63~69% · 윙어 86%), 4-2-3-1 = **더블 볼란치 삼각 + 10번 포켓**(AM 70~76%), 3-5-2·3-4-2-1 = **3백 넓게(20/46/80) + 윙백 터치라인(6/94) + 투톱 채널(42/58)**, 4-4-2 = **두 줄 유지 + 투톱 짝**(하나 내려오기 68% / 하나 뒷공간 90%). ④ **전술별 움직임**: 티키타카는 지원 삼각을 좁히고 세 번째를 **대각선 하프스페이스**로(삼각 성립 74% · 평균 패스 20.8), 역습은 탈취 후 **5.2초 전방 스프린트 창 + 스루패스 +14**(스루 비중 14.1% · 롱패스 63%), 측면은 윙어 옆 **2대1 안쪽 지원**. ⑤ **볼-사이드 슬라이딩**: 수비 블록 전체가 공 쪽으로 최대 ±5 횡이동하며 중앙을 먼저 잠근다. ⑥ **v67 보존**: 라인 상한 45/46/50 · `SEP_K 2.08` · 공 소유자 쌍 1.30 · v66 크로스존 발 슛 0. **62v62 12경기 2.08골 · 0:0 8% · 슛 11.1**(24경기 2.08골) · `v69_check` **전 모드 PASS**(red 12/12 · shape 10/10 · balance 4/4 · regress 7/7 · ui 15/15) |
| 이전 버전의 한 줄(v68) | **로비가 게임에 어울리는 화면이 된다** — 호진님: *"이것보다 더 업그레이드 / 너무 지저분하지 않게 깔끔하게 / 메뉴 같은 건 첫 번째, 우리 게임이랑 어울리는 건 두 번째 같아ㅋ"*. ① **첫 화면 = 844×390 벤토 대시보드**: 왼쪽 큰 **다음 경기 히어로**(야간 에메랄드 스타디움 + 기존 SD 에이스 · `1/38R` · 우리 vs 상대 엠블럼·전력 · 전력/조직력/포메이션/컨디션 배지 · 상대 스카우팅 한 줄 · 골드 `⚽ 킥오프` CTA · `리그 순위표 · 상대 스카우팅 · 전술 카드` 보조 링크), 오른쪽 **2×2 카드**(나의 팀·전술 / 유소년 아카데미 / 명예의 전당·기록 / 이적시장·스카우트 — 제목 + 한 줄 요약 + `›` 만). 첫 화면 **스크롤 0**(844×390·844×360·915×412 실측). ② **다크 에메랄드 글래스 + 골드 통일**: 좌측 5탭 레일 **54 → 64px**(활성 = 골드 테두리·골드 아이콘·왼쪽 골드 노치), 상단 헤더(구단 엠블럼·시즌/순위·금화·팬·음소거)까지 같은 톤. ③ **초보 4단계 가이드 접기**: 첫 화면을 반 이상 덮던 흰 박스를 없애고 헤더 **`? 가이드` 버튼 안의 진행 배지 `n/4`** → 누르면 4단계 체크리스트 **모달**(`열기`/`킥오프`/`? 도감` 그대로, 단계 완료 시 배지 즉시 갱신, [킥오프]는 모달을 닫고 경기 진입). ④ **전용 로비 아트 5장** `assets/lobby/*.webp`(야간 스타디움 1280×853 · 라커룸 전술판 · 야간 유소년 훈련장 · 골든 트로피 룸 · 이적 스포트라이트 무대, 총 246KB · 텍스트 0) + 다크 오버레이. ⑤ **기능 보존**: 순위표·스카우팅 리포트·전술 카드 덱·시즌 기록·FA컵·대륙 챔피언스·CWC·라이벌·PvP·챌린지는 아래 **'구단 정보' 크림 시트**(3열 그리드)로 이동, 시즌 종료 히어로(`FINAL · 새 시즌 시작`), 컨디션 낮을 때 **무료 휴식**, 대기 중 **🎉 라커룸 이벤트** 버튼 유지. 경기 엔진·주급·GTM은 무변경. `v68_check` **78/78 PASS**(ver 13 · lobby 20 · guide 13 · nav 8 · kickoff 3 · layout 27 · asset 5 · shot 4 · 공통 3 → 78) |
| 이전 버전의 한 줄(v67) | **수비라인은 하프라인을 넘지 않는다 · 22명이 다시 퍼진다** — 호진님(90+1' 속초전 캡처): *"아직도 상대편은 몰려있는게 심하고 밑에 수비라인이 하프라인까지 올라옴"*. ① **수비라인 깊이 상한**: `lineYOf` 의 `clamp(depth, 5, 62)` 를 전술별 상한으로 바꿨다 — **일반·수비·전방압박 45 · 공격 46 · 총공세 50**. `blockOf`(3줄 블록)도 **47(총공세 50)**, 오프사이드 트랩 49 에서 멈춘다. 총공세·압박 카드·라인 올리기·트랩이 겹쳐도 최후방 라인이 하프라인(깊이 60)에 닿지 않는다. 실측(상대 총공세 강제) **블록 50 · lineYOf 50**(상한을 풀면 **블록 62 · lineYOf 60** = v66 그대로). ② **스페이싱**: `SEP_K` **1.62 → 2.08(＋28%)** 로 화면 최소 간격을 v65보다 넓히고, **공 소유자와의 쌍만 1.30** 으로 풀어 수비수가 실제로 붙어 압박·태클할 수 있게 했다(이 한 줄이 없으면 태클이 0%가 되어 골이 1.2골로 떨어진다 — A/B 확인). 박스 안 쌍은 0.82 유지. ③ **상대 뭉침 완화**: 공 쪽 압축 계수 ×0.80 · 수비 끌림 5.2 → 4.6 · 압박 반경 7.6+press×0.150 → 7.2+press×0.135 · 공에서 먼 선수의 복귀(holdSpan 1.15). 실측 62v62 **30경기 1.70골 · 0:0 10% · 슛 10.6 · xG 1.85**, 붙은 쌍 **0.1%**, 같은 편 최근접 **61.9px(v66 55.2)**, 공 주변 5명+ **21.8%(v66 41.8%)**. `v67_check` **120/120 PASS**(ver 12 · size 15 · line 13 · space 11 · cross 10 · leak 5 · cam 6 · regress 16 · layout 15 · balance 7) |
| 이전 버전의 한 줄(v66) | **크로스 자리에서는 때리지 않는다 · 미니맵 없이 경기장을 크게** — 호진님: "크로스 자리에서 그냥 슛을 때려.. 정말 축구같지가 않아ㅜ / 미니맵은 없애고 축구장은 더 키워 / 줌이 아니라 경기장을 크게는 안 돼?" ① **크로스 존(사각지대) 슛 금지**: 골라인 쪽 측면(`\|x−50\| > 21` ≈ 14m)에서 골문 26 이내는 골문이 좁게만 보이는 자리다. 여기서 **발 슛을 원천 차단**하고 **① 골문 앞 컷백(받은 동료 원터치) ② 공중 크로스(헤더·발리) ③ 안쪽 컷인 드리블 → 각이 열리면 즉시 슛**으로 이어 간다. 예외는 골키퍼가 비어 있는 **5m 이내 빈 골문**뿐. 62v62 30경기 **사각지대 발 슛 0건**, 골문 26 이내 발 슛의 최대 측면 이탈 **20.0~20.9 ≤ 21**(블록을 풀면 36.7~43.4까지 튀어나온다 = A/B 증거). ② **우하단 미니맵 완전 제거**(`drawIsoMinimap` 삭제 · `v63t.mm` 0) — 경기 화면 우하단이 트였다. ③ **경기장 확대(줌 아님)**: 캔버스 **616×328 → 641×334**(사이드 패널 27% → 24% · 상단 36→32 · 하단 26→24px), 피치 **394×315 → 411×329(캔버스 세로 98.5%)**, 선수 토큰 **0.62 → 0.49(−21% · 화면 지름 14.9 → 11.8px)** — 중계 줌은 **1.42 그대로**(호진님 "줌이 아니라"). 스타디움 트랙·관중석 여백도 19~54 월드로 당겨 잔디가 화면을 더 쓴다. ④ **밸런스**: 사라진 사각지대 슛을 실제 축구 루트로 되돌려 같은 시드 게임 경로 대조 **v66 1.25골 · xG 1.03 vs v65 0.81골 · xG 1.12**, 62v62 **1.5~1.7골**. `v66_check` **65/65 PASS** |
| 이전 한 줄(v65) | **공격이 한쪽 레일로 굳지 않는다** — ① 반대편 전환 패스(`\|Δx\|` 30 초과 · 열린 자리 +8.5) ② 고립 선수 보정(팀 평균 리시브보다 적으면 최대 +6) ③ 윙백·2선 오버래핑 침투 ④ 네 가지 루트(측면 돌파·크로스 / 뒷공간 스루 / 측면 컷백 → 아크 중거리 / 박스 2:1 원투) ⑤ `SEP_K 1.38 → 1.62` 스페이싱(붙은 쌍 1.4% → 0%). 상세는 2-34절 |
| 이전 한 줄(v64) | **주급은 등급이 아니라 능력치가 정한다 · 매 라운드 빠져나간다** — ① `DS.wageOf` 가 이적료×3.5%·등급 배율(rarK 0.85~1.55)·나이 보정을 버리고 **순수 OVR 하나**로 주급을 낸다(`(OVR/55)^3.1 × 4200 × 0.035 × 0.34`, 10원 단위). 같은 능력이면 동·은·금·레전드, 19세·34세가 **같은 주급**이다. 실측 곡선 OVR 55=50 · 58=60 · 65=80 · 70=110 · 80=160 · 85=190 · 90=230원/인. ② **매 리그 라운드 실제 정산**: `finishMatch` 가 `kind==='league'` 일 때 1군(선발 11+벤치 7) 주급 합계를 `S.money` 에서 빼고, 잔액이 모자라면 0원까지만 지급한 뒤 **"자금 부족 · 주급 일부 미지급"** 토스트와 결과서 경고를 남긴다(파산 락 없음). PvP·S매치·챌린지·FA컵·타워는 리그 라운드를 쓰지 않으므로 **주급도 0**. ③ **결과서**: 수석코치 한 줄 아래에 `주급 정산` 카드 — `경기 수입 +X · 선수단 주급 -Y · 순수익 ±Z`(부족분이면 `일부 미지급` 줄), 하단 요약도 `보상` → `순수익`. ④ **마이팀**: 상단 줄에 `주급 -1,050` 배지 + KPI 카드 아래 `라운드당 주급 -1,050원 · 1군 18명 · 매 리그 라운드 차감` 줄. ⑤ **밸런스 실측**(경기 수입은 한 줄도 안 건드림): 초반 스쿼드(OVR 53~65) 2부 38R **수입 69,427 · 주급 44,620 = +24,807 흑자**, OVR 85 18명 1부 38R **수입 87,268 · 주급 129,960 = -42,692 적자** — 레전드 도배 억제. `v64_check` **64/64 PASS** |
| 이전 한 줄(v63b) | **사선 경기장이 위아래로 길게 선다** — 호진님 피드백 "세로가 더 길어야 할 것 같아"에 따라 렌더 계층의 사선 세로 눌림을 **0.56 → 0.80**으로 올렸다. 피치 다이아몬드가 납작하게 눕지 않고 코너·페널티박스·골문 앞 공간이 세로로 깊게 읽힌다(전체뷰 가로:세로 **1.79 → 1.25**, 피치 세로가 캔버스 세로의 **315/328 = 96%**). ① 경기 화면 상단 바 **40 → 36px**, 하단 캐스터 바 **30 → 26px**(터치 영역 30px·viewport meta 유지)로 피치 캔버스 세로 **320 → 328px** ② 사선 스타디움 최외곽에 **'경기장 밖 어둠' 링(120 월드)** 을 깔아 다이아몬드가 캔버스 네 모서리를 덮게 → **코너 4방향 × 배율 3종 배경 누출 0px**(자홍 센티넬 픽셀 계측) ③ 압박 존 지면 링 세로 반지름을 `tilt` 에 맞춤 ④ v63 기능(사선/기본 토글 · 공 추적 카메라 · 미니맵) 그대로. `v63_check` **53/53 + 90분 완주 6/6 PASS** |
| 이전 버전의 한 줄(v63) | **경기장을 비스듬히 내려다본다** — 경기 엔진은 그대로 두고 **렌더 계층만** 45° 사선(아이소메트릭) 투영으로 교체. ① **사선 피치**: 월드(x=폭 0~100, y=공격축 0~120)를 45° 돌리고 세로를 0.56배로 눌러, 잔디 12단 줄무늬·터치라인·하프라인·센터 서클·페널티 박스(18.9)·골 에어리어(6.3)·스팟(12.57)·페널티 아크·코너 아크·코너 플래그를 사선으로 그린다 ② **입체 골대**(포스트+크로스바+백프레임+그물+그림자)와 **관중석 5겹·펜스·러닝 트랙·LED 광고판**이 피치를 감싸 **카메라를 코너·골라인 끝까지 몰아도 배경 누출 0px** ③ **공 추적 카메라**: 기존 v52 Lerp 추적·찬스 줌(1.42→1.50~1.56)을 그대로 쓰되 클램프를 화면 사각형 안으로 ④ **우측 하단 전체 미니맵(레이더)**: 사선 피치 아웃라인 + 하프라인 + 센터 서클 + 양 팀 22점(우리 파랑/상대 빨강, 캐리어 흰 링) + 공 + 지금 카메라가 보는 사각형 ⑤ **시점 전환 [📐 사선]/[▭ 기본]**: 상단 HUD 컷인 토글 옆, 클릭 즉시 전환, `localStorage['ds63.view']`로 유지(기본 = 사선) ⑥ **정합 수정**: 화면 x=공격축 전제로 좌/우를 그리던 침투 화살표를 월드 전진 방향 투영 각도로 회전, 골망 출렁임은 골라인 각도로 회전, 레이어 정렬은 화면 깊이 순. `v63_check` **45/45 PASS** · 토큰/공/궤적/스파크/헤더 솟구침은 `scr()` 한 곳에서 자동으로 같은 좌표계를 쓴다. |
| 이번 버전의 한 줄(v60) | **감독은 능력치가 아니라 전술로 다르다 · 시즌은 100개를 견딘다** — ① **감독 능력치 완전 동등화**: 50명 전원 특기 **2종 × 3 = 총 6점**(등급 격차 제거) · 육성 배율도 전원 동일(선수 EXP ×1.12 · 유소년 ×1.28). 등급(동/은/금/레전드)은 **경력 표시**일 뿐 성능 서열이 아니다. ② **전술 3축**: 모든 감독이 **수비/압박 스타일**(`press` 전방 압박 / `counter` 선수비 후역습 / `possession` 점유 조르기 / `direct` 직선 롱볼) + **주 공격 루트**(`center` 중앙 2:1 침투 / `wing` 측면 크로스 / `half` 하프스페이스·컷백 / `target` 타겟맨 롱볼) + **변형 대형**(측면 플랫·좁은 다이아·하이 라인·로우 블록 등 8종)을 갖고, `match.js` 의 `styleOf(side)` 한 곳에서 전술 철학 위에 얹혀 **수비 라인 높이(±13) · 압박 인원/반경 · 두 줄 블록 간격 · 롱패스/크로스/스루패스 비중 · 슈팅 성향**이 실제로 바뀐다(우리 감독 + 상대 AI 감독 양쪽). 추천 롤을 쓴 선발 수만큼 태클·xG 시너지, 추천 카드는 **지속시간 +18%**. ③ **포메이션 세분화 42종**: 14가족 × (원형 + 수비형 `-D` + 공격형 `-W`). 호진님 지정 `4-4-2D`(**ST2·CM2·DM2·CB2·LB·RB**) / `4-4-2W`(**ST2·AM2·DM2·CB2·LWB·RWB**)를 비롯해 4-3-3·4-2-3-1·3-5-2·5-3-2·4-1-4-1·4-2-2-2·3-4-2-1·4-2-4 과 변칙 5가족까지 11명 구성이 서로 다르고, 50명 감독 전원이 자기 3축에 맞는 변형을 **주 포메이션**으로 갖는다. ④ **100시즌 장기 순환**: 매 시즌 **AI 동반 성장**(리그 상향 평준화 + 신흥 강호 +2~3 · 세대교체 -2 · **AI 원더키드** 1명), 대륙 챔피언스 우승/결승 → 다음 시즌 **세계 클럽 월드컵**(8팀 8강, 우승 48,000), **5·10시즌 특수 룰 시즌**(U-21 3명·베테랑 2명·아카데미 2명 중 선택, 위반 시 xG -8%·패스 오차 +5%, 달성 시 최대 28,800 + 명성 48), **영구 결번·레전드 동상**(100경기/5시즌 레전드 은퇴 → 등번호 결번 + 훈련·사기·유소년 +1%씩, 최대 +5%), **100시즌 기록실**(연대기 100줄 · 통산 TOP10), **감독 3년 계약**(만료 시 재계약 / 2부 몰락 명문·1부 새 도전 이적 = 새 챕터, 명성·연대기 유지). `v60_check` **121/121 PASS** · `v59_check` 59/59 · `v58_check` 70/70 · 12경기 **1.4~2.2골**. |
| 이번 버전의 한 줄(v62) | **결정적 순간은 느리게, 웹툰처럼 크게** — ① **완급 조절**: 페널티박스 안 결정적 슛·1:1 칩·PK 순간에 **0.45~0.55초 슬로우**(`k 0.32~0.38`). 슬로우 중에는 배속 영향을 **6분의 1만 남겨**(`v62EffK = (1 + (speed-1)×0.15) × k`) **×3 배속에서도 실효 0.46배** — v61까지는 `3 × 0.34 = 1.02배` 라 2~3배속에서 슬로우가 사실상 사라졌다. 쿨다운 6초 · 박스 밖은 확률제라 경기가 늘어지지 않는다. 실측(×3) 경기 시계 **1.66 → 0.27 분/초**. ② **헤더 경합 타격감**: 공중볼 경합(코너·크로스)에서 두 도트가 **공중으로 솟구치고**(`v62lift` 를 hop 에 더하고 **그림자는 잔디에 남긴다**) 머리가 맞는 지점에 **공중 임팩트 링 + 잔디 충격파 링 + 스파크 + 미세 셰이크**(`kickCam(1.15, 0.15)`). ③ **웹툰 컷인 4종**: 한국 스포츠 웹툰 화풍 800×533 WebP **`assets/cutin/`**(`cutin-goal-shot` 🔥 GOAL! · `cutin-gk-save` ⚡ SUPER SAVE! · `cutin-header` 🦅 HEADER! · `cutin-celebration` 🏆 CELEBRATION!) — 골·PK 선방/슈퍼세이브·헤더 골/결정적 헤더 찬스·85분 이후 극장골에만 **1초** 와이드 사선 카드 + 효과선 + 자막. **터치 즉시 스킵** · 상단 HUD **`컷인 ON/OFF`**(기본 ON, localStorage 유지). 경기 시뮬을 멈추지 않고, 웹툰 카드가 뜬 골은 초상화 골 컷인을 생략해 둘이 겹치지 않는다. `v62_check` **50/50 PASS**. |
| 이번 버전의 한 줄(v61) | **패시브는 8종이 아니라 24종 · 골키퍼에게도 자기 패시브가 있다** — ① **선수 전용 패시브 8종 → 24종**: 골키퍼 전용 6종(`gk_spider` 거미손 · `gk_sweeper` 스위퍼 키퍼 · `gk_pk` PK 수호신 · `gk_aerial` 공중 장악 · `gk_counter` 역습 시발점 · `gk_commander` 최후방 조율)과 필드 10종(`winger` 측면 돌파 · `aerial` 공중전 지배자 · `gegenpress` 게겐프레싱 · `killpass` 킬패스 장인 · `intercept` 인터셉트 달인 · `phantom` 팬텀 드리블 · `marking` 대인 마크 · `transition` 트랜지션 · `versatile` 멀티 롤 · `supersub` 슈퍼 서브)을 더해 **필드 18종 + GK 6종**. 모든 패시브는 Lv.1~3 수치가 `js/match.js` 판정에 직접 들어간다(슛 xG·패스 오차·태클·차단·공중볼·파울 유도·선방·PK·배급·교체 투입까지). ② **GK 전용 게이트**: GK 6종은 `want:['GK']` + `gk:true` — 골키퍼만 장착할 수 있고, 다른 포지션 모달에서는 `GK 전용` 배지 + `GK 선수만` 잠금으로 보인다. 골키퍼는 **거미손·스위퍼 키퍼가 처음부터 해금**(스타터)이라 시작하자마자 2칸을 채울 수 있다. ③ **찾기 쉬운 선택 모달**: 24행을 **포지션 적합 우선**으로 정렬하고 **전체 / GK / 공격 / 미드 / 수비** 필터 칩(개수 표기)을 붙였다. 전술 연구소는 `🎖 선수 전용 패시브 n/19` · `🃏 전술 효과 n/3` 구역으로 나눴다. ④ **공중볼 고도 연출**: 뜬 공은 고도에 따라 **반지름 +45%**(원근), 바닥 그림자는 **넓게 퍼지며 옅어졌다가** 착지 직전 수축·진해지고, `zpx>10` 로빙볼에는 **착지 예상 링**이 그려진다(`ballAirLook()` 한 곳에서 계산 → 그리기와 검증이 같은 값). `v61_check` **59/59 PASS**(라이브 16/16) · 12경기 1.33~2.33골(v60 1.33~2.08 동일 대역). |
| v60 한 줄(이전) | **포지션 변경은 등급값** — 1군 포지션 변경 1회 비용을 선수 등급별로 나눴다(호진님 지시): **동 2,500 · 은 4,000 · 금 6,000 · 레전드 9,000원**(`DS.POS_CHANGE_COSTS` · `DS.posChangeCostFor(p)`, 등급을 모르는 옛 세이브·비정상 값은 **5,000 fallback**). 그래서 상세창 `POSITION` 밴드가 **`🔄 포지션 변경 · 2,500원 (동 등급)`** 처럼 지금 선수의 금액과 등급을 먼저 말하고, 바로 아래 **등급별 비용표 4칸(동 2,500 · 은 4,000 · 금 6,000 · 레전드 9,000)** 에서 내 등급이 초록으로 강조된다. 버튼(`2,500원으로 CM 변경`) · 금화 부족 판정(`금화 부족 · 9,000원 필요`) · 실제 차감(`S.money -= cost`) · 토스트(`-9,000원`)가 모두 그 등급의 금액으로 움직이고, 초보 도감 스쿼드 탭에도 같은 표가 한 줄 들어갔다. GK 잠금(v58)과 필드 칩 12종은 그대로. `v59_check` **59/59 PASS** · `v58_check` 회귀 **70/70 PASS** · 12경기 2.0~2.3골. |
| v58 한 줄(이전) | **골키퍼는 골키퍼답게, 필드 선수는 GK를 모른다** — ① **일반 필드 선수 GK 능력 완전 제거**: `DS.SUBSTATS` 에서 `gk`(GK 선방)를 빼고 필드 선수는 **7종**(스피드·체력/몸싸움·결정력·패스/시야·드리블·크로스·수비/태클)만 계산·표시 (상세창 `subStatHTML` · 이적시장 `subStatLine` · 레벨업 보너스 · 롤 진화 안내). 적성도 미니맵(`aptMap`)에서도 필드 선수는 **GK 칸을 그리지 않는다**. ② **골키퍼 전용 6대 세부 능력치**: `DS.GK_SUBSTATS` — **반사신경(ref)·핸들링(han)·공중볼(aer)·위치선정(pos)·킥·배급(kck)·1:1 저지(one)**. `s·t·p·tough·stamina·신장·set.ck` 에서 결정적으로 계산하고 `p.subB`(레벨업)·`p.roleBonus`(스위퍼 진화)를 GK 키로 매핑. 실제 경기 판정에 연결 — 반사신경은 근거리·박스 안 슛 xG(최대 ±10%), 위치선정은 중거리 슛 xG, 핸들링은 **쳐내기(세컨드볼) 비율**, 공중볼은 **코너·크로스 캐칭/펀칭**, 킥·배급은 **골킥·키퍼 패스 오차**, 1:1 저지는 **스위퍼 키퍼 1:1 승률**. GK 상세창은 적성도 미니맵 대신 **`🧤 골키퍼 전담 · 필드 포지션 변경 불가`** 배지 + 6종 칩, 이적시장 GK 카드는 금빛 6칩으로 필드와 구분. ③ **1군 포지션 변경은 필드끼리만**(호진님 확정): GK 선수는 칩 대신 잠금 안내, 필드 선수 칩 목록에서 `GK` 제외(12종), `doPosChange` 가 양방향 차단. `v58_check` **77/77 PASS** · 20경기 **2.04골**(v57 대역 유지). |
| v57 한 줄(이전) | **진화하면 뭐가 오르는지 다 보인다 · 한 번 오른 상승치는 안 사라진다** — ① **롤 진화 모달에 상승치 칩**: 롤마다 `+공격 7 · +결정력 8` 같은 **영구 상승치(`ROLES[].gain`)** 를 칩으로, 버튼 옆에 **진화 비용 `💰 900`** 을 붙였다(상단에 `보유 금화 · 진화 1회 900`, 현재 롤은 **`지금 롤` 태그 + 상승치 강조 + `지금 적용 중` 배너**). ② **11종 롤 전부 초보자용 움직임 설명** — '하프스페이스·수적 우위·빌드업·레이오프' 같은 용어를 걷어내고 **경기 중 어디로 뛰고 무엇을 하는지**를 `desc`(요약) + `run`(🏃 경기 중 — 장면) 두 줄로 풀었다. ③ **진화 상승치가 진짜 영구**: `p.roleBonus` 한 곳에 담고 `DS.statSheet()`·`DS.subStats()` 가 읽는다 → v56까지 `p.stats.atk/def` 를 직접 더해 **레벨업·특훈·시즌 전환의 재계산 때 덮어써지던 버그** 해결. 진화할 때마다 **새 롤 값으로 교체**(누적 없음)라 같은 선수를 A→B→A로 돌려도 상승치 펌핑 불가. `v57_check` **60/60 PASS**. |
| v56 한 줄(이전) | **경기 중엔 BGM만, 졸업은 시즌 끝에 직접** — ① 경기 내내 루프되던 **관중 함성 화이트노이즈**(저역 0.30 + 고역 0.05)를 **완전히 제거**하고(루프 미생성 · `SND.audioState()` ambSrc 0), 골 함성·주심 휘슬·킥/패스 같은 **순간 효과음만** 남겼다. ② **경기 BGM 0.62 → 0.82**, 하프타임 감쇠 0.82 → **0.94**(로우패스 980 → 2,400Hz) — 844×390 실측 최종 peak **0.34~0.61 · 클리핑 0**. ③ **로비 BGM 신곡**: F장조 **32마디 A-B-C-A'**(8마디씩 4구간) — 9th 포함 **5성부 패드** + 일렉트릭 피아노 컴핑·8분 아르페지오 + **림·셰이커 그루브** + 플럭/벨 멜로디 **4프레이즈**, C구간은 브레이크다운. `BASE.lobby 0.68`. ④ **유소년 졸업 선택**: 21세 유망주를 **자동 매각하지 않고** 시즌 시작 모달에서 **`2군 잔류 · 계속 키우기` / `매각 & 새 유소년`** 을 선수별로 고른다(잔류 = 아카데미 유지 · U-18 계속 육성, 매각 = 기존 졸업 이적료 + 새 유소년 충원). `v56_check` **64/64 PASS**. |
| v55 한 줄(이전) | **선발은 초록, 벤치 주황** — 이적시장 **선수 방출 · 내놓기** 목록 18명의 이름 옆에 **`선발`(초록) · `벤치`(주황) · `후보`(회색)** 뱃지를 붙이고, **선발 11명 행은 왼쪽 초록 띠 + 옅은 초록 배경**으로 강조해 실수로 내보내지 않게 했다. 카드 머리에 **`선발 11명 · 벤치 7명`** 범례와 **"선발을 내보내면 전력이 빠집니다"** 한 줄, **내 매물**·**정원 18/18 방출 시트**에도 같은 뱃지. 판정은 세이브의 `S.lineup`/`S.bench` 그대로라 옛 세이브도 보정 후 정확(16명 세이브 → 18명·선발 11·벤치 7). 844×390 방출 목록 18행 **행 높이 37px · 가로 넘침 0**, `v55_check` **27/27 PASS**. |
| v54 한 줄(이전) | **박스 안에서 끝낸다 · 능력치는 여덟 가지로 · 롤마다 다르게 뛴다** — ① **페널티 박스 깊이를 실제 규격(16.5m = 월드 18.9)으로 바로잡고**(v53 엔진은 11.5≈10m를 박스로 봤다) 박스 슬롯을 박스 안(니어·파 8.4 · 스팟 10.4 · 아크 18.0)으로 내렸다. 컷백·원터치 슛·박스 안 마무리로 **박스 안 슈팅 비중 13.9%(v53, 11.5 기준)/약 45%(16.5m 기준) → 62%**(새 기준) — 같은 잣대(11.5 이내)로는 12%, 6야드~스팟 근접 슛은 그대로. 62v62 **2.08~2.27골 · 0:0 5~10% · 슛 14.2** ② **8대 세부 스탯**(스피드·체력/몸싸움·결정력·패스/시야·드리블·크로스·수비/태클·GK선방)을 s·t·p에서 결정적으로 계산(저장 안 함 → 옛 세이브 100% 호환)해 상세·이적시장에 표시하고 경기 계수(±12~14%)로 연결 ③ **현대 롤 11종 경기 엔진 특이점** — 포처(라인 침투·박스 원터치) · 타겟맨(등지기·레이오프·공중볼) · 폴스나인(하강→침투) 추가, 초기 1군 베테랑·상대 AI도 롤 보유 ④ **레전드 필살기 4종**(⚡캐논 감아차기 · 🎯마에스트로 킬패스 · 🛡️절대 방벽 커트 · 🧤신의 선방) — 경기당 팀 2회·24초 쿨, 황금 컷인+피치 이펙트 ⑤ **유소년은 은 등급 이상만**(동 0% · 은 68% · 금 27% · 레전드 5%), **시즌 1명만 1군 승격**, 21세 도달 시 **OVR 비례 이적료로 자동 매각(졸업)** ⑥ **레벨업 보상** — 레벨마다 주 스탯 +1~2, Lv.3 롤 각성/집중력·체력, Lv.5 특화 +2, Lv.8 마스터 +1(OVR·잠재는 불변). |
| v53 한 줄(이전) | **클럽하우스는 정리하고, 성장은 등급별로** — ① 클럽하우스 탭·시설 키우기(Lv.1~10·명성 해금)를 **완전히 제거**, 클럽 서브탭을 **구단 · 유소년 · 기록·성장 3개**로. 알짜 기능은 **전술 연구소·스폰서 계약(기본 스폰서 포함) → 구단 탭**, **1:1 멘토링 → 유소년 탭**. 시설 효과는 **고정 기본값**(훈련 Lv.4·회복 Lv.2·상업 Lv.4)으로 깔아 밸런스 유지, 코치 슬롯은 **명성 [전국구] 2명 · [아시아 명문] 3명**으로 이동 ② **등급별 완숙 곡선** — 동 26~27 · 은 25~26 · 금 24~25 · 레전드 22~23세에 잠재 근처까지(18세 기준 실측: 동 26세 71.8/73 · 은 26세 80/80 · 금 25세 84.3/85 · 레전드 23세 90/91), 하락은 전 등급 32세부터라 레전드는 전성기를 4년 더 누린다 ③ **자리 적성 4단계 페널티** — 주 포지션 0 · 인접(7~8) 패스 ×1.28~1.40·슛 -4~7%p · 비적성(4~6) ×1.70~2.05·-12~18%p·볼 흘림 · 딴 자리·GK↔필드(1~3) ×2.40~2.80. 스쿼드에 **자리 적성 경고** 카드·토큰 배지. 정상 배치 11/11 티어0, 자리 밖 10명 배치 시 **xG 1.76 → 0.13 · 볼 흘림 0 → 5회**. |
| v52 한 줄(이전) | **중계 카메라처럼 가까이, 대신 선수는 작게·넓게** — ① 경기 화면 줌 **1.15 → 1.42배**(찬스 1.20 → **1.50배**) ② 선수 원 **0.87 → 0.62**(전체뷰 1.0 → 0.82) ③ 하드 분리 `SEP_K` 1.30 → **1.38** · DF–MF–FW 줄 간격 ×1.16 → **×1.30** · 라인 안 좌우 간격 9.5/9.0 → **11.0/10.4** · 폭 지표 계수 확대 ④ 공 쪽 압축(kx·ky)과 압박 반경을 줄여 22명이 한 점에 몰리지 않게. 계측 `M.v52()` — 토큰 지름×1.3 안에 붙은 쌍 **2.9% → 1.0%**. 62v62 **1.96골**(80경기 합산 2.14) · 70v60 2.40골 — v48~v51 밸런스 유지. |
| v51 한 줄(이전) | **선수를 원하는 자리로** — 1군 선수 상세 모달(`playerModal`)의 적성 맵 아래에 **🔄 포지션 변경(5,000원)** 섹션. 13종 포지션 칩(GK 포함 제한 없음)에서 고르면 **예상 OVR**과 적성 안내를 먼저 보여 주고, 확인하면 **5,000원 차감 · `p.pos` 변경 · 새 포지션 적성 9 / 기존 포지션 적성 7 이상 유지 · 전술 롤·플레이 타입·세부 능력치 재계산 · 성장 이력에 기록**. 844×390 **5×3칸**, 390×844 **4칸 접힘** — 가로 넘침 0. |
| v50 한 줄(이전) | **공이 진짜로 움직인다** — ① 자석·순간이동 제거(**3.2 스냅 삭제 → 프레임 이동 상한 1.55 · 6.5 초과만 완만 복귀**, **쿠션 트래핑 0.16초**, 리시버 마중, `settleBall` 2.8 즉시 / 2.8~9 루즈볼 굴림) ② 땅볼 패스 `u(1.42−0.42u)` · 슛 `u(1.22−0.22u)` · **공 회전(ball.rot) 렌더** ③ 뒤에 있으면 옆으로 도는 드리블 · **뜬 공 그림자 축소/흐림 강화**. 100경기 **2.10골 · 0:0 13%** · 인플레이 프레임당 공 이동 **> 3.5 0건**. |
| 이전 한 줄(v49) | **진짜 축구 경기 연출 4종** — ① 골키퍼가 쳐낸 공의 **세컨드볼 싸움** ② 수비 라인 뒤 1:1에서 **스위퍼 키퍼** 전진 ③ 패스 후 바로 뛰어드는 **2:1 원투·오버래핑** ④ **88분+ 골키퍼 공격 가담(극장골)** 과 **리드 팀 시간 끌기**. 모두 `V49` 표로 빈도·쿨타임을 제한해 62v62 합계 **1.93골 · 0:0 10%** 유지. 함께 **코너킥 3건**(코너 플래그 위치·박스 안 15명·낙하 지점 박스 안)을 고쳤다. |
| v48 한 줄(이전) | **중거리에서 박스 안으로** — 골문 12.5m 밖에서는 중거리 슛 대신 **1:1 돌파 · 박스 침투 패스 · 전진 드리블**로 먼저 파고들고(박스 밖 슛 확률 0.15~0.58 → 0.06~0.22), 일반 인플레이의 **측면 크로스가 포물선으로 박스로 날아가 공중 경합**으로 해소되어 **다이빙·파워 헤더 · 논스톱 발리 · 아크로바틱/오버헤드 킥**이 나온다. 62v62 실측 박스 안 슈팅 **1.1% → 7~11%**, 평균 골 2.0 유지. |
| v47 한 줄(이전) | **처음 켜도 전술을 쓴다** — 상단 **[? 가이드]** 한 번으로 여는 **초보 감독 도감**(전술·카드 공략 / 스쿼드·체력 / 구단 육성), 첫 경기 코치마크를 실전 팁으로 교체, **하프타임 + 후반 68분 1줄 전술 팁**(경기당 최대 2회·끌 수 있음), 홈 가이드 **4단계**·마이팀/클럽 **1줄 힌트**. 엔진·밸런스는 그대로. |
| v46 한 줄(이전) | **아카데미가 놀지 않게** — 새로 생성·영입된 유망주가 자동으로 U-18 2군 리그에 등록되고(수동 대기 선택은 유지), **U-18 리그 시즌 순위 보상**(1위 8,000·명성 12·코어 1·조각 2 / 2~3위 4,000·명성 6·조각 1 / 득점왕 +2,000·EXP 150)이 새 시즌 시작 때 지급된다. |
| v45 한 줄(이전) | **전술 카드 18종 체감 대폭 강화** — 지속시간(dur)은 그대로 두고 카드가 켜진 동안의 영향력만 2~2.5배로. 터치라인 지시가 슈팅 시도·압박 속도·박스 밀집도·걷어내기까지 직접 바꾸고, 발밑 컬러 오라 · 피치 상단 발동 배너 · 전술 콜아웃으로 화면에서 바로 체감. |
| v43 한 줄(이전) | **4시즌 실측 밸런스 패치** — 0:0 18.4→11.2%, 각성 코어 2+2n→2+n, 타워 반복 클리어·컵/대륙 코어, MP 교환소, 감독 스킬 152 MP, 1부 하위 4팀 −3·승격 지원금 12,000. |
| v42 한 줄(이전) | **끝없이 자라는 구단** — 잠재 상한을 넘는 **한계 돌파(각성 +5)**와 **선수 전용 패시브 2칸**, 1부 1~4위가 다음 시즌 나가는 **대륙 챔피언스 16강**, **구단 명성 티어**로 열리는 **클럽하우스 Lv.6~10**, **감독 스킬트리 16노드·포메이션 숙련도**, **은퇴식 → 레전드 코치·1:1 멘토링**, **10층 챌린지 타워**, 그리고 **전술 연구소·스폰서 계약·홈 매치데이·유소년 오디션**. 리그 38R 진행·결산은 그대로입니다. |
| 화면 | **좌측 5탭 레일**(공식전(리그) / S매치 / 마이팀 / 클럽 / 이적시장) + 상단 헤더. **844×390 가로** 기준 설계(844×360 지원), **완전 가로 전용** — 세로(폭 900 이하)에서는 전체 화면 회전 안내(`#rotate`). v68 로비는 **한 화면 벤토 대시보드**(히어로 + 2×2). |
| 기술 | **정적 HTML/CSS/JS만**(빌드 없음). Canvas 2D, 60Hz 시뮬레이션 + 서브프레임 보간. 선수는 **700장 초상화의 두상 크롭을 원형으로 클립해 그리는 토큰**(`assets/portraits/head/pNNN.png`). |
| 저장소·배포 | `https://github.com/hojin8811-dev/Dot-soccer` · 브랜치 `main` = GitHub Pages 루트. push하면 자동 반영, CI 없음 |
| 라이브 | `https://hojin8811-dev.github.io/Dot-soccer/?v=73&b=76` |
| 규모 | 선수 초상 **700종 + 두상 700장** · 감독 50명(전원 전술 3축 · 세분화 변형 포메이션) · **포메이션 42종(14가족 × 원형/수비형/공격형)** · 1·2부 리그(2부 20팀 38라운드) · **FA컵 32강 단판(1·2부 통합)** · **대륙 챔피언스 16강(오리지널 대륙 구단 8)** · **챌린지 타워 10층** · 유소년 아카데미 + 2군 리그 + **스카우트 오디션** · 비동기 PvP(구단 코드 `?vs=`) · **S매치 테마 챌린지 4팀** · 전술 카드 **18종** · **패시브 24종(골키퍼 전용 6종) × 2슬롯** · **감독 스킬 16노드** · **시설 6종 Lv.10** · **1군 정원 18명(선발 11+벤치 7)** |

---

## 2. v38에서 추가된 4가지 (구조)

### 2-1. 선수 상세창 — `js/game.js` `playerModal(p, opts)`

- **어디서든**: 마이팀 피치 토큰(`data-act="starter"`, 선택 없음일 때) · 벤치 카드 ⓘ(`.pinfo`, `data-act="player"`) · **클럽 1군 선수단 명부**(`rosterHTML()`, 18명) · 클럽 롤 목록(`.role-row/.rw-row`) · 유소년 카드 ⓘ · **이적시장 매물 카드**(`.mkt.pclick`, `data-cmp="1"`).
- **구성**: `pd-hero.v38` 큰 초상화(136×156, 원본 400px 로드) → `potGaugeHTML()` (OVR=`rawRating` vs 잠재=`potOf`, **`atPotCap` 이면 "잠재력 한계 도달" 배지**) → `stat3HTML()` (**스피드/공격/수비 = `p.stats.spd/atk/def`**, 아래에 기본기 s/t/p) → `aptMap()` → `setSkillHTML()` (개성 `trait`·세트피스 PK/FK/코너킥/캡틴·특훈 콤보) → `growthHTML()` (Lv·경기 EXP 바·누적 EXP·**누적 성장 `p.dev`**·통산 출전/골/도움·훈련 배율) → 롤·성향 효과 → **이적시장이면 `compareCardHTML()`** → 스토리 → 이름/등번호/롤 진화.
- **비교 카드**: `bestAtPosition(pos)` 가 **내 선발의 동포지션 최고**(없으면 같은 그룹 → 스쿼드)를 골라 OVR·잠재·스피드·공격·수비·나이 델타(초록/빨강)와 주전/백업을 보여 준다.
- **성장 이력 저장**: `DS.growAttr()` 가 `p.dev` 를, `DS.addExp()` 가 `p.expTotal` 을 누적한다(옛 세이브는 로드 시 0 보정).

### 2-2. 라커룸 성향 — `js/data.js` `DS.LOCK_FX` · `js/match.js`

- 성향 키는 v24부터 있던 **`fight`(승부욕) · `crea`(창의) · `dev`(헌신) · `calm`(냉정)** — 세이브 호환 유지.
- `DS.LOCK_FX[key] = { shoot, through, cross, press, tackle, stamina, err, dribble, train, label, trainLabel }` **한 표를 data·match·game 이 같이 읽는다**.
- match.js 반영 지점:
  - `decide()` 슈팅 확률 `pShot *= 1 + lockVal(p,'shoot') + synOf(side,'fight')`
  - `passBall()` 창의 캐리어 스루패스/전환 가산, 냉정 동료 빌드업 가산, `kickPass()` 패스 오차 `err *= (1-lockVal(p,'err'))`, 크로스 확률 ×(1+`cross`)
  - `pressConfig()` 압박 `+ 헌신 인원×1.4 + 시너지×100`
  - 태클 `defSkill += tackle×30 + 시너지×40`, 캐리어 `pT *= 1 - dribble×0.5`
  - 체력 `drain *= 1 - stamina - 시너지×0.6`
- **시너지** `synOf(side,key)`: 같은 성향 3명↑ **0.03**, 5명↑ **0.06**(양 팀 모두 적용 — AI 팀도 성향을 가진다).
- **훈련** `DS.trainMultOf(p)`: 헌신 ×1.25 · 승부욕 ×1.12 · 냉정 ×1.08 · 창의 ×1.06 + 개성(성실 ×1.10 / 기복 ×0.94 / 투혼 ×1.04). `doTrain()` 은 배율의 소수부를 **추가 성장 확률**로 굴리고 토스트에 `성향 보정 ×1.25` 를 찍는다. 유소년 코칭 EXP도 같은 배율.
- **팀 분위기** `DS.teamMood(morale, form)` — 사기 + 최근 5경기(`S.form`, `W/D/L`) 연승·연패 → `{score,label,color,desc,mult}`. `mult`(0.94~1.06)은 `cfg.formMult`로 match 의 `formFactor`에 들어가 **슛 정확도**를 민다. 표시: 마이팀 aside · 클럽 카드 · **하프타임 교체창 `.sub-mood`**.

### 2-3. 커스텀 전술 지시 — `S.ctac = {line, press, wide}` (0~100, 50=표준)

- UI: 마이팀 aside **`.sq-ctac`** — 3행 × **5단계 세그먼트**(`data-act="ctac" data-k data-v`). 값은 `save()`에 저장, 경기 중 변경 시 `DS.Match.setCustomTactics()` 로 즉시 반영.
- 엔진(match.js): `ctacLine()` = (line−50)/50×**7** → `lineYOf`, `ctacPress()` = /50×**9** → `pressConfig`, `ctacWing()` = −1~+1 → `passBall` 측면 가중·`wideOutlet` 값·`decide()` 1.8단계 확률(+0.14×wing).
- 기본 흐름 보존: v35 `centerCrowd/wideOutlet` 로직은 그대로 두고 **가산 계수만** 준다.
- 옛 세이브: 로드 시 `ctac` 없으면 `{50,50,50}` 보정.

### 2-3b. 곁들여 고친 것 — 홈·원정 얼굴 중복 (`M.start` `dedupeFaces`)

- 두 팀 스쿼드는 따로 생성되므로 500장 풀에서 홈·원정 얼굴이 겹치면 피치 토큰 두상 캐시가 21/22로 줄고 쌍둥이가 섰다.
- `M.start` 에서 players 를 만든 직후, **원정 선수 얼굴만** `DS.nextFreePic(all, pos)` 로 다시 골라 22명이 22얼굴이 되게 한다(유저 선수 얼굴 불변). `M.v38().counts.faceDupes` 로 몇 명 바꿨는지 확인 가능.

### 2-4. 첫 공식전 코치마크 — `js/game.js` `TUT_STEPS` / `tutOpen()` / `tutMaybeStart()`

- `startMatch()` 끝에서 `tutMaybeStart(kind)` — **`kind==='league'` 이고 `S.tut.done` 이 false일 때만** 1.3초 뒤 `DS.Match.pause()` 후 `#m-overlay` 에 `.tut` 레이어를 그린다.
- 4단계: ① `#m-pitch` 흐름·지시 ② `#m-hand` 전술 카드 ③ `.m-acts [data-act=subs]` 교체 ④ `#m-speeds` 배속. **다음/이전/건너뛰기** + 점 표시.
- 스포트라이트는 `.tut-hole` 의 거대 `box-shadow` 로 만들고, 카드는 대상 사각형 기준으로 위/아래(대상이 화면 62%보다 크면 안쪽 아래)에 놓는다.
- 완료·스킵 모두 `S.tut.done = true` 저장 → **재진입 반복 없음**(검증: 2번째 경기 `open:false`). 마이팀 **[조작 가이드]**(`data-act="tutreplay"`)로 다시 보기.
- 경기 화면을 떠나면(`setTab`) 오버레이를 정리한다.

### 2-5. v38b — 폰 실기 제보 3건 (`?v=38&b=38`)

#### ① 마이팀 전술판이 화면을 넘던 문제 — `css/style.css`
- **원인**: 가로에서 `#screen-squad` 높이가 잡혀 있지 않아 `.sq { height:100% }`가 풀리고, `.sq-right` 카드 열(713px)이 `.sq`·`.sq-pitch` 전체 높이를 끌어올렸다 → `844×390`에서 전술판이 **652px**, 벤치 줄이 화면 밖(`bottom 800`)으로 밀리고 `main` 스크롤 418px.
- **수정**: `@media (orientation: landscape)`에서 `#screen-squad.on { height:100%; overflow:hidden }`, `.sq { height:100%; min-height:0 }`, `.sq-right { height:100%; overflow-y:auto }` + `.sq-right > * { flex-shrink:0 }`. 왼쪽(모드·전술판·벤치)은 한 화면에 고정. 세로가 큰 가로(≥520px 높이)는 `.sq-pitch { max-height:66vh }` + `.sq-bench { margin-top:auto }`로 길쭉해지지 않게 했다.
- **실측**: `844×390` → 전술판 **242px**(벤치 bottom 382, `main` 스크롤 0, 오른쪽만 439 스크롤) · `915×412` → **264px**(벤치 404) · `1920×1080` → **713px**(벤치 화면 하단 고정).
- **`.sq-syn` 정리**: v7의 `display:flex; align-items:center; flex-wrap:nowrap; overflow:hidden`(+`.row b{display:none}`, `.card-head .meta{display:none}`) 규칙을 걷어냈다. 그 탓에 v38의 `.syn-fx` 설명이 잘리고 칩이 찌그러졌다. 지금은 일반 `.sq-card`처럼 세로로 쌓이고, `.sq-syn .row`만 `flex-wrap:wrap`으로 칩을 감싼다(칩 높이 18px·설명 2줄 들어감).

#### ② 경기 중 공이 검은 덩어리로 보이던 문제 — `js/match.js` `drawMatchBall()`
- **원인**: 지름 16px 안에 `px = round(r*0.34)`(≈3px) 검은 사각형 4개(6×6px)와 외곽선 24칸을 찍어 공 전체가 시커멓게 뭉개졌다.
- **수정**: `ctx.arc` 기반의 클래식 흰 공으로 교체 — ① 위가 밝은 구(球) 방사형 그라데이션 바디(`#ffffff → #c9d7c6`) ② `rgba(15,36,25,.92)` 얇은 외곽선(0.85~R*0.17) ③ 가운데 오각형(반지름 비례) + 이음새 5줄 + 가장자리 오각형 조각(클립 안) ④ 왼쪽 위 하이라이트 ⑤ 슛 잔광은 원형 그라데이션으로 부드럽게. 무늬는 공 좌표에서 유도한 `spin`으로 굴러간다(새 상태 없음). 위치 삼각 표식·그림자 로직은 그대로.
- **확인**: 844×390 실경기 캡처 `preview/v38b/v38b-ball-zoom-844x390.png` — 잔디·그림자 위에서 흰 공과 검은 오각형이 또렷하다.

#### ③ 무조작 밸런스 — `js/match.js` `formOf()` · `M.qaSim` · `M.ballScreen`
- **계측기 추가**: `M.qaSim(opts)` — rAF 루프·컷인 정지·하프타임 대기를 건너뛰고 `step(1/60)`만 끝까지 도는 동기 시뮬(하네스 전용). `M.ballScreen()` — 스크린샷 클로즈업용 공의 페이지 좌표.
- **점검 결과(동일 OVR 62 vs 62 · ctac 50/50/50 · 카드 없음)**: 엔진이 우리 팀을 불리하게 만들고 있지 않았다. 오히려 홈이 슈팅·xG에서 앞선다.
  - 수정 전 30경기(컨디션 80·사기 66): 8승 13무 9패 · 득점 16:14 · 슈팅 124:86 · xG 16.1:12.7
  - 수정 후 60경기 ×2회: **19승 28무 13패(35:26)** · **21승 31무 8패(38:20)** · 슈팅 275:166 / 251:185
  - 낮은 컨디션(45·사기 40) 60경기: 18승 30무 12패(30:21) — 폼 페널티가 실제로 걸려도 무너지지 않는다
- **비대칭 수정**: 기존 `formFactor = 0.94 + 컨디션/900 …`은 **홈에만** 붙어(컨디션 100 → 정확도 +5%, 컨디션·사기 바닥 → -10%) AI는 항상 1.0이었다. `formOf(cond, morale)`로 바꿔 **양 팀이 같은 곡선**을 쓴다 — 기준선(컨디션 80·사기 66)이 정확히 **1.0**, 70~100은 ±1.6% 이내로 완만, 70 미만만 1점당 -0.4%p(60→0.96·50→0.92·40→0.88), 사기 ±0.12%p, 최종 클램프 0.84~1.08. 원정은 `cfg.awayCondition/awayMorale`(기본 80/66 = 1.0).
- **유지**: v33(`powerGap`·`duelK`·`qualityK`·오프사이드·직선 땅볼), v35 양 사이드 AI, `aiPosture`(AI 감독 55/70/80분 대응)는 손대지 않았다.

---

## 2-6. v39 — 폰 실기 제보 10건 (`?v=39&b=39`)

### ① 최전방 오픈 찬스 백패스 · 저득점/무승부 (js/match.js)
- `decide()` 에 **`const inAtkThird = dist < 24`** 와 **오픈 찬스**(`dist < 22 && |x−50| < 22 && pressure > 2.5`) 판정을 넣었다.
  - 오픈 찬스면 `pShot = max(pShot, 박스 안 1.0 / 근거리 0.92)` — 주저 없이 슛.
  - `1.5) 원터치` 백패스 분기를 **공격 3분의 1에서 통째로 건너뛴다.** `backPass()` 안에도 같은 가드(자기 골문 24 앞)를 넣어 이중으로 막았다.
  - `passBall()` 은 `dist < 24` 에서 뒤로 가는 패스에 **−26**, 전진 패스에 **+7~17**, 골키퍼행 **−70** 을 준다.
- 마무리 계수 `V39_ACC = 0.085`(정확도 +8.5%p), `V39_XG = 1.95`(xG ×1.95). 슈팅 사거리 22 → **24**, `pShot` 박스 1.0 · 14~18 0.85 · 18~24 0.55.
- **`finishBase(side)`** — 전력이 비슷한 경기의 기준선만 올린다(OVR 차 0 → ×1.46 · +10 → ×1.18 · +20 → ×0.90). 전력차가 벌어지면 `qualityK` 가 이미 차이를 만든다.
- 실측(`M.qaSim`, OVR 62 vs 62 · **30경기**): **경기당 2.03골 · 0:0 3% · 무승부 17% · 슈팅 5.2:4.3 · xG 1.18:0.84 · 점유 50.7%** (v38b: 0.96골 · 48.6% 무승부).
- 오픈 찬스 계측 `M.v39()` — 표본에서 **오픈 찬스 N회 → 슛 N회(100%)**, 공격 3분의 1 백패스 시도 **0**.

### ② 전력차(OVR gap)가 경기력으로 드러나게 (js/match.js)
- `duelK` = `1 + sign·(0.008|g| + 0.0011 g²)` clamp 0.62~1.62 (v38b 0.68~1.36) — 볼록 곡선이라 +10은 완만, +20은 확실히 갈린다.
- `qualityK` = `1 + sign·(0.018|g| + 0.0015 g²)` clamp 0.42~1.75 (v33 0.58~1.45).
- `acc` `+0.005|g| + 0.0004g²` · 패스 오차 `×(1 − (0.008|g| + 0.0012g²))` · `pShot ×(1 + (0.008|g| + 0.0009g²))` · `pressConfig + gap*0.45`.
- **약팀은 크게 뒤지면 압박에 못 버티고 걷어낸다**(`gapOf < −12` · 최대 34%) — 점유율이 실제로 밀린다(80 vs 60 점유 60.1%).
- 실측(`M.qaSim` · 홈이 강팀):
  | 대진 | 경기 | 승/무/패 | 득점 | 슈팅 | xG | 점유 |
  | --- | --- | --- | --- | --- | --- | --- |
  | 62 vs 62 | 30 | 43 / 17 / 40 % | **2.03골** (0:0 3%) | 5.2 : 4.3 | 1.18 : 0.84 | 50.7% |
  | 70 vs 60 | 18 | **78 / 17 / 6 %** | **1.94 : 0.56** | 6.9 : 3.8 | 1.77 : 0.40 | 52.9% |
  | 80 vs 60 | 18 | **100 / 0 / 0 %** | **3.67 : 0.00** | **10.8 : 1.2** | 3.38 : 0.05 | **64.1%** |

### ③ 선수 상세창 OVR 표기 정합 · 잠재 구간 (js/game.js · js/data.js)
- `potGaugeHTML()` 은 이제 **`현재 OVR = DS.ratingOf(p)`(실제 경기 적용값)** 를 쓴다. `rawRating > pot` 인 옛 세이브는 `잠재 상한(N) 적용 중 · 기초 성장치 M — 경기 OVR은 상한 N으로 계산되어 N입니다` 를 덧붙인다(`.pg-over`).
- `DS.potPct()` 가 `applied`(=ratingOf) · `over`(=raw−pot)를 함께 돌려준다. 비교 카드의 행 이름도 `현재 OVR` 로 통일.
- **등급별 잠재 구간 `DS.POT_RANGE`** — 동 68~78 · 은 75~84 · 금 82~88 · 레전드 88~94 (유소년 v26c 70~92 는 이 안에 그대로 들어온다).
  `DS.fitPot(p, want)` 는 `max(구간 하한, 현재 OVR)` ~ 구간 상한으로 잠재를 잡는다 → "은인데 잠재 68" 같은 모순이 사라진다. 옛 세이브는 로드 시 `DS.normalizePot()` 이 하한까지 올리고 `S.log` 에 몇 명 보정했는지 남긴다.

### ④ 성장 페이스 완화 (js/data.js · js/game.js) — v39b에서 **다시 조정**(2-7절). 아래 수치는 v39 당시 기록
- **`p.fs/ft/fp` 소수 성장잔량** 도입: 능력치 1점이 OVR 2.5~7.2를 옮기므로, 레벨·특훈 성장을 소수로 모았다가 1점이 차면 기본기를 올린다(`DS.growSoft`, `DS.effStat`).
- `DS.expToNext` 520+420L → **1020+780L**(약 2배). `growOnLevel` 1군 레벨당 성장 = **0.08 잔량**(약 OVR +0.6), 2군·유소년 0.20.
- `doTrain()` 은 **레벨 +1을 주지 않는다** — 다음 레벨 요구치의 **35%를 훈련 EXP**로 주고, 메뉴 능력치는 `TRAIN_GAIN_K = 0.06/점` 으로 소수 적용(한 번의 특훈이 OVR을 7~14씩 올리던 문제).
- 실측(라운드 단위, `scripts/v39_pace.py` · 4라운드마다 특훈 1회):
  | 대상 | 잠재 도달 | 1시즌(38R) | 2시즌(76R) |
  | --- | --- | --- | --- |
  | 1군 동 OVR 58 / 잠재 70 · 23세 | **R48** | 68 | 70 |
  | 1군 은 OVR 64 / 잠재 74 · 25세 | **R40** | 73 | 74 |
  | 1군 금 OVR 70 / 잠재 80 · 26세 | **R40** | 79 | 80 |
  | 유소년 OVR 58 / 잠재 76 · 16세 | R72 | 68 | **76** (v23 목표 74~78 ✓) |
  | 유소년출신 22세 OVR 58 / 잠재 76 (배율 종료) | 2시즌 내 미도달 | 65 | 74 |
  → v38b에서는 같은 1군 선수가 **R11~12** 에 상한을 찍었다(약 3.5배 완만).
- **유소년 EXP ×2.2(·감독 youthMult)는 21세까지**만 적용(`DS.YOUTH_AGE_MAX = 21`, `DS.youthBonusOn`). 22세부터 일반 선수와 동일. 상세창 `유소년 배율` 줄과 경기 EXP 리포트 칩(`유소년 ×2.2 · 21세까지`)에 표기.

### ⑤ 전술 카드 18종 (js/data.js · js/match.js · js/game.js)
- 신규 6종: **가짜 9번**(`false9`) · **인버티드 풀백**(`invert`) · **하이프레스 역습**(`counter`) · **타겟맨 포스트**(`target`) · **파이브백 잠그기**(`parkbus`) · **슈퍼 조커**(`jokersub`) — 각자 고유 `fx` 키, 고유 SVG 일러스트(`TACTIC_ART`)·색·코스트·지속.
- 엔진 연동: `decide`(슛 빈도·전환 창) · `passBall`(최종 3분의 1 전진 패스) · `onTurnover`(역습 = 전환 세로 고정) · `pressConfig`(역습 +14 / 인버티드 +6 / 파이브백 −10) · `blockOf`(파이브백 라인 −11) · `shoot`(조커 후반 +5%p, 파이브백 상대 xG −0.06) · 체력(`jokersub` −8~16% 감소).
- 피치 오버레이: `false9`/`target` → `ovRuns`, `invert` → `ovTriangle`, `counter` → `ovPress`, `parkbus` → `ovOffside`(블록 라인), `jokersub` → `ovWave`. `aceFor`/`auraOf` 도 새 fx 를 포지션별로 지정.
- 덱 편성 모달은 `DS.CARDS` 를 그대로 그리므로 **18종 중 6장 자유 편성**(실측 `.deckrow` 18행). `DS.CARD_GROUPS` 로 묶음 안내.

### ⑥ 교체 인/아웃 연출 (js/match.js · js/game.js · css)
- `M.substitute()` 가 ① 중계 배너 `🔄 SUBSTITUTION · OUT A ↔ IN B` ② 컷인 카드(교체 화살표 SVG + `SUBSTITUTION · 65'`) ③ 나가는 선수 자리 파동·들어오는 선수 링/스파크/`🔄 IN!` 말풍선 ④ `subLog` 기록을 남긴다.
- 라이브 교체는 컷인이 1.25초 경기 정지(연출), 하프타임 교체는 패널의 `교체 기록` 칩 + **후반 시작 배너**로 다시 알린다.

### ⑦ 시즌 상금 상향 (js/game.js `seasonPrize`)
- 2부/1부 순위별 완만한 표로 교체: **1부 1위 35,000**(우승 보너스 +9,000) ~ 20위 3,800 · **2부 1위 14,000** ~ 20위 2,000. 승격 보너스 2,500 → **6,000**. 결산 모달의 `리그 상금` 행과 실제 지급이 같은 함수.
- 실측: 2부 15위 → 상금 **5,200**, 새 시즌 시작 시 잔액 7,500 → 12,700.

### ⑧ 새 시즌 0R 순위표 정렬 (js/game.js)
- `makeTable()` 에 **`seed`** 를 넣고, `newSeason()` 이 직전 시즌 최종 순위를 seed 로 넘긴다(같은 리그 잔류 = 1~20, 승격·강등으로 올라온 팀 = 100+직전 순위 → 맨 아래).
- `cmpRows(pre)` 는 0경기일 때 `seedOrder()`(seed → 팀 전력 → 이름). 순위표 위에 `0R — 직전 시즌 최종 순위 기준 (승격·강등 팀은 맨 아래)` 안내.
- 실측: 15위로 마친 시즌 → 새 시즌 0R `mySeed 15 · 15위`, 나머지 1~5위는 직전 순위 그대로.

### ⑨ 유소년 아카데미 3명 보충 (js/game.js)
- `newSeason()` 이 시즌을 올린 직후 **`ensureYouth()` 를 직접 호출**해 아카데미를 3명까지 채우고 `S.log` 에 `유소년 아카데미 보충 — N명` 을 남긴다. `ensureYouth()` 는 `y.season` 필드가 없거나 다르면 무조건 보충.
- 같은 시즌 안의 빈자리는 v28 규칙대로 채우지 않는다(무한 매각 파밍 방지) — 화면에 `지금 N명 — 다음 시즌에 M명 충원 예정` 으로 예고.
- 실측(`scripts/v39_youth.py`): 승격 2명 → 아카데미 3→1 · 1군 16→18 → 같은 시즌 재보충 없음 → **다음 시즌 3명(잔류 1 + 신규 2)**, 1군 18명일 때 추가 승격은 차단.

### ⑩ 개인기 돌파 (js/match.js `dribbleSkill` / `beatMan`)
- 유저 제보: "개인기 돌파가 거의 없음". 원인은 `decide()` 3) 패스 분기(`pressure < 6 || chance(0.72)`)가 거의 항상 이겨 드리블이 나오지 못한 것.
- 공격수·윙어·AM/CF 가 **자기 진영 30% 이상 전진한 상태**에서 상대와 1.3~14 거리에 있으면 `dribbleSkill(p)` = `0.20 + spd*0.34 + 테크닉*0.26 (+창의 0.07)` 로 확률을 재고, 성공하면 `beatMan()` — 공을 7~13 옆·10~17 앞으로 밀어내며 **수비를 0.45초 스턴**, 스파크·링·먼지·`⚡ 개인기 돌파!` 말풍선·중계 문구.
- 붙어 있으면(5.2 이내) 정면 승부, 떨어져 있으면(5.2~14) 파고들어 제치기(×0.72). 하이프레스 역습 카드가 켜져 있으면 +0.10.
- 실측: 동일 OVR 62 대칭전에서 **경기당 14~21회 성공**(시도 41~47회, 성공률 30~45%), 실제 새 세이브(유저 OVR ~58 vs 2부 상대)에서는 **우리 팀 7~11회 / 상대 9~29회**(시도 59~84회). 계측 `M.v39().solo / soloTry / soloBy`.

### ⑪ 계측기
- `M.v39()` — 오픈 찬스/오픈 슛, 공격 3분의 1 백패스 차단 수, 약팀 걷어내기, **개인기 돌파(solo/soloTry/soloBy)**, 카드 발동 수, 활성 버프, 오버레이 프레임, 거리 구간 분포(`zone`/`shotDist`).

---

## 2-7. v39b — 성장 페이스 6~7시즌 (`?v=39&b=40`)

### ① 요청과 진단
- 유저: **"유소년이 16세로 거의 시작하는데 6~7시즌 정도 걸려야 풀잠재력으로 크게 고침. 그에 따라 일반선수들도 하향"**
- v39 실측은 16세 유소년(58/76)이 **R72(2시즌 미만)** 에 잠재 76, 1군 동(58/70)이 **R48(1.3시즌)** 에 상한이었다. 너무 빨랐다.
- 원인은 두 갈래였다. ① **레벨업이 잦고**(요구 EXP 1020+780L) ② **레벨·특훈이 주는 OVR이 컸다**(레벨당 잔량 0.08 + 특훈 메뉴 0.06). 특히 v39의 특훈은 다음 레벨 요구치의 **35%** 를 EXP로 줘서, **돈만 있으면 경기 없이도 레벨이 올라** 특훈 1회가 경기 5라운드와 맞먹었다.
- 그래서 **"레벨은 드물게, 대신 레벨 하나가 크게"** 로 뒤집었다. 한 시즌에 1~2레벨이 오르고, 그 1레벨이 OVR +2.1을 옮기니 **시즌 +2~5씩 6~7시즌** 쌓이는 자연스러운 곡선이 된다.

### ② 바뀜 상수 6개 (`js/data.js`)
| 상수 | v39 | **v39b** | 뜻 / 이유 |
| --- | --- | --- | --- |
| `DS.expToNext(L)` | 1020 + 780L | **4700 + 2150L** | 레벨 요구 EXP ×4.6. 기울기(B)를 A의 0.46배로 낮춰 레벨 간격이 한꺼번에 벌어지지 않게 함 |
| `DS.LEVEL_GAIN` | 0.08 | **0.38** | 1군 레벨 1회 성장잔량. 레벨 +1 = **OVR 약 +2.1** |
| `DS.RESERVE_LEVEL_GAIN` | 0.20 | **0.46** | 2군·유소년 레벨 1회 잔량(1군의 1.2배) |
| `DS.TRAIN_GAIN_K` | 0.06 | **0.02** | 특훈 메뉴 1점당 잔량(1회 2메뉴 = 0.04) |
| `DS.TRAIN_EXP_SHARE` | 0.35 | **0.04** | 특훈이 주는 레벨 EXP 비중. **돈으로 레벨을 사는 비중을 거의 없앰** |
| `DS.RESERVE_KIND_MULT` | 0.25 | **0.50** | 2군(아카데미) 경기 EXP = 1군의 50%. 요구치가 커진 만큼 **아카데미 2~5시즌도 의미 있는 시간**이 되게 |

- **그대로 둔 규칙**: 유소년 EXP ×2.2(`DS.YOUTH_EXP_MULT`), 감독 `youthMult`, **21세까지**(`DS.YOUTH_AGE_MAX`), 나이 곡선(급성장 ×1.35 / 성숙기 ×1.0 / 정체기 ×0.45 / 하락기 ×0.2), 잠재 상한(`potOf`/`rawRating`/`atPotCap`), 소수 성장잔량(`fs/ft/fp`) 구조.

### ③ 실측 (`scripts/v39b_pace.py` · 10회 평균 · 1시즌 38R · 훈련 10회/시즌)
| 표본 | 잠재 도달 | 시즌 | 시즌말 OVR (1→7) |
| --- | --- | --- | --- |
| 유소년 16세 **58/76** 동 · 아카2→주전 | **R157** | 4.1 | 61 · 65 · 70 · 75 · **76** |
| 유소년 16세 **58/80** 은 · 아카2→주전 | R195 | 5.1 | 61 · 65 · 70 · 75 · 78 · **80** |
| 유소년 16세 **58/85** 은 · 아카2→주전 | **R240** | 6.3 | 61 · 65 · 70 · 75 · 79 · 83 · **85** |
| 유소년 16세 **60/85** 은 · 아카2→주전 | **R225** | 5.9 | 63 · 67 · 72 · 77 · 80 · **85** |
| 유소년 16세 **60/85** 은 · 아카4→주전 | **R243** | 6.4 | 63 · 67 · 70 · 74 · 79 · 82 · **85** |
| 유소년 16세 **60/85** 은 · 아카5→주전 | **R266** | 7.0 | 63 · 67 · 70 · 74 · 78 · 82 · 84 · **85** |
| 유소년 16세 **62/90** CM · 아카2→주전 | **R273** | 7.2 | 65 · 69 · 74 · 79 · 83 · 87 · 89 · **90** |
| 유소년 16세 **62/90** ST · 아카2→주전 | R281 | 7.4 | 65 · 69 · 74 · 79 · 82 · 87 · 88 · **90** |
| 유소년 16세 58/80 · **1군 주전** | R176 | 4.6 | 65 · 69 · 73 · 77 · **80** |
| 일반 22세 **58/70** · 1군 주전 | **R130** | 3.4 | 61 · 64 · 67 · **70** |
| 일반 22세 **64/78** | **R169** | 4.4 | 67 · 70 · 73 · 76 · **78** |
| 일반 24세 **70/85** | **R180** | 4.7 | 73 · 76 · 79 · 82 · **85** |
| 유소년 58/76 · **훈련 0회** | 미도달 | 8시즌에 74 | 60 · 62 · 66 · 68 · 70 · 72 · 73 · 74 |
| 유소년 58/76 · **훈련 19회** | R107 | 2.8 | 63 · 69 · 75 · **76** |

- **목표 대역**(잠재 82~90 → 6~7시즌 = 228~266R)에 들어온다. 잠재 85는 **R225~266**(승격 시점에 따라 5.9~7.0시즌), 잠재 90은 **R273~281**(7.2~7.4시즌).
- **16세에서 아카데미에만 두는 경로**도 살아 있다(2군 EXP 0.50): 실제 세이브에서 16세 61/80 CM이 **65 → 70 → 73 → 77 → 79 → 80**(21세 완주), 17세 62/83 RB가 67 → 72 → 74 → 76 → 80. v39에서는 같은 시간에 이미 상한이었다.
- **일반 선수**는 v39(R40~48) 대비 **약 3배**(R130~180)로 느려졌고, 한 시즌 변화는 **OVR +2~3** 이다.
- **훈련의 무게**가 줄었다: v39는 훈련 19회/시즌이면 R36까지 당겼지만(훈련 0회 R207의 5.7배), 지금은 19회 R107 / 10회 R157 / 0회 미도달로 **격차가 약 2배** 로 좁아졌다. 훈련은 '보조'이고 개발의 중심은 **출전**이다.

### ④ 값이 더 느리거나 빠르면
- 더 느리게/빠르게: `DS.expToNext` 의 A·B(4700·2150)만 비율로 키우거나 줄이면 전체가 같이 움직인다. A/B 비율을 올리면 초반이 느리고 후반이 빨라진다.
- 훈련 체감을 더 주고 싶으면 `DS.TRAIN_EXP_SHARE`(0.04 → 0.08이면 훈련 1회가 레벨의 8%), 능력치 체감은 `DS.TRAIN_GAIN_K`.
- 아카데미를 더 키우고 싶으면 `DS.RESERVE_KIND_MULT`(0.50 → 0.60).

---

## 2-8. v39c — 폰 실기 제보 3건 + 표시 전력 괴리 (`?v=39&b=41`)

### ① 화면 전력(`teamPower`)과 경기 `powerGap`의 기준 일치 — `js/game.js` · `js/match.js`
- **원인**: `teamPower()`는 `ratingOf` + 적성(`(apt-5)*1.3`) + 정포지션(+2) + 키포지션(+2) + 롤(+1) + 화학/감독 보너스로 **raw OVR보다 +8~+12 높게** 표시되는데, `match.js`의 `powerGap`은 **보너스 없는 raw OVR 평균**이었다. 유저 세이브 재현(표시 **80** / 실제 raw **66**, 상대 표기 **57**)에서 엔진 gap은 **8.9** — 화면의 +23이 경기에는 +9로 들어갔다(실측 2승 7무 1패 · 0.60:0.40).
- **추가 원인**: `buildAwaySquad()`의 `p.s = round(p.s*sc*1.04)` + 정수 반올림 때문에 **표기 57인 팀의 실제 raw가 65~69** 로 나왔다(오히려 상대가 강해짐).
- **수정**:
  - `buildAwaySquad()` — 6회 이내 보정 루프로 `실제 평균 DS.ratingOf`를 `team.strength ±0.6`에 맞춘다(실측 표기 57 → raw **57.0**). `prep.power = squadRawAvg(squad)`.
  - `buildMatchCfg()` 신설 — `startMatch()`의 cfg 생성을 한 곳으로 모으고 **`homePower: teamPower()`**, **`awayPower: prep.power`**(PvP는 스냅샷 power) 를 싣는다. QA 훅 `DS.game.qaCfg(kind, opt)` 가 같은 경로를 그대로 돌려준다.
  - `match.js M.start` — `cfg.homePower/awayPower`가 있으면 `teamOvr`을 그 값으로 덮고 `powerGap = homePower − awayPower`. `M.v33().gap` 이 곧 화면 숫자다.
  - 큰 격차의 마무리: `qualityK` 상한 **1.75 → 2.00**, `finishBase` 는 **강한 쪽을 깎지 않는다**(1.06~1.46, 약한 쪽만 0.85까지), `pShot` gap 가산 **+0.14**, `shootRange` **+6**(블록 앞 슛). `duelK`·카드·압박 계수는 그대로.
- **실측** (`scripts/v39c_check.py 20 3-4-1-2`, 유저 세이브 재현 = 표시 80 / raw 66 vs 표기 57 · 상대 3-2-4-1):

  | 항목 | v39b (수정 전) | **v39c** |
  | --- | --- | --- |
  | 엔진 gap | **8.9** | **23.2** |
  | 20경기 성적 | 2승 7무 1패 (20%) | **19승 1무 0패 (95%)** |
  | 득점 | 0.60 : 0.40 | **2.20 : 0.05** |
  | 슈팅 | 3.2 : 3.3 | **7.8 : 2.1** |
  | xG | 0.79 : 0.30 | **2.44 : 0.09** |
  | 점유율 | 45.9% | **53.9%** |

- **대칭 회귀**(62 vs 62): 4-4-2 **7승 0무 1패 · 1.5:0.5 (xG 1.23:0.57)**, 3-4-1-2 **1승 7무 0패 · 1.4:1.1 (xG 1.15:0.82)** — 전력이 같으면 접전(무승부·1점차)이 유지된다.

### ② 우측 쏠림 — `js/match.js` `carrierTarget()` · `laneEma`
- **원인**: `carrierTarget()` 의 `tx = p.x + (54 - p.x) * 0.3` — 골문 18 안에서 볼 소유자의 목표 x가 **54**(정상 50)였다. 볼이 오른쪽으로 밀리면 `defendTarget` 의 `pull`(공 쪽으로 붙기)·`attackTarget` 의 볼 오프셋이 그 볼을 따라가 **화면 x>50 레인으로 누적**됐다. 계측: 4-4-2 대칭에서 공격 3분의 1 레인 **L9.2 / C74.0 / R16.8 (+7.6%p)**.
- **수정**: ① `54 → 50` ② **좌우 균형 EMA `laneEma`** — 공격 3분의 1에서 공의 좌우 위치를 `0.995/0.005` EMA로 누적(±1), `passBall` 은 반대편 넓은 동료에게 **±24**, `wideOutlet` 은 **±20** 가산. `touch.focus !== 'balance'`(좌/중/우 지시)면 작동하지 않아 지시가 우선한다.
- **실측(공격 3분의 1 레인, 홈 기준)**: 4-4-2 62v62 **L11.5 / R9.8 (−1.7%p)** · 3-4-1-2 62v62 **L11.8 / R14.6 (+2.8%p)** · 70 vs 60 **L8.7 / R12.3 (+3.6%p)** · 유저 세이브 재현 **L14.4 / R12.5 (+1.9%p)**. 수정 전 4-4-2 대칭은 **L9.2 / R16.8 (+7.6%p)** 였다.

### ③ 백패스 억제 — `js/match.js` `decide()` · `backPass()` · `passBall()`
- **수정**: ① `1.5) 원터치` 백패스는 **공격 진영(진행도 50% 초과)에서는 정면 압박(pressure < 2.4) 탈출일 때만** 허용(`v39`는 `dist < 24`만 막았다). ② `backPass()` 안에도 같은 가드(2.6 이내 압박이 아니면 `false`). ③ `passBall()` — 골문 **42 앞**에서 `fwd < -1.5` 인 후진 패스는 **`bestBack` 예비 후보로 분리**해 "전진 후보가 하나도 없을 때만" 쓰고, 전진 패스에 **+6~16** 가산. 중원 빌드업 리사이클은 남긴다.
- **실측**: 원정(약팀) 후진 패스 **7.4 → 2.9회/경기**, 전체 후진 패스 비중 **27% → 24%**(홈 12.2 → 10.4 / 45패스), 골문 30 앞 후진 패스 **0.4~0.8회**, 공격 진영 `1.5 원터치` 백패스 **0회**(`backPassOk` 0).

### ④ 오프사이드 과다 — `js/match.js` `assignRuns()` · `isOffsidePos()` · `attackTarget()`
- **원인**: `assignRuns()` 가 침투 지점을 **블록 공칭 라인(`defLineY`)** 기준으로 잡았다. 개별 수비수가 라인에서 ±5 흔들리면 실제 최후방(`offsideLineY`, GK 제외)과 3~5 어긋나고, 그 상태로 뛴 공격수가 패스를 받아 그대로 오프사이드가 됐다. 또 라인 밖 동료에게 **−46 감점만** 주고 패스를 허용했다.
- **수정**: ① 침투 기준을 `offsideLineY`(실제 최후방)로, 깊이 `range(3,10) → range(2.2,7)` ② 공격수 라인 대기 `-2.0 → -2.8`, 오프사이드 존중 마진 `1.8 → 2.2` ③ `isOffsidePos` 마진 `0.8 → 1.0` ④ `passBall` — 라인 밖 동료는 **원칙적으로 후보 제외**, 달리는 중(`runT > 0.35`)일 때만 22% 확률로 `−70` 감수하고 노린다.
- **실측(팀당/경기)**: 유저 세이브 재현 **2.4 / 1.1 → 0.5 / 0.15**, 62v62 3-4-1-2 **0.5 → 0.3**.

### ⑤ 계측기 (v39c)
- `M.v39()` 추가: `atkLaneSide`(팀별·방향 기준 공격 3분의 1 레인), `passDir`(fwd/flat/back/backHard/**backAtk**/**backOwn**), `backPassTry/Ok`, `atkHalfBackBlocked`, `shotX`, `cb`(가운데 CB의 lane/pull/tx). `M.inspect()` 에 `bx/by`(base 좌표) 추가. `DS.game.qaCfg()` · `squadPower()` · `squadRawAvg()` 노출.

---

## 2-9. v40 — 경기력 업 3종 + 자잘한 정합 4종 (`?v=40&b=42`)

### ① 하프타임 팀 토크 (1회) — `js/game.js` `talkHTML()` · `js/match.js` `M.teamTalk()`
- **UI**: 하프타임에 뜨는 두 패널(**수석코치 교체 추천서** · **선수 교체**) 모두에 `.tt-box`(후반 한마디)가 들어간다. 3버튼 1회 선택, 다시 누르면 바꿀 수 있고 고르지 않으면 그대로 중립이다.
- **엔진** (`talk` = null | `encourage` | `press` | `calm`):

  | 선택 | 엔진에 걸리는 것 | 확인값 |
  | --- | --- | --- |
  | 🔥 격려 (encourage) | 후반 시작 체력 **+3**, 슈팅 빈도 ×1.03, 패스 오차 ×0.94 | 하프타임 전원 **dStam +3** (11명) |
  | ⚡ 전술 다그치기 (press) | **45~65분** `pressConfig +9` · 슈팅 ×1.10 · 체력 소모 ×1.07 | 후반 압박 **90.2 → 99.2** (66분 이후 90.2로 복귀) |
  | 🧊 침착 유지 (calm) | 패스 오차 **×0.80**, 슈팅 ×1.02 | 압박값 변화 없음(중립과 동일) |

- **후반 시작 배너**: `M.resume()` 이 `applyTeamTalk()` 을 불러 `🔥 격려 / 집중력 소폭 보너스 · 후반 시작 체력 +3` 배너 + 중계 한 줄을 남긴다(`v40.talkBanner`).
- **중립 기본값**: 고르지 않으면 `talk=null` 로 곱셈·가산이 전부 1/0 — `M.qaSim`·자동 진행 경로가 지금까지와 완전히 동일하게 돈다.
- 상태 조회: `DS.Match.talkState()` → `{key,label,window,half,minute}`. 설정: `DS.Match.teamTalk('press')`, 해제: `teamTalk(null)`.

### ② 역습 전환 & 세트피스 하이라이트 — `js/match.js` `fastBreakRun()` · `spQuality()`
- **빠른 역습**: `onTurnover()` 에서 ① 탈취 지점이 상대 진영 쪽(`prog > 0.10`) ② 공을 잃은 팀의 수비 라인이 하프라인 위(`progressOf(fromSide, defLineY(fromSide)) > 0.40`) 이면 **강제 역습 창**을 연다 — 전환 종류를 `vertical` 로 고정, `play.counterT 6.0`, 전환 창 ×1.15, 세로 스루패스 확률 0.5 → **0.64**.
  `fastBreakRun()` 이 **윙어·ST 를 우선으로 2~3명**을 `offsideLineY`(실제 최후방) 뒤 **2.8~6.8** 지점으로 동시 출발시키고, 배너 `⚡ 빠른 역습 · N명이 라인 뒤로` + 말풍선 + 파동 + 해설을 남긴다.
  실측(새 세이브 vs 2부, 90분): 경기당 **빠른 역습 1~4회 · 침투 인원 9~24명**, 탈취 4~7회 중 라인이 올라온 순간이 0~5회. 라인을 살짝 뒤로 잡아(v40 초기 2.0~7.5 → 2.8~6.8) **오프사이드가 1.3 → 0.65회/경기**로 돌아왔다.
- **세트피스 키커**: `spQuality(p, 'fk'|'ck') = clamp((set[key]·0.55 + t·0.30 + s·0.15 − 5.5)/3.5, −1, 1)` — 상세창의 **기본기 s/t**와 **세트피스 FK·코너킥** 능력치를 한 값으로 모은다.
  - **직접 프리킥 xG** = `0.085 + fk·0.009 + t·0.005 + s·0.002`(기존 `0.11 + fk/260` = 거의 차이 없음) — 실측 키커 fk 2 → **xG 0.149**, fk 10 → **0.229**(+54%).
  - **코너·프리킥 크로스**: 크로스 xG `+spQuality·0.035`, 헤더 경합 승률 `aV + cq·12`, 유효 헤더 확률 `±cq·0.09`. 실측 코너 6회: ck 1 → 유효 헤더 1/6, ck 10 → **4/6**.
  - **좌표 무결성 유지**: 설치 대형(`setpieceBox`)·발사 지점(`markLaunch`)·`sp.ox/oy` 는 한 줄도 바꾸지 않았다(능력치는 확률에만 들어간다).

### ③ 수석코치 1줄 총평 — `js/game.js` `coachOneLine(r)`
- 결과서 맨 위(KPI 카드 바로 아래) `.cr1` 카드: **한 줄 진단 + 칩 6~7개**. 재료는 이번 경기 실측값뿐이다 — `xG`·`슈팅`·`점유율`·**70분 이후 득실**(`r.goals` 의 `min`)·**좌우 레인 편중**(`v40.lane`, 8%p 이상 차이일 때만)·**체력 50% 이하 인원**·**하프타임 팀 토크**. 랜덤 문구 없음.
- 예: `xG 0.9:0.6 · 슈팅 6:4로 앞섰지만 1골 — 박스 안 마무리가 아쉬웠습니다` + `[xG][슈팅][점유][70분 이후][체력↓][토크 🔥 격려]`.
- 엔진은 `endMatch()` 가 `res.v40 = M.v40()` 을 싣고, `finishMatch()` 가 보고서의 `v40` 으로 넘긴다. 옛 세이브의 지난 결과서(`lastReport.v40` 없음)도 오류 없이 보인다.

### ④ 초반 2부 리그 난이도 갭 완화 — `js/data.js` `DS.TEAMS` · `makeInitialSquad()`
- **2부 상위 strength 상한 66**: 별빛 71→66 · 설악 70→66 · 대구 70→66 · 한강 69→65 · 백호 68→65 · 해운대 67→64 (나머지는 그대로). 실측 **2부 max 66 / min 57**.
- **새 세이브 핵심 3명 은 등급**: `INITIAL_EUN = {1: CB, 7: AM, 9: ST}` — OVR **63 / 63 / 65**, 잠재 75~79(은 구간 75~84). 선발 11명 평균 **58.8**(기존 57.2) · 화면 전력 **62** vs 2부 최강 66.
- **기존 세이브 호환**: `makeInitialSquad()` 는 새 게임에서만 돌기 때문에 진행 중인 구단은 아무것도 바뀌지 않는다.

### ⑤ 중원 백패스 체감 — `js/match.js` `passBall()` `backZoneNow`
- 후진 패스를 예비 후보로 분리하는 구간을 **골문 42 → 53** 으로 넓혔다(하프라인 근처까지). 전진 후보가 하나도 없을 때만 뒤로 돌리는 규칙·중원 리사이클은 그대로다.
- 실측(62v62 4-4-2 · 24경기 · 팀당/경기): 후진 패스 **12.8 → 11.0**(원정 12.6 → 11.5), 전진 패스 **23.3 → 24.8**, 공격 진영 후진(`backAtk`) 4.0 → 3.4.

### ⑥ 커스텀 전술 원터치 프리셋 + 내 저장 — `js/game.js` `CTAC_PRESETS` · `ctacApply()`
- `.sq-ctac` 카드에 **프리셋 4종**(표준 50/50/50 · 하이프레스 75/100/50 · 선수비 역습 25/25/50 · 측면 공세 50/50/100)과 **내 저장 1슬롯**(`S.ctacSave`, 세이브에 저장). 현재 값과 일치하는 프리셋은 버튼이 켜져 보인다.
- 클릭은 기존 `ctac` 와 같은 경로(`save()` → 진행 중 경기면 `setCustomTactics()` 즉시 반영 → `renderSquad()` → 토스트).
- 레이아웃(`844×390`): 전술판 **242px** · 벤치 bottom **382** · `main` 스크롤 **0** · 우측 카드 열만 스크롤(`.sq-right 494`). 카드 높이 216px(프리셋 33 + 내 저장 22 포함).
- 옛 세이브는 `ctacSave` 없음 → 로드 시 `null` 보정, 버튼은 `저장된 전술 없음` + `불러오기` 비활성.

### ⑦ 자잘한 정합 — 등급 표기 · PvP 상한
- **최고 등급 표기 `레전드` 통일**: `DS.rarityName(key)` 를 새로 두고, 문서·주석·CSS의 `전설` 표기를 `레전드`로 정리했다(등급 이름은 `DS.RARITY.legend.name = '레전드'` 하나). 남은 `전설` 두 곳은 감독 **별명·스토리 문장**(`철벽의 전설`, `20년째 지키는 전설`)으로 등급 표기가 아니다.
- **PvP 상한 정합** (`js/pvp.js` `LIMITS`):
  - `levelMax 15 → 40` — v39b 성장 곡선에서 레벨 10은 1군 10시즌이라 15는 옛 세이브(레벨 20~30)를 조용히 깎고 있었다. 코드 비트는 6bit(최대 63)라 40은 안전하다.
  - `powerMax 91 → 95`, 그리고 **전력 계산이 등급별 잠재 상한을 썩운다**(`pvpRating()`): 이전에는 `pot` 이 없어 10/10/10 레전드가 OVR **98** 로 계산돼 정상 만렙 구단이 91/95 상한에 걸렸다. 이제 실제 게임과 같이 **94(레전드 상한)** 에서 멈춘다. 실측 레벨 30 세이브(9/9/9) → `level 30 유지 · power 94 · trimmed null/0`.

---

## 2-10. v41 — 유저 리텐션 콘텐츠 4종 (`?v=41&b=43`)

> 리그 38라운드 진행·결산은 **한 줄도 바꾸지 않았다**. 컵·이벤트 경기는 `kind` 값(`'cup'`, `'smatch'`+테마 팀)으로만 갈리고 `S.round`를 소모하지 않는다.

### ① FA컵 — 1·2부 통합 32강 단판 (`js/game.js` `cup*` · `S.cup`)
- **편성** `cupInit()`: 1부 상위 16(전력순) + 2부 상위 16에서 소속 리그 가장 약한 한 자리를 **우리 구단**이 대신한다 → 32팀. 전력순으로 정렬한 뒤 **우리 구단을 16번 시드로 옮겨** 32강부터 최강팀과 붙지 않게 했다(현재 2부 시작 구단의 32강 상대는 2부 최강 66). 표준 시드 대진(i vs 31−i).
- **게이트** `CUP_GATES = [6,12,18,24,30]` — 리그 라운드를 그만큼 치른 뒤 32강/16강/8강/4강/결승이 열린다. `cupNext()` 가 `{r, round, gate, open, opp, home}` 을 돌려주고 `startMatch('cup')` 는 `open` 이 아니면 킥오프를 막는다.
- **무승부 → 승부차기** `pkShootout()`: 선발 11명의 `set.pk` 평균으로 성공률(0.55~0.86)을 잡고 5킥 + 서든데스. 결과서에 `PK 4-3` 으로 찍히고 대진표에도 남는다(`tie.pk`).
- **상금·팬** `CUP_PRIZE = [900,1500,2400,3600,6000]` · `CUP_FANS = [40,60,90,130,220]` · 우승 보너스 **12,000 + 팬 300**(`CUP_CHAMP`) → `cupApply()` 가 즉시 지급. `S.cup.trophies` 누적.
- **AI 대진** `cupSimTie()` — 홈 +2 이점, `simGoals`, 무승부면 `pkPair(0.72,0.72)`. `cupResolveRound()` → `cupAdvance()` 가 다음 라운드 대진을 만든다.
- **탈락 후**: 우리가 지면 남은 라운드를 자동 결산해 우승 구단을 `S.cup.champion` 에 남긴다. **시즌 종료 시점에 미처 치지 못한 라운드**는 `cupFinishSeason()`(결산 모달에서 호출)이 자동 결산한다.
- **옛 세이브**를 시즌 중에 이어받으면 `cupInit()` → `cupAutoPlay()` 가 이미 열린 게이트의 라운드를 자동 결산하고 로그를 남긴다(실측: R20 세이브 → 3라운드 자동).
- **UI**: 공식전 탭 `cupHTML()`(경로 칩 5개 + 다음 상대 + 게이트 D-day + `[FA컵 킥오프]`) · `[대진표 보기]` → `cupBracketHTML()`(내 여정 5행 + 5열 대진표) · 클럽 `trophyHTML()`(우승 횟수·시즌별 기록).
- **기록**: `S.cup.history` 는 **시즌당 한 건**을 갱신한다(라운드마다 새 행을 만들지 않는다).

### ② 시즌 결산 시상식 · 명예의 전당 (`seasonAwards` · `S.stats` · `S.hof`)
- **시즌 기록** `S.stats = {season, by:{playerId:{g,a,apps,rt,n}}}` — `awardMatchExp()` 가 경기마다 누적한다(시즌이 바뀌면 `ensureStats()` 가 자동 초기화). `p.ovrMax` 도 같은 곳에서 갱신.
- **AI 후보** `aiSeasonCandidates()` — 39팀 × 4포지션(GK/CB/CM/ST). 팀 id+시즌 해시 시드(`h32`+`lcg`)로 결정적이라 몇 번 계산해도 같은 값이 나오고, 저장소에 한 번만 기록된다(`rv.awards`). ST 골 = `38×0.30×k×boost×(0.72~1.42)`(k = strength/64, 1부 ×1.18).
- **수상** 득점왕/도움왕 = 최다 득점·도움(동률은 평점), MVP = `골×2.4 + 도움×1.8 + (평점−6)×10 + (OVR−60)×0.25 + 팀순위 보너스`, 베스트 11 = GK1·DF4·MF3·FW3(`DS.posGroup`).
- **보너스**: MVP 4,000/팬250 · 득점왕 2,500/150 · 도움왕 1,800/100 · 베스트11 1인당 600/30 → 결산 모달에 표시되고 **새 시즌 시작 때 지급**(`newSeason`).
- **명예의 전당** `S.hof[]`: `hofAdd(p, reason, kind)` — 시즌 수상(`hofFromAwards`, 수상 묶음 1건), 5시즌 이상 활약(`p.years`), 방출(`doSellNow`/`doScoutConfirm`)이 대상. 일반 방출·장기 활약은 `apps>=10 || ovr>=70` 이상만. 항목: 이름·포지션·등급·최고 OVR·통산 출전/골/도움·사유·재임 시즌. 최대 40명.

### ③ 보드진 시즌 목표 · 라커룸 이벤트 (`boardPool` · `EVENT_POOL` · `S.boardGoals` · `S.events`)
- **목표** `boardPool(div, power)` — 1번은 순위(2부: 전력 70+ 1위 / 64+ 3위 / 그 외 8위 · 1부: 80+ 4위 / 72+ 8위 / 그 외 14위), 2번은 FA컵 8강 또는 리그 득점(48/62골). 보상 4,000+팬120 / 2,600·2,200·3,000.
- **진행률** `boardValue/boardPct/boardDone` — 순위는 `(21−현재)/(21−목표)`, 나머지는 `현재/목표`. 클럽 탭 카드에 바 + 달성 배지.
- **지급** `ensureSeasonReview()` 가 `rv.board[]`(달성/미달·보상)를 확정하고, `newSeason()` 이 달성분만 자금·팬으로 지급 + 로그.
- **이벤트** 9종 풀, 4라운드마다(`S.round % 4 === 0`, 85% 확률) 결과서를 닫을 때 시트로 뜬다(`maybeLockerEvent` → `closemodal` → `openLockerEvent`). 각 2택, 효과는 `{money,fans,morale,cond,exp}` — `exp` 는 1군 전원 `DS.addExp`. 닫아도 다시 튀어나오지 않고(`S.events.auto === S.round`) 홈 카드에서 나중에 열 수 있다. `S.events.log` 최근 10건.

### ④ S매치 테마 챌린지 · 전적 배지 (`SM_THEMES` · `S.sMatch`)
- **테마 팀** 4종(합성 팀 객체 — `id/name/short/strength/formation/emblem/kit`): 루키 올스타 60(4-4-2) · 강철 수비단 69(5-3-2) · 화염 공격진 77(4-3-3) · 레전드 드림팀 88(4-2-3-1). `oppFor()` 가 `opt.team` 을 그대로 쓰고, `oppFormation()` 이 팀의 `formation` 을 우선한다. `prepareOpp` 키에도 팀 id 가 들어간다.
- **주간 챌린지** `smWeekKey()` = epoch 주(7일, KST 보정). 그 주의 테마가 `SM_THEMES[week % 4]` 로 돌아가고, 첫 클리어에 **보상 2배**(`finishMatch` 에서 base ×2) + 팬 80 + `weekly` 배지. `weekCleared` 는 주가 바뀌면 자동 해제.
- **전적·배지** `S.sMatch = {w,d,l,games,streak,best,badges,week,weekCleared,themeWins,history}` — `smatchRecord()` 가 승/무/패, 연승·최고 연승, 테마 격파, 배지 7종(첫 승·3연승·5연승·통산10승·무실점 승·테마 정복·주간)을 갱신한다. 이용권·보상은 기존 S매치와 같은 경로(1장, ×1.35).
- **UI**: S매치 탭 맨 위 `smatchStatsHTML()`(6 KPI + 배지 칩 + 이번 주 챌린지) → 테마 카드 4장 → 기존 S1~S3 → PvP 섹션. `?vs=`·`js/pvp.js` 는 손대지 않았다.

### ⑤ 새 필드·보존
- 새 세이브 필드: `cup`, `stats`, `hof`, `boardGoals`, `boardSeason`, `sMatch`, `events`, 그리고 선수별 `years/ovrMax/fromSeason/awardList`. **로드 시 전부 기본값 보정**(`ensureCupFields` · `ensureSeasonExtras()`), `boot → renderAll` 에서 한 번 더 정리한다.
- `assets/portraits*`, 세이브 키 `dot-soccer-v3-save`, `?vs=` 코드, 저장소명 `Dot-soccer` 그대로.
- 손대지 않은 것: v40 팀 토크·수석코치 한 줄·빠른 역습·세트피스 키커, v39c 전력 정합·좌우 균형·백패스·오프사이드, v39b 성장 상수 6개, 경기 엔진(`js/match.js`) 자체 — **v41은 `js/match.js`를 수정하지 않았다.**

### ⑥ 값 조절 지점
- 컵 일정·상금: `CUP_GATES` · `CUP_PRIZE` · `CUP_FANS` · `CUP_CHAMP` (game.js 상단).
- 컵 32강 상대 난이도: `cupInit()` 의 `meAt/mid` 스왑(중간 시드).
- 시상식 난이도: `aiSeasonCandidates()` 의 `38*0.30`(ST 골) · `boost` · MVP 가중치.
- 보드진 목표: `boardPool()` 한 함수.
- 이벤트 빈도·풀: `maybeLockerEvent()` 의 `% 4`·`0.85`, `EVENT_POOL`.
- S매치 난이도·주기: `SM_THEMES` 의 `strength`, `smWeekKey()`.

---

## 2-11. v42 — RPG 장기 성장 5대 시스템 · 클럽하우스 확장 (`?v=42&b=44`)

> **리그 38라운드 진행·결산, `js/pvp.js`, `?vs=` 코드, 세이브 키(`dot-soccer-v3-save`), 자산 경로는 한 줄도 바꾸지 않았다.**
> 새 경기 종류 2개(`cont` 대륙 챔피언스 · `tower` 챌린지 타워)는 **`kind` 값으로만 갈리고 `S.round`를 절대 소모하지 않는다**(`finishMatch`의 `kind === 'league'` 분기 유지).

### ① 대륙 챔피언스 토너먼트 · 구단 명성(티어) — `js/game.js` `cont*` · `rep*`
- **출전권**: `newSeason()`에서 **직전 시즌 1부 1~4위**면 `S.v42.contQ = true` → 다음 시즌 **16강 자동 진출**. 2부에서는 출전권이 없다.
- **편성** `contInit()`: 1부 상위 7팀 + **오리지널 대륙 구단 8팀**(`DS.CONT_CLUBS` — 실크로드 유나이티드 74 · 오로라 SC 76 · 화이트 타이거즈 78 · 사하라 스콜 80 · 북방 철인단 82 · 남십자 유나이티드 84 · 알파 웨이브 86 · 크라운 레전즈 90) + 우리 구단 = **16팀**. 전력순 정렬 후 우리를 중간 시드로 옮겨 16강부터 최강과 붙지 않게 한다.
- **게이트** `DS.CONT_GATES = [7, 14, 21, 28]` — 16강/8강/4강/결승. `contNext()`가 `{r, round, gate, open, opp, home}`을 돌려주고 `startMatch('cont')`는 `open`이 아니면 킥오프를 막는다. 리그 라운드를 소모하지 않는다.
- **무승부 → 승부차기** `pkShootout()` 재사용(선발 11명 `set.pk` 평균). 결과서에 `PK 4-3`.
- **상금·팬·명성** `DS.CONT_PRIZE = [2200, 3800, 6500, 12000]` · `DS.CONT_FANS = [90,140,220,400]` · `DS.CONT_REP = [10,16,24,40]` · 우승 **+20,000 / 팬 600 / 명성 70**. `S.v42.cont.trophies` 누적.
- **명성** `S.v42.rep`(숫자) → **`DS.REP_TIERS`**: 동네 구단 0 → 지역 강호 60 → 전국구 160 → 아시아 명문 320 → 세계 챔피언 560. `repAdd()`가 티어 상승을 토스트·로그로 알린다.
  - 적립: 리그 승 +2 / 무 +1 · FA컵 라운드 통과 +6 · 대륙 +10~70 · 타워 층 +4~24 · 시즌 결산 +5~25 · 승격 +20 · 시상식 +15.
- **해금**: 명성 티어가 **시설 Lv.6~10**(아래) · **관중 수익형 스폰서**(지역 강호) · **이적시장 특급 매물**(전국구 이상: `applySpecialListing()`이 매 라운드 1명 — 금 등급 · 잠재 82+ · 상위 패시브 1개 장착 · **15/20/25% 할인**, 카드에 `★ 명성 특급 · N% 할인` 배지)에 연결된다.
- **UI**: 공식전 탭 `contHTML()`(경로 칩 + 다음 상대 + `[대륙 챔피언스 킥오프]` + `[대진표]`) · 클럽 > 기록 `repHTML()`(티어 진행 바·해금 칩) · `contBracketHTML()`(4열 대진표 + 시즌 기록).

### ② 한계 돌파(각성) · 전용 패시브 슬롯 2칸 — `js/data.js` `DS.PASSIVES` · `js/match.js`
- **각성** `p.awaken` 0~5. `potOf(p) = pot + awaken` → **각성 1단계마다 잠재 상한 +1**(레전드 90도 95까지).
  - 조건 `awakenInfo(p)`: 잠재 상한 도달(`rawRating >= potOf`) **또는** 시즌 수상 이력 · `누적 출전 12×(n+1)` · **각성 코어 2+2n개**(연구소 `awaken` 연구 시 −1) · 금화 1,500+1,500n.
  - `doAwaken()`는 상세창에서 실행하고 결과를 토스트·로그에 남긴다.
- **패시브 8종**(`DS.PASSIVES`, 각 Lv.1~3): 후반 승부사(70분+ 슛 정확도·xG) · 중거리 장인(19m+ 슛 시도·정확도·xG) · 철벽 수비(태클 +, 상대 돌파 −) · 무한 체력(체력 소모 −) · 프리킥 스페셜리스트(직접 FK xG +) · 패스 마에스트로(패스 오차 −) · 골문 앞 여우(박스 안 슛) · 주장의 품격(팀 압박·패스 안정).
- **강화 상한** `DS.PASS_LV_CAP(awaken)` = **1 → (각성2) 2 → (각성4) 3**. 슬롯은 **선수당 2칸**(같은 패시브 중복 불가), 장착/강화는 상세창 `playerModal` → `passiveHTML()`·`passPickModal()`.
- **엔진 반영(`js/match.js`)** — `pbOf(p)`가 `player.pass`를 읽어 경기 시작 시 한 번 계산(`p.pbv` 캐시, 교체 투입 선수는 첫 호출에 계산):
  - `shoot()` — 70분+ `acc += lateAcc`, `xg += lateXg` · 장거리 `acc/xg += longAcc/longXg` · 18m 안 `acc/xg += boxAcc/boxXg`
  - `decide()` — 19m+ `pShot += longProb`, 70분+ `+= lateAcc*0.6`
  - 태클 `defSkill += pb.def` · 돌파 `soloChance *= (1 - 상대 pb.dribStop)`
  - `kickPass()` — `err *= (1 - pb.err)` · 체력 `drain *= (1 - pb.stam)`
  - 직접 FK `xg += pb.fk` · 팀 전체 `v42t.captainPress/captainErr`(우리 팀 최댓값)
- **계측** `DS.Match.v42()` → `{cfg, captain, passives[], handicap, rule, formLv, score, momentum}`.

### ③ 감독 스킬트리 · 포메이션 숙련도 — `S.v42.skills` · `S.v42.formExp`
- **MP(감독 포인트)**: 리그 승 +2 / 무 +1 · FA컵 승 +3 · 대륙 승 +4 · 타워 첫 클리어 +2~8 · 시즌 결산 +6~10.
- **스킬트리** `DS.MGR_SKILLS` — **4계열 × 4노드 = 16노드**(비용 3/5/8/12 MP, 선행 노드 필요).
  - 공격: 사격 코치(슛 정확도 +2.5%p) · 공격 전개(슛 빈도 +6%) · 세트피스 설계(FK/코너 xG +0.05) · 결정력 훈련(박스 xG +0.05)
  - 수비: 수비 조직(태클 +5) · 압박 트리거(+8) · 라인 컨트롤(상대 결정력 −4%) · 골문 잠금(상대 정확도 −2.5%p)
  - 유망주 육성: 아카데미 커리큘럼(유소년 EXP +12%) · 스카우트 네트워크(유소년 잠재 +2) · 트레이너 팀(특훈비 −20%) · 조기 데뷔(유소년 배율 +2세)
  - 모멘텀: 라커룸 스피커(사기 +4) · 카드 연구(코스트 −2) · 회복 프로토콜(휴식 +6) · 빅매치 준비(시작 모멘텀 +12)
  - UI: 클럽 > 구단 감독실 `[감독 스킬트리]` → `skillTreeHTML()`(2×2 계열 카드).
- **포메이션 숙련도** `S.v42.formExp[포메이션]` → Lv.1~5(`DS.FORM_LV_XP = [0,8,20,40,68]`). 리그 경기마다 `10 (+승리 10) × (1+훈련시설 Lv×0.03) × (연구소 formxp 1.5)`.
  - 엔진: `kickPass` 오차 `×(1 − 0.012×(Lv−1))`. UI: 클럽 > 구단 감독실 `formationLvHTML()`(진행 바·다음 레벨 xp).

### ④ 세대교체 — 은퇴식 → 레전드 코치 / 1:1 멘토링 — `S.v42.coaches` · `S.v42.mentor`
- **대상** **33세 이상(v87 — 연차 무관, 영입·초기 배치 선수 포함)** 또는 (5시즌 이상 + 30세 이상). 클럽 > 유산·기록 `[은퇴식]` → `retireModal()` → `doRetire()`.
- **효과**: 명예의 전당 **무조건 헌액**(`hofAdd(p, ..., 'retire')` — 기록 필터 예외) · 선수단에서 제외 · `S.v42.coaches`에 **전담 코치** 등록.
  - 코치 효과: `youthPotBonus()` **유소년 잠재 +2~5**(OVR 기반) · `coachTrainMult(p)` **같은 포지션 그룹 훈련 ×1.20**(다른 포지션 ×1.10) → `doTrain`·`doYouthCoach` EXP에 적용.
- **코치 슬롯** `DS.coachSlots(academyLv)` = **1 → (아카데미 Lv.6) 2 → (Lv.8) 3**.
- **1:1 멘토링** `S.v42.mentor = {mId, pId, start, rounds:4, transferKind}` — 레전드 코치 또는 30세+ 베테랑을 유망주·21세 이하와 짝지으면 **4라운드 뒤** 멘토의 **패시브(없으면 라커룸 성향)**를 전수(`mentorTick()`은 리그 경기 종료 시 호출).

### ⑤ S매치 챌린지 타워 — `S.v42.tower` · `DS.TOWER`
- **10층 계단식**. 층마다 고유 강팀(전력 58→90) + **특수 룰**: `handicap`(전반 0:1 시작) · `drain`(체력 소모 +18~30%) · `awayPress`(상대 압박 +16~22) · `passErr`(패스 오차 +22~28%) · `xg`(결정력 ×0.86~0.92).
- **첫 클리어 보상**: 금화 1,200~6,000 · MP 2~8 · 훈련 교본 2~8 · 전술 조각 1~8 · 각성 코어 0~5. `S.v42.tower.{best, cleared, floor}`로 최고 층·진행 표시.
- **이용권**: S매치 이용권 **1장**(`startMatch`에서 `kind === 'tower'`도 차감). 리그 라운드 미소모.
- UI: S매치 탭 `towerHTML()`(층별 개념·룰·★·`[도전]`) · 결과서 `타워 N층 · 첫 클리어` 카드.

### ⑥ 클럽하우스 확장 — 시설 Lv.10 · 명성 연동 — `DS.FAC_LV_MAX` · `DS.FAC_MASTER_TIER`
- **Lv.1~5**는 기존처럼 금화. **Lv.6~10(마스터)**은 **명성 티어**가 함께 열린다: Lv.6·7 → 지역 강호(2) · Lv.8·9 → 전국구(3) · Lv.10 → 아시아 명문(4).
- 비용 `DS.facilityCost`: 5레벨까지 지수 곡선, 마스터 구간은 선형(예: 미니 연습장 Lv.6 26,300).
- **유소년 아카데미 신설**(`academy` 시설, Lv.10): 유소년 성장 +4%/Lv · **코치 슬롯** · 유소년 잠재 보정. 시설 일러스트 `Art.facilityFig('academy')` + **10칸 레벨 핍**(5칸 황금 / 6~10 파랑).
- **v42 축과의 시너지**: **훈련 시설** → 포메이션 숙련도 XP `×(1+Lv×0.03)` + **각성 완화**(아카데미가 아니라 훈련 시설 Lv.8 이상 각성 코어 −1, 금화 `×(1−Lv×0.02)` 최대 −30%) · **의료 시설** → 경기 중 체력 소모 경감(`v42cfg.medical = medicalLv×0.006`, 최대 8%) + 라운드 회복 · **상업(굿즈샵/팬클럽)** → 매치데이·스폰서 수익 배율 · **아카데미** → 코치 슬롯·유소년 성장/잠재.

### ⑦ 클럽하우스 4대 콘텐츠
1. **전술 연구소** `S.v42.research` · `DS.RESEARCH` — 리그/FA컵/타워에서 모은 **훈련 교본·전술 조각**으로 **패시브 5종 해금**(clutch·engine·wall은 기본 지급) + **상위 전술 효과**: `cardboost`(전술 카드 효과 +12%, `cardK`에 반영) · `formxp`(숙련도 +50%) · `awaken`(각성 코어 −1).
2. **스폰서 계약 3종** `S.v42.deal` — 시즌마다 1곳: **승리 수당형**(승리 시 900+명성·시설) · **관중 수익형**(홈 경기 1,400+시설·명성, 지역 강호부터) · **유망주 지원형**(유소년 성장 +15%·잠재 +2·매 경기 교본 +1). 새 시즌에 계약이 갱신된다.
3. **홈구장 매치데이** `S.v42.mday` — 홈 경기마다 관중 수익(기본 1,100 + 굿즈샵×130 + 명성×260, 팬클럽 배율). `v42Income()`이 `finishMatch` 보상에 합산하고 결과서에 `매치데이 · 스폰서` 행으로 표시.
4. **유소년 스카우트 오디션** `S.v42.audition` — **5라운드마다** 특수 유망주 3명(잠재 +2~3, 숨은 잠재력 힌트, 고유 성향·주발) 중 1명 지명 → 아카데미(정원 5명).

### ⑧ UI 정리 — 클럽 탭 서브탭 4개
- `clubSub` = **구단 / 클럽하우스 / 유소년 / 기록·성장**. 서브탭 바는 다단 그리드 전체 폭(`grid-column: 1/-1`), 요약 칩(명성·MP·재료).
  - 구단: 라커룸·1군 명부·컨디션·특훈·롤 진화·감독실(스킬트리·숙련도)
  - 클럽하우스: 시설 Lv.10 · 전술 연구소 · 스폰서 계약/매치데이 · 기본 스폰서 · 1:1 멘토링
  - 유소년: 아카데미 · 오디션(가로 2칸 카드) · 2군 리그
  - 기록·성장: 명성 카드 · 보드진 목표 · 전담 코치 · 트로피 · 명예의 전당 · 세대교체(은퇴식) · 구단 꾸미기 · 초기화
- 844×390 실측 높이(카드 열 기준): **구단 609 · 클럽하우스 837 · 유소년 609 · 기록 837**px (v41 클럽 단일 스크롤 약 2,500px → 서브탭으로 분리). 가로 넘침 0.

### ⑨ 새 필드·보존
- 새 세이브 필드: `S.v42 = {rep, mp, skills, formExp, items{book,shard,core}, research, cont, tower, coaches, retired, mentor, audition, deal, mday, sub, log}`, `S.facilities.academy`, 선수별 `awaken`·`pass[2]`.
- **로드 보정** `ensureV42(d)` — v23~v41 세이브의 새 필드를 전부 기본값으로 채우고, 선수 `awaken=0`·`pass=[null,null]`, 아카데미 Lv.0으로 맞춘다. `ensureSeasonExtras()`가 `renderAll`마다 한 번 더 잡는다.
- `assets/portraits*`, 세이브 키, `?vs=`, 저장소명 `Dot-soccer` 그대로.

### ⑩ 값 조절 지점
- 명성 속도: `repAdd()` 호출부의 가산값 / `DS.REP_TIERS` need.
- 각성 난이도: `awakenInfo()`의 `needApps`·`core`·`money`.
- 패시브 세기: `DS.PASSIVES[].fx` 배열(레벨별).
- 감독 스킬: `DS.MGR_SKILLS` 노드 `cost`·`fx`.
- 숙련도 곡선: `DS.FORM_LV_XP`.
- 타워 난이도·보상: `DS.TOWER` 각 층 `strength`·`rule`·`reward`.
- 대륙 난이도·보상: `DS.CONT_CLUBS` strength · `DS.CONT_PRIZE/FANS/REP`.
- 시설 마스터 문턱: `DS.FAC_MASTER_TIER` · 비용 `DS.facilityCost`의 0.55 계수.
- 스폰서 수익: `v42Income()`의 900/1,100·계수.


## 2-12. v43 — 경제·경기력·경험치 전수조사 & 밸런스 패치 (`?v=43&b=45`)

> **리그 38R 결산 · FA컵 · 대륙 챔피언스 · 타워 · PvP · 세이브 키 · 자산 경로는 그대로.** 값만 바꾼 패치이고, 바뀐 값은 아래 5곳뿐이다.
> 측정 도구: `scripts/v43_audit.py`(수입/지출 표·성장 페이스) · `scripts/v43_sim.py`(시즌 1~4 실제 엔진 시뮬) · `scripts/v43_stack.py`(중첩 폭주 검사).

### ① 0:0 편중 · 저득점 — `js/match.js` `V39_ACC` · `V39_XG`
- 실측: 리그 152경기 **0:0 18.4%**(S1 18.4 · S2 18.4 · S3 23.7 · S4 13.2), 2부 우승 팀도 38경기 38골(1.0/경기), 무승부 42%.
- 변경: **`V39_ACC 0.085 → 0.098`**(슛 정확도 +1.3%p) · **`V39_XG 1.80 → 1.90`**. 홈·원정 같은 식이라 전력차(powerGap)는 건드리지 않는다.
- 결과: 같은 4시즌 **0:0 11.2%**, 시즌 골 38:17 → 43:23. 한 경기 5골 이상은 0~1회(폭주 없음).

### ② 1부 승격 절벽 — `js/data.js` `DS.TEAMS` · `js/game.js` `newSeason()` `promoBonus`
- 실측: 2부 상한 66 → 1부 하한 72(최고 92). 2부 1~2위로 올라간 팀(전력 64)이 1부에서 **3승 13무 22패 · 16:55 · 20위 즉시 강등**.
- 변경: 1부 하위 4팀 **벽산·인천 72→69, 광주·전주 73→70** · **승격 지원금 6,000 → 12,000**(1부급 1명 영입분).
- 결과(시설 우선 정책): 1부 첫 시즌 **6승 17무 15패 · 17위 잔류**. 이적을 병행하면 S2 17위 → S3 9위 → S4 2위(26승 4무 8패 · 66:21 · 전력 83).

### ③ 각성 코어·전술 조각 수급 — `js/game.js` `awakenInfo()` · `towerClear()` · `v42After()` · `newSeason()`
- 실측: 4시즌 누적 **코어 2개**(각성 +1 = 2개 → 4시즌에 1회), **조각 1~5개**(연구 8항목 51개), 교본 58개 적체. 코어는 타워 3층+ 첫 클리어에만 있어 사실상 막혀 있었다.
- 변경:
  - 각성 코어 요구 **`2 + 2n` → `2 + n`** (+5까지 30 → 20).
  - **타워 반복 클리어 보상**: 5층+ **코어 1**, 그 아래 **조각 1 + 금화 300**(이용권 1장 소모 그대로).
  - **FA컵 4강·결승 승리 → 코어 1** · **대륙 4강·결승 승리 → 코어 1** · **S매치 승리 → 조각 1** · **시즌 결산 → 조각 2**.
- 결과: 같은 4시즌 코어 **2 → 4~6**, 연구 **2 → 5항목**, 타워 최고 층 4 → 6.

### ④ MP 교환소 · 스킬 비용 — `js/game.js` `mpExchange()` · `js/data.js` `MGR_SKILLS`
- 실측: MP 수입 ≈ 시즌당 60~70, 16노드 총 112 → **S3에 16/16 완료 후 MP 102 잔류**(쓸 곳 없음).
- 변경: 노드 비용 **3/5/8/12 → 4/7/11/16**(총 112 → 152, 2~3시즌 과제) · 클럽 > 구단 > 감독실에 **MP 교환소** — **[훈련 교본 3 · MP 10] [전술 조각 1 · MP 12] [각성 코어 1 · MP 20]**.
- 결과: 4시즌째 MP 102 → 74(교환으로 재료 전환), 교본 적체 58 → 46.

### ⑤ 밸런스 수치 표 (v43 기준 · 시뮬 실측)

| 항목 | 값 |
| --- | --- |
| 2부 경기당 수입 | 홈승 3:0 **2,290**(매치데이 1,360 포함) · 홈무 1,780 · 홈패 1,680 · 원정승 2:1 **790** |
| 시즌 리그 수입 | S1 68,631 · S2 113,762 · S3 133,696 · S4 143,628 |
| 시설 비용 | Lv.5까지 6종 합 **119,160** · Lv.6~10 선형(연습장 Lv.6 19,410 … Lv.10 46,970) |
| FA컵 상금 | 900/1,500/2,400/3,600/6,000 + 우승 12,000 |
| 대륙 상금 | 2,200/3,800/6,500/12,000 + 우승 20,000 (명성 10/16/24/40 + 70) |
| 타워 첫 클리어 | 금화 1,200~6,000 · 교본 2~8 · 조각 1~8 · **코어 0/1/2/3/5** |
| 타워 반복 클리어 | 금화 300 · 조각 1 · **5층+ 코어 1** |
| 각성 | 코어 **2/3/4/5/6**(총 20) · 금화 1,500~7,500(훈련 Lv×−2%, 최대 −30%) · 출전 12×(n+1) |
| 감독 스킬 | 4계열 × 4노드 **4/7/11/16 MP** (총 152) |
| MP 교환 | 교본 3 = 10 · 조각 1 = 12 · 코어 1 = 20 |
| 명성 티어 | 0 → 60(지역 강호) → 160(전국구) → 320(아시아 명문) → 560(세계 챔피언) · 실측 S2/S3/S5 도달 |
| 경기 EXP | 유소년(16세·잠재85) 6시즌 OVR 47→70 · 26세(잠재79) 8시즌 48→59 |
| 0:0 비율 | **11.2%**(v42 18.4%) |
| 중첩 상한 | 전력 82 + 전부 중첩 → 1부 최강(92) 7승1무2패, 타워 10층(90+룰) 0승2무8패 |

### ⑥ 값 조절 지점 (v43)
- 0:0·득점: `js/match.js` **`V39_ACC` · `V39_XG`** 두 상수만. 올리면 골이 늘고 0:0이 줄어든다(양 팀 대칭).
- 1부 난이도: `js/data.js` `DS.TEAMS`의 `strength`(1부 하위 69~70 / 최고 92) · 승격 지원금 `newSeason()` `promoBonus`.
- 코어·조각 수급: `awakenInfo()`의 `2 + a` · `towerClear()`의 `rw` · `v42After()`의 `out.items` · `newSeason()`의 `addItems({shard:2})`.
- MP: `DS.MGR_SKILLS[].nodes[].cost` · `MP_EX`(교환 비율).
- 시즌 시뮬 재측정: `python3 scripts/v43_sim.py out.json 4 econ`(시설 우선) / `RESERVE=25000 …`(이적 병행). 페이지 메모리 때문에 `BATCH=4` 권장.


## 2-13. v44 — QA 버그 8건 + UX + 신규 4대 콘텐츠 (`?v=44&b=46`)

> 근거: v43 라이브 QA(`preview/qa-v43/` 35장 + `tmp/qa-v43/phase*.json`)에서 나온 버그 B1~B8, 아쉬운 UX 3건, 유저 피드백 4건(하프타임 잘림·시설명·터치 타깃·전력 우위 체감), 그리고 추천 신규 콘텐츠 TOP 4.

### ① 버그 8건 (B1~B8)
- **B1 (치명) 타워 핸디캡 누수** — `js/match.js` `M.start()` 에서 `v42cfg` 를 **스코어/핸디캡 초기화보다 앞**으로 옮겼다. 이전엔 타워 2·5·9·10층의 `0:1` 핸디캡이 **그 경기에 적용되지 않고 다음 리그 경기로 새어** 나갔다(리그가 0:1로 시작). 검증: 타워 2층 즉시 0:1 · 바로 이은 리그 0:0.
- **B2 감독 교체 버튼 잘림** — 253px 카드 밖으로 밀리던 `[감독 교체]`를 두 줄(MP 칩 + 감독 교체 / 스킬트리 + 포메이션)로 분리. 실측 버튼 오른쪽 825 ≤ 카드 836.
- **B3 1군 명부 이름 사라짐** — 2열 그리드에서 `.rs-nm` 이 0px 로 눌려 이름이 말줄임으로 사라졌다. **1열 + 2행(이름 / 잠재·성향)** 으로 바꿔 이름 폭 174px 확보(말줄임 0).
- **B4 이적시장 그리드** — `.mkt-head` 가 3열 중 2칸만 차지해 왼쪽 아래 ~514px 가 비고 매물이 1열로 밀렸다. 이적시장을 **2열 대시보드**로 바꿔 머리 카드는 전체 폭, 매물 카드는 오른쪽 세로 기둥(387px, 2×N 매물)으로.
- **B5 결과서 '관중' 라벨 중복** — `매치데이 · 스폰서 / 관중 1,360` 이 실제 입장객 `관중 493명` 과 겹쳤다. **`매치데이 수익` / `스폰서 수당`** 두 줄로 분리.
- **B6 보드진 '순위' 0R 54%** — 0경기인데 11위 기준 54%가 찍혔다. `leagueStarted()` 를 두어 **0R은 '시즌 시작 전' + 진행 0% + 현재 —**.
- **B7 용어·정합 5종** — 특훈 토스트 `각성` → **`특훈 대성공`** · 선수 스토리 끝 `{traitdesc}` → **`성향은 X. …`** 문장으로 연결(누출 0) · 협상 버튼 `협상 소진/협상 완료` + 토스트 `남은 협상 N회` 일치 · 타워 팀명 `별빛+2` → **`별빛 강화`** · 결과서 `도트 리그` → **`2부 리그`**.
- **B8 하프타임 교체 추천서 무용지물** — 체력 62% 이하만 잡아 하프타임엔 늘 '전원 양호'였다. `projStam()` 으로 **전반 소모 속도 → 경기 종료 예상 체력**을 계산해 **55% 이하면 '후반 체력 위험 · 예상 N%'** 로 추천한다(체력 77% → 예상 55%). 카드에 `체력 77% → 55%` 표기.

### ② UX 3건 (브리프) + 유저 피드백 4건
- **초반 모멘텀 개입** — 킥오프 기본 모멘텀 **18**(감독 스킬 `momStart` 와 합산). 최저 코스트 카드 20 → 전반 초반부터 개입 가능(이전 0에서 시작해 30분 넘게 카드 없이 방치).
- **정원 18/18 초과 동선** — 영입·유소년 승격이 정원 때문에 막히면 토스트 대신 **방출 대상 선택 시트**(약한 순 6명 + 즉시 방출)를 열고, 방출 → **영입/승격까지 한 번에** 이어 준다(`releaseFor(pending)`).
- **S매치 그룹 구분·가독성** — 탭을 **테마 챌린지 / 챌린지 타워 / S1~S3 연습 / 유저 대전 PvP** 4구역 헤더로 나눴다. `.rs-pot`·`.rs-lk` 8→**9.5px**, 명부 이름 10.5px.
- **(유저) 하프타임 교체창 하단 잘림** — 하프타임 두 버튼(추천서·후반 시작)을 **한 줄**로 묶고 `@media (max-height:420px)` 에서 패딩·리스트 높이를 줄여, 844×390에서 마지막 버튼 bottom **374px**(뷰포트 390)로 들어온다.
- **(유저) 시설명 말줄임** — `.fac-name` 을 `white-space:normal` + `word-break:keep-all` 로 두 줄 허용(`유소년 아카데미` 22px 2행).
- **(유저) 작은 터치 타깃** — `(i)` 안내 15→**18px + 30×30 히트박스**(`::after`), 전술 세그먼트 16→**26px**(경기 터치 지시 28px).
- **(유저) 전력 우위 체감** — `match.js` 에 `possK(side)`(+5 → +10%, +10 → +20%, 클램프 0.82~1.20)를 넣어 **강팀 패스 유지 · 탈취 성공/저항**을 보정하고, `shotFreqK(side)` 로 **우위 팀 슈팅 +12%/전력1**(상한 +15%)을 준다. 동급 경기는 계수 1.0 그대로.

### ③ 신규 4대 콘텐츠 (`js/game.js` v44 블록 · `js/match.js` 미션 · `css` v44 절)
1. **숙적 구단 시즌 서사** — `S.v44.rival`(시즌마다 같은 리그에서 전력 근접 팀 1팀) · 홈 '다음 경기' 아래 **숙적 카드**(전력·역대 전적·설전 한 줄) · 숙적전 킥오프 **모멘텀 +10 + RIVAL 배너** · 승리 시 **명성 +3 · 팬 +120 · 사기 +6 · 📘 +1** · 결과서 숙적전 카드 + `rivalHist`.
2. **경기 중 미션 카드** — 킥오프에 1개 배정(전반 코너 3개 / 60분 무실점 / 사이드 전환 6회 / 유효슈팅 4회 — 기존 계측기 재사용). 라이브 패널에 **진행 바**, 달성 시 **모멘텀 +25 + 교본/조각 1** + 결과서 반영. 4시즌 시뮬 달성률 **73/152 (48%)**.
3. **U-18 아카데미 리그 + MVP 승격식** — 8개 아카데미 리그(우리 U-18 + 7) 순위표·득점 순위·지난 경기 MVP 하이라이트를 **클럽 > 유소년** 카드로, 결과서에 **U-18 순위 한 줄**. 시즌 말 **유소년 MVP → 1군 승격식**(은퇴식 연출 재사용, 팬 +40 · 사기 +3).
4. **득점왕·도움왕·베스트11 레이스** — 내 기록(`S.stats`) + AI 시즌 예상치를 **진행 라운드 비율로 환산**해 실시간 순위표(홈 + 클럽>기록 카드). 내 선수가 3위 안이면 **홈 시즌 기록에 배지**. 시즌 시상식 보상은 기존 명성/금화/팬 경로 그대로.

### ④ v44 밸런스 측정 (v43 라이브 대조 · `scripts/v44_balance.py` · `scripts/v44_sim.py`)
| 대진(무조작 90분) | v43 라이브 30경기 | v44 30경기 |
| --- | --- | --- |
| 62 vs 62 | 40/33/27% · 1.07:0.77 · 슈팅 5.6:4.2 · **점유 50.8%** · 0:0 13% | 50/23/27% · 1.27:0.90 · 5.5:4.4 · **51.7%** · 0:0 7% (48경기 합산 25/42/33, 1.04:1.10) |
| 62 vs 57 | 47/33/20% · 1.23:0.63 · 5.6:4.0 · **51.0%** · 0:0 13% | **73/23/3%** · 1.67:0.43 · **6.4:3.8** · **54.8%** · 0:0 10% |
| 70 vs 60 | — | 75~90% 승 · 2.30~2.42:0.37~0.58 · 6.3~7.3:3.3~3.8 · **54.3~55.7%** |
| 80 vs 60 | — | 100% 승 · 4.17~4.42:0.08 · 12.4~12.9:1.0~1.6 · **60.7~61.5%** |

- **4시즌 시뮬**(실제 엔진 152경기 + 컵/타워/이적/시설/특훈/각성/미션/숙적/U-18): **0:0 17.1% · 무 25.7% · 1.70골/경기** · 미션 73/152 · 숙적 8경기 5승 · U-18 매 시즌 38경기(MVP 4시즌 연속 산출) · 재료 **교본 88 · 조각 51 · 코어 0**(조각 51 = 연구 8항목 총량과 일치, 4시즌에 트리 완성) · 명성 496 · 전력 82 · 오류 0.
- 동급(0 차이) 경기는 계수가 1.0이라 **v43과 같은 분포**이고, 전력 우위에서만 점유·슈팅이 기운다(0:0이 늘지 않음: +5에서 10%, 동급 7~13%).

### ⑤ 검증
- **`scripts/v44_check.py` 53/53 PASS** — B1~B8 · UX1~3 · UI4(하프타임·시설명·터치) · C1~C4 · 옛 세이브 · 390×844 회전 · 라이브 90분 완주 · `window.__DS_ERRS` 0 · HTTP 4xx 0.
- **`scripts/v42_check.py` 64/64 PASS** · **`scripts/v42_regress.py`** 오류 0(FA컵·시상식·보드진·새 시즌·옛 세이브·90분 완주).
- **`scripts/v44_sim.py`** 4시즌(위 표) · **`scripts/v44_balance.py`** 4개 대진(위 표).

## 2-14. v45 — 전술 체감 대폭 강화 (`?v=45&b=47`, 2026-11-30)

> 유저 지시: **"전술 효과가 더 강화됐으면 좋겠어. 전술을 쓰면 딱 체감되게."**
> 확정 제약(유저 수정): **전술 카드 지속시간(`dur`)은 절대 늘리지 않는다** — `js/data.js` 8~26초 그대로. 한 경기 호흡(168초 = 90분)이 짧아 지속시간을 늘리면 경기 내내 버프 상태가 된다. 승부처에 **짧고 굵게** 터지는 맛을 살린다.

### ① `js/match.js` — `V45` 배율표 한 곳

```js
var V45 = { pressPT: 0.95, pressDef: 16, pressRad: 42, pressInt: 0.92, counterPT: 0.60, counterInt: 0.55,
            atkAcc: 0.19, atkXg: 0.115, longXg: 0.085, atkShot: 0.24, longRange: 18,
            tikiSpeed: 1.28, tikiErr: 0.90, buildErr: 1.30, invertErr: 1.50, buildKeep: 0.72,
            tikiKeep: 0.60, tikiInt: 0.52,
            tempoSpd: 1.30, roarSpd: 1.24, defXg: 0.115, busXg: 0.135, spXg: 0.11 };
```

- **모든 가산은 `buffOf(fx) > 0` 조건 안에만 있다** — 카드를 쓰지 않는 경기의 기본 밸런스는 v44와 동일(아래 ④).
- 카드별 적용 지점:
  - **압박** `tryTackle`(pT ×(1+0.95k) · 수비력 +16k) · `pressConfig`(+42, 반경 계수 0.185, **인원 상한 3**) · 패스 차단 `pInt ×(1+0.92k)` · `lineYOf` +8 · 수비 접근 속도 ×1.14 · 공을 잃은 직후 **3명 즉시 압박**(`updateTargets`).
  - **역습** 탈취 ×(1+0.60k) · 차단 ×(1+0.55k) · 전환 창 1.45배 · `transitionThrough` 성공 임계 34→26 · 세로 스루 확률 0.55→**0.75** · 슈팅 +0.10k · xG +0.045k · 개인기 돌파 +0.16 · 수비 접근 속도 ×1.14×1.08 · `fastBreakRun` 상시 발동(상대 라인이 올라오지 않았어도).
  - **공격** `decide` 슈팅 확률 +0.24k · `shoot` 정확도 +0.19k · xG +0.115k · 사거리 +4 · 침투 깊이 8→13 · `assignRuns` 간격 ×0.55 + **1명 추가**.
  - **중거리** 사거리 +18 · xG +0.085 · 슈팅 확률 +0.24k.
  - **전개** 패스 속도 ×1.28 · 오차 0.9/1.3/1.5 · 캐리어 탈취 저항 ×0.60(빌드업 ×0.72) · 차단 ×0.52 · 모멘텀 회복 +0.45/패스 · 인버티드 풀백은 중원 패스 +14·정확도 +0.05·xG +0.03.
  - **템포** 이동 속도 ×1.30/×1.24 · 라커룸 일갈은 정확도 +0.06 · 슈팅 ×1.08 · 슈퍼 조커는 **45분부터** 정확도 +0.11k (+60분 이후 +0.05k 추가) · xG +0.05k · 체력 소모 ×0.76/0.86.
  - **수비** 상대 xG −0.115/−0.135 · 파이브백 블록 −14 · 오프사이드 트랩 라인 +10 · 원톱 고립은 상대 전진 패스 점수 −26.
  - **세트피스** xG +0.11 · 헤더 경합 +16k · 타겟맨 헤더 +14k · 직접 프리킥 xG +0.11.
- **카드 무게 가드** `cardK(side)`: **−10 이하 0.78 · −14 이하 0.62**, 그 밖(±8 이내 포함)은 **1.0**.

### ② 터치라인·커스텀 전술 (`TOUCH_SHOT` · `TOUCH_CLEAR` · `TOUCH_CHASE`)

| 지시 | v45 값 |
| --- | --- |
| 공격 성향 → 슈팅 시도 | 수비적 **0.84** · 균형 1 · 공격적 **1.15** · 총공세 **1.30** |
| 공격 성향 → 걷어내기 성향(자기 진영 46% 이하) | 수비적 **7.5%** · 균형 2.2% · 공격적 0.8% · 총공세 0.4% |
| 압박 강도 | `TOUCH_PRESSURE` ±15/17 → **±22/24** · `TOUCH_CHASE` −8% / +9% |
| 수비 라인 | ±9 → **±12** |
| 커스텀 전술 | `ctacLine` ±7→**±10** · `ctacPress` ±9→**±15** · `ctacWing` ±1→**±1.15** |

- `M.setTouch` 는 이제 콜아웃에 **효과 요약 두 줄**(`touchFx.sub`, `touchFxLine()`)을 띄우고, 라이브 지시 스트립도 `슛×1.3 접근+9%` 를 함께 보여 준다.

### ③ 피치 연출

- `drawGroundAura` — 밝은 띠 + 회전 점선 + **펄스 링**(2겹)으로 강화(성능을 위해 canvas `shadowBlur` 는 쓰지 않음).
- `drawTacCall` — `tacCall(text,color)` 로 피치 상단 중앙에 콜아웃. 걸리는 순간: 압박 탈취 · 역습 탈취 · 역습 전환 · 길목 차단 · 압박(2명 이상 붙음, 4초 제한) · 침투 수신 · 대포알 · 하프스페이스 슛 · 잠금(수비 카드 중 선방).
- 상단 배너: `updateHud` 의 `.tac-strip` 에 `⚡ 전술 발동` 캡션 + `v45` 글로우(Pill 이름·에이스·남은 초 · 게이지).
- 계측: `M.v45()` — 배율표 · 활성 카드 · 콜아웃 수 · `pressTackle/counterTackle/tikiKeep/throughOk/longShot/lockSave/apexShot` · 터치라인 배율 · `cardK` · 압박 설정.
- `M.qaSim({holdCard:'gegen'})` — 하네스 전용, 카드 하나를 계속 되살려 90분을 돌린다(카드별 영향력 측정).

### ④ 실측 — 대조 시뮬 (`scripts/v45_cards.py` · 카드 6장 자동 개입 · 80 컨디션/66 사기 · Math.random 비시드라 표본마다 흔들린다)

| 대진 | 모드 | 표본 | 승/무/패 | 득점 | 슈팅 | xG | 점유 | 0:0 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 62 vs 62 | **무카드**(v44 기본) | 30 | 40/30/30 | 1.07 : 0.97 | 5.3 : 4.5 | 1.02 : 0.84 | 51.3 | 3% |
| 62 vs 62 | 무카드 | 50 | 40/26/34 | 1.18 : 0.98 | 5.4 : 4.8 | 1.17 : 1.07 | 51.0 | 6% |
| 62 vs 62 | 카드(균형) | 30 | 47/23/30 | 1.30 : 1.03 | 5.6 : 5.1 | **1.38 : 0.86** | 51.4 | 7% |
| 62 vs 62 | 카드(균형) | 50 | 32/36/32 | 1.18 : 1.10 | **6.0 : 5.0** | **1.37 : 0.97** | 51.2 | 8% |
| 62 vs 62 | 카드 + 공격적/전방압박 | 30 | **57/27/17** | **1.50 : 0.70** | **7.7 : 3.8** | **1.49 : 0.65** | 46.9 | 13% |
| 60 vs 64 (−4) | **무카드** | 40 | 28/40/32 | 1.10 : 1.00 | 5.0 : 5.1 | 0.96 : 1.04 | 50.9 | 12% |
| 60 vs 64 (−4) | 카드(균형) | 40 | 32/35/32 | 1.10 : 1.05 | 5.9 : 5.7 | 1.09 : 1.13 | 50.0 | 10% |
| 60 vs 64 (−4) | 카드 + 공격적/전방압박 | 40 | **50/22/28** | 1.05 : **0.72** | **7.5 : 4.4** | **1.14 : 0.76** | 46.7 | 12% |

- **기본 밸런스는 v44 그대로**: 무카드 62v62 1.07~1.18 : 0.97~0.98 · 0:0 3~6% · 슈팅 5.3:4.5 (v44 기록 1.27:0.90 · 0:0 7~13% · 5.5:4.4). 70v60 **92/8/0 · 2.83:0.25** · 80v60 **100% · 3.60:0.10** (v44 75~90% · 2.30~2.42:0.25~0.58 / 100% · 4.17~4.42:0.08).
- **카드 단독(자동 개입)은 슈팅·xG를 올리고 실점 xG를 깎지만 승률은 표본 흔들림 안** — 자동 개입이 "제일 싼 카드를 아무 때나" 쓰는 프록시라서다(사람이 승부처에 쓰면 아래 카드별 수치만큼 터진다).
- **카드 + 터치라인 적극 사용**은 두 대진 모두 확실히 기운다: 62v62 xG **1.02 → 1.49** · 상대 xG **0.84 → 0.65** · 슈팅 **5.3 → 7.7**, 60v64 승률 **28% → 50%** · 상대 슈팅 **5.1 → 4.4** · 상대 xG **1.04 → 0.76**. 점유율은 51% → 46~47%로 내려간다(전방 압박·직구 축구의 대가).
- 카드 18종 개별 영향력(62v62 · `holdCard` = 카드 하나를 계속 켜 둔 90분 · `scripts/v45_cardsel.py` · 6~12경기): gegen 슈팅 **7.3:2.0 · 상대 xG 0.35**(기준 1.19) · setpiece **13.7슈팅 · xG 3.88** · longshot **10.0슈팅 · xG 2.32** · offside **상대 슈팅 1.0 · 상대 xG 0.25** · trigger 점유 **58.9%** · halfspace **xG 2.49:1.14** · invert **xG 1.80:0.91 · 점유 54.6** · roar **xG 1.73:1.36** · build **상대 xG 1.26→0.94 · 점유 47.6→52.0** · counter **상대 슈팅 4.3 · 상대 xG 0.92**.

### ⑤ 검증
- **`scripts/v45_check.py` 23/23 PASS** — 발동 배너(캡션·게이지·넘침 0) · 발밑 오라 · 전술 콜아웃 발생 · 터치 지시 반영 + 2줄 콜아웃 · 90분 완주(clock 90 · ended) · fps **×1 60.0 / ×2 60.9 / ×3 59.2** · 세로 회전 · v44 세이브 · 무카드 6경기 · `__DS_ERRS` 0 · pageerror 0 · HTTP 4xx 0.
- **`scripts/v42_check.py` 64/64 PASS** · **`scripts/v42_regress.py`** 오류 0 · fps 60.6 · FA컵/PK/대진표/S매치/PvP/이벤트/시즌결산/옛세이브 정상.
- 스크린샷: `preview/v45/` — `v45-card-aura-844x390.png` · `v45-card-aura-zoom-844x390.png` · `v45-callout-844x390.png` · `v45-touch-callout-844x390.png` · `v45-result-844x390.png` · `v45-rotate-390x844.png` · `v45-oldsave-squad-844x390.png` (라이브: `v45-live-*.png`)

### ⑥ 라이브 (`?v=45&b=47` · 2026-11-30)
- 배포: **Git Data API**(blob→tree→commit→ref, fast-forward) — `e3bd2be` (코드·문서·스크린샷) · `scripts/v45_push.py` (git clone/push 는 HTTP 413).
- `index.html`·`js/match.js`·`js/game.js`·`css/style.css`·`sw.js`·`HANDOFF.md` **md5 로컬과 일치**(push 후 ~48초) · `sw.js` 캐시 **`dot-soccer-v45-20261130`** · `manifest` v=45.
- **`scripts/v45_check.py` 라이브 23/23 PASS** — 발동 배너 2장(`게겐프레싱 22s` · `하프스페이스 침투 20s`, 캡션·게이지 99%·넘침 0) · 전술 콜아웃 `⚡ 압박!` · 터치 지시 2줄 콜아웃 · **90분 완주**(clock 90 · ended) · fps **×1 57.9 / ×3 56.0** · 토큰 22/22 · 세로 회전 · v44 세이브 · **오류 0 · 콘솔 0 · HTTP 4xx 0**.

## 2-15. v46 — U-18 유망주 자동 2군 출전 · 아카데미 리그 순위 보상 (`?v=46&b=48`, 2026-11-30)

> 유저 지시: **"아카데미에 유망주가 들어와도 2군 출전 버튼을 안 누르면 시즌 내내 0경기 — 자동으로 나가게 하고, U-18 리그 순위 보상도 달라."**

### ① 자동 2군 출전 등록 — `js/game.js` `autoReserveProspects(list, why)`

```js
function autoReserveProspects(list, why) {
  var r = ensureReserve(), added = 0, i, id;
  r.autoReg = 1;                                  // 옛 세이브 1회 보정 중복 방지 표식
  for (i = 0; i < list.length; i++) { id = list[i] && list[i].id;
    if (!id || r.ids.indexOf(id) >= 0) { continue; } r.ids.push(id); added++; }
  if (added) { S.log.push('S' + S.season + ' 유소년 ' + added + '명 U-18 자동 출전 등록 (' + why + ')'); }
  return added;
}
```

| 호출 지점 | 넘기는 목록 |
| --- | --- |
| `ensureYouth()` 시즌 전환·첫 생성 | **이번에 새로 만든 유망주만**(`freshY`). 남아 있던 `keep` 은 제외 |
| `doYouthReroll()` | 새 후보 전원 |
| `pickAudition()` | 지명한 1명 |
| `load()` 옛 세이브 보정 | `reserve.played === 0 && ids.length === 0` 일 때만 `youth.intake` 전원 + `v46 유소년 N명 U-18 자동 출전 등록 (옛 세이브 보정)` 로그 |

- **수동 대기 존중**: `doYouthReserve` 로 OFF 한 선수는 `autoReserveProspects` 목록에 등장하지 않으므로 `ensureYouth()` 재호출·`renderAll`·라운드 진행 어디에서도 다시 켜지지 않는다(검증 `manual` 모드 8/8).
- **진행 중 세이브 불간섭**: 등록이 있거나 `played > 0` 인 세이브는 보정하지 않고, `S.reserve.autoReg` 로 두 번 돌지 않게 막았다.
- `ensureReserve()` 가 `autoReg` 를 0으로 보정한다(옛 세이브 로드 시 `typeof` 검사).

### ② U-18 아카데미 리그 순위 보상 — `ACADEMY_REWARDS` · `academySeasonResult()` · `applyAcademySeasonReward()`

```js
var ACADEMY_REWARDS = {
  champ: { money: 8000, rep: 12, core: 1, shard: 2 },   // 1위 우승
  top3:  { money: 4000, rep: 6,  core: 0, shard: 1 }    // 2~3위
};
var ACADEMY_TOP_BONUS = { money: 2000, exp: 150 };      // 득점왕(우리 유망주가 U-18 득점 1위)
```

- **계산** `academySeasonResult()` — `sortAcademy(L)` 뒤 우리 행(`.me`) 순위를 읽고 `row.p > 0` 일 때만 보상을 정한다. 득점왕은 `reserveTopScorers(1)[0]` 이 **우리 유망주**(`ai` 아님)일 때만.
- **연결** `ensureSeasonReview()` 가 `S.seasonReview.academy = academySeasonResult()` 로 결산에 싣고, `newSeason()` 이 **리그 상금·보드진 목표·시상식 다음에** `applyAcademySeasonReward(rv.academy)` 를 호출한다(새 시즌 시작 때 다른 보상과 함께 한 번에).
- **중복 방지** `aca.awarded = true` 를 지급 첫 줄에서 세운다. 같은 객체로 재호출하면 `null` 을 돌려주고 아무것도 더하지 않는다(`newSeason` 이 `S.seasonReview = null` 로 비우는 것과 이중 방어).
- **표시** `academyReviewHTML()` — 결산 시트 FA컵 블록 아래 **U-18 아카데미 리그** 블록(최종 순위·전적·득실·승점·순위 보상·득점왕, `새 시즌 시작 시 지급` / `지급 완료`). 클럽 > 유소년 U-18 카드 아래 `.ac-rew` 로 상시 보상표 안내.
- **로그** `S1 U-18 아카데미 리그 1위 우승 🏆 — 10,000 · 명성 +12 · 각성 코어 +1 · 전술 조각 +2 · 득점왕 OOO EXP +150`.
- **득점왕 경쟁이 실제가 되게**: `simAcademyRound()` 가 다른 구단 득점도 `L.scorers` 에 쌓는다(`aiAcademyScorer(L, team, slot)` — `h32(시즌|구단|순번)` 시드로 이름 고정, 포트레이트 없음). `reserveTopScorers()` 출력에 `id`·`ai` 를 실어 보내고, **U-18 MVP(`reserveMVPCand`)는 `ai` 항목을 건너뛴다**(승격식 대상이 다른 구단 선수가 되면 안 됨).

### ③ 검증 (`scripts/v46_check.py`)

| 모드 | 확인값 |
| --- | --- |
| `auto` | 새 세이브 intake 3 = reserve.ids 3(전원) · 로그 `S1 유소년 3명 U-18 자동 출전 등록` · 카드 `.rvp.on` 3개 · 보상 안내 표시 · 가로 넘침 0 |
| `round` | 리그 1라운드에 U-18 1경기 자동 진행(`me.p 1`) · 3명 전원 평점·EXP(+153~+509) · 통산 apps +1 · 순위 문구 `U-18 1위 · 1경기 1승 0무 0패 (3:0, 3점)` · 다른 구단 득점자 9명 · 아카데미 표 8팀·득점 순위 4행 · 90분 완주 · fps 60.3 |
| `manual` | `youthreserve` OFF → `ensureYouth`·`renderAll`·`simRound` 후에도 유지(ids 2) · 그 선수는 U-18 명단 제외 · 카드 ▶ 2개 |
| `reward` | 1위 → `champ`(8,000·12·1·2) + 득점왕 2,000 = **10,000** · 결산 블록 `1위 우승 🏆 · 10,000 · 새 시즌 시작 시 지급` · `newSeason` 총액 일치 · 코어 +1 · 조각 +2(+시즌 결산 2) · 명성 +12 · **득점왕 유망주 EXP +150** · 재지급 `null` · 새 시즌 리그 초기화(p 0) · 빈자리 충원 유망주 자동 등록 · 2~3위 지급 4,000·6·0·1 · `p 0` 이면 보상 없음 |
| `reward2` | 2위 → 4,000·명성 +6·조각 +1(코어 0) · 다른 구단 득점왕이면 보너스 없음(`U-18 득점왕 OOO · 다른 구단`) · 실제 지급 일치 |
| `oldsave` | 등록 0·경기 0 → 유망주 3명 자동 등록 + 보정 로그 · 등록 1·경기 7 → 그대로(불간섭) · 오류 0 |
| `ui` | U-18 카드 180px · 아카데미 표 342px · `.ac-rew` 8.5px/33px · 가로 넘침 0 |
| `rotate` | 390×844 `#rotate` display flex · opacity 1 |
| **합계** | **60/60 PASS** · `window.__DS_ERRS` 0 · pageerror 0 · HTTP 4xx 0 |

- **회귀**: `scripts/v42_check.py` **64/64** · `scripts/v45_check.py` **23/23** · `scripts/v44_check.py` **51/53**(실패 2건은 `?v=44&b=46`·`title v44` 고정 문자열 검사 — v45 배포 때도 이미 실패하던 이력용 검사). v44 C3 는 v46 자동 등록에 맞춰 "이미 켜진 유망주를 토글로 끄지 않게" + `dPlayed == 1` 로 고쳤다.
- 스크린샷: `preview/v46/` — `v46-auto-reserve-844x390.png` · `v46-round-u18-844x390.png` · `v46-round-academy-844x390.png` · `v46-round-result-844x390.png` · `v46-manual-bench-844x390.png` · `v46-season-u18-844x390.png` · `v46-season-u18-top3-844x390.png` · `v46-ui-youth-844x390.png` · `v46-oldsave-auto-844x390.png` · `v46-rotate-390x844.png`

### ④ 라이브 (`?v=46&b=48` · 2026-11-30)

- 배포: **Git Data API**(blob→tree→commit→ref, fast-forward) — `52ba7bc` (코드·문서·스크린샷 20파일) · `scripts/v46_push.py` (git clone/push 는 HTTP 413).
- **md5 로컬 일치**(push 후 ~48초): `index.html` `4ceb1897` · `js/game.js` `0d9854f7` · `css/style.css` `a59f0af7` · `sw.js` `719b25da` · `manifest.webmanifest` `2468902a` · `sw.js` 캐시 **`dot-soccer-v46-20261130`** · `index.html` 의 `?v=46&b=48` 10곳.
- **`URL=... python3 scripts/v46_check.py preview/v46 all` → 라이브 60/60 PASS** — 새 세이브 U-18 자동 등록 3명 · 리그 1라운드 자동 U-18 경기(`4:2 · U-18 1위 · 1경기 1승`) · 90분 완주(clock 90 · ended) · fps **60.3** · 1위 우승 보상 10,000 지급·중복 없음 · 2위 상위권 4,000 · 옛 세이브 보정 · 세로 회전 · **오류 0 · 콘솔 0 · HTTP 4xx 0**.
- 스크린샷: `preview/v46/v46-live-auto-reserve-844x390.png` · `v46-live-round-u18-844x390.png` · `v46-live-round-academy-844x390.png` · `v46-live-manual-bench-844x390.png` · `v46-live-season-u18-844x390.png` · `v46-live-season-u18-top3-844x390.png` · `v46-live-ui-youth-844x390.png` · `v46-live-oldsave-auto-844x390.png` · `v46-live-rotate-390x844.png`

## 2-16. v47 — 초보 감독 도감(? 가이드) · 실전 전술 팁 · 홈 4단계 가이드 (`?v=47&b=49`, 2026-11-30)

> 유저 지시: **"입문 가이드를 강화해 달라 — 상단 [? 가이드]로 여는 초보 도감(전술·카드/스쿼드·체력/구단 육성), 첫 경기 코치마크를 실전 팁으로, 경기 중 승부처 전술 팁 1~2회, 홈 가이드 4단계 + 마이팀·클럽 1줄 힌트."**

### ① 초보 감독 도감 — `js/game.js` `guideBookModal(tab)` · `GUIDE_BOOK` · `guideBookBody(k)`

- **여는 곳**: 상단바 `.tb-chips` 의 `[? 가이드]`(`data-act="guidebook"`) — 어느 탭에서든. 홈 가이드 카드의 `[? 초보 도감 열기]`(`.gd-book`), ② 단계의 `[? 도감]`, 1줄 힌트의 `[? 도감]` 도 같은 액션.
- **모달**: 기존 `setSheet(title, body, 'gb-sheet')` 재사용. 3탭 `GUIDE_BOOK` = `tac`(전술·카드 공략) / `squad`(스쿼드·체력) / `grow`(구단 육성). 탭 전환은 `data-act="gbtab" data-t="..."` → `guideBookModal(t)` 재렌더(현재 탭은 모듈 변수 `guideBookTab`).
- **내용의 근거(빌드 실측값)**: 카드 지속 `DS.CARDS[].dur` 8~26초(주로 16~24 · 게겐프레싱 22 · 하프스페이스 20 · 파이브백 26 · 오프사이드 16 · 슈퍼 조커 20 · 조커 타임 18) · 하프타임 추천 기준 `ADV.stam 62` / `ADV.stamProj 55` · 교체 `MAX_SUBS 5` · 시설 `훈련장(+8%/Lv) → 메디컬룸(+7/Lv) → 아카데미(+4%/Lv·코치 슬롯)` · 감독 스킬 MP `a1 4 · d1 4 · d2 7 · y1 4 · y2 7`.
- **팁 토글**: 시트 하단 `.gb-opt` — `data-act="tiptoggle"` → `S.guide.tips` 반전 + `DS.Match.setTips()` 즉시 반영.
- **가이드 연동**: `guideBookModal()` 끝에서 `guideMark('tactic')` → 홈 ② 단계 완료.

### ② 첫 공식전 코치마크 개편 — `TUT_STEPS`

- 4단계 선택자(`#m-pitch` · `#m-hand` · `.m-acts [data-act=subs]` · `#m-speeds`)는 그대로 두고 **본문만 실전 팁으로 교체**: ① 점수 차에 따른 지시 전환 ② 카드는 15~24초 승부처용(60분 이후 동점·열세에 아끼기) ③ 체력 60% 아래면 교체(추천서 62%·예상 55%) ④ 승부처에서 ×1로 내려 지시·카드.

### ③ 경기 중 승부처 전술 팁 — `js/match.js` `M.tipFor(when)` · `showTipBar()` · `M.v47()`

| 항목 | 값 |
| --- | --- |
| 발생 시점 | **하프타임 1회**(추천서 `.adv-tip` 안, 추천서가 안 뜨면 후반 시작과 함께 힌트 바) + **후반 68분 1회**(피치 좌상단 `.m-tip47` + 중계 로그) |
| 상한 | **경기당 2회** (`v47.count`) — 슬롯은 half/late 2개, 같은 슬롯 재호출은 캐시 반환(패널 재렌더 안전) |
| 문구 선택 | 선발 3명↑ 체력 50% 이하 → `체력 경고` / 1점 뒤짐 → `한 점 뒤지는 중`(`[총공세]`+게겐프레싱·하프스페이스) / 1점 리드 → `리드 지키는 중`(`[수비]`+파이브백·오프사이드) / 동점 → `팽팽한 승부`(카드 타이밍) |
| 중복 방지 | 하프타임과 같은 태그면 `V47_LATE_SAME` 후반용 문구로 교체, `tipPanelMark()` 로 패널 표시 여부를 기억해 후반 시작 때 재표시하지 않음 |
| 끄기 | `cfg.tips === false`(`buildMatchCfg` 가 `guideTipsOn()` 전달)면 `tipFor` 가 항상 null · 힌트 0회 |
| 정리 | 14초 카운트다운(`tipTimer`, step 안) · ✕(`data-act="tipclose"` → `M.hideTip()`) · `M.tipReset()`(경기 시작·QA 훅) |
| 엔진 영향 | **없음** — DOM 힌트와 `say()` 한 줄뿐. 확률·밸런스 상수는 손대지 않았다(v45 `V45`·v43 `V39_*` 그대로, 회귀 23/23) |

### ④ 홈 4단계 가이드 · 1줄 힌트

- `GUIDE_STEPS` = `team`(마이팀 적성) · **`tactic`(전술·감독실 — `[열기]` + `[? 도감]`)** · `kickoff` · `club`. `guideHTML()` 은 `GUIDE_STEPS.length` 로 `/4` 표기, 단계별 버튼은 `guideStepBtns()`.
- 1줄 힌트 `hintBarHTML(k, icon, text, compact)` — `squad`(마이팀 `.sq-right` 최상단, compact) · `club`(`clubSubHTML()` 아래 전폭). 닫기는 `S.guide.hide[k]` 에 기억(`data-act="hintclose"`).

### ⑤ 검증 (`scripts/v47_check.py`) — 61/61 PASS

| 모드 | 확인값 |
| --- | --- |
| `guide` | `[? 가이드]` 51×22px · 도감 3탭 전환(전술 4행 / 스쿼드 3행 / 육성 3행) · 가로 넘침 0 · 도감 열람 → ② 완료 · 팁 토글 끄기·세이브 지속·다시 켜기 · 홈 4단계·`[? 도감]`·`[? 초보 도감 열기]` · 클럽 힌트 774×32 잘림 0 · 마이팀 힌트 294×24 잘림 0 · 두 힌트 ✕ 접기·재노출 없음 |
| `tut` | 첫 리그 킥오프 1.3초 뒤 코치마크 · 4점 표시 · ② `15~24`+`60분` · ③ `체력 60%`+`5명` · ④ `[시작]` → `tut.done`·경기 재개 |
| `tip` | 점수 3분기 문구(뒤짐/0:0/리드) · 1회당 카운트 1 · 슬롯 2개 상한 · 하프타임 추천서 `.adv-tip`(그때 0:1 → `한 점 뒤지는 중`) · 후반 시작 재표시 없음 · 68분 힌트 바 440px(피치 안) · 후반 문구 다름 · ✕ 닫기 · 90분 완주(count 2) · 끈 상태 0회 |
| `oldsave` | `S.guide` 에 `tips`/`hide` 없는 세이브 → 팁 켜짐·힌트 표시·4단계·도감 열림·오류 0 |
| `rotate` | 390×844 `#rotate` flex·opacity 1 |
| **합계** | **61/61 PASS** · `window.__DS_ERRS` 0 · pageerror 0 · HTTP 4xx 0 |

- **회귀**: `scripts/v42_check.py` **64/64** · `scripts/v45_check.py` **23/23** · `scripts/v46_check.py` **60/60**.
- 스크린샷: `preview/v47/` — `v47-guide-tac-844x390.png` · `v47-guide-squad-844x390.png` · `v47-guide-grow-844x390.png` · `v47-home-4steps-844x390.png` · `v47-club-hint-844x390.png` · `v47-squad-hint-844x390.png` · `v47-tut-1-844x390.png` · `v47-tut-2-844x390.png` · `v47-tut-4-844x390.png` · `v47-halftime-tip-844x390.png` · `v47-late-tip-844x390.png` · `v47-oldsave-guide-844x390.png` · `v47-rotate-390x844.png`

### ⑥ 라이브 (`?v=47&b=49` · 2026-11-30)

- 배포: **Git Data API**(blob→tree→commit→ref, fast-forward) **`4a7805b`**(코드·문서·로컬 스크린샷 13장) → **`043794a`**(라이브 검증 값·라이브 스크린샷) → **`7e8993c`**(도감 시트 844×360 압축: `.gb-opt` sticky + `max-height:412px` 미디어쿼리 — 탭·4행·토글이 스크롤 없이 한 화면). push 후 **~45~60초** 반영. (git clone/push 는 HTTP 413 — `scripts/v47_push.py`.)
- **md5 로컬 = 라이브 일치**: `index.html` `484ab55d` · `js/game.js` `4ab0f0a6` · `js/match.js` `dc82e9a6` · `css/style.css` `724e281b` · `sw.js` `f72d5312` · `manifest.webmanifest` `b9b95ab9` · `sw.js` 캐시 **`dot-soccer-v47-20261130`** · `index.html` 의 `?v=47&b=49` 10곳.
- **`URL=...?v=47&b=49 python3 scripts/v47_check.py preview/v47 all` → 라이브 65/65 PASS** — 도감 3탭·팁 토글·홈 4단계·1줄 힌트 접기 · 코치마크 4단계(15~24초·체력 60%) · 하프타임 `.adv-tip`(그때 0:0 → 팽팽한 승부) · 후반 68분 힌트 바 440px · 경기당 2회 상한 · 끈 상태 0회 · 90분 완주 · 옛 세이브 · 세로 회전 · **오류 0 · 콘솔 0 · HTTP 4xx 0**.
- 스크린샷: `preview/v47/` 라이브분 — `v47-live-guide-tac-844x390.png` · `v47-live-guide-squad-844x390.png` · `v47-live-guide-grow-844x390.png` · `v47-live-home-4steps-844x390.png` · `v47-live-club-hint-844x390.png` · `v47-live-squad-hint-844x390.png` · `v47-live-tut-1/2/4-844x390.png` · `v47-live-halftime-tip-844x390.png` · `v47-live-late-tip-844x390.png` · `v47-live-oldsave-guide-844x390.png` · `v47-live-rotate-390x844.png`

## 2-17. v48 — 슈팅 거리 재설계(치고 들어가기) · 인플레이 크로스 → 헤더/발리/아크로바틱 (`?v=48&b=50`, 2026-11-30)

### ① 문제 — 슈팅의 94%가 14~30m, 박스 안은 1.9%
- v47 실측(라이브 `?v=47&b=49` · `scripts/v48_sim.py` 62v62 30경기): 슈팅 5.3:4.2 · **박스 안(11.5m 이내) 1.1%** · 거리 밴드 `[0, 18, 103, 128, 2]`(8~14 / 14~22 / 22~30 / 30+) → **22m+ 52%**, 14~30m 92%.
- 원인 2개: ① `decide()` 의 `pShot = inBox ? 1.0 : (dist<18 ? 0.85 : (dist<24 ? 0.55 : 0.42))` ② **오픈 찬스 예외**(`openChance` = 수비 2.5 이상 떨어짐 → `pShot = 0.92`)가 엔진에서 거의 항상 참이라 15~30m 슛이 쏟아졌다(측정: 슛 판단 16회 중 10회가 이 예외).
- 인플레이 헤더가 없는 이유: 헤더 슛(`resolveContest`)이 **코너·프리킥 세트피스에서만** 호출되고, 일반 크로스(`type='cross'`)는 땅볼 패스처럼 받아서 차는 구조였다.

### ② 바뀐 것 — `js/match.js` `V48` 표 · `decide()` · `penetrate()` · `launchAirCross()` · `resolveAirCross()`

| 골문까지 | v47 | **v48** |
| --- | --- | --- |
| 박스 안 (<11.5m) | 1.0 | **1.0** |
| 11.5~15.5m | 0.85 | **0.48~0.58** |
| 15.5~22m | 0.55 | **0.15~0.22** |
| 22m+ | 0.42 | **0.06~0.09** (27m부터 0.06) |

- **치고 들어가기(`penetrate`)**: `dist ≥ 12.5` · `pressure ≥ 2.2` · 롱샷 카드/중거리 장인/완전 오픈 아님 → `chance(0.42×(0.85+dribbleSkill×0.4)×(dist<20 ? 1.55 : 1))` 로 ① 1:1 돌파(`beatMan`, ×1.06) ② 박스 침투 패스(`boxRunTarget(p,0.62)` + `kickPass('through')` + 리시버 `runTo/throughRun` 1.35초 — 실제로 박스에서 받는다) ③ 측면 전개 ④ **드라이브**(`driveForward`: 남은 거리 −4.5~7.5m = 박스 안을 목표, `driveT` 0.52~0.62초 동안 결정이 끊기지 않고 속도 ×1.22).
- **예외 유지**: `longshot` 카드(15~18m 0.78 · 18~24m 0.50 · 24m+ 0.34) · `중거리 장인` 패시브 `longProb>0`(19m 이내 0.56 · 밖 0.38) · 완전 오픈(수비 **9 이상** 떨어짐)만 0.86으로 강제. `v48t.longKept` 로 계측.
- **거리별 마무리 보정(`nearK`)**: `shoot()` 의 xG에 박스 안 ×0.68 · 11.5~16m ×0.97 · 16~22m ×1.12 · 22m+ ×1.10. (V39_XG 1.90은 슛이 22~30m에 몰려 있던 시절 값 — 슛이 가까워지면 골이 폭증해 2.67골이 나왔다.) **`fin` 슛(헤더·발리·아크로바틱)에는 nearK를 걸지 않고 `fin.xgK`만 쓴다.**
- **공중 크로스**: 측면(`|x−50|>20`) · 박스 근처(진행도 0.66+) 동료 · `V48.airCross 0.92` → `launchAirCross()` 가 `ball.kind='contest'` + `ball.z/vz/bend` 포물선(`vz=(h−0.8+0.5·G·dur²)/dur`, 도착 높이 h)으로 올린다. **높이 h가 마무리를 가른다** — 2.6~3.6(55%) 헤더 · 1.1~2.1(33%) 발리 · 3.7~4.5(12%) 아크로바틱 각.
- **`resolveAirCross()`** — 도착 지점 반경에서 공중 능력(`near×1.15 + atk×0.50 + jump×1.6 (+타겟맨 카드)`, 수비는 `def×0.55 + jump×1.1`)으로 승부. 공격 승리 → `shoot(p, dist, fin)` (종류별 `headXg 0.55 · volleyXg 0.62 · acroXg 0.58`, `acc −0.02~−0.07`), 수비 승리 → 헤더 클리어런스 + `play.counterT 3.0`(세컨볼·역습). 오프사이드 타깃이면 `boxRunTarget` 으로 바꿔 올린다.
- **마무리 이름/연출**: `🤯 다이빙 헤더!`(낮은 높이 24~48%) · `💥 파워 헤더!` · `🔥 논스톱 발리!` · `🤸 아크로바틱!` / `🌀 오버헤드 킥!`(높이 4.0+ 또는 45%). 새 포즈 **`header`**(hop ×1.55 + 머리 들이밀기 tilt 0.24) · **`acro`**(hop ×1.95 + 회전 tilt 0.85) — 기존 `jump`/`kick` 위에 얹어 프레임 부하 없이 그린다. 커멘터리·`💪 공중볼 경합!`·임팩트 링·킥 스윙·카메라 줌 포함.
- **계측기 `M.v48()`** — cfg · penetrate/penetrateTry/drive/boxPass · airCross/airLand · finish{header,dive,volley,acro,overhead} · finishShot/finishGoal · longKept · shotTry · diag{crossBlock, boxT, airTry, dec, boxDec, nearDec, boxShotTry}. **QA 훅 `M.qaAir(h)`** — 측면에서 강제 공중 크로스(높이 지정)로 연출·마무리를 재현(하네스 전용).

### ③ 실측 (`scripts/v48_sim.py` — v47 라이브와 같은 하네스로 비교)

| 대진 | 지표 | v47 | **v48** |
| --- | --- | --- | --- |
| 62v62 | 득점(경기당) | 1.33 : 0.77 | **0.98 : 1.02** (합계 2.00) |
| 62v62 | 0:0 | 7% | **5%** |
| 62v62 | 슈팅 | 5.3 : 4.2 | 4.5 : 3.9 |
| 62v62 | 박스 안 슈팅 비중 | **1.1%** | **7.1%** (표본 7~11%) |
| 62v62 | 22m+ 비중 | 52% | **18%** |
| 70v60 | 승률·득점 | 83% · 2.50:0.58(12경기) | **100% · 2.70:0.30**(10경기) |

- 60경기 계측: **공중 크로스 2.2회/경기 · 헤더 0.97 · 발리 0.33 · 아크로바틱 0.10 (마무리 1.4회/경기) · 마무리 득점 0.12회/경기** · 박스 침투 패스 2.45 · 드라이브 1.45 · 개인기 돌파 27.8회/경기(v47 21.7).
- 밸런스 조정 지점: 슛 확률은 `V48.shotNear/shotMid/shotFar`, 파고들기 빈도는 `V48.penK`, 크로스 비중은 `V48.airCross`, 결정력은 `nearK`(shoot 안)와 `V48.headXg/volleyXg/acroXg` 한 곳씩.

### ④ 검증 (`scripts/v48_check.py`) — sim 15/15 · air 5/5 · match 6/6 · ui 4/4 · oldsave 1/1 · rotate 1/1

| 모드 | 확인값 |
| --- | --- |
| `sim` | 확률표·기준(12.5m/2.2) · 62v62 합계 1.5~2.8 · 0:0 ≤25% · 박스 비중 ≥5% · 22m+ 비중 17~23% · 공중 크로스 ≥0.6/경기 · 헤더/발리/아크로바틱 발생 · 돌파/드라이브/박스 패스 발생 · 롱샷 카드 longKept 20 · 중거리 장인 longKept 5 · 70v60 승률 100% |
| `air` | `M.qaAir` → `ball.kind contest` · 헤더(최대 6회 내) · 발리(낮은 크로스) · 아크로바틱/오버헤드(높은 크로스) · 중계 문구 "솟아올라 파워 헤더!" |
| `match` | fps **59.8**(×1) · 하프타임 46분 · **90분 완주**(clock 90) · 토큰 22/22 · 가로 넘침 0 |
| `ui`/`oldsave`/`rotate` | 홈·마이팀·클럽 넘침 0 · `[? 가이드]` 유지 · 옛 세이브 오류 0 · 390×844 회전 안내 |

- **회귀**: `v42_check` **64/64** · `v45_check` **23/23** · `v46_check` **60/60** · `v47_check` **61/61** · pageerror 0 · 콘솔 0 · 4xx 0.
- 스크린샷 `preview/v48/` — `v48-cross-air` · `v48-cross-header` · `v48-cross-volley` · `v48-cross-acro`(오버헤드 킥) · `v48-match` · `v48-match-result` · `v48-home/squad/club` · `v48-rotate`.

### ⑤ 라이브 (`?v=48&b=50` · 2026-11-30)

- 배포: **Git Data API**(blob→tree→commit→ref, fast-forward) **`a79a5d7`**(코드·문서·v48 하네스·로컬 스크린샷 10장). push 후 **~50초** 반영(`?v=48&b=50` 폴링). (git clone/push 는 HTTP 413 — `scripts/v48_push.py`.)
- **md5 로컬 = 라이브 일치**: `index.html` `6c69e87f` · `js/match.js` `c9441c8f` · `sw.js` `fd5d1fc7` · `manifest.webmanifest` `046bab06` · `sw.js` 캐시 **`dot-soccer-v48-20261130`** · `index.html` 의 `?v=48&b=50` **10곳**.
- `URL=https://hojin8811-dev.github.io/Dot-soccer/?v=48&b=50 python3 scripts/v48_check.py preview/v48 match|air` — **match 6/6**(fps **59.2** · 하프타임 46분 · **90분 완주** clock 90 · 토큰 22/22 · 넘침 0) · **air 5/5**(공중 크로스 → 🤯/💥 헤더 · 🔥 논스톱 발리 · 🌀 오버헤드 킥 · 말풍선/중계 확인) · **오류 0 · 콘솔 0 · HTTP 4xx 0**.
- 라이브 실경기 계측: 인플레이 공중 크로스 **1회**(홈) · 치고 들어가기 **12회** · 드라이브 **4회** · 박스 침투 패스 1회 · 슛 판단 5회.
- 스크린샷: `preview/v48/` 라이브분 — `v48-live-cross-air-844x390.png` · `v48-live-cross-header-844x390.png` · `v48-live-cross-volley-844x390.png` · `v48-live-cross-acro-844x390.png` · `v48-live-match-844x390.png` · `v48-live-match-result-844x390.png`

## 2-18. v49 — 진짜 축구 경기 연출 4종 · 코너킥 대형 수정 (`?v=49&b=51`, 2026-11-30)

### ① 네 가지 연출 — `js/match.js` `V49` 표 · `v49t` · `v49Tick()`

| 연출 | 발동 조건(V49) | 실측 62v62 40경기 | 연출 |
| --- | --- | --- | --- |
| ① 세컨드볼 | 근거리(24 이내) 유효슈팅 선방 중 `parry 0.24`(쿨 20초·팀당 3회) / 골대 강타 후 `postReb 0.45` | 쳐내기 0.2~0.6 · 골대 리바운드 0.4 · 쇄도 승부 0.6~0.75(공격 확보 0.25 / 수비 클리어 0.35~0.5) | `🧤 쳐냅니다!` → `⚡ 세컨드볼 쇄도!`(원터치 슛 `rebShot 0.60`) 또는 `🧱 걷어냅니다!` |
| ② 스위퍼 키퍼 | 진행도 0.60+ · 중앙 통로 · 수비 5 이상 · 쿨 20초·팀당 2회 (`v49SweepWatch`는 매 프레임 감시, 스루패스 `v49SweepStart`는 예고 전진) | 전진 4.0 · 1:1 경합 0.6(키퍼 클리어 0.25 / 돌파 0.35) | `🧤 튀어나온다!` → `🧤 전진 클리어!` / `🎯 1:1 찬스!` → `🧊 침착한 마무리!` (칩슛 `chipXg 0.55`) |
| ③ 2:1 원투·오버래핑 | 공격 진영 0.46+ 짧은 패스 직후 `giveGo 0.52`(쿨 16초·성공 6회) · 리턴 `returnK 0.74` | 시도 7~8 · 성공 3.3~4.0 · 오버래핑 1.4~1.8 | `🔁 원투!` → `🔁 원투 패스!` + 점선 연계 궤적(`play.oneTwoLine`) |
| ④ 극장골 | 88분+ **1점 차 열세** 팀 코너(컵·대륙은 동점·열세) · 팀당 1회 | 드묾(QA `M.qaGkCorner`) | `🧤 골키퍼까지 올라옵니다!!` + 키퍼를 박스(골문 10.5)로 스냅, 경합 후 복귀 — 그 사이 역습은 빈 골문(xG ×1.32) |
| ④ 시간 끌기 | 87분+ **1점 차 리드** 팀이 코너 부근(진행도 0.74+·|x−50| 24+) 볼 소유 · 쿨 24초·팀당 2회 | 드묾(QA `M.qaWaste`) | `⏳ 시간 끌기` — 2.4초 볼 키핑 + 안전한 짧은 패스 |

- **계측** `M.v49()` — parry/postReb/rebWin/rebClear/rebShot/rebGoal · sweepTry/sweepClear/sweepBeaten/sweepDuel/sweepEnd/sweepLog · oneTwoTry/oneTwo/overlap · gkUpN/gkUpHead/gkUpGoal · waste · **cornerLanding/cornerBox**.
- **QA 훅**(하네스 전용) — `M.qaParry()` · `M.qaSweep()` · `M.qaOneTwo()`/`M.qaOneTwoReturn()` · `M.qaCorner(side)` · `M.qaGkCorner(side)` · `M.qaWaste(side)` · `M.qaStep(n)`(프레임 진행 + 상태 반환).
- **주의** — `v49Tick()`은 `play.phase === 'play'`에서만 돈다(세트피스·골 세리머니 중 쿨타임 정지). `v49SweepEnd(reason)`은 `sweepEnd`·`sweepLog`에 이유를 남긴다(대부분 `lost` = 패스 차단·동료에게 연결).

### ② 코너킥 3건 수정 (유저 제보: "코너가 스로인 자리에서 올라오고, 박스에 인원이 없고, 박스 밖으로 떨어진다")

| 문제 | 수정 |
| --- | --- |
| 공·키커가 스로인 자리 | `doCorner()` — 공 `(0.6, 0.6)` / `(WORLD_W−0.6, WORLD_H−0.6)`, 키커 `(1.6, 1.6)` (v48은 2.4 / 2.2 · 4.6 / 3.2) |
| 박스에 인원이 없음 | `setpieceBox()` 코너 분기 — 공격 슬롯 **니어·파·스팟·6야드 혼전(`six`)·세컨스팟(`second`)** 5명 + 짧은 옵션 1명, 수비는 그 5명 **1대1 마크 + 존 2 + 포스트 커버** = 박스 안 공격 5·수비 8. 세트피스 이동속도 **2.2 → 4.0배**, `executeSetpiece` 코너에서 `v49SnapCornerBox()`로 슬롯 좌표 **스냅 + 박스 안 클램프** → **킥 순간 14~15명** 계측 |
| 낙하 지점이 박스 밖 | `launchContest()` — 코너일 때 `tx = clamp(34, 66)`, `ty = 골문에서 6.5~15.5`로 강제. 실제 지점은 `v49t.cornerLanding`, 인원은 `v49t.cornerBox` |

- 페널티 박스 실좌표(렌더 `Art.drawPitchLandscape` `pt(u,v)`): 골라인에서 **19.8**(u 0.165), 폭 **x 21.5~78.5**(v 0.215~0.785), 스팟 13.2. 그래서 "박스 안" 판정은 `|y−gy| ≤ 19.8 · x 21.5~78.5`, 낙하 클램프는 그보다 안쪽(6.5~15.5).

### ③ 밸런스 (`scripts/v49_sim.py`)

| 대진 | 지표 | v48 라이브 | **v49** |
| --- | --- | --- | --- |
| 62v62 60경기 | 득점(합계) | 1.27 : 0.63 (1.90) | **1.18 : 0.92 (2.10)** |
| 62v62 | 0:0 · 박스 비중 | 7% · 9.0% | **7%(표본 2~17%) · 9.3%** |
| 62v62 | 슈팅 · 공중 크로스 | 4.4 : 3.0 · 1.87 | 4.4 : 3.5 · 1.65 |
| 70v60 18경기 | 승률 · xG | — | **83% · 2.16 : 0.44** |

- 조정 지점: 쳐내기 `V49.parry/parryCool/parryMax`, 세컨드볼 슛 `rebShot/rebXg`, 스위퍼 `sweepProg/sweepK/sweepMax/sweepHold`, 칩슛 `chipXg`, 원투 `giveGo/returnK/giveGoMax`, 극장골 `gkMin/gkMax`, 시간 끌기 `wasteMin/wasteMax/wasteHold`.

### ④ 검증 (`scripts/v49_check.py`) — **42/42 PASS**

| 모드 | 확인값 |
| --- | --- |
| `sim` | 62v62 **60경기** 합계 **2.10**(1.8~2.3) · 0:0 **7%** · 박스 9.3% · 공중 크로스 1.65 · 4종 모두 발동 · 70v60 승률 83% |
| `parry` | 근거리 선방 → `🧤 쳐냅니다!` → 세컨드볼 쇄도 해소(공격 확보/수비 클리어) · 스크린샷 |
| `sweep` | 1:1 → `🧤 튀어나온다!` → 키퍼-공격수 경합(`sweepDuel`) · 스크린샷 |
| `onetwo` | 원투 시작(점선 궤적) → 리턴 완성 → `🔁 원투 패스!` · 스크린샷 |
| `corner` | 공 (0.6,0.6) · 세트피스 중 박스 10명+ · **킥 순간 박스 15명(공격 6·수비 9)** · 낙하 (42~61, 9~11) · 스크린샷 2장 |
| `gkup` / `waste` | 89분 1점 차 코너 → 키퍼 박스 가담(배너·말풍선) · 88분 리드 팀 볼 키핑 |
| `match` | fps **60.6** · 하프타임 46분 · **90분 완주**(clock 90) · 토큰 22/22 · 가로 넘침 0 |
| `ui`/`oldsave`/`rotate` | 홈·마이팀·클럽 넘침 0 · 세이브 재로드 오류 0 · 390×844 회전 안내 |
| 회귀 | `v42_check` **64/64** · `v45_check` **23/23** · `v46_check` **60/60** · `v47_check` **61/61** · `v48_check` **33/33** · pageerror 0 · 콘솔 0 · 4xx 0 |

## 2-19. v50 — 공 움직임(물리 · 드리블 · 쿠션트래핑 · 스핀) 대수술 (`?v=50&b=52`)

### ① 자석 트래핑 · 순간이동(텔레포트) 제거 — `updateBall()` · `giveBall()` · `settleBall()` · `updateTargets()`
- **원인 제거**: `updateBall(dt)`의 `Math.hypot(ball.x - c.x, ball.y - c.y) > 3.2` → `ball.x = txb` **한 프레임 스냅 삭제**. 이제 ① 지수 감쇠 추적 ② **프레임당 이동 상한 1.55** ③ **6.5 초과 이탈만 0.22 완만 복귀**.
- **쿠션 트래핑**: `giveBall(p)`가 `p.trapT0 = clamp(0.16 × (1 + max(0, 받은거리−2.5) × 0.16), 0.16, 0.42)` · `ball.trapX0/trapY0`를 남기고 `updateBall` 캐리어 분기가 **받은 지점 → 발 앞 목표**로 ease-out(`te = 1−(1−u)²`) 합류(이동 상한 동일). 실측 **130회/경기**.
- **리시버 마중**: `updateTargets`의 `p === ball.receiver` 분기가 `ball.aim + 볼속도×0.05`를 목표로 잡고 `p.meetT = 0.30` → `movePlayer`가 속도 **×`V50.meetK`(1.16)**. 실측 119회/경기.
- **settleBall**: `bd < 9` → **`bd < 2.8`**(world)만 즉시 캐치. 그 밖은 `kind='idle'` + **잔디 마찰 ×`V50.looseDamp`(0.62)** 로 굴러가는 루즈볼. 실측 굴림 17회 · 회수 39회/경기.
- **루즈볼 회수**: v49의 `play.looseT > 1.1`이면 거리 무관 최근접 선수에게 넘기던 자석 삭제. **화면 거리 `pxDist < 토큰 지름 ×1.40`** 안에 든 선수가 잡는다. 추격 담당은 `nearestFieldToBall()`(GK 제외 — GK가 최근접이면 아무도 안 뛰어가 공이 굳는 버그 방지), 공을 잃은 팀은 끝까지 · 공격 팀은 `V50.atkChaseR`(10) 이내일 때만.

### ② 땅볼 패스 · 슈팅 궤적 곡선 + 공 회전 렌더
- `prog`: **pass `u(1.42−0.42u)`**(끝 속도 0.58) · **shot `u(1.22−0.22u)`**(끝 속도 0.78) · contest(로빙) 선형. `dprog`도 `1.42−0.84u` / `1.22−0.44u`로 `ball.vx/vy`에 반영.
- **`ball.rot`**: `advanceBallSpin(dt)`가 `(vx×0.72 + vy×0.30) × dt × V50.spinK(1.4) + bend×dt×0.5`를 누적(±0.55rad/프레임 클램프). `drawMatchBall`은 좌표 유도 `spin` 대신 `ball.rot`으로 오각형·이음새를 그린다.

### ③ 드리블 리듬 · 공중 그림자 원근감
- 캐리어 진행 방향 기준 공이 뒤(`backDot < −0.15`)면 **수직 방향 0.85 비켜** 목표를 잡아 몸을 뚫지 않고 발 옆으로 돌아온다.
- 그림자 `shK = clamp(1 − zpx×0.0095, 0.42, 1)` · `α = clamp(0.44 − zpx×0.0028, 0.09, 0.44)` · 공 반지름 `1 + min(0.42, zpx×0.0065)`.

### ④ 계측 · 검증 · 밸런스
- **`blankV50()` / `v50t` / `M.v50()`**: `jump`(인플레이 프레임당 이동 > 3.5) · `jumpScripted`(kickBall·secondBall·v49LiveRebound·foul·freeKick·doPenalty·awardOffside 재배치) · `maxD/maxAt` · `trap/trapMaxD` · `meetPass` · `looseRoll/loosePick` · `spinT/spinMax`.
- `v50Watch(px, py)`를 `step()`의 `updateBall` 직후 호출, `v50ScriptedMove(w)`가 `ball.v50skip = simFrame`으로 스크립트 재배치를 표시.
- **`scripts/v50_sim.py`**(62v62 / 70v60 밸런스) · **`scripts/v50_check.py`** `[출력폴더] [all|sim|phys|ball|air|match|ui|oldsave|rotate|live]`.
- **실측(100경기 62v62)**: **2.10골**(1.10:1.00) · **0:0 13%** · 슈팅 5.9:5.8 · 승/무/패 36/33/31% · **텔레포트 0건**. 70v60(18경기) 승률 67~78% · xG 1.8:0.45.
- **`V50` 튜닝표**: `finK 0.56` · `intK 1.12` · `meetK 1.16` · `reachK 1.40` · `atkChaseR 10` · `looseDamp 0.62` · `spinK 1.40` · `penK 0.0095` · `holdK 0`. 자석이 없어져 **슛 기회가 30%+ 늘어** `finK`로 득점대를 맞췄다(더 많은 골 0.62~0.66 / 적게 0.50~0.52).
- **라이브 검증(`?v=50&b=52`, `v50_check live`)** — **41/41 PASS**: 62v62 40경기 **1.98골 · 0:0 18%** · **텔레포트 0** · 70v60 18경기 2.61골 · 승률 72% · 90분 완주(clock 90 · **fps 60.3** · 토큰 22) · 가로 넘침 0 · **md5 6/6 일치**(index·match·game·data·style·sw) · sw 캐시 **`dot-soccer-v50-20261130`** · pageerror 0 · 콘솔 0 · 4xx 0.
- **회귀**: `v49_check` **42/42** · `v48_check` 33/33 · `v47_check` 61/61 · `v46_check` 60/60 · `v45_check` 23/23 · `v42_check` 63/64(타워 1건은 확률 패배 → 재실행 10/10). `v44_check`는 버전 문자열 검사 2건만 불일치.


## 2-20. v51 — 1군 포지션 변경(5,000원) · 전술 팁 점수 차 문구 · 시설 건설 확인 (`?v=51&b=53`)

### ① 1군 포지션 변경(5,000원) — `js/game.js` `posChangeHTML()` · `doPosChange()` · `js/data.js` `DS.roleForPos`
- **자리**: 1군 선수(`inSquad`) 상세 모달의 `aptMap(p)` 바로 아래 `POSITION` 밴드 + `.pc-box`. 이적시장 비교 카드·유소년 카드에는 나오지 않는다.
- **칩 13종**: `DS.POS_ORDER` 그대로(GK·CB·LB·RB·LWB·RWB·DM·CM·AM·LWF·RWF·CF·ST). 현재 포지션 칩은 점선 + `현재` 배지, 고른 칩은 라임 그라데이션. 칩을 누르면 **모달 전체를 다시 그리지 않고** `paintPosPick()`이 이 섹션만 갱신한다(스크롤 위치 유지).
- **안내 문구**: `현재 → 목표 (이름)` · 새 포지션 적성 **9** · 기존 포지션 적성 **7 이상 유지** · **예상 OVR `지금 → 바꾼 뒤` (±n)** · "포지션 가중치 차이로 OVR·세부 능력치가 소폭 바뀔 수 있습니다". 예상 OVR은 `rawRating`이 `POS` 가중치만 쓰는 점을 이용해 **얕은 복사 + `ratingOf`** 로 계산한다(`posPreviewOvr`).
- **차감·적용(`doPosChange`)**: `S.money >= 5000` 확인 → −5,000 → `p.apt[old] = clamp(max(apt[old]||7,7),1,9)` → `p.pos = newPos` → `p.apt[newPos] = 9` → `p.role = DS.roleForPos(p, newPos)` → `p.playType = DS.playTypeFor(p)` → `p.stats = DS.statSheet(p)` → `p.posLog.unshift({s, r, from, to})`(최근 3건) → `save()` → `playerModal(p)`(스크롤 위치 복원) → `renderAll()` → 토스트 `선수명 포지션 변경: CB → ST (-5,000원)`.
- **롤 재할당 규칙(`DS.roleForPos`)**: 지금 롤이 새 포지션에서도 쓸 수 있으면 유지, 아니면 기존 `DS.pickRoleFor`(등급·나이) 규칙으로 새 포지션 롤 선택. **롤이 없던 선수(Lv.3 미만)는 롤 없이 둔다**(진화 흐름 보존). 예: `poacher`(ST) → GK 는 `sweeper`(스위퍼 키퍼).
- **GK ↔ 필드 제한 없음**: GK→ST, ST→GK 모두 같은 경로(`apt[GK]=9`, `apt[ST]=7`)로 처리.
- **자금 부족**: 버튼이 `금화 부족 · 5,000원 필요`로 잠기고, 강제 호출(`DS.game.posChange`)도 자금·포지션 불변 + 토스트로 막는다.
- **성장 이력**: `growthHTML`에 `포지션 변경  S1 1R CB → ST` 한 줄(2건 이상이면 `최근 n건`).
- **세이브 재로드 버그 수정**: 로드 시 `DS.enforceFootOrder(p.apt, p.foot, p.pos)` — **현재 포지션이 좌우 쌍(LB/RB·LWB/RWB·LWF/RWF)에 있으면 그 쌍은 주발 규칙으로 내리지 않는다.** v51 초기 구현에서 오른발 RB를 LWF(9)로 바꾼 뒤 새로고침하면 주발 규칙이 `apt.LWF`를 2로 되돌려 5,000원이 날아갔다 — `keep` 인자로 막았다(새 선수 생성 `makeAptitude`는 그대로).
- **QA 훅**: `DS.game.posChange(id, pos)` · `DS.game.posChangeCost()` · `DS.game.posLog(id)`.
- **CSS(`.pc-box/.pc-chips/.pc-chip/.pc-note/.pc-go`)**: 844×390은 5열(5·5·3줄), 390×844는 4열(4·4·4·1줄)로 접힘. 칩 최소 높이 42px(좁은 화면 40px, 낮은 가로 38px), 확인 버튼 36px. 가로 넘침 0(390 세로 모달 본문에 원래 있던 `pd-hero`/`aw-box` 10px 넘침은 그대로 — 회전 전용 화면이며 **v51 섹션은 넘침을 늘리지 않는다**).

### ② 전술 팁이 실제 점수 차를 말한다 — `js/match.js` `v47Pick()` · `v47LateBody()`
- **버그**: `v47Pick()`이 `diff < 0` 이면 점수 차와 무관하게 `tag: '한 점 뒤지는 중'`을 돌려주고, 후반 동일 상황 문구도 `'아직 한 점 차 — …'`로 고정이었다(0:3 인데 "한 점 차").
- **수정**: `diff === -1` → `한 점 뒤지는 중`, `diff <= -2` → `N점 뒤지는 중`(`N = |diff|`). 후반 문구는 `v47LateBody(tag)`가 정규식으로 N을 읽어 **`아직 N점 차 — 지금부터 조커·세트피스로 추격할 시간입니다. 70분 전에 한 번 더 밀어붙이세요`** 로 만든다(1점 차는 기존 문구 유지, 팽팽/리드 문구는 그대로).
- `V47_LATE_SAME` 에서 뒤지는 상황 키를 빼고 `v47LateBody`로 일원화 — 태그가 몇 점 차든 후반 문구가 따라간다.

### ③ 시설 건설/증축 확인 모달 — `js/game.js` `facilityConfirm()` · `facilitygo`
- **문제**: 클럽하우스 시설 카드의 `건설 1,400` / `강화 2,170` 버튼이 **확인 없이 즉시 차감**했다.
- **수정**: `data-act="facility"` → `facilityConfirm(key)` (기존 `setSheet` 모달 패턴).
  - 제목 `시설 건설 확인 · 미니 연습장` / `시설 증축 확인 · …`
  - 본문: 시설 이름 + `Lv.0 → Lv.1` 칩 · **건설 효과**(`훈련 효과 +8%`, `{v}` 치환) · **효과 변화**(`없음 → +8%`, `이번 단계 +8%`) · **소요 자금**(`1,400원`, `보유 30,000`).
  - 버튼 `건설 확인 · 1,400원`(`data-act="facilitygo"`) + `취소`. 자금 부족이면 확인 버튼 잠금.
- **실행**: `facilitygo` → `closeModal()` → `doFacility(key)`(기존 차감·레벨업·로그·토스트 그대로). 만렙·명성 게이트 메시지는 확인 모달을 열기 전에 토스트로 먼저 안내한다.

### ④ 검증 — `scripts/v51_check.py`
- **`python3 scripts/v51_check.py [출력폴더] [all|tip|facility|pay|gk|poor|layout|regress|live]`** (URL 환경변수로 라이브 모드)
  - `tip` **8/8**: 0:3 → `3점 뒤지는 중`(+문구에 "한 점" 없음) · 0:3 후반 → `아직 3점 차 …` · 0:1 `한 점 뒤지는 중` · 0:2 `2점 뒤지는 중` · 4:1 `리드 지키는 중` · 1:1 `팽팽한 승부`
  - `facility` **9/9**: 버튼 클릭 → **확인 모달 먼저** · 확인 전 자금 불변(30,000 그대로) · 모달에 시설 이름·목표 레벨·소요 자금·효과 · 취소 시 차감 없음 · 확인 후 **Lv.0→1 · 30,000→28,600** · `건설 완료` 토스트
  - `pay` **19/19**: 7,200→2,200 · CB→ST · `apt.ST=9` · `apt.CB` 4→7 · 플레이 타입/세부 능력치 재계산 · `posLog` · 토스트 `(-5,000원)` · 모달 즉시 갱신
  - `gk` **6/6**: GK→ST, 필드→GK, `poacher` → GK 시 **`sweeper`** 로 롤 교체
  - `poor` **5/5**: 보유 1,200 → 버튼 잠금 · 강제 호출도 자금·포지션 불변
  - `layout` **11/11**: 844×390 5·5·3줄 · 390×844 4·4·4·1줄 · 버튼 36px · 가로 넘침 0 · 회전 안내
  - `regress` **11/11**: 세이브 재로드 후 포지션·적성(9)·이력·자금 유지 · 홈/마이팀/클럽/상점 넘침 0 · **90분 완주(clock 90, 1:0)** · 콘솔 0 · pageerror 0 · 4xx 0
- **스크린샷 `preview/v51/`**: `v51-modal-844x390` · `v51-modal-pick-844x390` · `v51-pick-ST-844x390` · `v51-after-844x390` · `v51-poor-844x390` · `v51-gk-field-to-gk-844x390` · `v51-modal-390x844` · `v51-modal-pick-390x844` · `v51-rotate-390x844` · `v51-facility-confirm-844x390` · `v51-club-after-844x390` · `v51-match-report-844x390` · `v51-home-844x390`
- **라이브 검증(`?v=51&b=53`, `v51_check live`)** — **md5 8/8 일치**(index·data·pvp·match·bgm·game·style·sw — pvp.js 1회는 GitHub Pages 일시 503, 재조회 일치) · sw 캐시 **`dot-soccer-v51-20261130`** · 라이브 실동작(포지션 변경 5,000원 차감 · 적성 9/7 · 모달 즉시 갱신 · 토스트) · **라이브 tip 8/8** · **라이브 facility 9/9** · 콘솔 0 · pageerror 0 · 4xx 0. 라이브 스크린샷 `v51-live-modal-844x390` · `v51-live-after-844x390` · `v51-live-facility-confirm-844x390` · `v51-live-club-after-844x390`
- **기존 회귀**: `v50_check` `ui` 3/3 · `oldsave` 1/1 이상 없음(포지션 변경·주발 규칙 수정 후 재실행).

## 2-32. v63 — 사선(아이소메트릭) 경기장 · 공 추적 카메라 · 미니맵 (`?v=63&b=65`, 2026-12-02)

### ① 왜 — 유저 지시
> **"경기장을 사선(아이소메트릭)으로 보고 싶다 · 공을 따라가면서 미니맵도 · 익숙한 뷰로도 바꿀 수 있게"**

축은 **표현**이다. 패스·슛·AI·전술·완급(v62)·헤더 경합(v62) 같은 판정·밸런스는 한 줄도 건드리지 않았고,
`match.js` 의 **그리기 계층**만 사선 투영으로 갈아 끼웠다. 그래서 63 경기 밸런스 밴드는 v62와 같다.

### ② 렌더 계층만 교체 — `scr()` 한 곳
- **`ISO` 상수**: `ang = 45°`, `tilt = 0.80`(세로 눌림 — v63 0.56 → **v63b 0.80**), `fit = 0.96`(전체뷰에서 피치가 화면 세로를 쓰는 비율 — v63 0.94 → 0.96),
  `k`(월드 1단위 → 화면 px), `cx/cy`(피치 중심), `zpx`(높이 1단위 → px), `extW/extH`(사선 피치 화면 바운딩).
- **`isoCalc()`** — `resize()` 마다 `k = min(W/extW, H*fit/extH)` 로 다시 계산한다. 줌·미니맵 배율은 모두 이 `k` 에서 파생된다.
- **`isoScreen(wx, wy)`**:
  ```
  dx = wx - 50, dy = wy - 60
  화면 x = cx + (-dy·cos45 + dx·sin45) · k
  화면 y = cy + ( dy·sin45 + dx·cos45) · k · tilt
  s(원근 크기) = 1 + (dy/120)·0.16      /* 가까운 쪽(+y)이 8% 크다 */
  ```
  → y=0(상대 골문)이 화면 위쪽, y=120(우리 골문)이 아래쪽. 홈은 **위(오른쪽 대각)로 공격**한다.
- **`scr()`** 가 `ISO.on` 이면 `isoScreen()` 으로 분기한다. 토큰·이름표·말풍선·스태미나·오라·발밑 그림자·
  공(v61 고도·착지 링)·스파크·파티클·패스/슛 궤적·오프사이드 라인·세트피스 대형·전술 오버레이가
  **자동으로 같은 사선 좌표계**를 쓴다(개별 함수를 고칠 필요가 없다).
- **`depthPx(z)`** = `z · ISO.zpx` (공중볼·헤더 임팩트의 높이를 화면 px 로).
- **`isoUnproject(sx, sy)`** — 미니맵에 카메라 사각형을 그릴 때만 쓴다.

### ③ 사선 스타디움 — `buildPitchLayer()` → `drawIsoStadium(g)`
정적 레이어(오프스크린 캔버스)라 **resize·시점 전환 때 한 번만** 그린다. 매 프레임 비용은 없다.
- **관중석 5겹**(바깥 64 → 안 23 월드) + **좌석 점**(지터를 준 작은 사각 — 규칙적 모어레 제거) + **계단 띠**
- **펜스 기둥**(24개/26개) · **러닝 트랙**(바깥 17, 레인 4줄) · **LED 광고판 띠**(잔디와 트랙 사이, 밝은 띠 + 어두운 세그먼트 9~11개)
- **잔디**: 12단 줄무늬(`#2f7d47`/`#36884f`) + 조명 그라데이션 + 비네트
- **라인**: 터치라인·골라인·하프라인·센터 서클(`circX 13.46 / circY 10.46` = 9.15m)·센터 스팟·
  페널티 박스(`boxD 18.9`, x 20.35~79.65)·골 에어리어(`sixD 6.3`)·페널티 스팟(`12.57`)·페널티 아크(박스 밖 구간만)·코너 아크(1m)
- **`isoGoal(g, top)`**: 골 폭 10.76(7.32m) · 높이 = 폭×0.40(실제 0.33보다 조금 높게 — 사선에서 또렷하게) ·
  뒤로 2.9 물린 백프레임 · 그물(뒤판 세로 5/가로 2 + 지붕 4 + 옆판 2 × 2장) · 잔디 그림자 · 흰 포스트/크로스바
- **`isoFlag()`**: 코너 플래그 4개(기둥 + 깃발)
- **빈 공간 없음**: 카메라를 네 귀퉁이(tl/tr/bl/br)×배율 1.0/1.42/1.56 로 몰아도 배경 픽셀 **0개**(계측 — v63b에서 자홍 센티넬 계측으로 교체, 2-32b ④).

### ④ 카메라 — `camClampToView()`
- 사선 뷰는 **화면 사각형 안**(`cam.x∈[hw, W-hw]`, `cam.y∈[hh, H-hh]`)으로만 잠근다. 관중석이 네 귀퉁이를 채우므로
  어디로 몰아도 빈 가장자리가 안 드러난다. (v52의 '잔디 밴드' 클램프는 기본 뷰 전용으로 남긴다.)
- 추적·줌은 기존 그대로: Lerp(≈0.10/프레임) · 찬스 1.50 · 슛 1.51 · PK 1.52 · 골 1.56 · 전체뷰 1.0.
- 레이어 순서: 사선 뷰는 **화면 깊이**(`a.x·cos45 + a.y·sin45`) 오름차순으로 그려 먼 선수가 먼저 가려진다.

### ⑤ 미니맵 — `drawIsoMinimap()` (draw() 끝, 화면 고정)
- 크기 `clamp(W·0.172, 96, 140)` × 0.60, 우측 하단 8px 여백 — 터치라인·HUD 버튼과 겹치지 않는다(844×390에서 105×63).
- 반투명 판(`rgba(5,20,16,.68)` + 라임 테두리) + 사선 피치 아웃라인 + 하프라인 + 센터 서클
- **양 팀 22점**(우리 `#4ea6ff` / 상대 `#ff5b5b`, 볼 캐리어는 흰 링) + **공**(흰 점)
- **지금 카메라가 보는 사각형**을 라임 사각형으로(월드로 역투영) — 확대 위치가 한눈에 보인다
- `v63t.mm/frames` 로 '실제로 몇 프레임 그렸는지' 계측(기본 뷰에서는 증가하지 않는다).

### ⑥ 시점 전환 — `M.setIso()` / `M.toggleIso()` / `M.isoState()`
| 항목 | 값 |
| --- | --- |
| 버튼 | `index`/`game.js` 의 `#m-iso` — 상단 HUD **컷인 토글 바로 옆**, `📐 사선` / `▭ 기본` (58×30) |
| 동작 | `M.setIso()` → `ISO.on` 교체 → `isoCalc()` → `buildPitchLayer()` → `resetCamera()` (즉시 전환) |
| 저장 | `localStorage['ds63.view'] = 'iso' \| 'flat'`, **기본값 = 사선** |
| 로드 | `isoLoadPref()` 를 **모듈 로드 시점**과 `M.start()` 양쪽에서 호출 — 첫 HUD 렌더부터 라벨이 맞다 |
| 콜백 | `cfg.onIso(M.isoState())` |

### ⑦ 사선에서 방향이 어긋나던 것들 (정합 수정)
- **`drawRunArrows`** — '화면 x = 공격축' 전제로 `sx = dir>0 ? -1 : 1` 하던 것을, 월드 전진 방향(`p.y + dir*6`)을
  투영한 **각도**로 회전(`ctx.rotate`)해 그린다. 기본 뷰에서는 결과가 이전과 같다.
- **`drawNetRipple`** — 골라인 각도(`atan2(cos45·tilt, sin45) ≈ 29°`)로 회전.
- **`drawPressZone`** — 압박 반경을 `w2px()`(투영된 지면 배율) 기준으로. 기본 뷰는 기존 계수 유지.

### ⑧ 검증 — `scripts/v63_check.py` (로컬 **45/45 PASS**)
- `ver` 6/6 : 제목·`?v=63&b=65` 10곳·v62 잔재 0·sw 캐시/프리캐시·manifest·DOM 로드 자원
- `iso` 9/9 (v63 당시 — v63b 계측은 2-32b절) : 기본이 사선(45°·tilt 0.56) · 전체뷰 피치 네 귀퉁이가 화면 안(가로 537/616 · 세로 301/320 · 대각비 1.79) ·
  22명 전원 화면 안 · 미니맵 우측 하단 · **코너 4방향 배경 누출 0px** · 잔디/트랙 픽셀 존재
- `cam` 4/4 : 샘플 10개 중 10개가 공을 화면 중심 210px 이내(실측 3.5~48px) · 카메라 실제 이동 · 화면 사각형 클램프 · 줌 1.42~1.50
- `toggle` 7/7 : HUD 버튼(58×30, 상단 바) · 클릭 즉시 전환 · `localStorage` · 기본 뷰에서 미니맵 미표시 · 22명 유지 · **새로고침 유지**
- `render` 7/7 : 토큰 22명 · 공 화면 안 · **파랑/빨강 토큰 픽셀 9330/11151** · 미니맵 매 프레임(273/273) · 미니맵 판 평균 휘도 109(어두운 반투명) · 헤더 솟구침 발동
- `match` 4/4 : 실제 루프 24초(×3) 시계 36.7분 · 사선 유지 + 미니맵 1509프레임 · 오류 0
- `layout` 5/5 (+공통 3) : 844×390 넘침 0 · 상단 툴바 445px 한 줄 · 390×844 회전 안내 · 1920×1080 렌더(캔버스 1008×567)
- **스크린샷 `preview/v63/`**: `v63-iso-kickoff-844x390` · `v63-iso-full-844x390` · `v63-iso-box-844x390` ·
  `v63-iso-corner-tl-844x390` · `v63-iso-corner-br-844x390` · `v63-iso-camera-844x390` · `v63-iso-header-844x390` ·
  `v63-iso-goal-cutin-844x390` · `v63-iso-live-844x390` · `v63-flat-view-844x390` · `v63-rotate-390x844` · `v63-iso-1920x1080`
  · 라이브 `v63-live-play-844x390` · `v63-live-flat-844x390` · `v63-live-iso-full-844x390`
- **라이브 실측(`?v=63&b=65`)**: `v63_check live` **10/10 PASS** · **md5 9/9 일치**(index·data·pvp·match·bgm·game·style·sw·manifest)
  · 라이브 기본값이 사선 뷰 · 라이브 시점 전환(사선→기본→사선) 동작 · 라이브 미니맵 313프레임 · 콘솔 0 · pageerror 0 · 4xx 0
  (첫 시도에서 `assets/tactics/manifest.json` 503 은 GitHub Pages CDN 일시 오류 — 재시도에서 0)

### ⑨ 주의 (v63)
- **스타디움은 정적 캔버스다** — 그림·색·오프셋을 바꾸면 `buildPitchLayer()` 를 다시 불러야 화면에 반영된다(리사이즈·시점 전환 때 자동).
- **`ISO.fit`(0.96) · `ISO.tilt`(0.80, v63b)** 을 바꾸면 `ISO.k` 가 따라 바뀌어 카메라 클램프·미니맵 배율·토큰 크기가 함께 움직인다. 한 곳(`isoCalc`)에서만 계산한다.
- **'화면 x = 공격축'을 전제한 코드**를 새로 넣으면 사선 뷰에서 방향이 틀어진다. 월드 좌표 두 점을 `scr()` 로 투영해 각도를 얻는 방식(⑦ 참고)을 쓴다.
- `scr()` 분기 하나로 토큰·이펙트가 따라오므로, 새 이펙트도 **월드 좌표로 그리면** 두 뷰에서 모두 맞는다.
- **`index.html` 의 `<meta name="viewport" ...>` 를 지우지 말 것** (2-31b절 · 폰에서 980px 로 축소된다).

## 2-42. v73 — 포켓리그 톡-롤 드리블 · 예리한 크로스/패스 궤적 (`?v=73&b=76`, 2026-12-02)

### ① 왜 — 유저 지시
> **"진짜 포켓리그 스토리식 '톡 차고 → 굴러가고 → 따라가서 다시 톡' 물리"** (v73 지시서)
> **"난 그것보다 크로스 패스를 말하는거야."** (같은 날 추가 지시)

v72는 공 크기와 발 앞 거리만 줄였을 뿐 **이동 공식은 스프링**이었다:

```js
// v72 — updateBall(dt) 캐리어 블록
var exD = txb - ball.x, eyD = tyb - ball.y;
var wantVX = pvx * 0.98 + exD * 6.4;          // ← 선수 앞 고정 좌표로 매 프레임 당김
ball.vx += (wantVX - ball.vx) * (1 - Math.exp(-10 * dt));
```

목표가 선수 몸에 붙어 있으므로 공은 **선수와 같은 속도로 미끄러진다**. 실측으로도 v72의 공-선수 거리는
**2.59~2.63유닛 고정(SD 0.01)** — 파형이 아예 없다. 포켓리그의 손맛은 **거리 자체가 오르내리는 리듬**에서 온다.

### ② 무엇을 바꿨나 (`js/match.js`)

| 위치 | v72 | **v73** |
| --- | --- | --- |
| 이동 중 드리블 | 스프링(`exD*6.4`, 속도 lerp 10/s) | **이산 터치 + 자유 굴림** (아래 상수) |
| `V73.tapLead/tapAdd` | — | **1.45 · 4.2** → 톡 속도 = `선수속도×1.45+4.2` |
| `ball.tapT` | — | 다음 터치 쿨다운 **0.28~0.36초** |
| `ball.tapSide` | — | 왼발/오른발 교대(좌우 미세 흔들림 ±0.35) |
| 톡 수직 바운스 | `ball.z = bob` (고정) | **`vz = 2.6~3.4`** · 중력 26 · 지면 반발 0.32 |
| 터치 사이 감속 | 스프링이 매 프레임 보정 | **잔디 `exp(-3.6dt)`** · 공중 `exp(-2.0dt)` |
| 정지 상태 | 목표 1.8·옆 0.95로 보간 | 마찰 감속 후 **발 앞 1.6·옆 0.85**로 정착 |
| 이탈 방지 | 9.5유닛 넘으면 위치 30% 이동 | **3.8유닛 넘으면 속도만 보태 회수**(위치 이동 0) |
| 따라잡기 | 없음(자석이 대신함) | `movePlayer` — 1.5유닛 밖이면 진행 방향을 공 쪽으로(3.7유닛이면 완전), 이동 상한 `max(목표거리, 공거리)` |
| 크로스/로프트 탄도 | `vz = g·dur·(0.48~0.70)` (체공 0.96~1.40×dur) | **체공 시간배율** `airK`(크로스 1.40 · 스루 1.22 · 전환 1.45~1.55 · 세트피스 1.45) + **로프트 전용 중력 62** |
| 패스 속도 | `clamp(dist×2.15, 30, 66)` | **`clamp(dist×2.35, 34, 74)`** |
| 땅볼 속도 곡선 | `prog = u(1.42−0.42u)` (도착 0.58배) | **`u(1.34−0.34u)`** (도착 0.66배) |

핵심 3줄:

```js
// 톡 — 선수 진행 방향으로 선수보다 빠르게, 좌우발 교대 미세 흔들림
var sp = pspeed * V73.tapLead + V73.tapAdd;           // 18.2 × 1.45 + 4.2 ≈ 30.6 유닛/s
ball.vx = dirX * sp + perpX * (side * .35 * 2.6);
ball.vz = 2.6 + Math.random() * 0.8;                  // 잔디 위 미세 바운스
ball.tapT = 0.28 + Math.random() * 0.08;
// 터치 사이 — 아무도 당기지 않는다
ball.vx *= Math.exp(-(ball.z > 0.02 ? V73.airK : V73.grassK) * dt);
// 로프트 — '최고점'이 아니라 '체공 시간'으로 탄도를 정한다(포물선이 목표에서 내려오게)
ball.vz = V73.passG * (ball.dur * airK) / 2;          // passG 62
```

### ③ 실측 — 톡-롤 파형 (1/60초 프레임 → 0.12초 재샘플)

| 구분 | 결과 |
| --- | --- |
| 드릴(자기 진영 112 → 전방, 2.6초) | `2.25 2.49 2.60 2.24 1.43 2.52 3.03 2.95 2.35 2.31 3.10 4.03 4.77 4.35 3.95 3.85 3.87 3.83 3.74 3.65 3.60 …` |
| 드릴 통계 | **최소 1.43 · 마루 중앙 3.00 · 골 중앙 1.79** · 터치 간격 **0.35~0.55초** · 거리 SD **0.66** |
| 실경기(9개 캐리 구간) | **1.75 ↔ 4.25** · 톡 17회/14초 · SD 0.65 |
| v72 대조(같은 하네스) | **2.59~2.63 고정 · SD 0.01** — '고정값'이었음을 수치로 확인 |

> 지시서의 `1.2 ↔ 3.3`과 미세하게 다른 이유: 실측 선수 속도가 **18.2유닛/s**(지시서 가정보다 훨씬 빠르다)라
> 톡 속도가 30.6유닛/s가 되고, 스프린트 상황(실경기)에서는 마루가 4.2까지 올라간다. **3.8유닛 초과 시 이탈 방지가
> 속도로 회수**하므로 화면에 떠 있는 시간은 0.2초 미만이다.

### ④ 실측 — 크로스·로프트·땅볼 궤적

| 항목 | v72 | **v73** |
| --- | --- | --- |
| 로프트 최고점 | 중앙 8.58 · **최대 24.04유닛**(화면 73px) | **중앙 4.95 · 최대 8.56**(13~26px) |
| 패스 도착 시 높이 | **최대 20.20유닛**(공중에서 '받힘') | **중앙 4.73** |
| 최고점 위치 | 비행 초반 | **비행의 78% 지점** → 박스로 **내려오면서** 들어간다 |
| 땅볼 도착 속도 | 평균의 0.58배 | **0.66배** (9.1유닛 패스 0.27초) |
| 밸런스(90분 ×12, 같은 하네스 A/B) | 1.42골 · 슛 8.8 · xG 1.65 | **1.50골 · 슛 7.8 · xG 1.57** |

### ⑤ 검증

| 항목 | 결과 |
| --- | --- |
| 로컬 844×390 | 콘솔 error **0** · pageerror **0** · HTTP 4xx **0** · `v73_check` 전 항목 PASS |
| 공 화면 지름 | **8.7px**(baseR 1.6 × zoom 2.725) — v72 유지 |
| 드리블 오프셋(표본 18) | 중앙 **2.81월드 / 6.5px** · p90 4.31 / 9.6px |
| 캐시 버스터 | `?v=73&b=76` (index.html · manifest · sw.js · CACHE `dot-soccer-v73-20261202`) |
| 스크린샷 | `preview/v73/v73_tap_strip.png`(톡 직후 0.10초×4) · `v73_crossclose_0.png` · `v73_final_DRILL.json` · `v73_final_MATCH.json` · `v73_flights.json` |
| 계측 훅 | `M.qaV73()` · `M.qaV73Reset()` · `M.qaV73Trace()` — 거리·톡·높이·톡 이벤트(프레임 단위) |

---

## 2-41. v72 — 포켓리그 공·발끝 드리블 · 전술 화살표/말풍선 시야 · 경기 BGM 복구 (`?v=72&b=75`, 2026-12-02)

### ① 왜 — 유저 지시 (《포켓리그 스토리》 5번째 프레임 + 단단 QA 3건 + "경기 bgm도")
> **"포켓리그처럼 공이 날렵하고 발끝에 톡톡 붙어 다니게"** (`tmp/video_frames/frame_05.jpg`)
> **"보라색 전술 화살표·말풍선이 선수 얼굴을 덮는다"** (단단 QA)
> **"경기 bgm도"** — 킥오프 때 실제로 경기 BGM이 신나게 흘러나오는지 확인

### ② 공 크기 — −28% (`ballBaseR()`)
| | v71 | **v72** |
| --- | --- | --- |
| 식 | `max(2.15, W/108 × 0.36)` | **`max(1.6, W/108 × 0.26)`** |
| 반지름(월드) | 2.15 | **1.60** |
| 화면 지름(중계 줌 2.8) | **12.1px** (선수 원 18.8px의 64%) | **8.6px** (선수 원의 46%) |
| 작은 공 무늬 | 가운데 오각형 0.38 · 농도 0.90 (검은 점처럼 보임) | **0.26 · 0.80** — 흰 공으로 읽힌다 |
- 높이 그림자(`ballAirLook`)·공 위치 표식·슛 잔광은 모두 `r` 비례이므로 자동으로 같이 작아진다(공중 최대 +52% 그대로).

### ③ 발끝 드리블 — 오프셋 절반 이하 (`updateBall`)
| 항목 | v71 | **v72** |
| --- | --- | --- |
| 발 앞(이동) | `5.0 + min(1.35, gaitV×0.085)` (화면 12~17px) | **`2.5 + min(0.65, gaitV×0.045)`** (화면 6.5~8.8px) |
| 발 앞(정지) | 3.6 | **1.8** |
| 발 옆 오프셋(정지) | 1.5 | **0.95** |
| 방향 전환 우회 | 0.85 | **0.55** |
| 목표 당김 | 위치 오차 ×5.6 | **×6.4** |
| 속도 상한 | `\|v\|×1.25 + 2.0` | **`\|v\|×1.15 + 1.4`** |
- 실측(로컬 844×390 · 같은 캐리가 이어지는 표본 **63개**): 월드 오프셋 **중앙 2.87 · p90 4.63 · 최대 5.13**(화면 **7.1px · p90 10.6px · 최대 11.9px**) — v71은 중앙 **5.50 · p90 6.75**였으니 **−48%**. 선수 원 반지름이 화면 9.4px라 공 중심이 원 가장자리에 닿는다 = 발끝에 붙어 몰고 간다.
- 공이 몸에 파묻히지 않는 이유: 공은 지면 바로 위(그림자 위)에 그려지고 토큰은 그 지면점에서 `r×0.96` 위에 떠 있다. 화면 오프셋 7.1px vs 토큰 반지름 9.4px라 **공 중심이 원 가장자리 안쪽에 살짝 걸치는 정도** — 발끝에 붙어 보이면서도 얼굴·이름표는 가리지 않는다(라이브 `v72-live-dribble-closeup.png`).

### ④ 전술 화살표 — 얼굴을 덮지 않게 (`ovRuns`)
| 항목 | v71 | **v72** |
| --- | --- | --- |
| 불투명도 | `0.88 × a` | **`0.46 × a`** |
| 선 두께 | 1.7 (월드) = 화면 **≈4.6px** | **1.25 × zk** = 화면 **1.25px** (`zk = 1/max(1, cam.z)`) |
| 화살촉 | 5.6 (화면 15px) | **5.0 × zk** (화면 5px) |
| 출발점 | 선수 중심(얼굴 위) | **발끝 앞 2.2 월드**(목표 방향으로) |
| 도착 표적 | 이중 굵은 링 `alpha 0.85 · 1.2` | **실선 링(5.2×2.4px) alpha 0.42 + 점선 링 alpha 0.24** |
| 수비 라인 점선 | `alpha 0.34 · 1.1` | **`alpha 0.22 · 1.0×zk`** |
- **핵심 원인**: 이 레이어는 `ctx.scale(cam.z)` 안에서 그리므로 월드 단위 두께가 화면에서 **cam.z배**가 된다. v71의 `1.7`은 화면 4.6px짜리 굵은 띠였다. v72는 `1/cam.z`를 곱해 **화면 px 기준**으로 고정했다(전체뷰 cam.z=1에서도 같은 두께).

### ⑤ 말풍선 — 머리 위로 띄우고 반투명·컴팩트 (`drawBubble`)
| 항목 | v71 | **v72** |
| --- | --- | --- |
| 머리 위 여백 | `sprH + 6·uk` | **`sprH + 11·uk`** (겹침 스택 계산도 같은 값) |
| 배경 | `rgba(5,22,18,0.92)` | **`rgba(5,22,18,0.74)`** |
| 테두리 | 1.1 | **0.9** |
| 높이 | `fs × 1.78` | **`fs × 1.70`** (최소 6.4·uk) |
- 폰트 크기·좌우 패딩·모서리 반지름 규칙은 v71 그대로 — **최소 좌우 여백 3.2px 유지**(글자 잘림 0).

### ⑥ 경기 BGM — **무음 버그 복구** (`js/bgm.js` `stepMatch`)
- **증상**: v56~v71 내내 경기 BGM이 **무음**이었다. `tick()` 은 `want==='match'` 일 때 `stepMatch()` 를 부르는데 **이 함수 정의가 파일에서 사라져 있었고**, `tick` 의 `try/catch` 가 `ReferenceError` 를 조용히 삼켰다.
- **증거(수정 전 라이브 v71)**: `DS.Bgm.state()` → `{theme:'match', playing:true, gain:0.82, notes:3 → 3}` · `DS.Bgm.meter()` → `{rms:0, peak:0}` · `comp 0.0`. 노트가 **한 개도 늘지 않았다**.
- **수정**: A단조 132BPM 16마디(A-B) 편성을 실제로 연주하는 `stepMatch` 를 작성 — 4온더플로어 킥(1·3박 0.40) + 2·4박 스네어(0.26) + 8·16분 하이햇/셰이커 + `MAT_BS` 8분 드라이빙 신스 베이스 + 오프비트 리듬 기타 + `MAT_ARP` 16분 플럭 아르페지오 + `MAT[].l` 옥타브 스타디움 리드 + 4마디 크래시·마지막 마디 필인. `BASE.match 0.82` 는 그대로(하프타임 0.94 · 필터 2400Hz).
- **수정 후 실측**: `notes 20 → 152`(10초), `meter` 순간 peak **0.579** · rms 0.0296, `comp −0.8dB`, `gain 0.82` — 소리가 실제로 흐른다. 킥오프는 실제 탭(Playwright `click`)으로 진입해 **제스처 언락 경로 그대로** 확인했다(`unlocked:true · ctx:'running'`).
- 서비스워커 `sw.js` 의 `addAll` 캐시 목록이 **v69(`?v=69&b=72`)로 낡아 있어** 설치 때 404가 났다 → v72로 맞췄다.

### ⑦ 검증 (로컬 + 라이브 · 844×390 · Playwright Chromium)
| 항목 | 결과 |
| --- | --- |
| 콘솔 error / pageerror | **0** |
| HTTP 4xx | **0** |
| 공 화면 지름 | **8.6px** (baseR 1.6 · zoom 2.70) |
| 드리블 오프셋 | 중앙 **2.87 월드 / 7.1px** (n=63) |
| 경기 BGM | notes **+132**/10초 · peak **0.579** · gain 0.82 |
| 밸런스 회귀(새 세이브 90분 ×10) | **2.10골** · 슛 8.7 · xG 1.75 (같은 하네스 v71 **1.60골** · 슛 9.0 · xG 1.81) |
| 캐시 버스터 | `?v=72&b=75` (index.html · manifest · sw.js) |
| 스크린샷 | `preview/v72/v72-dribble-closeup.png` · `v72-tactic-844x390.png` · `v72-arrow-after-closeup.png`(+ before) · `v72-ball-before-after.png` · 라이브 `v72-live-dribble-closeup.png` · `v72-live-tactic-844x390.png` |

---

## 2-40. v71 — 공·선수 움직임 정밀 개선 · 박스 움직임 · 기술명·말풍선 정리 (`?v=71&b=74`, 2026-12-02)

### ① 왜 — 유저 지시 (v70 실플레이 캡처 + 《포켓리그 스토리》 17초 영상)
> **"좋아 이제 공 움직임하고.. 선수 움직임. 기술쓸때 기술이름 이상한거랑 그런것만 손보면 되겠어. 현재에서는 그게 최선같아"**
> **"공 움직임이 더 중요해 여기선 뚝뚝 끊기는 느낌도 없고"** (포켓리그 영상)
캡처에서 직접 확인된 버그 두 가지가 출발점이었다.
1. **말풍선 글자 잘림** — `↔ 사이드 전환!` · `↔ 전환 패스!` 가 양옆 `[ ]` 처럼 잘려 보였다.
2. **공이 몸에 파묻힘** — 2.6배 중계뷰에서 공이 선수 원 안쪽(화면 6~7px)에 있어 어디 있는지 읽히지 않았다.

### ② 말풍선 — 잘림 원인과 수정 (`drawBubble` · `bubbleFit`)
v70: `roundRect(bx, by, bw, bh, 7)` — 반지름 **7px 고정**, 말풍선 높이는 **5.7px**. 반지름이 높이의 절반(2.85)보다 크면 모서리 곡선이 안쪽으로 파고들어 글자 양끝을 덮는다.
| | v70 | **v71** |
| --- | --- | --- |
| 폰트로 폭 재기 | O | O (폰트 먼저 확정 후 `measureText`) |
| 좌우 패딩 | `bh × 0.9`(≈5.1px) | **`max(8.2·uiK, fs·1.02)` ≈ 5.0px** (글자 크기 비례) |
| 모서리 반지름 | **7 고정** | **`min(bh/2, 3.0·uk)`** |
| 화면 폭 초과 | 넘침 | 폰트를 줄여 한 줄에 담는다 |
| 겹침 처리 | 선수 좌표 62×26px만 보고 위로 | **말풍선 사각형끼리 충돌 검사**해 한 칸씩 위로 |
| 중복 | 없음 | 같은 팀 같은 문구 **1.6초 게이트** + `↔ 전환 패스!` → `↔ 반대편으로!`(사이드 전환과 중복 제거) |

- 실측(`bubbleMetrics`): 12개 문구 **최소 좌우 여백 3.18px · 반지름 ≤ 높이/2 · 화면 초과 0**, 렌더 로그 60건 잘림 0.
- 화면 아래로 넘칠 때 위로 당기는 클램프 추가.

### ③ 공 — 터치 & 롤 (`updateBall`)
v70은 매 프레임 `ball += (목표 − 공) × (1 − e^(−18dt))` — 목표가 걸음마다 흔들려 공이 발밑에서 스프링처럼 떨렸다.
**v71**: 공은 자기 속도로 굴러간다.
```js
wantVX = player.vx * 0.98 + (발앞 − 공).x * 5.6;   // 속도장
ball.vx += (wantVX − ball.vx) * (1 − e^(−10dt));   // 속도도 한 번 더 부드럽게
cap = |player.v| * 1.25 + 2.0;  perFrame ≤ 1.05     // 톡 치는 순간에도 튀지 않게
```
- 발 앞 목표 **2.35 → 5.0~6.35 유닛**(걸음 위상에 따라), 정지 시 1.5 → 3.6(발 옆).
- 실측: 안정 드리블 **303프레임** — 이동 저크 p95 **0.012**, 프레임 최대 **0.38**, 중앙값 0.208(선수 속도와 동일) · 화면 오프셋 평균 **12.9px**(최소 11.3).
- 첫 터치: 받은 공이 `trapT0`(0.16~0.42초) 동안 smoothstep으로 감속 합류 + **들어온 속도의 30%를 0.42초간 발 앞 목표에 더한다** → 앞으로 흘러가며 멈춘다.

### ④ 공 — 크기·높이 그림자·패스 예고선
| | v70 | **v71** |
| --- | --- | --- |
| 공 반지름 | 1.9px (화면 5px) | **2.15px** (화면 11px · 선수 원의 약 55%) |
| 외곽선 | `max(0.85, R·0.17)` | `max(0.55, R·0.12)` — 작은 공에서도 흰 몸통이 보인다 |
| 고도 반지름 | `+min(45%, zpx·0.008)` | **`+min(52%, zpx·0.0105)`** |
| 그림자 확산 | `1 + hiK·0.62` | **`1 + hiK·0.72`** |
| 그림자 농도 | 0.46 → 0.13 | **0.47 → 0.12** |
| 땅볼 그림자 | r·1.02 / 0.44 · a 0.40 | **r·0.98 / 0.40 · 방사형 그라데이션 0.52** |
| 패스 예고선 | 선폭 2.2 · 점선 7/5 · 화살촉 6px · 불투명 | **선폭 1.15 · 점선 2.6~4.4/3.4 · 화살촉 4.2·uiK · a 0.32~0.74 · 흐르는 dash** |

- 실측 `v61Ball()`: z=0 `scale 1.00 · spread 1.00 · a 0.47` → z=30 `scale 1.52 · spread 1.72 · a 0.15 · 링 ✓`.

### ⑤ 선수 — 관성 이동 (`movePlayer`)
```js
desired = 방향 × spd × 도착감속(d < 1.1 + spd·0.15)
accel   = 8.2 / (방향이 반대면 ×0.55) / 세트피스 14
vel    += (desired − vel) × (1 − e^(−accel·dt))
이동     = min(남은거리, |vel|·dt)     // 데드존: d<0.30 & |v|<0.55 → 정지
```
- **조깅/스프린트 완급**: 공과 무관하게 자리만 지키는 선수 ×0.90, 공을 쫓거나 침투·리시브·압박 중 ×1.08 → 화면에서 22명이 같은 속도로 미끄러지지 않는다(실측 속도 분포 1.1~16.3, 스프린트 10~12명).
- 스프린트는 **보폭 탄동 0.20 → 0.34 · 먼지 2배·0.09초 간격**으로 조깅과 눈으로 구분.

### ⑥ 박스 움직임 — 영상 분석 반영 (공격·수비·GK)
| 국면 | v70 | **v71** |
| --- | --- | --- |
| 공격 | 박스 슬롯 = 니어(8.4)·스팟(10.4)·파(8.4)·아크(18.0) | + **문전(5.2, 골 에어리어)** — 최종 3분의 1(진행도 >0.68)에서 **결정력이 가장 높은 공격수**가 이 슬롯을 받는다(`boxSlot.w` 0.30~1.0) |
| 수비 | CB가 자기 구역(라인 y≈92)에 서 있음 | 공이 박스(18.9+8)에 들어오면 **CB가 공–골문 선 위 골문 앞 4.8~7.4**로 내려와 나란히 각도를 막는다(press 중인 CB 1명 제외) |
| GK | `ty = gy − dir·depth` **부호 반대** → 목표가 골라인 밖(126)이라 존 상한(113.6)에 잘려 **늘 같은 자리** | **`ty = gy + dir·depth`** + 공 거리 비례 `+6.4` — 깊이 **6.4 → 최대 13.4**(실측 gkOutMax home/away 13.4) |

- 실측: 박스 수비 장면 70프레임에서 **CB 각도 차단 210프레임 · 박스 안 수비 5명 · GK 깊이 9.5**, 문전 슬롯 `['니어포스트','파포스트','페널티스팟','문전']` · 문전 y=5.2.
- 밸런스: 36경기 **2.03골**(2.00 / 2.25 / 1.83) · 0:0 11% · 슈팅 10.9 · xG 2.00.

### ⑦ 기술명·콜아웃 전수 정리 (전/후)
| 종류 | v70 | **v71** | 이유 |
| --- | --- | --- | --- |
| 전술 카드 | 중거리 대포알 슛 | **중거리 슛** | 과장·유치 |
| 전술 카드 | 가짜 9번 | **폴스 나인** | 직역투 → 축구 용어 |
| 전술 카드 | 파이브백 잠그기 | **파이브백 수비** | '잠그기' 어색 |
| 전술 카드 | 라커룸 일갈 | **감독의 일갈** | 경기 중 '라커룸'은 부정확 |
| 전술 카드 | 하이프레스 역습 | **압박 후 역습** | 하이프레스+역습은 모순 |
| 전술 카드 | 압박 트리거 | **선제 압박** | 번역투 |
| 전술 카드 | 라인 브레이크 | **뒷공간 침투** | 뜻이 바로 읽히게 |
| 전술 카드 | 티키타카 원투패스 | **티키타카** | 중복 |
| 전술 카드 | 골키퍼 빌드업 | **후방 빌드업** | 범위가 GK만이 아님 |
| 전술 카드 | 원톱 고립 차단 | **원톱 봉쇄** | 어색한 조합 |
| 전술 카드 | 타겟맨 포스트 | **타겟맨 활용** | '포스트' 모호 |
| 필살기 | 캐논 감아차기 | **황금 감아차기** | 영문+과장 |
| 필살기 | 마에스트로 킬패스 | **마에스트로 스루패스** | 실제 플레이가 스루패스 |
| 필살기 | 절대 방벽 커트 | **철벽 태클** | 실제 동작은 태클 |
| 콜아웃 | 🔥 대포알 준비! / 🔥 대포알! | **🔥 중거리 각! / 🔥 중거리 슛!** | 카드명과 일치 |
| 콜아웃 | 🎭 가짜 9번! | **🎭 폴스 나인!** | 카드명과 일치 |
| 콜아웃 | 💪 포스트! | **💪 등지고 버틴다!** | 동작 설명 |
| 콜아웃 | 🚌 잠근다! | **🧱 파이브백!** | 카드명과 일치 |
| 콜아웃 | 🥾 걷어낸다! / 🧱 걷어냅니다! | **🧱 걷어낸다!** | 중복 통일 |
| 콜아웃 | ⚡ 세컨볼 확보! / 🔁 세컨볼! / ⚡ 세컨드볼 쇄도! | **⚡ 세컨볼!** | 3종 중복 통일 |
| 콜아웃 | ↗ 측면 떨어! | **↗ 측면 전개!** | 비문 |
| 콜아웃 | ↩ 아크로 컷백 | **↩ 컷백 패스** | 혼합어 |
| 콜아웃 | 🎯 사각지대 크로스! | **🎯 골문 앞 크로스!** | 뜻이 바로 읽히게 |
| 콜아웃 | 💥 아크 정면 중거리! | **💥 아크 중거리!** | 길이·중복 |
| 콜아웃 | ↔ 전환 패스! | **↔ 반대편으로!** | 사이드 전환과 중복 |
| 캐스터 | 중거리에서 대포알을 때립니다! | **중거리에서 강하게 때립니다!** | 과장 |
| 감독 스킬 | 압박 트리거 | **선제 압박** | 번역투 |

- 카드 `key`(fx·세이브 호환)는 **하나도 바꾸지 않았다** — 표시 이름만 교체.

### ⑧ 검증 (`scripts/v71_check.py`)
```
ROOT=/workspace/ds-v71 python3 scripts/v71_check.py preview/v71 [all|ver|bubble|ball|move|box|smooth|balance|regress|ui|live]
```
- `bubble` 7/7 — 12문구 여백 ≥1.6px(최소 3.18) · 반지름 ≤ 높이/2 · 렌더 로그 잘림 0 · 스크린샷.
- `ball` 12/12 — 반지름 2.15 · 고도별 scale/spread/alpha 단조 · 땅볼 그림자 좁다 · 드리블 오프셋 평균 12.9px(최소 11.3) · 회전 4종.
- `move` 9/9 — 속도 분포 1.1~16.3 · 스프린트 10~12명 · 드리블 안정 303프레임 · 저크 p95 0.012 · 프레임 최대 0.38.
- `box` 8/8 — GK 깊이 8.4↔6.8(복귀) · 박스 차단 210프레임 · 박스 인원 5 · 문전 슬롯 y 5.2.
- `smooth` 7/7 — 렌더 프레임 이동 최대 1.84px · `renderAlpha < 1` 실제 사용.
- `regress` 10/10 — v70 줌 2.60·토큰 0.30·레이어 2.8·마름모 1.12 · v67 라인/간격 · v66 크로스존 0 · v69 퇴장 · 90분 완주.
- `ui` 10/10 — 844×390·844×360·915×412 로비 넘침 0 · 세로 회전 안내 · 경기 화면 넘침 0.
- `balance` — 36경기 **2.03골** · 0:0 11% · 슈팅 10.9 · xG 2.00.
- 스크린샷 `preview/v71/` — `v71-bubble-long-844x390` · `v71-dribble-f1~f3` · `v71-ball-air-844x390` · `v71-box-def2` · `v71-defbox-1~3` · `v71-home-*` · `v71-match-*`.

### ⑨ 파일
`js/match.js`(bubbleFit·drawBubble·bubbleGateOK·updateBall 터치&롤·ballAirLook·drawMatchLine·movePlayer 관성·gkTarget·defendTarget 박스 차단·assignBoxSlots 문전 슬롯·V71) · `js/data.js`(카드 11종·필살기 3종·감독 스킬 이름) · `js/game.js`(가이드 문구) · `scripts/v71_check.py` · `scripts/v71_balance.py` · `scripts/v71_shot.py` · `scripts/v71_smooth2.py` · `preview/v71/`

## 2-39. v70 — 초대형 피치 중계뷰 · 공 중심 2축 카메라 트래킹 (`?v=70&b=73`, 2026-12-02)

### ① 왜 — 호진님 지시 + 레퍼런스 캡처 3장
> **"내가 바라는건 이렇게 큰 맵인데 왜 못해?ㅜ"**

호진님이 보내신 《포켓 리그 스토리》 화면 3장(`attachments/2026-12-02/1000014366~68.jpg`)의 공통점은
⑴ **경기장 전체가 한 화면에 없고** 공 주변 1/3~1/2만 보인다 ⑵ 페널티박스·센터서클·터치라인이 **화면을 꽉 채울 만큼 크다**
⑶ 선수는 아담한 스프라이트인데 **선수 사이가 훨씬 넓다** ⑷ 카메라가 공을 따라 **좌우·상하로** 움직인다.
v69 렌더는 ⑴~⑷ 중 어느 것도 아니었다 — 줌 1.42배로 피치 다이아몬드 전체(411×329)가 캔버스에 다 들어와
화면의 2/3가 관중석·트랙이었고, 화면 창이 피치보다 커서 `cam.y` 는 사실상 고정이었다.

### ② 무엇을 — `js/match.js` (렌더·카메라만. 엔진·판정·AI·밸런스 무변경)
| 항목 | v69 | **v70** |
| --- | --- | --- |
| 중계뷰 기본 줌 `CAM_Z0` | 1.42 | **2.60** |
| 찬스 · 골 · PK · 슛 · 마무리 · 프리킥 · 세트피스 | 1.50 / 1.56 / 1.52 / 1.51 / 1.48 / 1.46 / 1.44 | **2.80 / 2.90 / 2.86 / 2.82 / 2.78 / 2.74 / 2.70** |
| 전체뷰 `CAM_Z_FULL` | 1.0 | 1.0 (그대로) |
| 가시 영역(레이어 px, 641×334에서) | 451×235 (피치 다이아몬드 411×329보다 **크다**) | **246×128** (피치의 약 45%) |
| 카메라 클램프(사선) | 화면 사각형 안 | **피치 다이아몬드 안쪽 마름모** `\|dx\|/ax + \|dy\|/ay ≤ 1`, `ax=(extW·k/2 − hw)×1.12` · `ay=(extH·k/2 − hh)×1.12` (`CAM_PAN 1.12`) + 공 가시 최소 보정 |
| 2축 추적 | `cam.x` 는 따라가고 `cam.y` 는 잔디 밴드에 잠겨 거의 고정 | **`cam.x`·`cam.y` 둘 다** lerp 7.0 (v69 6.2) · 리드 상한 W×0.070 → **W×0.045** |
| 토큰 `TOKEN_SCALE_BROADCAST` | 0.49 (화면 지름 16.8px) | **0.30** (화면 지름 **18.8px** — 줌이 1.83배 커진 만큼 토큰을 줄여 같은 크기 유지, 선수 간격은 1.83배) |
| 토큰 내부 절대 px(링·테두리·GK 뱃지·이름표) | 고정 px | `lk = r/5.9`, `uiK() = 0.612` 로 **화면 두께·글자 크기 유지** |
| 이름표·말풍선 글자 | `TXT_SCALE 0.84` · 최소 5.4/6px | **0.46** · 최소 `3.2×uiK`/`2.9×uiK` — 화면상 8~9px 유지 |
| 공 반지름 | `max(3.8, …)` · 지름 20px | `max(3.8×uiK, …)` · 지름 **12px** |
| 세트피스 라벨(니어/파/벽)·`PRESS ×2`·`ISOLATED`·오프사이드 라벨 | 고정 7~9.5px | 전부 `×uiK` — 확대해도 화면 크기 그대로 |
| 정적 스타디움 레이어 | `W×dpr` | **`W×dpr×2.8`** (`pitchLayerScale()` — 가로 4096px · 9M px 상한, 최대 줌 2.90에서 1:1) |
| QA 훅 | `M.qaInfo()`(경기 상태) · `M.v63()`(렌더 기하) | `M.viewState()` 에 `zoomChance·panK·layerPL·ballR·uiK` 추가 · **`M.qaBallTo(x,y)`**(공을 월드 좌표로 옮겨 카메라 추종 시험) |

### ③ 왜 마름모 클램프인가 (실측 근거)
45° 사선에서 화면 창(246×128)은 피치 다이아몬드(411×329)의 **가로 60% · 세로 39%** 다.
x·y를 따로 자르면 코너에서 창이 다이아몬드 밖으로 크게 나가 관중석이 화면 절반을 덮는다(1차 구현 `CAM_PAN 0.62` = 평균 잔디 **65%**).
마름모 경계로 자르면 카메라가 피치 모양을 따라가므로 **평균 85% · 최저 56%** 로 올라가고, 공은 여전히 화면 안에 남는다.
공이 골라인 코너까지 갈 때만 "공 가시 보정"(창 안 8px)이 마름모를 살짝 넘는다 — 그래서 코너 순간 잔디 57~62%.

### ④ 실측 — `v70_check.py` (로컬 · Playwright Chromium 844×390 dpr2)
| 모드 | 항목 | 결과 |
| --- | --- | --- |
| `view` | 줌 2.60 · 찬스 2.80 · 토큰 0.30 · 전체 1.0 · 레이어 2.8 · 공 1.9 · `CAM_PAN 1.12` · 가시 247×128 · 화면 지름 18.8px · `uiK 0.612` | **14/14** |
| `cam` | 90프레임 표본 · 좌우 188px / 상하 182px 패닝 · 공 화면 안 90/90 · **잔디 평균 85.1% · 최저 56.2%** · 마름모 클램프 · 코너TL/BR·골문앞·좌터치 강제 이동 | **19/19** |
| `wire` | `🗺 전체` → 줌 1.0 · 토큰 0.66 · 피치 스팬 411×329 · 잔디 31%(관중석 포함) · `📺 중계` 복귀 2.45~2.95 | **8/8** |
| `iso` | `▭ 기본` 뷰 전환 · 줌 2.63 유지 · 잔디 **100%** · 공 화면 안 · 좌우 패닝 338px · 사선 복귀 | **7/7** |
| `balance` | 62v62 **36경기 2.06골** (세트 1.75/2.42/2.00) · 0:0 17% · 슛 11.5 · xG 2.00 | **4/4** |
| `regress` | v67 블록 42.9 · 라인 p90 39.3 · 붙은 쌍 0.1% · `SEP_K 2.08` · v66 크로스존 0 · 90분 완주(10,539스텝) · v69 퇴장 이벤트·점유 | **10/10** |
| `ui` | 로비/경기 넘침 0 (844×390 · 844×360 · 915×412) · 세로 회전 안내 · 콘솔 0 | **10/10** |
| `ver` | `?v=70&b=73` 10곳 · 타이틀 · manifest(description·start_url) · sw 캐시 `dot-soccer-v70-20261202` · css · HANDOFF · README · v69 잔재 0 | **8/8** |
| `live` | 자산 md5 8/8 · 타이틀 v70 · 라이브 줌 2.60·토큰 0.30 · 90분 완주 · 콘솔 0 | **5/5** |

### ⑤ 스크린샷 `preview/v70/`
`v70-mid-844x390`(중원·센터서클이 화면 절반) · `v70-box-844x390`(박스 앞) · `v70-flip-844x390`(반대편 전환·코너 플래그) ·
`v70-mid-915x412` · `v70-mid-844x360` · `v70-view-broadcast` · `v70-view-full`(전체뷰) · `v70-view-flat`(기본 뷰) ·
`v70-setpiece`(골킥·세트피스 라벨) · `v70-corner`(터치라인 끝) · `v70-nav-full` · `v70-nav-flat` · `v70-match-844x390`(UI 하니스) ·
`v70-match-915x412` · `v70-home-*` · `v70-live-mid-844x390` · `v70-live-box-844x390` · `v70-live-full-844x390`(라이브)

### ⑥ 손보는 법
- **배율** → `CAM_Z0`(2.60) · `CAM_Z_CHANCE`(2.80) · `CAM_Z_GOAL/PK/SHOT/FINAL/FK/SET`.
- **화면에 담기는 범위**를 더 좁히려면 `CAM_Z0` 를 2.8~3.0으로(선수 지름이 같이 커지니 `TOKEN_SCALE_BROADCAST` 를 0.30→0.26~0.28로 함께).
- **관중석이 보이는 정도** → `CAM_PAN`(1.12). 1.0이면 화면이 항상 100% 잔디지만 공이 코너에서 화면 가장자리로 밀린다. 1.25면 코너에서 관중석이 조금 더 보인다.
- **추적 속도** → `updateCamera` 의 `k = 1-exp(-dt·7.0)`. 값이 크면 카메라가 공에 붙고(흔들림), 작으면 늦게 따라온다(공이 화면 가장자리로).
- **선수 크기** → `TOKEN_SCALE_BROADCAST`. 이름표·링 두께는 `uiK()` 가 자동으로 따라간다(`TOKEN_SCALE_BROADCAST/0.49`).
- **레이어 선명도/메모리** → `pitchLayerScale()` 의 `4096`(가로 px 상한) · `9.0e6`(총 픽셀 상한) · `2.8`(최대 배율). 저사양에서 끊기면 2.2로.
- **주의**: `▭ 기본`(정면) 뷰는 스타디움 **래스터 사진**(`assets/stadium-pitch.png` 960×540)을 확대하므로 2.6배에서는 사선 뷰보다 물러 보인다(구조상 한계 · 기본 진입은 사선). 필요하면 정면 피치를 벡터로 새로 그리는 작업이 따로 필요하다.

### ⑦ 남은 후보 (미적용)
- 골 세리머니·세트피스에서 **카메라가 골문 쪽으로 미끄러지는 연출**(현재는 줌인만).
- 화면 가장자리에 **아주 얇은 공 방향 힌트**(호진님 "선택 사항" — 지금은 카메라가 공을 계속 잡고 있어 넣지 않았다).
- `▭ 기본` 뷰 정면 피치 벡터화(위 ⑥ 주의).
- 저사양 기기에서 레이어 3.0배 메모리(약 30MB) 부담 — 실기 테스트 후 상한 조정.

## 2-38. v69 — 퇴장 10v11 현실화 · 프리미어리그 강팀급 포메이션·전술 움직임 (`?v=69&b=72`, 2026-12-02)

### ① 왜 — 호진님 지시
> **"한명이 퇴장을 당했는데도 내가 압도하던데? 그리고 너가 플레이 해보고 정말 전술대로 움직이는지 포메이션대로 움직이는지 진짜 프리미어리그 강팀의 포메이션처럼 케릭들이 움직이는지 확인후 업데이트 해줘. 바둑알이지만 정말 축구를 만들고 싶어ㅜ"**

v68 엔진에는 **수적 열세를 읽는 코드가 한 줄도 없었다.** `redCard()` 는 선수를 `players` 배열에서 빼고 그 자리만 비웠다. 남은 10명의 대형·압박 인원·침투 인원·슛 판정·점유 계수는 11명일 때와 똑같았고, 전력이 앞서는 팀이면 한 명이 빠져도 그대로 압도했다(아래 ② 실측). 포메이션도 마찬가지로 `slots` 기본 좌표 + 몇 개의 분기(윙어·풀백·DM)만 있어, 4-3-3과 4-2-3-1의 **공 소유 시 대형**이 거의 같은 그림이었다.

### ② 수정 전(v68) 실측 — 왜 10명인데 압도했나
`M.qaRed(side, min)`(정해진 분에 퇴장 강제) + `M.v69()`(평균 좌표·패스 거리·삼각·퇴장 스냅샷) 계측을 새로 넣고 같은 시드로 돌렸다.

| 조건(v68 엔진 · 6경기) | 퇴장 후 점유 | 슛(홈:원정) | xG(홈:원정) | 승·무·패 |
| --- | --- | --- | --- | --- |
| 72 vs 62 · 홈 1명 25분 퇴장 | **50.4%** | **5.2 : 4.0** | **1.57 : 0.35** | **5승 1무 0패** |
| 62 vs 62 · 홈 1명 25분 퇴장 | 41.4% | 3.5 : 3.9 | 0.44 : 0.69 | 1승 0무 7패 |

→ 전력이 앞선 팀은 10명이 되어도 점유 50%·슛 5.2개·xG 1.57로 **일방 압도**(원인: ⑴ 한 명이 빠진 자리만 비고 나머지 10명의 대형·임무가 그대로 ⑵ 압박 인원·침투 인원·박스 인원이 11명일 때와 동일 ⑶ 경합·점유·슛 계수에 인원 변수가 없음).

### ③ 무엇을 — `js/match.js` (값은 `V69` 표 한 곳)
| 항목 | 내용 |
| --- | --- |
| 인원 계측 | `activeCount(side)`(프레임당 1회 캐시) · `numAdvOf(side)` · `numK(side)` = `1 + 인원차 × 0.13`(0.78~1.22) → `duelK` · `possK` · `qualityK` · `shotFreqK` 네 곳에 같은 방향으로 곱한다(퇴장이 없으면 정확히 1 = 기존 밸런스 불변) |
| ① 수적 열세 | ⑴ 대형이 **4-4-1 컴팩트**(`v69ShapeMod` — 은행 ×0.70 · 폭 ×0.90 · 압박 −14 · 침투 1명 · 풀백 오버래핑 0) ⑵ `lineYOf` 깊이 **−3.5**(내려선다) ⑶ `pressConfig` 압박 **−16**, 붙는 인원 **1명** ⑷ **체력 소모 ×1.18** ⑸ 패스 지원 **3명 → 2명**(`assignSupport`), 패스 오차 **×1.22**, 짧은 횡패스 대신 **앞으로·멀리**(d>24 +7 / d<12 −5 / 후진 −8) ⑹ 압박받으면 **걷어내기 +0.16** ⑺ 박스 슬롯 **4 → 2**, 침투 **1명** |
| ② 수적 우위 | ⑴ 마크·견제가 없는 **프리맨**(가장 가까운 상대 > 8.5 · `mark` 없음)에게 **패스 가산 +11** ⑵ 박스 슬롯 **+1**(‘세컨드’ 슬롯) ⑶ 커버 압박 **2명** ⑷ `numK` 로 경합·점유·xG·슛 **+13%** |
| ③ 포메이션 인 포제션 대형 | `v69ShapeTarget()` — 진행도(0=자기 골문, 1=상대 골문)로 좌표를 만든다. **4-3-3** CB 20~32% · DM 27~50%(원볼란치 축) · CM 42~72%(하프스페이스) · LB/RB 36~69%(빌드업 때 볼 쪽은 12로 접힘) · 윙어 60~86% · CF 66~90% = **2-3-5**. **4-2-3-1** CB 19~29% · 더블 볼란치 25~44%(40/60) · AM 50~76%(상대 미드-수비 사이 **포켓**) · 반대쪽 풀백은 3-2 휴식처로 접힘. **3-5-2 / 3-4-2-1** 3백 17~27%(20/46/80로 넓게) · 윙백 36~78%(터치라인 6/94) · 투톱 66~90%(**채널 42/58**). **4-4-2** 두 줄(38~76%) + **투톱 짝**(왼쪽 하나는 50~68%로 내려와 연결, 오른쪽 하나는 66~90%로 뒷공간). 다른 가족(5-3-2·4-2-2-2 등)은 v68 동작 유지 |
| ④ 전술별 움직임 | **티키타카/점유**: 지원 삼각 거리 ×0.84, 세 번째 지원을 **대각선 하프스페이스**(±9)로, 좌우 지원도 앞뒤로 어긋나게 → 삼각 각도 25~155° 유지. **역습**: 탈취 순간 `v69Counter` **5.2초 창**을 열어 중원 +5·최전방 +9 전진, 뒷공간 패스 **+14**(전환 창에 침투 1명 추가). **측면**: 윙어가 터치라인(27 밖)에 있을 때 가장 가까운 동료를 **안쪽 채널 9단위**로 붙여 2대1 |
| ⑤ 볼-사이드 슬라이딩 | `defendTarget` — 블록 전체가 공 쪽으로 `(ball.x−50)×0.16`(최대 ±5) 횡이동, 공이 우리 진영(threat > 0.34)일 때 100%·그 외 45%. 중앙(±22)에서는 MF 라인 폭 ×0.92로 골문 앞을 먼저 잠근다 |
| ⑥ v67·v66 보존 | 라인 상한 45/46/50 · 블록 47/50 · 트랩 49 · `SEP_K 2.08` · `carrierSepK 1.30` · `boxSepK 0.82` · `V67.pull 4.6` **전부 그대로**. v66 크로스존(사각지대) 발 슛 금지도 그대로(실측 0) |
| 계측·QA 훅 | `M.v69()`(그룹별 공격/수비 평균 좌표·폭 sd · 선수별 평균 좌표 · 패스 거리/종류 비중 · 삼각 성립률 · 퇴장 스냅샷 · 인원 구간 점유) · `M.qaV69(0/1)` A/B · `M.qaRed(side, min)` · `M.qaV69Tune({...})` · `M.qaInfo()`(스테이지·공 소유·인원) |

### ④ 실측 — v69 (같은 시드 · 같은 설정 · v69_check `red` 최종 실행)
| 조건 | 퇴장 후 점유 | 슛(홈:원정) | xG(홈:원정) | 승·무·패 |
| --- | --- | --- | --- | --- |
| **62 vs 62 · 홈 1명 25분 퇴장 (8경기)** | 49.3% (v68 50.2%) | **3.1 : 4.0** (v68 4.1+) | **0.56 : 0.90** | 1승 3무 4패 |
| **72 vs 62 · 홈 1명 25분 퇴장 (10경기)** | — | **3.5 : 4.1** (v68 5.2 : 4.0) | 0.99 : 0.44 | **5승 3무 2패** (v68 6경기 5승 1무 0패) |
| 62 vs 62 · **원정** 1명 15분 퇴장 (4경기) | — | 홈 슛 6.0 : 5.0 | 1.41 : 0.77 | 3승 1무 2패 · **프리맨 패스 183회/경기** |
- **점유율은 크게 안 변한다**(49.3% vs v68 50.2%). 10명 팀이 내려앉아 자기 진영에서 공을 돌리기 때문이다. “10명이 압도”의 실체는 점유가 아니라 **슛·xG·승률**이었고, 그 셋이 뒤집혔다(홈 슛 3.1로 감소·xG 0.56 열세·승리 1/8).
- 전력이 크게 앞선 팀(72 vs 62)은 10명이어도 **승리는 남는다**(10경기 5승). 대신 슛 3.5 : 4.1 · xG 0.99 : 0.44로 **일방 압도는 사라진다** — v68의 6경기 5승 1무 0패(슛 5.2 : 4.0 · xG 1.57 : 0.35)와 비교되는 지점.
- 역습 한 방의 여지는 남겼다 — 10명 팀도 경기당 0.6~1.1골.

### ⑤ 실측 — 포메이션·전술 지문 (62 vs 62 · 같은 시드 · 3경기씩 · 홈 기준)
| 지표 | **4-3-3 · 점유** | **3-5-2 · 측면** | **4-4-2 · 역습** | **4-2-3-1 · 균형** |
| --- | --- | --- | --- | --- |
| 수비 라인 y(점유 시) | 73.8 | 76.2 | **89.0**(깊게) | 75.3 |
| 중원 라인 y | 60.0 | **68.6**(윙백) | 65.1 | 64.2 |
| 최전방 y | 39.4 | 42.4 | 43.3 | 41.4 |
| 평균 패스 거리 | **19.9** | 31.2 | **35.7** | 30.1 |
| 짧은 패스(<14) % | **34.0** | 9.5 | 13.5 | 13.0 |
| 롱패스(>28) % | 17.4 | 59.8 | **71.9** | 53.6 |
| 스루패스 % | 8.0 | 8.3 | **16.9** | 11.6 |
| 크로스+컷백 % (회/경기) | 2.6 (2.0) | **4.8 (2.3)** | 1.8 (1.0) | 3.0 (1.7) |
| 삼각 지원 성립(25~155°) % | **77.8** | 75.7 | 69.7 | 65.0 |
| 점유율 | **53.1%** | 41.6% | 47.6% | 48.9% |
- 3경기 표본이라 값은 실행마다 ±2 정도 흔들린다(같은 코드·같은 시드에서도 상대 포메이션·난수에 따라). `v69_check shape` 는 이 표의 **순서**(짧은 패스·롱패스·스루·크로스·삼각·라인 높이)가 뒤집히지 않는지를 매번 검사한다(10/10 PASS).
- 선수별 평균 좌표(3-5-2 · 공 소유 시): LWB **12.1** · CB **23.5 / 41.6 / 75.1** · DM 35.8 / 72.7 · CM 47.7 · RWB **86.3** · ST **38.1 / 57.8**(채널).
- 평균 위치 맵 `preview/v69/v69-shape-map.png`(4포메이션 × 공격/수비 평균 좌표, 실측 2경기 평균) · 경기 화면 비교 `preview/v69/v69-shape-*-fullview.png`.

### ⑥ 밸런스·회귀
| 항목 | 결과 |
| --- | --- |
| 62v62 12경기 | **2.08골** · 0:0 **8%** · 슛 **11.1** · xG **2.11** |
| 62v62 24경기(튜닝 확정) | **2.08골** · 0:0 8% · 슛 11.9 · xG 2.18 |
| v67 회귀 | 블록 최대 42.9(≤50.5) · 수비라인 p90 39.3 · 붙은 쌍 **0.1%** · `SEP_K 2.08` |
| v66 회귀 | 크로스존 발 슛 **0** · 90분 완주(10,539스텝) |
| 콘솔·레이아웃 | pageerror/console **0** · 로비·마이팀·클럽·이적시장·경기 가로 넘침 **0**(844×390/360 · 915×412) · 세로 회전 안내 |

### ⑦ 검증 — `scripts/v69_check.py`
```
python3 scripts/v69_check.py preview/v69 [all|ver|red|shape|balance|regress|ui|live]
```
| 모드 | 항목 | 결과 |
| --- | --- | --- |
| `ver` | `?v=69&b=72` 10곳 · 타이틀 · manifest · sw 캐시 · css · HANDOFF · README · v68 잔재 0 | 8/8 |
| `red` | 퇴장 후 점유·슛·xG·승률 · 강팀 10명 · 프리맨 | **12/12** |
| `shape` | 4포메이션 12경기 지문 비교(패스 거리·숏/롱·스루·크로스·삼각·라인 높이) | **10/10** |
| `balance` | 62v62 12경기 1.5~2.45골 · 0:0 ≤25% · 슛 7~16 · xG 1.2~3.0 | **4/4** |
| `regress` | v67 라인·스페이싱 · v66 크로스존 · 90분 완주 | **7/7** |
| `ui` | 로비·마이팀·클럽·이적시장 3해상도 넘침 0 · 회전 안내 · 경기 HUD | **15/15** |
| `live` | 자산 md5 8/8(라이브 Pages) · 타이틀 · 90분 완주 · 콘솔 0 | **5/5** |
| v68 회귀(`v68_check.py` 를 v69 빌드에) | 로비 18/18 · 가이드 12/12 · 카드 이동 11/11 · 킥오프 6/6 · 레이아웃 25/25 · 자산 8/8 | **80/80** |

### ⑧ 손보는 법 (v69)
- **퇴장 강도** → `V69.numK`(0.13) · `V69.shortDrain`(1.18) · `V69.shortPress`(−16) · `V69.shortErr`(1.22) · `V69.shortPushK`(0.55) · `V69.shortBankK`(0.70) · `V69.shortBox`(2) · `V69.shortClear`(0.16).
- **수적 우위 보상** → `V69.advFreeBonus`(11) · `V69.advOpenDist`(8.5) · `V69.advBox`(1) · `V69.advPress`(5).
- **포메이션 대형** → `V69.shapeW`(0.68 — 24경기 2.08골로 잡은 값) · `V69.shapeBallK`(0.12) · `v69ShapeTarget()` 의 진행도 표.
- **전술** → `V69.tikiGapK`(0.84) · `V69.counterWin`(5.2초) · `V69.counterPush`(9) · `V69.counterThrough`(14) · `V69.wideCross`.
- **볼-사이드** → `V69.bsK`(0.16) · `V69.bsMax`(5) · `V69.bsThreat`(0.34).
- **주의**: `shapeW` 를 0.74로 올리면 62v62 골이 2.3골대로, 0.62로 내리면 1.8골·0:0 33%로 튄 12경기 표본이 있었다. `sepK`/`carrierSepK` 는 v67 값을 그대로 두는 것이 안전하다(태클·골 밸런스).

### ⑨ 후속 후보 (미적용)
- 퇴장 후 **교체 카드로 대형 재정비**(감독이 10명에 맞춰 라인·포지션을 다시 지정) — 지금은 자동 컴팩트.
- 10명 팀의 **세트피스 수비 전담**(코너에서 1명 뺀 만큼 니어포스트 전담) — 현재는 공통 대형.
- 포메이션 대형을 **5-3-2·4-2-2-2·4-2-4** 까지 확장(지금은 4가족만).
- 점유율을 **패스 성공·전진 패스 비중**으로 표시하는 새 지표(현재 점유 = 공 소유 시간).

## 2-37. v68 — 에메랄드 나이트 스타디움 로비 (`?v=68&b=71`, 2026-12-02)

### ① 왜 — 호진님 지시
- *"이것보다 더 업그레이드 / 너무 지저분하지 않게 깔끔하게 / 메뉴 같은 건 첫 번째, 우리 게임이랑 어울리는 건 두 번째 같아ㅋ"*
- 참고 시안 2장: `downloads/lobby_upgrade_a.png`(좌측 5탭 + 왼쪽 큰 다음 경기 히어로 + 오른쪽 2×2) · `downloads/lobby_upgrade_b.png`(에메랄드 나이트 + 골드 포인트).
- **경기 엔진(`js/match.js`)·주급·GTM 태그(T87587HT)·탭 기능은 손대지 않는다** — 이번 버전은 UI/로비만.

### ② 무엇을 — `js/game.js` `renderHome()` 전면 교체
| 영역 | v67 | **v68** |
| --- | --- | --- |
| 첫 화면 | 흰 카드가 세로로 길게(문서 1,444px) | **`.lobby` 벤토 — 히어로 456×333 + 2×2 카드(각 146×163)** · 첫 화면 스크롤 0 |
| 히어로 | 카드 안 `vs` 줄 + KPI 4칸 + 스카우팅 카드 | **야간 에메랄드 스타디움(`assets/lobby/stadium-night.webp`) + SD 에이스(`assets/hero-banner.jpg` 우측 46% 마스크)** · `다음 경기 1/38R` · 우리/상대 엠블럼+전력 · `전력·조직력·포메이션·컨디션` 배지 · 스카우팅 한 줄 · 골드 `⚽ 킥오프`(40px) · 보조 `리그 순위표 / 상대 스카우팅 / 전술 카드` |
| 오른쪽 | 없음 | **2×2** — `나의 팀·전술`(locker-tactics) · `유소년 아카데미`(youth-night) · `명예의 전당·기록`(trophy-room) · `이적시장·스카우트`(transfer-stage). 각 카드 = 아트 배경 + 제목 + 한 줄 요약 + `›` |
| 4단계 가이드 | 첫 화면 맨 위 흰 카드(`gd-card`) | **헤더 `? 가이드` 버튼 안 진행 배지 `n/4` → `guideSheet()` 모달**. `GUIDE_STEPS` 4단계·`guideDone`·`guideMark`·`열기/킥오프/?도감` 버튼 전부 그대로 |
| 나머지 카드 | 첫 화면에 그대로 | **아래 `구단 정보` 시트**(`.lobby-more`, 크림 3열 그리드)로 이동 — 스카우팅·순위표·덱·시즌 기록·최근 경기·FA컵·대륙·CWC·룰·라이벌·레이스·연대기·PvP·챌린지 **전부 보존** |
| 시즌 종료 | 카드 | **히어로가 `FINAL · n위 · 우승/승격/강등` 패널**로 바뀌고 `새 시즌 시작` 골드 버튼 + `결산 보기 · 유소년 MVP 승격식` |

- 새 액션 2개: **`lobbygo`**(data-tab + data-sub → `clubSub`/`v42.sub` 저장 후 `setTab`) · **`scrollto`**(data-to → `main` 부드러운 스크롤).
- `guideSheet()` 추가 — 헤더 배지 클릭. `guideProgress()` 로 `n/4` 계산. `guideMark()` 가 `renderHeader()` 도 다시 그려 배지가 즉시 올라간다.
- **`kickoff` 액션에 `closeModal()` 추가** — 가이드 모달에서 [킥오프]를 눌러도 시트가 경기 화면을 가리지 않는다.
- 컨디션 < `COND_WARN` 이면 히어로 보조 줄에 **무료 휴식**, `S.events.pending` 이면 **🎉 라커룸 이벤트** 버튼.

### ③ 무엇을 — `css/style.css` (파일 끝 v68 블록)
- 좌측 레일 `.tabbar` **54 → 64px** · 활성 탭 = 골드 테두리 + 골드 아이콘 + 왼쪽 3px 골드 노치 · `main { margin-left:64px }`.
- 헤더 `.topbar` 42px · 다크 에메랄드 그라데이션 + 골드 헤어라인 · `.tb-gb` 진행 배지(골드 알약, 4/4면 라임).
- `.lobby` = `grid-template-columns: 1.52fr 1fr` · `height: calc(100dvh - 57px)` → 844×390/360 · 915×412 에서 모두 한 화면.
- `.lb-hero` 아트 레이어(`.lb-hero-art` + `.lb-hero::after` 다크 그라데이션) · `.lb-hero-fig`(SD 에이스, `mask-image` 페이드) · `.lb-hero-copy` 57% · `.lb-team` 글래스 칩 · `.lb-kickbtn` 골드 CTA.
- `.lb-tile` 아트 + `.lb-shade`(상단 52% → 하단 88% 다크) + `.lb-ttl`/`.lb-sub`/`.lb-go`.
- `.lobby-more`(크림 시트 3열) · `#home-table` 전체 폭 · `#home-scout` 2칸.
- 좁은 화면(`max-width:700px`)·세로에서는 한 열 + 고정 높이로 접힘.

### ④ 무엇을 — `assets/lobby/*.webp` (이미지 생성 → WebP)
| 파일 | 내용 | 크기 |
| --- | --- | --- |
| `stadium-night.webp` | 야간 에메랄드 스타디움(관중석 골드 라이트·조명 플레어) | 1280×853 · 144KB |
| `locker-tactics.webp` | 라커룸 + 초록 전술 보드 | 720×480 · 23KB |
| `youth-night.webp` | 야간 유소년 훈련장(조명탑·클럽하우스) | 720×480 · 25KB |
| `trophy-room.webp` | 골든 트로피 룸 | 720×480 · 30KB |
| `transfer-stage.webp` | 스포트라이트 이적 무대 | 720×480 · 24KB |
- 모두 **텍스트 없는** 일러스트. `sw.js` 프리캐시 5장 추가(캐시 `dot-soccer-v68-20261202`).

### ⑤ 검증 — `scripts/v68_check.py` **78/78 PASS**
| 모드 | 항목 | 결과 |
| --- | --- | --- |
| `ver` | `?v=68&b=71` 5곳 · 타이틀 · sw 캐시 · manifest · css 헤더 · v67 잔재 0 | **13/13** |
| `lobby` | 히어로·카드 4장(제목/요약/lobbygo·subtab) · 가이드 카드 제거 · 배지 n/4 · 첫 화면 스크롤 0 · 히어로/카드 배경 webp · 넘침 0 · 4단계 유지 | **20/20** |
| `guide` | 모달 · 4행 · 버튼 · `열기`→마이팀+배지 1/4 · 모달 닫힘 · `킥오프`→경기 진입(모달 닫힘) | **12/12** |
| `nav` | 카드 4 → squad / club>youth / club>record / shop · 각 넘침 0 | **8/8** |
| `kickoff` | `body.in-match` · `Match.running` · `#m-pitch` · 넘침 0 | **3/3** |
| `layout` | 844×390 · 844×360 · 915×412 로비 한 화면·2×2 · 5탭 넘침 0 · 390×844 회전 | **27/27** |
| `asset` | webp 5종 200 · 23~144KB | **5/5** |
| `shot` | 순위표 링크 스크롤 · 시즌 종료 히어로 | **4/4** |
| 공통 | 콘솔·pageerror·4xx 0 | **3/3** |
- 스크린샷 `preview/v68/`: `v68-lobby-844x390` · `-844x360` · `-915x412` · `v68-guide-modal-844x390` · `v68-nav-squad|club|shop` · `v68-match-844x390` · `v68-more-844x390` · `v68-more-table-844x390` · `v68-lobby-season-end-844x390` · `v68-rotate-390x844`.

### ⑥ 후속 후보 (미적용)
- 히어로 아트를 시즌/리그(1부·2부·대륙)별로 바꾸기 — 지금은 한 장.
- 카드 4장에 **주간 미션 진행**·**오늘의 이벤트** 같은 살아 있는 배지(현재는 팀 상태 요약만).
- `구단 정보` 시트에 접기/펼치기 토글(첫 화면은 이미 스크롤 0).
- 로비 BGM을 시안 B처럼 **골드 톤 편곡**으로 한 번 더 다듬기(현재 v56 곡 유지).

## 2-36. v67 — 수비라인 하프라인 제한 · 스페이싱 재보정 (`?v=67&b=70`, 2026-12-02)

### ① 왜 — 폰 캡처 (90+1' 속초전)
> **"아직도 상대편은 몰려있는게 심하고 밑에 수비라인이 하프라인까지 올라옴"**

상대(원정)가 두 골 차로 지고 후반 70분을 넘기면 AI 포스처가 `attack` 이 되고, 여기에 압박 카드·라인 지시가 겹치면 `lineYOf` 의 `depth` 가 **59~62** 까지 차서 4백이 하프라인(깊이 60)에 섰다. `blockOf` 도 상한이 56 이라 3줄 블록 전체가 하프라인을 넘었다. v66에서 토큰을 0.49로 줄인 뒤로는 **같은 간격이 더 좁아 보여** 공 주변에 7~8명이 몰린 장면이 도드라졌다.

### ② 수비라인 상한 — `lineYOf()` · `blockOf()` (`js/match.js` · `V67` 표)
| 항목 | v66 | **v67** |
| --- | --- | --- |
| `lineYOf` 깊이 상한 | `clamp(depth, 5, 62)` (전술 무관) | **일반·수비·전방압박 45 · 공격 46 · 총공세 50** (`t === 'allout' ? 50 : t === 'attack' ? 46 : 45`) |
| `blockOf` 공 위치 보정 후 깊이 | `clamp(…, 6, 56)` | **`clamp(…, 6, 47)`, 총공세 50** |
| 오프사이드 트랩 | `clamp(depth + 9, 14, 54)` | `clamp(depth + 9, 14, 49)` |
| 마지막 안전장치 | 없음 | `blockOf` 끝에서 `lineY` 를 `ownY ± blkCap` 로 한 번 더 자른다 |
- 라인 올리기(+12)·커스텀 라인(±7)·압박 카드(+8)·트랩(+9)·총공세(+17)가 **모두 곱해진 뒤** 상한이 걸린다 — 지시가 세도 하프라인 앞에서 멈춘다.
- 총공세는 여전히 가장 높다(50) — **공격 의도가 사라진 것이 아니라 '최후방만 남는다'** 는 뜻이다. 실측 총공세 블록 p90 **49.7**(일반 41)로 실제로 올라간다.
- **A/B 증거**(같은 시드·같은 분, `M.qaLineCap(60)` 로 상한만 해제): 상대 총공세에서 **블록 62 · lineYOf 60 · p90 60.8**(해제) vs **50 · 50 · 49.5**(v67). 화면 캡처 `preview/v67/v67-line-on/off-fullview-844x390.png`.

### ③ 스페이싱 재보정 — `separate()` · `V67.sepK / carrierSepK / boxSepK`
- **문제**: v66에서 `TOKEN_SCALE_BROADCAST` 0.62 → 0.49 로 줄었지만 `SEP_K`(1.62)는 그대로여서, **화면에서 원이 작아진 만큼 간격도 좁아 보였다**.
- `SEP_K` **1.62 → 2.08(＋28%)** — 토큰을 줄이기 전(v65)보다 실제 최소 중심 거리가 넓다.
- **공 소유자와의 쌍만 `V67.carrierSepK` 1.30** 으로 푼다. 상한을 그대로 두면 수비수 최근접 거리가 52px(공 닿는 거리 33.7px)로 벌어져 **태클·볼 탈취가 0%** 가 되고 62v62 골이 1.83 → 1.20 으로 떨어진다(A/B). 1.30 이면 41.8px · 공 소유자에게 닿는 프레임 **43%**.
- 박스 안 쌍은 `boxSepK` **0.82**(v65 0.84) — 박스 안 공격 숫자와 골 밸런스 보호.
- 실측(v67_check space, 844×390): 같은 편 최근접 **62.4px(v66 55.2)** · 붙은 쌍 **0.1%** · 공 주변 5명+ **25%**(v66 41.8%).

### ④ 상대 뭉침 완화 — `attackTarget()` · `defendTarget()` · `pressConfig()`
| 항목 | v66 | **v67** |
| --- | --- | --- |
| `attackTarget` 공 쪽 압축 `kx/ky` | DF 0.09/0.05 · MF 0.10/0.065 · FW 0.075/0.075 | **×0.80** (`V67.atkKx/atkKy`) |
| 공에서 먼 선수의 복귀(`hold`) | `(dist−14)/40` | **`(dist−12)/47`** (`holdSpan 1.15`) — 먼 선수는 빨리 자기 자리로 |
| `blockOf.pull`(수비 시 공 쪽 끌림) | 5.2 | **4.6** |
| `pressConfig` 반경 | `7.6 + press×0.150` | **`7.2 + press×0.135`** |
| 압박 인원 상한 | 1~3 | 그대로(총공세+전방압박·카드만 3) |
- 실측 62v62 30경기: 공 주변 인원 **3.6명(v66 4.17)** · 5명+ 프레임 **21.8%(v66 41.8%)** · DF↔MF 간격 **21.8(v66 21.3)**.

### ⑤ 밸런스 — 62v62 시드 하네스 (`scripts/v67_probe.py`)
| 조건 | 골/경기 | 0:0 | 슛 | xG |
| --- | --- | --- | --- | --- |
| v66 기준 | 1.85 (20경기) | 5% | 10.6 | 1.67 |
| **v67 (30경기)** | **1.70** | 10% | 10.6 | 1.85 |
| v67 14경기 표본 | 1.83~2.21 | 8~14% | 9.8~11.2 | 1.72~1.95 |
- 14~30경기 표본 편차가 ±0.25골이라 **1.7~2.2골** 대역으로 본다(목표 1.7~2.3 유지).
- 총공세 강제 6경기 2.0골 · 아군 총공세 6경기 2.67골(총공세는 여전히 득점이 늘어난다).
- 고정 시드 10경기(게임 경로) 평균 **1.6골**.

### ⑥ 검증 — `scripts/v67_check.py` (844×390, 로컬 `python3 -m http.server` + Playwright Chromium)
- **120/120 PASS** — ver 12 · size 15 · **line 13** · **space 11** · cross 10 · leak 5 · cam 6 · regress 16 · layout 15 · balance 7
  - **line**: 일반 경기 블록 ≤ 47.5 · lineYOf ≤ 46.5 · 상한 초과 0 / 상대 총공세 블록·lineYOf **50 이하**(p90 47 이상 = 무력화 아님) / **A/B 상한 해제 시 블록 62 · lineYOf 60** / 아군 총공세+라인 올리기+전방압박 50 이하
  - **space**: SEP_K 2.08 · 최근접 58px 이상 · 붙은 쌍 0.5% 이하 · 공 주변 5명+ 30% 이하 · 공 주변 인원 3.9명 이하 · 공 소유자에게 닿는 프레임 20% 이상 · DF↔MF 16 이상 · boxSepK 0.82/carrierSepK 1.30
  - **회귀**: v63b 사선(tilt 0.80 · 세로 92%) · 미니맵 제거 · 90분 완주 · **크로스 존 발 슛 0** · v65 네 루트 · v64 주급 정산 · 22명 렌더 · 844×360/915×412 넘침 0 · 390×844 회전 안내
- **계측기 `M.v67()`** — `blkMax/블록 p90` · `lineYMax/p90` · `overCapLine` · `alloutFrames/attackFrames` · 팀별 `ballNearAvg/Max` · `crowdPct` · `nnPx/nnMin` · `nearPairPct` · `carrierMin/carrierInReachPct` · `dfMfGap` · `sepK`.
- **QA 훅**: `M.qaPosture('allout')`(상대 포스처 강제) · `M.qaTouch('allout','high','high')` · `M.qaScore(h,a)` · `M.qaLineCap(60)`(상한 해제 A/B) · `M.qaTune({sepK, carrierSepK, lineCap, atkK, pull, radius0, radiusK, holdSpan})`.
- **스크린샷 `preview/v67/`**: `v67-kickoff-844x390` · `v67-play-30min-844x390` · `v67-play-55min-844x390` · `v67-fullview-844x390` · `v67-line-on/off-fullview-844x390`(A/B) · `v67-squad-844x390` · `v67-home-844x360` · `v67-field/field-full/spacing/camera/layout/rotate/leak-corner`(v67_check 산출)
- **라이브 검증** (`?v=67&b=70`, commit `1a75cfe`) — `v67_check live` **12/12 PASS**: 타이틀 v67 · 자산 **md5 9/9 일치** · SEP_K 2.08 · 토큰 0.49 · 미니맵 제거 · 줌 1.42 · **실경기 90분 완주** · 크로스 존 발 슛 0 · 콘솔·pageerror·4xx **0**. `sw` 캐시 `dot-soccer-v67-20261202`. 캡처 `preview/v67/v67-live-live-kickoff-844x390.png` · `v67-live-live-report-844x390.png`
- **호진님 GTM 태그 보존** — 푸시 직전 원격 `dc9f6f9`(Google tag GTM-T87587HT)를 확인해 `index.html` 에 그대로 병합한 뒤 올렸다(덮어쓰지 않음).

### ⑦ 손보는 법 (v67)
- **수비라인 높이** → `V67.lineCap / lineCapAtk / lineCapAllout / blockCap / blockCapAllout / trapCap`.
- **간격** → `V67.sepK`(전체) · `V67.carrierSepK`(공 소유자 쌍) · `V67.boxSepK`(박스 안).
- **뭉침** → `V67.atkKx/atkKy`(공 쪽 압축) · `V67.holdSpan`(먼 선수 복귀) · `V67.pull`(수비 끌림) · `V67.pressRadius0/pressRadiusK`(압박 반경).
- **주의**: `carrierSepK` 를 1.62 이상으로 올리면 태클·탈취가 급감해 골이 1.2골대로 떨어진다(A/B). 간격을 더 넓히려면 `sepK` 를 올리고 `carrierSepK` 는 1.30 근처에 두는 편이 안전하다.

### ⑧ 후속 후보 (미적용)
- 수비 라인 상한을 **팀 전력 차·리그 수준**에 따라 ±2 흔들기(약팀은 더 내려서고 강팀은 46까지).
- 공 소유자 쌍 간격을 **드리블 성공률·몸싸움**에 따라 선수별로 다르게(지금은 팀 공통 1.30).
- 총공세일 때 **윙백 폭은 유지하고 중앙만 올리는** 변형(현재는 폭도 함께 넓어진다).

## 2-35. v66 — 크로스 존(사각지대) 슛 금지 · 미니맵 제거 · 경기장 확대 (`?v=66&b=69`, 2026-12-02)

### ① 왜 — 유저 지시
> **"크로스 자리에서 그냥 슛을 때려.. 정말 축구같지가 않아ㅜ"** · **"미니맵은 없애고 축구장은 더 키워"**
> (중간에 방향 전환) **"줌이 아니라 경기장을 크게는 안 돼?"** — 카메라로 잘라 확대하지 말고, 캔버스·여백·선수 크기로 경기장을 크게 보이게.

v65까지 `decide()` 의 슛 판정은 **골문과의 거리(`dist`) 하나**만 봤다. 그래서 골라인 쪽 측면(골문이 5~10°로만 보이는 사각지대)에서도 발 슛이 나갔고, 엔진의 xG 는 각도를 모르기 때문에 **6야드 옆에서 찬 슛이 xG 0.5** 로 잡혀 골까지 이어졌다.

### ② 크로스 존 — `crossZoneOf()` · `crossZoneMate()` · `emptyNetAhead()` (`js/match.js`)
```js
var V66 = { zoneX: 21, zoneY: 26, zoneEdgeY: 1.1, cutK: 0.72, crossK: 0.90,
            cutinK: 0.55, cutinCool: 2.2, cutinShotT: 1.6, cutinShotK: 0.92,
            emptyK: 0.75, emptyNetD: 5.7, emptyNetGk: 11, oneFinXg: 0.10, oneFinAcc: 0.02, logMax: 400 };
```
- **판정**: `|p.x − 50| > 21` 이고 `|p.y − attackGoalY|` 이 **1.1 ~ 26** → 크로스 존. (박스 폭은 20.35~79.65, 깊이 18.9 — 즉 박스 안 측면 + 박스 옆 측면이 모두 들어온다)
- **차단 지점 4곳**: `decide()` 의 ① 일반 슛(`/* 1) 슛 */`) ② 포처 원터치 ③ 컷백 원터치(`p.oneT`) ④ 아크 중거리(`oneArc` · `arcShotT`). `shoot()` 는 계측만 한다(사이드 이펙트 없음).
- **대체 루트(존 안에서 순서대로)**
  1. **빈 골문 예외** — 골키퍼가 없거나 골라인에서 11 이상 벗어나 있고 5.7 이내면 그냥 민다.
  2. **컷백** `cutK 0.72` — `kickPass(..., 'cutback')` 으로 골문 9.5 앞에 낮게 깐다. 받는 동료에게는 `p.oneShot` + **`ball.v66cut`(1.8초)** 표식이 붙어, 지정된 동료가 아니어도 **골문 15 이내에서 받은 선수**가 원터치 슛을 한다.
  3. **공중 크로스** `crossK 0.90` — `airCrossOK` 면 `launchAirCross`(헤더·발리·아크로바틱), 아니면 땅볼 크로스.
  4. **안쪽 컷인** — 골문 중앙 쪽으로 **55%** 접어 들어가고 `czShotT = +1.6초` 를 남긴다. 다음 판단에서 그 안에 각이 열려 있으면 **박스 안 0.92 / 22 이내 0.45** 로 슛 확률을 끌어올린다(`v66t.cutinShot`). 같은 선수의 연속 컷인은 **2.2초 쿨타임**으로 막고, 쿨타임 중에는 정상 전개(패스·드리블)로 넘긴다.
- **컷백 원터치 마무리 보정** `oneFinXg 0.10 · oneFinAcc 0.02` — 위 ②의 원터치 슛에만 붙는다(사라진 사각지대 슛을 실제 마무리 루트로 되돌리는 장치).

### ③ 미니맵 제거
- `drawIsoMinimap()` 함수(약 85줄)와 호출, `M.v63().minimap` 좌표를 삭제. `M.v63().minimap` 은 `{w:0, h:0, removed:true}` 로 남겨 옛 하네스가 예외 없이 읽는다. `v63t.mm` 은 0 고정.

### ④ 경기장 확대 — 줌이 아니라 캔버스·여백·토큰
| 항목 | v65 | **v66** | 어디 |
| --- | --- | --- | --- |
| 중계 줌 `CAM_Z0` | 1.42 | **1.42 (그대로)** | `match.js` 상수 |
| 경기 캔버스 | 616×328 | **641×334** | `.m-side` 27% → **24%**(min 192) · `.m-top` 36 → **32** · `.m-ticker` 26 → **24**(360 이하 30/22) |
| 피치 화면 | 394×315 (세로 96%) | **411×329 (세로 98.5%)** | `ISO.fit` 0.96 → **0.985** |
| 토큰 배율 | 0.62 / 전체 0.82 | **0.49 / 0.66** | `TOKEN_SCALE_BROADCAST/FULL` |
| 토큰 화면 지름 | 14.9px | **11.8px (−21%)** | 〃 (`SPR_H 28 × TOKEN_R 0.43`) |
| 스타디움 여백 | 트랙 21/17/16 · 관중석 23~64 · 좌석 24~62 | **17.5/14/13.2 · 19~54 · 좌석 20~53** | `drawIsoStadium()` |
- **잘림 0**: 전체뷰에서 피치 네 귀퉁이가 캔버스 안(`pitch.inside`), 코너 4방향 × 줌 1.0/1.42/1.76 **배경 누출 0px**(자홍 센티넬).
- **글자·터치**: 이름표·말풍선 `TXT_SCALE` 은 그대로(0.84/0.94), HUD 버튼 30px 유지. 사이드 카드 넘침은 v65와 같은 8px(내부 여백분).

### ⑤ 밸런스 — 사라진 슛을 실제 루트로 되돌린다
- **62v62 · 30경기**(`scripts/v66_sim.py`, 매 경기 스쿼드 재생성): v66 **1.5~1.7골 · 0:0 13~23% · 슈팅 9.5~10.1 · 박스 52~60%**. 같은 하네스 v65 **1.73~2.07골**. 사각지대 발 슛은 **0**(v65는 1~2/경기, xG 0.4~0.5짜리).
- **게임 경로(내 팀 · 같은 시드 16경기)**: **v66 1.25골 · xG 1.03 vs v65 0.81골 · xG 1.12** — 컷인 후 슛·컷백 원터치를 넣기 전에는 0.38골까지 떨어졌다(그래서 ②의 4번·`oneFin` 보정을 넣었다).
- 시드 묶음에 따라 절대값이 크게 흔들린다(같은 코드로 0.4~1.3골). **버전 비교는 반드시 같은 시드·같은 세션에서** 할 것.

### ⑥ 검증 — `scripts/v66_check.py` **로컬 65/65 PASS**
- `ver` 12 · `size` 15 · `cross` 10 · `leak` 5 · `cam` 6 · `regress` 16 · `layout` 15 · `balance` 7 · 공통 3.
- `cross` 6경기: 존 판단 29 → 컷백 3 · 크로스 6 · 컷인 9 · **발 슛 0** · 골문 26 이내 최대 측면 이탈 **20.0**(A/B 블록 해제 시 **36.7**).
- `leak`: 코너 4방향 × 1.0/1.42/1.76 = 12샘플 **0px** · `cam`: 줌 1.42 고정 · `regress`: tilt 0.80 · 22명 · 90분 완주 · v64 주급 1,050 · v65 네 루트.
- `layout`: 844×390/360 · 915×412 넘침 0 · 셸 32/24(360은 30/22) · 캔버스 641×334 · 사이드 203px · 카드 40px.
- 스크린샷 `preview/v66/` — `v66-kickoff` · `v66-field` · `v66-field-full` · `v66-match-30min` · `v66-match-55min` · `v66-shell-844x390` · `v66-shell-844x360` · `v66-camera` · `v66-leak-corner` · `v66-layout` · `v66-squad-wage` · `v66-rotate` · 라이브 `v66-live-*`.

### ⑦ 손보는 법
- **존 크기** → `V66.zoneX`(21) · `zoneY`(26). QA 토글 `DS.Match.qaCrossX(999)` = 사실상 해제, `qaCrossX(21)` = 원복.
- **컷백/크로스 비중** → `V66.cutK`(0.72) · `crossK`(0.90). **컷인** → `cutinK`(0.55, 접는 비율) · `cutinCool`(2.2초) · `cutinShotT/K`(1.6초 · 0.92). QA 토글 `qaCutShot(0)` 로 컷인 후 슛만 끌 수 있다.
- **컷백 마무리 질** → `oneFinXg`(0.10) · `oneFinAcc`(0.02).
- **경기장 크기** → `ISO.fit`(0.985) · `.m-side` 폭(24%) · `.m-top`/`.m-ticker` 높이. **선수 크기** → `TOKEN_SCALE_BROADCAST/FULL`.
- **주의**: `TOKEN_SCALE` 을 더 줄이면 `SEP_K 1.62` 의 최소 간격도 같이 줄어(토큰 지름 비례) 겹침은 0으로 유지되지만, 이름표 글자가 상대적으로 커진다. `ISO.fit` 을 0.99 위로 올리면 전체뷰에서 피치 코너가 캔버스에 닿는다.

## 2-34. v65 — 공격 루트 다양화 · 전환 패스 · 스페이싱 (`?v=65&b=68`, 2026-12-02)

### ① 왜 — 유저 지시 (작업지시서 · 키링)
> **"공격 전개가 특정 우측-중앙 단일 루트로만 고정되어 반복되는 지루함"** · **"LWB 민범석·DM 곽태양이 패스를 전혀 받지 못하고 고립"** · **"선수들이 좁은 구역에 다닥다닥 뭉쳐 조기축구 떼축구처럼 보인다"**
> → ① 고립 선수 방지·반대편 전환 패스 ② 윙백·2선 오버래핑 ③ 네 가지 공격 루트 ④ 선수 간 스페이싱 강화

### ② 바뀐 것 — `js/match.js` 한 파일 (값은 `V65` 표 한 곳)
| 항목 | v64 | **v65** |
| --- | --- | --- |
| `passBall()` 반대편 전환 | 없음 | **`isOppositeSide`(|Δx|>30) + `open>8` → `sideBonus 8.5`** (전환 패스 성사 6경기 **56회**) |
| `passBall()` 횡 전개 | 없음 | **`lateralProg = |Δx| × 0.12`** (mid 단계) |
| `passBall()` 고립 보정 | 없음 | **`isoBonus = clamp((팀 평균 리시브 − 그 선수 리시브) × 1.8, 0, 6)`** (6경기 **71회** 가산) |
| `passBall()` 종방향 편중 | mid 1.35 · final 1.75 | **mid 1.15** · final 1.75(직선성 유지 — 아래 ④) |
| `assignRuns()` ST/CF | ST +8 · CF −4 | **ST +5 · CF +2** |
| `assignRuns()` 측면 | 없음 | **LWB/RWB/LM/RM/LB/RB — `sideOpen>10 ? +8 : +2` + 난수 6** |
| `assignRuns()` 2선 | 없음 | **AM/CM — 50%로 +6 (박스 침투 분기)** |
| `separate()` 최소 간격 | `SEP_K 1.38` | **`SEP_K 1.62`(＋17%)** · 박스 안 쌍만 ×0.84(＝v64와 같은 1.36) |
| 지원 삼각 | `supportGap ×1.26` | **×1.32** |

### ③ 네 가지 공격 루트 — `decide()` · `dribble()` · `kickPass()`
1. **좌/우 측면 돌파 & 크로스** — 측면 자원이 공간을 보면 `dribble()` 이 터치라인(6.5/93.5)을 따라 내려가 크로스·컷백 각을 만든다. 크로스 트리거도 `|x−50|>26 · 진행도>0.62` 만큼 넓혔다.
2. **수비 뒷공간 스루패스** — 기존 through 경로 유지 + `q.runT>0.2`(달리는 동료)에게 +5. 6경기 **50회**.
3. **측면 컷백 → 아크 정면 중거리** — ① 크로스 지점에서 `arcK 0.34` 로 아크 정면(박스 밖 18.9~23)에게 낮게 깔고(`oneArc`), 받은 선수가 `arcShotK 0.62` 로 첫 터치 중거리 ② 아크 정면에서 직접 `arcDirectK 0.40`. 쿨타임 `arcCool 22`초(팀별).
4. **박스 안 2:1 원투** — ① 박스 앞에서 박스 안 동료에게 넣고 벽패스를 받아 들어와 원터치 슛(`box21K 0.34`, `oneTwo.box21`) ② 박스 부근에서 공을 받자마자 곁의 동료와 원투(`giveBall` → `box21Mate`, 확률 0.62). 쿨타임 20초 · 경기당 6회 상한.

### ④ 밸런스 — 왜 final 단계만 v64 그대로인가
- 지시서의 `mid/final 1.35→1.15 · 1.75→1.45` 를 **둘 다** 적용하면 마무리 구간에서 공이 옆으로만 돌아 **62v62 30경기 슈팅 13.9 → 10.2 · 무득점 0% → 20%** 로 떨어졌다.
- 그래서 **mid 만 1.15 로 완화하고 final 은 v64의 1.75** 를 유지했다(전환·횡 가산도 build/mid 에만). 같은 조건 재측정 **62v62 30경기 2.23골 · 0:0 7% · 슈팅 10.3** — v64(2.13골 · 0:0 0% · 13.9슈팅)와 골 밸런스가 같다.
- 박스 안은 `boxSepK 0.84`(1.62×0.84≈1.36)로 **v64와 같은 간격**을 유지해, 스페이싱을 넓히면서도 박스 안 슈팅 비중(56~57%)을 지켰다.

### ⑤ 검증 — `scripts/v65_check.py` **로컬 49/49 PASS**
- `ver` · `spacing` · `passmap` · `routes` · `regress` · `layout` · `balance` + 공통 3(콘솔 0 · pageerror 0 · 4xx 0) = **49/49**.
- **스페이싱**: `SEP_K 1.62` · 토큰 지름 안에 붙은 쌍 **1.4% → 0%** · 최근접 동료 화면거리 **57.7 → 59.9px** · 공에 5명+ 몰린 표본 **67.4% → 53.5%** · 평균 폭 **20.3 → 22.2**.
- **패스맵(6~10경기)**: 좌/중/우 **45.6 / 15.8 / 38.6%**(한쪽 레일 고정 아님) · 패스 도착 x 분산 sdX **30.5** · 최다 선수 터치 비중 **20.0% → 18.9%** · 0~1터치 고립 필드플레이어 **평균 0.3명**.
- **루트**: 6경기 합계 측면 **7** · 스루 **50** · 아크 중거리 **1** · 박스 2:1 **2** (네 루트 모두 등장 · 6경기 중 6경기가 2종 이상).
- **회귀**: v63b 사선 경기장 · 선수 22명 · 90분 완주 · v64 주급 정산(1,050원) · 주급 배지 · 844×390/360·915×412 넘침 0 · 390×844 회전 안내 · 콘솔 0 · pageerror 0 · 4xx 0.
- **밸런스(고정 시드 10경기 · 게임 경로)**: v65 **평균 1.1골 · 0:0 2/10** — 같은 시드 v64는 1.0골 · 0:0 5/10(동등 이상). 62v62 30경기 하네스는 위 ④(2.23골 · 0:0 7%).
- 스크린샷 `preview/v65/` — 킥오프 · 스페이싱(23′) · 빌드업(52′) · 마이팀 주급 배지 · 레이아웃 · 회전.

### ⑥ 손보는 법
- **간격** → `V65.sepK`(1.62). 박스 안만 조절하려면 `V65.boxSepK`(0.84).
- **전환 패스 강도** → `V65.sideK`(8.5) · **횡 전개** → `V65.lateralK`(0.12) · **고립 보정** → `V65.isoK`(1.8)/`isoMax`(6).
- **루트 빈도** → `V65.arcK`(컷백) · `arcDirectK`(직접) · `box21K`(2:1) · 쿨타임 `arcCool`/`box21Cool`.
- **마무리 구간 직선성** → `passBall()` 의 final 분기(`V65.fwdFinal` 1.75).

## 2-33. v64 — 순수 OVR 주급 · 매 리그 라운드 정산 (`?v=64&b=67`, 2026-12-02)

### ① 왜 — 유저 지시
> **"꼬마일레븐 돈이 너무 잘벌려"** · **"이러다 레전드로 다 채우겠어"** · **"경기 수입은 그대로 주급만 하면 1시즌에 하나도 안쓰고 얼마나 벌어?"** → **"금은동레전드보다. 오버롤로 계산"**

v63까지 주급은 **화면에 보여 주기만 하고 한 번도 빠져나가지 않았다**(`DS.wageOf` = 이적료 ×3.5%). 그래서 리그 38라운드를 치르면 경기 수입이 그대로 쌓여, 등급만 높으면 레전드로 스쿼드를 채울 수 있었다. v64는 **경기 수입(기본·스폰서·중계권·매치데이·시설)을 한 줄도 건드리지 않고**, 주급을 **순수 OVR** 기준으로 다시 계산해 **매 리그 라운드 실제로 차감**한다.

### ② 순수 OVR 주급 — `js/data.js` `DS.WAGE_CFG` · `DS.wageOf` · `DS.totalWage`
```js
DS.WAGE_CFG = { base: 4200, exp: 3.1, fee: 0.035, pre: 0.34, min: 30 };
DS.wageOf = function (p) {
  var ovr = Math.max(20, ratingOf(p));                    // 등급·나이 보정 없음
  var raw = Math.pow(ovr / 55, exp) * 4200 * 0.035 * 0.34; // = (OVR/55)^3.1 × 50
  return Math.max(30, Math.round(raw / 10) * 10);
};
```
| OVR | 50 | 55 | 58 | 60 | 65 | 70 | 75 | 80 | 85 | 90 | 94 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 주급/라운드 | 40 | **50** | **60** | 70 | 80 | 110 | 130 | 160 | **190** | 230 | 250 |

- **등급·나이가 주급에서 완전히 빠졌다** — 같은 OVR 이면 동=은=금=레전드, 19세=34세가 같은 주급(`v64_check wage` 로 확인). 이적료(`DS.marketValue`)는 등급·나이를 계속 본다(몸값과 주급은 다른 축).
- **밸런스 계수 `pre` 를 0.75 → 0.34 로 내렸다** — 지시서 예시(0.75)는 실측 리그 수입(라운드당 **1,827원**) 위에서 1시즌 **-2.5만 적자 · 36R에 잔액 0** 이 되어, 지시서가 요구한 "초반 1시즌 +1.5~4.5만 흑자"를 통과하지 못했다. 0.34에서 초반 18명 합계 **1,050원/R** → 1시즌 **+24,807 흑자**(범위 안). 한 줄로 조정 가능하다.
| 스쿼드 | 라운드당 주급 합계 | 38R 주급 | 38R 경기수입 | 1시즌 순수익 |
| --- | --- | --- | --- | --- |
| 초반(OVR 53~65 · 2부) | **1,050 → 1,174원** | 44,620 | 69,427 (1,827/R) | **+24,807** |
| OVR 85 ×18 (1부) | **3,420원** | 129,960 | 87,268 (2,297/R) | **-42,692** |

### ③ 매 리그 라운드 정산 — `js/game.js` `wageSquad()` · `wageBill()` · `finishMatch`
- **대상**: 1군 18명(선발 11 + 벤치 7). 2군·유소년은 주급을 받지 않는다.
- `kind === 'league'` 에서만 `S.money += reward` 직후 `bill = wageBill()` 를 차감. **경기 수입을 먼저 넣고 그 돈에서 뺀다.**
- 잔액이 모자라면 `pay = min(bill, money)` 만 나가고 `S.money = max(0, money - bill)` — **파산 락 없음**, `toast('자금 부족 · 주급 일부 미지급 (-450원)')` + 결과서 경고.
- **PvP·S매치·챌린지·FA컵·대륙·타워는 주급 0** — 리그 라운드를 소모하지 않는 경기라서 정산도 없다(`v64_check nonleague` 3종 확인).
- `report.wage = { bill, paid, short, net, count }` 로 결과서·세이브에 남는다.

### ④ 화면
| 위치 | 내용 |
| --- | --- |
| 결과서(수석코치 한 줄 아래) | `주급 정산 · 1군 18명 · 라운드당 주급` 카드 — `경기 수입 +3,063` · `선수단 주급 -1,050` · `순수익 +2,013`(부족 시 `자금 부족 — 주급 450원 일부 미지급(잔액 0)` 줄) |
| 결과서 하단 요약 | `보상 X` → **`순수익 ±Z`**(주급 정산이 있는 리그 경기만) |
| 마이팀 상단 줄 | `주급 -1,050` 배지(주황 pill) — 조직력·전력 옆 |
| 마이팀 KPI 카드 | `라운드당 주급 -1,050원 · 1군 18명 · 매 리그 라운드 차감` 줄 |
| 이적시장 | 매물 카드의 `주급` 이 새 공식으로 자동 갱신(같은 함수) |

### ⑤ 검증 — `scripts/v64_check.py` **로컬 64/64 PASS**
- `ver` 7 · `wage` 11 · `squad` 6 · `settle` 8 · `nonleague` 3 · `short` 3 · `balance` 9 · `regress` 5 · `layout` 7 · 공통 3.
- **실제 90분 리그 경기 완주**(엔진 `qaSim`): `S.money` 7,200 → 9,153 = **+3,003(수입) - 1,050(주급)** 정확히 일치 · 결과서 `경기 수입/선수단 주급/순수익` 금액 일치.
- **38R 밸런스**: 위 ②표(초반 +24,807 · OVR 85 1부 -42,692) · 잔액이 시즌 내내 0으로 떨어지지 않음 · 1부 라운드 수입 2,297원.
- **회귀**: v63b 사선 경기장(tilt 0.80 · 피치 세로 315/328) · 선수 22명 렌더 · 미니맵 · 90분 완주 · 콘솔 0 · pageerror 0 · 4xx 0.
- **레이아웃**: 844×390 · 844×360 · 915×412 가로 넘침 0(배지·카드 줄 포함) · 390×844 회전 안내 · **viewport meta 유지**.
- 스크린샷 `preview/v64/` — 마이팀 주급 배지 · 결과서 주급 카드(2장) · 일부 미지급 · 킥오프 · 밸런스/레이아웃/회전.

### ⑥ 손보는 법
- **주급 전체 수준** → `DS.WAGE_CFG.pre` 한 개(0.34 = 1인 50원@OVR55 · 190원@OVR85). 올리면 전체가 비례해 오른다.
- **상위 구간만 더 비싸게** → `exp`(3.1). 3.4~3.6 이면 OVR 85+ 만 더 치솟는다.
- **정산 범위** → `finishMatch` 의 `kind === 'league'` 조건. FA컵·대륙에도 주급을 물리려면 여기에 종류를 더한다.
- **대상 인원** → `wageSquad()`(선발+벤치 18명). 2군까지 물리려면 `reserveList()` 를 더한다.

## 2-32b. v63b — 사선 경기장 세로 확장 (`?v=63&b=66`, 2026-12-02)

### ① 왜 — 유저 지시
> **"세로가 더 길어야 할 것 같아"** (v63 사선 경기장을 보고)

렌더 계층의 **세로 눌림이 너무 강해**(`tilt 0.56`) 피치 다이아몬드가 가로로 납작하게 누웠고, 경기 화면 상단 바(40px)·하단 캐스터 바(30px)가 캔버스 세로를 덜어내고 있었다. 엔진·밸런스는 v63과 **한 줄도 다르지 않다**(패스·슛·xG·AI·전술·완급·헤더·컷인 그대로).

### ② 바뀐 것
| 항목 | v63 | **v63b** | 근거 |
| --- | --- | --- | --- |
| `ISO.tilt` (`js/match.js`) | 0.56 | **0.80** | 피치 다이아몬드 가로:세로 **1.79 → 1.25** — 위아래로 길게 선다 |
| `ISO.fit` | 0.94 | **0.96** | 전체뷰에서 피치 세로가 캔버스 세로의 **96%**(315/328) |
| `.m-top` 높이 (`css/style.css`) | 40px | **36px** | 버튼 30px·글씨 크기 그대로, 여백만 줄임 |
| `.m-ticker` 높이 | 30px | **26px** | 중계 한 줄 20px 유지(읽힘 그대로) |
| 피치 캔버스 세로(844×390) | 320px | **328px** | 844×360 에서도 302px(헤더 34 · 캐스터 24) |
| 스타디움 최외곽 | 관중석 64 월드 | **'경기장 밖 어둠' 링 120 월드 추가** | 사선 다이아몬드가 캔버스 네 모서리까지 덮어 **배경 누출 0px** |
| 압박 존 지면 링 | 세로 반지름 `×0.62` 고정 | **`× ISO.tilt`** | 지면 원의 투영 비율과 일치 |

- **자동 재정합**: `isoCalc()` 의 `k` 하나에서 카메라 클램프·미니맵 배율·스타디움 좌표·토큰 원근(`s`)이 모두 파생되므로, `tilt` 를 바꾸면 스타디움·골대·트랙·미니맵 다이아몬드가 **같은 좌표계로 함께** 따라온다(개별 보정 없음).
- **토큰·공 크기는 그대로**: 토큰 반지름은 `SPR_H`(캔버스 세로) · 공은 화면 폭에서 나오므로 `tilt` 에 영향받지 않는다. 피치가 좁아진 만큼 선수 간 화면 간격이 줄어 보이는 게 유일한 부작용(아래 ④).
- **`meta[name="viewport"]` · HUD 버튼 터치 영역(30px) · `localStorage['ds63.view']` 키는 그대로.**

### ③ 검증 — `scripts/v63_check.py` (**로컬 53/53 PASS**, `full` 모드 6/6 추가)
- `ver` 8/8 : 제목·`?v=63&b=66` 10곳·**b=65 잔재 0**·sw 캐시 **`dot-soccer-v63b-20261202`**·프리캐시 6·manifest·DOM 로드 자원·**viewport meta 유지**
- `iso` 15/15 : tilt **0.78~0.84(실측 0.80)** · `extH/extW = tilt` · 전체뷰 네 귀퉁이 화면 안 · **피치 세로 315/328(96%)** · **가로:세로 1.25** · 가로 394/616 · 22명 전원 · 미니맵 우측 하단 · 잔디/트랙 픽셀 · **코너 4방향 × 배율 1.0/1.42/1.56 = 12샘플 전부 배경 누출 0px(자홍 센티넬)**
- `cam` 7/7 : 공 화면 중심 추적(10/10) · 실제 이동 · 화면 사각형 클램프 · 줌 1.42~1.53
- `toggle` 10/10 : HUD 58×30(상단 3px) · 즉시 전환 · `ds63.view` · 기본 뷰 미니맵 off · 22명·미니맵 복귀 · 새로고침 유지
- `render` 10/10 : 토큰 22 · 공 화면 안 · 파랑/빨강 픽셀 9002/11029 · 미니맵 282/282프레임 · 헤더 솟구침 · 오류 0
- `match` 7/7 : ×3 실루프 24초 → 시계 **38.9분** · 미니맵 1528프레임 · 22명 · 오류 0
- `layout` 12/12 : 844×390 넘침 0 · 툴바 445px 한 줄 · **헤더 36 · 캐스터 26 · 캔버스 328 · 버튼 30** · **844×360 → 34/24/302/30** · 390×844 회전 안내 · 1920×1080(캔버스 1008×567, k 4.374)
- `full` 6/6 : **×3 로 90분 완주(clock 90, 0:0)** — 61초 · 오류 0 · 점수 정상
- **스크린샷 `preview/v63/`(v63b-)**: `v63b-iso-kickoff-844x390` · `v63b-iso-full-844x390` · `v63b-iso-box-844x390` · `v63b-iso-corner-tl-844x390` · `v63b-iso-corner-br-844x390` · `v63b-iso-camera-844x390` · `v63b-iso-header-844x390` · `v63b-iso-goal-cutin-844x390` · `v63b-iso-live-844x390` · `v63b-iso-fulltime-844x390` · `v63b-flat-view-844x390` · `v63b-rotate-390x844` · `v63b-iso-844x360` · `v63b-iso-1920x1080` · 라이브 `v63b-live-play-844x390` · `v63b-live-flat-844x390` · `v63b-live-iso-full-844x390`
- **라이브 실측(`?v=63&b=66`)**: `v63_check live` **12/12 PASS** · **md5 9/9 일치**(index·data·pvp·match·bgm·game·style·sw·manifest) · 라이브 기본값이 사선 뷰 · **tilt 0.80** · 라이브 캔버스 **328 · 헤더 36 · 캐스터 26** · 라이브 코너 끝 배경 누출 **0px(센티넬)** · 시점 전환(사선→기본→사선) · 라이브 전체뷰 피치 세로 **315/328** · 콘솔 0 · pageerror 0 · 4xx 0
- **스크린샷 `preview/v63/`(v63b-)** — 위 로컬 14장 + 라이브 `v63b-live-play-844x390` · `v63b-live-flat-844x390` · `v63b-live-iso-full-844x390`

### ④ 주의 (v63b)
- **`tilt` 를 더 올리면 피치가 세로로 더 서지만 화면 가로를 덜 쓴다** — 844×390 전체뷰 기준 `tilt 0.80` → 가로 394/616(64%), `tilt 0.84` → 376/616(61%). 더 키우면 관중석이 화면 양옆을 크게 차지한다. 반대로 너무 낮추면(0.6 이하) 예전처럼 납작해진다.
- **배경 누출 계측은 센티넬 모드로 한다** — `DS.Match.qaHoleBg(true)` 가 스타디움 바닥을 자홍(#ff00ff)으로 칠하고(비네트·조명도 생략) `DS.Match.qaHoleScan()` 이 자홍 픽셀 수를 센다. 카메라 이동 뒤 `qaHoleBg(false)` 로 되돌린다. v63 의 색상 추정 방식(`#071a13` 픽셀)은 실제로는 한 번도 잡히지 않는 **빈 검사**였다 — 이번에 진짜 계측으로 교체했고, 그 결과 드러난 네 모서리 틈을 최외곽 120 월드 링으로 덮었다.
- **90분 완주 하네스는 하프타임을 넘겨야 한다** — v40 팀 토크 패널이 `DS.Match.paused` 로 시계를 세우므로, `full` 모드는 매초 `[data-act="advstart"]`(그대로 후반 시작)를 눌러 준다. 없으면 clock 이 46분에서 멈춘다.
- **`index.html` 의 `<meta name="viewport" ...>` 를 지우지 말 것** (2-31b절 — 폰에서 980px 로 축소된다).

## 2-31. v62 — 결정적 순간 완급 조절 · 헤더 경합 타격감 · 스포츠 웹툰 컷인 4종 (`?v=62&b=64`, 2026-12-01)

### ① 왜 — 유저 지시
> **"결정적인 슛이나 헤더 순간에 완급을 줘 (2~3배속일 때 휙 지나가서 아쉽다)"**
> **"헤더 경합이 묵직하지 않다 — 머리가 부딪히는 맛을 살려 줘"**
> **"골·슈퍼세이브 같은 순간에 웹툰 컷인을 넣어 줘. 단 아무 때나 뜨면 방해되니 진짜 극적인 순간만, 끌 수도 있게"**

세 가지 모두 "**중계 연출**" 축이다. 판정·밸런스 수치는 한 줄도 바꾸지 않았고(`shoot()` 의 xG·확률 계산은 그대로), 화면에 보이는 **시간 흐름·충돌감·연출 카드**만 손봤다. 그래서 62경기 밸런스 밴드는 v61과 같다.

### ② 완급 조절 — `js/match.js`
- **발동 지점**: `shoot()` 의 킥 직전 — `fin.kind === 'chip'`(v49 1:1 찬스 칩슛) → `onone` · `dist < V54.boxD(18.9)` → `box`(확률: `xg ≥ 0.16` 또는 55%) · `minute() ≥ 85` → `late`. PK는 `executeSetpiece()` 의 `sp.type === 'pk'` 분기에서 직접 호출.
- **값**: `v62Slowmo(tag, sec, k)` → `slowmo = { t: 0.5(칩·PK 0.55), t0, k: 0.35(칩 0.32 · PK 0.33) }` · **쿨다운 6초**(`v62t.slowCool`, 실제 시간으로 감소) · 이미 슬로우 중이거나 컷인 정지 중이면 무시.
- **배속 보정(핵심)**: `loop()` 에서 `spdNow = slowmo.t > 0 ? v62EffK(M.speed, slowmo.k) : M.speed` 로 계산한다. `v62EffK(s,k) = (1 + (s-1) × 0.15) × k` → ×1은 0.35 · ×2는 0.40 · ×3은 **0.455**. v61까지의 식(`M.speed × k`)은 ×3에서 1.02배(=정상 속도)라 완급이 보이지 않았다.
- **계측**: `M.v62().slow / slowTag / slowLast / slowCool / slowNow{active,t,k,speed,eff}`.

### ③ 헤더 경합 — `v62HeadClash(a, b, power)`
- 호출: `resolveContest()`(코너·프리킥 세트피스 — 공·수 둘 다) · `resolveAirCross()`(인플레이 크로스 — 수비수가 9 이내로 붙었을 때 둘 다, 아니면 공격수만).
- 두 선수에 `v62lift = {t, t0, h}` 를 심고 `setPose('jump')`. `drawPlayer()` 가 `hop -= r × sin(π × 진행도) × h` 로 **한 번 더 띄운다** — 기존 `jump` 모션 위에 얹히므로 실루엣이 명확히 떠오르고, **바닥 그림자는 `g.y` 에 그대로 남아** 체공감이 생긴다.
- 임팩트: 머리 높이(z=1.95) **화면공간 링**(`kind:'ring'`) + 잔디 충격파 링(`kind:'wave'`) + 스파크 8~12개(`fxSparks(..., z0=1.7)` — v62에서 `fxSparks` 에 6번째 인자 `z0` 를 추가) + **미세 셰이크** `kickCam(1.15 × power, 0.15~0.2)`.
- `v62lift` 는 `step()` 의 선수별 타이머 루프에서 감소하고, `kickoffPositions()` 에서 초기화된다.

### ④ 웹툰 컷인 — `assets/cutin/` + `match.js` + `game.js` + `style.css`
| 파일 | 크기 | 쓰는 순간 | 문구 |
| --- | --- | --- | --- |
| `cutin-goal-shot.webp` | 800×533 · 116KB | 결정적 슛 골 / 85분 이전 극장 슛 발사 | `🔥 GOAL!` |
| `cutin-gk-save.webp` | 800×533 · 104KB | PK 선방 · 쳐내기 · `xg ≥ 0.30` 선방 | `⚡ SUPER SAVE!` |
| `cutin-header.webp` | 800×533 · 111KB | 헤더 골 · 결정적 헤더 찬스(`xg ≥ 0.24` 발사) | `🦅 HEADER!` |
| `cutin-celebration.webp` | 800×533 · 115KB | 85분 이후 극장골 | `🏆 CELEBRATION!` |
- 4장 모두 **한국 스포츠 웹툰 화풍 · 글자/말풍선 없음 · 가로 와이드**로 통일(뒤 2장은 `images` CLI 로 생성 후 800px WebP q80). 원본 PNG(3MB)는 저장소에 넣지 않는다.
- **뜨는 순간은 결과 시점**: 골(`goal()` 끝) · 선방(`save()` 의 `setSit('save')` 직후) · 헤더/극장 슛은 **발사 시점**(`shoot()`). 발사 때 이미 카드가 떴으면 그 슛의 골/선방 카드는 생략(`v62t.suppress`).
- **겹침 방지**: 웹툰 카드가 뜨는 골에서는 `goalCutinPend = 0` 으로 **초상화 GOAL 컷인을 생략**한다(둘 다 뜨면 화면이 두 번 덮인다).
- **DOM**: `index.html` 의 `<div id="m-wcut"></div>`(z-index 62) 안에 `.wcut > .wcut-card > img + .wcut-shade + .wcut-body`. `pointerdown` 한 번으로 `hideWCut()` → **터치 스킵**. 표시 시간 1.0초(하네스는 `qaCutin(kind, ms)`).
- **ON/OFF**: 경기 상단 바에 `<button data-act="cutintoggle" id="m-cutin-on">컷인 ON</button>` — `game.js` `onAction('cutintoggle')` → `DS.Match.setCutin()` → `localStorage['ds62.cutin'] = '0'|'1'` → 다음 경기·새로고침에도 유지. OFF면 `webtoonCutin()` 이 즉시 `false`.
- **경기당 상한 18장 + 쿨다운 5초** — 골·큰 선방이 쏟아져도 화면이 카드로 덮이지 않는다.
- **시뮬을 멈추지 않는다** — 기존 `playCutin`/`goalCutin` 은 `cutinHold` 로 경기를 세우지만, 웹툰 카드는 세우지 않는다(1초짜리 카드로 ×3 배속 경기를 끊지 않기 위해).
- **sw.js**: 캐시 `dot-soccer-v62-20261201` · 프리캐시에 컷인 4장 추가.

### ⑤ 검증 — `scripts/v62_check.py` (로컬 **50/50 PASS**)
- `ver` 9/9 : index 제목·`?v=62&b=64` 10곳·v61 잔재 0 · sw 캐시/프리캐시 · manifest · DOM 로드 자원
- `assets` 9/9 : 4종 존재 · WebP · 800px · 장당 150KB 이하 · 합계 446KB · **HTTP 200 + RIFF/WEBP 바이트** · 브라우저 디코드 800×533
- `cutin` 16/16 : 4종 렌더(이미지 800px·단어·자막·효과선·터치안내) · **1초 뒤 자동 소멸 4/4** · 터치 스킵(`skip` +1) · OFF 토글(상태·localStorage·카드 안 뜸) · **새로고침 유지** · 다시 ON
- `slow` 5/5 : ×3에서 시계 진행 **1.66 → 0.27 분/초**(45% 이하) · eff 0.455 · 쿨다운 차단 · ×1 eff 0.35 · 태그별 기록
- `head` 8/8 : 인플레이 크로스 발동 · 공격수 솟구침 · **코너킥에서 공·수 둘 다 솟구침** · 셰이크 0.18 · 링/스파크 파티클
- `event` 9/9 : PK 3회 — `slowTag.pk` 3/3 · 카드(골/선방) 3/3 · **일반 골 → `goal` · 헤더 골 → `header` · 85분 이후 → `cele`** · 초상화 컷인 중복 0
- `match` 6/6 : 실제 루프 22초(×3) — 완급·헤더 발동, clock 36분, `__DS_ERRS` 0
- `layout` 6/6 : 844×390 넘침 0 · HUD 토글 상단 바 안(56×30) · 390×844 회전 안내
- `live` : 라이브 md5 전 파일 일치 · 라이브 컷인 4종 스크린샷
- **라이브 실측(`?v=62&b=64`)**: `v62_check live` **10/10 PASS** · **md5 13/13 일치**(index·data·pvp·match·bgm·game·style·sw·manifest + `assets/cutin/*.webp` 4장) · 컷인 4종 **naturalWidth 800** · HTTP 200(`image/webp`) · 콘솔 0 · pageerror 0 · 4xx 0. 실경기 ×3 두 판 — ① 46분: 박스 완급 2회(`slowTag.box`), 슈퍼세이브 컷인 1회(한현우 43') ② 39분(1:0): 결정적 슛 **골 컷인**(차도훈 22'), 헤더 경합 2회, 박스 완급 1회 · 오류 0.
- **스크린샷 `preview/v62/`**: `v62-cutin-goal-844x390` · `v62-cutin-save-844x390` · `v62-cutin-header-844x390` · `v62-cutin-cele-844x390` · `v62-cutin-off-844x390` · `v62-header-clash-844x390` · `v62-header-clash-rise-844x390` · `v62-header-clash-peak-844x390` · `v62-header-clash-closeup-844x390` · `v62-pk-cutin-0-844x390` · `v62-goal-card-844x390` · `v62-goal-header-card-844x390` · `v62-goal-late-card-844x390` · `v62-slow-3x-844x390` · `v62-liveplay-844x390` · `v62-hud-844x390` · `v62-rotate-390x844` · 라이브 `v62-live-cutin-goal/save/header/cele-844x390` · `v62-live-play-844x390`

### ⑥ 주의 (v62)
- **`fxSparks(x,y,n,color,spd,z0)` 의 6번째 인자는 선택** — 기존 호출 5개는 그대로 동작한다(z0 없으면 0.2~1.2).
- **`v62t.suppress` 는 다음 슛의 `shoot()` 이 0으로 되돌린다** — 그래서 `goal()`/`save()` 는 반드시 그 슛의 `resolveShot()` 안에서 읽어야 한다. 다른 곳에서 읽으면 지난 슛의 값이 남아 카드가 엉뚱하게 생략된다.
- **웹툰 카드의 `pointer-events`** — `.wcut` 은 `auto` 라 카드가 뜬 1초 동안 화면 탭이 "스킵"으로 소비된다(의도). HUD까지 가리므로 1초 넘게 띄우면 안 된다.
- **`#m-wcut` 은 `#m-cutin` 과 별도 호스트** — 겹쳐 쓰면 `hideCutin()` 이 웹툰 카드를 지운다.
- **`M.qaPause(on)`** 은 멈춤 오버레이(PAUSE)까지 숨기는 하네스 전용 정지다. 실제 유저 정지는 `M.pause()` 를 쓴다.
- **컷인 이미지를 바꿀 때는 800×533 WebP · 장당 150KB 이하** 를 지키고 `sw.js` 프리캐시 파일명을 함께 고친다.
- **`index.html` 의 `<meta name="viewport" ...>` 를 지우지 말 것** — 없으면 폰에서 980px 가상 뷰포트로 축소된다(2-31b절).

## 2-31b. v62 긴급 수정 — 모바일 viewport meta 누락 복구 (`?v=62&b=64` 유지, 2026-12-02)

### ① 증상과 원인
- 폰에서 라이브를 열면 **화면 전체가 작게 축소**되어 글씨·버튼이 손가락보다 작아지는 제보.
- 원인: `index.html` `<head>` 에 **`<meta name="viewport">` 가 없어서** 모바일 브라우저가 **980px 가상 뷰포트**로 레이아웃한 뒤 화면 폭에 맞춰 축소(safari/크롬 기본 동작). 실측(같은 HTML, 844×390 모바일 에뮬레이션): 메타 없음 → `innerWidth 980` · `visualViewport.scale 0.861` / 메타 있음 → `innerWidth 844` · `scale 1`.

### ② 수정 — `index.html` 한 줄
```html
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0, maximum-scale=1.0, user-scalable=no, viewport-fit=cover">
```
- `viewport-fit=cover` 는 CSS `:root --safe-b: env(safe-area-inset-bottom)` 와 짝이다(노치 기기 가로에서 하단 탭바가 홈 인디케이터를 피한다). **이 줄을 지우면 폰 화면이 다시 축소된다.**
- 버전 문자열(`?v=62&b=64`)·`sw.js` 캐시 이름·다른 코드는 그대로. `sw.js` 는 **네트워크 우선**이라 온라인이면 새 `index.html` 이 바로 반영된다(오프라인 캐시는 다음 온라인 방문에 갱신).

### ③ 검증 (2026-12-02, Chrome 159 · Playwright · 844×390 · dpr 3 · is_mobile)
- `meta[name=viewport]` **존재** · 내용 일치 · `window.innerWidth === 844` · `innerHeight === 390` · `visualViewport.scale 1` · `documentElement.scrollWidth 844`(가로 넘침 0)
- 콘솔 error **0** · `window.__DS_ERRS` **[]** · pageerror **0** · 회전 안내 `#rotate` **display:none**(가로 정상)
- 공식전 홈·클럽(유소년) 탭 스크린샷 정상(텍스트·카드가 이전 크기로 꽉 참). 스크린샷 `preview/v62/`: `v62-viewport-fix-844x390` · `v62-viewport-fix-club-844x390` · `v62-viewport-fix-youth-844x390`
- 추가 확인: 390×844 세로 → 회전 안내(`#rotate` display:flex, scale 1) · 780×360 · 915×412 가로 → 넘침 0 · 공식전 진입 후 경기 화면 정상 · 전 구간 콘솔·`__DS_ERRS` 0

## 2-30. v61 — 전용 패시브 24종 확장(골키퍼 전용 6종) · 공중볼 고도 연출 (`?v=61&b=63`, 2026-12-01)

### ① 왜 — 유저 지시
> **"꼬마일레븐 패시브가 더 다양했으면 좋겠어 골키퍼 전용도"**
> **"더 많이 골키퍼것만 약6종중 2개 골라쓰게 / 패시브도 더 다양화"**
> (키링 방 QA 피드백) **"공중볼이 뜨면 높이가 잘 안 읽힌다 — 착지 지점이 보이면 좋겠다"** → 같은 배포에 합류.

v42에서 만든 전용 패시브는 8종이었고, 골키퍼는 고를 것이 사실상 `무한 체력` 하나뿐이었다. v61은 패시브를 **24종**으로 늘리고, **골키퍼 전용 6종**을 따로 만들어 GK가 자기 자리에서 2칸을 고르게 한다. 모든 패시브는 텍스트가 아니라 **`js/match.js` 판정 수치**로 들어간다.

### ② 24종 표 — `js/data.js` `DS.PASSIVES`
`fx` 는 **Lv.1 / Lv.2 / Lv.3** 3단계(각성 단계가 강화 상한을 연다 — v42 규칙 그대로). `grp` 는 선택 모달 필터용, `gk:true` 는 골키퍼 전용.

| # | `k` | 이름 | 아이콘 | `want` | `fx` (Lv1/2/3) | 엔진 반영 지점 |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | `clutch` | 후반 승부사 | ⏱ | ST·CF·AM·LWF·RWF | `lateAcc` .03/.05/.08 · `lateXg` .02/.035/.055 | `shoot()` 70분 이후 `acc`·`xg` (v42) |
| 2 | `longshot` | 중거리 장인 | 🎯 | — | `longProb` .05/.09/.14 · `longAcc` · `longXg` | `decide()` 19m+ 슛 확률 · `shoot()` (v42) |
| 3 | `wall` | 철벽 수비 | 🛡 | CB·LB·RB·LWB·RWB·DM·CM | `def` 4/7/11 · `dribStop` .04/.07/.11 | `tryTackle()` 수비력 · `penetrate()` 돌파 억제 (v42) |
| 4 | `engine` | 무한 체력 | 🫁 | — | `stam` .07/.12/.18 | `movePlayer()` 체력 소모 (v42) |
| 5 | `freekick` | 프리킥 스페셜리스트 | 🌀 | — | `fk` .03/.055/.085 · `ck` .04/.07/.10 | `executeSetpiece()` 직접 FK (v42) |
| 6 | `maestro` | 패스 마에스트로 | 🧠 | CM·DM·AM·LB·RB·LWB·RWB | `err` .06/.10/.15 · `through` | `kickPass()` 패스 오차 (v42) |
| 7 | `poacher` | 골문 앞 여우 | 🦊 | ST·CF·AM·LWF·RWF | `boxAcc` .04/.07/.11 · `boxXg` .03/.05/.08 | `shoot()` 박스 안 마무리 (v42) |
| 8 | `captain` | 주장의 품격 | 👑 | — | `teamPress` 3/5/8 · `teamErr` .02/.035/.05 | 팀 전체 압박·패스 안정 (v42, 주장만 집계) |
| 9 | `winger` | 측면 돌파 | 💨 | LWF·RWF·LM·RM·LWB·RWB | `wing` .05/.08/.12 · `crossK` .04/.07/.10 | `dribbleSkill()` 측면/터치라인 돌파 · `kickPass()` 크로스·컷백 오차 |
| 10 | `aerial` | 공중전 지배자 | 🦅 | CB·ST·CF | `airWin` .06/.10/.15 · `headAcc` .03/.05/.08 · `headXg` .02/.04/.06 | `resolveContest()`·`resolveAirCross()` 공중볼 **후보 점수** 배율 · `shoot()` 헤더 정확도/xG |
| 11 | `gegenpress` | 게겐프레싱 | 🔥 | DM·CM·AM·ST·CF | `pressWin` .06/.10/.15 · `pressInt` .05/.08/.12 | `tryTackle()` 상대 진영(진행 0.40↑) 탈취 · 패스 차단 |
| 12 | `killpass` | 킬패스 장인 | 🗡 | AM·CM·LWF·RWF | `killPass` .06/.10/.15 | `passBall()` 스루패스 **선택 확률 +** · `kickPass()` 스루패스 오차 − |
| 13 | `intercept` | 인터셉트 달인 | 🛡 | CB·DM·LB·RB | `intc` .06/.10/.15 | `updateBall()` 패스 차단 확률 |
| 14 | `phantom` | 팬텀 드리블 | 👻 | LWF·RWF·AM·CF | `phantom` .05/.08/.12 · `foulDraw` .03/.05/.08 | `dribbleSkill()` · `doTackle()` 파울 확률(박스 안 ×2 → PK 유도) |
| 15 | `marking` | 대인 마크 | 📌 | CB·DM·LB·RB | `markDef` 3/5/8 · `markStop` .04/.07/.11 | `tryTackle()` 수비력 · `penetrate()` 내 마크가 붙은 캐리어 돌파 억제 |
| 16 | `transition` | 트랜지션 | ⚡ | CM·AM·LM·RM·LWF·RWF | `transPass` .06/.10/.15 · `transXg` .03/.05/.08 | `kickPass()` 역습 창(`counterSide`·`counterT`) 패스 오차 − · `shoot()` 역습 xG ↑ |
| 17 | `versatile` | 멀티 롤 | 🧩 | (공용) | `vers` .30/.50/.70 | `mkPlayer()` 자리 적성 페널티(오차·정확도·수비·볼 흘림·xG·GK 미스)를 비율로 완화 |
| 18 | `supersub` | 슈퍼 서브 | 🔋 | ST·CF·AM·LWF·RWF | `subSpd` .07/.11/.16 · `subFin` .04/.07/.10 | `M.substitute()` 투입 시각 기록 → 60분 이후 `movePlayer()` 속도 · `shoot()` 정확도/xG |
| 19 | `gk_spider` | 거미손 | 🕸 | **GK** | `gkSave` .06/.10/.14 · `gkSpill` .20/.30/.42 | `shoot()` 박스 안 상대 슛 xG − · `v49ParryReady()` 쳐내기(세컨드볼) 확률 − · `v49SweepDuel()` 1:1 승률 ↑ |
| 20 | `gk_sweeper` | 스위퍼 키퍼 | 🧤 | **GK** | `gkSweep` .30/.50/.75 · `gkKick` .04/.07/.10 | `v49SweepStart()` 전진 컷 확률·수비 라인 문턱 · `kickPass()` 키퍼 롱패스 오차 |
| 21 | `gk_pk` | PK 수호신 | 🥅 | **GK** | `gkPk` .15/.24/.34 | `executeSetpiece()` PK xG `×(1−gkPk)` · 직접 FK `×(1−0.6·gkPk)` |
| 22 | `gk_aerial` | 공중 장악 | ☁️ | **GK** | `gkClaim` .30/.50/.70 · `gkHeadStop` .05/.08/.12 | `v58GkClaim()` 코너·크로스 캐칭 확률 · `shoot()` 헤더 슛 xG − |
| 23 | `gk_counter` | 역습 시발점 | 🚀 | **GK** | `gkDist` .07/.11/.16 · `gkCounter` .5/.8/1.2 | `save()` 선방 직후 `play.counterSide/counterT` 개방 · `gkDistribute()` 즉시 전방 롱킥 · 키퍼 패스 오차 − |
| 24 | `gk_commander` | 최후방 조율 | 📣 | **GK** | `gkCmd` 2.5/4/6 · `gkCmdXg` .02/.035/.05 | `tryTackle()` CB·LB·RB·LWB·RWB·DM 태클 보정 · `shoot()` 박스 밖 상대 슛 xG − |

- **`DS.PASS_GROUPS` · `DS.passInGroup(ps, grp)`** — 필터 그룹 `all · gk · fw · mf · df`. `gk` 필터는 `gk:true` 6종만, 공용(`grp:['all']`)은 세 포지션 그룹 어디에나 뜬다.
- **스타터 5종**: `clutch · engine · wall · gk_spider · gk_sweeper` (`DS.PASS_STARTER`) — 골키퍼도 시작부터 2칸을 고를 수 있다.
- **연구소 해금 19종**(나머지 5종은 스타터) — 신규 14종은 `🧩3~5 · 📘2~3`(기존 5종은 4~7 그대로). 24종이 늘어도 "연구소에 막혀 아무것도 못 고르는" 상태가 되지 않게 낮췄다.

### ③ 엔진 연결 — `js/match.js`
- **`PB_ZERO`** 에 신규 계수 29개 추가(`wing · crossK · airWin · headAcc · headXg · pressWin · pressInt · killPass · intc · phantom · foulDraw · markDef · markStop · transPass · transXg · vers · subSpd · subFin · gkSave · gkSpill · gkSweep · gkKick · gkPk · gkClaim · gkHeadStop · gkDist · gkCounter · gkCmd · gkCmdXg`). `pbOf(p)` 는 **장착된 패시브 fx 를 Lv.3단계 배열에서 그대로 더한다** — 새 패시브도 자동으로 잡힌다.
- **GK 패시브는 '상대 슛 쪽'에서 읽는다**: `shoot()` 안에서 `gkE = goalkeeper(상대)` 의 `pbOf(gkE)` 를 보고 `xg *= (1 − gkSave)`(박스 안) · `(1 − gkHeadStop)`(헤더) · `(1 − gkCmdXg)`(박스 밖)를 곱한다. 기본값 0 이라 **패시브를 끼지 않은 경기는 숫자가 하나도 바뀌지 않는다**.
- **멀티 롤**은 `mkPlayer()` 에서 `aptPen`(v53 자리 적성 페널티)을 `1 + (원래값−1)×(1−vers)` 로 되돌린다 — 오차·정확도·수비·볼 흘림·xG·GK 미스가 같은 비율로 완화된다.
- **슈퍼 서브**는 `M.substitute()` 가 `newP.subbedIn = minute()` 을 남기고, 60분 이후 `movePlayer()` 속도 ×(1+subSpd) · `shoot()` 정확도/xG 가 오른다.
- **QA 계측** `M.v61()` — 경기에 뛰는 선수별 0이 아닌 계수 전부, 판정 지점 카운터(`intcBoost · pressWin · cmdTackle · airWin · throughTry · counterPass · transPass · gkCutN/gkCutSum · gkHeadN · claim · counterStart · pkCut · subSup`). `M.v61Ball()` 는 공중볼 연출 값. `M.debugSetpiece('pk', side)` 추가(PK 검증용).

### ④ UI — 패시브 선택 모달 & 전술 연구소 (`js/game.js`)
- **`passPickModal(p, slot)` → `passModalBody(p, slot)`** 로 분리하고 필터 상태(`passFilter`)를 붙였다. **모달을 열 때마다 '전체'에서 시작**한다.
- **정렬**: ① 포지션 명시 적합(`want` 에 내 포지션) → ② 공용(`want` 없음) → ③ GK 전용(비GK 선수) → ④ 부적합. 각 그룹 안에서 **해금된 것 먼저**.
- **필터 칩**: `전체 24 · GK 6 · 공격 n · 미드 n · 수비 n` (뒤의 숫자는 실제 개수 — 공용 4종이 세 그룹에 모두 들어가 14/15/10). 클릭하면 `passfilter` 액션이 시트 본문만 다시 그린다.
- **GK 전용 표시**: GK 6종에는 `GK 전용` 배지(`.pr-fit.gk`), 다른 포지션 모달에서는 행이 잠기고 상태 칸에 **`GK 선수만`**. `passset` 액션도 `ps.gk && p.pos !== 'GK'` 를 토스트로 막는다(이중 안전).
- **전술 연구소**: 22행을 `🎖 선수 전용 패시브 n/19` · `🃏 전술 효과 n/3` 두 구역 헤더로 나눴다(`.rs-head`).
- CSS: `.pfl/.pfchip/.pfchip.on/.pr-fit.gk/.rs-head` 추가(`css/style.css`).

### ⑤ 공중볼 고도 연출 — `draw()` + `ballAirLook()`
- `ballAirLook()` 한 함수가 **반지름 배율 · 그림자 확산/농도 · 착지 링**을 계산하고, 그리기와 `M.v61Ball()` 이 **같은 값**을 쓴다(검증과 화면이 어긋나지 않게).
  - 공 반지름: `baseR × (1 + min(0.45, zpx×0.008))` — 고도가 높을수록 최대 **+45%**.
  - 바닥 그림자: `spread = 1 + hiK×0.62`(최대 ×1.62 **넓게**), `alpha = 0.46 − hiK×0.30`(최소 0.13 **옅게**), 지면에 가까우면 좁고 진하게(0.46) → **착지 직전 수축·진해짐**.
  - **착지 예상 링**: `zpx > 10` 인 로빙볼에 점선 타원 + 중심점. `zpx > 14` 는 기존 높이 점선도 유지.
- 로빙 크로스(`M.qaAir`) 실측: 지면 `scale 1.00 · spread 1.00 · alpha 0.46 · ring ✗` → 정점(z≈34) `scale 1.45 · spread 1.62 · alpha 0.16 · ring ✓`.

### ⑥ 검증 — `scripts/v61_check.py`
- `data` **11/11** — 24종 · GK 6 · 필드 18 · fx 3단계 · `want[GK]` · 기존 8종 유지 · 스타터 5 · 연구소 19 · 신규 비용 ≤🧩5 · 필터 그룹 · GK 필터 6종.
- `ui` **11/11** — GK 모달 24행 · 칩 5개(GK 6) · **GK 선수는 거미손이 1행** · GK 전용 배지 6 · GK 필터 6행 · **GK가 2종 장착** · 필드 모달 24행(적합 우선) · 필드에서 GK 6행 잠금(`GK 선수만`) · 공격 필터에 GK 행 0 · 연구소 구역 헤더 22행.
- `engine` **3/3** — 24종을 한 번씩 장착해 **각각 90분 완주** · 전부 `pbOf` 계수에 잡힘(누락 0) · 전부 fx 1개 이상 계산.
- `hooks` **8/8** — 11명이 패시브를 낀 4경기: `intcBoost · pressWin · cmdTackle · airWin · throughTry · transPass · counterPass · counterStart` 전부 0 초과.
- `gkfx` **9/9** — 거미손 Lv.3 **박스 안 상대 슛마다 xG ×0.86**(평균 컷 0.140 정확 · 장착 전 0회) · PK 수호신 **PK 3회 중 3회 컷** · 공중 장악 **캐칭 판정이 걸린 상황마다 보정**(claim = 상황 수) · 헤더 슛 xG ×0.88.
- `supersub` **3/3** · `air` **6/6** · `layout` **3/3**(844×390 · 915×412 모달 24행 넘침 0 · 390×844 회전 안내) · `balance` **4/4** · **전체 콘솔/pageerror 0**. 합계 **59/59**(404 은 스파스 체크아웃의 미포함 에셋).
- **밸런스 A/B(각 12경기 × 3회)** — v60 `1.33 / 1.92 / 2.08`(평균 1.78) vs v61 `1.92 / 1.33 / 2.33`(평균 1.86) · 슈팅 9.3~11.9 vs 10.1~10.8 → **동일 대역**(패시브 미장착 기본 상태는 숫자가 바뀌지 않는다).
- **라이브 검증(`?v=61&b=63`, `v61_check live`)** — **16/16** · **md5 9/9 일치**(index·data·pvp·match·bgm·game·style·sw·manifest) · 타이틀 `v61` · 라이브 패시브 24종(GK 6) · **라이브 엔진이 GK 패시브를 읽는다**(`gkSave 0.14 · gkSpill 0.42 · gkClaim 0.7` · `gkHeadStop 0.12`) · 라이브 경기 **90분 완주** · 라이브 모달 24행·GK 배지 6 · 콘솔 0 · pageerror 0.
- **스크린샷 `preview/v61/`**: `v61-passive-gk-all-844x390` · `v61-passive-gk-filter-844x390` · `v61-passive-gk-equipped-844x390` · `v61-passive-field-all-844x390` · `v61-passive-field-fw-844x390` · `v61-gk-player-844x390` · `v61-research-lab-844x390` · `v61-air-ground` · `v61-air-apex` · `v61-air-landing` · `v61-layout-passive-844x390/915x412` · `v61-rotate` · `v61-match` · 라이브 `v61-live-*`.

### ⑦ 옛 세이브 호환
- 세이브의 `p.pass` 는 `{k, lv}` 배열 그대로 — `ensureV42Player()` 가 `DS.passiveOf(k)` 로 검사하므로 **24종으로 늘어도 기존 세이브는 그대로 읽힌다**(없는 키만 null 처리).
- 이미 `wall·clutch` 등을 낀 필드 선수는 그대로 유지되고, 골키퍼가 새 GK 패시브를 얻으려면 모달에서 직접 고르면 된다(스타터 2종은 즉시 가능).

## 2-29. v60 — 감독 전술 3축 · 포메이션 세분화 42종 · 100시즌 장기 순환 (`?v=60&b=62`, 2026-12-01)

### ① 왜 — 유저 지시
> **"이 게임은 내가 감독이 되는거니까.. 감독의 능력치를 다 동등하게 하고 포메이션만 세분화 해서 442 전술을 쓰는 감독들중 압박을 하느냐 아니면 역습을 쓰느냐 주 공격루트 이런걸로 차이점을 두고 거기에 좋은 선수들 전략카드 조합으로 게임을 해가면 어떨까?"**
> **"442도 st.2 cm.2 dm.2 cb.2 lb.1 rb.1 이렇게랑 st.2 am.2 dm.2 cb.2 wlb.1 wrb.1 이렇게 세분화"**
> **"442 뿐만이 아니라 모든 포메이션에 특화"**

v59까지 감독은 등급이 높을수록 특기 수치가 컸다(동 3 · 은 4 · 금 6 · 레전드 8). 그래서 레전드 감독을 사면 전술을 바꾸지 않아도 이기는 구조였고, 정작 **전술 철학은 이름표**에 가까웠다. v60은 감독을 **"능력치 카드"에서 "전술 카드"로** 바꾼다.

### ② 감독 능력치 동등화 — `js/data.js`
- **특기 2종 × 3 = 총 6점**으로 50명 전원 동일(`DS.MGR_TRAIT_PT = 3`, `MGR_TRAIT_N = 2`). 특기가 1개뿐이던 감독은 철학에 맞는 두 번째 특기를 붙였다(`MGR_PARTNER`). 원본 특기는 `m.rawTraits` 에 보관.
- **육성 배율도 동일** — `DS.MGR_EXP_MULT = 1.12` · `DS.MGR_YOUTH_MULT = 1.28`. 남는 차이는 **육성 유형**(어떤 능력치가 오르는가) 하나.
- 등급(동/은/금/레전드)은 **경력·명성 표시**로만 남는다. 감독실에 `모든 감독의 능력치는 동등합니다 — 등급(동·은·금·레전드)은 경력 표시이고, 차이는 이 3축뿐입니다.` 안내를 고정 표기.
- 마이팀/클럽 감독 스트립에서는 **특기 태그를 감췄다**(전원 +3이라 정보가 없음). 3축 칩이 그 자리를 대신한다.

### ③ 전술 3축 — `DS.PRESS_STYLES` · `DS.ATTACK_ROUTES` · `DS.MGR_SHAPES` · `DS.mgrAxes(m)`
| 축 | 값 | 엔진에 들어가는 것 |
| --- | --- | --- |
| ② 수비/압박 | `press` 전방 압박(+11) · `counter` 선수비 후역습(-10) · `possession` 점유 조르기(+2) · `direct` 직선 롱볼(-2) | 압박 지표(=압박 인원·반경) · 수비 라인 높이(±5) · 두 줄 블록 간격 · 태클 판정 · 체력 소모 |
| ③ 주 공격 루트 | `center` 중앙 2:1 · `wing` 측면 크로스 · `half` 하프스페이스 · `target` 타겟맨 | `throughBias` · `crossBias` · `longBias` · `shortBias` · `width` · `fwStay` · 슈팅 성향 |
| ① 변형 대형 | `flat` 측면 플랫 · `diamond` 좁은 다이아 · `narrow` 좁은 블록 · `wide` 넓은 대형 · `high` 하이 라인 · `low` 로우 블록 · `two` 두 줄 간격 · `box` 박스 미드필더 | 폭 · 블록 간격 · 라인 높이 |
- **`DS.applyAxes(style, axes)`** 가 전술 철학(TACTIC_STYLES) 위에 3축을 얹어 새 style 객체를 만든다.
- `js/match.js` 의 **`styleOf(side)` 한 곳**만 이 병합을 거치므로 `lineYOf`(수비 라인) · `pressConfig`(압박 인원/반경) · `bankYOf`(두 줄 블록) · `passBall`(숏/롱/스루/크로스 선택) · `decide`(슈팅) 가 전부 따라온다. **우리 감독(`cfg.homeAxes`)과 상대 AI 감독(`cfg.awayAxes`) 모두 같은 경로**다.
- **추천 롤 시너지** — 3축에서 자동으로 뽑은 추천 롤(예: 점유·중앙 → 레지스타·폴스나인·메짤라)을 선발이 쓰면 태클 +0.9/명 · 슈팅 xG ×1.008/명(최대 3명).
- **추천 카드 시너지** — 덱에 추천 카드(예: 점유·중앙 → 티키타카)를 넣으면 그 카드의 **지속시간 +18%**.

### ④ 포메이션 세분화 42종 — 14가족 × (원형 + `-D` + `-W`)
- 호진님 지정 2종이 그대로 들어갔다.
  - **`4-4-2D` 더블DM**: `GK · LB · CB · CB · RB · DM · DM · CM · CM · ST · ST` → `ST2 · CM2 · DM2 · CB2 · LB · RB`
  - **`4-4-2W` 윙백·AM**: `GK · CB · CB · LWB · RWB · DM · DM · AM · AM · ST · ST` → `ST2 · AM2 · DM2 · CB2 · LWB · RWB`
- 나머지 13가족도 같은 규칙으로 2종씩: `4-3-3`(정통 1DM·2CM·윙어 / 2AM·윙백) · `4-2-3-1`(더블DM·2CM / 윙백·3AM) · `3-5-2`(더블DM·CF / 윙백·2ST) · `5-3-2`(풀백·더블DM / 윙백·공미) · `4-1-4-1`(더블 피벗 / 윙백·2AM) · `4-2-2-2` · `3-4-2-1` · `4-2-4` · `3-2-4-1` · `3-4-1-2` · `4-1-3-2` · `5-2-2-1` · `3-3-1-3`.
- 좌표는 `v60Slots(spec)` 이 포지션 코드 배열에서 자동 배치(3 CB는 26·50·74, 같은 포지션은 좌우 대칭). 지표는 가족 지표에서 변형 성향만큼 이동(`-D` press-5/line-4/width-3/tempo-3, `-W` +4/+3/+4/+4).
- `DS.familyOf(key)` · `DS.variantsOf(fam)` · `DS.formationLineup(key)`(11명 구성을 `ST2 · CM2 · DM2 · CB2 · LB · RB` 로) · `DS.formationCounts(key)` · `DS.variantFor(fam, axes)`.
- **50명 감독 전원이 3축에 맞는 변형을 주 포메이션으로 갖는다** — 압박/직선형은 `-W`, 역습/점유형은 `-D`. 두 번째 포메이션(alt)은 원래 가족을 유지하되 반대 성향 변형. 그래서 같은 4-4-2 감독 6명이 `4-4-2D`(m01 김두식 · m32 배영달 · m33 구본재) / `4-4-2W`(m08 임복순 · m18 석민관 · m39 오현우) 로 갈린다.
- 화면: 마이팀 포메이션 카드가 **가족 칩 8개 → 선택한 가족의 변형 칩 3개(원형·수비형·공격형, 각 칩에 11명 구성)** → `4-4-2D ST2 · CM2 · DM2 · CB2 · LB · RB` 구성 줄 + 특화 설명. 감독실 히어로에도 `고유 포메이션 4-4-2 더블DM · 11명 구성 …` 이 붙는다.

### ⑤ 100시즌 장기 순환 — `js/game.js` `S.long`
전부 `S.long` 한 객체(연대기 100줄 · TOP10)로 저장해 용량을 가볍게 유지한다. 옛 세이브는 `ensureLong()` 이 보정하고, **계약은 '지금 시즌부터 3년'** 으로 잡아 진행 중인 판을 끊지 않는다.
1. **AI 동반 성장 · 생태계** (`lgAIGrow`) — 전 구단 +1, 우리 리그 상위 8팀은 +1 더(상향 평준화, 1부·우승 누적·전력차·무패 학살에 연동). 매 시즌 **신흥 강호**(+2~3) 와 **세대교체 실패**(-2) 한 팀, **AI 원더키드**(이름·포지션·OVR 60~96) 1명을 생성해 홈 `리그 생태계` 카드에 보여 준다.
2. **세계 클럽 월드컵** (`lgCwcInit/Next/Apply`) — 대륙 챔피언스 **우승 또는 결승 진출** 시 다음 시즌 해금. 유럽·남미·아프리카·북중미 7팀 + 우리 = 8팀 8강 단판(게이트 12·20·30R), 상금 9,000/16,000/32,000 + 우승 48,000 · 명성 110 · 팬 900. 홈에 전용 남색 카드, 대진표 모달, 우승 트로피.
3. **특수 룰 시즌** (`lgRuleStart/Pick/Match/Settle`) — **5시즌마다**(10시즌은 보상 ×1.6) 테마 룰 2개 중 선택. `u21` U-21 3명 선발 / `veteran` 30세 이상 2명 / `academy` 아카데미 출신 2명. **지킬 수 있는 룰을 먼저 제시**하고(지금 선수단으로 충족 가능한 것 우선), 위반하면 그 경기 **xG -8% · 패스 오차 +5%**, 준수율 60% 이상이면 결산에서 최대 18,000×1.6 + 명성 48 + 조각 3 + 코어 1.
4. **영구 결번 · 레전드 동상** (`lgLegacyScan`) — 통산 100경기 또는 5시즌 이상 레전드가 은퇴(`doRetire`)하거나 팀을 떠나면 등번호 **영구 결번** + 동상. 결번 1명당 **훈련·사기·유소년 +1%**(최대 +5%)가 구단에 영구 적용(`lgBuffMult` → 특훈 EXP · 시즌 시작 사기).
5. **100시즌 기록실** (`lgSeasonRecord/RecordsUpdate`) — 시즌마다 연대기(순위·우승·득점왕·원더키드) 1줄(최대 100), 통산 득점·도움·출전 TOP10. 클럽 > **기록·성장** 탭의 `100시즌 기록실` 카드 + 영구 결번 카드 + 감독 챕터.
6. **감독 3년 계약 · 이적 오퍼** (`lgContractCheck/lgOfferList/lgAcceptOffer`) — 만료 시 ① 재계약(3년 연장 + 보너스) ② **2부 몰락 명문 재건** ③ **1부 새 전술 도전** 중 선택. 이적하면 구단명·엠블럼·유니폼·리그가 바뀌고 **챕터 +1**(대진표 38라운드 재편) — 선수단·명성·연대기는 그대로.

### ⑥ 검증 (`scripts/v60_check.py`, `?v=60&b=62`)
`python3 scripts/v60_check.py preview/v60 all` → **121/121 PASS**
- `axes` 23 — 특기 총합 6(등급별 동일) · 육성 배율 동일 · 4 압박/4 루트/8 대형 · 50명 유효 · 4-4-2 감독 6명이 3축·변형으로 갈림 · applyAxes 수치(압박 +21, 라인 +22, 블록 +7, 크로스/롱/스루 방향)
- `ui` 13 — 마이팀 스트립 3칩(감독 교체 시 바뀜) · 클럽 추천 롤/카드 · 감독실 3축 카드 3장 + 동등 안내 + 넘침 0
- `formation` 26 — 42종·변형 28종·GK 1 포함 11명 · 가족마다 구성 3종이 다름 · **4-4-2D/W 지정 구성 일치** · 감독 50명 전원 변형 배치 · 마이팀 가족 칩 8 + 변형 3칩(11명 구성 표기) · 4-4-2W 적용 시 전술판 LWB·RWB
- `engine` 13 — 같은 대진에서 **수비 라인 y 64.68(압박/하이) vs 86.68(역습/로우)** · 압박 반경 23.85 vs 20.7 · 블록 15.6 vs 8.6 · crossBias/longBias 방향 · 스루패스 비중 · 추천 롤/카드 시너지(카드 지속 24초 = 20×1.18)
- `season` 18 — 12시즌 연속 진행 · 연대기 · 매 시즌 원더키드/신흥 강호 · S5 룰 시즌 · S10 마일스톤(×1.6) · 룰 위반→준수 전환 · 결산 보상 28,800 · 위반 시 엔진 패널티
- `cwc` 8 / `legacy` 5 / `contract` 9 / `record` 6 / `layout` 8 / `balance` 5 — 클럽 월드컵 3라운드 우승, 결번 +1%, 오퍼 3장·이적 새 챕터, 기록실 연대기·TOP, 844×390·915×412 넘침 0, 12경기 **1.4~2.2골**
- **기존 회귀**: `v59_check` **59/59** · `v58_check` **70/70**
- **라이브 검증(`?v=60&b=62`, `v60_check live`)** — **23/23 PASS**: md5 **9/9 일치**(index · data · pvp · match · bgm · game · style · sw · manifest) · 타이틀 `꼬마일레븐 FC v60 — 감독 전술 3축 · 100시즌 장기 순환` · 라이브 특기 총합 `[6]` · 3축 `press/wing/high` · **포메이션 42종 · 변형 28종 · 감독 50명 전원 변형 배치** · `4-4-2D` `ST2 · CM2 · DM2 · CB2 · LB · RB` / `4-4-2W` `ST2 · AM2 · DM2 · CB2 · LWB · RWB` · 마이팀 가족 8 + 변형 3칩 · 감독실 3축 카드 · 기록실 · 콘솔 0
- **스크린샷 `preview/v60/`**: `v60-form-442d`(수비형 4-4-2) · `v60-form-442w`(공격형 4-4-2) · `v60-form-352d`(3-5-2 더블DM) · `v60-live-form`(라이브) · `v60-live-mgrroom` · `v60-live-record` · `v60-mgrroom` · `v60-mgrroom-formation` · `v60-squad` · `v60-squad-m03` · `v60-cwc` · `v60-cwc-champion` · `v60-contract-offer` · `v60-legacy` · `v60-record` · `v60-home-season` · `v60-layout-844x390` · `v60-layout-915x412` · `v60-match` · `v60-rotate`

## 2-28. v59 — 1군 포지션 변경 비용 등급별 차등 (`?v=59&b=61`, 2026-12-01)

### ① 왜 — 유저 지시
> **"포지션 변경 비용을 등급별로 다르게 — 동 2,500 · 은 4,000 · 금 6,000 · 레전드 9,000."**

v51에서 포지션 변경을 넣을 때는 **모든 선수 5,000원 한 값**이었다. 그래서 동 등급(잠재 68~78)을 옮기는 데도 레전드(88~94)를 옮기는 데도 같은 돈이 들어, 초반에 동·은 선수를 정리하는 비용이 과하고 레전드를 원하는 자리로 돌리는 값은 싸게 느껴졌다. 등급이 곧 선수 가치(잠재·성장 곡선·초상화 등급)인 게임이라, **옮기는 값도 등급을 따라가게** 맞췄다.

### ② 바뀐 값 — `js/data.js`
| 등급 | 잠재 구간 | 포지션 변경 1회 |
| --- | --- | --- |
| 동 (dong) | 68~78 | **2,500원** |
| 은 (eun) | 75~84 | **4,000원** |
| 금 (geum) | 82~88 | **6,000원** |
| 레전드 (legend) | 88~94 | **9,000원** |
| 등급 없음·옛 세이브 | — | **5,000원**(`DS.POS_CHANGE_COST` fallback) |

```js
DS.POS_CHANGE_COSTS = { dong: 2500, eun: 4000, geum: 6000, legend: 9000 };
DS.POS_CHANGE_COST  = 5000;          // v51 값 — fallback
DS.posChangeCostFor = function (p) {  // p.rarity 로 비용 반환
  var c = DS.POS_CHANGE_COSTS, k = p && p.rarity, v = c ? c[k] : null;
  if (typeof v === 'number' && v > 0) { return v; }
  return DS.POS_CHANGE_COST || 5000;
};
```

### ③ 구현 — `js/game.js`
- **`posChangeCost(p)`** — 이제 선수를 받아 `DS.posChangeCostFor(p)` 를 돌려준다. 호출부(`posState` · `posBtnLabel` · `posNoteHTML` · `posChangeHTML` · `doPosChange`)가 전부 **그 선수**를 넘긴다 → 표시·판정·차감이 한 값을 쓴다.
- **`posCostTableHTML(p)`** (신규) — `DS.RARITY_ORDER` 를 돌며 `동 2,500 · 은 4,000 · 금 6,000 · 레전드 9,000` 칩 4칸을 그리고, `p.rarity` 칸에만 `.on`(초록)을 준다.
- **상세창 헤더** — `POSITION 🔄 포지션 변경 · 2,500원 (동 등급)` (v58까지는 `· 5,000원` 고정).
- **버튼** — `2,500원으로 CM 변경` / 금화가 모자라면 `금화 부족 · 9,000원 필요` + `disabled`. 안내문도 `이 변경은 9,000원(레전드 등급), 보유 7,200.` 로 등급을 같이 말한다.
- **차감·토스트** — `S.money < cost` 판정과 `S.money -= cost` 가 같은 `cost`, 토스트는 `이름 포지션 변경: CB → DM (-9,000원)`.
- **초보 도감(스쿼드 탭)** — `포지션 변경 비용은 등급별` 행 추가: "1군 선수 상세창의 🔄 포지션 변경에서 바꿉니다. 등급이 높을수록 비싸고(동 2,500 · 은 4,000 · 금 6,000 · 레전드 9,000원), 바꾸면 새 포지션 적성 9 · 기존 적성은 7 이상 유지 …".
- **QA 훅** — `DS.game.posChangeCost(p | id)` (선수 또는 id) · `DS.game.posChangeCosts()`(비용표).
- **CSS** — `.pc-costs` / `.pc-cost`(+`.on`) 한 줄 4칸(9px·8px, 844×390·915×412 모두 **한 줄**).

### ④ 그대로 둔 것
- **GK 잠금(v58)** — GK는 포지션 변경 불가(칩 0 · 비용표 0 · `골키퍼는 포지션을 변경할 수 없습니다`), 필드 칩 12종, 필드→GK 차단.
- **변경 규칙** — 새 포지션 적성 9 · 기존 적성 7 이상 유지 · 롤/플레이 타입/세부 능력치 재계산 · `posLog` 기록 · 진화 상승치 교체(v57).
- **세부 능력치 7종/6종(v58) · 경기 엔진 · 밸런스** — 손대지 않았다(12경기 2.0~2.3골).

### ⑤ 검증 (`scripts/v59_check.py`, `?v=59&b=61`)
`python3 scripts/v59_check.py preview/v59 all` → **59/59 PASS**
- `costs` **8/8**: 비용표 4값 · `posChangeCostFor` 등급별 · 모르는 등급/선수 없음/등급 없음 **5,000 fallback** · QA 훅 · 단조 증가
- `modal` **22/22**: 동·은·금·레전드 각각 헤더 금액(2,500 / 4,000 / 6,000 / 9,000) · 비용표 4칸 값 · 내 등급 강조 1칸 · 칩 12종 · 버튼 금액 문구 / 금화 부족 비활성 + 등급 안내 · GK 잠금 유지
- `charge` **14/14**: 실제 차감 **2,500 / 4,000 / 6,000 / 9,000**(50,000 → 47,500 / 46,000 / 44,000 / 41,000) · 적성 9 · `posLog` · 토스트 금액 · 보유 3,000에서 **레전드 차단·금화 불변** vs **동 허용(2,500) → 500**
- `guide` 2/2 · `regress` 3/3(필드 7종/GK 6종 · GK↔필드 차단) · `layout` 5/5(844×390·915×412 비용표 한 줄 · 넘침 0 · 390×844 회전 안내) · `balance` 4/4(12경기 **2.0~2.3골**(반복 실행) · 슛 11~12 · 0:0 0~2/12) · `console` 0
- **v58 회귀** `python3 scripts/v58_check.py … all` → **70/70 PASS**. v58 하네스의 단언 하나(`비용 5,000원 차감`)는 v59 규칙에 맞춰 **"등급별 비용 차감(동 2,500 ~ 레전드 9,000)"** 으로 교체했다(그 표본 CB는 은 등급이라 실제 4,000 차감 — 값이 아니라 하네스가 5,000을 박아 둔 것이었다).
- **스크린샷 `preview/v59/`**: `v59-poschg-dong`(2,500 강조) · `v59-poschg-eun`(4,000) · `v59-poschg-geum`(6,000) · `v59-poschg-legend`(9,000) · `v59-poschg-poor-legend`(금화 부족) · `v59-poschg-gk-lock` · `v59-poschg-915x412` · `v59-guide-poscost` · `v59-home` · `v59-squad` · `v59-match` · `v59-rotate` · `v59-live-legend`(라이브)
- **라이브 검증(`?v=59&b=61`, `v59_check live`)** — 커밋 **`7a6ec44`** → **md5 8/8 일치**(index · data · pvp · match · bgm · game · style · sw) · 타이틀 `꼬마일레븐 FC v59 — 포지션 변경 비용 등급별 차등` · 라이브 `DS.POS_CHANGE_COSTS` `{동 2500 · 은 4000 · 금 6000 · 레전드 9000}` · 동 2,500 / 은 4,000 / 레전드 9,000 훅 값 · 레전드 상세창 `🔄 포지션 변경 · 9,000원 (레전드 등급)` + 비용표 4칸 + 레전드 칸 강조 + 넘침 0 · 콘솔/pageerror/4xx **0**

## 2-27. v58 — 골키퍼 전용 6대 세부 능력치 · 필드 선수 GK 능력 제거 · 1군 포지션 변경 필드 전용 (`?v=58&b=60`, 2026-12-01)

### ① 왜 — 유저 지시
> **"골키퍼 부부는 아예 따로 빼서 능력치 세분화, 일반 선수들한테 GK 능력 없애고."**
> 시안 확인 후 — **"시안대로 진행하되, 1군 포지션 변경은 필드 포지션끼리만 가능하게 해 주세요."**

v57까지는 필드 선수에게도 `gk`(GK 선방) 세부 스탯이 8종 중 하나로 붙어 있었고(값 8~40 = 사실상 장식), 반대로 골키퍼는 `GK 선방` **1줄**에 결정력·드리블·크로스가 그대로 나왔다. 골키퍼가 실제로 하는 일(선방·공중볼·배급·1:1)이 1개 숫자로 뭉개져 있어, GK를 키우거나 사도 무엇이 좋아지는지 알 수 없었다.

### ② 필드 선수에서 GK 능력 제거 — `js/data.js` `DS.SUBSTATS` (7종)

| | v57 | **v58** |
| --- | --- | --- |
| 필드 세부 능력치 | 8종 (`gk` GK 선방 포함) | **7종** — 스피드(`spd`) · 체력·몸싸움(`phy`) · 결정력(`fin`) · 패스·시야(`pas`) · 드리블(`drb`) · 크로스(`cro`) · 수비·태클(`def`) |
| `DS.subStats(p)` 필드 결과 | `gk` 키 있음(8~40) | **`gk` 키 없음** (옛 세이브에 남은 `p.subB.gk` 도 무시) |
| 적성도 미니맵 `aptMap()` | 15칸(GK 포함) | **14칸 — GK 칸 제거** (필드 선수에게 GK 능력이 없다) |
| 상세창 STATS 밴드 | `세부 능력치 8종` | **`세부 능력치 7종`** |
| 이적시장 카드 `subStatLine()` | 8칩 | **7칩** |
| 레벨업 주 스탯(`DS.keySubOf`) | 포지션별(`gk` 포함) | 필드는 그대로(CM `pas` 등) |

- GK 자리에 필드 선수를 억지로 세우는 경우의 **큰 페널티(v53 자리 적성 `gk.aptPen.saveMiss`)는 그대로** 남긴다(“GK 칸을 안 그린다”는 표시 문제이고, 경기 페널티는 유지).
- 유소년 화면의 스카우트 포지션 칩(`DS.POS_LIST`, 13종)은 **그대로** — 유소년은 GK 유망주를 뽑을 수 있어야 한다. 1군 포지션 변경만 필드 전용이다(아래 ④).

### ③ 골키퍼 전용 6대 세부 능력치 — `DS.GK_SUBSTATS`

| 키 | 이름 | 약칭 | 결정 계산식(20~99) | 경기에서 하는 일 |
| --- | --- | --- | --- | --- |
| `ref` | 반사신경 | 반 | `26 + t·5.4 + s·2.0 + (tough−5)·0.8` | 근거리·박스 안 슛의 xG 를 깎는다(최대 ±10%) |
| `han` | 핸들링 | 핸 | `28 + p·4.6 + t·2.2 + (stamina−5)·0.6` | 쳐내기(세컨드볼) 확률을 낮춘다 — 잡을 공은 잡는다 |
| `aer` | 공중볼 | 공 | `24 + p·3.4 + tough·2.0 + (신장−180)·0.35` | 코너·크로스에 나와 **캐칭/펀칭** |
| `pos` | 위치선정 | 위 | `24 + t·4.4 + p·2.2 + (tough−5)·1.0` | 중거리 슛 xG 를 깎는다(최대 ±13%) |
| `kck` | 킥·배급 | 킥 | `22 + p·5.0 + t·1.6 + (set.ck−5)·1.4` | 골킥·키퍼 패스 오차를 줄인다(역습 연결) |
| `one` | 1:1 저지 | 일 | `22 + s·5.2 + tough·1.8 + (stamina−5)·0.8` | 스위퍼 키퍼 1:1 승률 |

- `DS.subStatList(p)` — GK면 `GK_SUBSTATS`, 필드면 `SUBSTATS`. 화면은 전부 이 함수를 쓴다.
- `DS.subStats(p)` 가 `pos === 'GK'` 이면 **6키만** 돌려준다(필드 키 `fin·drb·cro` 없음). 캐시 키에 **신장(`p.height`)** 을 추가했다(공중볼이 신장을 읽는다).
- **보너스 매핑** — 옛 세이브·롤 상승치가 GK 키로 옮겨진다.
  - `p.subB`(레벨업·마일스톤): `gk → ref`, `pas → kck`, `def → pos`, `phy/cro → aer`, `drb/spd → one`, `fin → ref`
  - `p.roleBonus`(롤 진화): 스위퍼 `{def:4, pas:8, gk:6}` → **위치선정 +4 · 킥·배급 +8 · 반사신경 +6** (`atk` 는 `statSheet` 담당이라 여기서 더하지 않음)
  - `DS.keySubOf(GK)` = **`ref`** → 레벨업 주 스탯·`nextLevelReward` 문구가 "반사신경 +1~2"로 나온다. `DS.ROLE_GAIN_LABEL.gk` 도 **'반사신경'** 으로 바꿨다(진화 모달은 `gainLabelFor(p, key, …)` 로 GK만 위치선정/킥·배급/반사신경 표기).

### ④ 1군 포지션 변경은 필드끼리만 — `js/game.js`

| 위치 | v57 | **v58** |
| --- | --- | --- |
| 칩 목록 `posChangeHTML()` | `DS.POS_ORDER` 13종(GK 포함) | **`fieldPosList()` 12종 — GK 제외** |
| GK 선수 상세창 | 13칩으로 GK↔필드 자유 변경 | **칩 없이 잠금 안내** — `🧤 골키퍼는 포지션을 변경할 수 없습니다 · 필드 포지션끼리만 바꿀 수 있습니다` |
| 실행 `doPosChange()` | 제한 없음 | **GK 선수 또는 `newPos === 'GK'` → 토스트로 차단**(금화·포지션 불변) |
| GK 상세창 적성도 | 15칸 미니맵 | **`gkPosHTML()` 배지** — `🧤 골키퍼 전담 · 필드 포지션 변경 불가` + 6종 칩 |

- `POS_CHANGE_LOCK` 상수 한 곳의 문구를 토스트·잠금 박스·버튼 라벨(`posState().lock`)이 같이 쓴다.
- **v51의 `GK ↔ 필드 전환 허용` 규칙은 v58에서 폐기**됐다(호진님 확정). 옛 하네스 `scripts/v51_check.py` 의 `gk`·`pay`(13칩) 모드는 ds-v55 에서 돌리면 실패하는 것이 정상이다 — 현재 규칙은 `v58_check.py poschange`(8/8) 다.
- 적성도 미니맵(`aptMap`)은 GK 선수에게는 쓰지 않고, 필드 선수에게는 GK 칸을 그리지 않는다.

### ⑤ 경기 엔진 연결 — `js/match.js` (6종이 실제 판정에)

| 능력치 | 붙은 곳 | 방식 |
| --- | --- | --- |
| `ref` 반사신경 | `shoot()` — xG 계산 | 근거리(<`V54.spotD` 12.6) ×1.0 · 박스 안(<`V54.boxD` 18.9) ×0.55 가중으로 `xg *= 1 − (refK−1)·0.85·w` |
| `pos` 위치선정 | `shoot()` — xG 계산 | 박스 밖(≥18.9) 슛 `xg *= 1 − (posK−1)·1.0` |
| `han` 핸들링 | `v49ParryReady()` | `V49.parry` × `1 − (hanK−1)·2.2` (클램프 0.05~0.46) — 높으면 쳐내지 않고 잡는다 |
| `aer` 공중볼 | `v58GkClaim()` ← `resolveContest()`(코너·프리킥) · `resolveAirCross()`(인플레이 크로스) | 성공 시 **캐칭**(`giveBall`, 세컨볼 없음) 또는 **펀칭**(`v49LiveRebound` → 세컨볼 싸움). 잡을지는 `han` 이 가른다 |
| `kck` 킥·배급 | `kickPass()` | GK 는 `pas` 대신 `kck` 로 오차 계산(`err *= 2 − subK(kck)`) |
| `one` 1:1 저지 | `v49SweepDuel()` | `gkP += (oneK−1)·0.55` (클램프 0.16~0.74) — 스위퍼 키퍼가 이길 확률 |

- 계측 `M.v58()` — `ref/pos/han/aer/one/kck` 적용 횟수·평균 배율, 공중볼 캐칭/펀칭 수, 양 팀 GK 6종. `blankV58()` 로 `M.start` 마다 초기화(누적 없음).
- 실측(6경기 합산): ref 32회·평균 ×0.99 / pos 14회·×0.99 / han 15회·×0.93 / kck 72회·×0.98 / 공중볼 시도 17회. **엘리트 GK(s·t·p 9) vs 약체 GK(2)**: 반사신경 ×0.961 vs 0.996 · 위치선정 ×0.947 vs 1.006 · 핸들링 ×0.877 vs 1.007 · 킥·배급 ×0.953 vs 1.003 → 방향이 전부 기대대로.
- **밸런스**: 20경기 합계 **2.04골**(0:0 2/20 · 슈팅 7.3:4.5) — v57 대역(1.4~3.2) 안. GK 능력치를 1로 중립화한 대조군(14경기) 1.43골과 비교해 골 폭증은 없다.

### ⑥ 화면·CSS
- `subStatHTML()` — 목록을 `DS.subStatList(p)` 로 받아 **2열**로 나눈다(7종 4/3, 6종 3/3). 하단 풀이 줄은 목록에서 자동 생성(필드 `속 스피드 · …` / GK `반 반사신경 · …`).
- `gkPosHTML()` + CSS `.gk-role` `.gk-ico` `.gk-tx` `.gk-chips` `.gk-chip` `.gk-badge` · `.pc-box.locked` `.pc-lock` · `.msub.gk`.
- 이적시장 GK 카드는 `.msub.gk`(금빛 칩)로 필드 카드와 한눈에 구분된다.

### ⑦ 검증 — `scripts/v58_check.py` (77/77 PASS)
`python3 scripts/v58_check.py preview/v58 [all|field|gk|engine|poschange|oldsave|market|layout|balance|live]`
- `field` 13 · `gk` 17 · `engine` 15 · `poschange` 8 · `oldsave` 7 · `market` 6 · `layout` 6 · `balance` 5 · live
- 기존 회귀: `v57_check` roles 8/8 · modal 15/15 · evolve 8/8 · persist 6/6 · pump 7/7 · oldsave 5/5 · layout 12/12 · balance 6/6 — 전부 PASS.
- 844×390 상세창 가로 넘침 0 · 915×412 넘침 0 · 390×844 회전 안내 · 콘솔 에러 0.

### ⑨ 라이브 검증 (`?v=58&b=60`, 2026-12-01)
- `python3 scripts/v58_check.py preview/v58-live live` (URL=`https://hojin8811-dev.github.io/Dot-soccer/?v=58&b=60`) **14/14 PASS**
  - md5 **8/8 일치**(index.html · data.js · pvp.js · match.js · bgm.js · game.js · style.css · sw.js) · 타이틀 v58
  - 필드 7종 / GK 6종 · GK 상세 **6줄 + 전담 배지 + 포지션 잠금** · 필드 상세 **7줄 · 적성도 GK 칸 없음 · 칩 12** · 가로 넘침 0 · JS 에러 0
- 라이브 실경기: 90분 완주(슈팅 5:6 · xG 0.99:0.33) · `qaSim` 8경기 합계 **1.88골**(0:0 1/8 · 슈팅 10.5)
- 스크린샷 `preview/v58-live/` — `v58-live-field` · `v58-live-gk` · `v58-live-gk-detail` · `v58-live-match`

### ⑧ 파일
`js/data.js`(SUBSTATS·GK_SUBSTATS·subStats·subStatOf·keySubOf·ROLE_GAIN_LABEL) · `js/match.js`(v58t·M.v58·shoot·v49ParryReady·v58GkClaim·resolveContest·resolveAirCross·kickPass·v49SweepDuel) · `js/game.js`(subStatLine·subStatHTML·subStatName·aptMap·gkPosHTML·posChangeHTML·posState·doPosChange·fieldPosList·gainLabelFor) · `css/style.css`(GK 배지·잠금) · `scripts/v58_check.py` · `scripts/v58_push.py` · `preview/v58/`(field-detail · field-aptmap · field-poschg · gk-detail · gk-badge · gk-poslock · gk-evolve · market-gk-vs-field · market-card-gk · market-card-field · market-gk-detail · squad · match)

## 2-26. v57 — 롤 진화 상승 스탯·비용 표기 · 쉬운 움직임 설명 · 진화 보너스 영구 유지 (`?v=57&b=59`, 2026-12-01)

### ① 왜 — 유저 지시 2건
1. **"롤 진화시 뭐가 플러스 되는지 알고싶어"** — 진화 모달이 롤 이름·으깨진 설명만 보여 줘서, 900금화를 내고 무엇이 오르는지 알 수 없었다.
2. **"그리고 움직임 설명도 모르는 사람이 많으니"** — 설명이 '하프스페이스로 흘러들어 수적 우위' 같은 용어라 초보자는 롤을 골라도 어떻게 뛰는지 모른다.

### ② 쉬운 움직임 설명 — `js/data.js` `DS.ROLES` 11종
`desc`(모달·클럽 목록 공용 요약) 와 `run`(🏃 경기 중 — 장면) 두 줄을 새로 썼다. **어려운 용어 0**(하프스페이스·수적 우위·빌드업·레이오프·템포·지휘 — 검증 하스가 금지어로 검사).

| 롤 | desc (요약) | run (경기 중 움직임) |
| --- | --- | --- |
| 포처 | 골문 바로 앞에서만 기다리다가, 마지막 패스가 오면 문전에서 바로 슛을 때립니다. | 상대 수비 어깨 뒤에 붙어 있다가 골문 앞으로 쇄도합니다 — 우리 진영 수비에는 거의 내려오지 않습니다. |
| 폴스 나인 | 최전방에서 미드필드까지 내려와 공을 돌린 뒤, 수비수 뒤 빈 공간으로 다시 뛰어듭니다. | 공을 받으러 중앙까지 내려왔다가, 동료가 공을 잡으면 곧바로 골문 쪽으로 다시 달립니다. |
| 타겟맨 | 수비수를 등으로 밀어내고 서서, 높이 오는 공을 머리로 동료에게 떨어뜨려 줍니다. | 골문 앞 중앙에 서서 수비수와 몸으로 버티고, 높은 공이 오면 머리로 떨어뜨리거나 돌려 줍니다. |
| 인버티드 윙어 | 측면에서 시작해 안쪽으로 접어 들어와, 골문 근처에서 슴을 노립니다. | 측면에서 출발해 중앙으로 접어 들어오며, 골문 근처에서 감아차기를 노립니다. |
| 박스 투 박스 | 우리 진영부터 상대 골문 앞까지 쉬지 않고 오르네리며, 공을 빼앗고 다시 받습니다. | 상대 공격을 우리 진영까지 따라 내려가 막고, 공을 잡으면 상대 골문 앞까지 다시 올라갑니다. |
| 레지스타 | 수비수 바로 앞에서 공을 가장 많이 받아, 한 박자 쉬고 앞으로 긴 패스를 넣습니다. | 중앙 뒤쪽에 서서 동료에게 공을 넘겨주고, 앞으로 길게 찔러주는 패스를 담당합니다. |
| 메짤라 | 중앙에서 측면 빈 공간으로 빠져나와 패스를 연결하고 중거리·침투 슴을 노립니다. | 중앙과 측면 사이를 오가며, 빈 곳으로 뛰어나가 공을 받고 중거리 슴·골문 침투를 노립니다. |
| 볼플레잉 수비수 | 수비수지만 공을 직접 몰고 나와, 골키퍼 대신 첫 패스를 시작합니다. | 우리 골문 앞에서 공을 받아 직접 앞으로 운반하고, 압박을 받으면 옆·앞으로 안전하게 넘깁니다. |
| 인버티드 풀백 | 측면 수비수인데, 공을 잡을 때는 중앙으로 들어와 미드필더처럼 패스를 받아 줍니다. | 수비할 때는 측면에 서고, 공격할 때는 중앙으로 접혀 들어가 미드필더처럼 패스를 받아 줍니다. |
| 공격형 윙백 | 터치라인을 따라 상대 진영 끝까지 올라가 크로스를 올립니다. | 측면 끝까지 올라가 크로스를 올리고, 공을 잃으면 곧바로 자기 진영 측면으로 내려옵니다. |
| 스위퍼 키퍼 | 골문을 비우고 수비 라인 뒤까지 나와 공을 쓸어내며, 짧은 패스로 공격을 시작합니다. | 골문 앞에만 있지 않고 수비수 뒤 빈 공간까지 나와 걷어내고, 잡은 공은 짧게 넘겨 공격을 시작합니다. |

- 같은 설명이 **클럽 > 구단 > 롤 진화 목록**(`r.desc`)과 **선수 상세창 ROLE 칸**에도 그대로 나온다. 목록 행 높이 **64px**(v56보다 문장이 길어졌지만 넘침 0).

### ③ 진화 모달 — `js/game.js` `evolveModal()` · `evoGainHTML()`
| 항목 | v56 | **v57** |
| --- | --- | --- |
| 행 구성 | 이름/영문 + 짧은 desc + 버튼 | 이름/영문 + `지금 롤` 태그 + **desc** + **🏃 경기 중 — run** + **상승치 칩** + 버튼/비용 |
| 상승치 표기 | 없음 | **`+공격 7` `+결정력 8`** 칩 (현재 롤은 `.on` 으로 진하게) |
| 비용 표기 | 버튼 문구에 '진화 가능' | 버튼 옆 **`💰 900`** 칩 + 상단 `진화 1회 900` |
| 현재 롤 | 버튼 '적용 중' | 행 강조 + `.evo-tag` + 상단 **`지금 적용 중 · 포처` 배너 + 유지 안내** |
| 하단 안내 | "롤 진화는 능력치를 영구히 올립니다" 한 줄 | 4줄 — **유지 / 교체(겹지 않음) / OVR·잠재 불변 / 900원 매번 차감·Lv.3·Lv.4 해금** |
| 버튼 | '진화 가능' | `진화하기` · `Lv.4 필요` · `금화 부족` · `적용 중` |
- CSS: `.evo-row` `.evo-main` `.evo-nm` `.evo-tag` `.evo-desc` `.evo-run` `.evo-gain` `.evo-chip(.on)` `.evo-side` `.evo-cost` `.evo-now` `.evo-note` (`.role-row` 는 다른 화면과 공유하므로 그대로 둔다).

### ④ 진화 상승치를 진짜 영구로 — `p.roleBonus`
**v56 버그**: `doEvolve()` 가 `p.stats.atk/def` 를 직접 더했다. `p.stats` 는 `DS.statSheet(p)` 의 계산 결과를 담는 빈도 그릇이라, 레벨업·특훈·포지션 변경·시즌 전환으로 다시 계산되는 순간 **진화로 산 공격/수비가 통째로 사라졌다**.

**v57 구조**
| 위치 | 역할 |
| --- | --- |
| `p.roleBonus` | 진화로 얻은 상승치의 유일한 저장소. `{atk, def, fin, pas, drb, cro, phy, gk}` 8키 정규화(`DS.roleGainNorm`) |
| `DS.applyRole(p, key)` | `p.role = key` + `p.roleBonus = roleGainNorm(r.gain)` **(교체)** + `_sub` 캐시 비우기 + `p.stats = statSheet(p)` |
| `DS.statSheet(p)` | 기본 계산 후 **`rb.atk` / `rb.def` 를 더한다** (3종 스피드/공격/수비 표기 + 경기 계수) |
| `DS.subStats(p)` | 캐시 키에 `roleBonus` 를 포함하고, **세부 8대 스탯에만** `fin·pas·drb·cro·phy·gk` 를 더한다(`atk`·`def` 는 statSheet가 이미 반영 → 이중 가산 금지) |
| `DS.ensureRoleBonus(p)` | 롤이 있는데 `roleBonus` 가 없는 세이브를 **한 번만** 지금 롤 기준으로 채우는 보정(없을 때만 · 재로드해도 중복 가산 없음) |

- **기본기(s·t·p)·OVR·잠재력은 건드리지 않는다** — v54 설계(“롤 gain 은 OVR·전력에 영향 없음”)와 동일하게 유지해, 잠재 상한·성장 곡선·표시 전력·팀 밸런스가 전혀 흔들리지 않는다. → `gain` 에서 `s`/`t`/`p` 키를 없앴다(검증 하스가 금지어로 검사).
- **무한 펌핑 불가** — 상승치는 진화마다 **교체**된다. A→B→A 로 돌아오면 A의 상승치 그대로(공격 수치·세부 스탯 동일), 진화 3회에 금화 **2,700**만 나간다.
- **포지션 변경(v51)과 연결** — `doPosChange()` 가 롤을 바꾸거나 없애면 상승치도 새 롤 것으로 교체(롤이 없으면 `roleBonus = null`).
- **롤을 얻는 순간에도 적용** — Lv.3 롤 각성(`DS.levelBonusApply`)에서도 `ensureRoleBonus` 를 불러 상승치가 붙고, 레벨업 보상 문구에 `롤 각성 · 포처 (+공격 7 · +결정력 8)` 로 표기.
- **상대 AI 는 상승치 없음** — 진화는 유저가 금화로 사는 보상이므로 `buildAwaySquad()` 는 롤만 달고 `roleBonus` 없이 둔다(12경기 실측 상승치 ON/OFF 합계 골 2.33 vs 2.08 — 차이 0.25골, 밸런스 영향 없음). 이적시장 매물도 `ensureRoleBonus` 로 상승치를 달고 나온다(사면 상세창 수치가 같은 기준).

### ⑤ 진화 상승치 표 (`ROLES[].gain`)
| 롤 | 상승치 | 롤 | 상승치 |
| --- | --- | --- | --- |
| 포처 | **+공격 7 · +결정력 8** | 레지스타 | **+수비 2 · +패스 12** |
| 폴스 나인 | **+공격 4 · +패스 9** | 메짤라 | **+공격 3 · +패스 6 · +드리블 4** |
| 타겟맨 | **+공격 5 · +몸싸움 10** | 볼플레잉 수비수 | **+수비 3 · +패스 8** |
| 인버티드 윙어 | **+공격 6 · +드리블 6** | 인버티드 풀백 | **+수비 3 · +패스 5** |
| 박스 투 박스 | **+공격 2 · +수비 3 · +몸싸움 7** | 공격형 윙백 | **+공격 4 · +크로스 6** |
| 스위퍼 키퍼 | **+수비 4 · +패스 8 · +GK선방 6** | | |

### ⑥ 검증 — `scripts/v57_check.py` **60/60 PASS**
| 모드 | 항목 | 결과 |
| --- | --- | --- |
| `roles` | 11종 · 금지어 0 · desc/run 문장 · gain 에 기본기 없음 · 칩 2~3개 · 움직임 동작 포함 | **8/8** |
| `modal` | 이 포지션의 롤 전부 · 칩 = gain 그대로 · `💰 900` · 가로 넘침 0 · 하단 안내 4문항 · 버튼 문구 · 적용 중 강조 · 915×412 | **15/15** |
| `evolve` | 금화 900 차감 · 상승치 대입 · **공격 +7** · **결정력 +8** · OVR 불변 · 토스트 문구 | **8/8** |
| `persist` | `statSheet` 재계산 · 레벨업·특훈 성장 · **새로고침** · **시즌 전환** 후에도 유지 | **6/6** |
| `pump` | B 교체 · A→B→A 상승치 그대로 · 공격·세부 수치 동일 · OVR 불변 · 금화 2,700 | **7/7** |
| `oldsave` | 롤만 있는 세이브 보정 · 공격 +5 · 몸싸움 +10 · 재로드 중복 0 | **5/5** |
| `layout` | 홈·스쿼드·클럽 목록(64px)·상세창 칩·롤 진화 목록 11행 · 390×844 회전 · 90분 완주 · 콘솔 0 | **12/12** |
| `balance` | 12경기 완주 · 합계 골 **2.33**(1.58:0.75) · 슛팅 **7.3/5.0** · 0:0 1/12 · 상승치 ON/OFF 차이 **0.25골** | **6/6** |
| `live` | md5 **8/8** 일치 · `?v=57&b=59` · v57 타이틀 · 롤 11종·금지어 0 · 라이브 모달 칩·비용·넘침 0 · JS 에러 0 | **13/13** |
- **라이브 검증(`?v=57&b=59`, `v57_check live`)** — **md5 8/8 일치**(index·data·pvp·match·bgm·game·style·sw) · 서비스워커 캐시 **`dot-soccer-v57-20261201`** · 라이브 진화 모달 실동작(상승치 칩 `+공격 7 · +결정력 8` · `💰 900` · 가로 넘침 0 · JS 에러 0) · 라이브 스크린샷 `preview/v57-live/v57-live-modal.png`.
- **스크린샷 `preview/v57/`**: `v57-evolve-modal` · `v57-evolve-modal-active` · `v57-evolve-modal-note` · `v57-evolve-modal-915x412` · `v57-after-evolve` · `v57-persist-season` · `v57-evolve-list` · `v57-player-role` · `v57-home` · `v57-squad` · `v57-club-roles` · `v57-match` · `v57-rotate`

### ⑦ 관찰 — 폰 실기로 볼 것
1. 진화 모달에서 롤이 3개인 포지션(ST/CF/AM, LB/RB 등)일 때 하단 안내가 스크롤 아래로 밀린다 — 필요하면 안내를 접기 버튼으로.
2. 상승치의 **크기 차체**(+패스 12 vs +공격 2)가 초보자에게 왜지는지 — “공격 2밖에 안 오르네” 피드백이 오면 `ROLES[].gain` 숫자만 만지면 된다(차트·로직 수정 불필요).
3. 상세창 ROLE 칸의 칩이 8대 세부 스탯 표와 중복으로 보일 수 있다 — 산만하면 상세창 칩은 “진화 상승치” 한 줄로 축약.

## 2-25. v56 — 경기 중 함성 노이즈 제거 · 경기/로비 BGM 강화 · 유소년 졸업 선택 (`?v=56&b=58`, 2026-12-01)

### ① 왜 — 유저 지시 3건
1. **"함성소리보다. Bgm이 나은거 같아"** — 경기 내내 깔리던 관중 함성 노이즈가 BGM을 덮고 있었다. 상시 노이즈는 끄고 경기 BGM을 또렷하고 신나게.
2. **"대기실 bgm도 퀄리티 업"** — 로비(대기실) 음악이 단순 반복이라 오래 켜 두면 지겹다. 화성·그루브·멜로디를 갖춘 로비 트랙으로 새로 작곡.
3. **"무조건 매각할건지. 매각하고 새로 유소년을 받을건지 시즌 끝나고 결정"** / **"유소년에서 계속 키워야 하니까"** — v54의 21세 자동 매각을 없애고, 시즌 끝에 유저가 선수별로 고른다.

### ② 무엇을 — `js/match.js` (경기 사운드)
| 항목 | v55 | **v56** |
| --- | --- | --- |
| 상시 관중 앰비언스 | 저역 화이트노이즈 `ambSrc` 0.30(2.2초 페이드 + 0.09Hz 숨쉬기 LFO) + 고역 `amb2Src` 0.05 **상시 루프** | **루프를 만들지 않는다** — `ambientOn()` 은 `ambOn` 플래그와 노이즈 버퍼 예열만. `ambSrc`·`amb2Src`·`ambGain` 은 항상 `null`/`0` |
| 순간 효과음 | 골 함성·휘슬·킥·패스·포스트·탄식 | **그대로 유지**(같은 함수·같은 음량) — 함성 0.10+s×0.34, 휘슬 0.20, 킥 0.34+s×0.30 |
| 검증 훅 | — | `SND.audio()` → `M.audioState()` (ready·muted·matchOn·amb·ambSrc·amb2Src·ambGain·ctx·master), `M.sfx('cheer'\|'whistle'\|'kick'\|'pass'\|'groan')` |
- `ambientOff()` 는 플래그를 내리고 (혹시 남은) 노드를 정리한다 — 경기 종료·`M.stop()` 경로 그대로.

### ③ 무엇을 — `js/bgm.js` (BGM)
| 항목 | v55 | **v56** |
| --- | --- | --- |
| `BASE` | `lobby 0.60 · match 0.62` | **`lobby 0.68 · match 0.82`** (SFX master 0.85는 그대로) |
| 하프타임 | `level × 0.82` · 로우패스 5,200 → **980Hz** | **`× 0.94`** · 로우패스 **2,400Hz** (과도한 감쇠·먹먹함 완화) |
| SFX 덕킹 | 0.26 바닥 | **0.34 바닥** (휘슬·함성 순간에도 BGM이 사라지지 않게) |
| 로비 곡 | F장조 100BPM **16마디 A-B**, 패드+일렉피아노+워킹 베이스+플럭, 8분 멜로디 1프레이즈 | **F장조 100BPM 32마디 A-B-C-A′**, 아래 표 |
| 루프 길이 | 전 트랙 256스텝(16마디) 고정 | `lenOf()` — 로비 **512스텝(32마디)** · 경기 256스텝(16마디). `state().bars` 도 32/16 |
| QA 훅 | — | `DS.Bgm.score()` — bars·secs·chordSizes·melNotes·uniqMel·base·bpm |

**로비 32마디 구성** (`LOB` · `LOB_SEC='AAAAAAAA BBBBBBBB CCCCCCCC DDDDDDDD'`)
| 구간 | 마디 | 화성 | 편성 |
| --- | --- | --- | --- |
| A | 1~8 | Fmaj9 · Dm9 · B♭maj9 · C13 · Am9 · Dm9 · Gm9 · C13 | 5성부 패드 + 일렉피아노 컴핑(1·3박+늦은 11스텝) + 8분 아르페지오 + 베이스(루트·5도·옥타브) + 킥/림/햇/셰이커 + 플럭 멜로디 1프레이즈 |
| B | 9~16 | B♭maj9 · Am7 · Gm9 · C9 · Fmaj9 · Dm9 · Gm9 · C13 | 같은 화성을 **한 옥타브 위 멜로디** + 멜로디 -12 겹침 + 아르페지오·드럼 살아남(풀 구간) + 14스텝 패싱 베이스 |
| C | 17~24 | Dm9 · B♭maj9 · F/A · C9 · Gm9 · Am7 · B♭maj9 · C13 | **브레이크다운** — 패드 + 벨(FM 2.76배 부분음) 멜로디만, 킥 1개·성긴 셰이커. 숨 고르기 |
| A′ | 25~32 | A와 같은 화성(마지막 D6→C6 턴어라운드) | 풀 편성 + 멜로디 -12 겹침 + 다섯째 마디부터 위쪽 벨 반짝임 |
- **새 악기 3종**: `rim()`(밴드패스 노이즈 스틱, 2·4박) · `shaker()`(5.6kHz 하이패스, 8분 뒤박) · `bell()`(사인 + 2.76× FM, 긴 여운, 좌우 살짝 이동).
- 멜로디는 8분음표 8칸/마디 표기(`m: seq('A4 - C5 E5 - D5 C5 -')`), 마디별 **3~5음** · 32마디 중 **서로 다른 멜로디 26종**.
- 경기 트랙(`MAT`)은 **음량만** 올렸고 악보·편성은 손대지 않았다.

### ④ 무엇을 — `js/game.js` · `css/style.css` (유소년 졸업 선택)
- **`ensureYouth()` 시즌 전환 블록**: 21세 이상 유망주를 `youthGraduate(grads)`(자동 매각) 대신 **`youthGraduateAsk(y, grads)` → `y.gradAsk`(결정 대기)** 로 옮긴다. 대기 중에는 **3명 보충도 미룬다**(`if (!y.gradAsk.length)`).
- **`doYouthGradKeep(id)`** — 대기에서 빼서 `y.intake` 로 복귀, `p.gradKeep++`, `autoReserveProspects([p])`(U-18 출전 등록 유지), 로그 `… 2군 잔류 — 계속 육성`. 매각 아님(자금 불변).
- **`doYouthGradSell(id)`** — `youthGraduate([p], silent)` 로 **기존 졸업 이적료** `max(600, round(((OVR−40)²×4.2 + (잠재−OVR)×70 + 골×60)/100)×100)` 입금 + `gradLog` + `S.transfer.sold`, 이어서 `fillYouthSlots()` 가 **새 유소년(은 등급 이상)** 을 충원.
- **`openYouthGrad()`** — 시트 `🎓 유소년 졸업 결정 N명 · S{시즌}`. 선수별 한 줄: 이름 · 포지션 · 나이 · OVR · 잠재 · **매각 시 이적료**, 버튼 **`2군 잔류 · 계속 키우기` / `매각 & 새 유소년`**. 결정마다 모달이 다시 그려지고, 남은 대상이 없으면 닫힌다.
- **뜨는 곳**: ① 시즌 전환(`newSeason`) 직후 380ms 뒤 자동 ② 클럽 > 유소년 카드의 **`🎓 졸업 결정 대기 N명`** 안내 + `졸업 결정하기 · N명` 버튼 ③ 닫아도 다음 시즌에 다시 묻는다(대기 유지).
- **기존 규칙 유지**: 시즌 1명 1군 승격 제한(`YOUTH_PROMO_MAX`) · 시즌 3명 고정 · 은 등급 이상 입단 · `youthReroll`·`youthSell`(이적시장 즉시 매각) 경로는 그대로.
- **세이브 호환**: `S.youth.gradAsk` 배열을 로드 시 보정(`js/game.js` 마이그레이션). 옛 세이브는 빈 배열로 시작해 다음 시즌부터 선택.
- **CSS**: `.sheet.ygrad` · `.yg-lead` · `.yg-list` · `.yg-row` · `.yg-who` · `.yg-fee` · `.yg-btns` · `.yg-foot` · `.yth-grad.ask` (390×844 세로는 행이 두 줄로 접힘).
- **문구 정리**: 아카데미 카드의 `🎓 졸업 자동 매각` → **`🎓 졸업 결정 기록`**, 로그 `졸업 자동 매각` → `졸업 매각`.

### ⑤ 검증 — `scripts/v56_check.py` (844×390, 로컬 `python3 -m http.server` + Playwright Chromium)
- **65/65 PASS** — audio 22 · lobby 12 · youth 27 · layout 6 · console 1 (라인 합계 기준 65)
  - **audio**: `audioUnlock` 후 `AudioContext running` · 경기 전 앰비언스 없음 · **경기 중 `ambSrc`/`amb2Src` false · `ambGain` 0**(8초 40샘플 내내 0) · **경기 BGM `match` gain 0.82** · 실측 **peak 0.34 · RMS 0.025**, 하프타임 **0.77 · RMS 0.041**, 최종 출력 **±0.985 초과 샘플 0** · 함성 순간 덕킹 **0.34** · **BGM 정지 상태 기준선 peak 0** → 킥 **0.54** / 함성 **0.32** (관중 노이즈 없이도 타격감 유지) · 음소거 시 master 0·BGM 정지, 해제 시 0.85 복귀 · 경기 종료 후 `lobby` 복귀·앰비언스 off
  - **lobby**: 32마디 4구간 **A8·B8·C8·D8** · 화음 4~5성부(최소 4) · 멜로디 마디별 3~5음·26종 · C구간 밀도 < A구간 · 경기 16마디 · BPM 100/132 · `BASE {lobby 0.68, match 0.82}` · 로비 **peak 0.31 · RMS 0.052 · 클리핑 0** · 12초 음량값 12종(단조 반복 아님) · `lobby ⇄ match` 전환 시 `bars 32 ↔ 16` · 복귀 정상
  - **youth**: 21세 유망주 → 시즌 종료 → **자동 매각 없음**(매각수·졸업기록·자금 변화 0) · `gradAsk` 1명 · 아카데미 2명(보충 보류) · **모달 자동 표시**(제목·행 1·버튼 2·가로 넘침 0) · **[2군 잔류]** → 대기 0 · 아카데미 복귀 · U-18 등록 유지 · 자금 불변 · **다음 시즌 U-18 경기로 EXP 23,412 → 42,369 · OVR 68 → 74** · **[매각]** → 이적료 **11,000 = 공식값** · 아카데미 3명 충원 · 새 유소년 **은(83)** · 매각수 +1 · 졸업 기록 +1 · 카드의 결정 대기 안내 + `졸업 결정하기` 재진입
  - **layout**: 홈·스쿼드·경기 HUD(`.m-top`·`#m-gf`·`#m-clock`·`#m-mute`) 가로 넘침 0 · 콘솔 에러 0
- **회귀**: `v54_check layout` **10/10** · `v54_check match` **8/8**(2:0 · 90분 완주 · 결과서 · `__DS_ERRS` 0 · pageerror 0) · `v55_check layout` **11/11**
- **스크린샷 `preview/v56/`**: `v56-home` · `v56-squad` · `v56-match` · `v56-match-b` · `v56-youth-grad-ask`(졸업 결정 모달) · `v56-youth-card`(아카데미 결정 대기 카드) · `v56-youth-grad-modal`

### ⑥ 라이브 검증 (`?v=56&b=58`, commit `ea2d3d2`)
- **md5 8/8 일치** — index.html `542a2457` · js/data.js `c1c83d62` · js/pvp.js `8e0027f5` · js/match.js `1f002e33` · js/bgm.js `7b39be7a` · js/game.js `2c4dd0af` · css/style.css `a87fc5f2` · sw.js `79c9526f`. `sw` 캐시 **`dot-soccer-v56-20261201`**
- 라이브 실동작 **14/14 PASS** — URL `?v=56&b=58` · 타이틀 `꼬마일레븐 FC v56 — 경기 중 함성 노이즈 제거 · 경기·로비 BGM 강화` · 로비 BGM **32마디 · 0.68** · 경기 **앰비언스 0(ambSrc false) · BGM 0.82** · 실측 **peak 0.32 · RMS 0.022 · 클리핑 0** · JS 에러 0
- 라이브 졸업 플로우 확인 — 21세 유망주 → 시즌 전환 후 `gradAsk 1` · 아카데미 2명 · 매각수 0 → **모달 자동 표시**(행 1 · 버튼 2 · 넘침 0) → `2군 잔류` → 대기 0 · 아카데미 3명 · 로그 `S2 유소년 … 2군 잔류 — 계속 육성` · 에러 0. 스크린샷 `preview/v56-live/v56-live-youth-grad.png`

### ⑦ 후속 후보 (미적용)
- 로비 BGM을 **구단 명성·리그(1부/2부)별 변주**로. 지금은 32마디 한 곡.
- 졸업 결정에 **`한 번에 모두 매각` / `모두 잔류`** 일괄 버튼(현재는 선수별).
- 경기 중에도 **골 직전 슈팅 순간에 짧은 함성 스웰**(지금은 골·포스트·미션에만 cheer).
- 유소년 잔류 상한(예: 23세까지) 또는 잔류 시 **잠재 소폭 감소** 같은 장기 비용 검토.

## 2-24. v55 — 이적시장 '선수 방출 · 내놓기' 1군 선발·벤치 뱃지 (`?v=55&b=57`, 2026-12-01)

### ① 왜 — 유저 지시
- **이적시장 → `선수 방출 · 내놓기` 목록(선수 이름 / 포지션 · OVR 줄)** 에 **그 선수가 1군 선발인지, 벤치인지, 후보인지** 한눈에 보이게 해 달라(스크린샷 첨부). 목적은 **선발 11명을 실수로 방출하는 일을 줄이는 것**.
- 요청대로 **`내 매물` 목록에도 같은 표기**를 넣었다.

### ② 무엇을 — `js/game.js` `squadRoleOf()` · `roleBadge()` · `roleCounts()` + `renderShop()` · `openSquadFullSheet()` / `css/style.css`
| 위치 | 표기 |
| --- | --- |
| `선수 방출 · 내놓기` 목록 `.sl-row` (18행) | 이름 옆 뱃지 **`선발`(초록 #c8f169) · `벤치`(주황 #ffe2a9) · `후보`(회색)** + **선발 행은 왼쪽 초록 띠(inset 3px) + 옅은 초록 그라데이션**, 벤치 행은 주황 2px 띠 |
| 카드 머리 아래 `.sl-legend` | **`선발 11명 · 벤치 7명`** (후보가 있으면 `후보 n명` 추가) + **"선발을 내보내면 전력이 빠집니다"** |
| `내 매물` `.ml-row` | 매물 선수가 아직 스쿼드에 있으면 같은 뱃지 |
| 정원 18/18 방출 시트 `.sf-row` (가장 약한 6명) | 같은 뱃지 — 약한 선수가 선발일 수도 있어 여기서도 보인다 |
- **판정은 세이브 값 그대로** — `S.lineup.indexOf(p.id) >= 0` → 선발, `S.bench.indexOf(p.id) >= 0` → 벤치, 둘 다 아니면 후보. 별도 저장 필드는 없다(옛 세이브 100% 호환, 로드 시 `padSquadTo18()`·`autoBench()`가 18명·벤치 7명을 채운 뒤 읽는다).
- 정렬·버튼·이적료 계산은 **손대지 않았다**(시장가 내림차순 그대로). 방출·즉시 매각에 확인 팝업도 넣지 않았다 — 지시는 '표기'였고, 선발 방출 확인 창은 아래 후속 후보로 남긴다.
- CSS는 `.sl-row .tag` 아래 **`.sl-role` · `.sl-row.r-st/.r-bn/.r-res` · `.sl-legend`** 블록만 추가(기존 규칙 무변경).

### ③ 검증 — `scripts/v55_check.py` (844×390, 로컬 `python3 -m http.server` + Playwright Chromium)
- **27/27 PASS** — badge 7/7 · layout 11/11 · mine 5/5 · full 2/2 · oldsave 3/3 · console 1/1
  - `badge`: 방출 목록 **18행 = 선발 11 · 벤치 7 · 후보 0**, 뱃지 빠진 행 0, 행 클래스 `r-st` 11 / `r-bn` 7, 범례 `선발 11명 · 벤치 7명`, 실제 색 `rgb(200,241,105)` / `rgb(255,226,169)`
  - `layout`: 문서 `scrollWidth 844 = innerWidth` (**가로 넘침 0**) · 행 오른쪽 **430.7px ≤ 카드 441.7px** · 행 높이 **37px** · 뱃지 글자 **7.5px** · 이름 말줄임 0 · 범례 357.7px 한 줄 · 선발 11행 초록 띠+배경 / 벤치 7행 주황 띠
  - `mine`: 선발·벤치를 하나씩 내놓으면 `내 매물` 2행에 **`선발` / `벤치`** 뱃지, 철회 후 0건 원상 복구
  - `full`: 정원 18/18에서 [영입] → 방출 시트 6행 모두 뱃지(선발 1 · 벤치 5)
  - `oldsave`: **16명 · bench 없는 세이브 → 로드 후 18명 · 선발 11 · 벤치 7**, 뱃지 누락 0 · JS 에러 0
  - `console`: 에러 · pageerror · 4xx **0**
- **회귀**: `v54_check layout` **10/10**(홈·리그·상점·마이팀·클럽 5탭 + 클럽 3서브탭 + 390×844 회전 + 915×412 넘침 0) · `v54_check match` **8/8**(90분 완주 · 결과서 2:1 · `__DS_ERRS` 0 · pageerror 0)
- **스크린샷 `preview/v55/`**: `v55-market`(이적시장 첫 화면) · `v55-release-list`(방출 목록 = 선발/벤치 뱃지 18행) · `v55-my-listings`(내 매물 뱃지) · `v55-squad-full`(정원 18/18 방출 시트)

### ④ 라이브 검증 (`?v=55&b=57`)
- `v55_check live` — md5 8/8(index·data·pvp·match·bgm·game·style·sw) · 방출 목록 **선발 11 · 벤치 7** · 가로 넘침 0 · JS 에러 0 · `sw` 캐시 **`dot-soccer-v55-20261201`**.

### ⑤ 후속 후보 (미적용)
- **선발 방출 확인 창** — `list`·`sellnow`·`releasefor` 에서 `squadRoleOf(p) === 'st'` 이면 "선발입니다. 정말 내보낼까요?" 1회 확인. 이번엔 표기만 넣었다.
- **정렬 옵션** — 지금은 시장가 내림차순이라 선발/벤치가 섞인다. `벤치 먼저` 토글(또는 그룹 헤더)을 두면 방출 후보를 더 빨리 고른다.
- 방출 목록에서 **선발만 숨기기 필터**, 내 매물이 매각됐을 때 결과서에 "선발이 빠졌다" 알림.

## 2-23. v54 — 박스 안 침투·컷백 · 8대 세부 스탯 · 전 롤 11종 · 레전드 필살기 · 유소년 은+·졸업 · 레벨업 보상 (`?v=54&b=56`, 2026-12-01)

### ① 왜 — 유저 지시 5건 + 선택 1건
- **"화면도 넓어진 이상, 패널티 박스 안으로 들어가서 슛을 쏘는 장면들, 뭐 이런 것도 많아졌으면 좋겠어"** → ②
- **"1안 — 8대 세부 스탯 개편"** + **"침투형·타겟맨·패스마스터 등 전체 그런 식으로 특이점을 다 줬으면 좋겠어"** → ③④
- **"레전드들한테 뭐, 필살기라든가 뭐 이런 걸 줬으면 좋겠어"** → ⑤
- **"그래도 유소년에는 동으로 들어오는 건 좀 그런 것 같아"** + **"유소년이 1년에 3명씩 뽑히면 10년이면 30명이라는 얘긴데, 그러면 이적 시장이 필요 없어지지 않나?"** → ⑥⑦
- **"여기까지 패치하고 너가 전체 밸런스 한번 다 싹 잡아주고, 버그 잡고, 거기까지 해줘."** → ⑧
- 선택(1번): **"레벨업에 확실한 보상 주기"** → ⑨

### ② 박스 깊이 정정 + 박스 안 침투·컷백 — `js/match.js` `V54.boxD` · `V48` · `assignBoxSlots()` · `attackTarget()` · `decide()`
- **핵심 발견**: v53까지 `inBox = dist < 11.5` 였다. 월드 120단위 = 105m 이므로 **11.5 ≈ 10m — 6야드 박스**다. 화면에 그려지는 페널티 박스는 피치 길이의 16.5% ≈ **18.9단위(16.5m)**. 사용자가 보는 '박스 안'과 지표가 8단위나 달랐다(그래서 v53의 "박스 안 슈팅 13%"는 실제로는 '6야드 근접 슛'이었다).
- **`V54.boxD = 18.9`** 를 기준으로 정리 — 슛 확률·xG 보정·계측이 모두 이 값 하나를 읽는다. `sixD 6.3` · `spotD 12.6` 도 함께 둔다.
- **박스 슬롯을 박스 안으로**: 니어/파포스트 16.5 → **8.4** · 페널티스팟 22.0 → **10.4** · 아크정면 30.5 → **18.0**. 'final' 단계 최전방 깊이 13 → **9.4**.
- **컷백 강화**: 시도 확률 0.18 → **0.30**(깊은 측면 0.40 → **0.86**), 컷백을 받은 박스 안 동료는 **원터치 슛**(`p.oneT`, 받자마자 0.9초 안에 `V54.cutShot 0.86` 확률로 슛).
- **슛 확률표 재편**(`V48`): 박스 안 0.66~1.0(6야드 1.0) · 18.9~26m 0.12~0.19 · 26m+ 0.03~0.05 · 치고 들어가기 `penMin` 12.5 → **18.6**, `penK` 0.42 → **0.78**.
- **마무리 보정 재분할**(`shoot()` `nearK`): 6야드 0.62 · 스팟 0.70 · 박스 0.88 · 19~22m 1.12 · 22m+ 1.10. `V50.finK` 0.56 → **0.55**.
- **실측 62v62 40~50경기**: 2.08~2.27골 · 0:0 5~10% · 슛 14.2개 · xG 1.06:1.15 · 승/무/패 35~42/20~35/30~38. **박스 안(18.9) 슈팅 55~62%**, 같은 잣대(11.5)로는 8~13%(v53 13.9%), 슛 거리 밴드(<8 / 8~14 / 14~22 / 22~30 / 30+)를 `M.v39().shotDist` 로 비교.

### ③ 8대 세부 스탯 — `js/data.js` `DS.SUBSTATS` · `DS.subStats()` · `DS.subK()` (+ `js/game.js` `subStatHTML()` · `subStatLine()`)
| 키 | 이름 | 계산(요약) | 경기 연결 |
| --- | --- | --- | --- |
| spd | 스피드 | 30 + s×6.4 + t×0.8 | (기존 이동 속도) |
| phy | 체력·몸싸움 | 30 + p×4.6 + s×1.1 + tough/stamina | 공중볼·등지기 계열 |
| fin | 결정력 | 26 + t×5.2 + 포지션 가중치(공격수↑) | `shoot()` 정확도 ±2%p · xG ±3% |
| pas | 패스·시야 | 28 + t×2.6 + p×4.4 | `kickPass()` 오차 ×0.88~1.12 |
| drb | 드리블 | 30 + t×5.0 + s×1.9 | `dribbleSkill()` ±5%p |
| cro | 크로스 | 26 + t×3.0 + s×2.6 + set.ck | 크로스 계열 |
| def | 수비·태클 | stats.def×0.72 + p×2.2 + s×0.6 | `tryTackle()` defSkill ×0.88~1.12 |
| gk | GK 선방 | GK: 30 + p×4.2 + t×2.4 / 필드: 10~40 | GK |
- **저장하지 않고 계산**한다(기본기 s·t·p·포지션·tough·stamina·set.ck + `p.subB` 보너스). 옛 세이브도 같은 값이 나오고, 성장·훈련·포지션 변경이 자동 반영된다. `DS.subK(p,key,span)` 는 0.86~1.14 계수.
- UI: 선수 상세 `STATS` 밴드 아래 **2열×4행 8바**(`.sub8`), 이적시장 매물 카드에 **8칩 한 줄**(`.msub`), 상세 하단에 범례 한 줄.

### ④ 전 현대 롤 11종 경기 특이점 — `js/match.js` `attackTarget()` · `decide()` · `resolveAirCross()` · `gkTarget()` (+ `js/data.js` `INITIAL_ROLE_MAP`, `js/game.js` `buildAwaySquad`)
- **새로 엔진에 연결**: `poacher`(오프사이드 라인 끝자락 대기 → 9초 쿨 뒷공간 침투, 박스 안 원터치 슛 0.62) · `target`(골문 앞 중앙 등지기, 공중볼 경합 +14, 받으면 **레이오프 패스** → 컷백·세컨볼) · `false9`(build/mid 에서 `V54.f9Drop 9` 만큼 하강, final 에서 7.6까지 침투).
- **기존 연결 유지**: inverted(안으로 접기) · regista/bpd(빌드업 드롭) · ifb(중원 접힘) · b2b/mezzala(하프스페이스 전진) · wingback(터치라인 오버랩) · sweeper(**골키퍼가 상대 진행도에 따라 최대 2.4 앞으로**, `gkTarget()`).
- **롤 보유 범위 확대**: 초기 1군 베테랑 10명에게 11종 롤을 하나씩 배정(`INITIAL_ROLE_MAP`), **상대 AI 스쿼드 전원**에게 `DS.pickRoleFor`. 전력 78 이상 강팀은 **레전드 1명** 보유(필살기를 후반 콘텐츠에서 실제로 본다). 롤 `gain` 은 표시용이라 OVR 은 변하지 않는다.
- 계측 `M.v54()` — `roleFrames`(역할별 프레임) · `poachRun` · `targetHold/targetLay/targetWin` · `f9Drop/f9Burst` · `lineupRoles`.

### ⑤ 레전드 전용 필살기 4종 — `js/data.js` `DS.LEGEND_SKILLS` · `js/match.js` `legendReady()`/`legendFire()`/`legendCutin()`
| 포지션 | 필살기 | 발동 지점 | 효과 |
| --- | --- | --- | --- |
| FW(ST·CF·LWF·RWF) | ⚡ 캐논 감아차기 | 슛 직전(24 이내, 62%) | 정확도 +14%p · xG ×1.35 |
| MF(AM·CM·DM) | 🎯 마에스트로 킬패스 | 스루패스 직전 | 패스 오차 ×0.14 · 15단위 더 깊은 침투 |
| DF(CB·LB·RB·LWB·RWB) | 🛡️ 절대 방벽 커트 | 우리 진영 1:1(진행도 0.70+) | 확정 클린 태클(72%) |
| GK | 🧤 신의 선방 | 실점 확정 슛 | 55% 확률로 선방 → 코너/골킥 |
- **경기당 팀 2회 · 최소 24초 간격**(`V54.legendMax/legendCool`). 발동 시 **황금 컷인 배너**(`.lcutin` — 스킬명·설명·얼굴·아이콘) + 링·스파크·카메라·해설. 선수 상세에는 `.lg-skill` 배지 + 히어로 칩.

### ⑥ 유소년 — 은 등급 이상만 · 시즌 1명 승격 · 21세 졸업 자동 매각 (`js/data.js` `YOUTH_POT_TIERS` · `js/game.js` `YOUTH_PROMO_MAX`/`youthGraduate()`)
- `YOUTH_POT_TIERS`: 동(70~78) **pct 0**(표시용 legacy) · **은 79~84 68% · 금 85~88 27% · 레전드 89~92 5%**. `YOUTH_POT_MIN` 70 → **79**. 40회 추첨 실측 동 0건.
- **1군 승격은 시즌 1명**(MVP 승격식 + 수동 승격 합산, `S.youth.promoN/promoSeason`). 유소년 탭 헤더 `승격 1/1`, 버튼 `1군 승격 (1명 남음)` / `승격 마감 1/1`.
- **졸업 자동 매각**: 시즌이 바뀔 때 21세 이상 유소년은 `youthGraduate()` 로 **`(OVR−40)² × 4.2 + (잠재−OVR) × 70 + 골×60`**(최소 600, 100단위 반올림) 이적료를 받고 사라진다. `S.youth.gradLog`(최근 12명)·`S.log`·토스트·`S.gradNotice`, 유소년 탭에 **🎓 졸업 자동 매각** 표. 실측 OVR 62~68 → 3,600~4,000.

### ⑦ 레벨업 보상 — `js/data.js` `DS.levelBonusApply()` · `DS.ensureLevelBonus()` · `js/game.js` `growthHTML()`
- v53에서 `growOnLevel` 이 잔량 0.02~0.03 보조로 약해진 것을 **8대 세부 스탯 보너스(`p.subB`)** 로 되돌렸다. **OVR·잠재 상한은 불변**(`potOf` 그대로) — 완숙 곡선(v53)과 충돌하지 않는다.
- **레벨마다** 포지션·롤의 주 스탯(`DS.keySubOf`) +1~2(28% 확률 +2). **Lv.3** 롤 없으면 **자동 롤 각성**(`pickRoleFor`), 이미 있으면 `p.role3` → 패스 오차 ×0.96 · 체력 소모 ×0.965. **Lv.5** 특화 +2 + `p.lv5`(슛 정확 +0.8%p). **Lv.8** 마스터 +1.
- 상세 `GROWTH` 에 **`다음 레벨` 줄**(예: `Lv.3 — 롤 각성 해금 + 결정력 +1`, `Lv.3 ✓ Lv.5 · Lv.8 ·`) · 결과서 EXP 줄 아래 `🎁 결정력 +1` · 레벨업 토스트.
- 옛 세이브는 `ensureLevelBonus()` 로 현재 레벨만큼(레벨당 +1 상한 8 + 마일스톤) 한 번만 지급(`p.mileV = 54`).

### ⑧ 검증 — `scripts/v54_check.py` · `scripts/v54_sim.py`
- **로컬 `python3 scripts/v54_check.py preview/v54 all` → 58/58 PASS** — stat 7 · level 9 · youth 8 · role 5 · legend 10 · match 8 · oldsave 6 · layout 10 (role+legend 은 role 모드가 함께 돈다).
- `scripts/v54_sim.py` — 62v62/70v60 득점·0:0·슛·xG + **`M.v54()`**(박스 안 비중·컷백·원터치·포처/타겟/폴스나인·필살기·롤 종류). `BUILD=53 BUST=55` 로 v53 기준선 대조(2.50골 · 0:0 7% · 슛 12.1 · 박스 13.9%).
- 옛 세이브(v53 흉내: `subB`/`mile` 없음 · `aptV 53` · 레벨 6) → `mileV 54` 보정·세부 스탯 보너스 지급·적성 재계산·유소년 새 필드 보정, 오류 0. **외발 좌우 적성 차이 2점 이상 47/47 통과**.
- 844×390 5탭·클럽 3서브탭 가로 넘침 0 · 915×412 0 · 390×844 회전 안내 · 90분 완주(실시간 `qaTurbo` + ×3, 하프타임 '그대로 후반 시작' 클릭) · 결과서 · `__DS_ERRS 0` · pageerror 0 · 4xx 0.
- `preview/v54/` — `v54-detail-sub8` · `v54-detail-level` · `v54-market-sub8` · `v54-youth` · `v54-youth-limit` · `v54-youth-graduate` · `v54-legend-cutin` · `v54-legend-detail` · `v54-match-live` · `v54-match-report` · `v54-rotate-390x844` · 라이브 `v54-live-home`
- **라이브 `URL='https://hojin8811-dev.github.io/Dot-soccer/?v=54&b=56' python3 scripts/v54_check.py preview/v54 live` → 4/4 PASS** — 자산 md5 **8/8 일치** · 8대 스탯·유소년 79~·마일스톤 · sw 캐시 `dot-soccer-v54-20261201` · 콘솔 0.
- **70v60 실측(20경기)**: 70/20/10% · **1.75:0.20(1.95골)** · 0:0 15% · 슛 7.9:5.9 · xG 1.88:0.41 · 박스 안 67% — v52 기록(70/22/8 · 2.05:0.35 · 2.40골)과 같은 자리.

### ⑨ 손보는 법 (v54)
- **박스 안 비중** → `V54.boxD`(박스 깊이) · `assignBoxSlots()` 슬롯 거리 4개 · `V48.penK/penMin` · `V48.shotMid/shotFar`.
- **득점** → `V50.finK` 한 값(현재 0.55). **0:0 비율**도 이 값이 가장 크게 흔든다.
- **컷백** → `V54.cutK/cutKDeep/cutShot`.
- **롤 움직임** → `attackTarget()` 의 `mr === 'poacher'|'target'|'false9'` 블록, `V54.poachRun/targetHold/f9Drop`.
- **필살기** → `V54.legendMax/legendCool/legendShotAcc/legendShotXg/legendSaveK/legendWallK`.
- **레벨 보상** → `DS.keySubOf`(어떤 스탯을 밀지) · `DS.levelBonusApply`(수치·마일스톤) · `DS.levelRewardText`(문구).
- **유소년** → `DS.YOUTH_POT_TIERS`(등급 확률) · `YOUTH_PROMO_MAX`(승격 수) · `YOUTH_GRAD_AGE`(졸업 나이) · `youthGraduateFee()`(이적료).

## 2-22. v53 — 클럽하우스 시설 정리 · 클럽 3탭 · 등급별 완숙 · 자리 적성 (`?v=53&b=55`, 2026-12-01)

### ① 왜 — 유저 지시 3건 (한 버전에 묶음)
- **"클럽하우스 키우기 뭐 이런 거 있는데, 그런 것보다는 일단 그걸 없애는 게 나을 것 같아. 별로 필요가 없어, 우리 게임에."** → 클럽하우스 **탭과 시설 키우기만** 제거(1번안). 다만 v42에서 같이 들어온 **전술 연구소·스폰서·1:1 멘토링**은 알짜라 버리지 않고 **구단·유소년 탭으로 재배치**.
- **"유소년 등급별 완숙 나이"** — 동 26~27 · 은 25~26 · 금 24~25 · 레전드 22~23세. 높은 등급이 더 빨리 완성되고, 일찍 완성했다고 일찍 노쇠하지는 않게(32세 하락 유지).
- **"주 포지션 아닌 곳에 대하여 에러율 대폭 향상… 스트라이커인데 CF, CB인데 LB로 갔을 때 페널티"** → 적성 4단계 페널티를 경기 엔진에 직접 연결.

### ② 클럽하우스 시설 제거 · 3탭 — `js/game.js`
| 항목 | v52 | **v53** |
| --- | --- | --- |
| 클럽 서브탭 | 구단 · **클럽하우스** · 유소년 · 기록·성장 (4) | **구단 · 유소년 · 기록·성장 (3)** |
| 시설 카드 `facilityCardHTML()` | Lv.1~10 · 명성 게이트 · 건설/강화 버튼 | **삭제** (함수·확인 모달 `facilityConfirm`·`doFacility`·`paintFacilities`·액션 `facility`/`facilitygo`까지) |
| 시설 레벨 `facLv()` | `S.facilities[key]` | **고정 기본값** `FAC_BASE = { training:4, medical:2, shop:4, fanclub:4, cafe:3, academy:4 }` — 옛 세이브의 시설 레벨은 **읽지 않되 지우지도 않는다**(되돌릴 여지) |
| 시설이 주던 효과 | 레벨에 비례 | 같은 값을 **기본값으로 상시 적용** — 특훈 +32% · 경기 후 회복 +14(경기당 -6~10) · 경기 부수입 +280 · 승리 팬 +48% · 각성 비용 완화 |
| 명성 카드 해금 문구 | 시설 Lv.6/8/10 해금 | **관중 수익형 스폰서(2) · 이적시장 특급 매물+코치 2명(3) · 코치 3명+매치데이 최대(4)** — 실제로 열리는 것만 |
| 코치 슬롯 `coachSlotsNow()` | 아카데미 Lv.6/8에서 1→2→3 | **명성 Lv.3(전국구) 2명 · Lv.4(아시아 명문) 3명**, 이미 전직한 코치는 줄지 않게 `max(계산, 보유)` |
| 초보 가이드·힌트 | "시설은 훈련장 → 메디컬룸 → 아카데미" | **"감독 스킬 → 전술 연구소 → 스폰서"** 로 교체 (도감 3단계, 클럽 1줄 힌트, 홈 4단계) |
| 알짜 기능 위치 | 클럽하우스 탭 | **전술 연구소 + 스폰서 계약 + 기본 스폰서 → 구단 탭**(감독실 바로 아래) · **1:1 멘토링 → 유소년 탭**(아카데미 카드 아래) |
| 옛 세이브 | `v42.sub = 'house'` | 로드 시 **'team'으로 fallback**, 시설 Lv.9 세이브도 에러 0으로 열린다(검증) |

- **밸런스 근거**: 의료 시설을 Lv.4(+28)로 두면 경기 소모(-6~10)를 크게 넘겨 컨디션 관리가 사라지므로 회복만 **Lv.2(+14)** 로 낮췄다. 나머지(훈련·상업·아카데미)는 Lv.4 기준.

### ③ 등급별 완숙 곡선 — `js/data.js` `DS.MATURE` · `DS.devTick`
| 등급 | 완숙 목표 | 속도 표기 | 18세 유소년 실측(6회 평균, 2군 2시즌 → 1군) |
| --- | --- | --- | --- |
| 동 | **26~27세** | ×1.00 | 19세 60 → 22세 65 → **26세 71.8(잠재 73) → 27세 73** |
| 은 | **25~26세** | ×1.18 | 19세 61 → 23세 72 → **26세 80(잠재 80)** |
| 금 | **24~25세** | ×1.38 | 19세 64 → 22세 74 → **25세 84.3(잠재 85)** |
| 레전드 | **22~23세** | ×1.75 | 19세 68 → 22세 85 → **23세 90(잠재 91) → 24세 91** |
- **방식**: 성장의 중심을 '레벨업 1회'에서 **경기 1회(DS.devTick)** 로 옮겼다. 선수마다 `p.devPlan`(그 시점 OVR·잠재·완숙까지 남은 경기 수)을 잡고, **완숙 목표 나이까지 잠재로 가는 직선**을 그어 매 경기 모자란 만큼만 올린다(한 경기 상한 0.4 OVR). 레벨업·특훈이 직선보다 앞서면 성장을 쉬어 가므로 **목표 나이가 지켜지고**, 잠재가 큰 레전드도 늦어지지 않는다.
- **레벨업은 보조로 축소**: `growOnLevel`의 스탯 성장 0.38 → 0.02~0.03(감독 성향 배분은 유지). 잠재 상한 근처에서 '능력치 1점이 남은 잠재보다 커서 막히는' 문제는 **남은 잠재에 맞는 능력치 칸을 골라** 마무리(그래서 레전드가 90→91까지 도달).
- **전성기 유지**: 나이 단계(급성장 21 / 성숙 27 / 정체 31 / 하락 32+)는 그대로. 레전드는 22~23세에 완성돼 **32세까지 9시즌을 최고 OVR로** 뛴다(실측: 24세 89 → 31세 89 → 32세 87 → 33세 80).
- **유소년 ×2.2(21세까지)·`YOUTH_AGE_MAX` 구조는 그대로** — EXP(레벨) 쪽에만 걸린다.
- **화면**: 선수 상세 `성장 이력`에 **완숙 목표 / 단계 / 게이지**(성장 중·완숙 구간·전성기 유지·하락기), 헤더 배지 · 유소년 카드에 `완숙 25~26세 (준조숙)` 표기.

### ④ 자리 적성 4단계 페널티 — `js/data.js` `DS.aptPenalty` · `js/match.js`
| 단계 | 조건 | 패스 오차 | 슈팅 정확 | 볼 흘림 | 수비/태클 | GK 실책 |
| --- | --- | --- | --- | --- | --- | --- |
| 0 주 포지션 | `slotPos === p.pos` (5,000원 변경 포함) | ×1.00 | 0 | 0 | ×1.00 | 0 |
| 1 적성 우수 | 적성 9~10 | ×1.02 | -0.5%p | 0.4% | ×0.99 | 0 |
| 2 인접 | 적성 7~8 | **×1.28~1.40** | **-4~7%p** | 2.0~4.5% | ×0.93~0.96 | 5~10% |
| 3 비적성 | 적성 4~6 | **×1.70~2.05** | **-12~18%p** | 6.0~11.5% | ×0.84~0.91 | 24~34% |
| 4 딴 자리·GK↔필드 | 적성 1~3 | **×2.40~2.80** | **-20~26%p** | 15~24% | ×0.72~0.80 | 45~58% |
- **적성표 세분화(`makeAptitude`)**: 주 8~9 · 인접(APT_NEAR) 6~8 · 같은 줄 다른 자리 4~6 · 먼 자리 1~3 · GK↔필드 1~2 (실측 평균 — 주 8.52 / 인접 5.97 / 같은 줄 4.18 / 먼 자리 2.08). 옛 세이브는 `DS.ensureAptitude`가 **한 번만** 새 기준으로 다시 잡고, **5,000원으로 바꾼 포지션은 9 유지**.
- **엔진 연결**: `kickPass` err · `shoot` acc/xg · 리시버 트래핑 실패(`볼 흘림` 말풍선, 공이 루즈볼로) · `tryTackle` defSkill · `resolveShot` GK 실책. 교체 투입도 `mkPlayer`가 새 자리 기준으로 다시 계산.
- **화면**: 스쿼드 토큰에 `!`/`△` 배지 + **자리 적성 경고 카드**(비적성 N명·인접 N명, 선수·자리·적성·패스 오차), 선수 상세에 `선발 CB — 주 포지션 · 페널티 없음` 한 줄, 교체창 IN 목록에 그 자리 적성 숫자, 초보 도감 '적성' 항목 갱신.
- **밸런스**: 정상 배치(11/11 티어0) 90분 실측 **1.67골**(3경기 1·1·3, 슛 9.3) — v52 같은 조건 **1.50골**과 같은 대역. 자리 밖 10명 배치 대조 — **xG 1.76 → 0.13 · 슛 7 → 1 · 볼 흘림 0 → 5회**로 확실히 갈린다.

### ⑤ 검증 (로컬 61/61 · 라이브 5/5 · 실플레이 1경기)
- **로컬 `python3 scripts/v53_check.py preview/v53 all` → 58/58 PASS** — club 14 · youth 16 · apt 17 · regress 5 · layout 11 · 공통 2.
- **라이브 `URL='https://hojin8811-dev.github.io/Dot-soccer/?v=53&b=55' python3 scripts/v53_check.py preview/v53 live` → 5/5 PASS** — 자산 md5 **8/8 일치** · 클럽 3탭·연구소 26행·MATURE(22) · 유소년 완숙 표기 · 콘솔 0 · 4xx 0.
- **라이브 실플레이**(`scripts/v53_live.py`, 844×390): 클럽 탭을 실제로 눌러 이동 → 3탭·재배치 확인, 자리 밖 배치 후 **경고 카드(비적성 10명)**, [자동 배치] → **90분 완주 1:0 · 슛 5:1 · xG 1.17:0.08 · 점유 55.8%** · `__DS_ERRS` **0**.
- `scripts/v53_pace.py` — 등급별 완숙 표(위 ③) · `scripts/v53_regress.py` — v52/v53 같은 조건 90분 대조(v52 1.50골 10.2슛 / v53 1.62골 10.4슛) · `scripts/v53_smoke.py` — 탭 렌더·콘솔 0.
- 옛 세이브(house 탭·시설 Lv.9) 로드 정상 · 844×390·915×412 가로 넘침 0 · `preview/v53/` 캡처 19장(라이브 4장 포함).
- **알려진 변화(의도)**: 초기 스쿼드의 적성표를 새 기준(주 7~8)으로 다시 잡으면서 표시 전력이 v52보다 약 +4 올랐다(예전엔 적성표를 45%로 깎아 2~6이었다). 그만큼 2부 초반이 조금 쉬워진다 — 원하면 다음 버전에서 초기 적성을 낮추거나 상대 전력을 올려 조정.

## 2-21. v52 — 1.42배 중계뷰 · 선수 원 축소 · 넓은 대형 (`?v=52&b=54`, 2026-12-01)

### ① 왜 — 유저 지시
- 유저가 시안(`downloads/pitch_zoom_mockup_b_small.png`)을 보고 **"응 좋아 근데 선수들이 뭉쳐있는거 같네 더 퍼지게하면 좋을듯"** 이라 답했다. → ㉠ 경기장을 1.42배 당긴 중계뷰 ㉡ 선수 원을 작게 ㉢ 대형 자체를 넓게, 세 가지를 함께.
- 시안과 구현의 차이(그림 AI 시안 vs Canvas 코드)는 이 프로젝트에서 반복 지적된 부분이다 — **"왜자꾸 시안이랑 틀려?"** 가 나오지 않도록 `preview/v52/` 실경기 캡처로 직접 대조했다.

### ② 경기장 1.42배 확대 중계뷰 · 부드러운 추적 — `js/match.js` 상수 + `updateCamera()` + `camClampToView()`
| 상수 | v51 | **v52** | 뜻 |
| --- | --- | --- | --- |
| `CAM_Z0` | 1.15 | **1.42** | 중계뷰 기본 프레임 |
| `CAM_Z_CHANCE` | 1.20 | **1.50** | 박스 25m 이내·슛 찬스 |
| `CAM_Z_GOAL`·`CAM_Z_PK`·`CAM_Z_SHOT`·`CAM_Z_FINAL`·`CAM_Z_FK`·`CAM_Z_SET` | 1.26·1.24·1.22·1.19·1.18·1.16 | **1.56·1.52·1.51·1.48·1.46·1.44** | 골·PK/코너·슛·마무리·프리킥·기타 세트피스 (기본 프레임 비율에 맞춰 함께 키움) |
| `CAM_Z_FULL` | 1.0 | **1.0** | 전체뷰(토글)는 그대로 — 피치 전체를 한눈에 |
- **카메라 리드(공 진행 방향 미리 보기)**: `camLead` 저역통과(계수 3.0) — `vx×1.9`(최대 ±7% W)·`vy×0.55`(최대 ±3.5% H). 1.42배에서는 화면이 좁아 롱패스·역습이 프레임을 금방 벗어나므로 리드를 키우고, 공이 멈추면 리드도 서서히 풀린다(역습·롱패스에 거리감·속도감).
- **패닝 반응**: `k` 5.0 → **6.2**(프레임당 ≈0.10), 줌 `kz` 3.2 → **3.4**(여전히 느리게).
- **세로(피치 폭) 잠금 — 이번 버전의 핵심 수정**: 예전 `camClampToView()`는 캔버스 전체(`0~H`)로 클램프했다. 1.42배에서는 화면 높이(≈225px)가 잔디 구간(≈189px)보다 조금 큰 정도라, 공을 따라 `cam.y`가 움직이면 **관중석이 화면 위쪽 절반을 덮었다**(첫 캡처에서 확인). 지금은 `PROJ.farY~nearY`(±3% 여유) **잔디 밴드 안에서만** 세로 이동을 허용하고, 밴드가 화면보다 작으면 밴드 가운데에 고정한다 → `cam.y`가 196.5로 고정되고 **가로로만 팬**한다(실제 중계 카메라와 같은 움직임). 전체뷰(`cam.z ≤ 1.001`)는 예전 클램프 그대로.
- **실측(로컬 844×390, 25초 표본 26개)**: `cam.x` **208~408(폭 200px)** · `cam.y` **196.5 고정** · `cam.z` **1.42~1.49** · 캔버스 616×320.
- **검증 픽셀 계측**(캔버스를 세로 8띠로 나눠 '초록(잔디)' 비율): 밴드 잠금을 끈 사본과 v52를 **0.6초×30표본**으로 비교 — 화면 **맨 위 띠의 잔디 비율 평균 24%(0~93%) → 80%(72~96%)**, `cam.y` **164~310 → 196 고정**. (찬스 줌 1.50에서는 화면이 더 좁아져 위 띠가 72~75%까지 내려간다 — 관중석 몇 px은 중계 화면처럼 남는다.) 전체뷰는 의도대로 상단 두 띠 0% = 관중석.

### ③ 선수 원 축소 · 글자 밸런스 — `js/match.js` `tokenScale()` · `txtScale()` · `ballBaseR()`
| 항목 | v51 | **v52** |
| --- | --- | --- |
| `TOKEN_SCALE_BROADCAST` | 0.87 | **0.62** |
| `TOKEN_SCALE_FULL` | 1.0 | **0.82** |
| 화면상 토큰 지름(844×390) | 23.2px | **20.5px** |
| 피치 대비 토큰 크기 | 기준 | **약 29% 작게**(0.62/0.87) |
- **말풍선·이름표 글자는 토큰만큼 줄이지 않았다** — 읽혀야 하니까. `txtScale()`(중계 0.84 / 전체 0.94)를 말풍선 폰트·박스 높이·이름표 폰트에만 곱했고, 최소 클램프를 7→6px·11→10px로 낮춰 축소가 실제로 먹게 했다.
- **공 반지름** `ballBaseR()` = `max(3.1, W/108 × 0.66)` — 예전 `max(4.4, W/108)` 그대로 두면 1.42배 확대에서 **공이 선수 얼굴만 해졌다**. 토큰 축소 비율에 맞춰 같이 줄였다(`M.ballScreen().r` 도 같은 함수 사용).

### ④ 선수들이 덜 뭉치고 넓게 퍼지게 — `js/match.js`
| 위치 | v51 | **v52** |
| --- | --- | --- |
| `SEP_K` (하드 분리) | 1.30 | **1.38** |
| `groupLanes()` 라인 안 좌우 간격 | DF 9.5 / MF·FW 9.0 | **DF 11.0 / MF·FW 10.4** |
| `blockOf().widthK` (수비 라인 폭) | `0.93 + (폭−60)/100×0.30` clamp 0.82~1.06 | **`1.00 + …×0.36`** clamp 0.86~1.18 |
| `bankYOf()` 의 MF·FW 전후 간격 | `bank×1.16` · FW `×2.18` | **`bank×1.30`** · FW **`×2.34`** |
| `defendTarget()` 공 쪽 pull | 6 | **5.2**(트랩 3 → 2.6) |
| `attackTarget()` 공 쪽 압축 kx/ky | DF 0.11/0.06 · MF 0.12/0.08 · FW 0.09/0.09 | **DF 0.09/0.05 · MF 0.10/0.065 · FW 0.075/0.075** |
| `attackTarget()` 폭 `spread` | `1.00 + 폭/100×0.52` | **`1.06 + 폭/100×0.60`** |
| `pressConfig()` 압박 반경 | `8.2 + press×0.165`(카드 0.185) | **`7.6 + press×0.150`**(카드 0.170) |
| `assignSupport()` 지원 삼각 거리 | `supportGap×1.16` | **`×1.26`** |
- 압박 **인원 상한은 그대로**(기본 2, 총공세+전방압박·카드 3) — 한꺼번에 4~5명이 공에 몰리던 것은 반경이 넓어서였고, 반경을 줄여 "1~2명이 붙고 나머지는 존 유지"가 화면에서 지켜진다.
- **계측기 `M.v52()`** (화면 px 기준 — 줌·토큰 크기와 무관하게 체감 밀집도를 잰다): `nnPx`(같은 편 최근접 동료 거리) · `nnMin` · `nearPairPct`(토큰 지름×1.30 안에 붙은 쌍 비율) · `ballNear`/`ballMax`/`crowdPct`(공 주변 인원) · `widthAvg`/`widthMax`(필드 플레이어 |x−50|) · `lineDF/lineMF/lineFW`(홈팀 3줄 평균 y). 62v62 50경기 표본:

| 지표 | v51 | **v52** |
| --- | --- | --- |
| 붙어 있는 쌍(`nearPair%`) | 2.9% | **1.0%** |
| 그중 수비–공격 쌍(`opPair%`) | 1.7% | **0.6%** |
| 최근접 동료 최소 거리(`nnMin`) | 25.5px | **27.3px** |
| 좌우 폭(`widthAvg`) | 20.2 | **21.0** |
| FW 라인 y(홈) | 45.1 | **42.5** (DF 80.3과의 간격 확대) |
| 공 주변 2.4지름 안 인원(`ballNear`) | 4.51 | **4.33** |

### ⑤ 밸런스 — `scripts/v52_sim.py` (v48~v51 회귀 포함)
| 대진 | 경기 | 승/무/패 | 득점 | 0:0 | 슈팅 | 박스 비중 | xG |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 62v62 (v52) | 50 | 36 / 32 / 32% | **1.10:0.86 (1.96골)** | 14% | 6.3:6.1 | 14.8% | 1.02:1.01 |
| 62v62 (v52, 추가) | 30 | 30 / 33 / 37% | 2.43골 | 7% | 6.0:7.0 | 13.4% | 0.98:1.09 |
| 70v60 (v52) | 40 | **70 / 22 / 8%** | **2.05:0.35 (2.40골)** | 10% | 8.0:4.9 | 13.0% | 1.84:0.39 |
| 62v62 (v51 기준선) | 30 | 30 / 33 / 37% | 2.33골 | 3% | 6.2:5.6 | 12.7% | 1.10:1.01 |
- v51 문서 기준 62v62 **2.10골 · 0:0 7%(60경기)** → v52 합산 80경기 **2.14골** — 평균 골 수·0:0 범위(3~14%) 안. 70v60도 v50 기록(2.61 · 승률 72%)과 같은 자리.
- **회귀**: v48 공중 크로스 2.33 → **2.62**/경기 · 마무리 슛 1.2 → 1.4 · v49 4종(패리 1.12 · 스위퍼 3.96 · 원투 2.9) 모두 발동 · v50 **인플레이 텔레포트 0건**(`jump 0`) · 루즈볼·스핀·마중 유지.

### ⑥ 검증 — `scripts/v52_check.py` (로컬 844×390)
- `view` **12/12**: 줌 1.42 · 토큰 0.62 · 전체뷰 기준 1.0 · 캔버스 616×320 · **8띠 모두 잔디 86~100%** · 22명 · 화면 토큰 지름 20.5px(< v51 23.2px)
- `cam` **8/8**: `cam.x` 팬 폭 **200px** · 줌 1.42~1.49 · `cam.y` 196.5 고정 · 26표본
- `full` **8/8**: 전체뷰 줌 1.0·토큰 0.82·피치 전체 · 중계뷰 복귀 1.42
- `layout` **17/17**: 844×390·915×412 4탭 + 경기 화면 가로 넘침 0 · 피치가 사이드바 침범 안 함 · 390×844 회전 안내
- `regress` **11/11**: 4탭 렌더 · 하프타임(46분) · **90분 완주(clock 90, 2:0)** · 끝까지 중계뷰 유지 · pageerror 0 · 콘솔 0 · 4xx 0 · `__DS_ERRS` 0
- **스크린샷 `preview/v52/`**: `v52-broadcast-844x390` · `v52-play1~3-844x390` · `v52-camera-844x390` · `v52-full-844x390` · `v52-match-844x390` · `v52-match-report-844x390` · `v52-home-844x390` · `v52-rotate-390x844` · `v52-live-match-844x390`
- **라이브 검증(`?v=52&b=54`, `v52_check live`)** — **16/16 PASS** · **md5 8/8 일치**(index·data·pvp·match·bgm·game·style·sw) · sw 캐시 **`dot-soccer-v52-20261201`** · 라이브 실동작(중계뷰 **zoom 1.42**(찬스 1.49) · **tokenScale 0.62** · `cam.y` 196.5) · pageerror 0 · 콘솔 0 · 4xx 0 · `__DS_ERRS` 0.
- **라이브 밸런스(62v62 30경기)**: **2.50골** · 0:0 3% · 승/무/패 40/17/43% · 슈팅 6.6:6.4 · 박스 12.4% · xG 1.07:1.15 · **텔레포트 0** · `nearPair%` 1.0 · `widthAvg` 21.0 · `lineDF/MF/FW` 80.3/58.9/42.3.

### ⑦ 손보는 법 (다음에 조정할 때)
- **더 당기고/덜 당기고** → `CAM_Z0`(기본)·`CAM_Z_CHANCE`(찬스)만. 상황별 줌은 `CAM_Z_GOAL`~`CAM_Z_SET`.
- **선수 원 크기** → `TOKEN_SCALE_BROADCAST` / `TOKEN_SCALE_FULL`. 글자는 `TXT_SCALE_*`.
- **더 퍼지게** → `SEP_K`(붙어 있는 쌍 비율) · `bankYOf` 의 `×1.30`/`×2.34`(줄 간격) · `groupLanes` gap(라인 안 간격) · `spread` 계수(폭). **덜 퍼지게**는 반대로.
- **너무 헐거워 패스가 안 이어지면** → `attackTarget` 의 `kx/ky`(공 쪽 압축)를 조금 올리고 `SEP_K`를 1.32~1.35로. 확인은 `python3 scripts/v52_sim.py` + `M.v52()`.

## 3. 실제로 확인한 값 (2026-11-28, 로컬 `python3 -m http.server` + Playwright Chromium 844×390)

| 항목 | 결과 |
| --- | --- |
| 공식전 90분 완주 (844×390) | **완주** — `clock 90`, `DS.Match.phase ended`, `running false`, 결과서 표시 |
| 공식전 90분 완주 (844×360) | **완주** — `phase ended`, 선수 22명, 결과서 표시 |
| 터보 1경기 소요 (qaTurbo + ×3) | **57.7초** |
| fps | **60.1 ~ 60.4** (844×390) · **59.8** (844×360) |
| 콘솔/페이지 오류 | `window.__DS_ERRS` **0** · pageerror **0** · HTTP 4xx/5xx **0** · 콘솔 error **0** |
| 초상화 토큰 | 피치 22명 **`portraitsReady 22 / portraitsTotal 22`** — **5회 연속 22/22**(중복 얼굴 정리 `faceDupes` 0~1명) |
| 상세창 초상화 | `assets/portraits/pNNN.png` **naturalWidth 400** 로드, 404 0 |
| 세로 회전 안내 (390×844) | `#rotate` `display:flex` / `opacity:1` |
| 커스텀 전술 엔진 반영 | 라인100→`lineY.home 66.7` / 라인0→**80.7** · 압박100→`press.home 99.8` / 0→**81.8** · `line_changed/press_changed/lineY_changed` 모두 true |
| 코치마크 | 열림·`paused true` → 4단계 → 완료 시 `tut.done true`·오버레이 닫힘·`paused false`·**2번째 경기 `open:false`** |
| 팀 분위기 | 사기74+3연패 뒤 2연승 → `상승세 80`, 결정력 **×1.024**, formFactor 1.072 |
| 옛 v37 세이브 로드 | `ctac {50,50,50}` · `tut.done true` · `form []` · `dev/expTotal` 보정 · 오류 0 |
| 오프사이드 재현 (`M.debugOffside('home')`) | `type indirect` (v33 수정 유지) |
| v35 사이드 AI 계측 | 레인 **L23.8 / C52.5 / R23.7%** · 전환 패스 24 · 대각 35 · 크로스 3:1 · 컷백 1 · 측면 진입 3:2 |
| 밸런스 샘플 3경기 | **5골 · 0:0 0회** (2:1, 1:1, 0:1) |
| **라이브 90분 완주** (`?v=38&b=37`, 844×390) | **완주** — `clock 90`·`matchPhase ended`·`running false`, **fps 60.1**, 토큰 **22/22**, `__DS_ERRS` 0·콘솔 0·404 0 (`preview/v38/v38-live-result.png`) |
| 라이브 코치마크 | 새 세이브 첫 공식전에서 열림·`paused true` → 4단계 넘겨 `tut.done true` |
| 라이브 상세창 · 비교 카드 | 초상화 `naturalWidth 400` · 잠재 게이지 표시 · 이적시장 비교 **6행** (`v38-live-detail.png` · `v38-live-market.png`) |
| 라이브 자산 | `js/match.js?v=38&b=37`·`game.js`·`data.js`·`css/style.css` **200** · `assets/portraits/p01.png`·`p250.png`·`portraits/head/p500.png` **200** · 배포 반영 폴링 10.6초 |

검증 스크립트:
- `python3 scripts/v38_regress.py [출력폴더] [all|844x390|844x360|390x844]` — **v37 정식 하네스(`v37_full.py`)를 v38용으로 확장**. 새 세이브에서 `S.tut.done=true`(복귀 유저)로 세팅한 뒤 844×390·844×360 90분 완주와 390×844 회전을 확인한다.
- `python3 scripts/v38_full.py [출력폴더] [all|844x390|rotate|oldsave]` — 코치마크·전술 계수·90분 완주·회전·옛 세이브
- `python3 scripts/v38_smoke.py [출력폴더]` — 상세창(마이팀·클럽·이적시장 비교)·전술 저장·분위기 카드
- `python3 scripts/v38_balance.py` — 3경기 밸런스 샘플
- `python3 scripts/v38_visual.py [출력폴더]` — aside·상세 하단·비교 카드 캡처
- **v38b** `python3 scripts/v38b_check.py [출력폴더] [all|squad|match|rotate]` — 마이팀 레이아웃 계측(844×390·915×412)·90분 완주·공 클로즈업·회전·오류/토큰
- **v38b** `python3 scripts/v38b_balance.py [경기수] [컨디션] [사기]` — 동일 OVR 62 대칭 무조작 시뮬(기본 10경기)
- **v38b** `python3 scripts/v38b_squad.py [출력폴더] [태그]` — 마이팀 레이아웃 계측 3뷰포트(전/후 비교용)
- **v38b** `python3 scripts/v38b_opp.py` — 상대 스쿼드 실제 OVR vs 표기 strength, 유저 초기 11명 OVR
- **v38b** `python3 scripts/v38b_big.py` — 1920×1080 마이팀 캡처
- **v39** `python3 scripts/v39_balance.py [홈OVR] [원정OVR] [경기수]` — 전력차·득점 밸런스(인자 없으면 62/62·70/60·80/60)
- **v39** `python3 scripts/v39_pace.py` — 라운드별 성장 페이스(1군 3등급 · 유소년 · 22세 유소년출신)
- **v39** `python3 scripts/v39_check.py [출력폴더]` — 90분 완주·교체 연출·신규 카드·회전·오류/토큰
- **v39** `python3 scripts/v39_smoke.py [출력폴더]` — 카드 18종/일러스트·잠재 구간·상세창 OVR 게이지·덱 모달
- **v39** `python3 scripts/v39_youth.py` — 유소년 승격/보충/18명 규칙
- **v39** `python3 scripts/v39_diag.py [홈OVR] [원정OVR] [경기수]` — 한 경기의 구간 분포·액션·점유 덤프
- (환경 메모) 이 워크스페이스는 `PLAYWRIGHT_BROWSERS_PATH=/workspace/.cache/pw-browsers` + `LD_LIBRARY_PATH=/workspace/.cache/syslibs/usr/lib/x86_64-linux-gnu` 가 필요하다. 로컬 체크아웃은 sparse 라 `icons/` 가 없어 아이콘 404가 찍힌다(라이브에는 있음).

v38b 확인값 (2026-11-28, 로컬 Playwright Chromium):
| 항목 | 결과 |
| --- | --- |
| 마이팀 레이아웃 844×390 | 전술판 **242px**·벤치 bottom **382**(화면 안) · `main` 스크롤 **0** · 오른쪽 열만 **439** 스크롤 |
| 마이팀 레이아웃 915×412 | 전술판 **264px**·벤치 bottom **404** · `main` 스크롤 **0** · 오른쪽 열 **405** |
| 마이팀 레이아웃 1920×1080 | 전술판 **713px**(66vh 상한) · 벤치 화면 하단 고정 |
| `.sq-syn` | `display:block` · 칩 높이 18px 4개 · 설명 `.syn-fx` 12~24px(2줄) 안 잘림 |
| 공식전 90분 완주(844×390) | **clock 90 · running false · 결과서 0:0**(슈팅 3:1 · xG 0.4:0.1) · **fps 58.8** · 토큰 **22/22** |
| 오류 | `window.__DS_ERRS` **0** · pageerror **0** · 콘솔 오류는 아이콘 404 1건(sparse 체크아웃 한정) |
| 세로 390×844 | `#rotate` `display:flex` · 문구 정상 |
| 대칭 밸런스(OVR 62 vs 62, 컨디션 80·사기 66) | 60경기 **19승 28무 13패(35:26)** · 60경기 **21승 31무 8패(38:20)** · 슈팅 275:166 / 251:185 |
| 대칭 밸런스(컨디션 45·사기 40) | 60경기 **18승 30무 12패(30:21)** — 폼 페널티가 걸려도 홈이 무너지지 않음 |
| 실제 새 세이브 3경기(선발 평균 58 vs 2부 60~71) | 0승 **(0:0, 0:1, 0:0)** · 슈팅 2:3 / 1:2 / 3:6 — 로스터 격차가 체감 약세의 주 원인 |
| **라이브** (`?v=38&b=38`, 844×390) | 마이팀 전술판 **242px**·벤치 bottom 382·`main` 스크롤 0 · **90분 완주**(clock 90·0:0·슈팅 2:0) · **fps 61** · 토큰 **22/22** · `__DS_ERRS` **0** · 콘솔 오류 **0** · HTTP 4xx **0** (`preview/v38b/v38b-live-squad-844x390.png`·`v38b-live-ball-zoom.png`) |
| 라이브 자산 | `css/style.css?v=38&b=38`·`js/match.js`·`js/game.js`·`sw.js` **200** · `assets/portraits/head/p500.png` **200** · 배포 반영 7회 폴링(~40초) |

v39 확인값 (2026-11-28, 로컬 Playwright Chromium 844×390 · `?v=39&b=39`):
| 항목 | 결과 |
| --- | --- |
| 전술 카드 | **18종** · fx 키 18개 전부 고유 · 일러스트 SVG 18/18 생성 · 덱 모달 `.deckrow` **18행** · 신규 6종 선택 가능 |
| 신규 카드 발동 | `false9/invert/counter/target/parkbus/jokersub` 전부 `qaCard` true · 버프 6개 동시 활성 · 컷인·오버레이 렌더(프레임 402회) |
| 오픈 찬스 슈팅 | 오픈 찬스 6회 → 슛 6회(100%) · 공격 3분의 1 백패스 시도 0 |
| 대칭 밸런스 (62 vs 62, 30경기) | **43승/17무/40패% · 2.03골 · 0:0 3% · 슈팅 5.2:4.3 · xG 1.18:0.84 · 점유 50.7%** |
| 전력차 (70 vs 60, 18경기) | **78% 승 · 1.94:0.56 · 슈팅 6.9:3.8 · 점유 52.9%** |
| 전력차 (80 vs 60, 18경기) | **100% 승 · 3.67:0.00 · 슈팅 10.8:1.2 · 점유 64.1% · 0:0 0%** |
| 개인기 돌파 | 경기당 **14~21회 성공**(시도 41~47 · 성공률 30~45%) |
| 성장 페이스 (v39 당시 · **v39b에서 폐기**, 2-7절 참고) | 1군 동 58/70 **R48** · 은 64/74 **R40** · 금 70/80 **R40** 상한 · 유소년 58/76 → 76R에 **76**(R72 도달) |
| 잠재 구간 | `DS.POT_RANGE` 동 68~78 · 은 75~84 · 금 82~88 · 레전드 88~94 (생성 40명씩 실측이 구간 안) · 은 OVR 63 영입 → **잠재 75** |
| 상세창 OVR | 상한이 OVR보다 낮은 세이브: `현재 OVR 57 / 잠재 상한 57` + `잠재 상한(57) 적용 중 · 기초 성장치 71` 문구 표시 |
| 교체 연출 | 배너 `🔄 SUBSTITUTION · OUT 우승민 ↔ IN 백지훈 · RWF` · 컷인 `SUBSTITUTION · 6'` · `subLog` 기록 · 하프타임 패널 칩 |
| 90분 완주 (844×390) | **완주** — clock 90 · `phase ended` · running false · **fps 59.6~60.3** · 토큰 22/22 |
| 세로 390×844 | `#rotate` `display:flex` · opacity 1 |
| 오류 | `window.__DS_ERRS` **0** · pageerror **0** (콘솔 404는 sparse 체크아웃의 `icons/` 1건) |
| 시즌 보상 | 2부 15위 **5,200** 지급(잔액 7,500 → 12,700) · 승격 보너스 6,000 |
| 새 시즌 0R | `mySeed 15 → 15위` · 1~5위 직전 순위 유지 · 안내문 `0R — 직전 시즌 최종 순위 기준` |
| 유소년 보충 | 승격 2 → 아카데미 1 → 다음 시즌 **3명**(잔류 1 + 신규 2) · 1군 18명이면 추가 승격 차단 |
| **라이브** (`?v=39&b=39`, 844×390) | 카드 **18종**(`NEW_CARDS` 6) · `POT_RANGE` 동68~78/은75~84/금82~88/전설88~94 · 덱 모달 **18행 · NEW 배지 6** · 교체 배너+컷인 · **90분 완주**(clock 90 · ended · 1:0 · 슈팅 6:3) · **fps 57.5** · **오류 0 · 콘솔 0 · HTTP 4xx 0** · 개인기 돌파 36회(홈 11/원정 25) · **초상화 토큰 23/23**(교체 투입 선수 포함) · 세로 회전 안내 정상 |
| 라이브 자산 | `js/match.js?v=39&b=39`·`data.js`·`game.js`·`index.html` **200** · `sw.js` 캐시 `dot-soccer-v39-20261128` · 배포 반영 ~40초 |

v39b 확인값 (2026-11-28, 로컬 Playwright Chromium 844×390 · `?v=39&b=40`):
| 항목 | 결과 |
| --- | --- |
| 성장 상수 | `expToNext` 4700/15450/26200/47700 · `LEVEL_GAIN` 0.38 · `RESERVE_LEVEL_GAIN` 0.46 · `TRAIN_GAIN_K` 0.02 · `TRAIN_EXP_SHARE` 0.04 · `RESERVE_KIND_MULT` 0.50 · 훈련 1회 EXP **188** |
| 성장 페이스 (2-7절) | 유소년 16세 58/85 **R240(6.3시즌)** · 60/85 아카2 **R225** / 아카4 **R243** / 아카5 **R266** · 62/90 **R273(7.2)** · 58/76 **R157** · 일반 22세 58/70 **R130(3.4)** · 24세 70/85 **R180(4.7)** |
| 실제 세이브 아카데미 성장 (2군 등록·훈련 없음) | 15세 62/80 LB **67→71→76→78→79→80**(20세 완성) · 15세 56/86 RB **62→67→72→74→76→78**(20세, 8 남음) · 17세 58/73 CB **63→68→71→73**(20세 완성) — 아카데미만으로 **시즌 +4~5** |
| 새 세이브 1경기 EXP | 출전 11명 **20~109 EXP / 요구 4700** (레벨업 0) — 한 시즌에 약 1레벨 |
| 상세창 성장 블록 | `레벨 Lv.0 · 성숙기 ×1` · `경기 EXP 98 / 4700 · 누적 98` · `누적 성장 +0 포인트 · 훈련 성장 ×1.23` + `잠재까지 22 남았습니다 — 출전·특훈으로 채우세요` (`preview/v39b/v39b-detail-growth-844x390.png`) |
| 특훈 3회 (실제 UI 경로) | 토스트 `특훈 콤보 원터치 캐논 · 각성 · 훈련 EXP +188 · 성향 보정 ×1.06` ×3 → EXP 25→**589**, s 2→**2.06**, t 5→**5.18**, 누적 성장 **0.24** (`preview/v39b/v39b-train-844x390.png`) |
| 90분 완주 (844×390) | **완주** — clock 90 · `phase ended` · running false · **fps 59.8~60.6** · 토큰 22/22 · 3:0 (`preview/v39b/v39b-result-844x390.png`) |
| v39 기능 회귀 (`v39_smoke.py`·`v39_check.py`) | 카드 **18종**·일러스트 18/18·덱 18행 · 잠재 구간 동68~78/은75~84/금82~88/전설88~94 · 교체 배너+컷인+subLog · 신규 카드 6종 `qaCard` true · 세로 회전 안내 · 90분 완주 · **오류 0** |
| 오류 | `window.__DS_ERRS` **0** · pageerror **0** (콘솔 404는 sparse 체크아웃의 `icons/` 1건) |
| **라이브** (`?v=39&b=40`, 844×390) | 상수 `expToNext` 4700/26200 · `LEVEL_GAIN` 0.38 · `RESERVE_KIND_MULT` 0.50 · `TRAIN_EXP_SHARE` 0.04 · 카드 18종 · 훈련 EXP 188 → **90분 완주**(clock 90 · ended) · **fps 60.2~60.3** · 상세창 `경기 EXP 73 / 4700` · 세로 회전 안내 · **오류 0 · 콘솔 0 · HTTP 4xx 0** · `data.js?v=39&b=40`·`game.js`·`match.js`·`style.css` **200** (`preview/v39b/v39b-live-result-844x390.png`·`v39b-live-detail-844x390.png`) |
| 라이브 배포 | push → **40초** 만에 `data.js` md5 `e729c371…` 일치 · `sw.js` 캐시 `dot-soccer-v39b-20261128` |

v39c 확인값 (2026-11-28, 로컬 Playwright Chromium 844×390 · `?v=39&b=41`):
| 항목 | 결과 |
| --- | --- |
| 빌드 자산 | `js/match.js?v=39&b=41`·`game.js`·`data.js`·`css/style.css` **200** · `sw.js` 캐시 **`dot-soccer-v39c-20261128`** · 카드 18종 · 성장 상수 그대로(`expToNext(0)` 4700 · `LEVEL_GAIN` 0.38) |
| 전력 정합 (새 세이브) | 표시 **61** vs 상대 표기 **57** → `cfg.homePower 61` · `cfg.awayPower 57` · `M.v33().gap` **61 / 57 / +4.0** (수정 전에는 raw 58 / 57.6 로 계산됐다) |
| 상대 스쿼드 보정 | `buildAwaySquad` 표기 57 → 실제 raw **57.0** (±0.6 이내) · 유효 전력 64.5(포지션 보너스 포함) |
| 유저 세이브 재현 20경기 (표시 80 / raw 66 vs 표기 57) | **19승 1무 0패 · 2.20:0.05 · 슈팅 7.8:2.1 · xG 2.44:0.09 · 점유 53.9%** (수정 전 2승 7무 1패 · 0.60:0.40) |
| 대칭 회귀 62v62 | 4-4-2 **7승0무1패 1.5:0.5 (xG 1.23:0.57)** · 3-4-1-2 **1승7무0패 1.4:1.1 (xG 1.15:0.82)** |
| 공격 레인 (공격 3분의 1, 홈) | 4-4-2 **L11.5 / R9.8(−1.7%p)** · 3-4-1-2 **L11.8 / R14.6(+2.8%p)** · 70 vs 60 **L8.7 / R12.3(+3.6%p)** · 유저 세이브 재현 **L14.4 / R12.5(+1.9%p)** (수정 전 4-4-2 L9.2/R16.8 = +7.6%p) |
| 후진 패스 | 원정 7.4 → **2.9회/경기** · 전체 후진 비중 27% → **24%** · 골문 30 앞 **0.4~0.8회** · 공격 진영 `1.5 원터치` **0회** |
| 오프사이드 | 유저 세이브 재현 **2.4/1.1 → 0.5/0.15** · 62v62 3-4-1-2 0.5 → **0.3** |
| 90분 완주 (844×390) | **완주** — clock 90 · `phase ended` · running false · **fps 60.2~60.4** |
| 세로 390×844 | `#rotate` `display:flex` · opacity 1 |
| 오류 | `window.__DS_ERRS` **0** · pageerror **0** (콘솔 404는 sparse 체크아웃의 `icons/` 1건) |
| **라이브** (`?v=39&b=41`, 844×390) | 자산 `js/match.js?v=39&b=41`·`game.js` **200**(md5 로컬과 일치, push 후 **~50초** 반영) · `sw.js` 캐시 **`dot-soccer-v39c-20261128`** · 카드 18종 · 성장 상수 그대로(`expToNext(0)` 4700 · `LEVEL_GAIN` 0.38) · **90분 완주**(clock 90 · `ended` · 1:0) · **fps 60.3** · 전력 대조 `teamPower 61` / `awayPower 57.3` / `M.v33().gap 61 / 57.2 / +3.8` · 세로 회전 안내 정상 · **오류 0 · 콘솔 0 · HTTP 4xx 0** |
| 라이브 배포 | `35d6461`(코드) · `a1b8b59`(문서·하네스·스샷) → `main` 푸시, md5 일치 폴링 5회(~50초) |

v40 확인값 (2026-11-28, 로컬 Playwright Chromium 844×390 · `?v=40&b=42`):
| 항목 | 결과 |
| --- | --- |
| 빌드 자산 | `js/match.js?v=40&b=42`·`game.js`·`data.js`·`css/style.css` **200** · `sw.js` 캐시 **`dot-soccer-v40-20261128`** · `teamTalk`/`v40` API 존재 · `Pvp.LIMITS.levelMax 40` / `powerMax 95` |
| 초기 난이도 | 선발 평균 **58.8**(은 3명 63/63/65) · 화면 전력 **62** · 2부 strength **max 66 / min 57** |
| 커스텀 전술 프리셋 | 버튼 4종(표준·하이프레스·선수비 역습·측면 공세) · 하이프레스 클릭 → `S.ctac {75,100,50}` + 토스트 · **내 저장 → 새로고침 후에도 유지**(`ctacSave`), 불러오기 복원 확인 |
| 마이팀 레이아웃 844×390 | 전술판 **242px** · 벤치 bottom **382** · `main` 스크롤 **0** · 우측 열만 **494** 스크롤 · `.sq-ctac` **216px** |
| 하프타임 팀 토크 | 수석코치 추천서 안에 `.tt-box` **80px** · 버튼 3개 · 패널 스크롤 없음(sh=ch=225) · 선택 → `talkState.key='encourage'` · 버튼 `on` |
| 후반 시작 | 배너 `🔥 격려 / 집중력 소폭 보너스 · 후반 시작 체력 +3` (`goal-banner on talk`) · **홈 11명 dStam 전원 +3** · `talk.half 2` |
| 팀 토크 엔진 효과 | 격려 +3 · 다그치기 후반 압박 **90.2→99.2**(66분 이후 90.2 복귀) · 침착은 압박 중립 — 고르지 않은 경기(qaSim)는 전부 중립 |
| 직접 프리킥 xG | 키커 fk 2 → **0.149** · fk 10 → **0.229** (+54%, 세트피스 설치·발사 좌표 동일) |
| 코너 헤더 | 6회 중 경합 5~6회 · 유효 헤더 **1/6(ck 1) → 4/6(ck 10)** |
| 빠른 역습 | 경기당 **1~4회** · 침투 인원 9~24명 · 라인 뒤 배너/말풍선/해설 출력 · 오프사이드 **0.65/0.1**(직접 프리킥 하네스) — v39c 0.5/0.15 수준 유지 |
| 수석코치 1줄 | 결과서 상단 `.cr1` 표시 · 예 `기회의 질은 팽팽(xG 0.9:0.6 · 점유 43%) — 막판 집중력이 한 골 차를 지켰습니다` + 칩 6개(토크 포함) |
| 90분 완주 (844×390) | **완주** — clock 90 · `phase ended` · running false · **fps 60.2~60.6** · 토큰 **22/22** |
| 90분 완주 (844×360) | **완주** — clock 90 · `phase ended` · 토큰 22/22 |
| 세로 390×844 | `#rotate` `display:flex` · opacity 1 |
| 오류 | `window.__DS_ERRS` **0** · pageerror **0** (콘솔 404는 sparse 체크아웃의 `icons/` 1건) |
| 옛 세이브 로드 | `ctacSave` 없음 → `null` 보정 · `ctac`/레벨 12 그대로 · 오류 0 |
| PvP 상한 | 레벨 30 9/9/9 세이브 → level **30 유지** · power **94** · `trimmed null` · 최대 10/10/10 레전드 → power **94**(+더 이상 91/95에 안 걸림) |
| 밸런스 62v62 (20경기) | **45/35/20%** · 1.10:0.65 · 슈팅 5.0:4.3 · xG 0.98:0.86 · 점유 51.5% · 0:0 10% (직전 45/40/15% · 1.45:0.80 · 15%) |
| 밸런스 70v60 (16경기) | **81/12/6%** · 2.25:0.25 · 슈팅 7.4:3.9 · xG 2.19:0.37 · 점유 54.7% |
| 밸런스 80v60 (16경기) | **100%** · 4.00:0.06 · 슈팅 11.4:1.4 · xG 4.29:0.11 · 점유 60.3% |
| v39c 회귀 (`v39c_check.py 20 3-4-1-2`) | **19승 1무 0패** · 2.70:0.05 · 슈팅 7.7:1.5 · xG 2.43:0.05 · gap **23.2** · 오프사이드 **0.65/0.1** |
| v39c 회귀 (`v39c_sim.py 24 62 62 4-4-2`) | 12승 7무 5패 · 1.4:0.9 · 레인 **L11.0/C75.2/R13.8** · 후진 패스 11.0/11.5 · 오프사이드 6:8 (직전 8승 10무 6패 · L10.1/R13.6 · 후진 12.8/12.6) |
| **라이브** (`?v=40&b=42`, 844×390) | 자산 `js/match.js?v=40&b=42`·`game.js`·`css/style.css` **200**(md5 로컬과 일치, push 후 **~50초** 반영) · `sw.js` 캐시 **`dot-soccer-v40-20261128`** · 초기 선발 평균 **58.8**(은 63/63/65) · 2부 **max 66** · `LIMITS` levelMax **40**/powerMax **95** · 팀 토크 격려 선택 → **dStam +3** · **90분 완주**(clock 90 · `ended` · 1:0 · 슈팅 8:2) · **fps 60.6** · 토큰 **22/22** · 결과서 `.cr1` + `토크 🔥 격려` 칩 · 세로 회전 안내 정상 · **오류 0 · 콘솔 0 · HTTP 4xx 0** · 빠른 역습 2:2(침투 12명) · 공격 레인 L431/C585/R340 |
| 라이브 배포 | `0271af6`(코드) · `f892088`(문서·하네스·스샷) → `main` 푸시, md5 일치 폴링 5회(~50초) |

v41 확인값 (2026-11-28, 로컬 Playwright Chromium 844×390 · `?v=41&b=43`):
| 항목 | 결과 |
| --- | --- |
| 빌드 자산 | `js/game.js?v=41&b=43`·`data.js`·`css/style.css` **200** · `sw.js` 캐시 **`dot-soccer-v41-20261128`** · 이벤트 풀 **9** · 보드진 목표 **2** · 테마 **4** · `DS.game.cup/board/smatch` 노출 |
| FA컵 편성 | **32팀 · 32강 16경기** · 2부 시작 구단의 32강 상대 **별빛(전력 66) 홈** · 경로 칩 5개 |
| FA컵 게이트 | R1~R5 `open:false` → **R6 `open:true`** |
| 통과 상금 | 32강 3:0 승 → 상금 **900** · 팬 **+40** · `r 1` · 다음 라운드 8경기 생성 |
| 승부차기 | 16강 1:1 → **PK 5-4 승** · `out.pk [5,4]`(내 기준) · 상금 1,500 · `best 2` |
| 대진표 시트 | 5열 · `.bk-tie` 62행 · 내 여정 칩 · 가로 614/614(넘침 없음) · 대진 영역만 210px 스크롤 |
| 실제 컵 경기 | `kind cup` · `FA컵 32강` · **90분 완주 3:0** · `report.cup` · 상금 900 · 잔액 7,200→8,910 · `stats` 11명 기록 |
| 결산 시상식 | 우리 ST **31골 득점왕·MVP·베스트11** · 보너스 **7,100 + 팬 430** · `.aw-sec`·`.aw-pill 11` |
| 새 시즌 지급 | 보드진 목표 **달성 1개** + 시상식 보너스 + 리그 상금 → 잔액 8,700→**36,600** · **명예의 전당 1명**(`S1 득점왕 · 시즌 MVP · 베스트 11`) · FA컵 재편성(`season 2 · r 0`) · `stats` 시즌 초기화 |
| 보드진 목표 | 2부 8위 이내(달성) · 리그 48골(23%) · 클럽 카드에 진행률 바·보상 표기 |
| 라커룸 이벤트 | **9종×2택** · 선택 즉시 적용(사기 66→69 · 컨디션 88→78) · `pending` 해제 · 로그 기록 · 닫으면 재노출 없음 · 홈 카드 유지 |
| S매치 테마 | 4팀(60/69/77/88) · 주간 챌린지 카드(강철) · 실제 테마 경기 **90분 완주 1:0** · 전적 1승 · 배지 `first/clean` · 이용권 차감 |
| S매치 배지 | 4연속 기록 후 **배지 4/7**(첫 승·무실점·3연승·주간) · 테마 격파 3/4 · 최고 연승 3 |
| PvP 호환 | `DS.Pvp` 프리셋 3 · 내 코드 **312자** · 코드 재임포트 `ok` · `?vs=` 파싱 정상 |
| 90분 완주 (844×390) | **완주** — clock 90 · `phase ended` · running false · **fps 60.4** · 토큰 **22/22** · 결과서 1:1 |
| 세로 390×844 | `#rotate` `display:flex` · opacity 1 |
| 옛 세이브 | 신규 필드 전부 제거한 세이브 로드 → `cup.init true/season 1/r 0` · `stats` · `hof 0` · `boardGoals 2` · `sMatch` · `events` 보정 · **오류 0** |
| 오류 | `window.__DS_ERRS` **0** · pageerror **0** (콘솔 404는 sparse 체크아웃의 `icons/` 1건) |
| **라이브** (`?v=41&b=43`, 844×390) | `index.html` 제목·스크립트 **`?v=41&b=43`** · `js/game.js` md5 **로컬과 일치** · `sw.js` 캐시 **`dot-soccer-v41-20261128`** · FA컵 카드·전력 62 · 대진표 **5열** · 클럽 보드진/트로피/명예의 전당 렌더 · **90분 완주**(clock 90 · `ended` · running false) · **fps 59.4~60.6** · 토큰 **22/22** · 세로 회전 안내 정상 · **오류 0 · 콘솔 0 · HTTP 4xx 0** (`preview/v41/v41-live-result-844x390.png`) |
| 라이브 배포 | `b19265d`(코드) · `7976739`(문서·하네스·스샷) → `main` 푸시, md5 일치 폴링 ~40초 |
| 하네스 | `scripts/v41_check.py`(cup/club/smatch/season/event/match/cupmatch/smmatch/rotate/oldsave/live) · `scripts/v41_visual.py`(844×390 카드 캡처·레이아웃 계측) |

v43 확인값 (2026-11-29, 로컬 Playwright Chromium 844×390 · `?v=43&b=45`):

| 항목 | 결과 |
| --- | --- |
| 빌드 자산 | `index.html`·`js/*.js`·`css/style.css` 전부 **`?v=43&b=45`** · `sw.js` 캐시 **`dot-soccer-v43-20261129`** · `manifest` v=43 |
| `scripts/v42_check.py`(all) | **64/64 PASS** · `window.__DS_ERRS` 0 · pageerror 0 · HTTP 4xx 0 |
| `scripts/v42_regress.py` | 오류 0 · 콘솔 0 · fps 60.5 · FA컵/PK 5-4/대진표 5열/S매치/PvP/이벤트/시즌결산/옛세이브 정상 |
| 4시즌 시뮬(시설 우선) | S1 2위 승격 · S2 1부 19위 · S3 2부 1위 · S4 1부 18위 · **0:0 11.2%** · 연구 5항목 · MP 74 |
| 4시즌 시뮬(이적 병행) | S1 1위 · S2 1부 **17위 잔류** · S3 **9위**(42:36) · S4 **2위**(26승4무8패 66:21) · 전력 65→83 |
| 중첩 검사(전력 82) | 2부 중위 10승0무 · 1부 최강(92) 7승1무2패 · 타워 10층 0승2무8패 (폭주 없음) |
| 감독 포인트 교환 | 클럽 > 구단 > 감독실에 세로 3버튼 [교본 3·MP 10 / 조각 1·MP 12 / 코어 1·MP 20] — 카드 253×381px · 가로 넘침 0 (`preview/v43/v43-mp-exchange-844x390.png`) |
| 각성 코어 | 0각성 요구 2 → +5까지 총 20 (훈련 Lv.8이면 −1, 연구 `awaken` −1) |
| **라이브** (`?v=43&b=45`) | `index.html`·`js/game.js`·`js/match.js`·`js/data.js`·`sw.js` **md5 로컬과 일치**(push 후 ~60초) · `sw.js` 캐시 **`dot-soccer-v43-20261129`** · 90분 완주(clock 90 · ended · 토큰 22/22) · 결과서 v42 정산(명성 +2 · MP +2 · 숙련도 +2xp · 관중 1,360 · 보상 2,190) · `v42_check` **match 8/8 · club 11/11 PASS** · 오류 0 · 콘솔 0 · HTTP 4xx 0 |

v42 확인값 (2026-11-29, 로컬 Playwright Chromium 844×390 · `?v=42&b=44`):
| 항목 | 결과 |
| --- | --- |
| 빌드 자산 | `index.html`·`js/data.js`·`game.js`·`match.js`·`css/style.css` 전부 **`?v=42&b=44`** · `sw.js` 캐시 **`dot-soccer-v42-20261129`** · `manifest` v=42 |
| DS 데이터 | 패시브 **8종** · 명성 **5티어** · 대륙 구단 **8** · 감독 스킬 **16노드** · 타워 **10층** · 연구 **8항목** · 시설 **6종(아카데미 포함)·상한 Lv.10** |
| 클럽 서브탭 | **4탭**(구단/클럽하우스/유소년/기록·성장) · 가로 넘침 **0** · 높이(카드 열) 구단 **609** / 하우스 **837** / 유소년 **609** / 기록 **837**px |
| 시설 마스터 게이트 | Lv.5에서 Lv.6 시도 → **차단**(명성 동네 구단) · 명성 80(지역 강호) → **Lv.6 개통** |
| 명성 카드 | 티어 5개 칩 · 진행 바 · 해금 칩(시설 Lv.6/8/10·이동시장 특급·고액 스폰서) |
| 각성·패시브 | 잠재 62 → 각성 +1 → **잠재 63** · 패시브 상한 Lv.1 · 슬롯 2칸 장착 · 선택 모달 **8종** · 상세창 `각성 +1/5 · 잠재 상한 63 · 기본 62` |
| 엔진 패시브 | `M.v42().passives` 3명 인식(`lateAcc 0.03 · stam 0.07`) · 90분 경기에서 실제 적용(코드 경로 6곳) |
| 감독 스킬 | `a1` 습득 → `skillFx().acc 0.025` · MP 40→37 · 트리 모달 **16행**(습득 1) |
| 숙련도 | 3라운드 후 **Lv.3 · xp 30** · 실경기 1경기 +1~2.4xp · `cfg.formLv` 5(장기 세이브) |
| 은퇴·코치 | 33세 은퇴식 → 코치 1명 · **명예의 전당 1명** · 슬롯 **1/2/3**(아카데미 Lv.0/6/8) · 유소년 잠재 +3 |
| 멘토링 | 코치→유소년 4라운드 후 **패시브/성향 전수**(`후반 승부사 전수`·`헌신 성향 전수`) |
| 대륙 챔피언스 | **16강 8경기 편성**(우리 포함) · 게이트 7R 전 잠금 → 7R 개통 · 4라운드 연속 승 → **우승 · 트로피 1 · 명성 160(전국구)** · 대진표 **4열** |
| 시즌 전환 | 38R 결산 → 새 시즌 · 1부 1위 → **contQ true · 16강 8경기** · 스폰서 계약 갱신(null) · 명성 +45 · MP +10 |
| 챌린지 타워 | 10행 렌더 · 2층 `handicap 1` cfg 반영 · 1층 실제 경기 완주 → **첫 클리어**(금화 1,200 · MP 2 · 📘2 · 🧩1) · `report.tower` |
| 전술 연구소 | `pass_longshot`·`cardboost`·`pass_freekick` 연구 · 재료 차감(🧩20→3 · 📘20→11) · **미해금 장착 차단 / 해금 후 장착** |
| 스폰서·매치데이 | 관중 수익형 명성 잠금 → 지역 강호에서 계약 · 승리 수당형 경기 **후원 1,500 + 관중 1,620** 합산(보상 4,244) |
| 유소년 오디션 | 5R에 **3명 생성**(힌트·성향·주발) → 1명 지명 → 아카데미 입단 |
| 명성 → 이적시장 | 명성 0에서 특급 매물 **0명** → 전국구(200)에서 **1명**(잠재 82+ · 패시브 `poacher` · 9,750 → **8,300**, 15% 할인) |
| 훈련 시설 → 각성 | 각성 코어 **2 → 1**(훈련 Lv.8) · 금화 **1,500 → 1,260**(−16%) |
| 대륙·타워 실제 경로 | 대륙 결과서 라벨 `대륙 챔피언스 16강` · `S.round` **7→7 유지** · 타워 이용권 **−1** · `S.round` 불변 · 첫 클리어 보상 지급 |
| 문자열/레이아웃 | 844×360 4탭(홈·클럽·S매치·마이팀) **가로 넘침 0** · 세로 390×844 `#rotate` display flex·opacity 1 |
| 90분 완주 (844×390) | **완주** — clock 90 · `phase ended` · running false · 토큰 **22/22** · fps 60+ |
| 옛 세이브(v41) | `v42`·`academy`·`awaken`·`pass` 제거 후 로드 → 전부 기본값 보정(`awaken 0`·`pass [null,null]`·`academy 0`)· 시설 Lv.1~5 유지 · **오류 0** |
| 오류 | `window.__DS_ERRS` **0** · pageerror **0** · HTTP 4xx/5xx **0** |
| 하네스 | **`scripts/v42_check.py`** `[출력폴더] [all\|club\|awaken\|skill\|retire\|cont\|tower\|house\|season\|match\|oldsave\|rotate\|live]` **64/64 PASS** · `scripts/v42_visual.py`(캡처·계측) · `scripts/v42_smoke.py` |
| v41 회귀 | `scripts/v42_regress.py`(= v41_check 이식) — FA컵 32팀·게이트·PK·시상식·보드진·이벤트 9종·S매치 테마/배지·PvP 코드 정상 · 90분 완주 fps **60.7** · 토큰 22/22 · 오류 0 |
| **라이브** (`?v=42&b=44`, 844×390) | `index.html`·`js/game.js`·`data.js`·`match.js`·`css/style.css`·`sw.js` **md5 로컬과 일치**(push 후 **~40초** 반영) · `sw.js` 캐시 **`dot-soccer-v42-20261129`** · 홈 대륙 챔피언스 카드 · **90분 완주**(clock 90 · ended · 토큰 22/22) · 엔진 패시브 인식 · 결과서 v42 정산(+2 명성 · +2 MP · 숙련도 +2xp · 관중 1,360) · **오류 0 · 콘솔 0 · HTTP 4xx 0** |
| 라이브 배포 | `92e10d8`(코드·문서·스샷) · `299a556`(라이브 검증·결과서 스샷) · `0ac77fa`(대륙·타워 실제 경로 검증) · `dab9f50`(명성 이적시장 특급 매물·훈련 시설 각성 완화) → `main` (Git Data API로 트리·커밋 생성, 히스토리 보존 fast-forward) |

스크린샷: `preview/v42/` — `v42-home-top-844x390.png` · `v42-home-cont-844x390.png` · `v42-club-team-844x390.png` · `v42-club-house-844x390.png` · `v42-club-youth-844x390.png` · `v42-club-record-844x390.png` · `v42-club-house-844x360.png` · `v42-detail-awaken-844x390.png` · `v42-passive-pick-844x390.png` · `v42-skilltree-844x390.png` · `v42-smatch-tower-844x390.png` · `v42-cont-bracket-844x390.png` · `v42-audition-844x390.png` · `v42-report-top-844x390.png` · `v42-report-v42-844x390.png` · `v42-match-report-844x390.png` · `v42-oldsave-club-844x390.png` · `v42-market-special-844x390.png` · `v42-rotate-390x844.png` · 라이브: `v42-live-home-cont-844x390.png` · `v42-live-club-house-844x390.png` · `v42-live-skilltree-844x390.png` · `v42-live-report-top-844x390.png`

스크린샷: `preview/v41/` — `v41-home-cup-card-844x390.png` · `v41-club-top-844x390.png` · `v41-club-trophy-hof-844x390.png` · `v41-cup-bracket-844x390.png` · `v41-cup-ready-844x390.png` · `v41-cup-report-844x390.png` · `v41-season-review-top-844x390.png` · `v41-season-awards-844x390.png` · `v41-season-board-cup-844x390.png` · `v41-locker-event-844x390.png` · `v41-smatch-stats-844x390.png` · `v41-smatch-themes-844x390.png` · `v41-smatch-badges-844x390.png` · `v41-smatch-report-844x390.png` · `v41-match-report-844x390.png` · `v41-oldsave-home-844x390.png` · `v41-rotate-390x844.png` · 라이브: `v41-live-bracket-844x390.png` · `v41-live-club-844x390.png` · `v41-live-result-844x390.png` · `v41-live-rotate-390x844.png`

스크린샷: `preview/v40/` — `v40-live-result-top-844x390.png` · `v40-live-halftime-talk-844x390.png` · `v40-live-second-half-banner-844x390.png` · `v40-live-rotate-390x844.png` · `v40-squad-presets-844x390.png` · `v40-squad-preset-applied-844x390.png` · `v40-halftime-talk-844x390.png` · `v40-halftime-talk-picked-844x390.png` · `v40-second-half-banner-844x390.png` · `v40-result-coachline-844x390.png` · `v40-result-top-844x390.png` · `v40-rotate-390x844.png`

스크린샷: `preview/v39c/` — `v39c-live-result-844x390.png` · `v39c-live-rotate-390x844.png` ·  — `v39c-result-844x390.png` · `v39c-rotate-390x844.png`
스크린샷: `preview/v39b/` — `v39b-result-844x390.png` · `v39b-detail-growth-844x390.png` · `v39b-train-844x390.png` · `v39b-live-result-844x390.png` · `v39b-live-detail-844x390.png`

스크린샷: `preview/v39/` — `v39-sub-cutin-844x390.png` · `v39-card-overlay-844x390.png` · `v39-deck-844x390.png` · `v39-potgauge-844x390.png` · `v39-result-844x390.png` · `v39-rotate-390x844.png` · `v39-newseason-0r-844x390.png`
스크린샷: `preview/v38b/` — `v38b-squad-844x390.png` · `v38b-squad-915x412.png` · `v38b-squad-right-844x390.png` · `v38b-match-844x390.png` · `v38b-ball-zoom-844x390.png` · `v38b-result-844x390.png` · `v38b-rotate-390x844.png` · `v38b-before-squad-844x390.png`(수정 전)
스크린샷: `preview/v38/` — `v38-live-match.png` · `v38-live-tutorial.png` · `v38-live-result.png` · `v38-live-detail.png` · `v38-live-market.png` · `v38-player-detail-844x390.png` · `v38-market-compare2-844x390.png` · `v38-squad-aside-844x390.png` · `v38-tutorial-1/2/4-844x390.png` · `v38-result-844x390.png` · `v38-rotate-390x844.png` · `v38-club-detail-844x390.png` · `v38-squad-844x390.png` · `v38-oldsave-844x390.png`

---

## 4. 다음 작업 대기 목록

> **2단계 4대 기능(① 선수 상세창 ② 라커룸 성향 ③ 커스텀 전술 ④ 초보자 코치마크)은 v38에서 완료.**
> **v42 RPG 장기 성장 5대 시스템 + 클럽하우스 확장(시설 Lv.10/연구소/스폰서/멘토링/오디션)도 완료.**
> **v43 밸런스 전수조사(0:0·1부 절벽·코어/조각·MP 적체)도 완료 — 2-12절.**

1. **폰 실기 피드백** — v38b로 전술판·공을 고친 뒤 실제 폰(844×390·915×412)에서 확인 필요. 상세창 스크롤 길이(현재 시트 본문 1,142px), 코치마크 카드 위치.
1b. ~~**초기 난이도**~~ — **v40 완료**(2-9절 ④): 2부 상한 66 · 새 세이브 핵심 3명 은 등급(선발 평균 58.8 · 화면 전력 62). 더 쉽게/어렵게 하려면 `buildAwaySquad` 의 `want`(현재 `team.strength`)에 ±1~2, 또는 `INITIAL_EUN` 에 한 명 더 넣으면 된다.
2. ~~**커스텀 전술 프리셋**~~ — **v40 완료**(2-9절 ⑥): 원터치 4종 + 내 저장 1슬롯. 프리셋 값을 바꾸려면 `js/game.js` `CTAC_PRESETS` 한 표만 고치면 된다.
3. **성향 세부화** — 현재 4종 고정. 성향별 경기 후 변화(연패 시 승부욕 하락 등)나 라커룸 이벤트는 아직 없다.
4. **0:0 비율·득점 밸런스** — 이번 샘플은 3경기 5골. 표본을 늘려 0:0 비율(목표 10~14%)을 재확인.
5. **커리어리그 — `js/pvp.js` 확장** (v24부터 이월된 항목).
6. 열려 있는 작은 선택(사용자 미답): v24 자금 여유·잠재 상한 초과 성장 제한. (최고 등급 표기는 **v40에서 `레전드`로 통일 완료** — 2-9절 ⑦)
7. **v39 후 폰 실기 재확인** — 전술 카드 18종 덱 모달 스크롤(844×390), 교체 컷인 길이(1.25초), 0R 순위표 안내문, 시즌 상금 체감(2부 1위 14,000 · 1부 1위 35,000).
8. **성장 곡선 재조정** — v39b에서 완료(2-7절). 더 느리게/빠르게 하려면 `DS.expToNext`·`DS.LEVEL_GAIN`·`DS.TRAIN_EXP_SHARE` 세 값만 만지면 된다.
9. ~~**중원 리사이클 vs 백패스 체감**~~ — **v40 완료**(2-9절 ⑤): `backZoneNow` 42 → **53**. 더 줄이고 싶으면 55~58까지, 반대로 늘리려면 50으로. 값은 `passBall()` 한 곳에 있다.
10. **초반 난이도 재확인** — v40에서 2부 상한 66 · 초기 은 3명으로 좁혔다. 실제 플레이 체감(1부 승격 난이도, 첫 시즌 승률)은 폰 실기 피드백으로 확인 필요.
11. ~~**PvP 치팅 상한 재검토**~~ — **v40 완료**(2-9절 ⑦): `levelMax 40` · `powerMax 95` · 전력 계산에 등급별 잠재 상한 적용(`pvpRating`).
12. **v40 후 폰 실기 확인** — 하프타임 팀 토크 3버튼 위치·글자 크기(844×390에서 80px), 수석코치 한 줄 카드가 결과서 첫 화면에 보이는지, 빠른 역습 배너가 너무 잦지 않은지(현재 경기당 1~4회).
13. **v41 후 폰 실기 확인** — FA컵 카드의 `[FA컵 킥오프]` 위치, 대진표 시트의 5열 스크롤 감도(32강 32행 → 세로 스크롤), 결산 시상식 2단 배치에서 베스트 11 칩 줄바꿈, 라커룸 이벤트가 결과서 직후에 너무 자주 끼어들지 않는지(4라운드마다·85%).
14. **v41 밸런스 관찰** — ① FA컵 32강 상대가 2부 시작 구단에겐 항상 2부 최강(66)이다. 더 쉽게 하려면 `cupInit()` 의 `mid` 를 14~15로(더 약한 상대), 더 어렵게 하려면 17~18로. ② AI 득점왕이 20~27골 대인데 우리 선수가 30골을 넣으면 득점왕이 된다 — AI 골 계수(`38*0.30`)로 조절. ③ 보드진 목표 1번(순위)은 0R에도 진행률이 50~60%로 보인다(직전 시즌 시드 순위 기준). 실제 플레이 감각을 보고 `boardPool()` 값을 만지면 된다.
15. **FA컵 확장 후보** — 홈/원정 2차전, 3·4위전, 컵 득점왕, 2군・유소년 팀 출전. 현재는 단판·1군만.
16a. **v43에서 닫힌 것** — 0:0 18.4→11.2% · 각성 코어 요구 2+n · 코어/조각 수급 경로 · MP 적체(교환소·비용 152) · 1부 하위 4팀 −3/승격 지원금 12,000 (2-12절).
16b. **v43 후 폰 실기 확인** — ① 클럽 > 구단 > 감독실의 **[감독 포인트 교환]** 줄이 844×390에서 한 줄에 들어가는지(카드 높이 +약 40px). ② 0:0 체감(리그 10경기 중 1~2회 목표)과 득점 증가가 과하지 않은지. ③ 1부 승격 시즌 체감(하위 4팀 69~70). ④ 타워 반복 클리어를 실제로 돌 때 보상 토스트/결과서가 `repeat`를 보여주지 않아도 불편하지 않은지(현재 결과서는 첫 클리어 카드만 그린다).
16c. **v43 후속 후보** — ① 시설 Lv.6~10 총합 939,000은 시즌 수입(13~14만) 대비 6~7시즌분이라 다른 지출(이적)을 압박한다 — 마스터 계수 `0.55`를 0.4~0.45로 낮추는 안 검토. ② 이적 병행 정책에서 S2 1부가 17위(6승17무15패)로 무승부가 많다 — 0:0를 더 줄이려면 `V39_XG` 2.0까지. ③ MP 교환 비율(교본 3=10 / 조각 1=12 / 코어 1=20)은 실플레이 후 조정. ④ 성장 곡선은 유소년 21세 배율 종료(×2.2→1.0)에서 계단이 크다 — `DS.YOUTH_AGE_MAX` 21→22 또는 22세 완충 배율(×1.4) 후보.
16. **v42 밸런스 관찰 (폰 실기)** — ① 명성 속도: 실제 1시즌 상위권 구단이 **명성 60~90**(지역 강호)에 닿는지. 느리면 `repAdd` 가산값(리그 승 +2 → +3)과 `DS.REP_TIERS` need를 함께 조정. ② **각성 체감**: 잠재 상한 도달까지가 길어(설계상 4~7시즌) 첫 각성이 늦게 느껴질 수 있다 — `awakenInfo()`의 `needApps`(12×n)를 8×n으로 낮추면 이른 각성이 가능. ③ **타워 이용권**: 10층을 3장으로 시작하면 초반에 막힌다 — 이용권 가격(800) 또는 층당 보상 조정, 혹은 층 클리어 시 이용권 +1 지급 후보. ④ **연구소 재료 수급**: 리그 승 +1 교본뿐이라 연구 8항목을 다 열려면 여러 시즌이 걸린다(의도). 더 풀려면 `v42After`의 `out.items` 가산.
17. **v42 후속 후보** — ① 대륙 챔피언스 홈/원정 2차전·조별리그 ② 세대교체 뒤 코치 **은퇴·코치→감독 승진** ③ 멘토링 다중 슬롯(코치 슬롯과 별개) ④ 각성 전용 연출(컷인) ⑤ 타워 시즌 랭킹/주간 초기화 ⑥ 스폰서 계약 위약금·중도 변경 ⑦ 클럽하우스 시설별 **전용 일러스트 마스터 버전**(Lv.6+ 파란 핍만 현재 반영).
18. **클럽 탭 정보 위치** — 보드진 목표·트로피·명예의 전당이 **클럽 > 기록·성장** 서브탭으로 이동했다(구단 탭 높이 962 → 609px). 첫 화면에서 보이지 않는다는 피드백이 오면 서브탭 라벨에 알림 점을 붙이거나 구단 탭 상단에 보드진 목표 1줄 요약을 추가한다.
19. **v45 후 폰 실기 확인** — ① 카드 2장을 동시에 켰을 때 발밑 오라가 과하게 번잡하지 않은지(현재는 카드별 포지션 그룹 전원에게 깔림). ② 피치 상단 발동 배너가 중계뷰에서 슈팅/코너 연출을 가리지 않는지. ③ 전술 콜아웃(`⚡ 압박!` 등)이 너무 자주/드물게 느껴지는지 — `updateTargets` 의 4초 제한 과 `tacCall` 의 0.35초 간격으로 조절. ④ 총공세+전방압박 조합의 체감(점유 45~47%로 내려가고 슈팅 8.4개).
20. **v45 밸런스 관찰** — 카드 자동 개입 기준 동급 62v62 70% 승은 **카드 5.6장을 매 경기 쓰는 적극 플레이** 기준. 실제 유저처럼 2~3장만 쓰면 차이는 더 작다(실측 차이의 대부분은 압박·세트피스·중거리 카드에서 나온다). 더 세게/약하게 하려면 **`js/match.js` 의 `V45` 표 하나만** 만지면 된다(`pressPT`·`atkAcc`·`atkXg`·`atkShot`·`tikiSpeed`). 카드 지속시간(`dur`)은 유저 지시로 **절대 변경 금지**.

21. **v46 후 폰 실기 확인** — ① 클럽 > 유소년 의 U-18 카드가 `출전 3명 ▶` 로 시작하는지, `.ac-rew` 보상표 글자(8.5px)가 작지 않은지. ② 결산 시트의 **U-18 아카데미 리그** 블록이 FA컵 블록 아래에서 스크롤 부담 없이 읽히는지. ③ 새 시즌 첫 라운드에 U-18 경기가 이미 한 경기 치러진 상태로 보이는지.
22. **v46 밸런스 관찰** — 자동 등록으로 유망주가 **38라운드 전부 출전**하므로 아카데미 EXP 유입이 늘었다(2군 EXP = 1군의 50%). 성장이 빨라졌다고 느끼면 `DS.RESERVE_KIND_MULT`(0.50 → 0.44) 를, 보상이 과하면 `ACADEMY_REWARDS` 표 하나만 만지면 된다. 득점왕 보너스는 다른 구단 U-18 득점자(`aiAcademyScorer`)와의 실제 경쟁으로 정해진다(우리 선수가 1위일 때만).
23. **v46 후속 후보** — ① U-18 리그 홈/원정 2차전 ② 아카데미 리그 개인상(도움왕·MVP) 보상 확장 ③ 유망주 자동 등록 ON/OFF 전역 스위치(지금은 선수별 토글만).
24. **v47 후 폰 실기 확인** — ① 상단 `[? 가이드]` 칩이 844×390·915×412에서 금화/팬 칩과 겹치지 않는지(현재 51×22px, 우측 여유 ~30px). ② 도감 시트 3탭에서 전술 탭 본문이 844×390 한 화면에 스크롤 없이 대부분 들어오는지(현재 4행 + 안내 + 토글). ③ 하프타임 추천서에 `.adv-tip` 이 추가되면서 [그대로 후반 시작] 버튼이 밀려 내려가지 않는지(패널은 이미 스크롤). ④ 후반 68분 힌트 바가 피치 좌상단에서 상황 칩·전술 스트립과 부딪히지 않는지. ⑤ 마이팀 compact 힌트(294×24px)가 작은 폰에서 두 줄로 늘어나도 잘리지 않는지.
25. **v47 후속 후보** — ① 코치마크에 '카드를 2장 겹치면 체력 소모' 실습 단계 ② 도감 카드별 '언제 켜는지' 미니 타임라인(전반/후반 게이지) ③ 힌트 바를 누르면 해당 카드 덱 편성으로 이동 ④ 초보 단계(가이드 미완료)에서만 결과서에 '다음에 해볼 것' 1줄 ⑤ 팁 문구를 `V47_TIPS` 표로 빼서 손보기 쉽게(현재 `v47Pick()`·`V47_LATE_SAME` 두 곳).

26. **v48 후 폰 실기 확인** — ① 박스 밖에서 **한 번 더 몰고 들어가는 장면**이 답답하지 않은지(드라이브 0.52~0.62초 · `⚡ 치고 들어간다!`), ② **중거리 슛이 너무 안 나온다**고 느껴지면 `V48.shotMid`(0.15~0.22)·`shotFar`(0.06~0.09)를 올리거나 완전 오픈 기준(`pressure > 9`)을 7~8로, ③ 인플레이 **헤더/발리/아크로바틱이 화면에서 잘 읽히는지**(포즈 `header`/`acro` 회전·말풍선·중계), ④ **공중 크로스가 잦거나 느리지 않은지**(`V48.airCross 0.92` · 곡선 궤적 0.78~1.30초), ⑤ 박스 침투 패스가 **오프사이드로 자주 끊기는지**(`boxRunTarget` 이 오프사이드 후보를 빼지만 달리는 순간은 예외), ⑥ 헤더 슛이 골문 위로만 뜨는지(`V48.headAcc −0.07`·`headXg 0.55`).
27. **v48 밸런스 관찰** — 실제 유저 세이브(OVR 58~62 vs 2부)에서는 62v62 하네스보다 공격 3분의 1 진입이 적어 **공중 크로스가 경기당 1회 안팎**으로 보일 수 있다. 더 자주 보고 싶으면 `V48.airCross`(0.92)와 `boxRunTarget` 진행도 기준(0.66)을 낮추거나, `decide()` 크로스 조건의 `dist < 38`을 40으로. 반대로 골이 과하면 `nearK`(박스 0.68·11.5~16 0.97·16~22 1.12)를 5~10% 낮춘다.
28. **v48 후속 후보** — ① 발리·아크로바틱 전용 **컷인 카드**(v39 교체 컷인처럼 1.2초 정지 연출) ② 헤더 **경합 승률 계측**(현재 `airLand` 만 있고 승리/패배 구분 없음 — `airWin` 필드를 채우기) ③ 크로스 → 헤더 **어시스트 기록**(현재 `ball.assist` 는 크로서에 걸림) ④ 박스 안 파울 유도(드라이브 중 `doTackle` 의 `boxy` 확률 활용) ⑤ 중거리 장인·롱샷 카드에 **전용 콜아웃**(현재 longKept 계측만)

---

29. **v49 후 폰 실기 확인** — ① 세컨드볼 쇄도가 **너무 자주/드물지 않은지**(현재 쳐내기 0.6·골대 0.4/경기), ② **스위퍼 키퍼**가 나왔을 때 골문이 비는 긴장감이 읽히는지(전진 4.0/경기·경합 0.6), ③ 원투 연계 **점선 궤적**이 중계뷰에서 잘 보이는지(7.0회/경기), ④ 88분 극장골 코너에서 **골키퍼가 박스로 스냅**하는 연출이 어색하지 않은지, ⑤ **코너킥 대형**(킥 순간 박스 15명)이 화면에서 뭉개지지 않는지, ⑥ 코너 낙하 지점이 골대 앞에서 너무 멀거나 가깝지 않은지.
30. **v49 밸런스 관찰** — v49 4종은 골을 만들기도(세컨드볼 슛·1:1 칩슛·GK 가담) 막기도(스위퍼 클리어·시간 끌기) 한다. 합계 1.93(62v62)이라 조정 여지: 더 많은 골 → `V49.rebXg`(0.50)·`chipXg`(0.55) 올리기, 적게 → `V49.parry`(0.28)·`sweepMax`(2) 내리기. 코너 대형 인원은 `setpieceBox()` 코너 분기에서 슬롯을 늘리면 된다.
31. **v49 후속 후보** — ① 세컨드볼 전용 **컷인 카드**(지금은 링·말풍선만) ② 스위퍼 키퍼 **돌파 성공 시 슬로모션** ③ 원투 **2:1 성공률 계측**(슛까지 이어진 비율) ④ 극장골 GK 헤더 **득점 전용 연출**(`v49t.gkUpHead`는 있으나 골 세리머니는 공통) ⑤ 코너 **짧은 코너 옵션**(현재 `short` 슬롯 선수는 서 있기만 함).

32. **v50 후 폰 실기 확인** — ① 받은 공이 **쿠션 트래핑(0.16초 합류)** 으로 발에 붙는지, 예전 '칙 붙던' 느낌이 사라졌는지, ② **땅볼 패스가 도착 직전 멈추지 않고** 발 앞으로 굴러 들어오는지(끝 속도 0.58), ③ **슈팅이 초반에 묵직하고 살짝 감속**하는지(0.78), ④ **공이 실제로 도는지**(ball.rot — 굴러가는 공 무늬 회전), ⑤ **뜬 공 그림자**가 작고 옅어지며 공이 살짝 커 보이는지, ⑥ **드리블 방향 전환**에서 공이 몸을 뚫지 않고 발 옆으로 도는지, ⑦ **루즈볼**이 멈춰 서지 않고 굴러가며 가장 가까운 선수가 잡는지(교착 없이).
33. **v50 밸런스 관찰** — 자석이 없어져 슛 기회가 늘었다. 골이 너무 적으면 `V50.finK`(0.56)를 0.62~0.66, 많으면 0.50~0.52. 슛 자체를 줄이려면 `V50.atkChaseR`(10)을 8로, 루즈볼이 너무 자주 끊기면 `V50.reachK`(1.40)를 1.55로. 컨트롤 터치감을 주려면 `V50.holdK`(0)를 0.3~0.6(패스 수가 줄고 슛이 는다).
34. **v50 후속 후보** — ① 트래핑 순간 **발-공 접촉 먼지·잔디 파티클**(현재 z bob만) ② **공에 발이 닿는 순간의 '톡' 사운드** 분리(현재 SND.pass 공용) ③ 낮은 땅볼 패스에 **잔디 자국(turf mark)** ④ 슈팅 잔상에 **회전 방향 화살표** ⑤ 헤더/발리 직후 공 회전을 **역회전**으로(현재 같은 방향).
35. **v55 후 폰 실기 확인** — ① 방출 목록 18행에서 **`선발`(초록) / `벤치`(주황)** 뱃지가 7.5px로 작지 않은지, ② 선발 행 **왼쪽 초록 띠 + 옅은 배경**이 스크롤 중에도 눈에 들어오는지, ③ 범례 줄 `선발 11명 · 벤치 7명 · 선발을 내보내면 전력이 빠집니다`가 915×412·작은 폰에서 줄바꿈되지 않는지, ④ `내 매물`·정원 18/18 시트 뱃지가 이름을 밀어내지 않는지.
36. **v55 후속 후보** — ① **선발 방출 1회 확인 창**(`list`·`sellnow`·`releasefor`) ② **`벤치 먼저` 정렬 토글/그룹 헤더** ③ **선발만 숨기기** 필터 ④ 내 매물이 매각됐을 때 결과서에 '선발이 빠졌다' 알림.
37. **v57 후 폰 실기 확인** — ① 진화 모달에서 롤 3개 포지션(ST/CF/AM)일 때 **하단 안내 4줄**이 스크롤 밖으로 밀리지 않는지, ② 상승치 칩 `+패스 12`와 `+공격 2`의 **크기 차이가 납득되는지**(피드백 오면 `ROLES[].gain` 숫자만 수정), ③ 선수 상세창 ROLE 칸의 **진화 상승치 칩**이 8대 세부 스탯 표와 중복으로 산만하지 않은지, ④ 진화 후 상세창 스피드/공격/수비 수치가 **바로 올라간 게 보이는지**(OVR은 그대로인 것이 정상 — 안내 문구에 적어 두었다).
38. **v57 후속 후보** — ① 진화 모달에서 **현재 롤 → 새 롤 상승치 차이(delta)** 를 칩 옆에 `▲+3 / ▼-2` 로 표시 ② **롤별 짧은 미리보기 애니메이션**(움직임 run 을 피치 미니맵 1컷으로) ③ 상세창 ROLE 칸에 **진화 버튼 바로 달기**(지금은 상세창 하단) ④ 상승치 **총합 1줄**(`롤 상승치 합 +15`)로 성장 카드에 표시.


## 5. 주요 파일 맵

| 경로 | 역할 | 크기(줄) |
| --- | --- | --- |
| `index.html` | 셸 — 5탭·회전 안내·스크립트 로드(`?v=60&b=62`) | 79 |
| `js/match.js` | **경기 엔진 전체** — 시뮬레이션 + v30 렌더 + HUD + QA 훅 · v42: `pbOf()`(패시브 캐시) · 감독 스킬/숙련도/타워 룰 반영 · `M.v42()` · **v43: `V39_ACC` 0.098 · `V39_XG` 1.90**(0:0 18.4→11.2%) · v47: `M.tipFor()`/`showTipBar()`/`M.v47()`/`M.setTips()`/`M.tipReset()`(승부처 전술 팁, 엔진 영향 0) · **v48: `V48` 튜닝표 · `penetrate()`/`boxRunTarget()`/`driveForward()`(치고 들어가기) · `launchAirCross()`/`resolveAirCross()`(인플레이 공중 크로스 → 헤더/발리/아크로바틱) · `shoot(p, dist, fin)` · 포즈 `header`/`acro` · `M.v48()`/`M.qaAir()`** · **v49: `V49` 표 · `v49Tick()`(세컨드볼 쇄도·스위퍼 경합·시간 끌기) · `v49Parry()`/`v49Post()`/`v49ReboundResolve()` · `v49SweepWatch()`/`v49SweepStart()`/`v49SweepDuel()` · `v49GiveGoReady()`/`v49Overlap()` · `v49GkUp()`/`v49SnapCornerBox()` · `M.v49()`/`M.qaParry()`/`M.qaSweep()`/`M.qaOneTwo()`/`M.qaCorner()`/`M.qaGkCorner()`/`M.qaWaste()`/`M.qaStep()`** | ~11,300 |
| `js/data.js` | 선수 500·감독 50·리그(**2부 상한 66 · 1부 하한 69**)·전술 카드 **18**·초상화 `DS.Art`·`POT_RANGE`·소수 성장·`LOCK_FX`·**초기 스쿼드 은 3명** + **v57 `ROLES[].desc/run/gain`(쉬운 움직임 설명 11종) · `roleGainNorm`/`roleGainList`/`roleBonusOf`/`applyRole`/`ensureRoleBonus` · `statSheet`의 `roleBonus.atk/def` · `subStats`의 세부 상승치** | ~5,010 |
| `js/game.js` | 화면·라우팅·상태 — 기존 기능 + **v41 `cupInit/cupApply/cupNext/cupBracketHTML` · `seasonAwards/hofAdd/hofHTML` · `boardPool/boardHTML` · `EVENT_POOL/openLockerEvent` · `SM_THEMES/smatchRecord/smatchStatsHTML` · `ensureSeasonExtras`** | ~6,800 |
| `js/data.js` | 선수 500·감독 50·리그(**2부 상한 66**)·전술 카드 **18**·초상화 `DS.Art`·`POT_RANGE`/`fitPot`·소수 성장·`LOCK_FX`/`teamMood`/`potPct`·`INITIAL_EUN` + **v42 `PASSIVES`·`REP_TIERS`·`CONT_CLUBS`·`MGR_SKILLS`·`FORM_LV_XP`·`TOWER`·`RESEARCH`·`SPONSOR_DEALS`·`FACILITIES`(아카데미)·`FAC_LV_MAX`/`FAC_MASTER_TIER`/`coachSlots`·`potOf` 각성 보너스·아카데미 시설 일러스트** | ~4,480 |
| `js/game.js` | 화면·라우팅 — `playerModal`(상세창) · `ctacHTML` · `moodHTML`/`rosterHTML` · `TUT_STEPS` · `seasonPrize` · `buildMatchCfg`/`qaCfg` · `talkHTML` · `coachOneLine` · **v47 `GUIDE_STEPS`(4단계)/`guideBookModal()`/`GUIDE_BOOK`/`guideBookBody()`/`hintBarHTML()`/`tipCardHTML()`/`guideTipsOn()`** · 결과서·세이브 + **v42 `ensureV42`/`repAdd`/`repHTML` · `v42Action`(액션 라우터) · `passiveHTML`/`awakenInfo`/`doAwaken`/`passPickModal` · `skillTreeHTML`/`skillFx`/`formationLvHTML` · `retireModal`/`doRetire`/`coachListHTML`/`mentorTick` · `contInit`/`contApply`/`contBracketHTML`/`contHTML` · `towerHTML`/`towerClear` · `facilityCardHTML`/`researchHTML`/`dealHTML`/`auditionHTML` · `renderClub` 서브탭 4개 · `v42Income`/`v42After`/`v42MatchPayload`** | ~8,570 |
| `js/pvp.js` · `js/bgm.js` | 비동기 PvP(**`LIMITS.levelMax 40`·`powerMax 95`·`pvpRating` 잠재 상한**) / 테마 BGM | 705 / 675 |
| `js/iap.js` | **v94 테스트 상점·인앱결제** — `IAP_PUBLIC`(=false) · 상품표(`secList`/`PASSES`/`ONCE`/`slotProducts`) · 권한 저장(`dot-soccer-iap-v1`) · `Bridge`(AndroidBilling·TWA DigitalGoods·테스트) · 상점 UI(`#m-iap` 3탭·결제 확인 시트) · 전면 광고 훅(`adDue`/`adShow` 5초) · `DS.IAP{owns,grant,open,adState,presetSlots,quickOK,state}` | ~640 |
| `scripts/v94_check.py` | **v94 검증 하네스** — `[출력폴더] [ver\|gate\|shop\|buy\|slots\|ad\|quick\|regress\|ui\|live]`. 노출 제어 · 상점 3탭 · 테스트 결제/유지/복원 · 세이브 슬롯 전환 · 광고 3경기 · 빠른 진행/프리셋 · 90분 완주 | — |
| `preview/v94/` | v94 스크린샷 — lobby-normal / lobby-admin / shop-secretary·pass·club / shop-confirm / shop-owned / shop-740x360 / shop-915x412 / ad-5s / ad-kickoff / quick-button·result·presets / secretary-room / owner-badge / regress-result | — |
| `assets/portraits/pNNN.png` | 선수 초상화 **700장**(카드·상세창) | v100b에서 p501~p700 200장 추가 |
| `assets/portraits/head/pNNN.png` | 피치 원형 토큰용 두상 **700장** | v100b에서 200장 추가 |
| `css/style.css` | HUD·모달·회전 안내 + v41 `.cup-*`/`.bk-*`/`.aw-*`/`.hof-*`/`.bg-row`/`.trophy-card` + **v42 `.club-sub`/`.club-sum` · `.rep-*` · `.fac-mst` · `.aw-box`/`.aw-bar` · `.pslot`/`.passrow` · `.sk-grid`/`.sk-branch` · `.form-lv` · `.tw-row`/`.tw-*` · `.rs-row` · `.deal-card`/`.dc-*` · `.mday-row` · `.coach-row`/`.ret-row`/`.retire-hero` · `.aud-row`/`.aud-id`** + **v47 `.tb-guide` · `.gb-sheet`/`.gb-tabs`/`.gb-tab`/`.gb-row`/`.gb-no`/`.gb-tx`/`.gb-note`/`.gb-opt` · `.co-hint`(+`.compact`) · `.m-tip47` · `.adv-tip`** | ~3,130 |
| `sw.js` | 서비스워커 — 캐시 **`dot-soccer-v60-20261201`**, 네트워크 우선(프리캐시 URL도 `?v=60&b=62`) | 44 |
| `scripts/v60_check.py` | **v60 검증 하네스** — `[출력폴더] [all\|axes\|ui\|formation\|engine\|season\|cwc\|legacy\|contract\|record\|layout\|balance\|live]`. 감독 능력치 동등화(특기 6점·육성 배율) · 3축 4/4/8종 · 포메이션 42종·변형 28종·11명 구성 · 엔진(라인·압박·블록·패스·롤/카드 시너지) · 12시즌 시뮬(연대기·생태계·룰 시즌 5/10·계약) · 클럽 월드컵 3라운드 · 영구 결번 · 계약 오퍼/이적 · 기록실 · 3해상도 · 12경기 밸런스 |
| `scripts/v60_push.py` | **v60 배포** — Git Data API(blob→tree→commit→ref) · 코드+문서+`preview/v60/` 스크린샷 |
| `preview/v60/` | v60 스크린샷 — form-442d / form-442w / mgrroom / mgrroom-formation / squad / squad-m03 / cwc / cwc-champion / contract-offer / legacy / record / home-season / layout-844x390 / layout-915x412 / match / rotate |
| `scripts/v59_check.py` | **v59 검증 하네스** — `[출력폴더] [all\|costs\|modal\|charge\|guide\|regress\|layout\|balance\|live]`. 등급별 비용표·5,000 fallback · 동/은/금/레전드 상세창 헤더·비용표 강조·버튼 금액 · 금화 부족 차단 · 실제 차감(2,500/4,000/6,000/9,000) · 도감 안내 · v58 회귀(GK 잠금·7/6종) · 844×390·915×412·390×844 · 12경기 밸런스 | — |
| `scripts/v59_push.py` | **v59 배포** — Git Data API(blob→tree→commit→ref) · 코드+문서+`preview/v59/` 스크린샷 | — |
| `preview/v59/` | v59 스크린샷 — poschg-dong / poschg-eun / poschg-geum / poschg-legend / poschg-poor-legend / poschg-gk-lock / poschg-915x412 / guide-poscost / home / squad / match / rotate | — |
| `scripts/v58_check.py` | **v58 검증 하네스** — `[출력폴더] [all\|field\|gk\|engine\|poschange\|oldsave\|market\|layout\|balance\|live]`. 필드 7종·GK 6종 분리, 적성도 GK 칸 제거, 포지션 변경 필드 전용, 엔진 6종 연결(ref/pos xG · han 쳐내기 · aer 캐칭/펀칭 · kck 골킥 · one 1:1), 옛 세이브 매핑, 이적시장 카드 구분, 20경기 밸런스 | — |
| `scripts/v58_push.py` | **v58 배포** — Git Data API(blob→tree→commit→ref) · 코드+문서+`preview/v58/` 스크린샷 | — |
| `preview/v58/` | v58 스크린샷 — field-detail / field-aptmap / field-poschg / gk-detail / gk-badge / gk-poslock / gk-evolve / market-gk-vs-field / market-card-gk / market-card-field / market-gk-detail / squad / match | — |
| `scripts/v57_check.py` | **v57 검증 하네스** — `[출력폴더] [all\|roles\|modal\|evolve\|persist\|pump\|oldsave\|layout\|balance\|live]`. 롤 11종 쉬운 설명(금지어 검사)·진화 모달 칩/비용/넘침·진화 실행·**영구 유지(재계산·레벨업·새로고침·시즌)**·반복 진화 펌핑·옛 세이브 보정·화면 회귀·12경기 밸런스 | — |
| `scripts/v57_push.py` | **v57 배포** — Git Data API(blob→tree→commit→ref) · 코드+문서+`preview/v57/` 스크린샷 | — |
| `preview/v57/` | v57 스크린샷 — evolve-modal / evolve-modal-active / evolve-modal-note / evolve-modal-915x412 / after-evolve / persist-season / evolve-list / player-role / home / squad / club-roles / match / rotate | — |
| `scripts/v38_*.py` · `scripts/v38b_*.py` | v38 검증 하네스 4종 + v38b 5종 | — |
| `scripts/v39c_check.py` | **v39c 전력 검증** — 표시 전력(teamPower) vs 상대 strength vs 실제 경기 결과. 유저 세이브를 재현(적성 10 · raw 66 → 표시 80)해 `qaCfg` → `qaSim` 20경기 집계. `--before` 로 v39b 방식(raw 평균 gap) 비교 |
| `scripts/v39c_sim.py` | **v39c 엔진 계측** — 대칭 OVR 스쿼드로 레인 분포(atkLaneSide)·패스 방향(후진 패스)·오프사이드·슈팅 레인을 수정 전/후 비교 |
| `scripts/v39c_smoke.py` | **v39c UI 스모크** — 844×390 90분 완주·전력 대조·회전 안내·오류/4xx. `URL=` 로 라이브 검증 |
| `scripts/v40_check.py` | **v40 검증 하네스** — `[출력폴더] [all\|squad\|talk\|match\|rotate\|live]`. 프리셋 4종·내 저장 지속성·마이팀 레이아웃 계측 · 하프타임 팀 토크 선택/후반 배너/체력 +3 · 90분 완주·수석코치 1줄·토큰·fps · 세로 회전 · 오류/4xx |
| `scripts/v41_check.py` | **v41 검증 하네스** — `[출력폴더] [all\|cup\|club\|smatch\|season\|event\|match\|cupmatch\|smmatch\|rotate\|oldsave\|live]`. FA컵 편성·게이트·상금·승부차기·대진표 · 시상식/명예의 전당 · 보드진 목표 · 이벤트 9종 · S매치 테마/배지 · 옛 세이브 보정 · 90분 완주 |
| `scripts/v41_visual.py` | **v41 화면 캡처** — 844×390에서 FA컵 카드·트로피/명예의 전당·S매치 테마·시상식·이벤트·대진표를 스크롤해 캡처하고 카드 높이/넘침을 계측 |
| `scripts/v42_check.py` | **v42 검증 하네스** — `[출력폴더] [all\|club\|awaken\|skill\|retire\|cont\|tower\|house\|season\|match\|oldsave\|rotate\|live]`. 클럽 서브탭·시설 마스터 게이트 · 각성/패시브 엔진 반영 · 감독 스킬/숙련도 · 은퇴·코치·멘토링 · 대륙 16강·게이트·우승 · 타워 룰/첫 클리어 · 연구소·스폰서·오디션 · 시즌 전환 · 90분 완주 · 옛 세이브 · 844×360/390×844 | — |
| `scripts/v42_visual.py` | **v42 화면 캡처·계측** — 홈/클럽 4탭/상세 각성/패시브 선택/스킬트리/타워/대진표/오디션/결과서 v42 블록 | — |
| `scripts/v42_regress.py` | **v41 회귀 하네스 이식** — v41 기능(FA컵·시상식·보드진·이벤트·S매치)을 v43 빌드에서 재검증 | — |
| `scripts/v43_sim.py` | **v43 시즌 시뮬** — 실제 `qaCfg`+`M.start`+`qaSim` 으로 리그 38R + FA컵/대륙/타워/S매치 + 특훈·시설·스킬·연구·각성·패시브·이적 정책을 4시즌 돌리고 시즌별 금화·명성·MP·재료·전력·OVR·0:0·득실을 집계. `RESERVE=25000`(이적 병행) · `BATCH=4`(페이지 메모리) | — |
| `scripts/v47_check.py` | **v47 검증 하네스** — `[출력폴더] [all\|guide\|tut\|tip\|ui\|oldsave\|rotate\|live]`. 도감 3탭·팁 토글 지속 · 홈 4단계 · 코치마크 개편 문구 · 하프타임/68분 팁·2회 상한·끄기 존중 · 1줄 힌트 접기 · 옛 세이브 · 844×390/390×844 · 라이브 md5 | — |
| `scripts/v47_push.py` | **v47 배포** — Git Data API(blob→tree→commit→ref) · 코드+문서+`preview/v47/` 스크린샷 | — |
| `scripts/v48_check.py` | **v48 검증 하네스** — `[출력폴더] [all\|sim\|air\|match\|ui\|oldsave\|rotate\|live]`. 확률표·치고 들어가기·박스 비중/거리 밴드·공중 크로스/마무리·롱샷 카드·중거리 장인 예외·70v60 · `M.qaAir` 마무리 연출 · 90분 완주/fps · 옛 세이브 · 세로 회전 · 라이브 md5 | — |
| `scripts/v48_sim.py` | **v48 밸런스 시뮬** — `python3 scripts/v48_sim.py [홈OVR 원정OVR 경기수]`. 같은 하네스로 v47 라이브(`URL=...?v=47&b=49`)와 비교 가능 · `--tag=` | — |
| `scripts/v48_push.py` | **v48 배포** — Git Data API(blob→tree→commit→ref) · 코드+문서+`preview/v48/` 스크린샷 | — |
| `scripts/v49_check.py` | **v49 검증 하네스** — `[출력폴더] [all\|sim\|parry\|sweep\|onetwo\|corner\|gkup\|waste\|match\|ui\|oldsave\|rotate\|live]`. 4종 연출 발동·문구 · 코너 위치/박스 인원/낙하 지점 · 90분 완주 · 라이브 md5 | — |
| `scripts/v49_sim.py` | **v49 밸런스 시뮬** — `python3 scripts/v49_sim.py [홈OVR 원정OVR 경기수]`. 득점·0:0·박스 비중·공중 크로스 + v49 4종 발생 횟수. `URL=...?v=48&b=50` 으로 v48 라이브와 같은 하네스 비교 | — |
| `scripts/v49_push.py` | **v49 배포** — Git Data API(blob→tree→commit→ref) · 코드+문서+`preview/v49/` 스크린샷 | — |
| `scripts/v50_check.py` | **v50 검증 하네스** — 62v62/70v60 밸런스 · v48/v49 회귀 · **물리 텔레포트 0건** · 쿠션 트래핑/루즈볼/스핀 · 드리블·공중 그림자 캡처 · 90분 완주 · 옛 세이브 · 세로 회전 · 라이브 md5 | — |
| `scripts/v50_sim.py` | **v50 밸런스 시뮬** — `python3 scripts/v50_sim.py [홈OVR 원정OVR 경기수]`. 득점·0:0·슛·xG + v50 공 물리(jump·trap·loose·spin) + v48/v49 회귀. `URL=...`로 다른 빌드와 같은 하네스 비교 | — |
| `scripts/v50_push.py` | **v50 배포** — Git Data API(blob→tree→commit→ref) · 코드+문서+`preview/v50/` 스크린샷 | — |
| `scripts/v52_check.py` | **v52 검증 하네스** — `[출력폴더] [all\|view\|cam\|full\|layout\|regress\|live]`. 중계뷰 1.42/토큰 0.62 · **캔버스 8띠 잔디 비율**(관중석 노출) · 카메라 팬/줌/세로 고정 · 전체뷰 · 844×390·915×412·390×844 레이아웃 · 90분 완주 · 라이브 md5 8/8 | — |
| `scripts/v52_sim.py` | **v52 밸런스 시뮬** — `python3 scripts/v52_sim.py [홈OVR 원정OVR 경기수]`. 득점·0:0·슛·xG + v48/v49/v50 회귀 + **`M.v52()` 밀집도**(nnPx·nearPair%·widthAvg·3줄 y). `BUILD=51 BUST=53` 으로 v51 기준선 비교 | — |
| `scripts/v52_shot.py` | **v52 중계뷰 스크린샷** — 844×390 실경기 6컷 + 카메라 표본 + 전체뷰. `URL=` 로 라이브도 같은 하네스 | — |
| `scripts/v54_check.py` | **v54 검증 하네스** — `[출력폴더] [all\|stat\|level\|youth\|role\|legend\|match\|oldsave\|layout\|live]`. 8대 스탯·레벨업 보상·유소년(은+/1명/졸업)·롤 11종·필살기·90분 완주·옛 세이브·레이아웃·라이브 md5 | — |
| `scripts/v54_sim.py` | **v54 밸런스 시뮬** — 62v62/70v60 득점·0:0·슛·xG + `M.v54()`(박스 안 비중·컷백·원터치·포처/타겟/폴스나인·필살기·롤). `BUILD=53 BUST=55` 로 v53 대조 | — |
| `scripts/v54_push.py` | **v54 배포** — Git Data API(blob→tree→commit→ref) · 코드+문서+`preview/v54/` 스크린샷 | — |
| `preview/v54/` | v54 스크린샷 — detail-sub8 / detail-level / market-sub8 / youth / youth-limit / youth-graduate / legend-cutin / legend-detail / match-live / match-report / rotate | — |
| `scripts/v52_push.py` | **v52 배포** — Git Data API(blob→tree→commit→ref) · 코드+문서+`preview/v52/` 스크린샷 | — |
| `preview/v52/` | v52 스크린샷 — broadcast / play1~3 / camera / full / match / match-report / home / rotate | — |
| `scripts/v51_check.py` | **v51 검증 하네스** — 1군 포지션 변경(5,000원) · GK 전환 · 자금 부족 · 레이아웃 · 회귀 · 라이브 md5 | — |
| `preview/v50/` | v50 스크린샷 — ball-live / ball-zoom / air-ball-zoom / air-shadow1~3 / match / match-result / home / squad / club / rotate | — |
| `preview/v49/` | v49 스크린샷 — parry/secondball/sweep/onetwo(+return)/corner-box/corner-air/gkcorner/waste/match/match-result/home/squad/club/rotate | — |
| `scripts/v46_check.py` | **v46 검증 하네스** — `[출력폴더] [all\|auto\|round\|manual\|reward\|reward2\|oldsave\|ui\|rotate\|live]`. 유망주 자동 2군 등록 · 리그 라운드 U-18 자동 출전 · 수동 대기 유지 · U-18 1위/2~3위/득점왕 보상 지급·중복 방지 · 옛 세이브 보정 · 레이아웃 계측 | — |
| `scripts/v45_check.py` | **v45 검증 하네스** — `[출력폴더] [all\|cards\|callout\|touch\|match\|balance\|rotate\|oldsave]`. 발동 배너·발밑 오라·전술 콜아웃·터치 지시 2줄 콜아웃·90분 완주/fps·무카드 밸런스·세로 회전·옛 세이브 | — |
| `scripts/v45_cards.py` | **v45 대조 시뮬** — 같은 스쿼드로 `plain`(무카드) / `cards`(카드6장 자동) / `att`(카드+공격적·전방압박) / `both`(총공세)를 30경기씩 돌려 승률·득점·슈팅·xG·점유를 비교 | — |
| `scripts/v45_cardsel.py` | **v45 카드별 영향력** — `qaSim({holdCard})` 로 카드 한 장을 계속 켜 두고 90분을 돌려 18종 각각의 슈팅·xG·점유 변화를 잰다 | — |
| `scripts/v43_stack.py` | **v43 중첩 폭주 검사** — 전력 80으로 맞춘 스쿼드에 각성5·패시브Lv3×2·스킬16·숙련5·시설10을 겹치고 2부/1부/타워10층 상대 10경기씩. `bare`와 비교 | — |
| `scripts/v43_audit.py` | **v43 수입/지출·성장 실측** — 경기 종류별 보상(홈/원정·승/무/패·시설·명성), 시설/각성/교환 비용 표, `DS.matchExpGain` 기반 성장 페이스 | — |
| `preview/v42/` | v42 스크린샷 18장 | — |
| `scripts/v39b_pace.py` | **v39b 성장 페이스 계측** — 시즌(38R) 단위로 나이·유소년 배율·훈련을 함께 굴려 잠재 도달 라운드/시즌을 잽다. `--cfg` 로 상수 덮어쓰기, `--grid` 로 후보 격자 탐색 | — |
| `scripts/v39b_check.py` | **v39b 검증** — 상수 · 새 세이브 유소년 6시즌 실제 성장 · 90분 완주 · 상세창 성장 블록 · 특훈 3회 체감 | — |
| `scripts/v39b_live.py` | **v39b 라이브 검증** — `?v=39&b=40` 상수·90분 완주·상세창·회전·오류/4xx (기본 URL이 라이브) | — |
| `preview/v39b/` | v39b 스크린샷(결과서 · 상세창 성장 · 특훈) | — |
| `preview/v38/` · `preview/v38b/` | v38 · v38b 스크린샷 | — |

---

## 6. 손대지 말 것 / 주의

- **`assets/portraits/`·`assets/portraits/head/` 삭제 금지** — 500명 얼굴이 전부 여기에 있다.
- **`js/data.js`의 `potOf/rawRating/growAttr`** — v33 잠재력 상한. `ratingOf()`는 `min(rawRating, pot)`이어야 한다. `growAttr` 의 **`p.dev` 누적**은 상세창 성장 이력의 근거이므로 지우지 말 것.
- **`js/match.js`에 `DS.Q`/`DS.PIXEL`/`DS.CHIBI` 참조를 다시 넣지 말 것** — v37에서 삭제된 모듈이다(참조하면 즉시 ReferenceError).
- **세이브 키(`dot-soccer-v3-save`)·구단 코드(`?vs=`)·저장소 이름(`Dot-soccer`)** 은 바꾸지 않는다. 새 필드(`ctac`/`tut`/`form`/`dev`/`expTotal`)는 **로드 시 기본값 보정**을 반드시 함께 넣는다.
- **v35 사이드 AI**(`centerCrowd`·`wideOutlet`·컷백/크로스)는 v38 커스텀 전술의 **가산 계수 위에서** 돌아간다. `ctacWing()` 을 곱셈으로 바꾸면 기본 흐름이 죽는다.
- 버전을 올릴 때 `?v=` 를 `index.html`·`manifest.webmanifest`·`sw.js`·`README.md` 에 맞추고 `sw.js` 캐시 이름도 함께 올린다.
- **v41 새 필드(`cup`·`stats`·`hof`·`boardGoals`·`boardSeason`·`sMatch`·`events`·선수별 `years/ovrMax/fromSeason/awardList`)는 로드 기본값 보정을 지우지 말 것** — 없으면 옛 세이브에서 시즌 화면이 빈 채로 뜨거나 `renderHome` 이 깨진다. `ensureSeasonExtras()` 가 `renderAll` 마다 한 번 더 잡아 준다.
- **v42 새 필드(`S.v42.*`·`S.facilities.academy`·선수별 `awaken`/`pass[2]`)도 로드 보정 필수** — `ensureV42(d)`가 전부 채운다. `load()` 안에서 `ensureV42(d)`를 지우면 옛 세이브에서 클럽 탭·상세창이 깨진다.
- **`potOf(p)`는 `p.pot + p.awaken`** — 각성 보너스를 빼면 잠재 상한 돌파가 사라지고, 각성 상한(0~5) 클램프를 풀면 무한 성장이 된다.
- **새 경기 종류(`cont`·`tower`)는 `S.round`를 절대 올리지 않는다** — `finishMatch`의 `kind === 'league'` 분기만 라운드를 진행한다. `startMatch`의 게이트(`contNext()`의 `open`)와 타워 이용권 차감도 지우지 말 것.
- **클럽 탭은 서브탭(`clubSub`) 구조** — 카드를 추가할 때는 해당 서브탭 분기에 넣는다. 서브탭 바(`.club-sub`)와 요약 칩(`.club-sum`)은 `.screen.on` 그리드에서 `grid-column: 1 / -1`을 유지해야 3열 그리드에 끼어들지 않는다.
- **매치 엔진의 v42 훅은 `pbOf(p)` 캐시 경유** — `p.pbv`를 경기 시작(`M.start`)에서 비우고 첫 호출에 계산한다. 선수 객체에 직접 패시브 계산을 매 프레임 돌리면 60fps가 떨어진다.
- **FA컵은 리그 라운드를 건드리지 않는다.** `finishMatch` 의 `kind === 'league'` 분기에서만 `S.round++`·`playMatchRows` 가 돈다. 컵·이벤트 경기에서 `S.round` 를 옮기면 38R 결산과 충돌한다.
- **v43에서 득점을 만지는 곳은 `js/match.js`의 `V39_ACC`·`V39_XG` 두 상수뿐** — 홈·원정 공통이라 전력차를 흔들지 않는다. 다른 곳(결정력·xG·`finishBase`)과 겹쳐 올리면 0:0은 줄지만 대승이 늘어난다(`scripts/v43_stack.py`로 확인).
- **`MP_EX`(MP 교환 비율)와 `awakenInfo()`의 `2 + a`** 는 v43 밸런스의 핵심 값이다. 코어 요구를 되돌리면 4시즌에 각성 1회로 다시 막힌다.
- **타워 `repeat` 보상**은 `towerClear()`에서 지급하고 결과서에는 아직 카드가 없다(첫 클리어만 카드). 카드를 추가할 때 `report.tower.repeat`를 쓰면 된다.
- `cupInit()` 은 `teamPower()` 를 쓰므로 **`S` 가 준비된 뒤**(boot 이후 `ensureSeasonExtras`)에만 불러야 한다. `load()` 안에서는 `ensureCupFields(d)` 로 필드만 만든다.
- **v45 — 전술 카드 지속시간(`js/data.js` `CARDS[].dur` 8~26초)은 유저 지시로 고정값이다.** 체감은 `js/match.js` 의 `V45` 배율표로만 조절한다. `dur` 을 늘리면 168초 경기에서 경기 내내 버프가 켜져 "승부처에 짧고 굵게" 설계가 깨진다.
- **`V45` 가산은 반드시 `buffOf(fx) > 0` 조건 안에 넣는다** — 밖으로 빼면 무카드 기본 밸런스(v44: 62v62 1.27:0.77 · 0:0 10%)가 바뀐다. `scripts/v45_cards.py plain` 모드로 확인한다.
- **터치라인 배율은 `TOUCH_SHOT`·`TOUCH_CLEAR`·`TOUCH_CHASE` 세 표**에 모여 있다. 기본값(균형·보통·표준)은 1·0 이라 무지시 경기는 그대로다. `M.touchState()`/`M.v45().touch` 로 현재 배율을 읽는다.
- **`M.qaSim({holdCard})` 는 하네스 전용**이다. `applyCard` 를 반복 호출하므로 세트피스처럼 발동형 효과가 계속 터진다(카드별 영향력 측정용이며 실제 플레이 수치가 아니다).
- **전술 콜아웃은 `tacCall()` 한 곳**으로만 띄운다(0.35초 간격 제한). 압박 스웜 콜아웃은 `updateTargets` 의 4초 제한(`v45t.lastPressCall`)을 지키지 않으면 화면이 시끄러워진다.
- **v46 — 자동 등록은 `autoReserveProspects(list)` 로 넘어온 '새로 들어온 선수' 목록에만 적용한다.** `S.reserve.ids` 를 아카데미 전체로 다시 만드는 방식(`ids = youth.intake.map(...)`)으로 바꾸면 유저가 '대기'로 돌린 선택이 매 렌더마다 되살아난다.
- **`S.reserve.autoReg` 는 옛 세이브 1회 보정 표식**이다. `load()` 의 v46 보정 블록은 `played === 0 && ids.length === 0` 일 때만 등록하고, 이 값을 1로 세운 뒤 다시 돌지 않는다.
- **U-18 순위 보상은 `aca.awarded` 로 한 번만 지급한다.** `newSeason` 에서 `applyAcademySeasonReward(rv.academy)` 를 부르는 위치를 옮기더라도 이 플래그 검사를 빼지 말 것.
- **`reserveMVPCand()` 는 `ai` 득점자를 건너뛴다** — 다른 구단 U-18 선수가 우리 승격식 대상이 되면 `youthById()` 가 null 이 되어 승격식 시트가 빈 채로 뜬다.
- **`reserveTopScorers()` 출력에는 `id`·`ai` 가 실려 있어야 한다** — 득점왕 보너스 EXP(+150)는 `scorerBonus.id` 로 유망주를 찾아 지급한다(id 가 비면 EXP가 증발한다).
- **v47 — 경기 중 전술 팁은 `M.tipFor('half'|'late')` 두 슬롯뿐이다.** 슬롯을 늘리거나 `v47.count` 상한(2)을 풀면 한 경기에 힌트가 계속 떠서 경기 화면이 시끄러워진다. 하프타임 패널은 재렌더(`renderAdvice`)가 잦으므로 `tipFor` 는 **캐시 반환**이어야 하고(매번 새로 만들면 카운트가 늘어난다), 패널이 그린 뒤 `tipPanelMark()` 를 반드시 부른다.
- **`cfg.tips === false` 는 '힌트를 만들지 않는다'는 뜻**이다 — `tipFor` 첫 줄 가드를 지우면 도감에서 끈 유저에게도 팁이 뜬다. `buildMatchCfg` 의 `tips: guideTipsOn()` 도 함께 지켜야 한다(QA 경로 `qaCfg` 포함).
- **팁 문구를 고칠 때는 `v47Pick()` 과 `V47_LATE_SAME` 두 곳만** 만지면 된다. 카드 이름·지속시간(예: 파이브백 26초)을 문구에 적었으므로 `js/data.js` `CARDS[].dur` 을 바꾸면 문구도 같이 고칠 것.
- **초보 가이드 상태는 `S.guide`(`done`·`open`·`hidden`·**`tips`**·**`hide`**) 하나**다. `guideState()` 가 옛 세이브에서 `tips`·`hide` 를 채우므로 로드 보정을 따로 만들지 않았지만, `guideState()` 호출 없이 `S.guide.tips` 를 직접 읽는 코드를 새로 넣으면 옛 세이브에서 `undefined` 가 된다.
- **`GUIDE_STEPS` 는 4단계 고정 표기(`/4`)가 아니라 `GUIDE_STEPS.length` 로 그린다** — 단계를 늘릴 때 `guideHTML()` 의 숫자를 손으로 고치면 어긋난다.
- **도감은 `setSheet()` 재사용**이라 `#modal` 하나만 쓴다. `guideBookModal()` 끝의 `guideMark('tactic')` 은 저장+홈 재렌더를 부르므로, 모달을 여는 다른 흐름(플레이어 상세 등)에서 재사용하지 말 것.
- **v48 — 슛 확률은 `js/match.js` `V48.shotNear/shotMid/shotFar` 세 값, 파고들기 기준은 `V48.penMin/penPress/penK`, 크로스 비중은 `V48.airCross`, 마무리 결정력은 `V48.headXg/volleyXg/acroXg` 한 곳**에 모여 있다. 다른 곳(`V39_XG`·`V39_ACC`·`finishBase`·`qualityK`)과 겹쳐 올리면 박스 슛이 늘어난 만큼 골이 폭증한다(초기 실측 2.67골).
- **`shoot()` 의 `nearK`(박스 ×0.68 · 11.5~16 ×0.97 · 16~22 ×1.12 · 22m+ ×1.10)는 `fin` 슛에는 걸지 않는다** — 헤더/발리/아크로바틱은 `fin.xgK` 로만 조절한다. `if (!fin) { nearK } else { fin.xgK }` 구조를 지울 것.
- **오픈 찬스 강제(`openChance && pressure > 9`)의 9를 낮추면** 15~30m 슛이 곧바로 쏟아진다(v47은 2.5/5.5였고 그래서 중거리 94%였다). 값은 `decide()` 안 두 곳(강제 분기 · `openFree`)에 같이 있다.
- **`penetrate()` 의 드라이브는 `p.driveT` 로 결정을 잠시 미룬다** — `updateBall` 의 `if (c.driveT > 0) { actionTimer = 0.10; return; }` 를 지우면 드라이브가 0.1초 만에 다른 선택(패스/슛)으로 끊겨 박스 안 결정이 다시 사라진다. `movePlayer` 의 `driveT ×1.22` 가속도 한 쌍이다.
- **공중 크로스는 `ball.kind='contest'` + `ball.contest.inplay=true`** 로 들어간다. `resolveContest()` 첫 분기(`if (ct.inplay) { resolveAirCross(ct); return; }`)를 지우면 세트피스 대형(`spLayout`) 경합으로 잘못 흘러 코너 대형이 없는 인플레이에서 선수 배치가 깨진다.
- **`M.qaAir(h)` 는 하네스 전용** — 홈 측면·ST 를 강제로 배치하고 크로스를 올린다. 실제 플레이 경로가 아니므로 밸런스 측정에는 쓰지 말 것(측정은 `M.qaSim`).
- **`v48t` 계측기는 `M.start` 에서 `blankV48()` 로 초기화**한다. 새 카운터를 추가하면 `blankV48()`·`M.v48()` 두 곳에 같이 넣어야 경기 간 값이 누적되지 않는다.

### 6-1. v54 주의
- **`V54.boxD`(18.9) 하나가 '박스'의 정의**다 — `decide()` 의 `inBox`, `shoot()` 의 박스 슛 계측·`nearK`, `V54.slotX`. 예전 `11.5` 를 다시 넣으면 박스 슛 판정과 xG 보정이 6야드 기준으로 되돌아간다(사용자가 보는 박스와 지표가 어긋나던 원인).
- **8대 세부 스탯은 저장하지 않는다** — `DS.subStats(p)` 가 s·t·p·pos·tough·stamina·set.ck·`p.subB` 에서 계산하고 `p._sub`/`p._subKey` 에 캐시한다. 능력치를 바꾸는 코드를 새로 넣으면 `p._sub = null` 로 캐시를 비워야 한다(`DS.growSoft`·`statSheet` 경유 코드는 자동).
- **`DS.subK()` 계수는 밸런스에 직접 걸린다** — `shoot()`(fin) · `kickPass()`(pas) · `tryTackle()`(def) · `dribbleSkill()`(drb). span(0.24~0.28)을 키우면 스탯 차이가 경기력을 크게 흔든다.
- **레벨업 보상은 OVR 을 건드리지 않는다** — `DS.levelBonusApply()` 는 `p.subB`(세부 스탯)와 `p.mile`/`p.role3`/`p.lv5`/`p.lv8` 만 만진다. `potOf`/`rawRating` 을 손대면 v53 완숙 곡선과 충돌한다.
- **`DS.ensureLevelBonus()` 는 `p.mileV = 54` 로 한 번만** — `ensureV42Player()` 안에서 호출된다. 플래그를 지우면 로드할 때마다 보너스가 누적된다.
- **유소년 승격 제한은 `doYouthPromote()` 한 곳**이다(MVP 승격식도 이 함수를 탄다). `S.youth.promoN/promoSeason` 을 리셋하지 말 것 — 시즌이 바뀔 때 `ensureYouth()` 가 초기화한다.
- **졸업 매각은 `ensureYouth()` 의 시즌 전환 블록**에서만 돈다. `youthGraduate()` 는 `S.money`·`S.log`·`S.youth.gradLog`·`S.gradNotice` 를 함께 갱신하고, 같은 시즌에 두 번 불리면 안 된다(시즌 비교 가드 유지).
- **레전드 필살기는 `legendReady()` 의 상한·쿨다운을 반드시 통과**해야 한다(`V54.legendMax 2` · `legendCool 24`). 상한을 풀면 레전드 한 명이 경기를 지배한다. `M.qaLegend()` 는 하네스 전용(강제 발동).
- **롤 `gain` 은 표시용** — 초기 스쿼드·상대 AI에 롤을 붙여도 OVR·전력은 변하지 않는다. `DS.pickRoleFor` 를 경기 중에 호출하면 매 프레임 난수가 흔들리므로 `M.start` 전에만 배정한다.
- **`attackTarget()` 의 롤 블록은 `v54t.roleTouch` 를 프레임마다 센다** — 계측용이며 밸런스에 영향이 없다. 계측을 새로 넣을 때 `blankV54()` 에도 함께 추가해야 경기 간 누적되지 않는다.

### 6-2. v57 주의
- **진화 상승치는 `p.roleBonus` 하나에만** — `p.stats.atk/def` 를 직접 만지는 코드를 다시 넣으면 다음 `DS.statSheet()` 재계산에서 사라진다(v56 버그의 원인). `DS.applyRole(p, key)` 를 쓰면 된다.
- **`ROLES[].gain` 키는 `atk·def·fin·pas·drb·cro·phy·gk` 8개뿐** — `s`/`t`/`p`(기본기)를 넣으면 OVR·잠재력이 흔들려 v53 완숙 곡선과 v39c 전력 기준이 깨진다. 새 상승치를 넣으려면 `DS.ROLE_GAIN_ORDER`·`DS.ROLE_GAIN_LABEL` 에 키를 같이 추가해야 표시된다.
- **`DS.subStats()` 의 캐시 키에 `roleBonus` 가 들어 있다** — 캐시 키 배열에서 빼면 진화 직후 세부 스탯이 예전 값으로 남는다. `applyRole`/`ensureRoleBonus` 가 `p._sub = null` 을 같이 비운다.
- **`statSheet` 는 `rb.atk`/`rb.def` 만 더한다** — 세부 스탯 키(`fin` 등)를 여기서 또 더하면 `subStats` 와 이중 가산된다.
- **상대 AI(`buildAwaySquad`)에는 `roleBonus` 를 주지 않는다** — 진화는 유저가 금화로 사는 보상이다. AI 에도 주면 유저 투자분이 상쇄된다(12경기 실측 합계 골 차이 0.25골).
- **`DS.ensureRoleBonus()` 는 `p.roleBonus` 가 없을 때만** 채운다(재로드·매 렌더 중복 가산 금지). `ensureV42Player()` 경유로 로드 시 1회.
- **포지션 변경(`doPosChange`)은 롤이 바뀌면 상승치도 교체**한다 — 이 블록을 지우면 예전 롤의 상승치가 남아 롤과 상승치가 어긋난다.
- **모달 클래스는 `.evo-*` (`role-row` 아님)** — 클럽 롤 목록·진화 목록 모달과 공유하는 `.role-row` 스타일을 건드리면 그쪽 레이아웃이 같이 흔들린다.
- **`run` 문구는 초보자용 금지어 검사를 통과해야 한다** — `v57_check.py roles` 가 `하프스페이스·수적 우위·빌드업·레이오프·템포·지휘` 를 검사한다. 문구를 고치면 하네스를 다시 돌릴 것.

### 6-3. v58 주의
- **필드 선수에게 `gk` 세부 스탯을 다시 넣지 말 것** — `DS.SUBSTATS` 7종이 기준이다. `subStats()` 필드 분기는 `gk` 키를 만들지 않고, 옛 세이브의 `p.subB.gk` 도 무시한다(잔여 값이 있어도 표시·경기 모두 영향 0).
- **GK 판정은 `pos === 'GK'` 하나로 갈린다** — `DS.isGK(p)`(data) 를 쓴다. 화면·엔진이 서로 다른 조건(`p.group`, 스쿼드 슬롯)을 쓰면 GK가 필드 7종으로 그려지거나 반대로 GK 스탯이 빈 채로 나온다.
- **`DS.subStats()` 캐시 키에 `p.height` 가 들어 있다** — 신장(공중볼)을 바꾸는 코드를 새로 넣으면 `p._sub = null` 로 캐시를 비워야 한다.
- **`GK_SUBB_MAP` 은 옛 키 → GK 키 매핑표**다(`gk→ref`, `pas→kck`, `def→pos`, `phy/cro→aer`, `drb/spd→one`, `fin→ref`). 매핑을 지우면 옛 세이브의 레벨업·스위퍼 보너스가 GK 6종에 하나도 안 붙는다.
- **`DS.ROLE_GAIN_ORDER` 의 `gk` 키는 남긴다** — 세이브 호환(스위퍼 gain·roleBonus)용이다. 표시 이름만 `ROLE_GAIN_LABEL.gk = '반사신경'`, GK 선수 화면은 `gainLabelFor()` 로 위치선정/킥·배급까지 바꿔 보여 준다.
- **엔진 계수는 `DS.subK(p, key, span)` 경유**로만 넣는다(v58 은 span 0.26~0.30). `shoot()` 안에서 xG 에 직접 큰 상수를 곱하면 v39c 전력차·v48 거리 보정·v54 박스 보정과 겹쳐 골이 폭증/급감한다. 새 계수는 `v58t` 에 계측을 함께 넣고 `blankV58()`·`M.v58()` 두 곳을 같이 고칠 것.
- **공중볼 캐칭/펀칭(`v58GkClaim`)은 코너 · 프리킥 크로스 · 인플레이 크로스 세 경로에서 불린다** — `resolveContest()` 의 `if (ct.inplay)` 분기보다 **위**에 넣어야 코너(세트피스 경합)에도 걸린다. `v49t.reb`(리바운드 진행 중)일 때는 반드시 빠져나간다(재귀 방지).
- **1군 포지션 변경은 필드 전용** — `posChangeHTML()` 의 칩은 `fieldPosList()`(12종), `doPosChange()` 는 GK 양방향을 토스트로 막는다. 이 가드를 지우면 유저가 돈을 내고 GK를 필드로 바꿀 수 있고, GK 6종 스탯이 필드 선수에게 남아 밸런스가 깨진다.
- **유소년 스카우트 포지션 칩(`DS.POS_LIST`, 13종)은 GK 포함이 맞다** — 여기서 GK를 빼면 유소년 GK 유망주를 뽑을 수 없다. 1군 포지션 변경(`fieldPosList`)과 혼동하지 말 것.

### 6-4. v59 주의
- **포지션 변경 비용은 `DS.POS_CHANGE_COSTS` 한 표**다. `5,000` 을 코드에 다시 박지 말 것 — 표시·판정·차감이 전부 `posChangeCost(p)` → `DS.posChangeCostFor(p)` 를 거친다. 상수를 하나 더 만들면 화면 금액과 실제 차감이 갈라진다.
- **`posChangeCost(p)` 는 선수를 받는다** — v58까지의 무인자 호출(`posChangeCost()`)을 새로 넣으면 `p` 가 없어 **항상 5,000 fallback** 이 된다(동 선수에게 5,000원이 나간다). `posState`·`posBtnLabel`·`posNoteHTML`·`posChangeHTML`·`doPosChange` 다섯 곳 모두 선수를 넘기는 형태를 유지한다.
- **`DS.POS_CHANGE_COST = 5000` 은 fallback 전용**으로 남긴다 — 옛 세이브·이적시장 매물처럼 `rarity` 가 비었거나 모르는 값일 때 쓴다. 이 줄을 지우면 그런 선수에서 `undefined` 가 나와 버튼이 `undefined원으로 …` 이 된다.
- **등급별 비용표(`posCostTableHTML`)는 `DS.RARITY_ORDER` 를 돈다** — 등급을 새로 넣으면 표에 자동으로 붙는다(값은 `DS.POS_CHANGE_COSTS` 에 함께 추가). 표시는 `.pc-cost`(+`.on`) 한 줄 4칸이고 844×390·915×412 에서 **줄바꿈 0** 이다. 폰트를 키우면 430px 이하에서 두 줄이 되니 `v59_check layout` 으로 확인할 것.
- **GK 상세창은 비용표를 그리지 않는다** — `posChangeHTML()` 의 GK 분기(잠금 안내)를 지우면 골키퍼에게 바꿀 수 없는 금액표가 보인다.
- **`v58_check.py` 의 포지션 변경 비용 단언은 등급별**로 바뀌었다(`r3.cost` = `DS.game.posChangeCost(p)`). 하네스를 되돌려 5,000을 박으면 은 선수 표본에서 4,000이 나가 FAIL 한다.

### 6-5. v60 주의
- **감독 특기 수치는 `MGR_TRAIT_PT = 3` 하나**다. 감독을 새로 넣을 때 특기 값을 4·6·8 로 적으면 그 감독만 강해져 v60의 "능력치 동등" 규칙이 깨진다(등급은 경력 표시일 뿐). 새 감독은 `MGR_AXES` 에 3축 한 줄만 추가하면 된다.
- **3축은 `DS.applyAxes` → `styleOf(side)` 한 경로**로만 엔진에 들어간다. `match.js` 안에서 `cfg.homeAxes` 를 직접 읽어 다른 계수를 곱하면 홈에만 적용되는 비대칭이 생긴다(v38b에서 겪은 문제). 상대 AI 도 `cfg.awayAxes` 로 같은 경로를 탄다.
- **`styleOf()` 결과는 경기 시작 시 캐시된다(`axStyleCache`)** — 경기 중 3축을 바꾸려면 `axStyleCache = { home: null, away: null }` 을 같이 비워야 한다(지금은 경기 중 3축 변경 경로가 없다).
- **포메이션 변형은 `FORMATIONS[key].variant` + `variantOf` 로 표시**한다. `anom: true` 를 함께 주면 `managerAnomalies()`·`isAnomaly()` 가 변형을 '감독 전용 변칙'으로 오인해 칩 목록이 뒤섞인다.
- **`DS.formationLineup(key)` 순서는 ST → CF → LWF/RWF → AM → CM → DM → CB → LWB/RWB → LB/RB** (GK 제외). 호진님이 지정한 표기(`ST2 · CM2 · DM2 · CB2 · LB · RB`)를 유지해야 `v60_check formation` 이 통과한다. 순서를 바꾸면 하네스의 6개 단언이 같이 깨진다.
- **변형 지표는 가족 지표에서 파생**(`v60Metrics`)된다 — 가족 지표를 고치면 변형도 따라 움직인다. 변형만 따로 손대지 말 것.
- **감독 배치(`MANAGERS` 순회 IIFE)는 3축(`DS.mgrAxes`) 뒤에 실행돼야 한다** — `MGR_AXES`·`DS.mgrAxes` 정의보다 위로 옮기면 모든 감독이 기본 변형으로 떨어진다.
- **`S.long` 은 `ensureLong()` 하나로만 만진다** — 옛 세이브 보정(계약 3년·연대기 배열)이 여기 모여 있다. `S.long.xxx = {}` 로 새로 갈아 끼우면 연대기·결번이 날아간다.
- **시즌 전환 훅 순서**: `newSeason()` 첫머리 `lgCloseSeason()` → `lgRuleSettle()` → (기존 초기화) → `lgOpenSeason()`(연대기 → 클럽 월드컵 → AI 성장 → 룰 시즌 → 결번 → 계약). `lgRuleSettle` 을 `lgRuleStart` 뒤로 옮기면 지난 시즌 룰이 사라진 뒤 결산되어 보상이 안 나간다.
- **AI 전력 성장은 `lgOpenSeason` 안에서만** 한다 — `newSeason` 의 옛 `DS.TEAMS[i].strength + 1` 루프를 되살리면 이중 성장한다.
- **클럽 월드컵 해금은 '지난 시즌' 대륙 성적**으로 판정한다(`lgCloseSeason` 스냅샷). `contInit()` 이 `v.cont` 를 새로 만들기 전에 스냅샷을 떠야 한다.
- **특수 룰 패널티는 `v42MatchPayload` 의 `out.rule`** 로 들어간다(타워 룰과 같은 형식). 리그 경기에서만 붙고, 컵·대륙·월드컵에는 붙지 않는다.

### 6-6. v94 주의 — 테스트 상점·인앱결제
- **상점 공개는 `js/iap.js` 의 `IAP_PUBLIC` 한 값**이다. 화면 코드에 `true/false` 를 흩뿌리지 말 것 — `visible()` 이 유일한 판정이고, `game.js` 는 `iapShopOn()` 으로만 묻는다. 테스트 기간에는 **관리자 모드에서만** 열린다.
- **권한은 세이브(`S`)가 아니라 `localStorage['dot-soccer-iap-v1']`** 에 있다. `S` 에 넣으면 세이브 슬롯을 바꾸거나 초기화할 때 산 상품이 사라진다(그건 환불 사고다). `S` 쪽은 `iapApply()` 가 파생시킨 **결과**(비서 해금·지원금 지급)만 갖는다.
- **`iapApply()` 는 여러 번 불러도 안전해야 한다** — 비서 해금은 중복 push 를 막고, 지원금은 `S.iapOwner.grant` 로 세이브당 1회만. 이 가드를 지우면 새로고침마다 3,000원이 찍힌다.
- **구단주 팩의 1회성은 세이브 단위**다. 게임을 초기화하면 새 구단이므로 지원금은 다시 지급된다(비소모성 권한 자체는 유지). 의도된 동작.
- **세이브 슬롯은 `ACTIVE_SLOT` 포인터 하나로만 오간다** — `save()`·`load()` 가 `slotKeyOf(ACTIVE_SLOT)` 를 쓴다. `SAVE_KEY` 를 직접 `setItem` 하는 코드를 새로 넣으면 슬롯 모델이 깨진다.
- **슬롯 전환 중 `SAVE_LOCK = 1`** — `beforeunload`·`visibilitychange` 의 자동 저장이 갈아끼운 세이브를 되돌려 쓰는 사고를 막는다(v94 개발 중 실제로 슬롯 전환이 취소됐다). 이 잠금을 풀면 다시 재발한다.
- **`load()` 의 `ctacSave` if/else 사이에 코드를 끼워 넣지 말 것** — v94에서 3칸 배열 보정을 끼웠다가 `else` 가 다른 `if` 에 붙어 옛 세이브(전술 미저장)에서 `Cannot read properties of null` 로 세이브가 통째로 날아갔다. 보정은 `else` **뒤**에 둔다.
- **광고는 `startMatch` 의 리그 분기에서만** — `DS.IAP.adDue()` 가 **호출 자체로 1회 소모**한다. 재진입은 `opt.__adPassed` 로 1회만. 다른 곳에서 `adDue` 를 부르면 카운트가 어긋나 3경기 주기가 깨진다.
- **상점 클릭은 `data-iap`** 로만 받는다. `data-act` 로 달면 `game.js` 의 문서 클릭 라우터가 먼저 잡아 `onAction` 으로 보낸다.
- **가격·구성은 `js/iap.js` 상품표 한 곳** — `1900`/`3900` 을 화면 코드에 직접 쓰지 말 것. 비서 목록도 `DS.SECRETARIES` 에서 당겨 쓴다(별도 명단을 만들면 v89와 어긋난다).
- **빠른 진행은 가짜 점수가 아니다** — `adminSkipWhenReady()` 와 같은 `M.skipToEnd()` 를 쓴다. 새 경기 종류를 추가하면 `quickSimEligible` 의 화이트리스트도 같이 손본다(FA컵·대륙·월드컵은 제외 — 진행·보상이 걸린 경기).


## 2-43. v74 — 포메이션 상성 · 전술 궁합으로 OVR 5 차이 극복 (`?v=74&b=77`, 2026-12-03)

### ① 왜 — 유저 지시
> **"오버롤 5 정도 차이는 전술로 메꿀 수 있게. 정말 전술게임으로.. 포메이션마다 다른 포메이션
> 어디에 강하고 그 포메를 어떻게 쓰느냐에 따라서 경기가 달라지는 걸 보고 싶어"**

v73까지 포메이션은 `metrics`(press·line·width·tempo)와 슬롯 좌표, 감독 3축으로만 작동했다.
**"내 4-4-2가 상대 3-5-2에 강한가"** 를 답하는 코드는 어디에도 없었고, 전술 지시는 경기 양상만
바꿀 뿐 **전력차를 뒤집는 힘**은 없었다. OVR 5 차이는 v71 기준 약팀 승률 **5~15%** 로 사실상 끝난 경기였다.

### ② 무엇을 넣었나

| 파일 | 추가 |
| --- | --- |
| `js/data.js` | `DS.MU_TRAITS`(14가족 × 11축) · `DS.MU_SCRIPT`(포메이션별 추천 지시) · `DS.matchupOf(my, opp)` · `DS.matchupLabel` · `DS.tacticFit(key, touch)` · `DS.matchupTips` · `DS.weakPointOf` |
| `js/match.js` | `V74` 상수 · `muBoot()` · `muAxis(side, ax)` · `muBlockK(side)` · `muNote()` · `M.matchupInfo()` · `M.qaMuOverride()`(하네스) |
| `js/game.js` | `muHeroHTML()`(로비 배지+팁) · `muDexSheet()`(상성 도감) · `muScoutHTML()`(스카우팅 블록) · `data-act="mudex"` |
| `css/style.css` | `.lb-mu` · `.mu-block` · `.mu-sheet` · `.mu-dex-*` (다크 로비 / 크림 시트 두 톤) |

**상성 6규칙** (`DS.matchupOf`, 점수 -2~+2, 같은 가족은 0)

| 규칙 | 조건 | 점수 | 축 |
| --- | --- | --- | --- |
| ① 측면 과부하 | 내 wing ≥ 1.4 & 상대 flankDef ≤ 0.5 / ≤ 0.85 | +1.2 / +1.0 | `wing` |
| | 내 wing ≥ 1.4 & 상대 flankDef ≥ 1.7 | -0.4 | `wingLocked` |
| ② 3백 뒷공간 | 상대 backN = 3 & 내 wideFwd ≥ 2 | +1.0 | `space` |
| | 상대 lineH ≥ 1.0 & 내 attFwd ≥ 2 & wideFwd ≥ 1 | +0.5 | `space` |
| ③ 두 줄 블록 | 내 twoLine ≥ 1.2 & 상대 build ≥ 1.1 | +0.7 | `block` |
| ④ 5백 역습 | 내 sit ≥ 1.2 & 상대 lineH ≥ 1.0 & attFwd ≥ 3 / ≥ 2 | +1.6 / +1.2 | `counter` |
| | 내 sit ≥ 1.2 & 상대 siege ≥ 1.2 (지공에 갇힘) | -1.8 | `siege` |
| ⑤ 중앙 점유 | 내 center ≥ 1.6 & 상대 centerDef ≤ 1.0 | +0.8 | `center` |
| | 내 center ≥ 1.6 & 상대 centerDef ≥ 1.8 | -0.4 | `centerBlocked` |
| ⑥ 측면 봉쇄 | 상대 wing ≥ 1.5 & 내 flankDef ≥ 1.7 | +0.5 | `flankWall` |

**전술 궁합(`DS.tacticFit`)** — 가중 `mentality 0.8 · line 1.4 · press 1.2 · focus 0.6` (합 4.0).
`fitK = max(0, (fit - 0.25) / 0.75)` → **25% 미만이면 상성 보너스 0**, 100%면 온전.
`edge = score × 5.4(K) × fitK` (+ 완성 보너스 0.5, 상한 +13 / 하한 -7).
**AI 는 상성을 '보고' 포메이션을 고른 게 아니므로 보정을 45%만 받는다**(`V74.aiK`, 축은 55%).

**경기 엔진에 꽂은 곳** (`gapOf` 가상 OVR 하나로 v39 밸런스 곡선을 그대로 재사용)

| 위치 | 효과 |
| --- | --- |
| `gapOf(side)` | `powerGap + muEdge(home) − muEdge(away)` → 패스 오차·태클·슈팅 빈도·xG·압박이 일괄로 따라온다 |
| `passBall` | 측면 존에서 크로스 시도 `0.30 × wing`, 뒷공간 스루 가중 `+12 × space`, 중앙 전진 패스 `+9 × center`, 역습 창 라인 뒤 스루 `+18 × counter` |
| `kickPass` | 크로스/컷백 오차 `×(1−0.14×wing)`, 스루 오차 `×(1−0.12×space)`, 역습 창 `×(1−0.15×counter)`, 상대 두 줄 블록 앞 빌드업 `×(1+0.10×blockErr)` |
| `decide` | 역습 창 슈팅 시도 `+0.20 × counter`, 로우 블록 상대 슛 시도 `×(1−0.10×muBlockK)` |
| `shoot` | 역습 xG `×(1+0.95×counter)`, 중앙 슛 xG `+0.08×center`, 로우 블록 상대 박스 xG `×(1−0.20×muBlockK)` |
| `pressConfig` | 두 줄 블록 `+5 × block` |
| `resolveAirCross` | 공격 헤더 경합 `×(1+0.18×wing)`, 5백 측면 봉쇄 `×(1−0.22×flankWall)` |
| 전환(턴오버) | `counterT += 3.6 × counter` · 최전방 `fastBreakRun` 동시 출발 |
| 표시 | `muNote()` — 축별 **9분에 한 번**, `matchupHit` 칩 + 해설 한 줄 (우리 팀만) |

### ③ 검증 (`scripts/v74_check.py`)

```
python3 scripts/v74_check.py ver mu ball ui regress tactics   # 빠른 회귀 (약 4분)
ONLY=main N_MAIN=60 python3 scripts/v74_check.py balance      # ① 카운터 (약 4분)
ONLY=rest python3 scripts/v74_check.py balance                # ②③④ (약 4분)
python3 scripts/v74_check.py live                             # 배포 후 md5·타이틀
```
*(한 번에 `all` 로 돌리면 8분을 넘어 셸 제한에 걸린다 — 위처럼 나눠 돌린다.)*

| 시나리오 (약팀 62 홈 vs 강팀 67) | 경기 | 승-무-패 | 승률 | 득-실 | xG |
| --- | --- | --- | --- | --- | --- |
| **카운터** 5-3-2 · 라인 내리기 · 낮은 압박 · 균형 vs 4-3-3 | 60 | 34-12-14 | **56.7%** | 1.35-0.67 | 1.14-0.58 |
| 같은 5-3-2 · **하이 라인 · 전방 압박** vs 4-3-3 | 20 | 5-6-9 | 25.0% | 0.75-0.95 | 0.47-1.11 |
| 4-4-2 다이아(측면 얇음) vs 4-3-3 | 28 | 5-14-9 | 17.9% | 0.71-0.68 | 0.65-0.69 |
| 동급 62v62 4-4-2 | 16 | 6-6-4 | 37.5% | 0.94-0.69 | 1.01-0.65 (1.62골 · 0:0 12.5%) |

**같은 포메이션, 다른 지시** (4-3-3 62v64, 6경기씩)

| 지시 | 라인 높이 | 점유 | 슛 | 크로스 | 스루 | 왼쪽 패스 | 오른쪽 패스 |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 라인 올리기 + 전방 압박 + 공격 | 74.0 | 48.5% | 3.2 | 2.9 | 5.7 | — | — |
| 라인 내리기 + 낮은 압박 + 수비 | 103.0 | 60.4% | 4.0 | 2.5 | 5.0 | — | — |
| 공격 루트 좌측 | 79.0 | 51.2% | 2.8 | 4.2 | 5.7 | **58.5%** | 14.7% |
| 공격 루트 우측 | 79.0 | 43.4% | 4.2 | 4.2 | 5.0 | 12.2% | **66.7%** |

- 경기 중 상성 한 줄 안내 **45회** 발동(8경기×4지시).
- v72/v73 회귀: 공 화면 지름 **8.3px**(반지름 1.60) · 드리블 오프셋 중앙값 **3.71** · 전술 화살표 불투명도 **0.46**·두께 **1.25px**·시작점 발끝 **2.2**.
- 회귀: 90분 완주 · 기본 줌 2.60/찬스 2.80 · 토큰 0.30 · 844×390/360·915×412 가로 넘침 0 · 콘솔/pageerror 0.
- 스크린샷: `preview/v74/v74_home_mu.png`(로비 배지) · `v74_dex.png`(상성 도감) · `v74_scout_mu.png`(스카우팅 블록) · `v74_ball_play.png`·`v74_ball_closeup.png`(작아진 공·시야) · `v74_match_play.png` · `v74_home_844x360.png` · `v74_home_915x412.png`.

### ④ 다음에 손볼 곳
- **상성 점수는 룰 6개로 계산**한다 — 가족을 추가하면 `MU_TRAITS` 한 줄만 넣으면 196쌍이 자동 갱신된다.
  규칙을 손볼 때는 `scripts/v74_check.py mu` 의 브리프 6쌍(3-5-2>4-1-3-2 · 4-3-3>3-5-2 · 4-4-2>4-3-3 · 5-3-2>4-3-3 · 5-3-2<4-2-3-1 · 3-5-2>4-4-2)이 회귀선이다.
- `V74.K`(5.4)·`fitFloor`(0.25)·`aiK`(0.45)·축 계수(`wingCross`·`counterXg` 등)는 **밸런스 손잡이**다.
  카운터가 세지면 5-3-2 역습이 60%를 넘고, 약하면 40%로 떨어진다. 시뮬 표본이 작으면(20경기) ±15%p 흔들린다 — **60경기 이상**으로 본다.
- 로비 배지 한 줄은 히어로 높이를 20px 쓴다. `lb-mini` 하단이 844×390 에서 371px 이므로 **여유 19px** — 더 넣으려면 `lb-scout` 마진을 줄여야 한다.
- 상성 도감은 `S.formation` 기준이다. 포메이션을 바꾸면 자동으로 다시 계산된다(별도 저장 없음).

## 2-44. v75 — 수비수는 골키퍼 앞에서 막는다 (`?v=75&b=78`, 2026-12-03)

### ① 왜 — 유저 지시
> **"공이 박스로 들어오면 골키퍼가 골라인을 떠나 앞으로 나오는데, 수비수들이 골키퍼 등 뒤(골라인 쪽)로
> 내려가서 수비하는 그림"**

v71에서 **GK 각도 줄이기**와 **골문 앞 각도 차단**을 같이 넣었는데, 두 값이 서로의 거리를 모른 채
따로 튜닝돼 있었다. 공이 박스에 가까워질수록 GK는 골라인에서 **최대 12.4유닛**(스위퍼 롤 13.4)까지
나오는데, CB의 박스 수비 목표는 골라인 **4.8유닛**(그 외 DF 7.4) — **골키퍼보다 7유닛 뒤**였다.
그래서 "골키퍼가 나와 각도를 좁히면 수비수는 골키퍼 뒤에서 수비"하는, 실제 축구에 없는 그림이 나왔다.

실측(v74, 박스에 상대 공격수를 고정하고 300프레임):

| | GK 깊이 | CB 목표 깊이 | 실제 CB 깊이 |
| --- | --- | --- | --- |
| v74 (수정 전) | 6.8~8.9 | **5.8~6.6** (GK 뒤) | **3.7~6.3** (GK보다 3.1 뒤) |
| v75 (수정 후) | 4.0~6.7 | **11.6~12.5** | 9.8~13.4 (항상 GK 앞) |

### ② 무엇을 넣었나 (`js/match.js`)

| 상수/함수 | 값 | 뜻 |
| --- | --- | --- |
| `V75.cbOn` / `cbLat` | **9.8** / 0.30 | CB 박스 수비 라인 — 골라인에서 9.8~11.0유닛 (v71: 4.8 + 0.22) |
| `V75.dfOn` / `dfLat` | **11.5** / 0.14 | 풀백·윙백 등 그 외 DF 11.5~12.5 (v71: 7.4) |
| `V75.gkBase` / `gkNear` / `gkShot` | **4.6 / 3.6 / 3.8** | GK 기본 전진 · 공 근접 추가(최대 **8.2**) · 슛 순간 (v71: 6 / 6.4 / 4.2) |
| `V75.dfGap` | **2.0** | 인플레이에서 수비수 목표는 GK보다 최소 2.0유닛 앞 |
| `V75.sealGap` / `sealMin` / `gkNormMax` | **1.2 / 3.0 / 22** | 물리 보정 폭 · 보정 최소 GK 깊이 · '정상 위치' 상한(코너 GK 가담 제외) |
| `defendTarget()` 박스 블록 | `dOn = V75.on ? (CB ? cbOn : dfOn) … : (CB ? 4.8 : 7.4)` | `V75.on=0` 이면 v71 값으로 되돌아간다(A/B 대조용) |
| `gkTarget()` | `depth = V75.on ? gkBase : 6` … `+= nearK * (V75.on ? gkNear : 6.4)` | GK 전진 폭 |
| `updateTargets()` 끝 | `if (V75.on && play.phase === 'play')` … | **인플레이 안전장치** — GK 정상 위치(`!gkRush`, 깊이 ≤ 22) + 공이 GK 앞이면 DF의 `p.ty` 를 `max(gk.y, gk.ty) + 2.0` 으로 |
| `v75SealLines()` | `step()` 의 `separate()` 직후 | **물리 보정** — 충돌 분리가 밀어낸 뒤에도 수비수가 GK보다 1.2유닛 앞 (GK가 골라인 3유닛 안이면 생략) |
| `v75Collect()` · `M.v75()` · `M.qaV75()` · `M.qaV75Fix()` · `M.qaHoldBall()` | QA | 프레임 계측 · 스냅샷 · A/B 스위치 · 박스 장면 고정 |

**정상 위치 판정**: `gkRush`(1:1 스위퍼 돌출)와 GK 깊이 22유닛 초과(코너·종료 직전 골키퍼 공격 가담)는
'정상 위치'가 아니므로 안전장치·계측 모두에서 뺀다. 골키퍼가 올라가 있을 때 수비수를 끌어올리면
오히려 대형이 깨진다.

### ③ 검증 (`scripts/v75_check.py`)

```
python3 scripts/v75_check.py def                      # 박스 A/B · 12경기 누적 · 스크린샷 (약 3분)
python3 scripts/v75_check.py ver mu                   # 상성 회귀 (21/21)
python3 scripts/v75_check.py ball ui regress          # v72 시야 · 로비 · 90분 (23/23)
ONLY=main N_MAIN=48 python3 scripts/v75_check.py balance
ONLY=rest N_BAD=16 N_FIT=10 N_BASE=24 python3 scripts/v75_check.py balance
python3 scripts/v75_check.py live                     # 배포 후 md5·타이틀
```

| 검사 | 결과 |
| --- | --- |
| 박스 A/B — 수정 **OFF**: 수비수 **목표**가 GK 뒤 | **11.4%** (5-3-2 25.4%) → 버그 재현 확인 |
| 박스 A/B — 수정 **ON**: 목표가 GK 뒤 | **0 / 5,850 프레임**, 목표 최소 간격 **+2.0** |
| 12경기 풀타임 누적(890,943 수비수-프레임) — 수비수가 GK 뒤 | **0.010%** (v74 실측 0.19%) |
| └ GK가 5유닛+ 나온 장면에서 뒤 | **0.000%** (0 / 873,711) — 화면에 보이던 그 장면 |
| └ GK보다 2유닛 이상 뒤 · GK 8유닛+ 장면에서 뒤 · 연속 최장 | **0 · 0 · 0프레임** |
| 카운터 5-3-2(62) vs 4-3-3(67), 라인 내리기·낮은 압박 | 48경기 **25승 13무 10패 = 52.1%** · 1.10-0.71 (xG 1.20-0.63) — v74 56.7% |
| 62v62 동급 4-4-2 | 24경기 **1.79골 · 0:0 8.3%** (v74 1.62~2.08골 · 0:0 12.5%) |
| 안 맞는 지시(5-3-2 하이 라인·전방 압박) · 4-4-2 다이아 | **10.0%** · **25.0%** (v74 25.0% · 17.9% — 모두 기준 이내) |
| 회귀 | ver·mu **21/21** · ball·ui·regress **23/23** · 콘솔/페이지 오류 0 |

스크린샷 — `preview/v75/v75-def-in-front-of-gk.png`(방송뷰: GK 뒤에 골대, 그 앞에 수비 라인) ·
`v75-def-in-front-of-gk-full.png`(전체뷰) · `v75-def-compare-v74-full.png`(수정 OFF, CB가 GK 뒤로 내려간 비교 컷).

### ④ 다음에 손댈 거리
- 골키퍼가 목표 깊이(9~10)까지 실제로 나오지 않고 **4~7에 머무는** 경우가 많다(존·충돌·GK 보호 반경이
  겹쳐 밀린다). 각도를 더 줄이려면 `movePlayer` 의 GK 이동 제약을 따로 봐야 한다.
- 박스 안에서 CB 2명이 동시에 공을 쫓는(`chase`) 장면은 그대로다 — 1명 압박·1명 커버로 나누는 것은
  v71 설계 범위 밖.

## 2-46. v77 — 타이틀 화면 검은망고 공식 추천 배지 (`?v=77&b=80`, 2026-12-03)

### ① 왜 — 유저 지시
> *"《삼국지-꼬마영웅 난타전》처럼 첫 화면(타이틀/표지 화면)에 검은망고 공식 추천 배지를 붙여 배포·검증해 줘"*
> *"배지 이미지가 흰 박스 없이 게임 타이틀 화면 배경과 자연스럽게 어울리도록 크기와 반투명/여백을 모바일 가로
> 844×390 기준으로 깔끔하게. 버튼이나 시작 CTA를 가리지 않고 한 화면에 안정적으로 들어가야 함"*

v76 코믹 타이틀(`assets/lobby/title-splash.webp` 1600×739)은 중앙에 로고·금색 리본, 좌우에 코치·감독·기자가
꽉 찬 그림이다. 배지를 얹을 자리는 **오른쪽 위 어두운 하늘** 하나뿐이었다 — 관중석 조명이 x≈1510 부터 시작하고,
로고는 x 430~1080, 기자 머리는 y 150 아래에 있다.

### ② 구조 — 그림 좌표로 앉히고, 흰 박스는 블렌드로 걷어낸다
| | 값 / 방식 |
| --- | --- |
| DOM | `#title-splash` 안, `#title-start` 다음에 `<a id="title-badge" class="ts-badge">` + `<img src="https://www.mangomarket.ai.kr/assets/badge.svg?v=46">` (200×52 · alt `검은망고에서 만나보세요`) |
| 위치 | `js/game.js` `TITLE_BADGE = { x1: 1470/1600, y0: 40/739, h: 65/739, aspect: 200/52 }` → `titleLayout()` 이 cover 확대·크롭(`ox/oy/s`)으로 px 환산. 그림이 크게 크롭되는 세로 화면에서는 **8px 안으로 조여** 화면 밖으로 나가지 않는다 |
| 흰 박스 제거 | `filter: invert(1) contrast(1.02) brightness(0.98)` + `mix-blend-mode: screen` + `opacity: .92` — badge.svg 의 흰 사각형(#FFFFFF)은 반전되면 검정이 되고 screen 블렌드에서 사라진다. 글자는 밝게, 검은 망고 아이콘은 크림색, 파란 리프·화살표는 금빛으로 남는다 |
| 반투명 판 | `::before` 라디얼 그라디언트 `rgba(3,18,15,.40 → .16 → 0)` — 조명·꽃가루가 지나가도 글자가 읽히게 |
| 크기 | 배지 높이 = 그려진 그림 세로 × 8.8% → 844×390 **34px** · 844×360 34 · 915×412 37 · 1920×1080 95. 폭은 200:52 비율 |
| 링크 | `https://www.mangomarket.ai.kr/service/kkoma-eleven-fc?ref=kkoma-eleven-fc&ref_user=I02drrrBBrVokWhbx51zhRRoUei2` · `target="_blank"` · `rel="noopener"` · `aria-label="검은망고에서 만나보세요 — 꼬마일레븐 FC (새 창)"` |
| 클릭 | 기존 `#title-splash` 의 '화면 아무 곳 = 시작' 핸들러에 먹히지 않게 `stopPropagation()` — 배지는 링크로만 동작하고 **게임은 시작되지 않는다** |

### ③ 검증 — `scripts/v77_check.py` (로컬 **57/57 badge + ver 8/8 + regress 9/9**)
| 항목 | 실측 |
| --- | --- |
| 3해상도 표시 | 844×390 x 660~776 · y 21(132×34) / 844×360 x 660~776 · y 8(132×34) / 915×412 x 698~841 · y 18(143×37) |
| 이미지 로드 | `naturalWidth 200` · `naturalHeight 52` · `complete true` · HTTP 200 |
| 링크 | href·target·rel·alt·aria 전부 일치 · 클릭 → 새 창 URL `kkoma-eleven-fc?ref=…&ref_user=I02drrrBBrVokWhbx51zhRRoUei2` |
| 클릭 뒤 상태 | `__DS_TITLE_STATE` **shown**(게임 시작 안 됨) · 화면 빈 곳 탭은 hidden(기존 동작) |
| 흰 박스 | 배지 영역 흰 픽셀 **0.000** · 밝은 글자 픽셀 0.063 · 평균 밝기 22.6(어두운 판) |
| 리본 비겹침 | `#title-start` 와 교집합 **0×0** |
| 넘침 | `scrollWidth-clientWidth` 0 · `scrollHeight-clientHeight` 0 (3해상도) |
| 회귀 | 타이틀 먼저 · 시작 → 로비 + 로비 BGM · 금화 987,654/시즌 7 보존 · `?notitle=1`/`__DS_SKIP_TITLE()` · 콘솔/페이지/HTTP 오류 0 |

### ④ 손보는 법
- **자리** → `js/game.js` `TITLE_BADGE.x1 / y0`(그림 비율 좌표). 오른쪽 위 조명(x≈1510)보다 왼쪽에 두는 것이 핵심.
- **크기** → `TITLE_BADGE.h`(그림 세로 대비, 65/739 = 844×390 에서 34px).
- **밝기/투명도** → `css/style.css` `#title-splash .ts-badge img` 의 `opacity` 와 `::before` 그라디언트 알파.
- **흰 박스가 다시 보이면** → `mix-blend-mode: screen` 이 지워졌는지 확인(부모에 `isolation`/`opacity` 를 넣으면 블렌드가 끊긴다).

## 2-45. v76 — 코믹 타이틀 접속 화면 (`?v=76&b=79`, 2026-12-03)

### ① 왜 — 유저 지시
> 호진님이 16:9 코믹 타이틀 시안을 보고 **"좋다"** (2026-12-03 18:04) → *"방금 시안 그대로 WebP 최적화해서
> v76 타이틀 접속화면에 넣고, `게임 시작` 누르면 바로 로비로 들어가게"*

시안(`downloads/title_chaos_manager.png`, 1672×941)은 왼쪽에 전술판을 든 코치가 멘붕(`전술....?!`), 오른쪽에
허세 감독(`우승? 당연하지.`)과 커피를 쏟는 기자(`어라...?!`), 가운데 우리 팀 에이스, 그리고 **하단 중앙에 금색
`게임 시작` 리본**이 이미 그려진 그림이다. 그래서 **새 버튼을 덧대지 않고 그림 속 리본을 그대로 누르게** 했다.

### ② 에셋 — 16:9 를 2.16:1 로 다듬은 이유

| | 값 |
| --- | --- |
| 원본 | `downloads/title_chaos_manager.png` 1672×941 (1.777:1) |
| 최종 | `assets/lobby/title-splash.webp` **1600×739 (2.164:1)** · **217KB** (q88, method 6) |

844×390 은 **2.164:1** 이라 원본 16:9를 `object-fit: cover` 로 채우면 세로가 **475px**로 늘어나 위아래 **85px**씩
잘린다. 그대로 두면 **금색 리본 아래 1/3이 화면 밖으로 나가고**, 844×360 에서는 `게임 시작` **글자까지 잘린다**
(실측: 리본 786~912px 중 858px 아래가 사라짐). 그래서:

1. 원본에서 **하단 169px**(책상 아래·휘슬·공 일부)을 덜어내 **1672×772 = 2.164:1** 로 맞춘다 — 로고·크라운·
   `이제 당신이 감독입니다!` 배너·네 캐릭터는 그대로 남는다.
2. 리본(586~1088 × 787~908)만 **실루엣 마스크**(다각형 + 25px 팽창 + 9px 블러)로 잘라 **22px 위로** 올려 다시 앉힌다.
   → 리본 아래 여백 **38px** 확보. 844×390 은 크롭 **0**, 844×360 은 30px(15/15), 915×412 는 11px만 잘려도 리본은 온전하다.
3. 하단 10%에 아주 옅은 어두운 그라데이션(α 0~52)으로 잘린 가장자리를 눕힌다.

### ③ 무엇을 넣었나

| 파일 | 내용 |
| --- | --- |
| `index.html` | `<div id="title-splash">` + `<img class="ts-art">` + `<button id="title-start" aria-label="게임 시작">` (body 바로 아래 · `#app` 밖) · 타이틀 이미지 `preload` |
| `css/style.css` | `#title-splash` fixed inset 0 · z **250** (회전 안내 300 아래) · `opacity .5s` 페이드 · `.ts-art` `object-fit:cover` `object-position:center` · `.ts-start` 투명 버튼 + `tsBreath` 2.8s 골드 글로우 + `:active` 스케일 · `prefers-reduced-motion` 대응 |
| `js/game.js` | `TITLE_PLATE`(리본 비율) · `titleLayout()` · `titleHide()` / `titleShow()` / `titleInit()` · `DS.game.v76Title` · `window.__DS_SKIP_TITLE` / `__DS_TITLE_STATE` / `__DS_TITLE_RECT` |
| `sw.js` | 캐시 `dot-soccer-v76-20261203` · `addAll` 에 `./assets/lobby/title-splash.webp?v=76&b=79` |
| `manifest.webmanifest` | `start_url` · 아이콘 쿼리 **v=76&b=79** · 설명 v76 |
| `scripts/v76_check.py` | v75 검수 + **title 모드**(3해상도·정렬 픽셀 검사·세이브 유지·BGM·스킵 경로) |
| `scripts/v76_push.py` | Git Data API 푸시(blob→tree→commit→ref) |

**투명 버튼 좌표**: `titleLayout()` 이 `object-fit: cover` 의 실제 그림 좌표계를 계산한다 —
`s = max(cw/W, ch/H)` · `ox = (cw − W·s)/2` · `oy = (ch − H·s)/2` 뒤 `TITLE_PLATE`(리본 비율)를 곱해
`left/top/width/height` 를 픽셀로 지정. 해상도·크롭이 달라도 리본 위에 정확히 얹힌다(3해상도 실측 오차 **0.0px**).

```
TITLE_PLATE = { x0: 586/1672, y0: 589/772, x1: 1088/1672, y1: 710/772 }   /* title-splash.webp 안 리본 */
TITLE_PAD   = { x: 0.0055, y: 0.0095 }                                    /* 손가락 여유 */
```

### ④ 시작 흐름
- 리본(투명 버튼) 또는 **화면 아무 곳** 클릭 → `titleHide(false)`.
- `DS.Bgm.play('lobby')` 를 그 제스처 안에서 호출(bgm.js 가 첫 제스처에 AudioContext unlock) → 로비 BGM 이 바로 흐른다.
- `#title-splash` 에 `ts-out`(opacity 0 · pointer-events none) → 560ms 뒤 `ts-gone`(display none).
- 뒤에서는 `boot()` 이 이미 v68 로비를 그려 두었으므로 **새 게임이 아니라 그 화면이 그대로 드러난다**. 세이브 무변경.

### ⑤ 검증 (`scripts/v76_check.py`)

```
python3 scripts/v76_check.py title        # 3해상도 타이틀 · 리본 정렬 · 세이브 유지 · 스킵 (43/43)
python3 scripts/v76_check.py ver ui        # 7/7 · 9/9
python3 scripts/v76_check.py ball def      # 7/7 · 13/13
python3 scripts/v76_check.py regress       # 90분 완주 · 3해상도 레이아웃 8/8
python3 scripts/v76_check.py live          # 배포 후 라이브 타이틀 · md5
```

| 검사 | 결과 |
| --- | --- |
| 844×390 · 844×360 · 915×412 첫 화면 타이틀 | **표시 · opacity 1 · 넘침 0** |
| `object-fit: cover` 가 화면을 채우는가 | 그려진 그림 844×389.8 / 915×422.6 ≥ 뷰포트 |
| 리본 ↔ 투명 버튼 정렬(스크린샷 픽셀) | 중심 오차 **0.0px** · 폭 258 vs 262.8 · 세로 삐져나옴 **0** |
| 터치 타깃 높이 | **68.5px**(3해상도 68~74) |
| 세이브 있는 상태로 재접속 | 타이틀 먼저 → 클릭 후 금화 **987,654** · 시즌 **7** 그대로 |
| 게임 시작 → 로비 · BGM | `#screen-home.on .lb-hero` · `Bgm.state() theme lobby · playing true · notes 8` |
| `?notitle=1` · `__DS_SKIP_TITLE()` · 화면 아무 곳 탭 | 모두 즉시 로비(display none) |
| 회귀 | ver 7/7 · ui 9/9 · ball 7/7 · def 13/13 · regress 8/8 · **콘솔/페이지 오류 0** |

### ⑥ 다음에 손댈 거리
- 타이틀은 **매 접속마다** 뜬다(호진님 지시). "하루 한 번만" 같은 빈도 제어는 넣지 않았다 — 원하면 `localStorage` 날짜 키로 붙인다.
- 리본 좌표(`TITLE_PLATE`)는 **그림을 바꾸면 반드시 다시 재야 한다**. 새 타이틀 아트를 넣을 때는 ① 리본 bbox 실측
  ② `title-splash.webp` 비율(2.16:1) 유지 ③ `v76_check.py title` 로 픽셀 정렬 확인 순서.
- 대사 말풍선(`전술....?!` · `우승? 당연하지.` · `어라...?!`)은 그림에 구워져 있다 — 번역/문구 교체는 아트 재생성.

## 2-47. v78 — 프로 서사 3대 시스템 (`?v=78&b=81`, 2026-12-04)

### ① 왜 — 유저 지시
> 호진님이 고교야구 게임과 비교하며 *"우리 꼬마일레븐도 프로 구단에 맞는 서사가 필요하다"* 고 요청 →
> 어제 합의: **① 선수 기복(폼) 드라마 ② 유소년 계약/방출 & 국대·빅클럽 오퍼 일러스트 ③ 명예의 전당 올스타 11.**
> 제약도 함께 확정 — *"부상은 우리가 선수가 워낙에 없다보니 그건 힘들거 같고"*(부상 결장 없음) ·
> 100% 라이선스 클린(실존 구단·선수명 금지) · 100% 한국어 UI · 세이브 호환 유지.

### ② 선수 기복(폼) — `js/data.js` `DS.FORM_STATES` · `js/game.js` `formAfterMatch()` · `js/match.js` `p.formK`
| | 값 / 방식 |
| --- | --- |
| 상태 6종 | **부활 각성 ⚡**(rev>0) · **절정 🔥**(v≥78) · **상승 ↗**(v≥66) · **안정 •**(v≥46) · **슬럼프 ↘**(v≥26) · **깊은 슬럼프 🧊**(v<26) — `DS.formStateKey(f)` 한 곳 |
| 계수 | `DS.formK(p)` = 1 + 상태 d(부활 +.076 · 절정 +.055 · 상승 +.028 · 안정 0 · 슬럼프 −.042 · 깊은 −.070), 0.92~1.09 클램프. **폼 데이터가 없으면 1.0**(상대 AI·옛 세이브 = 기존 밸런스) |
| 데이터 | `p.form = { v, st, hist[5], rev, sg, sb, last, season, note }` — `DS.ensureForm(p)` 가 옛 세이브·새 선수(능력치·나이로 45~72 시작)를 보정, `ensureFormsAll()` 이 로드·`ensureSeasonExtras()` 마다 1군+아카데미 전원 |
| 경기 후 | `formAfterMatch(res, kind)`: `Δ = (평점−6.0)×10 + 팀(승+3/무0/패−3) + 득점×3`, 3연속 7.2↑ +4 / 5.6↓ −4, `v = clamp(v+Δ)`. **슬럼프(≤46)에서 55+ & 평점 7.2↑ → `rev=2`(부활 각성 2경기)**. 출전 못 한 1군은 55 쪽으로 2씩 이동(절정→하락 시 '감각이 식는 중' 한 줄). 결과는 `S.v78.drama`(최근 12경기)와 `report.formDrama`(최대 8명)에 남는다 |
| 폼이 경기력에 | `js/match.js` `mkPlayer` → `out.formK`(home 전용). ⑴ 패스 오차 `err /= p.formK` ⑵ 슛 `acc += (k−1)×0.30` · `xg *= k` ⑶ 태클 `defSkill *= k`. 계측 `M.v78()` — 실측 절정 경기 pass 80회 평균 **1.055** · 슬럼프 79회 **0.930** |
| 체감 | 팀 전체 xG 기준 절정 vs 슬럼프 18경기 A/B ×1.19(0.63 vs 0.53) — 판을 뒤집지 않는 범위. 62v62 24경기 **1.4골 안팎 · 0:0 25%**(v77 같은 하네스 1.25골/25%) |
| UI | 상세창 **선수 기복** 밴드(상태·문구·게이지·최근 5경기 막대) · 1군 로스터 `.fm-chip` · 클럽>팀 **폼 드라마** 카드(2칸 폭, 뜨거운 3/식은 3) · 결과서 **폼 드라마** 블록 · 라커룸 이벤트 2종(`slump` 감독 격려 +16 · 특훈 +9 · 방치 −4 / `revival` 팬+260·폼+6) — 슬럼프·부활 선수가 있으면 그 사연이 먼저 찾아온다(55%·45%) |

### ③ 유소년 계약/방출 · 국대 · 빅클럽 오퍼 — `assets/story/` 4종 · `storyModal()` · `storyResolve()`
| | 값 / 방식 |
| --- | --- |
| 에셋 | `story-callup`(1군 계약 악수) · `story-release`(라커룸 뒷모습) · `story-national`(터널 소집 통지서) · `story-offer`(계약서 서명) — **900×600 WebP q82 34~82KB**, 원본은 `/workspace/assets/story/raw-*.png`(1672×941) |
| 모달 | 2단(일러스트 46% + 설명·정보 카드) · 아래 수락/거절 버튼 — 844×390 에서 시트 높이 366px 안, 넘침 0. 좁은 화면(≤700px)은 세로 배치 |
| 진입 | 유소년 `1군 승격`·`이적시장 매각` 버튼 → 일러스트 모달 → 사인/승인해야 실제 실행(`doYouthPromote`·`doYouthSell`) · **4라운드마다 확률 62%** 로 '구단 앞으로 온 편지'(국대 → 빅클럽 번갈아)가 홈 구단 정보 시트에 카드로 뜬다 |
| 국대(청룡 대표팀) | 수락 = **명성 +26 · 팬 +320 · 선수 EXP 1,200 · 폼 +14(부활 1경기)** · 사양 = 폼 −6 · 사기 −2. 부상·결장 없음(호진님 확정) |
| 빅클럽(가상 6곳) | 아틀라스 유나이티드 · 노르딕 블루윙스 · 베를렌제 SC · 몬테루나 FC · 사하라 스타즈 · 오리엔트 시티 — **전부 창작**. 수락 = 이적료(시장가×2.2) · 명성 +20 · 팬 +420 · **명예의 전당 헌액(kind 'bigmove')** · 선수단 12명 이하면 차단 / 잔류 = 폼 +8 · 팬 +90 · 사기 +2 |
| 기록 | `S.v78.story = { pending, log[10], count, lastRound }` — 같은 라운드에 두 번 오지 않는다 |

### ④ 명예의 전당 올스타 11 — `hofAsPlan()` · `hofAsTeam()` · `v78HofFinish()`
| | 값 / 방식 |
| --- | --- |
| 구성 | `S.hof` 헌액자를 OVR 순으로 4-3-3 슬롯에 `DS.slotFit()` 으로 배치(같은 자리 3 → 같은 그룹 2 → 다른 그룹 1), 빈 포지션은 `DS.HOF_LEGENDS` 14명(발터 크로네 · 테오 반 데르멜 · 디에고 살바 … **전부 창작**)로 보충. OVR 은 HOF 기록/레전드 값에 맞춰 능력치를 스케일 |
| 전력 | 11명 평균 OVR(실측 85~87) · 팀명 '명예의 전당 올스타 11' · 엠블럼 crown · 상대 감독 m50 |
| 진입 | 클럽>기록 **명예의 전당** 카드의 `⭐ 명예의 전당 올스타 11` → 전체 보기 모달(라인업 11행 + 우리 레전드 강조) → `올스타 11과 친선 경기` |
| 경기 | `startMatch('hof')` → `oppFor('hof')` 합성 팀 + `prepareOpp` 가 `hofAsPlan().squad` 사용. **리그 라운드·주급 없음**, 결과서 대회명 '명예의 전당 올스타전' |
| 보상 | 시즌 첫 도전 승리 = **자금 12,000 · 명성 +40 · 팬 +520 · 기념 배지 1**, 무/패 = 6,000/3,000 · 명성 16/6 · 팬 200/80. 같은 시즌 재도전은 자금 30% · 명성 0 · 팬 40% (배지 없음). `S.v78.hof = { plays, wins, badge, lastSeason, last }` |

### ⑤ 검증 — `scripts/v78_check.py`
| 모드 | 실측 |
| --- | --- |
| ver | `?v=78&b=81` 12곳 · v77 잔재 0 · sw 캐시 `dot-soccer-v78-20261204` · addAll 에 story 4종 · manifest v78 · 배지 유지 |
| form | 상태 6종·계수(1.055/1.028/1.0/0.958/0.93/부활) · 전원 폼 보정 18/18 · **실제 킥오프 90분에서 M.v78 pass 80회 평균 1.055 / 슬럼프 79회 0.930** · 결과서 폼 드라마 · 상세·로스터·클럽 카드 · 슬럼프 이벤트 22→38 |
| story | 가상 클럽 6 · 국대 수락(팬+320·명성+26·폼↑·표식) · 오퍼 잔류(팬+90·폼+8) · 오퍼 수락(이적료 입금·선수단 −1·HOF 헌액) · 유소년 콜업(승격) · 방출(제외·이적료) · 4R 트리거 1회 · 한자·영어 노출 0 |
| hof | HOF 0명 → 역대 11명(GK 1) · HOF 3명 → 우리 3+역대 8 · 라인업 11행·전력 85 · 킥오프 → **90분 완주** → 결과서 카드·통산 기록 · 첫 승리 배지·명성+40·팬+520 · 재도전 first=false(30%) |
| layout | 844×390·844×360·915×412 — 로비·서사 모달·올스타 모달·선수 상세 가로 넘침 0, 미니 버튼 화면 안, 오류 0 |
| balance | 62v62 24경기 1.4골·0:0 25% · 절정/슬럼프 18경기×2 xG ×1.19 |
| regress | `v77_check.py badge regress` **66/66** (배지 픽셀·타이틀→로비·세이브·스킵) |

### ⑥ 손보는 법 · 주의
- **폼 계수** → `js/data.js` `FORM_STATES[].d`. 상태 경계는 `DS.FORM_HOT/UP/SLUMP/DEEP`(78/66/46/26). 계수를 키우면 한 선수가 경기를 지배한다.
- **폼 변화량** → `formAfterMatch()` 의 `(평점−6.0)×10`·팀 ±3·연속 보너스 ±4. 부활 판정은 `wasSlump && v>=55 && rating>=7.2`.
- **폼은 반드시 `DS.formShift()`/`ensureForm()` 경유** — `p.form.v` 를 직접 만지면 `st` 캐시가 어긋나 UI와 계수가 갈라진다.
- **상대 AI 에는 폼을 주지 않는다**(`mkPlayer` 의 `side === 'home'` 조건) — 주면 유저 투자분이 상쇄된다.
- **일러스트 교체** → `assets/story/story-*.webp`(900×600 권장)만 갈아 끼우면 된다. 모달은 `object-fit: cover` 라 비율이 다르면 잘린다.
- **가상 이름은 `DS.STORY_CLUBS`·`DS.NAT_TEAM`·`DS.HOF_LEGENDS` 한 곳** — 실존 구단·선수명을 넣으면 라이선스 클린 원칙이 깨진다.
- **올스타 11 은 `S.hof` 를 읽기만** 한다(헌액자를 소모하지 않음). `hofAsCache` 키는 `시즌|헌액 수|id+ovr` — HOF 가 바뀌면 자동 재구성.
- **`hofAdd(p, reason, 'bigmove')`** 만 기록 조건(10경기·OVR 70)을 면제한다(빅클럽 이적은 구단 역사).
- **결과서 NaN** — `reportHTML` 의 CAREER 아래 `<span class="tiny muted">' + + (…)` 군더더기 `+` 가 원인이었다(v77 라이브에도 있던 표시 버그). 고쳤으니 되돌리지 말 것.

## 2-63. v94b — 제보 4건 + 첫 브리핑 9단계 (`?v=94&b=98`, 2026-12-05)

### ① 왜 — 호진님 제보(실제 폰 가로 캡처)
1. **테스트 기간 일반 테스터에게 전면 광고가 뜨면 안 된다** → `AD_ON=false` 한 줄 스위치.
2. **비서 브리핑 창(경기 후 보고)** 아래 `비서실`·`확인` 버튼과 안내 문구가 반쯤 잘림 — 항목 5줄(이적시장·은퇴 제안·보드 목표·컨디션·다음 상대)에서 발생.
3. **`공식전` 로비에서 흰 카드(나윤슬 비서 · 상대 스카우팅)** 가 위쪽 타일(`나의 팀·전술`, `유소년 아카데미`)을 덮음 — "이것도 가림".
4. **"컨디션 회복 메인에 띄어 달라했는데"** — 로비 첫 화면 원터치 회복.
5. **"초반에 튜토리얼도 더 자세히 많은걸 가르쳐 줄 수 있게"**.

### ② 무엇을 바꿨나
- **`js/iap.js`** — `var AD_ON = false`(주석에 출시 때 true 한 줄). `adDue()` 첫 줄 `if (!AD_ON) { return false; }` 가 유일한 차단점이라 광고 화면·5초 카운트·건너뛰기·`AndroidAds` 브리지는 손대지 않았다. **광고 카운터도 소모되지 않는다**(n·shown 0 유지).
- **`css/style.css` `#m-sec`** — `height: 100vh; height: 100dvh`(모바일 주소창 뒤로 내려가지 않게). `.sec-panel` = `display:flex; flex-direction:column; max-height:calc(100% - 16px); overflow:hidden`, 시안별 `max-height`(a 40 / b 34 / f 26, 낮은 가로는 32/30/21)로 아래 여백 10px 보장. 머리·꼬리(`.st-head`·`.st-title`·`.st-say`·`.sc-top`·`.sc-say`·`.st-foot`·`.sc-foot`)는 `flex:0 0 auto`, 가운데 목록(`.sc-list`·`.st-rows`·`.st-txt`·`.fdw-wrap`)만 `flex:1 1 auto; min-height:0; overflow-y:auto`. 낮은 가로에서 줄 간격만 소폭 축소.
- **`css/style.css` 로비** — **한 열(≤700px)·세로에서는 `#screen-home.has-brief .lobby` 도 `height:auto`**(예전엔 고정 `calc(100dvh - 92px)` 가 미디어쿼리의 auto 를 이겨, 타일 칸이 짜부라지며 118px 고정 행이 시트 위로 넘쳐 흰 카드가 타일을 덮었다). `.lb-tiles` `min-height`(244 / 세로 232), `.lobby { overflow:hidden }` 안전장치.
- **`js/game.js` `condBarHTML()`** — 킥오프 바로 아래 한 줄: `💚 컨디션 N` · `무료 회복 1/1`(또는 `무료 회복 사용함`) · `[회복 +N ▲]` → `restTeam()`(= 클럽 > 구단 휴식), 무료를 쓰면 `[드링크 +20 · 1,200원]`(conddrink), 100이면 `최상 · 가득 참`. `.warn`(55 미만) / `.gate`(40 미만) 색 구분. 동작·차감은 기존 핸들러(`condrest`/`conddrink`) 그대로.
- **`js/game.js` `secTutDef()`** — 5 → **9단계**: ① 적성·배치(적성 8~9·포지션 변경·교체 5명) ② 킥오프·배속(×1~×3)·지시(공격/균형/수비·라인·압박) ③ 포메이션 상성(OVR 5 뒤집기) ④ 컨디션·회복(로비 버튼·40 잠금) ⑤ 유소년 아카데미 ⑥ 이적시장 두 창·주급 ⑦ S매치(친선·챌린지 2배·유저 대전)·FA컵 ⑧ 첫 경기로. 1단계 요약 행도 4줄(스쿼드·컨디션·유소년/이적시장·S매치/FA컵)로 갱신.
- **다시 보기** — 비서실의 `첫 브리핑 다시 보기`(기존) + **상단 `? 가이드` 창에 `👩 비서 브리핑 다시 보기` 버튼 추가**(`data-act="sectreplay"`). 이미 끝낸 세이브는 `S.secretary.tut.done` 로 강제 팝업 없음.

### ③ 검증 (`scripts/v94b_check.py`)
- `ver` 26/26 · `ad` 15/15 · `sec` 20/20 · `lobby` 21/21 · `cond` 28/28 · `tut` 68/68 · `regress` 11/11 · `ui` 1/1 — **전부 PASS**(콘솔·페이지·HTTP 오류 0, 90분 완주 62초).
- 844×390 · 740×360 bounding box 실측: 비서 보고 5줄에서 하단 버튼 **패널 안 여백 11~12px**(8줄 주입 시 목록만 스크롤, 버튼 고정), 시안 A 13~15px, 시안 F 11~13px. 튜토리얼 9단계 모두 하단 버튼 여백 13px.
- 로비: 56개 뷰포트(폭 640~940 × 높이 300~432) 스캔에서 **타일↔시트 겹침 0건**. 640×390(제보 재현 폭)에서 타일 244px 유지·시트가 아래로 내려감.
- 히어로 내부 자식 겹침 0(v94 대비 `.lb-teams` 가 26px 줄어 cond 줄 자리를 냄), `heroOver` 0.
- 캡처: `preview/v94b/`(lobby·cond·sec·tut 각 844×390 / 740×360).

### ④ 손보는 법 · 주의
- **광고를 다시 켤 때** — `js/iap.js` 의 `var AD_ON = false` → `true` 한 줄. `?v=`·`sw.js` 캐시 이름(`dot-soccer-v94-20261205b`)을 같이 올릴 것.
- **비서 패널에 새 줄을 넣을 때** — 머리/꼬리 영역에 넣으면 `flex:0 0 auto` 를 함께 준다. 가운데 목록은 `.sc-list`/`.st-rows` 안에만. 패널 높이는 각 시안의 `top` + 10px 여백(`max-height: calc(100% - 34px)` 등)을 넘지 않게.
- **로비 높이** — 한 열(≤700px)·세로에서는 `height:auto` 가 규칙이다(고정 높이로 되돌리면 타일이 시트를 다시 덮는다). wide 로비는 `calc(100dvh - 57px)`, 배너 있으면 `-92px` 유지.
- **컨디션 줄** — 수치·문구는 `condBarHTML()` 한 곳. `restGainNow()`(메디컬룸 반영)·`restAvailable()`(라운드당 1회)·`DRINK_PRICE` 를 그대로 읽으므로 밸런스를 바꾸면 자동 반영된다.
- **튜토리얼 단계 수** — `secTutDef()` 배열 길이가 곧 `/9` 표기·점 개수. 단계를 더하면 1단계 요약(`secTutRowsHTML`)과 `st-txt` 스크롤을 확인할 것. 금지어(하프스페이스·수적 우위·빌드업·레이오프·템포·지휘)는 쓰지 않는다(초보자 문구 규칙).

---

## 2-64. v94c — 다크 에메랄드 테마 통일 · 100% 한국어 · 토스트 위치 · 로비 한 장 (`?v=94&b=99`, 2026-12-05)

호진님이 직접 플레이 QA로 짚어 주신 4건을 **"전체 진행"** 승인으로 한 번에 묶었다(v94b 위에 얹음).

### ① 왜 — 호진님 제보
1. **테마가 쪼개져 보인다** — 로비·상단바·경기장·S매치 상단·이적시장 상단은 어두운 에메랄드인데, **마이팀 우측 포메이션 패널 · 클럽 탭 전체(구단·유소년·유산/기록) · 이적시장 매물 카드 · S매치 하단(전적·베테랑·테마·연습)** 만 예전 흰색/베이지(`#faf7ef` 계열)라 화면이 이질적.
2. **경기 화면·로비에 영어 잔재** — 화면 중앙 `1ST HALF KICK-OFF`, 우측 `MOMENTUM`, `SPECIAL MATCH`·`TRANSFER`·`REST · CONDITION`·`FORM` 등.
3. **토스트가 하단 버튼을 가린다** — 튜토리얼 `건너뛰기`·`다음`, 로비 `킥오프`·`컨디션 회복` 위를 덮음.
4. **로비 하단 중복 동선** — 첫 화면 아래에 옛 흰색 `.lobby-more` 카드 목록이 길게 붙어 로비가 한 장으로 안 떨어짐.

### ② 무엇을 바꿨나
- **`css/style.css` (맨 아래 v94c 블록)** — 다크 스코프 `#screen-squad .sq-right, #screen-club, #screen-shop, #screen-smatch, .lobby-more` 에서 **CSS 변수를 다시 선언**(`--card:#12332b` · `--card2:#0f2b24` · `--ink:#e9f2ed` · `--ink2:#9ab8aa` · `--ink3:#93b3a4` · `--line:rgba(218,184,108,.18)`). `.card`·`.chip`·`.btn`·`.kpi`·`.mkt`·`.fchip`·`.kpis` 등 기존 컴포넌트가 그대로 어두운 팔레트를 따라가고, 하드코딩된 밝은 색만 개별 보정:
  카드 `linear-gradient(160deg, rgba(21,58,47,.97), rgba(10,33,27,.97))` + 금색 테두리, `.kpis` 격자 `rgba(255,255,255,.10)`, 포메이션 칩(선택 = 라임 그라데이션 / 비선택 = `rgba(255,255,255,.055)` + `#cfe3d6` / 변형 D·W·변칙 = 파랑·금·보라 틴트), `.fln` 전술 태그, 전술 지시 슬라이더(`.ctac-seg`), 1군 선수단 행(`.rs-row`·`.rs-nm`·`.rs-ov`), 유소년 카드(`.yth`), 100시즌 KPI(`.lg-kpi`), 스카우팅 리포트(`.scout-card`·`.mu-block`), 트로피/계약/연구소/스태프, 이적시장 매물(`.mkt`)·방출 목록(`.sl-row`), S매치 전적·베테랑(`.vc-card`)·테마(`.theme-card`)·연습(`.match-card.s4`), 로비 시트의 일정(`.sched-row`)·순위표(`.tbl`).
  색을 인라인으로 넣는 작은 칩(나이·기분·전술 태그)은 `filter: brightness(1.55)` 로 밝기만 올려 색 구분은 유지. **흰 배경(휘도 150↑, 넓이 1500px²↑) 카드 0** 확인.
- **`js/match.js`** — `1ST HALF KICK-OFF` → **전반 킥오프**, `2ND HALF KICK-OFF` → **후반 킥오프**, 기본 `KICK OFF` → 킥오프, 배너 `MISSION`→미션 · `RIVAL`→숙적전 · `🔄 SUBSTITUTION`+`OUT/IN`→선수 교체 아웃/인, 캔버스 `PAUSE`→일시정지 · `HALF TIME`→하프타임 · `TOUCHLINE`→터치라인 · `PRESS ×2`→압박 ×2 · `ISOLATED`→고립 · `OFFSIDE TRAP`→오프사이드 트랩.
- **`js/game.js`** — `MOMENTUM`→모멘텀, `SPECIAL MATCH`→특별 경기, `TRANSFER`→이적시장, `REST · CONDITION`→휴식 · 컨디션, `FORM · 최근 5경기`→최근 5경기, `THEME CHALLENGE`/`CHALLENGE TOWER`/`ASYNC PVP`/`PRACTICE`/`ENDLESS` → 테마별 4팀/10층/비동기 대전/전력대별/무한, 난이도 `EASY·NORMAL·HARD·EXPERT` → 쉬움·보통·어려움·최상, `CLUB CHRONICLE`→클럽 연혁, `HALL OF FAME`→명예의 전당, `REPUTATION · TIER`→명성 · 등급, `SEASON RACE`→시즌 레이스, `SCOUTING`→스카우팅, `CONTINENTAL`→대륙 챔피언스, `DEAL`→계약, `LAB`→연구소, `ACADEMY`→아카데미, `AUDITION`→오디션, `MENTOR`→멘토링, `PLAYER DETAIL`→선수 상세, `MOM`(코스트)→코스트, `MAX`→최대, 컷인 `ON/OFF`→켬/끔, 결과서 `RESULTS`→경기 결과·band `SCORE/GOALS/MANAGER/CAUTIONS/PLAYER RATING/CAREER/TACTICAL MAP/EXP · LEVEL UP`→스코어/득점/감독/경고/선수 평점/경력/전술 맵/경험치 · 레벨업, `WIN/DRAW/LOSS`→승리/무승부/패배, `HOME/AWAY`→홈/원정, 선수 시트 band `POSITION/COMPARE/VETERAN/STATS/SET/GROWTH/ROLE/PLAYER STORY`→포지션/비교/베테랑/능력치/특기/성장/역할/선수 이야기. `footChip()` 은 인라인 색 → 클래스(`f-l/f-r/f-b`)로 바꿔 어두운 화면에서 밝은 틴트로 읽히게.
  **남긴 것** — 포메이션 약어(`4-2-3-1`) · 포지션(`ST/GK/CB/LWF`) · `OVR` · `xG` · `PK` · `FA컵` · `M`(모멘텀 단위) · 아케이드 연출 `GOAL!`/`SUPER SAVE!`(v91 도파민 연출 그대로).
- **토스트** — `.toast`/`#toast` 를 `top: calc(58px + safe-area)` · `bottom:auto` · `pointer-events:none`(경기 중 `body.in-match #toast` 46px). 하단 버튼·손패 카드와 겹치지 않음(실측: 토스트 아래끝 93px < 킥오프 242px · 튜토리얼 버튼 333px).
- **로비** — `renderHome()` 의 `.lobby-more` 를 `<button class="lm-toggle">구단 정보 …⌄</button>` + `.lm-body` 로 감싸고 **기본 접힘**(`var lobbyMoreOpen = false`). 토글(`data-act="lobbyhome"`)로 펼침/접힘. `data-act="scrollto"` 칩은 접힌 시트 안 카드로 갈 때 **먼저 시트를 펼친 뒤** 그 카드로 스크롤. 로비 높이 `calc(100dvh - 105px)`(비서 배너 있을 때 `-140px`)로 줄여 **토글까지 첫 화면 안**(844×390 토글 아래끝 380 ≤ 390 · 740×360 350 ≤ 360). 시트는 3열 그리드 유지(순위표·스카우팅은 2칸/전체 폭).

### ③ 검증 (`scripts/v94c_check.py`)
- `ver` 8/8 · `theme` 19/19 · `korean` 75/75 · `toast` 20/20 · `lobby` 46/46 · `shots` 2/2 — **전부 PASS**(콘솔·페이지 오류 0).
- 회귀: `scripts/v94b_check.py` **ver 27/27 · lobby 21/21 · cond 28/28 · sec 20/20 · tut 88/88 · ad 15/15 · regress 11/11 · ui 1/1 PASS**(90분 완주) · `scripts/v94_check.py` **ad 11/11 · shop · buy · slots · quick · regress PASS**.
- 실측: 마이팀 선택 포메이션 대비 **9.08:1** · 비선택 **13.38:1** · 카드 제목 **13.09:1** · `.fln` **8.41:1** · 흰 배경 카드 0(클럽 3서브탭·이적시장·S매치·마이팀 우측·로비 시트, 스크롤 5구간씩).
- 캡처 `preview/v94c/` — 로비·토스트·마이팀·클럽 3서브탭·이적시장·S매치·경기(킥오프 배너/모멘텀)·결과서·로비 시트(844×390 · 740×360).

### ④ 남긴 것 / 다음 후보
- 결과서·선수 상세 등 **모달 시트는 종이(밝은) 스타일 유지**(v94c 범위 = 화면 탭 4곳 + 로비 시트). 필요하면 다음 패치에서 모달까지 다크로.
- 아케이드 연출 단어(`GOAL!`)와 `M`(모멘텀 단위)는 의도적으로 유지.

## 2-65. v95 — 상용급 캐릭터 모션 · 타격감 · 골 세리머니 (`?v=95&b=100`, 2026-12-05)

호진님: *"좀 더 상용화 게임처럼 캐릭터 움직임과 손맛이 살아났으면 좋겠다"* + *"네가 생각한 대로 한번 해봐"* — **전적으로 맡긴 v95**.
v94c 위에 얹었고, 다크 테마·100% 한국어·토스트·로비 한 장(v94c), `AD_ON=false`(v94b), `IAP_PUBLIC=false`(v94)는 그대로다.

### ① 왜 — 동그란 바둑알이 미끄러지는 느낌
v94c까지 피치의 선수는 **원형 얼굴 토큰 하나**였다. 팀 링·이름표·공 소유 표시는 좋았지만, 몸이 없어 달려도 '원이 미끄러지는' 그림이었다. v95는 **렌더 계층만** 손대서(엔진·판정·밸런스 0줄) 그 위에 몸을 붙였다.

### ② 무엇을 바꿨나 (`js/match.js` 한 파일)
- **캐릭터 몸통·팔·다리** — `V95` 표 + `v95Body()` / `v95Leg()` / `v95Arm()`. 머리 원 아래에 **유니폼 몸통(어깨 넓고 허리 좁게) · 반바지 · 허벅지(피부)/정강이(양말)/부츠 · 양팔(소매+손)**. GK는 골드 유니폼.
  - 지면까지 `= 0.96r + 1.90r` (그림 높이 844×390에서 **37~42px** · 740×360 37~39px), 머리는 그대로 얼굴 토큰.
  - 좌표계는 머리 중심 로컬(카메라 줌 전) — `drawPlayer()`가 카메라 변환 안에서 몸을 먼저, 머리를 나중에 그린다(얼굴이 앞).
- **달리기 모션** — `p.phase`(속도에 비례해 도는 위상)로 **좌우 발 교대 스텝**(보폭 `0.55r`·들어올림 `0.45r`), 다리와 **반대로 흔드는 팔**, 전력 질주는 보폭·탄동이 커지고 **속도선 3줄**(`v95Streaks`) + 기존 잔상. 서 있으면 **숨쉬기 바운스**.
- **행동별 포즈** — `kick`(찬 발 앞으로 `0.95r`·`0.66r`, 몸 젖힘) · `pass` · `tackle`(몸을 눕혀 발 뻗기 + 회전) · `dive`(**몸통을 옆으로** `max 1.4rad` 회전, 두 팔을 날아가는 쪽으로 뻗음, 발은 반대로) · `header`/`jump`/`acro`(무릎 접기) · `celebrate`(**두 팔 번쩍**) · `stun`.
- **타격감·손맛**
  - 새 파티클 `impact`(충격 링 + 십자 섬광, 0.3초) + `fxImpact()` — **슛(거리 슛 1.6배) · 선방 · 태클 · 골대 강타 · 골망 타격**에 배치.
  - **잔디 뜯김 자국**(`fxDivot()` 데칼) — 슛 지점, `fxSlideMark` — 태클·GK 선방.
  - **드리블 풋터치 먼지** — v73 톡-롤 탭 순간 발끝에서 2개(`v95t.tap`).
  - **GK 다이빙 먼지** — 다이빙 중 0.07초마다 발밑 흙먼지·물보라(`v95t.dust`).
  - 카메라 쉐이크: 슛 1.0→**1.4(중거리 1.9)** · 선방 2.0→**2.4** · 태클 **0.8~1.2**(신규) — 눈부시지 않은 수준.
- **골망 출렁임** — v84 메쉬 변형 위에 v95는 **맞은 지점 충격 링 + 그물 천 먼지**(`netHit`). (골망 물리는 v84 그대로.)
- **득점 세리머니 (요청 ③)** — 문제는 **코너까지 최대 90유닛**을 달려 1.8초 안에 아무도 도착하지 못하던 것.
  - 이제 **득점한 자리에서 터치라인 쪽 0.8유닛**만 옮겨 서고, **가까운 동료 3명이 실제로 달려와 4.4유닛 간격으로 둘러선다**(세리머니 중 `separate()`를 쉬어 득점자가 밀려나지 않게). 도착하면 `celebrate` 포즈 + 링·별.
  - 0.5초마다 **별·파동·색종이 + 관중 플래시**. 세리머니 `goalT` **1.8 → 2.2초**(×2/×3은 1.05×배속).
  - **골 전면 컷인(초상화·웹툰 카드)은 v95에서 띄우지 않는다** — 화면을 통째로 덮어 세리머니 장면을 가렸다. 타격감은 **GOAL!! 아케이드 팝업·폭죽·비네트·2단 쉐이크**가 담당(헤더/세이브 컷인은 그대로).
  - 카메라: 세리머니 동안 공 대신 **득점자를 46px 여유로 붙잡고**(마름모 클램프 대신) 0.94배로 살짝 당긴다.
- **말풍선 위치** — 선수가 키가 커진 만큼 말풍선 앵커를 `3.40r`(머리 꼭대기)로 올려 머리를 덮지 않는다.
- **성능** — 파티클 상한 `PART_CAP=300` 그대로, 몸은 **그라데이션·shadowBlur 없는 단색 6~8도형**(22명 × 매 프레임). 실측 **60fps 유지**.

### ③ 검증 (`scripts/v95_check.py`)
- `ver` 20/20 · `body` 8/8 · `motion` 7/7 · `feel` 11/11 · `layout` 8/8 — **PASS**.
  - body: 프레임당 몸통 **22명** · 그림 높이 37~42px · `qaV95(0)`이면 0(기존 렌더 복귀)
  - motion: 달리기 위상 160ms 변화 **1.78** · 화면 픽셀 변화 **44,020** · 드리블 탭 · 속도선
  - feel: 골망 `netDispAt` **5.07월드** · 세리머니 **동료 3명 도착·celebrate 3** · 다이빙 먼지
  - perf(별도 캡처): ×1 **60.1fps** · ×3 **60.2fps** · 파티클 106~130/300
- 회귀: `scripts/v94c_check.py` **168/168** · `scripts/v94b_check.py` **58/58** · `scripts/v94_check.py` **ver 45/45 · shop·buy·slots·ad·quick 75/75** · `scripts/v95_check.py regress` **90분 완주 62초 · __DS_ERRS 0**.
  - 레거시 세 검사는 `rd()` 에 **버전 호환 shim**(파일 안 `v95` 표기를 자기 기준 버전으로 되돌려 읽음)을 넣어, 앞으로 버전이 올라가도 기능 회귀만 계속 잡는다.
- 캡처 `preview/v95/` — 인플레이·드리블 3연속·×3 질주·포즈(kick/tackle/dive/celebrate)·골 3연속·세리머니·740×360.

### ④ 손보는 법 · 주의
- 비율: `V95.bodyK`(1.90) 키 · `hipK`(1.02 다리 길이) · `strideK`(0.55 보폭) · `liftK`(0.45 발 높이). 키우면 캐릭터가 커지고, 줄이면 다시 토큰에 가까워진다.
- 한 번에 끄기: `DS.Match.qaV95(0)` → v94c 렌더 그대로(비교·비상용).
- 세리머니 합류 인원은 `goal()`의 `near` 3명 고정, 간격은 `cel.off`. `separate()` 를 다시 켜면 득점자가 밀려나므로 주의.
- 골 컷인을 되살리려면 `goalCutinPend`/`goalCardPend` 의 `!V95.on` 조건을 지우면 된다(대신 세리머니가 가려진다).
- 화면 검증 훅: `DS.Match.v95()`(몸통 수·포즈·먼지·임팩트 계측) · `qaV95Pose(pose, side)` · `v95Celeb()`(집결도) · `qaV95Mark(name)`.

### ⑤ 이번에 남긴 것
- 선수 몸은 여전히 **머리 큰 2.5등신**이다(얼굴 토큰이 정체성). 더 실사형이 필요하면 토큰 축소 + 일러스트 전신 스프라이트가 다음 단계.
- 골 세리머니 2.2초는 ×1 기준. ×2/×3은 1.05×배속으로 짧게 유지(템포 보호).

## 2-66. v95b — 몸·팔·다리 제거(원형 토큰 복귀) · 타격감·골 세리머니 유지 (`?v=95&b=101`, 2026-12-05)

호진님이 v95 스크린샷을 보고 원문 그대로 — *"몸 팔 다리는 지우자.. 저게 너는 더 좋아보이이냐?ㅋㅋ"*.
**v95에서 넣은 몸통 모션은 끄고, 같은 패치에서 넣은 타격감·골 세리머니는 남긴** 핫픽스다(v95 위에 얹음).

### ① 무엇이 달라졌나
- **몸·팔·다리 렌더 OFF** — `V95.body = false` + 판정 함수 `v95BodyOn()`. `v95Body()`는 플래그가 꺼져 있으면 즉시 return.
  → 다시 **원형 토큰(얼굴 + 팀 컬러 링)** 만 그린다. 머리 중심 = 지면 −0.96r(발끝이 잔디에 닿는 v94c 위치).
- **몸에 맞춰 밀려 있던 값들도 함께 복귀** — 지면 그림자 폭(1.16r → 1.02r) · 질주 잔상 크기/높이 · 말풍선 앵커(3.40r → 토큰 기본값) · QA 계측 그림 높이(`0.96+bodyK+1` → `0.96+1`).
  - **유지**: 스프린트 속도선(`v95Streaks`, 토큰 높이에 붙게만 보정) · 달리기 위상·관성·드리블 톡-롤.
- **타격감 그대로** — `impact` 충격 링·십자 섬광(슛·선방·골대·골망·태클) · 잔디 뜯김 자국(`fxDivot`) · 드리블 풋터치 먼지 · GK 다이빙 먼지 · 카메라 쉐이크 · 골망 메쉬 출렁임.
- **골 세리머니 그대로** — 득점자 환호 + 동료 3명 실제 합류(4.4유닛 간격) · 별·파동·색종이·관중 플래시 · goalT 2.2초 · 카메라 득점자 추적. 전면 골 컷인은 v95와 같이 띄우지 않는다(GOAL!! 팝업이 담당).
- **코드는 지우지 않았다** — `V95.body = true` 또는 `DS.Match.qaV95Body(1)` 한 줄로 v95 몸통 모션을 되살릴 수 있다. `v95Body/v95Leg/v95Arm`·포즈 표·`V95.bodyK/hipK/strideK/liftK` 전부 보존.

### ② 검증 (`scripts/v95_check.py` — v95b 기준으로 개정)
- `ver` **30/30** (?v=95&b=101 · sw `dot-soccer-v95-20261205b` · `V95.body=false` · 몸 코드·타격감·세리머니 코드 보존) · `body` **9/9** · `motion` **7/7** · `feel` **11/11** · `layout` **10/10** · `regress` **3/3**.
  - body: 프레임당 몸통 **0** · 그림 높이 **18.5~20.3px**(토큰만) · `qaV95Body(1)` → **22명 복귀** · `qaV95Body(0)` → 다시 0
  - motion: 달리기 위상 160ms 변화 **1.29** · 화면 픽셀 변화 **27,125** · 드리블 탭 2 · 속도선 61
  - feel: 임팩트 3 · 골망 `netDispAt` **3.97월드** · 세리머니 **동료 3명 도착·celebrate 3** · 다이빙 먼지 5
  - regress: 90분 완주 **65초(×3)** · `__DS_ERRS 0` · 콘솔/페이지/HTTP 오류 0
- 회귀: `scripts/v94c_check.py` **170/170**(ver8·theme/korean 94·toast/lobby 66·shots2) · `scripts/v94b_check.py` **58/58**(ver/ad 46·regress 11·ui 1) · `scripts/v94_check.py` **147/147**(ver/gate/shop/buy 104·slots/ad/quick 31·regress 12).
  - 레거시 세 검사는 `rd()` shim에 **`dot-soccer-v95-20261205b`·`?v=95&b=101`** 치환을 추가하고 `Q`를 b=101로 올려 그대로 회귀를 잡는다.
- 캡처 `preview/v95b/` — 인플레이 · 드리블 3연속 · ×3 질주 · 슛/선방 순간 · 골 3연속 · 세리머니(동료 합류) · 740×360 · 라이브.

### ③ 손보는 법
- 몸 다시 켜기: `DS.Match.qaV95Body(1)` (또는 `js/match.js`의 `V95.body: false` → `true`).
- 몸 없이 토큰 위치·그림자를 만질 때는 `v95BodyOn()` 하나만 보면 된다(그림자·잔상·말풍선·계측이 모두 이 값을 따른다).
- 화면 검증 훅: `DS.Match.v95()` → `{on, bodyOn, body, poses, tap, dust, streak, celeb, impact, dive, sample[{figureHpx}]}`.

### ④ 배포 확인 (2026-12-05)
- 커밋 **`1f7a26e`** — `fix(v95b): 몸·팔·다리 렌더 제거 — 원형 토큰 복귀 · 타격감·골 세리머니 유지`
- GitHub Pages **built** (빌드 `1f7a26e`) · 라이브 **`https://hojin8811-dev.github.io/Dot-soccer/?v=95&b=101`**
- **라이브 md5 7/7 일치** (index.html · js/match.js · js/game.js · js/data.js · css/style.css · sw.js · manifest.webmanifest)
- **라이브 실기**: 원형 토큰(몸 그리기 0 · `bodyOn:false`) · 콘솔/페이지 오류 0 · 캡처 `preview/v95b/v95b-live-match-844x390.png`

## 2-67. v96 — 원형 토큰 그대로 'TV 중계' 연출: 방향 마커 · 공중볼 고도 · 패스 줄기 · 리시브 링 · 킥 아크 · 광각 카메라 (`?v=96&b=102`, 2026-12-05)

호진님 원문 — *"몸통 팔 다리보다 원형이라도 정말 축구보는 느낌이었으면 좋겠어 유저들이 눈으로 보더라도"*.
v95b에서 몸·팔·다리를 지운 **원형 토큰을 그대로 두고**, 축구 중계가 쓰는 그래픽 언어로 '누가 어디로 뛰고, 공이 지금 얼마나 떠서 어디로 가는지'를 읽게 만든 패치다.
제안 3묶음(방향 마커·공중볼 입체감 / 패스 줄기·리시브 링·킥 아크 / 카메라 광각)을 호진님이 **"응"** 으로 승인 → v95b 위에 얹었다.

### ① 무엇이 달라졌나

| # | 연출 | 구현 · 수치 |
| --- | --- | --- |
| **① 방향 마커** | 링 바깥 **노치형 화살촉**. 이동 중 = **진행 방향**, 정지 = **공 방향**, 공 소유자는 **상대 골문 방향**. 22명 전원, 캐리어는 금색, GK는 크림색 | `v96DirInfo(p)` 가 `p.vx/p.vy`(화면 투영) · `ball.carrier` · `attackGoalY()` 로 방향을 정하고, `drawV96Dir()` 가 `r + ringW + max(0.7, r×0.28)` 위치에 크기 `max(1.25, r×0.45)` 화살촉 + 어두운 테두리 |
| **② 공중볼 고도** | 공 크기 확대 상한 **0.52 → 0.62**(z=12에서 1.35배), 그림자 퍼짐 **1.72 → 1.86배**, 옅어짐 0.13. 높이 `hiK ≥ 0.16` 일 때만 **바닥 점선 타원 + 그림자→공 고도 점선 4개**(땅볼에는 0) | `ballAirLook()` 값 조정 + `v96AirCue(bp, air)` — v83에서 걷어낸 '가이드'를 되살리지 않고, 높이가 실제로 있을 때만 옅게(알파 0.16~0.50) |
| **③ 패스 궤적 줄기** | 공이 **지나온 실제 경로**(휨·로빙 포함)를 따라 **넓은 옅은 빛줄기 + 얇은 흰 점선 코어**(점선이 흘러 방향 표시). 수명: 비행 중 계속, 끝나면 0.5초 잔광 | `v96FlightStart()`(kickBall) → `v96FlightPush()`(step, 0.5월드 간격·최대 160점) → `drawV96PassTrail()`(중점 2차 베지어). 패스·경합(크로스) 모두. **예전 직선 예고선 `passLine` 은 v96에서 그리지 않는다**(같은 목적지로 선이 둘 그어지면 지저분) |
| **④ 리시브 타겟 링** | 받는 동료 **발밑**(공중 크로스는 **낙하 지점**)에 도는 점선 + 안쪽 실선 이중 링, 중심 펄스. 지속 = `max(0.7초, 공 비행시간)` | `v96RecvStart(p|null, tx, ty, col)` · `drawV96RecvRing()` — 동료가 공을 잡으면 즉시 사라진다 |
| **⑤ 킥 반달 아크** | 킥 순간 공 출발점에서 **차는 방향**으로 스치는 반달 호(9조각 테이퍼드 + 선두 섬광), 0.26초(슛 0.30초) | `v96ArcStart(x0,y0,tx,ty,kind,power)` · `drawV96Arcs()` — 방향은 `scr()` 로 화면 각도 |
| **⑥ 중계 카메라 광각** | 기본 프레임 **2.60 → 2.30**(`V96_CAM_K = 0.885`). 찬스 2.48 · 골 2.57 · PK 2.53 · 슛 2.50 · 마무리 2.46 · 프리킥 2.42 · 세트피스 2.39 로 **같은 계수** 적용 | `CAM_Z0 = 2.60 * V96_CAM_K` 등. 토큰 배율 **0.30 → 0.315** · 글자 배율 0.46 → 0.48 로 화면상 얼굴·글자 크기를 거의 유지(얼굴 지름 17~19px) |
| **성능** | 마커 22개 = 삼각형 1개씩, 트레일 = 베지어 2줄, 링·아크 = 프레임 몇 개. 실측 **×1 60.1fps · ×3 60.1fps** | `PART_CAP=300` 그대로 |

- **v95b 보존** — `V95.body=false`(원형 토큰) · 몸 코드 되살리기(`qaV95Body(1)`) · 임팩트 링·잔디 뜯김·쉐이크 · 골망 출렁임 · 동료 3명 세리머니 **전부 그대로**.
- **버전** — `index.html` · `sw.js` · `manifest.webmanifest` → `?v=96&b=102`, sw 캐시 **`dot-soccer-v96-20261205`**, title/manifest 설명 갱신.

### ② 검증 (`scripts/v96_check.py` 신규 — 115/115 PASS)

| 모드 | 결과 | 핵심 수치 |
| --- | --- | --- |
| `ver` | **40/40** | `?v=96&b=102` 14곳 · `v=95&b=101` 잔재 0 · sw `dot-soccer-v96-20261205` · `AD_ON=false` · `IAP_PUBLIC=false` · `V96_CAM_K=0.885` · v95b 몸 OFF·타격감·세리머니 코드 보존 |
| `dir` | **13/13** | 한 프레임 마커 **22개** · 링 바깥 **2.5~2.7px** · 끝단 16~18px · 크기 1.7~1.8월드 · 달리는 선수 `run` · 캐리어(정지) `goal`(각도 오차 **0**) · **마커를 끄면 그 자리 픽셀 21~25개 변화**(그림 확인) |
| `air` | **10/10** | z=0 그래픽 0 · z=6 공 1.15배+ · z=12 공 **1.35배** · 그림자 **1.86배**·알파 0.13 · zpx 24 · 공 주변 픽셀 변화 176 |
| `pass` | **18/18** | short·through·cross 모두 **리시브 링 + 반달 아크 + 줄기** · 줄기 점 최대 **33개** · 크로스는 공중볼 고도 그래픽 동시 · 오탐(오프사이드) 없이 연출만 검증 |
| `cam` | **10/10** | 기본 카메라 **2.301** · 시야 278.6 vs 246.5(**1.13배**) · 같은 장면 17명 vs 16명 · 3줄(DF 4·MF 3·FW 3) 한 화면 · 토큰 지름 **17.9~19.3px** · 최대 시야 **18명** |
| `layout` | **10/10** | 844×390 · 740×360 캔버스·넘침 0·마커 22개·토큰 12~24px·오류 0 |
| `feel` | **6/6** | v95b 회귀 — 임팩트 4 · 골망 출렁임 0.235/amp 2.41 · **동료 3명 합류** · 세리머니 중 마커 유지 |
| `perf` | **5/5** | ×1 **60.1fps** · ×3 **60.1fps** |
| `regress` | **3/3** | 90분 완주 **67초(×3)** · `__DS_ERRS 0` · 콘솔·페이지·HTTP 오류 0 |

- **회귀** — `scripts/v95_check.py ver body motion feel layout regress` **PASS**(원형 토큰·타격감·세리머니 그대로, 몸 그리기 0) · `scripts/v94c_check.py` **170/170** · `scripts/v94b_check.py` **58/58** · `scripts/v94_check.py` **147/147**.
  - 레거시 네 검사 `rd()` shim에 **`dot-soccer-v96-20261205` · `?v=96&b=102` · `v96`** 치환을 추가해, 앞으로 버전이 올라가도 기능 회귀를 계속 잡는다.
- **캡처** `preview/v96/` — 인플레이 · 크로스 비행(줄기+링+아크) · 짧은 패스 · 공중볼(높이 12) · 시야 3컷 · 골 3연속 · 세리머니 · 740×360 · 라이브.

### ③ 손보는 법 · 주의
- 한 번에 끄기: `DS.Match.qaV96(0)` (마커·고도·줄기·링·아크 전부) · 마커만: `qaV96DirOff(true)`.
- 마커 크기/간격: `V96.dirSizeK`(0.45) · `V96.dirGapK`(0.28). 토큰보다 크게 키우면 22명이 뛸 때 지저분해진다.
- 카메라: `V96_CAM_K`(0.885) 하나만 바꾸면 기본·찬스·골·PK·슛·마무리·프리킥·세트피스가 함께 넓어진다. **토큰 배율(0.315)·글자 배율(0.48)을 같이 조정**해야 얼굴·이름표 크기가 유지된다.
- 줄기 밝기: `drawV96PassTrail()` 의 `lg/lg2` 알파(0.07~0.85) · 수명 `V96.trailT0`(0.5초).
- 고도 그래픽: `v96AirCue()` 의 `k < 0.16` 문턱(더 높은 공에서만 보이게) · 알파 0.16~0.50.
- 검증 훅: `DS.Match.v96()`(프레임당 마커 수·줄기 점·링·아크·카메라) · `qaV96Pass(type)` · `qaV96Dirs()` · `qaV96Aims()` · `qaV96AimStill()` · `qaV96Air()` · `qaV96Vision()` · `qaV96BallPx()`.

### ④ 이번에 남긴 것
- 방향 마커는 **정지 시 공 방향**이 기본이라, 볼을 보지 않는 오프더볼 침투도 '공 쪽'을 가리킨다. 침투 방향은 기존 v30 발밑 화살표가 계속 담당한다.
- 크로스 낙하 지점 링은 **경합(contest)** 공에만 붙는다. 인플레이 헤더 대형과 겹치면 다음 패치에서 링 지름을 줄일 수 있다.

### ⑤ 배포 확인 (2026-12-05)
- 커밋 **`a5a39de`** — `feat(v96): 원형 토큰 중계 연출 — 방향 마커 · 공중볼 고도 · 패스 줄기 · 리시브 링 · 킥 아크 · 광각 카메라`
- GitHub Pages **built** (빌드 `a5a39de`) · 라이브 **`https://hojin8811-dev.github.io/Dot-soccer/?v=96&b=102`**
- **라이브 md5 7/7 일치** (index.html · js/match.js · js/game.js · js/data.js · css/style.css · sw.js · manifest.webmanifest)
- **라이브 실기**: 방향 마커 22개 · 광각 카메라 **2.301**(계수 0.885) · 패스 줄기 16점 + 리시브 링 · 콘솔/페이지 오류 0 · 캡처 `preview/v96/v96-live-match-844x390.png`

## 2-70. v96d — 오픈 찬스엔 슛 · 자기 진영 백패스 금지 · 추가시간 극장골 합산 (`?v=96&b=105`, 2026-12-06)

호진님 지적 4건 — *"적팀들도 우리팀과 똑같은거지? 왜 우리 수비가 없는데 슛을 안쏘고 백패스를 해?"* /
*"분명 볼을 잡고 오픈찬스인데 이상한곳으로 패스를 해"* / *"공격을 하다가 내 진영으로 백패스를 하는것도 웃겨"*(+ *"중간에서 볼 돌릴때는 상관없는데"*) /
*"극장골 터졌는디 합산 안되고 끝남"*(+ *"축구에서도 한참 공격땐 안끝냄"*). **새 컨텐츠는 없다** — AI 판단 · 종료 판정 · 표기만.

### ① 원인 — 왜 찬스에서 슛을 안 쐈나
| # | 원인 | 어디 |
| --- | --- | --- |
| **A** | `V84.soloDist`=34 인데 `1) 슛` 진입이 `dist < shootRange`(기본 28). **28~34 구간 단독 찬스는 슛 판단 자체를 못 타고** 아래 패스 분기로 떨어졌다 | `decide()` |
| **B** | `passBall` 의 v82 순환 패스가 **`!v82FwdOpen`(전방 5+ 열린 동료 0명)이면 단독·오픈 찬스에서도** "앞이 막혔다"로 보고 `v82circ='back'` 가산 + `backPick` 우회 후진 분리를 해제 → 백패스 선택 | `passBall()` |
| **C** | 슛 확률(`soloShot` 0.90)이 빗나간 10%가 `3) 패스`(`pressure < 6 || chance(0.72)`)로 내려가 뒤·옆 동료에게 패스 | `decide()` 3) |
| **D** | **박스 2:1 원투 · 타겟맨 레이오프 · 아크 컷백이 슛 분기보다 앞에** 있어, 찬스에서도 뒤로 떨구는 패스가 먼저 걸렸다 | `decide()` 9163~9233 |
| **E** | **`transitionThrough()` 의 진행도 부호가 반대**였다 — `(p.y−q.y)×goalDir` 는 '뒤'를 앞으로 읽어, 전환 창에서 **자기 진영 CB·GK를 골라 백패스**(실측: ST(진행도 0.69)→CB(0.34), AM(0.69)→CB(0.30)) | `transitionThrough()` |
| **F** | `1.8) 폭으로` 의 `wideOutlet()` 이 **공격 전개 깊이에서 자기 진영 CB**를 넓은 동료로 골라 되돌렸다 | `wideOutlet()` |
| **G** | 추가시간 종가 판정이 **`ball.kind==='shot'` · 골 연출 · 공격 세트피스를 보지 않고** `endMatch()` → 날아가던 슛이 골이 되어도 합산 전에 끝났다 | `step()` 45+N·90+N |

### ② 무엇을 — `js/match.js` 한 파일, `V96D` 표 한 곳
| # | 수정 | 값(`V96D`) |
| --- | --- | --- |
| **1** | **단독·오픈 찬스 패스 금지** — `passBall` 이 그 자리에서 solo/open 을 다시 재고, 후보를 **골문 앞 더 좋은 동료(나보다 `killFwd` 4 이상 가깝고 · 가장 가까운 수비가 `killOpen` 3.2 이상 · 오프사이드 X)** 에 찌르는 킬패스만 남긴다. 없으면 `false` → 호출한 쪽이 **골문 방향 전진 드라이브**. v82 순환 가산·`backPick`·`backPass`·`wideOutlet`·`penetrate` 측면 전개도 같은 기준으로 막는다 | `killFwd` 4.0 · `killOpen` 3.2 |
| **2** | **슛 사거리** — `(dist < shootRange \|\| soloNow) && !cz`. 단독 찬스는 **26 안이면 0.97**(박스 안 1.0), **26~34는 무리한 장거리 대신 전진 드라이브**로 좁혀 26 안에서 확실히 때린다(장거리 난사 방지 · 12%만 중거리) | `soloSureD` 26 · `soloSure` 0.97 · `soloDriveD` 26 · `soloFarShotK` 0.12 · `soloFarShot` 0.30 |
| **3** | **오픈 찬스 슛 하한** — 골문 20 안 + 슛 라인 열림이면 `pShot` 하한 0.55 | `openShotD` 20 · `openShot` 0.55 |
| **4** | **찬스에선 레이오프·2:1·아크 컷백 금지** — solo/open 이면 타겟맨 떨구기 · 박스 2:1 두 갈래 · 아크 컷백을 건너뛰고 슛 분기로 간다 | — |
| **5** | **자기 진영 회귀 백패스 금지** — 공을 가진 쪽이 **공격 전개 깊이(진행도 > `ownBackFrom` 0.62)** 인데 받을 동료가 **자기 진영(< `ownBackTo` 0.48)** 이면 `passBall`·`backPass`·`wideOutlet` 후보에서 뺀다. **중원(0.48~0.62) 볼 돌리기는 그대로**(호진님: "중간에서 볼 돌릴때는 상관없는데") | `ownBackFrom` 0.62 · `ownBackTo` 0.48 |
| **6** | **전환 스루패스 부호 수정** — `fwd = (q.y − p.y) × goalDir` (골문 쪽이 +) | — |
| **7** | **종료 휘슬 보류(`v96dHoldEnd`)** — 45+N · 90+N에서 ⑴ `ball.kind==='shot'`/`'net'` ⑵ 골 판정·세리머니·컷인(끝까지 대기) ⑶ **공격 세트피스(코너·프리킥·PK)** ⑷ **공을 가진 쪽 진행도 0.75 초과(공라인 30 이내)** ⑸ **공이 공라인 30 이내(리바운드·크로스 도착 전)** 이면 미루고, 공격·세트피스로 미룬 경우 **추가시간 종료 뒤 최대 `endHoldMax` 18초**에서 끝낸다 | `endAtkProg` 0.75 · `endBallD` 30 · `endHoldMax` 18 |

- 손보는 법 — `M.qaV96DTune({...})` 로 즉시 조정(위 표 키 그대로) · `M.qaV96D(0/1)` 로 **v96c 동작 A/B** · `M.v96d()` 로 계측 스냅샷.
- 계측 — `solo`, `soloShot`, `soloDrive`, `soloKill`, `soloNone`, `soloSkip`, `open`, `openShot`, `openDrive`, `openKill`, `openSkip`, **`soloBadPass`(단독 찬스에서 골문보다 멀어지는 패스 — 0이어야 함)**, **`ownBack`(공격 전개→자기 진영 백패스 — 0이어야 함)**, `ownBackCand`(후보 차단), `wideBlocked`, `endHold*`, `endHoldMax`, `last`(최근 40건 추적: 어느 함수에서 나왔는지 스택 포함).

### ③ 실측 — A/B (같은 시드 · `scripts/v96d_check.py`, `M.qaV96D(0)` = v96c 동작)
| 지표 | v96c (끔) | **v96d (켬)** |
| --- | --- | --- |
| **32경기 평균 골** | 1.16 | **1.47** (v82 기준 1.53 · v84 1.58) |
| 경기당 슈팅 · xG | 10.6 · 1.63 | **13.3 · 1.91** |
| 0:0 경기 | 10/32 | **4/32** |
| **공격 전개→자기 진영 백패스** | **129건**(홈 57 · 원정 72) | **0건** |
| 단독 찬스 슛(32경기) | 147 | **225** |
| 단독 찬스 전진 드라이브 | 0(그 개념 없음) | **424** |
| 단독 찬스 뒤·옆 패스(`soloBadPass`) | — | **0** |
| 골문 22m 단독 찬스(320프레임 · 홈/원정) | 슛 7/2 · 뒤·옆 패스 1/1 | **슛 6/6 · 뒤·옆 패스 0/0** |
| 골문 31m 단독 찬스(320프레임) | **슛 0 · 드라이브 0**(사거리 밖이라 패스만) | **드라이브 5/3 · 슛 0/1 · 뒤·옆 패스 0** |
| **극장골**(종료 0.02분 전 슛 → 0.6초 뒤 골) | **0/3 합산**(휘슬에 그대로 종료) | **3/3 합산 → 세리머니 → 종료**(161프레임 보류) |
| 공을 상대 3분의 1에 붙들고 있을 때 | 즉시 종료 | **18.1초(1085프레임) 보류 후 종료**(상한 1회) |
| 전반 종가 직전 슛 | 하프타임이 먼저(골 미합산) | **골 합산 → 하프타임** |

### ④ 검증 — `scripts/v96d_check.py` (신규)
| 모드 | 결과 | 내용 |
| --- | --- | --- |
| `ver` | 10/10 | `?v=96&b=105` 14곳 · `b=104` 잔재 0 · 캐시 `dot-soccer-v96-20261206b` · `V96D`·`v96dHoldEnd`·QA 훅 · HANDOFF/README 기록 |
| `solo` | 21/21 | 홈·원정 × 골문 22·31 — 단독 찬스 판정 · **뒤·옆 패스 0** · 자기 진영 백패스 0 · 슛/킬패스/드라이브로 해소 · A/B 동시 기록 |
| `open` | 8/8 | 홈·원정 오픈 찬스 900프레임 — **백패스 0** · 슛 22/30 · 킬패스·드라이브 전환 |
| `back` | 38/38 | **32경기** 시뮬 — 매 경기 `ownBack` 0 · 홈·원정 합계 0건 · 후보 차단 1,029회 · 평균 골 1.47 · 슈팅 13.3 · 단독 슛 225 · `__DS_ERRS 0` |
| `end` | 15/15 | 극장골 3/3(홈·원정, 끔 0/3) · 공격 지속 18.1초 상한 종료 · 전반 종가 슛 합산 후 하프타임 · 오류 0 |
| `live` | 14/14 | 라이브 md5 **7/7 일치**(index·style·game·match·data·sw·manifest) · 실기 `match.js?v=96&b=105` · `M.v96d()`·`M.qaV96D`·`M.qaClockSet` · **라이브 한 경기 자기 진영 백패스 0** · 90분 완주 · 오류 0 |

- **회귀** — `v96c_check.py` **244/244**(ver 10 · lobby 130 · cond 16 · kick+top 88) · `v96b_check.py` **282/282** · `v96_check.py` **115/115** · `v95_check.py` **67/67**(`body motion feel` 27/27 · 기본 순서에서 '세리머니 환호 파티클' 1건은 기존에 알려진 확률 검사 플래키 — 단독 재실행 통과) · `v94c_check.py` **170/170** · `v94b_check.py` **58/58** · `v94_check.py` **147/147**.
  - 레거시 `rd()` shim에 **`dot-soccer-v96-20261206b` · `?v=96&b=105` · `v96d`** 치환을 추가했다(기능만 보는 회귀는 자기 기준 버전으로 되돌려 읽는다).
- **캡처** `preview/v96d/` — `v96d-match-844x390.png`(경기 중) · `v96d-solo-shot-844x390.png`(단독 찬스 슛) · `v96d-goal-844x390.png`(극장골 1:0 합산) · `v96d-live-lobby-844x390.png`(라이브 빌드 로비)
- **배포 확인 (2026-12-06)** — 커밋 **`6fc4c9e`**(feat) → `467e1ed`(라이브 확인 문서) → **`588d611`**(계측 `if(true)` 래퍼 정리, 동작 변화 0) · Pages **built** · 라이브 **md5 7/7** · 라이브 실기 **14/14**(위 `live` 행)
- **손대지 않은 것** — `js/game.js` · `css/style.css` · 로비·모달·카드·경제·세이브. 새 컨텐츠 0.

## 2-69. v96c — 로비 킥오프·회복 반반 · 첫 킥오프도 내 포메이션대로 · 경기 상단 바 한 줄 (`?v=96&b=104`, 2026-12-06)

호진님이 실기 스크린샷 2장과 함께 지적한 3건만 고쳤다. **새 컨텐츠는 없다.**

| # | 지적 | 원인 | 수정 |
| --- | --- | --- | --- |
| **①** | *"킥오프 반으로 나눠서 옆엔 회복"* (로비 캡처 — 킥오프 아래 줄에 있던 `드링크 +20 · 1,200` 이 캐릭터 일러스트에 묻혀 흐릿) | `.lb-cta` 안에서 킥오프 버튼(가로 100%) **아래 줄**로 `condBarHTML()` 이 내려가 세로 24px 를 먹고, 반투명 배경이라 오른쪽 일러스트 위에서 글씨가 죽었다 | `.lb-cta-row`(grid `1fr 1fr` · gap 6~7px) 안에 **왼쪽 킥오프 · 오른쪽 회복 카드**. 회복 카드는 **불투명 다크 그라디언트**(상태별 초록/호박/주황)로 바꿔 일러스트 위에서도 대비 4.5:1 이상. 아래 별도 줄 제거로 히어로 세로 24px 회수 |
| **②** | *"첫 시작시 내 포메이션대로 시작 안함"* (3-3-1-3W · 12분 캡처) | `kickoffPositions()` 가 자기 진영으로 **clamp** 만 했다 — 3-3-1-3W 의 CM·AM·LWF·ST 가 전부 하프라인(y=61.2/69.8) **한 줄**에 붙어 3-7-0 처럼 보였다(실측: CM 59.1→69.8 · AM 41.0→69.8 · LWF 35.6→69.8 · ST 16.0→69.8) | 팀 대형 전체를 자기 진영 안으로 **압축** — **가장 앞선 아웃필드는 킥오프 라인**, 가장 깊은 아웃필드는 제자리, GK는 그대로. 줄 간격·좌우 폭의 비율이 남아 킥오프 순간에도 3-3-1-3 · 4-4-2 가 읽힌다(3-3-1-3W 실측: CB 96.8 · CM 84.7 · AM 78.5 · LWF 76.6 · ST 69.8 · GK 114.2) |
| **③** | 상단 바 `컷인` · `자동` · `스킵` · `나가기` 가 두 줄로 꺾임 (관리자 모드 캡처) | `.m-top` 은 flex 인데 **버튼에 `white-space` 지정이 없고 `flex-shrink` 기본값(1)** 이라 폭이 모자라면 글자가 두 줄로 접혔다(740×360 실측: '컷인 켬' scrollHeight 30 > clientHeight 28) | `.m-top .tbtn · .seg.mini button · .mt-clock · .mt-comp { white-space: nowrap; flex: 0 0 auto }` + `.mt-tools { flex: 0 0 auto }` · 폭이 모자라면 **팀 이름만** 말줄임으로 줄어든다. ≤800px 에서 여백·폰트를 한 단계 조여 740×360 · 관리자 스킵 · 편의 패스 '빠른 진행'까지 **한 줄** |

### 변경 파일
- `js/game.js` — `condBarHTML()` 이 `<button class="lb-cond">`(두 줄: `.lc-main` 동작 · `.lc-sub` 상태)을 돌려주고, 히어로 CTA 를 `.lb-cta-row` 로 감쌌다. 상태 로직(`restAvailable()` · `S.money < DRINK_PRICE` · `full` · `gate` · `warn`)과 `title` 툴팁은 그대로. 문구 — 무료 `💚 회복 +N` / `컨디션 62 · 무료 회복 1/1`, 사용 후 `💚 드링크 +20 · 1,200` / `컨디션 62 · 무료 회복 사용함`, 가득 `💚 컨디션 100 · 최상` / `가득 참 · 회복할 필요 없음`(누를 수 없음), 40 미만 `gate` 경고색, 금화 부족 시 드링크 잠김.
- `js/match.js` — `kickoffPositions()` 압축 로직(위 ②) · QA 훅 `M.qaShape()`(선수별 `baseX/baseY` vs 실제 `x/y` · 포메이션 · 분) 추가.
- `css/style.css` — `.lb-cta-row` · `.lb-cond/.lc-main/.lc-sub`(상태별 다크 카드) · 낮은 화면 높이 보정(34/32px) · `.m-top` nowrap 규칙 + ≤800px 압축.
- `index.html` · `sw.js` · `manifest.webmanifest` — `?v=96&b=104` · 캐시 `dot-soccer-v96-20261206` · 제목/설명 v96c.

### 검증 (`scripts/v96c_check.py` — 신규 **244/244 PASS**)
| 모드 | 결과 | 내용 |
| --- | --- | --- |
| `ver` | **10/10** | `?v=96&b=104` 10곳 이상 · `b=103` 잔재 0 · 캐시 `dot-soccer-v96-20261206` · `.lb-cta-row` · `.lc-b` 제거 · `M.qaShape` · nowrap 규칙 |
| `lobby` | **130/130** | 844×390 · 740×360 × 4상태(무료·드링크·가득·gate) — 회복 카드가 **킥오프 오른쪽 · 같은 줄 · 같은 높이 · 반반 폭** · 터치 높이 34px · 히어로 넘침 0 · 좌우 잘림 0 · 글자 잘림 0 · **대비**(큰 글씨 5.78~10.06 · 작은 글씨 4.5~9.21) · 아래 4버튼 줄 겹침 0 |
| `cond` | **16/16** | 무료 회복 → 드링크 교체 → 금화 차감·컨디션 상승 → 가득 참 비활성 → 금화 부족 잠김 · 오류 0 |
| `kick` | **66/66** | **포메이션 8종**(3-3-1-3W · 3-3-1-3 · 4-4-2 · 4-2-3-1W · 3-5-2D · 4-3-3D · 5-3-2W · 4-2-4) — cfg 포메이션 일치 · 전원 우리 진영 · 깊이 3단 이상 · **baseY 순서 상관 0.988~1.0** · 최전방이 킥오프 라인 · 좌우 대형 유지 · GK 제자리 · 3-3-1-3W 00~05분 캡처 |
| `top` | **22/22** | 844×390 · 740×360 · **관리자(.m-skip) + 편의 패스(.m-qs)** — 버튼 세로 꺾임 0 · 전부 nowrap · 한 줄(y 흔들림 ≤2px) · 화면 밖 0 · 높이 ≥28px · 상단 바 넘침 0 · 오류 0 |

- **회귀** — `v96b_check.py` **282/282** · `v96_check.py` **115/115** · `v95_check.py` **67/67** · `v94c_check.py` **170/170** · `v94b_check.py` **58/58** · `v94_check.py` **147/147**.
  - 레거시 `rd()` shim에 **`dot-soccer-v96-20261206` · `?v=96&b=104`** 치환을 추가했다.
  - v94b 의 회복 카드 검사(`cond`)는 새 구조에 맞춰 **카드 전체 클릭 · 옆자리/같은 높이/가득 참 비활성**으로 정합화했다.
  - v95 의 `슈팅·태클 임팩트 링` · `세리머니 환호 파티클` 두 검사는 **7~9초 창 안에 슈팅/골이 나와야** 하는 확률 검사로, v96b 원본 코드에서도 2회 연속 실패하고 재실행하면 통과한다(회귀 아님 — 같은 조건 A/B 확인).
- **캡처** `preview/v96c/` — 로비 4상태 × 2해상도(8) · 킥오프 3-3-1-3W · 00~05분 · 상단 바 2해상도.

### 배포 확인 (2026-12-06)
- 커밋 **`3fc7b0d`** — `feat(v96c): 로비 킥오프·회복 반반 · 첫 킥오프도 내 포메이션대로 · 상단 바 한 줄 — 새 컨텐츠 없이 실기 지적 3건만`
- GitHub Pages **built** · 라이브 **`https://hojin8811-dev.github.io/Dot-soccer/?v=96&b=104`** · **md5 7/7 일치**(index·style·game·match·data·sw·manifest)
- **라이브 실기** `scripts/v96c_live.py` **12/12 PASS** — 로비 킥오프·회복 같은 줄(34px · 214/214px) · 3-3-1-3W 첫 킥오프 깊이 10단(98.4/96.8 → 84.7 → 78.5 → 76.6 → 69.8) · 740×360 관리자 상단 바 버튼 꺾임 0 · `__DS_ERRS 0` · 콘솔 오류 0
- 라이브 캡처 — `v96c-live-lobby-844x390.png` · `v96c-live-kickoff-844x390.png` · `v96c-live-topbar-740x360.png`

## 2-68. v96b — 모달 다크 에메랄드 통일 · 닫기 44px · 시즌 중복 지급 방지 (`?v=96&b=103`, 2026-12-05)

호진님 지시 — *"이 게임은 이제 상용화 전 단계야. 이제 컨텐츠 추가보단 버그잡고 다듬어야해. 멈추지마"* + *"지금 만들어져있는 내 게임들을 참고해"*(삼국지·꼬마베이스볼·용병생존기의 톤·터치·문구 기준).
**새 컨텐츠는 넣지 않았다.** v96 위에 색·터치·예외 처리만 얹었다.

### ① 치명 버그 — 시즌이 두 번 넘어가고 상금이 두 번 들어갔다
- 재현: 시즌 종료가 아닌 상태에서 `newSeason()` 을 두 번 부르면 **시즌 2→3 · 금화 28,700→30,500**.
  모달이 닫히는 순간과 홈의 `data-act="newseason"` 버튼이 겹쳐 있어 모바일 연타로 실제 발생 가능했다.
- 수정(`js/game.js`): `newSeason()` 첫 줄 `if (!S.seasonOver) { return false; }` + `NEWSEASON_AT` **1.5초 중복 잠금** + `ensureSeasonReview()` null 가드 + `newseason` 핸들러에도 `if (!S.seasonOver) { return; }`.
- 정상 전환은 그대로 — 시즌 종료 상태에서 한 번 부르면 시즌 +1 · 상금 지급.
- 용어: `"골드"` → `"금화"` 2건(영입 후보 문구).

### ② 모달 다크 에메랄드 통일 (`css/style.css` 끝)
- v94c가 본체 화면은 다크로 바꿨지만 **결과서·선수 상세 등 `.sheet` 모달만 종이/크림(#fbf9f2)** 으로 남아 톤이 어긋나고, 어두운 배경 위 흰 부품이 눈부시게 떠 보였다.
- `#modal .sheet` 에서 변수만 다시 정의 — `--card #102f28 · --card2 #143a31 · --card3 #1b463b · --ink #eaf6dd · --ink2 #b6cfbf · --ink3 #93b3a4 · --line rgba(200,241,105,.16)` — 구조 색이 한 번에 뒤집힌다.
- 하드코딩 크림/흰 부품은 개별 보정: `.x · .btn(+primary/dark/ghost/gold/red) · .chip(+lime/gold/coral/sky) · .kpis/.kpi · .bar · .bk-tie · .sec-item · .potg · .gk-chip · .evo-chip · .st3·.growth·.set-g · .pd-story · .fm-box(+hot/revive/slump) · .pc-box/.pc-chip · .sl-role · .gb-tab · .axchip/.axcard/.axeq · .staff-pick · .rs-row/.sf-row · .deckrow·.dstate · .lg-kpi · .rs-vet/.pc-vet · .ha-ph · .pslot · .sk-branch · .mcard/.mfx · .rv-sec · .sr-say/.sr-notice · input`.
- `<button>` 이 UA 기본 **검정 글자**를 물려받지 않게 `#modal .sheet button { color:#eaf6dd }` (덱 카드 이름이 검정으로 남던 원인).
- 인라인 `background:#색22;color:#색` 칩(성향·나이·전술 태그)은 **brightness 필터**로 색 구분을 유지하며 밝기만 올렸다.

### ③ 터치·가독성 (삼국지 기준)
- `.sheet-head .x`: 높이 **26 → 34px** · `min-width 44px` · `::after { inset:-6px }` → **터치 46px**.
- `#modal .tiny`: **10 → 10.5px**.
- 실측 대비 점검에서 4.5:1 미달이던 잔여 부품 보정 — `.pg-top/.pg-foot/.pot-gap · .gb-lead b/.gb-no/.gb-note · .set-row·.gr-row · .pc-lock · .apt-note · .pd-rows span · .aw-pill em · .sl-row .val · .sf-row .val · .mrow-side`.

### ④ 검증 (`scripts/v96b_check.py` — 신규)
| 모드 | 결과 | 내용 |
| --- | --- | --- |
| `ver` | **21/21** | b=103 · 캐시 `dot-soccer-v96-20261206` · AD_ON/IAP_PUBLIC/V95.body · 다크 CSS 블록 · newSeason 가드 · '골드' 0 |
| `bug` | **6/6** | 종료 아님 → 무변화 · 연속 호출 시즌 1회만 · 1.5초 잠금 · 핸들러 가드 · 정상 전환 유지 |
| `tone` | **205/205** | 모달 **13종 × 844×390·740×360** — 시트 휘도 0.008 · 큰 밝은 블록 0 · 본문(9px+) 4.5:1 · 가로 짤림 0 · 닫기 34px/터치 46px · `.tiny` 10.5px · 긴 모달 스크롤 |
| `touch`·`text` | **27/27** | 닫기 영역 · `.tiny` · NaN/undefined/[object Object]/'골드' 0 (모달·5탭) |
| `flows` | **6/6** | 세이브(47KB)·새로고침 로드 · 슬롯 5칸 · 초기화(금화 7,200) · 유소년 · 은퇴 전직 |
| `match` | **7/7** | 교체 **5명 성공·6번째 차단** · 일시정지/재개 · 나가기 → 홈 · 재입장 00분대 |
| `sim` | **10/10** | **2시즌** 빠른 시뮬 — NaN·중복선수·대진중복·표 음수 0 · 시즌 전환 · 세이브/로드 · `__DS_ERRS 0` |
| `live` | **12/12** | 라이브 md5 7/7 · 모달 다크 · 닫기 34px · v96 연출(마커 22·카메라 2.301) · 오류 0 |

- **합계** — `scripts/v96b_check.py ver bug tone touch text flows match sim live` **294/294 PASS** (새 브라우저에서 9개 모드 전부)
- **회귀** — `scripts/v96_check.py` **115/115** · `v95_check.py` **67/67** · `v94c_check.py` **170/170** · `v94b_check.py` **58/58** · `v94_check.py` **147/147**.
  - 레거시 `rd()` shim에 **`dot-soccer-v96-20261206` · `?v=96&b=104`** 치환을 추가했다.
- **캡처** `preview/v96b/` — 모달 13종 × 2해상도(28장) · 닫기 확대 · 로비 · 라이브.

### ⑤ 배포 확인 (2026-12-05)
- 커밋 **`8bb5ee4`** — `feat(v96b): 모달 다크 에메랄드 통일 · 닫기 터치 44px · 시즌 중복 지급 방지 — 새 컨텐츠 없이 다듬기만`
- GitHub Pages **built** · 라이브 **`https://hojin8811-dev.github.io/Dot-soccer/?v=96&b=104`** · **md5 7/7 일치**
- **라이브 실기**: 모달 다크(휘도 0.008) · 닫기 57×34 · v96 연출 유지(마커 22 · 카메라 2.301) · `__DS_ERRS 0` · 콘솔 오류 0

---

## 2-73. v98 — 반칙 사유 · 프리킥 거리 분기 · 세부 스탯 5종 · 컨디션 차등 · 선발 보존 · 전술 유지 · 포지션별 평점 · 은퇴 모아보기 · 경제 긴축 · 보상형 광고 2종 (`?v=98&b=109`, 2026-12-06)

호진님이 실플레이 중에 요청·승인한 11건. 새 컨텐츠를 더 얹기보다 **경기 엔진의 결(반칙·세트피스·능력치·평점)** 과 **운영 화면(은퇴·경제·광고)** 을 손본 패치다.
`V98` 하나로 묶어 `M.qaV98(0)`(또는 `M.qaV98part('foulOn'|'fkOn'|'subOn'|'rateOn', 0)`)이면 v97c 동작으로 돌아간다 — A/B 검증에 그대로 쓴다.

### ① 반칙 빈도 현실화 + 무슨 반칙인지 (`js/match.js`)
- **빈도** — v97c는 '태클 성공' 프레임에서만 반칙을 굴려 경기당 1~3회뿐이었다. 이제 ⑴ 태클 상황 확률 `foulBase 0.30`(박스 +0.06 · 거친 선수 +0.05) ⑵ **압박이 실제로 붙는 순간**(수비수당 0.7초에 한 번, 같은 수비수 재판정 간격 `foulGap 0.9초`)에 `foulDuel 0.19`(박스 1.5배, 닿지 않는 거리는 0.55배)로 휘슬이 난다 → **32경기 평균 7.06회**(6~12 목표).
- **사유 8종** — `백태클 · 거친 태클 · 유니폼 잡기 · 핸드볼 · 위험한 차징 · 밀치기 · 발걸기 · 홀딩`. 상황으로 고른다: 박스 안은 핸드볼/밀치기/발걸기, 뒤에서 들어오면 백태클, 공격 3분의 1은 거친 태클/차징, 중원은 유니폼·밀치기, 자기 진영은 홀딩·밀치기.
- **같은 이름이 네 곳에** — 상황 배너(`banner('🦵 반칙!', 이름 · 사유)`) · 선수 말풍선(`🦵 백태클!`) · 캐스터/해설(`… 반칙 — 백태클! 뒤에서 다리를 걸었습니다`) · 경고/퇴장 카드(`cautions[].reason` → 결과서 `전반 46분 · 경고 · 백태클`).
- 박스 안 반칙은 30%만 PK로 가고 나머지는 프리킥(예전엔 박스 안이면 전부 PK). 자기 진영 반칙도 이제 휘슬 뒤 프리킥으로 재개한다.

### ② 프리킥 거리별 이원화 (`js/match.js` `freeKick()` · `executeSetpiece()`)
- 거리(골문까지 월드 단위, 154월드 = 105m → 1월드 ≈ 0.68m)로 셋으로 나눈다.
  - **≤36(≈24.5m) 직접 슛** — 수비벽 3명 + 박스 대형, 키커가 감아차는 슛(`fkDirect`).
  - **36~70 크로스** — 박스 니어/파포스트로 띄우는 프리킥 크로스. 코너와 같은 경합 엔진(`launchContest`)을 써 **헤더·세컨볼**로 이어진다(`fkCross`).
  - **>70(자기 진영 깊숙)** — 크로스 대신 가장 안전한 동료에게 짧은 재개 패스(`fkShort`).
- v97c는 30월드 하나로 갈랐고, '크로스'는 박스 경합 없이 골문 앞으로 굴려 보내는 척만 했다.
- 프리킥·코너 슛의 골 판정도 v97c 규칙으로 묶었다 — `onTarget` 이 아닌 공은 골이 아니다(새로 늘어난 직접 프리킥에서 '골대 밖 골' 1건이 나와 수정).

### ③ 세부 스탯 5종 경기장 1:1 반영 (`js/match.js`)
| 스탯 | 거는 곳 | A/B(고 85 vs 저 45, 16경기) |
| --- | --- | --- |
| `pas` 패스·시야 | 패스 오차 · **차단 저항** · **첫 터치 흘림** · 스루패스 시야 | 패스 성공률 **20.2% vs 17.5%** · 흘림 **10 vs 48** |
| `drb` 드리블 | 1:1 제치기(`dribbleSkill` +0.55) · 태클 탈압박 | 돌파 성공률 **50.7% vs 42.3%** |
| `cro` 크로스 | 크로스/컷백 오차 · 낙하 지점 정확도 · 공중볼 경합 질 | 같은 플랭크 120크로스 경합 승리 **52.5% vs 45.8%** |
| `phy` 피지컬 | 지상 경합(양쪽) · 공중볼 후보 점수 · 헤더 경합 | 공중볼 경합 승리 **48.1% vs 40.0%** |
| `fin` 결정력 | 슛 정확도(+0.30 span) · xG(×0.965~1.035) | 유효슛 **76.9% vs 68.8%** · 골 **24 vs 11** (fin 94/k1.156 vs 34/k0.916) |

### ④ 승리 시 컨디션 소모 완화 (`js/game.js`)
- `condCostOf('W'|'D'|'L')` — **승 -5~8 · 무 -9~12 · 패 -13~16**(v97c는 결과 무관 -12~16). 메디컬룸 회복은 그대로 더한다.
- 결과서 정보 카드에 `컨디션 84 → 77 (-7) 승리 — 소모 완화` 줄을 넣었고, 가이드·회복 모달·툴팁 문구도 승/무/패 기준으로 고쳤다.

### ⑤ 직접 짠 선발 라인업 보존 (`js/game.js`)
- `removeFromSquad()` — 선발에 구멍이 나도 `autoLineup` 으로 11명을 갈아엎지 않고 **빈 슬롯만** `fillHoleLineup()`(적성·OVR 기준)으로 채운다. 나머지 10명은 자리 그대로.
- `doFormation(f)` — `reflowLineup()` 으로 **지금 선발 11명을 그대로** 새 포메이션 슬롯에 주 포지션 → 같은 포지션군 → 남은 자리 순으로 앉힌다. 사용자가 **[자동 배치]**(`act=autolineup`)를 눌렀을 때만 `autoLineup` 이 돈다.
- 은퇴(⑧)도 같은 경로를 쓴다.

### ⑥ 커스텀 전술 지시 유지 (`js/game.js` · `js/match.js`)
- `touchInit()` 이 매번 기본값을 그려, 지난 경기에서 고른 성향·압박·라인·루트가 화면에서는 기본값으로 보이고 버튼 하이라이트도 어긋나던 문제 → **세이브 `S.touch` 를 그대로 읽는다**. 전술 버튼(`S.tactics`)도 터치 성향과 같은 상태를 쓰도록 동기화.
- `buildMatchCfg` 가 비어 있는 지시를 기본값으로 채워 **항상 엔진에 전달**하고(`cfg.touch` · `cfg.ctac`), `M.v98().tac` 로 엔진이 실제로 든 값을 읽을 수 있다. 킥오프·하프타임 뒤에도 그대로다.

### ⑦ 포지션별 평점 공평 반영 (`js/match.js`)
- 호진님: *"평점이 골넣은 애한테만 가. 수비적으로도 패스나 골키퍼도 잘 넣어줘 평등하게"*
- 선수마다 경기 기여를 센다 — `sv`(선방) `tk`(태클) `int`(차단) `blk`(슈팅 블록) `clr`(걷어내기) `kp`(키패스) `pc`(패스·리시브) `dw`(경합 승리).
- 종료 때 `v98RateBonus()` 가 포지션 무게로 더한다: GK(선방 0.12·클린시트 0.72·실점 -0.14) / DF(태클 0.15·차단 0.11·블록 0.19·클리어 0.075·패스 0.013·경합 0.06·클린시트 0.90) / MF(패스 0.15·키패스 0.36·태클 0.12·차단 0.14·경합 0.075) / FW(작게) + 팀 결과 ±0.15. 상한 +1.75.
- 골키퍼의 선방 가점은 0.55 → 0.18로 낮춰(선방 5개면 평점이 10에 붙어 늘 GK가 MVP였다) **선방·클린시트가 평점을 만든다**.
- 10경기 A/B(rateOf 끔/켬): DF 7.0+ **0 → 12**, MF 7.0+ **1 → 12**, MOM 분포 **GK 4 · DF 2 · MF 2 · FW 2**.

### ⑧ 은퇴 대상 모아보기 + 원클릭/일괄 은퇴 (`js/game.js` · `css/style.css`)
- 비서실 `은퇴 제안 대상 N명`(이제 `retirelist` 로 바로 열림) · 클럽 > 구단 [세대교체]의 **[은퇴 대상 모아보기 (N)]** → 한 화면 목록.
- 각 줄: 초상 · 이름 · 포지션 · 나이 · 시즌 · OVR · 경기/골 · `선발` 뱃지 · 고별전 완료 표시 + **[은퇴]** 한 번(전직 빈자리 순서로 자동 배정) · **[은퇴식]**(고별전·직책 직접 선택).
- 상단 **[대상자 일괄 은퇴 (N명)]** → 확인 화면(인원·팬·명성·금화 지급 없음) → 실행. 전직 자리가 없으면 거기서 멈춘다.
- **최소 인원 가드** — 1군 11명 이하로는 은퇴 불가(모달에 "최대 N명" 표시). 남은 선발 자리는 ⑤ 규칙으로 빈 슬롯만 다시 채운다.
- 다크 에메랄드 톤, 본문 4.5:1 미달 0(그라디언트 버튼 제외 실측).

### ⑨ 경제 긴축 + 은퇴 금화 삭제 (`js/game.js`)
- `INCOME_K = 0.65` · `cash(v)` — 경기 수입(기본·승리 수당·스폰서·중계·매치데이), 시즌 상금, 승격 보너스, FA컵/대륙/클럽 월드컵 상금을 **×0.65**. 주급·회복·영입 비용은 그대로.
- 실측(12라운드): 평균 보상 1,247 · 주급 1,001 · **순수익 +295/라운드** — 파산 0, 큰 적자 없음.
- **은퇴·고별전 금화 삭제** — 은퇴 선물 `money: 0`, 고별전 경기 수입 0. 은퇴 보상은 명예의 전당 헌액 · 팬 +200 · 명성 +8(고별전은 팬 +300 · 명성 +20)만. 모달 문구에서도 "금화 8,000/15,000" 문구를 지웠다.

### ⑩⑪ 하루 3회 보상형 광고 — 금화 1,500 / 컨디션 +20 (`js/iap.js` · `js/game.js` · `css/style.css`)
- `REWARD_DEFS = { gold: 1,500, cond: +20 }`, 각각 **하루 3회**(로컬 날짜 `YYYY-MM-DD`, 자정 자동 초기화). `AD_ON`(자동 전면 광고)은 **계속 꺼져 있고**, 유저가 누르는 보상형만 돈다.
- Android 래퍼: `AndroidAds.showRewarded(kind)` → 래퍼가 `window.__DS_REWARD_CB(true/false)`. 일반 웹/테스트: **5초 카운트다운 테스트 광고 모달** — 5초 전에 닫으면 미지급, 5초 뒤 [보상 받기]로 지급.
- 진입: **상단 금화 칩**(📺 표식, 남은 횟수 있을 때) → `광고 보고 지원금 · 하루 3회` 시트. 컨디션은 로비 회복 줄 옆 `📺 광고 회복 +20 (n/3)` · 컨디션 모달 버튼.
- 3회 소진 시 버튼 비활성 + 안내, 날짜가 바뀌면 3/3으로 리셋.

### 검증 (`scripts/v98_check.py`)
`ver` 13 · `foul` 12 · `fk` 18 · `sub` 9 · `cond` 8 · `lineup` 8 · `tac` 6 · `rate` 11 · `retire` 16 · `econ` 11 · `ad` 16 · `balance` 5 · `shots` 1 · `regress` 3 · `live` 13 — **합계 137(+live 13)**.
- `foul` — 10경기 평균 **8.8회** · 사유 7종 · 사유 합계 = 반칙 수 · 카드 ≤ 반칙 · 배너/상황줄/중계에 같은 사유 · 박스 안 백태클 0 · 뒤에서 백태클 84/200.
- `fk` — 11개 거리 분기(direct/cross/short) + 실행 계측 + 크로스가 박스로 올라가 공중 경합 · 직접 프리킥 plan 유지.
- `sub` — 32경기 A/B(같은 시드·홈팀 스탯만 ±30) + 같은 자리 미세 측정 — 5종 모두 고스탯 우위(위 표).
- `cond` — 밴드·순서(승<무<패) + 실경기 결과서 cond 일치 + 결과서 '컨디션' 줄.
- `lineup` — 방출 후 남은 선발 10/10 유지·바뀐 슬롯 1 · 4-4-2→4-3-3 선발 11명 전원 유지 · [자동 배치]만 재구성.
- `tac` — 저장된 4항목·슬라이더 3개가 킥오프·하프타임에 그대로, 경기 중 변경은 엔진+세이브 동시.
- `rate` — DF/MF 7.0+ 0·0 → 16·12, 무실점 GK 6.6+(승리 6.9+), 무실점 수비수 7.0+, MOM에 GK/DF/MF 포함(GK5·DF2·MF2·FW1).
- `retire` — 비서실 줄→모달·원클릭·일괄·11명 가드·금화 0·선발 유지·다크 대비.
- `econ` — ×0.65·상금 12,400→8,100·12라운드 순수익 +295(보상 1,247·주급 1,001)·파산 0·은퇴/고별전 금화 0.
- `ad` — 3/3 시작·5초 전 중단 미지급·3회 +1,500·소진 잠금·컨디션 50→70·날짜 리셋·전면 광고 꺼짐.
- `balance` — **32경기 1.41골 · 반칙 7.09 · 카드 1.75 · `__DS_ERRS 0`**.
- 회귀 — `v97c_check end 15/15 · goal 14/14` · `v97b_check 76/76` · `v97_check pitch 14/14`.
  - v97c `goal` 의 '실경기 슛 표본 ≥ 60'은 반칙 증가로 6경기 54~58로 내려와 **≥48**로 재정합, 강제 '실제 골'은 수비 블록에 걸릴 수 있어 **2회까지 재시도**(판정 로직은 그대로).

### 남은 것
- ⑩ 금화 광고 3회(4,500/일)는 ⑨ 긴축(순수익 274/라운드)보다 큰 유입이다 — 호진님이 직접 요청한 수치(1,500~2,000 × 3)로 넣었으니, 실제 운영에서 경제가 풀리면 `REWARD_DEFS.gold.amount` 한 줄로 조절한다.
- 반칙이 늘어 슛 표본이 경기당 10 → 9로 내려왔다(득점은 1.41로 유지). 반칙 빈도(`foulDuel`)를 더 올리면 득점이 먼저 떨어질 수 있다.

---

## 2-74. v99 — 공 멈춤 자동 탈출 · 전술 발동 시 사이드바 잘림 · 이적시장 밀당 협상 · 사기 수치 · 유소년 레전드 인플레 · xG맵 좌표 (`?v=99&b=110`, 2026-12-06)

호진님 지시서 4건 + 라이브 실플레이 제보 2건 = **6건**. 새 컨텐츠 없이 실플레이 불편만 고친 패치다.

### ① 공 보유자 데드락 안전장치 (`js/match.js`)
- 호진님: *"공 들고 멈춰서 아무것도 안 하는 장면"* — 오픈 플레이에서 **공과 보유자가 2.6초 이상 같은 자리에 머물면** 탈출한다.
- 탈출 순서: 골키퍼·3번째 반복 → 골문 방향 클리어링 / 앞선 동료가 있으면 **전진 패스**(`forwardTarget` + `kickPass('longkick')`) / 아니면 **전진 드리블**(골문 방향 목표 재설정).
- 루즈볼 정체: 최근접 선수에게 실제 속도(7~14)로 굴려 주고, **2번째부터는 그 선수가 바로 회수**(`giveBall`).
- 발동하지 않는 상태: 하프타임·일시정지(`step` 자체가 돌지 않음) · 킥오프 세리머니 · 컷인 · 골 세리머니 · 세트피스(`phase`가 다름) · `wasteT`(시간 끌기)·`driveT`(치고 들어가기).
- 세트피스 안전망: 시계가 1.2초 넘게 지났는데도 차지 않으면 `executeSetpiece`로 한 번 더 민다(PK 직접 차기는 사용자 입력 대기라 제외).
- 계측: `M.v99().stuck = { fired, spFired, log[40] }` + `console.warn('[v99] 데드락 탈출 #n — 이름 x,y')`. `M.qaV99Stuck(0)`으로 A/B 끄기, `M.qaV99Reset()`.
- **실측(844×390 · 8경기+3경기)**: 안전장치 끔 **0회**, 켬 평균 **0.7~1회/경기**(대부분 코너 부근 루즈볼 정체). 슛 원점 분포는 끔/켬 거의 동일(평균 거리 21.4 vs 19.7 · 18.9~28 구간 59% vs 56%) — 플레이를 왜곡하지 않는다.
- 골 밸런스: 켬 누적 **24경기 1.71골/경기**, 끔 22경기 1.09 — 표본이 작아(SE≈0.45) 유의차로 보기 어렵고, **양쪽 합산 46경기 1.41골**로 v98 32경기 1.41과 같다.

### ② '전술 발동' 칩이 떠도 우측 [지시]·[선수 교체]가 밀리지 않게 (`js/game.js` · `css/style.css`)
- 844×390 실측(수정 전): 하프스페이스 침투(보라) 1장 → 모멘텀 카드 30→52px · 사이드바 10px 넘침 / 2장 → 74px · **31px 넘침**(선수 교체 364~394로 화면 밖) / 4장 → 96px · **53px 넘침**(386~416).
- 수정: ① 낮은 가로(≤470px)에서 발동 칩을 **한 줄 고정 + `+N`**(전체 목록은 피치 우상단 `⚡ 전술 발동` 스트립이 그대로 보여 준다) ② 손패 영역이 남는 높이를 정확히 받게 `flex` 정리 ③ **미션 카드 설명 한 줄(.mm-hint)을 접어** 그 높이를 버튼 자리로 돌린다.
- 실측(수정 후): 칩 0·1·2·3·4장 모두 **넘침 0** · 지시 스트립 301~331 · 선수 교체 333~363 **고정**(화면 390px 안).
- 같은 화면의 `광고 지원금` 시트 하단 `0` 잔여 텍스트: `adSheet()`의 `'...' + +` 오타(단항 `+`가 문자열을 0으로) → 삭제.

### ③ 이적시장·감독실 영입 밀당 협상 (`js/game.js` · `css/style.css`)
- `negoStart(kind,id)` → **제안 → 역제안 → (재역제안) → 도장** 3단계 시트.
- 튕김 횟수: **금·레전드 등급 또는 OVR 82+ = 2회, 그 밖 = 1회** — 이적료/계약금 **+10~20%** 역제안, 사유 문구는 '구단이 이 금액으론 안 됩니다' · '선수가 구단 비전을 고민' · '타 구단이 더 높은 금액 제시' · '에이전트가 버틴다'(감독은 계약 기간·대우/비전/타 구단).
- 버튼은 `영입 제안` / `재제안 · 금액` / `도장 찍고 영입 확정` + `취소`. 390 높이 한 화면에 들어오게 버튼을 한 줄로 두고 여백을 조였다(시트 body 스크롤 0).
- **연타·이중 차감 방지**: `negoBusy` + 단계 확인 + 실행 직전 매물/감독 재확인(`S.transfer.listings`·`S.managers`) → 두 번 눌러도 1회만 차감(실측: 스탬프 2연타 후 자금 -5,700 한 번, 선수 18명).
- 자금 부족: 버튼 잠금 + `자금이 N원 모자랍니다` 안내.
- 기존 경로·세이브 호환: 확정 이적료를 `L.fee`에 되돌려 넣고 기존 `doSignListing`으로 마무리(세이브 구조 변경 0). 선수단 정원 18/18이면 기존 방출 시트 → 방출 뒤 협상으로 이어진다.
- 실측: 선수 OVR 54(동) 4,300→4,800(+12%) → 도장 → 영입 완료 · 자금 64,000→58,300 · 매물 8→7 / 레전드 감독 14,000→16,200→19,400(2회) → 선임 확정 · 자금 57,600→38,200.

### ④ 팀 분위기 카드에 실제 사기 수치 (`js/game.js` · `css/style.css`)
- 마이팀 `팀 분위기` 카드와 클럽 > 구단 `라커룸 분위기 · 성향` 카드(같은 `moodHTML`)에 합산 점수 옆 **`사기 NN`** 칩, 아래 줄에 **`결정력 ×1.xxx (사기 NN 기준)`**.
- 하드코딩 0 — `S.morale`과 `DS.teamMood(S.morale,S.form)` 계산값을 그대로 읽는다. 검증 훅 `DS.game.qa.mood()`.
- 실측: 사기 66 · 분위기 69 · **×1.005** → 응원단 파티(사기 +12) 실제 클릭 → 사기 78 · 분위기 81 · **×1.026** (마이팀·클럽 두 화면 모두 갱신).

### ⑤ 유소년 레전드 등급 인플레이션 (`js/game.js`)
- 호진님 제보: *"한 시즌 돌면 레전드 다 챙김"* — `applyYouthBonus`가 `pot + bonus`를 94까지 올린 뒤 `youthRarityForPot`으로 등급을 다시 매겨, 금 85~88이 89+로 승격됐다.
- 수정: 보너스는 **추첨 원본 등급의 구간 상한 안에서만**(은 ≤84 · 금 ≤88 · 원더키드 ≤92). 레전드는 기본 추첨 5%(잠재 89~92)에서만.
- 실측(인테이크 400회 · `DS.game.qa.youthIntake(n, bonus)`): 레전드가 수정 전 규칙이면 **+4에서 34.5% · +8에서 76.5% · +12에서 100%**, 수정 후 **4.5% · 4.75% · 5.0%**(보너스 최대에서도 불변). 잠재 평균은 83.3 → 85.6으로 보너스만큼 오른다(구간 안에서).

### ⑥ 슈팅 xG맵 좌표 (`js/game.js` · `js/match.js`)
- 원인: v97에서 피치가 120 → **154**(`WORLD_H`)로 길어졌는데 결과서 미니맵 `drawMiniPitch`만 120 기준(`clamp(wy,0,120)/120`)으로 남아, **y>120인 슛(상대 골문 쪽 = 원정 슛)이 전부 120으로 잘려 왼쪽 골라인 한 줄에 겹쳐** 찍혔다. 사용자 캡처의 빨강 세로줄이 이것.
- 수정: `M.geom()`(월드 154 · 박스 18.9×K · boxX 20.35~79.65 · 6야드 · 센터서클 13.46 · 골문 반폭 7.6)을 그대로 써서 중앙선(77)·박스·6야드·골문·센터서클을 그린다.
- 실측(6경기 71슛): **원정 슛 28개 중 27개가 y>120** — 수정 전에는 이 27개가 모두 같은 x(골라인)에 찍혔다. 실제 원점 분포는 평균 거리 19.6(120월드 기준)·중앙값 20.7, 6야드 안 1.4% · 박스 16.9% · 박스 경계 19.7% · 18.9~28 59.2% → **플레이가 골문 앞에 몰려 있던 게 아니라 표시 버그**였다. 슛 판단 로직은 건드리지 않았다.

### 검증
- 로컬 `python3 -m http.server` + playwright(844×390 · 390×844) — `__DS_ERRS 0`, 콘솔 pageerror 0.
- 캡처: `/workspace/browser/v99-FINAL-*.png`(광고 시트 · 이적시장 · 협상 3단계 · 사기(클럽/마이팀) · 경기 사이드바(칩 2·3장) · 결과서 xG맵).
- 남은 위험: 골 밸런스는 표본(46경기 합산 1.41)으로만 확인했다 — 실플레이에서 체감 득점이 크게 다르면 `stuckGuard` 임계(2.6초)보다 슈팅 판단 쪽을 먼저 본다.

---

## 2-75. v100 — 시안 A BGM 3테마 · 플로팅 2.5D 독 · 2.5D 엠블럼 9종 · 유소년 성장 완화 · 대표팀 차출 순환 · 빅클럽 오퍼 현실화 (`?v=100&b=111`, 2026-12-07)

브리프(지시서) 7건 통합 — 이전 버전에서 이미 들어간 4건(데드락·전술바·밀당·사기)은 회귀로 확인하고, 새로 만든 것은 비주얼·오디오 3종 + 밸런스 3건이다.

### ① 시안 A BGM 엔진 (`js/bgm.js` 전면 교체)
- `tmp/bgm-preview/engine.js`(사용자가 귀로 골라 승인한 시안 A 프로토타입)를 라이브 엔진으로 이식. 그래프·스텝 함수를 그대로 옮겨 **미리듣기와 같은 소리**가 나온다(오프라인 렌더 실측: 피크 0.865~0.878 · 클리핑 0 · 라우드니스 lobby −16.4 / match −13.7 / bigmatch −15.2 LUFS).
- 테마 3종 — `lobby`(F장조 100BPM 12마디: 인트로 2 · 그루브 6 · 브레이크다운 3 · 턴어라운드 1), `match`(A단조 132BPM 16마디: 도입 2 · 빌드 2 · 벌스 4 · 후렴 4 · 클라이맥스 4), `bigmatch`(D단조 136BPM 16마디 오케스트라·브라스 앤섬 — 팀파니·호른 지속음·하프 아르페지오).
- 시안 A 요소 — 사이드체인 펌핑(킥마다 `setTargetAtTime`으로 pumpA 0.58·pumpB 0.45 숙임 → 0.1초 복귀), LFO 비브라토(리드 5.3Hz/11센트 · 브라스 5.6/7 · 스트링 5.4/6 · 패드 0.21Hz 코러스), 브라스 4겹(±10센트 · 340→2950Hz 어택 스웰 · HPF 90)·스트링 5겹(HPF 190), 스타디움 클랩(노이즈 4연타 · 1.1kHz 밴드패스)·심벌 크래시(1.9초)·탐 필인·팀파니·리스너(상승 노이즈), 마스터 체인 — 톤 LP → 로우셸프 −3.5dB@95Hz → HP 62Hz → −2.6dB@210Hz → +4~6dB@1.1kHz → +3.2dB@2.6kHz → 컴프(3.2:1) → **리미터(−3.5dB · 20:1)** → 마스터. 벨로시티 휴머나이즈(스텝마다 0.93~1.05배).
- **클라이맥스 레이어** — `BGM.setIntensity('climax')`면 16분 하이햇·클랩·브라스 옥타브 겹침이 켜지고(`hot = (inten || bar>=12) && !half`), `'normal'`로 돌리면 다음 마디부터 원래 편성(체인 재생성 없음 = 끊김 0). `js/match.js`의 `bgmClimaxTick()`이 **후반 80분 이후 또는 74분 이후 1점차 접전**을 판정해 자동 토글 — `step()` 안에서 16프레임마다 봐서 qaStep·qaSim 하네스에서도 같은 규칙이 먹는다.
- **빅매치 연동** — `bigMatchInfo(kind, prep)`가 FA컵 결승(cupRound 마지막)·대륙 결승·클럽 월드컵 결승·리그 최종전(`S.round >= fixtures.length-1`)·숙적 더비(`prep.isRival`)·올스타전(`hof`)·고별전(`farewell`)을 `{big, why}`로 판정해 cfg.v100에 실어 보내고, `M.start`가 `'bigmatch'`/`'match'`를 고른다. 경기 종료·나가기·로비 복귀 시 `setIntensity('normal')`로 반드시 되돌린다.
- 기존 계약 유지 — `setHalf`(하프타임 필터 다운 + 편성 얇게), 효과음 덕킹(`duck`), 음소거(`dot-soccer-mute` ↔ SND 마스터), 탭 백그라운드 일시정지/복귀, 오디오 컨텍스트는 match.js SND 것을 빌려 씀(중복 생성 0). QA 훅 — `DS.Bgm.state()/meter()/score()/v100()/qaChain()`.

### ② 왼쪽 플로팅 2.5D 독 + 탭 아이콘 5종 (`index.html` · `css/style.css`)
- 아이콘 원본(`nav-mockups/icons/icon_{home,smatch,squad,club,shop}.png` 1254×1254)을 128×128 WebP로 최적화 → `assets/ui/tab-*.webp`(3.5~5.3KB ×5).
- `#tabbar` 버튼의 SVG를 `<img class="tb-ico">`로 교체하고, v68 레일 위에 **v100 플로팅 독**을 얹는다(CSS 파일 끝에서 승리) — `left 5px · top 47px(상단 바 42px 아래) · width 68px` · 둥근 반투명 글래스 패널 + 골드 테두리 · 선택 탭 골드 링(`inset 0 0 0 1.5px`) + 글로우(`0 0 16px`) + 아이콘 확대(`scale 1.05`).
- `main { margin-left: 84px }` — 독 오른쪽 여백. 844×390·740×360 실측 **독 ∩ 카드 겹침 0**, 740×360에서는 아이콘 30px로 조여 세로 308px 안에 수납. `body.in-match .tabbar { display: none }` 규칙은 그대로(경기 화면에서는 숨김).

### ③ 2.5D 구단 엠블럼 9종 (`js/data.js` · 전 화면)
- 원본(`emblem_{flame,star,bolt,crown,ball,wave,claw,moon,laurel}.png` 1254×1254)을 128×128 WebP로 최적화 → `assets/emblems/em-*.webp`(2.4~5.1KB ×9).
- `DS.Art.drawEmblem`이 이미지 로드 완료분을 **둥근 타일(반경 24%)로 잘라** 그리고, 유니폼 색 `trim` 외곽 테두리 + `shirt` 글로우(shadowBlur) + 진한 안쪽 라인으로 마무리. 로드 전엔 기존 벡터 방패를 그대로 그리는 **폴백** 유지(오프라인·구형 브라우저 안전), 전체 로드가 끝나면 `embRepaint()`가 화면의 `canvas[data-emblem]`을 전부 다시 칠한다(오프스크린·미리보기 호환).
- 적용 화면 — 로비 상단 바 · 매치업 카드 · 창단식 미리보기/선택 패드 · 클럽>구단 꾸미기 · 순위표 · 경기 중 스코어보드 · 결과서 · PvP 등 (기존 `data-emblem` 캔버스 전부 — 개별 화면 수정 0).

### ④ 유소년 레벨 폭주 완화 (`js/data.js`)
- `DS.YOUTH_EXP_MULT` **2.2 → 1.38**. 16세 유망주가 한 시즌(38R)에 Lv.9까지 치솟던 폭주를 막고 Lv.2~3 정도의 자연 성장으로(하네스 실측: 38경기 → Lv.2). 레벨 요구치(4700+2150L)·감독 youthMult(최대 +30%)·'21세까지' 규칙은 그대로.
- 표기 정합 — `유소년 ×1.38 (21세까지)` · `유망주 ×1.4` 등 문구는 전부 `DS.YOUTH_EXP_MULT`를 읽어 실제 값과 일치. 하드코딩 폴백(`e.youthMult || 2.2`)도 `|| DS.YOUTH_EXP_MULT`로 교체.

### ⑤ 대표팀 차출 순환 (`js/game.js`)
- 문제: v78~v99는 매 4라운드마다 `storyAce()`(팀 최고 OVR)를 그대로 불러 같은 에이스가 매년 괴물이 됨.
- 해결: **시즌당 1인 1회**(`natState().ids`에 차출 명단 기록 — 사양해도 기록) + **포지션 그룹 순환**(FW→MF→DF→GK `NAT_ROT`) + 그룹 안에서는 폼·OVR 순(`natAce()`). 빅클럽 오퍼는 종전대로 팀 최고 선수를 노린다.

### ⑥ 타구단 스카웃 제의 시장가 현실화 (`js/game.js`)
- 빅클럽 오퍼 이적료 `DS.marketValue(p) × 2.2` → **`offerFeeOf(p)` = 시장가 ×1.05~1.14**(선수 id·시즌 고정 난수 — 새로고침해도 같은 값), 백원 단위 반올림이 **+15%를 넘지 않게 상한 클램프**·+5% 밑으로 내려가지 않게 하한 클램프. `v78MaybeStory`·`storyModal`·`storyResolve`·`forceStory` 훅 4곳 전부 교체(×2.2 잔재 0).

### 검증 (`scripts/v100_check.py` — 60/60 PASS)
- `ver` 8 · `bgm` 11(3테마 실출력 RMS 0.058~0.099 · 클라이맥스 토글·실출력 · 하프타임 · 덕킹 · 음소거 · 스텝 예외 0) · `dock` 7(독 좌표 [5,47,68] · 아이콘 5종 로드 · 여백 84px · 겹침 0 · 740×360) · `emb` 4(9종 로드 · topbar 픽셀 · 로비 캔버스 · 폴백) · `youth` 6(배율 1.38 · 문구 일치 · 38경기 Lv.2) · `nat` 2(1인 1회 순환 — 12회 연속 중복 0) · `offer` 2(배율 1.05~1.15 · 10선수 샘플) · `big` 7(결승·최종전·더비·올스타전 → bigmatch · 32강·일반 → match) · `match` 8(실제 킥오프 · 클라이맥스 자동 78분 · 90분 완주 · stuck 계측 · 빅매치/일반 테마 전환) · `regress` 4(사기 표시 · 21세 문구 · 90분 완주 · `__DS_ERRS 0`).
- 밸런스 샘플(동등 전력 62v62 · 6경기) 합계 9골 = 평균 1.83(v98 하네스 1.41~1.56 대비 표본 노이즈 범위, 엔진 판정 로직은 건드리지 않음).
- 캡처: `preview/v100/`(로비·플로팅독·엠블럼 · 클럽 · 이적시장 · 경기 중 사이드바 · 창단식 엠블럼 선택).
- 라이브: 커밋 `05834ff` push → Pages **built** → `scripts/v100_check.py live` **16/16 PASS**(md5 10/10 · `__DS_ERRS 0` · 엠블럼 9종 · 킥오프 진입 · 90분 완주 · 클라이맥스 자동 78분 · 공 멈춤 0).

---

## v104 — 테스트 기간 세이브 정리 (2026-12-07)

호진님 지시: **"지금 깃헙 들어가서 1시즌 이상은 내비두고 나머지 세이브파일 날려"**

### 왜 '부팅 게이트'인가
이 게임은 로그인·서버가 없는 정적 웹게임이라 세이브가 **각 유저 폰의 `localStorage`** 에만 있다(`dot-soccer-v3-save`, 슬롯 2~5는 `dot-soccer-v3-slot-N`). 서버에서 지울 대상이 없으므로, 게임이 켜질 때(`boot()` → `load()`) 세이브를 읽어 판정하고 **기준 미달이면 그 자리에서 지우고 새 게임으로 시작**하는 코드로 구현했다. `saveFormat` 이 없는 세이브만 검사하므로 이번 한 번만 돌고, 다음 패치부터는 아무도 지우지 않는다.

### 판정 (js/game.js `wipeKeep()` · `wipeCheck()`)
| 세이브 | 결과 |
| --- | --- |
| `saveFormat` 있음 | 검사 안 함(`kept-format`) |
| `season > 1` | 유지 + `saveFormat = 2` |
| `seasonOver` truthy | 유지 + `saveFormat = 2` |
| `round >= 38` | 유지 + `saveFormat = 2` |
| 그 밖(시즌1 진행 중 · 시작 직후) | **`removeItem(slotKeyOf(ACTIVE_SLOT))` → `return null`** (새 게임 · 창단식) |

- 검사 대상은 **지금 플레이 중인 슬롯 하나**뿐이다(슬롯 2~5의 다른 세이브 파일은 이번 범위 밖 — 손대지 않음).
- `save()` 는 `S.saveFormat` 이 없으면 2를 찍는다 → **새 게임 세이브가 다음 부팅에 재검사되지 않는다.**
- QA 훅: `DS.game.v104.verdict(o)` · `check(o)` · `format()` · `wiped()` · `noticeOpen()`.

### 1회 안내 (js/game.js `wipNoticeOpen()` · css/style.css `.wip-*`)
- 삭제가 일어나면 `globalThis.__DS_WIPED = 1`. 로비 첫 진입에서 `#modal` 시트 한 장 + **확인 버튼 1개**.
- 문구: *"테스트 기간 개편으로 처음부터 시작합니다 — 새로워진 창단식으로 구단을 다시 만들어 보세요!"* / 보조줄 *"1시즌 이상 진행한 구단의 세이브는 그대로 이어집니다."*
- 확인 → `closeModal()` · `__DS_WIPED = 0` → `secTutMaybeStart()` 재호출로 **창단식 3단계**가 바로 이어진다(안내는 이 한 번뿐).
- 다크 에메랄드 시트 톤 유지: 라임 태그 + 크림 제목 + 크림 본문(#eaf6dd) + 라임 `btn primary wide`.

### 검증 — `scripts/v104_check.py` **48/48 PASS**
| # | 케이스 | 실측 |
| --- | --- | --- |
| A | 시즌1 · 3R · 3경기(구세대) | `removeItem('dot-soccer-v3-save')` 호출 · `__DS_WIPED 1` · 안내 표시 · 새 게임 **시즌1 · 0R · 0경기** · `saveFormat 2` · 창단식 1단계 |
| A2 | 시즌1 · 20R · 20경기(경계) | **삭제** — 시즌1 진행 중은 38R 이전이면 모두 대상 |
| B | 시즌1 · 38R · `seasonOver` | 유지 · `saveFormat 2` · 라운드 38 그대로 · 안내 없음 |
| C | 시즌3 · 12R | 유지 · `saveFormat 2` |
| D | 세이브 없음(신규) | 정리·안내 없음 · `saveFormat 2` · 창단식 1단계 |
| rule | 판정 매트릭스 10종 | 10/10 (`round 37 → wiped` · `round 38 → kept` · `seasonOver → kept` · `season '2' → kept` 등) |
| flow | 삭제 → 안내 → 확인 → 창단식 → 재부팅 | 확인 → `step club` · `__DS_WIPED 0` · 재부팅 시 **재삭제 없음** · `saveFormat 2` 유지 |
| UI | 844×390 | 안내 카드 **640×183 · top 103** 잘림 0 |
| UI | 390×844 | 세로는 회전 안내(z 300)가 위 — 안내 카드는 그 아래에 열려 있고, 회전 안내를 걷고 잰 폭 **390×203 · top 320** 잘림 0 |

- 전 케이스 **콘솔 오류 0** · 추가 스모크: 창단 건너뛰기 → 오프닝 4컷 → 킥오프 → `skipToEnd` **90분 완주(1경기 승 · round 1)** · 오류 0.
- 캡처: `preview/v104/v104-notice-844x390.png` · `v104-after-ok-founding-844x390.png` · `v104-A-wiped-844x390.png` · `v104-notice-390x844.png` · `v104-portrait-390x844-rotate.png`.

### 남은 위험
- 기준을 더 풀고 싶으면 `wipeKeep()` 의 `Number(d.round) >= 38` 한 곳만 바꾸면 된다(예: 20R 이상 유지 → `>= 19`). 이미 검사가 끝난 세이브는 `saveFormat` 이 찍혀 있어 **나중에 기준을 바꿔도 다시 정리되지 않는다**(필요하면 `saveFormat` 을 지우고 재배포).
- 2026-12-08: QA 스크린샷 보관 폴더(preview/, report/evidence/)를 Pages 용량 확보를 위해 저장소에서 제거. 캡처는 로컬에만 보관.

---

## v113 — 하프타임 팀 토크 + 주간 디비전(로컬) + 사용자 지적 7건 (`?v=113&b=128`, 2026-12-08)

> **다른 AI 작업자에게:** 이 문서에서 **v105~v112 는 다른 작업자가 이미 썼다.** 다음 작업은 **v114** 로 이어서 쓸 것.
> (버전 숫자·`?v=`·`?b=`·`sw.js` 캐시 이름·title/description 표기까지 함께 올린다.)

### A. 하프타임 팀 토크 (전반 종료 1회 · 경기당 1회 · 스킵 가능)
- 트리거: 엔진의 전반 종료(`match.js` `M.halftime = true`) → `cfg.onHalftime` → **시트 1장**(`#modal .sheet.wk-talk-sheet`) → 고르거나 `[그냥 후반 시작]` → 기존 v28 수석코치 추천서/교체창 → 후반 킥오프.
- **자동 진행(자동 개입 ON)·이미 고른 경기**는 시트를 띄우지 않고 기본값(효과 없음)으로 통과한다. 스킵도 효과 없음.
- 선택지·수치(단일 출처 = `js/v113.js` `DS.V113.TALK`):

| 선택지 | 화면 표기 | 엔진 적용(기존 보정치에 곱·합) |
| --- | --- | --- |
| `fire` 정신 차려, 아직 안 끝났어 | 팀 사기 +6 · 집중력 +4 · 후반 15분 | 후반 45~60′ 홈 패스 오차 ×0.96 · 마무리(슛 시도) ×1.04 |
| `pace` 우리 페이스 그대로 가자 | 실수 확률 감소 · 사기 +2 · 후반 15분 | 후반 45~60′ 패스 오차 ×0.95 · 마무리 ×1.01 |
| `push` 더 밀어붙여 | 후반 공격 성향 ↑ · 체력 소모 +5% · 후반 전체 | 후반 45~90′ 슛 시도 ×1.08 · 압박 +9 · 체력 소모 ×1.05 |

- 효과는 `match.js` 의 **기존 talk 훅 4곳**(패스 오차·슛 시도·압박·체력 소모)에만 가산/곱으로 들어간다 → MOMENTUM 카드·터치라인 지시·성향 시너지와 충돌하지 않는다.
- `fire`/`pace` 의 "사기 +6/+2 · 집중력 +4" 는 엔진에 사기 변수가 없어(v106 팀 사기 삭제) **마무리 계수 / 패스 오차 계수**로 옮겨 적었다(표의 `shotK`·`errK`).
- v40 의 옛 선택지(격려·전술 다그치기·침착 유지)와 고정값(0.80/1.10/1.07)은 **표로 대체**했다. 교체창·추천서에는 고른 한마디가 **칩으로만** 남는다(중복 선택 없음).

### B. 주간 디비전 (서버 0원 · 기기 로컬)
- 상태는 **`S.wkdiv` 하나**에만 담는다. ⚠ `S.division` 은 **1·2부 리그 번호(숫자)** 라 절대 쓰지 않는다.
- 리셋: 매주 **월요일 00:00 기기 로컬**. `weekStart()` 로 이번 주 월요일 00:00 을 구해 `start` 와 비교, 넘었으면 `settleWeek()` → 정산 1장 → 새 주.
- 승점: 리그 경기만(승 +3 · 무 +1 · 패 0). 컵·국대·S매치·PvP 는 `finishMatch` 의 `if (kind === 'league')` 분기에서만 부르므로 집계되지 않는다.
- 티어: 브론즈 0~14 · 실버 15~34 · 골드 35~59 · 챔피언스 60+.
- 주간 미션 3종(각 1회 수령, 주간 리셋):

| 미션 | 목표 | 보상 |
| --- | --- | --- |
| 리그 3승 | 3 | 금화 500 |
| 리그 5골 | 5 | 금화 300 |
| 리그 무실점 1경기 | 1 | 훈련 교본 📘 1 (`addItems`, 기존 재료) |

- 정산(지난주 최종 티어): 브론즈 0 · 실버 200 · 골드 500 · 챔피언스 1,000 금화. 시트에는 지난주 티어·승점·전적·미션 달성 수·받은 보상 합계가 1회 뜬다.
- UI: 로비 첫 줄 `🏅 <티어> 이번 주 승점 n 남은 시간 n일 n시간` (탭 → 상세 시트: 티어 사다리 · 이번 주 전적 · 미션 3줄 + [수령]). 1분 타이머(`wkTick`)가 남은 시간만 갱신하고, 주가 넘으면 자동 정산.
- 세이브 호환: `S.wkdiv` 가 없는 옛 세이브는 `DS.V113.ensure()` 가 기본값으로 채운다. **`saveFormat`(2) 은 그대로**, 세이브 삭제·이주 없음.

### C. 같이 고친 사용자 지적 7건
| # | 지적 | 수정 |
| --- | --- | --- |
| ① | 교체창 체력이 경기 전 값(68분에 100) | `liveSquadAvg()` 로 **엔진의 경기 중 선발 11명 평균** 표시 · 라벨 `선발 평균 체력(경기 중)` · 추천서와 같은 값 |
| ② | 30px 이하 터치 타깃 | 로비 보조 버튼 21→**40px**(간격 6px) · 경기 `[지시]`+`[선수 교체]`를 한 줄로 묶어 둘 다 **40px** · 가로 상단 바 36→44px, 칩 22→**40px**, 탭 레일 top 41→49px |
| ③ | 타이틀 우상단 겹침 | 언어 버튼·캡션 묶음을 **검은망고 배지 아래 줄**로 내리고 폭을 배지 폭에 맞춤(`titleLayout`) — 844×390·390×844 모두 겹침 0 |
| ④ | 킥오프 모멘텀 19/100 | `v44BaseMomentum()` 18 → **40** (첫 카드까지 걸리는 시간만 짧아짐) |
| ⑤ | 거절/역제안이 토스트로 사라짐 | `S.transfer.negLog` 에 직전 결과를 남겨 **매물 카드 안**에 `협상 거절 · 상대 요구 3,600 · 남은 협상 2회` / `협상 성공 · 상대 요구 x → y` 줄 표시 |
| ⑥ | 전체+사선 뷰 좌우 여백 | 전체뷰에서만 사선 눌림 0.80 → **0.54**(`ISO.fullTilt`) → 피치가 캔버스 폭의 **63% → 88.5%** 사용(중계뷰는 0.80 그대로) |
| ⑦ | 교체 표기 혼재 | 추천서 헤더도 `남은 교체 n/5회` 로 통일 |

### 검증 (2026-12-08, Playwright Chromium 844×390 · 390×844)
- `scripts/v113_check.py` **한국어 111/111**(대비 검사 10개 포함) · 6개 언어 각 5항목 **30/30** → 합계 **141/141** (로컬·라이브 동일)
- 회귀: `v112_check.py` **80/80**(직전 빌드 v112) · v113 빌드에서는 **78/80**(실패 2건은 `?v=112&b=127`·`sw` 캐시 이름을 그대로 못박은 버전 문자열 검사뿐) · `v111_check.py` 23/23 · `v110_check.py` 75/75 (직전 빌드·v113 빌드 모두 통과)
- 정적: `scripts/_v113_static.py` **17/17** — 리그 분기에서만 집계 · `S.division` 불변 · `iap.js` `IAP_PUBLIC=false` 유지 · `SAVE_FORMAT=2` 유지 · 옛 talk 고정값 제거 · 변경 파일 범위
- 실측: 로비 세로 스크롤 0(비서 배너 있는 상태 포함) · 배지 40px · 로비 보조 버튼 40px · 경기 버튼 40px(사이드바 334px 안, 잘림 0) · 상단 바 칩 40px · 타이틀 겹침 0 · 전체뷰 사선 사용폭 88.5% · 68분 교체창 값 = 추천서 값(57) ≠ 라커룸 100
- 캡처: `work/dot-soccer-v99/browser/v113/` (하프타임 시트·로비 배지·상세·정산·언어별·터치 타깃·사선·협상·타이틀)

### v113 재배포(cache -2) — 모달 대비 사고 수정
- 첫 배포에서 하프타임 시트 선택지 1·3 과 미션 행 글자가 **흰 배경 + 흰 글씨**로 보이지 않았다.
  원인: `#modal .sheet` 가 v94c 에서 `--ink: #eaf6dd`(밝은 색)로 변수를 뒤집는데, v113 카드는 `background:#fff` + `var(--ink)` 조합이었다.
- 수정: v113 카드(팀 토크·미션·티어 사다리·정산 행)를 **다크 카드 + 밝은 글자**(#ffffff/#cfe6b8/#f2fbdf)로 바꾸고,
  미션 [수령] 버튼은 `#modal .sheet .wk-claim` 으로 특이도를 올려 비활성 상태도 읽히게 했다.
- 실측 대비(WCAG, computed color vs 합성 배경): 팀 토크 제목 19.0:1 · 효과 14.2:1 · 미션 이름 8.2:1 · 미션 보조 6.1:1 · 티어 사다리 7.1:1 · 정산 9.4~12.7:1 (전부 4.5:1 이상).
- `scripts/v113_check.py` 에 `대비 4.5:1 이상` 검사 10개를 추가해 회귀를 막는다. `scripts/_probe_contrast.py` 로 수치를 바로 볼 수 있다.
- `sw.js` 캐시는 `dot-soccer-v113-20261208-2` 로 올렸다(캐시 갱신용. `?v=113&b=128` 은 유지).

### 남은 위험 / 다음 사람이 볼 곳
- 주 경계는 **기기 시계** 기준이다. 시계를 크게 되돌리면 `ensure()` 가 `start` 를 이번 주 월요일로 다시 맞춘다(승점은 남는다).
- 정산은 접속 시 1회만 요약한다. 2주 이상 비우면 마지막 저장 주 기준으로 **1장**만 뜬다(`weeksSkipped` 표기).
- 로비 높이 계산: 가로에서 `calc(100dvh - 113px)`, 비서 배너가 있으면 `-152px`. 상단 바 높이를 또 바꾸면 이 두 값도 같이 고칠 것.
- `assets/` 는 이번에 **한 파일도 건드리지 않았다**(로컬 검수는 v99 자산을 심볼릭 링크로 사용).
- **`js/iap.js` 의 `IAP_PUBLIC` 은 켜지 말 것** — 12/18 인앱결제 빌드 전까지 결제가 실제로 동작하지 않는다.

---

## v115 — 10시즌+ 장기 밸런스 패치 (주급·수입·AI 성장·은퇴·소모처) (`?v=115&b=130`, 2026-12-08)

> **다른 AI 작업자에게:** 다음 작업은 **v116** 로 이어서 쓴다. 버전 숫자·`?v=`·`?b=`·`sw.js` 캐시 이름·title/description 표기까지 함께 올린다.
> 이 패치는 **수치·시스템만** 바꾼다. 화면 구조·세이브 키(`saveFormat` 2)·PvP·경기 엔진(`match.js`)은 건드리지 않았다.

### 배경 — 15시즌 실측(`work/sim/꼬마일레븐-15시즌-밸런스-실측.md`, v112 기준)
① 1군 평균 OVR **65가 손익분기**, OVR 69→70 한 점에서 주급이 1.6배(100→160)로 점프 → **성장이 곧 파산**(A는 S4에 자금 0, 이후 12시즌 내내 0~2.5만).
② 1부 AI 표시 전력 84.9→91.9 고정 격차 → 1부 우승(국대 해금) 영구 잠금. ③ 자동 은퇴가 없어 **47세 선수가 1군 주급**을 받고 평균 40.6세 · XI 51까지 내려감. ④ 스킬 19/19 이후 MP 204 잉여 · 전술연구소 재료(🧩139 📘251)는 넘치는데 **UI 절차 때문에 0건 소모**.

### A. 주급 곡선 완화 (`js/data.js` `DS.wageOf`)
- `WAGE_CFG.exp` **3.1 → 2.2** · `WAGE_TOP_OVR 70 / WAGE_TOP_MULT` **1.5 → 1.10** · **신설** `WAGE_ELITE_OVR 80 / WAGE_ELITE_MULT 1.22`.
- 18인 · 38라운드 기준(개편 전 → 후): OVR 65 **54,720 → 47,880** · 70 **109,440 → 61,560** · 75 **136,800 → 75,240** · 80 **164,160 → 95,760** · 85 **198,360 → 109,440**.
- OVR 80+ 배율은 남겨 '최상위권 유지비' 긴장감은 유지(1부 우승급 XI 85가 연 10.9만).

### B. 수입 & 1부 승격 보호 (`js/game.js`)
| 항목 | 전 | 후 |
| --- | --- | --- |
| 중계권 1부 / 2부 (`DIV_TV`) | 320 / 180 | **500 / 240** |
| 승리 기본(`finishMatch base`) | 420 | **580** |
| 매치데이 기본(`v42Income`) | 1,100 | **1,400** |
| 순위 상금 1부 1위 / 2부 1위 (`seasonPrize`) | 9,000 / 4,700 | **18,000 / 8,000** |
| `INCOME_K` | 0.65 | **0.75** |
| 승격 보조금 (`newSeason`) | `cash(12000)`=7,800 | **`cash(50000)`=37,500** |
| 승격 첫 시즌 중계권 | — | **×1.5** (`S.promoFirst`) |

- 실효(×0.75) 1부 중계권 375 · 2부 180. 승격 첫 시즌은 562(1.5배) — 승격 → 강등 요요를 끊는 장치.

### C. AI 동반 성장 상한 (`js/v107.js` `V.aiNext` · `js/game.js` `lgAIGrow`)
- `aiNext`: 상한 **12 → 6** · 시즌 최대 증가 **+2 → +1** · 기준선 **1부 60 / 2부 52 → 74 / 70**(`V.AI_CAP/AI_STEP/AI_BASE`).
- `lgAIGrow`: 전 구단 **+1 → +0.6**/시즌 · 상한 **94 → 88**(세대교체 `sur`/`fall` 클램프도 88로 통일).
- 결과: 1부 AI 표시 전력 평균 **84.9(S1) → 88.8(S15)** (개편 전 91.9). 원 OVR 평균 76.9 → 76.8로 사실상 고정.

### D. 자동 은퇴 & 세대교체 (`js/game.js`, `newSeason` → `retireAutoTick()`)
- **36~37세**: 시즌 시작에 **은퇴 제안 시트**(`retireAskSheet`) — `[은퇴 · 코치]` / `[1년 더]`(거절 가능, 다음 시즌 재제안). 로비 히어로 보조 줄에 `👋 은퇴 제안 n` 칩.
- **38세**: **강제 은퇴**(UI 없이 코드에서 처리 — 오퍼를 안 열어도 40세 스쿼드가 안 생긴다). 전직은 **무료**로 `코치 → 수석 스카우터 → 아카데미 감독` 순 빈 자리 배정, 셋 다 차면 '명예 은퇴'로 기록(명전·`retireLog`에는 남는다).
- 장부는 기존 `doRetire` 와 동일: `S.v42.retired` · `S.v42.coaches` · `S.v80.staff` · `S.v80.vetLog` + 신설 `S.retireLog`(최근 20명).
- **유소년 승격 시즌당 1명 → 2명**(`YOUTH_PROMO_MAX`). 15시즌 실측에서 정원 18 고착의 원인이 '은퇴 없음 + 승격 1명'이었다.

### E. 소모처 균형
- **구장 프레스티지 총액 668,000 → 420,000**(8,000/14,000/22,000/34,000/49,000/68,000/93,000/132,000). `v107ClubCardsHTML` 의 8단계 합계 표시는 `DS.V107.PRESTIGE` 를 읽으므로 자동 반영.
- **MP 교환소에 금화 항목 추가**(`MP_EX` `{k:'gold', money:3000, cost:10}`) — 1 MP ≈ 300 금화. 스킬 **19/19 완성 시 스킬트리 시트 하단에 '남은 MP 전환' 블록**(`mpSurplusHTML()`)이 뜬다.
- **전술 연구소 '일괄 전수'**(`researchBatchPlan()` / `doResearchBatch()`) — 재료가 되는 만큼 19종 패시브를 **포지션군(grp)·제자리(want)·빈 슬롯·OVR** 순으로 자동 배분. 이미 누군가 보유한 패시브는 대상에서 제외(같은 버튼을 두 번 눌러 중복 소모하지 않게). 연구소 카드 상단에 `⚡ 일괄 전수 n건`.

### F. 주급 경고 배지 (`wageBadgeTag()`)
- 로비 주간 디비전 배지 한 줄 안에 `💸 주급 n%` 칩. **주급 총액 / 리그 평균 라운드 수입 ≥ 0.70**(`WAGE_WARN`)일 때만, 100% 이상은 빨강(`.over`).
- 수입 추정(`leagueRoundIncomeEst`)은 실제 지급식을 따른다: 승 45%·무 25%·패 30% 기본금 + 중계권 + 홈 매치데이(절반 라운드, 시설·명성·프레스티지 반영) + 스폰서(승리분) → ×`INCOME_K`. 정확한 예측이 아니라 '내 주급이 수입의 몇 %인지'를 보이는 축적이다.

### 검증 (2026-12-08)
- **15시즌 재시뮬레이션**(`work/sim/sim.py`, 실제 90분 엔진 · 같은 시드 `state/seed.json` · A=표준 육성형 / B=고정 강행군·매각 없음)
  | 지표 | 패턴 A 전 → 후 | 패턴 B 전 → 후 |
  | --- | --- | --- |
  | 자금 0원 시즌 | 6 → **0** | 2 → **0** |
  | 1부 소속 시즌 | 2 → **12** | 1 → **14** |
  | 1부 우승 | 0 → **4**(S11~14) | 0 → 0(최고 3위) |
  | 시즌 말 자금 | 0 → **30,765**(최고 116,367) | 25,133 → 22,687 |
  | XI OVR | 69.1 → **80.5** | 51.2 → **74.5** |
  | 평균 나이 / 최고령 | 25.6 / 32 → 24.9 / **30** | **40.6 / 47 → 28.5 / 36** |
  | 프레스티지 | 1/8 → **8/8** | 2/8 → 5/8 |
  | FA컵 우승 | 0 → **2** | 0 → **1** |
- **브라우저 검수**(`work/sim/check_v114.py` — 로컬 844×390 · Chromium): **20/20 PASS** — 세이브 로드 · 38세 강제 은퇴 기록 · 은퇴 제안 시트·`[1년 더]` · 주급 배지(70% 미만 미표시 / 124%에서 `💸 주급 124%`·빨강) · MP 금화 전환(207→197 MP, +3,000) · 스킬트리 '남은 MP 전환' · 일괄 전수(3건 · 🧩174→162) · **콘솔 오류 0 · HTTP 4xx 0**.
- **구세이브 마이그레이션**(`work/sim/check_v114_migrate.py` — v112 세이브 15시즌 종료 상태): 부팅·로비·`newSeason()`(S16)까지 오류 0, 신규 필드(`retireAsk`·`retireLog`·`promoFirst`)는 없으면 그대로 동작.
- **병합 후 재검(v115 · v114 허브 위)** — ① `scripts/v114_check.py` **135/135 PASS**(건물 캠퍼스 세 탭·스크롤 0 · 탭 순서 · 마이팀 네 칸 · 벤치 ⓘ · 콘솔 오류 0 · 740×360) ② 밸런스 경로 실측: 38세 주입 → 시즌 시작 틱이 **7명 강제 은퇴**(1군 18→11, 11명 하한에서 정지) · 은퇴 기록 7건 · 36·37세 3명이 제안 목록에 오르고 `[1년 더]` 로 목록에서 빠짐 · **전술 연구소 건물 창 안의 `⚡ 일괄 전수 3건` 버튼** 클릭 → 조각 123→111 · MP 10 → 금화 3,000 · 로비 `💸 주급 97%` 배지 · 로비·마이팀·클럽·S매치·이적시장 5화면 캡처 정상 · 콘솔 오류 0 · 4xx 0. ③ `js/game.js`·`css/style.css`·`js/data.js`·`js/v107.js` 는 3-way 병합으로 충돌 0(허브 코드 삭제 0 · 함수 중복 정의 0), 손으로 맞춘 곳은 `index.html`·`sw.js`(버전 문자열·title/description·CACHE)와 이 문서 머리말. ④ **라이브**: md5 10/10 일치 · 실기 13/13 · `새 시즌 시작` S15→S16(38세 7명 강제 은퇴 · 은퇴 제안 3명) · 90분 완주 결과서 `2:2` · `__DS_ERRS 0`.
- 캡처: `browser/v114/` (`v114-lobby-wagebadge-over-844x390.png` · `v114-retire-sheet-844x390.png` · `v114-skilltree-mpsurplus-844x390.png` · `v114-research-batch-844x390.png` · `v114-club-research-844x390.png` · `v114-lobby-844x390.png` · `v114-migrate-old-save-844x390.png` · 세로 `*390x844.png`).

### 남은 위험 / 다음 사람이 볼 곳
- **`assets/` 는 이번에 한 파일도 건드리지 않았다.** 이 작업 환경은 저장소를 sparse checkout(`/*`, `/css/`, `/js/`, `/scripts/`)으로 받아 `assets/`·`icons/` 가 없다 → 로컬 검수는 `/workspace/repo-extract/Dot-soccer-main/assets` 를 **서버 경로 매핑**으로 붙여 찍었다(저장소에는 심볼릭 링크를 남기지 않았다 — 심볼릭 링크를 두면 git 이 자산 삭제로 본다).
- **라이브 확인은 아직**이다(호진님 지시로 이번엔 푸시하지 않고 로컬까지만). 푸시 후 `scripts/v113_check.py live` 류의 회귀와 `?v=114&b=129` md5 대조를 하면 된다.
- **v114 신규 문구(은퇴 시트·MP 전환·일괄 전수·주급 배지 약 12문장)는 한국어만** 있다. 6개 언어 사전(`js/i18n/v114-<lang>.js`)은 다음 패치에서 채울 것 — 지금은 사전 폴백(로마자 표기)으로 뜬다.
- 강제 은퇴의 전직 자리는 `코치(명성 티어 2~3) → 스카우터 2 → 아카데미 2` 총 7칸이다. **7칸이 다 차면 '명예 은퇴'**(스태프 미등록)로 기록된다. 전용 슬롯을 따로 주려면 `retireFreeRole()` 한 곳만 고치면 된다.
- 주급 경고 기준선(`WAGE_WARN 0.70`)과 수입 추정식(`leagueRoundIncomeEst`)은 한 곳에 모아 두었다. 수입 상수를 또 바꾸면 이 추정식도 같이 손볼 것.
- 실측 파일: `work/sim/out/{A,B}.jsonl`(신) · `work/sim/baseline/{A,B}.jsonl`(구) · `work/sim/state/{A,B}.json` · 하네스 `work/sim/sim.py`(환경변수 `ROOT` 로 저장소 경로 지정).

## v143 마무리 (2026-12-11) — 국대 결장 피치 표시 · 유소년 졸업 미결정 자동 정리 · 초상화 잔여물 345장

앞선 v143 작업(전 컨텐츠 조사 15건 + 사용자 제보 6건, 로컬 `f3c576b`)에 마무리 3건을 더해 `v143` 로 배포한다.

### A. 국대 차출 결장(`natOut`)을 마이팀 피치에서도 보이게 — `js/game.js` renderSquad · `css/v143.css`
- 선발 토큰(`.tok`)에 `nat-out` 클래스를 주고 **`🎖N경기` 배지**(`.tbadge.nat`, 토큰 오른쪽 위) + **흐림**(`grayscale(.85) brightness(.72) · opacity .55`, 링에 파란 인셋 테두리)을 준다.
- v138은 명단(`rs-nat`)·선수 상세(`pd-natout`)에만 표시해서, 실제 경기 명단에서는 빠지는데 **마이팀 화면은 아무 일 없는 것처럼** 보였다(호진님 제보: "차도윤 국대 다녀와서 1~2경기 쉬어야 되는데 그대로임").
- 배지 문구는 6개 언어 키 `🎖{n}경기` 추가(`js/i18n/v138-{en,ja,zhtw,vi,es,pt}.js`).

### B. 유소년 졸업 미결정 → 아카데미 0명 고착 방지 — `ensureYouth()` 시즌 전환 블록
- 21세가 되어 `youth.gradAsk`(졸업 결정 대기)로 옮겨진 유망주를 **결정하지 않은 채 시즌이 또 바뀌면** 자동 방출로 정리하고, 곧바로 3명을 보충한다(`gradAskSeason < S.season` 인 대상만).
- 호진님 제보: "유소년은 뭐야? 버그야? 시즌마다 1명씩 올리면 스쿼드 찰텐데?" — S5 이후 유소년 0명 고정의 원인은 `gradAsk` 가 남아 있는 동안 `intake` 보충을 미루는 게이트였다.
- 시즌 시작 결정 모달(`openYouthGrad`)과 로비 칩은 그대로 두어, 그 시즌 안에서는 유저가 잔류/방출을 직접 고를 수 있다.

### C. 초상화 가장자리 잔여물 전수 정리 — `work/v143/scan_portraits.py --fix`
- 1,400장(선수 700 + 두상 700) 스캔 → **345장**에서 가장자리 6px 밴드에 닿는 이물 덩어리(옆 칸의 공·발끝·모션 잔상) 검출 → 알파 0으로 제거.
- 팔레트(P)·WebP 등 어떤 모드든 내부는 **RGBA로 통일**해 처리·저장(예전 P 저장 경로에서 알파가 날아가 가장자리가 각지게 남았다). 원본 백업은 저장소 밖 `work/v143/portrait_backup/`(커밋 제외).

### 검증 (로컬 844×390 · Chromium)
- 마이팀: 선발 1명에 `natOut={left:2}` 주입 → `.tok.nat-out` 11개 중 1개, 배지 `🎖2경기`, title `대표팀 차출 중 · 2경기 남음`, `filter: grayscale(.85) brightness(.72)`, `opacity .55` 확인.
- 유소년: `gradAsk` 1명 + `youth.season = S-1` 로 저장 후 재로드 → `intake 3 · gradAsk 0`, 로그 `S1 미결정 유소년 1명 자동 졸업 방출 — 아카데미 3명 보충`.
- 초상화: 처리 후 p03·p07·p10·head/p23 육안 확인(공·발끝 잔여물만 사라지고 피사체 유지).
- 버전: `?v=143&b=166`, SW `dot-soccer-v143-20261211-1`.
