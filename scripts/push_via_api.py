#!/usr/bin/env python3
"""로컬 partial clone 에서 git commit 이 막힐 때(프로미서 blob 413) GitHub API 로 커밋을 만든다.

  python3 scripts/push_via_api.py "커밋 메시지 제목" [본문파일]

바뀐 파일(HEAD 대비)만 blob 으로 올리고, e4ca… 기준 트리에 얹어 커밋한 뒤 main 을 옮긴다.
"""
import base64, json, subprocess, sys, os

REPO_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OWNER_REPO = 'hojin8811-dev/Dot-soccer'


def sh(cmd, **kw):
    return subprocess.run(cmd, shell=True, cwd=REPO_DIR, capture_output=True, text=True, **kw)


def gh(args, stdin=None):
    r = subprocess.run('gh api ' + args, shell=True, cwd=REPO_DIR, input=stdin, capture_output=True, text=True)
    if r.returncode != 0:
        raise SystemExit('gh api 실패: ' + (r.stderr or r.stdout)[:400])
    return r.stdout


msg = sys.argv[1]
body = open(sys.argv[2], encoding='utf-8').read() if len(sys.argv) > 2 else ''
# 부모는 항상 원격 main 의 현재 커밋(로컬 HEAD 가 낡았을 수 있다)
ref = json.loads(gh('repos/%s/git/refs/heads/main' % OWNER_REPO))
parent = ref['object']['sha']
base_tree = json.loads(gh('repos/%s/git/commits/%s' % (OWNER_REPO, parent)))['tree']['sha']
# 로컬 작업트리에서 바뀐 파일 — 원격 부모 트리와 다른 파일만(편집한 파일 목록을 직접 준다)
files = [f for f in sh('git diff --name-only HEAD').stdout.split('\n') if f.strip()]
if os.environ.get('FILES'):
    files = [x for x in os.environ['FILES'].split(',') if x.strip()]
print('parent', parent, '· tree', base_tree, '· files', len(files))

entries = []
for f in files:
    path = os.path.join(REPO_DIR, f)
    data = open(path, 'rb').read()
    payload = json.dumps({'content': base64.b64encode(data).decode(), 'encoding': 'base64'})
    out = gh('--method POST repos/%s/git/blobs --input -' % OWNER_REPO, stdin=payload)
    sha = json.loads(out)['sha']
    entries.append({'path': f, 'mode': '100644', 'type': 'blob', 'sha': sha})
    print('  blob', f, sha[:8])

tree_payload = json.dumps({'base_tree': base_tree, 'tree': entries})
new_tree = json.loads(gh('--method POST repos/%s/git/trees --input -' % OWNER_REPO, stdin=tree_payload))['sha']
print('new tree', new_tree)

commit_payload = json.dumps({'message': msg + ('\n\n' + body if body else ''), 'tree': new_tree, 'parents': [parent]})
new_commit = json.loads(gh('--method POST repos/%s/git/commits --input -' % OWNER_REPO, stdin=commit_payload))['sha']
print('new commit', new_commit)

ref_payload = json.dumps({'sha': new_commit, 'force': False})
print(gh('--method PATCH repos/%s/git/refs/heads/main --input -' % OWNER_REPO, stdin=ref_payload))
print('PUSHED', new_commit)
