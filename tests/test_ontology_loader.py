"""Tests for structured acoustic ontology loading and search."""

from pathlib import Path

import pytest
from pydantic import ValidationError

from mariphony_spec.ontology.loader import (
    AcousticCodeOntology,
    OntologyEntry,
    get_children,
    is_valid_code,
    load_ontology,
    search_by_keyword,
)


def test_default_ontology_loads_all_domains_and_is_cached() -> None:
    first = load_ontology()
    second = load_ontology()

    assert first is second
    assert {entry.domain.value for entry in first.entries} == {
        "biophony",
        "geophony",
        "anthrophony",
    }


def test_module_lookup_helpers_use_default_ontology() -> None:
    assert is_valid_code("BIO.MAMMAL.ODONTOCETE.ZIPHIIDAE")
    assert get_children("BIO.MAMMAL.ODONTOCETE")
    assert search_by_keyword("glacier")


@pytest.mark.parametrize(
    "code",
    [
        "BIO.MAMMAL.MYSTICETE",
        "BIO.MAMMAL.ODONTOCETE",
        "BIO.MAMMAL.ODONTOCETE.ZIPHIIDAE",
        "BIO.FISH.TELEOST",
        "BIO.FISH.ELASMOBRANCH",
        "BIO.FISH.CHORUS",
        "BIO.FISH.SWIM_BLADDER",
        "BIO.INVERTEBRATE.CRUSTACEAN.SNAPPING_SHRIMP",
        "BIO.INVERTEBRATE.CEPHALOPOD",
        "BIO.INVERTEBRATE.BIVALVE",
        "BIO.INVERTEBRATE.ECHINODERM",
        "BIO.INVERTEBRATE.CORAL_REEF_SETTLEMENT",
        "BIO.EARLY_LIFE.LARVAL",
        "BIO.EARLY_LIFE.JUVENILE",
        "BIO.MYSTERY.COASTAL.FISH_LIKE",
        "GEO.ATMOSPHERE.WIND",
        "GEO.ATMOSPHERE.RAINFALL",
        "GEO.ATMOSPHERE.LIGHTNING",
        "GEO.OCEAN.WAVES",
        "GEO.SEAFLOOR.EARTHQUAKE",
        "GEO.SEAFLOOR.VOLCANISM",
        "GEO.CRYOSPHERE.GLACIER_CALVING",
        "GEO.CRYOSPHERE.SEA_ICE_CRACKING",
        "GEO.CRYOSPHERE.SEA_ICE_RIDGING",
        "ANT.SHIPPING.AIS",
        "ANT.VESSEL.NON_AIS",
        "ANT.NAVAL.ACTIVE_SONAR",
        "ANT.SEISMIC.AIRGUN",
        "ANT.OFFSHORE_WIND.PILE_DRIVING",
        "ANT.OFFSHORE_WIND.OPERATIONAL_VIBRATION",
        "ANT.OFFSHORE_WIND.FLOATING_MOORING_SNAP",
        "ANT.SEABED_MINING.COLLECTOR",
        "ANT.SEABED_MINING.RISER",
        "ANT.SEABED_MINING.PLUME",
        "ANT.AQUACULTURE.DETERRENT",
        "ANT.ROBOT.AUV_SELF_NOISE",
        "ANT.FISHING.DYNAMITE",
    ],
)
def test_required_acoustic_categories_are_registered(code: str) -> None:
    assert load_ontology().is_valid_code(code)


def test_children_returns_only_direct_children() -> None:
    children = load_ontology().get_children("BIO.MAMMAL.ODONTOCETE")

    assert {entry.code for entry in children} == {
        "BIO.MAMMAL.ODONTOCETE.DELPHINID",
        "BIO.MAMMAL.ODONTOCETE.SPERM_WHALE",
        "BIO.MAMMAL.ODONTOCETE.ZIPHIIDAE",
    }


def test_children_rejects_unknown_parent() -> None:
    with pytest.raises(KeyError, match="unknown acoustic code"):
        load_ontology().get_children("BIO.NOT_REGISTERED")


def test_search_matches_code_label_and_keywords() -> None:
    ontology = load_ontology()

    assert ontology.search_by_keyword("ziphiidae")[0].code == (
        "BIO.MAMMAL.ODONTOCETE.ZIPHIIDAE"
    )
    assert ontology.search_by_keyword("sonar")[0].code == "ANT.NAVAL.ACTIVE_SONAR"
    assert ontology.search_by_keyword("NO_MATCH") == ()


