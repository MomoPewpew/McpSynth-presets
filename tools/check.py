"""Check every preset (validate, render, sanity limits) and optionally write index.json.

    python tools/check.py            # check only (CI on pull requests)
    python tools/check.py --index    # check, then write index.json (CI on main)
"""
from __future__ import annotations

import hashlib
import json
import os
import subprocess
import sys
import tempfile
from pathlib import Path

import numpy as np

from mcpsynth import engine
from mcpsynth.notes import resolve_notes
from mcpsynth.schema import Patch

ROOT = Path(__file__).resolve().parent.parent
CATEGORIES = ["pads", "bass", "leads", "keys", "plucks", "arps", "bells", "fx", "drums", "other"]
MAX_UNISON_PER_NOTE = 32  # oscillators x unison voices: keeps a preset playable on modest machines


def author(path: Path) -> str:
    r = subprocess.run(["git", "log", "--diff-filter=A", "--format=%an", "--", str(path)], cwd=ROOT,
                       capture_output=True, text=True)
    names = r.stdout.split("\n")
    return names[-2] if len(names) > 1 else ""


def check(path: Path, names: dict) -> list[str]:
    rel = path.relative_to(ROOT / "presets").as_posix()
    errs = []
    if rel.count("/") != 1 or rel.split("/")[0] not in CATEGORIES:
        return [f"{rel}: put presets in presets/<category>/ with category one of {', '.join(CATEGORIES)}"]
    try:
        p = Patch.model_validate(json.loads(path.read_text()))
    except Exception as e:  # noqa: BLE001
        return [f"{rel}: invalid patch: {e}"]
    if not p.name or p.name == "untitled":
        errs.append(f"{rel}: give it a name")
    if len(p.description) < 10:
        errs.append(f"{rel}: describe it in a sentence (description)")
    if not p.tags:
        errs.append(f"{rel}: add a few tags")
    if p.name.lower() in names:
        errs.append(f"{rel}: the name {p.name!r} is taken by {names[p.name.lower()]}")
    names[p.name.lower()] = rel
    load = sum(getattr(o, "unison", None).voices if getattr(o, "unison", None) else 1 for o in p.oscillators)
    if load > MAX_UNISON_PER_NOTE:
        errs.append(f"{rel}: {load} oscillator voices per note (max {MAX_UNISON_PER_NOTE}): lower unison")
    rust = os.environ.get("MCPSYNTH_RENDER")  # the plugin's engine (mcpsynth-render): it must load the file as written
    if rust:
        with tempfile.TemporaryDirectory() as d:
            (Path(d) / "n.json").write_text('[{"note": 60, "start": 0, "dur": 0.3, "vel": 0.8}]')
            r = subprocess.run([rust, str(path), str(Path(d) / "n.json"), str(Path(d) / "o.wav"), "0.5"], capture_output=True, text=True)
            if r.returncode:
                errs.append(f"{rel}: the plugin can't load it: {(r.stderr or r.stdout).strip()[-300:]}")
    preview = "single" if p.arp is None else "chord"
    x = engine.render(p, resolve_notes(preview, None))
    peak = float(np.max(np.abs(x)))
    if peak < 10 ** (-50 / 20):
        errs.append(f"{rel}: silent on a test note")
    if peak > 1.0:
        errs.append(f"{rel}: clips (peak {20 * np.log10(peak):+.1f} dBFS): lower master.level_db")
    return errs


def main() -> int:
    files = sorted((ROOT / "presets").rglob("*.json"))
    names: dict = {}
    errs = [e for f in files for e in check(f, names)]
    for e in errs:
        print("ERROR", e)
    if errs:
        return 1
    print(f"{len(files)} presets OK")
    if "--index" in sys.argv:
        out = []
        for f in files:
            d = json.loads(f.read_text())
            rel = f.relative_to(ROOT).as_posix()
            out.append({"path": rel, "category": f.parent.name, "name": d["name"], "description": d.get("description", ""),
                        "tags": d.get("tags", []), "author": author(f), "sha256": hashlib.sha256(f.read_bytes()).hexdigest()})
        (ROOT / "index.json").write_text(json.dumps({"version": 1, "presets": out}, indent=1) + "\n")
    return 0


if __name__ == "__main__":
    sys.exit(main())
