"""Pydantic v2 models for the Mariphony ocean sound schemas.

Every model forbids unknown fields so that a typo in a document fails fast
instead of being silently dropped. Field names carry their unit.
"""

from mariphony_spec.schemas.dataset import Dataset
from mariphony_spec.schemas.deployment import (
    DeploymentMetadata,
    LabTankMetadata,
    MultiModalSync,
    PlatformType,
    SeabedSubstrateType,
    TankWallMaterial,
)
from mariphony_spec.schemas.export import export_json_schemas
from mariphony_spec.schemas.hmd import (
    HMD_DEFAULT_CROSSOVER_HZ,
    HMDBand,
    HybridMillidecadeSpectrum,
    generate_hmd_bands,
)
from mariphony_spec.schemas.observation import (
    AcousticObservation,
    GeoPoint,
    ObservationType,
)
from mariphony_spec.schemas.recording import (
    AcousticAnnotation,
    AnnotatorType,
    PrivacySanitizationStatus,
    RecordingAsset,
)
from mariphony_spec.schemas.sensors import (
    CalibrationCurve,
    SensorChannelType,
    SensorHardwareMetadata,
)
from mariphony_spec.units import Decibels, Hertz, Meters, Seconds

__all__ = [
    "HMD_DEFAULT_CROSSOVER_HZ",
    "AcousticAnnotation",
    "AcousticObservation",
    "AnnotatorType",
    "CalibrationCurve",
    "Dataset",
    "Decibels",
    "DeploymentMetadata",
    "GeoPoint",
    "HMDBand",
    "Hertz",
    "HybridMillidecadeSpectrum",
    "LabTankMetadata",
    "Meters",
    "MultiModalSync",
    "ObservationType",
    "PlatformType",
    "PrivacySanitizationStatus",
    "RecordingAsset",
    "SeabedSubstrateType",
    "Seconds",
    "SensorChannelType",
    "SensorHardwareMetadata",
    "TankWallMaterial",
    "export_json_schemas",
    "generate_hmd_bands",
]
