"""The release workflows stop on a tag or commit without a verified signature."""
import os
import subprocess
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parent.parent
SCRIPT = ROOT / '.github' / 'scripts' / 'verify_release_tag.sh'
WORKFLOWS = ('publish-to-pypi.yml', 'publish-docker.yml', 'chart.yml')

# fake gh: answers the three API calls from environment variables
FAKE_GH = '''#!/bin/sh
case "$2" in
  */git/ref/tags/*) echo "$REF_TYPE abc123" ;;
  */git/tags/abc123) echo "$TAG_VERIFIED $TAGGER" ;;
  */commits/*) echo "$COMMIT_VERIFIED $COMMITTER me@example.com" ;;
  *) echo "unexpected $2" >&2; exit 2 ;;
esac
'''


def run(tmp_path, ref_type='tag', tag_verified='true', commit_verified='true', committer='owner',
        tagger='me@example.com'):
    gh = tmp_path / 'gh'
    gh.write_text(FAKE_GH)
    gh.chmod(0o755)
    env = {'PATH': f'{tmp_path}:{os.environ["PATH"]}', 'GITHUB_REPOSITORY': 'o/r', 'GITHUB_REF_NAME': '9.9.9',
           'GITHUB_SHA': 'deadbeef', 'GITHUB_REPOSITORY_OWNER': 'owner', 'REF_TYPE': ref_type,
           'COMMITTER': committer, 'TAGGER': tagger, 'TAG_VERIFIED': tag_verified,
           'COMMIT_VERIFIED': commit_verified}
    return subprocess.run(['sh', str(SCRIPT)], env=env, capture_output=True, text=True, check=False)


def test_signed_tag_and_commit_pass(tmp_path):
    assert run(tmp_path).returncode == 0


@pytest.mark.parametrize('kwargs, message', [
    ({'ref_type': 'commit'}, 'not a signed annotated tag'),
    ({'tag_verified': 'false'}, 'tag 9.9.9 has no signature of owner'),
    ({'tagger': 'other@example.com'}, 'tag 9.9.9 has no signature of owner'),
    ({'commit_verified': 'false'}, 'commit deadbeef has no signature of owner'),
    ({'committer': 'someone'}, 'commit deadbeef has no signature of owner'),
])
def test_unsigned_release_stops(tmp_path, kwargs, message):
    result = run(tmp_path, **kwargs)
    assert result.returncode == 1
    assert message in result.stdout


@pytest.mark.parametrize('workflow', WORKFLOWS)
def test_every_release_workflow_checks_the_signature(workflow):
    assert '.github/scripts/verify_release_tag.sh' in (ROOT / '.github' / 'workflows' / workflow).read_text()
