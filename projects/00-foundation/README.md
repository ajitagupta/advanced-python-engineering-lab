# M00: Engineering Foundation

[← Lab overview](../../README.md) · [Study timeline](../../TIMELINE.md)

## Product brief

**Problem:** Make every project easy to reproduce, test and understand from a fresh clone.

**Target user:** A developer joining the lab who needs predictable tooling and a clear quality standard.

**Outcome:** A shared Python environment, automated checks and a reusable project template.

**Scope:** One root environment, one lockfile, Ruff, mypy, pytest and CI. No deployment infrastructure.

## System design

Root pyproject.toml and uv.lock → project source and tests → local checks → GitHub Actions.

Before implementation, sketch the component boundaries, input/output contracts and expected failure behavior. Record at least one alternative and why the selected design is appropriate.

## Learning roadmap

### 1. Establish the environment

- [ ] Review virtual environments, imports, package layout and dependency locking. Choose one supported Python version; initialize uv and commit the lockfile.

### 2. Define the quality contract

- [ ] Configure Ruff, mypy and pytest. Write a tiny typed module and deliberately introduce lint, type and test failures to understand each check.

### 3. Create the project template

- [ ] Add src/, tests/, examples/ and benchmarks/ conventions; document how each project is imported and tested. Write a lightweight decision-record template.

### 4. Automate and verify

- [ ] Configure CI to install locked dependencies and run checks. Verify from a clean checkout; document setup and troubleshooting.

## Engineering experiment

Run the same checks in a fresh environment and the existing environment. Verify that dependency installation is reproducible and that each deliberate failure is detected.

Record the environment, workload, baseline, measurement method, repeated results and limitations. A negative result is valid if the comparison is fair.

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

## Definition of done

- [ ] Intended user outcome is demonstrated with sample input and output.
- [ ] An intentionally broken fixture fails the intended check; all real checks pass; a fresh clone can install and run tests.
- [ ] Ruff, mypy and pytest checks pass.
- [ ] Benchmark script and results are reproducible.
- [ ] README includes actual run commands once implemented.
- [ ] Product decisions, architecture choices and trade-offs are documented.
- [ ] Key code paths can be explained independently.

## Reflection questions

- Why lock dependencies rather than specify only minimum versions?
- What can static typing catch that runtime tests cannot, and vice versa?
- When should tooling be shared versus project-specific?

## Evidence of learning

Keep implementation, tests, examples, benchmarks and a concise decision log in this folder. Use AI-assisted development to investigate alternatives, not to bypass independent reasoning.
