# mariphony-spec

<p>
  <img src="https://img.shields.io/badge/release-v0.2.0--dev-0F0F12?style=flat-square&labelColor=09090B&color=38BDF8" alt="v0.2.0-dev" /> [![DOI](https://zenodo.org/badge/DOI/10.5281/zenodo.25317141.svg)](https://doi.org/10.5281/zenodo.25317141)
  <img src="https://img.shields.io/badge/license-Apache--2.0-0F0F12?style=flat-square&labelColor=09090B&color=A1A1AA" alt="Apache-2.0" />
  <img src="https://img.shields.io/badge/coverage-100%25%20branch-0F0F12?style=flat-square&labelColor=09090B&color=10B981" alt="100% coverage" />
  <img src="https://img.shields.io/badge/standards-ISO%2018405%20%C2%B7%20HMD%20%C2%B7%20EOV-0F0F12?style=flat-square&labelColor=09090B&color=F59E0B" alt="ISO 18405 HMD EOV" />
</p>

**Universal Ocean Sound Essential Ocean Variable (EOV) schemas, ISO 18405:2017 acoustic metrology, Hybrid Millidecade Spectra (HMD), multi-taxa `BIO / GEO / ANT` ontology, and validation CLI for the Mariphony ecosystem.**

![Mariphony-Spec Universal Ocean Sound EOV Schema & Ecosystem Dataflow](docs/assets/eov_schema_architecture.png)

Marine bioacoustics data has historically been fragmented across incompatible lab formats, pressure-only hydrophone logs that omit particle motion, and uncalibrated recordings lacking standardized ISO 18405 references or Hybrid Millidecade Spectra (HMD) grids. `mariphony-spec` defines the strict, SI-unit Pydantic v2 data contract shared across all 8 Mariphony repositories.

---

## ISO 18405:2017 Acoustic Quantities (`mariphony_spec.standards.iso18405`)

| Quantity (`ISO18405Quantity`) | Symbol | Canonical Unit | SI Reference ($x_0$) | ISO 18405:2017 Clause |
| :--- | :--- | :--- | :--- | :--- |
| `SOUND_PRESSURE_LEVEL` | $L_p$ | `dB re 1 uPa^2` | `1e-12 Pa^2` | §3.2.1.1 |
| `SOUND_EXPOSURE_LEVEL` | $L_E$ | `dB re 1 uPa^2*s` | `1e-12 Pa^2*s` | §3.2.1.5 |
| `PARTICLE_VELOCITY_LEVEL` | $L_u$ | `dB re 1 (nm/s)^2` *(or `(m/s)^2`)* | `1e-18 (m/s)^2` | §3.2.1.13 |
| `PARTICLE_ACCELERATION_LEVEL` | $L_a$ | `dB re 1 (um/s^2)^2` | `1e-12 (m/s^2)^2` | §3.2.1.14 |
| `PROPAGATION_LOSS` | $N_{\mathrm{PL}}$ | `dB` | `1.0` | §3.4.1.4 |
| `SOURCE_LEVEL` | $L_S$ | `dB re 1 uPa^2*m^2` | `1e-12 Pa^2*m^2` | §3.3.1.8 |

---

## Hybrid Millidecade Spectra (`mariphony_spec.schemas.hmd`)

![Hybrid Millidecade Spectra band center frequency and bandwidth structure across 1 Hz to 24 kHz](docs/assets/hmd_band_structure.png)
*Generated from `generate_hmd_bands(1.0, 24_000.0)`: 1 Hz linear bins up to `435 Hz` transitioning cleanly into logarithmic millidecade bands ($f_c = 10^{m/1000}$, $\Delta f \approx 0.002303 f_c$) matching NOAA SoundCoop and MBARI ADEON conventions.*

---

## Core Modules & Quickstart

```bash
uv sync --extra dev
uv run mariphony-spec --help
uv run pytest
```

<details>
<summary><strong>Python SDK Example (ISO 18405 + HMD + Ontology)</strong></summary>

```python
from mariphony_spec import (
    ISO18405Measurement,
    ISO18405Quantity,
    generate_hmd_bands,
)

vel = ISO18405Measurement(
    quantity=ISO18405Quantity.PARTICLE_VELOCITY_LEVEL,
    value_db=-120.0,
    unit="dB re 1 (m/s)^2",
).to_canonical()
assert vel.unit == "dB re 1 (nm/s)^2" and vel.value_db == 60.0

bands = generate_hmd_bands(1.0, 24_000.0)
```

</details>

---

## Citation

Machine-readable citation metadata is provided in [`CITATION.cff`](CITATION.cff) (CFF 1.2.0), along with a reusable ecosystem template in [`docs/CITATION.cff.template`](docs/CITATION.cff.template).

---

## Scientific References

| Implemented Module / Standard | Reference |
| :--- | :--- |
| Standardized underwater acoustic quantities & reference values (`standards/iso18405.py`) | ISO (2017). *ISO 18405:2017 Underwater acoustics — Terminology*. International Organization for Standardization, Geneva. |
| ADEON soundscape & ISO 18405 implementation conventions | Ainslie, M. A., Miksis-Olds, J. L., Martin, B., Heaney, K., de Jong, C. A. F., von Benda-Beckmann, A. M., & Lyons, A. P. (2018 / 2020). *ADEON Underwater Soundscape and Modeling Metadata Standard* (Version 1.0 & Updates). Technical Report by JASCO Applied Sciences for ADEON Prime Contract No. M16PC00003. |
| Hybrid Millidecade Spectra (`schemas/hmd.py`) | Martin, S. B., Gaudet, B. J., Klinck, H., Dugan, P. J., Miksis-Olds, J. L., Mellinger, D. K., Mann, D. A., Boebel, O., Wilson, C. C., Ponirakis, D. W., & Moors-Murphy, H. (2021). Hybrid millidecade spectra: A practical format for exchange of long-term ambient sound data. *JASA Express Letters*, 1(1), 011203. https://doi.org/10.1121/10.0003324 |
| Ocean Sound EOV metadata & interoperability model | Tyack, P., Akamatsu, T., Boebel, O., Chapuis, L., Debusschere, E., de Jong, C., Erbe, C., Evans, K., Gedamke, J., Gridley, T., Haralabus, G., Jenkins, R., Miksis-Olds, J., Sagen, H., Thomsen, F., Thomisch, K., & Urban, E. (2023). *Ocean Sound Essential Ocean Variable Implementation Plan*. International Quiet Ocean Experiment (IQOE) / SCOR / POGO, Zenodo. https://doi.org/10.5281/zenodo.10067187 |
| Anthropocene ocean soundscape taxonomy (`BIO` / `GEO` / `ANT`) | Duarte, C. M., et al. (2021). The soundscape of the Anthropocene ocean. *Science*, 371(6529), eaba4658. https://doi.org/10.1126/science.aba4658 |
| Particle motion sensor & small-tank acoustics metadata | Nedelec, S. L., et al. (2016). *Methods in Ecology and Evolution*, 7(7), 836–842 (https://doi.org/10.1111/2041-210X.12544); Popper, A. N., & Hawkins, A. D. (2018). *JASA*, 143(1), 470–488 (https://doi.org/10.1121/1.5021594); Rogers, P. H., et al. (2016). *The Effects of Noise on Aquatic Life II*, Springer (https://doi.org/10.1007/978-1-4939-2981-8_115). |

---

**Mariphony Ecosystem:** [**`mariphony-spec`**](https://github.com/Mariphony/mariphony-spec) · [`mariphony-physics`](https://github.com/Mariphony/mariphony-physics) · [`mariphony-vault`](https://github.com/Mariphony/mariphony-vault) · [`mariphony-ai`](https://github.com/Mariphony/mariphony-ai) · [`mariphony-twin`](https://github.com/Mariphony/mariphony-twin) · [`mariphony-policy`](https://github.com/Mariphony/mariphony-policy) · [`mariphony-hw`](https://github.com/Mariphony/mariphony-hw) · [`mariphony-studio`](https://github.com/Mariphony/mariphony-studio) · [Apache-2.0](LICENSE)
