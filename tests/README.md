# Tests

Offline checks for niw-guru. They don't need the `claude` CLI or the network, so they run fast
and are safe in CI.

Python 3 and standard Unix utilities are required. ShellCheck, Poppler, and an HTML-to-PDF
renderer enable additional checks; their absence is reported as a skip.

```bash
tests/run-tests.sh
```

## What it covers

- **Shell syntax** — `bash -n` on the launcher, `setup.sh`, and every helper script; `shellcheck`
  too if it's installed.
- **Skill frontmatter** — the two authored skills have valid `name:` / `description:` headers.
- **`settings.json`** — parses as valid JSON.
- **Launcher behavior** — `-h` exits 0, a missing `-s` exits 2, `--dry-run` exits 0.
- **Isolated contracts** — dry-run works without Claude and never invokes an available Claude
  command; missing/empty sources are rejected; actual runs require Claude and propagate its
  failure status. Tests use temporary synthetic evidence and a fake Claude executable on a
  controlled PATH, so no credentials, real model calls, or personal documents are used.
- **Quote matching logic** — deterministic mocked PDF extraction checks full matches and
  unrelated quotes independently of installed PDF tools. This does not test real PDF parsing.
- **`pdf-locate-quote.sh` guards** — non-PDF and missing-file inputs return `not-a-pdf` (no
  fabricated page numbers).
- **Render + locate round-trip** — renders the local `fixtures/locator.html` to PDF with a
  headless browser (via a `file://` URL, so it's offline) and confirms the locator finds the
  known phrase. Skipped automatically if no renderer is available.

Skips never fail the suite; only real failures return a non-zero exit code.

## Completion and PDF regressions

All previously recorded expected failures now have passing regression coverage. The launcher
requires non-whitespace content in five Markdown outputs, including the intermediate profile,
and at least one nonempty direct PDF/TXT download. Linked outputs do not count. A PDF header
check rejects obvious non-PDF downloads; this does not certify PDF integrity, factual accuracy,
source authority, or legal quality. Claude's nonzero status is preserved even with complete files.

`test_pdf_integration.py` generates a synthetic two-page PDF with no extra Python dependencies
and exercises real Poppler extraction: page numbering, line wrapping, normalization, altered
endings, partial words, cross-page nonmatches, and malformed PDFs. Poppler is required; otherwise
this integration test explicitly skips. No real case data or model calls are involved.

## Not covered here

A full end-to-end run uses the `claude` CLI plus live web research and downloads, so it isn't part
of the automated suite. Exercise it manually against the synthetic example:

```bash
./bin/niw-guru -s ./examples/sample-run/input -o /tmp/niw-smoke --yes
```
