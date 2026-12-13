from pathlib import Path
import re
import sys

root = Path(sys.argv[1])
ap = root / "app.js"
hp = root / "index.html"
a = ap.read_text(encoding="utf-8")
h = hp.read_text(encoding="utf-8")

board = r'''function selectBoardCell(boardIndex,cellIndex){
 const result=pendingResults.find(r=>r.index===boardIndex);
 const source=preRoundBoards&&preRoundBoards[boardIndex];
 const cell=source&&source.cells[cellIndex];
 const catIndex=currentCat?CAT[mode].findIndex(x=>x.id===currentCat.id):-1;
 if(phase!=="result"||resultFinalized||$("finalizeBtn").disabled||!result||!result.ok||!cell||cell.cat!==catIndex||cell.marked)return;
 result.cellIndex=cellIndex;
 if(mpRole==="client")sendMpAction("board-cell",{playerId:mpPlayerId,cellIndex});
 applyPending();renderPending();renderResults();boardHTML();persist();
}
function boardHTML(){let cats=CAT[mode];$("boards").innerHTML="";boards.forEach((b,bi)=>{if(mpRole&&b.id!==mpPlayerId)return;let wrap=document.createElement("div");wrap.className="board";let head=document.createElement("div");head.className="board-head";head.innerHTML=`<span class="board-name"></span><span class="board-status"></span>`;head.children[0].textContent=b.name;head.children[1].textContent=b.winner?"HITSTER!":`${b.cells.filter(x=>x.marked).length}/25`;wrap.append(head);let grid=document.createElement("div");grid.className="bingo";let result=pendingResults.find(r=>r.index===bi);let source=preRoundBoards&&preRoundBoards[bi];let catIndex=currentCat?cats.findIndex(c=>c.id===currentCat.id):-1;b.cells.forEach((cell,idx)=>{let cat=cats[cell.cat],btn=document.createElement("button");let selected=!!(result&&result.cellIndex===idx);let free=!!(source&&source.cells[idx]&&source.cells[idx].cat===catIndex&&!source.cells[idx].marked);let canChoose=phase==="result"&&!resultFinalized&&!$("finalizeBtn").disabled&&result&&result.ok&&free;btn.className="tile"+(cell.marked?" marked":"")+(canChoose?" selectable":"")+(selected?" selected":"");btn.style.background=cell.marked?"#252536":COLORS[cat.color];btn.title=cat.name;btn.innerHTML=`<span class="tiny"></span>`;btn.querySelector("span").textContent=cat.name;btn.disabled=!canChoose;btn.setAttribute("aria-label",`${cat.name}${cell.marked?", bejelölve":canChoose?", kiválasztható":""}`);if(canChoose)btn.addEventListener("click",()=>selectBoardCell(bi,idx));grid.append(btn)});wrap.append(grid);let foot=document.createElement("div");foot.className="scoreline";foot.innerHTML=`<span>Színek: ${cats.map(c=>`<i class="swatch" style="background:${COLORS[c.color]}"></i>${c.name}`).join(" · ")}</span>`;wrap.append(foot);$("boards").append(wrap)})}'''

def replace_function(src, name, replacement, next_name):
    pattern = rf"function {name}\\(\\)\\{{.*?(?=\\nfunction {next_name}\\()"
    out, count = re.subn(pattern, replacement + "\\n", src, count=1, flags=re.S)
    if count != 1:
        raise SystemExit(f"Cannot locate {name}() function.")
    return out

