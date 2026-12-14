"""Load and query the versioned acoustic-code registries."""

from enum import StrEnum
from functools import lru_cache
from pathlib import Path
from typing import Self

import yaml
from pydantic import BaseModel, ConfigDict, Field, model_validator


class OntologyDomain(StrEnum):
    """Source domain of an acoustic code."""

    BIOPHONY = "biophony"
    GEOPHONY = "geophony"
    ANTHROPHONY = "anthrophony"


class BehavioralContext(StrEnum):
    """Standardized biological behavioral context."""

    MATING = "mating"
    FORAGING = "foraging"
    ECHOLOCATION = "echolocation"
    DISTRESS = "distress"
    TERRITORIAL = "territorial"
    INCIDENTAL_HYDRODYNAMIC = "incidental_hydrodynamic"


class OntologyRegistryEntry(BaseModel):
    """Unbound registry entry before assigning its file's domain."""

    model_config = ConfigDict(extra="forbid")

    code: str = Field(pattern=r"^[A-Z]+(?:\.[A-Z0-9_]+)*$")
    label: str = Field(min_length=1)
    parent: str | None = None
    keywords: tuple[str, ...] = ()
    behavioral_contexts: tuple[BehavioralContext, ...] = ()


class OntologyEntry(BaseModel):
    """One hierarchical acoustic code."""

    model_config = ConfigDict(frozen=True, extra="forbid")

    code: str = Field(pattern=r"^[A-Z]+(?:\.[A-Z0-9_]+)*$")
    label: str = Field(min_length=1)
    parent: str | None = None
    keywords: tuple[str, ...] = ()
    behavioral_contexts: tuple[BehavioralContext, ...] = ()
    domain: OntologyDomain

    @model_validator(mode="after")
    def _check_domain_prefix(self) -> Self:
        """Ensure code prefixes agree with registry domains."""
        expected_prefix = {
            OntologyDomain.BIOPHONY: "BIO",
            OntologyDomain.GEOPHONY: "GEO",
            OntologyDomain.ANTHROPHONY: "ANT",
        }[self.domain]
        if self.code.split(".", maxsplit=1)[0] != expected_prefix:
            msg = f"{self.domain.value} codes must start with {expected_prefix}"
            raise ValueError(msg)
        return self


class OntologyRegistryFile(BaseModel):
    """Validated contents of a single registry file."""

    model_config = ConfigDict(extra="forbid")

    domain: OntologyDomain
    entries: tuple[OntologyRegistryEntry, ...] = Field(min_length=1)


class AcousticCodeOntology(BaseModel):
    """Validated combined registry and acoustic-code lookup API."""

    model_config = ConfigDict(frozen=True, extra="forbid")

    entries: tuple[OntologyEntry, ...] = Field(min_length=1)

    @model_validator(mode="after")
    def _check_registry_integrity(self) -> Self:
        """Reject duplicate codes, absent parents, and non-hierarchical parents."""
        codes = [entry.code for entry in self.entries]
        if len(set(codes)) != len(codes):
            msg = "ontology codes must be unique"
            raise ValueError(msg)
        by_code = {entry.code: entry for entry in self.entries}
        for entry in self.entries:
            if entry.parent is None:
                if "." in entry.code:
                    msg = f"non-root code '{entry.code}' must have a parent"
                    raise ValueError(msg)
                continue
            parent = by_code.get(entry.parent)
            if parent is None:
                msg = f"parent '{entry.parent}' for '{entry.code}' is not registered"
                raise ValueError(msg)
            if not entry.code.startswith(f"{entry.parent}."):
                msg = f"parent '{entry.parent}' is not hierarchical for '{entry.code}'"
                raise ValueError(msg)
        return self

    def is_valid_code(self, code: str) -> bool:
        """Return whether ``code`` exists in the combined registries."""
        return any(entry.code == code for entry in self.entries)

    def get_children(self, code: str) -> tuple[OntologyEntry, ...]:
        """Return direct children of a code, or raise ``KeyError`` if absent."""
        if not self.is_valid_code(code):
            raise KeyError(f"unknown acoustic code '{code}'")
        children = (entry for entry in self.entries if entry.parent == code)
        return tuple(sorted(children, key=_by_code))

    def search_by_keyword(self, query: str) -> tuple[OntologyEntry, ...]:
        """Search code, label, keywords, and domain without case sensitivity."""
        normalized_query = query.strip().casefold()
        if not normalized_query:
            return ()
        return tuple(
            sorted(
                (
                    entry
                    for entry in self.entries
                    if normalized_query
                    in " ".join(
                        (entry.code, entry.label, entry.domain.value, *entry.keywords)
                    ).casefold()
                ),
                key=_by_code,
            )
        )


_REGISTRY_FILES = ("biophony.yaml", "geophony.yaml", "anthrophony.yaml")
_DEFAULT_DATA_DIR = Path(__file__).with_name("data")


@lru_cache(maxsize=8)
def _load_ontology_cached(data_dir: Path) -> AcousticCodeOntology:
    """Load registries once for each normalized data directory."""
    entries: list[OntologyEntry] = []
    for filename in _REGISTRY_FILES:
        path = data_dir / filename
        try:
            raw_registry = yaml.safe_load(path.read_text(encoding="utf-8"))
        except OSError as exc:
            raise ValueError(f"cannot read ontology registry '{path}': {exc}") from exc
        except yaml.YAMLError as exc:
            raise ValueError(f"cannot parse ontology registry '{path}': {exc}") from exc
        if not isinstance(raw_registry, dict):
            raise ValueError(f"ontology registry '{path}' must contain a mapping")
        registry = OntologyRegistryFile.model_validate(raw_registry)
        for raw_entry in registry.entries:
            entries.append(
                OntologyEntry.model_validate(
                    {**raw_entry.model_dump(mode="json"), "domain": registry.domain}
                )
            )
    return AcousticCodeOntology(entries=tuple(entries))


def load_ontology(data_dir: Path | None = None) -> AcousticCodeOntology:
    """Load and cache the validated acoustic ontology.

    Parameters
    ----------
    data_dir
        Optional directory containing all three registry YAML files.

    Returns
    -------
    AcousticCodeOntology
        Cached combined registry.
    """
    return _load_ontology_cached((data_dir or _DEFAULT_DATA_DIR).resolve())


def is_valid_code(code: str) -> bool:
    """Return whether a code exists in the default ontology."""
    return load_ontology().is_valid_code(code)


def get_children(code: str) -> tuple[OntologyEntry, ...]:
    """Return direct children of a code in the default ontology."""
    return load_ontology().get_children(code)


def search_by_keyword(query: str) -> tuple[OntologyEntry, ...]:
    """Search the default ontology by text."""
    return load_ontology().search_by_keyword(query)


def _by_code(entry: OntologyEntry) -> str:
    """Return a stable sort key for ontology entries."""
    return entry.code
