from pathlib import Path
import sys

root = Path(sys.argv[1])
app_path = root / "app.js"
html_path = root / "index.html"
app = app_path.read_text(encoding="utf-8")
reveal_binding = '$("revealBtn").onclick=endTimer;'
native_reveal_binding = '$("revealBtn").onclick=()=>{endTimer();if(window.AndroidBingoBridge&&typeof window.AndroidBingoBridge.requestBopsterReveal==="function")window.AndroidBingoBridge.requestBopsterReveal()};'
if native_reveal_binding not in app:
    if reveal_binding not in app:
        raise SystemExit("Cannot locate reveal button binding.")
    app = app.replace(reveal_binding, native_reveal_binding, 1)
html = html_path.read_text(encoding="utf-8")

old_render = '''function renderAnswerList(){const list=$("answerList");list.innerHTML="";const indexes=mpRole?players.map((p,i)=>i).filter(i=>mpRole==="host"||players[i].id===mpPlayerId):players.map((p,i)=>i);indexes.forEach(i=>{const p=players[i],row=document.createElement("div");row.className="answer-row";const lab=document.createElement("label");lab.textContent=p.name;const inp=document.createElement("input");inp.placeholder="Válasz…";inp.autocomplete="off";inp.value=answers[i]||"";inp.disabled=phase!=="answer"||(mpRole==="client"&&p.id!==mpPlayerId);inp.addEventListener("input",()=>{answers[i]=inp.value});inp.addEventListener("change",()=>{if(mpRole==="client"){sendMpAction("answer",{playerId:mpPlayerId,value:inp.value});persist()}else persist()});row.append(lab,inp);list.append(row)});}'''
new_render = '''function createAnswerControl(cat,value,disabled=false){
 cat=cat||{id:"text"};
 let control;
 const options=cat.id==="type"?[["","Válassz…"],["solo","Szólóelőadó"],["group","Együttes / kollaboráció"]]:cat.id==="before"?[["","Válassz…"],["igen","Igen"],["nem","Nem"]]:cat.id==="decade"?[["","Válassz évtizedet…"],...Array.from({length:12},(_,i)=>1920+i*10).map(y=>[String(y),String(y)+"-es évek"])]:null;
 if(options){control=document.createElement("select");options.forEach(([v,label])=>{let o=document.createElement("option");o.value=v;o.textContent=label;control.append(o)});control.value=value||"";}
 else{control=document.createElement("input");control.placeholder="Válasz…";control.autocomplete="off";if(["plus4","plus2","plus3","exact"].includes(cat.id)){control.type="number";control.inputMode="numeric";control.min="1900";control.max="2099";control.step="1";control.placeholder="Évszám (pl. 1987)";}control.value=value||"";}
 control.disabled=disabled;
 return control;
}
function renderAnswerList(){const list=$("answerList");list.innerHTML="";const indexes=mpRole?players.map((p,i)=>i).filter(i=>mpRole==="host"||players[i].id===mpPlayerId):players.map((p,i)=>i);indexes.forEach(i=>{const p=players[i],row=document.createElement("div");row.className="answer-row";const lab=document.createElement("label");lab.textContent=p&&p.name?p.name:p;const inp=createAnswerControl(currentCat,answers[i],phase!=="answer"||(mpRole==="client"&&p.id!==mpPlayerId));inp.addEventListener("input",()=>{answers[i]=inp.value});inp.addEventListener("change",()=>{answers[i]=inp.value;if(mpRole==="client"){sendMpAction("answer",{playerId:mpPlayerId,value:inp.value});persist()}else persist()});row.append(lab,inp);list.append(row)});}'''
if "function createAnswerControl(cat,value,disabled=false)" not in app:
    if old_render not in app:
        raise SystemExit("Cannot locate original renderAnswerList; aborting without changes.")
    app = app.replace(old_render, new_render, 1)

