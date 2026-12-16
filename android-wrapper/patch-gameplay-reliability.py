from pathlib import Path
import re, sys
root=Path(sys.argv[1]); ap=root/"app.js"; app=ap.read_text(encoding="utf-8")
def replace_fn(src,name,new,next_name):
    pat=rf"function {name}\([^)]*\)\{{.*?(?=\nfunction {next_name}\()"
    out,n=re.subn(pat,new+"\n",src,count=1,flags=re.S)
    if n!=1: raise SystemExit("Cannot safely replace "+name+"()")
    return out

select_fn=r'''function selectBoardCell(boardIndex,cellIndex){
 const board=boards[boardIndex],source=preRoundBoards&&preRoundBoards[boardIndex];
 const result=pendingResults.find(r=>r.index===boardIndex);
 const cell=source&&source.cells[cellIndex];
 const catIndex=currentCat?CAT[mode].findIndex(c=>c.id===currentCat.id):-1;
 if(phase!=="result"||!board||!source||!result||!result.ok||!Number.isInteger(cellIndex)||cellIndex<0||cellIndex>=25||!cell||cell.cat!==catIndex||cell.marked)return;
 if(resultFinalized&&Number.isInteger(result.cellIndex))return;
 result.cellIndex=cellIndex;
 if(mpRole==="client")sendMpAction("board-cell",{playerId:mpPlayerId,cellIndex});
 applyPending();renderPending();renderResults();boardHTML();persist();
}'''
app=replace_fn(app,"selectBoardCell",select_fn,"boardHTML")

board_fn=r'''function boardHTML(){
 let cats=CAT[mode];$("boards").innerHTML="";
 boards.forEach((b,bi)=>{
  if(mpRole&&b.id!==mpPlayerId)return;
  let wrap=document.createElement("div");wrap.className="board";
  let head=document.createElement("div");head.className="board-head";head.innerHTML='<span class="board-name"></span><span class="board-status"></span>';
  head.children[0].textContent=b.name;head.children[1].textContent=b.winner?"HITSTER!":b.cells.filter(x=>x.marked).length+"/25";wrap.append(head);
  let grid=document.createElement("div");grid.className="bingo";
  let result=pendingResults.find(r=>r.index===bi),source=preRoundBoards&&preRoundBoards[bi];
  let catIndex=currentCat?cats.findIndex(c=>c.id===currentCat.id):-1;
  b.cells.forEach((cell,idx)=>{
   let cat=cats[cell.cat],btn=document.createElement("button"),selected=!!(result&&result.cellIndex===idx);
   let sourceCell=source&&source.cells[idx],free=!!(sourceCell&&sourceCell.cat===catIndex&&!sourceCell.marked);
   let canChoose=phase==="result"&&!!(result&&result.ok)&&free&&(!resultFinalized||!Number.isInteger(result.cellIndex));
   btn.className="tile"+(cell.marked?" marked":"")+(canChoose?" selectable":"")+(selected?" selected":"");
   btn.style.background=cell.marked?"#252536":COLORS[cat.color];btn.title=cat.name;
   btn.innerHTML='<span class="tiny"></span>';btn.querySelector("span").textContent=cat.name;
   btn.disabled=!canChoose;btn.setAttribute("aria-label",cat.name+(cell.marked?", bejelölve":canChoose?", kiválasztható":""));
   if(canChoose)btn.addEventListener("click",()=>selectBoardCell(bi,idx));
   grid.append(btn);
  });
  wrap.append(grid);let foot=document.createElement("div");foot.className="scoreline";
  foot.innerHTML='<span>Színek: '+cats.map(c=>'<i class="swatch" style="background:'+COLORS[c.color]+'"></i>'+c.name).join(" · ")+'</span>';
  wrap.append(foot);$("boards").append(wrap);
 });
}'''
app=replace_fn(app,"boardHTML",board_fn,"updateLabels")

apply_fn=r'''function applyPending(){
 if(!preRoundBoards)return;
 boards=JSON.parse(JSON.stringify(preRoundBoards));
 const catIndex=currentCat?CAT[mode].findIndex(c=>c.id===currentCat.id):-1;
 pendingResults.forEach(r=>{
  if(!r.ok||!Number.isInteger(r.cellIndex))return;
  const board=boards[r.index],cell=board&&board.cells[r.cellIndex];
  if(cell&&cell.cat===catIndex&&!cell.marked){cell.marked=true;if(lineWin(board))board.winner=true;}
  else r.cellIndex=null;
 });
 const bonuses=[];
 pendingResults.forEach(r=>{
  if(!r.ok||!r.exact||!Number.isInteger(r.bonusTargetIndex))return;
  const target=boards[r.bonusTargetIndex];
  if(!target||r.bonusTargetIndex===r.index)return;
  if(eraseCross(target))bonuses.push(r.name+" pontos évszámmal törölt egy keresztet "+target.name+" táblájáról.");
 });
 roundBonus=bonuses.join(" ");
}'''
app=replace_fn(app,"applyPending",apply_fn,"renderResults")

