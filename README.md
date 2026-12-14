# mariphony-spec

Universal Ocean Sound EOV schemas, a multi-taxa acoustic ontology, and the validation SDK for the Mariphony open-source marine bioacoustics ecosystem.

`mariphony-spec` is the foundation repository. It holds the data contracts that every other Mariphony repository reads. It contains no hardware drivers, no models, and no physics solvers. It is the single source of truth for field names, units, and taxon names.

## The seven repositories

| Repository | Role |
| --- | --- |
| **`mariphony-spec`** | This repository. Ocean Sound EOV schemas, the acoustic ontology, and the validation SDK. |
| `mariphony-ai` | Detection and classification models. They consume `mariphony-spec` schemas and write validated observations. |
| `mariphony-physics` | Propagation, attenuation, and source-level models in SI units. |
| `mariphony-vault` | Versioned storage for datasets, audio references, and provenance records. |
| `mariphony-twin` | The digital twin: live fusion of sensors, models, and the ontology. |
| `mariphony-policy` | Reporting, compliance checks, and policy rules that cite the schemas. |
| `mariphony-hw` | Hydrophone and edge-device firmware and deployment tooling. |

Data flows one way. Hardware produces audio, `mariphony-ai` turns audio into observations, and every record must pass `mariphony-spec` validation before any repository stores it.

## Requirements

- Python 3.11 or newer.
- `pip` or `uv`.

## Installation

```bash
python -m venv .venv
source .venv/bin/activate      # Windows: .venv\Scripts\activate
pip install -e .
```

Install the development tools:

```bash
pip install -e ".[dev]"
```

With `uv`:

```bash
uv sync
```

## Quickstart

Build an observation and a dataset in Python:

```python
from datetime import datetime, timezone

from mariphony_spec import AcousticObservation, Dataset, GeoPoint, ObservationType

observation = AcousticObservation(
    observation_id="obs-0001",
    recorded_at=datetime(2026, 5, 1, 12, 0, tzinfo=timezone.utc),
    location=GeoPoint(latitude_deg=44.5, longitude_deg=-63.2, depth_m=120.0),
    observation_type=ObservationType.CALL,
    taxon="Balaenoptera musculus",
    min_frequency_hz=12.0,
    max_frequency_hz=45.0,
    duration_s=18.5,
    sound_pressure_level_db=142.0,
)

dataset = Dataset(
    dataset_id="scotian-shelf-2026",
    version="1.0.0",
    title="Scotian Shelf passive acoustic survey",
    created_at=datetime(2026, 5, 2, tzinfo=timezone.utc),
    observations=[observation],
)

print(dataset.frequency_band_hz)  # (12.0, 45.0)
```

Validate a YAML or JSON document:

```bash
mariphony validate dataset.yaml
mariphony validate observation.json --schema observation
```

Inspect the ontology and print a JSON Schema:

```bash
mariphony list-taxa
mariphony schema dataset
```

Validate a recording or annotation, export the versioned schemas, or search
the hierarchical acoustic sound-code registries:

```bash
mariphony-spec validate examples/coral_reef_vector_sensor.json
mariphony-spec validate examples/deep_sea_beaked_whale.json
mariphony-spec export-schemas --out schemas/json/v0.1
mariphony-spec ontology search "beaked whale"
```

The biological (`BIO`), geological (`GEO`), and anthropogenic (`ANT`)
registries live in `src/mariphony_spec/ontology/data/`. Annotation code
fields must use an ID registered in those files; unknown or provisional
biological sounds can use a structured mystery code, such as
`BIO.MYSTERY.COASTAL.FISH_LIKE`.

The same calls from Python:

```python
from pathlib import Path

from mariphony_spec import validate_file
from mariphony_spec.ontology import DEFAULT_ONTOLOGY

dataset = validate_file(Path("dataset.yaml"))
print(DEFAULT_ONTOLOGY.overlapping(15.0, 60.0))
```

## Units

Every field name carries its unit and every quantity is SI:

- frequency in hertz (`_hz`)
- duration in seconds (`_s`)
- depth in metres (`_m`)
- sound pressure level in decibels referenced to one micropascal

Timestamps must carry a timezone offset. Models reject unknown fields, so a misspelled key fails instead of being dropped.

## Development

```bash
ruff check .
mypy
pytest
```

Continuous integration runs the same three commands on every push and pull request.

## Licence

Apache-2.0. See [LICENSE](LICENSE).
