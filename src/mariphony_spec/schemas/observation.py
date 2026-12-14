"""Acoustic observation schema.

An observation is one detected acoustic event with its position, time,
frequency band, duration, and received level in SI units.
"""

from datetime import datetime
from enum import StrEnum
from typing import Self

from pydantic import BaseModel, ConfigDict, Field, field_validator, model_validator

from mariphony_spec.ontology.taxa import DEFAULT_ONTOLOGY
from mariphony_spec.units import Decibels, Hertz, Meters, Seconds


class ObservationType(StrEnum):
    """Kind of acoustic event.

    Attributes
    ----------
    CALL
        A single animal call or click.
    CHORUS
        Many overlapping calls from a group.
    ANTHROPOGENIC
        A human-made source.
    AMBIENT
        Background noise with no single identified source.
    """

    CALL = "call"
    CHORUS = "chorus"
    ANTHROPOGENIC = "anthropogenic"
    AMBIENT = "ambient"


class GeoPoint(BaseModel):
    """Geographic position with water depth.

    Parameters
    ----------
    latitude_deg
        Latitude in decimal degrees, positive north.
    longitude_deg
        Longitude in decimal degrees, positive east.
    depth_m
        Water depth in metres, measured downward from the surface.
    """

    model_config = ConfigDict(frozen=True, extra="forbid")

    latitude_deg: float = Field(ge=-90.0, le=90.0, description="Latitude in decimal degrees.")
    longitude_deg: float = Field(ge=-180.0, le=180.0, description="Longitude in decimal degrees.")
    depth_m: Meters = Field(description="Water depth in metres.")


class AcousticObservation(BaseModel):
    """One validated acoustic observation.

    Parameters
    ----------
    observation_id
        Stable identifier: lowercase letters, digits, hyphen, and underscore.
    recorded_at
        Start time of the event, with a timezone offset.
    location
        Position of the sensor.
    observation_type
        Kind of acoustic event.
    taxon
        Scientific name that must be registered in the acoustic ontology.
    min_frequency_hz, max_frequency_hz
        Band of the event in hertz.
    duration_s
        Duration of the event in seconds.
    sound_pressure_level_db
        Received level in decibels referenced to one micropascal.
    validated
        Whether a human or model review has accepted the record.
    """

    model_config = ConfigDict(extra="forbid", validate_assignment=True)

    observation_id: str = Field(
        pattern=r"^[a-z0-9][a-z0-9_-]{2,63}$",
        description="Lowercase identifier of 3 to 64 characters.",
    )
    recorded_at: datetime
    location: GeoPoint
    observation_type: ObservationType
    taxon: str = Field(min_length=3, max_length=120)
    min_frequency_hz: Hertz
    max_frequency_hz: Hertz
    duration_s: Seconds
    sound_pressure_level_db: Decibels
    validated: bool = False

    @field_validator("recorded_at")
    @classmethod
    def _require_timezone(cls, value: datetime) -> datetime:
        """Reject timestamps without a timezone offset.

        Parameters
        ----------
        value
            Timestamp to check.

        Returns
        -------
        datetime
            The unchanged timestamp.

        Raises
        ------
        ValueError
            If the timestamp has no offset.
        """
        if value.tzinfo is None or value.utcoffset() is None:
            msg = "recorded_at must include a timezone offset"
            raise ValueError(msg)
        return value

    @model_validator(mode="after")
    def _check_band(self) -> Self:
        """Reject an inverted frequency band.

        Returns
        -------
        AcousticObservation
            The validated observation.

        Raises
        ------
        ValueError
            If ``max_frequency_hz`` is not greater than ``min_frequency_hz``.
        """
        if self.max_frequency_hz <= self.min_frequency_hz:
            msg = "max_frequency_hz must be greater than min_frequency_hz"
            raise ValueError(msg)
        return self

    @model_validator(mode="after")
    def _check_taxon(self) -> Self:
        """Reject a taxon that the ontology does not contain.

        Returns
        -------
        AcousticObservation
            The validated observation.

        Raises
        ------
        ValueError
            If the taxon name is not registered.
        """
        if not DEFAULT_ONTOLOGY.contains(self.taxon):
            msg = f"taxon '{self.taxon}' is not registered in the acoustic ontology"
            raise ValueError(msg)
        return self

    @property
    def bandwidth_hz(self) -> float:
        """Return the width of the frequency band in hertz.

        Returns
        -------
        float
            Bandwidth in hertz.
        """
        return self.max_frequency_hz - self.min_frequency_hz

    @property
    def is_infrasound(self) -> bool:
        """Say whether the whole band sits below 20 Hz.

        Returns
        -------
        bool
            ``True`` when the band is entirely infrasonic.
        """
        return self.max_frequency_hz < 20.0
