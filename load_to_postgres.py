from pathlib import Path
import pandas as pd
from sqlalchemy import create_engine, text

# ==========================
# הגדרות חיבור ל-Postgres
# ==========================
DB_URL = "postgresql://postgres:postgres@127.0.0.1:5432/postgres"

# ==========================
# נתיבים לקבצי CSV
# ==========================
BASE_DIR = Path(__file__).resolve().parent
PROCESSED_DIR = BASE_DIR / "data" / "processed"

CARTS_CSV = PROCESSED_DIR / "stg_carts.csv"
ITEMS_CSV = PROCESSED_DIR / "stg_cart_items.csv"


def main():

    if not CARTS_CSV.exists() or not ITEMS_CSV.exists():
        raise FileNotFoundError("Run transform script first to generate CSV files.")

    df_carts = pd.read_csv(CARTS_CSV)
    df_items = pd.read_csv(ITEMS_CSV)

    engine = create_engine(DB_URL)

    with engine.begin() as conn:

        # מחיקה מלאה (יותר פשוט מ-TRUNCATE + FK)
        conn.execute(text("DROP TABLE IF EXISTS stg_cart_items;"))
        conn.execute(text("DROP TABLE IF EXISTS stg_carts;"))

        # יצירת טבלאות מחדש
        conn.execute(text("""
        CREATE TABLE stg_carts (
            cart_id INTEGER PRIMARY KEY,
            user_id INTEGER,
            total_products INTEGER,
            total_quantity INTEGER,
            total NUMERIC,
            discounted_total NUMERIC
        );
        """))

        conn.execute(text("""
        CREATE TABLE stg_cart_items (
            cart_id INTEGER NOT NULL,
            product_id INTEGER NOT NULL,
            title TEXT,
            price NUMERIC,
            quantity INTEGER,
            line_total NUMERIC,
            discount_percentage NUMERIC,
            discounted_price NUMERIC,
            PRIMARY KEY (cart_id, product_id),
            FOREIGN KEY (cart_id) REFERENCES stg_carts(cart_id)
        );
        """))

        # טעינת נתונים
        df_carts.to_sql("stg_carts", conn, if_exists="append", index=False)
        df_items.to_sql("stg_cart_items", conn, if_exists="append", index=False)

    print("===================================")
    print(f"Loaded stg_carts: {len(df_carts)} rows")
    print(f"Loaded stg_cart_items: {len(df_items)} rows")
    print("===================================")


if __name__ == "__main__":
    main()