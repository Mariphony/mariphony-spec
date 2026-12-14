"""Multi-taxa acoustic ontology.

The ontology maps scientific names to the acoustic guild, the source type,
and the frequency band each taxon occupies. It is the shared reference that
the AI, physics, and policy repositories all resolve against.
"""

from mariphony_spec.ontology.taxa import (
    DEFAULT_ONTOLOGY,
    AcousticGuild,
    AcousticOntology,
    Taxon,
)

__all__ = [
    "DEFAULT_ONTOLOGY",
    "AcousticGuild",
    "AcousticOntology",
    "Taxon",
]
