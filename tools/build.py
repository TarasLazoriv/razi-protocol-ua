"""Validate Ukrainian locale files and package an installable Factorio mod."""

import argparse
import json
import re
from pathlib import Path
from tempfile import TemporaryDirectory
from zipfile import ZIP_DEFLATED, ZipFile, ZipInfo


ROOT = Path(__file__).resolve().parents[1]
REQUIRED_FILES = ("info.json", "data-final-fixes.lua", "changelog.txt", "thumbnail.png", "LICENSE")


def check_locales(paths):
    origins = {}
    for path in paths:
        section = ""
        for number, line in enumerate(path.read_text(encoding="utf-8-sig").split("\n"), 1):
            line = line.strip()
            if not line or line.startswith(("#", ";")):
                continue
            header = re.fullmatch(r"\[([^\]=]+)\]", line)
            if header:
                section = header[1]
                continue
            key, separator, value = line.partition("=")
            location = f"{path.relative_to(ROOT)}:{number}"
            if not separator or not key.strip() or not value.strip():
                raise ValueError(f"Invalid locale entry at {location}")
            pair = (section, key.strip())
            if pair in origins:
                raise ValueError(f"Duplicate {pair} at {location} and {origins[pair]}")
            origins[pair] = location
    if not origins:
        raise ValueError("No Ukrainian locale entries found")
    return len(origins)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--tag", help="Require the release tag to match the manifest")
    parser.add_argument("--output-dir", type=Path, default=ROOT / "dist")
    args = parser.parse_args()
    manifest = json.loads((ROOT / "info.json").read_text(encoding="utf-8"))
    version = manifest["version"]
    if not re.fullmatch(r"\d+\.\d+\.\d+", version):
        parser.error("The Factorio version must contain three numeric components")
    if args.tag is not None and args.tag != f"v{version}":
        parser.error(f"Expected tag v{version}, received {args.tag}")
    name = manifest["name"]
    if not re.fullmatch(r"[A-Za-z0-9_-]+", name):
        parser.error("Invalid mod ID")
    prefix = f"{name}_{version}"
    locales = sorted((ROOT / "locale" / "uk").glob("*.cfg"))
    count = check_locales(locales)
    files = [ROOT / filename for filename in REQUIRED_FILES] + locales
    args.output_dir.mkdir(parents=True, exist_ok=True)
    target = args.output_dir / f"{prefix}.zip"
    with TemporaryDirectory(dir=args.output_dir) as temp:
        staged = Path(temp) / target.name
        with ZipFile(staged, "w") as archive:
            for path in files:
                member = ZipInfo(f"{prefix}/{path.relative_to(ROOT).as_posix()}")
                member.create_system = 3
                member.external_attr = 0o100644 << 16
                archive.writestr(member, path.read_bytes(), ZIP_DEFLATED, compresslevel=9)
        staged.replace(target)
    print(f"{target.name}: {len(locales)} CFG files, {count} locale entries")


if __name__ == "__main__":
    main()
