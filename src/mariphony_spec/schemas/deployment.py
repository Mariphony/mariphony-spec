"""Deployment location, platform, tank, and co-located stream schemas."""

from datetime import datetime, timedelta
from enum import StrEnum
from typing import Self

from pydantic import AnyUrl, BaseModel, ConfigDict, Field, model_validator

from mariphony_spec.units import Meters


class SeabedSubstrateType(StrEnum):
    """Substrate covering the seabed at the deployment site."""

    ROCK = "rock"
    SAND = "sand"
    MUD = "mud"
    CORAL_REEF = "coral_reef"
    ICE_SHELF = "ice_shelf"


class PlatformType(StrEnum):
    """Platform carrying the sensor."""

    FIXED_MOORING = "fixed_mooring"
    LANDER = "lander"
    AUV = "auv"
    GLIDER = "glider"
    DRIFTING_BUOY = "drifting_buoy"
    LAB_TANK = "lab_tank"


class TankWallMaterial(StrEnum):
    """Material used to construct the laboratory tank walls."""

    GLASS = "glass"
    ACRYLIC = "acrylic"
    CONCRETE = "concrete"
    FIBERGLASS = "fiberglass"


class LabTankMetadata(BaseModel):
    """Physical and acoustic metadata for a laboratory tank.

    Parameters
    ----------
    length_m, width_m, height_m
        Internal tank dimensions in metres.
    water_depth_m
        Water depth in the tank in metres.
    wall_material
        Construction material of the tank walls.
    acoustic_treatment
        Description of acoustic treatment, including absent treatment.
    acoustic_artifacts_flagged
        Whether tank-related acoustic artifacts have been explicitly flagged.
    """

    model_config = ConfigDict(extra="forbid")

    length_m: float = Field(gt=0.0)
    width_m: float = Field(gt=0.0)
    height_m: float = Field(gt=0.0)
    water_depth_m: float = Field(gt=0.0)
    wall_material: TankWallMaterial
    acoustic_treatment: str = Field(min_length=1)
    acoustic_artifacts_flagged: bool = Field(
        description="Whether tank acoustic artifacts have been identified and flagged."
    )

    @model_validator(mode="after")
    def _check_water_depth(self) -> Self:
        """Reject water depth that exceeds tank height."""
        if self.water_depth_m > self.height_m:
            msg = "water_depth_m must not exceed height_m"
            raise ValueError(msg)
        return self


class MultiModalSync(BaseModel):
    """Links to streams synchronized with a deployment.

    Parameters
    ----------
    edna_sample_ids
        Identifiers of co-located environmental DNA samples.
    underwater_camera_video_uri
        URI of co-located underwater camera footage.
    ctd_ph_do_sensor_uri
        URI of co-located CTD, pH, or dissolved-oxygen sensor data.
    ais_feed_uri
        URI of a co-located AIS feed.
    clock_drift_tolerance_ms
        Maximum acceptable clock drift between streams in milliseconds.
    """

    model_config = ConfigDict(extra="forbid")

    edna_sample_ids: list[str] = Field(default_factory=list)
    underwater_camera_video_uri: AnyUrl | None = None
    ctd_ph_do_sensor_uri: AnyUrl | None = None
    ais_feed_uri: AnyUrl | None = None
    clock_drift_tolerance_ms: float = Field(ge=0.0)


class DeploymentMetadata(BaseModel):
    """Location, timing, and platform information for a sensor deployment.

    Parameters
    ----------
    latitude_deg, longitude_deg
        WGS84 position in decimal degrees.
    sensor_depth_m
        Sensor depth below the water surface in metres.
    seafloor_depth_m
        Seafloor depth below the water surface in metres.
    seabed_substrate_type
        Substrate at the deployment site.
    platform_type
        Type of platform carrying the sensor.
    deployment_start, deployment_end
        UTC deployment timestamps.
    lab_tank
        Required tank metadata for a laboratory-tank platform.
    multi_modal_sync
        Optional links and clock tolerance for synchronized streams.
    """

    model_config = ConfigDict(extra="forbid")

    latitude_deg: float = Field(ge=-90.0, le=90.0)
    longitude_deg: float = Field(ge=-180.0, le=180.0)
    sensor_depth_m: Meters
    seafloor_depth_m: Meters
    seabed_substrate_type: SeabedSubstrateType
    platform_type: PlatformType
    deployment_start: datetime
    deployment_end: datetime
    lab_tank: LabTankMetadata | None = None
    multi_modal_sync: MultiModalSync | None = None

    @model_validator(mode="after")
    def _check_deployment(self) -> Self:
        """Enforce UTC timestamps, valid duration, sensor depth, and tank rules."""
        for field_name, value in (
            ("deployment_start", self.deployment_start),
            ("deployment_end", self.deployment_end),
        ):
            if value.tzinfo is None or value.utcoffset() != timedelta(0):
                msg = f"{field_name} must be a UTC timestamp"
                raise ValueError(msg)
        if self.deployment_end <= self.deployment_start:
            msg = "deployment_end must be later than deployment_start"
            raise ValueError(msg)
        if self.sensor_depth_m > self.seafloor_depth_m:
            msg = "sensor_depth_m must not exceed seafloor_depth_m"
            raise ValueError(msg)
        if self.platform_type is PlatformType.LAB_TANK and self.lab_tank is None:
            msg = "lab_tank metadata is required when platform_type is lab_tank"
            raise ValueError(msg)
        if self.platform_type is not PlatformType.LAB_TANK and self.lab_tank is not None:
            msg = "lab_tank metadata is only valid when platform_type is lab_tank"
            raise ValueError(msg)
        return self
