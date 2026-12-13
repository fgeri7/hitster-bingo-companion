(() => {
  if (window.__hbOneScreen) return;
  window.__hbOneScreen = true;
  let playlist = [], byId = new Map(), lastTrack = "";
  const style = document.createElement("style");
  style.textContent = `
    #hb-panel{position:fixed;z-index:2147483647;left:0;right:0;bottom:0;height:48vh;min-height:260px;max-height:75vh;background:#101018;border:1px solid #7867bb;border-bottom:0;border-radius:18px 18px 0 0;box-shadow:0 -8px 32px #0009;display:flex;flex-direction:column;overflow:hidden;transform:translateY(calc(100% - 44px));transition:transform .2s}
    #hb-panel.open{transform:translateY(0)}#hb-bar{height:44px;min-height:44px;display:flex;align-items:center;justify-content:space-between;padding:0 12px;background:#211d39;color:white;font:700 12px system-ui}
    #hb-status{font-weight:400;opacity:.8;max-width:60%;white-space:nowrap;overflow:hidden;text-overflow:ellipsis}
    #hb-toggle,#hb-bubble{border:0;border-radius:20px;background:#874ce0;color:white;padding:8px 13px;font-weight:700}
    #hb-frame{width:100%;height:calc(100% - 44px);border:0;background:#101018}
    #hb-bubble{position:fixed;z-index:2147483646;right:12px;bottom:56px;padding:12px 16px}
  `;
  document.documentElement.append(style);
  const panel=document.createElement("section");panel.id="hb-panel";
  const bar=document.createElement("div");bar.id="hb-bar";
  const label=document.createElement("strong");label.textContent="HITSTER BINGO";
  const status=document.createElement("span");status.id="hb-status";status.textContent="Bopster-kapcsolat indul…";
  const toggle=document.createElement("button");toggle.id="hb-toggle";toggle.textContent="Megnyitás";
  bar.append(label,status,toggle);
  const frame=document.createElement("iframe");frame.id="hb-frame";frame.title="Hitster Bingo";frame.allow="autoplay";
  frame.src="https://appassets.androidplatform.net/assets/companion/index.html?embed=1&native=1";
  panel.append(bar,frame);document.body.append(panel);
  const bubble=document.createElement("button");bubble.id="hb-bubble";bubble.textContent="🎯 Bingo";document.body.append(bubble);
  const open=v=>{panel.classList.toggle("open",v);bubble.hidden=v;toggle.textContent=v?"Lehajtás":"Megnyitás"};
  toggle.onclick=()=>open(!panel.classList.contains("open"));bubble.onclick=()=>open(true);open(true);
  const say=t=>status.textContent=t;
  window.addEventListener("message",e=>{
    if(e.source!==frame.contentWindow||e.origin!=="https://appassets.androidplatform.net"||e.data?.type!=="HB_PLAYLIST_UPDATE"||!Array.isArray(e.data.songs))return;
    playlist=e.data.songs;byId=new Map(playlist.filter(x=>x.trackId).map(x=>[x.trackId,x]));say("Bopster-lista betöltve · "+playlist.length+" dal");
  });
  const trackId=s=>{const m=String(s||"").match(/(?:open\.spotify\.com\/(?:intl-[a-z]{2}\/)?track\/|spotify:track:)([A-Za-z0-9]{22})/i);return m?m[1]:""};
  const norm=s=>String(s||"").normalize("NFD").replace(/[\u0300-\u036f]/g,"").toLowerCase().replace(/[^a-z0-9]/g,"");
  function resolve(raw){
    let id=trackId(raw);if(id&&byId.has(id))return byId.get(id);
    let obj;try{obj=JSON.parse(decodeURIComponent(String(raw)))}catch(_){try{obj=JSON.parse(String(raw))}catch(__){}}
    if(obj){const stack=[obj];while(stack.length){const v=stack.pop();if(!v||typeof v!=="object")continue;const a=v.artist||v.artistName||v.performer,t=v.title||v.trackTitle||v.song,y=Number(v.year||v.releaseYear);if(a&&t&&y){const m=playlist.find(x=>norm(x.artist)===norm(a)&&norm(x.title)===norm(t));if(m)return {...m,artist:a,title:t,year:y}}Object.values(v).forEach(x=>{if(x&&typeof x==="object")stack.push(x);else if(typeof x==="string"){const tid=trackId(x);if(tid&&byId.has(tid))stack.push(byId.get(tid))}})}}
    id=trackId(raw);return id?byId.get(id)||null:null;
  }
  function send(raw){
    const song=resolve(raw);if(!song)return;
    const key=song.trackId||song.artist+"|"+song.title+"|"+song.year;if(key===lastTrack)return;lastTrack=key;
    frame.contentWindow?.postMessage({type:"HB_BOPSTER_TRACK",song:{...song,source:"bopster-live"}},"https://appassets.androidplatform.net");
    say("Automatikus dalfelismerés: "+song.artist+" – "+song.title);open(true);
  }
  async function scan(){
    if(!window.BarcodeDetector||scan.busy)return;scan.busy=true;
    try{const d=scan.detector||(scan.detector=new BarcodeDetector({formats:["qr_code"]}));
      const els=[...document.querySelectorAll("img,canvas,video")].filter(e=>(e.naturalWidth||e.videoWidth||e.width||e.clientWidth)>90).sort((a,b)=>(b.naturalWidth||b.videoWidth||b.width||b.clientWidth)*(b.naturalHeight||b.videoHeight||b.height||b.clientHeight)-(a.naturalWidth||a.videoWidth||a.height||a.clientHeight)*(a.naturalHeight||a.videoHeight||a.height||a.clientHeight)).slice(0,25);
      for(const el of els){try{for(const q of await d.detect(el))send(q.rawValue)}catch(_){}}
    }catch(_){say("A böngésző QR-olvasása nem támogatott.");}finally{scan.busy=false}
  }
  if(!window.BarcodeDetector)say("QR-olvasás nem érhető el ebben a WebView-verzióban.");
  else{new MutationObserver(scan).observe(document.documentElement,{childList:true,subtree:true,attributes:true,attributeFilter:["src","style","class"]});setInterval(scan,1000);scan()}
})();
