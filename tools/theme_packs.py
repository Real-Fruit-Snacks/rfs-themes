"""Build offline gallery downloads from the public manifest, never a directory walk."""
from __future__ import annotations

import io
import re
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
OUTPUT = ROOT / "docs" / "assets" / "packs"


def package_files(app: dict) -> dict[str, bytes]:
    """Preserve installation paths, the guide and its illustrations."""
    folder = f"apps/{app['slug']}"
    names = {f"{folder}/README.md", f"{folder}/themes.json"}
    for variant in app["variants"]:
        names.update((variant["file"], f"{folder}/previews/{variant['id']}.svg"))
    for entry in app["files"]:
        item = entry["path"]
        if (ROOT / item).is_dir():
            # PrivacyNotes groups three icon variants under each option.
            if not item.startswith("apps/privacynotes/icons/"):
                raise ValueError(f"Expected a file in the gallery manifest: {item}")
            names.update(f"{item}/{variant['id']}.svg" for variant in app["variants"])
        else:
            names.add(item)

    files = {"LICENSE": (ROOT / "LICENSE").read_bytes()}
    for name in sorted(names):
        path = ROOT / name
        if (not name.startswith(folder + "/") or ".." in path.parts
                or not path.resolve().is_relative_to(ROOT / folder)
                or path.name.lower() in {"agents.md", "agents.override.md"}):
            raise ValueError(f"Invalid download entry: {name}")
        data = path.read_bytes()
        if name.endswith("/README.md"):
            # Cross-app references must still work with a single app extracted.
            data = re.sub(rb"\]\(\.\./(bat|delta)/README\.md\)",
                          rb"](https://github.com/Real-Fruit-Snacks/rfs-themes/tree/main/apps/\1)", data)
            if b"../../brand/rfs.tokens.json" in data:
                files["brand/rfs.tokens.json"] = (ROOT / "brand/rfs.tokens.json").read_bytes()
        files[name] = data
    return files


def build_pack(app: dict) -> bytes:
    """Fixed metadata and stored entries give equal output across zlib versions."""
    result = io.BytesIO()
    with zipfile.ZipFile(result, "w") as archive:
        for name, data in sorted(package_files(app).items()):
            entry = zipfile.ZipInfo(name, (1980, 1, 1, 0, 0, 0))
            entry.create_system = 3
            entry.external_attr = 0o100644 << 16
            archive.writestr(entry, data)
    return result.getvalue()


def write_packs(apps: list[dict]) -> None:
    OUTPUT.mkdir(parents=True, exist_ok=True)
    for app in apps:
        name = f"rfs-{app['slug']}.zip"
        data = build_pack(app)
        (OUTPUT / name).write_bytes(data)
        app["download"] = {"path": f"assets/packs/{name}", "bytes": len(data)}
