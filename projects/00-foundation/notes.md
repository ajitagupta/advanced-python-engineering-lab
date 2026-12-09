# M00 notes

## Decisions

### Project structure: uv workspace

- **Choice:** Each project is a small package (e.g. `foundation`) and a member of one uv workspace. One `.venv` and one `uv.lock` for the whole lab.
- **Why:** Imports work the same in pytest, mypy, PyCharm and scripts. Each project can list its own libraries.
- **Alternative:** Add each project's `src` folder to pytest's `pythonpath`. Simpler, but only pytest knows the path, and modules with the same name in two projects would clash.
- **Consequences:** One extra `pyproject.toml` per project. Package names can't start with a digit, so the folder `00-foundation` holds the package `foundation`.

### Python version: 3.14 (managed by uv)

- **Choice:** Python 3.14, installed and managed by uv, pinned in `.python-version`.
- **Why 3.14:** Stable for about a year and fully supported by Ruff, mypy and pytest. Python 3.15 is recent, and some libraries may not support it yet.
- **Why uv-managed:** It doesn't touch the system Python or PATH, several versions can sit side by side, and local and CI machines use the same build.
- **Alternative:** Use the system Python. Fewer downloads, but the setup then depends on how Python was installed on each machine.

### Tooling: uv instead of pip

- **Choice:** uv manages the Python version, the virtual environment, dependencies and the lock file.
- **Why:** One tool instead of pip, venv and pip-tools. It also gives exact, reproducible installs from `uv.lock`.
- **Dev tools:** Ruff, mypy and pytest are in the `dev` dependency group, separate from runtime dependencies.

### Quality checks: Ruff, mypy (strict) and pytest

- **Ruff rules:** `E` (style errors), `F` (real mistakes such as unused imports), `I` (import order), `B` (likely bugs such as mutable default arguments) and `UP` (modern syntax for my Python version). Ruff's default set is smaller.
- **mypy strict mode:** Every function needs type hints, including tests. Without strict mode, mypy silently skips functions that have no hints.
- **Temporary:** `pythonpath` in the pytest settings lets tests find the code in `src/`. To be replaced in step 3, when I decide how projects are imported.

### CI: GitHub Actions

- **Choice:** One workflow that runs `uv sync --locked` and the four checks on every push, on a fresh Linux machine.
- **Why:** Checks that the repo works from a clean start, not only on my laptops.
- **Check:** A test branch with an unused import failed at the Lint step, as expected.

## What I learned

**`pyproject.toml` vs. `uv.lock`**
`pyproject.toml` lists the packages I depend on directly, as allowed version ranges. `uv.lock` records the exact version of every package, including indirect ones, so every install is identical.

**Why `uv.lock` is committed and `.venv` is not**
`.venv` is like `node_modules`: large, machine-specific, and rebuilt from `uv.lock` with `uv sync`. Only the lock file is committed. (`uv.lock` is the equivalent of `package-lock.json`.)

**What `requires-python` does**
It stops the project from being installed on an unsupported Python version. It also tells uv to choose package versions that work on every allowed version.

**What Ruff, mypy and pytest each do**

| Tool | JS/TS equivalent | Runs the code? | Catches |
| :--- | :--- | :--- | :--- |
| Ruff | ESLint + Prettier | No | Suspicious or messy code (e.g. an unused import) |
| mypy | `tsc` type checking | No | Values of the wrong type (e.g. an `int` where a `Decimal` is expected) |
| pytest | Jest | Yes | Wrong results (e.g. 108.10 instead of 108.00) |

**Type hints are ignored at runtime**
Python accepted `add_vat(100, ...)` and the test passed, because `100 * Decimal(...)` works. Only mypy reported that `int` is not `Decimal`.

**mypy and pytest complement each other**
mypy checks that the pieces fit together. pytest checks that they do the right thing. A wrong value of the right type (`Decimal("108.00")` instead of `Decimal("108.10")`, or `net * rate` instead of `net * (1 + rate)`) passes mypy and is only caught by a test.

**Why tests have `-> None`**
In strict mode, every function needs type hints. Tests return nothing, so their return type is `None`. Without hints, mypy would not check the test at all.

**Reading a pytest failure**
`.` is a passed test and `F` a failed one. `>` marks the failing line, and the `E` lines show the actual values, taken from a plain `assert`.

**Missing newline at the end of a file**
`ruff format --check` failed although the lines looked identical. The only difference was the missing line break at the end of the file. PyCharm setting: Editor → General → "Ensure every saved file ends with a line break".

**Engineering experiment: fresh environment vs. existing environment**
- Work laptop (existing): all checks passed.
- Personal laptop (fresh clone): uv was not installed, and uv first used the system Python 3.14.3 instead of the managed 3.14.10. Fixed with `python-preference = "only-managed"`.
- Fresh checks found three files I had not committed (`pyproject.toml`, `__init__.py`, `py.typed`). It worked on my laptop, but would have failed for anyone else.
- CI (fresh Linux machine): all checks passed after the fixes.

**Exit codes**
Every command returns a number when it finishes: 0 means success, anything else means failure. CI stops and turns red at the first step that does not return 0.

**Git lessons**
- `.gitignore` only affects untracked files. Files already committed must be removed with `git rm --cached`.
- Untracked files stay on disk when switching branches, and are not part of any commit until added.
- PyCharm stores its git connection in `.idea/vcs.xml`. Re-add it under Settings → Version Control → Directory Mappings.

## Useful commands

| Command | What it does |
| :--- | :--- |
| `uv add <pkg>` | Add a dependency (`--dev` for dev tools) |
| `uv remove <pkg>` | Remove a dependency |
| `uv sync` | Make `.venv` match `uv.lock` |
| `uv sync --locked` | Same, but fail if `uv.lock` is out of date |
| `uv run <cmd>` | Run a command in the environment, without activating it |
| `uv run ruff check` | Lint (`--fix` to fix what Ruff can) |
| `uv run ruff format` | Format the code (`--check` only reports, as in CI) |
| `uv run mypy` | Type-check |
| `uv run pytest` | Run the tests |
