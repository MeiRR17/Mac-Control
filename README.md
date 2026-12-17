# Mac-Control

מערכת מקומית, מודולרית וניתנת לשחזור לניהול macOS. הגרסה הראשונה היא בסיס עבודה לביקורת, לא התקנה אוטומטית על המחשב.

- [תוכנית מלאה בעברית](docs/MASTER-PLAN.he.md)
- [מנוע החלטות סביבת עבודה](docs/ADAPTIVE-WORKSPACE.he.md)
- [ארכיטקטורת מסכים דינמית](docs/DISPLAY-ARCHITECTURE.he.md)
- [תפעול והתקנה](docs/OPERATIONS.he.md)
- [תיעוד Wispr Flow](docs/WISPR.he.md)
- [מטריצת יכולות וקבלה](docs/ACCEPTANCE.he.md)
- [אבטחה ופרטיות](docs/SECURITY.md)

## Quick start
```sh
python3 macctl.py status
python3 macctl.py wispr status
python3 macctl.py profile development
python3 macctl.py downloads-plan
python3 -m unittest discover -s tests -v
```
Read-only by default. No remote control server, telemetry, sudo, auto-update, or automatic deletion. Local-only config is ignored by Git. Hammerspoon integration is opt-in; existing setup is not replaced.
