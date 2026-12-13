(() => {
  "use strict";
  if(window.__hbBopsterIntegration)return;
  window.__hbBopsterIntegration=true;
  const KEY="hitster-bingo-bopster-playlist-v1",$=id=>document.getElementById(id);
  const norm=s=>String(s||"").normalize("NFD").replace(/[\u0300-\u036f]/g,"").toLowerCase().replace(/[^a-z0-9]/g,"");
  const trackId=s=>{const m=String(s||"").match(/(?:open\.spotify\.com\/(?:intl-[a-z]{2}\/)?track\/|spotify:track:)([A-Za-z0-9]{22})/i);return m?m[1]:""};
  let songs=[];
  const post=()=>window.AndroidBingoBridge?.onPlaylistUpdate?.(JSON.stringify(songs));
  const status=t=>{const e=$("hb-bopster-status");if(e)e.textContent=t;const r=$("hb-bopster-status-reveal");if(r)r.textContent=t};
  function parse(text){const out=[];for(const line of String(text||"").replace(/^\uFEFF/,"").split(/\r?\n/)){if(!line.trim())continue;const p=line.trim().split("|").map(x=>x.trim());if(p.length!==4)continue;const [artist,title,y,url]=p,year=Number(y),id=trackId(url);if(artist&&title&&Number.isInteger(year)&&year>=1900&&year<=2099&&id)out.push({artist,title,year,spotifyUrl:url,trackId:id})}return out}
  function apply(song){
    if(!song||!song.artist||!song.title||!Number.isInteger(Number(song.year)))return;
    const a=$("cardArtist"),t=$("cardTitle"),y=$("cardYear");if(!a||!t||!y)return;
    a.value=song.artist;t.value=song.title;y.value=String(song.year);
    [a,t,y].forEach(e=>{e.dispatchEvent(new Event("input",{bubbles:true}));e.dispatchEvent(new Event("change",{bubbles:true}))});
    status("Bopster Live: "+song.artist+" – "+song.title+" ("+song.year+") · automatikusan kitöltve");
  }
  window.__hbApplyNativeSong=apply;
  function build(){
    const setup=$("setup"),p=setup?.querySelector(".panel:not(.hero)");
    if(p&&!$("hb-bopster-box")){
      const box=document.createElement("section");box.id="hb-bopster-box";box.className="category-card";box.style.marginTop="14px";
      box.innerHTML='<h3>Bopster playlist és Live-kapcsolat</h3><p class="small muted">Importáld egyszer a Bopsterből exportált TXT-listát. A beépített Live-kapcsolat automatikusan kitölti a dal adatait.</p><div class="actions"><button type="button" class="secondary" id="hb-bopster-import">Bopster TXT importálása</button><button type="button" class="secondary" id="hb-bopster-play">Bopster lejátszás</button><button type="button" class="secondary" id="hb-bopster-next">Bopster következő dal</button><input id="hb-bopster-file" type="file" accept=".txt,text/plain" hidden></div><p class="small muted" id="hb-bopster-status">Még nincs importált lista.</p>';
      p.append(box);$("hb-bopster-import").onclick=()=>$("hb-bopster-file").click();
      $("hb-bopster-play").onclick=()=>window.AndroidBingoBridge?.playBopsterSong?.();
      $("hb-bopster-next").onclick=()=>window.AndroidBingoBridge?.nextBopsterSong?.();
      $("hb-bopster-file").onchange=async e=>{const f=e.target.files?.[0];if(!f)return;try{songs=parse(await f.text());if(!songs.length)throw Error();localStorage.setItem(KEY,JSON.stringify(songs));post();status("Importálva: "+songs.length+" dal. A Live-kapcsolat aktív.");}catch(_){status("A TXT formátuma nem megfelelő. Elvárt: Előadó|Cím|Év|Spotify URL.")}e.target.value=""};
    }
    const reveal=$("revealPanel");
    const nextButton=$("nextBtn");
    if(nextButton&&!nextButton.dataset.hbBopsterHook){nextButton.dataset.hbBopsterHook="1";nextButton.addEventListener("click",()=>window.AndroidBingoBridge?.nextBopsterSong?.())}
    if(reveal&&!$("hb-bopster-status-reveal")){const wrap=document.createElement("div");wrap.id="hb-bopster-status-wrap";wrap.className="field";const btn=document.createElement("button");btn.type="button";btn.className="secondary";btn.id="hb-bopster-reveal-btn";btn.textContent="Bopster-kártya felfedése és adatátvétel";btn.onclick=()=>window.AndroidBingoBridge?.revealBopster?.();if(window.AndroidBingoBridge?.revealBopster)wrap.append(btn);const p=document.createElement("p");p.id="hb-bopster-status-reveal";p.className="small muted";p.textContent="A dal adatai automatikusan érkezhetnek a Bopster Live-ból.";wrap.append(p);reveal.insertBefore(wrap,reveal.firstChild)}
  }
  function init(){try{const x=JSON.parse(localStorage.getItem(KEY)||"[]");songs=Array.isArray(x)?x:[]}catch(_){songs=[]}build();if(songs.length)status("Importálva: "+songs.length+" dal · készen áll a Live-kapcsolatra.");post()}
  if(document.readyState==="loading")document.addEventListener("DOMContentLoaded",init);else init();
})();