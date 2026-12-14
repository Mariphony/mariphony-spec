"""Dataset schema.

A dataset groups observations under one identifier and one semantic
version. It is the unit that the vault stores and that the policy
repository cites.
"""

from datetime import datetime
from typing import Self

from pydantic import BaseModel, ConfigDict, Field, field_validator, model_validator

from mariphony_spec.schemas.observation import AcousticObservation


class Dataset(BaseModel):
    """A versioned collection of acoustic observations.

    Parameters
    ----------
    dataset_id
        Stable identifier: lowercase letters, digits, dot, hyphen, and underscore.
    version
        Semantic version, for example ``"1.0.0"``.
    title
        Human-readable title.
    created_at
        Creation time, with a timezone offset.
    license
        SPDX identifier of the data licence.
    observations
        Observations in this dataset. Identifiers must be unique.
    """

    model_config = ConfigDict(extra="forbid")

    dataset_id: str = Field(
        pattern=r"^[a-z0-9][a-z0-9._-]{2,63}$",
        description="Lowercase identifier of 3 to 64 characters.",
    )
    version: str = Field(
        pattern=r"^(0|[1-9]\d*)\.(0|[1-9]\d*)\.(0|[1-9]\d*)$",
        description="Semantic version without a prefix.",
    )
    title: str = Field(min_length=1, max_length=200)
    created_at: datetime
    license: str = Field(default="CC-BY-4.0", min_length=1, max_length=64)
    observations: list[AcousticObservation] = Field(default_factory=list)

    @field_validator("created_at")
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
            msg = "created_at must include a timezone offset"
            raise ValueError(msg)
        return value

    @model_validator(mode="after")
    def _check_unique_observations(self) -> Self:
        """Reject duplicate observation identifiers.

        Returns
        -------
        Dataset
            The validated dataset.

        Raises
        ------
        ValueError
            If two observations share an identifier.
        """
        ids = [observation.observation_id for observation in self.observations]
        if len(set(ids)) != len(ids):
            msg = "observation_id values must be unique inside a dataset"
            raise ValueError(msg)
        return self

    @property
    def taxa(self) -> tuple[str, ...]:
        """Return the distinct taxa in sorted order.

        Returns
        -------
        tuple of str
            Sorted scientific names present in the dataset.
        """
        return tuple(sorted({observation.taxon for observation in self.observations}))

    @property
    def frequency_band_hz(self) -> tuple[float, float] | None:
        """Return the frequency span of the dataset.

        Returns
        -------
        tuple of float or None
            ``(min_hz, max_hz)``, or ``None`` when the dataset is empty.
        """
        if not self.observations:
            return None
        return (
            min(observation.min_frequency_hz for observation in self.observations),
            max(observation.max_frequency_hz for observation in self.observations),
        )
