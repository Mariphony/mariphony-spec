"""Hybrid Millidecade Spectra (HMD) schema and frequency band generator.

Implements the NOAA SoundCoop / MBARI ADEON Hybrid Millidecade Spectra
convention: 1 Hz linear frequency bins below the crossover frequency
(default 435 Hz) transitioning to logarithmic millidecade bands above, where
each millidecade band ``m`` has center frequency ``10 ** (m / 1000)`` Hz.
"""

from __future__ import annotations

import math
from datetime import datetime

from pydantic import BaseModel, ConfigDict, Field, model_validator

from mariphony_spec.standards.iso18405 import ISO18405Quantity

HMD_DEFAULT_CROSSOVER_HZ = 435.0
"""Standard crossover frequency (Hz) between 1 Hz bins and millidecade bands."""


class HMDBand(BaseModel):
    """Single frequency bin in a Hybrid Millidecade Spectrum.

    Attributes
    ----------
    index : int
        Zero-based band index within the spectrum.
    center_hz : float
        Nominal band center frequency (Hz).
    lower_hz : float
        Lower band edge frequency (Hz).
    upper_hz : float
        Upper band edge frequency (Hz).
    is_millidecade : bool
        ``False`` for 1 Hz linear bins at or below crossover; ``True`` for
        logarithmic millidecade bands above crossover.
    """

    model_config = ConfigDict(extra="forbid", frozen=True)

    index: int = Field(ge=0)
    center_hz: float = Field(gt=0.0)
    lower_hz: float = Field(ge=0.0)
    upper_hz: float = Field(gt=0.0)
    is_millidecade: bool

    @property
    def bandwidth_hz(self) -> float:
        """Return the exact band width in hertz."""
        return self.upper_hz - self.lower_hz


def generate_hmd_bands(
    f_min_hz: float = 1.0,
    f_max_hz: float = 24_000.0,
    crossover_hz: float = HMD_DEFAULT_CROSSOVER_HZ,
) -> list[HMDBand]:
    """Generate Hybrid Millidecade (HMD) frequency bands.

    Produces 1 Hz linear bands (``f_c = k``, ``[k - 0.5, k + 0.5]`` Hz) up to
    ``min(f_max_hz, crossover_hz)``, followed by logarithmic millidecade bands
    (``f_c = 10 ** (m / 1000)``, ``[10 ** ((m - 0.5) / 1000), 10 ** ((m + 0.5) / 1000)]``)
    up to ``f_max_hz``.

    Parameters
    ----------
    f_min_hz : float, optional
        Minimum center frequency in hertz (must be >= 1.0). Defaults to 1.0.
    f_max_hz : float, optional
        Maximum center frequency in hertz (must be > ``f_min_hz``).
        Defaults to 24,000.0.
    crossover_hz : float, optional
        Transition frequency from 1 Hz linear bins to millidecade bands.
        Defaults to 435.0 Hz (NOAA SoundCoop / MBARI convention).

    Returns
    -------
    list[HMDBand]
        Ordered list of HMD frequency bands.
    """
    if not math.isfinite(f_min_hz) or f_min_hz < 1.0:
        raise ValueError("f_min_hz must be finite and >= 1.0 Hz")
    if not math.isfinite(f_max_hz) or f_max_hz <= f_min_hz:
        raise ValueError("f_max_hz must be finite and strictly greater than f_min_hz")
    if not math.isfinite(crossover_hz) or crossover_hz < 1.0:
        raise ValueError("crossover_hz must be finite and >= 1.0 Hz")

    bands: list[HMDBand] = []
    idx = 0

    # 1 Hz linear bins up to min(f_max_hz, crossover_hz)
    linear_start = math.ceil(f_min_hz)
    linear_end = min(math.floor(f_max_hz), math.floor(crossover_hz))
    for freq_int in range(linear_start, linear_end + 1):
        center = float(freq_int)
        bands.append(
            HMDBand(
                index=idx,
                center_hz=center,
                lower_hz=center - 0.5,
                upper_hz=center + 0.5,
                is_millidecade=False,
            )
        )
        idx += 1

    # Logarithmic millidecade bands strictly above crossover_hz up to f_max_hz
    if f_max_hz > crossover_hz:
        log_floor_hz = max(f_min_hz, crossover_hz)
        m_start = math.floor(1000.0 * math.log10(log_floor_hz)) + 1
        m_end = math.floor(1000.0 * math.log10(f_max_hz))
        for m in range(m_start, m_end + 1):
            center = 10.0 ** (m / 1000.0)
            lower = 10.0 ** ((m - 0.5) / 1000.0)
            upper = 10.0 ** ((m + 0.5) / 1000.0)
            bands.append(
                HMDBand(
                    index=idx,
                    center_hz=center,
                    lower_hz=lower,
                    upper_hz=upper,
                    is_millidecade=True,
                )
            )
            idx += 1

    return bands


