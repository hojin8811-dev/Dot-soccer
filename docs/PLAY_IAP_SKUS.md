# 《꼬마일레븐 FC》 Google Play 인앱 상품 ID 표 (v175 · TWA 결제 갱신 v219 · v252 금화 수량·스킨·비서 효과 정정)

Google Play Console 에 등록하는 상품 ID 는 **앱 안의 상품 id 와 똑같이** 쓴다.
`js/iap.js` 의 `allProducts()` 가 만드는 id 가 그대로 Play `productId` / `sku` 이고,
`Bridge.purchase(id)` 가 그 id 를 스토어에 넘긴다. 그래서 표를 보고 Console 에 같은 문자열을 등록하면
앱·스토어·구매 복원(`restore`) 목록이 한 글자도 어긋나지 않는다.

- 코드에서 같은 표를 읽는 API: `DS.IAP.skuTable()` → `[{sku, kind, type, price, name}, …]`
- 가격은 **원(KRW)** 이며 앱 화면 표기와 Console 등록가가 같아야 한다.
- 확률형 뽑기 없음 — 모두 확정 상품.

## 1. 이번(v175)에 추가·변경된 상품

| 상품 이름 | Play 상품 ID (= 앱 id) | 종류 | 가격 | 구성 · 해금 |
|---|---|---|---|---|
| 스페셜 비서 13명 전원 번들 | `sec_bundle` | 비소모성 · **계정당 1회** | **19,900원** | `DS.SECRETARIES` 의 `premium === true` 13명 전원 일괄 보유(`iapOwns`)·비서실 잠금 전부 해금 |
| 첫 구매 입문 팩 | `starter_900` | 비소모성 · **계정당 1회** | **900원** | 금화 5,000 + 컨디션 드링크 3장 (구매 시 열려 있는 구단에 즉시 지급) |
| 스페셜 비서 단품 13종 | 아래 2번 표 | 비소모성 · 1회 | **2,200원 (13명 통일)** | 이전 1,900원(11명)·2,500원(2명) → v175 에서 전부 2,200원 |

## 2. 스페셜 비서 단품 13종 (모두 2,200원)

| 이름 | 역할 | Play 상품 ID | 공통 효과 | 개성 |
|---|---|---|---|---|
| 한하늘 | 비서실 매니저 | `sec_haneul` | 경기 수익 +5% | 경기 EXP +6% |
| 서예린 | 수석 비서 | `sec_yerin` | 경기 수익 +5% | 스폰서 수입 +4% |
| 나윤슬 | 응원단장 | `sec_yunseul` | 경기 수익 +5% | 팬 +10% |
| 윤세라 | 데이터 분석관 | `sec_sera` | 경기 수익 +5% | 상대 결정력 −2% |
| 강이든 | 트레이닝 코치 | `sec_ideon` | 경기 수익 +5% | 훈련 +5% |
| 백주아 | 미디어 담당 | `sec_jua` | 경기 수익 +5% | 시즌 상금 +3% |
| 도하윤 | 스카우트 | `sec_hayun` | 경기 수익 +5% | 스카우트 +1명 |
| 임소미 | 전술 보조 | `sec_somi` | 경기 수익 +5% | 카드 코스트 −2 |
| 유하린 | 의전 비서 | `sec_harin` | 경기 수익 +5% | 이적 영입 할인 4% |
| 문세경 | 메디컬 트레이너 | `sec_segyeong` | 경기 수익 +5% | 경기 후 컨디션 회복 +1 |
| 채린 | 명예·시상 담당 | `sec_chaerin` | 경기 수익 +5% | 유소년 성장 +5% |
| 김다정 | 후생·멘탈 매니저 | `sp_11` | 경기 수익 +5% | 훈련 성장 +8% |
| 차유나 | 수석 협상 실장 | `sp_12` | 경기 수익 +5% | 팬 획득 +12% |

- 기본 비서 **강준호**(`sec_junho`)는 무료 — 상품이 아니다.
- 13명을 다 사면 2,200 × 13 = **28,600원**, 번들(`sec_bundle`)은 19,900원으로 **8,700원(약 30%)** 싸다.

## 3. 그 밖의 기존 상품 (가격 변동 없음)

