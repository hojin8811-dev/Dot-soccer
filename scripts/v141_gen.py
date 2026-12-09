#!/usr/bin/env python3
"""v141 — 신규 스페셜 비서 2종(sp_11 김다정 · sp_12 한서진) 전신 5포즈 + 반신 1컷 생성.

  python3 scripts/v141_gen.py 0 4     # 작업 0~3만 (배치)
  python3 scripts/v141_gen.py         # 전부
결과: v141_gen/<name>.png (마젠타 #FF00FF 배경 전신) · v141_gen/<name>_bust.png (반신)

레퍼런스는 호진 님이 고른 시안(downloads/new-secs/sp11_chubby_preview.png · sp12_fierce_preview.png).
"""
import subprocess, sys, os

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
GEN = 'ds-v141/v141_gen'
PREV = {'sp_11': 'downloads/new-secs/sp11_chubby_preview.png',
        'sp_12': 'downloads/new-secs/sp12_fierce_preview.png'}

WHO = {
 'sp_11': ('a young Korean woman with a soft round chubby figure, short dark-brown bob with side-swept bangs, '
           'a small gold hair clip on one side, warm friendly brown eyes, rosy cheeks, a gentle warm smile, '
           'small gold cluster earrings',
           'a dark emerald-green tailored blazer with gold buttons and a gold circular club crest with a soccer ball on the left breast, '
           'a cream-ivory button blouse, a black pencil skirt, black rounded-toe pumps, and a dark clipboard held against her chest'),
 'sp_12': ('a tall slim young Korean woman with a fierce confident face, long wavy dark-brown hair, '
           'cat-eye make-up, dark sunglasses pushed up on top of her head, gold hoop earrings, a gold necklace',
           'a black leather jacket with dark emerald-green satin lapels and a gold club crest with a soccer ball, a black leather shirt underneath, '
           'a black leather mini skirt with a gold belt and a hanging gold chain, sheer black tights, black leather ankle boots with high heels'),
}

POSES = [
 ('full_1', 'she stands in a natural relaxed greeting pose, facing the camera, one hand holding her clipboard, a warm professional smile'),
 ('full_2', 'she is celebrating a victory: big bright smile, one arm raised high in a happy fist pump, the other hand at her waist, energetic posture'),
 ('full_3', 'she has a serious focused expression, holding a tablet in both hands and looking at it, analysing data, slight frown of concentration'),
 ('full_4', 'she gives an enthusiastic thumbs up with one hand and a confident wink, big cheerful smile'),
 ('full_5', 'she stands with her arms crossed over her chest, one hand holding a pen near her chin, thinking with a confident sly smile'),
]

TPL = ('Edit this character illustration. Keep EXACTLY the same character: {who}, wearing {wear}. '
       'Keep the same face, same hairstyle, same hair colour, same outfit colours, same semi-realistic painterly anime game-art style, '
       'same full-body head-to-toe framing and same lighting. Change only the pose and expression: {pose}. '
       'Place the character on a completely flat, uniform pure magenta #FF00FF background, no shadow, no gradient, no floor, '
       'no text, no border, no frame. Full body from the top of the head to the tips of the shoes, centred, vertical composition.')

BUST = ('Edit this character illustration. Keep EXACTLY the same character: {who}, wearing {wear}. '
        'Crop her as a chest-up bust portrait (waist-up is too low — show the head, shoulders and upper chest), '
        'facing the camera with a warm confident smile, one hand near her collar. '
        'Background: a soft dark emerald-green club office at night with warm gold bokeh lights and a blurred trophy cabinet, '
        'cinematic rim light. Same semi-realistic painterly anime game-art style, same colours. '
        'Square 1:1 composition, no text, no border, no frame.')


def jobs():
    out = []
    for i, sid in enumerate(('sp_11', 'sp_12')):
        who, wear = WHO[sid]
        for key, pose in POSES:
            out.append(('%s_%s' % (sid, key), TPL.format(who=who, wear=wear, pose=pose), PREV[sid]))
        out.append((sid + '_bust', BUST.format(who=who, wear=wear), '%s/%s_full_1.png' % (GEN, sid)))
    return out


def main():
    os.makedirs(os.path.join('/workspace', GEN), exist_ok=True)
    js = jobs()
    a = int(sys.argv[1]) if len(sys.argv) > 1 else 0
    b = int(sys.argv[2]) if len(sys.argv) > 2 else len(js)
    ok = 0
    for name, prompt, ref in js[a:b]:
        out = os.path.join(GEN, name + '.png')
        if os.path.exists(os.path.join('/workspace', out)) and os.path.getsize(os.path.join('/workspace', out)) > 10000:
            print('skip', name); ok += 1; continue
        cmd = ['images', prompt, '--edit', ref, '--out', out]
        r = subprocess.run(cmd, cwd='/workspace', capture_output=True, text=True)
        good = '"ok": true' in r.stdout
        print(('OK   ' if good else 'FAIL ') + name + ('' if good else ' ' + (r.stdout + r.stderr).strip()[-200:]), flush=True)
        ok += good
    print('done %d/%d' % (ok, b - a))


if __name__ == '__main__':
    main()
