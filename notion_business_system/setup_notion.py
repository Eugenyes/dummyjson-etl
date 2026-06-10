"""
Setup script: creates the full "all-in-one business system" workspace in Notion.

Creates 8 linked databases under a parent page:
  Clients, Projects, Quotes, Work Orders, Tasks, Equipment, Inventory, Portfolio

See SCHEMA.md for the full design (in Hebrew).

Usage:
    pip install notion-client python-dotenv
    cp .env.example .env   # fill in NOTION_TOKEN and NOTION_PARENT_PAGE_ID
    python setup_notion.py

Requirements:
  - A Notion integration token with access to the target page
    (https://www.notion.so/my-integrations)
  - The integration must be shared/connected to the parent page
  - NOTION_PARENT_PAGE_ID: the page under which the 8 databases are created
"""

import os
import sys
import time

from notion_client import Client

try:
    from dotenv import load_dotenv

    load_dotenv()
except ImportError:
    pass

NOTION_TOKEN = os.environ.get("NOTION_TOKEN")
PARENT_PAGE_ID = os.environ.get("NOTION_PARENT_PAGE_ID")

if not NOTION_TOKEN or not PARENT_PAGE_ID:
    sys.exit("Missing NOTION_TOKEN or NOTION_PARENT_PAGE_ID environment variables.")

notion = Client(auth=NOTION_TOKEN)

# Small delay between write calls to stay comfortably under Notion's rate limits.
RATE_LIMIT_DELAY = 0.35


def create_database(title, properties, icon_emoji=None):
    payload = {
        "parent": {"type": "page_id", "page_id": PARENT_PAGE_ID},
        "title": [{"type": "text", "text": {"content": title}}],
        "properties": properties,
    }
    if icon_emoji:
        payload["icon"] = {"type": "emoji", "emoji": icon_emoji}

    db = notion.databases.create(**payload)
    print(f"  + {title} -> {db['id']}")
    time.sleep(RATE_LIMIT_DELAY)
    return db["id"]


def add_dual_relation(source_db_id, source_prop_name, target_db_id, target_prop_name):
    """Adds a two-way relation property `source_prop_name` on the source
    database pointing at the target database, then renames the
    auto-generated synced property on the target database to
    `target_prop_name`."""

    before = set(notion.databases.retrieve(database_id=target_db_id)["properties"].keys())

    notion.databases.update(
        database_id=source_db_id,
        properties={
            source_prop_name: {
                "relation": {
                    "database_id": target_db_id,
                    "type": "dual_property",
                    "dual_property": {},
                }
            }
        },
    )
    time.sleep(RATE_LIMIT_DELAY)

    after = notion.databases.retrieve(database_id=target_db_id)["properties"]
    new_props = set(after.keys()) - before
    if new_props:
        auto_name = new_props.pop()
        if auto_name != target_prop_name:
            notion.databases.update(
                database_id=target_db_id,
                properties={auto_name: {"name": target_prop_name}},
            )
            time.sleep(RATE_LIMIT_DELAY)

    print(f"  + {source_prop_name} ({source_db_id[:8]}) <-> {target_prop_name} ({target_db_id[:8]})")


def add_properties(db_id, properties):
    notion.databases.update(database_id=db_id, properties=properties)
    time.sleep(RATE_LIMIT_DELAY)


# ---------------------------------------------------------------------------
# Pass 1: base properties (no relations yet)
# ---------------------------------------------------------------------------

CLIENTS_PROPS = {
    "שם לקוח": {"title": {}},
    "איש קשר": {"rich_text": {}},
    "טלפון": {"phone_number": {}},
    "אימייל": {"email": {}},
    "כתובת": {"rich_text": {}},
    "סטטוס": {
        "select": {
            "options": [
                {"name": "ליד", "color": "yellow"},
                {"name": "פעיל", "color": "green"},
                {"name": "לא פעיל", "color": "gray"},
            ]
        }
    },
    "מקור הגעה": {
        "select": {
            "options": [
                {"name": "המלצה", "color": "blue"},
                {"name": "אתר אינטרנט", "color": "purple"},
                {"name": "פרסום", "color": "orange"},
                {"name": "אחר", "color": "gray"},
            ]
        }
    },
    "הערות": {"rich_text": {}},
}

