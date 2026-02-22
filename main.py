from __future__ import annotations

import json
from datetime import datetime, timezone
from pathlib import Path

import requests

URL = "https://dummyjson.com/carts?limit=100"

# 🔹 תמיד יחסית לקובץ עצמו
BASE_DIR = Path(__file__).resolve().parent
RAW_DIR = BASE_DIR / "data" / "raw"


def main() -> None:
    RAW_DIR.mkdir(parents=True, exist_ok=True)

    resp = requests.get(URL, timeout=30)
    resp.raise_for_status()
    payload = resp.json()

    ts = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%SZ")
    out_path = RAW_DIR / f"carts_{ts}.json"

    out_path.write_text(
        json.dumps(payload, ensure_ascii=False, indent=2),
        encoding="utf-8",
    )

    print(f"Saved: {out_path}  (carts={len(payload.get('carts', []))})")


if __name__ == "__main__":
    main()
