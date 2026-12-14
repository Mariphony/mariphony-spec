"""Taxon records and the default acoustic ontology.

Each taxon is a frozen record with the frequency band of its dominant
acoustic signature. The default ontology holds one reference species per
guild and is immutable, so callers can rely on it without copying it.

Examples
--------
>>> taxon = DEFAULT_ONTOLOGY.get("Balaenoptera musculus")
>>> taxon.common_name
'blue whale'
>>> DEFAULT_ONTOLOGY.frequency_band_hz()
(10.0, 300000.0)
"""

from enum import StrEnum
from typing import Self

from pydantic import BaseModel, ConfigDict, Field, model_validator

from mariphony_spec.units import Hertz


class AcousticGuild(StrEnum):
    """Broad acoustic group used to partition taxa.

    Attributes
    ----------
    MARINE_MAMMAL
        Cetaceans and pinnipeds.
    FISH
        Bony and cartilaginous fishes with a documented acoustic signature.
    INVERTEBRATE
        Crustaceans, molluscs, and other soniferous invertebrates.
    ANTHROPOGENIC
        Human-made sources such as ships and seismic airguns.
    GEOGRAPHIC
        Non-biological references such as ice cracking and rain.
    """

    MARINE_MAMMAL = "marine_mammal"
    FISH = "fish"
    INVERTEBRATE = "invertebrate"
    ANTHROPOGENIC = "anthropogenic"
    GEOGRAPHIC = "geographic"


class Taxon(BaseModel):
    """One acoustic taxon.

    Parameters
    ----------
    scientific_name
        Binomial name, for example ``"Balaenoptera musculus"``.
    guild
        Acoustic guild the taxon belongs to.
    min_frequency_hz, max_frequency_hz
        Lower and upper bound of the dominant band, in hertz.
    common_name
        Optional English common name.
    source_type
        Optional physical source, for example ``"vocalisation"``.
    """

    model_config = ConfigDict(frozen=True, extra="forbid")

    scientific_name: str = Field(min_length=3, max_length=120)
    guild: AcousticGuild
    min_frequency_hz: Hertz
    max_frequency_hz: Hertz
    common_name: str | None = Field(default=None, min_length=1, max_length=120)
    source_type: str | None = Field(default=None, min_length=1, max_length=120)

    @model_validator(mode="after")
    def _check_band(self) -> Self:
        """Reject an inverted or empty frequency band.

        Returns
        -------
        Taxon
            The validated record.

        Raises
        ------
        ValueError
            If ``max_frequency_hz`` is not greater than ``min_frequency_hz``.
        """
        if self.max_frequency_hz <= self.min_frequency_hz:
            msg = "max_frequency_hz must be greater than min_frequency_hz"
            raise ValueError(msg)
        return self

    @property
    def bandwidth_hz(self) -> float:
        """Return the width of the dominant band in hertz.

        Returns
        -------
        float
            Bandwidth in hertz.
        """
        return self.max_frequency_hz - self.min_frequency_hz


