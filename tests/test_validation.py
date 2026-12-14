"""Tests for document loading and two-stage validation."""

import json
from pathlib import Path

import pytest
import yaml

from mariphony_spec.schemas import Dataset
from mariphony_spec.validation import (
    DocumentValidationError,
    detect_schema,
    json_schema_for,
    load_document,
    schema_names,
    validate_document,
    validate_file,
)


def test_schema_names_are_sorted() -> None:
    assert schema_names() == [
        "acoustic_annotation",
        "dataset",
        "observation",
        "recording_asset",
    ]


def test_detect_schema_falls_back_to_observation() -> None:
    assert detect_schema({"observation_id": "obs-0001"}) == "observation"


def test_json_schema_for_dataset() -> None:
    schema = json_schema_for("dataset")
    assert schema["title"] == "Dataset"
    assert "observations" in schema["properties"]
    assert schema["additionalProperties"] is False


def test_json_schema_for_unknown_name() -> None:
    with pytest.raises(DocumentValidationError, match="unknown schema"):
        json_schema_for("missing")


def test_load_yaml_document(tmp_path: Path, dataset: Dataset) -> None:
    path = tmp_path / "dataset.yaml"
    path.write_text(yaml.safe_dump(dataset.model_dump(mode="json")), encoding="utf-8")
    assert load_document(path)["dataset_id"] == dataset.dataset_id


def test_load_json_document(tmp_path: Path, dataset: Dataset) -> None:
    path = tmp_path / "dataset.json"
    path.write_text(json.dumps(dataset.model_dump(mode="json")), encoding="utf-8")
    assert load_document(path)["version"] == "1.0.0"


def test_load_document_missing_file(tmp_path: Path) -> None:
    with pytest.raises(DocumentValidationError, match="cannot read"):
        load_document(tmp_path / "absent.yaml")


def test_load_document_bad_suffix(tmp_path: Path) -> None:
    path = tmp_path / "dataset.txt"
    path.write_text("dataset: {}", encoding="utf-8")
    with pytest.raises(DocumentValidationError, match="unsupported file extension"):
        load_document(path)


def test_load_document_malformed_yaml(tmp_path: Path) -> None:
    path = tmp_path / "broken.yaml"
    path.write_text("dataset: [unclosed", encoding="utf-8")
    with pytest.raises(DocumentValidationError, match="cannot parse"):
        load_document(path)


def test_load_document_malformed_json(tmp_path: Path) -> None:
    path = tmp_path / "broken.json"
    path.write_text("{not json", encoding="utf-8")
    with pytest.raises(DocumentValidationError, match="cannot parse"):
        load_document(path)


@pytest.mark.parametrize("content", ["- a\n- b\n", "just a string\n", "1:\n  nested: true\n"])
def test_load_document_requires_mapping(tmp_path: Path, content: str) -> None:
    path = tmp_path / "dataset.yaml"
    path.write_text(content, encoding="utf-8")
    with pytest.raises(DocumentValidationError, match="mapping with string keys"):
        load_document(path)


def test_validate_document_accepts_valid(dataset: Dataset) -> None:
    model = validate_document("dataset", dataset.model_dump(mode="json"))
    assert isinstance(model, Dataset)
    assert model.version == "1.0.0"


def test_validate_document_reports_schema_errors(dataset: Dataset) -> None:
    payload = dataset.model_dump(mode="json")
    payload["version"] = "not-a-version"
    with pytest.raises(DocumentValidationError) as excinfo:
        validate_document("dataset", payload)
    assert "version" in str(excinfo.value)
    assert excinfo.value.schema_name == "dataset"


def test_validate_document_reports_model_errors(dataset: Dataset) -> None:
    payload = dataset.model_dump(mode="json")
    payload["observations"][0]["taxon"] = "Nonexistent species"
    with pytest.raises(DocumentValidationError, match="ontology"):
        validate_document("dataset", payload)


def test_validate_document_reports_root_error() -> None:
    with pytest.raises(DocumentValidationError, match="<root>"):
        validate_document("dataset", {})


def test_validate_file_round_trip(tmp_path: Path, dataset: Dataset) -> None:
    path = tmp_path / "dataset.yaml"
    path.write_text(yaml.safe_dump(dataset.model_dump(mode="json")), encoding="utf-8")
    model = validate_file(path)
    assert isinstance(model, Dataset)
    assert model.dataset_id == "scotian-shelf-2026"


def test_validate_file_with_unknown_schema(tmp_path: Path, dataset: Dataset) -> None:
    path = tmp_path / "dataset.yaml"
    path.write_text(yaml.safe_dump(dataset.model_dump(mode="json")), encoding="utf-8")
    with pytest.raises(DocumentValidationError, match="unknown schema"):
        validate_file(path, "missing")
