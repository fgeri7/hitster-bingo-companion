(() => {
  "use strict";
  if (window.__hbBopsterIntegration) return;
  window.__hbBopsterIntegration = true;
  const KEY = "hitster-bingo-bopster-playlist-v1";
  const $ = id => document.getElementById(id);
  const norm = s => String(s || "").normalize("NFD").replace(/[\u0300-\u036f]/g,"").toLowerCase().replace(/[^a-z0-9]/g,"");
  const trackId = s => { const m=String(s||"").match(/(?:open\.spotify\.com\/(?:intl-[a-z]{2}\/)?track\/|spotify:track:)([A-Za-z0-9]{22})/i); return m?m[1]:""; };
  let songs = [];
  function postPlaylist(){ if(window.parent!==window) window.parent.postMessage({type:"HB_PLAYLIST_UPDATE",songs},"https://bopster.app"); }
  function parseTxt(text){
    const rows=[];
    for(const line of String(text||"").replace(/^\uFEFF/,"").split(/\r?\n/)){
      if(!line.trim()) continue;
      const p=line.trim().split("|").map(x=>x.trim());
      if(p.length!==4) continue;
      const [artist,title,yearText,url]=p,year=Number(yearText),id=trackId(url);
      if(artist&&title&&Number.isInteger(year)&&year>=1900&&year<=2099&&id) rows.push({artist,title,year,spotifyUrl:url,trackId:id});
    }
    return rows;
  }
  function renderOptions(){
    const dl=$("hb-bopster-options"); if(!dl) return;
    dl.innerHTML="";
    songs.forEach((s,i)=>{const o=document.createElement("option");o.value=s.artist+" – "+s.title+" ("+s.year+")";o.dataset.index=String(i);dl.append(o)});
  }
  function setStatus(s){const el=$("hb-bopster-status");if(el)el.textContent=s}
  function applySong(song,source){
    if(!song||!song.artist||!song.title||!Number.isInteger(Number(song.year))) return;
    const artist=$("cardArtist"),title=$("cardTitle"),year=$("cardYear");
    if(!artist||!title||!year) return;
    artist.value=song.artist;title.value=song.title;year.value=String(song.year);
    for(const el of [artist,title,year]){el.dispatchEvent(new Event("input",{bubbles:true}));el.dispatchEvent(new Event("change",{bubbles:true}))}
    const link=$("hb-bopster-track-link");
    if(link&&song.spotifyUrl){link.href=song.spotifyUrl;link.hidden=false}
    setStatus((source||"Bopster Live")+": "+song.artist+" – "+song.title+" ("+song.year+") · automatikusan kitöltve");
  }
  function loadSelected(){
    const q=norm($("hb-bopster-search")?.value);
    const song=songs.find(s=>norm(s.artist+" "+s.title+" "+s.year)===q)||songs.find(s=>norm(s.artist+" "+s.title)===q)||songs.find(s=>norm(s.title)===q);
    if(!song){setStatus("Válassz egy dalt az importált listából.");return}
    applySong(song,"Bopster-lista");
  }
  function buildUI(){
    const setup=$("setup"),panel=setup?.querySelector(".panel:not(.hero)");
    if(panel&&!$("hb-bopster-box")){
      const box=document.createElement("section");box.id="hb-bopster-box";box.className="category-card";box.style.marginTop="14px";
      box.innerHTML='<h3 style="margin:0 0 7px">Bopster playlist és automatikus kapcsolat</h3><p class="small muted">Importáld egyszer a Bopsterből exportált TXT-listát. Az Androidos, beépített Live-kapcsolat a felismert dal adatait automatikusan átadja a játéknak.</p><div class="actions"><button type="button" class="secondary" id="hb-bopster-import">Bopster TXT importálása</button><input id="hb-bopster-file" type="file" accept=".txt,text/plain" hidden></div><p class="small muted" id="hb-bopster-status">Még nincs importált lista.</p>';
      panel.append(box);
      $("hb-bopster-import").onclick=()=>$("hb-bopster-file").click();
      $("hb-bopster-file").onchange=async e=>{
        const f=e.target.files?.[0];if(!f)return;
        try{const parsed=parseTxt(await f.text());if(!parsed.length)throw Error("empty");songs=parsed;localStorage.setItem(KEY,JSON.stringify(songs));renderOptions();postPlaylist();setStatus("Sikeresen importálva: "+songs.length+" dal.");}
        catch(_){setStatus("Nem sikerült feldolgozni. Használd az Előadó|Cím|Év|Spotify URL TXT-formátumot.");}
        e.target.value="";
      };
    }
    const reveal=$("revealPanel");
    if(reveal&&!$("hb-bopster-song-box")){
      const box=document.createElement("div");box.id="hb-bopster-song-box";box.className="field";
      box.innerHTML='<label>Dal keresése az importált Bopster-listában</label><input id="hb-bopster-search" list="hb-bopster-options" placeholder="Előadó vagy dalcím"><datalist id="hb-bopster-options"></datalist><div class="actions"><button type="button" class="secondary" id="hb-bopster-load">Dal adatainak betöltése</button><a id="hb-bopster-track-link" hidden target="_blank" rel="noopener">Spotify-hivatkozás</a></div><p class="small muted" id="hb-bopster-status" aria-live="polite">A daladatok automatikusan is érkezhetnek a Bopster Live-ból.</p>';
      reveal.insertBefore(box,reveal.firstChild);
      $("hb-bopster-load").onclick=loadSelected;
    }
  }
  function load(){
    try{const saved=JSON.parse(localStorage.getItem(KEY)||"[]");songs=Array.isArray(saved)?saved:[]}catch(_){songs=[]}
    buildUI();renderOptions();setStatus(songs.length?"Importálva: "+songs.length+" dal · automatikus Bopster Live-kapcsolatra kész.":"Importáld a Bopsterből exportált TXT-listát.");
    postPlaylist();
  }
  window.addEventListener("message",e=>{
    if(e.source!==window.parent||e.origin!=="https://bopster.app")return;
    if(e.data?.type==="HB_BOPSTER_TRACK")applySong(e.data.song,"Bopster Live");
  });
  if(document.readyState==="loading")document.addEventListener("DOMContentLoaded",load);else load();
})();