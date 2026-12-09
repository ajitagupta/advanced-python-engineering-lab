# Project template

## Layout

```
projects/NN-name/
├── pyproject.toml      # project metadata and its own dependencies
├── README.md           # brief, roadmap, run commands
├── notes.md            # decisions and learnings
├── src/<package>/      # code, imported as `<package>`
├── tests/              # pytest tests
├── examples/           # sample input and output (when needed)
└── benchmarks/         # experiment scripts and results (when needed)
```

Git does not track empty folders, so create `examples/` and `benchmarks/` when they get their first file.

## Start a new project

```powershell
uv init --lib --name <package> projects/NN-name
uv add <package>
uv add --package <package> <library>   # e.g. pypdf, only for this project
```

Run all checks from the repo root: `uv run ruff check`, `uv run ruff format --check`, `uv run mypy`, `uv run pytest`.

## Decision record

### <Decision title>

- **Context:** What problem or question led to this decision?
- **Choice:** What did I decide?
- **Why:** The main reasons.
- **Alternative:** What else I considered, and why not.
- **Consequences:** What becomes easier or harder.
