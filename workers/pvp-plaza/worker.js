/*! 꼬마일레븐 FC v107 — 유저 대전 광장 (Cloudflare Workers + D1)
 *  무료 플랜만으로 돌아가는 비동기 PvP 광장 API. 유저 간 거래(선수 매매)는 없다 — 어뷰징 방지.
 *
 *  엔드포인트
 *    POST /api/clubs            내 구단 등록/갱신  { name, power, formation, style, code, kit, emblem }
 *                               → { ok, club, token }        (token 은 이후 요청의 인증 키)
 *    GET  /api/clubs?limit=12   광장 상대 목록(pts 내림차순)
 *    POST /api/matches          대전 결과 보고     { clubId, token, oppId, gf, ga }
 *                               → { ok, result, points, daily:{used,limit}, rank, defense }
 *    POST /api/defense/claim    방어 성공 보상 수령 { clubId, token } → { ok, gold, defenses }
 *    GET  /api/ranking          시즌 랭킹(상위 20) → { ok, season, rows:[{rank,name,pts,tier}] }
 *    GET  /api/health           상태 확인
 *
 *  규칙
 *    · 일일 도전 5회(UTC 자정 기준) — 서버가 강제한다(클라이언트 카운터는 표시용).
 *    · 승 +14p / 무 +5p / 패 -6p (0 미만으로 내려가지 않는다). 상대는 반대로 움직인다.
 *    · 방어 성공 = 상대(도전자)가 진 경기. 방어 1회당 보상 400골드, 하루 1회 수령.
 *    · code 는 PvP 구단 코드(DSP1-…)로, 목록에서 상대 스냅샷을 복원하는 데 쓴다.
 */

const DAILY_LIMIT = 5;
const DEFENSE_REWARD = 400;
const TIERS = [
  { k: 'bronze', min: 0 },
  { k: 'silver', min: 60 },
  { k: 'gold', min: 140 },
  { k: 'platinum', min: 240 },
  { k: 'diamond', min: 360 }
];

const CORS = {
  'Access-Control-Allow-Origin': '*',
  'Access-Control-Allow-Methods': 'GET, POST, OPTIONS',
  'Access-Control-Allow-Headers': 'Content-Type',
  'Access-Control-Max-Age': '86400'
};

function json(body, status = 200) {
  return new Response(JSON.stringify(body), {
    status,
    headers: { 'Content-Type': 'application/json; charset=utf-8', 'Cache-Control': 'no-store', ...CORS }
  });
}
function clean(s, max) {
  return String(s === undefined || s === null ? '' : s).replace(/[\u0000-\u001F\u007F]/g, '').replace(/\s+/g, ' ').trim().slice(0, max);
}
function clampInt(v, lo, hi, dflt) {
  const n = Math.round(Number(v));
  if (!Number.isFinite(n)) { return dflt; }
  return Math.max(lo, Math.min(hi, n));
}
function today() { return new Date().toISOString().slice(0, 10); }
function seasonKey(d = new Date()) {
  /* ISO 주(월요일 시작) — 시즌 랭킹을 주 단위로 새로 시작한다 */
  const t = new Date(Date.UTC(d.getUTCFullYear(), d.getUTCMonth(), d.getUTCDate()));
  const day = (t.getUTCDay() + 6) % 7;
  t.setUTCDate(t.getUTCDate() - day + 3);
  const first = new Date(Date.UTC(t.getUTCFullYear(), 0, 4));
  const week = 1 + Math.round(((t - first) / 86400000 - 3 + ((first.getUTCDay() + 6) % 7)) / 7);
  return t.getUTCFullYear() + '-W' + String(week).padStart(2, '0');
}
function tierOf(pts) {
  let k = 'bronze';
  for (const t of TIERS) { if (pts >= t.min) { k = t.k; } }
  return k;
}
function newToken() {
  const buf = new Uint8Array(16);
  crypto.getRandomValues(buf);
  return Array.from(buf, b => b.toString(16).padStart(2, '0')).join('');
}

