#!/usr/bin/env python3
"""v141 — 8대 장면 일러스트(STORY_ART 계열) 생성.

  python3 scripts/v141_story.py 0 3
결과: v141_gen/story-<name>.png (900×600 로 저장은 v141_story_key.py)
화풍 기준은 기존 assets/story/story-*.webp (따뜻한 페인터리 애니, 2.5등신, 에메랄드+골드) —
  실내 장면은 story-callup(감독실), 야외/경기장 장면은 story-retire(경기장)를 --edit 레퍼런스로 쓴다.
"""
import subprocess, sys, os

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
GEN = 'ds-v141/v141_gen'
REF_IN = 'ds-v141/assets/story/story-callup.webp'
REF_OUT = 'ds-v141/assets/story/story-retire.webp'

STYLE = ('Match EXACTLY the same art style as the reference image: warm painterly anime game illustration, '
         'soft golden rim light, rich emerald-green and gold colour palette, characters with big expressive eyes '
         'and slightly stylised proportions (about 2.5 heads tall), detailed cinematic background, no text, no logo. '
         'A completely different scene and different characters are allowed — keep only the style, the brushwork, '
         'the lighting and the colour grading. Wide 3:2 landscape composition.')

JOBS = [
 ('negotiate', REF_IN,
  'A football transfer negotiation at night. A confident middle-aged club director in a dark green suit sits across a '
  'polished wooden table from a slick young player agent in a sharp black suit with a gold chain; the agent slides a '
  'contract across the table with one finger while the director leans back with a calm smile holding a pen. '
  'Papers, a tablet and two cups of coffee on the table, glass wall behind them showing a floodlit stadium.'),
 ('signed', REF_IN,
  'An official signing ceremony in the club office. A young new player in a green-and-white club shirt holds up his new '
  'emerald club jersey with both hands, beaming, while the club director in a dark suit shakes his hand and a club '
  'secretary claps beside them. Camera flashes, a green club banner and a trophy cabinet behind.'),
 ('champion', REF_OUT,
  'A league title celebration on the pitch at night. A group of small chibi football players in emerald-green kit lift a '
  'big golden trophy together, confetti and champagne spray in the air, fireworks and packed stands behind them, a coach '
  'in a green jacket cheering with both fists raised.'),
 ('contract', REF_IN,
  'A manager contract signing in the club president\u2019s office. A determined man in a green tracksuit sits at a wide desk '
  'signing a contract with a gold pen, the club president in a suit shaking his other hand across the desk, a small '
  'emerald club flag and framed shirts on the wall, warm morning light through tall windows.'),
 ('bigmatch', REF_OUT,
  'The players walk out of the dressing-room tunnel into a floodlit stadium before a huge cup final. Small chibi players '
  'in emerald-green kit and white shorts file out side by side, arms around each other\u2019s shoulders, a captain leading '
  'with the ball under his arm, glaring floodlights and a wall of green-and-white flags in the stands, dramatic fog '
  'and a coach watching from behind.'),
 ('worldcup', REF_OUT,
  'A national-team send-off at a packed stadium. Small chibi players in white kits with a red-and-blue taegeuk-style '
  'circular emblem on the chest stand in a line with hands over their hearts, a huge crowd waving flags of many nations, '
  'confetti, bright sunset light and a coach in a dark coat standing proudly in front.'),
 ('clubwc', REF_OUT,
  'A club world championship send-off. Small chibi players in emerald-green club kit stand in a tight huddle in the '
  'centre circle of a giant stadium, a globe-shaped tournament banner and flags of many countries around the stands, '
  'several rival teams visible in the distance warming up, dramatic night floodlights and gold confetti.'),
 ('promote', REF_IN,
  'A manager promotion award ceremony on a small stage in the club auditorium. A proud man in a green club jacket holds '
  'up a golden manager-licence plaque and a medal while a club president in a suit claps and a secretary holds a folder, '
  'golden spotlights, an emerald curtain and a banner behind them, confetti falling.'),
]


def main():
    os.makedirs(os.path.join('/workspace', GEN), exist_ok=True)
    a = int(sys.argv[1]) if len(sys.argv) > 1 else 0
    b = int(sys.argv[2]) if len(sys.argv) > 2 else len(JOBS)
    ok = 0
    for name, ref, scene in JOBS[a:b]:
        out = os.path.join(GEN, 'story-%s.png' % name)
        if os.path.exists(os.path.join('/workspace', out)) and os.path.getsize(os.path.join('/workspace', out)) > 10000:
            print('skip', name); ok += 1; continue
        prompt = scene + ' ' + STYLE
        r = subprocess.run(['images', prompt, '--edit', ref, '--out', out], cwd='/workspace', capture_output=True, text=True)
        good = '"ok": true' in r.stdout
        print(('OK   ' if good else 'FAIL ') + name + ('' if good else ' ' + (r.stdout + r.stderr).strip()[-200:]), flush=True)
        ok += good
    print('done %d/%d' % (ok, b - a))


if __name__ == '__main__':
    main()
