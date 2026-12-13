# Regression Analysis

An open-source textbook on **Regression Analysis** for **senior undergraduate statistics and data science students**, authored in [Quarto](https://quarto.org/) with executable Python verification, interactive browser exercises (`quarto-live`), and automated HTML + PDF builds.

- **Online Book:** https://igor-kan.github.io/regression-analysis/
- **Repository:** https://github.com/igor-kan/regression-analysis
- **Public Errata:** [`errata.qmd`](errata.qmd) · [Report an Error](https://github.com/igor-kan/regression-analysis/issues/new?template=errata.yml)
- **Archival DOI (Zenodo):** Pending first tagged release (`v0.1.0`) — metadata configured in [`.zenodo.json`](.zenodo.json) and [`CITATION.cff`](CITATION.cff).

## Licenses

- **Text, derivations, figures, and exercises:** [CC BY-SA 4.0](LICENSE-CONTENT)
- **Executable code, scripts, and build tooling:** [MIT License](LICENSE)

## Local Build & Quality Gates

```bash
pip install -r requirements.txt
quarto add r-wasm/quarto-live --no-prompt  # already vendored in _extensions/
python scripts/check_chapters.py
python scripts/check_bib.py
codespell --ignore-words=.codespell-ignore --skip=".git,_book,_extensions,.quarto,*.pdf,*.png,*.svg,.venv"
quarto render
```

See [`CONTRIBUTING.md`](CONTRIBUTING.md) and [`docs/AUTHORING.md`](docs/AUTHORING.md) for conventions, review checklists, and chapter verification workflow.
