from pathlib import Path
import sys
root=Path(sys.argv[1]); ap=root/"app.js"; hp=root/"index.html"
a=ap.read_text(encoding="utf-8"); h=hp.read_text(encoding="utf-8")
old='''function renderPending(){
 $("correctionList").innerHTML="";
 pendingResults.forEach((r,i)=>{
  let row=document.createElement("div");row.className="correction";
  let label=document.createElement("span");label.textContent=`${r.name}: ${r.answer||"—"}`;
  let btn=document.createElement("button");btn.className=r.ok?"":"secondary";btn.textContent=r.ok?"✓ Helyes":"✗ Helytelen";
  btn.onclick=()=>{r.ok=!r.ok;r.exact=r.ok&&["plus4","plus2"].includes(currentCat.id)&&Number(r.answer)===Number(roundCard.year);renderPending();persist()};
  row.append(label,btn);$("correctionList").append(row);
 });
}'''
new='''function renderPending(){
 $("correctionList").innerHTML="";
 const catIndex=CAT[mode].findIndex(x=>x.id===currentCat.id);
 pendingResults.forEach(r=>{
  let row=document.createElement("div");row.className="correction";
  let details=document.createElement("div");details.style.flex="1";
  let label=document.createElement("div");label.textContent=`${r.name}: ${r.answer||"—"}`;
  let btn=document.createElement("button");btn.className=r.ok?"":"secondary";btn.textContent=r.ok?"✓ Helyes":"✗ Helytelen";
  btn.onclick=()=>{r.ok=!r.ok;r.cellIndex=null;r.exact=r.ok&&["plus4","plus2"].includes(currentCat.id)&&Number(r.answer)===Number(roundCard.year);applyPending();renderPending();renderResults();boardHTML();persist()};
  details.append(label,btn);row.append(details);
  if(r.ok){
   const board=preRoundBoards&&preRoundBoards[r.index];
   const free=board?board.cells.map((cell,index)=>({cell,index})).filter(x=>x.cell.cat===catIndex&&!x.cell.marked):[];
   if(!free.length){let note=document.createElement("div");note.className="small muted";note.textContent="Nincs szabad mező ebben a kategóriában – ezért most nem jár pont.";details.append(note);r.cellIndex=null;}
   else{
    let prompt=document.createElement("label");prompt.className="small muted";prompt.textContent="A játékos választja ki, melyik szabad mezőt jelöljétek:";
    let select=document.createElement("select");select.className="answer-target";
    let first=document.createElement("option");first.value="";first.textContent="Válassz mezőt…";select.append(first);
    free.forEach(({index})=>{let option=document.createElement("option");option.value=String(index);option.textContent=`${Math.floor(index/5)+1}. sor · ${index%5+1}. oszlop`;select.append(option)});
    select.value=r.cellIndex==null?"":String(r.cellIndex);
    select.addEventListener("change",()=>{r.cellIndex=select.value===""?null:Number(select.value);applyPending();renderResults();boardHTML();persist()});
    details.append(prompt,select);
   }
  }
  $("correctionList").append(row);
 });
}'''
if old in a: a=a.replace(old,new,1)
elif 'A játékos választja ki, melyik szabad mezőt jelöljétek:' not in a: raise SystemExit("renderPending target not found")
old2='''function applyPending(){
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
new2='''function applyPending(){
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
if old2 in a: a=a.replace(old2,new2,1)
elif 'if(!r.ok||!Number.isInteger(r.cellIndex))return;' not in a: raise SystemExit("applyPending target not found")
a=a.replace('let p=document.createElement("p");p.textContent=`${r.ok?"✓":"✗"} ${r.name}: ${r.answer||"—"} ${r.ok?"· helyes":"· nem helyes"}`;', 'let p=document.createElement("p");let selected=Number.isInteger(r.cellIndex)?" · mező kiválasztva":(r.ok?" · nincs pont rögzítve":"");p.textContent=`${r.ok?"✓":"✗"} ${r.name}: ${r.answer||"—"} ${r.ok?"· helyes":"· nem helyes"}${selected}`;')
h=h.replace('.answer-row input,.answer-row select{','.answer-row input,.answer-row select,.answer-target{')
a=a.replace('$("correctionList").querySelectorAll("button").forEach(b=>b.disabled=true);','$("correctionList").querySelectorAll("button,select").forEach(b=>b.disabled=true);')
h=h.replace('Ha egy választ a társaság helyesnek vagy helytelennek ítél, az alábbi kapcsolókkal javíthatjátok a döntést a kör lezárása előtt.','A helyes választ adó játékos választja ki a saját tábláján a kategória színével egyező, még szabad mezőt. Ha nincs ilyen mező, ebben a körben nem szerez pontot. A host a játékos választása alapján rögzíti a mezőt; a válaszok a kör lezárása előtt javíthatók.')
ap.write_text(a,encoding="utf-8"); hp.write_text(h,encoding="utf-8")
print("Player-selected category square and no-free-square handling patched.")
