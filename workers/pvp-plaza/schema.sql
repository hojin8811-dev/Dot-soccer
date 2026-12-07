-- 꼬마일레븐 FC v107 — 유저 대전 광장 D1 스키마
-- 적용: npx wrangler d1 execute dot-soccer-plaza --file=./schema.sql --remote
--      (로컬 확인은 --local)

CREATE TABLE IF NOT EXISTS clubs (
  id          TEXT PRIMARY KEY,          -- crypto.randomUUID()
  name        TEXT NOT NULL,             -- 구단명(최대 14자)
  power       INTEGER NOT NULL DEFAULT 60,
  formation   TEXT NOT NULL DEFAULT '4-4-2',
  style       TEXT NOT NULL DEFAULT 'balanced',
  code        TEXT,                      -- PvP 구단 코드(DSP1-…) — 상대 스냅샷 복원용
  kit         TEXT,                      -- {"shirt":"#..","trim":"#.."}
  emblem      TEXT NOT NULL DEFAULT 'bolt',
  token       TEXT NOT NULL,             -- 이후 요청 인증 키(등록 응답으로만 내려간다)
  pts         INTEGER NOT NULL DEFAULT 0,
  wins        INTEGER NOT NULL DEFAULT 0,
  losses      INTEGER NOT NULL DEFAULT 0,
  defenses    INTEGER NOT NULL DEFAULT 0, -- 상대가 나에게 도전해 진 횟수(방어 성공)
  claimed_day TEXT,                      -- 방어 보상을 마지막으로 받은 날(YYYY-MM-DD)
  created_at  INTEGER NOT NULL,
  updated_at  INTEGER NOT NULL
);

CREATE INDEX IF NOT EXISTS idx_clubs_pts ON clubs (pts DESC);
CREATE UNIQUE INDEX IF NOT EXISTS idx_clubs_code ON clubs (code);

CREATE TABLE IF NOT EXISTS matches (
  id        INTEGER PRIMARY KEY AUTOINCREMENT,
  season    TEXT NOT NULL,               -- 2026-W49 같은 ISO 주
  day       TEXT NOT NULL,               -- YYYY-MM-DD (UTC) — 일일 5회 판정
  attacker  TEXT NOT NULL,               -- 도전한 구단 id
  defender  TEXT,                        -- 상대 구단 id(목 상대면 '')
  gf        INTEGER NOT NULL DEFAULT 0,
  ga        INTEGER NOT NULL DEFAULT 0,
  res       TEXT NOT NULL,               -- W / D / L (도전자 기준)
  ts        INTEGER NOT NULL
);

CREATE INDEX IF NOT EXISTS idx_matches_attacker_day ON matches (attacker, day);
CREATE INDEX IF NOT EXISTS idx_matches_season ON matches (season);