PROJECTS_PROPS = {
    "שם פרויקט": {"title": {}},
    "סטטוס": {
        "select": {
            "options": [
                {"name": "תכנון", "color": "gray"},
                {"name": "פעיל", "color": "green"},
                {"name": "בהמתנה", "color": "yellow"},
                {"name": "הושלם", "color": "blue"},
                {"name": "בוטל", "color": "red"},
            ]
        }
    },
    "תאריך התחלה": {"date": {}},
    "תאריך סיום": {"date": {}},
    "תקציב": {"number": {"format": "shekel"}},
    "מנהל פרויקט": {"people": {}},
    "הערות": {"rich_text": {}},
}

QUOTES_PROPS = {
    "מספר הצעה": {"title": {}},
    "תאריך הצעה": {"date": {}},
    "בתוקף עד": {"date": {}},
    "סטטוס": {
        "select": {
            "options": [
                {"name": "טיוטה", "color": "gray"},
                {"name": "נשלח", "color": "blue"},
                {"name": "אושר", "color": "green"},
                {"name": "נדחה", "color": "red"},
                {"name": "פג תוקף", "color": "orange"},
            ]
        }
    },
    "סכום כולל": {"number": {"format": "shekel"}},
    "קובץ הצעה": {"files": {}},
    "הערות": {"rich_text": {}},
}

WORK_ORDERS_PROPS = {
    "מספר הזמנה": {"title": {}},
    "סטטוס": {
        "select": {
            "options": [
                {"name": "חדש", "color": "gray"},
                {"name": "בתהליך", "color": "blue"},
                {"name": "הושלם", "color": "green"},
                {"name": "בוטל", "color": "red"},
                {"name": "חויב", "color": "purple"},
            ]
        }
    },
    "תאריך התחלה": {"date": {}},
    "תאריך יעד": {"date": {}},
    "אחראי": {"people": {}},
    "עלות כוללת": {"number": {"format": "shekel"}},
    "הערות": {"rich_text": {}},
}

TASKS_PROPS = {
    "שם משימה": {"title": {}},
    "סטטוס": {
        "select": {
            "options": [
                {"name": "לביצוע", "color": "gray"},
                {"name": "בתהליך", "color": "blue"},
                {"name": "הושלם", "color": "green"},
                {"name": "תקוע", "color": "red"},
            ]
        }
    },
    "עדיפות": {
        "select": {
            "options": [
                {"name": "נמוכה", "color": "gray"},
                {"name": "בינונית", "color": "yellow"},
                {"name": "גבוהה", "color": "orange"},
                {"name": "דחוף", "color": "red"},
            ]
        }
    },
    "אחראי": {"people": {}},
    "תאריך יעד": {"date": {}},
    "הערות": {"rich_text": {}},
}

EQUIPMENT_PROPS = {
    "שם ציוד": {"title": {}},
    "קטגוריה": {
        "select": {
            "options": [
                {"name": "כלי עבודה", "color": "blue"},
                {"name": "רכב", "color": "orange"},
                {"name": "מכונה", "color": "purple"},
                {"name": "אחר", "color": "gray"},
            ]
        }
    },
    "מספר סידורי": {"rich_text": {}},
    "סטטוס": {
        "select": {
            "options": [
                {"name": "זמין", "color": "green"},
                {"name": "בשימוש", "color": "blue"},
                {"name": "בתחזוקה", "color": "yellow"},
                {"name": "מושבת", "color": "red"},
            ]
        }
    },
    "תאריך רכישה": {"date": {}},
    "ערך נוכחי": {"number": {"format": "shekel"}},
    "מיקום נוכחי": {"rich_text": {}},
    "תחזוקה הבאה": {"date": {}},
    "הערות": {"rich_text": {}},
}

INVENTORY_PROPS = {
    "שם פריט": {"title": {}},
    'מק"ט': {"rich_text": {}},
    "קטגוריה": {
        "select": {
            "options": [
                {"name": "חומרי גלם", "color": "brown"},
                {"name": "חלפים", "color": "blue"},
                {"name": "מוצר מוגמר", "color": "green"},
                {"name": "אחר", "color": "gray"},
            ]
        }
    },
    "כמות במלאי": {"number": {"format": "number"}},
    "יחידת מידה": {
        "select": {
            "options": [
                {"name": "יח'", "color": "default"},
                {"name": "מ'", "color": "blue"},
                {"name": 'ק"ג', "color": "orange"},
                {"name": "ליטר", "color": "purple"},
            ]
        }
    },
    "רמת הזמנה מחדש": {"number": {"format": "number"}},
    "עלות ליחידה": {"number": {"format": "shekel"}},
    "מחיר מכירה ליחידה": {"number": {"format": "shekel"}},
    "ספק": {"rich_text": {}},
    "מיקום אחסון": {"rich_text": {}},
}