def test_ontology_rejects_missing_parent() -> None:
    with pytest.raises(ValidationError, match="not registered"):
        AcousticCodeOntology(
            entries=(
                OntologyEntry(
                    code="BIO.OTHER",
                    label="Other",
                    parent="BIO.MISSING",
                    domain="biophony",
                ),
            )
        )


@pytest.mark.parametrize(
    ("entries", "message"),
    [
        (
            (
                {"code": "BIO", "label": "Biology", "domain": "biophony"},
                {"code": "BIO", "label": "Duplicate", "domain": "biophony"},
            ),
            "codes must be unique",
        ),
        (
            (
                {"code": "BIO", "label": "Biology", "domain": "biophony"},
                {
                    "code": "BIO.CHILD",
                    "label": "Child",
                    "parent": "BIO.OTHER",
                    "domain": "biophony",
                },
            ),
            "not registered",
        ),
        (
            (
                {
                    "code": "BIO.OTHER",
                    "label": "Other root",
                    "domain": "biophony",
                },
            ),
            "must have a parent",
        ),
        (
            (
                {
                    "code": "BIO.CHILD",
                    "label": "Child without parent",
                    "domain": "biophony",
                },
            ),
            "must have a parent",
        ),
        (
            (
                {"code": "BIO", "label": "Biology", "domain": "biophony"},
                {
                    "code": "BIO.CHILD",
                    "label": "Child",
                    "parent": "BIO",
                    "domain": "biophony",
                },
                {"code": "GEO", "label": "Geology", "domain": "geophony"},
                {
                    "code": "BIO.WRONG_PARENT",
                    "label": "Wrong parent",
                    "parent": "GEO",
                    "domain": "biophony",
                },
            ),
            "not hierarchical",
        ),
    ],
)
def test_ontology_rejects_invalid_registry_integrity(
    entries: tuple[dict[str, str], ...], message: str
) -> None:
    with pytest.raises(ValidationError, match=message):
        AcousticCodeOntology.model_validate({"entries": entries})


def test_ontology_entry_rejects_domain_prefix_mismatch() -> None:
    with pytest.raises(ValidationError, match="must start with GEO"):
        OntologyEntry(code="BIO", label="Wrong domain", domain="geophony")


def test_ontology_entry_rejects_nonstandard_behavior_context() -> None:
    with pytest.raises(ValidationError, match="Input should be"):
        OntologyEntry(
            code="BIO",
            label="Biology",
            domain="biophony",
            behavioral_contexts=("unknown-context",),
        )


def test_search_rejects_empty_query_with_no_matches() -> None:
    assert load_ontology().search_by_keyword("   ") == ()


def test_ontology_loader_rejects_invalid_registry_files(tmp_path: Path) -> None:
    (tmp_path / "biophony.yaml").write_text(
        "domain: biophony\nentries:\n  - code: invalid code\n    label: invalid\n",
        encoding="utf-8",
    )
    (tmp_path / "geophony.yaml").write_text(
        "domain: geophony\nentries:\n  - code: GEO\n    label: Geophony\n",
        encoding="utf-8",
    )
    (tmp_path / "anthrophony.yaml").write_text(
        "domain: anthrophony\nentries:\n  - code: ANT\n    label: Anthrophony\n",
        encoding="utf-8",
    )

    with pytest.raises(ValidationError, match="String should match pattern"):
        load_ontology(tmp_path)


@pytest.mark.parametrize(
    ("filename", "content", "message"),
    [
        ("biophony.yaml", "domain: [invalid", "cannot parse ontology registry"),
        ("biophony.yaml", "- not-a-mapping", "must contain a mapping"),
        ("biophony.yaml", "domain: biophony\nentries: []", "at least 1 item"),
    ],
)
def test_ontology_loader_rejects_malformed_registry(
    tmp_path: Path, filename: str, content: str, message: str
) -> None:
    (tmp_path / filename).write_text(content, encoding="utf-8")

    with pytest.raises(ValueError, match=message):
        load_ontology(tmp_path)


def test_ontology_loader_reports_missing_registry(tmp_path: Path) -> None:
    with pytest.raises(ValueError, match="cannot read ontology registry"):
        load_ontology(tmp_path)
