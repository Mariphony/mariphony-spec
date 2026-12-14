"""Multi-taxa acoustic ontology.

The ontology maps scientific names to the acoustic guild, the source type,
and the frequency band each taxon occupies. It is the shared reference that
the AI, physics, and policy repositories all resolve against.
"""

from mariphony_spec.ontology.loader import (
    AcousticCodeOntology,
    BehavioralContext,
    OntologyDomain,
    OntologyEntry,
    OntologyRegistryEntry,
    get_children,
    is_valid_code,
    load_ontology,
    search_by_keyword,
)
from mariphony_spec.ontology.taxa import (
    DEFAULT_ONTOLOGY,
    AcousticGuild,
    AcousticOntology,
    Taxon,
)

__all__ = [
    "DEFAULT_ONTOLOGY",
    "AcousticCodeOntology",
    "AcousticGuild",
    "AcousticOntology",
    "BehavioralContext",
    "OntologyDomain",
    "OntologyEntry",
    "OntologyRegistryEntry",
    "Taxon",
    "get_children",
    "is_valid_code",
    "load_ontology",
    "search_by_keyword",
]
