# SPDX-License-Identifier: AGPL-3.0-or-later
# Commercial license available
# © Concepts 1996–2026 Miroslav Šotek. All rights reserved.
# © Code 2020–2026 Miroslav Šotek. All rights reserved.
# ORCID: 0009-0009-3560-0851
# Contact: www.anulum.li | protoscience@anulum.li
# SPIKE-GROUNDTRUTH — distributed workflow policy integration tests

"""Verify actual workflow inputs, action identities and aggregate semantics."""

import json
import subprocess
import sys
from pathlib import Path
from typing import Any

import pytest

from groundtruth_validation.workflows import validate_workflows
from groundtruth_validation.yaml_input import read_yaml
from tests.native_process import CHILD_SECONDS


def test_complete_workflow_configuration_through_cli(workflow_repository: Path) -> None:
    """Accept actual reviewed workflow preparation without claiming a hosted run."""
    command = Path(__file__).resolve().parents[1] / "tools/check_workflow_policy.py"
    result = subprocess.run(
        [sys.executable, str(command), "--root", str(workflow_repository), "--json"],
        capture_output=True,
        text=True,
        check=False,
        timeout=CHILD_SECONDS,
    )
    assert result.returncode == 0, result.stdout
    assert json.loads(result.stdout)["gate"] == "workflow_policy"
    assert json.loads(result.stdout)["reasons"] == []


@pytest.mark.parametrize(
    ("filename", "path", "value", "code"),
    [
        ("ci.yml", ("permissions",), {"contents": "write"}, "workflow.permissions"),
        ("ci.yml", ("on", "push", "paths"), ["src/**"], "workflow.triggers"),
        ("docs.yml", ("on",), {"pull_request_target": ""}, "workflow.triggers"),
        ("ci.yml", ("concurrency", "group"), "shared", "workflow.concurrency"),
        ("ci.yml", ("jobs", "required", "if"), "${{ success() }}", "workflow.aggregate"),
        ("ci.yml", ("jobs", "quality", "needs"), ["quality_main"], "workflow.aggregate"),
        ("ci.yml", ("jobs", "quality", "env", "RESULT_1"), "success", "workflow.aggregate"),
        ("ci.yml", ("jobs", "quality", "steps", 0, "run"), "true\n", "workflow.aggregate"),
        ("ci.yml", ("jobs", "required", "steps", 0, "run"), "true\n", "workflow.aggregate"),
        (
            "ci.yml",
            ("jobs", "quality_main", "steps", 5, "run"),
            ".venv/bin/ruff check tools\n",
            "workflow.composition",
        ),
        (
            "quality.yml",
            ("jobs", "hooks", "steps", 6, "run"),
            "make metadata\n",
            "workflow.composition",
        ),
        ("ci.yml", ("jobs", "quality", "uses"), "./.github/workflows/unknown.yml", "workflow.call"),
        ("ci.yml", ("jobs", "quality", "secrets"), "inherit", "workflow.call"),
        ("quality.yml", ("jobs", "quality", "timeout-minutes"), "999", "job.bounds"),
        (
            "quality.yml",
            ("jobs", "quality", "permissions"),
            {"contents": "write"},
            "job.permissions",
        ),
        ("quality.yml", ("jobs", "quality", "continue-on-error"), "true", "job.skip"),
        (
            "quality.yml",
            ("jobs", "quality", "steps", 0, "uses"),
            "actions/checkout@v7",
            "action.pin",
        ),
        ("quality.yml", ("jobs", "quality", "steps", 0, "uses"), {}, "action.pin"),
        (
            "quality.yml",
            ("jobs", "quality", "steps", 0, "uses"),
            "actions/checkout@" + "0" * 40,
            "action.provenance",
        ),
        (
            "quality.yml",
            ("jobs", "quality", "steps", 0, "with", "persist-credentials"),
            "true",
            "action.credentials",
        ),
        ("quality.yml", ("jobs", "quality", "steps", 1, "if"), "${{ false }}", "workflow.skip"),
        (
            "quality.yml",
            ("jobs", "quality", "steps", 1, "run"),
            "false || true",
            "workflow.authority",
        ),
        (
            "quality.yml",
            ("jobs", "quality", "steps", 1, "run"),
            "pip install pytest",
            "workflow.authority",
        ),
        ("quality.yml", ("jobs", "quality", "steps", 1, "run"), [], "workflow.command"),
        ("quality.yml", ("jobs", "quality", "steps"), [], "workflow.steps"),
        ("quality.yml", ("jobs", "quality", "steps", 0), "invalid", "workflow.shape"),
        (
            "codeql.yml",
            ("jobs", "analysis", "steps", 3, "with", "upload"),
            "always",
            "action.publication",
        ),
        (
            "ci.yml",
            ("jobs", "unexpected"),
            {"uses": "./.github/workflows/docs.yml"},
            "workflow.jobs",
        ),
        ("ci.yml", ("env",), {"VALUE": "${{ secrets.CONFIDENTIAL_PAYLOAD }}"}, "workflow.secrets"),
    ],
)
def test_actual_workflow_refusals(
    workflow_repository: Path, filename: str, path: tuple[str | int, ...], value: object, code: str
) -> None:
    """Reject altered real workflow semantics with located caller-safe findings."""
    relative = ".github/workflows/" + filename
    document = read_yaml(workflow_repository, relative)
    cursor: object = document
    for key in path[:-1]:
        if isinstance(key, int):
            assert isinstance(cursor, list)
            cursor = cursor[key]
        else:
            assert isinstance(cursor, dict)
            cursor = cursor[key]
    last = path[-1]
    if isinstance(last, int):
        assert isinstance(cursor, list)
        cursor[last] = value
    else:
        assert isinstance(cursor, dict)
        cursor[last] = value
    (workflow_repository / relative).write_text(json.dumps(document))
    report = validate_workflows(workflow_repository)
    assert report.exit_code != 0
    assert code in {item.code for item in report.findings}
    assert "CONFIDENTIAL_PAYLOAD" not in report.encode()


