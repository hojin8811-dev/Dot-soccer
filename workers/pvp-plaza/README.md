# 꼬마일레븐 FC v107 — 유저 대전 광장 (Cloudflare Workers + D1)

무료 플랜만으로 돌아가는 **비동기 PvP 광장** 서버입니다. 게임은 서버 주소가 없으면 자동으로
**오프라인 목 어댑터**로 동작하므로, 배포 전에도 `[내 구단 등록하기] · 광장 상대 · 랭킹 · 방어 보상`
전체 흐름을 그대로 확인할 수 있습니다.

> 유저 간 거래(선수 매매)는 **없습니다** — 어뷰징 방지. 교환하는 것은 구단 코드(스냅샷)와 전적뿐입니다.

## 1. 준비

```bash
cd workers/pvp-plaza
npx wrangler login                 # Cloudflare 계정 로그인(무료)
npx wrangler d1 create dot-soccer-plaza
#  → 출력된 database_id 를 wrangler.toml 의 [[d1_databases]] database_id 에 붙여넣기
npx wrangler d1 execute dot-soccer-plaza --file=./schema.sql --remote
```

## 2. 배포

```bash
npx wrangler deploy
# → https://dot-soccer-plaza.<계정>.workers.dev
```

## 3. 게임에 주소 넣기

인게임 **S매치 → 🏟 유저 대전 광장 → [서버 주소]** 에 위 `https://…workers.dev` 를 넣고 저장합니다.
(세이브의 `v107.plaza.url` 에 남습니다. 비우면 다시 오프라인 목 모드)

## API

| 메서드 | 경로 | 본문/쿼리 | 응답 |
|---|---|---|---|
| POST | `/api/clubs` | `{name,power,formation,style,code,kit,emblem}` | `{ok,club,token}` |
| GET | `/api/clubs?limit=12` | — | `{ok,season,clubs:[{id,name,power,formation,style,code,pts,rank,tier}]}` |
| POST | `/api/matches` | `{clubId,token,oppId,gf,ga}` | `{ok,result,points,rank,daily,defense}` |
| POST | `/api/defense/claim` | `{clubId,token}` | `{ok,gold,defenses}` |
| GET | `/api/ranking` | — | `{ok,season,rows:[{rank,name,pts,tier}]}` |
| GET | `/api/health` | — | `{ok,season,dailyLimit}` |

## 규칙

- **일일 도전 5회**(UTC 자정 리셋) — 서버가 `matches` 의 오늘 건수로 강제합니다.
- 승 **+14p** · 무 **+5p** · 패 **−6p** (0 미만 없음). 상대 구단은 반대로 움직입니다(+6/−4/+1).
- **방어 성공** = 상대가 나에게 도전해서 진 경기. 방어 1회당 **400골드**, **하루 1회** 수령.
- 시즌은 **ISO 주 단위**(`2026-W49`)로 끊고, 랭킹은 상위 20팀을 돌려줍니다.

## 요금

- Workers 무료 플랜: 하루 10만 요청 / D1 무료: 5GB 저장 · 하루 500만 행 읽기.
  소규모 광장(수백~수천 명)에는 충분하고, 카드 등록 없이 무료로 시작할 수 있습니다.

## 로컬 시험 (배포 없이)

```bash
npx wrangler dev --local          # http://127.0.0.1:8787
```

게임의 서버 주소에 `http://127.0.0.1:8787` 을 넣으면 브라우저에서 바로 붙습니다(CORS 허용).
