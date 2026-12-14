"""Command-line interface for the Mariphony specification package.

Run ``mariphony-spec --help`` to see the available commands.
"""

import json
from pathlib import Path
from typing import Annotated

import typer

from mariphony_spec import __version__
from mariphony_spec.ontology.loader import search_by_keyword
from mariphony_spec.ontology.taxa import DEFAULT_ONTOLOGY
from mariphony_spec.schemas.export import export_json_schemas
from mariphony_spec.validation import (
    DocumentValidationError,
    detect_schema,
    json_schema_for,
    load_document,
    schema_names,
    validate_document,
)

app = typer.Typer(
    name="mariphony-spec",
    help="Validate Mariphony EOV documents and inspect acoustic sound codes.",
    no_args_is_help=True,
    add_completion=False,
    pretty_exceptions_show_locals=False,
)
ontology_app = typer.Typer(
    help="Search the biological, geological, and anthropogenic sound registries.",
    no_args_is_help=True,
    add_completion=False,
)
app.add_typer(ontology_app, name="ontology")


@app.command()
def version() -> None:
    """Print the installed package version."""
    typer.echo(__version__)


@app.command()
def validate(
    path: Annotated[Path, typer.Argument(help="YAML or JSON document to validate.")],
    schema: Annotated[
        str | None,
        typer.Option(
            "--schema",
            "-s",
            help=(
                f"Schema to apply, one of: {', '.join(schema_names())}. "
                "Defaults to auto-detection."
            ),
        ),
    ] = None,
) -> None:
    """Validate a YAML or JSON document against a Mariphony EOV schema."""
    try:
        document = load_document(path)
        schema_name = schema or detect_schema(document)
        validate_document(schema_name, document)
    except DocumentValidationError as exc:
        typer.secho(f"INVALID {path}: {exc}", fg=typer.colors.RED, err=True)
        raise typer.Exit(code=1) from exc
    typer.secho(f"VALID {path} as {schema_name}", fg=typer.colors.GREEN)


@app.command("export-schemas")
def export_schemas(
    out: Annotated[
        Path,
        typer.Option("--out", help="Output directory for versioned JSON Schema files."),
    ] = Path("schemas/json/v0.1"),
) -> None:
    """Export JSON Schemas for cross-language consumers."""
    try:
        paths = export_json_schemas(out)
    except OSError as exc:
        typer.secho(f"ERROR cannot export schemas to '{out}': {exc}", fg=typer.colors.RED, err=True)
        raise typer.Exit(code=1) from exc
    for path in paths:
        typer.echo(path)


@ontology_app.command("search")
def ontology_search(
    query: Annotated[str, typer.Argument(help="Text to search in ontology codes and keywords.")],
) -> None:
    """Search all acoustic sound-code registries."""
    matches = search_by_keyword(query)
    if not matches:
        typer.echo(f"No acoustic sound codes found for '{query}'.")
        raise typer.Exit(code=1)
    for entry in matches:
        typer.echo(f"{entry.code} | {entry.domain.value} | {entry.label}")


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