PORTFOLIO_PROPS = {
    "שם פריט": {"title": {}},
    "תיאור": {"rich_text": {}},
    "תמונות": {"files": {}},
    "תאריך השלמה": {"date": {}},
    "תגיות": {
        "multi_select": {
            "options": [
                {"name": "שיפוצים", "color": "orange"},
                {"name": "התקנות", "color": "blue"},
                {"name": "תחזוקה", "color": "green"},
                {"name": "אחר", "color": "gray"},
            ]
        }
    },
    "פורסם": {"checkbox": {}},
    "קישור חיצוני": {"url": {}},
}


# ---------------------------------------------------------------------------
# Pass 2: relations between databases (dual_property -> appears on both sides)
# Each entry: (source key, source property name, target key, target property name)
# ---------------------------------------------------------------------------

RELATIONS = [
    ("clients", "פרויקטים", "projects", "לקוח"),
    ("clients", "הצעות מחיר", "quotes", "לקוח"),
    ("clients", "הזמנות עבודה", "work_orders", "לקוח"),
    ("projects", "הצעות מחיר", "quotes", "פרויקט"),
    ("projects", "הזמנות עבודה", "work_orders", "פרויקט"),
    ("projects", "משימות", "tasks", "פרויקט"),
    ("projects", "ציוד בשימוש", "equipment", "פרויקט נוכחי"),
    ("projects", "תיק עבודות", "portfolio", "פרויקט"),
    ("work_orders", "הצעת מחיר", "quotes", "הזמנת עבודה"),
    ("work_orders", "משימות", "tasks", "הזמנת עבודה"),
    ("work_orders", "ציוד נדרש", "equipment", "הזמנות עבודה"),
    ("work_orders", "פריטי מלאי בשימוש", "inventory", "הזמנות עבודה"),
    ("quotes", "פריטים מוצעים", "inventory", "הצעות מחיר"),
    ("tasks", "ציוד נדרש", "equipment", "משימות"),
]


# ---------------------------------------------------------------------------
# Pass 3: formulas and rollups that depend on the relations above
# ---------------------------------------------------------------------------

def formula_and_rollup_properties(db_ids):
    return {
        "clients": {
            "מספר פרויקטים": {
                "rollup": {
                    "relation_property_name": "פרויקטים",
                    "rollup_property_name": "שם פרויקט",
                    "function": "count",
                }
            }
        },
        "projects": {
            "מספר משימות": {
                "rollup": {
                    "relation_property_name": "משימות",
                    "rollup_property_name": "שם משימה",
                    "function": "count",
                }
            },
            "עלות ציוד": {
                "rollup": {
                    "relation_property_name": "ציוד בשימוש",
                    "rollup_property_name": "ערך נוכחי",
                    "function": "sum",
                }
            },
        },
        "quotes": {
            "תוקף": {
                "formula": {
                    "expression": 'if(prop("בתוקף עד") < now(), "פג תוקף", "בתוקף")'
                }
            }
        },
        "inventory": {
            "סטטוס מלאי": {
                "formula": {
                    "expression": (
                        'if(prop("כמות במלאי") <= prop("רמת הזמנה מחדש"), '
                        '"להזמין מחדש", "תקין")'
                    )
                }
            }
        },
    }


def main():
    print("Step 1/3: creating databases...")
    db_ids = {
        "clients": create_database("לקוחות", CLIENTS_PROPS, "👤"),
        "projects": create_database("פרויקטים", PROJECTS_PROPS, "📁"),
        "quotes": create_database("הצעות מחיר", QUOTES_PROPS, "📄"),
        "work_orders": create_database("הזמנות עבודה", WORK_ORDERS_PROPS, "🛠️"),
        "tasks": create_database("משימות", TASKS_PROPS, "✅"),
        "equipment": create_database("ציוד", EQUIPMENT_PROPS, "🔧"),
        "inventory": create_database("מלאי", INVENTORY_PROPS, "📦"),
        "portfolio": create_database("תיק עבודות", PORTFOLIO_PROPS, "🖼️"),
    }

    print("Step 2/3: linking databases (relations)...")
    for src, src_prop, tgt, tgt_prop in RELATIONS:
        add_dual_relation(db_ids[src], src_prop, db_ids[tgt], tgt_prop)

    print("Step 3/3: adding formulas and rollups...")
    for key, properties in formula_and_rollup_properties(db_ids).items():
        add_properties(db_ids[key], properties)
        print(f"  + {key}: {', '.join(properties.keys())}")

    print("\nDone! Database IDs:")
    for key, db_id in db_ids.items():
        print(f"  {key}: {db_id}")


if __name__ == "__main__":
    main()
