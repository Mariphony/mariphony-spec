"""Tests for ISO 18405:2017 standardized acoustic quantities and conversions."""

from __future__ import annotations

import math

import pytest
from pydantic import ValidationError

from mariphony_spec.standards import (
    ISO18405_REGISTRY,
    ISO18405Measurement,
    ISO18405Quantity,
    convert_reference_db,
    get_iso18405_spec,
    iso18405_db_to_linear,
    linear_to_iso18405_db,
    validate_iso18405_unit,
)


def test_registry_covers_all_iso18405_quantities() -> None:
    assert set(ISO18405_REGISTRY.keys()) == set(ISO18405Quantity)
    spl = get_iso18405_spec(ISO18405Quantity.SOUND_PRESSURE_LEVEL)
    assert spl.symbol == "L_p"
    assert spl.canonical_unit == "dB re 1 uPa^2"
    assert spl.reference_value_si == pytest.approx(1e-12)


def test_validate_iso18405_unit_accepts_registered_and_rejects_unknown() -> None:
    assert (
        validate_iso18405_unit(
            ISO18405Quantity.PARTICLE_VELOCITY_LEVEL,
            "dB re 1 (m/s)^2",
        )
        == "dB re 1 (m/s)^2"
    )
    with pytest.raises(ValueError, match="Invalid unit"):
        validate_iso18405_unit(ISO18405Quantity.SOUND_PRESSURE_LEVEL, "dB re 1 (nm/s)^2")


def test_convert_reference_db_particle_velocity_and_pressure() -> None:
    # 0 dB re 1 (m/s)^2 == 180 dB re 1 (nm/s)^2
    vel_nm = convert_reference_db(
        0.0,
        from_unit="dB re 1 (m/s)^2",
        to_unit="dB re 1 (nm/s)^2",
        quantity=ISO18405Quantity.PARTICLE_VELOCITY_LEVEL,
    )
    assert vel_nm == pytest.approx(180.0)

    # Reverse conversion
    vel_m = convert_reference_db(
        180.0,
        from_unit="dB re 1 (nm/s)^2",
        to_unit="dB re 1 (m/s)^2",
        quantity=ISO18405Quantity.PARTICLE_VELOCITY_LEVEL,
    )
    assert vel_m == pytest.approx(0.0)

    # 1 Pa^2 == 120 dB re 1 uPa^2
    spl_upa = convert_reference_db(
        0.0,
        from_unit="dB re 1 Pa^2",
        to_unit="dB re 1 uPa^2",
        quantity=ISO18405Quantity.SOUND_PRESSURE_LEVEL,
    )
    assert spl_upa == pytest.approx(120.0)


def test_linear_and_db_roundtrip_all_quantities() -> None:
    for qty in ISO18405Quantity:
        linear_in = 2.5e-6
        level = linear_to_iso18405_db(qty, linear_in)
        linear_out = iso18405_db_to_linear(qty, level)
        assert linear_out == pytest.approx(linear_in, rel=1e-12)


@pytest.mark.parametrize("bad_linear", [0.0, -1.0, math.nan, math.inf])
def test_linear_to_db_rejects_non_positive_or_non_finite(bad_linear: float) -> None:
    with pytest.raises(ValueError, match="strictly positive"):
        linear_to_iso18405_db(ISO18405Quantity.SOUND_PRESSURE_LEVEL, bad_linear)


@pytest.mark.parametrize("bad_db", [math.nan, math.inf, -math.inf])
def test_db_to_linear_rejects_non_finite(bad_db: float) -> None:
    with pytest.raises(ValueError, match="finite"):
        iso18405_db_to_linear(ISO18405Quantity.SOURCE_LEVEL, bad_db)


def test_measurement_canonical_conversion_and_validation() -> None:
    meas = ISO18405Measurement(
        quantity=ISO18405Quantity.PARTICLE_ACCELERATION_LEVEL,
        value_db=-60.0,
        unit="dB re 1 (m/s^2)^2",
    )
    canon = meas.to_canonical()
    assert canon.unit == "dB re 1 (um/s^2)^2"
    assert canon.value_db == pytest.approx(60.0)
    assert meas.to_linear_si() == pytest.approx(1e-6)

    with pytest.raises(ValidationError, match="Invalid unit"):
        ISO18405Measurement(
            quantity=ISO18405Quantity.PROPAGATION_LOSS,
            value_db=40.0,
            unit="dB re 1 uPa^2",
        )
