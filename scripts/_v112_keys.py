# -*- coding: utf-8 -*-
"""v112 — 새로 쓴 한국어 문장 목록을 뽑아 JSON 으로 저장(번역 파일 생성용)."""
import io, json, re

OUT = 'scripts/_v112_keys.json'
keys = []

def add(s):
    s = s.strip()
    if s and s not in keys:
        keys.append(s)

# 1) 감독 50명
d = io.open('js/data.js', encoding='utf-8').read()
for m in re.finditer(r"tacticLine: '([^']*)',\n\s+style: '[^']*', story: '([^']*)'", d):
    add(m.group(1)); add(m.group(2))

# 2) 오프닝 4컷
g = io.open('js/game.js', encoding='utf-8').read()
op = g[g.index('var OP_CUTS = ['):g.index('var OP = {')]
for m in re.finditer(r"\n\s+t: '([^']*)',\n\s+p: '([^']*)' \}", op):
    add(m.group(1)); add(m.group(2))

# 3) 라커룸 이벤트 — desc + 선택지 이름
ev = g[g.index('var EVENT_POOL = ['):g.index('function eventDef(')]
for m in re.finditer(r"name: '([^']*)', desc: '([^']*)',\n\s+opts: \[(.*?)\] \}", ev, re.S):
    add(m.group(2))
    for o in re.finditer(r"\{ name: '([^']*)', fx:", m.group(3)):
        add(o.group(1))

# 4) v112 한 줄 평
v = io.open('js/v112.js', encoding='utf-8').read()
for m in re.finditer(r"^\s+'([^']{10,})',?$", v, re.M):
    if re.search(r'[\uac00-\ud7a3]', m.group(1)):
        add(m.group(1))

# 5) 창단식 비서 대사·힌트·결과 문구 (직접 적은 것)
MANUAL = [
 '감독님, 어느 나라에서 첫 휘슬을 불까요?',
 '국기 하나만 골라 주세요. 그 나라 1·2부 리그와 선수 이름이 알아서 만들어집니다. 나중에 새 게임에서 다시 고를 수 있는데, 여기서 바꾸시는 분은 아직 못 봤습니다.',
 '감독님, 지갑은 얇아도 이름은 길게 짓는 게 좋습니다. 우리 구단 이름과 유니폼부터 정하고 시작하실까요?',
 '이름은 [클럽 → 구단 꾸미기]에서 언제든 바꿀 수 있어요. 유니폼 색은 세탁해도 안 바뀝니다',
 '세 분 모두 동급이라 몸값은 같습니다. 전술 색만 다르니, 마음에 드는 색으로 고르세요.',
 '감독님과 같은 성향 선수를 3·5·7·9·11명 모으면 팀컬러 시너지(×1.5)가 붙습니다! 성향끼리 물고 물리는 상성도 있으니, 상대 색깔은 경기 전에 확인하세요 — 이기고 나서 확인하면 늦습니다.',
 '취임하시면 그 감독의 포메이션으로 첫 선발을 짜 드립니다. 감독 교체는 다음 이적시장에서요',
 '{n} 감독님과 함께할 다섯 명을 모셨습니다. 뽑기는 운이지만, 키우는 건 실력입니다. 직접 뒤집어 주세요!',
 '감독님, 다섯 명 모두 도장을 찍었습니다. 이제 남은 건 훈련과 커피값입니다. 진짜 시작이에요!',
 '구단명·유니폼·감독·선수까지 — 서류상으로는 완벽한 구단입니다. 이제 경기만 남았습니다',
 '무득점 — 오늘은 골대가 제일 바빴습니다. 다음 경기에서 만회하겠습니다',
 '감독님, 시간은 아직 있습니다! [공격적]으로 올려 한 번 몰아붙일까요? 관중석도 그걸 원합니다.',
 '감독님, 지금 이기고 있습니다. [수비적]으로 내려서 자물쇠를 채울까요?',
 '감독님, 동점입니다. 한 번만 더 밀면 이 경기는 우리 겁니다. [공격적]으로 갈까요?',
 '감독님, 상대 {0} {1}이 이제 걸어다닙니다! {2} 측면 돌파로 바꿀까요?',
]
for s in MANUAL:
    add(s)

json.dump(keys, io.open(OUT, 'w', encoding='utf-8'), ensure_ascii=False, indent=0)
print('keys', len(keys))
for k in keys:
    print('-', k)
