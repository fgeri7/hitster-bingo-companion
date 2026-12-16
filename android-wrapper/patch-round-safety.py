from pathlib import Path
import sys

root=Path(sys.argv[1])
app_path=root/"app.js"
html_path=root/"index.html"
app=app_path.read_text(encoding="utf-8")
html=html_path.read_text(encoding="utf-8")

# A correct answer remains selectable on its own board even after the host
# finalized the textual results. Once selected, the cell is locked.
old_select='if(phase!=="result"||resultFinalized||$("finalizeBtn").disabled||!result||!result.ok||!cell||cell.cat!==catIndex||cell.marked)return;'
new_select='if(phase!=="result"||!result||!result.ok||!cell||cell.cat!==catIndex||cell.marked||(resultFinalized&&Number.isInteger(result.cellIndex)))return;'
if new_select not in app:
    if old_select not in app: raise SystemExit("Cannot safely locate Bingo cell selection guard")
    app=app.replace(old_select,new_select,1)

old_choose='let canChoose=phase==="result"&&!resultFinalized&&!$("finalizeBtn").disabled&&result&&result.ok&&free;'
new_choose='let canChoose=phase==="result"&&result&&result.ok&&free&&(!resultFinalized||!Number.isInteger(result.cellIndex));'
if new_choose not in app:
    if old_choose not in app: raise SystemExit("Cannot safely locate Bingo cell button enablement")
    app=app.replace(old_choose,new_choose,1)

# Accept a player's own board-cell action after finalization, but only if they
# have not already selected a valid square.
old_action='if(i>=0&&phase==="result"&&!resultFinalized&&players[i].authUid===data.authUid&&pendingResults[i]&&pendingResults[i].ok&&Number.isInteger(data.cellIndex)&&cell&&cell.cat===catIndex&&!cell.marked)'
new_action='if(i>=0&&phase==="result"&&(!resultFinalized||!Number.isInteger(pendingResults[i]&&pendingResults[i].cellIndex))&&players[i].authUid===data.authUid&&pendingResults[i]&&pendingResults[i].ok&&Number.isInteger(data.cellIndex)&&cell&&cell.cat===catIndex&&!cell.marked)'
if new_action not in app:
    if old_action not in app:
        if 'data.type==="board-cell"' not in app: raise SystemExit("Cannot locate multiplayer board-cell action")
        # Support the earlier board-cell patch variant.
        old_action2='if(i>=0&&phase==="result"&&!resultFinalized&&players[i].authUid===data.authUid'
        if old_action2 not in app: raise SystemExit("Cannot safely locate multiplayer board-cell finalization guard")
        app=app.replace(old_action2,'if(i>=0&&phase==="result"&&(!resultFinalized||!Number.isInteger(pendingResults[i]&&pendingResults[i].cellIndex))&&players[i].authUid===data.authUid',1)
    else:
        app=app.replace(old_action,new_action,1)

# Shared, fail-closed check used by both the native and in-app Next controls.
if "function hasMissingBoardSelections(){" not in app:
    marker='function selectBoardCell(boardIndex,cellIndex){'
    fn='''function hasMissingBoardSelections(){
 const catIndex=currentCat?CAT[mode].findIndex(c=>c.id===currentCat.id):-1;
 return pendingResults.some(r=>{
  if(!r.ok)return false;
  const source=preRoundBoards&&preRoundBoards[r.index];
  if(!source)return true;
  const free=source.cells.map((cell,index)=>({cell,index})).filter(x=>x.cell.cat===catIndex&&!x.cell.marked);
  if(!free.length)return false;
  const chosen=Number.isInteger(r.cellIndex)?source.cells[r.cellIndex]:null;
  return !chosen||chosen.cat!==catIndex||chosen.marked;
 });
}
'''
    if marker not in app: raise SystemExit("Cannot locate Bingo selection function insertion point")
    app=app.replace(marker,fn+marker,1)

# Prevent the normal green Next button from bypassing unclaimed points.
needle='function next(){if(mpRole==="client")return;if(phase==="result"&&!resultFinalized)'
replacement='function next(){if(mpRole==="client")return;if(phase==="result"&&hasMissingBoardSelections()){alert("Minden helyes választ adó játékosnak ki kell választania a saját tábláján a megnyert mezőt, mielőtt továbbléptek.");return;}if(phase==="result"&&!resultFinalized)'
if replacement not in app:
    if needle not in app: raise SystemExit("Cannot locate normal Next guard")
    app=app.replace(needle,replacement,1)

# Do not auto-finalize or auto-advance from a playback callback. The dedicated
# Next-track action is the only route out of a finalized result.
old_auto='if(!resultFinalized)finalizeResult();\n   next();'
rom pathlib import Path
import sys

root=Path(sys.argv[1])
app_path=root/"app.js"
html_path=root/"index.html"
app=app_path.read_text(encoding="utf-8")
html=html_path.read_text(encoding="utf-8")

