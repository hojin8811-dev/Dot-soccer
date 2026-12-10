#!/usr/bin/env python3
"""v142c — 6개 언어(en·ja·zh-TW·vi·es·pt) 로마자 폴백 문장 사전 생성.

입력: /workspace/tmp142c/todo-en.json  (화면 순회로 모은 미번역 한국어 · 인명 제외)
      MANUAL — 사람이 다듬은 핵심 문구(아래 표). 표에 있으면 MT 대신 이 값을 쓴다.
출력: js/i18n/v142c-{en,ja,zhtw,vi,es,pt}.js  (사전 + 숫자 패턴)

  python3 scripts/v142c_i18n.py            # 생성
  python3 scripts/v142c_i18n.py --check    # 생성 결과가 현재 파일과 같은지
"""
import json, os, re, sys, time, urllib.parse, urllib.request

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
TMP = '/workspace/tmp142c'
LANGS = ['en', 'ja', 'zhtw', 'vi', 'es', 'pt']
CODE = {'en': 'en', 'ja': 'ja', 'zhtw': 'zh-TW', 'vi': 'vi', 'es': 'es', 'pt': 'pt'}
NAME = {'en': '영어(en)', 'ja': '일본어(ja)', 'zhtw': '중국어 번체(zh-TW)', 'vi': '베트남어(vi)', 'es': '스페인어(es)', 'pt': '포르투갈어(pt)'}
API = 'https://clients5.google.com/translate_a/t?client=dict-chrome-ex&sl=ko&tl={tl}'
CACHE_PATH = os.path.join(TMP, 'tr_cache.json')

# 사람이 다듬은 문구 — key: [en, ja, zh-TW, vi, es, pt]
MANUAL = {
    '· 1부 리그 승격! 중계권과 스폰서 수입이 올랐습니다': [
        '· Promoted to Division 1! TV and sponsor income went up',
        '· 1部リーグ昇格！放映権とスポンサー収入が上がりました',
        '· 升上1部聯賽！轉播權與贊助收入提高了',
        '· Thăng hạng Div 1! Thu nhập bản quyền và nhà tài trợ tăng lên',
        '· ¡Ascenso a Div 1! Subieron los ingresos de TV y patrocinio',
        '· Subiu para a Div 1! Receita de TV e patrocínio aumentou'],
}

