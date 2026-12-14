"""Tests for the command-line interface."""

import json
from pathlib import Path

import yaml
from typer.testing import CliRunner

from mariphony_spec import __version__
from mariphony_spec.cli import app
from mariphony_spec.schemas import AcousticObservation, Dataset

runner = CliRunner()


def test_version() -> None:
    result = runner.invoke(app, ["version"])
    assert result.exit_code == 0
    assert result.stdout.strip() == __version__


def test_validate_valid_file(tmp_path: Path, dataset: Dataset) -> None:
    path = tmp_path / "dataset.yaml"
    path.write_text(yaml.safe_dump(dataset.model_dump(mode="json")), encoding="utf-8")
    result = runner.invoke(app, ["validate", str(path)])
    assert result.exit_code == 0
    assert "VALID" in result.stdout


def test_validate_invalid_file(tmp_path: Path) -> None:
    path = tmp_path / "dataset.yaml"
    path.write_text("dataset_id: x\nversion: nope\n", encoding="utf-8")
    result = runner.invoke(app, ["validate", str(path)])
    assert result.exit_code == 1
    assert "INVALID" in result.stderr


def test_validate_observation_schema(tmp_path: Path, observation: AcousticObservation) -> None:
    path = tmp_path / "observation.json"
    path.write_text(json.dumps(observation.model_dump(mode="json")), encoding="utf-8")
    result = runner.invoke(app, ["validate", str(path), "--schema", "observation"])
    assert result.exit_code == 0


def test_list_taxa() -> None:
    result = runner.invoke(app, ["list-taxa"])
    assert result.exit_code == 0
    assert "Balaenoptera musculus" in result.stdout
    assert "marine_mammal" in result.stdout


def test_schema_prints_json_schema() -> None:
    result = runner.invoke(app, ["schema", "dataset"])
    assert result.exit_code == 0
    assert json.loads(result.stdout)["title"] == "Dataset"


def test_schema_unknown_name() -> None:
    result = runner.invoke(app, ["schema", "missing"])
    assert result.exit_code == 1
    assert "ERROR" in result.stderr