def test_inventory_policy_and_source_identity(workflow_repository: Path) -> None:
    """Reject unowned workflow files, missing files and weakened source policy."""
    extra = workflow_repository / ".github/workflows/unknown.yml"
    extra.write_bytes((workflow_repository / ".github/workflows/docs.yml").read_bytes())
    assert "workflow.inventory" in {
        item.code for item in validate_workflows(workflow_repository).findings
    }
    (workflow_repository / ".github/workflows/docs.yml").unlink()
    assert "file.unavailable" in {
        item.code for item in validate_workflows(workflow_repository).findings
    }
    (workflow_repository / "workflow-provenance.json").write_text("{}")
    assert validate_workflows(workflow_repository).findings[0].code == "workflow.sources"
    (workflow_repository / "workflow-policy.json").write_text("{}")
    assert validate_workflows(workflow_repository).findings[0].code == "workflow.policy"


def test_workflow_resource_bounds(workflow_repository: Path) -> None:
    """Refuse a real configuration exceeding the reviewed per-workflow size bound."""
    target = workflow_repository / ".github/workflows/docs.yml"
    target.write_bytes(target.read_bytes() + b"\n#" + b"x" * 102_400)
    assert "workflow.size" in {
        item.code for item in validate_workflows(workflow_repository).findings
    }


def _document(root: Path, filename: str) -> Any:
    return json.loads(json.dumps(read_yaml(root, ".github/workflows/" + filename)))


def _codes(root: Path) -> set[str]:
    return {item.code for item in validate_workflows(root).findings}


