# מערכת ניהול עסקי ב-Notion (All-in-One)

תיקייה זו מכילה תכנון וסקריפט הקמה אוטומטי למערכת אחת ב-Notion שמרכזת:
לקוחות, הצעות מחיר, הזמנות עבודה, משימות, ציוד, מלאי, פרויקטים ותיק עבודות.

- `SCHEMA.md` - תיעוד מלא של מבנה מסדי הנתונים, השדות, הקשרים, ה-Views
  המומלצים ותהליך העבודה.
- `setup_notion.py` - סקריפט שמקים את כל שמונת מסדי הנתונים והקשרים
  ביניהם בעמוד Notion שתבחרו, באמצעות Notion API.

## הקמה

1. צרו אינטגרציה ב-Notion: https://www.notion.so/my-integrations וקבלו
   "Internal Integration Token".
2. בעמוד Notion שבו תרצו שהמערכת תוקם, פתחו "Share" -> "Connections" וחברו
   את האינטגרציה שיצרתם.
3. העתיקו את ה-ID של אותו עמוד (החלק האחרון של ה-URL, 32 תווים).
4. התקינו תלויות:
   ```bash
   pip install notion-client python-dotenv
   ```
5. צרו קובץ `.env` (לפי `.env.example`) עם `NOTION_TOKEN` ו-`NOTION_PARENT_PAGE_ID`.
6. הריצו:
   ```bash
   python setup_notion.py
   ```

הסקריפט יוצר את שמונת מסדי הנתונים, מקשר ביניהם (Relations דו-כיווניים),
ומוסיף Rollups/Formulas בסיסיים (סטטוס מלאי, תוקף הצעת מחיר, ספירת
משימות/פרויקטים וכו').

## אחרי ההקמה

מומלץ לבצע ידנית בממשק Notion (לא ניתן לאוטומציה מלאה דרך ה-API):
- יצירת עמוד "🏠 דשבורד" עם Linked Database views לכל מסד.
- הגדרת ה-Views המומלצים ב-`SCHEMA.md` (Board, Calendar, Gallery וכו').
- יצירת Templates לרשומות חוזרות (לדוגמה: תבנית "הצעת מחיר חדשה").

לפרטים מלאים על מבנה הנתונים והרציונל - ראו `SCHEMA.md`.
