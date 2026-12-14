"""Sensor hardware and calibration schemas."""

from datetime import date
from enum import StrEnum
from typing import Self

from pydantic import BaseModel, ConfigDict, Field, model_validator

from mariphony_spec.units import Hertz


class SensorChannelType(StrEnum):
    """Measurement type represented by a sensor channel."""

    HYDROPHONE_PRESSURE = "hydrophone_pressure"
    VECTOR_PARTICLE_VELOCITY_X = "vector_particle_velocity_x"
    VECTOR_PARTICLE_VELOCITY_Y = "vector_particle_velocity_y"
    VECTOR_PARTICLE_VELOCITY_Z = "vector_particle_velocity_z"
    VECTOR_PARTICLE_ACCELERATION_X = "vector_particle_acceleration_x"
    VECTOR_PARTICLE_ACCELERATION_Y = "vector_particle_acceleration_y"
    VECTOR_PARTICLE_ACCELERATION_Z = "vector_particle_acceleration_z"
    GEOPHONE_SUBSTRATE_X = "geophone_substrate_x"
    GEOPHONE_SUBSTRATE_Y = "geophone_substrate_y"
    GEOPHONE_SUBSTRATE_Z = "geophone_substrate_z"


class CalibrationCurve(BaseModel):
    """Frequency-dependent sensor sensitivity and its calibration provenance.

    Parameters
    ----------
    channel_type
        Channel whose response is described by this curve.
    frequency_hz
        Calibration frequencies in strictly increasing order.
    sensitivity_db
        Sensitivity at each frequency, in the reference unit for the channel.
    calibration_date
        Date on which the calibration was performed.
    method
        Description of the calibration method.
    uncertainty_db
        Non-negative calibration uncertainty in decibels.
    """

    model_config = ConfigDict(extra="forbid")

    channel_type: SensorChannelType
    frequency_hz: list[Hertz] = Field(min_length=2)
    sensitivity_db: list[float] = Field(
        description=(
            "Sensitivity in dB re 1 V/uPa for pressure, dB re 1 V/(m/s) for "
            "particle velocity/vibration, or dB re 1 V/(m/s^2) for acceleration."
        ),
    )
    calibration_date: date
    method: str = Field(min_length=1)
    uncertainty_db: float = Field(ge=0.0)

    @model_validator(mode="after")
    def _check_curve_lengths_and_order(self) -> Self:
        """Require one sensitivity per increasing calibration frequency."""
        if len(self.frequency_hz) != len(self.sensitivity_db):
            msg = "frequency_hz and sensitivity_db must have the same number of values"
            raise ValueError(msg)
        if any(
            self.frequency_hz[index] <= self.frequency_hz[index - 1]
            for index in range(1, len(self.frequency_hz))
        ):
            msg = "frequency_hz values must be strictly increasing"
            raise ValueError(msg)
        return self


class SensorHardwareMetadata(BaseModel):
    """Acquisition hardware characteristics for a sensor.

    Parameters
    ----------
    sensor_id
        Stable identifier for the physical sensor.
    model
        Manufacturer model or hardware designation.
    adc_bit_depth
        Analog-to-digital converter resolution in bits.
    sample_rate_hz
        Sampling rate in hertz.
    gain_db
        Acquisition gain in decibels.
    duty_cycle
        Fraction of time the sensor is active, from zero to one.
    self_noise_floor_db
        Sensor self-noise floor in decibels; the reference is sensor-specific.
    supports_synchronized_channels
        Whether the hardware supports multiple synchronized channels.
    """

    model_config = ConfigDict(extra="forbid")

    sensor_id: str = Field(min_length=1, max_length=128)
    model: str = Field(min_length=1, max_length=128)
    adc_bit_depth: int = Field(ge=1, le=64)
    sample_rate_hz: float = Field(gt=0.0)
    gain_db: float
    duty_cycle: float = Field(ge=0.0, le=1.0)
    self_noise_floor_db: float = Field(
        description="Sensor self-noise floor in decibels, with sensor-specific reference."
    )
    supports_synchronized_channels: bool = False
