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

![Status](https://img.shields.io/badge/Status-Completed_December_2026-16A34A?style=flat-square)

</div>

## 🎯 From breadth to depth

After building a full-stack foundation earlier in 2026, this lab goes deeper into Python: five small, practical projects, each focused on one core engineering topic, most of them with one measured experiment. The lab ran in December 2026.

The goal is to strengthen my core software engineering skills before moving to AI-focused work in 2027. Most AI features still depend on this kind of code: reading and checking data, calling other services, handling failures and testing the results.

## 🧭 Four pillars

| Pillar | Focus |
| :--- | :--- |
| **Technical depth** | Typing, data structures, algorithms, concurrency, testing and measuring performance |
| **Product sense** | Solve meaningful problems, understand users and prioritise value |
| **System design** | Design clear interfaces, modular architecture and resilient systems |
| **Engineering judgment** | Evaluate alternatives, measure trade-offs and avoid unnecessary complexity |

## 🛠️ Project roadmap

| | Project | What it does | What I learned |
| :---: | :--- | :--- | :--- |
| ✓ M00 | Engineering Foundation | The shared setup for all projects: one command installs everything, and the same checks run on every change | Reproducible tooling, quality checks and CI |
| ✓ M01 | Expense Analytics Engine | Turns a bank export (CSV file) into spending totals per month and per category, and lists the rows it couldn't use | Type safety, data structures and numerical correctness |
| ✓ M02 | PDF Processing Engine | Extracts the text of every page in a folder of PDFs into one file, without loading everything into memory | Generators, file streams and memory efficiency |
| ✓ M03 | Concurrent Web Scraper | Collects race results from many web pages at the same time, without sending too many requests at once | Async I/O, bounded concurrency and failure handling |
| ✓ M04 | Task Scheduling API | A web service for tasks that depend on each other: it always hands out the most urgent task that is ready to start | Dependency graphs, priority queues and transactions |
| ✓ M05 | Triathlon Reporting Engine | Turns swim, bike and run training logs into a weekly report with totals and pace | Data pipelines, extensible design and automated reporting |

## 📈 Progress

| Milestone | Done | Time spent |
| :--- | :--- | ---: |
| M00: Foundation | Dec 9, 2026 | about 2 h |
| M01: Expense Analytics | Dec 10–11, 2026 | about 3.5 h |
| M02: PDF Processing | Dec 12, 2026 | about 2 h |
| M03: Concurrent Scraper | Dec 13, 2026 | about 3 h |
| M04: Task Scheduler | Dec 14, 2026 | about 2.5 h |
| M05: Triathlon Reporting | Dec 14, 2026 | about 1 h |

## 🤖 Working with AI

This lab is built with an AI assistant. How it is used:

- **Decisions are mine.** Scope, product decisions and trade-offs are mine. The assistant suggests options and explains their consequences.
- **M00–M02:** the assistant explained the concepts and wrote most of the code. I made the decisions, ran and reviewed the code, and checked my understanding before marking a project as done.
- **From M03 on:** I write the core functions myself, with hints when I'm stuck. The assistant writes supporting code, such as test servers and benchmarks, and reviews my code.
- **The same standard for all code:** everything passes Ruff, mypy (strict) and pytest, locally and in CI, and every experiment can be reproduced with one command.

---

<div align="center">

**Think like a product engineer. Design like a systems engineer. Build like a software engineer.**

</div>
