from __future__ import annotations

import json
from pathlib import Path

import pandas as pd


def main() -> None:
    # תמיד יחסית לקובץ הזה (לא תלוי מאיפה אתה מריץ)
    BASE_DIR = Path(__file__).resolve().parent
    RAW_DIR = BASE_DIR / "data" / "raw"
    OUT_DIR = BASE_DIR / "data" / "processed"
    OUT_DIR.mkdir(parents=True, exist_ok=True)

    # למצוא את קובץ ה-raw האחרון
    files = sorted(RAW_DIR.glob("carts_*.json"))
    if not files:
        raise FileNotFoundError(
            f"No raw files found in {RAW_DIR}\n"
            f"Expected: carts_YYYYMMDDTHHMMSSZ.json\n"
            f"Tip: run your extract script first to create data/raw/carts_*.json"
        )
    raw_path = files[-1]

    payload = json.loads(raw_path.read_text(encoding="utf-8"))
    carts = payload.get("carts", [])
    if not isinstance(carts, list):
        raise ValueError("Unexpected JSON: payload['carts'] is not a list")

    carts_rows: list[dict] = []
    items_rows: list[dict] = []

    for c in carts:
        cart_id = c.get("id")

        carts_rows.append(
            {
                "cart_id": cart_id,
                "user_id": c.get("userId"),
                "total_products": c.get("totalProducts"),
                "total_quantity": c.get("totalQuantity"),
                "total": c.get("total"),
                "discounted_total": c.get("discountedTotal"),
            }
        )

        for p in c.get("products", []) or []:
            items_rows.append(
                {
                    "cart_id": cart_id,  # FK לעגלה
                    "product_id": p.get("id"),
                    "title": p.get("title"),
                    "price": p.get("price"),
                    "quantity": p.get("quantity"),
                    "line_total": p.get("total"),
                    "discount_percentage": p.get("discountPercentage"),
                    "discounted_price": p.get("discountedPrice"),
                }
            )

    df_carts = pd.DataFrame(carts_rows)
    df_items = pd.DataFrame(items_rows)

    carts_out = OUT_DIR / "stg_carts.csv"
    items_out = OUT_DIR / "stg_cart_items.csv"

    df_carts.to_csv(carts_out, index=False, encoding="utf-8")
    df_items.to_csv(items_out, index=False, encoding="utf-8")

    print(f"✅ Raw used:  {raw_path}")
    print(f"✅ Wrote:     {carts_out} (rows={len(df_carts)})")
    print(f"✅ Wrote:     {items_out} (rows={len(df_items)})")


if __name__ == "__main__":
    main()