pending_fn=r'''function renderPending(){
 $("correctionList").innerHTML="";
 pendingResults.forEach(r=>{
  const row=document.createElement("div");row.className="correction";
  const details=document.createElement("div");details.style.flex="1";
  const label=document.createElement("div");label.textContent=r.name+": "+(r.answer||"—");
  const btn=document.createElement("button");btn.className=r.ok?"":"secondary";btn.textContent=r.ok?"✓ Helyes":"✗ Helytelen";
  btn.disabled=!!resultFinalized||mpRole==="client";
  btn.onclick=()=>{r.ok=!r.ok;r.cellIndex=null;r.bonusTargetIndex=null;r.exact=r.ok&&["plus4","plus2","plus3","exact"].includes(currentCat.id)&&Number(r.answer)===Number(roundCard.year);applyPending();renderPending();renderResults();boardHTML();persist()};
  const status=document.createElement("div");status.className="small muted";
  status.textContent=r.ok?(Number.isInteger(r.cellIndex)?"A mező kiválasztva a táblán.":"Koppints a saját tábládon egy szabad, megfelelő színű mezőre."):"Ehhez a válaszhoz nem jár pont.";
  details.append(label,btn,status);
  if(r.ok&&r.exact){
   const bonusLabel=document.createElement("label");bonusLabel.className="small";bonusLabel.textContent="Pontos évszám: válassz ellenfelet, akitől törölhető egy kereszt.";
   const bonus=document.createElement("select");bonus.disabled=!!resultFinalized||mpRole==="client";
   const none=document.createElement("option");none.value="";none.textContent="Nem használjuk fel";bonus.append(none);
   boards.forEach((b,i)=>{if(i===r.index||!b.cells.some(c=>c.marked))return;const opt=document.createElement("option");opt.value=String(i);opt.textContent=b.name+" ("+b.cells.filter(c=>c.marked).length+"/25)";bonus.append(opt)});
   bonus.value=Number.isInteger(r.bonusTargetIndex)?String(r.bonusTargetIndex):"";
   bonus.onchange=()=>{r.bonusTargetIndex=bonus.value===""?null:Number(bonus.value);applyPending();renderPending();renderResults();boardHTML();persist()};
   details.append(bonusLabel,bonus);
  }
  row.append(details);$("correctionList").append(row);
 });
}'''
app=replace_fn(app,"renderPending",pending_fn,"applyPending")

old='exact:ok&&["plus4","plus2"].includes(currentCat.id)&&Number(a)===card.year,index:i'
new='exact:ok&&["plus4","plus2","plus3","exact"].includes(currentCat.id)&&Number(a)===card.year,index:i,bonusTargetIndex:null'
if new not in app:
    if old not in app: raise SystemExit("Cannot locate exact-year result calculation")
    app=app.replace(old,new,1)
old='pendingResults[i].cellIndex=data.cellIndex;applyPending();renderResults();boardHTML();accepted=true;persist()'
new='pendingResults[i].cellIndex=data.cellIndex;applyPending();renderPending();renderResults();boardHTML();accepted=true;persist()'
if new not in app:
    if old not in app: raise SystemExit("Cannot locate remote board selection renderer")
    app=app.replace(old,new,1)

old_gate='''if(phase!=="ready"||!currentCat){reportNative("Előbb sorsoljatok kategóriát az új körhöz.");return false;}
  return true;'''
new_gate='''if(phase!=="ready"||!currentCat){reportNative("Előbb sorsoljatok kategóriát az új körhöz.");return false;}
  if(round>0&&!window.__hbNextTrackAuthorized){reportNative("A korábbi szám nem indítható újra. Előbb a Következő gombbal kell továbblépni a Bopsterben.");return false;}
  return true;'''
if new_gate not in app:
    if old_gate not in app: raise SystemExit("Cannot locate native Play round gate")
    app=app.replace(old_gate,new_gate,1)

required=['function selectBoardCell(boardIndex,cellIndex){','const board=boards[boardIndex],source=preRoundBoards&&preRoundBoards[boardIndex];','if(cell&&cell.cat===catIndex&&!cell.marked){cell.marked=true;','r.bonusTargetIndex=bonus.value===""?null:Number(bonus.value)','if(round>0&&!window.__hbNextTrackAuthorized){reportNative("A korábbi szám nem indítható újra.']
for marker in required:
    if marker not in app: raise SystemExit("Reliability patch validation failed: "+marker)
ap.write_text(app,encoding="utf-8")
print("Patched stable board-cell selection, explicit exact-year opponent-cross bonus, and same-track replay lock.")
