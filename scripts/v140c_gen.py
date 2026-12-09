#!/usr/bin/env python3
"""v140c — 비서 12명 전신 4·5번(포즈 2종) 생성.

  python3 scripts/v140c_gen.py 0 4     # 0~3번 작업만 실행 (배치)
  python3 scripts/v140c_gen.py         # 전부
결과: v140c_gen/<name>_full_<n>.png  (마젠타 #FF00FF 배경)
"""
import subprocess, sys, os, json

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
GEN = os.path.join(REPO, 'v140c_gen')

CHARS = {
 'sec_haneul': dict(who='a young Korean businesswoman with brown hair in a low ponytail with side-swept bangs, round glasses',
   wear='a white blouse, a dark emerald-green blazer, a cream ivory A-line midi dress and beige patent high heels',
   ref='assets/secretaries/sec_haneul_full.webp'),
 'sec_junho': dict(who='a young Korean man with short black hair',
   wear='a dark navy suit, a white shirt, a dark necktie, a gold club crest on the breast pocket, an ID card lanyard and black dress shoes',
   ref='assets/secretaries/sec_junho_full_1.webp'),
 'sp_01': dict(who='a young Korean businesswoman with black hair in a low bun',
   wear='a black tailored suit jacket with a white shirt and white bow tie, a black pencil skirt, black pumps and a gold club crest on the jacket',
   ref='assets/secretaries/sp_01_full_1.webp'),
 'sp_02': dict(who='a young Korean cheerleader with brown hair in a high ponytail tied with green and red ribbons',
   wear='a white cropped top with emerald-green trim, an emerald-green pleated mini skirt, white gloves, white chunky sneakers with green accents and pom-poms',
   ref='assets/secretaries/sp_02_full_1.webp'),
 'sp_03': dict(who='a young Korean woman with a short silver-mint bob haircut',
   wear='a white dress shirt, a black necktie, a black blazer, black slim trousers and black loafers',
   ref='assets/secretaries/sp_03_full_1.webp'),
 'sp_04': dict(who='a young Korean woman with brown hair in a ponytail with a colorful scrunchie',
   wear='an emerald-green tracksuit jacket with white side stripes, matching emerald track pants and white sneakers',
   ref='assets/secretaries/sp_04_full_1.webp'),
 'sp_05': dict(who='a young Korean woman with long wavy auburn red hair',
   wear='a cream-white blazer, a dark green top, a cream pencil skirt and nude high heels',
   ref='assets/secretaries/sp_05_full_1.webp'),
 'sp_06': dict(who='a young Korean woman with long silver-white hair',
   wear='a beige trench coat, a black turtleneck, black slim trousers and black boots',
   ref='assets/secretaries/sp_06_full_1.webp'),
 'sp_07': dict(who='a young Korean woman with a short brown bob haircut',
   wear='a dark green sports jersey with white collar trim and a club crest, dark green shorts and white sneakers',
   ref='assets/secretaries/sp_07_full_1.webp'),
 'sp_08': dict(who='a young Korean woman with long blonde hair and a headband',
   wear='a light gray blazer, a gray pencil skirt and a dark green blouse',
   ref='assets/secretaries/sp_08_full_1.webp'),
 'sp_09': dict(who='a young Korean woman with brown hair in a ponytail and a green-and-white sporty headband',
   wear='a dark emerald-green zip-up track jacket with white trim, matching emerald leggings and white sneakers',
   ref='assets/secretaries/sp_09_full_1.webp'),
 'sp_10': dict(who='a young Korean woman with long wavy salmon-pink hair',
   wear='a long white gown with gold embroidery over a pale green vest, and gold high heels',
   ref='assets/secretaries/sp_10_full_1.webp'),
}

POSE4 = [
 'she is celebrating a victory: big bright smile, one arm raised high in a happy fist pump, the other hand relaxed at her side',
 'she is cheering happily: wide joyful smile, both hands giving a thumbs up at chest height, shoulders lifted',
 'she is celebrating: laughing with delight, one arm raised in a V sign, weight on one leg, energetic posture',
 'she is giving an enthusiastic thumbs up with one hand and a confident wink, big smile',
 'she is clapping her hands together in celebration with a bright happy smile',
 'she is celebrating with one fist raised in triumph and a proud wide smile',
]
POSE4_JUNHO = [
 'he is celebrating a victory: big bright smile, one arm raised high in a happy fist pump, the other hand relaxed at his side',
 'he is cheering happily: wide joyful smile, both hands giving a thumbs up at chest height, shoulders lifted',
 'he is celebrating: laughing with delight, one arm raised in a V sign, energetic posture',
 'he is giving an enthusiastic thumbs up with one hand and a confident grin',
 'he is clapping his hands together in celebration with a bright happy smile',
 'he is celebrating with one fist raised in triumph and a proud wide smile',
]
POSE5 = [
 'she has a serious thoughtful expression: holding a tablet in one hand, the other hand touching her chin in analysis, looking slightly down at the tablet',
 'she has a calm focused expression, arms crossed over her chest while thinking, eyes looking up slightly',
 'she is concentrating on a tactical clipboard held in both hands, serious professional expression',
 'she has a slightly tired, apologetic expression after a loss, one hand raised to her head, shoulders slightly lowered',
 'she is presenting an analysis: one hand holding a document, the other pointing at it, focused serious face',
 'she is standing with one hand on her hip and the other holding a pen near her chin, frowning slightly in thought',
]

TPL = ('Edit this character illustration. Keep EXACTLY the same character: {who}, wearing {wear}. '
       'Keep the same face, same hairstyle, same hair color, same outfit colors, same painterly anime game-art style, '
       'same full-body head-to-toe framing and same lighting. Change only the pose and expression: {pose}. '
       'Place the character on a completely flat, uniform pure magenta #FF00FF background, no shadow, no gradient, no floor, '
       'no text, no border, no frame. Full body from the top of the head to the tips of the shoes, centered, vertical composition.')


def jobs():
    out = []
    for i, (name, c) in enumerate(CHARS.items()):
        p4 = (POSE4_JUNHO if name == 'sec_junho' else POSE4)[i % 6]
        p5 = POSE5[i % 6]
        out.append((name, 4, TPL.format(who=c['who'], wear=c['wear'], pose=p4), c['ref']))
        out.append((name, 5, TPL.format(who=c['who'], wear=c['wear'], pose=p5), c['ref']))
    return out


def main():
    os.makedirs(GEN, exist_ok=True)
    js = jobs()
    a = int(sys.argv[1]) if len(sys.argv) > 1 else 0
    b = int(sys.argv[2]) if len(sys.argv) > 2 else len(js)
    ok = 0
    for name, n, prompt, ref in js[a:b]:
        out = os.path.join(GEN, f'{name}_full_{n}.png')
        if os.path.exists(out) and os.path.getsize(out) > 10000:
            print('skip', out); ok += 1; continue
        cmd = ['images', prompt, '--edit', 'ds-v140c/' + ref, '--out', 'ds-v140c/v140c_gen/' + os.path.basename(out)]
        r = subprocess.run(cmd, cwd='/workspace', capture_output=True, text=True)
        good = '"ok": true' in r.stdout
        print(('OK   ' if good else 'FAIL ') + f'{name}_{n} ' + (r.stdout.strip()[-120:] if not good else ''))
        ok += good
    print(f'done {ok}/{b-a}')


if __name__ == '__main__':
    main()