def test_the_pages_job_is_the_only_job_that_publishes(workflow_repository: Path) -> None:
    """The reviewed configuration passes, and only ci.yml's pages job holds more than read access."""
    assert validate_workflows(workflow_repository).findings == []
    writers = []
    for path in sorted((workflow_repository / ".github/workflows").glob("*.yml")):
        for name, job in _document(workflow_repository, path.name)["jobs"].items():
            if job.get("permissions", {"contents": "read"}) != {"contents": "read"}:
                writers.append(f"{path.name}:{name}")
    assert writers == ["ci.yml:pages"]
    pages = _document(workflow_repository, "ci.yml")["jobs"]["pages"]
    assert pages["needs"] == ["required"]
    assert pages["permissions"] == {"pages": "write", "id-token": "write"}


@pytest.mark.parametrize(
    ("key", "value"),
    [
        ("permissions", {"pages": "write", "id-token": "write", "contents": "write"}),
        ("permissions", {"pages": "write"}),
        ("environment", {"name": "production"}),
        ("if", "${{ always() }}"),
        ("if", "github.ref == 'refs/heads/main'"),
        ("needs", ["docs_main"]),
        ("runs-on", "self-hosted"),
        ("timeout-minutes", "60"),
        ("continue-on-error", "true"),
        ("env", {"TOKEN": "replacement"}),
    ],
)
def test_the_pages_job_admits_no_other_authority_condition_or_runner(
    workflow_repository: Path, key: str, value: object
) -> None:
    """Refuse each changed permission, environment, condition, dependency or runner of the real job."""
    document = _document(workflow_repository, "ci.yml")
    document["jobs"]["pages"][key] = value
    (workflow_repository / ".github/workflows/ci.yml").write_text(json.dumps(document))
    assert "workflow.pages" in _codes(workflow_repository)


@pytest.mark.parametrize(
    ("key", "value"),
    [
        ("uses", "actions/deploy-pages@" + "0" * 40),
        ("with", {"token": "replacement"}),
        ("run", "make docs"),
    ],
)
def test_the_pages_job_runs_only_the_pinned_deployment(
    workflow_repository: Path, key: str, value: object
) -> None:
    """Refuse another deployment action, received inputs or a repository command in the real job."""
    document = _document(workflow_repository, "ci.yml")
    document["jobs"]["pages"]["steps"][0][key] = value
    (workflow_repository / ".github/workflows/ci.yml").write_text(json.dumps(document))
    assert "workflow.pages" in _codes(workflow_repository)


@pytest.mark.parametrize(
    ("key", "value"),
    [("path", "."), ("retention-days", "90"), ("include-hidden-files", "true"), ("name", "other")],
)
def test_the_pages_upload_carries_exactly_the_built_site(
    workflow_repository: Path, key: str, value: str
) -> None:
    """The read-only documentation job uploads only the site it built, for seven days."""
    document = _document(workflow_repository, "ci.yml")
    upload = document["jobs"]["docs_main"]["steps"][-1]
    assert upload["uses"].startswith("actions/upload-pages-artifact@")
    upload["with"][key] = value
    (workflow_repository / ".github/workflows/ci.yml").write_text(json.dumps(document))
    assert "action.pages" in _codes(workflow_repository)


def test_no_other_job_or_workflow_deploys(workflow_repository: Path) -> None:
    """A deployment step in another job, or the Pages job in another workflow, is refused."""
    original = (workflow_repository / ".github/workflows/ci.yml").read_bytes()
    document = _document(workflow_repository, "ci.yml")
    document["jobs"]["docs_main"]["steps"].append(document["jobs"]["pages"]["steps"][0])
    (workflow_repository / ".github/workflows/ci.yml").write_text(json.dumps(document))
    assert "action.pages" in _codes(workflow_repository)
    (workflow_repository / ".github/workflows/ci.yml").write_bytes(original)
    docs = _document(workflow_repository, "docs.yml")
    docs["jobs"]["pages"] = _document(workflow_repository, "ci.yml")["jobs"]["pages"]
    (workflow_repository / ".github/workflows/docs.yml").write_text(json.dumps(docs))
    assert {"workflow.jobs", "job.permissions"} <= _codes(workflow_repository)
