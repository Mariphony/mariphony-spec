"""Tests for sensor, deployment, recording, and export schemas."""

import json
from datetime import UTC, datetime
from pathlib import Path

import pytest
from jsonschema import Draft202012Validator
from pydantic import ValidationError

from mariphony_spec.schemas import (
    AcousticAnnotation,
    AnnotatorType,
    CalibrationCurve,
    DeploymentMetadata,
    LabTankMetadata,
    MultiModalSync,
    PlatformType,
    PrivacySanitizationStatus,
    RecordingAsset,
    SeabedSubstrateType,
    SensorChannelType,
    SensorHardwareMetadata,
    TankWallMaterial,
    export_json_schemas,
)
from mariphony_spec.schemas.export import CORE_MODELS


def _hardware(supports_multiple_channels: bool = True) -> SensorHardwareMetadata:
    """Return valid recording hardware metadata."""
    return SensorHardwareMetadata(
        sensor_id="sensor-001",
        model="Ocean Recorder 1",
        adc_bit_depth=24,
        sample_rate_hz=96_000.0,
        gain_db=12.0,
        duty_cycle=1.0,
        self_noise_floor_db=-120.0,
        supports_synchronized_channels=supports_multiple_channels,
    )


def _deployment(
    platform_type: PlatformType = PlatformType.FIXED_MOORING,
    lab_tank: LabTankMetadata | None = None,
) -> DeploymentMetadata:
    """Return valid deployment metadata."""
    return DeploymentMetadata(
        latitude_deg=44.5,
        longitude_deg=-63.2,
        sensor_depth_m=100.0,
        seafloor_depth_m=120.0,
        seabed_substrate_type=SeabedSubstrateType.SAND,
        platform_type=platform_type,
        deployment_start=datetime(2026, 5, 1, tzinfo=UTC),
        deployment_end=datetime(2026, 5, 2, tzinfo=UTC),
        lab_tank=lab_tank,
    )


def _lab_tank() -> LabTankMetadata:
    """Return valid laboratory tank metadata."""
    return LabTankMetadata(
        length_m=10.0,
        width_m=5.0,
        height_m=4.0,
        water_depth_m=3.0,
        wall_material=TankWallMaterial.ACRYLIC,
        acoustic_treatment="Absorbing panels on two walls",
        acoustic_artifacts_flagged=True,
    )


def _recording(
    channels: list[SensorChannelType] | None = None,
    *,
    supports_multiple_channels: bool = True,
    platform_type: PlatformType = PlatformType.FIXED_MOORING,
    lab_tank: LabTankMetadata | None = None,
) -> RecordingAsset:
    """Return a valid recording asset."""
    return RecordingAsset(
        deployment=_deployment(platform_type, lab_tank),
        hardware=_hardware(supports_multiple_channels),
        file_uri="s3://mariphony/recordings/sample.wav",
        checksum_sha256="a" * 64,
        duration_s=60.0,
        bit_depth=24,
        channels=channels if channels is not None else [SensorChannelType.HYDROPHONE_PRESSURE],
        privacy_status=PrivacySanitizationStatus.PUBLIC_OPEN,
        stac_bbox=(-63.3, 44.4, -63.1, 44.6),
    )


@pytest.mark.parametrize(
    "channels",
    [
        [SensorChannelType.HYDROPHONE_PRESSURE],
        [
            SensorChannelType.VECTOR_PARTICLE_VELOCITY_X,
            SensorChannelType.VECTOR_PARTICLE_VELOCITY_Y,
            SensorChannelType.VECTOR_PARTICLE_VELOCITY_Z,
        ],
        [
            SensorChannelType.GEOPHONE_SUBSTRATE_X,
            SensorChannelType.GEOPHONE_SUBSTRATE_Y,
            SensorChannelType.GEOPHONE_SUBSTRATE_Z,
        ],
    ],
)
def test_recording_accepts_pressure_vector_and_geophone_channels(
    channels: list[SensorChannelType],
) -> None:
    asset = _recording(channels)

    assert asset.channels == channels
    assert asset.deployment.longitude_deg == -63.2


def test_calibration_curve_validates_frequency_response() -> None:
    curve = CalibrationCurve(
        channel_type=SensorChannelType.HYDROPHONE_PRESSURE,
        frequency_hz=[10.0, 100.0],
        sensitivity_db=[-180.0, -175.0],
        calibration_date="2026-01-15",
        method="comparison calibration",
        uncertainty_db=0.5,
    )

    assert curve.calibration_date.isoformat() == "2026-01-15"


@pytest.mark.parametrize(
    ("frequencies", "sensitivities", "message"),
    [
        ([10.0, 100.0], [-180.0], "same number of values"),
        ([10.0, 10.0], [-180.0, -175.0], "strictly increasing"),
        ([10.0, -1.0], [-180.0, -175.0], "greater than or equal to 0"),
    ],
)
def test_calibration_curve_rejects_invalid_values(
    frequencies: list[float],
    sensitivities: list[float],
    message: str,
) -> None:
    with pytest.raises(ValidationError, match=message):
        CalibrationCurve(
            channel_type=SensorChannelType.VECTOR_PARTICLE_ACCELERATION_X,
            frequency_hz=frequencies,
            sensitivity_db=sensitivities,
            calibration_date="2026-01-15",
            method="comparison calibration",
            uncertainty_db=0.5,
        )


