"""Shared fixtures for the Mariphony specification test suite."""

from datetime import UTC, datetime

import pytest

from mariphony_spec.ontology import DEFAULT_ONTOLOGY
from mariphony_spec.schemas import AcousticObservation, Dataset, GeoPoint, ObservationType


@pytest.fixture
def observation() -> AcousticObservation:
    """Return one valid observation of a blue whale call."""
    return AcousticObservation(
        observation_id="obs-0001",
        recorded_at=datetime(2026, 5, 1, 12, 0, tzinfo=UTC),
        location=GeoPoint(latitude_deg=44.5, longitude_deg=-63.2, depth_m=120.0),
        observation_type=ObservationType.CALL,
        taxon="Balaenoptera musculus",
        min_frequency_hz=12.0,
        max_frequency_hz=45.0,
        duration_s=18.5,
        sound_pressure_level_db=142.0,
    )


@pytest.fixture
def dataset(observation: AcousticObservation) -> Dataset:
    """Return one valid dataset that holds a single observation."""
    return Dataset(
        dataset_id="scotian-shelf-2026",
        version="1.0.0",
        title="Scotian Shelf passive acoustic survey",
        created_at=datetime(2026, 5, 2, tzinfo=UTC),
        observations=[observation],
    )


@pytest.fixture
def ontology_names() -> tuple[str, ...]:
    """Return the scientific names of the default ontology."""
    return DEFAULT_ONTOLOGY.names()
