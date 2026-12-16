from pathlib import Path
import sys

root = Path(sys.argv[1])
app_path = root / "app.js"
html_path = root / "index.html"
app = app_path.read_text(encoding="utf-8")
html = html_path.read_text(encoding="utf-8")

# A finalized round remains recoverable: the host can reopen it, correct answers,
# and choose any missed Bingo cells before advancing.
old_finalize = 'function finalizeResult(){applyPending();renderResults();boardHTML();$("correctionList").querySelectorAll("button").forEach(b=>b.disabled=true);$("finalizeBtn").disabled=true;persist();}'
new_finalize = 'function finalizeResult(){if(phase!=="result"||resultFinalized)return;applyPending();resultFinalized=true;renderResults();boardHTML();$("correctionList").querySelectorAll("button").forEach(b=>b.disabled=true);$("finalizeBtn").disabled=true;$("reopenBtn").hidden=false;persist()}\nfunction reopenResult(){if(mpRole==="client"||phase!=="result"||!resultFinalized)return;resultFinalized=false;$("reopenBtn").hidden=true;$("finalizeBtn").disabled=false;renderPending();boardHTML();persist()}'
if new_finalize not in app:
    if old_finalize not in app:
        raise SystemExit("Cannot safely locate finalizeResult()")
    app = app.replace(old_finalize, new_finalize, 1)

# Rehydration must reflect the persisted lock state.
old_save_result = 'if(roundCard&&pendingResults.length){renderPending();renderResults();$("finalizeBtn").disabled=false;}'
new_save_result = 'if(roundCard&&pendingResults.length){renderPending();renderResults();$("finalizeBtn").disabled=resultFinalized;$("reopenBtn").hidden=mpRole==="client"||!resultFinalized;if(resultFinalized){$("correctionList").querySelectorAll("button").forEach(b=>b.disabled=true)}}'
if new_save_result not in app:
    if old_save_result not in app:
        raise SystemExit("Cannot safely locate saved-result restoration")
    app = app.replace(old_save_result, new_save_result, 1)

# Multiplayer clients and hosts use the same persisted finalization state.
old_room_result = 'if(phase==="result"&&roundCard){renderPending();renderResults();if(mpRole==="client")$("correctionList").querySelectorAll("button").forEach(b=>b.disabled=true)}'
new_room_result = 'if(phase==="result"&&roundCard){renderPending();renderResults();$("finalizeBtn").disabled=resultFinalized;$("reopenBtn").hidden=mpRole==="client"||!resultFinalized;if(resultFinalized||mpRole==="client")$("correctionList").querySelectorAll("button").forEach(b=>b.disabled=true)}'
if new_room_result not in app:
    if old_room_result not in app:
        raise SystemExit("Cannot safely locate multiplayer result rendering")
    app = app.replace(old_room_result, new_room_result, 1)

# Advancing with the normal green button is guarded against accidental loss.
needle = 'function next(){if(mpRole==="client")return;'
replacement = 'function next(){if(mpRole==="client")return;if(phase==="result"&&!resultFinalized){alert("Előbb véglegesítsétek az eredményt. Ha már véglegesítettétek, a Javítás gombbal még visszanyitható.");return;}'
if replacement not in app:
    if needle not in app:
        raise SystemExit("Cannot safely locate next()")
    app = app.replace(needle, replacement, 1)

# Reset the recovery affordance when a fresh result or round begins.
app = app.replace('$("finalizeBtn").disabled=false;$("timer").classList.remove("urgent");', '$("finalizeBtn").disabled=false;$("reopenBtn").hidden=true;$("timer").classList.remove("urgent");', 1)
app = app.replace('roundCard=card;resultFinalized=false;preRoundBoards=', 'roundCard=card;resultFinalized=false;$("reopenBtn").hidden=true;$("finalizeBtn").disabled=false;preRoundBoards=', 1)

# Make the Android playback shortcut equivalent to the full in-app round flow.
old_hook = '''  if(mpRole==="client"){report("A zene elindult, de a host vezérli a kört.");return false;}
  if(!currentCat){report("A zene elindult, de nincs kihúzott kategória. Előbb sorsoljatok kategóriát.");return false;}
  // The drawn category and timer phase are authoritative; do not gate on the legacy started flag.
  if(phase==="answer"&&timerId){show("game");report("A válaszlap már aktív, az időmérő fut.");return true;}
  clearInterval(timerId);timerId=null;
  phase="ready";
  try{startTimer()}catch(error){report("Időmérő hiba: "+String(error&&error.message||error));return false;}
  show("game");
  const active=phase==="answer"&&!!timerId;
  report(active?"Válaszlap aktív · az időmérő elindult.":"Nem sikerült elindítani az időmérőt (fázis: "+phase+").");
  return active;'''
