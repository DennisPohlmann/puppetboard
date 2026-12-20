import base64
import hashlib
import re
import tomllib

import pytest
from pathlib import Path

PYPROJECT = Path(__file__).resolve().parent.parent / 'pyproject.toml'


def _names(specs):
    return {spec.split('>')[0].split('<')[0].split('=')[0].strip().lower() for spec in specs}


def test_plain_install_brings_asgi_and_mcp():
    project = tomllib.loads(PYPROJECT.read_text())['project']
    assert {'gunicorn', 'mcp', 'a2wsgi'} <= _names(project['dependencies'])


def test_gunicorn_floor_has_the_asgi_worker():
    # '-k asgi' exists since gunicorn 24.0; an older one cannot serve puppetboard.asgi:app
    deps = tomllib.loads(PYPROJECT.read_text())['project']['dependencies']
    assert any(dep.replace(' ', '').startswith('gunicorn>=24') for dep in deps)


def test_mcp_extra_kept_as_empty_alias():
    project = tomllib.loads(PYPROJECT.read_text())['project']
    assert project['optional-dependencies']['mcp'] == []


def test_docs_name_only_the_asgi_entry_point():
    root = PYPROJECT.parent
    docs = [p for p in root.rglob('*.md') if p.name != 'CHANGELOG.md' and not {'venv', '.venv', 'node_modules', 'dist'} & set(p.parts)]
    for doc in docs:
        text = doc.read_text()
        assert 'puppetboard.app:app' not in text, doc
        assert 'flask --app' not in text, doc


@pytest.mark.parametrize('name', ['wsgi.py', 'HISTORY.md', 'settings.py.sample', '.pre-commit-config.yaml', 'poetry.lock', 'setup.cfg'])
def test_removed_leftover_files_stay_gone(name):
    assert not (PYPROJECT.parent / name).exists()


def test_dropped_test_dependencies_stay_out():
    pins = {line.split('==')[0].strip() for line in (PYPROJECT.parent / 'requirements-test.txt').read_text().splitlines()}
    for name in ('pep8', 'cov-core', 'mock', 'types-toml', 'types-setuptools', 'pytest-pylint'):
        assert name not in pins, name


def test_requirements_files_are_the_only_dependency_pins():
    assert 'group' not in tomllib.loads(PYPROJECT.read_text())['tool']['poetry']
    for workflow in (PYPROJECT.parent / '.github' / 'workflows').glob('*.yml'):
        assert 'poetry' not in workflow.read_text(), workflow


def test_workflows_do_not_trigger_on_master():
    for workflow in (PYPROJECT.parent / '.github' / 'workflows').glob('*.yml'):
        assert '- master' not in workflow.read_text(), workflow


def test_vendored_scalar_matches_third_party_version():
    root = PYPROJECT.parent
    row = next(line for line in (root / 'THIRD_PARTY.md').read_text().splitlines() if 'libs/scalar/' in line)
    version = row.split('|')[2].strip()
    bundle = (root / 'puppetboard' / 'static' / 'libs' / 'scalar' / 'standalone.js').read_text()
    assert f'@scalar/api-reference@{version}`' in bundle


def test_offline_libs_match_their_integrity_hashes():
    # a lib update that forgets the SRI hash breaks the page silently in the browser
    static = PYPROJECT.parent / 'puppetboard' / 'static'
    offline = (PYPROJECT.parent / 'puppetboard' / 'templates' / '_static_offline.html').read_text()
    pairs = re.findall(r"filename='(libs/[^']+)'\) ?}}[\"'] +integrity=\"(sha512-[^\"]+)\"", offline)
    assert len(pairs) == 12
    for path, sri in pairs:
        digest = base64.b64encode(hashlib.sha512((static / path).read_bytes()).digest()).decode()
        assert sri == f'sha512-{digest}', path


def test_online_and_offline_libs_use_the_same_files():
    templates = PYPROJECT.parent / 'puppetboard' / 'templates'
    online = set(re.findall(r'integrity="(sha512-[^"]+)"', (templates / '_static_online.html').read_text()))
    offline = set(re.findall(r'integrity="(sha512-[^"]+)"', (templates / '_static_offline.html').read_text()))
    assert online == offline


@pytest.mark.parametrize('component, path', [
    ('DataTables', 'datatables.net/dataTables.min.js'),
    ('DataTables Buttons', 'datatables.net-buttons/dataTables.buttons.min.js'),
])
def test_vendored_datatables_match_third_party_version(component, path):
    root = PYPROJECT.parent
    row = next(line for line in (root / 'THIRD_PARTY.md').read_text().splitlines()
               if line.startswith(f'| {component} |'))
    version = row.split('|')[2].strip()
    assert f' {version}' in (root / 'puppetboard' / 'static' / 'libs' / path).read_text()[:200]
    assert f'/{path.split("/")[0]}/{version}/' in (root / 'puppetboard' / 'templates' / '_static_online.html').read_text()