a = replace_function(a, "boardHTML", board, "updateLabels")
render = r'''function renderPending(){
 $("correctionList").innerHTML="";
 pendingResults.forEach(r=>{
  let row=document.createElement("div");row.className="correction";
  let details=document.createElement("div");details.style.flex="1";
  let label=document.createElement("div");label.textContent=`${r.name}: ${r.answer||"—"}`;
  let btn=document.createElement("button");btn.className=r.ok?"":"secondary";btn.textContent=r.ok?"✓ Helyes":"✗ Helytelen";
  btn.onclick=()=>{r.ok=!r.ok;r.cellIndex=null;r.exact=r.ok&&["plus4","plus2"].includes(currentCat.id)&&Number(r.answer)===Number(roundCard.year);applyPending();renderPending();renderResults();boardHTML();persist()};
  let status=document.createElement("div");status.className="small muted";status.textContent=r.ok?(Number.isInteger(r.cellIndex)?"A mező kiválasztva a táblán.":"Koppints a játékos tábláján egy szabad, megfelelő színű mezőre."):"Ehhez a válaszhoz nem jár pont.";
  details.append(label,btn,status);row.append(details);$("correctionList").append(row);
 });
}'''
a = replace_function(a, "renderPending", render, "applyPending")
old_apply = r'''function applyPending(){
 if(!preRoundBoards)return;
 boards=JSON.parse(JSON.stringify(preRoundBoards));
 let catIndex=CAT[mode].findIndex(x=>x.id===currentCat.id);
 pendingResults.forEach(r=>{if(r.ok)markOne(boards[r.index],catIndex)});
 let exactWinners=pendingResults.filter(r=>r.ok&&r.exact);
 roundBonus="";
 if(exactWinners.length&&boards.length>1){
  let candidates=boards.map((b,i)=>({b,i})).filter(x=>!exactWinners.some(r=>r.index===x.i)&&x.b.cells.some(c=>c.marked));
  if(candidates.length){let victim=candidates[0];eraseCross(victim.b);roundBonus=`${exactWinners.map(x=>x.name).join(", ")} pontos évszámmal egy keresztet törölhetett ${victim.b.name} táblájáról.`}
 }
}'''
new_apply = r'''function applyPending(){
 if(!preRoundBoards)return;
 boards=JSON.parse(JSON.stringify(preRoundBoards));
 let catIndex=CAT[mode].findIndex(x=>x.id===currentCat.id);
 pendingResults.forEach(r=>{if(!r.ok||!Number.isInteger(r.cellIndex))return;let b=boards[r.index],cell=b&&b.cells[r.cellIndex];if(cell&&cell.cat===catIndex&&!cell.marked){cell.marked=true;if(lineWin(b))b.winner=true}else r.cellIndex=null});
 let exactWinners=pendingResults.filter(r=>r.ok&&r.exact&&Number.isInteger(r.cellIndex));
 roundBonus="";
 if(exactWinners.length&&boards.length>1){
  let candidates=boards.map((b,i)=>({b,i})).filter(x=>!exactWinners.some(r=>r.index===x.i)&&x.b.cells.some(c=>c.marked));
  if(candidates.length){let victim=candidates[0];eraseCross(victim.b);roundBonus=`${exactWinners.map(x=>x.name).join(", ")} pontos évszámmal egy keresztet törölhetett ${victim.b.name} táblájáról.`}
 }
}'''
if old_apply in a: a=a.replace(old_apply,new_apply,1)
elif 'if(!r.ok||!Number.isInteger(r.cellIndex))return;' not in a: raise SystemExit("Cannot locate applyPending() scoring logic.")
old_check='applyPending();renderPending();renderResults();boardHTML();$("resultPanel").hidden=false;$("revealPanel").hidden=true;$("answerPanel").hidden=true;phase="result";persist();'
new_check='applyPending();renderPending();renderResults();$("resultPanel").hidden=false;$("revealPanel").hidden=true;$("answerPanel").hidden=true;phase="result";boardHTML();persist();'
if new_check not in a:
    if old_check not in a: raise SystemExit("Cannot locate result transition for board selection.")
    a=a.replace(old_check,new_check,1)
if "let resultFinalized=false;" not in a:
    a=a.replace('let pendingResults=[],preRoundBoards=null,roundCard=null,roundBonus="";', 'let pendingResults=[],preRoundBoards=null,roundCard=null,roundBonus="",resultFinalized=false;',1)