new_hook = '''  if(mpRole==="client"){report("A zene elindult, de a host vezérli a kört.");return false;}
  if(boards.some(b=>b.winner)&&phase==="result"){show("game");report("A játék véget ért. Indítsatok új játékot a folytatáshoz.");return false;}
  if(phase==="result"){
   const catIndex=currentCat?CAT[mode].findIndex(c=>c.id===currentCat.id):-1;
   const missing=pendingResults.some(r=>{if(!r.ok||!preRoundBoards||!preRoundBoards[r.index])return false;const hasFree=preRoundBoards[r.index].cells.some(c=>c.cat===catIndex&&!c.marked);return hasFree&&!Number.isInteger(r.cellIndex)});
   if(missing){show("game");report("Még van helyes választ adó játékos, aki nem választott Bingo-mezőt. Jelöljétek be, vagy nyissátok újra az eredményt.");return false;}
   if(!resultFinalized)finalizeResult();
   next();
  }
  if(phase==="idle"&&!currentCat)spin();else if(phase==="idle"&&currentCat)phase="ready";
  if(phase==="answer"){show("game");report(timeLeft>0?"A válaszlap már aktív · az időmérő fut.":"A válaszlap aktív, az idő lejárt. A következő körhöz lépjetek tovább.");return true;}
  if(!currentCat||phase!=="ready"){show("game");report("Nem indítható új kör: előbb sorsoljatok kategóriát.");return false;}
  try{startTimer()}catch(error){report("Időmérő hiba: "+String(error&&error.message||error));return false;}
  show("game");
  const active=phase==="answer";
  report(active?"Új kör aktív · kategória kisorsolva, időmérő elindult.":"Nem sikerült elindítani az időmérőt (fázis: "+phase+").");
  return active;'''
if new_hook not in app:
    if old_hook not in app:
        raise SystemExit("Cannot safely locate native playback hook")
    app = app.replace(old_hook, new_hook, 1)

# Wire the recovery button.
old_bind = '$("finalizeBtn").onclick=finalizeResult;$("nextBtn").onclick=next;'
new_bind = '$("finalizeBtn").onclick=finalizeResult;$("reopenBtn").onclick=reopenResult;$("nextBtn").onclick=next;'
if new_bind not in app:
    if old_bind not in app:
        raise SystemExit("Cannot safely locate result button bindings")
    app = app.replace(old_bind, new_bind, 1)

# The reopen button is separate from Next and only appears after finalization.
old_html = '<div class="actions"><button class="secondary" id="finalizeBtn">Eredmény véglegesítése</button></div>'
new_html = '<div class="actions"><button class="secondary" id="finalizeBtn">Eredmény véglegesítése</button><button class="secondary" id="reopenBtn" hidden>Eredmény javítása / visszanyitása</button></div>'
if new_html not in html:
    if old_html not in html:
        raise SystemExit("Cannot safely locate result controls in index.html")
    html = html.replace(old_html, new_html, 1)

html = html.replace(
    'Ha egy választ a társaság helyesnek vagy helytelennek ítél, az alábbi kapcsolókkal javíthatjátok a döntést a kör lezárása előtt.',
    'A kör véglegesítése után is visszanyithatjátok az eredményt: javíthatjátok a válaszokat, és pótolhatjátok a kihagyott Bingo-jelöléseket. A következő kör csak a véglegesítés után indítható.'
)

checks = [
    'function reopenResult(){',
    '$("reopenBtn").onclick=reopenResult;',
    'resultFinalized=true;renderResults()',
    '$("reopenBtn").hidden=mpRole==="client"||!resultFinalized',
    'if(phase==="result"&&!resultFinalized)',
    'const missing=pendingResults.some',
    'if(phase==="idle"&&!currentCat)spin();else if(phase==="idle"&&currentCat)phase="ready";',
]
for marker in checks:
    if marker not in app:
        raise SystemExit("Foolproof patch validation failed: " + marker)
if 'id="reopenBtn"' not in html:
    raise SystemExit("Foolproof patch validation failed: missing reopen button")

app_path.write_text(app, encoding="utf-8")
html_path.write_text(html, encoding="utf-8")
print("Foolproof round recovery and native next-track flow patched.")
