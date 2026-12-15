"""Build the installable Autodesk Fusion add-in ZIP from a checkout."""

import json
import re
from hashlib import sha256
from pathlib import Path
from zipfile import ZIP_DEFLATED, ZipFile


ROOT = Path(__file__).resolve().parents[1]
ADDIN = "Batch3DPrint"
FILES = (f"{ADDIN}.py", f"{ADDIN}.manifest", "config.json", "LICENSE.txt")
FOLDERS = ("batch3dprint_addin", "lang", "resources")


def main():
    manifest = json.loads((ROOT / f"{ADDIN}.manifest").read_text(encoding="utf-8"))
    version = manifest["version"]
    if not re.fullmatch(r"[0-9]+\.[0-9]+\.[0-9]+", version):
        raise SystemExit("Set the manifest version to a stable X.Y.Z before packaging.")
    if not manifest.get("id"):
        raise SystemExit("The Fusion manifest must contain a stable add-in ID.")

    files = [ROOT / name for name in FILES]
    for folder in FOLDERS:
        directory = ROOT / folder
        if not directory.is_dir():
            raise SystemExit(f"Missing package directory: {directory}")
        files.extend(
            path for path in directory.rglob("*")
            if path.is_file() and "__pycache__" not in path.parts and path.suffix != ".pyc"
            and not any(part.startswith(".") for part in path.relative_to(directory).parts)
        )

    output = ROOT / "dist"
    output.mkdir(exist_ok=True)
    package = output / f"{ADDIN}-{version}.zip"
    with ZipFile(package, "w", ZIP_DEFLATED) as archive:
        for path in sorted(files):
            archive.write(path, Path(ADDIN) / path.relative_to(ROOT))

    checksum = sha256(package.read_bytes()).hexdigest()
    package.with_suffix(".zip.sha256").write_text(f"{checksum}  {package.name}\n", encoding="ascii")
    print(package.name)


if __name__ == "__main__":
    main()
