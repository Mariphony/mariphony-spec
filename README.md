# mariphony-spec

<p>
  <img src="https://img.shields.io/badge/release-v0.1.1-0F0F12?style=flat-square&labelColor=09090B&color=38BDF8" alt="v0.1.1" />
  <img src="https://img.shields.io/badge/license-Apache--2.0-0F0F12?style=flat-square&labelColor=09090B&color=A1A1AA" alt="Apache-2.0" />
  <img src="https://img.shields.io/badge/coverage-100%25%20(179%20tests)-0F0F12?style=flat-square&labelColor=09090B&color=10B981" alt="179 tests" />
  <img src="https://img.shields.io/badge/standard-Ocean%20Sound%20EOV-0F0F12?style=flat-square&labelColor=09090B&color=38BDF8" alt="Ocean Sound EOV" />
</p>

**Universal Ocean Sound Essential Ocean Variable (EOV) schemas, multi-taxa `BIO / GEO / ANT` acoustic ontology, and validation CLI for the Mariphony ecosystem.**

![Mariphony-Spec Universal Ocean Sound EOV Schema & Ecosystem Dataflow](docs/assets/eov_schema_architecture.png)

Marine bioacoustics data has historically been fragmented across incompatible lab formats, pressure-only hydrophone logs that omit particle motion, and uncalibrated recordings lacking deployment or tank geometry metadata. `mariphony-spec` defines the strict, SI-unit Pydantic v2 data contract shared across all 8 Mariphony repositories.

---

## Core Schemas & CLI

| Component | Purpose |
| :--- | :--- |
| `mariphony_spec.schemas.sensors` | `SensorHardwareMetadata`, `CalibrationCurve` (hydrophone, 3-axis vector sensor & geophone channels) |
| `mariphony_spec.schemas.deployment` | `DeploymentMetadata`, `LabTankMetadata` (small-tank standing-wave geometry), `MultiModalSync` (eDNA / video / AIS) |
| `mariphony_spec.schemas.recording` | `RecordingAsset` (calibrated SI-unit audio/Zarr metadata, `DEFENSE_SANITIZED` provenance flags) |
| `mariphony_spec.ontology` | Hierarchical `BIO` / `GEO` / `ANT` taxonomy loader, `BIO.MYSTERY.*` registry, and annotation validator |
| `mariphony-spec` CLI | Validate JSON/JSONL manifests, inspect ontology codes, and export JSON Schema definitions |

## Quickstart

```bash
uv sync --extra dev
uv run mariphony-spec --help
uv run pytest
```

<details>
<summary><strong>Python SDK &amp; CLI Validation Example</strong></summary>

```python
from mariphony_spec.ontology import get_ontology

ontology = get_ontology()
assert ontology.is_valid("BIO.MYSTERY.UNCLASSIFIED")
```

```bash
uv run mariphony-spec ontology list --prefix BIO.CET
```

</details>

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

**Mariphony Ecosystem:** [**`mariphony-spec`**](https://github.com/Mariphony/mariphony-spec) · [`mariphony-physics`](https://github.com/Mariphony/mariphony-physics) · [`mariphony-vault`](https://github.com/Mariphony/mariphony-vault) · [`mariphony-ai`](https://github.com/Mariphony/mariphony-ai) · [`mariphony-twin`](https://github.com/Mariphony/mariphony-twin) · [`mariphony-policy`](https://github.com/Mariphony/mariphony-policy) · [`mariphony-hw`](https://github.com/Mariphony/mariphony-hw) · [`mariphony-studio`](https://github.com/Mariphony/mariphony-studio) · [Apache-2.0](LICENSE)
