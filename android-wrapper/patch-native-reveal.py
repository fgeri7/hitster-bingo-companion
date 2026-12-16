from pathlib import Path
import sys

path = Path(sys.argv[1]) / "app/src/main/java/com/hitsterbingo/companion/MainActivity.kt"
source = path.read_text(encoding="utf-8")
old = 'controls.addView(actionButton("Kör lezárása + felfedés") { bopster.evaluateJavascript("window.__hbRevealCurrentSong && window.__hbRevealCurrentSong()", null) }, weightParams())'
new = "controls.addView(actionButton(\"Kör lezárása + felfedés\") { if (bingoReady) bingo.evaluateJavascript(\"document.getElementById('revealBtn')?.click()\", null) else setStatus(\"A játék még töltődik. Próbáld újra pár másodperc múlva.\") }, weightParams())"
if new not in source:
    if old not in source:
        raise SystemExit("Cannot safely locate native reveal toolbar action")
    source = source.replace(old, new, 1)
if "bingo.evaluateJavascript(\"document.getElementById('revealBtn')?.click()\", null)" not in source:
    raise SystemExit("Native reveal action validation failed")
path.write_text(source, encoding="utf-8")
print("Native reveal button now closes the Bingo round and then reveals the Bopster card.")