a=a.replace("roundBonus,timerEndAt", "roundBonus,resultFinalized,timerEndAt")
a=a.replace('roundBonus=d.roundBonus||"";mpTimerEndAt', 'roundBonus=d.roundBonus||"";resultFinalized=!!d.resultFinalized;mpTimerEndAt')
a=a.replace('roundBonus};localStorage', 'roundBonus,resultFinalized};localStorage')
a=a.replace('roundBonus=d.roundBonus||"";boardHTML()', 'roundBonus=d.roundBonus||"";resultFinalized=!!d.resultFinalized;boardHTML()')
a=a.replace('roundCard=card;preRoundBoards=', 'roundCard=card;resultFinalized=false;preRoundBoards=')
a=a.replace('function finalizeResult(){applyPending();renderResults();boardHTML();$("correctionList").querySelectorAll("button,select").forEach(b=>b.disabled=true);$("finalizeBtn").disabled=true;persist();}', 'function finalizeResult(){applyPending();resultFinalized=true;renderResults();$("correctionList").querySelectorAll("button,select").forEach(b=>b.disabled=true);$("finalizeBtn").disabled=true;boardHTML();persist();}')
a=a.replace('round++;answers=players.map(()=>"");updateLabels();', 'round++;answers=players.map(()=>"");resultFinalized=false;updateLabels();')
a=a.replace('started=true;players=[...$("playerInputs")', 'started=true;resultFinalized=false;players=[...$("playerInputs")')
a=a.replace('started=true;phase="idle";currentCat=null;pendingResults=[];', 'started=true;resultFinalized=false;phase="idle";currentCat=null;pendingResults=[];')
a=a.replace('currentCat=null;pendingResults=[];preRoundBoards=null;roundCard=null;mpTimerEndAt=null;', 'currentCat=null;pendingResults=[];preRoundBoards=null;roundCard=null;resultFinalized=false;mpTimerEndAt=null;')
a=a.replace('started=false;boards=[];answers=players.map(()=>"");round=0;phase="idle";', 'started=false;boards=[];answers=players.map(()=>"");round=0;resultFinalized=false;phase="idle";')
old_action=r'''else if(data.authUid&&data.type==="answer"){const i=players.findIndex(p=>p.id===data.playerId);if(i>=0&&phase==="answer"&&players[i].authUid===data.authUid){answers[i]=String(data.value||"").slice(0,100);accepted=true;persist()}}'''
new_action=r'''else if(data.authUid&&data.type==="answer"){const i=players.findIndex(p=>p.id===data.playerId);if(i>=0&&phase==="answer"&&players[i].authUid===data.authUid){answers[i]=String(data.value||"").slice(0,100);accepted=true;persist()}}else if(data.authUid&&data.type==="board-cell"){const i=players.findIndex(p=>p.id===data.playerId),b=preRoundBoards&&preRoundBoards[i],cell=b&&b.cells[data.cellIndex],catIndex=currentCat?CAT[mode].findIndex(c=>c.id===currentCat.id):-1;if(i>=0&&phase==="result"&&!resultFinalized&&players[i].authUid===data.authUid&&pendingResults[i]&&pendingResults[i].ok&&Number.isInteger(data.cellIndex)&&cell&&cell.cat===catIndex&&!cell.marked){pendingResults[i].cellIndex=data.cellIndex;applyPending();accepted=true;persist()}}'''
if new_action not in a:
    if 'data.type==="board-cell"' not in a:
        if old_action not in a: raise SystemExit("Cannot locate multiplayer action handler.")
        a=a.replace(old_action,new_action,1)
h=h.replace('.tile:disabled{opacity:1}', '.tile:disabled{opacity:1}.tile.selectable{cursor:pointer;outline:2px solid #fff9;outline-offset:1px}.tile.selectable:active{transform:scale(.96)}.tile.selected{outline:3px solid #fff;outline-offset:2px;box-shadow:0 0 0 3px #ffffff55}')
h=h.replace('.answer-row input,.answer-row select,.answer-target{', '.answer-row input,.answer-row select{')
h=h.replace('A helyes választ adó játékos választja ki a saját tábláján a kategória színével egyező, még szabad mezőt. Ha nincs ilyen mező, ebben a körben nem szerez pontot. A host a játékos választása alapján rögzíti a mezőt; a válaszok a kör lezárása előtt javíthatók.', 'A helyes választ adó játékos a saját bingótábláján koppintson egy szabad, az aktuális kategóriához tartozó mezőre. A már bejelölt és más színű mezők nem választhatók. A host a kör lezárásáig javíthatja a válaszok helyességét.')
ap.write_text(a,encoding="utf-8")
hp.write_text(h,encoding="utf-8")
print("Patched: direct selection on the bingo board, including multiplayer sync.")
