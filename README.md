# mariphony-spec

**Universal Ocean Sound Essential Ocean Variable (EOV) schemas, multi-taxa acoustic ontology, and validation CLI for the Mariphony ecosystem.**

Marine bioacoustics data has historically been fragmented across incompatible lab formats, pressure-only hydrophone logs that omit particle motion, and uncalibrated recordings lacking deployment or tank geometry metadata. `mariphony-spec` establishes a strict, SI-unit Pydantic v2 data contract shared across all 8 Mariphony repositories—covering pressure hydrophones, 3-axis vector sensors, seabed geophones, laboratory tank calibration, multi-modal synchronization (eDNA, video, AIS), and the `BIO / GEO / ANT` acoustic ontology (including `BIO.MYSTERY.*` unverified biological signals).

---

## Architecture & Ecosystem Dataflow

![Mariphony-Spec Universal Ocean Sound EOV Schema & Ecosystem Dataflow](docs/assets/eov_schema_architecture.png)

```mermaid
flowchart LR
    SPEC["mariphony-spec<br/>EOV Schemas · Ontology · CLI"]
    HW["mariphony-hw<br/>CAD · AFE · C11 · HIL Cal"]
    PHY["mariphony-physics<br/>Mackenzie · F–G · Particle Motion"]
    VLT["mariphony-vault<br/>Zarr/STAC · Defense Scrubber"]
    AI["mariphony-ai<br/>SSL · 3-Stem · ONNX · Density"]
    TWN["mariphony-twin<br/>Dark Fleet · PCoD · Food Web"]
    PLC["mariphony-policy<br/>Rulebook 2026.1 · Routing · EIA"]
    STD["mariphony-studio<br/>Unified 5-Workspace Cockpit"]

    SPEC --> HW & PHY & VLT & AI & TWN & PLC & STD
```

---

## Core Modules & CLI

| Component | Purpose |
| :--- | :--- |
| `mariphony_spec.schemas.sensors` | `SensorHardwareMetadata`, `CalibrationCurve` (hydrophone sensitivity, 3-axis vector sensor & geophone channels) |
| `mariphony_spec.schemas.deployment` | `DeploymentMetadata`, `LabTankMetadata` (small-tank standing-wave geometry), `MultiModalSync` (eDNA / optical / AIS) |
| `mariphony_spec.schemas.recording` | `RecordingAsset` (calibrated SI-unit audio/Zarr metadata, `DEFENSE_SANITIZED` provenance flags) |
| `mariphony_spec.ontology` | Hierarchical `BIO` / `GEO` / `ANT` taxonomy loader, `BIO.MYSTERY.*` registry, and acoustic annotation validation |
| `mariphony-spec` CLI | Validate JSON/JSONL manifests, inspect ontology codes, and export JSON Schema definitions |

---

## Quickstart

```bash
uv sync --extra dev
uv run mariphony-spec --help
uv run pytest
```

```python
from mariphony_spec.ontology import get_ontology

ontology = get_ontology()
assert ontology.is_valid("BIO.MYSTERY.UNCLASSIFIED")
```

---

## Scientific References

| Implemented Module / Contract | Reference |
| :--- | :--- |
| Ocean Sound EOV metadata & interoperability model | Tyack, P., Akamatsu, T., Boebel, O., Chapuis, L., Debusschere, E., de Jong, C., Erbe, C., Evans, K., Gedamke, J., Gridley, T., Haralabus, G., Jenkins, R., Miksis-Olds, J., Sagen, H., Thomsen, F., Thomisch, K., & Urban, E. (2023). *Ocean Sound Essential Ocean Variable Implementation Plan*. International Quiet Ocean Experiment (IQOE) / SCOR / POGO, Zenodo. https://doi.org/10.5281/zenodo.10067187 |
| Anthropocene ocean soundscape taxonomy (`BIO` / `GEO` / `ANT`) | Duarte, C. M., Chapuis, L., Collin, S. P., Costa, D. P., Devassy, R. P., Eguiluz, V. M., Erbe, C., Gordon, T. A. C., Halpern, B. S., Harding, H. R., Havlik, M. N., Meekan, M., Merchant, N. D., Miksis-Olds, J. L., Parsons, M., Predragovic, M., Radford, A. N., Radford, C. A., Simpson, S. D., Slabbekoorn, H., Staaterman, E., Van Opzeeland, I. C., Winderen, J., Zhang, X., & Juanes, F. (2021). The soundscape of the Anthropocene ocean. *Science*, 371(6529), eaba4658. https://doi.org/10.1126/science.aba4658 |
| Particle motion sensor & vector-channel metadata | Nedelec, S. L., Campbell, J., Radford, A. N., Simpson, S. D., & Merchant, N. D. (2016). Particle motion: the missing link in underwater acoustic ecology. *Methods in Ecology and Evolution*, 7(7), 836–842. https://doi.org/10.1111/2041-210X.12544 |
| Fish & invertebrate particle-motion sensitivity schema | Popper, A. N., & Hawkins, A. D. (2018). The importance of particle motion to fishes and invertebrates. *The Journal of the Acoustical Society of America*, 143(1), 470–488. https://doi.org/10.1121/1.5021594 |
| Small-tank laboratory acoustics metadata (`LabTankMetadata`) | Rogers, P. H., Hawkins, A. D., Popper, A. N., Fay, R. R., & Gray, M. D. (2016). Parvulescu Revisited: Small Tank Acoustics for Bioacousticians. In A. N. Popper & A. Hawkins (Eds.), *The Effects of Noise on Aquatic Life II* (Vol. 875, pp. 933–941). Springer. https://doi.org/10.1007/978-1-4939-2981-8_115 |

---

## Mariphony Ecosystem

| Repository | Role | Service Port |
| :--- | :--- | :--- |
| [**mariphony-spec**](https://github.com/Mariphony/mariphony-spec) | Universal Ocean Sound EOV schemas, ontology, CLI | Library / CLI |
| [**mariphony-physics**](https://github.com/Mariphony/mariphony-physics) | Seawater absorption, particle motion, lab tank calibrator | `:8000` |
| [**mariphony-vault**](https://github.com/Mariphony/mariphony-vault) | Zarr/STAC archive, defense acoustic scrubber, mystery atlas | `:8001` |
| [**mariphony-ai**](https://github.com/Mariphony/mariphony-ai) | Physics-informed SSL model, 3-stem separator, density, ONNX | `:8002` |
| [**mariphony-twin**](https://github.com/Mariphony/mariphony-twin) | Non-AIS dark fleet, emerging noise, PCoD, food-web cascades | `:8003` |
| [**mariphony-policy**](https://github.com/Mariphony/mariphony-policy) | Multi-taxa rulebook, whale-safe routing, EIA reports, reef restoration | `:8004` |
| [**mariphony-hw**](https://github.com/Mariphony/mariphony-hw) | Parametric CAD, JFET AFE electronics, C11 firmware, HIL tools | Hardware / C11 |
| [**mariphony-studio**](https://github.com/Mariphony/mariphony-studio) | Unified 5-workspace scientific cockpit & Docker orchestrator | `:5173` |

## License

Licensed under the [Apache License 2.0](LICENSE).
