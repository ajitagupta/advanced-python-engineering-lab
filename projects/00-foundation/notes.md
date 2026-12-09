# M00 notes

## Decisions

### Python version: 3.14 (managed by uv)

- **Choice:** Python 3.14, installed and managed by uv, pinned in `.python-version`.
- **Why 3.14:** Stable for about a year and fully supported by Ruff, mypy and pytest. Python 3.15 is recent, and some libraries may not support it yet.
- **Why uv-managed:** It doesn't touch the system Python or PATH, several versions can sit side by side, and local and CI machines use the same build.
- **Alternative:** Use the system Python. Fewer downloads, but the setup then depends on how Python was installed on each machine.

### Tooling: uv instead of pip

- **Choice:** uv manages the Python version, the virtual environment, dependencies and the lock file.
- **Why:** One tool instead of pip, venv and pip-tools. It also gives exact, reproducible installs from `uv.lock`.
- **Dev tools:** Ruff, mypy and pytest are in the `dev` dependency group, separate from runtime dependencies.

## What I learned

**`pyproject.toml` vs. `uv.lock`**
`pyproject.toml` lists the packages I depend on directly, as allowed version ranges. `uv.lock` records the exact version of every package, including indirect ones, so every install is identical.

**Why `uv.lock` is committed and `.venv` is not**
`.venv` is like `node_modules`: large, machine-specific, and rebuilt from `uv.lock` with `uv sync`. Only the lock file is committed. (`uv.lock` is the equivalent of `package-lock.json`.)

**What `requires-python` does**
It stops the project from being installed on an unsupported Python version. It also tells uv to choose package versions that work on every allowed version.

## Useful commands

| Command | What it does |
| :--- | :--- |
| `uv add <pkg>` | Add a dependency (`--dev` for dev tools) |
| `uv remove <pkg>` | Remove a dependency |
| `uv sync` | Make `.venv` match `uv.lock` |
| `uv sync --locked` | Same, but fail if `uv.lock` is out of date |
| `uv run <cmd>` | Run a command in the environment, without activating it |