def test_docs_screenshots_exist():
    root = PYPROJECT.parent
    shots = set()
    for doc in [root / 'README.md', *(root / 'docs').glob('*.md')]:
        shots.update(re.findall(r'screenshots/([\w.-]+\.png)\)', doc.read_text()))
    assert 'nodes_phone.png' in shots
    assert not [name for name in shots if not (root / 'screenshots' / name).is_file()]


def test_image_scan_runs_daily():
    # base image fixes land without a push; only a scheduled rescan closes their alerts
    workflow = (PYPROJECT.parent / '.github' / 'workflows' / 'security_scanning.yml').read_text()
    assert "schedule:\n    - cron: '17 5 * * *'" in workflow


def test_image_runs_without_a_shell():
    # BusyBox CVEs keep coming: the run-time stage has no shell, so every command it runs must be exec form
    dockerfile = (PYPROJECT.parent / 'Dockerfile').read_text()
    assert re.findall(r'^FROM (\S+)', dockerfile, re.M)[-1] == 'scratch'
    runtime = dockerfile.rsplit('FROM scratch', 1)[1]
    assert not re.search(r'^RUN ', runtime, re.M)
    for line in re.findall(r'^(?:ENTRYPOINT|CMD|HEALTHCHECK) .*', runtime, re.M):
        assert re.search(r'(^|CMD )\[', line.split(' ', 1)[1]) or line.startswith('HEALTHCHECK NONE'), line
    assert 'busybox' not in dockerfile.split('FROM scratch')[0].split('apk add', 1)[1].split('\n\n')[0]


def test_requirements_pins_satisfy_pyproject_ranges():
    # a major bump in the pins (e.g. pypuppetdb 4) that forgets the pyproject range breaks 'pip install puppetboard-extended'
    from packaging.requirements import Requirement
    from packaging.utils import canonicalize_name
    ranges = {canonicalize_name((r := Requirement(dep)).name): r.specifier for dep in tomllib.loads(PYPROJECT.read_text())['project']['dependencies']}
    checked = set()
    for pins in ('requirements.txt', 'requirements-docker.txt'):
        for line in (PYPROJECT.parent / pins).read_text().splitlines():
            name, _, version = line.partition('==')
            if (name := canonicalize_name(name)) in ranges:
                assert ranges[name].contains(version), line
                checked.add(name)
    assert checked == set(ranges)


def test_every_requirement_is_pinned():
    # an unpinned test dependency would run whatever PyPI serves inside the publish job
    for req in PYPROJECT.parent.glob('requirements*.txt'):
        for line in req.read_text().splitlines():
            line = line.split('#')[0].strip()
            if line and not line.startswith(('-r', '--hash')):
                assert '==' in line, f'{req.name}: {line}'


def test_release_lock_matches_the_pins():
    # the publish job installs only the hashed lock: a pin bumped without 'pip-compile' would release untested versions
    from packaging.utils import canonicalize_name

    def pins(name):
        for line in (PYPROJECT.parent / name).read_text().splitlines():
            line = line.split('#')[0].strip().rstrip('\\').strip()
            if '==' in line:
                pkg, _, version = line.partition('==')
                yield canonicalize_name(pkg), version

    lock = dict(pins('requirements-release.txt'))
    for name in ('requirements.txt', 'requirements-docker.txt', 'requirements-test.txt'):
        for pkg, version in pins(name):
            assert lock.get(pkg) == version, f'{name}: {pkg}=={version}, requirements-release.txt: {lock.get(pkg)}'
    assert {'build', 'poetry-core'} <= set(lock)
    # the image lock (Dockerfile) holds the runtime pins in the same versions
    image = dict(pins('requirements-image.txt'))
    for name in ('requirements.txt', 'requirements-docker.txt'):
        for pkg, version in pins(name):
            assert image.get(pkg) == version, f'{name}: {pkg}=={version}, requirements-image.txt: {image.get(pkg)}'
    assert image['poetry-core'] == lock['poetry-core']
    # the Docker build and source installs build with the backend from pyproject: the same pinned version
    assert tomllib.loads(PYPROJECT.read_text())['build-system']['requires'] == [f"poetry-core=={lock['poetry-core']}"]


def test_release_version_is_the_same_everywhere():
    # RELEASE.md step 1: the chart README install command was left at an old version in 9.9.0
    version = tomllib.loads(PYPROJECT.read_text())['project']['version']
    chart = PYPROJECT.parent / 'charts' / 'puppetboard'
    chart_yaml = (chart / 'Chart.yaml').read_text()
    assert f'\nversion: {version}\n' in chart_yaml
    assert f'\nappVersion: "{version}"\n' in chart_yaml
    assert f'ghcr.io/dennispohlmann/puppetboard:{version}' in (chart / 'tests' / 'deployment_test.yaml').read_text()
    assert f'--version {version} ' in (chart / 'README.md').read_text()
