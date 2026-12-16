# מדריך תפעול
דרישות: macOS, Python 3.9+, Git. Hammerspoon אופציונלי. אין תלות Python חיצונית. הרץ מהשורש.
- status: דוח משאבים וכלים לקריאה בלבד.
- wispr status: בדיקת הגדרות הרקע והקיצור (לא בדיקת הכתבה).
- profile development: הצגת תוכנית פתיחת אפליקציות. הוסף --apply רק לאחר סקירה. אין סגירת אפליקציות.
- downloads-plan: סיכום סוגי קבצים ותוכנית מיון, ללא שמות קבצים וללא שינוי.
- python3 -m unittest discover -s tests -v: בדיקות.
- Hammerspoon: קרא hammerspoon/README.md. אין להחליף init.lua הקיים. המודול אופציונלי ותפריט בלבד, ללא קיצורים חדשים כברירת מחדל.
- שחזור: הסר את בלוק הטעינה שהוספת ל-init.lua והפעל Reload Config; לא מוחקים את קונפיגורציית Hammerspoon. פרופילים רק פותחים אפליקציות; סגור ידנית אם אינך צריך אותן.
- התאמות אישיות: העתק config/profiles.json אל .local/profiles.local.json וערוך מקומית; העבר --config לפני profile. אין לשמור פרטי פרויקטים במאגר.
