"""Tests for dataset validation."""

from datetime import UTC, datetime

import pytest
from pydantic import ValidationError

from mariphony_spec.schemas import AcousticObservation, Dataset


def test_valid_dataset(dataset: Dataset) -> None:
    assert dataset.license == "CC-BY-4.0"
    assert dataset.taxa == ("Balaenoptera musculus",)
    assert dataset.frequency_band_hz == (12.0, 45.0)


def test_empty_dataset_has_no_band(dataset: Dataset) -> None:
    empty = Dataset(
        dataset_id="empty-2026",
        version="0.0.1",
        title="Empty dataset",
        created_at=datetime(2026, 1, 1, tzinfo=UTC),
    )
    assert empty.observations == []
    assert empty.frequency_band_hz is None
    assert empty.taxa == ()


def test_dataset_rejects_duplicate_observation_ids(
    dataset: Dataset, observation: AcousticObservation
) -> None:
    with pytest.raises(ValidationError, match="must be unique"):
        Dataset.model_validate(
            {**dataset.model_dump(), "observations": [observation, observation.model_dump()]}
        )


def test_dataset_requires_timezone(dataset: Dataset) -> None:
    payload = dataset.model_dump()
    payload["created_at"] = datetime(2026, 1, 1)
    with pytest.raises(ValidationError, match="timezone offset"):
        Dataset.model_validate(payload)


@pytest.mark.parametrize("version", ["1.0", "v1.0.0", "01.0.0", "1.0.0-rc1", ""])
def test_dataset_rejects_bad_version(dataset: Dataset, version: str) -> None:
    payload = dataset.model_dump()
    payload["version"] = version
    with pytest.raises(ValidationError):
        Dataset.model_validate(payload)


@pytest.mark.parametrize("dataset_id", ["AB", "Bad Id", "-leading", "x" * 65])
def test_dataset_rejects_bad_id(dataset: Dataset, dataset_id: str) -> None:
    payload = dataset.model_dump()
    payload["dataset_id"] = dataset_id
    with pytest.raises(ValidationError):
        Dataset.model_validate(payload)


def test_dataset_rejects_empty_title(dataset: Dataset) -> None:
    payload = dataset.model_dump()
    payload["title"] = ""
    with pytest.raises(ValidationError):
        Dataset.model_validate(payload)


def test_dataset_rejects_extra_field(dataset: Dataset) -> None:
    payload = dataset.model_dump()
    payload["notes"] = "not in the schema"
    with pytest.raises(ValidationError, match="Extra inputs"):
        Dataset.model_validate(payload)
