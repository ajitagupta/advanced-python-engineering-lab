<div align="center">

<img src="images/python-original.svg" alt="Python logo" width="180" />

# Advanced Python Engineering Lab

**Build smaller. Understand deeper. Engineer better.**

![Python](https://img.shields.io/badge/Python-3776AB?style=for-the-badge&logo=python&logoColor=white)
![uv](https://img.shields.io/badge/uv-47359C?style=for-the-badge&logo=uv&logoColor=white)
![FastAPI](https://img.shields.io/badge/FastAPI-009688?style=for-the-badge&logo=fastapi&logoColor=white)
![pytest](https://img.shields.io/badge/pytest-0A9EDC?style=for-the-badge&logo=pytest&logoColor=white)
![Ruff](https://img.shields.io/badge/Ruff-261230?style=for-the-badge&logo=ruff&logoColor=white)
![mypy](https://img.shields.io/badge/mypy-2A6DB2?style=for-the-badge)
![GitHub Actions](https://img.shields.io/badge/GitHub_Actions-2088FF?style=for-the-badge&logo=githubactions&logoColor=white)

![Status](https://img.shields.io/badge/Status-Winter_2026-1E88E5?style=flat-square)

</div>

## 🎯 From breadth to depth

After building a full-stack engineering foundation in 2026, I'm taking a different approach in 2027: five small, practical Python projects with an emphasis on technical depth, product thinking and sound engineering decisions.

The goal is not to write more code. It's to understand it better.

## 🧭 Four pillars

| Pillar | Focus |
| :--- | :--- |
| **Technical depth** | Python internals, typing, algorithms, concurrency, testing and profiling |
| **Product sense** | Solve meaningful problems, understand users and prioritize value |
| **System design** | Design clear interfaces, modular architecture and resilient systems |
| **Engineering judgment** | Evaluate alternatives, measure trade-offs and avoid unnecessary complexity |

## 🛠️ Project roadmap

| | Project | What I'll learn |
| :---: | :--- | :--- |
| ✓ M00 | Engineering Foundation | Reproducible tooling, quality checks and CI |
| ✓ M01 | Expense Analytics Engine | Type safety, data structures and numerical correctness |
| ⬜ M02 | PDF Processing Engine | Generators, file streams and memory efficiency |
| ⬜ M03 | Concurrent Web Scraper | Async I/O, bounded concurrency and fault tolerance |
| ⬜ M04 | Task Scheduling API | Dependency graphs, priority queues and transactions |
| ⬜ M05 | Triathlon Reporting Engine | Data pipelines, extensible design and automated reporting |

## 📈 Progress

| Milestone | Planned time | Done | Time spent |
| :--- | ---: | :--- | ---: |
| M00: Foundation | 5 h | Dec 9, 2026 | about 2 h |
| M01: Expense Analytics | 14 h | Dec 10-11, 2026 | about 3.5 h |

## 🔬 Engineering lessons

What each finished project taught me that carries over to other work. A line is added when a project is done.

- **M00 Foundation:** reproducible environments. Python and all dependencies are pinned with `uv` and a lock file, and Ruff, mypy (strict) and pytest run locally and in CI, so a fresh clone behaves the same on every machine.
- **M01 Expense analytics:** data integrity at the boundary. Untrusted CSV input is parsed into immutable, typed objects (frozen dataclasses, `Enum`, `Decimal`), rejected rows are reported instead of dropped, and the core logic has no file access. *Experiment:* one scan per group, O(n × g), vs. a single pass with a dictionary, O(n): about 100× faster with 120 groups.

## 📐 How I learn

**Discover → Design → Build → Test → Measure → Improve → Reflect**

Every project begins with a user problem and a simple baseline. Architecture, implementation decisions, tests, benchmarks and retrospectives form the evidence of learning.

A project is complete when it solves its intended problem, handles failures, produces reproducible results and I can independently explain its key design decisions.

AI-assisted development is welcome. Outsourcing engineering judgment is not.

---

<div align="center">

**Think like a product engineer. Design like a systems engineer. Build like a software engineer.**

</div>
