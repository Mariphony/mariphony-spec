"""SI unit annotations for schema fields.

The aliases below carry the valid range of each quantity. Use them in model
field annotations so that bounds stay identical across the ecosystem.
They live outside the ``schemas`` package so the ontology can import them
without a circular import.

Examples
--------
>>> from pydantic import BaseModel
>>> from mariphony_spec.units import Hertz
>>> class Band(BaseModel):
...     min_frequency_hz: Hertz
>>> Band(min_frequency_hz=20.0).min_frequency_hz
20.0
"""

from typing import Annotated

from pydantic import Field

Hertz = Annotated[
    float,
    Field(ge=0.0, description="Frequency in hertz (Hz), SI derived unit."),
]
"""Non-negative frequency in hertz."""

Seconds = Annotated[
    float,
    Field(gt=0.0, description="Duration in seconds (s), SI base unit."),
]
"""Strictly positive duration in seconds."""

Meters = Annotated[
    float,
    Field(ge=0.0, le=11_000.0, description="Water depth in metres (m), SI base unit."),
]
"""Water depth in metres, from the surface down to the deepest trench."""

Decibels = Annotated[
    float,
    Field(
        ge=-300.0,
        le=500.0,
        description="Sound pressure level in decibels re one micropascal (dB re 1 uPa).",
    ),
]
"""Sound pressure level in decibels referenced to one micropascal."""