# A correct answer remains selectable on its own board even after the host
# finalized the textual results. Once selected, the cell is locked.
old_select='if(phase!=="result"||resultFinalized||$("finalizeBtn").disabled||!result||!result.ok||!cell||cell.cat!==catIndex||cell.marked)return;'
new_select='if(phase!=="result"||!result||!result.ok||!cell||cell.cat!==catIndex||cell.marked||(resultFinalized&&Number.isInteger(result.cellIndex)))return;'
if new_select not in app:
    if old_select not in app: raise SystemExit("Cannot safely locate Bingo cell selection guard")
    app=app.replace(old_select,new_select,1)

old_choose='let canChoose=phase==="result"&&!resultFinalized&&!$("finalizeBtn").disabled&&result&&result.ok&&free;'
new_choose='let canChoose=phase==="result"&&result&&result.ok&&free&&(!resultFinalized||!Number.isInteger(result.cellIndex));'
if new_choose not in app:
    if old_choose not in app: raise SystemExit("Cannot safely locate Bingo cell button enablement")
    app=app.replace(old_choose,new_choose,1)

# Accept a player's own board-cell action after finalization, but only if they
# have not already selected a valid square.
old_action='if(i>=0&&phase==="result"&&!resultFinalized&&players[i].authUid===data.authUid&&pendingResults[i]&&pendingResults[i].ok&&Number.isInteger(data.cellIndex)&&cell&&cell.cat===catIndex&&!cell.marked)'
new_action='if(i>=0&&phase==="result"&&(!resultFinalized||!Number.isInteger(pendingResults[i]&&pendingResults[i].cellIndex))&&players[i].authUid===data.authUid&&pendingResults[i]&&pendingResults[i].ok&&Number.isInteger(data.cellIndex)&&cell&&cell.cat===catIndex&&!cell.marked)'
if new_action not in app:
    if old_action not in app:
        if 'data.type==="board-cell"' not in app: raise SystemExit("Cannot locate multiplayer board-cell action")
        # Support the earlier board-cell patch variant.
        old_action2='if(i>=0&&phase==="result"&&!resultFinalized&&players[i].authUid===data.authUid'
        if old_action2 not in app: raise SystemExit("Cannot safely locate multiplayer board-cell finalization guard")
        app=app.replace(old_action2,'if(i>=0&&phase==="result"&&(!resultFinalized||!Number.isInteger(pendingResults[i]&&pendingResults[i].cellIndex))&&players[i].authUid===data.authUid',1)
    else:
        app=app.replace(old_action,new_action,1)

# Shared, fail-closed check used by both the native and in-app Next controls.
if "function hasMissingBoardSelections(){" not in app:
    marker='function selectBoardCell(boardIndex,cellIndex){'
    fn='''function hasMissingBoardSelections(){
 const catIndex=currentCat?CAT[mode].findIndex(c=>c.id===currentCat.id):-1;
 return pendingResults.some(r=>{
  if(!r.ok)return false;
  const source=preRoundBoards&&preRoundBoards[r.index];
  if(!source)return true;
  const free=source.cells.map((cell,index)=>({cell,index})).filter(x=>x.cell.cat===catIndex&&!x.cell.marked);
  if(!free.length)return false;
  const chosen=Number.isInteger(r.cellIndex)?source.cells[r.cellIndex]:null;
  return !chosen||chosen.cat!==catIndex||chosen.marked;
 });
}
'''
    if marker not in app: raise SystemExit("Cannot locate Bingo selection function insertion point")
    app=app.replace(marker,fn+marker,1)

# Prevent the normal green Next button from bypassing unclaimed points.
needle='function next(){if(mpRole==="client")return;if(phase==="result"&&!resultFinalized)'
replacement='function next(){if(mpRole==="client")return;if(phase==="result"&&hasMissingBoardSelections()){alert("Minden helyes választ adó játékosnak ki kell választania a saját tábláján a megnyert mezőt, mielőtt továbbléptek.");return;}if(phase==="result"&&!resultFinalized)'
if replacement not in app:
    if needle not in app: raise SystemExit("Cannot locate normal Next guard")
    app=app.replace(needle,replacement,1)

# Do not auto-finalize or auto-advance from a playback callback. The dedicated
# Next-track action is the only route out of a finalized result.
old_auto='if(!resultFinalized)finalizeResult();\n   next();'
new_auto='if(!resultFinalized){show("game");report("Előbb véglegesítsétek az eredményt.");return false;}\n   if(hasMissingBoardSelections()){show("game");report("Minden helyes választ adó játékosnak ki kell választania a megnyert Bingo-mezőt.");return false;}\n   next();'
if new_auto not in app:
    if old_auto not in app: raise SystemExit("Cannot locate native auto-advance callback")
    app=app.replace(old_auto,new_auto,1)