old_inputs = '''$("answerList").innerHTML="";const answerIndexes=mpRole?players.map((p,i)=>i).filter(i=>mpRole==="host"||players[i].id===mpPlayerId):players.map((p,i)=>i);answerIndexes.forEach(i=>{const p=players[i];let row=document.createElement("div");row.className="answer-row";let lab=document.createElement("label");lab.textContent=p&&p.name?p.name:p;let inp=document.createElement("input");inp.placeholder="Válasz…";inp.autocomplete="off";inp.dataset.index=i;inp.value=answers[i]||"";inp.addEventListener("input",()=>{answers[i]=inp.value});inp.addEventListener("change",()=>{if(mpRole==="client"){sendMpAction("answer",{playerId:mpPlayerId,value:inp.value});persist()}else persist()});row.append(lab,inp);$("answerList").append(row)});'''
if 'renderAnswerList();$("revealBtn").disabled=false' not in app:
    if old_inputs not in app:
        raise SystemExit("Cannot locate startTimer answer input builder.")
    app = app.replace(old_inputs, '$("answerList").innerHTML="";renderAnswerList();', 1)

old_timer = 'if(timeLeft<=0)endTimer()},1000)}'
new_timer = 'if(timeLeft<=0){clearInterval(timerId);timerId=null;mpTimerEndAt=null;$("timerText").textContent="0";persist();}},1000)}'
if new_timer not in app:
    if old_timer not in app:
        raise SystemExit("Cannot locate timer auto-close logic.")
    app = app.replace(old_timer, new_timer, 1)

app = app.replace('$("answerList").querySelectorAll("input").forEach(x=>x.disabled=true);',
                  '$("answerList").querySelectorAll("input,select").forEach(x=>x.disabled=true);')

# Start every round with a clean answer sheet, including multiplayer clients.
old_next = 'round++;updateLabels();$("spinBtn").disabled=false;'
new_next = 'round++;answers=players.map(()=>"");updateLabels();$("spinBtn").disabled=false;'
if new_next not in app:
    if old_next not in app:
        raise SystemExit("Cannot locate next-round transition for answer reset.")
    app = app.replace(old_next, new_next, 1)

old_snapshot = 'function roomSnapshot(){return {app:"hitster-bingo",hostUid:mpUid,players,boards,mode,round,currentCatId:currentCat&&currentCat.id,duration,timeLeft,phase,started,pendingResults,preRoundBoards,roundCard,roundBonus,timerEndAt:mpTimerEndAt,updatedAt:Date.now()}}'
new_snapshot = 'function roomSnapshot(){return {app:"hitster-bingo",hostUid:mpUid,players,answers,boards,mode,round,currentCatId:currentCat&&currentCat.id,duration,timeLeft,phase,started,pendingResults,preRoundBoards,roundCard,roundBonus,timerEndAt:mpTimerEndAt,updatedAt:Date.now()}}'
if new_snapshot not in app:
    if old_snapshot not in app:
        raise SystemExit("Cannot locate multiplayer room snapshot.")
    app = app.replace(old_snapshot, new_snapshot, 1)

old_subscribe = 'const priorAnswers=answers;players=d.players||[];answers=players.map((p,i)=>priorAnswers[i]||"");'
new_subscribe = 'players=d.players||[];answers=Array.isArray(d.answers)?d.answers:players.map(()=>"");'
if new_subscribe not in app:
    if old_subscribe not in app:
        raise SystemExit("Cannot locate multiplayer answer synchronization.")
    app = app.replace(old_subscribe, new_subscribe, 1)

app = app.replace('"A játékosok a saját eszközükről küldik be a válaszukat."',
                  '"A játékosok a saját eszközükről küldik be a válaszukat. Az idő lejárta után is válaszolhatnak, amíg a host le nem zárja a kört."')

