from pathlib import Path
import sys

root=Path(sys.argv[1])
app_path=root/"app.js"
app=app_path.read_text(encoding="utf-8")

# Correct answers remain selectable on their own board after finalization.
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
        old_action2='if(i>=0&&phase==="result"&&!resultFinalized&&players[i].authUid===data.authUid'
        if old_action2 not in app: raise SystemExit("Cannot safely locate multiplayer board-cell finalization guard")
        app=app.replace(old_action2,'if(i>=0&&phase==="result"&&(!resultFinalized||!Number.isInteger(pendingResults[i]&&pendingResults[i].cellIndex))&&players[i].authUid===data.authUid',1)
    else:
        app=app.replace(old_action,new_action,1)

# Keep the visible green Next button disabled until results are finalized and every
# correct player has claimed a valid free square on their own board.
if 'function renderResults(){$("nextBtn").disabled=!resultFinalized||hasMissingBoardSelections();' not in app:
    if 'function renderResults(){' not in app: raise SystemExit("Cannot locate result renderer for Next button gating")
    app=app.replace('function renderResults(){','function renderResults(){$("nextBtn").disabled=!resultFinalized||hasMissingBoardSelections();',1)
old_reopen='function reopenResult(){if(mpRole==="client"||phase!=="result"||!resultFinalized)return;resultFinalized=false;$("reopenBtn").hidden=true;$("finalizeBtn").disabled=false;renderPending();boardHTML();persist()}'
new_reopen='function reopenResult(){if(mpRole==="client"||phase!=="result"||!resultFinalized)return;resultFinalized=false;$("reopenBtn").hidden=true;$("finalizeBtn").disabled=false;renderResults();renderPending();boardHTML();persist()}'
if new_reopen not in app:
    if old_reopen not in app: raise SystemExit("Cannot locate reopen-result renderer")
    app=app.replace(old_reopen,new_reopen,1)

# Refresh the host's visible Next button when a remote player claims their square.
old_remote_claim='pendingResults[i].cellIndex=data.cellIndex;applyPending();accepted=true;persist()'
new_remote_claim='pendingResults[i].cellIndex=data.cellIndex;applyPending();renderResults();boardHTML();accepted=true;persist()'
if new_remote_claim not in app:
    if old_remote_claim not in app: raise SystemExit("Cannot locate remote Bingo claim update")
    app=app.replace(old_remote_claim,new_remote_claim,1)

# Shared, fail-closed check used by both the in-app and native Next controls.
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

# The one-shot authorization is consumed only by the confirmed new-track
# callback. Do not clear it while preparing the next round's Play action.

# Replace browser alert() with an in-app notice (no browser-generated site header).
# Replace browser alert/confirm popups with one consistently styled in-app dialog.
if "window.__hbShowDialog=" not in app:
    marker='if(new URLSearchParams(location.search).get("native")==="1"){'
    notice='''window.__hbShowDialog=(message,confirmMode=false,onConfirm=null)=>{
 let layer=document.getElementById("hbDialogLayer");
 if(!layer){
  layer=document.createElement("div");layer.id="hbDialogLayer";
  layer.style.cssText="position:fixed;inset:0;z-index:2147483000;background:#000a;display:flex;align-items:center;justify-content:center;padding:24px";
  const card=document.createElement("div");card.style.cssText="width:min(100%,420px);background:#20202b;color:#f7f5ff;border:1px solid #ffffff24;border-radius:18px;padding:0;box-shadow:0 12px 40px #0008;font:inherit;overflow:hidden";
  const header=document.createElement("div");header.style.cssText="display:flex;align-items:center;justify-content:space-between;gap:12px;padding:16px 20px;border-bottom:1px solid #ffffff20;font-weight:850;font-size:15px;letter-spacing:.3px";
  const title=document.createElement("span");title.textContent="HITSTER BINGO";
  const close=document.createElement("button");close.type="button";close.textContent="×";close.setAttribute("aria-label","Bezárás");close.style.cssText="background:transparent;color:#a6a6b8;border:0;padding:0 4px;font-size:25px;line-height:1";
  close.onclick=()=>layer.remove();header.append(title,close);
  const body=document.createElement("div");body.id="hbDialogText";body.style.cssText="padding:20px 20px 4px;font-size:16px;line-height:1.5;white-space:pre-wrap";
  const actions=document.createElement("div");actions.id="hbDialogActions";actions.style.cssText="display:flex;justify-content:flex-end;gap:9px;padding:18px 20px 20px";
  card.append(header,body,actions);layer.append(card);document.body.append(layer);
 }
 const actions=document.getElementById("hbDialogActions");actions.innerHTML="";
 document.getElementById("hbDialogText").textContent=String(message||"");
 const makeButton=(label,primary,fn)=>{const b=document.createElement("button");b.type="button";b.textContent=label;b.style.cssText=primary?"border:0;border-radius:10px;padding:10px 20px;background:#b9ff5b;color:#171717;font-weight:800;font-size:15px":"border:1px solid #39394d;border-radius:10px;padding:10px 18px;background:#252536;color:#f7f5ff;font-weight:750;font-size:15px";b.onclick=fn;return b};
 if(confirmMode)actions.append(makeButton("Mégse",false,()=>layer.remove()),makeButton("Igen",true,()=>{layer.remove();if(typeof onConfirm==="function")onConfirm()}));
 else actions.append(makeButton("Rendben",true,()=>layer.remove()));
 layer.style.display="flex";
 layer.querySelector("button").focus();
};
window.__hbShowNotice=message=>window.__hbShowDialog(message,false);
window.alert=message=>window.__hbShowDialog(message,false);
window.__hbShowConfirm=(message,onConfirm)=>window.__hbShowDialog(message,true,onConfirm);
'''
    if marker not in app: raise SystemExit("Cannot locate app initialization for custom dialog")
    app=app.replace(marker,notice+marker,1)

