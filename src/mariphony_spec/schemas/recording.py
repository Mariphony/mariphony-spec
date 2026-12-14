"""Recording asset and acoustic annotation schemas."""

from enum import StrEnum
from typing import Self

from pydantic import AnyUrl, BaseModel, ConfigDict, Field, model_validator

from mariphony_spec.ontology.loader import is_valid_code
from mariphony_spec.schemas.deployment import DeploymentMetadata
from mariphony_spec.schemas.sensors import SensorChannelType, SensorHardwareMetadata
from mariphony_spec.units import Hertz, Seconds


class PrivacySanitizationStatus(StrEnum):
    """Privacy and sanitization state of a recording."""

    RAW = "raw"
    DEFENSE_SANITIZED = "defense_sanitized"
    PUBLIC_OPEN = "public_open"


class AnnotatorType(StrEnum):
    """Source of an acoustic annotation."""

    HUMAN_EXPERT = "human_expert"
    CITIZEN_SCIENTIST = "citizen_scientist"
    AI_MODEL = "ai_model"
    MULTI_MODAL_VERIFIED = "multi_modal_verified"


class RecordingAsset(BaseModel):
    """An audio recording and its deployment, hardware, and STAC metadata.

    Parameters
    ----------
    deployment
        Deployment associated with the recording. Its timestamps provide the
        temporal extent used by STAC.
    hardware
        Sensor and acquisition hardware metadata.
    file_uri
        URI locating the recording file.
    checksum_sha256
        Lowercase or uppercase hexadecimal SHA-256 digest.
    duration_s
        Recording duration in seconds.
    bit_depth
        Bit depth of the stored recording.
    channels
        Sensor channel types present in the recording.
    privacy_status
        Privacy and sanitization state.
    stac_bbox
        STAC WGS84 bbox as west, south, east, north; deployment timestamps
        supply the temporal extent.
    """

    model_config = ConfigDict(extra="forbid")

    deployment: DeploymentMetadata
    hardware: SensorHardwareMetadata
    file_uri: AnyUrl
    checksum_sha256: str = Field(pattern=r"^[a-fA-F0-9]{64}$")
    duration_s: Seconds
    bit_depth: int = Field(ge=1, le=64)
    channels: list[SensorChannelType] = Field(min_length=1)
    privacy_status: PrivacySanitizationStatus
    stac_bbox: tuple[float, ...] = Field(min_length=4, max_length=6)

    @model_validator(mode="after")
    def _check_channels_and_extent(self) -> Self:
        """Validate synchronized channels and the STAC spatial extent."""
        if len(set(self.channels)) != len(self.channels):
            msg = "channels must not contain duplicates"
            raise ValueError(msg)
        if len(self.channels) > 1 and not self.hardware.supports_synchronized_channels:
            msg = "multiple channels require synchronized-channel hardware support"
            raise ValueError(msg)

        bbox = self.stac_bbox
        if len(bbox) not in {4, 6}:
            msg = "stac_bbox must contain four or six STAC spatial coordinates"
            raise ValueError(msg)
        west, south = bbox[0], bbox[1]
        east, north = (bbox[2], bbox[3]) if len(bbox) == 4 else (bbox[3], bbox[4])
        if not -180.0 <= west <= 180.0 or not -180.0 <= east <= 180.0:
            msg = "stac_bbox longitude coordinates must be between -180 and 180"
            raise ValueError(msg)
        if not -90.0 <= south <= 90.0 or not -90.0 <= north <= 90.0:
            msg = "stac_bbox latitude coordinates must be between -90 and 90"
            raise ValueError(msg)
        if south > north:
            msg = "stac_bbox south coordinate must not exceed north"
            raise ValueError(msg)
        if len(bbox) == 6 and bbox[2] > bbox[5]:
            msg = "stac_bbox minimum elevation must not exceed maximum elevation"
            raise ValueError(msg)

        longitude = self.deployment.longitude_deg
        longitude_is_bounded = (
            west <= longitude <= east
            if west <= east
            else longitude >= west or longitude <= east
        )
        latitude = self.deployment.latitude_deg
        if not longitude_is_bounded or not south <= latitude <= north:
            msg = "stac_bbox must contain the deployment coordinates"
            raise ValueError(msg)
        return self


class AcousticAnnotation(BaseModel):
    """A time-bounded acoustic event annotation.

    Parameters
    ----------
    start_time_s, end_time_s
        Annotation interval relative to the recording start in seconds.
    min_frequency_hz, max_frequency_hz
        Annotated frequency range in hertz.
    taxon_id
        Registered acoustic ontology code for a taxon or sound source.
    sound_code
        Optional alias for an acoustic ontology code.
    sound_type
        Kind of sound being annotated.
    behavioral_context
        Behavioral interpretation, when known.
    confidence_score
        Confidence from zero to one.
    annotator_type
        Human, citizen-scientist, model, or multimodal annotation source.
    evidence_links
        URIs to visual, eDNA, or other supporting evidence.
    """

    model_config = ConfigDict(extra="forbid")

    start_time_s: float = Field(ge=0.0)
    end_time_s: float = Field(gt=0.0)
    min_frequency_hz: Hertz
    max_frequency_hz: Hertz
    taxon_id: str | None = Field(default=None, min_length=1, max_length=128)
    sound_code: str | None = Field(default=None, min_length=1, max_length=128)
    sound_type: str = Field(min_length=1, max_length=128)
    behavioral_context: str = Field(min_length=1, max_length=256)
    confidence_score: float = Field(ge=0.0, le=1.0)
    annotator_type: AnnotatorType
    evidence_links: list[AnyUrl] = Field(default_factory=list)

    @model_validator(mode="after")
    def _check_time_and_frequency_ranges(self) -> Self:
        """Check annotation ranges and require registered ontology codes."""
        if self.end_time_s <= self.start_time_s:
            msg = "end_time_s must be greater than start_time_s"
            raise ValueError(msg)
        if self.max_frequency_hz <= self.min_frequency_hz:
            msg = "max_frequency_hz must be greater than min_frequency_hz"
            raise ValueError(msg)
        codes = [code for code in (self.taxon_id, self.sound_code) if code is not None]
        if not codes:
            msg = "either taxon_id or sound_code must be provided"
            raise ValueError(msg)
        for code in codes:
            if not is_valid_code(code):
                msg = f"acoustic code '{code}' is not registered in the ontology"
                raise ValueError(msg)
        if len(codes) == 2 and codes[0] != codes[1]:
            msg = "taxon_id and sound_code must identify the same ontology code"
            raise ValueError(msg)
        return self