class AcousticOntology(BaseModel):
    """Immutable set of taxon records with lookup helpers.

    Parameters
    ----------
    taxa
        Unique taxon records. Names must not repeat.
    """

    model_config = ConfigDict(frozen=True, extra="forbid")

    taxa: tuple[Taxon, ...] = Field(min_length=1)

    @model_validator(mode="after")
    def _check_unique_names(self) -> Self:
        """Reject duplicate scientific names.

        Returns
        -------
        AcousticOntology
            The validated ontology.

        Raises
        ------
        ValueError
            If two records share a scientific name.
        """
        names = [taxon.scientific_name for taxon in self.taxa]
        if len(set(names)) != len(names):
            msg = "duplicate scientific_name in ontology"
            raise ValueError(msg)
        return self

    def names(self) -> tuple[str, ...]:
        """Return every scientific name in sorted order.

        Returns
        -------
        tuple of str
            Sorted scientific names.
        """
        return tuple(sorted(taxon.scientific_name for taxon in self.taxa))

    def contains(self, scientific_name: str) -> bool:
        """Say whether a scientific name is registered.

        Parameters
        ----------
        scientific_name
            Name to look up.

        Returns
        -------
        bool
            ``True`` when the name is registered.
        """
        return any(taxon.scientific_name == scientific_name for taxon in self.taxa)

    def get(self, scientific_name: str) -> Taxon:
        """Return a registered taxon.

        Parameters
        ----------
        scientific_name
            Name to look up.

        Returns
        -------
        Taxon
            The matching record.

        Raises
        ------
        KeyError
            If the name is not registered.
        """
        for taxon in self.taxa:
            if taxon.scientific_name == scientific_name:
                return taxon
        msg = f"taxon '{scientific_name}' is not registered in the ontology"
        raise KeyError(msg)

    def by_guild(self, guild: AcousticGuild) -> tuple[Taxon, ...]:
        """Return the taxa of one guild, sorted by name.

        Parameters
        ----------
        guild
            Guild to select.

        Returns
        -------
        tuple of Taxon
            Matching taxa, sorted by scientific name.
        """
        return tuple(sorted((taxon for taxon in self.taxa if taxon.guild is guild), key=_by_name))

    def frequency_band_hz(self) -> tuple[float, float]:
        """Return the smallest and largest frequency in the ontology.

        Returns
        -------
        tuple of float
            ``(min_hz, max_hz)`` over every taxon.
        """
        return (
            min(taxon.min_frequency_hz for taxon in self.taxa),
            max(taxon.max_frequency_hz for taxon in self.taxa),
        )

    def overlapping(self, min_hz: float, max_hz: float) -> tuple[Taxon, ...]:
        """Return taxa whose band intersects the given range.

        Parameters
        ----------
        min_hz, max_hz
            Range to test, in hertz. Both bounds are inclusive.

        Returns
        -------
        tuple of Taxon
            Intersecting taxa, sorted by scientific name.

        Raises
        ------
        ValueError
            If ``max_hz`` is not greater than ``min_hz``.
        """
        if max_hz <= min_hz:
            msg = "max_hz must be greater than min_hz"
            raise ValueError(msg)
        return tuple(
            sorted(
                (
                    taxon
                    for taxon in self.taxa
                    if taxon.min_frequency_hz <= max_hz and taxon.max_frequency_hz >= min_hz
                ),
                key=_by_name,
            )
        )


def _by_name(taxon: Taxon) -> str:
    """Sort key for taxon records.

    Parameters
    ----------
    taxon
        Record to key.

    Returns
    -------
    str
        Scientific name.
    """
    return taxon.scientific_name


BUILTIN_TAXA: tuple[Taxon, ...] = (
    Taxon(
        scientific_name="Balaenoptera musculus",
        guild=AcousticGuild.MARINE_MAMMAL,
        min_frequency_hz=10.0,
        max_frequency_hz=100.0,
        common_name="blue whale",
        source_type="vocalisation",
    ),
    Taxon(
        scientific_name="Physeter macrocephalus",
        guild=AcousticGuild.MARINE_MAMMAL,
        min_frequency_hz=100.0,
        max_frequency_hz=30_000.0,
        common_name="sperm whale",
        source_type="click",
    ),
    Taxon(
        scientific_name="Tursiops truncatus",
        guild=AcousticGuild.MARINE_MAMMAL,
        min_frequency_hz=2_000.0,
        max_frequency_hz=150_000.0,
        common_name="common bottlenose dolphin",
        source_type="whistle",
    ),
    Taxon(
        scientific_name="Epinephelus marginatus",
        guild=AcousticGuild.FISH,
        min_frequency_hz=40.0,
        max_frequency_hz=1_000.0,
        common_name="dusky grouper",
        source_type="vocalisation",
    ),
    Taxon(
        scientific_name="Synalpheus parneomeris",
        guild=AcousticGuild.INVERTEBRATE,
        min_frequency_hz=100.0,
        max_frequency_hz=300_000.0,
        common_name="snapping shrimp",
        source_type="snap",
    ),
    Taxon(
        scientific_name="Homo sapiens vessel traffic",
        guild=AcousticGuild.ANTHROPOGENIC,
        min_frequency_hz=10.0,
        max_frequency_hz=5_000.0,
        common_name="ship traffic",
        source_type="radiated noise",
    ),
    Taxon(
        scientific_name="Precipitation and sea ice",
        guild=AcousticGuild.GEOGRAPHIC,
        min_frequency_hz=500.0,
        max_frequency_hz=20_000.0,
        common_name="rain and ice",
        source_type="abiotic noise",
    ),
)
"""Reference taxa shipped with the package, one or more per guild."""

DEFAULT_ONTOLOGY: AcousticOntology = AcousticOntology(taxa=BUILTIN_TAXA)
"""Ontology used by default for validation and lookup."""
