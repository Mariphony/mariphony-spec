"""Tests for the taxon records and the default acoustic ontology."""

import pytest
from pydantic import ValidationError

from mariphony_spec.ontology import DEFAULT_ONTOLOGY, AcousticGuild, AcousticOntology, Taxon


def make_taxon(**overrides: object) -> Taxon:
    """Return a valid taxon, with optional field overrides."""
    fields: dict[str, object] = {
        "scientific_name": "Testus sonorus",
        "guild": AcousticGuild.FISH,
        "min_frequency_hz": 40.0,
        "max_frequency_hz": 640.0,
    }
    fields.update(overrides)
    return Taxon.model_validate(fields)


def test_taxon_bandwidth() -> None:
    taxon = make_taxon()
    assert taxon.bandwidth_hz == 600.0
    assert taxon.common_name is None
    assert taxon.source_type is None


def test_taxon_rejects_inverted_band() -> None:
    with pytest.raises(ValidationError, match="max_frequency_hz must be greater"):
        make_taxon(min_frequency_hz=640.0)


def test_taxon_rejects_unknown_field() -> None:
    with pytest.raises(ValidationError):
        make_taxon(bandwidth=1.0)


def test_taxon_is_immutable() -> None:
    taxon = DEFAULT_ONTOLOGY.get("Tursiops truncatus")
    with pytest.raises(ValidationError):
        taxon.common_name = "dolphin"  # type: ignore[misc]


def test_default_ontology_covers_every_guild() -> None:
    for guild in AcousticGuild:
        assert DEFAULT_ONTOLOGY.by_guild(guild), guild


def test_ontology_names_are_sorted_and_unique(ontology_names: tuple[str, ...]) -> None:
    assert ontology_names == tuple(sorted(set(ontology_names)))
    assert len(ontology_names) >= len(AcousticGuild)


def test_ontology_contains(ontology_names: tuple[str, ...]) -> None:
    assert DEFAULT_ONTOLOGY.contains(ontology_names[0])
    assert not DEFAULT_ONTOLOGY.contains("Nonexistent species")


def test_ontology_get_missing_taxon_raises() -> None:
    with pytest.raises(KeyError, match="not registered"):
        DEFAULT_ONTOLOGY.get("Nonexistent species")


def test_ontology_by_guild_sorted() -> None:
    mammals = DEFAULT_ONTOLOGY.by_guild(AcousticGuild.MARINE_MAMMAL)
    assert len(mammals) >= 2
    assert [taxon.scientific_name for taxon in mammals] == sorted(
        taxon.scientific_name for taxon in mammals
    )
    assert all(taxon.guild is AcousticGuild.MARINE_MAMMAL for taxon in mammals)


def test_ontology_frequency_band() -> None:
    min_hz, max_hz = DEFAULT_ONTOLOGY.frequency_band_hz()
    assert min_hz == 10.0
    assert max_hz == 300_000.0


def test_ontology_overlapping_returns_intersections() -> None:
    names = [taxon.scientific_name for taxon in DEFAULT_ONTOLOGY.overlapping(20.0, 60.0)]
    assert "Balaenoptera musculus" in names
    assert "Tursiops truncatus" not in names
    assert names == sorted(names)


def test_ontology_overlapping_rejects_inverted_range() -> None:
    with pytest.raises(ValueError, match="max_hz must be greater"):
        DEFAULT_ONTOLOGY.overlapping(100.0, 100.0)


def test_ontology_rejects_duplicate_names() -> None:
    taxon = make_taxon()
    with pytest.raises(ValidationError, match="duplicate scientific_name"):
        AcousticOntology(taxa=(taxon, taxon))


def test_ontology_rejects_empty_taxa() -> None:
    with pytest.raises(ValidationError):
        AcousticOntology(taxa=())
