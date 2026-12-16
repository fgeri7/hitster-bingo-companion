from pathlib import Path
import sys

app_path = Path(sys.argv[1]) / "app.js"
app = app_path.read_text(encoding="utf-8")
old = 'function endTimer(){if(mpRole==="client")return;'
new = 'function endTimer(){if(mpRole==="client"||phase!=="answer")return;'
if new not in app:
    if old not in app:
        raise SystemExit("Cannot safely locate endTimer()")
    app = app.replace(old, new, 1)
if 'function endTimer(){if(mpRole==="client"||phase!=="answer")return;' not in app:
    raise SystemExit("endTimer phase guard validation failed")
app_path.write_text(app, encoding="utf-8")
print("Duplicate or out-of-phase round finalization is safely ignored.")