class HybridMillidecadeSpectrum(BaseModel):
    """NetCDF/Zarr-friendly schema for Hybrid Millidecade Spectra (HMD) products.

    Validates frequency axis alignment against :func:`generate_hmd_bands`,
    timezone-aware UTC timestamps, finite PSD values, and ISO 18405 metadata.
    """

    model_config = ConfigDict(extra="forbid")

    product_id: str = Field(min_length=1)
    recording_id: str = Field(min_length=1)
    start_time_utc: datetime
    end_time_utc: datetime
    averaging_window_s: float = Field(gt=0.0, default=60.0)
    quantity: ISO18405Quantity = ISO18405Quantity.SOUND_PRESSURE_LEVEL
    unit: str = Field(default="dB re 1 uPa^2/Hz", min_length=1)
    f_min_hz: float = Field(ge=1.0, default=1.0)
    f_max_hz: float = Field(gt=1.0, default=24_000.0)
    crossover_hz: float = Field(ge=1.0, default=HMD_DEFAULT_CROSSOVER_HZ)
    frequency_hz: list[float] = Field(min_length=1)
    psd_db: list[list[float]] = Field(min_length=1)

    @model_validator(mode="after")
    def _validate_hmd_grid(self) -> HybridMillidecadeSpectrum:
        if self.start_time_utc.tzinfo is None or self.end_time_utc.tzinfo is None:
            raise ValueError("start_time_utc and end_time_utc must be timezone-aware")
        if self.end_time_utc <= self.start_time_utc:
            raise ValueError("end_time_utc must be strictly after start_time_utc")

        expected = generate_hmd_bands(
            f_min_hz=self.f_min_hz,
            f_max_hz=self.f_max_hz,
            crossover_hz=self.crossover_hz,
        )
        if len(self.frequency_hz) != len(expected):
            raise ValueError(
                f"frequency_hz length ({len(self.frequency_hz)}) does not match "
                f"expected HMD band count ({len(expected)})"
            )
        for band, actual_hz in zip(expected, self.frequency_hz, strict=True):
            if abs(actual_hz - band.center_hz) > 1e-3:
                raise ValueError(
                    f"frequency_hz[{band.index}]={actual_hz} deviates from expected "
                    f"HMD center {band.center_hz:.4f} Hz"
                )

        n_freq = len(self.frequency_hz)
        for t_idx, row in enumerate(self.psd_db):
            if len(row) != n_freq:
                raise ValueError(
                    f"psd_db[{t_idx}] length ({len(row)}) does not match "
                    f"frequency_hz length ({n_freq})"
                )
            if not all(math.isfinite(val) for val in row):
                raise ValueError(f"psd_db[{t_idx}] contains non-finite values")
        return self

    def to_netcdf_attrs(self) -> dict[str, str | float | int]:
        """Export CF-1.8 / NOAA SoundCoop / Zarr-compatible global attributes."""
        return {
            "Conventions": "CF-1.8, ACDD-1.3",
            "standard_name": "sound_pressure_spectral_density_in_water",
            "product_id": self.product_id,
            "recording_id": self.recording_id,
            "time_coverage_start": self.start_time_utc.isoformat(),
            "time_coverage_end": self.end_time_utc.isoformat(),
            "averaging_window_s": self.averaging_window_s,
            "iso18405_quantity": self.quantity.value,
            "units": self.unit,
            "hmd_crossover_hz": self.crossover_hz,
            "frequency_bins": len(self.frequency_hz),
            "time_bins": len(self.psd_db),
        }
