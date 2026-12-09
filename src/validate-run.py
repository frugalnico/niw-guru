"""Check structural run completeness, not factual accuracy or legal quality."""

from pathlib import Path
import sys

REQUIRED = (
    "petitioner_profile.md", "national_importance_quotes.md", "future_endeavors.md",
    "partial_petition_letter_draft.md", "RUN_SUMMARY.md",
)


def nonempty_file(path):
    if path.is_symlink() or not path.is_file():
        return False
    with path.open("rb") as stream:
        return any(chunk.strip() for chunk in iter(lambda: stream.read(65536), b""))


def validate(run):
    errors = []
    if run.is_symlink() or not run.is_dir():
        return ["run directory is missing or is a symlink"]
    for name in REQUIRED:
        try:
            valid = nonempty_file(run / name)
        except OSError:
            valid = False
        if not valid:
            errors.append(name + ": missing, empty, unreadable, or not a regular non-symlink file")
    evidence = run / "federal_documents"
    found = False
    if evidence.is_dir() and not evidence.is_symlink():
        # Only direct downloads count; do not follow directories or linked evidence.
        try:
            for path in evidence.iterdir():
                if path.suffix.lower() not in (".pdf", ".txt") or not nonempty_file(path):
                    continue
                if path.suffix.lower() == ".pdf":
                    with path.open("rb") as stream:
                        if stream.read(5) != b"%PDF-":
                            continue
                found = True
        except OSError:
            errors.append("federal_documents: unable to inspect evidence")
    if not found:
        errors.append("federal_documents: requires a nonempty regular PDF or TXT download")
    return errors


if __name__ == "__main__":
    issues = validate(Path(sys.argv[1]))
    for issue in issues:
        print("niw-guru: incomplete run: " + issue, file=sys.stderr)
    sys.exit(1 if issues else 0)
