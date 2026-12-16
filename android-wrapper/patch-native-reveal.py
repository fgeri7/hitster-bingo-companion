from pathlib import Path
import sys

path = Path(sys.argv[1]) / "app/src/main/java/com/hitsterbingo/companion/MainActivity.kt"
source = path.read_text(encoding="utf-8")
old = 'controls.addView(actionButton("Kör lezárása + felfedés") { bopster.evaluateJavascript("window.__hbRevealCurrentSong && window.__hbRevealCurrentSong()", null) }, weightParams())'
new = 'controls.addView(actionButton("Dal felfedése") { if (activeGameMode == "timeline") { if (bopsterReady) bopster.evaluateJavascript("window.__hbRevealCurrentSong && window.__hbRevealCurrentSong()", null) else setStatus("A Bopster még töltődik. Próbáld újra pár másodperc múlva.") } else if (bingoReady) bingo.evaluateJavascript("document.getElementById(\'revealBtn\')?.click()", null) else setStatus("A játék még töltődik. Próbáld újra pár másodperc múlva.") }, weightParams())'
if new not in source:
    if old not in source:
        raise SystemExit("Cannot safely locate native reveal toolbar action")
    source = source.replace(old, new, 1)
if "activeGameMode == \"timeline\"" not in source or "bingo.evaluateJavascript" not in source:
    raise SystemExit("Native reveal action validation failed")
path.write_text(source, encoding="utf-8")
print("Native reveal button now routes Timeline reveals to Bopster and closes Bingo rounds in Bingo mode.")
