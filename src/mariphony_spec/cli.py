"""Command-line interface for the Mariphony specification package.

Run ``mariphony --help`` to see the available commands.
"""

import json
from pathlib import Path
from typing import Annotated

import typer

from mariphony_spec import __version__
from mariphony_spec.ontology.taxa import DEFAULT_ONTOLOGY
from mariphony_spec.validation import (
    DocumentValidationError,
    json_schema_for,
    schema_names,
    validate_file,
)

app = typer.Typer(
    name="mariphony",
    help="Validate Mariphony documents and inspect the acoustic ontology.",
    no_args_is_help=True,
    add_completion=False,
    pretty_exceptions_show_locals=False,
)


@app.command()
def version() -> None:
    """Print the installed package version."""
    typer.echo(__version__)


@app.command()
def validate(
    path: Annotated[Path, typer.Argument(help="YAML or JSON document to validate.")],
    schema: Annotated[
        str,
        typer.Option(
            "--schema",
            "-s",
            help=f"Schema to apply, one of: {', '.join(schema_names())}.",
        ),
    ] = "dataset",
) -> None:
    """Validate a YAML or JSON document against a Mariphony schema."""
    try:
        model = validate_file(path, schema)
    except DocumentValidationError as exc:
        typer.echo(f"INVALID {path}: {exc}", err=True)
        raise typer.Exit(code=1) from exc
    typer.echo(f"VALID {path} as {schema} (version {getattr(model, 'version', 'n/a')})")


@app.command("list-taxa")
def list_taxa() -> None:
    """Print every taxon in the default acoustic ontology."""
    for taxon in DEFAULT_ONTOLOGY.taxa:
        band = f"{taxon.min_frequency_hz:g}-{taxon.max_frequency_hz:g} Hz"
        common = taxon.common_name or "no common name"
        typer.echo(f"{taxon.scientific_name} | {taxon.guild.value} | {common} | {band}")


@app.command()
def schema(
    name: Annotated[str, typer.Argument(help="Schema name to print as JSON.")] = "dataset",
) -> None:
    """Print the JSON Schema of a registered document schema."""
    try:
        document = json_schema_for(name)
    except DocumentValidationError as exc:
        typer.echo(f"ERROR {exc}", err=True)
        raise typer.Exit(code=1) from exc
    typer.echo(json.dumps(document, indent=2, sort_keys=True))
