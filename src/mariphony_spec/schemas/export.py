"""Versioned JSON Schema export for the core recording models."""

import json
import re
from pathlib import Path

from pydantic import BaseModel

from mariphony_spec.ontology.loader import AcousticCodeOntology, OntologyEntry
from mariphony_spec.schemas.dataset import Dataset
from mariphony_spec.schemas.deployment import (
    DeploymentMetadata,
    LabTankMetadata,
    MultiModalSync,
)
from mariphony_spec.schemas.observation import AcousticObservation, GeoPoint
from mariphony_spec.schemas.recording import AcousticAnnotation, RecordingAsset
from mariphony_spec.schemas.sensors import CalibrationCurve, SensorHardwareMetadata

CORE_MODELS: tuple[type[BaseModel], ...] = (
    AcousticCodeOntology,
    AcousticObservation,
    CalibrationCurve,
    Dataset,
    SensorHardwareMetadata,
    DeploymentMetadata,
    GeoPoint,
    LabTankMetadata,
    MultiModalSync,
    OntologyEntry,
    RecordingAsset,
    AcousticAnnotation,
)
"""Pydantic models exported as versioned JSON Schema documents."""


def export_json_schemas(
    output_dir: Path = Path("schemas/json/v0.1"),
) -> list[Path]:
    """Write all core models as JSON Schema files.

    Parameters
    ----------
    output_dir
        Directory where versioned schema documents are written.

    Returns
    -------
    list of pathlib.Path
        Paths to the written schema documents, in model order.
    """
    output_dir.mkdir(parents=True, exist_ok=True)
    paths: list[Path] = []
    for model in CORE_MODELS:
        filename = re.sub(r"(?<!^)(?=[A-Z])", "_", model.__name__).lower() + ".json"
        path = output_dir / filename
        path.write_text(
            json.dumps(model.model_json_schema(), indent=2, ensure_ascii=False) + "\n",
            encoding="utf-8",
        )
        paths.append(path)
    return paths
