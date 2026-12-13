(() => {
  "use strict";
  if(window.__hbBopsterWatcher)return;
  window.__hbBopsterWatcher=true;
  let playlist=[],byId=new Map(),detector=null,busy=false,lastKey="",lastAt=0;
  const say=t=>window.AndroidBingoBridge?.onBridgeStatus?.(String(t));
  window.__hbSetPlaylist=songs=>{
    playlist=Array.isArray(songs)?songs:[];
    byId=new Map(playlist.filter(x=>x.trackId).map(x=>[x.trackId,x]));
    say("Bopster Live QR-olvasó aktív · "+playlist.length+" dalos lista");
  };
  const spotifyId=s=>{const m=String(s||"").match(/(?:open\.spotify\.com\/(?:intl-[a-z]{2}\/)?track\/|spotify:track:)([A-Za-z0-9]{22})/i);return m?m[1]:""};
  const norm=s=>String(s||"").normalize("NFD").replace(/[\u0300-\u036f]/g,"").toLowerCase().replace(/[^a-z0-9]/g,"");
  function resolve(raw){
    const text=String(raw||"");
    const id0=spotifyId(text);
    if(id0&&byId.has(id0))return byId.get(id0);
    const candidates=[text];
    try{candidates.push(decodeURIComponent(text))}catch(_){}
    try{if(/^[A-Za-z0-9+/]+=*$/.test(text)&&text.length>20)candidates.push(atob(text))}catch(_){}
    for(const candidate of candidates){
      try{
        const u=new URL(candidate);
        const get=keys=>{for(const k of keys){const v=u.searchParams.get(k);if(v)return v}return ""};
        const artist=get(["artist","artistName","performer","artist_name"]);
        const title=get(["title","trackTitle","song","track_name"]);
        const year=Number((get(["year","releaseYear","release_year","date"])||"").slice(0,4));
        const trackUrl=get(["url","trackUrl","spotifyUrl","spotify_url"])||candidate;
        if(artist&&title&&Number.isInteger(year)&&year>=1900&&year<=2099){
          const id=spotifyId(trackUrl)||spotifyId(candidate);
          const match=playlist.find(x=>(id&&x.trackId===id)||(norm(x.artist)===norm(artist)&&norm(x.title)===norm(title)));
          return match?{...match,artist,title,year,trackId:id||match.trackId,spotifyUrl:trackUrl}:{artist,title,year,trackId:id,spotifyUrl:trackUrl};
        }
      }catch(_){}
      let obj;
      try{obj=JSON.parse(candidate)}catch(_){}
      if(!obj)continue;
      const stack=[obj];
      while(stack.length){
        const v=stack.pop();if(!v||typeof v!=="object")continue;
        const artist=v.artist||v.artistName||v.performer||v.artist_name||(Array.isArray(v.artists)?v.artists.map(x=>typeof x==="string"?x:x.name).join(", "):"");
        const title=v.title||v.trackTitle||v.song||v.track_name||v.name;
        const rawYear=v.year||v.releaseYear||v.release_year||v.releaseDate||v.date||"";
        const year=Number(String(rawYear).slice(0,4));
        const trackUrl=v.url||v.trackUrl||v.spotifyUrl||v.spotify_url||v.uri||"";
        const id=spotifyId(trackUrl)||spotifyId(text);
        if(artist&&title&&Number.isInteger(year)&&year>=1900&&year<=2099){
          const match=playlist.find(x=>(id&&x.trackId===id)||(norm(x.artist)===norm(artist)&&norm(x.title)===norm(title)));
          return match?{...match,artist,title,year,trackId:id||match.trackId,spotifyUrl:trackUrl||match.spotifyUrl}:{artist,title,year,trackId:id,spotifyUrl:trackUrl};
        }
        Object.values(v).forEach(x=>{
          if(x&&typeof x==="object")stack.push(x);
          else if(typeof x==="string"){
            const tid=spotifyId(x);if(tid&&byId.has(tid))stack.push(byId.get(tid));
            else if((x.trim().startsWith("{")||x.trim().startsWith("["))){try{stack.push(JSON.parse(x))}catch(_){}}
          }
        });
      }
    }
    const id=spotifyId(text);return id?byId.get(id)||null:null;
  }
  function send(raw){
    const song=resolve(raw);if(!song)return;
    const key=song.trackId||song.artist+"|"+song.title+"|"+song.year,now=Date.now();
    if(key===lastKey&&now-lastAt<12000)return;
    lastKey=key;lastAt=now;
    window.AndroidBingoBridge?.onTrackFound?.(JSON.stringify({...song,source:"bopster-live"}));
    say("Dal felismerve: "+song.artist+" – "+song.title);
  }

  function findButton(patterns){
    return [...document.querySelectorAll("button,[role=button]")].find(el=>{
      const text=(el.innerText||el.getAttribute("aria-label")||el.title||"").trim().toLowerCase();
      return patterns.some(p=>text.includes(p));
    });
  }
  window.__hbPlayCurrentSong=()=>{const el=findButton(["play song","play"]);if(!el){say("Nem találom a Bopster lejátszás gombját.");return false}el.click();say("Bopster lejátszás elindítva.");return true};
  window.__hbNextSong=()=>{const el=findButton(["next song","next"]);if(!el){say("Nem találom a Bopster következő dal gombját.");return false}el.click();say("Bopster következő dal.");lastKey="";return true};
  function visibleTexts(){
    return [...document.querySelectorAll("h1,h2,h3,p,span,div,button")]
      .filter(el=>{const r=el.getBoundingClientRect(),st=getComputedStyle(el);return r.width>0&&r.height>0&&st.display!=="none"&&st.visibility!=="hidden"})
      .map(el=>norm(el.innerText||el.textContent||""))
      .filter(t=>t.length>3&&t.length<260);
  }
  function scanRevealedSong(before=new Set()){
    if(!playlist.length)return;
    const visible=visibleTexts(),fresh=visible.filter(t=>!before.has(t));
    let match=null;
    for(const song of playlist){
      const a=norm(song.artist),t=norm(song.title);
      if(a&&t&&fresh.some(x=>x.includes(a)&&x.includes(t))){match=song;break}
    }
    if(!match){
      const body=norm(document.body?.innerText||"");
      const found=playlist.filter(song=>body.includes(norm(song.artist))&&body.includes(norm(song.title)));
      if(found.length===1)match=found[0];
    }
    if(match){send(JSON.stringify(match));say("Bopster-felfedésből átvett dal: "+match.artist+" – "+match.title)}
    else say("A Bopster felfedte a kártyát, de a dal adatait nem sikerült egyértelműen beazonosítani.");
  }
  function captureReveal(){
    const before=new Set(visibleTexts());
    setTimeout(()=>scanRevealedSong(before),450);
    setTimeout(()=>scanRevealedSong(before),1100);
  }
  window.__hbRevealCurrentSong=()=>{
    const el=findButton(["reveal song","reveal"]);
    if(!el){say("Nem találom a Bopster Reveal Song gombját.");return false}
    captureReveal();el.click();say("Bopster-kártya felfedése, daladatok átvétele…");return true;
  };
  document.addEventListener("click",event=>{
    const el=event.target?.closest?.("button,[role=button]");
    if(el&&/reveal\s*song|reveal/i.test((el.innerText||el.getAttribute("aria-label")||"").trim()))captureReveal();
  },true);

  async function scan(){
    if(!detector||busy)return;busy=true;
    try{
      const nodes=[...document.querySelectorAll("img,canvas,video")].filter(e=>(e.naturalWidth||e.videoWidth||e.width||e.clientWidth||0)>90)
        .sort((a,b)=>(b.naturalWidth||b.videoWidth||b.width||b.clientWidth||0)*(b.naturalHeight||b.videoHeight||b.height||b.clientHeight||0)-(a.naturalWidth||a.videoWidth||a.width||a.clientWidth||0)*(a.naturalHeight||a.videoHeight||a.height||a.clientHeight||0)).slice(0,30);
      for(const node of nodes){try{for(const code of await detector.detect(node))send(code.rawValue)}catch(_){}}
    }finally{busy=false}
  }
  (async()=>{
    if(!("BarcodeDetector"in window)){say("Ez a WebView nem támogatja a QR-felismerést.");return}
    try{
      const formats=await BarcodeDetector.getSupportedFormats();
      if(!formats.includes("qr_code"))throw Error("QR format unsupported");
      detector=new BarcodeDetector({formats:["qr_code"]});
      say("QR-olvasó aktív · várakozás a Bopster-listára");
      new MutationObserver(scan).observe(document.documentElement,{childList:true,subtree:true,attributes:true,attributeFilter:["src","srcset","style","class"]});
      setInterval(scan,1000);scan();
    }catch(_){say("A QR-olvasó inicializálása nem sikerült ebben a WebView-ban.")}
  })();
})();