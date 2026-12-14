"""Tests for the command-line interface."""

import json
from pathlib import Path

import yaml
from typer.testing import CliRunner

from mariphony_spec import __version__
from mariphony_spec.cli import app
from mariphony_spec.schemas import AcousticObservation, Dataset
from mariphony_spec.validation import detect_schema, load_document, validate_document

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


def test_validate_auto_detects_recording_and_annotation_files() -> None:
    recording_result = runner.invoke(app, ["validate", "examples/coral_reef_vector_sensor.json"])
    annotation_result = runner.invoke(app, ["validate", "examples/deep_sea_beaked_whale.json"])

    assert recording_result.exit_code == 0
    assert "recording_asset" in recording_result.stdout
    assert annotation_result.exit_code == 0
    assert "acoustic_annotation" in annotation_result.stdout


def test_export_schemas_writes_json_files(tmp_path: Path) -> None:
    result = runner.invoke(app, ["export-schemas", "--out", str(tmp_path)])

    assert result.exit_code == 0
    assert (tmp_path / "recording_asset.json").is_file()
    assert (tmp_path / "acoustic_annotation.json").is_file()


def test_export_schemas_reports_output_errors(tmp_path: Path) -> None:
    output_parent = tmp_path / "not-a-directory"
    output_parent.write_text("file", encoding="utf-8")

    result = runner.invoke(app, ["export-schemas", "--out", str(output_parent / "schemas")])

    assert result.exit_code == 1
    assert "cannot export schemas" in result.stderr


def test_ontology_search_finds_codes_across_registries() -> None:
    bio_result = runner.invoke(app, ["ontology", "search", "Ziphiidae"])
    geo_result = runner.invoke(app, ["ontology", "search", "glacier calving"])
    human_result = runner.invoke(app, ["ontology", "search", "active sonar"])

    assert bio_result.exit_code == 0
    assert "BIO.MAMMAL.ODONTOCETE.ZIPHIIDAE" in bio_result.stdout
    assert geo_result.exit_code == 0
    assert "GEO.CRYOSPHERE.GLACIER_CALVING" in geo_result.stdout
    assert human_result.exit_code == 0
    assert "ANT.NAVAL.ACTIVE_SONAR" in human_result.stdout


def test_ontology_search_reports_no_results() -> None:
    result = runner.invoke(app, ["ontology", "search", "nothing-matches"])

    assert result.exit_code == 1
    assert "No acoustic sound codes found" in result.stdout


def test_all_example_documents_validate() -> None:
    example_dir = Path(__file__).parents[1] / "examples"
    examples = sorted(example_dir.glob("*.json"))

    assert len(examples) == 3
    for path in examples:
        document = load_document(path)
        schema_name = detect_schema(document)
        model = validate_document(schema_name, document)
        assert model is not None
