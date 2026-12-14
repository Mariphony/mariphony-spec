"""Tests for acoustic observation validation."""

from datetime import datetime

import pytest
from pydantic import ValidationError

from mariphony_spec.schemas import AcousticObservation, GeoPoint, ObservationType


def test_valid_observation(observation: AcousticObservation) -> None:
    assert observation.bandwidth_hz == 33.0
    assert observation.validated is False
    assert observation.location.depth_m == 120.0


def test_observation_requires_timezone() -> None:
    with pytest.raises(ValidationError, match="timezone offset"):
        AcousticObservation(
            observation_id="obs-0001",
            recorded_at=datetime(2026, 5, 1, 12, 0),
            location=GeoPoint(latitude_deg=0.0, longitude_deg=0.0, depth_m=10.0),
            observation_type=ObservationType.CALL,
            taxon="Balaenoptera musculus",
            min_frequency_hz=12.0,
            max_frequency_hz=45.0,
            duration_s=1.0,
            sound_pressure_level_db=120.0,
        )


def test_observation_rejects_inverted_band(observation: AcousticObservation) -> None:
    payload = observation.model_dump()
    payload["min_frequency_hz"] = 50.0
    payload["max_frequency_hz"] = 40.0
    with pytest.raises(ValidationError, match="max_frequency_hz must be greater"):
        AcousticObservation.model_validate(payload)


def test_observation_rejects_unknown_taxon(observation: AcousticObservation) -> None:
    payload = observation.model_dump()
    payload["taxon"] = "Nonexistent species"
    with pytest.raises(ValidationError, match="not registered in the acoustic ontology"):
        AcousticObservation.model_validate(payload)


@pytest.mark.parametrize("observation_id", ["AB", "Upper-case", "-leading", "a b", "x" * 65])
def test_observation_rejects_bad_id(observation: AcousticObservation, observation_id: str) -> None:
    payload = observation.model_dump()
    payload["observation_id"] = observation_id
    with pytest.raises(ValidationError):
        AcousticObservation.model_validate(payload)


def test_observation_rejects_extra_field(observation: AcousticObservation) -> None:
    payload = observation.model_dump()
    payload["unexpected"] = 1
    with pytest.raises(ValidationError, match="Extra inputs"):
        AcousticObservation.model_validate(payload)


@pytest.mark.parametrize(
    ("field", "value"),
    [
        ("duration_s", 0.0),
        ("duration_s", -1.0),
        ("min_frequency_hz", -1.0),
        ("sound_pressure_level_db", 900.0),
        ("sound_pressure_level_db", -400.0),
    ],
)
def test_observation_rejects_out_of_range_values(
    observation: AcousticObservation, field: str, value: float
) -> None:
    payload = observation.model_dump()
    payload[field] = value
    with pytest.raises(ValidationError):
        AcousticObservation.model_validate(payload)


@pytest.mark.parametrize(
    ("latitude", "longitude", "depth"),
    [
        (91.0, 0.0, 0.0),
        (-91.0, 0.0, 0.0),
        (0.0, 181.0, 0.0),
        (0.0, 0.0, -1.0),
        (0.0, 0.0, 11_001.0),
    ],
)
def test_geo_point_rejects_out_of_range(latitude: float, longitude: float, depth: float) -> None:
    with pytest.raises(ValidationError):
        GeoPoint(latitude_deg=latitude, longitude_deg=longitude, depth_m=depth)


def test_observation_assignment_is_validated(observation: AcousticObservation) -> None:
    observation.validated = True
    assert observation.validated is True
    with pytest.raises(ValidationError, match="max_frequency_hz must be greater"):
        observation.max_frequency_hz = 1.0


def test_observation_infrasonic_flag(observation: AcousticObservation) -> None:
    assert observation.is_infrasound is False
    payload = observation.model_dump()
    payload["min_frequency_hz"] = 5.0
    payload["max_frequency_hz"] = 18.0
    assert AcousticObservation.model_validate(payload).is_infrasound is True
