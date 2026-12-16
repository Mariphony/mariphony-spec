"""Tests for Hybrid Millidecade Spectra (HMD) band generation and schema."""

from __future__ import annotations

import math
from datetime import UTC, datetime

import pytest
from pydantic import ValidationError

from mariphony_spec.schemas.hmd import (
    HMD_DEFAULT_CROSSOVER_HZ,
    HybridMillidecadeSpectrum,
    generate_hmd_bands,
)
from mariphony_spec.standards import ISO18405Quantity


def test_generate_hmd_bands_hybrid_default_range() -> None:
    bands = generate_hmd_bands(f_min_hz=1.0, f_max_hz=24_000.0)
    linear = [b for b in bands if not b.is_millidecade]
    milli = [b for b in bands if b.is_millidecade]

    assert len(linear) == 435
    assert linear[0].center_hz == 1.0
    assert linear[0].bandwidth_hz == pytest.approx(1.0)
    assert linear[-1].center_hz == HMD_DEFAULT_CROSSOVER_HZ

    assert len(milli) > 1500
    assert milli[0].center_hz > HMD_DEFAULT_CROSSOVER_HZ
    assert milli[0].bandwidth_hz > 1.0
    assert milli[-1].center_hz <= 24_000.0
    assert [b.index for b in bands] == list(range(len(bands)))


def test_generate_hmd_bands_linear_only_and_millidecade_only() -> None:
    lin_only = generate_hmd_bands(f_min_hz=10.0, f_max_hz=100.0, crossover_hz=435.0)
    assert len(lin_only) == 91
    assert all(not b.is_millidecade for b in lin_only)

    log_only = generate_hmd_bands(f_min_hz=500.0, f_max_hz=1_000.0, crossover_hz=435.0)
    assert len(log_only) > 0
    assert all(b.is_millidecade for b in log_only)
    assert log_only[0].center_hz > 500.0
    assert log_only[-1].center_hz == pytest.approx(1_000.0)


@pytest.mark.parametrize(
    ("f_min", "f_max", "crossover", "msg"),
    [
        (0.5, 100.0, 435.0, "f_min_hz"),
        (math.nan, 100.0, 435.0, "f_min_hz"),
        (100.0, 100.0, 435.0, "f_max_hz"),
        (10.0, math.inf, 435.0, "f_max_hz"),
        (10.0, 100.0, 0.5, "crossover_hz"),
        (10.0, 100.0, math.nan, "crossover_hz"),
    ],
)
def test_generate_hmd_bands_rejects_invalid_bounds(
    f_min: float,
    f_max: float,
    crossover: float,
    msg: str,
) -> None:
    with pytest.raises(ValueError, match=msg):
        generate_hmd_bands(f_min_hz=f_min, f_max_hz=f_max, crossover_hz=crossover)


def test_hybrid_millidecade_spectrum_valid_and_netcdf_attrs() -> None:
    bands = generate_hmd_bands(f_min_hz=10.0, f_max_hz=600.0)
    freqs = [b.center_hz for b in bands]
    psd = [[65.0 for _ in freqs], [66.5 for _ in freqs]]

    spec = HybridMillidecadeSpectrum(
        product_id="hmd-scotian-001",
        recording_id="rec-scotian-001",
        start_time_utc=datetime(2026, 6, 1, 0, 0, tzinfo=UTC),
        end_time_utc=datetime(2026, 6, 1, 0, 2, tzinfo=UTC),
        averaging_window_s=60.0,
        quantity=ISO18405Quantity.SOUND_PRESSURE_LEVEL,
        f_min_hz=10.0,
        f_max_hz=600.0,
        frequency_hz=freqs,
        psd_db=psd,
    )
    attrs = spec.to_netcdf_attrs()
    assert attrs["Conventions"] == "CF-1.8, ACDD-1.3"
    assert attrs["frequency_bins"] == len(freqs)
    assert attrs["time_bins"] == 2
    assert attrs["iso18405_quantity"] == "sound_pressure_level"


def test_hybrid_millidecade_spectrum_validation_errors() -> None:
    bands = generate_hmd_bands(f_min_hz=10.0, f_max_hz=50.0)
    freqs = [b.center_hz for b in bands]
    t0 = datetime(2026, 6, 1, 0, 0, tzinfo=UTC)
    t1 = datetime(2026, 6, 1, 0, 1, tzinfo=UTC)

    # Naive timestamp
    with pytest.raises(ValidationError, match="timezone-aware"):
        HybridMillidecadeSpectrum(
            product_id="p1",
            recording_id="r1",
            start_time_utc=datetime(2026, 6, 1, 0, 0),
            end_time_utc=t1,
            f_min_hz=10.0,
            f_max_hz=50.0,
            frequency_hz=freqs,
            psd_db=[[60.0 for _ in freqs]],
        )

    # end <= start
    with pytest.raises(ValidationError, match="strictly after"):
        HybridMillidecadeSpectrum(
            product_id="p1",
            recording_id="r1",
            start_time_utc=t1,
            end_time_utc=t0,
            f_min_hz=10.0,
            f_max_hz=50.0,
            frequency_hz=freqs,
            psd_db=[[60.0 for _ in freqs]],
        )

    # Wrong frequency length
    with pytest.raises(ValidationError, match="does not match expected HMD band count"):
        HybridMillidecadeSpectrum(
            product_id="p1",
            recording_id="r1",
            start_time_utc=t0,
            end_time_utc=t1,
            f_min_hz=10.0,
            f_max_hz=50.0,
            frequency_hz=freqs[:-1],
            psd_db=[[60.0 for _ in freqs[:-1]]],
        )

    # Deviating center frequency
    shifted = list(freqs)
    shifted[0] = shifted[0] + 0.25
    with pytest.raises(ValidationError, match="deviates from expected HMD center"):
        HybridMillidecadeSpectrum(
            product_id="p1",
            recording_id="r1",
            start_time_utc=t0,
            end_time_utc=t1,
            f_min_hz=10.0,
            f_max_hz=50.0,
            frequency_hz=shifted,
            psd_db=[[60.0 for _ in freqs]],
        )

    # Wrong PSD row length
    with pytest.raises(ValidationError, match="psd_db\\[0\\] length"):
        HybridMillidecadeSpectrum(
            product_id="p1",
            recording_id="r1",
            start_time_utc=t0,
            end_time_utc=t1,
            f_min_hz=10.0,
            f_max_hz=50.0,
            frequency_hz=freqs,
            psd_db=[[60.0]],
        )

    # Non-finite PSD value
    bad_row = [60.0 for _ in freqs]
    bad_row[0] = math.nan
    with pytest.raises(ValidationError, match="non-finite"):
        HybridMillidecadeSpectrum(
            product_id="p1",
            recording_id="r1",
            start_time_utc=t0,
            end_time_utc=t1,
            f_min_hz=10.0,
            f_max_hz=50.0,
            frequency_hz=freqs,
            psd_db=[bad_row],
        )