| 상품 | Play 상품 ID | 종류 | 가격 |
|---|---|---|---|
| 금화 5,000 | `gold_1200` | 소모성 · 반복 | 1,200원 |
| 금화 15,000 | `gold_3300` | 소모성 · 반복 | 3,300원 |
| 금화 27,500 | `gold_5500` | 소모성 · 반복 | 5,500원 |
| 금화 55,000 | `gold_9900` | 소모성 · 반복 | 9,900원 |
| 30일 감독 패스 | `pass_30d` | 기간제 30일(자동 갱신 없음) | 3,900원 |
| 성향 변경권 | `personality_ticket` | 소모성 | 990원 |
| 구단주 응원 팩 | `owner_pack` | 비소모성 · 1회 | 1,900원 |
| 세이브 슬롯 2~5번 | `slot_2` · `slot_3` · `slot_4` · `slot_5` | 비소모성 · 1회 | 1,900원 |
| 골 폭죽 스킨 5종 | `skin_fire_gold` · `skin_fire_ember` · `skin_fire_lightning` · `skin_fire_aurora` · `skin_fire_galaxy` | 비소모성 · 1회 | 900원 |
| 엠블럼 스킨 4종 | `skin_emb_gold` · `skin_emb_neon` · `skin_emb_emerald` · `skin_emb_holo` | 비소모성 · 1회 | 900원 |

- 예전 영구 패스 3종(`pass_coach` · `pass_noads` · `pass_speed`)은 상점 노출에서 내렸고, 이미 산 계정만 복원 경로에서 인정한다(비공개 상품, Console 신규 등록 대상 아님).

## 4. Console 등록 시 확인할 것

1. 위 표의 **Play 상품 ID** 를 그대로 등록(대소문자·밑줄까지 동일). 가격은 표의 원화 가격.
2. `sec_bundle`·`starter_900`·비서 단품 13종은 **비소모성(한 번 구매 후 재구매 불가)** 으로 등록한다.
   - 앱은 구매 권한을 `localStorage['dot-soccer-iap-v1'].owns` 에 남기고, 이미 보유하면 구매 버튼을 비활성(`보유 완료`)으로 바꾼다.
3. `gold_*`·`personality_ticket` 은 소모성이라 구매 복원(`restore`) 대상에서 제외된다(중복 지급 방지).
4. 상점 공개는 `IAP_PUBLIC = true`(v208~), 테스트 결제 시뮬레이션(`IAP_TEST`)은 폐지됐다 — 스토어 브리지가 없으면 지급 0.

## 5. Play TWA(스토어 앱) 결제 동작 — v219

TWA(`kr.moonji.elevenfc`) 안에서는 `PaymentRequest('https://play.google.com/billing', data: { sku })` 로 Play 결제 시트를 띄우고,
결제가 끝나면 `response.details.purchaseToken` 을 받아 지급한다. Play Console 의 **인앱 상품(일회성)** 으로 등록한다(구독 상품 아님).

| 구분 | Play 상품 ID | 결제 뒤 Play 처리 |
|---|---|---|
| **소모성 (TWA 에서 `service.consume(token)`)** | `gold_1200` · `gold_3300` · `gold_5500` · `gold_9900` · `personality_ticket` · `pass_30d` | 앱(JS)이 지급 직후 소비 → 같은 상품을 다시 살 수 있다. `pass_30d` 는 30일 만료 뒤 재구매를 위해 소비한다. |
| **영구 (consume 안 함)** | `sec_bundle` · `starter_900` · 비서 단품 13종 · `owner_pack` · `slot_2`~`slot_5` · 스킨 9종 | 앱 셸(`BillingAck`)이 `acknowledgePurchase()` 만 한다 → `listPurchases()` 에 남아 [구매 복원] 으로 되살아난다. |

- 소모성 목록은 `js/iap.js` 의 `TWA_CONSUME` 한 곳에서만 정한다(`DS.IAP.twaConsumables()` 로 읽는다).
- [구매 복원] 은 `service.listPurchases()` 를 읽어 ① 영구 상품·진행 중인 30일 패스를 권한에 복원하고 ② 아직 소비되지 않은 소모성(결제는 됐는데 consume 이 실패한 건)은 같은 토큰이면 한 번만 지급하고 다시 `consume()` 한다.
- `pass_30d` 는 소모성으로 등록해야 한다 — 영구 상품으로 등록하면 만료 뒤 다시 살 수 없다.
