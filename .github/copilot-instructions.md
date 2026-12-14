# Engineering rules for AI agents: mariphony-spec

This repository is the data contract for the Mariphony ecosystem. Treat every
schema as a public API. A wrong field name or a wrong unit breaks six other
repositories.

## Non-negotiable rules

1. Target Python 3.11 and newer. Do not use syntax or standard-library APIs
   that need a newer version.
2. Write strict type hints on every function, method, and class attribute.
   `mypy --strict` must pass with no `# type: ignore` unless you explain it in
   the same line.
3. Model data with Pydantic v2. Use `ConfigDict(extra="forbid")`,
   `model_validator`, and `field_validator`. Do not use Pydantic v1 patterns
   (`class Config`, `@validator`, `.dict()`, `.json()`).
4. Use SI units everywhere. Units live in the field name: `_hz`, `_s`, `_m`,
   `_db`. Sound pressure level is referenced to one micropascal. Timestamps
   must be timezone-aware.
5. Write docstrings in NumPy style: summary line, `Parameters`, `Returns`,
   `Raises`, `Examples` when useful. End the summary with a period.
6. Keep 100 percent test coverage on schema validation. Every validator,
   bounds check, and cross-field rule needs a test that proves both the accept
   and the reject path.
7. Do not add placeholder logic. No `TODO`, no `pass`-only function bodies, no
   `NotImplementedError` stubs, no hard-coded dummy values. If a feature is not
   ready, do not merge it.
8. Do not invent taxonomy. A new scientific name must be added to
   `src/mariphony_spec/ontology/taxa.py` with a real guild and a real frequency
   band, and the change needs a source in the pull request.

## Code style

- `ruff check .` must pass. Line length is 100. Keep lint rules as configured;
  do not add blanket ignores.
- Import order is enforced by ruff. Use absolute imports from
  `mariphony_spec`.
- Prefer `StrEnum` for closed sets of values.
- Keep modules small and focused: `schemas/` for models, `ontology/` for taxon
  data and lookup, `validation.py` for document loading and checks, `cli.py`
  only for user-facing commands.
- Error messages must state what failed and what was expected. Raise
  `ValueError` inside validators; Pydantic wraps it into a
  `ValidationError`.

## Testing

- Use `pytest`. Put one test module per source module.
- Test the boundary values, not only the happy path.
- Use fixtures from `tests/conftest.py`; do not copy sample documents into
  several test modules.
- Keep tests independent. Do not rely on execution order or on files outside
  `tmp_path`.

## Changing a schema

1. Add or change the Pydantic model.
2. Update the docstring and the field description.
3. Update or add tests, including the reject path.
4. Check that `json_schema_for()` still emits a valid Draft 2020-12 document.
5. Announce the change in the pull request, because downstream repositories
   depend on it.
