
from __future__ import annotations

import json

from buffrizz import paid, paths
from buffrizz.errors import Problem
from buffrizz.tools import handle_job


def test_paid_run_disabled_by_default(plugin_env, monkeypatch):
    raw = handle_job({"op": "paid_run", "prompt": "do stuff", "cwd": str(plugin_env["repo"])}, session_id="x")
    body = json.loads(raw)
    assert isinstance(raw, str)
    assert body["ok"] is False
    assert body["code"] == "paid_disabled"


def test_paid_run_does_not_read_process_env(plugin_env, monkeypatch):
    monkeypatch.setenv("CODEBUFF_API_KEY", "cb_from_environ_should_be_ignored")
    settings = dict(plugin_env["settings"])
    settings["paid_unattended"] = True
    paths.set_test_overrides(
        data_dir=plugin_env["data"],
        freebuff=paths.test_freebuff(),
        home=plugin_env["home"],
        settings=settings,
    )

    def boom(name):
        raise RuntimeError("secret scope missing")

    # Simulate SDK services present but with no CODEBUFF_API_KEY (no fallback to os.environ).
    from buffrizz import hermes_adapter
    from hermes_sdk.testing import FakeServices

    fake = FakeServices(secrets={})
    try:
        with hermes_adapter.bind(fake.to_services()):
            raw = handle_job({"op": "paid_run", "prompt": "do stuff", "cwd": str(plugin_env["repo"])})
    finally:
        fake.dispose()
    body = json.loads(raw)
    assert body["ok"] is False
    assert body["code"] == "key_missing"
    assert "cb_from_environ" not in raw
