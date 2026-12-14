"""Every push to main publishes :edge, only from a commit the owner signed; :latest stays with releases."""
import os
import subprocess
from pathlib import Path

import pytest
import yaml

ROOT = Path(__file__).resolve().parent.parent
SCRIPT = ROOT / '.github' / 'scripts' / 'verify_signed_commit.sh'
WORKFLOW = ROOT / '.github' / 'workflows' / 'publish-docker.yml'


def run(tmp_path, verified='true', committer='owner'):
    gh = tmp_path / 'gh'
    gh.write_text(f'#!/bin/sh\necho "{verified} {committer}"\n')
    gh.chmod(0o755)
    env = {'PATH': f'{tmp_path}:{os.environ["PATH"]}', 'GITHUB_REPOSITORY': 'o/r', 'GITHUB_SHA': 'deadbeef',
           'GITHUB_REPOSITORY_OWNER': 'owner'}
    return subprocess.run(['sh', str(SCRIPT)], env=env, capture_output=True, text=True, check=False)


def test_signed_commit_passes(tmp_path):
    assert run(tmp_path).returncode == 0


@pytest.mark.parametrize('kwargs', [{'verified': 'false'}, {'committer': 'someone'}])
def test_unsigned_commit_stops(tmp_path, kwargs):
    result = run(tmp_path, **kwargs)
    assert result.returncode == 1
    assert 'commit deadbeef has no signature of owner' in result.stdout


def jobs():
    return yaml.safe_load(WORKFLOW.read_text())['jobs']


def test_edge_runs_only_on_main_and_checks_the_signature():
    edge = jobs()['edge']
    assert edge['if'] == "github.ref == 'refs/heads/main'"
    runs = [step.get('run', '') for step in edge['steps']]
    assert '.github/scripts/verify_signed_commit.sh' in runs
    push = edge['steps'][-1]['with']
    assert push['tags'].splitlines() == ['ghcr.io/dennispohlmann/puppetboard:edge',
                                    'ghcr.io/dennispohlmann/puppetboard:sha-${{ github.sha }}']


def test_latest_and_versions_only_from_release_tags():
    release = jobs()['build-and-push-container']
    assert release['if'] == "github.ref_type == 'tag'"
    assert ':latest' in release['steps'][-1]['with']['tags']
