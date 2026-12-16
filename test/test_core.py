from textwrap import dedent

import pytest

from puppetboard.core import get_friendly_error


@pytest.mark.parametrize("raw_message,friendly_message", [
    ("Could not retrieve catalog from remote server: Error 500 on SERVER: Server Error: Evaluation "
     "Error: Error while evaluating a Resource Statement, Evaluation Error: Error while evaluating "
     "a Function Call, This envs has Consul ACLs enabled. Please add the app 'statsproxy' to the "
     "'profiles::consul::server::policies' hiera key. (file: "
     "/etc/puppetlabs/code/environments/patch/modules/consul_wrapper/functions/service"
     "/get_acl_token.pp, line: 22, column: 7) (file: "
     "/etc/puppetlabs/code/environments/patch/modules/roles/manifests/tomcat/stats.pp, line: 39) "
     "on node foo.bar.com", """
     Error while evaluating a Resource Statement:

      Error while evaluating a Function Call:

      This envs has Consul ACLs enabled. Please add the app 'statsproxy' to the 'profiles::consul::server::policies' hiera key. (file: …/consul_wrapper/functions/service/get_acl_token.pp, line: 22, column: 7)

     …in …/roles/manifests/tomcat/stats.pp, line: 39.
     """),

    ("Could not retrieve catalog from remote server: Error 500 on SERVER: Server Error: "
     "Evaluation Error: Error while evaluating a Method call, Could not find class "
     "::profiles::snapshot_restore for foo.bar.com (file: "
     "/etc/puppetlabs/code/environments/qa/manifests/site.pp, line: 31, column: 7) on node "
     "foo.bar.com", """
     Error while evaluating a Method call:

      Could not find class ::profiles::snapshot_restore

     …in …/qa/manifests/site.pp, line: 31, column: 7.
     """),
])
def test_get_friendly_error(raw_message, friendly_message):
    raw_message = dedent(raw_message)
    friendly_message = dedent(friendly_message).strip()
    assert get_friendly_error("Puppet", raw_message, "foo.bar.com") == friendly_message


def test_environment_names_cached(mocker):
    from puppetboard import core
    envs = mocker.patch.object(core.get_puppetdb(), 'environments',
                               return_value=[{'name': 'b'}, {'name': 'a'}])
    assert core.environment_names() == ['a', 'b']
    assert core.environment_names() == ['a', 'b']
    assert envs.call_count == 1
    mocker.patch.object(core.time, 'monotonic', return_value=core.time.monotonic() + 61)
    core.environment_names()
    assert envs.call_count == 2


def test_get_friendly_error_certname_is_literal():
    # a dot in the certname must not match any character, and no regex syntax may break it
    message = "Error: failed on node fooXbar.com"
    assert get_friendly_error("Puppet", message, "foo.bar.com") == message
    assert get_friendly_error("Puppet", "Error: x on node a(b", "a(b") == "Error: x"


def test_version_from_fork_distribution():
    import importlib.metadata
    from puppetboard.version import __version__
    assert __version__ == importlib.metadata.version('puppetboard-extended')


class _StopAfter:
    """Stand-in for threading.Event: wait() lets n runs through, then stops."""

    def __init__(self, runs):
        self.runs = runs
        self.waits = []

    def wait(self, seconds):
        self.waits.append(seconds)
        self.runs -= 1
        return self.runs < 0


def test_job_func_resolves_module_and_function():
    from puppetboard.core import job_func, get_friendly_error as expected
    assert job_func({'func': 'puppetboard.core:get_friendly_error', 'trigger': 'interval'}) is expected


def test_job_func_rejects_other_triggers():
    from puppetboard.core import job_func
    with pytest.raises(ValueError, match='interval'):
        job_func({'id': 'x', 'func': 'puppetboard.core:get_app', 'trigger': 'cron'})


def test_run_job_waits_first_and_survives_a_failing_run(caplog):
    from puppetboard.core import get_app, run_job
    calls = []

    def job():
        calls.append(1)
        if len(calls) == 1:
            raise RuntimeError('boom')

    stop = _StopAfter(2)
    run_job(get_app(), job, 300, stop)
    assert calls == [1, 1]
    assert stop.waits == [300, 300, 300]
    assert 'scheduler job job failed' in caplog.text


def test_get_scheduler_starts_one_thread_per_job_and_holds_the_lock(monkeypatch):
    import socket
    from puppetboard import core
    app = core.get_app()
    monkeypatch.setattr(core, 'SCHEDULER', None)
    monkeypatch.setattr(core, 'SCHEDULER_STOP', __import__('threading').Event())
    monkeypatch.setitem(app.config, 'SCHEDULER_ENABLED', True)
    monkeypatch.setitem(app.config, 'SCHEDULER_LOCK_BIND_PORT', 0)
    monkeypatch.setitem(app.config, 'SCHEDULER_JOBS', [
        {'id': 'a', 'func': 'puppetboard.core:get_app', 'trigger': 'interval', 'seconds': 300}])
    scheduler = None
    try:
        scheduler = core.get_scheduler()
        assert [t.name for t in scheduler['threads']] == ['scheduler-a']
        assert scheduler['threads'][0].is_alive()
        assert scheduler['lock'].family == socket.AF_INET
        assert core.get_scheduler() is scheduler
    finally:
        core.SCHEDULER_STOP.set()
        if scheduler:
            scheduler['threads'][0].join(5)
            scheduler['lock'].close()


def test_get_scheduler_is_off_by_default(monkeypatch):
    from puppetboard import core
    monkeypatch.setattr(core, 'SCHEDULER', None)
    monkeypatch.setitem(core.get_app().config, 'SCHEDULER_ENABLED', False)
    assert core.get_scheduler() is None
