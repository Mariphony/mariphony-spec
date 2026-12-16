"""Mariphony specification SDK.

The package holds the canonical data schemas, the multi-taxa acoustic
ontology, and the validation helpers shared by every repository in the
Mariphony ecosystem. All physical quantities use SI units.

Examples
--------
Build and inspect an acoustic observation:

>>> from mariphony_spec import AcousticObservation, GeoPoint
>>> from mariphony_spec.schemas import ObservationType
>>> from datetime import datetime, timezone
>>> obs = AcousticObservation(
...     observation_id="obs-0001",
...     recorded_at=datetime(2026, 5, 1, tzinfo=timezone.utc),
...     location=GeoPoint(latitude_deg=44.5, longitude_deg=-63.2, depth_m=120.0),
...     observation_type=ObservationType.CALL,
...     taxon="Balaenoptera musculus",
...     min_frequency_hz=12.0,
...     max_frequency_hz=45.0,
...     duration_s=18.5,
...     sound_pressure_level_db=142.0,
... )
>>> obs.bandwidth_hz
33.0
"""

from mariphony_spec.ontology import (
    DEFAULT_ONTOLOGY,
    AcousticGuild,
    AcousticOntology,
    Taxon,
)
from mariphony_spec.schemas import (
    HMD_DEFAULT_CROSSOVER_HZ,
    AcousticAnnotation,
    AcousticObservation,
    AnnotatorType,
    CalibrationCurve,
    Dataset,
    DeploymentMetadata,
    GeoPoint,
    HMDBand,
    HybridMillidecadeSpectrum,
    LabTankMetadata,
    MultiModalSync,
    ObservationType,
    PlatformType,
    PrivacySanitizationStatus,
    RecordingAsset,
    SeabedSubstrateType,
    SensorChannelType,
    SensorHardwareMetadata,
    TankWallMaterial,
    export_json_schemas,
    generate_hmd_bands,
)
from mariphony_spec.standards import (
    ISO18405_REGISTRY,
    ISO18405Measurement,
    ISO18405Quantity,
    ISO18405ReferenceSpec,
    convert_reference_db,
    get_iso18405_spec,
    iso18405_db_to_linear,
    linear_to_iso18405_db,
    validate_iso18405_unit,
)
from mariphony_spec.validation import (
    DocumentValidationError,
    json_schema_for,
    load_document,
    schema_names,
    validate_document,
    validate_file,
)

__version__ = "0.1.0"

__all__ = [
    "DEFAULT_ONTOLOGY",
    "HMD_DEFAULT_CROSSOVER_HZ",
    "ISO18405_REGISTRY",
    "AcousticAnnotation",
    "AcousticGuild",
    "AcousticObservation",
    "AcousticOntology",
    "AnnotatorType",
    "CalibrationCurve",
    "Dataset",
    "DeploymentMetadata",
    "DocumentValidationError",
    "GeoPoint",
    "HMDBand",
    "HybridMillidecadeSpectrum",
    "ISO18405Measurement",
    "ISO18405Quantity",
    "ISO18405ReferenceSpec",
    "LabTankMetadata",
    "MultiModalSync",
    "ObservationType",
    "PlatformType",
    "PrivacySanitizationStatus",
    "RecordingAsset",
    "SeabedSubstrateType",
    "SensorChannelType",
    "SensorHardwareMetadata",
    "TankWallMaterial",
    "Taxon",
    "__version__",
    "convert_reference_db",
    "export_json_schemas",
    "generate_hmd_bands",
    "get_iso18405_spec",
    "iso18405_db_to_linear",
    "json_schema_for",
    "linear_to_iso18405_db",
    "load_document",
    "schema_names",
    "validate_document",
    "validate_file",
    "validate_iso18405_unit",
]
