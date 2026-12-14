<p align="center">
  <img src="../../images/m00-foundation.svg" width="120" alt="M00 logo">
</p>

# M00: Engineering Foundation

`uv` · `Ruff` · `mypy` · `pytest` · `GitHub Actions`

[← Lab overview](../../README.md)

## Problem

**Problem:** Without a shared setup, every project needs its own environment and checks, results differ between machines, and mistakes are found late.

**User:** Anyone working on the lab, on any machine, including CI.

**Outcome:** One command sets up the environment from the lock file, and the same four checks run on every laptop and on every push.

## Scope

**Core features**

- Python version and all packages pinned with uv and a lock file.
- One shared environment, with each project installed as its own package.
- Ruff, mypy (strict) and pytest configured once for all projects.
- A CI workflow that runs the checks on a fresh Linux machine.
- A template for new projects.

**Out of scope**

- Docker, pre-commit hooks, coverage targets, publishing packages.

## Design

```mermaid
flowchart LR
    cfg[(pyproject.toml<br/>uv.lock)]:::data --> sync[uv sync]:::input
    sync --> env[.venv]:::core
    env --> ruff[Ruff]:::check
    env --> mypy[mypy]:::check
    env --> pytest[pytest]:::check
    ruff --> result[Pass or fail]:::output
    mypy --> result
    pytest --> result

    classDef data fill:#F3F4F6,stroke:#6B7280,color:#111827
    classDef input fill:#DBEAFE,stroke:#2563EB,color:#1E3A8A
    classDef check fill:#FEF3C7,stroke:#D97706,color:#78350F
    classDef core fill:#DCFCE7,stroke:#16A34A,color:#14532D
    classDef output fill:#EDE9FE,stroke:#7C3AED,color:#4C1D95
```

<sub>Grey: files and external systems · Blue: input · Amber: validation · Green: core logic · Purple: output</sub>

The same commands run on a laptop and in GitHub Actions. Each project is a member of one uv workspace: one `.venv` and one `uv.lock` for the whole lab.

## Decisions

| Decision | Alternative | Why |
| :--- | :--- | :--- |
| uv for Python, environment, packages and lock file | pip with venv | One tool, and `uv.lock` gives the same installs everywhere |
| Python 3.14, managed by uv on every machine | The system Python | The same Python build on every laptop and in CI |
| One uv workspace, each project its own package | Add each project's `src` folder to `pythonpath` | Imports work the same in pytest, mypy and the IDE, and each project lists its own packages |
| Ruff rules `E`, `F`, `I`, `B`, `UP` | Ruff's default rules | Also catches likely bugs (`B`) and outdated syntax (`UP`) |
| mypy in strict mode | Default mode | The default skips functions without type hints |
| pytest with `--import-mode=importlib` | Default import mode | Test files with the same name in different projects don't clash |
| CI runs `uv sync --locked` and all checks on every push | Checks only on the laptop | A fresh machine catches missing files and an outdated lock file |

More detail in [notes.md](./notes.md).

## Experiment

**Question:** Does the setup give the same result in an existing environment and in a fresh one?

**Method:** Ran the four checks on the work laptop (existing environment), on a second laptop after a fresh clone, and in CI. Added an unused import on a test branch to check that CI fails.

**Results:**

| Environment | Result |
| :--- | :--- |
| Work laptop (existing) | All checks passed |
| Second laptop (fresh clone) | uv was not installed; uv first used the system Python 3.14.3 instead of the managed 3.14.10; three files were missing from Git |
| CI (fresh Linux machine) | All checks passed after the fixes |
| CI with an unused import | Failed at the lint step, as intended |

**Conclusion:**

- `uv.lock` pins the packages, but not the Python build. `python-preference = "only-managed"` fixes that.
- A fresh clone finds files that were never committed. Without it, the project only works on one laptop.
- CI fails on a real mistake and passes on clean code.

## Real-world relevance

- **Onboarding:** a new developer runs `uv sync` and gets the exact same setup.
- **"Works on my machine":** the lock file, the managed Python and CI make the result the same everywhere.
- **Safety net:** every push is checked automatically before anyone else depends on it.
- **Not covered:** Docker images, pre-commit hooks, release and deployment.

## Run

From the repository root:

```powershell
uv sync
uv run ruff check
uv run ruff format --check
uv run mypy
uv run pytest
```

CI runs the same checks on every push: [.github/workflows/ci.yml](../../.github/workflows/ci.yml).

## Learning roadmap

### 1. Establish the environment

- [x] Virtual environments, dependency locking and package layout. Choose a Python version, set up uv and commit the lock file.

### 2. Define the quality checks

- [x] Configure Ruff, mypy and pytest. Write a small typed module, then break each check on purpose to see what it catches.

### 3. Create the project template

- [x] Set up the uv workspace and `src/` and `tests/` layout, and write the project template.

### 4. Automate and verify

- [x] Run the checks in CI with locked dependencies, and verify from a fresh clone.

## Definition of done

- [x] A fresh clone installs and passes all checks.
- [x] A deliberate mistake fails the intended check.
- [x] Ruff, mypy and pytest checks pass.
- [x] CI runs the same checks on every push.
- [x] Decisions and trade-offs are documented.
- [x] The setup can be explained without notes.