def test_lab_tank_platform_requires_metadata() -> None:
    with pytest.raises(ValidationError, match="lab_tank metadata is required"):
        _deployment(platform_type=PlatformType.LAB_TANK)


def test_lab_tank_metadata_is_rejected_for_field_platform() -> None:
    with pytest.raises(ValidationError, match="only valid when platform_type is lab_tank"):
        _deployment(platform_type=PlatformType.LANDER, lab_tank=_lab_tank())


def test_lab_tank_water_depth_cannot_exceed_tank_height() -> None:
    tank = _lab_tank().model_dump()
    tank["water_depth_m"] = 4.1

    with pytest.raises(ValidationError, match="water_depth_m must not exceed height_m"):
        LabTankMetadata.model_validate(tank)


def test_lab_tank_platform_accepts_complete_metadata() -> None:
    deployment = _deployment(platform_type=PlatformType.LAB_TANK, lab_tank=_lab_tank())

    assert deployment.lab_tank is not None
    assert deployment.lab_tank.acoustic_artifacts_flagged is True


@pytest.mark.parametrize(
    ("latitude", "longitude"),
    [(90.1, 0.0), (-90.1, 0.0), (0.0, 180.1), (0.0, -180.1)],
)
def test_deployment_rejects_invalid_wgs84_coordinates(latitude: float, longitude: float) -> None:
    deployment = _deployment().model_dump()
    deployment["latitude_deg"] = latitude
    deployment["longitude_deg"] = longitude

    with pytest.raises(ValidationError):
        DeploymentMetadata.model_validate(deployment)


def test_deployment_rejects_non_utc_timestamp() -> None:
    deployment = _deployment().model_dump()
    deployment["deployment_start"] = datetime.fromisoformat("2026-05-01T00:00:00+01:00")

    with pytest.raises(ValidationError, match="deployment_start must be a UTC timestamp"):
        DeploymentMetadata.model_validate(deployment)


def test_deployment_rejects_inverted_time_range() -> None:
    deployment = _deployment().model_dump()
    deployment["deployment_end"] = datetime(2026, 4, 30, tzinfo=UTC)

    with pytest.raises(ValidationError, match="deployment_end must be later"):
        DeploymentMetadata.model_validate(deployment)


def test_deployment_rejects_sensor_below_seafloor() -> None:
    deployment = _deployment().model_dump()
    deployment["sensor_depth_m"] = 121.0

    with pytest.raises(ValidationError, match="must not exceed seafloor_depth_m"):
        DeploymentMetadata.model_validate(deployment)


def test_multimodal_sync_accepts_co_located_streams() -> None:
    sync = MultiModalSync(
        edna_sample_ids=["edna-001"],
        underwater_camera_video_uri="https://example.org/camera.mp4",
        ctd_ph_do_sensor_uri="s3://mariphony/ctd.csv",
        ais_feed_uri="https://example.org/ais",
        clock_drift_tolerance_ms=5.0,
    )

    assert sync.edna_sample_ids == ["edna-001"]


def test_multimodal_sync_rejects_negative_clock_drift() -> None:
    with pytest.raises(ValidationError, match="greater than or equal to 0"):
        MultiModalSync(clock_drift_tolerance_ms=-0.1)


def test_recording_requires_channel_sync_support() -> None:
    with pytest.raises(ValidationError, match="multiple channels require synchronized-channel"):
        _recording(
            [
                SensorChannelType.VECTOR_PARTICLE_VELOCITY_X,
                SensorChannelType.VECTOR_PARTICLE_VELOCITY_Y,
            ],
            supports_multiple_channels=False,
        )


def test_recording_rejects_duplicate_channels() -> None:
    with pytest.raises(ValidationError, match="channels must not contain duplicates"):
        _recording(
            [
                SensorChannelType.HYDROPHONE_PRESSURE,
                SensorChannelType.HYDROPHONE_PRESSURE,
            ]
        )


@pytest.mark.parametrize(
    ("bbox", "message"),
    [
        ((-181.0, 44.0, -63.0, 45.0), "longitude coordinates"),
        ((-64.0, -91.0, -63.0, 45.0), "latitude coordinates"),
        ((-64.0, 45.0, -63.0, 44.0), "south coordinate"),
        ((-64.0, 44.0, -63.0, 45.0, 1.0), "four or six"),
        ((-64.0, 44.0, 5.0, -63.0, 45.0, 4.0), "minimum elevation"),
        ((-63.1, 44.0, -63.0, 45.0), "contain the deployment"),
    ],
)
def test_recording_rejects_invalid_stac_bbox(
    bbox: tuple[float, ...], message: str
) -> None:
    asset = _recording().model_dump()
    asset["stac_bbox"] = bbox

    with pytest.raises(ValidationError, match=message):
        RecordingAsset.model_validate(asset)


