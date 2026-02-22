from __future__ import annotations

import subprocess
import sys
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent

EXTRACT = BASE_DIR / "main.py"
TRANSFORM = BASE_DIR / "scripts_transform_carts.py"
LOAD = BASE_DIR / "load_to_postgres.py"


def run_step(label: str, path: Path) -> None:
    print(f"\n=== {label} ===")
    print(f"Running: {path.name}")
    if not path.exists():
        raise FileNotFoundError(f"Missing file: {path}")

    # הגנה מפני רקורסיה בטעות
    if path.resolve() == Path(__file__).resolve():
        raise RuntimeError("Misconfig: a step points to run_pipeline.py (infinite loop)")

    r = subprocess.run([sys.executable, str(path)], cwd=str(BASE_DIR))
    if r.returncode != 0:
        raise RuntimeError(f"Step failed: {label} (exit code {r.returncode})")


def main() -> None:
    run_step("EXTRACT", EXTRACT)
    run_step("TRANSFORM", TRANSFORM)
    run_step("LOAD", LOAD)
    print("\n✅ Pipeline finished.")


if __name__ == "__main__":
    main()