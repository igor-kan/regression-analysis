# Contributing to *Regression Analysis*

Contributions—from typo fixes and errata reports to new worked examples,
exercises, and chapters—are warmly welcomed.

## Licensing Agreement

By submitting a pull request, you agree that:
- Prose, equations, figures, and exercises are licensed under **CC BY-SA 4.0** (`LICENSE-CONTENT`).
- Code blocks, verification scripts, and workflows are licensed under **MIT** (`LICENSE`).

## Workflow

1. Fork or create a topic branch from `main` (e.g. `fix/ch1-sign-error` or `feat/ch2-hamiltonian`).
2. Follow all authoring conventions in [`docs/AUTHORING.md`](docs/AUTHORING.md).
3. Run the local quality gates before pushing:
   ```bash
   python scripts/check_chapters.py
   python scripts/check_bib.py
   codespell --ignore-words=.codespell-ignore --skip=".git,_book,_extensions,.quarto,*.pdf,*.png,*.svg,.venv"
   quarto render
   ```
4. Open a pull request and complete every item in the **Review Checklist**.
5. Chapters marked `status: verified` require review from the subject-matter owner in [`.github/CODEOWNERS`](.github/CODEOWNERS).

## Reporting Errata or Requesting Content

- Found an error? Open an [Errata Report](https://github.com/igor-kan/regression-analysis/issues/new?template=errata.yml).
- Want to suggest a topic? Open a [Content Request](https://github.com/igor-kan/regression-analysis/issues/new?template=content_request.yml).