async function readJson(req) {
  try { return await req.json(); } catch (e) { return null; }
}
async function authClub(env, clubId, token) {
  if (!clubId || !token) { return null; }
  const row = await env.DB.prepare('SELECT * FROM clubs WHERE id = ?').bind(clubId).first();
  if (!row || row.token !== token) { return null; }
  return row;
}
async function dailyUsed(env, clubId) {
  const day = today();
  const row = await env.DB.prepare(
    'SELECT COUNT(*) AS n FROM matches WHERE attacker = ? AND day = ?'
  ).bind(clubId, day).first();
  return (row && row.n) ? row.n : 0;
}
async function rankOf(env, clubId) {
  const row = await env.DB.prepare('SELECT pts FROM clubs WHERE id = ?').bind(clubId).first();
  if (!row) { return { rank: 0, pts: 0, tier: 'bronze' }; }
  const ahead = await env.DB.prepare('SELECT COUNT(*) AS n FROM clubs WHERE pts > ?').bind(row.pts).first();
  return { rank: (ahead && ahead.n ? ahead.n : 0) + 1, pts: row.pts, tier: tierOf(row.pts) };
}

export default {
  async fetch(req, env) {
    const url = new URL(req.url);
    const path = url.pathname.replace(/\/+$/, '') || '/';

    if (req.method === 'OPTIONS') { return new Response(null, { status: 204, headers: CORS }); }
    if (path === '/' || path === '/api/health') {
      return json({ ok: true, service: 'dot-soccer-pvp-plaza', season: seasonKey(), dailyLimit: DAILY_LIMIT });
    }

    /* ── 구단 등록/갱신 ── */
    if (path === '/api/clubs' && req.method === 'POST') {
      const b = await readJson(req);
      if (!b) { return json({ ok: false, error: 'BAD_JSON' }, 400); }
      const name = clean(b.name, 14) || '이름 없는 구단';
      const power = clampInt(b.power, 30, 99, 60);
      const formation = clean(b.formation, 12) || '4-4-2';
      const style = clean(b.style, 16) || 'balanced';
      const code = clean(b.code, 900);
      const kit = b.kit ? clean(JSON.stringify(b.kit), 120) : '';
      const emblem = clean(b.emblem, 16) || 'bolt';
      /* 같은 code(같은 구단)를 다시 올리면 갱신 — 토큰은 유지된다 */
      let row = code ? await env.DB.prepare('SELECT * FROM clubs WHERE code = ?').bind(code).first() : null;
      if (row) {
        await env.DB.prepare(
          'UPDATE clubs SET name=?, power=?, formation=?, style=?, kit=?, emblem=?, updated_at=? WHERE id=?'
        ).bind(name, power, formation, style, kit, emblem, Date.now(), row.id).run();
        return json({ ok: true, club: { id: row.id, name, power, formation, style, pts: row.pts, rank: 0 }, token: row.token });
      }
      const id = crypto.randomUUID();
      const token = newToken();
      const now = Date.now();
      await env.DB.prepare(
        'INSERT INTO clubs (id,name,power,formation,style,code,kit,emblem,token,pts,wins,losses,defenses,created_at,updated_at) VALUES (?,?,?,?,?,?,?,?,?,0,0,0,0,?,?)'
      ).bind(id, name, power, formation, style, code, kit, emblem, token, now, now).run();
      const r = await rankOf(env, id);
      return json({ ok: true, club: { id, name, power, formation, style, pts: 0, rank: r.rank }, token });
    }

    /* ── 광장 상대 목록 ── */
    if (path === '/api/clubs' && req.method === 'GET') {
      const limit = clampInt(url.searchParams.get('limit'), 1, 30, 12);
      const rs = await env.DB.prepare(
        'SELECT id,name,power,formation,style,code,emblem,pts,wins,losses,defenses FROM clubs ORDER BY pts DESC, updated_at DESC LIMIT ?'
      ).bind(limit).all();
      const clubs = (rs.results || []).map((c, i) => ({
        id: c.id, name: c.name, power: c.power, formation: c.formation, style: c.style,
        code: c.code, emblem: c.emblem, pts: c.pts, wins: c.wins, losses: c.losses, defenses: c.defenses,
        rank: i + 1, tier: tierOf(c.pts)
      }));
      return json({ ok: true, season: seasonKey(), dailyLimit: DAILY_LIMIT, clubs });
    }

    /* ── 대전 결과 보고 ── */
    if (path === '/api/matches' && req.method === 'POST') {
      const b = await readJson(req);
      if (!b) { return json({ ok: false, error: 'BAD_JSON' }, 400); }
      const me = await authClub(env, clean(b.clubId, 40), clean(b.token, 40));
      if (!me) { return json({ ok: false, error: 'AUTH' }, 401); }
      const day = today(), used = await dailyUsed(env, me.id);
      if (used >= DAILY_LIMIT) {
        return json({ ok: false, error: 'DAILY_LIMIT', daily: { used, limit: DAILY_LIMIT, left: 0 } }, 429);
      }
      const gf = clampInt(b.gf, 0, 30, 0), ga = clampInt(b.ga, 0, 30, 0);
      const oppId = clean(b.oppId, 40);
      const opp = oppId && oppId !== me.id ? await env.DB.prepare('SELECT * FROM clubs WHERE id = ?').bind(oppId).first() : null;
      const win = gf > ga, draw = gf === ga;
      const delta = win ? 14 : (draw ? 5 : -6);
      const myPts = Math.max(0, (me.pts || 0) + delta);
      await env.DB.prepare(
        'UPDATE clubs SET pts=?, wins=wins + ?, losses=losses + ?, updated_at=? WHERE id=?'
      ).bind(myPts, win ? 1 : 0, !win && !draw ? 1 : 0, Date.now(), me.id).run();
      let defense = null;
      if (opp) {
        const oppDelta = win ? -4 : (draw ? 1 : 6);
        const oppPts = Math.max(0, (opp.pts || 0) + oppDelta);
        /* 내가 이기면 상대(방어자)는 패 — 방어 성공 카운터는 '상대가 나에게 도전해 졌을 때'가 아니라
           '내가 도전자로서 진 경기(= 상대 구단의 방어 성공)'에 붙는다. 아래 한 줄이 그 처리다. */
        if (!win && !draw) {
          await env.DB.prepare('UPDATE clubs SET defenses = defenses + 1 WHERE id = ?').bind(opp.id).run();
        }
        await env.DB.prepare(
          'UPDATE clubs SET pts=?, wins=wins + ?, losses=losses + ?, updated_at=? WHERE id=?'
        ).bind(oppPts, !win && !draw ? 1 : 0, win ? 1 : 0, Date.now(), opp.id).run();
        /* 상대(방어자)의 방어 보상 상태 — 내가 진 경기가 상대의 방어 성공 */
        if (!win && !draw) { defense = { opp: opp.id, count: (opp.defenses || 0) + 1 }; }
      }
      await env.DB.prepare(
        'INSERT INTO matches (season, day, attacker, defender, gf, ga, res, ts) VALUES (?,?,?,?,?,?,?,?)'
      ).bind(seasonKey(), day, me.id, oppId || '', gf, ga, win ? 'W' : (draw ? 'D' : 'L'), Date.now()).run();
      const rank = await rankOf(env, me.id);
      return json({
        ok: true, result: win ? 'W' : (draw ? 'D' : 'L'), points: delta, rank,
        daily: { used: used + 1, limit: DAILY_LIMIT, left: Math.max(0, DAILY_LIMIT - used - 1) },
        defense
      });
    }

    /* ── 방어 성공 보상 ── */
    if (path === '/api/defense/claim' && req.method === 'POST') {
      const b = await readJson(req);
      const me = await authClub(env, clean(b && b.clubId, 40), clean(b && b.token, 40));
      if (!me) { return json({ ok: false, error: 'AUTH' }, 401); }
      const day = today();
      if (me.claimed_day === day) { return json({ ok: false, error: 'ALREADY', gold: 0, defenses: me.defenses || 0 }); }
      const defs = me.defenses || 0;
      if (defs <= 0) { return json({ ok: false, error: 'NO_DEFENSE', gold: 0, defenses: 0 }); }
      await env.DB.prepare('UPDATE clubs SET claimed_day=?, updated_at=? WHERE id=?').bind(day, Date.now(), me.id).run();
      return json({ ok: true, gold: DEFENSE_REWARD, defenses: defs });
    }

    /* ── 시즌 랭킹 ── */
    if (path === '/api/ranking' && req.method === 'GET') {
      const rs = await env.DB.prepare(
        'SELECT id,name,pts FROM clubs ORDER BY pts DESC, updated_at DESC LIMIT 20'
      ).all();
      const rows = (rs.results || []).map((c, i) => ({ rank: i + 1, name: c.name, pts: c.pts, tier: tierOf(c.pts) }));
      return json({ ok: true, season: seasonKey(), rows });
    }

    return json({ ok: false, error: 'NOT_FOUND' }, 404);
  }
};
