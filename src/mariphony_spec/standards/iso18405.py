"""ISO 18405:2017 underwater acoustics quantities, references, and conversions.

Implements standardized terminology, reference values, unit validation, and
exact decibel/linear conversions for underwater sound pressure, sound exposure,
particle velocity, particle acceleration, propagation loss, and source level
following ISO 18405:2017 (*Underwater acoustics — Terminology*).
"""

from __future__ import annotations

import math
from enum import StrEnum

from pydantic import BaseModel, ConfigDict, Field, model_validator


class ISO18405Quantity(StrEnum):
    """Standardized ISO 18405:2017 underwater acoustic level quantities."""

    SOUND_PRESSURE_LEVEL = "sound_pressure_level"
    SOUND_EXPOSURE_LEVEL = "sound_exposure_level"
    PARTICLE_VELOCITY_LEVEL = "particle_velocity_level"
    PARTICLE_ACCELERATION_LEVEL = "particle_acceleration_level"
    PROPAGATION_LOSS = "propagation_loss"
    SOURCE_LEVEL = "source_level"


class ISO18405ReferenceSpec(BaseModel):
    """Canonical ISO 18405:2017 reference specification for an acoustic quantity.

    Attributes
    ----------
    quantity : ISO18405Quantity
        Standardized acoustic quantity identifier.
    symbol : str
        ISO 18405 mathematical symbol (e.g., ``L_p``, ``L_E``, ``L_u``).
    canonical_unit : str
        Canonical decibel unit string (e.g., ``dB re 1 uPa^2``).
    reference_value_si : float
        Reference value in base SI units (e.g., ``1e-12`` Pa^2 for 1 uPa^2).
    si_unit : str
        Linear SI unit of the underlying mean-square or ratio quantity.
    iso_clause : str
        Relevant ISO 18405:2017 clause reference.
    unit_offsets_db : dict[str, float]
        Mapping from accepted unit strings to the additive offset (dB) required
        to convert a level expressed in that unit into ``canonical_unit``.
    """

    model_config = ConfigDict(extra="forbid", frozen=True)

    quantity: ISO18405Quantity
    symbol: str
    canonical_unit: str
    reference_value_si: float = Field(gt=0.0)
    si_unit: str
    iso_clause: str
    unit_offsets_db: dict[str, float]


ISO18405_REGISTRY: dict[ISO18405Quantity, ISO18405ReferenceSpec] = {
    ISO18405Quantity.SOUND_PRESSURE_LEVEL: ISO18405ReferenceSpec(
        quantity=ISO18405Quantity.SOUND_PRESSURE_LEVEL,
        symbol="L_p",
        canonical_unit="dB re 1 uPa^2",
        reference_value_si=1e-12,
        si_unit="Pa^2",
        iso_clause="ISO 18405:2017 §3.2.1.1",
        unit_offsets_db={
            "dB re 1 uPa^2": 0.0,
            "dB re 1 uPa": 0.0,
            "dB re 1 Pa^2": 120.0,
        },
    ),
    ISO18405Quantity.SOUND_EXPOSURE_LEVEL: ISO18405ReferenceSpec(
        quantity=ISO18405Quantity.SOUND_EXPOSURE_LEVEL,
        symbol="L_E",
        canonical_unit="dB re 1 uPa^2*s",
        reference_value_si=1e-12,
        si_unit="Pa^2*s",
        iso_clause="ISO 18405:2017 §3.2.1.5",
        unit_offsets_db={
            "dB re 1 uPa^2*s": 0.0,
            "dB re 1 Pa^2*s": 120.0,
        },
    ),
    ISO18405Quantity.PARTICLE_VELOCITY_LEVEL: ISO18405ReferenceSpec(
        quantity=ISO18405Quantity.PARTICLE_VELOCITY_LEVEL,
        symbol="L_u",
        canonical_unit="dB re 1 (nm/s)^2",
        reference_value_si=1e-18,
        si_unit="(m/s)^2",
        iso_clause="ISO 18405:2017 §3.2.1.13",
        unit_offsets_db={
            "dB re 1 (nm/s)^2": 0.0,
            "dB re 1 (um/s)^2": 60.0,
            "dB re 1 (m/s)^2": 180.0,
        },
    ),
    ISO18405Quantity.PARTICLE_ACCELERATION_LEVEL: ISO18405ReferenceSpec(
        quantity=ISO18405Quantity.PARTICLE_ACCELERATION_LEVEL,
        symbol="L_a",
        canonical_unit="dB re 1 (um/s^2)^2",
        reference_value_si=1e-12,
        si_unit="(m/s^2)^2",
        iso_clause="ISO 18405:2017 §3.2.1.14",
        unit_offsets_db={
            "dB re 1 (um/s^2)^2": 0.0,
            "dB re 1 (m/s^2)^2": 120.0,
        },
    ),
    ISO18405Quantity.PROPAGATION_LOSS: ISO18405ReferenceSpec(
        quantity=ISO18405Quantity.PROPAGATION_LOSS,
        symbol="N_PL",
        canonical_unit="dB",
        reference_value_si=1.0,
        si_unit="1",
        iso_clause="ISO 18405:2017 §3.4.1.4",
        unit_offsets_db={
            "dB": 0.0,
            "dB re 1 m^2": 0.0,
        },
    ),
    ISO18405Quantity.SOURCE_LEVEL: ISO18405ReferenceSpec(
        quantity=ISO18405Quantity.SOURCE_LEVEL,
        symbol="L_S",
        canonical_unit="dB re 1 uPa^2*m^2",
        reference_value_si=1e-12,
        si_unit="Pa^2*m^2",
        iso_clause="ISO 18405:2017 §3.3.1.8",
        unit_offsets_db={
            "dB re 1 uPa^2*m^2": 0.0,
            "dB re 1 uPa @ 1 m": 0.0,
            "dB re 1 Pa^2*m^2": 120.0,
        },
    ),
}


