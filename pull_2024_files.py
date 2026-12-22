"""One-click local collector for 2024 Clinical/CLFS and Physician files."""

from __future__ import annotations

import json
import shutil
import stat
import zipfile
from datetime import datetime, timezone
from pathlib import Path, PurePosixPath

YEAR = "2024"
ARCHIVE_EXTENSIONS = {".zip"}


def source_roots(project: Path) -> list[tuple[str, Path]]:
    """Find likely source folders in Downloads and beside this script."""
    search_roots = [Path.home() / "Downloads", project]
    found: dict[str, tuple[str, Path]] = {}
    for base in search_roots:
        if not base.is_dir():
            continue
        for path in base.iterdir():
            if not path.is_dir():
                continue
            label = path.name.casefold()
            category = "clinical" if ("clinical" in label or "clfs" in label) else None
            if "physician" in label or label in {"pfrev", "physician_fee_schedule"}:
                category = "physician"
            if category:
                found[str(path.resolve()).casefold()] = (category, path)
        # Also accept a source tree already divided into Clinical and Physician.
        for path in base.iterdir():
            if not path.is_dir():
                continue
            label = path.name.casefold()
            category = "clinical" if label in {"clinical", "clfs"} else "physician" if label == "physician" else None
            if category:
                found[str(path.resolve()).casefold()] = (category, path)
    # Never ingest this program's own prior output as a new source.
    output = (project / "2024_pulled").resolve()
    return [(category, root) for category, root in found.values()
            if root.resolve() != output and output not in root.resolve().parents]


def is_2024_file(path: Path, root: Path) -> bool:
    text = "/".join((root.name, *path.relative_to(root).parts)).casefold()
    return YEAR in text or ("physician" in text and any(x in text for x in ("pfrev26", "pf26")))


def safe_target(root: Path, member: str) -> Path | None:
    rel = PurePosixPath(member.replace("\\", "/"))
    if rel.is_absolute() or ".." in rel.parts or not rel.parts:
        return None
    target = root.joinpath(*rel.parts)
    try:
        target.resolve().relative_to(root.resolve())
    except ValueError:
        return None
    return target


def extract_archive(archive_path: Path, destination: Path, extracted: list[str]) -> None:
    """Safely extract ZIPs and recursively unpack ZIP files inside them."""
    destination.mkdir(parents=True, exist_ok=True)
    with zipfile.ZipFile(archive_path) as archive:
        for item in archive.infolist():
            target = safe_target(destination, item.filename)
            if target is None or stat.S_ISLNK(item.external_attr >> 16):
                continue
            if item.is_dir():
                target.mkdir(parents=True, exist_ok=True)
                continue
            target.parent.mkdir(parents=True, exist_ok=True)
            with archive.open(item) as source, target.open("wb") as output:
                shutil.copyfileobj(source, output)
            extracted.append(str(target))
            if target.suffix.casefold() in ARCHIVE_EXTENSIONS:
                nested = target.with_name(target.stem + "_unzipped")
                try:
                    extract_archive(target, nested, extracted)
                except (OSError, zipfile.BadZipFile):
                    pass


def main() -> int:
    project = Path(__file__).resolve().parent
    output = project / "2024_pulled"
    roots = source_roots(project)
    if not roots:
        print("No Clinical/CLFS or Physician source folders found.")
        print("Create Clinical and Physician folders in Downloads, then run this again.")
        return 1

    copied: list[str] = []
    extracted: list[str] = []
    warnings: list[str] = []
    output.mkdir(parents=True, exist_ok=True)
    for category, root in roots:
        for source in root.rglob("*"):
            if not source.is_file() or output in source.resolve().parents:
                continue
            if not is_2024_file(source, root):
                continue
            relative = source.relative_to(root)
            target = output / category / root.name / relative
            target.parent.mkdir(parents=True, exist_ok=True)
            try:
                shutil.copy2(source, target)
                copied.append(str(target))
                if target.suffix.casefold() in ARCHIVE_EXTENSIONS:
                    extract_archive(target, target.with_name(target.stem + "_unzipped"), extracted)
            except (OSError, zipfile.BadZipFile, RuntimeError) as exc:
                warnings.append(f"{source}: {exc}")

    report = {
        "time_utc": datetime.now(timezone.utc).isoformat(),
        "sources": [str(root) for _, root in roots],
        "files_copied": copied,
        "archive_entries_extracted": extracted,
        "warnings": warnings,
    }
    (output / "pull_report.json").write_text(json.dumps(report, indent=2), encoding="utf-8")
    print(f"Copied {len(copied)} 2024 files; extracted {len(extracted)} archive entries.")
    print(f"Output: {output}")
    if warnings:
        print(f"Warnings: {len(warnings)} (see pull_report.json)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
