from pathlib import Path
import sys

pwa_root = Path(sys.argv[1])
app_path = pwa_root / "app.js"
app = app_path.read_text(encoding="utf-8")

needle = 'if(new URLSearchParams(location.search).get("native")==="1"){'
insert = '''if(new URLSearchParams(location.search).get("native")==="1"){
 const reportNative=message=>{try{window.AndroidBingoBridge&&window.AndroidBingoBridge.onBridgeStatus(message)}catch(e){}};
 const hasMissingBoardSelections=()=>{
  const catIndex=currentCat?CAT[mode].findIndex(c=>c.id===currentCat.id):-1;
  return pendingResults.some(r=>{
   if(!r.ok||!preRoundBoards||!preRoundBoards[r.index])return false;
   const cells=preRoundBoards[r.index].cells;
   const hasFree=cells.some(c=>c.cat===catIndex&&!c.marked);
   const chosen=Number.isInteger(r.cellIndex)?cells[r.cellIndex]:null;
   const hasChosen=!!(chosen&&chosen.cat===catIndex&&!chosen.marked);
   return hasFree&&!hasChosen;
  });
 };
 window.__hbCanStartPlayback=()=>{
  if(mpRole==="client"){reportNative("A zenelejátszást a host vezérli.");return false;}
  if(phase==="reveal"){reportNative("Előbb ellenőrizzétek a kör eredményét.");return false;}
  if(phase==="result"&&boards.some(b=>b.winner)){reportNative("A játék véget ért. Indítsatok új játékot.");return false;}
  if(phase==="result"&&hasMissingBoardSelections()){reportNative("Van még helyes választ adó játékos, aki nem választott érvényes Bingo-mezőt. Jelöljétek be, mielőtt továbbléptek.");return false;}
  return true;
 };
 window.__hbCanAdvanceNextTrack=()=>{
  if(!window.__hbCanStartPlayback())return false;
  if(phase==="answer"){reportNative("Előbb zárjátok le és ellenőrizzétek az aktuális kört.");return false;}
  return true;
 };
'''
if 'window.__hbCanStartPlayback=' not in app:
    if needle not in app:
        raise SystemExit("Cannot safely locate native-mode initialization")
    app = app.replace(needle, insert, 1)

# Use the same strict selection check in the playback callback as in the
# preflight, so alternate callers cannot bypass the guard.
old_missing = 'const catIndex=currentCat?CAT[mode].findIndex(c=>c.id===currentCat.id):-1;\n   const missing=pendingResults.some(r=>{if(!r.ok||!preRoundBoards||!preRoundBoards[r.index])return false;const hasFree=preRoundBoards[r.index].cells.some(c=>c.cat===catIndex&&!c.marked);return hasFree&&!Number.isInteger(r.cellIndex)});'
new_missing = 'const missing=hasMissingBoardSelections();'
if new_missing not in app:
    if old_missing not in app:
        raise SystemExit("Cannot safely locate native playback missing-cell guard")
    app = app.replace(old_missing, new_missing, 1)

if 'window.__hbCanAdvanceNextTrack=' not in app or 'hasMissingBoardSelections' not in app or 'const missing=hasMissingBoardSelections();' not in app:
    raise SystemExit("Native playback preflight validation failed")
app_path.write_text(app, encoding="utf-8")

if len(sys.argv) > 2:
    android_root = Path(sys.argv[2])
    main_path = android_root / "app/src/main/java/com/hitsterbingo/companion/MainActivity.kt"
    source = main_path.read_text(encoding="utf-8")
    old_play = 'controls.addView(actionButton("▶ Dal + időmérő") { bopster.evaluateJavascript("window.__hbPlayCurrentSong && window.__hbPlayCurrentSong()", null) }, weightParams())'
    new_play = 'controls.addView(actionButton("▶ Dal indítása") { if (activeGameMode == "timeline") bopster.evaluateJavascript("window.__hbPlayCurrentSong && window.__hbPlayCurrentSong()", null) else if (bingoReady) bingo.evaluateJavascript("window.__hbCanStartPlayback ? window.__hbCanStartPlayback() : true") { allowed -> if (allowed == "true") bopster.evaluateJavascript("window.__hbPlayCurrentSong && window.__hbPlayCurrentSong()", null) else if (allowed != "false") setStatus("A Bingo ellenőrzése nem adott választ (" + allowed + "). Próbáld újra a játék képernyőjén.") } else setStatus("A játék még töltődik. Próbáld újra pár másodperc múlva.") }, weightParams())'
    old_next = 'controls.addView(actionButton("Következő") { bopster.evaluateJavascript("window.__hbNextSong && window.__hbNextSong()", null) }, weightParams())'
    new_next = 'controls.addView(actionButton("Következő") { if (activeGameMode == "timeline") bopster.evaluateJavascript("window.__hbNextSong && window.__hbNextSong()", null) else if (bingoReady) bingo.evaluateJavascript("window.__hbCanAdvanceNextTrack ? window.__hbCanAdvanceNextTrack() : true") { allowed -> if (allowed == "true") bopster.evaluateJavascript("window.__hbNextSong && window.__hbNextSong()", null) else if (allowed != "false") setStatus("A Bingo ellenőrzése nem adott választ (" + allowed + "). Próbáld újra a játék képernyőjén.") } else setStatus("A játék még töltődik. Próbáld újra pár másodperc múlva.") }, weightParams())'
    # The Kotlin source may already contain the mode-specific recovery
    # implementation. Preserve it instead of requiring the older literal.
    if 'window.__hbCanStartPlayback' not in source:
        if new_play not in source:
            if old_play not in source:
                raise SystemExit("Cannot safely locate native play toolbar action")
            source = source.replace(old_play, new_play, 1)
    if 'window.__hbCanAdvanceNextTrack' not in source:
        if new_next not in source:
            if old_next not in source:
                raise SystemExit("Cannot safely locate native next-track toolbar action")
            source = source.replace(old_next, new_next, 1)
    if 'window.__hbCanStartPlayback' not in source or 'window.__hbCanAdvanceNextTrack' not in source:
        raise SystemExit("Native playback preflight toolbar validation failed")
    main_path.write_text(source, encoding="utf-8")

print("Native playback and next-track actions now validate Bingo state before changing the music.")
