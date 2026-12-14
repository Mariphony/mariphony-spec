"""Document loading and two-stage validation.

Validation runs twice on purpose. The JSON Schema pass reports every
structural error at once, and the Pydantic pass enforces the cross-field
rules. A document is valid only when both passes agree.

Examples
--------
>>> from pathlib import Path
>>> document = load_document(Path("dataset.yaml"))
>>> dataset = validate_file(Path("dataset.yaml"))  # doctest: +SKIP
>>> dataset.version  # doctest: +SKIP
'1.0.0'
"""

import json
from pathlib import Path
from typing import Any

import yaml
from jsonschema import Draft202012Validator, FormatChecker
from pydantic import BaseModel, ValidationError

from mariphony_spec.schemas.dataset import Dataset
from mariphony_spec.schemas.observation import AcousticObservation
from mariphony_spec.schemas.recording import AcousticAnnotation, RecordingAsset

VALIDATORS: dict[str, type[BaseModel]] = {
    "dataset": Dataset,
    "observation": AcousticObservation,
    "recording_asset": RecordingAsset,
    "acoustic_annotation": AcousticAnnotation,
}
"""Document schemas that the validator can check, by registered name."""

_YAML_SUFFIXES = frozenset({".yaml", ".yml"})


class DocumentValidationError(ValueError):
    """Raised when a document fails schema validation.

    Parameters
    ----------
    schema_name
        Name of the schema that was applied.
    errors
        One message per error, with the failing path.
    """

    def __init__(self, schema_name: str, errors: list[str]) -> None:
        self.schema_name = schema_name
        self.errors = errors
        detail = "; ".join(errors) if errors else "no detail"
        super().__init__(f"{schema_name}: {detail}")


def schema_names() -> list[str]:
    """Return the registered schema names.

    Returns
    -------
    list of str
        Sorted schema names.
    """
    return sorted(VALIDATORS)


def detect_schema(document: dict[str, Any]) -> str:
    """Infer a registered schema from the document's distinctive fields."""
    if "deployment" in document and "hardware" in document:
        return "recording_asset"
    if "start_time_s" in document or "sound_code" in document:
        return "acoustic_annotation"
    if "dataset_id" in document:
        return "dataset"
    return "observation"


def json_schema_for(schema_name: str) -> dict[str, Any]:
    """Build the JSON Schema of a registered model.

    Parameters
    ----------
    schema_name
        Registered schema name, for example ``"dataset"``.

    Returns
    -------
    dict
        JSON Schema document under Draft 2020-12.

    Raises
    ------
    DocumentValidationError
        If the name is not registered.
    """
    if schema_name not in VALIDATORS:
        msg = f"unknown schema '{schema_name}'"
        raise DocumentValidationError(schema_name, [msg])
    return VALIDATORS[schema_name].model_json_schema()


def load_document(path: Path) -> dict[str, Any]:
    """Read a YAML or JSON document into a mapping.

    Parameters
    ----------
    path
        File to read. ``.yaml`` and ``.yml`` use the YAML parser,
        ``.json`` uses the JSON parser.

    Returns
    -------
    dict
        Parsed document.

    Raises
    ------
    DocumentValidationError
        If the file cannot be read, has an unsupported suffix, is malformed,
        or does not hold a mapping with string keys.
    """
    suffix = path.suffix.lower()
    try:
        text = path.read_text(encoding="utf-8")
    except OSError as exc:
        raise DocumentValidationError("document", [f"cannot read '{path}': {exc}"]) from exc

    parsed: object
    try:
        if suffix in _YAML_SUFFIXES:
            parsed = yaml.safe_load(text)
        elif suffix == ".json":
            parsed = json.loads(text)
        else:
            msg = f"unsupported file extension '{suffix}', use .yaml, .yml, or .json"
            raise DocumentValidationError("document", [msg])
    except (yaml.YAMLError, json.JSONDecodeError) as exc:
        raise DocumentValidationError("document", [f"cannot parse '{path}': {exc}"]) from exc

    if not isinstance(parsed, dict) or not all(isinstance(key, str) for key in parsed):
        msg = "document must be a mapping with string keys"
        raise DocumentValidationError("document", [msg])
    return parsed


def validate_document(schema_name: str, document: dict[str, Any]) -> BaseModel:
    """Validate a document against JSON Schema and the Pydantic model.

    Parameters
    ----------
    schema_name
        Registered schema name.
    document
        Parsed document to check.

    Returns
    -------
    BaseModel
        The validated model instance.

    Raises
    ------
    DocumentValidationError
        If the schema name is unknown or the document is invalid.
    """
    schema = json_schema_for(schema_name)
    validator = Draft202012Validator(schema, format_checker=FormatChecker())
    schema_errors = sorted(validator.iter_errors(document), key=_error_key)
    if schema_errors:
        messages = [_format_schema_error(error) for error in schema_errors]
        raise DocumentValidationError(schema_name, messages)

    try:
        return VALIDATORS[schema_name].model_validate(document)
    except ValidationError as exc:
        messages = [
            f"{_format_location(error.get('loc'))}: {error.get('msg', 'invalid value')}"
            for error in exc.errors()
        ]
        raise DocumentValidationError(schema_name, messages) from exc


def validate_file(path: Path, schema_name: str = "dataset") -> BaseModel:
    """Load a file and validate it against a registered schema.

    Parameters
    ----------
    path
        File to load.
    schema_name
        Registered schema name. Defaults to ``"dataset"``.

    Returns
    -------
    BaseModel
        The validated model instance.

    Raises
    ------
    DocumentValidationError
        If the file cannot be read or the document is invalid.
    """
    return validate_document(schema_name, load_document(path))


def _error_key(error: Any) -> tuple[str, ...]:
    """Build a stable sort key for a JSON Schema error.

    Parameters
    ----------
    error
        JSON Schema error object.

    Returns
    -------
    tuple of str
        Sortable path fragments.
    """
    return tuple(str(part) for part in error.absolute_path)


def _format_schema_error(error: Any) -> str:
    """Render one JSON Schema error with its path.

    Parameters
    ----------
    error
        JSON Schema error object.

    Returns
    -------
    str
        Message of the form ``"path: reason"``.
    """
    location = _format_location(list(error.absolute_path))
    return f"{location}: {error.message}"


def _format_location(location: Any) -> str:
    """Render an error location.

    Parameters
    ----------
    location
        Sequence of path fragments, possibly empty.

    Returns
    -------
    str
        Dotted path, or ``"<root>"`` for an empty path.
    """
    parts = [str(part) for part in (location or [])]
    return ".".join(parts) if parts else "<root>"
