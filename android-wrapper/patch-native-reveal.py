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

# In physical Bingo, briefly surface Bopster itself so its native reveal animation is visible.
imports = 'import android.os.Bundle'
if 'import android.os.Handler' not in source:
    source = source.replace(imports, imports + '\nimport android.os.Handler\nimport android.os.Looper', 1)
state = '    private var bopsterReady = false'
if 'physicalRevealInProgress' not in source:
    source = source.replace(state, state + '\n    private val revealHandler = Handler(Looper.getMainLooper())\n    private var physicalRevealInProgress = false\n    private var physicalRevealReturn: Runnable? = null', 1)
old_request = '''                if (bopsterReady) {
                    bopster.evaluateJavascript("window.__hbRevealCurrentSong && window.__hbRevealCurrentSong()", null)
                } else {'''
new_request = '''                if (bopsterReady) {
                    bingo.evaluateJavascript("localStorage.getItem('hitster-play-mode') === 'physical'") { physical ->
                        if (physical == "true") {
                            showPhysicalBopsterReveal()
                            revealHandler.postDelayed({
                                if (physicalRevealInProgress && bopsterReady) {
                                    bopster.evaluateJavascript("window.__hbRevealCurrentSong && window.__hbRevealCurrentSong()", null)
                                }
                            }, 120)
                        } else {
                            bopster.evaluateJavascript("window.__hbRevealCurrentSong && window.__hbRevealCurrentSong()", null)
                        }
                    }
                } else {'''
if new_request not in source:
    if old_request in source:
        source = source.replace(old_request, new_request, 1)
    elif not ('getSharedPreferences("hitster-bingo", MODE_PRIVATE)' in source and 'showPhysicalBopsterReveal()' in source):
        raise SystemExit("Cannot locate native Bopster reveal request or validated native physical-mode handler")
old_track = '''                    setStatus("Host által felfedett kártyaadatok átvéve · válaszok ellenőrizhetők")
                    showBingo()'''
new_track = '''                    if (physicalRevealInProgress) {
                        setStatus("A Bopster-kártya adatai átkerültek · jelöljétek a fizikai bingólapon")
                    } else {
                        setStatus("Host által felfedett kártyaadatok átvéve · válaszok ellenőrizhetők")
                        showBingo()
                    }'''
if new_track not in source:
    if old_track not in source: raise SystemExit("Cannot locate Bingo metadata routing")
    source = source.replace(old_track, new_track, 1)
method_anchor = '    private fun showBopster() {'
method = '''    private fun showPhysicalBopsterReveal() {
        physicalRevealInProgress = true
        bopsterMode = true
        bopster.visibility = View.VISIBLE
        bingo.visibility = View.GONE
        tracker.visibility = View.GONE
        bopster.bringToFront()
        toolbar.bringToFront()
        toolbar.visibility = View.VISIBLE
        toolbar.getChildAt(1).visibility = View.GONE
        toolbar.getChildAt(2).visibility = View.GONE
        modeButton.text = "Játék"
        (toolbar.getChildAt(0) as LinearLayout).getChildAt(0).let { (it as TextView).text = "HITSTER · BOPSTER" }
        setStatus("Bopster-kártya felfedése…")
        physicalRevealReturn?.let { revealHandler.removeCallbacks(it) }
        physicalRevealReturn = Runnable {
            physicalRevealReturn = null
            if (physicalRevealInProgress) showBingo()
        }
        // The reference reveal takes about 6.3 seconds; return after the complete animation.
        revealHandler.postDelayed(physicalRevealReturn!!, 6600)
    }

'''
if method_anchor not in source:
    raise SystemExit("Cannot locate showBopster method")
if 'private fun showPhysicalBopsterReveal()' not in source:
    source = source.replace(method_anchor, method + method_anchor, 1)
show_anchor = '''    private fun showBingo() {
        activeGameMode = "bingo"'''
show_new = '''    private fun showBingo() {
        physicalRevealInProgress = false
        physicalRevealReturn?.let { revealHandler.removeCallbacks(it) }
        physicalRevealReturn = null
        activeGameMode = "bingo"'''
if show_new not in source:
    if show_anchor not in source: raise SystemExit("Cannot locate showBingo")
    source = source.replace(show_anchor, show_new, 1)

path.write_text(source, encoding="utf-8")
print("Native reveal button now routes Timeline reveals to Bopster and closes Bingo rounds in Bingo mode.")