def get_iso18405_spec(quantity: ISO18405Quantity) -> ISO18405ReferenceSpec:
    """Return the canonical ISO 18405:2017 reference specification for a quantity.

    Parameters
    ----------
    quantity : ISO18405Quantity
        Acoustic quantity to look up.

    Returns
    -------
    ISO18405ReferenceSpec
        Immutable reference specification.
    """
    return ISO18405_REGISTRY[quantity]


def validate_iso18405_unit(quantity: ISO18405Quantity, unit: str) -> str:
    """Validate that a decibel unit string is legal for an ISO 18405 quantity.

    Parameters
    ----------
    quantity : ISO18405Quantity
        Target acoustic quantity.
    unit : str
        Unit string to validate.

    Returns
    -------
    str
        The validated unit string.

    Raises
    ------
    ValueError
        If ``unit`` is not a recognized reference unit for ``quantity``.
    """
    spec = ISO18405_REGISTRY[quantity]
    if unit not in spec.unit_offsets_db:
        allowed = ", ".join(sorted(spec.unit_offsets_db))
        raise ValueError(
            f"Invalid unit {unit!r} for ISO 18405 quantity {quantity.value!r}; "
            f"expected one of: {allowed}"
        )
    return unit


def convert_reference_db(
    level_db: float,
    from_unit: str,
    to_unit: str,
    quantity: ISO18405Quantity,
) -> float:
    """Convert an ISO 18405 decibel level between reference units.

    Parameters
    ----------
    level_db : float
        Acoustic level expressed in ``from_unit``.
    from_unit : str
        Source unit string registered for ``quantity``.
    to_unit : str
        Destination unit string registered for ``quantity``.
    quantity : ISO18405Quantity
        Acoustic quantity being converted.

    Returns
    -------
    float
        Equivalent decibel level expressed in ``to_unit``.
    """
    validate_iso18405_unit(quantity, from_unit)
    validate_iso18405_unit(quantity, to_unit)
    offsets = ISO18405_REGISTRY[quantity].unit_offsets_db
    canonical_db = level_db + offsets[from_unit]
    return canonical_db - offsets[to_unit]


def linear_to_iso18405_db(quantity: ISO18405Quantity, linear_si_value: float) -> float:
    """Convert a strictly positive linear SI value to canonical ISO 18405 dB.

    Parameters
    ----------
    quantity : ISO18405Quantity
        Target acoustic quantity.
    linear_si_value : float
        Mean-square or ratio quantity in base SI units (must be > 0 and finite).

    Returns
    -------
    float
        Level in the quantity's canonical ISO 18405 decibel unit.
    """
    if not math.isfinite(linear_si_value) or linear_si_value <= 0.0:
        raise ValueError("linear_si_value must be finite and strictly positive")
    ref_si = ISO18405_REGISTRY[quantity].reference_value_si
    return 10.0 * math.log10(linear_si_value / ref_si)


def iso18405_db_to_linear(quantity: ISO18405Quantity, level_db: float) -> float:
    """Convert a canonical ISO 18405 decibel level to linear base SI units.

    Parameters
    ----------
    quantity : ISO18405Quantity
        Source acoustic quantity.
    level_db : float
        Level in the quantity's canonical ISO 18405 decibel unit.

    Returns
    -------
    float
        Linear value in base SI units.
    """
    if not math.isfinite(level_db):
        raise ValueError("level_db must be finite")
    ref_si = ISO18405_REGISTRY[quantity].reference_value_si
    return float(ref_si * (10.0 ** (level_db / 10.0)))


class ISO18405Measurement(BaseModel):
    """Validated ISO 18405:2017 acoustic level measurement with unit conversion.

    Attributes
    ----------
    quantity : ISO18405Quantity
        Standardized ISO 18405 quantity type.
    value_db : float
        Finite decibel level.
    unit : str
        Reference unit string validated against ``ISO18405_REGISTRY``.
    """

    model_config = ConfigDict(extra="forbid")

    quantity: ISO18405Quantity
    value_db: float = Field(allow_inf_nan=False)
    unit: str

    @model_validator(mode="after")
    def _check_unit_matches_quantity(self) -> ISO18405Measurement:
        validate_iso18405_unit(self.quantity, self.unit)
        return self

    def to_canonical(self) -> ISO18405Measurement:
        """Return an equivalent measurement in the quantity's canonical unit."""
        spec = ISO18405_REGISTRY[self.quantity]
        canonical_db = convert_reference_db(
            self.value_db,
            from_unit=self.unit,
            to_unit=spec.canonical_unit,
            quantity=self.quantity,
        )
        return ISO18405Measurement(
            quantity=self.quantity,
            value_db=canonical_db,
            unit=spec.canonical_unit,
        )

    def to_linear_si(self) -> float:
        """Return the underlying linear value in base SI units."""
        canonical = self.to_canonical()
        return iso18405_db_to_linear(self.quantity, canonical.value_db)
