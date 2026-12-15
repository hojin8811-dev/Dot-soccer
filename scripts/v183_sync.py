#!/usr/bin/env python3
"""로컬 작업본(무 .git 체크아웃)을 원격 main 트리와 해시 대조하고, 다른 파일만 내려받는다.

  python3 scripts/v183_sync.py            # 대조만
  python3 scripts/v183_sync.py --pull     # 다른/없는 파일 내려받기
"""
import base64, hashlib, json, os, subprocess, sys

REPO = 'hojin8811-dev/Dot-soccer'
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def gh(args):
    p = subprocess.run(['gh', 'api'] + args, capture_output=True, text=True)
    if p.returncode != 0:
        raise SystemExit('gh api failed: ' + p.stderr[:400])
    return p.stdout


def blob_sha(data):
    h = hashlib.sha1()
    h.update(b'blob %d\0' % len(data))
    h.update(data)
    return h.hexdigest()


def walk_tree(sha, prefix=''):
    out = []
    data = json.loads(gh(['repos/%s/git/trees/%s' % (REPO, sha)]))
    for e in data['tree']:
        if e['type'] == 'tree':
            out.extend(walk_tree(e['sha'], prefix + e['path'] + '/'))
        elif e['type'] == 'blob':
            out.append((prefix + e['path'], e['sha'], e.get('size', 0)))
    return out


head = json.loads(gh(['repos/%s/git/ref/heads/main' % REPO]))['object']['sha']
commit = json.loads(gh(['repos/%s/git/commits/%s' % (REPO, head)]))
print('remote head', head[:8], commit['message'].split('\n')[0][:80])
entries = walk_tree(commit['tree']['sha'])
print('remote blobs', len(entries))

pull = '--pull' in sys.argv
missing, differ, same = [], [], 0
for path, sha, size in entries:
    local = os.path.join(ROOT, path)
    if not os.path.exists(local):
        missing.append((path, sha))
        continue
    if blob_sha(open(local, 'rb').read()) == sha:
        same += 1
    else:
        differ.append((path, sha))
print('same', same, 'differ', len(differ), 'missing', len(missing))
for p, s in differ[:60]:
    print('  D', p, s[:8])
for p, s in missing[:60]:
    print('  M', p, s[:8])

if pull:
    for path, sha in differ + missing:
        obj = json.loads(gh(['repos/%s/git/blobs/%s' % (REPO, sha)]))
        data = base64.b64decode(obj['content'])
        dst = os.path.join(ROOT, path)
        os.makedirs(os.path.dirname(dst), exist_ok=True)
        open(dst, 'wb').write(data)
        print('  pulled', path, len(data))
