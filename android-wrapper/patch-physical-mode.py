from pathlib import Path
import sys
root=Path(sys.argv[1]); app_path=root/'app.js'; html_path=root/'index.html'
a=app_path.read_text(encoding='utf-8'); h=html_path.read_text(encoding='utf-8')
physical_mode_line='const physicalMode=(window.AndroidBingoBridge&&typeof window.AndroidBingoBridge.getPlayMode==="function"?window.AndroidBingoBridge.getPlayMode():localStorage.getItem("hitster-play-mode"))==="physical";'
if physical_mode_line not in a:
    old_mode_line='const physicalMode=localStorage.getItem("hitster-play-mode")==="physical";'
    if old_mode_line in a:
        a=a.replace(old_mode_line,physical_mode_line,1)
    else:
        a=a.replace('const $=id=>document.getElementById(id);','const $=id=>document.getElementById(id);\n'+physical_mode_line,1)
needle='players=[...$("playerInputs").querySelectorAll("input")].map((x,i)=>x.value.trim()||`Játékos ${i+1}`);if(new Set(players.map(norm)).size!==players.length){alert("A játékosnevek legyenek különbözőek.");return}'
repl='players=physicalMode?["Fizikai bingó"]:[...$("playerInputs").querySelectorAll("input")].map((x,i)=>x.value.trim()||`Játékos ${i+1}`);if(!physicalMode&&new Set(players.map(norm)).size!==players.length){alert("A játékosnevek legyenek különbözőek.");return}'
if repl not in a:
    if needle not in a: raise SystemExit('Cannot locate startGame player setup')
    a=a.replace(needle,repl,1)
a=a.replace('round=0;newBoards();boardHTML();$("categoryName")','round=0;if(physicalMode){boards=[];$("boards").innerHTML=""}else{newBoards();boardHTML()}$("categoryGroup").textContent=mode==="A"?"A · KEZDŐ":"B · HALADÓ";$("categoryName")',1)
old='timeLeft=duration;$("answerPanel").hidden=false;$("revealPanel").hidden=true;$("resultPanel").hidden=true;$("startTimerBtn").disabled=true;$("answerList").innerHTML="";renderAnswerList();$("revealBtn").disabled=false;'
new='timeLeft=duration;$("answerPanel").hidden=physicalMode;$("revealPanel").hidden=true;$("resultPanel").hidden=true;$("startTimerBtn").disabled=true;if(!physicalMode){$("answerList").innerHTML="";renderAnswerList()}$("revealBtn").disabled=false;'
if new not in a:
    if old not in a: raise SystemExit('Cannot locate startTimer answer panel')
    a=a.replace(old,new,1)
marker='function check(){'
physical_next='''function nextPhysical(){
 if(mpRole==="client")return;
 round++;answers=players.map(()=>"");clearInterval(timerId);timerId=null;mpTimerEndAt=null;
 currentCat=CAT[mode][Math.floor(Math.random()*5)];pendingResults=[];preRoundBoards=null;roundCard=null;roundBonus="";resultFinalized=false;phase="ready";
 $("spinBtn").disabled=true;$("startTimerBtn").disabled=false;$("categoryGroup").textContent=mode==="A"?"A · KEZDŐ":"B · HALADÓ";$("categoryName").textContent=currentCat.name;
 $("categoryDesc").textContent=currentCat.desc;$("answerPanel").hidden=true;$("revealPanel").hidden=true;$("resultPanel").hidden=true;
 $("timer").classList.remove("urgent");$("timerText").textContent=duration||"∞";setTimerVisual(100);updateLabels();persist();
}
'''
if marker not in a: raise SystemExit('Cannot locate check()')
if 'function nextPhysical()' not in a: a=a.replace(marker,physical_next+marker,1)
old_bind='$("checkBtn").onclick=check;';new_bind='$("checkBtn").onclick=physicalMode?nextPhysical:check;'
if new_bind not in a:
    if old_bind not in a: raise SystemExit('Cannot locate check button binding')
    a=a.replace(old_bind,new_bind,1)
anchor='makePlayerInputs();rules();restoreRoomSession();'
inject='''if(physicalMode){document.documentElement.classList.add("physical-bingo-mode");$("checkBtn").textContent="Következő dal";$("revealBtn").textContent="Kártya felfedése";}
'''
if inject.strip() not in a:
    if anchor not in a: raise SystemExit('Cannot locate app initialization')
    a=a.replace(anchor,inject+anchor,1)
# Physical mode only displays metadata transferred from Bopster; no manual entry or answer checking.
old_copy='A DJ most fordítsa meg a Bopster-kártyát, és írja be az adatokat. Ezek alapján az alkalmazás automatikusan ellenőrzi a válaszokat.'
new_copy='A Bopsterből átvett kártyaadatok. Jelöljétek a megfelelő mezőt a saját fizikai bingólapotokon.'
if new_copy not in h:
    if old_copy not in h: raise SystemExit('Cannot locate reveal instructions')
    h=h.replace(old_copy,new_copy,1)
for field in ('cardArtist','cardTitle','cardYear'):
    token=f'id="{field}"'
    if token not in h: raise SystemExit(f'Cannot locate {field} field')
    h=h.replace(token,token+' readonly aria-readonly="true"',1)
h=h.replace('</style>','html.physical-bingo-mode #playerCount,html.physical-bingo-mode #playerInputs,html.physical-bingo-mode #mpLobby,html.physical-bingo-mode #createRoomBtn,html.physical-bingo-mode #joinRoomBtn,html.physical-bingo-mode #mpName,html.physical-bingo-mode #joinCode{display:none!important}\nhtml.physical-bingo-mode #boards,html.physical-bingo-mode #boardBtn{display:none!important}\nhtml.physical-bingo-mode #answerPanel,html.physical-bingo-mode #resultPanel{display:none!important}\nhtml.physical-bingo-mode .field:has(#cardType){display:none!important}\n</style>',1)
old='document.getElementById("unified-choose-bingo").addEventListener("click",close);'
new='''document.getElementById("unified-choose-bingo").addEventListener("click",()=>{
  const panel=selector.querySelector(".panel");panel.innerHTML='<h1>HITSTER BINGO</h1><p>Hogyan szeretnétek vezetni a bingót?</p><div class="choices"><button type="button" id="hb-digital">Digitális bingó<span>Az alkalmazás kezeli a bingótáblákat</span></button><button type="button" id="hb-physical">Fizikai bingólap<span>A saját, nyomtatott lapotokon jelöltök</span></button></div>';
  const choose=mode=>{localStorage.setItem("hitster-play-mode",mode);localStorage.setItem("hb-bingo-mode-selected","1");if(window.AndroidBingoBridge&&typeof window.AndroidBingoBridge.setPlayMode==="function")window.AndroidBingoBridge.setPlayMode(mode);location.reload();};
  panel.querySelector("#hb-digital").addEventListener("click",()=>choose("digital"));
  panel.querySelector("#hb-physical").addEventListener("click",()=>choose("physical"));
 });'''
if new not in h:
    if old not in h: raise SystemExit('Cannot locate unified Bingo chooser')
    h=h.replace(old,new,1)
app_path.write_text(a,encoding='utf-8');html_path.write_text(h,encoding='utf-8')
print('Physical bingo mode patch applied')
