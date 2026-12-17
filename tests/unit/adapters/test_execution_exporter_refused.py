"""A 403 from an execution endpoint is surfaced once, never silently."""

from __future__ import annotations

import logging
from uuid import UUID

import httpx
import pytest

from agent_reliability.adapters import http_execution_exporter as module
from agent_reliability.adapters.http_execution_exporter import ExecutionHTTPExporter
from agent_reliability.experimental.instrumentation.export import (
    CLASSIFICATION_PATH,
    STRUCTURE_PATH,
    USAGE_PATH,
    ExportRequest,
)

TOKEN = "are_machine_" + "a" * 32 + ".very-secret-part"
LOGGER = "agent_reliability.adapters.http_execution_exporter"


@pytest.fixture(autouse=True)
def fresh_process_state() -> None:
    module._warned.clear()


def exporter(response: httpx.Response) -> ExecutionHTTPExporter:
    return ExecutionHTTPExporter(
        base_url="http://127.0.0.1:9",
        credential_provider=lambda: TOKEN,
        deployment_id=UUID(int=1),
        _transport=httpx.MockTransport(lambda _request: response),
    )


def refuse(path: str, response: httpx.Response) -> tuple[str, ExecutionHTTPExporter]:
    sender = exporter(response)
    try:
        return sender._send(
            ExportRequest(path, b'{"payload": "PRIVATE-PAYLOAD"}')
        ), sender
    finally:
        sender.close(1)


def warnings(caplog: pytest.LogCaptureFixture) -> list[str]:
    return [r.getMessage() for r in caplog.records if r.levelno == logging.WARNING]


def test_403_with_missing_scope_names_that_scope(caplog) -> None:
    caplog.set_level(logging.WARNING, logger=LOGGER)
    body = {"error": {"code": "permission_denied", "missing_scope": "execution:ingest"}}
    label, sender = refuse(STRUCTURE_PATH, httpx.Response(403, json=body))
    assert label == "http_403"
    assert warnings(caplog) == [
        "step trace upload refused (403): credential lacks execution:ingest. "
        "Re-issue a credential in the portal."
    ]
    assert sender.status.refused_scope == ("execution:ingest",)


@pytest.mark.parametrize(
    ("path", "scope", "what"),
    [
        (STRUCTURE_PATH, "execution:ingest", "step trace upload"),
        (CLASSIFICATION_PATH, "execution:ingest", "step trace upload"),
        (USAGE_PATH, "execution_resource:ingest", "token usage upload"),
    ],
)
def test_403_without_missing_scope_infers_it_from_the_endpoint(
    caplog, path: str, scope: str, what: str
) -> None:
    caplog.set_level(logging.WARNING, logger=LOGGER)
    legacy = {"error": {"code": "permission_denied", "message": "not permitted"}}
    _label, sender = refuse(path, httpx.Response(403, json=legacy))
    assert warnings(caplog) == [
        f"{what} refused (403): credential lacks {scope}. "
        "Re-issue a credential in the portal."
    ]
    assert sender.status.refused_scope == (scope,)


@pytest.mark.parametrize(
    "body", [b"", b"not json", b'{"error": "x"}', b'{"error": {"missing_scope": 7}}']
)
def test_unusable_or_odd_bodies_fall_back_to_the_inferred_scope(caplog, body) -> None:
    caplog.set_level(logging.WARNING, logger=LOGGER)
    _label, sender = refuse(USAGE_PATH, httpx.Response(403, content=body))
    assert sender.status.refused_scope == ("execution_resource:ingest",)
    assert len(warnings(caplog)) == 1


def test_a_hostile_scope_value_is_never_logged(caplog) -> None:
    caplog.set_level(logging.WARNING, logger=LOGGER)
    hostile = "execution:ingest\nSECRET " + TOKEN
    body = {"error": {"missing_scope": hostile}}
    _label, sender = refuse(STRUCTURE_PATH, httpx.Response(403, json=body))
    assert sender.status.refused_scope == ("execution:ingest",)  # inferred instead
    assert "SECRET" not in "".join(warnings(caplog))


def test_one_warning_per_endpoint_per_process_not_per_event(caplog) -> None:
    caplog.set_level(logging.WARNING, logger=LOGGER)
    sender = exporter(httpx.Response(403, json={"error": {}}))
    for _ in range(5):
        sender._send(ExportRequest(STRUCTURE_PATH, b"{}"))
    sender._send(ExportRequest(CLASSIFICATION_PATH, b"{}"))
    sender._send(ExportRequest(USAGE_PATH, b"{}"))
    sender.close(1)
    assert len(warnings(caplog)) == 3  # one per endpoint
    assert sender.status.refused_scope == (
        "execution:ingest",
        "execution_resource:ingest",
    )  # distinct, first-seen order


def test_a_second_exporter_in_the_same_process_does_not_warn_again(caplog) -> None:
    caplog.set_level(logging.WARNING, logger=LOGGER)
    refuse(STRUCTURE_PATH, httpx.Response(403, json={}))
    refuse(STRUCTURE_PATH, httpx.Response(403, json={}))
    assert len(warnings(caplog)) == 1


def test_logs_and_status_never_contain_the_credential_payload_or_body(caplog) -> None:
    caplog.set_level(logging.DEBUG)
    body = {"error": {"missing_scope": "execution:ingest", "detail": "BODY-LEAK"}}
    _label, sender = refuse(STRUCTURE_PATH, httpx.Response(403, json=body))
    text = caplog.text + repr(sender.status)
    for secret in (TOKEN, "very-secret-part", "PRIVATE-PAYLOAD", "BODY-LEAK"):
        assert secret not in text


def test_other_statuses_do_not_warn_or_report_a_scope(caplog) -> None:
    caplog.set_level(logging.WARNING, logger=LOGGER)
    label, sender = refuse(STRUCTURE_PATH, httpx.Response(400, json={}))
    assert label == "http_400"
    assert warnings(caplog) == [] and sender.status.refused_scope == ()


def test_status_defaults_to_no_refused_scope() -> None:
    sender = exporter(httpx.Response(201, json={"status": "accepted"}))
    assert sender.status.refused_scope == ()
    sender.close(1)