# 숫자가 끼는 문장은 사전 대신 패턴으로 — [[정규식, [en, ja, zh-TW, vi, es, pt]], …]
PATT = [
    # 숫자 + 단위 (사전은 관측된 값만 잡으므로, 값이 바뀌어도 번역되게 패턴으로)
    [r'^([\d,]+)원$', ['{0} KRW', '{0}ウォン', '{0}韓元', '{0} won', '{0} wones', '{0} wones']],
    [r'^([\d,]+)원(\s.*)$', ['{0} KRW{1}', '{0}ウォン{1}', '{0}韓元{1}', '{0} won{1}', '{0} wones{1}', '{0} wones{1}']],
    [r'^(\d+)위$', ['#{0}', '{0}位', '第{0}名', 'Hạng {0}', '{0}º', '{0}º']],
    [r'^(\d+)군$', ['Reserves', '{0}軍', '{0}軍', 'Đội dự bị', 'Reservas', 'Reservas']],
    [r'^([\d,]+)종$', ['{0} types', '{0}種', '{0}種', '{0} loại', '{0} tipos', '{0} tipos']],
    [r'^([\d,]+)종(\s.+)$', ['{0} types{1}', '{0}種{1}', '{0}種{1}', '{0} loại{1}', '{0} tipos{1}', '{0} tipos{1}']],
    [r'^유망주 ×([\d.]+)$', ['Prospect ×{0}', '有望株 ×{0}', '新秀 ×{0}', 'Tài năng ×{0}', 'Promesa ×{0}', 'Promessa ×{0}']],
    [r'^(.+?) 숙련도$', ['{0} mastery', '{0} 熟練度', '{0} 熟練度', 'Thành thạo {0}', 'Dominio {0}', 'Domínio {0}']],
    [r'^주 적성 (.+)$', ['Main fit {0}', '主適性 {0}', '主適性 {0}', 'Sở trường {0}', 'Aptitud principal {0}', 'Aptidão principal {0}']],
    [r'^롤 적성 (.+)$', ['Role fit {0}', 'ロール適性 {0}', '角色適性 {0}', 'Phù hợp vai trò {0}', 'Aptitud de rol {0}', 'Aptidão de função {0}']],
    # 등급(동·은·금·레전드) + 값
    [r'^(동|은|금|레전드) (GOLD|SILVER|BRONZE|LEGEND)$', ['{0} {1}', '{0} {1}', '{0} {1}', '{0} {1}', '{0} {1}', '{0} {1}']],
    [r'^(동|은|금|레전드) ([\d,]+)$', ['{0} {1}', '{0} {1}', '{0} {1}', '{0} {1}', '{0} {1}', '{0} {1}']],
    # 포메이션 이름 조합 · 역할 설명 · 경계 브리핑 · 성향 칩
    [r'^(.+?) 외 (\d+)$', ['{0} +{1}', '{0} 他{1}', '{0} 另{1}', '{0} +{1}', '{0} +{1}', '{0} +{1}']],
    [r'^(\S{1,7}) — (.+)$', ['{0} — {1}', '{0} — {1}', '{0} — {1}', '{0} — {1}', '{0} — {1}', '{0} — {1}']],
    [r'^선발 11명 성향: (.+?) (\d+)인 — (.+)$',
     ['Starting XI traits: {0} ×{1} — {2}', '先発11人の性格：{0} {1}人 — {2}', '先發11人性格：{0} {1}人 — {2}',
      'Tính cách đội hình chính: {0} {1} người — {2}', 'Rasgos del once: {0} ×{1} — {2}', 'Traços do time titular: {0} ×{1} — {2}']],
    [r'^은퇴 대상 모아보기 \((\d+)\)$', ['Retirement candidates ({0})', '引退対象をまとめて見る（{0}）', '查看退休對象（{0}）',
     'Xem gộp đối tượng giải nghệ ({0})', 'Ver candidatos a retiro ({0})', 'Ver candidatos a aposentadoria ({0})']],
    [r'^경계: (.+?)\((.+?)\) — (.+)$',
     ['Watch: {0} ({1}) — {2}', '警戒：{0}（{1}）— {2}', '警戒：{0}（{1}）— {2}',
      'Cảnh báo: {0} ({1}) — {2}', 'Ojo: {0} ({1}) — {2}', 'Atenção: {0} ({1}) — {2}']],
    # 위치·성향·지시 칩 (숫자가 계속 바뀐다)
    [r'^(.+)·OVR (\d+)$', ['{0} · OVR {1}', '{0}·OVR {1}', '{0}·OVR {1}', '{0}·OVR {1}', '{0} · OVR {1}', '{0} · OVR {1}']],
    [r'^(.{0,4}?)(투지|창의|기교|냉정|화합|수비|헌신|패기|보편|특화|균형) (\d+)$',
     ['{0}{1} {2}', '{0}{1} {2}', '{0}{1} {2}', '{0}{1} {2}', '{0}{1} {2}', '{0}{1} {2}']],
    [r'^(.{0,4}?)(공격 업|수비 업|압박 업|스피드 업|슛 업) \+(\d+)$',
     ['{0}{1} +{2}', '{0}{1} +{2}', '{0}{1} +{2}', '{0}{1} +{2}', '{0}{1} +{2}', '{0}{1} +{2}']],
    [r'^(.+?) — 중앙 (\d+)%로 전개, (.+)$',
     ['{0} — {1}% through the middle, {2}', '{0} — 中央 {1}% で展開、{2}', '{0} — 中路 {1}% 展開，{2}',
      '{0} — triển khai {1}% qua trung lộ, {2}', '{0} — {1}% por el centro, {2}', '{0} — {1}% pelo meio, {2}']],
    # 금액 단위가 이미 번역된 조각 뒤에 붙은 경우(예: '新規2名 2,500원')
    [r'^(.+?)([\d,]+)원$', ['{0}{1} KRW', '{0}{1}ウォン', '{0}{1}韓元', '{0}{1} won', '{0}{1} wones', '{0}{1} wones']],
    # 카드·추천 롤 목록(성향 조합이 세이브마다 달라진다)
    [r'^카드 (.+)$', ['Cards: {0}', 'カード {0}', '卡片 {0}', 'Thẻ {0}', 'Cartas: {0}', 'Cartas: {0}']],
    [r'^🎯 추천 롤 (.+)$', ['🎯 Suggested roles: {0}', '🎯 おすすめロール {0}', '🎯 推薦角色 {0}',
                      '🎯 Vai trò gợi ý: {0}', '🎯 Roles sugeridos: {0}', '🎯 Funções sugeridas: {0}']],
    [r'^인접 자리 \((.+)\)$', ['Adjacent slot ({0})', '隣接枠（{0}）', '鄰近位置（{0}）', 'Vị trí liền kề ({0})', 'Puesto contiguo ({0})', 'Posição adjacente ({0})']],
    [r'^OVR ([\d.]+) / 잠재 (\d+) \((.+)\)$',
     ['OVR {0} / POT {1} ({2})', 'OVR {0} / 潜在 {1}（{2}）', 'OVR {0} / 潛力 {1}（{2}）',
      'OVR {0} / Tiềm năng {1} ({2})', 'OVR {0} / Potencial {1} ({2})', 'OVR {0} / Potencial {1} ({2})']]
]


