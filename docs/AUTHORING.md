# Authoring Guide

This guide defines the conventions and quality gates enforced across every
chapter in this textbook.

## 1. Chapter Front Matter & Status Lifecycle

Every `.qmd` chapter listed in `_quarto.yml` must declare `status` in its YAML
front matter:

```yaml
---
engine: jupyter
status: draft # draft | reviewed | verified
---
```

- `draft`: Initial writing, derivations, and executable examples in progress.
- `reviewed`: Peer-checked for clarity, alt text, citations, and code assertions.
- `verified`: Approved by a human subject-matter reviewer listed in `.github/CODEOWNERS`, with zero `[NEEDS SOURCE]` markers remaining.

## 2. Theorems, Proofs, Examples, and Cross-References

Use Quarto's native cross-referenceable theorem/proof/example blocks:

- Theorems: `::: {#thm-label}` ... `:::` (referenced via `@thm-label`)
- Proofs: `::: {.proof}` ... `:::`
- Worked Examples: `::: {#exm-label}` ... `:::` (referenced via `@exm-label`)
- Equations: `$$ ... $$ {#eq-label}` (referenced via `@eq-label`)
- Figures: `#| label: fig-label` and `#| fig-cap: "..."` (referenced via `@fig-label`)

## 3. Exercises (Hint and Hidden Solution)

Every exercise must provide a collapsible hint and collapsible hidden solution
using Quarto callouts so readers can attempt the problem before revealing steps:

```markdown
::: {#exr-label}
## Exercise Title
Problem statement...

::: {.callout-note collapse="true" title="Hint"}
Guiding hint without giving away the answer.
:::

::: {.callout-tip collapse="true" title="Solution"}
Full step-by-step derivation and verification.
:::
:::
```

## 4. Reproducible Numbers, Units, and Symbolic Verification

- Never hardcode computed numbers in prose when they can be computed in code.
- Assert numerical outcomes against analytical or reference values (`assert ...`).
- Verify dimensional consistency and unit conversions with `pint`.
- Verify symbolic derivations with `sympy` wherever feasible.
- Execution caching/freezing is disabled (`execute: freeze: false` in `_quarto.yml`). Do not commit `_freeze/`, `_book/`, or `.quarto/`.

## 5. Interactive Widgets & Static PDF Fallbacks

Wrap browser-only interactive elements (`{pyodide}`, `{webr}`, `<iframe>`) in
`.content-visible when-format="html"`, and always provide a matching static
figure and caption under `.content-visible when-format="pdf"`:

```markdown
::: {.content-visible when-format="html"}
```{pyodide}
# Interactive browser code
```
:::

::: {.content-visible when-format="pdf"}
![Descriptive caption](path/to/static-figure.png){fig-alt="Detailed alt text."}
:::
```

## 6. Figures & Accessibility (Alt Text)

- Every figure (static image or matplotlib output) must include descriptive alt
  text via `#| fig-alt: "..."` or `{fig-alt="..."}` / `![alt](...)`.
- Alt text should state the plot type, axes/quantities, and key physical or
  statistical takeaway (not just repeat the caption).
- CI runs `pa11y` (axe WCAG 2.0 AA) over every rendered HTML page.

## 7. Citations & `[NEEDS SOURCE]`

- Store all bibliography entries in `references.bib` with a valid `doi`.
- CI checks every DOI against Crossref (`scripts/check_bib.py`) and verifies the
  entry title matches Crossref.
- Never invent citations, DOIs, or quotations. Mark any claim awaiting a
  citation explicitly with `[NEEDS SOURCE]`. Chapters cannot reach
  `status: verified` while any `[NEEDS SOURCE]` marker remains.

## 8. Releases, Zenodo DOI, and Errata

- Public errata are tracked in `errata.qmd` and via the Errata GitHub Issue
  template.
- Semantic version tags (`vX.Y.Z`) trigger `.github/workflows/release.yml` to
  publish the compiled PDF artifact; enable Zenodo's GitHub integration for the
  repository to mint a permanent archival DOI on each tagged release.