html = html.replace(".answer-row input{", ".answer-row input,.answer-row select{")
html = html.replace("Válaszok lezárása és kártya felfedése", "Válaszok véglegesítése és kártya felfedése")
html = html.replace("Az idő lejárta után a válaszok lezárulnak.", "Az idő lejárta után is válaszolhattok, amíg a házigazda le nem zárja a kört.")
html = html.replace(
    "<li>Indítsátok el a 25 másodperces időzítőt; mindenki beírja a válaszát.</li><li>A DJ megadja a kártyán szereplő előadót, címet, évet és típust.</li>",
    "<li>Indítsátok el az időzítőt; mindenki megadja a válaszát. Az idő lejárta után is lehet válaszolni.</li><li>A host a válaszok véglegesítésekor fedi fel a kártyát, majd megadja vagy átveszi az előadót, címet, évet és típust.</li>"
)

required = [
    "function createAnswerControl(cat,value,disabled=false)",
    'cat.id==="before"',
    'cat.id==="type"',
    'cat.id==="decade"',
    'control.type="number"',
    'if(timeLeft<=0){clearInterval(timerId);timerId=null;mpTimerEndAt=null;'
]
for marker in required:
    if marker not in app:
        raise SystemExit("Patch validation failed: " + marker)


# In the Android companion, the native Play control starts the song first.
# The timer is started only by the native bridge after Bopster confirms playback.
native_playback_hook = '''
if(new URLSearchParams(location.search).get("native")==="1"){
 document.documentElement.classList.add("native-mode");
 window.__hbStartTimerAfterPlayback=()=>{
  const report=message=>{try{window.AndroidBingoBridge&&window.AndroidBingoBridge.onBridgeStatus(message)}catch(e){}}
  if(mpRole==="client"){report("A zene elindult, de a host vezérli a kört.");return false;}
  if(!currentCat){report("A zene elindult, de nincs kihúzott kategória. Előbb sorsoljatok kategóriát.");return false;}
  // The drawn category and timer phase are authoritative; do not gate on the legacy started flag.
  if(phase==="answer"&&timerId){show("game");report("A válaszlap már aktív, az időmérő fut.");return true;}
  clearInterval(timerId);timerId=null;
  phase="ready";
  try{startTimer()}catch(error){report("Időmérő hiba: "+String(error&&error.message||error));return false;}
  show("game");
  const active=phase==="answer"&&!!timerId;
  report(active?"Válaszlap aktív · az időmérő elindult.":"Nem sikerült elindítani az időmérőt (fázis: "+phase+").");
  return active;
 };
}
'''
if 'window.__hbStartTimerAfterPlayback=()=>{' not in app:
    # app.js is wrapped in a strict-mode IIFE. Inject the hook before that
    # closure so it can access the private game-state variables.
    closure = "\n})();"
    close_at = app.rfind(closure)
    if close_at < 0 or app[close_at + len(closure):].strip():
        raise SystemExit("Cannot safely locate the final app.js IIFE boundary.")
    app = app[:close_at] + "\n" + native_playback_hook + app[close_at:]
else:
    hook_at = app.find('window.__hbStartTimerAfterPlayback=()=>{')
    close_at = app.rfind("\n})();")
    if close_at < 0 or hook_at > close_at:
        raise SystemExit("Native playback hook is outside the game-state IIFE.")

# Guard against the exact regression that previously prevented the timer:
# the native hook must remain inside app.js's private state closure.
hook_at = app.find('window.__hbStartTimerAfterPlayback=()=>{')
close_at = app.rfind("\n})();")
if hook_at < 0 or close_at < 0 or hook_at > close_at:
    raise SystemExit("Native timer hook is not inside the game-state IIFE.")

if ".native-mode #startTimerBtn" not in html:
    if "</style>" not in html:
        raise SystemExit("Cannot locate style closing tag for native timer button.")
    html = html.replace("</style>", ".native-mode #startTimerBtn{display:none!important}\n</style>", 1)

app_path.write_text(app, encoding="utf-8")
html_path.write_text(html, encoding="utf-8")
print("Patched: category-specific answer controls and host-controlled answer lock.")