# Override browser alert() with a simple in-app notice, without the Android
# WebView's distracting "site says" title bar.
if "window.__hbShowNotice=" not in app:
    marker='if(new URLSearchParams(location.search).get("native")==="1"){'
    notice='''window.__hbShowNotice=message=>{
 let layer=document.getElementById("hbNoticeLayer");
 if(!layer){
  layer=document.createElement("div");layer.id="hbNoticeLayer";
  layer.style.cssText="position:fixed;inset:0;z-index:2147483000;background:#0009;display:flex;align-items:center;justify-content:center;padding:24px";
  const card=document.createElement("div");card.style.cssText="width:min(100%,420px);background:#20202b;color:#fff;border:1px solid #ffffff24;border-radius:18px;padding:22px;box-shadow:0 12px 40px #0008;font:inherit";
  const body=document.createElement("div");body.id="hbNoticeText";body.style.cssText="font-size:16px;line-height:1.5;white-space:pre-wrap";
  const actions=document.createElement("div");actions.style.cssText="display:flex;justify-content:flex-end;margin-top:20px";
  const ok=document.createElement("button");ok.type="button";ok.textContent="Rendben";ok.style.cssText="border:0;border-radius:10px;padding:10px 20px;background:#a5d66b;color:#17220d;font-weight:700;font-size:15px";
  ok.onclick=()=>{layer.remove()};
  actions.append(ok);card.append(body,actions);layer.append(card);document.body.append(layer);
 }
 document.getElementById("hbNoticeText").textContent=String(message||"");
 layer.style.display="flex";
 layer.querySelector("button").focus();
};
window.alert=message=>window.__hbShowNotice(message);
'''
    if marker not in app: raise SystemExit("Cannot locate app initialization for custom notice")
    app=app.replace(marker,notice+marker,1)

# Native Play is ONLY for a fresh, prepared round. After reveal/results it must
# never replay the same Bopster track or silently create another round.
old_play_gate='''window.__hbCanStartPlayback=()=>{
  if(mpRole==="client"){reportNative("A zenelejátszást a host vezérli.");return false;}
  if(phase==="reveal"){reportNative("Előbb ellenőrizzétek a kör eredményét.");return false;}
  if(phase==="result"&&boards.some(b=>b.winner)){reportNative("A játék véget ért. Indítsatok új játékot.");return false;}
  if(phase==="result"&&hasMissingBoardSelections()){reportNative("Van még helyes választ adó játékos, aki nem választott érvényes Bingo-mezőt. Jelöljétek be, mielőtt továbbléptek.");return false;}
  return true;
 };'''
new_play_gate='''window.__hbCanStartPlayback=()=>{
  if(mpRole==="client"){reportNative("A zenelejátszást a host vezérli.");return false;}
  if(phase==="result"){reportNative("Ez a kör már lezárult. A következő számhoz a Következő gombot használd.");return false;}
  if(phase==="reveal"){reportNative("Előbb ellenőrizzétek és véglegesítsétek a kör eredményét.");return false;}
  if(phase==="answer"){reportNative("A szám már elindult ehhez a körhöz. Ne indítsd újra; a kör lezárásához használd a felfedést.");return false;}
  if(phase!=="ready"||!currentCat){reportNative("Előbb sorsoljatok kategóriát az új körhöz.");return false;}
  return true;
 };'''
if new_play_gate not in app:
    if old_play_gate not in app: raise SystemExit("Cannot locate native Play preflight")
    app=app.replace(old_play_gate,new_play_gate,1)

old_next_gate='''window.__hbCanAdvanceNextTrack=()=>{
  if(!window.__hbCanStartPlayback())return false;
  if(phase==="answer"){reportNative("Előbb zárjátok le és ellenőrizzétek az aktuális kört.");return false;}
  return true;
 };'''
new_next_gate='''window.__hbCanAdvanceNextTrack=()=>{
  if(mpRole==="client"){reportNative("A következő számot a host indítja.");return false;}
  if(phase!=="result"){reportNative("Előbb zárjátok le és ellenőrizzétek az aktuális kört.");return false;}
  if(!resultFinalized){reportNative("Előbb véglegesítsétek a kör eredményét.");return false;}
  if(hasMissingBoardSelections()){reportNative("Minden helyes választ adó játékosnak ki kell választania a saját tábláján a megnyert mezőt.");return false;}
  if(boards.some(b=>b.winner)){reportNative("A játék véget ért. Új játékot kell indítani.");return false;}
  window.__hbNextTrackAuthorized=true;
  return true;
 };'''
if new_next_gate not in app:
    if old_next_gate not in app: raise SystemExit("Cannot locate native Next-track preflight")
    app=app.replace(old_next_gate,new_next_gate,1)

checks=[
 'function hasMissingBoardSelections(){',
 '(!resultFinalized||!Number.isInteger(result.cellIndex))',
 'if(phase==="result"&&hasMissingBoardSelections())',
 'window.__hbCanStartPlayback=()=>{',
 'if(phase==="result"){reportNative("Ez a kör már lezárult.',
 'if(hasMissingBoardSelections()){reportNative("Minden helyes választ adó játékosnak',
 'window.__hbShowNotice=message=>',
 'window.alert=message=>window.__hbShowNotice(message);'
]
for check in checks:
    if check not in app: raise SystemExit("Round safety validation failed: "+check)
app_path.write_text(app,encoding="utf-8")
print("Patched: post-finalization board selection, hard next-round gate, no replay, and in-app notices.")