def test_recording_accepts_stac_three_dimensional_bbox() -> None:
    asset_data = _recording().model_dump()
    asset_data["stac_bbox"] = (-63.3, 44.4, -200.0, -63.1, 44.6, 0.0)

    asset = RecordingAsset.model_validate(asset_data)

    assert len(asset.stac_bbox) == 6


def test_recording_rejects_invalid_checksum() -> None:
    asset = _recording().model_dump()
    asset["checksum_sha256"] = "not-a-sha256"

    with pytest.raises(ValidationError, match="String should match pattern"):
        RecordingAsset.model_validate(asset)


def test_annotation_validates_interval_frequency_and_evidence() -> None:
    annotation = AcousticAnnotation(
        start_time_s=2.0,
        end_time_s=4.0,
        min_frequency_hz=100.0,
        max_frequency_hz=500.0,
        taxon_id="BIO.MYSTERY.COASTAL.FISH_LIKE",
        sound_type="unidentified",
        behavioral_context="unknown",
        confidence_score=0.6,
        annotator_type=AnnotatorType.MULTI_MODAL_VERIFIED,
        evidence_links=["https://example.org/video.mp4", "s3://mariphony/edna.json"],
    )

    assert len(annotation.evidence_links) == 2


@pytest.mark.parametrize(
    ("field", "code"),
    [
        ("taxon_id", "BIO.UNKNOWN.NOT_REGISTERED"),
        ("sound_code", "NOT_A_VALID_CODE"),
    ],
)
def test_annotation_rejects_unregistered_ontology_codes(field: str, code: str) -> None:
    values: dict[str, object] = {
        "start_time_s": 1.0,
        "end_time_s": 2.0,
        "min_frequency_hz": 100.0,
        "max_frequency_hz": 200.0,
        "sound_type": "call",
        "behavioral_context": "foraging",
        "confidence_score": 0.8,
        "annotator_type": AnnotatorType.HUMAN_EXPERT,
        "taxon_id": "BIO.MYSTERY.COASTAL.FISH_LIKE",
    }
    values[field] = code

    with pytest.raises(ValidationError, match="not registered in the ontology"):
        AcousticAnnotation.model_validate(values)


@pytest.mark.parametrize(
    ("taxon_id", "sound_code", "message"),
    [
        (None, None, "either taxon_id or sound_code must be provided"),
        (
            "BIO.FISH.CHORUS",
            "BIO.MYSTERY.COASTAL.FISH_LIKE",
            "must identify the same ontology code",
        ),
    ],
)
def test_annotation_requires_matching_ontology_codes(
    taxon_id: str | None,
    sound_code: str | None,
    message: str,
) -> None:
    with pytest.raises(ValidationError, match=message):
        AcousticAnnotation(
            start_time_s=1.0,
            end_time_s=2.0,
            min_frequency_hz=100.0,
            max_frequency_hz=200.0,
            taxon_id=taxon_id,
            sound_code=sound_code,
            sound_type="call",
            behavioral_context="foraging",
            confidence_score=0.8,
            annotator_type=AnnotatorType.HUMAN_EXPERT,
        )


@pytest.mark.parametrize(
    ("overrides", "message"),
    [
        ({"end_time_s": 1.0}, "end_time_s must be greater"),
        ({"max_frequency_hz": 100.0}, "max_frequency_hz must be greater"),
        ({"confidence_score": 1.1}, "less than or equal to 1"),
        ({"min_frequency_hz": -1.0}, "greater than or equal to 0"),
    ],
)
def test_annotation_rejects_invalid_interval_frequency_and_confidence(
    overrides: dict[str, float], message: str
) -> None:
    values: dict[str, object] = {
        "start_time_s": 1.0,
        "end_time_s": 2.0,
        "min_frequency_hz": 100.0,
        "max_frequency_hz": 200.0,
        "taxon_id": "taxon-1",
        "sound_type": "call",
        "behavioral_context": "foraging",
        "confidence_score": 0.8,
        "annotator_type": AnnotatorType.HUMAN_EXPERT,
    }
    values.update(overrides)

    with pytest.raises(ValidationError, match=message):
        AcousticAnnotation.model_validate(values)


def test_exported_json_schemas_round_trip_and_validate(tmp_path: Path) -> None:
    output_dir = tmp_path / "schemas" / "json" / "v0.1"
    paths = export_json_schemas(output_dir)
    recording = _recording()
    recording_schema_path = output_dir / "recording_asset.json"
    recording_schema = json.loads(recording_schema_path.read_text(encoding="utf-8"))

    assert len(paths) == len(CORE_MODELS)
    assert all(path.is_file() for path in paths)
    for path in paths:
        Draft202012Validator.check_schema(json.loads(path.read_text(encoding="utf-8")))
    Draft202012Validator(recording_schema).validate(recording.model_dump(mode="json"))
    assert RecordingAsset.model_validate_json(recording.model_dump_json()) == recording