def load_cache():
    if os.path.exists(CACHE_PATH):
        return json.load(open(CACHE_PATH))
    return {}


def mt(batch, tl):
    qs = '&'.join('q=' + urllib.parse.quote(s, safe='') for s in batch)
    url = API.format(tl=tl) + '&' + qs
    req = urllib.request.Request(url, headers={'User-Agent': 'Mozilla/5.0'})
    with urllib.request.urlopen(req, timeout=30) as r:
        data = json.loads(r.read().decode('utf-8'))
    if isinstance(data, list) and data and isinstance(data[0], str):
        return data
    if isinstance(data, list) and data and isinstance(data[0], list):
        return [d[0] for d in data]
    return None


def translate_all(keys):
    cache = load_cache()
    for tl in LANGS:
        have = cache.setdefault(tl, {})
        todo = [k for k in keys if not have.get(k)]
        print(tl, 'todo', len(todo), 'have', len(have), flush=True)
        for i in range(0, len(todo), 15):
            batch = todo[i:i + 15]
            for attempt in range(4):
                try:
                    res = mt(batch, CODE[tl])
                    if res and len(res) == len(batch):
                        for a, b in zip(batch, res):
                            have[a] = b
                        break
                    raise ValueError('bad len %s' % (len(res) if res else None))
                except Exception as e:
                    print('  retry', tl, i, type(e).__name__, str(e)[:80], flush=True)
                    time.sleep(1.5 * (attempt + 1))
            else:
                print('  FAILED batch', tl, i, flush=True)
            if i % 30 == 0:
                json.dump(cache, open(CACHE_PATH, 'w'), ensure_ascii=False)
                print('  %s %d/%d' % (tl, i, len(todo)), flush=True)
    json.dump(cache, open(CACHE_PATH, 'w'), ensure_ascii=False)
    return cache


def body(d, idx):
    return ',\n'.join('    ' + json.dumps(k, ensure_ascii=False) + ': ' + json.dumps(v, ensure_ascii=False)
                      for k, v in sorted(d.items()))


def main():
    todo = json.load(open(os.path.join(TMP, 'todo-en.json')))
    # 숫자만 바뀌는 표기(1위·2,500원·2군·24종)는 패턴이 맡는다 — 사전에 굳으면 값마다 문장이 갈린다
    SKIP = re.compile(r'^(\d+위|[\d,]+원|\d+군|[\d,]+종|유망주 ×[\d.]+)$')
    keys = [k for k, n in todo if not SKIP.match(k)]
    cache = translate_all(keys)
    check = '--check' in sys.argv
    bad = []
    for li, lang in enumerate(LANGS):
        d = {}
        for k in keys:
            v = MANUAL.get(k, [None] * 6)[li] if k in MANUAL else None
            if v is None:
                v = cache[lang].get(k) or cache['en'].get(k) or ''
            if any('\uac00' <= c <= '\ud7a3' for c in v):
                bad.append((lang, k, v))
                v = cache['en'].get(k, '')
            d[k] = v
        patt = [[p[0], p[1][li]] for p in PATT]
        src = ('/*! 꼬마일레븐 FC v142c — %s 사전. 화면 순회로 찾은 로마자 폴백(한국어 미번역) %d문장 + 숫자 패턴 %d. */\n'
               % (NAME[lang], len(d), len(patt)))
        src += "(function (global) {\n  var I = (global.DS || {}).I18N;\n  if (!I) { return; }\n"
        src += "  I.merge('%s', {\n" % CODE[lang] + body(d, li) + "\n  });\n"
        if patt:
            src += "  I.PATT['%s'] = (I.PATT['%s'] || []).concat([\n" % (CODE[lang], CODE[lang])
            src += ',\n'.join('    [%s, %s]' % (json.dumps(a, ensure_ascii=False), json.dumps(b, ensure_ascii=False)) for a, b in patt)
            src += "\n  ]);\n"
        src += "})(typeof window !== 'undefined' ? window : this);\n"
        p = os.path.join(ROOT, 'js/i18n', 'v142c-%s.js' % lang)
        if check:
            cur = open(p, encoding='utf-8').read() if os.path.exists(p) else ''
            print(lang, 'OK' if cur == src else 'DIFF')
            continue
        open(p, 'w', encoding='utf-8').write(src)
        print(lang, 'wrote', len(d), 'keys', len(src), 'bytes')
    if bad:
        print('한글 잔여 MT', len(bad))
        for b in bad[:20]:
            print('  ', b)


if __name__ == '__main__':
    main()