# Use the same branded dialog for the new-game confirmation instead of a browser popup.
old_confirm='$("newGameBtn").onclick=()=>{if(confirm("Biztosan új játékot indítasz? A jelenlegi parti lezárul.")){clearInterval(timerId);if(mpRole==="host")resetMultiplayerGame();else show("setup")}}'
new_confirm='$("newGameBtn").onclick=()=>window.__hbShowConfirm("Biztosan új játékot indítasz? A jelenlegi parti lezárul.",()=>{clearInterval(timerId);if(mpRole==="host")resetMultiplayerGame();else show("setup")})'
if new_confirm not in app:
    if old_confirm not in app: raise SystemExit("Cannot locate new-game confirmation")
    app=app.replace(old_confirm,new_confirm,1)

# Native Play is only for a freshly prepared round; it can never replay a
# revealed/current song. The dedicated Next-track button is required to advance.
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
  if(phase==="ready"&&currentCat){window.__hbNextTrackAuthorized=true;return true;}
  if(phase!=="result"){reportNative("Előbb zárjátok le a kört, majd készítsétek elő a következőt.");return false;}
  if(!resultFinalized){reportNative("Előbb véglegesítsétek a kör eredményét.");return false;}
  if(hasMissingBoardSelections()){reportNative("Minden helyes választ adó játékosnak ki kell választania a saját tábláján a megnyert mezőt.");return false;}
  if(boards.some(b=>b.winner)){reportNative("A játék véget ért. Új játékot kell indítani.");return false;}
  window.__hbNextTrackAuthorized=true;
  return true;
 };'''
if new_next_gate not in app:
    if old_next_gate not in app: raise SystemExit("Cannot locate native Next-track preflight")
    app=app.replace(old_next_gate,new_next_gate,1)

# A playback event may advance the game only if it was explicitly authorized by
# the Next-track button. Manual play in Bopster cannot silently create a round.
old_auto='''if(!resultFinalized)finalizeResult();
   next();'''
new_auto='''if(!window.__hbNextTrackAuthorized){show("game");report("A következő körhöz a Következő gombbal léptessétek tovább a zenét.");return false;}
   if(!resultFinalized){show("game");report("Előbb véglegesítsétek az eredményt.");return false;}
   if(hasMissingBoardSelections()){show("game");report("Minden helyes választ adó játékosnak ki kell választania a megnyert Bingo-mezőt.");window.__hbNextTrackAuthorized=false;return false;}
   window.__hbNextTrackAuthorized=false;
   next();'''
if new_auto not in app:
    if old_auto not in app: raise SystemExit("Cannot locate native auto-advance callback")
    app=app.replace(old_auto,new_auto,1)

checks=[
 'function hasMissingBoardSelections(){',
 '(!resultFinalized||!Number.isInteger(result.cellIndex))',
 'if(phase==="result"&&hasMissingBoardSelections())',
 'window.__hbCanStartPlayback=()=>{',
 'if(phase==="result"){reportNative("Ez a kör már lezárult.',
 'if(hasMissingBoardSelections()){reportNative("Minden helyes választ adó játékosnak',
 'window.__hbShowNotice=message=>',
 'window.alert=message=>window.__hbShowDialog(message,false);',
 'window.__hbNextTrackAuthorized=true;',
 'if(!window.__hbNextTrackAuthorized)'
]
for check in checks:
    if check not in app: raise SystemExit("Round safety validation failed: "+check)
app_path.write_text(app,encoding="utf-8")
print("Patched: post-finalization board selection, mandatory Bingo claims, no replay, and in-app notices.")
