"""Pydantic v2 models for the Mariphony ocean sound schemas.

Every model forbids unknown fields so that a typo in a document fails fast
instead of being silently dropped. Field names carry their unit.
"""

from mariphony_spec.schemas.dataset import Dataset
from mariphony_spec.schemas.observation import (
    AcousticObservation,
    GeoPoint,
    ObservationType,
)
from mariphony_spec.units import Decibels, Hertz, Meters, Seconds

__all__ = [
    "AcousticObservation",
    "Dataset",
    "Decibels",
    "GeoPoint",
    "Hertz",
    "Meters",
    "ObservationType",
    "Seconds",
]
