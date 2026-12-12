#!/usr/bin/env python3
"""v152 배포 — GitHub Git Data API 로 blob→tree→commit→ref.
블롭 업로드는 재개 가능(shas 캐시) — 시간이 모자라면 다시 실행하면 이어서 올린다.
  python3 scripts/v152_push.py
"""
import base64, json, os, subprocess, glob

REPO = 'hojin8811-dev/Dot-soccer'
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BRANCH = 'main'
CACHE = '/workspace/ds-v152-work/blobs_v152.json'
MSG = os.environ.get('MSG') or (
    "feat(v152): 비서 14명 전신 7포즈(동작 2종씩 신규 28컷) + 기존 70컷 흰 공백/머리카락 틈 누끼 재정리 + "
    "선수 초상화 41장 표정·포즈 다양화(head 동시 교체) + v151d-zhtw 언어 키 zhtw→zh-TW 오타 수정 "
    "① 비서: 실루엣 회색 테·머리카락 사이 흰 덩어리 제거(두꺼운 흰 옷·수건·눈은 보존), "
    "마젠타 크로마키로 신규 28컷 생성 후 높이 1071 정규화, data.js fullArts 7컷·sw 프리캐시 28컷. "
    "② 초상화: 700장 중 41장(필드 36·GK 4) 재생성 — 팔짱/지목/땀 닦기/양말 당기기/리프팅/환호/찡그림/눈 가림/어깨너머/웅크림 + GK 다이빙·지시·펀칭·웅크림, "
    "400×400(내용 390px·중심 200,200) 정규화 + head 자동 크롭(특이 자세 6장 수동). "
    "③ v151d-zhtw.js I.merge(\"zhtw\") → I.merge(\"zh-TW\"). "
    "검증: 로컬 844×390 실클릭 — 28컷 로드 OK, 비서 무대/마이팀 head 실화면 확인, SW 프리캐시 318(신규 28 포함), "
    "zh-TW '球員 17+1⭐/18'·'克服了低潮！' 확인, 콘솔 오류 0·404 0 · ?v=152&b=179 · CACHE dot-soccer-v152-20261212-1")

FILES = ['index.html', 'sw.js', 'js/data.js', 'js/i18n/v151d-zhtw.js', 'HANDOFF.md']
for p in sorted(glob.glob(os.path.join(ROOT, 'assets/secretaries/*full*.webp'))):
    FILES.append(os.path.relpath(p, ROOT))
for p in sorted(glob.glob(os.path.join(ROOT, 'assets/portraits/p*.png'))) + \
         sorted(glob.glob(os.path.join(ROOT, 'assets/portraits/head/p*.png'))):
    FILES.append(os.path.relpath(p, ROOT))
# 초상화는 이번에 바꾼 41장만
CHANGED = set(int(x) for x in os.environ.get('PORTRAIT_IDS',
    '5,22,39,56,73,90,107,124,141,158,175,192,209,226,243,260,277,294,295,296,297,399,416,433,450,467,484,501,518,535,552,569,586,603,620,637,654,671,688,700').split(','))


def keep(rel):
    if '/portraits/' in rel and rel.endswith('.png'):
        n = os.path.basename(rel)
        try:
            v = int(n[1:].split('.')[0])
        except ValueError:
            return False
        return v in CHANGED
    return True


FILES = [f for f in FILES if keep(f)]
FILES.append('scripts/v152_push.py')


def gh(args, payload=None):
    cmd = ['gh', 'api'] + args
    if payload is not None:
        p = subprocess.run(cmd + ['--input', '-'], input=json.dumps(payload), capture_output=True, text=True)
    else:
        p = subprocess.run(cmd, capture_output=True, text=True)
    if p.returncode != 0:
        raise SystemExit('gh api failed: ' + p.stderr[:800])
    out = p.stdout.strip()
    return json.loads(out) if out else {}


def main():
    cache = json.load(open(CACHE)) if os.path.exists(CACHE) else {}
    head = gh(['repos/%s/git/ref/heads/%s' % (REPO, BRANCH)])['object']['sha']
    print('head', head, 'files', len(FILES), 'cached', len(cache), flush=True)
    todo = [f for f in FILES if f not in cache]
    for rel in todo:
        path = os.path.join(ROOT, rel)
        if not os.path.exists(path):
            raise SystemExit('missing ' + rel)
        data = open(path, 'rb').read()
        b = gh(['repos/%s/git/blobs' % REPO, '-X', 'POST'],
               {'content': base64.b64encode(data).decode('ascii'), 'encoding': 'base64'})
        cache[rel] = b['sha']
        json.dump(cache, open(CACHE, 'w'))
        print(' blob', rel, len(data), b['sha'][:8], flush=True)
    tree = [{'path': rel, 'mode': '100644', 'type': 'blob', 'sha': cache[rel]} for rel in FILES]
    nt = gh(['repos/%s/git/trees' % REPO, '-X', 'POST'], {'base_tree': head, 'tree': tree})
    print('tree', nt['sha'], flush=True)
    commit = gh(['repos/%s/git/commits' % REPO, '-X', 'POST'],
                {'message': MSG, 'tree': nt['sha'], 'parents': [head]})
    print('commit', commit['sha'], flush=True)
    upd = gh(['repos/%s/git/refs/heads/%s' % (REPO, BRANCH), '-X', 'PATCH'],
             {'sha': commit['sha'], 'force': False})
    print('ref', upd['object']['sha'], flush=True)


main()
